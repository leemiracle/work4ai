<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · extra page GPU Kernel Configuration and Scheduling Heuristics · fetched 2026-11-28 -->

# GPU Kernel Configuration and Scheduling Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp](compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp)
- [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h](compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h)
- [compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.cpp](compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.h](compiler/src/iree/compiler/Codegen/Common/TileAndFuseUtils.h)
- [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp](compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp)
- [compiler/src/iree/compiler/Codegen/Common/test/tile_and_distribute_workgroups_using_forall.mlir](compiler/src/iree/compiler/Codegen/Common/test/tile_and_distribute_workgroups_using_forall.mlir)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/BUILD.bazel](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/BUILD.bazel)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/CMakeLists.txt](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.h](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.h)
- [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ReductionConfigUtils.cpp](compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ReductionConfigUtils.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUTileAndFuseProducerConsumer.cpp](compiler/src/iree/compiler/Codegen/LLVMCPU/LLVMCPUTileAndFuseProducerConsumer.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_non_root_op.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_non_root_op.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_root_op.mlir](compiler/src/iree/compiler/Codegen/LLVMCPU/test/tile_and_fuse_producer_consumer_anchoring_root_op.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/Verifiers.cpp](compiler/src/iree/compiler/Codegen/LLVMGPU/Verifiers.cpp)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_igemm_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_igemm_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse_gfx950.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_tile_and_fuse_gfx950.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_vector_distribute_reduction_gfx942.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/config_vector_distribute_reduction_gfx942.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_igemm_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_igemm_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_tile_and_fuse.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/ROCDL/pipeline_tile_and_fuse.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matmul.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matmul.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matvec.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_matvec.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_root_op_attribute.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/config_root_op_attribute.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/conv_pipeline_test_cuda.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/conv_pipeline_test_cuda.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/horizontal_fusion_pipeline.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/horizontal_fusion_pipeline.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_cuda.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_cuda.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_rocm.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_rocm.mlir)
- [compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_softmax_rocm.mlir](compiler/src/iree/compiler/Codegen/LLVMGPU/test/reduction_pipeline_softmax_rocm.mlir)
- [compiler/src/iree/compiler/Codegen/Utils/GPUUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/GPUUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/GPUUtils.h](compiler/src/iree/compiler/Codegen/Utils/GPUUtils.h)

</details>



## Purpose and Scope

This page documents heuristics used in IREE’s LLVMGPU backend to select GPU lowering strategies and configure kernel scheduling parameters. It covers the pipeline-specific heuristics functions for configuring matrix multiplication (matmul), implicit GEMM (IGEMM) convolution lowering, and generic tile-and-fuse lowering found in `ConfigUtils.cpp`, the MMA schedule deduction and representation in `GPUHeuristics.h/cpp`, and the tiling-distribution pass for workgroups based on `scf.forall` ops.

The main goals of these heuristics are to produce an efficient GPU kernel configuration that respects hardware constraints such as workgroup size, shared memory capacity, and MMA intrinsic capabilities, while optimizing for data reuse and parallelism.

The configuration produces two key pieces of IR metadata:
- A `IREE::GPU::LoweringConfigAttr` attached to the tiled operation, encapsulating tile sizes, reduction tiles, subgroup configuration, promotion info, etc.
- A `IREE::Codegen::TranslationInfoAttr` attached to the dispatch entry function, specifying the GPU pipeline to run (`TileAndFuse`, `VectorDistribute`, etc.) along with workgroup and subgroup sizes.

---

## System Overview and Configuration Pipeline

The LLVMGPU kernel configuration is implemented via an operation dispatch pass (`LLVMGPUSelectLoweringStrategyPass`), which inspects the operation type and selects a heuristic path for configuration.

### Pipeline Selection Logic

```mermaid
flowchart TD
    A["LLVMGPUSelectLoweringStrategyPass"] --> B{"Operation type?"}
    B -->|"matmul / generic contraction"| C{"TileAndFuse matmul flag\n(clGPUUseTileAndFuseMatmul)"}
    B -->|"convolution"| D{"IGEMM convolution flag\n(clLLVMGPUUseIgemm)"}
    B -->|"attention"| E["setAttentionIntrinsicBasedVectorDistributionConfig"]
    B -->|"inner_tiled / DataTiledMMA"| F["setDataTiledMmaInnerTiledLoweringConfig\n(ConfigUtils.cpp)"]
    B -->|"elementwise / reduction"| G["setTileAndFuseLoweringConfig\n(ConfigUtils.cpp)"]

    C -->|"true"| H["setTileAndFuseLoweringConfig\n(ConfigUtils.cpp)"]
    C -->|"false"| I["setMatmulVectorDistributionConfig\n(KernelConfig.cpp)"]

    D -->|"true"| J["setIGEMMConvolutionLoweringConfig\n(ConfigUtils.cpp)"]
    D -->|"false"| K["setConvolutionVectorDistributionConfig\n(KernelConfig.cpp)"]

    H --> L["LLVMGPUTileAndFuse pipeline"]
    I --> M["LLVMGPUVectorDistribute pipeline"]
    J --> L
    K --> M
    E --> M
    F --> L
    G --> L
```

