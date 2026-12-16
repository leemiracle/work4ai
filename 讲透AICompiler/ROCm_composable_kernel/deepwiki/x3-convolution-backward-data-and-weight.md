<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Convolution Backward Data and Weight · fetched 2026-11-17 -->

# 4.3.2 Convolution Backward Data and Weight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client_example/21_grouped_gemm_bias/grouped_gemm_fixed_nk_bias_fp16.cpp](client_example/21_grouped_gemm_bias/grouped_gemm_fixed_nk_bias_fp16.cpp)
- [client_example/22_grouped_gemm/grouped_gemm_fixed_nk_fp16.cpp](client_example/22_grouped_gemm/grouped_gemm_fixed_nk_fp16.cpp)
- [client_example/22_grouped_gemm/grouped_gemm_fixed_nk_fp8.cpp](client_example/22_grouped_gemm/grouped_gemm_fixed_nk_fp8.cpp)
- [client_example/22_grouped_gemm/grouped_gemm_fixed_nk_i8.cpp](client_example/22_grouped_gemm/grouped_gemm_fixed_nk_i8.cpp)
- [example/15_grouped_gemm/grouped_gemm_xdl_fixed_nk_bias_fp16.cpp](example/15_grouped_gemm/grouped_gemm_xdl_fixed_nk_bias_fp16.cpp)
- [example/15_grouped_gemm/grouped_gemm_xdl_fixed_nk_fp16.cpp](example/15_grouped_gemm/grouped_gemm_xdl_fixed_nk_fp16.cpp)
- [example/15_grouped_gemm/grouped_gemm_xdl_fixed_nk_fp16_fp8.cpp](example/15_grouped_gemm/grouped_gemm_xdl_fixed_nk_fp16_fp8.cpp)
- [example/15_grouped_gemm/grouped_gemm_xdl_splitk_fp16.cpp](example/15_grouped_gemm/grouped_gemm_xdl_splitk_fp16.cpp)
- [example/20_grouped_conv_bwd_weight/CMakeLists.txt](example/20_grouped_conv_bwd_weight/CMakeLists.txt)
- [example/20_grouped_conv_bwd_weight/common.hpp](example/20_grouped_conv_bwd_weight/common.hpp)
- [example/20_grouped_conv_bwd_weight/grouped_conv_bwd_weight_dl_fp16.cpp](example/20_grouped_conv_bwd_weight/grouped_conv_bwd_weight_dl_fp16.cpp)
- [example/20_grouped_conv_bwd_weight/grouped_conv_bwd_weight_xdl_bf16.cpp](example/20_grouped_conv_bwd_weight/grouped_conv_bwd_weight_xdl_bf16.cpp)
- [example/20_grouped_conv_bwd_weight/grouped_conv_bwd_weight_xdl_fp16.cpp](example/20_grouped_conv_bwd_weight/grouped_conv_bwd_weight_xdl_fp16.cpp)
- [example/20_grouped_conv_bwd_weight/run_grouped_conv_bwd_weight_example.inc](example/20_grouped_conv_bwd_weight/run_grouped_conv_bwd_weight_example.inc)
- [example/38_grouped_conv_bwd_data_multiple_d/grouped_conv_bwd_data_xdl_fp16_comp_bf8_fp8.cpp](example/38_grouped_conv_bwd_data_multiple_d/grouped_conv_bwd_data_xdl_fp16_comp_bf8_fp8.cpp)
- [example/38_grouped_conv_bwd_data_multiple_d/run_grouped_conv_bwd_data_bias_relu_example.inc](example/38_grouped_conv_bwd_data_multiple_d/run_grouped_conv_bwd_data_bias_relu_example.inc)
- [example/38_grouped_conv_bwd_data_multiple_d/run_grouped_conv_bwd_data_example.inc](example/38_grouped_conv_bwd_data_multiple_d/run_grouped_conv_bwd_data_example.inc)
- [experimental/builder/include/ck_tile/builder/reflect/instance_traits_device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp](experimental/builder/include/ck_tile/builder/reflect/instance_traits_device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp)
- [experimental/builder/include/ck_tile/builder/reflect/instance_traits_device_grouped_conv_bwd_weight_wmma_cshuffle_v3.hpp](experimental/builder/include/ck_tile/builder/reflect/instance_traits_device_grouped_conv_bwd_weight_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_description/multi_index_transform.hpp](include/ck/tensor_description/multi_index_transform.hpp)
- [include/ck/tensor_description/multi_index_transform_helper.hpp](include/ck/tensor_description/multi_index_transform_helper.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmma_selector.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmma_selector.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmmaops_base.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmmaops_base.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmmaops_v1.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmmaops_v1.hpp)
- [include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmmaops_v3.hpp](include/ck/tensor_operation/gpu/block/blockwise_gemm_pipeline_wmmaops_v3.hpp)
- [include/ck/tensor_operation/gpu/device/device_grouped_conv_bwd_weight.hpp](include/ck/tensor_operation/gpu/device/device_grouped_conv_bwd_weight.hpp)
- [include/ck/tensor_operation/gpu/device/device_grouped_conv_bwd_weight_multiple_d.hpp](include/ck/tensor_operation/gpu/device/device_grouped_conv_bwd_weight_multiple_d.hpp)
- [include/ck/tensor_operation/gpu/device/device_grouped_gemm_fixed_nk.hpp](include/ck/tensor_operation/gpu/device/device_grouped_gemm_fixed_nk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_explicit.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_explicit.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_multiple_d_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_multiple_d_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_wmma_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_wmma_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_waveletmodel_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_waveletmodel_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_abd_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_wmma_cshuffle_v3_large_tensor.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_fwd_multiple_d_wmma_cshuffle_v3_large_tensor.hpp)
- [include/ck/tensor_operation/gpu/grid/epilogue_cshuffle_v3_wmma_base.hpp](include/ck/tensor_operation/gpu/grid/epilogue_cshuffle_v3_wmma_base.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_thread_tiles.hpp](include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_thread_tiles.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_thread_tiles_preshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_thread_tiles_preshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_wave_tiles.hpp](include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_wave_tiles.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_wave_tiles_interleave.hpp](include/ck/tensor_operation/gpu/grid/gridwise_ab_transfer_wave_tiles_interleave.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_wmma_cshuffle_v3.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_wmma_cshuffle_v3.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_wmma_cshuffle_v3_common.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_wmma_cshuffle_v3_common.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_conv_v3.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_xdl_cshuffle_conv_v3.hpp)
- [include/ck/tensor_operation/gpu/thread/threadwise_tensor_slice_transfer.hpp](include/ck/tensor_operation/gpu/thread/threadwise_tensor_slice_transfer.hpp)
- [include/ck/tensor_operation/operator_transform/transform_conv_bwd_data_to_gemm_v1.hpp](include/ck/tensor_operation/operator_transform/transform_conv_bwd_data_to_gemm_v1.hpp)
- [include/ck/tensor_operation/operator_transform/transform_conv_bwd_weight_to_gemm.hpp](include/ck/tensor_operation/operator_transform/transform_conv_bwd_weight_to_gemm.hpp)
- [include/ck/tensor_operation/operator_transform/transform_conv_bwd_weight_to_gemm_v2.hpp](include/ck/tensor_operation/operator_transform/transform_conv_bwd_weight_to_gemm_v2.hpp)
- [include/ck/tensor_operation/operator_transform/transform_conv_fwd_to_gemm.hpp](include/ck/tensor_operation/operator_transform/transform_conv_fwd_to_gemm.hpp)
- [include/ck/utility/debug.hpp](include/ck/utility/debug.hpp)
- [include/ck/utility/f8_utils.hpp](include/ck/utility/f8_utils.hpp)
- [include/ck/utility/functional2.hpp](include/ck/utility/functional2.hpp)
- [include/ck/utility/functional3.hpp](include/ck/utility/functional3.hpp)
- [include/ck/utility/magic_division.hpp](include/ck/utility/magic_division.hpp)
- [include/ck/utility/numeric_limits.hpp](include/ck/utility/numeric_limits.hpp)
- [include/ck/utility/numeric_utils.hpp](include/ck/utility/numeric_utils.hpp)
- [include/ck/utility/random_gen.hpp](include/ck/utility/random_gen.hpp)
- [include/ck_tile/core/utility/random.hpp](include/ck_tile/core/utility/random.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_wmma_v3_instances.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_wmma_v3_instances.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_xdl_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_xdl_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_xdl_v3_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_xdl_v3_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_weight/device_grouped_conv_bwd_weight_v3_wmma_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_weight/device_grouped_conv_bwd_weight_v3_wmma_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_weight/device_grouped_conv_bwd_weight_v3_xdl_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_weight/device_grouped_conv_bwd_weight_v3_xdl_instance.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_wmma_cshufflev3_large_tensor_instance.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_fwd/device_grouped_conv_fwd_wmma_cshufflev3_large_tensor_instance.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_multi_abd/device_gemm_wmma_multi_abd_gelu_bf16_i8_bf16_mk_kn_mn_v1_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_multi_abd/device_gemm_wmma_multi_abd_gelu_bf16_i8_bf16_mk_kn_mn_v1_instance.cpp)
- [test/grouped_convnd_bwd_data/test_grouped_convnd_bwd_data.cpp](test/grouped_convnd_bwd_data/test_grouped_convnd_bwd_data.cpp)
- [test/grouped_convnd_bwd_data/test_grouped_convnd_bwd_data_interface.cpp](test/grouped_convnd_bwd_data/test_grouped_convnd_bwd_data_interface.cpp)
- [test/grouped_convnd_bwd_weight/test_grouped_convnd_bwd_weight_interface_xdl.cpp](test/grouped_convnd_bwd_weight/test_grouped_convnd_bwd_weight_interface_xdl.cpp)
- [test/util/unit_ford.cpp](test/util/unit_ford.cpp)

