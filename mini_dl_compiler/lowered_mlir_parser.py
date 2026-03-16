from __future__ import annotations

import re
from pathlib import Path
from typing import Dict

import numpy as np

from .ir import AddOp, AddReluOp, LinearOp, LinearReluOp, MiniProgram, ReluOp, TensorDesc

_MAIN_HEADER_RE = re.compile(
    r"func\.func\s+@main\((?P<args>[^)]*)\)\s*->\s*(?P<ret>tensor<[^>]+>)\s*\{"
)
_ARG_RE = re.compile(r"(?P<ssa>%[A-Za-z0-9_.$]+)\s*:\s*(?P<type>tensor<[^>]+>)")
_CALL_RE = re.compile(
    r"^(?P<result>%[A-Za-z0-9_.$]+)\s*=\s*(?:func\.)?call\s+@(?P<callee>[A-Za-z0-9_.$]+)"
    r"\((?P<operands>[^)]*)\)\s*(?P<attrs>\{[^}]*\})?\s*:\s*"
    r"\((?P<input_types>[^)]*)\)\s*->\s*(?P<output_type>tensor<[^>]+>)\s*$"
)
_RETURN_RE = re.compile(r"^return\s+(?P<value>%[A-Za-z0-9_.$]+)\s*:\s*(?P<type>tensor<[^>]+>)$")
_ATTR_RE = re.compile(r"([A-Za-z0-9_.]+)\s*=\s*(\"[^\"]*\"|true|false)")
_TENSOR_TYPE_RE = re.compile(r"tensor<(?:(?P<dims>[0-9?x]+)x)?(?P<dtype>[A-Za-z0-9_]+)>")


def _strip_ssa(ssa_name: str) -> str:
    return ssa_name[1:] if ssa_name.startswith("%") else ssa_name


def _parse_tensor_type(type_text: str) -> tuple[tuple[int, ...], str]:
    text = type_text.replace(" ", "")
    m = _TENSOR_TYPE_RE.fullmatch(text)
    if m is None:
        raise ValueError(f"Unsupported tensor type: {type_text}")
    dims_text = m.group("dims")
    dtype = m.group("dtype")
    if dims_text is None:
        return tuple(), dtype
    dims = dims_text.split("x")
    if any(d == "?" for d in dims):
        raise NotImplementedError(f"Dynamic shape is not supported now: {type_text}")
    return tuple(int(d) for d in dims), dtype


def _parse_attr_dict(attrs_text: str | None) -> dict[str, str | bool]:
    if not attrs_text:
        return {}
    text = attrs_text.strip()
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1].strip()
    result: dict[str, str | bool] = {}
    for key, value in _ATTR_RE.findall(text):
        if value == "true":
            result[key] = True
        elif value == "false":
            result[key] = False
        elif len(value) >= 2 and value[0] == '"' and value[-1] == '"':
            result[key] = value[1:-1]
        else:
            raise ValueError(f"Unsupported attribute value: {value}")
    return result


def _find_main_function_lines(lines: list[str]) -> tuple[str, list[str]]:
    header = ""
    body: list[str] = []
    in_main = False
    for line in lines:
        stripped = line.strip()
        if not in_main:
            if stripped.startswith("func.func @main("):
                in_main = True
                header = stripped
            continue
        if stripped == "}":
            return header, body
        body.append(stripped)
    raise ValueError("Cannot find complete @main function in lowered MLIR")


