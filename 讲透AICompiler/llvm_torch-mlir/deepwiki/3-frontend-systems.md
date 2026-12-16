<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 3 Frontend Systems · fetched 2026-11-17 -->

# Frontend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h](include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h)
- [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h](include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h)
- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [lib/Conversion/TorchOnnxToTorch/CMakeLists.txt](lib/Conversion/TorchOnnxToTorch/CMakeLists.txt)
- [lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp](lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp)
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp](lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp)
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp](lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp)
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp](lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp)
- [lib/Conversion/TorchOnnxToTorch/OnnxRecurrentLayerOpExpanders.cpp](lib/Conversion/TorchOnnxToTorch/OnnxRecurrentLayerOpExpanders.cpp)
- [lib/Conversion/TorchOnnxToTorch/Utils.cpp](lib/Conversion/TorchOnnxToTorch/Utils.cpp)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [projects/pt1/e2e_testing/xfail_sets.py](projects/pt1/e2e_testing/xfail_sets.py)
- [projects/pt1/python/torch_mlir/dynamo.py](projects/pt1/python/torch_mlir/dynamo.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py)
- [projects/pt1/python/torch_mlir_e2e_test/linalg_on_tensors_backends/refbackend.py](projects/pt1/python/torch_mlir_e2e_test/linalg_on_tensors_backends/refbackend.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/diagonal.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/diagonal.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py)
- [python/torch_mlir/extras/fx_decomp_util.py](python/torch_mlir/extras/fx_decomp_util.py)
- [python/torch_mlir/extras/fx_importer.py](python/torch_mlir/extras/fx_importer.py)
- [python/torch_mlir/fx.py](python/torch_mlir/fx.py)
- [pytorch-hash.txt](pytorch-hash.txt)
- [pytorch-requirements.txt](pytorch-requirements.txt)
- [test/Conversion/TorchOnnxToTorch/ops/if.mlir](test/Conversion/TorchOnnxToTorch/ops/if.mlir)
- [test/Conversion/TorchOnnxToTorch/ops/lstm.mlir](test/Conversion/TorchOnnxToTorch/ops/lstm.mlir)
- [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir](test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir)
- [test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir](test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir)
- [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir](test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir)
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)
- [test/python/fx_importer/basic_test.py](test/python/fx_importer/basic_test.py)
- [test/python/fx_importer/custom_op_test.py](test/python/fx_importer/custom_op_test.py)
- [test/python/fx_importer/symbolic_shape_expr_test.py](test/python/fx_importer/symbolic_shape_expr_test.py)
- [test/python/fx_importer/v2.3/mutation_import.py](test/python/fx_importer/v2.3/mutation_import.py)
- [test/python/fx_importer/v2.3/types_test.py](test/python/fx_importer/v2.3/types_test.py)
- [torchvision-requirements.txt](torchvision-requirements.txt)

</details>



## Purpose and Scope

This document describes the frontend systems that serve as entry points for importing models into torch-mlir's Torch dialect. These frontends accept models in various formats (PyTorch FX graphs, ONNX models) and convert them into the unified Torch dialect representation that serves as the central IR for all subsequent compilation stages.

