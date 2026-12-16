<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/CMakeLists.txt](include/torch-mlir/Conversion/CMakeLists.txt)
- [include/torch-mlir/Conversion/Passes.td](include/torch-mlir/Conversion/Passes.td)
- [include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h](include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h)
- [include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h](include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h)
- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt](include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/Conversion/CMakeLists.txt](lib/Conversion/CMakeLists.txt)
- [lib/Conversion/Passes.cpp](lib/Conversion/Passes.cpp)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp](lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp)
- [lib/Dialect/TorchConversion/Transforms/CMakeLists.txt](lib/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [lib/Dialect/TorchConversion/Transforms/Passes.cpp](lib/Dialect/TorchConversion/Transforms/Passes.cpp)
- [lib/InitAll.cpp](lib/InitAll.cpp)
- [projects/pt1/e2e_testing/xfail_sets.py](projects/pt1/e2e_testing/xfail_sets.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py)
- [projects/pt1/python/torch_mlir_e2e_test/stablehlo_backends/linalg_on_tensors.py](projects/pt1/python/torch_mlir_e2e_test/stablehlo_backends/linalg_on_tensors.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/constant_alloc.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/constant_alloc.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py)
- [test/Conversion/TorchToLinalg/spectral.mlir](test/Conversion/TorchToLinalg/spectral.mlir)
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)
- [test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir](test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir)

</details>



## Purpose and Scope

This document describes the core architectural components of torch-mlir's compiler infrastructure. It covers the central intermediate representation (the Torch dialect), the type system, the multi-stage transformation pipeline, and the backend contract that enables lowering to multiple target dialects.

