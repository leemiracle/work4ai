<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · extra page GPU GEMM Kernels · fetched 2026-11-19 -->

# GPU GEMM Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llamafile/tinyblas-compat.h](llamafile/tinyblas-compat.h)
- [llamafile/tinyblas.cu](llamafile/tinyblas.cu)
- [llamafile/tinyblas.h](llamafile/tinyblas.h)
- [tests/strsm/BUILD.mk](tests/strsm/BUILD.mk)
- [tests/strsm/build_and_run.sh](tests/strsm/build_and_run.sh)
- [tests/strsm/strsm_test.cu](tests/strsm/strsm_test.cu)

</details>



## Purpose and Scope

This page documents the GPU kernel implementations for General Matrix Multiplication (GEMM) operations in the tinyBLAS library. These kernels execute on NVIDIA CUDA and AMD ROCm/HIP GPUs to perform high-performance matrix multiplication operations (`C = α*A*B + β*C`). The implementations use block tiling, warp tiling, and shared memory optimization to approach cuBLAS-level performance [llamafile/tinyblas.cu:32-39]().

For the overall GPU backend architecture and dynamic loading mechanisms, see [GPU Backends](#4.3). For CPU-based matrix multiplication, see [CPU GEMM Optimization](#4.2.1).

## Kernel Architecture Overview

The tinyBLAS GPU implementation provides specialized kernels with increasing complexity based on problem size and batching requirements.

| Kernel | Use Case | Key Features | Location |
|--------|----------|--------------|----------|
| `matvec` | Matrix-vector (n=1, k≥4096) | Warp reduction, Kahan summation | [llamafile/tinyblas.cu:101-113]() |
| `matmul_block2d` | Small matrices, batched GEMM | Simple block tiling, minimal shared memory | [llamafile/tinyblas.cu:143-226]() |
| `matmul_warp2d` | Large matrices, main path | Warp-level tiling, vectorized loads | [llamafile/tinyblas.cu:233-356]() |

**Kernel Selection Flow**

```mermaid
graph TB
    Entry["tinyblasGemmEx<br/>(API Entry)"]
    CheckMatvec["n == 1 &&<br/>k >= 4096 &&<br/>isone(alpha) &&<br/>!beta"]
    Matvec["matvec_launch<br/>Warp reduction"]
    CheckSize{"Large matrix?<br/>(default path)"}
    Warp2d["matmul_warp2d<br/>BM=128, BN=64"]
    Block2d["matmul_block2d<br/>BM=16, BN=16"]
    
    Entry --> CheckMatvec
    CheckMatvec -->|Yes| Matvec
    CheckMatvec -->|No| CheckSize
    CheckSize -->|Yes| Warp2d
    CheckSize -->|Batched| Block2d
    
    Matvec --> Result["GPU Execution"]
    Warp2d --> Result
    Block2d --> Result
```

Sources: [llamafile/tinyblas.cu:131-137](), [llamafile/tinyblas.cu:514-532]()

## Block Tiling Kernel (matmul_block2d)

The `matmul_block2d` kernel implements a block-tiled matrix multiplication suitable for small to medium matrices and batched operations. Each thread block processes a `BM×BN` tile of the output matrix [llamafile/tinyblas.cu:143-145]().

**Memory Hierarchy**

```mermaid
graph TB
    GlobalA["Global Memory A<br/>(m×k)"]
    GlobalB["Global Memory B<br/>(k×n)"]
    SharedAs["Shared Memory As<br/>(BK×BM)"]
    SharedBs["Shared Memory Bs<br/>(BK×BN)"]
    RegisterAt["Thread Registers At<br/>(TM elements)"]
    RegisterBt["Thread Registers Bt<br/>(TN elements)"]
    RegisterCt["Thread Registers Ct<br/>(TM×TN elements)"]
    
    GlobalA --> SharedAs
    GlobalB --> SharedBs
    SharedAs --> RegisterAt
    SharedBs --> RegisterBt
    RegisterAt --> RegisterCt
    RegisterBt --> RegisterCt
    RegisterCt --> GlobalC["Global Memory C<br/>(m×n)"]
```

**Kernel Configuration**

The block kernel uses template parameters to control tile sizes:

- **BM, BN**: Block dimensions (typically 16×16) [llamafile/tinyblas.cu:143]()
- **BK**: K-dimension block size (equals `THREAD_COUNT`) [llamafile/tinyblas.cu:147]()
- **TM, TN**: Per-thread tile dimensions (typically 4×4) [llamafile/tinyblas.cu:143]()

**Algorithm Steps**:

1. **Load A and B tiles into shared memory** - Each thread loads data into `As` and `Bs` arrays [llamafile/tinyblas.cu:185-192]().
2. **Synchronize threads** - `__syncthreads()` ensures shared memory is ready [llamafile/tinyblas.cu:194]().
3. **Compute outer product** - Each thread computes a `TM×TN` tile using values from shared memory [llamafile/tinyblas.cu:196-204]().
4. **Accumulate in registers** - Results accumulate in `Ct[TM * TN]` array [llamafile/tinyblas.cu:170]().
5. **Write results** - After all K iterations, write `Ct` to global memory with alpha/beta scaling [llamafile/tinyblas.cu:209-225]().

Sources: [llamafile/tinyblas.cu:143-226]()

## Warp Tiling Kernel (matmul_warp2d)

The `matmul_warp2d` kernel is the primary high-performance implementation, adding warp-level tiling on top of block tiling. This kernel achieves performance comparable to NVIDIA cuBLAS [llamafile/tinyblas.cu:233-356]().

**Default Configuration** [llamafile/tinyblas.cu:520-529]():

```cpp
TT = 256    // Total threads per block
BM = 128    // Block M dimension
BN = 64     // Block N dimension  
BK = 64     // Block K dimension
VE = 16     // Vector elements per load
WM = 32     // Warp M dimension
WN = 32     // Warp N dimension
TM = 8      // Thread M dimension
TN = 4      // Thread N dimension
```

**Three-Level Tiling Hierarchy**

```mermaid
graph TB
    Block["Block (BM×BN)<br/>128×64 = 8192 elements<br/>8 warps"]
    Warp0["Warp 0 (WM×WN)<br/>32×32 = 1024 elements<br/>32 threads"]
    Warp1["Warp 1 (WM×WN)<br/>32×32 = 1024 elements"]
    WarpN["Warp 7..."]
    Thread0["Thread (TM×TN)<br/>8×4 = 32 elements<br/>registers"]
    Thread1["Thread 1..."]
    ThreadN["Thread 31..."]
    
    Block --> Warp0
    Block --> Warp1
    Block --> WarpN
    Warp0 --> Thread0
    Warp0 --> Thread1
    Warp0 --> ThreadN
```

**Vectorized Memory Loading**

The warp kernel uses vectorized loads (`VE=16`) to maximize memory bandwidth. Each thread loads multiple elements per transaction:

- **A matrix loading** [llamafile/tinyblas.cu:287-296](): Loads `VE` elements at a time, utilizing coalesced access patterns.
- **B matrix loading** [llamafile/tinyblas.cu:298-307](): Similar vectorized pattern for B matrix.
- **Shared memory layout**: `As[BK * BM]` and `Bs[BK * BN]` arrays store tiles [llamafile/tinyblas.cu:264-267]().

Sources: [llamafile/tinyblas.cu:233-356](), [llamafile/tinyblas.cu:473-511]()

## Matrix-Vector Specialization (matvec)

When multiplying a matrix by a vector (`n=1`), a specialized kernel achieves better performance through warp-level reduction [llamafile/tinyblas.cu:81-128]().

**Conditions for Use** [llamafile/tinyblas.cu:131-137]():
- `n == 1` (vector output)
- `k >= 4096` (long enough for efficiency)
- `!(m % WARPSIZE)` (m divisible by 32)
- `!(k % WARPSIZE)` (k divisible by 32)
- `isone(alpha) && !beta` (no scaling)

**Warp Reduction Algorithm** [llamafile/tinyblas.cu:101-113]():

```mermaid
graph TB
    Init["Initialize Ct[32] and Ce[32]<br/>error compensation arrays"]
    Loop["For l in k:<br/>Each thread processes<br/>k/32 elements"]
    Madd["Kahan summation:<br/>madd(&Ct[j], &Ce[j], A[...], B[l])"]
    Reduce["Warp reduction:<br/>warpSum(Ct[j]) for j in 0..31"]
    Write["Thread 0 writes<br/>C[i+j] = result"]
    
    Init --> Loop
    Loop --> Madd
    Madd --> Reduce
    Reduce --> Write
```

**Kahan Summation** [llamafile/tinyblas.cu:90-98](): The kernel uses compensated summation to reduce floating-point error accumulation:

```cpp
WORD z = x * y - *kahan;      // Subtract accumulated error
WORD t = *tally + z;           // Add to running sum
*kahan = (t - *tally) - z;    // Update error compensation
*tally = t;                    // Store new sum
```

Sources: [llamafile/tinyblas.cu:81-128]()

## Triangular Solve (STRSM)

TinyBLAS includes a batched triangular solve implementation (`tinyblasStrsmBatched`) used for solving linear systems where the coefficient matrix is triangular [llamafile/tinyblas.h:74-78](). This is specifically utilized by the `solve_tri` CUDA backend in GGML [tests/strsm/strsm_test.cu:31]().

**Implementation Validation**:
The correctness of the STRSM implementation is validated against cuBLAS using a dedicated test suite [tests/strsm/strsm_test.cu:23-41](). This test measures:
- Average kernel execution time over multiple iterations [tests/strsm/strsm_test.cu:37]().
- Maximum absolute error and RMSE [tests/strsm/strsm_test.cu:38-39]().
- Units in Last Place (ULP) difference [tests/strsm/strsm_test.cu:40]().

Sources: [llamafile/tinyblas.h:74-78](), [tests/strsm/strsm_test.cu:19-41](), [tests/strsm/BUILD.mk:7-12]()

## Compatibility Layer

TinyBLAS provides a compatibility header `tinyblas-compat.h` that allows the `ggml` CUDA backend to use TinyBLAS as a drop-in replacement for cuBLAS by mapping `cublas*` types and functions to `tinyblas*` equivalents [llamafile/tinyblas-compat.h:20-30]().

**Key Mappings**:
- `cublasHandle_t` → `tinyblasHandle_t` [llamafile/tinyblas-compat.h:42]()
- `cublasSgemm` → `tinyblasSgemm` [llamafile/tinyblas-compat.h:60]()
- `cublasGemmEx` → `tinyblasGemmEx` [llamafile/tinyblas-compat.h:62]()
- `cublasStrsmBatched` → `tinyblasStrsmBatched` [llamafile/tinyblas-compat.h:154]()

**Precision Warning**:
TinyBLAS does not support BF16 (bfloat16). The compatibility layer maps `CUDA_R_16BF` to `TINYBLAS_R_16F`, but this will produce incorrect results due to different bit layouts. The backend is expected to check `GGML_USE_TINYBLAS` and disable BF16 paths [llamafile/tinyblas-compat.h:103-113]().

Sources: [llamafile/tinyblas-compat.h:1-156]()

## Data Type Support

The kernels support multiple precision levels through template instantiation [llamafile/tinyblas.cu:560-642]().

**Supported Combinations** [llamafile/tinyblas.cu:591-641]():

| Input (A, B) | Output (C) | Compute Type | Use Case |
|--------------|------------|--------------|----------|
| `half` | `half` | `half` (16F) | Maximum throughput |
| `half` | `half` | `float` (32F) | Better accuracy |
| `half` | `float` | `float` (32F) | Mixed precision |
| `float` | `float` | `float` (32F) | Full precision |

Sources: [llamafile/tinyblas.cu:560-642]()

---

