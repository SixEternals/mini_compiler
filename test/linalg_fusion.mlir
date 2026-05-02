// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg,func.func(linalg-fuse-generic),canonicalize,cse)' | %FileCheck %s
//
// Test linalg-fuse-generic: fuse producer generic (matmul+bias) into consumer generic (relu).

// After fusion, we should have only ONE linalg.generic that does matmul+bias+relu.
// The bias broadcast remains as a separate generic.

// CHECK-LABEL: func.func @fuse_linear_relu
// CHECK:       linalg.generic
// CHECK:       iterator_types = ["parallel", "parallel"]
// CHECK:       linalg.yield
// CHECK:       linalg.generic
// CHECK:       iterator_types = ["parallel", "parallel", "reduction"]
// CHECK:       arith.mulf
// CHECK:       arith.addf
// CHECK:       arith.maximumf
// CHECK:       linalg.yield
// CHECK-NOT:   linalg.generic
func.func @fuse_linear_relu(%input: tensor<2x4xf32>) -> tensor<2x3xf32> {
  %0 = "mini.linear"(%input) {weight = dense<1.0> : tensor<4x3xf32>, bias = dense<0.1> : tensor<3xf32>, weight_name = "w", bias_name = "b"} : (tensor<2x4xf32>) -> tensor<2x3xf32>
  %1 = "mini.relu"(%0) : (tensor<2x3xf32>) -> tensor<2x3xf32>
  return %1 : tensor<2x3xf32>
}