This selection is influenced by command-line flags such as:
- `iree-codegen-llvmgpu-use-tile-and-fuse-matmul`
- `iree-codegen-llvmgpu-use-igemm`
- `iree-codegen-llvmgpu-use-vector-distribution`

These flags enable toggling between TileAndFuse and VectorDistribute pipelines for matmul and convolution.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:55-122](), [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp:59-136]()

---

## Command-Line Flags Affecting Configuration

| Flag | Default | Description |
|-------|----------|-------------|
| `iree-codegen-llvmgpu-use-tile-and-fuse-matmul` | `true` | Route matmul ops to the TileAndFuse pipeline. |
| `iree-codegen-llvmgpu-use-tile-and-fuse-convolution` | `true` | Enable tile-and-fuse pipeline for convolutions. |
| `iree-codegen-llvmgpu-use-igemm` | `true` | Use IGEMM lowering for convolutions. |
| `iree-codegen-llvmgpu-igemm-pad-convolution` | `true` | Enable padding for convolutions in IGEMM path. |
| `iree-codegen-llvmgpu-use-vector-distribution` | `true` | Enable vector distribution pipeline. |
| `iree-codegen-llvmgpu-use-reduction-vector-distribution` | `true` | Enable vector distribution for reduction ops. |
| `iree-codegen-llvmgpu-matmul-c-matrix-threshold` | `512*512` | Threshold between small vs. large matmul for MMA scheduling. |
| `iree-llvmgpu-prefetch-num-stages` | `nullopt` | Number of pipelining stages for shared memory prefetching. |
| `iree-llvmgpu-use-direct-load` | `true` | Use global load DMA for direct load operations. |

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:56-156]()

---

## Core Data Structures for MMA Scheduling

The GPU MMA scheduling logic is built around several key types:

```mermaid
classDiagram
    class GPUMatmulShapeType {
        +SmallVector mSizes
        +SmallVector nSizes
        +SmallVector kSizes
        +SmallVector batchSizes
        +Type aType
        +Type bType
        +Type cType
        +Type aScaleType
        +Type bScaleType
        +std::optional<GemmSizeKind> gemmSize
        +int64_t numHorizontallyFusedOps
    }

    class GPUIntrinsicType {
        +IREE::Codegen::InnerTileDescAttrInterface mmaKind
    }

    class GPUMMAHeuristicSeeds {
        +int64_t bestSubgroupCountPerWorkgroup
        +int64_t bestMNTileCountPerSubgroup
        +int64_t bestKTileCountPerSubgroup
        +std::optional<double> minUtilizationThreshold
        +std::optional<int64_t> boostMNTileCountPerSubgroup
    }

    class GPUMMASchedule {
        +IREE::Codegen::InnerTileDescAttrInterface mmaKind
        +SmallVector mSizes
        +SmallVector nSizes
        +SmallVector kSizes
        +SmallVector batchSizes
        +SmallVector mTileSizes
        +SmallVector nTileSizes
        +SmallVector kTileSizes
        +SmallVector mSubgroupCounts
        +SmallVector nSubgroupCounts
        +SmallVector workgroupBatchSizes
        +getTotalMSize()
        +getTotalNSize()
        +getTotalKSize()
        +getTotalMTileSize()
        +getTotalNTileSize()
        +getTotalWorkgroupBatchSize()
    }

    GPUMMASchedule --> GPUMatmulShapeType : extends
    GPUIntrinsicType --|> GPUMatmulShapeType
```

### Explanation of Key Fields in `GPUMMASchedule`

- **mmaKind**: The MMA intrinsic type used (e.g., MFMA, WMMA).
- **mSizes, nSizes, kSizes**: Sizes of a single MMA intrinsic along M/N/K.
- **mTileSizes, nTileSizes, kTileSizes**: Unrolling factors for intrinsic sizes per subgroup.
- **mSubgroupCounts, nSubgroupCounts**: Number of subgroups in the M/N dimensions.
- **workgroupBatchSizes**: Batch tiling at the workgroup level, used when M/N dimensions are small but need padding to intrinsic sizes.

