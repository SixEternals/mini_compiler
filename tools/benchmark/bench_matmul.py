#!/usr/bin/env python3
"""
Performance benchmark for mycompiler optimization passes.

Measures compile time and execution time across different optimization configs
and compares against a baseline (no fusion). Execution uses the external
toolchain: mycompiler-opt → mlir-opt → mlir-runner.

Usage:
  python tools/benchmark/bench_matmul.py
  python tools/benchmark/bench_matmul.py --size 128,256,512
  python tools/benchmark/bench_matmul.py --configs baseline,fusion-only
"""

import argparse
import os
import shutil
import subprocess
import sys
import time
from typing import List, Tuple


def find_tool(name: str, env_var: str, fallback_relpath: str) -> str:
    path = os.environ.get(env_var)
    if path and os.path.isfile(path):
        return path
    path = shutil.which(name)
    if path:
        return path
    llvm_build = os.environ.get("LLVM_BUILD_DIR", "/root/llvm-project/build")
    path = os.path.join(llvm_build, fallback_relpath)
    if os.path.isfile(path):
        return path
    raise FileNotFoundError(f"Cannot find {name}")


def find_mycompiler_opt() -> str:
    build_dir = os.environ.get(
        "MYCOMPILER_BUILD_DIR",
        os.path.join(os.path.dirname(__file__), "..", "..", "build", "mycompiler"),
    )
    return os.path.join(build_dir, "tools", "mycompiler-opt", "mycompiler-opt")


_LOWER_PIPELINE = (
    "one-shot-bufferize{bufferize-function-boundaries=1},"
    "convert-linalg-to-loops,convert-scf-to-cf,arith-expand,"
    "convert-to-llvm,reconcile-unrealized-casts"
)

CONFIGS = {
    "baseline": "mini-lower-to-linalg,canonicalize,cse",
    "fusion-only": "mini-lower-to-linalg,func.func(linalg-fuse-generic),canonicalize,cse",
}


def make_linear_relu_mlir(m: int, n: int, k: int) -> str:
    """Generate MLIR for linear(m×k → k×n) + relu using mini dialect.

    Best for M=N=K so M=N still holds. Extract D[0,0] of result tensor.
    """
    w_rows = ", ".join(
        f"[{', '.join('1.0' for _ in range(n))}]" for _ in range(k)
    )
    b_vals = ", ".join("0.1" for _ in range(n))
    return f"""\
func.func @main() -> f32 {{
  %input = arith.constant dense<1.0> : tensor<{m}x{k}xf32>
  %0 = "mini.linear"(%input) {{
    weight = dense<[{w_rows}]> : tensor<{k}x{n}xf32>,
    bias = dense<[{b_vals}]> : tensor<{n}xf32>,
    weight_name = "w", bias_name = "b"
  }} : (tensor<{m}x{k}xf32>) -> tensor<{m}x{n}xf32>
  %1 = "mini.relu"(%0) : (tensor<{m}x{n}xf32>) -> tensor<{m}x{n}xf32>
  %c0 = arith.constant 0 : index
  %result = tensor.extract %1[%c0, %c0] : tensor<{m}x{n}xf32>
  return %result : f32
}}"""


