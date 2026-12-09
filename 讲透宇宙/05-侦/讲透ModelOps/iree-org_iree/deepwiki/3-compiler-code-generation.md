<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 3 Compiler Code Generation · fetched 2026-11-28 -->

# Compiler Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/Passes.h](compiler/src/iree/compiler/Codegen/Common/Passes.h)
- [compiler/src/iree/compiler/Codegen/Common/Passes.td](compiler/src/iree/compiler/Codegen/Common/Passes.td)
- [compiler/src/iree/compiler/Codegen/Common/PatchFuncOps.cpp](compiler/src/iree/compiler/Codegen/Common/PatchFuncOps.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/BUILD.bazel](compiler/src/iree/compiler/Codegen/Common/test/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Common/test/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Common/test/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops.mlir](compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops.mlir)
- [compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops_spec.mlir](compiler/src/iree/compiler/Codegen/Common/test/patch_func_ops_spec.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.h](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.h)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenDialect.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenInterfaces.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenInterfaces.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenLibraryManager.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenLibraryManager.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.cpp](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.td](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenOps.td)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/roundtrip.mlir](compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/test/roundtrip.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/invalid.mlir](compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/test/invalid.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp)
- [compiler/src/iree/compiler/Codegen/Passes.h](compiler/src/iree/compiler/Codegen/Passes.h)
- [compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp](compiler/src/iree/compiler/Codegen/SPIRV/Passes.cpp)

</details>



This document covers IREE's compiler code generation system, which transforms high-level MLIR operations into optimized target-specific code for CPU, GPU, and other hardware platforms. The code generation system implements multiple backend-specific pipelines with hardware-aware optimizations, tiling strategies, and vectorization techniques.

## Architecture Overview

IREE's code generation system is organized around multiple backend-specific pipelines that share common infrastructure while providing specialized optimizations for different target architectures. The primary entry point for determining if a function is a dispatch kernel is `isEntryPoint` [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:92-94]().

### Code Generation Backend Architecture

```mermaid
graph TB
    subgraph "Input IR"
        MLIR["MLIR Input<br/>Flow/Stream/LinalgExt"]
    end
    
    subgraph "Backend Selection"
        CONFIG["Target Configuration<br/>HAL::ExecutableTargetAttr"]
        STRATEGY["Strategy Selection<br/>DispatchLoweringPassPipeline"]
    end
    
    subgraph "CPU Backend"
        LLVMCPU["LLVMCPULowerExecutableTargetPass"]
        CPUPIPELINE["CPU Pass Pipeline<br/>KernelDispatch<br/>Tiling & Vectorization"]
        CPUOUTPUT["CPU LLVM IR"]
    end
    
    subgraph "GPU Backend"
        LLVMGPU["LLVMGPULowerExecutableTargetPass"]
        GPUPIPELINE["GPU Pass Pipeline<br/>TileAndFuse<br/>VectorDistribute"]
        GPUOUTPUT["CUDA/ROCm LLVM IR"]
    end
    
    subgraph "SPIRV Backend"
        SPIRV["SPIRV Pass Pipeline"]
        SPIRVOUTPUT["SPIR-V Code"]
    end
    
    MLIR --> CONFIG
    CONFIG --> STRATEGY
    STRATEGY --> LLVMCPU
    STRATEGY --> LLVMGPU  
    STRATEGY --> SPIRV
    
    LLVMCPU --> CPUPIPELINE
    LLVMGPU --> GPUPIPELINE
    
    CPUPIPELINE --> CPUOUTPUT
    GPUPIPELINE --> CPUOUTPUT
    SPIRV --> SPIRVOUTPUT
    
    style LLVMCPU fill:none
    style LLVMGPU fill:none
    style SPIRV fill:none
```

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:177-191](), [compiler/src/iree/compiler/Codegen/Common/Passes.h:38-50](), [compiler/src/iree/compiler/Codegen/Common/Passes.td:124-127]()

### Pass Pipeline System

The code generation system is built around configurable pass pipelines that apply backend-specific transformations. Each backend implements specialized pipelines for different operation types and optimization strategies.

