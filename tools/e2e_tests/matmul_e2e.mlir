// Integration test: 2x2 matmul full pipeline IR verification.
// [[1,2],[3,4]] × [[5,6],[7,8]] → D[0,0] = 19.0, D[0,1] = 22.0
//
// Run via: python tools/verify_e2e.py --test matmul_2x2
// Or directly:
//   mlir-opt %s --one-shot-bufferize=bufferize-function-boundaries=1 --convert-linalg-to-loops \
//     --convert-scf-to-cf --arith-expand --convert-to-llvm --reconcile-unrealized-casts \
//     | mlir-translate --mlir-to-llvmir | lli
//
// Not a lit test — moved from test/ to tools/e2e_tests/ per P0.2.

func.func @main() -> f32 {
  %A = arith.constant dense<[[1.0, 2.0], [3.0, 4.0]]> : tensor<2x2xf32>
  %B = arith.constant dense<[[5.0, 6.0], [7.0, 8.0]]> : tensor<2x2xf32>
  %C = tensor.empty() : tensor<2x2xf32>
  %D = linalg.matmul ins(%A, %B : tensor<2x2xf32>, tensor<2x2xf32>)
                     outs(%C : tensor<2x2xf32>) -> tensor<2x2xf32>
  %c0 = arith.constant 0 : index
  %c1 = arith.constant 1 : index
  %result = tensor.extract %D[%c0, %c1] : tensor<2x2xf32>
  return %result : f32
}
