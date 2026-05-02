#include "mini_passes.h"
#include "mini_ops.h"

#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/Func/IR/FuncOps.h"
#include "mlir/Dialect/Linalg/IR/Linalg.h"
#include "mlir/Dialect/Tensor/IR/Tensor.h"
#include "mlir/Dialect/Math/IR/Math.h"
#include "mlir/IR/BuiltinTypes.h"
#include "mlir/IR/PatternMatch.h"
#include "mlir/Pass/Pass.h"
#include "mlir/Transforms/DialectConversion.h"
#include "mlir/Transforms/GreedyPatternRewriteDriver.h"
#include "llvm/ADT/STLExtras.h"

using namespace mlir;

namespace {

//===----------------------------------------------------------------------===//
// Lowering helpers
//===----------------------------------------------------------------------===//

static FailureOr<RankedTensorType> getRankedTensorResultType(Operation *op) {
  auto ty = dyn_cast<RankedTensorType>(op->getResult(0).getType());
  if (!ty)
    return failure();
  return ty;
}

static FailureOr<Value>
createEmptyTensorLike(Location loc, RankedTensorType type,
                      ConversionPatternRewriter &rewriter) {
  if (!type.hasStaticShape())
    return failure();
  return rewriter
      .create<tensor::EmptyOp>(loc, type.getShape(), type.getElementType())
      .getResult();
}

//===----------------------------------------------------------------------===//
// mini → linalg/tensor/arith conversion patterns
//===----------------------------------------------------------------------===//

struct MiniReluToLinalgPattern final : OpConversionPattern<mini::ReluOp> {
  using OpConversionPattern<mini::ReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::ReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto outTy = getRankedTensorResultType(op.getOperation());
    if (failed(outTy))
      return rewriter.notifyMatchFailure(op, "expected ranked tensor result");

    auto empty = createEmptyTensorLike(op.getLoc(), *outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "expected static result shape");

    int64_t rank = outTy->getRank();
    auto identity = AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(rank,
                                                   utils::IteratorType::parallel);

    auto zero = rewriter.create<arith::ConstantOp>(
        op.getLoc(), rewriter.getFloatAttr(outTy->getElementType(), 0.0));

    auto generic = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{*outTy}, adaptor.getOperands(),
        ValueRange{*empty}, indexingMaps, iteratorTypes,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto relu = nestedBuilder.create<arith::MaximumFOp>(
              nestedLoc, blockArgs[0], zero.getResult());
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, relu.getResult());
        });
    rewriter.replaceOp(op, generic.getResults());
    return success();
  }
};

struct MiniAddToLinalgPattern final : OpConversionPattern<mini::AddOp> {
  using OpConversionPattern<mini::AddOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::AddOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto outTy = getRankedTensorResultType(op.getOperation());
    if (failed(outTy))
      return rewriter.notifyMatchFailure(op, "expected ranked tensor result");

    auto empty = createEmptyTensorLike(op.getLoc(), *outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "expected static result shape");

    int64_t rank = outTy->getRank();
    auto identity = AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(rank,
                                                   utils::IteratorType::parallel);

    auto generic = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{*outTy}, adaptor.getOperands(),
        ValueRange{*empty}, indexingMaps, iteratorTypes,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
        });
    rewriter.replaceOp(op, generic.getResults());
    return success();
  }
};

struct MiniLinearToLinalgPattern final : OpConversionPattern<mini::LinearOp> {
  using OpConversionPattern<mini::LinearOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::LinearOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto inTy = dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto outTy = dyn_cast<RankedTensorType>(op.getResult().getType());
    auto weightTy = dyn_cast<RankedTensorType>(op.getWeight().getType());
    auto biasTy = dyn_cast<RankedTensorType>(op.getBias().getType());
    if (!inTy || !outTy || !weightTy || !biasTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");
    if (!inTy.hasStaticShape() || !outTy.hasStaticShape() ||
        !weightTy.hasStaticShape() || !biasTy.hasStaticShape())
      return rewriter.notifyMatchFailure(op, "expected static tensor shapes");
    if (inTy.getRank() != 2 || outTy.getRank() != 2 ||
        weightTy.getRank() != 2 || biasTy.getRank() != 1)
      return rewriter.notifyMatchFailure(op, "linear expects rank2/rank1 tensors");

    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());

