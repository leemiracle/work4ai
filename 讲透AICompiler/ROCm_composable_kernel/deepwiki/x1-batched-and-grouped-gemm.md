<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Batched and Grouped GEMM · fetched 2026-11-17 -->

# Batched and Grouped GEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/15_grouped_gemm/CMakeLists.txt](example/15_grouped_gemm/CMakeLists.txt)
- [example/15_grouped_gemm/grouped_gemm_multiple_d_dl_fp16.cpp](example/15_grouped_gemm/grouped_gemm_multiple_d_dl_fp16.cpp)
- [example/15_grouped_gemm/grouped_gemm_multiple_d_splitk_xdl_fp16.cpp](example/15_grouped_gemm/grouped_gemm_multiple_d_splitk_xdl_fp16.cpp)
- [example/15_grouped_gemm/grouped_gemm_multiple_d_xdl_fp16.cpp](example/15_grouped_gemm/grouped_gemm_multiple_d_xdl_fp16.cpp)
- [example/15_grouped_gemm/grouped_gemm_xdl_bf16.cpp](example/15_grouped_gemm/grouped_gemm_xdl_bf16.cpp)
- [example/15_grouped_gemm/grouped_gemm_xdl_fp32.cpp](example/15_grouped_gemm/grouped_gemm_xdl_fp32.cpp)
- [example/15_grouped_gemm/run_grouped_gemm_example.inc](example/15_grouped_gemm/run_grouped_gemm_example.inc)
- [example/ck_tile/17_grouped_gemm/CMakeLists.txt](example/ck_tile/17_grouped_gemm/CMakeLists.txt)
- [example/ck_tile/17_grouped_gemm/README.md](example/ck_tile/17_grouped_gemm/README.md)
- [example/ck_tile/17_grouped_gemm/grouped_gemm.cpp](example/ck_tile/17_grouped_gemm/grouped_gemm.cpp)
- [example/ck_tile/17_grouped_gemm/grouped_gemm.hpp](example/ck_tile/17_grouped_gemm/grouped_gemm.hpp)
- [example/ck_tile/17_grouped_gemm/grouped_gemm_multi_d.cpp](example/ck_tile/17_grouped_gemm/grouped_gemm_multi_d.cpp)
- [example/ck_tile/17_grouped_gemm/grouped_gemm_multi_d.hpp](example/ck_tile/17_grouped_gemm/grouped_gemm_multi_d.hpp)
- [example/ck_tile/17_grouped_gemm/grouped_gemm_preshuffle.cpp](example/ck_tile/17_grouped_gemm/grouped_gemm_preshuffle.cpp)
- [example/ck_tile/17_grouped_gemm/run_grouped_gemm_example.inc](example/ck_tile/17_grouped_gemm/run_grouped_gemm_example.inc)
- [example/ck_tile/17_grouped_gemm/run_grouped_gemm_multi_d_example.inc](example/ck_tile/17_grouped_gemm/run_grouped_gemm_multi_d_example.inc)
- [include/ck/tensor_operation/gpu/device/device_grouped_gemm.hpp](include/ck/tensor_operation/gpu/device/device_grouped_gemm.hpp)
- [include/ck/tensor_operation/gpu/device/device_grouped_gemm_splitk.hpp](include/ck/tensor_operation/gpu/device/device_grouped_gemm_splitk.hpp)
- [include/ck/tensor_operation/gpu/device/device_grouped_gemm_tile_loop.hpp](include/ck/tensor_operation/gpu/device/device_grouped_gemm_tile_loop.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_contraction_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_contraction_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_e_permute_xdl.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_e_permute_xdl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_multi_d_xdl.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_multi_d_xdl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_multiple_d_dl.hpp](include/ck/tensor_operation/gpu/device/impl/device_batched_gemm_multiple_d_dl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_conv2d_backward_weight_xdl_c_shuffle_nhwc_kyxc_nhwk.hpp](include/ck/tensor_operation/gpu/device/impl/device_conv2d_backward_weight_xdl_c_shuffle_nhwc_kyxc_nhwk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_dl.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_dl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_waveletmodel_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_gemm_xdl_waveletmodel_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_contraction_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_contraction_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multi_abd_wmma_fixed_nk.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multi_abd_wmma_fixed_nk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multi_abd_xdl_fixed_nk.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multi_abd_xdl_fixed_nk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multiple_d_dl.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multiple_d_dl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multiple_d_splitk_xdl_cshuffle_two_stage.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multiple_d_splitk_xdl_cshuffle_two_stage.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multiple_d_xdl_cshuffle_tile_loop.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_multiple_d_xdl_cshuffle_tile_loop.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_wmma_fixed_nk.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_wmma_fixed_nk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_xdl.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_xdl.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_xdl_fixed_nk.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_xdl_fixed_nk.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_xdl_splitk_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_grouped_gemm_xdl_splitk_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/device/impl/device_splitk_contraction_multiple_d_xdl_cshuffle.hpp](include/ck/tensor_operation/gpu/device/impl/device_splitk_contraction_multiple_d_xdl_cshuffle.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_gemm_dl_multiple_d.hpp](include/ck/tensor_operation/gpu/grid/gridwise_gemm_dl_multiple_d.hpp)
- [include/ck/tensor_operation/gpu/grid/gridwise_tensor_rearrange.hpp](include/ck/tensor_operation/gpu/grid/gridwise_tensor_rearrange.hpp)
- [include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp)
- [library/include/ck/library/reference_tensor_operation/cpu/reference_fpAintB_gemm.hpp](library/include/ck/library/reference_tensor_operation/cpu/reference_fpAintB_gemm.hpp)
- [library/include/ck/library/reference_tensor_operation/cpu/reference_gemm_multiple_d.hpp](library/include/ck/library/reference_tensor_operation/cpu/reference_gemm_multiple_d.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_gemm.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_gemm.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_gemm_tile_loop.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_gemm_tile_loop.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/grouped_gemm_tile_loop_multiply.hpp](library/include/ck/library/tensor_operation_instance/gpu/grouped_gemm_tile_loop_multiply.hpp)
- [library/src/tensor_operation_instance/gpu/grouped_gemm/CMakeLists.txt](library/src/tensor_operation_instance/gpu/grouped_gemm/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/grouped_gemm/device_grouped_gemm_xdl_splitk_f16_f16_f16_mk_kn_mn_instance.cpp](library/src/tensor_operation_instance/gpu/grouped_gemm/device_grouped_gemm_xdl_splitk_f16_f16_f16_mk_kn_mn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/grouped_gemm/device_grouped_gemm_xdl_splitk_f16_f16_f16_mk_nk_mn_instance.cpp](library/src/tensor_operation_instance/gpu/grouped_gemm/device_grouped_gemm_xdl_splitk_f16_f16_f16_mk_nk_mn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/grouped_gemm/device_grouped_gemm_xdl_splitk_f16_f16_f16_mk_nk_mn_irregular_instance.cpp](library/src/tensor_operation_instance/gpu/grouped_gemm/device_grouped_gemm_xdl_splitk_f16_f16_f16_mk_nk_mn_irregular_instance.cpp)
- [profiler/include/profiler/profile_grouped_gemm_impl.hpp](profiler/include/profiler/profile_grouped_gemm_impl.hpp)
- [profiler/include/profiler/profile_grouped_gemm_multiply_tile_loop_impl.hpp](profiler/include/profiler/profile_grouped_gemm_multiply_tile_loop_impl.hpp)
- [profiler/include/profiler/profile_grouped_gemm_tile_loop_impl.hpp](profiler/include/profiler/profile_grouped_gemm_tile_loop_impl.hpp)
- [profiler/src/profile_grouped_gemm.cpp](profiler/src/profile_grouped_gemm.cpp)
- [test/ck_tile/batched_gemm/CMakeLists.txt](test/ck_tile/batched_gemm/CMakeLists.txt)
- [test/ck_tile/batched_gemm/test_batched_gemm_bf16.cpp](test/ck_tile/batched_gemm/test_batched_gemm_bf16.cpp)
- [test/ck_tile/batched_gemm/test_batched_gemm_bf8.cpp](test/ck_tile/batched_gemm/test_batched_gemm_bf8.cpp)
- [test/ck_tile/batched_gemm/test_batched_gemm_f16.cpp](test/ck_tile/batched_gemm/test_batched_gemm_f16.cpp)
- [test/ck_tile/batched_gemm/test_batched_gemm_f8.cpp](test/ck_tile/batched_gemm/test_batched_gemm_f8.cpp)
- [test/ck_tile/batched_gemm/test_batched_gemm_int8.cpp](test/ck_tile/batched_gemm/test_batched_gemm_int8.cpp)
- [test/ck_tile/batched_gemm/test_batched_gemm_ut_cases.inc](test/ck_tile/batched_gemm/test_batched_gemm_ut_cases.inc)
- [test/ck_tile/data_type/test_pk_fp4.cpp](test/ck_tile/data_type/test_pk_fp4.cpp)
- [test/ck_tile/data_type/test_pk_fp6.cpp](test/ck_tile/data_type/test_pk_fp6.cpp)
- [test/ck_tile/grouped_gemm/CMakeLists.txt](test/ck_tile/grouped_gemm/CMakeLists.txt)
- [test/ck_tile/grouped_gemm/test_grouped_gemm_bf8.cpp](test/ck_tile/grouped_gemm/test_grouped_gemm_bf8.cpp)
- [test/ck_tile/grouped_gemm/test_grouped_gemm_f8.cpp](test/ck_tile/grouped_gemm/test_grouped_gemm_f8.cpp)
- [test/ck_tile/grouped_gemm/test_grouped_gemm_ut_cases.inc](test/ck_tile/grouped_gemm/test_grouped_gemm_ut_cases.inc)
- [test/ck_tile/grouped_gemm/test_grouped_gemm_util.hpp](test/ck_tile/grouped_gemm/test_grouped_gemm_util.hpp)
- [test/ck_tile/grouped_gemm_multi_d/CMakeLists.txt](test/ck_tile/grouped_gemm_multi_d/CMakeLists.txt)
- [test/ck_tile/grouped_gemm_multi_d/test_grouped_gemm_multi_d.cpp](test/ck_tile/grouped_gemm_multi_d/test_grouped_gemm_multi_d.cpp)
- [test/ck_tile/grouped_gemm_multi_d/test_grouped_gemm_multi_d_ut_cases.inc](test/ck_tile/grouped_gemm_multi_d/test_grouped_gemm_multi_d_ut_cases.inc)
- [test/ck_tile/grouped_gemm_multi_d/test_grouped_gemm_multi_d_util.hpp](test/ck_tile/grouped_gemm_multi_d/test_grouped_gemm_multi_d_util.hpp)
- [test/ck_tile/grouped_gemm_preshuffle/CMakeLists.txt](test/ck_tile/grouped_gemm_preshuffle/CMakeLists.txt)
- [test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle.cpp](test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle.cpp)
- [test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle_prefill_cases.inc](test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle_prefill_cases.inc)
- [test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle_ut_cases.inc](test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle_ut_cases.inc)
- [test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle_util.hpp](test/ck_tile/grouped_gemm_preshuffle/test_grouped_gemm_preshuffle_util.hpp)
- [test/ck_tile/tdm/tdm_basic.cpp](test/ck_tile/tdm/tdm_basic.cpp)
- [test/ck_tile/warp_gemm/test_wmma_bf16_16x16x32_gfx1250.cpp](test/ck_tile/warp_gemm/test_wmma_bf16_16x16x32_gfx1250.cpp)
- [test/data_type/test_bhalf.cpp](test/data_type/test_bhalf.cpp)

