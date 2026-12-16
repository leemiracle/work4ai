<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/composable_kernel · extra page Stream-K and Split-K GEMM · fetched 2026-11-17 -->

# 4.1.7 Stream-K and Split-K GEMM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/35_splitK_gemm/CMakeLists.txt](example/35_splitK_gemm/CMakeLists.txt)
- [example/35_splitK_gemm/splitK_gemm_xdl_fp16_fp8.cpp](example/35_splitK_gemm/splitK_gemm_xdl_fp16_fp8.cpp)
- [example/ck_tile/03_gemm/gemm_splitk_two_stage_reduce.cpp](example/ck_tile/03_gemm/gemm_splitk_two_stage_reduce.cpp)
- [example/ck_tile/05_reduce/reduce.cpp](example/ck_tile/05_reduce/reduce.cpp)
- [example/ck_tile/06_permute/CMakeLists.txt](example/ck_tile/06_permute/CMakeLists.txt)
- [example/ck_tile/10_rmsnorm2d/script/perf_test.sh](example/ck_tile/10_rmsnorm2d/script/perf_test.sh)
- [example/ck_tile/16_batched_gemm/CMakeLists.txt](example/ck_tile/16_batched_gemm/CMakeLists.txt)
- [example/ck_tile/16_batched_gemm/README.md](example/ck_tile/16_batched_gemm/README.md)
- [example/ck_tile/19_gemm_multi_d/CMakeLists.txt](example/ck_tile/19_gemm_multi_d/CMakeLists.txt)
- [example/ck_tile/20_grouped_convolution/conv_configs.hpp](example/ck_tile/20_grouped_convolution/conv_configs.hpp)
- [example/ck_tile/22_gemm_multi_abd/CMakeLists.txt](example/ck_tile/22_gemm_multi_abd/CMakeLists.txt)
- [example/ck_tile/40_streamk_gemm/CMakeLists.txt](example/ck_tile/40_streamk_gemm/CMakeLists.txt)
- [example/ck_tile/41_batched_contraction/CMakeLists.txt](example/ck_tile/41_batched_contraction/CMakeLists.txt)
- [include/ck/tensor_operation/gpu/device/device_gemm_splitk.hpp](include/ck/tensor_operation/gpu/device/device_gemm_splitk.hpp)
- [include/ck_tile/core/arch/amd_buffer_coherence.hpp](include/ck_tile/core/arch/amd_buffer_coherence.hpp)
- [include/ck_tile/core/utility/reduce_operator.hpp](include/ck_tile/core/utility/reduce_operator.hpp)
- [include/ck_tile/host/reference/reference_reduce.hpp](include/ck_tile/host/reference/reference_reduce.hpp)
- [include/ck_tile/ops/common/streamk_common.hpp](include/ck_tile/ops/common/streamk_common.hpp)
- [include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_coherency.hpp](include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_coherency.hpp)
- [include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_kernel.hpp](include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_kernel.hpp)
- [include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner.hpp](include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner.hpp)
- [include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner_impl.hpp](include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner_impl.hpp)
- [include/ck_tile/ops/reduce.hpp](include/ck_tile/ops/reduce.hpp)
- [include/ck_tile/ops/reduce/block/block_reduce2d.hpp](include/ck_tile/ops/reduce/block/block_reduce2d.hpp)
- [include/ck_tile/ops/reduce/kernel/reduce2d_kernel.hpp](include/ck_tile/ops/reduce/kernel/reduce2d_kernel.hpp)
- [include/ck_tile/ops/reduce/pipeline/reduce2d_default_policy.hpp](include/ck_tile/ops/reduce/pipeline/reduce2d_default_policy.hpp)
- [include/ck_tile/ops/reduce/pipeline/reduce2d_problem.hpp](include/ck_tile/ops/reduce/pipeline/reduce2d_problem.hpp)
- [include/ck_tile/ops/reduce/pipeline/reduce2d_shape.hpp](include/ck_tile/ops/reduce/pipeline/reduce2d_shape.hpp)
- [include/ck_tile/ops/rmsnorm2d/pipeline/rmsnorm2d_fwd_pipeline_default_policy.hpp](include/ck_tile/ops/rmsnorm2d/pipeline/rmsnorm2d_fwd_pipeline_default_policy.hpp)
- [include/ck_tile/ops/rmsnorm2d/pipeline/rmsnorm2d_fwd_pipeline_model_sensitive_pass.hpp](include/ck_tile/ops/rmsnorm2d/pipeline/rmsnorm2d_fwd_pipeline_model_sensitive_pass.hpp)
- [library/include/ck/library/tensor_operation_instance/gpu/gemm_splitk.hpp](library/include/ck/library/tensor_operation_instance/gpu/gemm_splitk.hpp)
- [library/src/tensor_operation_instance/gpu/gemm_splitk/CMakeLists.txt](library/src/tensor_operation_instance/gpu/gemm_splitk/CMakeLists.txt)
- [library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_km_kn_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_km_kn_mn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_km_nk_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_km_nk_mn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_mk_kn_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_mk_kn_mn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_mk_nk_mn_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_f16_f16_comp_fp8_mk_nk_mn_instance.cpp)
- [library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_fp8_f16_mk_nk_mn_kpb128_instance.cpp](library/src/tensor_operation_instance/gpu/gemm_splitk/device_gemm_xdl_splitk_f16_fp8_f16_mk_nk_mn_kpb128_instance.cpp)
- [profiler/include/profiler/profile_gemm_splitk_impl.hpp](profiler/include/profiler/profile_gemm_splitk_impl.hpp)
- [profiler/src/profile_gemm_splitk.cpp](profiler/src/profile_gemm_splitk.cpp)
- [test/ck_tile/README.md](test/ck_tile/README.md)
- [test/ck_tile/gemm_streamk/CMakeLists.txt](test/ck_tile/gemm_streamk/CMakeLists.txt)
- [test/ck_tile/gemm_streamk/generate_test_files.py](test/ck_tile/gemm_streamk/generate_test_files.py)
- [test/ck_tile/gemm_streamk/test_gemm_streamk_types.hpp](test/ck_tile/gemm_streamk/test_gemm_streamk_types.hpp)
- [test/ck_tile/gemm_streamk/test_gemm_streamk_util.cpp](test/ck_tile/gemm_streamk/test_gemm_streamk_util.cpp)
- [test/ck_tile/gemm_streamk/test_gemm_streamk_util.hpp](test/ck_tile/gemm_streamk/test_gemm_streamk_util.hpp)
- [test/ck_tile/gemm_streamk/test_gemm_streamk_wmma_base.hpp](test/ck_tile/gemm_streamk/test_gemm_streamk_wmma_base.hpp)
- [test/ck_tile/gemm_streamk/test_generate_test_files.py](test/ck_tile/gemm_streamk/test_generate_test_files.py)
- [test/ck_tile/gemm_streamk/test_streamk_tile_partitioner.cpp](test/ck_tile/gemm_streamk/test_streamk_tile_partitioner.cpp)
- [test/ck_tile/gemm_streamk/test_streamk_tile_partitioner_common.hpp](test/ck_tile/gemm_streamk/test_streamk_tile_partitioner_common.hpp)
- [test/ck_tile/reduce/CMakeLists.txt](test/ck_tile/reduce/CMakeLists.txt)
- [test/ck_tile/reduce/test_reduce2d.cpp](test/ck_tile/reduce/test_reduce2d.cpp)

