// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg,func.func(linalg-fuse-generic),canonicalize,cse)' | %FileCheck %s
//
// Verify fusion via mini-lower-to-linalg + linalg-fuse-generic:

// CHECK-LABEL: func.func @fuse_linear_relu
// Two linalg.generic: one for bias broadcast, one for fused matmul+relu
// CHECK-DAG:  linalg.generic
// CHECK-DAG:  linalg.generic
// CHECK:      arith.maximumf
func.func @fuse_linear_relu(%input: tensor<64x128xf32>) -> tensor<64x64xf32> {
  %0 = "mini.linear"(%input) <{
    weight = dense<1.0> : tensor<128x64xf32>,
    bias = dense<0.0> : tensor<64xf32>,
    weight_name = "w1",
    bias_name = "b1"
  }> : (tensor<64x128xf32>) -> tensor<64x64xf32>
  %1 = "mini.relu"(%0) : (tensor<64x64xf32>) -> tensor<64x64xf32>
  func.return %1 : tensor<64x64xf32>
}

// CHECK-LABEL: func.func @fuse_add_relu
// CHECK: linalg.generic
// CHECK: arith.maximumf
// CHECK-NOT: linalg.generic
func.func @fuse_add_relu(%a: tensor<4x8xf32>, %b: tensor<4x8xf32>) -> tensor<4x8xf32> {
  %0 = "mini.add"(%a, %b) : (tensor<4x8xf32>, tensor<4x8xf32>) -> tensor<4x8xf32>
  %1 = "mini.relu"(%0) : (tensor<4x8xf32>) -> tensor<4x8xf32>
  func.return %1 : tensor<4x8xf32>
}
