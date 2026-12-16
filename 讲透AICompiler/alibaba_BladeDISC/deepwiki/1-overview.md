<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 1 Overview · fetched 2026-11-17 -->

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

