<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page GEMM Pipelines and Scheduling Policies · fetched 2026-11-17 -->

# GEMM Pipelines and Scheduling Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_int8.cpp](example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_int8.cpp)
- [include/ck/host_utility/flush_cache.hpp](include/ck/host_utility/flush_cache.hpp)
- [include/ck/host_utility/kernel_launch.hpp](include/ck/host_utility/kernel_launch.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_dpp.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_dpp.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_base.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_base.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_selector.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_selector.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v1.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v1.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v2.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v2.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v2_b_scale.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v2_b_scale.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v3.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v3.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v4.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v4.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v5.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v5.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_xdlops_skip_b_lds.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_xdlops_skip_b_lds.hpp)
- [include/ck/tensor_operation/gpu/device/device_cgemm.hpp](include/ck/tensor_operation/gpu/device/device_cgemm.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_cgemm_4gemm_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_cgemm_4gemm_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_splitk_c_shuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_splitk_c_shuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/block_to_ctile_map.hpp](include/ck/tensor_operation/gpu/grid/block_to_ctile_map.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_bias_add_reduce_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_bias_add_reduce_xdl_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_reduce_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_reduce_xdl_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_abd.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_abd.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_layernorm_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_layernorm_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_bwd_weight.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_bwd_weight.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v2r3.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v2r3.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v2r4.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v2r4.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v2r4r2.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v2r4r2.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v3r1.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v3r1.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v3r2.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v3r2.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v3r3.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdlops_v3r3.hpp)
- [include/ck/utility/get_id.hpp](include/ck/utility/get_id.hpp)
- [include/ck_tile/ops/epilogue/default_2d_epilogue.hpp](include/ck_tile/ops/epilogue/default_2d_epilogue.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_eight_waves_v1.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_eight_waves_v1.hpp)
- [include/ck_tile/ops/gemm/block/block_universal_gemm_as_bs_cr.hpp](include/ck_tile/ops/gemm/block/block_universal_gemm_as_bs_cr.hpp)
- [include/ck_tile/ops/gemm/kernel/gemm_multi_d_kernel.hpp](include/ck_tile/ops/gemm/kernel/gemm_multi_d_kernel.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_base.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_base.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_eight_waves.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_eight_waves.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_eight_waves_policy.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_eight_waves_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v3.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v3.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_eight_waves_base.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_eight_waves_base.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_mem.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_mem.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v1_default_policy.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v1_default_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v2.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v2.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_problem.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_problem.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_universal_pipeline_ag_bg_cr_policy.hpp](include/ck_tile/ops/gemm/pipeline/gemm_universal_pipeline_ag_bg_cr_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/tile_gemm_traits.hpp](include/ck_tile/ops/gemm/pipeline/tile_gemm_traits.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn.hpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn_comp_default_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn_comp_default_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn_comp_kpadding_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn_comp_kpadding_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn_mem_v1_default_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_multiply_multiply/device_gemm_multiply_multiply_xdl_i8_i8_bf16/device_gemm_multiply_multiply_xdl_i8_i8_bf16_mk_nk_mn_mem_v1_default_instance.cpp)
- [profiler/include/profiler/profile_gemm_universal_impl.hpp](profiler/include/profiler/profile_gemm_universal_impl.hpp)
- [profiler/src/profile_gemm_universal.cpp](profiler/src/profile_gemm_universal.cpp)
- [test/ck_tile/gemm_block_scale/test_gemm_quant_abquant_eightwaves_padded_stride.cpp](test/ck_tile/gemm_block_scale/test_gemm_quant_abquant_eightwaves_padded_stride.cpp)
- [test/ck_tile/gemm_multi_d/CMakeLists.txt](test/ck_tile/gemm_multi_d/CMakeLists.txt)
- [test/ck_tile/gemm_multi_d/test_gemm_multi_d_cshuffle.cpp](test/ck_tile/gemm_multi_d/test_gemm_multi_d_cshuffle.cpp)
- [test/ck_tile/gemm_multi_d/test_gemm_multi_d_default2d.cpp](test/ck_tile/gemm_multi_d/test_gemm_multi_d_default2d.cpp)
- [test/ck_tile/gemm_multi_d/test_gemm_multi_d_ut_cases_cshuffle.inc](test/ck_tile/gemm_multi_d/test_gemm_multi_d_ut_cases_cshuffle.inc)
- [test/ck_tile/gemm_multi_d/test_gemm_multi_d_ut_cases_default2d.inc](test/ck_tile/gemm_multi_d/test_gemm_multi_d_ut_cases_default2d.inc)
- [test/ck_tile/gemm_multi_d/test_gemm_multi_d_util.hpp](test/ck_tile/gemm_multi_d/test_gemm_multi_d_util.hpp)
- [test/gemm_split_k/test_gemm_splitk_ut_cases.inc](test/gemm_split_k/test_gemm_splitk_ut_cases.inc)