</details>



This page provides an in-depth technical documentation of batched GEMM and grouped GEMM kernels in the Composable Kernel (CK) library, focusing on both legacy CK and `ck_tile` implementations. It covers multi-dimensional (multi-D) tensor fusion variants, preshuffle weight transformations, and kernel dispatch strategies, providing detailed descriptions of classes, data flow, and kernel execution patterns.

## Overview

The CK library supports executing multiple GEMM operations efficiently by bundling them into batched or grouped GEMM kernels. 

- **BatchedGemmKernel** executes multiple GEMMs of *identical* dimensions with fixed batch strides, suitable for uniform batched workloads.
- **GroupedGemmKernel** handles *heterogeneous* GEMM operations with *varying dimensions* (M, N, K) for each group, enabling workloads with variable matrix sizes such as Mixture-of-Experts (MoE) or dynamic batch inputs.

Both kernels leverage the `UniversalGemmKernel` infrastructure and provide optimized memory access, split-K parallelization, and fusion of post-processing operations.

This page explains the implementation details, data flow, key structures, and kernel launching mechanisms of batched and grouped GEMM kernels in `ck_tile`, including multi-D tensor fusion support and preshuffle weight optimizations.

Sources:  
[include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp:1-173](),  
[example/ck_tile/17_grouped_gemm/grouped_gemm.hpp:1-182](),  
[example/ck_tile/17_grouped_gemm/grouped_gemm.cpp:1-148](),  
[example/ck_tile/17_grouped_gemm/run_grouped_gemm_example.inc:1-147](),  
[test/ck_tile/batched_gemm/test_batched_gemm_ut_cases.inc:1-82](),  
[test/ck_tile/grouped_gemm/test_grouped_gemm_ut_cases.inc:1-110]()