    auto emptyOut = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(emptyOut))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    // Broadcast bias to output shape
    auto d0 = rewriter.getAffineDimExpr(0);
    auto d1 = rewriter.getAffineDimExpr(1);
    SmallVector<AffineMap> biasMaps{
        AffineMap::get(2, 0, {d1}, rewriter.getContext()),
        AffineMap::getMultiDimIdentityMap(2, rewriter.getContext()),
    };
    SmallVector<utils::IteratorType> biasIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel};

    auto biasFilled = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{outTy}, ValueRange{bias}, ValueRange{*emptyOut},
        biasMaps, biasIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, blockArgs[0]);
        });

    // Matmul: out[i,j] = sum_k in[i,k] * weight[k,j] + bias[j]
    // weight is K×N, indexed as (d2, d1)
    auto d2 = rewriter.getAffineDimExpr(2);
    SmallVector<AffineMap> linearMaps{
        AffineMap::get(3, 0, {d0, d2}, rewriter.getContext()),  // in: M×K
        AffineMap::get(3, 0, {d2, d1}, rewriter.getContext()),  // weight: K×N
        AffineMap::get(3, 0, {d0, d1}, rewriter.getContext()),  // out: M×N
    };
    SmallVector<utils::IteratorType> linearIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel,
        utils::IteratorType::reduction};

    auto linear = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{outTy}, ValueRange{adaptor.getInput(), weight},
        biasFilled.getResults(), linearMaps, linearIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto mul = nestedBuilder.create<arith::MulFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, mul.getResult(), blockArgs[2]);
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
        });

    rewriter.replaceOp(op, linear.getResults());
    return success();
  }
};

struct MiniFlattenToLinalgPattern final : OpConversionPattern<mini::FlattenOp> {
  using OpConversionPattern<mini::FlattenOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::FlattenOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto inTy = dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto outTy = dyn_cast<RankedTensorType>(op.getResult().getType());
    if (!inTy || !outTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");
    if (!inTy.hasStaticShape())
      return rewriter.notifyMatchFailure(op, "expected static input shape");

    int64_t rank = inTy.getRank();
    int64_t startDim = op.getStartDim();
    int64_t endDim = op.getEndDim();
    if (startDim < 0) startDim += rank;
    if (endDim < 0) endDim += rank;

    SmallVector<ReassociationIndices> reassoc;
    for (int64_t i = 0; i < startDim; ++i)
      reassoc.push_back({i});
    ReassociationIndices collapsed;
    for (int64_t i = startDim; i <= endDim; ++i)
      collapsed.push_back(i);
    reassoc.push_back(collapsed);
    for (int64_t i = endDim + 1; i < rank; ++i)
      reassoc.push_back({i});

    auto collapse = rewriter.create<tensor::CollapseShapeOp>(
        op.getLoc(), outTy, adaptor.getInput(), reassoc);
    rewriter.replaceOp(op, collapse.getResult());
    return success();
  }
};