</details>





## Purpose and Scope

This page explicates the General Matrix Multiplication (GEMM) pipeline implementations and scheduling policies in the `ck_tile` library of the Composable Kernel framework. It elaborates on the design, data flow, and key classes supporting multiple GEMM pipeline variants such as Memory-bound, Compute (V3/V4/V5/V6), Async, and Tile Distributed Multiprocessing (TDM) pipelines. It also covers blockwise pipeline execution, scheduling strategy details including instruction-level parallelism and tail handling, and epilogue processing which finalizes computation results.

For foundational details about GEMM operation structure, warp-level implementations, and batching/grouping techniques, refer to related sections:
- [Standard GEMM Operations and Configuration](#4.1.1)
- [Batched and Grouped GEMM](#4.1.2)
- [Warp-Level GEMM and Hardware Instructions](#4.1.5)

---

## Pipeline Architecture Overview

The GEMM pipelines in `ck_tile` are modular kernel execution flows that dictate the coordinated choreography of loads, computation, synchronization, and stores across global memory, shared LDS memory, and registers. They encapsulate strategies to maximize throughput, minimize stalls, optimize memory bandwidth and shared memory usage, and manage threading.

```mermaid
graph TD
    Problem["UniversalGemmPipelineProblem<br/>(ADataType, BDataType, AccDataType,<br/>GemmShape, Traits, Scheduler)"]
    
    subgraph "Pipeline Variants"
        Memory["GemmPipelineAgBgCrMem<br/>(Memory-Optimized)"]
        CompV3["GemmPipelineAgBgCrCompV3<br/>(Compute-Optimized V3)"]
        CompV4["GemmPipelineAgBgCrCompV4<br/>(Compute-Optimized V4)"]
        CompV5["GemmPipelineAgBgCrCompV5<br/>(Compute-Optimized V5)"]
        CompV6["GemmPipelineAgBgCrCompV6<br/>(Compute-Optimized V6)"]
        Preshuffle["WeightPreshufflePipelineAGmemBGmemCRegV2<br/>(Weight Preshuffle)"]
    end

    subgraph "Pipeline Components"
        BlockGemm["BlockGemm<br/>(Block-level GEMM Implementation)"]
        Scheduler["Scheduler<br/>(Intrawave, Interwave, Default)"]
        Policy["Pipeline Policy<br/>(Instruction Scheduling Rules)"]
    end

    Problem --> Memory
    Problem --> CompV3
    Problem --> CompV4
    Problem --> CompV5
    Problem --> CompV6
    Problem --> Preshuffle

    Memory --> BlockGemm
    CompV3 --> BlockGemm
    CompV4 --> BlockGemm

    Memory --> Scheduler
    CompV3 --> Scheduler

    BlockGemm --> Policy
    Scheduler --> Policy
```

Each pipeline variant is instantiated using a `UniversalGemmPipelineProblem` which encodes problem details such as data types, GEMM tile shapes, layout traits, and scheduling policy. These pipelines reuse blockwise GEMM implementations but differ in memory buffering, scheduling, and synchronization details according to workload characteristics.

**Sources:**  
[include/ck_tile/ops/gemm/pipeline/gemm_universal_pipeline_ag_bg_cr_policy.hpp:16-185](),  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:20-132](),

---

## Pipeline Variants

### Memory Pipeline (MEMORY)

`GemmPipelineAgBgCrMem` is optimized for **memory-bound workloads** where throughput is limited by bandwidth. It features:

- Single LDS buffer, minimizing shared memory usage (`DoubleSmemBuffer = false`)
- Moderate tile sizes to reduce register pressure
- Supports both `Intrawave` and `Interwave` schedulers
- Prioritizes maximizing global memory bandwidth utilization over compute overlap

**Example usage snippet:**

```cpp
struct GemmConfigMemoryInterwave: GemmConfigBase {
    static constexpr ck_tile::index_t M_Tile = 128;
    static constexpr ck_tile::index_t N_Tile = 32;
    static constexpr ck_tile::index_t K_Tile = 128 / sizeof(PrecType);
    static constexpr bool DoubleSmemBuffer = false;
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::MEMORY;
    static constexpr auto Scheduler = ck_tile::GemmPipelineScheduler::Interwave;
};
```

Suitable for large matrix multiplications where memory latency dominates.

**Sources:**  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_mem.hpp:17-148](),  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:20-75]()