---

## 1. Batched GEMM in `ck_tile`

Batched GEMM executes multiple identical GEMM operations differing only in data pointers and batch strides.

### 1.1. Implementation

The `BatchedGemmKernel` extends the base `UniversalGemmKernel` by adding a batch dimension to the kernel grid. The key data for batched GEMM is encapsulated in:

```cpp
struct BatchedGemmHostArgs : public UniversalGemmHostArgs<>
{
    index_t batch_stride_A;
    index_t batch_stride_B;
    index_t batch_stride_E;
    index_t batch_count;
};
```

- `batch_stride_*` specify the stride offset to access each batch's matrix in memory.
- `batch_count` defines total batches.

The kernel grid is 3D:  
- `gridDim.x` over spatial tiles (M, N)  
- `gridDim.y` over batches  
- `gridDim.z` over split-K partitions (`k_batch`).

Each thread block computes one tile of one batch for one split-K slice.

Inside the kernel, batch offsets are computed:

```cpp
index_t batch_offset_a = i_batch * kargs.batch_stride_A;
index_t batch_offset_b = i_batch * kargs.batch_stride_B;
index_t batch_offset_c = i_batch * kargs.batch_stride_E;
```

Then pointers are adjusted:

```cpp
const void* a_ptr = as_ptr[0] + batch_offset_a + splitk_offset.as_k_split_offset[0];
const void* b_ptr = bs_ptr[0] + batch_offset_b + splitk_offset.bs_k_split_offset[0];
void* c_ptr       = kargs.e_ptr + batch_offset_c;
```

