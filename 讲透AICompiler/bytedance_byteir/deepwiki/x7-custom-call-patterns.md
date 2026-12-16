<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Custom Call Patterns · fetched 2026-11-17 -->

# Custom Call Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFCanonicalizer.cpp](frontends/onnx-frontend/onnx-frontend/src/Conversion/OFCanonicalizer.cpp)
- [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp](frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp)
- [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td](frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td)
- [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir](frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir)
- [frontends/onnx-frontend/test/base.py](frontends/onnx-frontend/test/base.py)
- [frontends/onnx-frontend/test/ops/__init__.py](frontends/onnx-frontend/test/ops/__init__.py)
- [frontends/onnx-frontend/test/ops/test_tensor.py](frontends/onnx-frontend/test/ops/test_tensor.py)
- [frontends/onnx-frontend/third_party/patches/OnnxMlirElementwise.patch](frontends/onnx-frontend/third_party/patches/OnnxMlirElementwise.patch)
- [frontends/onnx-frontend/third_party/patches/OnnxMlirONNXToStablehloGather.patch](frontends/onnx-frontend/third_party/patches/OnnxMlirONNXToStablehloGather.patch)
- [frontends/onnx-frontend/third_party/patches/OnnxMlirOnnxOpsTensorPad.patch](frontends/onnx-frontend/third_party/patches/OnnxMlirOnnxOpsTensorPad.patch)
- [frontends/onnx-frontend/third_party/patches/OnnxMlirScatterElements.patch](frontends/onnx-frontend/third_party/patches/OnnxMlirScatterElements.patch)

</details>



## Purpose and Scope

This page documents the `OFRewriteToCustomCall` pass in the ONNX frontend, which converts ONNX operations into StableHLO `custom_call` operations with the `byteir.*` namespace prefix. These custom calls allow ByteIR to apply specialized optimizations and implementations for common neural network operations that may not have efficient standard lowerings.

For general ONNX frontend compilation, see [ONNX Frontend](#3.2). For the catalog of supported ONNX operations, see [Supported Operations](#3.2.2). For information on how custom calls are executed at runtime, see [BRT Execution Engine](#5.1).

## Conversion Flow

The `OFRewriteToCustomCall` pass transforms ONNX dialect operations into StableHLO custom call operations. The pass operates as a greedy pattern rewriter that matches ONNX operation patterns and replaces them with appropriately configured custom calls.

```mermaid
graph LR
    subgraph "Input: ONNX Operations"
        ON1["onnx.LayerNormalization"]
        ON2["onnx.Softmax"]
        ON3["onnx.QuantizeLinear"]
        ON4["Pattern: LayerNorm<br/>ReduceMean + Sub + Mul + ..."]
    end
    
    subgraph "OFRewriteToCustomCall Pass"
        PASS["OFRewriteToCustomCallPass"]
        PATTERNS["Pattern Matching<br/>- Direct Op Patterns<br/>- Composite Patterns<br/>- TableGen Rules"]
    end
    
    subgraph "Output: StableHLO Custom Calls"
        CC1["stablehlo.custom_call<br/>@byteir.layer_norm"]
        CC2["stablehlo.custom_call<br/>@byteir.softmax"]
        CC3["stablehlo.custom_call<br/>@byteir.quantize"]
        CC4["stablehlo.custom_call<br/>@byteir.layer_norm"]
    end
    
    ON1 --> PASS
    ON2 --> PASS
    ON3 --> PASS
    ON4 --> PASS
    
    PASS --> PATTERNS
    PATTERNS --> CC1
    PATTERNS --> CC2
    PATTERNS --> CC3
    PATTERNS --> CC4
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:828-861]()

## Pass Architecture

The `OFRewriteToCustomCallPass` is implemented as a function-level pass that processes ONNX operations within each `func::FuncOp`. The pass maintains a configurable set of custom call operations to enable, allowing selective conversion of operations.

```mermaid
graph TB
    subgraph "Pass Configuration"
        OPS["customCallOps<br/>vector<string>"]
        OPSET["opSet<br/>unordered_map<br/>string to patterns"]
    end
    
    subgraph "Pattern Categories"
        SIMPLE["Simple Replace Patterns<br/>- Erf<br/>- Quantize/Dequantize<br/>- ArgMax/ArgMin"]
        COMPOSITE["Composite Patterns<br/>- LayerNorm variants<br/>- GeLU variants<br/>- L2Norm variants"]
        TABLEGEN["TableGen Patterns<br/>OFRewriteToCustomCall.td<br/>Declarative rules"]
    end
    
    subgraph "Pattern Implementation"
        HELPERS["Helper Functions<br/>- createLayerNorm<br/>- createGeLU<br/>- createSoftmax<br/>- createQuantizeDequantize"]
        WRAP["WrapName template<br/>Maps ONNX op to<br/>byteir.* target"]
    end
    
    OPS --> OPSET
    OPSET --> SIMPLE
    OPSET --> COMPOSITE
    OPSET --> TABLEGEN
    
    SIMPLE --> HELPERS
    COMPOSITE --> HELPERS
    TABLEGEN --> HELPERS
    
    HELPERS --> WRAP
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:828-861](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:1-326]()

