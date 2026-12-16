<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page FlatMM and Optimized Memory Access Patterns · fetched 2026-11-17 -->

# FlatMM and Optimized Memory Access Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/01_gemm/gemm_xdl_bf16_pk_i4_v3.cpp](example/01_gemm/gemm_xdl_bf16_pk_i4_v3.cpp)
- [example/01_gemm/gemm_xdl_fp16_pk_i4_v3.cpp](example/01_gemm/gemm_xdl_fp16_pk_i4_v3.cpp)
- [example/01_gemm/gemm_xdl_fp16_pk_i4_v3_b_scale.cpp](example/01_gemm/gemm_xdl_fp16_pk_i4_v3_b_scale.cpp)
- [example/01_gemm/gemm_xdl_fp8_pk_i4_bpreshuffle_v3.cpp](example/01_gemm/gemm_xdl_fp8_pk_i4_bpreshuffle_v3.cpp)
- [example/01_gemm/gemm_xdl_fp8_pk_i4_v3.cpp](example/01_gemm/gemm_xdl_fp8_pk_i4_v3.cpp)
- [example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_fp8_bpreshuffle.cpp](example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_fp8_bpreshuffle.cpp)
- [example/ck_tile/03_gemm/README.md](example/ck_tile/03_gemm/README.md)
- [example/ck_tile/03_gemm/gemm_weight_preshuffle.cpp](example/ck_tile/03_gemm/gemm_weight_preshuffle.cpp)
- [example/ck_tile/03_gemm/gemm_weight_preshuffle_tdm_data_cache_prefetch.cpp](example/ck_tile/03_gemm/gemm_weight_preshuffle_tdm_data_cache_prefetch.cpp)
- [example/ck_tile/18_flatmm/CMakeLists.txt](example/ck_tile/18_flatmm/CMakeLists.txt)
- [example/ck_tile/18_flatmm/flatmm_basic.cpp](example/ck_tile/18_flatmm/flatmm_basic.cpp)
- [example/ck_tile/18_flatmm/flatmm_basic.hpp](example/ck_tile/18_flatmm/flatmm_basic.hpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm.cpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm.cpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm.hpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm.hpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cmake](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cmake)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cpp.in](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.cpp.in)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.hpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_instance.hpp)
- [example/ck_tile/18_flatmm/mxgemm/run_mx_flatmm.inc](example/ck_tile/18_flatmm/mxgemm/run_mx_flatmm.inc)
- [example/ck_tile/18_flatmm/run_flatmm_example.inc](example/ck_tile/18_flatmm/run_flatmm_example.inc)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_dequant_v1.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_dequant_v1.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_dequant_v3.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_dequant_v3.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_v1.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_v2.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_v2.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_v3.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_b_preshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_xdl_fpAintB_b_scale.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_xdl_fpAintB_b_scale.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_b_preshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_b_preshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_b_scale.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3_b_scale.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_b_preshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_b_preshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_b_scale.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_b_scale.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d_b_preshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d_b_preshuffle.hpp)
- [include/ck/utility/blkgemmpipe_scheduler.hpp](include/ck/utility/blkgemmpipe_scheduler.hpp)
- [include/ck_tile/ops/flatmm/block/block_flatmm_asmem_bsmem_creg_v1.hpp](include/ck_tile/ops/flatmm/block/block_flatmm_asmem_bsmem_creg_v1.hpp)
- [include/ck_tile/ops/flatmm/kernel/flatmm_kernel.hpp](include/ck_tile/ops/flatmm/kernel/flatmm_kernel.hpp)
- [include/ck_tile/ops/flatmm/kernel/mx_flatmm_kernel.hpp](include/ck_tile/ops/flatmm/kernel/mx_flatmm_kernel.hpp)
- [include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp](include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp)
- [include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp](include/ck_tile/ops/flatmm/pipeline/mx_flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp)
- [include/ck_tile/ops/gemm.hpp](include/ck_tile/ops/gemm.hpp)
- [include/ck_tile/ops/gemm/block/block_wp_asmem_breg_creg.hpp](include/ck_tile/ops/gemm/block/block_wp_asmem_breg_creg.hpp)
- [include/ck_tile/ops/gemm/pipeline/wp_pipeline_agmem_bgmem_creg_base_policy.hpp](include/ck_tile/ops/gemm/pipeline/wp_pipeline_agmem_bgmem_creg_base_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/wp_pipeline_agmem_bgmem_creg_v2.hpp](include/ck_tile/ops/gemm/pipeline/wp_pipeline_agmem_bgmem_creg_v2.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/gemm_multiply_multiply_wp.hpp](library/include/ck/library/tensor_operation_instance/gpu/gemm_multiply_multiply_wp.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/CMakeLists.txt](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_bf16/device_gemm_multiply_multiply_wp_xdl_f8_f8_bf16_mk_mfma_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_bf16/device_gemm_multiply_multiply_wp_xdl_f8_f8_bf16_mk_mfma_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_bf16/device_gemm_multiply_multiply_wp_xdl_f8_f8_bf16_mk_mfma_mn_p3_default_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_bf16/device_gemm_multiply_multiply_wp_xdl_f8_f8_bf16_mk_mfma_mn_p3_default_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_bf16/device_gemm_multiply_multiply_wp_xdl_f8_f8_bf16_mk_mfma_mn_p3_default_instance_v2.cpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_bf16/device_gemm_multiply_multiply_wp_xdl_f8_f8_bf16_mk_mfma_mn_p3_default_instance_v2.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_f16/device_gemm_multiply_multiply_wp_xdl_f8_f8_f16_mk_mfma_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply_wp/f8_f8_f16/device_gemm_multiply_multiply_wp_xdl_f8_f8_f16_mk_mfma_mn.hpp)
- [script/run_ck_profiler_gemm_with_csv_shapes.py](script/run_ck_profiler_gemm_with_csv_shapes.py)
- [test/ck_tile/gemm_weight_preshuffle/CMakeLists.txt](test/ck_tile/gemm_weight_preshuffle/CMakeLists.txt)
- [test/ck_tile/gemm_weight_preshuffle/test_gemm_pipeline_kernel_types.hpp](test/ck_tile/gemm_weight_preshuffle/test_gemm_pipeline_kernel_types.hpp)
- [test/ck_tile/gemm_weight_preshuffle/test_gemm_pipeline_util.hpp](test/ck_tile/gemm_weight_preshuffle/test_gemm_pipeline_util.hpp)

