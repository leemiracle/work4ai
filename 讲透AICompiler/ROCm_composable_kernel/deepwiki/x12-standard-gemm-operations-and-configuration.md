<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Standard GEMM Operations and Configuration · fetched 2026-11-17 -->

# Standard GEMM Operations and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/01_gemm/common.hpp](example/01_gemm/common.hpp)
- [example/01_gemm/gemm_dl_fp16.cpp](example/01_gemm/gemm_dl_fp16.cpp)
- [example/01_gemm/gemm_dl_fp32.cpp](example/01_gemm/gemm_dl_fp32.cpp)
- [example/01_gemm/gemm_dl_int8.cpp](example/01_gemm/gemm_dl_int8.cpp)
- [example/01_gemm/gemm_xdl_bf16.cpp](example/01_gemm/gemm_xdl_bf16.cpp)
- [example/01_gemm/gemm_xdl_fp16.cpp](example/01_gemm/gemm_xdl_fp16.cpp)
- [example/01_gemm/gemm_xdl_fp64.cpp](example/01_gemm/gemm_xdl_fp64.cpp)
- [example/01_gemm/gemm_xdl_int8.cpp](example/01_gemm/gemm_xdl_int8.cpp)
- [example/01_gemm/run_gemm_example.inc](example/01_gemm/run_gemm_example.inc)
- [example/01_gemm/run_gemm_example_v2.inc](example/01_gemm/run_gemm_example_v2.inc)
- [example/ck_tile/03_gemm/CMakeLists.txt](example/ck_tile/03_gemm/CMakeLists.txt)
- [example/ck_tile/03_gemm/gemm_basic.cpp](example/ck_tile/03_gemm/gemm_basic.cpp)
- [example/ck_tile/03_gemm/gemm_splitk_two_stage_invoker.hpp](example/ck_tile/03_gemm/gemm_splitk_two_stage_invoker.hpp)
- [example/ck_tile/03_gemm/gemm_utils.hpp](example/ck_tile/03_gemm/gemm_utils.hpp)
- [example/ck_tile/03_gemm/run_gemm_example.inc](example/ck_tile/03_gemm/run_gemm_example.inc)
- [example/ck_tile/03_gemm/universal_gemm.cpp](example/ck_tile/03_gemm/universal_gemm.cpp)
- [example/ck_tile/03_gemm/universal_gemm_invoker.hpp](example/ck_tile/03_gemm/universal_gemm_invoker.hpp)
- [example/ck_tile/16_batched_gemm/batched_gemm.cpp](example/ck_tile/16_batched_gemm/batched_gemm.cpp)
- [example/ck_tile/16_batched_gemm/batched_gemm.hpp](example/ck_tile/16_batched_gemm/batched_gemm.hpp)
- [example/ck_tile/16_batched_gemm/run_batched_gemm_example.inc](example/ck_tile/16_batched_gemm/run_batched_gemm_example.inc)
- [example/ck_tile/gemm_common/vector_size_fallback_dispatch.hpp](example/ck_tile/gemm_common/vector_size_fallback_dispatch.hpp)
- [include/ck/tensor_operation/gpu/device/device_gemm_multiple_d_ab_scale.hpp](include/ck/tensor_operation/gpu/device/device_gemm_multiple_d_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_xdl.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_xdl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv2d_bwd_data_xdl_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv2d_bwd_data_xdl_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_c_shuffle_bias_activation_add_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_c_shuffle_bias_activation_add_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_c_shuffle_bias_activation_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_c_shuffle_bias_activation_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_c_shuffle_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_c_shuffle_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv2d_fwd_xdl_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_convnd_bwd_data_nwc_kxc_nwk_xdl.hpp](include/ck/tensor_operation/gpu/device/impl/device_convnd_bwd_data_nwc_kxc_nwk_xdl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_layernorm_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_layernorm_cshuffle.hpp)
- [include/ck_tile/core/tensor/transpose_tile.hpp](include/ck_tile/core/tensor/transpose_tile.hpp)
- [include/ck_tile/ops/gemm/block/block_mx_asmem_breg_creg.hpp](include/ck_tile/ops/gemm/block/block_mx_asmem_breg_creg.hpp)
- [include/ck_tile/ops/gemm/kernel/batched_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/batched_gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/kernel/universal_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/universal_gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_default_policy.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_async_default_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v5.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v5.hpp)
- [include/ck_tile/ops/gemm/pipeline/tile_gemm_shape.hpp](include/ck_tile/ops/gemm/pipeline/tile_gemm_shape.hpp)
- [include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1.hpp](include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1.hpp)
- [include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1_policy.hpp](include/ck_tile/ops/gemm/pipeline/wp_mx_pipeline_agmem_bgmem_creg_v1_policy.hpp)
- [library/include/ck/library/reference_tensor_operation/gpu/reference_gemm.hpp](library/include/ck/library/reference_tensor_operation/gpu/reference_gemm.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/gemm_blockscale_wp.hpp](library/include/ck/library/tensor_operation_instance/gpu/gemm_blockscale_wp.hpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gkm_gkn_gmn_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gkm_gkn_gmn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gkm_gnk_gmn_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gkm_gnk_gmn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gmk_gkn_gmn_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gmk_gkn_gmn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gmk_gnk_gmn_instance.cpp](library/src/tensor_operation_instance/gpu/batched_gemm/device_batched_gemm_xdl_f16_f16_f16_gmk_gnk_gmn_instance.cpp)
- [profiler/include/profiler/profile_elementwise_layernorm_impl.hpp](profiler/include/profiler/profile_elementwise_layernorm_impl.hpp)
- [profiler/include/profiler/profile_gemm_ab_scale_impl.hpp](profiler/include/profiler/profile_gemm_ab_scale_impl.hpp)
- [test/ck_tile/batched_gemm/test_batched_gemm_util.hpp](test/ck_tile/batched_gemm/test_batched_gemm_util.hpp)
- [test/ck_tile/gemm/CMakeLists.txt](test/ck_tile/gemm/CMakeLists.txt)
- [test/ck_tile/gemm/test_gemm_pipeline_kernel_types.hpp](test/ck_tile/gemm/test_gemm_pipeline_kernel_types.hpp)
- [test/ck_tile/gemm/test_gemm_pipeline_ut_cases.inc](test/ck_tile/gemm/test_gemm_pipeline_ut_cases.inc)
- [test/ck_tile/gemm/test_gemm_pipeline_util.hpp](test/ck_tile/gemm/test_gemm_pipeline_util.hpp)
- [test/ck_tile/gemm/test_universal_gemm_argument_validation.cpp](test/ck_tile/gemm/test_universal_gemm_argument_validation.cpp)

