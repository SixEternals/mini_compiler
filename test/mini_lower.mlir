// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg,canonicalize,cse)' | %FileCheck %s
//
// Verify 1:1 lowering: mini → linalg WITHOUT fusion.
// Each mini op becomes an independent linalg op; no fusion should occur.

// CHECK-LABEL: func.func @lower_linear
// CHECK: linalg.generic
// CHECK-SAME: iterator_types = ["parallel", "parallel"]
// CHECK: linalg.yield
// CHECK: linalg.generic
// CHECK-SAME: iterator_types = ["parallel", "parallel", "reduction"]
// CHECK: arith.mulf
// CHECK: arith.addf
// CHECK: linalg.yield
// CHECK-NOT: arith.maximumf
func.func @lower_linear(%input: tensor<2x4xf32>) -> tensor<2x3xf32> {
  %0 = "mini.linear"(%input) {weight = dense<1.0> : tensor<4x3xf32>, bias = dense<0.1> : tensor<3xf32>, weight_name = "w", bias_name = "b"} : (tensor<2x4xf32>) -> tensor<2x3xf32>
  return %0 : tensor<2x3xf32>
}

// CHECK-LABEL: func.func @lower_relu
// CHECK: linalg.generic
// CHECK-SAME: iterator_types = ["parallel", "parallel"]
// CHECK: arith.maximumf
// CHECK: linalg.yield
func.func @lower_relu(%x: tensor<2x3xf32>) -> tensor<2x3xf32> {
  %0 = "mini.relu"(%x) : (tensor<2x3xf32>) -> tensor<2x3xf32>
  return %0 : tensor<2x3xf32>
}

// CHECK-LABEL: func.func @lower_add
// CHECK: linalg.generic
// CHECK: arith.addf
// CHECK: linalg.yield
func.func @lower_add(%a: tensor<2x3xf32>, %b: tensor<2x3xf32>) -> tensor<2x3xf32> {
  %0 = "mini.add"(%a, %b) : (tensor<2x3xf32>, tensor<2x3xf32>) -> tensor<2x3xf32>
  return %0 : tensor<2x3xf32>
}
