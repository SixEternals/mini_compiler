#include "mini_ops.h"

#include "mlir/IR/BlockSupport.h"
#include "mlir/IR/Builders.h"

#include "MiniDialect.cpp.inc"
#include "mlir/Support/LLVM.h"
#include "llvm/Support/LogicalResult.h"

namespace mini {
void MiniDialect::initialize() {
  addOperations<
#define GET_OP_LIST
#include "MiniOps.cpp.inc"
      >();
}
} // namespace mini

namespace mini {
using namespace llvm;
LogicalResult LayerNormOp::verify() {
  auto inputTy =
      llvm::dyn_cast<mlir::RankedTensorType>(this->getInput().getType());
  auto gammaTy =
      llvm::dyn_cast<mlir::RankedTensorType>(this->getGamma().getType());
  auto betaTy =
      llvm::dyn_cast<mlir::RankedTensorType>(this->getBeta().getType());
  auto outputTy =
      llvm::dyn_cast<mlir::RankedTensorType>(this->getOutput().getType());

  if (!inputTy || !gammaTy || !betaTy || !outputTy)
    return this->emitOpError(
        "expects ranked tensor type for input/gamma/beta/output");
  if (inputTy.getRank() != 2 || outputTy.getRank() != 2)
    return this->emitOpError("expects input/output rank = 2");
  if (gammaTy.getRank() != 1 || betaTy.getRank() != 1)
    return this->emitOpError("expects gamma/beta rank = 1");

  // 表明每一shape都固定
  // tensor<2x4xf32>：rank=2 shape=[2,4]
  // tensor<?x4xf32>:rank=2, shape=[?,4]
  if (!inputTy.hasStaticShape() || !outputTy.hasStaticShape() ||
      !gammaTy.hasStaticShape() || !betaTy.hasStaticShape())
    return this->emitOpError("teaching version expects static shapes");

  auto elemTy = inputTy.getElementType();
  if (!elemTy.isF32())
    return emitOpError("expects f32 element type");
  if (gammaTy.getElementType() != elemTy || betaTy.getElementType() != elemTy ||
      outputTy.getElementType() != elemTy)
    return emitOpError("expects same element type for all tensors");

  if (inputTy.getShape() != outputTy.getShape())
    return emitOpError("expects output shape == input shape");
  int64_t n = inputTy.getShape()[1];
  if (gammaTy.getShape()[0] != n || betaTy.getShape()[0] != n)
    return emitOpError("expects gamma/beta length == input last dim");

  if (!(getEpsilonAttr().getValueAsDouble() > 0.0))
    return emitOpError("expects epsilon > 0");
  return mlir::success();
}

} // namespace mini

#define GET_OP_CLASSES
#include "MiniOps.cpp.inc"
