#include "mini_ops.h"
#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/Func/IR/FuncOps.h"
#include "mlir/Dialect/Linalg/IR/Linalg.h"
#include "mlir/Dialect/PDL/IR/PDL.h"
#include "mlir/Dialect/PDLInterp/IR/PDLInterp.h"
#include "mlir/Dialect/Tensor/IR/Tensor.h"
#include "mlir/Dialect/Math/IR/Math.h"
#include "mlir/IR/Builders.h"
#include "mlir/IR/BuiltinOps.h"
#include "mlir/IR/BuiltinTypes.h"
#include "mlir/IR/Location.h"
#include "mlir/IR/PatternMatch.h"
#include "mlir/IR/TypeRange.h"
#include "mlir/IR/ValueRange.h"
#include "mlir/Parser/Parser.h"
#include "mlir/Pass/Pass.h"
#include "mlir/Pass/PassManager.h"
#include "mlir/Support/FileUtilities.h"
#include "mlir/Support/LogicalResult.h"
#include "mlir/Transforms/DialectConversion.h"
#include "mlir/Transforms/GreedyPatternRewriteDriver.h"
#include "mlir/Transforms/Passes.h"
#include "llvm/ADT/StringRef.h"
#include "llvm/Support/Casting.h"
#include "llvm/Support/CommandLine.h"
#include "llvm/Support/InitLLVM.h"
#include "llvm/Support/LogicalResult.h"
#include "llvm/Support/SourceMgr.h"
#include "llvm/Support/ToolOutputFile.h"
#include "llvm/Support/raw_ostream.h"

#include <cctype>
#include <cstdint>
#include <string>

#include "MiniPatterns.inc"
#include "MiniPatternsPdll.inc"

using namespace mlir;

namespace {
// 匹配mini::ReluOp
struct FuseLinearReluPattern final : OpRewritePattern<mini::ReluOp> {
  using OpRewritePattern<mini::ReluOp>::OpRewritePattern;

  LogicalResult matchAndRewrite(mini::ReluOp reluOp,
                                PatternRewriter &rewriter) const override {
    mini::LinearOp linearOp = reluOp.getInput().getDefiningOp<mini::LinearOp>();
    if (!linearOp || !linearOp->hasOneUse())
      return failure();

    auto fusedOp = rewriter.create<mini::LinearReluOp>(
        reluOp.getLoc(), reluOp.getOutput().getType(), linearOp.getInput(),
        linearOp.getWeightAttr(), linearOp.getBiasAttr(),
        linearOp.getWeightNameAttr(), linearOp.getBiasNameAttr(),
        rewriter.getBoolAttr(true));

    rewriter.replaceOp(reluOp, fusedOp.getOutput());
    rewriter.eraseOp(linearOp);
    return success();
  }
};

struct FuseAddReluPattern final : OpRewritePattern<mini::ReluOp> {
  using OpRewritePattern<mini::ReluOp>::OpRewritePattern;

  LogicalResult matchAndRewrite(mini::ReluOp reluOp,
                                PatternRewriter &rewriter) const override {
    mini::AddOp addOp = reluOp.getInput().getDefiningOp<mini::AddOp>();
    if (!addOp || !addOp->hasOneUse())
      return failure();

    auto fusedOp = rewriter.create<mini::AddReluOp>(
        reluOp.getLoc(), reluOp.getOutput().getType(), addOp.getLhs(),
        addOp.getRhs(), rewriter.getBoolAttr(true));

    rewriter.replaceOp(reluOp, fusedOp.getOutput());
    rewriter.eraseOp(addOp);
    return success();
  }
};
/*
***********************************************************
*                         辅助函数                         *
***********************************************************
*/
// 将输入文本转换为合法的符号名称，只保留字母数字字符，其他字符替换为下划线
static std::string sanitizeForSymbol(llvm::StringRef text) {
  std::string out;
  out.reserve(text.size());
  bool prevUnderscore = false;
  for (unsigned char c : text) {
    if (std::isalnum(c)) {
      out.push_back(static_cast<char>(c));
      prevUnderscore = false;
    } else if (!prevUnderscore) {
      out.push_back('_');
      prevUnderscore = true;
    }
  }
  while (!out.empty() && out.back() == '_')
    out.pop_back();
  if (out.empty())
    out = "v";
  if (std::isdigit(static_cast<unsigned char>(out.front())))
    out.insert(out.begin(), 'v');
  return out;
}

static std::string mangleTypeForSymbol(Type type) {
  std::string printed;
  llvm::raw_string_ostream os(printed);
  type.print(os);
  os.flush();
  return sanitizeForSymbol(printed);
}
// 构建运行时函数调用名称
static std::string buildRuntimeCalleeName(llvm::StringRef baseName,
                                          TypeRange inputs, TypeRange results) {
  std::string name = baseName.str();
  for (Type ty : inputs)
    name += "_arg_" + mangleTypeForSymbol(ty);
  for (Type ty : results)
    name += "_ret_" + mangleTypeForSymbol(ty);
  return name;
}

static func::FuncOp
getOrCreateRuntimeDecl(ModuleOp module, llvm::StringRef baseName,
                       TypeRange inputs, TypeRange results,
                       ConversionPatternRewriter &rewriter) {
  std::string symbolName = buildRuntimeCalleeName(baseName, inputs, results);
  if (auto existing = module.lookupSymbol<func::FuncOp>(symbolName))
    return existing;

  OpBuilder::InsertionGuard guard(rewriter);
  rewriter.setInsertionPointToStart(module.getBody());
  auto fnType = rewriter.getFunctionType(inputs, results);
  auto fn = rewriter.create<func::FuncOp>(module.getLoc(), symbolName, fnType);
  fn.setPrivate();
  return fn;
}
// 功能：将 mini::ReluOp 转换为对 mini_rt_relu 函数的调用
struct MiniReluToFuncCallPattern final : OpConversionPattern<mini::ReluOp> {
  using OpConversionPattern<mini::ReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::ReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    ModuleOp module = op->getParentOfType<ModuleOp>();
    if (!module)
      return rewriter.notifyMatchFailure(op, "expected parent module");