</details>



## Overview

FlatMM is a specialized GEMM (General Matrix Multiplication) implementation in the Composable Kernel (CK) library that achieves high performance on AMD GPUs by leveraging **pre-shuffled B matrices** combined with **optimized memory access patterns**. Unlike standard GEMM kernels which access B matrix data in its natural layout, FlatMM kernels operate on a pre-shuffled B matrix prepared on the host, enabling highly coalesced memory accesses and efficient use of local data share (LDS) memory with reduced bank conflicts.

FlatMM supports advanced features including:

- Pre-shuffled B matrix with two different shuffle algorithms (`shuffle_b_v0` and `shuffle_b_v1`) depending on kernel configuration.
- Pipelines designed for weight preshuffling, allowing efficient streaming of B matrix tiles from global memory.
- Customized tile partitioners and loop scheduling optimized for minimizing memory stalls.
- Support for fp8, bf8, fp16, bf16 data types, and flexible quantization scaling schemes (per-token, per-channel).
- Persistent kernel mode for small or repeated workloads to improve kernel launch efficiency.

This page describes the FlatMM kernel’s internal design, data flow, pipeline details, and memory access optimizations in comprehensive technical detail.

**Sources:**  
[example/ck_tile/18_flatmm/flatmm_basic.cpp](),  
[include/ck_tile/ops/flatmm/kernel/flatmm_kernel.hpp](),  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp](),  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp](),  
[include/ck_tile/ops/gemm/pipeline/wp_pipeline_agmem_bgmem_creg_v2.hpp](),  
[example/ck_tile/03_gemm/gemm_weight_preshuffle.cpp]()

---

## FlatMM System Architecture