The kernel then calls `UniversalGemmKernel::RunGemm()` with these pointers to perform the GEMM computation.

### 1.2. Grid and Launch

Kernel launch configuration uses batch count to compute grid size:

```cpp
static auto GridSize(index_t M, index_t N, index_t k_batch, index_t batch_count) -> dim3;
```

An example launch snippet:

```cpp
const dim3 grids  = Kernel::GridSize(M, N, k_batch, batch_count);
const dim3 blocks = Kernel::BlockSize();

launch_kernel(s, make_kernel<kBlockPerCu>(Kernel{}, grids, blocks, 0, kargs));
```

### 1.3. Split-K Parallelization

Split-K parallelism partitions the K dimension into `k_batch` slices, each computed by independent thread blocks, with per-slice pointer offsets to partial data. The final epilogue uses atomic adds to reduce partial results.

Sources:  
[test/ck_tile/batched_gemm/test_batched_gemm_ut_cases.inc:24-82]()

---

## 2. Grouped GEMM in `ck_tile`

Grouped GEMM supports executing multiple GEMM problems with independently specified shapes and pointers.

### 2.1. Data Structures

The main data structure representing a grouped GEMM problem for kernel launch is `GroupedGemmHostArgs`, templated by the number of D tensors for multi-D fusion support:

```cpp
template <index_t NumDTensor = 0>
struct GroupedGemmHostArgs
{
    const void* a_ptr;
    const void* b_ptr;
    std::array<const void*, NumDTensor> ds_ptr; // Optional extra tensors for epilogue fusion
    void* e_ptr; // Output pointer

    index_t M, N, K;
    index_t stride_A, stride_B;
    std::array<index_t, NumDTensor> stride_Ds;
    index_t stride_E;
    index_t k_batch;  // For split-K support
};
```

