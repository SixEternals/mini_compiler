// Integration test: 3-layer MLP (Linear+ReLU × 3) → full pipeline → JIT → verify.
// Input [1,2], all weights=1.0, biases=0 except last layer bias=1.0
// Layer1: [1,2]×[[1,1,1],[1,1,1]]=[3,3,3] → relu → [3,3,3]
// Layer2: [3,3,3]×[[1,1],[1,1],[1,1]]=[9,9] → relu → [9,9]
// Layer3: [9,9]×[[1],[1]]+1=[19]
// Expected: 19.0
//
// Run via: python tools/verify_e2e.py --test tiny_mlp
//
// Not a lit test — in tools/e2e_tests/ per P0.2.

func.func @main() -> f32 {
  %input = arith.constant dense<[[1.0, 2.0]]> : tensor<1x2xf32>
  %0 = "mini.linear"(%input) {weight = dense<1.0> : tensor<2x3xf32>, bias = dense<0.0> : tensor<3xf32>, weight_name = "w1", bias_name = "b1"} : (tensor<1x2xf32>) -> tensor<1x3xf32>
  %1 = "mini.relu"(%0) : (tensor<1x3xf32>) -> tensor<1x3xf32>
  %2 = "mini.linear"(%1) {weight = dense<1.0> : tensor<3x2xf32>, bias = dense<0.0> : tensor<2xf32>, weight_name = "w2", bias_name = "b2"} : (tensor<1x3xf32>) -> tensor<1x2xf32>
  %3 = "mini.relu"(%2) : (tensor<1x2xf32>) -> tensor<1x2xf32>
  %4 = "mini.linear"(%3) {weight = dense<1.0> : tensor<2x1xf32>, bias = dense<1.0> : tensor<1xf32>, weight_name = "w3", bias_name = "b3"} : (tensor<1x2xf32>) -> tensor<1x1xf32>
  %c0 = arith.constant 0 : index
  %result = tensor.extract %4[%c0, %c0] : tensor<1x1xf32>
  return %result : f32
}
