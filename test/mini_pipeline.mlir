// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg,func.func(linalg-fuse-generic),canonicalize,cse)' | %FileCheck %s
//
// Lowering + linalg fusion pipeline: mini → linalg (1:1) → fuse → canonicalize → cse.

// CHECK-LABEL: func.func @mlp_layer
// After lowering + fusion: no mini ops, fused linalg.generic
// CHECK-NOT: "mini.
// CHECK: linalg.generic
// CHECK: arith.maximumf
func.func @mlp_layer(%input: tensor<64x128xf32>) -> tensor<64x64xf32> {
  %0 = "mini.linear"(%input) <{
    weight = dense<1.0> : tensor<128x64xf32>,
    bias = dense<0.0> : tensor<64xf32>,
    weight_name = "w1",
    bias_name = "b1"
  }> : (tensor<64x128xf32>) -> tensor<64x64xf32>
  %1 = "mini.relu"(%0) : (tensor<64x64xf32>) -> tensor<64x64xf32>
  func.return %1 : tensor<64x64xf32>
}

// CHECK-LABEL: func.func @add_relu_pipeline
// After lowering + fusion: no mini ops, fused generic with add+relu
// CHECK-NOT: "mini.
// CHECK: linalg.generic
// CHECK: arith.maximumf
func.func @add_relu_pipeline(%a: tensor<4x8xf32>, %b: tensor<4x8xf32>) -> tensor<4x8xf32> {
  %0 = "mini.add"(%a, %b) : (tensor<4x8xf32>, tensor<4x8xf32>) -> tensor<4x8xf32>
  %1 = "mini.relu"(%0) : (tensor<4x8xf32>) -> tensor<4x8xf32>
  func.return %1 : tensor<4x8xf32>
}