The FlatMM system decomposes GEMM computation into host-side preparation of a preshuffled B matrix, a detailed pipeline managing memory hierarchy and computation in the kernel, and epilogue processing to apply output scaling and write results.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Host-Side Preparation"
        INPUT_B["B Matrix (K × N)"]
        SHUFFLE_V0["shuffle_b_v0 (Basic shuffle)"]
        SHUFFLE_V1["shuffle_b_v1 (PermuteN shuffle)"]
        SHUFFLED_B["Shuffled B Matrix (Pre-arranged layout)"]
    end
    
    subgraph "Host Arguments"
        SCALE_M["FlatmmScalePointer (Per-token scales)"]
        SCALE_N["FlatmmScalePointer (Per-channel scales)"]
        HOST_ARGS["ScaleFlatmmHostArgs (a_ptr, b_ptr, scale_m, scale_n)"]
    end
    
    subgraph "Kernel Configuration"
        CONFIG16["FlatmmConfig16\n16×16 warp tile"]
        CONFIG32["FlatmmConfig32\n32×32 warp tile"]
        CONFIG950["FlatmmConfig*_950\nMI350-specific"]
    end
    
    subgraph "FlatMM Kernel"
        KERNEL["FlatmmKernel\nTilePartitioner, Pipeline, Epilogue"]
        PARTITIONER["GemmSpatiallyLocalTilePartitioner\nTile distribution"]
        PIPELINE["FlatmmPipelineAGmemBGmemCRegV1\nMemory access orchestration"]
        EPILOGUE["CShuffleEpilogue\nOutput processing and scaling"]
    end
    
    subgraph "Memory Hierarchy"
        GMEM["Global Memory\nA matrix, pre-shuffled B matrix"]
        LDS["Local Data Share (LDS)\nBuffer for tiles of A"]
        VREG["Vector Registers\nFor A, B tiles and accumulators"]
    end
    
    INPUT_B -->|TiledMMAPermuteN=true| SHUFFLE_V1
    INPUT_B -->|TiledMMAPermuteN=false| SHUFFLE_V0
    SHUFFLE_V0 --> SHUFFLED_B
    SHUFFLE_V1 --> SHUFFLED_B
    
    SHUFFLED_B --> HOST_ARGS
    SCALE_M --> HOST_ARGS
    SCALE_N --> HOST_ARGS
    
    CONFIG16 --> KERNEL
    CONFIG32 --> KERNEL
    CONFIG950 --> KERNEL
    
    HOST_ARGS --> KERNEL
    KERNEL --> PARTITIONER
    KERNEL --> PIPELINE
    KERNEL --> EPILOGUE
    
    PIPELINE --> GMEM
    PIPELINE --> LDS
    PIPELINE --> VREG
