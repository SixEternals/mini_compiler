#!/usr/bin/env python3
from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path
import sys
from time import perf_counter

import torch

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mini_dl_compiler import build_model, run_fusion_stage


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run fusion stage only: PyTorch graph -> Mini fusion -> std tensor/linalg."
    )
    parser.add_argument("--out-dir", type=Path, default=Path("build/fusion_stage"))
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
    parser.add_argument(
        "--disable-mlir-first-opt",
        action="store_true",
        help="Disable first fusion pass on mini dialect.",
    )
    parser.add_argument(
        "--llvm-project-root",
        type=Path,
        default=Path("/root/llvm-project"),
        help="Path to llvm-project used to build and link mini-mlir-opt.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)

    base_model = build_model(
        name=args.model,
        in_features=args.in_features,
        hidden_features=args.hidden_features,
        out_features=args.out_features,
        depth=args.depth,
    ).eval()
    model_compile = copy.deepcopy(base_model).cpu().eval()
    input_cpu = torch.randn(args.batch, args.in_features, dtype=torch.float32)

    t0 = perf_counter()
    artifacts = run_fusion_stage(
        model=model_compile,
        example_input=input_cpu,
        output_dir=args.out_dir,
        enable_mlir_first_opt=not args.disable_mlir_first_opt,
        llvm_project_root=args.llvm_project_root,
    )
    t1 = perf_counter()

    aten_counts = json.loads(artifacts.torch_aten_report_path.read_text(encoding="utf-8"))
    std_tensor_text = artifacts.mlir_std_tensor_path.read_text(encoding="utf-8")
    has_mini = '"mini.' in std_tensor_text

    print("=== Fusion Stage Run (PyTorch-integrated) ===")
    print(f"PyTorch version: {torch.__version__}")
    print(f"Model: {args.model}")
    if args.model == "deep_residual_mlp":
        print(f"Model depth: {args.depth}")
    print("")
    print(f"Artifact dir: {artifacts.output_dir}")
    print(f"Torch export IR: {artifacts.torch_export_ir_path}")
    print(f"Torch aten counts: {artifacts.torch_aten_report_path}")
    print(f"Mini-MLIR: {artifacts.mlir_path}")
    if artifacts.mlir_opt_path is not None:
        print(f"Mini-MLIR (optimized): {artifacts.mlir_opt_path}")
    if artifacts.mlir_opt_report_path is not None:
        print(f"MLIR opt report: {artifacts.mlir_opt_report_path}")
    print(f"Std-MLIR (tensor/linalg): {artifacts.mlir_std_tensor_path}")
    print(f"Fusion report: {artifacts.fusion_report_path}")
    print("")
    print("Torch call_function op counts:")
    for key, value in aten_counts.items():
        print(f"- {key}: {value}")
    print("")
    print(f"std_tensor_has_mini_ops = {has_mini}")
    print(f"stage_time_s = {t1 - t0:.6f}")


if __name__ == "__main__":
    main()