## Supported Custom Call Operations

The pass defines a fixed set of operations that can be converted to custom calls. The operation names use the `byteir.*` namespace prefix to distinguish them from standard StableHLO operations.

| ONNX Operation | Custom Call Target | Pattern Type |
|----------------|-------------------|--------------|
| `ArgMax` | `byteir.arg_max` | Simple Replace |
| `ArgMin` | `byteir.arg_min` | Simple Replace |
| `Erf` | `byteir.erf` | Simple Replace |
| `Dequantize` | `byteir.dequantize` | Simple Replace |
| `Quantize` | `byteir.quantize` | Simple Replace |
| `Softmax` | `byteir.softmax` | Pattern |
| `LogSoftmax` | `byteir.softmax` + Log | Pattern |
| `LayerNormalization` | `byteir.layer_norm` | Direct + Composite |
| Layer Norm Pattern | `byteir.layer_norm` | Composite Pattern |
| `InstanceNormalization` | `byteir.layer_norm` | Pattern |
| `GeLU` | `byteir.gelu` | Composite Pattern |
| L2 Normalization | `byteir.l2_norm` | Composite Pattern |
| `Resize` | `byteir.resize` | Pattern |
| `OneHot` | `byteir.one_hot` | Pattern |
| `TopK` | `byteir.top_k` | Pattern |

The valid operations are defined using the `VALID_CUSTOM_CALL_OP` macro at [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:34-48]() and used in test infrastructure at [frontends/onnx-frontend/test/base.py:19-31]().

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:29-76](), [frontends/onnx-frontend/test/base.py:19-31]()

## Pattern Implementation Strategies

The pass employs three main strategies for pattern matching and conversion:

### Simple Direct Replacement

For operations with straightforward mappings, the `RewriteSimpleReplace` template directly replaces ONNX operations with custom calls. This applies to operations like `Erf`, `Quantize`, and `Dequantize`.

```mermaid
graph LR
    ONNX["ONNXErfOp<br/>operands: input<br/>result: output"]
    PATTERN["RewriteSimpleReplace<br/>template"]
    CC["stablehlo.custom_call<br/>@byteir.erf<br/>operands: input<br/>result: output"]
    
    ONNX --> PATTERN
    PATTERN --> CC
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:809-826]()

### Attribute-Enhanced Replacement

Operations like `ArgMax` and `ArgMin` require attribute extraction and transformation. The `RewriteMathArg` template handles axis canonicalization and attribute mapping.

```mermaid
graph TB
    ONNX["ONNXArgMaxOp<br/>axis: -1<br/>keepdims: 0<br/>select_last_index: 0"]
    EXTRACT["Extract Attributes<br/>- Canonicalize axis<br/>- Convert keepdims to bool"]
    CC["stablehlo.custom_call<br/>@byteir.arg_max<br/>byteir_attrs:<br/>- axis: 3 i64<br/>- keep_dims: false<br/>- select_last_index: false"]
    
    ONNX --> EXTRACT
    EXTRACT --> CC
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:771-804]()

### Composite Pattern Matching