    SmallVector<Type> inputTypes;
    inputTypes.reserve(adaptor.getOperands().size());
    for (Value v : adaptor.getOperands())
      inputTypes.push_back(v.getType());

    auto callee = getOrCreateRuntimeDecl(module, "mini_rt_relu", inputTypes,
                                         op->getResultTypes(), rewriter);
    auto call = rewriter.create<func::CallOp>(op.getLoc(), callee.getSymName(),
                                              op->getResultTypes(),
                                              adaptor.getOperands());
    rewriter.replaceOp(op, call.getResults());
    return success();
  }
};
// 功能：将 mini::AddOp 转换为对 mini_rt_add 函数的调用
struct MiniAddToFuncCallPattern final : OpConversionPattern<mini::AddOp> {
  using OpConversionPattern<mini::AddOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::AddOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    ModuleOp module = op->getParentOfType<ModuleOp>();
    if (!module)
      return rewriter.notifyMatchFailure(op, "expected parent module");

    SmallVector<Type> inputTypes;
    inputTypes.reserve(adaptor.getOperands().size());
    for (Value v : adaptor.getOperands())
      inputTypes.push_back(v.getType());

    auto callee = getOrCreateRuntimeDecl(module, "mini_rt_add", inputTypes,
                                         op->getResultTypes(), rewriter);
    auto call = rewriter.create<func::CallOp>(op.getLoc(), callee.getSymName(),
                                              op->getResultTypes(),
                                              adaptor.getOperands());
    rewriter.replaceOp(op, call.getResults());
    return success();
  }
};
// 功能：将 mini::AddReluOp 转换为对 mini_rt_add_relu 函数的调用，并保留
// fused_relu 属性
struct MiniAddReluToFuncCallPattern final
    : OpConversionPattern<mini::AddReluOp> {
  using OpConversionPattern<mini::AddReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::AddReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    ModuleOp module = op->getParentOfType<ModuleOp>();
    if (!module)
      return rewriter.notifyMatchFailure(op, "expected parent module");

    SmallVector<Type> inputTypes;
    inputTypes.reserve(adaptor.getOperands().size());
    for (Value v : adaptor.getOperands())
      inputTypes.push_back(v.getType());

    auto callee = getOrCreateRuntimeDecl(module, "mini_rt_add_relu", inputTypes,
                                         op->getResultTypes(), rewriter);
    auto call = rewriter.create<func::CallOp>(op.getLoc(), callee.getSymName(),
                                              op->getResultTypes(),
                                              adaptor.getOperands());
    call->setAttr("mini.fused_relu", op.getFusedReluAttr());
    rewriter.replaceOp(op, call.getResults());
    return success();
  }
};

// 功能：将 mini::LinearOp 转换为对 mini_rt_linear
// 函数的调用，并保留权重和偏置的名称属性
struct MiniLinearToFuncCallPattern final : OpConversionPattern<mini::LinearOp> {
  using OpConversionPattern<mini::LinearOp>::OpConversionPattern;

  // mini LinearOp op：匹配到原始的Linear操作
  // adaptor: 包含已转换输入的适配器
  LogicalResult
  matchAndRewrite(mini::LinearOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    ModuleOp module = op->getParentOfType<ModuleOp>();
    if (!module)
      return rewriter.notifyMatchFailure(op, "expected parent module");

    // 收集所有输入操作数的类型，用于创建函数签名
    SmallVector<Type> inputTypes;
    inputTypes.reserve(adaptor.getOperands().size());
    for (Value v : adaptor.getOperands())
      inputTypes.push_back(v.getType());

    // getOrCreateRuntimeDecl：辅助函数，获取或创建运行时函数声明
    auto callee = getOrCreateRuntimeDecl(module, "mini_rt_linear", inputTypes,
                                         op->getResultTypes(), rewriter);

    // 传入loc callee name type列表 operands
    auto call = rewriter.create<func::CallOp>(op.getLoc(), callee.getSymName(),
                                              op->getResultTypes(),
                                              adaptor.getOperands());

    // Keep runtime-compatible debug names for the existing Python parser.
    call->setAttr("mini.weight_name", op.getWeightNameAttr());
    call->setAttr("mini.bias_name", op.getBiasNameAttr());
    // Backward-compat names for old parser versions.
    call->setAttr("mini.weight", op.getWeightNameAttr());
    call->setAttr("mini.bias", op.getBiasNameAttr());
    // 替换原操作
    rewriter.replaceOp(op, call.getResults());
    return success();
  }
};
// 功能：将 mini::LinearReluOp 转换为对 mini_rt_linear_relu
// 函数的调用，并保留相关属性
struct MiniLinearReluToFuncCallPattern final
    : OpConversionPattern<mini::LinearReluOp> {
  using OpConversionPattern<mini::LinearReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::LinearReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    ModuleOp module = op->getParentOfType<ModuleOp>();
    if (!module)
      return rewriter.notifyMatchFailure(op, "expected parent module");

    SmallVector<Type> inputTypes;
    inputTypes.reserve(adaptor.getOperands().size());
    for (Value v : adaptor.getOperands())
      inputTypes.push_back(v.getType());

    auto callee =
        getOrCreateRuntimeDecl(module, "mini_rt_linear_relu", inputTypes,
                               op->getResultTypes(), rewriter);
    auto call = rewriter.create<func::CallOp>(op.getLoc(), callee.getSymName(),
                                              op->getResultTypes(),
                                              adaptor.getOperands());
    call->setAttr("mini.weight_name", op.getWeightNameAttr());
    call->setAttr("mini.bias_name", op.getBiasNameAttr());
    call->setAttr("mini.weight", op.getWeightNameAttr());
    call->setAttr("mini.bias", op.getBiasNameAttr());
    call->setAttr("mini.fused_relu", op.getFusedReluAttr());
    rewriter.replaceOp(op, call.getResults());
    return success();
  }
};

static FailureOr<RankedTensorType> getRankedTensorResultType(Operation *op) {
  auto ty = dyn_cast<RankedTensorType>(op->getResult(0).getType());
  if (!ty)
    return failure();
  return ty;
}