```mermaid
graph LR
    subgraph "Common Infrastructure"
        PASSUTILS["PassUtils<br/>Configuration Tracking"]
        BUFFERIZATION["Bufferization<br/>IREEComprehensiveBufferize"]
        VECTORIZATION["GenericVectorizationPass"]
    end
    
    subgraph "CPU Pipelines" 
        CPUMULTI["Multi-Tiling Expert"]
        CPUCONV["Conv Tile Decompose"] 
        CPUMMT4D["Mmt4d Tiling"]
        CPUDATA["Data Tiling"]
    end
    
    subgraph "GPU Pipelines"
        GPUTILEFUSE["Tile And Fuse"]
        GPUVECDIST["Vector Distribute"]
        GPUVECTORIZE["Vectorization"]
        GPUTRANSPOSE["Transpose"]
    end
    
    PASSUTILS --> CPUMULTI
    PASSUTILS --> GPUTILEFUSE
    BUFFERIZATION --> CPUMULTI
    BUFFERIZATION --> GPUTILEFUSE
    VECTORIZATION --> CPUCONV
    VECTORIZATION --> GPUVECTORIZE
    
    style PASSUTILS fill:none
    style BUFFERIZATION fill:none
    style VECTORIZATION fill:none
```

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.h:57-61](), [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:168-172](), [compiler/src/iree/compiler/Codegen/Common/Passes.td:53-61]()

## Core Infrastructure

### Lowering Configuration and Attributes
IREE uses a specific attribute system to drive code generation. The `LoweringConfigAttr` defines tiling and vectorization parameters [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:41-42](). Workgroup mapping is handled via the `WorkgroupMappingAttr`, which maps distributed loops to `hal.workgroup.id` values [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td:29-31]().

Sources: [compiler/src/iree/compiler/Codegen/Dialect/Codegen/IR/IREECodegenAttrs.td:29-85]()

### Common Pass Library
Many optimizations are shared across backends:
*   **Vectorization**: `GenericVectorizationPass` infers vector sizes from IR or configurations [compiler/src/iree/compiler/Codegen/Common/GenericVectorization.cpp:38-40]().
*   **Bufferization**: `IREEComprehensiveBufferizePass` handles the transition from tensors to memrefs [compiler/src/iree/compiler/Codegen/Common/Passes.h:89-92]().
*   **Arithmetic Emulation**: `ConvertUnsupportedFloatArithPass` emulates types like fp8 on hardware that lacks native support [compiler/src/iree/compiler/Codegen/Common/Passes.td:131-134]().
*   **Type Emulation**: `EmulateNarrowTypePass` handles narrow integer types [compiler/src/iree/compiler/Codegen/Common/Passes.td:191-193]().

For details, see [Code Generation Utilities and Infrastructure](#3.5).

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.td:16-160](), [compiler/src/iree/compiler/Codegen/Common/Passes.h:37-62]()

## Backend Specifics

### LLVM CPU Backend
The CPU backend targets various architectures (x86, ARM, RISC-V) using `LLVMCPULowerExecutableTargetPass`. It employs heuristics for multi-level tiling and supports architecture-specific features like AVX-512 or SVE [compiler/src/iree/compiler/Codegen/Utils/Utils.h:101-106]().

For details, see [LLVM CPU Backend](#3.2).

Sources: [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUPasses.h:1-30]()

### LLVM GPU Backend
The GPU backend focuses on mapping work to threads and subgroups. It includes logic for `NVVM` (CUDA) and `ROCDL` (ROCm) targets. Key passes include `LLVMGPUVectorDistribute` and shared memory management [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.h:1-40]().

For details, see [LLVM GPU Backend](#3.1).

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/Passes.cpp:1-40]()

### GPU Target Configuration and MMA
Optimization for Matrix-Multiply-Accumulate (MMA) instructions is central to GPU performance. This involves `MMAAttr` and `VirtualMMAAttr` to describe hardware intrinsics [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:1-50]().

For details, see [GPU Target Configuration and MMA Optimization](#3.3).

Sources: [compiler/src/iree/compiler/Codegen/Dialect/GPU/IR/IREEGPUAttrs.td:1-80]()

## Transform Dialect Extensions
IREE extends the MLIR Transform Dialect to allow scriptable code generation. Extensions include `ApplyIREELinalgElementwiseGreedyFusionPatternsOp` and GPU-specific mapping operations [compiler/src/iree/compiler/Codegen/Common/Passes.h:34-36]().

For details, see [Transform Dialect Extensions](#3.4).

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.h:32-36]()

## Common GPU Optimization Passes
A library of shared GPU optimizations provides tiling and distribution (e.g., `TileAndDistributeToWorkgroupsUsingForallOpPass`), memory management, and pipelining [compiler/src/iree/compiler/Codegen/Common/Passes.td:1-40]().

For details, see [Common GPU Optimization Passes](#3.6).

Sources: [compiler/src/iree/compiler/Codegen/Common/Passes.td:1-1271]()

## Code Generation Utilities
The system relies on a set of utilities for querying target information, such as `isLLVMCPUBackend`, `isROCMBackend`, and `isGPUBackend` [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:177-193](). It also provides logic for identifying entry points [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:63-64]().

Sources: [compiler/src/iree/compiler/Codegen/Utils/Utils.cpp:1-200]()

---

