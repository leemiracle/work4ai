<!-- source: DeepWiki mcp.deepwiki.com · repo ml-explore/mlx · extra page Metal Compute Kernels · fetched 2026-11-19 -->

# Metal Compute Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx/backend/cpu/reduce.cpp](mlx/backend/cpu/reduce.cpp)
- [mlx/backend/metal/binary.cpp](mlx/backend/metal/binary.cpp)
- [mlx/backend/metal/compiled.cpp](mlx/backend/metal/compiled.cpp)
- [mlx/backend/metal/copy.cpp](mlx/backend/metal/copy.cpp)
- [mlx/backend/metal/kernels/arange.metal](mlx/backend/metal/kernels/arange.metal)
- [mlx/backend/metal/kernels/binary.h](mlx/backend/metal/kernels/binary.h)
- [mlx/backend/metal/kernels/binary.metal](mlx/backend/metal/kernels/binary.metal)
- [mlx/backend/metal/kernels/binary_two.h](mlx/backend/metal/kernels/binary_two.h)
- [mlx/backend/metal/kernels/binary_two.metal](mlx/backend/metal/kernels/binary_two.metal)
- [mlx/backend/metal/kernels/copy.h](mlx/backend/metal/kernels/copy.h)
- [mlx/backend/metal/kernels/copy.metal](mlx/backend/metal/kernels/copy.metal)
- [mlx/backend/metal/kernels/gemv.h](mlx/backend/metal/kernels/gemv.h)
- [mlx/backend/metal/kernels/gemv.metal](mlx/backend/metal/kernels/gemv.metal)
- [mlx/backend/metal/kernels/gemv_masked.h](mlx/backend/metal/kernels/gemv_masked.h)
- [mlx/backend/metal/kernels/reduce.metal](mlx/backend/metal/kernels/reduce.metal)
- [mlx/backend/metal/kernels/reduction/reduce_all.h](mlx/backend/metal/kernels/reduction/reduce_all.h)
- [mlx/backend/metal/kernels/reduction/reduce_col.h](mlx/backend/metal/kernels/reduction/reduce_col.h)
- [mlx/backend/metal/kernels/reduction/reduce_row.h](mlx/backend/metal/kernels/reduction/reduce_row.h)
- [mlx/backend/metal/kernels/scan.h](mlx/backend/metal/kernels/scan.h)
- [mlx/backend/metal/kernels/scan.metal](mlx/backend/metal/kernels/scan.metal)
- [mlx/backend/metal/kernels/sort.h](mlx/backend/metal/kernels/sort.h)
- [mlx/backend/metal/kernels/sort.metal](mlx/backend/metal/kernels/sort.metal)
- [mlx/backend/metal/kernels/steel/attn/nax.h](mlx/backend/metal/kernels/steel/attn/nax.h)
- [mlx/backend/metal/kernels/steel/gemm/gemm_nax.h](mlx/backend/metal/kernels/steel/gemm/gemm_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused.metal](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused.metal)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_gather_nax.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_gather_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_masked.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_masked.h)
- [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_splitk_nax.h](mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_splitk_nax.h)
- [mlx/backend/metal/kernels/steel/gemm/mma.h](mlx/backend/metal/kernels/steel/gemm/mma.h)
- [mlx/backend/metal/kernels/steel/gemm/nax.h](mlx/backend/metal/kernels/steel/gemm/nax.h)
- [mlx/backend/metal/kernels/steel/gemm/transforms.h](mlx/backend/metal/kernels/steel/gemm/transforms.h)
- [mlx/backend/metal/kernels/steel/utils/integral_constant.h](mlx/backend/metal/kernels/steel/utils/integral_constant.h)
- [mlx/backend/metal/kernels/steel/utils/type_traits.h](mlx/backend/metal/kernels/steel/utils/type_traits.h)
- [mlx/backend/metal/kernels/ternary.h](mlx/backend/metal/kernels/ternary.h)
- [mlx/backend/metal/kernels/ternary.metal](mlx/backend/metal/kernels/ternary.metal)
- [mlx/backend/metal/kernels/unary.h](mlx/backend/metal/kernels/unary.h)
- [mlx/backend/metal/kernels/unary.metal](mlx/backend/metal/kernels/unary.metal)
- [mlx/backend/metal/kernels/utils.h](mlx/backend/metal/kernels/utils.h)
- [mlx/backend/metal/matmul.cpp](mlx/backend/metal/matmul.cpp)
- [mlx/backend/metal/normalization.cpp](mlx/backend/metal/normalization.cpp)
- [mlx/backend/metal/reduce.cpp](mlx/backend/metal/reduce.cpp)
- [mlx/backend/metal/scan.cpp](mlx/backend/metal/scan.cpp)
- [mlx/backend/metal/softmax.cpp](mlx/backend/metal/softmax.cpp)
- [mlx/backend/metal/sort.cpp](mlx/backend/metal/sort.cpp)
- [mlx/backend/metal/ternary.cpp](mlx/backend/metal/ternary.cpp)
- [mlx/backend/metal/unary.cpp](mlx/backend/metal/unary.cpp)
- [mlx/backend/metal/utils.cpp](mlx/backend/metal/utils.cpp)
- [mlx/backend/metal/utils.h](mlx/backend/metal/utils.h)
- [python/tests/test_bf16.py](python/tests/test_bf16.py)
- [python/tests/test_blas.py](python/tests/test_blas.py)
- [python/tests/test_reduce.py](python/tests/test_reduce.py)

