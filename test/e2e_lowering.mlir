// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify: parse → canonicalize/cse → constant folded.

// CHECK-LABEL: func.func @main
// CHECK: arith.constant 6.000000e+00
// CHECK: return

func.func @main() -> f32 {
  %c1 = arith.constant 1.0 : f32
  %c2 = arith.constant 2.0 : f32
  %add = arith.addf %c1, %c2 : f32
  %c3 = arith.constant 3.0 : f32
  %add2 = arith.addf %add, %c3 : f32
  func.return %add2 : f32
}