</details>



This section documents the **Stream-K tile partitioners**, explicit **coherency handling**, and **split-K plus two-stage reduction GEMM strategies** implemented in the ROCm composable kernel (CK) library. It covers the design and implementation within the `ck_tile` framework to enable scalable, high-throughput general matrix multiplication (GEMM) on AMD GPUs by partitioning tiles along the reduction dimension and performing efficient partial result reduction.

---

## Overview

- **Stream-K GEMM** partitions the reduction dimension `K` across multiple thread blocks (workgroups), allowing finer-grained parallelism beyond 2D tiling.
- **Split-K GEMM** partitions the K dimension into independent splits; each produces partial results that are reduced in a two-stage workflow.
- Proper **coherency handling** with explicit memory synchronization primitives ensures safe accumulation of partial results.
- The library provides configurable tile partitioners, kernel argument structures, coherence signaling primitives, and supports multiple reduction strategies (atomic, linear, tree).
- A two-stage split-K implementation uses workspace buffers for partial sums, followed by a dedicated reduction kernel.

---

## 1. Stream-K Tile Partitioner

### Purpose

The Stream-K tile partitioner divides the GEMM workload along the `K` dimension into *Stream-K tiles* to assign blocks of computation over many thread blocks. This streaming partitioning enables simultaneous partial computations across K slices, improving GPU utilization and memory bandwidth efficiency.

