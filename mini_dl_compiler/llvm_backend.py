from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Literal

import numpy as np

from .ir import AddOp, AddReluOp, LinearOp, LinearReluOp, MiniProgram, ReluOp

Backend = Literal["cpu", "cuda"]


def _sanitize_c_ident(name: str) -> str:
    out = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    if not out:
        out = "v"
    if out[0].isdigit():
        out = f"v_{out}"
    return out


def _param_symbol(param_name: str) -> str:
    return f"param_{_sanitize_c_ident(param_name)}"


def _buffer_name(tensor_name: str) -> str:
    return f"buf_{_sanitize_c_ident(tensor_name)}"


def _format_float(value: float) -> str:
    if np.isnan(value):
        return "NAN"
    if np.isposinf(value):
        return "INFINITY"
    if np.isneginf(value):
        return "-INFINITY"
    return f"{float(value):.9g}f"


def _emit_c_array(symbol: str, data: np.ndarray) -> str:
    flat = np.asarray(data, dtype=np.float32).reshape(-1)
    lines = [f"static const float {symbol}[{flat.size}] = {{"]
    chunk = 8
    for i in range(0, flat.size, chunk):
        items = ", ".join(_format_float(float(v)) for v in flat[i : i + chunk])
        lines.append(f"  {items},")
    lines.append("};")
    return "\n".join(lines)