```

**Explanation:**

- **Host Side Shuffle:** The B matrix is reshaped and permuted according to kernel configuration using either `shuffle_b_v0` or `shuffle_b_v1`. The shuffled matrix is then uploaded to the device.
- **Scale Arguments:** FlatMM supports per-token (M-dim) and per-channel (N-dim) scaling via `FlatmmScalePointer` abstractions, passed as host arguments.
- **Kernel Configuration:** Multiple kernel variants exist with different warp tile sizes and tuned for different GPU generations (e.g., `FlatmmConfig16_950` for MI350).
- **Pipeline:** The kernel's pipeline orchestrates loads from global memory, LDS buffering of A tiles, vector register usage, and MFMA instructions.
- **Epilogue:** Applies output scaling and writes the results.

---

## Pre-Shuffled B Matrix Layout

FlatMM relies on transforming the B matrix layout on the host before launching the kernel. This organization ensures that global memory reads are fully coalesced and aligned with the warp execution pattern.

### Shuffle Algorithms

Two main shuffle algorithms generate the required B matrix layout:

| Algorithm           | Condition                  | Layout Transformation                                                                                                      |
|---------------------|----------------------------|----------------------------------------------------------------------------------------------------------------------------|
| `shuffle_b_v0`      | `TiledMMAPermuteN = false` | Reshape `[N/N_Warp_Tile, N_Warp_Tile, K/ItemsPerAccess, ItemsPerAccess]` → Permute dimensions `[0, 2, 1, 3]`                 |
| `shuffle_b_v1`      | `TiledMMAPermuteN = true`  | Reshape `[N/N_Tile, N_Warp, N_Warp_Tile, NRepeat, K/ItemsPerAccess, ItemsPerAccess]` → Permute dimensions `[0, 3, 1, 4, 2, 5]` |

This transform reordered the original column-major B matrix data into a laid-out structure that matches the FlatMM kernel’s expected read pattern.

### ItemsPerAccess Computation

To efficiently vector-load from global memory:

- `MaxVecSize = 16 / sizeof(DataType)` (maximum vector load bytes for the data type)
- `KLane = WarpSize / N_Warp_Tile` (distribution of warp lanes on K dimension)
- `ItemsPerAccess = min(MaxVecSize, K_Warp_Tile / KLane)`

This formula balances between vectorization width and lane distribution ensuring all loads are coalesced and aligned.

### Memory Layout Visual

```mermaid
graph LR
    subgraph "Original B Matrix (Column Major)"
        ORIG["B[K, N]\nContiguous in K dimension"]
    end
    
    subgraph "shuffle_b_v0 Transformation"
        STEP1["Reshape to\n[N/N_Warp_Tile, N_Warp_Tile,\nK/ItemsPerAccess, ItemsPerAccess]"]
        STEP2["Permute [0, 2, 1, 3]"]
        RESULT1["Layout:\n[N/N_Warp_Tile, K/ItemsPerAccess,\nN_Warp_Tile, ItemsPerAccess]"]
    end
    
    subgraph "shuffle_b_v1 Transformation (PermuteN)"
        STEP3["Reshape to\n[N/N_Tile, N_Warp, N_Warp_Tile,\nNRepeat, K/ItemsPerAccess, ItemsPerAccess]"]
        STEP4["Permute [0, 3, 1, 4, 2, 5]"]
        RESULT2["Layout:\n[N/N_Tile, NRepeat, N_Warp,\nK/ItemsPerAccess, N_Warp_Tile, ItemsPerAccess]"]
    end
    
    ORIG --> STEP1
    STEP1 --> STEP2
    STEP2 --> RESULT1
    
    ORIG --> STEP3
    STEP3 --> STEP4
    STEP4 --> RESULT2
