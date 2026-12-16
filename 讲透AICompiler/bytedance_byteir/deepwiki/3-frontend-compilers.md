<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · page 3 Frontend Compilers · fetched 2026-11-17 -->

# Frontend Compilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h](compiler/include/byteir/Dialect/mhlo/DynamicShapeOpRegister/Register.h)
- [compiler/lib/Dialect/mhlo/DynamicShapeOpRegister/StridedSlice.cpp](compiler/lib/Dialect/mhlo/DynamicShapeOpRegister/StridedSlice.cpp)
- [compiler/test/Transforms/boundedShapeInference.mlir](compiler/test/Transforms/boundedShapeInference.mlir)
- [compiler/test/Transforms/shapeReification.mlir](compiler/test/Transforms/shapeReification.mlir)
- [compiler/test/Transforms/staticShapeInference.mlir](compiler/test/Transforms/staticShapeInference.mlir)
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
- [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir](frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir)
- [frontends/tf-frontend/tf_mlir_ext/tests/set_repeat_out_batch_size.mlir](frontends/tf-frontend/tf_mlir_ext/tests/set_repeat_out_batch_size.mlir)
- [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc](frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc)
- [frontends/tf-frontend/tf_mlir_ext/transforms/set_repeat_out_batch_size.cc](frontends/tf-frontend/tf_mlir_ext/transforms/set_repeat_out_batch_size.cc)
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
- [frontends/torch-frontend/torch-frontend/python/version.txt](frontends/torch-frontend/torch-frontend/python/version.txt)
- [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir](frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir)
- [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToStablehloExt.mlir](frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToStablehloExt.mlir)

</details>



## Purpose and Scope

Frontend Compilers are the entry points to the ByteIR compilation system. They convert machine learning models from popular frameworks (PyTorch, ONNX, TensorFlow) into standardized MLIR dialects, primarily StableHLO and MHLO. Each frontend handles framework-specific operations, data types, and semantics, transforming them into a unified intermediate representation suitable for further optimization by the ByteIR compiler core.

For information about the subsequent compilation stages after frontend conversion, see [Compiler Architecture](#4). For runtime execution of compiled models, see [Runtime Execution](#5).

---

## Frontend Architecture Overview

ByteIR provides three distinct frontend compilers, each specialized for a specific ML framework. All frontends share a common design pattern: they accept framework-specific model representations and output StableHLO/MHLO MLIR modules with custom call operations for specialized kernels.

### Frontend Compilation Flow

```mermaid
graph TB
    subgraph "PyTorch Input"
        PT1["torch.nn.Module<br/>TorchScript"]
        PT2["torch.export.ExportedProgram<br/>Dynamo"]
    end
    
    subgraph "ONNX Input"
        ONNX1["ONNX Model<br/>(.onnx file)"]
    end
    
    subgraph "TensorFlow Input"
        TF1["TF SavedModel<br/>GraphDef"]
    end
    
    subgraph "PyTorch Frontend"
        PTComp["torch_frontend.compile()<br/>or compile_dynamo_model()"]
        PTConv["ConvertTorchToCustomCall<br/>ConvertTorchToStablehloExt"]
    end
    
    subgraph "ONNX Frontend"
        ONNXComp["onnx-frontend CLI"]
        ONNXConv["OFRewriteToCustomCall<br/>OFCanonicalizer"]
    end
    
    subgraph "TensorFlow Frontend"
        TFComp["tf-ext-opt"]
        TFConv["mhlo_legalize_tf_ext"]
    end
    
    subgraph "Common Output"
        MHLO["StableHLO/MHLO Module<br/>with byteir.* custom_call ops"]
    end
    
    PT1 --> PTComp
    PT2 --> PTComp
    PTComp --> PTConv
    PTConv --> MHLO
    
    ONNX1 --> ONNXComp
    ONNXComp --> ONNXConv
    ONNXConv --> MHLO
    
    TF1 --> TFComp
    TFComp --> TFConv
    TFConv --> MHLO
    
    MHLO --> Compiler["ByteIR Compiler Core"]
```

**Sources:** Diagram 2 from high-level architecture, [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:1-399]()

### Key Design Principles

| Principle | Description |
|-----------|-------------|
| **Unified Output** | All frontends emit StableHLO/MHLO dialect as the common intermediate representation |
| **Custom Calls** | Framework-specific operations map to `stablehlo.custom_call` ops with `byteir.*` target names |
| **Shape Handling** | Each frontend implements shape inference and dynamic shape reification for its source framework |
| **Extensibility** | Custom operations can be registered through the custom call mechanism |

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:18-82](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:29-72]()

