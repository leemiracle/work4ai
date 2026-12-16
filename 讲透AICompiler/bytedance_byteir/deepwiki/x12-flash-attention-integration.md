<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Flash Attention Integration · fetched 2026-11-17 -->

# Flash Attention Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Transforms/GraphClusteringByDevice.h](compiler/include/byteir/Transforms/GraphClusteringByDevice.h)
- [compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp](compiler/lib/Dialect/mhlo/Transforms/UnfuseBatchNorm.cpp)
- [compiler/lib/Transforms/GraphClusteringByDevice.cpp](compiler/lib/Transforms/GraphClusteringByDevice.cpp)
- [compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir](compiler/test/Transforms/testGraphClusteringByDeviceOpNum.mlir)
- [compiler/test/lib/Analysis/CMakeLists.txt](compiler/test/lib/Analysis/CMakeLists.txt)
- [compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp](compiler/test/lib/Analysis/TestGraphClusteringByDeviceOpNum.cpp)
- [frontends/torch-frontend/torch-frontend/include/torch-frontend/Dialect/Torch/Transforms/DecomposeOnTorch.h](frontends/torch-frontend/torch-frontend/include/torch-frontend/Dialect/Torch/Transforms/DecomposeOnTorch.h)
- [frontends/torch-frontend/torch-frontend/include/torch-frontend/Utils/CustomCallUtil.h](frontends/torch-frontend/torch-frontend/include/torch-frontend/Utils/CustomCallUtil.h)
- [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp](frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp)
- [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToStablehloExt.cpp](frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToStablehloExt.cpp)
- [frontends/torch-frontend/torch-frontend/lib/Dialect/Torch/Transforms/DecomposeOnTorch.cpp](frontends/torch-frontend/torch-frontend/lib/Dialect/Torch/Transforms/DecomposeOnTorch.cpp)
- [frontends/torch-frontend/torch-frontend/lib/Pipelines/Pipelines.cpp](frontends/torch-frontend/torch-frontend/lib/Pipelines/Pipelines.cpp)
- [frontends/torch-frontend/torch-frontend/python/test/pytest.ini](frontends/torch-frontend/torch-frontend/python/test/pytest.ini)
- [frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_byteir_customcall_ops.py](frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_byteir_customcall_ops.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_ops.py](frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_ops.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py)
- [frontends/torch-frontend/torch-frontend/python/version.txt](frontends/torch-frontend/torch-frontend/python/version.txt)
- [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir](frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir)
- [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToStablehloExt.mlir](frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToStablehloExt.mlir)
- [tests/build_and_test_e2e.sh](tests/build_and_test_e2e.sh)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference.mlir)
- [tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir](tests/numerical_test/mlir_tests/cpu_ops/batch_norm_inference_f16.mlir)
- [tests/numerical_test/torch_dynamo_e2e_testing/backend.py](tests/numerical_test/torch_dynamo_e2e_testing/backend.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/execute.py](tests/numerical_test/torch_dynamo_e2e_testing/execute.py)
- [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py](tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py)

</details>



## Purpose and Scope

This document describes how the ByteIR PyTorch frontend integrates Flash Attention optimization for attention operations. Flash Attention is a memory-efficient implementation of scaled dot product attention that is particularly beneficial for large language models. The integration involves pattern recognition at the FX graph level, custom operator definitions, and conversion to StableHLO custom calls.

