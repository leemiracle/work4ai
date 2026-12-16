# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf.py](conf.py)
- [docs/contribution.md](docs/contribution.md)
- [docs/developers/bladedisc_torch_overview.md](docs/developers/bladedisc_torch_overview.md)
- [docs/developers/pass_pipeline.md](docs/developers/pass_pipeline.md)
- [docs/developers/pics/RAL.png](docs/developers/pics/RAL.png)
- [docs/developers/pics/bladedisc_torch_arch.png](docs/developers/pics/bladedisc_torch_arch.png)
- [docs/developers/pics/bladedisc_torch_overview.jpg](docs/developers/pics/bladedisc_torch_overview.jpg)
- [docs/developers/pics/fusion_codegen.png](docs/developers/pics/fusion_codegen.png)
- [docs/developers/pics/pass_pipeline.png](docs/developers/pics/pass_pipeline.png)
- [docs/developers/runtime_abstraction_layer.md](docs/developers/runtime_abstraction_layer.md)
- [docs/html_docs/README.md](docs/html_docs/README.md)
- [docs/pics/dingtalk_support.png](docs/pics/dingtalk_support.png)
- [tao_compiler/mlir/disc/BUILD](tao_compiler/mlir/disc/BUILD)
- [tao_compiler/mlir/disc/disc_compiler.cc](tao_compiler/mlir/disc/disc_compiler.cc)
- [tao_compiler/mlir/disc/disc_util.cc](tao_compiler/mlir/disc/disc_util.cc)
- [tao_compiler/mlir/disc/disc_util.h](tao_compiler/mlir/disc/disc_util.h)
- [tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc](tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc)
- [tao_compiler/mlir/disc/transforms/disc_passes.td](tao_compiler/mlir/disc/transforms/disc_passes.td)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h)
- [tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td](tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td)
- [tao_compiler/mlir/disc/transforms/passes.h](tao_compiler/mlir/disc/transforms/passes.h)
- [tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir](tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir)

</details>



BladeDISC is an end-to-end dynamic shape compiler for machine learning workloads that provides general, transparent, and ease-of-use performance optimization for TensorFlow and PyTorch models on GPU and CPU backends. The system is built on MLIR and provides both Plugin Mode integration within existing ML frameworks and Standalone Mode for independent execution.

This document covers the overall system architecture, core compilation pipeline, runtime abstraction layer, and build system. For specific development tutorials, see [Tutorial: A Walkthrough of the BladeDISC Pass Pipeline](#2.1). For frontend-specific information, see [PyTorch Blade](#3.1) for PyTorch integration and [TensorFlow Bridge](#3.2) for TensorFlow integration.

## System Architecture

BladeDISC follows a modular architecture with clear separation between frontend processing, core compilation, runtime execution, and build infrastructure.

```mermaid
graph TB
    subgraph "Frontend Integration"
        PB["PyTorch Blade<br/>torch_blade.optimize()"]
        TB["TensorFlow Bridge<br/>TAO Integration"]
        SA["Shape Analysis<br/>Type Propagation"]
    end
    
    subgraph "Core Compiler (DISC)"
        CP["Compilation Pipeline<br/>LowerHLOToLLVM()"]
        OE["Optimization Engine<br/>Fusion Strategies"]
        TP["Transform Passes<br/>MLIR Dialects"]
        CG["Code Generation<br/>GPU/CPU Kernels"]
    end
    
    subgraph "Runtime System"
        RAL["Runtime Abstraction Layer<br/>disc_ral namespace"]
        BE["Backend Engines<br/>CUDA/CPU/TensorRT"]
        CTX["Execution Context<br/>Resource Management"]
    end
    
    subgraph "Build & Development"
        BS["Build System<br/>Bazel Configuration"]
        CI["CI/CD Pipelines<br/>GitHub Actions"]
        TEST["Testing Framework<br/>Unit + Integration Tests"]
    end
    
    PB --> SA
    TB --> SA
    SA --> CP
    CP --> OE
    OE --> TP
    TP --> CG
    CG --> RAL
    RAL --> BE
    RAL --> CTX
    
    BS --> CP
    CI --> TEST
    TEST --> BE
```

Sources: [README.md:41-58](), [tao_compiler/mlir/disc/disc_compiler.cc:213-240](), [tao_compiler/mlir/disc/BUILD:206-231]()

## Core Compilation Pipeline

The heart of BladeDISC is the `LowerHLOToLLVM` function which orchestrates the complete compilation pipeline from high-level operations to executable code.

### Compilation Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        HLO["HLO Dialect<br/>High-Level Operations"]
        SHAPE["Shape Optimization<br/>createDiscShapeOptimizationPass()"]
    end
    
    subgraph "MLIR Transformation Pipeline"
        FUSION["Fusion Engine<br/>createDiscFusionPass()"]
        BUFF["Bufferization<br/>createDiscLegalizeToLhloPass()"]
        LHLO["LHLO Dialect<br/>Low-Level Operations"]
        SPEC["Speculation Pass<br/>createDiscSpecializeFusionWithSpeculationPass()"]
    end
    
    subgraph "Backend Code Generation"
        PARALLEL["Parallel Loops<br/>createDiscLhloLegalizeRootsToParallelLoopsPass()"]
        GPU_CG["GPU Codegen<br/>createDiscLowerGpuOpsToNVVMOpsPass()"]
        CPU_CG["CPU Codegen<br/>LLVM IR Generation"]
    end
    
    subgraph "Output"
        KERNEL["GPU Kernels<br/>CreateDiscGpuKernelToBlobPass()"]
        LIB["Runtime Libraries<br/>Shared Objects"]
    end
    
    HLO --> SHAPE
    SHAPE --> FUSION
    FUSION --> BUFF
    BUFF --> LHLO
    LHLO --> SPEC
    SPEC --> PARALLEL
    PARALLEL --> GPU_CG
    PARALLEL --> CPU_CG
    GPU_CG --> KERNEL
    CPU_CG --> LIB
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:246-629](), [tao_compiler/mlir/disc/transforms/passes.h:39-340]()

### Key Transformation Passes

The compilation pipeline consists of several critical transformation phases:

| Pass Category | Key Functions | Purpose |
|---------------|---------------|----------|
| Shape Optimization | `createDiscShapeOptimizationPass()` | Dynamic shape analysis and propagation |
| Fusion | `createDiscFusionPass()` | Operation clustering for performance |
| Bufferization | `createDiscLegalizeToLhloPass()` | Memory management and allocation |
| Specialization | `createDiscSpecializeFusionWithSpeculationPass()` | Hardware-specific optimizations |
| Code Generation | `createDiscLhloLegalizeRootsToParallelLoopsPass()` | Parallel execution lowering |

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:495-564](), [tao_compiler/mlir/disc/transforms/disc_passes.td:155-166]()

## Runtime Abstraction Layer

BladeDISC uses a Runtime Abstraction Layer (RAL) to separate compiler logic from runtime environment specifics, enabling support for multiple deployment scenarios.

### RAL Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        TORCH["PyTorch Applications<br/>torch_blade.optimize()"]
        TF["TensorFlow Applications<br/>disc.enable()"]
    end
    
    subgraph "RAL Interface"
        CTX["Execution Context<br/>disc_ral.context"]
        INJECT["Context Injection<br/>createRalInjectExecutionContextPass()"]
        LAUNCH["Operation Dispatch<br/>disc_ral.launch"]
    end
    
    subgraph "Backend Implementations"
        CUDA["CUDA Context<br/>GPU Execution"]
        CPU["CPU Context<br/>Threading Support"]
        CUSTOM["Custom Kernels<br/>Library Calls"]
    end
    
    subgraph "Resource Management"
        MEM["Memory Management<br/>Allocation Strategies"]
        SYNC["Synchronization<br/>Stream Coordination"]
        CACHE["Kernel Cache<br/>Compiled Code Storage"]
    end
    
    TORCH --> CTX
    TF --> CTX
    CTX --> INJECT
    INJECT --> LAUNCH
    LAUNCH --> CUDA
    LAUNCH --> CPU
    LAUNCH --> CUSTOM
    
    CUDA --> MEM
    CPU --> MEM
    MEM --> SYNC
    SYNC --> CACHE
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:547-550](), [docs/developers/runtime_abstraction_layer.md:1-36]()

## Build System and Development Infrastructure

BladeDISC uses Bazel as its primary build system with comprehensive CI/CD infrastructure for multi-platform support.

### Build Configuration

```mermaid
graph LR
    subgraph "Source Organization"
        DISC["tao_compiler/mlir/disc/<br/>Core Compiler"]
        TORCH["pytorch_blade/<br/>PyTorch Frontend"]
        TF["tensorflow/<br/>TensorFlow Integration"]
    end
    
    subgraph "Build System"
        BAZEL["Bazel BUILD Files<br/>tao_compiler/mlir/disc/BUILD"]
        DEPS["Dependencies<br/>MLIR, LLVM, HLO"]
        CONFIG["Platform Config<br/>CUDA, ROCm, CPU"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions<br/>Multi-platform Testing"]
        DOCKER["Docker Images<br/>Build Environments"]
        TEST["Test Matrix<br/>Framework × Hardware"]
    end
    
    DISC --> BAZEL
    TORCH --> BAZEL
    TF --> BAZEL
    BAZEL --> DEPS
    DEPS --> CONFIG
    CONFIG --> GHA
    GHA --> DOCKER
    DOCKER --> TEST
```

Sources: [tao_compiler/mlir/disc/BUILD:1-32](), [README.md:213-227]()

### Supported Platforms

BladeDISC supports multiple hardware backends and deployment configurations:

| Framework | GPU Support | CPU Support | Special Features |
|-----------|-------------|-------------|------------------|
| PyTorch | CUDA, ROCm, DCU | x86, AArch64 | Dynamo Backend |
| TensorFlow | CUDA, ROCm, DCU | x86, AArch64 | TAO Integration |

The build system handles conditional compilation for different hardware through Bazel configurations like `if_cuda_is_configured` and `if_rocm_is_configured`.

Sources: [tao_compiler/mlir/disc/BUILD:19-26](), [README.md:76-87]()

## Key Features and Capabilities

### Dynamic Shape Support
BladeDISC natively supports dynamic shapes through extended HLO operations and shape constraint IR optimization controlled by environment variables like `DISC_ENABLE_SHAPE_CONSTRAINT_IR`.

### Fusion Strategies  
The system implements multiple fusion strategies including base fusion, stitch fusion, and transform-based fusion, configurable through the `createDiscFusionPass()` parameters.

### Multi-Backend Code Generation
Code generation targets multiple backends through specialized passes like `createDiscLowerGpuOpsToNVVMOpsPass()` for NVIDIA GPUs and `createDiscLowerGpuOpsToROCDLOpsPass()` for AMD GPUs.

Sources: [tao_compiler/mlir/disc/disc_util.cc:207-290](), [tao_compiler/mlir/disc/transforms/passes.h:107-184]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf.py](conf.py)
- [docs/contribution.md](docs/contribution.md)
- [docs/developers/bladedisc_torch_overview.md](docs/developers/bladedisc_torch_overview.md)
- [docs/developers/pass_pipeline.md](docs/developers/pass_pipeline.md)
- [docs/developers/pics/RAL.png](docs/developers/pics/RAL.png)
- [docs/developers/pics/bladedisc_torch_arch.png](docs/developers/pics/bladedisc_torch_arch.png)
- [docs/developers/pics/bladedisc_torch_overview.jpg](docs/developers/pics/bladedisc_torch_overview.jpg)
- [docs/developers/pics/fusion_codegen.png](docs/developers/pics/fusion_codegen.png)
- [docs/developers/pics/pass_pipeline.png](docs/developers/pics/pass_pipeline.png)
- [docs/developers/runtime_abstraction_layer.md](docs/developers/runtime_abstraction_layer.md)
- [docs/html_docs/README.md](docs/html_docs/README.md)
- [docs/pics/dingtalk_support.png](docs/pics/dingtalk_support.png)
- [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp](pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp)
- [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp](pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp)
- [pytorch_blade/tests/disc/ops/test_power.py](pytorch_blade/tests/disc/ops/test_power.py)
- [pytorch_blade/tests/disc/ops/test_scatter.py](pytorch_blade/tests/disc/ops/test_scatter.py)
- [tao_compiler/mlir/disc/BUILD](tao_compiler/mlir/disc/BUILD)
- [tao_compiler/mlir/disc/IR/disc_ral_ops.td](tao_compiler/mlir/disc/IR/disc_ral_ops.td)
- [tao_compiler/mlir/disc/disc_compiler.cc](tao_compiler/mlir/disc/disc_compiler.cc)
- [tao_compiler/mlir/disc/disc_util.cc](tao_compiler/mlir/disc/disc_util.cc)
- [tao_compiler/mlir/disc/disc_util.h](tao_compiler/mlir/disc/disc_util.h)
- [tao_compiler/mlir/disc/transforms/codegen_utils.cc](tao_compiler/mlir/disc/transforms/codegen_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc](tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc)
- [tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_passes.td](tao_compiler/mlir/disc/transforms/disc_passes.td)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h)
- [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc](tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td](tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td)
- [tao_compiler/mlir/disc/transforms/passes.h](tao_compiler/mlir/disc/transforms/passes.h)
- [tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir)
- [tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir](tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir)

</details>



This document provides an overview of BladeDISC's modular system architecture, covering the frontend integration layers, core compilation pipeline, runtime abstraction, and hardware backend support. This page focuses on the high-level architectural components and their interactions.

For detailed information about individual transformation passes, see [Transform Passes](#2.3). For runtime execution details, see [Runtime Abstraction Layer (RAL)](#5.1). For frontend-specific integration, see [PyTorch Blade](#3.1) and [TensorFlow Bridge](#3.2).

## Architectural Overview

BladeDISC implements a layered architecture that separates frontend framework integration, core compilation logic, and backend execution. The system is designed around MLIR infrastructure with custom dialects for deep learning workloads.

## Core System Components

```mermaid
graph TB
    subgraph "Frontend Layer"
        TB["TorchBlade Integration<br/>torch_blade.optimize()"]
        TAO["TAO Bridge<br/>TensorFlow Integration"]
        SA["Shape Analysis<br/>ShapePropagator"]
    end
    
    subgraph "DISC Compiler Core"
        LHL["LowerHLOToLLVM Pipeline<br/>disc_compiler.cc"]
        PM["PassManager<br/>MLIR Infrastructure"]
        DIALECTS["Custom Dialects<br/>mhlo_disc, lmhlo_disc"]
    end
    
    subgraph "Transform Passes"
        FUSION["Fusion Passes<br/>createDiscFusionPass()"]
        CODEGEN["Codegen Utils<br/>codegen_utils.cc"]
        PLACE["Placement Utils<br/>placement_utils.h"]
    end
    
    subgraph "Runtime Layer"
        RAL["Runtime Abstraction<br/>disc_ral namespace"]
        CTX["Execution Context<br/>RalInjectExecutionContextPass"]
        BE["Backend Engines<br/>GPU/CPU/DCU"]
    end
    
    TB --> SA
    TAO --> SA
    SA --> LHL
    LHL --> PM
    PM --> FUSION
    PM --> CODEGEN
    FUSION --> PLACE
    CODEGEN --> RAL
    RAL --> CTX
    CTX --> BE
```

**Sources:** [tao_compiler/mlir/disc/disc_compiler.cc:213-230](), [tao_compiler/mlir/disc/BUILD:206-232](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-380]()

## Compilation Pipeline Architecture

The core compilation process flows through several distinct phases, each implemented as MLIR passes within the `LowerHLOToLLVM` function.

```mermaid
graph TD
    subgraph "Input Processing"
        TORCH["torch::jit::Module"]
        TF["tf.GraphDef"]
    end
    
    subgraph "Frontend Conversion"
        TORCH_ANALYSIS["PropagateTensorShapeOnNode<br/>shape_analysis.cpp"]
        MHLO_CONV["Torch→MHLO Conversion<br/>DiscTorchToMhlo.cpp"]
        TF_CONV["TF→HLO Conversion<br/>TAO Bridge"]
    end
    
    subgraph "Core Transform Pipeline"
        PASSES["Transform Passes<br/>passes.h definitions"]
        FUSION_PASS["createDiscFusionPass()<br/>fusion_utils.cc"]
        SHAPE_OPT["createDiscShapeOptimizationPass()"]
        LOWER_LOOPS["createDiscLhloLegalizeRootsToParallelLoopsPass()"]
    end
    
    subgraph "Backend Codegen"
        GPU_CODEGEN["createDiscLowerGpuOpsToNVVMOpsPass()"]
        CPU_CODEGEN["createDiscToLLVMPass()"]
        KERNEL_GEN["CreateDiscGpuKernelToBlobPass()"]
    end
    
    TORCH --> TORCH_ANALYSIS
    TF --> TF_CONV
    TORCH_ANALYSIS --> MHLO_CONV
    MHLO_CONV --> PASSES
    TF_CONV --> PASSES
    PASSES --> FUSION_PASS
    FUSION_PASS --> SHAPE_OPT
    SHAPE_OPT --> LOWER_LOOPS
    LOWER_LOOPS --> GPU_CODEGEN
    LOWER_LOOPS --> CPU_CODEGEN
    GPU_CODEGEN --> KERNEL_GEN
```

**Sources:** [tao_compiler/mlir/disc/disc_compiler.cc:246-549](), [tao_compiler/mlir/disc/transforms/passes.h:106-109](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:88-97]()

## Frontend Integration Layer

The frontend layer provides framework-specific integration points while converging to common MLIR representations.

| Component | Framework | Key Classes | Entry Point |
|-----------|-----------|-------------|-------------|
| TorchBlade | PyTorch | `ShapePropagator`, `ConvertAtenOp` | `torch_blade.optimize()` |
| TAO Bridge | TensorFlow | `TAOCompilerInput`, `TAOCompiler` | `disc.enable()` |
| Shape Analysis | Both | `PropertyPropBase`, `ShapeConstraintIRAnalysis` | Automatic |

The shape analysis system (`ShapePropagator` class) handles dynamic shape inference across both frontends, using `PropagateTensorShapeOnNode` for node-level propagation.

**Sources:** [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-380](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:89-97]()

## Transform Pass Organization

BladeDISC implements a comprehensive pass pipeline with over 50 transformation passes organized into logical groups:

```mermaid
graph LR
    subgraph "Pass Categories"
        OPT["Optimization Passes<br/>createDiscAlgebraicSimplifierPass<br/>createDiscDotMergePass"]
        FUSION["Fusion Passes<br/>createDiscFusionPass<br/>createDiscSpecializeFusionWithSpeculationPass"]
        LOWER["Lowering Passes<br/>createDiscLhloLegalizeRootsToParallelLoopsPass<br/>createDiscLowerToLibraryCallPass"]
        CODEGEN["Codegen Passes<br/>createDiscToLLVMPass<br/>CreateDiscGpuKernelToBlobPass"]
    end
    
    subgraph "Pass Infrastructure"
        PASSREG["Pass Registration<br/>disc_passes.td"]
        PASSDET["PassDetail.h<br/>Template Definitions"]
        PASSMGR["PassManager<br/>MLIR Framework"]
    end
    
    OPT --> FUSION
    FUSION --> LOWER  
    LOWER --> CODEGEN
    PASSREG --> PASSMGR
    PASSDET --> PASSMGR
```

**Sources:** [tao_compiler/mlir/disc/transforms/passes.h:39-341](), [tao_compiler/mlir/disc/transforms/disc_passes.td:18-422]()

## Runtime Abstraction Layer

The `disc_ral` namespace provides hardware abstraction through a context-based execution model:

```mermaid
graph TB
    subgraph "RAL Core Components"
        INJECT["RalInjectExecutionContextPass<br/>Injects disc_ral.context"]
        LAUNCH["disc_ral.launch Operations<br/>Library Call Abstraction"]
        CTX["Execution Context<br/>Resource Management"]
    end
    
    subgraph "Backend Implementations"
        GPU_CTX["GPU Context<br/>CUDA/ROCm Support"]
        CPU_CTX["CPU Context<br/>Threading Support"]
        DCU_CTX["DCU Context<br/>Hygon DCU Support"]
    end
    
    subgraph "Memory Management"
        ASSIGN["createDiscAssignMemorySpacePass<br/>Memory Space Assignment"]
        ALLOC["Buffer Allocation<br/>memref Operations"]
    end
    
    INJECT --> LAUNCH
    LAUNCH --> CTX
    CTX --> GPU_CTX
    CTX --> CPU_CTX  
    CTX --> DCU_CTX
    ASSIGN --> ALLOC
    ALLOC --> CTX
```

**Sources:** [tao_compiler/mlir/disc/transforms/passes.h:222-225](), [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc:49-51]()

## Build System Architecture

The modular build system uses Bazel with conditional compilation support:

| Build Target | Purpose | Key Dependencies |
|--------------|---------|------------------|
| `disc_compiler` | Main compiler library | `all_passes`, `disc_ral` |
| `all_passes` | Transform pass registry | Individual pass libraries |
| `mlir_hlo_delegate` | MHLO dialect integration | Conditional on `if_torch_disc` |
| `disc_to_llvm` | LLVM lowering support | MLIR LLVM dialects |

The build system supports multiple hardware configurations through conditional compilation flags like `if_cuda_is_configured` and `if_rocm_is_configured`.

**Sources:** [tao_compiler/mlir/disc/BUILD:92-132](), [tao_compiler/mlir/disc/BUILD:206-232]()

## Key Code Entity Relationships

The following table maps architectural concepts to primary implementation classes:

| Architecture Component | Primary Classes/Functions | File Location |
|------------------------|---------------------------|---------------|
| Compilation Pipeline | `LowerHLOToLLVM` | [disc_compiler.cc:213]() |
| Pass Management | `createDiscFusionPass`, `createDiscToLLVMPass` | [passes.h:106-40]() |
| Shape Analysis | `ShapePropagator`, `PropertyPropBase` | [shape_analysis.cpp:376]() |
| Frontend Conversion | `ConvertAtenOp`, `OperatorOp` | [DiscTorchToMhlo.cpp:88]() |
| Runtime Context | `RalInjectExecutionContextPass` | [passes.h:223]() |
| Memory Management | `createDiscAssignMemorySpacePass` | [passes.h:132]() |

**Sources:** [tao_compiler/mlir/disc/disc_compiler.cc:213-230](), [tao_compiler/mlir/disc/transforms/passes.h:39-341](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-380]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pytorch_blade/.bazelrc](pytorch_blade/.bazelrc)
- [pytorch_blade/BUILD.bazel](pytorch_blade/BUILD.bazel)
- [pytorch_blade/WORKSPACE](pytorch_blade/WORKSPACE)
- [pytorch_blade/bazel/build_defs.bzl](pytorch_blade/bazel/build_defs.bzl)
- [pytorch_blade/bazel/torch_mlir/BUILD](pytorch_blade/bazel/torch_mlir/BUILD)
- [pytorch_blade/bazel_build.py](pytorch_blade/bazel_build.py)
- [pytorch_blade/torch_blade_build.py](pytorch_blade/torch_blade_build.py)
- [scripts/python/common_setup.py](scripts/python/common_setup.py)
- [scripts/python/tao_build.py](scripts/python/tao_build.py)
- [tao/BUILD](tao/BUILD)
- [tao/WORKSPACE](tao/WORKSPACE)
- [tao/workspace0.bzl](tao/workspace0.bzl)
- [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl](third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl)
- [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl](third_party/bazel/blade_disc_helper/build_defs.bzl.tpl)
- [third_party/bazel/blade_service_common/blade_service_common_configure.bzl](third_party/bazel/blade_service_common/blade_service_common_configure.bzl)
- [third_party/bazel/onednn/onednn.BUILD.tpl](third_party/bazel/onednn/onednn.BUILD.tpl)
- [third_party/bazel/third_party/blade_gemm.BUILD](third_party/bazel/third_party/blade_gemm.BUILD)

</details>



This page provides a quick start guide for building and using BladeDISC, covering the essential steps to set up the development environment, build the system, and run basic examples. This guide focuses on the practical aspects of getting BladeDISC running on your system.

For detailed information about the system architecture, see [System Architecture](#1.1). For comprehensive build system documentation, see [Build System](#6). For frontend-specific integration details, see [Frontend Integration](#3).

## Prerequisites and Dependencies

BladeDISC requires a specific set of dependencies and environment configurations to build successfully. The build system automatically handles most dependency management through Bazel and Python scripts.

### Required Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.7+ | Build scripts and framework integration |
| GCC | 7.3+ or 7.5+ | Compilation toolchain |
| Bazel | Latest | Primary build system |
| CUDA | 10.0+ or 11.0+ | GPU support (optional) |
| TensorFlow | 2.x | TensorFlow frontend (optional) |
| PyTorch | 1.6+ | PyTorch frontend (optional) |

### Environment Setup

The build process requires setting up a Python virtual environment with the target framework installed:

```bash
# Create virtual environment with TensorFlow or PyTorch
python3 -m venv /path/to/venv
source /path/to/venv/bin/activate
pip install tensorflow>=2.0  # or pytorch>=1.6
```

**Sources:** [scripts/python/common_setup.py:389-427](), [scripts/python/tao_build.py:818-847]()

## Build Workflow

BladeDISC uses a multi-stage build process orchestrated by Python scripts that configure and invoke Bazel builds for different components.

### Main Build Process

```mermaid
flowchart TD
    subgraph "Entry Points"
        MainScript["tao_build.py main()"]
        BladeScript["pytorch_blade/bazel_build.py"]
    end
    
    subgraph "Configuration Stage"
        ParseArgs["parse_args()"]
        PrepareEnv["prepare_env()"]
        ConfigBridge["configure_bridge()"]
        ConfigCompiler["configure_compiler()"]
    end
    
    subgraph "Build Stage"
        BuildCompiler["build_tao_compiler()"]
        BuildBridge["build_tao_bridge()"]
        BazelBuild["BazelBuild.run()"]
    end
    
    subgraph "Output Artifacts"
        CompilerMain["tao_compiler_main"]
        DiscOpt["disc-opt"]
        TaoOps["libtao_ops.so"]
        TorchBlade["libtorch_blade.so"]
    end
    
    MainScript --> ParseArgs
    BladeScript --> BazelBuild
    ParseArgs --> PrepareEnv
    PrepareEnv --> ConfigBridge
    ConfigBridge --> ConfigCompiler
    ConfigCompiler --> BuildCompiler
    BuildCompiler --> BuildBridge
    BuildBridge --> CompilerMain
    BuildCompiler --> DiscOpt
    BuildBridge --> TaoOps
    BazelBuild --> TorchBlade
```

### Quick Build Commands

For TensorFlow integration:
```bash
# Configure and build TAO compiler and bridge
python3 scripts/python/tao_build.py /path/to/venv \
    --bridge-gcc=7.5 --compiler-gcc=7.5 \
    --stage=all
```

For PyTorch integration:
```bash
# Build PyTorch Blade frontend
cd pytorch_blade
python3 bazel_build.py \
    --torch_version=1.12.0 \
    --torch_dir=/path/to/torch \
    --cuda_version=11.6
```

**Sources:** [scripts/python/tao_build.py:850-915](), [pytorch_blade/bazel_build.py:195-284]()

## Component Build Configuration

The build system uses a hierarchical configuration approach with multiple `.bazelrc` files and environment-specific settings.

### Build Configuration Flow

```mermaid
flowchart LR
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        ArgParser["Command Line Args"]
        ConfigFiles[".bazelrc Files"]
    end
    
    subgraph "Configuration Processors"
        CommonSetup["common_setup.py"]
        BladeHelper["blade_disc_helper_configure"]
        TorchConfig["torch_configure"]
    end
    
    subgraph "Generated Configs"
        BazelrcGen[".bazelrc_gen"]
        BuildDefs["build_defs.bzl"]
        WorkspaceConfig["WORKSPACE configs"]
    end
    
    subgraph "Build Targets"
        TaoCompilerTargets["//decoupling:tao_compiler_main<br/>//mlir/disc:disc-opt"]
        TaoBridgeTargets["//:libtao_ops.so"]
        TorchBladeTargets["//pytorch_blade:libtorch_blade.so<br/>//pytorch_blade:_torch_blade.so"]
    end
    
    EnvVars --> CommonSetup
    ArgParser --> CommonSetup
    ConfigFiles --> BladeHelper
    CommonSetup --> BazelrcGen
    BladeHelper --> BuildDefs
    TorchConfig --> WorkspaceConfig
    
    BazelrcGen --> TaoCompilerTargets
    BuildDefs --> TaoBridgeTargets
    WorkspaceConfig --> TorchBladeTargets
```

### Key Configuration Classes

The build system uses several key classes to manage the build process:

- `TorchBladeBuild`: Base class for PyTorch frontend builds
- `BazelBuild`: Inherits from `TorchBladeBuild`, handles Bazel-specific build logic
- `StageTiming`: Tracks and reports build stage performance

**Sources:** [pytorch_blade/torch_blade_build.py:34-84](), [pytorch_blade/bazel_build.py:51-194](), [scripts/python/common_setup.py:27-78]()

## Development Workflow

### Stage-based Development

The build system supports incremental development through stage-specific builds:

| Stage | Command | Purpose |
|-------|---------|---------|
| `configure` | `--stage=configure` | Set up build configuration only |
| `build` | `--stage=build` | Build all components |
| `build_tao_compiler` | `--stage=build_tao_compiler` | Build core compiler only |
| `build_tao_bridge` | `--stage=build_tao_bridge` | Build TensorFlow bridge only |
| `test` | `--stage=test` | Run all test suites |
| `package` | `--stage=package` | Create release packages |

### Hardware-specific Builds

BladeDISC supports multiple hardware targets through conditional compilation:

```bash
# CPU-only build
python3 tao_build.py /path/to/venv --cpu_only --bridge-gcc=7.5 --compiler-gcc=7.5

# CUDA GPU build (default)
python3 tao_build.py /path/to/venv --bridge-gcc=7.5 --compiler-gcc=7.5

# ROCm AMD GPU build
python3 tao_build.py /path/to/venv --rocm --bridge-gcc=7.5 --compiler-gcc=7.5

# DCU build
python3 tao_build.py /path/to/venv --dcu --bridge-gcc=7.5 --compiler-gcc=7.5
```

**Sources:** [scripts/python/tao_build.py:684-815](), [scripts/python/common_setup.py:684-725]()

## Basic Usage Examples

### Using the DISC Compiler Tools

After building, several command-line tools become available:

```bash
# MLIR optimization tool
./tao_compiler/bazel-bin/mlir/disc/disc-opt --help

# Transform pattern tool  
./tao_compiler/bazel-bin/mlir/disc/tools/disc-transform/disc-transform --help

# Replay tool for debugging
./tao_compiler/bazel-bin/mlir/disc/tools/disc-replay/disc-replay-main --help
```

### Testing the Build

The build system includes comprehensive test suites:

```bash
# Run all tests
python3 tao_build.py /path/to/venv --stage=test --no-build-for-test

# Run specific test categories
python3 tao_build.py /path/to/venv --stage=test_tao_compiler --no-build-for-test
python3 tao_build.py /path/to/venv --stage=test_tao_bridge_cpp --no-build-for-test
```

### PyTorch Integration Testing

For PyTorch Blade:

```bash
cd pytorch_blade
python3 bazel_build.py --torch_version=1.12.0 --torch_dir=/path/to/torch
# Run tests
python3 -c "import torch_blade; print('Successfully imported torch_blade')"
```

**Sources:** [scripts/python/tao_build.py:343-441](), [pytorch_blade/bazel_build.py:260-307]()

## Troubleshooting Common Issues

### Build Environment Issues

1. **GCC Version Mismatch**: Ensure `--bridge-gcc` and `--compiler-gcc` match your system
2. **Virtual Environment**: Verify the venv contains the correct TensorFlow/PyTorch version
3. **CUDA Path Issues**: Set `TF_CUDA_HOME` if CUDA is not in `/usr/local/cuda`

### Configuration Cache

The build system caches configuration in several files:
- [scripts/ci/.tao_ci_conf]() - GCC configuration cache
- [scripts/ci/.disc_conf]() - General build configuration cache

Clear these files if you encounter configuration-related build failures.

**Sources:** [scripts/python/tao_build.py:109-126](), [scripts/python/common_setup.py:726-740]()

## Next Steps

After successfully building BladeDISC:

1. **Core Compiler**: Learn about the compilation pipeline at [Compilation Pipeline](#2.1)
2. **Frontend Integration**: Integrate with your framework using [PyTorch Blade](#3.1) or [TensorFlow Bridge](#3.2)
3. **Optimization**: Explore optimization strategies at [Optimization Engine](#4)
4. **Development Tools**: Use debugging tools documented in [DISC Optimization Tools](#8.1)
5. **Advanced Features**: Explore custom operations and extensions at [Advanced Topics](#9)

For detailed build system configuration and cross-platform support, see [Build System](#6).

---

# Page: Core Compiler (DISC)

# Core Compiler (DISC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao/third_party/mkldnn/BUILD](tao/third_party/mkldnn/BUILD)
- [tao_compiler/mlir/disc/BUILD](tao_compiler/mlir/disc/BUILD)
- [tao_compiler/mlir/disc/disc_compiler.cc](tao_compiler/mlir/disc/disc_compiler.cc)
- [tao_compiler/mlir/disc/disc_compiler.h](tao_compiler/mlir/disc/disc_compiler.h)
- [tao_compiler/mlir/disc/disc_compiler_main.cc](tao_compiler/mlir/disc/disc_compiler_main.cc)
- [tao_compiler/mlir/disc/disc_util.cc](tao_compiler/mlir/disc/disc_util.cc)
- [tao_compiler/mlir/disc/disc_util.h](tao_compiler/mlir/disc/disc_util.h)
- [tao_compiler/mlir/disc/tests/mlir_test.cc](tao_compiler/mlir/disc/tests/mlir_test.cc)
- [tao_compiler/mlir/disc/transforms/disc_convert_const_to_ral.cc](tao_compiler/mlir/disc/transforms/disc_convert_const_to_ral.cc)
- [tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc](tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc)
- [tao_compiler/mlir/disc/transforms/disc_passes.td](tao_compiler/mlir/disc/transforms/disc_passes.td)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h)
- [tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td](tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td)
- [tao_compiler/mlir/disc/transforms/passes.h](tao_compiler/mlir/disc/transforms/passes.h)
- [tao_compiler/mlir/disc/transforms/tests/disc-const-to-ral.mlir](tao_compiler/mlir/disc/transforms/tests/disc-const-to-ral.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir](tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir)
- [third_party/bazel/acl/acl_makefile.patch](third_party/bazel/acl/acl_makefile.patch)

</details>



The Core Compiler (DISC) is the central compilation engine of BladeDISC that transforms high-level operations (HLO) into optimized machine code. It implements a multi-stage compilation pipeline using MLIR (Multi-Level Intermediate Representation) infrastructure to progressively lower operations from tensor-level abstractions to hardware-specific implementations.

For information about frontend integration with PyTorch and TensorFlow, see [Frontend Integration](#3). For details about the Runtime Abstraction Layer, see [Runtime System](#5).

## Compilation Pipeline Architecture

The DISC compiler implements a sophisticated multi-pass compilation pipeline that transforms input programs through several intermediate representations before generating optimized code for target hardware.

### High-Level Compilation Flow

```mermaid
flowchart TD
    HLO["HLO Operations<br/>(mhlo dialect)"] --> SHAPE["Shape Analysis<br/>& Optimization"]
    SHAPE --> FUSION["Fusion Analysis<br/>& Optimization"] 
    FUSION --> LHLO["Buffer Assignment<br/>& LHLO Generation"]
    LHLO --> CODEGEN["Hardware-Specific<br/>Code Generation"]
    CODEGEN --> GPU_PATH["GPU Path"]
    CODEGEN --> CPU_PATH["CPU Path"]
    GPU_PATH --> GPU_LLVM["GPU LLVM IR<br/>(NVVM/ROCDL)"]
    CPU_PATH --> CPU_LLVM["CPU LLVM IR"]
    GPU_LLVM --> GPU_BIN["GPU Binary<br/>(PTX/CUBIN)"]
    CPU_LLVM --> CPU_BIN["CPU Binary<br/>(Shared Library)"]
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:213-732]()

### Pass Management Structure

The compilation pipeline is orchestrated by the `LowerHLOToLLVM` function, which configures and executes a series of transformation passes through MLIR's PassManager infrastructure.

```mermaid
flowchart LR
    subgraph "Pass Categories"
        ANALYSIS["Analysis Passes<br/>• Shape Propagation<br/>• Placement Analysis"]
        TRANSFORM["Transformation Passes<br/>• Fusion<br/>• Rewriting<br/>• Specialization"]
        LOWERING["Lowering Passes<br/>• HLO → LHLO<br/>• LHLO → Loops<br/>• Loops → LLVM"]
    end
    
    ANALYSIS --> TRANSFORM
    TRANSFORM --> LOWERING
    
    subgraph "Key Pass Classes"
        DISC_PASSES["DiscPassIncGen"]
        MHLO_PASSES["MhloDiscPassIncGen"]
    end
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:246-732](), [tao_compiler/mlir/disc/transforms/passes.h:39-341]()

## Core Transformation Passes

### Shape and Type Optimization

The compiler performs extensive shape analysis and optimization to handle dynamic shapes efficiently:

| Pass Name | Purpose | Implementation |
|-----------|---------|----------------|
| `DiscShapePropagatePass` | Propagates known shape information | [disc_compiler.cc:248]() |
| `DiscShapeSimplifierPass` | Simplifies shape computations | [disc_compiler.cc:276]() |
| `DiscShapeOptimizationPass` | Advanced shape optimizations | [disc_compiler.cc:280]() |

### Fusion Engine

The fusion system is a critical component that combines operations to reduce memory traffic and improve performance:

```mermaid
flowchart TB
    subgraph "Fusion Strategy Selection"
        BASE["Base Strategy<br/>(fusion_utils.cc)"]
        STITCH["Stitch Strategy<br/>(GPU-optimized)"]
        TRANSFORM["Transform-based<br/>(MLIR schedules)"]
    end
    
    subgraph "Fusion Types"
        LOOP["Loop Fusion<br/>(Element-wise ops)"]
        INPUT["Input Fusion<br/>(Producer-consumer)"]
        REDUCTION["Reduction Fusion<br/>(Row/Column reductions)"]
    end
    
    BASE --> LOOP
    STITCH --> INPUT
    TRANSFORM --> REDUCTION
    
    subgraph "Implementation"
        FUSION_PASS["DiscFusionPass"]
        SPECULATION["SpecializeFusionWithSpeculation"]
        INLINE["InputInlineFusionPass"]
    end
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:495-496](), [tao_compiler/mlir/disc/transforms/passes.h:107-109]()

### Memory Management and Bufferization

The compiler transforms tensor operations into explicit memory operations:

```mermaid
flowchart TD
    TENSOR["Tensor Operations"] --> BUFFERIZE["Bufferization Passes"]
    BUFFERIZE --> MEMREF["MemRef Operations"]
    MEMREF --> ASSIGN["Memory Space Assignment"]
    ASSIGN --> DEALLOC["Buffer Deallocation"]
    
    subgraph "Key Components"
        ASSIGN_PASS["DiscAssignMemorySpacePass"]
        BUFFER_PASS["DiscBufferDeallocationPass"]
        MEMREF_CANON["DiscMemrefCanonicalizerPass"]
    end
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:458](), [tao_compiler/mlir/disc/disc_compiler.cc:545]()

## Hardware-Specific Code Generation

### GPU Code Generation Pipeline

For GPU targets, the compiler generates CUDA/ROCm compatible code:

```mermaid
flowchart TD
    LHLO["LHLO Operations"] --> PARALLEL["Parallel Loop Generation"]
    PARALLEL --> GPU_MAPPING["GPU Thread Mapping"]
    GPU_MAPPING --> KERNEL_OUTLINE["Kernel Outlining"]
    KERNEL_OUTLINE --> GPU_DIALECT["GPU Dialect Ops"]
    GPU_DIALECT --> NVVM_ROCDL["NVVM/ROCDL Lowering"]
    NVVM_ROCDL --> PTX_CUBIN["PTX/CUBIN Generation"]
    
    subgraph "GPU-Specific Passes"
        TILE["ParallelLoopTiling"]
        COLLAPSE["ParallelLoopCollapsing"]
        MAP["GpuMapParallelLoops"]
        OUTLINE["GpuKernelOutlining"]
    end
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:617-628](), [tao_compiler/mlir/disc/disc_compiler.cc:651-684]()

### CPU Code Generation Pipeline

For CPU targets, the compiler generates optimized multi-threaded code:

```mermaid
flowchart TD
    LHLO["LHLO Operations"] --> CPU_PARALLEL["CPU Parallel Mapping"]
    CPU_PARALLEL --> OUTLINE_CPU["CPU Kernel Outlining"]
    OUTLINE_CPU --> LLVM_LOWERING["LLVM IR Generation"]
    LLVM_LOWERING --> OPTIMIZATION["LLVM Optimizations"]
    OPTIMIZATION --> SHARED_LIB["Shared Library"]
    
    subgraph "CPU Optimization Options"
        FAST_MATH["Fast Math Levels<br/>(0-4)"]
        VECTORIZATION["Vector Width<br/>(128/256/512)"]
        THREADING["Multi-threading<br/>Support"]
    end
```

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:632-636](), [tao_compiler/mlir/disc/disc_util.h:47-76]()

## Pass Registration and Infrastructure

### Pass Definition System

The compiler uses MLIR's TableGen infrastructure to define passes:

```mermaid
flowchart LR
    subgraph "Pass Definition Files"
        DISC_TD["disc_passes.td<br/>(Core passes)"]
        MHLO_TD["mhlo_disc_passes.td<br/>(MHLO-specific)"]
    end
    
    subgraph "Generated Headers"
        DISC_INC["disc_passes.h.inc"]
        MHLO_INC["mhlo_disc_passes.h.inc"]
    end
    
    subgraph "Pass Implementation"
        PASSES_H["passes.h<br/>(Pass declarations)"]
        PASS_DETAIL["PassDetail.h<br/>(Implementation details)"]
    end
    
    DISC_TD --> DISC_INC
    MHLO_TD --> MHLO_INC
    DISC_INC --> PASSES_H
    MHLO_INC --> PASSES_H
    PASSES_H --> PASS_DETAIL
```

Sources: [tao_compiler/mlir/disc/transforms/disc_passes.td:18-589](), [tao_compiler/mlir/disc/BUILD:71-89]()

### Configuration and Options

The compilation process is controlled through the `DISCLoweringOptions` structure:

| Option Category | Key Parameters | Purpose |
|----------------|----------------|----------|
| Code Generation Mode | `kCpuCentric`, `kGpuCentric` | Target hardware selection |
| GPU Options | `cc_major`, `cc_minor`, `sm_count` | GPU architecture specifics |
| CPU Options | `fast_math_level`, `vector_width` | CPU optimization levels |

Sources: [tao_compiler/mlir/disc/disc_compiler.h:27-90]()

## Utility Systems

### Compiler Utilities

The `disc_util` module provides essential utilities for the compilation process:

```mermaid
flowchart TB
    subgraph "Memory Analysis"
        SMALL_BUF["IsSmallBuffer()"]
        CONST_MEM["isConstantMemRef()"]
        ROOT_MEM["getRootMemRef()"]
    end
    
    subgraph "Shape Utilities"
        SHAPE_VALUES["getShapeValues()"]
        CAST_MEMREF["CastMemRefTo()"]
        VIEW_LIKE["createViewLike()"]
    end
    
    subgraph "Optimization Flags"
        TRANSFORM_SCHED["useTransformSchedule()"]
        STITCH_ENABLED["isStitchEnabled()"]
        FUSION_ENABLED["isCompIntensFusionEnabled()"]
    end
    
    subgraph "Code Generation"
        ELEMENT_TYPE["getLhloOpsElementType()"]
        RESULT_OPERANDS["getNumResultOperands()"]
        OPTIMIZATION["makeOptimizingTransformer()"]
    end
```

Sources: [tao_compiler/mlir/disc/disc_util.h:99-191](), [tao_compiler/mlir/disc/disc_util.cc:38-556]()

The Core Compiler (DISC) serves as the sophisticated engine that transforms high-level tensor operations into highly optimized machine code, leveraging MLIR's extensible infrastructure to support multiple hardware targets while maintaining a clean separation between analysis, transformation, and code generation phases.

---

# Page: Compilation Pipeline

# Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/pytorch_blade/compiler/mlir/runtime/BUILD](pytorch_blade/pytorch_blade/compiler/mlir/runtime/BUILD)
- [tao_compiler/mlir/disc/BUILD](tao_compiler/mlir/disc/BUILD)
- [tao_compiler/mlir/disc/disc_compiler.cc](tao_compiler/mlir/disc/disc_compiler.cc)
- [tao_compiler/mlir/disc/disc_util.cc](tao_compiler/mlir/disc/disc_util.cc)
- [tao_compiler/mlir/disc/disc_util.h](tao_compiler/mlir/disc/disc_util.h)
- [tao_compiler/mlir/disc/tests/BUILD](tao_compiler/mlir/disc/tests/BUILD)
- [tao_compiler/mlir/disc/tools/disc-replay/BUILD](tao_compiler/mlir/disc/tools/disc-replay/BUILD)
- [tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc](tao_compiler/mlir/disc/transforms/disc_duplicate_computation_for_fusion.cc)
- [tao_compiler/mlir/disc/transforms/disc_passes.td](tao_compiler/mlir/disc/transforms/disc_passes.td)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.h)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.h)
- [tao_compiler/mlir/disc/transforms/mhlo_decomp_rewriters.cc](tao_compiler/mlir/disc/transforms/mhlo_decomp_rewriters.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td](tao_compiler/mlir/disc/transforms/mhlo_disc_passes.td)
- [tao_compiler/mlir/disc/transforms/passes.h](tao_compiler/mlir/disc/transforms/passes.h)
- [tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/disc-duplicate-computation-for-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/mhlo_decomp_rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/mhlo_decomp_rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir](tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation.mlir)
- [tao_compiler/mlir/ral/BUILD](tao_compiler/mlir/ral/BUILD)
- [tao_compiler/mlir/ral/collective.h](tao_compiler/mlir/ral/collective.h)

</details>



The compilation pipeline is the core component of BladeDISC that transforms high-level operations (HLO) from frontend frameworks into optimized LLVM IR. This document covers the `LowerHLOToLLVM` pipeline implementation, its major transformation phases, and the orchestration of optimization passes for both CPU and GPU backends.

For information about MLIR dialects and custom operations used in this pipeline, see [MLIR Dialects and Operations](#2.2). For details about individual transformation passes, see [Transform Passes](#2.3).

## Pipeline Overview

The compilation pipeline is implemented as a sequential series of MLIR transformation passes that progressively lower the abstraction level from HLO operations to LLVM IR. The main entry point is the `LowerHLOToLLVM` function in [tao_compiler/mlir/disc/disc_compiler.cc:213-730]().

```mermaid
graph TB
    subgraph "Input Processing"
        TF["TensorFlow HLO"]
        PT["PyTorch MHLO"]
    end
    
    subgraph "Frontend Normalization"
        SA["Shape Analysis"]
        DC["Decomposition"]
        SC["Shape Constraints"]
    end
    
    subgraph "High-Level Optimizations"
        AS["Algebraic Simplification"]
        DS["Dot Rewriting"]
        QO["Quantization Opts"]
        EC["Element Type Conversion"]
    end
    
    subgraph "Placement & Memory"
        PL["Placer Pass"]
        MS["Memory Space Assignment"]
        BF["Bufferization"]
    end
    
    subgraph "Fusion & Scheduling"
        FU["Fusion Pass"]
        SP["Specialization"]
        OS["Op Scheduling"]
    end
    
    subgraph "Code Generation"
        LG["Loop Generation"]
        KO["Kernel Outlining"]
        LLV["LLVM Lowering"]
    end
    
    TF --> SA
    PT --> SA
    SA --> DC
    DC --> SC
    SC --> AS
    AS --> DS
    DS --> QO
    QO --> EC
    EC --> PL
    PL --> MS
    MS --> BF
    BF --> FU
    FU --> SP
    SP --> OS
    OS --> LG
    LG --> KO
    KO --> LLV
```

**Pipeline Flow Diagram**

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:213-730]()

## Pipeline Configuration

The compilation pipeline is configured through the `DISCLoweringOptions` structure and various environment variables. Key configuration parameters include:

- **GPU/CPU Mode**: Controlled by `options.mode` (`CodeGenMode::kGpuCentric` or CPU-centric)
- **Shape Constraint IR**: Enabled/disabled via `useShapeConstraintIR()` function
- **Fusion Strategy**: Base, stitch, or transform-based strategies
- **Optimization Levels**: Various experimental optimizations can be enabled

```mermaid
graph LR
    subgraph "Configuration Sources"
        ENV["Environment Variables"]
        OPT["DISCLoweringOptions"]
        CTX["MLIRContext"]
    end
    
    subgraph "Pipeline Parameters"
        MODE["GPU/CPU Mode"]
        SHAPE["Shape Constraint IR"]
        FUSION["Fusion Strategy"]
        QUANT["Quantization Options"]
    end
    
    ENV --> MODE
    ENV --> SHAPE
    ENV --> FUSION
    OPT --> MODE
    OPT --> QUANT
    CTX --> FUSION
```

**Configuration Flow**

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:185-212](), [tao_compiler/mlir/disc/disc_util.cc:207-290]()

## Major Pipeline Phases

### Phase 1: Frontend Processing and Shape Analysis

The pipeline begins with frontend-specific processing to normalize input from different frameworks and perform shape analysis.

**Key Passes:**
- `createDiscAlgebraicSimplifierPass()` - Basic algebraic optimizations
- `createDiscShapePropagatePass()` - Shape information propagation  
- `createDiscCollectiveOpsRewriterPass()` - Collective operation transformations
- `createDiscMhloDecompositionRewriterPass()` - MHLO operation decomposition

```mermaid
graph TB
    INPUT["Input HLO"] --> ALG["DiscAlgebraicSimplifierPass"]
    ALG --> SHAPE["DiscShapePropagatePass"]
    SHAPE --> INLINE["Inliner Pass"]
    INLINE --> COLL["DiscCollectiveOpsRewriterPass"]
    COLL --> DECOMP["DiscMhloDecompositionRewriterPass"]
    DECOMP --> CANON["Canonicalizer + CSE"]
```

**Frontend Processing Phase**

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:246-260]()

### Phase 2: High-Level Optimizations

This phase performs domain-specific optimizations on HLO operations before lowering.

**Key Components:**
- **Quantization Processing**: Fake quantization conversion and quantize/dequantize lowering
- **Dot Operation Optimization**: Matrix multiplication rewriting and merging
- **Element Type Conversion**: Automatic mixed precision (AMP) transformations
- **Sparse Operations**: Dense-to-sparse transformations when enabled

```mermaid
graph LR
    subgraph "Quantization Path"
        FQ["DiscConvertFakeQuantOpPass"]
        QLO["DiscLowerQuantizeAndDequantizePass"]
        FQ --> QLO
    end
    
    subgraph "Dot Optimization Path"  
        DR["DiscDotRewriterPass"]
        DM["DiscDotMergePass"]
        DR --> DM
    end
    
    subgraph "Type Conversion Path"
        ETC["DiscElementTypeConverterPass"]
        AMP["AMP Configuration"]
        AMP --> ETC
    end
```

**High-Level Optimization Phases**

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:261-376]()

### Phase 3: Placement and Memory Management

This phase determines device placement for operations and assigns memory spaces.

**Core Passes:**
- `createDiscMarkShapeCalcOpPass()` - Mark shape calculation operations
- `createPlacerPass()` - Device placement decisions
- `createDiscAssignMemorySpacePass()` - Memory space assignment

**GPU-Specific Considerations:**
- Operations are placed on GPU by default when `gpu_enabled = true`
- Shape calculations are typically placed on CPU
- Memory spaces are assigned based on device placement

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:334-458]()

### Phase 4: Fusion and Specialization

The fusion phase groups operations into efficient computational kernels.

```mermaid
graph TB
    subgraph "Fusion Strategy Selection"
        BASE["Base Strategy"]
        STITCH["Stitch Strategy"] 
        TRANSFORM["Transform-based Strategy"]
    end
    
    subgraph "Fusion Pipeline"
        PRE["Pre-fusion Optimization"]
        FUSE["DiscFusionPass"]
        SPEC["DiscSpecializeFusionWithSpeculationPass"]
        POST["Post-fusion Cleanup"]
    end
    
    BASE --> PRE
    STITCH --> PRE
    TRANSFORM --> PRE
    PRE --> FUSE
    FUSE --> SPEC
    SPEC --> POST
```

**Fusion Pipeline Architecture**

**Key Fusion Passes:**
- `createDiscFusionPass()` - Main operation fusion logic
- `createDiscSpecializeFusionWithSpeculationPass()` - Performance specialization
- `createDiscFuseSplatConstPass()` - Constant fusion optimization

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:476-520]()

### Phase 5: Loop Generation and Kernel Outlining

This phase converts fused operations into parallel loops and outlines GPU kernels.

**CPU Path:**
- `createDiscLhloLegalizeRootsToParallelLoopsPass()` - Convert to parallel loops
- `createDiscCpuMapParallelLoopPass()` - CPU-specific scheduling
- `createDiscOutlineCpuKernelPass()` - CPU kernel outlining

**GPU Path:**
- `createDiscLhloLegalizeRootsToParallelLoopsPass()` - Convert to parallel loops
- `createDiscParallelLoopCollapsingPass()` - Loop dimension reduction
- `createParallelLoopTilingPass()` - Loop tiling for GPU blocks
- `createGpuKernelOutliningPass()` - GPU kernel extraction

```mermaid
graph TB
    LHLO["LHLO Operations"] --> LOOPS["LhloLegalizeRootsToParallelLoops"]
    
    LOOPS --> CPU_BRANCH{{"CPU Backend"}}
    LOOPS --> GPU_BRANCH{{"GPU Backend"}}
    
    CPU_BRANCH --> CPU_MAP["DiscCpuMapParallelLoopPass"]
    CPU_MAP --> CPU_OUT["DiscOutlineCpuKernelPass"]
    
    GPU_BRANCH --> GPU_COLLAPSE["DiscParallelLoopCollapsingPass"]
    GPU_COLLAPSE --> GPU_TILE["ParallelLoopTilingPass"]
    GPU_TILE --> GPU_MAP["GpuMapParallelLoopsPass"]
    GPU_MAP --> GPU_OUT["GpuKernelOutliningPass"]
```

**Backend-Specific Code Generation**

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:560-638]()

### Phase 6: Final LLVM Lowering

The final phase converts the low-level operations to LLVM IR.

**GPU Kernel Processing:**
- `createDiscLowerGpuOpsToNVVMOpsPass()` - NVIDIA GPU lowering
- `createDiscLowerGpuOpsToROCDLOpsPass()` - AMD GPU lowering  
- `CreateDiscGpuKernelToBlobPass()` - Kernel compilation to binary

**Host Code Processing:**
- `createDiscToLLVMPass()` - General LLVM dialect lowering
- Standard MLIR conversion passes for built-in dialects

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:675-730]()

## Pass Manager Configuration

The pipeline uses an MLIR `PassManager` with specific configuration for debugging and timing:

```cpp
PassManager pm(m.getContext());
pm.enableTiming(timing);
pm.getContext()->disableMultithreading();
```

**Debug Configuration:**
- IR printing is enabled when `VLOG_IS_ON(1)` is true
- Timing information is collected for performance analysis
- Multithreading is disabled for deterministic execution

**Pass Dependencies:**
Passes are registered with their required dialects through the `getDependentDialects()` method, ensuring proper dialect loading order.

Sources: [tao_compiler/mlir/disc/disc_compiler.cc:221-245]()

## Backend Specialization

The compilation pipeline adapts its behavior based on the target backend:

| Backend | Key Differences |
|---------|----------------|
| **GPU** | GPU-specific fusion strategies, kernel outlining, NVVM/ROCDL lowering |
| **CPU** | Multi-threading support, CPU-specific parallel loop mapping |
| **Quantized** | INT8/FP16 optimizations, fake quantization processing |

**Environment Variable Controls:**
- `DISC_ENABLE_STITCH` - Enable stitch fusion strategy
- `DISC_ENABLE_TRANSFORM_SCHEDULE` - Enable transform-based scheduling
- `DISC_ENABLE_COMPUTE_INTENSIVE_FUSE` - Enable compute-intensive fusion
- `TAO_MLIR_ENABLE_AMP` - Enable automatic mixed precision

Sources: [tao_compiler/mlir/disc/disc_util.cc:272-330](), [tao_compiler/mlir/disc/disc_compiler.cc:350-410]()

---

# Page: MLIR Dialects and Operations

# MLIR Dialects and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll)
- [tao_compiler/mlir/disc/IR/hlo_disc_enums.td](tao_compiler/mlir/disc/IR/hlo_disc_enums.td)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc](tao_compiler/mlir/disc/IR/hlo_disc_ops.cc)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.h](tao_compiler/mlir/disc/IR/hlo_disc_ops.h)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.td](tao_compiler/mlir/disc/IR/hlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td](tao_compiler/mlir/disc/IR/lhlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir)
- [tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir](tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir)
- [tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc](tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc)
- [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc](tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc)
- [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h](tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h)
- [tao_compiler/mlir/disc/transforms/lower_tf.cc](tao_compiler/mlir/disc/transforms/lower_tf.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir](tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir](tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir)
- [third_party/bazel/acl/acl_gemm_hybrid_indirect.patch](third_party/bazel/acl/acl_gemm_hybrid_indirect.patch)

</details>



This page documents the custom MLIR dialects and operations used in BladeDISC's core compiler. It covers the HLO DISC and LHLO DISC dialects, their operations, and the transformation infrastructure between them. For information about the overall compilation pipeline, see [Compilation Pipeline](#2.1). For details on transform passes that operate on these dialects, see [Transform Passes](#2.3).

## Overview

BladeDISC extends the standard HLO/LHLO dialects with two custom dialects that provide specialized operations for deep learning workloads:

- **mhlo_disc**: High-level tensor operations (HLO DISC)
- **lmhlo_disc**: Low-level buffer operations (LHLO DISC)

These dialects support quantization, sparse operations, device placement, and custom calls while maintaining compatibility with the broader XLA ecosystem.

```mermaid
graph TB
    subgraph "High-Level Dialects"
        mhlo["mhlo (Standard HLO)"]
        mhlo_disc["mhlo_disc (HLO DISC)"]
    end
    
    subgraph "Low-Level Dialects"
        lmhlo["lmhlo (Standard LHLO)"]
        lmhlo_disc["lmhlo_disc (LHLO DISC)"]
    end
    
    subgraph "Transformation Infrastructure"
        hlo_to_lhlo["HloToLhloOpConverter"]
        disc_legalize["DiscHloLegalizeToLhlo"]
        mapping["HloToLhloOpImpl"]
    end
    
    mhlo --> lmhlo
    mhlo_disc --> lmhlo_disc
    mhlo_disc --> hlo_to_lhlo
    hlo_to_lhlo --> lmhlo_disc
    disc_legalize --> hlo_to_lhlo
    mapping --> hlo_to_lhlo
```

**DISC Dialect Architecture**

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:28-31](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td:29-32](), [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:381-391]()

## HLO DISC Dialect (mhlo_disc)

The `mhlo_disc` dialect extends standard HLO with operations specifically designed for BladeDISC's optimization strategies. It operates on tensor values and supports dynamic shapes.

### Core Operation Categories

```mermaid
graph LR
    subgraph "mhlo_disc Operations"
        subgraph "Data Movement"
            H2DOp["H2DOp"]
            D2HOp["D2HOp"]
        end
        
        subgraph "Quantization"
            FakeQuantOp["FakeQuantOp"]
            QuantizeOp["QuantizeOp"] 
            DequantizeOp["DequantizeOp"]
        end
        
        subgraph "Quantized Compute"
            QuantizedDotGeneralOp["QuantizedDotGeneralOp"]
            QuantizedDynamicConvOp["QuantizedDynamicConvOp"]
        end
        
        subgraph "Sparse Operations"
            SparseReshapeOp["SparseReshapeOp"]
            SparseFillEmptyRowsOp["SparseFillEmptyRowsOp"]
            SparseSegmentReductionOp["SparseSegmentReductionOp"]
        end
        
        subgraph "Custom & Utilities"
            CustomCallOp["CustomCallOp"]
            CustomCallV2Op["CustomCallV2Op"]
            ArgsMutationOp["ArgsMutationOp"]
            WhereOp["WhereOp"]
        end
    end
```

**HLO DISC Operation Categories**

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:43-409]()

### Key Operations

| Operation | Purpose | Key Features |
|-----------|---------|--------------|
| `H2DOp` / `D2HOp` | Host-device data transfer | Pure operations with same input/output types |
| `QuantizeOp` / `DequantizeOp` | Quantization conversions | Per-tensor and per-channel support |
| `FakeQuantOp` | Training quantization simulation | Maintains floating-point precision |
| `QuantizedDotGeneralOp` | Quantized matrix multiplication | Supports batching and custom dimension numbers |
| `CustomCallV2Op` | External function calls | Layout specification and device placement |

### Quantization Operations

The dialect provides comprehensive quantization support with operations for both training and inference:

```mermaid
graph TD
    Input["tensor<f32>"] --> FakeQuant["FakeQuantOp"]
    FakeQuant --> Output1["tensor<f32>"]
    
    Input --> Quantize["QuantizeOp"]
    Quantize --> QuantTensor["tensor<i8>"]
    QuantTensor --> Dequantize["DequantizeOp"]
    Dequantize --> Output2["tensor<f32>"]
    
    subgraph "Quantization Parameters"
        Scale["scale: tensor<f32>"]
        ZeroPoint["zero_point: tensor<i32>"]
        Axis["axis: tensor<xi64>"]
        MinMax["quant_min/max: i64"]
    end
    
    Scale --> FakeQuant
    Scale --> Quantize
    Scale --> Dequantize
```

**Quantization Operation Flow**

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:186-242](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:120-346]()

## LHLO DISC Dialect (lmhlo_disc)

The `lmhlo_disc` dialect provides buffer-based versions of HLO DISC operations, used in the final stages of compilation where memory layout and allocation are explicit.

### Buffer Operation Structure

All LHLO DISC operations follow a consistent pattern:
- Input buffers marked with `MemRead`
- Output buffers marked with `MemWrite`  
- Inherit from `LHLODISC_Op` base class
- Implement `LmhloStructuredInterface`

### Key Operations

| LHLO Operation | HLO Counterpart | Memory Effects |
|----------------|-----------------|----------------|
| `lmhlo_disc.h2d` | `mhlo_disc.h2d` | Read input, write output |
| `lmhlo_disc.custom_call` | `mhlo_disc.custom_call` | Variable segments for args/outputs |
| `lmhlo_disc.quantized_dot_general` | `mhlo_disc.quantized_dot_general` | Multiple scale/zero-point inputs |
| `lmhlo_disc.custom_call_v2` | `mhlo_disc.custom_call_v2` | Variadic buffer results |

### Custom Call Operations

The dialect supports two versions of custom calls:

```mermaid
graph TB
    subgraph "CustomCallOp (V1)"
        v1_args["Variadic<LHLO_BufferOrIndexBuffer> args"]
        v1_output["Variadic<LHLO_BufferOrIndexBuffer> output"]
        v1_attrs["call_target_name, backend_config"]
    end
    
    subgraph "CustomCallV2Op"
        v2_args["Variadic<LHLO_BufferOrIndexBuffer> args"]
        v2_results["Variadic<LHLO_BufferOrIndexBuffer> results"]
        v2_attrs["device, placements, layouts"]
    end
    
    v1_args --> Processing1["AttrSizedOperandSegments"]
    v2_args --> Processing2["Direct Variadic Results"]
```

**Custom Call Operation Variants**

Sources: [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td:62-113]()

## Transformation Pipeline

The transformation from HLO DISC to LHLO DISC follows a structured pattern using MLIR's conversion infrastructure.

### HLO to LHLO Conversion

```mermaid
graph TB
    subgraph "Conversion Infrastructure"
        ConversionTarget["ConversionTarget"]
        TypeConverter["BufferizeTypeConverter"] 
        PatternSet["RewritePatternSet"]
    end
    
    subgraph "Operation Converters"
        HloToLhloOpConverter["HloToLhloOpConverter<T>"]
        CustomCallConverter["CustomCallOpConverter"]
        CustomCallV2Converter["HloToLhloCustomCallOpV2Converter"]
    end
    
    subgraph "Conversion Process"
        ConvertResults["ConvertResults()"]
        InsertAlloc["InsertAlloc() / InsertDynamicAlloc()"]
        ReplaceOp["rewriter.replaceOp()"]
    end
    
    ConversionTarget --> HloToLhloOpConverter
    TypeConverter --> HloToLhloOpConverter
    PatternSet --> HloToLhloOpConverter
    
    HloToLhloOpConverter --> ConvertResults
    ConvertResults --> InsertAlloc
    InsertAlloc --> ReplaceOp
```

**HLO to LHLO Conversion Pipeline**

### Conversion Patterns

The conversion process uses several specialized patterns:

| Converter | Purpose | Key Features |
|-----------|---------|--------------|
| `HloToLhloOpConverter<T>` | Generic template converter | Handles memory allocation and type conversion |
| `CustomCallOpConverter` | Standard custom call conversion | Converts to `CustomCallV2Op` with layout attributes |
| `HloToLhloCustomCallOpV2Converter` | Direct V2 custom call conversion | Preserves all layout and placement information |
| `TieShapeOpConverter` | Shape constraint handling | Casts memrefs with dynamic dimensions |

Sources: [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:145-179](), [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:421-443]()

### Memory Management

The conversion process handles both static and dynamic shape tensors:

```mermaid
graph LR
    StaticShape["Static Shape Tensor"] --> InsertAlloc["InsertAlloc()"]
    DynamicShape["Dynamic Shape Tensor"] --> InferShape["InferShapedTypeOpInterface"]
    InferShape --> ReifyShapes["reifyReturnTypeShapes()"]
    ReifyShapes --> InsertDynamicAlloc["InsertDynamicAlloc()"]
    
    InsertAlloc --> MemRef1["memref.alloc"]
    InsertDynamicAlloc --> MemRef2["memref.alloc with dynamic dims"]
```

**Memory Allocation Strategy**

Sources: [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:62-143]()

## Operation Mapping

The mapping between HLO and LHLO operations is defined using template specialization:

```cpp
template <typename HloOpTy>
struct HloToLhloOpImpl {
  using Type = std::false_type;
};

// Specializations for each operation
MAP_HLO_TO_LHLO(H2DOp);
MAP_HLO_TO_LHLO(QuantizedDotGeneralOp);
// ... etc
```

This provides compile-time type safety and ensures consistent mapping between dialects.

Sources: [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h:27-50]()

## Verification and Constraints

Both dialects implement comprehensive verification to ensure correctness:

### Quantization Constraints
- Scale and zero-point tensors must have matching ranks
- Axis specification must match quantization parameter dimensions  
- Per-tensor vs per-channel quantization validation

### Shape Constraints
- Sparse operations require specific input tensor ranks
- Matrix operations validate dimension compatibility
- Dynamic shape operations check rank consistency

### Custom Call Constraints
- Layout strings must match operand/result counts
- Device placement specifications must be valid
- Backend configuration must be properly formatted

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:120-139](), [tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir:1-340]()

---

# Page: Transform Passes

# Transform Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/IR/lhlo_disc_ops.cc](tao_compiler/mlir/disc/IR/lhlo_disc_ops.cc)
- [tao_compiler/mlir/disc/IR/rng_uniform_custom_call_op.cc](tao_compiler/mlir/disc/IR/rng_uniform_custom_call_op.cc)
- [tao_compiler/mlir/disc/IR/topk_custom_call_op.cc](tao_compiler/mlir/disc/IR/topk_custom_call_op.cc)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kinput.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kinput.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kloop.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kloop.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch_test2.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch_test2.mlir)
- [tao_compiler/mlir/disc/tests/regression/reshape_fusion_cpu.cc](tao_compiler/mlir/disc/tests/regression/reshape_fusion_cpu.cc)
- [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc](tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc](tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc](tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.h](tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.h)
- [tao_compiler/mlir/disc/transforms/dot_rewriter.cc](tao_compiler/mlir/disc/transforms/dot_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/placement_utils.cc](tao_compiler/mlir/disc/transforms/placement_utils.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-lower-to-library-call.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lower-to-library-call.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-shape-optimization.mlir](tao_compiler/mlir/disc/transforms/tests/disc-shape-optimization.mlir)
- [tao_compiler/mlir/disc/transforms/tests/dot_rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/dot_rewriter.mlir)

</details>



Transform passes in BladeDISC are a collection of MLIR transformation passes that optimize and lower high-level operations to more efficient representations. These passes form the core of the DISC compilation pipeline, converting operations from HLO dialect through various intermediate representations down to library calls and hardware-specific code.

For information about the overall compilation pipeline, see [Compilation Pipeline](#2.1). For details about MLIR dialects used by these passes, see [MLIR Dialects and Operations](#2.2).

## Overview

Transform passes in BladeDISC operate on MLIR operations and implement various optimization strategies including shape analysis, operation fusion, and lowering to external library calls. The passes are implemented using MLIR's pattern rewriting infrastructure and are organized into several categories based on their functionality.

## Transform Pass Architecture

```mermaid
graph TD
    subgraph "Transform Pass Categories"
        SO["Shape Optimization Passes"]
        LL["Library Lowering Passes"] 
        OR["Operation Rewriters"]
        FP["Fusion Passes"]
    end
    
    subgraph "Core Infrastructure"
        PR["PatternRewriter"]
        PM["PassManager"]
        UM["SymbolicDimMgr"]
        PU["placement_utils"]
    end
    
    subgraph "Key Passes"
        DSO["DiscShapeOptimizationPass"]
        DLL["DiscLowerToLibraryCallPass"]
        DR["DotRewriter"]
        TP["TransformPasses"]
    end
    
    SO --> DSO
    LL --> DLL
    OR --> DR
    
    DSO --> UM
    DLL --> PU
    DR --> PR
    
    PM --> DSO
    PM --> DLL 
    PM --> DR
```

**Transform Pass Architecture**

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:1-50](), [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:1-60](), [tao_compiler/mlir/disc/transforms/dot_rewriter.cc:1-50]()

## Key Transform Passes

### Shape Optimization Pass

The `DiscShapeOptimizationPass` is a comprehensive transformation pass that performs shape analysis and optimization on tensor operations. It operates in multiple stages to materialize shape computation and optimize shape-related operations.

```mermaid
graph LR
    subgraph "Stage 1: Shape Materialization"
        IST["insertTieShapeOnValue"] --> TSO["TieShapeOp"]
        ESO["ExpandShapeOfOpPattern"] --> TFE["tensor.from_elements"]
        DSI["DimOfShapedTypeOpInterface"] --> TE["tensor.extract"]
    end
    
    subgraph "Stage 2: Shape Analysis"
        SCIA["ShapeComputationIRAnalysis"] --> SDM["SymbolicDimMgr"]
        SDM --> SDP["SymbolicDimProduct"]
        SDP --> PEM["ProductEqualityMap"]
    end
    
    subgraph "Canonicalization Patterns"
        DTSO["DimOfTieShapeOpCanonicalizationPattern"]
        EECO["ExtractElementOfConcatOpCanonicalizationPattern"] 
        EERO["ExtractElementOfReshapeOpCanonicalizationPattern"]
        SICO["ScalarizeIndexCastOpCanonicalizationPattern"]
    end
    
    TSO --> SCIA
    TFE --> SCIA
    TE --> SCIA
```

**Shape Optimization Pass Pipeline**

The pass implements several key patterns:

- **TieShapeOp Insertion**: Creates `disc_shape.tie_shape` operations to associate tensor values with their dimension sizes
- **Shape Tensor Scalarization**: Converts small shape tensors to scalar operations for better optimization
- **Symbolic Dimension Management**: Uses `SymbolicDimMgr` to track relationships between dimension sizes

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:56-147](), [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:675-743]()

### Library Lowering Pass

The `DiscLowerToLibraryCallPass` converts high-level operations to `disc_ral.dispatch` calls that interface with external libraries. This pass handles device placement and operation-specific lowering strategies.

```mermaid
graph TD
    subgraph "Operation Converters"
        DGC["DotGeneralLikeConverter"]
        CC["ConvConverter"] 
        CLC["CopyLikeOpConvertor"]
        TC["TransposeConverter"]
        CCO["CustomCallOpConvertor"]
    end
    
    subgraph "Dispatch Infrastructure"
        CTX["GetContextValueFromFunctionArguments"]
        SH["GetDefaultStreamHandle"]
        DO["DispatchOp"]
    end
    
    subgraph "External Libraries"
        GEMM["ral_gemm"]
        CONV["ral_conv"]
        TRANSPOSE["ral_transpose"]
        CUSTOM["custom_target"]
    end
    
    DGC --> CTX
    CC --> CTX
    CLC --> CTX
    TC --> CTX
    CCO --> CTX
    
    CTX --> DO
    SH --> DO
    
    DO --> GEMM
    DO --> CONV  
    DO --> TRANSPOSE
    DO --> CUSTOM
```

**Library Lowering Pass Architecture**

Key converter patterns include:

- **DotGeneralLikeConverter**: Converts `mhlo.dot_general` operations to GEMM library calls
- **ConvConverter**: Handles convolution operations with metadata encoding
- **CopyLikeOpConverter**: Optimizes copy operations by replacing them with reference increments
- **CustomCallOpConvertor**: Dispatches custom operations to registered handlers

Sources: [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:76-87](), [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:196-271](), [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:550-657]()

### Dot Operation Rewriter

The `DotRewriter` pass optimizes dot (matrix multiplication) operations by converting them to more efficient forms and folding transpose operations.

```mermaid
graph LR
    subgraph "Dot Rewriting Patterns"
        DTC["DotToDotGeneralConvert"]
        DGC["DotGeneralConvert"] 
        TFC["TransposeFoldingConvert"]
    end
    
    subgraph "Operation Types"
        DOT["mhlo.DotOp"]
        DOTGEN["mhlo.DotGeneralOp"]
        TRANS["mhlo.TransposeOp"]
    end
    
    subgraph "Optimized Forms"
        MM["Matrix Multiplication"]
        VV["Vector-Vector Product"]
        MV["Matrix-Vector Product"]
    end
    
    DOT --> DTC
    DTC --> DOTGEN
    
    DOTGEN --> DGC
    DGC --> MM
    DGC --> VV
    DGC --> MV
    
    TRANS --> TFC
    TFC --> DOTGEN
```

**Dot Operation Rewriting Pipeline**

The rewriter handles several transformation patterns:

- **Vector/Matrix Conversions**: Automatically inserts unsqueeze/squeeze operations for vector-matrix multiplications
- **Transpose Folding**: Eliminates transpose operations by adjusting dot dimension numbers
- **Batching Dimension Handling**: Preserves batching semantics while optimizing the core computation

Sources: [tao_compiler/mlir/disc/transforms/dot_rewriter.cc:77-112](), [tao_compiler/mlir/disc/transforms/dot_rewriter.cc:118-308](), [tao_compiler/mlir/disc/transforms/dot_rewriter.cc:311-400]()

## Transform Pass Infrastructure

### Pattern Rewriting Framework

Transform passes in BladeDISC leverage MLIR's pattern rewriting infrastructure through several key components:

```mermaid
graph TD
    subgraph "Pattern Infrastructure"
        ORP["OpRewritePattern<T>"]
        PR["PatternRewriter"] 
        GPS["GreedyPatternRewriteDriver"]
        FRS["FrozenRewritePatternSet"]
    end
    
    subgraph "Shape Optimization Utils"
        SDM["SymbolicDimMgr"]
        SDP["SymbolicDimProduct"]
        SOM["ShapeOptimizationPatterns"]
    end
    
    subgraph "Placement Utils"
        PU["placement_utils::isGpuMemRef"]
        SC["getShapeCalcOperandList"]
        PP["parseEntryFunctionInputPlacements"]
    end
    
    ORP --> GPS
    PR --> GPS
    GPS --> FRS
    
    SDM --> SDP
    SOM --> ORP
    
    PU --> PR
    SC --> PU
    PP --> PU
```

**Transform Pass Infrastructure Components**

- **SymbolicDimMgr**: Manages symbolic dimensions and their equality relationships for shape analysis
- **placement_utils**: Provides utilities for determining device placement and memory space attributes
- **Pattern Libraries**: Collections of rewrite patterns organized by functionality

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc:95-133](), [tao_compiler/mlir/disc/transforms/placement_utils.cc:54-58](), [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:632-673]()

## Pass Execution and Dependencies

Transform passes are executed through MLIR's pass manager with carefully ordered dependencies to ensure correctness and optimal results.

### Canonicalization Integration

Many transform passes integrate with MLIR's canonicalization framework to apply local optimizations:

- **Shape Optimization**: Runs custom canonicalization patterns alongside standard MLIR patterns
- **Operation Folding**: Automatically folds constant operations and simplifies expressions  
- **Dead Code Elimination**: Removes unused operations after transformations

### Device-Specific Optimizations

The transform passes include device-aware optimizations:

- **GPU Memory Detection**: Uses `placement_utils::isGpuMemRef()` to identify GPU tensors
- **Stream Management**: Inserts synchronization calls for GPU operations
- **Library Selection**: Chooses appropriate library implementations based on device placement

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:656-673](), [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:88-106](), [tao_compiler/mlir/disc/transforms/placement_utils.cc:213-231]()

---

# Page: Frontend Integration

# Frontend Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp](pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp)
- [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp](pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp)
- [pytorch_blade/tests/disc/ops/test_power.py](pytorch_blade/tests/disc/ops/test_power.py)
- [pytorch_blade/tests/disc/ops/test_scatter.py](pytorch_blade/tests/disc/ops/test_scatter.py)
- [tao/tao_bridge/common.cc](tao/tao_bridge/common.cc)
- [tao/tao_bridge/common.h](tao/tao_bridge/common.h)
- [tao/tao_bridge/common_test.cc](tao/tao_bridge/common_test.cc)
- [tao/tao_bridge/kernels/tao_compilation_cache.cc](tao/tao_bridge/kernels/tao_compilation_cache.cc)
- [tao/tao_bridge/kernels/tao_compilation_cache.h](tao/tao_bridge/kernels/tao_compilation_cache.h)
- [tao/tao_bridge/mlir/mlir_executable.cc](tao/tao_bridge/mlir/mlir_executable.cc)
- [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc](tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc)
- [tao/tao_bridge/tao_compilation_result.proto](tao/tao_bridge/tao_compilation_result.proto)
- [tao/tao_bridge/tf/defs.cc](tao/tao_bridge/tf/defs.cc)
- [tao/tao_bridge/tf/defs.h](tao/tao_bridge/tf/defs.h)
- [tao/tao_bridge/tf/xla_cluster_util.cc](tao/tao_bridge/tf/xla_cluster_util.cc)
- [tao/tao_bridge/tf/xla_op_registry.cc](tao/tao_bridge/tf/xla_op_registry.cc)
- [tao_compiler/mlir/disc/IR/disc_ral_ops.td](tao_compiler/mlir/disc/IR/disc_ral_ops.td)
- [tao_compiler/mlir/disc/transforms/codegen_utils.cc](tao_compiler/mlir/disc/transforms/codegen_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc](tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir)

</details>



This document describes how BladeDISC integrates with frontend deep learning frameworks to enable compilation of computational graphs. BladeDISC provides frontend integration for PyTorch through TorchBlade and TensorFlow through the TAO Bridge, converting framework-specific representations into the compiler's internal MLIR-based intermediate representation.

For information about the core compilation pipeline that processes these converted representations, see [Core Compiler (DISC)](#2). For details about runtime execution after compilation, see [Runtime System](#5).

## System Architecture

```mermaid
graph TB
    subgraph "PyTorch Frontend"
        TSM["TorchScript Models"]
        DYN["Dynamo Models"] 
        TSA["TorchScript Analysis"]
        SA["Shape Analysis<br/>(ShapePropagator)"]
    end
    
    subgraph "TensorFlow Frontend"
        GD["GraphDef Models"]
        MFC["MarkForCompilationPassImpl"]
        TAO["TAO Bridge"]
    end
    
    subgraph "Operation Filtering"
        TMW["TorchMlirWhiteList"]
        OPF["Operation Filters"]
    end
    
    subgraph "MLIR Conversion"
        T2M["Torch→MHLO<br/>(ConvertAtenOp)"]
        TF2H["TF→HLO<br/>(Standard Pipeline)"]
        DCO["DiscDecomposeComplexOps"]
    end
    
    subgraph "Shape & Type System"
        TP["Type Propagation"]
        SI["Shape Inference"]
        DA["Dynamic Analysis"]
    end
    
    subgraph "Core Compiler"
        HLO["HLO Dialect"]
        DISC["DISC Pipeline"]
    end
    
    TSM --> TSA
    DYN --> TSA
    TSA --> SA
    SA --> TMW
    
    GD --> MFC
    MFC --> TAO
    TAO --> OPF
    
    TMW --> T2M
    OPF --> TF2H
    T2M --> DCO
    DCO --> HLO
    TF2H --> HLO
    
    SA --> TP
    TP --> SI
    SI --> DA
    DA --> HLO
    
    HLO --> DISC
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-379](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:93-140](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:40-193](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:54-98]()

## PyTorch Integration Architecture

```mermaid
graph TB
    subgraph "PyTorch Input Processing"
        JIT["torch.jit.script"]
        DYN["torch.compile<br/>(Dynamo)"]
        TS["TorchScript IR"]
    end
    
    subgraph "Shape Analysis Pipeline"
        SA_MAIN["ShapePropagator::propagateNode"]
        PA_BASE["PropertyPropBase"]
        NODE_PROC["Node Processing<br/>(processIf, processLoop)"]
        TYPE_INF["Type Inference"]
    end
    
    subgraph "Operation Support"
        WHITE_LIST["GetTorchMlirWhiteList()"]
        IS_SUPPORTED["IsTorchMlirSupported()"]
        OP_FILTER["TorchMlirOpFilter"]
    end
    
    subgraph "MLIR Conversion"
        CONV_ATEN["ConvertAtenOp<T>"]
        DECOMPOSE["DiscDecomposeComplexOps"]
        TORCH_TO_MHLO["TorchToMhlo Pipeline"]
    end
    
    subgraph "Output"
        MHLO_IR["MHLO IR"]
    end
    
    JIT --> TS
    DYN --> TS
    TS --> SA_MAIN
    SA_MAIN --> PA_BASE
    PA_BASE --> NODE_PROC
    NODE_PROC --> TYPE_INF
    
    TS --> WHITE_LIST
    WHITE_LIST --> IS_SUPPORTED
    IS_SUPPORTED --> OP_FILTER
    
    TYPE_INF --> CONV_ATEN
    OP_FILTER --> CONV_ATEN
    CONV_ATEN --> DECOMPOSE
    DECOMPOSE --> TORCH_TO_MHLO
    TORCH_TO_MHLO --> MHLO_IR
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-379](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:26-37](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:76-85]()

The PyTorch integration follows a multi-stage pipeline starting with TorchScript IR analysis. The `ShapePropagator` class performs comprehensive shape and type analysis on the computational graph, while the operation filtering system determines which operations can be compiled by BladeDISC.

## TensorFlow Integration Architecture  

```mermaid
graph TB
    subgraph "TensorFlow Input"
        GRAPHDEF["GraphDef"]
        FUNCLIB["FunctionLibraryDefinition"]
    end
    
    subgraph "Clustering Pipeline"
        MARK_IMPL["MarkForCompilationPassImpl"]
        FIND_CANDIDATES["FindCompilationCandidates()"]
        BUILD_CLUSTERS["BuildInitialClusterSet()"]
        CONTRACT_EDGES["RunEdgeContractionLoop()"]
    end
    
    subgraph "Compilation Analysis"
        DEADNESS["DeadnessAnalysis"]
        RESOURCE_SAFETY["ResourceOperationSafetyAnalysis"] 
        DEVICE_COMPAT["Device Compatibility"]
    end
    
    subgraph "Cluster Management"
        CLUSTER_CLASS["Cluster"]
        CLUSTER_MERGE["Cluster::Merge()"]
        CLUSTER_VALIDATE["ShouldCompileCluster()"]
    end
    
    subgraph "Output Generation"
        CREATE_CLUSTERS["CreateClusters()"]
        XLA_CLUSTER_ATTR["_XlaCluster Attributes"]
    end
    
    GRAPHDEF --> MARK_IMPL
    FUNCLIB --> MARK_IMPL
    MARK_IMPL --> FIND_CANDIDATES
    FIND_CANDIDATES --> BUILD_CLUSTERS
    BUILD_CLUSTERS --> CONTRACT_EDGES
    
    CONTRACT_EDGES --> DEADNESS
    CONTRACT_EDGES --> RESOURCE_SAFETY
    CONTRACT_EDGES --> DEVICE_COMPAT
    
    DEADNESS --> CLUSTER_CLASS
    RESOURCE_SAFETY --> CLUSTER_CLASS
    DEVICE_COMPAT --> CLUSTER_CLASS
    CLUSTER_CLASS --> CLUSTER_MERGE
    CLUSTER_MERGE --> CLUSTER_VALIDATE
    
    CLUSTER_VALIDATE --> CREATE_CLUSTERS
    CREATE_CLUSTERS --> XLA_CLUSTER_ATTR
```

Sources: [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:93-140](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:145-255](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:302-308]()

The TensorFlow integration uses the `MarkForCompilationPassImpl` class to identify and cluster operations suitable for compilation. This process involves sophisticated analysis of deadness predicates, resource variable safety, and device compatibility to determine valid compilation boundaries.

## Shape Analysis and Type Propagation

The shape analysis system is critical for frontend integration, enabling the compiler to understand tensor shapes and data types throughout the computational graph.

### Shape Propagation Pipeline

| Component | Class/Function | Purpose |
|-----------|----------------|---------|
| Base Framework | `PropertyPropBase` | Abstract base for property propagation |
| Shape Propagator | `ShapePropagator` | Concrete implementation for shape analysis |
| Node Processing | `propagateNode()` | Per-node shape inference |
| Control Flow | `processIf()`, `processLoop()` | Handle conditional and loop constructs |
| Type Merging | `mergeTypes()` | Unify types across control flow paths |

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:153-169](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:171-197](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:627-872]()

### Key Shape Analysis Functions

The shape analysis implementation handles several critical scenarios:

- **Dynamic Shapes**: Uses `ShapeSymbol` to represent unknown dimensions at compile time
- **Broadcasting**: Implements tensor broadcasting rules through `broadcastBinary()` 
- **Control Flow**: Propagates shapes through `If` and `Loop` constructs with type unification
- **Representative Values**: Creates sample tensors via `representativeValue()` for shape inference

```mermaid
graph LR
    subgraph "Shape Symbol System"
        SS["ShapeSymbol"]
        STATIC["fromStaticSize()"]
        DYNAMIC["newSymbol()"]
    end
    
    subgraph "Type Propagation"
        MERGE["mergeTypes()"]
        UNIFY["unifyTypes()"]
        APPLY["applyTypes()"]
    end
    
    subgraph "Representative Execution"
        REP_VAL["representativeValue()"]
        RUN_OP["PropagateShapeOnNodeByRunningIt()"]
        EMPTY_TENSOR["at::empty_strided()"]
    end
    
    SS --> STATIC
    SS --> DYNAMIC
    STATIC --> MERGE
    DYNAMIC --> MERGE
    MERGE --> UNIFY
    UNIFY --> APPLY
    
    REP_VAL --> EMPTY_TENSOR
    EMPTY_TENSOR --> RUN_OP
    RUN_OP --> MERGE
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:71-81](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:128-144](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:382-410](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:480-517]()

## Operation Support and Filtering

Frontend integration requires careful filtering of operations to ensure only supported operations reach the compiler pipeline.

### PyTorch Operation Whitelist

The PyTorch integration uses a comprehensive whitelist system defined in `GetTorchMlirWhiteList()`:

| Operation Category | Examples | Support Status |
|-------------------|----------|----------------|
| Basic Arithmetic | `aten::add`, `aten::mul`, `aten::div` | Full Support |
| Tensor Manipulation | `aten::reshape`, `aten::transpose`, `aten::view` | Full Support |
| Neural Network | `aten::conv2d`, `aten::linear`, `aten::batch_norm` | Full Support |
| Activation Functions | `aten::relu`, `aten::gelu`, `aten::sigmoid` | Full Support |
| Reduction Operations | `aten::sum`, `aten::mean`, `aten::max` | Full Support |
| Control Primitives | `prim::Constant`, `prim::ListConstruct` | Full Support |

Sources: [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:40-193]()

### Operation Filtering Logic

```mermaid
graph TB
    subgraph "Input Analysis"
        NODE["torch::jit::Node"]
        SCHEMA["node.maybeSchema()"]
        KIND["node.kind()"]
    end
    
    subgraph "Filtering Decision"
        IS_SUPPORTED["IsTorchMlirSupported()"]
        WHITE_LIST_CHECK["GetTorchMlirWhiteList().find()"]
        PRIM_CHECK["node.kind().is_prim()"]
    end
    
    subgraph "Environment Overrides"
        WHITE_ENV["TORCH_MHLO_OP_WHITE_LIST"]
        BLACK_ENV["TORCH_MHLO_OP_BLACK_LIST"]
        FINAL_LIST["Final Whitelist"]
    end
    
    NODE --> SCHEMA
    NODE --> KIND
    SCHEMA --> IS_SUPPORTED
    KIND --> IS_SUPPORTED
    IS_SUPPORTED --> WHITE_LIST_CHECK
    IS_SUPPORTED --> PRIM_CHECK
    
    WHITE_LIST_CHECK --> WHITE_ENV
    PRIM_CHECK --> WHITE_ENV
    WHITE_ENV --> BLACK_ENV
    BLACK_ENV --> FINAL_LIST
```

Sources: [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:26-37](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:174-183]()

## MLIR Conversion Patterns

The frontend integration culminates in MLIR conversion patterns that transform framework-specific operations into the compiler's internal representation.

### PyTorch to MHLO Conversion

Key conversion patterns include:

- **`ConvertAtenOp<OperatorOp>`**: Handles generic PyTorch operators like `einsum` and `broadcast_in_dim`
- **`ConvertAtenBinaryBroadcastOp`**: Manages binary operations with broadcasting semantics  
- **`ConvertAtenUnaryOp`**: Converts unary operations like activations and math functions
- **`ConvertAtenExtractOp`**: Handles tensor indexing and item extraction

Sources: [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:88-97](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:188-220](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:247-263]()

### Complex Operation Decomposition

The `DiscDecomposeComplexOps` pass handles decomposition of complex PyTorch operations into simpler primitives:

```mermaid
graph LR
    subgraph "Complex Operations"
        SPLIT["aten.split"]
        CHUNK["aten.chunk"] 
        SELU["aten.selu"]
        GLU["aten.glu"]
        CONV1D["aten.conv1d"]
    end
    
    subgraph "Decomposition Results"
        SLICE_OPS["Multiple aten.slice"]
        ELEM_OPS["Elementwise Operations"]
        CONV_OP["aten.convolution"]
        SIGMOID_MUL["aten.sigmoid + aten.mul"]
    end
    
    SPLIT --> SLICE_OPS
    CHUNK --> SLICE_OPS
    SELU --> ELEM_OPS
    GLU --> SIGMOID_MUL
    CONV1D --> CONV_OP
```

Sources: [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:104-172](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:237-267](), [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:268-288]()

The frontend integration system ensures that deep learning frameworks can seamlessly interface with BladeDISC's compilation pipeline, providing comprehensive shape analysis, operation filtering, and MLIR conversion capabilities.

---

# Page: PyTorch Blade

# PyTorch Blade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/torchbench.yml](.github/workflows/torchbench.yml)
- [pytorch_blade/benchmark/TorchBench/requirements_cuda.txt](pytorch_blade/benchmark/TorchBench/requirements_cuda.txt)
- [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp](pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp)
- [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp](pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp)
- [pytorch_blade/tests/disc/ops/test_power.py](pytorch_blade/tests/disc/ops/test_power.py)
- [pytorch_blade/tests/disc/ops/test_scatter.py](pytorch_blade/tests/disc/ops/test_scatter.py)
- [pytorch_blade/tests/disc/test_dynamo.py](pytorch_blade/tests/disc/test_dynamo.py)
- [pytorch_blade/tests/quantization/test_data_prepare.py](pytorch_blade/tests/quantization/test_data_prepare.py)
- [pytorch_blade/tests/test_passes.py](pytorch_blade/tests/test_passes.py)
- [pytorch_blade/torch_blade/__init__.py](pytorch_blade/torch_blade/__init__.py)
- [pytorch_blade/torch_blade/config.py](pytorch_blade/torch_blade/config.py)
- [pytorch_blade/torch_blade/dynamo/__init__.py](pytorch_blade/torch_blade/dynamo/__init__.py)
- [pytorch_blade/torch_blade/dynamo/monkey_patch.py](pytorch_blade/torch_blade/dynamo/monkey_patch.py)
- [pytorch_blade/torch_blade/exporter.py](pytorch_blade/torch_blade/exporter.py)
- [pytorch_blade/torch_blade/optimization.py](pytorch_blade/torch_blade/optimization.py)
- [pytorch_blade/torch_blade/pass_manager.py](pytorch_blade/torch_blade/pass_manager.py)
- [tao_compiler/mlir/disc/IR/disc_ral_ops.td](tao_compiler/mlir/disc/IR/disc_ral_ops.td)
- [tao_compiler/mlir/disc/transforms/codegen_utils.cc](tao_compiler/mlir/disc/transforms/codegen_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc](tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir)

</details>



PyTorch Blade provides the frontend integration layer for BladeDISC, enabling seamless optimization of PyTorch models through TorchScript compilation and PyTorch Dynamo backend registration. This document covers the PyTorch-specific components, APIs, and integration mechanisms within the BladeDISC compiler ecosystem.

For information about the core compilation pipeline and MLIR transformations, see [Core Compiler (DISC)](#2). For runtime execution and hardware abstraction, see [Runtime System](#5).

## Architecture Overview

PyTorch Blade serves as the primary interface between PyTorch frameworks and the BladeDISC compilation infrastructure. It provides model export capabilities, optimization passes, and backend registration for both TorchScript and PyTorch Dynamo execution paths.

### PyTorch Blade System Architecture

```mermaid
graph TB
    subgraph "PyTorch Application Layer"
        APP["PyTorch Models<br/>nn.Module/ScriptModule"]
        DYNAMO_APP["@torch.compile<br/>Decorated Functions"]
    end
    
    subgraph "PyTorch Blade Frontend"
        OPTIMIZE["optimize()<br/>torch_blade.optimization"]
        EXPORT["export()<br/>torch_blade.exporter"]
        CONFIG["Config<br/>torch_blade.config"]
    end
    
    subgraph "Compilation Pathways"
        TORCHSCRIPT["TorchScript Path<br/>ScriptModule"]
        DYNAMO_BACKEND["Dynamo Backend<br/>aot_disc/disc"]
        PASS_MANAGER["PassManager<br/>_optimize_common()"]
    end
    
    subgraph "Analysis & Transformation"
        SHAPE_ANALYSIS["ShapePropagator<br/>shape_analysis.cpp"]
        OP_FILTER["TorchMlirOpFilter<br/>torch_mlir_op_filter.cpp"]
        TORCH_MLIR["TorchToMhlo<br/>DiscTorchToMhlo.cpp"]
    end
    
    subgraph "BladeDISC Integration"
        DISC_CONTEXT["DiscContext<br/>default_disc_context()"]
        MLIR_COMPILER["MLIR Compilation<br/>DISC Pipeline"]
    end
    
    APP --> OPTIMIZE
    DYNAMO_APP --> DYNAMO_BACKEND
    OPTIMIZE --> EXPORT
    OPTIMIZE --> CONFIG
    EXPORT --> TORCHSCRIPT
    DYNAMO_BACKEND --> PASS_MANAGER
    TORCHSCRIPT --> PASS_MANAGER
    PASS_MANAGER --> SHAPE_ANALYSIS
    PASS_MANAGER --> OP_FILTER
    SHAPE_ANALYSIS --> TORCH_MLIR
    OP_FILTER --> TORCH_MLIR
    TORCH_MLIR --> DISC_CONTEXT
    DISC_CONTEXT --> MLIR_COMPILER
```

Sources: [pytorch_blade/torch_blade/__init__.py:1-84](), [pytorch_blade/torch_blade/optimization.py:1-100](), [pytorch_blade/torch_blade/dynamo/__init__.py:1-222]()

## Core Components

### Configuration System

The `Config` class provides a comprehensive configuration interface for controlling optimization behavior, compilation targets, and runtime parameters.

```mermaid
graph TB
    subgraph "Config Class Structure"
        CONFIG_CTX["ConfigContext<br/>Context Manager"]
        CONFIG["Config<br/>Main Configuration"]
        OPT_PIPELINES["OptPipelines<br/>Pipeline Registry"]
    end
    
    subgraph "Configuration Categories"
        PRECISION["Precision Settings<br/>enable_fp16, enable_int8"]
        DEVICE["Device Settings<br/>enable_force_to_cuda"]
        SHAPE["Shape Settings<br/>enable_static_shape, annotate_args"]
        TUNING["Tuning Settings<br/>dynamic_tuning_shapes"]
        PIPELINE["Pipeline Settings<br/>optimization_pipeline"]
    end
    
    subgraph "Usage Pattern"
        WITH_CONFIG["with Config():<br/>Context Usage"]
        DIRECT_SET["config.enable_fp16 = True<br/>Direct Property Setting"]
    end
    
    CONFIG_CTX --> CONFIG
    CONFIG --> PRECISION
    CONFIG --> DEVICE
    CONFIG --> SHAPE
    CONFIG --> TUNING
    CONFIG --> PIPELINE
    OPT_PIPELINES --> PIPELINE
    CONFIG --> WITH_CONFIG
    CONFIG --> DIRECT_SET
```

**Key Configuration Properties:**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `enable_fp16` | bool | False | Enable automatic mixed precision |
| `enable_int8` | bool | False | Enable quantization |
| `enable_static_shape` | bool | False | Use static shape analysis |
| `optimization_pipeline` | str | 'DISC' | Target compilation pipeline |
| `annotate_args` | List | [] | Shape annotations for inputs |

Sources: [pytorch_blade/torch_blade/config.py:130-700]()

### Optimization Pipeline

The optimization process follows a structured pipeline from PyTorch models to optimized executables through multiple transformation stages.

#### Optimization Flow

```mermaid
flowchart TD
    subgraph "Entry Points"
        OPTIMIZE_FUNC["optimize(model, allow_tracing, inputs)<br/>torch_blade.optimization"]
        EXPORT_FUNC["export(model, allow_tracing, inputs)<br/>torch_blade.exporter"]
    end
    
    subgraph "Model Processing"
        SCRIPT_PREPROCESS["_script_module_preprocess()<br/>Input shape recording"]
        DEEP_COPY["_deep_copy_script_module()<br/>Model isolation"]
        OPTIMIZE_COMMON["_optimize_common()<br/>Common optimizations"]
    end
    
    subgraph "Pass Management"
        FREEZE_RANK["_jit_pass_freeze_rank()<br/>Static rank analysis"]
        LOWER_ONNX["_jit_pass_lower_to_onnx()<br/>ONNX conversion"]
        CLEAN_SCRIPT["_jit_pass_clean_script()<br/>Script cleanup"]
        REMOVE_MUTATION["torch._C._jit_pass_remove_mutation()<br/>PyTorch native"]
    end
    
    subgraph "Pipeline Execution"
        PIPELINE_FUNC["OptPipelines.pipelines[pipeline_name]<br/>Registered pipeline"]
        DISC_PIPELINE["DISC Compilation<br/>MLIR lowering"]
    end
    
    OPTIMIZE_FUNC --> EXPORT_FUNC
    EXPORT_FUNC --> SCRIPT_PREPROCESS
    EXPORT_FUNC --> DEEP_COPY
    OPTIMIZE_FUNC --> OPTIMIZE_COMMON
    OPTIMIZE_COMMON --> FREEZE_RANK
    OPTIMIZE_COMMON --> LOWER_ONNX
    OPTIMIZE_COMMON --> CLEAN_SCRIPT
    OPTIMIZE_COMMON --> REMOVE_MUTATION
    OPTIMIZE_COMMON --> PIPELINE_FUNC
    PIPELINE_FUNC --> DISC_PIPELINE
```

Sources: [pytorch_blade/torch_blade/optimization.py:20-100](), [pytorch_blade/torch_blade/pass_manager.py:348-450](), [pytorch_blade/torch_blade/exporter.py:40-120]()

### Shape Analysis System

Shape analysis in PyTorch Blade provides dynamic shape inference and propagation for TorchScript graphs, essential for optimization and compilation.

#### Shape Propagation Components

```mermaid
graph TB
    subgraph "Shape Analysis Classes"
        SHAPE_PROP["ShapePropagator<br/>PropertyPropBase"]
        PROP_BASE["PropertyPropBase<br/>Base class"]
        REPRESENTATIVE["representativeValue()<br/>Value generation"]
    end
    
    subgraph "Analysis Operations"
        PROPAGATE_NODE["propagateNode()<br/>Per-node analysis"]
        PROPAGATE_BLOCK["propagateBlock()<br/>Block-level analysis"]
        BROADCAST_BINARY["broadcastBinary()<br/>Binary op handling"]
    end
    
    subgraph "Special Handlers"
        PROCESS_IF["processIf()<br/>Conditional blocks"]
        PROCESS_LOOP["processLoop()<br/>Loop constructs"]
        PROPAGATE_CAT["PropagateCatShape()<br/>Concatenation"]
    end
    
    subgraph "Type Management"
        MERGE_TYPES["mergeTypes()<br/>Type unification"]
        APPLY_TYPES["applyTypes()<br/>Type application"]
        SET_UNSHAPED["setUnshapedType()<br/>Fallback handling"]
    end
    
    PROP_BASE --> SHAPE_PROP
    SHAPE_PROP --> PROPAGATE_NODE
    SHAPE_PROP --> PROPAGATE_BLOCK
    PROPAGATE_NODE --> BROADCAST_BINARY
    PROPAGATE_NODE --> REPRESENTATIVE
    PROPAGATE_BLOCK --> PROCESS_IF
    PROPAGATE_BLOCK --> PROCESS_LOOP
    PROPAGATE_NODE --> PROPAGATE_CAT
    PROCESS_IF --> MERGE_TYPES
    PROCESS_LOOP --> APPLY_TYPES
    PROPAGATE_NODE --> SET_UNSHAPED
```

The shape analysis system handles complex control flow and provides fallback mechanisms when precise shape inference is not possible. It supports dynamic shapes through specialized handling of runtime values and symbolic computation.

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:69-900]()

### PyTorch Dynamo Integration

PyTorch Blade provides backend registration for PyTorch Dynamo, enabling `@torch.compile` decorated functions to use BladeDISC optimization.

#### Dynamo Backend Architecture

```mermaid
graph TB
    subgraph "Dynamo Registration"
        REGISTER_BACKEND["register_backend('disc')<br/>Backend registration"]
        REGISTER_AOT["register_backend('aot_disc')<br/>AOT backend"]
        REGISTER_DEBUG["register_backend('aot_disc_debug')<br/>Debug backend"]
    end
    
    subgraph "Compilation Functions"
        DISC_COMPILE["disc_compile(fx_g, inps)<br/>Main compiler"]
        DISC_FUNC["disc(fx_g, inps)<br/>Simple backend"]
        AOT_DISC["aot_disc<br/>AOT autograd wrapper"]
    end
    
    subgraph "FX Graph Processing"
        STRIP_OVERLOADS["compilers.strip_overloads(fx_g)<br/>Operation cleanup"]
        NODE_TRANSFORM["Node target transformation<br/>aten ops normalization"]
        TORCH_SCRIPT["torch.jit.script(fx_g)<br/>Script conversion"]
    end
    
    subgraph "Optimization Pipeline"
        REMOVE_MUTATION["torch._C._jit_pass_remove_mutation()<br/>Mutation removal"]
        TORCH_FREEZE["torch.jit.freeze(f.eval())<br/>Module freezing"]
        BLADE_OPTIMIZE["torch_blade.optimize(f)<br/>DISC optimization"]
    end
    
    REGISTER_BACKEND --> DISC_FUNC
    REGISTER_AOT --> AOT_DISC
    REGISTER_DEBUG --> AOT_DISC
    AOT_DISC --> DISC_COMPILE
    DISC_COMPILE --> STRIP_OVERLOADS
    STRIP_OVERLOADS --> NODE_TRANSFORM
    NODE_TRANSFORM --> TORCH_SCRIPT
    TORCH_SCRIPT --> REMOVE_MUTATION
    REMOVE_MUTATION --> TORCH_FREEZE
    TORCH_FREEZE --> BLADE_OPTIMIZE
```

**Supported Decompositions:**

The Dynamo integration includes an extensive set of decompositions for complex operations, enabling broader coverage of PyTorch operations through simpler primitives.

Sources: [pytorch_blade/torch_blade/dynamo/__init__.py:27-222](), [pytorch_blade/torch_blade/dynamo/monkey_patch.py:1-39]()

## Operation Support and Filtering

PyTorch Blade maintains a curated whitelist of supported operations for compilation, ensuring reliable optimization while providing extensibility mechanisms.

### Operation Filter System

```mermaid
graph TB
    subgraph "Op Filter Components"
        IS_SUPPORTED["IsTorchMlirSupported(node)<br/>Support check function"]
        GET_WHITELIST["GetTorchMlirWhiteList()<br/>Static whitelist"]
        ENV_CONTROL["Environment variables<br/>TORCH_MHLO_OP_WHITE_LIST/BLACK_LIST"]
    end
    
    subgraph "Supported Operations"
        CORE_OPS["Core Operations<br/>add, mul, conv2d, matmul"]
        ACTIVATION_OPS["Activation Functions<br/>relu, gelu, sigmoid, tanh"]
        SHAPE_OPS["Shape Operations<br/>view, reshape, transpose"]
        REDUCTION_OPS["Reduction Operations<br/>sum, mean, max"]
    end
    
    subgraph "Custom Operations"
        BLADE_OPS["Blade Custom Ops<br/>fake_quant, conv2d_weight_nhwc"]
        INPLACE_OPS["Inplace Operations<br/>add_inplace, mul_inplace"]
    end
    
    IS_SUPPORTED --> GET_WHITELIST
    GET_WHITELIST --> ENV_CONTROL
    GET_WHITELIST --> CORE_OPS
    GET_WHITELIST --> ACTIVATION_OPS
    GET_WHITELIST --> SHAPE_OPS
    GET_WHITELIST --> REDUCTION_OPS
    GET_WHITELIST --> BLADE_OPS
    GET_WHITELIST --> INPLACE_OPS
```

The operation filter provides runtime configurability through environment variables while maintaining a stable core set of supported operations.

Sources: [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:24-194]()

## Key APIs and Usage Patterns

### Basic Optimization API

```python
import torch_blade

# Basic optimization
config = torch_blade.Config()
config.enable_fp16 = True
with config:
    optimized_model = torch_blade.optimize(model, allow_tracing=True, model_inputs=inputs)
```

### Dynamo Backend Usage

```python
import torch
import torch_blade.dynamo

@torch.compile(backend="disc")
def my_function(x, y):
    return x + y

# AOT compilation with autograd
@torch.compile(backend="aot_disc")
def training_function(x, y):
    return (x * y).sum()
```

### Advanced Configuration

```python
config = torch_blade.Config()
config.optimization_pipeline = 'DISC'
config.enable_static_shape = False
config.annotate_args = [([1, 3, 224, 224], torch.float32)]
config.dynamic_tuning_shapes = {
    "min": [[1, 3, 224, 224]],
    "max": [[8, 3, 224, 224]], 
    "opts": [[[4, 3, 224, 224]]]
}
```

Sources: [pytorch_blade/torch_blade/__init__.py:26-28](), [pytorch_blade/torch_blade/config.py:130-250]()

## Testing and Benchmarking

PyTorch Blade includes comprehensive testing infrastructure with integration into TorchBench for performance validation.

### Testing Components

| Component | Purpose | Location |
|-----------|---------|----------|
| DiscTestCase | Base test class for DISC integration | [tests/disc/testing_base.py]() |
| Operation Tests | Individual operation validation | [tests/disc/ops/]() |
| Dynamo Tests | PyTorch Dynamo backend testing | [tests/disc/test_dynamo.py]() |
| TorchBench Integration | Performance benchmarking | [benchmark/TorchBench/]() |

### TorchBench Integration

The TorchBench integration provides automated performance regression detection and benchmarking across different model types and configurations.

Sources: [pytorch_blade/tests/disc/test_dynamo.py:1-36](), [pytorch_blade/tests/disc/ops/test_scatter.py:1-59](), [.github/workflows/torchbench.yml:1-58]()

---

# Page: TensorFlow Bridge

# TensorFlow Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/scripts/install-bazel.sh](docker/scripts/install-bazel.sh)
- [tao/tao_bridge/common.cc](tao/tao_bridge/common.cc)
- [tao/tao_bridge/common.h](tao/tao_bridge/common.h)
- [tao/tao_bridge/common_test.cc](tao/tao_bridge/common_test.cc)
- [tao/tao_bridge/kernels/tao_compilation_cache.cc](tao/tao_bridge/kernels/tao_compilation_cache.cc)
- [tao/tao_bridge/kernels/tao_compilation_cache.h](tao/tao_bridge/kernels/tao_compilation_cache.h)
- [tao/tao_bridge/mlir/mlir_executable.cc](tao/tao_bridge/mlir/mlir_executable.cc)
- [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc](tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc)
- [tao/tao_bridge/tao_compilation_result.proto](tao/tao_bridge/tao_compilation_result.proto)
- [tao/tao_bridge/tf/defs.cc](tao/tao_bridge/tf/defs.cc)
- [tao/tao_bridge/tf/defs.h](tao/tao_bridge/tf/defs.h)
- [tao/tao_bridge/tf/xla_cluster_util.cc](tao/tao_bridge/tf/xla_cluster_util.cc)
- [tao/tao_bridge/tf/xla_op_registry.cc](tao/tao_bridge/tf/xla_op_registry.cc)

</details>



The TensorFlow Bridge (TAO Bridge) provides the integration layer between TensorFlow graphs and the BladeDISC compiler system. It handles automatic clustering of operations for compilation, manages compilation caching, and provides the runtime infrastructure for executing compiled code within TensorFlow execution contexts.

For information about the core DISC compiler pipeline, see [Core Compiler (DISC)](#2). For PyTorch integration, see [PyTorch Blade](#3.1).

## Architecture Overview

The TensorFlow Bridge operates as a multi-stage system that intercepts TensorFlow graph execution, identifies compilable subgraphs, manages compilation, and provides cached execution.

```mermaid
graph TB
    subgraph "TensorFlow Graph Processing"
        TF_GRAPH["TensorFlow Graph"] 
        MARK_PASS["MarkForCompilationPassImpl"]
        CLUSTER["Clustered Subgraphs"]
    end
    
    subgraph "Compilation Management" 
        CACHE["TaoCompilationCache"]
        INPUT["TaoCompilerInput"]
        ASYNC["AsyncCompilationMgr"]
    end
    
    subgraph "Operation Registration"
        OP_REG["XlaOpRegistry"]
        BACKEND_REG["Backend Registration"]
        KERNEL_REG["Kernel Registration"]
    end
    
    subgraph "Execution Infrastructure"
        EXECUTABLE["Executable"]
        MLIR_EXEC["MlirExecutable"] 
        GPU_EXEC["GpuExecutable"]
    end
    
    subgraph "Configuration"
        BRIDGE_OPTS["TaoBridgeOptions"]
        ENV_CONFIG["Environment Variables"]
    end
    
    TF_GRAPH --> MARK_PASS
    MARK_PASS --> CLUSTER
    CLUSTER --> CACHE
    CACHE --> INPUT
    CACHE --> ASYNC
    
    OP_REG --> MARK_PASS
    BACKEND_REG --> OP_REG
    KERNEL_REG --> OP_REG
    
    CACHE --> EXECUTABLE
    EXECUTABLE --> MLIR_EXEC
    EXECUTABLE --> GPU_EXEC
    
    ENV_CONFIG --> BRIDGE_OPTS
    BRIDGE_OPTS --> CACHE
    BRIDGE_OPTS --> MARK_PASS
```

Sources: [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:93-471](), [tao/tao_bridge/kernels/tao_compilation_cache.h:35-182](), [tao/tao_bridge/tf/xla_op_registry.cc:70-498](), [tao/tao_bridge/common.h:31-118]()

## Mark for Compilation System

The mark for compilation pass is the entry point for TensorFlow integration, responsible for analyzing graphs and identifying operations that can be clustered together for compilation.

### MarkForCompilationPassImpl Core Components

The `MarkForCompilationPassImpl` class orchestrates the clustering process through several key phases:

```mermaid
graph TB
    subgraph "Clustering Pipeline"
        INIT["Initialize()"]
        FIND_CANDIDATES["FindCompilationCandidates()"]
        BUILD_CLUSTERS["BuildInitialClusterSet()"]
        CONTRACT_EDGES["RunEdgeContractionLoop()"]
        CREATE_CLUSTERS["CreateClusters()"]
    end
    
    subgraph "Analysis Components"
        CYCLES["GraphCycles cycles_graph_"]
        DEADNESS["DeadnessAnalysis"]
        DEVICE_INFO["DeviceInfoCache"]
    end
    
    subgraph "Cluster Management"
        CLUSTER_CLASS["Cluster"]
        UNION_FIND["UnionFind<Cluster*>"]
        COMPILATION_CANDIDATES["OrderedNodeSet compilation_candidates_"]
    end
    
    INIT --> FIND_CANDIDATES
    FIND_CANDIDATES --> BUILD_CLUSTERS  
    BUILD_CLUSTERS --> CONTRACT_EDGES
    CONTRACT_EDGES --> CREATE_CLUSTERS
    
    CYCLES --> CONTRACT_EDGES
    DEADNESS --> INIT
    DEVICE_INFO --> INIT
    
    CLUSTER_CLASS --> BUILD_CLUSTERS
    UNION_FIND --> CONTRACT_EDGES
    COMPILATION_CANDIDATES --> FIND_CANDIDATES
```

### Clustering Algorithm Phases

The clustering algorithm operates in multiple phases to optimize cluster formation:

| Phase | Purpose | Key Function |
|-------|---------|--------------|
| Phase 0 | Contract metadata operations | Shape consumer ops like `Size`, `Rank` |
| Phase 1.5 | Contract TensorArray and While ops | Resource operation clustering |
| Phase 1 | Apply group dependencies heuristic | Avoid breaking resource semantics |
| Phase 2 | Contract remaining edges | Final maximal clustering |

The `Cluster` class tracks cluster properties including device placement, functional control flow, and resource operations:

- `effective_cluster_size()` - Size excluding constants and identities
- `has_functional_control_flow()` - Presence of `If`/`While` operations  
- `resource_op_device()` - Device constraints for resource operations
- `deadness_predicate()` - Liveness analysis results

Sources: [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:144-255](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:763-911](), [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:787-882]()

## Compilation and Caching System

The `TaoCompilationCache` manages the compilation lifecycle with support for both synchronous and asynchronous compilation modes.

### Compilation Cache Architecture

```mermaid
graph TB
    subgraph "Cache Entry Management"
        SIGNATURE["Signature"]
        ENTRY["Entry"]
        HASH_MAP["unordered_map<Signature, Entry>"]
    end
    
    subgraph "Compilation Modes"
        SYNC["CompileImpl()"]
        ASYNC["CompileImplAsync()"] 
        ASYNC_MGR["AsyncCompilationMgr"]
    end
    
    subgraph "Signature Components"
        NAME["function name"]
        ARG_RANKS["arg_ranks (MLIR dynamic)"]
        ARG_TYPES["arg_types (shapes)"]
        HOST_ARGS["host_args"]
        CONST_VALUES["arg_values (constants)"]
    end
    
    subgraph "Persistent Storage"
        DISK_CACHE["PersistentCompliationCache"]
        PROTO_FILES["CompilationResultProto files"]
    end
    
    SIGNATURE --> HASH_MAP
    ENTRY --> HASH_MAP
    HASH_MAP --> SYNC
    HASH_MAP --> ASYNC
    
    ASYNC --> ASYNC_MGR
    
    NAME --> SIGNATURE
    ARG_RANKS --> SIGNATURE
    ARG_TYPES --> SIGNATURE
    HOST_ARGS --> SIGNATURE
    CONST_VALUES --> SIGNATURE
    
    SYNC --> DISK_CACHE
    DISK_CACHE --> PROTO_FILES
```

### Signature Generation

The cache uses a comprehensive signature system to uniquely identify compilation candidates:

- **Function Identity**: Canonicalized name with attributes
- **Dynamic Shapes**: For MLIR compilation, uses `arg_ranks` for dynamic dimensions
- **Fixed Shapes**: Full shape information for static compilation  
- **Constants**: Embedded tensor values for compile-time constants
- **Host Arguments**: CPU-placed arguments for mixed-device execution

The `BuildSignature()` method handles both traditional XLA compilation (full shapes) and MLIR dynamic shape compilation (ranks only).

### Asynchronous Compilation

The `AsyncCompilationMgr` provides background compilation with configurable parallelism:

- **Thread Pool Management**: Configurable via `TAO_MAX_PARALLEL_COMPILATION_THREAD_NUM`
- **Compilation Queues**: Group-based queuing with `TAO_COMPILATION_GROUP_NUM` 
- **Throttling**: Configurable cycle delays via `TAO_COMPILATION_CYCLE`
- **Cancellation Support**: Early termination of compilation tasks

Sources: [tao/tao_bridge/kernels/tao_compilation_cache.h:66-88](), [tao/tao_bridge/kernels/tao_compilation_cache.cc:50-307](), [tao/tao_bridge/kernels/tao_compilation_cache.cc:709-749]()

## Operation Registration System

The `XlaOpRegistry` manages operation registration for different compilation backends and provides the foundation for determining which operations can be compiled.

### Registration Architecture

```mermaid
graph TB
    subgraph "Registration Types"
        OP_REG["OpRegistration"]
        DEVICE_REG["DeviceRegistration"] 
        BACKEND_REG["Backend"]
    end
    
    subgraph "Registration Storage"
        OPS_MAP["ops_ map<string, vector<OpRegistration>>"]
        DEVICES_MAP["compilation_devices_ map<string, DeviceRegistration>"]
        BACKENDS_MAP["backends_ map<string, Backend>"]
    end
    
    subgraph "Kernel Generation"
        KERNEL_DEF["KernelDef"]
        TYPE_CONSTRAINTS["Type Constraints"]
        DEVICE_FILTER["Device Filters"]
    end
    
    subgraph "Built-in Devices"
        CPU_JIT["DEVICE_TAO_CPU_XLA_JIT"]
        GPU_JIT["DEVICE_TAO_GPU_XLA_JIT"]
        PAI_FPGA["DEVICE_TAO_PAI_ALIFPGA_XLA_JIT"]
    end
    
    OP_REG --> OPS_MAP
    DEVICE_REG --> DEVICES_MAP
    BACKEND_REG --> BACKENDS_MAP
    
    OPS_MAP --> KERNEL_DEF
    TYPE_CONSTRAINTS --> KERNEL_DEF
    DEVICE_FILTER --> KERNEL_DEF
    
    CPU_JIT --> DEVICES_MAP
    GPU_JIT --> DEVICES_MAP  
    PAI_FPGA --> DEVICES_MAP
```

### Device Registration Process

The system automatically registers compilation devices based on available kernels:

1. **Lazy Registration**: Devices registered on first `GetCompilationDevice()` call
2. **Kernel Detection**: Uses `LaunchOpHasKernelForDevice()` to verify launch op availability
3. **Policy Assignment**: Sets `AutoclusteringPolicy` based on global JIT flags

Device registration supports different clustering policies:
- `kIfEnabledGlobally` - Compile when global JIT is enabled
- `kIfExplicitlyRequested` - Compile only with explicit attributes
- `kAlways` - Always attempt compilation

### Operation Registration Features

Operations can be registered with various attributes:

- **Device Whitelists**: Restrict operations to specific backends
- **Type Constraints**: Limit supported data types per attribute
- **Compile-time Constants**: Mark inputs that must be known at compile time
- **Resource Type Support**: Allow operations on resource tensors
- **Metadata Operations**: Mark ops like `Shape`, `Rank` as metadata producers

Sources: [tao/tao_bridge/tf/xla_op_registry.cc:128-188](), [tao/tao_bridge/tf/xla_op_registry.cc:190-344](), [tao/tao_bridge/tf/xla_op_registry.cc:649-651]()

## Configuration System

The bridge uses environment-based configuration through the `TaoBridgeOptions` structure, enabling runtime customization of compilation behavior.

### Configuration Categories

| Category | Environment Variables | Purpose |
|----------|----------------------|---------|
| **Compilation Control** | `TF_ENABLE_TAO`, `TAO_ENABLE_MLIR` | Enable/disable compilation modes |
| **Caching** | `DISC_COMPILATION_CACHE_PATH`, `TAO_COMPILATION_CACHE_CAPACITY` | Persistent cache configuration |
| **Debugging** | `DISC_DEBUG`, `TAO_DUMP_PASS_OUTPUT` | Debug output and graph dumping |
| **Performance** | `TAO_COMPILATION_MODE_ASYNC`, `TAO_MAX_PARALLEL_COMPILATION_THREAD_NUM` | Async compilation tuning |
| **Clustering** | `TAO_OP_TYPE_CLUSTERING_BLACK_LIST`, `TAO_TRAIN_TASK_MAX_CLUSTER_SIZE` | Clustering behavior control |

### Key Configuration Options

The `TaoBridgeOptions` structure provides comprehensive control:

```cpp
struct TaoBridgeOptions {
  bool enable_tao;                    // Master enable flag
  bool enable_mlir;                   // MLIR compilation mode
  bool tao_launch_async_compilation;  // Async compilation
  bool tao_launch_enable_fallback;    // Fallback to TF on error
  int64 cache_capacity;               // Compilation cache size
  int64 profiling_guided_compilation_mode; // Profiling-guided optimization
  std::string disc_cache_path;        // Persistent cache location
  std::string tao_compiler_path;      // Compiler binary path
};
```

The configuration system uses a singleton pattern with one-time initialization via `std::call_once` to ensure consistent behavior across the application lifecycle.

Sources: [tao/tao_bridge/common.h:31-118](), [tao/tao_bridge/common.cc:28-127]()

## Integration Points and Data Flow

The following diagram shows how the TensorFlow Bridge integrates with both TensorFlow's execution pipeline and the BladeDISC compiler:

```mermaid
graph TB
    subgraph "TensorFlow Integration Points"
        GRAPH_OPT["GraphOptimizationPass"]
        KERNEL_LAUNCH["TaoLaunchOp / DiscLaunchOp"]
        FUNCTION_LIB["FunctionLibraryRuntime"]
    end
    
    subgraph "Bridge Components"
        MARK_PASS["TaoMarkForCompilationPass"]
        CACHE["TaoCompilationCache"]
        EXECUTABLE["Executable instances"]
    end
    
    subgraph "Compiler Interface"
        COMPILER_INPUT["TaoCompilerInput protobuf"]
        COMPILER_MAIN["tao_compiler_main"]
        RESULT_PROTO["CompilationResultProto"]
    end
    
    subgraph "Runtime Execution"
        BUFFER_ALLOC["BufferAllocations"]
        GPU_STREAM["GPU Stream"]
        MLIR_ENTRY["MLIR entry function"]
    end
    
    GRAPH_OPT --> MARK_PASS
    MARK_PASS --> KERNEL_LAUNCH
    KERNEL_LAUNCH --> CACHE
    FUNCTION_LIB --> CACHE
    
    CACHE --> COMPILER_INPUT
    COMPILER_INPUT --> COMPILER_MAIN
    COMPILER_MAIN --> RESULT_PROTO
    RESULT_PROTO --> EXECUTABLE
    
    EXECUTABLE --> BUFFER_ALLOC
    EXECUTABLE --> GPU_STREAM
    EXECUTABLE --> MLIR_ENTRY
```

### Key Integration Mechanisms

1. **Graph Optimization Integration**: `TaoMarkForCompilationPass` runs as part of TensorFlow's graph optimization pipeline, adding `_XlaCluster` attributes to nodes.

2. **Launch Operation**: The bridge registers `TaoLaunchOp` (Alibaba) or `DiscLaunchOp` (open source) kernels that intercept clustered subgraph execution.

3. **Function Serialization**: Uses `SerializeFunctionLibrary()` to capture the complete function closure needed for compilation.

4. **Buffer Management**: Implements unified buffer allocation through `BufferAllocations` for both input/output tensors and intermediate computation buffers.

5. **Device Context Integration**: Leverages TensorFlow's `OpKernelContext` and device-specific streams for execution coordination.

The bridge maintains compatibility with TensorFlow's execution model while providing transparent acceleration through compilation, supporting both eager and graph execution modes.

Sources: [tao/tao_bridge/passes/tao_mark_for_compilation_pass.cc:760-774](), [tao/tao_bridge/kernels/tao_compilation_cache.cc:756-795](), [tao/tao_bridge/mlir/mlir_executable.cc:113-123]()

---

# Page: Shape Analysis and Type Propagation

# Shape Analysis and Type Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp](pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp)
- [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp](pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp)
- [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp](pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp)
- [pytorch_blade/tests/disc/ops/test_power.py](pytorch_blade/tests/disc/ops/test_power.py)
- [pytorch_blade/tests/disc/ops/test_scatter.py](pytorch_blade/tests/disc/ops/test_scatter.py)
- [tao_compiler/mlir/disc/IR/disc_ral_ops.td](tao_compiler/mlir/disc/IR/disc_ral_ops.td)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kinput.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kinput.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kloop.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kloop.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch_test2.mlir](tao_compiler/mlir/disc/tests/regression/data/reshape_fusion_cpu_kstitch_test2.mlir)
- [tao_compiler/mlir/disc/tests/regression/reshape_fusion_cpu.cc](tao_compiler/mlir/disc/tests/regression/reshape_fusion_cpu.cc)
- [tao_compiler/mlir/disc/transforms/codegen_utils.cc](tao_compiler/mlir/disc/transforms/codegen_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_lhlo_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc](tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc](tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.h](tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.h)
- [tao_compiler/mlir/disc/transforms/dot_rewriter.cc](tao_compiler/mlir/disc/transforms/dot_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc](tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc](tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lhlo-rewrite.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-shape-optimization.mlir](tao_compiler/mlir/disc/transforms/tests/disc-shape-optimization.mlir)
- [tao_compiler/mlir/disc/transforms/tests/dot_rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/dot_rewriter.mlir)

</details>



The shape analysis and type propagation system in BladeDISC is responsible for inferring tensor shapes and data types throughout the compilation pipeline, enabling optimizations and ensuring correctness during the transformation from high-level framework operations to efficient compiled code. This system operates across multiple levels, from PyTorch TorchScript analysis to MLIR-based optimizations and constraint solving.

For information about the overall compilation pipeline architecture, see [Compilation Pipeline](#2.1). For details about optimization strategies that utilize shape information, see [Optimization Engine](#4).

## System Architecture

The shape analysis and type propagation system consists of three main layers: the PyTorch frontend analysis, the MLIR shape infrastructure, and the constraint-based optimization system.

```mermaid
graph TB
    subgraph "PyTorch Frontend"
        TSA["TorchScript Analysis<br/>ShapePropagator"]
        PSA["PropertyPropBase<br/>Base propagation logic"]
        ORA["Operation Registry<br/>Supported ops filter"]
    end
    
    subgraph "MLIR Shape Infrastructure"
        TSO["TieShapeOp<br/>Shape binding"]
        SDO["SymbolicDimOp<br/>Symbolic dimensions"]
        SCG["Shape Constraint Graph<br/>Constraint tracking"]
    end
    
    subgraph "Optimization System"
        SDM["SymbolicDimMgr<br/>Dimension management"]
        SCA["ShapeConstraintIRAnalysis<br/>Constraint analysis"]
        SO["Shape Optimization<br/>Tensor-level opts"]
    end
    
    subgraph "Target Dialects"
        MHLO["MHLO Operations<br/>High-level IR"]
        LHLO["LHLO Operations<br/>Buffer-level IR"]
    end
    
    TSA --> PSA
    PSA --> ORA
    TSA --> TSO
    TSO --> SDO
    SDO --> SCG
    SCG --> SDM
    SDM --> SCA
    SCA --> SO
    SO --> MHLO
    MHLO --> LHLO
```

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-872](), [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:54-256](), [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc:95-133]()

## PyTorch Shape Propagation

The PyTorch shape analysis system handles shape inference for TorchScript operations through the `ShapePropagator` class, which extends `PropertyPropBase` to provide specialized shape reasoning.

### Core Propagation Classes

```mermaid
classDiagram
    class PropertyPropBase {
        +propagateBlock(Block* block, bool insert_expands)
        +processIf(Node* node)
        +processLoop(Node* node)
        +setUnshapedType(Value* o)
    }
    
    class ShapePropagator {
        +propagateNode(Node* node, bool insert_expands)
        +representativeValue(Value* v)
        +broadcastBinary(Node* node, vector~TensorTypePtr~)
        +canPropagateShapeByRunningIt(Node* node)
        +PropagateShapeOnNodeByRunningIt(Node* node)
    }
    
    PropertyPropBase <|-- ShapePropagator
    
    class TorchMlirOpFilter {
        +IsTorchMlirSupported(Node& node)
        +GetTorchMlirWhiteList()
    }
    
    ShapePropagator ..> TorchMlirOpFilter : uses
```

The `ShapePropagator` implements several key strategies for shape inference:

1. **Representative Value Execution**: For operations with known semantics, the system creates representative tensors with concrete shapes and executes the operation to determine output shapes
2. **Schema-based Inference**: Uses PyTorch operation schemas to understand input/output relationships
3. **Broadcasting Rules**: Implements tensor broadcasting semantics for binary operations
4. **Control Flow Handling**: Special logic for `prim::If` and `prim::Loop` constructs

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:376-517](), [pytorch_blade/pytorch_blade/compiler/mlir/converters/torch_mlir_op_filter.cpp:26-37]()

### Operation-Specific Shape Inference

The system provides specialized shape inference for different operation categories:

```mermaid
graph LR
    subgraph "Shape Inference Strategies"
        RVE["Representative Value<br/>Execution"]
        SBI["Schema-Based<br/>Inference"]
        CSI["Custom Shape<br/>Inference"]
    end
    
    subgraph "Operation Categories"
        ELM["Elementwise Ops<br/>aten::add, aten::mul"]
        RED["Reduction Ops<br/>aten::sum, aten::mean"]
        SHAP["Shape Ops<br/>aten::reshape, aten::view"]
        SPEC["Special Ops<br/>aten::cat, aten::split"]
    end
    
    RVE --> ELM
    RVE --> RED
    SBI --> SHAP
    CSI --> SPEC
```

Key shape inference implementations include:

- **Concatenation**: Custom logic in `PropagateCatShape` handles dynamic and static shape combinations
- **Splitting Operations**: Specialized inference for `aten::split`, `aten::chunk`, and `aten::unbind`
- **Matrix Operations**: Shape rules for `aten::mm`, `aten::bmm`, and broadcasting semantics

Sources: [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:519-583](), [pytorch_blade/pytorch_blade/compiler/jit/torch/shape_analysis.cpp:712-758]()

## MLIR Shape Infrastructure

The MLIR-based shape system provides a more sophisticated approach to shape reasoning using symbolic dimensions and constraint solving.

### Symbolic Dimension Management

```mermaid
graph TB
    subgraph "Symbolic Dimension System"
        SDM["SymbolicDimMgr<br/>Central manager"]
        SDO["SymbolicDimOp<br/>Individual symbols"]
        SDP["SymbolicDimProduct<br/>Product expressions"]
        SDU["SymbolicDimUnionSet<br/>Equivalence tracking"]
    end
    
    subgraph "Shape Operations"
        TSO["TieShapeOp<br/>Shape binding"]
        LIN["LinearizeOp<br/>Multi-dim to linear"]
        DEL["DelinearizeOp<br/>Linear to multi-dim"]
    end
    
    subgraph "Constraint System"
        SCG["Shape Constraint Graph<br/>Relationship tracking"]
        TPE["TieProductEqualOp<br/>Product constraints"]
        SCI["ShapeConstraintIRAnalysis<br/>Analysis framework"]
    end
    
    SDM --> SDO
    SDM --> SDP
    SDM --> SDU
    SDO --> TSO
    TSO --> LIN
    TSO --> DEL
    SDO --> SCG
    SCG --> TPE
    TPE --> SCI
```

The `SymbolicDimMgr` class manages symbolic dimensions throughout the compilation process:

- **Symbol Creation**: Creates new symbolic dimensions with unique names (`S0`, `S1`, etc.)
- **Constant Symbols**: Manages known constant dimensions (`C10`, `C256`, etc.)
- **Equivalence Tracking**: Maintains union-find structure for dimension equality
- **Product Expressions**: Handles complex dimension relationships like `d0 * d1 = d2`

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc:95-133](), [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc:134-200]()

### Shape Constraint Analysis

The shape constraint system enables sophisticated optimizations by tracking relationships between tensor dimensions:

```mermaid
flowchart TD
    A["Input Tensors<br/>with Symbolic Shapes"] --> B["TieShapeOp<br/>Insertion"]
    B --> C["Constraint Graph<br/>Construction"]
    C --> D["Equivalence Analysis<br/>Union-Find"]
    D --> E["Shape Optimization<br/>Passes"]
    E --> F["Optimized IR<br/>with Shape Info"]
    
    subgraph "Constraint Types"
        G["Equality Constraints<br/>d0 == d1"]
        H["Product Constraints<br/>d0 * d1 == d2"]
        I["Constant Constraints<br/>d0 == 42"]
    end
    
    C --> G
    C --> H
    C --> I
```

The constraint analysis framework provides:

1. **Shape Equality Detection**: Identifies when tensors have identical shapes
2. **Dimension Relationships**: Tracks how dimensions relate across operations
3. **Constant Propagation**: Propagates known dimension values
4. **Product Constraints**: Handles complex multi-dimensional relationships

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:72-96](), [tao_compiler/mlir/disc/transforms/disc_shape_optimization_utils.cc:477-550]()

## Type Propagation Mechanisms

Type propagation in BladeDISC handles both shape and data type information across the compilation pipeline.

### Frontend Type Analysis

```mermaid
graph TD
    subgraph "PyTorch Type System"
        TT["TensorType<br/>PyTorch tensors"]
        BT["BaseTensorType<br/>Shape + dtype"]
        RT["RankedTensorType<br/>MLIR tensors"]
    end
    
    subgraph "Type Inference"
        DTI["getDtypeIntValueForType<br/>Type extraction"]
        TC["Type Conversion<br/>Framework to MLIR"]
        TP["Type Promotion<br/>Arithmetic rules"]
    end
    
    subgraph "Operation Mapping"
        LTS["LhloOpToStdScalarOp<br/>Element mapping"]
        MTS["MhloOpToStdScalarOp<br/>Tensor mapping"]
        AOT["ArithmeticOpType<br/>Promotion logic"]
    end
    
    TT --> DTI
    BT --> TC
    RT --> TP
    DTI --> LTS
    TC --> MTS
    TP --> AOT
```

The type propagation system handles several key scenarios:

- **Scalar Type Promotion**: Rules for promoting types in arithmetic operations (int + float → float)
- **Device Type Tracking**: Maintains device placement information (CPU/GPU)
- **Precision Handling**: Manages different floating-point precisions
- **Integer Type Handling**: Supports various integer widths and signedness

Sources: [pytorch_blade/pytorch_blade/torch-mlir/lib/Conversion/TorchToMhlo/DiscTorchToMhlo.cpp:302-374](), [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc:417-473]()

### MLIR Type Transformation

The MLIR infrastructure provides sophisticated type transformation capabilities:

```mermaid
sequenceDiagram
    participant T as "Torch Dialect"
    participant M as "MHLO Dialect"
    participant L as "LHLO Dialect"
    participant B as "Bufferization"
    
    T->>M: Type Conversion<br/>BaseTensorType → RankedTensorType
    M->>M: Shape Optimization<br/>Symbolic → Static shapes
    M->>L: Bufferization<br/>Tensor → MemRef
    L->>B: Buffer Analysis<br/>MemRef layout
```

Key type transformation stages include:

1. **Torch to MHLO**: Converts PyTorch tensor types to MLIR tensor types
2. **Shape Refinement**: Replaces dynamic shapes with static or symbolic shapes
3. **Bufferization**: Transforms value semantics to buffer semantics
4. **Layout Optimization**: Optimizes memory layouts for target hardware

Sources: [pytorch_blade/pytorch_blade/torch-mlir/lib/Dialect/TorchConversion/Transforms/DiscDecomposeComplexOps.cpp:41-74](), [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc:54-129]()

## Integration with Compilation Pipeline

The shape analysis and type propagation system integrates tightly with the broader compilation pipeline to enable optimizations and code generation.

### Compilation Flow Integration

```mermaid
flowchart LR
    subgraph "Frontend"
        TS["TorchScript<br/>Input"]
        SA["Shape Analysis<br/>PropertyPropBase"]
    end
    
    subgraph "MLIR Pipeline"
        TC["Type Conversion<br/>Torch → MHLO"]
        SO["Shape Optimization<br/>disc-shape-optimization"]
        BF["Bufferization<br/>MHLO → LHLO"]
    end
    
    subgraph "Backend"
        CG["Code Generation<br/>Loop lowering"]
        RT["Runtime<br/>Execution"]
    end
    
    TS --> SA
    SA --> TC
    TC --> SO
    SO --> BF
    BF --> CG
    CG --> RT
    
    SA -.-> SO
    SO -.-> CG
```

The shape analysis system enables several critical optimizations:

- **Fusion Decisions**: Shape compatibility determines which operations can be fused
- **Memory Layout**: Shape information drives memory layout optimizations
- **Vectorization**: Known shapes enable vectorization opportunities
- **Specialization**: Constant shapes allow for specialized code generation

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:237-256](), [tao_compiler/mlir/disc/transforms/lhlo_legalize_roots_to_loops.cc:316-350]()

### Shape-Driven Optimizations

The shape analysis enables several important optimization passes:

```mermaid
graph TB
    subgraph "Shape-Based Optimizations"
        CSE["Common Subexpression<br/>Elimination"]
        DCE["Dead Code<br/>Elimination"]
        CF["Constant Folding<br/>Shape expressions"]
        LS["Loop Specialization<br/>Known bounds"]
    end
    
    subgraph "Fusion Optimizations"
        EF["Element-wise Fusion<br/>Compatible shapes"]
        RF["Reduction Fusion<br/>Dimension analysis"]
        BF["Broadcast Fusion<br/>Broadcasting rules"]
    end
    
    subgraph "Memory Optimizations"
        LO["Layout Optimization<br/>Shape-aware layouts"]
        BA["Buffer Allocation<br/>Size calculation"]
        IP["In-place Operations<br/>Shape compatibility"]
    end
    
    CSE --> EF
    DCE --> RF
    CF --> BF
    LS --> LO
    EF --> BA
    RF --> IP
```

These optimizations rely on accurate shape and type information to make safe transformation decisions while maximizing performance.

Sources: [tao_compiler/mlir/disc/transforms/disc_shape_optimization.cc:525-600](), [tao_compiler/mlir/disc/transforms/lhlo_elemental_utils.cc:238-303]()

---

# Page: Optimization Engine

# Optimization Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/transforms/fusion_utils.cc](tao_compiler/mlir/disc/transforms/fusion_utils.cc)
- [tao_compiler/mlir/disc/transforms/fusion_utils.h](tao_compiler/mlir/disc/transforms/fusion_utils.h)
- [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc](tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc](tao_compiler/mlir/disc/transforms/lhlo_fusion.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion.mlir)
- [tools/torch_quant/README.md](tools/torch_quant/README.md)
- [tools/torch_quant/bert_ptq_demo.py](tools/torch_quant/bert_ptq_demo.py)
- [tools/torch_quant/tests/models.py](tools/torch_quant/tests/models.py)
- [tools/torch_quant/tests/test_amp_module.py](tools/torch_quant/tests/test_amp_module.py)
- [tools/torch_quant/tests/test_bias_releated_situations.py](tools/torch_quant/tests/test_bias_releated_situations.py)
- [tools/torch_quant/tests/test_histogram_observer.py](tools/torch_quant/tests/test_histogram_observer.py)
- [tools/torch_quant/tests/test_min_max_observer.py](tools/torch_quant/tests/test_min_max_observer.py)
- [tools/torch_quant/tests/test_module_copy_and_replace.py](tools/torch_quant/tests/test_module_copy_and_replace.py)
- [tools/torch_quant/tests/test_module_fx_trace.py](tools/torch_quant/tests/test_module_fx_trace.py)
- [tools/torch_quant/tests/test_pass_fuse_modules.py](tools/torch_quant/tests/test_pass_fuse_modules.py)
- [tools/torch_quant/tests/test_pass_quantizable_module_to_amp.py](tools/torch_quant/tests/test_pass_quantizable_module_to_amp.py)
- [tools/torch_quant/tests/test_quantizer.py](tools/torch_quant/tests/test_quantizer.py)
- [tools/torch_quant/torch_quant/amp_module.py](tools/torch_quant/torch_quant/amp_module.py)
- [tools/torch_quant/torch_quant/graph.py](tools/torch_quant/torch_quant/graph.py)
- [tools/torch_quant/torch_quant/module.py](tools/torch_quant/torch_quant/module.py)
- [tools/torch_quant/torch_quant/observed_module.py](tools/torch_quant/torch_quant/observed_module.py)
- [tools/torch_quant/torch_quant/observer.py](tools/torch_quant/torch_quant/observer.py)
- [tools/torch_quant/torch_quant/quantizer.py](tools/torch_quant/torch_quant/quantizer.py)

</details>



The Optimization Engine is BladeDISC's core optimization system that applies various optimization strategies to deep learning models for improved performance and reduced resource consumption. It encompasses operation fusion strategies, quantization techniques, transform-based optimizations, and MLIR-based passes to optimize computational graphs for different hardware backends.

For information about the compilation pipeline that processes these optimizations, see [Compilation Pipeline](#2.1). For details about the runtime execution of optimized models, see [Runtime System](#5).

## System Architecture

The Optimization Engine consists of three main subsystems that work together to optimize computational graphs:

```mermaid
graph TB
    subgraph "Input Models"
        PT["PyTorch Models"]
        TF["TensorFlow Models"]
    end
    
    subgraph "Optimization Engine"
        FS["FusionStrategy"]
        QS["QuantizationSystem"]
        TP["TransformPasses"]
    end
    
    subgraph "Fusion Strategies"
        BASE["BaseFusionStrategy"]
        STITCH["StitchFusionStrategy"]
        TRANSFORM["TransformBasedFusionStrategy"]
        SPARSE["SparseFusionStrategy"]
    end
    
    subgraph "Quantization Components"
        QUANTIZER["Quantizer"]
        OBSERVERS["Observer Classes"]
        GRAPH_MOD["GraphModContext"]
    end
    
    subgraph "Transform Operations"
        PATTERN["FusionPattern"]
        PLANNER["FusionPlanner"]
        PDLL["PDLL Patterns"]
    end
    
    subgraph "Output"
        FUSED["Fused Operations"]
        QUANT["Quantized Models"]
        OPT["Optimized IR"]
    end
    
    PT --> FS
    TF --> FS
    FS --> BASE
    FS --> STITCH
    FS --> TRANSFORM
    FS --> SPARSE
    
    PT --> QS
    QS --> QUANTIZER
    QS --> OBSERVERS
    QS --> GRAPH_MOD
    
    FS --> TP
    TP --> PATTERN
    TP --> PLANNER
    TP --> PDLL
    
    BASE --> FUSED
    STITCH --> FUSED
    TRANSFORM --> FUSED
    SPARSE --> FUSED
    
    QUANTIZER --> QUANT
    OBSERVERS --> QUANT
    GRAPH_MOD --> QUANT
    
    PATTERN --> OPT
    PLANNER --> OPT
    PDLL --> OPT
```

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:487-506](), [tools/torch_quant/torch_quant/quantizer.py:148-177](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:99-120]()

## Fusion Strategy Framework

The fusion system implements multiple strategies through a common `FusionStrategy` interface that determines which operations can be fused together:

```mermaid
graph TB
    subgraph "FusionStrategy Interface"
        FS["FusionStrategy"]
        FS_METHODS["isFusible()<br/>initFusionPattern()<br/>tryFuse()<br/>pruneFusionPattern()"]
    end
    
    subgraph "Concrete Strategies"
        BASE_CPU["BaseCpuFusionStrategy"]
        BASE_GPU["BaseGpuFusionStrategy"]
        STITCH_CPU["StitchCpuFusionStrategy"]
        STITCH_GPU["StitchGpuFusionStrategy"]
        TRANSFORM_CPU["TransformBasedCpuFusionStrategy"]
        TRANSFORM_GPU["TransformBasedGpuFusionStrategy"]
        SPARSE_BASE["SparseBaseFusionStrategy"]
    end
    
    subgraph "Fusion Types"
        KLOOP["kLoop"]
        KINPUT["kInput"]
        KSTITCH["kStitch"]
        KTRANSFORM["kTransform"]
        KWHERE["kWhere"]
        KSPARSE["kSparseReduction"]
    end
    
    subgraph "Pattern Analysis"
        PATTERN["FusionPattern"]
        PLANNER["FusionPlanner"]
        CLUSTER["Cluster"]
    end
    
    FS --> BASE_CPU
    FS --> BASE_GPU
    FS --> STITCH_CPU
    FS --> STITCH_GPU
    FS --> TRANSFORM_CPU
    FS --> TRANSFORM_GPU
    FS --> SPARSE_BASE
    
    BASE_CPU --> KLOOP
    BASE_GPU --> KLOOP
    STITCH_CPU --> KSTITCH
    STITCH_GPU --> KSTITCH
    TRANSFORM_CPU --> KTRANSFORM
    TRANSFORM_GPU --> KTRANSFORM
    SPARSE_BASE --> KSPARSE
    
    PLANNER --> PATTERN
    PLANNER --> CLUSTER
    PATTERN --> KLOOP
    PATTERN --> KINPUT
    PATTERN --> KSTITCH
```

### Fusion Pattern Types

The system supports several fusion pattern types, each optimized for different operation characteristics:

| Fusion Type | Description | Target Operations |
|-------------|-------------|-------------------|
| `kLoop` | Element-wise operations with same output shapes | `abs`, `add`, `mul`, `relu` |
| `kRowReduction` | 2D row reductions with element-wise ops | `reduce_sum` along row dimension |
| `kColReduction` | 2D column reductions with element-wise ops | `reduce_sum` along column dimension |
| `kStitch` | Multi-kernel fusion using shared memory | Complex reduction + element-wise |
| `kTransform` | Transform-dialect based GEMM fusion | `dot_general` + epilogue operations |
| `kWhere` | Sparse operations and where predicates | `where`, conditional operations |
| `kSparseReduction` | Sparse tensor reductions | Sparse matrix operations |

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:103-128](), [tao_compiler/mlir/disc/transforms/fusion_utils.cc:168-226](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:83-98]()

## Quantization System

The quantization system provides a comprehensive toolkit for model compression through reduced precision arithmetic:

```mermaid
graph TB
    subgraph "Quantizer Interface"
        QUANT["Quantizer"]
        BACKENDS["Backend.DISC<br/>Backend.FBGEMM<br/>Backend.REFERENCE<br/>Backend.MNN"]
        DEVICES["Device.X86<br/>Device.AARCH64<br/>Device.GPU"]
    end
    
    subgraph "Quantization Workflow"
        CALIB["calib()"]
        QAT["qat()"]
        AMP["amp()"]
        QUANTIZE["quantize()"]
    end
    
    subgraph "Observer System"
        MINMAX["MinMaxObserver"]
        HISTOGRAM["HistogramObserver"]
        PERCHANNEL["PerChannelMinMaxObserver"]
        LSQ["LSQObserver"]
        BIAS["BiasObserver"]
    end
    
    subgraph "Graph Modification"
        CONTEXT["GraphModContext"]
        QCONFIG["set_qconfig()"]
        INSERT_ACT["insert_act_observer()"]
        INSERT_W["insert_w_observer()"]
        TO_OBSERVED["quantizable_module_to_observed()"]
        TO_AMP["quantizable_module_to_amp()"]
    end
    
    subgraph "Module Types"
        OBSERVED["ObservedModule"]
        AMP_MOD["AmpModule"]
        QUANT_MOD["QuantizedModule"]
    end
    
    QUANT --> BACKENDS
    QUANT --> DEVICES
    QUANT --> CALIB
    QUANT --> QAT
    QUANT --> AMP
    QUANT --> QUANTIZE
    
    CALIB --> MINMAX
    CALIB --> HISTOGRAM
    CALIB --> PERCHANNEL
    
    QAT --> LSQ
    QAT --> BIAS
    
    CONTEXT --> QCONFIG
    CONTEXT --> INSERT_ACT
    CONTEXT --> INSERT_W
    CONTEXT --> TO_OBSERVED
    CONTEXT --> TO_AMP
    
    TO_OBSERVED --> OBSERVED
    TO_AMP --> AMP_MOD
    QUANTIZE --> QUANT_MOD
```

### Quantization Phases

The quantization process follows a structured workflow:

1. **Calibration Phase**: Uses `calib()` to collect statistics with observers
2. **QAT Phase**: Optional quantization-aware training with `qat()`
3. **AMP Phase**: Automatic mixed precision analysis with `amp()`
4. **Quantization Phase**: Final model conversion with `quantize()`

**Sources:** [tools/torch_quant/torch_quant/quantizer.py:197-213](), [tools/torch_quant/torch_quant/graph.py:207-267](), [tools/torch_quant/torch_quant/observer.py:102-180]()

## Transform Operations and Pattern Matching

The optimization engine uses pattern matching to identify and apply transformations:

```mermaid
graph TB
    subgraph "Pattern Recognition"
        FUSIBLE["isFusible()"]
        ELEMENT["isElementWise()"]
        REDUCTION["isRank2RowReduction()<br/>isRank2ColReduction()"]
        DOT["isSupportedDot()"]
    end
    
    subgraph "Pattern Creation"
        PATTERN_BASE["FusionPatternBase"]
        PATTERN["FusionPattern"]
        SKELETON["SkeletonGroup"]
        TILE["TileInfo"]
    end
    
    subgraph "Optimization Passes"
        INLINE["InputInlineFusionPattern"]
        ELEMENTAL["elementalLower()"]
        CACHE["createMaySpecificLoad()"]
    end
    
    subgraph "Transform Strategies"
        GEMM_EPILOGUE["GEMM + Epilogue Fusion"]
        BROADCAST["Broadcast Fusion"]
        CONST_FOLD["Constant Folding"]
    end
    
    FUSIBLE --> ELEMENT
    FUSIBLE --> REDUCTION
    FUSIBLE --> DOT
    
    PATTERN_BASE --> PATTERN
    PATTERN --> SKELETON
    PATTERN --> TILE
    
    PATTERN --> INLINE
    INLINE --> ELEMENTAL
    INLINE --> CACHE
    
    DOT --> GEMM_EPILOGUE
    ELEMENT --> BROADCAST
    ELEMENT --> CONST_FOLD
```

### Pattern Matching Functions

The system provides several utility functions for pattern recognition:

| Function | Purpose | Target Operations |
|----------|---------|-------------------|
| `isElementWise()` | Detects element-wise operations | Unary, binary, ternary ops |
| `isRank2RowReduction()` | Identifies row reductions | 2D tensor reductions |
| `isSupportedDot()` | Validates GEMM operations | `dot_general` operations |
| `isFusible()` | Determines fusion eligibility | All supported operations |

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.cc:374-451](), [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc:21-84](), [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc:27-119]()

## Integration with MLIR Pipeline

The optimization engine integrates with BladeDISC's MLIR-based compilation pipeline:

```mermaid
graph LR
    subgraph "Input Dialects"
        HLO["HLO Dialect"]
        LHLO["LHLO Dialect"]
    end
    
    subgraph "Optimization Passes"
        FUSION_PASS["disc-fusion"]
        SHAPE_OPT["shape-optimization"]
        CODEGEN["disc-codegen"]
    end
    
    subgraph "Fusion Pipeline"
        STRATEGY["FusionStrategy"]
        PLANNER["FusionPlanner"]
        PATTERN_MATCH["Pattern Matching"]
        CLUSTER["Clustering"]
    end
    
    subgraph "Output"
        FUSED_OPS["lmhlo.fusion"]
        OPTIMIZED["Optimized LHLO"]
        LLVM_IR["LLVM IR"]
    end
    
    HLO --> FUSION_PASS
    LHLO --> FUSION_PASS
    
    FUSION_PASS --> STRATEGY
    STRATEGY --> PLANNER
    PLANNER --> PATTERN_MATCH
    PATTERN_MATCH --> CLUSTER
    
    CLUSTER --> FUSED_OPS
    FUSED_OPS --> SHAPE_OPT
    SHAPE_OPT --> CODEGEN
    CODEGEN --> OPTIMIZED
    OPTIMIZED --> LLVM_IR
```

The optimization engine operates through MLIR passes that transform operations into optimized forms. The `disc-fusion` pass is the primary entry point that applies fusion strategies to identify optimization opportunities.

**Sources:** [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:136-175](), [tao_compiler/mlir/disc/transforms/fusion_utils.h:424-462](), [tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir:1-31]()

---

# Page: Fusion Strategies

# Fusion Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/transforms/codegen_utils.h](tao_compiler/mlir/disc/transforms/codegen_utils.h)
- [tao_compiler/mlir/disc/transforms/disc_gpu_kernel_to_blob.cc](tao_compiler/mlir/disc/transforms/disc_gpu_kernel_to_blob.cc)
- [tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_rocdl_ops.cc](tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_rocdl_ops.cc)
- [tao_compiler/mlir/disc/transforms/disc_specialize_fusion_with_speculation.cc](tao_compiler/mlir/disc/transforms/disc_specialize_fusion_with_speculation.cc)
- [tao_compiler/mlir/disc/transforms/fusion_utils.cc](tao_compiler/mlir/disc/transforms/fusion_utils.cc)
- [tao_compiler/mlir/disc/transforms/fusion_utils.h](tao_compiler/mlir/disc/transforms/fusion_utils.h)
- [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc](tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc)
- [tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc](tao_compiler/mlir/disc/transforms/input_inline_fusion_pattern.cc)
- [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc](tao_compiler/mlir/disc/transforms/lhlo_fusion.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-lmhlo-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion-shape-constraint.mlir](tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion-shape-constraint.mlir)
- [tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion.mlir](tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-fusion.mlir)
- [tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-legalize-roots-to-loops-shape-constraint.mlir](tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-legalize-roots-to-loops-shape-constraint.mlir)
- [tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-legalize-roots-to-loops.mlir](tao_compiler/mlir/disc/transforms/tests/gpu-only-lhlo-legalize-roots-to-loops.mlir)
- [tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation_shape_constraint.mlir](tao_compiler/mlir/disc/transforms/tests/specialize_fusion_with_speculation_shape_constraint.mlir)

</details>



## Purpose and Scope

This document covers BladeDISC's fusion strategies, which determine how operations are grouped and optimized together during compilation. Fusion strategies analyze computational graphs to identify patterns of operations that can be efficiently executed as single kernels, reducing memory overhead and improving performance.

For information about the compilation pipeline that uses these strategies, see [Compilation Pipeline](#2.1). For details about the runtime execution of fused operations, see [Runtime System](#5).

## Overview

BladeDISC implements multiple fusion strategies to handle different types of computational patterns across CPU and GPU devices. The fusion system operates on LHLO (Low-level HLO) operations and groups them into fusion patterns based on compatibility, performance characteristics, and hardware constraints.

```mermaid
graph TB
    subgraph "Input Operations"
        OPS["LHLO Operations<br/>- Elementwise<br/>- Reductions<br/>- Broadcasts<br/>- Dot/GEMM"]
    end
    
    subgraph "Fusion Analysis"
        FP["FusionPlanner"]
        FS["FusionStrategy"]
        SA["ShapeAnalysis"]
    end
    
    subgraph "Fusion Strategies"
        BASE["BaseFusionStrategy<br/>- BaseGpuFusionStrategy<br/>- BaseCpuFusionStrategy"]
        STITCH["StitchFusionStrategy<br/>- CPU/GPU variants"]
        TRANSFORM["TransformBasedStrategy<br/>- GEMM+Epilogue fusion"]
        DOT["DotGpuFusionStrategy<br/>- Specialized GEMM fusion"]
    end
    
    subgraph "Fusion Patterns"
        PATTERN["FusionPattern<br/>- Operation list<br/>- Fusion type<br/>- Dominant operation"]
    end
    
    subgraph "Output"
        FUSED["Fused Operations<br/>lmhlo.fusion blocks"]
    end
    
    OPS --> FP
    FP --> FS
    FP --> SA
    FS --> BASE
    FS --> STITCH
    FS --> TRANSFORM
    FS --> DOT
    BASE --> PATTERN
    STITCH --> PATTERN
    TRANSFORM --> PATTERN
    DOT --> PATTERN
    PATTERN --> FUSED
```

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:1-800](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:99-181]()

## Fusion Types

BladeDISC supports several fundamental fusion types that categorize different computational patterns:

| Fusion Type | Description | Use Case |
|-------------|-------------|----------|
| `kLoop` | Elementwise operations with same output shape | Element-wise arithmetic, activations |
| `kRowReduction` | 2D row reduction patterns | Reduce along columns (e.g., sum across features) |
| `kColReduction` | 2D column reduction patterns | Reduce along rows (e.g., batch reductions) |
| `kInput` | Mixed elementwise and reduction | Complex reduction epilogues |
| `kStitch` | Multi-kernel stitching with shared memory | CPU optimization for complex patterns |
| `kDot` | GEMM-focused fusion | Matrix multiplication optimizations |
| `kTransform` | Transform dialect-based fusion | Advanced scheduling for GEMM+epilogue |
| `kWhere` | Sparse conditional operations | Conditional execution patterns |
| `kLargeConcat` | Concatenation with many operands | Memory-bound concatenations |

```mermaid
graph LR
    subgraph "Elementwise Patterns"
        LOOP["kLoop<br/>Same shape operations"]
    end
    
    subgraph "Reduction Patterns"
        ROW["kRowReduction<br/>2D → 1D row-wise"]
        COL["kColReduction<br/>2D → 1D col-wise"]
        INPUT["kInput<br/>Mixed patterns"]
    end
    
    subgraph "Advanced Patterns"
        DOT["kDot<br/>GEMM operations"]
        TRANSFORM["kTransform<br/>GEMM+epilogue"]
        STITCH["kStitch<br/>Multi-kernel"]
        WHERE["kWhere<br/>Sparse operations"]
    end
    
    LOOP --> INPUT
    ROW --> INPUT
    COL --> INPUT
    DOT --> TRANSFORM
```

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:103-128](), [tao_compiler/mlir/disc/transforms/fusion_utils.cc:168-226]()

## Core Classes and Interfaces

### FusionPattern

The `FusionPattern` class represents a collection of operations that can be fused together:

```mermaid
classDiagram
    class FusionPatternBase {
        +FusionOpList op_list_
        +FusionValueList operands_
        +FusionValueList results_
        +getOpList() FusionOpList
        +getOperands() FusionValueList
        +getResults() FusionValueList
        +effectiveSize() int
    }
    
    class FusionPattern {
        +Operation* dominant_op_
        +FusionType fusion_type_
        +getDominantOp() Operation*
        +getFusionType() FusionType
        +isKLoopFusion() bool
        +isStitchFusion() bool
        +isTransformBasedFusion() bool
    }
    
    FusionPatternBase <|-- FusionPattern
```

### FusionStrategy Hierarchy

The strategy pattern is used to implement different fusion algorithms:

```mermaid
classDiagram
    class FusionStrategy {
        <<abstract>>
        +isFusible(Operation*) bool
        +initFusionPattern(ShapeAnalysis&, FusionPattern&) bool
        +tryFuse(ShapeAnalysis&, FusionPattern&, FusionPattern&, FusionPattern&) bool
        +pruneFusionPattern(ShapeAnalysis&, FusionPattern&, SmallVectorImpl<Operation*>&) bool
    }
    
    class PlacementAwareFusionStrategy {
        +DeviceStrategyMap deviceStrategyMap_
        +StringRef defaultDevice_
        +getStrategy(StringRef) FusionStrategy*
    }
    
    class BaseFusionStrategy {
        <<abstract>>
        +getEffectiveShape(FusionPattern&, Value) Value
        +checkSameShape(FusionPattern&, FusionPattern&, FusionPattern&) bool
    }
    
    class BaseGpuFusionStrategy {
        +isFusible(Operation*) bool
        +checkSameShape(...) bool
    }
    
    class BaseCpuFusionStrategy {
        +isFusible(Operation*) bool
        +getEffectiveShape(...) Value
    }
    
    class TransformBasedGpuFusionStrategy {
        +isFusible(Operation*) bool
        +initFusionPattern(...) bool
    }
    
    FusionStrategy <|-- PlacementAwareFusionStrategy
    FusionStrategy <|-- BaseFusionStrategy
    BaseFusionStrategy <|-- BaseGpuFusionStrategy
    BaseFusionStrategy <|-- BaseCpuFusionStrategy
    FusionStrategy <|-- TransformBasedGpuFusionStrategy
    PlacementAwareFusionStrategy --> FusionStrategy : "delegates to"
```

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:481-800](), [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc:1-308]()

## Base Fusion Strategies

### BaseFusionStrategy

The base strategy implements fundamental fusion logic for elementwise and reduction patterns:

- **kLoop Fusion**: Groups elementwise operations with compatible shapes
- **kInput Fusion**: Combines elementwise operations with reductions where reduction outputs are not consumed within the pattern
- **Shape Compatibility**: Ensures all operations in a pattern can execute with the same parallel loop structure

### BaseGpuFusionStrategy

GPU-specific optimizations include:
- Memory coalescing considerations
- Thread block size optimization
- Warp-level operation grouping
- Shared memory usage analysis

### BaseCpuFusionStrategy

CPU-specific optimizations include:
- Vectorization opportunities
- Cache-friendly access patterns
- Multi-threading scalability
- Memory bandwidth optimization

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:765-825](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:765-850]()

## Stitch Fusion Strategy

Stitch fusion implements sophisticated multi-kernel fusion for CPU, using shared memory to connect separate computation phases:

```mermaid
graph TB
    subgraph "Stitch Fusion Analysis"
        ROOTS["Root Analysis<br/>Find output operations"]
        DOM["Dominant Analysis<br/>Find largest buffer"]
        TILE["Tile Analysis<br/>Determine tile sizes"]
        PAR["Parallel Analysis<br/>Index propagation"]
        SUB["Sub-root Analysis<br/>Intermediate results"]
    end
    
    subgraph "Code Generation"
        SKEL["Skeleton Groups<br/>Loop structure"]
        SHMEM["Shared Memory<br/>Intermediate storage"]
        PARALLEL["Parallel Loops<br/>Tile-level execution"]
    end
    
    ROOTS --> DOM
    DOM --> TILE
    TILE --> PAR
    PAR --> SUB
    SUB --> SKEL
    SKEL --> SHMEM
    SHMEM --> PARALLEL
```

Key concepts in stitch fusion:
- **Sub-root operations**: Intermediate results cached in shared memory
- **Skeleton operations**: Operations that define the loop structure
- **Tile analysis**: Determines optimal tile sizes for memory hierarchy
- **Regular/Irregular xroots**: Classification based on tiling compatibility

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.h:616-752](), [tao_compiler/mlir/disc/transforms/fusion_utils.cc:1650-2200]()

## Transform-Based Fusion Strategy

Transform-based fusion targets GEMM operations and their epilogues using MLIR's Transform dialect:

### Supported Patterns

1. **Pure GEMM**: Single matrix multiplication operations
2. **GEMM + Elementwise Epilogue**: Matrix multiplication followed by elementwise operations
3. **GEMM + Broadcast Epilogue**: Matrix multiplication with broadcasting patterns

### Operation Support

Transform-based strategies support:
- `lmhlo.dot_general` operations (2D only, no batching currently)
- Elementwise operations: `add`, `mul`, `abs`, `tanh`, etc.
- Broadcast operations: `broadcast_in_dim`, `dynamic_broadcast_in_dim`
- Scalar constants for epilogue operations

```mermaid
graph LR
    subgraph "Input Pattern"
        A["Input A<br/>MemRef"]
        B["Weight B<br/>MemRef/Const"]
        C["Output C<br/>MemRef"]
        BIAS["Bias<br/>Scalar/Broadcast"]
    end
    
    subgraph "Transform Fusion"
        DOT["dot_general<br/>A × B → C"]
        EPILOGUE["Elementwise<br/>C + bias → output"]
    end
    
    A --> DOT
    B --> DOT
    DOT --> C
    DOT --> EPILOGUE
    BIAS --> EPILOGUE
```

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils_transform_based.cc:78-305]()

## Fusion Planning Process

The `FusionPlanner` orchestrates the fusion process using a multi-stage approach:

### Stage 1: Graph Construction
1. Build dependency graph from operation operands/results
2. Create initial single-operation clusters
3. Detect cycles to prevent invalid fusion

### Stage 2: Edge Contraction
1. Iterate through operations in post-order
2. Attempt to merge adjacent clusters using fusion strategies
3. Validate that merging doesn't create cycles

### Stage 3: Horizontal Fusion
1. Identify independent operation clusters
2. Attempt cross-pattern fusion for compatible operations
3. Insert virtual edges to test fusion feasibility

### Stage 4: Pattern Finalization
1. Prune invalid operations from patterns
2. Rebuild cluster structures for excluded operations
3. Sort operations within patterns for topological order

```mermaid
graph TB
    subgraph "Fusion Pipeline"
        INIT["Initialize Clusters<br/>One operation per cluster"]
        CONTRACT["Edge Contraction<br/>Merge producer-consumer"]
        HORIZONTAL["Horizontal Fusion<br/>Merge independent ops"]
        FINALIZE["Pattern Finalization<br/>Validate and cleanup"]
    end
    
    subgraph "Data Structures"
        GRAPH["GraphCycles<br/>Dependency tracking"]
        CLUSTER["Cluster Storage<br/>FusionPattern instances"]
        UNION["EquivalenceClasses<br/>Cluster membership"]
    end
    
    INIT --> CONTRACT
    CONTRACT --> HORIZONTAL
    HORIZONTAL --> FINALIZE
    
    GRAPH --> CONTRACT
    CLUSTER --> CONTRACT
    UNION --> CONTRACT
```

**Sources:** [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:135-175](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:465-637]()

## Hardware-Specific Optimizations

### GPU Optimizations

- **Warp-level operations**: Shuffle operations and warp reductions
- **Shared memory usage**: Intermediate result caching
- **Coalesced memory access**: Optimize memory access patterns
- **Thread block size**: Balance occupancy and resource usage

### CPU Optimizations

- **Vectorization**: SIMD instruction utilization
- **Cache optimization**: Minimize cache misses through tiling
- **Thread-level parallelism**: Multi-core utilization
- **Memory bandwidth**: Minimize memory traffic through fusion

**Sources:** [tao_compiler/mlir/disc/transforms/codegen_utils.h:34-170](), [tao_compiler/mlir/disc/transforms/fusion_utils.cc:2500-3000]()

## Environment Controls

BladeDISC provides several environment variables to control fusion behavior:

| Variable | Purpose | Default |
|----------|---------|---------|
| `DISC_ENABLE_HORIZONTAL_FUSION` | Enable cross-pattern fusion | true |
| `DISC_ENABLE_TRANSFORM_SCHEDULE` | Use transform-based strategies | false |
| `DISC_ENABLE_STITCH_FUSION` | Enable stitch fusion for CPU | true |
| `DISC_CPU_ENABLE_EAGER_TRANSPOSE_FUSION` | Eager transpose fusion | false |
| `DISC_MEM_INTENSIVE_OPT_EXPERIMENTAL` | Memory-intensive optimizations | false |

**Sources:** [tao_compiler/mlir/disc/transforms/fusion_utils.cc:56-71](), [tao_compiler/mlir/disc/transforms/lhlo_fusion.cc:370-490]()

---

# Page: Transform Operations and Pattern Matching

# Transform Operations and Pattern Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll)
- [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir](tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir)
- [tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc](tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/BUILD](tao_compiler/mlir/disc/tools/disc-transform/BUILD)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc](tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.cc](tao_compiler/mlir/disc/tools/disc-transform/utils.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.h](tao_compiler/mlir/disc/tools/disc-transform/utils.h)
- [tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc](tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc)
- [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc](tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc)
- [tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc](tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc)
- [third_party/bazel/acl/acl_gemm_hybrid_indirect.patch](third_party/bazel/acl/acl_gemm_hybrid_indirect.patch)

</details>



This document covers BladeDISC's transform operations and pattern matching infrastructure, which provides a powerful framework for applying graph optimizations through both declarative PDLL patterns and imperative transform dialect operations. This system enables fine-grained control over compilation transformations and optimization scheduling.

For information about fusion strategies and operation clustering, see [Fusion Strategies](#4.1). For details about the quantization system that leverages these patterns, see [Quantization System](#4.3).

## Purpose and Architecture

The transform operations and pattern matching system in BladeDISC serves as the foundation for applying sophisticated optimizations through two complementary approaches:

1. **PDLL Pattern Matching**: Declarative pattern definitions that match and rewrite specific operation sequences
2. **Transform Dialect Operations**: Imperative operations that perform complex transformations on matched IR

### Transform System Architecture

```mermaid
flowchart TD
    subgraph "Pattern Definition"
        PDLL["PDLL Files<br/>(.pdll)"]
        TD["Transform Dialect<br/>Operations"]
    end
    
    subgraph "Pattern Compilation"
        PC["PDLL Compiler"]
        TDI["Transform Dialect<br/>Interpreter"]
    end
    
    subgraph "Execution Engine"
        PM["Pattern Matcher"]
        TE["Transform Executor"]
        PS["Pattern Scheduler"]
    end
    
    subgraph "Target IR"
        HLO["HLO Dialect"]
        LINALG["Linalg Dialect"]
        CUSTOM["Custom Dialects"]
    end
    
    PDLL --> PC
    TD --> TDI
    PC --> PM
    TDI --> TE
    PM --> PS
    TE --> PS
    PS --> HLO
    PS --> LINALG
    PS --> CUSTOM
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h:1-56](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:1-201]()

## Transform Dialect Operations

The transform dialect provides imperative operations for complex IR transformations. These operations are defined in TableGen and implemented in C++.

### Core Transform Operations

```mermaid
graph TB
    subgraph "Buffer Management"
        DISCBufferizeOp["DISCBufferizeOp<br/>Comprehensive Bufferization"]
        PromoteDotOperandsOp["DISCPromoteDotOperandsOp<br/>Operand Promotion"]
    end
    
    subgraph "Pattern Application"
        ApplyPatternsOp["ApplyPatternsOp<br/>Greedy Pattern Rewriting"]
        FoldProducerExtractSliceOp["FoldProducerExtractSliceOp<br/>Slice Folding"]
    end
    
    subgraph "Loop Transformations"
        CacheReadOp["CacheReadOp<br/>Cache Optimization"]
        LowerMultiLevelPackToLoopOp["LowerMultiLevelPackToLoopOp<br/>Pack Lowering"]
        DecomposeVectorsOp["DecomposeVectorsOp<br/>Vector Decomposition"]
    end
    
    subgraph "Fusion Operations"
        LinalgFuseOperandOp["LinalgFuseOperandOp<br/>Operand Fusion"]
        LinalgFuseProducersOp["LinalgFuseProducersOp<br/>Producer Fusion"]
        DISCFuseIntoContainingOp["DISCFuseIntoContainingOp<br/>Container Fusion"]
    end
    
    subgraph "GPU Specific"
        DISCForallToGPUCTAsOp["DISCForallToGPUCTAsOp<br/>CTA Mapping"]
        DISCVectorToMMAConversionOp["DISCVectorToMMAConversionOp<br/>MMA Conversion"]
    end
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td:31-706](), [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc:68-276]()

### Transform Operation Implementation

Transform operations are implemented following MLIR's transform dialect interface. Key components include:

| Component | Purpose | Example |
|-----------|---------|---------|
| `TransformOpInterface` | Base interface for transform operations | All transform ops implement this |
| `FunctionalStyleTransformOpTrait` | For ops that don't modify handles | `ApplyPatternsOp` |
| `TransformEachOpTrait` | For ops applied to each payload operation | `FoldProducerExtractSliceOp` |
| `MemoryEffectsOpInterface` | Memory effect specification | Used for optimization ordering |

The `DISCBufferizeOp` provides comprehensive bufferization with DISC-specific optimizations:

```cpp
DiagnosedSilenceableFailure DISCBufferizeOp::apply(
    transform::TransformResults& results, transform::TransformState& state) {
  auto payload = state.getPayloadOps(getTarget());
  auto moduleOp = cast<ModuleOp>(*payload.begin());
  auto options = getBufferizationOptions(getTargetGpu());
  
  // Bufferize tensor.empty operations first
  if (failed(bufferizeTensorEmptyOps(state, moduleOp, options))) {
    return mlir::emitDefiniteFailure(state.getTopLevel(),
                                     "failed to bufferize tensor.empty.");
  }
  
  // Apply one-shot module bufferization
  if (failed(bufferization::runOneShotModuleBufferize(moduleOp, options)))
    return mlir::emitDefiniteFailure(state.getTopLevel(),
                                     "bufferization failed.");
}
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc:240-276]()

## PDLL Pattern Matching

PDLL (Pattern Definition Language) enables declarative specification of optimization patterns. The system uses PDLL for matching complex operation sequences and generating optimized replacements.

### PDLL Pattern Structure

```mermaid
flowchart LR
    subgraph "Pattern Definition"
        MP["Match Phase<br/>Define IR Pattern"]
        RP["Rewrite Phase<br/>Generate Replacement"]
    end
    
    subgraph "Pattern Execution"
        PM["Pattern Matcher"]
        RG["Rewrite Generator"]
        IR["IR Transformer"]
    end
    
    MP --> PM
    RP --> RG
    PM --> RG
    RG --> IR
```

Example PDLL pattern for quantized GEMM optimization:

```pdll
Pattern TorchDequantLinearS32BiasQuantOp {
  /// match phase: define the pattern
  let input_dequantize_op = op<torch.operator>(
    input: Value, input_scale: Value, input_zero_point: Value, ...
  ){ name = attr<"\"torch_blade.dequantize\"">};

  let weight_dequantize_op = op<torch.operator>(
    weight: Value, weight_scale: Value, weight_zero_point: Value, ...
  ){ name = attr<"\"torch_blade.dequantize\"">};

  let gemm = op<torch.aten.linear>(
      input_dequantize_op.0,
      weight_dequantize_op.0,
      bias_dequantize_op.0
  );

  let output_quantize_op = op<torch.operator>(
      gemm.0, output_scale: Value, output_zero_point: Value, ...
   ){ name = attr<"\"torch_blade.quantize\"">};

  /// rewrite phase
  rewrite output_quantize_op with {
    let inputs = PackValue_9(attr<"\"in\"">, input, weight, bias, 
                            input_scale, input_zero_point, ...);
    let outputs = PackValue_1(attr<"\"out\"">, output_quantize_op.0);
    let infos = CreateTorchCustomCall(attr<"\"op\"">, inputs, outputs);
    
    SetAttr(infos.op, attr<"\"call_target_name\"">, attr<"\"ral_pdll_qgemm\"">);
    // Set additional attributes...
    
    let rs = UnpackValue_1(infos.new_outputs);
    replace output_quantize_op with rs;
  };
}
```

Sources: [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll:14-104]()

### Pattern Helper Functions

PDLL patterns use predefined helper functions for common operations:

| Function | Purpose | Usage |
|----------|---------|-------|
| `PackValue_N` | Pack multiple values into ValueRange | Input/output preparation |
| `UnpackValue_N` | Unpack ValueRange into individual values | Result extraction |
| `CreateTorchCustomCall` | Generate custom call operations | Op creation |
| `SetAttr` | Set operation attributes | Attribute configuration |
| `SetCustomAttr` | Set custom attributes | DISC-specific metadata |

Sources: [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll:1-11]()

## Pattern Application and Scheduling

The transform system provides sophisticated scheduling of pattern applications through the transform dialect interpreter.

### Transform Execution Flow

```mermaid
sequenceDiagram
    participant TSM as "Transform Schedule Module"
    participant TDI as "Transform Dialect Interpreter"
    participant PM as "Pattern Matcher"
    participant TE as "Transform Executor"
    participant IR as "Target IR"
    
    TSM->>TDI: Load transform schedule
    TDI->>PM: Initialize pattern matching
    PM->>TE: Match patterns
    TE->>IR: Apply transformations
    IR->>TE: Updated IR
    TE->>TDI: Transformation results
    TDI->>TSM: Final optimized IR
```

The transform dialect interpreter coordinates pattern application:

```cpp
void DiscTransformDialectInterpreterPass::runOnOperation() {
  ModuleOp module = getOperation();
  
  if (transformFileName_.empty()) {
    // Parse transform ops from the module itself
    auto transformModule = ModuleOp::create(module->getLoc());
    auto b = OpBuilder::atBlockBegin(transformModule.getBody());
    for (auto op : module.getBody()->getOps<transform::TransformOpInterface>())
      b.clone(*op);

    // Apply the transform IR
    for (auto op : transformModule.getBody()->getOps<transform::TransformOpInterface>()) {
      if (failed(transform::applyTransforms(
              module, op, {},
              transform::TransformOptions().enableExpensiveChecks(enableExpensiveChecks_))))
        return signalPassFailure();
    }
  }
}
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:125-167]()

## Key Transform Operations

### Pattern-Based Canonicalization

The `ApplyPatternsOp` enables application of canonicalization patterns:

```cpp
DiagnosedSilenceableFailure ApplyPatternsOp::applyToOne(
    Operation *target,
    transform::ApplyToEachResultList &results,
    transform::TransformState &state) {
  
  if (!target->hasTrait<OpTrait::IsolatedFromAbove>()) {
    auto diag = emitOpError("applies only to isolated-from-above targets");
    diag.attachNote(target->getLoc()) << "non-isolated target";
    return DiagnosedSilenceableFailure::definiteFailure();
  }

  RewritePatternSet patterns(target->getContext());
  if (getCanonicalization()) {
    // Add canonicalization patterns for all registered dialects
    for (Dialect *dialect : target->getContext()->getLoadedDialects())
      dialect->getCanonicalizationPatterns(patterns);
    for (RegisteredOperationName op : target->getContext()->getRegisteredOperations())
      op.getCanonicalizationPatterns(patterns, target->getContext());
  }

  GreedyRewriteConfig config;
  LogicalResult result = applyPatternsAndFoldGreedily(target, std::move(patterns), config);
  return DiagnosedSilenceableFailure(result);
}
```

The operation includes several pattern categories for optimization:

| Pattern Type | Implementation | Purpose |
|--------------|----------------|---------|
| `FoldExtractSliceOfExtractSlicePattern` | Slice operation folding | Reduce redundant tensor operations |
| `FoldFullSelectedExtractSlicePattern` | Full slice elimination | Remove unnecessary extractions |
| `TransferReadOfFillOpPattern` | Vector transfer optimization | Optimize vector operations |
| `FoldMultiLevelPackOfConstantWrapperPattern` | Constant folding | Compile-time optimization |

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc:347-590]()

### Fusion Operations

The system provides multiple fusion strategies through dedicated transform operations:

```cpp
// Operand fusion
transform_dialect::LinalgFuseOperandOp buildLinalgFuseOperandOp(
    OpBuilder& b, Location& loc, Value target, int64_t operand_idx) {
  auto transformOpType = transform::AnyOpType::get(b.getContext());
  return b.create<transform_dialect::LinalgFuseOperandOp>(loc, transformOpType,
                                                         target, operand_idx);
}

// Producer fusion
transform_dialect::LinalgFuseProducersOp buildLinalgFuseProducersOp(
    OpBuilder& b, Location& loc, Value target, ValueRange producers) {
  auto transformOpType = transform::AnyOpType::get(b.getContext());
  return b.create<transform_dialect::LinalgFuseProducersOp>(
      loc, transformOpType, target, producers);
}
```

Sources: [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc:292-297]()

## Integration with Optimization Pipeline

Transform operations integrate seamlessly with BladeDISC's compilation pipeline through schedule factories and pattern descriptions.

### Schedule Assignment Process

```mermaid
flowchart TD
    subgraph "Pattern Recognition"
        PD["PatternDescription<br/>Pattern Metadata"]
        SF["ScheduleFactory<br/>Schedule Generator"]
    end
    
    subgraph "Transform Generation"
        TSB["Transform Schedule<br/>Builder"]
        TOP["Transform Operations<br/>Creation"]
    end
    
    subgraph "Execution"
        TDI["Transform Dialect<br/>Interpreter"]
        OIR["Optimized IR<br/>Output"]
    end
    
    PD --> SF
    SF --> TSB
    TSB --> TOP
    TOP --> TDI
    TDI --> OIR
```

The system uses pattern-specific schedules for different optimization scenarios:

```cpp
class ParsedFromFileScheduleFactory : public ScheduleFactoryWithNoGuard {
public:
  explicit ParsedFromFileScheduleFactory(int64_t id, PatternKind kind,
                                         ArrayRef<StringRef> tags,
                                         DeviceType deviceType,
                                         ModuleOp transformModule);
  LogicalResult assignSchedule(PatternDescription&, ModuleOp, DeviceInfo) override;

private:
  ModuleOp transformModule_;
};

LogicalResult ParsedFromFileScheduleFactory::assignSchedule(
    PatternDescription& pd, ModuleOp m, DeviceInfo deviceInfo) {
  OpBuilder b(m);
  for (auto& op : transformModule_.getBody()->getOperations()) {
    if (!isa<transform::TransformOpInterface>(&op)) continue;
    m.push_back(b.clone(op));
  }
  return success();
}
```

Sources: [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc:451-478]()

### Transform Naming and Tracking

The system uses consistent naming for tracking transformations:

```cpp
class TransformNameAssigner {
public:
  TransformNameAssigner(ArrayRef<Operation*> ops);
  std::string nameNewOperation(Operation* op);
  const std::unordered_map<Operation*, std::string>& getNameMap();

private:
  std::unordered_map<std::string, int> nameCounterMap_;
  std::unordered_map<Operation*, std::string> nameMap_;
};

std::string TransformNameAssigner::nameNewOperation(Operation* op) {
  SmallString<128> fullName;
  auto opName = op->getName().stripDialect().str();
  fullName.append(opName);
  if (auto cnt = nameCounterMap_[opName]++) {
    fullName.append(("_" + Twine(cnt)).str());
  }
  return nameMap_[op] = fullName.str();
}
```

The transform system leverages the `disc.transform.name` attribute for operation identification and targeted optimization application.

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:27-42](), [tao_compiler/mlir/disc/tools/disc-transform/utils.h:27-30]()

---

# Page: Quantization System

# Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/tests/disc/ops/test_factory_like.py](pytorch_blade/tests/disc/ops/test_factory_like.py)
- [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py)
- [pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py](pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py)
- [pytorch_blade/tests/disc/testing_base.py](pytorch_blade/tests/disc/testing_base.py)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll)
- [pytorch_blade/tests/torch-disc-pdll/utils.cpp](pytorch_blade/tests/torch-disc-pdll/utils.cpp)
- [tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc](tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir](tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir)
- [tools/torch_quant/README.md](tools/torch_quant/README.md)
- [tools/torch_quant/bert_ptq_demo.py](tools/torch_quant/bert_ptq_demo.py)
- [tools/torch_quant/tests/models.py](tools/torch_quant/tests/models.py)
- [tools/torch_quant/tests/test_amp_module.py](tools/torch_quant/tests/test_amp_module.py)
- [tools/torch_quant/tests/test_bias_releated_situations.py](tools/torch_quant/tests/test_bias_releated_situations.py)
- [tools/torch_quant/tests/test_histogram_observer.py](tools/torch_quant/tests/test_histogram_observer.py)
- [tools/torch_quant/tests/test_min_max_observer.py](tools/torch_quant/tests/test_min_max_observer.py)
- [tools/torch_quant/tests/test_module_copy_and_replace.py](tools/torch_quant/tests/test_module_copy_and_replace.py)
- [tools/torch_quant/tests/test_module_fx_trace.py](tools/torch_quant/tests/test_module_fx_trace.py)
- [tools/torch_quant/tests/test_pass_fuse_modules.py](tools/torch_quant/tests/test_pass_fuse_modules.py)
- [tools/torch_quant/tests/test_pass_quantizable_module_to_amp.py](tools/torch_quant/tests/test_pass_quantizable_module_to_amp.py)
- [tools/torch_quant/tests/test_quantizer.py](tools/torch_quant/tests/test_quantizer.py)
- [tools/torch_quant/torch_quant/amp_module.py](tools/torch_quant/torch_quant/amp_module.py)
- [tools/torch_quant/torch_quant/graph.py](tools/torch_quant/torch_quant/graph.py)
- [tools/torch_quant/torch_quant/module.py](tools/torch_quant/torch_quant/module.py)
- [tools/torch_quant/torch_quant/observed_module.py](tools/torch_quant/torch_quant/observed_module.py)
- [tools/torch_quant/torch_quant/observer.py](tools/torch_quant/torch_quant/observer.py)
- [tools/torch_quant/torch_quant/quantizer.py](tools/torch_quant/torch_quant/quantizer.py)

</details>



The BladeDISC Quantization System provides a comprehensive toolkit for quantizing PyTorch models to reduce memory footprint and computational complexity while maintaining accuracy. The system supports post-training quantization (PTQ), quantization-aware training (QAT), and automatic mixed precision (AMP) across multiple hardware backends including CPU, GPU, and specialized accelerators.

For general optimization strategies including fusion, see [Optimization Engine](#4). For runtime execution of quantized models, see [Runtime System](#5).

## System Architecture

The quantization system follows a modular architecture with clear separation between quantization logic, graph transformations, and backend-specific optimizations:

```mermaid
graph TB
    subgraph "PyTorch Frontend"
        MODEL["PyTorch Model"]
        FX["FX Tracer"]
        FILTER["ModuleFilter"]
    end
    
    subgraph "Quantization Core"
        QUANTIZER["Quantizer"]
        OBSERVERS["Observer System"]
        CONTEXT["GraphModContext"]
    end
    
    subgraph "Graph Transformation Pipeline"
        TRACE["fx_trace()"]
        PASSES["Graph Passes"]
        QCONFIG["set_qconfig()"]
        FUSION["fuse_modules()"]
        INSERT_OB["insert_observers()"]
        MODULE_CONV["module_conversion()"]
    end
    
    subgraph "Backend Systems"
        DISC_BE["DISC Backend"]
        FBGEMM_BE["FBGEMM Backend"]
        REF_BE["Reference Backend"]
        MNN_BE["MNN Backend"]
    end
    
    subgraph "Compilation Integration"
        PDLL["PDLL Patterns"]
        MHLO["MHLO Conversion"]
        DISC_OPT["DISC Optimization"]
    end
    
    MODEL --> FX
    FX --> TRACE
    FILTER --> TRACE
    TRACE --> CONTEXT
    QUANTIZER --> OBSERVERS
    QUANTIZER --> CONTEXT
    CONTEXT --> PASSES
    PASSES --> QCONFIG
    QCONFIG --> FUSION
    FUSION --> INSERT_OB
    INSERT_OB --> MODULE_CONV
    
    QUANTIZER --> DISC_BE
    QUANTIZER --> FBGEMM_BE
    QUANTIZER --> REF_BE
    QUANTIZER --> MNN_BE
    
    DISC_BE --> PDLL
    PDLL --> MHLO
    MHLO --> DISC_OPT
```

Sources: [tools/torch_quant/torch_quant/quantizer.py:1-386](), [tools/torch_quant/torch_quant/graph.py:1-465](), [tools/torch_quant/torch_quant/module.py:1-158]()

## Quantizer Class and Backend Support

The `Quantizer` class serves as the main interface for the quantization system, supporting multiple backends and hardware configurations:

```mermaid
graph TB
    subgraph "Quantizer Configuration"
        QUANTIZER_CLASS["Quantizer"]
        BACKEND_ENUM["Backend Enum"]
        DEVICE_ENUM["Device Enum"]
        MODULE_FILTER_CLASS["ModuleFilter"]
    end
    
    subgraph "Backend Implementations"
        REFERENCE["Backend.REFERENCE<br/>PyTorch Reference"]
        DISC["Backend.DISC<br/>BladeDISC Compiler"]
        FBGEMM["Backend.FBGEMM<br/>x86 VNNI Support"]
        MNN_BACKEND["Backend.MNN<br/>Mobile Optimization"]
    end
    
    subgraph "Device Support"
        X86["Device.X86<br/>Intel CPUs"]
        AARCH64["Device.AARCH64<br/>ARM CPUs"] 
        GPU["Device.GPU<br/>NVIDIA/AMD GPUs"]
    end
    
    subgraph "Observer Configurations"
        ACT_OB["DEFAULT_ACT_OB_CTR"]
        W_OB["DEFAULT_W_OB_CTR"]
        BIAS_OB["DEFAULT_BIAS_OB_CTR"]
        QAT_OB["DEFAULT_QAT_OB_CTR"]
    end
    
    QUANTIZER_CLASS --> BACKEND_ENUM
    QUANTIZER_CLASS --> DEVICE_ENUM
    QUANTIZER_CLASS --> MODULE_FILTER_CLASS
    
    BACKEND_ENUM --> REFERENCE
    BACKEND_ENUM --> DISC
    BACKEND_ENUM --> FBGEMM
    BACKEND_ENUM --> MNN_BACKEND
    
    DEVICE_ENUM --> X86
    DEVICE_ENUM --> AARCH64
    DEVICE_ENUM --> GPU
    
    QUANTIZER_CLASS --> ACT_OB
    QUANTIZER_CLASS --> W_OB
    QUANTIZER_CLASS --> BIAS_OB
    QUANTIZER_CLASS --> QAT_OB
```

The `Quantizer` class provides four main workflow methods:

| Method | Purpose | Output |
|--------|---------|--------|
| `calib()` | Calibrate quantization parameters | Model with observers for data collection |
| `qat()` | Quantization-aware training | Model with fake quantization for training |
| `amp()` | Automatic mixed precision | Model with AmpModule for sensitivity analysis |
| `quantize()` | Final quantization | Quantized model ready for inference |

Sources: [tools/torch_quant/torch_quant/quantizer.py:148-386](), [tools/torch_quant/torch_quant/quantizer.py:50-118]()

## Observer System

The observer system tracks activation and weight statistics during calibration to determine optimal quantization parameters:

```mermaid
graph TB
    subgraph "Observer Hierarchy"
        OBSERVER_BASE["Observer (Abstract)"]
        MINMAX["MinMaxObserver"]
        PERCHANNEL["PerChannelMinMaxObserver"]
        HISTOGRAM["HistogramObserver"]
        BIAS_OBS["BiasObserver"]
        LSQ["LSQObserver"]
    end
    
    subgraph "Quantization Parameters"
        QPARAMS["QParams"]
        SCALE["scale: Tensor"]
        ZERO_POINT["zero_point: Tensor"]
        QSCHEME["qscheme: torch.qscheme"]
        DTYPE["dtype: torch.dtype"]
        CH_AXIS["ch_axis: int"]
    end
    
    subgraph "Modes"
        OBSERVE_MODE["observe: bool"]
        FAKE_QUANT_MODE["fake_quant: bool"]
    end
    
    OBSERVER_BASE --> MINMAX
    OBSERVER_BASE --> PERCHANNEL
    OBSERVER_BASE --> HISTOGRAM
    OBSERVER_BASE --> BIAS_OBS
    OBSERVER_BASE --> LSQ
    
    OBSERVER_BASE --> QPARAMS
    QPARAMS --> SCALE
    QPARAMS --> ZERO_POINT
    QPARAMS --> QSCHEME
    QPARAMS --> DTYPE
    QPARAMS --> CH_AXIS
    
    OBSERVER_BASE --> OBSERVE_MODE
    OBSERVER_BASE --> FAKE_QUANT_MODE
```

### Observer Types and Usage

| Observer Type | Quantization Scheme | Use Case |
|---------------|-------------------|----------|
| `MinMaxObserver` | Per-tensor symmetric/affine | Activations, simple cases |
| `PerChannelMinMaxObserver` | Per-channel symmetric | Weights (convolution/linear layers) |
| `HistogramObserver` | Per-tensor with outlier handling | Activations with complex distributions |
| `BiasObserver` | Derived from input/weight observers | Bias terms (scale = input_scale × weight_scale) |
| `LSQObserver` | Learnable scale quantization | QAT training with learnable parameters |

Sources: [tools/torch_quant/torch_quant/observer.py:102-442](), [tools/torch_quant/torch_quant/observer.py:29-35]()

## Graph Modification Pipeline

The graph modification system transforms PyTorch models through a series of passes implemented in the `GraphModContext`:

```mermaid
graph LR
    subgraph "Input"
        ORIG_MODEL["Original Model"]
        FX_TRACE["fx_trace()"]
    end
    
    subgraph "Graph Passes"
        SET_QCONFIG["set_qconfig()"]
        FUSE_MODULES["fuse_modules()"]
        INSERT_ACT["insert_act_observer()"]
        INSERT_W["insert_w_observer()"]
        TO_OBSERVED["quantizable_module_to_observed()"]
        TO_REF["quantizable_module_to_ref()"]
        TO_FBGEMM["q_ref_dq_to_fbgemm()"]
        TO_AMP["quantizable_module_to_amp()"]
    end
    
    subgraph "Backend-Specific Flows"
        DISC_FLOW["DISC Flow"]
        REF_FLOW["Reference Flow"] 
        FBGEMM_FLOW["FBGEMM Flow"]
        AMP_FLOW["AMP Flow"]
    end
    
    ORIG_MODEL --> FX_TRACE
    FX_TRACE --> SET_QCONFIG
    
    SET_QCONFIG --> DISC_FLOW
    SET_QCONFIG --> REF_FLOW
    SET_QCONFIG --> FBGEMM_FLOW
    SET_QCONFIG --> AMP_FLOW
    
    DISC_FLOW --> INSERT_ACT
    REF_FLOW --> FUSE_MODULES
    FBGEMM_FLOW --> FUSE_MODULES
    AMP_FLOW --> INSERT_W
    
    INSERT_ACT --> TO_OBSERVED
    FUSE_MODULES --> INSERT_ACT
    INSERT_W --> TO_AMP
```

### Pass Descriptions

| Pass Function | Purpose | Backend Support |
|---------------|---------|-----------------|
| `set_qconfig()` | Configure quantization settings for modules | All |
| `fuse_modules()` | Fuse Conv+ReLU, Linear+ReLU patterns | Reference, FBGEMM |
| `insert_act_observer()` | Insert activation observers in graph | All |
| `insert_w_observer()` | Insert weight observers in modules | All |
| `observer_to_qdq()` | Convert observers to quantize/dequantize ops | Reference, FBGEMM |
| `quantizable_module_to_observed()` | Replace modules with observed versions | DISC, MNN |
| `fold_qdq()` | Fold quantize/dequantize pairs | FBGEMM |

Sources: [tools/torch_quant/torch_quant/graph.py:207-465](), [tools/torch_quant/torch_quant/graph.py:76-201]()

## PDLL Pattern Integration

The quantization system integrates with BladeDISC compilation through PDLL (Pattern Definition Language) patterns that match and rewrite quantization operations:

```mermaid
graph TB
    subgraph "PDLL Pattern Files"
        FAKE_QUANT_PDLL["fake_quant.pdll"]
        DEQUANT_GEMM["dequant_gemm_quant.pdll"]
        WEIGHT_ONLY["weight_only_qgemm.pdll"]
        BIAS_QUANT["dequant_gemm_quant_bias_quant.pdll"]
    end
    
    subgraph "PyTorch Operations"
        FAKE_QUANT_OP["torch_blade.fake_quant"]
        LINEAR_OP["torch.aten.linear"]
        MATMUL_OP["torch.aten.matmul"]
        DEQUANT_OP["torch_blade.dequantize"]
    end
    
    subgraph "MHLO Operations"
        QUANTIZE_OP["mhlo_disc.quantize"]
        DEQUANTIZE_OP["mhlo_disc.dequantize"]
        CUSTOM_CALL["mhlo_disc.custom_call_v2"]
    end
    
    subgraph "Runtime Kernels"
        RAL_QGEMM["ral_pdll_qgemm"]
        RAL_WEIGHT_ONLY["ral_pdll_weight_only_qgemm"]
    end
    
    FAKE_QUANT_PDLL --> FAKE_QUANT_OP
    DEQUANT_GEMM --> LINEAR_OP
    WEIGHT_ONLY --> MATMUL_OP
    
    FAKE_QUANT_OP --> QUANTIZE_OP
    FAKE_QUANT_OP --> DEQUANTIZE_OP
    LINEAR_OP --> CUSTOM_CALL
    MATMUL_OP --> CUSTOM_CALL
    
    CUSTOM_CALL --> RAL_QGEMM
    CUSTOM_CALL --> RAL_WEIGHT_ONLY
```

### Key PDLL Pattern Transformations

| Pattern | Input Operations | Output Operations | Purpose |
|---------|-----------------|-------------------|---------|
| `TorchFakeQuantOp` | `torch_blade.fake_quant` | `torch_blade.quantize` + `torch_blade.dequantize` | Split fake quantization into explicit quantize/dequantize |
| `TorchDequantGemmQuantOp` | `dequantize` + `linear` + `quantize` | `mhlo_disc.custom_call_v2` | Fuse quantized linear operation |
| `TorchWeightOnlyQuantOp` | `dequantize` + `matmul` | `mhlo_disc.custom_call_v2` | Weight-only quantization for inference |

Sources: [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll:1-73](), [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll:1-98](), [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll:1-107]()

## Quantization Workflow

The typical quantization workflow involves multiple phases, each producing a different model variant:

```mermaid
flowchart TD
    subgraph "1. Model Preparation"
        ORIGINAL["Original PyTorch Model"]
        MODULE_FILTER["Apply ModuleFilter"]
        FX_TRACE_STEP["FX Trace with Filtering"]
    end
    
    subgraph "2. Calibration Phase"
        CALIB_MODEL["quantizer.calib()"]
        RUN_CALIB["Run on Calibration Data"]
        COLLECT_STATS["Collect Statistics"]
    end
    
    subgraph "3. Optional: AMP Analysis"
        AMP_MODEL["quantizer.amp()"]
        RUN_AMP["Run Sensitivity Analysis"]
        FALLBACK["quantizer.fallback(num)"]
    end
    
    subgraph "4. Optional: QAT Training"
        QAT_MODEL["quantizer.qat()"]
        TRAIN_LOOP["Training Loop with Fake Quantization"]
        UPDATE_PARAMS["Update Model Parameters"]
    end
    
    subgraph "5. Final Quantization"
        QUANT_MODEL["quantizer.quantize()"]
        TORCHSCRIPT["torch.jit.trace()"]
        BLADE_OPT["torch_blade.optimize()"]
    end
    
    ORIGINAL --> MODULE_FILTER
    MODULE_FILTER --> FX_TRACE_STEP
    FX_TRACE_STEP --> CALIB_MODEL
    CALIB_MODEL --> RUN_CALIB
    RUN_CALIB --> COLLECT_STATS
    
    COLLECT_STATS --> AMP_MODEL
    AMP_MODEL --> RUN_AMP
    RUN_AMP --> FALLBACK
    
    COLLECT_STATS --> QAT_MODEL
    QAT_MODEL --> TRAIN_LOOP
    TRAIN_LOOP --> UPDATE_PARAMS
    
    COLLECT_STATS --> QUANT_MODEL
    FALLBACK --> QUANT_MODEL
    UPDATE_PARAMS --> QUANT_MODEL
    QUANT_MODEL --> TORCHSCRIPT
    TORCHSCRIPT --> BLADE_OPT
```

### Configuration Examples

Different backends require specific observer configurations:

| Backend | Activation Observer | Weight Observer | Quantization Scheme |
|---------|-------------------|-----------------|-------------------|
| DISC (x86) | `MinMaxObserver(qint8, symmetric)` | `PerChannelMinMaxObserver(qint8, symmetric)` | INT8 symmetric |
| DISC (AArch64) | `MinMaxObserver(qint8, symmetric)` | `MinMaxObserver(qint8, symmetric)` | INT8 per-tensor |
| FBGEMM | `HistogramObserver(quint8, affine)` | `PerChannelMinMaxObserver(qint8, symmetric)` | Mixed precision |
| MNN | `HistogramObserver(qint8, symmetric)` | `PerChannelMinMaxObserver(qint8, symmetric)` | INT8 symmetric |

Sources: [tools/torch_quant/torch_quant/quantizer.py:64-118](), [tools/torch_quant/tests/test_quantizer.py:48-290](), [tools/torch_quant/README.md:32-61]()

---

# Page: Runtime System

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytorch113_gpu.yml](.github/workflows/pytorch113_gpu.yml)
- [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll)
- [tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_op_schedule.cc](tao_compiler/mlir/disc/transforms/disc_op_schedule.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_placer.cc](tao_compiler/mlir/disc/transforms/mhlo_placer.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/ral/collective.cu.cc](tao_compiler/mlir/ral/collective.cu.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h)
- [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc](tao_compiler/mlir/ral/context/common_context_impl_cuda.cc)
- [third_party/bazel/acl/acl_gemm_hybrid_indirect.patch](third_party/bazel/acl/acl_gemm_hybrid_indirect.patch)

</details>



The Runtime System provides the execution infrastructure for BladeDISC, implementing a hardware-agnostic Runtime Abstraction Layer (RAL) that manages execution contexts, memory allocation, and device-specific operations across CPU, GPU, and specialized accelerators. This system serves as the bridge between compiled code and actual hardware execution.

For information about the compilation pipeline that generates code executed by this runtime, see [Core Compiler (DISC)](#2). For details about optimization strategies applied during compilation, see [Optimization Engine](#4).

## Runtime Abstraction Layer Architecture

The RAL provides a unified interface for executing operations across different hardware backends through a hierarchical context system and driver-based architecture.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Compiled Model Execution"]
    end
    
    subgraph "RAL Core"
        CTX["BaseContext"]
        EXEC["ExecutionContext"]
        DRIVERS["Driver Registry"]
    end
    
    subgraph "Backend Drivers"
        CPU_DRV["cpu::CPUDriver"]
        GPU_DRV["gpu::GPUDriver"]
    end
    
    subgraph "Hardware Contexts"
        CPU_CTX["BaseCpuExecutionContext"]
        CUDA_CTX["BaseCudaExecutionContext"]
    end
    
    subgraph "Device Operations"
        CPU_OPS["CPU Kernels"]
        CUDA_OPS["CUDA Kernels<br/>cuLaunchKernel"]
        MEM_OPS["Memory Operations<br/>cuMemAlloc/cuMemcpy"]
        STREAM_OPS["Stream Operations<br/>cuStreamSynchronize"]
    end
    
    APP --> CTX
    CTX --> EXEC
    EXEC --> DRIVERS
    DRIVERS --> CPU_DRV
    DRIVERS --> GPU_DRV
    
    CPU_DRV --> CPU_CTX
    GPU_DRV --> CUDA_CTX
    
    CPU_CTX --> CPU_OPS
    CUDA_CTX --> CUDA_OPS
    CUDA_CTX --> MEM_OPS
    CUDA_CTX --> STREAM_OPS
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:64-83](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:168-202]()

## Context Hierarchy and Execution Model

The runtime system uses a two-level context hierarchy: `BaseContext` for resource management and `ExecutionContext` for operation execution.

```mermaid
graph TD
    subgraph "Context Lifecycle"
        BC["BaseContext<br/>- Resource Management<br/>- Driver Registry<br/>- Global State"]
        
        subgraph "Execution Contexts"
            EC1["ExecutionContext #1<br/>- Memory Tracking<br/>- Stream Management"]
            EC2["ExecutionContext #2<br/>- Memory Tracking<br/>- Stream Management"]
        end
        
        subgraph "CUDA Implementation"
            BCUDA["BaseCudaExecutionContext<br/>- device_ptr_map<br/>- async_pair_tokens<br/>- getNcclComm()"]
        end
        
        subgraph "Context State"
            STATE["BaseCudaContextState<br/>- GpuStreamHandle stream<br/>- ncclComm_t nccl_comm<br/>- gpu_allocator<br/>- blobs/kernels cache"]
        end
    end
    
    BC --> EC1
    BC --> EC2
    EC1 -.-> BCUDA
    EC2 -.-> BCUDA
    BCUDA --> STATE
    
    subgraph "Resource Management"
        ALLOC["ral_base_cuda_alloc"]
        DEALLOC["ral_base_cuda_dealloc"]
        LAUNCH["ral_base_cuda_launch"]
        SYNC["ral_base_cuda_sync_on_stream"]
    end
    
    STATE --> ALLOC
    STATE --> DEALLOC
    STATE --> LAUNCH
    STATE --> SYNC
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-83](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:117-166]()

## Memory Management System

The runtime implements sophisticated memory management with reference counting, persistent buffers, and cross-device memory transfers.

### Memory Allocation Strategy

| Function | Purpose | Lifetime |
|----------|---------|----------|
| `ral_base_cuda_alloc` | Temporary computation buffers | Single execution |
| `ral_base_cuda_alloc_persistent` | Persistent across executions | Context lifetime |
| `ral_base_cuda_raw_alloc` | Direct allocation | Manual management |

### Memory Transfer Operations

```mermaid
graph LR
    subgraph "Host Memory"
        HOST["Host Buffers"]
    end
    
    subgraph "Device Memory"
        DEVICE["GPU Buffers"]
    end
    
    subgraph "Transfer Operations"
        H2D["ral_base_cuda_h2d<br/>cuMemcpyHtoDAsync"]
        D2H["ral_base_cuda_d2h<br/>cuMemcpyDtoHAsync"]
        D2D["ral_base_cuda_d2d<br/>cuMemcpyAsync"]
    end
    
    HOST -->|"Host-to-Device"| H2D
    H2D --> DEVICE
    DEVICE -->|"Device-to-Host"| D2H
    D2H --> HOST
    DEVICE -->|"Device-to-Device"| D2D
    D2D --> DEVICE
```

The memory management system tracks buffer ownership through reference counting in `device_ptr_map` and manages deleters for output buffers to ensure proper cleanup.

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:258-323](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:626-657]()

## Hardware Backend Implementation

### CUDA Backend Architecture

The CUDA backend provides comprehensive GPU execution capabilities through the `BaseCudaExecutionContext` class:

```mermaid
graph TB
    subgraph "CUDA Context Components"
        CTX["BaseCudaExecutionContext"]
        STATE["BaseCudaContextState"]
        
        subgraph "Stream Management"
            COMPUTE["Compute Stream<br/>state->stream"]
            COMM["Communication Stream<br/>state->comm_stream"]
        end
        
        subgraph "Memory Management"
            ALLOCATOR["gpu_allocator<br/>InternalAllocator"]
            PTR_MAP["device_ptr_map<br/>Reference Counting"]
            PERSISTENT["device_persistent_buffers"]
        end
        
        subgraph "Kernel Management"
            BLOBS["Module Cache<br/>blobs map"]
            KERNELS["Function Cache<br/>kernels map"]
        end
        
        subgraph "Collective Operations"
            NCCL["ncclComm_t nccl_comm"]
            TOKENS["async_pair_tokens<br/>Event Management"]
        end
    end
    
    CTX --> STATE
    STATE --> COMPUTE
    STATE --> COMM
    STATE --> ALLOCATOR
    STATE --> PTR_MAP
    STATE --> PERSISTENT
    STATE --> BLOBS
    STATE --> KERNELS
    STATE --> NCCL
    CTX --> TOKENS
```

### Kernel Launch Mechanism

The `ral_base_cuda_launch` function handles CUDA kernel execution with support for multiple compute capabilities:

1. **Module Loading**: Loads CUDA modules (`cuModuleLoadFatBinary`)
2. **Function Resolution**: Retrieves kernel functions (`cuModuleGetFunction`)
3. **Execution**: Launches kernels with specified grid/block dimensions
4. **Compute Capability Selection**: Chooses optimal binary based on GPU architecture

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:349-444](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-83]()

## Collective Operations Support

The runtime provides distributed computing capabilities through NCCL-based collective operations with both synchronous and asynchronous execution modes.

### Collective Operation Types

```mermaid
graph TD
    subgraph "Collective Operations"
        AR["ral_all_reduce<br/>ncclAllReduce"]
        AG["ral_all_gather<br/>ncclAllGather"]
        RS["ral_reduce_scatter<br/>ncclReduceScatter"]
    end
    
    subgraph "Async Support"
        START["Async Start Operations<br/>- Resource Allocation<br/>- Event Creation"]
        DONE["ral_async_collective_done<br/>- Stream Synchronization<br/>- Resource Cleanup"]
    end
    
    subgraph "Stream Coordination"
        COMPUTE_STREAM["Compute Stream"]
        COMM_STREAM["Communication Stream"]
        EVENTS["CUDA Events<br/>async_pair_tokens"]
    end
    
    AR --> START
    AG --> START
    RS --> START
    START --> DONE
    
    COMPUTE_STREAM --> EVENTS
    EVENTS --> COMM_STREAM
    COMM_STREAM --> DONE
```

### Asynchronous Collective Execution

The runtime supports asynchronous collective operations through a token-based system:

1. **Async Token Generation**: Uses operation pointer as unique identifier
2. **Stream Synchronization**: Coordinates between compute and communication streams
3. **Event Management**: Tracks completion through CUDA events
4. **Resource Cleanup**: Automatic cleanup in `ral_async_collective_done`

**Sources:** [tao_compiler/mlir/ral/collective.cu.cc:60-443](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:78-79]()

## Stream and Synchronization Management

The runtime manages execution through multiple CUDA streams and provides synchronization primitives for coordinating operations across different execution contexts.

```mermaid
graph LR
    subgraph "Stream Types"
        MAIN["Main Compute Stream<br/>state->stream"]
        COMM["Communication Stream<br/>state->comm_stream"]
    end
    
    subgraph "Synchronization Primitives"
        SYNC["ral_base_cuda_sync_on_stream<br/>cuStreamSynchronize"]
        EVENTS["CUDA Events<br/>cudaEventRecord/Wait"]
    end
    
    subgraph "Operations"
        COMPUTE["Compute Kernels"]
        COLLECTIVE["Collective Ops"]
        MEMCPY["Memory Transfers"]
    end
    
    MAIN --> COMPUTE
    MAIN --> MEMCPY
    COMM --> COLLECTIVE
    
    COMPUTE --> SYNC
    COLLECTIVE --> EVENTS
    EVENTS --> SYNC
```

The synchronization system ensures proper ordering of operations while maximizing parallelism through overlapped execution of computation and communication.

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:496-510](), [tao_compiler/mlir/ral/collective.cu.cc:92-137]()

---

# Page: Runtime Abstraction Layer (RAL)

# Runtime Abstraction Layer (RAL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytorch113_gpu.yml](.github/workflows/pytorch113_gpu.yml)
- [tao/third_party/mkldnn/BUILD](tao/third_party/mkldnn/BUILD)
- [tao_compiler/mlir/disc/disc_compiler.h](tao_compiler/mlir/disc/disc_compiler.h)
- [tao_compiler/mlir/disc/disc_compiler_main.cc](tao_compiler/mlir/disc/disc_compiler_main.cc)
- [tao_compiler/mlir/disc/tests/mlir_test.cc](tao_compiler/mlir/disc/tests/mlir_test.cc)
- [tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_convert_const_to_ral.cc](tao_compiler/mlir/disc/transforms/disc_convert_const_to_ral.cc)
- [tao_compiler/mlir/disc/transforms/disc_op_schedule.cc](tao_compiler/mlir/disc/transforms/disc_op_schedule.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_placer.cc](tao_compiler/mlir/disc/transforms/mhlo_placer.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-const-to-ral.mlir](tao_compiler/mlir/disc/transforms/tests/disc-const-to-ral.mlir)
- [tao_compiler/mlir/ral/collective.cu.cc](tao_compiler/mlir/ral/collective.cu.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h)
- [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc](tao_compiler/mlir/ral/context/common_context_impl_cuda.cc)
- [third_party/bazel/acl/acl_makefile.patch](third_party/bazel/acl/acl_makefile.patch)

</details>



The Runtime Abstraction Layer (RAL) provides a unified runtime interface for executing compiled deep learning models across different hardware backends including CPU, GPU, and specialized accelerators. RAL abstracts hardware-specific operations such as memory management, kernel execution, and data transfers, enabling the same compiled code to run efficiently on multiple target devices.

For information about the compilation pipeline that generates code targeting RAL, see [Core Compiler](#2). For details about specific backend implementations and hardware support, see [Backend Contexts and Hardware Support](#5.2).

## Architecture Overview

The RAL system is organized around several key abstractions that provide hardware-independent interfaces while allowing for hardware-specific optimizations.

### Core RAL Architecture

```mermaid
graph TB
    subgraph "Compiled Code"
        CC["Compiled MLIR/LLVM"]
    end
    
    subgraph "RAL Interface Layer"
        DC["DispatchOp Calls"]
        API["RAL API Functions"]
    end
    
    subgraph "Context Management"
        BC["BaseContext"]
        EC["ExecutionContext"]
        CC_CPU["BaseCpuExecutionContext"]
        CC_GPU["BaseCudaExecutionContext"]
    end
    
    subgraph "Driver Layer"
        CD["CPUDriver"]
        GD["GPUDriver"]
        CUSTOM["Custom Drivers"]
    end
    
    subgraph "Hardware Backends"
        CPU_HW["CPU (x86/ARM)"]
        GPU_HW["NVIDIA GPU/AMD GPU"]
        DCU_HW["Hygon DCU"]
        CUSTOM_HW["Custom Accelerators"]
    end
    
    CC --> DC
    DC --> API
    API --> BC
    BC --> EC
    EC --> CC_CPU
    EC --> CC_GPU
    CC_CPU --> CD
    CC_GPU --> GD
    CD --> CPU_HW
    GD --> GPU_HW
    GD --> DCU_HW
    CUSTOM --> CUSTOM_HW
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:64-83](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:168-202]()

### Context Management System

```mermaid
graph TB
    subgraph "Context Hierarchy"
        CTX["BaseContext"]
        EXEC["ExecutionContext"]
        CPU_EXEC["BaseCpuExecutionContext"]
        CUDA_EXEC["BaseCudaExecutionContext"]
    end
    
    subgraph "Context State"
        STATE["BaseCudaContextState"]
        RES["Resource Management"]
        ALLOC["gpu_allocator"]
        STREAMS["stream/comm_stream"]
        KERNELS["kernels map"]
        BLOBS["blobs map"]
    end
    
    subgraph "Resource Lifecycle"
        CREATE["Context Creation"]
        EXEC_START["Execution Start"]
        EXEC_FINISH["onExecutionFinish()"]
        CTX_FINISH["onContextFinish()"]
    end
    
    CTX --> EXEC
    EXEC --> CPU_EXEC
    EXEC --> CUDA_EXEC
    CUDA_EXEC --> STATE
    STATE --> RES
    STATE --> ALLOC
    STATE --> STREAMS
    STATE --> KERNELS
    STATE --> BLOBS
    
    CREATE --> EXEC_START
    EXEC_START --> EXEC_FINISH
    EXEC_FINISH --> CTX_FINISH
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:117-166](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-83]()

## Memory Management

RAL provides a comprehensive memory management system that handles allocation, deallocation, and data transfers across different memory spaces.

### Memory Operations

| Operation | Function | Purpose |
|-----------|----------|---------|
| Device Allocation | `ral_base_cuda_alloc` | Allocate GPU memory with reference counting |
| Persistent Allocation | `ral_base_cuda_alloc_persistent` | Allocate memory that persists across executions |
| Deallocation | `ral_base_cuda_dealloc` | Free memory with reference counting |
| Host to Device | `ral_base_cuda_h2d` | Copy data from host to device memory |
| Device to Host | `ral_base_cuda_d2h` | Copy data from device to host memory |
| Device to Device | `ral_base_cuda_d2d` | Copy data between device memories |

### Memory Lifecycle Management

The RAL system implements sophisticated memory lifecycle management with reference counting and automatic cleanup:

```mermaid
graph LR
    subgraph "Allocation Phase"
        ALLOC["ral_base_cuda_alloc()"]
        REF_COUNT["device_ptr_map[ptr] = 1"]
    end
    
    subgraph "Usage Phase"
        BITCAST["ral_base_cuda_bitcast()"]
        REF_INC["++ref_count"]
    end
    
    subgraph "Cleanup Phase"
        DEALLOC["ral_base_cuda_dealloc()"]
        REF_DEC["--ref_count"]
        FREE["actual deallocation"]
    end
    
    ALLOC --> REF_COUNT
    REF_COUNT --> BITCAST
    BITCAST --> REF_INC
    REF_INC --> DEALLOC
    DEALLOC --> REF_DEC
    REF_DEC --> FREE
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:258-323](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:517-542]()

## Kernel Execution

RAL manages kernel execution through a sophisticated system that handles kernel loading, compilation, and launching.

### Kernel Management Pipeline

```mermaid
graph TB
    subgraph "Kernel Loading"
        BLOB["GPU Binary Blob"]
        MODULE["cuModuleLoadFatBinary()"]
        FUNC["cuModuleGetFunction()"]
    end
    
    subgraph "Kernel Cache"
        BLOB_MAP["blobs map<void*, GpuModuleHandle>"]
        KERNEL_MAP["kernels map<pair<void*, string>, GpuFunctionHandle>"]
    end
    
    subgraph "Execution"
        LAUNCH["ral_base_cuda_launch()"]
        GRID["Grid/Block Configuration"]
        PARAMS["Kernel Parameters"]
        STREAM["Stream Execution"]
    end
    
    BLOB --> MODULE
    MODULE --> FUNC
    MODULE --> BLOB_MAP
    FUNC --> KERNEL_MAP
    KERNEL_MAP --> LAUNCH
    LAUNCH --> GRID
    LAUNCH --> PARAMS
    LAUNCH --> STREAM
```

The `ral_base_cuda_launch` function handles multi-architecture support by selecting the appropriate kernel binary based on compute capability:

```mermaid
graph LR
    subgraph "Multi-CC Support"
        CC_DETECT["Detect Compute Capability"]
        BLOB_SELECT["Select Appropriate Blob"]
        PTX_FALLBACK["PTX Fallback"]
    end
    
    CC_DETECT --> BLOB_SELECT
    BLOB_SELECT --> PTX_FALLBACK
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:349-444](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:375-395]()

## Stream and Synchronization Management

RAL provides stream management for asynchronous execution and proper synchronization across operations.

### Stream Operations

| Function | Purpose |
|----------|---------|
| `ral_base_cuda_get_stream` | Get stream handle by ID |
| `ral_base_cuda_as_cu_stream` | Convert to CUDA stream |
| `ral_base_cuda_as_se_stream` | Convert to StreamExecutor stream |
| `ral_base_cuda_sync_on_stream` | Synchronize on stream |

### Asynchronous Execution Support

The RAL system supports asynchronous operations with proper synchronization:

```mermaid
graph TB
    subgraph "Async Operations"
        COMPUTE["Compute Stream"]
        COMM["Communication Stream"]
        SYNC["Stream Synchronization"]
    end
    
    subgraph "Event Management"
        CREATE_EVENT["cudaEventCreate()"]
        RECORD_EVENT["cudaEventRecord()"]
        WAIT_EVENT["cudaStreamWaitEvent()"]
    end
    
    COMPUTE --> CREATE_EVENT
    COMM --> CREATE_EVENT
    CREATE_EVENT --> RECORD_EVENT
    RECORD_EVENT --> WAIT_EVENT
    WAIT_EVENT --> SYNC
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:446-474](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:496-510]()

## Collective Operations Support

RAL provides comprehensive support for distributed computing through collective operations with both synchronous and asynchronous variants.

### Collective Operation Types

```mermaid
graph TB
    subgraph "Collective Operations"
        ALL_REDUCE["ral_all_reduce"]
        ALL_GATHER["ral_all_gather"]
        REDUCE_SCATTER["ral_reduce_scatter"]
        ASYNC_DONE["ral_async_collective_done"]
    end
    
    subgraph "NCCL Integration"
        NCCL_COMM["ncclComm_t"]
        NCCL_STREAM["Communication Stream"]
        NCCL_CALLS["NCCL Library Calls"]
    end
    
    subgraph "Async Management"
        TOKEN_KEY["async_token_key"]
        EVENT_MAP["async_pair_tokens"]
        SYNC_EVENTS["CUDA Events"]
    end
    
    ALL_REDUCE --> NCCL_COMM
    ALL_GATHER --> NCCL_COMM
    REDUCE_SCATTER --> NCCL_COMM
    NCCL_COMM --> NCCL_STREAM
    NCCL_STREAM --> NCCL_CALLS
    
    ALL_REDUCE --> TOKEN_KEY
    TOKEN_KEY --> EVENT_MAP
    EVENT_MAP --> SYNC_EVENTS
    ASYNC_DONE --> SYNC_EVENTS
```

### Asynchronous Collective Flow

The RAL system supports asynchronous collective operations with proper stream synchronization:

1. **Start Phase**: Collective operation starts on communication stream
2. **Overlap Phase**: Computation continues on compute stream while collective executes
3. **Completion Phase**: `ral_async_collective_done` synchronizes streams

**Sources:** [tao_compiler/mlir/ral/collective.cu.cc:60-139](), [tao_compiler/mlir/ral/collective.cu.cc:398-443](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:78-79]()

## Constant Management

RAL implements an efficient constant management system that handles both host and device constants with caching and persistence.

### Constant Storage Architecture

```mermaid
graph TB
    subgraph "Constant Storage"
        HOST_CONST["Host Constants"]
        DEVICE_CONST["Device Constants"]
        METADATA["Metadata File"]
    end
    
    subgraph "Lookup System"
        NAME_LOOKUP["Unique Name Lookup"]
        INDEX_LOOKUP["Index-based Lookup"]
        CACHE["Constant Cache"]
    end
    
    subgraph "Memory Management"
        PERSISTENT["Persistent Allocation"]
        PROCESS_LEVEL["Process-level Store"]
        REF_COUNT["Reference Counting"]
    end
    
    METADATA --> NAME_LOOKUP
    NAME_LOOKUP --> INDEX_LOOKUP
    INDEX_LOOKUP --> CACHE
    CACHE --> PERSISTENT
    CACHE --> PROCESS_LEVEL
    CACHE --> REF_COUNT
```

The constant system supports both runtime lookup by unique name and compile-time index-based lookup for performance optimization.

**Sources:** [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc:61-132](), [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc:134-163]()

## Hardware Backend Integration

RAL integrates with multiple hardware backends through a driver-based architecture that provides hardware-specific optimizations while maintaining a common interface.

### Backend Driver System

```mermaid
graph TB
    subgraph "Driver Interface"
        BASE_DRIVER["Driver Base Class"]
        CPU_DRIVER["CPUDriver"]
        GPU_DRIVER["GPUDriver"]
    end
    
    subgraph "Hardware Specific"
        CUDA_IMPL["CUDA Implementation"]
        ROCM_IMPL["ROCm Implementation"]
        CPU_IMPL["CPU Implementation"]
    end
    
    subgraph "Compilation Conditional"
        TENSORFLOW_USE_ROCM["#if TENSORFLOW_USE_ROCM"]
        GOOGLE_CUDA["#if GOOGLE_CUDA"]
    end
    
    BASE_DRIVER --> CPU_DRIVER
    BASE_DRIVER --> GPU_DRIVER
    GPU_DRIVER --> CUDA_IMPL
    GPU_DRIVER --> ROCM_IMPL
    CPU_DRIVER --> CPU_IMPL
    
    TENSORFLOW_USE_ROCM --> ROCM_IMPL
    GOOGLE_CUDA --> CUDA_IMPL
```

### Multi-Platform Support

The RAL system provides conditional compilation support for different GPU vendors:

| Platform | Preprocessor Guard | Stream Type | Memory API |
|----------|-------------------|-------------|------------|
| NVIDIA CUDA | `GOOGLE_CUDA` | `CUstream` | `cuMemAlloc/cuMemFree` |
| AMD ROCm | `TENSORFLOW_USE_ROCM` | `hipStream_t` | `hipMalloc/hipFree` |
| CPU | Always available | N/A | Standard allocation |

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:40-55](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:42-48]()

## Integration with Compiler Pipeline

RAL integrates seamlessly with the BladeDISC compilation pipeline through the `disc_ral.dispatch` operation, which serves as the interface between compiled code and runtime operations.

### Dispatch Operation Flow

```mermaid
graph LR
    subgraph "Compilation"
        HLO["HLO Operations"]
        LHLO["LHLO Operations"]
        DISPATCH["disc_ral.dispatch"]
    end
    
    subgraph "Runtime"
        RAL_API["RAL API Functions"]
        CONTEXT["Execution Context"]
        HARDWARE["Hardware Backend"]
    end
    
    HLO --> LHLO
    LHLO --> DISPATCH
    DISPATCH --> RAL_API
    RAL_API --> CONTEXT
    CONTEXT --> HARDWARE
```

The compilation process transforms high-level operations into RAL dispatch calls with appropriate target strings (e.g., "ral_const", "ral_all_reduce") that map to specific RAL API functions at runtime.

**Sources:** [tao_compiler/mlir/disc/transforms/disc_convert_const_to_ral.cc:213-217](), [tao_compiler/mlir/disc/transforms/tests/disc-const-to-ral.mlir:12-14]()

---

# Page: Backend Contexts and Hardware Support

# Backend Contexts and Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytorch113_gpu.yml](.github/workflows/pytorch113_gpu.yml)
- [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll)
- [tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_op_schedule.cc](tao_compiler/mlir/disc/transforms/disc_op_schedule.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_placer.cc](tao_compiler/mlir/disc/transforms/mhlo_placer.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/ral/collective.cu.cc](tao_compiler/mlir/ral/collective.cu.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h)
- [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc](tao_compiler/mlir/ral/context/common_context_impl_cuda.cc)
- [third_party/bazel/acl/acl_gemm_hybrid_indirect.patch](third_party/bazel/acl/acl_gemm_hybrid_indirect.patch)

</details>



This document covers BladeDISC's Runtime Abstraction Layer (RAL) backend contexts and hardware support infrastructure. The RAL provides a unified interface for executing operations across different hardware backends including CUDA GPUs, CPU, and specialized accelerators. For information about the overall RAL architecture and execution contexts, see [5.1](#5.1). For memory management details across devices, see [5.3](#5.3).

## Context Architecture Overview

The backend context system in BladeDISC follows a hierarchical design where specialized hardware contexts extend a base CPU context, providing hardware-specific execution capabilities while maintaining a common interface.

```mermaid
graph TB
    BaseContext["BaseContext"] --> BaseCpuContext["BaseCpuExecutionContext"]
    BaseCpuContext --> BaseCudaContext["BaseCudaExecutionContext"]
    
    BaseContext --> CPUDriver["cpu::CPUDriver"]
    BaseContext --> GPUDriver["gpu::GPUDriver"]
    
    BaseCudaContext --> CudaState["BaseCudaContextState"]
    CudaState --> GPUAlloc["gpu_allocator"]
    CudaState --> NCCLComm["nccl_comm"]
    CudaState --> StreamMgmt["stream/comm_stream"]
    CudaState --> KernelCache["blobs/kernels"]
    
    GPUDriver --> CudaOps["ral_base_cuda_*"]
    CPUDriver --> CpuOps["ral_base_cpu_*"]
    
    CudaOps --> LaunchKernel["ral_base_cuda_launch"]
    CudaOps --> MemoryOps["ral_base_cuda_alloc/dealloc"]
    CudaOps --> CopyOps["ral_base_cuda_h2d/d2h/d2d"]
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:64-84](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:117-166]()

## Hardware Backend Implementation

The system implements hardware-specific backends through driver interfaces and context states that manage device resources and provide hardware-optimized operations.

```mermaid
graph TB
    subgraph "Driver Layer"
        GPUDriverClass["gpu::GPUDriver"]
        CPUDriverClass["cpu::CPUDriver"]
    end
    
    subgraph "Context State Management"
        BaseCudaContextState["BaseCudaContextState"]
        BaseCpuContextState["BaseCpuContextState"]
    end
    
    subgraph "Hardware Operations"
        CudaFunctions["CUDA Functions"]
        CPUFunctions["CPU Functions"]
    end
    
    subgraph "CUDA Implementation"
        CudaAlloc["ral_base_cuda_alloc"]
        CudaLaunch["ral_base_cuda_launch"]
        CudaMemcpy["ral_base_cuda_h2d/d2h"]
        CudaSync["ral_base_cuda_sync_on_stream"]
    end
    
    subgraph "Device Support"
        CUDABackend["CUDA/ROCm"]
        CPUBackend["x86/ARM CPU"]
        StreamExecutor["StreamExecutor"]
    end
    
    GPUDriverClass --> BaseCudaContextState
    BaseCudaContextState --> CudaFunctions
    CudaFunctions --> CudaAlloc
    CudaFunctions --> CudaLaunch
    CudaFunctions --> CudaMemcpy
    CudaFunctions --> CudaSync
    
    CudaAlloc --> CUDABackend
    CudaLaunch --> CUDABackend
    BaseCudaContextState --> StreamExecutor
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:258-323](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:349-444]()

## CUDA Backend Implementation

The CUDA backend is implemented through `BaseCudaExecutionContext` which extends the CPU execution context and provides GPU-specific functionality including memory management, kernel execution, and collective operations.

### Core CUDA Context Components

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `BaseCudaContextState` | Manages GPU resources and state | Stream management, kernel caching, memory allocation |
| `BaseCudaExecutionContext` | Execution context for CUDA operations | Memory lifecycle, output management |
| `gpu::GPUDriver` | Hardware abstraction layer | Device operations, memory operations |

The `BaseCudaContextState` maintains critical GPU resources:
- **Stream Management**: Primary compute stream and communication stream for NCCL operations
- **Kernel Cache**: Maps between loaded GPU modules (`GpuModuleHandle`) and callable functions (`GpuFunctionHandle`)
- **Memory Management**: GPU allocator and persistent buffer tracking
- **NCCL Support**: Communication streams and collective operation coordination

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-84](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:117-166]()

### CUDA Memory Operations

The CUDA backend provides comprehensive memory management through specialized allocation and copy functions:

```mermaid
graph LR
    subgraph "Memory Types"
        Regular["ral_base_cuda_alloc"]
        Persistent["ral_base_cuda_alloc_persistent"]
        Raw["ral_base_cuda_raw_alloc"]
    end
    
    subgraph "Memory Operations"
        H2D["ral_base_cuda_h2d"]
        D2H["ral_base_cuda_d2h"]
        D2D["ral_base_cuda_d2d"]
        Memset["ral_base_cuda_memset"]
    end
    
    subgraph "Stream Operations"
        GetStream["ral_base_cuda_get_stream"]
        CUStream["ral_base_cuda_as_cu_stream"]
        SEStream["ral_base_cuda_as_se_stream"]
        SyncStream["ral_base_cuda_sync_on_stream"]
    end
    
    Regular --> GPUAllocator["gpu_allocator"]
    Persistent --> GPUAllocator
    Raw --> GPUAllocator
    
    H2D --> CUDARuntime["CUDA Runtime"]
    D2H --> CUDARuntime
    D2D --> CUDARuntime
```

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:258-323](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:446-510]()

## Device Placement and Cross-Device Operations

BladeDISC implements intelligent device placement through the `OpsPlacer` system that determines whether operations should execute on CPU or GPU based on operation characteristics and data types.

### Placement Strategy

The placement system follows these rules:
- **Shape Operations**: Always placed on CPU for efficiency
- **Integer32 Operations**: Generally placed on CPU except for specific GPU-optimized cases
- **Integer64 Scalar Outputs**: Placed on CPU when specified in output placements
- **Default Placement**: Determined by the `on_gpu_` configuration flag

### Cross-Device Memory Copy Insertion

When operations require data movement between devices, the system automatically inserts memory copy operations:

```mermaid
graph TB
    OpPlacement["Operation Placement Analysis"]
    OpPlacement --> CPUOp["CPU Operation"]
    OpPlacement --> GPUOp["GPU Operation"]
    
    CPUOp --> H2DCheck{"GPU Input Required?"}
    GPUOp --> D2HCheck{"CPU Input Required?"}
    
    H2DCheck -->|Yes| H2DOp["Insert H2D Op"]
    D2HCheck -->|Yes| D2HOp["Insert D2H Op"]
    
    H2DOp --> mhlo_disc_H2DOp["mhlo_disc::H2DOp"]
    D2HOp --> mhlo_disc_D2HOp["mhlo_disc::D2HOp"]
    
    GPUOp --> OutputCheck{"CPU Output Required?"}
    OutputCheck -->|Yes| D2HOutput["Insert D2H for Output"]
```

**Sources:** [tao_compiler/mlir/disc/transforms/mhlo_placer.cc:315-390](), [tao_compiler/mlir/disc/transforms/mhlo_placer.cc:651-665]()

## Collective Operations Support

The CUDA backend provides comprehensive support for collective operations through NCCL integration, enabling efficient multi-GPU communication patterns.

### NCCL Integration

The system supports both synchronous and asynchronous collective operations:

| Operation | Function | NCCL Type | Async Support |
|-----------|----------|-----------|---------------|
| All-Reduce | `ral_all_reduce` | `ncclAllReduce` | Yes |
| All-Gather | `ral_all_gather` | `ncclAllGather` | Yes |
| Reduce-Scatter | `ral_reduce_scatter` | `ncclReduceScatter` | Yes |

### Asynchronous Collective Operations

For asynchronous operations, the system uses a token-based approach to coordinate between compute and communication streams:

```mermaid
graph TB
    CollectiveStart["Collective Operation Start"]
    CollectiveStart --> TokenGen["Generate async_token_key"]
    TokenGen --> ComputeStream["Compute Stream"]
    TokenGen --> CommStream["Communication Stream"]
    
    ComputeStream --> EventRecord["cudaEventRecord"]
    EventRecord --> StreamWait["cudaStreamWaitEvent"]
    StreamWait --> CommStream
    
    CommStream --> NCCLOp["NCCL Operation"]
    NCCLOp --> CommEventRecord["cudaEventRecord on comm_stream"]
    CommEventRecord --> AsyncTokenStore["Store in async_pair_tokens"]
    
    AsyncTokenStore --> CollectiveDone["ral_async_collective_done"]
    CollectiveDone --> ComputeWait["cudaStreamWaitEvent on compute"]
    ComputeWait --> CleanupToken["Cleanup async token"]
```

**Sources:** [tao_compiler/mlir/ral/collective.cu.cc:60-139](), [tao_compiler/mlir/ral/collective.cu.cc:398-443]()

## Hardware-Specific Optimizations

### Multi-Architecture Support

The CUDA backend supports multiple hardware architectures through conditional compilation and runtime detection:

- **CUDA Support**: NVIDIA GPUs with compute capability detection
- **ROCm Support**: AMD GPUs through HIP runtime abstraction
- **Compute Capability Selection**: Automatic selection of optimized kernels based on GPU architecture

### Kernel Management and Caching

The system maintains an efficient kernel cache that maps GPU modules to callable functions:

```cpp
// From cuda_context_impl.cc
std::map<void*, GpuModuleHandle> blobs;
std::map<std::pair<void*, std::string>, GpuFunctionHandle> kernels;
```

This caching mechanism ensures that:
- GPU modules are loaded once and reused
- Kernel lookups are fast through blob pointer and name mapping
- Multiple compute capabilities are supported through fat binary selection

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:123-127](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:375-395]()

### Stream Executor Integration

When `TAO_RAL_USE_STREAM_EXECUTOR` is enabled, the system integrates with TensorFlow's StreamExecutor for enhanced GPU management:

```cpp
#ifdef TAO_RAL_USE_STREAM_EXECUTOR
if (gpu_opt.use_stream_executor) {
  state->se_stream = GetOrCreateDefaultCudaStreamExecutorStream(
      gpu_opt.device_ordinal, gpu_opt.stream);
}
#endif
```

This integration provides:
- Better resource management through StreamExecutor
- Compatibility with TensorFlow GPU memory management
- Enhanced debugging and profiling capabilities

**Sources:** [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:189-197]()

---

# Page: Memory Management and Synchronization

# Memory Management and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytorch113_gpu.yml](.github/workflows/pytorch113_gpu.yml)
- [pytorch_blade/tests/tensorrt/__init__.py](pytorch_blade/tests/tensorrt/__init__.py)
- [pytorch_blade/tests/tensorrt/test_trt_extension.py](pytorch_blade/tests/tensorrt/test_trt_extension.py)
- [pytorch_blade/tests/test_config.py](pytorch_blade/tests/test_config.py)
- [pytorch_blade/torch_blade/algorithm/union_set.py](pytorch_blade/torch_blade/algorithm/union_set.py)
- [pytorch_blade/torch_blade/clustering/support_fusion_algorithm.py](pytorch_blade/torch_blade/clustering/support_fusion_algorithm.py)
- [pytorch_blade/torch_blade/clustering/support_fusion_group.py](pytorch_blade/torch_blade/clustering/support_fusion_group.py)
- [pytorch_blade/torch_blade/clustering/support_group_conversion.py](pytorch_blade/torch_blade/clustering/support_group_conversion.py)
- [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py](pytorch_blade/torch_blade/mlir/disc_engine_conversion.py)
- [pytorch_blade/torch_blade/onnx_backends/backend_conversion.py](pytorch_blade/torch_blade/onnx_backends/backend_conversion.py)
- [pytorch_blade/torch_blade/onnx_backends/backend_testbed.py](pytorch_blade/torch_blade/onnx_backends/backend_testbed.py)
- [pytorch_blade/torch_blade/tensorrt/dynamic_shapes.py](pytorch_blade/torch_blade/tensorrt/dynamic_shapes.py)
- [pytorch_blade/torch_blade/tensorrt/tensorrt_optimization.py](pytorch_blade/torch_blade/tensorrt/tensorrt_optimization.py)
- [tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc](tao_compiler/mlir/disc/transforms/disc_collective_ops_rewriter.cc)
- [tao_compiler/mlir/disc/transforms/disc_op_schedule.cc](tao_compiler/mlir/disc/transforms/disc_op_schedule.cc)
- [tao_compiler/mlir/disc/transforms/mhlo_placer.cc](tao_compiler/mlir/disc/transforms/mhlo_placer.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-async-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir](tao_compiler/mlir/disc/transforms/tests/disc-collective-ops-rewriter.mlir)
- [tao_compiler/mlir/ral/collective.cu.cc](tao_compiler/mlir/ral/collective.cu.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc)
- [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h](tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h)
- [tao_compiler/mlir/ral/context/common_context_impl_cuda.cc](tao_compiler/mlir/ral/context/common_context_impl_cuda.cc)

</details>



This document covers BladeDISC's memory management and synchronization mechanisms across CPU and GPU devices. It details the Runtime Abstraction Layer (RAL) memory allocation strategies, cross-device synchronization primitives, and the coordination between compute and communication streams for efficient multi-device execution.

For information about the overall runtime system architecture, see [Runtime Abstraction Layer (RAL)](#5.1). For details about specific hardware backend implementations, see [Backend Contexts and Hardware Support](#5.2).

## Memory Allocation Architecture

BladeDISC implements a hierarchical memory management system through the RAL that provides unified interfaces for different hardware backends while maintaining hardware-specific optimizations.

### GPU Memory Management

The core GPU memory management is implemented in `BaseCudaContextState` which maintains allocators, persistent buffers, and reference counting mechanisms.

```mermaid
graph TD
    EC["BaseCudaExecutionContext"] --> GPU_ALLOC["ral_base_cuda_alloc"]
    EC --> GPU_DEALLOC["ral_base_cuda_dealloc"]
    EC --> PERSISTENT["ral_base_cuda_alloc_persistent"]
    
    GPU_ALLOC --> ALLOCATOR["gpu_allocator"]
    GPU_DEALLOC --> REF_COUNT["device_ptr_map<br/>Reference Counting"]
    PERSISTENT --> PERSISTENT_SET["device_persistent_buffers"]
    
    ALLOCATOR --> INTERNAL["InternalAllocator"]
    ALLOCATOR --> CUSTOM["Custom Allocator"]
    
    INTERNAL --> CUALLOC["cuMemAlloc/hipMalloc"]
    REF_COUNT --> CLEANUP["Memory Cleanup<br/>on Zero References"]
    PERSISTENT_SET --> CONTEXT_CLEANUP["Cleanup on<br/>Context Finish"]
```

**Memory Allocation Functions**

- `ral_base_cuda_alloc`: Standard GPU allocation with reference counting
- `ral_base_cuda_alloc_persistent`: Persistent allocation that survives execution cycles  
- `ral_base_cuda_raw_alloc`: Direct allocation bypassing execution context tracking
- `ral_base_cuda_dealloc`: Managed deallocation with reference counting

Sources: [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:258-347](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:50-84]()

### Reference Counting System

BladeDISC implements a sophisticated reference counting system to manage shared buffers and prevent memory leaks across different execution contexts.

```mermaid
graph LR
    ALLOC["ral_base_cuda_alloc"] --> PTR_MAP["device_ptr_map[buffer] = 1"]
    BITCAST["ral_base_cuda_bitcast"] --> INCREMENT["++device_ptr_map[buffer]"]
    DEALLOC["ral_base_cuda_dealloc"] --> DECREMENT["--device_ptr_map[buffer]"]
    
    DECREMENT --> CHECK{"ref_count == 0?"}
    CHECK -->|Yes| FREE["gpu_allocator->dealloc(buffer)"]
    CHECK -->|No| KEEP["Keep Buffer Alive"]
    
    INPUT_SET["input_ptr_set"] --> REF_TWO["device_ptr_map[buffer] = 2<br/>(Borrowed Buffer)"]
    PERSISTENT["device_persistent_buffers"] --> REF_TWO
```

The system handles three types of buffer ownership:
- **Owned buffers**: Allocated by the current context, reference count starts at 1
- **Borrowed buffers**: From inputs or persistent storage, reference count set to 2+ to prevent deallocation
- **Persistent buffers**: Survive across execution cycles, cleaned up only on context destruction

Sources: [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:517-542](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:296-323]()

### Memory Transfer Operations

Cross-device memory transfers are handled through dedicated operations that integrate with the stream execution model.

| Operation | Function | Description |
|-----------|----------|-------------|
| Host to Device | `ral_base_cuda_h2d` | Asynchronous H2D transfer |
| Device to Host | `ral_base_cuda_d2h` | Asynchronous D2H transfer |
| Device to Device | `ral_base_cuda_d2d` | Direct GPU memory copy |
| Memset | `ral_base_cuda_memset` | GPU memory initialization |

Sources: [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:627-657](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:476-494]()

## Stream-Based Synchronization

BladeDISC uses CUDA streams and events to coordinate execution between compute and communication operations, enabling overlap and improved performance.

### Stream Architecture

```mermaid
graph TD
    CTX["BaseCudaExecutionContext"] --> COMPUTE["Compute Stream<br/>state->stream"]
    CTX --> COMM["Communication Stream<br/>state->comm_stream"]
    CTX --> NCCL["NCCL Communicator<br/>state->nccl_comm"]
    
    COMPUTE --> KERNEL_LAUNCH["Kernel Execution"]
    COMPUTE --> MEMORY_OPS["Memory Transfers"]
    
    COMM --> COLLECTIVE["Collective Operations<br/>(AllReduce, AllGather)"]
    
    SYNC["Synchronization"] --> EVENTS["CUDA Events"]
    SYNC --> STREAM_SYNC["Stream Synchronization"]
    
    EVENTS --> ASYNC_TOKENS["async_pair_tokens<br/>Map<token_key, event>"]
```

The dual-stream architecture separates:
- **Compute Stream**: Regular kernel execution and memory operations
- **Communication Stream**: NCCL collective operations
- **Event-based Coordination**: Cross-stream synchronization using CUDA events

Sources: [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.h:69-79](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:209-217]()

### Asynchronous Collective Operations

Collective operations support asynchronous execution with event-based synchronization to enable computation-communication overlap.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Compute as "Compute Stream"
    participant Comm as "Comm Stream"
    participant NCCL as "NCCL"
    
    App->>Compute: Execute Kernel
    Compute->>Compute: Record Event
    Compute->>Comm: Wait on Event
    Comm->>NCCL: Start Collective (AllReduce)
    Comm->>Comm: Record Completion Event
    Note over Compute,Comm: Overlap Opportunity
    App->>Compute: Continue Execution
    Compute->>Comm: Wait for Collective Completion
    Comm->>App: Return Result
```

The async collective pattern:
1. **Stream Dependency**: Communication stream waits for compute stream via events
2. **Collective Execution**: NCCL operations run on dedicated communication stream
3. **Completion Notification**: Events signal collective operation completion
4. **Result Synchronization**: Compute stream waits for collective before using results

Sources: [tao_compiler/mlir/ral/collective.cu.cc:92-136](), [tao_compiler/mlir/ral/collective.cu.cc:176-220]()

## Device Placement and Memory Coordination

The placement system automatically determines optimal device placement for operations and inserts necessary memory transfers.

### Placement Decision Engine

```mermaid
graph TD
    OP["Operation"] --> ANALYSIS["Placement Analysis"]
    
    ANALYSIS --> RULES["Placement Rules"]
    ANALYSIS --> TYPE_CHECK["Data Type Analysis"]
    ANALYSIS --> DEVICE_ATTR["Device Attributes"]
    
    RULES --> I64_SCALAR["i64 Scalars → CPU"]
    RULES --> I32_CALC["i32 Operations → CPU"]
    RULES --> SHAPE_OPS["Shape Operations → CPU"]
    RULES --> DEFAULT["Default → GPU (if available)"]
    
    TYPE_CHECK --> TENSOR_TYPE["Tensor Operations"]
    TYPE_CHECK --> SCALAR_TYPE["Scalar Operations"]
    
    DEVICE_ATTR --> CPU_PLACEMENT["kCpu"]
    DEVICE_ATTR --> GPU_PLACEMENT["kGpu"]
    
    CPU_PLACEMENT --> H2D_INSERT["Insert H2D Ops"]
    GPU_PLACEMENT --> D2H_INSERT["Insert D2H Ops"]
```

**Placement Rules**:
- Integer-64 scalar outputs → CPU placement
- Integer-32 calculations → CPU placement  
- Shape computation operations → CPU placement
- Tensor operations → GPU placement (default)
- Custom operations → Explicit device specification

Sources: [tao_compiler/mlir/disc/transforms/mhlo_placer.cc:224-240](), [tao_compiler/mlir/disc/transforms/mhlo_placer.cc:410-512]()

### Cross-Device Memory Copy Insertion

When operations on different devices need to communicate, the placement system automatically inserts memory copy operations.

```mermaid
graph LR
    GPU_OP["GPU Operation<br/>Result"] --> PLACEMENT_CHECK{"Consumer on<br/>Different Device?"}
    
    PLACEMENT_CHECK -->|CPU Consumer| D2H["Insert D2H Op<br/>mhlo_disc::D2HOp"]
    PLACEMENT_CHECK -->|GPU Consumer| NO_COPY["Direct Connection"]
    
    CPU_OP["CPU Operation<br/>Result"] --> PLACEMENT_CHECK2{"Consumer on<br/>Different Device?"}
    
    PLACEMENT_CHECK2 -->|GPU Consumer| H2D["Insert H2D Op<br/>mhlo_disc::H2DOp"]
    PLACEMENT_CHECK2 -->|CPU Consumer| NO_COPY2["Direct Connection"]
    
    D2H --> CPU_ATTR["Set kDiscPlaceAssignment = kCpu"]
    H2D --> GPU_EXECUTION["GPU Execution"]
```

The system inserts copy operations during graph transformation:
- `mhlo_disc::D2HOp`: Device-to-host transfers for CPU consumers
- `mhlo_disc::H2DOp`: Host-to-device transfers for GPU consumers  
- Automatic placement attribute assignment
- Integration with the stream execution model

Sources: [tao_compiler/mlir/disc/transforms/mhlo_placer.cc:651-665](), [tao_compiler/mlir/disc/transforms/mhlo_placer.cc:315-390]()

## Workspace Memory Management

BladeDISC implements configurable workspace memory caching to optimize allocation overhead across execution cycles.

### Workspace Caching Strategy

```mermaid
graph TD
    EXEC_START["Execution Start"] --> WORKSPACE["Workspace Allocation"]
    WORKSPACE --> CACHE_CHECK{"cache_workspace_mem_<br/>across_execution?"}
    
    CACHE_CHECK -->|Enabled| REUSE["Reuse Cached Buffers"]
    CACHE_CHECK -->|Disabled| FRESH_ALLOC["Fresh Allocation"]
    
    EXEC_END["Execution Finish"] --> CACHE_POLICY{"Caching Policy"}
    
    CACHE_POLICY -->|Enabled| KEEP_BUFFERS["Keep Free Buffers<br/>for Next Execution"]
    CACHE_POLICY -->|Disabled| RELEASE_ALL["gpu_allocator-><br/>releaseAllFreeBuffers()"]
    
    CONTEXT_END["Context Destruction"] --> CLEANUP["Force Release<br/>All Buffers"]
```

**Configuration Options**:
- `cache_workspace_mem_across_execution`: Controls buffer retention between executions
- Per-execution cleanup via `onExecutionFinish` callback
- Context-level cleanup via `onContextFinish` callback

Sources: [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:137-142](), [tao_compiler/mlir/ral/context/base/cuda/cuda_context_impl.cc:176-188]()

## Integration with PyTorch Compilation

The memory management system integrates with PyTorch's compilation pipeline through the DISC engine conversion process.

### Engine State Management

```mermaid
graph TD
    TORCH["TorchScript Graph"] --> COMPILE["_compile_torchscript"]
    COMPILE --> ENGINE_STATE["_backends.EngineState"]
    
    ENGINE_STATE --> INPUTS["state.inputs<br/>TensorInfo[]"]
    ENGINE_STATE --> OUTPUTS["state.outputs<br/>TensorInfo[]"]
    ENGINE_STATE --> ENGINE_BYTES["state.engine_bytes<br/>Compiled Binary"]
    ENGINE_STATE --> MODEL_PROTO["state.model_proto<br/>Metadata"]
    
    REGISTER["_backends.register_engine"] --> MODULE_ATTR["Module Attribute<br/>disc_grp{N}"]
    MODULE_ATTR --> EXECUTION["Engine Execution<br/>with Memory Management"]
```

The integration handles:
- **Tensor Metadata**: Input/output tensor information for memory planning
- **Engine Registration**: Compiled engines as PyTorch module attributes
- **Fallback Support**: Optional fallback to original PyTorch execution
- **Cache Integration**: Compilation result caching with graph hashing

Sources: [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py:148-201](), [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py:170-191]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pytorch_blade/.bazelrc](pytorch_blade/.bazelrc)
- [pytorch_blade/BUILD.bazel](pytorch_blade/BUILD.bazel)
- [pytorch_blade/WORKSPACE](pytorch_blade/WORKSPACE)
- [pytorch_blade/bazel/build_defs.bzl](pytorch_blade/bazel/build_defs.bzl)
- [pytorch_blade/bazel/torch_mlir/BUILD](pytorch_blade/bazel/torch_mlir/BUILD)
- [pytorch_blade/bazel_build.py](pytorch_blade/bazel_build.py)
- [pytorch_blade/torch_blade_build.py](pytorch_blade/torch_blade_build.py)
- [scripts/python/common_setup.py](scripts/python/common_setup.py)
- [scripts/python/tao_build.py](scripts/python/tao_build.py)
- [tao/BUILD](tao/BUILD)
- [tao/WORKSPACE](tao/WORKSPACE)
- [tao/workspace0.bzl](tao/workspace0.bzl)
- [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl](third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl)
- [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl](third_party/bazel/blade_disc_helper/build_defs.bzl.tpl)
- [third_party/bazel/blade_service_common/blade_service_common_configure.bzl](third_party/bazel/blade_service_common/blade_service_common_configure.bzl)
- [third_party/bazel/onednn/onednn.BUILD.tpl](third_party/bazel/onednn/onednn.BUILD.tpl)
- [third_party/bazel/third_party/blade_gemm.BUILD](third_party/bazel/third_party/blade_gemm.BUILD)

</details>



This page documents BladeDISC's Bazel-based build system, which orchestrates compilation across multiple hardware platforms, programming languages, and build configurations. The build system supports CPU (x86/AArch64), GPU (CUDA/ROCm/DCU), and various optimization backends.

For information about runtime execution contexts, see [Runtime System](#5). For details about development tools and debugging, see [Development Tools](#8).

## Build System Architecture

The BladeDISC build system consists of multiple layers: Python orchestration scripts, Bazel build rules, and platform-specific configuration templates that work together to support cross-compilation and multi-target builds.

```mermaid
graph TB
    subgraph "Build Orchestration Layer"
        TAO_BUILD["tao_build.py<br/>Main Build Script"]
        COMMON_SETUP["common_setup.py<br/>Shared Utilities"]
        BLADE_BUILD["bazel_build.py<br/>PyTorch Blade Build"]
    end
    
    subgraph "Bazel Configuration Layer"
        BAZELRC[".bazelrc<br/>Build Configurations"]
        WORKSPACE["WORKSPACE<br/>Dependencies"]
        BUILD_DEFS["build_defs.bzl<br/>Build Macros"]
        BLADE_DISC_HELPER["blade_disc_helper_configure.bzl<br/>Environment Detection"]
    end
    
    subgraph "Platform Configuration"
        CPU_CONFIG["CPU Configs<br/>x86/AArch64"]
        GPU_CONFIG["GPU Configs<br/>CUDA/ROCm/DCU"]
        MKLDNN_CONFIG["MKLDNN Config<br/>Intel/ARM Compute"]
        TENSORRT_CONFIG["TensorRT Config<br/>Inference Engine"]
    end
    
    subgraph "Build Targets"
        TAO_COMPILER["tao_compiler_main<br/>DISC Compiler"]
        TAO_BRIDGE["libtao_ops.so<br/>TensorFlow Bridge"]
        TORCH_BLADE["libtorch_blade.so<br/>PyTorch Frontend"]
        DISC_TOOLS["disc-opt, disc-transform<br/>MLIR Tools"]
    end
    
    TAO_BUILD --> BAZELRC
    BLADE_BUILD --> BAZELRC
    COMMON_SETUP --> BLADE_DISC_HELPER
    
    BAZELRC --> CPU_CONFIG
    BAZELRC --> GPU_CONFIG
    BUILD_DEFS --> MKLDNN_CONFIG
    WORKSPACE --> TENSORRT_CONFIG
    
    CPU_CONFIG --> TAO_COMPILER
    GPU_CONFIG --> TAO_BRIDGE
    MKLDNN_CONFIG --> TORCH_BLADE
    TENSORRT_CONFIG --> DISC_TOOLS
```

Sources: [scripts/python/tao_build.py:1-923](), [pytorch_blade/bazel_build.py:1-330](), [scripts/python/common_setup.py:1-785]()

## Main Build Scripts

The build system centers around three primary Python scripts that handle different aspects of the compilation process:

### TAO Build Script (`tao_build.py`)

The main orchestration script handles building both the TAO compiler and bridge components with support for multiple hardware backends.

```mermaid
graph LR
    PARSE_ARGS["parse_args()<br/>Argument Processing"]
    PREPARE_ENV["prepare_env()<br/>Environment Setup"]
    CONFIGURE["configure()<br/>Bazel Configuration"]
    BUILD_COMPILER["build_tao_compiler()<br/>DISC Compiler Build"]
    BUILD_BRIDGE["build_tao_bridge()<br/>TAO Bridge Build"]
    TEST_TARGETS["test_tao_compiler()<br/>test_tao_bridge()"]
    PACKAGE["make_package()<br/>SDK Packaging"]
    
    PARSE_ARGS --> PREPARE_ENV
    PREPARE_ENV --> CONFIGURE
    CONFIGURE --> BUILD_COMPILER
    CONFIGURE --> BUILD_BRIDGE
    BUILD_COMPILER --> TEST_TARGETS
    BUILD_BRIDGE --> TEST_TARGETS
    TEST_TARGETS --> PACKAGE
```

Key build stages and their Bazel targets:

| Stage | Primary Targets | Configuration Flags |
|-------|----------------|-------------------|
| Compiler Build | `//decoupling:tao_compiler_main`<br/>`//mlir/disc:disc-opt` | `--config=cuda/dcu/rocm/disc_x86` |
| Bridge Build | `//:libtao_ops.so` | `--config=disc_cuda/disc_dcu` |
| Testing | `//mlir/disc/IR/tests/...`<br/>`//mlir/disc/transforms/tests/...` | `--test_tag_filters=-gpu/-cpu` |

Sources: [scripts/python/tao_build.py:273-341](), [scripts/python/tao_build.py:471-477](), [scripts/python/tao_build.py:344-441]()

### PyTorch Blade Build (`bazel_build.py`)

Specialized build system for the PyTorch frontend that extends the base `TorchBladeBuild` class with Bazel-specific configuration.

```mermaid
graph TB
    TORCH_BUILD_CLASS["TorchBladeBuild<br/>Base Build Class"]
    BAZEL_BUILD_CLASS["BazelBuild<br/>Bazel Extension"]
    
    subgraph "Build Configuration"
        DISC_BASE_OPTS["disc_base_opts[]<br/>Basic Bazel Options"]
        TORCH_EXTRA_OPTS["torch_extra_opts[]<br/>PyTorch-specific Flags"]
        CONFIGS["configs[]<br/>Hardware Configurations"]
    end
    
    subgraph "Build Targets"
        RAL_LIB["libral_base_context.so<br/>Runtime Abstraction"]
        CUSTOM_OPS["libdisc_custom_ops.so<br/>Custom Operations"]
        TORCH_BLADE_LIB["libtorch_blade.so<br/>Main Library"]
        TORCH_BLADE_PY["_torch_blade.so<br/>Python Bindings"]
    end
    
    TORCH_BUILD_CLASS --> BAZEL_BUILD_CLASS
    BAZEL_BUILD_CLASS --> DISC_BASE_OPTS
    BAZEL_BUILD_CLASS --> TORCH_EXTRA_OPTS
    BAZEL_BUILD_CLASS --> CONFIGS
    
    CONFIGS --> RAL_LIB
    CONFIGS --> CUSTOM_OPS
    CONFIGS --> TORCH_BLADE_LIB
    CONFIGS --> TORCH_BLADE_PY
```

Sources: [pytorch_blade/bazel_build.py:51-194](), [pytorch_blade/bazel_build.py:66-74](), [pytorch_blade/torch_blade_build.py:34-174]()

## Bazel Configuration System

The build system uses a hierarchical Bazel configuration approach with platform-specific rules and environment detection.

### Configuration Hierarchy

```mermaid
graph TB
    subgraph "Root Configuration"
        WORKSPACE_ROOT["WORKSPACE<br/>Dependency Management"]
        BAZELRC_ROOT[".bazelrc<br/>Global Build Settings"]
    end
    
    subgraph "Platform Detection"
        BLADE_DISC_HELPER["blade_disc_helper_configure.bzl<br/>Environment Detection"]
        BUILD_DEFS_TPL["build_defs.bzl.tpl<br/>Configuration Template"]
        GENERATED_DEFS["@local_config_blade_disc_helper<br/>Generated Build Rules"]
    end
    
    subgraph "Hardware-Specific Configs"
        CUDA_CONFIG["--config=torch_cuda<br/>NVIDIA GPU Support"]
        DCU_CONFIG["--config=torch_dcu_rocm<br/>DCU/ROCm Support"]
        CPU_CONFIG["--config=torch_x86/torch_aarch64<br/>CPU Optimizations"]
        TENSORRT_CONFIG["--config=torch_tensorrt<br/>TensorRT Integration"]
    end
    
    WORKSPACE_ROOT --> BLADE_DISC_HELPER
    BAZELRC_ROOT --> BLADE_DISC_HELPER
    BLADE_DISC_HELPER --> BUILD_DEFS_TPL
    BUILD_DEFS_TPL --> GENERATED_DEFS
    
    GENERATED_DEFS --> CUDA_CONFIG
    GENERATED_DEFS --> DCU_CONFIG  
    GENERATED_DEFS --> CPU_CONFIG
    GENERATED_DEFS --> TENSORRT_CONFIG
```

### Environment Variable Detection

The `blade_disc_helper_configure.bzl` rule detects build environment and generates configuration:

| Environment Variable | Template Placeholder | Generated Function |
|---------------------|---------------------|-------------------|
| `CC`, `CXX` | `%{CC_BIN_PATH}`, `%{CXX_BIN_PATH}` | `cc_bin_path()`, `cxx_bin_path()` |
| `NVCC` | `%{NVCC_BIN_PATH}` | `nvcc_bin_path()` |
| `DISC_BUILD_VERSION` | `%{DISC_BUILD_VERSION}` | `disc_build_version()` |
| `BLADE_GEMM_NVCC` | `%{BLADE_GEMM_NVCC}` | `blade_gemm_nvcc()` |

Sources: [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl:26-77](), [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl:1-101]()

## Cross-Platform Support

The build system supports multiple hardware architectures through conditional compilation and platform-specific optimization libraries.

### Platform Configuration Matrix

```mermaid
graph TB
    subgraph "CPU Platforms"
        X86["x86_64<br/>Intel/AMD CPUs"]
        AARCH64["AArch64<br/>ARM64 CPUs"]
    end
    
    subgraph "GPU Platforms"  
        CUDA["CUDA<br/>NVIDIA GPUs"]
        ROCM["ROCm<br/>AMD GPUs"]
        DCU["DCU<br/>Hygon GPUs"]
    end
    
    subgraph "Optimization Libraries"
        MKLDNN["MKLDNN/oneDNN<br/>Intel Math Kernel"]
        ACL["ARM Compute Library<br/>ARM Optimizations"]
        BLADE_GEMM["BladeGEMM<br/>Custom GEMM Kernels"]
        TENSORRT["TensorRT<br/>Inference Engine"]
    end
    
    X86 --> MKLDNN
    AARCH64 --> ACL
    AARCH64 --> MKLDNN
    CUDA --> BLADE_GEMM
    CUDA --> TENSORRT
    ROCM --> BLADE_GEMM
```

### MKLDNN/oneDNN Configuration

The system builds optimized math libraries for both x86 and AArch64 platforms:

```mermaid
graph LR
    CONFIG_MKLDNN["config_mkldnn()<br/>Configuration Setup"]
    DOWNLOAD_MKL["Download MKL<br/>x86 Math Libraries"]
    BUILD_ACL["Build ACL<br/>ARM Compute Library"]
    CMAKE_CONFIG["CMake Configuration<br/>Platform-specific Flags"]
    BUILD_MKLDNN["build_mkldnn()<br/>Library Compilation"]
    
    CONFIG_MKLDNN --> DOWNLOAD_MKL
    CONFIG_MKLDNN --> BUILD_ACL  
    DOWNLOAD_MKL --> CMAKE_CONFIG
    BUILD_ACL --> CMAKE_CONFIG
    CMAKE_CONFIG --> BUILD_MKLDNN
```

Sources: [scripts/python/common_setup.py:269-346](), [pytorch_blade/.bazelrc:22-23](), [third_party/bazel/onednn/onednn.BUILD.tpl:1-55]()

## Build Targets and Dependencies

The build system produces several key artifacts organized into logical components:

### Core Build Targets

```mermaid
graph TB
    subgraph "Compiler Targets"
        TAO_COMPILER_MAIN["//decoupling:tao_compiler_main<br/>Main DISC Compiler Binary"]
        DISC_OPT["//mlir/disc:disc-opt<br/>MLIR Optimization Tool"]
        DISC_REPLAY["//mlir/disc/tools/disc-replay:disc-replay-main<br/>Replay Tool"]
    end
    
    subgraph "Bridge Targets"
        LIBTAO_OPS["//:libtao_ops.so<br/>TensorFlow Operations Library"]
        TAO_BRIDGE_LIB["tao_bridge<br/>Core Bridge Library"]
        VERSION_HEADER["version_header_genrule<br/>Build Version Info"]
    end
    
    subgraph "PyTorch Targets"
        RAL_BASE["@org_disc_compiler//mlir/ral:libral_base_context.so<br/>Runtime Abstraction Layer"]
        DISC_CUSTOM_OPS["@org_disc_compiler//mlir/custom_ops:libdisc_custom_ops.so<br/>Custom Operations"]
        TORCH_BLADE_SO["//pytorch_blade:libtorch_blade.so<br/>Main PyTorch Library"]
        TORCH_BLADE_PY["//pytorch_blade:_torch_blade.so<br/>Python Bindings"]
    end
    
    VERSION_HEADER --> TAO_BRIDGE_LIB
    TAO_BRIDGE_LIB --> LIBTAO_OPS
    RAL_BASE --> TORCH_BLADE_SO
    DISC_CUSTOM_OPS --> TORCH_BLADE_SO
    TORCH_BLADE_SO --> TORCH_BLADE_PY
```

### Dependency Management

The build system uses Bazel workspaces to manage complex dependency relationships:

| Workspace | Purpose | Key Dependencies |
|-----------|---------|------------------|
| `org_tensorflow` | TensorFlow Integration | MLIR, Protocol Buffers, CUDA |
| `org_disc_compiler` | DISC Compiler | LLVM/MLIR, Custom Dialects |
| `org_torch_blade` | PyTorch Frontend | LibTorch, Pybind11, TensorRT |
| `local_config_*` | Platform Configuration | Generated based on environment |

Sources: [pytorch_blade/bazel_build.py:66-74](), [tao/BUILD:48-213](), [pytorch_blade/WORKSPACE:80-179]()

## Environment Configuration and Version Management

The build system generates version information and manages environment-specific settings through template-based configuration.

### Version Header Generation

```mermaid
graph LR
    INPUT_TEMPLATE["tao_bridge/version.h.in<br/>Version Template"]
    ENV_VARS["Environment Variables<br/>DISC_BUILD_*"]
    GENRULE["version_header_genrule<br/>Template Processing"]
    VERSION_HEADER["tao_bridge/version.h<br/>Generated Header"]
    
    INPUT_TEMPLATE --> GENRULE
    ENV_VARS --> GENRULE
    GENRULE --> VERSION_HEADER
```

The build system captures build metadata including:
- `DISC_BUILD_VERSION`: Software version from `VERSION` file
- `DISC_BUILD_GIT_BRANCH` / `DISC_BUILD_GIT_HEAD`: Git commit information  
- `DISC_BUILD_HOST` / `DISC_BUILD_IP`: Build machine details
- `DISC_BUILD_TIME`: Timestamp of compilation

Sources: [tao/BUILD:29-55](), [scripts/python/tao_build.py:212-219](), [scripts/python/tao_build.py:578-586]()

## Testing and CI Integration

The build system includes comprehensive testing infrastructure with hardware-specific test filtering and CI/CD integration.

### Test Organization

```mermaid
graph TB
    subgraph "Compiler Tests"
        DISC_IR_TESTS["//mlir/disc/IR/tests/...<br/>MLIR Dialect Tests"]
        DISC_TRANSFORMS_TESTS["//mlir/disc/transforms/tests/...<br/>Transform Pass Tests"]
        DISC_E2E_TESTS["//mlir/disc/tests/...<br/>End-to-End Tests"]
        DISC_PDLL_TESTS["//mlir/disc/tools/disc-pdll/tests/...<br/>Pattern Language Tests"]
    end
    
    subgraph "Bridge Tests"
        TAO_BRIDGE_CPP["tao_bridge_tests<br/>C++ Unit Tests"]
        TAO_BRIDGE_PY["Python Bridge Tests<br/>test_mlir*.py"]
        TAO_PORT_TESTS["tao_port_tests<br/>TensorFlow Port Tests"]
    end
    
    subgraph "PyTorch Tests"
        TORCH_BLADE_SUITE["//pytorch_blade:torch_blade_test_suite<br/>Core PyTorch Tests"]
        MHLO_TESTS["//tests/mhlo/...<br/>MHLO Conversion Tests"]
        TORCHSCRIPT_TESTS["//tests/torchscript/...<br/>TorchScript Tests"]
    end
    
    subgraph "Test Filtering"
        GPU_FILTER["--test_tag_filters=-cpu<br/>GPU-only Tests"]
        CPU_FILTER["--test_tag_filters=-gpu<br/>CPU-only Tests"]
    end
    
    DISC_IR_TESTS --> GPU_FILTER
    DISC_TRANSFORMS_TESTS --> GPU_FILTER
    TAO_BRIDGE_CPP --> GPU_FILTER
    TORCH_BLADE_SUITE --> CPU_FILTER
```

### CI Build Configuration

The build system adapts to CI environments with optimized settings:

| CI Setting | Configuration | Purpose |
|------------|---------------|---------|
| `running_on_ci()` | `--noshow_loading_progress --show_progress_rate_limit=600` | Reduce CI log verbosity |
| Remote Cache | `--remote_cache=${TF_REMOTE_CACHE}` | Speed up builds |
| Test Output | `--test_output=errors` | Show only failed tests |
| Parallel Jobs | `--jobs=10` (CI) vs `--jobs=30` (local) | Resource management |

Sources: [scripts/python/tao_build.py:344-441](), [pytorch_blade/bazel_build.py:260-306](), [scripts/python/common_setup.py:198-225]()

---

# Page: Bazel Configuration

# Bazel Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pytorch_blade/.bazelrc](pytorch_blade/.bazelrc)
- [pytorch_blade/BUILD.bazel](pytorch_blade/BUILD.bazel)
- [pytorch_blade/WORKSPACE](pytorch_blade/WORKSPACE)
- [pytorch_blade/bazel/build_defs.bzl](pytorch_blade/bazel/build_defs.bzl)
- [pytorch_blade/bazel/torch_mlir/BUILD](pytorch_blade/bazel/torch_mlir/BUILD)
- [pytorch_blade/bazel_build.py](pytorch_blade/bazel_build.py)
- [pytorch_blade/torch_blade_build.py](pytorch_blade/torch_blade_build.py)
- [scripts/python/common_setup.py](scripts/python/common_setup.py)
- [scripts/python/tao_build.py](scripts/python/tao_build.py)
- [tao/BUILD](tao/BUILD)
- [tao/WORKSPACE](tao/WORKSPACE)
- [tao/workspace0.bzl](tao/workspace0.bzl)
- [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl](third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl)
- [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl](third_party/bazel/blade_disc_helper/build_defs.bzl.tpl)
- [third_party/bazel/blade_service_common/blade_service_common_configure.bzl](third_party/bazel/blade_service_common/blade_service_common_configure.bzl)
- [third_party/bazel/onednn/onednn.BUILD.tpl](third_party/bazel/onednn/onednn.BUILD.tpl)
- [third_party/bazel/third_party/blade_gemm.BUILD](third_party/bazel/third_party/blade_gemm.BUILD)

</details>



This document covers the Bazel build system configuration for BladeDISC, including the configuration of build rules, dependencies, hardware support, and cross-platform compilation. The configuration system manages three main components: TAO Compiler, TAO Bridge, and PyTorch Blade, each with their own Bazel workspaces and configuration requirements.

For information about the overall build system architecture, see [Cross-Platform Support](#6.2). For details about environment setup and dependencies, see [Environment Setup and Dependencies](#6.3).

## Configuration Architecture

The BladeDISC Bazel configuration follows a multi-workspace architecture where each major component has its own WORKSPACE file and configuration scripts.

### Configuration Flow

```mermaid
flowchart TD
    subgraph "Build Scripts"
        tao_build["tao_build.py<br/>Main TAO Build Script"]
        common_setup["common_setup.py<br/>Common Build Utilities"]
        bazel_build["bazel_build.py<br/>PyTorch Blade Build"]
    end
    
    subgraph "Configuration Generation"
        bazelrc_gen[".bazelrc_gen<br/>Generated Config"]
        blade_disc_helper["blade_disc_helper_configure<br/>Hardware Detection"]
        tf_configure["tf_configure<br/>TensorFlow Integration"]
    end
    
    subgraph "Bazel Configuration Files"
        tao_bazelrc["tao/.bazelrc"]
        pytorch_bazelrc["pytorch_blade/.bazelrc"]
        build_defs["build_defs.bzl<br/>Build Macros"]
    end
    
    subgraph "WORKSPACE Files"
        tao_workspace["tao/WORKSPACE<br/>TAO Dependencies"]
        pytorch_workspace["pytorch_blade/WORKSPACE<br/>PyTorch Dependencies"]
        compiler_workspace["tao_compiler/WORKSPACE<br/>Compiler Dependencies"]
    end
    
    tao_build --> bazelrc_gen
    tao_build --> blade_disc_helper
    tao_build --> tf_configure
    bazel_build --> pytorch_bazelrc
    common_setup --> blade_disc_helper
    
    bazelrc_gen --> tao_bazelrc
    blade_disc_helper --> build_defs
    tf_configure --> tao_workspace
    
    tao_bazelrc --> tao_workspace
    pytorch_bazelrc --> pytorch_workspace
```

Sources: [scripts/python/tao_build.py:170-262](), [scripts/python/common_setup.py:583-604](), [pytorch_blade/bazel_build.py:64-162]()

## TAO Compiler and Bridge Configuration

The TAO build system uses a two-phase configuration approach: first configuring the bridge component, then the compiler component.

### Bridge Configuration Process

The `configure_bridge` function in `tao_build.py` generates a `.bazelrc_gen` file with build-specific environment variables and compiler settings:

```mermaid
graph TB
    subgraph "Bridge Configuration"
        bridge_gcc["Bridge GCC Version<br/>--bridge-gcc"]
        tf_info["TensorFlow Info<br/>get_tf_info()"]
        env_vars["Environment Variables<br/>DISC_BUILD_*"]
        hardware_detect["Hardware Detection<br/>CUDA/ROCm/DCU"]
    end
    
    subgraph "Generated Configuration"
        bazelrc_gen[".bazelrc_gen<br/>Generated Build Config"]
        action_env["--action_env Settings<br/>Compiler Paths, Versions"]
        build_flags["Build Flags<br/>CXX11 ABI, Hardware"]
        test_filters["Test Filters<br/>GPU/CPU Specific"]
    end
    
    bridge_gcc --> bazelrc_gen
    tf_info --> action_env
    env_vars --> action_env
    hardware_detect --> build_flags
    
    action_env --> bazelrc_gen
    build_flags --> bazelrc_gen
    test_filters --> bazelrc_gen
```

Key configuration steps include:

| Configuration Area | Function | Description |
|-------------------|----------|-------------|
| TensorFlow Integration | `get_tf_info()` | Extracts TF version, headers, libraries, CXX11 ABI |
| Hardware Detection | `deduce_cuda_info()` | Detects CUDA version and compute capabilities |
| Build Environment | Environment variables | Sets `DISC_BUILD_*` variables for version info |
| Compiler Settings | GCC environment | Configures compiler paths and versions |

Sources: [scripts/python/tao_build.py:166-262](), [scripts/python/common_setup.py:389-427]()

### Compiler Configuration Process

The compiler configuration focuses on TensorFlow build settings and remote caching:

```mermaid
graph TB
    subgraph "Compiler Configuration"
        tf_configure_cmd["TensorFlow Configure<br/>./configure script"]
        remote_cache["Remote Cache Setup<br/>remote_cache_token()"]
        hardware_env["Hardware Environment<br/>ROCM_PATH, CUDA settings"]
    end
    
    subgraph "Generated Files"
        tf_bazelrc[".tf_configure.bazelrc<br/>TensorFlow Build Config"]
        cache_config["Remote Cache Config<br/>--remote_cache flag"]
        startup_opts["Startup Options<br/>JVM settings"]
    end
    
    tf_configure_cmd --> tf_bazelrc
    remote_cache --> cache_config
    hardware_env --> tf_bazelrc
    
    cache_config --> tf_bazelrc
    startup_opts --> tf_bazelrc
```

Sources: [scripts/python/tao_build.py:128-163](), [scripts/python/common_setup.py:213-225]()

## PyTorch Blade Configuration

PyTorch Blade uses a different configuration approach through the `BazelBuild` class, which generates configuration dynamically based on PyTorch and hardware detection.

### Configuration Categories

```mermaid
graph TB
    subgraph "Configuration Components"
        disc_base["disc_base_opts<br/>Basic DISC Settings"]
        torch_extra["torch_extra_opts<br/>PyTorch Integration"]
        configs["configs<br/>Hardware Configurations"]
        targets["targets<br/>Build Targets"]
    end
    
    subgraph "disc_base_opts"
        python_bin["PYTHON_BIN_PATH"]
        bazel_linklibs["BAZEL_LINKLIBS"]
        compiler_paths["CC/CXX Paths"]
        remote_cache_opt["Remote Cache"]
    end
    
    subgraph "torch_extra_opts"
        torch_version["PYTORCH_VERSION_STRING"]
        cuda_version_opt["TORCH_BLADE_CUDA_VERSION"]
        torch_install["TORCH_BLADE_TORCH_INSTALL_PATH"]
        pybind11_flags["Pybind11 Compiler Flags"]
    end
    
    subgraph "configs"
        cxx11_abi["torch_cxx11abi_*"]
        hardware_config["torch_cuda/torch_dcu_rocm/torch_x86"]
        tensorrt_config["torch_tensorrt/torch_static_tensorrt"]
        blade_gemm_config["blade_gemm"]
    end
    
    disc_base --> python_bin
    disc_base --> bazel_linklibs
    disc_base --> compiler_paths
    disc_base --> remote_cache_opt
    
    torch_extra --> torch_version
    torch_extra --> cuda_version_opt
    torch_extra --> torch_install
    torch_extra --> pybind11_flags
    
    configs --> cxx11_abi
    configs --> hardware_config
    configs --> tensorrt_config
    configs --> blade_gemm_config
```

Sources: [pytorch_blade/bazel_build.py:83-162]()

### Hardware-Specific Configuration

The system automatically detects hardware capabilities and applies appropriate configurations:

| Hardware Type | Configuration Flag | Description |
|--------------|-------------------|-------------|
| CUDA GPU | `--config=torch_cuda` | Enables CUDA support with compute capabilities |
| ROCm/DCU | `--config=torch_dcu_rocm` | Enables ROCm/DCU support |
| x86 CPU | `--config=torch_x86` | x86 CPU with MKLDNN optimization |
| AArch64 CPU | `--config=torch_aarch64` | ARM64 CPU with MKLDNN optimization |
| TensorRT | `--config=torch_tensorrt` | TensorRT integration (static or dynamic) |
| Blade GEMM | `--config=blade_gemm` | Custom GEMM library integration |

Sources: [pytorch_blade/bazel_build.py:129-152](), [pytorch_blade/.bazelrc:20-31]()

## Build Configuration Files

### Bazel RC Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        pytorch_bazelrc["pytorch_blade/.bazelrc<br/>PyTorch Blade Config"]
        tao_bazelrc["tao_compiler/.bazelrc<br/>TAO Compiler Config"]
        generated_bazelrc[".bazelrc_gen<br/>Generated TAO Config"]
        user_bazelrc[".bazelrc.user<br/>User Overrides"]
    end
    
    subgraph "Configuration Categories"
        startup_config["Startup Options<br/>JVM settings, disk cache"]
        build_config["Build Options<br/>Hardware, optimization"]
        test_config["Test Options<br/>Filtering, output"]
        debug_config["Debug Options<br/>Symbol generation"]
    end
    
    pytorch_bazelrc --> startup_config
    pytorch_bazelrc --> build_config
    tao_bazelrc --> build_config
    generated_bazelrc --> build_config
    user_bazelrc --> build_config
    
    build_config --> test_config
    build_config --> debug_config
```

Key configuration patterns include:

**Startup Configuration:**
- JVM arguments for HTTP auth tunneling
- Disk cache location: `~/.cache`
- UI output limits

**Build Configuration:**
- Hardware-specific configs (`cuda`, `rocm`, `dcu`, `x86`, `aarch64`)
- CXX11 ABI settings (`cxx11abi_0`, `cxx11abi_1`)
- Feature flags (`enable_tensorrt`, `enable_quantization`)

**Test Configuration:**
- Tag filtering for hardware-specific tests
- Output formatting for CI environments

Sources: [pytorch_blade/.bazelrc:1-32](), [scripts/python/tao_build.py:147-161]()

## Hardware and Platform Support

### Configuration Template System

The build system uses template-based configuration to handle different hardware platforms:

```mermaid
graph TB
    subgraph "Template System"
        build_defs_tpl["build_defs.bzl.tpl<br/>Configuration Template"]
        blade_disc_helper["blade_disc_helper_configure<br/>Template Processor"]
        env_detection["Environment Detection<br/>Hardware/Software Versions"]
    end
    
    subgraph "Generated Configuration"
        build_defs["build_defs.bzl<br/>Generated Build Macros"]
        hardware_macros["Hardware Detection Macros<br/>if_cuda(), if_rocm(), etc."]
        path_functions["Path Functions<br/>compiler_path(), cuda_home()"]
        version_functions["Version Functions<br/>cuda_version(), disc_build_*()"]
    end
    
    subgraph "Environment Variables"
        cc_path["CC/CXX Compiler Paths"]
        cuda_home["CUDA_HOME, NVCC_PATH"]
        rocm_path["ROCM_PATH, DCU settings"]
        build_info["DISC_BUILD_* Variables"]
    end
    
    env_detection --> blade_disc_helper
    build_defs_tpl --> blade_disc_helper
    blade_disc_helper --> build_defs
    
    cc_path --> hardware_macros
    cuda_home --> path_functions
    rocm_path --> path_functions
    build_info --> version_functions
    
    hardware_macros --> build_defs
    path_functions --> build_defs
    version_functions --> build_defs
```

### Platform-Specific Build Flags

The configuration system generates platform-specific build flags based on detected hardware:

| Platform | Configuration Variables | Generated Flags |
|----------|------------------------|-----------------|
| CUDA | `TF_CUDA_COMPUTE_CAPABILITIES`, `NVCC` | `--config=cuda`, compute capability settings |
| ROCm | `ROCM_PATH`, `BLADE_GEMM_TVM` | `--config=rocm`, ROCm toolkit settings |
| DCU | `BLADE_GEMM_ROCM_PATH` | `--config=dcu`, DCU-specific optimizations |
| x86 CPU | `BUILD_WITH_MKLDNN` | `--config=disc_x86`, `--config=disc_mkldnn` |
| AArch64 | `BUILD_WITH_AARCH64`, `DISC_TARGET_CPU_ARCH` | `--config=disc_aarch64`, ARM-specific settings |

Sources: [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl:26-77](), [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl:1-101]()

## External Dependencies Management

### WORKSPACE Configuration

The build system uses multiple WORKSPACE files to manage different sets of dependencies:

```mermaid
graph TB
    subgraph "WORKSPACE Hierarchy"
        pytorch_workspace["pytorch_blade/WORKSPACE<br/>PyTorch Dependencies"]
        tao_workspace["tao/WORKSPACE<br/>TAO Bridge Dependencies"]
        compiler_workspace["tao_compiler/WORKSPACE<br/>Compiler Dependencies"]
    end
    
    subgraph "Dependency Categories"
        ml_frameworks["ML Frameworks<br/>TensorFlow, PyTorch, MLIR"]
        build_tools["Build Tools<br/>Bazel Rules, Protobuf"]
        hardware_libs["Hardware Libraries<br/>CUDA, ROCm, TensorRT"]
        utility_libs["Utility Libraries<br/>MKLDNN, Blade GEMM"]
    end
    
    subgraph "Configuration Rules"
        http_archive["http_archive<br/>External Packages"]
        local_repository["local_repository<br/>Local Source Trees"]
        configure_rules["*_configure Rules<br/>Hardware Detection"]
    end
    
    pytorch_workspace --> ml_frameworks
    tao_workspace --> ml_frameworks
    compiler_workspace --> ml_frameworks
    
    ml_frameworks --> http_archive
    build_tools --> http_archive
    hardware_libs --> configure_rules
    utility_libs --> local_repository
```

### Key Dependencies Configuration

**TensorFlow Integration:**
- Repository: `@org_tensorflow` pointing to `../tf_community`
- Configuration: `tf_configure` rule for build settings
- Protocol Buffers: `tf_protobuf_configure` for version compatibility

**PyTorch Integration:**
- Configuration: `torch_configure` for PyTorch installation detection
- Pybind11: `torch_pybind11_configure` for Python binding compatibility

**Hardware Libraries:**
- CUDA: `cuda_configure` for CUDA toolkit detection
- ROCm: `rocm_configure` for ROCm/DCU support
- TensorRT: `tensorrt_configure` for inference optimization

**Custom Libraries:**
- MKLDNN: Local repository at `../tao/third_party/mkldnn`
- Blade GEMM: Local repository at `../../platform_alibaba/blade_gemm`

Sources: [pytorch_blade/WORKSPACE:1-180](), [tao/WORKSPACE:1-50](), [tao/workspace0.bzl:77-83]()

## Build Optimization and Caching

### Remote Caching Configuration

The build system supports remote caching for CI environments and distributed builds:

```mermaid
graph TB
    subgraph "Cache Configuration"
        cache_detection["remote_cache_token()<br/>Cache Token Detection"]
        cache_sources["Cache Sources<br/>~/.cache/remote_cache_token<br/>TF_REMOTE_CACHE env var"]
        cache_application["Cache Application<br/>--remote_cache flag"]
    end
    
    subgraph "Build Optimization"
        compilation_mode["Compilation Mode<br/>opt, dbg, fastbuild"]
        parallel_jobs["Parallel Jobs<br/>--jobs, num_make_jobs()"]
        test_optimization["Test Optimization<br/>--test_output, timeouts"]
        ci_optimization["CI Optimization<br/>Progress rate limiting"]
    end
    
    subgraph "Local Caching"
        disk_cache["Disk Cache<br/>~/.cache location"]
        build_temp["Build Temp<br/>bazel-bin, bazel-out"]
    end
    
    cache_detection --> cache_sources
    cache_sources --> cache_application
    cache_application --> build_optimization
    
    compilation_mode --> parallel_jobs
    parallel_jobs --> test_optimization
    test_optimization --> ci_optimization
    
    disk_cache --> local_caching
    build_temp --> local_caching
```

### Performance Optimization Settings

| Optimization Type | Configuration | Effect |
|------------------|---------------|---------|
| Compilation Mode | `--compilation_mode=opt` | Optimized builds for production |
| Debug Builds | `--compilation_mode=dbg --copt=-g` | Debug symbols for development |
| Parallel Builds | `--jobs=N` | Concurrent compilation (CI: 10, local: 30) |
| Test Filtering | `--test_tag_filters` | Hardware-specific test execution |
| Progress Display | `--noshow_loading_progress` | Reduced output for CI |
| Remote Cache | `--remote_cache=URL` | Distributed build caching |

The system automatically adjusts these settings based on the build environment:
- CI builds use lower parallelism to avoid OOM
- Local builds use higher parallelism for speed
- Debug builds include symbol generation
- Test builds filter based on available hardware

Sources: [scripts/python/common_setup.py:207-225](), [scripts/python/tao_build.py:345-355](), [pytorch_blade/bazel_build.py:187-194]()

---

# Page: Cross-Platform Support

# Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docker/dev/Dockerfile](docker/dev/Dockerfile)
- [docker/dev/Dockerfile.aarch64](docker/dev/Dockerfile.aarch64)
- [docker/runtime/Dockerfile.pytorch](docker/runtime/Dockerfile.pytorch)
- [docker/scripts/install-cudnn.sh](docker/scripts/install-cudnn.sh)
- [docker/scripts/install-tensorrt.sh](docker/scripts/install-tensorrt.sh)
- [scripts/ci/deploy_pytorch_blade.sh](scripts/ci/deploy_pytorch_blade.sh)
- [scripts/python/common_setup.py](scripts/python/common_setup.py)
- [scripts/python/tao_build.py](scripts/python/tao_build.py)
- [tao/.bazelrc](tao/.bazelrc)
- [tao/BUILD](tao/BUILD)
- [tao/WORKSPACE](tao/WORKSPACE)
- [tao/workspace0.bzl](tao/workspace0.bzl)
- [tao_compiler/.bazelrc.user](tao_compiler/.bazelrc.user)
- [tensorflow_blade/.bazelrc](tensorflow_blade/.bazelrc)
- [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl](third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl)
- [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl](third_party/bazel/blade_disc_helper/build_defs.bzl.tpl)
- [third_party/bazel/blade_service_common/blade_service_common_configure.bzl](third_party/bazel/blade_service_common/blade_service_common_configure.bzl)
- [third_party/bazel/onednn/onednn.BUILD.tpl](third_party/bazel/onednn/onednn.BUILD.tpl)
- [third_party/bazel/third_party/blade_gemm.BUILD](third_party/bazel/third_party/blade_gemm.BUILD)

</details>



This document describes BladeDISC's cross-platform build system and hardware abstraction mechanisms that enable compilation and deployment across multiple architectures and accelerator types. This covers build configurations, platform detection, and containerization strategies.

For runtime execution contexts and hardware-specific optimizations, see [Backend Contexts and Hardware Support](#5.2). For build system fundamentals, see [Bazel Configuration](#6.1).

## Platform Support Matrix

BladeDISC supports compilation and execution across multiple hardware platforms and architectures through a comprehensive build system that abstracts platform differences while enabling hardware-specific optimizations.

```mermaid
graph TB
    subgraph "CPU Architectures"
        X86["x86_64<br/>Intel/AMD"]
        ARM64["AArch64<br/>ARM64-v8a"]
    end
    
    subgraph "GPU Accelerators"
        CUDA["NVIDIA CUDA<br/>Compute 7.0-8.0"]
        ROCM["AMD ROCm<br/>HIP Runtime"]
        DCU["Hygon DCU<br/>ROCm Compatible"]
    end
    
    subgraph "Build Targets"
        CPU_ONLY["cpu_only builds"]
        GPU_BUILDS["GPU-enabled builds"]
        MIXED["Mixed deployments"]
    end
    
    subgraph "Container Images"
        DEV_X86["dev/Dockerfile<br/>x86_64 development"]
        DEV_ARM["dev/Dockerfile.aarch64<br/>ARM64 development"]
        RUNTIME["runtime/Dockerfile.pytorch<br/>Production runtime"]
    end
    
    X86 --> CPU_ONLY
    ARM64 --> CPU_ONLY
    CUDA --> GPU_BUILDS
    ROCM --> GPU_BUILDS
    DCU --> GPU_BUILDS
    
    CPU_ONLY --> DEV_X86
    CPU_ONLY --> DEV_ARM
    GPU_BUILDS --> DEV_X86
    GPU_BUILDS --> RUNTIME
    
    MIXED --> DEV_X86
    MIXED --> RUNTIME
```

**Sources:** [scripts/python/tao_build.py:66-71](), [scripts/python/common_setup.py:348-388](), [docker/dev/Dockerfile:1-30](), [docker/dev/Dockerfile.aarch64:1-114]()

## Build System Architecture

The cross-platform build system uses Bazel configurations combined with Python build scripts to detect platform capabilities and configure appropriate build flags.

```mermaid
graph TD
    subgraph "Platform Detection"
        DETECT["auto_detect_host_cpu()"]
        X86_CHECK["is_x86()"]
        ARM_CHECK["is_aarch64()"]
        CUDA_DETECT["deduce_cuda_info()"]
    end
    
    subgraph "Build Configuration"
        TAO_BUILD["tao_build.py"]
        COMMON_SETUP["common_setup.py"]
        BAZELRC[".bazelrc configurations"]
    end
    
    subgraph "Platform Configs"
        DISC_X86["--config=disc_x86"]
        DISC_ARM["--config=disc_aarch64"]
        DISC_CUDA["--config=disc_cuda"]
        DISC_ROCM["--config=disc_rocm"]
        DISC_DCU["--config=disc_dcu"]
    end
    
    subgraph "Compilation Targets"
        COMPILER["tao_compiler_main"]
        BRIDGE["libtao_ops.so"]
        TOOLS["disc-opt, disc-replay"]
    end
    
    DETECT --> X86_CHECK
    DETECT --> ARM_CHECK
    DETECT --> CUDA_DETECT
    
    TAO_BUILD --> COMMON_SETUP
    COMMON_SETUP --> DETECT
    
    TAO_BUILD --> BAZELRC
    BAZELRC --> DISC_X86
    BAZELRC --> DISC_ARM
    BAZELRC --> DISC_CUDA
    BAZELRC --> DISC_ROCM
    BAZELRC --> DISC_DCU
    
    DISC_X86 --> COMPILER
    DISC_ARM --> COMPILER
    DISC_CUDA --> COMPILER
    DISC_ROCM --> COMPILER
    DISC_DCU --> COMPILER
    
    DISC_X86 --> BRIDGE
    DISC_ARM --> BRIDGE
    DISC_CUDA --> BRIDGE
    DISC_ROCM --> BRIDGE
    DISC_DCU --> BRIDGE
    
    DISC_X86 --> TOOLS
    DISC_ARM --> TOOLS
    DISC_CUDA --> TOOLS
    DISC_ROCM --> TOOLS
    DISC_DCU --> TOOLS
```

**Sources:** [scripts/python/common_setup.py:361-387](), [scripts/python/tao_build.py:128-270](), [tao/.bazelrc:34-60]()

## Platform-Specific Build Configurations

### CPU Architecture Support

The build system automatically detects CPU architecture and configures appropriate optimizations:

| Architecture | Detection Function | Build Config | Optimizations |
|--------------|-------------------|--------------|---------------|
| x86_64 | `is_x86()` | `--config=disc_x86` | AVX, MKLDNN |
| AArch64 | `is_aarch64()` | `--config=disc_aarch64` | ACL, NEON |

CPU-only builds enable MKLDNN optimizations automatically:

```mermaid
flowchart TD
    CPU_ONLY["args.cpu_only = True"]
    AUTO_DETECT["auto_detect_host_cpu(args)"]
    ENABLE_MKLDNN["args.enable_mkldnn = True"]
    
    subgraph "x86_64 Path"
        X86_DETECTED["args.x86 = True"]
        MKL_CONFIG["config_mkldnn() with MKL"]
        X86_FLAGS["--cxxopt=-DTAO_X86<br/>--define disc_x86=true"]
    end
    
    subgraph "AArch64 Path"
        ARM_DETECTED["args.aarch64 = True"]
        ACL_CONFIG["config_mkldnn() with ACL"]
        ARM_FLAGS["--cxxopt=-DTAO_AARCH64<br/>--define disc_aarch64=true"]
    end
    
    CPU_ONLY --> AUTO_DETECT
    AUTO_DETECT --> X86_DETECTED
    AUTO_DETECT --> ARM_DETECTED
    AUTO_DETECT --> ENABLE_MKLDNN
    
    X86_DETECTED --> MKL_CONFIG
    MKL_CONFIG --> X86_FLAGS
    
    ARM_DETECTED --> ACL_CONFIG
    ACL_CONFIG --> ARM_FLAGS
    
    ENABLE_MKLDNN --> MKL_CONFIG
    ENABLE_MKLDNN --> ACL_CONFIG
```

**Sources:** [scripts/python/common_setup.py:373-387](), [scripts/python/common_setup.py:269-338](), [tao/.bazelrc:39-40]()

### GPU Platform Configuration

GPU support is configured through platform-specific flags and environment detection:

```mermaid
graph LR
    subgraph "CUDA Configuration"
        CUDA_DETECT["deduce_cuda_info()"]
        CUDA_VER["CUDA version detection"]
        COMPUTE_CAP["TF_CUDA_COMPUTE_CAPABILITIES"]
        NVCC_PATH["NVCC binary path"]
    end
    
    subgraph "ROCm Configuration"
        ROCM_PATH["get_rocm_path()"]
        ROCM_ENV["ROCM_PATH environment"]
        HIP_COMPILE["--define=using_rocm_hipcc=true"]
    end
    
    subgraph "DCU Configuration"
        DCU_FLAGS["--define=using_dcu=true"]
        DCU_ROCM["ROCm compatibility layer"]
    end
    
    subgraph "Build Flags"
        CUDA_CONFIG["--config=disc_cuda"]
        ROCM_CONFIG["--config=disc_rocm"]
        DCU_CONFIG["--config=disc_dcu"]
    end
    
    CUDA_DETECT --> CUDA_VER
    CUDA_VER --> COMPUTE_CAP
    CUDA_VER --> NVCC_PATH
    COMPUTE_CAP --> CUDA_CONFIG
    
    ROCM_PATH --> ROCM_ENV
    ROCM_ENV --> HIP_COMPILE
    HIP_COMPILE --> ROCM_CONFIG
    
    DCU_FLAGS --> DCU_ROCM
    DCU_ROCM --> DCU_CONFIG
```

**Sources:** [scripts/python/common_setup.py:429-488](), [scripts/python/tao_build.py:66-71](), [scripts/python/tao_build.py:221-244](), [tao/.bazelrc:21-32]()

## Docker Containerization Strategy

BladeDISC provides multi-architecture Docker images for development and deployment:

### Development Images

```mermaid
graph TB
    subgraph "Base Images"
        CUDA_BASE["nvidia/cuda:11.3.1-cudnn8-devel-ubuntu20.04"]
        ARM_BASE["ubuntu:20.04"]
    end
    
    subgraph "x86_64 Development"
        DEV_X86_DOCKERFILE["docker/dev/Dockerfile"]
        DEV_TOOLS["Bazel, CMake, Python3.8"]
        CUDA_TOOLS["CUDA, TensorRT, cuDNN"]
    end
    
    subgraph "AArch64 Development"
        DEV_ARM_DOCKERFILE["docker/dev/Dockerfile.aarch64"]
        ARM_TOOLS["GCC-10, ARM compilers"]
        BAZEL_ARM["Bazel ARM64 binary"]
    end
    
    subgraph "Runtime Images"
        RUNTIME_DOCKERFILE["docker/runtime/Dockerfile.pytorch"]
        TORCH_BLADE["TorchBlade wheels"]
        MINIMAL_RUNTIME["Minimal production deps"]
    end
    
    CUDA_BASE --> DEV_X86_DOCKERFILE
    DEV_X86_DOCKERFILE --> DEV_TOOLS
    DEV_X86_DOCKERFILE --> CUDA_TOOLS
    
    ARM_BASE --> DEV_ARM_DOCKERFILE
    DEV_ARM_DOCKERFILE --> ARM_TOOLS
    DEV_ARM_DOCKERFILE --> BAZEL_ARM
    
    CUDA_BASE --> RUNTIME_DOCKERFILE
    RUNTIME_DOCKERFILE --> TORCH_BLADE
    RUNTIME_DOCKERFILE --> MINIMAL_RUNTIME
```

**Sources:** [docker/dev/Dockerfile:1-30](), [docker/dev/Dockerfile.aarch64:1-114](), [docker/runtime/Dockerfile.pytorch:1-31]()

### Container Build Matrix

| Architecture | Development Image | Runtime Image | Base Image |
|--------------|-------------------|---------------|------------|
| x86_64 | `dev/Dockerfile` | `runtime/Dockerfile.pytorch` | nvidia/cuda:11.3.1 |
| AArch64 | `dev/Dockerfile.aarch64` | N/A | ubuntu:20.04 |

The AArch64 development image includes ARM-specific configurations:

- GCC 10.x toolchain with ARM64 optimization flags
- Bazel ARM64 binary from official releases
- ARM Compute Library (ACL) dependencies
- `LD_PRELOAD` workaround for TLS allocation issues

**Sources:** [docker/dev/Dockerfile.aarch64:90-114](), [scripts/ci/deploy_pytorch_blade.sh:19-25]()

## Cross-Compilation Configuration

### Bazel Configuration Templates

The build system uses template-based configuration generation to handle cross-platform differences:

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        ENV_VARS["Environment Variables"]
        BUILD_ARGS["Build Arguments"]
        PLATFORM_DETECT["Platform Detection"]
    end
    
    subgraph "Template Processing"
        BLADE_DISC_HELPER["blade_disc_helper_configure.bzl"]
        BUILD_DEFS_TPL["build_defs.bzl.tpl"]
        BAZELRC_GEN[".bazelrc_gen generation"]
    end
    
    subgraph "Generated Configs"
        BUILD_DEFS["build_defs.bzl"]
        PLATFORM_FLAGS["Platform-specific flags"]
        COMPILER_PATHS["Compiler paths"]
        TARGET_ARCH["Target architecture"]
    end
    
    ENV_VARS --> BLADE_DISC_HELPER
    BUILD_ARGS --> BLADE_DISC_HELPER
    PLATFORM_DETECT --> BLADE_DISC_HELPER
    
    BLADE_DISC_HELPER --> BUILD_DEFS_TPL
    BUILD_DEFS_TPL --> BUILD_DEFS
    BUILD_DEFS_TPL --> BAZELRC_GEN
    
    BUILD_DEFS --> PLATFORM_FLAGS
    BUILD_DEFS --> COMPILER_PATHS
    BUILD_DEFS --> TARGET_ARCH
```

**Sources:** [third_party/bazel/blade_disc_helper/blade_disc_helper_configure.bzl:26-77](), [third_party/bazel/blade_disc_helper/build_defs.bzl.tpl:1-101]()

### Target CPU Architecture Configuration

The build system supports fine-grained CPU target specification through the `DISC_TARGET_CPU_ARCH` environment variable:

| Platform | Default Target | Configurable Options |
|----------|----------------|---------------------|
| x86_64 | `x86-64` | AVX, AVX2, AVX512 variants |
| AArch64 | `arm64-v8a` | ARM64 variants, Cortex profiles |

**Sources:** [scripts/python/tao_build.py:159-160](), [scripts/python/tao_build.py:239-240](), [scripts/python/common_setup.py:293-314]()

## Hardware Abstraction Implementation

### Platform-Specific Library Integration

Different platforms require specific mathematical libraries and compute runtimes:

```mermaid
graph TD
    subgraph "x86_64 Libraries"
        MKLDNN_X86["Intel MKLDNN/oneDNN"]
        MKL_STATIC["MKL Static Libraries"]
        AVX_OPT["AVX Optimizations"]
    end
    
    subgraph "AArch64 Libraries"
        MKLDNN_ARM["oneDNN with ACL"]
        ACL_LIB["ARM Compute Library"]
        NEON_OPT["NEON Optimizations"]
    end
    
    subgraph "GPU Libraries"
        CUDA_LIBS["CUDA Libraries"]
        ROCM_LIBS["ROCm/HIP Libraries"]
        TENSORRT["TensorRT (optional)"]
    end
    
    subgraph "Build Integration"
        CMAKE_CONFIG["CMake Configuration"]
        BAZEL_RULES["Bazel Foreign CC Rules"]
        STATIC_LINKING["Static Library Packaging"]
    end
    
    MKLDNN_X86 --> MKL_STATIC
    MKLDNN_X86 --> AVX_OPT
    MKLDNN_ARM --> ACL_LIB
    MKLDNN_ARM --> NEON_OPT
    
    MKL_STATIC --> CMAKE_CONFIG
    ACL_LIB --> CMAKE_CONFIG
    CUDA_LIBS --> BAZEL_RULES
    ROCM_LIBS --> BAZEL_RULES
    
    CMAKE_CONFIG --> STATIC_LINKING
    BAZEL_RULES --> STATIC_LINKING
```

**Sources:** [scripts/python/common_setup.py:269-338](), [third_party/bazel/third_party/blade_gemm.BUILD:20-45](), [third_party/bazel/onednn/onednn.BUILD.tpl:18-54]()

The platform abstraction ensures that high-level optimization passes remain platform-agnostic while enabling hardware-specific code generation through the Runtime Abstraction Layer (RAL) described in [Runtime Abstraction Layer (RAL)](#5.1).

---

# Page: Environment Setup and Dependencies

# Environment Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/dev/Dockerfile](docker/dev/Dockerfile)
- [docker/dev/Dockerfile.aarch64](docker/dev/Dockerfile.aarch64)
- [docker/runtime/Dockerfile.pytorch](docker/runtime/Dockerfile.pytorch)
- [docker/scripts/install-bazel.sh](docker/scripts/install-bazel.sh)
- [docker/scripts/install-cudnn.sh](docker/scripts/install-cudnn.sh)
- [docker/scripts/install-tensorrt.sh](docker/scripts/install-tensorrt.sh)
- [scripts/ci/deploy_pytorch_blade.sh](scripts/ci/deploy_pytorch_blade.sh)
- [tao/.bazelrc](tao/.bazelrc)
- [tao_compiler/.bazelrc.user](tao_compiler/.bazelrc.user)
- [tensorflow_blade/.bazelrc](tensorflow_blade/.bazelrc)

</details>



This document covers the setup of development and runtime environments for BladeDISC, including core system dependencies, build tools, and platform-specific configurations. It focuses on the infrastructure required to build, test, and deploy BladeDISC across different hardware architectures and frameworks.

For information about the actual build process and Bazel configurations, see [Bazel Configuration](#6.1). For details on cross-platform build targets, see [Cross-Platform Support](#6.2).

## Core System Dependencies

BladeDISC requires several fundamental dependencies that form the foundation of its compilation and runtime infrastructure:

### Hardware Acceleration Libraries

```mermaid
graph TB
    subgraph "NVIDIA Stack"
        CUDA["CUDA 11.3.1+"]
        CUDNN["cuDNN 8.2.4.15"]
        TENSORRT["TensorRT 8.2.3.0"]
    end
    
    subgraph "AMD Stack" 
        ROCM["ROCm"]
        HIP["HIP"]
    end
    
    subgraph "Hygon DCU Stack"
        DCU_RUNTIME["DCU Runtime"]
        DCU_LIBS["DCU Libraries"]
    end
    
    subgraph "CPU Optimization"
        MKLDNN["MKLDNN/oneDNN"]
        OPENMP["OpenMP"]
        ACL["ARM Compute Library"]
    end
    
    CUDA --> CUDNN
    CUDNN --> TENSORRT
    ROCM --> HIP
    DCU_RUNTIME --> DCU_LIBS
    MKLDNN --> OPENMP
    MKLDNN --> ACL
```

**Sources:** [docker/dev/Dockerfile:24-26](), [docker/scripts/install-tensorrt.sh:14-18](), [docker/scripts/install-cudnn.sh:16-28]()

| Component | Version | Purpose | Installation Script |
|-----------|---------|---------|-------------------|
| CUDA | 11.3.1+ | GPU compute platform | System package |
| cuDNN | 8.2.4.15 | Deep learning primitives | [docker/scripts/install-cudnn.sh]() |
| TensorRT | 8.2.3.0 | Inference optimization | [docker/scripts/install-tensorrt.sh]() |
| ROCm | Latest | AMD GPU support | System package |
| MKLDNN | Latest | CPU optimization | Bazel dependency |

### Build and Development Tools

The core build infrastructure centers around Bazel with additional tools for development:

```mermaid
graph LR
    subgraph "Build_Tools"
        BAZEL["bazel-6.1.0"]
        CMAKE["cmake"]
        GCC["gcc-10/g++-10"]
    end
    
    subgraph "Python_Stack"
        PYTHON["python3.8+"]
        PIP["pip3"]
        VENV["python3-venv"]
    end
    
    subgraph "Development_Utils"
        GIT["git"]
        WGET["wget/curl"]
        UNZIP["unzip"]
        PATCHELF["patchelf"]
    end
    
    subgraph "Java_Runtime"
        JDK["openjdk-11-jdk"]
    end
    
    BAZEL --> CMAKE
    PYTHON --> PIP
    PIP --> VENV
    GCC --> BAZEL
    JDK --> BAZEL
```

**Sources:** [docker/scripts/install-bazel.sh:19-20](), [docker/dev/Dockerfile.aarch64:86-88](), [docker/dev/Dockerfile:21-22]()

## Development Environment Setup

### Docker-based Development

BladeDISC provides containerized development environments for consistent builds across platforms:

```mermaid
graph TB
    subgraph "Base_Images"
        NVIDIA_BASE["nvidia/cuda:11.3.1-cudnn8-devel-ubuntu20.04"]
        UBUNTU_BASE["ubuntu:20.04"]
    end
    
    subgraph "Development_Containers"
        DEV_X86["docker/dev/Dockerfile"]
        DEV_AARCH64["docker/dev/Dockerfile.aarch64"]
    end
    
    subgraph "Runtime_Containers"
        RUNTIME_PYTORCH["docker/runtime/Dockerfile.pytorch"]
    end
    
    subgraph "Installation_Scripts"
        INSTALL_BAZEL["install-bazel.sh"]
        INSTALL_CMAKE["install-cmake.sh"]
        INSTALL_PYTHON["install-python.sh"]
        INSTALL_TENSORRT["install-tensorrt.sh"]
        INSTALL_CUDNN["install-cudnn.sh"]
    end
    
    NVIDIA_BASE --> DEV_X86
    UBUNTU_BASE --> DEV_AARCH64
    NVIDIA_BASE --> RUNTIME_PYTORCH
    
    DEV_X86 --> INSTALL_BAZEL
    DEV_X86 --> INSTALL_CMAKE
    DEV_X86 --> INSTALL_TENSORRT
    DEV_AARCH64 --> INSTALL_PYTHON
```

**Sources:** [docker/dev/Dockerfile:1-2](), [docker/dev/Dockerfile.aarch64:1-2](), [docker/runtime/Dockerfile.pytorch:1-2]()

### Environment Variables and Path Configuration

Critical environment variables must be configured for proper library detection:

| Variable | Value | Purpose |
|----------|-------|---------|
| `LD_LIBRARY_PATH` | `/usr/local/TensorRT/lib/:/usr/local/cuda/lib64/` | Runtime library discovery |
| `PATH` | `/opt/cmake/bin:${PATH}` | Build tool access |
| `PYTHON_VERSION` | `PYTHON3.8` | Python version selection |
| `DEBIAN_FRONTEND` | `noninteractive` | Automated package installation |

**Sources:** [docker/runtime/Dockerfile.pytorch:30](), [docker/dev/Dockerfile:28-29]()

## Bazel Build Configuration

### Platform-Specific Build Targets

The build system uses Bazel configurations to target different hardware platforms:

```mermaid
graph TB
    subgraph "Build_Configs"
        DISC_BASE["disc"]
        DISC_CPU["disc_cpu"] 
        DISC_CUDA["disc_cuda"]
        DISC_DCU["disc_dcu"]
        DISC_ROCM["disc_rocm"]
    end
    
    subgraph "Architecture_Configs"
        DISC_X86["disc_x86"]
        DISC_AARCH64["disc_aarch64"]
    end
    
    subgraph "Feature_Configs"
        DISC_MKLDNN["disc_mkldnn"]
        BLADE_GEMM["blade_gemm"]
        PLATFORM_ALIBABA["platform_alibaba"]
    end
    
    subgraph "Bazel_Files"
        TAO_BAZELRC["tao/.bazelrc"]
        COMPILER_BAZELRC["tao_compiler/.bazelrc.user"]
        TF_BAZELRC["tensorflow_blade/.bazelrc"]
    end
    
    DISC_BASE --> DISC_CPU
    DISC_BASE --> DISC_CUDA
    DISC_BASE --> DISC_DCU
    DISC_CPU --> DISC_X86
    DISC_CPU --> DISC_AARCH64
    
    TAO_BAZELRC --> DISC_BASE
    COMPILER_BAZELRC --> DISC_BASE
    TF_BAZELRC --> DISC_BASE
```

**Sources:** [tao/.bazelrc:35-43](), [tao_compiler/.bazelrc.user:3-8](), [tensorflow_blade/.bazelrc:58-73]()

### Compiler and Linker Configuration

Build configurations specify compiler standards and optimization flags:

| Configuration | Compiler Flags | Purpose |
|---------------|----------------|---------|
| `release_base` | `-std=c++14`, `-compilation_mode=opt` | Optimized builds |
| `disc_x86` | `-DTAO_X86`, `-mavx` | x86 optimization |
| `disc_aarch64` | `-DTAO_AARCH64`, `-Xlinker --stub-group-size` | AArch64 support |
| `disc_mkldnn` | `-DTAO_ENABLE_MKLDNN` | MKLDNN integration |
| `cxx11abi_0/1` | `-D_GLIBCXX_USE_CXX11_ABI=0/1` | ABI compatibility |

**Sources:** [tao/.bazelrc:12-13](), [tao/.bazelrc:39-40](), [tensorflow_blade/.bazelrc:18-19]()

## Python Environment and Framework Dependencies

### PyTorch Integration Dependencies

For PyTorch Blade integration, specific package versions are required:

```mermaid
graph LR
    subgraph "PyTorch_Stack"
        TORCH["torch==1.7.1+cu110"]
        TORCH_BLADE["torch_blade*.whl"]
        ONNX["onnx==1.11.0"]
    end
    
    subgraph "Build_Requirements"
        PROTOBUF["protobuf-compiler"]
        LIBPROTOBUF["libprotobuf-dev"]
        CMAKE_PKG["cmake"]
    end
    
    subgraph "Python_Tools"
        PIP_TOOLS["pip --upgrade"]
        REQUIREMENTS["requirements-dev-*.txt"]
    end
    
    TORCH --> TORCH_BLADE
    ONNX --> TORCH_BLADE
    PROTOBUF --> TORCH_BLADE
    PIP_TOOLS --> REQUIREMENTS
```

**Sources:** [docker/runtime/Dockerfile.pytorch:6](), [docker/runtime/Dockerfile.pytorch:24](), [docker/runtime/Dockerfile.pytorch:25-26]()

### TensorFlow Integration Dependencies

TensorFlow integration requires specific version compatibility:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `DISC_HOST_TF_VERSION` | Environment variable | TensorFlow version selection |
| Framework shared object | `--define framework_shared_object=false` | Static linking preference |
| C++ standard | `--cxxopt=-std=c++14` | ABI compatibility with TF ≤2.8 |

**Sources:** [docker/dev/Dockerfile:4-5](), [tao/.bazelrc:35](), [tao/.bazelrc:8-12]()

## Platform-Specific Considerations

### AArch64 Environment Setup

AArch64 builds require additional configuration for ARM-specific optimizations:

- **Compiler Alternatives**: Multiple GCC versions with `update-alternatives` for version management
- **Bazel**: ARM64-specific binary from [releases.bazel.build](https://releases.bazel.build/6.1.0/release/bazel-6.1.0-linux-arm64)
- **Library Preloading**: `LD_PRELOAD="/usr/lib/aarch64-linux-gnu/libgomp.so.1"` to resolve TLS allocation issues
- **Stub Group Size**: Linker flag `--stub-group-size 10000000` for large binaries

**Sources:** [docker/dev/Dockerfile.aarch64:90-94](), [docker/dev/Dockerfile.aarch64:97](), [docker/dev/Dockerfile.aarch64:113]()

### GPU Architecture Support

Hardware-specific configurations enable different GPU architectures:

```mermaid
graph TB
    subgraph "GPU_Support_Matrix"
        NVIDIA_CONFIG["cuda config"]
        AMD_CONFIG["rocm config"] 
        DCU_CONFIG["dcu config"]
    end
    
    subgraph "Build_Flags"
        CUDA_FLAGS["TF_NEED_CUDA=1<br/>using_cuda=true"]
        ROCM_FLAGS["TF_NEED_ROCM=1<br/>using_rocm=true<br/>using_rocm_hipcc=true"]
        DCU_FLAGS["TF_NEED_DCU=1<br/>using_dcu=true<br/>__HIPCC__"]
    end
    
    subgraph "Toolchains"
        CUDA_TOOLCHAIN["@local_config_cuda//crosstool:toolchain"]
        ROCM_TOOLCHAIN["@local_config_rocm//crosstool:toolchain"]
    end
    
    NVIDIA_CONFIG --> CUDA_FLAGS
    AMD_CONFIG --> ROCM_FLAGS
    DCU_CONFIG --> DCU_FLAGS
    
    CUDA_FLAGS --> CUDA_TOOLCHAIN
    ROCM_FLAGS --> ROCM_TOOLCHAIN
    DCU_FLAGS --> ROCM_TOOLCHAIN
```

**Sources:** [tao/.bazelrc:21-23](), [tao/.bazelrc:25-31](), [tensorflow_blade/.bazelrc:31-42]()

---

# Page: Testing and Benchmarking

# Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/torchbench.yml](.github/workflows/torchbench.yml)
- [pytorch_blade/benchmark/TorchBench/requirements_cuda.txt](pytorch_blade/benchmark/TorchBench/requirements_cuda.txt)
- [pytorch_blade/tests/disc/test_dynamo.py](pytorch_blade/tests/disc/test_dynamo.py)
- [pytorch_blade/torch_blade/__init__.py](pytorch_blade/torch_blade/__init__.py)
- [pytorch_blade/torch_blade/dynamo/__init__.py](pytorch_blade/torch_blade/dynamo/__init__.py)
- [pytorch_blade/torch_blade/dynamo/monkey_patch.py](pytorch_blade/torch_blade/dynamo/monkey_patch.py)
- [scripts/ci/deploy_docker.sh](scripts/ci/deploy_docker.sh)
- [scripts/ci/test_pytorch_blade.sh](scripts/ci/test_pytorch_blade.sh)

</details>



This document covers the comprehensive testing and benchmarking infrastructure for BladeDISC, including unit test frameworks, performance benchmarking systems, and continuous integration pipelines. The testing system validates both correctness and performance across multiple hardware targets and framework integrations.

For information about development tools and debugging utilities, see [Development Tools](#8). For build system configuration and environment setup, see [Build System](#6).

## Testing Infrastructure Overview

The BladeDISC testing infrastructure consists of three main components: unit testing for correctness validation, performance benchmarking through TorchBench integration, and continuous integration pipelines for automated testing across multiple configurations.

```mermaid
graph TB
    subgraph "Testing Components"
        UT["Unit Tests<br/>pytorch_blade/tests/"]
        PT["Performance Tests<br/>TorchBench Integration"]
        IT["Integration Tests<br/>End-to-End Validation"]
    end
    
    subgraph "CI/CD Pipeline"
        GHA["GitHub Actions<br/>.github/workflows/"]
        DOCKER["Docker Infrastructure<br/>Multi-arch Support"]
        MATRIX["Build Matrix<br/>Multiple Configurations"]
    end
    
    subgraph "Benchmarking System"
        TB["TorchBench Suite<br/>pytorch_blade/benchmark/"]
        PERF["Performance Metrics<br/>Speedup Validation"]
        REG["Regression Detection<br/>Automated Monitoring"]
    end
    
    subgraph "Test Execution"
        CUDA_TEST["CUDA Testing<br/>GPU Validation"]
        CPU_TEST["CPU Testing<br/>x86/AArch64"]
        CROSS_TEST["Cross-Platform<br/>Multi-backend"]
    end
    
    UT --> GHA
    PT --> TB
    IT --> GHA
    
    GHA --> DOCKER
    DOCKER --> MATRIX
    
    TB --> PERF
    PERF --> REG
    
    MATRIX --> CUDA_TEST
    MATRIX --> CPU_TEST
    MATRIX --> CROSS_TEST
```

Sources: [.github/workflows/torchbench.yml:1-58](), [scripts/ci/test_pytorch_blade.sh:1-82](), [pytorch_blade/tests/disc/test_dynamo.py:1-36]()

## Unit Testing Framework

The unit testing framework validates core functionality across different components of BladeDISC, with particular focus on MLIR transformations, Dynamo integration, and backend compatibility.

### Test Structure and Organization

Unit tests are organized in the `pytorch_blade/tests/` directory with specialized test cases for different subsystems:

| Test Category | Purpose | Key Classes |
|---------------|---------|-------------|
| DISC Tests | Core compiler functionality | `DiscTestCase` |
| Dynamo Tests | PyTorch Dynamo integration | `TestDynamoCapture` |
| Backend Tests | Hardware-specific validation | Platform-specific test suites |
| Integration Tests | End-to-end workflows | Cross-component validation |

```mermaid
graph TB
    subgraph "Test Categories"
        DISC_TEST["DISC Core Tests<br/>test_disc/"]
        DYNAMO_TEST["Dynamo Tests<br/>test_dynamo.py"]
        BACKEND_TEST["Backend Tests<br/>Platform Validation"]
        E2E_TEST["End-to-End Tests<br/>Integration Validation"]
    end
    
    subgraph "Test Infrastructure"
        BASE_CLASS["DiscTestCase<br/>Base Test Class"]
        SKIP_DECORATOR["skipTorchLT<br/>Version Compatibility"]
        UNITTEST["unittest.TestCase<br/>Standard Framework"]
    end
    
    subgraph "Test Execution"
        PYTEST["pytest Runner<br/>Test Discovery"]
        BAZEL_TEST["bazel test<br/>Build Integration"]
        CI_RUNNER["CI Test Execution<br/>Automated Validation"]
    end
    
    DISC_TEST --> BASE_CLASS
    DYNAMO_TEST --> BASE_CLASS
    BACKEND_TEST --> BASE_CLASS
    E2E_TEST --> BASE_CLASS
    
    BASE_CLASS --> UNITTEST
    SKIP_DECORATOR --> UNITTEST
    
    UNITTEST --> PYTEST
    PYTEST --> BAZEL_TEST
    BAZEL_TEST --> CI_RUNNER
```

Sources: [pytorch_blade/tests/disc/test_dynamo.py:15-36](), [pytorch_blade/tests/disc/testing_base.py]()

### Dynamo Integration Testing

The Dynamo testing validates PyTorch 2.0+ integration and backend registration functionality. The `TestDynamoCapture` class specifically tests graph capture and compilation workflows:

```python
# Example test structure from test_dynamo.py
@skipTorchLT("2.0.0")
class TestDynamoCapture(DiscTestCase):
    def test_capture(self):
        import torch._dynamo as dynamo
        import torch_blade.dynamo
        explain_out = dynamo.explain(func1, b=torch.rand([2]))
```

The test validates that the DISC backend is properly registered with PyTorch's Dynamo system and can capture computational graphs for compilation.

Sources: [pytorch_blade/tests/disc/test_dynamo.py:24-33]()

## Performance Benchmarking with TorchBench

BladeDISC integrates with TorchBench, the official PyTorch benchmarking suite, to provide comprehensive performance validation and regression detection across a wide range of deep learning models.

### TorchBench Integration Architecture

```mermaid
graph TB
    subgraph "TorchBench Infrastructure"
        TB_SUITE["TorchBench Suite<br/>Official PyTorch Benchmarks"]
        MODEL_ZOO["Model Zoo<br/>Representative Workloads"]
        METRICS["Performance Metrics<br/>Latency/Throughput"]
    end
    
    subgraph "BladeDISC Integration"
        TORCH_BENCH_RUNNER["torch_bench_gpu.sh<br/>Benchmark Executor"]
        CONFIG_SETS["Configuration Sets<br/>tiny/partial/full"]
        BLADE_BACKEND["TorchBlade Backend<br/>optimize() Integration"]
    end
    
    subgraph "Execution Modes"
        TINY_MODE["Tiny Mode<br/>Quick Validation"]
        PARTIAL_MODE["Partial Mode<br/>Daily Testing"]
        FULL_MODE["Full Mode<br/>Weekly Comprehensive"]
    end
    
    subgraph "Result Processing"
        PERF_ANALYSIS["Performance Analysis<br/>Speedup Calculation"]
        REGRESSION_CHECK["Regression Detection<br/>RELATED_DIFF_PERCENT"]
        REPORT_GEN["Report Generation<br/>CI Integration"]
    end
    
    TB_SUITE --> MODEL_ZOO
    MODEL_ZOO --> METRICS
    
    TORCH_BENCH_RUNNER --> CONFIG_SETS
    CONFIG_SETS --> BLADE_BACKEND
    BLADE_BACKEND --> TB_SUITE
    
    CONFIG_SETS --> TINY_MODE
    CONFIG_SETS --> PARTIAL_MODE
    CONFIG_SETS --> FULL_MODE
    
    METRICS --> PERF_ANALYSIS
    PERF_ANALYSIS --> REGRESSION_CHECK
    REGRESSION_CHECK --> REPORT_GEN
```

Sources: [.github/workflows/torchbench.yml:23-38](), [pytorch_blade/benchmark/TorchBench/requirements_cuda.txt:1-9]()

### Benchmark Execution Modes

The TorchBench integration supports three execution modes with different scopes and scheduling:

| Mode | Schedule | Scope | Timeout | Environment Variable |
|------|----------|-------|---------|---------------------|
| Tiny | Manual dispatch | Quick validation | Default | `tiny` |
| Partial | Daily (11:30 PM UTC+8) | Subset of models | Default | `partial` |
| Full | Weekly Friday | Complete suite | 72 hours | `full` |

The benchmark execution uses the following command pattern:
```bash
bash ./pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh cuda {mode}
```

Where `{mode}` is one of `tiny`, `partial`, or `full`.

Sources: [.github/workflows/torchbench.yml:13-57]()

### Performance Regression Detection

The benchmarking system includes automated regression detection through the `RELATED_DIFF_PERCENT` environment variable, which sets acceptable performance variation thresholds. This enables continuous monitoring of performance characteristics across code changes.

Sources: [.github/workflows/torchbench.yml:22-37]()

## Continuous Integration Pipeline

The CI/CD pipeline orchestrates automated testing across multiple configurations, platforms, and hardware targets using GitHub Actions and Docker-based infrastructure.

### CI Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        SCHEDULE["Scheduled Jobs<br/>Cron-based Execution"]
        DISPATCH["Manual Dispatch<br/>workflow_dispatch"]
        PR_EVENT["Pull Request<br/>Code Validation"]
    end
    
    subgraph "Workflow Orchestration"
        REUSABLE["Reusable Workflow<br/>.github/workflows/reusable.yml"]
        TORCHBENCH_WF["TorchBench Workflow<br/>.github/workflows/torchbench.yml"]
        TEST_WF["Test Workflow<br/>CI Validation"]
    end
    
    subgraph "Execution Environment"
        DOCKER_IMG["Docker Images<br/>bladedisc/bladedisc:*"]
        GPU_BENCH["GPU Bench Device<br/>gpu-bench"]
        BUILD_MATRIX["Build Matrix<br/>Multi-configuration"]
    end
    
    subgraph "Test Execution"
        PYTORCH_TEST["PyTorch Blade Tests<br/>test_pytorch_blade.sh"]
        BENCHMARK_EXEC["Benchmark Execution<br/>TorchBench Integration"]
        DEPLOY_CHECK["Deployment Validation<br/>Docker Push"]
    end
    
    SCHEDULE --> TORCHBENCH_WF
    DISPATCH --> TORCHBENCH_WF
    PR_EVENT --> TEST_WF
    
    TORCHBENCH_WF --> REUSABLE
    TEST_WF --> REUSABLE
    
    REUSABLE --> DOCKER_IMG
    DOCKER_IMG --> GPU_BENCH
    GPU_BENCH --> BUILD_MATRIX
    
    BUILD_MATRIX --> PYTORCH_TEST
    BUILD_MATRIX --> BENCHMARK_EXEC
    BUILD_MATRIX --> DEPLOY_CHECK
```

Sources: [.github/workflows/torchbench.yml:5-57](), [scripts/ci/test_pytorch_blade.sh:14-82]()

### Docker-based Testing Infrastructure

The testing infrastructure leverages Docker containers for reproducible and isolated test environments. Key components include:

- **Base Images**: `bladedisc/bladedisc:latest-runtime-torch-pre-cu118` for CUDA environments
- **Specialized Containers**: Built using `docker/cronjobs/Dockerfile.torch.bench`
- **Hardware Access**: `--gpus all` flag for GPU testing
- **Administrative Privileges**: `--cap-add=SYS_ADMIN` for system-level testing

Sources: [.github/workflows/torchbench.yml:18-41](), [scripts/ci/deploy_docker.sh:25-63]()

### Build and Test Pipeline

The CI test pipeline follows this sequence:

1. **Environment Setup**: Virtual environment creation and dependency installation
2. **Build Process**: Bazel-based compilation with cache management
3. **Test Execution**: Unit tests and integration validation
4. **Artifact Generation**: Wheel file creation and deployment
5. **Performance Validation**: TorchBench execution and regression checking

```mermaid
graph LR
    subgraph "Build Pipeline"
        ENV_SETUP["virtualenv Creation<br/>Dependency Installation"]
        BAZEL_BUILD["Bazel Build<br/>pytorch_blade/"]
        WHEEL_GEN["Wheel Generation<br/>dist/torch_blade*.whl"]
    end
    
    subgraph "Test Pipeline"
        UNIT_TEST["Unit Test Execution<br/>pytest/unittest"]
        INTEGRATION["Integration Testing<br/>End-to-end Validation"]
        BENCHMARK["Benchmark Execution<br/>TorchBench Integration"]
    end
    
    subgraph "Deployment"
        ARTIFACT_STORE["Artifact Storage<br/>build/ Directory"]
        DOCKER_PUSH["Docker Push<br/>Registry Deployment"]
        RESULT_REPORT["Result Reporting<br/>CI Status"]
    end
    
    ENV_SETUP --> BAZEL_BUILD
    BAZEL_BUILD --> WHEEL_GEN
    WHEEL_GEN --> UNIT_TEST
    
    UNIT_TEST --> INTEGRATION
    INTEGRATION --> BENCHMARK
    
    BENCHMARK --> ARTIFACT_STORE
    ARTIFACT_STORE --> DOCKER_PUSH
    DOCKER_PUSH --> RESULT_REPORT
```

Sources: [scripts/ci/test_pytorch_blade.sh:47-82]()

## Cross-Platform Testing Support

The testing infrastructure supports multiple architectures and configurations through conditional logic and environment-specific optimizations:

### Architecture-Specific Testing

- **x86_64**: Standard testing with full feature support
- **AArch64**: Specialized configuration with protobuf version constraints
- **CUDA Variants**: Multiple CUDA version support (cu110, cu118)
- **TensorRT Integration**: Optional TensorRT static linking support

The build script handles architecture detection and applies appropriate configurations:

```bash
arch=`uname -p`
if [[ $arch == "aarch64" ]]; then
  python -m pip install protobuf==3.20.1
fi
```

Sources: [scripts/ci/test_pytorch_blade.sh:60-66]()

### Version Compatibility Testing

The system supports testing across multiple PyTorch versions through the `TORCH_BLADE_CI_BUILD_TORCH_VERSION` environment variable, with special handling for different version ranges:

- PyTorch 1.11.x - 1.13.x: Includes torch_quant testing
- PyTorch 2.0+: Dynamo backend testing
- NGC Containers: System-site-packages integration

Sources: [scripts/ci/test_pytorch_blade.sh:51-79]()

---

# Page: Unit Testing Framework

# Unit Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/pytorch_blade/compiler/jit/aten_custom_ops.cpp](pytorch_blade/pytorch_blade/compiler/jit/aten_custom_ops.cpp)
- [pytorch_blade/pytorch_blade/compiler/jit/fusion_test.cpp](pytorch_blade/pytorch_blade/compiler/jit/fusion_test.cpp)
- [pytorch_blade/pytorch_blade/compiler/jit/torch/op_registry.cpp](pytorch_blade/pytorch_blade/compiler/jit/torch/op_registry.cpp)
- [pytorch_blade/tests/disc/ops/test_activation.py](pytorch_blade/tests/disc/ops/test_activation.py)
- [pytorch_blade/tests/disc/ops/test_binary_ops.py](pytorch_blade/tests/disc/ops/test_binary_ops.py)
- [pytorch_blade/tests/disc/ops/test_bool_tensor.py](pytorch_blade/tests/disc/ops/test_bool_tensor.py)
- [pytorch_blade/tests/disc/ops/test_conv_ops.py](pytorch_blade/tests/disc/ops/test_conv_ops.py)
- [pytorch_blade/tests/disc/ops/test_factory_like.py](pytorch_blade/tests/disc/ops/test_factory_like.py)
- [pytorch_blade/tests/disc/ops/test_feature_group_conv.py](pytorch_blade/tests/disc/ops/test_feature_group_conv.py)
- [pytorch_blade/tests/disc/ops/test_shapes.py](pytorch_blade/tests/disc/ops/test_shapes.py)
- [pytorch_blade/tests/disc/ops/test_slices.py](pytorch_blade/tests/disc/ops/test_slices.py)
- [pytorch_blade/tests/disc/ops/test_unary_ops.py](pytorch_blade/tests/disc/ops/test_unary_ops.py)
- [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py)
- [pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py](pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py)
- [pytorch_blade/tests/disc/testing_base.py](pytorch_blade/tests/disc/testing_base.py)
- [pytorch_blade/tests/mhlo/extract.mlir](pytorch_blade/tests/mhlo/extract.mlir)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll)
- [pytorch_blade/tests/torch-disc-pdll/utils.cpp](pytorch_blade/tests/torch-disc-pdll/utils.cpp)
- [pytorch_blade/torch_blade/monkey_patch/__init__.py](pytorch_blade/torch_blade/monkey_patch/__init__.py)
- [pytorch_blade/torch_blade/monkey_patch/patch_utils.py](pytorch_blade/torch_blade/monkey_patch/patch_utils.py)
- [tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc](tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir](tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir)

</details>



The BladeDISC unit testing framework provides comprehensive test infrastructure for validating operations, transformations, optimizations, and end-to-end functionality across different hardware backends. This framework ensures correctness of the compilation pipeline, runtime behavior, and optimization patterns through automated testing.

For information about performance benchmarking and TorchBench integration, see [Performance Benchmarking](#7.2). For details about continuous integration pipelines, see [Continuous Integration](#7.3).

## Test Infrastructure Architecture

The testing framework is built around a hierarchical class structure that provides common functionality for different types of tests while allowing specialization for specific testing scenarios.

### Core Test Infrastructure

```mermaid
classDiagram
    class TestCase {
        +device: torch.device
        +setUp()
        +assertEqual()
        +assertTrue()
    }
    
    class DiscTestCase {
        +cvt_to_disc()
        +_test_cvt_to_disc()
        +_test_disc()
        +_gen_test_data()
        +_ScriptFunction2Module()
    }
    
    class DiscPdlTestCase {
        +device_pdll_dir: str
        +common_pdll_dir: str
        +_test_torchscipte_to_mhlo()
        +_test_e2e()
    }
    
    class CPUDiscPdlCase {
        +setUp()
    }
    
    class GPUDiscPdlCase {
        +setUp()
    }
    
    class DiscPdlQuantizationTestCase {
        +is_quantization_available: bool
        +setUp()
    }
    
    TestCase <|-- DiscTestCase
    DiscTestCase <|-- DiscPdlTestCase
    DiscPdlTestCase <|-- CPUDiscPdlCase
    DiscPdlTestCase <|-- GPUDiscPdlCase
    DiscPdlTestCase <|-- DiscPdlQuantizationTestCase
```

**Sources:** [pytorch_blade/tests/disc/testing_base.py:68-227]()

### Test Organization Structure

The testing framework organizes tests into logical categories based on functionality and testing scope:

```mermaid
graph TB
    subgraph "Unit Tests"
        A["Operation Tests<br/>test_activation.py<br/>test_binary_ops.py<br/>test_conv_ops.py"]
        B["Shape Tests<br/>test_shapes.py<br/>test_slices.py"]
        C["Type Tests<br/>test_unary_ops.py<br/>test_bool_tensor.py"]
    end
    
    subgraph "PDL Pattern Tests"
        D["TorchScript to MHLO<br/>test_torchscipt_to_mhlo/"]
        E["End-to-End Tests<br/>test_e2e/"]
        F["Quantization Tests<br/>test_quantization.py"]
    end
    
    subgraph "Specialized Tests"
        G["PDLL Utility Tests<br/>torch-disc-pdll/tests/"]
        H["Quantization E2E<br/>test_quantized_qkv_merge.py"]
        I["Feature Tests<br/>test_feature_group_conv.py"]
    end
    
    subgraph "Test Infrastructure"
        J["Testing Base<br/>testing_base.py"]
        K["PDLL Utils<br/>utils.cpp"]
        L["Skip Decorators<br/>skipIfNoDISC()"]
    end
    
    J --> A
    J --> B
    J --> C
    J --> D
    J --> E
    J --> F
    K --> G
    J --> H
    J --> I
```

**Sources:** [pytorch_blade/tests/disc/ops/](), [pytorch_blade/tests/disc/pdl/](), [pytorch_blade/tests/torch-disc-pdll/]()

## Base Test Classes

### DiscTestCase

The primary base class for DISC-related tests provides core functionality for converting PyTorch models to DISC and validating results:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `cvt_to_disc()` | Convert module to DISC representation | `nn_module`, `test_data`, `annotations` |
| `_test_cvt_to_disc()` | Test conversion with validation | `nn_module`, `test_data`, `rtol`, `atol` |
| `_test_disc()` | Test with generated data | `nn_module`, `annotation`, `test_data` |
| `_gen_test_data()` | Generate random test tensors | `annotation`, `random_seed`, `lower`, `upper` |

**Sources:** [pytorch_blade/tests/disc/testing_base.py:79-126]()

### Device-Specific Test Classes

The framework provides specialized base classes for different hardware targets:

```mermaid
graph LR
    A["DiscPdlTestCase"] --> B["CPUDiscPdlCase"]
    A --> C["GPUDiscPdlCase"]
    A --> D["DiscPdlQuantizationTestCase"]
    D --> E["CPUDiscPdlQuantizationTestCase"]
    D --> F["GPUDiscPdlQuantizationTestCase"]
```

Each class handles device-specific setup and skip conditions:

- **CPUDiscPdlCase**: Skips tests if device is not CPU
- **GPUDiscPdlCase**: Skips tests if device is not CUDA
- **DiscPdlQuantizationTestCase**: Verifies quantization support availability

**Sources:** [pytorch_blade/tests/disc/testing_base.py:201-227]()

## Test Utilities and Helpers

### Skip Decorators

The framework provides conditional test execution through skip decorators:

| Decorator | Condition | Purpose |
|-----------|-----------|---------|
| `skipIfNoDISC()` | `not is_available()` | Skip if DISC support not built |
| `skipIfOnYitian()` | Yitian CPU detected | Skip due to known SVE BF16 issues |
| `skipTorchLE(version)` | PyTorch version ≤ specified | Version compatibility |
| `skipTorchGE(version)` | PyTorch version ≥ specified | Version compatibility |
| `skipIfEnableTorchMlir()` | TorchMLIR enabled | Feature not supported |

**Sources:** [pytorch_blade/tests/disc/testing_base.py:28-65]()

### Test Data Generation

The framework provides utilities for generating test data with various shapes and types:

```python
def _gen_test_data(self, annotation, random_seed, lower=1, upper=10):
    # Generates tensors based on shape annotations
    # Supports dynamic shapes (-1 dimensions)
    # Handles different data types (float, int)
```

**Sources:** [pytorch_blade/tests/disc/testing_base.py:112-121]()

## PDL Pattern Testing Infrastructure

### PDLL Helper Functions

The framework includes C++ utilities for PDL pattern testing that provide constraint checking and rewrite operations:

```mermaid
graph TB
    subgraph "Constraint Functions"
        A["CheckTorchNone"]
        B["CheckTorchConstantInt"]
        C["CheckTorchConstantFloat"]
        D["CheckTorchTensorElemType"]
    end
    
    subgraph "Rewrite Functions"
        E["CreateTorchCustomCall"]
        F["ConvertTorchConstantIntToI64Attr"]
        G["GetTorchTensorType"]
        H["CreateTorchTransposeOp"]
    end
    
    subgraph "Pattern Testing"
        I["registerPredefinedHelperFunctions"]
        J["kDefaultHelperFunctionDeclarations"]
    end
    
    I --> A
    I --> B
    I --> C
    I --> D
    I --> E
    I --> F
    I --> G
    I --> H
    J --> I
```

**Sources:** [pytorch_blade/tests/torch-disc-pdll/utils.cpp:533-584]()

### PDL Test Methods

The `DiscPdlTestCase` class provides specialized methods for testing PDL patterns:

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `_test_torchscipte_to_mhlo()` | Test TorchScript to MHLO conversion | FileCheck validation, PDL file support |
| `_test_e2e()` | End-to-end pattern testing | Model optimization, accuracy validation |

**Sources:** [pytorch_blade/tests/disc/testing_base.py:152-191]()

## Operation-Specific Testing Patterns

### Activation Function Testing

The framework provides standardized patterns for testing activation functions:

```python
def _test_activation(self, nn_func=None, native_func=None, dims=[]):
    # Tests both nn.Module and functional variants
    # Supports dynamic and static shapes
    # Validates against reference implementation
```

**Sources:** [pytorch_blade/tests/disc/ops/test_activation.py:21-30]()

### Binary Operation Testing

Binary operations are tested with comprehensive type promotion and broadcasting validation:

```mermaid
graph LR
    A["Input Generation"] --> B["Type Promotion<br/>Check"]
    B --> C["Broadcasting<br/>Validation"]
    C --> D["Scalar Schema<br/>Testing"]
    D --> E["Result<br/>Comparison"]
```

**Sources:** [pytorch_blade/tests/disc/ops/test_binary_ops.py:45-84]()

## Quantization Testing Infrastructure

### Quantization Test Specialization

The framework provides specialized infrastructure for testing quantization patterns:

```mermaid
classDiagram
    class QuantizationTestCase {
        +test_s8s8s8_per_tensor()
        +test_s8s8s8s32_per_channel()
        +setup_fake_quantization()
    }
    
    class X86CPUQuantCase {
        +cpu_support_vnni()
        +setUp()
    }
    
    class AArch64CPUQuantCase {
        +check_arch_string()
        +setUp()
    }
    
    class GPUQuantCase {
        +support_cuda_version
        +setUp()
    }
    
    QuantizationTestCase <|-- X86CPUQuantCase
    QuantizationTestCase <|-- AArch64CPUQuantCase
    QuantizationTestCase <|-- GPUQuantCase
```

**Sources:** [pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py:31-55]()

### Quantization Pattern Validation

Quantization tests validate both TorchScript to MHLO conversion and end-to-end accuracy:

| Test Type | Validation Method | Key Checks |
|-----------|------------------|------------|
| TorchScript to MHLO | FileCheck patterns | Quantize/dequantize ops, custom calls |
| End-to-end | Numerical comparison | Accuracy within tolerance |
| Pattern matching | PDLL file application | Correct pattern transformation |

**Sources:** [pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py:72-102]()

## Test Execution Environment

### Environment Configuration

The framework supports environment-based test configuration:

```python
@contextlib.contextmanager
def set_env(**environ):
    # Temporarily modify environment variables
    # Used for PDL file paths and configuration
```

This enables tests to specify PDL files and include directories through environment variables like `DISC_TORCH_PDL_FILES` and `DISC_TORCH_PDLL_INCLUDE_DIRS`.

**Sources:** [pytorch_blade/tests/disc/testing_base.py:128-137]()

### Configuration Context Management

Tests use configuration contexts to control compilation behavior:

```python
cfg = Config.get_current_context_or_new()
cfg.optimization_pipeline = mlir.backend_name()
cfg.enable_int8 = enable_int8
with cfg:
    # Test execution with specific configuration
```

**Sources:** [pytorch_blade/tests/disc/testing_base.py:162-185]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/reusable.yml](.github/workflows/reusable.yml)
- [.github/workflows/torchbench.yml](.github/workflows/torchbench.yml)
- [.github/workflows/torchbench_cpu.yml](.github/workflows/torchbench_cpu.yml)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/compare_results_between_archs.py](pytorch_blade/benchmark/TorchBench/cpu-utils/compare_results_between_archs.py)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/full_models.txt](pytorch_blade/benchmark/TorchBench/cpu-utils/full_models.txt)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/generate_yaml_for_cpu.py](pytorch_blade/benchmark/TorchBench/cpu-utils/generate_yaml_for_cpu.py)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_profiling_results.py](pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_profiling_results.py)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_results.py](pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_results.py)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/partial_models.txt](pytorch_blade/benchmark/TorchBench/cpu-utils/partial_models.txt)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/requirements_aarch64_131.txt](pytorch_blade/benchmark/TorchBench/cpu-utils/requirements_aarch64_131.txt)
- [pytorch_blade/benchmark/TorchBench/cpu-utils/requirements_aarch64_200.txt](pytorch_blade/benchmark/TorchBench/cpu-utils/requirements_aarch64_200.txt)
- [pytorch_blade/benchmark/TorchBench/requirements_cuda.txt](pytorch_blade/benchmark/TorchBench/requirements_cuda.txt)
- [pytorch_blade/benchmark/TorchBench/torch_bench_cpu.sh](pytorch_blade/benchmark/TorchBench/torch_bench_cpu.sh)
- [pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh](pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh)
- [pytorch_blade/tests/disc/test_dynamo.py](pytorch_blade/tests/disc/test_dynamo.py)
- [pytorch_blade/torch_blade/__init__.py](pytorch_blade/torch_blade/__init__.py)
- [pytorch_blade/torch_blade/dynamo/__init__.py](pytorch_blade/torch_blade/dynamo/__init__.py)
- [pytorch_blade/torch_blade/dynamo/monkey_patch.py](pytorch_blade/torch_blade/dynamo/monkey_patch.py)
- [scripts/ci/auto_rebase.sh](scripts/ci/auto_rebase.sh)

</details>



This document covers BladeDISC's performance benchmarking infrastructure, which uses TorchBench to measure and track performance across different hardware platforms and optimization configurations. The benchmarking system provides automated CI/CD pipelines, cross-platform support, and comprehensive analysis tools for evaluating compilation performance.

For information about unit testing and functional validation, see [Unit Testing Framework](#7.1). For details about CI/CD infrastructure beyond benchmarking, see [Continuous Integration](#7.3).

## TorchBench Integration Overview

BladeDISC integrates with TorchBench, the official PyTorch benchmarking suite, to provide standardized performance measurements across a diverse set of deep learning models. The integration supports multiple optimization backends and provides comparative analysis against baseline PyTorch performance.

### Core Benchmarking Architecture

```mermaid
graph TB
    subgraph "TorchBench Integration"
        TB[TorchBench Repository<br/>pai-disc/torchbenchmark]
        MODELS[Model Suite<br/>43 Standard Models]
        CONFIG[YAML Configurations<br/>GPU/CPU Variants]
    end
    
    subgraph "BladeDISC Backends"
        EAGER[Eager Mode<br/>Baseline PyTorch]
        BLADE[DISC Backend<br/>torch_blade.optimize]
        DYNAMO[Dynamo DISC<br/>aot_disc compiler]
        TS[TorchScript<br/>JIT Compilation]
    end
    
    subgraph "Benchmark Execution"
        GPU_SCRIPT[torch_bench_gpu.sh<br/>CUDA Benchmarking]
        CPU_SCRIPT[torch_bench_cpu.sh<br/>Multi-arch CPU]
        RUNNER[run-config.py<br/>TorchBench Runner]
    end
    
    subgraph "Analysis Pipeline"
        RESULTS[CSV Results<br/>Latency/Speedup/Correctness]
        ANALYSIS[results_analysis.py<br/>Performance Comparison]
        PLOTS[Visualization<br/>Speedup Charts]
    end
    
    TB --> CONFIG
    MODELS --> RUNNER
    CONFIG --> RUNNER
    
    EAGER --> RUNNER
    BLADE --> RUNNER
    DYNAMO --> RUNNER
    TS --> RUNNER
    
    GPU_SCRIPT --> RUNNER
    CPU_SCRIPT --> RUNNER
    RUNNER --> RESULTS
    
    RESULTS --> ANALYSIS
    ANALYSIS --> PLOTS
```

**Sources:** [.github/workflows/torchbench.yml:1-58](), [pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh:1-96](), [pytorch_blade/benchmark/TorchBench/torch_bench_cpu.sh:1-128]()

### Backend Registration and Compilation

The benchmarking system evaluates multiple compilation backends through TorchBlade's optimization interface and PyTorch Dynamo integration:

```mermaid
graph LR
    subgraph "PyTorch Model"
        MODEL[Model Instance]
        INPUTS[Sample Inputs]
    end
    
    subgraph "Backend Options"
        EAGER_PATH[--backend eager<br/>Baseline PyTorch]
        BLADE_PATH[--backend blade<br/>torch_blade.optimize]
        DYNAMO_PATH[--torchdynamo blade_optimize_dynamo<br/>aot_disc backend]
        TS_PATH[--backend torchscript<br/>JIT Compilation]
    end
    
    subgraph "Compilation Process"
        DISC_OPT[torch_blade.optimize<br/>DISC Compilation]
        AOT_DISC[aot_disc compiler<br/>AOT Autograd + DISC]
        CONFIG[torch_blade.Config<br/>Optimization Settings]
    end
    
    MODEL --> EAGER_PATH
    MODEL --> BLADE_PATH
    MODEL --> DYNAMO_PATH
    MODEL --> TS_PATH
    
    BLADE_PATH --> DISC_OPT
    DYNAMO_PATH --> AOT_DISC
    
    CONFIG --> DISC_OPT
    CONFIG --> AOT_DISC
```

**Sources:** [pytorch_blade/torch_blade/dynamo/__init__.py:27-104](), [pytorch_blade/benchmark/TorchBench/cpu-utils/generate_yaml_for_cpu.py:16-32]()

## Automated CI/CD Benchmarking

### GPU Benchmarking Workflows

The GPU benchmarking system runs automated performance measurements on CUDA-enabled systems with different job configurations:

| Job Type | Schedule | Timeout | Model Set | Purpose |
|----------|----------|---------|-----------|---------|
| `TorchBenchCudaTiny` | Daily | 6h | Single model | Quick validation |
| `TorchBenchCudaPartial` | Daily | 6h | Partial models | Regular monitoring |
| `TorchBenchCudaFull` | Weekly | 72h | All models | Comprehensive analysis |

```mermaid
flowchart TD
    subgraph "GitHub Actions Trigger"
        CRON1[Daily Cron<br/>30 15 * * *]
        CRON2[Weekly Cron<br/>30 15 * * 5]
        MANUAL[workflow_dispatch<br/>Manual Trigger]
    end
    
    subgraph "Docker Environment"
        BASE[bladedisc/bladedisc:latest-runtime-torch-pre-cu118]
        BUILD[docker build<br/>Dockerfile.torch.bench]
        RUN[docker run<br/>--gpus all]
    end
    
    subgraph "Benchmark Execution"
        SCRIPT[torch_bench_gpu.sh]
        CONFIG[blade_cuda_tiny.yaml<br/>blade_cuda_partial.yaml<br/>blade_cuda_full.yaml]
        RESULTS[eval-cuda-fp32<br/>eval-cuda-fp16]
    end
    
    subgraph "Results Storage"
        OSS[OSS Storage<br/>bladedisc-ci bucket]
        TARBALL[compressed results<br/>.tar.gz format]
        ANALYSIS[results_analysis.py<br/>Performance comparison]
    end
    
    CRON1 --> BUILD
    CRON2 --> BUILD
    MANUAL --> BUILD
    
    BASE --> BUILD
    BUILD --> RUN
    RUN --> SCRIPT
    SCRIPT --> CONFIG
    CONFIG --> RESULTS
    
    RESULTS --> TARBALL
    TARBALL --> OSS
    RESULTS --> ANALYSIS
```

**Sources:** [.github/workflows/torchbench.yml:12-57](), [.github/workflows/reusable.yml:59-113]()

### CPU Multi-Architecture Support

The CPU benchmarking infrastructure supports multiple architectures with different optimization configurations:

| Architecture | Device | Base Image | Optimizations |
|--------------|--------|------------|---------------|
| `X86-intel` | g7-bench | torch-pre-cpu | Standard MKLDNN |
| `X86-amd` | g7a-bench | torch-pre-cpu | AMD optimizations |
| `AArch64-yitian` | yitian-bench | torch2.0.0-cpu-yitian | ACL + AMP support |
| `AArch64-g6r` | g6r-bench | torch2.0.0-cpu-aarch64 | Generic AArch64 |

**Sources:** [.github/workflows/torchbench_cpu.yml:13-116]()

## Benchmarking Scripts and Configuration

### GPU Benchmarking Implementation

The GPU benchmarking script `torch_bench_gpu.sh` orchestrates the complete benchmarking pipeline:

```mermaid
graph TD
    subgraph "Environment Setup"
        CACHE[Benchmark Repo Cache<br/>~/.cache/torchbenchmark]
        VENV[Python Virtual Environment<br/>System packages]
        DEPS[CUDA Dependencies<br/>requirements_cuda.txt]
    end
    
    subgraph "Benchmark Configuration"
        ENV_VARS[Environment Variables<br/>DISC_EXPERIMENTAL_SPECULATION_TLP_ENHANCE<br/>TORCH_BLADE_ENABLE_COMPILATION_CACHE]
        CONFIG_FILE[blade_cuda_tiny.yaml<br/>blade_cuda_partial.yaml<br/>blade_cuda_full.yaml]
        BACKENDS[Backend Selection<br/>eager/disc/dynamo-disc]
    end
    
    subgraph "Execution"
        RUNNER[run-config.py<br/>TorchBench Runner]
        FP32[eval-cuda-fp32<br/>Results Directory]
        FP16[eval-cuda-fp16<br/>Results Directory]
    end
    
    subgraph "Results Processing"
        CSV[summary.csv<br/>Performance Metrics]
        BASELINE[Baseline Comparison<br/>Previous Results]
        UPLOAD[OSS Upload<br/>Results Archive]
    end
    
    CACHE --> VENV
    VENV --> DEPS
    DEPS --> ENV_VARS
    ENV_VARS --> CONFIG_FILE
    CONFIG_FILE --> BACKENDS
    BACKENDS --> RUNNER
    
    RUNNER --> FP32
    RUNNER --> FP16
    FP32 --> CSV
    FP16 --> CSV
    CSV --> BASELINE
    BASELINE --> UPLOAD
```

**Sources:** [pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh:13-96]()

### CPU Multi-Threading Benchmarking

The CPU benchmarking system evaluates performance across different thread and core binding configurations:

```mermaid
graph TB
    subgraph "Thread Configurations"
        T1[1 Thread<br/>Single Core]
        T2[2 Threads<br/>2 Cores]
        T4[4 Threads<br/>4-8 Cores]
        T8[8 Threads<br/>8-16 Cores]
        T16[16 Threads<br/>16-32 Cores]
        T32[32 Threads<br/>32-64 Cores]
    end
    
    subgraph "Core Binding"
        TASKSET[taskset -c command<br/>CPU Affinity Control]
        OMP[OMP_NUM_THREADS<br/>OpenMP Configuration]
        BINDING[Core Range Specification<br/>0-1, 0-3, 0-7, etc.]
    end
    
    subgraph "Architecture Specific"
        INTEL[X86 Intel<br/>MKLDNN Optimizations]
        AMD[X86 AMD<br/>Custom Optimizations]
        YITIAN[AArch64 Yitian<br/>ACL + AMP Support]
        ARM[Generic AArch64<br/>Standard ARM]
    end
    
    subgraph "Results Organization"
        ARCH_DIR[Architecture.Job.Date.Version<br/>Results Directory]
        THREAD_DIR[threads_N_cores_X-Y<br/>Per-configuration Results]
        SUMMARY[Total_SLC.csv<br/>Aggregated Results]
    end
    
    T1 --> TASKSET
    T2 --> TASKSET
    T4 --> TASKSET
    T8 --> TASKSET
    T16 --> TASKSET
    T32 --> TASKSET
    
    TASKSET --> OMP
    OMP --> BINDING
    
    BINDING --> INTEL
    BINDING --> AMD
    BINDING --> YITIAN
    BINDING --> ARM
    
    INTEL --> ARCH_DIR
    AMD --> ARCH_DIR
    YITIAN --> ARCH_DIR
    ARM --> ARCH_DIR
    
    ARCH_DIR --> THREAD_DIR
    THREAD_DIR --> SUMMARY
```

**Sources:** [pytorch_blade/benchmark/TorchBench/torch_bench_cpu.sh:75-114](), [pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_results.py:101-114]()

## Performance Analysis and Metrics

### Results Analysis Pipeline

The benchmarking infrastructure includes comprehensive analysis tools for processing and comparing performance results:

```mermaid
graph LR
    subgraph "Raw Results"
        CSV_FILES[summary.csv files<br/>Per-configuration results]
        METRICS[Latency/Speedup/Correctness<br/>Per-model measurements]
    end
    
    subgraph "Analysis Tools"
        RESULTS_ANALYSIS[results_analysis.py<br/>GPU Results Processing]
        CPU_PARSER[parse_cpu_results.py<br/>CPU Results Processing]
        COMPARISON[compare_results_between_archs.py<br/>Cross-architecture Analysis]
    end
    
    subgraph "Visualization"
        SPEEDUP_PLOTS[Speedup Bar Charts<br/>Per-model Performance]
        STD_PLOTS[Standard Deviation<br/>Multi-run Analysis]
        RATIO_PLOTS[Architecture Ratios<br/>Relative Performance]
    end
    
    subgraph "Reporting"
        ISSUE_MD[ISSUE.md<br/>Performance Regression Reports]
        SUMMARY_TXT[result_summary.txt<br/>Categorized Results]
        BASELINE_COMPARISON[Baseline Drift Detection<br/>Historical Comparison]
    end
    
    CSV_FILES --> RESULTS_ANALYSIS
    CSV_FILES --> CPU_PARSER
    METRICS --> COMPARISON
    
    RESULTS_ANALYSIS --> SPEEDUP_PLOTS
    CPU_PARSER --> STD_PLOTS
    COMPARISON --> RATIO_PLOTS
    
    SPEEDUP_PLOTS --> ISSUE_MD
    STD_PLOTS --> SUMMARY_TXT
    RATIO_PLOTS --> BASELINE_COMPARISON
```

**Sources:** [pytorch_blade/benchmark/TorchBench/results_analysis.py:1-83](), [pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_results.py:1-314](), [pytorch_blade/benchmark/TorchBench/cpu-utils/compare_results_between_archs.py:1-328]()

### Performance Metrics and Categories

The analysis tools categorize performance improvements into specific ranges for systematic tracking:

| Speedup Range | Category | Significance |
|---------------|----------|--------------|
| `[5%, 20%)` | Modest improvement | Regular optimization gains |
| `[20%, 50%)` | Significant improvement | Notable performance boost |
| `[50%, 100%)` | Major improvement | Substantial optimization |
| `[100%, +∞)` | Exceptional improvement | Breakthrough performance |
| `(-∞, -5%)` | Performance regression | Requires investigation |
| `[-5%, +5%)` | Performance neutral | Within noise tolerance |

```mermaid
graph TB
    subgraph "Correctness Analysis"
        ALL_CORRECT[All Results Correct<br/>Standard Case]
        ALL_WRONG[All Results Wrong<br/>Compilation Issue]
        SOME_WRONG[Some Results Wrong<br/>Precision/Numerical Issues]
    end
    
    subgraph "Performance Categorization"
        EXCEPTIONAL[gt-1<br/>100%+ Speedup]
        MAJOR[0.5-1<br/>50-100% Speedup]
        SIGNIFICANT[0.2-0.5<br/>20-50% Speedup]
        MODEST[0.05-0.2<br/>5-20% Speedup]
        NEUTRAL[+-0.05<br/>±5% Neutral]
        REGRESSION[lt-negative0.05<br/>5%+ Regression]
    end
    
    subgraph "Reporting Actions"
        GITHUB_ISSUE[GitHub Issue Creation<br/>Performance Alerts]
        OSS_UPLOAD[Results Upload<br/>Historical Tracking]
        EMAIL_NOTIFICATION[Team Notification<br/>Critical Issues]
    end
    
    ALL_WRONG --> GITHUB_ISSUE
    SOME_WRONG --> GITHUB_ISSUE
    REGRESSION --> GITHUB_ISSUE
    
    EXCEPTIONAL --> OSS_UPLOAD
    MAJOR --> OSS_UPLOAD
    SIGNIFICANT --> OSS_UPLOAD
    
    GITHUB_ISSUE --> EMAIL_NOTIFICATION
```

**Sources:** [pytorch_blade/benchmark/TorchBench/cpu-utils/parse_cpu_results.py:193-229](), [pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh:84-89]()

## Configuration Management

### Dynamic Configuration Generation

The benchmarking system generates YAML configurations dynamically based on job type and target architecture:

```mermaid
graph TD
    subgraph "Job Types"
        TINY[Tiny Job<br/>Single Model Testing]
        PARTIAL[Partial Job<br/>Subset Model Testing]
        FULL[Full Job<br/>Complete Model Suite]
    end
    
    subgraph "Backend Configurations"
        MINI_BACKENDS[Mini Backends<br/>eager/disc/dynamo-disc]
        FULL_BACKENDS[Full Backends<br/>All optimization options]
    end
    
    subgraph "Generated YAML"
        DEVICE[device: cpu/cuda]
        TEST[test: eval/train]
        MODELS[models: model list]
        PRECISION[precision: fp32/fp16]
        ARGS[args: backend options]
    end
    
    subgraph "Model Lists"
        TINY_MODELS[tiny_models.txt<br/>Single Model]
        PARTIAL_MODELS[partial_models.txt<br/>43 Core Models]
        FULL_MODELS[full_models.txt<br/>Complete Suite]
    end
    
    TINY --> MINI_BACKENDS
    PARTIAL --> MINI_BACKENDS
    FULL --> FULL_BACKENDS
    
    MINI_BACKENDS --> DEVICE
    FULL_BACKENDS --> DEVICE
    
    DEVICE --> TEST
    TEST --> MODELS
    MODELS --> PRECISION
    PRECISION --> ARGS
    
    TINY_MODELS --> MODELS
    PARTIAL_MODELS --> MODELS
    FULL_MODELS --> MODELS
```

**Sources:** [pytorch_blade/benchmark/TorchBench/cpu-utils/generate_yaml_for_cpu.py:36-54](), [pytorch_blade/benchmark/TorchBench/cpu-utils/full_models.txt:1-43](), [pytorch_blade/benchmark/TorchBench/cpu-utils/partial_models.txt:1-43]()

### Environment Variable Configuration

Key environment variables control compilation behavior and benchmarking parameters:

| Variable | Purpose | Default | Impact |
|----------|---------|---------|---------|
| `TORCH_BLADE_ENABLE_COMPILATION_CACHE` | Enable compilation caching | `true` | Reduces compilation time |
| `DISC_EXPERIMENTAL_SPECULATION_TLP_ENHANCE` | Thread-level parallelism | `true` | GPU optimization |
| `DISC_CPU_ENABLE_WEIGHT_PRE_PACKING` | Weight preprocessing | `1` | CPU optimization |
| `DISC_ACL_HWCAP2` | AArch64 ACL capabilities | `29695` | Yitian-specific |
| `TORCHBENCH_ATOL` | Absolute tolerance | `1e-2/1e-3` | Correctness threshold |
| `TORCHBENCH_RTOL` | Relative tolerance | `1e-2/1e-3` | Correctness threshold |

**Sources:** [pytorch_blade/benchmark/TorchBench/torch_bench_gpu.sh:48-51](), [pytorch_blade/benchmark/TorchBench/torch_bench_cpu.sh:91-99]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/resuable_cpu_build.yml](.github/workflows/resuable_cpu_build.yml)
- [.github/workflows/resuable_gpu_build.yml](.github/workflows/resuable_gpu_build.yml)
- [scripts/ci/deploy_docker.sh](scripts/ci/deploy_docker.sh)
- [scripts/ci/test_pytorch_blade.sh](scripts/ci/test_pytorch_blade.sh)

</details>



## Purpose and Scope

This document describes BladeDISC's continuous integration (CI) system, which automates building, testing, and deployment across multiple hardware configurations and frameworks. The CI system uses GitHub Actions with Docker-based builds to ensure consistent environments across CPU and GPU targets, supporting both PyTorch Blade and TensorFlow integration workflows.

For information about the unit testing framework itself, see [Unit Testing Framework](#7.1). For performance benchmarking tools, see [Performance Benchmarking](#7.2).

## GitHub Actions Workflow Architecture

BladeDISC uses a reusable workflow architecture in GitHub Actions to handle different hardware configurations and build variants. The system provides separate workflows for CPU and GPU builds with configurable parameters.

### Workflow Structure

```mermaid
graph TB
    subgraph "GitHub Actions Workflows"
        CPU_WF["resuable_cpu_build.yml<br/>CPU Workflow"]
        GPU_WF["resuable_gpu_build.yml<br/>CUDA Workflow"]
        MAIN_WF["Main Workflows<br/>(trigger reusable)"]
    end
    
    subgraph "Build Stages"
        CHECKOUT["actions/checkout@v2.4.0<br/>Source Checkout"]
        PRECOMMIT["pre-commit<br/>Code Quality Checks"]
        DOCKER_BUILD["Docker Build<br/>disc-dev-{target}"]
        BUILD_TEST["Build And Test<br/>Container Execution"]
        DEPLOY["Deploy Docker Image<br/>Registry Push"]
    end
    
    subgraph "Target Configurations"
        CPU_TARGET["disc-dev-cpu<br/>CPU Target"]
        CUDA_TARGET["disc-dev-cuda<br/>GPU Target"]
        BASE_IMAGES["Base Images<br/>nvidia/cuda:11.3.1-cudnn8-devel-ubuntu20.04"]
    end
    
    MAIN_WF --> CPU_WF
    MAIN_WF --> GPU_WF
    
    CPU_WF --> CHECKOUT
    GPU_WF --> CHECKOUT
    CHECKOUT --> PRECOMMIT
    PRECOMMIT --> DOCKER_BUILD
    DOCKER_BUILD --> BUILD_TEST
    BUILD_TEST --> DEPLOY
    
    DOCKER_BUILD --> CPU_TARGET
    DOCKER_BUILD --> CUDA_TARGET
    DOCKER_BUILD --> BASE_IMAGES
```

The workflows accept configurable inputs including `extra_envs`, `extra_build_args`, `exec_command`, and `deploy_command` parameters, allowing flexible customization for different build scenarios.

**Sources:** [.github/workflows/resuable_cpu_build.yml:1-107](), [.github/workflows/resuable_gpu_build.yml:1-135]()

### Conditional Execution Logic

The CI system implements different execution paths based on trigger events:

| Event Type | Execution Mode | Additional Features |
|------------|----------------|-------------------|
| `pull_request` | Build And Test | Basic validation |
| `schedule` | Build, Test And Examples | Extended testing with examples |
| `workflow_dispatch` | Build, Test And Examples | Manual trigger with full suite |

The GPU workflow includes additional TensorFlow Blade testing when `tf_blade_command` is specified, executed in a separate step.

**Sources:** [.github/workflows/resuable_cpu_build.yml:64-89](), [.github/workflows/resuable_gpu_build.yml:74-114]()

## Docker Build System

The CI system relies heavily on Docker containers to provide consistent build environments across different hardware configurations and operating systems.

### Container Architecture

```mermaid
graph LR
    subgraph "Base Images"
        NVIDIA_BASE["nvidia/cuda:11.3.1-cudnn8-devel-ubuntu20.04<br/>Default GPU Base"]
        CUSTOM_BASE["Custom Base Images<br/>develop_base_image parameter"]
    end
    
    subgraph "Development Containers"
        DISC_DEV_CPU["disc-dev-cpu<br/>CPU Development"]
        DISC_DEV_CUDA["disc-dev-{cuda_version}<br/>GPU Development"]
    end
    
    subgraph "Runtime Containers"
        RUNTIME_CPU["Runtime CPU<br/>Deployment Ready"]
        RUNTIME_GPU["Runtime GPU<br/>Deployment Ready"]
    end
    
    subgraph "Build Process"
        DOCKERFILE["docker/dev/Dockerfile<br/>Multi-stage Build"]
        BUILD_ARGS["Build Arguments<br/>BASEIMAGE, DEVICE"]
    end
    
    NVIDIA_BASE --> DOCKERFILE
    CUSTOM_BASE --> DOCKERFILE
    DOCKERFILE --> DISC_DEV_CPU
    DOCKERFILE --> DISC_DEV_CUDA
    
    DISC_DEV_CPU --> RUNTIME_CPU
    DISC_DEV_CUDA --> RUNTIME_GPU
    
    BUILD_ARGS --> DOCKERFILE
```

The build process uses Docker with volume mounts for caching (`$HOME/.cache`) and user/group mapping to maintain proper permissions in containerized builds.

**Sources:** [.github/workflows/resuable_cpu_build.yml:52-75](), [.github/workflows/resuable_gpu_build.yml:63-86]()

## Testing Pipeline

The CI testing pipeline orchestrates PyTorch Blade builds and tests through specialized scripts that manage environment setup, dependency installation, and test execution.

### PyTorch Blade Testing Workflow

```mermaid
flowchart TD
    subgraph "Environment Setup"
        ENV_VARS["Environment Variables<br/>CUDA_HOME, TF_CUDA_HOME, CUDACXX"]
        CACHE_MGMT["delete_disk_caches()<br/>Cleanup old build caches"]
        VENV_SETUP["virtualenv setup<br/>Isolated Python environment"]
    end
    
    subgraph "Build Process" 
        BAZEL_CLEAN["bazel clean --expunge<br/>tao_compiler cleanup"]
        PYTORCH_BUILD["build_pytorch_blade.sh<br/>Main build script"]
        WHEEL_COLLECTION["torch_blade*.whl<br/>Artifact collection"]
    end
    
    subgraph "Conditional Testing"
        VERSION_CHECK["TORCH_BLADE_CI_BUILD_TORCH_VERSION<br/>Version detection"]
        QUANT_TEST["torch_quant test.sh<br/>Quantization testing"]
        QUANT_WHEEL["torch_quant*.whl<br/>Quantization artifacts"]
    end
    
    subgraph "Dependency Management"
        PIP_INSTALL["pip install -U pip<br/>Package manager update"]
        ONNX_INSTALL["onnx==1.11.0<br/>Specific version workaround"]
        ARCH_SPECIFIC["protobuf==3.20.1<br/>aarch64 compatibility"]
    end
    
    ENV_VARS --> CACHE_MGMT
    CACHE_MGMT --> VENV_SETUP
    VENV_SETUP --> PIP_INSTALL
    PIP_INSTALL --> ONNX_INSTALL
    ONNX_INSTALL --> ARCH_SPECIFIC
    ARCH_SPECIFIC --> BAZEL_CLEAN
    BAZEL_CLEAN --> PYTORCH_BUILD
    PYTORCH_BUILD --> WHEEL_COLLECTION
    WHEEL_COLLECTION --> VERSION_CHECK
    VERSION_CHECK --> QUANT_TEST
    QUANT_TEST --> QUANT_WHEEL
```

The testing script implements architecture-specific workarounds, including protobuf version pinning for aarch64 platforms and ONNX installation fixes.

**Sources:** [scripts/ci/test_pytorch_blade.sh:1-82]()

### Environment Configuration

The test environment setup includes comprehensive CUDA configuration:

- `CUDA_HOME` and `TF_CUDA_HOME` path management
- `CUDACXX` compiler configuration 
- `LD_LIBRARY_PATH` and `LIBRARY_PATH` library linking
- `TF_REMOTE_CACHE` build caching
- `TORCH_BLADE_BUILD_TENSORRT_STATIC` TensorRT integration control

**Sources:** [scripts/ci/test_pytorch_blade.sh:17-26]()

## Deployment and Docker Registry Management

The CI system includes automated Docker image deployment to multiple registries through the `deploy_docker.sh` script, supporting both development and runtime image distribution.

### Registry Deployment Architecture

```mermaid
graph TB
    subgraph "Docker Registries"
        ALIYUN["Aliyun Registry<br/>registry.cn-shanghai.aliyuncs.com/bladedisc"]
        OFFICIAL["Official Registry<br/>bladedisc/*"]
    end
    
    subgraph "Image Types"
        DEV_IMG["Development Images<br/>LOCAL_DEV_DOCKER → REMOTE_DEV_DOCKER"]
        RUNTIME_IMG["Runtime Images<br/>REMOTE_RUNTIME_DOCKER"]
    end
    
    subgraph "Deployment Functions"
        DOCKER_LOGIN["docker_login()<br/>Authentication"]
        PUSH_IMAGE["push_image()<br/>Tag and Push"]
        PUSH_DEV["push_dev_image()<br/>Development workflow"]
        PUSH_DEPLOY["push_deploy_image()<br/>Runtime workflow"]
    end
    
    subgraph "Authentication"
        ALIYUN_CREDS["ALIYUN_DOCKER_USERNAME<br/>ALIYUN_DOCKER_PASSWORD"]
        DOCKER_CREDS["DOCKER_USERNAME<br/>DOCKER_PASSWORD"]
    end
    
    DEV_IMG --> PUSH_DEV
    RUNTIME_IMG --> PUSH_DEPLOY
    PUSH_DEV --> PUSH_IMAGE
    PUSH_DEPLOY --> PUSH_IMAGE
    
    PUSH_IMAGE --> DOCKER_LOGIN
    DOCKER_LOGIN --> ALIYUN_CREDS
    DOCKER_LOGIN --> DOCKER_CREDS
    
    PUSH_IMAGE --> ALIYUN
    PUSH_IMAGE --> OFFICIAL
```

The deployment system supports conditional deployment based on GitHub event types, with full deployment occurring only on `schedule` and `workflow_dispatch` events.

**Sources:** [scripts/ci/deploy_docker.sh:1-63](), [.github/workflows/resuable_cpu_build.yml:91-106](), [.github/workflows/resuable_gpu_build.yml:116-134]()

### Image Tagging Strategy

The `push_image()` function implements a dual-registry tagging strategy:

```
local_tag → aliyun_tag (registry.cn-shanghai.aliyuncs.com/bladedisc/${remote_tag})
local_tag → official_tag (bladedisc/${remote_tag})
```

This ensures image availability across different geographic regions and registry preferences.

**Sources:** [scripts/ci/deploy_docker.sh:25-36]()

## Build Configuration and Environment Setup

The CI system implements comprehensive environment configuration to support multiple hardware targets and build variants.

### Build Matrix Configuration

| Configuration | CPU Workflow | GPU Workflow |
|---------------|-------------|--------------|
| **Runner Tags** | `cpu` | `gpu-a10` |
| **Base Images** | `nvidia/cuda:11.3.1-cudnn8-devel-ubuntu20.04` | `nvidia/cuda:11.3.1-cudnn8-devel-ubuntu20.04` |
| **Docker Command** | `docker run` | `nvidia-docker run` |
| **Extra Features** | N/A | Pre-commit checks, TensorRT support |

The workflows support parameterized configuration through inputs like `extra_build_args`, `extra_envs`, and hardware-specific base images.

### Cache Management

The CI system implements intelligent cache management through:

- **Disk Cache Cleanup**: Automated deletion of build caches older than 10 days
- **Bazel Cache**: Remote caching through `TF_REMOTE_CACHE` environment variable  
- **Docker Layer Caching**: Volume mounting of `$HOME/.cache` for persistent storage
- **Proxy Configuration**: Support for proxy settings through `~/.cache/proxy_config`

**Sources:** [scripts/ci/test_pytorch_blade.sh:28-45](), [.github/workflows/resuable_cpu_build.yml:67-75](), [.github/workflows/resuable_gpu_build.yml:78-86]()

The CI system ensures reproducible builds across different environments while optimizing build times through strategic caching and incremental compilation strategies.

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir](tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir)
- [tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc](tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc)
- [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc](tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/BUILD](tao_compiler/mlir/disc/tools/disc-transform/BUILD)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtDialect.h](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtDialect.h)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.cc](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.h](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.h)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.td](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.td)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/tests/ops.mlir](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/tests/ops.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc](tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.cc](tao_compiler/mlir/disc/tools/disc-transform/utils.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.h](tao_compiler/mlir/disc/tools/disc-transform/utils.h)
- [tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc](tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_propagate.cc](tao_compiler/mlir/disc/transforms/disc_shape_propagate.cc)
- [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc](tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc)
- [tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc](tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-shape-propagate.mlir](tao_compiler/mlir/disc/transforms/tests/disc-shape-propagate.mlir)

</details>



This document covers the development utilities and debugging tools provided by BladeDISC for compiler engineers and developers working on deep learning model optimization. These tools facilitate MLIR transformation development, debugging compilation pipelines, and performance analysis.

For information about the core compilation pipeline, see [Core Compiler (DISC)](#2). For details about testing infrastructure, see [Testing and Benchmarking](#7).

## DISC Optimization Tool (disc-opt)

The primary development tool in BladeDISC is `disc-opt`, an MLIR optimization utility that extends the standard `mlir-opt` tool with BladeDISC-specific dialects, passes, and transform operations.

### Tool Architecture

```mermaid
graph TB
    CLI["disc-opt CLI"] --> Registry["Dialect Registry"]
    Registry --> MLIR_Dialects["Standard MLIR Dialects"]
    Registry --> DISC_Dialects["BladeDISC Dialects"]
    Registry --> Transform_Dialects["Transform Dialects"]
    
    DISC_Dialects --> RAL["disc_ral::RalDialect"]
    DISC_Dialects --> Shape["disc_shape::DISCShapeDialect"] 
    DISC_Dialects --> LinalgExt["disc_linalg_ext::DISCLinalgExtDialect"]
    DISC_Dialects --> HloDisc["mhlo_disc::MhloDiscDialect"]
    
    Transform_Dialects --> IREE_Transform["IREE LinalgExt Transform"]
    Transform_Dialects --> DISC_Transform["DISC Transform Extensions"]
    
    CLI --> Passes["Pass Registration"]
    Passes --> DISC_Passes["registerAllDiscPasses()"]
    Passes --> Transform_Passes["registerAllDiscTransformPasses()"]
    Passes --> MHLO_Passes["registerAllMhloPasses()"]
```

**DISC-opt Tool Registration**

The main entry point registers all necessary dialects and passes:

Sources: [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc:43-79]()

### Key Capabilities

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Transform Dialect Support** | Custom transform operations for optimization | `registerTransformDialectCommonExtension()` |
| **DISC-specific Passes** | Specialized optimization passes | `registerAllDiscPasses()` |
| **Multi-backend Support** | GPU/CPU optimization pipelines | Conditional pass registration |
| **Debug Integration** | Extensive debugging and profiling hooks | Built-in MLIR debugging facilities |

### Usage Patterns

```bash
# Basic optimization with DISC passes
disc-opt --disc-shape-propagate input.mlir

# Transform dialect interpretation
disc-opt --disc-transform-dialect-interpreter input.mlir

# Custom transform schedule application
disc-opt --disc-transform-dialect-interpreter=schedule.mlir input.mlir
```

Sources: [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc:43-79]()

## Transform Dialect Infrastructure

BladeDISC provides an extensive transform dialect infrastructure for expressing optimization schedules and code generation strategies.

### Transform Operations Hierarchy

```mermaid
graph TB
    Transform_Base["TransformOpInterface"] --> DISC_Ops["DISC Transform Ops"]
    Transform_Base --> IREE_Ops["IREE Transform Ops"]
    
    DISC_Ops --> Bufferization["DISCBufferizeOp"]
    DISC_Ops --> Patterns["ApplyPatternsOp"] 
    DISC_Ops --> Fusion["LinalgFuseProducersOp"]
    DISC_Ops --> Vectorization["DecomposeVectorsOp"]
    DISC_Ops --> GPU_Ops["GPU Transform Ops"]
    
    GPU_Ops --> Mapping["DISCForallToGPUCTAsOp"]
    GPU_Ops --> Memory["DISCLowerGmemToSmemOp"]
    GPU_Ops --> Pipeline["GPU Pipeline Ops"]
    
    Bufferization --> Options["BufferizationOptions"]
    Options --> CPU_Config["CPU Configuration"]
    Options --> GPU_Config["GPU Configuration"]
```

**Transform Operation Registration**

The transform dialect extensions are registered through a centralized system:

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc:68-73]()

### Core Transform Operations

| Operation | Purpose | Key Parameters |
|-----------|---------|----------------|
| `DISCBufferizeOp` | Tensor to memref conversion | `target_gpu` flag |
| `ApplyPatternsOp` | Pattern-based rewrites | `canonicalization` option |
| `LinalgFuseProducersOp` | Producer-consumer fusion | `producers` list |
| `DecomposeVectorsOp` | Vector operation decomposition | `vector_size` parameter |

### Transform Schedule Files

Transform schedules are defined in separate `.mlir` files using the transform dialect syntax:

```mlir
transform.sequence failures(propagate) {
^bb0(%arg0: !transform.any_op):
  %0 = transform.structured.match attributes {disc.transform.name = "matmul"} in %arg0
  %1 = transform.disc.bufferize %arg0 : (!transform.any_op) -> !transform.any_op
  transform.disc.apply_patterns %1 {canonicalization}
}
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td:31-62](), [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir:1-7]()

### Transform Interpreter

The transform dialect interpreter applies transformation schedules to MLIR modules:

```mermaid
graph LR
    Input["Input MLIR Module"] --> Interpreter["DiscTransformDialectInterpreterPass"]
    Schedule["Transform Schedule"] --> Interpreter
    Interpreter --> Validation["Transform Validation"]
    Validation --> Output["Transformed Module"]
    
    Interpreter --> FileMode["File-based Schedule"]
    Interpreter --> EmbeddedMode["Embedded Schedule"]
```

**Interpreter Implementation**

Sources: [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:125-167]()

## Development Utilities

BladeDISC provides several utility classes and functions to support development workflows.

### Transform Name Assignment

The `TransformNameAssigner` class provides unique naming for operations in transform schedules:

```mermaid
graph TB
    Ops["Operation List"] --> Assigner["TransformNameAssigner"]
    Assigner --> Counter["nameCounterMap_"]
    Assigner --> Names["nameMap_"]
    
    Counter --> UniqueNames["Unique Operation Names"]
    Names --> OpMapping["Operation → Name Mapping"]
    
    UniqueNames --> Transform["Transform Scheduling"]
    OpMapping --> Debugging["Debug Information"]
```

**Key Methods:**
- `nameNewOperation(Operation* op)` - Assigns unique names
- `getNameMap()` - Returns operation-to-name mapping

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.h:32-49](), [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:29-47]()

### Linalg Copy Operations

Utility for creating vectorizable copy operations:

```cpp
Operation* createLinalgCopyOp(OpBuilder& b, Location loc, 
                              Value from, Value to,
                              ArrayRef<NamedAttribute> attributes = {})
```

This function creates `linalg::GenericOp` versions of copies that can be further tiled, vectorized, or lowered to loops.

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:53-77]()

### Transform Module Parsing

For loading external transform schedules:

```cpp
LogicalResult parseTransformModuleFromFile(
    MLIRContext* context, 
    llvm::StringRef transformFileName,
    OwningOpRef<ModuleOp>& transformModule)
```

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:80-97]()

## Debugging and Profiling

### Debug Configuration

BladeDISC integrates with MLIR's debugging infrastructure and provides additional debugging capabilities:

```mermaid
graph TB
    Debug_Config["Debug Configuration"] --> LLVM_Debug["LLVM Debug Infrastructure"]
    Debug_Config --> Transform_Debug["Transform Debugging"]
    Debug_Config --> Pass_Debug["Pass-level Debugging"]
    
    Transform_Debug --> Schedule_Validation["Schedule Validation"]
    Transform_Debug --> Operation_Tracking["Operation Tracking"]
    
    Pass_Debug --> IR_Dumping["IR Dumping"]
    Pass_Debug --> Timing["Pass Timing"]
    
    LLVM_Debug --> Debug_Types["DEBUG_TYPE Macros"]
    Debug_Types --> disc_transform_utils["disc-transform-utils"]
    Debug_Types --> disc_transform_interpreter["disc-transform-dialect-interpreter"]
```

**Debug Type Registration**

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:22](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:50]()

### Test Infrastructure Integration

The development tools integrate with BladeDISC's testing infrastructure:

- **Transform dialect tests** - Validate transform operations
- **Schedule validation tests** - Verify optimization schedules
- **End-to-end integration tests** - Complete compilation pipelines

Sources: [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir:1-15](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir:1-21]()

### GPU Memory Analysis

Specialized utilities for GPU development:

```cpp
bool hasSharedMemoryAddressSpace(MemRefType memrefType)
```

This function identifies shared memory allocations for GPU optimization analysis.

Sources: [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:99-104]()

The development tools in BladeDISC provide a comprehensive environment for compiler development, from high-level optimization scheduling through detailed debugging and profiling capabilities.

---

# Page: DISC Optimization Tools

# DISC Optimization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir](tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir)
- [tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc](tao_compiler/mlir/disc/tests/disc-transform/default_schedule_matmul.cc)
- [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc](tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/BUILD](tao_compiler/mlir/disc/tools/disc-transform/BUILD)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtDialect.h](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtDialect.h)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.cc](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.h](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.h)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.td](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/LinalgExtOps.td)
- [tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/tests/ops.mlir](tao_compiler/mlir/disc/tools/disc-transform/LinalgExt/tests/ops.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/GPUPipeline.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/OptimizeShareMemory.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h)
- [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td](tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir](tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/vectorize-conditional-generic.mlir)
- [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc](tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.cc](tao_compiler/mlir/disc/tools/disc-transform/utils.cc)
- [tao_compiler/mlir/disc/tools/disc-transform/utils.h](tao_compiler/mlir/disc/tools/disc-transform/utils.h)
- [tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc](tao_compiler/mlir/disc/transforms/disc_lower_gpu_ops_to_nvvm_ops.cc)
- [tao_compiler/mlir/disc/transforms/disc_shape_propagate.cc](tao_compiler/mlir/disc/transforms/disc_shape_propagate.cc)
- [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc](tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc)
- [tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc](tao_compiler/mlir/disc/transforms/revise_kernel_outlining.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-shape-propagate.mlir](tao_compiler/mlir/disc/transforms/tests/disc-shape-propagate.mlir)

</details>



This document covers the optimization tools and infrastructure provided by BladeDISC for developing, testing, and applying MLIR-based optimization passes. These tools enable developers to write, debug, and deploy optimization schedules for deep learning workloads.

For information about the broader compilation pipeline, see [Core Compiler (DISC)](#2). For runtime execution, see [Runtime System](#5).

## Tool Architecture

BladeDISC provides several command-line tools and utilities for optimization development:

```mermaid
graph TB
    subgraph "Command Line Tools"
        DISC_OPT["disc-opt<br/>Main Optimization Driver"]
        DISC_TRANSFORM["disc-transform<br/>Transform Schedule Tools"]
    end
    
    subgraph "Transform Dialect Extensions"
        TRANSFORM_OPS["TransformOpsExt<br/>Custom Transform Operations"]
        INTERPRETER["TransformDialectInterpreter<br/>Schedule Execution Engine"]
        SCHEDULE_FACTORY["ScheduleFactory<br/>Pattern-based Schedule Assignment"]
    end
    
    subgraph "Development Utilities"
        UTILS["Transform Utils<br/>Helper Functions"]
        NAME_ASSIGNER["TransformNameAssigner<br/>Operation Naming"]
        PATTERN_MATCHER["Pattern Matching<br/>Target Selection"]
    end
    
    subgraph "MLIR Infrastructure"
        MLIR_OPT["mlir-opt compatibility"]
        PASS_MANAGER["Pass Manager Integration"]
        DIALECT_REGISTRY["Dialect Registration"]
    end
    
    DISC_OPT --> TRANSFORM_OPS
    DISC_OPT --> MLIR_OPT
    DISC_TRANSFORM --> INTERPRETER
    TRANSFORM_OPS --> SCHEDULE_FACTORY
    INTERPRETER --> UTILS
    UTILS --> NAME_ASSIGNER
    SCHEDULE_FACTORY --> PATTERN_MATCHER
    
    MLIR_OPT --> PASS_MANAGER
    PASS_MANAGER --> DIALECT_REGISTRY
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc:1-80](), [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.h:1-56](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:1-201]()

## disc-opt: Main Optimization Tool

The `disc-opt` tool serves as the primary command-line interface for running DISC optimization passes. It extends MLIR's `mlir-opt` with DISC-specific dialects and passes.

### Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Dialect Registration** | Registers all DISC dialects and MLIR dialects | [disc-opt.cc:51-68]() |
| **Pass Registration** | Includes all DISC and MLIR optimization passes | [disc-opt.cc:44-49]() |
| **Transform Extensions** | Supports custom transform dialect operations | [disc-opt.cc:53-76]() |
| **Testing Integration** | Compatible with DISC testing infrastructure | [disc-opt.cc:77-79]() |

### Registered Components

```mermaid
graph TB
    subgraph "DISC Dialects"
        RAL_DIALECT["RalDialect<br/>Runtime Abstraction"]
        DISC_SHAPE["DISCShapeDialect<br/>Shape Operations"]
        DISC_LINALG_EXT["DISCLinalgExtDialect<br/>Extended Linalg Operations"]
        MHLO_DISC["MhloDiscDialect<br/>DISC HLO Extensions"]
        LMHLO_DISC["LmhloDiscDialect<br/>DISC LHLO Extensions"]
    end
    
    subgraph "Transform Infrastructure"
        TRANSFORM_DIALECT["TransformDialect<br/>Core Transform Operations"]
        IREE_EXTENSIONS["IREE Extensions<br/>LinalgExt + LinalgTransform"]
        DISC_EXTENSIONS["DISC Extensions<br/>Custom Transform Ops"]
    end
    
    subgraph "Standard MLIR Dialects"
        BUILTIN["Builtin Dialects<br/>Core MLIR"]
        LINALG["LinalgDialect<br/>Structured Operations"]
        TENSOR["TensorDialect<br/>Tensor Operations"]
    end
    
    RAL_DIALECT --> TRANSFORM_DIALECT
    DISC_LINALG_EXT --> IREE_EXTENSIONS
    DISC_EXTENSIONS --> DISC_LINALG_EXT
    TRANSFORM_DIALECT --> LINALG
    LINALG --> BUILTIN
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-opt/disc-opt.cc:51-76]()

## Transform Dialect Operations

The transform dialect provides declarative optimization scheduling through custom operations. DISC extends the base transform dialect with domain-specific operations.

### Core Transform Operations

```mermaid
graph TB
    subgraph "Bufferization Operations"
        DISC_BUFFERIZE["DISCBufferizeOp<br/>Tensor to MemRef Conversion"]
        APPLY_PATTERNS["ApplyPatternsOp<br/>Pattern Application"]
    end
    
    subgraph "Tiling and Fusion"
        TILE_TO_FORALL["TileToForallOp<br/>Parallel Tiling"]
        FUSE_PRODUCERS["LinalgFuseProducersOp<br/>Producer Fusion"]
        FUSE_INTO_CONTAINING["DISCFuseIntoContainingOp<br/>Container Fusion"]
        CACHE_READ["CacheReadOp<br/>Cache Optimization"]
    end
    
    subgraph "Vectorization"
        VECTORIZE["VectorizeOp<br/>Vector Operation Generation"]
        DECOMPOSE_VECTORS["DecomposeVectorsOp<br/>Vector Decomposition"]
        LOWER_VECTORS["DISCLowerVectorsOp<br/>Vector Lowering"]
    end
    
    subgraph "GPU Optimizations"
        FORALL_TO_GPU["DISCForallToGPUCTAsOp<br/>GPU Block Mapping"]
        VECTOR_TO_MMA["DISCVectorToMMAConversionOp<br/>Matrix Multiplication Acceleration"]
        PROMOTE_OPERANDS["DISCPromoteDotOperandsOp<br/>Operand Promotion"]
    end
    
    DISC_BUFFERIZE --> TILE_TO_FORALL
    TILE_TO_FORALL --> FUSE_PRODUCERS
    FUSE_PRODUCERS --> VECTORIZE
    VECTORIZE --> DECOMPOSE_VECTORS
    FORALL_TO_GPU --> VECTOR_TO_MMA
    CACHE_READ --> PROMOTE_OPERANDS
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td:31-706](), [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.cc:68-276]()

### Operation Categories

The transform operations are organized into logical categories:

| Category | Operations | Purpose |
|----------|------------|---------|
| **Memory Management** | `DISCBufferizeOp`, `ApplyPatternsOp` | Tensor-to-memref conversion and canonicalization |
| **Tiling & Fusion** | `TileToForallOp`, `LinalgFuseProducersOp`, `CacheReadOp` | Loop tiling and operation fusion |
| **Vectorization** | `VectorizeOp`, `DecomposeVectorsOp`, `LowerVectorsOp` | Vector instruction generation |
| **GPU Mapping** | `DISCForallToGPUCTAsOp`, `DISCVectorToMMAConversionOp` | GPU-specific optimizations |
| **Reduction Handling** | `ReductionOutputFuseOp`, `ReductionInputFuseOp` | Reduction operation optimization |

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/TransformOps/TransformOpsExt.td:1-855]()

## Transform Dialect Interpreter

The interpreter executes transform dialect schedules on target MLIR modules:

```mermaid
graph TB
    subgraph "Input Processing"
        MODULE_OP["ModuleOp<br/>Target Module"]
        TRANSFORM_FILE["Transform Schedule File<br/>.mlir with transform ops"]
        EMBEDDED_SCHEDULE["Embedded Schedule<br/>Transform ops in module"]
    end
    
    subgraph "Interpreter Engine"
        PARSER["parseTransformModuleFromFile<br/>Schedule Parser"]
        VALIDATOR["Transform Validation<br/>Expensive Checks"]
        EXECUTOR["applyTransforms<br/>Schedule Execution"]
    end
    
    subgraph "Execution Context"
        TRANSFORM_STATE["TransformState<br/>Execution State"]
        HANDLE_TRACKING["Handle Tracking<br/>Operation References"]
        ERROR_HANDLING["DiagnosedSilenceableFailure<br/>Error Management"]
    end
    
    subgraph "Output"
        OPTIMIZED_MODULE["Optimized ModuleOp<br/>Transformed IR"]
        DIAGNOSTICS["Transformation Diagnostics<br/>Success/Failure Reports"]
    end
    
    MODULE_OP --> EXECUTOR
    TRANSFORM_FILE --> PARSER
    EMBEDDED_SCHEDULE --> EXECUTOR
    PARSER --> VALIDATOR
    VALIDATOR --> EXECUTOR
    EXECUTOR --> TRANSFORM_STATE
    TRANSFORM_STATE --> HANDLE_TRACKING
    HANDLE_TRACKING --> ERROR_HANDLING
    ERROR_HANDLING --> OPTIMIZED_MODULE
    ERROR_HANDLING --> DIAGNOSTICS
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:104-200]()

### Interpreter Configuration

The interpreter supports various execution modes:

```cpp
// File-based schedule execution
createDiscTransformDialectInterpreterPass(
    const std::string& fileName,
    bool enableExpensiveChecks
)

// Embedded schedule execution (fileName empty)
transform::applyTransforms(
    module, transformOp, {},
    transform::TransformOptions().enableExpensiveChecks(enableExpensiveChecks)
)
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/transforms/transform_dialect_interpreter.cc:187-197]()

## Development Utilities

### Transform Name Assigner

The `TransformNameAssigner` provides unique naming for operations to enable pattern matching in transform schedules:

```mermaid
graph LR
    subgraph "Operation Processing"
        LINALG_OPS["Linalg Operations<br/>Generic, Matmul, etc."]
        NAME_COUNTER["nameCounterMap_<br/>Per-operation counters"]
        NAME_MAP["nameMap_<br/>Operation → Name mapping"]
    end
    
    subgraph "Naming Strategy"
        BASE_NAME["stripDialect().str()<br/>Base operation name"]
        UNIQUE_ID["Counter-based ID<br/>_0, _1, _2, ..."]
        FULL_NAME["Unique Full Name<br/>dot_general_0"]
    end
    
    LINALG_OPS --> BASE_NAME
    BASE_NAME --> NAME_COUNTER
    NAME_COUNTER --> UNIQUE_ID
    UNIQUE_ID --> FULL_NAME
    FULL_NAME --> NAME_MAP
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/utils.h:32-49](), [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:29-47]()

### Helper Functions

Key utility functions support transform development:

| Function | Purpose | Location |
|----------|---------|----------|
| `createLinalgCopyOp` | Creates tileable copy operations | [utils.cc:49-77]() |
| `parseTransformModuleFromFile` | Loads transform schedules from files | [utils.cc:80-97]() |
| `hasSharedMemoryAddressSpace` | Checks GPU memory space attributes | [utils.cc:99-104]() |

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/utils.cc:49-107]()

## Integration with DISC Compiler

The optimization tools integrate with the broader DISC compilation pipeline:

```mermaid
graph TB
    subgraph "Frontend Integration"
        TORCH_BLADE["TorchBlade<br/>PyTorch Frontend"]
        TAO_BRIDGE["TAO Bridge<br/>TensorFlow Frontend"]
    end
    
    subgraph "Optimization Tools"
        DISC_OPT_TOOL["disc-opt<br/>Pass Execution"]
        TRANSFORM_SCHEDULE["Transform Schedules<br/>Optimization Recipes"]
        PATTERN_MATCHING["Pattern Matching<br/>Target Selection"]
    end
    
    subgraph "Core Compiler"
        HLO_PASSES["HLO Optimization Passes"]
        LHLO_CONVERSION["LHLO Conversion"]
        LLVM_LOWERING["LLVM IR Generation"]
    end
    
    subgraph "Backend Integration"
        RAL_INTEGRATION["RAL Integration<br/>Runtime Calls"]
        KERNEL_GENERATION["Kernel Generation<br/>GPU/CPU Code"]
    end
    
    TORCH_BLADE --> DISC_OPT_TOOL
    TAO_BRIDGE --> DISC_OPT_TOOL
    DISC_OPT_TOOL --> TRANSFORM_SCHEDULE
    TRANSFORM_SCHEDULE --> PATTERN_MATCHING
    PATTERN_MATCHING --> HLO_PASSES
    HLO_PASSES --> LHLO_CONVERSION
    LHLO_CONVERSION --> LLVM_LOWERING
    LLVM_LOWERING --> RAL_INTEGRATION
    RAL_INTEGRATION --> KERNEL_GENERATION
```

**Sources:** [tao_compiler/mlir/disc/transforms/disc_transform_schedule.cc:63-478]()

## Usage Examples

### Basic Optimization Pipeline

```mlir
// Transform schedule for matrix multiplication optimization
transform.sequence failures(propagate) {
^bb0(%arg0: !transform.any_op):
  // Match target operation
  %0 = transform.structured.match attributes {disc.transform.name = "dot_general"} 
       in %arg0 : (!transform.any_op) -> !transform.any_op
  
  // Apply tiling
  %1, %2 = transform.structured.tile_to_forall_op %0 
           num_threads [] tile_sizes [128, 128] 
           (mapping = [#gpu.block<x>, #gpu.block<y>])
  
  // Bufferize and vectorize
  transform.disc.bufferize %arg0 : (!transform.any_op) -> !transform.any_op
  transform.structured.vectorize %2
}
```

**Sources:** [tao_compiler/mlir/disc/tests/disc-transform/data/matmul_nn_s_f16_gpu_schedule_1.mlir:1-7]()

### Command Line Usage

```bash
# Run disc-opt with transform schedule
disc-opt --disc-transform-dialect-interpreter \
         --transform-file-name=schedule.mlir \
         input.mlir

# Apply specific passes
disc-opt --disc-bufferize \
         --canonicalize \
         input.mlir
```

**Sources:** [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/disc-bufferize.mlir:1-2](), [tao_compiler/mlir/disc/tools/disc-transform/transforms/tests/apply-patterns-canonicalization.mlir:1-2]()

---

# Page: Debugging and Profiling

# Debugging and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/tests/disc/ops/test_factory_like.py](pytorch_blade/tests/disc/ops/test_factory_like.py)
- [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py)
- [pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py](pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py)
- [pytorch_blade/tests/disc/testing_base.py](pytorch_blade/tests/disc/testing_base.py)
- [pytorch_blade/tests/tensorrt/__init__.py](pytorch_blade/tests/tensorrt/__init__.py)
- [pytorch_blade/tests/tensorrt/test_trt_extension.py](pytorch_blade/tests/tensorrt/test_trt_extension.py)
- [pytorch_blade/tests/test_config.py](pytorch_blade/tests/test_config.py)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll)
- [pytorch_blade/tests/torch-disc-pdll/utils.cpp](pytorch_blade/tests/torch-disc-pdll/utils.cpp)
- [pytorch_blade/torch_blade/algorithm/union_set.py](pytorch_blade/torch_blade/algorithm/union_set.py)
- [pytorch_blade/torch_blade/clustering/support_fusion_algorithm.py](pytorch_blade/torch_blade/clustering/support_fusion_algorithm.py)
- [pytorch_blade/torch_blade/clustering/support_fusion_group.py](pytorch_blade/torch_blade/clustering/support_fusion_group.py)
- [pytorch_blade/torch_blade/clustering/support_group_conversion.py](pytorch_blade/torch_blade/clustering/support_group_conversion.py)
- [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py](pytorch_blade/torch_blade/mlir/disc_engine_conversion.py)
- [pytorch_blade/torch_blade/onnx_backends/backend_conversion.py](pytorch_blade/torch_blade/onnx_backends/backend_conversion.py)
- [pytorch_blade/torch_blade/onnx_backends/backend_testbed.py](pytorch_blade/torch_blade/onnx_backends/backend_testbed.py)
- [pytorch_blade/torch_blade/tensorrt/dynamic_shapes.py](pytorch_blade/torch_blade/tensorrt/dynamic_shapes.py)
- [pytorch_blade/torch_blade/tensorrt/tensorrt_optimization.py](pytorch_blade/torch_blade/tensorrt/tensorrt_optimization.py)
- [tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc](tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir](tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir)

</details>



This document covers debugging tools and profiling techniques for BladeDISC, including compilation debugging, performance analysis, and testing infrastructure. It focuses on practical tools and methods for diagnosing issues during model compilation and optimization.

For general development tools like `disc-opt` and `disc-transform`, see [DISC Optimization Tools](#8.1). For testing frameworks and benchmarking, see [Testing and Benchmarking](#7).

## Debug Environment Variables

BladeDISC provides several environment variables to control debugging behavior and enable detailed logging during compilation:

| Variable | Purpose | Default |
|----------|---------|---------|
| `TORCH_BLADE_DEBUG_LOG` | Enable verbose debug logging | `False` |
| `TORCH_BLADE_DEBUG_ENABLE_ERROR_FALLBACK` | Enable fallback execution on errors | `False` |
| `TF_CPP_VMODULE` | Control TensorFlow/TAO module logging | Not set |
| `DISC_TORCH_PDL_FILES` | Specify PDLL pattern files | Not set |
| `DISC_TORCH_PDLL_INCLUDE_DIRS` | PDLL include directories | Not set |

The debug logging system dumps intermediate representations and compilation artifacts to a `dump_dir` directory for analysis.

**Debug Workflow:**
```mermaid
flowchart TD
    Input["Model Input"] --> EnvCheck{"Debug Enabled?"}
    EnvCheck -->|No| NormalComp["Normal Compilation"]
    EnvCheck -->|Yes| DebugComp["Debug Compilation"]
    DebugComp --> DumpMLIR["Dump MLIR Files"]
    DebugComp --> DumpGraph["Dump TorchScript"]
    DebugComp --> DumpBinary["Dump Compiled Binary"]
    DumpMLIR --> DumpDir["dump_dir/"]
    DumpGraph --> DumpDir
    DumpBinary --> DumpDir
    DumpDir --> LogFiles["*.log, *.mlir, *.so"]
    NormalComp --> Output["Compiled Model"]
    LogFiles --> Output
```

Sources: [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py:48-49](), [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py:74-81]()

## Testing Infrastructure

The BladeDISC testing framework provides specialized base classes and utilities for debugging compilation issues:

**Core Testing Classes:**
```mermaid
classDiagram
    class TestCase {
        +device
        +setUp()
        +assertEqual()
    }
    
    class DiscTestCase {
        +cvt_to_disc()
        +_test_cvt_to_disc()
        +_test_torchscipte_to_mhlo()
        +_gen_test_data()
    }
    
    class DiscPdlTestCase {
        +device_pdll_dir
        +common_pdll_dir
        +_test_e2e()
    }
    
    class CPUDiscPdlCase {
        +setUp()
    }
    
    class GPUDiscPdlCase {
        +setUp()
    }
    
    TestCase <|-- DiscTestCase
    DiscTestCase <|-- DiscPdlTestCase
    DiscPdlTestCase <|-- CPUDiscPdlCase
    DiscPdlTestCase <|-- GPUDiscPdlCase
```

### Key Testing Methods

The `DiscTestCase` class provides essential debugging methods:

- `cvt_to_disc()`: Converts models to DISC representation with configuration control
- `_test_cvt_to_disc()`: End-to-end testing with numerical validation
- `_test_torchscipte_to_mhlo()`: Tests TorchScript to MHLO conversion with pattern matching

Sources: [pytorch_blade/tests/disc/testing_base.py:67-126]()

## MLIR Debugging Tools

### Pattern Debugging with PDLL

BladeDISC uses Pattern Definition Language (PDLL) for graph transformations. The testing infrastructure includes utilities for debugging PDLL patterns:

**PDLL Helper Functions:**
```mermaid
flowchart LR
    subgraph "Constraint Functions"
        CheckNone["CheckTorchNone"]
        CheckInt["CheckTorchConstantInt"]
        CheckFloat["CheckTorchConstantFloat"]
        CheckBool["CheckTorchConstantBool"]
    end
    
    subgraph "Rewrite Functions"
        CreateCall["CreateTorchCustomCall"]
        ConvertInt["ConvertTorchConstantIntToI64Attr"]
        ConvertFloat["ConvertTorchConstantFloatToFloatAttr"]
        GetType["GetTorchTensorType"]
    end
    
    subgraph "Pattern Matching"
        PDLPattern["PDLL Pattern"] --> Constraints
        Constraints --> Rewrites
        Rewrites --> CustomCall["Custom Call Op"]
    end
    
    Constraints --> CheckNone
    Constraints --> CheckInt
    Constraints --> CheckFloat
    Constraints --> CheckBool
    
    Rewrites --> CreateCall
    Rewrites --> ConvertInt
    Rewrites --> ConvertFloat
    Rewrites --> GetType
```

The PDLL testing infrastructure registers helper functions for pattern validation and transformation debugging.

Sources: [pytorch_blade/tests/torch-disc-pdll/utils.cpp:533-584]()

### Graph Dumping and Analysis

During compilation, BladeDISC can dump intermediate representations at various stages:

1. **TorchScript Graph**: Original model representation
2. **MHLO**: High-level operations after lowering
3. **LHLO**: Low-level operations after bufferization  
4. **LLVM IR**: Final code generation output

The dump functionality is controlled by the `TORCH_BLADE_DEBUG_LOG` environment variable and creates timestamped files in the dump directory.

Sources: [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py:63-81]()

## Compilation Debugging

### Engine Conversion Debugging

The DISC engine conversion process includes comprehensive error handling and debugging support:

**Compilation Error Flow:**
```mermaid
flowchart TD
    Start["Graph Input"] --> Compile["_compile_torchscript()"]
    Compile --> Success{"Compilation Success?"}
    Success -->|Yes| Cache["Store in Cache"]
    Success -->|No| Error["Exception Caught"]
    Error --> Fallback{"Fallback Enabled?"}
    Fallback -->|Yes| SubgraphBytes["Generate Fallback Module"]
    Fallback -->|No| Fail["Compilation Failed"]
    Cache --> Engine["Create Engine State"]
    SubgraphBytes --> Engine
    Engine --> Register["Register Engine"]
```

The system supports fallback execution when `TORCH_BLADE_DEBUG_ENABLE_ERROR_FALLBACK` is enabled, creating a fallback module for failed compilations.

Sources: [pytorch_blade/torch_blade/mlir/disc_engine_conversion.py:176-196]()

### Fusion Group Debugging

The clustering and fusion algorithms provide debugging output for analyzing fusion decisions:

- Group size and node count reporting
- Cycle detection in fusion graphs  
- Unsupported node identification
- Merge operation tracing

Sources: [pytorch_blade/torch_blade/clustering/support_fusion_algorithm.py:154-156]()

## Performance Profiling

### Quantization Profiling

BladeDISC includes specialized testing for quantized operations with performance validation:

**Quantization Test Flow:**
```mermaid
flowchart LR
    subgraph "Test Setup"
        Model["Quantized Model"]
        Input["Test Input"]
        PDLL["PDLL Patterns"]
    end
    
    subgraph "Execution"
        Original["Original Forward"]
        Optimized["DISC Optimized"]
    end
    
    subgraph "Validation"
        Compare["Numerical Comparison"]
        Tolerance["Tolerance Check"]
        Performance["Performance Metrics"]
    end
    
    Model --> Original
    Model --> Optimized
    Input --> Original
    Input --> Optimized
    PDLL --> Optimized
    
    Original --> Compare
    Optimized --> Compare
    Compare --> Tolerance
    Compare --> Performance
```

The quantization tests validate both correctness and performance of INT8/FP16 optimizations across different hardware targets.

Sources: [pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py:97-110]()

### Backend Performance Testing

The ONNX backend testbed provides systematic performance profiling:

- Operation support validation
- Conversion time measurement
- Memory usage tracking
- Hardware-specific optimization testing

The testbed can be configured to ignore device placement for profiling shape operations and other CPU-bound computations.

Sources: [pytorch_blade/torch_blade/onnx_backends/backend_testbed.py:166-185]()

## Error Diagnosis

### Common Debug Scenarios

1. **Compilation Failures**: Enable debug logging to examine MLIR dump files
2. **Numerical Accuracy Issues**: Use tolerance testing with configurable thresholds  
3. **Performance Regressions**: Compare optimized vs. unoptimized execution times
4. **Fusion Problems**: Analyze clustering decisions and cycle detection output
5. **Quantization Errors**: Validate fake quantization patterns and kernel selection

### Configuration Debugging

The configuration system supports debugging through context managers and validation:

```python
cfg = Config.get_current_context_or_new()
cfg.optimization_pipeline = mlir.backend_name()
with cfg:
    # Debug compilation with specific settings
    opt_module = optimize(model, allow_tracing=True, model_inputs=test_data)
```

Configuration changes are tracked and can be inspected for debugging compilation behavior.

Sources: [pytorch_blade/tests/test_config.py:20-42]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/scripts/build_pytorch_blade.sh](pytorch_blade/scripts/build_pytorch_blade.sh)
- [pytorch_blade/tests/disc/ops/test_layer_norm.py](pytorch_blade/tests/disc/ops/test_layer_norm.py)
- [pytorch_blade/tests/mhlo/elementwise.mlir](pytorch_blade/tests/mhlo/elementwise.mlir)
- [pytorch_blade/tests/mhlo/views.mlir](pytorch_blade/tests/mhlo/views.mlir)
- [tao_compiler/mlir/disc/IR/hlo_disc_enums.td](tao_compiler/mlir/disc/IR/hlo_disc_enums.td)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc](tao_compiler/mlir/disc/IR/hlo_disc_ops.cc)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.h](tao_compiler/mlir/disc/IR/hlo_disc_ops.h)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.td](tao_compiler/mlir/disc/IR/hlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td](tao_compiler/mlir/disc/IR/lhlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir)
- [tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir)
- [tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir](tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir)
- [tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc](tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc)
- [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc](tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc)
- [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h](tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h)
- [tao_compiler/mlir/disc/transforms/lower_tf.cc](tao_compiler/mlir/disc/transforms/lower_tf.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir](tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir](tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir)

</details>



This document covers advanced features and extension points for developers who need to customize BladeDISC's compilation pipeline. It focuses on creating custom operations and using the Pattern Definition Language (PDLL) for advanced transformations. For information about basic compilation pipeline concepts, see [Core Compiler (DISC)](#2). For details about optimization strategies, see [Optimization Engine](#4).

## Custom Operations and Extensions

BladeDISC provides a comprehensive framework for defining custom operations that extend the compiler's capabilities beyond standard MHLO operations. Custom operations are essential for supporting domain-specific computations, hardware-specific optimizations, and framework-specific operations that don't have direct MHLO equivalents.

### Operation Definition Architecture

Custom operations in BladeDISC follow a dual-dialect approach with both tensor-based (HLO) and buffer-based (LHLO) representations. This design enables optimization at different levels of the compilation pipeline.

```mermaid
graph TB
    subgraph "Operation Definition Flow"
        TD["TableGen Definition\n(.td files)"] --> CG["C++ Code Generation\n(Operation Classes)"]
        CG --> HLO["HLO Dialect Operations\n(Tensor-based)"]
        CG --> LHLO["LHLO Dialect Operations\n(Buffer-based)"]
    end
    
    subgraph "Implementation Requirements"
        VER["verify()"] --> SHAPE["reifyReturnTypeShapes()"]
        SHAPE --> FOLD["fold() (optional)"]
        FOLD --> CONV["HLO→LHLO Conversion"]
    end
    
    subgraph "Integration Points"
        REG["Dialect Registration"] --> PASS["Pass Integration"]
        PASS --> RT["Runtime Support"]
    end
    
    TD --> VER
    HLO --> REG
    LHLO --> REG
```

**Operation Definition Components**

The foundation of custom operations lies in TableGen definitions that specify operation interfaces, attributes, and constraints. The system uses a consistent pattern across all custom operations:

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:33-36](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td:36-39]()

### HLO Dialect Operations

HLO dialect operations work with tensor values and support shape inference through the `InferShapedTypeOpInterface`. Key examples include quantization operations, sparse tensor operations, and device transfer operations:

**Device Transfer Operations**
```mermaid
graph LR
    subgraph "H2DOp and D2HOp"
        H2D["mhlo_disc.h2d"] --> tensor1["tensor<...>"]
        D2H["mhlo_disc.d2h"] --> tensor2["tensor<...>"]
        HOST["Host Memory"] --> H2D
        tensor1 --> DEVICE["Device Memory"]
        DEVICE --> D2H
        tensor2 --> HOST
    end
```

**Quantization Operations**
The quantization family demonstrates complex operation implementation with per-tensor and per-channel support:

- `FakeQuantOp` - Simulates quantization for training
- `QuantizeOp` - Converts floating-point to quantized integers  
- `DequantizeOp` - Converts quantized integers back to floating-point
- `QuantizedDotGeneralOp` - Performs quantized matrix multiplication
- `QuantizedDynamicConvOp` - Performs quantized convolution

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:186-298](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:120-350]()

### Implementation Requirements

**Verification Logic**
Every custom operation must implement verification to ensure semantic correctness:

```cpp
// Example from QuantizeOp verification
LogicalResult QuantVerify(T* op) {
  auto inputTy = op->getInput().getType().template dyn_cast<RankedTensorType>();
  auto scaleTy = op->getScale().getType().template dyn_cast<RankedTensorType>();
  // Verify axis consistency, shape compatibility, etc.
  if (axis.size() != scaleTy.getRank())
    return op->emitOpError() << "num of quantized axes (len(axis)) is not "
                                "equal to the rank of scale tensor\n";
  return success();
}
```

**Shape Inference**
Operations must implement `reifyReturnTypeShapes` for dynamic shape support:

```cpp
LogicalResult H2DOp::reifyReturnTypeShapes(
    OpBuilder& builder, ValueRange operands,
    SmallVectorImpl<Value>& reifiedReturnShapes) {
  return mlir::hlo::deriveShapeFromOperand(&builder, getOperation(),
                                           operands[0], &reifiedReturnShapes);
}
```

**Constant Folding**
Operations can implement folding for compile-time optimization. The `QuantizeOp` provides a comprehensive example of folding support with different bit widths and rounding modes.

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:141-350]()

### LHLO Dialect Operations

LHLO operations work with memory buffers and are used in the lower-level compilation phases. They follow a consistent pattern of taking input buffers and output buffers as operands:

```mermaid
graph TB
    subgraph "HLO to LHLO Conversion Process"
        HLO_OP["mhlo_disc.custom_call\n(tensor operands)"] --> CONVERT["HloToLhloOpConverter"]
        CONVERT --> ALLOC["Memory Allocation\n(static/dynamic)"]
        ALLOC --> LHLO_OP["lmhlo_disc.custom_call\n(memref operands)"]
    end
    
    subgraph "Memory Management"
        STATIC["Static Shape\nInsertAlloc()"] --> MEMREF1["memref.alloc()"]
        DYNAMIC["Dynamic Shape\nInsertDynamicAlloc()"] --> MEMREF2["memref.alloc(%dims...)"]
    end
    
    CONVERT --> STATIC
    CONVERT --> DYNAMIC
```

**Conversion Implementation**
The conversion from HLO to LHLO operations handles memory allocation and type conversion:

```cpp
template <typename HloOpTy>
class HloToLhloOpConverter : public BaseOpConversion<HloOpTy> {
  LogicalResult matchAndRewrite(HloOpTy hloOp, /*...*/) const override {
    SmallVector<Value, 4> buffer_args(operands.begin(), operands.end());
    if (failed(ConvertResults(op, buffer_args, rewriter))) return failure();
    rewriter.create<mhlo_disc::HloToLhloOp<HloOpTy>>(/*...*/);
    return success();
  }
};
```

Sources: [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:145-162](), [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h:27-49]()

### Custom Call Operations

The `CustomCallOp` family provides the most flexible extension mechanism, allowing integration of external libraries and runtime functions:

**CustomCall Architecture**
```mermaid
graph LR
    subgraph "CustomCall Types"
        CC1["mhlo_disc.custom_call\n(Legacy)"] --> CC2["mhlo_disc.custom_call_v2\n(Enhanced)"]
        MHLO_CC["mhlo.custom_call\n(Standard)"] --> CC2
    end
    
    subgraph "Configuration"
        TARGET["call_target_name"] --> BACKEND["backend_config"]
        BACKEND --> LAYOUT["input/output_layouts"]
        LAYOUT --> PLACEMENT["input/output_placements"]
    end
    
    subgraph "Runtime Integration"
        REG["CustomCallRegistry"] --> FUNC["External Function"]
        FUNC --> KERNEL["Kernel Implementation"]
    end
    
    CC2 --> TARGET
    CC2 --> REG
```

**Example: TopK Custom Call**
The TopK operation demonstrates custom call implementation:

```cpp
// Backend configuration
mhlo_disc::TopKBackendConfig backend_config(last_dim_index);
std::string str;
llvm::raw_string_ostream ostream(str);
ostream << ::llvm::json::toJSON(backend_config);

// Custom call creation
auto topk_custom_call_op = rewriter.create<mhlo_disc::CustomCallOp>(
    op.getLoc(),
    TypeRange{op.getResult(0).getType(), op.getResult(1).getType()},
    ValueRange{op.getInput(), iota_op, op.getK()},
    /*call_target_name*/ "topk",
    /*has_side_effect*/ false,
    /*backend_config*/ StringAttr::get(op->getContext(), ostream.str()));
```

Sources: [tao_compiler/mlir/disc/transforms/lower_tf.cc:147-200](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:94-184]()

## Pattern Definition Language (PDLL)

PDLL (Pattern Definition Language) provides a declarative way to define graph transformation patterns in BladeDISC. It enables concise specification of complex rewrite rules without writing verbose C++ pattern matching code.

### PDLL Integration Architecture

```mermaid
graph TB
    subgraph "PDLL Pipeline"
        PDLL_FILES[".pdll files"] --> COMPILER["PDLL Compiler"]
        COMPILER --> PATTERNS["Generated Patterns"]
        PATTERNS --> REGISTRY["Pattern Registry"]
    end
    
    subgraph "Pass Integration"
        PASS_CONFIG["Pass Configuration\npdll_files, pdll_include_dirs"] --> LOADER["PDLL Pattern Loader"]
        LOADER --> REGISTRY
        REGISTRY --> REWRITER["Pattern Rewriter"]
    end
    
    subgraph "Transformation Application"
        IR["Input IR"] --> MATCHER["Pattern Matcher"]
        MATCHER --> REWRITER
        REWRITER --> NEW_IR["Transformed IR"]
    end
    
    PATTERNS --> MATCHER
```

**PDLL Configuration in Passes**
The system integrates PDLL through pass parameters and dependency registration:

```cpp
struct PrepareTFPass : public DiscLowerTfPassBase<PrepareTFPass> {
  PrepareTFPass(const std::string& pdll_files,
                const std::string& pdll_include_dirs)
      : DiscLowerTfPassBase<PrepareTFPass>::DiscLowerTfPassBase() {
    this->pdll_files_ = pdll_files;
    this->pdll_include_dirs_ = pdll_include_dirs;
  }

  void getDependentDialects(DialectRegistry& registry) const override {
    registry.insert<mhlo::MhloDialect>();
    registry.insert<mhlo_disc::MhloDiscDialect>();
    getPDLDependentDialects(registry);  // Register PDLL dialects
  }
};
```

**Pattern Application Flow**
PDLL patterns are applied during specific transformation passes, particularly in the TensorFlow lowering phase where complex graph patterns need to be matched and rewritten.

Sources: [tao_compiler/mlir/disc/transforms/lower_tf.cc:72-89](), [tao_compiler/mlir/disc/transforms/disc_pdl_utils.h]()

### Extension Points Summary

| Extension Type | Primary Files | Key Interfaces |
|----------------|---------------|----------------|
| Custom HLO Operations | `hlo_disc_ops.td`, `hlo_disc_ops.cc` | `InferShapedTypeOpInterface`, `OpFoldOpInterface` |
| Custom LHLO Operations | `lhlo_disc_ops.td` | `LmhloStructuredInterface`, `MemoryEffects` |
| HLO↔LHLO Conversion | `disc_hlo_legalize_to_lhlo.cc` | `OpConversionPattern` |
| PDLL Patterns | `.pdll` files | Pattern Definition Language |
| Custom Calls | Runtime registration | `CustomCallRegistry` |

The extension framework provides multiple levels of customization, from simple operation definitions to complex runtime integration, enabling BladeDISC to support diverse computational requirements while maintaining a consistent compilation pipeline.

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td](), [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc](), [tao_compiler/mlir/disc/transforms/lower_tf.cc]()

---

# Page: Custom Operations and Extensions

# Custom Operations and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tao_compiler/mlir/disc/IR/hlo_disc_enums.td](tao_compiler/mlir/disc/IR/hlo_disc_enums.td)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc](tao_compiler/mlir/disc/IR/hlo_disc_ops.cc)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.h](tao_compiler/mlir/disc/IR/hlo_disc_ops.h)
- [tao_compiler/mlir/disc/IR/hlo_disc_ops.td](tao_compiler/mlir/disc/IR/hlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/lhlo_disc_ops.cc](tao_compiler/mlir/disc/IR/lhlo_disc_ops.cc)
- [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td](tao_compiler/mlir/disc/IR/lhlo_disc_ops.td)
- [tao_compiler/mlir/disc/IR/rng_uniform_custom_call_op.cc](tao_compiler/mlir/disc/IR/rng_uniform_custom_call_op.cc)
- [tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/invalid_hlo_disc.mlir)
- [tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir](tao_compiler/mlir/disc/IR/tests/ops_hlo_disc.mlir)
- [tao_compiler/mlir/disc/IR/topk_custom_call_op.cc](tao_compiler/mlir/disc/IR/topk_custom_call_op.cc)
- [tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir](tao_compiler/mlir/disc/tests/regression/data/quantized_conv2d_with_bias_and_requantize_p_i8_i8_i8_no_bias_qint32.mlir)
- [tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc](tao_compiler/mlir/disc/tests/regression/quantized_conv2d_with_bias_and_requantize.cc)
- [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc](tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc)
- [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc](tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc)
- [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h](tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h)
- [tao_compiler/mlir/disc/transforms/lower_tf.cc](tao_compiler/mlir/disc/transforms/lower_tf.cc)
- [tao_compiler/mlir/disc/transforms/placement_utils.cc](tao_compiler/mlir/disc/transforms/placement_utils.cc)
- [tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir](tao_compiler/mlir/disc/transforms/tests/cpu-only-sparse-segment-reduction-lhlo-legalize-roots-to-loops.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir](tao_compiler/mlir/disc/transforms/tests/disc-fold-quantize.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir](tao_compiler/mlir/disc/transforms/tests/disc-hlo-legalize-to-lhlo.mlir)
- [tao_compiler/mlir/disc/transforms/tests/disc-lower-to-library-call.mlir](tao_compiler/mlir/disc/transforms/tests/disc-lower-to-library-call.mlir)

</details>



This page covers how to create and extend BladeDISC with custom operations, including the custom call framework, operation registration mechanisms, and MLIR dialect extensions. For information about built-in operations and standard optimization passes, see other sections of the documentation.

## Custom Operations Architecture

BladeDISC provides a flexible framework for adding custom operations through two main mechanisms: the Custom Call system and MLIR dialect extensions. The Custom Call system allows external implementations to be invoked during execution, while dialect extensions enable new operations to be added directly to the compiler's intermediate representation.

### Custom Call Framework Overview

```mermaid
graph TB
    subgraph "Frontend_Layer" ["Frontend Layer"]
        HLO_CustomCall["mhlo_disc.custom_call"]
        HLO_CustomCallV2["mhlo_disc.custom_call_v2"]
    end
    
    subgraph "Buffer_Layer" ["Buffer Layer (LHLO)"]
        LHLO_CustomCall["lmhlo_disc.custom_call"]
        LHLO_CustomCallV2["lmhlo_disc.custom_call_v2"]
    end
    
    subgraph "Registry_System" ["Registry System"]
        CustomCallRegistry["CustomCallRegistry::Global()"]
        ReifyShapesFunc["ReifyShapesFunc"]
        LowerToLibraryCallFunc["LowerToLibraryCallFunc"]
    end
    
    subgraph "Runtime_Layer" ["Runtime Layer"]
        DispatchOp["disc_ral.dispatch"]
        RALContext["RAL Context"]
        ExternalImpl["External Implementation"]
    end
    
    HLO_CustomCall --> LHLO_CustomCall
    HLO_CustomCallV2 --> LHLO_CustomCallV2
    
    LHLO_CustomCall --> CustomCallRegistry
    LHLO_CustomCallV2 --> CustomCallRegistry
    
    CustomCallRegistry --> ReifyShapesFunc
    CustomCallRegistry --> LowerToLibraryCallFunc
    
    LowerToLibraryCallFunc --> DispatchOp
    DispatchOp --> RALContext
    RALContext --> ExternalImpl
```

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:70-92](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td:62-86](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:100-112]()

### Custom Call Operation Variants

BladeDISC supports two versions of custom call operations, each with specific capabilities:

| Feature | CustomCall | CustomCallV2 |
|---------|------------|--------------|
| Target Name | ✓ | ✓ |
| Backend Config | ✓ | ✓ |
| Placement Info | ✗ | ✓ |
| Layout Control | ✗ | ✓ |
| Side Effects | ✓ | ✓ |

The `CustomCallV2Op` provides enhanced placement and layout control through attributes like `input_placements`, `output_placements`, `input_layouts`, and `expected_input_layouts`.

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:96-184](), [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td:90-113]()

## Custom Call Registration and Lowering

### Registration System Architecture

```mermaid
graph LR
    subgraph "Registration_Phase" ["Registration Phase"]
        TargetName["call_target_name"]
        ReifyFunc["ReifyShapesFunc"]
        LowerFunc["LowerToLibraryCallFunc"]
    end
    
    subgraph "CustomCallRegistry" ["CustomCallRegistry"]
        GlobalRegistry["Global()"]
        FindReifyShapes["FindReifyShapesFunc()"]
        FindLowerFunc["FindLowerToLibraryCallFunc()"]
    end
    
    subgraph "Compilation_Phase" ["Compilation Phase"]
        ShapeInference["Shape Inference"]
        OpLowering["Operation Lowering"]
    end
    
    TargetName --> GlobalRegistry
    ReifyFunc --> GlobalRegistry
    LowerFunc --> GlobalRegistry
    
    GlobalRegistry --> FindReifyShapes
    GlobalRegistry --> FindLowerFunc
    
    FindReifyShapes --> ShapeInference
    FindLowerFunc --> OpLowering
```

The `CustomCallRegistry` serves as the central registry for custom operations, mapping target names to their implementation functions. Each custom operation must register two key functions:

- **ReifyShapesFunc**: Computes output shapes from input operands
- **LowerToLibraryCallFunc**: Converts the operation to RAL dispatch calls

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:106-112](), [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:672-681]()

### Lowering Pipeline

```mermaid
graph TD
    subgraph "HLO_to_LHLO" ["HLO to LHLO Conversion"]
        HLOCustomCall["mhlo_disc.custom_call"]
        LHLOCustomCall["lmhlo_disc.custom_call"]
        HLOToLhloConverter["HloToLhloCustomCallOpConverter"]
    end
    
    subgraph "LHLO_to_RAL" ["LHLO to RAL Lowering"]
        CustomCallOpConvertor["CustomCallOpConvertor"]
        DispatchCreation["disc_ral.dispatch creation"]
        StreamManagement["Stream management"]
    end
    
    subgraph "RAL_Execution" ["RAL Execution"]
        RALDispatch["disc_ral.dispatch"]
        ContextAccess["Context access"]
        ExternalCall["External function call"]
    end
    
    HLOCustomCall --> HLOToLhloConverter
    HLOToLhloConverter --> LHLOCustomCall
    
    LHLOCustomCall --> CustomCallOpConvertor
    CustomCallOpConvertor --> DispatchCreation
    DispatchCreation --> StreamManagement
    
    StreamManagement --> RALDispatch
    RALDispatch --> ContextAccess
    ContextAccess --> ExternalCall
```

The lowering process transforms custom calls through multiple stages, ultimately converting them to `disc_ral.dispatch` operations that can invoke external implementations at runtime.

Sources: [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:206-230](), [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc:659-682]()

## Creating Custom Operations

### Implementation Steps

To implement a custom operation in BladeDISC, follow these key steps:

1. **Define Backend Configuration Structure**
   ```cpp
   struct CustomBackendConfig {
     int64_t custom_parameter;
     // Additional configuration fields
   };
   ```

2. **Implement JSON Serialization**
   Register JSON converters in the `llvm::json` namespace for configuration serialization.

3. **Register Shape Inference Function**
   Implement `reifyReturnTypeShapesImpl` to compute output shapes from input operands.

4. **Register Lowering Function** 
   Implement the lowering logic to convert the operation to RAL dispatch calls.

5. **Register with CustomCallRegistry**
   Use the global registry to associate the target name with implementation functions.

Sources: [tao_compiler/mlir/disc/IR/topk_custom_call_op.cc:28-46](), [tao_compiler/mlir/disc/IR/rng_uniform_custom_call_op.cc:31-46]()

### Example: TopK Custom Operation

The TopK operation demonstrates a complete custom operation implementation:

```cpp
// Backend configuration
struct TopKBackendConfig {
  int64_t dimension;
};

// Shape inference implementation  
template <>
LogicalResult reifyReturnTypeShapesImpl<TopKBackendConfig>(
    CustomCallOp op, OpBuilder& builder, ValueRange operands,
    SmallVectorImpl<Value>& reifiedReturnShapes);

// Lowering implementation
template <>
LogicalResult lowerToLibraryCallImpl<TopKBackendConfig>(
    lmhlo_disc::CustomCallOp op, PatternRewriter& rewriter, 
    Value ctx, Value stream_handle);
```

The TopK operation takes three inputs (keys, values, k) and produces two outputs (sorted keys, sorted indices), with the sorting dimension specified in the backend configuration.

Sources: [tao_compiler/mlir/disc/IR/topk_custom_call_op.h:15-25](), [tao_compiler/mlir/disc/IR/topk_custom_call_op.cc:50-75]()

## Built-in Custom Operations

### TopK Operation

The TopK custom call implements top-k selection with the following characteristics:

- **Target Name**: `"topk"`
- **Inputs**: Input tensor, indices tensor, scalar k value
- **Outputs**: Top-k values, top-k indices  
- **Configuration**: Dimension along which to perform selection
- **Backend Config**: `{"dimension": <int64_t>}`

### RNG Uniform Operation

The RNG Uniform custom call generates random numbers:

- **Target Name**: `"rng_uniform"`  
- **Inputs**: Lower bound, upper bound, output shape
- **Outputs**: Random tensor with uniform distribution
- **Configuration**: Seed values for random generation
- **Backend Config**: `{"seed": <int64_t>, "seed2": <int64_t>}`

Sources: [tao_compiler/mlir/disc/IR/topk_custom_call_op.cc:1-60](), [tao_compiler/mlir/disc/IR/rng_uniform_custom_call_op.cc:1-50]()

## MLIR Dialect Extensions

### Adding New Operations to HLO Dialect

To extend the `mhlo_disc` dialect with new operations:

1. **Define Operation in TableGen**
   Add operation definitions to [tao_compiler/mlir/disc/IR/hlo_disc_ops.td]()

2. **Implement Operation Class**  
   Add implementation in [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc]()

3. **Add LHLO Counterpart**
   Define buffer-based version in [tao_compiler/mlir/disc/IR/lhlo_disc_ops.td]()

4. **Implement HLO-to-LHLO Conversion**
   Add conversion patterns in [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc]()

5. **Add Lowering Support**
   Implement lowering to library calls in [tao_compiler/mlir/disc/transforms/disc_lower_to_library_call.cc]()

### Operation Mapping System

```mermaid
graph LR
    subgraph "HLO_Operations" ["HLO Operations"]
        H2DOp["mhlo_disc.h2d"]
        D2HOp["mhlo_disc.d2h"] 
        QuantizedDotOp["mhlo_disc.quantized_dot_general"]
        CustomCallOp["mhlo_disc.custom_call"]
    end
    
    subgraph "LHLO_Operations" ["LHLO Operations"]
        LHLO_H2DOp["lmhlo_disc.h2d"]
        LHLO_D2HOp["lmhlo_disc.d2h"]
        LHLO_QuantizedDotOp["lmhlo_disc.quantized_dot_general"] 
        LHLO_CustomCallOp["lmhlo_disc.custom_call"]
    end
    
    subgraph "Mapping_System" ["HloToLhloOp Mapping"]
        MapMacro["MAP_HLO_TO_LHLO"]
        HloToLhloOpImpl["HloToLhloOpImpl"]
    end
    
    H2DOp --> MapMacro
    D2HOp --> MapMacro
    QuantizedDotOp --> MapMacro
    CustomCallOp --> MapMacro
    
    MapMacro --> HloToLhloOpImpl
    
    HloToLhloOpImpl --> LHLO_H2DOp
    HloToLhloOpImpl --> LHLO_D2HOp
    HloToLhloOpImpl --> LHLO_QuantizedDotOp
    HloToLhloOpImpl --> LHLO_CustomCallOp
```

The `MAP_HLO_TO_LHLO` macro system provides automatic mapping between HLO and LHLO operation variants, ensuring consistent conversion patterns across the dialect.

Sources: [tao_compiler/mlir/disc/transforms/disc_map_hlo_to_lhlo_op.h:34-50](), [tao_compiler/mlir/disc/transforms/disc_hlo_legalize_to_lhlo.cc:145-162]()

### Quantization Operations Example

BladeDISC includes several quantization-related operations that demonstrate advanced MLIR dialect features:

- **FakeQuantOp**: Simulates quantization effects during training
- **QuantizeOp**: Converts floating-point to quantized integers  
- **DequantizeOp**: Converts quantized integers back to floating-point
- **QuantizedDotGeneralOp**: Performs matrix operations on quantized inputs
- **QuantizedDynamicConvOp**: Performs convolution on quantized inputs

These operations support both per-tensor and per-channel quantization schemes, with configurable quantization parameters and rounding modes.

Sources: [tao_compiler/mlir/disc/IR/hlo_disc_ops.td:186-299](), [tao_compiler/mlir/disc/IR/hlo_disc_ops.cc:117-450]()

---

# Page: Pattern Definition Language (PDLL)

# Pattern Definition Language (PDLL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch_blade/tests/disc/ops/test_factory_like.py](pytorch_blade/tests/disc/ops/test_factory_like.py)
- [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_f32_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant_bias_quant.pdll)
- [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll](pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantization.py)
- [pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py](pytorch_blade/tests/disc/pdl/test_e2e/test_quantized_qkv_merge.py)
- [pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py](pytorch_blade/tests/disc/pdl/test_torchscipt_to_mhlo/test_quantization.py)
- [pytorch_blade/tests/disc/testing_base.py](pytorch_blade/tests/disc/testing_base.py)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.mlir)
- [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll](pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll)
- [pytorch_blade/tests/torch-disc-pdll/utils.cpp](pytorch_blade/tests/torch-disc-pdll/utils.cpp)
- [tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc](tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc)
- [tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir](tao_compiler/mlir/disc/transforms/tests/disc-quantized-dot-merge.mlir)
- [third_party/bazel/acl/acl_gemm_hybrid_indirect.patch](third_party/bazel/acl/acl_gemm_hybrid_indirect.patch)

</details>



The Pattern Definition Language (PDLL) provides a declarative framework for defining optimization patterns and graph transformations within BladeDISC's MLIR-based compilation pipeline. PDLL enables developers to express complex operation fusion and quantization patterns in a high-level, domain-specific language that can be automatically applied during compilation.

For information about the broader optimization engine and fusion strategies, see [Optimization Engine](#4). For details about MLIR dialects and operations, see [MLIR Dialects and Operations](#2.2).

## PDLL Architecture Overview

```mermaid
graph TB
    subgraph "PDLL Pattern Definition"
        PF["PDLL Pattern Files<br/>(.pdll)"]
        CP["Common Patterns<br/>fake_quant.pdll"]
        GP["GPU Patterns<br/>dequant_gemm_quant.pdll"]
        CPUP["CPU Patterns<br/>dequant_gemm_quant.pdll"]
    end
    
    subgraph "Helper Function System"
        HF["Helper Functions<br/>utils.cpp"]
        CF["Constraint Functions<br/>CheckTorchNone, CheckTorchConstantInt"]
        RF["Rewrite Functions<br/>CreateTorchCustomCall, ConvertTorchConstantIntToI64Attr"]
    end
    
    subgraph "Pattern Loading & Application"
        PM["PDLPatternModule"]
        PE["Pattern Engine"]
        ML["MLIR Transformation Pipeline"]
    end
    
    subgraph "Target Operations"
        TOR["Torch Dialect Operations"]
        MHLO["MHLO Operations"]
        QOPS["Quantization Operations"]
    end
    
    PF --> PM
    CP --> PM
    GP --> PM
    CPUP --> PM
    
    HF --> PM
    CF --> PM
    RF --> PM
    
    PM --> PE
    PE --> ML
    ML --> TOR
    ML --> MHLO
    ML --> QOPS
```

**Sources:** [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll:1-73](), [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll:1-98](), [pytorch_blade/tests/torch-disc-pdll/utils.cpp:1-588]()

## Pattern Structure and Syntax

PDLL patterns follow a declarative match-and-rewrite structure consisting of two primary phases:

### Pattern Definition Format

```mermaid
graph LR
    subgraph "Pattern Structure"
        PN["Pattern Name"]
        MP["Match Phase<br/>Operation Matching"]
        RP["Rewrite Phase<br/>Transformation Logic"]
        CS["Constraints<br/>Validation Rules"]
    end
    
    PN --> MP
    MP --> CS
    CS --> RP
    
    subgraph "Match Components"
        OP["Operation Matching<br/>op&lt;torch.operator&gt;"]
        VP["Value Binding<br/>input: Value"]
        AT["Attribute Matching<br/>name = attr&lt;&quot;string&quot;&gt;"]
    end
    
    MP --> OP
    MP --> VP
    MP --> AT
    
    subgraph "Rewrite Components"
        NO["New Operations<br/>op&lt;torch.operator&gt;"]
        HC["Helper Calls<br/>CreateTorchCustomCall"]
        RO["Replace Operations<br/>replace op with new_op"]
    end
    
    RP --> NO
    RP --> HC
    RP --> RO
```

**Example Pattern Structure:**
```
Pattern TorchFakeQuantOp {
  let fake_quant_op = op<torch.operator>(
    input: Value,
    scale: Value,
    // ... more parameters
  ){ name = attr<"\"torch_blade.fake_quant\"">};
  
  // Constraints
  CheckTorchValueTensorLiteral(scale);
  
  rewrite fake_quant_op with {
    // Transformation logic
  };
}
```

**Sources:** [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll:14-73](), [pytorch_blade/tests/torch-disc-pdll/tests/fake_quant.pdll:14-73]()

## Predefined Helper Functions

The PDLL system provides an extensive library of predefined helper functions for common operations on Torch dialect values:

### Constraint Functions

| Function | Purpose | Usage |
|----------|---------|-------|
| `CheckTorchNone` | Validates None values | Checking optional parameters |
| `CheckTorchConstantInt` | Validates constant integers | Ensuring compile-time constants |
| `CheckTorchConstantBool` | Validates constant booleans | Type checking |
| `CheckTorchValueTensorLiteral` | Validates tensor literals | Constant tensor validation |
| `CheckTorchTensorElemType` | Validates tensor element types | Type compatibility |

### Rewrite Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `CreateTorchCustomCall` | Creates custom call operations | `(op: Op, new_outputs: ValueRange)` |
| `ConvertTorchConstantIntToI64Attr` | Converts int constants to attributes | `Attr` |
| `GetTorchTensorType` | Extracts tensor type information | `Type` |
| `InferTorchAtenTensorCatType` | Infers concatenation result types | `Type` |
| `GetTorchQuantizedTensorType` | Creates quantized tensor types | `Type` |

**Sources:** [pytorch_blade/tests/torch-disc-pdll/utils.cpp:27-56](), [pytorch_blade/tests/torch-disc-pdll/utils.cpp:533-584]()

## Quantization Pattern Examples

### Fake Quantization Pattern

The fake quantization pattern demonstrates the basic PDLL structure by decomposing `torch_blade.fake_quant` operations into separate quantize and dequantize operations:

```mermaid
graph LR
    subgraph "Original Graph"
        I1["Input"] --> FQ["fake_quant_op"]
        FQ --> O1["Output"]
    end
    
    subgraph "Transformed Graph"
        I2["Input"] --> Q["quantize_op"]
        Q --> DQ["dequantize_op"]
        DQ --> O2["Output"]
    end
    
    subgraph "Pattern Components"
        MT["Match Phase<br/>torch_blade.fake_quant"]
        CT["Constraints<br/>CheckTorchValueTensorLiteral"]
        RT["Rewrite Phase<br/>Create quantize + dequantize"]
    end
    
    FQ -.-> MT
    MT --> CT
    CT --> RT
    RT -.-> Q
    RT -.-> DQ
```

**Sources:** [pytorch_blade/tests/disc/pdl/pdll_files/common/fake_quant.pdll:14-73]()

### Quantized GEMM Fusion Pattern

The quantized GEMM pattern fuses dequantization, linear operation, and quantization into a single optimized kernel call:

```mermaid
graph TB
    subgraph "Original Pattern"
        IDQ["input_dequantize_op"] --> GEMM["torch.aten.linear"]
        WDQ["weight_dequantize_op"] --> GEMM
        BDQ["bias_dequantize_op"] --> GEMM
        GEMM --> OQ["output_quantize_op"]
    end
    
    subgraph "Fused Pattern"
        I["Input (quantized)"] --> CC["CustomCallV2Op<br/>ral_pdll_qgemm"]
        W["Weight (quantized)"] --> CC
        B["Bias (quantized)"] --> CC
        IS["Input Scale"] --> CC
        WS["Weight Scale"] --> CC
        OS["Output Scale"] --> CC
        CC --> OF["Output (quantized)"]
    end
    
    subgraph "Pattern Attributes"
        CTA["call_target_name:<br/>ral_pdll_qgemm"]
        IP["input_placements:<br/>device placement"]
        IL["input_layouts:<br/>memory layout"]
        CA["custom_attrs:<br/>transpose flags"]
    end
    
    CC --> CTA
    CC --> IP
    CC --> IL
    CC --> CA
```

**Sources:** [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll:14-98](), [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll:14-264]()

## Platform-Specific Patterns

### CPU vs GPU Pattern Differences

The PDLL system supports platform-specific optimizations through separate pattern files:

| Aspect | CPU Patterns | GPU Patterns |
|--------|-------------|-------------|
| **Device Attribute** | `"h"` (host) | `"d"` (device) |
| **Input Placements** | `"h,h,h,..."` | `"d,d,d,..."` or mixed |
| **Memory Layout** | `"*,BA,*,..."` | `"*,*,*,..."` |
| **Custom Attributes** | Weight/bias constants | Device-specific flags |

**CPU Pattern Example:**
```
SetAttr(infos.op, attr<"\"device\"">, attr<"\"h\"">);
SetAttr(infos.op, attr<"\"input_placements\"">, attr<"\"h,h,h,h,h,h,h,h,h\"">);
```

**GPU Pattern Example:**
```
SetAttr(infos.op, attr<"\"device\"">, attr<"\"d\"">);
SetAttr(infos.op, attr<"\"input_placements\"">, attr<"\"d,d,d,d,s,d,s,d,s\"">);
```

**Sources:** [pytorch_blade/tests/disc/pdl/pdll_files/cpu/dequant_gemm_quant.pdll:86-99](), [pytorch_blade/tests/disc/pdl/pdll_files/gpu/dequant_gemm_quant.pdll:86-98]()

## Pattern Loading and Application

### Test Infrastructure Integration

The PDLL system integrates with BladeDISC's test infrastructure through specialized test case classes:

```mermaid
graph TB
    subgraph "Test Base Classes"
        DTC["DiscPdlTestCase"]
        DQTC["DiscPdlQuantizationTestCase"]
        CPTC["CPUDiscPdlCase"]
        GPTC["GPUDiscPdlCase"]
    end
    
    subgraph "Pattern Loading"
        EPF["Environment Variables<br/>DISC_TORCH_PDL_FILES"]
        EPD["DISC_TORCH_PDLL_INCLUDE_DIRS"]
        PL["Pattern Loading Logic"]
    end
    
    subgraph "Test Execution"
        TSM["_test_torchscipte_to_mhlo"]
        TE2E["_test_e2e"]
        OM["optimize() function"]
    end
    
    DTC --> DQTC
    DTC --> CPTC
    DTC --> GPTC
    
    EPF --> PL
    EPD --> PL
    PL --> TSM
    PL --> TE2E
    TSM --> OM
    TE2E --> OM
```

**Pattern Loading Example:**
```python
env_var = {}
if pdll_files is not None:
    env_var["DISC_TORCH_PDL_FILES"] = pdll_files
if pdll_dirs is not None:
    env_var["DISC_TORCH_PDLL_INCLUDE_DIRS"] = pdll_dirs

with set_env(**env_var), cfg:
    opt_model = optimize(model, True, inp)
```

**Sources:** [pytorch_blade/tests/disc/testing_base.py:152-191](), [pytorch_blade/tests/disc/testing_base.py:140-227]()

## Advanced Pattern Features

### Weight-Only Quantization Patterns

Specialized patterns handle weight-only quantization scenarios, where only weights are quantized while activations remain in full precision:

```mermaid
graph LR
    subgraph "Weight-Only Pattern"
        WQ["weight_quantize_out"] --> WD["weight_dequantize_op"]
        WD --> WT["weight_transpose_op"]
        I["input"] --> GM["torch.aten.matmul"]
        WT --> GM
        GM --> B["bias_add (optional)"]
    end
    
    subgraph "Fused Implementation"
        IF["Input (f32)"] --> WOQ["CustomCallV2Op<br/>ral_pdll_weight_only_qgemm"]
        WQF["Weight (quantized)"] --> WOQ
        WSF["Weight Scale"] --> WOQ
        WZF["Weight Zero Point"] --> WOQ
        WOQ --> OF["Output (f32)"]
    end
    
    subgraph "Pattern Attributes"
        WSR["weight_should_be_reordered:<br/>true"]
        TP["transpose flags"]
    end
    
    WOQ --> WSR
    WOQ --> TP
```

**Sources:** [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll:2-49](), [pytorch_blade/tests/disc/pdl/pdll_files/gpu/weight_only_qgemm.pdll:52-107]()

### Dynamic Shape Support

PDLL patterns support dynamic shapes through shape inference and broadcasting operations:

**Helper Functions for Dynamic Shapes:**
- `InferTorchAtenTensorCatType`: Infers concatenation output shapes
- `GetTorchSizeFromTensor`: Extracts tensor dimension sizes
- `CreateTorchTransposeOp`: Creates transpose operations with proper shape inference

**Sources:** [pytorch_blade/tests/torch-disc-pdll/utils.cpp:300-343](), [pytorch_blade/tests/torch-disc-pdll/utils.cpp:376-397](), [pytorch_blade/tests/torch-disc-pdll/utils.cpp:507-530]()

## Integration with Optimization Pipeline

The PDLL system integrates seamlessly with BladeDISC's broader optimization pipeline, particularly in the context of quantization and kernel fusion. Patterns are applied during the MLIR transformation pipeline, enabling automatic detection and optimization of common operation sequences without manual intervention.

**Sources:** [pytorch_blade/tests/disc/testing_base.py:79-126](), [tao_compiler/mlir/disc/transforms/disc_quantized_dot_merge.cc:1-517]()