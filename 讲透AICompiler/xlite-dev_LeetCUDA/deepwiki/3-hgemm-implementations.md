<!-- source: DeepWiki mcp.deepwiki.com · repo xlite-dev/LeetCUDA · page 3 HGEMM Implementations · fetched 2026-11-17 -->

# HGEMM Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kernels/hgemm/README.md](kernels/hgemm/README.md)
- [kernels/hgemm/cublas/hgemm_cublas.cu](kernels/hgemm/cublas/hgemm_cublas.cu)
- [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu](kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu)
- [kernels/hgemm/hgemm.py](kernels/hgemm/hgemm.py)
- [kernels/hgemm/makefile](kernels/hgemm/makefile)
- [kernels/hgemm/pybind/hgemm.cc](kernels/hgemm/pybind/hgemm.cc)
- [kernels/hgemm/tools/utils.py](kernels/hgemm/tools/utils.py)
- [kernels/hgemm/utils/utils.h](kernels/hgemm/utils/utils.h)

</details>



## Purpose and Scope

This document covers the half-precision general matrix multiplication (HGEMM) kernel implementations in the LeetCUDA repository. These implementations achieve 98-100% of cuBLAS performance through progressive optimization techniques, demonstrating a complete optimization journey from naive CUDA kernels to production-quality Tensor Core implementations.