For information about the Torch dialect itself and the operations it defines, see [Torch Dialect and Operations](#2.1). For information about backend conversion from the Torch dialect to other dialects, see [Conversion Pipelines](#4).

---

## Overview

torch-mlir provides two primary frontend systems for importing models:

| Frontend | Input Format | Primary Use Case | Implementation Language |
|----------|-------------|------------------|------------------------|
| **FX Importer** | `torch.export.ExportedProgram` | Modern PyTorch 2.x models with full graph capture | Python/C++ |
| **ONNX Importer** | ONNX protocol buffers | Cross-framework models, quantized models | C++ |

Both frontends produce MLIR modules containing operations in the Torch dialect, which then proceed through the same optimization and lowering pipeline.

```mermaid
graph TD
    subgraph "Frontend Layer"
        FX["FX Importer<br/>fx_importer.py<br/>FxImporter class"]
        ONNX["ONNX Importer<br/>TorchOnnxToTorch passes"]
    end
    
    subgraph "Input Sources"
        PyTorchModel["torch.nn.Module<br/>with torch.export.export()"]
        ExportedProgram["torch.export.ExportedProgram"]
        OnnxModel["ONNX Model<br/>(.onnx file)"]
    end
    
    subgraph "Torch Dialect IR"
        TorchOps["~1500 Torch Operations<br/>GeneratedTorchOps.td"]
    end
    
    PyTorchModel --> ExportedProgram
    ExportedProgram --> FX
    OnnxModel --> ONNX
    
    FX --> TorchOps
    ONNX --> TorchOps
```

**Diagram: Frontend System Architecture**

Sources: [python/torch_mlir/fx.py:1-158](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:1-50]()

---

## FX Importer

The FX Importer is the primary modern frontend for torch-mlir, utilizing PyTorch 2.x's `torch.export` mechanism to capture full program graphs with dynamic shapes.

### Architecture

```mermaid
graph TB
    subgraph "Python API Layer"
        export_and_import["fx.export_and_import()<br/>Entry point for nn.Module"]
        stateless_fx_import["fx.stateless_fx_import()<br/>Entry point for GraphModule"]
    end
    
    subgraph "FxImporter Core"
        FxImporterClass["FxImporter<br/>fx_importer.py:1600-2800"]
        import_frozen_program["import_frozen_program()<br/>Immutable parameters"]
        import_program["import_program()<br/>Mutable parameters"]
        import_stateless_graph["import_stateless_graph()<br/>Pure graph import"]
    end
    
    subgraph "Graph Processing"
        GraphNodeImporter["GraphNodeImporter<br/>Per-node conversion logic"]
        SymbolicShapeManager["Processes torch.SymInt<br/>Dynamic shape tracking"]
        FxImporterHooks["FxImporterHooks<br/>Customization points"]
    end
    
    subgraph "PyTorch Artifacts"
        ExportedProgramInput["ExportedProgram<br/>graph_module<br/>graph_signature"]
        GraphModule["torch.fx.GraphModule<br/>Graph of Nodes"]
    end
    
    export_and_import --> FxImporterClass
    stateless_fx_import --> FxImporterClass
    
    ExportedProgramInput --> import_frozen_program
    ExportedProgramInput --> import_program
    GraphModule --> import_stateless_graph
    
    FxImporterClass --> import_frozen_program
    FxImporterClass --> import_program
    FxImporterClass --> import_stateless_graph
    
    import_frozen_program --> GraphNodeImporter
    import_program --> GraphNodeImporter
    import_stateless_graph --> GraphNodeImporter
    
    GraphNodeImporter --> SymbolicShapeManager
    FxImporterHooks --> GraphNodeImporter
```

**Diagram: FX Importer Component Architecture**

Sources: [python/torch_mlir/fx.py:70-131](), [python/torch_mlir/extras/fx_importer.py:1-300]()

### Core Components

#### FxImporter Class

The `FxImporter` class is the central coordinator for FX graph import. It manages the MLIR context, module construction, and graph traversal.

**Key Methods:**

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `import_frozen_program()` | Import with frozen parameters as literals | [python/torch_mlir/extras/fx_importer.py]() |
| `import_program()` | Import with mutable parameters (PyTorch 2.3+) | [python/torch_mlir/extras/fx_importer.py]() |
| `import_stateless_graph()` | Import pure computation graph | [python/torch_mlir/extras/fx_importer.py]() |

#### Graph Node Import

Each PyTorch FX node is converted to corresponding Torch dialect operations:

```mermaid
graph LR
    subgraph "FX Node Types"
        placeholder["placeholder<br/>Function arguments"]
        call_function["call_function<br/>ATen operations"]
        get_attr["get_attr<br/>Parameter access"]
        output["output<br/>Return values"]
    end
    
    subgraph "Torch Dialect Ops"
        func_arg["func.func arguments"]
        aten_op["torch.aten.* ops<br/>~1500 operations"]
        vtensor_literal["torch.vtensor.literal<br/>Frozen parameters"]
        return_op["func.return"]
    end
    
    placeholder --> func_arg
    call_function --> aten_op
    get_attr --> vtensor_literal
    output --> return_op
```

**Diagram: FX Node to Torch Dialect Mapping**

Sources: [python/torch_mlir/extras/fx_importer.py:500-800]()

#### Dynamic Shape Handling

The FX Importer supports PyTorch's dynamic shape system via `torch.export` with `Dim` constraints:

- **Symbolic Shape Expressions**: Converts `torch.SymInt` to MLIR symbolic dimensions
- **Affine Maps**: Represents shape relationships using `AffineExpr` constructs
- **Shape Guards**: Preserves min/max constraints from `Dim` specifications

Example from test:
```python
batch = Dim("batch", max=10)
channel = Dim("channel", min=2)
dynamic_shapes = {"x": {0: batch, 1: channel}}
```

This produces symbolic shape annotations in the MLIR:
```mlir
%s0 = torch.symbolic_int "batch" {min_val = 2, max_val = 10} : !torch.int
torch.bind_symbolic_shape %arg0, [%s0], affine_map<()[s0] -> (s0, ?)>
```

Sources: [test/python/fx_importer/basic_test.py:90-115](), [python/torch_mlir/extras/fx_importer.py:1000-1300]()

#### Mutation Support

PyTorch 2.3+ introduces explicit mutation tracking in `ExportedProgram`. The FX Importer handles this via:

- **Buffer Mutations**: Converted to explicit store operations
- **Input Mutations**: Preserved through graph signature metadata
- **Functional Semantics**: Eventually converted to value semantics in later passes

Sources: [test/python/fx_importer/v2.3/mutation_import.py:1-100](), [python/torch_mlir/fx.py:109-122]()

### Usage Patterns

#### Basic Import

```python
# From python/torch_mlir/fx.py
import torch
from torch_mlir import fx

class Model(nn.Module):
    def forward(self, x):
        return torch.tanh(x)

# Export and import
mlir_module = fx.export_and_import(
    Model(), 
    torch.randn(3, 4),
    output_type="torch"
)
```

#### With Dynamic Shapes

```python
# From test files
from torch.export import Dim

batch = Dim("batch")
mlir_module = fx.export_and_import(
    Model(),
    torch.randn(3, 4),
    dynamic_shapes={"x": {0: batch}},
    import_symbolic_shape_expressions=True
)
```

#### With Custom Decompositions

```python
# From python/torch_mlir/fx.py
from torch_mlir.extras.fx_decomp_util import get_decomposition_table

mlir_module = fx.export_and_import(
    Model(),
    args,
    decomposition_table=get_decomposition_table()
)
```

Sources: [python/torch_mlir/fx.py:70-131](), [test/python/fx_importer/basic_test.py:1-200]()

---

## ONNX Importer

The ONNX Importer converts ONNX protocol buffer models into the Torch dialect through a set of conversion patterns organized by ONNX operator domain and name.

### Architecture

```mermaid
graph TB
    subgraph "ONNX Domain Organization"
        DefaultDomain["Default ONNX Domain<br/>~300+ operators"]
        MicrosoftDomain["com.microsoft Domain<br/>Extended operators"]
    end
    
    subgraph "Conversion Pattern Files"
        AtoF["DefaultDomainAtoF.cpp<br/>Abs, Add, ArgMax, etc."]
        GtoP["DefaultDomainGtoP.cpp<br/>Gather, Gemm, LSTM, etc."]
        QtoZ["DefaultDomainQtoZ.cpp<br/>QuantizeLinear, QLinearConv, etc."]
        ComMicrosoft["ComMicrosoftDomain.cpp<br/>RotaryEmbedding, GroupQueryAttention"]
    end
    
    subgraph "Pattern Infrastructure"
        OpBinder["OpBinder<br/>Patterns.h:31-300<br/>Operand/attribute binding"]
        OnnxCustomOpConversionPattern["OnnxCustomOpConversionPattern<br/>Pattern registration"]
        ConversionUtils["Utils.h/cpp<br/>Helper functions"]
    end
    
    subgraph "Generated Output"
        TorchOps["Torch Dialect Ops<br/>torch.aten.*, torch.operator"]
    end
    
    DefaultDomain --> AtoF
    DefaultDomain --> GtoP
    DefaultDomain --> QtoZ
    MicrosoftDomain --> ComMicrosoft
    
    AtoF --> OpBinder
    GtoP --> OpBinder
    QtoZ --> OpBinder
    ComMicrosoft --> OpBinder
    
    OpBinder --> OnnxCustomOpConversionPattern
    ConversionUtils --> OpBinder
    
    OnnxCustomOpConversionPattern --> TorchOps
```

**Diagram: ONNX Importer Architecture**

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:136-148](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:1-50]()