// Build size values for tensor.empty using `shapeLike` for dynamic dims.
// ！！
static FailureOr<SmallVector<OpFoldResult>>
buildSizesFromTensor(Value shapeLike, RankedTensorType type,
                     ConversionPatternRewriter &rewriter) {
  if (!type)
    return failure();
  Location loc = shapeLike.getLoc();
  SmallVector<OpFoldResult> sizes;
  sizes.reserve(type.getRank());
  for (auto it : llvm::enumerate(type.getShape())) {
    if (ShapedType::isDynamic(it.value())) {
      sizes.push_back(rewriter.create<tensor::DimOp>(loc, shapeLike, it.index())
                          .getResult());
    } else {
      sizes.push_back(rewriter.getIndexAttr(it.value()));
    }
  }
  return sizes;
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

static FailureOr<Value>
createEmptyTensorLikeDynamic(Value shapeLike, RankedTensorType type,
                             ConversionPatternRewriter &rewriter) {
  auto sizes = buildSizesFromTensor(shapeLike, type, rewriter);
  if (failed(sizes))
    return failure();
  return rewriter
      .create<tensor::EmptyOp>(shapeLike.getLoc(), *sizes,
                               type.getElementType())
      .getResult();
}
// new add!
// 继承OpConversionPattern<mini::LayerNormOp>，说明这是dialect conversion阶段，专门匹配mini::LayerNormOp的模式
struct MiniLayerNormToStdTensorPattern final
    : OpConversionPattern<mini::LayerNormOp> {
  // 继承父类的构造函数
  using OpConversionPattern<mini::LayerNormOp>::OpConversionPattern;

  // LogicalResult是mlir pattern的统一返回协议
  LogicalResult
  matchAndRewrite(mini::LayerNormOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    // op是原始IR的操作对象，adaptor是operands按照conversion过程重映射后的值
    // OpAdaptor只关心operands/attrs的适配视图，通常不提供result的访问接口，所以result需要去op里面取
    auto inTy = llvm::dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto gammaTy =
        llvm::dyn_cast<RankedTensorType>(adaptor.getGamma().getType());
    auto betaTy = llvm::dyn_cast<RankedTensorType>(adaptor.getBeta().getType());
    auto outTy = llvm::dyn_cast<RankedTensorType>(op.getResult().getType());
    // 只有有一个不是ranked tensor就失败，因为上文cast失败会返回[空指针]
    if (!inTy || !gammaTy || !betaTy || !outTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");

    // 要求四个tensor都是静态shape
    if (!inTy.hasStaticShape() || !gammaTy.hasStaticShape() ||
        !betaTy.hasStaticShape() || !outTy.hasStaticShape())
      return rewriter.notifyMatchFailure(op, "expected static tensor shapes");

    // 对rank有要求
    if (inTy.getRank() != 2 || outTy.getRank() != 2 || gammaTy.getRank() != 1 ||
        betaTy.getRank() != 1)
      return rewriter.notifyMatchFailure(op, "layer_norm expects rank2/rank1");

    // 读取input类型，比如f32
    auto elemTy = inTy.getElementType();
    if (!elemTy.isF32())
      return rewriter.notifyMatchFailure(op, "expects f32 element type");

    // 获取当前op的位置信息，后续创建op都带这个loc
    Location loc = op->getLoc(); 
    // [M, N]
    int64_t M = inTy.getShape()[0]; // 第0维大小
    int64_t N = inTy.getShape()[1]; // 第1维大小

    // 构建行向量类型tensor<M * f32>，后续存每行统计量.一维向量
    // 所以一句话：rowTy
    // 是把“二维输入里的行级统计信息”显式抽成一维张量，方便表达归约、广播和后续计算。
    /* 举个例子
      假设 M=2, N=4：
      ```
      x = [[1, 2, 3, 4],
          [5, 6, 7, 8]]
      ```
      均值：mean = [ (1+2+3+4)/4 , (5+6+7+8)/4 ] = [2.5, 6.5]，类型tensor<2xf32> 方差类似。
      归一化时，对第一行每个元素都减 2.5，第二行每个元素都减 6.5。
      如果用 tensor<2x4xf32> 存均值，就成了：
      ```
      mean = [[2.5, 2.5, 2.5, 2.5],
              [6.5, 6.5, 6.5, 6.5]]
      ```
      虽然数据内容一样，但类型变了。在计算归一化时，你可能不小心把它当成一个普通的二维张量，
      直接逐元素减，结果是对的，但失去了“行级别统计量”的语义，*而且多占了内存。*
  */
    auto rowTy = RankedTensorType::get({M}, elemTy);

    // 创建浮点常量0.0
    auto zero = rewriter.create<arith::ConstantOp>(
        loc, rewriter.getFloatAttr(elemTy, 0.0));
    // 创建浮点常量N，用于除法求平均值/方差
    auto nConst = rewriter.create<arith::ConstantOp>(
        loc, rewriter.getFloatAttr(elemTy, static_cast<double>(N)));

    // ！接口说明：
    // 把epsilon属性materialize成常量op
    // 相当于epsilon是attribute，挂载在op上，并非SSA值
    // arith::ConstantOp把这个属性变成一个真正的SSA值`%eps`
    // 所以后面算var+eps时就能像普通值一样参与运算
    // materialize成op的意思相当于时将静态元数据变成可以参与数据流计算的Value
    // ！作用：
    //  layerNorm里有一步 (x - mean) / sqrt{var}，如果var=0就无效，所以改成
    // (x - mean) / sqrt{var + epilon}就可以保证结果稳定性
    auto epsConst =
        rewriter.create<arith::ConstantOp>(loc, op.getEpsilonAttr());
    // 定义lambda：创建全0的row tensor
    auto makeZeroRowTensor = [&]() -> FailureOr<Value> {
      // 创建空tensor（静态shape）
      auto empty = createEmptyTensorLike(loc, rowTy, rewriter);
      if (failed(empty)) // 创建失败时
        return failure();
      // 构建1D identity索引映射
      auto id1 = AffineMap::getMultiDimIdentityMap(1, rewriter.getContext());
      SmallVector<AffineMap> maps{id1};
      SmallVector<utils::IteratorType> iters{utils::IteratorType::parallel};

      auto fill = rewriter.create<linalg::GenericOp>(
          loc, TypeRange{rowTy}, ValueRange{}, ValueRange{*empty}, maps, iters,
          [&](OpBuilder &nestedBuilder, Location nestedLoc,
              ValueRange blockArgs) {
            (void)blockArgs;
            nestedBuilder.create<linalg::YieldOp>(nestedLoc, zero.getResult());
          });
      return fill.getResult(0);
    };

    auto d0 = rewriter.getAffineDimExpr(0);
    auto d1 = rewriter.getAffineDimExpr(1);
    auto map2D = AffineMap::get(2,0,{d0,d1},rewriter.getContext());
    auto mapRow = AffineMap::get(2, 0, {d0}, rewriter.getContext());
    auto mapCol = AffineMap::get(2, 0, {d1}, rewriter.getContext());
    auto id1 = AffineMap::getMultiDimIdentityMap(1, rewriter.getContext());
    auto id2 = AffineMap::getMultiDimIdentityMap(2, rewriter.getContext());
    SmallVector<utils::IteratorType> rowReduceIters{
        utils::IteratorType::parallel, utils::IteratorType::reduction};
    SmallVector<utils::IteratorType> rowParIters{
        utils::IteratorType::parallel};
    SmallVector<utils::IteratorType> outParIters{
        utils::IteratorType::parallel, utils::IteratorType::parallel};

    // sum_i = sum_j x [i, j]
    auto sumInit = makeZeroRowTensor();
    if (failed(sumInit))
      return rewriter.notifyMatchFailure(op, "failed to create sum init");

    auto sum = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{rowTy}, ValueRange{adaptor.getInput()},
        ValueRange{*sumInit}, SmallVector<AffineMap>{map2D, mapRow},
        rowReduceIters,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
        });
  // mean_i = sum_i / N
    auto meanInit = makeZeroRowTensor();
    if (failed(meanInit))
      return rewriter.notifyMatchFailure(op, "failed to create mean init");

    auto mean = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{rowTy}, sum.getResults(), ValueRange{*meanInit},
        SmallVector<AffineMap>{id1, id1}, rowParIters,
        [&](OpBuilder &nestedBuilder, Location nestedLoc, ValueRange blockArgs) {
          auto div = nestedBuilder.create<arith::DivFOp>(
              nestedLoc, blockArgs[0], nConst.getResult());
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, div.getResult());
        });

    // var_sum_i = sum_j (x[i,j] - mean_i)^2
    auto varSumInit = makeZeroRowTensor();
    if (failed(varSumInit))
      return rewriter.notifyMatchFailure(op, "failed to create var sum init");

    auto varSum = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{rowTy},
        ValueRange{adaptor.getInput(), mean.getResult(0)},
        ValueRange{*varSumInit},
        SmallVector<AffineMap>{map2D, mapRow, mapRow}, rowReduceIters,
        [&](OpBuilder &nestedBuilder, Location nestedLoc, ValueRange blockArgs) {
          auto diff = nestedBuilder.create<arith::SubFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          auto sq = nestedBuilder.create<arith::MulFOp>(
              nestedLoc, diff.getResult(), diff.getResult());
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, sq.getResult(), blockArgs[2]);
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
        });

    // var_i = var_sum_i / N
    auto varInit = makeZeroRowTensor();
    if (failed(varInit))
      return rewriter.notifyMatchFailure(op, "failed to create var init");

    auto var = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{rowTy}, varSum.getResults(), ValueRange{*varInit},
        SmallVector<AffineMap>{id1, id1}, rowParIters,
        [&](OpBuilder &nestedBuilder, Location nestedLoc, ValueRange blockArgs) {
          auto div = nestedBuilder.create<arith::DivFOp>(
              nestedLoc, blockArgs[0], nConst.getResult());
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, div.getResult());
        });

    // y[i,j] = ((x-mean)/sqrt(var+eps))*gamma[j] + beta[j]
    auto outEmpty = createEmptyTensorLike(loc, outTy, rewriter);
    if (failed(outEmpty))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    auto out = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{outTy},
        ValueRange{adaptor.getInput(), mean.getResult(0), var.getResult(0),
                   adaptor.getGamma(), adaptor.getBeta()},
        ValueRange{*outEmpty},
        SmallVector<AffineMap>{map2D, mapRow, mapRow, mapCol, mapCol, id2},
        outParIters,
        [&](OpBuilder &nestedBuilder, Location nestedLoc, ValueRange blockArgs) {
          auto centered = nestedBuilder.create<arith::SubFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          auto varEps = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, blockArgs[2], epsConst.getResult());
          auto stdv = nestedBuilder.create<math::SqrtOp>(
              nestedLoc, varEps.getResult());
          auto norm = nestedBuilder.create<arith::DivFOp>(
              nestedLoc, centered.getResult(), stdv.getResult());
          auto scaled = nestedBuilder.create<arith::MulFOp>(
              nestedLoc, norm.getResult(), blockArgs[3]);
          auto y = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, scaled.getResult(), blockArgs[4]);
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, y.getResult());
        });

    rewriter.replaceOp(op, out.getResults());
    return llvm::success();
  }
};

