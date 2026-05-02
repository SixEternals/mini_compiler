// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize)' | %FileCheck %s
//
// Verify constant folding: arith.addf(c1, c2) → fold at compile time.

// CHECK-LABEL: func.func @fold_add
// CHECK-NEXT: %[[C:.*]] = arith.constant 3.000000e+00
// CHECK-NEXT: return %[[C]]
func.func @fold_add() -> f32 {
  %c1 = arith.constant 1.0 : f32
  %c2 = arith.constant 2.0 : f32
  %add = arith.addf %c1, %c2 : f32
  func.return %add : f32
}

// CHECK-LABEL: func.func @fold_mul
// CHECK-NEXT: %[[C:.*]] = arith.constant 6.000000e+00
// CHECK-NEXT: return %[[C]]
func.func @fold_mul() -> f32 {
  %c2 = arith.constant 2.0 : f32
  %c3 = arith.constant 3.0 : f32
  %mul = arith.mulf %c2, %c3 : f32
  func.return %mul : f32
}

// CHECK-LABEL: func.func @fold_chain
// CHECK-NEXT: %[[C:.*]] = arith.constant 1.000000e+01
// CHECK-NEXT: return %[[C]]
func.func @fold_chain() -> f32 {
  %c1 = arith.constant 1.0 : f32
  %c2 = arith.constant 2.0 : f32
  %c3 = arith.constant 3.0 : f32
  %c4 = arith.constant 4.0 : f32
  %add1 = arith.addf %c1, %c2 : f32
  %add2 = arith.addf %add1, %c3 : f32
  %add3 = arith.addf %add2, %c4 : f32
  func.return %add3 : f32
}