Complex operations like LayerNorm and GeLU are matched as multi-operation patterns. These patterns are defined in TableGen and call C++ helper functions to create the custom call operations.

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:125-253](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:441-558]()

## LayerNorm Pattern Examples

LayerNorm demonstrates the system's ability to match both direct ONNX operations and composite patterns. The pass supports multiple pattern variants to handle different model representations.

```mermaid
graph TB
    subgraph "Direct ONNXLayerNormalizationOp"
        LN1["onnx.LayerNormalization<br/>inputs: x, scale, B<br/>attrs: axis, epsilon"]
    end
    
    subgraph "Composite Pattern"
        SUB["onnx.Sub<br/>x - mean"]
        MUL1["onnx.Mul<br/>variance calc"]
        SQRT["onnx.Sqrt<br/>std deviation"]
        DIV["onnx.Div<br/>normalize"]
        MUL2["onnx.Mul<br/>scale"]
        ADD["onnx.Add<br/>bias"]
    end
    
    subgraph "Custom Call Creation"
        HELPER["createONNXLayerNorm*<br/>Helper Functions"]
        SQUEEZE["createSqueezedValue<br/>Handle broadcasting"]
    end
    
    subgraph "Output"
        CC["stablehlo.custom_call<br/>@byteir.layer_norm<br/>byteir_attrs:<br/>- axis: [2]<br/>- epsilon: f64"]
    end
    
    LN1 --> HELPER
    SUB --> HELPER
    
    HELPER --> SQUEEZE
    SQUEEZE --> CC
```

The implementation supports:
- **Training mode**: Returns three outputs (normalized, mean, inverse_std_dev) via [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:483-488]()
- **Inference mode**: Returns only normalized output via [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:490-495]()
- **Composite patterns**: Multiple variants including with/without epsilon, with/without final multiply/add operations

The pattern matching includes constraints to ensure correctness:
- Axis values must match across ReduceMean operations
- Input zero-mean values must be the same Value
- Single-use constraints prevent incorrect pattern matching

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:441-558](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:125-253]()

## GeLU Pattern Recognition

GeLU (Gaussian Error Linear Unit) activation is represented as a composite pattern in ONNX. The pass recognizes the mathematical formula and converts it to a single custom call.

**Mathematical Pattern:**
```
GeLU(x) = x * (1 + erf(x / sqrt(2))) * 0.5
```

**ONNX Operation Sequence:**
1. `Div(x, sqrt(2))`
2. `Erf(result)`
3. `Add(result, 1.0)`
4. `Mul(x, result)`
5. `Mul(result, 0.5)`

```mermaid
graph LR
    subgraph "Pattern Constraints"
        C1["ValueSqrtTwo<br/>isSplatFPCloseTo<br/>sqrt2, eps"]
        C2["ValueOne<br/>isSplatFP<br/>1.0"]
        C3["ValueHalf<br/>isSplatFPCloseTo<br/>0.5, eps"]
    end
    
    subgraph "ONNX Pattern"
        INPUT["input tensor"]
        DIV["onnx.Div<br/>by sqrt2"]
        ERF["onnx.Erf"]
        ADD["onnx.Add<br/>+ 1.0"]
        MUL1["onnx.Mul<br/>* input"]
        MUL2["onnx.Mul<br/>* 0.5"]
    end
    
    subgraph "Custom Call"
        CC["stablehlo.custom_call<br/>@byteir.gelu<br/>byteir_attrs:<br/>approximate: erf"]
    end
    
    INPUT --> DIV
    DIV --> ERF
    ERF --> ADD
    ADD --> MUL1
    INPUT --> MUL1
    MUL1 --> MUL2
    
    C1 --> DIV
    C2 --> ADD
    C3 --> MUL2
    
    MUL2 --> CC
```

The pattern includes floating-point tolerance checking through `isSplatFPCloseTo` at [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:571-589]() to handle precision variations across different data types (fp8, fp16, fp32).

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:563-654](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:256-308]()

## Custom Call Construction

All custom call operations are created as `stablehlo::CustomCallOp` with a standardized structure. The construction process involves:

### Custom Call Target Naming

