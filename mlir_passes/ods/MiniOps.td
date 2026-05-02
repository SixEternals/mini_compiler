//===- MiniOps.td - ODS definitions for mini dialect -----------*- tablegen -*-===//
//
// This file defines a minimal mini dialect in ODS form for learning purpose.
//
//===----------------------------------------------------------------------===//

#ifndef MINI_OPS
#define MINI_OPS

include "mlir/IR/OpBase.td"

def Mini_Dialect : Dialect {
  let name = "mini";
  let cppNamespace = "::mini";
  let summary = "Mini dialect used by the toy end-to-end compiler";
  let description = [{
    A tiny dialect used to describe simple neural network operations
    (linear/relu/add/layer_norm) for experimenting with MLIR passes.
  }];
}

class Mini_Op<string mnemonic> : Op<Mini_Dialect, mnemonic>;

def Mini_LinearOp : Mini_Op<"linear"> {
  let summary = "Linear op with external weight/bias names";
  let description = [{
    Semantically: output = linear(input, weight, bias).
    weight/bias are embedded as dense attributes for lowering to standard
    dialects. weight_name/bias_name are retained for debug/runtime mapping.
  }];

  let arguments = (ins
    AnyTensor:$input,
    ElementsAttr:$weight,
    ElementsAttr:$bias,
    StrAttr:$weight_name,
    StrAttr:$bias_name
  );
  let results = (outs AnyTensor:$output);
}

def Mini_ReluOp : Mini_Op<"relu"> {
  let summary = "ReLU activation";
  let arguments = (ins AnyTensor:$input);
  let results = (outs AnyTensor:$output);
}

def Mini_AddOp : Mini_Op<"add"> {
  let summary = "Elementwise add";
  let arguments = (ins
    AnyTensor:$lhs,
    AnyTensor:$rhs
  );
  let results = (outs AnyTensor:$output);
}

def Mini_FlattenOp : Mini_Op<"flatten"> {
  let summary = "Flatten a contiguous range of dims";
  let arguments = (ins
    AnyTensor:$input,
    I64Attr:$start_dim,
    I64Attr:$end_dim
  );
  let results = (outs AnyTensor:$output);
}

def Mini_Conv2DOp : Mini_Op<"conv2d"> {
  let summary = "2D convolution (NCHW)";
  let arguments = (ins
    AnyTensor:$input,
    ElementsAttr:$weight,
    ElementsAttr:$bias,
    I64ArrayAttr:$kernel_size,
    I64ArrayAttr:$stride,
    I64ArrayAttr:$padding,
    I64Attr:$groups,
    StrAttr:$weight_name,
    StrAttr:$bias_name
  );
  let results = (outs AnyTensor:$output);
}

def Mini_BatchNormOp : Mini_Op<"batch_norm"> {
  let summary = "Batch normalization (inference mode)";
  let arguments = (ins
    AnyTensor:$input,
    ElementsAttr:$weight,
    ElementsAttr:$bias,
    ElementsAttr:$running_mean,
    ElementsAttr:$running_var,
    F64Attr:$eps,
    StrAttr:$weight_name,
    StrAttr:$bias_name
  );
  let results = (outs AnyTensor:$output);
}

def Mini_MaxPool2dOp : Mini_Op<"max_pool2d"> {
  let summary = "2D max pooling (NCHW)";
  let arguments = (ins
    AnyTensor:$input,
    I64ArrayAttr:$kernel_size,
    I64ArrayAttr:$stride,
    I64ArrayAttr:$padding
  );
  let results = (outs AnyTensor:$output);
}

// new op
def Mini_LayerNormOp : Mini_Op<"layer_norm">{
  let summary = "LayerNorm on last dim for rank-2 tensor";
  let description = [{
    y[i, j] = ((x[i, j]) - mean_i) / sqrt(var_i + epsilon)) * gamma[j] + beta[j]
    Current teaching version: rank-2 static tensors only.
    We will add unranked support in the future.
  }];
  let arguments = (ins 
    AnyTensor:$input, // [M, N]
    AnyTensor:$gamma, // [N]
    AnyTensor:$beta,  // [N]
    F32Attr:$epsilon 
  );
  let results = (outs AnyTensor:$output); // [M, N]
  let hasVerifier = 1;
}

#endif // MINI_OPS
