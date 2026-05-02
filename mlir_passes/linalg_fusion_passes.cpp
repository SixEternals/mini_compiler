#include "linalg_fusion_passes.h"

#include "mlir/Dialect/Arith/IR/Arith.h"
#include "mlir/Dialect/Func/IR/FuncOps.h"
#include "mlir/Dialect/Linalg/IR/Linalg.h"
#include "mlir/Dialect/Tensor/IR/Tensor.h"
#include "mlir/IR/BuiltinTypes.h"
#include "mlir/IR/PatternMatch.h"
#include "mlir/Pass/Pass.h"
#include "mlir/Transforms/GreedyPatternRewriteDriver.h"

using namespace mlir;

//===----------------------------------------------------------------------===//
// FuseGenericOpPattern: fuse a producer linalg.generic into its consumer
//===----------------------------------------------------------------------===//

namespace {

struct FuseGenericOpPattern final
    : OpRewritePattern<linalg::GenericOp> {
  using OpRewritePattern<linalg::GenericOp>::OpRewritePattern;

  LogicalResult matchAndRewrite(linalg::GenericOp consumer,
                                PatternRewriter &rewriter) const override {
    // Walk consumer inputs to find one that is a producer generic's output.
    for (auto [i, input] : llvm::enumerate(consumer.getInputs())) {
      auto producer = input.template getDefiningOp<linalg::GenericOp>();
      if (!producer || !producer->hasOneUse())
        continue;

      // The two ops must be in the same block.
      if (producer->getBlock() != consumer->getBlock())
        continue;

      // Only support scalar element types (both float and int).
      RankedTensorType pResultTy =
          dyn_cast<RankedTensorType>(producer->getResult(0).getType());
      RankedTensorType cResultTy =
          dyn_cast<RankedTensorType>(consumer->getResult(0).getType());
      if (!pResultTy || !cResultTy)
        continue;

      // Only fuse when producer and consumer output shapes match.
      // Prevents cascading fusion across layers with different shapes.
      if (pResultTy != cResultTy)
        continue;

      return fuseProducerIntoConsumer(producer, consumer, i, rewriter);
    }
    return failure();
  }

  LogicalResult fuseProducerIntoConsumer(linalg::GenericOp producer,
                                         linalg::GenericOp consumer,
                                         unsigned consumedInputIdx,
                                         PatternRewriter &rewriter) const {
    Location loc = consumer.getLoc();

    // Collect producer inputs + consumer non-consumed inputs.
    SmallVector<Value> fusedIns(producer.getInputs().begin(),
                                producer.getInputs().end());
    for (auto [j, input] : llvm::enumerate(consumer.getInputs())) {
      if (j != consumedInputIdx)
        fusedIns.push_back(input);
    }

    // Build the fused indexing maps:
    //   producer_input_maps..., consumer_non_consumed_input_maps..., consumer_output_map
    SmallVector<AffineMap> fusedMaps;
    unsigned pNumInputs = producer.getInputs().size();
    auto pMaps = producer.getIndexingMapsArray();
    for (unsigned idx = 0; idx < pNumInputs; ++idx)
      fusedMaps.push_back(pMaps[idx]);

    // For consumer, skip the consumed-input map; keep the rest.
    auto consumerMaps = consumer.getIndexingMapsArray();
    for (auto [j, map] : llvm::enumerate(consumerMaps)) {
      if (j == consumedInputIdx)
        continue;
      fusedMaps.push_back(map);
    }

    // Iterator types: producer's iterators are the primary ones (they include
    // reduction dims for matmul). Consumer adds parallel dims only if new.
    SmallVector<utils::IteratorType> fusedIterators(
        producer.getIteratorTypesArray());

    for (utils::IteratorType t : consumer.getIteratorTypesArray()) {
      if (llvm::is_contained(fusedIterators, t))
        continue;
      fusedIterators.push_back(t);
    }

    // Expand consumer-origin maps to match the fused dim count.
    unsigned numFusedDims = fusedIterators.size();
    unsigned consumerMapRank = consumer.getIteratorTypesArray().size();
    for (unsigned i = pNumInputs; i < fusedMaps.size(); ++i) {
      auto &map = fusedMaps[i];
      if (map.getNumDims() < numFusedDims)
        map = AffineMap::get(numFusedDims, 0, map.getResults(),
                             rewriter.getContext());
    }

    // Determine init tensor — use the producer's output init since the matmul
    // result is accumulated there. But the consumer owns the final output init.
    SmallVector<Value> fusedOuts(producer.getOutputs().begin(),
                                  producer.getOutputs().end());

    // Build the fused generic op.
    auto fusedOp = rewriter.create<linalg::GenericOp>(
        loc,
        /*resultTypes=*/consumer->getResultTypes(),
        /*inputs=*/fusedIns,
        /*outputs=*/fusedOuts,
        /*indexingMaps=*/fusedMaps,
        /*iteratorTypes=*/fusedIterators,
        /*bodyBuilder=*/[&](OpBuilder &b, Location nestedLoc,
                             ValueRange blockArgs) {
          // blockArgs layout: [producer.inputs..., consumer.remaining.inputs..., outputs...]
          // where outputs = producer.outputs (we reuse them for the fused op).
          unsigned pNumInputs2 = producer.getInputs().size();
          unsigned pNumOutputs = producer.getOutputs().size();
          unsigned cNumInputs = consumer.getInputs().size();
          unsigned cNumOutputs = consumer.getOutputs().size();

          // inputs_{fused} = inputs_{producer} + (inputs_{consumer} \ consumed)
          unsigned cRemainingInputs = cNumInputs - 1; // minus consumed one
          unsigned fusedNumInputs = pNumInputs2 + cRemainingInputs;

          ValueRange pInArgs = blockArgs.slice(0, pNumInputs2);
          ValueRange cRemainingInArgs = blockArgs.slice(pNumInputs2, cRemainingInputs);
          // Output args: only producer's outputs (we reuse its output init).
          // Consumer output inits are producer outputs.
          ValueRange outArgs = blockArgs.slice(fusedNumInputs, pNumOutputs);

          // Producer body expects: (pInArgs..., outArgs[0..pNumOutputs))
          SmallVector<Value> pBodyArgs(pInArgs.begin(), pInArgs.end());
          for (unsigned o = 0; o < pNumOutputs; ++o)
            pBodyArgs.push_back(outArgs[o]);

          // Run producer body, collect its yield result.
          IRMapping mapper;
          Block &pBlock = producer.getRegion().front();
          for (auto [origArg, mappedArg] :
               llvm::zip(pBlock.getArguments(), pBodyArgs))
            mapper.map(origArg, mappedArg);

          Value producerResult;
          for (Operation &op : pBlock) {
            if (auto yieldOp = dyn_cast<linalg::YieldOp>(op)) {
              producerResult = mapper.lookup(yieldOp.getOperand(0));
              break;
            }
            b.clone(op, mapper);
          }
          if (!producerResult) {
            emitError(loc, "producer linalg.generic has no yield");
            return;
          }

          // Consumer body expects: (consumed_producer_result,
          //   cRemainingInArgs..., outArgs[0..cNumOutputs))
          Block &cBlock = consumer.getRegion().front();
          SmallVector<Value> cBodyArgs;
          cBodyArgs.reserve(cBlock.getNumArguments());
          size_t nextRemainingInput = 0;
          size_t nextOutput = 0;
          for (unsigned j = 0; j < cBlock.getNumArguments(); ++j) {
            if (j == consumedInputIdx)
              cBodyArgs.push_back(producerResult);
            else if (j < cNumInputs)
              cBodyArgs.push_back(cRemainingInArgs[nextRemainingInput++]);
            else
              cBodyArgs.push_back(outArgs[nextOutput++]);
          }

          // Clone consumer body, replacing its yield.
          for (auto [origArg, mappedArg] :
               llvm::zip(cBlock.getArguments(), cBodyArgs))
            mapper.map(origArg, mappedArg);
          for (Operation &op : cBlock) {
            if (isa<linalg::YieldOp>(op)) {
              auto yieldVal = mapper.lookup(
                  cast<linalg::YieldOp>(op).getOperand(0));
              b.create<linalg::YieldOp>(nestedLoc, yieldVal);
              break;
            }
            b.clone(op, mapper);
          }
        });

    rewriter.replaceOp(consumer, fusedOp.getResults());
    rewriter.eraseOp(producer);
    return success();
  }
};

//===----------------------------------------------------------------------===//
// LinalgFusionPass
//===----------------------------------------------------------------------===//

struct LinalgFusionPass
    : public PassWrapper<LinalgFusionPass, OperationPass<func::FuncOp>> {
  MLIR_DEFINE_EXPLICIT_INTERNAL_INLINE_TYPE_ID(LinalgFusionPass)

  StringRef getArgument() const final { return "linalg-fuse-generic"; }
  StringRef getDescription() const final {
    return "Fuse adjacent linalg.generic ops: producer generic → consumer generic";
  }

  void getDependentDialects(DialectRegistry &registry) const override {
    registry.insert<linalg::LinalgDialect, arith::ArithDialect,
                    tensor::TensorDialect>();
  }

  void runOnOperation() override {
    func::FuncOp func = getOperation();
    RewritePatternSet patterns(&getContext());
    patterns.add<FuseGenericOpPattern>(&getContext());
    GreedyRewriteConfig config;
    config.fold = true;
    if (failed(applyPatternsGreedily(func, std::move(patterns), config)))
      signalPassFailure();
  }
};

} // namespace

void mlir::registerLinalgFusionPasses() {
  PassRegistration<LinalgFusionPass>();
}