### Core Components

#### OpBinder

The `OpBinder` struct provides a fluent API for matching ONNX operator patterns and binding their operands, attributes, and result types to local variables.

**Key Methods:**

| Method | Purpose | Example |
|--------|---------|---------|
| `tensorOperand(Value&)` | Bind single tensor operand | [Patterns.h:40-47]() |
| `tensorOperands(Value&, Value&)` | Bind two tensor operands | [Patterns.h:61-70]() |
| `s64IntegerAttr(int64_t&, string, default)` | Bind integer attribute | Used throughout |
| `tensorResultType(ValueTensorType&)` | Bind result type | [Patterns.h:103-111]() |

Example usage pattern from `DefaultDomainAtoF.cpp`:

```cpp
patterns.onOp("Add", 7, [](OpBinder binder, ConversionPatternRewriter &rewriter) {
    Torch::ValueTensorType resultType;
    Value lhs, rhs;
    if (binder.tensorOperands(lhs, rhs) || 
        binder.tensorResultType(resultType))
      return failure();
    // Generate torch.aten.add.Tensor operation
    Value const1 = Torch::ConstantIntOp::create(rewriter, ...);
    rewriter.replaceOpWithNewOp<Torch::AtenAddTensorOp>(
        binder.op, resultType, lhs, rhs, const1);
    return success();
});
```