</details>





## Purpose and Scope

This page documents the design and configuration of the standard GEMM (General Matrix Multiplication) kernels within the Composable Kernel (CK) library. It provides detailed technical insights into the basic and universal GEMM kernel implementations, the `GemmConfig` structures that govern kernel behaviors and tile sizes, tile partitioning strategies, and pipeline selections.

Specifically, this page covers:

- The relationship and design between the high-level `GemmKernel` wrapper and the underlying `UniversalGemmKernel` kernel implementation.
- The `GemmHostArgs` and `UniversalGemmHostArgs` structures as problem descriptors.
- The compile-time `GemmConfig` structures defining tile sizes, pipeline selection, scheduling policies, and various optimization flags.
- The hierarchical tile sizes (block tile, warp grid, warp tile) that govern the partitioning of GEMM.
- Pipeline selection design via the `Pipeline` enum and dispatch.
- Data type configuration and tensor layout support.
- Basic GEMM kernel invocation and validation flows.

For information about specialized or advanced GEMM kernels (e.g., batched, quantized, warp-level, pipeline variants), consult the corresponding child pages under section 4.1.

---

## GemmKernel and UniversalGemmKernel

The CK library implements standard GEMM operations with a two-layer kernel design decoupling simplified host interfaces from general kernel implementations. 