</details>



This section documents the backward data and backward weight grouped convolution device operations in the Composable Kernel (CK) library, including their specialized two-stage and wavelet variants. It covers the core implementations that transform convolution backward problems into GEMM, key data flow patterns, and main kernel entry points. Detailed descriptions of conv-to-GEMM transforms, kernel dispatch logic, and code entity mappings are included.

---

## Overview

Convolution backward operations compute gradients either with respect to the input data (Backward Data) or with respect to the convolution filter weights (Backward Weight). These operations are essential components of training deep neural networks.

The CK library provides highly optimized **grouped convolution backward** implementations for AMD GPUs that leverage **conv-to-GEMM transforms**, optimized GEMM kernels, and advanced kernel dispatch strategies for efficiency and flexibility. 

Backward data and backward weight convolutions are implemented as device operations which internally perform gridwise GEMMs operating on transformed tensor layouts along with appropriate element-wise operations.

---

## 1. Backward Data Grouped Convolution Device Operations

### 1.1. Implementations

Backward data convolutions compute input gradients using the output gradients and weights. The CK library implements multiple spatial dimension backward data kernels using AMD-specific matrix instruction sets and optimized block scheduling:

- **XDLops CShuffle Variant** (`device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp`): Provides a templated device kernel `kernel_grouped_conv_bwd_data_multiple_d_xdl_cshuffle` that supports N-D spatial dimensions via conv-to-GEMM transformation using XDL matrix instructions (XDLops). The kernel dispatches multiple groups, handling strided/batched pointer offset calculations and uses shared LDS memory buffers for intra-block data exchange and pipeline staging [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp:73-147]().