// 功能：将 mini::ReluOp 转换为 linalg::GenericOp，使用 arith::MaximumFOp 实现
// ReLU 激活
struct MiniReluToStdTensorPattern final : OpConversionPattern<mini::ReluOp> {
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
    auto identity =
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(
        rank, utils::IteratorType::parallel);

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

// 动态形状版本：输出 shape 来源于输入张量。
struct MiniReluToStdTensorDynamicPattern final
    : OpConversionPattern<mini::ReluOp> {
  using OpConversionPattern<mini::ReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::ReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto outTy = getRankedTensorResultType(op.getOperation());
    if (failed(outTy))
      return rewriter.notifyMatchFailure(op, "expected ranked tensor result");

    auto empty =
        createEmptyTensorLikeDynamic(adaptor.getInput(), *outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "failed to build dynamic output");

    int64_t rank = outTy->getRank();
    auto identity =
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(
        rank, utils::IteratorType::parallel);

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

// 功能：将 mini::AddOp 转换为 linalg::GenericOp，使用 arith::AddFOp 实现加法
struct MiniAddToStdTensorPattern final : OpConversionPattern<mini::AddOp> {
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
    auto identity =
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(
        rank, utils::IteratorType::parallel);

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

// 动态形状版本：输出 shape 来源于 lhs。
struct MiniAddToStdTensorDynamicPattern final
    : OpConversionPattern<mini::AddOp> {
  using OpConversionPattern<mini::AddOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::AddOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto outTy = getRankedTensorResultType(op.getOperation());
    if (failed(outTy))
      return rewriter.notifyMatchFailure(op, "expected ranked tensor result");

    auto empty =
        createEmptyTensorLikeDynamic(adaptor.getLhs(), *outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "failed to build dynamic output");

    int64_t rank = outTy->getRank();
    auto identity =
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(
        rank, utils::IteratorType::parallel);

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

// 功能：将 mini::AddReluOp 转换为 linalg::GenericOp，实现加法和可选的 ReLU 激活
struct MiniAddReluToStdTensorPattern final
    : OpConversionPattern<mini::AddReluOp> {
  using OpConversionPattern<mini::AddReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::AddReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto outTy = getRankedTensorResultType(op.getOperation());
    if (failed(outTy))
      return rewriter.notifyMatchFailure(op, "expected ranked tensor result");

    auto empty = createEmptyTensorLike(op.getLoc(), *outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "expected static result shape");

    int64_t rank = outTy->getRank();
    auto identity =
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(
        rank, utils::IteratorType::parallel);

    auto zero = rewriter.create<arith::ConstantOp>(
        op.getLoc(), rewriter.getFloatAttr(outTy->getElementType(), 0.0));
    auto generic = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{*outTy}, adaptor.getOperands(),
        ValueRange{*empty}, indexingMaps, iteratorTypes,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          if (op.getFusedRelu()) {
            auto relu = nestedBuilder.create<arith::MaximumFOp>(
                nestedLoc, add.getResult(), zero.getResult());
            nestedBuilder.create<linalg::YieldOp>(nestedLoc, relu.getResult());
          } else {
            nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
          }
        });
    rewriter.replaceOp(op, generic.getResults());
    return success();
  }
};

// 动态形状版本：输出 shape 来源于 lhs。
struct MiniAddReluToStdTensorDynamicPattern final
    : OpConversionPattern<mini::AddReluOp> {
  using OpConversionPattern<mini::AddReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::AddReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto outTy = getRankedTensorResultType(op.getOperation());
    if (failed(outTy))
      return rewriter.notifyMatchFailure(op, "expected ranked tensor result");

    auto empty =
        createEmptyTensorLikeDynamic(adaptor.getLhs(), *outTy, rewriter);
    if (failed(empty))
      return rewriter.notifyMatchFailure(op, "failed to build dynamic output");

    int64_t rank = outTy->getRank();
    auto identity =
        AffineMap::getMultiDimIdentityMap(rank, rewriter.getContext());
    SmallVector<AffineMap> indexingMaps{identity, identity, identity};
    SmallVector<utils::IteratorType> iteratorTypes(
        rank, utils::IteratorType::parallel);

    auto zero = rewriter.create<arith::ConstantOp>(
        op.getLoc(), rewriter.getFloatAttr(outTy->getElementType(), 0.0));
    auto generic = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{*outTy}, adaptor.getOperands(),
        ValueRange{*empty}, indexingMaps, iteratorTypes,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          if (op.getFusedRelu()) {
            auto relu = nestedBuilder.create<arith::MaximumFOp>(
                nestedLoc, add.getResult(), zero.getResult());
            nestedBuilder.create<linalg::YieldOp>(nestedLoc, relu.getResult());
          } else {
            nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
          }
        });
    rewriter.replaceOp(op, generic.getResults());
    return success();
  }
};