---

## PyTorch Frontend

The PyTorch frontend converts PyTorch models to StableHLO through a multi-stage pipeline. It supports both TorchScript (legacy) and TorchDynamo (modern) export paths.

### Compilation Entry Points

```mermaid
graph LR
    subgraph "TorchScript Path"
        TS1["torch.nn.Module"]
        TS2["torchscript.compile"]
        TS3["Torch Dialect IR"]
    end
    
    subgraph "Dynamo Path"
        DY1["torch.export.ExportedProgram<br/>torch.fx.GraphModule"]
        DY2["FxImporter.import_frozen_program<br/>or import_stateless_graph"]
        DY3["Torch Dialect IR"]
    end
    
    subgraph "Common Pipeline"
        P1["DecomposeOnTorch"]
        P2["ConvertTorchToCustomCall"]
        P3["ConvertTorchToStablehloExt"]
        P4["TorchToStablehlo"]
        P5["StableHLO Module"]
    end
    
    TS1 --> TS2
    TS2 --> TS3
    TS3 --> P1
    
    DY1 --> DY2
    DY2 --> DY3
    DY3 --> P1
    
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:148-274](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:277-398]()

### Custom Call Operations

The PyTorch frontend converts specific Torch operations to ByteIR custom calls for specialized kernel implementations. This conversion happens in the `ConvertTorchToCustomCall` pass.

#### Supported Custom Call Mappings

| Custom Call Target | Torch Operations | Description |
|-------------------|------------------|-------------|
| `byteir.softmax` | `aten._softmax`, `aten.softmax.int` | Softmax activation |
| `byteir.log_softmax` | `aten._log_softmax`, `aten.log_softmax.int` | Log-softmax activation |
| `byteir.layer_norm` | `aten.native_layer_norm`, `aten.layer_norm`, `aten.group_norm` | Layer/group normalization |
| `byteir.l2_norm` | `aten.linalg_vector_norm` | L2 vector normalization |
| `byteir.gelu` | `aten.gelu` | GELU activation |
| `byteir.arg_max` | `aten.max.dim` | Argmax reduction |
| `byteir.arg_min` | `aten.min.dim` | Argmin reduction |
| `byteir.one_hot` | `aten.one_hot` | One-hot encoding |
| `byteir.top_k` | `aten.topk`, `aten.sort` | Top-K selection |
| `byteir.non_zero` | `aten.nonzero` | Non-zero element indices |
| `byteir.resize` | `aten.upsample_nearest2d.vec` | Image resize operations |

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:18-82](), [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:84-178]()

### Layer Normalization Example

The `ConvertAtenLayerNormOp` pattern demonstrates the custom call conversion process:

```mermaid
graph TB
    Input["Input Tensor<br/>(torch.vtensor)"]
    Weight["Weight Tensor"]
    Bias["Bias Tensor"]
    
    Extract["Extract normalized_shape<br/>from op.getNormalizedShape()"]
    Build["Build axis list and shapes<br/>from input dimensions"]
    Promote["Promote input/weight/bias<br/>to output element type"]
    
    Create["stablehlo.custom_call<br/>@byteir.layer_norm"]
    
    Attrs["byteir_attrs:<br/>{epsilon, axis, eps_outside_sqrt}"]
    
    Input --> Extract
    Weight --> Promote
    Bias --> Promote
    Extract --> Build
    Build --> Create
    Promote --> Create
    Attrs --> Create
    
    Create --> Output["StableHLO Custom Call Result"]