---

### Compute V3 Pipeline (COMPUTE_V3)

`GemmPipelineAgBgCrCompV3` is a baseline **compute-optimized** pipeline supporting fine-grained tile and warp sizes with the following characteristics:

- Operates under the `Intrawave` scheduler only
- Variable `K_Tile` dimension adjusted by data type size
- Single LDS buffer by default (`DoubleSmemBuffer = false`)
- Supports mixed precisions including FP16 with int4 weights (A16W4)
- Implements a comprehensive hot-loop scheduling strategy optimizing instruction overlap

Example snippet:

```cpp
struct GemmConfigComputeV3 : GemmConfigBase {
    static constexpr ck_tile::index_t M_Tile = 16;
    static constexpr ck_tile::index_t N_Tile = 64;
    static constexpr ck_tile::index_t K_Tile = 256 / sizeof(PrecType);
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::COMPUTE_V3;
    static constexpr auto Scheduler = ck_tile::GemmPipelineScheduler::Intrawave;
};
```

This is the default high-performance pipeline for many GEMM workloads.

**Sources:**  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v3.hpp:16-123](),  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:78-96]()

---

### Compute V4 Pipeline (COMPUTE_V4)

Adding **double buffering** at the LDS stage enables better overlap of memory fetch and compute:

- Uses `DoubleSmemBuffer = true` for ping-pong buffering between LDS regions
- Requires 2x LDS space, enhancing instruction-level parallelism (ILP)
- Still uses `Intrawave` scheduler with similar block sizes but higher resource usage
- Increases compute throughput on supported hardware by removing stalls in LDS loads

Example configuration:

```cpp
struct GemmConfigComputeV4: GemmConfigBase {
    static constexpr ck_tile::index_t M_Tile = 256;
    static constexpr ck_tile::index_t N_Tile = 256;
    static constexpr ck_tile::index_t K_Tile = 64 / sizeof(PrecType);
    static constexpr bool DoubleSmemBuffer = true;  // Enable ping-pong buffer
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::COMPUTE_V4;
};
```

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:162-181](),  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp]()

---

### Compute V5 Pipeline (COMPUTE_V5)

This version extends the compute model with **wave group parallelism in the K dimension:**

- Splits K dimension across warps (e.g., `K_Warp = 2`)
- Supports intra-block wave groups (`NumWaveGroups = 2`)
- Single LDS buffer, coordinating partial result reduction and synchronization
- Enhances performance for workloads benefitting from K dimension parallelism and wave cooperation

Example snippet:

```cpp
struct GemmConfigComputeV5 : GemmConfigBase {
    static constexpr ck_tile::index_t K_Warp = 2;        // Two warps assigned in K dimension
    static constexpr ck_tile::index_t NumWaveGroups = 2; // Wave group count
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::COMPUTE_V5;
};
```

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:204-222](),  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v5.hpp]()

---

### Compute V6 Pipeline (COMPUTE_V6)

Specialized pipeline for particular matrix shapes and compute needs with:

- Fixed `K_Tile = 32` dimension, optimized for certain workloads
- Typically used when heavy tuning aligns with hardware capabilities

Example snippet:

```cpp
struct GemmConfigComputeV6 : GemmConfigBase {
    static constexpr ck_tile::index_t K_Tile = 32;
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::COMPUTE_V6;
};
```

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:225-242](),  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v6.hpp]()

---

### Async Pipeline (COMPUTE_ASYNC)