- **WMMA CShuffle Variant** (`device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp`): Similar multiple-D backward data kernel using wavefront MMA (WMMA) instructions optimized for modern AMD architectures (gfx11+). It applies `GridwiseGemm_wmma_cshuffle_v3` and supports dynamic per-group kernel args, pointer offsets, and epilogue operations [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp:1-153]().

### 1.2. Conv-to-GEMM Transform for Backward Data

The class template `TransformConvBwdDataToGemm_v1` transforms convolution backward data tensor layouts into equivalent GEMM problem descriptions. Key features:

- Handles 2D and 3D convolution spatial dimensions by reindexing and reshaping with configurable dimension order [include/ck/tensor_operation/operator_transform/transform_conv_bwd_data_to_gemm_v1.hpp:16-156]().

- Supports conditional padding on GEMM dimensions (M and N) to avoid exceeding hardware memory limits (e.g., 2GB max tile size) by computing split-N values.

- Provides device-host constructible descriptor transformations explaining strides and lengths mapping.

### 1.3. Kernel Execution

The primary kernel:

```cpp
__global__ void kernel_grouped_conv_bwd_data_multiple_d_xdl_cshuffle(
    const ABDataType* p_a_grid,
    const ABDataType* p_b_grid,
    DsPointer p_ds_grid,
    EDataType* p_e_grid,
    const std::array<GemmArgs, MaxGroupedGemmGroupsNum> gemm_kernel_args,
    index_t gemms_count,
    AElementwiseOp a_element_op,
    BElementwiseOp b_element_op,
    CDEElementwiseOp cde_element_op,
    ComputePtrOffsetOfBatch compute_ptr_offset_of_batch,
    ComputePtrOffsetOfN compute_ptr_offset_of_n,
    index_t KBatch);
```