### Kernel Architecture

- `GemmKernel` acts as a simplified API wrapper suitable for classic single GEMM operations: one A, one B, and one output matrix.
- `UniversalGemmKernel` provides the general kernel implementation supporting multiple A/B/D tensors, more complex epilogues, and flexible scheduling.

The division allows maintaining a clean separation:
- `GemmKernel` prepares the host-side arguments in simple form (`GemmHostArgs`), converts them to the more general `UniversalGemmHostArgs`, and delegates execution.
- `UniversalGemmKernel` performs the actual GPU block-wise matrix multiplication, manages tile partitioning, coordinates pipeline execution, and invokes epilogue computations.

### Responsibilities

| Component              | Responsibilities                                                                                   |
|------------------------|--------------------------------------------------------------------------------------------------|
| `GemmKernel`           | Converts simple gemm problem description to universal kernel args, calls `UniversalGemmKernel`.   |
| `UniversalGemmKernel`  | Executes GEMM with generalized multi-tensor inputs, manages detailed threading, and epilogue.     |

### Diagram: GEMM Kernel Component Architecture

```mermaid
graph TB
    GemmKernel["GemmKernel&lt;TilePartitioner_,GemmPipeline_,EpiloguePipeline_&gt;"]
    UniversalGemmKernel["UniversalGemmKernel&lt;TilePartitioner_,GemmPipeline_,EpiloguePipeline_&gt;"]

    GemmHostArgs["GemmHostArgs<br/>Single-matrix arguments:<br/>a_ptr, b_ptr, e_ptr,<br/>M, N, K, strides, k_batch"]
    UniversalGemmHostArgs["UniversalGemmHostArgs<br/>Multi-tensor arguments:<br/>as_ptr[], bs_ptr[], ds_ptr[], e_ptr,<br/>M,N,K, strides, k_batch"]

    MakeKernelArgs["GemmKernel::MakeKernelArgs()<br/>Wraps GemmHostArgs to UniversalGemmHostArgs"]
    
    TilePartitioner["TilePartitioner<br/>GemmSpatiallyLocalTilePartitioner<br/>Partition M×N into tiles"]
    GemmPipeline["GemmPipeline<br/>E.g., GemmPipelineAgBgCrCompV3<br/>Block-level compute"]
    EpiloguePipeline["EpiloguePipeline<br/>E.g., CShuffleEpilogue<br/>Output processing"]

    GemmKernel --> UniversalGemmKernel
    GemmHostArgs --> MakeKernelArgs
    MakeKernelArgs --> UniversalGemmHostArgs
    UniversalGemmHostArgs --> UniversalGemmKernel

    UniversalGemmKernel --> TilePartitioner
    UniversalGemmKernel --> GemmPipeline
    UniversalGemmKernel --> EpiloguePipeline
```

Sources: [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:22-175]()

### Template Parameters

Both kernels take the following template parameters:

- `TilePartitioner_`: Defines spatial workgroup-to-data mapping, usually `GemmSpatiallyLocalTilePartitioner`.
- `GemmPipeline_`: Implements the actual GEMM block compute pipeline.
- `EpiloguePipeline_`: Handles the final output processing and epilogue fusion.

Sources: [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:77-87]()

---

## GemmHostArgs and UniversalGemmHostArgs

### GemmHostArgs

`GemmHostArgs` is a simple structure that defines the dimensions and strides of a standard GEMM operation with single A, B, and E (output) tensors:

