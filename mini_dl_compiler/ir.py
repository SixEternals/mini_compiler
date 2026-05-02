from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple, Union

import numpy as np


Shape = Tuple[int, ...]


@dataclass(frozen=True)
class TensorDesc:
    name: str
    shape: Shape
    dtype: str = "f32"

    @property
    def numel(self) -> int:
        result = 1
        for dim in self.shape:
            result *= int(dim)
        return result


@dataclass(frozen=True)
class LinearOp:
    name: str
    input_name: str
    output_name: str
    weight_name: str
    bias_name: str


@dataclass(frozen=True)
class ReluOp:
    name: str
    input_name: str
    output_name: str


@dataclass(frozen=True)
class AddOp:
    name: str
    lhs_name: str
    rhs_name: str
    output_name: str


@dataclass(frozen=True)
class FlattenOp:
    name: str
    input_name: str
    output_name: str
    start_dim: int
    end_dim: int


@dataclass(frozen=True)
class Conv2dOp:
    name: str
    input_name: str
    output_name: str
    weight_name: str
    bias_name: str
    kernel_size: Tuple[int, int]
    stride: Tuple[int, int]
    padding: Tuple[int, int]
    groups: int


@dataclass(frozen=True)
class BatchNormOp:
    name: str
    input_name: str
    output_name: str
    weight_name: str
    bias_name: str
    running_mean_name: str
    running_var_name: str
    eps: float


@dataclass(frozen=True)
class MaxPool2dOp:
    name: str
    input_name: str
    output_name: str
    kernel_size: Tuple[int, int]
    stride: Tuple[int, int]
    padding: Tuple[int, int]


# Deprecated — kept for backward compatibility with old codegen pipeline.
# These are no longer used by the mid-level optimizer.
@dataclass(frozen=True)
class AddReluOp:
    name: str
    lhs_name: str
    rhs_name: str
    output_name: str
    fused_relu: bool = True


@dataclass(frozen=True)
class LinearReluOp:
    name: str
    input_name: str
    output_name: str
    weight_name: str
    bias_name: str
    fused_relu: bool = True


Op = Union[LinearOp, ReluOp, AddOp, FlattenOp, Conv2dOp, BatchNormOp, MaxPool2dOp,
           AddReluOp, LinearReluOp]


@dataclass
class MiniProgram:
    tensors: Dict[str, TensorDesc]
    params: Dict[str, np.ndarray]
    input_name: str
    output_name: str
    ops: List[Op]