### Implementation

The key class template is `StreamKTilePartitionerBase<BlockGemmShapeType, ReductionStrategyType>` which encapsulates:

- The GEMM matrix sizes `(M, N, K)` and `max_active_wgs` (maximum number of active workgroups).
- Precomputed parameters:
  - Number of Stream-K tiles (`sk_tiles_`) covering the `M x N` space.
  - Number of Stream-K CTAs/workgroups (`sk_ctas_`).
  - Iteration counts per tile and per CTA.
  - Number of distributed partition tiles (DP tiles).
- Methods to:
  - Get workspace size needed for partial accumulations and coherency flags.
  - Compute local iterator indices for loops within tiles.
  - Calculate tile and iteration boundaries for work assignment.
  - Compute tile indices `(im, in)` into `M` and `N` macro-tiles.
  - Map tiles to workspace and flag buffers.

The partitioner decides whether to split `K` dimension or execute fully with distributed partitioning along `M`, `N` (DP only) depending on problem size and target concurrency.

### Key Member Functions

- `get_partials_buffer_size(acc_element_bytes)`: Returns buffer bytes needed for partial accumulation results.
- `get_flags_buffer_size()`: Returns size of flags buffer (with 256-byte alignment).
- `get_workspace_size(acc_element_bytes)`: Returns total workspace bytes needed (partials + flags).
- `get_start_iter(cta_idx)`: Returns starting iteration index into `K` slices for a given CTA index.
- `get_iter_boundaries(iter, iter_end, cta_idx)`: Sets iteration start/end bounds for a CTA.
- `get_tile_index(iter)`: Returns tile index covering the global iteration.
- `get_output_tile_index(tile_idx)`: Returns `(im, in)` tuple corresponding to spatial tile coordinates.

### Data Flow Diagram for Tile Partitioner

```mermaid
flowchart TD
    A["Initialize StreamKTilePartitioner with (M, N, K, max_active_wgs)"]
    A --> B["Compute number of Stream-K tiles (sk_tiles) and workgroups (sk_ctas)"]
    B --> C["Calculate iterations per tile and per CTA"]
    C --> D["Determine tile indices and iteration boundaries for each CTA"]
    D --> E["Map workgroups to sub-tiles for partial GEMM computation"]
    E --> F["Calculate workspace and flag buffer sizes for coherency and partials"]
    F --> G["Expose offsets and indices to GEMM kernel launch arguments"]
```

**Sources:**  
- `test/ck_tile/gemm_streamk/test_streamk_tile_partitioner.cpp:7-166`  
- `include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner.hpp:9-162`  
- `include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner_impl.hpp:9-165`  

---

## 2. Stream-K Coherency Handling

### Overview

Due to concurrent partial result writes by multiple CTAs (workgroups), explicit memory coherency and synchronization are required to avoid stale data or race conditions between partial sum accumulation phases.

### Implementation Details

- Uses a dedicated **flags buffer** in workspace memory where each CTA writes a flag (value `1`) after it completes storing its partial result.
- The partial result buffer and flag buffer updates use architecture-specific assembly instructions with **cache bypass (GLC)** semantics for data visibility.

Key functions:

- `SignalStorePartialDone(kargs, cta_idx)`:
  - Called by CTA after completing its partial sum store.
  - Atomically sets flag at `flags_ptr[cta_idx] = 1` with global cache coherency.
- `WaitStorePartialDone(kargs, cta_idx)`:
  - Looping wait on `flags_ptr[cta_idx]` until the flag is observed as `1`.
  - Guarantees the dependent CTA reads valid, committed partial data.

### Architecture-Specific Details

- On AMD GFX9 (gfx90a family) to gfx11:
  - Use `s_store_dword` and `s_load_dword` with `glc` modifier in inline asm.
  - Requires uniform SGPR wave address (lane 0) read.
