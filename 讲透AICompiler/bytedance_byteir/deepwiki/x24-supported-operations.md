<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page Supported Operations · fetched 2026-11-17 -->

# Supported Operations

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



This page catalogs the ONNX operations supported by the ByteIR ONNX frontend and documents their conversion behavior. For information about the pattern-based conversion mechanism and the `OFRewriteToCustomCall` pass, see [Custom Call Patterns](#3.2.1). For an overview of the ONNX frontend compilation pipeline, see [ONNX Frontend](#3.2).

## Overview

The ONNX frontend supports two categories of operations:

1. **Custom Call Operations**: ONNX operations converted to StableHLO `custom_call` operations with target name `byteir.*`. These operations are handled by the `OFRewriteToCustomCall` pass and require specialized backend implementations.

2. **Direct Lowering Operations**: ONNX operations converted directly to StableHLO dialect operations through standard lowering patterns (e.g., elementwise operations, tensor operations).

This document focuses on the custom call operations, as they represent the specialized operation support unique to the ByteIR ONNX frontend.

## Operation Conversion Architecture

```mermaid
graph TB
    subgraph "ONNX Model"
        ONNX_OPS["ONNX Operations<br/>ONNXLayerNormalizationOp<br/>ONNXSoftmaxOp<br/>ONNXQuantizeLinearOp<br/>etc."]
    end
    
    subgraph "Pattern Matching Layer"
        TD_PATTERNS["TableGen Patterns<br/>OFRewriteToCustomCall.td<br/>RewriteLayerNorm<br/>RewriteSoftmax<br/>RewriteGeLU"]
        CPP_PATTERNS["C++ Pattern Matchers<br/>OFRewriteToCustomCall.cpp<br/>createLayerNorm()<br/>createSoftmax()<br/>createGeLU()"]
    end
    
    subgraph "Custom Call Generation"
        CUSTOM_CALL_OP["stablehlo.custom_call<br/>@byteir.layer_norm<br/>@byteir.softmax<br/>@byteir.quantize<br/>etc."]
        ATTRS["Attributes<br/>byteir_attrs Dictionary<br/>axis, epsilon, etc."]
    end
    
    subgraph "Pass Infrastructure"
        PASS["OFRewriteToCustomCallPass<br/>Line 828-890"]
        VALID_OPS["VALID_CUSTOM_CALL_OP Macro<br/>Lines 34-48<br/>Defines supported ops"]
    end
    
    ONNX_OPS --> TD_PATTERNS
    ONNX_OPS --> CPP_PATTERNS
    TD_PATTERNS --> CUSTOM_CALL_OP
    CPP_PATTERNS --> CUSTOM_CALL_OP
    CUSTOM_CALL_OP --> ATTRS
    PASS --> TD_PATTERNS
    PASS --> CPP_PATTERNS
    VALID_OPS --> PASS
```

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:828-890](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:1-327]()

## Supported Custom Call Operations

The following operations are converted to StableHLO custom calls with the `byteir.*` target namespace. The complete list is defined in the `VALID_CUSTOM_CALL_OP` macro at [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:34-48]().

| ONNX Operation | Custom Call Target | Pattern Type | Implementation |
|----------------|-------------------|--------------|----------------|
| `ArgMax` | `byteir.arg_max` | C++ Template | `RewriteMathArg<ONNXArgMaxOp>` |
| `ArgMin` | `byteir.arg_min` | C++ Template | `RewriteMathArg<ONNXArgMinOp>` |
| `Erf` | `byteir.erf` | C++ Template | `RewriteSimpleReplace<ONNXErfOp>` |
| `Dequantize` | `byteir.dequantize` | C++ Function | `createQuantizeDequantize()` |
| `GeLU` | `byteir.gelu` | TableGen + C++ | `RewriteGeLU` + `createGeLU()` |
| `InstanceNormalization` | `byteir.layer_norm` | TableGen | `RewriteInstanceNorm` |
| `L2Norm` | `byteir.l2_norm` | TableGen | `RewriteL2NormPat1/2/3` |
| `LayerNormalization` | `byteir.layer_norm` | TableGen + C++ | `RewriteLayerNorm` + variants |
| `LogSoftmax` | `byteir.softmax` + Log | TableGen | `RewriteLogSoftmax` |
| `OneHot` | `byteir.one_hot` | TableGen + C++ | `createOneHot()` |
| `Quantize` | `byteir.quantize` | C++ Function | `createQuantizeDequantize()` |
| `Resize` | `byteir.resize` | TableGen + C++ | `createResize()` |
| `Softmax` | `byteir.softmax` | TableGen + C++ | `createSoftmax()` |
| `TopK` | `byteir.top_k` | C++ Function | `createTopK()` |

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:34-48](), [frontends/onnx-frontend/test/base.py:19-31]()