For general PyTorch frontend compilation pipeline information, see [Compilation Pipeline](#3.1.1). For other custom operation support, see [FX Graph Processing](#3.1.2).

## Architecture Overview

The Flash Attention integration follows a multi-stage pipeline:

```mermaid
graph TB
    PyTorchModel["PyTorch Model<br/>torch.nn.functional.scaled_dot_product_attention"]
    FXGraph["FX Graph<br/>aten.scaled_dot_product_attention"]
    PatternReplace["Pattern Replacement<br/>replace_flash_attn()"]
    CustomOp["Custom Operators<br/>byteir.flash_attn_fwd<br/>byteir.flash_attn_bwd<br/>byteir.flash_attn_kvcache"]
    TorchIR["Torch Dialect IR<br/>torch.operator"]
    StableHLO["StableHLO CustomCall<br/>stablehlo.custom_call<br/>@byteir.flash_attn_*"]
    ByteIRRT["ByteIR Runtime<br/>Flash Attention Kernels"]
    
    PyTorchModel --> FXGraph
    FXGraph --> PatternReplace
    PatternReplace --> CustomOp
    CustomOp --> TorchIR
    TorchIR --> StableHLO
    StableHLO --> ByteIRRT
    
    style CustomOp fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StableHLO fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:1-250](), [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:837-1235]()

## Custom Flash Attention Operators

ByteIR defines three custom Flash Attention operators in the PyTorch operator library:

| Operator | Signature | Purpose |
|----------|-----------|---------|
| `byteir.flash_attn_fwd` | `(q, k, v, dropout_p, softmax_scale, causal, return_softmax) -> (out, q_padded, k_padded, v_padded, out_padded, softmax_lse, p, rng)` | Forward pass with training outputs |
| `byteir.flash_attn_bwd` | `(dout, q, k, v, out, softmax_lse, dropout_p, softmax_scale, causal, rng) -> (dq, dk, dv, softmax_d, dq_accum)` | Backward pass for gradient computation |
| `byteir.flash_attn_kvcache` | `(q, k, v, kcache, vcache, seqlen_k, softmax_scale, causal) -> (out, softmax_lse)` | Inference with KV caching |

### Forward Operator Definition

The forward operator is defined using the PyTorch operator registration API:

```mermaid
graph LR
    Input["Input Tensors<br/>q: [B,L,H,D]<br/>k: [B,L,H,D]<br/>v: [B,L,H,D]"]
    Params["Parameters<br/>dropout_p: float<br/>softmax_scale: float<br/>causal: bool"]
    Operator["byteir.flash_attn_fwd"]
    Output["Output Tensors<br/>out: [B,L,H,D]<br/>softmax_lse: [B,H,L]<br/>rng: [2]"]
    
    Input --> Operator
    Params --> Operator
    Operator --> Output
```

The operator is registered with shape inference that creates meta tensors matching the expected output shapes without requiring actual computation during tracing. This is critical for FX graph export.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:29-54]()

### Autograd Integration

The `CustomFlashAttnFunc` class implements `torch.autograd.Function` to enable automatic differentiation:

```mermaid
graph TB
    Forward["forward()<br/>Calls byteir.flash_attn_fwd<br/>Saves q_pad, k_pad, v_pad, out_pad, softmax_lse, rng"]
    Backward["backward()<br/>Receives dout<br/>Calls byteir.flash_attn_bwd<br/>Returns dq, dk, dv"]
    Context["Saved Context<br/>Tensors and parameters<br/>for backward pass"]
    
    Forward -->|save_for_backward| Context
    Context -->|ctx.saved_tensors| Backward
    
    style Context fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The forward pass saves intermediate tensors (`q_padded`, `k_padded`, `v_padded`, `out_padded`, `softmax_lse`, `rng_state`) that are required for the backward pass gradient computation.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:100-148]()

## FX Graph Pattern Replacement

The Flash Attention integration intercepts attention operations at the FX graph level before compilation:

### Pattern Matching and Replacement

The `replace_flash_attn` function transforms FX graph nodes:

```mermaid
graph LR
    Original["torch.ops.aten.scaled_dot_product_attention"]
    Replacement1["flash_attn_func"]
    Original2["torch._C._nn.scaled_dot_product_attention"]
    Replacement2["flash_attn_functional_func"]
    
    Original -->|node.target = | Replacement1
    Original2 -->|node.target = | Replacement2
```

The replacement occurs only when:
- `attn_mask` is `None` 
- `is_causal` is `True`

For other cases, the original PyTorch attention implementation is used as fallback.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:234-249]()

### Wrapper Functions

Two wrapper functions provide the interface between standard PyTorch attention and Flash Attention:

| Function | Use Case | Tensor Layout |
|----------|----------|---------------|
| `flash_attn_func` | `torch.ops.aten.scaled_dot_product_attention` | Transposes from `[B,H,L,D]` to `[B,L,H,D]` |
| `flash_attn_functional_func` | `torch._C._nn.scaled_dot_product_attention` | Transposes and computes scale factor |

Both functions handle tensor layout conversion because Flash Attention V2 uses `[batch, seqlen, nheads, headdim]` layout while PyTorch uses `[batch, nheads, seqlen, headdim]`.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/flash_attn_op.py:151-232]()