def parse_lowered_mlir_text(
    lowered_mlir_text: str,
    params: Dict[str, np.ndarray],
) -> MiniProgram:
    lines = lowered_mlir_text.splitlines()
    header, body_lines = _find_main_function_lines(lines)

    header_match = _MAIN_HEADER_RE.match(header)
    if header_match is None:
        raise ValueError(f"Unsupported main function signature: {header}")

    args_text = header_match.group("args").strip()
    args = list(_ARG_RE.finditer(args_text))
    if len(args) != 1:
        raise NotImplementedError(f"Only one main input is supported now, got: {args_text}")
    input_ssa = args[0].group("ssa")
    input_shape, input_dtype = _parse_tensor_type(args[0].group("type"))

    tensors: dict[str, TensorDesc] = {}
    ssa_to_tensor_name: dict[str, str] = {}
    input_name = _strip_ssa(input_ssa)
    tensors[input_name] = TensorDesc(name=input_name, shape=input_shape, dtype=input_dtype)
    ssa_to_tensor_name[input_ssa] = input_name

    ops = []
    return_ssa: str | None = None
    return_shape: tuple[int, ...] | None = None
    return_dtype: str | None = None

    for line in body_lines:
        if not line:
            continue

        ret_match = _RETURN_RE.match(line)
        if ret_match is not None:
            return_ssa = ret_match.group("value")
            return_shape, return_dtype = _parse_tensor_type(ret_match.group("type"))
            continue

        call_match = _CALL_RE.match(line)
        if call_match is None:
            continue

        result_ssa = call_match.group("result")
        callee = call_match.group("callee")
        operands = [
            operand.strip()
            for operand in call_match.group("operands").split(",")
            if operand.strip()
        ]
        attrs = _parse_attr_dict(call_match.group("attrs"))
        out_shape, out_dtype = _parse_tensor_type(call_match.group("output_type"))

        result_name = _strip_ssa(result_ssa)
        tensors[result_name] = TensorDesc(name=result_name, shape=out_shape, dtype=out_dtype)
        ssa_to_tensor_name[result_ssa] = result_name

        if callee.startswith("mini_rt_linear_relu"):
            if len(operands) != 1:
                raise ValueError(f"linear_relu expects 1 operand, got: {operands}")
            weight_name = attrs.get("mini.weight_name", attrs.get("mini.weight"))
            bias_name = attrs.get("mini.bias_name", attrs.get("mini.bias"))
            fused_relu = attrs.get("mini.fused_relu", True)
            if not isinstance(weight_name, str) or not isinstance(bias_name, str):
                raise ValueError(f"Missing mini.weight_name/mini.bias_name attrs in: {line}")
            if weight_name not in params or bias_name not in params:
                raise KeyError(
                    f"Missing parameter for linear_relu op: weight={weight_name}, bias={bias_name}"
                )
            if not isinstance(fused_relu, bool):
                raise ValueError(f"mini.fused_relu must be bool, got: {fused_relu!r}")
            input_name_for_op = ssa_to_tensor_name.get(operands[0])
            if input_name_for_op is None:
                raise ValueError(f"Unknown operand SSA: {operands[0]}")
            ops.append(
                LinearReluOp(
                    name=result_name,
                    input_name=input_name_for_op,
                    output_name=result_name,
                    weight_name=weight_name,
                    bias_name=bias_name,
                    fused_relu=fused_relu,
                )
            )
            continue

        if callee.startswith("mini_rt_linear"):
            if len(operands) != 1:
                raise ValueError(f"linear expects 1 operand, got: {operands}")
            weight_name = attrs.get("mini.weight_name", attrs.get("mini.weight"))
            bias_name = attrs.get("mini.bias_name", attrs.get("mini.bias"))
            if not isinstance(weight_name, str) or not isinstance(bias_name, str):
                raise ValueError(f"Missing mini.weight_name/mini.bias_name attrs in: {line}")
            if weight_name not in params or bias_name not in params:
                raise KeyError(
                    f"Missing parameter for linear op: weight={weight_name}, bias={bias_name}"
                )
            input_name_for_op = ssa_to_tensor_name.get(operands[0])
            if input_name_for_op is None:
                raise ValueError(f"Unknown operand SSA: {operands[0]}")
            ops.append(
                LinearOp(
                    name=result_name,
                    input_name=input_name_for_op,
                    output_name=result_name,
                    weight_name=weight_name,
                    bias_name=bias_name,
                )
            )
            continue

        if callee.startswith("mini_rt_relu"):
            if len(operands) != 1:
                raise ValueError(f"relu expects 1 operand, got: {operands}")
            input_name_for_op = ssa_to_tensor_name.get(operands[0])
            if input_name_for_op is None:
                raise ValueError(f"Unknown operand SSA: {operands[0]}")
            ops.append(
                ReluOp(
                    name=result_name,
                    input_name=input_name_for_op,
                    output_name=result_name,
                )
            )
            continue

        if callee.startswith("mini_rt_add_relu"):
            if len(operands) != 2:
                raise ValueError(f"add_relu expects 2 operands, got: {operands}")
            lhs_name = ssa_to_tensor_name.get(operands[0])
            rhs_name = ssa_to_tensor_name.get(operands[1])
            fused_relu = attrs.get("mini.fused_relu", True)
            if lhs_name is None or rhs_name is None:
                raise ValueError(f"Unknown add_relu operands: {operands}")
            if not isinstance(fused_relu, bool):
                raise ValueError(f"mini.fused_relu must be bool, got: {fused_relu!r}")
            ops.append(
                AddReluOp(
                    name=result_name,
                    lhs_name=lhs_name,
                    rhs_name=rhs_name,
                    output_name=result_name,
                    fused_relu=fused_relu,
                )
            )
            continue

        if callee.startswith("mini_rt_add"):
            if len(operands) != 2:
                raise ValueError(f"add expects 2 operands, got: {operands}")
            lhs_name = ssa_to_tensor_name.get(operands[0])
            rhs_name = ssa_to_tensor_name.get(operands[1])
            if lhs_name is None or rhs_name is None:
                raise ValueError(f"Unknown add operands: {operands}")
            ops.append(
                AddOp(
                    name=result_name,
                    lhs_name=lhs_name,
                    rhs_name=rhs_name,
                    output_name=result_name,
                )
            )
            continue

    if return_ssa is None:
        raise ValueError("Cannot find return op in lowered main function")
    output_name = ssa_to_tensor_name.get(return_ssa)
    if output_name is None:
        raise ValueError(f"Return SSA has no mapped tensor: {return_ssa}")
    if return_shape is not None:
        out_desc = tensors[output_name]
        if out_desc.shape != return_shape or out_desc.dtype != return_dtype:
            raise ValueError(
                f"Return type mismatch: return={return_shape}x{return_dtype}, "
                f"value={out_desc.shape}x{out_desc.dtype}"
            )

    return MiniProgram(
        tensors=tensors,
        params=params,
        input_name=input_name,
        output_name=output_name,
        ops=ops,
    )


def parse_lowered_mlir_file(
    lowered_mlir_path: str | Path,
    params: Dict[str, np.ndarray],
) -> MiniProgram:
    path = Path(lowered_mlir_path)
    text = path.read_text(encoding="utf-8")
    return parse_lowered_mlir_text(text, params=params)
