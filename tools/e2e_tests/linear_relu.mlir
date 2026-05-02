// Integration test: mini.linear + mini.relu → full pipeline → JIT → verify.
// Input [1,2], weight [[1],[1]], bias [0.5] → linear=3.5, relu(3.5)=3.5
//
// Run via: python tools/verify_e2e.py --test linear_relu
//
// Not a lit test — in tools/e2e_tests/ per P0.2.

func.func @main() -> f32 {
  %input = arith.constant dense<[[1.0, 2.0]]> : tensor<1x2xf32>
  %0 = "mini.linear"(%input) {weight = dense<[[1.0], [1.0]]> : tensor<2x1xf32>, bias = dense<0.5> : tensor<1xf32>, weight_name = "w", bias_name = "b"} : (tensor<1x2xf32>) -> tensor<1x1xf32>
  %1 = "mini.relu"(%0) : (tensor<1x1xf32>) -> tensor<1x1xf32>
  %c0 = arith.constant 0 : index
  %result = tensor.extract %1[%c0, %c0] : tensor<1x1xf32>
  return %result : f32
}
