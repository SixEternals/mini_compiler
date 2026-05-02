// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg,func.func(linalg-fuse-generic),canonicalize,cse)' | %FileCheck %s
//
// Test element-wise fusion: producer linalg.generic (add) → consumer linalg.generic (relu).

// After fusion, only one linalg.generic does add+relu.

// CHECK-LABEL: func.func @fuse_add_relu
// CHECK:       linalg.generic
// CHECK-SAME:  iterator_types = ["parallel", "parallel"]
// CHECK:       arith.addf
// CHECK:       arith.maximumf
// CHECK:       linalg.yield
// CHECK-NOT:   linalg.generic
func.func @fuse_add_relu(%a: tensor<2x3xf32>, %b: tensor<2x3xf32>) -> tensor<2x3xf32> {
  %0 = "mini.add"(%a, %b) : (tensor<2x3xf32>, tensor<2x3xf32>) -> tensor<2x3xf32>
  %1 = "mini.relu"(%0) : (tensor<2x3xf32>) -> tensor<2x3xf32>
  return %1 : tensor<2x3xf32>
}
