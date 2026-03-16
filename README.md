# Minimal E2E DL Compiler (PyTorch -> MLIR -> LLVM)

- 前端：`torch.export` 抓取 PyTorch 计算图。
- 中端：生成可读的 Mini-MLIR 文本（`model.mini.mlir`）。
- MLIR 首次优化尝试：调用自定义 `mini-mlir-opt`，执行 `mini.linear + mini.relu` 融合。
- 后端：
  - `cpu`：将 IR 降到 C，用 `clang` 编译为 `.so`
  - `cuda`：将 IR 降到 CUDA C，用 `nvcc` 编译为 `.so`，运行时 launch GPU kernel

当前版本只支持：

- `float32`
- 静态 shape
- 单输入、单输出
- 算子：`aten.linear.default`、`aten.relu.default`、`aten.add.Tensor`
- 模型：
  - `tiny_mlp`
  - `residual_mlp`
  - `deep_residual_mlp`

## 1. 运行环境

```bash
source ~/miniconda3/etc/profile.d/conda.sh
conda activate torch-cuda12
```

## 2. 一键跑通最小端到端

```bash
python tools/run_minimal_e2e.py \
  --backend cuda \
  --cuda-arch sm_89 \
  --out-dir build/minimal_e2e
```

运行成功后会生成：

- `build/minimal_e2e/model.mini.mlir`
- `build/minimal_e2e/model.mini.opt.mlir`（启用 MLIR 首次优化时）
- `build/minimal_e2e/mlir_first_opt_report.txt`（启用 MLIR 首次优化时）
- `build/minimal_e2e/model.c` 或 `model.cu`（取决于后端）
- `build/minimal_e2e/model.so`
- `build/minimal_e2e/metadata.json`

并打印与 PyTorch 参考输出的误差对比结果。
建议关注输出中的 `Compiled backend: cuda`，这是编译产物走 GPU 的确认标志。

## 3. 常用参数

```bash
python tools/run_minimal_e2e.py \
  --model deep_residual_mlp \
  --depth 4 \
  --batch 1 \
  --in-features 16 \
  --hidden-features 64 \
  --out-features 8 \
  --backend cuda \
  --cuda-arch sm_89 \
  --reference-device auto \
  --llvm-project-root /root/llvm-project
```

说明：

- `--model` 可选：`tiny_mlp`、`residual_mlp`、`deep_residual_mlp`。
- `--depth` 仅对 `deep_residual_mlp` 生效。
- `--reference-device` 只影响 PyTorch 参考运行设备（`auto/cpu/cuda`）。
- `--backend cuda` 时，编译产物 `model.so` 会在 NVIDIA GPU 上执行 kernel。
- 默认会启用“MLIR 首次优化尝试”，并使用 `--llvm-project-root` 指向的已编译 LLVM/MLIR 库。
- 如需关闭该步骤：`--disable-mlir-first-opt`。

## 4. 代码结构

```text
mini_dl_compiler/
  frontend.py      # torch.export -> 内部 IR
  mlir_emitter.py  # 内部 IR -> Mini-MLIR 文本
  mlir_opt.py      # 调用 mini-mlir-opt 进行首次 MLIR 优化
  llvm_backend.py  # 内部 IR -> C/CUDA -> clang/nvcc(.so)
  runtime.py       # ctypes 调用编译产物
  pipeline.py      # 编译流水线入口
mlir_passes/
  mini_opt_tool.cpp  # 最小 MLIR 优化工具（使用 /root/llvm-project/build 的库）
tools/
  run_minimal_e2e.py
```

# 5. 运行结果
![alt text](image.png)
## 优化效果：
- 减少操作数量 : 从3个减少到2个
- 消除中间结果 : 不需要存储 linear 的中间结果
- 提高内存效率 : 减少内存读写操作
- 提升计算性能 : 可以在一个kernel中完成线性变换+激活函数
这种优化在深度学习编译器中非常常见，叫做 Linear+ReLU Fusion ，是典型的算子融合优化技术。