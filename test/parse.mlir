// RUN: %mycompiler-opt %s | %FileCheck %s
//
// Verify mycompiler-opt can parse MLIR with standard dialects and echo it back.

// CHECK-LABEL: func.func @add_mul
// CHECK: arith.addf
// CHECK: arith.mulf
func.func @add_mul(%arg0: f32, %arg1: f32) -> f32 {
  %0 = arith.addf %arg0, %arg1 : f32
  %1 = arith.mulf %0, %arg0 : f32
  func.return %1 : f32
}
