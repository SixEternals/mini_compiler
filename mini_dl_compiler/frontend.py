from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Tuple

import numpy as np
import torch

from .ir import (AddOp, BatchNormOp, Conv2dOp, FlattenOp, LinearOp,
                  MaxPool2dOp, MiniProgram, ReluOp, TensorDesc)


@dataclass
class FrontendArtifacts:
    program: MiniProgram
    torch_export_ir: str
    torch_aten_op_counts: Dict[str, int]

# 语义约束：没有 tensor_meta 的节点不具备可编译的张量语义
def _shape_of(node: torch.fx.Node) -> Tuple[int, ...]:
    tensor_meta = node.meta.get("tensor_meta")
    if tensor_meta is None:
        raise ValueError(f"Node '{node.name}' is missing tensor metadata")
    
    # 语义约束：当前前端子集只接受 f32
    if tensor_meta.dtype != torch.float32:
        raise NotImplementedError(
            f"Only float32 is supported now, got {tensor_meta.dtype} in '{node.name}'"
        )
    return tuple(int(d) for d in tensor_meta.shape)


def _as_node(value: object, ctx: str) -> torch.fx.Node:
    if not isinstance(value, torch.fx.Node):
        raise ValueError(f"{ctx} is not a graph node: {value!r}")
    return value


def _count_aten_ops(exported: torch.export.ExportedProgram) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for node in exported.graph_module.graph.nodes:
        if node.op != "call_function":
            continue
        key = str(node.target)
        counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))


