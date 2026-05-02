// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(mini-lower-to-linalg)' | %FileCheck %s
//
// Verify mini.max_pool2d lowers to linalg.generic with reduction iterators.

// CHECK-LABEL: func.func @maxpool_2x2
// CHECK: linalg.generic
// CHECK-SAME: iterator_types = ["parallel", "parallel", "parallel", "parallel", "reduction", "reduction"]
// CHECK: arith.maximumf
// CHECK: linalg.yield
// CHECK-NOT: "mini.max_pool2d"
func.func @maxpool_2x2(%x: tensor<1x4x8x8xf32>) -> tensor<1x4x4x4xf32> {
  %0 = "mini.max_pool2d"(%x) {
    kernel_size = [2, 2], stride = [2, 2], padding = [0, 0]
  } : (tensor<1x4x8x8xf32>) -> tensor<1x4x4x4xf32>
  return %0 : tensor<1x4x4x4xf32>
}