The async variant (e.g., represented by `GemmPipelineAgBgCrCompAsyncEightWaves`) features asynchronous instruction scheduling across multiple waves to better hide latency and increase compute resource utilization at high concurrency (eight waves/kernel).

- Uses specific hot-loop and tail-loop scheduling
- Employs advanced ping-pong double buffering of LDS
- Designed for compute-intensive kernels with high instruction parallelism

**Sources:**  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_eight_waves.hpp]()

---

### Tile Distributed Multiprocessing (TDM)

TDM pipelines partition the GEMM problem spatially to distribute workloads across multiple blocks or workgroups efficiently. This strategy optimizes large problems and cooperative kernels usage but is less documented explicitly in this part of the codebase.

---

### Weight Preshuffle Pipeline (PRESHUFFLE_V2)

Optimized for **inference workloads** with pre-shuffled weight matrices, improving memory access for the B matrix:

- `WeightPreshufflePipelineAGmemBGmemCRegV2` pipeline supports double buffering and preshuffled memory
- Uses `DoubleSmemBuffer = true` to enable ping-pong buffering of LDS
- Controlled by `Preshuffle`, `TiledMMAPermuteN` flags to support tiled MMA with permutation on N dimension
- Configured to work with decode (small M) or prefill (large M) pipeline variants

Example snippet for decode:

```cpp
struct GemmConfigPreshuffleDecode : GemmConfigBase {
    static constexpr bool Preshuffle = true;
    static constexpr bool DoubleSmemBuffer = true;
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::PRESHUFFLE_V2;
    static constexpr bool TiledMMAPermuteN = (N_Repeat % 2 == 0);
};
```

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:245-292](),  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_agmem_bgmem_creg_v2.hpp]()

---

## Pipeline Type Selection

The pipeline is chosen at compile-time based on configuration parameters via type traits templated on a pipeline identifier enum `ck_tile::GemmPipeline`.

```mermaid
graph TD
    GemmConfig["GemmConfig<br/>{M_Tile, N_Tile, K_Tile,<br/>M_Warp, N_Warp, K_Warp,<br/>Pipeline, Scheduler}"]
    PipelineEnum["ck_tile::GemmPipeline enum<br/>MEMORY, COMPUTE_V3,<br/>COMPUTE_V4, COMPUTE_V5,<br/>COMPUTE_V6, PRESHUFFLE_V2"]
    TypeTraits["PipelineTypeTraits&lt;PipelineId&gt;"]
    
    subgraph "Pipeline Instantiation"
        Problem["UniversalGemmPipelineProblem<br/>(ADataType, BDataType, AccDataType,<br/>GemmShape, Traits, Scheduler)"]
        Concrete["Concrete Pipeline<br/>e.g., GemmPipelineAgBgCrCompV3&lt;Problem&gt;"]
    end
    
    GemmConfig -->|pipeline field| PipelineEnum
    PipelineEnum -->|template parameter| TypeTraits
    GemmConfig -->|GEMM shape params| Problem
    TypeTraits -->|selects pipeline class| Concrete
    Problem -->|instantiates pipeline| Concrete
```

The `PipelineTypeTraits` maps each pipeline enum to its corresponding pipeline class type, e.g.:

```cpp
template <>
struct PipelineTypeTraits<ck_tile::GemmPipeline::COMPUTE_V3> {
    template <typename PipelineProblem>
    using GemmPipeline = ck_tile::GemmPipelineAgBgCrCompV3<PipelineProblem>;
};
```

This factory pattern enables easy extension for new pipeline strategies.

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:350-389](),  
[test/ck_tile/gemm/test_gemm_pipeline_util.hpp:52-98]()

---

## Schedulers

Schedulers control how instructions across waves and threads are sequenced to maximize parallelism and data reuse.

### Intrawave Scheduler

Coordinates intra-wave operations (within a single warp) to optimize:

- Instruction-level parallelism without cross-wave synchronization
- Minimal barriers and low latency
- Employed in most compute pipelines (COMPUTE_V3, V4, V5, V6)

Configured as:

```cpp
static constexpr auto Scheduler = ck_tile::GemmPipelineScheduler::Intrawave;
```

### Interwave Scheduler

Coordinates cross-wave (multi-warp) scheduling to overlap memory and compute:

- Adds barriers for cross-wave synchronization
- Improved bandwidth utilization for memory-bound kernels
- Typically used by `MEMORY` pipeline variant

Configured as:

```cpp
static constexpr auto Scheduler = ck_tile::GemmPipelineScheduler::Interwave;
```

### Default Scheduler

Used primarily by special pipelines like the preshuffle pipeline.

Configured as:

```cpp
static constexpr auto Scheduler = ck_tile::GemmPipelineScheduler::Default;
```

**Sources:**  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_scheduler.hpp](),  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:50-75]()

---

## Instruction Scheduling and Instruction Group Level Parallelism (IGLP)

The pipelines implement an **Instruction Group Level Parallelism (IGLP)** scheduling model. This uses hardware synchronization and wave instruction groupings to interleave MFMA (matrix multiply-accumulate), LDS (DS) accesses, and global memory (VMEM) loads to keep GPU execution units fully busy.

### Barrier Codes and Instruction Types

| Barrier Code | Instruction                  | Description                           |
|--------------|------------------------------|-------------------------------------|
| `0x008`      | MFMA                         | Matrix multiply-accumulate operations (MMA)   |
| `0x020`      | VMEM read                    | Global memory load instructions      |
| `0x100`      | DS read                      | LDS (shared memory) read loads       |
| `0x200`      | DS write                     | LDS write stores                     |

### IGLP Example: Instruction Flow per Iteration

```mermaid
graph LR
    subgraph "Iteration M0 - Instruction Groups"
        M0N0["N0:<br/>MFMA<br/>DS write<br/>VMEM read<br/>DS read"]
        M0N1["N1:<br/>MFMA<br/>DS read"]
        M0N2["N2:<br/>MFMA<br/>VMEM read<br/>DS read"]
        M0N3["N3:<br/>MFMA<br/>DS read"]
    end
    
    subgraph "Iteration M1 - Instruction Groups"
        M1N0["N0:<br/>MFMA<br/>DS read"]
        M1N1["N1:<br/>MFMA<br/>DS write<br/>DS read"]
        M1N2["N2:<br/>MFMA<br/>VMEM read<br/>DS read"]
        M1N3["N3:<br/>MFMA<br/>DS write<br/>DS read"]
    end
    
    M0N0 --> M0N1 --> M0N2 --> M0N3 --> M1N0 --> M1N1 --> M1N2 --> M1N3
```

This scheduling pattern overlaps the memory loads, LDS access, and MFMA operations across instruction groups and iterations to increase throughput by using hardware barriers optimally.

### Scheduling Parameter Examples

Important configuration parameters controlling latency hiding and scheduling:

- `mfma_per_wg`: Number of MFMA instructions per wave group
- `dswrite_mIter`, `dswrite_kIter`: When LDS writes occur relative to M and K loop indices
- `dsread_perM`: Number of LDS reads per M iteration for preload
- `load_perM`: Number of VMEM loads per M iteration (from matrices A and B)

These parameters configure the pipelining and scheduling logic in the compute kernels.

**Sources:**  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp:220-308]()

---

## HotLoop Scheduling

The hot-loop scheduler handles detailed orchestration in the core multiply loop, ensuring steady pipeline flow with configured latency hiding.

### Instruction Timeline Snapshot (Example)

| Iter | M | N | K | MFMA | DS Read | DS Write | A Load | B Load |
|-------|---|---|---|-------|----------|-----------|---------|---------|
| -1    | 6 | 0 |   |  57   |    -     |   8       |   -     |   -     |
| -1    | 6 | 1 |   |  58   |    1     |   -       |   -     |   -     |
| -1    | 6 | 2 |   |  59   |    -     |   -       |   7     |   -     |
| -1    | 6 | 3 |   |  60   |    2     |   -       |   -     |   -     |
| ...   |   |   |   |       |          |           |         |         |
| 0     | 0 | 0 | 0 |   1   |    -     |   -       |   -     |   1     |
| 0     | 0 | 1 |   |   2   |    5     |   -       |   -     |   -     |

This timeline illustrates how kernels pipeline LDS reads/writes, global loads, and MFMA ops across nested dimension iterations \(M, N, K\).

### Key Scheduling Configuration Constants