def _to_program(exported: torch.export.ExportedProgram) -> MiniProgram:
    tensors = {}
    for node in exported.graph_module.graph.nodes:
        # 语义约束：只有 tensor 节点进入值域（tensors 表）
        if "tensor_meta" not in node.meta:
            continue
        tensors[node.name] = TensorDesc(name=node.name, shape=_shape_of(node), dtype="f32")

    # 语义约束：函数边界目前只接受单输入
    if len(exported.graph_signature.user_inputs) != 1:
        raise NotImplementedError("Only one user input tensor is supported now")
    input_name = exported.graph_signature.user_inputs[0]

    # 语义约束：输入值必须能在值域中定位到张量信息
    if input_name not in tensors:
        raise ValueError(f"Input tensor '{input_name}' has no metadata")

    params = {}
    # 语义约束：参数从 graph_signature.inputs_to_parameters 收集
    for placeholder_name, state_name in exported.graph_signature.inputs_to_parameters.items():
        p = exported.state_dict[state_name].detach().cpu().contiguous()
        if p.dtype != torch.float32:
            raise NotImplementedError(
                f"Only float32 parameters are supported now, got {p.dtype} in '{state_name}'"
            )
        params[placeholder_name] = p.numpy().astype(np.float32, copy=False)

    # 语义约束：buffer 从 graph_signature.inputs_to_buffers 收集
    # （例如 batch_norm 的 running_mean / running_var）
    for placeholder_name, buffer_name in exported.graph_signature.inputs_to_buffers.items():
        b = exported.state_dict[buffer_name].detach().cpu().contiguous()
        if b.dtype != torch.float32:
            raise NotImplementedError(
                f"Only float32 buffers are supported now, got {b.dtype} in '{buffer_name}'"
            )
        params[placeholder_name] = b.numpy().astype(np.float32, copy=False)

    ops = []
    output_name = ""
    for node in exported.graph_module.graph.nodes:
        # 语义约束：计算节点只接受 call_function 形式
        if node.op == "call_function":
            target = str(node.target)
            # 语义约束：白名单算子仅支持
            # aten.linear.default / aten.relu.default / aten.add.Tensor
            if target == "aten.linear.default":
                # 语义约束：linear 的输入/权重/偏置都必须是图节点
                x_node = _as_node(node.args[0], f"{node.name}.input")
                w_node = _as_node(node.args[1], f"{node.name}.weight")
                b_node = _as_node(node.args[2], f"{node.name}.bias")

                x_shape = tensors[x_node.name].shape
                w_shape = tensors[w_node.name].shape
                b_shape = tensors[b_node.name].shape
                y_shape = tensors[node.name].shape

                # 语义约束：仅支持 rank-2 输入输出、rank-2 权重、rank-1 bias
                if len(x_shape) != 2 or len(w_shape) != 2 or len(b_shape) != 1 or len(y_shape) != 2:
                    raise NotImplementedError(
                        f"Only rank-2 linear is supported now, got "
                        f"x={x_shape}, w={w_shape}, b={b_shape}, y={y_shape}"
                    )
                batch, in_features = x_shape
                out_features, w_in_features = w_shape

                # 语义约束：linear 的维度关系必须一致
                # y=(batch,out_features), w=(out_features,in_features), b=(out_features)
                if b_shape[0] != out_features or y_shape != (batch, out_features):
                    raise ValueError(
                        f"Linear shape mismatch in '{node.name}': "
                        f"x={x_shape}, w={w_shape}, b={b_shape}, y={y_shape}"
                    )
                if in_features != w_in_features:
                    raise ValueError(
                        f"Linear in_features mismatch in '{node.name}': {in_features} vs {w_in_features}"
                    )

                ops.append(
                    LinearOp(
                        name=node.name,
                        input_name=x_node.name,
                        output_name=node.name,
                        weight_name=w_node.name,
                        bias_name=b_node.name,
                    )
                )
            elif target == "aten.relu.default":
                # 语义约束：relu 保持 shape 不变
                x_node = _as_node(node.args[0], f"{node.name}.input")
                if tensors[x_node.name].shape != tensors[node.name].shape:
                    raise ValueError(
                        f"ReLU shape mismatch in '{node.name}': "
                        f"{tensors[x_node.name].shape} vs {tensors[node.name].shape}"
                    )
                ops.append(
                    ReluOp(
                        name=node.name,
                        input_name=x_node.name,
                        output_name=node.name,
                    )
                )
            elif target == "aten.add.Tensor":
                lhs_node = _as_node(node.args[0], f"{node.name}.lhs")
                rhs_node = _as_node(node.args[1], f"{node.name}.rhs")
                lhs_shape = tensors[lhs_node.name].shape
                rhs_shape = tensors[rhs_node.name].shape
                out_shape = tensors[node.name].shape
                # 语义约束：当前 add 不支持广播，只允许 same-shape
                if lhs_shape != rhs_shape or lhs_shape != out_shape:
                    raise NotImplementedError(
                        f"Only same-shape add is supported now, got "
                        f"lhs={lhs_shape}, rhs={rhs_shape}, out={out_shape}"
                    )
                ops.append(
                    AddOp(
                        name=node.name,
                        lhs_name=lhs_node.name,
                        rhs_name=rhs_node.name,
                        output_name=node.name,
                    )
                )
            elif target == "aten.flatten.using_ints":
                x_node = _as_node(node.args[0], f"{node.name}.input")
                start_dim = int(node.args[1])
                end_dim = int(node.args[2])
                ops.append(
                    FlattenOp(
                        name=node.name,
                        input_name=x_node.name,
                        output_name=node.name,
                        start_dim=start_dim,
                        end_dim=end_dim,
                    )
                )
            elif target in ("aten.convolution.default", "aten.conv2d.default"):
                x_node = _as_node(node.args[0], f"{node.name}.input")
                w_node = _as_node(node.args[1], f"{node.name}.weight")
                b_node = _as_node(node.args[2], f"{node.name}.bias") if node.args[2] is not None else None
                stride = tuple(int(s) for s in node.args[3])
                padding = tuple(int(p) for p in node.args[4])
                # args[5]=dilation, args[6]=transposed, args[7]=output_padding, args[8]=groups
                groups = int(node.args[8]) if len(node.args) > 8 else 1

                # Infer kernel_size from weight shape
                w_shape = tensors[w_node.name].shape
                if len(w_shape) == 4:  # OIWH or OCHW format
                    kernel_size = (int(w_shape[2]), int(w_shape[3]))

                bias_name = b_node.name if b_node is not None else ""
                if b_node is None:
                    # Create zero bias as a param if no bias
                    out_channels = w_shape[0]
                    zero_bias = np.zeros(out_channels, dtype=np.float32)
                    bias_name = f"{node.name}_zero_bias"
                    params[bias_name] = zero_bias

                ops.append(
                    Conv2dOp(
                        name=node.name,
                        input_name=x_node.name,
                        output_name=node.name,
                        weight_name=w_node.name,
                        bias_name=bias_name,
                        kernel_size=kernel_size,
                        stride=stride,
                        padding=padding,
                        groups=groups,
                    )
                )
            elif target in ("aten.max_pool2d_with_indices.default", "aten.max_pool2d.default"):
                x_node = _as_node(node.args[0], f"{node.name}.input")
                kernel_size = tuple(int(k) for k in node.args[1])
                stride = tuple(int(s) for s in node.args[2]) if len(node.args) > 2 else kernel_size
                padding = tuple(int(p) for p in node.args[3]) if len(node.args) > 3 else (0, 0)
                ops.append(
                    MaxPool2dOp(
                        name=node.name,
                        input_name=x_node.name,
                        output_name=node.name,
                        kernel_size=kernel_size,
                        stride=stride,
                        padding=padding,
                    )
                )
            elif target in ("aten._native_batch_norm_legit_functional.default",
                          "aten.batch_norm.default",
                          "aten._native_batch_norm_legit_no_training.default"):
                x_node = _as_node(node.args[0], f"{node.name}.input")
                w_node = _as_node(node.args[1], f"{node.name}.weight")
                b_node = _as_node(node.args[2], f"{node.name}.bias")
                rm_node = _as_node(node.args[3], f"{node.name}.running_mean")
                rv_node = _as_node(node.args[4], f"{node.name}.running_var")
                eps = float(node.args[7]) if len(node.args) > 7 else 1e-5
                ops.append(
                    BatchNormOp(
                        name=node.name,
                        input_name=x_node.name,
                        output_name=node.name,
                        weight_name=w_node.name,
                        bias_name=b_node.name,
                        running_mean_name=rm_node.name,
                        running_var_name=rv_node.name,
                        eps=eps,
                    )
                )
            else:
                # 语义约束：非白名单算子直接拒绝，避免语义泄漏到后续 pass
                raise NotImplementedError(
                    f"Unsupported op '{target}'. Current supported ops: "
                    "aten.linear.default, aten.relu.default, aten.add.Tensor, "
                    "aten.flatten.using_ints, aten.convolution.default, "
                    "aten.max_pool2d_with_indices.default, aten.batch_norm.default"
                )
        elif node.op == "output":
            ret = node.args[0]
            if isinstance(ret, (tuple, list)):
                # 语义约束：目前只接受单输出 tensor
                if len(ret) != 1:
                    raise NotImplementedError("Only single output tensor is supported now")
                ret = ret[0]
            out_node = _as_node(ret, "graph.output")
            output_name = out_node.name

    # 语义约束：必须存在输出节点
    if not output_name:
        raise ValueError("No output node found")
    # 语义约束：输出值必须在值域中可解析
    if output_name not in tensors:
        raise ValueError(f"Output tensor '{output_name}' has no metadata")

    return MiniProgram(
        tensors=tensors,
        params=params,
        input_name=input_name,
        output_name=output_name,
        ops=ops,
    )


def export_to_program_with_artifacts(
    model: torch.nn.Module, example_input: torch.Tensor
) -> FrontendArtifacts:
    if example_input.dtype != torch.float32:
        raise NotImplementedError("Only float32 input is supported now")

    model = model.eval().cpu()
    example_input = example_input.detach().cpu().contiguous()
    exported = torch.export.export(model, (example_input,))
    program = _to_program(exported)
    return FrontendArtifacts(
        program=program,
        torch_export_ir=str(exported.graph_module.graph),
        torch_aten_op_counts=_count_aten_ops(exported),
    )


def export_to_program(model: torch.nn.Module, example_input: torch.Tensor) -> MiniProgram:
    return export_to_program_with_artifacts(model, example_input).program