The total tile size in the M dimension, for example, is computed as:
```
totalMSize = product(mSizes) * product(mTileSizes) * product(mSubgroupCounts)
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h:33-153]()

---

## MMA Schedule Deduction Algorithm: `deduceMMASchedule`

This function heuristically selects an MMA schedule based on the matrix shape, intrinsic candidate types, tuning seeds, hardware limits, and memory constraints.

### High-Level Steps

```mermaid
flowchart TD
    A["deduceMMASchedule(problem, intrinsics, seeds, ...)"] --> B["For each candidate MMA intrinsic"]
    B --> C["Check compatibility with problem shape and types"]
    C -->|"fail"| B
    C -->|"ok"| D["Pick best K tiling sizes given current intrinsic"]
    D --> E["Enumerate M/N tiling counts starting from seeds"]
    E --> F["Construct candidate GPUMMASchedule"]
    F --> G["Validate schedule compatibility and constraints"]
    G -->|"invalid"| E
    G -->|"valid"| H["Check shared memory budget fitting"]
    H -->|"fits"| I["Return viable MMA schedule"]
    H -->|"does not fit"| B
```

This process conveys an intelligent search over the tile sizes to maximize hardware usage, avoid shared memory exhaustion, and obtain a good match to the MMA intrinsic capabilities.

### Shared Memory Usage Calculation

Shared memory usage accounts for operands (LHS, RHS), scale operands for scaled MMA, and the result buffer (if promotion of C is enabled). It also accounts for multi-buffering when direct load DMA and prefetching stages are enabled.

```cpp
int64_t lhsSharedMemoryUsed =
    tileM * tileK * lhsBitwidth; // bits
int64_t rhsSharedMemoryUsed =
    numRhs * tileN * tileK * rhsBitwidth; // bits
int64_t aScaleSharedMemoryUsed =
    tileM * tileKo * lhsScaleBitwidth;
int64_t bScaleSharedMemoryUsed =
    numRhs * tileN * tileKo * rhsScaleBitwidth;

int64_t totalBits =
    lhsSharedMemoryUsed + rhsSharedMemoryUsed + aScaleSharedMemoryUsed + bScaleSharedMemoryUsed;

if (useDirectLoad && prefetchNumStages > 0) {
    totalBits *= prefetchNumStages; // Multi-buffering
}

int64_t totalBytes = totalBits / 8;
```

Sources: [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:73-106](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:119-143]()

---

## Key Heuristic Functions in `ConfigUtils.cpp`

### `setMatmulVectorDistributionConfig`

Called when vector distribution pipeline is chosen for matmul lowering instead of tile-and-fuse. Sets up workgroup size, subgroup size, and distribution patterns to enable vectorized loads and partial computations over all threads.

### `setIGEMMConvolutionLoweringConfig`

Selects the tile sizes and workgroup counts for convolutions lowered via IGEMM. It may pad convolutions and reorder loops to better fit MMA intrinsic layouts.

### `setTileAndFuseLoweringConfig`

Used for tile-and-fuse pipeline operations including convolutions, elementwise ops, reductions, and contracted ops (matmul). This function performs an arithmetic intensity analysis to classify the GEMM size (small, medium, large), then retrieves heuristic seeds accordingly, and attempts to deduce valid MMA schedules fitting shared memory.

```cpp
enum class GemmSizeKind {
  SmallGemm,
  MediumGemm,
  LargeGemm,
  VeryLargeGemm
};

GemmSizeKind classifyGemmBasedOnIntensity(double arithmeticIntensity) {
  if (arithmeticIntensity < smallCutoff) return SmallGemm;
  if (arithmeticIntensity < mediumCutoff) return MediumGemm;
  return LargeGemm;
}