- On newer GFX12 and gfx11-family:
  - Uses `__builtin_amdgcn_raw_buffer_store_b32` and buffer resource descriptors.
  - Includes `BUFFER_COHERENCE` flags for memory barrier semantics.

### Coherency Signaling Usage Flow

```mermaid
sequenceDiagram
    participant CTA as Workgroup (CTA)
    participant Flags as Flags Buffer in Workspace
    participant Workspace as Partial Results Workspace

    CTA->>Workspace: Write partial output data
    CTA->>Flags: SignalStorePartialDone(cta_idx)
    Note right of Flags: Set flag = 1 with cache coherency (GLC)
    OtherCTA->>Flags: WaitStorePartialDone(cta_idx) loops until flag == 1
    Flags-->>OtherCTA: Flag observed ready
    OtherCTA->>Workspace: Read partial output for reduction/accumulation
```

This mechanism synchronizes multi-thread block partial writes and dependent reads safely.

**Sources:**  
- `include/ck_tile/ops/common/streamk_common.hpp:7-140`  

---

## 3. Split-K and Two-Stage Reduction GEMM

### Purpose

Split-K partitions the reduction dimension `K` into multiple independent splits, each producing a partial result matrix (of size `M x N`). These partial results are then combined in a separate reduction step, enabling improved parallelism and resource utilization for large GEMM problems.

The **two-stage split-K approach**:

- **Stage 1:** GEMM kernels compute partial outputs into separate slices of a workspace buffer.
- **Stage 2:** A dedicated reduction kernel sums these partial outputs to produce the final result.

---

### Implementation Details

#### 3.1 Split-K Tile Partitioner

- Defined as `GemmSplitKTilePartitioner` template extending `GemmSpatiallyLocalTilePartitioner`.
- Overrides method `GetOutputOffset(kargs, k_id)` to compute workspace storage offsets per K-split:
  
  ```cpp
  return (kargs.k_batch > 1) ? (k_id * kargs.M * kargs.N) : 0;
  ```
  
- The offset points to the `[M * N]` tile in workspace for the given K ID, enabling non-overlapping partial writes.

#### 3.2 Extended Host Arguments for Split-K

- `GemmSplitKHostArgs` extends `GemmHostArgs` by adding:
  - `final_output_ptr` pointing to the real output buffer.
  - `final_stride_E` for the final output memory strides.
- The inherited `e_ptr` points to the workspace buffer storing partial results.

#### 3.3 GEMM Split-K Stage 1 Kernel

- Runs GEMM splits independently writing partial sums to their workspace slices.
- Uses `GemmSplitKTilePartitioner` for correct output address computation.
- Manages stride and buffer offsets across partial results.

#### 3.4 GEMM Split-K Stage 2 Reduction Kernel (Two-Stage Reduction)

- A separate kernel that reduces all K-split partial results in workspace to final output.
- Can leverage hierarchical tree-based reduction or linear reduction strategies for efficient accumulation.
- Writes reduced final matrix to `final_output_ptr` with correct stride.

---

### Data Flow Diagram for Split-K Two-Stage GEMM

```mermaid
flowchart TD
    A["Input matrices A and B"]
    A --> B["Stage 1: Multiple GEMM kernels (k_batch splits)"]
    B -->|write partial results| C["Workspace buffer: partial results with shape [k_batch, M, N]"]
    C --> D["Stage 2: Reduction kernel"]
    D -->|sum partials| E["Final output matrix C"]
```

- The workspace is dimensioned by the number of K splits, storing partial `[M x N]` results.
- Stage 2 reduces along `k_batch` dimension to finalize output.

---

### Example Code Outline (From `gemm_splitk_two_stage_reduce.cpp`)