| Field        | Type         | Description                                               |
|--------------|--------------|-----------------------------------------------------------|
| `a_ptr`      | `const void*`| Pointer to matrix A data                                  |
| `b_ptr`      | `const void*`| Pointer to matrix B data                                  |
| `e_ptr` / `c_ptr` | `void*`   | Pointer to output matrix E (or C)                          |
| `M`          | `index_t`    | Number of rows in output (and A)                          |
| `N`          | `index_t`    | Number of columns in output (and B)                       |
| `K`          | `index_t`    | K dimension (shared dimension of A and B)                 |
| `stride_A`   | `index_t`    | Stride between rows/columns in A depending on layout     |
| `stride_B`   | `index_t`    | Stride between rows/columns in B depending on layout     |
| `stride_E` / `stride_C` | `index_t` | Stride of output matrix                                 |
| `k_batch`    | `index_t`    | Number of split-K batches for parallelization on K       |

This simple structure is sufficient for conventional GEMM configurations.

### UniversalGemmHostArgs

This generalizes `GemmHostArgs` by supporting multiple A, B, and optionally D tensors using arrays of pointers and stride arrays. It also supports a type called `PersistentAsyncInputScheduler` for advanced scheduling.

Both structures are converted properly during kernel invocation.

Sources: [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:20-79](), [include/ck_tile/ops/gemm/kernel/universal_gemm_kernel.hpp:21-87]()

---

## GemmConfig Structures: Tile Sizes and Pipeline Selection

### Overview

`GemmConfig` is a compile-time configuration class that specifies kernel parameters, including tile sizes, pipeline choice, scheduling policy, padding options, and vectorization parameters. The base class defines default values, and specialized configurations override them.

These configurations strongly influence performance, hardware usage, and data layout requirements.

### GemmConfigBase

This base configuration defines default values such as no padding, scheduler type, pipeline, vectorization flags, and multi-wave group parameters.

Excerpt from the base:

```cpp
struct GemmConfigBase
{
    static constexpr bool kPadM = false;
    static constexpr bool kPadN = false;
    static constexpr bool kPadK = false;

    static constexpr bool PermuteA = false;
    static constexpr bool PermuteB = false;

    static constexpr bool TransposeC = false;
    static constexpr bool UseStructuredSparsity = false;

    static constexpr int kBlockPerCu = 1;
    static constexpr ck_tile::index_t TileParitionerGroupNum = 8;
    static constexpr ck_tile::index_t TileParitionerM01 = 4;
    static constexpr auto Scheduler = ck_tile::GemmPipelineScheduler::Intrawave;
    static constexpr ck_tile::GemmPipeline Pipeline = ck_tile::GemmPipeline::COMPUTE_V3;
    static constexpr ck_tile::index_t NumWaveGroups = 1;
    static constexpr bool Preshuffle = false;

    static constexpr bool FixedVectorSize = false;
    static constexpr ck_tile::index_t VectorSizeA = 1;
    static constexpr ck_tile::index_t VectorSizeB = 1;
    static constexpr ck_tile::index_t VectorSizeC = 1;

    static constexpr bool EnableSmallerVectorLoadFallback = false;
    static constexpr bool LargeTensors = false;
};
```

Sources: [example/ck_tile/03_gemm/gemm_utils.hpp:25-65]()

### Tile Size Hierarchy

`GemmConfig` defines three levels of tile sizes:

| Level        | Dimensions       | Description                                                   |
|--------------|------------------|---------------------------------------------------------------|
| Block Tile   | `M_Tile, N_Tile, K_Tile` | The tile size processed by one thread block (workgroup).      |
| Warp Grid    | `M_Warp, N_Warp, K_Warp` | Number of warps arranged along each dimension inside a thread block. |
| Warp Tile    | `M_Warp_Tile, N_Warp_Tile, K_Warp_Tile` | Tile size processed by a single warp; matches hardware matrix multiply dimensions. |

These sizes must satisfy:

```
M_Tile = M_Warp × M_Warp_Tile
N_Tile = N_Warp × N_Warp_Tile
```

`K_Warp_Tile` typically matches the MFMA/WMMA instruction K dimension and depends on the precision.

Diagram: Tile Size Hierarchy