On the device side, the corresponding kernel argument is `GemmTransKernelArg`, which packs `UniversalGemmKernelArgs` and defines the block index range owned by this group's kernel tiles:

```cpp
template <index_t NumDTensor = 0>
struct GemmTransKernelArg
{
    UniversalGemmKernelArgs<1,1,NumDTensor> group_karg;
    index_t block_start;
    index_t block_end;
};
```

This layout enables effectively mapping thread blocks to the varying workload tiles.

### 2.2. Kernel Operation Modes

Grouped GEMM kernels can operate in two main execution modes:

| Execution Mode    | Description                                                                                                                                      |
|-------------------|--------------------------------------------------------------------------------------------------------------------------------------------------|
| **Non-Persistent** | Grid size equals the total number of tiles accumulated over all groups. Each block computes one tile. Uses binary search to map block to group.|
| **Persistent**     | Fixed grid size sized for full GPU occupancy. Each block loops through groups and tiles assigned dynamically, improving load balance on irregular workloads.|

### 2.3. Non-Persistent Grouped GEMM Kernel Flow

The kernel launch process involves building a vector of `GroupedGemmHostArgs` representing each GEMM problem. Using `GroupedGemmKernel::MakeKargs()`, these are converted into `GemmTransKernelArg` objects annotated with block start-end indices.

The kernel on each thread block:

1. Reads `block_id = get_block_1d_id()`.
2. Uses binary search on the `GemmTransKernelArg` array (stored in device constant memory) to find which group owns this block (block is in `[block_start, block_end)`).
3. Calculates local tile indices relative to the assigned group's grid.
4. Calls the group's GEMM pipeline with the selected tile to perform the partial GEMM computation.

```mermaid
graph TD
    HostArgs["vector<GroupedGemmHostArgs>"] --> MakeKargs["MakeKargs()"]
    MakeKargs --> KargsVec["vector<GemmTransKernelArg> with block ranges"]
    KargsVec --> CopyToDevice["Copy to device constant mem workspace"]
    CopyToDevice --> Kernel["GroupedGemmKernel::operator()"]
    Kernel --> get_block_1d_id["block_id = get_block_1d_id()"]
    get_block_1d_id --> FindGroup["FindGroupId(gemm_desc_ptr, block_id, group_count) (binary search)"]
    FindGroup --> GetKargs["kargs = gemm_desc_ptr[group_id]"]
    GetKargs --> CalcLocalIdx["local_idx = block_id - block_start"]
    CalcLocalIdx --> CalcTileIdx["OffsetTile1DPartitioner::GetOffsetedTileIndex(local_idx % grid_size_2d)"]
    CalcTileIdx --> RunGEMM["RunGemm(group_karg, tile_2d_idx, local_idx / grid_size_2d)"]
```

### 2.4. Persistent Grouped GEMM Kernel Flow

In persistent mode, the kernel launches with a fixed number of blocks sized for saturation and avoids one-block-per-tile launch overhead. Each block loops through all groups, iterating over tiles per group, executing `RunGemm` calls as appropriate. A local synchronization (`block_sync_lds`) ensures correctness across iterations:

```mermaid
graph TD
    Start["operator() persistent mode"] --> Init["block_id = get_block_1d_id(); grid_size = get_grid_size()"]
    Init --> OuterLoop["for group_id in [0..group_count)"]
    OuterLoop --> LoadKargs["Load group_karg, k_batch"]
    LoadKargs --> UpdateCum["Update cum_grid_size with group's grid size"]
    UpdateCum --> Check["if block_id < cum_grid_size"]
    Check -->|No| NextGroup["continue"]
    Check -->|Yes| ProcessTile["local_idx = block_id - block_start; tile_idx = local_idx % grid_size_2d"]
    ProcessTile --> Run["RunGemm(group_karg, tile_idx, local_idx / grid_size_2d)"]
    Run --> Sync["block_sync_lds()"]
    Sync --> Advance["block_id += grid_size"]
    Advance --> Check
```