## Torch to StableHLO Conversion

The custom Flash Attention operators are converted to StableHLO custom calls during the `ConvertTorchToCustomCall` pass:

### Forward Operator Conversion

```mermaid
graph TB
    TorchOp["torch.operator<br/>'byteir.flash_attn_fwd'"]
    ValidateInputs["Validate Operands<br/>Extract q, k, v<br/>Parse dropout_p, softmax_scale<br/>causal, return_softmax"]
    BufferArgs["Construct bufferArgs<br/>[q, k, v]"]
    Attributes["Build byteir_attrs<br/>dropout_p: f64<br/>softmax_scale: f64<br/>causal: bool<br/>return_softmax: bool"]
    CustomCall["stablehlo.custom_call<br/>@byteir.flash_attn_fwd<br/>inputs: q, k, v<br/>outputs: 8 tensors"]
    
    TorchOp --> ValidateInputs
    ValidateInputs --> BufferArgs
    ValidateInputs --> Attributes
    BufferArgs --> CustomCall
    Attributes --> CustomCall
```

The conversion pattern `ConvertFlashAttnFwdOp`:
1. Extracts operands `q`, `k`, `v` from the torch operator
2. Parses scalar parameters (`dropout_p`, `softmax_scale`, `causal`, `return_softmax`)
3. Constructs attribute dictionary for the custom call
4. Creates StableHLO custom call with appropriate result types

**Sources:** [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:856-949]()

### Backward Operator Conversion

The backward conversion follows a similar pattern but with more inputs:

| Input | Description |
|-------|-------------|
| `dout` | Gradient of output |
| `q`, `k`, `v` | Original query, key, value tensors |
| `out` | Forward pass output |
| `softmax_lse` | Logsumexp from forward pass |
| `rng_state` | Random number generator state |

The converter validates all inputs and creates a custom call with 5 outputs: `dq`, `dk`, `dv`, `softmax_d`, `dq_accum`.

**Sources:** [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:1044-1161]()

### KV Cache Operator Conversion

For inference scenarios with KV caching:

```mermaid
graph LR
    Inputs["Inputs<br/>q, k, v<br/>kcache, vcache<br/>seqlen_k"]
    Operator["ConvertFlashAttnKVCacheOp"]
    CustomCall["stablehlo.custom_call<br/>@byteir.flash_attn_kvcache"]
    Outputs["Outputs<br/>out<br/>softmax_lse"]
    
    Inputs --> Operator
    Operator --> CustomCall
    CustomCall --> Outputs
```

This variant updates the key-value cache in-place and is optimized for autoregressive generation.

**Sources:** [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:1163-1235]()

## Integration in Compilation Pipeline

Flash Attention operators are integrated into the compilation pipeline through the `backend_legal_ops` mechanism:

```mermaid
graph TB
    BYTEIR_CUSTOM_OPS["BYTEIR_CUSTOM_OPS<br/>byteir.flash_attn_fwd<br/>byteir.flash_attn_bwd<br/>byteir.flash_attn_kvcache"]
    GENERIC_CUSTOM_OPS["GENERIC_CUSTOM_OPS<br/>byteir.softmax<br/>byteir.layer_norm<br/>..."]
    BackendLegalOps["backend_legal_ops"]
    CompileDynamo["torch_frontend.compile_dynamo_model()"]
    TorchToStablehlo["torch-to-stablehlo-pipeline"]
    ConvertPass["ConvertTorchToCustomCall"]
    
    BYTEIR_CUSTOM_OPS --> BackendLegalOps
    GENERIC_CUSTOM_OPS --> BackendLegalOps
    BackendLegalOps --> CompileDynamo
    CompileDynamo --> TorchToStablehlo
    TorchToStablehlo --> ConvertPass
```

The operators are declared in `BYTEIR_CUSTOM_OPS` and passed through the compilation pipeline, ensuring they are not decomposed but converted to custom calls.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:49-53](), [frontends/torch-frontend/torch-frontend/lib/Pipelines/Pipelines.cpp:75-88]()

## Operator Registration and Validation

The `ConvertTorchToCustomCall` pass validates which custom operations are enabled:

| Pass Option | Default Value | Purpose |
|-------------|---------------|---------|
| `valid-custom-call-ops` | Empty list | Whitelist of custom call ops to convert |

