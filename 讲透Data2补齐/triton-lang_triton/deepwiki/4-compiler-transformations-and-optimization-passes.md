<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · page 4 Compiler Transformations and Optimization Passes · fetched 2026-11-22 -->

# Compiler Transformations and Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/triton/Dialect/TritonGPU/Transforms/Passes.h](include/triton/Dialect/TritonGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonGPU/Transforms/Passes.td](include/triton/Dialect/TritonGPU/Transforms/Passes.td)
- [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonGPU/Transforms/CMakeLists.txt)
- [python/src/passes.cc](python/src/passes.cc)

</details>



This document describes the MLIR transformation passes that optimize TritonGPU IR (TTGIR) before lowering to LLVM IR. These passes operate on the `TritonGPU` dialect, which extends the base `Triton` dialect with layout encoding attributes that describe how tensor data is distributed across GPU threads, warps, and CTAs.

For details on the IR dialects themselves, see [MLIR Dialects and IR System](#3). For backend-specific lowering, see [Backend Compilation and Code Generation](#5). For the complete compilation pipeline context, see [System Architecture and Compilation Flow](#1.1).

## Overview of the Transformation Pipeline

The TritonGPU transformation pipeline operates between two key stages: after conversion from Triton IR (TTIR) to TritonGPU IR (TTGIR) and before lowering to LLVM IR. The primary goals are to:

1.  **Minimize layout conversions** by propagating layouts and eliminating redundant `ttg.convert_layout` operations.
2.  **Enable hardware acceleration** by transforming operations to use specialized instructions (MMA, MFMA, Tensor Cores).
3.  **Hide memory latency** through software pipelining and prefetching.
4.  **Optimize memory access patterns** through coalescing and layout selection.

### Optimization Flow and Code Entities

The following diagram maps the logical optimization stages to the primary C++ classes and functions responsible for the transformations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LProp["Layout Propagation"]
        MatAcc["Matmul Acceleration"]
        DotOpt["Dot Operand Optimization"]
        MemCoal["Memory Coalescing"]
        LoopPipe["Loop Pipelining"]
        WarpSpec["Warp Specialization"]
    end

    subgraph "Code Entity Space"
        LP_Pass["createTritonGPURemoveLayoutConversions"]
        AM_Pass["createTritonGPUAccelerateMatmul"]
        SD_Pass["createTritonGPUOptimizeDotOperands"]
        Coal_Pass["createTritonGPUCoalesce"]
        Pipe_Pass["createTritonGPUPipeline"]
        WS_Pass["createTritonGPUAutomaticWarpSpecialization"]
    end

    LProp --> LP_Pass
    MatAcc --> AM_Pass
    DotOpt --> SD_Pass
    MemCoal --> Coal_Pass
    LoopPipe --> Pipe_Pass
    WarpSpec --> WS_Pass

    LP_Pass -- "Removes redundant ttg.convert_layout" --> TritonGPUDialect
    AM_Pass -- "Transforms tt.dot to hardware MMA" --> TritonGPUDialect
    SD_Pass -- "Optimizes dot operand layouts" --> TritonGPUDialect
    Coal_Pass -- "Optimizes memory access patterns" --> TritonGPUDialect
    Pipe_Pass -- "Applies software pipelining" --> TritonGPUDialect
    WS_Pass -- "Partitions work across warps" --> TritonGPUDialect
```
Sources: [python/src/passes.cc:81-82](), [python/src/passes.cc:75](), [python/src/passes.cc:79-80](), [python/src/passes.cc:63](), [python/src/passes.cc:71](), [python/src/passes.cc:73-74]()

## Layout Encoding and Conversion Operations

Layout encodings are MLIR attributes attached to tensor types that describe data distribution. Key encoding types include:

| Encoding Type | Purpose | Example Use |
| :--- | :--- | :--- |
| `BlockedEncodingAttr` | General-purpose distributed layout | Default layout for most operations |
| `NvidiaMmaEncodingAttr` | Optimized for NVIDIA Tensor Cores | Matrix multiplication accumulator |
| `AMDMfmaEncodingAttr` | Optimized for AMD Matrix Cores | Matrix multiplication on AMD GPUs |
| `DotOperandEncodingAttr` | Specialized for dot product operands | Matrix multiplication inputs |
| `SliceEncodingAttr` | Reduced-dimension layout | Result of `reduce` operations |
| `SwizzledSharedEncodingAttr` | Swizzled shared memory layout | Avoiding bank conflicts in Smem |

The `ttg.convert_layout` operation changes a tensor's layout encoding:

```mlir
%1 = ttg.convert_layout %0 : tensor<64x64xf32, #blocked>
                            -> tensor<64x64xf32, #mma>
```

**Cost of Conversions**: Layout conversions typically require data movement through shared memory or warp shuffle instructions, making them expensive. The optimization passes aim to minimize these conversions while ensuring operations receive data in optimal layouts.

Sources: [include/triton/Dialect/TritonGPU/Transforms/Passes.td:200-202]()

## Layout Propagation and Conversion Removal

The `RemoveLayoutConversions` pass (`createTritonGPURemoveLayoutConversions`) is the primary optimization for eliminating redundant layout conversions [python/src/passes.cc:81-82](). It consists of two main components: `LayoutPropagation` and `LayoutRematerialization`.

For details, see [Layout Propagation and Conversion Removal](#4.1).

### LayoutPropagation Algorithm
The `LayoutPropagation` class implements a four-phase algorithm:
1.  **initAnchorLayout()**: Identifies "anchor" ops (Load, Store, Dot) that have layouts we want to preserve.
2.  **propagateLayout()**: Recursively propagates layouts to users and operands until a fix-point is reached.
3.  **resolveConflicts()**: Decides which layout to keep when multiple candidates exist.
4.  **rewrite()**: Walks the function in dominance order to rewrite the IR with the selected layouts.

### LayoutRematerialization
This class implements backward rematerialization to produce the result layout directly rather than converting it, which is often profitable for "cheap" operations like constants, splats, or elementwise arithmetic.

Sources: [lib/Dialect/TritonGPU/Transforms/RemoveLayoutConversions.cpp]()

## Matrix Multiplication Acceleration

The `AccelerateMatmul` pass (`createTritonGPUAccelerateMatmul`) transforms `tt.dot` operations to use hardware matrix multiplication units (Tensor Cores) [python/src/passes.cc:75]().

For details, see [Matrix Multiplication Acceleration](#4.2).

**MMA Version Selection**:
The compiler selects the highest supported MMA version via `getMMAVersionSafe` based on hardware compute capability.
*   **v2**: Ampere/Turing (`mma.sync.m16n8k8`).
*   **v3**: Hopper (`wgmma`).
*   **v5**: Blackwell (`tcgen05.mma`).

**Instruction Shape Determination**:
The `mmaVersionToInstrShape` function calculates the specific hardware instruction shape (e.g., 16x16x16 for MMAv3) based on the version, tensor shape, and data types.

Sources: [lib/Dialect/TritonGPU/Transforms/AccelerateMatmul.cpp](), [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt:3]()

## Dot Operand Optimization

The `OptimizeDotOperands` pass (`createTritonGPUOptimizeDotOperands`) refines the layouts of operands feeding into matrix multiplication to ensure they match hardware requirements and minimize shared memory bank conflicts [python/src/passes.cc:79-80]().

For details, see [Dot Operand Optimization](#4.3).

**Key Transformations**:
*   **SwizzleShmemConvert**: Changes the encoding of shared memory converts to a `SwizzledSharedEncodingAttr` to avoid bank conflicts.
*   **FuseTransMMAV3Plus**: Folds `tt.trans` into `LocalAllocOp` when targeting MMAv3/v5, which can handle transposed layouts natively.
*   **ReshapeMemDesc**: Optimizes reshapes by converting them to `MemDescReshapeOp`, pushing the transformation into memory descriptors.

Sources: [lib/Dialect/TritonGPU/Transforms/OptimizeDotOperands.cpp](), [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt:12]()

## Loop Pipelining and Software Pipelining

The Loop Pipeliner (`createTritonGPUPipeline`) overlaps memory transfers with computation by transforming loops into a pipelined form with multiple stages [python/src/passes.cc:71](). This involves passes like `createTritonGPUAssignLatencies` and `createTritonGPUScheduleLoops` [python/src/passes.cc:68-70]().

For details, see [Loop Pipelining and Software Pipelining](#4.4).

The transformation utilizes `scf::ForOp` and `scf::WhileOp` signature replacement utilities to manage cross-stage values. It generates a prologue for initial loads and an epilogue for final computations. The `createTritonGPUFuseNestedLoops` pass can fuse nested loops for better pipelining [python/src/passes.cc:98]().

```mermaid
graph TD
    subgraph "Loop Pipelining Passes"
        AssignLatencies["createTritonGPUAssignLatencies"]
        ScheduleLoops["createTritonGPUScheduleLoops"]
        Pipeline["createTritonGPUPipeline"]
        FuseNestedLoops["createTritonGPUFuseNestedLoops"]
    end

    AssignLatencies --> ScheduleLoops
    ScheduleLoops --> Pipeline
    FuseNestedLoops --> Pipeline
```
Sources: [python/src/passes.cc:68-71](), [python/src/passes.cc:98](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:6-26](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:29-41](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:43-50](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:83-97]()

## Prefetching and Asynchronous Operations

The Prefetcher pass (`createTritonGPUPrefetch`) inserts asynchronous operations to move data from global memory to shared memory before it is needed by compute units [python/src/passes.cc:74]().

For details, see [Prefetching and Asynchronous Operations](#4.5).

This pass utilizes `triton::gpu::AsyncCopyGlobalToLocalOp` and hardware features like NVIDIA TMA to overlap data movement with execution. The `getMemAccessPtr` utility identifies candidate operations for prefetching. The `createTritonGPUCoalesceAsyncCopy` pass further optimizes these operations [python/src/passes.cc:99-100]().

Sources: [python/src/passes.cc:74](), [python/src/passes.cc:99-100](), [lib/Dialect/TritonGPU/Transforms/Prefetch.cpp](), [lib/Dialect/TritonGPU/Transforms/CMakeLists.txt:26]()

## Memory Coalescing and Access Optimization

This pass (`createTritonGPUCoalesce`) analyzes memory access patterns to ensure that global memory loads and stores are coalesced, maximizing throughput [python/src/passes.cc:63]().

For details, see [Memory Coalescing and Access Optimization](#4.6).

The `getNumElementsPerThread` utility function calculates the optimal number of elements a single thread should process based on `ModuleAxisInfoAnalysis` (divisibility and contiguity) of the pointers. It caps vectorization based on hardware limits via `getMaxElementsPerThread`. The `createTritonGPUOptimizeThreadLocality` pass also contributes to memory access optimization [python/src/passes.cc:64-65]().

Sources: [python/src/passes.cc:63-65](), [lib/Dialect/TritonGPU/Transforms/Coalesce.cpp](), [lib/Dialect/TritonGPU/Transforms/OptimizeThreadLocality.cpp]()

## Memory Analysis and Allocation

Before lowering to LLVM, the compiler must analyze shared memory requirements and allocate specific offsets for local buffers. This is handled by passes like `createAllocateSharedMemory` and `createTritonGPUGlobalScratchAllocationPass` [python/src/passes.cc:91-93]().

For details, see [Memory Analysis and Allocation](#4.7).

This involves:
*   **Liveness Analysis**: Determining the lifetime of shared memory buffers to allow reuse of memory space using `mlir::dataflow::LivenessAnalysis`.
*   **Allocation Analysis**: Calculating the total shared memory size required by the kernel.
*   **Offset Assignment**: Assigning `base + offset` addresses to `ttg.local_alloc` operations.
*   **TMEM Allocation**: The `createTritonGPUHoistTMEMAlloc` pass hoists TMEM allocations out of loops [python/src/passes.cc:66-67]().

Sources: [python/src/passes.cc:66-67](), [python/src/passes.cc:91-93](), [lib/Dialect/TritonGPU/Transforms/HoistTMEMAlloc.cpp](), [lib/Dialect/TritonGPU/Transforms/AllocateSharedMemory.cpp]()

## Warp Specialization

Warp specialization (`createTritonGPUAutomaticWarpSpecialization`) partitions available warps in a CTA into specialized groups (e.g., "producers" and "consumers") [python/src/passes.cc:73-74](). This involves passes like `createTritonGPUOptimizePartitionWarps` and `createTritonGPUPartitionScheduling` [include/triton/Dialect/TritonGPU/Transforms/Passes.td:160-177]().

For details, see [Warp Specialization](#4.8).

The `warpsPerTileV3` function determines how warps are distributed for MMAv3, often assigning warps to a single axis to facilitate reductions within the same warp group. The `createTritonGPUNormalizeWSWhileLoops` and `createTritonGPUPartitionLoops` passes are also part of this transformation [include/triton/Dialect/TritonGPU/Transforms/Passes.td:123-157]().

Sources: [python/src/passes.cc:73-74](), [python/src/passes.cc:113-114](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:99-121](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:123-140](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:143-157](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:160-167](), [include/triton/Dialect/TritonGPU/Transforms/Passes.td:169-177]()

---