This approach dynamically schedules variable-sized workload groups onto a persistent worker grid.

### 2.5. Dynamic Pipeline Selection

The persistent kernel dynamically selects the suitable GEMM pipeline based on each group's K dimension and iteration count (`num_loop`) for split-K:

```cpp
const index_t num_loop = TilePartitioner::GetLoopNum(splitted_k);
const auto& c_block_tile =
    GemmPipeline{}.template operator()(a_block_window, b_block_window, num_loop, smem_ptr_0);
```

Epilogue writes use atomic-add if split-K > 1; otherwise, they perform a set operation to finalize output.

Sources:  
[include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp:31-173](),  
[example/ck_tile/17_grouped_gemm/grouped_gemm.cpp:19-148](),  
[test/ck_tile/grouped_gemm/test_grouped_gemm_ut_cases.inc:6-110]()

---

## 3. Multi-D Tensor Fusion Support

The `GroupedGemmKernel` supports fusion of multiple elementwise post-ops acting on multiple side input tensors `D_i`:

\[
E = \text{CDEElementWise}(C, D_0, D_1, \ldots)
\quad \text{where} \quad C = A \times B
\]

This is useful for implementing fused scaling, bias, or nonlinearities without extra memory traffic.

- Extra tensors `ds_ptr` and strides `stride_Ds` are passed in `GroupedGemmHostArgs`.
- The epilogue functor `CDEElementWise` (e.g., MultiplyMultiply or Bilinear) combines `C` and `D_i` tensors elementwise.
- This multi-D fusion supports arbitrary numbers of additional tensors and is derived at compile time with the `NumDTensor` template parameter.

This efficient fusion reduces data movement by applying elementwise post-ops immediately after GEMM computation inside the kernel.

Sources:  
[include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp:31-83]()

---

## 4. Weight Preshuffle Variants

Weight preshuffling reorganizes the **B** matrix data to optimize coalesced, register-level access patterns in GEMM kernels.

### 4.1. Motivation

Standard GEMM loads B tiles through LDS, often facing bank conflicts or less optimal reuse. Preshuffle pipelines reorder B in memory, so the kernel loads B directly into registers with optimal stride, saving LDS bandwidth.

### 4.2. Implementation

- Two `GemmConfig` variants support preshuffle:

  - `GemmConfigPreshuffleDecode`: small M tile, long N tile
  - `GemmConfigPreshufflePrefill`: larger M tile

- Entry function `shuffle_b<GemmConfig>(b_k_n)` or `shuffle_b_permuteN<GemmConfig>(b_k_n)` transforms B into tile-blocked layout with dimension permutations to enable warp access.

- After preshuffling, B is stored in a custom layout (potentially with packed types like `pk_int4_t`) directly usable by kernels with `WeightPreshufflePipelineAGmemBGmemCRegV2` pipeline.

### 4.3. Pipeline Characteristics

- Bypasses LDS for the B matrix; multiple threads in a wavefront cooperatively load registers in broadcast pattern.
- Requires pre-processing on CPU or a separate kernel.
- Currently supports only layouts: A RowMajor, B ColumnMajor → C RowMajor.
- Kernel detects and uses preshuffled B format automatically based on config.

Sources:  
[example/ck_tile/17_grouped_gemm/grouped_gemm.hpp:138-182](),  
[example/ck_tile/17_grouped_gemm/grouped_gemm.cpp:19-148]()

---

## 5. Workspace and Kernel Invocation

Grouped GEMM requires a device workspace array for kernel arguments.

### 5.1. Workspace Size Computation

```cpp
static auto GetWorkSpaceSize(const std::vector<GroupedGemmHostArgs<>>& gemm_descs) -> std::size_t {
    return gemm_descs.size() * sizeof(GemmTransKernelArg<NumDTensor>);
}

static auto GetWorkSpaceSize(index_t group_count) -> std::size_t {
    return group_count * sizeof(GemmTransKernelArg<NumDTensor>);
}
```

### 5.2. Launch Flow

- Host: construct `std::vector<GroupedGemmHostArgs<>>` describing each group.
- Call `GroupedGemmKernel::MakeKargs(gemm_descs)` producing `std::vector<GemmTransKernelArg<>>`.
- Copy the kernel args to device memory with `hipMemcpyWithStream` into workspace buffer (`__constant__` address space pointer).
- Launch the kernel passing device pointer and group count.