```cpp
template <typename BlockGemmShapeType, ck_tile::index_t GroupNum, ck_tile::index_t M01>
struct GemmSplitKTilePartitioner : public ck_tile::GemmSpatiallyLocalTilePartitioner<BlockGemmShapeType, GroupNum, M01>
{
    template <typename KernelArgs>
    CK_TILE_HOST_DEVICE static ck_tile::index_t GetOutputOffset(const KernelArgs& kargs, ck_tile::index_t k_id) noexcept
    {
        return (kargs.k_batch > 1) ? (k_id * kargs.M * kargs.N) : 0;
    }
};

struct GemmSplitKHostArgs : public ck_tile::GemmHostArgs
{
    void* final_output_ptr;          // Pointer to final output tensor
    ck_tile::index_t final_stride_E; // Stride of final output tensor

    // Constructor supports initialization with workspace and final output pointers
};

template <typename GemmConfig, /* ... */, bool Persistent, typename CDEElementWise>
float gemm_stage1(const GemmSplitKHostArgs& args, const ck_tile::stream_config& s)
{
    // Setup and launch split-K GEMM kernels that output to workspace
}
```

---

### Two-Stage GEMM Execution Summary

| Step              | Description                                                      | Key Types/Functions               |
|-------------------|------------------------------------------------------------------|---------------------------------|
| Stage 1 GEMM      | Independently run GEMM kernels on K-slices, write partial results to workspace | `GemmSplitKTilePartitioner`, `gemm_stage1()`      |
| Workspace         | Stores partial [M x N] matrices for each K-split                | Workspace memory with shape `[k_batch, M, N]` |
| Stage 2 Reduction | Aggregates partial results into final output tensor              | Dedicated reduction kernel (not fully shown)      |
| Final Output      | The final combined result matrix                                 | `final_output_ptr`               |

---

## 4. Stream-K Kernel Class Overview

The `StreamKKernel` class template encapsulates the Stream-K GEMM implementation by combining:

- A tile partitioner to distribute workgroups over tiles and K partitions.
- A GEMM pipeline implementing block-level matrix multiply.
- An epilogue pipeline for post-processing (e.g., bias, activation).
- Device kernel operators for persistent/non-persistent execution.
- Internal coherency handling via signaling functions.

### Highlights

- Based on `UniversalGemmKernel` for generalized GEMM operations.
- Supports persistent and non-persistent kernel dispatch depending on tile partition.
- Defines structured host and device kernel argument types capturing all dimension, stride, and workspace info.
- Performs core GEMM computation via `BaseGemm()` and loops over Stream-K tiles with `StreamKGemm()`.
- Incorporates explicit cache coherency signaling.

### Key Components and Types

| Component                  | Description                                            |
|----------------------------|-------------------------------------------------------|
| `StreamKHostArgs`          | Host-side argument struct defining M, N, K, strides   |
| `TilePartitioner`          | Object managing tile-to-CTA mapping and iteration info  |
| `GemmPipeline`             | Block-level GEMM computation pipeline (e.g., XDL ops) |
| `EpiloguePipeline`         | Output post-processing pipeline                        |
| `SignalStorePartialDone`   | Function to signal completion of partial sums          |
| `WaitStorePartialDone`     | Function to wait for partial sum readiness             |

---

### Natural Language to Code Entity Mapping for Stream-K GEMM

```mermaid
graph LR
    A["Stream-K GEMM"] --> B["class StreamKKernel<TilePartitioner_, GemmPipeline_, EpiloguePipeline_>"]
    B --> C["inherits UniversalGemmKernel base class"]
    B --> D["StreamKHostArgs (host-side GEMM arguments)"]
    B --> E["TilePartitioner (tile_partitioner member)"]
    B --> F["GemmPipeline (block GEMM shape and pipeline)"]
    B --> G["EpiloguePipeline (post-processing)"]
    B --> H["SignalStorePartialDone / WaitStorePartialDone (from streamk_gemm_coherency.hpp)"]
    D --> I["Defines matrix sizes M, N, K, and memory strides"]
    E --> J["Handles tile indices, iteration boundaries, workspace sizes"]
    H --> K["Guarantees memory coherency among concurrent CTAs"]
```

**Sources:**  
- `include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_kernel.hpp:14-165`  
- `include/ck_tile/ops/common/streamk_common.hpp:7-140`  

---

## 5. Instance Generation and Configuration

The CK build system includes Python scripts and CMake rules that automatically generate and build Stream-K GEMM kernel instances and tests across target architectures, data types, and pipeline configurations.

### Highlights

- Python script `gemm_streamk_instance_builder.py`:
  - Parses JSON configs describing tile sizes, strategies, pipeline options.
  - Emits `.hpp` source files defining baked kernel templates optimized for various data types and hardware.
  - Supports filtering and sampling for manageable build sizes.