struct MiniBatchNormToLinalgPattern final
    : OpConversionPattern<mini::BatchNormOp> {
  using OpConversionPattern<mini::BatchNormOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::BatchNormOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto inTy = dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto outTy = dyn_cast<RankedTensorType>(op.getResult().getType());
    if (!inTy || !outTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");
    if (!inTy.hasStaticShape() || !outTy.hasStaticShape())
      return rewriter.notifyMatchFailure(op, "expected static shapes");
    if (inTy.getRank() != 4)  // NCHW
      return rewriter.notifyMatchFailure(op, "batch_norm expects rank-4 (NCHW)");

    int64_t rank = inTy.getRank();
    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());
    Value runningMean =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getRunningMean());
    Value runningVar =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getRunningVar());
    Value eps = rewriter.create<arith::ConstantOp>(
        op.getLoc(), rewriter.getF64FloatAttr(
                          op.getEps().convertToDouble()));

    auto empty = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    // Broadcast: C dimension maps to all spatial dims via d1
    auto d1 = rewriter.getAffineDimExpr(1);
    SmallVector<AffineMap> maps{
        AffineMap::get(rank, 0, {d1}, rewriter.getContext()),   // weight/bias/mean/var
        AffineMap::get(rank, 0, {d1}, rewriter.getContext()),
        AffineMap::get(rank, 0, {d1}, rewriter.getContext()),
        AffineMap::get(rank, 0, {d1}, rewriter.getContext()),
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext()),  // input
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext()),  // output
    };
    SmallVector<utils::IteratorType> iterators(rank, utils::IteratorType::parallel);

    auto generic = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{outTy},
        ValueRange{weight, bias, runningMean, runningVar, adaptor.getInput()},
        ValueRange{*empty}, maps, iterators,
        [&](OpBuilder &b, Location loc, ValueRange args) {
          Value x = args[4];
          Value w = args[0];
          Value bv = args[1];
          Value mean = args[2];
          Value var = args[3];
          Value epsF32 = b.create<arith::TruncFOp>(loc, b.getF32Type(), eps);
          Value sub = b.create<arith::SubFOp>(loc, x, mean);
          Value add = b.create<arith::AddFOp>(loc, var, epsF32);
          Value sqrt = b.create<math::SqrtOp>(loc, add);
          Value div = b.create<arith::DivFOp>(loc, sub, sqrt);
          Value mul = b.create<arith::MulFOp>(loc, div, w);
          Value result = b.create<arith::AddFOp>(loc, mul, bv);
          b.create<linalg::YieldOp>(loc, result);
        });
    rewriter.replaceOp(op, generic.getResults());
    return success();
  }
};

struct MiniConv2DToLinalgPattern final : OpConversionPattern<mini::Conv2DOp> {
  using OpConversionPattern<mini::Conv2DOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::Conv2DOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto inTy = dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto outTy = dyn_cast<RankedTensorType>(op.getResult().getType());
    auto weightTy = dyn_cast<RankedTensorType>(op.getWeight().getType());
    auto biasTy = dyn_cast<RankedTensorType>(op.getBias().getType());
    if (!inTy || !outTy || !weightTy || !biasTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");
    if (!inTy.hasStaticShape() || !outTy.hasStaticShape())
      return rewriter.notifyMatchFailure(op, "expected static shapes");

    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());

    auto empty = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    SmallVector<int64_t> strides, dilations;
    for (auto a : op.getStride())
      strides.push_back(cast<IntegerAttr>(a).getInt());
    for (auto a : op.getPadding())
      dilations.push_back(cast<IntegerAttr>(a).getInt());  // unused but extracted
    (void)dilations;
    auto stridesAttr = rewriter.getI64VectorAttr(strides);
    auto dilationsAttr = rewriter.getI64VectorAttr({1, 1});

    auto conv = rewriter.create<linalg::Conv2DNchwFchwOp>(
        op.getLoc(), outTy,
        ValueRange{adaptor.getInput(), weight},
        ValueRange{*empty},
        stridesAttr, dilationsAttr);

    // Broadcast bias to NCHW output: bias[C] → broadcast to N,C,H,W
    int64_t rank = outTy.getRank();
    auto d1 = rewriter.getAffineDimExpr(1);
    SmallVector<AffineMap> biasMaps{
        AffineMap::get(rank, 0, {d1}, rewriter.getContext()),
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext()),
    };
    SmallVector<utils::IteratorType> biasIterators(rank,
                                                   utils::IteratorType::parallel);
    auto addBias = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{outTy}, ValueRange{bias},
        conv.getResults(), biasMaps, biasIterators,
        [&](OpBuilder &b, Location loc, ValueRange args) {
          auto add = b.create<arith::AddFOp>(loc, args[0], args[1]);
          b.create<linalg::YieldOp>(loc, add.getResult());
        });

    rewriter.replaceOp(op, addBias.getResults());
    return success();
  }
};

