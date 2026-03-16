from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import torch

from .frontend import export_to_program
from .lowered_mlir_parser import parse_lowered_mlir_file
from .llvm_backend import compile_shared_library, emit_c_source, emit_cuda_source
from .mlir_opt import (
    run_first_mlir_optimization,
    run_lower_to_func_calls,
    run_lower_to_std_tensor,
    run_lower_to_std_tensor_dynamic,
    run_std_tensor_to_std_memref,
)
from .mlir_emitter import emit_mlir

Backend = Literal["cpu", "cuda"]


@dataclass
class CompileArtifacts:
    output_dir: Path
    mlir_path: Path
    mlir_opt_path: Path | None
    mlir_lowered_path: Path
    mlir_std_tensor_path: Path | None
    mlir_std_memref_path: Path | None
    mlir_std_tensor_dynamic_path: Path | None
    mlir_std_memref_dynamic_path: Path | None
    mlir_opt_report_path: Path | None
    source_path: Path
    so_path: Path
    meta_path: Path
    backend: Backend


def compile_model(
    model: torch.nn.Module,
    example_input: torch.Tensor,
    output_dir: str | Path,
    backend: Backend = "cpu",
    cuda_arch: str = "sm_89",
    enable_mlir_first_opt: bool = True,
    emit_std_mlir: bool = False,
    emit_std_mlir_dynamic: bool = False,
    llvm_project_root: str | Path = "/root/llvm-project",
) -> CompileArtifacts:
    if backend not in {"cpu", "cuda"}:
        raise ValueError(f"Unknown backend: {backend}")

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    program = export_to_program(model, example_input)

    mlir_path = out_dir / "model.mini.mlir"
    mlir_opt_path = out_dir / "model.mini.opt.mlir"
    mlir_lowered_path = out_dir / "model.mini.lowered.mlir"
    mlir_std_tensor_path = out_dir / "model.std.tensor.mlir"
    mlir_std_memref_path = out_dir / "model.std.memref.mlir"
    mlir_std_tensor_dynamic_path = out_dir / "model.std.tensor.dynamic.mlir"
    mlir_std_memref_dynamic_path = out_dir / "model.std.memref.dynamic.mlir"
    mlir_opt_report_path = out_dir / "mlir_first_opt_report.txt"
    source_path = out_dir / ("model.cu" if backend == "cuda" else "model.c")
    so_path = out_dir / "model.so"
    meta_path = out_dir / "metadata.json"

    mlir_path.write_text(emit_mlir(program), encoding="utf-8")
    if enable_mlir_first_opt:
        run_first_mlir_optimization(
            input_mlir=mlir_path,
            output_mlir=mlir_opt_path,
            report_path=mlir_opt_report_path,
            llvm_project_root=Path(llvm_project_root),
            repo_root=Path(__file__).resolve().parents[1],
        )
        lowering_input = mlir_opt_path
    else:
        mlir_opt_path = None
        mlir_opt_report_path = None
        lowering_input = mlir_path

    run_lower_to_func_calls(
        input_mlir=lowering_input,
        output_mlir=mlir_lowered_path,
        llvm_project_root=Path(llvm_project_root),
        repo_root=Path(__file__).resolve().parents[1],
        skip_first_optimize=True,
    )

    if emit_std_mlir:
        run_lower_to_std_tensor(
            input_mlir=lowering_input,
            output_mlir=mlir_std_tensor_path,
            llvm_project_root=Path(llvm_project_root),
            repo_root=Path(__file__).resolve().parents[1],
            skip_first_optimize=True,
        )
        run_std_tensor_to_std_memref(
            input_mlir=mlir_std_tensor_path,
            output_mlir=mlir_std_memref_path,
            llvm_project_root=Path(llvm_project_root),
        )
    else:
        mlir_std_tensor_path = None
        mlir_std_memref_path = None

    if emit_std_mlir_dynamic:
        run_lower_to_std_tensor_dynamic(
            input_mlir=lowering_input,
            output_mlir=mlir_std_tensor_dynamic_path,
            llvm_project_root=Path(llvm_project_root),
            repo_root=Path(__file__).resolve().parents[1],
            skip_first_optimize=True,
        )
        run_std_tensor_to_std_memref(
            input_mlir=mlir_std_tensor_dynamic_path,
            output_mlir=mlir_std_memref_dynamic_path,
            llvm_project_root=Path(llvm_project_root),
        )
    else:
        mlir_std_tensor_dynamic_path = None
        mlir_std_memref_dynamic_path = None

    backend_program = parse_lowered_mlir_file(mlir_lowered_path, params=program.params)

    if backend == "cuda":
        source_path.write_text(emit_cuda_source(backend_program), encoding="utf-8")
    else:
        source_path.write_text(emit_c_source(backend_program), encoding="utf-8")

    metadata = {
        "input_name": backend_program.input_name,
        "output_name": backend_program.output_name,
        "input_shape": list(backend_program.tensors[backend_program.input_name].shape),
        "output_shape": list(backend_program.tensors[backend_program.output_name].shape),
        "supported_ops": [
            "aten.linear.default",
            "aten.relu.default",
            "aten.add.Tensor",
            "mini.linear_relu",
            "mini.add_relu",
        ],
        "backend": backend,
        "cuda_arch": cuda_arch if backend == "cuda" else None,
        "mlir_first_opt_enabled": enable_mlir_first_opt,
        "backend_ir_source": str(mlir_lowered_path),
    }
    meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    compile_shared_library(source_path, so_path, backend=backend, cuda_arch=cuda_arch)

    return CompileArtifacts(
        output_dir=out_dir,
        mlir_path=mlir_path,
        mlir_opt_path=mlir_opt_path,
        mlir_lowered_path=mlir_lowered_path,
        mlir_std_tensor_path=mlir_std_tensor_path,
        mlir_std_memref_path=mlir_std_memref_path,
        mlir_std_tensor_dynamic_path=mlir_std_tensor_dynamic_path,
        mlir_std_memref_dynamic_path=mlir_std_memref_dynamic_path,
        mlir_opt_report_path=mlir_opt_report_path,
        source_path=source_path,
        so_path=so_path,
        meta_path=meta_path,
        backend=backend,
    )
