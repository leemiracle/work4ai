<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 1 Overview · fetched 2026-11-17 -->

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

