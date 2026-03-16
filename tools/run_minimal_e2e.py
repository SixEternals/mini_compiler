#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
from pathlib import Path
import shutil
import sys
from time import perf_counter

import numpy as np
import torch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mini_dl_compiler import build_model, compile_model, run_compiled


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run minimal E2E DL compiler: PyTorch -> Mini-MLIR -> LLVM(clang/nvcc)."
    )
    parser.add_argument("--out-dir", type=Path, default=Path("build/minimal_e2e"))
    parser.add_argument("--batch", type=int, default=1)
    parser.add_argument(
        "--model",
        choices=["tiny_mlp", "residual_mlp", "deep_residual_mlp"],
        default="tiny_mlp",
    )
    parser.add_argument("--in-features", type=int, default=4)
    parser.add_argument("--hidden-features", type=int, default=8)
    parser.add_argument("--out-features", type=int, default=2)
    parser.add_argument(
        "--depth",
        type=int,
        default=4,
        help="Only used by deep_residual_mlp.",
    )
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--rtol", type=float, default=1e-4)
    parser.add_argument("--atol", type=float, default=1e-5)
    parser.add_argument(
        "--backend",
        choices=["auto", "cpu", "cuda"],
        default="cuda",
        help="Compiled backend. 'cuda' runs generated kernels on NVIDIA GPU.",
    )
    parser.add_argument(
        "--cuda-arch",
        type=str,
        default="sm_89",
        help="CUDA arch passed to nvcc, e.g. sm_89 for RTX 4070 Ti SUPER.",
    )
    parser.add_argument(
        "--reference-device",
        choices=["auto", "cpu", "cuda"],
        default="auto",
        help="Device for PyTorch reference run.",
    )
    parser.add_argument(
        "--disable-mlir-first-opt",
        action="store_true",
        help="Disable first MLIR optimization attempt step.",
    )
    parser.add_argument(
        "--emit-std-mlir",
        action="store_true",
        help="Emit additional standard dialect artifacts (tensor/linalg and scf/memref).",
    )
    parser.add_argument(
        "--emit-std-mlir-dynamic",
        action="store_true",
        help="Emit dynamic-shape friendly standard dialect artifacts (tensor/linalg and scf/memref).",
    )
    parser.add_argument(
        "--llvm-project-root",
        type=Path,
        default=Path("/root/llvm-project"),
        help="Path to llvm-project used to build and link mini-mlir-opt.",
    )
    return parser.parse_args()


def resolve_ref_device(choice: str) -> str:
    if choice == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if choice == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is not available, but --reference-device=cuda was requested")
    return choice


def resolve_backend(choice: str) -> str:
    has_cuda = torch.cuda.is_available()
    has_nvcc = shutil.which("nvcc") is not None
    if choice == "auto":
        if has_cuda and has_nvcc:
            return "cuda"
        return "cpu"
    if choice == "cuda":
        if not has_cuda:
            raise RuntimeError("CUDA is not available, but --backend=cuda was requested")
        if not has_nvcc:
            raise RuntimeError("nvcc is not available in PATH, but --backend=cuda was requested")
    return choice


def main() -> None:
    args = parse_args()
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    ref_device = resolve_ref_device(args.reference_device)
    backend = resolve_backend(args.backend)

    base_model = build_model(
        name=args.model,
        in_features=args.in_features,
        hidden_features=args.hidden_features,
        out_features=args.out_features,
        depth=args.depth,
    ).eval()

    model_compile = copy.deepcopy(base_model).cpu().eval()
    model_ref = copy.deepcopy(base_model).to(ref_device).eval()

    input_cpu = torch.randn(args.batch, args.in_features, dtype=torch.float32)
    input_ref = input_cpu.to(ref_device)

    compile_t0 = perf_counter()
    artifacts = compile_model(
        model_compile,
        input_cpu,
        args.out_dir,
        backend=backend,
        cuda_arch=args.cuda_arch,
        enable_mlir_first_opt=not args.disable_mlir_first_opt,
        emit_std_mlir=args.emit_std_mlir,
        emit_std_mlir_dynamic=args.emit_std_mlir_dynamic,
        llvm_project_root=args.llvm_project_root,
    )
    compile_t1 = perf_counter()

    with torch.no_grad():
        ref_out = model_ref(input_ref).cpu().numpy().astype(np.float32, copy=False)

    run_t0 = perf_counter()
    compiled_out = run_compiled(
        shared_lib=artifacts.so_path,
        input_array=input_cpu.numpy(),
        output_shape=ref_out.shape,
    )
    run_t1 = perf_counter()

    abs_diff = np.abs(compiled_out - ref_out)
    max_abs = float(abs_diff.max(initial=0.0))
    denom = np.maximum(np.abs(ref_out), 1e-12)
    max_rel = float((abs_diff / denom).max(initial=0.0))
    passed = bool(np.allclose(compiled_out, ref_out, rtol=args.rtol, atol=args.atol))

    print("=== Minimal E2E Compiler Run ===")
    print(f"PyTorch version: {torch.__version__}")
    print(f"CUDA available: {torch.cuda.is_available()}")
    print(f"Compiled backend: {backend}")
    print(f"Model: {args.model}")
    if args.model == "deep_residual_mlp":
        print(f"Model depth: {args.depth}")
    if backend == "cuda":
        print(f"CUDA arch: {args.cuda_arch}")
    print(f"Reference device: {ref_device}")
    if torch.cuda.is_available():
        print(f"GPU: {torch.cuda.get_device_name(0)}")
    print("")
    print(f"Artifact dir: {artifacts.output_dir}")
    print(f"Mini-MLIR: {artifacts.mlir_path}")
    if artifacts.mlir_opt_path is not None:
        print(f"Mini-MLIR (optimized): {artifacts.mlir_opt_path}")
    print(f"Mini-MLIR (lowered): {artifacts.mlir_lowered_path}")
    if artifacts.mlir_std_tensor_path is not None:
        print(f"Std-MLIR (tensor/linalg): {artifacts.mlir_std_tensor_path}")
    if artifacts.mlir_std_memref_path is not None:
        print(f"Std-MLIR (scf/memref): {artifacts.mlir_std_memref_path}")
    if artifacts.mlir_std_tensor_dynamic_path is not None:
        print(f"Std-MLIR dynamic (tensor/linalg): {artifacts.mlir_std_tensor_dynamic_path}")
    if artifacts.mlir_std_memref_dynamic_path is not None:
        print(f"Std-MLIR dynamic (scf/memref): {artifacts.mlir_std_memref_dynamic_path}")
    if artifacts.mlir_opt_report_path is not None:
        print(f"MLIR opt report: {artifacts.mlir_opt_report_path}")
    print(f"Generated source: {artifacts.source_path}")
    print(f"Shared lib: {artifacts.so_path}")
    print(f"compile_time_s = {compile_t1 - compile_t0:.6f}")
    print(f"run_time_s = {run_t1 - run_t0:.6f}")
    print("")
    print(f"max_abs_diff = {max_abs:.8e}")
    print(f"max_rel_diff = {max_rel:.8e}")
    print(f"allclose(rtol={args.rtol}, atol={args.atol}) = {passed}")

    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
