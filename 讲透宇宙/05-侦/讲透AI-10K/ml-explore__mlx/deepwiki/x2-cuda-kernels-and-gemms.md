<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page CUDA Kernels and GEMMs · fetched 2026-11-19 -->

# CUDA Kernels and GEMMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/python/segmented_mm_bench.py](benchmarks/python/segmented_mm_bench.py)
- [mlx/backend/cuda/arange.cu](mlx/backend/cuda/arange.cu)
- [mlx/backend/cuda/bin2h.cmake](mlx/backend/cuda/bin2h.cmake)
- [mlx/backend/cuda/binary_two.cu](mlx/backend/cuda/binary_two.cu)
- [mlx/backend/cuda/conv/conv.h](mlx/backend/cuda/conv/conv.h)
- [mlx/backend/cuda/conv/gemm_conv.cu](mlx/backend/cuda/conv/gemm_conv.cu)
- [mlx/backend/cuda/conv/gemm_grouped_conv.cu](mlx/backend/cuda/conv/gemm_grouped_conv.cu)
- [mlx/backend/cuda/copy.cu](mlx/backend/cuda/copy.cu)
- [mlx/backend/cuda/copy/copy.cuh](mlx/backend/cuda/copy/copy.cuh)
- [mlx/backend/cuda/copy/copy_contiguous.cu](mlx/backend/cuda/copy/copy_contiguous.cu)
- [mlx/backend/cuda/copy/copy_general.cu](mlx/backend/cuda/copy/copy_general.cu)
- [mlx/backend/cuda/copy/copy_general_dynamic.cu](mlx/backend/cuda/copy/copy_general_dynamic.cu)
- [mlx/backend/cuda/copy/copy_general_input.cu](mlx/backend/cuda/copy/copy_general_input.cu)
- [mlx/backend/cuda/cutlass_utils.cuh](mlx/backend/cuda/cutlass_utils.cuh)
- [mlx/backend/cuda/device/atomic_ops.cuh](mlx/backend/cuda/device/atomic_ops.cuh)
- [mlx/backend/cuda/device/binary_ops.cuh](mlx/backend/cuda/device/binary_ops.cuh)
- [mlx/backend/cuda/device/cast_op.cuh](mlx/backend/cuda/device/cast_op.cuh)
- [mlx/backend/cuda/device/complex.cuh](mlx/backend/cuda/device/complex.cuh)
- [mlx/backend/cuda/device/config.h](mlx/backend/cuda/device/config.h)
- [mlx/backend/cuda/device/fp16_math.cuh](mlx/backend/cuda/device/fp16_math.cuh)
- [mlx/backend/cuda/device/gemm_sm70.cuh](mlx/backend/cuda/device/gemm_sm70.cuh)
- [mlx/backend/cuda/device/qmm_sm80.cuh](mlx/backend/cuda/device/qmm_sm80.cuh)
- [mlx/backend/cuda/device/qmm_sm90.cuh](mlx/backend/cuda/device/qmm_sm90.cuh)
- [mlx/backend/cuda/device/unary_ops.cuh](mlx/backend/cuda/device/unary_ops.cuh)
- [mlx/backend/cuda/gemms/cublas_gemm.cpp](mlx/backend/cuda/gemms/cublas_gemm.cpp)
- [mlx/backend/cuda/gemms/cublas_gemm.h](mlx/backend/cuda/gemms/cublas_gemm.h)
- [mlx/backend/cuda/gemms/cublas_gemm_batched_12_0.cpp](mlx/backend/cuda/gemms/cublas_gemm_batched_12_0.cpp)
- [mlx/backend/cuda/gemms/cublas_gemm_batched_12_9.cu](mlx/backend/cuda/gemms/cublas_gemm_batched_12_9.cu)
- [mlx/backend/cuda/gemms/gemv.cu](mlx/backend/cuda/gemms/gemv.cu)
- [mlx/backend/cuda/gemms/gemv.h](mlx/backend/cuda/gemms/gemv.h)
- [mlx/backend/cuda/gemms/grouped_gemm.h](mlx/backend/cuda/gemms/grouped_gemm.h)
- [mlx/backend/cuda/gemms/grouped_gemm_unaligned.cu](mlx/backend/cuda/gemms/grouped_gemm_unaligned.cu)
- [mlx/backend/cuda/kernel_utils.cu](mlx/backend/cuda/kernel_utils.cu)
- [mlx/backend/cuda/kernel_utils.cuh](mlx/backend/cuda/kernel_utils.cuh)
- [mlx/backend/cuda/layer_norm.cu](mlx/backend/cuda/layer_norm.cu)
- [mlx/backend/cuda/logsumexp.cu](mlx/backend/cuda/logsumexp.cu)
- [mlx/backend/cuda/matmul.cpp](mlx/backend/cuda/matmul.cpp)
- [mlx/backend/cuda/random.cu](mlx/backend/cuda/random.cu)
- [mlx/backend/cuda/reduce.cu](mlx/backend/cuda/reduce.cu)
- [mlx/backend/cuda/reduce/all_reduce.cu](mlx/backend/cuda/reduce/all_reduce.cu)
- [mlx/backend/cuda/reduce/col_reduce.cu](mlx/backend/cuda/reduce/col_reduce.cu)
- [mlx/backend/cuda/reduce/init_reduce.cu](mlx/backend/cuda/reduce/init_reduce.cu)
- [mlx/backend/cuda/reduce/reduce.cuh](mlx/backend/cuda/reduce/reduce.cuh)
- [mlx/backend/cuda/reduce/reduce_ops.cuh](mlx/backend/cuda/reduce/reduce_ops.cuh)
- [mlx/backend/cuda/reduce/reduce_utils.cuh](mlx/backend/cuda/reduce/reduce_utils.cuh)
- [mlx/backend/cuda/reduce/row_reduce.cu](mlx/backend/cuda/reduce/row_reduce.cu)
- [mlx/backend/cuda/rms_norm.cu](mlx/backend/cuda/rms_norm.cu)
- [mlx/backend/cuda/rope.cu](mlx/backend/cuda/rope.cu)
- [mlx/backend/cuda/slicing.cpp](mlx/backend/cuda/slicing.cpp)
- [mlx/backend/cuda/softmax.cu](mlx/backend/cuda/softmax.cu)
- [mlx/backend/cuda/ternary.cu](mlx/backend/cuda/ternary.cu)
- [mlx/backend/metal/kernels/binary_ops.h](mlx/backend/metal/kernels/binary_ops.h)
- [mlx/backend/metal/kernels/random.metal](mlx/backend/metal/kernels/random.metal)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv.h](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv.h)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_3d.h](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_3d.h)
- [mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_general.h](mlx/backend/metal/kernels/steel/conv/kernels/steel_conv_general.h)