```mermaid
graph TB
    BlockTile["Block Tile<br/>M_Tile × N_Tile × K_Tile<br/>Work per thread block"]
    WarpGrid["Warp Grid<br/>M_Warp × N_Warp × K_Warp<br/>Warp organization"]
    WarpTile["Warp Tile<br/>M_Warp_Tile × N_Warp_Tile × K_Warp_Tile<br/>Work per warp"]
    MFMA["MFMA/WMMA Instructions<br/>Hardware matrix ops"]
    Example["Example: GemmConfigComputeV3&lt;fp16&gt;<br/>M_Tile=16, N_Tile=64, K_Tile=256/sizeof(PrecType)<br/>M_Warp=1, N_Warp=4, K_Warp=1<br/>M_Warp_Tile=16, N_Warp_Tile=16, K_Warp_Tile=16"]

    BlockTile --> WarpGrid
    WarpGrid --> WarpTile
    WarpTile --> MFMA
    Example -.example.-> BlockTile
```

Sources: [example/ck_tile/03_gemm/gemm_utils.hpp:40-140]()

### Common Configuration Variants

Several predefined configurations extend `GemmConfigBase` to specify tile sizes and pipeline types targeting different hardware or workload characteristics. Examples include:

| Config Name                 | M_Tile | N_Tile | K_Tile (fp16)       | Scheduler           | Pipeline      | Notes                            |
|-----------------------------|--------|--------|---------------------|---------------------|---------------|---------------------------------|
| `GemmConfigMemoryInterwave` | 128    | 32     | 64 (128 / sizeof(fp16)) | Interwave           | MEMORY        | Memory-optimized, small N       |
| `GemmConfigMemoryIntrawave` | 128    | 32     | 64 (128 / sizeof(fp16)) | Intrawave           | MEMORY        | Memory-optimized                |
| `GemmConfigComputeV3`       | 16     | 64     | 128 (256 / sizeof(fp16))| Intrawave           | COMPUTE_V3    | Compute-optimized, small block  |
| `GemmConfigComputeV3_1`     | 256    | 256    | 64 (128 / sizeof(fp16)) | Intrawave           | COMPUTE_V3    | Larger tile size                |

Additional variants from the code include `GemmConfigComputeV4`, `GemmConfigComputeV5`, and `GemmConfigComputeV6`, supporting more advanced features such as dual LDS buffering, two wave groups, and hotloop unrolling. These configurations specify increasingly complex and performant pipelines.

Diagram: Configuration Hierarchy

```mermaid
graph TB
    GemmConfigBase["GemmConfigBase<br/>Base defaults"]
    ConfigMemInterwave["GemmConfigMemoryInterwave<br/>Memory-optimized,<br/>Scheduler=Interwave"]
    ConfigMemIntrawave["GemmConfigMemoryIntrawave<br/>Memory-optimized,<br/>Scheduler=Intrawave"]
    ConfigCompV3["GemmConfigComputeV3<br/>Compute-optimized,<br/>Pipeline=COMPUTE_V3"]
    ConfigCompV4["GemmConfigComputeV4<br/>Dual LDS buffer,<br/>Pipeline=COMPUTE_V4"]
    ConfigCompV5["GemmConfigComputeV5<br/>Two wave groups,<br/>Pipeline=COMPUTE_V5"]
    ConfigCompV6["GemmConfigComputeV6<br/>Hotloop unroll,<br/>Pipeline=COMPUTE_V6"]

    GemmConfigBase --> ConfigMemInterwave
    GemmConfigBase --> ConfigMemIntrawave
    GemmConfigBase --> ConfigCompV3
    GemmConfigBase --> ConfigCompV4
    GemmConfigBase --> ConfigCompV5
    GemmConfigBase --> ConfigCompV6
```

Sources: [example/ck_tile/03_gemm/gemm_utils.hpp:90-242]()

---

## Pipeline Selection

The `GemmConfig` exposes a static `Pipeline` constant selecting the GEMM pipeline implementation from `ck_tile::GemmPipeline` enum.

### Pipeline Enum to Class Mapping

Each pipeline corresponds to a specialized class implementing a different GEMM computation method:

| Pipeline Enum          | Pipeline Implementation Class                | Description                                  |
|-----------------------|---------------------------------------------|----------------------------------------------|
| `MEMORY`              | `GemmPipelineAgBgCrMem`                      | Memory-optimized pipeline                    |
| `COMPUTE_V3`          | `GemmPipelineAgBgCrCompV3`                   | Original compute-optimized pipeline          |
| `COMPUTE_V4`          | `GemmPipelineAgBgCrCompV4`                   | Dual LDS buffer, ping-pong LDS pipeline      |
| `COMPUTE_V5`          | `GemmPipelineAgBgCrCompV5`                   | Supports two wave groups                      |
| `COMPUTE_V6`          | `GemmPipelineAgBgCrCompV6`                   | Advanced compute version with loop unrolling |
| `PRESHUFFLE_V2`       | `WeightPreshufflePipelineAGmemBGmemCRegV2`  | Optimized weight pre-shuffle pipeline         |

The dispatch from enum to class is handled by template specialization of `PipelineTypeTraits` that exposes two aliases:
- `GemmPipeline<Problem>`: Basic GEMM pipeline type
- `UniversalGemmPipeline<Problem>`: Compose pipeline for universal GEMM

### Diagram: Pipeline Type Mapping

```mermaid
graph TB
    PipelineEnum["ck_tile::GemmPipeline enum"]
    
    Traits["PipelineTypeTraits&lt;PipelineId&gt;<br/>Dispatch enum to classes"]
    
    MEMORY["GemmPipelineAgBgCrMem"]
    COMPUTE_V3["GemmPipelineAgBgCrCompV3"]
    COMPUTE_V4["GemmPipelineAgBgCrCompV4"]
    COMPUTE_V5["GemmPipelineAgBgCrCompV5"]
    COMPUTE_V6["GemmPipelineAgBgCrCompV6"]
    PRESHUFFLE_V2["WeightPreshufflePipelineAGmemBGmemCRegV2"]

    PipelineEnum --> Traits
    Traits --> MEMORY
    Traits --> COMPUTE_V3
    Traits --> COMPUTE_V4
    Traits --> COMPUTE_V5
    Traits --> COMPUTE_V6
    Traits --> PRESHUFFLE_V2
```

Sources: [example/ck_tile/03_gemm/gemm_utils.hpp:378-434](), [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp:10-166]()

---

## Scheduler Types and Vectorization

### Scheduler

`GemmConfig` includes a static `Scheduler` member that controls how warps in a thread block synchronize and schedule iterations along the K dimension.

- **Intrawave Scheduler** (`GemmPipelineScheduler::Intrawave`):
  All warps within a block process the same K tile simultaneously. This maximizes data reuse in LDS and is typical for dense compute-bound GEMM.

- **Interwave Scheduler** (`GemmPipelineScheduler::Interwave`):
  Warps work on different K tiles concurrently, allowing better latency hiding but potentially increasing LDS usage.

- **Default Scheduler**:
  Some specialized pipelines define their own defaults, often used with preshuffle configurations.

### Vectorization

`GemmConfig` optionally specifies fixed vector widths for global load/store bus accesses for A, B, and C tensors (`VectorSizeA`, `VectorSizeB`, `VectorSizeC`). These vector sizes optimize coalesced memory accesses but must align with internal tiling granularity.

Sources: [example/ck_tile/03_gemm/gemm_utils.hpp:27-65]()

---

## Data Type System and Layouts

### Data Type Configuration

The template `GemmTypeConfig<ADataType, BDataType, CDataType>` maps input and output matrix data types to an accumulation data type suitable for fused multiply-add and high precision intermediate computations.

Example specializations include:

| ADataType | BDataType | AccumulationType | CDataType | Notes                                      |
|-----------|-----------|------------------|-----------|--------------------------------------------|
| `half_t`  | `half_t`  | `float`          | `half_t`  | Half precision (fp16) GEMM                  |
| `bf16_t`  | `bf16_t`  | `float`          | `bf16_t`  | bfloat16 GEMM                              |
| `fp8_t`   | `fp8_t`   | `float`          | `half_t`  | fp8 inputs, half accumulation, output     |
| `bf8_t`   | `bf8_t`   | `float`          | `half_t`  | bf8 precision                             |
| `int8_t`  | `int8_t`  | `int32_t`        | `int32_t` | 8-bit integer GEMM with 32-bit accumulation |
| Mixed precision variants | | | Supports combinations with int4 and mixed precisions |

### Data Type Traits

Helper templates provide string representations of data types for logging and reporting:

| Type         | Name String |
|--------------|-------------|
| `float`      | "fp32"      |
| `double`     | "fp64"      |
| `int32_t`    | "int32"     |
| `half_t`     | "fp16"      |
| `bf16_t`     | "bf16"      |
| `fp8_t`      | "fp8"       |
| `bf8_t`      | "bf8"       |
| `pk_int4_t`  | "pk_int4_t" |
| `int8_t`     | "int8"      |

Sources: [example/ck_tile/03_gemm/gemm_utils.hpp:336-470]()

### Tensor Layouts

GEMM operations support two common matrix layouts from the perspective of tensor storage:

- **RowMajor:** Rows stored contiguously (C-style)
- **ColumnMajor:** Columns stored contiguously (Fortran-style)

All combinations for matrices A, B, and C are supported — RR, RC, CR, and CC. The layout choice affects stride calculation and memory access patterns.

Sources: [example/ck_tile/03_gemm/run_gemm_example.inc:10-40](), [test/ck_tile/gemm/test_gemm_pipeline_kernel_types.hpp:10-60]()

---

## Basic GEMM Execution Flow

### GEMM Invocation Steps

The typical GEMM execution proceeds as follows:

```mermaid
graph TB
    PrepareData["1. Prepare Device Data<br/>Allocate memory, copy A and B matrices"]
    
    CreateHostArgs["2. Create GemmHostArgs<br/>Set pointers, sizes, strides, split-K batch"]
    
    SelectConfig["3. Select GemmConfig<br/>E.g., GemmConfigComputeV3&lt;half_t&gt;"]
    
    BuildProblem["4. Build Problem<br/>Define GemmShape, TilePartitioner, Traits"]
    
    SelectPipeline["5. Select Pipeline and Epilogue<br/>PipelineTypeTraits&lt;Pipeline&gt;"]
    
    InstantiateKernel["6. Instantiate GemmKernel type<br/><- Template parameters"]
    
    MakeKernelArgs["7. Create Kernel Args<br/>Kernel::MakeKernelArgs(hostArgs)"]
    
    Validate["8. Validate Kernel Args<br/>Kernel::IsSupportedArgument(kargs)"]
    
    ComputeGrid["9. Compute Grid and Block Sizes<br/>GridSize(M, N, k_batch), BlockSize()"]
    
    Launch["10. Launch GPU Kernel<br/>launch_kernel(stream, kernel, grid, block, 0, kargs)"]
    
    PrepareData --> CreateHostArgs
    CreateHostArgs --> SelectConfig
    SelectConfig --> BuildProblem
    BuildProblem --> SelectPipeline
    SelectPipeline --> InstantiateKernel
    InstantiateKernel --> MakeKernelArgs
    MakeKernelArgs --> Validate
    Validate --> ComputeGrid
    ComputeGrid --> Launch
```

Sources: [example/ck_tile/03_gemm/run_gemm_example.inc:110-178](), [test/ck_tile/gemm/test_gemm_pipeline_util.hpp:20-110, 130-236]()

### API Methods Summary

Important `GemmKernel` static methods for host-side:

