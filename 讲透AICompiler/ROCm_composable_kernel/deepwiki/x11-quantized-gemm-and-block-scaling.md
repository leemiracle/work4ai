<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Quantized GEMM and Block Scaling · fetched 2026-11-17 -->

# Quantized GEMM and Block Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/01_gemm/gemm_xdl_lds_direct_load_fp16.cpp](example/01_gemm/gemm_xdl_lds_direct_load_fp16.cpp)
- [example/01_gemm/gemm_xdl_lds_direct_load_fp32.cpp](example/01_gemm/gemm_xdl_lds_direct_load_fp32.cpp)
- [example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_fp8_ab_scale.cpp](example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_fp8_ab_scale.cpp)
- [example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_fp8_blockscale_bpreshuffle.cpp](example/65_gemm_multiply_multiply/gemm_multiply_multiply_xdl_fp8_blockscale_bpreshuffle.cpp)
- [example/ck_tile/17_grouped_gemm/quant_grouped_gemm.cpp](example/ck_tile/17_grouped_gemm/quant_grouped_gemm.cpp)
- [example/ck_tile/17_grouped_gemm/quant_run_grouped_gemm_example.hpp](example/ck_tile/17_grouped_gemm/quant_run_grouped_gemm_example.hpp)
- [example/ck_tile/18_flatmm/mxgemm/mx_flatmm_data_cache_prefetch.cpp](example/ck_tile/18_flatmm/mxgemm/mx_flatmm_data_cache_prefetch.cpp)
- [example/ck_tile/38_block_scale_gemm/CMakeLists.txt](example/ck_tile/38_block_scale_gemm/CMakeLists.txt)
- [example/ck_tile/38_block_scale_gemm/README.md](example/ck_tile/38_block_scale_gemm/README.md)
- [example/ck_tile/38_block_scale_gemm/gemm_quant.cpp](example/ck_tile/38_block_scale_gemm/gemm_quant.cpp)
- [example/ck_tile/38_block_scale_gemm/gemm_quant_rowcol.cpp](example/ck_tile/38_block_scale_gemm/gemm_quant_rowcol.cpp)
- [example/ck_tile/38_block_scale_gemm/gemm_quant_tensor.cpp](example/ck_tile/38_block_scale_gemm/gemm_quant_tensor.cpp)
- [example/ck_tile/38_block_scale_gemm/gemm_utils.hpp](example/ck_tile/38_block_scale_gemm/gemm_utils.hpp)
- [example/ck_tile/38_block_scale_gemm/run_gemm_quant_example.inc](example/ck_tile/38_block_scale_gemm/run_gemm_quant_example.inc)
- [example/ck_tile/42_mx_gemm/mx_gemm.cpp](example/ck_tile/42_mx_gemm/mx_gemm.cpp)
- [example/ck_tile/42_mx_gemm/mx_gemm.hpp](example/ck_tile/42_mx_gemm/mx_gemm.hpp)
- [example/ck_tile/42_mx_gemm/mx_gemm_instance.hpp](example/ck_tile/42_mx_gemm/mx_gemm_instance.hpp)
- [example/ck_tile/42_mx_gemm/run_mx_gemm.inc](example/ck_tile/42_mx_gemm/run_mx_gemm.inc)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v1_ab_scale.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v1_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v2_ab_scale.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v2_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v3_ab_scale.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_xdlops_v3_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle_v3_ab_scale.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle_v3_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle_v3_blockscale_bpreshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle_v3_blockscale_bpreshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d_ab_scale.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d_ab_scale.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d_blockscale_b_preshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_v3_multi_d_blockscale_b_preshuffle.hpp)
- [include/ck_tile/core/utility/mixed_prec_compute_type.hpp](include/ck_tile/core/utility/mixed_prec_compute_type.hpp)
- [include/ck_tile/host/mx_processing.hpp](include/ck_tile/host/mx_processing.hpp)
- [include/ck_tile/host/tensor_shuffle_utils.hpp](include/ck_tile/host/tensor_shuffle_utils.hpp)
- [include/ck_tile/ops/epilogue/cshuffle_epilogue.hpp](include/ck_tile/ops/epilogue/cshuffle_epilogue.hpp)
- [include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_v1.hpp](include/ck_tile/ops/gemm/block/block_gemm_areg_breg_creg_v1.hpp)
- [include/ck_tile/ops/gemm/kernel/mx_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/mx_gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_tdm_default_policy.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_tdm_default_policy.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_tdm_v1.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_tdm_v1.hpp)
- [include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_tdm_v2.hpp](include/ck_tile/ops/gemm/pipeline/gemm_pipeline_ag_bg_cr_comp_tdm_v2.hpp)
- [include/ck_tile/ops/gemm_quant.hpp](include/ck_tile/ops/gemm_quant.hpp)
- [include/ck_tile/ops/gemm_quant/block/block_universal_gemm_ar_aquant_flatbr_bquant_cr.hpp](include/ck_tile/ops/gemm_quant/block/block_universal_gemm_ar_aquant_flatbr_bquant_cr.hpp)
- [include/ck_tile/ops/gemm_quant/block/block_universal_gemm_ar_flatbr_bquant_cr.hpp](include/ck_tile/ops/gemm_quant/block/block_universal_gemm_ar_flatbr_bquant_cr.hpp)
- [include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_bquant_cr.hpp](include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_bquant_cr.hpp)
- [include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_cr.hpp](include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_cr.hpp)
- [include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_bs_bquant_cr.hpp](include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_bs_bquant_cr.hpp)
- [include/ck_tile/ops/gemm_quant/kernel/gemm_quant_kernel.hpp](include/ck_tile/ops/gemm_quant/kernel/gemm_quant_kernel.hpp)
- [include/ck_tile/ops/gemm_quant/kernel/grouped_gemm_quant_kernel.hpp](include/ck_tile/ops/gemm_quant/kernel/grouped_gemm_quant_kernel.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_abquant_pipeline_ag_bg_cr_base.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_abquant_pipeline_ag_bg_cr_base.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_abquant_pipeline_ag_bg_cr_policy.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_abquant_pipeline_ag_bg_cr_policy.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_abquant_pipeline_ag_bg_cr_v3.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_abquant_pipeline_ag_bg_cr_v3.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_aquant_pipeline_ag_bg_cr_mem.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_aquant_pipeline_ag_bg_cr_mem.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_aquant_pipeline_ag_bg_cr_v3.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_aquant_pipeline_ag_bg_cr_v3.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_base.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_base.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_policy.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_policy.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_v3.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_v3.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_group_quant_utils.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_group_quant_utils.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_quant_pipeline_problem.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_quant_pipeline_problem.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_abquant_pipeline_ag_bg_cr_v2.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_abquant_pipeline_ag_bg_cr_v2.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_base_policy.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_base_policy.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_v2.hpp](include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_v2.hpp)
- [include/ck_tile/ops/gemm_quant/pipeline/tile_gemm_quant_traits.hpp](include/ck_tile/ops/gemm_quant/pipeline/tile_gemm_quant_traits.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/gemm_ab_scale.hpp](library/include/ck/library/tensor_operation_instance/gpu/gemm_ab_scale.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_ab_scale/CMakeLists.txt](library/src/tensor_operation_instance/gpu/gemm_ab_scale/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/gemm_ab_scale/device_gemm_ab_scale_xdl_f8_f8_bf16/device_gemm_ab_scale_xdl_f8_f8_bf16_mk_nk_mn_128_128_128.hpp](library/src/tensor_operation_instance/gpu/gemm_ab_scale/device_gemm_ab_scale_xdl_f8_f8_bf16/device_gemm_ab_scale_xdl_f8_f8_bf16_mk_nk_mn_128_128_128.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_ab_scale/device_gemm_ab_scale_xdl_f8_f8_bf16/device_gemm_ab_scale_xdl_f8_f8_bf16_mk_nk_mn_128_128_128_comp_default_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_ab_scale/device_gemm_ab_scale_xdl_f8_f8_bf16/device_gemm_ab_scale_xdl_f8_f8_bf16_mk_nk_mn_128_128_128_comp_default_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_ab_scale/device_gemm_ab_scale_xdl_f8_f8_bf16/device_gemm_ab_scale_xdl_f8_f8_bf16_mk_nk_mn_128_128_128_comp_kpadding_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_ab_scale/device_gemm_ab_scale_xdl_f8_f8_bf16/device_gemm_ab_scale_xdl_f8_f8_bf16_mk_nk_mn_128_128_128_comp_kpadding_instance.cpp)
- [profiler/src/profile_gemm_ab_scale.cpp](profiler/src/profile_gemm_ab_scale.cpp)
- [test/ck_tile/gemm_block_scale/CMakeLists.txt](test/ck_tile/gemm_block_scale/CMakeLists.txt)
- [test/ck_tile/gemm_block_scale/test_gemm_quant_abquant_preshuffle_2d.cpp](test/ck_tile/gemm_block_scale/test_gemm_quant_abquant_preshuffle_2d.cpp)
- [test/ck_tile/gemm_block_scale/test_gemm_quant_abquant_splitk_decode.cpp](test/ck_tile/gemm_block_scale/test_gemm_quant_abquant_splitk_decode.cpp)
- [test/ck_tile/gemm_block_scale/test_gemm_quant_base.hpp](test/ck_tile/gemm_block_scale/test_gemm_quant_base.hpp)
- [test/ck_tile/gemm_block_scale/test_gemm_quant_fixtures.hpp](test/ck_tile/gemm_block_scale/test_gemm_quant_fixtures.hpp)
- [test/ck_tile/gemm_block_scale/test_gemm_quant_rowcol.cpp](test/ck_tile/gemm_block_scale/test_gemm_quant_rowcol.cpp)
- [test/ck_tile/gemm_mx/test_mx_gemm_pipeline_kernel_types.hpp](test/ck_tile/gemm_mx/test_mx_gemm_pipeline_kernel_types.hpp)
- [test/ck_tile/gemm_mx/test_mx_gemm_pipeline_ut_cases.inc](test/ck_tile/gemm_mx/test_mx_gemm_pipeline_ut_cases.inc)
- [test/ck_tile/gemm_mx/test_mx_gemm_pipeline_util.hpp](test/ck_tile/gemm_mx/test_mx_gemm_pipeline_util.hpp)
- [test/ck_tile/grouped_gemm_mx/test_mx_grouped_gemm_util.hpp](test/ck_tile/grouped_gemm_mx/test_mx_grouped_gemm_util.hpp)
- [test/ck_tile/grouped_gemm_quant/CMakeLists.txt](test/ck_tile/grouped_gemm_quant/CMakeLists.txt)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_abquant_splitk_smoke.cpp](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_abquant_splitk_smoke.cpp)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_aquant.cpp](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_aquant.cpp)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_bquant.cpp](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_bquant.cpp)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_rowcol.cpp](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_rowcol.cpp)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_tensor.cpp](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_tensor.cpp)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_ut_cases.inc](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_quant_ut_cases.inc)
- [test/ck_tile/grouped_gemm_quant/test_grouped_gemm_util_quant.hpp](test/ck_tile/grouped_gemm_quant/test_grouped_gemm_util_quant.hpp)