// 功能：将 mini::LinearOp 转换为两个
// linalg::GenericOp，分别实现偏置初始化和矩阵乘法
struct MiniLinearToStdTensorPattern final
    : OpConversionPattern<mini::LinearOp> {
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
      return rewriter.notifyMatchFailure(op,
                                         "linear expects rank2/rank1 tensors");

    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias = rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());

    auto emptyOut = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(emptyOut))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    auto d0 = rewriter.getAffineDimExpr(0);
    auto d1 = rewriter.getAffineDimExpr(1);
    auto d2 = rewriter.getAffineDimExpr(2);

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

    SmallVector<AffineMap> linearMaps{
        AffineMap::get(3, 0, {d0, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d1, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d0, d1}, rewriter.getContext()),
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

// 功能：将 mini::LinearReluOp 转换为三个
// linalg::GenericOp，分别实现偏置初始化、矩阵乘法和可选的 ReLU 激活
struct MiniLinearReluToStdTensorPattern final
    : OpConversionPattern<mini::LinearReluOp> {
  using OpConversionPattern<mini::LinearReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::LinearReluOp op, OpAdaptor adaptor,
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
      return rewriter.notifyMatchFailure(
          op, "linear_relu expects rank2/rank1 tensors");

    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias = rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());

    auto emptyOut = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(emptyOut))
      return rewriter.notifyMatchFailure(op, "failed to create output tensor");

    auto d0 = rewriter.getAffineDimExpr(0);
    auto d1 = rewriter.getAffineDimExpr(1);
    auto d2 = rewriter.getAffineDimExpr(2);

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

    SmallVector<AffineMap> linearMaps{
        AffineMap::get(3, 0, {d0, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d1, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d0, d1}, rewriter.getContext()),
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

    if (!op.getFusedRelu()) {
      rewriter.replaceOp(op, linear.getResults());
      return success();
    }

    auto reluEmpty = createEmptyTensorLike(op.getLoc(), outTy, rewriter);
    if (failed(reluEmpty))
      return rewriter.notifyMatchFailure(op,
                                         "failed to create relu output tensor");

    auto identity = AffineMap::getMultiDimIdentityMap(2, rewriter.getContext());
    SmallVector<AffineMap> reluMaps{identity, identity};
    SmallVector<utils::IteratorType> reluIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel};
    auto zero = rewriter.create<arith::ConstantOp>(
        op.getLoc(), rewriter.getFloatAttr(outTy.getElementType(), 0.0));
    auto relu = rewriter.create<linalg::GenericOp>(
        op.getLoc(), TypeRange{outTy}, linear.getResults(),
        ValueRange{*reluEmpty}, reluMaps, reluIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto maxf = nestedBuilder.create<arith::MaximumFOp>(
              nestedLoc, blockArgs[0], zero.getResult());
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, maxf.getResult());
        });
    rewriter.replaceOp(op, relu.getResults());
    return success();
  }
};

