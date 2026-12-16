<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/BladeDISC · page 2 Core Compiler (DISC) · fetched 2026-11-17 -->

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