Sources: [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:31-220](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:150-163]()

#### Pattern Organization

ONNX operators are organized into three main files by alphabetical range:

| File | Operators Covered | Key Operations |
|------|------------------|----------------|
| `DefaultDomainAtoF.cpp` | A-F | Abs, Add, ArgMax, ArgMin, Atan, BatchNormalization, Cast, Concat, Conv, etc. |
| `DefaultDomainGtoP.cpp` | G-P | Gather, GatherND, Gemm, GRU, If, Loop, LSTM, MatMul, MaxPool, etc. |
| `DefaultDomainQtoZ.cpp` | Q-Z | QuantizeLinear, QLinearConv, QLinearMatMul, Relu, ReduceSum, Reshape, etc. |

Each operator registration specifies:
- **Operator name**: ONNX operator identifier (e.g., "Add", "Conv")
- **Since version**: Minimum ONNX opset version
- **Conversion lambda**: Logic to convert to Torch dialect operations

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:136-148](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:30-31](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:248-249]()

### Operation Conversion Patterns

#### Elementwise Operations

Simple one-to-one mappings from ONNX to Torch dialect:

```mermaid
graph LR
    subgraph "ONNX Ops"
        onnx_abs["onnx.Abs"]
        onnx_add["onnx.Add"]
        onnx_mul["onnx.Mul"]
    end
    
    subgraph "Torch Dialect Ops"
        aten_abs["torch.aten.abs"]
        aten_add["torch.aten.add.Tensor<br/>with alpha=1"]
        aten_mul["torch.aten.mul.Tensor"]
    end
    
    onnx_abs --> aten_abs
    onnx_add --> aten_add
    onnx_mul --> aten_mul
```

**Diagram: Elementwise Operation Mapping**

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:138-148](), [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir:7-22]()

#### Quantized Operations

ONNX quantization operations map to Torch's quantized tensor types:

**QuantizeLinear Conversion:**

```cpp
// From DefaultDomainQtoZ.cpp
patterns.onOp("QuantizeLinear", 1, [](OpBinder binder, ...) {
    // Extract scale and zero_point
    Value scale = ...; // Item from tensor
    Value zp = ...;    // Item from tensor
    
    // For integer quantization:
    Value quantize = Torch::AtenQuantizePerTensorOp::create(
        rewriter, loc, qTensorTy, operand, scale, zp, tyConst);
    rewriter.replaceOpWithNewOp<Torch::AtenIntReprOp>(
        binder.op, resultType, quantize);
});
```

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:250-354](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:7-75]()

#### Control Flow Operations

ONNX control flow ops (`If`, `Loop`) are converted to Torch's control flow primitives:

**If Operation Mapping:**

```mermaid
graph TB
    subgraph "ONNX If"
        onnx_if["onnx.If<br/>condition: tensor<bool><br/>then_branch: graph<br/>else_branch: graph"]
    end
    
    subgraph "Torch PrimIf"
        torch_if["torch.prim.If<br/>condition: !torch.bool"]
        then_region["then region:<br/>torch.prim.If.yield"]
        else_region["else region:<br/>torch.prim.If.yield"]
    end
    
    onnx_if --> torch_if
    torch_if --> then_region
    torch_if --> else_region
```

**Diagram: Control Flow Conversion**

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:175-252](), [test/Conversion/TorchOnnxToTorch/ops/if.mlir:1-50]()

#### Custom Domain Operations

The `com.microsoft` domain provides extended operations for specialized workloads:

| Operation | Purpose | Torch Mapping |
|-----------|---------|---------------|
| `RotaryEmbedding` | Rotary position embeddings | `torch.onnx.variant.rotary_embedding` |
| `GroupQueryAttention` | Grouped multi-query attention | `torch.onnx.variant.group_query_attention` |