```

**Sources:** [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:84-178]()

The implementation handles:
- **Type promotion**: Inputs are promoted to match the output element type [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:99-132]()
- **Axis inference**: Computes normalization axes from `normalized_shape` parameter [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:104-117]()
- **Default weight/bias**: Creates constant splat tensors when weight/bias are None [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:123-130]()
- **Epsilon attribute**: Extracts epsilon value and passes it to custom call [frontends/torch-frontend/torch-frontend/lib/Conversion/ConvertTorchToCustomCall.cpp:142-155]()

### FX Graph Processing

For TorchDynamo exports, the frontend includes FX graph preprocessing utilities that optimize patterns before lowering to MLIR:

**Key FX Processing Components:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `fx_utils.py` | Python FX transformations | Pattern matching and graph rewriting |
| Flash Attention patterns | `FuseOpOnTorch` pass | Identifies and replaces attention patterns |
| CCL operation handling | `ConvertTorchToCcl` pass | Converts `c10d_functional` collective ops |

**Sources:** Diagram 2 from high-level architecture, [frontends/torch-frontend/torch-frontend/lib/Pipelines/Pipelines.cpp:75-88]()

### Pipeline Configuration

The `torch_frontend.compile()` function accepts configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `torch.nn.Module` | PyTorch model to compile |
| `example_inputs` | `Tensor` or `Sequence[Tensor]` | Sample inputs for tracing |
| `output_type` | `str` | One of: `"raw"`, `"torch"`, `"stablehlo"`, or versioned like `"stablehlo+0.16.2"` |
| `entry_func_name` | `str` | Name of the entry function (default: `"forward"`) |
| `backend_legal_ops` | `Optional[Sequence[str]]` | List of operations to lower to custom calls |
| `verbose` | `bool` | Enable verbose IR printing |
| `debug` | `DebugType` | Debug level for pass manager |

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:148-169]()

---

## ONNX Frontend

The ONNX frontend processes ONNX models through pattern-based rewriting to convert ONNX operations into StableHLO with ByteIR custom calls.

### Compilation Pipeline

```mermaid
graph TB
    Input["ONNX Model File<br/>(.onnx)"]
    
    Load["onnx-mlir ImportONNXModel"]
    
    ONNXDialect["ONNX Dialect IR"]
    
    Canon["OFCanonicalizer<br/>onnx.Constant folding<br/>Dead code elimination"]
    
    Rewrite["OFRewriteToCustomCall<br/>Pattern-based conversion<br/>to stablehlo.custom_call"]
    
    ToStablehlo["ONNXToStablehlo<br/>Remaining ops to StableHLO"]
    
    Output["StableHLO Module<br/>with byteir.* custom calls"]
    
    Input --> Load
    Load --> ONNXDialect
    ONNXDialect --> Canon
    Canon --> Rewrite
    Rewrite --> ToStablehlo
    ToStablehlo --> Output
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:18-26]()

### Custom Call Pattern Registry

The ONNX frontend defines declarative patterns in TableGen that match ONNX operation sequences and rewrite them to custom calls:

```mermaid
graph LR
    subgraph "Pattern Matching"
        P1["ONNXOp Sequence<br/>(e.g., ReduceMean + Sub + Mul)"]
        P2["Pattern Matcher<br/>(TableGen-generated)"]
        P3["Constraint Checking<br/>(keepdims, axes, etc.)"]
    end
    
    subgraph "Rewriting"
        R1["Native Code Call<br/>(C++ helper function)"]
        R2["Build stablehlo.custom_call"]
        R3["Set byteir_attrs<br/>dictionary"]
    end
    
    P1 --> P2
    P2 --> P3
    P3 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> CustomCall["stablehlo.custom_call<br/>@byteir.operation"]
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:1-119]()

### Supported Custom Call Patterns

The following table lists ONNX operations converted to ByteIR custom calls:

| Custom Call Target | ONNX Operations | Implementation |
|-------------------|-----------------|----------------|
| `byteir.layer_norm` | `ReduceMean`, `Sub`, `Mul`, `Div`, `Sqrt`, `Add` (pattern) | [OFRewriteToCustomCall.cpp:442-543]() |
| `byteir.l2_norm` | `ReduceL2`, `Div`, `Add`, `Expand` (pattern) | [OFRewriteToCustomCall.cpp:99-192]() |
| `byteir.softmax` | `ONNXSoftmaxOp` | [OFRewriteToCustomCall.cpp:241-266]() |
| `byteir.log_softmax` | `ONNXLogSoftmaxOp` | [OFRewriteToCustomCall.td:104-106]() |
| `byteir.gelu` | `ONNXGeLUOp` | Pattern-based |
| `byteir.arg_max` | `ONNXArgMaxOp` | Direct conversion |
| `byteir.arg_min` | `ONNXArgMinOp` | Direct conversion |
| `byteir.quantize` | `ONNXQuantizeLinearOp` | [OFRewriteToCustomCall.cpp:197-236]() |
| `byteir.dequantize` | `ONNXDequantizeLinearOp` | [OFRewriteToCustomCall.cpp:197-236]() |
| `byteir.resize` | `ONNXResizeOp` | [OFRewriteToCustomCall.cpp:332-373]() |
| `byteir.top_k` | `ONNXTopKOp` | Direct conversion |
| `byteir.one_hot` | `ONNXOneHotOp` | Direct conversion |
| `byteir.instance_norm` | `ONNXInstanceNormalizationOp` | [OFRewriteToCustomCall.cpp:271-327]() |

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:34-48]()

### Layer Normalization Pattern

The ONNX frontend recognizes complex operation patterns like layer normalization through declarative rewrite rules:

**Pattern Structure (from TableGen):**

```
ONNXDiv(
  input,
  ONNXExpand(
    ONNXAdd(
      ONNXReduceL2(input, axes, keepdims=1),
      ONNXConstant(epsilon)
    ),
    ONNXConstant(shape)
  )
)
→ byteir.l2_norm(input) {epsilon, axis}
```

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.td:46-57]()

The layer normalization pattern requires multiple ONNX operations in sequence:

1. **ReduceMean** on normalized dimensions
2. **Sub** to subtract mean
3. **Mul** for squared difference
4. **ReduceMean** for variance
5. **Add** epsilon to variance
6. **Sqrt** for standard deviation
7. **Div** to normalize
8. **Mul** and **Add** for affine transformation

This entire sequence is recognized and replaced with a single `byteir.layer_norm` custom call.

**Sources:** [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:24-46]()

### Quantization Support

The ONNX frontend provides specialized handling for quantization operations:

```mermaid
graph TB
    subgraph "Quantize Path"
        Q1["ONNXQuantizeLinearOp"]
        Q2["Extract scale, zero_point, axis"]
        Q3["Determine per-tensor vs<br/>per-channel quantization"]
        Q4["stablehlo.custom_call<br/>@byteir.quantize"]
    end
    
    subgraph "Dequantize Path"
        D1["ONNXDequantizeLinearOp"]
        D2["Extract scale, zero_point, axis"]
        D3["Determine per-tensor vs<br/>per-channel quantization"]
        D4["stablehlo.custom_call<br/>@byteir.dequantize"]
    end
    
    Q1 --> Q2
    Q2 --> Q3
    Q3 --> Q4
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
```

**Quantization attributes:**
- **axis**: For per-channel quantization, specifies the channel dimension
- **scale**: Quantization scale factor(s)
- **zero_point**: Zero point offset(s)

**Sources:** [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:197-236]()

### Command-Line Interface

The ONNX frontend is invoked through the `onnx-frontend` CLI tool:

```
onnx-frontend <model.onnx> [options]
  -batch-size=<N>                    Set batch size
  -custom-call-ops=<op1,op2,...>     List of ops to convert to custom calls
  -invokeOnnxVersionConverter        Convert ONNX version
  -o=<output.mlir>                   Output file path
```

**Default custom call operations:**
`arg_max`, `arg_min`, `layer_norm`, `dequantize`, `erf`, `gelu`, `l2_norm`, `quantize`, `resize`, `softmax`, `top_k`

**Sources:** [frontends/onnx-frontend/test/base.py:19-49]()

---

## TensorFlow Frontend

The TensorFlow frontend handles TensorFlow models with emphasis on dynamic shapes and complex slicing operations. It is implemented as an extension to TensorFlow's MHLO legalization.

### Compilation Architecture

```mermaid
graph TB
    Input["TF SavedModel<br/>TF GraphDef"]
    
    Import["TF Import to MLIR"]
    
    TFDialect["TF Dialect IR"]
    
    Legalize["mhlo_legalize_tf_ext<br/>Extended TF→MHLO conversion"]
    
    Slice["StridedSlice Conversion<br/>→ mhlo.slice/dynamic_slice"]
    
    MatMul["BatchMatMulV2 Conversion<br/>→ mhlo.dot_general"]
    
    Reshape["Dynamic Reshape<br/>with shape inference"]
    
    Output["MHLO Module"]
    
    Input --> Import
    Import --> TFDialect
    TFDialect --> Legalize
    Legalize --> Slice
    Legalize --> MatMul
    Legalize --> Reshape
    Slice --> Output
    MatMul --> Output
    Reshape --> Output
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:1-38]()