```

**Sources:**  
[example/ck_tile/18_flatmm/flatmm_basic.cpp:50-89](),  
[example/ck_tile/18_flatmm/run_flatmm_example.inc:98-107]()

---

## Memory Access Optimizations

FlatMM kernels optimize memory bandwidth, latency, and data movement. Key optimizations include:

### 1. LDS Layout for A Matrix With XOR Padding

The A matrix tiles loaded into LDS are arranged with XOR-based padding to reduce bank conflicts for the Matrix Fused Multiply-Add (MFMA) instructions.

- The base LDS descriptor creates a 3D tensor:
  ```
  [K_Block / KPack, M_Block, KPack]
  ```
- A XOR transform permutes the indices to avoid LDS bank conflicts when multiple threads access concurrently:
  ```cpp
  transform_tensor_descriptor(
      base_descriptor,
      make_tuple(make_xor_transform(make_tuple(number<M_Block>{}, number<K_Block / KPack>{})),
                 make_pass_through_transform(number<KPack>{})),
      ...)
  ```
- This permutation spreads out accesses by warp lanes to different banks.

This strategy is most notable in kernels configured with 16x16 warp tiles.

### 2. Vector Load Size Selection

The FlatMM pipeline policy selects vector load widths that maximize global memory bandwidth while aligning properly with tile geometry and data packing.

Key considerations:

- The vector size is chosen based on the packing size of the data type (e.g., fp8 packs 1 byte, fp16 packs 2 bytes).
- The tile dimension sizes (M or N per block or warp) dictate the maximum aligned vector size allowed.
- The pipeline policy uses a fallback approach:
  - Try 32-byte vector loads if fully aligned.
  - Otherwise fall back to 16-byte or 8-byte vector loads.
  - Finally, a 4-byte load is always possible as a conservative fallback.

This is implemented in the `GetGlobalVectorLoadSize` function and policy class.

### 3. Instruction Scheduling with IGLP

FlatMM kernels leverage Instruction Group Level Parallelism (IGLP) to issue memory loads and stores early relative to compute instructions, thereby improving latency hiding.

Scheduling order for memory instructions per M-iteration includes:

1. **DS Write (VGPR → LDS)** is issued several M-iterations in advance (`DsWritePreIssue = 3`).
2. **Global Memory Load (VMEM Read)** for the next B tile is overlapped with computation.
3. **DS Read (LDS → VGPR)** for A tiles is overlapped with MFMA instructions.
4. **MFMA Instructions** perform matrix multiply-accumulate in VGPRs.

The scheduler calculates the number of instructions to issue per iteration based on warp and block geometry. It uses hardware hints with `__builtin_amdgcn_sched_group_barrier` to prevent pipeline stalls for asynchronous memory operations.

---

## Kernel Configuration

The FlatMM kernels come with several pre-defined configurations optimized for different hardware and workload types.

### Configuration Parameters

| Parameter                    | Description                                      |
|-----------------------------|------------------------------------------------|
| Tile Sizes                  | `M_Tile`, `N_Tile`, `K_Tile` specify block tile sizes in M, N, K dimensions |
| Warp Layout                 | `M_Warp`, `N_Warp`, `K_Warp` specify warp-level tile division |
| Warp Tile Sizes             | `M_Warp_Tile`, `N_Warp_Tile`, `K_Warp_Tile` specify per-warp tile shapes |
| Tile Partitioner Parameters | `TilePartitioner::GroupNum`, `TilePartitioner::M01` control kernel grid decomposition |
| `TiledMMAPermuteN`          | Flag to choose shuffle algorithm and layout style for B matrix |

### Kernel Variants

| Configuration      | Warp Tile (M×N×K)      | Best suited for                 | `TiledMMAPermuteN` |
|--------------------|------------------------|--------------------------------|--------------------|
| `FlatmmConfig16`   | 16×16×(32 or 64)       | Decode workloads               | depends on N_Repeat mod 4 == 0 |
| `FlatmmConfig32`   | 32×32×(16 or 32)       | Balanced throughput            | false              |
| `FlatmmConfig16_950`|16×16×32 or larger K    | MI350 decode (larger K tiles) | depends on N_Repeat mod 4 == 0 |
| `FlatmmConfig32_950`|32×32×64 or 128         | MI350 fp8 workloads            | false              |

Configurations optimized for MI350 (`*_950` suffix) have larger K tiles and warp tile sizes to match hardware capabilities.

---

## Pipeline Execution Flow

The FlatMM kernel pipeline moves data and executes computation through the following stages:

```mermaid
sequenceDiagram
    participant GMEM as Global Memory
    participant LDS as Local Data Share
    participant VREG as Vector Registers
    participant MFMA as Matrix Units
    
    Note over GMEM,MFMA: Prefetch Stage (k_iter = -1)
    GMEM->>VREG: Load initial B tile asynchronously
    GMEM->>VREG: Load initial A tile
    VREG->>LDS: Write A tile to LDS
    
    Note over GMEM,MFMA: Main Loop (k_iter = 0 to K-1)
    loop Iterating over k dimension
        LDS->>VREG: DS Read: load A tile from LDS to VGPR
        VREG->>MFMA: Execute MFMA multiply-accumulate
        GMEM->>VREG: Prefetch next B tile from global memory
        
        GMEM->>VREG: Load next A tile
        VREG->>LDS: Write A tile to LDS (issued early)
    end
    
    Note over VREG,MFMA: Epilogue Stage
    MFMA->>VREG: Final accumulation of result
    VREG->>GMEM: Write output C tile to global memory applying scales
