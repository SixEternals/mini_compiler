# Mini ODS (TD) Quick Start

This directory contains a first ODS attempt for the `mini` dialect:

- `MiniOps.td`

Generate ODS outputs with your existing LLVM/MLIR build:

```bash
mkdir -p build/mlir_ods_gen

/root/llvm-project/build/bin/mlir-tblgen \
  --gen-op-decls \
  -I /root/llvm-project/mlir/include \
  mlir_passes/ods/MiniOps.td \
  -o build/mlir_ods_gen/MiniOps.h.inc

/root/llvm-project/build/bin/mlir-tblgen \
  --gen-op-defs \
  -I /root/llvm-project/mlir/include \
  mlir_passes/ods/MiniOps.td \
  -o build/mlir_ods_gen/MiniOps.cpp.inc

/root/llvm-project/build/bin/mlir-tblgen \
  --gen-dialect-decls \
  -I /root/llvm-project/mlir/include \
  mlir_passes/ods/MiniOps.td \
  -o build/mlir_ods_gen/MiniDialect.h.inc

/root/llvm-project/build/bin/mlir-tblgen \
  --gen-dialect-defs \
  -I /root/llvm-project/mlir/include \
  mlir_passes/ods/MiniOps.td \
  -o build/mlir_ods_gen/MiniDialect.cpp.inc
```