### StridedSlice Conversion

The TensorFlow frontend includes sophisticated handling for `tf.StridedSlice` operations, which are converted to MHLO slice operations based on the input shape and slice parameters.

#### Conversion Decision Tree

```mermaid
graph TB
    Start["tf.StridedSlice"]
    
    CheckRank{"Input has<br/>ranked type?"}
    CheckStride{"Strides are<br/>constant?"}
    CheckDynamic{"Input shape<br/>is static?"}
    CheckIndices{"Begin/End<br/>are constant?"}
    
    UseSlice["mhlo.slice<br/>(static slicing)"]
    UseDynamicSlice["mhlo.dynamic_slice<br/>(dynamic begin)"]
    UseRealDynamicSlice["mhlo.real_dynamic_slice<br/>(fully dynamic)"]
    KeepTF["Keep tf.StridedSlice<br/>(cannot convert)"]
    
    Start --> CheckRank
    CheckRank -->|No| KeepTF
    CheckRank -->|Yes| CheckStride
    CheckStride -->|No| KeepTF
    CheckStride -->|Yes| CheckDynamic
    CheckDynamic -->|Yes| CheckIndices
    CheckDynamic -->|No| CheckIndices
    CheckIndices -->|Yes & Static| UseSlice
    CheckIndices -->|Begin dynamic & Static size| UseDynamicSlice
    CheckIndices -->|Begin/End dynamic| UseRealDynamicSlice
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:98-273]()

#### Mask Handling

TensorFlow's `StridedSlice` supports various masks that control slicing behavior:

| Mask | Purpose | Handling |
|------|---------|----------|
| `begin_mask` | Ignore begin indices for marked dimensions | Set begin to 0 for masked dims |
| `end_mask` | Ignore end indices for marked dimensions | Set end to dimension size for masked dims |
| `shrink_axis_mask` | Remove dimensions after slicing | Apply `mhlo.reshape` after slice |
| `new_axis_mask` | Add new dimensions of size 1 | Insert 1s in output shape |
| `ellipsis_mask` | Represents multiple full dimensions | Expand to explicit dimension list |

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:51-74]()

#### Negative Stride Support

When stride values are negative, the conversion process includes:

1. **Reverse operation**: Apply `mhlo.reverse` on relevant dimensions
2. **Index adjustment**: Compute adjusted begin/end indices for reversed tensor
3. **Slice operation**: Perform slice with positive strides

**Sources:** [frontends/tf-frontend/tf_mlir_ext/transforms/mhlo_legalize_tf_ext.cc:126-187]()

### Dynamic Shape Operations

The TensorFlow frontend provides advanced shape inference for dynamic operations:

#### Reshape with Dynamic Shapes

```mermaid
graph TB
    Input["tf.Reshape<br/>input: tensor<?x24xf16><br/>shape: [-1, 24, 1]"]
    
    GetShape["shape.shape_of input<br/>→ tensor<2xindex>"]
    
    NumElem["shape.num_elements<br/>→ total element count"]
    
    Compute["Compute unknown dimension<br/>from total elements"]
    
    BuildShape["shape.from_extents<br/>→ !shape.shape"]
    
    Convert["shape.to_extent_tensor<br/>→ tensor<3xindex>"]
    
    Reshape["mhlo.dynamic_reshape<br/>→ tensor<?x24x1xf16>"]
    
    Input --> GetShape
    GetShape --> NumElem
    NumElem --> Compute
    Compute --> BuildShape
    BuildShape --> Convert
    Convert --> Reshape
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:190-206]()

### BatchMatMul Conversion

`tf.BatchMatMulV2` is converted to `mhlo.dot_general` with appropriate dimension configuration:

**Conversion attributes:**