```

- **Prefetch Stage:** Loads initial tiles for a steady pipeline start.
- **Hot Loop:** Overlaps LDS reads/writes, MFMA execution, and global memory prefetches.
- **Tail Handling:** Manages odd/even loop tail iterations using specialized functions.
- **Epilogue Stage:** Applies scaling and writes final results.

The pipeline pipeline parameters:

- `DsWritePreIssue = 3`: DS writes are issued 3 M-iterations ahead.
- `DsReadPreload = 2`: Two DS reads are preloaded ahead to maximize latency hiding.

---

## Scaling and Quantization Support

FlatMM supports flexible output scaling to implement various quantization schemes, including per-token and per-channel multipliers.

### Scale Pointer Abstraction: `FlatmmScalePointer`

The `FlatmmScalePointer` template models scale data with configurable granularities on M, N, and K dimensions.

```mermaid
graph TB
    subgraph "FlatmmScalePointer Template"
        TEMPLATE["FlatmmScalePointer<GranularityMN, GranularityK, ScaleType>"]
    end
    
    subgraph "Granularity Modes"
        NO_SCALE["GranularityMN = -1\nNo scale, always returns 1"]
        PER_TOKEN["GranularityMN = 1\nPer-token (M dimension) scale"]
        PER_CHANNEL["GranularityMN > 1\nBlock-based scale, scale per block"]
        PER_K["GranularityK > 0\nScale with additional K dimension granularity"]
    end
    
    TEMPLATE --> NO_SCALE
    TEMPLATE --> PER_TOKEN
    TEMPLATE --> PER_CHANNEL
    TEMPLATE --> PER_K
```

- If no scaling is desired, `GranularityMN = -1` disables the scale pointer.
- Per-token scaling applies one scale value per element in the M dimension.
- Similarly, per-channel scaling applies scales per N dimension channel.

### Application in Epilogue

During epilogue, output elements are multiplied by the per-token and per-channel scales:

```
Output[i, j] = C[i, j] * ScaleM[i] * ScaleN[j]
```

where `ScaleM` and `ScaleN` are accessed via `FlatmmScalePointer`.

**Example instantiation:**

```cpp
FlatmmScalePointer<-1> no_scale;   // no scaling
FlatmmScalePointer<1> per_token_scale{ptr, M};  // per-token scale
FlatmmScalePointer<32> block_scale{ptr, M};     // block scale with block size 32
```

---

## Persistent Kernel Mode

FlatMM supports a persistent mode optimized for small or repeated GEMM problems that do not efficiently saturate GPU compute resources under normal grid launches.

### Differences from Non-Persistent Mode

| Feature           | Non-Persistent Mode                      | Persistent Mode                       |
|-------------------|-----------------------------------------|-------------------------------------|
| Grid Size         | Total tiles covering M×N                | Min(MaxOccupancy × CU_Count, Tiles) |
| Kernel Launch     | Multiple launches for multiple GEMMs    | One launch looping over assigned tiles |
| Occupancy         | Varies by problem size                   | Maximized for throughput             |
| Best for          | Large single problems                    | Small or repeated problems           |

### Scheduler Flow

```mermaid
graph TB
    subgraph "Grid Size Computation"
        PROBLEM["Problem size: M×N"]
        TILES["GridSize = TilePartitioner::GridSize(M, N)"]
        MAX_OCC["maxOccupancy = hipOccupancyMaxActiveBlocksPerMultiprocessor()"]
        CU_COUNT["ComputeUnitCount"]
        PERSISTENT_GRID["Persistent Grid Size = min(maxOccupancy × CU_COUNT, TILES)"]
    end
    
    subgraph "Execution Loop"
        BLOCK_ID["block_id"]
        LOOP_TILE["for tile_id in block_id to TILES step GRID_SIZE"]
        COMPUTE_TILE["Compute tile"]
    end
    
    PROBLEM --> TILES
    MAX_OCC --> PERSISTENT_GRID
    CU_COUNT --> PERSISTENT_GRID
    
    PERSISTENT_GRID --> BLOCK_ID
    BLOCK_ID --> LOOP_TILE
    LOOP_TILE --> COMPUTE_TILE
