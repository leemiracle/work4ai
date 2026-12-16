<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemmlowp · page 4 Data Processing Pipeline · fetched 2026-11-17 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/block_params.h](internal/block_params.h)
- [internal/common.h](internal/common.h)
- [internal/compute.h](internal/compute.h)
- [internal/output.h](internal/output.h)
- [internal/output_neon.h](internal/output_neon.h)
- [internal/pack.h](internal/pack.h)
- [internal/pack_neon.h](internal/pack_neon.h)
- [internal/unpack.h](internal/unpack.h)
- [public/output_stages.h](public/output_stages.h)
- [test/benchmark.cc](test/benchmark.cc)

</details>



This document provides a comprehensive overview of the four-stage data processing pipeline that forms the core of gemmlowp's GEMM execution engine. The pipeline transforms input matrices through optimized data layouts, performs cache-aware computation, and applies flexible post-processing to produce final results.

For information about the overall GEMM execution architecture, see [Core Architecture](#3). For details about platform-specific kernel implementations, see [Kernel System](#6).

## Pipeline Overview

The gemmlowp data processing pipeline consists of four sequential stages that work together to optimize matrix multiplication performance:

```mermaid
flowchart TD
    INPUT["Input Matrices<br/>(LHS & RHS)"] --> PACK["Pack Stage<br/>Data Layout Optimization"]
    PACK --> COMPUTE["Compute Stage<br/>Cache-Aware Kernel Execution"]
    COMPUTE --> UNPACK["Unpack Stage<br/>Result Processing"]
    UNPACK --> OUTPUT["Output Pipeline<br/>Post-Processing & Final Storage"]
    OUTPUT --> RESULT["Final Result Matrix"]
    
    PACK --> PLB["PackedSideBlock<br/>Optimized Data Layout"]
    COMPUTE --> PR["PackedResult<br/>Raw Computation Output"]
    UNPACK --> INT32["int32 Accumulator Values"]
    OUTPUT --> FINAL["Quantized Final Values"]
```

**Four-Stage Data Processing Pipeline**

Each stage is designed to maximize performance through different optimization strategies:

| Stage | Primary Optimization | Key Data Structure | Main Function |
|-------|---------------------|-------------------|---------------|
| Pack | Data layout and prefetching | `PackedSideBlock` | Cache-friendly memory access |
| Compute | Kernel execution and blocking | `PackedResult` | Arithmetic throughput |
| Unpack | Zero-point compensation | Raw `int32` arrays | Numerical accuracy |
| Output | Quantization and casting | Final data types | Memory efficiency |

Sources: [internal/pack.h:39-128](), [internal/compute.h:28-103](), [internal/unpack.h:30-56](), [internal/output.h:33-567]()

## Stage 1: Data Packing

The packing stage transforms input matrix blocks into memory layouts optimized for kernel consumption. This stage is implemented primarily through the `PackedSideBlock` template class and the `PackLhs`/`PackRhs` functions.

```mermaid
flowchart LR
    subgraph INPUT ["Input Matrix Blocks"]
        LHS["LHS Matrix Block<br/>MatrixMap"]
        RHS["RHS Matrix Block<br/>MatrixMap"]
    end
    
    subgraph PACK_PROCESS ["Packing Process"]
        SM["SideMap<br/>Width/Depth Addressing"]
        PRB["PackingRegisterBlock<br/>Small Block Processing"]
        PSI["PackSideBlockImpl<br/>Large-Scale Packing"]
    end
    
    subgraph PACKED ["Packed Data"]
        PSB_L["PackedSideBlock<br/>(LHS Format)"]
        PSB_R["PackedSideBlock<br/>(RHS Format)"]
        SUMS["sums_of_each_slice<br/>int32 arrays"]
    end
    
    LHS --> SM
    RHS --> SM
    SM --> PRB
    PRB --> PSI
    PSI --> PSB_L
    PSI --> PSB_R
    PSI --> SUMS
```

**Data Packing Architecture**

The `PackedSideBlock` class provides the core abstraction for packed data:

- **Memory Management**: Uses `Allocator::Handle` for buffer management
- **Sequential Access**: Position-based traversal optimized for computation order
- **Format Awareness**: Templated on `KernelSideFormat` for platform-specific layouts
- **Sum Computation**: Maintains `sums_of_each_slice` arrays for zero-point compensation

Key packing operations are performed by `PackingRegisterBlock`, which handles register-sized data blocks and can be specialized for SIMD architectures. The generic implementation in [internal/pack.h:207-290]() shows the two-step process: completing partial blocks through zero-extension, then packing complete blocks into the destination format.

Sources: [internal/pack.h:39-128](), [internal/pack.h:207-290](), [internal/pack.h:402-430]()

## Stage 2: Compute Stage

The compute stage orchestrates kernel execution using cache-aware blocking strategies. The `ComputeImpl` class manages the nested loop structure that processes packed data through multiple cache hierarchy levels.

```mermaid
flowchart TD
    subgraph INPUTS ["Compute Inputs"]
        PLB["PackedLhs<br/>Packed LHS Data"]
        PRB["PackedRhs<br/>Packed RHS Data"]
        KERNEL["KernelBase<br/>Platform Kernel"]
        BP["BlockParams<br/>Cache Parameters"]
    end
    
    subgraph COMPUTE_IMPL ["ComputeImpl Execution"]
        L2["L2 Cache Level<br/>Depth Iteration"]
        L1["L1 Cache Level<br/>Row/Col Iteration"]
        RUN["ComputeRun<br/>Kernel Invocation"]
    end
    
    subgraph OUTPUT ["Compute Output"]
        PR["PackedResult<br/>Raw int32 Results"]
        RESULT_BLOCK["MatrixMap Block<br/>Column-Major Layout"]
    end
    
    PLB --> COMPUTE_IMPL
    PRB --> COMPUTE_IMPL
    KERNEL --> RUN
    BP --> L2
    
    L2 --> L1
    L1 --> RUN
    RUN --> PR
    PR --> RESULT_BLOCK
```

**Compute Stage Architecture**

The compute stage implements a three-level nested loop structure:

1. **L2 Level**: Processes depth in `l1_depth` increments to fit in L1 cache
2. **L1 Level**: Processes rows and columns in kernel-sized blocks
3. **Run Level**: Invokes the actual kernel through `KernelBase::Run`

The `ComputeRun` method [internal/compute.h:79-89]() performs the critical kernel invocation, seeking to the correct positions in packed data and calling the platform-specific kernel with appropriate strides and data pointers.

Sources: [internal/compute.h:28-103](), [internal/compute.h:51-63](), [internal/compute.h:79-89]()

## Stage 3: Data Unpacking

The unpacking stage processes raw computation results, applying zero-point compensation and preparing data for the output pipeline. This stage handles the mathematical complexities of quantized arithmetic.

```mermaid
flowchart LR
    subgraph UNPACK_INPUT ["Unpacking Inputs"]
        PR["PackedResult<br/>int32 Matrix"]
        LHS_SUMS["lhs_sums_of_each_slice<br/>VectorMap"]
        RHS_SUMS["rhs_sums_of_each_slice<br/>VectorMap"]
        OFFSETS["LhsOffset & RhsOffset<br/>Zero-point Values"]
    end
    
    subgraph UNPACK_PROCESS ["UnpackResultBlock Process"]
        LOAD["Load<RegisterBlockType><br/>Load Raw Values"]
        COMPENSATE["Zero-point Compensation<br/>BroadcastMulAdd Operations"]
        PIPELINE["OutputPipelineExecutor<br/>Apply Transformations"]
    end
    
    subgraph UNPACK_OUTPUT ["Unpacking Output"]
        FINAL["Final Result Matrix<br/>Processed Values"]
    end
    
    PR --> LOAD
    LHS_SUMS --> COMPENSATE
    RHS_SUMS --> COMPENSATE
    OFFSETS --> COMPENSATE
    LOAD --> COMPENSATE
    COMPENSATE --> PIPELINE
    PIPELINE --> FINAL
```

**Data Unpacking Process**

The unpacking process implements the mathematical formula for converting raw accumulator values to properly offset results. The key operations in `UnpackResultBlock` [internal/unpack.h:89-127]() include:

1. **Loading**: Raw `int32` values from `PackedResult` into register blocks
2. **Compensation**: Zero-point arithmetic using `BroadcastMulAdd` operations
3. **Pipeline**: Applying the output pipeline for final transformations

The unpacking stage handles different register block sizes (1x1, 4x1, 8x1, 4x4, 8x4) to optimize for various matrix geometries and maintain efficient memory access patterns.

Sources: [internal/unpack.h:30-56](), [internal/unpack.h:89-127](), [internal/unpack.h:132-276]()

## Stage 4: Output Pipeline

The output pipeline provides a flexible framework for applying post-processing transformations to unpacked results. The pipeline is implemented as a compile-time sequence of output stages that can include quantization, clamping, bias addition, and type casting.

```mermaid
flowchart LR
    subgraph PIPELINE_STAGES ["Output Pipeline Stages"]
        QUANTIZE["OutputStageQuantizeDown<br/>Scale & Shift Operations"]
        BIAS["OutputStageBiasAddition<br/>Vector Broadcast"]
        CLAMP["OutputStageClamp<br/>Min/Max Bounds"]
        CAST["OutputStageSaturatingCast<br/>Type Conversion"]
    end
    
    subgraph EXECUTION ["Pipeline Execution"]
        EXECUTOR["OutputPipelineExecutor<br/>Recursive Evaluation"]
        EVAL["OutputStageEvalImpl<br/>Stage-specific Logic"]
        STORE["StoreFinalOutput<br/>Memory Storage"]
    end
    
    INT32_IN["int32 Input Values"] --> QUANTIZE
    QUANTIZE --> BIAS
    BIAS --> CLAMP
    CLAMP --> CAST
    CAST --> EXECUTOR
    EXECUTOR --> EVAL
    EVAL --> STORE
    STORE --> FINAL_OUT["Final Output Matrix"]
```

**Output Pipeline Architecture**

The output pipeline uses template metaprogramming to create efficient, compile-time unrolled processing chains. Key components include:

- **Stage Definitions**: Various `OutputStage*` structs defining transformations [public/output_stages.h:40-205]()
- **Evaluation System**: `OutputStageEvalImpl` templates for stage-specific processing [internal/output.h:44-63]()
- **Pipeline Execution**: `OutputPipelineExecutor` managing the complete transformation chain [internal/output.h:536-567]()

Platform-specific optimizations are provided through SIMD implementations, such as the NEON specializations in [internal/output_neon.h:26-693]() that implement efficient saturating casts and register block operations.

Common output pipeline configurations include:
- **Standard**: Quantization + Saturating cast to uint8
- **Bias Addition**: Quantization + Bias + Saturating cast
- **Activation**: Quantization + Clamp (ReLU) + Saturating cast

Sources: [internal/output.h:33-567](), [public/output_stages.h:40-205](), [internal/output_neon.h:26-693]()

## Pipeline Integration

The four stages work together through well-defined interfaces that maintain data flow and optimize memory access patterns. The complete pipeline flow is orchestrated by higher-level GEMM functions that manage block scheduling and threading.

```mermaid
flowchart TD
    subgraph INTEGRATION ["Pipeline Integration"]
        SINGLE["SingleThreadGemm<br/>Sequential Execution"]
        MULTI["MultiThreadGemm<br/>Parallel Execution"]
        DISPATCH["DispatchGemmShape<br/>Size-based Selection"]
    end
    
    subgraph MEMORY ["Memory Management"]
        ALLOCATOR["Allocator<br/>Handle-based Buffers"]
        BLOCKS["BlockParams<br/>Cache-aware Sizing"]
    end
    
    subgraph COORDINATION ["Stage Coordination"]
        PACK_COORD["Pack Coordination<br/>PackLhs + PackRhs"]
        COMPUTE_COORD["Compute Coordination<br/>ComputeImpl::Compute"]
        UNPACK_COORD["Unpack Coordination<br/>UnpackResult"]
        OUTPUT_COORD["Output Coordination<br/>OutputPipelineExecutor"]
    end
    
    SINGLE --> PACK_COORD
    MULTI --> PACK_COORD
    DISPATCH --> SINGLE
    DISPATCH --> MULTI
    
    ALLOCATOR --> PACK_COORD
    BLOCKS --> COMPUTE_COORD
    
    PACK_COORD --> COMPUTE_COORD
    COMPUTE_COORD --> UNPACK_COORD
    UNPACK_COORD --> OUTPUT_COORD
```

**Pipeline Integration and Coordination**

The pipeline stages are coordinated through the main GEMM execution functions, which handle:

- **Memory Allocation**: Using `Allocator` for efficient buffer management
- **Block Scheduling**: Applying `BlockParams` for cache-friendly data access
- **Stage Sequencing**: Ensuring proper data flow between pipeline stages
- **Error Handling**: Managing partial blocks and boundary conditions

The integration ensures that each stage receives appropriately formatted data while maintaining the performance optimizations that make gemmlowp efficient for low-precision matrix operations.

Sources: [internal/common.h:34-182](), [internal/block_params.h:32-143](), [test/benchmark.cc:70-136]()

---