</details>



This page surveys the CUDA kernel implementation layer in MLX (`mlx/backend/cuda/`), detailing elementwise operations, copy/slicing utilities, row/column reductions, normalization layers, random generation, cuBLAS/CUTLASS matrix multiplications, grouped/gather GEMMs, and convolutions.

---

## 1. Elementwise, Copy, and Slicing Utilities

The CUDA backend implements elementwise (unary, binary, ternary), copy, and slicing operations using high-performance kernels with cooperative groups and vectorized loads/stores (`AlignedVector`).

### Binary and Ternary Operations
Binary operations are defined via functor structs inside `mlx/backend/cuda/device/binary_ops.cuh` (e.g., `Add`, `FloorDivide`, `Divide`, `Remainder`, `LogAddExp`, `Maximum`, `Minimum`) [mlx/backend/cuda/device/binary_ops.cuh:9-244](). Ternary operations (such as `Where`) are dispatched using `ternary_op_gpu_inplace` in `mlx/backend/cuda/ternary.cu`, which selects between contiguous vector kernels (`ternary_v`) and general strided kernels (`ternary_g_nd` / `ternary_g`) [mlx/backend/cuda/ternary.cu:19-176]().

```cpp
template <typename Op, typename T, typename IdxT, int N_READS>
__global__ void
ternary_v(const bool* a, const T* b, const T* c, T* out, IdxT size) {
  IdxT index = cg::this_grid().thread_rank();
  // Vectorized loads and operation application
  ...
}
```
*Sources: [mlx/backend/cuda/device/binary_ops.cuh:1-244](), [mlx/backend/cuda/ternary.cu:18-136]()*

### Copy and Slicing Utilities
General array copying and slicing are handled in `mlx/backend/cuda/copy/copy_general_input.cu`. The kernel dispatch logic inspects strides and dimensions:
- **Column-to-Row Contiguous Specialization**: Uses `copy_col_row` with shared memory tiling (`TILE_SIZE = 16`) to efficiently transpose and copy matrices [mlx/backend/cuda/copy/copy_general_input.cu:81-126]().
- **General ND Copy**: Uses `copy_g_nd` and `copy_g` with configurable work-per-thread factors (`N_READS = 1`, `4`, or `8`) [mlx/backend/cuda/copy/copy_general_input.cu:14-79]().