| TF Parameter | MHLO Equivalent |
|--------------|-----------------|
| `adj_x` (transpose lhs) | Swap lhs contracting dimensions |
| `adj_y` (transpose rhs) | Swap rhs contracting dimensions |
| Batch dimensions | `lhs_batching_dimensions`, `rhs_batching_dimensions` |
| Contracting dimensions | `lhs_contracting_dimensions`, `rhs_contracting_dimensions` |

**Example conversion:**
```
tf.BatchMatMulV2(%arg0, %arg1) : (tensor<32x246x16xf16>, tensor<32x16x16xf16>)
→
mhlo.dot_general(%arg0, %arg1) {
  dot_dimension_numbers = #mhlo.dot<
    lhs_batching_dimensions = [0],
    rhs_batching_dimensions = [0],
    lhs_contracting_dimensions = [2],
    rhs_contracting_dimensions = [1]
  >
} : (tensor<32x246x16xf16>, tensor<32x16x16xf16>) → tensor<32x246x16xf16>
```

**Sources:** [frontends/tf-frontend/tf_mlir_ext/tests/mhlo_legalize_tf_ext.mlir:139-153]()

---

## Common Custom Call Operations

All three frontends emit `stablehlo.custom_call` operations with ByteIR-specific target names for operations requiring specialized kernel implementations.

### Custom Call Structure

```mermaid
graph TB
    CustomCall["stablehlo.custom_call"]
    
    Target["@byteir.operation_name<br/>(call_target_name)"]
    
    Inputs["Operands:<br/>input tensors"]
    
    Outputs["Results:<br/>output tensor types"]
    
    Attrs["byteir_attrs:<br/>DictionaryAttr"]
    
    AttrDetails["Operation-specific<br/>attributes:<br/>- axis<br/>- epsilon<br/>- keep_dims<br/>- etc."]
    
    CustomCall --> Target
    CustomCall --> Inputs
    CustomCall --> Outputs
    CustomCall --> Attrs
    Attrs --> AttrDetails
```

### ByteIR Custom Call Catalog

The following custom calls are universally supported across all frontends:

| Target Name | Purpose | Key Attributes | Output |
|-------------|---------|----------------|--------|
| `byteir.softmax` | Softmax activation | `axis: i64` | Same shape as input |
| `byteir.log_softmax` | Log-softmax activation | `axis: i64` | Same shape as input |
| `byteir.layer_norm` | Layer normalization | `epsilon: f64`, `axis: [i64]`, `eps_outside_sqrt?: bool` | Normalized tensor(s) |
| `byteir.l2_norm` | L2 vector normalization | `epsilon: f64`, `axis: [i64]`, `eps_outside_sqrt?: bool` | Normalized tensor |
| `byteir.gelu` | GELU activation | `approximate: string` ("tanh" or "erf") | Same shape as input |
| `byteir.arg_max` | Argmax reduction | `axis: i64`, `keep_dims: bool`, `select_last_index: bool` | Values and indices |
| `byteir.arg_min` | Argmin reduction | `axis: i64`, `keep_dims: bool`, `select_last_index: bool` | Values and indices |
| `byteir.one_hot` | One-hot encoding | `depth: i64`, `axis: i64`, `on_value`, `off_value` | One-hot tensor |
| `byteir.top_k` | Top-K selection | `k: i64`, `axis: [i64]`, `sorted: bool` | Values and indices |
| `byteir.non_zero` | Non-zero indices | None | Indices tensor |
| `byteir.resize` | Image resize | `mode: string`, `coordinate_transformation_mode: string`, `target_mode: string` | Resized tensor |
| `byteir.quantize` | Quantization | `axis?: i64` (per-channel) | Quantized tensor |
| `byteir.dequantize` | Dequantization | `axis?: i64` (per-channel) | Dequantized tensor |

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:18-82](), [frontends/onnx-frontend/onnx-frontend/src/Conversion/OFRewriteToCustomCall.cpp:34-48]()

### Custom Call Attribute Dictionary

The `byteir_attrs` dictionary follows a standardized schema:

```
stablehlo.custom_call @byteir.operation_name(%inputs...) {
  byteir_attrs = {
    // Common attributes
    axis = <array or scalar indicating reduction/operation axis>,
    epsilon = <f64 floating point small constant>,
    keep_dims = <bool indicating whether to keep reduced dimensions>,
    
    // Operation-specific attributes
    <additional key-value pairs>
  }
} : (input_types...) -> output_types...
```

**Sources:** [frontends/torch-frontend/torch-frontend/include/torch-frontend/Utils/CustomCallUtil.h:28-82]()

---

## StableHLO Output Format

All frontend compilers produce StableHLO modules with consistent structure and conventions.

### Module Structure

```mermaid
graph TB
    Module["builtin.module"]
    
    Func["func.func @forward"]
    
    Args["Function arguments<br/>(model inputs)"]
    
    Body["Function body:<br/>stablehlo + custom_call ops"]
    
    Return["return statement<br/>(model outputs)"]
    
    Module --> Func
    Func --> Args
    Func --> Body
    Body --> Return
    
    Body --> StableHLOOps["Standard StableHLO:<br/>add, mul, dot, convolution, etc."]
    Body --> CustomCalls["ByteIR Custom Calls:<br/>@byteir.layer_norm, @byteir.softmax, etc."]
    Body --> CCLOps["Collective Ops (optional):<br/>ccl.all_reduce, ccl.all_gather, etc."]
```

### Type System

StableHLO modules use the following type conventions:

| MLIR Type | Description | Example |
|-----------|-------------|---------|
| `tensor<NxMxf32>` | Static shaped tensor | `tensor<32x64xf32>` |
| `tensor<?x?xf32>` | Dynamic shaped tensor | `tensor<?x?xf32>` |
| `tensor<NxMx!quant.uniform<...>>` | Quantized tensor | Per-channel quantization |
| `!shape.shape` | Abstract shape | Used during shape inference |

### Version Compatibility

The PyTorch frontend supports versioned StableHLO output through serialization:

```python
# Output versioned StableHLO bytecode
module = compile(model, inputs, "stablehlo+0.16.2")
# Serializes to StableHLO version 0.16.2 format
```

**Version selection logic:**
1. Parse target version from `output_type` string
2. Compare with current StableHLO version
3. If target > current, use current version
4. Serialize using `serialize_portable_artifact()`

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:265-274](), [frontends/torch-frontend/torch-frontend/python/torch_frontend/compile.py:391-398]()

---

## Testing and Validation

Each frontend includes comprehensive testing infrastructure to ensure correctness of the conversion process.

### Numerical Testing Framework

```mermaid
graph TB
    Model["Test Model<br/>(framework-specific)"]
    
    Inputs["Random Input Data"]
    
    Reference["Reference Execution:<br/>- PyTorch eager<br/>- ONNX Runtime<br/>- TensorFlow"]
    
    Compile["Frontend Compilation:<br/>→ StableHLO"]
    
    Interpret["mhlo_tools.Interpreter<br/>Execute StableHLO"]
    
    Compare["torch.testing.assert_close<br/>or numpy.allclose"]
    
    Model --> Reference
    Inputs --> Reference
    Model --> Compile
    Inputs --> Interpret
    Compile --> Interpret
    
    Reference --> Golden["Golden Outputs"]
    Interpret --> Compiled["Compiled Outputs"]
    
    Golden --> Compare
    Compiled --> Compare
    
    Compare --> Pass["✓ Test Pass"]
    Compare --> Fail["✗ Test Fail"]
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/test/test_torchscript/test_byteir_customcall_ops.py:8-30](), [frontends/onnx-frontend/test/base.py:32-157]()

### Test Categories

| Test Type | Purpose | Validation Method |
|-----------|---------|-------------------|
| **Numerical Tests** | Verify output correctness | Compare against reference implementation with tolerance |
| **IR Pattern Tests** | Verify custom call generation | FileCheck pattern matching on MLIR output |
| **Shape Inference Tests** | Verify shape propagation | Check inferred tensor shapes in IR |
| **E2E Integration Tests** | Full pipeline validation | Compile, execute, and compare end-to-end |

**Sources:** [frontends/torch-frontend/torch-frontend/test/Conversion/ConvertTorchToCustomCall.mlir:1-285](), [frontends/onnx-frontend/onnx-frontend/test/of_rewrite_to_custom_call.mlir:1-262]()

---