</details>



## Purpose and Scope

This page documents the quantized GEMM (General Matrix Multiplication) operations and block scaling capabilities in the Composable Kernel (CK) library. These features enable efficient low-precision matrix multiplication where inputs or intermediate blocks are quantized with associated scale tensors that can be shared across blocks of elements to reduce memory bandwidth and compute cost. 

The documentation covers:

- Supported quantization modes: `AQuant`, `BQuant`, `ABQuant`, `RowCol`, and `Tensor` quantization
- Implementation of block-scale GEMM and AB-scale pipelines
- Microscaling (MX) GEMM support optimized for specialized FP4/FP8 hardware
- Details of data flow, pipeline architecture, and block-level kernel implementations
- Test infrastructure validating correctness and performance

For details on standard GEMM and batched GEMM, see the child sections [Standard GEMM Operations and Configuration](#4.1.1) and [Batched and Grouped GEMM](#4.1.2).

---

## Quantization Modes

The CK library supports five primary quantization modes (enumerated as `QuantType`) with distinct ways to quantize input matrices and their associated scale tensors:

```mermaid
graph TB
    QuantType["QuantType enum<br>(tile_gemm_quant_traits.hpp)"]

    AQuant["AQuantGrouped (0)<br/>Quantizes A matrix in K-axis blocks<br/>Scale shape: [M, K / GroupSize.kK]"]
    BQuant["BQuantGrouped (1)<br/>Quantizes B matrix in K×N blocks<br/>Scale shape: [K / GroupSize.kK, N / GroupSize.kN]"]
    ABQuant["ABQuantGrouped (4)<br/>Quantizes both A and B<br/>Scales: AQ[M, K/GS], BQ[K/GS, N/GS]"]
    RowCol["RowColQuant (2)<br/>Per-row scale for A, per-column scale for B<br/>Scales: AQ[M,1], BQ[1,N]"]
    Tensor["TensorQuant (3)<br/>Single scalar scale per tensor<br/>Scales: AQ[1], BQ[1]"]

    QuantType --> AQuant
    QuantType --> BQuant
    QuantType --> ABQuant
    QuantType --> RowCol
    QuantType --> Tensor
```

| Quant Mode       | Description                            | A Quantization                                      | B Quantization                                | Scale Tensor Shapes                              | Grouping Details                                  |
|------------------|-------------------------------------|----------------------------------------------------|-----------------------------------------------|--------------------------------------------------|--------------------------------------------------|
| **AQuantGrouped** | A matrix block-wise quantization    | Quant in blocks along K axis                        | None                                          | AQ: [M, K / GroupSize.kK]                         | GroupSize controls quant block dimension along K |
| **BQuantGrouped** | B matrix 2D block-wise quantization | None                                               | Quantized in blocks along K and N axes         | BQ: [K / GroupSize.kK, N / GroupSize.kN]         | GroupSize defines 2D quant block coverage         |
| **ABQuantGrouped**| Both A and B quantized with block scales | Quant blocks along K axis                          | Quant 2D blocks along K and N                    | AQ: [M, K / GroupSize.kK], BQ: [K / GroupSize.kK, N/GroupSize.kN] | Separate group sizes for A and B                  |
| **RowColQuant**   | Per row/column scale quantization    | Row-wise (full K) scale                            | Column-wise (full K) scale                      | AQ: [M,1], BQ: [1,N]                             | Fixed group size = 1                               |
| **TensorQuant**   | Single scalar scale per tensor       | Single scale for the entire tensor                  | Single scale for entire tensor                  | AQ: [1], BQ: [1]                                 | Fixed group size = 1                               |

The block quantization (`AQuantGrouped`, `BQuantGrouped`, `ABQuantGrouped`) support shared scaling over blocks to improve memory efficiency while enabling fine-grained scale application. `RowCol` and `Tensor` quant modes support simpler single-scale factor per row/column or entire tensor.

Sources:  
`include/ck_tile/ops/gemm_quant/pipeline/tile_gemm_quant_traits.hpp:11-31`(),  
`example/ck_tile/38_block_scale_gemm/README.md:10-17`()

---

## Kernel Architecture

The core quantized GEMM kernel is implemented via the class template `QuantGemmKernel` which coordinates tiled decomposition, pipeline execution, and epilogue handling.

### Key components:

- **Tile Partitioner**: Divides GEMM problem into tiles and schedules blocks
- **GEMM Pipeline**: Implements the main blockwise GEMM loop including quant load, scale application, and compute
- **Epilogue Pipeline**: Applies final post-processing (e.g., CShuffle epilogue for channel shuffle) and writes results
- **QuantType**: The quantization mode flag determining specific algorithms and scale layouts

The host launches kernels by populating a `QuantGemmHostArgs` structure, specifying pointers to matrices, scale tensors, strides, sizes, and batch counts.

```mermaid
graph TB
    HostArgs["QuantGemmHostArgs<br/>(gemm_quant_kernel.hpp:132-168)"]
    MakeKernelArgs["MakeKernelArgs()<br/>(gemm_quant_kernel.hpp:248-267)"]
    KernelArgs["QuantGemmKernelArgs<br/>Includes a_ptr, b_ptr, aq_ptr, bq_ptr, c_ptr"]

    Kernel["QuantGemmKernel<br/>&lt;TilePartitioner, GemmPipeline, EpiloguePipeline, QuantType&gt;"]

    Partitioner["TilePartitioner<br/>e.g. GemmTile1DPartitioner"]
    Pipeline["GemmPipeline<br/>e.g. AQuant, BQuant, ABQuant pipelines"]
    Epilogue["EpiloguePipeline<br/>e.g. CShuffleEpilogue"]

    HostArgs --> MakeKernelArgs
    MakeKernelArgs --> KernelArgs
    KernelArgs --> Kernel

    Kernel --> Partitioner
    Kernel --> Pipeline
    Kernel --> Epilogue
```

Additional factory functions create tiled "block windows" on A, B, and quant scale tensors corresponding to tile partitions prepared for the GPU kernels.

Sources:  
`include/ck_tile/ops/gemm_quant/kernel/gemm_quant_kernel.hpp:190-273`,  
`include/ck_tile/ops/gemm_quant/kernel/gemm_quant_kernel.hpp:404-631`  

---

## Pipeline Implementations

Pipelines encapsulate the main GEMM kernel logic, including loading quant scales, dequantizing, and block multiply-accumulate with scaling.

```mermaid
graph TB
    BasePipeline["BaseGemmPipelineAgBgCrCompV3<br/>Standard unquantized GEMM pipeline"]

    AQuantPipe["AQuantGemmPipelineAgBgCrCompV3<br/>(gemm_aquant_pipeline_ag_bg_cr_v3.hpp)"]
    BQuantPipe["BQuantGemmPipelineAgBgCrCompV3<br/>(gemm_bquant_pipeline_ag_bg_cr_v3.hpp)"]
    ABQuantPipe["ABQuantGemmPipelineAgBgCrCompV3<br/>(gemm_abquant_pipeline_ag_bg_cr_v3.hpp)"]
    WPQuantPipe["WPQuantBPipelineAgBgCrV2 (Weight preshuffle)<br/>(gemm_wp_bquant_pipeline_ag_bg_cr_v2.hpp)"]

    AQuantMem["AQuantGemmPipelineAgBgCrMem<br/>(memory optimized pipeline)"]

    BasePipeline --> AQuantPipe
    BasePipeline --> BQuantPipe
    BasePipeline --> ABQuantPipe

    WPQuantPipe -.Weight Preshuffle-> BQuantPipe
    AQuantMem -.Memory Pipeline-> AQuantPipe

    AQuantPipe --> AQuantImpl["operator()<br/>Loads AQ scales<br/>Applies scale to A blocks"]
    BQuantPipe --> BQuantImpl["operator()<br/>Loads BQ scales<br/>Dequantizes B"]
    ABQuantPipe --> ABQuantImpl["operator()<br/>Loads AQ and BQ scales<br/>Dual-scale apply"]
```

- **Compute-Optimized Pipelines (`*CompV3`)**: Use LDS (shared local memory) for double-buffered input tiles with prefetching to maximize throughput.
- **Memory-Optimized Pipelines (`*Mem`)**: Stream inputs directly from global memory reducing LDS usage, e.g., in AQuant memory pipeline.
- **Weight Preshuffle Pipelines (`WP*`)**: B matrix is offline preshuffled to warp-tile aligned layouts to avoid LDS usage for B, improving memory efficiency and performance on decode workloads.

Sources:  
`include/ck_tile/ops/gemm_quant/pipeline/gemm_aquant_pipeline_ag_bg_cr_v3.hpp:17-25`,  
`include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_v3.hpp:23-40`,  
`include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_v2.hpp:18-32`  

---

## Scale Application Mechanism

Scales associated with quantized GEMM inputs are loaded from memory into registers and applied during blockwise GEMM computation to accumulator tiles.

```mermaid
graph LR
    subgraph "Block GEMM Computation with Quantized Scales"
        ABlock["A Matrix Block<br/>(LDS or Registers)"]
        BBlock["B Matrix Block<br/>(LDS or Registers)"]
        AQScaleBlock["AQ Scales<br/>(Register distributed)"]
        BQScaleBlock["BQ Scales<br/>(Register distributed)"]

        WarpGEMM["Warp-level GEMM Multiply-Accumulate<br/>(MFMA instructions)"]

        ScaleApplication["Scale Application<br/>via tile_elementwise_inout operators"]

        CAccum["Block C Accumulators<br/>(Register distributed)"]
    end

    ABlock --> WarpGEMM
    BBlock --> WarpGEMM
    WarpGEMM --> CAccum

    AQScaleBlock --> ScaleApplication
    BQScaleBlock --> ScaleApplication
    CAccum --> ScaleApplication
    ScaleApplication --> CAccum
```

**Details:**

- In **AQuantGrouped** mode, A blocks are scaled by AQ scales before or after accumulation.
- In **BQuantGrouped** mode, B blocks are dequantized by multiplying with BQ scales.
- In **ABQuantGrouped** mode, both AQ and BQ scales are applied appropriately during compute.
- The scale application is implemented using `tile_elementwise_inout` elementwise operators for efficient per-element or block-wide scale application.

These scale application operations are encapsulated within block-level GEMM implementations in the CK library.

Sources:  
`include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_cr.hpp:1-23`,  
`include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_bs_bquant_cr.hpp:1-22`

---

## Block-Level GEMM Components

Block GEMM classes encapsulate quantized GEMM logic tight to the threadblock and warp-level compute. These classes detail tile shapes, warp configurations, data types, and iteration counts.

```mermaid
graph TB
    BlockGemmBase["BlockGemmQuantBase<br/>(common block utilities)"]

    AQuantBlock["AQuantBlockUniversalGemmAsBsCr<br/>Quantized A with AQ scales"]
    BQuantBlock["BQuantBlockUniversalGemmAsBsCr<br/>Quantized B with BQ scales"]
    ABQuantBlock["ABQuantBlockUniversalGemmAsBsCr<br/>Quantized A & B with AQ/BQ scales"]

    WPBQuantBlock["BlockGemmWeightPreshuffleBQuantARegBRegCReg<br/>Weight preshuffle B mode"]

    BlockGemmBase -.provides utility.-> AQuantBlock
    BlockGemmBase -.provides utility.-> BQuantBlock
    BlockGemmBase -.provides utility.-> ABQuantBlock

    AQuantBlock --> AQuantOp["operator()<br/>LDS A + AQ registers + LDS B → C registers"]
    BQuantBlock --> BQuantOp["operator()<br/>LDS A + LDS B + BQ registers → C registers"]
    ABQuantBlock --> ABQuantOp["operator()<br/>LDS A + AQ registers + LDS B + BQ registers → C registers"]
    WPBQuantBlock --> WPOp["operator()<br/>LDS A + preshuffled B registers + BQ registers → C registers"]
```

These block classes detail nested `GemmTraits_` that specify parameters like:

- Block tile sizes (M,N,K)
- Warp GEMM tile sizes
- QuantGroupSizes controlling scale grouping dimension
- Data types for A, B, quant tensors, accumulators, and outputs
- Loop iteration counts for block-level processing

Sources:  
`include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_cr.hpp:26-115`,  
`include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_bs_bquant_cr.hpp:26-118`

---

## Optimization Strategies

### Preshuffle Quantization

To optimize quant scale tensor load efficiency, preshuffle quantization rearranges scale tensors offline into warp-tile-aligned, padded layouts. This enables:

- Larger, fully coalesced vector loads of scale tensors
- Elimination of inefficient scattered loads and online shuffle in kernels
- Improved kernel efficiency and reduced global load instructions

```mermaid
graph LR
    subgraph "Without PreshuffleQuant"
        NormalLayout["Scale Layout: [M, K/GS] or [K/GS, N]<br/>Normally row/col major"]
        NormalLoad["Scalar or small vector loads<br/>Non-coalesced, scattered"]
        NormalShuffle["Online shuffle() in kernel<br/>Expensive transformations"]
    end

    subgraph "With PreshuffleQuant"
        ShuffledLayout["Pre-shuffled layout:<br/>Warp tile aligned w/ padding"]
        VectorLoad["Vectorized, coalesced large vector loads"]
        NoShuffle["No shuffle in kernel,<br/>Direct register loads"]
    end

    NormalLayout --> NormalLoad --> NormalShuffle
    ShuffledLayout --> VectorLoad --> NoShuffle
```

Host-side utility functions like `shuffle_aq()` and `shuffle_bq()` perform these tensor reshuffles before copying scales to device memory.

Sources:  
`include/ck_tile/ops/gemm_quant/kernel/gemm_quant_kernel.hpp:282-359`,  
`example/ck_tile/38_block_scale_gemm/run_gemm_quant_example.inc:689-769`

---

### Weight Preshuffle (WP) Pipeline

This optimization rearranges the B matrix data offline into a preshuffled layout matching warp tile register distribution and vector lane order. Benefits:

- Eliminates LDS usage for B matrix inside kernel
- Enables direct warp register loads of B from global memory
- Significantly boosts performance, especially decode workloads with small M
- BQ scale tensors remain and are applied in registers

The `WPQuantBPipelineAgBgCrV2` pipeline implements this strategy, combining weight preshuffle, B matrix load from global memory, and BLAS style quant scaling on GPU.

Sources:  
`include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_v2.hpp:99-170`,  
`example/ck_tile/38_block_scale_gemm/README.md:21-27`  

---

## API and Example Usage

The quantized GEMM entrypoint for users is the `gemm_calc_quant()` templated function, which selects appropriate pipeline and launches kernels based on the quant mode and configuration.

Key components:

- `QuantGemmHostArgs`: Packs matrix pointers, scale tensor pointers, sizes, strides, and batch counts.
- `TileGemmQuantTraits`: Encapsulates quantization traits including layouts, padding, quant modes, and preshuffle flags.
- `QuantGroupShape<M, N, K>`: Describes quantization group sizes for scale blocking.

Gemm configuration examples:

| Workload Type              | Example GemmConfig                        | Features                                     |
|---------------------------|------------------------------------------|----------------------------------------------|
| Decode (small M)           | `GemmConfigPreshuffleB_BQuant_Decode`   | M=16, N=64, K=256, PreshuffleB=true          |
| Prefill (large M)          | `GemmConfigPreshuffleB_BQuant_Prefill`  | M=128, N=128, K=128, PreshuffleB=true         |
| AQuant decode workload      | `GemmConfigQuantDecode`                   | Optimized small tile decode                    |
| AQuant preshuffle decode    | `GemmConfigPreshuffleQuantDecode`        | Uses preshuffled quant scales                  |

These configurations balance tile sizes, vector loads, preshuffling, and quant modes for optimal throughput.

Sources:  
`example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:57-255`,  
`example/ck_tile/38_block_scale_gemm/run_gemm_quant_example.inc:22-92`,  
`example/ck_tile/38_block_scale_gemm/README.md:41-82`  

---

## Data Flow Through Quantized GEMM

Below is a high-level flow of the data and control within quantized GEMM, demonstrating host-side preparation, device memory movement, and device compute:

```mermaid
graph TB
    subgraph "Host Preparation"
        AHost["A matrix [M, K]<br/>(quantized, e.g. fp8, int4)"]
        BHost["B matrix [K, N]<br/>(quantized, e.g. fp8, int4)"]
        AQHost["AQ scales tensor [M, K/GroupSize] or [M,1]"]
        BQHost["BQ scales tensor [K/GroupSize, N] or [1, N]"]

        Preshuffle["Optional preshuffle steps:<br/>shuffle_b(), shuffle_aq(), shuffle_bq()"]
    end

    subgraph "Device Execution"
        AGlobal["A matrix in global memory"]
        BGlobal["B matrix in global memory"]
        AQGlobal["AQ scale tensor in global memory"]
        BQGlobal["BQ scale tensor in global memory"]

        ALDS["A matrix double-buffered LDS"]
        BLDS["B matrix double-buffered LDS (skipped for WP pipeline)"]

        AQRegs["AQ scales loaded into registers"]
        BQRegs["BQ scales loaded into registers"]

        WarpGEMM["Warp-level GEMM compute<br/>(matrix multiply-accumulate)"]

        CRegs["C accumulators in registers"]

        ScaleApply["Scale application<br/>via tile_elementwise_inout"]

        Epilogue["CShuffle epilogue for channel shuffle and writeback"]

        CGlobal["Output C matrix in global memory [M, N]"]
    end

    AHost --> Preshuffle
    BHost --> Preshuffle
    AQHost --> Preshuffle
    BQHost --> Preshuffle

    Preshuffle --> BGlobal

    AHost --> AGlobal
    AQHost --> AQGlobal
    BQHost --> BQGlobal

    AGlobal --> ALDS
    BGlobal --> BLDS

    AQGlobal --> AQRegs
    BQGlobal --> BQRegs

    ALDS --> WarpGEMM
    BLDS --> WarpGEMM

    WarpGEMM --> CRegs

    AQRegs --> ScaleApply
    BQRegs --> ScaleApply
    CRegs --> ScaleApply

    ScaleApply --> CRegs

    CRegs --> Epilogue
    Epilogue --> CGlobal
```

Important notes:

- Host can preshuffle weight and scale tensors for better coalescing and vectorization.
- Both A and B tiles buffered in LDS except WP pipeline where B is preshuffled and directly loaded to warp registers.
- Quant scales loaded into registers from global for immediate application in compute.
- Warp-level GEMM instructions (MFMA) perform multiply-accumulate.
- Scale factors applied elementwise on accumulator registers.
- Epilogue processes output and writes to global memory.

Sources:  
`example/ck_tile/38_block_scale_gemm/run_gemm_quant_example.inc:181-278`,  
`include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_v3.hpp:214-430`

---

## Test Infrastructure

Comprehensive GPU and host-side test suite validates GEMM quantization modes, layouts, quant group sizes, and pipeline variants.

### Test fixture classes:

| Test Fixture Class                      | Purpose                                          |
|---------------------------------------|-------------------------------------------------|
| `TestCkTileGemmQuantBase<Tuple, Derived>` | Base template with common GEMM quant utilities   |
| `TestCkTileGemmAQuant<Tuple>`          | Tests focused on AQuant pipeline                  |
| `TestCkTileGemmBQuant<Tuple>`          | Tests focused on BQuant pipeline                  |
| `TestCkTileGemmABQuant<Tuple>`         | Tests on combined ABQuant pipelines               |

Tests cover:

- Data layouts: RowMajor and ColumnMajor combinations for A, B, C, AQ, BQ
- Quant data types: FP8, BF8, packed INT4 (pk_int4_t), FP16, FP32 for accumulators
- Quant group sizes controlling block quant granularity
- Presence/absence of preshuffle quant
- Transpose flags on output
- Padding enabled/disabled on tiles
- Split-K and batch GEMM modes

Reference kernels validate correctness including:

- `reference_gemm_quant` for generic quant GEMM
- `reference_gemm_rowcol_quant` for RowCol quantization
- `reference_mxfp4gemm_quant` specialized for packed fp4 GEMM with MX scaling

Sources:  
`test/ck_tile/gemm_block_scale/test_gemm_quant_base.hpp:42-171`,  
`test/ck_tile/gemm_block_scale/test_gemm_quant_fixtures.hpp:142-382`,  
`include/ck_tile/host/reference/reference_gemm.hpp:14-118`

---

# Summary Diagram: Mapping Quantization Modes to Code Entities

```mermaid
graph LR
    QuantType[QuantType (tile_gemm_quant_traits.hpp)]

    AQuant[AQuantGrouped<br/>A quantizable in K-blocks]
    BQuant[BQuantGrouped<br/>B quantizable in K×N blocks]
    ABQuant[ABQuantGrouped<br/>A & B quantizable]
    RowCol[RowColQuant]
    Tensor[TensorQuant]

    Kernel[QuantGemmKernel (gemm_quant_kernel.hpp)]
    PipelineA[AQuantGemmPipelineAgBgCrCompV3<br/>(gemm_aquant_pipeline_ag_bg_cr_v3.hpp)]
    PipelineB[BQuantGemmPipelineAgBgCrCompV3<br/>(gemm_bquant_pipeline_ag_bg_cr_v3.hpp)]
    PipelineAB[ABQuantGemmPipelineAgBgCrCompV3<br/>(gemm_abquant_pipeline_ag_bg_cr_v3.hpp)]
    PipelineWP[WPQuantBPipelineAgBgCrV2<br/>(Weight preshuffle)]

    BlockA[AQuantBlockUniversalGemmAsBsCr<br/>(block_universal_gemm_as_aquant_bs_cr.hpp)]
    BlockB[BQuantBlockUniversalGemmAsBsCr<br/>(block_universal_gemm_as_bs_bquant_cr.hpp)]
    BlockAB[ABQuantBlockUniversalGemmAsBsCr<br/>(block_universal_gemm_as_bs_bquant_cr.hpp)]

    QuantType -->|0| AQuant
    QuantType -->|1| BQuant
    QuantType -->|4| ABQuant
    QuantType -->|2| RowCol
    QuantType -->|3| Tensor

    AQuant --> PipelineA
    BQuant --> PipelineB
    ABQuant --> PipelineAB
    BQuant --> PipelineWP

    Kernel --> PipelineA
    Kernel --> PipelineB
    Kernel --> PipelineAB
    Kernel --> PipelineWP

    PipelineA --> BlockA
    PipelineB --> BlockB
    PipelineAB --> BlockAB
    PipelineWP --> BlockB
```

---

# Summary Diagram: Data and Control Flow Inside Quantized GEMM Kernel

```mermaid
graph TD
    subgraph HostStage
        HostAQ[Host AQ Scales]
        HostBQ[Host BQ Scales]
        HostA[A matrix (quantized)]
        HostB[B matrix (quantized)]
        OptionalPreshuffle["Optional preshuffle/transform:<br/>shuffle_aq(), shuffle_bq(), shuffle_b()"]
    end

    subgraph DeviceStage
        GMemA[A matrix in Global Memory]
        GMemB[B matrix in Global Memory]
        GMemAQ[AQ scales in Global Memory]
        GMemBQ[BQ scales in Global Memory]

        LDSA["Double-buffered LDS for A"]
        LDSB["Double-buffered LDS for B"]

        RegAQ["AQ scales loaded to registers"]
        RegBQ["BQ scales loaded to registers"]

        WarpCompute["Warp-level GEMM (MFMA)"]

        CAccumulator["C Accumulator registers"]

        ScaleApply["Apply scales via tile_elementwise_inout"]

        Epilogue["C shuffle + write back (CShuffleEpilogue)"]

        GlobalC["Output C matrix in Global Memory"]
    end

    HostAQ --> OptionalPreshuffle
    HostBQ --> OptionalPreshuffle
    HostA --> OptionalPreshuffle
    HostB --> OptionalPreshuffle

    OptionalPreshuffle --> GMemB

    HostA --> GMemA
    HostAQ --> GMemAQ
    HostBQ --> GMemBQ

    GMemA --> LDSA
    GMemB --> LDSB
    GMemAQ --> RegAQ
    GMemBQ --> RegBQ

    LDSA --> WarpCompute
    LDSB --> WarpCompute

    WarpCompute --> CAccumulator

    RegAQ --> ScaleApply
    RegBQ --> ScaleApply

    CAccumulator --> ScaleApply
    ScaleApply --> CAccumulator

    CAccumulator --> Epilogue
    Epilogue --> GlobalC
```

---

# References and Sources

- `include/ck_tile/ops/gemm_quant/pipeline/tile_gemm_quant_traits.hpp:1-97`  
- `include/ck_tile/ops/gemm_quant/kernel/gemm_quant_kernel.hpp:132-273, 404-631`  
- `include/ck_tile/ops/gemm_quant/pipeline/gemm_aquant_pipeline_ag_bg_cr_v3.hpp:17-25`  
- `include/ck_tile/ops/gemm_quant/pipeline/gemm_bquant_pipeline_ag_bg_cr_v3.hpp:23-40`  
- `include/ck_tile/ops/gemm_quant/pipeline/gemm_wp_bquant_pipeline_ag_bg_cr_v2.hpp:18-32, 99-170`  
- `include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_cr.hpp:1-23`  
- `include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_bs_bquant_cr.hpp:1-22`  
- `include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_aquant_bs_cr.hpp:26-115`  
- `include/ck_tile/ops/gemm_quant/block/block_universal_gemm_as_bs_bquant_cr.hpp:26-118`  
- `example/ck_tile/38_block_scale_gemm/README.md:1-91`  
- `example/ck_tile/38_block_scale_gemm/gemm_utils.hpp:57-255`  
- `example/ck_tile/38_block_scale_gemm/run_gemm_quant_example.inc:22-92, 181-278, 689-769`  
- `test/ck_tile/gemm_block_scale/test_gemm_quant_base.hpp:42-171`  
- `test/ck_tile/gemm_block_scale/test_gemm_quant_fixtures.hpp:142-382`  
- `include/ck_tile/host/reference/reference_gemm.hpp:14-118`

---