## Operation Categories and Details

### Normalization Operations

#### LayerNorm

The ONNX frontend recognizes multiple patterns for Layer Normalization:

```mermaid
graph LR
    subgraph "Pattern 1: Full LayerNorm"
        LN1["ReduceMean"] --> LN2["Sub"]
        LN2 --> LN3["Mul (square)"]
        LN3 --> LN4["ReduceMean"]
        LN4 --> LN5["Add epsilon"]
        LN5 --> LN6["Sqrt"]
        LN2 --> LN7["Div"]
        LN6 --> LN7
        LN7 --> LN8["Mul scale"]
        LN8 --> LN9["Add bias"]
    end
    
    subgraph "Pattern 2: ONNX Native"
        LN10["ONNXLayerNormalizationOp"]
    end
    
    subgraph "Custom Call Output"
        LN11["stablehlo.custom_call<br/>@byteir.layer_norm"]
    end
    
    LN9 --> LN11
    LN10 --> LN11
```

**Supported Patterns**:
- Standard pattern with epsilon: [OFRewriteToCustomCall.td:141-171]()
- Pattern without epsilon: [OFRewriteToCustomCall.td:173-199]()
- Pattern without final multiply/add: [OFRewriteToCustomCall.td:201-227]()
- Pattern without final multiply and add (multi-use): [OFRewriteToCustomCall.td:229-253]()
- Native ONNX LayerNormalization (training): [OFRewriteToCustomCall.cpp:482-495]()
- Native ONNX LayerNormalization (inference): [OFRewriteToCustomCall.cpp:490-495]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `axis` | `i64[]` | Normalized dimensions (starting from this axis to end) |
| `epsilon` | `f64` | Small value added for numerical stability |

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:25-203]()

#### InstanceNorm

Instance normalization is converted to layer normalization with appropriate reshapes:

**Pattern**: The InstanceNormalization operation (N, C, D1, D2, ..., Dn format) is rewritten to apply layer normalization across spatial dimensions followed by affine transformation.

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:271-327]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `axis` | `i64[]` | Spatial dimensions (dims 2 to rank-1) |
| `epsilon` | `f64` | Numerical stability value |

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:369-381]()

#### L2Norm

L2 normalization recognizes three distinct patterns:

```mermaid
graph TB
    subgraph "Pattern 1: With Epsilon Add"
        L2_1A["ReduceL2"] --> L2_1B["Add epsilon"]
        L2_1B --> L2_1C["Expand"]
        L2_1C --> L2_1D["Div input"]
    end
    
    subgraph "Pattern 2: Without Epsilon"
        L2_2A["ReduceL2"] --> L2_2B["Div input"]
    end
    
    subgraph "Pattern 3: With Clip"
        L2_3A["ReduceL2"] --> L2_3B["Clip min=epsilon"]
        L2_3B --> L2_3C["Expand"]
        L2_3C --> L2_3D["Div input"]
    end
    
    L2_1D --> OUTPUT["byteir.l2_norm"]
    L2_2B --> OUTPUT
    L2_3D --> OUTPUT
```

**Patterns**:
- Pattern 1 (epsilon inside sqrt): [OFRewriteToCustomCall.td:46-58](), [OFRewriteToCustomCall.cpp:99-129]()
- Pattern 2 (no epsilon): [OFRewriteToCustomCall.td:60-66](), [OFRewriteToCustomCall.cpp:131-158]()
- Pattern 3 (epsilon outside sqrt via Clip): [OFRewriteToCustomCall.td:68-79](), [OFRewriteToCustomCall.cpp:160-192]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `axis` | `i64[]` | Reduction axis (normalized to positive) |
| `epsilon` | `f64` | Small value for numerical stability |
| `eps_outside_sqrt` | `bool` | Whether epsilon is applied outside sqrt (Pattern 3 only) |

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:278-322]()

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:99-192](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:46-79]()

### Activation Operations

#### GeLU

Gaussian Error Linear Unit activation recognizes the mathematical pattern:

```
GeLU(x) = x * 0.5 * (1 + erf(x / sqrt(2)))
```

**Patterns**:
- Full pattern: [OFRewriteToCustomCall.td:271-290]()
- Pattern without final multiply by 0.5: [OFRewriteToCustomCall.td:292-308]()

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:628-654]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `approximate` | `string` | Approximation method (always "erf") |