| Parameter         | Description                  | Typical Value |
|-------------------|------------------------------|--------------|
| `DsWritePreIssue` | LDS write issue lead count    | 3            |
| `DsReadPreload`   | LDS read preload count        | 2            |
| `mfma_per_wg`     | MFMA ops per wave group       | 1 or 2       |
| `dsread_per_wg`   | LDS reads per wave group      | Varies       |

**Sources:**  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp:309-463]()

---

## Pipeline Policies and LDS Descriptor Construction

Pipeline policies encapsulate lower-level behavior like LDS descriptor layout, data vectorization, and instruction grouping.

### LDS Descriptor and Transformations

The LDS buffers holding matrix tiles use transformed tensor descriptors to alleviate bank conflicts and improve throughput:

- **XOR swizzling:** Applied as an address transformation on LDS A blocks to reduce bank conflicts.  
- **K-packing:** Packing K dimension data in vectorized chunks (e.g., 2, 4 elements) to increase parallelism and throughput, especially for large \(M \times N\) blocks like \(32 \times 32\).

Example for XOR swizzle on LDS A:

```cpp
constexpr auto a_lds_block_desc_permuted = transform_tensor_descriptor(
    a_lds_block_desc_0,
    make_tuple(make_xor_transform(
                   make_tuple(number<MPerBlock>{}, number<KPerBlock / KPack>{})),
               make_pass_through_transform(number<KPack>{})),
    make_tuple(sequence<1, 0>{}, sequence<2>{}),
    make_tuple(sequence<1, 0>{}, sequence<2>{}));
```

The `MakeALdsBlockDescriptor` and `MakeBLdsBlockDescriptor` functions define these transformations and data layouts.

### Policy Components

```mermaid
graph TD
    Policy["UniversalFlatmmPipelineAgBgCrPolicy"]

    subgraph LDS_Descriptors
      LDS_A["MakeALdsBlockDescriptor<br/>(XOR Swizzle)"]
      LDS_B["MakeBLdsBlockDescriptor<br/>(K-Packing)"]
    end

    subgraph Memory_Params
      SmemSize["GetSmemSize<Problem><br/>(LDS size calculation)"]
      SmemPack["GetSmemPackA/B<Problem><br/>(Vectorization width)"]
    end

    subgraph Block_Impl
      BlockFlatmm["GetBlockFlatmm<Problem><br/>(Block GEMM impl. selection)"]
      WarpGemm["GetWarpGemmMWarpNWarp<Problem><br/>(Warp config)"]
    end

    Policy --> LDS_A
    Policy --> LDS_B
    Policy --> SmemSize
    Policy --> SmemPack
    Policy --> BlockFlatmm
    Policy --> WarpGemm
    LDS_A --> SmemSize
    LDS_B --> SmemSize
```

Policy classes set optimal values per problem type for LDS vectorization, block GEMM versions, and warp configuration to adapt to the workload.

**Sources:**  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1_policy.hpp:20-250]()

---

## Memory Choreography

### Single vs Double LDS Buffering

The pipelines implement two main LDS buffering strategies:

**Single Buffer (DoubleSmemBuffer = false):**

Each iteration loads A and B tiles from global memory into LDS, synchronizes, then computes on those tiles. No overlap of memory loads and compute in LDS.

```mermaid
graph LR
    subgraph "Iteration K"
        Load_K["Load A[k], B[k]<br/>from global memory"]
        Store_K["Store to LDS"]
        Sync_K["Barrier (__syncthreads)"]
        Compute_K["MFMA on LDS data"]
    end
    
    subgraph "Iteration K+1"
        Load_K1["Load A[k+1], B[k+1]<br/>from global memory"]
        Store_K1["Store to LDS"]
        Sync_K1["Barrier"]
        Compute_K1["MFMA on LDS data"]
    end
    
    Load_K --> Store_K --> Sync_K --> Compute_K
    Compute_K --> Load_K1 --> Store_K1 --> Sync_K1 --> Compute_K1
```

**Double Buffer (DoubleSmemBuffer = true):**

Ping-pong buffering enables loading the next tiles while computing on the current buffer, reducing stalls:

```mermaid
graph LR
    subgraph "Iteration K"
        Load_K["Load A[k+1], B[k+1]<br/>from global memory"]
        Store_K["Store to LDS Buffer 1"]
        Compute_K["MFMA on LDS Buffer 0"]
        Sync_K["Barrier"]
    end
    
    subgraph "Iteration K+1"
        Load_K1["Load A[k+2], B[k+2]<br/>from global memory"]
        Store_K1["Store to LDS Buffer 0"]
        Compute_K1["MFMA on LDS Buffer 1"]
        Sync_K1["Barrier"]
    end
    
    Compute_K -.parallel.-> Load_K
    Compute_K -.parallel.-> Store_K
    Load_K --> Sync_K
    Store_K --> Sync_K
    Sync_K --> Load_K1
    Sync_K --> Store_K1
    Sync_K --> Compute_K1
    
    Compute_K1 -.parallel.-> Load_K1
    Compute_K1 -.parallel.-> Store_K1
```

| Aspect                | Single Buffer            | Double Buffer              |
|-----------------------|-------------------------|----------------------------|
| LDS memory usage      | Low (~50% less)          | High (2x LDS required)     |
| Instruction overlap   | Limited, sequential       | High, overlapping loads/computes |
| Synchronization intervals | More frequent         | Fewer due to pipelining    |
| Optimal workload      | Memory-bound, large sizes | Compute-bound, small sizes |

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:53-180](),  
[include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp]()

---

### Prefetch and Preload Strategies

Pipelines use multi-stage prefetching to hide global memory latency:

```mermaid
graph TD
    Start["Loop Start"]

    Prefetch["Prefetch Stage:<br/>Load N K-tiles ahead from global memory"]
    Preload["Preload Stage:<br/>DS read M-iterations ahead"]
    MainLoop["Main Loop:<br/>Compute + overlapped loads"]
    Tail["Tail Handling:<br/>Process remaining iterations"]

    Start --> Prefetch --> Preload --> MainLoop --> Tail
    MainLoop -.loop.-> MainLoop
```

Definitions from code controlling latency hiding:

```cpp
static constexpr index_t DsWritePreIssue = 3;  // DS write staged 3 iterations ahead
static constexpr index_t DsReadPreload = 2;    // DS read preload 2 iterations ahead

static constexpr index_t m_preload =
    (MIterPerWarp * KIterPerWarp >= DsReadPreload) ? DsReadPreload : MIterPerWarp * KIterPerWarp;
```

This ensures LDS stores happen early and LDS reads pre-load data for subsequent iterations.

**Sources:**  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp:88-192]()

---

## Pipeline Problem and Traits

The `UniversalGemmPipelineProblem` template is a central aggregation of compile-time information:

```mermaid
graph TD
    Problem["UniversalGemmPipelineProblem"]

    subgraph "Parameters"
        DataTypes["ADataType, BDataType, AccDataType"]
        Shape["GemmShape<br/>{BlockTile, WarpTile, MMAShape}"]
        Traits["Traits<br/>(kPadM, kPadN, kPadK, DoubleSmemBuffer, Layouts, Preshuffle, UsePersistentKernel, NumWaveGroups)"]
        Scheduler["Scheduler (e.g. Intrawave)"]
    end

    Problem --> DataTypes
    Problem --> Shape
    Problem --> Traits
    Problem --> Scheduler
```

Example `TileGemmUniversalTraits` structure includes padding flags, LDS double buffer flag, layout specifications, and scheduler choice.

This design modularizes kernel generation logic per problem traits.

**Sources:**  
[test/ck_tile/gemm/test_gemm_pipeline_util.hpp:162-180](),  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:15-35]()

---

## Tail Number Handling

To optimize the final iterations of tiled loops ("tail loops"), pipelines dispatch code paths based on the **tail number**, representing loop count parity.

```cpp
enum class TailNumber {
    Even,  // Even number of loops
    Odd    // Odd number of loops
};
```

The `TailHandler` template uses this information for efficient branching:

```cpp
template <bool DispatchHotloop = false, TailNumber tail_num, typename RunFunction>
CK_TILE_HOST_DEVICE static auto TailHandler(const RunFunction& run_func, bool has_hot_loop) {
    if constexpr (!DispatchHotloop)
        return run_func(bool_constant<true>{}, integral_constant<TailNumber, tail_num>{});
    else if (has_hot_loop)
        return run_func(bool_constant<true>{}, integral_constant<TailNumber, tail_num>{});
    else
        return run_func(bool_constant<false>{}, integral_constant<TailNumber, tail_num>{});
}
```