For information about specific frontend import mechanisms, see [Frontend Systems](#3). For details on individual backend conversions, see [Conversion Pipelines](#4). For testing infrastructure, see [End-to-End Testing](#5).

Sources: Diagram 1 from high-level architecture overview

---

## Core IR: The Torch Dialect

The Torch dialect is the central intermediate representation in torch-mlir. It serves as a unifying IR that represents PyTorch operations in MLIR, bridging the gap between PyTorch's dynamic execution model and MLIR's static compilation model.

### Generated Operations

The dialect contains approximately 1500 operations that are automatically generated from PyTorch's operation registry. These operations are defined in TableGen format and represent the full surface area of PyTorch operations that torch-mlir supports.

```mermaid
graph TB
    subgraph "Operation Generation System"
        PyTorchRegistry["PyTorch C++ Registry<br/>~1500 registered ops"]
        TorchOdsGen["torch_ods_gen.py<br/>Python generator script"]
        GeneratedOps["GeneratedTorchOps.td<br/>TableGen operation definitions"]
        
        PyTorchRegistry --> TorchOdsGen
        TorchOdsGen --> GeneratedOps
    end
    
    subgraph "Operation Categories"
        Elementwise["Elementwise Ops<br/>aten.tanh, aten.relu, etc."]
        Linear["Linear Ops<br/>aten.mm, aten.conv2d, etc."]
        DataMovement["Data Movement<br/>aten.reshape, aten.slice, etc."]
        Reductions["Reductions<br/>aten.sum, aten.mean, etc."]
    end
    
    GeneratedOps --> Elementwise
    GeneratedOps --> Linear
    GeneratedOps --> DataMovement
    GeneratedOps --> Reductions
    
    style GeneratedOps fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram 1: Operation Generation System**

Each generated operation follows a consistent pattern with:
- Input operands with specific Torch types
- Result types
- Traits indicating properties (e.g., `HasValueSemantics`, `ReadOnly`, `AllowsTypeRefinement`)
- Custom assembly format or default parsing/printing

Example operation definition pattern from [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:122-143]():

```
def Torch_AtenReluOp : Torch_Op<"aten.relu", [
    AllowsTypeRefinement,
    HasValueSemantics,
    ReadOnly
  ]>
```

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:1-20](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:1-100]()

### Operation Traits and Properties

Operations in the Torch dialect are annotated with traits that guide transformation passes:

| Trait | Meaning | Impact |
|-------|---------|--------|
| `HasValueSemantics` | Operation does not mutate inputs | Can be freely reordered and optimized |
| `ReadOnly` | Operation has no side effects | Safe to eliminate if result unused |
| `AllowsTypeRefinement` | Operation supports type refinement | Shape/dtype can be improved by analysis |
| `IsTrailingUnderscoreInplaceVariant` | In-place mutation variant | Operates on `NonValueTensorType` |

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:22-45](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:251-268]()

### Operation Definition Structure

The operation generation system uses a two-stage process:

1. **Python Script Analysis**: `torch_ods_gen.py` queries PyTorch's C++ operation registry to extract operation signatures, including argument types, return types, and metadata.

2. **TableGen Generation**: The script generates TableGen definitions that MLIR's ODS (Operation Definition Specification) framework uses to generate C++ operation classes.

The generation process handles:
- Type mapping from PyTorch types to MLIR Torch dialect types (via `TORCH_TYPE_TO_ODS_TYPE` dictionary)
- Variadic arguments and results
- Default values and optional parameters
- Operation traits based on mutability and side effects

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:19-83](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:126-234]()

---

## Type System

The Torch dialect's type system is designed to bridge PyTorch's dynamic typing with MLIR's static compilation requirements. The type system distinguishes between value semantics and reference semantics, tracks shape and dtype information, and supports gradual type refinement.

```mermaid
graph TB
    subgraph "Torch Type Hierarchy"
        BaseTensorType["BaseTensorType<br/>Abstract base class"]
        ValueTensorType["ValueTensorType<br/>!torch.vtensor<[sizes], dtype>"]
        NonValueTensorType["NonValueTensorType<br/>!torch.tensor<[sizes], dtype>"]
        
        BaseTensorType --> ValueTensorType
        BaseTensorType --> NonValueTensorType
    end
    
    subgraph "Scalar Types"
        TorchInt["Torch::IntType<br/>!torch.int"]
        TorchFloat["Torch::FloatType<br/>!torch.float"]
        TorchBool["Torch::BoolType<br/>!torch.bool"]
        TorchStr["Torch::StringType<br/>!torch.str"]
    end
    
    subgraph "Container Types"
        ListType["Torch::ListType<br/>!torch.list<T>"]
        OptionalType["Torch::OptionalType<br/>!torch.optional<T>"]
        DictType["Torch::DictType<br/>!torch.dict<K,V>"]
    end
    
    subgraph "Conversion Operations"
        CopyToVTensor["CopyToValueTensorOp<br/>tensor -> vtensor"]
        CopyToTensor["CopyToNonValueTensorOp<br/>vtensor -> tensor"]
        TensorStaticCast["TensorStaticInfoCastOp<br/>Refine shape/dtype"]
        
        NonValueTensorType -.->|converts| CopyToVTensor
        CopyToVTensor -.->|produces| ValueTensorType
        ValueTensorType -.->|converts| CopyToTensor
        CopyToTensor -.->|produces| NonValueTensorType
    end
    
    style ValueTensorType fill:#f9f9f9,stroke:#333,stroke-width:2px
    style NonValueTensorType fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram 2: Torch Type System**

### Value vs Non-Value Tensor Semantics

The fundamental distinction in the type system is between value-semantic and non-value-semantic tensors:

**ValueTensorType (`!torch.vtensor<[sizes], dtype>`):**
- Represents immutable tensor values
- Cannot be mutated by operations
- Corresponds to SSA (Static Single Assignment) values in MLIR
- Enables aggressive optimization and reordering
- All backend conversions require this type

**NonValueTensorType (`!torch.tensor<[sizes], dtype>`):**
- Represents mutable tensor references
- Can be modified in-place by operations with trailing underscore (e.g., `aten.relu_`)
- Reflects PyTorch's reference semantics
- Must be converted to value semantics before backend lowering

Sources: [lib/Dialect/Torch/IR/TorchOps.cpp:96-117](), [include/torch-mlir/Dialect/Torch/Utils/Utils.h:14-19]()

### Shape and Dtype Tracking

Tensor types carry optional shape and dtype information:

```
!torch.vtensor<[3,4,5],f32>      // Fully static: known shape and dtype
!torch.vtensor<[?,4,?],f32>      // Partially static: some dynamic dimensions
!torch.vtensor<*,f32>            // Unknown shape, known dtype
!torch.vtensor<[3,4,5],*>        // Known shape, unknown dtype (not used in practice)
!torch.vtensor<*,*>              // Both unknown (intermediate state)
```

The type system supports gradual refinement where unknown information is progressively resolved through analysis passes. The `TensorStaticInfoCastOp` allows casting between different levels of type precision without runtime overhead.

Sources: [lib/Dialect/Torch/IR/TorchOps.cpp:54-94](), [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:42-118]()

### Type Refinement Operations

Several operations enable type refinement:

| Operation | Purpose | Example |
|-----------|---------|---------|
| `TensorStaticInfoCastOp` | Refine or generalize tensor type info | Cast `!torch.vtensor<*,f32>` to `!torch.vtensor<[3,4],f32>` |
| `DerefineOp` | Generalize a type to a supertype | Cast specific type to `!torch.optional<...>` |
| `PrimUncheckedCastOp` | Unsafe downcast (assumes validity) | Cast from general to specific type |

The `adjustStaticInformation` helper function in [lib/Dialect/Torch/IR/TorchOps.cpp:54-94]() automatically selects the appropriate cast operation based on subtype relationships.

Sources: [lib/Dialect/Torch/IR/TorchOps.cpp:36-94](), [include/torch-mlir/Dialect/Torch/Utils/Utils.h:1-55]()

---

## Transformation Pipeline

The transformation pipeline consists of multiple stages that progressively lower high-level PyTorch operations to a form suitable for backend compilation. Each stage has a specific responsibility and maintains well-defined invariants.

```mermaid
graph TB
    subgraph "Input IR"
        RawTorch["Raw Torch Dialect<br/>~1500 operations<br/>Mixed value/non-value semantics"]
    end
    
    subgraph "Stage 1: Decomposition"
        DecomposeComplex["DecomposeComplexOps Pass<br/>Break down high-level ops"]
        Example1["Example:<br/>aten.matmul → aten.mm/aten.bmm"]
    end
    
    subgraph "Stage 2: Value Semantics"
        MaxValueSem["MaximizeValueSemantics Pass<br/>Convert to immutable tensors"]
        Example2["Example:<br/>!torch.tensor → !torch.vtensor<br/>aten.relu_ → aten.relu"]
    end
    
    subgraph "Stage 3: Type Refinement"
        RefineTypes["RefineTypes Pass<br/>Propagate shape/dtype info"]
        AbstractInterp["Uses AbstractInterpLibrary<br/>Shape inference functions"]
        Example3["Example:<br/>!torch.vtensor<*,*> → !torch.vtensor<[3,4],f32>"]
    end
    
    subgraph "Stage 4: Backend Contract"
        LowerBackend["LowerToBackendContract Pass<br/>Validate and canonicalize"]
        Example4["Ensures:<br/>- All tensors are ValueTensorType<br/>- All shapes and dtypes known<br/>- Only backend-legal ops remain"]
    end
    
    subgraph "Output IR"
        BackendReady["Backend-Ready IR<br/>Guaranteed properties:<br/>- Value semantics only<br/>- Complete type information<br/>- Decomposed operations"]
    end
    
    RawTorch --> DecomposeComplex
    DecomposeComplex --> Example1
    Example1 --> MaxValueSem
    MaxValueSem --> Example2
    Example2 --> RefineTypes
    RefineTypes --> AbstractInterp
    AbstractInterp --> Example3
    Example3 --> LowerBackend
    LowerBackend --> Example4
    Example4 --> BackendReady
    
    style DecomposeComplex fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MaxValueSem fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RefineTypes fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LowerBackend fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram 3: Transformation Pipeline Stages**

### Stage 1: DecomposeComplexOps

The `DecomposeComplexOps` pass breaks down high-level PyTorch operations into simpler primitive operations that are easier for backends to handle. This pass implements hundreds of decomposition patterns.

Key decomposition categories:

**Matrix Operations:**
- `aten.matmul` decomposes to `aten.mm` (2D), `aten.bmm` (3D), or `aten.broadcast_to` + `aten.bmm` (with broadcasting)
- Decomposition logic considers tensor ranks and batch dimensions

**View Operations:**
- Complex reshape patterns decompose to sequences of `aten.view`, `aten.reshape`, or `aten.permute`
- Einsum operations decompose to combinations of transposes, reshapes, and matrix multiplies

**Statistical Operations:**
- `aten.var` decomposes to mean calculation, subtraction, squaring, and averaging
- `aten.softmax` decomposes to `aten.exp`, `aten.sum`, and `aten.div`

The pass uses pattern rewriting and implements complex logic for operations like einsum that require parsing equation strings and generating appropriate decompositions.

Sources: [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:1-50](), [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:183-396]() (einsum decomposition), [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:579-707]() (matmul decomposition)

### Stage 2: MaximizeValueSemantics

The `MaximizeValueSemantics` pass converts mutable tensor operations to immutable value-semantic operations. This is critical because:
1. All backends expect value semantics
2. Value semantics enable optimization (reordering, CSE, etc.)
3. MLIR's SSA form naturally represents value semantics

**Conversion strategy:**

```mermaid
graph LR
    subgraph "Mutation Pattern"
        T1["!torch.tensor"]
        InPlace["aten.relu_<br/>in-place mutation"]
        T2["!torch.tensor<br/>same reference"]
        
        T1 --> InPlace
        InPlace --> T2
    end
    
    subgraph "Value Semantic Pattern"
        V1["!torch.vtensor"]
        OutOfPlace["aten.relu<br/>pure function"]
        V2["!torch.vtensor<br/>new value"]
        
        V1 --> OutOfPlace
        OutOfPlace --> V2
    end
    
    subgraph "Conversion"
        Copy1["CopyToValueTensorOp"]
        Copy2["CopyToNonValueTensorOp"]
        
        T1 -.->|convert| Copy1
        Copy1 -.->|produces| V1
        V2 -.->|convert| Copy2
        Copy2 -.->|produces| T2
    end
```

**Diagram 4: Value Semantics Conversion**

The pass identifies operations with in-place variants (those with trailing underscore like `aten.add_`) and converts them to their out-of-place equivalents (`aten.add`). It inserts `CopyToValueTensorOp` and `CopyToNonValueTensorOp` at boundaries to maintain compatibility with remaining non-value-semantic code.

The pass operates within basic blocks and uses abstract interpretation to track which tensors can be safely converted to value semantics without changing program behavior.

Sources: [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:1-80](), [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:55-96]()

### Stage 3: RefineTypes and AbstractInterpLibrary

The `RefineTypes` pass propagates shape and dtype information throughout the program. It relies on the `AbstractInterpLibrary`, a large collection of shape inference functions.

**AbstractInterpLibrary structure:**

The library is auto-generated from Python definitions and compiled into MLIR bytecode that can be executed during compilation. It contains:
- Over 1000 shape inference functions
- Dtype inference functions  
- Functions organized by operation type

Example shape function structure from [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:50-115]():

```
func.func @aten.relu.shape(self: List[int]) -> List[int] {
  return self  // Shape unchanged
}

func.func @aten.sum.shape(self: List[int], dim: int, keepDim: bool) -> List[int] {
  // Complex logic to compute reduced shape
}
```

The `RefineTypes` pass:
1. Analyzes data flow through operations
2. Calls appropriate shape/dtype functions from AbstractInterpLibrary
3. Updates tensor types with refined information
4. Iterates until no more refinement is possible (fixed point)

Sources: [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:1-50](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-50]()

### Stage 4: LowerToBackendContract

The `LowerToBackendContract` pass validates that the IR meets all requirements for backend lowering and applies final canonicalizations. It enforces the "backend contract":

**Backend Contract Requirements:**

| Requirement | Check | Error Message |
|-------------|-------|---------------|
| No `NonValueTensorType` | All tensors must be `ValueTensorType` | "unsupported by backend contract: non-value tensor type" |
| Known tensor ranks | All `ValueTensorType` must have `hasSizes() == true` | "unsupported by backend contract: tensor with unknown rank" |
| Known dtypes | All `ValueTensorType` must have `hasDtype() == true` | "unsupported by backend contract: tensor with unknown dtype" |
| Legal operations | Only backend-legal ops remain | Operation-specific error |

The pass uses MLIR's `ConversionTarget` framework to mark decomposed operations as illegal, forcing them to be lowered. Backend-legal operations are specified via the `backendLegalOps` set, which backends can customize.

Sources: [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:29-150]()

---

## Backend Conversion Architecture

After the transformation pipeline, the IR is ready for conversion to target backend dialects. torch-mlir supports multiple backend targets, each with its own conversion patterns.

```mermaid
graph TB
    subgraph "Backend-Ready Torch IR"
        TorchOps["Torch Operations<br/>Value semantics<br/>Complete type info"]
    end
    
    subgraph "Linalg Backend Path"
        LinalgConv["TorchToLinalg Conversion"]
        LinalgDialect["Linalg Dialect<br/>linalg.generic<br/>linalg.matmul<br/>linalg.pooling"]
        LinalgFiles["Conversion files:<br/>- Linear.cpp<br/>- DataMovement.cpp<br/>- Pooling.cpp<br/>- Reduction.cpp"]
    end
    
    subgraph "TOSA Backend Path"
        TosaConv["TorchToTosa Conversion"]
        TosaDialect["TOSA Dialect<br/>tosa.conv2d<br/>tosa.matmul<br/>tosa.reshape"]
        TosaFiles["Conversion files:<br/>- TorchToTosa.cpp<br/>- TosaLegalizeUtils.cpp"]
    end
    
    subgraph "StableHLO Backend Path"
        StableHLOConv["TorchToStableHLO Conversion"]
        StableHLODialect["StableHLO Dialect<br/>stablehlo.dot_general<br/>stablehlo.reshape<br/>stablehlo.broadcast"]
        StableHLOFiles["Conversion files:<br/>- Basic.cpp<br/>- GatherScatter.cpp"]
    end
    
    subgraph "Arith Backend Path"
        ArithConv["TorchToArith Conversion"]
        ArithDialect["Arith Dialect<br/>arith.addi<br/>arith.mulf<br/>arith.cmpi"]
    end
    
    TorchOps --> LinalgConv
    TorchOps --> TosaConv
    TorchOps --> StableHLOConv
    TorchOps --> ArithConv
    
    LinalgConv --> LinalgDialect
    LinalgConv -.->|implemented in| LinalgFiles
    
    TosaConv --> TosaDialect
    TosaConv -.->|implemented in| TosaFiles
    
    StableHLOConv --> StableHLODialect
    StableHLOConv -.->|implemented in| StableHLOFiles
    
    ArithConv --> ArithDialect
    
    style LinalgDialect fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TosaDialect fill:#f9f9f9,stroke:#333,stroke-width:2px
    style StableHLODialect fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram 5: Backend Conversion Targets**

### Conversion Pass Structure

Each backend conversion is implemented as an MLIR pass that:
1. Defines a `TypeConverter` to map Torch types to backend types
2. Populates `RewritePatternSet` with operation-specific conversion patterns
3. Configures `ConversionTarget` to mark which operations are legal in the backend
4. Applies partial conversion using MLIR's dialect conversion framework

Example from [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:41-102]():

```cpp
class ConvertTorchToLinalg : public impl::ConvertTorchToLinalgBase<ConvertTorchToLinalg> {
  void runOnOperation() override {
    ConversionTarget target(*context);
    target.addLegalDialect<linalg::LinalgDialect, ...>();
    
    TypeConverter typeConverter;
    TorchConversion::setupBackendTypeConversion(target, typeConverter);
    
    RewritePatternSet patterns(context);
    torch_to_linalg::populateLinearPatternsAndLegality(typeConverter, patterns, target);
    torch_to_linalg::populateDataMovementPatternsAndLegality(typeConverter, patterns, target);
    // ... more pattern populations
    
    applyPartialConversion(getOperation(), target, std::move(patterns));
  }
};
```

Sources: [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:26-102]()

### Type Conversion

Backend conversions must convert Torch tensor types to the backend's native tensor representation:

**Linalg:** `!torch.vtensor<[3,4],f32>` → `tensor<3x4xf32>` (builtin MLIR tensor)

**TOSA:** `!torch.vtensor<[3,4],f32>` → `tensor<3x4xf32>` (builtin MLIR tensor)

**StableHLO:** `!torch.vtensor<[3,4],f32>` → `tensor<3x4xf32>` (builtin MLIR tensor)

The conversion uses `setupBackendTypeConversion` helper which:
- Converts `ValueTensorType` to builtin `RankedTensorType`
- Maps Torch dtypes to MLIR element types
- Handles optional types and other Torch-specific types

Sources: [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:66-68]()

### Operation Conversion Patterns

Each operation conversion is implemented as a `ConversionPattern` that matches a specific Torch operation and replaces it with equivalent backend operations.

Pattern categories in Linalg backend:

| Category | Operations | Source File |
|----------|-----------|-------------|
| Linear | `aten.mm`, `aten.conv2d`, `aten.matmul` | Linear.cpp |
| Data Movement | `aten.reshape`, `aten.slice`, `aten.cat` | DataMovement.cpp |
| Pooling | `aten.max_pool2d`, `aten.avg_pool2d` | Pooling.cpp |
| Reduction | `aten.sum`, `aten.mean`, `aten.max` | Reduction.cpp |
| Elementwise | `aten.add`, `aten.mul`, `aten.relu` | Uncategorized.cpp |

Example conversion pattern structure:
1. Match the Torch operation
2. Extract operands and attributes
3. Compute result types
4. Generate backend operations
5. Replace original operation with backend ops

Sources: [lib/Conversion/TorchToLinalg/Uncategorized.cpp:1-50](), File structure from provided file list

---

## Operation Generation System Details

The operation generation system is a critical piece of infrastructure that automatically generates the ~1500 operations in the Torch dialect from PyTorch's C++ operation registry.

```mermaid
graph TB
    subgraph "PyTorch Source"
        ATenOps["ATen Operator Registry<br/>C++ definitions<br/>native_functions.yaml"]
        JitRegistry["JIT Operator Registry<br/>Runtime registration"]
    end
    
    subgraph "Generator Script"
        TorchOdsGen["torch_ods_gen.py"]
        Registry["Registry Class<br/>Query PyTorch ops"]
        JitOperator["JitOperator Class<br/>Parse signatures"]
        TypeMapping["Type Mapping<br/>TORCH_TYPE_TO_ODS_TYPE"]
    end
    
    subgraph "Generated Artifacts"
        OpsTableGen["GeneratedTorchOps.td<br/>~1500 operation definitions"]
        ShapeFuncs["AbstractInterpLibrary.cpp<br/>Shape inference functions"]
    end
    
    subgraph "MLIR Build System"
        TableGenTool["mlir-tblgen tool"]
        CppOps["Generated C++ classes<br/>AtenReluOp, AtenMmOp, etc."]
    end
    
    ATenOps --> JitRegistry
    JitRegistry --> TorchOdsGen
    
    TorchOdsGen --> Registry
    Registry --> JitOperator
    JitOperator --> TypeMapping
    TypeMapping --> OpsTableGen
    
    TorchOdsGen --> ShapeFuncs
    
    OpsTableGen --> TableGenTool
    TableGenTool --> CppOps
    
    style TorchOdsGen fill:#f9f9f9,stroke:#333,stroke-width:2px
    style OpsTableGen fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ShapeFuncs fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Diagram 6: Operation Generation Pipeline**

### Type Mapping System

The generator maintains a mapping from PyTorch type strings to MLIR ODS type predicates defined in [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:19-60]():

```python
TORCH_TYPE_TO_ODS_TYPE = {
    "Tensor": "AnyTorchTensorType",
    "Tensor?": "AnyTorchOptionalTensorType",
    "int": "Torch_IntType",
    "int[]": "AnyTorchListOfTorchIntType",
    "float": "Torch_FloatType",
    "bool": "Torch_BoolType",
    "str": "Torch_StringType",
    # ... ~30 total mappings
}
```

For non-value tensor operations (those with trailing underscore), a separate mapping `TORCH_NON_VALUE_TYPE_TO_ODS_TYPE` is used.

The `get_ods_type()` function handles:
- Automatic upgrade of `Tensor` to `Tensor?` for results (PyTorch allows returning None)
- Special handling for dictionary types (generalized to `Dict` regardless of key/value types)
- Distinct types for value vs non-value tensors based on operation mutability

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:19-83]()

### Operation Emission

The `emit_op()` function generates TableGen operation definitions with:

**Standard components:**
- Operation name and C++ class name
- Summary documentation
- Input operands with types
- Output results with types
- Operation traits (computed from operation properties)

**Special handling:**
- Variadic operations use `Variadic<AnyTorchType>`
- Custom assembly format for most ops, custom printer/parser for complex ops
- Folder and canonicalizer hooks when applicable
- Verifier hooks for operations with constraints

**Trait deduction:**
The system automatically adds traits based on operation analysis:
- `HasValueSemantics` added for operations with value-semantic variants
- `ReadOnly` added for operations without side effects
- `AllowsTypeRefinement` added for all Torch operations

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:237-268]()

### AbstractInterpLibrary Generation

Parallel to operation definition, the system generates shape inference functions. The `abstract_interp_lib_gen.py` script generates MLIR functions that compute output shapes and dtypes given input shapes and attributes.

Shape function categories:

| Category | Example | Source Function |
|----------|---------|-----------------|
| Unary preservation | `aten.relu` | Returns input shape unchanged |
| Broadcasting | `aten.add` | Broadcasts shapes per PyTorch rules |
| Dimension reduction | `aten.sum` | Reduces specified dimensions |
| Reshape | `aten.view` | Computes new shape from size argument |
| Matrix multiplication | `aten.mm` | Combines dimensions per matmul rules |

The generated library is compiled to MLIR bytecode and linked into the compiler. During type refinement, the `RefineTypes` pass interprets these functions to propagate shape information.

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-100](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:1-50]()

---

## Summary

The torch-mlir architecture consists of several interconnected systems:

1. **Torch Dialect**: A comprehensive IR with ~1500 auto-generated operations representing the full PyTorch surface area

2. **Type System**: Distinguishes value-semantic tensors (`!torch.vtensor`) from mutable tensors (`!torch.tensor`), with support for gradual type refinement

3. **Transformation Pipeline**: Four-stage pipeline that decomposes operations, maximizes value semantics, refines types, and enforces the backend contract

4. **Backend Conversion**: Pluggable backend architecture supporting Linalg, TOSA, StableHLO, and other targets via pattern-based rewriting

5. **Operation Generation**: Automated system that generates operation definitions and shape functions from PyTorch's registry

This architecture enables torch-mlir to bridge PyTorch's dynamic execution model with MLIR's static compilation infrastructure, while maintaining correctness and providing multiple optimization and backend opportunities.

Sources: All diagrams from high-level architecture overview, all source files cited throughout document

---

