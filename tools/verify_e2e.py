#!/usr/bin/env python3
"""
End-to-end integration verification for mycompiler.

Chains: mycompiler-opt (mid-level optimize) → mlir-opt (lowering) →
        mlir-runner (JIT execute) → numpy (verify).

This script is NOT a unit test — it validates numerical correctness of the full
toolchain. Unit tests live in test/ and use lit + FileCheck.

Usage:
  python tools/verify_e2e.py --test matmul_2x2
  python tools/verify_e2e.py --test constant_fold
  python tools/verify_e2e.py --all
"""

import argparse
import os
import shutil
import subprocess
import sys
from typing import Optional

import numpy as np


def find_tool(name: str, env_var: str, fallback_relpath: str) -> str:
    """Locate a tool binary: env var > PATH > fallback relative path."""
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
    raise FileNotFoundError(f"Cannot find {name}. Set {env_var} or ensure it's in PATH.")


def find_mlir_opt() -> str:
    return find_tool("mlir-opt", "MLIR_OPT", "bin/mlir-opt")


def find_mlir_runner() -> str:
    return find_tool("mlir-runner", "MLIR_RUNNER", "bin/mlir-runner")


def find_mycompiler_opt() -> str:
    build_dir = os.environ.get(
        "MYCOMPILER_BUILD_DIR",
        os.path.join(os.path.dirname(__file__), "..", "build", "mycompiler"),
    )
    path = os.path.join(build_dir, "tools", "mycompiler-opt", "mycompiler-opt")
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"Cannot find mycompiler-opt at {path}. "
            "Set MYCOMPILER_BUILD_DIR or build first."
        )
    return path


def run_opt(mlir_text: str, pipeline: Optional[str] = None) -> str:
    """Run mycompiler-opt on MLIR text, return optimized MLIR."""
    mycompiler_opt = find_mycompiler_opt()
    if pipeline is None:
        pipeline = (
            "mini-fusion,mini-lower-to-linalg,linalg-fuse-generic,"
            "canonicalize,cse,remove-dead-values"
        )
    proc = subprocess.run(
        [mycompiler_opt, "--pass-pipeline", f"builtin.module({pipeline})"],
        input=mlir_text,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"mycompiler-opt failed:\n{proc.stderr}")
    return proc.stdout


_LOWER_PIPELINE = (
    "one-shot-bufferize{bufferize-function-boundaries=1},"
    "convert-linalg-to-loops,"
    "convert-scf-to-cf,"
    "arith-expand,"
    "convert-to-llvm,"
    "reconcile-unrealized-casts"
)


def lower_and_jit(mlir_text: str, entry_type: str = "f32") -> float:
    """Lower optimized MLIR to LLVM dialect via mlir-opt, then JIT via mlir-runner."""
    mlir_opt = find_mlir_opt()
    mlir_runner = find_mlir_runner()

    proc1 = subprocess.run(
        [mlir_opt, "--pass-pipeline", f"builtin.module({_LOWER_PIPELINE})"],
        input=mlir_text,
        capture_output=True,
        text=True,
    )
    if proc1.returncode != 0:
        raise RuntimeError(f"mlir-opt lowering failed:\n{proc1.stderr}")

    proc2 = subprocess.run(
        [mlir_runner, "--entry-point-result", entry_type],
        input=proc1.stdout,
        capture_output=True,
        text=True,
    )
    if proc2.returncode != 0:
        raise RuntimeError(f"mlir-runner failed:\n{proc2.stderr}")
    stdout = proc2.stdout.strip()
    try:
        return float(stdout)
    except ValueError:
        raise RuntimeError(f"Cannot parse mlir-runner output as float: {stdout!r}")


def verify_mlir(mlir_text: str, expected: float, *,
                pipeline: Optional[str] = None) -> bool:
    """Full pipeline: optimize → lower → JIT → compare."""
    optimized = run_opt(mlir_text, pipeline)
    result = lower_and_jit(optimized)
    rtol = 1e-4
    atol = 1e-5
    ok = bool(np.allclose(result, expected, rtol=rtol, atol=atol))
    if ok:
        print(f"  PASS: result={result}, expected={expected}, "
              f"diff={abs(result - expected):.2e}")
    else:
        print(f"  FAIL: result={result}, expected={expected}, "
              f"diff={abs(result - expected):.2e}")
    return ok


# ---------------------------------------------------------------------------
# Test definitions
# Each test is an (mlir_text, expected_value) pair.
# ---------------------------------------------------------------------------

def test_matmul_2x2():
    """2x2 matmul: [[1,2],[3,4]] x [[5,6],[7,8]] — extract D[0,1] = 22.0."""
    mlir = """\
func.func @main() -> f32 {
  %A = arith.constant dense<[[1.0, 2.0], [3.0, 4.0]]> : tensor<2x2xf32>
  %B = arith.constant dense<[[5.0, 6.0], [7.0, 8.0]]> : tensor<2x2xf32>
  %C = tensor.empty() : tensor<2x2xf32>
  %D = linalg.matmul ins(%A, %B : tensor<2x2xf32>, tensor<2x2xf32>)
                     outs(%C : tensor<2x2xf32>) -> tensor<2x2xf32>
  %c0 = arith.constant 0 : index
  %c1 = arith.constant 1 : index
  %result = tensor.extract %D[%c0, %c1] : tensor<2x2xf32>
  return %result : f32
}"""
    return verify_mlir(mlir, 22.0, pipeline="canonicalize,cse")


