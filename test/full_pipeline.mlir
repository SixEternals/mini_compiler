// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg,func.func(linalg-fuse-generic),canonicalize,cse)' | %FileCheck %s
//
// Full compiler pipeline: mini → linalg (1:1) → linalg fusion → canonicalize → cse.
// Output is standard linalg/arith/tensor IR, ready for external lowering.

// CHECK-LABEL: func.func @mlp
// All mini ops removed
// CHECK-NOT: "mini.
// CHECK: linalg.generic
// CHECK: arith.mulf
// CHECK: arith.addf
// CHECK: arith.maximumf
// CHECK: return
func.func @mlp(%input: tensor<2x4xf32>) -> tensor<2x3xf32> {
  %0 = "mini.linear"(%input) <{
    weight = dense<1.0> : tensor<4x3xf32>,
    bias = dense<0.0> : tensor<3xf32>,
    weight_name = "w1",
    bias_name = "b1"
  }> : (tensor<2x4xf32>) -> tensor<2x3xf32>
  %1 = "mini.add"(%0, %0) : (tensor<2x3xf32>, tensor<2x3xf32>) -> tensor<2x3xf32>
  %2 = "mini.relu"(%1) : (tensor<2x3xf32>) -> tensor<2x3xf32>
  func.return %2 : tensor<2x3xf32>
}

// CHECK-LABEL: func.func @matmul_relu
// Verifies linear+relu → linalg.matmul + linalg.relu (via generic)
// CHECK: linalg.generic
// CHECK: arith.mulf
// CHECK: arith.addf
// CHECK: arith.maximumf
func.func @matmul_relu(%input: tensor<1x2xf32>) -> tensor<1x1xf32> {
  %0 = "mini.linear"(%input) <{
    weight = dense<[[1.0], [2.0]]> : tensor<2x1xf32>,
    bias = dense<0.0> : tensor<1xf32>,
    weight_name = "w1",
    bias_name = "b1"
  }> : (tensor<1x2xf32>) -> tensor<1x1xf32>
  %1 = "mini.relu"(%0) : (tensor<1x1xf32>) -> tensor<1x1xf32>
  func.return %1 : tensor<1x1xf32>
}