def run_pipeline(mlir_text: str, opt_pipeline: str) -> Tuple[float, float]:
    """Run mycompiler-opt + mlir-opt + mlir-runner, return (compile_ms, exec_ms)."""
    mycompiler_opt = find_mycompiler_opt()
    mlir_opt = find_tool("mlir-opt", "MLIR_OPT", "bin/mlir-opt")
    mlir_runner = find_tool("mlir-runner", "MLIR_RUNNER", "bin/mlir-runner")

    # mycompiler-opt stage
    t0 = time.perf_counter()
    proc = subprocess.run(
        [mycompiler_opt, "--pass-pipeline", f"builtin.module({opt_pipeline})"],
        input=mlir_text, capture_output=True, text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"mycompiler-opt failed: {proc.stderr}")
    t1 = time.perf_counter()

    # Lowering + JIT stage
    proc2 = subprocess.run(
        [mlir_opt, "--pass-pipeline", f"builtin.module({_LOWER_PIPELINE})"],
        input=proc.stdout, capture_output=True, text=True,
    )
    if proc2.returncode != 0:
        raise RuntimeError(f"mlir-opt failed: {proc2.stderr}")

    t2 = time.perf_counter()
    proc3 = subprocess.run(
        [mlir_runner, "--entry-point-result", "f32"],
        input=proc2.stdout, capture_output=True, text=True,
    )
    t3 = time.perf_counter()
    if proc3.returncode != 0:
        raise RuntimeError(f"mlir-runner failed: {proc3.stderr}")

    compile_ms = (t1 - t0) * 1000  # mycompiler-opt time
    exec_ms = (t3 - t2) * 1000     # mlir-opt + mlir-runner time
    return compile_ms, exec_ms


def benchmark_size(
    m: int, n: int, k: int, configs: List[str], warmup: int = 3, rounds: int = 10,
) -> dict:
    """Benchmark a specific matmul size across configs."""
    mlir = make_linear_relu_mlir(m, n, k)
    results = {}

    for cfg in configs:
        pipeline = CONFIGS[cfg]

        # Warmup
        for _ in range(warmup):
            try:
                run_pipeline(mlir, pipeline)
            except RuntimeError:
                pass

        # Timed rounds
        compile_times = []
        exec_times = []
        for _ in range(rounds):
            try:
                c, e = run_pipeline(mlir, pipeline)
                compile_times.append(c)
                exec_times.append(e)
            except RuntimeError as exc:
                print(f"  ERROR [{cfg}]: {exc}", file=sys.stderr)
                results[cfg] = {"compile_ms": None, "exec_ms": None, "error": str(exc)}
                break
        else:
            results[cfg] = {
                "compile_ms": sum(compile_times) / len(compile_times),
                "exec_ms": sum(exec_times) / len(exec_times),
            }

    return results


def main():
    parser = argparse.ArgumentParser(description="mycompiler matmul benchmark")
    parser.add_argument(
        "--size", type=str, default="128,256,512",
        help="Comma-separated matrix sizes (M=N=K)"
    )
    parser.add_argument(
        "--configs", type=str, default="baseline,fusion-only",
        help="Comma-separated configs to benchmark"
    )
    parser.add_argument(
        "--warmup", type=int, default=3, help="Warmup rounds"
    )
    parser.add_argument(
        "--rounds", type=int, default=10, help="Timed rounds"
    )
    args = parser.parse_args()

    sizes = [int(s.strip()) for s in args.size.split(",")]
    configs = [c.strip() for c in args.configs.split(",")]
    invalid = set(configs) - set(CONFIGS)
    if invalid:
        print(f"Unknown configs: {invalid}. Available: {list(CONFIGS)}", file=sys.stderr)
        return 1

    # Print header
    header = "| Size | " + " | ".join(
        f"{c} (c/e ms)" for c in configs
    ) + " |"
    sep = "|------|" + "|".join(
        "------|" for _ in configs
    ) + "|"
    print(header)
    print(sep)

    for size in sizes:
        m = n = k = size
        print(f"Benchmarking {size}x{size}...", file=sys.stderr)
        results = benchmark_size(m, n, k, configs, args.warmup, args.rounds)

        row_parts = [f" {size}x{size} "]
        for cfg in configs:
            r = results.get(cfg, {})
            if r.get("error"):
                row_parts.append(" ERROR ")
            elif r.get("compile_ms") is not None:
                row_parts.append(
                    f" {r['compile_ms']:.1f} / {r['exec_ms']:.1f} "
                )
            else:
                row_parts.append(" — ")
        print("|" + "|".join(row_parts) + "|")


if __name__ == "__main__":
    sys.exit(main())
