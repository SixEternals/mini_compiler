//===- MiniPatterns.td - DRR patterns for mini dialect -------*- tablegen -*-===//
//
// Declarative rewrite rules (DRR) examples for the mini dialect.
//
//===----------------------------------------------------------------------===//

#ifndef MINI_PATTERNS
#define MINI_PATTERNS

include "mlir/IR/PatternBase.td"
include "MiniOps.td"

// relu(relu(x)) -> relu(x)
// Use replaceWithValue to reuse the inner relu result directly.
def RemoveRedundantRelu : Pattern<
  (Mini_ReluOp (Mini_ReluOp:$inner $x)),
  [(replaceWithValue $inner)]
>;

#endif // MINI_PATTERNS
