<!-- source: DeepWiki mcp.deepwiki.com · repo xlite-dev/LeetCUDA · page 2 FlashAttention Implementations · fetched 2026-11-17 -->

# FlashAttention Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kernels/flash-attn/README.md](kernels/flash-attn/README.md)
- [kernels/flash-attn/flash_attn_mma.py](kernels/flash-attn/flash_attn_mma.py)
- [kernels/flash-attn/pybind/flash_attn.cc](kernels/flash-attn/pybind/flash_attn.cc)

</details>



This page documents the FlashAttention-2 implementations using MMA (Matrix Multiply-Accumulate) PTX instructions in the LeetCUDA repository. These implementations are educational CUDA kernels designed to demonstrate progressive optimization techniques for attention mechanisms, achieving competitive or superior performance to official FlashAttention-2 for certain configurations.

**Scope**: This page covers the custom MMA-based FlashAttention implementations, their optimization variants, and performance characteristics. For the FFPA (Faster Flash Prefill Attention) variants supporting larger head dimensions (D>256), see the external [ffpa-attn](https://github.com/xlite-dev/ffpa-attn) repository. For general kernel library documentation, see [#4](#4). For HGEMM implementations using similar Tensor Core techniques, see [#3](#3).

## Implementation Architecture

The FlashAttention implementations follow a hierarchical optimization strategy, progressing from basic Split-KV to advanced tiling techniques. All variants use MMA PTX instructions (`m16n8k16` tiles) for Tensor Core acceleration.

```mermaid
graph TB
    subgraph "FlashAttention Implementation Hierarchy"
        BASE["Base FlashAttention Algorithm<br/>Tiled attention computation"]
        
        SPLIT_KV["Split-KV Strategy<br/>flash_attn_mma_stages_split_kv_kernel"]
        SPLIT_Q["Split-Q Strategy<br/>flash_attn_mma_stages_split_q_kernel"]
        
        SHARE_KV["Shared KV SMEM<br/>flash_attn_mma_stages_split_q_shared_kv_kernel<br/>1/2 SRAM vs FA2"]
        SHARE_QKV["Shared QKV SMEM<br/>flash_attn_mma_stages_split_q_shared_qkv_kernel<br/>1/4 SRAM vs FA2"]
        
        TILE_QK["QK Tiling<br/>flash_attn_mma_stages_split_q_tiling_qk_kernel<br/>O(16×d) SRAM"]
        TILE_QKV["QKV Tiling<br/>flash_attn_mma_stages_split_q_tiling_qkv_kernel<br/>O(Br×16) SRAM"]
        
        BASE --> SPLIT_KV
        BASE --> SPLIT_Q
        
        SPLIT_Q --> SHARE_KV
        SPLIT_Q --> SHARE_QKV
        SPLIT_Q --> TILE_QK
        SPLIT_Q --> TILE_QKV
        
        subgraph "Cross-Cutting Optimizations"
            SWIZZLE["SMEM Swizzling<br/>Q/QK/QKV variants"]
            PRECISION["Precision Variants<br/>F16/F32 accumulation"]
            STAGES["Pipeline Stages<br/>1-stage / 2-stage"]
        end
        
        SHARE_KV -.applies.-> SWIZZLE
        SHARE_QKV -.applies.-> SWIZZLE
        TILE_QK -.applies.-> SWIZZLE
        TILE_QKV -.applies.-> SWIZZLE
        
        SHARE_KV -.applies.-> PRECISION
        SHARE_QKV -.applies.-> PRECISION
        TILE_QK -.applies.-> PRECISION
        TILE_QKV -.applies.-> PRECISION
        
        SPLIT_KV -.applies.-> STAGES
        SPLIT_Q -.applies.-> STAGES
        SHARE_KV -.applies.-> STAGES
        SHARE_QKV -.applies.-> STAGES
    end
    
    subgraph "Performance Targets"
        FA2["FlashAttention-2<br/>37-163 TFLOPS<br/>D≤256"]
        SDPA["SDPA EA<br/>16-85 TFLOPS<br/>D>256"]
        TARGET1["This Repo<br/>48-224 TFLOPS<br/>D≤256 ~1.5x FA2"]
        TARGET2["ffpa-attn<br/>39-200 TFLOPS<br/>D>256 ~1.8-3x SDPA"]
    end
    
    SHARE_QKV -.achieves.-> TARGET1
    TILE_QKV -.achieves.-> TARGET2
```

**Sources**: [README.md:92-118](), [kernels/flash-attn/README.md:1-195](), [kernels/flash-attn/flash_attn_mma.py:82-139]()

## Kernel Implementations Overview

The repository contains multiple FlashAttention kernel variants organized by optimization strategy and implementation location.

| Kernel Function | Head Dim Support | SRAM Complexity | Key Feature |
|:----------------|:-----------------|:----------------|:------------|
| `flash_attn_mma_stages_split_kv_kernel` | D≤128 | O(4×Br×d) | Basic Split-KV, slower baseline |
| `flash_attn_mma_stages_split_q_kernel` | D≤128 | O(4×Br×d) | Split-Q, faster than Split-KV |
| `flash_attn_mma_stages_split_q_shared_kv_kernel` | D≤256 | O(2×Br×d) | Shared KV memory, 1/2 SRAM |
| `flash_attn_mma_stages_split_q_shared_qkv_kernel` | D≤256 | O(Br×d) | Fully shared QKV, 1/4 SRAM |
| `flash_attn_mma_stages_split_q_tiling_qk_kernel` | D≤1024 | O(16×d) | QK tiling, reduces Q SRAM |
| `flash_attn_mma_stages_split_q_tiling_qkv_kernel` | D≤1024 | O(Br×16) | Full QKV tiling, near O(1) |

**Sources**: [README.md:121-195](), [kernels/flash-attn/README.md:43-105](), [kernels/flash-attn/pybind/flash_attn.cc:8-56]()

## Split Strategies: KV vs Q

The fundamental difference between Split-KV and Split-Q strategies lies in how work is distributed across MMA warps.

### Split-KV Strategy (FlashAttention-1 Style)

The Split-KV strategy splits all Q, K, V matrices across MMA warps, with each warp processing a subset of both queries and keys.

```mermaid
graph LR
    subgraph "Split-KV Work Distribution"
        QKV_INPUT["Q, K, V Inputs<br/>[B,H,N,D]"]
        
        subgraph "MMA Tiling: 2x4 Warps"
            WARP00["Warp 0,0<br/>Q[0:32]×K[0:16]"]
            WARP01["Warp 0,1<br/>Q[0:32]×K[16:32]"]
            WARP02["Warp 0,2<br/>Q[0:32]×K[32:48]"]
            WARP03["Warp 0,3<br/>Q[0:32]×K[48:64]"]
            WARP10["Warp 1,0<br/>Q[32:64]×K[0:16]"]
            WARP11["Warp 1,1<br/>Q[32:64]×K[16:32]"]
            WARP12["Warp 1,2<br/>Q[32:64]×K[32:48]"]
            WARP13["Warp 1,3<br/>Q[32:64]×K[48:64]"]
        end
        
        COMM["Inter-Warp Communication<br/>SMEM + Warp Shuffle<br/>for final reduction"]
        
        OUTPUT["Output O<br/>[B,H,N,D]"]
    end
    
    QKV_INPUT --> WARP00
    QKV_INPUT --> WARP01
    QKV_INPUT --> WARP02
    QKV_INPUT --> WARP03
    QKV_INPUT --> WARP10
    QKV_INPUT --> WARP11
    QKV_INPUT --> WARP12
    QKV_INPUT --> WARP13
    
    WARP00 --> COMM
    WARP01 --> COMM
    WARP02 --> COMM
    WARP03 --> COMM
    WARP10 --> COMM
    WARP11 --> COMM
    WARP12 --> COMM
    WARP13 --> COMM
    
    COMM --> OUTPUT
```

**Implementation Details**:
- Warp layout: `kWarpTileSeqLenQxkWarpTileSeqLenK` (e.g., 2×2 or 2×4)
- Each warp computes partial attention for its Q/K tile pair
- Requires synchronization via shared memory and warp shuffle for final reduction
- Higher communication overhead between warps

**Sources**: [README.md:122-134](), [kernels/flash-attn/README.md:46-47](), [kernels/flash-attn/mma/basic/flash_attn_mma_split_kv.cu]()

### Split-Q Strategy (FlashAttention-2 Style)

The Split-Q strategy splits only Q across MMA warps, while all warps access the full K and V matrices. This reduces inter-warp communication.

```mermaid
graph LR
    subgraph "Split-Q Work Distribution"
        QKV_INPUT["Q, K, V Inputs<br/>[B,H,N,D]"]
        
        subgraph "MMA Tiling: 4 Warps"
            WARP0["Warp 0<br/>Q[0:16]×K[0:64]<br/>MMA 0 repeated 8x"]
            WARP1["Warp 1<br/>Q[16:32]×K[0:64]<br/>MMA 1 repeated 8x"]
            WARP2["Warp 2<br/>Q[32:48]×K[0:64]<br/>MMA 2 repeated 8x"]
            WARP3["Warp 3<br/>Q[48:64]×K[0:64]<br/>MMA 3 repeated 8x"]
        end
        
        KV_SHARED["K, V Shared<br/>All warps access<br/>same KV data"]
        
        OUTPUT["Output O<br/>[B,H,N,D]<br/>No inter-warp reduction"]
    end
    
    QKV_INPUT --> KV_SHARED
    KV_SHARED --> WARP0
    KV_SHARED --> WARP1
    KV_SHARED --> WARP2
    KV_SHARED --> WARP3
    
    WARP0 --> OUTPUT
    WARP1 --> OUTPUT
    WARP2 --> OUTPUT
    WARP3 --> OUTPUT
```

**Implementation Details**:
- Each warp computes complete attention for its Q tile
- All warps access the same K, V data (broadcast)
- No inter-warp communication needed for final result
- ~30-40% faster than Split-KV for typical configurations

**Sources**: [README.md:136-150](), [kernels/flash-attn/README.md:48-62](), [kernels/flash-attn/mma/basic/flash_attn_mma_split_q.cu]()

## Shared Memory Optimizations

Memory usage is a critical bottleneck for attention mechanisms. The implementations progressively reduce SRAM usage through shared memory reuse.

### Baseline Memory Layout

Standard FlashAttention-2 allocates separate shared memory regions for Q, K, V:

```
SRAM Usage = Br×D (Q) + Bc×D (K) + Bc×D (V) + Br×Bc (S/P)
           = 4×Br×D (when Br=Bc)
```

### Shared KV SMEM

The `flash_attn_mma_stages_split_q_shared_kv_kernel` reuses the same shared memory region for K and V in a time-multiplexed manner.

```mermaid
graph TB
    subgraph "Shared KV Memory Timeline"
        PHASE1["Phase 1: Load K<br/>SMEM[KV]: K data<br/>SMEM[Q]: Q data"]
        PHASE2["Phase 2: Compute Q@K^T<br/>SMEM[KV]: K data<br/>SMEM[Q]: Q data"]
        PHASE3["Phase 3: Load V<br/>SMEM[KV]: V data (overwrites K)<br/>SMEM[Q]: Q data"]
        PHASE4["Phase 4: Compute P@V<br/>SMEM[KV]: V data<br/>SMEM[Q]: Q data"]
        
        PHASE1 --> PHASE2
        PHASE2 --> PHASE3
        PHASE3 --> PHASE4
    end
    
    subgraph "Memory Savings"
        BASELINE["Baseline: 4×Br×D"]
        SHARED_KV["Shared KV: 3×Br×D<br/>50% reduction"]
    end
```

**Memory Layout**:
```
SRAM Usage = Br×D (Q) + Bc×D (K/V shared) + Br×Bc (S/P)
           = 2×Br×D + Br×Bc
           ≈ 3×Br×D (when Br=Bc)
```

**Trade-offs**:
- Reduces SRAM usage by ~33%
- Enables higher block occupancy
- K cannot be reused across outer loop iterations
- Supports D≤256 for most configurations

**Sources**: [README.md:152-159](), [kernels/flash-attn/README.md:64-71](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_kv.cu]()

### Fully Shared QKV SMEM

The `flash_attn_mma_stages_split_q_shared_qkv_kernel` extends this to share memory across all three matrices, with additional Q prefetching to registers.

```mermaid
graph TB
    subgraph "Fully Shared QKV Memory Management"
        INIT["Initialization<br/>Prefetch Q to registers"]
        
        LOOP_START["Outer Loop Start<br/>Load K to SMEM[QKV]"]
        COMPUTE_QK["Compute Q@K^T<br/>Q from registers<br/>K from SMEM[QKV]"]
        LOAD_V["Load V to SMEM[QKV]<br/>(overwrites K)"]
        COMPUTE_PV["Compute P@V<br/>P from registers<br/>V from SMEM[QKV]"]
        
        LOOP_END{"More K/V<br/>blocks?"}
        
        INIT --> LOOP_START
        LOOP_START --> COMPUTE_QK
        COMPUTE_QK --> LOAD_V
        LOAD_V --> COMPUTE_PV
        COMPUTE_PV --> LOOP_END
        LOOP_END -->|Yes| LOOP_START
        LOOP_END -->|No| OUTPUT["Write Output O"]
    end
    
    subgraph "Memory Usage"
        BASELINE_MEM["Baseline: 4×Br×D SMEM"]
        SHARED_QKV_MEM["Shared QKV: Bc×D SMEM<br/>75% reduction<br/>Q in registers"]
    end
```

**Memory Layout**:
```
SRAM Usage = Bc×D (Q/K/V fully shared) + Br×Bc (S/P)
           ≈ Br×D (when Br=Bc)
Register Usage = Br×D (Q prefetched)
```

**Key Optimizations**:
- Q is prefetched from SMEM to registers at the start
- Single shared memory buffer time-multiplexes Q, K, V
- Reduces SRAM usage by ~75% compared to baseline
- Achieves highest TFLOPS for D≤128 configurations

**Sources**: [README.md:161-170](), [kernels/flash-attn/README.md:72-81](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_qkv.cu]()

## Tiling Implementations

For larger head dimensions (D>256), even shared memory becomes insufficient. Tiling strategies subdivide the MMA operations themselves.

### QK Tiling Strategy

The `flash_attn_mma_stages_split_q_tiling_qk_kernel` applies fine-grained tiling to the Q@K^T computation.

```mermaid
graph TB
    subgraph "QK Tiling Architecture"
        Q_INPUT["Q Input<br/>[Br, D]"]
        K_INPUT["K Input<br/>[Bc, D]"]
        
        subgraph "MMA-Level Tiling"
            Q_TILE["Q Tile<br/>Br×16<br/>Load on demand"]
            K_TILE["K Tile<br/>Bc×16<br/>Load on demand"]
            
            MMA_COMPUTE["MMA Computation<br/>m16n8k16<br/>Accumulate in registers"]
        end
        
        D_LOOP["Loop over D<br/>D/16 iterations"]
        
        S_OUTPUT["S Matrix<br/>[Br, Bc]<br/>Full result"]
        
        V_INPUT["V Input<br/>[Bc, D]"]
        V_SMEM["V SMEM<br/>Bc×D"]
        
        PV_COMPUTE["P@V Computation<br/>Standard tiling"]
        
        O_OUTPUT["O Output<br/>[Br, D]"]
    end
    
    Q_INPUT --> Q_TILE
    K_INPUT --> K_TILE
    Q_TILE --> MMA_COMPUTE
    K_TILE --> MMA_COMPUTE
    MMA_COMPUTE --> D_LOOP
    D_LOOP -->|Next tile| Q_TILE
    D_LOOP -->|Complete| S_OUTPUT
    
    S_OUTPUT --> PV_COMPUTE
    V_INPUT --> V_SMEM
    V_SMEM --> PV_COMPUTE
    PV_COMPUTE --> O_OUTPUT
```

**Memory Complexity Analysis**:
```
Q SRAM: Constant Br×kMmaAtomK = Br×16
K SRAM: Constant Bc×kMmaAtomK = Bc×16
V SRAM: Full Bc×D
S/P SRAM: Br×Bc

Total SRAM = Br×16 + Bc×16 + Bc×D + Br×Bc
           ≈ O(kMmaAtomK×d) = O(16×D)
```

**Supported Configurations**:
- Extends support to D≤1024 (vs D≤256 for baseline)
- Q and K only need 16 columns in SMEM at a time
- V still requires full D dimension in SMEM
- Trades register pressure for SRAM reduction

**Sources**: [README.md:172-183](), [kernels/flash-attn/README.md:82-93](), [kernels/flash-attn/mma/basic/flash_attn_mma_tiling_qk.cu]()

### Full QKV Tiling Strategy

The `flash_attn_mma_stages_split_q_tiling_qkv_kernel` extends tiling to both Q@K^T and P@V computations, achieving near-constant SRAM usage.

```mermaid
graph TB
    subgraph "Full QKV Tiling Pipeline"
        direction TB
        
        OUTER_LOOP["Outer Loop: K/V Blocks"]
        
        subgraph "QK Tiling Phase"
            Q_TILE_QK["Q Tile: Br×16"]
            K_TILE["K Tile: Bc×16"]
            QK_MMA["Q@K^T MMA<br/>Partial S accumulation"]
            D_LOOP_QK["D Loop<br/>D/16 iterations"]
        end
        
        SOFTMAX["Online Softmax<br/>on S[Br,Bc]"]
        
        subgraph "PV Tiling Phase"
            P_REG["P: Br×Bc in registers"]
            V_TILE["V Tile: Bc×16"]
            PV_MMA["P@V MMA<br/>Partial O accumulation"]
            D_LOOP_PV["D Loop<br/>D/16 iterations"]
        end
        
        OUTPUT_ACC["O Accumulation<br/>with running statistics"]
    end
    
    OUTER_LOOP --> Q_TILE_QK
    Q_TILE_QK --> QK_MMA
    K_TILE --> QK_MMA
    QK_MMA --> D_LOOP_QK
    D_LOOP_QK -->|Next tile| Q_TILE_QK
    D_LOOP_QK -->|Complete| SOFTMAX
    
    SOFTMAX --> P_REG
    P_REG --> PV_MMA
    V_TILE --> PV_MMA
    PV_MMA --> D_LOOP_PV
    D_LOOP_PV -->|Next tile| V_TILE
    D_LOOP_PV -->|Complete| OUTPUT_ACC
    
    OUTPUT_ACC -->|Next block| OUTER_LOOP
```

**Memory Complexity Analysis**:
```
Q SRAM: Br×16 (tiled)
K SRAM: Bc×16 (tiled)
V SRAM: Bc×16 (tiled)
S/P: Br×Bc (kept in registers during softmax)

Total SRAM ≈ 2×Br×16 (Q and K/V time-multiplexed)
           = O(Br×16) ≈ O(1) relative to D
```

**Performance Characteristics**:
- Supports D up to 1024 or higher
- Minimal SRAM usage growth with increasing D
- Higher register pressure (S/P in registers)
- Achieves 1.8-3x speedup over SDPA for D≥512

**Sources**: [README.md:185-195](), [kernels/flash-attn/README.md:95-105](), [kernels/flash-attn/mma/basic/flash_attn_mma_tiling_qkv.cu]()

## SMEM Swizzling Techniques

Shared memory bank conflicts can significantly degrade memory bandwidth. The implementations include multiple swizzling strategies.

### Swizzling Scope Variants

Each major kernel variant has corresponding swizzle implementations:

```mermaid
graph LR
    subgraph "Swizzle Application Scope"
        KERNEL["Base Kernel<br/>e.g., share_qkv"]
        
        SWIZZLE_Q["swizzle_q variant<br/>Swizzle Q only"]
        SWIZZLE_QK["swizzle_qk variant<br/>Swizzle Q and K"]
        SWIZZLE_QKV["swizzle_qkv variant<br/>Swizzle Q, K, V"]
        
        KERNEL --> SWIZZLE_Q
        KERNEL --> SWIZZLE_QK
        KERNEL --> SWIZZLE_QKV
    end
    
    subgraph "Implementation Functions"
        FUNC_Q["flash_attn_mma_stages_split_q_<br/>shared_qkv_swizzle_q"]
        FUNC_QK["flash_attn_mma_stages_split_q_<br/>shared_qkv_swizzle_qk"]
        FUNC_QKV["flash_attn_mma_stages_split_q_<br/>shared_qkv_swizzle_qkv"]
    end
    
    SWIZZLE_Q -.implements.-> FUNC_Q
    SWIZZLE_QK -.implements.-> FUNC_QK
    SWIZZLE_QKV -.implements.-> FUNC_QKV
```

**Swizzle Patterns**:
- **Q-only**: Swizzles Q shared memory layout, helps Q@K^T reads
- **QK**: Swizzles both Q and K, helps Q@K^T computation
- **QKV**: Swizzles Q, K, and V, helps both Q@K^T and P@V computations

**Note**: V swizzling requires transposed V input ([B,H,D,N] instead of [B,H,N,D])

**Performance Impact**:
- Typically 10-20% speedup for D≤256
- More pronounced benefits for larger block sizes
- QKV swizzling provides best overall bandwidth utilization

**Sources**: [kernels/flash-attn/pybind/flash_attn.cc:59-129](), [kernels/flash-attn/flash_attn_mma.py:97-125](), [kernels/flash-attn/mma/swizzle/]()

### Bank Conflict Elimination

The swizzling mechanism permutes shared memory addresses to avoid bank conflicts during coalesced access patterns.

```mermaid
graph TB
    subgraph "Swizzle Address Transformation"
        LINEAR["Linear Address<br/>row, col"]
        
        BANK_ID["Bank ID Calculation<br/>bank = (row XOR col) mod 32"]
        
        SWIZZLED["Swizzled Address<br/>Conflict-free access"]
        
        MMA_READ["MMA ldmatrix<br/>128-bit vectorized reads"]
    end
    
    LINEAR --> BANK_ID
    BANK_ID --> SWIZZLED
    SWIZZLED --> MMA_READ
    
    subgraph "Bank Conflict Analysis"
        NO_SWIZZLE["No Swizzle<br/>Multiple threads → same bank<br/>Serialized access"]
        
        WITH_SWIZZLE["With Swizzle<br/>Threads → different banks<br/>Parallel access"]
    end
    
    LINEAR -.without.-> NO_SWIZZLE
    SWIZZLED -.with.-> WITH_SWIZZLE
```

**Implementation Details**:
- XOR-based permutation: `swizzled_addr = (row XOR (col >> shift)) mod 32`
- Typical shift values: 3 (for 8-byte elements), 4 (for 16-byte elements)
- Compatible with MMA `ldmatrix` instructions for 128-bit loads
- Applied at compile-time through template parameters

**Sources**: [kernels/flash-attn/mma/swizzle/](), [README.md:103]()

## Precision Variants

The implementations support different accumulation precisions, trading accuracy for performance.

### MMA Accumulation Types

```mermaid
graph LR
    subgraph "Precision Configuration Matrix"
        INPUT["Input Dtype<br/>FP16"]
        
        ACC_F16["F16 Accumulation<br/>HMMA m16n8k16<br/>F16F16F16F16"]
        ACC_F32["F32 Accumulation<br/>HMMA m16n8k16<br/>F32F16F16F32"]
        
        ACC_MIXED["Mixed Accumulation<br/>QK: F32<br/>PV: F16"]
        
        SOFTMAX_ACC["Softmax Always F32<br/>For numerical stability"]
    end
    
    INPUT --> ACC_F16
    INPUT --> ACC_F32
    INPUT --> ACC_MIXED
    
    ACC_F16 --> SOFTMAX_ACC
    ACC_F32 --> SOFTMAX_ACC
    ACC_MIXED --> SOFTMAX_ACC
    
    subgraph "Function Naming"
        DEFAULT["Default variant<br/>e.g., flash_attn_mma_<br/>stages_split_q_shared_kv"]
        F32["F32 variant<br/>e.g., flash_attn_mma_<br/>stages_split_q_shared_kv_acc_f32"]
    end
    
    ACC_F16 -.corresponds.-> DEFAULT
    ACC_F32 -.corresponds.-> F32
```

### Precision Trade-offs

| Accumulation | Numerical Error | Performance | Register Usage | Recommended Use |
|:-------------|:----------------|:------------|:---------------|:----------------|
| F16 (default) | max ~1e-3, mean <1e-5 | Fastest | Lower | D≤128, small sequences |
| F32 | max ~1e-4, mean <1e-6 | ~10-15% slower | Higher | D>128, critical accuracy |
| Mixed (QK:F32, PV:F16) | Balanced | Medium | Medium | D>256, balance speed/accuracy |

**Implementation Variants**:
- Base kernels: FP16 accumulation (e.g., `flash_attn_mma_stages_split_q_shared_kv`)
- F32 variants: Add `_acc_f32` suffix (e.g., `flash_attn_mma_stages_split_q_shared_kv_acc_f32`)
- Softmax always uses FP32 accumulation for numerical stability

**Error Analysis** (vs FlashAttention-2):
- Max difference: <1e-3 (F16), <1e-4 (F32)
- Mean difference: <1e-5 (F16), <1e-6 (F32)
- Suitable for most deep learning workloads

**Sources**: [README.md:107-108](), [README.md:425](), [kernels/flash-attn/mma/basic/flash_attn_mma_share_kv_F32F16F16F32.cu](), [kernels/flash-attn/flash_attn_mma.py:34-40]()

## Multi-Stage Pipeline

All kernel variants support 1-stage and 2-stage pipeline configurations for latency hiding.

```mermaid
graph TB
    subgraph "Single-Stage Pipeline (stage=1)"
        S1_LOAD["Load K/V to SMEM"]
        S1_SYNC["__syncthreads()"]
        S1_COMPUTE["Compute MMA"]
        S1_NEXT["Next iteration"]
        
        S1_LOAD --> S1_SYNC
        S1_SYNC --> S1_COMPUTE
        S1_COMPUTE --> S1_NEXT
        S1_NEXT --> S1_LOAD
    end
    
    subgraph "Two-Stage Pipeline (stage=2)"
        S2_LOAD_0["Load K/V[0] (async)"]
        S2_LOAD_1["Load K/V[1] (async)"]
        S2_SYNC["__syncthreads()"]
        S2_COMPUTE_0["Compute MMA[0]"]
        S2_COMPUTE_1["Compute MMA[1]"]
        S2_OVERLAP["Load[i+2] overlaps<br/>Compute[i]"]
        
        S2_LOAD_0 --> S2_LOAD_1
        S2_LOAD_1 --> S2_SYNC
        S2_SYNC --> S2_COMPUTE_0
        S2_COMPUTE_0 --> S2_COMPUTE_1
        S2_COMPUTE_1 --> S2_OVERLAP
        S2_OVERLAP --> S2_COMPUTE_0
    end
```

**Pipeline Characteristics**:

**1-Stage**:
- Simpler control flow
- Lower SMEM usage (single buffer)
- Better for memory-bound kernels
- Easier to debug

**2-Stage**:
- Uses `cp.async` for asynchronous memory copies
- Double-buffered SMEM (2× memory usage)
- Overlaps memory transfers with computation
- Typically 10-20% faster for compute-bound kernels
- Higher occupancy requirements

**Configuration**:
- Passed as `stages` parameter to Python functions
- Compile-time template specialization in CUDA kernels
- Device-specific: 2-stage works better on Ampere/Ada architectures

**Sources**: [kernels/flash-attn/README.md:10-11](), [kernels/flash-attn/flash_attn_mma.py:286-414](), [kernels/flash-attn/pybind/flash_attn.cc:9-30]()

## Build System and Configuration

The FlashAttention implementations use JIT (Just-In-Time) compilation with device-specific optimizations.

### Build Configuration Flow

```mermaid
graph TB
    subgraph "Build Configuration System"
        ARGS["Command-line Arguments<br/>--debug, --build-others, etc."]
        
        DETECT["Device Detection<br/>get_device_name()<br/>get_device_capability()"]
        
        DEFINES["Compiler Defines<br/>BUILD_FLASH_ATTN_MMA_L20<br/>BUILD_FLASH_ATTN_MMA_4090<br/>BUILD_FLASH_ATTN_MMA_3080"]
        
        SOURCES["Source Files<br/>get_build_sources()<br/>mma/basic/*.cu<br/>mma/swizzle/*.cu<br/>pybind/*.cc"]
        
        FLAGS["CUDA Flags<br/>get_build_cuda_cflags()<br/>-O3, --use_fast_math<br/>Arch-specific optimizations"]
        
        COMPILE["torch.utils.cpp_extension.load<br/>JIT Compilation"]
        
        LIBRARY["flash_attn_lib<br/>Python Module"]
    end
    
    ARGS --> DETECT
    DETECT --> DEFINES
    DEFINES --> FLAGS
    
    SOURCES --> COMPILE
    FLAGS --> COMPILE
    
    COMPILE --> LIBRARY
```

### Key Build Parameters

**Device-Specific Defines**:
```cpp
-DBUILD_FLASH_ATTN_MMA_L20      // Enable L20-specific optimizations
-DBUILD_FLASH_ATTN_MMA_4090     // Enable RTX 4090-specific optimizations
-DBUILD_FLASH_ATTN_MMA_3080     // Enable RTX 3080-specific optimizations
```

**Compiler Flags** (excerpt from [kernels/flash-attn/flash_attn_mma.py:151-195]()):
```python
extra_cuda_cflags = [
    "-O3",
    "-std=c++17",
    "-U__CUDA_NO_HALF_OPERATORS__",
    "-U__CUDA_NO_HALF_CONVERSIONS__",
    "-U__CUDA_NO_HALF2_OPERATORS__",
    "-U__CUDA_NO_BFLOAT16_CONVERSIONS__",
    "--expt-relaxed-constexpr",
    "--expt-extended-lambda",
    "--use_fast_math",
    "-I {project_dir}/third-party/cutlass/include",
]
```

**Source Organization**:
- `mma/basic/`: Core kernel implementations (Split-KV, Split-Q, Shared memory variants)
- `mma/swizzle/`: Swizzled memory access variants
- `mma/others/`: Experimental variants (O s2g, register reduction)
- `cutlass/`: CuTe-based implementations
- `pybind/`: Python binding code

**Sources**: [kernels/flash-attn/flash_attn_mma.py:81-228](), [kernels/flash-attn/pybind/flash_attn.cc:1-225]()

## Benchmarking Infrastructure

The repository includes comprehensive benchmarking tools for performance evaluation and validation.

### Benchmark Execution Flow

```mermaid
graph TB
    subgraph "Benchmarking Pipeline"
        CONFIG["Configuration<br/>B,H,N,D parameters<br/>warmup, iters"]
        
        GENERATE["Generate Test Data<br/>get_qkvo(B,H,N,D)<br/>Random or fixed patterns"]
        
        WARMUP["Warmup Phase<br/>args.warmup iterations<br/>Populate caches"]
        
        TIMING["Timed Execution<br/>args.iters iterations<br/>torch.cuda.synchronize()"]
        
        METRICS["Calculate Metrics<br/>get_mha_tflops()<br/>Mean time, TFLOPS"]
        
        COMPARE["Comparison<br/>vs FlashAttention-2<br/>vs SDPA"]
        
        VALIDATE["Validation<br/>check_all_close()<br/>Max/min/mean error"]
    end
    
    CONFIG --> GENERATE
    GENERATE --> WARMUP
    WARMUP --> TIMING
    TIMING --> METRICS
    METRICS --> COMPARE
    COMPARE --> VALIDATE
```

### Performance Metrics Calculation

The TFLOPS calculation includes all attention operations:

```python
# Q @ K^T: B×H×N×N×(2×D-1)
flops_qk = B * H * N * N * (2 * D - 1)

# Scaling: B×H×N×N
flops_scaling = B * H * N * N

# Safe Softmax: row_max + subtract + exp + row_sum + normalize
flops_safe_softmax = 5 * B * H * N * N  # Approximate

# P @ V: B×H×N×D×(2×N-1)
flops_pv = B * H * N * D * (2 * N - 1)

# Total TFLOPS
tflops = (flops_qk + flops_scaling + flops_safe_softmax + flops_pv) * 1e-12 / seconds
```

**Benchmark Options**:
- `--B`, `--H`, `--N`, `--D`: Override default dimension ranges
- `--warmup`, `--iters`: Control warmup and timing iterations
- `--check`: Enable correctness validation
- `--sdpa`, `--torch`: Enable comparison baselines
- `--acc-f32`: Run F32 accumulation variants
- `--tag-hints`: Filter kernels by name patterns

**Sources**: [kernels/flash-attn/flash_attn_mma.py:241-414](), [kernels/flash-attn/flash_attn_mma.py:465-495]()

## Performance Characteristics

### Supported Configurations and Head Dimensions

Different kernel variants support different maximum head dimensions based on their SRAM complexity:

| Kernel Variant | Max D | SRAM Complexity | Best Use Case |
|:---------------|:------|:----------------|:--------------|
| Split-KV | 128 | O(4×Br×d) | Educational baseline |
| Split-Q | 128 | O(4×Br×d) | General D≤128 |
| Shared KV | 256 | O(2×Br×d) | Medium sequences, D≤256 |
| Shared QKV | 256 | O(Br×d) | Small sequences, D≤128, max TFLOPS |
| QK Tiling | 1024 | O(16×d) | Large head dim, D≤1024 |
| QKV Tiling | 1024 | O(Br×16) | Large head dim, D>256, faster than SDPA |

**Configuration Matrix** (from [kernels/flash-attn/flash_attn_mma.py:504-576]()):
- Defined in `MAX_HEADDIM_CFG` dictionary
- Each kernel variant has maximum supported D
- Automatically skipped if D exceeds support

### Benchmark Results Summary

Representative performance on different GPUs:

**NVIDIA RTX 3080 Laptop** (Ampere):
- B=1, H=8, N=8192, D=64: 55 TFLOPS (share-qkv+stage2) vs 37 TFLOPS (FA2) - **~1.5x faster**
- B=1, H=48, N=8192, D=64: 48 TFLOPS (share-qkv+stage2) vs 37 TFLOPS (FA2) - **~1.3x faster**
- B=1, H=48, N=8192, D=512: 39 TFLOPS (ffpa-attn) vs 16 TFLOPS (SDPA) - **~2.4x faster**

**NVIDIA L20** (Ada):
- B=1, H=8, N=8192, D=64: 99-107 TFLOPS (competitive with FA2's 100-109 TFLOPS)
- B=1, H=48, N=8192, D=512: 104 TFLOPS (ffpa-attn) vs 58 TFLOPS (SDPA) - **~1.8x faster**

**NVIDIA RTX 4090** (Ada):
- B=1, H=8, N=8192, D=64: 221-224 TFLOPS vs 145-163 TFLOPS (FA2) - **~1.5x faster**
- B=1, H=48, N=8192, D=512: 200 TFLOPS (ffpa-attn) vs 85 TFLOPS (SDPA) - **~2.4x faster**

**Key Observations**:
- Small-scale attention (B≤4, H≤48, N≤8192, D≤64): Competitive or faster than FA2
- Large head dim (D≥512): Significantly faster than SDPA (1.8-3x)
- Performance varies by GPU architecture (Ada shows highest absolute TFLOPS)

**Sources**: [README.md:107-118](), [kernels/flash-attn/README.md:15-28](), [kernels/flash-attn/README.md:138-194]()

### Precision vs Performance Trade-off

Numerical accuracy compared to FlashAttention-2/SDPA:

| Metric | FP16 Accumulation | FP32 Accumulation |
|:-------|:------------------|:------------------|
| Max Error | ~1e-3 | ~1e-4 |
| Min Error | ~0.0 | ~0.0 |
| Mean Error | <1e-5 | <1e-6 |
| Performance | Fastest | ~10-15% slower |

- Softmax always uses FP32 for numerical stability
- FP16 accumulation sufficient for most deep learning workloads
- FP32 accumulation recommended for D>128 or critical applications

**Sources**: [README.md:108](), [README.md:425](), [kernels/flash-attn/README.md:25]()

---