Sources: [lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp:20-150]()

### Quantization Support

The ONNX Importer has extensive support for quantized operations:

**Per-Tensor Quantization:**
- `QuantizeLinear` → `torch.aten.quantize_per_tensor` → `torch.aten.int_repr`
- `DequantizeLinear` → Implicit in quantized tensor handling

**Per-Channel Quantization:**
- `QuantizeLinear` with axis attribute → `torch.aten.quantize_per_channel`

**Quantized Computation:**
- `QLinearConv` → Quantized convolution with scale/zero-point handling
- `QLinearMatMul` → Quantized matrix multiplication

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:250-792](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:7-234]()

---

## Common Infrastructure

### Type Mapping

Both frontends must map source type systems to Torch dialect types:

| Source Type | Torch Dialect Type | Notes |
|-------------|-------------------|-------|
| `torch.float32` / `onnx.TensorProto.FLOAT` | `!torch.vtensor<...,f32>` | Standard float |
| `torch.int64` / `onnx.TensorProto.INT64` | `!torch.vtensor<...,si64>` | Signed 64-bit |
| `torch.bool` / `onnx.TensorProto.BOOL` | `!torch.vtensor<...,i1>` | Boolean |
| Dynamic shape dimension | `?` in tensor type | Unknown size |

Sources: [python/torch_mlir/extras/fx_importer.py:150-227](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h:1-100]()

### Decomposition Tables

Both frontends can apply decompositions to break down complex operations:

```python
# From fx_decomp_util.py
DEFAULT_DECOMPOSITIONS = [
    torch.ops.aten.embedding_dense_backward,
    torch.ops.aten.native_layer_norm_backward,
    torch.ops.aten._native_batch_norm_legit_functional,
    torch.ops.aten.addmm,
    # ... ~40 more decompositions
]
```

These decompositions:
- Reduce operation diversity for backend lowering
- Handle operations not directly supported in backends
- Simplify certain operation patterns (e.g., BatchNorm → primitive ops)

Sources: [python/torch_mlir/extras/fx_decomp_util.py:1-80]()

### Testing Infrastructure

Both frontends share testing patterns:

**FX Importer Tests:**
- Basic import functionality: [test/python/fx_importer/basic_test.py]()
- Dynamic shapes: [test/python/fx_importer/symbolic_shape_expr_test.py]()
- Mutations: [test/python/fx_importer/v2.3/mutation_import.py]()
- Custom ops: [test/python/fx_importer/custom_op_test.py]()

**ONNX Importer Tests:**
- Operation mapping: [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir]()
- Quantization: [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir]()
- Control flow: [test/Conversion/TorchOnnxToTorch/ops/if.mlir]()

Sources: Test files listed above

---

## Integration with Torch Dialect

Both frontends produce functionally equivalent Torch dialect IR, which then flows through the same pipeline:

```mermaid
graph TB
    subgraph "Frontend Output"
        fx_output["FX Importer Output<br/>torch.vtensor types<br/>torch.aten.* ops<br/>torch.symbolic_int"]
        onnx_output["ONNX Importer Output<br/>torch.vtensor types<br/>torch.aten.* ops<br/>torch.operator (custom)"]
    end
    
    subgraph "Torch Dialect Passes"
        decompose["DecomposeComplexOps<br/>Break down operations"]
        maximize_value["MaximizeValueSemantics<br/>Remove mutations"]
        refine_types["RefineTypes<br/>Propagate shapes/dtypes"]
        backend_contract["LowerToBackendContract<br/>Validate for backend"]
    end
    
    fx_output --> decompose
    onnx_output --> decompose
    
    decompose --> maximize_value
    maximize_value --> refine_types
    refine_types --> backend_contract
```

**Diagram: Frontend Integration with Compilation Pipeline**

The key integration point is that both frontends must produce:
1. **Valid Torch dialect operations**: Operations from the ~1500 generated ops in `GeneratedTorchOps.td`
2. **Type-annotated tensors**: `!torch.vtensor` with appropriate shapes and dtypes
3. **Functional representation**: Suitable for subsequent value semantics transformation

Sources: [python/torch_mlir/fx.py:27-68](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:1-50]()

---

**Page Sources:**
- [python/torch_mlir/fx.py:1-158]()
- [python/torch_mlir/extras/fx_importer.py:1-2800]()
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:1-200]()
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:1-100]()
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:1-300]()
- [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:1-220]()
- [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h:1-100]()
- [test/python/fx_importer/basic_test.py:1-200]()
- [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir:1-100]()

---