```
+-------------------------------------------------------------+
|               copy_general_input(...)                       |
+-------------------------------------------------------------+
       |                                   |
       v (ndim == 2, col->row)             v (general ND strides)
+---------------------------+     +---------------------------+
| cu::copy_col_row          |     | cu::copy_g_nd             |
| (Shared memory tiling)    |     | (Vectorized element loads)|
+---------------------------+     +---------------------------+
```
*Diagram: Natural Language Space to Code Entity Space mapping for Copy Operations.*
*Sources: [mlx/backend/cuda/copy/copy_general_input.cu:1-165]()*

---

## 2. Reductions, Normalization, Sort and Scan

### Reductions
Reductions are split into row reductions [mlx/backend/cuda/reduce/row_reduce.cu:1-366]() and column reductions [mlx/backend/cuda/reduce/col_reduce.cu:1-502]().
- **Column Reductions**: `ColReduceArgs` computes stride patterns and non-column reductions [mlx/backend/cuda/reduce/col_reduce.cu:19-84](). `col_reduce_looped` iterates through blocks utilizing `cub::LoadDirectBlockedVectorized` and warp-level cooperative group reductions [mlx/backend/cuda/reduce/col_reduce.cu:86-203]().
- **Row Reductions**: `RowReduceArgs` prepares access strides across non-row dimensions [mlx/backend/cuda/reduce/row_reduce.cu:17-81](). `row_reduce_simple` and `row_reduce_looped` accumulate contiguous row vectors into shared memory arrays [mlx/backend/cuda/reduce/row_reduce.cu:83-219]().

### Normalization Kernels
Normalization primitives (RMSNorm and LayerNorm) are optimized for neural network training and inference:
- **RMSNorm**: Implemented in `mlx/backend/cuda/rms_norm.cu`. Uses `BlockBroadcastReduce` for warp/block-wide sum reductions [mlx/backend/cuda/rms_norm.cu:27-53]() and provides `rms_norm_small`, `rms_norm`, and backward `rms_norm_vjp_small_fallback` kernels [mlx/backend/cuda/rms_norm.cu:61-193]().
- **LayerNorm**: Implemented in `mlx/backend/cuda/layer_norm.cu`. Computes mean and variance in two passes over shared memory, utilizing `BlockBroadcastReduce` with `float3` accumulators for vector-Jacobian products in `layer_norm_vjp` [mlx/backend/cuda/layer_norm.cu:25-205]().

```
+-----------------------------------------------------------------+
|                    Normalization Kernels                        |
+-----------------------------------------------------------------+
       |                                   |
       v                                   v
+---------------------------+     +-------------------------------+
| cu::rms_norm              |     | cu::layer_norm                |
| (rms_norm_small,          |     | (layer_norm,                  |
|  rms_norm_vjp_fallback)   |     |  layer_norm_vjp)              |
+---------------------------+     +-------------------------------+
```
*Diagram: Normalization Code Entities.*
*Sources: [mlx/backend/cuda/reduce/col_reduce.cu:1-203](), [mlx/backend/cuda/reduce/row_reduce.cu:1-219](), [mlx/backend/cuda/rms_norm.cu:1-193](), [mlx/backend/cuda/layer_norm.cu:1-205]()*

---

## 3. cuBLAS and CUTLASS GEMMs

Matrix multiplication is the primary compute-intensive workload in MLX. The backend dispatches GEMMs using `Matmul::eval_gpu` [mlx/backend/cuda/matmul.cpp:143-172]() and `BlockMaskedMM::eval_gpu` [mlx/backend/cuda/matmul.cpp:174-240]().

### GEMM Dispatch and `CublasGemm`
The helper function `gemm_and_bias` collapses batch dimensions, checks for transpose flags using `check_transpose`, and decides whether to invoke specialized matrix-vector products (`gemv`) or general matrix multiplications (`CublasGemm`) [mlx/backend/cuda/matmul.cpp:67-139]().

```cpp
// mlx/backend/cuda/matmul.cpp
CublasGemm gemm(
    encoder.device(),
    a.dtype(),
    a_transposed,
    M,
    K,
    lda,
    b_transposed,
    K,
    N,
    ldb,
    batch_shape.back(),
    a_batch_strides.back(),
    b_batch_strides.back());
```