When Flash Attention ops are included in `valid-custom-call-ops`, the conversion patterns are activated. The pass uses `StringSet` to efficiently check if an operator should be converted.

**Sources:** [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir:215-239]()

## Testing Infrastructure

### Unit Tests

Unit tests verify correct conversion from Torch operators to StableHLO custom calls:

```mermaid
graph LR
    TestCase["test_case<br/>torch.operator<br/>byteir.flash_attn_fwd"]
    ConvertPass["convert-torch-to-custom-call"]
    FileCheck["FileCheck Verification<br/>stablehlo.custom_call<br/>@byteir.flash_attn_fwd"]
    
    TestCase --> ConvertPass
    ConvertPass --> FileCheck
```

Tests validate:
- Correct custom call target name
- Attribute preservation (dropout_p, softmax_scale, causal, return_softmax)
- Proper output tensor shapes
- Elimination of original torch.operator

**Sources:** [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir:215-239]()

### End-to-End Tests

E2E tests use `torch.compile` with the ByteIR backend:

```mermaid
graph TB
    Model["FlashAttnModel<br/>torch.ops.aten.scaled_dot_product_attention"]
    Compile["torch.compile<br/>backend=byteir_compile_fx"]
    Execution["Execute Forward + Backward"]
    Validation["Gradient Validation<br/>torch.testing.assert_close"]
    
    Model --> Compile
    Compile --> Execution
    Execution --> Validation
```

Tests verify:
- Forward pass numerical correctness
- Backward pass gradient correctness for q, k, v
- Proper handling of parameters (is_causal, dropout_p, scale)

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:16-83]()

### KV Cache Testing

Specialized tests for the KV cache variant compare against reference Flash Attention implementation:

| Test Aspect | Validation |
|-------------|------------|
| Output correctness | Compare with `flash_attn_with_kvcache` |
| Cache updates | Verify `kcache` and `vcache` are correctly updated |
| Sequence length handling | Test with different `cache_seqlens` values |

**Sources:** [tests/numerical_test/torch_dynamo_e2e_testing/test_suite/test_flash_attn.py:86-168]()

## Custom Call Attribute Specification

The StableHLO custom call encodes Flash Attention parameters as attributes:

```mermaid
graph TB
    CustomCall["stablehlo.custom_call<br/>@byteir.flash_attn_fwd"]
    StandardAttrs["Standard Attributes<br/>has_side_effect = false<br/>backend_config = ''<br/>api_version = 0"]
    ByteirAttrs["byteir_attrs Dictionary<br/>dropout_p: f64<br/>softmax_scale: f64<br/>causal: bool<br/>return_softmax: bool"]
    
    CustomCall --> StandardAttrs
    CustomCall --> ByteirAttrs
    
    style ByteirAttrs fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The `byteir_attrs` dictionary provides all necessary parameters for the runtime implementation to execute the Flash Attention kernel correctly.

**Sources:** [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:911-932]()

## Execution Flow Summary

The complete execution flow from PyTorch to ByteIR Runtime:

```mermaid
graph TB
    Input["PyTorch Model<br/>torch.nn.functional.scaled_dot_product_attention<br/>is_causal=True"]
    Export["torch.export / torch.compile<br/>FX Graph Generation"]
    FXReplace["FX Graph Preprocessing<br/>replace_flash_attn()"]
    CustomOps["Custom Ops in Graph<br/>byteir.flash_attn_fwd/bwd"]
    TorchMLIR["Import to Torch Dialect<br/>torch.operator nodes"]
    Convert["ConvertTorchToCustomCall Pass<br/>Pattern Matching"]
    StableHLO["StableHLO IR<br/>stablehlo.custom_call<br/>@byteir.flash_attn_*"]
    ByteIRCompile["byteir.compile()<br/>Optimization + Codegen"]
    Runtime["BRT Execution<br/>Flash Attention Kernels"]
    
    Input --> Export
    Export --> FXReplace
    FXReplace --> CustomOps
    CustomOps --> TorchMLIR
    TorchMLIR --> Convert
    Convert --> StableHLO
    StableHLO --> ByteIRCompile
    ByteIRCompile --> Runtime
    
    style CustomOps fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StableHLO fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:277-398](), [tests/numerical_test/torch_dynamo_e2e_testing/backend.py:84-132]()

---

