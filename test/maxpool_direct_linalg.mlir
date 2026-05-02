// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify direct linalg pooling IR passes through without mini dependency.

// CHECK-LABEL: func.func @direct_maxpool
// CHECK: linalg.generic
// CHECK-SAME: iterator_types = ["parallel", "parallel", "parallel", "parallel", "reduction", "reduction"]
// CHECK-NOT: "mini.
func.func @direct_maxpool(%x: tensor<1x4x8x8xf32>) -> tensor<1x4x4x4xf32> {
  %empty = tensor.empty() : tensor<1x4x4x4xf32>
  %0 = linalg.generic {
    indexing_maps = [affine_map<(d0,d1,d2,d3,d4,d5) -> (d0, d1, d2*2 + d4, d3*2 + d5)>,
                     affine_map<(d0,d1,d2,d3,d4,d5) -> (d0, d1, d2, d3)>],
    iterator_types = ["parallel","parallel","parallel","parallel","reduction","reduction"]}
    ins(%x : tensor<1x4x8x8xf32>)
    outs(%empty : tensor<1x4x4x4xf32>) {
  ^bb0(%in: f32, %out: f32):
    %max = arith.maximumf %in, %out : f32
    linalg.yield %max : f32
  } -> tensor<1x4x4x4xf32>
  return %0 : tensor<1x4x4x4xf32>
}