`CublasGemm` wraps `cublasLt` execution descriptors, managing layout creation, compute type selection (`dtype_to_compute_type`), pointer modes (`CUBLASLT_POINTER_MODE_HOST`), and bias epilogue injection [mlx/backend/cuda/gemms/cublas_gemm.cpp:15-236]().

### GEMV Operations
When reduction dimensions fit vector-matrix constraints (`can_use_gemv`), MLX bypasses cuBLAS and dispatches custom batched or gathered GEMV kernels in `mlx/backend/cuda/gemms/gemv.cu`:
- `gemv_single`: Single matrix-vector product [mlx/backend/cuda/gemms/gemv.cu:86-90]().
- `gemv_batched`: Batched matrix-vector multiplication with grid indexing across `y` and `z` dimensions [mlx/backend/cuda/gemms/gemv.cu:93-118]().
- `gemv_gather`: Gathers row/vector indices dynamically during batched evaluation [mlx/backend/cuda/gemms/gemv.cu:120-185]().

```
+-------------------------------------------------------------+
|                      Matmul::eval_gpu                       |
+-------------------------------------------------------------+
                             |
                             v
+-------------------------------------------------------------+
|                    gemm_and_bias(...)                       |
+-------------------------------------------------------------+
           |                                     |
           v (can_use_gemv == true)              v (General GEMM)
+-----------------------+               +---------------------+
| cu::gemv              |               | CublasGemm          |
| (gemv_single,         |               | (cublasLtMatmul)    |
|  gemv_batched,        |               +---------------------+
|  gemv_gather)         |
+-----------------------+
```
*Diagram: GEMM Dispatch Architecture in Code Space.*
*Sources: [mlx/backend/cuda/matmul.cpp:67-172](), [mlx/backend/cuda/gemms/cublas_gemm.cpp:35-236](), [mlx/backend/cuda/gemms/gemv.cu:55-189]()*

---

## 4. Grouped, Gather GEMMs, and Convolutions

### Grouped and Gather GEMMs
- **Grouped GEMM**: Supports independent matrix multiplications executed concurrently across grouped problem sizes (`grouped_gemm.h`, `grouped_gemm_unaligned.cu`).
- **Gather GEMM**: Optimizes sparse/batched embedding or mixture-of-experts (MoE) operations by gathering slices directly into GEMM inputs (`gather_gemm.h`).

### Convolutions
Convolutions are implemented via GEMM-based transformations (`gemm_conv.cu` and `gemm_grouped_conv.cu`), converting multi-channel sliding window image patches into explicit matrix columns (im2col formulation) before dispatching to `CublasGemm`.

| Kernel Category | Primary Code Files | Key Functions / Classes |
| :--- | :--- | :--- |
| **Elementwise / Ternary** | `mlx/backend/cuda/ternary.cu` | `ternary_v`, `ternary_g_nd`, `ternary_op_gpu_inplace` |
| **Copy & Slicing** | `mlx/backend/cuda/copy/copy_general_input.cu` | `copy_general_input`, `copy_col_row`, `copy_g_nd` |
| **Reductions** | `mlx/backend/cuda/reduce/col_reduce.cu`, `row_reduce.cu` | `ColReduceArgs`, `col_reduce_looped`, `RowReduceArgs`, `row_reduce_simple` |
| **Normalization** | `mlx/backend/cuda/rms_norm.cu`, `layer_norm.cu` | `BlockBroadcastReduce`, `rms_norm`, `layer_norm_vjp` |
| **GEMM / GEMV** | `mlx/backend/cuda/matmul.cpp`, `gemms/cublas_gemm.cpp`, `gemms/gemv.cu` | `Matmul::eval_gpu`, `CublasGemm`, `gemv`, `gemv_batched` |

*Sources: [mlx/backend/cuda/matmul.cpp:1-240](), [mlx/backend/cuda/ternary.cu:1-200](), [mlx/backend/cuda/copy/copy_general_input.cu:1-165](), [mlx/backend/cuda/reduce/col_reduce.cu:1-110](), [mlx/backend/cuda/reduce/row_reduce.cu:1-100](), [mlx/backend/cuda/rms_norm.cu:1-130](), [mlx/backend/cuda/layer_norm.cu:1-120](), [mlx/backend/cuda/gemms/cublas_gemm.cpp:35-139](), [mlx/backend/cuda/gemms/gemv.cu:55-189]()*

---