struct MiniMaxPool2DToLinalgPattern final
    : OpConversionPattern<mini::MaxPool2dOp> {
  using OpConversionPattern<mini::MaxPool2dOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::MaxPool2dOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto inTy = dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto outTy = dyn_cast<RankedTensorType>(op.getResult().getType());
    if (!inTy || !outTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");
    if (!inTy.hasStaticShape() || !outTy.hasStaticShape())
      return rewriter.notifyMatchFailure(op, "expected static shapes");
    if (inTy.getRank() != 4)
      return rewriter.notifyMatchFailure(op, "max_pool2d expects rank-4 (NCHW)");

    auto kernelAttr = op.getKernelSize();
    auto strideAttr = op.getStride();
    auto paddingAttr = op.getPadding();
    if (kernelAttr.size() != 2 || strideAttr.size() != 2 || paddingAttr.size() != 2)
      return rewriter.notifyMatchFailure(op, "expected 2D kernel/stride/padding");

    auto empty = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    int64_t KH = cast<IntegerAttr>(kernelAttr[0]).getInt();
    int64_t KW = cast<IntegerAttr>(kernelAttr[1]).getInt();
    int64_t SH = cast<IntegerAttr>(strideAttr[0]).getInt();
    int64_t SW = cast<IntegerAttr>(strideAttr[1]).getInt();
    int64_t PH = cast<IntegerAttr>(paddingAttr[0]).getInt();
    int64_t PW = cast<IntegerAttr>(paddingAttr[1]).getInt();

    // Pooling via 6D linalg.generic:
    //   output[n,c,oh,ow] = max_{kh,kw} input[n, c, oh*SH+kh-PH, ow*SW+kw-PW]
    // Iterator types: [parallel, parallel, parallel, parallel, reduct, reduct]
    auto ctx = rewriter.getContext();
    auto d0 = rewriter.getAffineDimExpr(0);  // N
    auto d1 = rewriter.getAffineDimExpr(1);  // C
    auto d2 = rewriter.getAffineDimExpr(2);  // OH
    auto d3 = rewriter.getAffineDimExpr(3);  // OW
    auto d4 = rewriter.getAffineDimExpr(4);  // KH
    auto d5 = rewriter.getAffineDimExpr(5);  // KW

    auto inputExpr = d2 * SH + d4 - PH;
    auto inputExpr2 = d3 * SW + d5 - PW;

    SmallVector<AffineMap> maps{
        AffineMap::get(6, 0, {d0, d1, inputExpr, inputExpr2}, ctx),
        AffineMap::get(6, 0, {d0, d1, d2, d3}, ctx),
    };
    SmallVector<utils::IteratorType> iterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel,
        utils::IteratorType::parallel, utils::IteratorType::parallel,
        utils::IteratorType::reduction, utils::IteratorType::reduction};

    auto generic = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{outTy}, adaptor.getOperands(),
        ValueRange{*empty}, maps, iterators,
        [&](OpBuilder &b, Location loc, ValueRange args) {
          Value maxVal =
              b.create<arith::MaximumFOp>(loc, args[0], args[1]);
          b.create<linalg::YieldOp>(loc, maxVal);
        });
    rewriter.replaceOp(op, generic.getResults());
    return success();
  }
};

struct MiniLowerToLinalgPass
    : public PassWrapper<MiniLowerToLinalgPass, OperationPass<ModuleOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(MiniLowerToLinalgPass)

  StringRef getArgument() const final { return "mini-lower-to-linalg"; }
  StringRef getDescription() const final {
    return "Lower mini dialect ops to linalg/tensor/arith";
  }

  void getDependentDialects(DialectRegistry &registry) const override {
    registry
        .insert<arith::ArithDialect, math::MathDialect, tensor::TensorDialect, linalg::LinalgDialect>();
  }

  void runOnOperation() override {
    ModuleOp module = getOperation();

    ConversionTarget target(getContext());
    target.addLegalOp<ModuleOp>();
    target.addLegalDialect<func::FuncDialect, arith::ArithDialect,
                            tensor::TensorDialect, linalg::LinalgDialect>();
    target.addIllegalDialect<mini::MiniDialect>();

    RewritePatternSet patterns(&getContext());
    patterns.add<MiniLinearToLinalgPattern, MiniReluToLinalgPattern,
                 MiniAddToLinalgPattern, MiniFlattenToLinalgPattern,
                 MiniBatchNormToLinalgPattern, MiniConv2DToLinalgPattern,
                 MiniMaxPool2DToLinalgPattern>(&getContext());

    if (failed(applyPartialConversion(module, target, std::move(patterns))))
      signalPassFailure();
  }
};

} // namespace

void mlir::registerMiniPasses() {
  PassRegistration<MiniLowerToLinalgPass>();
}