The target name follows the pattern `"byteir.<operation>"` where the prefix is defined by `CALL_TARGET_NAME_PREFIX` at [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:30]().

### Attribute Encoding

Operation-specific attributes are encoded in a `DictionaryAttrWrapper` and attached using the `BYTEIR_ATTRS` key. Attributes include:

| Operation | Key Attributes | Purpose |
|-----------|---------------|---------|
| `layer_norm` | `axis`, `epsilon` | Normalization dimensions and numerical stability |
| `softmax` | `axis` | Reduction dimension |
| `quantize`/`dequantize` | `axis` (optional) | Per-channel quantization axis |
| `arg_max`/`arg_min` | `axis`, `keep_dims`, `select_last_index` | Reduction configuration |
| `resize` | `coordinate_transformation_mode`, `mode`, `target_mode` | Interpolation behavior |
| `gelu` | `approximate` | Approximation method ("erf") |
| `top_k` | `k`, `axis`, `sorted` | Selection parameters |
| `one_hot` | `depth`, `axis`, `on_value`, `off_value` | One-hot encoding configuration |

### Example: Softmax Creation

```mermaid
graph TB
    INPUT["Input: ONNXSoftmaxOp<br/>axis: -1<br/>input: tensor<1x10xf32>"]
    
    CANON["Canonicalize Axis<br/>if axis < 0:<br/>axis = rank + axis"]
    
    CREATE["Create CustomCallOp<br/>- loc: operation location<br/>- types: [inputType]<br/>- operands: [input]<br/>- target: getonsoftmaxNameWithPrefix"]
    
    ATTRS["Set Attributes<br/>DictionaryAttrWrapper<br/>- axis: I64IntegerAttr"]
    
    OUTPUT["Output:<br/>stablehlo.custom_call<br/>@byteir.softmax<br/>byteir_attrs = {axis = 1}"]
    
    INPUT --> CANON
    CANON --> CREATE
    CREATE --> ATTRS
    ATTRS --> OUTPUT
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:241-266]()

## Quantization Pattern Details

Quantization and dequantization operations support both per-tensor and per-channel quantization. The pass handles axis normalization and distinguishes between these modes based on the scale tensor rank.

```mermaid
graph TB
    subgraph "Input"
        QUANT["ONNXQuantizeLinearOp<br/>input: tensor<16x3x256x256xf32><br/>scale: tensor<f32> or tensor<Nxf32><br/>zero_point: tensor<i8><br/>axis: -1"]
    end
    
    subgraph "Processing"
        CHECK["Check Scale Rank<br/>0: per-tensor<br/>1: per-channel"]
        CANON["Canonicalize Axis<br/>Convert negative to positive"]
        CREATE["createQuantizeDequantize<br/>Template Function"]
    end
    
    subgraph "Output"
        PERTENSOR["Per-tensor:<br/>byteir_attrs = {}"]
        PERCHAN["Per-channel:<br/>byteir_attrs = {axis = 0}"]
    end
    
    QUANT --> CHECK
    CHECK --> CANON
    CANON --> CREATE
    CREATE --> PERTENSOR
    CREATE --> PERCHAN
