module {
  func.func @dynamic_linear_relu(%arg0: tensor<?x4xf32>) -> tensor<?x3xf32> {
    %0 = "mini.linear"(%arg0) {weight = dense<[
      [1.0, 0.0, 0.0, 0.0],
      [0.0, 1.0, 0.0, 0.0],
      [0.0, 0.0, 1.0, 0.0]
    ]> : tensor<3x4xf32>, bias = dense<[0.1, 0.2, 0.3]> : tensor<3xf32>, weight_name = "w", bias_name = "b"} : (tensor<?x4xf32>) -> tensor<?x3xf32>
    %1 = "mini.relu"(%0) : (tensor<?x3xf32>) -> tensor<?x3xf32>
    return %1 : tensor<?x3xf32>
  }
}
