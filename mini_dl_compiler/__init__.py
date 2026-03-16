"""Minimal end-to-end DL compiler: PyTorch frontend, Mini-MLIR middle, LLVM backend."""

from .fusion_stage import run_fusion_stage
from .models import DeepResidualMLP, ResidualMLP, TinyMLP, build_model
from .pipeline import compile_model
from .runtime import run_compiled

__all__ = [
    "TinyMLP",
    "ResidualMLP",
    "DeepResidualMLP",
    "build_model",
    "compile_model",
    "run_fusion_stage",
    "run_compiled",
]
