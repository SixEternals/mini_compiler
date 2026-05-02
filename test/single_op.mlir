// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify single arith.addf with constants folds to the expected result.

// CHECK-LABEL: func.func @single_add
// CHECK: arith.constant 3.0
// CHECK: return
func.func @single_add() -> f32 {
  %c1 = arith.constant 1.0 : f32
  %c2 = arith.constant 2.0 : f32
  %add = arith.addf %c1, %c2 : f32
  return %add : f32
}