- Uses templated GridwiseGemm implementations to perform blockwise GEMM.

- Supports multiple grouped convolutions via runtime selection of kernel args indexed by `blockIdx`.

- Uses shared LDS buffers for performance and applies elementwise ops on inputs and outputs.

- Accommodates work partitioning over KBatch and supports transform descriptor both for inputs and outputs.

- Employs `Block2CTileMap` patterns for mapping workgroups to compute tiles.

This kernel and associated device-side logic provide a highly efficient backward data convolution using AMD hardware matrix instructions [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp:73-147]().

### 1.4. Instance Factories and Layouts

The grouped backward data instances are declared in the instance library header:

- `device_grouped_conv_bwd_data_xdl_instance.hpp` contains commonly used instances with mixed precision FP16/FP32 and layouts optimized for backward data with grouped convolutions.

- The instances wrap template instantiation of `DeviceGroupedConvBwdDataMultipleD_Xdl_CShuffle_v1`, specializing for data types, tensor layouts, and convolution parameters, facilitating easy reuse [library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_xdl_instance.hpp:1-70]().

---

## 2. Backward Weight Grouped Convolution Device Operations

### 2.1. Implementations

Backward weight convolutions compute gradients with respect to convolution weights, often requiring batched and reduction optimizations.

Several implementations exist:

- **XDLops CShuffle V3 Kernel** (`device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp`): The main kernel `kernel_grouped_conv_bwd_weight_xdl_cshuffle_v3` implements backward weight grouped convolution on AMD GPUs using XDLops instructions with c-shuffle epilogues. Supports split-K parallel reduction, uses shared LDS buffers, and handles elementwise ops and offset computations [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp:1-150]().

- **Two-Stage XDLops CShuffle Kernel** (`device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp`): Provides a two-stage kernel where the first stage produces partial sums, and the second stage reduces these sums globally. Supports merged group reduction to improve performance for large convolutions. This kernel variant optimizes LDS usage and kernel dispatch [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp:1-144]().

- Additional two-stage wavelet and WMMA-based variants include further architectural optimizations for newer AMD GPUs and specific workload characteristics.

### 2.2. Conv-to-GEMM Transform for Backward Weight

Backward weight convolution problems are converted to GEMM via:

- `transform_conv_bwd_weight_to_gemm` and `transform_conv_bwd_weight_to_gemm_v2` that apply permutations, reshape, and padding to tensors to present GEMM layouts suitable for batched execution.

- Handles batched K dimension splitting (split-K) to leverage parallelism over feature maps.

- Manages tensor formats including NHWGC and others for efficient indexing.

### 2.3. Kernel Launch and Dispatch