// 动态形状版本：允许 batch 维动态，输出空 tensor 由输入/权重推导。
struct MiniLinearToStdTensorDynamicPattern final
    : OpConversionPattern<mini::LinearOp> {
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
    if (inTy.getRank() != 2 || outTy.getRank() != 2 ||
        weightTy.getRank() != 2 || biasTy.getRank() != 1)
      return rewriter.notifyMatchFailure(op,
                                         "linear expects rank2/rank1 tensors");

    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias = rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());

    // 输出形状：batch 来自输入 dim0，out_feat 来自权重 dim0（或常量）。
    SmallVector<OpFoldResult> outSizes;
    outSizes.reserve(2);
    Location loc = op.getLoc();
    // batch
    if (outTy.isDynamicDim(0))
      outSizes.push_back(
          rewriter.create<tensor::DimOp>(loc, adaptor.getInput(), 0)
              .getResult());
    else
      outSizes.push_back(rewriter.getIndexAttr(outTy.getShape()[0]));
    // out features
    int64_t outFeat = outTy.getShape()[1];
    if (ShapedType::isDynamic(outFeat))
      outSizes.push_back(
          rewriter.create<tensor::DimOp>(loc, weight, 0).getResult());
    else
      outSizes.push_back(rewriter.getIndexAttr(outFeat));

    auto emptyOut =
        rewriter.create<tensor::EmptyOp>(loc, outSizes, outTy.getElementType())
            .getResult();

    auto d0 = rewriter.getAffineDimExpr(0);
    auto d1 = rewriter.getAffineDimExpr(1);
    auto d2 = rewriter.getAffineDimExpr(2);

    SmallVector<AffineMap> biasMaps{
        AffineMap::get(2, 0, {d1}, rewriter.getContext()),
        AffineMap::getMultiDimIdentityMap(2, rewriter.getContext()),
    };
    SmallVector<utils::IteratorType> biasIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel};

    auto biasFilled = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{outTy}, ValueRange{bias}, ValueRange{emptyOut}, biasMaps,
        biasIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, blockArgs[0]);
        });

    SmallVector<AffineMap> linearMaps{
        AffineMap::get(3, 0, {d0, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d1, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d0, d1}, rewriter.getContext()),
    };
    SmallVector<utils::IteratorType> linearIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel,
        utils::IteratorType::reduction};

    auto linear = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{outTy}, ValueRange{adaptor.getInput(), weight},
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

// 动态形状版本的 linear_relu
struct MiniLinearReluToStdTensorDynamicPattern final
    : OpConversionPattern<mini::LinearReluOp> {
  using OpConversionPattern<mini::LinearReluOp>::OpConversionPattern;

  LogicalResult
  matchAndRewrite(mini::LinearReluOp op, OpAdaptor adaptor,
                  ConversionPatternRewriter &rewriter) const override {
    auto inTy = dyn_cast<RankedTensorType>(adaptor.getInput().getType());
    auto outTy = dyn_cast<RankedTensorType>(op.getResult().getType());
    auto weightTy = dyn_cast<RankedTensorType>(op.getWeight().getType());
    auto biasTy = dyn_cast<RankedTensorType>(op.getBias().getType());
    if (!inTy || !outTy || !weightTy || !biasTy)
      return rewriter.notifyMatchFailure(op, "expected ranked tensor types");
    if (inTy.getRank() != 2 || outTy.getRank() != 2 ||
        weightTy.getRank() != 2 || biasTy.getRank() != 1)
      return rewriter.notifyMatchFailure(
          op, "linear_relu expects rank2/rank1 tensors");

    Value weight =
        rewriter.create<arith::ConstantOp>(op.getLoc(), op.getWeight());
    Value bias = rewriter.create<arith::ConstantOp>(op.getLoc(), op.getBias());

    SmallVector<OpFoldResult> outSizes;
    outSizes.reserve(2);
    Location loc = op.getLoc();
    if (outTy.isDynamicDim(0))
      outSizes.push_back(
          rewriter.create<tensor::DimOp>(loc, adaptor.getInput(), 0)
              .getResult());
    else
      outSizes.push_back(rewriter.getIndexAttr(outTy.getShape()[0]));
    int64_t outFeat = outTy.getShape()[1];
    if (ShapedType::isDynamic(outFeat))
      outSizes.push_back(
          rewriter.create<tensor::DimOp>(loc, weight, 0).getResult());
    else
      outSizes.push_back(rewriter.getIndexAttr(outFeat));

    auto emptyOut =
        rewriter.create<tensor::EmptyOp>(loc, outSizes, outTy.getElementType())
            .getResult();

    auto d0 = rewriter.getAffineDimExpr(0);
    auto d1 = rewriter.getAffineDimExpr(1);
    auto d2 = rewriter.getAffineDimExpr(2);

    SmallVector<AffineMap> biasMaps{
        AffineMap::get(2, 0, {d1}, rewriter.getContext()),
        AffineMap::getMultiDimIdentityMap(2, rewriter.getContext()),
    };
    SmallVector<utils::IteratorType> biasIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel};

    auto biasFilled = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{outTy}, ValueRange{bias}, ValueRange{emptyOut}, biasMaps,
        biasIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, blockArgs[0]);
        });

    SmallVector<AffineMap> linearMaps{
        AffineMap::get(3, 0, {d0, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d1, d2}, rewriter.getContext()),
        AffineMap::get(3, 0, {d0, d1}, rewriter.getContext()),
    };
    SmallVector<utils::IteratorType> linearIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel,
        utils::IteratorType::reduction};

    auto linear = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{outTy}, ValueRange{adaptor.getInput(), weight},
        biasFilled.getResults(), linearMaps, linearIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto mul = nestedBuilder.create<arith::MulFOp>(
              nestedLoc, blockArgs[0], blockArgs[1]);
          auto add = nestedBuilder.create<arith::AddFOp>(
              nestedLoc, mul.getResult(), blockArgs[2]);
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, add.getResult());
        });

    if (!op.getFusedRelu()) {
      rewriter.replaceOp(op, linear.getResults());
      return success();
    }

    auto reluEmpty =
        rewriter.create<tensor::EmptyOp>(loc, outSizes, outTy.getElementType())
            .getResult();

    auto identity = AffineMap::getMultiDimIdentityMap(2, rewriter.getContext());
    SmallVector<AffineMap> reluMaps{identity, identity};
    SmallVector<utils::IteratorType> reluIterators{
        utils::IteratorType::parallel, utils::IteratorType::parallel};
    auto zero = rewriter.create<arith::ConstantOp>(
        loc, rewriter.getFloatAttr(outTy.getElementType(), 0.0));
    auto relu = rewriter.create<linalg::GenericOp>(
        loc, TypeRange{outTy}, linear.getResults(), ValueRange{reluEmpty},
        reluMaps, reluIterators,
        [&](OpBuilder &nestedBuilder, Location nestedLoc,
            ValueRange blockArgs) {
          auto maxf = nestedBuilder.create<arith::MaximumFOp>(
              nestedLoc, blockArgs[0], zero.getResult());
          nestedBuilder.create<linalg::YieldOp>(nestedLoc, maxf.getResult());
        });
    rewriter.replaceOp(op, relu.getResults());
    return success();
  }
};