**Floating Point Tolerance**: The pattern matcher uses tolerance checks for constant values (sqrt(2), 1.0, 0.5) with precision-aware epsilon values:
- FP8: epsilon ≥ 1e-2
- FP16: epsilon ≥ 1e-3
- FP32+: epsilon = 1e-5 (default)

Implementation: [OFRewriteToCustomCall.cpp:571-589]()

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:218-274]()

#### Softmax / LogSoftmax

**Softmax**: Direct conversion from `ONNXSoftmaxOp` to custom call.

**LogSoftmax**: Converted to Softmax custom call followed by Log operation.

**Implementation**: 
- Softmax: [OFRewriteToCustomCall.td:97-99](), [OFRewriteToCustomCall.cpp:241-266]()
- LogSoftmax: [OFRewriteToCustomCall.td:104-106]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `axis` | `i64` | Axis for softmax computation (normalized to positive) |

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:352-367]()

#### Erf

Error function is directly replaced with a custom call.

**Implementation**: Template-based simple replacement at [OFRewriteToCustomCall.cpp:809-826]() using `WrapName<ONNXErfOp>`.

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:207-214]()

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:241-266](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:628-654]()

### Quantization Operations

#### Quantize / Dequantize

Both per-tensor and per-channel quantization are supported.

**Pattern Recognition**:
```mermaid
graph LR
    QD1["Input (float)"] --> QD2["QuantizeLinear"]
    QD2 --> QD3["scale (float)<br/>zero_point (int)<br/>axis (optional)"]
    QD3 --> QD4["Output (quantized int)"]
    
    DQ1["Input (quantized int)"] --> DQ2["DequantizeLinear"]
    DQ2 --> DQ3["scale (float)<br/>zero_point (int)<br/>axis (optional)"]
    DQ3 --> DQ4["Output (float)"]
```

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:197-236]()

**Attributes**:
| Attribute | Type | Description | Condition |
|-----------|------|-------------|-----------|
| `axis` | `i64` | Channel axis for per-channel quantization | Only if scale rank > 0 |

**Scale Rank Behavior**:
- Rank 0: Per-tensor quantization (no axis attribute)
- Rank 1: Per-channel quantization (includes axis attribute)

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:326-350]()

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:197-236](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:84-92]()

### Reduction and Indexing Operations

#### ArgMax / ArgMin

These operations find indices of maximum/minimum values along an axis.

**Implementation**: Template-based pattern at [OFRewriteToCustomCall.cpp:772-804]() using `RewriteMathArg<Op>` template.

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `axis` | `i64` | Axis to reduce over |
| `keep_dims` | `bool` | Whether to keep reduced dimension |
| `select_last_index` | `bool` | Select last occurrence if multiple maxima/minima |

**Constraint**: Axis must be non-negative (axis >= 0 check at line 779-782).

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:3-21]()

#### TopK

Finds the K largest elements along an axis.

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:728-764]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `axis` | `i64[]` | Axis to perform TopK operation |
| `k` | `i64` | Number of top elements to return |
| `sorted` | `bool` | Whether to sort results |

**Constraints**:
- `k` must be constant (checked at line 735-736)
- `largest` must be 1 (descending order, checked at line 745)

**Returns**: Two outputs - values and indices.

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:322-324]()

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:728-804]()

### Tensor Operations

#### Resize

Supports both nearest-neighbor and bilinear interpolation with multiple coordinate transformation modes.

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:332-373]()

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `coordinate_transformation_mode` | `string` | How to map coordinates (asymmetric, align_corners, pytorch_half_pixel, etc.) |
| `mode` | `string` | Interpolation mode (nearest, linear) |
| `target_mode` | `string` | Either "scale" or "size" |

**Input Modes**:
- **Scale mode**: Resize by scale factors (one of scale/size must be NoneType)
- **Size mode**: Resize to explicit output sizes

**Constraints**:
- For nearest mode: only "floor" nearest_mode is supported (checked at line 368-369)

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:383-405]()

#### OneHot

Converts indices to one-hot encoded tensors.

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:660-723]()

**Processing Steps**:
1. Normalize negative indices by adding depth
2. Use `stablehlo.SelectOp` to choose normalized vs. original indices
3. Generate custom call with normalized indices

**Attributes**:
| Attribute | Type | Description |
|-----------|------|-------------|
| `depth` | `i64` | Size of the one-hot dimension |
| `axis` | `i64` | Position to insert one-hot dimension |
| `on_value` | `Attribute` | Value for "on" positions |
| `off_value` | `Attribute` | Value for "off" positions |

