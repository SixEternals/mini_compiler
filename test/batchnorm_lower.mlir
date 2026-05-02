// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg)' | %FileCheck %s
//
// Verify mini.batch_norm lowers to linalg.generic with math.sqrt.

// CHECK-LABEL: func.func @batchnorm_inference
// CHECK: linalg.generic
// CHECK: math.sqrt
// CHECK: arith.subf
// CHECK: arith.divf
// CHECK: arith.mulf
// CHECK: arith.addf
// CHECK: linalg.yield
// CHECK-NOT: "mini.batch_norm"
func.func @batchnorm_inference(%x: tensor<2x4x8x8xf32>) -> tensor<2x4x8x8xf32> {
  %0 = "mini.batch_norm"(%x) {
    weight = dense<1.0> : tensor<4xf32>,
    bias = dense<0.0> : tensor<4xf32>,
    running_mean = dense<0.0> : tensor<4xf32>,
    running_var = dense<1.0> : tensor<4xf32>,
    eps = 1.0e-5 : f64,
    weight_name = "bn_w", bias_name = "bn_b"
  } : (tensor<2x4x8x8xf32>) -> tensor<2x4x8x8xf32>
  return %0 : tensor<2x4x8x8xf32>
}