- Kernels accept descriptors for input (A), output gradient (B), and weight gradient (C) grids.

- Pointer offset functors enable batched/grouped execution with striding.

- The kernel `kernel_grouped_conv_bwd_weight_xdl_cshuffle_v3` is responsible for:

  - Computing block indices for the grouped GEMM tasks.

  - Allocating shared memory for load/store scratchpads.

  - Calling templated `GridwiseGemmXdlCshuffleConvV3` implementations for the compute.

- `DispatchSplitKHack` utility function manages switching execution modes based on runtime split-K flags, redirecting between different GEMM dispatch code paths [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle.hpp:39-104]().

---

## 3. Two-stage and Wavelet Variants

Backward weight kernels have extended variants to improve performance and memory efficiency:

- **Two-Stage Kernels**: By splitting the reduction of partial sums across multiple kernel launches, the first kernel computes partial GEMM results and the second kernel reduces these partials into final weight gradients. This lowers LDS usage and improves parallel reduction efficiency [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp:44-144]().

- **Wavelet Model Kernels**: Apply wavelet transform concepts to backward weight computations, reordering data and leveraging specialized memory access patterns. These variants combine wavelet-based transforms and XDLops or WMMA kernels to accelerate computation and reduce memory bandwidth pressure.

- **WMMA-Based Two-Stage Kernels**: For newer GPUs supporting wavefront MMA instructions, analogous two-stage implementations offer performance and precision benefits.

---

## 4. Profiler and Instance Utilities

The library includes profiler helpers and instance registries for benchmarking and selection purposes:

- Backward weight profilers enumerate and display available kernel instances for tuning experiments [profiler/include/profiler/profile_grouped_conv_bwd_weight_impl.hpp:1-152]().

- Similar profiling tools exist for backward data, providing timing, correctness checks, and ability to select kernel variants [profiler/include/profiler/profile_grouped_conv_bwd_data_impl.hpp:1-149]().

---

## 5. Key Data Flow and Component Interaction

### Data Flow Description

1. **Transformation Stage**: Input tensors (input activations, weights or output gradients) are transformed into GEMM-specific tensor layouts using tensor descriptor helpers and conv-to-GEMM transformations. This reshaping enables efficient mapping to GEMM-style matrix multiplications.

2. **Offset Calculators**: `ComputePtrOffsetOfBatch` and `ComputePtrOffsetOfN` calculate base pointers dynamically for grouped or batched GEMMs, taking care of strides and memory layout, including split-K and split-N partitioning.

3. **GEMM Compute Stage**: The core compute is dispatched to highly optimized gridwise GEMM kernels (e.g., `GridwiseGemmMultipleD_xdl_cshuffle`, `GridwiseGemm_wmma_cshuffle_v3`, or `GridwiseGemmXdlCshuffleConvV3`) which execute matrix multiplications using AMD hardware matrix instructions.

4. **Shared LDS Usage**: Local Data Share (LDS) buffers are utilized per thread block for efficient data staging, reducing global memory bandwidth usage.

5. **Epilogue Stage**: Post-GEMM computation involves epilogue elementwise operations such as scaling, activation application, or atomic accumulation for split-K kernels.

6. **Reduction of Partial Sums**: For two-stage kernels, partial GEMM results are reduced in subsequent kernel launches to produce final gradients.

### Main Code Classes and Functions

