#include "linalg_fusion_passes.h"
#include "mini_ops.h"
#include "mini_passes.h"
#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/ControlFlow/IR/ControlFlow.h"
#include "mlir/Dialect/Func/IR/FuncOps.h"
#include "mlir/Dialect/LLVMIR/LLVMDialect.h"
#include "mlir/Dialect/Linalg/IR/Linalg.h"
#include "mlir/Dialect/Math/IR/Math.h"
#include "mlir/Dialect/MemRef/IR/MemRef.h"
#include "mlir/Dialect/SCF/IR/SCF.h"
#include "mlir/Dialect/Tensor/IR/Tensor.h"
#include "mlir/Dialect/Vector/IR/VectorOps.h"
#include "mlir/Transforms/Passes.h"
#include "mlir/Tools/mlir-opt/MlirOptMain.h"

using namespace mlir;

int main(int argc, char **argv) {
  DialectRegistry registry;
  registry.insert<arith::ArithDialect,
                  cf::ControlFlowDialect,
                  func::FuncDialect,
                  LLVM::LLVMDialect,
                  linalg::LinalgDialect,
                  math::MathDialect,
                  memref::MemRefDialect,
                  scf::SCFDialect,
                  tensor::TensorDialect,
                  vector::VectorDialect,
                  mini::MiniDialect>();
  registerCanonicalizerPass();
  registerCSEPass();
  registerRemoveDeadValuesPass();
  registerSymbolDCEPass();
  registerMiniPasses();
  registerLinalgFusionPasses();
  // mycompiler-opt is a mid-level optimization tool. It transforms mini/linalg
  // dialect IR into optimized standard MLIR. Lowering and JIT execution require
  // external tools (mlir-opt, mlir-translate, lli). See doc/ARCHITECTURE.md.
  return asMainReturnCode(MlirOptMain(argc, argv, "mycompiler-opt", registry));
}
