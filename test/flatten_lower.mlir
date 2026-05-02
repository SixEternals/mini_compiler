// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg)' | %FileCheck %s
//
// Verify mini.flatten lowers to tensor.collapse_shape.

// CHECK-LABEL: func.func @flatten_2d
// CHECK: tensor.collapse_shape
// CHECK-SAME: {{\[}}[0], [1, 2]]
// CHECK-NOT: "mini.flatten"
func.func @flatten_2d(%x: tensor<1x28x28xf32>) -> tensor<1x784xf32> {
  %0 = "mini.flatten"(%x) {start_dim = 1, end_dim = -1} : (tensor<1x28x28xf32>) -> tensor<1x784xf32>
  return %0 : tensor<1x784xf32>
}

// CHECK-LABEL: func.func @flatten_keep_batch
// CHECK: tensor.collapse_shape
// CHECK-SAME: {{\[}}[0], [1, 2, 3]]
// CHECK-NOT: "mini.flatten"
func.func @flatten_keep_batch(%x: tensor<4x7x7x3xf32>) -> tensor<4x147xf32> {
  %0 = "mini.flatten"(%x) {start_dim = 1, end_dim = -1} : (tensor<4x7x7x3xf32>) -> tensor<4x147xf32>
  return %0 : tensor<4x147xf32>
}