</details>



The purpose and scope of this document is to survey the Metal kernel library implemented in `mlx/backend/metal/kernels/` and its C++ dispatch bindings under `mlx/backend/metal/`. This library provides highly optimized compute kernels for Apple Silicon GPUs, supporting elementwise operations, reductions, scans, sorting, indexing, normalization, and the high-performance Steel template library (including NAX tile acceleration for GEMM, convolution, and attention).

---

## 1. Elementwise, Binary, Ternary, and Copy Kernels

Elementwise operations in MLX handle array transformations across varying layouts using specialized Metal kernels. They are instantiated via template macros in Metal shading language files and dispatched from C++ backend translation units.

### Unary, Binary, and Ternary Operations
Unary operations (`mlx/backend/metal/kernels/unary.metal` [mlx/backend/metal/kernels/unary.metal:1-22]()) apply functions element-by-element (e.g., `Abs`, `Exp`, `Log`, `Sin`, `Square`) using either vector work-per-thread optimizations (`unary_v`, `unary_v2`) or general indexed kernels (`unary_g`). Binary operations (`mlx/backend/metal/kernels/binary.metal`()) handle pairwise array broadcasting and elementwise arithmetic (`Add`, `Sub`, `Mul`, `Div`). Ternary operations (`mlx/backend/metal/kernels/ternary.metal`()) handle conditional selections and multi-array operations like `where`.

```mermaid
graph TD
  A["UnaryOp / BinaryOp / TernaryOp"] --> B["mlx/backend/metal/unary.cpp"]
  A --> C["mlx/backend/metal/binary.cpp"]
  A --> D["mlx/backend/metal/ternary.cpp"]
  B --> E["mlx/backend/metal/kernels/unary.metal"]
  C --> F["mlx/backend/metal/kernels/binary.metal"]
  D --> G["mlx/backend/metal/kernels/ternary.metal"]
  E --> H["get_copy_kernel / get_kernel"]
  F --> H
  G --> H

  subgraph "Code Entity Space"
    B
    C
    D
    E
    F
    G
  end

  Sources: mlx/backend/metal/kernels/unary.metal:1-22
```

### Copy Operations and In-Place Buffers
Data movement and layout remapping are handled by `copy_gpu` and `copy_gpu_inplace` in `mlx/backend/metal/copy.cpp` [mlx/backend/metal/copy.cpp:13-24](). Depending on stride characteristics, copy operations are categorized into `CopyType::Scalar`, `CopyType::Vector`, `CopyType::General`, and `CopyType::GeneralGeneral` [mlx/backend/metal/copy.cpp:70-82](). Specialized kernels (`s`, `v`, `g`, `gg`) optimize contiguous block transfers or arbitrary strided accesses.

```
Sources: mlx/backend/metal/copy.cpp:1-24, mlx/backend/metal/kernels/unary.metal:1-22
```

---

## 2. Reductions, Scan, and Sort

### Reductions
Reductions aggregate array dimensions (e.g., `sum`, `prod`, `max`, `min`) using specialized row and column reduction strategies implemented in `mlx/backend/metal/reduce.cpp` [mlx/backend/metal/reduce.cpp:1-87]() and `mlx/backend/metal/kernels/reduce.metal`(). `RowReduceArgs` and `ColReduceArgs` compute grid partitions and threadgroup topologies based on row sizes and reduction dimensions [mlx/backend/metal/reduce.cpp:19-184]().

### Scan Operations
Inclusive and exclusive scan operations (prefix sums/products/min/max/logaddexp) are managed by `scan_gpu_inplace` in `mlx/backend/metal/scan.cpp` [mlx/backend/metal/scan.cpp:15-114](). Depending on axis contiguity, kernels like `contig_scan_*` or `strided_scan_*` are loaded dynamically via `get_scan_kernel` [mlx/backend/metal/scan.cpp:46-60]().

### Sorting and Argsort
Sorting routines (`single_block_sort` and `multi_block_sort`) are implemented in `mlx/backend/metal/sort.cpp` [mlx/backend/metal/sort.cpp:15-206]() and `mlx/backend/metal/kernels/sort.metal`(). For axes fitting within a single threadgroup, `single_block_sort` uses shared memory block sorts. For larger axes, `multi_block_sort` divides the work across multiple threadgroups and performs parallel bitonic or merge sorts with partition buffers [mlx/backend/metal/sort.cpp:114-161]().

