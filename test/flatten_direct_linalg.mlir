// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify that standard linalg/tensor IR (no mini ops) passes through the
// mid-level optimizer without error — the mid-level should work with
// direct linalg input, not only via mini dialect lowering.

// CHECK-LABEL: func.func @direct_collapse_shape
// CHECK: tensor.collapse_shape
// CHECK-NOT: "mini.
func.func @direct_collapse_shape(%x: tensor<1x28x28xf32>) -> tensor<1x784xf32> {
  %0 = tensor.collapse_shape %x [[0], [1, 2]] : tensor<1x28x28xf32> into tensor<1x784xf32>
  return %0 : tensor<1x784xf32>
}
