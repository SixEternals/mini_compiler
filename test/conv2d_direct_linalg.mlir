// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify direct linalg conv2d IR passes through without mini dependency.

// CHECK-LABEL: func.func @direct_conv2d
// CHECK: linalg.conv_2d_nchw_fchw
// CHECK-NOT: "mini.
func.func @direct_conv2d(%x: tensor<1x3x32x32xf32>, %w: tensor<8x3x3x3xf32>) -> tensor<1x8x32x32xf32> {
  %bias = arith.constant dense<0.0> : tensor<8xf32>
  %empty = tensor.empty() : tensor<1x8x32x32xf32>
  %conv = linalg.conv_2d_nchw_fchw {dilations = dense<1> : tensor<2xi64>, strides = dense<1> : tensor<2xi64>}
    ins(%x, %w : tensor<1x3x32x32xf32>, tensor<8x3x3x3xf32>)
    outs(%empty : tensor<1x8x32x32xf32>) -> tensor<1x8x32x32xf32>
  return %conv : tensor<1x8x32x32xf32>
}