GPUMMAHeuristicSeeds getGemmHeuristicSeeds(GemmSizeKind kind) {
  switch(kind) {
    case SmallGemm: return {2, 2, 4};
    case MediumGemm: return {4, 8, 4};
    case LargeGemm: return {4, 16, 2};
  }
}
```

This classification is dynamically computed based on target peak performance, memory bandwidth, and GEMM shape.

---

## Tile And Distribute to Workgroups Using `scf.forall` Pass

Configuration heuristics lead to tile sizes and distributions encoded in lowering config attributes, which are then used by the pass `TileAndDistributeToWorkgroupsUsingForallOpPass` to convert loops to GPU workgroups.

### Pass Overview (`TileAndDistributeToWorkgroupsUsingForallOpPass`)

- Identifies the tiled "root" operation with a workgroup tiling level in dispatch.
- Retrieves tiling sizes and interchange patterns from the operation's `lowering_config`.
- Applies tiling and distribution using `scf.forall` ops for parallelization across GPU workgroups.
- Ensures loops with unit trip counts or non-partitionable loops are not distributed unnecessarily.
- Supports an optional workgroup dimension transpose to reorder mapping.

### Logical Flow

```mermaid
graph TD
  A[Run on dispatch region] --> B[Find tiling info from last compute op]
  B --> C{Found tiling configuration?}
  C -->|No| D[Early exit]
  C -->|Yes| E[Get tile sizes and interchange order]
  E --> F[Set zero tile sizes on non-partitionable loops]
  F --> G[Set zero tile sizes on full tiles to avoid single trip loops]
  G --> H[Compute mapping attribute for distributed dimensions]
  H --> I[Apply scf.tileAndDistribute to generate tiled loops]
  I --> J[Set scf.forall parallel loops with GPU workgroup mappings]
  J --> K[Pass completes]
```

This pass bridges the lowering config to concrete GPU parallel loops in MLIR IR.

Sources: [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:30-140](), [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:171-174]()

---

## Detailed Data Flow from Operation to Kernel Execution

```mermaid
flowchart TD
subgraph "GPU Kernel Configuration"
    A1[Input Operation: matmul, conv, elementwise, etc.]
    A2["LLVMGPUSelectLoweringStrategyPass"]
    A3[Choose pipeline & config function]

    A4[Config Functions (ConfigUtils.cpp)]
    B1[setMatmulVectorDistributionConfig]
    B2[setIGEMMConvolutionLoweringConfig]
    B3[setTileAndFuseLoweringConfig]
    B4[setDataTiledMmaInnerTiledLoweringConfig]

    A5[Heuristic Functions (GPUHeuristics.cpp)]
    C1[deduceMMASchedule]
    C2[GPUMMASchedule]

    A6["LoweringConfigAttr + TranslationInfoAttr"]
end

subgraph "GPU Kernel Scheduling & Lowering"
    K1[TileAndDistributeToWorkgroupsUsingForallOpPass]
    K2["scf.forall loops with GPU ids"]
    K3[Workgroup & Subgroup Sizes & Vectorization]
end

A1 --> A2 --> A3
A3 --> A4 --> B1
A3 --> A4 --> B2
A3 --> A4 --> B3
A3 --> A4 --> B4

B3 --> A5 --> C1
C1 --> C2
C2 --> A6

A6 --> K1 --> K2 --> K3
```

This diagram emphasizes how operation inspection, heuristic scheduling, and configuration attribute emission feed into the tiling and distribution passes that produce the final GPU kernel IR.

Sources: [compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:50-134](), [compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp:59-136](), [compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:20-160](), [compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:30-140]()

---

## Summary

| Concept | Description | Typical Source Location |
|---------|-------------|-------------------------|
| Pipeline selection | Dispatches on op type and flags to route to lowering pipeline (TileAndFuse, VectorDistribute, IGEMM) | `KernelConfig.cpp` |
| Matmul scheduling heuristics | Classify GEMM problem by arithmetic intensity and select MMA tiling factors and subgroup counts | `ConfigUtils.cpp`, `GPUHeuristics.cpp` |
| IGEMM lowering | Configures implicit GEMM convolution lowering with optimized padding and tiling | `ConfigUtils.cpp` |
| Tile-and-fuse lowering | For elementwise ops, reductions and contractions enabling shared memory promotion | `ConfigUtils.cpp` |
| MMA schedule representation | Encapsulates tile sizes, subgroup counts, and MMA intrinsic kind | `GPUHeuristics.h` |
| Workgroup tiling and distribution | Tile and distribute loops into `scf.forall` ops mapped to GPU dimensions | `TileDispatchUsingForall.cpp` |

This cohesive set of heuristics and passes ensures efficient GPU kernel configurations tailored to both operation semantics and hardware capabilities.

---

## References and Sources

- `compiler/src/iree/compiler/Codegen/LLVMGPU/KernelConfig.cpp:1-162`  
- `compiler/src/iree/compiler/Codegen/Dialect/GPU/TargetUtils/ConfigUtils.cpp:1-157`  
- `compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.cpp:1-160`  
- `compiler/src/iree/compiler/Codegen/Common/GPU/GPUHeuristics.h:1-153`  
- `compiler/src/iree/compiler/Codegen/Common/TileDispatchUsingForall.cpp:1-174`  
- `compiler/src/iree/compiler/Codegen/Utils/GPUUtils.cpp:50-157`

---

