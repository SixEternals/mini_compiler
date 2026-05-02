from __future__ import annotations

import re

import numpy as np

from .ir import (AddOp, BatchNormOp, Conv2dOp, FlattenOp, LinearOp,
                  MaxPool2dOp, MiniProgram, ReluOp, TensorDesc)

# SSA名字合法化
def _sanitize_ssa(name: str) -> str:
    out = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    if not out:
        out = "v"
    if out[0].isdigit():
        out = f"v_{out}"
    return out

# 把TensorDesc(shape, dtype)转换为tensor<...>文本
def _tensor_type(desc: TensorDesc) -> str:
    shape = "x".join(str(d) for d in desc.shape)
    return f"tensor<{shape}x{desc.dtype}>"

# 参数常量转DenseAttr
def _format_float(value: float) -> str:
    if np.isnan(value):
        return "nan"
    if np.isposinf(value):
        return "inf"
    if np.isneginf(value):
        return "-inf"
    return f"{float(value):.9g}"


def _dense_values(data: np.ndarray) -> str:
    arr = np.asarray(data, dtype=np.float32)
    if arr.ndim == 0:
        return _format_float(float(arr))
    parts = [_dense_values(sub) for sub in arr]
    return "[" + ", ".join(parts) + "]"


def _dense_attr(data: np.ndarray) -> str:
    arr = np.asarray(data, dtype=np.float32)
    shape = "x".join(str(int(v)) for v in arr.shape)
    return f"dense<{_dense_values(arr)}> : tensor<{shape}xf32>"

# 主入口，输入MiniProgram，输出字符串。（最后会被写到model.mini.mlir）
def emit_mlir(program: MiniProgram) -> str: 
    lines = []
    lines.append("module {") 
    input_desc = program.tensors[program.input_name]
    output_desc = program.tensors[program.output_name]
    lines.append(
        f"  func.func @main(%arg0: {_tensor_type(input_desc)}) -> {_tensor_type(output_desc)} {{"
    )

    # 值名 -> SSA的映射表，然后便利program.ops
    value_map = {program.input_name: "%arg0"}
    for op in program.ops: # 下面会检查LinearOp, ReluOp, AddOp
        if isinstance(op, LinearOp):  # 检查参数是否存在
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            if op.weight_name not in program.params or op.bias_name not in program.params:
                raise KeyError(
                    f"Missing linear parameter in program.params: "
                    f"weight={op.weight_name}, bias={op.bias_name}"
                )
            weight_attr = _dense_attr(program.params[op.weight_name])
            bias_attr = _dense_attr(program.params[op.bias_name])
            lines.append( # 再写出mlir.linear，并把weight/bias写出dense attr，同时保留其名字
                f'    {ssa} = "mini.linear"({value_map[op.input_name]}) '
                f'{{weight = {weight_attr}, bias = {bias_attr}, '
                f'weight_name = "{op.weight_name}", bias_name = "{op.bias_name}"}} '
                f": ({_tensor_type(in_desc)}) -> {_tensor_type(out_desc)}"
            )
        elif isinstance(op, ReluOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            lines.append(
                f'    {ssa} = "mini.relu"({value_map[op.input_name]}) '
                f": ({_tensor_type(in_desc)}) -> {_tensor_type(out_desc)}"
            )
        elif isinstance(op, AddOp):
            lhs_desc = program.tensors[op.lhs_name]
            rhs_desc = program.tensors[op.rhs_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            lines.append(
                f'    {ssa} = "mini.add"({value_map[op.lhs_name]}, {value_map[op.rhs_name]}) '
                f": ({_tensor_type(lhs_desc)}, {_tensor_type(rhs_desc)}) -> {_tensor_type(out_desc)}"
            )
        elif isinstance(op, FlattenOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            lines.append(
                f'    {ssa} = "mini.flatten"({value_map[op.input_name]}) '
                f'{{start_dim = {op.start_dim}, end_dim = {op.end_dim}}} '
                f": ({_tensor_type(in_desc)}) -> {_tensor_type(out_desc)}"
            )
        elif isinstance(op, Conv2dOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            if op.weight_name not in program.params or op.bias_name not in program.params:
                raise KeyError(
                    f"Missing conv2d parameter in program.params: "
                    f"weight={op.weight_name}, bias={op.bias_name}"
                )
            weight_attr = _dense_attr(program.params[op.weight_name])
            bias_attr = _dense_attr(program.params[op.bias_name])
            lines.append(
                f'    {ssa} = "mini.conv2d"({value_map[op.input_name]}) '
                f'{{weight = {weight_attr}, bias = {bias_attr}, '
                f'kernel_size = {list(op.kernel_size)}, '
                f'stride = {list(op.stride)}, '
                f'padding = {list(op.padding)}, '
                f'groups = {op.groups}, '
                f'weight_name = "{op.weight_name}", bias_name = "{op.bias_name}"}} '
                f": ({_tensor_type(in_desc)}) -> {_tensor_type(out_desc)}"
            )
        elif isinstance(op, BatchNormOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            param_names = [
                op.weight_name, op.bias_name,
                op.running_mean_name, op.running_var_name,
            ]
            for pn in param_names:
                if pn not in program.params:
                    raise KeyError(f"Missing batch_norm parameter: {pn}")
            weight_attr = _dense_attr(program.params[op.weight_name])
            bias_attr = _dense_attr(program.params[op.bias_name])
            rm_attr = _dense_attr(program.params[op.running_mean_name])
            rv_attr = _dense_attr(program.params[op.running_var_name])
            lines.append(
                f'    {ssa} = "mini.batch_norm"({value_map[op.input_name]}) '
                f'{{weight = {weight_attr}, bias = {bias_attr}, '
                f'running_mean = {rm_attr}, running_var = {rv_attr}, '
                f'eps = {op.eps:f}, '
                f'weight_name = "{op.weight_name}", bias_name = "{op.bias_name}"}} '
                f": ({_tensor_type(in_desc)}) -> {_tensor_type(out_desc)}"
            )
        elif isinstance(op, MaxPool2dOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            ssa = f"%{_sanitize_ssa(op.output_name)}"
            value_map[op.output_name] = ssa
            lines.append(
                f'    {ssa} = "mini.max_pool2d"({value_map[op.input_name]}) '
                f'{{kernel_size = {list(op.kernel_size)}, '
                f'stride = {list(op.stride)}, '
                f'padding = {list(op.padding)}}} '
                f": ({_tensor_type(in_desc)}) -> {_tensor_type(out_desc)}"
            )
        else:
            raise TypeError(f"Unknown op type: {type(op)}")

    lines.append(f"    return {value_map[program.output_name]} : {_tensor_type(output_desc)}")
    lines.append("  }")
    lines.append("}")
    return "\n".join(lines) + "\n"