Example launch:

```cpp
auto kargs = Kernel::MakeKargs(gemm_descs);
HIP_CHECK_ERROR(hipMemcpyWithStream(workspace_ptr, kargs.data(), workspace_size, hipMemcpyHostToDevice, stream));
launch_kernel(stream,
              make_kernel<kBlockPerCu>(
                  Kernel{}, grids, blocks, 0,
                  cast_pointer_to_constant_address_space(workspace_ptr),
                  gemm_descs.size()));
```

Sources:  
[include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp:166-173](),  
[example/ck_tile/17_grouped_gemm/grouped_gemm.cpp:30-113](),  
[example/ck_tile/17_grouped_gemm/run_grouped_gemm_example.inc:33-147]()

---

## 6. Summary Diagram: Natural Language to Kernel Entities

This diagram maps the generic "natural language" concepts of batched and grouped GEMM to their corresponding code entities and data structures in the CK library.

```mermaid
graph TD
    NL_Problem["Natural Language Space:<br/>Multiple GEMM Problems"] --> CK_BatchedGemm["CK Batched GEMM Kernel"]
    NL_Problem --> CK_GroupedGemm["CK Grouped GEMM Kernel"]

    CK_BatchedGemm --> BK_HostArg["BatchedGemmHostArgs (batch_count, strides)"]
    BK_HostArg --> BK_KernelArgs["BatchedGemmKernelArgs (extends UniversalGemmKernelArgs)"]
    BK_KernelArgs --> BK_Kernel["BatchedGemmKernel::operator()"]

    CK_GroupedGemm --> GK_HostArg["GroupedGemmHostArgs (per group config)"]
    GK_HostArg --> GK_KernelArgs["GemmTransKernelArg (kernel args + block range)"]
    GK_KernelArgs --> GK_Kernel["GroupedGemmKernel::operator()"]

    BK_Kernel -->*Exec*"Launch batched kernel"
    GK_Kernel -->*Exec*"Launch grouped kernel (persistent or non-persistent)"

    CK_GroupedGemm --> MultiD_Fusion["Multi-D tensor fusion<br/>(D tensors & elementwise ops)"]
    CK_GroupedGemm --> Preshuffle["Weight preshuffle variant<br/>(preshuffled B matrix)"]
```

---

## 7. Additional Notes

- Legacy CK also implements grouped GEMM via separate device ops and kernels under `include/ck/tensor_operation/gpu/device/...`.
- Batched GEMM supports only uniform matrix dimensions; grouped GEMM generalizes mixed-size problems.
- Split-K parallelization is supported in both batched and grouped variants.
- Persistent kernels improve GPU utilization when group tile counts vary widely.
- The library provides extensive examples under `example/ck_tile/17_grouped_gemm` demonstrating usage, including multi-D fusion and preshuffle variants.

---

## References

- Batched GEMM kernel implementation: [include/ck_tile/ops/gemm/kernel/batched_gemm_kernel.hpp:1-237]()
- Grouped GEMM kernel and arguments: [include/ck_tile/ops/gemm/kernel/grouped_gemm_kernel.hpp:1-173, 166-173](),
- Usage examples with `grouped_gemm` API: [example/ck_tile/17_grouped_gemm/grouped_gemm.cpp:19-148](), [example/ck_tile/17_grouped_gemm/run_grouped_gemm_example.inc:33-147]()
- Batched GEMM UT cases: [test/ck_tile/batched_gemm/test_batched_gemm_ut_cases.inc:24-82]()
- Grouped GEMM UT cases: [test/ck_tile/grouped_gemm/test_grouped_gemm_ut_cases.inc:6-110]()
- Gemm configurations and pipelines: [example/ck_tile/17_grouped_gemm/grouped_gemm.hpp:14-182]()

---

This concludes the detailed documentation of batched GEMM and grouped GEMM implementations, their design distinctions, data flow, kernel argument structures, launch configuration, and advanced features such as multi-D fusion and weight preshuffle in the Composable Kernel library.

---

