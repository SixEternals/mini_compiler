// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg)' | %FileCheck %s
//
// Verify mini.conv2d lowers to linalg.conv_2d_nchw_fchw + bias add.

// CHECK-LABEL: func.func @conv2d_simple
// CHECK: linalg.conv_2d_nchw_fchw
// CHECK: linalg.generic
// CHECK: arith.addf
// CHECK: linalg.yield
// CHECK-NOT: "mini.conv2d"
func.func @conv2d_simple(%x: tensor<1x3x32x32xf32>) -> tensor<1x8x32x32xf32> {
  %0 = "mini.conv2d"(%x) {
    weight = dense<1.0> : tensor<8x3x3x3xf32>,
    bias = dense<0.0> : tensor<8xf32>,
    kernel_size = [3, 3], stride = [1, 1], padding = [1, 1], groups = 1,
    weight_name = "conv_w", bias_name = "conv_b"
  } : (tensor<1x3x32x32xf32>) -> tensor<1x8x32x32xf32>
  return %0 : tensor<1x8x32x32xf32>
}

// CHECK-LABEL: func.func @conv2d_stride2
// CHECK: linalg.conv_2d_nchw_fchw
// CHECK-NOT: "mini.conv2d"
func.func @conv2d_stride2(%x: tensor<1x8x16x16xf32>) -> tensor<1x8x8x8xf32> {
  %0 = "mini.conv2d"(%x) {
    weight = dense<1.0> : tensor<8x8x3x3xf32>,
    bias = dense<0.0> : tensor<8xf32>,
    kernel_size = [3, 3], stride = [2, 2], padding = [1, 1], groups = 1,
    weight_name = "conv_w", bias_name = "conv_b"
  } : (tensor<1x8x16x16xf32>) -> tensor<1x8x8x8xf32>
  return %0 : tensor<1x8x8x8xf32>
}