def emit_c_source(program: MiniProgram) -> str:
    lines = []
    lines.append("#include <stddef.h>")
    lines.append("#include <math.h>")
    lines.append("")

    for name, value in program.params.items():
        lines.append(_emit_c_array(_param_symbol(name), value))
        lines.append("")

    lines.append("void run_inference(const float* input, float* output) {")

    for op in program.ops:
        out_name = op.output_name
        if out_name == program.output_name:
            continue
        desc = program.tensors[out_name]
        lines.append(f"  float {_buffer_name(out_name)}[{desc.numel}];")

    if program.ops:
        lines.append("")

    for op in program.ops:
        if isinstance(op, LinearOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            if len(in_desc.shape) != 2 or len(out_desc.shape) != 2:
                raise NotImplementedError("Only rank-2 linear is supported in backend")

            batch, in_features = in_desc.shape
            _, out_features = out_desc.shape
            src = "input" if op.input_name == program.input_name else _buffer_name(op.input_name)
            dst = "output" if op.output_name == program.output_name else _buffer_name(op.output_name)
            weight = _param_symbol(op.weight_name)
            bias = _param_symbol(op.bias_name)

            lines.append(f"  // {op.name}: linear")
            lines.append(f"  for (int b = 0; b < {batch}; ++b) {{")
            lines.append(f"    for (int o = 0; o < {out_features}; ++o) {{")
            lines.append(f"      float acc = {bias}[o];")
            lines.append(f"      for (int k = 0; k < {in_features}; ++k) {{")
            lines.append(
                f"        acc += {src}[b * {in_features} + k] * {weight}[o * {in_features} + k];"
            )
            lines.append("      }")
            lines.append(f"      {dst}[b * {out_features} + o] = acc;")
            lines.append("    }")
            lines.append("  }")
            lines.append("")
        elif isinstance(op, LinearReluOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            if len(in_desc.shape) != 2 or len(out_desc.shape) != 2:
                raise NotImplementedError("Only rank-2 linear_relu is supported in backend")

            batch, in_features = in_desc.shape
            _, out_features = out_desc.shape
            src = "input" if op.input_name == program.input_name else _buffer_name(op.input_name)
            dst = "output" if op.output_name == program.output_name else _buffer_name(op.output_name)
            weight = _param_symbol(op.weight_name)
            bias = _param_symbol(op.bias_name)

            lines.append(f"  // {op.name}: linear_relu")
            lines.append(f"  for (int b = 0; b < {batch}; ++b) {{")
            lines.append(f"    for (int o = 0; o < {out_features}; ++o) {{")
            lines.append(f"      float acc = {bias}[o];")
            lines.append(f"      for (int k = 0; k < {in_features}; ++k) {{")
            lines.append(
                f"        acc += {src}[b * {in_features} + k] * {weight}[o * {in_features} + k];"
            )
            lines.append("      }")
            if op.fused_relu:
                lines.append("      acc = acc > 0.0f ? acc : 0.0f;")
            lines.append(f"      {dst}[b * {out_features} + o] = acc;")
            lines.append("    }")
            lines.append("  }")
            lines.append("")
        elif isinstance(op, ReluOp):
            desc = program.tensors[op.output_name]
            src = "input" if op.input_name == program.input_name else _buffer_name(op.input_name)
            dst = "output" if op.output_name == program.output_name else _buffer_name(op.output_name)
            lines.append(f"  // {op.name}: relu")
            lines.append(f"  for (int i = 0; i < {desc.numel}; ++i) {{")
            lines.append(f"    float v = {src}[i];")
            lines.append(f"    {dst}[i] = v > 0.0f ? v : 0.0f;")
            lines.append("  }")
            lines.append("")
        elif isinstance(op, AddOp):
            lhs_desc = program.tensors[op.lhs_name]
            rhs_desc = program.tensors[op.rhs_name]
            out_desc = program.tensors[op.output_name]
            if lhs_desc.shape != rhs_desc.shape or lhs_desc.shape != out_desc.shape:
                raise NotImplementedError(
                    f"CPU backend add requires equal shapes, got "
                    f"lhs={lhs_desc.shape}, rhs={rhs_desc.shape}, out={out_desc.shape}"
                )
            lhs = "input" if op.lhs_name == program.input_name else _buffer_name(op.lhs_name)
            rhs = "input" if op.rhs_name == program.input_name else _buffer_name(op.rhs_name)
            dst = "output" if op.output_name == program.output_name else _buffer_name(op.output_name)
            lines.append(f"  // {op.name}: add")
            lines.append(f"  for (int i = 0; i < {out_desc.numel}; ++i) {{")
            lines.append(f"    {dst}[i] = {lhs}[i] + {rhs}[i];")
            lines.append("  }")
            lines.append("")
        elif isinstance(op, AddReluOp):
            lhs_desc = program.tensors[op.lhs_name]
            rhs_desc = program.tensors[op.rhs_name]
            out_desc = program.tensors[op.output_name]
            if lhs_desc.shape != rhs_desc.shape or lhs_desc.shape != out_desc.shape:
                raise NotImplementedError(
                    f"CPU backend add_relu requires equal shapes, got "
                    f"lhs={lhs_desc.shape}, rhs={rhs_desc.shape}, out={out_desc.shape}"
                )
            lhs = "input" if op.lhs_name == program.input_name else _buffer_name(op.lhs_name)
            rhs = "input" if op.rhs_name == program.input_name else _buffer_name(op.rhs_name)
            dst = "output" if op.output_name == program.output_name else _buffer_name(op.output_name)
            lines.append(f"  // {op.name}: add_relu")
            lines.append(f"  for (int i = 0; i < {out_desc.numel}; ++i) {{")
            lines.append(f"    float v = {lhs}[i] + {rhs}[i];")
            if op.fused_relu:
                lines.append(f"    {dst}[i] = v > 0.0f ? v : 0.0f;")
            else:
                lines.append(f"    {dst}[i] = v;")
            lines.append("  }")
            lines.append("")
        else:
            raise TypeError(f"Unknown op type: {type(op)}")

    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def emit_cuda_source(program: MiniProgram) -> str:
    lines = []
    lines.append("#include <stddef.h>")
    lines.append("#include <math.h>")
    lines.append("#include <stdio.h>")
    lines.append("#include <cuda_runtime.h>")
    lines.append("")
    lines.append(
        "#define CUDA_CHECK(expr) do { "
        "cudaError_t _err = (expr); "
        "if (_err != cudaSuccess) { "
        'fprintf(stderr, "CUDA error at %s:%d: %s\\n", __FILE__, __LINE__, cudaGetErrorString(_err)); '
        "goto cleanup; "
        "} "
        "} while (0)"
    )
    lines.append("")

    for name, value in program.params.items():
        lines.append(_emit_c_array(_param_symbol(name), value))
        lines.append("")

    for idx, op in enumerate(program.ops):
        if isinstance(op, LinearOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            if len(in_desc.shape) != 2 or len(out_desc.shape) != 2:
                raise NotImplementedError("Only rank-2 linear is supported in CUDA backend")
            batch, in_features = in_desc.shape
            _, out_features = out_desc.shape
            kernel_name = f"kernel_linear_{idx}"
            lines.append(
                f"__global__ void {kernel_name}(const float* x, const float* w, const float* b, float* y) {{"
            )
            lines.append("  int idx = blockIdx.x * blockDim.x + threadIdx.x;")
            lines.append(f"  int total = {batch * out_features};")
            lines.append("  if (idx >= total) return;")
            lines.append(f"  int batch_idx = idx / {out_features};")
            lines.append(f"  int out_idx = idx % {out_features};")
            lines.append("  float acc = b[out_idx];")
            lines.append(f"  for (int k = 0; k < {in_features}; ++k) {{")
            lines.append(
                f"    acc += x[batch_idx * {in_features} + k] * w[out_idx * {in_features} + k];"
            )
            lines.append("  }")
            lines.append("  y[idx] = acc;")
            lines.append("}")
            lines.append("")
        elif isinstance(op, LinearReluOp):
            in_desc = program.tensors[op.input_name]
            out_desc = program.tensors[op.output_name]
            if len(in_desc.shape) != 2 or len(out_desc.shape) != 2:
                raise NotImplementedError("Only rank-2 linear_relu is supported in CUDA backend")
            batch, in_features = in_desc.shape
            _, out_features = out_desc.shape
            kernel_name = f"kernel_linear_relu_{idx}"
            lines.append(
                f"__global__ void {kernel_name}(const float* x, const float* w, const float* b, float* y) {{"
            )
            lines.append("  int idx = blockIdx.x * blockDim.x + threadIdx.x;")
            lines.append(f"  int total = {batch * out_features};")
            lines.append("  if (idx >= total) return;")
            lines.append(f"  int batch_idx = idx / {out_features};")
            lines.append(f"  int out_idx = idx % {out_features};")
            lines.append("  float acc = b[out_idx];")
            lines.append(f"  for (int k = 0; k < {in_features}; ++k) {{")
            lines.append(
                f"    acc += x[batch_idx * {in_features} + k] * w[out_idx * {in_features} + k];"
            )
            lines.append("  }")
            if op.fused_relu:
                lines.append("  acc = acc > 0.0f ? acc : 0.0f;")
            lines.append("  y[idx] = acc;")
            lines.append("}")
            lines.append("")
        elif isinstance(op, ReluOp):
            out_desc = program.tensors[op.output_name]
            kernel_name = f"kernel_relu_{idx}"
            lines.append(f"__global__ void {kernel_name}(const float* x, float* y) {{")
            lines.append("  int idx = blockIdx.x * blockDim.x + threadIdx.x;")
            lines.append(f"  if (idx >= {out_desc.numel}) return;")
            lines.append("  float v = x[idx];")
            lines.append("  y[idx] = v > 0.0f ? v : 0.0f;")
            lines.append("}")
            lines.append("")
        elif isinstance(op, AddOp):
            out_desc = program.tensors[op.output_name]
            kernel_name = f"kernel_add_{idx}"
            lines.append(f"__global__ void {kernel_name}(const float* a, const float* b, float* y) {{")
            lines.append("  int idx = blockIdx.x * blockDim.x + threadIdx.x;")
            lines.append(f"  if (idx >= {out_desc.numel}) return;")
            lines.append("  y[idx] = a[idx] + b[idx];")
            lines.append("}")
            lines.append("")
        elif isinstance(op, AddReluOp):
            out_desc = program.tensors[op.output_name]
            kernel_name = f"kernel_add_relu_{idx}"
            lines.append(f"__global__ void {kernel_name}(const float* a, const float* b, float* y) {{")
            lines.append("  int idx = blockIdx.x * blockDim.x + threadIdx.x;")
            lines.append(f"  if (idx >= {out_desc.numel}) return;")
            lines.append("  float v = a[idx] + b[idx];")
            if op.fused_relu:
                lines.append("  y[idx] = v > 0.0f ? v : 0.0f;")
            else:
                lines.append("  y[idx] = v;")
            lines.append("}")
            lines.append("")
        else:
            raise TypeError(f"Unknown op type: {type(op)}")

    def device_tensor(tensor_name: str) -> str:
        if tensor_name == program.input_name:
            return "d_input"
        if tensor_name == program.output_name:
            return "d_output"
        return f"d_{_buffer_name(tensor_name)}"

    input_numel = program.tensors[program.input_name].numel
    output_numel = program.tensors[program.output_name].numel

    lines.append('extern "C" void run_inference(const float* input, float* output) {')
    lines.append("  const int kThreads = 256;")
    lines.append("  float* d_input = NULL;")
    lines.append("  float* d_output = NULL;")

    for name in program.params:
        lines.append(f"  float* d_{_param_symbol(name)} = NULL;")
    for op in program.ops:
        if op.output_name == program.output_name:
            continue
        lines.append(f"  float* d_{_buffer_name(op.output_name)} = NULL;")

    lines.append("")
    lines.append("  int device_count = 0;")
    lines.append("  CUDA_CHECK(cudaGetDeviceCount(&device_count));")
    lines.append("  if (device_count <= 0) {")
    lines.append('    fprintf(stderr, "No CUDA device found for run_inference.\\n");')
    lines.append("    goto cleanup;")
    lines.append("  }")
    lines.append("  CUDA_CHECK(cudaSetDevice(0));")
    lines.append("")
    lines.append(f"  CUDA_CHECK(cudaMalloc((void**)&d_input, sizeof(float) * {input_numel}));")
    lines.append(f"  CUDA_CHECK(cudaMalloc((void**)&d_output, sizeof(float) * {output_numel}));")
    lines.append(
        f"  CUDA_CHECK(cudaMemcpy(d_input, input, sizeof(float) * {input_numel}, cudaMemcpyHostToDevice));"
    )

    for name, value in program.params.items():
        sym = _param_symbol(name)
        lines.append(f"  CUDA_CHECK(cudaMalloc((void**)&d_{sym}, sizeof(float) * {value.size}));")
        lines.append(
            f"  CUDA_CHECK(cudaMemcpy(d_{sym}, {sym}, sizeof(float) * {value.size}, cudaMemcpyHostToDevice));"
        )

    for op in program.ops:
        if op.output_name == program.output_name:
            continue
        desc = program.tensors[op.output_name]
        lines.append(
            f"  CUDA_CHECK(cudaMalloc((void**)&d_{_buffer_name(op.output_name)}, sizeof(float) * {desc.numel}));"
        )

    lines.append("")
    for idx, op in enumerate(program.ops):
        dst = device_tensor(op.output_name)
        if isinstance(op, LinearOp):
            src = device_tensor(op.input_name)
            out_desc = program.tensors[op.output_name]
            _, out_features = out_desc.shape
            batch, _ = program.tensors[op.input_name].shape
            total = batch * out_features
            lines.append(f"  // {op.name}: linear")
            lines.append(f"  {{ int blocks = ({total} + kThreads - 1) / kThreads;")
            lines.append(
                f"    kernel_linear_{idx}<<<blocks, kThreads>>>({src}, d_{_param_symbol(op.weight_name)}, d_{_param_symbol(op.bias_name)}, {dst});"
            )
            lines.append("    CUDA_CHECK(cudaGetLastError());")
            lines.append("  }")
        elif isinstance(op, LinearReluOp):
            src = device_tensor(op.input_name)
            out_desc = program.tensors[op.output_name]
            _, out_features = out_desc.shape
            batch, _ = program.tensors[op.input_name].shape
            total = batch * out_features
            lines.append(f"  // {op.name}: linear_relu")
            lines.append(f"  {{ int blocks = ({total} + kThreads - 1) / kThreads;")
            lines.append(
                f"    kernel_linear_relu_{idx}<<<blocks, kThreads>>>({src}, d_{_param_symbol(op.weight_name)}, d_{_param_symbol(op.bias_name)}, {dst});"
            )
            lines.append("    CUDA_CHECK(cudaGetLastError());")
            lines.append("  }")
        elif isinstance(op, ReluOp):
            src = device_tensor(op.input_name)
            total = program.tensors[op.output_name].numel
            lines.append(f"  // {op.name}: relu")
            lines.append(f"  {{ int blocks = ({total} + kThreads - 1) / kThreads;")
            lines.append(f"    kernel_relu_{idx}<<<blocks, kThreads>>>({src}, {dst});")
            lines.append("    CUDA_CHECK(cudaGetLastError());")
            lines.append("  }")
        elif isinstance(op, AddOp):
            lhs = device_tensor(op.lhs_name)
            rhs = device_tensor(op.rhs_name)
            total = program.tensors[op.output_name].numel
            lines.append(f"  // {op.name}: add")
            lines.append(f"  {{ int blocks = ({total} + kThreads - 1) / kThreads;")
            lines.append(f"    kernel_add_{idx}<<<blocks, kThreads>>>({lhs}, {rhs}, {dst});")
            lines.append("    CUDA_CHECK(cudaGetLastError());")
            lines.append("  }")
        elif isinstance(op, AddReluOp):
            lhs = device_tensor(op.lhs_name)
            rhs = device_tensor(op.rhs_name)
            total = program.tensors[op.output_name].numel
            lines.append(f"  // {op.name}: add_relu")
            lines.append(f"  {{ int blocks = ({total} + kThreads - 1) / kThreads;")
            lines.append(f"    kernel_add_relu_{idx}<<<blocks, kThreads>>>({lhs}, {rhs}, {dst});")
            lines.append("    CUDA_CHECK(cudaGetLastError());")
            lines.append("  }")
        else:
            raise TypeError(f"Unknown op type: {type(op)}")

    lines.append("")
    lines.append(
        f"  CUDA_CHECK(cudaMemcpy(output, d_output, sizeof(float) * {output_numel}, cudaMemcpyDeviceToHost));"
    )
    lines.append("  CUDA_CHECK(cudaDeviceSynchronize());")
    lines.append("")
    lines.append("cleanup:")

    for op in program.ops:
        if op.output_name == program.output_name:
            continue
        ptr = f"d_{_buffer_name(op.output_name)}"
        lines.append(f"  if ({ptr} != NULL) cudaFree({ptr});")
    for name in program.params:
        ptr = f"d_{_param_symbol(name)}"
        lines.append(f"  if ({ptr} != NULL) cudaFree({ptr});")
    lines.append("  if (d_output != NULL) cudaFree(d_output);")
    lines.append("  if (d_input != NULL) cudaFree(d_input);")
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def compile_shared_library(
    source_path: Path,
    so_path: Path,
    backend: Backend,
    cuda_arch: str = "sm_89",
) -> None:
    if backend == "cpu":
        cmd = ["clang", "-shared", "-O3", "-fPIC", str(source_path), "-o", str(so_path)]
        tool_name = "clang"
    elif backend == "cuda":
        cmd = [
            "nvcc",
            "-shared",
            "-O3",
            "-Xcompiler",
            "-fPIC",
            f"-arch={cuda_arch}",
            str(source_path),
            "-o",
            str(so_path),
        ]
        tool_name = "nvcc"
    else:
        raise ValueError(f"Unknown backend: {backend}")

    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Failed to compile generated source with {tool_name}.\n"
            f"Command: {' '.join(cmd)}\n"
            f"stdout:\n{proc.stdout}\n"
            f"stderr:\n{proc.stderr}"
        )
