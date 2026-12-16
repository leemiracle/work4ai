# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/request_permissions.yml](.github/ISSUE_TEMPLATE/request_permissions.yml)
- [README.md](README.md)
- [build_tools/write_env_file.sh](build_tools/write_env_file.sh)
- [docs/adding_an_e2e_test.md](docs/adding_an_e2e_test.md)
- [docs/code_owners.md](docs/code_owners.md)
- [docs/development.md](docs/development.md)

</details>



## Purpose and Scope

This page provides a high-level introduction to the torch-mlir project, explaining its role in bridging PyTorch and the MLIR ecosystem, the structure of its compilation pipeline, and the major components that enable PyTorch model compilation to various hardware backends.

For detailed information about specific subsystems:
- For the Torch dialect's operations and type system, see [Architecture](#2)
- For importing models from PyTorch or ONNX, see [Frontend Systems](#3)
- For lowering to backend dialects, see [Conversion Pipelines](#4)
- For testing methodology, see [End-to-End Testing](#5)
- For building the project, see [Building and Deployment](#6)

## What is Torch-MLIR

The Torch-MLIR project provides first-class compiler support from the PyTorch ecosystem to the MLIR ecosystem. It serves as a crucial bridge that enables hardware vendors and compiler developers to leverage PyTorch models without implementing custom PyTorch frontends.

```mermaid
graph LR
    PyTorch["PyTorch Ecosystem<br/>(Models, Frameworks)"]
    TorchMLIR["torch-mlir<br/>Unifying Bridge"]
    MLIR["MLIR Ecosystem<br/>(Backends, Hardware)"]
    
    PyTorch --> TorchMLIR
    TorchMLIR --> MLIR
    
    subgraph "Key Benefits"
        B1["• Reusable PyTorch frontend"]
        B2["• Vendor-neutral IR"]
        B3["• Multiple backend targets"]
    end
```

**Sources:** [README.md:1-18]()

## High-Level System Architecture

The torch-mlir compilation pipeline consists of three major phases: frontend importers that accept PyTorch models in various formats, a central Torch dialect with optimization passes, and backend conversions to target-specific dialects.

### Overall Flow

```mermaid
graph TB
    subgraph Frontends["Entry Points"]
        FX["FxImporter<br/>torch.export.export()"]
        ONNX["ONNX Importer<br/>OnnxToTorch converter"]
        TS["TorchScript<br/>(legacy)"]
    end
    
    subgraph Core["Torch Dialect Core"]
        Ops["GeneratedTorchOps.td<br/>~1500 operations"]
        Decompose["DecomposeComplexOps pass<br/>aten.matmul → aten.mm/bmm"]
        MaxVal["MaximizeValueSemantics pass<br/>Remove mutations"]
        RefineTypes["RefineTypes pass<br/>Shape/dtype propagation"]
    end
    
    subgraph Backends["Backend Conversions"]
        Linalg["TorchToLinalg<br/>Data movement, pooling,<br/>linear ops"]
        TOSA["TorchToTOSA<br/>Hardware acceleration"]
        StableHLO["TorchToStableHLO<br/>XLA/JAX targets"]
    end
    
    FX --> Ops
    ONNX --> Ops
    TS --> Ops
    
    Ops --> Decompose
    Decompose --> MaxVal
    MaxVal --> RefineTypes
    
    RefineTypes --> Linalg
    RefineTypes --> TOSA
    RefineTypes --> StableHLO
    
    Linalg --> IREE["IREE Runtime"]
    Linalg --> Blade["Blade Compiler"]
    StableHLO --> XLA["XLA/JAX"]
```

**Sources:** Diagram 1 from provided high-level architecture, [README.md:16-17](), [README.md:59-62]()

### Component Details

| Component | Description | Key Files |
|-----------|-------------|-----------|
| **FX Importer** | Primary entry point using `torch.export` API | `python/torch_mlir/extras/fx_importer.py` |
| **ONNX Importer** | Converts ONNX models to Torch dialect | `python/torch_mlir/extras/onnx_importer.py` |
| **Torch Dialect** | Central IR with ~1500 generated operations | [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:1-20]() |
| **DecomposeComplexOps** | Breaks high-level ops into primitives | [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:1-35]() |
| **MaximizeValueSemantics** | Eliminates in-place mutations | `lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp` |
| **RefineTypes** | Propagates static shape and dtype information | `lib/Dialect/Torch/Transforms/RefineTypes.cpp` |
| **Backend Conversions** | Lower to Linalg, TOSA, StableHLO, Arith | [lib/Conversion/TorchToLinalg/Uncategorized.cpp:1-34]() |

**Sources:** [README.md:23-25](), Diagram 1 from high-level architecture

## The Torch Dialect

At the heart of torch-mlir is the Torch dialect, which represents PyTorch operations in MLIR. The dialect contains approximately 1500 operations that are automatically generated from PyTorch's operation registry.

### Operation Generation Process

```mermaid
graph LR
    Registry["PyTorch Op Registry<br/>~1500 operations"]
    Script["torch_ods_gen.py<br/>Python generator script"]
    TD["GeneratedTorchOps.td<br/>TableGen definitions"]
    Shapes["abstract_interp_lib_gen.py<br/>Shape functions"]
    ShapeLib["AbstractInterpLibrary.cpp<br/>Runtime shape inference"]
    
    Registry --> Script
    Script --> TD
    Registry --> Shapes
    Shapes --> ShapeLib
    
    TD --> Ops["C++ Op Classes<br/>AtenMmOp, AtenConv2dOp, etc."]
```

Each operation in the Torch dialect includes:
- **Type signatures** from PyTorch (e.g., `aten::mm : (Tensor, Tensor) -> (Tensor)`)
- **Trait annotations** (e.g., `HasValueSemantics`, `ReadOnly`, `AllowsTypeRefinement`)
- **Shape inference functions** for static shape propagation
- **Dtype inference functions** for type promotion rules

Example operation definition from [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:122-143]():

```
def Torch_AtenReluOp : Torch_Op<"aten.relu", [
    AllowsTypeRefinement,
    HasValueSemantics,
    ReadOnly
  ]>
```

**Sources:** [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:1-20](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:1-17](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:1-18]()

## Optimization Pipeline

The Torch dialect undergoes a series of transformations before reaching backend-specific conversions. This multi-stage optimization ensures that operations are progressively simplified and type information is maximized.

### Transformation Stages

```mermaid
graph TB
    Input["Raw Torch Dialect<br/>Complex ops, mutations,<br/>incomplete type info"]
    
    Stage1["DecomposeComplexOps<br/>aten.matmul → aten.mm/bmm<br/>aten.layer_norm → primitives"]
    
    Stage2["MaximizeValueSemantics<br/>!torch.tensor → !torch.vtensor<br/>Eliminate in-place ops"]
    
    Stage3["RefineTypes<br/>Propagate shapes & dtypes<br/>Static information flow"]
    
    Stage4["LowerToBackendContract<br/>Validate type completeness<br/>Ready for backend lowering"]
    
    Input --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    
    Stage4 --> Backend["Backend Conversions<br/>Linalg, TOSA, StableHLO"]
```

### Key Passes

1. **DecomposeComplexOps** ([lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp]()): Breaks down high-level operations into primitive operations that backends can more easily handle. For example, `aten.matmul` is decomposed into `aten.mm` (2D matrix multiply) or `aten.bmm` (batched matrix multiply) based on input ranks.

2. **MaximizeValueSemantics**: Converts mutable tensor types (`!torch.tensor`) to immutable value tensors (`!torch.vtensor`). This transformation is critical because all backend targets expect value semantics.

3. **RefineTypes**: Uses shape functions from [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp]() to propagate static shape and dtype information throughout the IR. This enables more efficient code generation in backend compilers.

4. **LowerToBackendContract** ([lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:1-32]()): Validates that all operations have complete type information (known ranks and dtypes) before backend lowering begins.

**Sources:** [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:1-35](), Diagram 2 from high-level architecture, [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:42-116]()

## Backend Targets

Torch-mlir supports multiple backend dialects, each optimized for different use cases and hardware targets. The three primary backends are Linalg (most comprehensive), TOSA (hardware-oriented), and StableHLO (XLA/JAX ecosystem).

### Backend Comparison

| Backend | Primary Use Case | Key Operations | Maturity |
|---------|------------------|----------------|----------|
| **Linalg** | CPU/GPU via IREE, generic tensor ops | Linear algebra, data movement, pooling, reductions | Most complete |
| **TOSA** | Neural network accelerators | Convolutions, quantized ops, basic arithmetic | Production-ready for inference |
| **StableHLO** | XLA/JAX integration | Gather/scatter, reductions, broadcasts | Growing coverage |
| **Arith** | Scalar operations | Arithmetic, comparisons, casts | Helper dialect |

### Conversion Architecture

```mermaid
graph TB
    Torch["Torch Dialect<br/>Value-semantic tensors<br/>Complete type info"]
    
    subgraph LinalgConv["Torch → Linalg"]
        L1["Linear.cpp<br/>Convolutions, matmul"]
        L2["DataMovement.cpp<br/>Reshape, slice, concat"]
        L3["Pooling.cpp<br/>Max/avg pooling"]
        L4["Reduction.cpp<br/>Sum, mean, max"]
    end
    
    subgraph TOSAConv["Torch → TOSA"]
        T1["TorchToTosa.cpp<br/>Elementwise, conv"]
        T2["TosaLegalizeUtils.cpp<br/>Rescale, cast helpers"]
    end
    
    subgraph HLOConv["Torch → StableHLO"]
        H1["Basic.cpp<br/>Core operations"]
        H2["GatherScatter.cpp<br/>Index operations"]
    end
    
    Torch --> LinalgConv
    Torch --> TOSAConv
    Torch --> HLOConv
    
    LinalgConv --> LinalgOut["linalg.generic<br/>linalg.matmul<br/>linalg.pooling"]
    TOSAConv --> TOSAOut["tosa.conv2d<br/>tosa.rescale<br/>tosa.add"]
    HLOConv --> HLOOut["stablehlo.dot_general<br/>stablehlo.reduce<br/>stablehlo.gather"]
```

**Sources:** Diagram 2 from high-level architecture, [lib/Conversion/TorchToLinalg/Uncategorized.cpp:1-34]()

## Testing Infrastructure

Torch-mlir includes a comprehensive end-to-end testing framework that validates the entire compilation pipeline across multiple backends. The test suite uses expected failure sets (xfail sets) to track known issues for each backend configuration.

### Test Organization

The test infrastructure is built around Python test cases that are executed across different backend configurations:

```mermaid
graph TB
    TestDef["Test Definition<br/>@register_test_case<br/>@annotate_args"]
    
    subgraph TestSuites["Test Suites"]
        Basic["basic.py<br/>Core operations"]
        Elementwise["elementwise.py<br/>Unary/binary ops"]
        Conv["conv.py<br/>Convolutions"]
    end
    
    Export["Export to Torch IR<br/>FxImporter or TorchScript"]
    
    subgraph Backends["Backend Execution"]
        LinalgBackend["Linalg Backend<br/>LINALG_XFAIL_SET"]
        TOSABackend["TOSA Backend<br/>TOSA_XFAIL_SET"]
        HLOBackend["StableHLO Backend<br/>STABLEHLO_XFAIL_SET"]
    end
    
    Compare["Compare Results<br/>vs PyTorch native"]
    
    TestDef --> TestSuites
    TestSuites --> Export
    Export --> Backends
    Backends --> Compare
```

### XFail Management

The [projects/pt1/e2e_testing/xfail_sets.py]() file maintains sets of expected failures for each backend:

- **LINALG_XFAIL_SET** ([projects/pt1/e2e_testing/xfail_sets.py:18-46]()): Tests that fail for the Linalg backend
- **TOSA_XFAIL_SET**: Tests that fail for the TOSA backend  
- **STABLEHLO_XFAIL_SET**: Tests that fail for the StableHLO backend
- **FX_IMPORTER_XFAIL_SET** ([projects/pt1/e2e_testing/xfail_sets.py:406-527]()): Tests that fail for the FX importer path

The xfail sets also include version-aware logic to handle differences across PyTorch versions ([projects/pt1/e2e_testing/xfail_sets.py:48-60]()).

**Sources:** [projects/pt1/e2e_testing/xfail_sets.py:1-16](), Diagram 3 from high-level architecture, [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py:1-11](), [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:1-11]()

## Type System

The Torch dialect uses a sophisticated type system that distinguishes between value-semantic and non-value-semantic tensors, enabling safe transformations and optimizations.

### Core Type Hierarchy

```mermaid
graph TB
    Base["BaseTensorType<br/>Abstract base for all tensors"]
    
    ValueT["ValueTensorType<br/>!torch.vtensor<[sizes], dtype><br/>Immutable, SSA values"]
    
    NonValueT["NonValueTensorType<br/>!torch.tensor<[sizes], dtype><br/>Mutable references"]
    
    Scalars["Scalar Types<br/>!torch.int, !torch.float<br/>!torch.bool"]
    
    Containers["Container Types<br/>!torch.list<T><br/>!torch.optional<T>"]
    
    Base --> ValueT
    Base --> NonValueT
    
    Convert["copy.to_vtensor<br/>Conversion operation"]
    MaxSem["MaximizeValueSemantics pass<br/>Eliminate mutations"]
    
    NonValueT --> Convert
    Convert --> ValueT
    NonValueT --> MaxSem
    MaxSem --> ValueT
```

### Value Semantics Transformation

The distinction between mutable and immutable tensors is fundamental to torch-mlir's design. Backend compilers universally expect value semantics, so the MaximizeValueSemantics pass transforms all mutable tensor operations into equivalent immutable operations.

Example transformation:
- Input: `torch.aten.relu_(%arg0)` with type `!torch.tensor<[3,4],f32>` (in-place ReLU)
- Output: `torch.aten.relu(%arg0)` with type `!torch.vtensor<[3,4],f32>` (functional ReLU)

**Sources:** Diagram 6 from high-level architecture, [lib/Dialect/Torch/IR/TorchOps.cpp:96-117](), [include/torch-mlir/Dialect/Torch/Utils/Utils.h:1-47]()

## Build System and Tooling

Torch-mlir uses CMake as its primary build system, with support for both in-tree (building LLVM/MLIR from source) and out-of-tree (using pre-built LLVM/MLIR) configurations.

### Build Tools

| Tool | Purpose | Location |
|------|---------|----------|
| **torch-mlir-opt** | Pass runner for testing transformations | `tools/torch-mlir-opt` |
| **update_torch_ods.sh** | Regenerates operation definitions | `build_tools/update_torch_ods.sh` |
| **update_abstract_interp_lib.sh** | Regenerates shape functions | `build_tools/update_abstract_interp_lib.sh` |
| **Python packages** | Runtime APIs for model import | `python/torch_mlir` |

### Key Dependencies

The project has several critical dependencies that must be synchronized:

- **LLVM/MLIR**: Tracked as a git submodule at `externals/llvm-project`
- **StableHLO**: Tracked as a git submodule at `externals/stablehlo`  
- **PyTorch**: Pinned versions in `pytorch-requirements.txt` and `pytorch-version.txt`
- **TorchVision**: Pinned in `torchvision-requirements.txt`

The RollPyTorch GitHub Actions workflow automatically tests against PyTorch nightly builds to catch breaking changes early.

**Sources:** [README.md:83-93](), Diagram 4 from high-level architecture

## Downstream Integrations

Several production systems use torch-mlir as their PyTorch frontend:

- **IREE** ([README.md:61](https://github.com/iree-org/iree)): ML compiler targeting CPUs, GPUs, and accelerators
- **Blade** ([README.md:62](https://github.com/alibaba/BladeDISC)): Alibaba's deep learning compiler

These integrations demonstrate torch-mlir's role as a reusable PyTorch frontend that allows hardware vendors to focus on their target-specific optimizations rather than re-implementing PyTorch support.

**Sources:** [README.md:59-62]()

---

# Page: Architecture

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

# Page: Torch Dialect and Operations

# Torch Dialect and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [include/torch-mlir/Dialect/Torch/IR/TorchOps.td](include/torch-mlir/Dialect/Torch/IR/TorchOps.td)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/AdjustCallingConventions.cpp](lib/Dialect/Torch/Transforms/AdjustCallingConventions.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [lib/Dialect/Torch/Transforms/RecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/RecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/ReduceOpVariants.cpp](lib/Dialect/Torch/Transforms/ReduceOpVariants.cpp)
- [lib/Dialect/Torch/Transforms/RefinePublicReturn.cpp](lib/Dialect/Torch/Transforms/RefinePublicReturn.cpp)
- [lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp](lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp)
- [projects/pt1/e2e_testing/xfail_sets.py](projects/pt1/e2e_testing/xfail_sets.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py)
- [test/Dialect/Torch/adjust-calling-conventions.mlir](test/Dialect/Torch/adjust-calling-conventions.mlir)
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)
- [test/Dialect/Torch/reduce-op-variants.mlir](test/Dialect/Torch/reduce-op-variants.mlir)
- [test/Dialect/Torch/refine-public-return.mlir](test/Dialect/Torch/refine-public-return.mlir)
- [test/Dialect/TorchConversion/func-backend-type-conversion.mlir](test/Dialect/TorchConversion/func-backend-type-conversion.mlir)
- [test/Dialect/TorchConversion/verify-linalg-on-tensors-backend-contract.mlir](test/Dialect/TorchConversion/verify-linalg-on-tensors-backend-contract.mlir)

</details>



The Torch dialect is the central IR representation in torch-mlir, containing approximately 1500 operations automatically generated from PyTorch's operator registry. This dialect serves as the unifying intermediate representation that all frontend importers (FX, ONNX, TorchScript) target, and from which all backend conversions originate. The dialect includes comprehensive type definitions, operation traits, and shape inference capabilities that preserve PyTorch's dynamic semantics while enabling static optimization.

## Torch Dialect Architecture

The Torch dialect consists of multiple layers of functionality that work together to represent and transform PyTorch operations:

```mermaid
graph TD
    PyTorchRegistry["PyTorch Operator Registry<br/>~1500 operators"] --> Generation["Operation Generation"]
    
    subgraph Generation["Operation Generation System"]
        OdsGen["torch_ods_gen.py<br/>Generates TableGen"]
        AbstractGen["abstract_interp_lib_gen.py<br/>Generates shape functions"]
    end
    
    OdsGen --> GeneratedOps["GeneratedTorchOps.td<br/>Operation definitions"]
    AbstractGen --> AbstractLib["AbstractInterpLibrary.cpp<br/>Shape/dtype inference"]
    
    GeneratedOps --> TorchDialect["Torch Dialect Runtime"]
    AbstractLib --> TorchDialect
    
    subgraph TorchDialect["Torch Dialect Components"]
        TorchOps["Torch Operations<br/>(AtenReluOp, AtenAddOp, etc.)"]
        TorchTypes["Torch Types<br/>(ValueTensorType, NonValueTensorType)"]
        TorchTraits["Operation Traits<br/>(HasValueSemantics, ReadOnly)"]
    end
    
    TorchDialect --> Transformations["Transformation Passes"]
    
    subgraph Transformations["Transformation Pipeline"]
        DecomposeOps["DecomposeComplexOps<br/>~259 importance"]
        RefineTypes["RefineTypes<br/>Propagate shapes/dtypes"]
        MaxValue["MaximizeValueSemantics<br/>Remove mutations"]
    end
```

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:1-20](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:1-20](), [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:1-30](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:1-20]()

## Operation Definition Generation

The Torch dialect's ~1500 operations are automatically generated from PyTorch's operator registry using a two-stage generation process: TableGen ODS generation for operation structure, and shape function generation for type inference.

### TableGen Generation via torch_ods_gen.py

The `torch_ods_gen.py` script queries PyTorch's operator registry and generates TableGen ODS (Operation Definition Specification) files:

Diagram: **torch_ods_gen.py Generation Pipeline**
```mermaid
graph LR
    Registry["PyTorch Operator Registry<br/>~1500 ops"] --> Query["torch_ods_gen.py<br/>Query & Parse"]
    Query --> MapTypes["Map PyTorch Types<br/>to MLIR Types"]
    MapTypes --> GenTraits["Determine Operation<br/>Traits"]
    GenTraits --> EmitODS["Emit TableGen ODS"]
    
    EmitODS --> GeneratedFile["GeneratedTorchOps.td"]
    GeneratedFile --> TableGen["MLIR TableGen"]
    TableGen --> CppClasses["C++ Operation Classes<br/>(AtenReluOp, AtenAddTensorOp, etc.)"]
```

The generator uses predefined type mappings to convert PyTorch type annotations to MLIR ODS type constraints:

| PyTorch Type | ODS Type | MLIR C++ Type |
|--------------|----------|---------------|
| `Tensor` | `AnyTorchTensorType` | `BaseTensorType` |
| `Tensor?` | `AnyTorchOptionalTensorType` | `OptionalType` containing tensor |
| `Tensor[]` | `AnyTorchListOfTensorType` | `ListType` containing tensors |
| `Scalar` | `AnyTorchScalarType` | `IntType`, `FloatType`, or tensor |
| `int` | `Torch_IntType` | `IntType` |
| `int[]` | `AnyTorchListOfTorchIntType` | `ListType` containing `IntType` |
| `bool` | `Torch_BoolType` | `BoolType` |
| `float` | `Torch_FloatType` | `FloatType` |
| `str` | `Torch_StringType` | `StringType` |
| `Device` | `Torch_DeviceType` | `DeviceType` |
| `Generator?` | `AnyTorchOptionalGeneratorType` | Optional `GeneratorType` |

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:19-83](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:126-234]()

### Generated Operation Structure

Each generated operation in `GeneratedTorchOps.td` includes comprehensive metadata and behavior specifications:

Diagram: **Generated Operation Components**
```mermaid
graph TD
    PyTorchOp["PyTorch Operation<br/>e.g., aten::relu"] --> ParseSignature["Parse Signature"]
    ParseSignature --> OpName["Operation Name<br/>Torch_AtenReluOp"]
    ParseSignature --> Arguments["Arguments Definition<br/>inputs + attributes"]
    ParseSignature --> Results["Results Definition<br/>output types"]
    ParseSignature --> DeduceTraits["Deduce Traits"]
    
    DeduceTraits --> HasValueSemantics["HasValueSemantics<br/>(if no mutations)"]
    DeduceTraits --> ReadOnly["ReadOnly<br/>(if no side effects)"]
    DeduceTraits --> AllowsTypeRefinement["AllowsTypeRefinement<br/>(always for Torch ops)"]
    
    OpName --> ODSDefinition["TableGen ODS Definition"]
    Arguments --> ODSDefinition
    Results --> ODSDefinition
    HasValueSemantics --> ODSDefinition
    ReadOnly --> ODSDefinition
    AllowsTypeRefinement --> ODSDefinition
    
    ODSDefinition --> GeneratedOp["Generated C++ Class<br/>e.g., AtenReluOp"]
```

Example generated operation definition for `aten.relu`:

```tablegen
def Torch_AtenReluOp : Torch_Op<"aten.relu", [
    AllowsTypeRefinement,
    HasValueSemantics,
    ReadOnly
  ]> {
  let summary = "Generated op for `aten::relu : (Tensor) -> (Tensor)`";
  let arguments = (ins
    AnyTorchTensorType:$self
  );
  let results = (outs
    AnyTorchOptionalTensorType:$result
  );
  let hasCustomAssemblyFormat = 1;
  let extraClassDefinition = [{...}];
}
```

The key operation traits determine behavior:
- **AllowsTypeRefinement**: All Torch operations support type refinement for gradual typing
- **HasValueSemantics**: Operation produces new values without mutating inputs (e.g., `aten.relu`)
- **IsTrailingUnderscoreInplaceVariant**: In-place variant that mutates operands (e.g., `aten.relu_`)
- **ReadOnly**: No observable side effects beyond return value

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:22-69](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:126-268](), [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:122-165]()

## Operation Categories and Decomposition

The Torch dialect's ~1500 operations span the full PyTorch API surface, but many complex operations are systematically decomposed into simpler primitives during the compilation pipeline.

### Major Operation Categories

The Torch dialect operations span PyTorch's comprehensive API surface:

| Category | Example Operations | Count (Approx) | Notes |
|----------|-------------------|----------------|-------|
| **Elementwise Unary** | `aten.relu`, `aten.tanh`, `aten.sigmoid`, `aten.exp`, `aten.sin` | ~80 | Include activation functions, math functions |
| **Elementwise Binary** | `aten.add.Tensor`, `aten.mul.Tensor`, `aten.div.Tensor` | ~50 | Broadcasting semantics, type promotion |
| **Linear Algebra** | `aten.mm`, `aten.bmm`, `aten.matmul`, `aten.addmm` | ~30 | Matrix operations and variants |
| **Convolution** | `aten.conv2d`, `aten.conv_transpose2d` | ~20 | Multiple dimensions and grouped variants |
| **Pooling** | `aten.max_pool2d`, `aten.avg_pool2d`, `aten.adaptive_avg_pool2d` | ~25 | Various pooling strategies |
| **Normalization** | `aten.batch_norm`, `aten.layer_norm`, `aten.group_norm` | ~15 | Training and inference modes |
| **Reduction** | `aten.sum`, `aten.mean`, `aten.max.dim`, `aten.argmax` | ~40 | Various reduction operations |
| **Indexing/Slicing** | `aten.select`, `aten.slice`, `aten.index_select`, `aten.gather` | ~35 | Complex indexing patterns |
| **Shape Operations** | `aten.view`, `aten.reshape`, `aten.transpose`, `aten.permute` | ~40 | Shape manipulation |
| **Tensor Creation** | `aten.zeros`, `aten.ones`, `aten.arange`, `aten.full` | ~25 | Initialization operations |
| **Quantization** | `aten.quantize_per_tensor`, `aten.dequantize` | ~30 | Quantized operation variants |
| **Other** | Loss functions, RNN ops, sparse ops, etc. | ~1110 | Remaining PyTorch API surface |

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:1-100](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:298-600]()

### Decomposition System

The `DecomposeComplexOps` pass systematically breaks down high-level operations into combinations of primitive operations:

Diagram: **Operation Decomposition Pipeline**
```mermaid
graph TD
    HighLevelOp["High-Level Operation<br/>(e.g., aten.softmax)"] --> DecomposePass["DecomposeComplexOps Pass"]
    
    DecomposePass --> Pattern1["Pattern Matching"]
    Pattern1 --> CheckApplicable["Check Decomposition<br/>Applicability"]
    CheckApplicable --> CreatePrimitives["Create Primitive<br/>Operations"]
    CreatePrimitives --> ReplaceOp["Replace Original<br/>Operation"]
    
    subgraph PrimitiveOps["Primitive Operations"]
        AtenExp["aten.exp"]
        AtenSum["aten.sum"]
        AtenDiv["aten.div"]
        AtenSub["aten.sub"]
        AtenMul["aten.mul"]
    end
    
    CreatePrimitives --> PrimitiveOps
```

Key decomposition examples:

**`aten.softmax` decomposition:**
```
softmax(x, dim) = exp(x) / sum(exp(x), dim, keepdim=True)
```

**`aten.layer_norm` decomposition:**
```
layer_norm(x) = (x - mean(x)) / sqrt(var(x) + eps) * weight + bias
```

**`aten.gelu` decomposition:**
```
gelu(x) = 0.5 * x * (1 + tanh(sqrt(2/π) * (x + 0.044715 * x^3)))
```

Sources: [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:86-170](), [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:600-750]()

### Decomposition Helper Functions

The `DecomposeComplexOps.cpp` file provides utility functions for common decomposition patterns:

Diagram: **Decomposition Helper Functions**
```mermaid
graph TD
    Helpers["Decomposition Helpers"] --> Reduction["Reduction Helpers"]
    Helpers --> Comparison["Comparison Helpers"]
    Helpers --> Math["Math Helpers"]
    
    Reduction --> createSumAlongDimension["createSumAlongDimension<br/>Sum reduction with keepDim"]
    Reduction --> createMaxAlongDimension["createMaxAlongDimension<br/>Max reduction with keepDim"]
    Reduction --> createMinAlongDimension["createMinAlongDimension<br/>Min reduction with keepDim"]
    
    Comparison --> createGreaterThan["createGreaterThan<br/>Handles int/float types"]
    Comparison --> createEqual["createEqual<br/>Element comparison"]
    Comparison --> createLessThan["createLessThan<br/>Signed/unsigned aware"]
    
    Math --> buildNormalCdf["buildNormalCdf<br/>Normal CDF computation"]
    Math --> createTensorSub["createTensorSub<br/>Tensor subtraction"]
    Math --> computeReductionType["computeReductionType<br/>Output shape calculation"]
```

These helpers encapsulate common operation sequences used across multiple decomposition patterns, ensuring consistency and reducing code duplication.

Sources: [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:82-170](), [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:36-48]()

## Shape and Dtype Inference

To enable static optimization, the Torch dialect includes comprehensive shape and dtype inference capabilities implemented through the abstract interpretation library.

### AbstractInterpLibrary Generation

The `abstract_interp_lib_gen.py` script generates shape and dtype transfer functions:

Diagram: **Abstract Interpretation Library**
```mermaid
graph TD
    PyTorchShapes["PyTorch Shape Functions"] --> Generator["abstract_interp_lib_gen.py"]
    CustomShapes["Custom Shape Functions"] --> Generator
    DtypeRules["Dtype Promotion Rules"] --> Generator
    
    Generator --> ShapeFunctions["Shape Functions<br/>(MLIR functions)"]
    Generator --> DtypeFunctions["Dtype Functions<br/>(C++ functions)"]
    
    ShapeFunctions --> AbstractLib["AbstractInterpLibrary.cpp<br/>~179 importance"]
    DtypeFunctions --> AbstractLib
    
    AbstractLib --> RefineTypes["RefineTypes Pass<br/>Propagate type info"]
    RefineTypes --> StaticInfo["Statically Known<br/>Shapes & Dtypes"]
```

### Shape Function Implementation

Shape inference functions are generated as MLIR functions embedded in the AbstractInterpLibrary:

```mlir
// Example: Unary operation preserves input shape
func.func @__torch__.torch.jit._shape_functions.unary(%arg0: !torch.list<int>) 
    -> !torch.list<int> {
  %0 = torch.prim.ListConstruct : () -> !torch.list<int>
  %1 = torch.aten.len.t %arg0 : !torch.list<int> -> !torch.int
  torch.prim.Loop %1, %true, init() {
  ^bb0(%arg1: !torch.int):
    %2 = torch.aten.__getitem__.t %arg0, %arg1 : !torch.list<int>, !torch.int -> !torch.int
    %3 = torch.aten.append.t %0, %2 : !torch.list<int>, !torch.int -> !torch.list<int>
    torch.prim.Loop.condition %true, iter()
  } : (!torch.int, !torch.bool) -> ()
  return %0 : !torch.list<int>
}

// Example: Reduction operation reduces specified dimension
func.func @__torch__.torch.jit._shape_functions.sum_dim_IntList(
    %arg0: !torch.list<int>, %arg1: !torch.list<int>, %arg2: !torch.bool) 
    -> !torch.list<int> {
  // Complex logic to compute output shape based on reduction dims
}
```

The shape library includes functions for:
- **Identity operations**: Unary ops like `aten.relu`, `aten.exp`
- **Broadcasting operations**: Binary ops following PyTorch broadcasting rules
- **Reduction operations**: Operations that reduce tensor dimensions
- **Reshaping operations**: Operations that explicitly change shapes
- **Pooling operations**: Pooling with various kernel/stride configurations
- **Convolution operations**: Convolution output shape calculation

Sources: [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:26-115](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:82-240]()

### Dtype Inference and Type Promotion

Dtype inference implements PyTorch's type promotion rules through generated C++ functions:

Diagram: **Type Promotion System**
```mermaid
graph TD
    Op["Operation with<br/>Multiple Inputs"] --> GetDtypes["Extract Input Dtypes"]
    GetDtypes --> CategoryCheck["Categorize Types"]
    
    CategoryCheck --> IntCategory["Integer Category<br/>(int8, int16, int32, int64, bool)"]
    CategoryCheck --> FloatCategory["Float Category<br/>(float16, float32, float64, bfloat16)"]
    CategoryCheck --> ComplexCategory["Complex Category<br/>(complex64, complex128)"]
    
    IntCategory --> Promote["Type Promotion Rules"]
    FloatCategory --> Promote
    ComplexCategory --> Promote
    
    Promote --> OutputDtype["Output Dtype"]
    
    subgraph PromotionRules["Promotion Rules"]
        Rule1["Integer + Integer → Wider Integer"]
        Rule2["Integer + Float → Float"]
        Rule3["Float + Complex → Complex"]
        Rule4["Type Priority: Complex > Float > Integer"]
    end
    
    Promote --> PromotionRules
```

Key dtype promotion examples:
- `int32` + `int64` → `int64` (wider integer)
- `int32` + `float32` → `float32` (integer promotes to float)
- `float32` + `float64` → `float64` (wider float)
- `float32` + `complex64` → `complex64` (float promotes to complex)
- `bool` + `int8` → `int8` (bool is lowest priority integer)

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/library_generator.py:1-50](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:15-16]()

## Operation Traits and Properties

Torch dialect operations use MLIR's trait system to express behavioral properties that enable optimization and validation.

### Core Operation Traits

The Torch dialect uses several key traits to express operation semantics:

| Trait | Meaning | Example Operations | Implications |
|-------|---------|-------------------|--------------|
| **AllowsTypeRefinement** | Supports gradual type refinement | All Torch operations | Enables progressive shape/dtype inference |
| **HasValueSemantics** | Produces new values, no mutations | `aten.relu`, `aten.add.Tensor` | Can be freely reordered, CSE applies |
| **ReadOnly** | No observable side effects | Most math operations | Can be eliminated if result unused |
| **IsTrailingUnderscoreInplaceVariant** | In-place mutation variant | `aten.relu_`, `aten.add_` | Must preserve aliasing, limited optimization |

Diagram: **Operation Trait Hierarchy**
```mermaid
graph TD
    TorchOp["Torch Operation"] --> AllowsTypeRefinement["AllowsTypeRefinement<br/>(All ops)"]
    
    AllowsTypeRefinement --> ValueSemantics["HasValueSemantics"]
    AllowsTypeRefinement --> InPlace["IsTrailingUnderscoreInplaceVariant"]
    
    ValueSemantics --> ReadOnly["ReadOnly<br/>(No side effects)"]
    ValueSemantics --> NotReadOnly["Not ReadOnly<br/>(Side effects)"]
    
    ReadOnly --> Example1["aten.relu<br/>aten.add.Tensor<br/>aten.mm"]
    NotReadOnly --> Example2["aten.copy_<br/>(on vtensor)"]
    InPlace --> Example3["aten.relu_<br/>aten.add_<br/>(on !torch.tensor)"]
```

The trait system enables key optimizations:
- **Common Subexpression Elimination (CSE)**: Applies to `HasValueSemantics` + `ReadOnly` operations
- **Dead Code Elimination (DCE)**: Applies to `ReadOnly` operations with unused results
- **Value Semantics Maximization**: Converts in-place ops to value-semantic equivalents where possible

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:22-69](), [lib/Dialect/Torch/IR/TorchOps.cpp:119-142]()

### Type Refinement

The `AllowsTypeRefinement` trait enables progressive type information refinement:

Diagram: **Type Refinement Flow**
```mermaid
graph LR
    UnknownType["!torch.vtensor<*,f32><br/>(unknown shape)"] --> Inference["Shape Inference"]
    Inference --> PartialType["!torch.vtensor<[?,?],f32><br/>(known rank)"]
    PartialType --> MoreInference["Further Inference"]
    MoreInference --> ConcreteType["!torch.vtensor<[3,4],f32><br/>(fully static)"]
    
    subgraph Passes["Relevant Passes"]
        RefineTypesPass["RefineTypes<br/>Propagate known info"]
        RefinePublicReturnPass["RefinePublicReturn<br/>Refine function returns"]
    end
    
    Inference --> RefineTypesPass
    MoreInference --> RefineTypesPass
    MoreInference --> RefinePublicReturnPass
```

Type refinement is critical for backend lowering, as backends require statically known ranks and dtypes.

Sources: [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:42-117](), [lib/Dialect/Torch/IR/TorchOps.cpp:54-94]()

## Integration with the Overall System

The operator definition and lowering system forms the central processing infrastructure that connects PyTorch frontend imports with backend compilation targets.

### System Integration Flow

```mermaid
graph TB
    PyTorchModels["PyTorch Models"] --> Frontend
    ONNXModels["ONNX Models"] --> Frontend
    
    subgraph Frontend["Frontend Import Systems"]
        FxImporter["FxImporter"]
        OnnxImporter["OnnxImporter"] 
        JitIrImporter["JitIrImporter"]
    end
    
    Frontend --> RawTorchIR["Raw Torch IR"]
    
    subgraph OperatorSystem["Operator Definition & Lowering System"]
        GeneratedOps["Generated Operations<br>(torch_ods_gen.py)"]
        AbstractInterp["Shape/Dtype Inference<br>(abstract_interp_lib_gen.py)"]
        DecomposeComplex["Complex Op Decomposition<br>(DecomposeComplexOps)"]
        BackendContract["Backend Contract<br>(LowerToBackendContract)"]
    end
    
    RawTorchIR --> GeneratedOps
    GeneratedOps --> AbstractInterp
    AbstractInterp --> DecomposeComplex  
    DecomposeComplex --> BackendContract
    
    BackendContract --> BackendDialects
    
    subgraph BackendDialects["Backend Compilation"]
        TorchToLinalg["TorchToLinalg"]
        TorchToTosa["TorchToTosa"]
        TorchToStablehlo["TorchToStablehlo"]
    end
    
    BackendDialects --> CodeGeneration["Code Generation & Execution"]
```

### Code Entity Relationships

The system connects high-level PyTorch concepts to specific MLIR code entities:

| PyTorch Concept | Generated Artifact | Runtime Component |
|-----------------|-------------------|-------------------|
| `torch.nn.functional.relu` | `Torch_AtenReluOp` in `GeneratedTorchOps.td` | `AtenReluOp::fold()` in `TorchOps.cpp` |
| Tensor shape `[3,4]` | `!torch.vtensor<[3,4],f32>` | `AbstractInterpLibrary` shape function |
| `aten.softmax` operation | Decomposition pattern | `createSumAlongDimension()` helper |
| Backend contract | `satisfiesBackendContract()` | `LowerToBackendContractPass::runOnOperation()` |

Sources: [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:22-45](), [lib/Dialect/Torch/IR/TorchOps.cpp:1-30](), [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:260-285]()

## Benefits and Trade-offs

### Benefits of the Backend Contract

1. **Simplifies backend converters**: Backends only need to handle a smaller, well-defined subset of the Torch dialect
2. **Clear responsibility boundary**: Frontend handles dynamic aspects like shape inference and dtype promotion
3. **Modular development**: New backends can be added without reworking the PyTorch import path
4. **Better diagnostics**: Clear error messages when IR doesn't meet contract requirements
5. **Easier testing**: Backends can test against a stable interface

### Trade-offs

1. **Additional passes required**: More transformation passes are needed before backend lowering
2. **Potentially less dynamic**: Some dynamic features of PyTorch must be resolved earlier in the pipeline
3. **XFAILs in tests**: Some test cases fail because they don't meet backend contract requirements

## Common Issues and Solutions

When working with the Backend Contract, you might encounter these common issues:

1. **"unsupported by backend contract: non-value tensor type"**
   - The IR contains non-value tensors
   - Solution: Ensure the `MaximizeValueSemantics` pass runs before lowering to backend contract

2. **"unsupported by backend contract: tensor with unknown rank"**
   - A tensor doesn't have a known rank
   - Solution: Add shape transfer functions in `abstract_interp_lib_gen.py` or add explicit shape annotations

3. **"unsupported by backend contract: tensor with unknown dtype"**
   - A tensor doesn't have a known dtype
   - Solution: Add dtype transfer functions in `abstract_interp_lib_gen.py` or add explicit dtype annotations

Sources: [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:55-111](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-20]()

## Summary

The Backend Contract is a critical component of the Torch-MLIR system, establishing clear requirements for IR before backend lowering. It ensures that tensors have value semantics, known ranks, known dtypes, and that complex operations are decomposed into primitives. This normalization simplifies backend converter implementations and creates a clear separation of responsibilities between frontend and backend compilation phases.

---

# Page: Type System and Value Semantics

# Type System and Value Semantics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir-c/TorchTypes.h](include/torch-mlir-c/TorchTypes.h)
- [include/torch-mlir/Dialect/Torch/IR/TorchOps.td](include/torch-mlir/Dialect/Torch/IR/TorchOps.td)
- [include/torch-mlir/Dialect/Torch/IR/TorchTypes.td](include/torch-mlir/Dialect/Torch/IR/TorchTypes.td)
- [include/torch-mlir/Dialect/Torch/Utils/Utils.h](include/torch-mlir/Dialect/Torch/Utils/Utils.h)
- [lib/CAPI/TorchTypes.cpp](lib/CAPI/TorchTypes.cpp)
- [lib/Dialect/Torch/IR/TorchTypes.cpp](lib/Dialect/Torch/IR/TorchTypes.cpp)
- [lib/Dialect/Torch/Transforms/AdjustCallingConventions.cpp](lib/Dialect/Torch/Transforms/AdjustCallingConventions.cpp)
- [lib/Dialect/Torch/Transforms/GlobalizeObjectGraph.cpp](lib/Dialect/Torch/Transforms/GlobalizeObjectGraph.cpp)
- [lib/Dialect/Torch/Transforms/ReduceOpVariants.cpp](lib/Dialect/Torch/Transforms/ReduceOpVariants.cpp)
- [lib/Dialect/Torch/Transforms/RefinePublicReturn.cpp](lib/Dialect/Torch/Transforms/RefinePublicReturn.cpp)
- [lib/Dialect/Torch/Utils/Utils.cpp](lib/Dialect/Torch/Utils/Utils.cpp)
- [lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp](lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp)
- [test/Dialect/Torch/adjust-calling-conventions.mlir](test/Dialect/Torch/adjust-calling-conventions.mlir)
- [test/Dialect/Torch/invalid.mlir](test/Dialect/Torch/invalid.mlir)
- [test/Dialect/Torch/ops.mlir](test/Dialect/Torch/ops.mlir)
- [test/Dialect/Torch/reduce-op-variants.mlir](test/Dialect/Torch/reduce-op-variants.mlir)
- [test/Dialect/Torch/refine-public-return.mlir](test/Dialect/Torch/refine-public-return.mlir)
- [test/Dialect/TorchConversion/func-backend-type-conversion.mlir](test/Dialect/TorchConversion/func-backend-type-conversion.mlir)
- [test/Dialect/TorchConversion/verify-linalg-on-tensors-backend-contract.mlir](test/Dialect/TorchConversion/verify-linalg-on-tensors-backend-contract.mlir)

</details>



## Purpose and Scope

This document explains the type system used by the Torch dialect in torch-mlir and the concept of value semantics as it applies to tensor operations. It covers:

- The hierarchy of types in the Torch dialect, with emphasis on tensor types
- The distinction between mutable (`NonValueTensorType`) and immutable (`ValueTensorType`) tensors
- The `MaximizeValueSemantics` transformation pass that eliminates mutations
- Type refinement mechanisms and static information propagation
- Backend contract requirements for types

For information about shape and dtype calculation passes, see [Shape and Dtype Calculations](#2.3). For information about how operations are defined and generated, see [Torch Dialect and Operations](#2.1).

---

## Type System Overview

The Torch dialect implements a rich type system that mirrors PyTorch's runtime type system while adding compile-time information necessary for optimization and lowering to backend dialects.

### Core Type Hierarchy

```mermaid
graph TD
    TorchType["TorchType<br/>(Base)"]
    
    TorchType --> BaseTensorType["BaseTensorType"]
    TorchType --> ScalarTypes["Scalar Types"]
    TorchType --> ContainerTypes["Container Types"]
    TorchType --> OtherTypes["Other Types"]
    
    BaseTensorType --> ValueTensorType["ValueTensorType<br/>!torch.vtensor"]
    BaseTensorType --> NonValueTensorType["NonValueTensorType<br/>!torch.tensor"]
    
    ScalarTypes --> IntType["IntType<br/>!torch.int"]
    ScalarTypes --> FloatType["FloatType<br/>!torch.float"]
    ScalarTypes --> BoolType["BoolType<br/>!torch.bool"]
    
    ContainerTypes --> ListType["ListType<br/>!torch.list"]
    ContainerTypes --> OptionalType["OptionalType<br/>!torch.optional"]
    ContainerTypes --> DictType["DictType<br/>!torch.dict"]
    
    OtherTypes --> NoneType["NoneType<br/>!torch.none"]
    OtherTypes --> StringType["StringType<br/>!torch.str"]
    OtherTypes --> DeviceType["DeviceType<br/>!torch.Device"]
    OtherTypes --> NnModuleType["NnModuleType"]
```

**Sources:** [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:21-60](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:19-60]()

### Tensor Types: The Central Distinction

The most critical aspect of the type system is the distinction between two kinds of tensor types:

| Type | Syntax | Mutability | Semantics | Usage |
|------|--------|-----------|-----------|-------|
| `ValueTensorType` | `!torch.vtensor<[sizes],dtype>` | Immutable | Pure, functional | Backend lowering, optimization |
| `NonValueTensorType` | `!torch.tensor<[sizes],dtype>` | Mutable | Reference, with aliasing | Frontend import, pre-optimization |

**Key Differences:**

1. **ValueTensorType** (`!torch.vtensor`):
   - Represents an immutable tensor value
   - Operations with `HasValueSemantics` trait produce these types
   - Required by backend contract for lowering to Linalg/TOSA/StableHLO
   - Enables functional optimizations and transformations

2. **NonValueTensorType** (`!torch.tensor`):
   - Represents a mutable tensor reference
   - Operations with `IsTrailingUnderscoreInplaceVariant` trait consume/produce these types
   - Used during initial import from PyTorch
   - Must be eliminated before backend lowering

**Sources:** [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:22-69](), [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:61-71]()

### Static Type Information

Both tensor types can carry optional compile-time information:

```mermaid
graph LR
    Tensor["Tensor Type"]
    Tensor --> Sizes["Sizes<br/>(Shape Information)"]
    Tensor --> Dtype["Dtype<br/>(Element Type)"]
    Tensor --> Sparsity["Sparsity<br/>(Layout Information)"]
    
    Sizes --> KnownSizes["Known: [2,3,4]"]
    Sizes --> UnknownSize["Unknown: [?,?,?]"]
    Sizes --> Unranked["Unranked"]
    
    Dtype --> KnownDtype["Known: si64, f32, etc."]
    Dtype --> UnknownDtype["Unknown: None"]
```

**Example Type Representations:**
- `!torch.vtensor<[2,3,4],f32>` - fully static 3D float tensor
- `!torch.vtensor<[?,?,?],si64>` - dynamic shape 3D int64 tensor
- `!torch.vtensor<*,f32>` - unranked float tensor (not supported by backends)
- `!torch.vtensor` - completely unknown tensor (not supported by backends)

**Sources:** [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:92-117]()

### Scalar Types

The Torch dialect includes scalar types that correspond to Python/PyTorch scalar types:

| Torch Type | ODS Predicate | Description |
|------------|---------------|-------------|
| `!torch.int` | `Torch_IntType` | 64-bit signed integer |
| `!torch.float` | `Torch_FloatType` | 64-bit floating point |
| `!torch.bool` | `Torch_BoolType` | Boolean value |
| `!torch.number` | `Torch_NumberType` | Union of int/float |

**Sources:** [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:28-36]()

### Container and Optional Types

Container types allow operations to work with collections:

- `!torch.list<T>` - homogeneous list of type T
- `!torch.optional<T>` - optional value (T or None)
- `!torch.dict<K,V>` - dictionary with key type K and value type V
- `!torch.tuple<T1,T2,...>` - heterogeneous tuple

**Sources:** [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:37-41]()

---

## Value Semantics

### Concept and Motivation

**Value semantics** means treating tensors as immutable values rather than mutable references. This is crucial for:

1. **Backend Compatibility**: All torch-mlir backends (Linalg, TOSA, StableHLO) are based on value-semantic tensor types
2. **Optimization**: Enables aggressive optimization without alias analysis
3. **Correctness**: Eliminates aliasing bugs and makes transformations safer
4. **Functional Representation**: Aligns with MLIR's functional IR design

```mermaid
graph TD
    PyTorch["PyTorch Model<br/>(Reference Semantics)"]
    Import["Import"]
    NonValue["Torch IR with<br/>!torch.tensor<br/>(Mutable References)"]
    MaxVal["MaximizeValueSemantics Pass"]
    Value["Torch IR with<br/>!torch.vtensor<br/>(Immutable Values)"]
    Backend["Backend Lowering<br/>(Linalg/TOSA/StableHLO)"]
    
    PyTorch --> Import
    Import --> NonValue
    NonValue --> MaxVal
    MaxVal --> Value
    Value --> Backend
    
    NonValue -.->|"Operations with<br/>trailing underscore<br/>(inplace variants)"| InplaceOps["aten.add_<br/>aten.relu_"]
    Value -.->|"Operations without<br/>trailing underscore<br/>(functional variants)"| FuncOps["aten.add<br/>aten.relu"]
```

**Sources:** [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:1-26]()

### Operation Traits

Operations in the Torch dialect declare their semantics through traits defined in TableGen:

**HasValueSemantics Trait:**
```tablegen
def Torch_AtenReluOp : Torch_Op<"aten.relu", [
    AllowsTypeRefinement,
    HasValueSemantics,
    ReadOnly
  ]> {
  let arguments = (ins AnyTorchTensorType:$self);
  let results = (outs AnyTorchOptionalTensorType:$result);
}
```

**IsTrailingUnderscoreInplaceVariant Trait:**
```tablegen
def Torch_AtenRelu_Op : Torch_Op<"aten.relu_", [
    IsTrailingUnderscoreInplaceVariant,
    AllowsTypeRefinement
  ]> {
  let arguments = (ins Torch_NonValueTensorType:$self);
  let results = (outs AnyTorchOptionalNonValueTensorType:$result);
}
```

**Key Observations:**
1. Functional ops (`aten.relu`) accept any tensor type but have `HasValueSemantics` trait
2. Inplace ops (`aten.relu_`) only accept `NonValueTensorType` and have `IsTrailingUnderscoreInplaceVariant` trait
3. `ReadOnly` trait implies no side effects

**Sources:** [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:122-165](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:254-268]()

### Conversion Operations

The Torch dialect provides explicit operations to convert between value and non-value semantics:

```mermaid
graph LR
    NonValue["!torch.tensor<br/>(mutable)"]
    Value["!torch.vtensor<br/>(immutable)"]
    
    NonValue -->|"CopyToValueTensorOp"| Value
    Value -->|"CopyToNonValueTensorOp"| NonValue
    
    NonValue -.->|"OverwriteTensorContentsOp<br/>(inplace update)"| NonValue
```

**CopyToValueTensorOp:**
- Semantics: Creates an immutable snapshot of a mutable tensor
- Syntax: `%1 = torch.copy.to_vtensor %0 : !torch.vtensor<[3,4],f32>`
- Used by: MaximizeValueSemantics pass to convert tensor operations

**CopyToNonValueTensorOp:**
- Semantics: Creates a mutable reference from an immutable value
- Syntax: `%1 = torch.copy.to_tensor %0 : !torch.tensor<[3,4],f32>`
- Used by: Rare, mainly for interfacing with mutation-requiring operations

**OverwriteTensorContentsOp:**
- Semantics: Inplace update of tensor contents
- Syntax: `torch.overwrite.tensor.contents %src overwrites %dst`
- Used by: MaximizeValueSemantics to implement mutations functionally

**Sources:** [lib/Dialect/Torch/IR/TorchOps.cpp:96-117](), [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:27-53]()

### MaximizeValueSemantics Pass

The `MaximizeValueSemantics` pass is the key transformation that converts mutation-based tensor IR to value-semantic IR.

#### Pass Algorithm

```mermaid
graph TD
    Start["Input: IR with<br/>NonValueTensorType"]
    
    FindCopy["Find CopyToNonValueTensorOp"]
    Analyze["Analyze users within block"]
    
    Check1{{"All users<br/>HasValueSemantics?"}}
    Check2{{"Any overwrites?"}}
    
    NoOverwrite["Convert to functional form:<br/>- Replace copy with vtensor<br/>- Update all users"]
    
    HasOverwrite["Handle overwrite pattern:<br/>- Track mutation chain<br/>- Insert copy at overwrite<br/>- Update later users"]
    
    Done["Output: IR with<br/>ValueTensorType"]
    
    Start --> FindCopy
    FindCopy --> Analyze
    Analyze --> Check1
    Check1 -->|Yes| Check2
    Check1 -->|No| FindCopy
    Check2 -->|No| NoOverwrite
    Check2 -->|Yes| HasOverwrite
    NoOverwrite --> FindCopy
    HasOverwrite --> FindCopy
    FindCopy -->|"No more copies"| Done
```

#### Pattern: No Overwrites

When all users have value semantics and no overwrites occur:

**Before:**
```mlir
%vtensor = ... : !torch.vtensor<[3,4],f32>
%tensor = torch.copy.to_tensor %vtensor : !torch.tensor<[3,4],f32>
%0 = torch.aten.relu %tensor : !torch.tensor<[3,4],f32> -> !torch.tensor<[3,4],f32>
%1 = torch.aten.tanh %0 : !torch.tensor<[3,4],f32> -> !torch.tensor<[3,4],f32>
```

**After:**
```mlir
%vtensor = ... : !torch.vtensor<[3,4],f32>
%0 = torch.aten.relu %vtensor : !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
%1 = torch.aten.tanh %0 : !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
```

#### Pattern: With Overwrites

When overwrites occur, the pass inserts explicit copies:

**Before:**
```mlir
%tensor = torch.copy.to_tensor %arg : !torch.tensor<[3,4],f32>
%0 = torch.aten.add %tensor, %other : !torch.tensor<[3,4],f32> -> !torch.tensor<[3,4],f32>
torch.overwrite.tensor.contents %0 overwrites %tensor
%1 = torch.aten.mul %tensor, %factor : !torch.tensor<[3,4],f32> -> !torch.tensor<[3,4],f32>
```

**After:**
```mlir
%0 = torch.aten.add %arg, %other : !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
%tensor = torch.copy.to_tensor %0 : !torch.tensor<[3,4],f32>
%1 = torch.aten.mul %tensor, %factor : !torch.tensor<[3,4],f32> -> !torch.tensor<[3,4],f32>
```

**Sources:** [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:56-199]()

### Identifying Value-Semantic Operations

The pass identifies value-semantic operations through several checks:

1. **Trait Check**: Operation has `HasValueSemantics` trait
2. **MemoryEffects**: Operation has no side effects (via `MemoryEffectOpInterface`)
3. **ReadOnly**: Operation has `ReadOnly` trait

**Implementation:**
```cpp
bool potentiallyMutatesListOperands(Operation *op) {
  // ReadOnly ops trivially do not mutate any operands
  if (op->hasTrait<Torch::OpTrait::ReadOnly>())
    return false;
  
  // Ops with no MemoryEffectOpInterface effects also do not mutate
  if (auto effects = dyn_cast<MemoryEffectOpInterface>(op)) {
    if (effects.hasNoEffect())
      return false;
  }
  
  // Conservatively assume mutation
  return true;
}
```

**Sources:** [lib/Dialect/Torch/IR/TorchOps.cpp:119-142]()

---

## Type Refinement and Static Information

### Type Refinement Mechanism

Type refinement is the process of adding more specific type information during compilation. All Torch operations have the `AllowsTypeRefinement` trait.

```mermaid
graph LR
    UnknownType["!torch.vtensor<br/>(no shape/dtype)"]
    PartialType["!torch.vtensor<[?,?,?],f32><br/>(known dtype, unknown shape)"]
    StaticType["!torch.vtensor<[2,3,4],f32><br/>(fully static)"]
    
    UnknownType -->|"Type Refinement"| PartialType
    PartialType -->|"Type Refinement"| StaticType
```

**TensorStaticInfoCastOp:**

The primary operation for refining tensor types without changing runtime behavior:

```mlir
%refined = torch.tensor_static_info_cast %input : 
    !torch.vtensor<[?,?,?],f32> to !torch.vtensor<[2,3,4],f32>
```

This operation:
- Is a compile-time assertion about tensor properties
- Has no runtime overhead (no-op at execution)
- Enables downstream optimizations with static shape information

**Sources:** [lib/Dialect/Torch/IR/TorchOps.cpp:54-94](), [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:36-38]()

### adjustStaticInformation Helper

The `adjustStaticInformation` utility function is used throughout the codebase to reconcile types:

**Function Signature:**
```cpp
Value adjustStaticInformation(OpBuilder &builder, Location loc, 
                              Value value, Type desiredType,
                              bool userAllowsRefinement);
```

**Behavior:**
1. If types are identical, return value unchanged
2. For tensor types with different static info, insert `TensorStaticInfoCastOp`
3. For subtype relationships, insert `DerefineOp` or `PrimUncheckedCastOp` as needed
4. Respects `userAllowsRefinement` flag for optional refinement

**Usage Example:**
```cpp
// Reconcile types after an operation
Value result = op.getResult();
Value adjusted = adjustStaticInformation(
    builder, loc, result, expectedType, /*userAllowsRefinement=*/false);
```

**Sources:** [lib/Dialect/Torch/IR/TorchOps.cpp:54-94]()

### copyTensorToType Helper

The `copyTensorToType` utility handles conversion between tensor semantic variants:

**Function Signature:**
```cpp
Value copyTensorToType(OpBuilder &builder, Location loc,
                       BaseTensorType newType, Value tensor);
```

**Conversion Logic:**
```mermaid
graph TD
    Input["Input Tensor"]
    
    CheckSemantics{{"Input and Output<br/>have different<br/>value semantics?"}}
    
    AdjustInfo["Adjust static information<br/>(TensorStaticInfoCastOp)"]
    
    IsNonValue{{"Input is<br/>NonValueTensorType?"}}
    ToValue["CopyToValueTensorOp"]
    ToNonValue["CopyToNonValueTensorOp"]
    
    Done["Output Tensor"]
    
    Input --> CheckSemantics
    CheckSemantics -->|"Same semantics"| AdjustInfo
    CheckSemantics -->|"Different"| IsNonValue
    
    IsNonValue -->|Yes| ToValue
    IsNonValue -->|No| ToNonValue
    
    AdjustInfo --> Done
    ToValue --> Done
    ToNonValue --> Done
```

**Sources:** [lib/Dialect/Torch/IR/TorchOps.cpp:96-117]()

---

## Backend Contract Requirements

The backend contract specifies requirements that IR must satisfy before lowering to backend dialects.

### Type Requirements Table

| Requirement | Description | Rationale |
|-------------|-------------|-----------|
| **No NonValueTensorType** | All tensors must be `!torch.vtensor` | Backends assume functional semantics |
| **Known Rank** | All tensors must have `hasSizes() == true` | Ranked codegen is fundamentally different from unranked |
| **Known Dtype** | All tensors must have `hasDtype() == true` | Backends don't support dynamic dtype representation |
| **Resolved Optional Types** | Optional tensor parameters must be statically resolved | Backend pattern matching requires concrete types |

### Type Checking Implementation

The backend contract verifier recursively checks all types in the IR:

**Core Checking Function:**
```cpp
static LogicalResult checkType(Operation *op, Type type,
                               bool actuallyEmitDiagnostics) {
  // Allow scalar types
  if (isa<IntType, FloatType, BoolType, DeviceType>(type))
    return success();
  
  // Prohibit non-value tensors
  if (isa<NonValueTensorType>(type)) {
    if (actuallyEmitDiagnostics)
      return op->emitError("unsupported: non-value tensor type");
    return failure();
  }
  
  // Require rank and dtype for value tensors
  if (auto tensorType = dyn_cast<ValueTensorType>(type)) {
    if (!tensorType.hasSizes()) {
      return op->emitError("unsupported: tensor with unknown rank");
    }
    if (!tensorType.hasDtype()) {
      return op->emitError("unsupported: tensor with unknown dtype");
    }
    return success();
  }
  
  // Recursively check container types
  if (auto optionalType = dyn_cast<OptionalType>(type)) {
    return checkType(op, optionalType.getContainedType(), 
                     actuallyEmitDiagnostics);
  }
  
  // ... other type checks
}
```

**Sources:** [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:42-131]()

### Verification Errors and Resolution

Common errors and their typical causes:

**Error: "unsupported by backend contract: non-value tensor type"**
- **Cause:** MaximizeValueSemantics pass not run or incomplete
- **Resolution:** Ensure pass pipeline includes MaximizeValueSemantics

**Error: "unsupported by backend contract: tensor with unknown rank"**
- **Cause:** Missing shape transfer function
- **Resolution:** Add shape function in abstract_interp_lib_gen.py

**Error: "unsupported by backend contract: tensor with unknown dtype"**
- **Cause:** Missing dtype transfer function  
- **Resolution:** Add dtype function in abstract_interp_lib_gen.py

**Sources:** [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:92-117]()

---

## Type System in Code Generation

### ODS Type Predicates

Operation definition uses type predicates defined in TableGen:

**Type Predicate Mapping:**

| PyTorch Type | Value-Semantic ODS | Non-Value-Semantic ODS |
|--------------|-------------------|------------------------|
| `Tensor` | `AnyTorchTensorType` | `Torch_NonValueTensorType` |
| `Tensor?` | `AnyTorchOptionalTensorType` | `AnyTorchOptionalNonValueTensorType` |
| `Tensor[]` | `AnyTorchListOfTensorType` | `AnyTorchListOfNonValueTensorType` |
| `Scalar` | `AnyTorchScalarType` | N/A |
| `int` | `Torch_IntType` | N/A |
| `float` | `Torch_FloatType` | N/A |
| `bool` | `Torch_BoolType` | N/A |

**Selection Logic:**
```python
def get_ods_type(type: str, non_value: bool, *, is_result: bool = False):
    # Upgrade Tensor results to Tensor? (PyTorch convention)
    if is_result and type == "Tensor":
        type = "Tensor?"
    
    if non_value:
        ods_type = TORCH_NON_VALUE_TYPE_TO_ODS_TYPE.get(type) or \
                   TORCH_TYPE_TO_ODS_TYPE.get(type)
    else:
        ods_type = TORCH_TYPE_TO_ODS_TYPE.get(type)
    
    return ods_type
```

**Sources:** [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:63-83]()

### Operation Emission for Variants

Operations with inplace variants are emitted in pairs:

**Functional Variant Generation:**
```python
emit_op(registry[key], emitter_td, traits=["HasValueSemantics", "ReadOnly"])
```

**Inplace Variant Generation:**
```python
emit_op(registry.get_by_triple((ns, unqual + "_", overload)),
        emitter_td, 
        traits=["IsTrailingUnderscoreInplaceVariant"])
```

This ensures both `aten.relu` and `aten.relu_` are defined with appropriate type constraints.

**Sources:** [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:276-291]()

---

## Summary

The Torch dialect's type system and value semantics are fundamental to torch-mlir's compilation model:

1. **Dual Tensor Representation**: `!torch.vtensor` (immutable) for optimization and backend lowering, `!torch.tensor` (mutable) for initial import
2. **MaximizeValueSemantics Pass**: Converts mutation-based IR to functional IR through dataflow analysis and copy insertion
3. **Type Refinement**: Progressively adds static shape and dtype information without runtime overhead
4. **Backend Contract**: Enforces requirements (value semantics, known rank/dtype) before backend lowering
5. **Code Generation**: Automatic generation of operation variants with appropriate type constraints

This design enables torch-mlir to bridge PyTorch's imperative, mutation-based semantics with MLIR's functional, value-semantic backend dialects.

---

# Page: Shape and Dtype Calculations

# Shape and Dtype Calculations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp](lib/Conversion/TorchToLinalg/TorchToLinalg.cpp)
- [lib/Conversion/TorchToLinalg/Uncategorized.cpp](lib/Conversion/TorchToLinalg/Uncategorized.cpp)
- [lib/Dialect/TMTensor/Transforms/Bufferize.cpp](lib/Dialect/TMTensor/Transforms/Bufferize.cpp)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/FuseQuantizedOps.cpp](lib/Dialect/Torch/Transforms/FuseQuantizedOps.cpp)
- [lib/Dialect/Torch/Transforms/InlineGlobalSlots.cpp](lib/Dialect/Torch/Transforms/InlineGlobalSlots.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [lib/Dialect/Torch/Transforms/MatchQuantizedOps.cpp](lib/Dialect/Torch/Transforms/MatchQuantizedOps.cpp)
- [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp](lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp)
- [lib/Dialect/Torch/Transforms/RestructureNonConstantAxes.cpp](lib/Dialect/Torch/Transforms/RestructureNonConstantAxes.cpp)
- [lib/Dialect/Torch/Transforms/ScalarizeShapes.cpp](lib/Dialect/Torch/Transforms/ScalarizeShapes.cpp)
- [lib/Dialect/Torch/Transforms/SimplifyAbstractInterpCalculationsUtils.cpp](lib/Dialect/Torch/Transforms/SimplifyAbstractInterpCalculationsUtils.cpp)
- [lib/Dialect/Torch/Transforms/SimplifyDtypeCalculations.cpp](lib/Dialect/Torch/Transforms/SimplifyDtypeCalculations.cpp)
- [lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp](lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp)
- [projects/pt1/e2e_testing/xfail_sets.py](projects/pt1/e2e_testing/xfail_sets.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py)
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)
- [test/Dialect/Torch/decompose-complex-ops.mlir](test/Dialect/Torch/decompose-complex-ops.mlir)
- [test/Dialect/Torch/fuse-quantized-ops.mlir](test/Dialect/Torch/fuse-quantized-ops.mlir)
- [test/Dialect/Torch/match-quantized-customs-ops.mlir](test/Dialect/Torch/match-quantized-customs-ops.mlir)
- [test/Dialect/Torch/maximize-value-semantics.mlir](test/Dialect/Torch/maximize-value-semantics.mlir)
- [test/Dialect/Torch/scalarize-shapes.mlir](test/Dialect/Torch/scalarize-shapes.mlir)
- [test/Dialect/Torch/simplify-dtype-calculations.mlir](test/Dialect/Torch/simplify-dtype-calculations.mlir)
- [test/Dialect/Torch/simplify-shape-calculations.mlir](test/Dialect/Torch/simplify-shape-calculations.mlir)
- [test/Dialect/Torch/torch-onnx-to-torch-backend-pipeline.mlir](test/Dialect/Torch/torch-onnx-to-torch-backend-pipeline.mlir)

</details>



## Purpose and Scope

This page documents how torch-mlir infers static tensor shapes and element types (dtypes) for Torch dialect operations. The backend contract requires every `!torch.vtensor` to have a known rank and dtype before lowering to Linalg, TOSA, or StableHLO. The shape and dtype calculation system is the mechanism that propagates this information.

For the type system that these inferred shapes are attached to, see [Type System and Value Semantics](#2.2). For the lowering passes that consume the results of this system, see [Lowering Passes and Pipelines](#2.4). For how `abstract_interp_lib_gen.py` fits into the JIT IR importer toolchain, see [JIT IR Importer](#3.3).

---

## Why This System Exists

The `LowerToBackendContract` pass enforces that every value-semantic tensor has a statically known rank and dtype. When either is missing, it emits a diagnostic pointing directly at `abstract_interp_lib_gen.py`:

[lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:94-116]()

```
"unsupported by backend contract: tensor with unknown rank"
"this is likely due to a missing transfer function in abstract_interp_lib_gen.py"

"unsupported by backend contract: tensor with unknown dtype"
"this is likely due to a missing transfer function in abstract_interp_lib_gen.py"
```

Backend lowering (Linalg, TOSA, StableHLO) requires fixed loop-nest structure, which demands ranked tensors. No existing backend has infrastructure to represent dynamic dtypes. The shape/dtype calculation system is therefore responsible for eliminating all unknown ranks and dtypes from the IR before backends see it.

---

## Architecture Overview

The system has two halves: a library of abstract interpretation rules (defined in Python, compiled to MLIR), and a four-stage compilation pipeline that applies those rules to annotate and refine tensor types.

**Shape and Dtype Calculation System Architecture**

```mermaid
flowchart TD
    subgraph "Library Generation (offline)"
        A["abstract_interp_lib_gen.py\n(shape/dtype functions in Python)"]
        B["library_generator.generate_library()"]
        C["AbstractInterpLibrary.cpp\ngetAbstractInterpLibrary()"]
        A --> B --> C
    end

    subgraph "Compilation Pipeline (per module)"
        D["ReifyShapeCalculations\nReifyDtypeCalculations"]
        E["InlineShapeCalculations\nInlineDtypeCalculations"]
        F["SimplifyShapeCalculations\nSimplifyDtypeCalculations"]
        G["DropShapeCalculations\nDropDtypeCalculations"]
        H["ScalarizeShapes"]
        D --> E --> F --> G --> H
    end

    C -->|"parsed and linked at Reify stage"| D
    H --> I["Tensors with fully-known\nrank and dtype"]
    I --> J["LowerToBackendContract"]
```

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-16](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:1-25](), [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:29-33]()

---

## The Abstract Interpretation Library

### Generation

Shape and dtype functions are written in Python in `abstract_interp_lib_gen.py`. They are compiled to MLIR IR at build time by the script `build_tools/update_abstract_interp_lib.sh`, and the result is stored as a string literal in `AbstractInterpLibrary.cpp`. The entry point is:

```cpp
StringRef mlir::torch::Torch::getAbstractInterpLibrary()
```

[lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:19-25]()

The returned string contains hundreds of MLIR `func.func` definitions, one per op per function type (shape or dtype). The Reify passes parse this string and merge it into the module being compiled.

The Python-side conversion from shape functions to MLIR is handled by `generate_library` from `library_generator.py`:

[projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:14-15]()

### Naming Convention

Functions in `abstract_interp_lib_gen.py` use a two-part Unicode naming convention:

| Symbol | Meaning | Example |
|---|---|---|
| `〇` (U+3003) | `::` (namespace separator) | `aten〇sin` → `aten::sin` |
| `〡` (U+3021) | `\|` (function-type separator) | `〡shape` or `〡dtype` |

A shape function for `aten::sin`:

```python
def aten〇sin〡shape(self: List[int]) -> List[int]:
    return upstream_shape_functions.unary(self)
```

A dtype function for `torchvision::roi_align`:

```python
def torchvision〇roi_align〡dtype(
        input_rank_dtype: Tuple[int, int],
        rois_rank_dtype: Tuple[int, int], ...) -> int:
    return input_rank_dtype[1]
```

[projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:82-93]()

**Shape function signatures**: Each tensor argument is passed as `List[int]` (the size list). The return type is `List[int]` for a single output, or `Tuple[List[int], ...]` for multiple outputs.

**Dtype function signatures**: Each tensor argument is passed as `Tuple[int, int]` — `(rank, dtype_integer)`. The return type is `int` (a `torch.dtype` constant), or a tuple thereof.

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:82-108]()

---

## Shape Functions

### Upstream vs. Local Functions

Many shape functions delegate to upstream PyTorch shape functions via:

```python
import torch.jit._shape_functions as upstream_shape_functions
```

[projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:12]()

The `AbstractInterpLibrary.cpp` output includes both the upstream functions (e.g., `@__torch__.torch.jit._shape_functions.unary`, `@__torch__.torch.jit._shape_functions.broadcast`) and the locally defined functions.

### Testing with `@check_shape_function`

The `check_shape_function` decorator verifies each shape function against actual PyTorch execution. It takes a list of `Invocation` (expected-success) and `ErrorInvocation` (expected-failure) test cases:

```python
@check_shape_function([
    Invocation(TensorOfShape(2, 3, 4)),
    Invocation(TensorOfShape(2, 3, 4), dim1=1, dim2=2),
    ErrorInvocation(TensorOfShape(2)),         # Must raise for 1D input
    ErrorInvocation(TensorOfShape(2,3,4), dim1=1, dim2=1),  # dim1 == dim2
])
def aten〇diagonal〡shape(self: List[int], offset: int = 0,
                         dim1: int = 0, dim2: int = 1) -> List[int]:
    ...
```

[projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:108-136]()

**Testing framework types:**

| Class | Description |
|---|---|
| `TensorOfShape(*sizes)` | A float tensor with the given shape |
| `LongTensorOfShape(*sizes)` | An int64 tensor with the given shape |
| `NonZeroDTensorWithDtype(dtype)` | A scalar tensor of the given dtype |
| `ZeroDTensorWithDtype(dtype)` | A zero-dimensional tensor |
| `Invocation(...)` | Arguments to a passing call |
| `ErrorInvocation(...)` | Arguments to a call that should raise |

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:14]()

---

## Dtype Functions

### Dtype Promotion Utilities

The `library_generator` module provides utilities that mirror PyTorch's type promotion rules:

| Function | Purpose |
|---|---|
| `promote_dtypes(dtypes)` | Apply PyTorch type promotion to a list of `torch.dtype` values |
| `get_dtype_of_scalar(scalar)` | Return the `torch.dtype` for a Python scalar value |
| `is_integer_dtype(dtype)` / `is_float_dtype` / `is_complex_dtype` | Category predicates |
| `get_priority_of_dtype(dtype)` | Promotion priority ordering |
| `all_integer_dtypes()` / `all_float_dtypes()` / `all_complex_dtypes()` | Full sets of each category |

[projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:15]()

A typical dtype function for an elementwise binary op would call `promote_dtypes([lhs_dtype, rhs_dtype])` to return the result dtype following PyTorch's promotion semantics.

Similarly to shape functions, `check_dtype_function` decorates dtype functions with test cases verifying them against actual PyTorch behavior.

---

## The Refinement Pipeline

Each pass stage operates on `torch.shape.calculate` and `torch.dtype.calculate` ops, which are special wrapper ops that carry both the primary computation and an attached calculation region.

**The four-stage pipeline, applied once for shape and once for dtype:**

```mermaid
sequenceDiagram
    participant IR as "Torch Dialect IR"
    participant Reify as "Reify pass"
    participant Lib as "getAbstractInterpLibrary()"
    participant Inline as "Inline pass"
    participant Simplify as "Simplify pass"
    participant Drop as "Drop pass"

    IR->>Reify: "op: !torch.vtensor (unknown shape)"
    Reify->>Lib: "look up shape function for op"
    Lib-->>Reify: "MLIR func for shape calculation"
    Reify->>IR: "wrap op in torch.shape.calculate,\nadd call to shape func in shapes region"
    IR->>Inline: "torch.shape.calculate with func.call inside"
    Inline->>IR: "inlined shape function body"
    IR->>Simplify: "torch.shape.calculate with inlined shape logic"
    Simplify->>IR: "refined !torch.vtensor<[?,3],f32>"
    IR->>Drop: "torch.shape.calculate (shapes already propagated)"
    Drop->>IR: "plain op: !torch.vtensor<[?,3],f32>"
```

Sources: [lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp:1-24](), [lib/Dialect/Torch/Transforms/SimplifyDtypeCalculations.cpp:1-20]()

### The `torch.shape.calculate` Op Structure

After the Reify stage, an op like `torch.aten.sin` is wrapped as:

```
%result = torch.shape.calculate {
  %r = torch.aten.sin %x : !torch.vtensor -> !torch.vtensor
  torch.shape.calculate.yield %r : !torch.vtensor
} shapes {
  %sizes = func.call @shape_fn(%x_sizes) : ...
  torch.shape.calculate.yield %sizes : !torch.list<int>
} : !torch.vtensor
```

After the Inline and Simplify stages, the `shapes` region is folded away and the result type is annotated with the known shape (e.g., `!torch.vtensor<[3,4],f32>`). After the Drop stage, the wrapper is removed.

---

## SimplifyShapeCalculations Pass

**Pass name:** `torch-simplify-shape-calculations`
**Source:** [lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp]()

The key pattern is `DecomposeAtenSizeOp`:

[lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp:26-40]()

When a tensor has a statically known rank, `torch.aten.size %x` (which returns `!torch.list<int>`) is expanded into a `torch.prim.ListConstruct` of individual `torch.aten.size.int` calls — one per dimension. This makes each dimension's size independently available for constant folding.

Additional patterns (from `SimplifyAbstractInterpCalculationsUtils`) handle:

- Folding `torch.aten.__getitem__` on a list whose elements are all known
- Folding list length operations when the list is statically constructable
- Propagating constants through `torch.prim.If` and `torch.prim.Loop` ops

Sources: [lib/Dialect/Torch/Transforms/SimplifyAbstractInterpCalculationsUtils.cpp:1-30](), [lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp:1-50]()

---

## SimplifyDtypeCalculations Pass

**Pass name:** `torch-simplify-dtype-calculations`
**Source:** [lib/Dialect/Torch/Transforms/SimplifyDtypeCalculations.cpp]()

Structurally mirrors `SimplifyShapeCalculations` but operates on `torch.dtype.calculate` ops. Shared constant-folding and list-simplification patterns come from `SimplifyAbstractInterpCalculationsUtils.cpp`.

The dtype calculation often requires `torch.prim.dtype %x` — reading the dtype of a tensor at the dtype level. When the tensor's dtype is statically known (from the `!torch.vtensor` type), `prim.dtype` folds to a constant integer.

Sources: [lib/Dialect/Torch/Transforms/SimplifyDtypeCalculations.cpp:1-30](), [lib/Dialect/Torch/Transforms/SimplifyAbstractInterpCalculationsUtils.cpp]()

---

## ScalarizeShapes Pass

**Pass name:** `torch-scalarize-shapes`
**Source:** [lib/Dialect/Torch/Transforms/ScalarizeShapes.cpp]()

This pass is distinct from the shape calculation pipeline. It handles the case where shape information is encoded as a tensor value — for example, `torch.aten._shape_as_tensor` produces a `!torch.vtensor<[N],si32>` whose contents are the sizes of another tensor.

`ScalarizeShapes` rewrites such patterns to use scalar integer operations instead of tensor-valued shape representations. For a tensor of statically known shape, it replaces the shape tensor with a list of `torch.aten.size.int` calls plus a `torch.prim.ListConstruct`, eliminating the need to materialize a shape tensor at runtime.

**Example transformation (from test):**

```
// Before ScalarizeShapes
%shape_tensor = torch.aten._shape_as_tensor %arg0
    : !torch.vtensor<[5,?,?],f32> -> !torch.vtensor<[3],si32>

// After ScalarizeShapes
%c5 = torch.constant.int 5
%sz1 = torch.aten.size.int %arg0, %c1
%sz2 = torch.aten.size.int %arg0, %c2
%list = torch.prim.ListConstruct %c5, %sz1, %sz2
```

[test/Dialect/Torch/scalarize-shapes.mlir:1-15]()

`ScalarizeShapes` is placed after the shape refinement pipeline so that tensor types are already known, enabling it to extract sizes as constants where possible.

Sources: [lib/Dialect/Torch/Transforms/ScalarizeShapes.cpp:29-35](), [test/Dialect/Torch/scalarize-shapes.mlir:1-30]()

---

## Pass Map: Code Entities

**Pass and utility locations:**

```mermaid
flowchart LR
    subgraph "Pass implementations"
        P1["SimplifyShapeCalculations\nlib/.../SimplifyShapeCalculations.cpp"]
        P2["SimplifyDtypeCalculations\nlib/.../SimplifyDtypeCalculations.cpp"]
        P3["ScalarizeShapes\nlib/.../ScalarizeShapes.cpp"]
    end

    subgraph "Shared utilities"
        U["SimplifyAbstractInterpCalculationsUtils\nlib/.../SimplifyAbstractInterpCalculationsUtils.cpp\nSimplifyAbstractInterpCalculationsUtils.h"]
    end

    subgraph "Library"
        G["abstract_interp_lib_gen.py\nprojects/pt1/python/.../build_tools/"]
        L["AbstractInterpLibrary.cpp\nlib/.../Transforms/"]
        LG["library_generator.py\nprojects/pt1/python/.../build_tools/"]
    end

    subgraph "Key patterns"
        Q["DecomposeAtenSizeOp\n(SimplifyShapeCalculations.cpp)"]
    end

    P1 --> U
    P2 --> U
    G --> LG --> L
    P1 --- Q
```

Sources: [lib/Dialect/Torch/Transforms/SimplifyShapeCalculations.cpp:10-12](), [lib/Dialect/Torch/Transforms/SimplifyDtypeCalculations.cpp:10-12](), [lib/Dialect/Torch/Transforms/ScalarizeShapes.cpp:10-22]()

---

## Adding a New Shape or Dtype Function

To add shape/dtype inference for an op not yet covered:

1. **Define the function** in `abstract_interp_lib_gen.py` following the naming convention:
   - Shape: `def ns〇op〡shape(self: List[int], ...) -> List[int]:`
   - Dtype: `def ns〇op〡dtype(self_rank_dtype: Tuple[int, int], ...) -> int:`

2. **Add test cases** using `@check_shape_function` / `@check_dtype_function` with `Invocation` and `ErrorInvocation` entries.

3. **Regenerate** the library by running `build_tools/update_abstract_interp_lib.sh`. This re-runs `abstract_interp_lib_gen.py` and overwrites `AbstractInterpLibrary.cpp`.

If a shape function cannot be expressed as a deterministic function of input shapes (e.g., dynamic output size ops like `torch.nonzero`), the function should return a shape list with unknown dimension sizes (`hacky_get_unknown_dimension_size()` is used for this purpose in existing code).

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:82-136](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:11-12]()

---

## Backend Contract Requirements

The output of the shape and dtype calculation system must satisfy the contract checked by `LowerToBackendContract`:

| Requirement | Checked by |
|---|---|
| Every `!torch.vtensor` has known rank (has sizes) | `checkType` in `LowerToBackendContract.cpp` |
| Every `!torch.vtensor` has known dtype | `checkType` in `LowerToBackendContract.cpp` |
| No `!torch.tensor` (non-value-semantic) remains | `checkType` in `LowerToBackendContract.cpp` |

[lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:42-117]()

When either rank or dtype is missing, the error diagnostic names `abstract_interp_lib_gen.py` as the file where a missing transfer function should be added — reinforcing that the Python library is the single place to extend shape/dtype coverage.

---

# Page: Lowering Passes and Pipelines

# Lowering Passes and Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/CMakeLists.txt](include/torch-mlir/Conversion/CMakeLists.txt)
- [include/torch-mlir/Conversion/Passes.td](include/torch-mlir/Conversion/Passes.td)
- [include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h](include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h)
- [include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h](include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h)
- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [include/torch-mlir/Dialect/Torch/Transforms/Passes.h](include/torch-mlir/Dialect/Torch/Transforms/Passes.h)
- [include/torch-mlir/Dialect/Torch/Transforms/Passes.td](include/torch-mlir/Dialect/Torch/Transforms/Passes.td)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt](include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/Conversion/CMakeLists.txt](lib/Conversion/CMakeLists.txt)
- [lib/Conversion/Passes.cpp](lib/Conversion/Passes.cpp)
- [lib/Dialect/Torch/IR/CMakeLists.txt](lib/Dialect/Torch/IR/CMakeLists.txt)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/CMakeLists.txt](lib/Dialect/Torch/Transforms/CMakeLists.txt)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [lib/Dialect/Torch/Transforms/Passes.cpp](lib/Dialect/Torch/Transforms/Passes.cpp)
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
- [test/Dialect/Torch/verify-backend-contract-error.mlir](test/Dialect/Torch/verify-backend-contract-error.mlir)
- [test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir](test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir)

</details>



## Purpose and Scope

This page describes the pass infrastructure that transforms Torch dialect IR through the **backend contract** — a normalized, value-semantic, fully-typed form — and the downstream conversion pipelines that target specific backend dialects (Linalg, TOSA, StableHLO).

Specifically it covers:
- The `TorchLoweringPipelineOptions` configuration struct
- The four public entry-point pipeline functions and their per-frontend preprocessing
- The iterative `LowerToBackendContractPass` and its inner `createTorchSimplificationPipeline`
- The formal type and op requirements of the backend contract
- The `TorchConversion` pipelines: `createTorchBackendToLinalgOnTensorsBackendPipeline`, `createTorchBackendToTosaBackendPipeline`, `createTorchBackendToStablehloBackendPipeline`

For the shape and dtype inference passes invoked during simplification, see [2.3]. For the detailed lowering patterns inside each backend conversion pass (Torch→Linalg, Torch→TOSA, Torch→StableHLO), see [4]. For how IR enters the system from PyTorch, see [3].

---

## Entry-Point Pipelines

Four public pipeline-creation functions are defined in [`lib/Dialect/Torch/Transforms/Passes.cpp`]() and registered with the MLIR pass pipeline registry at [`lib/Dialect/Torch/Transforms/Passes.cpp:17-39`](). All share the `TorchLoweringPipelineOptions` type.

| Pipeline Function | CLI Name | Input Form |
|---|---|---|
| `createTorchScriptModuleToTorchBackendPipeline` | `torchscript-module-to-torch-backend-pipeline` | TorchScript `torch.nn.Module` object graph |
| `createTorchDynamoExportToTorchBackendPipeline` | `torchdynamo-export-to-torch-backend-pipeline` | FX / TorchDynamo exported flat graph |
| `createTorchFunctionToTorchBackendPipeline` | `torch-function-to-torch-backend-pipeline` | Single flat function in Torch dialect |
| `createTorchOnnxToTorchBackendPipeline` | `torch-onnx-to-torch-backend-pipeline` | ONNX dialect (`torch.operator "onnx.*"`) |

All four pipelines converge at `createTorchFunctionToTorchBackendPipeline`, which invokes `LowerToBackendContractPass`.

---

**Entry-Point Pipeline Hierarchy**

```mermaid
flowchart TD
  TS["TorchScript Module"]
  FX["FX/Dynamo ExportedProgram"]
  ONNX["ONNX IR"]

  TSMP["createTorchScriptModuleToTorchBackendPipeline"]
  TDEP["createTorchDynamoExportToTorchBackendPipeline"]
  TOTP["createTorchOnnxToTorchBackendPipeline"]
  TFTP["createTorchFunctionToTorchBackendPipeline"]
  LTBC["LowerToBackendContractPass"]
  BC["Backend Contract IR"]

  TS --> TSMP
  FX --> TDEP
  ONNX --> TOTP

  TSMP -->|"SymbolDCE + GlobalizeObjectGraph + InlineGlobalSlots"| TDEP
  TOTP -->|"ConvertTorchOnnxToTorch"| TFTP
  TDEP -->|"AdjustCallingConventions"| TFTP
  TFTP --> LTBC
  LTBC --> BC
```

Sources: [`lib/Dialect/Torch/Transforms/Passes.cpp:15-99`]()

---

## `TorchLoweringPipelineOptions`

Defined in [`include/torch-mlir/Dialect/Torch/Transforms/Passes.h:31-70`](). This struct configures all entry-point and internal pipelines.

| Field | CLI Flag | Default | Effect |
|---|---|---|---|
| `maxIterations` | `--max-iterations` | `10` | Max invocations of the simplification pipeline per `LowerToBackendContractPass` run |
| `decompose` | `--decompose-complex-ops` | `true` | Run `DecomposeComplexOps` within each simplification iteration |
| `shapeDtypeRefine` | `--shape-dtype-refine` | `true` | Run shape and dtype refinement within each iteration |
| `backendLegalOps` | `--backend-legal-ops` | `""` | Comma-separated ops to skip during `DecomposeComplexOps` (treated as already lowerable) |
| `extraLibrary` | `--extra-library` | `""` | Additional abstract interpretation library MLIR module |

Sources: [`include/torch-mlir/Dialect/Torch/Transforms/Passes.h:31-70`]()

---

## Per-Frontend Preprocessing

### TorchScript: `createTorchScriptModuleToTorchBackendPipeline`

TorchScript imports produce a full compilation unit containing a `torch.nn.Module` object graph. These passes flatten it to a form compatible with the function-oriented downstream lowering.

| Order | Pass | Purpose |
|---|---|---|
| 1 | `SymbolDCE` | Remove unreferenced private functions from the compilation unit |
| 2 | `PrepareForGlobalizeObjectGraph` | Validate and normalize the object graph before globalization |
| 3 | `GlobalizeObjectGraph` | Flatten `torch.nn.Module` hierarchy → `torch.global_slot` globals + `func.func` |
| 4 | `InlineGlobalSlots` | Inline global slot accesses; erase unused slots |
| 5 | → `createTorchDynamoExportToTorchBackendPipeline` | Continue into the shared path |

### FX/Dynamo: `createTorchDynamoExportToTorchBackendPipeline`

FX-imported IR may have non-standard function signatures from the FX graph export.

| Order | Pass | Purpose |
|---|---|---|
| 1 | `AdjustCallingConventions` | Normalize argument/return types; remove implicit `self` module receivers |
| 2 | → `createTorchFunctionToTorchBackendPipeline` | Continue into the shared path |

### ONNX: `createTorchOnnxToTorchBackendPipeline`

ONNX-imported IR contains `torch.operator "onnx.*"` ops that must be converted to standard `aten.*` / Torch ops before the general lowering proceeds.

| Order | Pass | Purpose |
|---|---|---|
| 1 | `ConvertTorchOnnxToTorch` | Convert `torch.operator "onnx.*"` ops to canonical Torch dialect ops |
| 2 | → `createTorchFunctionToTorchBackendPipeline` | Continue into the shared path |

Sources: [`lib/Dialect/Torch/Transforms/Passes.cpp:42-99`]()

---

## `LowerToBackendContractPass`

Defined in [`lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp`](). This pass is the iterative core of the lowering. It repeatedly invokes `createTorchSimplificationPipeline` and checks whether the backend contract is satisfied after each invocation.

**Iteration Loop**

```mermaid
flowchart TD
  START["LowerToBackendContractPass::runOnOperation()"]
  INIT["iteration = 0"]
  RUN["Run createTorchSimplificationPipeline(pm, options)"]
  CHECK{"checkBackendContract(module)"}
  DONE["return success()"]
  INCR["iteration++"]
  FAIL["emit diagnostic errors\nreturn failure()"]

  START --> INIT
  INIT --> RUN
  RUN --> CHECK
  CHECK -->|"contract satisfied"| DONE
  CHECK -->|"not satisfied\nAND iteration < maxIterations"| INCR
  INCR --> RUN
  CHECK -->|"not satisfied\nAND iteration >= maxIterations"| FAIL
```

The contract check walks every op and every type in the module. Failures produce MLIR diagnostic errors that identify the specific op and type that violates the contract, along with a hint (e.g., pointing to a missing shape function in `abstract_interp_lib_gen.py`).

Sources: [`lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:1-200`]()

---

## `createTorchSimplificationPipeline`

Defined in [`lib/Dialect/Torch/Transforms/Passes.cpp`]() and also registered directly as the `torch-simplification-pipeline` CLI pipeline. This is the inner body of the `LowerToBackendContractPass` loop.

**Simplification Pipeline Pass Sequence**

```mermaid
flowchart LR
  C1["CanonicalizerPass + CSEPass"]
  ROV["ReduceOpVariantsPass"]
  IGS["InlineGlobalSlotsPass"]
  SRP["createTorchShapeRefinementPipeline\n(if shapeDtypeRefine=true)"]
  DCO["DecomposeComplexOpsPass\n(if decompose=true)"]
  SS["ScalarizeShapesPass"]
  MVS["MaximizeValueSemanticsPass"]
  C2["CanonicalizerPass + CSEPass"]

  C1 --> ROV --> IGS --> SRP --> DCO --> SS --> MVS --> C2
```

Key passes in detail:

| Pass | Source File | What It Does |
|---|---|---|
| `ReduceOpVariantsPass` | `ReduceOpVariants.cpp` | Converts in-place `aten.relu_` → functional `aten.relu`; converts ops flagged `IsTrailingUnderscoreInplaceVariant` to their value-semantic equivalents |
| `InlineGlobalSlotsPass` | `InlineGlobalSlots.cpp` | Inlines reads of `torch.global_slot`; erases slots that become unused |
| Shape/dtype refinement | `ReifyShapeCalculations.cpp`, `SimplifyShapeCalculations.cpp`, etc. | Infers static tensor ranks and element types via abstract interpretation (see [2.3]) |
| `DecomposeComplexOpsPass` | `DecomposeComplexOps.cpp` | Expands composite ops (e.g. `aten.layer_norm`, `aten.batch_norm`, `aten.embedding`) into primitive building blocks |
| `ScalarizeShapesPass` | `ScalarizeShapes.cpp` | Converts shape-as-tensor computations (e.g. `aten.size` producing tensors) to scalar `!torch.int` ops |
| `MaximizeValueSemanticsPass` | `MaximizeValueSemantics.cpp` | Converts aliased `!torch.tensor` (non-value) to `!torch.vtensor` (value-semantic) wherever safe |

The `backendLegalOps` option controls which ops `DecomposeComplexOpsPass` skips — ops in that set are passed through to the backend as-is. The `extraLibrary` option injects additional shape/dtype transfer functions.

Sources: [`lib/Dialect/Torch/Transforms/Passes.cpp`](), [`lib/Dialect/Torch/Transforms/CMakeLists.txt`]()

---

## The Backend Contract

The backend contract is checked by `checkType()` in [`lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:42-161`](). It defines the invariants that all downstream backend conversion passes depend on.

### Tensor Type Requirements

| Requirement | Diagnostic Emitted | Hint in Diagnostic |
|---|---|---|
| All tensors must be `!torch.vtensor` (value-semantic) | `"unsupported by backend contract: non-value tensor type"` | "likely due to a missing case in MaximizeValueSemantics pass" |
| `!torch.vtensor` must have known rank (`hasSizes()`) | `"unsupported by backend contract: tensor with unknown rank"` | "likely due to a missing transfer function in abstract_interp_lib_gen.py" |
| `!torch.vtensor` must have known dtype (`hasDtype()`) | `"unsupported by backend contract: tensor with unknown dtype"` | "likely due to a missing transfer function in abstract_interp_lib_gen.py" |

### Allowed Types at the Backend Boundary

| Type | Notes |
|---|---|
| `!torch.vtensor<[d0,...,dN], dtype>` | Concrete rank and element type required |
| `!torch.int` | Scalar `int64` |
| `!torch.float` | Scalar `float64` |
| `!torch.bool` | Scalar boolean |
| `!torch.device` | Device specifier |
| `!torch.none` | Absent optional (pattern-matched statically) |
| `!torch.str` | String constant (pattern-matched statically) |
| `!torch.optional<T>` | Nullable wrapper around an allowed contained type |
| `!torch.list<T>` | Homogeneous list (e.g. convolution strides arrive as `!torch.list<int>`) |
| `!torch.tuple<T...>` | Heterogeneous tuple |

`NoneType`, `StringType`, `OptionalType`, `ListType`, and `TupleType` are permitted but only in a "pattern-matchable constant" role — backends are not expected to dynamically compute with them. For example, convolution stride values arrive as `!torch.list<int>` that are statically matched to constants.

### `VerifyBackendContractNoDecompositions` Pass

Also defined in [`lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp`](), this standalone pass marks all ops that `DecomposeComplexOps` handles as illegal via a `ConversionTarget`, then checks the module for any remaining violations — without running the full iterative loop. Useful for checking whether a backend contract IR has been inadvertently contaminated with undecomposed ops.

Sources: [`lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:29-300`]()

---

## TorchConversion Pipelines

Once IR satisfies the backend contract, three pipelines in [`lib/Dialect/TorchConversion/Transforms/Passes.cpp`]() lower it from `!torch.vtensor` + `torch.aten.*` ops to standard MLIR dialects.

**Backend Pipeline Overview**

```mermaid
flowchart LR
  BC["Backend Contract IR"]
  L["createTorchBackendToLinalgOnTensorsBackendPipeline\ntorch-backend-to-linalg-on-tensors-backend-pipeline"]
  T["createTorchBackendToTosaBackendPipeline\ntorch-backend-to-tosa-backend-pipeline"]
  S["createTorchBackendToStablehloBackendPipeline\ntorch-backend-to-stablehlo-backend-pipeline"]
  LO["linalg + tensor + arith + scf"]
  TO["TOSA ops"]
  SO["StableHLO ops"]

  BC --> L --> LO
  BC --> T --> TO
  BC --> S --> SO
```

Sources: [`lib/Dialect/TorchConversion/Transforms/Passes.cpp:45-160`]()

### `createTorchBackendToLinalgOnTensorsBackendPipeline`

Registered as `torch-backend-to-linalg-on-tensors-backend-pipeline`. Controlled by `LinalgOnTensorsBackendPipelineOptions` (field: `allowNonFinites`).

| Step | Pass | Purpose |
|---|---|---|
| 1 | `createRestructureNonConstantAxesPass()` | Fix non-constant dimension arguments passed to reduction ops |
| 2 | `createFuseQuantizedOpsPass()` | Fuse contiguous quantized op sequences before lowering |
| 3 | `createConvertTorchToTMTensorPass()` | Lower scatter / sort / attention ops to `TMTensor` dialect |
| 4 | `createCanonicalizerPass()` | Simplify after TMTensor lowering |
| 5 | `createConvertTorchToLinalgPass()` | Main bulk lowering to `linalg.generic` and `tensor.*` ops |
| 6 | `createConvertTorchToArithPass()` | Lower scalar arithmetic to `arith.*` |
| 7 | `createConvertTorchToSCFPass()` | Lower control flow to `scf.*` |
| 8 | `createConvertTorchToTensorPass()` | Lower remaining tensor ops |
| 9 | `FuncBackendTypeConversionPass` | Rewrite function signatures to standard types |
| 10 | `FinalizingBackendTypeConversionPass` | Finalize remaining `torch_c` cast ops |
| 11 | `VerifyLinalgOnTensorsBackendContractPass` | Assert the output is valid linalg-on-tensors IR |

### `createTorchBackendToTosaBackendPipeline`

Registered as `torch-backend-to-tosa-backend-pipeline`. Built only when `TORCH_MLIR_ENABLE_TOSA=ON`. Controlled by `TosaBackendPipelineOptions`.

Core pass sequence: `createConvertTorchToTosaPass()` → `FuncBackendTypeConversionPass` → `FinalizingBackendTypeConversionPass` → `VerifyTosaBackendContractPass`.

### `createTorchBackendToStablehloBackendPipeline`

Registered as `torch-backend-to-stablehlo-backend-pipeline`. Built only when `TORCH_MLIR_ENABLE_STABLEHLO=ON`. Controlled by `StablehloBackendPipelineOptions`.

Core pass sequence: `createConvertTorchToStablehloPass()` → StableHLO optimization passes (from `stablehlo/transforms/Passes.h`) → `FuncBackendTypeConversionPass` → `FinalizingBackendTypeConversionPass` → `VerifyStablehloBackendContractPass`.

Sources: [`lib/Dialect/TorchConversion/Transforms/Passes.cpp:45-160`](), [`lib/Dialect/TorchConversion/Transforms/CMakeLists.txt`]()

---

## Type Conversion Passes

Both passes are defined in [`lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp`]() and used by all three TorchConversion pipelines.

| Pass | Role |
|---|---|
| `FuncBackendTypeConversionPass` | Rewrites `func.func` signatures: `!torch.vtensor<S,T>` → `tensor<S×T>`, `!torch.int` → `i64`, `!torch.float` → `f64`, `!torch.bool` → `i1`. Also inserts `torch_c` cast ops for all uses. |
| `FinalizingBackendTypeConversionPass` | Resolves all `torch_c` cast ops inserted by the framework, removing them and completing the type transition throughout function bodies. |

Sources: [`lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp`](), [`include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h`]()

---

## Pass Summary

The following table maps all notable passes in this lowering flow to their source files.

| Pass | Source File | Stage |
|---|---|---|
| `PrepareForGlobalizeObjectGraph` | `PrepareForGlobalizeObjectGraph.cpp` | TorchScript preprocessing |
| `GlobalizeObjectGraph` | `GlobalizeObjectGraph.cpp` | TorchScript preprocessing |
| `InlineGlobalSlots` | `InlineGlobalSlots.cpp` | TorchScript preprocessing / Simplification |
| `AdjustCallingConventions` | `AdjustCallingConventions.cpp` | FX/Dynamo preprocessing |
| `ConvertTorchOnnxToTorch` | `TorchOnnxToTorch/` | ONNX preprocessing |
| `LowerToBackendContract` | `LowerToBackendContract.cpp` | Core iterative driver |
| `VerifyBackendContractNoDecompositions` | `LowerToBackendContract.cpp` | Contract verification |
| `ReduceOpVariants` | `ReduceOpVariants.cpp` | Simplification |
| `DecomposeComplexOps` | `DecomposeComplexOps.cpp` | Simplification |
| `MaximizeValueSemantics` | `MaximizeValueSemantics.cpp` | Simplification |
| `ScalarizeShapes` | `ScalarizeShapes.cpp` | Simplification |
| `FuseQuantizedOps` | `FuseQuantizedOps.cpp` | Linalg pipeline |
| `RestructureNonConstantAxes` | `RestructureNonConstantAxes.cpp` | Linalg pipeline |
| `FuncBackendTypeConversionPass` | `BackendTypeConversionPasses.cpp` | All TorchConversion pipelines |
| `FinalizingBackendTypeConversionPass` | `BackendTypeConversionPasses.cpp` | All TorchConversion pipelines |
| `VerifyLinalgOnTensorsBackendContractPass` | `VerifyLinalgOnTensorsBackendContract.cpp` | Linalg output verification |
| `VerifyTosaBackendContractPass` | `VerifyTosaBackendContract.cpp` | TOSA output verification |
| `VerifyStablehloBackendContractPass` | `VerifyStablehloBackendContract.cpp` | StableHLO output verification |

Sources: [`lib/Dialect/Torch/Transforms/CMakeLists.txt`](), [`lib/Dialect/TorchConversion/Transforms/CMakeLists.txt`]()

---

# Page: Frontend Systems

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

# Page: FX Importer

# FX Importer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [projects/pt1/python/torch_mlir/dynamo.py](projects/pt1/python/torch_mlir/dynamo.py)
- [projects/pt1/python/torch_mlir_e2e_test/linalg_on_tensors_backends/refbackend.py](projects/pt1/python/torch_mlir_e2e_test/linalg_on_tensors_backends/refbackend.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/diagonal.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/diagonal.py)
- [python/torch_mlir/extras/fx_decomp_util.py](python/torch_mlir/extras/fx_decomp_util.py)
- [python/torch_mlir/extras/fx_importer.py](python/torch_mlir/extras/fx_importer.py)
- [python/torch_mlir/fx.py](python/torch_mlir/fx.py)
- [pytorch-hash.txt](pytorch-hash.txt)
- [pytorch-requirements.txt](pytorch-requirements.txt)
- [test/Conversion/TorchOnnxToTorch/ops/if.mlir](test/Conversion/TorchOnnxToTorch/ops/if.mlir)
- [test/python/fx_importer/basic_test.py](test/python/fx_importer/basic_test.py)
- [test/python/fx_importer/custom_op_test.py](test/python/fx_importer/custom_op_test.py)
- [test/python/fx_importer/symbolic_shape_expr_test.py](test/python/fx_importer/symbolic_shape_expr_test.py)
- [test/python/fx_importer/v2.3/mutation_import.py](test/python/fx_importer/v2.3/mutation_import.py)
- [test/python/fx_importer/v2.3/types_test.py](test/python/fx_importer/v2.3/types_test.py)
- [torchvision-requirements.txt](torchvision-requirements.txt)

</details>



## Purpose and Scope

The FX Importer is torch-mlir's primary mechanism for importing PyTorch models into the Torch dialect via PyTorch's FX graph representation and `torch.export` API. It converts `torch.export.ExportedProgram` and `torch.fx.GraphModule` objects into MLIR modules containing operations in the Torch dialect.

This document covers the FX importer's architecture, entry points, import modes, and special features including mutation support, symbolic shapes, sparse tensors, and higher-order operators. For information about the ONNX import path, see [ONNX Importer](#3.2). For details on the Torch dialect operations themselves, see [Torch Dialect and Operations](#2.1).

**Sources:** [python/torch_mlir/extras/fx_importer.py:513-620](), [python/torch_mlir/fx.py:1-158]()

---

## Architecture Overview

The FX Importer operates in two main modes: **frozen program import** (for stateless models with parameters/buffers treated as constants) and **mutable program import** (for models requiring mutation tracking). Both paths convert PyTorch's FX graph representation into Torch dialect operations.

**Architecture diagram: from input to Torch dialect IR**

```mermaid
graph TB
    subgraph "Input Sources"
        NNModule["nn.Module"]
        ExpProg["torch.export.ExportedProgram"]
        GraphMod["torch.fx.GraphModule"]
    end

    subgraph "Convenience Layer (fx.py)"
        ExportAndImport["export_and_import()"]
        StatelessImport["stateless_fx_import()"]
    end

    subgraph "FxImporter Methods (fx_importer.py)"
        ImportProgram["import_program()"]
        ImportFrozen["import_frozen_program()"]
        ImportGraphModule["import_graph_module()"]
        ImportStateless["import_stateless_graph()"]
        ImportChildModules["_import_all_child_modules()"]
    end

    subgraph "Node Processing"
        GNI["GraphNodeImporter"]
        CC["ContextCache"]
        RT["RefTracker"]
        Hooks["FxImporterHooks"]
    end

    subgraph "Output"
        TorchDialect["Torch Dialect IR\n(func.func in MLIR Module)"]
    end

    NNModule -->|"torch.export.export()"| ExpProg
    NNModule --> GraphMod
    ExpProg --> ExportAndImport
    GraphMod --> StatelessImport
    GraphMod --> ImportGraphModule

    ExportAndImport -->|"experimental_support_mutation=True"| ImportProgram
    ExportAndImport -->|"default"| ImportFrozen
    StatelessImport --> ImportStateless

    ImportProgram --> ImportChildModules
    ImportChildModules -->|"child GraphModules"| ImportGraphModule

    ImportProgram --> GNI
    ImportFrozen --> GNI
    ImportGraphModule --> GNI
    ImportStateless --> GNI

    GNI --> CC
    GNI --> Hooks
    CC --> RT

    GNI --> TorchDialect
```

Sources: [python/torch_mlir/fx.py:70-157](), [python/torch_mlir/extras/fx_importer.py:513-878]()

---

## Entry Points

### Convenience Functions in `fx.py`

These functions are the recommended starting point for most use cases. They wrap `FxImporter` with sensible defaults and apply the standard lowering pipeline.

#### `export_and_import()`

Primary user-facing API. Combines `torch.export.export()`, decompositions, and MLIR import.

| Parameter | Default | Description |
|---|---|---|
| `f` | — | `nn.Module` or pre-exported `ExportedProgram` |
| `experimental_support_mutation` | `False` | Routes to `import_program()` when `True`; otherwise `import_frozen_program()` |
| `import_symbolic_shape_expressions` | `False` | Emits `torch.symbolic_int` / `torch.bind_symbolic_shape` ops |
| `dynamic_shapes` | `None` | Dynamic dimension constraints using `torch.export.Dim` |
| `decomposition_table` | `None` | Custom op decompositions; defaults to `get_decomposition_table()` |
| `func_name` | `"main"` | Name of the generated `func.func` |
| `output_type` | `OutputType.RAW` | Controls lowering depth after import |

**Flow:**
1. If input is `nn.Module`, calls `torch.export.export()`
2. Applies `ExportedProgram.run_decompositions()` with decomposition table
3. Calls `import_program()` or `import_frozen_program()` on an `FxImporter`
4. Applies `torchdynamo-export-to-torch-backend-pipeline` based on `output_type`

Sources: [python/torch_mlir/fx.py:89-154](), [test/python/fx_importer/basic_test.py:42-65]()

#### `stateless_fx_import()`

Directly imports a `torch.fx.GraphModule` without `torch.export`. Used for AOT compilation workflows (e.g., as a TorchDynamo backend via `aot_autograd`). Calls `FxImporter.import_stateless_graph()` on the raw `Graph` object.

Sources: [python/torch_mlir/fx.py:157-187](), [test/python/fx_importer/basic_test.py:156-179]()

---

### FxImporter Import Methods

The `FxImporter` class exposes four import methods. The first two operate on `ExportedProgram`; the latter two operate on `GraphModule` or `Graph`.

| Method | Input Type | Mutation Tracking | Primary Use |
|---|---|---|---|
| `import_program()` | `ExportedProgram` | Yes | Mutable programs (PyTorch 2.3+) |
| `import_frozen_program()` | `ExportedProgram` | No | Stateless / inference programs |
| `import_graph_module()` | `GraphModule` | No | Nested child graphs (HOPs), or direct import |
| `import_stateless_graph()` | `Graph` | No | Raw FX graph import (TorchDynamo path) |

All four methods return an MLIR `Operation` representing the imported `func.func`.

Sources: [python/torch_mlir/extras/fx_importer.py:592-878]()

---

## Core Components

### `FxImporter` Class

`FxImporter` is the central coordinator. It owns the MLIR context and module, and delegates node-by-node work to `GraphNodeImporter`.

**Class diagram: FxImporter internal state**

```mermaid
graph LR
    subgraph "FxImporter (fx_importer.py:513)"
        c["_c: Context"]
        m["_m: Module"]
        cc["_cc: ContextCache"]
        st["symbol_table: SymbolTable"]
        pat["_py_attr_tracker: RefTracker"]
        hooks["_hooks: FxImporterHooks"]
        gm2fn["_graph_module_to_func_name: Dict[int,str]"]
    end

    subgraph "Per-Import Work"
        GNI["GraphNodeImporter"]
    end

    subgraph "Methods"
        ip["import_program()"]
        ifp["import_frozen_program()"]
        igm["import_graph_module()"]
        isg["import_stateless_graph()"]
        iacm["_import_all_child_modules()"]
    end

    ip --> iacm
    iacm -->|"child GraphModules"| igm
    ip --> GNI
    ifp --> GNI
    igm --> GNI
    isg --> GNI

    c --> GNI
    cc --> GNI
    st --> GNI
    hooks --> GNI
    pat --> cc
```

**Key constructor parameters:**

| Parameter | Description |
|---|---|
| `module` | Existing MLIR `Module` to import into (optional) |
| `context` | Existing MLIR `Context` (optional; created if neither provided) |
| `config_check` | Validates required dialects are registered (`builtin`, `func`, `torch`) |
| `py_attr_tracker` | `RefTracker` for deduplicating live `torch.Tensor` objects across imports |
| `hooks` | `FxImporterHooks` instance for customization |

The `_graph_module_to_func_name` dict and `_func_name_counter` handle naming collision avoidance when multiple nested child graphs are imported into the same module.

Sources: [python/torch_mlir/extras/fx_importer.py:513-572]()

### GraphNodeImporter

The `GraphNodeImporter` class performs the actual node-by-node translation of FX graph nodes into MLIR operations.

**Node Type Handling:**

| FX Node Op | Handler Method | Description |
|------------|----------------|-------------|
| `placeholder` | Skipped or bound | Function arguments |
| `call_function` | `import_node()` | Standard operations |
| `get_attr` | `import_frozen_node()` | Attribute access (frozen path) |
| `output` | `return_node_values()` | Function returns |
| Higher-order ops | `import_hop_*()` | Special HOP handlers |

**Core Methods:**
- `import_node()`: Main dispatch for `call_function` nodes
- `import_constant()`: Materializes constants as `torch.vtensor.literal`
- `import_mutable_to_vtensor()`: Handles mutation boundaries with `torch.copy.to_vtensor`
- `import_nodes()`: Batch processes graph nodes

**Sources:** [python/torch_mlir/extras/fx_importer.py:1005-1960]()

### ContextCache

The `ContextCache` class handles type conversions, metadata tracking, and caching of MLIR constructs.

**Key Responsibilities:**

```mermaid
graph LR
    subgraph "ContextCache Functions"
        TypeConversion["Type Conversion<br/>node_val_to_type()<br/>tensor_metadata_to_type()"]
        SymbolicShapes["Symbolic Shapes<br/>set_symbolic_guards()<br/>get_symbolic_shape_map()"]
        Locations["Source Locations<br/>get_node_location()"]
        Constants["Constant Materialization<br/>tensor_to_vtensor_literal()"]
    end
    
    PyTorchMeta["PyTorch Metadata<br/>TensorMetadata<br/>FakeTensor"] --> TypeConversion
    ExportedProgram["ExportedProgram<br/>RangeConstraints"] --> SymbolicShapes
    FXNode["FX Node<br/>stack_trace"] --> Locations
    TorchTensor["torch.Tensor"] --> Constants
    
    TypeConversion --> MLIRTypes["MLIR Types<br/>!torch.vtensor<br/>!torch.tensor"]
    SymbolicShapes --> MLIRSymbolic["torch.symbolic_int<br/>torch.bind_symbolic_shape"]
    Locations --> MLIRLoc["MLIR Location"]
    Constants --> MLIRLiteral["torch.vtensor.literal"]
```

**Sources:** [python/torch_mlir/extras/fx_importer.py:1962-2361]()

---

## Import Modes

### Frozen Program Import

Frozen import treats all parameters, buffers, and lifted constants as immutable `!torch.vtensor` values materialized as `torch.vtensor.literal` operations.

**Method:** `FxImporter.import_frozen_program()`

**Characteristics:**
- All external tensors become graph constants
- No mutation tracking required
- Simpler IR, suitable for inference
- Default mode in `export_and_import()`

**Example IR Structure:**
```mlir
func.func @main(%arg0: !torch.vtensor<[3,4],f32>) -> !torch.vtensor<[3,4],f32> {
  // Parameters and buffers as literals
  %param = torch.vtensor.literal(dense<...> : tensor<1x1xf32>) : !torch.vtensor<[1,1],f32>
  %buffer = torch.vtensor.literal(dense_resource<...> : tensor<3x1xf32>) : !torch.vtensor<[3,1],f32>
  
  // Operations on immutable tensors
  %0 = torch.aten.tanh %arg0 : !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
  %1 = torch.aten.mul.Tensor %0, %param : !torch.vtensor<[3,4],f32>, !torch.vtensor<[1,1],f32> -> !torch.vtensor<[3,4],f32>
  return %1 : !torch.vtensor<[3,4],f32>
}
```

**Sources:** [python/torch_mlir/extras/fx_importer.py:879-978](), [test/python/fx_importer/basic_test.py:42-65]()

### Mutable Program Import

Mutable import tracks mutations through `!torch.tensor` (mutable reference) types and explicit copy/overwrite operations.

**Method:** `FxImporter.import_program()`

**Characteristics:**
- Mutated inputs/buffers use `!torch.tensor` type
- Conversion boundaries marked with `torch.copy.to_vtensor`
- Stores via `torch.overwrite.tensor.contents`
- Requires PyTorch 2.3+ for correct mutation metadata

**Example IR Structure:**
```mlir
func.func @main(%arg0: !torch.vtensor<[3,4],f32>, %arg1: !torch.tensor<[3,4],f32>) -> !torch.vtensor<[3,4],f32> {
  // Convert mutable tensor to value tensor for operations
  %0 = torch.copy.to_vtensor %arg1 : !torch.vtensor<[3,4],f32>
  
  // Perform mutation
  %1 = torch.aten.mul.Tensor %0, %arg0 : !torch.vtensor<[3,4],f32>, !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
  
  // Write back mutation
  torch.overwrite.tensor.contents %1 overwrites %arg1 : !torch.vtensor<[3,4],f32>, !torch.tensor<[3,4],f32>
  
  // Continue with result
  %2 = torch.aten.mul.Tensor %arg0, %1 : !torch.vtensor<[3,4],f32>, !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
  return %2 : !torch.vtensor<[3,4],f32>
}
```

**Input/Output Binding:**

The `import_program()` method processes `ExportedProgram.graph_signature` to identify:

| InputKind | Handling |
|-----------|----------|
| `USER_INPUT` | Function argument, may be mutable `!torch.tensor` |
| `PARAMETER` | Lazy-bound via `lazy_import_parameter()` |
| `BUFFER` | Lazy-bound via `lazy_import_buffer()` |
| `CONSTANT_TENSOR` | Inlined as constant |

| OutputKind | Handling |
|------------|----------|
| `USER_OUTPUT` | Returned from function |
| `BUFFER_MUTATION` | Triggers `store_produced_value()` hook |

**Sources:** [python/torch_mlir/extras/fx_importer.py:592-854](), [test/python/fx_importer/v2.3/mutation_import.py:63-87]()

---

## Special Features

### Symbolic Shape Expressions

When `import_symbolic_shape_expressions=True`, the importer materializes symbolic dimension constraints as MLIR operations.

**Generated Operations:**
- `torch.symbolic_int`: Declares a symbolic integer with min/max bounds
- `torch.bind_symbolic_shape`: Associates symbolic expressions with tensor shapes via affine maps

**Example:**
```mlir
func.func @main(%arg0: !torch.vtensor<[?,?,3],f32>, %arg1: !torch.vtensor<[?,?,3],f32>) -> !torch.vtensor<[?,?,3],f32> {
  // Symbolic dimension declarations
  %s0 = torch.symbolic_int "s0" {min_val = 5, max_val = 10} : !torch.int
  %s1 = torch.symbolic_int "s1" {min_val = 2, max_val = 100} : !torch.int
  
  // Bind symbols to tensor shapes
  torch.bind_symbolic_shape %arg0, [%s1, %s0], affine_map<()[s0, s1] -> (s1, s0, 3)> : !torch.vtensor<[?,?,3],f32>
  torch.bind_symbolic_shape %arg1, [%s0, %s1], affine_map<()[s0, s1] -> (s0, s1, 3)> : !torch.vtensor<[?,?,3],f32>
  
  // Operations preserve symbolic relationships
  %0 = torch.aten.cat %arg0, %arg1, ... : ... -> !torch.vtensor<[?,?,3],f32>
  torch.bind_symbolic_shape %0, [%s1, %s0], affine_map<()[s0, s1] -> (s1 + s0, 3)> : !torch.vtensor<[?,?,3],f32>
  
  return %0 : !torch.vtensor<[?,?,3],f32>
}
```

**Implementation:** `ContextCache` maintains a mapping from PyTorch's `sympy.Symbol` objects to MLIR `torch.symbolic_int` operations, and generates affine maps using `sympy_expr_to_semi_affine_expr()`.

**Sources:** [python/torch_mlir/extras/fx_importer.py:330-386](), [python/torch_mlir/extras/fx_importer.py:2171-2361](), [test/python/fx_importer/symbolic_shape_expr_test.py:25-81]()

### Sparse Tensor Support

The FX importer supports PyTorch's sparse tensor layouts: COO, CSR, CSC, BSR, and BSC.

**Sparse Encoding Generation:**

The `sparsity_encoding()` function generates MLIR sparse tensor encoding attributes:

```python
def sparsity_encoding(t: torch.Tensor) -> str:
    # Maps torch.sparse_coo -> COO encoding
    # Maps torch.sparse_csr -> compressed row storage
    # Maps torch.sparse_csc -> compressed column storage
    # Maps torch.sparse_bsr/bsc -> blocked storage
    ...
    return f"#sparse_tensor.encoding<{{map=({dims})->({lvls}),posWidth={posw},crdWidth={crdw}}}>"
```

**Example Sparse Tensor Type:**
```mlir
!torch.vtensor<[10,20],f32,#sparse_tensor.encoding<{
  map=(d0,d1)->(d0:dense,d1:compressed),
  posWidth=64,
  crdWidth=64
}>>
```

**Sources:** [python/torch_mlir/extras/fx_importer.py:389-445]()

### Custom Operations

Custom operations registered via `torch.library.Library` are imported as `torch.operator` ops with the namespace and operation name preserved.

**Example:**
```python
m = Library("my_library", "DEF")
m.define("custom_op(Tensor x, Tensor y) -> Tensor")

# Imports as:
# %0 = torch.operator "torch.my_library.custom_op"(%arg0, %arg1) : 
#      (!torch.vtensor<[?,3],f32>, !torch.vtensor<[?,3],f32>) -> !torch.vtensor<[?,3],f32>
```

Custom operations maintain their symbolic shape expressions when available.

**Sources:** [test/python/fx_importer/custom_op_test.py:23-87]()

### Higher-Order Operators

The FX importer handles PyTorch's higher-order operators (HOPs) like `while_loop`, `cond`, and `flex_attention` by recursively importing nested graph modules.

#### while_loop

Imports as `torch.prim.Loop` with body and condition functions:

```mlir
// Helper functions imported first
func.func private @while_loop_cond_graph_0(%arg0: !torch.vtensor<[],si64>, %arg1: !torch.vtensor<[4,4],f32>) 
    -> !torch.vtensor<[],i1> {
  %0 = torch.aten.lt.Scalar %arg0, %int3 : !torch.vtensor<[],si64>, !torch.int -> !torch.vtensor<[],i1>
  return %0 : !torch.vtensor<[],i1>
}

func.func private @while_loop_body_graph_0(%arg0: !torch.vtensor<[],si64>, %arg1: !torch.vtensor<[4,4],f32>) 
    -> (!torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>) {
  %0 = torch.aten.add.Scalar %arg0, %int1 : !torch.vtensor<[],si64>, !torch.int -> !torch.vtensor<[],si64>
  %1 = torch.aten.mul.Tensor %arg1, %arg1 : !torch.vtensor<[4,4],f32>, !torch.vtensor<[4,4],f32> -> !torch.vtensor<[4,4],f32>
  return %0, %1 : !torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>
}

// Main function uses torch.prim.Loop
func.func @main(%arg0: !torch.vtensor<[4,4],f32>) -> (!torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>) {
  %init = torch.vtensor.literal(dense<0> : tensor<si64>) : !torch.vtensor<[],si64>
  %cond = call @while_loop_cond_graph_0(%init, %arg0) : (...) -> !torch.vtensor<[],i1>
  %bool = torch.aten.Bool.Tensor %cond : !torch.vtensor<[],i1> -> !torch.bool
  %max_iter = torch.constant.int 9223372036854775807
  %result:2 = torch.prim.Loop %max_iter, %bool, init(%init, %arg0) {
  ^bb0(%iter: !torch.int, %i: !torch.vtensor<[],si64>, %x: !torch.vtensor<[4,4],f32>):
    %body_result:2 = call @while_loop_body_graph_0(%i, %x) : (...) -> (!torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>)
    %cond_result = call @while_loop_cond_graph_0(%body_result#0, %body_result#1) : (...) -> !torch.vtensor<[],i1>
    %bool_result = torch.aten.Bool.Tensor %cond_result : !torch.vtensor<[],i1> -> !torch.bool
    torch.prim.Loop.condition %bool_result, iter(%body_result#0, %body_result#1 : !torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>)
  } : (!torch.int, !torch.bool, !torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>) -> (!torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>)
  return %result#0, %result#1 : !torch.vtensor<[],si64>, !torch.vtensor<[4,4],f32>
}
```

#### flex_attention

Imports as `torch.hop_flex_attention` with score_mod and mask_mod function references:

```mlir
func.func private @sdpa_score0(%score: !torch.vtensor<[],f32>, ...) -> !torch.vtensor<[],f32> {
  %0 = torch.aten.tanh %score : !torch.vtensor<[],f32> -> !torch.vtensor<[],f32>
  return %0 : !torch.vtensor<[],f32>
}

func.func private @sdpa_mask0(%batch: !torch.vtensor<[],si32>, ...) -> !torch.vtensor<[],i1> {
  // Auto-generated mask function
  ...
}

func.func @main(%q: !torch.vtensor<[4,8,1024,64],f32>, %k: !torch.vtensor<[4,8,1024,64],f32>, %v: !torch.vtensor<[4,8,1024,64],f32>) 
    -> !torch.vtensor<[4,8,1024,64],f32> {
  %scale = torch.constant.float 1.0
  %return_lse = torch.constant.bool false
  %return_max = torch.constant.bool false
  
  %output, %lse, %max_scores = torch.hop_flex_attention %q, %k, %v, %scale, %return_lse, %return_max 
    {mask_mod_fn = @sdpa_mask0, score_mod_fn = @sdpa_score0} : 
    (!torch.vtensor<[4,8,1024,64],f32>, !torch.vtensor<[4,8,1024,64],f32>, !torch.vtensor<[4,8,1024,64],f32>, 
     !torch.float, !torch.bool, !torch.bool) -> 
    (!torch.vtensor<[4,8,1024,64],f32>, !torch.vtensor<[4,8,1024],f32>, !torch.vtensor<[4,8,1024],f32>)
  
  return %output : !torch.vtensor<[4,8,1024,64],f32>
}
```

**Implementation:** Before importing the parent graph's nodes, `import_program()` calls `_import_all_child_modules()`, which iterates over `module.named_children()` and calls `import_graph_module()` for each child `GraphModule`. This ensures all helper functions (condition/body graphs, score/mask mods) are available in the symbol table before the parent graph references them.

Sources: [python/torch_mlir/extras/fx_importer.py:833-877](), [test/python/fx_importer/basic_test.py:209-252](), [test/python/fx_importer/basic_test.py:254-332]()

---

## Type System and Conversions

### PyTorch to MLIR Type Mapping

The FX importer maintains comprehensive mappings from PyTorch types to MLIR types:

```mermaid
graph LR
    subgraph "PyTorch Types"
        TorchDtype["torch.dtype<br/>torch.float32<br/>torch.int64<br/>torch.complex64<br/>torch.float8_e5m2<br/>..."]
        TorchLayout["torch.layout<br/>torch.strided<br/>torch.sparse_coo<br/>torch.sparse_csr<br/>..."]
        TorchMemFormat["torch.memory_format<br/>torch.contiguous_format<br/>torch.channels_last<br/>..."]
    end
    
    subgraph "MLIR Types"
        MLIRDtype["MLIR Element Types<br/>f32, si64, i1<br/>complex<f32><br/>f8E5M2<br/>..."]
        MLIRSparse["Sparse Encoding<br/>#sparse_tensor.encoding"]
        MLIRTensor["Tensor Types<br/>!torch.vtensor<br/>!torch.tensor"]
    end
    
    TorchDtype -->|TORCH_DTYPE_TO_MLIR_TYPE| MLIRDtype
    TorchLayout -->|sparsity_encoding| MLIRSparse
    TorchMemFormat -->|TORCH_MEMORY_FORMAT_TO_INT| MLIRDtype
    
    MLIRDtype --> MLIRTensor
    MLIRSparse --> MLIRTensor
```

**Dtype Conversion Tables:**

The importer defines several mapping dictionaries at module level:

```python
TORCH_DTYPE_TO_MLIR_TYPE_ASM = {
    torch.float32: "f32",
    torch.int64: "si64",
    torch.bool: "i1",
    torch.complex64: "complex<f32>",
    torch.float8_e5m2: "f8E5M2",
    # ... ~20 total mappings
}

TORCH_DTYPE_TO_MLIR_TYPE = {
    torch.float32: lambda: F32Type.get(),
    torch.int64: lambda: IntegerType.get_signed(64),
    torch.bool: lambda: IntegerType.get_signless(1),
    # ... callables for creating MLIR types
}

TORCH_DTYPE_TO_INT = {
    torch.float32: 6,
    torch.int64: 4,
    # ... for torch.aten.dtype.int operations
}

TORCH_LAYOUT_TO_INT = {
    torch.strided: 0,
    torch.sparse_coo: 1,
    torch.sparse_csr: 2,
    # ... for torch.aten.layout operations
}
```

**Sources:** [python/torch_mlir/extras/fx_importer.py:150-272]()

### Constant Tensor Materialization

Constants are materialized using one of two approaches:

1. **Inline Constants (small tensors):** `torch.vtensor.literal` with `DenseElementsAttr`
2. **Resource Constants (large tensors):** `torch.vtensor.literal` with `DenseResourceElementsAttr`

The `ContextCache.tensor_to_vtensor_literal()` method handles this conversion, using `RefTracker` to ensure tensor deduplication across the module.

**Sources:** [python/torch_mlir/extras/fx_importer.py:2253-2293]()

---

## Hooks and Customization

The `FxImporterHooks` class allows users to customize import behavior for specialized scenarios like external buffer management or custom constant resolution.

### Hook Interface

```python
class FxImporterHooks:
    def prepare_module(self, module_op: Operation):
        """Prepare the MLIR module (e.g., enable unregistered dialects)"""
        pass
    
    def resolve_literal(self, gni: GraphNodeImporter, literal: Any, info: Optional[InputInfo]) -> Optional[Value]:
        """Override literal value resolution"""
        return None
    
    def resolve_input(self, gni: GraphNodeImporter, value: Any, info: InputInfo) -> Optional[Value]:
        """Override parameter/buffer resolution"""
        return None
    
    def store_produced_value(self, gni: GraphNodeImporter, py_value: Any, produced_ir_value: Any, info: InputInfo):
        """Handle storing mutations (for buffer/parameter updates)"""
        raise NotImplementedError(...)
```

### Custom Buffer Management Example

```python
class ExternalBufferHooks(fx.FxImporterHooks):
    def prepare_module(self, module_op: Operation):
        module_op.context.allow_unregistered_dialects = True
    
    def resolve_input(self, gni, value, info):
        # Import buffers as external references
        return Operation.create(
            "my_dialect.import_buffer",
            results=[info.ir_type],
            attributes={"name": StringAttr.get(info.input_spec.target)},
        ).result
    
    def store_produced_value(self, gni, py_value, produced_ir_value, info):
        # Store mutations back to external buffers
        Operation.create(
            "my_dialect.store_buffer",
            operands=[produced_ir_value],
            attributes={"name": StringAttr.get(info.input_spec.target)},
        )

# Usage
m = fx.export_and_import(
    model, 
    input_tensor,
    experimental_support_mutation=True,
    hooks=ExternalBufferHooks()
)
```

**Generated IR:**
```mlir
func.func @main(%arg0: !torch.vtensor<[3,4],f32>) -> !torch.vtensor<[3,4],f32> {
  // Custom import operation
  %buffer = "my_dialect.import_buffer"() {name = "buffer"} : () -> !torch.vtensor<[3,4],f32>
  
  // Mutation
  %result = torch.aten.mul.Tensor %buffer, %arg0 : !torch.vtensor<[3,4],f32>, !torch.vtensor<[3,4],f32> -> !torch.vtensor<[3,4],f32>
  
  // Custom store operation
  "my_dialect.store_buffer"(%result) {name = "buffer"} : (!torch.vtensor<[3,4],f32>) -> ()
  
  return %arg0 : !torch.vtensor<[3,4],f32>
}
```

**Sources:** [python/torch_mlir/extras/fx_importer.py:470-510](), [test/python/fx_importer/v2.3/mutation_import.py:131-173]()

---

## Implementation Details

### Symbolic Operation Translation

PyTorch versions <=2.1.0 use type-ambiguous symbolic operations like `torch.ops.aten.sym_size`, while later versions provide typed variants like `torch.ops.aten.sym_size.int`. The importer normalizes these:

```python
if _IS_TORCH_2_1_OR_EARLIER:
    SYMBOLIC_OP_TO_TORCH_OP = {
        (torch.ops.aten.sym_size, 2): torch.ops.aten.size.int,  # len(args) == 2
        (torch.ops.aten.sym_size, 1): torch.ops.aten.size.default,
    }
else:
    SYMBOLIC_OP_TO_TORCH_OP = {
        torch.ops.aten.sym_size.int: torch.ops.aten.size.int,
        torch.ops.aten.sym_size.default: torch.ops.aten.size.default,
    }
```

**Sources:** [python/torch_mlir/extras/fx_importer.py:289-321]()

### ConstantArgument Support

Starting in PyTorch 2.6+, `ExportedProgram` supports `ConstantArgument` in input/output specifications for compile-time constant values (scalars, strings, etc.). The importer materializes these as appropriate `torch.constant.*` operations.

**Supported ConstantArgument Types:**
- `float`: `torch.constant.float`
- `int`: `torch.constant.int`
- `str`: `torch.constant.str`
- `bool`: `torch.constant.bool`
- `None`: `torch.constant.none`

**Sources:** [test/python/fx_importer/v2.3/mutation_import.py:176-280]()

### Decomposition Pipeline

The `get_decomposition_table()` utility provides default decompositions for operations not directly supported by torch-mlir backends:

```python
DEFAULT_DECOMPOSITIONS = [
    torch.ops.aten.native_layer_norm,
    torch.ops.aten._native_batch_norm_legit_functional,
    torch.ops.aten.masked_fill.Tensor,
    torch.ops.aten.addmm,
    torch.ops.aten.grid_sampler_2d,
    torch.ops.aten._scaled_dot_product_flash_attention_for_cpu,
    # ... ~50 operations total
]
```

These decompositions are applied via `ExportedProgram.run_decompositions()` before import.

**Sources:** [python/torch_mlir/extras/fx_decomp_util.py:1-58]()

---

# Page: ONNX Importer

# ONNX Importer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h](include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h)
- [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h](include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h)
- [lib/Conversion/TorchOnnxToTorch/CMakeLists.txt](lib/Conversion/TorchOnnxToTorch/CMakeLists.txt)
- [lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp](lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp)
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp](lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp)
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp](lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp)
- [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp](lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp)
- [lib/Conversion/TorchOnnxToTorch/OnnxRecurrentLayerOpExpanders.cpp](lib/Conversion/TorchOnnxToTorch/OnnxRecurrentLayerOpExpanders.cpp)
- [lib/Conversion/TorchOnnxToTorch/Utils.cpp](lib/Conversion/TorchOnnxToTorch/Utils.cpp)
- [test/Conversion/TorchOnnxToTorch/ops/lstm.mlir](test/Conversion/TorchOnnxToTorch/ops/lstm.mlir)
- [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir](test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir)
- [test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir](test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir)
- [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir](test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir)

</details>



## Purpose and Scope

The ONNX Importer converts ONNX (Open Neural Network Exchange) models into torch-mlir's Torch dialect. This provides one of the three primary entry points into torch-mlir, allowing models exported from frameworks like ONNX Runtime to be compiled through torch-mlir's backend conversion pipelines.

For information about the FX-based PyTorch importer, see [FX Importer](#3.1). For information about backend conversions from Torch dialect, see [Conversion Pipelines](#4).

**Sources:** [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:1-30](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:1-20]()

## Architecture Overview

The ONNX importer is implemented as a pattern-based rewrite system that transforms `torch.operator` operations representing ONNX ops into native Torch dialect operations. The conversion is organized by operator domain and alphabetically partitioned for maintainability.

```mermaid
graph TB
    subgraph "ONNX Model"
        ONNX["ONNX Graph<br/>(onnx.GraphProto)"]
    end
    
    subgraph "Torch-MLIR Importer"
        TorchOp["torch.operator ops<br/>(generic ONNX ops)"]
        OpBinder["OpBinder<br/>Pattern matcher"]
        Patterns["OnnxCustomOpConversionPattern<br/>Pattern registry"]
    end
    
    subgraph "Conversion Files"
        AtoF["DefaultDomainAtoF.cpp<br/>Abs, Add, ArgMax, etc."]
        GtoP["DefaultDomainGtoP.cpp<br/>Gather, Gemm, LSTM, etc."]
        QtoZ["DefaultDomainQtoZ.cpp<br/>QuantizeLinear, Relu, etc."]
        MSDomain["ComMicrosoftDomain.cpp<br/>RotaryEmbedding, GroupQueryAttention"]
    end
    
    subgraph "Torch Dialect"
        TorchDialect["Torch Operations<br/>aten.*, prim.*, etc."]
    end
    
    ONNX --> TorchOp
    TorchOp --> OpBinder
    OpBinder --> Patterns
    Patterns --> AtoF
    Patterns --> GtoP
    Patterns --> QtoZ
    Patterns --> MSDomain
    AtoF --> TorchDialect
    GtoP --> TorchDialect
    QtoZ --> TorchDialect
    MSDomain --> TorchDialect
```

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:136-148](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:30-32](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:249-251](), [lib/Conversion/TorchOnnxToTorch/CMakeLists.txt:1-22]()

### File Organization

| File | Operators Covered | Purpose |
|------|------------------|---------|
| `DefaultDomainAtoF.cpp` | Abs, Add, And, ArgMax, ArgMin, Asin, Atan, etc. | Default ONNX domain operators A–F |
| `DefaultDomainGtoP.cpp` | Gather, Gemm, Gelu, GridSample, GRU, If, LSTM, Loop, MatMul, etc. | Default ONNX domain operators G–P |
| `DefaultDomainQtoZ.cpp` | QuantizeLinear, QLinearConv, QLinearMatMul, Relu, Round, RNN, etc. | Default ONNX domain operators Q–Z, including quantized ops |
| `OnnxRecurrentLayerOpExpanders.cpp` | LSTM, GRU, RNN (expansion logic) | Recurrent layer expanders (`OnnxLstmExpander`, `OnnxGruExpander`, `OnnxRnnExpander`) |
| `ComMicrosoftDomain.cpp` | RotaryEmbedding, SimplifiedLayerNormalization, SkipSimplifiedLayerNormalization | Microsoft-specific ONNX domain extensions (`com.microsoft`) |
| `Patterns.h` | `OpBinder`, pattern infrastructure | Core pattern matching framework |
| `Utils.h`, `Utils.cpp` | Helper functions | Shared utilities for conversions |

Sources: [lib/Conversion/TorchOnnxToTorch/CMakeLists.txt:1-22](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:136-148](), [lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp:20-22](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h:51-56]()

## Pattern Registration System

Patterns are registered using the `OnnxCustomOpConversionPattern` class, which provides a fluent API for mapping ONNX operators to conversion functions. Each pattern specifies an operator name, version number, and a lambda that performs the conversion.

```mermaid
graph LR
    subgraph "Pattern Registration"
        PopulateFunc["populateDefaultDomainAtoF()<br/>populateDefaultDomainGtoP()<br/>populateDefaultDomainQtoZ()"]
        Registry["OnnxCustomOpConversionPattern"]
    end
    
    subgraph "Pattern Definition"
        OnOp["patterns.onOp()"]
        OpName["Operator name<br/>(e.g., 'Add')"]
        Version["Version number<br/>(e.g., 7)"]
        Lambda["Conversion lambda<br/>OpBinder + Rewriter"]
    end
    
    subgraph "Pattern Execution"
        Match["Match torch.operator op"]
        Extract["Extract operands/attributes"]
        Convert["Create Torch ops"]
        Replace["Replace original op"]
    end
    
    PopulateFunc --> Registry
    Registry --> OnOp
    OnOp --> OpName
    OnOp --> Version
    OnOp --> Lambda
    Lambda --> Match
    Match --> Extract
    Extract --> Convert
    Convert --> Replace
```

Each populate function follows the same convention. `populateDefaultDomainQtoZ` additionally accepts a `const OnnxTorchToTorchOptions &options` parameter to support conversion options such as quantization behavior.

**Example Pattern Registration:**

The following excerpt from `DefaultDomainAtoF.cpp` illustrates the standard pattern form — bind operands/attributes, fail if binding fails, then emit the replacement op:

[lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:150-163]()

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:136-163](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:249-252](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:1-35]()

## OpBinder API

The `OpBinder` class provides a high-level API for extracting operands, attributes, and result types from ONNX operations. It uses a failure-based pattern matching approach where methods return `ParseResult` to enable easy chaining.

```mermaid
graph TB
    subgraph "OpBinder"
        OpBinderClass["OpBinder"]
        Operation["Operation* op"]
    end
    
    subgraph "Operand Methods"
        TensorOp["tensorOperand(Value&)<br/>tensorOperands(Value&, Value&)"]
        TensorList["tensorOperandsList(SmallVector&)"]
        TensorAtIdx["tensorOperandAtIndex(Value&, int64_t)"]
    end
    
    subgraph "Attribute Methods"
        S64Int["s64IntegerAttr(int64_t&, StringRef)"]
        S64Bool["s64BoolAttr(bool&, StringRef)"]
        F32Float["f32FloatAttr(float&, StringRef)"]
        IntArray["s64IntegerArrayAttr(SmallVector&)"]
    end
    
    subgraph "Result Type Methods"
        TensorResult["tensorResultType(ValueTensorType&)"]
        TensorResults["tensorResultTypes(SmallVector&)"]
        OptResult["optionalTensorResultType()"]
    end
    
    subgraph "Region Methods"
        GetRegion["getRegionAtIndex(Region*&, int64_t)"]
    end
    
    OpBinderClass --> Operation
    OpBinderClass --> TensorOp
    OpBinderClass --> TensorList
    OpBinderClass --> TensorAtIdx
    OpBinderClass --> S64Int
    OpBinderClass --> S64Bool
    OpBinderClass --> F32Float
    OpBinderClass --> IntArray
    OpBinderClass --> TensorResult
    OpBinderClass --> TensorResults
    OpBinderClass --> OptResult
    OpBinderClass --> GetRegion
```

**Common Usage Pattern:**

```cpp
// Typical pattern for a binary operator
[](OpBinder binder, ConversionPatternRewriter &rewriter) {
  Torch::ValueTensorType resultType;
  Value lhs, rhs;
  
  // Chain failure checks - if any fail, pattern doesn't match
  if (binder.tensorOperands(lhs, rhs) ||
      binder.tensorResultType(resultType))
    return failure();
  
  // Extract optional attributes with defaults
  int64_t keepDims;
  if (binder.s64BoolAttr(keepDims, "keepdims", true))
    return failure();
  
  // Perform conversion...
  return success();
}
```

Sources: [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:31-100](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:223-248]()

### Key OpBinder Methods

| Method | Purpose | Return |
|--------|---------|--------|
| `tensorOperand(Value&)` | Extract single tensor operand | `ParseResult` |
| `tensorOperands(Value&, Value&)` | Extract two tensor operands | `ParseResult` |
| `tensorOperandAtIndex(Value&, int64_t)` | Extract operand at specific index | `ParseResult` |
| `tensorResultType(ValueTensorType&)` | Extract result tensor type | `ParseResult` |
| `s64IntegerAttr(int64_t&, StringRef, int64_t)` | Extract integer attribute with default | `ParseResult` |
| `s64BoolAttr(bool&, StringRef, bool)` | Extract boolean attribute with default | `ParseResult` |
| `f32FloatAttr(float&, StringRef, float)` | Extract float attribute with default | `ParseResult` |
| `s64IntegerArrayAttr(SmallVector&, StringRef, ArrayRef)` | Extract array attribute with defaults | `ParseResult` |
| `getRegionAtIndex(Region*&, int64_t)` | Extract region (for control flow) | `ParseResult` |

Sources: [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:40-100](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Patterns.h:249-342]()

## Conversion Patterns

### Elementwise Operations

Elementwise operations typically have a straightforward one-to-one mapping from ONNX to Torch dialect operations.

```mermaid
graph LR
    subgraph "ONNX Operations"
        ONNXAdd["onnx.Add"]
        ONNXMul["onnx.Mul"]
        ONNXAbs["onnx.Abs"]
        ONNXRelu["onnx.Relu"]
    end
    
    subgraph "Torch Operations"
        AtenAdd["aten.add.Tensor"]
        AtenMul["aten.mul.Tensor"]
        AtenAbs["aten.abs"]
        AtenRelu["aten.relu"]
    end
    
    ONNXAdd --> AtenAdd
    ONNXMul --> AtenMul
    ONNXAbs --> AtenAbs
    ONNXRelu --> AtenRelu
```

**Example: Add Operation**

ONNX `Add` is converted to `aten.add.Tensor` with alpha=1:

```cpp
// onnx.Add(A, B) -> aten.add.Tensor(A, B, alpha=1)
patterns.onOp(
    "Add", 7, [](OpBinder binder, ConversionPatternRewriter &rewriter) {
      Torch::ValueTensorType resultType;
      Value lhs, rhs;
      if (binder.tensorOperands(lhs, rhs) ||
          binder.tensorResultType(resultType))
        return failure();
      Value const1 = Torch::ConstantIntOp::create(
          rewriter, binder.getLoc(), rewriter.getType<Torch::IntType>(),
          rewriter.getIntegerAttr(rewriter.getIntegerType(64), 1));
      rewriter.replaceOpWithNewOp<Torch::AtenAddTensorOp>(
          binder.op, resultType, lhs, rhs, const1);
      return success();
    });
```

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:150-163](), [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir:17-22]()

### Reduction Operations

Reduction operations like `ReduceSum`, `ReduceMean`, etc., require handling of axes, keepdims, and noop_with_empty_axes attributes.

```mermaid
graph TB
    subgraph "ONNX Reduce Op"
        Input["Input Tensor"]
        Axes["axes attribute"]
        KeepDims["keepdims attribute"]
        Noop["noop_with_empty_axes"]
    end
    
    subgraph "Conversion Logic"
        CheckAxes["Check if axes empty<br/>and noop=1"]
        InferAxes["Infer axes from<br/>input/output shapes"]
        BuildList["Build axis list"]
        CreateOp["Create aten.sum.dim_IntList<br/>or similar"]
    end
    
    subgraph "Torch Op"
        TorchReduce["aten.sum.dim_IntList(input, axes, keepdim, dtype=None)"]
    end
    
    Input --> CheckAxes
    Axes --> CheckAxes
    Noop --> CheckAxes
    CheckAxes -->|"noop=1 & empty"| Input
    CheckAxes -->|"else"| InferAxes
    InferAxes --> BuildList
    KeepDims --> BuildList
    BuildList --> CreateOp
    CreateOp --> TorchReduce
```

**Key implementation details:**
- If `noop_with_empty_axes=1` and axes is empty, return input unchanged
- If axes not provided, reduce all dimensions
- Shape inference can deduce axes from input/output shapes when all dimensions are distinct

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:39-182](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:1-100]()

### Gather Operations

Gather operations (`Gather`, `GatherElements`, `GatherND`) handle advanced indexing patterns with negative index handling and dimension manipulation.

```mermaid
graph TB
    subgraph "ONNX Gather"
        Data["Input Data"]
        Indices["Indices Tensor"]
        Axis["axis attribute"]
    end
    
    subgraph "Index Normalization"
        CheckNeg["Check for negative indices"]
        GetSize["Get dimension size"]
        AddSize["Add size to negative indices"]
        Select["aten.where.self"]
    end
    
    subgraph "Shape Manipulation"
        Flatten["Flatten indices if needed"]
        IndexSelect["aten.index_select"]
        Unflatten["Unflatten result"]
    end
    
    subgraph "Torch Result"
        Output["Gathered Tensor"]
    end
    
    Data --> IndexSelect
    Indices --> CheckNeg
    CheckNeg --> GetSize
    GetSize --> AddSize
    AddSize --> Select
    Select --> Flatten
    Axis --> IndexSelect
    Flatten --> IndexSelect
    IndexSelect --> Unflatten
    Unflatten --> Output
```

**Example: Basic Gather**

```cpp
// Normalize negative indices: indices = where(indices < 0, indices + dim_size, indices)
Value zero = Torch::ConstantIntOp::create(rewriter, loc, 0);
Value one = Torch::ConstantIntOp::create(rewriter, loc, 1);
Value lt = Torch::AtenLtScalarOp::create(rewriter, loc, indices, zero);
Value sz = Torch::AtenSizeIntOp::create(rewriter, loc, data, axis);
Value add = Torch::AtenAddScalarOp::create(rewriter, loc, indices, sz, one);
Value normalized = Torch::AtenWhereSelfOp::create(rewriter, loc, lt, add, indices);

// Perform index_select
Value result = Torch::AtenIndexSelectOp::create(rewriter, loc, data, axis, normalized);
```

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:40-66](), [test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir:40-66]()

## Quantized Operations

The ONNX importer provides extensive support for quantized operations, including per-tensor and per-channel quantization schemes.

### QuantizeLinear

`QuantizeLinear` converts floating-point tensors to quantized integer representations.

```mermaid
graph TB
    subgraph "Per-Tensor Quantization"
        PTInput["Float Input"]
        PTScale["Scalar Scale"]
        PTZp["Scalar Zero Point"]
        PTQuantOp["aten.quantize_per_tensor"]
        PTRepr["aten.int_repr"]
        PTOutput["Quantized Int Output"]
    end
    
    subgraph "Per-Channel Quantization"
        PCInput["Float Input"]
        PCScale["1D Scale Tensor"]
        PCZp["1D Zero Point Tensor"]
        PCAxis["Axis"]
        PCQuantOp["aten.quantize_per_channel"]
        PCRepr["aten.int_repr"]
        PCOutput["Quantized Int Output"]
    end
    
    subgraph "Float Output Path"
        FPInput["Float Input"]
        FPDiv["aten.div.Scalar"]
        FPAdd["aten.add.Scalar"]
        FPCast["aten.to.dtype"]
        FPOutput["Float Output"]
    end
    
    PTInput --> PTQuantOp
    PTScale --> PTQuantOp
    PTZp --> PTQuantOp
    PTQuantOp --> PTRepr
    PTRepr --> PTOutput
    
    PCInput --> PCQuantOp
    PCScale --> PCQuantOp
    PCZp --> PCQuantOp
    PCAxis --> PCQuantOp
    PCQuantOp --> PCRepr
    PCRepr --> PCOutput
    
    FPInput --> FPDiv
    FPDiv --> FPAdd
    FPAdd --> FPCast
    FPCast --> FPOutput
```

**Quantization dtype mapping:**
- `si8` → `torch.qint8` (dtype=12)
- `ui8` → `torch.quint8` (dtype=13)
- `si16` → `torch.qint16` (dtype=27)
- `si32` → `torch.qint32` (dtype=14)
- `f8E4M3FN` → Direct cast path for float quantization

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:253-357](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:7-111]()

### QLinearConv

`QLinearConv` performs quantized convolution with support for both per-tensor and per-channel quantization of weights.

```mermaid
graph TB
    subgraph "Input Processing"
        QInput["Quantized Input ui8/si8"]
        InputScale["Input Scale"]
        InputZp["Input Zero Point"]
        MakePTQ1["aten._make_per_tensor_quantized_tensor"]
        QInputTensor["Quantized Input Tensor"]
    end
    
    subgraph "Weight Processing - Per Tensor"
        QWeight["Quantized Weight"]
        WeightScale["Weight Scale scalar"]
        WeightZp["Weight Zero Point scalar"]
        MakePTQ2["aten._make_per_tensor_quantized_tensor"]
        QWeightTensor["Quantized Weight Tensor"]
    end
    
    subgraph "Weight Processing - Per Channel"
        QWeightPC["Quantized Weight"]
        WeightScalePC["Weight Scale 1D"]
        WeightZpPC["Weight Zero Point 1D"]
        Unsqueeze["Unsqueeze to match rank"]
        Dequant["Dequantize to float32"]
        F32WeightTensor["Float32 Weight"]
    end
    
    subgraph "Convolution"
        Conv["torch.operator 'onnx.Conv'<br/>or aten.convolution"]
        ConvOut["Convolution Result"]
    end
    
    subgraph "Output Quantization"
        ConvScale["Conv Scale = Input Scale * Weight Scale"]
        MakePTQ3["aten._make_per_tensor_quantized_tensor"]
        DequantSelf["aten.dequantize.self"]
        Requant["aten.quantize_per_tensor"]
        IntRepr["aten.int_repr"]
        OutputInt["Quantized Output ui8/si8"]
    end
    
    QInput --> MakePTQ1
    InputScale --> MakePTQ1
    InputZp --> MakePTQ1
    MakePTQ1 --> QInputTensor
    
    QWeight --> MakePTQ2
    WeightScale --> MakePTQ2
    WeightZp --> MakePTQ2
    MakePTQ2 --> QWeightTensor
    
    QWeightPC --> Unsqueeze
    WeightScalePC --> Unsqueeze
    WeightZpPC --> Unsqueeze
    Unsqueeze --> Dequant
    Dequant --> F32WeightTensor
    
    QInputTensor --> Conv
    QWeightTensor --> Conv
    F32WeightTensor --> Conv
    Conv --> ConvOut
    
    ConvOut --> MakePTQ3
    ConvScale --> MakePTQ3
    MakePTQ3 --> DequantSelf
    DequantSelf --> Requant
    Requant --> IntRepr
    IntRepr --> OutputInt
```

**Per-Channel Weight Quantization:**
When weight scale/zeropoint have shape `[M]` (number of output channels), the importer:
1. Unsqueezes scale/zeropoint to match weight rank: `[M] → [M,1,1,...]`
2. Dequantizes input and weight to float32
3. Performs convolution in float32
4. Re-quantizes output to desired dtype

This path is necessary because the downstream Linalg backend doesn't yet support per-channel quantized convolution.

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:358-587](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:115-234]()

### QLinearMatMul

Similar to `QLinearConv`, `QLinearMatMul` supports per-tensor and per-column quantization.

**Per-column (per-channel) quantization for matrix `b`:**
- Scale shape: `[N]` or `[1,N]` or `[B,1,N]` where N is the last dimension
- Dequantizes to float32, performs `aten.mm` or `aten.bmm`, then requantizes

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:588-795](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:238-266]()

## Control Flow Handling

ONNX control flow operations (`If`, `Loop`) are converted to Torch's control flow primitives (`prim.If`, `prim.Loop`).

### If Operation

```mermaid
graph TB
    subgraph "ONNX If"
        Cond["Boolean Condition Tensor"]
        ThenRegion["then_branch Region<br/>onnx.GraphProto"]
        ElseRegion["else_branch Region<br/>onnx.GraphProto"]
    end
    
    subgraph "Conversion"
        ExtractCond["aten.item on condition"]
        BoolCond["aten.bool.int"]
        CreateIf["prim.If creation"]
        InlineRegions["Inline then/else regions"]
        ReplaceTerminator["Replace terminators with prim.If.yield"]
    end
    
    subgraph "Torch prim.If"
        PrimIf["prim.If"]
        ThenBlock["Then Block"]
        ElseBlock["Else Block"]
        IfYield["prim.If.yield"]
    end
    
    Cond --> ExtractCond
    ExtractCond --> BoolCond
    BoolCond --> CreateIf
    ThenRegion --> InlineRegions
    ElseRegion --> InlineRegions
    CreateIf --> PrimIf
    InlineRegions --> ThenBlock
    InlineRegions --> ElseBlock
    InlineRegions --> ReplaceTerminator
    ReplaceTerminator --> IfYield
```

**Key steps:**
1. Extract condition from tensor to `!torch.bool` using `aten.item` + `aten.bool.int`
2. Create `prim.If` operation with result types
3. Inline ONNX regions into then/else blocks
4. Replace ONNX terminators with `prim.If.yield`
5. Handle type casting if static/dynamic shape differences exist

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:175-252](), [test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir:1-50]()

### Loop Operation

```mermaid
graph TB
    subgraph "ONNX Loop Inputs"
        MaxTripCount["Max Trip Count Tensor"]
        ConditionIn["Initial Condition Tensor"]
        LoopVars["Loop-carried Variables"]
    end
    
    subgraph "Loop Body Region"
        IterVar["Iteration Variable int64"]
        CondVar["Condition Variable bool"]
        BodyVars["Body Variables"]
        BodyOps["Body Operations"]
        Terminator["Terminator:<br/>new_condition, updated_vars"]
    end
    
    subgraph "Torch prim.Loop"
        MaxTrip["Max Trip Count !torch.int"]
        InitCond["Initial Condition !torch.bool"]
        PrimLoop["prim.Loop"]
        LoopBody["Loop Body Block"]
        LoopCond["prim.Loop.condition"]
    end
    
    subgraph "Iteration Variable Handling"
        IntArg["Add !torch.int arg at position 0"]
        CreateTensor["Create tensor from int"]
        ReplaceUses["Replace uses of original iter var"]
        EraseOldArg["Erase old tensor argument"]
    end
    
    MaxTripCount --> MaxTrip
    ConditionIn --> InitCond
    MaxTrip --> PrimLoop
    InitCond --> PrimLoop
    LoopVars --> PrimLoop
    
    IterVar --> IntArg
    IntArg --> CreateTensor
    CreateTensor --> ReplaceUses
    ReplaceUses --> EraseOldArg
    
    BodyOps --> LoopBody
    Terminator --> LoopCond
    PrimLoop --> LoopBody
    LoopBody --> LoopCond
```

**For-like loop detection:**
When the loop condition is simply passed through unchanged (`condition_in → identity → condition_out`), the importer sets `initial_condition = true` to make it a for-style loop.

**Iteration variable conversion:**
- ONNX: iteration counter is a tensor argument
- Torch: iteration counter must be `!torch.int`
- Conversion: Insert new int argument, convert to tensor, replace all uses

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:290-447](), [test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir:100-200]()

## RNN Operations

Recurrent operations (`LSTM`, `GRU`, `RNN`) are expanded into explicit loops over the sequence dimension using expander functions.

```mermaid
graph TB
    subgraph "ONNX RNN Op"
        Input["Input X: [seq_len, batch, input_size]"]
        InitH["Initial hidden: [num_directions, batch, hidden_size]"]
        InitC["Initial cell (LSTM): [num_directions, batch, hidden_size]"]
        Weights["Weight matrices W, R, B"]
        Direction["direction attribute"]
    end
    
    subgraph "Expander Logic"
        ExtractWeights["Extract per-direction weights"]
        CreateLoop["Create sequence loop:<br/>for t in range(seq_len)"]
        ForwardPass["Forward direction pass"]
        BackwardPass["Backward direction pass (if bidirectional)"]
        Concat["Concatenate forward/backward results"]
    end
    
    subgraph "Cell Operations"
        SliceInput["Slice input at timestep t"]
        MatMul["Matrix multiplications:<br/>W*x, R*h"]
        Activation["Apply activations"]
        UpdateHidden["Update hidden state"]
        UpdateCell["Update cell state (LSTM)"]
    end
    
    subgraph "Torch Output"
        OutputSeq["Output sequence"]
        FinalH["Final hidden states"]
        FinalC["Final cell states (LSTM)"]
    end
    
    Input --> ExtractWeights
    Weights --> ExtractWeights
    Direction --> CreateLoop
    ExtractWeights --> CreateLoop
    CreateLoop --> ForwardPass
    CreateLoop --> BackwardPass
    
    ForwardPass --> SliceInput
    BackwardPass --> SliceInput
    SliceInput --> MatMul
    MatMul --> Activation
    Activation --> UpdateHidden
    UpdateHidden --> UpdateCell
    
    ForwardPass --> Concat
    BackwardPass --> Concat
    Concat --> OutputSeq
    UpdateHidden --> FinalH
    UpdateCell --> FinalC
```

**LSTM Expander:**
- Handles forward, reverse, and bidirectional modes
- Supports variable sequence lengths
- Expands into explicit loops with `aten.lstm.input` or manual cell computations
- Handles peephole connections (optional)

**GRU Expander:**
- Similar structure to LSTM but with GRU cell equations
- Uses `linear_before_reset` attribute

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:173](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:448](), [lib/Conversion/TorchOnnxToTorch/OnnxRecurrentLayerOpExpanders.cpp:1-60](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h:51-56]()

## Domain-Specific Extensions

### Microsoft Domain (`com.microsoft`)

The `com.microsoft` domain provides custom operators for Microsoft's ONNX Runtime, registered via `populateComMicrosoftDomain`. The following operators are currently supported:

| Operator | Description |
|----------|-------------|
| `RotaryEmbedding` | Rotary position embeddings for LLMs; lowers to `Torch::OnnxVariantRotaryEmbeddingOp` |
| `SimplifiedLayerNormalization` | RMS norm variant; lowers to `aten.rms_norm` with optional dtype upcast via `stash_type` |
| `SkipSimplifiedLayerNormalization` | RMS norm with residual add (`input + skip`) before normalization; emits optional second output |

#### RotaryEmbedding

Binds `input`, `positionIds`, `cosCache`, `sinCache` and attributes `interleaved`, `is_packed_batching`, `num_heads`, `rotary_embedding_dim`, `scale`. Emits `Torch::OnnxVariantRotaryEmbeddingOp`.

[lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp:22-65]()

#### SimplifiedLayerNormalization

Implements RMS normalization. Key behavior:
- `stash_type` controls numerical precision: input is upcast to `stash_type` before norm, then downcast back to original dtype.
- `axis` determines the normalized shape: all dimensions from `axis` onward.
- Lowers to `AtenRmsNormOp`.

[lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp:66-149]()

#### SkipSimplifiedLayerNormalization

Extends `SimplifiedLayerNormalization` by adding `input + skip` (and optionally `+ bias`) before the RMS norm. Supports an optional second output (the residual sum before normalization).

[lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp:150-260]()

Sources: [lib/Conversion/TorchOnnxToTorch/ComMicrosoftDomain.cpp:20-260]()

## Utility Functions

### Type Conversion

```cpp
// Convert ONNX dtype int to Torch dtype int
std::optional<int64_t> onnxDtypeIntToTorchDtypeInt(int64_t dtypeIntOnnx);

// Mapping examples:
// 1 (float) → 6
// 2 (uint8) → 0
// 3 (int8) → 1
// 6 (int32) → 3
// 7 (int64) → 4
// 9 (bool) → 11
```

### Quantization Helpers

```cpp
// Get quantized type from integer tensor type
Torch::ValueTensorType getQTorchTypeFromTorchIntType(Type ty);

// Extract per-tensor quantization scalars
LogicalResult extractPerTensorQuantizationArguments(
    ConversionPatternRewriter &rewriter, Location loc,
    Value inScale, Value inZeroPoint,
    Value &outScale, Value &outZeroPoint);

// Create dequantize operation
LogicalResult createDequantizeTensor(
    ConversionPatternRewriter &rewriter, Location loc,
    Value input, Value scale, Value zeroPoint,
    Value &output);
```

### Shape Manipulation

```cpp
// Create constant integer list
Value createConstantIntList(OpBinder binder,
                           ConversionPatternRewriter &rewriter,
                           ArrayRef<int64_t> cstInput);

// Create transpose operation
LogicalResult createTorchTransposeOp(
    ConversionPatternRewriter &rewriter, Location loc,
    Value input, int64_t dimA, int64_t dimB,
    Value &transposed);

// Create permute operation
LogicalResult createTorchPermuteOp(
    OpBinder binder, ConversionPatternRewriter &rewriter,
    Location loc, Value input,
    SmallVector<int64_t> permuteDims,
    Value &permuted);
```

Sources: [lib/Conversion/TorchOnnxToTorch/Utils.cpp:18-200](), [include/torch-mlir/Conversion/TorchOnnxToTorch/Utils.h:33-135]()

## Version Handling

ONNX operators evolve over time with backward-compatible changes. The pattern registration system specifies a `sinceVersion` parameter indicating the minimum ONNX opset version the pattern supports.

**Version interpretation:**
- Version 1 typically means "version invariant" - the pattern handles all versions
- Spec diffs considered irrelevant at this level:
  - Supported element types
  - Limited broadcasting → full broadcasting support
  - Generalization of elementwise operations

**Comments in code indicate version policy:**
```cpp
// For operators that are effectively version invariant, we register with
// sinceVersion==1. We interpret this to include the following spec
// diffs that are irrelevant to this level of lowering:
//   * Supported element types.
//   * Limited broadcasting to full broadcasting support.
```

Sources: [lib/Conversion/TorchOnnxToTorch/DefaultDomainAtoF.cpp:124-135](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainGtoP.cpp:18-29](), [lib/Conversion/TorchOnnxToTorch/DefaultDomainQtoZ.cpp:22-33]()

## Testing

Tests are organized by operator name ranges matching the source file organization:

| Test File | Operators Tested |
|-----------|------------------|
| `simple_ops_a_to_f.mlir` | Abs, Add, And, ArgMax, ArgMin, etc. |
| `simple_ops_g_to_p.mlir` | Gather, Gemm, Greater, If, Less, LSTM, MatMul, etc. |
| `simple_ops_q_to_z.mlir` | QuantizeLinear, QLinearConv, Relu, Round, etc. |

**Test structure:**
```mlir
// CHECK-LABEL: func.func @test_add
func.func @test_add(%arg0: !torch.vtensor<[3,4,5],f32>, 
                    %arg1: !torch.vtensor<[3,4,5],f32>) 
    -> !torch.vtensor<[3,4,5],f32> 
    attributes {torch.onnx_meta.ir_version = 7 : si64, 
                torch.onnx_meta.opset_version = 14 : si64} {
  // CHECK: %[[INT1:.*]] = torch.constant.int 1
  // CHECK: torch.aten.add.Tensor %arg0, %arg1, %[[INT1]]
  %0 = torch.operator "onnx.Add"(%arg0, %arg1) 
       : (!torch.vtensor<[3,4,5],f32>, !torch.vtensor<[3,4,5],f32>) 
       -> !torch.vtensor<[3,4,5],f32>
  return %0 : !torch.vtensor<[3,4,5],f32>
}
```

Tests verify:
- Correct operand extraction
- Proper attribute handling
- Expected Torch operation generation
- Type preservation
- Edge cases (negative indices, empty axes, etc.)

**Sources:** [test/Conversion/TorchOnnxToTorch/simple_ops_a_to_f.mlir:1-30](), [test/Conversion/TorchOnnxToTorch/simple_ops_g_to_p.mlir:1-30](), [test/Conversion/TorchOnnxToTorch/simple_ops_q_to_z.mlir:1-30]()

---

# Page: JIT IR Importer

# JIT IR Importer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [projects/pt1/e2e_testing/xfail_sets.py](projects/pt1/e2e_testing/xfail_sets.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py)
- [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py](projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py)
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)

</details>



## Purpose and Scope

This page documents the TorchScript / JIT IR import path, housed under `projects/pt1/`. This is the older, PyTorch 1.x-oriented frontend to torch-mlir. It compiles a `torch.nn.Module` annotated with type information by scripting it with `torch.jit.script`, then converting the resulting JIT IR graph to the Torch MLIR dialect via a C++ importer.

This page also covers the two code-generation tools that live inside pt1 and feed the shared dialect:
- `torch_ods_gen.py` — generates `GeneratedTorchOps.td` by querying the PyTorch JIT operator registry
- `abstract_interp_lib_gen.py` — generates the shape and dtype inference library

For the FX-based import path (the recommended modern approach), see [FX Importer](#3.1). For shape/dtype refinement passes that consume the library produced here, see [Shape and Dtype Calculations](#2.3).

---

## The pt1 Project Structure

The `projects/pt1/` subtree is a self-contained project that depends on a PyTorch installation with C++ extensions enabled (`TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS`).

```
projects/pt1/
├── python/
│   └── torch_mlir/
│       └── jit_ir_importer/          # Python package + C++ extension
│           ├── csrc/                 # C++ JIT IR importer (pybind11)
│           └── build_tools/          # Code-generation scripts
│               ├── registry.py       # JIT op registry wrapper
│               ├── torch_ods_gen.py  # Generates GeneratedTorchOps.td
│               ├── abstract_interp_lib_gen.py  # Generates AbstractInterpLibrary.cpp
│               ├── library_generator.py
│               └── testing_framework.py
│   └── torch_mlir_e2e_test/
│       └── test_suite/               # pt1-specific e2e tests
└── e2e_testing/
    └── xfail_sets.py                 # Known failure sets per backend
```

*Sources: `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py`, `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py`*

---

## Overall Import Flow

**JIT IR Import Pipeline — System Level**

```mermaid
flowchart LR
    A["torch.nn.Module\n(@export, @annotate_args)"] --> B["torch.jit.script()"]
    B --> C["TorchScript JIT IR Graph\n(torch::jit::Graph)"]
    C --> D["C++ jit_ir_importer\n(ModuleBuilder, IValueImporter)"]
    D --> E["Torch MLIR dialect\n(torch.nn_module, torch.method)"]
    E --> F["Lowering Passes\n(createTorchScriptModuleToTorchBackendPipeline)"]
    F --> G["Backend Contract IR"]
```

**Key steps:**

1. The user annotates a `torch.nn.Module` with `@export` and `@annotate_args` to declare entry points and argument shapes/dtypes.
2. `torch.jit.script()` compiles the module to TorchScript, producing a `torch::jit::Graph` for each method.
3. The C++ `jit_ir_importer` walks the graph and creates MLIR operations from the Torch dialect.
4. The resulting module is lowered through `createTorchScriptModuleToTorchBackendPipeline` (see [Lowering Passes](#2.4)).

*Sources: `projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:1-50`, `projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py:1-40`*

---

## The C++ JIT IR Importer

The C++ importer lives in `projects/pt1/python/torch_mlir/jit_ir_importer/csrc/`. It is exposed to Python as a native extension and is the runtime counterpart to the two code-generation scripts described below.

### Key C++ Responsibilities

| Responsibility | Details |
|---|---|
| Graph node → MLIR op | Each `torch::jit::Node` is mapped to a Torch dialect op using the op name from the node's schema. |
| `IValue` constants | Scalar, tensor, list, and `None` constants embedded in the graph are materialized as `torch.constant.*` ops. |
| Module object graph | `torch.nn.Module` attributes (weights, submodules) become `torch.nn_module`, `torch.slot`, and `torch.class_type` ops. |
| Type mapping | JIT types (`TensorType`, `IntType`, `ListType`, etc.) are mapped to their Torch dialect equivalents. |
| `ClassAnnotator` | Carries the user-provided `@annotate_args` type annotations into the importer so argument shapes and dtypes are attached to function signatures. |

The output is a module containing `torch.class_type`, `torch.nn_module`, and `func.func` ops that model the full object graph of the original `nn.Module`.

*Sources: `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:1-10`*

---

## ODS Generation: `torch_ods_gen.py`

`torch_ods_gen.py` queries the live PyTorch JIT operator registry at build time and emits TableGen ODS for every operator. The output is `include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td`, which is checked in and regenerated by `build_tools/update_torch_ods.sh`.

**ODS Generation Data Flow**

```mermaid
flowchart LR
    A["PyTorch JIT\nOperator Registry"] --> B["Registry\n(registry.py)"]
    B --> C["JitOperator\nper operator"]
    C --> D["torch_ods_gen.py\nemit_ops()"]
    D --> E["raw_emit_op()\nemitter_td"]
    E --> F["GeneratedTorchOps.td"]
    F --> G["TableGen / mlir-tblgen"]
    G --> H["TorchOps.h.inc\nTorchOps.cpp.inc\n(C++ classes)"]
```

*Sources: `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:1-270`*

### `Registry` and `JitOperator`

The `Registry` class (from `registry.py`, imported at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:17-18]()) wraps PyTorch's `torch._C._jit_get_all_schemas()` and provides keyed lookup. A `JitOperator` represents one operator schema and exposes:

| Property / Method | Description |
|---|---|
| `unique_key` | Full string key, e.g. `aten::relu : (Tensor) -> (Tensor)` |
| `triple` | `(namespace, unqualified_name, overload)` tuple |
| `arguments` / `returns` | Lists of `{"name": ..., "type": ...}` dicts |
| `is_vararg` / `is_varret` | Whether the op takes/returns a variadic list |
| `has_value_semantics()` | Returns `True` if all tensor arguments are functional |
| `is_readonly()` | Returns `True` if the op does not mutate inputs |
| `get_mlir_names()` | Returns `(op_name, cpp_class_name)`, e.g. `("aten.relu", "AtenReluOp")` |

### Trait Assignment

Every emitted op starts with `AllowsTypeRefinement`. Additional traits are added by `emit_op()` at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:237-268]():

```mermaid
flowchart TD
    Start["emit_op(operator)"] --> T1["Always add:\nAllowsTypeRefinement"]
    T1 --> Q1{"operator.has_value_semantics()?"}
    Q1 -- yes --> T2["Add: HasValueSemantics"]
    Q1 -- no --> Q2
    T2 --> Q2{"operator.is_readonly()?"}
    Q2 -- yes --> T3["Add: ReadOnly"]
    Q2 -- no --> Q3
    T3 --> Q3{"IsTrailingUnderscoreInplaceVariant\nin traits?"}
    Q3 -- yes --> TV["Use Torch_NonValueTensorType\nfor Tensor arguments"]
    Q3 -- no --> TF["Use AnyTorchTensorType\nfor Tensor arguments"]
```

*Sources: `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:237-268`*

### Inplace Variants

`emit_with_mutating_variants()` at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:276-291]() emits both the functional op and its in-place variant (the trailing-underscore variant). The in-place variant receives the `IsTrailingUnderscoreInplaceVariant` trait and uses `Torch_NonValueTensorType` for its `self` argument.

Example — `aten::relu` produces two ops:
- `Torch_AtenReluOp` (`aten.relu`) — `HasValueSemantics`, `ReadOnly`, value-semantic tensor
- `Torch_AtenRelu_Op` (`aten.relu_`) — `IsTrailingUnderscoreInplaceVariant`, non-value tensor

*Sources: `include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:122-165`*

### Type Mapping

The `TORCH_TYPE_TO_ODS_TYPE` dict at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:21-53]() maps PyTorch schema type strings to ODS type constraints:

| PyTorch type string | ODS constraint |
|---|---|
| `"Tensor"` | `AnyTorchTensorType` |
| `"Tensor?"` | `AnyTorchOptionalTensorType` |
| `"int"` | `Torch_IntType` |
| `"bool"` | `Torch_BoolType` |
| `"float"` | `Torch_FloatType` |
| `"Scalar"` | `AnyTorchScalarType` |
| `"Generator?"` | `AnyTorchOptionalGeneratorType` |
| `"str"` | `Torch_StringType` |

For result types, `"Tensor"` is silently promoted to `"Tensor?"` because PyTorch allows returning `None` where a tensor is expected (see [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:63-69]()).

### Generated Op Structure

Each emitted op in `GeneratedTorchOps.td` follows this pattern (shown for `aten::relu`):

```
def Torch_AtenReluOp : Torch_Op<"aten.relu", [AllowsTypeRefinement, HasValueSemantics, ReadOnly]> {
  let arguments = (ins AnyTorchTensorType:$self);
  let results  = (outs AnyTorchOptionalTensorType:$result);
  let hasCustomAssemblyFormat = 1;
  // parseDefaultTorchOp / printDefaultTorchOp
}
```

*Sources: `include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:122-143`*

---

## Abstract Interpretation Library: `abstract_interp_lib_gen.py`

`abstract_interp_lib_gen.py` contains Python functions that describe the output shapes and dtypes for every supported op. These functions are compiled to TorchScript (via the JIT IR importer internally), serialized as MLIR text, and embedded in `lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp` by `build_tools/update_abstract_interp_lib.sh`.

**Abstract Interp Library Generation Flow**

```mermaid
flowchart LR
    A["abstract_interp_lib_gen.py\naten〇relu〡shape / aten〇relu〡dtype"] --> B["check_shape_function\ncheck_dtype_function\n(testing_framework.py)"]
    B --> C["Validated Python\nshape/dtype functions"]
    C --> D["generate_library()\n(library_generator.py)"]
    D --> E["torch.jit.script()\nTorchScript IR"]
    E --> F["JIT IR Importer\n(internal use)"]
    F --> G["MLIR text\n(Torch dialect)"]
    G --> H["AbstractInterpLibrary.cpp\ngetAbstractInterpLibrary()"]
    H --> I["Shape/Dtype Refinement\nPasses (Reify, Inline, Simplify)"]
```

*Sources: `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-20`, `lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:1-30`*

### Function Naming Convention

Shape and dtype functions use Unicode separators in their names to avoid naming conflicts with Python identifiers. The convention at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:82-90]():

| Convention | Meaning | Example |
|---|---|---|
| `〇` (U+3007) | Namespace/name separator | `aten〇relu` = `aten::relu` |
| `〡shape` suffix | Declares shape transfer function | `aten〇relu〡shape` |
| `〡dtype` suffix | Declares dtype transfer function | `aten〇relu〡dtype` |

A shape function receives the input shapes as `List[int]` arguments and returns the output shape as `List[int]`:

```python
def aten〇relu〡shape(self: List[int]) -> List[int]:
    return upstream_shape_functions.unary(self)
```

A dtype function receives `(rank, dtype)` tuples for each tensor argument and returns the result dtype as an `int` (a `torch.dtype` value).

### Testing Framework

Before a shape/dtype function is compiled into the library, it is validated by `check_shape_function` and `check_dtype_function` decorators from `testing_framework.py` (imported at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:14]()).

Test cases are expressed using `Invocation` and `ErrorInvocation`:

| Class | Purpose |
|---|---|
| `Invocation(...)` | Normal invocation with expected success |
| `ErrorInvocation(...)` | Invocation expected to raise an error |
| `TensorOfShape(2, 3, 4)` | Creates a fake tensor of the given shape |
| `LongTensorOfShape(5)` | Creates a fake int64 tensor |
| `NonZeroDTensorWithDtype` | N-D tensor with specific dtype |
| `ZeroDTensorWithDtype` | Scalar tensor with specific dtype |

Example with test cases at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:108-117]():

```python
@check_shape_function([
    Invocation(TensorOfShape(2, 3, 4)),
    Invocation(TensorOfShape(2, 3, 4), dim1=1, dim2=2),
    ErrorInvocation(TensorOfShape(2)),  # Input must be >= 2D
])
def aten〇diagonal〡shape(self: List[int], offset: int = 0, ...) -> List[int]:
    ...
```

### `library_generator.py`

`library_generator.py` (imported at [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:15]()) provides:

| Export | Role |
|---|---|
| `generate_library` | Top-level: scripts all functions, converts to MLIR text |
| `not_present_in_registry` | Marks ops absent from the JIT registry (skip validation) |
| `promote_dtypes` | Implements PyTorch type promotion rules |
| `get_dtype_of_scalar` | Returns dtype of a Python scalar constant |
| `is_integer_dtype` / `is_float_dtype` / `is_complex_dtype` | Dtype predicates |
| `get_priority_of_dtype` | Dtype promotion priority |
| `all_integer_dtypes` / `all_float_dtypes` / `all_complex_dtypes` | Full dtype lists |

### Generated Output

The output `AbstractInterpLibrary.cpp` exposes a single function:

```cpp
StringRef mlir::torch::Torch::getAbstractInterpLibrary();
```

at [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:19-30](). It returns a string constant containing the pre-compiled MLIR module with all shape and dtype functions in the Torch dialect. This is loaded during the shape/dtype refinement pipeline (see [Shape and Dtype Calculations](#2.3)).

The first few functions visible in the output show the expected structure — for example, `@__torch__.torch.jit._shape_functions.unary` at [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:26-37]() is the compiled form of `upstream_shape_functions.unary` used by many unary op shape functions.

---

## pt1 End-to-End Testing

The pt1 subtree has its own e2e test suite under `projects/pt1/python/torch_mlir_e2e_test/test_suite/`. Tests are written as annotated `torch.nn.Module` classes and registered with `@register_test_case`.

```python
class MmModule(torch.nn.Module):
    @export
    @annotate_args([None, ([-1, -1], torch.float32, True), ([-1, -1], torch.float32, True)])
    def forward(self, lhs, rhs):
        return torch.mm(lhs, rhs)

@register_test_case(module_factory=lambda: MmModule())
def MmModule_basic(module, tu: TestUtils):
    module.forward(tu.rand(4, 4), tu.rand(4, 4))
```

*Sources: `projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:40-58`*

### Failure Sets

`projects/pt1/e2e_testing/xfail_sets.py` maintains four sets of known-failing tests, one per backend configuration:

| Set | Backend |
|---|---|
| `LINALG_XFAIL_SET` | TorchScript → Linalg lowering |
| `LINALG_CRASHING_SET` | TorchScript → Linalg (crashes at runtime) |
| `TORCHDYNAMO_XFAIL_SET` | TorchDynamo capture path |
| `TORCHDYNAMO_CRASHING_SET` | TorchDynamo (crashes) |
| `FX_IMPORTER_XFAIL_SET` | FX importer + Linalg |
| `FX_IMPORTER_CRASHING_SET` | FX importer (crashes) |
| `FX_IMPORTER_STABLEHLO_XFAIL_SET` | FX importer + StableHLO |

*Sources: `projects/pt1/e2e_testing/xfail_sets.py:1-90`*

---

## Update Scripts and Regeneration

Two shell scripts regenerate the checked-in auto-generated files when the PyTorch version changes or new ops are added:

| Script | Invokes | Output |
|---|---|---|
| `build_tools/update_torch_ods.sh` | `torch_ods_gen.py` | `include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td` |
| `build_tools/update_abstract_interp_lib.sh` | `abstract_interp_lib_gen.py` | `lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp` |

Both scripts require a working PyTorch installation to query the live operator registry. The `GeneratedTorchOps.td` file carries the comment `// This file is automatically generated. Please do not edit.` at [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:13]() and similarly `AbstractInterpLibrary.cpp` at [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:11]().

**Code-Generation Dependency Map**

```mermaid
flowchart TD
    PyTorch["PyTorch installation\n(live registry + shape functions)"] --> ODS["torch_ods_gen.py\n+ registry.py"]
    PyTorch --> AI["abstract_interp_lib_gen.py\n+ library_generator.py\n+ testing_framework.py"]
    ODS --> GTD["GeneratedTorchOps.td\n(checked in)"]
    AI --> AIC["AbstractInterpLibrary.cpp\n(checked in)"]
    GTD --> TG["mlir-tblgen\nTableGen compilation"]
    TG --> INC["TorchOps.h.inc\nTorchOps.cpp.inc"]
    AIC --> RAF["getAbstractInterpLibrary()\nloaded at compile time"]
    INC --> Dialect["Torch MLIR Dialect\nC++ op classes"]
    RAF --> Refinement["Shape/Dtype Refinement\nPasses"]
```

*Sources: `include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td:13-19`, `lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:11-13`, `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:1-20`, `projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-16`*

---

# Page: Lazy Tensor Core Backend

# Lazy Tensor Core Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/autogen_ltc_backend.py](build_tools/autogen_ltc_backend.py)
- [build_tools/autogen_ltc_backend.yaml](build_tools/autogen_ltc_backend.yaml)

</details>



## Purpose and Scope

This page documents the **Lazy Tensor Core (LTC) backend** for torch-mlir, located under `projects/ltc/`. The LTC backend is an alternative frontend path that allows PyTorch to use a custom lazy execution engine. Instead of running operations eagerly, the LTC backend captures them into a graph, which is then lowered into the Torch MLIR dialect for compilation.

This page covers the autogeneration machinery (`build_tools/autogen_ltc_backend.py`), the configuration file (`build_tools/autogen_ltc_backend.yaml`), the generated IR node infrastructure, shape inference stubs, and the overall relationship between the LTC lazy graph and the Torch MLIR dialect.

For information about how PyTorch programs are imported via `torch.export` and FX graphs, see the FX Importer page ([3.1](#3.1)). For TorchScript-based import, see the JIT IR Importer page ([3.3](#3.3)). For the Torch MLIR dialect operations that the LTC backend targets, see page ([2.1](#2.1)).

---

## Background: Lazy Tensor Core

PyTorch's Lazy Tensor Core (LTC) is a system for building backend implementations that **defer computation**. When a tensor operation is invoked on a lazy device, rather than executing immediately, the LTC runtime records the operation as a graph node. When a concrete value is actually required (e.g., during a `.item()` call or a device transfer), the accumulated graph is **lowered** and compiled.

The torch-mlir LTC backend plugs into this system so that the lowered graph becomes Torch MLIR dialect IR, which can then pass through the standard compilation pipeline described in pages ([2.4](#2.4)) and ([4](#4)).

---

## High-Level Architecture

**Diagram: LTC Backend — Execution and Lowering Flow**

```mermaid
flowchart TD
    PyOp["PyTorch Operation\n(on lazy device)"]
    LTCRuntime["LTC Runtime\n(torch::lazy)"]
    TorchMlirNode["TorchMlirNode\n(mlir_node.h)"]
    LoweringCtx["MlirLoweringContext\n(mlir_lowering_context.h)"]
    LowerFn["Lower()\nin generated IR node"]
    LowerBuiltin["LowerTorchMlirBuiltin()"]
    TorchMLIR["Torch MLIR Dialect IR"]
    Pipeline["Lowering Pipeline\n(createTorchDynamo\nExportToTorchBackendPipeline)"]
    Result["Backend-ready IR\n(Linalg / StableHLO / TOSA)"]

    PyOp --> LTCRuntime
    LTCRuntime --> TorchMlirNode
    TorchMlirNode --> LoweringCtx
    LoweringCtx --> LowerFn
    LowerFn --> LowerBuiltin
    LowerBuiltin --> TorchMLIR
    TorchMLIR --> Pipeline
    Pipeline --> Result
```

Sources: [build_tools/autogen_ltc_backend.py:44-109]()

---

## Autogeneration Entry Points

The autogeneration system is driven by `build_tools/autogen_ltc_backend.py`. The `GenTorchMlirLTC` class coordinates three generation phases, executed in order via its `__call__` method.

**Diagram: GenTorchMlirLTC — Files and Phases**

```mermaid
flowchart LR
    subgraph "Inputs"
        NativeFuncsYaml["torchgen/packaged/ATen/native/\nnative_functions.yaml"]
        GeneratedTorchOps["include/torch-mlir/Dialect/Torch/IR/\nGeneratedTorchOps.td"]
        ConfigYaml["build_tools/\nautogen_ltc_backend.yaml"]
        ShapeInferenceCpp["projects/ltc/csrc/base_lazy_backend/\nshape_inference.cpp"]
    end

    subgraph "GenTorchMlirLTC.__call__()"
        Phase1["generate_native_functions()"]
        Phase2["generate_shape_inference()"]
        Phase3["generate_backend()"]
    end

    subgraph "Outputs (generated/)"
        SourceYaml["generated_native_functions.yaml"]
        ShapeH["shape_inference.h"]
        ShapeCppGen["shape_inference.cpp\n(stubs for missing defs)"]
        BackendCode["RegisterLazy*.cpp\nLazyIr.h / LazyIr.cpp\netc."]
    end

    NativeFuncsYaml --> Phase1
    GeneratedTorchOps --> Phase1
    ConfigYaml --> Phase1
    Phase1 --> SourceYaml
    SourceYaml --> Phase2
    ShapeInferenceCpp --> Phase2
    Phase2 --> ShapeH
    Phase2 --> ShapeCppGen
    SourceYaml --> Phase3
    ShapeH --> Phase3
    Phase3 --> BackendCode
```

Sources: [build_tools/autogen_ltc_backend.py:112-502]()

---

## Phase 1: Native Function Selection (`generate_native_functions`)

`GenTorchMlirLTC.generate_native_functions` [build_tools/autogen_ltc_backend.py:172-312]() determines which PyTorch ATen operations the LTC backend should handle.

### Op Discovery

The method uses `ripgrep` or `grep` to extract all `aten::` op names referenced in `GeneratedTorchOps.td` [build_tools/autogen_ltc_backend.py:229-244](). This gives a set of operations that the Torch MLIR dialect officially supports. Only ops from this set are candidates for LTC codegen.

### Filtering Rules

Each candidate op is tested against several criteria:

| Rule | Effect |
|---|---|
| Op in `blacklist` | Excluded entirely |
| Op in `supported` | Included in `supported` list, skipped for `full_codegen` |
| Op name starts with `new_` or ends with `_like` | Excluded (non-differentiable) |
| Op has `composite_implicit_autograd_kernel` | Added to `composite_implicit` (commented out) |
| Op is an `inplace` function with a `functional` autogen variant | The functional variant is included in `full_codegen` |
| Otherwise | Included in `full_codegen` |

Additional op sets from the YAML config modify the final result:

- `whitelist` — ops added to `full_codegen` even if not in `GeneratedTorchOps.td`
- `additional_ops` — ops added to `supported` even if not in `GeneratedTorchOps.td`
- `symint` — ops flagged to accept symbolic integers for size parameters

The result is written to `generated_native_functions.yaml` with sections: `backend`, `cpp_namespace`, `full_codegen`, `supported`, `symint`, and `non_native`.

Sources: [build_tools/autogen_ltc_backend.py:172-312]()

---

## Phase 2: Shape Inference Generation (`generate_shape_inference`)

`GenTorchMlirLTC.generate_shape_inference` [build_tools/autogen_ltc_backend.py:351-472]() produces C++ declarations and stub implementations for shape inference functions.

### Process

1. `GenLazyShapeInferenceDefinition` (from `torchgen.dest`) generates a declaration for each op in `full_codegen`.
2. These declarations are written to `generated/shape_inference.h`.
3. The script then compares:
   - Declarations in `generated/shape_inference.h`
   - Existing definitions in `projects/ltc/csrc/base_lazy_backend/shape_inference.cpp` (manually written)
   - Upstream definitions from `torch/csrc/lazy/core/shape_inference.h`
4. For any declaration that has **no existing definition** in either file, a **stub** is generated in `generated/shape_inference.cpp`. The stub body calls `UNIMPLEMENTED_FUNCTION_ERROR()`.
5. If any existing manual definition is no longer needed, a warning is emitted.

This design means hand-written shape definitions live in `projects/ltc/csrc/base_lazy_backend/shape_inference.cpp` and are preserved across regenerations, while newly encountered ops get stubs automatically.

Sources: [build_tools/autogen_ltc_backend.py:351-472]()

---

## Phase 3: Backend Codegen (`generate_backend`)

`GenTorchMlirLTC.generate_backend` [build_tools/autogen_ltc_backend.py:474-497]() calls `torchgen.gen_lazy_tensor.run_gen_lazy_tensor` with torch-mlir–specific parameters:

| Parameter | Value |
|---|---|
| `backend_name` | `"TorchMlir"` |
| `node_base` | `"torch::lazy::TorchMlirNode"` |
| `node_base_hdr` | `projects/ltc/csrc/base_lazy_backend/mlir_node.h` |
| `tensor_class` | `"torch::lazy::LazyTensor"` |
| `tensor_class_hdr` | `"base_lazy_backend/tensor.h"` |
| `create_aten_from_ltc_tensor` | `"CreateFunctionalizedAtenFromLtcTensor"` |
| `lazy_ir_generator` | `GenMlirLazyIr` (custom subclass) |

The `lazy_ir_generator` controls how each IR node's `Lower()` method is generated. The `gen_fallback_code` hook is disabled by replacing it with a no-op [build_tools/autogen_ltc_backend.py:477-481](), ensuring no fallback dispatch paths are emitted.

Sources: [build_tools/autogen_ltc_backend.py:474-497]()

---

## The `GenMlirLazyIr` Class

`GenMlirLazyIr` [build_tools/autogen_ltc_backend.py:44-109]() extends `torchgen.dest.GenLazyIR` to generate the `Lower()` method body for each lazy IR node class. The generated method has the signature:

```
TorchMlirOpVector Lower(TorchMlirFunction function,
                         TorchMlirLoweringContext* loctx) const override
```

The method body:
1. Creates `std::vector<torch::jit::NamedValue>` for `arguments` and `kwarguments`.
2. Iterates over `schema.positional_args`, calling `loctx->GetOutputOp(operand(i++))` for lazy values, or emitting the raw scalar for non-lazy args.
3. Calls `torch::lazy::LowerTorchMlirBuiltin(function, op().op, shapes(), arguments, kwarguments)`.
4. Asserts the result count matches the expected number of return values.

**Diagram: `GenMlirLazyIr.lowering_function` — Generated `Lower()` Structure**

```mermaid
flowchart TD
    Entry["Lower(function, loctx)"]
    Args["Build arguments vector\nfor each positional_arg:\n  if lazy_value: loctx->GetOutputOp(operand(i++))\n  else: (name, scalar_value)"]
    Kwargs["Build kwarguments vector\n  keyword_values: loctx->GetOutputOp(operand(i++))\n  keyword_scalars: (name, scalar)"]
    Call["LowerTorchMlirBuiltin(\n  function, op().op, shapes(),\n  arguments, kwarguments\n)"]
    Check["TORCH_CHECK_EQ(out.size(), N)"]
    Return["return out"]

    Entry --> Args --> Kwargs --> Call --> Check --> Return
```

Sources: [build_tools/autogen_ltc_backend.py:44-109]()

---

## Configuration File: `autogen_ltc_backend.yaml`

`build_tools/autogen_ltc_backend.yaml` [build_tools/autogen_ltc_backend.yaml:1-96]() is the authoritative control file for the autogeneration process. It is read by `GenTorchMlirLTC.generate_native_functions`.

### Sections

| Section | Purpose |
|---|---|
| `blacklist` | Ops fully excluded from generation |
| `supported` | Ops included as `supported` (not `full_codegen`), typically view ops or ops already handled via custom paths |
| `symint` | Ops that receive symbolic integers (`c10::SymInt`) for size arguments |
| `additional_ops` | Ops added to `supported` that are not in `GeneratedTorchOps.td` |
| `non_native` | Synthetic op specifications for ops that have no corresponding native ATen function; these generate IR node classes only |
| `whitelist` | Ops added to `full_codegen` even without a Torch-MLIR dialect op entry |

### Notable Entries

**Blacklisted ops** [build_tools/autogen_ltc_backend.yaml:1-31]():

- `_index_put_impl` — replaced by `index_put` (supports optional indices)
- `_convolution`, `detach`, `item`, `size`, `copy_` — compilation errors
- View ops (`permute`, `view`, `squeeze`, `unsqueeze`, etc.) — replaced by functionalized alternatives

**Supported (no full codegen)** [build_tools/autogen_ltc_backend.yaml:33-63]():

- `_to_copy`, `clone`, `_unsafe_view` — have custom implementations
- `index.Tensor`, `index_put` — handled explicitly
- Ops required for functionalization: `lift`, `lift_fresh`, `block_diag`, `t`, `pixel_shuffle`, etc.

**`non_native` entries** [build_tools/autogen_ltc_backend.yaml:86-96](): These define synthetic IR nodes that do not correspond directly to ATen native functions:

| Entry | `opkind` | Properties |
|---|---|---|
| `scalar(Scalar value, ScalarType type) -> Tensor` | `at::prim::Constant` | `ShapeCompute`, `TreatScalarsAsConstants` |
| `expand(Tensor input, int[] size, bool is_scalar_expand) -> Tensor` | *(none)* | *(none)* |
| `cast(Tensor input, ScalarType dtype, ScalarType? stype) -> Tensor` | `ltc_cast` | `ShapeCompute` |

Sources: [build_tools/autogen_ltc_backend.yaml:1-96]()

---

## Incremental Regeneration via Hashing

`GenTorchMlirLTC.calculate_hash` [build_tools/autogen_ltc_backend.py:153-170]() computes a SHA-256 hash over all inputs that could affect the generated output:

- `autogen_ltc_backend.py` itself
- `autogen_ltc_backend.yaml`
- `GeneratedTorchOps.td`
- `generated_native_functions.yaml`
- `shape_inference.cpp`
- `torchgen/dest/lazy_ir.py`
- `torchgen/api/lazy.py`
- `torchgen/model.py`

The `main` function [build_tools/autogen_ltc_backend.py:505-518]() reads the previous hash from `generated_backend.hash`, compares it to the newly computed hash, and skips regeneration if they match (unless `--force` is specified). This avoids unnecessary regeneration during incremental builds.

Sources: [build_tools/autogen_ltc_backend.py:153-170](), [build_tools/autogen_ltc_backend.py:505-518]()

---

## File Layout

```
projects/ltc/
└── csrc/
    └── base_lazy_backend/
        ├── mlir_node.h               # TorchMlirNode base class
        ├── mlir_lowering_context.h   # MlirLoweringContext
        ├── mlir_native_functions.cpp # impl_path for torchgen
        ├── shape_inference.cpp       # Hand-written shape inference defs
        └── generated/                # Symlink → <binary_dir>/projects/ltc/.../generated/
            ├── shape_inference.h     # Auto-generated declarations
            ├── shape_inference.cpp   # Auto-generated stubs (missing defs only)
            ├── LazyIr.h              # Auto-generated lazy IR node headers
            ├── LazyIr.cpp            # Auto-generated lazy IR node bodies
            └── RegisterLazy*.cpp     # Auto-generated dispatch registration

build_tools/
├── autogen_ltc_backend.py            # Orchestration script (GenTorchMlirLTC)
└── autogen_ltc_backend.yaml          # Op selection configuration
```

**Diagram: Code Entity Map for LTC Backend**

```mermaid
flowchart LR
    subgraph "build_tools/"
        ScriptPy["autogen_ltc_backend.py\nGenTorchMlirLTC\nGenMlirLazyIr"]
        ConfigYaml["autogen_ltc_backend.yaml\nblacklist / supported /\nsymint / non_native"]
    end

    subgraph "torchgen (PyTorch)"
        GenLazyIR["torchgen.dest.GenLazyIR\n(base class for GenMlirLazyIr)"]
        RunGenLazy["torchgen.gen_lazy_tensor\n.run_gen_lazy_tensor()"]
        GenLazyShapeInf["torchgen.dest\n.GenLazyShapeInferenceDefinition"]
        ParseNativeYaml["torchgen.gen\n.parse_native_yaml()"]
        ParseBackendYaml["torchgen.gen_backend_stubs\n.parse_backend_yaml()"]
    end

    subgraph "projects/ltc/csrc/base_lazy_backend/"
        MlirNodeH["mlir_node.h\nTorchMlirNode"]
        MlirLoweringCtx["mlir_lowering_context.h\nMlirLoweringContext"]
        ShapeInfCpp["shape_inference.cpp\n(manual defs)"]
    end

    subgraph "generated/"
        GenShapeH["shape_inference.h"]
        GenShapeCpp["shape_inference.cpp\n(stubs)"]
        LazyIrH["LazyIr.h"]
        LazyIrCpp["LazyIr.cpp"]
        RegisterLazy["RegisterLazy*.cpp"]
    end

    ScriptPy -->|"uses"| GenLazyIR
    ScriptPy -->|"calls"| RunGenLazy
    ScriptPy -->|"calls"| GenLazyShapeInf
    ScriptPy -->|"calls"| ParseNativeYaml
    ScriptPy -->|"calls"| ParseBackendYaml
    ConfigYaml -->|"read by"| ScriptPy
    RunGenLazy -->|"produces"| LazyIrH
    RunGenLazy -->|"produces"| LazyIrCpp
    RunGenLazy -->|"produces"| RegisterLazy
    GenLazyShapeInf -->|"produces"| GenShapeH
    ScriptPy -->|"produces stubs in"| GenShapeCpp
    ShapeInfCpp -->|"compared against"| GenShapeH
    MlirNodeH -->|"node_base_hdr for"| RunGenLazy
    MlirLoweringCtx -->|"used by"| LazyIrCpp
```

Sources: [build_tools/autogen_ltc_backend.py:112-146](), [build_tools/autogen_ltc_backend.py:474-497]()

---

## Relationship to the Torch MLIR Dialect

The LTC backend's generated `Lower()` implementations call `LowerTorchMlirBuiltin`, which maps lazy IR nodes to Torch dialect operations using the JIT operator registry. The `TorchMlirOpVector` returned by `Lower()` contains MLIR `Value`s in the Torch dialect.

This means the LTC execution path ultimately produces the same Torch MLIR dialect IR as the FX importer or JIT IR importer, making it compatible with the same downstream lowering pipelines (see pages [2.4](#2.4) and [4](#4)).

The set of ops the LTC backend can lower is determined by what is in `GeneratedTorchOps.td` — the same file that defines the Torch dialect operations. This coupling is enforced in `generate_native_functions` by using `grep` on `GeneratedTorchOps.td` as the primary op source [build_tools/autogen_ltc_backend.py:229-244]().

Sources: [build_tools/autogen_ltc_backend.py:44-109](), [build_tools/autogen_ltc_backend.py:229-244]()

---

# Page: Conversion Pipelines

# Conversion Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/CMakeLists.txt](include/torch-mlir/Conversion/CMakeLists.txt)
- [include/torch-mlir/Conversion/Passes.td](include/torch-mlir/Conversion/Passes.td)
- [include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h](include/torch-mlir/Conversion/TorchToLinalg/TorchToLinalg.h)
- [include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h](include/torch-mlir/Conversion/TorchToTMTensor/TorchToTMTensor.h)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt](include/torch-mlir/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.h)
- [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td](include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [lib/Conversion/CMakeLists.txt](lib/Conversion/CMakeLists.txt)
- [lib/Conversion/Passes.cpp](lib/Conversion/Passes.cpp)
- [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp](lib/Conversion/TorchToLinalg/TorchToLinalg.cpp)
- [lib/Conversion/TorchToLinalg/Uncategorized.cpp](lib/Conversion/TorchToLinalg/Uncategorized.cpp)
- [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp](lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp)
- [lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp](lib/Dialect/TorchConversion/Transforms/BackendTypeConversionPasses.cpp)
- [lib/Dialect/TorchConversion/Transforms/CMakeLists.txt](lib/Dialect/TorchConversion/Transforms/CMakeLists.txt)
- [lib/Dialect/TorchConversion/Transforms/Passes.cpp](lib/Dialect/TorchConversion/Transforms/Passes.cpp)
- [lib/InitAll.cpp](lib/InitAll.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/stablehlo_backends/linalg_on_tensors.py](projects/pt1/python/torch_mlir_e2e_test/stablehlo_backends/linalg_on_tensors.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/constant_alloc.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/constant_alloc.py)
- [test/Conversion/TorchToLinalg/spectral.mlir](test/Conversion/TorchToLinalg/spectral.mlir)
- [test/Dialect/Torch/decompose-complex-ops.mlir](test/Dialect/Torch/decompose-complex-ops.mlir)
- [test/Dialect/Torch/maximize-value-semantics.mlir](test/Dialect/Torch/maximize-value-semantics.mlir)
- [test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir](test/Dialect/TorchConversion/finalizing-backend-type-conversion.mlir)

</details>



This document covers the conversion pipelines that transform Torch dialect operations into backend-specific representations. These pipelines bridge the gap between the high-level Torch operations and various execution backends like Linalg-on-Tensors, TOSA, and StableHLO.

For information about the Torch dialect itself, see [Torch Dialect and Operations](#2.1). For details about specific backend conversions, see [Torch to Linalg](#4.1), [Torch to TOSA](#4.2), and [Torch to StableHLO](#4.3).

## Overview

The conversion system implements three primary backend targets, each with its own conversion pass and verification contract:

| Backend | Primary Conversion Pass | Verification Pass | Target Dialects |
|---------|------------------------|-------------------|-----------------|
| Linalg-on-Tensors | `ConvertTorchToLinalg` | `VerifyLinalgOnTensorsBackendContract` | Linalg, Tensor, Arith, SCF |
| TOSA | `ConvertTorchToTosa` | `VerifyTosaBackendContract` | TOSA, Tensor, Arith |
| StableHLO | `ConvertTorchToStablehlo` | `VerifyStablehloBackendContract` | StableHLO, Chlo, Tensor, Arith |

Sources: [lib/Dialect/TorchConversion/Transforms/Passes.cpp:48-194](), [include/torch-mlir/Conversion/Passes.td:19-176]()

### Conversion Pipeline Architecture

Pipeline Architecture showing the major passes and their target dialects:

```mermaid
graph TB
    subgraph "Torch Dialect Input"
        Input["Torch Dialect<br/>~1500 operations"]
    end
    
    subgraph "Linalg Pipeline"
        L1["ConvertTorchToTMTensor"]
        L2["ConvertTorchToLinalg"]
        L3["ConvertTorchToSCF"]
        L4["ConvertTorchToArith"]
        L5["ConvertTorchToTensor"]
        LinalgOut["linalg.generic<br/>linalg.matmul<br/>linalg.pooling_*<br/>tensor.extract_slice"]
    end
    
    subgraph "TOSA Pipeline"
        T1["ConvertTorchToTosa"]
        T2["TosaLayerwiseConstantFold"]
        T3["TosaMakeBroadcastable"]
        TosaOut["tosa.conv2d<br/>tosa.matmul<br/>tosa.add<br/>tosa.rescale"]
    end
    
    subgraph "StableHLO Pipeline"
        S1["ConvertTorchToStablehlo"]
        S2["ChloLegalizeToStablehlo"]
        S3["StablehloCanonicalizeDynamism"]
        StablehloOut["stablehlo.dot_general<br/>stablehlo.convolution<br/>chlo.broadcast_add"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> LinalgOut
    
    Input --> T1
    T1 --> T2
    T2 --> T3
    T3 --> TosaOut
    
    Input --> S1
    S1 --> S2
    S2 --> S3
    S3 --> StablehloOut
```

Sources: [lib/Dialect/TorchConversion/Transforms/Passes.cpp:69-194](), [include/torch-mlir/Conversion/Passes.td:19-176]()

## Conversion Pattern Organization

Each conversion pass is implemented using MLIR's dialect conversion infrastructure with `OpConversionPattern` templates. The patterns are organized by operation category:

### Pattern Class Hierarchy

Conversion pattern templates used across backends:

```mermaid
graph TD
    Base["OpConversionPattern<AtenOpT>"]
    
    subgraph "Linalg Patterns"
        L1["ConvertAtenMmOp"]
        L2["ConvertAtenMatmulOp"]
        L3["ConvertAtenConvolutionOp"]
        L4["ConvertAtenMaxPool2dOp"]
        L5["ConvertAtenViewOp"]
    end
    
    subgraph "TOSA Patterns"
        T1["ConvertAtenUnaryOp<AtenOp, TosaOp>"]
        T2["ConvertAtenBinaryOp<AtenOp, TosaOp>"]
        T3["ConvertAtenAddSubOp<AtenOp, TosaOp>"]
        T4["ConvertAtenMulOp"]
        T5["ConvertAtenCompareOp<AtenOp>"]
    end
    
    subgraph "StableHLO Patterns"
        S1["ConvertAtenUnaryOp<AtenOpT, StablehloOpT>"]
        S2["ConvertAtenBinaryBroadcastOp<AtenOpT, ChloOpT>"]
        S3["ConvertAtenAddSubOp<AtenOpT, ChloOpT>"]
        S4["ConvertAtenMulDivOp<AtenOpT, ChloOpT>"]
        S5["ConvertAtenCompareOp<AtenOpT>"]
    end
    
    Base --> L1
    Base --> L2
    Base --> L3
    Base --> L4
    Base --> L5
    
    Base --> T1
    Base --> T2
    Base --> T3
    Base --> T4
    Base --> T5
    
    Base --> S1
    Base --> S2
    Base --> S3
    Base --> S4
    Base --> S5
```

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-205](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:261-747](), [lib/Conversion/TorchToStablehlo/Basic.cpp:134-605]()

## Conversion Pass Implementation Details

### Common Pattern Infrastructure

All conversion passes use a shared pattern infrastructure based on MLIR's `OpConversionPattern`. Key utilities include:

| Utility Function | Purpose | Used By |
|-----------------|---------|---------|
| `verifyLinalgCompatibleTypes` | Validates tensor types for conversion | Linalg conversions |
| `getTypeConverter()->convertType()` | Converts Torch types to backend types | All conversions |
| `getTensorSizes()` | Extracts dynamic dimensions | All conversions |
| `createZeroInitTensor()` | Creates zero-initialized output tensors | Linalg conversions |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-94](), [lib/Conversion/Utils/Utils.cpp]()

### Example: Matrix Multiplication Patterns

Matrix multiplication lowering across backends:

```mermaid
graph LR
    Input["aten.mm<br/>aten.matmul<br/>aten.linear"]
    
    subgraph "Linalg"
        LCheck["Rank validation<br/>verifyLinalgCompatibleTypes"]
        LQuant["Quantization check<br/>getZeroPoint"]
        LOp["linalg.matmul<br/>linalg.quantized_matmul"]
    end
    
    subgraph "TOSA"
        TReshape["Reshape handling<br/>broadcast dimensions"]
        TOp["tosa.matmul<br/>tosa.fully_connected"]
    end
    
    subgraph "StableHLO"
        SBcast["Broadcast ranks<br/>broadcastRanks"]
        SOp["stablehlo.dot_general"]
    end
    
    Input --> LCheck
    LCheck --> LQuant
    LQuant --> LOp
    
    Input --> TReshape
    TReshape --> TOp
    
    Input --> SBcast
    SBcast --> SOp
```

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-205](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Linear.cpp]()

### Linalg-on-Tensors Conversion Organization

The Linalg conversion is split across multiple specialized files:

| File | Operations Covered | Key Patterns |
|------|-------------------|-------------|
| `Linear.cpp` | Matrix operations, convolutions | `ConvertAtenMmOp`, `ConvertAtenMatmulOp`, `ConvertAtenConvolutionOp` |
| `DataMovement.cpp` | Slicing, indexing, reshaping | `ConvertAtenSliceTensorOp`, `ConvertAtenViewOp`, `ConvertAtenTransposeIntOp` |
| `Pooling.cpp` | Pooling operations | `ConvertAtenMaxPool2dOp`, `ConvertAtenAvgPool2dOp`, `ConvertAtenAdaptiveAvgPool2dOp` |
| `Reduction.cpp` | Reduction operations | `ConvertAtenSumOp`, `ConvertAtenMaxDimOp`, `ConvertAtenMinDimOp` |
| `IndirectDataMovement.cpp` | Gather/scatter operations | `ConvertAtenGatherOp`, `ConvertAtenScatterOp`, `ConvertAtenIndexSelectOp` |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:1-8](), [lib/Conversion/TorchToLinalg/DataMovement.cpp:1-8](), [lib/Conversion/TorchToLinalg/Pooling.cpp:1-8](), [lib/Conversion/TorchToLinalg/Reduction.cpp:1-8](), [lib/Conversion/TorchToLinalg/IndirectDataMovement.cpp:1-8]()

### TOSA Conversion Organization

TOSA conversions use templated patterns for common operation types:

#### Unary and Binary Operation Templates

Template classes for systematic operation conversion:

```mermaid
graph TD
    subgraph "Unary Templates"
        U1["ConvertAtenUnaryPromoteToFPOp<AtenOpT, TosaOpT>"]
        U2["ConvertAtenUnaryOp<AtenOpT, TosaOpT>"]
        UExamples["Examples:<br/>aten.tanh → tosa.tanh<br/>aten.sigmoid → tosa.sigmoid<br/>aten.exp → tosa.exp"]
    end
    
    subgraph "Binary Templates"
        B1["ConvertAtenBinaryOp<AtenOpT, TosaOpT>"]
        B2["ConvertAtenAddSubOp<AtenOpT, TosaOpT>"]
        B3["ConvertAtenMulOp<AtenOpT>"]
        B4["ConvertAtenCompareOp<AtenOpT>"]
        BExamples["Examples:<br/>aten.add → tosa.add + tosa.mul<br/>aten.mul → tosa.mul<br/>aten.gt → tosa.greater"]
    end
    
    subgraph "Utilities"
        Util1["torchScalarToTosaTensor"]
        Util2["torchAlphaToTosaTensor"]
        Util3["tosaCastTensorToType"]
    end
    
    U1 --> UExamples
    U2 --> UExamples
    
    B1 --> BExamples
    B2 --> BExamples
    B2 --> Util2
    B3 --> BExamples
    B4 --> BExamples
    
    B1 --> Util1
    B2 --> Util1
    B1 --> Util3
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:261-813](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:398-507]()

#### TOSA-Specific Utilities

Key utility functions for TOSA conversion:

| Function | Purpose | Location |
|----------|---------|----------|
| `torchScalarToTosaTensor` | Converts Torch scalar values to TOSA constant tensors | [TorchToTosa.cpp:398-481]() |
| `buildRescale` | Creates TOSA rescale operations for quantization | [TosaLegalizeUtils.cpp:38-81]() |
| `tosaCastTensorToType` | Safe type casting with TOSA compatibility checks | [TosaLegalizeUtils.cpp:312-400]() |
| `getZerosLikeTensor` | Creates zero-initialized tensors | [TosaLegalizeUtils.cpp:126-143]() |

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:398-507](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:21-400]()

### StableHLO Conversion Organization

StableHLO conversions are organized by operation category:

| File | Operation Category | Example Patterns |
|------|-------------------|------------------|
| `Basic.cpp` | Unary/binary/comparison ops | `ConvertAtenUnaryOp`, `ConvertAtenBinaryBroadcastOp`, `ConvertAtenCompareOp` |
| `Linear.cpp` | Matrix operations | `ConvertAtenMatmulOp`, `ConvertAtenMmOp`, `ConvertAtenLinearOp` |
| `Pooling.cpp` | Pooling operations | `ConvertAtenMaxPool2dOp`, `ConvertAtenAvgPool2dOp` |
| `ViewLike.cpp` | Shape manipulation | `ConvertAtenViewOp`, `ConvertAtenReshapeOp`, `ConvertAtenTransposeOp` |
| `GatherScatter.cpp` | Index operations | `ConvertAtenGatherOp`, `ConvertAtenScatterOp`, `ConvertAtenIndexSelectOp` |
| `Reduction.cpp` | Reduction operations | `ConvertAtenSumOp`, `ConvertAtenMaxOp`, `ConvertAtenMinOp` |

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:1-10](), [lib/Conversion/TorchToStablehlo/Linear.cpp:1-10](), [lib/Conversion/TorchToStablehlo/Pooling.cpp:1-10](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:1-10](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:1-10](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:1-10]()

#### StableHLO Broadcasting and Type Promotion

StableHLO uses Chlo (Client HLO) for broadcasting:

```mermaid
graph LR
    Input["Torch binary op<br/>aten.add, aten.mul, etc."]
    
    Check["broadcastRanks<br/>Ensure compatible ranks"]
    Promote["hlo::promoteType<br/>Unify element types"]
    
    subgraph "Chlo Operations"
        ChloOp["chlo.broadcast_add<br/>chlo.broadcast_mul<br/>chlo.broadcast_compare"]
    end
    
    Lower["ChloLegalizeToStablehlo"]
    
    subgraph "StableHLO Operations"
        StablehloOp["stablehlo.add<br/>stablehlo.multiply<br/>stablehlo.compare"]
    end
    
    Input --> Check
    Check --> Promote
    Promote --> ChloOp
    ChloOp --> Lower
    Lower --> StablehloOp
```

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:36-62](), [lib/Conversion/TorchToStablehlo/Basic.cpp:318-401](), [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp]()

## Operation Coverage Examples

### Elementwise Operations

Example elementwise operation conversions across backends:

| Torch Operation | Linalg | TOSA | StableHLO |
|----------------|--------|------|-----------|
| `aten.tanh` | `linalg.generic` with `math.tanh` | `tosa.tanh` | `stablehlo.tanh` |
| `aten.sigmoid` | `linalg.generic` with sigmoid formula | `tosa.sigmoid` | `stablehlo.logistic` |
| `aten.relu` | `linalg.generic` with `arith.maximumf` | `tosa.clamp` | `stablehlo.maximum` |
| `aten.exp` | `linalg.generic` with `math.exp` | `tosa.exp` | `stablehlo.exponential` |
| `aten.add` | `linalg.generic` with `arith.addf` | `tosa.add` | `chlo.broadcast_add` |
| `aten.mul` | `linalg.generic` with `arith.mulf` | `tosa.mul` | `chlo.broadcast_multiply` |

Sources: [test/Conversion/TorchToTosa/basic.mlir:3-257](), [lib/Conversion/TorchToLinalg](), [lib/Conversion/TorchToStablehlo/Basic.cpp:134-220]()

### Convolution Operations

Convolution lowering strategies:

| Aspect | Linalg Approach | TOSA Approach | StableHLO Approach |
|--------|----------------|---------------|-------------------|
| **Layout Conversion** | Direct NCHW/NHWC handling | Requires transpose to NHWC | Uses native HLO layout |
| **Padding** | `tensor.pad` operation | Explicit padding in `tosa.conv2d` | Padding attribute in `stablehlo.convolution` |
| **Dilation** | Attribute on `linalg.conv_*` | Attribute on `tosa.conv2d` | Window dilation in `stablehlo.convolution` |
| **Groups** | Handled via reshape/slice | Handled via weight transform | Native group convolution support |
| **Result** | `linalg.conv_2d_nchw_fchw` | `tosa.conv2d` (after transpose) | `stablehlo.convolution` |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Linear.cpp]()

### Pooling Operations

Pooling operation patterns:

```mermaid
graph TD
    Input["aten.max_pool2d<br/>aten.avg_pool2d"]
    
    subgraph "Linalg Path"
        L1["Compute padding<br/>getOutputDimForPoolOps"]
        L2["Pad input tensor<br/>padInputTensor"]
        L3["linalg.pooling_nchw_max<br/>linalg.pooling_nchw_sum"]
        L4["Optional: divide for avg"]
    end
    
    subgraph "TOSA Path"
        T1["Transpose NCHW→NHWC"]
        T2["tosa.max_pool2d<br/>tosa.avg_pool2d"]
        T3["Transpose NHWC→NCHW"]
    end
    
    subgraph "StableHLO Path"
        S1["Create window config"]
        S2["stablehlo.reduce_window<br/>with max/sum computation"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    
    Input --> T1
    T1 --> T2
    T2 --> T3
    
    Input --> S1
    S1 --> S2
```

Sources: [lib/Conversion/TorchToLinalg/Pooling.cpp:149-214](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Pooling.cpp]()

## Specialized Conversion Utilities

### Quantization Support

Quantization handling in different backends:

| Backend | Quantization Strategy | Key Functions |
|---------|----------------------|---------------|
| Linalg | `linalg.quantized_matmul`, `linalg.quantized_batch_matmul` | `getZeroPoint()`, `signShift()` |
| TOSA | `tosa.rescale` for requantization | `buildRescale()`, `buildRescaleToInt32()` |
| StableHLO | Manual dequant/quant with rescale | Limited direct support |

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:31-50](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:38-94]()

### Reduction Operations

Reduction pattern implementation across backends:

```mermaid
graph LR
    Input["aten.sum.dim_IntList<br/>aten.mean.dim<br/>aten.max.dim"]
    
    subgraph "Linalg"
        L1["Create init tensor<br/>createZeroInitTensor"]
        L2["linalg.reduce<br/>with reduction body"]
        L3["Optional: reshape<br/>if keepdim=false"]
    end
    
    subgraph "TOSA"
        T1["tosa.reduce_sum<br/>tosa.reduce_max<br/>Loop over dims"]
        T2["Optional: reshape<br/>and rescale"]
    end
    
    subgraph "StableHLO"
        S1["Create initial value<br/>createInitialValueForReduceOp"]
        S2["stablehlo.reduce<br/>with region computation"]
    end
    
    Input --> L1
    L1 --> L2
    L2 --> L3
    
    Input --> T1
    T1 --> T2
    
    Input --> S1
    S1 --> S2
```

Sources: [lib/Conversion/TorchToLinalg/Reduction.cpp:29-122](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:44-112]()

## Type Conversion Infrastructure

### Backend Type Conversion Flow

Type conversion in the conversion pipelines:

```mermaid
graph TD
    subgraph "Torch Types"
        T1["!torch.vtensor<[?,?,?],f32>"]
        T2["!torch.int"]
        T3["!torch.float"]
        T4["!torch.bool"]
    end
    
    subgraph "Type Converter"
        TC["TorchConversion::TypeConverter"]
        TCFunc["convertType()"]
    end
    
    subgraph "Backend Types"
        B1["tensor<?x?x?xf32>"]
        B2["i64 / index"]
        B3["f64 / f32"]
        B4["i1"]
    end
    
    subgraph "Function Conversion"
        FC1["FuncBackendTypeConversionPass"]
        FC2["FinalizingBackendTypeConversionPass"]
    end
    
    T1 --> TC
    T2 --> TC
    T3 --> TC
    T4 --> TC
    
    TC --> TCFunc
    TCFunc --> B1
    TCFunc --> B2
    TCFunc --> B3
    TCFunc --> B4
    
    TC --> FC1
    FC1 --> FC2
```

Sources: [include/torch-mlir/Dialect/TorchConversion/Transforms/Passes.td:15-57](), [lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp]()

### Materialization Functions

Type materialization during conversion:

| Materialization Type | Purpose | Example |
|---------------------|---------|---------|
| `materializeSourceConversion` | Converts from backend type back to Torch type | `torch_c.from_builtin_tensor` |
| `materializeTargetConversion` | Converts from Torch type to backend type | `torch_c.to_builtin_tensor` |
| `materializeArgumentConversion` | Converts function arguments during signature rewrite | Used in `FuncBackendTypeConversionPass` |

Sources: [lib/Dialect/TorchConversion/Transforms/BackendTypeConversion.cpp]()

## Backend Contract Verification

Each backend defines a specific contract that the converted IR must satisfy:

### Verification Architecture

Backend contract verification process:

```mermaid
graph TD
    Input["Converted IR<br/>After conversion passes"]
    
    subgraph "Verification Components"
        TC["TypeConverter<br/>Backend-specific type conversion rules"]
        CT["ConversionTarget<br/>Legal operations and dialects"]
        Check["applyFullConversion<br/>Verify all ops are legal"]
    end
    
    subgraph "Linalg Contract"
        LC1["Legal: Linalg, Tensor, Arith, SCF, Math"]
        LC2["All types must be builtin types"]
        LC3["No Torch dialect operations"]
    end
    
    subgraph "TOSA Contract"
        TC1["Legal: TOSA, Tensor, Arith"]
        TC2["Limited tensor operations allowed"]
        TC3["Specific arith ops: ExtSI, Constant, IndexCast"]
    end
    
    subgraph "StableHLO Contract"
        SC1["Legal: StableHLO, Chlo, Tensor, Arith"]
        SC2["Shape operations allowed"]
        SC3["All tensor types must have known element type"]
    end
    
    Input --> TC
    Input --> CT
    TC --> Check
    CT --> Check
    
    Check --> LC1
    Check --> LC2
    Check --> LC3
    
    Check --> TC1
    Check --> TC2
    Check --> TC3
    
    Check --> SC1
    Check --> SC2
    Check --> SC3
```

Sources: [lib/Dialect/TorchConversion/Transforms/VerifyLinalgOnTensorsBackendContract.cpp](), [lib/Dialect/TorchConversion/Transforms/VerifyTosaBackendContract.cpp:24-66](), [lib/Dialect/TorchConversion/Transforms/VerifyStablehloBackendContract.cpp]()

### Common Verification Failures

Typical issues caught by backend verification:

| Issue | Backend | Cause |
|-------|---------|-------|
| Unconverted Torch ops | All | Missing conversion pattern for operation |
| Type mismatch | All | Incorrect type converter configuration |
| Illegal dialect operations | TOSA | Operation not in TOSA spec (e.g., complex `tensor.extract_slice`) |
| Dynamic shapes | StableHLO (with `enableStaticShape`) | Shape inference incomplete |
| Quantization artifacts | TOSA | Incorrect `tosa.rescale` insertion |

Sources: [lib/Dialect/TorchConversion/Transforms/VerifyLinalgOnTensorsBackendContract.cpp](), [lib/Dialect/TorchConversion/Transforms/VerifyTosaBackendContract.cpp:24-66](), [lib/Dialect/TorchConversion/Transforms/VerifyStablehloBackendContract.cpp]()

## Integration with Overall System

The conversion pipelines integrate with the broader torch-mlir system through several key registration points:

### Registration Architecture

```mermaid
graph TD
    subgraph "Top-Level Registration"
        A["registerAllPasses"]
        B["registerTorchConversionPasses"] 
        C["registerConversionPasses"]
    end
    
    subgraph "Pipeline Registration"
        D["torch-backend-to-linalg-on-tensors-backend-pipeline"]
        E["torch-backend-to-tosa-backend-pipeline"]
        F["torch-backend-to-stablehlo-backend-pipeline"]
    end
    
    subgraph "Pass Registration"
        G["TorchConversionPassIncGen"]
        H["ConversionPassIncGen"]
    end
    
    A --> B
    A --> C
    B --> D
    B --> E
    B --> F
    C --> G
    C --> H
```

Sources: [lib/InitAll.cpp:67-86](), [lib/Dialect/TorchConversion/Transforms/Passes.cpp:47-66]()

The conversion pipelines serve as the critical bridge between the frontend import systems and the backend execution environments, providing a systematic and verifiable path for lowering high-level Torch operations to efficient backend representations.

---

# Page: Torch to Linalg

# Torch to Linalg

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/TorchToLinalg/Utils.h](include/torch-mlir/Conversion/TorchToLinalg/Utils.h)
- [lib/Conversion/TorchToLinalg/DataMovement.cpp](lib/Conversion/TorchToLinalg/DataMovement.cpp)
- [lib/Conversion/TorchToLinalg/IndirectDataMovement.cpp](lib/Conversion/TorchToLinalg/IndirectDataMovement.cpp)
- [lib/Conversion/TorchToLinalg/Linear.cpp](lib/Conversion/TorchToLinalg/Linear.cpp)
- [lib/Conversion/TorchToLinalg/Pooling.cpp](lib/Conversion/TorchToLinalg/Pooling.cpp)
- [lib/Conversion/TorchToLinalg/Random.cpp](lib/Conversion/TorchToLinalg/Random.cpp)
- [lib/Conversion/TorchToLinalg/TensorConstructors.cpp](lib/Conversion/TorchToLinalg/TensorConstructors.cpp)
- [lib/Conversion/TorchToLinalg/TensorScalarInterop.cpp](lib/Conversion/TorchToLinalg/TensorScalarInterop.cpp)
- [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp](lib/Conversion/TorchToLinalg/TorchToLinalg.cpp)
- [lib/Conversion/TorchToLinalg/Uncategorized.cpp](lib/Conversion/TorchToLinalg/Uncategorized.cpp)
- [lib/Conversion/TorchToLinalg/Utils.cpp](lib/Conversion/TorchToLinalg/Utils.cpp)
- [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp](lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/backprop.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/backprop.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/conv.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/conv.py)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/pooling.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/pooling.py)
- [test/Conversion/TorchToLinalg/basic.mlir](test/Conversion/TorchToLinalg/basic.mlir)
- [test/Conversion/TorchToLinalg/convolution.mlir](test/Conversion/TorchToLinalg/convolution.mlir)
- [test/Conversion/TorchToLinalg/convolution_bwd.mlir](test/Conversion/TorchToLinalg/convolution_bwd.mlir)
- [test/Conversion/TorchToLinalg/flatten.mlir](test/Conversion/TorchToLinalg/flatten.mlir)
- [test/Conversion/TorchToLinalg/pooling.mlir](test/Conversion/TorchToLinalg/pooling.mlir)
- [test/Conversion/TorchToLinalg/unsqueeze.mlir](test/Conversion/TorchToLinalg/unsqueeze.mlir)
- [test/Conversion/TorchToLinalg/view.mlir](test/Conversion/TorchToLinalg/view.mlir)
- [test/Conversion/TorchToLinalg/view_strict.mlir](test/Conversion/TorchToLinalg/view_strict.mlir)
- [test/Dialect/Torch/decompose-complex-ops.mlir](test/Dialect/Torch/decompose-complex-ops.mlir)
- [test/Dialect/Torch/maximize-value-semantics.mlir](test/Dialect/Torch/maximize-value-semantics.mlir)

</details>



## Purpose and Scope

This page documents the `ConvertTorchToLinalg` pass and its supporting infrastructure. It covers the transformation of Torch dialect operations (on `!torch.vtensor` types) into equivalent operations in the Linalg, Tensor, Arith, Math, SCF, and ControlFlow dialects.

This is one of three backend lowering targets. For the TOSA and StableHLO paths, see [Torch to TOSA](#4.2) and [Torch to StableHLO](#4.3). For the broader context of where this pass fits in the overall pipeline, see [Lowering Passes and Pipelines](#2.4) and [Conversion Pipelines](#4).

---

## Overview

The pass converts Torch ATen operations to structured loop representations using `linalg.generic`, named Linalg ops (`linalg.matmul`, `linalg.pooling_*`, etc.), and tensor dialect primitives. The conversion is **partial**: ops not matched by the registered patterns remain and cause `applyPartialConversion` to fail with an error.

A prerequisite pass, `MaximizeValueSemantics`, must run before this pass. It converts `!torch.tensor` (mutable, non-value-semantic) to `!torch.vtensor` (immutable, value-semantic) wherever possible. The Linalg conversion only handles `!torch.vtensor` operands.

**Pass entry points** defined in [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:101-111]():

| Factory Function | Description |
|---|---|
| `createConvertTorchToLinalgPass()` | Default pass with `allowNonFinites=false` |
| `createConvertTorchToLinalgPass(bool allowNonFinites)` | Configurable pass |

The `allowNonFinites` option controls whether -infinity is represented as the IEEE bit pattern `0xFF800000` (true, hardware-friendly) or as a large negative float constant (false, conservative).

---

## Architecture

**Diagram: ConvertTorchToLinalg pass structure**

```mermaid
flowchart TD
    P["ConvertTorchToLinalg\n(TorchToLinalg.cpp)"]
    P --> A["populateTensorScalarInteropPatternsAndLegality\n(TensorScalarInterop.cpp)"]
    P --> B["populateLinearPatternsAndLegality\n(Linear.cpp)"]
    P --> C["populatePoolingPatternsAndLegality\n(Pooling.cpp)"]
    P --> D["populateRandomPatternsAndLegality\n(Random.cpp)"]
    P --> E["populateUncategorizedPatternsAndLegality\n(Uncategorized.cpp)"]
    P --> F["populateReductionPatternsAndLegality\n(Reduction.cpp)"]
    P --> G["populateDataMovementPatternsAndLegality\n(DataMovement.cpp)"]
    P --> H["populateIndirectDataMovementPatternsAndLegality\n(IndirectDataMovement.cpp)"]
    P --> I["populateTensorConstructorsPatternsAndLegality\n(TensorConstructors.cpp)"]
    P --> J["Utils\n(Utils.cpp / Utils.h)"]
    style P fill:none
```

Sources: [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:60-98]()

---

**Diagram: Prerequisite pass and overall data flow**

```mermaid
flowchart LR
    A["!torch.tensor\n(non-value-semantic)"] -->|"MaximizeValueSemantics"| B["!torch.vtensor\n(value-semantic)"]
    B -->|"ConvertTorchToLinalg"| C["linalg / tensor / arith / math ops"]
    C -->|"backend compilation"| D["LLVM IR / hardware"]
```

Sources: [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:1-200](), [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:60-98]()

---

## Prerequisite: MaximizeValueSemantics

**File:** `lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp`

The `MaximizeValueSemantics` pass analyzes use-def chains and eliminates pairs of `torch.copy.to_tensor` / `torch.copy.to_vtensor` ops. It does this via an abstract interpretation of all uses of a `CopyToNonValueTensorOp` within a single basic block.

The central pattern class is `AbstractlyInterpretCopyToNonValueTensorOpUsersWithinABlock`. It classifies users into three categories:

| Category | Examples | Behavior |
|---|---|---|
| `viewLikeOps` | reshape, slice | Produce a new alias |
| `copyLikeOps` | `copy.to_tensor`, `copy.to_vtensor` | Terminal consumers |
| `overwriteTensorContentsOps` | in-place writes | Break aliasing |

If the abstract interpretation succeeds, the pattern rewrites all copies into direct uses of the value-semantic source. The helper `isCastLikeOp` recognizes `TensorStaticInfoCastOp` as a transparent alias. `getCastLikeAliasesOf` walks upward through cast sequences to find the root alias.

Sources: [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp:36-200]()

---

## Sub-Conversion Categories

### Element-wise Operations (`Uncategorized.cpp`)

**File:** `lib/Conversion/TorchToLinalg/Uncategorized.cpp`

The function `createLinalgPayloadCalculationForElementwiseOp` is a large dispatch table that maps Torch ops to scalar computations used as the body of `linalg.generic` ops.

All element-wise patterns follow the same structure:
1. Verify the op has Linalg-compatible types via `verifyLinalgCompatibleTypes`.
2. Build a `linalg.generic` with a parallel iterator for each output dimension.
3. Use `createLinalgPayloadCalculationForElementwiseOp` to generate the scalar body.

**Math unary operations** — dispatched via the `createFpOpWithDtype<MathOpTy>` template that handles dtype promotion for compute vs. storage types:

| Torch Op | MLIR Op |
|---|---|
| `AtenExpOp` | `math.exp` |
| `AtenLogOp` | `math.log` |
| `AtenSqrtOp` | `math.sqrt` |
| `AtenRsqrtOp` | `math.rsqrt` |
| `AtenSinOp` / `AtenCosOp` / `AtenTanOp` | `math.sin` / `math.cos` / `math.tan` |
| `AtenTanhOp` | `math.tanh` |
| `AtenErfOp` | `math.erf` |
| `AtenAbsOp` | `math.absf` or `math.absi` |
| `AtenNegOp` | `arith.negf` |
| `AtenCeilOp` / `AtenFloorOp` | `math.ceil` / `math.floor` |
| `AtenRoundOp` | `math.roundeven` |

**Comparison operations** — handled by `createCompareOp<OpTy>` which dispatches to `arith.cmpf` or `arith.cmpi` based on element type:

| Torch Ops | Predicate |
|---|---|
| `AtenLtScalarOp`, `AtenLtTensorOp` | OLT / slt / ult |
| `AtenGtScalarOp`, `AtenGtTensorOp` | OGT / sgt / ugt |
| `AtenEqScalarOp`, `AtenEqTensorOp` | OEQ / eq |
| `AtenNeScalarOp`, `AtenNeTensorOp` | UNE / ne |

**Activation functions** — computed inline using scalar arith/math ops:

- `AtenReluOp` — `max(x, zero_point)` with special quantized handling (reads zero point from `Aten_MakePerTensorQuantizedTensorOp` via `getZeroPoint`)
- `AtenSigmoidOp` — `1 / (1 + exp(-x))` with dtype promotion
- `AtenGeluOp` — "none" approximation uses `buildUnitNormalCdf`; "tanh" approximation uses the polynomial formula
- `AtenPreluOp` — `pos_part + scale * neg_part`

**Division with rounding modes** — `createDivModePayload<OpT>` handles `AtenDivTensorModeOp` and `AtenDivScalarModeOp` with `"trunc"` (toward zero) and `"floor"` (Python-style) modes.

**Remainder** — `createRemainderPayload<OpT>` implements Python-style remainder (matching sign of the divisor) for both float and integer types.

**Triangular matrix operations** — `createTriangularMatrix` uses `linalg.index` to compare row/column indices against the `diagonal` operand, selecting between the input element and zero.

Sources: [lib/Conversion/TorchToLinalg/Uncategorized.cpp:379-900]()

---

### Linear Algebra (`Linear.cpp`)

**File:** `lib/Conversion/TorchToLinalg/Linear.cpp`

**Diagram: ConvertAtenMatmulOp rank-based dispatch**

```mermaid
flowchart TD
    M["AtenMatmulOp\nlhsRank / rhsRank"]
    M -->|"1,1"| DOT["linalg.dot\n(scalar output)"]
    M -->|"1,2"| VECMAT["linalg.vecmat"]
    M -->|"2,1"| MATVEC["linalg.matvec"]
    M -->|"2,2"| MATMUL["linalg.matmul"]
    M -->|"3,3"| BMM["linalg.batch_matmul"]
    M -->|"4+,4+"| GENERIC["linalg.generic\n(broadcast BMM)"]
    M -->|"quantized"| QMATMUL["linalg.quantized_matmul"]
```

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:240-600]()

`ConvertAtenMmOp` handles the strict 2D case (`AtenMmOp`) and maps directly to `linalg.matmul`. For unsigned integer inputs, it sets `matmulOp.setCast(linalg::TypeFn::cast_unsigned)`.

**Accumulator type promotion** — `getDefaultAccType` selects a wider accumulator type. For example, `f16` inputs accumulate into `f32`, and the result is truncated back after the matmul. This applies to `linalg.dot`, `linalg.vecmat`, `linalg.matvec`, `linalg.matmul`, and `linalg.batch_matmul`.

**Quantized matmul** — When zero points are found on inputs (detected via `getZeroPoint` reading `Aten_MakePerTensorQuantizedTensorOp`), the path switches to `linalg.quantized_matmul`. For unsigned types, `signShift` adjusts values and zero points from uint8 to int8 range before the call.

**Convolution** — `ConvertAtenConvolutionOp` is the main convolution pattern. It detects:

| Case | Linalg Op |
|---|---|
| 1D conv | `linalg.conv_1d_ncw_fcw` |
| 2D conv (non-depthwise) | `linalg.conv_2d_nchw_fchw` |
| 2D depthwise conv | `linalg.depthwise_conv_2d_nchw_chw` |
| 3D conv | `linalg.conv_3d_ncdhw_fcdhw` |
| Transposed conv (1D/2D/3D) | `linalg.conv_*_transpose_*` |
| Grouped conv | Fallback via `linalg.generic` |

`ConvertAtenFlipOp` delegates to `torch_to_linalg::flipTensor` from `Utils.cpp`.

Sources: [lib/Conversion/TorchToLinalg/Linear.cpp:73-900]()

---

### Pooling (`Pooling.cpp`)

**File:** `lib/Conversion/TorchToLinalg/Pooling.cpp`

The file provides a templated `createPoolingOp<OpTy>` that builds:
1. A padded input tensor via `padInputTensor`.
2. An output tensor initialized with `initValue` via `computeOutputTensor`.
3. A window tensor via `tensor.empty`.
4. The pooling op itself.

For 3D pooling, the input and output tensors are permuted from `(n,c,d,h,w)` to `(n,d,h,w,c)` before calling the Linalg pooling op, and permuted back afterward.

| Torch Op | Linalg Op | Init Value |
|---|---|---|
| `AtenMaxPool1dOp` | `linalg.pooling_ncw_max` | `-inf` |
| `AtenMaxPool2dOp` | `linalg.pooling_nchw_max` | `-inf` |
| `AtenMaxPool3dOp` | `linalg.pooling_ncdhw_max` | `-inf` |
| `AtenAvgPool1dOp` | `linalg.pooling_ncw_sum` + div | `0` |
| `AtenAvgPool2dOp` | `linalg.pooling_nchw_sum` + div | `0` |
| `AtenAvgPool3dOp` | `linalg.pooling_ncdhw_sum` + div | `0` |

**MaxPool with indices** — A separate pattern emits two pooling ops (max values + argmax indices). The indices are computed via a `linalg.generic` that uses `linalg.index` to reconstruct the linear index within the pooling window.

**Adaptive average pooling** — `ConvertAtenAdaptiveAvgPool1dOp` and `ConvertAtenAdaptiveAvgPool2dOp` compute effective kernel size and stride dynamically from the ratio of input size to output size when the relationship is divisible. Non-divisible cases emit a more general `linalg.generic`.

**MaxUnpool** — `createMaxUnpoolOp` reverses a max-pooling by scattering values back using the saved indices tensor. It emits a `linalg.generic` where the body computes a linear output index and compares it to the stored index, selecting the input value or zero.

`getOutputDimForPoolOps` in `Utils.cpp` computes pool output dimension accounting for total padding, dilation, kernel size, stride, and ceil mode. `getOutputDimForConvOps` does the same for convolution.

Sources: [lib/Conversion/TorchToLinalg/Pooling.cpp:27-400](), [lib/Conversion/TorchToLinalg/Utils.cpp:137-182]()

---

### Data Movement (`DataMovement.cpp`)

**File:** `lib/Conversion/TorchToLinalg/DataMovement.cpp`

Handles reshaping and reordering ops that do not use an index tensor:

| Torch Op | Linalg/Tensor Implementation |
|---|---|
| `AtenViewOp`, `AtenReshapeOp` | `tensor.collapse_shape` + `tensor.expand_shape` |
| `AtenPermuteOp`, `AtenTransposeIntOp` | `linalg.transpose` |
| `AtenSliceTensorOp` | `tensor.extract_slice` |
| `AtenCatOp` | `tensor.insert_slice` into zero-initialized output |
| `AtenReflectionPad1dOp` | `tensor.extract_slice` + `linalg.generic` (reverse map) + `tensor.insert_slice` |
| `AtenReflectionPad2dOp` | Tiled version: 9 tiles (3x3) extracted, optionally reflected, then inserted |
| `AtenConstantPadNdOp` | `tensor.pad` with constant fill value |
| `AtenFlattenUsingIntsOp` | `tensor.collapse_shape` |

`prepareArgumentsForSlicingOp` (used by `AtenSliceTensorOp`) computes start, end, step, and result shape values, handling negative indexing and clamping to valid bounds.

**Reflection padding** in 2D (`ConvertAtenReflectionPad2dOp`) divides the output into a 3×3 grid of tiles. Corner tiles are reflected through both axes; edge tiles through one axis; the center tile copies the original input. Each tile uses a `linalg.generic` with a reflected affine map.

Sources: [lib/Conversion/TorchToLinalg/DataMovement.cpp:40-600]()

---

### Indirect Data Movement (`IndirectDataMovement.cpp`)

**File:** `lib/Conversion/TorchToLinalg/IndirectDataMovement.cpp`

These ops use an index tensor to select elements:

| Torch Op | Implementation |
|---|---|
| `AtenGatherOp` | `linalg.generic` with `tensor.extract` at dynamic indices |
| `AtenEmbeddingOp` | `linalg.generic` with index lookup into weight table |
| `AtenIndexSelectOp` | `linalg.generic` with per-row index lookup |
| `AtenSelectIntOp` | `tensor.extract_slice` with a unit-size slice |
| `AtenIndexTensorHackedTwinOp` | Multi-index gather via `linalg.generic` |

`createLinalgPayloadCalculationForGatherOps` generates the body for gather-like ops: it inserts bounds assertions (`cf.assert`) then performs a `tensor.extract` using the selected index.

Sources: [lib/Conversion/TorchToLinalg/IndirectDataMovement.cpp:28-62]()

---

### Tensor Constructors (`TensorConstructors.cpp`)

**File:** `lib/Conversion/TorchToLinalg/TensorConstructors.cpp`

| Torch Op | Implementation |
|---|---|
| `AtenEmptyMemoryFormatOp` | `tensor.empty` |
| `AtenZerosOp`, `AtenZerosLikeOp` | `tensor.empty` + `linalg.fill` with `0` |
| `AtenOnesOp`, `AtenOnesLikeOp` | `tensor.empty` + `linalg.fill` with `1` |
| `AtenFullOp`, `AtenFullLikeOp` | `tensor.empty` + `linalg.fill` with scalar |
| `AtenArangeStartStepOp` | `linalg.generic` emitting `start + index * step` |
| `AtenReplicationPad1dOp` | `extractSlice` + `createTile` + `tensor.concat` |
| `AtenReplicationPad2dOp` | Same approach, extended to 2D |
| `AtenLinspaceOp` | `linalg.generic` with float indexing |

`replicationPad` (a local helper) iterates dims from innermost outward. For each dimension, it extracts the start/end edge slice, replicates it `padSize` times via `tensor.concat`, and reassembles with the original tensor.

Sources: [lib/Conversion/TorchToLinalg/TensorConstructors.cpp:30-300]()

---

### Random Operations (`Random.cpp`)

**File:** `lib/Conversion/TorchToLinalg/Random.cpp`

| Torch Op | Implementation |
|---|---|
| `AtenDropoutOp` (train=false) | Identity (returns input unchanged) |
| `AtenDropoutOp` (train=true) | Unimplemented |
| `AtenUniformOp` | Philox PRNG via `TorchConversion::GetNextSeedOp`, `scf.for` |
| `AtenBernoulliOp` | Based on uniform sample |
| `AtenRandintLowOp` | Based on uniform sample, cast to int |

The uniform random pattern uses `TorchConversion::GetNextSeedOp` to obtain a per-invocation seed, then applies the Philox counter-based PRNG in a `scf.for` loop over output elements, scaling the output to `[from, to)`. This is why `TorchConversion::GetNextSeedOp` is added to the legal op set in the pass [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:67]().

Sources: [lib/Conversion/TorchToLinalg/Random.cpp:28-250]()

---

### Tensor-Scalar Interop (`TensorScalarInterop.cpp`)

**File:** `lib/Conversion/TorchToLinalg/TensorScalarInterop.cpp`

| Torch Op | Implementation |
|---|---|
| `AtenSizeIntOp` | `tensor.dim` |
| `AtenItemOp` | `tensor.extract []` (zero-rank tensor) |
| `AtenDimOp` | Constant materialization of tensor rank |
| `AtenIsFloatingPointOp` | Constant `true`/`false` based on element type |

Sources: [lib/Conversion/TorchToLinalg/TensorScalarInterop.cpp:24-150]()

---

## Shared Utilities

**Files:** `lib/Conversion/TorchToLinalg/Utils.cpp`, `include/torch-mlir/Conversion/TorchToLinalg/Utils.h`

All utilities live in the `torch_to_linalg` namespace.

**Diagram: Key utility functions and their callers**

```mermaid
graph LR
    subgraph "Utils.h / Utils.cpp"
        U1["getPaddedTensor"]
        U2["getZeroPaddedTensor"]
        U3["getDynamicZeroPaddedTensor"]
        U4["getOutputDimForConvOps"]
        U5["getOutputDimForPoolOps"]
        U6["getOutputDimForConvTransposeOps"]
        U7["createReductionLinalgGeneric"]
        U8["createElementwiseLinalgGeneric"]
        U9["convertScalarToDtype"]
        U10["convertTensorToElementType"]
        U11["getDefaultAccType"]
        U12["isUnsignedTorchType"]
        U13["verifyLinalgCompatibleTypes"]
        U14["createZeroInitTensor"]
        U15["createInitTensor"]
        U16["flipTensor"]
        U17["permuteTensor"]
    end
    Pooling --> U1
    Pooling --> U5
    Linear --> U4
    Linear --> U6
    Linear --> U11
    Linear --> U14
    Linear --> U10
    Uncategorized --> U9
    Uncategorized --> U8
    Reduction --> U7
    DataMovement --> U1
```

Sources: [include/torch-mlir/Conversion/TorchToLinalg/Utils.h:1-80](), [lib/Conversion/TorchToLinalg/Utils.cpp:24-400]()

**Key utility descriptions:**

| Function | Description |
|---|---|
| `verifyLinalgCompatibleTypes(op, rewriter)` | Checks that all tensor operands have known rank and dtype; returns failure if not |
| `createZeroInitTensor(b, loc, sizes, elemType)` | `tensor.empty` + `linalg.fill` with zero |
| `createInitTensor(b, loc, sizes, elemType, initValue)` | `tensor.empty` + `linalg.fill` with given value |
| `createElementwiseLinalgGeneric(b, loc, inputs, resType, bodyBuild)` | Creates identity-mapped parallel `linalg.generic` |
| `createReductionLinalgGeneric(b, loc, opInfo, initElem, bodyBuild)` | Creates reduction `linalg.generic` with appropriate affine maps |
| `convertScalarToDtype(b, loc, value, dtype, srcOrigDtype, dstOrigDtype)` | Inserts `arith.extf`, `arith.trunci`, `arith.sitofp`, etc. as needed |
| `convertTensorToElementType(b, loc, tensor, newElemType)` | Applies `convertScalarToDtype` across whole tensor via `linalg.generic` |
| `getDefaultAccType(b, elemType)` | Returns `f32` for `f16`/`bf16` inputs; identity for `f32`/`f64`; `i32` for integer types |
| `getPaddedTensor(op, b, input, lowPads, highPads, pad)` | Wraps `tensor.pad` with constant padding amounts |
| `getOutputDimForConvOps(b, loc, in, padding, dilation, kernel, stride, ceilMode)` | Computes `(in + 2*pad - dilation*(k-1) - 1) / stride + 1` |
| `flipTensor(b, loc, tensor, axis)` | Emits `linalg.generic` with reversed index expressions |
| `permuteTensor(op, b, loc, dims, tensor, result)` | Emits `linalg.transpose` |

Sources: [lib/Conversion/TorchToLinalg/Utils.cpp:31-400]()

---

## Type Conversion

The pass uses `TorchConversion::setupBackendTypeConversion` to register the mapping from `!torch.vtensor<[...], dtype>` to a builtin `tensor<...xdtype>`. This is the same type converter used across all TorchConversion passes.

Each pattern calls `getTypeConverter()->convertType(op.getType())` to get the target tensor type and `typeConverter->materializeTargetConversion(...)` when a scalar value needs to be converted inline (e.g., zero points in quantized matmul).

The full legal dialect set after conversion is:

```
linalg, func, cf, math, scf, sparse_tensor, tensor, arith, complex
```

plus `TorchConversion::GetNextSeedOp`.

Sources: [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:63-71]()

---

## Reduction Operations

The `Reduction.cpp` file (not shown in full, but registered via `populateReductionPatternsAndLegality`) handles:

| Torch Op | Strategy |
|---|---|
| `AtenSumOp`, `AtenSumDimIntListOp` | `createReductionLinalgGeneric` with `arith.addf`/`arith.addi` |
| `AtenMaxOp`, `AtenMaxDimOp` | Reduction with `arith.maxf`/`arith.maxsi` |
| `AtenMinOp`, `AtenMinDimOp` | Reduction with `arith.minf`/`arith.minsi` |
| `AtenMeanOp`, `AtenMeanDimOp` | Sum reduction + division by count |
| `AtenAllOp`, `AtenAnyOp` | Boolean reduction via `arith.andi`/`arith.ori` |
| `AtenNormScalarOptDimOp` | P-norm computation |

`createReductionLinalgGeneric` builds affine maps that project out the reduced dimensions, choosing between `keepDim=true` (rank-preserving with size-1 dims) and `keepDim=false` (rank-reducing).

The `allowNonFinites` option also affects reductions: when false, the init value for max reductions uses a large negative constant rather than `-inf`.

Sources: [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp:85-86](), [lib/Conversion/TorchToLinalg/Utils.cpp:210-350]()

---

# Page: Torch to TOSA

# Torch to TOSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeCommon.h](include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeCommon.h)
- [include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeUtils.h](include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeUtils.h)
- [lib/Conversion/TorchToTosa/TorchToTosa.cpp](lib/Conversion/TorchToTosa/TorchToTosa.cpp)
- [lib/Conversion/TorchToTosa/TosaLegalizeCommon.cpp](lib/Conversion/TorchToTosa/TosaLegalizeCommon.cpp)
- [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp](lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/type_conversion.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/type_conversion.py)
- [test/Conversion/TorchToTosa/basic.mlir](test/Conversion/TorchToTosa/basic.mlir)
- [test/Conversion/TorchToTosa/conv2d_transpose.mlir](test/Conversion/TorchToTosa/conv2d_transpose.mlir)
- [test/Conversion/TorchToTosa/conv3d_transpose.mlir](test/Conversion/TorchToTosa/conv3d_transpose.mlir)
- [test/Conversion/TorchToTosa/torch-backend-to-tosa-backend-pipeline.mlir](test/Conversion/TorchToTosa/torch-backend-to-tosa-backend-pipeline.mlir)

</details>



This document covers the conversion pipeline that transforms Torch dialect operations into TOSA (Tensor Operator Set Architecture) operations. TOSA is a standardized intermediate representation designed for hardware accelerators, providing a portable target for machine learning inference workloads.

For information about other backend conversions, see [Torch to Linalg](#4.1), [Torch to StableHLO](#4.3), and [RefBackend](#4.6). For details about the overall conversion architecture, see [Conversion Pipelines](#4).

## Architecture Overview

The Torch to TOSA conversion is implemented as a dialect conversion pass (`ConvertTorchToTosa`) that pattern-matches PyTorch operations and emits equivalent TOSA operations. The conversion supports both floating-point and quantized operations.

### Source File Organization

| File | Role |
|------|------|
| `lib/Conversion/TorchToTosa/TorchToTosa.cpp` | Main conversion pass; all pattern classes and their registration |
| `lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp` | Low-level helpers: constant tensor creation, type casting, quantization rescaling, convolution accumulator types |
| `lib/Conversion/TorchToTosa/TosaLegalizeCommon.cpp` | High-level helpers: reduction ops, gather/scatter lowering, mul-with-cast, clamp attribute helpers |
| `include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeUtils.h` | Public interface for `TosaLegalizeUtils` |
| `include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeCommon.h` | Public interface for `TosaLegalizeCommon` |

**Conversion Pass and Pattern Infrastructure**

```mermaid
graph TB
    subgraph "TorchToTosa.cpp"
        Pass["ConvertTorchToTosa<br/>(GEN_PASS_DEF_CONVERTTORCHTOTOSA)"]
        UnaryOp["ConvertAtenUnaryOp&lt;AtenOpT,TosaOpT&gt;"]
        UnaryFP["ConvertAtenUnaryPromoteToFPOp&lt;AtenOpT,TosaOpT&gt;"]
        BinaryOp["ConvertAtenBinaryOp&lt;AtenOpT,TosaOpT&gt;"]
        AddSub["ConvertAtenAddSubOp&lt;AtenOpT,TosaOpT&gt;"]
        MulOp["ConvertAtenMulOp&lt;AtenOpT&gt;"]
        CmpOp["ConvertAtenCompareOp&lt;AtenOpT,TosaOpT&gt;"]
        ScalarConv["torchScalarToTosaTensor<br/>torchAlphaToTosaTensor"]
        DivHelpers["truncFloatDiv<br/>floorIntDiv"]
    end

    subgraph "TosaLegalizeUtils.cpp"
        Cast["tosaCastTensorToType"]
        Const["getConstTensor&lt;T&gt;<br/>getTosaConstTensorSingleF32<br/>getZerosLikeTensor"]
        Rescale["buildRescale<br/>buildRescaleToInt32"]
        ConvAcc["getConvOpsAccType<br/>getConvBiasForNoneType<br/>emitExplicitZeroPadNHWC<br/>getZeroPointValue"]
    end

    subgraph "TosaLegalizeCommon.cpp"
        MulCast["createMulOpAndCast<br/>createBinaryOpAndCast"]
        GatherSc["convertGatherNdOp<br/>convertScatterNdOp<br/>convertTorchIndexToTfIndices"]
        Reduce["convertReduceSumOp<br/>convertReduceMeanOp<br/>convertReduceAllOp<br/>convertReduceMaxOp"]
        Clamp["getIntegerClampAttrs<br/>getFloatClampAttrs<br/>createRoundHalfToEven"]
    end

    Pass --> UnaryOp & UnaryFP & BinaryOp & AddSub & MulOp & CmpOp
    UnaryOp --> Cast
    BinaryOp --> MulCast
    AddSub --> ScalarConv
    AddSub --> MulCast
    MulOp --> MulCast
    DivHelpers --> Cast
    MulCast --> Const
    GatherSc --> Const
    Reduce --> Const
    ConvAcc --> Rescale
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:46-48](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.h:28-118](), [lib/Conversion/TorchToTosa/TosaLegalizeCommon.h:22-140]()

The main conversion file [lib/Conversion/TorchToTosa/TorchToTosa.cpp]() contains template-based pattern classes that handle different operation categories. Utility functions in [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp]() and [lib/Conversion/TorchToTosa/TosaLegalizeCommon.cpp]() provide shared functionality for type conversion, quantization, and complex operation lowering.

## Conversion Pattern Templates

The conversion system uses C++ templates to define reusable patterns for different operation categories. Each template class implements `OpConversionPattern` and defines `matchAndRewrite` to perform the conversion.

**Template-Based Pattern Classes**

| Template Class | Purpose | Key Operations |
|---------------|---------|----------------|
| `ConvertAtenUnaryOp<AtenOpT, TosaOpT>` | Direct 1:1 unary mapping | `tanh`, `sigmoid`, `exp`, `log`, `neg`, `floor`, `ceil`, `bitwise_not` |
| `ConvertAtenUnaryPromoteToFPOp<AtenOpT, TosaOpT>` | Unary ops requiring FP promotion | `rsqrt`, `sqrt`, `erf` with type casting |
| `ConvertAtenBinaryOp<AtenOpT, TosaOpT>` | Basic binary operations | `maximum`, `minimum`, `bitwise_and`, `bitwise_or`, `bitwise_xor` |
| `ConvertAtenAddSubOp<AtenOpT, TosaOpT>` | Add/sub with alpha parameter | `add.Tensor`, `sub.Tensor` with alpha scaling |
| `ConvertAtenMulOp<AtenOpT>` | Multiplication operations | `mul.Tensor`, `mul.Scalar`, `square` |
| `ConvertAtenCompareOp<AtenOpT, TosaOpT>` | Comparison operations | `gt`, `ge`, `lt`, `le`, `eq`, `ne` with type promotion |

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:261-293](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:298-327](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:332-381](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:512-630](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:750-813](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:634-747]()

**Pattern Registration Example**

```mermaid
graph LR
    subgraph "Template Instantiation"
        T1["ConvertAtenUnaryOp<AtenTanhOp,<br/>tosa::TanhOp>"]
        T2["ConvertAtenUnaryOp<AtenSigmoidOp,<br/>tosa::SigmoidOp>"]
        T3["ConvertAtenBinaryOp<AtenMaximumOp,<br/>tosa::MaximumOp>"]
    end
    
    subgraph "MLIR Pattern Rewriter"
        PR["RewritePatternSet::add"]
    end
    
    subgraph "Generated TOSA Ops"
        O1["tosa.tanh"]
        O2["tosa.sigmoid"]
        O3["tosa.maximum"]
    end
    
    T1 --> PR
    T2 --> PR
    T3 --> PR
    
    PR --> O1
    PR --> O2
    PR --> O3
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:2819-2832]()

The template approach allows a single pattern class definition to handle multiple PyTorch operations that share the same conversion logic, reducing code duplication.

### Unary Operation Conversion

Unary operations require type checking and optional type promotion before emitting the TOSA operation.

**ConvertAtenUnaryOp Implementation**

The basic unary pattern [lib/Conversion/TorchToTosa/TorchToTosa.cpp:298-327]() performs:
1. Extract input tensor and verify it is a `TensorType`
2. Get output type from type converter
3. Cast input to output type using `tosaCastTensorToType`
4. Special case for `AtenBitwiseNotOp` with i1 type → use `tosa.logical_not`
5. Emit the corresponding TOSA unary operation

**ConvertAtenUnaryPromoteToFPOp Implementation**

The floating-point promotion pattern [lib/Conversion/TorchToTosa/TorchToTosa.cpp:261-293]() handles operations that only support floating-point types:
1. Verify result type is floating-point
2. Cast non-floating input to result type
3. Emit TOSA operation on promoted type

**Supported Unary Operations**

| Torch Operation | TOSA Operation | Type Requirements | Test Coverage |
|----------------|----------------|-------------------|---------------|
| `aten.tanh` | `tosa.tanh` | Any | [test/Conversion/TorchToTosa/basic.mlir:3-12]() |
| `aten.sigmoid` | `tosa.sigmoid` | Any | [test/Conversion/TorchToTosa/basic.mlir:16-25]() |
| `aten.relu` | `tosa.clamp` | Any (with bounds) | [test/Conversion/TorchToTosa/basic.mlir:29-39]() |
| `aten.log` | `tosa.log` | Floating-point | [test/Conversion/TorchToTosa/basic.mlir:70-79]() |
| `aten.exp` | `tosa.exp` | Floating-point | [test/Conversion/TorchToTosa/basic.mlir:83-92]() |
| `aten.neg` | `tosa.negate` | Any | [test/Conversion/TorchToTosa/basic.mlir:96-108]() |
| `aten.floor` | `tosa.floor` | Floating-point | [test/Conversion/TorchToTosa/basic.mlir:112-121]() |
| `aten.ceil` | `tosa.ceil` | Floating-point | [test/Conversion/TorchToTosa/basic.mlir:152-162]() |
| `aten.reciprocal` | `tosa.reciprocal` | Floating-point | [test/Conversion/TorchToTosa/basic.mlir:166-176]() |
| `aten.rsqrt` | `tosa.rsqrt` | Floating-point | [test/Conversion/TorchToTosa/basic.mlir:261-271]() |
| `aten.bitwise_not` | `tosa.bitwise_not` / `tosa.logical_not` | Integer / i1 | [test/Conversion/TorchToTosa/basic.mlir:125-148]() |

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:298-327](), [test/Conversion/TorchToTosa/basic.mlir:1-200]()

### Binary Operation Conversion

Binary operations require handling rank broadcasting, type promotion, and optional alpha scaling parameters.

**Binary Operation Conversion Flow**

```mermaid
graph TD
    Input["matchAndRewrite<br/>(op, adaptor, rewriter)"]
    Input --> Extract["Extract LHS and RHS<br/>adaptor.getSelf(), adaptor.getOther()"]
    Extract --> CheckTensor["Verify both are TensorType"]
    CheckTensor --> EqualizeRank["EqualizeRanks<br/>(rewriter, loc, lhs, rhs)"]
    EqualizeRank --> GetOutType["Get output type from<br/>TypeConverter"]
    GetOutType --> SpecialCase{"Special handling?"}
    
    SpecialCase -->|"Alpha parameter"| Alpha["ConvertAtenAddSubOp:<br/>1. torchAlphaToTosaTensor<br/>2. tosa.mul(rhs, alpha)<br/>3. tosa.add/sub(lhs, result)"]
    SpecialCase -->|"Comparison"| Compare["ConvertAtenCompareOp:<br/>1. Type promotion<br/>2. tosa.equal/greater/etc<br/>3. Handle NE with logical_not"]
    SpecialCase -->|"Standard"| Standard["createBinaryOpAndCast:<br/>1. Cast to output type<br/>2. Emit TOSA binary op"]
    
    Alpha --> Result["Replace op with result"]
    Compare --> Result
    Standard --> Result
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:332-381](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:512-630](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:634-747]()

**Alpha Parameter Handling**

PyTorch `add.Tensor` and `sub.Tensor` operations include an alpha parameter that scales the second operand. The conversion [lib/Conversion/TorchToTosa/TorchToTosa.cpp:512-630]() implements this as:

1. Convert alpha scalar to TOSA tensor via `torchAlphaToTosaTensor` [lib/Conversion/TorchToTosa/TorchToTosa.cpp:483-507]()
2. Multiply RHS by alpha using `tosa.mul` with shift=0
3. Perform add/subtract with the scaled value
4. For i64 output, perform operation in i32 then cast to i64

**Comparison Operation Special Cases**

The `ConvertAtenCompareOp` template [lib/Conversion/TorchToTosa/TorchToTosa.cpp:634-747]() handles:
- **LT/LE swapping**: TOSA has no "less than" ops, so operands are swapped and `tosa.greater/greater_equal` is used
- **NE inversion**: TOSA has no "not equal" op, so `tosa.equal` is followed by `tosa.logical_not`
- **Type promotion**: Mixed types are cast to the wider type before comparison
- **Bitwise operations**: Integer operands for bitwise ops are promoted to result type

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:634-747](), [test/Conversion/TorchToTosa/basic.mlir:180-222]()

## Type Conversion and Casting

The `tosaCastTensorToType` function [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:312-382]() is the central utility for type conversions between Torch and TOSA types. It handles edge cases not directly supported by `tosa.cast`.

**Type Casting Edge Cases**

| Source Type | Destination Type | Implementation | Code Reference |
|-------------|-----------------|----------------|----------------|
| Float | Boolean (i1) | Compare with zero, logical_not | [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:330-343]() |
| Boolean (i1) | Float | Cast to i8, then cast to float | [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:345-352]() |
| Float | Integer (not i1) | floor/ceil based on sign, then cast | [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:357-378]() |
| Identical types | Any | Return source unchanged | [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:354-355]() |

**Float to Integer with Truncation**

PyTorch's float-to-int conversion uses round-to-zero (truncation) semantics, while TOSA's `cast` operation performs round-to-nearest. To match PyTorch behavior, the conversion [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:357-378]() implements:

```mermaid
graph TD
    Input["Float tensor"] --> Floor["tosa.floor(input)"]
    Input --> Ceil["tosa.ceil(input)"]
    Input --> CmpZero["Compare input with 0.0"]
    
    CmpZero --> IsNeg["tosa.greater(0, input)"]
    IsNeg --> Select["tosa.select(isNeg, ceil, floor)"]
    Floor --> Select
    Ceil --> Select
    
    Select --> Cast["tosa.cast to integer type"]
    Cast --> Result["Integer tensor with<br/>round-to-zero semantics"]
```

Sources: [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:312-382]()

**Valid TOSA Cast Pairs**

The function includes validation logic (currently disabled) that checks valid cast pairs according to the TOSA specification [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:245-308](). Supported conversions include i8/i16/i32 ↔ i8/i16/i32/i1/f16/bf16/f32, with FP8 support for specific conversions.

### Scalar to Tensor Conversion

The `torchScalarToTosaTensor` function [lib/Conversion/TorchToTosa/TorchToTosa.cpp:398-481]() converts PyTorch scalar constants into TOSA constant tensors. It handles both `torch.constant.float` and `torch.constant.int` values.

**Conversion Process**

1. **Extract scalar value**: Use pattern matchers `m_TorchConstantFloat` or `m_TorchConstantInt`
2. **Determine target dtype**: Float, or integer with width 1/8/32/64
3. **Create constant tensor**: Use `tosa::getConstTensor<T>` with appropriate C++ type
4. **Validate range**: Check that the value fits in the target type

**Supported Type Widths and C++ Types**

| Target Type | Width | C++ Storage Type | Pattern Function |
|------------|-------|------------------|------------------|
| Float | 32 | `float` | `getConstTensor<float>` |
| Integer | 1 | `bool` | `getConstTensor<bool>` |
| Integer | 8 | `int8_t` | `getConstTensor<int8_t>` |
| Integer | 32 | `int32_t` | `getConstTensor<int32_t>` |
| Integer | 64 | `int64_t` | `getConstTensor<int64_t>` |

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:398-481](), [lib/Conversion/TorchToTosa/TosaLegalizeUtils.cpp:148-240]()

The `torchAlphaToTosaTensor` function [lib/Conversion/TorchToTosa/TorchToTosa.cpp:483-507]() is a specialized version that handles the alpha parameter in add/sub operations, with a `checkForUnity` flag to verify alpha=1 when required.

## Division with Rounding Modes

PyTorch division operations support multiple rounding modes that must be emulated using TOSA operations.

**Division Rounding Mode Implementations**

| Rounding Mode | Target Type | Implementation Strategy | Code Reference |
|---------------|-------------|------------------------|----------------|
| None (default) | Float | `tosa.reciprocal(divisor)` + `tosa.mul(dividend, rcp)` | [lib/Conversion/TorchToTosa/TorchToTosa.cpp:871-882]() |
| Trunc | Float | floor(abs(result)) * sign(result) | [lib/Conversion/TorchToTosa/TorchToTosa.cpp:819-867]() |
| Floor | Integer | `tosa.intdiv` with adjustment for negative results | [lib/Conversion/TorchToTosa/TorchToTosa.cpp:886-949]() |

**Truncation Division Implementation**

The `truncFloatDiv` function [lib/Conversion/TorchToTosa/TorchToTosa.cpp:871-882]() implements round-toward-zero for floating-point:

```mermaid
graph TD
    Start["dividend, divisor"] --> Reciprocal["reciprocal = tosa.reciprocal(divisor)"]
    Reciprocal --> Multiply["div_result = tosa.mul(dividend, reciprocal)"]
    Multiply --> Abs["abs_result = tosa.abs(div_result)"]
    Abs --> Floor["floored = tosa.floor(abs_result)"]
    Floor --> Sign["sign = tosa.greater_equal(div_result, 0)<br/>? 1.0 : -1.0"]
    Sign --> FinalMul["result = tosa.mul(floored, sign)"]
    FinalMul --> Result["Truncated division result"]
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:819-882]()

**Floor Division for Integers**

The `floorIntDiv` function [lib/Conversion/TorchToTosa/TorchToTosa.cpp:886-949]() implements floor division using the formula:
```
floor_val = trunc_val - ((trunc_val * divisor != dividend) && (sign(dividend) != sign(divisor)))
```

This adjusts the truncating `tosa.intdiv` result by subtracting 1 when the signs differ and there's a remainder.

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:886-949](), [test/Conversion/TorchToTosa/basic.mlir:243-257]()

## Activation Functions

Activation functions are implemented using TOSA operations, with special handling for ReLU variants and complex activations.

**ReLU Implementation**

The `aten.relu` operation is converted to `tosa.clamp` [lib/Conversion/TorchToTosa/TorchToTosa.cpp:869-912](). The clamp bounds are type-specific:

| Element Type | Min Value | Max Value |
|--------------|-----------|-----------|
| f32 | 0.0 | `std::numeric_limits<float>::max()` |
| f16 | 0.0 | 65504.0 |
| bf16 | 0.0 | `std::numeric_limits<float>::max()` |
| Integer | 0 | Type-specific max |

**LeakyReLU Implementation**

The `aten.leaky_relu` operation [lib/Conversion/TorchToTosa/TorchToTosa.cpp:914-973]()] implements the formula `y = x >= 0 ? x : alpha * x`:

```mermaid
graph LR
    Input["input tensor"] --> Compare["tosa.greater_equal(input, 0)"]
    Input --> Scaled["tosa.mul(input, alpha)"]
    Compare --> Select["tosa.select(cond, input, scaled)"]
    Scaled --> Select
    Select --> Output["LeakyReLU result"]
```

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:869-973](), [test/Conversion/TorchToTosa/basic.mlir:44-65]()

## Reduction Operations

Reduction operations collapse dimensions of a tensor using various reduction functions. The conversion supports multiple reduction types with optional keep_dims behavior. The actual implementation lives in `TosaLegalizeCommon.cpp`; pattern classes in `TorchToTosa.cpp` delegate to those helpers.

**Supported Reduction Operations**

| Torch Operation | TOSA Operation | Implementation Function | Test Coverage |
|----------------|----------------|------------------------|---------------|
| `aten.sum.dim_IntList` | `tosa.reduce_sum` | `convertReduceSumOp` | [test/Conversion/TorchToTosa/basic.mlir:304-324]() |
| `aten.mean.dim` | `tosa.reduce_sum` + `tosa.mul` | `convertReduceMeanOp` | [test/Conversion/TorchToTosa/basic.mlir:275-300]() |
| `aten.all` | `tosa.reduce_all` | `convertReduceAllOp` | [test/Conversion/TorchToTosa/basic.mlir:429-443]() |
| `aten.any` | `tosa.reduce_any` | `convertReduceAnyOp` | Similar pattern |
| `aten.max.dim` / `aten.min.dim` | `tosa.reduce_max` / `tosa.reduce_min` | `convertReduceMaxOp` / `convertReduceMinOp` | Pattern-based |
| `aten.prod` | `tosa.reduce_prod` | `convertReduceProdOp` | Pattern-based |
| `aten.linalg_vector_norm` | `tosa.abs` + `tosa.pow` + `tosa.reduce_sum` + `tosa.pow` | `convertLinalgVectorNormOp` | [test/Conversion/TorchToTosa/basic.mlir:375-404]() |

Sources: [include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeCommon.h:67-113]()

**Reduction with Multiple Axes**

When reducing over multiple dimensions, the conversion iterates and applies `tosa.reduce_*` sequentially for each axis. For empty axis lists (reduce over all dimensions), all axes are reduced in order. The test at [test/Conversion/TorchToTosa/basic.mlir:341-347]() shows that summing a `[2,3,4]` tensor over all dims produces three sequential `tosa.reduce_sum` calls followed by a `tosa.reshape` to a scalar.

**Mean Reduction Implementation**

The mean reduction [test/Conversion/TorchToTosa/basic.mlir:275-300]() is implemented as:
1. Apply `tosa.reduce_sum` over specified dimensions
2. Calculate reduction factor (product of reduced dimension sizes)
3. Multiply by reciprocal of the factor: `tosa.mul(sum, 1/factor)`

**Linalg Vector Norm**

The vector norm operation [test/Conversion/TorchToTosa/basic.mlir:375-404]() implements `||x||_p = (Σ|x|^p)^(1/p)`:

```mermaid
graph LR
    A["input tensor"] --> B["tosa.abs"]
    B --> C["tosa.pow(abs, p)"]
    C --> D["tosa.reduce_sum (axis)"]
    D --> E["tosa.pow(sum, 1/p)"]
    E --> F["norm result"]
```

Sources: [test/Conversion/TorchToTosa/basic.mlir:275-404](), [include/torch-mlir/Conversion/TorchToTosa/TosaLegalizeCommon.h:108-112]()

## Testing and Validation

The conversion system includes comprehensive tests that validate the generated TOSA operations:

### Basic Operation Tests

The test suite covers fundamental operations with various data types and shapes:

```mermaid
graph LR
    subgraph "Test Categories"
        A["Unary Operations"]
        B["Binary Operations"] 
        C["Activation Functions"]
        D["Reduction Operations"]
        E["Type Conversions"]
    end
    
    subgraph "Validation Points"
        F["Correct TOSA Op Generation"]
        G["Type Promotion Handling"]
        H["Broadcasting Semantics"]
        I["Constant Propagation"]
    end
    
    A --> F
    B --> G
    C --> F
    D --> H
    E --> I
```

Sources: [test/Conversion/TorchToTosa/basic.mlir:1-50]()

### End-to-End Pipeline Tests

Pipeline tests verify the complete transformation from high-level PyTorch operations through the entire backend conversion:

Sources: [test/Conversion/TorchToTosa/torch-backend-to-tosa-backend-pipeline.mlir:1-30]()

The testing infrastructure ensures that the generated TOSA operations maintain numerical accuracy and semantic equivalence with the original PyTorch operations across different data types and tensor shapes.

---

# Page: Torch to StableHLO

# Torch to StableHLO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir/Conversion/TorchToStablehlo/StablehloLegalizeUtils.h](include/torch-mlir/Conversion/TorchToStablehlo/StablehloLegalizeUtils.h)
- [lib/Conversion/TorchToLinalg/Reduction.cpp](lib/Conversion/TorchToLinalg/Reduction.cpp)
- [lib/Conversion/TorchToStablehlo/Basic.cpp](lib/Conversion/TorchToStablehlo/Basic.cpp)
- [lib/Conversion/TorchToStablehlo/GatherScatter.cpp](lib/Conversion/TorchToStablehlo/GatherScatter.cpp)
- [lib/Conversion/TorchToStablehlo/Linear.cpp](lib/Conversion/TorchToStablehlo/Linear.cpp)
- [lib/Conversion/TorchToStablehlo/Pooling.cpp](lib/Conversion/TorchToStablehlo/Pooling.cpp)
- [lib/Conversion/TorchToStablehlo/Reduction.cpp](lib/Conversion/TorchToStablehlo/Reduction.cpp)
- [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp](lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp)
- [lib/Conversion/TorchToStablehlo/ViewLike.cpp](lib/Conversion/TorchToStablehlo/ViewLike.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/reduction.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/reduction.py)
- [test/Conversion/TorchToStablehlo/pooling.mlir](test/Conversion/TorchToStablehlo/pooling.mlir)

</details>



This document describes the conversion system that lowers Torch dialect operations to the StableHLO dialect, which targets XLA and JAX execution backends. This conversion is one of three primary backend paths in torch-mlir, alongside Torch-to-Linalg and Torch-to-TOSA conversions.

For information about the overall conversion pipeline architecture, see [Architecture](#2). For details about other backend conversions, see [Torch to Linalg](#4.1) and [Torch to TOSA](#4.2).

## Purpose and Architecture

The Torch to StableHLO conversion transforms high-level PyTorch operations into StableHLO operations suitable for compilation through XLA-based backends. This conversion path is particularly important for:

- JAX and XLA-based execution environments
- Hardware backends that leverage the StableHLO intermediate representation
- Cross-framework interoperability through the OpenXLA ecosystem

```mermaid
graph TB
    subgraph "Input IR"
        TorchOps["Torch Dialect Operations<br/>~1500 ops after decomposition"]
    end
    
    subgraph "TorchToStablehlo Conversion"
        direction TB
        BasicConv["Basic.cpp<br/>Unary/Binary/Compare Ops"]
        ReductionConv["Reduction.cpp<br/>Sum/Max/Min/Mean Ops"]
        GatherConv["GatherScatter.cpp<br/>Embedding/IndexSelect/Gather"]
        PoolingConv["Pooling.cpp<br/>MaxPool/AvgPool Ops"]
        LinearConv["Linear.cpp<br/>Matmul/Conv Ops"]
        ViewConv["ViewLike.cpp<br/>Reshape/Slice/Squeeze"]
        Utils["StablehloLegalizeUtils.cpp<br/>Helper functions"]
    end
    
    subgraph "Output IR"
        StablehloOps["StableHLO Dialect Operations"]
        ChloOps["CHLO Dialect Operations<br/>Client HLO for broadcasts"]
    end
    
    TorchOps --> BasicConv
    TorchOps --> ReductionConv
    TorchOps --> GatherConv
    TorchOps --> PoolingConv
    TorchOps --> LinearConv
    TorchOps --> ViewConv
    
    Utils -.->|"Used by"| BasicConv
    Utils -.->|"Used by"| ReductionConv
    Utils -.->|"Used by"| GatherConv
    Utils -.->|"Used by"| PoolingConv
    Utils -.->|"Used by"| LinearConv
    Utils -.->|"Used by"| ViewConv
    
    BasicConv --> StablehloOps
    BasicConv --> ChloOps
    ReductionConv --> StablehloOps
    GatherConv --> StablehloOps
    PoolingConv --> StablehloOps
    LinearConv --> StablehloOps
    ViewConv --> StablehloOps
```

**Conversion Organization by File**

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:1-30](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:1-30](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:1-30](), [lib/Conversion/TorchToStablehlo/Pooling.cpp:1-30](), [lib/Conversion/TorchToStablehlo/Linear.cpp:1-30](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:1-30]()

## Operation Categories

The conversion system is organized into six primary operation categories, each handled by a dedicated source file.

### Basic Operations

The `Basic.cpp` file handles fundamental element-wise and tensor manipulation operations:

| Operation Type | Example PyTorch Ops | StableHLO Target |
|---------------|---------------------|------------------|
| Unary FP-only | `aten.sin`, `aten.cos`, `aten.tanh` | `stablehlo.sine`, `stablehlo.cosine`, `stablehlo.tanh` |
| Unary Promote-to-FP | `aten.log`, `aten.exp`, `aten.sqrt` | Promote to FP then convert |
| Unary Generic | `aten.abs`, `aten.neg`, `aten.ceil` | `stablehlo.abs`, `stablehlo.negate`, `stablehlo.ceil` |
| Binary Broadcast | `aten.add`, `aten.mul`, `aten.sub` | `chlo.broadcast_add`, `chlo.broadcast_multiply` |
| Comparison | `aten.lt`, `aten.gt`, `aten.eq` | `chlo.broadcast_compare` |
| Logical | `aten.logical_and`, `aten.logical_or` | `chlo.broadcast_and`, `chlo.broadcast_or` |
| Constants | `aten.zeros`, `aten.ones` | `stablehlo.constant` |

```mermaid
graph LR
    subgraph "Unary Operations"
        AtenSin["aten.sin<br/>FloatTensor"] --> |"ConvertAtenUnaryFPOnlyOp"| StablehloSine["stablehlo.sine"]
        AtenLog["aten.log<br/>IntOrFloatTensor"] --> |"ConvertAtenUnaryPromoteToFPOp"| PromoteAndLog["promoteType + stablehlo.log"]
        AtenAbs["aten.abs<br/>AnyTensor"] --> |"ConvertAtenUnaryOp"| StablehloAbs["stablehlo.abs"]
    end
    
    subgraph "Binary Operations"
        AtenAdd["aten.add.Tensor<br/>lhs, rhs, alpha"] --> |"ConvertAtenAddSubOp"| BcastAdd["chlo.broadcast_add<br/>with alpha handling"]
        AtenMul["aten.mul.Tensor<br/>lhs, rhs"] --> |"ConvertAtenMulDivOp"| BcastMul["chlo.broadcast_multiply"]
    end
    
    subgraph "Comparison Operations"
        AtenLt["aten.lt.Tensor<br/>self, other"] --> |"ConvertAtenCompareOp"| BcastCompare["chlo.broadcast_compare<br/>LT, FLOAT/SIGNED"]
    end
```

**Key Pattern Classes**

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:134-188](), [lib/Conversion/TorchToStablehlo/Basic.cpp:318-346](), [lib/Conversion/TorchToStablehlo/Basic.cpp:501-614]()

### Reduction Operations

The `Reduction.cpp` file converts operations that reduce tensors along specified dimensions:

**Reduction Operation Flow**

```mermaid
graph TB
    Input["Input Tensor<br/>RankedTensorType"]
    
    subgraph "Reduction Configuration"
        InitValue["createInitialValueForReduceOp<br/>0 for sum, -inf for max, +inf for min"]
        Dims["Reduction Dimensions<br/>Constant or list of dims"]
        KeepDim["Keep Dimension Flag<br/>Reshape if keepdim=true"]
    end
    
    subgraph "Reduction Body"
        RegionBlock["stablehlo.reduce body block"]
        RegionOp["Add/Max/Min/Mul/And/Or<br/>Depends on operation type"]
    end
    
    subgraph "Output Processing"
        ReduceResult["Reduced Tensor<br/>Collapsed dimensions"]
        ReshapeKeepDim["reshapeReduceResultWhenKeepDim<br/>Insert 1-sized dims if keepdim"]
    end
    
    Input --> InitValue
    Input --> Dims
    Dims --> RegionBlock
    InitValue --> RegionBlock
    RegionBlock --> RegionOp
    RegionOp --> ReduceResult
    ReduceResult --> KeepDim
    KeepDim -->|"true"| ReshapeKeepDim
    KeepDim -->|"false"| ReduceResult
```

**Supported Reduction Operations**

| PyTorch Op | Initial Value | Region Operation | Notes |
|-----------|---------------|------------------|-------|
| `aten.sum`, `aten.sum.dim_IntList` | 0 | `stablehlo.add` | Supports keepdim |
| `aten.max`, `aten.amax` | -inf | `stablehlo.maximum` | Float: -inf, Int: min value |
| `aten.min`, `aten.amin` | +inf | `stablehlo.minimum` | Float: +inf, Int: max value |
| `aten.prod` | 1 | `stablehlo.multiply` | Product reduction |
| `aten.all` | 1 (bool) | `stablehlo.and` | Logical AND reduction |
| `aten.any` | 0 (bool) | `stablehlo.or` | Logical OR reduction |
| `aten.max.dim`, `aten.min.dim` | -inf/+inf | Max/Min with indices | Returns values and indices |

**Reduction with Indices**

For operations like `aten.max.dim` and `aten.min.dim` that return both values and indices, the conversion creates a more complex reduction that tracks indices:

Sources: [lib/Conversion/TorchToStablehlo/Reduction.cpp:44-112](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:114-168](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:171-289]()

### Gather and Scatter Operations

The `GatherScatter.cpp` file handles index-based data access and manipulation:

**Gather Operations Architecture**

```mermaid
graph TB
    subgraph "Embedding Operations"
        AtenEmbedding["aten.embedding<br/>weight, indices"] --> GatherSingleAxis["gatherTensorAlongSingleAxis<br/>axis=0"]
        AtenEmbeddingBag["aten.embedding_bag.padding_idx<br/>weight, indices, offsets"] --> GatherAndReduce["Gather + stablehlo.reduce<br/>MODE_SUM"]
    end
    
    subgraph "Index Select"
        AtenIndexSelect["aten.index_select<br/>input, dim, index"] --> GatherDim["gatherTensorAlongSingleAxis<br/>specified dim"]
    end
    
    subgraph "General Gather"
        AtenGather["aten.gather<br/>input, dim, index"] --> BuildIndices["Build concat indices<br/>stablehlo.concatenate"]
        BuildIndices --> StablehloGather["stablehlo.gather<br/>with dimension numbers"]
    end
    
    subgraph "Slice Operations"
        AtenSliceScatter["aten.slice_scatter<br/>self, src, dim, start, end"] --> DynamicUpdate["stablehlo.dynamic_update_slice"]
        AtenSelectScatter["aten.select_scatter<br/>self, src, dim, index"] --> SelectUpdate["Insert at index<br/>stablehlo.dynamic_update_slice"]
    end
```

**Gather Dimension Numbers**

The `stablehlo.gather` and `stablehlo.dynamic_gather` operations require careful configuration of dimension attributes:

- `offsetDims`: Dimensions in output that come from slicing the input
- `collapsedSliceDims`: Dimensions that are collapsed (removed) from slices
- `startIndexMap`: Maps indices dimensions to input dimensions
- `indexVecDim`: Dimension in indices that contains the start indices

Sources: [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:60-129](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:220-292](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:307-342](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:499-522](), [lib/Conversion/TorchToStablehlo/GatherScatter.cpp:526-610]()

### Pooling Operations

The `Pooling.cpp` file converts pooling operations using `stablehlo.reduce_window`:

**Max Pooling with Indices**

```mermaid
graph TB
    subgraph "Input Preparation"
        Input["Input Tensor<br/>NCHW or NCW format"]
        IndexTensor["Create Index Tensor<br/>stablehlo.dynamic_iota"]
    end
    
    subgraph "Window Configuration"
        KernelSize["Kernel Size<br/>window_dimensions"]
        Stride["Stride<br/>window_strides"]
        Padding["Padding<br/>pad attribute"]
        Dilation["Dilation<br/>window_dilations"]
    end
    
    subgraph "Reduce Window"
        InitVal["Initial Value: -inf"]
        InitIdx["Initial Index: 0"]
        ReduceWindow["stablehlo.reduce_window<br/>Dual reduction"]
        CompareBlock["Compare values: GE<br/>Compare indices: EQ<br/>Select min index on equal"]
    end
    
    subgraph "Output"
        Values["Pooled Values"]
        Indices["Flattened Indices"]
    end
    
    Input --> ReduceWindow
    IndexTensor --> ReduceWindow
    KernelSize --> ReduceWindow
    Stride --> ReduceWindow
    Padding --> ReduceWindow
    Dilation --> ReduceWindow
    InitVal --> ReduceWindow
    InitIdx --> ReduceWindow
    ReduceWindow --> CompareBlock
    CompareBlock --> Values
    CompareBlock --> Indices
```

**Pooling Operation Conversion**

| PyTorch Op | Output | StableHLO Pattern |
|-----------|--------|-------------------|
| `aten.max_pool1d_with_indices` | Values + Indices | `reduce_window` with comparison body |
| `aten.max_pool2d_with_indices` | Values + Indices | `reduce_window` with 2D iota indexing |
| `aten.max_pool1d`, `aten.max_pool2d`, `aten.max_pool3d` | Values only | `reduce_window` with max body |
| `aten.avg_pool1d`, `aten.avg_pool2d`, `aten.avg_pool3d` | Values only | `reduce_window` with sum + count_include_pad |
| `aten.adaptive_avg_pool2d` | Values only | Dynamic window sizing + reduce |

**Ceil Mode Handling**

When `ceil_mode=True`, the conversion adjusts padding to match PyTorch's output shape calculation:

Sources: [lib/Conversion/TorchToStablehlo/Pooling.cpp:30-73](), [lib/Conversion/TorchToStablehlo/Pooling.cpp:76-250](), [lib/Conversion/TorchToStablehlo/Pooling.cpp:253-431](), [lib/Conversion/TorchToStablehlo/Pooling.cpp:434-504]()

### Linear Algebra Operations

The `Linear.cpp` file handles matrix operations including matmul, convolution, and linear layers:

**Matmul Operation Hierarchy**

```mermaid
graph TB
    subgraph "Base Matmul Class"
        ConvertAtenMatmulBaseOp["ConvertAtenMatmulBaseOp&lt;AtenOpT&gt;<br/>Template base class"]
        ReadInputs["readMatMulInputs<br/>Virtual method per op type"]
        PerformMatmul["performMatmul<br/>Core matmul logic"]
    end
    
    subgraph "Specific Matmul Ops"
        MatMulOp["ConvertAtenMatMulOp<br/>aten.matmul"] --> |"extends"| ConvertAtenMatmulBaseOp
        MmOp["ConvertAtenMmOp<br/>aten.mm (2D only)"] --> |"extends"| ConvertAtenMatmulBaseOp
        BmmOp["ConvertAtenMmOp<br/>aten.bmm (3D only)"] --> |"extends"| ConvertAtenMatmulBaseOp
        LinearOp["ConvertAtenLinearOp<br/>aten.linear + bias"] --> |"extends"| ConvertAtenMatmulBaseOp
    end
    
    subgraph "Matmul Execution"
        CheckRank["Check rank<br/>1D/2D vs N-D"]
        SimpleDot["stablehlo.dot<br/>rank <= 2"]
        BatchedDot["getBmmBroadcast<br/>Broadcast batch dims"]
        DotGeneral["stablehlo.dot_general<br/>with batch/contracting dims"]
    end
    
    ConvertAtenMatmulBaseOp --> ReadInputs
    ReadInputs --> PerformMatmul
    PerformMatmul --> CheckRank
    CheckRank --> |"rank <= 2"| SimpleDot
    CheckRank --> |"rank > 2"| BatchedDot
    BatchedDot --> DotGeneral
```

**Broadcasting in Batch Matrix Multiplication**

The `getBmmBroadcast` function handles broadcasting of batch dimensions:

1. Align ranks by prepending dimensions to the smaller tensor
2. Broadcast dimensions where one operand has size 1
3. Validate that non-1 dimensions match

**Convolution Operations**

Convolution is converted through a complex pipeline:

```mermaid
graph TB
    AtenConv["aten.convolution<br/>input, weight, bias, stride, padding, dilation, groups"]
    
    subgraph "Weight Transformation"
        WeightPermute["Permute weight<br/>[OC,IC,H,W] -> [H,W,IC,OC]"]
        GroupedWeight["Reshape for groups<br/>[H,W,IC,OC] -> [H,W,G,IC/G,OC]"]
        FinalWeight["Final permutation<br/>[H,W,G,OC,IC/G]"]
    end
    
    subgraph "Input Transformation"
        InputPermute["Permute input<br/>NCHW -> NHWC"]
        GroupedInput["Reshape for groups<br/>[N,H,W,IC] -> [N,H,W,G,IC/G]"]
    end
    
    subgraph "Convolution"
        StablehloConv["stablehlo.convolution<br/>feature_group_count=groups"]
        OutputPermute["Permute output<br/>NHWC -> NCHW"]
        AddBias["chlo.broadcast_add<br/>Add bias if present"]
    end
    
    AtenConv --> WeightPermute
    AtenConv --> InputPermute
    WeightPermute --> GroupedWeight
    GroupedWeight --> FinalWeight
    InputPermute --> GroupedInput
    FinalWeight --> StablehloConv
    GroupedInput --> StablehloConv
    StablehloConv --> OutputPermute
    OutputPermute --> AddBias
```

Sources: [lib/Conversion/TorchToStablehlo/Linear.cpp:245-356](), [lib/Conversion/TorchToStablehlo/Linear.cpp:359-415](), [lib/Conversion/TorchToStablehlo/Linear.cpp:418-514](), [lib/Conversion/TorchToStablehlo/Linear.cpp:516-640]()

### View-Like Operations

The `ViewLike.cpp` file handles tensor reshaping, slicing, and dimension manipulation:

**View Operation Patterns**

```mermaid
graph TB
    subgraph "Reshape Operations"
        AtenView["aten.view<br/>self, size"] --> CollectDims["Collect dimension sizes<br/>Handle -1 inference"]
        AtenReshape["aten.reshape<br/>self, shape"] --> CollectDims
        CollectDims --> InferDim["Infer -1 dimension<br/>numel / product(other_dims)"]
        InferDim --> DynamicReshape["stablehlo.dynamic_reshape"]
    end
    
    subgraph "Slice Operations"
        AtenSlice["aten.slice.Tensor<br/>self, dim, start, end, step"] --> NormalizeDim["Normalize dim to [0, rank)"]
        NormalizeDim --> NormalizeIndices["Normalize start/end<br/>Handle None, negative values"]
        NormalizeIndices --> RealDynamicSlice["stablehlo.real_dynamic_slice"]
    end
    
    subgraph "Squeeze Operations"
        AtenSqueeze["aten.squeeze<br/>Remove all size-1 dims"] --> CollectNonOne["Collect non-1 dimensions"]
        AtenSqueezeDim["aten.squeeze.dim<br/>Remove specific dim"] --> CheckDimSize["Check dim size == 1"]
        CollectNonOne --> ReshapeOut["stablehlo.dynamic_reshape"]
        CheckDimSize --> ReshapeOut
    end
    
    subgraph "Unsqueeze Operations"
        AtenUnsqueeze["aten.unsqueeze<br/>Add size-1 dim"] --> UnsqueezeTensor["hlo::unsqueezeTensor<br/>Insert 1 at position"]
        UnsqueezeTensor --> ReshapeOut
    end
    
    subgraph "Dimension Manipulation"
        PrimsCollapse["prims.collapse<br/>start, end"] --> CollapseTensor["hlo::collapseTensor<br/>Multiply dimensions"]
        PrimsSplitDim["prims.split_dim<br/>dim, outer_length"] --> SplitTensor["hlo::splitTensor<br/>Split into two dims"]
        CollapseTensor --> ReshapeOut
        SplitTensor --> ReshapeOut
    end
```

**Special Case: View Dtype**

The `aten.view_dtype` operation performs a bitcast operation to reinterpret element types:

- If target element width > source element width: remove last dimension
- If target element width < source element width: add last dimension
- Uses `stablehlo.bitcast_convert` for the type conversion

Sources: [lib/Conversion/TorchToStablehlo/ViewLike.cpp:159-296](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:321-360](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:363-453](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:456-481](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:484-544]()

## Utility Functions and Helper Systems

The `StablehloLegalizeUtils.cpp` file provides common utilities used across all conversion patterns:

### Type Promotion and Broadcasting

**Core Utility Functions**

| Function | Purpose | Key Behavior |
|----------|---------|--------------|
| `promoteType` | Convert element type | `stablehlo.convert` if types differ |
| `promoteAndBroadcast` | Type + shape alignment | Promotes type, then broadcasts shape |
| `getBroadcastResultShape` | Compute broadcast shape | Returns shape tensor + static shape vector |
| `broadcastRanks` | Align tensor ranks | Unsqueezes lower-rank tensor |

**Broadcasting Algorithm**

```mermaid
graph TB
    Input1["Input Tensor 1<br/>Shape: [A, B, C]"]
    Input2["Input Tensor 2<br/>Shape: [D, E]"]
    
    AlignRanks["Align Ranks<br/>Prepend dims to smaller"]
    Aligned1["Shape: [A, B, C]"]
    Aligned2["Shape: [1, D, E]"]
    
    CompareDims["Compare Dimensions<br/>Trailing to leading"]
    BroadcastDims["Collect broadcast_dims<br/>positions where dims align"]
    
    CheckCompat{"Dimensions<br/>compatible?"}
    EmitBroadcast["stablehlo.dynamic_broadcast_in_dim<br/>or stablehlo.broadcast_in_dim"]
    Fail["Emit error:<br/>incompatible shapes"]
    
    Input1 --> AlignRanks
    Input2 --> AlignRanks
    AlignRanks --> Aligned1
    AlignRanks --> Aligned2
    Aligned1 --> CompareDims
    Aligned2 --> CompareDims
    CompareDims --> BroadcastDims
    BroadcastDims --> CheckCompat
    CheckCompat -->|"Yes: equal or 1"| EmitBroadcast
    CheckCompat -->|"No"| Fail
```

### Tensor Shape Manipulation

**Dimension Utilities**

```mermaid
graph LR
    subgraph "Shape Queries"
        GetDimSizes["getDimSizesOfTensor<br/>Returns Value array of dim sizes"]
        GetDimIndex["getDimIndexOfTensor<br/>Returns tensor.dim ops"]
        ToPositiveDims["toPositiveDims<br/>Normalize negative dims"]
    end
    
    subgraph "Shape Transformations"
        Unsqueeze["unsqueezeTensor<br/>Insert 1-sized dims"]
        Collapse["collapseTensor<br/>Multiply consecutive dims"]
        Split["splitTensor<br/>Split one dim into two"]
    end
    
    subgraph "Constant Creation"
        GetConstTensor["getConstTensor<br/>Create constant from array"]
        GetSplatConst["getSplatConstTensor<br/>Create splat constant"]
        ScalarToTensor["scalarToStablehloTensor<br/>Wrap scalar in tensor"]
    end
```

**Key Implementation Details**

- `dimSizeIndexBits`: Configuration option (32 or 64 bits) for dimension size representations
- Dynamic shapes are handled through `tensor.from_elements` to build shape tensors
- `stablehlo.dynamic_reshape` is preferred over `stablehlo.reshape` for flexibility

Sources: [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp:28-159](), [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp:161-237](), [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp:239-270](), [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp:288-407](), [lib/Conversion/TorchToStablehlo/StablehloLegalizeUtils.cpp:409-523]()

## Conversion Pattern Architecture

All conversion patterns follow a common structure based on MLIR's conversion pattern infrastructure:

### Pattern Class Hierarchy

```mermaid
graph TB
    OpConversionPattern["OpConversionPattern&lt;AtenOpT&gt;<br/>MLIR base class"]
    ConvertAtenOp["ConvertAtenOp&lt;AtenOpT&gt;<br/>torch-mlir base template"]
    
    subgraph "Specialized Patterns"
        UnaryOp["ConvertAtenUnaryOp<br/>Template for unary ops"]
        BinaryOp["ConvertAtenBinaryBroadcastOp<br/>Template for binary ops"]
        CompareOp["ConvertAtenCompareOp<br/>Template for comparison"]
        ReductionOp["ConvertAtenReductionOp<br/>Base for reductions"]
        MatmulOp["ConvertAtenMatmulBaseOp<br/>Base for matmul variants"]
    end
    
    subgraph "Concrete Patterns"
        SinOp["aten.sin -> stablehlo.sine"]
        AddOp["aten.add -> chlo.broadcast_add"]
        LtOp["aten.lt -> chlo.broadcast_compare"]
        SumOp["aten.sum -> stablehlo.reduce"]
        MmOp["aten.mm -> stablehlo.dot_general"]
    end
    
    OpConversionPattern --> ConvertAtenOp
    ConvertAtenOp --> UnaryOp
    ConvertAtenOp --> BinaryOp
    ConvertAtenOp --> CompareOp
    ConvertAtenOp --> ReductionOp
    ConvertAtenOp --> MatmulOp
    
    UnaryOp --> SinOp
    BinaryOp --> AddOp
    CompareOp --> LtOp
    ReductionOp --> SumOp
    MatmulOp --> MmOp
```

### Pattern Registration

Patterns are registered through `populate*PatternsAndLegality` functions:

```cpp
// Example from Basic.cpp
void populateBasicOpPatternsAndLegality(
    TypeConverter &typeConverter,
    RewritePatternSet &patterns,
    ConversionTarget &target,
    const TorchToStablehloOptions &options)
```

Each populate function:
1. Marks source ops as illegal in the conversion target
2. Adds conversion patterns to the pattern set
3. Passes configuration options (e.g., `dimSizeIndexBits`)

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:134-220](), [lib/Conversion/TorchToStablehlo/Reduction.cpp:309-361](), [lib/Conversion/TorchToStablehlo/ViewLike.cpp:546-569]()

## StableHLO Dialect Operations

The conversion targets several categories of StableHLO operations:

### Core Operations Used

| StableHLO Op | Usage Pattern | Notes |
|--------------|---------------|-------|
| `stablehlo.constant` | Constants | Includes `aten.zeros`, `aten.ones` |
| `stablehlo.convert` | Type casting | Promotes int to float, changes bitwidth |
| `stablehlo.reshape` | Static reshape | When shape is fully static |
| `stablehlo.dynamic_reshape` | Dynamic reshape | With runtime shape tensor |
| `stablehlo.transpose` | Permute dimensions | For `aten.permute`, `aten.t` |
| `stablehlo.dot` | Simple matmul | rank <= 2 |
| `stablehlo.dot_general` | Batched matmul | Specifies batch and contracting dims |
| `stablehlo.convolution` | Convolution | With feature_group_count |
| `stablehlo.reduce` | Reduction ops | With custom region body |
| `stablehlo.reduce_window` | Pooling ops | Sliding window reduction |
| `stablehlo.gather` | Index access | With dimension numbers |
| `stablehlo.dynamic_gather` | Dynamic index | Runtime slice sizes |
| `stablehlo.dynamic_update_slice` | Scatter ops | Update tensor slice |
| `stablehlo.real_dynamic_slice` | Slicing | Runtime start/end/stride |
| `stablehlo.bitcast_convert` | Bitwise reinterpret | For `aten.view_dtype` |

### CHLO Operations

The Client HLO (CHLO) dialect provides high-level operations with implicit broadcasting:

| CHLO Op | Advantage | Lowering |
|---------|-----------|----------|
| `chlo.broadcast_add` | Automatic broadcasting | Eventually lowered to `stablehlo.add` + broadcast |
| `chlo.broadcast_multiply` | Simpler pattern code | Infers broadcast dimensions |
| `chlo.broadcast_compare` | Unified comparisons | Handles all comparison types |
| `chlo.broadcast_select` | Ternary select | For `aten.where` |

Sources: [lib/Conversion/TorchToStablehlo/Basic.cpp:318-346](), [lib/Conversion/TorchToStablehlo/Basic.cpp:617-652](), [lib/Conversion/TorchToStablehlo/Basic.cpp:744-769]()

## Configuration and Options

The conversion system accepts configuration through `TorchToStablehloOptions`:

```mermaid
graph LR
    Options["TorchToStablehloOptions"]
    DimSizeIndexBits["dimSizeIndexBits<br/>32 or 64"]
    EnableStaticShape["enableStaticShape<br/>Optimize for static shapes"]
    
    Options --> DimSizeIndexBits
    Options --> EnableStaticShape
    
    DimSizeIndexBits --> |"Affects"| ShapeOps["Shape computation ops<br/>tensor.dim, arith.index_cast"]
    EnableStaticShape --> |"Affects"| BroadcastOps["Broadcast operation choice<br/>static vs dynamic"]
```

**Configuration Impact**

- `dimSizeIndexBits=32`: Uses `i32` for dimension sizes, reducing memory in some contexts
- `dimSizeIndexBits=64`: Uses `i64` for dimension sizes, standard for most platforms
- `enableStaticShape=true`: Prefers static StableHLO ops when shapes are known at compile time

Sources: [include/torch-mlir/Conversion/TorchToStablehlo/StablehloLegalizeUtils.h:1-106](), [lib/Conversion/TorchToStablehlo/Basic.cpp:781-835]()

## Testing and Validation

The StableHLO backend has dedicated test infrastructure:

**Test Organization**

- `STABLEHLO_XFAIL_SET`: Operations expected to fail conversion
- End-to-end tests validate full compilation pipeline
- Unit tests (lit tests) validate individual conversion patterns
- Integration with `torch.export` ensures modern PyTorch compatibility

For more details on testing infrastructure, see [End-to-End Testing](#5).

Sources: Referenced from high-level architecture diagrams provided in context

---

# Page: Torch to Arith and Tensor

# Torch to Arith and Tensor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Conversion/TorchToArith/TorchToArith.cpp](lib/Conversion/TorchToArith/TorchToArith.cpp)
- [lib/Conversion/TorchToTensor/TorchToTensor.cpp](lib/Conversion/TorchToTensor/TorchToTensor.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/scalar.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/scalar.py)
- [test/Conversion/TorchToArith/basic.mlir](test/Conversion/TorchToArith/basic.mlir)

</details>



## Purpose and Scope

This page documents two conversion passes:

- **`ConvertTorchToArith`** ([lib/Conversion/TorchToArith/TorchToArith.cpp]()): Lowers scalar operations from the Torch dialect to the Arith, Math, Tensor, and ControlFlow dialects. Covers scalar arithmetic, comparisons, boolean operations, type casts, constants, tensor rank queries, and runtime assertions.
- **`ConvertTorchToTensor`** ([lib/Conversion/TorchToTensor/TorchToTensor.cpp]()): Lowers a small set of tensor-interacting ops — `AtenItemOp`, `Aten_ShapeAsTensorOp`, and `AtenTensorOp` — to the Tensor and Arith dialects.

Both passes use the `TorchConversion` backend type conversion infrastructure to convert `!torch.int`, `!torch.float`, `!torch.bool`, and `!torch.vtensor` types to their builtin MLIR equivalents (`i64`, `f64`, `i1`, `tensor<...>`).

For large tensor computation ops (e.g., convolutions, elementwise), see page 4.1 (Torch to Linalg). For hardware-specific lowering, see page 4.2 (Torch to TOSA) and page 4.3 (Torch to StableHLO).

## Conversion Overview

`ConvertTorchToArith` operates on `!torch.int`, `!torch.float`, `!torch.bool`, and `!torch.vtensor` types, converting them to builtin MLIR types and operations from the Arith, Math, Tensor, and ControlFlow dialects. The conversion is partial — it targets scalar operations and leaves large tensor computation ops for other passes.

`ConvertTorchToTensor` targets a focused set of ops that bridge scalars and tensors: extracting a single element from a tensor (`AtenItemOp`), building a shape tensor from a tensor's dimensions (`Aten_ShapeAsTensorOp`), and constructing a tensor from a list of scalars (`AtenTensorOp`).

**Diagram: Pass Structure and Targeted Dialects**

```mermaid
graph TD
    subgraph "ConvertTorchToArith"
        TorchScalar["Torch scalar ops\n(!torch.int, !torch.float, !torch.bool)"]
        TorchConst["Torch constants\n(ConstantIntOp, ConstantFloatOp, ConstantBoolOp)"]
        TorchLiteral["ValueTensorLiteralOp"]
        TorchAssert["RuntimeAssertOp"]
    end
    subgraph "ConvertTorchToTensor"
        AtenItem["AtenItemOp"]
        AtenShape["Aten_ShapeAsTensorOp"]
        AtenTensor["AtenTensorOp"]
    end
    TypeConv["TorchConversion::setupBackendTypeConversion"]
    Arith["arith dialect (i64, f64, i1)"]
    Math["math dialect (ceil, sqrt)"]
    Tensor["tensor dialect (rank, dim, extract, from_elements)"]
    CF["cf dialect (assert)"]

    TorchScalar --> TypeConv
    TorchConst --> TypeConv
    TorchLiteral --> TypeConv
    TorchAssert --> TypeConv
    AtenItem --> TypeConv
    AtenShape --> TypeConv
    AtenTensor --> TypeConv
    TypeConv --> Arith
    TypeConv --> Math
    TypeConv --> Tensor
    TypeConv --> CF
```

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:418-592](), [lib/Conversion/TorchToTensor/TorchToTensor.cpp:146-180]()

## Converted Operation Categories

The conversion handles several categories of operations:

| Category | Torch Operations | Target Dialect | Pattern Class |
|----------|------------------|----------------|---------------|
| **Metadata** | `aten.dim` | Tensor + Arith | `ConvertAtenDimOp` |
| **Assertions** | `torch.runtime.assert` | ControlFlow | `ConvertRuntimeAssertOp` |
| **Integer Comparisons** | `aten.ne.int`, `aten.eq.int`, `aten.gt.int`, `aten.ge.int`, `aten.lt.int`, `aten.le.int` | Arith | `ConvertAtenIntComparisonOp` |
| **Float Comparisons** | `aten.eq.float`, `aten.ge.float`, `aten.gt.float`, `aten.ge.float_int`, `aten.ne.float_int`, `aten.gt.float_int` | Arith | `ConvertAtenFloatComparisonOp` |
| **Integer Arithmetic** | `aten.add.int`, `aten.sub.int`, `aten.mul.int`, `aten.floordiv.int`, `aten.remainder.int` | Arith | `ConvertAtenBinaryOp` |
| **Float Arithmetic** | `aten.sub.float`, `aten.mul.float`, `aten.div.float`, `aten.neg.float` | Arith | `ConvertAtenBinaryOp`, `ConvertAtenUnaryOp` |
| **Mixed Arithmetic** | `aten.add.float_int`, `aten.mul.int_float`, `aten.mul.float_int` | Arith | `ConvertAtenBinaryOp` |
| **Type Conversions** | `aten.Int.bool`, `aten.Float.Scalar`, `aten.Int.Scalar` | Arith | `ConvertAtenCastOp` |
| **Constants** | `torch.constant.bool`, `torch.constant.float`, `torch.constant.int` | Arith | `ConvertTorchConstantOp` |
| **Boolean Operations** | `aten.__or__.bool`, `aten.__and__.bool`, `aten.ne.bool` | Arith | `ConvertAtenBinaryOp` |
| **Math Operations** | `aten.ceil.float`, `aten.sqrt.int` | Math + Arith | `ConvertAtenUnaryOp` |
| **Boolean Reductions** | `aten.any.bool`, `aten.all.bool` | Arith | `ConvertAtenAnyOp`, `ConvertAtenAllOp` |
| **Boolean-like** | `aten.Bool.float`, `aten.Bool.int` | Arith | `ConvertAtenBoolLikeOp` |
| **Tensor Literals** | `torch.vtensor.literal` | Arith | `ConvertTorchTensorLiteralOp` |

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:442-581](), [lib/Conversion/TorchToTensor/TorchToTensor.cpp:153-168]()

## Type Conversion System

**Diagram: Type Conversion Mapping**

```mermaid
graph LR
    TorchInt["!torch.int"]
    TorchFloat["!torch.float"]
    TorchBool["!torch.bool"]
    TorchVTensor["!torch.vtensor"]
    
    I64["i64"]
    F64["f64"]
    I1["i1"]
    Tensor["tensor<>"]
    
    TorchInt -->|"torch_c.to_i64 /<br/>torch_c.from_i64"| I64
    TorchFloat -->|"torch_c.to_f64 /<br/>torch_c.from_f64"| F64
    TorchBool -->|"torch_c.to_i1 /<br/>torch_c.from_i1"| I1
    TorchVTensor -->|"torch_c.to_builtin_tensor /<br/>torch_c.from_builtin_tensor"| Tensor
    
    I64 --> ArithOps["arith.addi, arith.cmpi, etc."]
    F64 --> ArithOps2["arith.addf, arith.cmpf, etc."]
    I1 --> ArithOps3["arith.andi, arith.ori, etc."]
```

The type conversion is handled by `TorchConversion::setupBackendTypeConversion()` which establishes bidirectional conversion between Torch types and builtin types. The conversion utilities `torch_c.to_i64`, `torch_c.from_i64`, etc., are automatically inserted by the `TypeConverter` infrastructure.

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:437-439]()

## Key Conversion Patterns

### Dimension Query: `aten.dim`

Converts tensor rank queries to `tensor.rank` followed by an index cast to i64:

```
aten.dim %tensor : !torch.vtensor<*,f32> -> !torch.int
```

becomes:

```
%rank = tensor.rank %tensor : tensor<*xf32>
%rank_i64 = arith.index_cast %rank : index to i64
```

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:43-55](), [test/Conversion/TorchToArith/basic.mlir:4-14]()

### Runtime Assertions

Converts `torch.runtime.assert` to `cf.assert`:

```
torch.runtime.assert %condition, %message
```

becomes:

```
cf.assert %condition, %message
```

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:59-69](), [test/Conversion/TorchToArith/basic.mlir:16-28]()

### Binary Operations Template

The `ConvertAtenBinaryOp` template pattern [lib/Conversion/TorchToArith/TorchToArith.cpp:73-92]() handles type-compatible binary operations. It performs automatic type conversions when needed (e.g., for mixed int/float operations) and replaces the Torch op with the corresponding Arith op.

**Diagram: Binary Operation Conversion Pattern**

```mermaid
graph TD
    Input["AtenBinaryOp<br/>%a: !torch.int<br/>%b: !torch.int"]
    Extract["Extract operands<br/>adaptor.getA(), adaptor.getB()"]
    TypeConv["Type conversion if needed<br/>convertScalarToDtype"]
    ArithOp["Create Arith operation<br/>arith.addi / arith.addf"]
    Replace["Replace original op"]
    
    Input --> Extract
    Extract --> TypeConv
    TypeConv --> ArithOp
    ArithOp --> Replace
```

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:73-92]()

### Comparison Operations

Integer and float comparisons use template patterns that map Torch comparison predicates to Arith predicates:

- `ConvertAtenIntComparisonOp<AtenOp, arith::CmpIPredicate Pred>` [lib/Conversion/TorchToArith/TorchToArith.cpp:158-171]()
- `ConvertAtenFloatComparisonOp<AtenOp, arith::CmpFPredicate Pred>` [lib/Conversion/TorchToArith/TorchToArith.cpp:175-189]()

Example mappings:
- `aten.gt.int` → `arith.cmpi sgt` [lib/Conversion/TorchToArith/TorchToArith.cpp:455-456]()
- `aten.ge.float` → `arith.cmpf uge` [lib/Conversion/TorchToArith/TorchToArith.cpp:471-473]()

Sources: [test/Conversion/TorchToArith/basic.mlir:30-149]()

### Division Operations

Division operations (`aten.div`, `aten.div.int`, `aten.div.float`) are converted to float division by first casting operands to f64:

```python
ConvertAtenDivOp [lib/Conversion/TorchToArith/TorchToArith.cpp:138-154]()
```

This ensures consistent semantics matching PyTorch's float division behavior.

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:543-546](), [test/Conversion/TorchToArith/basic.mlir:267-278]()

### Constant Operations

Constant operations are converted to Arith constants with appropriate type conversions:

- `torch.constant.bool` → `arith.constant` (i1) [lib/Conversion/TorchToArith/TorchToArith.cpp:489-491]()
- `torch.constant.float` → `arith.constant` (f64) [lib/Conversion/TorchToArith/TorchToArith.cpp:492-494]()
- `torch.constant.int` → `arith.constant` (i64, signless) [lib/Conversion/TorchToArith/TorchToArith.cpp:253-268]()

Note that `torch.constant.int` specifically converts signed integers to signless i64, as required by the Arith dialect.

Sources: [test/Conversion/TorchToArith/basic.mlir:160-185]()

### Tensor Literal Conversion

The `ConvertTorchTensorLiteralOp` pattern [lib/Conversion/TorchToArith/TorchToArith.cpp:195-237]() handles conversion of tensor literals, with special handling for integer tensors which need conversion to signless integer element types:

1. For `DenseIntElementsAttr`: converts to signless integer type and creates raw buffer
2. For `DenseResourceElementsAttr`: converts integer types to signless equivalents
3. For other element types: uses attribute directly

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:195-237](), [test/Conversion/TorchToArith/basic.mlir:151-158]()

### Scalar to Tensor Operations

Generic scalar arithmetic operations (`aten.add`, `aten.sub`, `aten.mul`) that work on both int and float types use `ConvertAtenBinaryScalarOp` [lib/Conversion/TorchToArith/TorchToArith.cpp:310-336]() which:

1. Converts both operands to the result type
2. Dispatches to `arith.addf`/`arith.addi` based on the result type (float vs integer)

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:503-512]()

### Boolean Reductions

`aten.any.bool` and `aten.all.bool` are converted by extracting list elements and folding them with `arith.ori` or `arith.andi` operations:

**Diagram: Boolean Reduction Conversion**

```mermaid
graph TD
    Input["AtenAnyBoolOp<br/>%list: !torch.list<bool>"]
    Extract["getListConstructElements<br/>Extract bool values"]
    TypeConvert["getTypeConvertedValues<br/>Convert to i1"]
    Fold["Fold with arith.ori<br/>result = v0 | v1 | v2 | ..."]
    Replace["Replace original op"]
    
    Input --> Extract
    Extract --> TypeConvert
    TypeConvert --> Fold
    Fold --> Replace
```

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:339-383](), [lib/Conversion/TorchToArith/TorchToArith.cpp:570-572]()

### Boolean-like Conversions

`aten.Bool.float` and `aten.Bool.int` convert numeric types to boolean by comparing against zero:

```
%cmpPred = arith.cmpf une, %input, %zero : f64  // or arith.cmpi ne for integers
%result = arith.select %cmpPred, %true, %false : i1
```

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:387-411](), [lib/Conversion/TorchToArith/TorchToArith.cpp:573-581]()

## ConvertTorchToArith Pass Structure

The pass is declared as `ConvertTorchToArith : impl::ConvertTorchToArithBase<ConvertTorchToArith>` [lib/Conversion/TorchToArith/TorchToArith.cpp:418-588]().

| Property | Value |
|---|---|
| Input scope | `func::FuncOp` |
| Type converter | `TorchConversion::setupBackendTypeConversion` |
| Conversion mode | `applyPartialConversion` |

**Dependent dialects registered by `getDependentDialects`:**

- `func::FuncDialect`
- `arith::ArithDialect`
- `tensor::TensorDialect`
- `cf::ControlFlowDialect`
- `math::MathDialect`
- Backend type conversion dialects (via `TorchConversion::getBackendTypeConversionDependentDialects`)

**Legal dialects after conversion:**

The `ConversionTarget` marks `Torch::TorchDialect`, `func::FuncDialect`, `arith::ArithDialect`, `tensor::TensorDialect`, `cf::ControlFlowDialect`, and `math::MathDialect` as legal. Specific Torch ops are individually marked illegal and paired with a conversion pattern.

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:418-440]()

---

## ConvertTorchToTensor Pass

The `ConvertTorchToTensor` pass [lib/Conversion/TorchToTensor/TorchToTensor.cpp:146-180]() is a separate, focused pass that lowers three operations bridging Torch tensors and scalars.

### Converted Operations

| Torch Op | Pattern Class | Output |
|---|---|---|
| `AtenItemOp` | `ConvertAtenItemOp` | `tensor.extract` + optional `arith.extsi/extui/extf` |
| `Aten_ShapeAsTensorOp` | `ConvertAtenShapeToTensorPatternOp` | `tensor.dim` per axis + `tensor.from_elements` |
| `AtenTensorOp` | `ConvertAtenTensorOpPattern` | `tensor.from_elements` with optional `arith.trunci/truncf` |

**Diagram: ConvertTorchToTensor Pattern Details**

```mermaid
graph TD
    subgraph "ConvertAtenItemOp"
        ItemIn["AtenItemOp\n(%tensor: !torch.vtensor<[1],T>)"]
        ItemIdx["arith.constant 0 (index per rank dim)"]
        ItemExtract["tensor.extract %t[0,...] -> elemTy"]
        ItemExt["arith.extsi/extui/extf if elemTy != i64/f64"]
        ItemIn --> ItemIdx --> ItemExtract --> ItemExt
    end
    subgraph "ConvertAtenShapeToTensorPatternOp"
        ShapeIn["Aten_ShapeAsTensorOp\n(%tensor: !torch.vtensor<[D,...],T>)"]
        ShapeDim["tensor.dim %t, i for i in 0..rank"]
        ShapeCast["arith.index_cast -> resultETy"]
        ShapeFrom["tensor.from_elements [d0, d1, ...]"]
        ShapeIn --> ShapeDim --> ShapeCast --> ShapeFrom
    end
    subgraph "ConvertAtenTensorOpPattern"
        TensorIn["AtenTensorOp\n(data: PrimListConstructOp)"]
        TensorConv["materializeTargetConversion per element"]
        TensorTrunc["arith.trunci/truncf to resultETy if needed"]
        TensorFrom["tensor.from_elements"]
        TensorIn --> TensorConv --> TensorTrunc --> TensorFrom
    end
```

Sources: [lib/Conversion/TorchToTensor/TorchToTensor.cpp:32-144]()

### `ConvertAtenItemOp`

`AtenItemOp` extracts a single scalar from a tensor. The pattern [lib/Conversion/TorchToTensor/TorchToTensor.cpp:32-71]():

1. Verifies the tensor has exactly one element (`operandTy.getNumElements() != 1` → fail).
2. Creates zero-valued index constants for each dimension.
3. Emits `tensor.extract` to get the element.
4. Widens narrow integer types to `i64` using `arith.extsi` (signed) or `arith.extui` (unsigned) based on the original Torch dtype.
5. Widens narrow float types to `f64` using `arith.extf`.

Sources: [lib/Conversion/TorchToTensor/TorchToTensor.cpp:32-71]()

### `ConvertAtenShapeToTensorPatternOp`

`Aten_ShapeAsTensorOp` returns a 1-D integer tensor containing the sizes of each dimension. The pattern [lib/Conversion/TorchToTensor/TorchToTensor.cpp:73-107]():

1. For rank-0 tensors, emits `tensor.empty` with an empty shape.
2. For all other ranks, emits one `tensor.dim` per axis, casts each `index` to the result element type via `arith.index_cast`, then assembles them with `tensor.from_elements`.

Sources: [lib/Conversion/TorchToTensor/TorchToTensor.cpp:73-107]()

### `ConvertAtenTensorOpPattern`

`AtenTensorOp` constructs a tensor from a `PrimListConstructOp`. The pattern [lib/Conversion/TorchToTensor/TorchToTensor.cpp:109-144]():

1. Requires the input to be a `PrimListConstructOp` (fails otherwise).
2. For each list element, calls `materializeTargetConversion` to convert the Torch scalar to a builtin type.
3. Applies `arith.trunci`/`arith.truncf` if the converted element type is wider than the result element type.
4. Assembles all elements with `tensor.from_elements`.

Sources: [lib/Conversion/TorchToTensor/TorchToTensor.cpp:109-144]()

### Pass Properties

| Property | Value |
|---|---|
| Input scope | `func::FuncOp` |
| Type converter | `TorchConversion::setupBackendTypeConversion` |
| Conversion mode | `applyPartialConversion` |
| Dependent dialects | `tensor::TensorDialect` + backend type conversion dialects |

Sources: [lib/Conversion/TorchToTensor/TorchToTensor.cpp:146-180]()

## Integration with Backend Pipeline

The Torch to Arith conversion is typically applied early in the backend lowering pipeline, after shape and dtype refinement but before tensor-specific conversions:

**Typical Pipeline Position:**
1. Torch dialect optimization passes (decomposition, type refinement)
2. **Torch to Arith** (scalar operations)
3. Torch to Linalg/TOSA/StableHLO (tensor operations)
4. Backend-specific optimizations
5. Final lowering to LLVM or other targets

This ordering ensures that scalar computations (indices, dimensions, strides) are lowered to efficient arithmetic operations while tensor operations are handled by specialized backend converters.

Sources: [lib/Conversion/TorchToArith/TorchToArith.cpp:590-592]()

---

# Page: Torch to TMTensor

# Torch to TMTensor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/torch-mlir-c/Dialects.h](include/torch-mlir-c/Dialects.h)
- [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorInterfaces.h](include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorInterfaces.h)
- [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td](include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td)
- [include/torch-mlir/Conversion/Utils/Utils.h](include/torch-mlir/Conversion/Utils/Utils.h)
- [include/torch-mlir/Dialect/Torch/IR/TorchBase.td](include/torch-mlir/Dialect/Torch/IR/TorchBase.td)
- [include/torch-mlir/Dialect/Torch/IR/TorchTraits.h](include/torch-mlir/Dialect/Torch/IR/TorchTraits.h)
- [include/torch-mlir/Dialect/TorchConversion/IR/TorchConversionBase.td](include/torch-mlir/Dialect/TorchConversion/IR/TorchConversionBase.td)
- [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp](lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp)
- [lib/Conversion/Utils/Utils.cpp](lib/Conversion/Utils/Utils.cpp)
- [lib/Dialect/TMTensor/IR/TMTensorOps.cpp](lib/Dialect/TMTensor/IR/TMTensorOps.cpp)
- [projects/pt1/python/torch_mlir_e2e_test/test_suite/scatter.py](projects/pt1/python/torch_mlir_e2e_test/test_suite/scatter.py)
- [test/Conversion/TorchToTMTensor/basic.mlir](test/Conversion/TorchToTMTensor/basic.mlir)
- [test/Conversion/TorchToTosa/quantization.mlir](test/Conversion/TorchToTosa/quantization.mlir)

</details>



This page documents the TMTensor dialect operations and the `ConvertTorchToTMTensor` pass, which lowers a subset of Torch dialect operations into the TMTensor dialect. The TMTensor dialect provides structured tensor operations that are not expressible directly in Linalg, such as scatter-update semantics, prefix scans, sort, top-k selection, and scaled dot-product attention.

For documentation on the broader conversion pipeline infrastructure, see [Conversion Pipelines](#4). For the Linalg-targeted lowering of element-wise and reduction ops, see [Torch to Linalg](#4.1).

---

## TMTensor Dialect Overview

The TMTensor dialect lives under `torch-mlir-dialects/Dialect/TMTensor/`. It provides a small set of structured, non-Linalg operations that each carry a user-supplied region implementing the per-element computation.

All TMTensor ops share two interfaces:

| Interface | Purpose |
|---|---|
| `TMTensorInterface` | Provides `getInputs`, `getOutputs`, `payloadUsesValueFromOperand`, etc. |
| `ScalarLoopOpInterface` | Requires `generateScalarImplementation`, enabling lowering to loop nests |

All ops use `TMTensor::YieldOp` as the terminator for their body regions.

### TMTensor Operations Summary

**TMTensor operation definitions:** [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td:47-425]()

| Operation | Mnemonic | Inputs | Outputs | Region signature |
|---|---|---|---|---|
| `ScanOp` | `tm_tensor.scan` | `[input]` | `[output, accumulator]` | `(elem_t, acc_t) -> acc_t` |
| `ScatterOp` | `tm_tensor.scatter` | `[updates, indices]` | `[original]` | `(update_t, orig_t) -> orig_t` |
| `SortOp` | `tm_tensor.sort` | `[]` | `[tensors...]` | `(a_t, b_t) -> i1` |
| `AttentionOp` | `tm_tensor.attention` | `[Q, K, V, mask?]` | `[output]` | *(none — fixed semantics)* |
| `TopkOp` | `tm_tensor.topk` | `[values, indices?]` | `[out_values, out_indices]` | `(new_t, existing_t) -> i1` |

---

### ScatterOp

**Definition:** [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td:101-196]()

`tm_tensor.scatter` operates on XLA-style scatter semantics. It takes:
- `updates`: a 1-D tensor of update values (one per scatter event)
- `indices`: a 2-D integer tensor of shape `[num_updates, index_depth]`, where each row is a complete coordinate into `original`
- `original`: the destination tensor
- `dimension_map`: a dense-i64 array mapping each index column to a dimension of `original`
- `unique_indices`: if `true`, the first iteration dimension is parallel; if `false`, it is reduction

The region receives `(update_value, original_value)` and yields the combined value to write back.

---

### ScanOp

**Definition:** [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td:47-99]()

`tm_tensor.scan` computes inclusive or exclusive prefix scans. It holds:
- `dimension`: the axis along which to scan
- `inclusive`: boolean flag (inclusive vs. exclusive)

The `accumulator` output has rank `input.rank - 1` and holds the final accumulated value for each "row".

**Scalar implementation:** [lib/Dialect/TMTensor/IR/TMTensorOps.cpp:507-573]()

---

### SortOp

**Definition:** [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td:198-248]()

`tm_tensor.sort` sorts its output tensors in-place along `dimension`. The region acts as a comparator returning `i1`; if `true`, the two elements are swapped. Multiple output tensors are co-sorted (e.g., values and indices together).

---

### AttentionOp

**Definition:** [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td:250-350]()

`tm_tensor.attention` computes: `softmax(Q @ K^T / sqrt(head_dim) + mask) @ V`. It accepts 3 or 4 inputs `(Q, K, V, [mask])` and one output. The computation is defined by `generateScalarImplementation`.

**Scalar implementation:** [lib/Dialect/TMTensor/IR/TMTensorOps.cpp:199-401]()

---

### TopkOp

**Definition:** [include/torch-mlir-dialects/Dialect/TMTensor/IR/TMTensorOps.td:352-425]()

`tm_tensor.topk` reduces the target dimension from `N` elements to `K` elements using the supplied comparator. It outputs both the top-K values and their indices.

---

## ConvertTorchToTMTensor Pass

**Pass implementation:** [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:1-]()

The pass is declared via the standard MLIR pass infrastructure using `GEN_PASS_DEF_CONVERTTORCHTOTMTENSOR`.

**Overall data flow:**

```mermaid
flowchart TD
  A["Torch dialect IR\n(backend contract)"]
  B["ConvertTorchToTMTensor pass"]
  C["tm_tensor.scatter"]
  D["tm_tensor.scan"]
  E["tm_tensor.sort"]
  F["tm_tensor.attention"]
  G["tm_tensor.topk"]

  A --> B
  B --> C
  B --> D
  B --> E
  B --> F
  B --> G
```

Sources: [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:38-41]()

---

## Conversion Patterns

The diagram below maps each Torch op to its conversion pattern class and target TMTensor op.

**Torch op → Conversion pattern → TMTensor op:**

```mermaid
flowchart LR
  subgraph "Torch ops"
    T1["AtenScatterSrcOp"]
    T2["AtenScatterAddOp"]
    T3["AtenBincountOp"]
    T4["AtenIndexPutHackedTwinOp"]
    T5["AtenScaledDotProductAttentionOp"]
    T6["AtenSortOp / AtenArgsortOp"]
    T7["AtenTopkOp"]
    T8["AtenCumsumOp"]
  end

  subgraph "Pattern classes"
    P1["ConvertAtenScatterOp<AtenScatterSrcOp>"]
    P2["ConvertAtenScatterOp<AtenScatterAddOp>"]
    P3["ConvertAtenBincountOp"]
    P4["ConvertAtenIndexPutHackedTwinOp"]
    P5["ConvertAtenSDPAOp (approx.)"]
    P6["createTMTensorSortOp helper"]
    P7["createTMTensorTopkOp helper"]
    P8["createTMTensorScanOp helper"]
  end

  subgraph "TMTensor ops"
    TM1["tm_tensor.scatter\n(replace body)"]
    TM2["tm_tensor.scatter\n(add body)"]
    TM3["tm_tensor.scatter\n(increment body)"]
    TM4["tm_tensor.scatter"]
    TM5["tm_tensor.attention"]
    TM6["tm_tensor.sort"]
    TM7["tm_tensor.topk"]
    TM8["tm_tensor.scan"]
  end

  T1 --> P1 --> TM1
  T2 --> P2 --> TM2
  T3 --> P3 --> TM3
  T4 --> P4 --> TM4
  T5 --> P5 --> TM5
  T6 --> P6 --> TM6
  T7 --> P7 --> TM7
  T8 --> P8 --> TM8
```

Sources: [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:428-604]()

---

### ConvertAtenScatterOp

**Class:** `ConvertAtenScatterOp<AtenOpT>` — a template parameterized on either `AtenScatterSrcOp` or `AtenScatterAddOp`.

**Source:** [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:429-490]()

**Steps:**

1. `verifyLinalgCompatibleTypes` — rejects non-ranked or non-value-semantic types.
2. Validates that `self`, `index`, and `src` have identical rank.
3. Requires `dim` to be a compile-time constant integer.
4. Calls `convertTorchScatterIndexAndSrcToTMScatterIndexAndSrc` to produce the flat TMTensor-compatible `(indices, updates)` pair.
5. Calls `createTMTensorScatterOp` with a body that:
   - For `AtenScatterSrcOp`: yields the update value directly (replace semantics).
   - For `AtenScatterAddOp`: yields `input + update` using `arith.addi` or `arith.addf`.

**Index format conversion:**

Torch's `scatter` uses an `index` tensor of shape equal to `src`, where `index[i,j,k]` is the position along `dim` in `self`. TMTensor's scatter requires a 2-D index tensor `[num_updates, index_depth]` and a flat updates tensor.

The helper `convertTorchScatterIndexAndSrcToTMScatterIndexAndSrc` [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:86-201]() uses a `linalg.generic` over a flattened iteration space to:
1. Reconstruct the N-D coordinate for each flat index using modulo and division.
2. Replace the `dim`-th coordinate with the original scatter index value.
3. Concatenate the per-dimension slices into the final 2-D index tensor.

---

### ConvertAtenBincountOp

**Class:** `ConvertAtenBincountOp`

**Source:** [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:495-604]()

`aten.bincount(input, weights, minlength)` counts how many times each non-negative integer value appears in a 1-D integer tensor.

**Constraints enforced at match time:**
- Input must be 1-D with `i64` element type.
- `weights` operand must be `NoneType` (weighted bincount is not implemented).

**Lowering strategy using scatter:**

| Scatter operand | Derived from |
|---|---|
| `indices` | Input tensor unsqueezed to `[N, 1]` |
| `updates` | Dummy tensor of size `N` (values unused) |
| `original` | Zero-initialized tensor of size `max(max(input)+1, minlength)` |
| Body | `original[idx] += 1` (ignores the update value, increments original) |

The output size is determined dynamically: first find the max element with `AtenMaxOp`, then compute `max(max_elem + 1, minlength)` using `arith.maxsi`.

---

### ConvertAtenIndexPutHackedTwinOp

**Class:** `ConvertAtenIndexPutHackedTwinOp`

**Source:** [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:837-]()

Converts `aten.index_put.hacked_twin(self, indices_list, values, accumulate)` to a TMTensor scatter.

**Key sub-operations used:**

| Helper | Purpose |
|---|---|
| `getBroadcastShape` | Finds the common broadcast shape of all index tensors |
| `combinePutIndices` | Broadcasts + flattens + unsqueezes + cats all indices into a 2-D tensor |
| `collapseAndMoveBatchDims` | Reshapes values to align the batch dimensions to the front |
| `broadcastValuesToSliceSize` | Broadcasts the values tensor to the full slice shape |

The `accumulate` boolean controls the scatter body:
- `false`: replace semantics — yield the update value.
- `true`: add semantics — yield `original + update`.

---

## Internal Op Builder Helpers

These static helper functions in `TorchToTMTensor.cpp` construct TMTensor ops programmatically and are called by the pattern classes above.

**Helper function → TMTensor op created:**

```mermaid
flowchart LR
  H1["createTMTensorScatterOp\n(OpBuilder, updates, indices,\noriginal, dimensionsMap,\nuniqueIndices, bodyBuild)"]
  H2["createTMTensorScanOp\n(OpBuilder, input, output,\naccumulator, dim, inclusive,\nbodyBuild)"]
  H3["createTMTensorSortOp\n(PatternRewriter, operands,\nelementTypes, dimension,\nisStable, isDescending)"]
  H4["createTMTensorTopkOp\n(PatternRewriter, inputs, outputs,\nelementTypes, dimension, isMinK)"]

  H1 --> S1["TMTensor::ScatterOp"]
  H2 --> S2["TMTensor::ScanOp"]
  H3 --> S3["TMTensor::SortOp"]
  H4 --> S4["TMTensor::TopkOp"]
```

Sources: [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:217-377]()

### createTMTensorScatterOp

[lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:217-238]()

Creates a `TMTensor::ScatterOp` and emits the body block. Accepts a `bodyBuild` callback of type `function_ref<void(OpBuilder &, Location, Value, Value)>` which yields the combined value.

### createTMTensorScanOp

[lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:240-259]()

Creates a `TMTensor::ScanOp`. The body callback receives `(input_element, accumulator_element)`.

### createTMTensorSortOp

[lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:300-336]()

Creates a `TMTensor::SortOp` and populates the comparator block using `createIntOrFloatCompareOp`. The `isDescending` flag controls whether `OGE`/`SGE` or `OLE`/`SLE` predicates are used.

### createTMTensorTopkOp

[lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:338-377]()

Creates a `TMTensor::TopkOp`. The region comparator uses strict inequality (`OGT`/`SGT` for maxK, `OLT`/`SLT` for minK) so that equal values are never swapped, preserving the first occurrence.

### createIntOrFloatCompareOp

[lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:261-297]()

Selects between `arith.cmpi` and `arith.cmpf` based on the element type. Handles unsigned integers correctly by switching between signed and unsigned predicates.

---

## Shared Conversion Utilities

These utilities live in `lib/Conversion/Utils/Utils.cpp` and `include/torch-mlir/Conversion/Utils/Utils.h`. They are used across all conversion passes including this one.

**Utility functions used by TorchToTMTensor:**

| Function | Purpose |
|---|---|
| `verifyLinalgCompatibleTypes` | Fails if any operand/result is `NonValueTensorType` or unranked |
| `createInitTensor` | Creates `tensor.empty` + `linalg.fill` with a given scalar |
| `createZeroInitTensor` | Variant of above filled with zero |
| `convertScalarToDtype` | Scalar type cast using `arith.extsi`, `arith.sitofp`, `arith.truncf`, etc. |
| `unsqueezeTensor` | Inserts a size-1 dimension via `tensor.expand_shape` |
| `squeezeTensor` | Removes a size-1 dimension via `tensor.collapse_shape` |
| `castIntToIndex` | `arith.index_cast` from integer to index |
| `castIndexToInt64` | `arith.index_cast` from index to i64 |
| `getTensorSizes` | Returns `tensor.dim` for each dimension of a ranked tensor |
| `getTensorSize` | Returns the total element count as i64 |

Sources: [lib/Conversion/Utils/Utils.cpp:25-226](), [include/torch-mlir/Conversion/Utils/Utils.h:31-127]()

---

## Type Verification Prerequisite

Every pattern starts with:

```
if (failed(verifyLinalgCompatibleTypes(op, rewriter)))
    return failure();
```

`verifyLinalgCompatibleTypes` [lib/Conversion/Utils/Utils.cpp:25-43]() rejects:
- `NonValueTensorType` (mutable, non-value-semantic tensors)
- `ValueTensorType` without a static rank (i.e., those that cannot be mapped to `RankedTensorType`)

This ensures the backend contract invariant — all operands and results are ranked value tensors — is satisfied before constructing any TMTensor ops.

---

## Attention Pattern: Scaled Dot-Product Attention

**Test:** [test/Conversion/TorchToTMTensor/basic.mlir:6-61]()

`torch.aten.scaled_dot_product_attention(Q, K, V, mask, dropout, is_causal, scale, enable_gqa)` → `tm_tensor.attention`

**Scale validation:** Only the default scale `1/sqrt(head_dim)` is accepted; the pass computes the expected scale from the static `head_dim` and checks that the supplied constant is within 1e-6 relative error. A non-default or dynamic-head-dim scale causes the pattern to fail.

**GQA (Grouped Query Attention):** When `enable_gqa=true` and the query has more heads than the key/value, the pass uses `repeatTensorElementsForDim` [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:379-426]() to tile key and value along the heads dimension before creating the attention op. The tiling uses `unsqueezeTensor` + `AtenBroadcastToOp` + `PrimsCollapseOp`.

---

## Relationship to Other Conversion Passes

```mermaid
flowchart TD
  BC["Torch backend contract\n(!torch.vtensor, ranked, value-semantic)"]

  subgraph "Parallel conversion passes"
    L["ConvertTorchToLinalg\n(element-wise, pooling, linear, ...)"]
    TM["ConvertTorchToTMTensor\n(scatter, scan, sort, topk, attention)"]
    A["ConvertTorchToArith\n(scalar arithmetic)"]
    TS["ConvertTorchToTensor\n(AtenItemOp, ShapeAsTensor)"]
  end

  BC --> L
  BC --> TM
  BC --> A
  BC --> TS

  L --> OUT["Linalg-on-tensors IR\n(target for backends)"]
  TM --> OUT
  A --> OUT
  TS --> OUT
```

Sources: [lib/Conversion/TorchToTMTensor/TorchToTMTensor.cpp:10-37]()

The TMTensor pass runs in parallel with the Linalg, Arith, and Tensor conversion passes as part of the `TorchConversion` pipeline (see [Conversion Pipelines](#4)). After conversion, TMTensor ops can be further lowered by downstream tools (e.g., IREE) that understand the TMTensor dialect natively.

---

# Page: RefBackend

# RefBackend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/Dialect/Torch/IR/TorchDialect.cpp](lib/Dialect/Torch/IR/TorchDialect.cpp)
- [lib/RefBackend/RefBackend.cpp](lib/RefBackend/RefBackend.cpp)
- [test/RefBackend/munge-calling-conventions.mlir](test/RefBackend/munge-calling-conventions.mlir)

</details>



The RefBackend is **not a production backend**. It is a small collection of transformation passes that adapt lowered IR for execution via MLIR's `ExecutionEngine`, primarily for testing correctness of the Torch-MLIR compilation pipeline. See page 5 for how the end-to-end test suite uses it.

All six passes live in a single file: [lib/RefBackend/RefBackend.cpp](), registered under the `mlir::torch::RefBackend` namespace via `registerRefBackendPasses()`.

For information about the upstream conversion pipelines that produce the IR the RefBackend receives, see pages 4.1 (Torch to Linalg), 4.2 (Torch to TOSA), and 4.3 (Torch to StableHLO).

## Position in the Compilation Flow

The RefBackend sits at the very end of the torch-mlir pipeline, after the Torch dialect has been lowered to Linalg-on-tensors (or TOSA/StableHLO) and bufferized. Its output is IR that can be loaded directly into MLIR's `ExecutionEngine`.

RefBackend position in the overall pipeline

```mermaid
flowchart LR
    TorchDialect["Torch dialect\n(backend contract)"] --> ConvPipeline["Conversion pipelines\n(Linalg / TOSA / StableHLO)"]
    ConvPipeline --> Bufferization["Bufferization"]
    Bufferization --> RefBackendPasses["mlir::torch::RefBackend\npasses"]
    RefBackendPasses --> ExecutionEngine["mlir::ExecutionEngine\n(testing only)"]
```

Sources: [lib/RefBackend/RefBackend.cpp:1-15]()

## Pass Overview

Each pass targets a different problem that prevents the bufferized IR from running in `ExecutionEngine`.

| Pass class | Operates on | Problem solved |
|---|---|---|
| `MungeCallingConventions` | `ModuleOp` | ABI adaptation for `ExecutionEngine`; adds `llvm.emit_c_interface`, converts ranked memref args/returns to unranked, routes returns through `refbackend_consume_func_return_*` stubs |
| `MLProgramBufferize` | `ModuleOp` | Converts `ml_program.global` / `global_load` / `global_store` tensor ops to `memref.global` / `memref.get_global` equivalents |
| `ExpandOpsForLLVM` | `func::FuncOp` | Expands `math.tanh` and `math.erf` to polynomial approximations that LLVM can lower |
| `MungeMemrefCopy` | `func::FuncOp` | Replaces `memref.copy` with an equivalent `linalg.generic` element-wise copy loop |
| `GeneralizeTensorConcat` | `func::FuncOp` | Decomposes `tensor.concat` into primitive tensor ops |
| `GeneralizeTensorPad` | `func::FuncOp` | Decomposes `tensor.pad` using `linalg.DecomposePadOpPattern` |

Sources: [lib/RefBackend/RefBackend.cpp:44-67]()

Pass classes and their inheritance

```mermaid
classDiagram
    class MungeCallingConventionsBase
    class MLProgramBufferizeBase
    class ExpandOpsForLLVMBase
    class MungeMemrefCopyBase
    class GeneralizeTensorConcatBase
    class GeneralizeTensorPadBase

    MungeCallingConventionsBase <|-- MungeCallingConventions
    MLProgramBufferizeBase <|-- MLProgramBufferize
    ExpandOpsForLLVMBase <|-- ExpandOpsForLLVM
    MungeMemrefCopyBase <|-- MungeMemrefCopy
    GeneralizeTensorConcatBase <|-- GeneralizeTensorConcat
    GeneralizeTensorPadBase <|-- GeneralizeTensorPad
```

Sources: [lib/RefBackend/RefBackend.cpp:44-67]()

### MungeCallingConventions Pass

Implemented in `class MungeCallingConventions` ([lib/RefBackend/RefBackend.cpp:219-239]()), driven by the `mungeFunction` helper ([lib/RefBackend/RefBackend.cpp:147-216]()).

The pass walks every non-private `func::FuncOp` and applies three transformations:

1. **`llvm.emit_c_interface` attribute** — added by `addEmitCInterfaceAttr` ([lib/RefBackend/RefBackend.cpp:98-100]()), allowing `ExecutionEngine` to resolve the symbol.
2. **Argument widening** — ranked memref args are replaced with unranked memrefs (`memref<*xT>`) via `getAbiTypeForMemRef` ([lib/RefBackend/RefBackend.cpp:102-104]()), with an inserted `memref.cast` to restore the ranked type inside the body.
3. **Return replacement** — each `func::ReturnOp` is rewritten to cast all return values to unranked memref and call a generated `refbackend_consume_func_return_*` stub. The stub name is derived by `getConsumeReturnFunctionNameForReturnTypes` ([lib/RefBackend/RefBackend.cpp:125-133]()), which concatenates type tokens produced by `getTypeToken` ([lib/RefBackend/RefBackend.cpp:109-122]()). The stub function itself is emitted as a private declaration in the module.

Type token encoding used in stub names:

| MLIR type | Token |
|---|---|
| `i32`, `i64`, etc. | `i<bits>` |
| `f32`, `f64`, etc. | `f<bits>` |
| `complex<f32>`, etc. | `c<bits>` |
| `memref<*xT>` | `mr` + token of `T` |

The test file [test/RefBackend/munge-calling-conventions.mlir]() shows the expected IR before and after this pass for scalar, memref, and multi-return cases.

Example: a function `@f(%arg0: memref<?xf32>) -> memref<?xf32>` becomes `@f(%arg0: memref<*xf32>)` with a call to `@refbackend_consume_func_return_mrf32`.

Sources: [lib/RefBackend/RefBackend.cpp:75-216](), [lib/RefBackend/RefBackend.cpp:219-239](), [test/RefBackend/munge-calling-conventions.mlir:1-79]()

### MLProgramBufferize Pass

Implemented in `class MLProgramBufferize` ([lib/RefBackend/RefBackend.cpp:302-360]()). Converts `ml_program` tensor-typed globals and their load/store ops to memref equivalents so the module contains no tensor-typed globals after this pass.

The three helper functions handle each op kind:

| Helper | Input op | Output ops |
|---|---|---|
| `bufferizeMLProgramGlobalOp` | `ml_program.global` (RankedTensor) | `memref.global` (static MemRef); mutable globals become non-constant |
| `bufferizeMLProgramGlobaLoadOp` | `ml_program.global_load` | `memref.get_global` → `bufferization.to_tensor` |
| `bufferizeMLProgramGlobaStoreOp` | `ml_program.global_store` | `memref.get_global` → `bufferization.to_buffer` → `memref.copy` |

`ml_program.global` with dynamic tensor shapes is explicitly rejected with an `unimplemented` error.

MLProgramBufferize op mapping

```mermaid
flowchart LR
    MLG["ml_program.global\n(RankedTensorType)"] -->|"bufferizeMLProgramGlobalOp"| MemG["memref.global"]
    MLL["ml_program.global_load"] -->|"bufferizeMLProgramGlobaLoadOp"| GG1["memref.get_global"]
    GG1 --> TT["bufferization.to_tensor"]
    MLS["ml_program.global_store"] -->|"bufferizeMLProgramGlobaStoreOp"| GG2["memref.get_global"]
    GG2 --> TB["bufferization.to_buffer"]
    TB --> MC["memref.copy"]
```

Sources: [lib/RefBackend/RefBackend.cpp:246-360]()

### ExpandOpsForLLVM Pass

Implemented in `class ExpandOpsForLLVM` ([lib/RefBackend/RefBackend.cpp:368-386]()), runs on `func::FuncOp`.

Marks `math.tanh` and `math.erf` illegal and provides two replacement patterns:

- `math::populateExpansionPatterns(patterns, {"tanh"})` — expands `math.tanh` into a rational polynomial sequence using arithmetic ops.
- `math::ErfPolynomialApproximation` — expands `math.erf` into a polynomial approximation.

Both expansions lower to `arith` and `math` dialect ops that have complete LLVM lowerings, unlike the original transcendental ops.

Sources: [lib/RefBackend/RefBackend.cpp:367-386]()

### MungeMemrefCopy Pass

Implemented in `class MungeMemrefCopy` ([lib/RefBackend/RefBackend.cpp:427-436]()), using the `MemrefCopyOpToLinalg` rewrite pattern ([lib/RefBackend/RefBackend.cpp:415-425]()).

Each `memref.copy(source, target)` is replaced by a call to `createLinalgCopyOp` ([lib/RefBackend/RefBackend.cpp:392-412]()), which emits a `linalg.generic` with identity indexing maps and all-parallel iterator types. The body yields the input element directly to the output, implementing an element-wise copy.

`memref.copy` replacement

```mermaid
flowchart LR
    MCopy["memref.copy\n(source, target)"] -->|"MemrefCopyOpToLinalg"| LG["linalg.generic\n(identity maps, parallel iters)\nbody: linalg.yield args[0]"]
```

Sources: [lib/RefBackend/RefBackend.cpp:392-436]()

### GeneralizeTensorConcat Pass

Implemented in `class GeneralizeTensorConcat` ([lib/RefBackend/RefBackend.cpp:440-453]()). Applies `tensor::populateDecomposeTensorConcatPatterns` to break `tensor.concat` into a sequence of slice insertions, which have straightforward lowerings to memref and LLVM.

Sources: [lib/RefBackend/RefBackend.cpp:439-453]()

### GeneralizeTensorPad Pass

Implemented in `class GeneralizeTensorPad` ([lib/RefBackend/RefBackend.cpp:456-472]()). Applies `linalg::DecomposePadOpPattern` to decompose `tensor.pad` into a `linalg.generic` fill followed by slice insertion, removing the higher-level pad op before LLVM lowering.

Sources: [lib/RefBackend/RefBackend.cpp:456-472]()

## Function Execution Model

`MungeCallingConventions` implements a result-passing model that sidesteps the challenge of returning variably-typed values through `ExecutionEngine`'s C ABI.

`refbackend_consume_func_return_*` protocol

```mermaid
sequenceDiagram
    participant Host as "Host (ExecutionEngine caller)"
    participant Func as "Compiled func::FuncOp"
    participant Stub as "refbackend_consume_func_return_*\n(provided by host)"

    Host->>Func: "call with unranked memref<*xT> args"
    Note over Func: "execute body"
    Func->>Stub: "call with all results as unranked memrefs"
    Note over Stub: "host collects results"
    Func->>Host: "return (void)"
```

The stub name encodes the full return signature. For example:
- single `memref<?xf32>` return → `refbackend_consume_func_return_mrf32`
- `(memref<?xf32>, memref<?xi64>)` returns → `refbackend_consume_func_return_mrf32_mri64`

The host (e.g., the Python end-to-end test runner) registers implementations of these stubs before invoking the function.

Sources: [lib/RefBackend/RefBackend.cpp:109-134](), [lib/RefBackend/RefBackend.cpp:147-216](), [test/RefBackend/munge-calling-conventions.mlir:1-55]()

## Argument Type Constraints

`isArgMemRefTypeValid` ([lib/RefBackend/RefBackend.cpp:75-96]()) enforces that all non-private function arguments are memrefs whose element type belongs to a fixed allowed set. Arguments of any other type cause a pass failure with an explicit error message.

| Allowed element types | Notes |
|---|---|
| `f16`, `f32`, `f64` | float |
| `i64`, `i32` | signless integer |
| `i8` (signless) | signless integer |
| `i8` (signed) | signed integer |
| `i1` | boolean / signless integer |
| `complex<f32>`, `complex<f64>` | complex float |

Scalar (non-memref) function arguments are not supported; the test file demonstrates this with an expected-error annotation ([test/RefBackend/munge-calling-conventions.mlir:76-79]()).

Sources: [lib/RefBackend/RefBackend.cpp:75-96]()

## Integration with End-to-End Testing

The RefBackend plays a crucial role in the end-to-end testing infrastructure of Torch-MLIR. It allows test cases written in PyTorch to be compiled and executed, validating the correctness of the compilation pipeline.

```mermaid
flowchart TB
    PyTorchTest["PyTorch Test Case"] --> TorchMLIR["Torch-MLIR Compilation"]
    TorchMLIR --> Backend["Backend Target<br>(e.g., Linalg)"]
    Backend --> RefBackend["RefBackend Passes"]
    RefBackend --> ExecutionEngine["MLIR ExecutionEngine"]
    ExecutionEngine --> Results["Test Results"]
    
    Results --> Validation["Result Validation"]
    PyTorchTest --> Validation
```

The RefBackend ensures that the IR produced by the compilation pipeline can be executed effectively, allowing for comparison between the results of the original PyTorch model and the compiled version.

Sources: [lib/RefBackend/RefBackend.cpp:9-15]()

## Conclusion

The RefBackend serves as a critical bridge between the Torch-MLIR compilation pipeline and the MLIR ExecutionEngine. It provides the necessary transformations to make the IR executable, enabling both testing and practical deployment of models compiled through Torch-MLIR.

While not a true backend in the traditional sense, the RefBackend ensures that the output of the Torch-MLIR compilation pipeline can be executed correctly, validating the correctness of the entire system and providing a reference implementation for other potential backends.

---

# Page: End-to-End Testing

# End-to-End Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/request_permissions.yml](.github/ISSUE_TEMPLATE/request_permissions.yml)
- [build_tools/write_env_file.sh](build_tools/write_env_file.sh)
- [docs/adding_an_e2e_test.md](docs/adding_an_e2e_test.md)
- [docs/code_owners.md](docs/code_owners.md)
- [docs/development.md](docs/development.md)
- [include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td](include/torch-mlir/Dialect/Torch/IR/GeneratedTorchOps.td)
- [lib/Conversion/TorchToLinalg/TorchToLinalg.cpp](lib/Conversion/TorchToLinalg/TorchToLinalg.cpp)
- [lib/Conversion/TorchToLinalg/Uncategorized.cpp](lib/Conversion/TorchToLinalg/Uncategorized.cpp)
- [lib/Dialect/Torch/IR/TorchOps.cpp](lib/Dialect/Torch/IR/TorchOps.cpp)
- [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp](lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp)
- [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp](lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp)
- [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp](lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp)
- [lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp](lib/Dialect/Torch/Transforms/MaximizeValueSemantics.cpp)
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
- [test/Dialect/Torch/canonicalize.mlir](test/Dialect/Torch/canonicalize.mlir)
- [test/Dialect/Torch/decompose-complex-ops.mlir](test/Dialect/Torch/decompose-complex-ops.mlir)
- [test/Dialect/Torch/maximize-value-semantics.mlir](test/Dialect/Torch/maximize-value-semantics.mlir)
- [test/python/fx_importer/basic_test.py](test/python/fx_importer/basic_test.py)
- [test/python/fx_importer/custom_op_test.py](test/python/fx_importer/custom_op_test.py)
- [test/python/fx_importer/symbolic_shape_expr_test.py](test/python/fx_importer/symbolic_shape_expr_test.py)
- [test/python/fx_importer/v2.3/mutation_import.py](test/python/fx_importer/v2.3/mutation_import.py)
- [test/python/fx_importer/v2.3/types_test.py](test/python/fx_importer/v2.3/types_test.py)
- [torchvision-requirements.txt](torchvision-requirements.txt)

</details>



## Purpose and Scope

The End-to-End Testing system in torch-mlir provides comprehensive validation of the entire compilation pipeline from PyTorch models to various backend targets. This system ensures that PyTorch operations can be successfully imported, transformed through the Torch dialect, and converted to backend-specific representations while maintaining correctness.

This page covers the test infrastructure, test case management, execution workflows, and backend validation strategies. For information about the core Torch dialect operations being tested, see [Torch Dialect](#2.1). For details about backend conversion implementations, see [Conversion Pipelines](#4).

## System Architecture

The end-to-end testing system validates the complete torch-mlir pipeline across multiple dimensions:

```mermaid
graph TD
    subgraph "Test Input Sources"
        A["PyTorch Test Models"]
        B["Annotated Test Cases"]
        C["Reference Implementations"]
    end
    
    subgraph "Test Execution Engine"
        D["torch_mlir_e2e_test"]
        E["TestUtils"]
        F["Test Registry"]
    end
    
    subgraph "Expected Failure Management"
        G["xfail_sets.py"]
        H["LINALG_XFAIL_SET"]
        I["TORCHDYNAMO_XFAIL_SET"]
        J["FX_IMPORTER_XFAIL_SET"]
        K["FX_IMPORTER_STABLEHLO_XFAIL_SET"]
    end
    
    subgraph "Backend Validation"
        L["Linalg Backend Tests"]
        M["TOSA Backend Tests"]
        N["StableHLO Backend Tests"]
        O["RefBackend Tests"]
    end
    
    subgraph "Test Results"
        P["Pass/Fail Status"]
        Q["Performance Metrics"]
        R["Coverage Analysis"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    G --> H
    G --> I
    G --> J
    G --> K
    H --> L
    I --> L
    J --> L
    K --> N
    L --> P
    M --> P
    N --> P
    O --> P
    P --> Q
    P --> R
```

**Test Architecture Overview**

Sources: [projects/pt1/e2e_testing/xfail_sets.py:1-44](), [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:1-20]()

## Test Case Management

### Expected Failure Sets

The testing system uses a sophisticated expected failure tracking mechanism through `xfail_sets.py`. This allows the system to maintain comprehensive test coverage while acknowledging known limitations across different backends and configurations.

```mermaid
graph LR
    subgraph "Configuration Sets"
        A["LINALG_XFAIL_SET"]
        B["TORCHDYNAMO_XFAIL_SET"]
        C["FX_IMPORTER_XFAIL_SET"]
        D["FX_IMPORTER_STABLEHLO_XFAIL_SET"]
        E["LINALG_CRASHING_SET"]
        F["TORCHDYNAMO_CRASHING_SET"]
    end
    
    subgraph "Test Categories"
        G["Unsupported Operations"]
        H["Dynamic Shape Issues"]
        I["Type Conversion Problems"]
        J["Backend Limitations"]
        K["Import Path Failures"]
    end
    
    A --> G
    A --> H
    B --> I
    B --> K
    C --> G
    C --> J
    D --> H
    D --> J
    E --> I
    F --> K
```

**Expected Failure Management System**

The main categories of expected failures include:

- **Linalg Backend Issues**: Operations like `InterpolateDynamicModule_sizes_bilinear` fail due to unsupported `aten.upsample_[mode/dims].vec` operations
- **TorchDynamo Limitations**: Data-dependent operations and certain scalar conversions that TorchDynamo cannot trace
- **FX Importer Restrictions**: Complex operations requiring symbolic shape expressions or advanced mutation handling
- **Backend-Specific Failures**: Operations that work in one backend but not others due to implementation differences

Sources: [projects/pt1/e2e_testing/xfail_sets.py:18-44](), [projects/pt1/e2e_testing/xfail_sets.py:92-350]()

### Test Case Structure

Test cases follow a standardized pattern using decorators and annotations:

```mermaid
graph TD
    subgraph "Test Case Definition"
        A["torch.nn.Module"]
        B["@export decorator"]
        C["@annotate_args decorator"]
        D["forward method"]
    end
    
    subgraph "Registration System"
        E["@register_test_case"]
        F["module_factory"]
        G["TestUtils"]
    end
    
    subgraph "Execution Context"
        H["Input Generation"]
        I["Reference Computation"]
        J["Backend Compilation"]
        K["Result Validation"]
    end
    
    A --> B
    B --> C
    C --> D
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

**Test Case Registration and Execution Flow**

Sources: [projects/pt1/python/torch_mlir_e2e_test/test_suite/elementwise.py:22-40](), [projects/pt1/python/torch_mlir_e2e_test/test_suite/basic.py:40-60]()

## Test Execution Pipeline

### Frontend Import Testing

The system validates multiple import paths from PyTorch to the Torch dialect:

```mermaid
graph LR
    subgraph "Import Pathways"
        A["torch.export.ExportedProgram"]
        B["torch.fx.GraphModule"]
        C["TorchScript"]
        D["ONNX Models"]
    end
    
    subgraph "Import Infrastructure"
        E["FxImporter"]
        F["JIT IR Importer"]
        G["ONNX Importer"]
    end
    
    subgraph "Validation Points"
        H["Import Success"]
        I["Type Preservation"]
        J["Shape Inference"]
        K["Operation Mapping"]
    end
    
    A --> E
    B --> E
    C --> F
    D --> G
    E --> H
    F --> H
    G --> H
    H --> I
    I --> J
    J --> K
```

**Import Validation Architecture**

The testing validates that each import path correctly:
- Preserves PyTorch operation semantics
- Maintains tensor shapes and types
- Handles dynamic shapes appropriately
- Maps operations to correct Torch dialect ops

Sources: [projects/pt1/e2e_testing/xfail_sets.py:401-523](), [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/torch_ods_gen.py:271-292]()

### Backend Conversion Testing

Each backend conversion path has dedicated test validation:

```mermaid
graph TD
    subgraph "Torch Dialect Operations"
        A["Generated Torch Ops"]
        B["DecomposeComplexOps"]
        C["MaximizeValueSemantics"]
        D["LowerToBackendContract"]
    end
    
    subgraph "Backend Conversions"
        E["TorchToLinalg"]
        F["TorchToTosa"]
        G["TorchToStablehlo"]
        H["RefBackend"]
    end
    
    subgraph "Backend Contracts"
        I["Linalg-on-Tensors"]
        J["TOSA Operations"]
        K["StableHLO Operations"]
        L["RefBackend Runtime"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    E --> I
    F --> J
    G --> K
    H --> L
```

**Backend Conversion Validation Pipeline**

The system tests each conversion by:
- Ensuring all operations can be lowered to the target backend
- Validating numerical correctness against reference implementations
- Checking performance characteristics where applicable
- Verifying backend contract compliance

Sources: [lib/Dialect/Torch/Transforms/LowerToBackendContract.cpp:32-35](), [lib/Conversion/TorchToTosa/TorchToTosa.cpp:38-150]()

## Test Infrastructure Components

### Core Testing Utilities

The `torch_mlir_e2e_test` framework provides essential testing infrastructure:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| `TestUtils` | Random tensor generation, test data utilities | Framework modules |
| `@register_test_case` | Test registration and discovery | Test suite modules |
| `@annotate_args` | Type and shape annotation for test inputs | Individual test files |
| `@export` | Marks methods for compilation | Test module definitions |

### Abstract Interpretation Library

The testing system relies heavily on generated shape and dtype functions:

```mermaid
graph LR
    subgraph "Code Generation"
        A["abstract_interp_lib_gen.py"]
        B["torch_ods_gen.py"]
    end
    
    subgraph "Generated Artifacts"
        C["AbstractInterpLibrary.cpp"]
        D["GeneratedTorchOps.td"]
    end
    
    subgraph "Runtime Validation"
        E["Shape Functions"]
        F["Dtype Functions"]
        G["Type Inference"]
    end
    
    A --> C
    B --> D
    C --> E
    C --> F
    D --> G
```

**Abstract Interpretation Testing Pipeline**

The generated functions ensure that:
- Shape transformations are correctly computed
- Dtype promotions follow PyTorch rules
- Type inference handles edge cases properly

Sources: [projects/pt1/python/torch_mlir/jit_ir_importer/build_tools/abstract_interp_lib_gen.py:1-20](), [lib/Dialect/Torch/Transforms/AbstractInterpLibrary.cpp:15-25]()

## Backend-Specific Testing

### TOSA Backend Validation

TOSA backend testing focuses on verifying the conversion of Torch operations to TOSA's tensor operator set:

```mermaid
graph TD
    subgraph "TOSA Test Categories"
        A["ConvertAtenUnaryOp"]
        B["ConvertAtenBinaryOp"]
        C["ConvertAtenAddSubOp"]
        D["Quantization Support"]
    end
    
    subgraph "Validation Aspects"
        E["Operation Mapping"]
        F["Type Conversion"]
        G["Shape Broadcast"]
        H["Numerical Accuracy"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
```

**TOSA Backend Test Structure**

TOSA tests validate:
- Correct mapping from Torch operations to TOSA operations
- Proper handling of broadcasting and type conversions
- Support for both floating-point and quantized operations
- Compliance with TOSA specification requirements

Sources: [lib/Conversion/TorchToTosa/TorchToTosa.cpp:42-150](), [test/Conversion/TorchToTosa/basic.mlir:1-50]()

### Linalg Backend Validation

The Linalg backend tests ensure operations can be lowered to Linalg-on-tensors:

- **Decomposition Testing**: Verifies complex operations are properly decomposed
- **Value Semantics**: Ensures non-value tensors are converted to value tensors
- **Shape Analysis**: Validates dynamic shape handling throughout the pipeline
- **Operation Coverage**: Tests comprehensive operation support

Sources: [lib/Dialect/Torch/Transforms/DecomposeComplexOps.cpp:27-100](), [projects/pt1/e2e_testing/xfail_sets.py:18-44]()

## Test Result Analysis

The testing system provides detailed feedback on:

- **Pass/Fail Status**: Clear indication of which tests pass or fail for each backend
- **Performance Metrics**: Compilation time and runtime performance data
- **Coverage Analysis**: Understanding of which operations and code paths are tested
- **Regression Detection**: Identification of newly failing tests in CI/CD

The expected failure sets allow the project to maintain comprehensive test coverage while providing transparency about known limitations and work-in-progress areas.

Sources: [projects/pt1/e2e_testing/xfail_sets.py:13-16](), [test/Conversion/TorchToTosa/torch-backend-to-tosa-backend-pipeline.mlir:1-30]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build/action.yml](.github/actions/setup-build/action.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [build-requirements.txt](build-requirements.txt)
- [build_tools/build_libtorch.sh](build_tools/build_libtorch.sh)
- [build_tools/build_python_wheels.sh](build_tools/build_python_wheels.sh)
- [build_tools/ci/install_python_deps.sh](build_tools/ci/install_python_deps.sh)
- [build_tools/python_deploy/.gitignore](build_tools/python_deploy/.gitignore)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_upload_m1_snapshot.sh](build_tools/python_deploy/build_upload_m1_snapshot.sh)
- [build_tools/python_deploy/build_windows.ps1](build_tools/python_deploy/build_windows.ps1)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/update_abstract_interp_lib.sh](build_tools/update_abstract_interp_lib.sh)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [whl-requirements.txt](whl-requirements.txt)

</details>



This document covers the build system, packaging infrastructure, and deployment workflows for torch-mlir. It explains how to build the project from source, generate Python packages, and how the CI/CD pipelines automate testing and releases.

For information about configuring the Python environment and running tests, see [Development Guide](#7). For details on specific test suites, see [End-to-End Testing](#5).

## Build System Overview

Torch-mlir uses **CMake** as its primary build system with optional **Bazel** support. The build can be configured in two main modes: **in-tree** (building LLVM/MLIR alongside torch-mlir) or **out-of-tree** (using pre-built LLVM/MLIR).

### Build Mode Selection

The build system automatically detects whether to use in-tree or out-of-tree mode based on the source directory structure:

```mermaid
graph TD
    Start["Build Configuration"]
    CheckMode{"CMAKE_SOURCE_DIR ==<br/>CMAKE_CURRENT_SOURCE_DIR<br/>OR TORCH_MLIR_OUT_OF_TREE_BUILD"}
    InTree["In-Tree Build<br/>Build LLVM + torch-mlir together"]
    OutOfTree["Out-of-Tree Build<br/>Use pre-built LLVM/MLIR"]
    
    FindMLIR["find_package(MLIR REQUIRED CONFIG)"]
    ConfigLLVM["Configure LLVM_ENABLE_PROJECTS=mlir<br/>LLVM_EXTERNAL_PROJECTS=torch-mlir"]
    
    Start --> CheckMode
    CheckMode -->|"Yes (standalone)"| OutOfTree
    CheckMode -->|"No (LLVM subdirectory)"| InTree
    
    OutOfTree --> FindMLIR
    InTree --> ConfigLLVM
```

Sources: [CMakeLists.txt:98-148]()

### Key Build Options

The following CMake options control the build configuration:

| Option | Default | Description |
|--------|---------|-------------|
| `TORCH_MLIR_USE_INSTALLED_PYTORCH` | `ON` | Use PyTorch from Python environment vs build from source |
| `TORCH_MLIR_ENABLE_REFBACKEND` | `ON` | Enable reference backend |
| `TORCH_MLIR_ENABLE_STABLEHLO` | `ON` | Include StableHLO dialect support |
| `TORCH_MLIR_ENABLE_TOSA` | `ON` | Include TOSA dialect support |
| `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS` | `OFF` | Enable PyTorch native extensions (JIT IR importer) |
| `TORCH_MLIR_ENABLE_LTC` | `OFF` | Enable Lazy Tensor Core backend |
| `MLIR_ENABLE_BINDINGS_PYTHON` | varies | Enable Python bindings |

Sources: [CMakeLists.txt:34-78]()

### In-Tree Build Configuration

In-tree builds compile LLVM, MLIR, and torch-mlir together. The CMake configuration sets up torch-mlir as an LLVM external project:

```mermaid
graph LR
    LLVM["externals/llvm-project/llvm"]
    MLIRConfig["LLVM_ENABLE_PROJECTS=mlir"]
    TorchConfig["LLVM_EXTERNAL_PROJECTS=torch-mlir<br/>LLVM_EXTERNAL_TORCH_MLIR_SOURCE_DIR"]
    BuildDir["build/"]
    
    LLVM --> MLIRConfig
    MLIRConfig --> TorchConfig
    TorchConfig --> BuildDir
    
    BuildDir --> TorchOps["build/tools/torch-mlir/"]
    BuildDir --> PythonPkg["build/tools/torch-mlir/python_packages/torch_mlir/"]
```

The in-tree build is configured by the `build_in_tree()` function in the Linux package build script:

Sources: [build_tools/python_deploy/build_linux_packages.sh:214-251](), [CMakeLists.txt:138-148]()

### Out-of-Tree Build Configuration

Out-of-tree builds use pre-built LLVM/MLIR installations, which speeds up incremental builds:

```mermaid
graph TB
    PrebuiltLLVM["Pre-built LLVM/MLIR<br/>(llvm-build/)"]
    TorchMLIRSrc["torch-mlir source"]
    CMakeConfig["CMake Configure<br/>-DMLIR_DIR=.../cmake/mlir/<br/>-DLLVM_DIR=.../cmake/llvm/"]
    BuildOOT["build_oot/"]
    
    PrebuiltLLVM --> CMakeConfig
    TorchMLIRSrc --> CMakeConfig
    CMakeConfig --> BuildOOT
    
    BuildOOT --> Libs["libtorch-mlir libraries"]
    BuildOOT --> Tools["torch-mlir-opt tool"]
```

The out-of-tree build process first builds LLVM/MLIR separately if not available, then builds torch-mlir against it:

Sources: [build_tools/python_deploy/build_linux_packages.sh:362-418](), [CMakeLists.txt:98-136]()

## Python Package Generation

Torch-mlir generates Python packages using `setuptools` with custom CMake build integration. The package can be built in two variants:

### Package Variants

| Package Name | Description | Build Flag |
|--------------|-------------|------------|
| `torch-mlir` | MLIR bindings only | `TORCH_MLIR_ENABLE_ONLY_MLIR_PYTHON_BINDINGS=1` |
| `torch-mlir-ext` | Includes PyTorch extensions | `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS=ON` |

### setup.py Build Flow

```mermaid
graph TD
    SetupPy["setup.py"]
    CustomBuild["CustomBuild class"]
    CMakeBuild["CMakeBuild class"]
    
    SetupPy --> CustomBuild
    CustomBuild --> CMakeBuild
    
    CMakeBuild --> CheckBuildDir{"TORCH_MLIR_CMAKE_<br/>ALREADY_BUILT?"}
    CheckBuildDir -->|"No"| RunCMake["cmake_build()<br/>Run CMake configure + build"]
    CheckBuildDir -->|"Yes"| SkipCMake["Skip CMake"]
    
    RunCMake --> DetectMode{"LLVM_INSTALL_DIR<br/>set?"}
    DetectMode -->|"Yes"| OutOfTree["Out-of-tree config<br/>-DMLIR_DIR, -DLLVM_DIR"]
    DetectMode -->|"No"| InTree["In-tree config<br/>-DLLVM_ENABLE_PROJECTS=mlir<br/>-DLLVM_EXTERNAL_PROJECTS"]
    
    OutOfTree --> BuildTarget["cmake --build<br/>--target TorchMLIRPythonModules"]
    InTree --> BuildTarget
    SkipCMake --> CopyArtifacts
    BuildTarget --> CopyArtifacts["Copy python_packages/torch_mlir<br/>to build_lib/"]
    
    CopyArtifacts --> CopyOpt["Copy torch-mlir-opt<br/>to _mlir_libs/"]
```

Sources: [setup.py:92-213]()

### Python Package Structure

The Python package is organized by CMake declarations:

```mermaid
graph TB
    TorchMLIRPythonSources["TorchMLIRPythonSources<br/>(declared sources)"]
    TorchMLIRPythonExtensions["TorchMLIRPythonExtensions<br/>(C++ extensions)"]
    
    TorchMLIRPythonSources --> Dialects["Dialects<br/>dialects/torch/__init__.py"]
    TorchMLIRPythonSources --> Importers["Importers<br/>extras/fx_importer.py<br/>extras/onnx_importer.py"]
    TorchMLIRPythonSources --> PublicAPI["PublicAPI<br/>compiler_utils.py<br/>fx.py"]
    TorchMLIRPythonSources --> Tools["Tools<br/>tools/import_onnx<br/>tools/opt"]
    
    TorchMLIRPythonExtensions --> MainExt["_torchMlir extension<br/>TorchMLIRModule.cpp<br/>Links TorchMLIRCAPI"]
    
    TorchMLIRPythonSources --> Aggregate["TorchMLIRAggregateCAPI"]
    TorchMLIRPythonExtensions --> Aggregate
    
    Aggregate --> Output["python_packages/torch_mlir/<br/>torch_mlir/_mlir_libs/"]
```

Sources: [python/CMakeLists.txt:18-126]()

## Docker-Based Linux Builds

Linux package builds use Docker containers to ensure compatibility with manylinux specifications and to support multiple Python versions.

### Docker Build Architecture

```mermaid
graph TB
    Script["build_linux_packages.sh"]
    
    HostCheck{"Running in<br/>Docker?"}
    Script --> HostCheck
    
    HostCheck -->|"No (__MANYLINUX_BUILD_<br/>WHEELS_IN_DOCKER unset)"| SelectDocker
    HostCheck -->|"Yes"| RunInDocker["run_in_docker()"]
    
    SelectDocker["Select Docker Image"]
    SelectDocker --> CheckPackage{"Package Type"}
    
    CheckPackage -->|"torch-mlir<br/>torch-mlir-ext"| ReleaseImage["TM_RELEASE_DOCKER_IMAGE<br/>quay.io/pypa/manylinux_2_28_{arch}"]
    CheckPackage -->|"in-tree<br/>out-of-tree"| CIImage["TM_CI_DOCKER_IMAGE<br/>powderluv/torch-mlir-ci:latest"]
    
    ReleaseImage --> LaunchDocker["docker run<br/>Mount: torch-mlir source<br/>Mount: wheelhouse output<br/>Env: TM_PYTHON_VERSIONS"]
    CIImage --> LaunchDocker
    
    LaunchDocker --> RunInDocker
    
    RunInDocker --> LoopPython["For each Python version"]
    LoopPython --> LoopPackage["For each package"]
    
    LoopPackage --> BuildChoice{"Package"}
    BuildChoice -->|"torch-mlir-ext"| BuildExt["build_torch_mlir_ext()<br/>pip wheel with PyTorch"]
    BuildChoice -->|"torch-mlir"| BuildCore["build_torch_mlir()<br/>pip wheel MLIR only"]
    BuildChoice -->|"out-of-tree"| BuildOOT["build_out_of_tree()<br/>CMake out-of-tree"]
    BuildChoice -->|"in-tree"| BuildIT["build_in_tree()<br/>CMake in-tree"]
    
    BuildExt --> AuditWheel["run_audit_wheel()<br/>auditwheel repair"]
    BuildCore --> AuditWheel
    BuildOOT --> TestOOT["test_out_of_tree()"]
    BuildIT --> TestIT["test_in_tree()"]
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:77-211]()

### Environment Variables

The Docker build script supports extensive configuration via environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `TM_PYTHON_VERSIONS` | `cp310-cp310 cp311-cp311 cp312-cp312` | Python versions to build for |
| `TM_PACKAGES` | `torch-mlir torch-mlir-ext` | Packages to build |
| `TM_OUTPUT_DIR` | `wheelhouse/` | Output directory for wheels |
| `TM_USE_PYTORCH_BINARY` | `ON` | Use binary PyTorch vs build from source |
| `TM_SKIP_TESTS` | `OFF` | Skip running tests |
| `TM_TORCH_VERSION` | `nightly` | Use nightly or stable PyTorch |
| `TORCH_MLIR_PYTHON_PACKAGE_VERSION` | `0.0.1` | Version string for package |

Sources: [build_tools/python_deploy/build_linux_packages.sh:49-64]()

## PyTorch Dependency Management

Torch-mlir can either use pre-built PyTorch binaries or build PyTorch from source.

### PyTorch Build from Source

The `build_libtorch.sh` script handles building PyTorch from a specific commit:

```mermaid
graph TD
    BuildLibTorch["build_libtorch.sh"]
    
    CheckRebuild{"TM_PYTORCH_INSTALL_<br/>WITHOUT_REBUILD?"}
    BuildLibTorch --> CheckRebuild
    
    CheckRebuild -->|"false or<br/>no wheel exists"| Checkout["checkout_pytorch()<br/>Clone from TORCH_MLIR_SRC_PYTORCH_REPO<br/>Fetch TORCH_MLIR_SRC_PYTORCH_BRANCH"]
    CheckRebuild -->|"true and<br/>wheel exists"| SkipBuild["Skip to install"]
    
    Checkout --> InstallReqs["install_requirements()<br/>pip install -r requirements.txt"]
    InstallReqs --> BuildPT["build_pytorch()<br/>python setup.py bdist_wheel"]
    
    BuildPT --> ConfigPT["Configure PyTorch Build<br/>BUILD_SHARED_LIBS=ON<br/>USE_CUDA=OFF<br/>USE_DISTRIBUTED=OFF<br/>...30+ options"]
    
    ConfigPT --> Package["package_pytorch()<br/>Copy lib/, include/, share/<br/>to libtorch/"]
    
    Package --> Install["install_pytorch()<br/>pip install wheel"]
    SkipBuild --> Install
```

Key build flags for PyTorch:

Sources: [build_tools/build_libtorch.sh:69-169]()

### Binary PyTorch Usage

When `TORCH_MLIR_USE_INSTALLED_PYTORCH=ON`, the build system uses PyTorch from the Python environment:

```mermaid
graph LR
    CMake["CMake Configure"]
    CheckFlag{"TORCH_MLIR_USE_<br/>INSTALLED_PYTORCH"}
    
    CMake --> CheckFlag
    CheckFlag -->|"ON"| FindPython["Find Python3_EXECUTABLE"]
    CheckFlag -->|"OFF"| BuildFromSrc["Build from source<br/>TORCH_MLIR_SRC_PYTORCH_REPO<br/>TORCH_MLIR_SRC_PYTORCH_BRANCH"]
    
    FindPython --> ImportTorch["Import torch module<br/>Use installed libraries"]
```

Sources: [CMakeLists.txt:35](), [build_tools/python_deploy/build_linux_packages.sh:242]()

## CI/CD Workflows

### RollPyTorch Workflow

The RollPyTorch workflow runs daily to keep torch-mlir synchronized with PyTorch nightlies:

```mermaid
graph TD
    Trigger["Daily Schedule (13:00 UTC)<br/>or Manual Dispatch"]
    
    Trigger --> Checkout["Checkout torch-mlir<br/>with submodules"]
    Checkout --> GetVersion["Determine Nightly Version<br/>1. Download latest torchvision<br/>2. Extract torch version<br/>3. Extract commit hash"]
    
    GetVersion --> CheckHash{"Commit hash<br/>changed?"}
    
    CheckHash -->|"No"| End["Skip build"]
    CheckHash -->|"Yes"| UpdateFiles["Update Files<br/>pytorch-requirements.txt<br/>pytorch-hash.txt<br/>torchvision-requirements.txt"]
    
    UpdateFiles --> BuildTest["Build and Test (out-of-tree)<br/>TM_UPDATE_ODS_AND_ABSTRACT_INTERP_LIB=ON"]
    
    BuildTest --> Success{"Build<br/>Successful?"}
    
    Success -->|"No"| PostIssue["Post failure comment<br/>to Issue #1690"]
    Success -->|"Yes"| UpdateCache["Update PyTorch Build Cache<br/>Cache key: pytorch-{hash}"]
    
    UpdateCache --> CommitChanges["Commit Changes<br/>user: Roll PyTorch Action"]
    
    CommitChanges --> CreatePR["Create Pull Request<br/>branch: rollpytorch<br/>title: update PyTorch version"]
```

Sources: [.github/workflows/RollPyTorch.yml:1-147]()

### Release Build Workflow

The release workflow builds wheels for multiple platforms:

```mermaid
graph TB
    Trigger["Manual Dispatch<br/>Inputs: release_id, python_package_version"]
    
    Trigger --> Linux["build_linux (Manylinux x86_64)<br/>Matrix: torch-mlir<br/>Python: cp38, cp311"]
    Trigger --> LinuxARM["build_linux_arm64<br/>Matrix: torch-mlir<br/>Python: cp311"]
    Trigger --> MacOS["build_macos<br/>Matrix: torch-mlir<br/>Python: 3.11"]
    Trigger --> Windows["build_windows<br/>Matrix: torch-mlir"]
    
    Linux --> BuildLinux["Build Steps<br/>1. Checkout with submodules<br/>2. Set TORCH_MLIR_PYTHON_PACKAGE_VERSION<br/>3. Run build_linux_packages.sh<br/>4. Store wheels in wheelhouse/"]
    LinuxARM --> BuildLinuxARM["Build Steps (ARM)<br/>TORCH_MLIR_ENABLE_LTC=0"]
    MacOS --> BuildMacOS["Build Steps<br/>1. Install deps (install_macos_deps.sh)<br/>2. Run build_macos_packages.sh<br/>3. Build universal (x86_64;arm64)"]
    Windows --> BuildWindows["Build Steps<br/>1. Setup MSVC<br/>2. Run build_windows.ps1"]
    
    BuildLinux --> UploadAssets["Upload Release Assets<br/>if release_id provided"]
    BuildLinuxARM --> UploadAssets
    BuildMacOS --> UploadAssets
    BuildWindows --> UploadAssets
    
    UploadAssets --> PublishRelease["Publish Release<br/>Make visible to pip"]
    
    PublishRelease --> CollectWheels["Collect wheels artifact<br/>from all jobs"]
    
    CollectWheels --> PublishJob["publish_releases job<br/>Invoke 'Publish releases page'"]
```

Sources: [.github/workflows/buildRelease.yml:1-310]()

### Continuous Integration

The CI workflow runs on every PR and push to main:

```mermaid
graph TD
    Trigger["PR or Push to main"]
    
    Trigger --> Matrix["Strategy Matrix<br/>torch-version: [nightly, stable]"]
    
    Matrix --> Setup["Setup Steps<br/>1. Checkout with submodules<br/>2. Enable cache (ccache)<br/>3. Setup Python"]
    
    Setup --> InstallDeps["Install Python Dependencies<br/>install_python_deps.sh {torch-version}"]
    
    InstallDeps --> Build["Build Project<br/>build_posix.sh<br/>Uses cache_dir for artifacts"]
    
    Build --> SaveCache["Save Cache<br/>key: build-test-cpp-asserts-manylinux-{version}-v2-{sha}"]
    
    SaveCache --> Test["Integration Tests<br/>test_posix.sh {torch-version}"]
    
    Test --> CheckSources{"torch-version<br/>== nightly?"}
    
    CheckSources -->|"Yes"| VerifyGenerated["Check Generated Sources<br/>check_generated_sources.sh<br/>Verify ODS and abstract interp lib up-to-date"]
    CheckSources -->|"No"| End["Complete"]
    VerifyGenerated --> End
```

Sources: [.github/workflows/ci.yml:1-83]()

## macOS Build Process

macOS builds require special handling for universal binaries and deployment targets:

```mermaid
graph TD
    Script["build_macos_packages.sh"]
    
    SetEnv["Set Environment<br/>MACOSX_DEPLOYMENT_TARGET=11.1<br/>CMAKE_OSX_ARCHITECTURES=arm64;x86_64<br/>TORCH_MLIR_ENABLE_LTC=0"]
    
    Script --> SetEnv
    SetEnv --> LoopPackage["For each package<br/>(torch-mlir, torch-mlir-ext)"]
    
    LoopPackage --> LoopPython["For each Python version<br/>(3.9, 3.10, 3.11)"]
    
    LoopPython --> CheckPython{"Python exists at<br/>/Library/Frameworks/<br/>Python.framework/?"}
    
    CheckPython -->|"No"| Skip["Skip version"]
    CheckPython -->|"Yes"| CleanWheels["clean_wheels()<br/>rm build/ and old .whl"]
    
    CleanWheels --> BuildType{"Package Type"}
    
    BuildType -->|"torch-mlir-ext"| BuildExt["build_torch_mlir_ext()<br/>1. Create venv<br/>2. Install pytorch-requirements.txt<br/>3. pip wheel with CMake"]
    BuildType -->|"torch-mlir"| BuildCore["build_torch_mlir()<br/>1. Create venv<br/>2. Install build-requirements.txt<br/>3. pip wheel MLIR only"]
    
    BuildExt --> Audit["run_audit_wheel()<br/>1. Create test venv<br/>2. Install wheel<br/>3. delocate-wheel (bundle deps)"]
    BuildCore --> Audit
```

Python installation is handled by `install_macos_deps.sh`, which downloads official Python.org installers:

Sources: [build_tools/python_deploy/build_macos_packages.sh:42-144](), [build_tools/python_deploy/install_macos_deps.sh:21-62]()

## Bazel Build Support

Torch-mlir provides Bazel support as an alternative build system:

```mermaid
graph TB
    Dockerfile["utils/bazel/docker/Dockerfile"]
    
    Dockerfile --> BuildImage["docker build torch-mlir:ci"]
    
    BuildImage --> Lint["Run buildifier (Bazel lint)<br/>bazel run @torch-mlir//:buildifier"]
    
    Lint --> Build["Build torch-mlir-opt<br/>bazel build @torch-mlir//:torch-mlir-opt"]
    
    Build --> Test["Run lit tests<br/>bazel test @torch-mlir//test/..."]
    
    Test --> Cache["Cache Management<br/>~/.cache/bazel<br/>Shared between runs"]
```

The Bazel workflow runs on pushes to main and uses Docker for isolation:

Sources: [.github/workflows/bazelBuildAndTest.yml:1-115]()

## Build Artifacts

### Output Locations

The build system produces several types of artifacts:

| Artifact | In-Tree Location | Out-of-Tree Location |
|----------|------------------|---------------------|
| `torch-mlir-opt` | `build/bin/torch-mlir-opt` | `build_oot/bin/torch-mlir-opt` |
| Python package | `build/tools/torch-mlir/python_packages/torch_mlir/` | `build_oot/python_packages/torch_mlir/` |
| C++ libraries | `build/lib/` | `build_oot/lib/` |
| Headers | `build/include/` | `build_oot/include/` |

### Wheel Naming Convention

Built wheels follow the Python packaging naming convention:

```
{package}-{version}-{python_tag}-{abi_tag}-{platform_tag}.whl

Examples:
torch_mlir-0.0.1-cp311-cp311-linux_x86_64.whl
torch_mlir-0.0.1-cp311-cp311-manylinux_2_28_x86_64.whl  (after auditwheel)
torch_mlir-20220330.357-cp310-cp310-macosx_11_0_universal2.whl
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:463-469]()

## Snapshot Release Process

Snapshot releases are automated via the `releaseSnapshotPackage.yml` workflow:

```mermaid
graph TD
    Manual["Manual Dispatch<br/>or Scheduled (commented out)"]
    
    Manual --> ComputeVersion["Compute Version<br/>format: YYYYMMDD.{run_number}<br/>tag: snapshot-{version}"]
    
    ComputeVersion --> CreateTag["Create and Push Tag<br/>git tag snapshot-{version}<br/>git push tags"]
    
    CreateTag --> CreateRelease["Create Draft Release<br/>ncipollo/release-action<br/>Returns: release_id"]
    
    CreateRelease --> InvokeBuildTest["Invoke 'Build and Test'<br/>workflow_dispatch<br/>ref: snapshot tag"]
    
    CreateRelease --> InvokeReleaseBuild["Invoke 'Release Build'<br/>workflow_dispatch<br/>ref: snapshot tag<br/>inputs: release_id, package_version"]
    
    InvokeBuildTest --> BuildsComplete["Builds complete<br/>(separate workflow)"]
    InvokeReleaseBuild --> BuildsComplete
    
    BuildsComplete --> UploadAssets["Wheels uploaded to release<br/>(by Release Build workflow)"]
```

Sources: [.github/workflows/releaseSnapshotPackage.yml:1-73]()

## Version Management

Version numbers are managed through several mechanisms:

### Package Version File

The `torch_mlir_package_version` file (created during builds) sets the Python package version:

```bash
TORCH_MLIR_PYTHON_PACKAGE_VERSION=0.0.1
```

This is read by build scripts:

Sources: [build_tools/python_deploy/build_linux_packages.sh:63-65](), [.github/workflows/buildRelease.yml:42-43]()

### PyTorch Version Tracking

PyTorch versions are tracked in multiple files:

| File | Purpose |
|------|---------|
| `pytorch-requirements.txt` | Specifies nightly PyTorch version and index |
| `pytorch-hash.txt` | Contains PyTorch commit hash |
| `torchvision-requirements.txt` | Specifies torchvision version |

These files are automatically updated by the RollPyTorch workflow:

Sources: [.github/workflows/RollPyTorch.yml:47-84]()

## Build Optimization

### Compiler Caching

All build workflows use ccache to speed up compilation:

```mermaid
graph LR
    CMakeVars["CMake Variables<br/>CMAKE_C_COMPILER_LAUNCHER=ccache<br/>CMAKE_CXX_COMPILER_LAUNCHER=ccache"]
    
    GHAction["GitHub Actions<br/>hendrikmuhs/ccache-action"]
    
    DockerVol["Docker Volume Mount<br/>-e CCACHE_DIR=/path/.ccache"]
    
    CMakeVars --> Cache["Cached Object Files"]
    GHAction --> Cache
    DockerVol --> Cache
    
    Cache --> FasterBuilds["Faster Incremental Builds"]
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:234-235](), [.github/workflows/ci.yml:44-48]()

### Multi-Stage Caching

The CI workflow employs multi-stage caching:

1. **Build artifact cache**: Stores compiled objects and libraries
   - Key: `build-test-cpp-asserts-manylinux-{torch-version}-v2-{sha}`
   - Restored from: `build-test-cpp-asserts-manylinux-{torch-version}-v2-`

2. **PyTorch build cache**: Stores built PyTorch wheels (RollPyTorch)
   - Key: `{os}-pytorch-{hash}`

3. **ccache**: Stores compiler cache
   - Key: `{job}-{torch-version}`

Sources: [.github/workflows/ci.yml:36-42](), [.github/workflows/RollPyTorch.yml:111-117]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build/action.yml](.github/actions/setup-build/action.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [build-requirements.txt](build-requirements.txt)
- [build_tools/build_libtorch.sh](build_tools/build_libtorch.sh)
- [build_tools/build_python_wheels.sh](build_tools/build_python_wheels.sh)
- [build_tools/ci/install_python_deps.sh](build_tools/ci/install_python_deps.sh)
- [build_tools/python_deploy/.gitignore](build_tools/python_deploy/.gitignore)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_upload_m1_snapshot.sh](build_tools/python_deploy/build_upload_m1_snapshot.sh)
- [build_tools/python_deploy/build_windows.ps1](build_tools/python_deploy/build_windows.ps1)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/update_abstract_interp_lib.sh](build_tools/update_abstract_interp_lib.sh)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [utils/bazel/.bazelrc](utils/bazel/.bazelrc)
- [utils/bazel/BUILD.bazel](utils/bazel/BUILD.bazel)
- [utils/bazel/WORKSPACE.bazel](utils/bazel/WORKSPACE.bazel)
- [utils/bazel/configure.bzl](utils/bazel/configure.bzl)
- [utils/bazel/docker/Dockerfile](utils/bazel/docker/Dockerfile)
- [utils/bazel/docker/run_docker.sh](utils/bazel/docker/run_docker.sh)
- [utils/bazel/overlay_directories.py](utils/bazel/overlay_directories.py)
- [utils/bazel/torch-mlir-overlay/.bazelignore](utils/bazel/torch-mlir-overlay/.bazelignore)
- [utils/bazel/torch-mlir-overlay/BUILD.bazel](utils/bazel/torch-mlir-overlay/BUILD.bazel)
- [utils/bazel/torch-mlir-overlay/test/BUILD.bazel](utils/bazel/torch-mlir-overlay/test/BUILD.bazel)
- [utils/bazel/torch-mlir-overlay/test/Conversion/BUILD.bazel](utils/bazel/torch-mlir-overlay/test/Conversion/BUILD.bazel)
- [utils/bazel/torch-mlir-overlay/test/Dialect/BUILD.bazel](utils/bazel/torch-mlir-overlay/test/Dialect/BUILD.bazel)
- [utils/bazel/torch-mlir-overlay/test/RefBackend/BUILD.bazel](utils/bazel/torch-mlir-overlay/test/RefBackend/BUILD.bazel)
- [whl-requirements.txt](whl-requirements.txt)

</details>



This page documents the build infrastructure for torch-mlir: the CMake build system (primary), the Bazel build alternative, Python wheel packaging via `setup.py`, and platform-specific packaging scripts. For information about CI/CD workflows and automated PyTorch dependency updates, see [CI/CD and PyTorch Dependencies](#6.2). For the developer workflow (configuring a local build, running tests), see [Development Guide](#7).

---

## Overview of Build Paths

torch-mlir supports three distinct build configurations, each serving a different use case.

**Build Mode Summary**

| Mode | Entry Point | LLVM Source | Python Bindings | Primary Use |
|---|---|---|---|---|
| In-tree | `externals/llvm-project/llvm` as CMake source | Bundled submodule | Yes | CI, full feature testing |
| Out-of-tree | `CMakeLists.txt` as CMake source | Pre-built LLVM install | Optional | Development iteration |
| Wheel | `setup.py` → CMake | Bundled or installed | Yes | PyPI packaging |

**Build mode decision diagram:**

```mermaid
flowchart TD
    A["Start: How to build?"]
    A --> B["Wheel packaging?"]
    B -->|"Yes"| C["setup.py\n(build_tools/python_deploy/*.sh)"]
    B -->|"No"| D["CMake directly"]
    D --> E["LLVM pre-built available?"]
    E -->|"Yes (-DMLIR_DIR / -DLLVM_DIR)"| F["Out-of-tree\nCMakeLists.txt as source root\nTORCH_MLIR_OUT_OF_TREE_BUILD=ON"]
    E -->|"No"| G["In-tree\nexternals/llvm-project/llvm as source root\n-DLLVM_EXTERNAL_PROJECTS=torch-mlir"]
    C --> H["Invokes CMake internally\nvia CMakeBuild.cmake_build"]
```

Sources: [CMakeLists.txt:98-148](), [build_tools/python_deploy/build_linux_packages.sh:214-250](), [build_tools/python_deploy/build_linux_packages.sh:362-418](), [setup.py:108-163]()

---

## CMake Build System

### Top-Level `CMakeLists.txt`

The root [CMakeLists.txt]() configures the entire project. Its first responsibility is to detect whether it is being built in-tree (as an `LLVM_EXTERNAL_PROJECTS` target) or out-of-tree (as a standalone project against a pre-built MLIR install).

**In-tree detection logic** ([CMakeLists.txt:98-148]()):

```
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR OR TORCH_MLIR_OUT_OF_TREE_BUILD)
  # Out-of-tree: uses find_package(MLIR REQUIRED CONFIG)
  # Requires -DMLIR_DIR and -DLLVM_DIR to point at installed cmake files
else()
  # In-tree: LLVM_MAIN_SRC_DIR and MLIR_ paths inherited from parent
endif()
```

After MLIR/LLVM setup, the root file adds these subdirectories in order:

```mermaid
flowchart LR
    R["CMakeLists.txt"]
    R --> INC["add_subdirectory(include)"]
    R --> LIB["add_subdirectory(lib)"]
    R --> TOOLS["add_subdirectory(tools)"]
    R --> TEST["add_subdirectory(test)"]
    R --> PROJ["add_subdirectory(projects)"]
    R --> PY["add_subdirectory(python)\nif MLIR_ENABLE_BINDINGS_PYTHON"]
    R --> SHO["add_subdirectory(externals/stablehlo)\nif TORCH_MLIR_ENABLE_STABLEHLO\nAND NOT TORCH_MLIR_USE_EXTERNAL_STABLEHLO"]
```

Sources: [CMakeLists.txt:196-281]()

### CMake Options Reference

The following options are defined in [CMakeLists.txt:34-88]() and control which subsystems are compiled:

| Option | Default | Effect |
|---|---|---|
| `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS` | `OFF` | Gate for all features requiring PyTorch C++ native extensions |
| `TORCH_MLIR_ENABLE_JIT_IR_IMPORTER` | depends | Enables JIT IR Importer; requires `PYTORCH_EXTENSIONS` |
| `TORCH_MLIR_ENABLE_LTC` | depends | Enables Lazy Tensor Core backend; requires `PYTORCH_EXTENSIONS` |
| `TORCH_MLIR_USE_INSTALLED_PYTORCH` | `ON` | Use PyTorch from current Python env; `OFF` builds from source |
| `TORCH_MLIR_ENABLE_REFBACKEND` | `ON` | Includes the reference backend; defines `-DTORCH_MLIR_ENABLE_REFBACKEND` |
| `TORCH_MLIR_ENABLE_STABLEHLO` | `ON` | Includes StableHLO dialect; defines `-DTORCH_MLIR_ENABLE_STABLEHLO` |
| `TORCH_MLIR_ENABLE_TOSA` | `ON` | Includes TOSA support; defines `-DTORCH_MLIR_ENABLE_TOSA` |
| `TORCH_MLIR_USE_EXTERNAL_STABLEHLO` | `OFF` | Use StableHLO from a parent project instead of `externals/stablehlo` |
| `TORCH_MLIR_OUT_OF_TREE_BUILD` | `OFF` | Forces out-of-tree logic even if `CMAKE_SOURCE_DIR` matches |
| `TORCH_MLIR_ENABLE_ONNX_C_IMPORTER` | `OFF` | Enables the ONNX C importer |
| `TORCH_MLIR_ENABLE_WERROR_FLAG` | `OFF` | Enables `-Werror` on supported directories |
| `MLIR_ENABLE_BINDINGS_PYTHON` | `OFF` (in-tree) | Enables Python binding generation |

`TORCH_MLIR_ENABLE_JIT_IR_IMPORTER` and `TORCH_MLIR_ENABLE_LTC` use `cmake_dependent_option`, so they are automatically `OFF` if `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS` is `OFF` ([CMakeLists.txt:77-78]()).

### Python Bindings in CMake

The `python/CMakeLists.txt` configures the Python package using MLIR's `AddMLIRPython` infrastructure. The key targets are:

| CMake Target | Description |
|---|---|
| `TorchMLIRPythonModules` | Top-level Python package assembly target |
| `TorchMLIRAggregateCAPI` | Aggregated C API shared library |
| `TorchMLIRPythonExtensions.Main` | The `_torchMlir` native extension module |
| `TorchMLIRJITIRImporterPybind` | JIT IR Importer pybind extension (conditional) |

The Python package is assembled in `${TORCH_MLIR_PYTHON_PACKAGES_DIR}/torch_mlir/` ([python/CMakeLists.txt:8-128]()).

Sources: [python/CMakeLists.txt]()

### In-Tree Build Command

```
cmake -GNinja -B build \
  -DLLVM_ENABLE_PROJECTS=mlir \
  -DLLVM_EXTERNAL_PROJECTS="torch-mlir" \
  -DLLVM_EXTERNAL_TORCH_MLIR_SOURCE_DIR=/path/to/torch-mlir \
  -DLLVM_TARGETS_TO_BUILD=host \
  -DMLIR_ENABLE_BINDINGS_PYTHON=ON \
  -DTORCH_MLIR_USE_INSTALLED_PYTORCH=ON \
  externals/llvm-project/llvm

cmake --build build --target tools/torch-mlir/all
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:226-250]()

### Out-of-Tree Build Command

First build LLVM separately:

```
cmake -GNinja -B llvm-build \
  -DLLVM_ENABLE_PROJECTS=mlir \
  -DLLVM_TARGETS_TO_BUILD=host \
  -DMLIR_ENABLE_BINDINGS_PYTHON=ON \
  externals/llvm-project/llvm

cmake --build llvm-build
```

Then build torch-mlir against it:

```
cmake -GNinja -B build_oot \
  -DLLVM_DIR=llvm-build/lib/cmake/llvm/ \
  -DMLIR_DIR=llvm-build/lib/cmake/mlir/ \
  -DTORCH_MLIR_USE_INSTALLED_PYTORCH=ON \
  /path/to/torch-mlir

cmake --build build_oot
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:374-416]()

---

## Python Wheel Packaging

### `setup.py`

[setup.py]() drives the creation of installable Python wheels. It wraps CMake via custom `setuptools` command classes:

**Key custom classes in `setup.py`:**

| Class | Extends | Role |
|---|---|---|
| `CustomBuild` | `distutils.command.build.build` | Overrides build directory to `setup_build/` to avoid CMake's `build/` |
| `CMakeBuild` | `setuptools.command.build_py.build_py` | Runs CMake configure + build, copies result to wheel staging area |
| `CMakeExtension` | `setuptools.Extension` | Placeholder extension that triggers the CMake build |
| `NoopBuildExtension` | `build_ext` | Suppresses the default extension build (CMake handles it) |

**Environment variables that control `setup.py`:**

| Variable | Default | Effect |
|---|---|---|
| `TORCH_MLIR_PYTHON_PACKAGE_VERSION` | `0.0.1` | Sets the package version string |
| `TORCH_MLIR_ENABLE_LTC` | `True` | Enables/disables LTC backend in the wheel build |
| `TORCH_MLIR_ENABLE_ONLY_MLIR_PYTHON_BINDINGS` | `True` | If true, builds `torch-mlir` package; if false, builds `torch-mlir-ext` with PyTorch native extensions |
| `LLVM_INSTALL_DIR` | None | Point to a pre-built LLVM; triggers out-of-tree build |
| `CMAKE_BUILD_TYPE` | `Release` | CMake build type |
| `TORCH_MLIR_CMAKE_BUILD_DIR` | auto | Override the CMake build directory |
| `TORCH_MLIR_CMAKE_ALREADY_BUILT` | `False` | Skip CMake invocation; just copy artifacts |
| `MAX_JOBS` | cpu count | Parallel compile jobs |
| `CMAKE_GENERATOR` | system default | e.g. `Ninja` |

**Two package names depending on build mode** ([setup.py:239-255]()):

- `torch-mlir`: Pure MLIR Python bindings, no PyTorch native extensions (`TORCH_MLIR_ENABLE_ONLY_MLIR_PYTHON_BINDINGS=1`)
- `torch-mlir-ext`: Full package including PyTorch native extensions (JIT IR Importer), depends on a matching `torch` version

**`CMakeBuild.cmake_build` sets these CMake flags** ([setup.py:111-141]()):

```mermaid
flowchart TD
    CB["CMakeBuild.cmake_build"]
    CB --> F1["-DMLIR_ENABLE_BINDINGS_PYTHON=ON"]
    CB --> F2["-DTORCH_MLIR_ENABLE_LTC=ON/OFF"]
    CB --> F3["-DTORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS=ON/OFF"]
    CB --> F4["Target: TorchMLIRPythonModules"]
    CB --> LLVM{"LLVM_INSTALL_DIR set?"}
    LLVM -->|"Yes"| OOT["-DMLIR_DIR\n-DLLVM_DIR\nSource: SRC_DIR"]
    LLVM -->|"No"| IT["-DLLVM_ENABLE_PROJECTS=mlir\n-DLLVM_EXTERNAL_PROJECTS=torch-mlir\nSource: externals/llvm-project/llvm"]
```

Sources: [setup.py:70-288](), [pyproject.toml]()

---

## Bazel Build

Bazel is an alternative build system, living entirely under `utils/bazel/`. It is used primarily for testing core dialect compilation without the PyTorch dependency chain. Python bindings and PyTorch extensions are not currently built via Bazel.

### Workspace Structure

```mermaid
flowchart TD
    WS["utils/bazel/WORKSPACE.bazel"]
    WS --> LL["new_local_repository: llvm-raw\n→ externals/llvm-project"]
    WS --> SH["local_repository: stablehlo\n→ externals/stablehlo"]
    WS --> TM["new_local_repository: torch-mlir-raw\n→ repo root"]
    WS --> CFG["torch_mlir_configure(name=torch-mlir)\nvia utils/bazel/configure.bzl"]
    CFG --> OV["overlay_directories.py\n(merges source + overlay)"]
    OV --> OVD["utils/bazel/torch-mlir-overlay/\n(BUILD.bazel files, .bazelignore)"]
```

Sources: [utils/bazel/WORKSPACE.bazel](), [utils/bazel/configure.bzl]()

### The Overlay Mechanism

The core challenge in the Bazel build is that the torch-mlir source tree does not contain Bazel `BUILD.bazel` files (it uses CMake). The overlay mechanism solves this:

1. `torch_mlir_configure` is a repository rule in [utils/bazel/configure.bzl]() that calls `_overlay_directories`.
2. `_overlay_directories` runs [utils/bazel/overlay_directories.py](), which creates a virtual merged view of the torch-mlir source tree plus the `utils/bazel/torch-mlir-overlay/` directory.
3. The overlay directory provides `BUILD.bazel` files for each component. Files in the overlay shadow files in the source tree; files in the source tree that don't conflict are symlinked directly.

The `.bazelignore` file at [utils/bazel/torch-mlir-overlay/.bazelignore]() excludes `utils/bazel` and `externals` from the overlay to prevent recursive issues.

### Key Bazel Targets

All C++ library targets are defined in [utils/bazel/torch-mlir-overlay/BUILD.bazel](). The most important ones:

| Bazel Target | Description |
|---|---|
| `:TorchMLIRTorchDialect` | Core Torch dialect IR |
| `:TorchMLIRTorchPasses` | Torch dialect transformation passes |
| `:TorchMLIRTorchConversionDialect` | TorchConversion dialect |
| `:TorchMLIRTorchConversionPasses` | End-to-end conversion pipelines |
| `:TorchMLIRTorchToLinalg` | Torch-to-Linalg conversion |
| `:TorchMLIRTorchToTosa` | Torch-to-TOSA conversion |
| `:TorchMLIRTorchToStablehlo` | Torch-to-StableHLO conversion |
| `:TorchMLIRTorchOnnxToTorch` | ONNX-to-Torch conversion |
| `:TorchMLIRTMTensorDialect` | TMTensor dialect |
| `:TorchMLIRRefBackendPass` | Reference backend passes |
| `:TorchMLIRInitAll` | Registers all dialects/passes |
| `:torch-mlir-opt` | The `torch-mlir-opt` binary |

The `TorchMLIRConversionPasses` and `TorchMLIRTorchConversionPasses` both hardcode `TORCH_MLIR_ENABLE_STABLEHLO` and `TORCH_MLIR_ENABLE_TOSA` defines, meaning StableHLO and TOSA are always enabled in the Bazel build ([utils/bazel/torch-mlir-overlay/BUILD.bazel:548-601]()).

### Bazel Build Configuration

[utils/bazel/.bazelrc]() sets the baseline compiler settings:

- Compiler: `clang-16` (via `CC`/`CXX` action env)
- C++ standard: `c++17`
- ABI settings to align with PyTorch's `_GLIBCXX_USE_CXX11_ABI=0`
- `MLIR_PYTHON_PACKAGE_PREFIX=torch_mlir.`

A Docker environment for the Bazel build is defined in [utils/bazel/docker/Dockerfile](), based on Ubuntu 22.04 with clang-16 and Bazel 6.4.0.

Sources: [utils/bazel/WORKSPACE.bazel](), [utils/bazel/configure.bzl](), [utils/bazel/torch-mlir-overlay/BUILD.bazel](), [utils/bazel/.bazelrc](), [utils/bazel/docker/Dockerfile]()

---

## Platform-Specific Packaging Scripts

These scripts produce distributable Python wheels for each platform. They all ultimately call `pip wheel` (which invokes `setup.py`) but differ in how they manage the environment and fix up binary dependencies.

### Linux: `build_linux_packages.sh`

[build_tools/python_deploy/build_linux_packages.sh]() produces manylinux-compatible wheels using Docker.

**Key environment variables:**

| Variable | Default | Description |
|---|---|---|
| `TM_RELEASE_DOCKER_IMAGE` | `quay.io/pypa/manylinux_2_28_<arch>` | Docker image for release builds |
| `TM_CI_DOCKER_IMAGE` | `powderluv/torch-mlir-ci:latest` | Docker image for CI builds |
| `TM_PYTHON_VERSIONS` | `cp310-cp310 cp311-cp311 cp312-cp312` | Python ABI tags to build |
| `TM_PACKAGES` | `torch-mlir torch-mlir-ext` | Which packages to build |
| `TM_OUTPUT_DIR` | `build_tools/python_deploy/wheelhouse` | Wheel output directory |
| `TM_USE_PYTORCH_BINARY` | `ON` | Use pre-built PyTorch instead of building from source |
| `TM_SKIP_TESTS` | `OFF` | Skip post-build test runs |
| `TM_TORCH_VERSION` | `nightly` | Use `nightly` or `stable` PyTorch |

**Script entry flow:**

```mermaid
flowchart TD
    ENTRY{"__MANYLINUX_BUILD_WHEELS_IN_DOCKER set?"}
    ENTRY -->|"No (running on host)"| HOST["run_on_host()\nfor each package in TM_PACKAGES"]
    HOST --> DOCK["docker run ...\n-e __MANYLINUX_BUILD_WHEELS_IN_DOCKER=1\nre-runs this script inside container"]
    ENTRY -->|"Yes (running inside container)"| INDOCK["run_in_docker()\nfor each package, for each python_version"]
    INDOCK -->|"torch-mlir"| BTM["build_torch_mlir()\nTORCH_MLIR_ENABLE_JIT_IR_IMPORTER=0\nTORCH_MLIR_ENABLE_ONLY_MLIR_PYTHON_BINDINGS=1\nauditwheel repair"]
    INDOCK -->|"torch-mlir-ext"| BEXT["build_torch_mlir_ext()\npip wheel with torch nightly index"]
    INDOCK -->|"in-tree"| BIT["build_in_tree()\nthen test_in_tree()"]
    INDOCK -->|"out-of-tree"| BOT["build_out_of_tree()\nthen test_out_of_tree()"]
```

After building on Linux, `auditwheel repair` is called for `torch-mlir` to produce a self-contained manylinux wheel ([build_tools/python_deploy/build_linux_packages.sh:463-470]()).

Sources: [build_tools/python_deploy/build_linux_packages.sh]()

### macOS: `build_macos_packages.sh`

[build_tools/python_deploy/build_macos_packages.sh]() builds wheels natively (no Docker) against Python installations under `/Library/Frameworks/Python.framework/Versions/`.

Key differences from Linux:
- Uses `delocate-wheel` instead of `auditwheel` to fix up shared library references.
- `TORCH_MLIR_ENABLE_LTC=0` is always set on macOS due to linkage issues.
- Supports `CMAKE_OSX_ARCHITECTURES` for universal or single-arch builds (default: `arm64;x86_64`).
- `MACOSX_DEPLOYMENT_TARGET` defaults to `11.1`.

Sources: [build_tools/python_deploy/build_macos_packages.sh]()

### Windows: `build_windows.ps1`

[build_tools/python_deploy/build_windows.ps1]() handles the Windows wheel build:

1. Creates a venv and installs `pytorch-requirements.txt` and `build-requirements.txt`.
2. Installs `delvewheel` (the Windows equivalent of auditwheel/delocate).
3. Runs `pip wheel` with `CMAKE_GENERATOR=Ninja` and `TORCH_MLIR_ENABLE_LTC=0`.
4. Calls `delvewheel repair` to bundle `TorchMLIRAggregateCAPI.dll` into the wheel, while excluding `c10.dll`, `torch_python.dll`, and `torch_cpu.dll` (which are expected to come from the user's PyTorch install).

Sources: [build_tools/python_deploy/build_windows.ps1]()

---

## Dependency Requirements Files

| File | Contents |
|---|---|
| `requirements.txt` | Includes `pytorch-requirements.txt` + `build-requirements.txt` + `test-requirements.txt` |
| `build-requirements.txt` | `wheel`, `setuptools`, `cmake`, `ninja`, `packaging`, `pyyaml`, and MLIR Python requirements |
| `pytorch-requirements.txt` | PyTorch nightly dependencies |
| `test-requirements.txt` | Test-only dependencies |
| `whl-requirements.txt` | Used by `pip wheel` invocations; references `build-requirements.txt` and `pytorch-requirements.txt` |

Sources: [requirements.txt](), [build-requirements.txt](), [whl-requirements.txt]()

---

## Dependency Graph: CMake Targets to Source Directories

```mermaid
flowchart TD
    WHEEL["TorchMLIRPythonModules\n(top-level Python package)"]
    WHEEL --> CAPI["TorchMLIRAggregateCAPI\n(shared C API library)"]
    WHEEL --> EXT["TorchMLIRPythonExtensions.Main\n(_torchMlir.so)"]
    WHEEL --> OPT["torch-mlir-opt binary\n(tools/)"]

    CAPI --> INIT["TorchMLIRInitAll\n(lib/InitAll.cpp)"]
    INIT --> TD["TorchMLIRTorchDialect\n(lib/Dialect/Torch/IR/)"]
    INIT --> TP["TorchMLIRTorchPasses\n(lib/Dialect/Torch/Transforms/)"]
    INIT --> TCP["TorchMLIRTorchConversionPasses\n(lib/Dialect/TorchConversion/Transforms/)"]
    INIT --> CP["TorchMLIRConversionPasses\n(lib/Conversion/)"]
    INIT --> RB["TorchMLIRRefBackendPass\n(lib/RefBackend/)"]
    INIT --> TMT["TorchMLIRTMTensorDialect\n(lib/Dialect/TMTensor/)"]
```

Sources: [utils/bazel/torch-mlir-overlay/BUILD.bazel:890-922](), [python/CMakeLists.txt:87-128]()

---

# Page: CI/CD and PyTorch Dependencies

# PyTorch Dependencies and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build/action.yml](.github/actions/setup-build/action.yml)
- [.github/workflows/RollPyTorch.yml](.github/workflows/RollPyTorch.yml)
- [.github/workflows/bazelBuildAndTest.yml](.github/workflows/bazelBuildAndTest.yml)
- [.github/workflows/buildRelease.yml](.github/workflows/buildRelease.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/ci_windows.yml](.github/workflows/ci_windows.yml)
- [.github/workflows/gh-pages-releases.yml](.github/workflows/gh-pages-releases.yml)
- [.github/workflows/merge-rollpytorch.yml](.github/workflows/merge-rollpytorch.yml)
- [.github/workflows/oneshotSnapshotPackage.yml](.github/workflows/oneshotSnapshotPackage.yml)
- [.github/workflows/pre-commit-all.yml](.github/workflows/pre-commit-all.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/releaseSnapshotPackage.yml](.github/workflows/releaseSnapshotPackage.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [build-requirements.txt](build-requirements.txt)
- [build_tools/build_libtorch.sh](build_tools/build_libtorch.sh)
- [build_tools/build_python_wheels.sh](build_tools/build_python_wheels.sh)
- [build_tools/ci/install_python_deps.sh](build_tools/ci/install_python_deps.sh)
- [build_tools/python_deploy/.gitignore](build_tools/python_deploy/.gitignore)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_upload_m1_snapshot.sh](build_tools/python_deploy/build_upload_m1_snapshot.sh)
- [build_tools/python_deploy/build_windows.ps1](build_tools/python_deploy/build_windows.ps1)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/update_abstract_interp_lib.sh](build_tools/update_abstract_interp_lib.sh)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [whl-requirements.txt](whl-requirements.txt)

</details>



This document covers the PyTorch dependency management system and CI/CD infrastructure in torch-mlir. This includes automated PyTorch version rolling, build systems, packaging workflows, and release automation. For information about the build configuration and CMake systems, see [CMake Build and Python Packages](#6.2). For testing infrastructure details, see [End-to-End Testing](#5).

## PyTorch Dependency Management

The torch-mlir project maintains compatibility with both nightly and stable PyTorch releases through an automated dependency management system. The core challenge is synchronizing with PyTorch's rapid development cycle while maintaining stability across different build configurations.

### Automated PyTorch Rolling

The PyTorch rolling system automatically tracks nightly PyTorch releases and creates pull requests when new versions are available. The `RollPyTorch` workflow runs daily to check for updates.

```mermaid
graph TD
    subgraph "PyTorch Release Detection"
        A["Scheduled Daily Run<br/>.github/workflows/RollPyTorch.yml"] --> B["Download Latest Torchvision"]
        B --> C["Extract PyTorch Version<br/>from wheel metadata"]
        C --> D["Extract Git Hash<br/>from torch/version.py"]
    end
    
    subgraph "Change Detection"
        D --> E["Compare with<br/>pytorch-hash.txt"]
        E --> F{{"Hash Changed?"}}
        F -->|Yes| G["Build and Test<br/>build_linux_packages.sh"]
        F -->|No| H["Skip Build"]
    end
    
    subgraph "Update Process"
        G --> I["Update ODS Files<br/>update_torch_ods.sh"]
        G --> J["Update Abstract Interp<br/>update_abstract_interp_lib.sh"]
        I --> K["Create Pull Request"]
        J --> K
        K --> L["Auto-merge on Success<br/>merge-rollpytorch.yml"]
    end
    
    G --> M["Build Failure"] 
    M --> N["Post Issue Comment<br/>Issue #1690"]
```

**PyTorch Version Management Flow**

Sources: [.github/workflows/RollPyTorch.yml:47-85](), [.github/workflows/merge-rollpytorch.yml:10-35]()

The rolling process fetches the latest nightly torchvision wheel, extracts the corresponding PyTorch version and commit hash, then compares against the stored hash in `pytorch-hash.txt`. When changes are detected, it triggers a full build and test cycle.

### Dependency Configuration Files

The project uses multiple requirement files to manage PyTorch dependencies across different scenarios:

| File | Purpose | PyTorch Source | Format |
|------|---------|---------------|--------|
| `pytorch-requirements.txt` | Nightly PyTorch version | `https://download.pytorch.org/whl/nightly/cpu/torch/` | `torch==2.10.0.dev20251016` |
| `pytorch-hash.txt` | PyTorch git commit hash | Extracted from wheel metadata | `0dfcb1a118dd45c544a156e1d86566368e528e69` |
| `torchvision-requirements.txt` | Nightly torchvision | `https://download.pytorch.org/whl/nightly/cpu/torchvision/` | `torchvision==0.25.0.dev20251016` |
| `build-requirements.txt` | Stable build dependencies | PyTorch stable release | CMake, ninja, etc. |
| `test-requirements.txt` | Testing framework dependencies | Independent of PyTorch version | pytest, numpy, etc. |
| `whl-requirements.txt` | Wheel build dependencies | Used during `pip wheel` | PyTorch and build tools |

The `pytorch-hash.txt` file is critical for change detection - the `RollPyTorch` workflow compares the current hash against this file to determine if a new PyTorch version requires an update.

Sources: [pytorch-requirements.txt:1-3](), [pytorch-hash.txt:1](), [torchvision-requirements.txt:1-3](), [.github/workflows/RollPyTorch.yml:74-77](), [build_tools/python_deploy/build_linux_packages.sh:342-356]()

## CI/CD Pipeline Architecture

The torch-mlir CI/CD system consists of multiple interconnected workflows that handle different aspects of the development lifecycle.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to main"]
        SCHED["Daily Schedule"]
        MANUAL["Manual Dispatch"]
    end
    
    subgraph "Core CI Workflows"
        CI[".github/workflows/ci.yml<br/>Build and Test Linux"]
        CIWIN[".github/workflows/ci_windows.yml<br/>Build and Test Windows"]
        BAZEL[".github/workflows/bazelBuildAndTest.yml<br/>Bazel Build"]
        PRECOMMIT[".github/workflows/pre-commit.yml<br/>Code Quality"]
    end
    
    subgraph "PyTorch Management"
        ROLL[".github/workflows/RollPyTorch.yml<br/>Daily PyTorch Update"]
        MERGE[".github/workflows/merge-rollpytorch.yml<br/>Auto-merge Roll PRs"]
    end
    
    subgraph "Release Workflows"
        SNAP[".github/workflows/releaseSnapshotPackage.yml<br/>Snapshot Releases"]
        REL[".github/workflows/buildRelease.yml<br/>Official Releases"]
        PAGES[".github/workflows/gh-pages-releases.yml<br/>Release Page Updates"]
    end
    
    PR --> CI
    PR --> CIWIN
    PR --> BAZEL
    PR --> PRECOMMIT
    
    PUSH --> CI
    PUSH --> CIWIN
    PUSH --> PRECOMMIT
    
    SCHED --> ROLL
    ROLL --> MERGE
    
    MANUAL --> SNAP
    MANUAL --> REL
    REL --> PAGES
    
    CI --> MERGE
    CIWIN --> MERGE
```

**CI/CD Workflow Dependencies and Triggers**

Sources: [.github/workflows/ci.yml:4-11](), [.github/workflows/RollPyTorch.yml:4-8](), [.github/workflows/buildRelease.yml:4-13]()

### Build Matrix Strategy

The CI system uses a build matrix to test across multiple configurations simultaneously. The core `ci.yml` workflow demonstrates this pattern:

```mermaid
graph LR
    subgraph "Build Matrix"
        CI["ci.yml workflow"] --> NIGHTLY["torch-nightly build"]
        CI --> STABLE["torch-stable build"]
    end
    
    subgraph "Platform Coverage"
        LINUX["Linux x86_64<br/>torch-mlir-cpubuilder"]
        WINDOWS["Windows<br/>windows-latest"]
        BAZEL_LINUX["Bazel Linux<br/>ubuntu-22.04"]
    end
    
    subgraph "Build Configurations"
        NIGHTLY --> INTREE["In-tree LLVM build"]
        NIGHTLY --> OUTTREE["Out-of-tree LLVM build"]
        STABLE --> INTREE_S["In-tree build (stable)"]
        STABLE --> OUTTREE_S["Out-of-tree build (stable)"]
    end
```

**Multi-Platform Build Matrix**

Sources: [.github/workflows/ci.yml:21-27](), [.github/workflows/ci_windows.yml:19-25](), [.github/workflows/bazelBuildAndTest.yml:22-26]()

## Build System Components

The torch-mlir build system supports multiple build modes and package configurations through a layered architecture.

### Build Script Hierarchy

```mermaid
graph TD
    subgraph "Entry_Points"
        SETUP["setup.py<br/>CMakeBuild.cmake_build()"]
        LINUX["build_linux_packages.sh<br/>run_in_docker()"]
        WINDOWS["build_windows.ps1<br/>Windows Native Build"]
        MACOS["build_macos_packages.sh<br/>build_torch_mlir()"]
    end
    
    subgraph "Build_Functions"
        IN_TREE["build_in_tree()<br/>LLVM_EXTERNAL_PROJECTS"]
        OUT_TREE["build_out_of_tree()<br/>LLVM_DIR + MLIR_DIR"]
        BUILD_WHEEL["build_torch_mlir_ext()<br/>pip wheel"]
        LIBTORCH["build_libtorch.sh<br/>checkout_pytorch()"]
    end
    
    subgraph "CMake_Configuration"
        CMAKE["CMakeLists.txt"]
        CMAKE_OPTS["TORCH_MLIR_USE_INSTALLED_PYTORCH<br/>TORCH_MLIR_ENABLE_LTC<br/>MLIR_ENABLE_BINDINGS_PYTHON"]
    end
    
    subgraph "Generated_Artifacts"
        WHEELS["wheelhouse/torch_mlir*.whl"]
        LIBS["_mlir_libs/_torchMlir.so"]
        BINS["bin/torch-mlir-opt"]
        PYTHON_PKG["python_packages/torch_mlir/"]
    end
    
    SETUP --> CMAKE
    LINUX --> IN_TREE
    LINUX --> OUT_TREE
    LINUX --> BUILD_WHEEL
    MACOS --> BUILD_WHEEL
    
    IN_TREE --> CMAKE
    OUT_TREE --> CMAKE
    BUILD_WHEEL --> LIBTORCH
    
    CMAKE --> CMAKE_OPTS
    CMAKE_OPTS --> PYTHON_PKG
    CMAKE_OPTS --> BINS
    PYTHON_PKG --> LIBS
    
    LIBS --> WHEELS
    BINS --> WHEELS
```

**Build System Architecture and Key Functions**

The build system uses several key functions:
- `cmake_build()` in `setup.py` configures and builds the project using CMake
- `run_in_docker()` orchestrates Docker-based builds for Linux packages
- `build_in_tree()` builds with LLVM as an external project at [build_tools/python_deploy/build_linux_packages.sh:214-251]()
- `build_out_of_tree()` builds against pre-built LLVM at [build_tools/python_deploy/build_linux_packages.sh:362-418]()
- `build_torch_mlir_ext()` creates wheels with PyTorch extensions at [build_tools/python_deploy/build_linux_packages.sh:433-461]()

Sources: [setup.py:107-163](), [build_tools/python_deploy/build_linux_packages.sh:142-211](), [build_tools/python_deploy/build_linux_packages.sh:214-251](), [build_tools/python_deploy/build_linux_packages.sh:362-418](), [build_tools/python_deploy/build_macos_packages.sh:96-113](), [CMakeLists.txt:98-149]()

### Package Build Modes

The build system supports different package configurations based on the target use case:

| Package Type | Build Flag | PyTorch Dependency | Build Script Function | Purpose |
|--------------|------------|-------------------|----------------------|---------|
| `torch-mlir` | `TORCH_MLIR_ENABLE_ONLY_MLIR_PYTHON_BINDINGS=1`<br/>`TORCH_MLIR_ENABLE_JIT_IR_IMPORTER=0` | None (MLIR only) | `build_torch_mlir()` | Distribution package with core MLIR bindings |
| `torch-mlir-ext` | `TORCH_MLIR_ENABLE_LTC=0` | Exact PyTorch version | `build_torch_mlir_ext()` | Full PyTorch integration with extensions |
| `in-tree` | `LLVM_EXTERNAL_PROJECTS=torch-mlir`<br/>`LLVM_EXTERNAL_TORCH_MLIR_SOURCE_DIR` | Source-built or binary | `build_in_tree()` | CI testing with LLVM built together |
| `out-of-tree` | `TORCH_MLIR_OUT_OF_TREE_BUILD=ON`<br/>`MLIR_DIR` + `LLVM_DIR` | Source-built or binary | `build_out_of_tree()` | CI testing with pre-built LLVM |

The package type is controlled by the `TM_PACKAGES` environment variable and the `NAME` variable in `setup.py` at [setup.py:239-245]().

**Key CMake Options:**
- `TORCH_MLIR_USE_INSTALLED_PYTORCH`: Use pre-installed PyTorch binary vs. build from source
- `TORCH_MLIR_ENABLE_LTC`: Enable Lazy Tensor Core backend (disabled for releases)
- `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS`: Enable PyTorch native extensions
- `TORCH_MLIR_ENABLE_JIT_IR_IMPORTER`: Enable deprecated JIT IR importer (OFF by default)

Sources: [setup.py:76-80](), [setup.py:239-256](), [build_tools/python_deploy/build_linux_packages.sh:160-208](), [build_tools/python_deploy/build_linux_packages.sh:433-461](), [CMakeLists.txt:34-78]()

## Docker-Based Build Environment

The Linux packaging system uses Docker containers to ensure reproducible builds across different environments. The build script `build_linux_packages.sh` implements a two-stage execution model: host and container.

```mermaid
graph TD
    subgraph "Host_Execution"
        HOST_CHECK["Check __MANYLINUX_BUILD_WHEELS_IN_DOCKER"]
        HOST_LOOP["for package in TM_PACKAGES"]
        RUN_ON_HOST["run_on_host()"]
    end
    
    subgraph "Docker_Image_Selection"
        TORCH_MLIR["Package: torch-mlir"]
        TORCH_MLIR_EXT["Package: torch-mlir-ext"]
        IN_TREE["Package: in-tree"]
        OUT_TREE["Package: out-of-tree"]
        
        RELEASE_IMG["TM_RELEASE_DOCKER_IMAGE<br/>quay.io/pypa/manylinux_2_28_*"]
        CI_IMG["TM_CI_DOCKER_IMAGE<br/>powderluv/torch-mlir-ci"]
    end
    
    subgraph "Container_Execution"
        DOCKER_RUN["docker run with mounts:<br/>/main_checkout/torch-mlir<br/>/wheelhouse<br/>/home/USER"]
        RUN_IN_DOCKER["run_in_docker()"]
        PYTHON_LOOP["for python_version in TM_PYTHON_VERSIONS"]
    end
    
    subgraph "Build_Steps"
        CLEAN["clean_wheels()"]
        BUILD["build_torch_mlir() /<br/>build_torch_mlir_ext() /<br/>build_in_tree() /<br/>build_out_of_tree()"]
        AUDIT["run_audit_wheel()<br/>auditwheel repair"]
        CLEAN_BUILD["clean_build()"]
    end
    
    HOST_CHECK -->|"Not set"| HOST_LOOP
    HOST_LOOP --> RUN_ON_HOST
    
    RUN_ON_HOST --> TORCH_MLIR
    RUN_ON_HOST --> TORCH_MLIR_EXT
    RUN_ON_HOST --> IN_TREE
    RUN_ON_HOST --> OUT_TREE
    
    TORCH_MLIR --> RELEASE_IMG
    TORCH_MLIR_EXT --> RELEASE_IMG
    IN_TREE --> CI_IMG
    OUT_TREE --> CI_IMG
    
    RELEASE_IMG --> DOCKER_RUN
    CI_IMG --> DOCKER_RUN
    
    DOCKER_RUN --> RUN_IN_DOCKER
    RUN_IN_DOCKER --> PYTHON_LOOP
    
    PYTHON_LOOP --> CLEAN
    CLEAN --> BUILD
    BUILD --> AUDIT
    AUDIT --> CLEAN_BUILD
```

**Docker Build Environment and Execution Flow**

**Key Environment Variables:**
- `TM_RELEASE_DOCKER_IMAGE`: Image for release builds, defaults to `quay.io/pypa/manylinux_2_28_${arch}`
- `TM_CI_DOCKER_IMAGE`: Image for CI builds, defaults to `powderluv/torch-mlir-ci:latest`
- `TM_PYTHON_VERSIONS`: Python versions to build, e.g., `"cp310-cp310 cp311-cp311 cp312-cp312"`
- `TM_OUTPUT_DIR`: Output directory for wheels, defaults to `./wheelhouse`
- `TM_PACKAGES`: Packages to build, e.g., `"torch-mlir torch-mlir-ext"`
- `TM_USE_PYTORCH_BINARY`: Whether to use pre-built PyTorch (`ON`) or build from source (`OFF`)
- `TORCH_MLIR_SRC_PYTORCH_REPO`: PyTorch repository for source builds, defaults to `pytorch/pytorch`
- `TORCH_MLIR_SRC_PYTORCH_BRANCH`: PyTorch branch/commit for source builds, defaults to `master`
- `TM_PYTORCH_INSTALL_WITHOUT_REBUILD`: Skip PyTorch rebuild if cached build exists

**Docker Mount Strategy:**
The container mounts three key directories:
1. `/main_checkout/torch-mlir`: Source repository (read-write)
2. `/wheelhouse`: Output directory for built wheels (read-write)
3. `/home/${USER}`: User home directory for ccache and pip cache (read-write)

Sources: [build_tools/python_deploy/build_linux_packages.sh:44-61](), [build_tools/python_deploy/build_linux_packages.sh:77-140](), [build_tools/python_deploy/build_linux_packages.sh:142-211](), [build_tools/python_deploy/build_linux_packages.sh:332-360]()

## Release Automation

The release system handles both snapshot releases for continuous integration and official releases for distribution.

### Release Workflow Types

```mermaid
graph TB
    subgraph "Release Triggers"
        DAILY["Daily Schedule<br/>releaseSnapshotPackage.yml"]
        MANUAL["Manual Dispatch<br/>buildRelease.yml"]
        ONESHOT["One-shot Snapshot<br/>oneshotSnapshotPackage.yml"]
    end
    
    subgraph "Build Matrix"
        LINUX_X64["Linux x86_64<br/>manylinux wheels"]
        LINUX_ARM["Linux ARM64<br/>manylinux wheels"] 
        MACOS["macOS<br/>universal wheels"]
        WINDOWS["Windows<br/>native wheels"]
    end
    
    subgraph "Artifacts and Distribution"
        WHEELS["Wheel Artifacts<br/>torch_mlir*.whl"]
        GITHUB["GitHub Releases<br/>release assets"]
        PAGES["GitHub Pages<br/>package index"]
    end
    
    DAILY --> LINUX_X64
    MANUAL --> LINUX_X64
    MANUAL --> LINUX_ARM
    MANUAL --> MACOS
    MANUAL --> WINDOWS
    ONESHOT --> LINUX_X64
    
    LINUX_X64 --> WHEELS
    LINUX_ARM --> WHEELS
    MACOS --> WHEELS
    WINDOWS --> WHEELS
    
    WHEELS --> GITHUB
    GITHUB --> PAGES
```

**Release Build and Distribution Pipeline**

Sources: [.github/workflows/buildRelease.yml:14-82](), [.github/workflows/releaseSnapshotPackage.yml:9-35](), [.github/workflows/gh-pages-releases.yml:9-44]()

### Version Management

Release versions are managed through environment variables and computed dynamically:

**Version Computation:**
```bash
# Snapshot releases (releaseSnapshotPackage.yml)
package_version="$(printf '%(%Y%m%d)T.${{ github.run_number }}')"
tag_name="snapshot-${package_version}"

# Example: snapshot-20231215.42
```

**Version Sources:**

| Release Type | Version Format | Source | Workflow |
|--------------|----------------|--------|----------|
| Snapshot | `YYYYMMDD.BUILD_NUMBER` | Computed from date + run number | `releaseSnapshotPackage.yml` |
| Official | User-specified semantic version | `python_package_version` input | `buildRelease.yml` |
| One-shot | `YYYYMMDD.BUILD_NUMBER` | Computed from date + run number | `oneshotSnapshotPackage.yml` |

**Package Version Control:**
- `TORCH_MLIR_PYTHON_PACKAGE_VERSION`: Environment variable controlling the package version
- `torch_mlir_package_version` file: Written by CI workflows to pass version to build scripts
- `setup.py` `PACKAGE_VERSION`: Read from `TORCH_MLIR_PYTHON_PACKAGE_VERSION` at [setup.py:74]()

**Version Propagation Flow:**
1. Workflow computes version → `package_version` env var
2. Write to `torch_mlir_package_version` file: `printf "TORCH_MLIR_PYTHON_PACKAGE_VERSION=%s\n" $TM_PACKAGE_VERSION > ./torch_mlir_package_version`
3. Build script sources file: `. "$PKG_VER_FILE"`
4. Export to environment: `export TORCH_MLIR_PYTHON_PACKAGE_VERSION="${TORCH_MLIR_PYTHON_PACKAGE_VERSION}"`
5. `setup.py` reads from environment: `os.getenv("TORCH_MLIR_PYTHON_PACKAGE_VERSION", "0.0.1")`

Sources: [.github/workflows/releaseSnapshotPackage.yml:28-34](), [.github/workflows/buildRelease.yml:42-43](), [setup.py:74](), [build_tools/python_deploy/build_linux_packages.sh:63-65]()

## Caching and Performance Optimization

The CI/CD system implements multiple caching layers to optimize build performance:

### Cache Strategy

```mermaid
graph TD
    subgraph "Build Caches"
        CCACHE["ccache<br/>Compiler cache"]
        BAZEL["Bazel cache<br/>~/.cache/bazel"]
        PYTORCH["PyTorch Build Cache<br/>wheelhouse/"]
        CONTAINER["Container Cache<br/>.container-cache"]
    end
    
    subgraph "Cache Keys"
        COMMIT["github.sha<br/>Per-commit cache"]
        JOB["github.job<br/>Job-specific cache"]
        TORCH["PT_HASH<br/>PyTorch version cache"]
        MATRIX["Matrix combination<br/>torch-version specific"]
    end
    
    subgraph "Cache Policies"
        RESTORE["actions/cache/restore<br/>Restore existing cache"]
        SAVE["actions/cache/save<br/>Save on completion"]
        UPDATE["Continuous update<br/>Even on cache hit"]
    end
    
    CCACHE --> JOB
    BAZEL --> COMMIT
    PYTORCH --> TORCH
    CONTAINER --> MATRIX
    
    JOB --> RESTORE
    COMMIT --> RESTORE
    TORCH --> RESTORE
    MATRIX --> RESTORE
    
    RESTORE --> SAVE
    SAVE --> UPDATE
```

**Multi-Level Caching Architecture**

Sources: [.github/workflows/ci.yml:36-74](), [.github/workflows/RollPyTorch.yml:111-118](), [.github/workflows/bazelBuildAndTest.yml:42-101]()

The caching system uses different strategies for different build artifacts:
- **ccache**: Stores compiled object files across builds
- **PyTorch cache**: Reuses PyTorch builds when the commit hash hasn't changed
- **Container cache**: Stores intermediate build artifacts for faster CI runs
- **Bazel cache**: Preserves Bazel build artifacts between runs

Sources: [.github/workflows/ci.yml:44-48](), [build_tools/python_deploy/build_linux_packages.sh:137]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/request_permissions.yml](.github/ISSUE_TEMPLATE/request_permissions.yml)
- [README.md](README.md)
- [build_tools/write_env_file.sh](build_tools/write_env_file.sh)
- [docs/adding_an_e2e_test.md](docs/adding_an_e2e_test.md)
- [docs/code_owners.md](docs/code_owners.md)
- [docs/development.md](docs/development.md)

</details>



This document provides a comprehensive guide for developers working on torch-mlir, covering environment setup, build processes, testing frameworks, and contribution workflows. It focuses on the practical aspects of developing, debugging, and contributing to the torch-mlir codebase.

For information about the overall architecture and design principles, see [Architecture](#2). For details about specific conversion pipelines, see [Conversion Pipelines](#4). For end-to-end testing specifics, see [End-to-End Testing](#5).

## Development Environment Setup

### Repository Setup and Dependencies

The torch-mlir development environment requires several key components to be properly configured:

```mermaid
graph LR
    subgraph "Repository Setup"
        A["git clone llvm/torch-mlir"]
        B["git submodule update --init"]
        C["externals/llvm-project"]
        D["externals/stablehlo"]
    end
    
    subgraph "Python Environment" 
        E["python3 -m venv mlir_venv"]
        F["pip install requirements.txt"]
        G["pip install torchvision-requirements.txt"]
        H["pip install pre-commit"]
    end
    
    subgraph "Build Dependencies"
        I["cmake"]
        J["ninja"]
        K["clang/clang++ (optional)"]
        L["ccache (optional)"]
        M["lld (optional)"]
    end
    
    A --> B
    B --> C
    B --> D
    E --> F
    F --> G
    G --> H
```

The repository structure includes critical submodules that must be initialized. The `externals/llvm-project` submodule contains the LLVM and MLIR infrastructure, while `externals/stablehlo` provides StableHLO support.

**Sources:** [docs/development.md:6-17](), [docs/development.md:20-48]()

### Pre-commit Hooks and Code Quality

Code quality is enforced through automated pre-commit hooks that run linting and formatting:

```mermaid
graph TD
    subgraph "Pre-commit Workflow"
        A["Developer makes changes"]
        B["pre-commit run"]
        C["Formatting checks"]
        D["Linting checks"] 
        E["Commit accepted"]
        F["Fix issues"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    C --> F
    D --> E
    D --> F
    F --> B
```

The pre-commit configuration automatically formats code and catches common issues before they reach CI.

**Sources:** [docs/development.md:50-73]()

## Build System Architecture

### CMake Configuration Options

The torch-mlir build system supports multiple configuration modes optimized for different development workflows:

```mermaid
graph TD
    subgraph "Build Configurations"
        A["cmake -GNinja -Bbuild"]
        B["In-tree LLVM Build"]
        C["Out-of-tree LLVM Build"]
        D["Development Options"]
        E["Release Options"]
    end
    
    subgraph "Key CMake Variables"
        F["DCMAKE_BUILD_TYPE=RelWithDebInfo"]
        G["DLLVM_ENABLE_ASSERTIONS=ON"]
        H["DMLIR_ENABLE_BINDINGS_PYTHON=ON"]
        I["DTORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS=ON"]
        J["DTORCH_MLIR_ENABLE_JIT_IR_IMPORTER=ON"]
    end
    
    subgraph "Optional Performance"
        K["DCMAKE_C_COMPILER=clang"]
        L["DCMAKE_CXX_COMPILER=clang++"]
        M["DCMAKE_C_COMPILER_LAUNCHER=ccache"]
        N["DCMAKE_CXX_COMPILER_LAUNCHER=ccache"]
        O["DCMAKE_LINKER_TYPE=lld"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
    D --> O
```

**In-tree builds** compile LLVM and torch-mlir together, while **out-of-tree builds** use a pre-built LLVM installation. Development builds enable assertions and debug information for easier debugging.

**Sources:** [docs/development.md:96-161](), [build_tools/ci/build_posix.sh:40-54]()

### Build Targets and Commands

The build system provides granular control over what components are built and tested:

| Target | Command | Purpose |
|--------|---------|----------|
| `tools/torch-mlir/all` | `cmake --build build --target tools/torch-mlir/all` | Build torch-mlir without LLVM |
| `check-torch-mlir` | `cmake --build build --target check-torch-mlir` | Run unit tests |
| `check-torch-mlir-python` | `cmake --build build --target check-torch-mlir-python` | Run Python regression tests |
| `check-torch-mlir-all` | `cmake --build build --target check-torch-mlir-all` | Run all tests |

**Sources:** [docs/development.md:167-193](), [build_tools/ci/build_posix.sh:57-62]()

### Docker Build Environment

For reproducible builds and CI compatibility, torch-mlir supports containerized development:

```mermaid
graph LR
    subgraph "Docker Build Types"
        A["TM_PACKAGES=in-tree"]
        B["TM_PACKAGES=out-of-tree"] 
        C["TM_PACKAGES=torch-mlir"]
    end
    
    subgraph "Build Script"
        D["build_linux_packages.sh"]
        E["Docker Image Management"]
        F["Cache Management"]
    end
    
    subgraph "Environment Variables"
        G["TM_CI_DOCKER_IMAGE"]
        H["TM_RELEASE_DOCKER_IMAGE"]
        I["TM_PYTHON_VERSIONS"]
        J["TM_OUTPUT_DIR"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    E --> H
    F --> I
    F --> J
```

**Sources:** [docs/development.md:327-435]()

## Testing Framework Architecture

### Test Categories and Organization

torch-mlir employs a multi-layered testing strategy with different test types serving specific validation purposes:

```mermaid
graph TD
    subgraph "Test Types"
        A["End-to-End Tests"]
        B["Unit Tests (lit)"]
        C["Python API Tests"]
        D["Integration Tests"]
    end
    
    subgraph "E2E Test Framework"
        E["torch_mlir_e2e_test/framework.py"]
        F["test_suite/__init__.py"]
        G["Backend Configurations"]
        H["TestUtils"]
    end
    
    subgraph "Unit Test Framework"
        I["LLVM lit"]
        J["FileCheck"]
        K["torch-mlir-opt"]
        L["test/ directory structure"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    B --> I
    B --> J
    B --> K
    B --> L
```

**End-to-end tests** compile and execute complete programs, comparing results against native PyTorch execution. **Unit tests** use LLVM's `lit` framework to test individual passes and transformations using `FileCheck` pattern matching.

**Sources:** [docs/development.md:461-477](), [docs/adding_an_e2e_test.md:1-11]()

### Test Execution Workflows

```mermaid
graph LR
    subgraph "E2E Test Execution"
        A["./tools/e2e_test.sh"]
        B["--filter Conv2d"]
        C["--config tosa"]
        D["--verbose"]
        E["Backend Selection"]
    end
    
    subgraph "Unit Test Execution"
        F["ninja check-torch-mlir"]
        G["llvm-lit"]
        H["FileCheck validation"]
        I["test/ directory"]
    end
    
    subgraph "Python Test Execution"
        J["ninja check-torch-mlir-python"]
        K["Python test runner"]
        L["pytest framework"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    F --> G
    G --> H
    G --> I
    J --> K
    K --> L
```

**Sources:** [docs/development.md:479-549](), [build_tools/ci/test_posix.sh:9-45]()

### Test Configuration and Environment

Test behavior is controlled through environment variables and configuration files:

```mermaid
graph TD
    subgraph "Test Configuration"
        A["TORCH_MLIR_TEST_CONCURRENCY"]
        B["TORCH_MLIR_TEST_VERBOSE"]
        C["PYTHONPATH setup"]
        D["lit.local.cfg files"]
    end
    
    subgraph "Conditional Test Execution"
        E["PyTorch version checks"]
        F["Platform compatibility"]
        G["Feature availability"]
        H["config.unsupported flags"]
    end
    
    A --> C
    B --> C
    D --> E
    D --> F
    D --> G
    D --> H
```

Test configuration files like `lit.local.cfg` control which tests run based on PyTorch version, platform, and available features.

**Sources:** [docs/development.md:507-515](), [test/python/fx_importer/v2.3/lit.local.cfg:1-10](), [test/python/fx_importer/sparsity/lit.local.cfg:1-11]()

## Development Workflows

### Code Modification and Testing Cycle

```mermaid
graph LR
    subgraph "Development Cycle"
        A["Code changes"]
        B["Build torch-mlir"]
        C["Run unit tests"]
        D["Run e2e tests"]
        E["Debug failures"]
        F["Update tests"]
    end
    
    subgraph "Build Commands"
        G["cmake --build build --target tools/torch-mlir/all"]
        H["PYTHONPATH setup"]
        I["Environment validation"]
    end
    
    subgraph "Testing Commands"
        J["ninja check-torch-mlir"]
        K["./tools/e2e_test.sh --filter OpName"]
        L["python test/python/fx_importer/basic_test.py"]
    end
    
    A --> B
    B --> G
    G --> H
    H --> I
    B --> C
    C --> J
    C --> D
    D --> K
    D --> L
    E --> F
    F --> A
```

**Sources:** [docs/development.md:195-222](), [docs/development.md:534-546]()

### Environment File Management

The `write_env_file.sh` script generates `.env` files that configure the Python environment for development tools:

```mermaid
graph TD
    subgraph "Environment Setup"
        A["build_tools/write_env_file.sh"]
        B["TORCH_MLIR_BUILD_DIR detection"]
        C["python_packages_dir resolution"]
        D[".env file generation"]
    end
    
    subgraph "Path Configuration"
        E["build/tools/torch-mlir/python_packages"]
        F["PYTHONPATH setup"]
        G["VSCode integration"]
        H["Interactive debugging"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

**Sources:** [docs/development.md:262-268](), [build_tools/write_env_file.sh:1-27]()

## Advanced Development Topics

### LLVM Submodule Updates

torch-mlir regularly updates its LLVM dependencies to incorporate upstream improvements and fixes:

```mermaid
graph TD
    subgraph "Update Process"
        A["Weekly green commit tracking"]
        B["GitHub issue #1178"]
        C["llvm-project submodule update"]
        D["stablehlo submodule update"]
        E["Build and test"]
        F["Fix API breakages"]
        G["Update abstract interp library"]
    end
    
    subgraph "Update Script"
        H["update_abstract_interp_lib.sh"]
        I["torch_transforms_cpp_dir"]
        J["TORCH_MLIR_EXT_MODULES"]
        K["abstract_interp_lib_gen"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
```

The update process follows green commits that pass all configuration tests, ensuring stability across different build configurations.

**Sources:** [docs/development.md:560-613](), [build_tools/update_abstract_interp_lib.sh:1-51]()

### PyTorch Source Builds

For development requiring PyTorch modifications, torch-mlir supports building against PyTorch source:

| CMake Option | Purpose |
|--------------|---------|
| `TORCH_MLIR_USE_INSTALLED_PYTORCH=OFF` | Build from PyTorch source |
| `TORCH_MLIR_SRC_PYTORCH_REPO` | Specify PyTorch repository |
| `TORCH_MLIR_SRC_PYTORCH_BRANCH` | Specify PyTorch branch |

**Sources:** [docs/development.md:550-558]()

### Debugging and Profiling

torch-mlir supports Address Sanitizer (ASan) for memory debugging:

```mermaid
graph LR
    subgraph "ASan Setup"
        A["DLLVM_USE_SANITIZER=Address"]
        B["libclang_rt.asan preload"]
        C["LD_PRELOAD configuration"]
        D["Python script execution"]
    end
    
    A --> B
    B --> C
    C --> D
```

**Sources:** [docs/development.md:620-632]()

### Custom Operator Support

The framework supports custom PyTorch operators through extension modules:

```mermaid
graph TD
    subgraph "Custom Operator Flow"
        A["TORCH_MLIR_EXT_MODULES"]
        B["TORCH_MLIR_EXT_PYTHONPATH"]
        C["abstract_interp_lib_gen"]
        D["Custom operator registration"]
    end
    
    A --> C
    B --> C
    C --> D
```

**Sources:** [build_tools/update_abstract_interp_lib.sh:6-11](), [build_tools/update_abstract_interp_lib.sh:34-50]()