#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
OUT_DIR="$REPO_ROOT/build/dynamic_reg_tests"
mkdir -p "$OUT_DIR"

INPUT_MLIR="$REPO_ROOT/tests/dynamic_batch_linear.mini.mlir"
STD_TENSOR="$OUT_DIR/model.std.tensor.dynamic.mlir"
STD_MEMREF="$OUT_DIR/model.std.memref.dynamic.mlir"

# Ensure tool is built and run dynamic lowering chain
PYTHONPATH="$REPO_ROOT" python - <<'PY'
from pathlib import Path
from mini_dl_compiler.mlir_opt import run_lower_to_std_tensor_dynamic, run_std_tensor_to_std_memref
from mini_dl_compiler.mlir_opt import ensure_mini_mlir_opt_tool

repo = Path(__file__).resolve().parents[1]
llvm_root = Path('/root/llvm-project')
# build tool if needed
ensure_mini_mlir_opt_tool(llvm_project_root=llvm_root, repo_root=repo)

inp = Path(repo / 'tests/dynamic_batch_linear.mini.mlir')
std_tensor = Path(repo / 'build/dynamic_reg_tests/model.std.tensor.dynamic.mlir')
std_memref = Path(repo / 'build/dynamic_reg_tests/model.std.memref.dynamic.mlir')

run_lower_to_std_tensor_dynamic(inp, std_tensor, llvm_root, repo, skip_first_optimize=True)
run_std_tensor_to_std_memref(std_tensor, std_memref, llvm_root)
print('Generated:', std_tensor)
print('Generated:', std_memref)
PY

