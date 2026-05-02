// RUN: %mycompiler-opt %s --pass-pipeline='builtin.module(canonicalize,cse)' | %FileCheck %s
//
// Verify direct linalg batch_norm IR passes through without mini dependency.

// CHECK-LABEL: func.func @direct_batchnorm
// CHECK: linalg.generic
// CHECK: math.sqrt
// CHECK-NOT: "mini.
func.func @direct_batchnorm(%x: tensor<2x4x8x8xf32>) -> tensor<2x4x8x8xf32> {
  %weight = arith.constant dense<1.0> : tensor<4xf32>
  %bias = arith.constant dense<0.0> : tensor<4xf32>
  %mean = arith.constant dense<0.0> : tensor<4xf32>
  %var = arith.constant dense<1.0> : tensor<4xf32>
  %eps = arith.constant 1.0e-5 : f32
  %empty = tensor.empty() : tensor<2x4x8x8xf32>
  %0 = linalg.generic {
    indexing_maps = [affine_map<(d0,d1,d2,d3) -> (d1)>,
                     affine_map<(d0,d1,d2,d3) -> (d1)>,
                     affine_map<(d0,d1,d2,d3) -> (d1)>,
                     affine_map<(d0,d1,d2,d3) -> (d1)>,
                     affine_map<(d0,d1,d2,d3) -> (d0,d1,d2,d3)>,
                     affine_map<(d0,d1,d2,d3) -> (d0,d1,d2,d3)>],
    iterator_types = ["parallel","parallel","parallel","parallel"]}
    ins(%weight, %bias, %mean, %var, %x : tensor<4xf32>, tensor<4xf32>, tensor<4xf32>, tensor<4xf32>, tensor<2x4x8x8xf32>)
    outs(%empty : tensor<2x4x8x8xf32>) {
  ^bb0(%w: f32, %b: f32, %m: f32, %v: f32, %in: f32, %out: f32):
    %sub = arith.subf %in, %m : f32
    %add = arith.addf %v, %eps : f32
    %sq = math.sqrt %add : f32
    %div = arith.divf %sub, %sq : f32
    %mul = arith.mulf %div, %w : f32
    %y = arith.addf %mul, %b : f32
    linalg.yield %y : f32
  } -> tensor<2x4x8x8xf32>
  return %0 : tensor<2x4x8x8xf32>
}