Runtime usage extracts loop count and tail number, dispatching to optimized specialized loop bodies:

```cpp
const ck_tile::index_t num_loop = TilePartitioner::GetLoopNum(K_split);
const bool has_hot_loop = BasePipeline::BlockHasHotloop(num_loop);
const TailNumber tail_num = BasePipeline::GetBlockLoopTailNum(num_loop);

BasePipeline::TailHandler(Run, has_hot_loop, tail_num);
```

**Sources:**  
[include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp:17-66]()

---

## Pipeline Selection Guidelines

Pipeline and scheduler selection depend on workload characteristics; summarizing:

| Workload Type                              | Pipeline          | Scheduler         | DoubleSmemBuffer | Reasoning                                       |
|-------------------------------------------|-------------------|-------------------|------------------|------------------------------------------------|
| Large matrices, memory bandwidth-bound    | MEMORY            | Interwave         | false            | Minimize LDS, maximize memory bandwidth        |
| Compute-bound, latency-sensitive workloads | COMPUTE_V3        | Intrawave         | false            | Lower overhead scheduling                        |
| Balanced medium-size workloads             | COMPUTE_V4        | Intrawave         | true             | Ping-pong buffering for ILP                      |
| Workloads requiring K-dimension splitting | COMPUTE_V5        | Intrawave         | false            | Enable wave group parallelism                    |
| Inference with pre-shuffled weights        | PRESHUFFLE_V2     | Default           | true             | Optimize weight access patterns                   |

Data type also affects selection:

- FP8 / BF8 benefit from COMPUTE_V3 or COMPUTE_V4 pipelines for native support
- Mixed precision (e.g., A16W4) works well with COMPUTE_V3 or PRESHUFFLE pipelines
- INT8 computational optimizations lean towards MEMORY or COMPUTE_V3 pipelines

**Sources:**  
[example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:15-300](),  
[example/ck_tile/38_block_scale_gemm/gemm_quant.cpp:1-132]()

---

## Epilogue Processing

The epilogue phase performs final element-wise computations and storing results back to global memory:

- Implemented by classes like `Default2DEpilogue` and `CShuffleEpilogue` which handle output tile storage in appropriate layouts with vectorization
- Supports scaling, quantization, multiple output tensors (D tensors), and element-wise functions
- Works asynchronously with the pipeline schedule for eventual memory store with fences

This modular epilogue design supports flexible GEMM output semantics.

**Sources:**  
[include/ck_tile/ops/epilogue/default_2d_epilogue.hpp:10-166](),  
[include/ck_tile/ops/epilogue/cshuffle_epilogue.hpp:18-132]()

---

# Summary

The `ck_tile` GEMM pipelines represent a sophisticated, modular library of memory and compute scheduling policies for AMD GPUs. They allow diverse workload optimization through careful pipeline design, layered scheduling (intrawave/interwave), and instruction pipelining leveraging hardware synchronization constructs.

Pipeline choices depend on workload size, datatype, memory/compute balance, and hardware features with compile-time selection enabling specialized high-performance kernels.

The `UniversalGemmPipelineProblem` abstraction together with policies and schedulers enables flexible, efficient kernel instantiation targeting modern AMD GPU architectures.

---

# References to Code and Further Reading

- Universal GEMM pipeline and policy implementation: [include/ck_tile/ops/gemm/pipeline/gemm_universal_pipeline_ag_bg_cr_policy.hpp:16-185]()
- Compute V3 pipeline: [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v3.hpp:16-123]()
- Memory pipeline and scheduling: [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_mem.hpp:17-148]()
- Pipeline selection and utils: [example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:20-132]()
- Scheduling and instruction grouping: [include/ck_tile/ops/flatmm/pipeline/flatmm_pipeline_agmem_bgmem_creg_v1.hpp:220-463]()
- Epilogue processing: [include/ck_tile/ops/epilogue/cshuffle_epilogue.hpp:18-132]()

---

**Sources:**  
Multiple files listed above with line ranges as per code excerpts.

---