```mermaid
graph TD
  A["mx.sum / mx.min / mx.max"] --> B["mlx/backend/metal/reduce.cpp"]
  C["mx.cumsum / mx.cumprod"] --> D["mlx/backend/metal/scan.cpp"]
  E["mx.sort / mx.argsort"] --> F["mlx/backend/metal/sort.cpp"]
  B --> G["mlx/backend/metal/kernels/reduce.metal"]
  D --> H["mlx/backend/metal/kernels/scan.metal"]
  F --> I["mlx/backend/metal/kernels/sort.metal"]

  subgraph "Code Entity Space"
    B
    D
    F
    G
    H
    I
  end

  Sources: mlx/backend/metal/reduce.cpp:1-87, mlx/backend/metal/scan.cpp:15-60, mlx/backend/metal/sort.cpp:15-64
```

```
Sources: mlx/backend/metal/reduce.cpp:1-184, mlx/backend/metal/scan.cpp:15-114, mlx/backend/metal/sort.cpp:15-206
```

---

## 3. Normalization and Softmax

Normalization primitives such as LayerNorm, RMSNorm, and Softmax leverage simdgroup reduction instructions (`simd_sum`, `simd_max`) to minimize threadgroup memory roundtrips.

* **RMSNorm and VJP**: Implemented in `mlx/backend/metal/normalization.cpp` [mlx/backend/metal/normalization.cpp:17-93](), RMSNorm checks row contiguity and selects specialized kernels depending on whether the axis size exceeds `RMS_LOOPED_LIMIT` [mlx/backend/metal/normalization.cpp:52-62](). Gradient computations (`RMSNormVJP`) allocate temporary reduction accumulators (`gw_temp`) and compile specialized variants using function constants (`MTLFCList`) for optional weights [mlx/backend/metal/normalization.cpp:95-172]().
* **Softmax**: Softmax kernels in `mlx/backend/metal/softmax.cpp` compute maximum subtraction for numerical stability followed by exponential summation and normalization over the target axis.

```
Sources: mlx/backend/metal/normalization.cpp:17-197, mlx/backend/metal/softmax.cpp:1-100
```

---

## 4. Steel GEMM, Convolution, and Attention Template Library (NAX)

The Steel library (`mlx/backend/metal/kernels/steel/`) provides high-performance templated implementations for matrix multiplication (GEMM), convolutions, and attention mechanisms on Apple Silicon.

### Matrix Multiplication and Steel GEMM
Matrix multiplication (`matmul.cpp`) relies on fallback block-tiled parameters (`GEMM_TPARAM_MACRO`) configured by device classification (`'g'`, `'p'` for small devices, `'d'` for large devices) and data types (`float32`, `float16`, `bfloat16`, `complex64`) [mlx/backend/metal/matmul.cpp:90-146](). It validates row and batch contiguity using `ensure_row_contiguous` and `ensure_batch_contiguous` [mlx/backend/metal/matmul.cpp:46-82]().

### NAX Tile Acceleration
Modern Apple Silicon GPUs feature matrix co-processor instructions (Neural Accelerator / NAX tiles). Steel exposes NAX tile acceleration headers (`nax.h` under GEMM and attention directories):
* `mlx/backend/metal/kernels/steel/gemm/nax.h` [mlx/backend/metal/kernels/steel/gemm/nax.h:1-1](): Defines low-level MMA (Matrix Multiply-Accumulate) operations using Apple hardware matrix instructions.
* `mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h` [mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h:1-1](): Provides fused activation and scaling primitives backed by NAX tiles.
* `mlx/backend/metal/kernels/steel/attn/nax.h` [mlx/backend/metal/kernels/steel/attn/nax.h:1-1](): Accelerates scaled dot-product attention queries, keys, and values using tile-based register blocking.

```mermaid
graph TD
  A["mx.matmul / mx.addmm"] --> B["mlx/backend/metal/matmul.cpp"]
  B --> C["ensure_row_contiguous / ensure_batch_contiguous"]
  B --> D["Steel GEMM Pipeline"]
  D --> E["mlx/backend/metal/kernels/steel/gemm/nax.h"]
  D --> F["mlx/backend/metal/kernels/steel/gemm/kernels/steel_gemm_fused_nax.h"]
  D --> G["mlx/backend/metal/kernels/steel/attn/nax.h"]

  subgraph "Code Entity Space"
    B
    C
    E
    F
    G
  end

  Sources: mlx/backend/metal/matmul.cpp:27-84, mlx/backend/metal/kernels/steel/gemm/nax.h:1-1
```

```
Sources: mlx/backend/metal/matmul.cpp:1-3102, mlx/backend/metal/kernels/steel/gemm/nax.h:1-1, mlx/backend/metal/kernels/steel/attn/nax.h:1-1
```

---