| System Concept               | Code Entity & Description                                                                                         |
|-----------------------------|-------------------------------------------------------------------------------------------------------------------|
| Backward Data Kernel         | `kernel_grouped_conv_bwd_data_multiple_d_xdl_cshuffle` <br> Templated device kernel for backward data grouped conv leveraging GridwiseGemm [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp:73-147]()  |
| Backward Weight Kernel       | `kernel_grouped_conv_bwd_weight_xdl_cshuffle_v3` <br> Main device kernel with XDLops c-shuffle for backward weight grouped conv [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp:1-150]()  |
| Two-Stage Backward Weight    | `kernel_grouped_conv_bwd_weight_xdl_cshuffle_two_stage` <br> Two-stage kernel to reduce LDS pressure and improve reductions [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp:44-144]()  |
| Conv-to-GEMM Transform (Data)| `TransformConvBwdDataToGemm_v1` <br> Tensor transform for backward data convolution to GEMM problem layout [include/ck/tensor_operation/operator_transform/transform_conv_bwd_data_to_gemm_v1.hpp]() |
| Conv-to-GEMM Transform (Weight)| `transform_conv_bwd_weight_to_gemm` and `transform_conv_bwd_weight_to_gemm_v2` <br> Helpers packaging backward weight to GEMM layouts |
| Block-to-C-tile Mapping      | `Block2CTileMap` <br> GPU block to GEMM tile mapping for cooperative computation within kernels |
| Dispatch Wrapper             | `DispatchBatchedGemmSplitKHack` <br> Helper selecting appropriate GEMM execution code paths for split-K [include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle.hpp:39-104]() |

---

## 6. Mermaid Diagrams for Code and Concept Mapping

### Backward Data Convolution Flow

```mermaid
flowchart TB
  subgraph BackwardData
    direction TB
    ConvInput["Input Tensor"]
    Weight["Weight Tensor"]
    OutGrad["Output Gradient"]
    TransformConvBwdDataToGemm_v1["TransformConvBwdDataToGemm_v1"]
    TransformedTensors["Transformed Tensors"]
    KernelGroupedConvBwdData["kernel_grouped_conv_bwd_data_multiple_d_xdl_cshuffle"]
    GridwiseGemm["GridwiseGemmMultipleD_xdl_cshuffle"]
    EpilogueCShuffle["Epilogue CShuffle"]
  end

  ConvInput --> TransformConvBwdDataToGemm_v1
  Weight --> TransformConvBwdDataToGemm_v1
  OutGrad --> TransformConvBwdDataToGemm_v1
  TransformConvBwdDataToGemm_v1 --> TransformedTensors
  TransformedTensors --> KernelGroupedConvBwdData
  KernelGroupedConvBwdData --> GridwiseGemm
  GridwiseGemm --> EpilogueCShuffle
  EpilogueCShuffle --> OutputData["Input Gradient Tensor"]

  style BackwardData fill:#f9f,stroke:#333,stroke-width:1px
```

### Backward Weight Convolution Flow

```mermaid
flowchart TB
  subgraph BackwardWeight
    direction TB
    ConvInput["Input Tensor (N, C, H, W)"]
    OutGrad["Output Gradient Tensor (N, K, Ho, Wo)"]
    TransformConvBwdWeightToGemm["transform_conv_bwd_weight_to_gemm / v2"]
    TransformedTensors["Transformed Tensors (Batched GEMM inputs)"]
    KernelGroupedConvBwdWeight["kernel_grouped_conv_bwd_weight_xdl_cshuffle_v3 / Two-Stage variants"]
    DispatchSplitK["DispatchSplitKHack"]
    GridwiseGemmXdl["GridwiseGemmXdlCshuffleConvV3"]
    EpilogueCShuffle["Epilogue CShuffle"]
    PartialReduction["Two-stage Partial Sum Reduction (optional)"]
  end

  ConvInput --> TransformConvBwdWeightToGemm
  OutGrad --> TransformConvBwdWeightToGemm
  TransformConvBwdWeightToGemm --> TransformedTensors
  TransformedTensors --> DispatchSplitK
  DispatchSplitK --> KernelGroupedConvBwdWeight
  KernelGroupedConvBwdWeight --> GridwiseGemmXdl
  GridwiseGemmXdl --> EpilogueCShuffle
  EpilogueCShuffle --> PartialReduction
  PartialReduction --> WeightGrad["Weight Gradient Tensor"]

  style BackwardWeight fill:#9ff,stroke:#333,stroke-width:1px
```

---

## 7. Summary Table of Key Files and Classes

