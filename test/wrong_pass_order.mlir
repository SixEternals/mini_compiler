// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(func.func(linalg-fuse-generic),mini-lower-to-linalg)' 2>&1 | %FileCheck %s
//
// Verify: running linalg-fuse-generic BEFORE mini-lower-to-linalg on mini dialect
// input. Fusion has nothing to fuse (no linalg ops yet), then lowering produces
// separate generics for matmul+bias and relu. Result: 3 generics total (bias
// broadcast, matmul+bias, relu) — NOT fused.

// CHECK-LABEL: func.func @wrong_order
// Three separate linalg.generic ops
// CHECK: linalg.generic
// CHECK: linalg.generic
// CHECK: linalg.generic
// CHECK-NOT: linalg.generic
func.func @wrong_order(%input: tensor<2x4xf32>) -> tensor<2x3xf32> {
  %0 = "mini.linear"(%input) {weight = dense<1.0> : tensor<4x3xf32>, bias = dense<0.1> : tensor<3xf32>, weight_name = "w", bias_name = "b"} : (tensor<2x4xf32>) -> tensor<2x3xf32>
  %1 = "mini.relu"(%0) : (tensor<2x3xf32>) -> tensor<2x3xf32>
  return %1 : tensor<2x3xf32>
}