def test_constant_fold():
    """Constant folding: 1.0 + 2.0 + 3.0 = 6.0."""
    mlir = """\
func.func @main() -> f32 {
  %c1 = arith.constant 1.0 : f32
  %c2 = arith.constant 2.0 : f32
  %add = arith.addf %c1, %c2 : f32
  %c3 = arith.constant 3.0 : f32
  %add2 = arith.addf %add, %c3 : f32
  return %add2 : f32
}"""
    return verify_mlir(mlir, 6.0, pipeline="canonicalize,cse")


_MINI_PIPELINE = (
    "mini-lower-to-linalg,"
    "func.func(linalg-fuse-generic),canonicalize,cse"
)


def test_linear_relu():
    """Linear(1x2→1x1) + ReLU. Input [1,2], weight [[1],[1]], bias 0.5.
    linear = 1*1+2*1+0.5 = 3.5, relu(3.5) = 3.5."""
    mlir = """\
func.func @main() -> f32 {
  %input = arith.constant dense<[[1.0, 2.0]]> : tensor<1x2xf32>
  %0 = "mini.linear"(%input) {weight = dense<[[1.0], [1.0]]> : tensor<2x1xf32>, bias = dense<0.5> : tensor<1xf32>, weight_name = "w", bias_name = "b"} : (tensor<1x2xf32>) -> tensor<1x1xf32>
  %1 = "mini.relu"(%0) : (tensor<1x1xf32>) -> tensor<1x1xf32>
  %c0 = arith.constant 0 : index
  %result = tensor.extract %1[%c0, %c0] : tensor<1x1xf32>
  return %result : f32
}"""
    return verify_mlir(mlir, 3.5, pipeline=_MINI_PIPELINE)


def test_tiny_mlp():
    """3-layer MLP: 2→3→2→1, all weights=1.0, last bias=1.0.
    L1: [1,2]×ones(2,3)=[3,3,3]→relu→[3,3,3]
    L2: [3,3,3]×ones(3,2)=[9,9]→relu→[9,9]
    L3: [9,9]×ones(2,1)+[1]=[19]
    Expected: 19.0."""
    mlir = """\
func.func @main() -> f32 {
  %input = arith.constant dense<[[1.0, 2.0]]> : tensor<1x2xf32>
  %0 = "mini.linear"(%input) {weight = dense<1.0> : tensor<2x3xf32>, bias = dense<0.0> : tensor<3xf32>, weight_name = "w1", bias_name = "b1"} : (tensor<1x2xf32>) -> tensor<1x3xf32>
  %1 = "mini.relu"(%0) : (tensor<1x3xf32>) -> tensor<1x3xf32>
  %2 = "mini.linear"(%1) {weight = dense<1.0> : tensor<3x2xf32>, bias = dense<0.0> : tensor<2xf32>, weight_name = "w2", bias_name = "b2"} : (tensor<1x3xf32>) -> tensor<1x2xf32>
  %3 = "mini.relu"(%2) : (tensor<1x2xf32>) -> tensor<1x2xf32>
  %4 = "mini.linear"(%3) {weight = dense<1.0> : tensor<2x1xf32>, bias = dense<1.0> : tensor<1xf32>, weight_name = "w3", bias_name = "b3"} : (tensor<1x2xf32>) -> tensor<1x1xf32>
  %c0 = arith.constant 0 : index
  %result = tensor.extract %4[%c0, %c0] : tensor<1x1xf32>
  return %result : f32
}"""
    return verify_mlir(mlir, 19.0, pipeline=_MINI_PIPELINE)


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

ALL_TESTS = {
    "matmul_2x2": test_matmul_2x2,
    "constant_fold": test_constant_fold,
    "linear_relu": test_linear_relu,
    "tiny_mlp": test_tiny_mlp,
}


def main():
    parser = argparse.ArgumentParser(
        description="mycompiler end-to-end integration verification"
    )
    parser.add_argument(
        "--test", type=str, help="Run a specific test by name"
    )
    parser.add_argument(
        "--all", action="store_true", help="Run all e2e tests"
    )
    parser.add_argument(
        "--list", action="store_true", help="List all available tests"
    )
    args = parser.parse_args()

    if args.list:
        print("Available e2e tests:")
        for name in ALL_TESTS:
            print(f"  {name}")
        return 0

    if args.test:
        if args.test not in ALL_TESTS:
            print(f"Unknown test: {args.test}", file=sys.stderr)
            print(f"Available: {', '.join(ALL_TESTS)}", file=sys.stderr)
            return 1
        print(f"Running: {args.test}")
        ok = ALL_TESTS[args.test]()
        return 0 if ok else 1

    if args.all:
        passed = 0
        failed = 0
        for name, fn in ALL_TESTS.items():
            print(f"Running: {name}")
            try:
                ok = fn()
            except Exception as e:
                print(f"  ERROR: {e}")
                ok = False
            if ok:
                passed += 1
            else:
                failed += 1
        print(f"\nResults: {passed} passed, {failed} failed")
        return 0 if failed == 0 else 1

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