| Purpose                            | Header / Source File                                    | Key Classes / Functions                               |
|----------------------------------|--------------------------------------------------------|-------------------------------------------------------|
| Backward Data Kernel              | `device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp` | `kernel_grouped_conv_bwd_data_multiple_d_xdl_cshuffle` |
| Backward Data Conv-to-GEMM Transform | `transform_conv_bwd_data_to_gemm_v1.hpp`               | `TransformConvBwdDataToGemm_v1`                       |
| Backward Weight Kernel            | `device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp`   | `kernel_grouped_conv_bwd_weight_xdl_cshuffle_v3`      |
| Two-stage Backward Weight Kernel | `device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp` | `kernel_grouped_conv_bwd_weight_xdl_cshuffle_two_stage` |
| Backward Weight Conv-to-GEMM Transform | `transform_conv_bwd_weight_to_gemm.hpp`, `transform_conv_bwd_weight_to_gemm_v2.hpp` | Conv-to-GEMM transform helpers                       |
| Dispatch Helpers                 | `device_grouped_conv_bwd_weight_xdl_cshuffle.hpp`      | `DispatchBatchedGemmSplitKHack`                       |
| Instance Library                 | `grouped_conv_bwd_data_xdl_instance.hpp` <br> `grouped_conv_bwd_weight_xdl_instance.hpp` | Predefined device operation instances                   |
| Profiler & Utilities             | `profile_grouped_conv_bwd_data_impl.hpp` <br> `profile_grouped_conv_bwd_weight_impl.hpp` | Instance printing, benchmarking support               |

---

## 8. Technical Details and Notes

- **Grouped convolution** support: All backward kernels support grouped convolution where input, output channels, and weights are divided into independent groups, each handled by separate GEMM tasks.

- **Split-K and Split-N support:** Backward weight kernels support split-K reduction stages to increase parallelism; backward data kernels support split-N partitioning to fit large tensors into 2GB memory boundaries.

- **Elementwise Operation Support:** Default to pass-through, the kernels allow custom elementwise operations such as fused activation, scaling, or quantization on input and output tensors.

- **Kernel Launch Bounds:** Defined by `__launch_bounds__`, kernels specify controls on thread block size and minimum blocks per compute unit to optimize GPU occupancy.

- **Wavefront and Thread Coordination:** Efficient execution relies on carefully tuned thread cluster lengths and ordering to maximize memory coalescing and reduce synchronization overhead.

- **GPU Architecture Support:** Compile-time checks support AMD GPU architectures (gfx9, gfx11, gfx12), choosing appropriate instruction sets like XDLops or WMMA to maximize performance.

- **Shared Memory Use:** LDS buffers sized to kernel requirements enable efficient intra-block communication and data reuse, critical for performance.

---

# Summary

This documentation describes CK’s convolution backward data and weight grouped convolution device operations built on top of high-performance gridwise GEMM kernels. Backward data ops support multiple spatial dimensions and kernel dispatch modes with flexible conv-to-GEMM tensor transforms, while backward weight ops provide advanced two-stage, wavelet, and split-K variants to deliver scalable weight gradient computations. The system leverages AMD’s matrix instructions, effective LDS usage, and flexible elementwise dispatch to maximize GPU throughput.

---

**Sources:**

- include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_xdl_cshuffle_v1.hpp:1-147  
- include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_data_multiple_d_wmma_cshuffle_v3.hpp:1-153  
- include/ck/tensor_operation/operator_transform/transform_conv_bwd_data_to_gemm_v1.hpp:1-156  
- include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle_v3.hpp:1-150  
- include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_two_stage_xdl_cshuffle.hpp:1-144  
- include/ck/tensor_operation/gpu/device/impl/device_grouped_conv_bwd_weight_xdl_cshuffle.hpp:39-104  
- library/include/ck/library/tensor_operation_instance/gpu/grouped_conv_bwd_data/device_grouped_conv_bwd_data_xdl_instance.hpp:1-70  
- profiler/include/profiler/profile_grouped_conv_bwd_weight_impl.hpp:1-152  
- profiler/include/profiler/profile_grouped_conv_bwd_data_impl.hpp:1-149

---