```

The implementation at [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:197-236]() handles:
- Type checking for `RankedTensorType`
- Axis canonicalization for negative indices
- Conditional attribute setting based on scale rank
- Template-based code reuse for both quantize and dequantize operations

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:197-236](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:83-92]()

## L2 Normalization Patterns

L2 normalization has multiple pattern variants in ONNX models, each detected through different TableGen patterns. The pass supports three main variants:

### Pattern 1: With Epsilon Inside Sqrt
`Div(input, Expand(Add(ReduceL2(input), epsilon)))`

### Pattern 2: Without Epsilon
`Div(input, ReduceL2(input))`

### Pattern 3: With Epsilon Outside Sqrt (via Clip)
`Div(input, Expand(Clip(ReduceL2(input), min=epsilon)))`

```mermaid
graph TB
    subgraph "Pattern 1: Epsilon Inside"
        P1_IN["input"]
        P1_RL2["ReduceL2"]
        P1_ADD["Add epsilon"]
        P1_EXP["Expand"]
        P1_DIV["Div"]
        P1_IN --> P1_RL2
        P1_RL2 --> P1_ADD
        P1_ADD --> P1_EXP
        P1_IN --> P1_DIV
        P1_EXP --> P1_DIV
    end
    
    subgraph "Pattern 2: No Epsilon"
        P2_IN["input"]
        P2_RL2["ReduceL2"]
        P2_DIV["Div"]
        P2_IN --> P2_RL2
        P2_IN --> P2_DIV
        P2_RL2 --> P2_DIV
    end
    
    subgraph "Pattern 3: Epsilon Outside"
        P3_IN["input"]
        P3_RL2["ReduceL2"]
        P3_CLIP["Clip min=eps"]
        P3_EXP["Expand"]
        P3_DIV["Div"]
        P3_IN --> P3_RL2
        P3_RL2 --> P3_CLIP
        P3_CLIP --> P3_EXP
        P3_IN --> P3_DIV
        P3_EXP --> P3_DIV
    end
    
    subgraph "Custom Call"
        CC["@byteir.l2_norm<br/>byteir_attrs:<br/>- axis<br/>- epsilon<br/>- eps_outside_sqrt"]
    end
    
    P1_DIV --> CC
    P2_DIV --> CC
    P3_DIV --> CC
```

Pattern 3 sets the `eps_outside_sqrt` attribute to `true` to indicate the epsilon should be applied after the square root operation at [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:187]().

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:99-192](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:44-79]()

## Testing Infrastructure

The pass includes comprehensive test coverage through MLIR FileCheck tests and Python-based numerical validation.

### MLIR FileCheck Tests

The test file [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir]() contains pattern verification tests for all supported operations. Each test:
1. Defines input ONNX operations
2. Specifies CHECK patterns for expected custom call output
3. Validates attribute preservation and transformation

Example test structure for ArgMax:
```mlir
func.func @test_arg_max(%arg0: tensor<1x5x5x3xf32>) -> tensor<1x5x5xi64> {
  %0 = "onnx.ArgMax"(%arg0) {axis = 3 : si64, keepdims = 0 : si64} 
       : (tensor<1x5x5x3xf32>) -> tensor<1x5x5xi64>
  return %0 : tensor<1x5x5xi64>
// CHECK: stablehlo.custom_call @byteir.arg_max(%arg0) 
//        {byteir_attrs = {axis = 3 : i64, keep_dims = false, 
//         select_last_index = false}}
}
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:1-428]()

### Python Numerical Tests

The Python test infrastructure at [frontends/onnx-frontend/test/base.py]() validates numerical correctness:

```mermaid
graph LR
    subgraph "Test Execution"
        ONNX["ONNX Model"]
        FE["onnx-frontend tool<br/>-custom-call-ops=..."]
        SHLO["StableHLO IR<br/>with custom calls"]
    end
    
    subgraph "Validation"
        ORT["ONNX Runtime<br/>Reference Output"]
        INTERP["mhlo_tools.Interpreter<br/>Execute StableHLO"]
        COMPARE["numpy.testing<br/>assert_almost_equal"]
    end
    
    ONNX --> FE
    ONNX --> ORT
    FE --> SHLO
    SHLO --> INTERP
    ORT --> COMPARE
    INTERP --> COMPARE
```

The `CUSTOM_CALL_OPS` list at [frontends/onnx-frontend/test/base.py:19-31]() defines which operations are converted during testing. The conversion is invoked with the `-custom-call-ops` flag at [frontends/onnx-frontend/test/base.py:44]().

**Sources:** [frontends/onnx-frontend/test/base.py:19-136](), [frontends/onnx-frontend/test/ops/test_tensor.py:144-174]()

## Integration with Canonicalization

The custom call pass is typically run after ONNX canonicalization (`OFCanonicalizer`) to simplify patterns before pattern matching. The canonicalization pass folds constants and applies operation-specific simplifications that make pattern recognition more reliable.

Test invocation demonstrates this pipeline at [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:1]():
```
RUN: onnx-frontend-opt -rewrite-to-custom-call="ops=..." 
     -of-canonicalize -constprop-onnx -of-canonicalize
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:1](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFCanonicalizer.cpp:24-77]()

---