**Related Pages:**
- For data type and precision strategies, see [Data Types and Precision](#5.1)
- For shared memory optimization techniques, see [SMEM Swizzling Patterns](#5.3)
- For vectorization strategies, see [Vectorization and Memory Packing](#5.2)

This page documents the optimization progression (section 3.1), WMMA implementations (section 3.2), MMA PTX implementations (section 3.3), CuTe/CUTLASS implementations (section 3.4), and performance benchmarking (section 3.5).

Sources: [README.md:76-91](), [kernels/hgemm/README.md:1-25]()

## HGEMM Implementation Architecture

The HGEMM library provides three parallel optimization tracks using different hardware abstractions: CUDA Cores (naive implementations), WMMA API (high-level Tensor Cores), and MMA PTX (low-level Tensor Cores), with a final CuTe abstraction layer.

```mermaid
graph TB
    subgraph "HGEMM API Entry Points"
        PyTorch["PyTorch Bindings<br/>hgemm.py"]
        PyBind["PyBind11 Layer<br/>hgemm.cc"]
    end
    
    subgraph "CUDA Cores Track (Baseline)"
        Naive["hgemm_naive_f16<br/>naive/hgemm.cu"]
        Sliced["hgemm_sliced_k_f16<br/>Block tiling"]
        Tiled["hgemm_t_8x8_sliced_k_f16x4<br/>Thread tiling 8x8"]
        Vectorized["hgemm_t_8x8_sliced_k_f16x8_pack<br/>128-bit LDST"]
        BCF["hgemm_t_8x8_sliced_k_f16x8_pack_bcf<br/>Bank conflict free"]
        DBuf["hgemm_t_8x8_sliced_k_f16x8_pack_bcf_dbuf<br/>Double buffering"]
        Async["hgemm_t_8x8_sliced_k16_f16x8_pack_dbuf_async<br/>cp.async"]
    end
    
    subgraph "WMMA API Track (m16n16k16)"
        WMMA_Naive["hgemm_wmma_m16n16k16_naive<br/>wmma/hgemm_wmma.cu"]
        WMMA_MMA["hgemm_wmma_m16n16k16_mma4x2<br/>4 WMMA ops"]
        WMMA_Warp["hgemm_wmma_m16n16k16_mma4x2_warp2x4<br/>Warp tiling 2x4"]
        WMMA_Stages["hgemm_wmma_m16n16k16_mma4x2_warp2x4_stages<br/>Multi-stage pipeline"]
        WMMA_Swizzle["hgemm_wmma_m16n16k16_mma4x2_warp2x4_stages_dsmem<br/>+Block swizzle"]
    end
    
    subgraph "MMA PTX Track (m16n8k16)"
        MMA_Naive["hgemm_mma_m16n8k16_naive<br/>mma/basic/hgemm_mma.cu"]
        MMA_Warp["hgemm_mma_m16n8k16_mma2x4_warp4x4<br/>Warp tiling 4x4"]
        MMA_Stages["hgemm_mma_m16n8k16_mma2x4_warp4x4_stages_dsmem<br/>Multi-stage"]
        MMA_Warp2["hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem<br/>Warp 4x4x2"]
        MMA_Swizzle["hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem_swizzle<br/>SMEM swizzle"]
        MMA_TN["hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem_tn_swizzle_x4<br/>TN layout + swizzle"]
    end
    
    subgraph "CuTe/CUTLASS Track (Abstract)"
        CuTe["hgemm_mma_stages_block_swizzle_tn_cute<br/>cutlass/hgemm_mma_stage_tn_cute.cu<br/>Swizzle<3,3,3> + Block Swizzle"]
    end
    
    subgraph "Reference Implementation"
        cuBLAS_NN["hgemm_cublas_tensor_op_nn<br/>cublas/hgemm_cublas.cu<br/>NN layout"]
        cuBLAS_TN["hgemm_cublas_tensor_op_tn<br/>TN layout"]
    end
    
    PyTorch --> PyBind
    PyBind --> Naive
    PyBind --> WMMA_Naive
    PyBind --> MMA_Naive
    PyBind --> CuTe
    PyBind --> cuBLAS_NN
    PyBind --> cuBLAS_TN
    
    Naive --> Sliced --> Tiled --> Vectorized --> BCF --> DBuf --> Async
    WMMA_Naive --> WMMA_MMA --> WMMA_Warp --> WMMA_Stages --> WMMA_Swizzle
    MMA_Naive --> MMA_Warp --> MMA_Stages --> MMA_Warp2 --> MMA_Swizzle --> MMA_TN
    
    WMMA_Swizzle -.achieves 95-98%.-> cuBLAS_NN
    MMA_TN -.achieves 98-100%.-> cuBLAS_TN
    CuTe -.achieves 98-100%.-> cuBLAS_TN
```

**Implementation Statistics:**
| Track | Kernel Count | Best Performance | Layout Support |
|-------|--------------|------------------|----------------|
| CUDA Cores | 8 kernels | Baseline (~30% cuBLAS) | NN |
| WMMA API | 10+ variants | 95-98% cuBLAS | NN |
| MMA PTX | 15+ variants | 98-100% cuBLAS | NN, TN |
| CuTe/CUTLASS | 1 kernel | 98-100% cuBLAS | TN |

Sources: [kernels/hgemm/pybind/hgemm.cc:1-182](), [kernels/hgemm/README.md:39-80](), [kernels/hgemm/tools/utils.py:19-33]()

## Optimization Progression Overview

The HGEMM optimization journey follows a systematic progression, introducing one optimization at a time to demonstrate its individual impact. Each step builds on the previous, culminating in production-quality implementations.

```mermaid
graph LR
    subgraph "Phase 1: Foundation"
        P1_1["Naive<br/>Global mem only"]
        P1_2["Sliced K<br/>Block tiling BM×BK"]
        P1_3["Thread Tiling<br/>8×8 per thread"]
    end
    
    subgraph "Phase 2: Memory Optimization"
        P2_1["Vectorization<br/>f16x4/f16x8"]
        P2_2["128-bit Pack<br/>Coalesced access"]
        P2_3["SMEM + Padding<br/>Bank conflict mitigation"]
        P2_4["Double Buffer<br/>Overlap compute/memory"]
    end
    
    subgraph "Phase 3: Async & Pipeline"
        P3_1["Async Copy<br/>cp.async"]
        P3_2["Multi-Stage<br/>2/3/4 stages"]
    end
    
    subgraph "Phase 4: Tensor Cores"
        P4_1["WMMA m16n16k16<br/>High-level API"]
        P4_2["MMA m16n8k16<br/>PTX instructions"]
        P4_3["Tile MMA/Warp<br/>mma2x4, warp4x4"]
    end
    
    subgraph "Phase 5: Advanced"
        P5_1["Block Swizzle<br/>L2 cache friendly"]
        P5_2["Warp Swizzle<br/>Better occupancy"]
        P5_3["SMEM Swizzle<br/>Bank conflict free"]
        P5_4["CuTe Abstraction<br/>Layout composability"]
    end
    
    P1_1 --> P1_2 --> P1_3
    P1_3 --> P2_1 --> P2_2 --> P2_3 --> P2_4
    P2_4 --> P3_1 --> P3_2
    P3_2 --> P4_1
    P3_2 --> P4_2
    P4_1 --> P4_3
    P4_2 --> P4_3
    P4_3 --> P5_1 --> P5_2 --> P5_3 --> P5_4
```

**Optimization Impact Table:**

| Optimization | Technique | Performance Gain | Implementation |
|--------------|-----------|------------------|----------------|
| Naive | Direct global memory access | Baseline | `hgemm_naive_f16` |
| Block Tiling | Partition M,N,K into blocks | 2-3x | `hgemm_sliced_k_f16` |
| Thread Tiling | Each thread computes 8×8 tile | 1.5-2x | `hgemm_t_8x8_sliced_k_f16x4` |
| Vectorization | Load/store 4-8 elements at once | 1.3-1.5x | `f16x4`, `f16x8` variants |
| 128-bit Packing | Aligned memory transactions | 1.2-1.3x | `f16x8_pack` variants |
| SMEM Padding | Avoid bank conflicts | 1.1-1.2x | `_bcf` variants |
| Double Buffering | Hide memory latency | 1.2-1.4x | `_dbuf` variants |
| Async Copy | `cp.async` for prefetch | 1.1-1.2x | `_async` variants |
| Multi-Stage Pipeline | Overlap more iterations | 1.2-1.5x | `stages=2/3/4` |
| Tensor Cores (WMMA) | 16×16×16 matrix ops | 8-10x vs CUDA | `hgemm_wmma_*` |
| Tensor Cores (MMA) | 16×8×16 PTX control | 8-12x vs CUDA | `hgemm_mma_*` |
| MMA Tiling | Multiple MMA ops per thread | 1.3-1.6x | `mma2x4`, `mma4x2` |
| Warp Tiling | Multiple warps cooperate | 1.2-1.4x | `warp2x4`, `warp4x4` |
| Block Swizzle | Improve L2 hit rate | 1.1-1.3x | `BlockSwizzle=true` |
| SMEM Swizzle | Eliminate bank conflicts | 1.1-1.2x | `Swizzle<3,3,3>` |

Sources: [kernels/hgemm/README.md:256-359](), [kernels/hgemm/hgemm.py:469-756]()

## WMMA Tensor Core Implementations

WMMA (Warp Matrix Multiply Accumulate) provides a high-level C++ API for Tensor Cores using the `m16n16k16` tile shape. Each WMMA instruction computes a 16×16 output using 16×16 and 16×16 input matrices with a K dimension of 16.

### WMMA API Structure

```mermaid
graph TB
    subgraph "WMMA Fragment Types"
        FragA["wmma::fragment<br/>matrix_a, 16, 16, 16, half>"]
        FragB["wmma::fragment<br/>matrix_b, 16, 16, 16, half>"]
        FragAcc["wmma::fragment<br/>accumulator, 16, 16, 16, half>"]
    end
    
    subgraph "WMMA Operations"
        LoadA["wmma::load_matrix_sync<br/>Load A from SMEM"]
        LoadB["wmma::load_matrix_sync<br/>Load B from SMEM"]
        MMA["wmma::mma_sync<br/>C = A × B + C"]
        Store["wmma::store_matrix_sync<br/>Store C to SMEM/GMEM"]
    end
    
    subgraph "WMMA Tiling Strategies"
        MMA4x2["mma4x2: 4 WMMA in M, 2 in N<br/>Tile: 64×32"]
        Warp2x4["warp2x4: 2 warps in M, 4 in N<br/>Block: 128×128"]
        Warp4x4["warp4x4: 4 warps in M, 4 in N<br/>Block: 256×256"]
    end
    
    LoadA --> FragA
    LoadB --> FragB
    FragA --> MMA
    FragB --> MMA
    FragAcc --> MMA
    MMA --> FragAcc
    FragAcc --> Store
    
    MMA4x2 --> Warp2x4
    MMA4x2 --> Warp4x4
```

### WMMA Kernel Variants

**Basic WMMA Kernels:**
- `hgemm_wmma_m16n16k16_naive`: Single WMMA per thread, no tiling
  - Location: [kernels/hgemm/wmma/hgemm_wmma.cu:1-150]()
  - Block size: 16×16, one warp
  
- `hgemm_wmma_m16n16k16_mma4x2`: 4×2 WMMA tiling per thread
  - Each thread computes 64×32 output tile using 8 WMMA operations
  - Location: [kernels/hgemm/wmma/hgemm_wmma.cu:151-300]()

**Warp-Tiled WMMA Kernels:**
- `hgemm_wmma_m16n16k16_mma4x2_warp2x4`: MMA 4×2, Warp 2×4
  - Block tile: 128×128, uses 8 warps (256 threads)
  - Each warp handles 64×32, total 128×128 per block
  - Location: [kernels/hgemm/wmma/hgemm_wmma.cu:301-450]()

- `hgemm_wmma_m16n16k16_mma4x4_warp4x4`: MMA 4×4, Warp 4×4
  - Block tile: 256×256, uses 16 warps (512 threads)
  - Better for large matrices, higher SM utilization
  - Location: [kernels/hgemm/wmma/hgemm_wmma.cu:451-600]()

**Multi-Stage Pipeline WMMA:**
- `hgemm_wmma_m16n16k16_mma4x2_warp2x4_stages`: Configurable pipeline depth
  - Parameters: `stages=2/3/4`, `swizzle=true/false`, `swizzle_stride`
  - Uses double/triple/quadruple shared memory buffering
  - Location: [kernels/hgemm/wmma/hgemm_wmma_stage.cu:1-400]()

**Performance Characteristics:**
| Kernel Variant | Block Size | Warps | Stages | SMEM (bytes) | Performance (% cuBLAS) |
|----------------|------------|-------|--------|--------------|------------------------|
| `mma4x2_warp2x4` | 128×128×32 | 8 | 1 | 16384 | 90-93% |
| `mma4x2_warp2x4_stages(2)` | 128×128×32 | 8 | 2 | 32768 | 93-96% |
| `mma4x2_warp2x4_stages_dsmem(2)` | 128×128×32 | 8 | 2 | 32768 | 95-98% |
| `mma4x4_warp4x4_stages_dsmem(3)` | 256×256×32 | 16 | 3 | 98304 | 95-98% |

Sources: [kernels/hgemm/wmma/hgemm_wmma.cu](), [kernels/hgemm/wmma/hgemm_wmma_stage.cu](), [kernels/hgemm/pybind/hgemm.cc:46-79](), [kernels/hgemm/hgemm.py:494-641]()

## MMA PTX Implementations

MMA (Matrix Multiply Accumulate) PTX instructions provide low-level control over Tensor Cores using the `m16n8k16` tile shape. This gives more flexibility than WMMA at the cost of more complex programming.

### MMA PTX Instruction Details

```mermaid
graph TB
    subgraph "MMA PTX Registers"
        RegA["Register A<br/>4×half (8 bytes)<br/>Holds 16×16 A tile"]
        RegB["Register B<br/>2×half (4 bytes)<br/>Holds 16×8 B tile"]
        RegC["Register C<br/>4×half (8 bytes)<br/>Holds 16×8 C accumulator"]
    end
    
    subgraph "MMA PTX Instruction"
        PTX["mma.sync.aligned.m16n8k16.row.col.f16.f16.f16.f16<br/>d, a, b, c"]
    end
    
    subgraph "Memory Layout"
        SMEM_A["Shared Memory A<br/>ldmatrix.sync.aligned.x4<br/>Load 16×16 into 4 regs"]
        SMEM_B["Shared Memory B<br/>ldmatrix.sync.aligned.x2<br/>Load 16×8 into 2 regs"]
    end
    
    subgraph "MMA Tiling Pattern"
        Tile["m16n8k16 atomic tile<br/>1 MMA = 16×8 output"]
        MMA2x4["mma2x4: 2 in M, 4 in N<br/>Thread tile: 32×32"]
        Warp4x4["warp4x4: 4 warps M, 4 N<br/>Block tile: 128×128"]
        Warp4x4x2["warp4x4x2: depth 2<br/>Block tile: 128×256"]
    end
    
    SMEM_A --> RegA
    SMEM_B --> RegB
    RegA --> PTX
    RegB --> PTX
    RegC --> PTX
    PTX --> RegC
    
    Tile --> MMA2x4 --> Warp4x4 --> Warp4x4x2
```

### MMA Kernel Hierarchy

**Basic MMA Kernels (NN Layout):**

1. `hgemm_mma_m16n8k16_naive`
   - Single MMA instruction per thread
   - Location: [kernels/hgemm/mma/basic/hgemm_mma.cu:1-200]()
   - No tiling, minimal shared memory

2. `hgemm_mma_m16n8k16_mma2x4_warp4x4`
   - MMA tiling: 2×4 (thread computes 32×32)
   - Warp tiling: 4×4 (block computes 128×128)
   - Location: [kernels/hgemm/mma/basic/hgemm_mma.cu:201-450]()

**Multi-Stage MMA Kernels:**

3. `hgemm_mma_m16n8k16_mma2x4_warp4x4_stages_dsmem`
   - Adds multi-stage pipeline (2/3/4 stages)
   - Dynamic shared memory allocation
   - Location: [kernels/hgemm/mma/basic/hgemm_mma_stage.cu:1-500]()

4. `hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem`
   - Extends warp tiling to 4×4×2 (128×256 block)
   - Better occupancy for large N
   - Location: [kernels/hgemm/mma/basic/hgemm_mma_stage.cu:501-800]()

**SMEM Swizzle MMA Kernels (NN Layout):**

5. `hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem_swizzle`
   - Adds shared memory swizzling to eliminate bank conflicts
   - Uses permuted addressing: `swizzle_permuted_j`
   - Location: [kernels/hgemm/mma/swizzle/hgemm_mma_stage_swizzle.cu:1-600]()
   - Achieves ~98% of cuBLAS on NN layout

**TN Layout MMA Kernels:**

6. `hgemm_mma_m16n8k16_mma2x4_warp4x4_stages_dsmem_tn`
   - Optimized for TN layout (A row-major, B column-major)
   - Uses different shared memory layout
   - Location: [kernels/hgemm/mma/basic/hgemm_mma_stage_tn.cu:1-500]()

7. `hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem_tn_swizzle_x4`
   - TN layout with SMEM swizzle and 4x unrolling
   - Peak performance: 98-100% of cuBLAS
   - Location: [kernels/hgemm/mma/swizzle/hgemm_mma_stage_tn_swizzle_x4.cu:1-700]()

**MMA Kernel Performance Comparison:**

| Kernel | Layout | Block Size | Stages | SMEM Swizzle | Performance |
|--------|--------|------------|--------|--------------|-------------|
| `naive` | NN | 16×8 | 1 | No | ~5% |
| `mma2x4_warp4x4` | NN | 128×128 | 1 | No | ~60% |
| `mma2x4_warp4x4_stages_dsmem(2)` | NN | 128×128 | 2 | No | ~85% |
| `mma2x4_warp4x4x2_stages_dsmem(4)` | NN | 128×256 | 4 | No | ~90% |
| `mma2x4_warp4x4x2_stages_dsmem_swizzle(4)` | NN | 128×256 | 4 | Yes | ~98% |
| `mma2x4_warp4x4_stages_dsmem_tn(3)` | TN | 128×128 | 3 | No | ~92% |
| `mma2x4_warp4x4x2_stages_dsmem_tn_swizzle_x4(4)` | TN | 128×256 | 4 | Yes | ~98-100% |

Sources: [kernels/hgemm/mma/basic/hgemm_mma.cu](), [kernels/hgemm/mma/basic/hgemm_mma_stage.cu](), [kernels/hgemm/mma/basic/hgemm_mma_stage_tn.cu](), [kernels/hgemm/mma/swizzle/hgemm_mma_stage_swizzle.cu](), [kernels/hgemm/mma/swizzle/hgemm_mma_stage_tn_swizzle_x4.cu]()

## CuTe/CUTLASS Implementations

The CuTe (CUTLASS Utilities for Tensor Elements) implementation uses CUTLASS v3.5.1's layout algebra and collective operations to achieve clean, composable Tensor Core programming. This implementation targets TN layout exclusively.

### CuTe Kernel Structure

The `hgemm_mma_stages_block_swizzle_tn_cute` kernel in [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu]() demonstrates CUTLASS/CuTe's approach:

```mermaid
graph TB
    subgraph "CuTe Layout Abstractions"
        TensorA["Tensor A<br/>make_tensor(Aptr, shape(m,k), stride(k,1))"]
        TensorB["Tensor B<br/>make_tensor(Bptr, shape(n,k), stride(k,1))"]
        TensorC["Tensor C<br/>make_tensor(Dptr, shape(m,n), stride(n,1))"]
    end
    
    subgraph "CuTe Tiling"
        LocalTileA["local_tile(A, (BM,BK), (iy,_))"]
        LocalTileB["local_tile(B, (BN,BK), (ix,_))"]
        LocalTileC["local_tile(C, (BM,BN), (iy,ix))"]
    end
    
    subgraph "CuTe Memory Hierarchy"
        GMEM["Global Memory Tensors"]
        SMEM_Layout["SmemLayoutA/B<br/>tile_to_shape(SmemLayoutAtom, (BM,BK,Stages))"]
        SMEM_Swizzle["Swizzle<3,3,3><br/>Bank conflict elimination"]
        REG["Register Fragments<br/>partition_fragment_A/B/C"]
    end
    
    subgraph "CuTe Copy Operations"
        G2S["G2SCopyA/B<br/>SM80_CP_ASYNC_CACHEGLOBAL<br/>TiledCopy(32x4 threads, 1x8 values)"]
        S2R["S2RCopyAtomA/B<br/>SM75_U32x4_LDSM_N<br/>ldmatrix.sync.aligned"]
        R2S["R2SCopyAtomC<br/>UniversalCopy<int>"]
        S2G["S2GCopyC<br/>UniversalCopy<uint128_t>"]
    end
    
    subgraph "CuTe MMA"
        MMA_OP["SM80_16x8x16_F16F16F16F16_TN"]
        TiledMMA["TiledMMA<br/>MMA_Atom<MMA_OP><br/>Repeat(2,2,1)<br/>Permutations(32,32,16)"]
    end
    
    TensorA --> LocalTileA
    TensorB --> LocalTileB
    TensorC --> LocalTileC
    
    LocalTileA --> GMEM
    LocalTileB --> GMEM
    GMEM --> G2S
    G2S --> SMEM_Layout
    SMEM_Layout --> SMEM_Swizzle
    SMEM_Swizzle --> S2R
    S2R --> REG
    REG --> TiledMMA
    TiledMMA --> REG
    REG --> R2S
    R2S --> S2G
```

### Key CuTe Components

**Layout Definitions** [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:217-248]():
```cpp
// Block sizes
auto BM = Int<128>{};
auto BN = Int<256>{};
auto BK = Int<32>{};
auto KStage = Int<2>{};  // 2-stage pipeline

// SMEM layout with Swizzle<3,3,3> for bank conflict elimination
using SmemLayoutAtom = decltype(composition(
    Swizzle<3, 3, 3>{},
    make_layout(make_shape(Int<8>{}, Int<BK>{}),
                make_stride(Int<BK>{}, Int<1>{}))));
using SmemLayoutA = decltype(tile_to_shape(
    SmemLayoutAtom{}, make_shape(Int<BM>{}, Int<BK>{}, Int<KStage>{})));
using SmemLayoutB = decltype(tile_to_shape(
    SmemLayoutAtom{}, make_shape(Int<BN>{}, Int<BK>{}, Int<KStage>{})));
```

**MMA Configuration** [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:250-278]():
```cpp
// MMA m16n8k16 PTX instruction
using mma_op = SM80_16x8x16_F16F16F16F16_TN;
using mma_traits = MMA_Traits<mma_op>;
using mma_atom = MMA_Atom<mma_traits>;

// Tiling: 2x2x1 repeat of 16x8x16 MMA
static constexpr int kMmaEURepeatM = 2;  // 32 in M
static constexpr int kMmaEURepeatN = 2;  // 32 in N
static constexpr int kMmaEURepeatK = 1;  // 16 in K

// TiledMMA: 4 warps (2x2 warp layout)
using MMA_EU_RepeatT = decltype(make_layout(
    make_shape(Int<2>{}, Int<2>{}, Int<1>{})));
using MMA_P_T = Tile<Int<32>, Int<32>, Int<16>>;
using MMA = decltype(make_tiled_mma(mma_atom{}, MMA_EU_RepeatT{}, MMA_P_T{}));
```

**Copy Operations** [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:281-320]():
```cpp
// Global to Shared: cp.async with 128-bit loads
using g2s_copy_op = SM80_CP_ASYNC_CACHEGLOBAL<cute::uint128_t>;
using G2SCopyA = decltype(make_tiled_copy(
    g2s_copy_atom{},
    make_layout(make_shape(Int<32>{}, Int<4>{}),    // 32x4 threads
                make_stride(Int<4>{}, Int<1>{})),
    make_layout(make_shape(Int<1>{}, Int<8>{}))));  // 1x8 values per thread

// Shared to Register: ldmatrix
using s2r_copy_op = SM75_U32x4_LDSM_N;
using S2RCopyAtomA = Copy_Atom<Copy_Traits<s2r_copy_op>, T>;

// Register to Shared to Global epilogue
using R2SCopyAtomC = Copy_Atom<UniversalCopy<int>, T>;
using S2GCopyAtomC = Copy_Atom<UniversalCopy<cute::uint128_t>, T>;
```

**Block Swizzle Configuration** [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:362-369]():
```cpp
int BX = (N + BN - 1) / BN;
int BY = (M + BM - 1) / BM;
// Block swizzle across N dimension with configurable stride
int BZ = BlockSwizzle ? (N + (swizzle_stride) - 1) / (swizzle_stride) : 1;
BX = BlockSwizzle ? (BX + BZ - 1) / BZ : BX;

dim3 block(size(MMA{}));  // 128 threads (4 warps)
dim3 grid(BX, BY, BZ);
```

### CuTe Kernel Invocation

The kernel is launched via wrapper function [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:211-397]():

```cpp
template <typename T, const int Stages = 2, const bool BlockSwizzle = false>
void launch_hgemm_mma_stages_block_swizzle_tn_cute(
    T *a, T *b, T *c, int M, int N, int K, int swizzle_stride);
```

Called from PyTorch binding as [kernels/hgemm/pybind/hgemm.cc:112-114]():
```cpp
void hgemm_mma_stages_block_swizzle_tn_cute(
    torch::Tensor a, torch::Tensor b, torch::Tensor c,
    int stages, bool swizzle, int swizzle_stride);
```

**CuTe Implementation Advantages:**
- **Composable Layouts**: `composition(Swizzle<3,3,3>{}, base_layout)` for bank conflict elimination
- **Type-Safe Tiling**: Compile-time shape/stride verification
- **Collective Operations**: `make_tiled_copy` generates efficient multi-thread copy patterns
- **Hardware Abstraction**: Same code structure works across different Tensor Core generations
- **Register Reuse**: Epilogue reuses SMEM from prologue via `make_tensor(sA.data(), SmemLayoutC{})`

**Performance**: Achieves 116-117 TFLOPS on NVIDIA L20 (98-100% of cuBLAS 114 TFLOPS)

Sources: [kernels/hgemm/cutlass/hgemm_mma_stage_tn_cute.cu:1-450](), [kernels/hgemm/makefile:1-18](), [kernels/hgemm/tools/utils.py:94-99]()

## Performance Benchmarking and Analysis

### Benchmarking Infrastructure

The HGEMM library includes comprehensive benchmarking tools for both Python and C++ environments.

**Python Benchmarking** [kernels/hgemm/hgemm.py:211-330]():
- Function: `run_benchmark(perf_func, a, b, tag, out, stages, swizzle, swizzle_stride, ...)`
- Warmup iterations: configurable (default 2)
- Benchmark iterations: configurable (default 10)
- TFLOPS calculation: `(2 * M * N * K) * 1e-12 / mean_time_secs`
- Dynamic block swizzle stride selection [kernels/hgemm/hgemm.py:198-208]()

**C++ Benchmarking** [kernels/hgemm/utils/utils.h:7-91]():
- Templates for direct kernel performance measurement
- Error checking against cuBLAS reference [kernels/hgemm/utils/utils.h:94-278]()
- Supports both NN and TN layouts

**Benchmark Command Examples:**
```bash
# Test all MMA kernels with performance plotting
python3 hgemm.py --mma-all --plot --topk 8

# Test CuTe + default MMA kernels
python3 hgemm.py --cute-tn --mma --plot

# Test specific MNK configuration
python3 hgemm.py --M 16384 --N 16384 --K 8192 --i 10 --mma

# C++ binary benchmarking
make
./hgemm_cute.bin
./hgemm_mma_stage.bin
./hgemm_cublas.bin
```

Sources: [kernels/hgemm/hgemm.py:419-451](), [kernels/hgemm/README.md:100-186]()

### Device Performance Results

**NVIDIA L20 (119.5 TFLOPS FP16 Tensor Cores)**

| Algorithm | MNK | Performance | % cuBLAS |
|-----------|-----|-------------|----------|
| cuBLAS TN | 16384³ | 114.7 TFLOPS | 100% |
| CuTe TN (stage=2, swizzle) | 16384³ | 116.3 TFLOPS | 101% |
| MMA NN (mma2x4_warp4x4x2, stage=2) | 16384³ | 114.8 TFLOPS | 100% |
| WMMA NN (mma4x2_warp2x4, stage=2) | 16384³ | 113.5 TFLOPS | 99% |

Detailed L20 results from C++ benchmark [kernels/hgemm/README.md:157-186]():
```
# CuTe HGEMM TN, STAGES=2, SMEM SWIZZLE=<3,3,3>, BLOCK SWIZZLE=2048
M N K =  15360  15360  15360, AVG Performance =   116.3717 Tflops
M N K =  15616  15616  15616, AVG Performance =   117.2858 Tflops
M N K =  15872  15872  15872, AVG Performance =   116.8485 Tflops
M N K =  16128  16128  16128, AVG Performance =   116.5161 Tflops
M N K =  16384  16384  16384, AVG Performance =   116.2620 Tflops

# MMA16816 HGEMM NN, MMA=2x4, WARP=4x4x2, STAGES=2, BLOCK SWIZZLE=2048
M N K =  15360  15360  15360, AVG Performance =   114.9017 Tflops
M N K =  15616  15616  15616, AVG Performance =   115.1739 Tflops
M N K =  15872  15872  15872, AVG Performance =   114.7305 Tflops
M N K =  16128  16128  16128, AVG Performance =   115.0064 Tflops
M N K =  16384  16384  16384, AVG Performance =   114.7785 Tflops
```

**NVIDIA RTX 4090 (330 TFLOPS FP16 Tensor Cores)**

Key findings from [kernels/hgemm/README.md:218-236]():
- WMMA (m16n16k16) outperforms MMA (m16n8k16) on Ada architecture
- Large matrices (MNK ≥ 8192): WMMA achieves 95-99% of cuBLAS
- Small matrices (MNK < 8192): MMA performs slightly better
- Peak performance: ~320 TFLOPS (97% of hardware peak)

**NVIDIA RTX 3080 Laptop (Ampere, Windows WSL2)**

Configuration [kernels/hgemm/README.md:238-250]():
- Best kernel: `wmma4x4_warp4x4` with block swizzle
- Performance: Matches or exceeds cuBLAS in most cases
- Optimization: 16 WMMA ops (4×4), 64×64 warp tile

### Performance Analysis Patterns

```mermaid
graph LR
    subgraph "Performance Factors"
        F1["Block Size<br/>Affects occupancy"]
        F2["Pipeline Depth<br/>Hides latency"]
        F3["SMEM Swizzle<br/>Eliminates conflicts"]
        F4["Block Swizzle<br/>Improves L2 hit rate"]
        F5["Warp Tiling<br/>Better reuse"]
    end
    
    subgraph "Performance Impact by Matrix Size"
        Small["Small (M,N,K < 4096)<br/>MMA better<br/>Less data reuse"]
        Medium["Medium (4096 ≤ MNK ≤ 8192)<br/>WMMA competitive<br/>Balanced"]
        Large["Large (MNK > 8192)<br/>WMMA/CuTe best<br/>High reuse, L2 matters"]
    end
    
    subgraph "Architecture Differences"
        Ampere["Ampere (SM80)<br/>RTX 3080<br/>WMMA + block swizzle"]
        Ada["Ada (SM89)<br/>RTX 4090<br/>WMMA preferred"]
        Hopper["Hopper (SM90)<br/>L20/H100<br/>CuTe + swizzle best"]
    end
    
    F1 --> Large
    F2 --> Medium
    F3 --> Large
    F4 --> Large
    F5 --> Large
    
    Ampere --> WMMA_Perf["95-98% cuBLAS"]
    Ada --> WMMA_Perf
    Hopper --> CuTe_Perf["98-100% cuBLAS"]
```

**Key Performance Insights:**

1. **Pipeline Depth Trade-off**: 
   - Stages=2: Best for most cases, 32KB SMEM
   - Stages=3: +5-10% for large K, 48KB SMEM
   - Stages=4: Diminishing returns, 64KB SMEM

2. **Block Swizzle Impact**:
   - Most effective for N > 8192
   - Swizzle stride = N/4 or N/8 optimal
   - Improves L2 cache hit rate by 20-30%

3. **SMEM Swizzle Benefits**:
   - Eliminates bank conflicts completely
   - ~10-15% speedup on TN layout
   - Essential for 98%+ cuBLAS performance

4. **Warp Configuration**:
   - 4×4 warp layout: Best for square matrices
   - 2×4 warp layout: Better for wide matrices (N > M)
   - 4×4×2 depth: Optimal for very large N

Sources: [kernels/hgemm/README.md:189-250](), [README.md:76-91](), [kernels/hgemm/hgemm.py:332-417]()

## Integration and Usage

### PyTorch Integration

The HGEMM kernels are exposed via PyTorch bindings, allowing seamless integration with PyTorch workflows.

**Installation** [kernels/hgemm/README.md:100-109]():
```bash
cd kernels/hgemm
git submodule update --init --recursive --force  # Fetch CUTLASS
python3 setup.py bdist_wheel && cd dist && python3 -m pip install *.whl
```

**Python Usage Example:**
```python
import torch
import toy_hgemm as hgemm

# Allocate tensors
M, N, K = 4096, 4096, 4096
a = torch.randn((M, K), dtype=torch.half, device='cuda')
b = torch.randn((K, N), dtype=torch.half, device='cuda')  # Row major
c = torch.zeros((M, N), dtype=torch.half, device='cuda')

# NN layout (both A and B row major)
hgemm.hgemm_mma_m16n8k16_mma2x4_warp4x4x2_stages_dsmem(
    a, b, c, stages=2, swizzle=True, swizzle_stride=2048)

# TN layout (A row major, B column major)
b_col = b.t().contiguous()  # Convert to column major
hgemm.hgemm_mma_stages_block_swizzle_tn_cute(
    a, b_col, c, stages=2, swizzle=True, swizzle_stride=2048)
```

**Available API Functions** [kernels/hgemm/pybind/hgemm.cc:124-182]():
All kernels follow the pattern:
```python
hgemm.kernel_name(a: torch.Tensor, b: torch.Tensor, c: torch.Tensor, 
                  [stages: int, swizzle: bool, swizzle_stride: int])
```

### Build System Integration

**CMake/Setup Integration** [kernels/hgemm/tools/utils.py:44-99]():
- Compiler flags: `-O3 -std=c++17 --use_fast_math`
- CUTLASS include paths automatically configured
- PTX flags: `--expt-relaxed-constexpr --expt-extended-lambda`
- Architecture-specific compilation: `TORCH_CUDA_ARCH_LIST` environment variable

**Makefile Targets** [kernels/hgemm/makefile:9-18]():
```bash
make                    # Build all default targets
make cute_89            # CuTe for SM89 (Ada)
make mma_80_swizzle     # MMA with swizzle for SM80 (Ampere)
make cute_80_debug      # CuTe debug build for SM80
```

**Development Workflow:**
1. Modify kernel source files
2. Force rebuild: `python3 hgemm.py --force-build`
3. Or use JIT compilation: kernels auto-compile on first use
4. Profile with: `python3 hgemm.py --verbose --show-all-info`

Sources: [kernels/hgemm/tools/utils.py:110-157](), [kernels/hgemm/makefile:1-81](), [kernels/hgemm/hgemm.py:1-17]()

---