```

The persistent kernel launches fewer thread blocks than total tiles and loops internally, minimizing kernel launch overhead and increasing occupancy when problems are small.

---

## FlatMM Kernel Implementation

### Key Classes and Components

| Component                                         | File/Lines                             | Role                                                  |
|-------------------------------------------------|-------------------------------------|-------------------------------------------------------|
| `FlatmmKernel`                                   | [flatmm_kernel.hpp:250-406]()       | Entry point kernel template; integrates partitioner, pipeline, and epilogue |
| `FlatmmPipelineAGmemBGmemCRegV1`                 | [flatmm_pipeline_agmem_bgmem_creg_v1.hpp:12-606]() | Pipeline managing memory accesses and compute scheduling |
| `UniversalFlatmmPipelineAgBgCrPolicy`             | [flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp:13-267]() | Policy defining LDS layouts and vector load sizes     |
| `BlockFlatmmASmemBSmemCRegV1`                      | [block_flatmm_asmem_bsmem_creg_v1.hpp]() | Block-level GEMM compute and data access implementation |

### Kernel Invocation Flow

```mermaid
graph LR
    subgraph "Host Preparation"
        SHUFFLE_B["Shuffle B matrix with shuffle_b_v0 or shuffle_b_v1"]
        CREATE_ARGS["Create ScaleFlatmmHostArgs with pointers to a, b_shuffled, scales"]
        MAKE_KARGS["FlatmmKernel::MakeKernelArgs generates device args"]
    end
    
    subgraph "Kernel Launch"
        CALC_GRID["Calculate grid size via TilePartitioner::GridSize"]
        LAUNCH["Launch HIP kernel with generated args"]
    end
    
    subgraph "Device Execution"
        GET_TILE_IDX["Obtain tile index: TilePartitioner::GetOutputTileIndex"]
        SPLITK_OFFSET["Calculate split-K offset if applicable"]
        PIPELINE_RUN["Run pipeline operator() for compute"]
        EPILOGUE_RUN["Run epilogue operator() for scaling and output store"]
    end
    
    SHUFFLE_B --> CREATE_ARGS
    CREATE_ARGS --> MAKE_KARGS
    MAKE_KARGS --> CALC_GRID
    CALC_GRID --> LAUNCH
    
    LAUNCH --> GET_TILE_IDX
    GET_TILE_IDX --> SPLITK_OFFSET
    SPLITK_OFFSET --> PIPELINE_RUN
    PIPELINE_RUN --> EPILOGUE_RUN
```

- The kernel uses a `GemmSpatiallyLocalTilePartitioner` which partitions M and N dimensions spatially to distribute tiles across thread blocks.
- The pipeline class manages the tiled loads of A and B, LDS buffering, and MFMA compute.
- The epilogue applies output elementwise operations such as apply scales and writes the result to global memory.

---

## Performance Considerations

### When to Use FlatMM

FlatMM is suitable for workloads where:

- The B matrix can be pre-shuffled once and reused multiple times (e.g., weight matrices for inference).
- Matrix shapes are mostly constant and stable.
- GPU global memory bandwidth is a limiting factor; FlatMM improves coalescing.
- Targeting advanced AMD GPU architectures like MI200 or MI300 series.
- Using quantized data types benefiting from block-scale multiplications.

Avoid FlatMM when:

- B matrix changes each iteration frequently; the shuffle overhead is prohibitive.
- Arbitrary A and B layouts are necessary beyond Row × Column.
- Problems are very small where shuffle and prefetch benefit get masked by overhead.

### Optimization Checklist

| Step                         | Description                                                           |
|------------------------------|-----------------------------------------------------------------------|
| Choose appropriate config     | Use `FlatmmConfig16` for decode workloads; `FlatmmConfig32` for balanced workloads; MI350 variants for newer GPUs |
| Perform accurate preshuffle  | Ensure `TiledMMAPermuteN` matches shuffle algorithm and validate shuffle correctness |
| Enable persistent kernel     | For small problem sizes or repeated runs to improve efficiency       |
| Set scaling granularity      | Match per-token or per-channel scaling according to quantization needs; use no scale (`-1`) when applicable |

**Sources:**  
[example/ck_tile/18_flatmm/flatmm_basic.cpp](),  
[example/ck_tile/18_flatmm/CMakeLists.txt]()

---

# Summary

FlatMM in Composable Kernel is a high-performance GEMM variant that exploits a host-side preshuffled B matrix combined with carefully engineered memory access patterns and instruction scheduling. It uses tiled pipeline structures which orchestrate movement between global memory, LDS, vector registers, and MFMA compute units with optimized instruction group parallelism. Supporting various kernel configurations and scaling modes, FlatMM suits workloads demanding high GEMM throughput with quantization support on modern AMD architectures.

---

**End of Section 4.1.4**

---