struct MiniLowerToStdTensorPass
    : public PassWrapper<MiniLowerToStdTensorPass, OperationPass<ModuleOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(MiniLowerToStdTensorPass)

  StringRef getArgument() const final { return "mini-lower-to-std-tensor"; }
  StringRef getDescription() const final {
    return "Lower mini dialect ops to standard tensor/linalg/arith dialects";
  }

  void getDependentDialects(DialectRegistry &registry) const override {
    registry.insert<arith::ArithDialect, tensor::TensorDialect,
                    linalg::LinalgDialect>();
  }

  void runOnOperation() override {
    ModuleOp module = getOperation();

    ConversionTarget target(getContext());
    target.addLegalOp<ModuleOp>();
    target.addLegalDialect<func::FuncDialect, arith::ArithDialect,
                           tensor::TensorDialect, linalg::LinalgDialect>();
    target.addIllegalDialect<mini::MiniDialect>();

    RewritePatternSet patterns(&getContext());
    patterns.add<MiniLinearToStdTensorPattern, MiniLinearReluToStdTensorPattern,
                 MiniReluToStdTensorPattern, MiniAddToStdTensorPattern,
                 MiniAddReluToStdTensorPattern>(&getContext());

    if (failed(applyPartialConversion(module, target, std::move(patterns))))
      signalPassFailure();
  }
};

struct MiniLowerToStdTensorDynamicPass
    : public PassWrapper<MiniLowerToStdTensorDynamicPass,
                         OperationPass<ModuleOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(MiniLowerToStdTensorDynamicPass)

  StringRef getArgument() const final {
    return "mini-lower-to-std-tensor-dynamic";
  }
  StringRef getDescription() const final {
    return "Lower mini dialect ops to tensor/linalg/arith (dynamic shapes)";
  }

  void getDependentDialects(DialectRegistry &registry) const override {
    registry.insert<arith::ArithDialect, tensor::TensorDialect,
                    linalg::LinalgDialect>();
  }

  void runOnOperation() override {
    ModuleOp module = getOperation();

    ConversionTarget target(getContext());
    target.addLegalOp<ModuleOp>();
    target.addLegalDialect<func::FuncDialect, arith::ArithDialect,
                           tensor::TensorDialect, linalg::LinalgDialect>();
    target.addIllegalDialect<mini::MiniDialect>();

    RewritePatternSet patterns(&getContext());
    patterns.add<MiniLinearToStdTensorDynamicPattern,
                 MiniLinearReluToStdTensorDynamicPattern,
                 MiniReluToStdTensorDynamicPattern,
                 MiniAddToStdTensorDynamicPattern,
                 MiniAddReluToStdTensorDynamicPattern>(&getContext());

    if (failed(applyPartialConversion(module, target, std::move(patterns))))
      signalPassFailure();
  }
};

// 第二个此Pass操作的是整个模块（ModuleOp）
struct MiniLowerToFuncCallsPass
    : public PassWrapper<MiniLowerToFuncCallsPass, OperationPass<ModuleOp>> {

  // MLIR宏，为Pass生成唯一的类型ID，用于注册和识别Pass
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(MiniLowerToFuncCallsPass)

  StringRef getArgument() const final { return "mini-lower-to-func-calls"; }
  StringRef getDescription() const final {
    return "Lower mini dialect ops to func.call runtime stubs";
  }

  void runOnOperation() override {
    // 返回当前Pass正在处理的操作
    // 由于这个Pass是OperationPass<ModuleOp>，所以getOperation()返回的是ModuleOp
    ModuleOp module = getOperation();

    // 指定谁是合法和非法
    ConversionTarget target(getContext());
    target.addLegalOp<ModuleOp>();
    target.addLegalDialect<func::FuncDialect>();
    target.addIllegalDialect<mini::MiniDialect>();

    RewritePatternSet patterns(&getContext());
    // 添加多种重写模式：1. 将linear，linear_relu，relu，add转换为func.call
    patterns.add<MiniLinearToFuncCallPattern, MiniLinearReluToFuncCallPattern,
                 MiniReluToFuncCallPattern, MiniAddToFuncCallPattern,
                 MiniAddReluToFuncCallPattern>(&getContext());

    if (failed(applyPartialConversion(module, target, std::move(patterns))))
      signalPassFailure();
  }
};
/*
转换结果（示意）：
- mini.linear      -> func.call @mini_rt_linear_...
- mini.relu        -> func.call @mini_rt_relu_...
- mini.add         -> func.call @mini_rt_add_...
- mini.add_relu    -> func.call @mini_rt_add_relu_...
- mini.linear_relu -> func.call @mini_rt_linear_relu_...

其中 callee 名会携带输入/输出类型后缀，避免不同签名冲突。
*/