**Constraints**:
- `depth` must be constant (checked at line 670-671)
- `values` must be constant with exactly 2 elements (checked at line 701-705)

**Test Cases**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:407-427]()

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:332-723]()

## Direct Lowering Operations

The following ONNX operations are supported through direct lowering to StableHLO operations (not via custom calls). These are handled by the upstream `onnx-mlir` conversion passes with ByteIR-specific patches.

### Elementwise Operations

| ONNX Operation | StableHLO Operation | Patch File |
|----------------|---------------------|------------|
| `Not` | `stablehlo.NotOp` | [OnnxMlirElementwise.patch:9-12]() |
| `Round` | `stablehlo.RoundNearestEvenOp` | [OnnxMlirElementwise.patch:21-42]() |
| Standard elementwise ops | Various stablehlo ops | Upstream onnx-mlir |

### Tensor Operations

| ONNX Operation | StableHLO Operation | Patch File |
|----------------|---------------------|------------|
| `Gather` | `stablehlo.GatherOp` | [OnnxMlirONNXToStablehloGather.patch]() |
| `ScatterElements` | `stablehlo.ScatterOp` | [OnnxMlirScatterElements.patch]() |
| `Pad` | `stablehlo.PadOp` | [OnnxMlirOnnxOpsTensorPad.patch]() |
| `Concat`, `Split`, etc. | Various stablehlo ops | Upstream onnx-mlir |

**ScatterElements Reduction Modes**:
The `ScatterElements` patch adds support for reduction modes: none, add, mul, max, min. Implementation at [OnnxMlirScatterElements.patch:211-228]().

**Sources**: [frontends/onnx-frontend/third_party/patches/OnnxMlirElementwise.patch](), [frontends/onnx-frontend/third_party/patches/OnnxMlirScatterElements.patch]()

## Testing Infrastructure

### Test Configuration

The ONNX frontend test suite validates operation correctness by comparing outputs against reference implementations.

**Custom Call Operations List**: [frontends/onnx-frontend/test/base.py:19-31]()

```python
CUSTOM_CALL_OPS = [
    "arg_max", "arg_min", "layer_norm", "dequantize", 
    "erf", "gelu", "l2_norm", "quantize", "resize", 
    "softmax", "top_k"
]
```

### Test Methodology

```mermaid
graph TB
    subgraph "Test Input"
        TI1["ONNX Model<br/>.onnx file"]
        TI2["Input Data<br/>numpy arrays"]
    end
    
    subgraph "Reference Execution"
        REF1["ONNX Runtime"]
        REF2["Golden Output"]
    end
    
    subgraph "ByteIR Execution"
        BE1["onnx-frontend tool<br/>-custom-call-ops flag"]
        BE2["StableHLO IR<br/>.stablehlo.mlir"]
        BE3["mhlo_tools.Interpreter"]
        BE4["ByteIR Output"]
    end
    
    subgraph "Validation"
        VAL["np.testing.assert_almost_equal"]
    end
    
    TI1 --> REF1
    TI2 --> REF1
    REF1 --> REF2
    
    TI1 --> BE1
    BE1 --> BE2
    TI2 --> BE3
    BE2 --> BE3
    BE3 --> BE4
    
    REF2 --> VAL
    BE4 --> VAL
```

**Test Base Class**: `TestBase` at [frontends/onnx-frontend/test/base.py:32-135]()

**Key Methods**:
- `convert_onnx_to_stablehlo_ir()`: Converts ONNX to StableHLO using onnx-frontend tool
- `onnx_stablehlo_test_helper()`: Compares ONNX Runtime output with mhlo_tools interpreter output

**Example Test**: [frontends/onnx-frontend/test/ops/test_tensor.py:144-154]()

### FileCheck Tests

Pattern matching tests use MLIR FileCheck syntax to verify transformation correctness.

**Test File**: [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:1-428]()

**Test Structure**:
```
// RUN: onnx-frontend-opt -rewrite-to-custom-call="ops=..." %s | FileCheck %s

func.func @test_operation(...) -> ... {
  // ONNX operations
  %0 = "onnx.SomeOp"(...)
  return %0
// CHECK-LABEL: @test_operation
// CHECK: stablehlo.custom_call @byteir.some_op
}
```

**Sources**: [frontends/onnx-frontend/test/base.py:32-135](), [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:1-10]()

## Operation Implementation Details

### Pattern Matching Strategy

The `OFRewriteToCustomCallPass` uses two pattern registration approaches:

```mermaid
graph TB
    subgraph "Pattern Registration"
        PR1["Pass Configuration<br/>customCallOps vector"]
        PR2["Pattern Population"]
    end
    
    subgraph "TableGen Patterns"
        TG1["OFRewriteToCustomCall.td<br/>Declarative patterns"]
        TG2["Generated .inc file<br/>populateWithGenerated"]
    end
    
    subgraph "C++ Patterns"
        CPP1["Template Patterns<br/>RewriteMathArg<br/>RewriteSimpleReplace"]
        CPP2["Custom Patterns<br/>Named pattern classes"]
    end
    
    subgraph "Pattern Matching"
        PM1["MLIRContext<br/>Pattern Set"]
        PM2["Greedy Rewrite Driver"]
    end
    
    PR1 --> PR2
    PR2 --> TG1
    PR2 --> CPP1
    PR2 --> CPP2
    
    TG1 --> TG2
    TG2 --> PM1
    CPP1 --> PM1
    CPP2 --> PM1
    
    PM1 --> PM2
```

**Pattern Population**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:837-890]()

**Key Components**:
1. **TableGen-based patterns** (line 766): Generated from `.td` file
2. **Template patterns**: `RewriteMathArg`, `RewriteSimpleReplace`
3. **Selective registration**: Operations registered only if in `customCallOps` list (lines 841-867)

### Attribute Handling

All custom call operations store attributes in a `byteir_attrs` dictionary attribute.

**Helper Function**: `getCleanAttr()` normalizes and packages attributes.

**DictionaryAttrWrapper**: Used to build attribute dictionaries. Example usage:
```cpp
DictionaryAttrWrapper attrs(rewriter.getContext());
attrs.setAttr("epsilon", rewriter.getF64FloatAttr(epsilon));
attrs.setAttr("axis", rewriter.getI64ArrayAttr({axis}));
customCallOp->setAttr(BYTEIR_ATTRS, getCleanAttr(attrs));
```

**BYTEIR_ATTRS Constant**: Defined as `"byteir_attrs"` string literal.

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:123-126](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:837-890]()

### Axis Normalization

Most operations normalize negative axis values to positive indices:

```cpp
if (axis < 0) {
    axis = inputType.getRank() + axis;
}
```

This pattern appears in:
- LayerNorm: [OFRewriteToCustomCall.cpp:449-450]()
- Softmax: [OFRewriteToCustomCall.cpp:248-251]()
- L2Norm: [OFRewriteToCustomCall.cpp:108-110]()
- Quantize/Dequantize: [OFRewriteToCustomCall.cpp:215-217]()
- TopK: [OFRewriteToCustomCall.cpp:741-743]()

### Value Squeezing

For operations that require specific input shapes, the `createSqueezedValue()` helper function removes singleton dimensions:

**Implementation**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:399-415]()

**Usage**: Applied to scale and bias inputs in LayerNorm patterns to ensure they have the correct rank (1D) for the normalization axis.

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:399-415](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:451-452]()

## Extension Guide

To add support for a new ONNX operation as a custom call:

1. **Update VALID_CUSTOM_CALL_OP macro**: Add the operation name at [OFRewriteToCustomCall.cpp:34-48]()

2. **Choose pattern approach**:
   - **Simple replacement**: Use `WrapName` template and `RewriteSimpleReplace` (like Erf)
   - **TableGen pattern**: Add pattern in [OFRewriteToCustomCall.td]() for declarative matching
   - **C++ pattern**: Implement custom matcher function for complex patterns

3. **Implement creation function**:
   ```cpp
   Value createMyOp(PatternRewriter &rewriter, Location loc, 
                    Value input, /* other params */) {
     std::string call_target_name = getMyOpNameWithPrefix();
     stablehlo::CustomCallOp customCallOp = 
         rewriter.create<stablehlo::CustomCallOp>(
             loc, outputType, inputs, call_target_name, ...);
     DictionaryAttrWrapper attrs(rewriter.getContext());
     attrs.setAttr("my_attr", rewriter.getI64IntegerAttr(value));
     customCallOp->setAttr(BYTEIR_ATTRS, getCleanAttr(attrs));
     return customCallOp.getResults()[0];
   }
   ```

4. **Register pattern**: Add to `populateWithGenerated()` call at [OFRewriteToCustomCall.cpp:843-867]()

5. **Add test cases**: Create FileCheck tests in [of_rewrite_to_custom_call.mlir]()

6. **Update test configuration**: Add to CUSTOM_CALL_OPS list in [test/base.py:19-31]()

**Sources**: [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:34-48](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:843-867]()

---

