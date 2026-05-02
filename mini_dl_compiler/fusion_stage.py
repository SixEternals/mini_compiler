from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict

import torch

from .frontend import export_to_program_with_artifacts
from .mlir_emitter import emit_mlir
from .mlir_opt import run_first_mlir_optimization, run_lower_to_std_tensor


@dataclass
class FusionStageArtifacts:
    output_dir: Path
    torch_export_ir_path: Path
    torch_aten_report_path: Path
    mlir_path: Path
    mlir_opt_path: Path | None
    mlir_std_tensor_path: Path
    mlir_opt_report_path: Path | None
    fusion_report_path: Path


def _count_mini_ops(mlir_text: str) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for op_name in re.findall(r'"(mini\.[A-Za-z0-9_\.]+)"', mlir_text):
        counts[op_name] = counts.get(op_name, 0) + 1
    return dict(sorted(counts.items()))


def _count_delta(before: Dict[str, int], after: Dict[str, int], key: str) -> int:
    return max(0, before.get(key, 0) - after.get(key, 0))


def run_fusion_stage(
    model: torch.nn.Module,
    example_input: torch.Tensor,
    output_dir: str | Path,
    enable_mlir_first_opt: bool = True,
    llvm_project_root: str | Path = "/root/llvm-project",
) -> FusionStageArtifacts:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    frontend = export_to_program_with_artifacts(model, example_input)

    torch_export_ir_path = out_dir / "model.torch_export.ir.txt"
    torch_aten_report_path = out_dir / "model.torch_aten_op_counts.json"
    mlir_path = out_dir / "model.mini.mlir"
    mlir_opt_path = out_dir / "model.mini.opt.mlir"
    mlir_std_tensor_path = out_dir / "model.std.tensor.mlir"
    mlir_opt_report_path = out_dir / "mlir_first_opt_report.txt"
    fusion_report_path = out_dir / "fusion_stage_report.md"

    torch_export_ir_path.write_text(frontend.torch_export_ir + "\n", encoding="utf-8")
    torch_aten_report_path.write_text(
        json.dumps(frontend.torch_aten_op_counts, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    mlir_text = emit_mlir(frontend.program)
    mlir_path.write_text(mlir_text, encoding="utf-8")

    if enable_mlir_first_opt:
        run_first_mlir_optimization(
            input_mlir=mlir_path,
            output_mlir=mlir_opt_path,
            report_path=mlir_opt_report_path,
            llvm_project_root=Path(llvm_project_root),
            repo_root=Path(__file__).resolve().parents[1],
        )
        std_input = mlir_opt_path
    else:
        mlir_opt_path = None
        mlir_opt_report_path = None
        std_input = mlir_path

    # The stage explicitly controls whether fusion happens in step 1.
    run_lower_to_std_tensor(
        input_mlir=std_input,
        output_mlir=mlir_std_tensor_path,
        llvm_project_root=Path(llvm_project_root),
        repo_root=Path(__file__).resolve().parents[1],
        skip_first_optimize=True,
    )

    mini_before = _count_mini_ops(mlir_text)
    mini_after_text = std_input.read_text(encoding="utf-8")
    mini_after = _count_mini_ops(mini_after_text)
    std_tensor_text = mlir_std_tensor_path.read_text(encoding="utf-8")

    fused_linear_relu = _count_delta(mini_before, mini_after, "mini.linear")
    fused_add_relu = _count_delta(mini_before, mini_after, "mini.add")
    relu_reduction = _count_delta(mini_before, mini_after, "mini.relu")
    linear_relu_increase = max(
        0, mini_after.get("mini.linear_relu", 0) - mini_before.get("mini.linear_relu", 0)
    )
    add_relu_increase = max(
        0, mini_after.get("mini.add_relu", 0) - mini_before.get("mini.add_relu", 0)
    )
    redundant_relu_removed = max(0, relu_reduction - linear_relu_increase - add_relu_increase)

    lines = [
        "# 融合阶段报告（PyTorch 集成链路）",
        "",
        "## 1. 输入来源",
        "- 前端来源：PyTorch `torch.export`",
        f"- torch export IR: `{torch_export_ir_path}`",
        f"- torch ATen 统计: `{torch_aten_report_path}`",
        "",
        "## 2. MLIR 产物",
        f"- Mini MLIR（融合前）: `{mlir_path}`",
        f"- Mini MLIR（融合后）: `{std_input}`",
        f"- 标准方言（linalg/tensor）: `{mlir_std_tensor_path}`",
        "",
        "## 3. 融合统计（mini 方言计数）",
        f"- estimated_fused_linear_relu: {fused_linear_relu}",
        f"- estimated_fused_add_relu: {fused_add_relu}",
        f"- estimated_redundant_relu_removed: {redundant_relu_removed}",
        "",
        "### 3.1 融合前",
    ]
    for key, value in mini_before.items():
        lines.append(f"- {key}: {value}")

    lines += ["", "### 3.2 融合后"]
    for key, value in mini_after.items():
        lines.append(f"- {key}: {value}")

    lines += [
        "",
        "## 4. 阶段验收",
        "- `model.std.tensor.mlir` 是否含 mini 方言: " + ("是" if '"mini.' in std_tensor_text else "否"),
        "- 说明：该阶段目标是 `PyTorch图 -> mini 融合 -> linalg/tensor`，不走独立手写 MLIR 输入。",
    ]

    fusion_report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return FusionStageArtifacts(
        output_dir=out_dir,
        torch_export_ir_path=torch_export_ir_path,
        torch_aten_report_path=torch_aten_report_path,
        mlir_path=mlir_path,
        mlir_opt_path=mlir_opt_path,
        mlir_std_tensor_path=mlir_std_tensor_path,
        mlir_opt_report_path=mlir_opt_report_path,
        fusion_report_path=fusion_report_path,
    )