// 第二个模板参数表示
struct MiniFirstOptimizePass
    : public PassWrapper<MiniFirstOptimizePass, OperationPass<func::FuncOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(MiniFirstOptimizePass)

  StringRef getArgument() const final { return "mini-first-optimize"; }
  StringRef getDescription() const final {
    return "First mini optimization pass: linear+relu fusion, add+relu "
           "fusion, and redundant relu elimination";
  }

  void getDependentDialects(DialectRegistry &registry) const override {
    registry.insert<pdl::PDLDialect, pdl_interp::PDLInterpDialect>();
  }

  void runOnOperation() override {
    func::FuncOp func = getOperation();
    RewritePatternSet patterns(&getContext());
    //
    patterns.add<FuseLinearReluPattern>(&getContext());
    patterns.add<FuseAddReluPattern>(&getContext());
    populateWithGenerated(patterns);
    populateGeneratedPDLLPatterns(patterns);

    FrozenRewritePatternSet frozenPatterns(std::move(patterns));
    GreedyRewriteConfig config;
    config.fold = true;
    if (failed(applyPatternsGreedily(func, frozenPatterns, config))) {
      signalPassFailure();
    }
  }
};
} // namespace

static llvm::cl::opt<std::string>
    inputFilename(llvm::cl::Positional, llvm::cl::desc("<input mlir file>"),
                  llvm::cl::init("-"));

static llvm::cl::opt<std::string>
    outputFilename("o", llvm::cl::desc("Output filename"),
                   llvm::cl::value_desc("filename"), llvm::cl::init("-"));

static llvm::cl::opt<bool> lowerToFuncCalls(
    "lower-to-func-calls",
    llvm::cl::desc("Lower mini dialect ops to func.call runtime stubs"),
    llvm::cl::init(false));

static llvm::cl::opt<bool> lowerToStdTensor(
    "lower-to-std-tensor",
    llvm::cl::desc("Lower mini dialect ops to standard tensor/linalg dialects"),
    llvm::cl::init(false));

static llvm::cl::opt<bool> lowerToStdTensorDynamic(
    "lower-to-std-tensor-dynamic",
    llvm::cl::desc("Lower mini dialect ops to standard tensor/linalg dialects "
                   "(dynamic shapes friendly)"),
    llvm::cl::init(false));

static llvm::cl::opt<bool> skipFirstOptimize(
    "skip-first-optimize",
    llvm::cl::desc("Skip mini-first-optimize pass before lowering"),
    llvm::cl::init(false));

int main(int argc, char **argv) {
  llvm::InitLLVM y(argc, argv);
  llvm::cl::ParseCommandLineOptions(
      argc, argv,
      "mini-mlir-opt: first MLIR optimization attempt for mini dialect\n");
  int enabledLowerings = static_cast<int>(lowerToFuncCalls) +
                         static_cast<int>(lowerToStdTensor) +
                         static_cast<int>(lowerToStdTensorDynamic);
  if (enabledLowerings > 1) {
    llvm::errs() << "Cannot combine lowering modes. Pick one of: "
                 << "--lower-to-func-calls, --lower-to-std-tensor, "
                 << "--lower-to-std-tensor-dynamic.\n";
    return 1;
  }

  DialectRegistry registry;
  registry.insert<func::FuncDialect, mini::MiniDialect, pdl::PDLDialect,
                  pdl_interp::PDLInterpDialect, arith::ArithDialect,
                  tensor::TensorDialect, linalg::LinalgDialect>();
  MLIRContext context(registry);
  context.allowUnregisteredDialects(false);

  llvm::SourceMgr sourceMgr;
  llvm::StringRef input = inputFilename;
  auto file = openInputFile(input);
  if (!file) {
    llvm::errs() << "Failed to open input file: " << input << "\n";
    return 1;
  }
  sourceMgr.AddNewSourceBuffer(std::move(file), llvm::SMLoc());

  OwningOpRef<ModuleOp> module = parseSourceFile<ModuleOp>(sourceMgr, &context);
  if (!module) {
    llvm::errs() << "Failed to parse MLIR module\n";
    return 1;
  }

  PassManager pm(&context);
  pm.enableVerifier(true);
  if (!skipFirstOptimize) {
    pm.addNestedPass<func::FuncOp>(std::make_unique<MiniFirstOptimizePass>());
    pm.addPass(createCanonicalizerPass());
    pm.addPass(createCSEPass());
  }
  if (lowerToFuncCalls) {
    pm.addPass(std::make_unique<MiniLowerToFuncCallsPass>());
    pm.addPass(createCanonicalizerPass());
    pm.addPass(createCSEPass());
  }
  if (lowerToStdTensor) {
    pm.addPass(std::make_unique<MiniLowerToStdTensorPass>());
    pm.addPass(createCanonicalizerPass());
    pm.addPass(createCSEPass());
  }
  if (lowerToStdTensorDynamic) {
    pm.addPass(std::make_unique<MiniLowerToStdTensorDynamicPass>());
    pm.addPass(createCanonicalizerPass());
    pm.addPass(createCSEPass());
  }

  if (failed(pm.run(*module))) {
    llvm::errs() << "Pass pipeline failed\n";
    return 1;
  }

  std::string errorMessage;
  auto output = openOutputFile(outputFilename, &errorMessage);
  if (!output) {
    llvm::errs() << "Failed to open output file: " << errorMessage << "\n";
    return 1;
  }

  module->print(output->os());
  output->keep();
  return 0;
}
