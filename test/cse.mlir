// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(cse)' | %FileCheck %s
//
// Verify CSE eliminates duplicate subexpressions.

// CSE replaces the duplicate %add2 with %add1. The result becomes
// addf(%add1, %add1) — one addf for the CSE'd expr, one for the result.
// CHECK-LABEL: func.func @cse_add
// CHECK: %[[A:.*]] = arith.addf %arg0, %arg1
// CHECK-NEXT: %[[R:.*]] = arith.addf %[[A]], %[[A]]
// CHECK-NEXT: return %[[R]]
func.func @cse_add(%x: f32, %y: f32) -> f32 {
  %add1 = arith.addf %x, %y : f32
  %add2 = arith.addf %x, %y : f32
  %result = arith.addf %add1, %add2 : f32
  func.return %result : f32
}

// After CSE, %mul2 is replaced by %mul1. Only one mulf remains.
// CHECK-LABEL: func.func @cse_mul
// CHECK: arith.mulf
// CHECK-NOT: arith.mulf
// CHECK: return
func.func @cse_mul(%x: f32, %y: f32) -> f32 {
  %mul1 = arith.mulf %x, %y : f32
  %mul2 = arith.mulf %x, %y : f32
  func.return %mul2 : f32
}
