// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse,remove-dead-values)' | %FileCheck %s
//
// Verify dead code elimination removes unused computations.

// CHECK-LABEL: func.func @dce_simple
// CHECK: arith.constant
// CHECK-NOT: arith.mulf
// CHECK: return
func.func @dce_simple() -> f32 {
  %c1 = arith.constant 1.0 : f32
  %c2 = arith.constant 2.0 : f32
  %unused = arith.mulf %c1, %c2 : f32
  func.return %c1 : f32
}

// CHECK-LABEL: func.func @dce_unused_add
// CHECK: %[[C:.*]] = arith.constant
// CHECK-NOT: arith.addf
// CHECK: return %[[C]]
func.func @dce_unused_add(%x: f32) -> f32 {
  %c = arith.constant 5.0 : f32
  %unused_add = arith.addf %x, %c : f32
  func.return %c : f32
}