- CMake system (`test/ck_tile/gemm_streamk/CMakeLists.txt`):
  - Detects supported GPU architectures (e.g., gfx90a, gfx11, gfx12).
  - Controls variant generation (e.g., WMMA support for gfx11/gfx12).
  - Automates test executable generation covering streaming strategies, reduction modes, and pipeline smoke/regression tests.
- Enables rapid prototyping and validation on appropriate AMD GPU targets.

---

### Build-Time Code Generation Pipeline

```mermaid
flowchart LR
    P[gemm_streamk_instance_builder.py (Python)] --> G[Generates Stream-K .hpp Kernel Instances]
    G --> C[Build and Link C++ Test/Benchmark Executables]
    C --> R[Run on Target AMD GPU Architectures]
    P --> J[Input JSON Configuration Files]
    P --> F[Apply Sampling, Filtering, Validation]
    J --> F
    F --> G
```

**Sources:**  
- `test/ck_tile/gemm_streamk/CMakeLists.txt:1-146`  
- `tile_engine/ops/gemm_streamk/gemm_streamk_instance_builder.py:1-214`  

---

## 6. Example Usage in CK Tile

Example invocations of Stream-K and Split-K GEMM in `ck_tile` typically use high-level host wrappers that forward appropriate arguments:

- Host passes `StreamKHostArgs` or `GemmSplitKHostArgs` describing problem sizes, pointers, and workspace.
- Kernel launch configures Stream-K tile partitioning, workspace allocations, and scheduling policies.
- Reduction strategy (atomic, linear, tree) selected to balance performance and synchronization overhead.

---

### Partial API Sketch (from example includes)

```cpp
// Run GEMM with Stream-K or Split-K reduction strategies
auto avg_time = gemm<GemmConfig,
                    ADataType,
                    BDataType,
                    DsDataType,
                    AccDataType,
                    CType,
                    ALayout,
                    BLayout,
                    DsLayout,
                    CLayout,
                    ElementwiseOp,
                    ReductionStrategy>(host_args, stream_config);
```

The `gemm()` function internally manages workspace allocation, coherent signaling, multi-CTA loop execution, and post-processing using the tile partitioners and kernel pipelines described above.

**Sources:**  
- `example/ck_tile/40_streamk_gemm/run_gemm_example.inc:1-146`  
- `example/ck_tile/03_gemm/gemm_splitk_two_stage_reduce.cpp:1-160`  

---

# Summary

This page covered the detailed design and implementation of **Stream-K and Split-K GEMM** within the ROCm Composable Kernel (`ck_tile`) library:

- Stream-K partitions the K dimension among multiple CTAs, requiring sophisticated tile partitioning, workspace management, and explicit cache coherency signaling.
- Coherency is implemented with platform-specific atomic store/load with cache bypass, flag buffers, and polling wait loops.
- Split-K divides K into independent segments with partial results stored in a workspace, followed by a two-stage reduction to sum partials into a final result.
- The `StreamKKernel` class and split-K partitioners enable flexible, configurable kernel execution strategies for varied problem sizes and hardware.
- Builds and testing are automated via Python codegen and CMake integration supporting multiple AMD GPU targets and data types.

Together, these implementations provide highly scalable, efficient GEMM capabilities for large matrix multiplication workloads on AMD GPU architectures.

---

# Sources

- `include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_kernel.hpp:1-165`  
- `include/ck_tile/ops/common/streamk_common.hpp:1-140`  
- `test/ck_tile/gemm_streamk/test_streamk_tile_partitioner.cpp:1-166`  
- `include/ck_tile/ops/gemm/kernel/streamk_gemm/streamk_gemm_tile_partitioner_impl.hpp:9-165`  
- `test/ck_tile/gemm_streamk/test_streamk_tile_partitioner_common.hpp:1-196`  
- `example/ck_tile/03_gemm/gemm_splitk_two_stage_reduce.cpp:1-160`  
- `test/ck_tile/gemm_streamk/CMakeLists.txt:1-146`  
- `tile_engine/ops/gemm_streamk/gemm_streamk_instance_builder.py:1-214`  
- `example/ck_tile/40_streamk_gemm/run_gemm_example.inc:1-146`

---