| Method                         | Description                                                      | Returns         |
|--------------------------------|-----------------------------------------------------------------|-----------------|
| `MakeKernelArgs(hostArgs)`      | Converts simple `GemmHostArgs` to general `UniversalGemmHostArgs` | Kernel argument struct |
| `GridSize(M, N, k_batch)`       | Computes launch grid dimensions                                  | `dim3`          |
| `BlockSize()`                   | Returns thread block size (threads per block)                    | `dim3`          |
| `MaxOccupancyGridSize(stream)` | Computes max occupancy grid size for persistent kernels          | `dim3`          |
| `IsSupportedArgument(kargs)`   | Validates kernel arguments for compatibility                     | `bool`          |
| `GetName()`                    | Kernel identifier string                                         | `std::string`   |

Sources: [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:118-163]()

### Example Kernel Invocation Pattern

```cpp
// Create problem description with device pointers and strides
GemmHostArgs args{a_dev_ptr, b_dev_ptr, c_dev_ptr, k_batch, M, N, K, stride_A, stride_B, stride_C};

// Instantiate GEMM kernel type with tile partitioner, pipeline, epilogue
using Kernel = GemmKernel<TilePartitioner, GemmPipeline, Epilogue>;

// Generate kernel launch arguments
auto kernel_args = Kernel::MakeKernelArgs(args);

// Validate if the configuration and args are supported for this kernel
if (!Kernel::IsSupportedArgument(kernel_args)) {
    throw std::runtime_error("Unsupported arguments");
}

// Compute launch grid and block dimensions
dim3 grid = Kernel::GridSize(M, N, k_batch);
dim3 block = Kernel::BlockSize();

// Launch kernel on GPU
launch_kernel(stream, make_kernel(Kernel{}, grid, block, 0, kernel_args));
```

Sources: [example/ck_tile/03_gemm/run_gemm_example.inc:129-178]()

---

## Argument Validation and Error Handling

Before kernel launch, `IsSupportedArgument` ensures:

- The input matrices are appropriately sized and aligned for the kernel tile sizes.
- Strides correspond with the specified layouts.
- Vectorization constraints are met (e.g., vector widths divide the tile K dimension).
- Hardware-specific constraints (e.g., no unsupported data types in certain pipelines) are respected.

If validation fails, kernel launch is aborted with an error exception.

Sources: [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:159-168]()

---

## Performance Metrics

For measuring GEMM kernel performance, the library computes:

- **TFlops (Tera-Floating Operations per second):**

\[
\text{TFlops} = \frac{2 \times M \times N \times K}{\text{time}_{ms} \times 1.0 \times 10^9}
\]

- **Bandwidth (GB/s):**

\[
\text{Bandwidth} = \frac{\text{sizeof}(A) \times M \times K + \text{sizeof}(B) \times K \times N + \text{sizeof}(C) \times M \times N}{\text{time}_{ms} \times 1.0 \times 10^6}
\]

Sources: [example/ck_tile/03_gemm/run_gemm_example.inc:418-432]()

---

# Summary

This section detailed the core structure of the standard GEMM kernels in the CK library, focusing on the `GemmKernel` interface, universal kernel implementation, compile-time configuration via `GemmConfig`, tile partitioning, pipeline dispatch, data type handling, and execution patterns. This fundamental understanding forms the basis for specialized GEMM and advanced tensor operations available in subsequent modules.

---

Sources:

- [example/ck_tile/03_gemm/gemm_utils.hpp:5-165]()
- [include/ck_tile/ops/gemm/kernel/gemm_kernel.hpp:20-175]()
- [include/ck_tile/ops/gemm/kernel/universal_gemm_kernel.hpp:20-87]()
- [example/ck_tile/03_gemm/run_gemm_example.inc:10-178]()
- [example/ck_tile/03_gemm/universal_gemm.cpp:15-106]()
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_v4.hpp:10-166]()
- [test/ck_tile/gemm/test_gemm_pipeline_util.hpp:20-110, 130-236]()
- [test/ck_tile/gemm/test_gemm_pipeline_kernel_types.hpp:10-80]()
- [include/ck_tile/ops/gemm/gemm_common/vector_size_fallback_dispatch.hpp:5-33]()

---

