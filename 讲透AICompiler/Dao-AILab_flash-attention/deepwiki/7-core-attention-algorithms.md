<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 7 Core Attention Algorithms · fetched 2026-11-17 -->

# Core Attention Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_attn/flash_api.cpp](csrc/flash_attn/flash_api.cpp)
- [csrc/flash_attn/src/flash.h](csrc/flash_attn/src/flash.h)
- [csrc/flash_attn/src/flash_bwd_kernel.h](csrc/flash_attn/src/flash_bwd_kernel.h)
- [csrc/flash_attn/src/flash_bwd_launch_template.h](csrc/flash_attn/src/flash_bwd_launch_template.h)
- [csrc/flash_attn/src/flash_fwd_kernel.h](csrc/flash_attn/src/flash_fwd_kernel.h)
- [csrc/flash_attn/src/flash_fwd_launch_template.h](csrc/flash_attn/src/flash_fwd_launch_template.h)
- [flash_attn/cute/flash_bwd.py](flash_attn/cute/flash_bwd.py)
- [flash_attn/cute/flash_bwd_postprocess.py](flash_attn/cute/flash_bwd_postprocess.py)
- [flash_attn/cute/flash_bwd_preprocess.py](flash_attn/cute/flash_bwd_preprocess.py)
- [flash_attn/cute/flash_bwd_sm100.py](flash_attn/cute/flash_bwd_sm100.py)
- [flash_attn/cute/flash_bwd_sm90.py](flash_attn/cute/flash_bwd_sm90.py)
- [flash_attn/cute/flash_fwd.py](flash_attn/cute/flash_fwd.py)
- [flash_attn/cute/flash_fwd_combine.py](flash_attn/cute/flash_fwd_combine.py)
- [flash_attn/cute/flash_fwd_sm100.py](flash_attn/cute/flash_fwd_sm100.py)
- [flash_attn/cute/flash_fwd_sm90.py](flash_attn/cute/flash_fwd_sm90.py)
- [flash_attn/cute/interface.py](flash_attn/cute/interface.py)
- [flash_attn/cute/mask.py](flash_attn/cute/mask.py)
- [flash_attn/cute/softmax.py](flash_attn/cute/softmax.py)
- [flash_attn/cute/tile_scheduler.py](flash_attn/cute/tile_scheduler.py)
- [flash_attn/cute/utils.py](flash_attn/cute/utils.py)
- [flash_attn/flash_attn_interface.py](flash_attn/flash_attn_interface.py)
- [tests/cute/test_flash_attn.py](tests/cute/test_flash_attn.py)
- [tests/cute/test_flash_attn_race_condition.py](tests/cute/test_flash_attn_race_condition.py)
- [tests/test_flash_attn.py](tests/test_flash_attn.py)

</details>



This page documents the fundamental algorithms underlying FlashAttention's forward and backward attention computation. It covers the online softmax technique, tiling strategies, and gradient computation methods that enable memory-efficient attention at scale.

For implementation-specific details of different GPU architectures, see [GPU Architecture Implementations](#3). For high-level API usage, see [Core FlashAttention API](#2). For advanced features like variable-length sequences and GQA, see [Advanced Attention Features](#5).

## Overview of FlashAttention Algorithm

FlashAttention computes exact attention while minimizing memory access by fusing operations and using tiling. The core innovation is computing softmax in an online fashion without materializing the full attention matrix.

### Fundamental Computation Flow

```mermaid
graph TB
    Input["Input Tensors<br/>Q: (batch, seqlen_q, nheads, d)<br/>K: (batch, seqlen_k, nheads_k, d)<br/>V: (batch, seqlen_k, nheads_k, dv)"]
    
    Tiling["Tiling Strategy<br/>Divide Q into blocks (tile_m)<br/>Divide K,V into blocks (tile_n)"]
    
    OuterLoop["Outer Loop: Q blocks (m_block)"]
    InnerLoop["Inner Loop: K,V blocks (n_block)"]
    
    LoadQKV["Load Tiles to SMEM<br/>sQ, sK, sV"]
    
    ComputeS["Compute S = Q @ K.T<br/>MMA operation<br/>acc_S accumulator"]
    
    ApplyMask["Apply Mask/Bias<br/>Causal, Local Window<br/>Sequence Length Bounds"]
    
    OnlineSoftmax["Online Softmax<br/>Update row_max, row_sum<br/>Rescale previous O"]
    
    ComputeP["Compute P = softmax(S)<br/>P = exp(S - row_max)"]
    
    UpdateO["Update O += P @ V<br/>Accumulate with rescaling"]
    
    StoreO["Store O to GMEM<br/>Write LSE for backward"]
    
    Input --> Tiling
    Tiling --> OuterLoop
    OuterLoop --> InnerLoop
    InnerLoop --> LoadQKV
    LoadQKV --> ComputeS
    ComputeS --> ApplyMask
    ApplyMask --> OnlineSoftmax
    OnlineSoftmax --> ComputeP
    ComputeP --> UpdateO
    UpdateO --> InnerLoop
    InnerLoop -->|Next n_block| LoadQKV
    InnerLoop -->|Done| OuterLoop
    OuterLoop -->|Next m_block| InnerLoop
    OuterLoop -->|Done| StoreO
```

**Sources:**
- [flash_attn/cute/flash_fwd_sm100.py:1-2000]()
- [flash_attn/cute/flash_fwd.py:1-500]()
- [csrc/flash_attn/src/flash_fwd_kernel.h:52-200]()

## Forward Pass Algorithm

The forward pass computes `O = softmax(Q @ K.T / sqrt(d)) @ V` using an online softmax algorithm that processes the computation in tiles.

### Online Softmax Algorithm

The key innovation is computing softmax incrementally without materializing the full `S = Q @ K.T` matrix. For each row of Q, we maintain running statistics (`row_max`, `row_sum`) and update them as we process each tile of K.

```mermaid
graph TB
    subgraph "Online Softmax State"
        RowMax["row_max: max score seen so far<br/>Initialized to -inf"]
        RowSum["row_sum: sum of exp(scores)<br/>Initialized to 0"]
        AccO["acc_O: accumulated output<br/>Initialized to 0"]
    end
    
    subgraph "Processing K/V Block n"
        ComputeS["Compute S_n = Q @ K_n.T"]
        FindMax["row_max_new = max(row_max, max(S_n))"]
        RescaleSum["row_sum *= exp(row_max - row_max_new)"]
        RescaleO["acc_O *= exp(row_max - row_max_new)"]
        ComputeP["P_n = exp(S_n - row_max_new)"]
        UpdateSum["row_sum += sum(P_n)"]
        UpdateO["acc_O += P_n @ V_n"]
    end
    
    subgraph "Finalization"
        Normalize["O = acc_O / row_sum"]
        StoreLSE["LSE = log(row_sum) + row_max_new"]
    end
    
    RowMax --> FindMax
    RowSum --> RescaleSum
    AccO --> RescaleO
    
    ComputeS --> FindMax
    FindMax --> RescaleSum
    FindMax --> RescaleO
    FindMax --> ComputeP
    RescaleSum --> UpdateSum
    ComputeP --> UpdateSum
    ComputeP --> UpdateO
    RescaleO --> UpdateO
    
    UpdateSum --> RowSum
    UpdateO --> AccO
    FindMax --> RowMax
    
    RowSum --> Normalize
    AccO --> Normalize
    RowMax --> StoreLSE
    RowSum --> StoreLSE
```

The `Softmax` class in `softmax.py` implements this:

**Key Code Entities:**
- `Softmax.online_softmax()`: Main online softmax update logic [flash_attn/cute/softmax.py:51-125]()
- `Softmax.row_max`: Running maximum per row [flash_attn/cute/softmax.py:22]()
- `Softmax.row_sum`: Running sum of exponentials [flash_attn/cute/softmax.py:23]()
- `fmax_reduce()`: Hardware-optimized max reduction [flash_attn/cute/utils.py:339-388]()
- `fadd_reduce()`: Hardware-optimized sum reduction [flash_attn/cute/utils.py:390-429]()

**Mathematical Formulation:**

For block `n`, given previous state `(m_old, l_old, O_old)`:
1. Compute `m_new = max(m_old, rowmax(S_n))`
2. Update `l_new = exp(m_old - m_new) * l_old + rowsum(exp(S_n - m_new))`
3. Update `O_new = exp(m_old - m_new) * O_old + exp(S_n - m_new) @ V_n`
4. Final: `O = O_new / l_new`, `LSE = log(l_new) + m_new`

**Sources:**
- [flash_attn/cute/softmax.py:51-155]()
- [flash_attn/cute/utils.py:339-429]()
- [csrc/flash_attn/src/softmax.h:1-200]()

### Tiling Strategy

The computation is organized in a double loop over Q blocks (outer) and K/V blocks (inner):

| Dimension | Variable | Typical Values | Purpose |
|-----------|----------|----------------|---------|
| M (Query) | `tile_m`, `kBlockM` | 64, 128 | Q block size, determines parallelism over queries |
| N (Key/Value) | `tile_n`, `kBlockN` | 64, 128, 192 | K/V block size, determines inner loop iterations |
| K (Head dim) | `tile_hdim`, `kHeadDim` | 64, 96, 128, 192 | Head dimension, padded to multiple of 16 |

**Tiling Parameters by Architecture:**

```mermaid
graph LR
    subgraph SM100["SM100 (Blackwell)"]
        SM100_Params["tile_m = 128<br/>tile_n = 128, 192<br/>q_stage = 2<br/>kv_stage = 3-4"]
    end
    
    subgraph SM90["SM90 (Hopper)"]
        SM90_Params["tile_m = 64-128<br/>tile_n = 128-192<br/>num_stages = 2"]
    end
    
    subgraph SM80["SM80 (Ampere)"]
        SM80_Params["tile_m = 64-128<br/>tile_n = 64-128<br/>num_stages = 1-2"]
    end
    
    Factors["Factors:<br/>• Head dimension<br/>• Causal masking<br/>• Available SMEM<br/>• Tensor Core shape"]
    
    Factors --> SM100_Params
    Factors --> SM90_Params
    Factors --> SM80_Params
```

**Key Code Entities:**
- `FlashAttentionForwardSm100.__init__()`: SM100 tile configuration [flash_attn/cute/flash_fwd_sm100.py:71-214]()
- `FlashAttentionForwardSm90.__init__()`: SM90 tile configuration [flash_attn/cute/flash_fwd.py:1240-1340]()
- `cta_tiler`: CTA-level tile shape `(tile_m, tile_n, tile_hdim)` [flash_attn/cute/flash_fwd_sm100.py:107]()
- `mma_tiler_qk`: MMA tile shape for Q@K.T [flash_attn/cute/flash_fwd_sm100.py:108]()
- `mma_tiler_pv`: MMA tile shape for P@V [flash_attn/cute/flash_fwd_sm100.py:109]()

**Sources:**
- [flash_attn/cute/flash_fwd_sm100.py:71-214]()
- [flash_attn/cute/flash_fwd.py:54-173]()
- [csrc/flash_attn/src/flash_fwd_kernel.h:52-95]()

### Forward Kernel Execution Flow

```mermaid
graph TB
    Init["Initialize<br/>acc_O = 0<br/>row_max = -inf<br/>row_sum = 0"]
    
    LoadQ["TMA Load Q Tile<br/>sQ shared memory"]
    
    OuterStart["for m_block in range(num_m_blocks)"]
    
    InnerStart["for n_block in range(num_n_blocks)"]
    
    LoadKV["TMA Load K,V Tiles<br/>sK, sV shared memory<br/>Pipeline stage"]
    
    MMA_QK["MMA: acc_S = sQ @ sK.T<br/>tiled_mma_qk"]
    
    ApplyMasks["Apply Masks:<br/>• Causal: mask_causal<br/>• Local: window_size<br/>• SeqLen: check bounds"]
    
    OnlineSoftmax["Online Softmax Update:<br/>1. Compute row_max_new<br/>2. Rescale row_sum, acc_O<br/>3. P = exp(S - row_max_new)<br/>4. Update row_sum"]
    
    MMA_PV["MMA: acc_O += P @ sV<br/>tiled_mma_pv<br/>P from TMEM"]
    
    InnerEnd{More n_blocks?}
    
    OuterEnd{More m_blocks?}
    
    Epilogue["Epilogue:<br/>1. O = acc_O / row_sum<br/>2. Store O to GMEM<br/>3. Store LSE"]
    
    Init --> LoadQ
    LoadQ --> OuterStart
    OuterStart --> InnerStart
    InnerStart --> LoadKV
    LoadKV --> MMA_QK
    MMA_QK --> ApplyMasks
    ApplyMasks --> OnlineSoftmax
    OnlineSoftmax --> MMA_PV
    MMA_PV --> InnerEnd
    InnerEnd -->|Yes| InnerStart
    InnerEnd -->|No| OuterEnd
    OuterEnd -->|Yes| OuterStart
    OuterEnd -->|No| Epilogue
```

**Key Code Entities:**
- `FlashAttentionForwardSm100.kernel()`: Main SM100 kernel [flash_attn/cute/flash_fwd_sm100.py:600-1300]()
- `tiled_mma_qk`: Tiled MMA for Q@K.T [flash_attn/cute/flash_fwd_sm100.py:349-356]()
- `tiled_mma_pv`: Tiled MMA for P@V [flash_attn/cute/flash_fwd_sm100.py:357-365]()
- `PipelineTmaAsync`: Async TMA pipeline [flash_attn/cute/flash_fwd_sm100.py:774-798]()
- `AttentionMask.apply_mask()`: Masking logic [flash_attn/cute/mask.py:82-280]()

**Sources:**
- [flash_attn/cute/flash_fwd_sm100.py:600-1300]()
- [flash_attn/cute/flash_fwd.py:600-1200]()
- [csrc/flash_attn/src/flash_fwd_kernel.h:52-400]()

## Backward Pass Algorithm

The backward pass computes gradients `dQ`, `dK`, `dV` given `dO` (gradient of output). It uses recomputation to avoid storing the full attention matrix `P`.

### Backward Pass Overview

```mermaid
graph TB
    subgraph Inputs
        dO["dO: (batch, seqlen_q, nheads, dv)<br/>Gradient from upstream"]
        Q["Q, K, V: Input tensors"]
        LSE["LSE: Log-sum-exp from forward<br/>Used for recomputation"]
    end
    
    subgraph Preprocessing["Preprocessing Kernel"]
        ComputeDPsum["Compute dPsum:<br/>dPsum = rowsum(dO * O)"]
        ConvertLSE["Convert LSE to log2 scale"]
    end
    
    subgraph MainBackward["Main Backward Kernel"]
        RecomputeS["Recompute S = Q @ K.T"]
        RecomputeP["Recompute P = softmax(S)<br/>Using saved LSE"]
        ComputeDP["Compute dP = dO @ V.T"]
        ComputeDS["Compute dS:<br/>dS = P * (dP - dPsum)"]
        ComputeDV["Compute dV = P.T @ dO"]
        ComputeDK["Compute dK = dS.T @ Q"]
        ComputeDQ["Compute dQ = dS @ K"]
    end
    
    subgraph Postprocessing["Postprocessing Kernel (SM100)"]
        FinalizeDQ["Finalize dQ:<br/>Aggregate across splits"]
    end
    
    dO --> ComputeDPsum
    Q --> RecomputeS
    LSE --> RecomputeP
    
    ComputeDPsum --> ComputeDS
    ConvertLSE --> RecomputeP
    
    RecomputeS --> RecomputeP
    RecomputeP --> ComputeDS
    RecomputeP --> ComputeDV
    
    dO --> ComputeDP
    ComputeDP --> ComputeDS
    
    ComputeDS --> ComputeDK
    ComputeDS --> ComputeDQ
    
    ComputeDQ --> FinalizeDQ
```

**Key Insight:** We don't store `P` (attention weights) during forward pass. Instead, we recompute `P = softmax(S)` during backward using the saved `LSE` values. This saves memory at the cost of recomputation.

**Sources:**
- [flash_attn/cute/flash_bwd_sm100.py:43-1000]()
- [flash_attn/cute/flash_bwd.py:1-1000]()
- [csrc/flash_attn/src/flash_bwd_kernel.h:1-500]()

### Three-Stage Backward Pass (SM100)

SM100 uses a three-kernel approach for better parallelism:

| Kernel | Purpose | Key Operations |
|--------|---------|----------------|
| Preprocessing | Compute `dPsum`, convert `LSE` | `dPsum = rowsum(dO * O)` |
| Main Backward | Compute `dK`, `dV`, accumulate `dQ` | Multiple MMAs, online updates |
| Postprocessing | Finalize `dQ` | Convert from accumulator to final dtype |

```mermaid
graph LR
    subgraph Preprocess["flash_bwd_preprocess"]
        ComputeDPsum["Compute dPsum<br/>dO element-wise multiply O<br/>Row sum reduction"]
        StoreDPsum["Store dPsum to GMEM<br/>For main kernel"]
    end
    
    subgraph MainKernel["flash_bwd_kernel"]
        LoadInputs["Load Q, K, V, dO<br/>Load LSE, dPsum"]
        RecomputeP["Recompute P<br/>S = Q @ K.T<br/>P = exp(S * scale - LSE)"]
        ComputeGrads["Compute Gradients:<br/>dP = dO @ V.T<br/>dS = P * (dP - dPsum)<br/>dV = P.T @ dO<br/>dK = dS.T @ Q<br/>dQaccum += dS @ K"]
        StoreDKV["Store dK, dV<br/>Accumulate dQaccum"]
    end
    
    subgraph Postprocess["flash_bwd_postprocess"]
        FinalizeDQ["Load dQaccum<br/>Convert to output dtype<br/>Store final dQ"]
    end
    
    ComputeDPsum --> StoreDPsum
    StoreDPsum --> LoadInputs
    LoadInputs --> RecomputeP
    RecomputeP --> ComputeGrads
    ComputeGrads --> StoreDKV
    StoreDKV --> FinalizeDQ
```

**Key Code Entities:**
- `FlashAttentionBackwardPreprocess`: Preprocessing kernel [flash_attn/cute/flash_bwd_preprocess.py:1-300]()
- `FlashAttentionBackwardSm100.kernel()`: Main backward kernel [flash_attn/cute/flash_bwd_sm100.py:780-2000]()
- `FlashAttentionBackwardPostprocess`: Postprocessing kernel [flash_attn/cute/flash_bwd_postprocess.py:1-300]()
- `compute_dot_do_o()`: dPsum computation [csrc/flash_attn/src/flash_bwd_preprocess_kernel.h:1-200]()

**Sources:**
- [flash_attn/cute/flash_bwd_sm100.py:43-2000]()
- [flash_attn/cute/flash_bwd_preprocess.py:1-300]()
- [flash_attn/cute/flash_bwd_postprocess.py:1-300]()

### Gradient Computation Details

The core backward gradient formula is:

**dS Calculation:**
```
dS = P * (dP - dPsum)
```

where:
- `P = softmax(S)`: Recomputed attention weights
- `dP = dO @ V.T`: Gradient w.r.t. attention weights
- `dPsum = rowsum(dO * O)`: Precomputed per-row dot product

This formula is derived from the chain rule applied to the softmax operation.

**Key Code Entities:**
- `compute_dS()`: dS = P * (dP - dPsum) [flash_attn/cute/flash_bwd_sm100.py:1200-1400]()
- `tiled_mma_dP`: MMA for dP = V @ dO.T [flash_attn/cute/flash_bwd_sm100.py:214-222]()
- `tiled_mma_dV`: MMA for dV = P.T @ dO [flash_attn/cute/flash_bwd_sm100.py:224-232]()
- `tiled_mma_dK`: MMA for dK = dS.T @ Q [flash_attn/cute/flash_bwd_sm100.py:234-246]()
- `tiled_mma_dQ`: MMA for dQ = dS @ K [flash_attn/cute/flash_bwd_sm100.py:247-256]()

**Sources:**
- [flash_attn/cute/flash_bwd_sm100.py:1000-1500]()
- [csrc/flash_attn/src/flash_bwd_kernel.h:200-600]()

### Deterministic Backward Pass

For deterministic training, FlashAttention supports atomic-free backward computation:

```mermaid
graph TB
    Problem["Problem: Multiple blocks update same dK/dV"]
    
    Solution1["Solution 1: Atomics<br/>Fast but non-deterministic"]
    Solution2["Solution 2: Semaphores<br/>Serialize updates<br/>Deterministic but slower"]
    
    Semaphore["Semaphore Protocol:<br/>1. Acquire lock for block<br/>2. Read-modify-write<br/>3. Release lock"]
    
    LPTScheduler["LPT Scheduler:<br/>Longest Processing Time<br/>Schedule n_blocks right-to-left<br/>Better load balancing"]
    
    Problem --> Solution1
    Problem --> Solution2
    Solution2 --> Semaphore
    Solution2 --> LPTScheduler
```

**Key Code Entities:**
- `deterministic` parameter [flash_attn/cute/interface.py:571]()
- `SingleTileLPTBwdScheduler`: LPT scheduling for backward [flash_attn/cute/tile_scheduler.py:400-500]()
- `mdQ_semaphore`, `mdK_semaphore`, `mdV_semaphore`: Semaphore tensors [flash_attn/cute/flash_bwd_sm100.py:387-389]()

**Sources:**
- [flash_attn/cute/flash_bwd_sm100.py:98-103]()
- [flash_attn/cute/tile_scheduler.py:400-600]()
- [csrc/flash_attn/flash_api.cpp:600-800]()

## Tile Scheduling Strategies

Tile schedulers determine how work (Q and K/V blocks) is distributed across GPU thread blocks.

### Scheduler Types

```mermaid
graph TB
    subgraph SingleTile["SingleTileScheduler"]
        ST_Desc["Static assignment<br/>Each CTA processes one (m_block, n_block) pair<br/>Simple but may have load imbalance"]
    end
    
    subgraph Persistent["StaticPersistentTileScheduler"]
        PT_Desc["CTAs persist and fetch work dynamically<br/>Better load balancing<br/>Higher throughput for uniform workloads"]
    end
    
    subgraph LPT["SingleTileLPTScheduler"]
        LPT_Desc["Longest Processing Time first<br/>For causal/local attention<br/>n_blocks processed right-to-left<br/>Reduces tail latency"]
    end
    
    subgraph Varlen["SingleTileVarlenScheduler"]
        VL_Desc["For variable-length sequences<br/>cu_seqlens, seqused_q/k<br/>Skip padding, process valid ranges"]
    end
    
    Choice{Workload Type?}
    
    Choice -->|"Dense, uniform"| Persistent
    Choice -->|"Causal/Local"| LPT
    Choice -->|"Variable length"| Varlen
    Choice -->|"Default"| SingleTile
```

**Key Code Entities:**
- `SingleTileScheduler`: Base static scheduler [flash_attn/cute/tile_scheduler.py:100-200]()
- `StaticPersistentTileScheduler`: Persistent scheduler [flash_attn/cute/tile_scheduler.py:200-300]()
- `SingleTileLPTScheduler`: LPT for causal [flash_attn/cute/tile_scheduler.py:300-400]()
- `SingleTileVarlenScheduler`: Variable-length scheduler [flash_attn/cute/tile_scheduler.py:500-700]()
- `TileSchedulerArguments`: Scheduler configuration [flash_attn/cute/tile_scheduler.py:50-100]()

**Comparison Table:**

| Scheduler | Use Case | Grid Dim | Work Assignment | Overhead |
|-----------|----------|----------|-----------------|----------|
| `SingleTileScheduler` | General | `(num_m_blocks, num_heads, batch)` | Static | Low |
| `StaticPersistentTileScheduler` | Dense, non-causal | `(num_SMs, 1, 1)` | Dynamic fetch | Medium |
| `SingleTileLPTScheduler` | Causal/Local | `(num_m_blocks, num_heads, batch)` | Static, reversed | Low |
| `SingleTileVarlenScheduler` | Variable-length | `(num_m_blocks, num_heads, batch)` | Static, with bounds | Medium |

**Sources:**
- [flash_attn/cute/tile_scheduler.py:1-700]()
- [flash_attn/cute/flash_fwd_sm100.py:555-591]()

## Softmax and Score Modifications

### Softcapping

Softcapping limits the magnitude of attention logits to prevent saturation:

```
softcap(x) = tanh(x / softcap_val) * softcap_val
```

This is applied to `S = Q @ K.T` before softmax.

**Implementation:**
- Applied in `apply_mask()` or as a `score_mod` [flash_attn/cute/mask.py:200-250]()
- `create_softcap_scoremod()`: Wrapper function [flash_attn/cute/utils.py:66-74]()

### FlexAttention: score_mod and mask_mod

FlexAttention allows custom score and mask modifications via user-defined functions:

```mermaid
graph LR
    subgraph ScoreMod["score_mod"]
        SM_Input["Input: S, batch_idx, head_idx, q_idx, kv_idx, aux_tensors"]
        SM_Compute["User-defined computation<br/>e.g., S * scale, bias addition"]
        SM_Output["Output: Modified scores"]
    end
    
    subgraph MaskMod["mask_mod"]
        MM_Input["Input: batch_idx, head_idx, q_idx, kv_idx, aux_tensors"]
        MM_Compute["User-defined predicate<br/>e.g., custom attention pattern"]
        MM_Output["Output: Boolean (keep/mask)"]
    end
    
    Scores["S = Q @ K.T"] --> SM_Input
    SM_Input --> SM_Compute
    SM_Compute --> SM_Output
    
    Indices["Token indices"] --> MM_Input
    MM_Input --> MM_Compute
    MM_Compute --> MM_Output
    
    SM_Output --> Softmax["Softmax"]
    MM_Output --> Mask["Set masked to -inf"]
    Mask --> Softmax
```

**Key Code Entities:**
- `score_mod` parameter: Callable for score modification [flash_attn/cute/interface.py:119]()
- `mask_mod` parameter: Callable for masking [flash_attn/cute/interface.py:120]()
- `apply_score_mod_inner()`: Apply score_mod to S [flash_attn/cute/softmax.py:200-300]()
- `apply_score_mod_bwd_inner()`: Backward through score_mod [flash_attn/cute/softmax.py:300-400]()
- `AttentionMask.apply_mask()`: Integrate mask_mod [flash_attn/cute/mask.py:130-180]()
- `aux_tensors`: Additional tensors for score/mask mods [flash_attn/cute/interface.py:125]()

**Example Usage Pattern:**
```python
def score_mod(scores, batch_idx, head_idx, q_idx, kv_idx, aux_tensors):
    # Custom modification, e.g., learned bias
    return scores + aux_tensors[0][batch_idx, head_idx, q_idx, kv_idx]

def mask_mod(batch_idx, head_idx, q_idx, kv_idx, aux_tensors):
    # Custom masking pattern
    return q_idx >= kv_idx  # Causal mask
```

**Sources:**
- [flash_attn/cute/softmax.py:200-450]()
- [flash_attn/cute/mask.py:129-180]()
- [flash_attn/cute/interface.py:119-121]()

### Hardware-Optimized Operations

FlashAttention uses hardware-specific optimizations for critical operations:

**Max Reduction (fmax_reduce):**
- SM100: Uses 3-input `fmax` instruction [flash_attn/cute/utils.py:365-388]()
- SM80/90: Uses 2-input max with unrolling [flash_attn/cute/utils.py:347-364]()

**Sum Reduction (fadd_reduce):**
- SM100: Uses packed f32x2 adds for 2x throughput [flash_attn/cute/utils.py:410-428]()
- SM80/90: Standard reduction [flash_attn/cute/utils.py:395-409]()

**Exp2 Computation:**
- Uses native `exp2` for efficiency [flash_attn/cute/utils.py:286-301]()
- Applied to `(S * scale_log2 - row_max_scaled)` for numerical stability

**Sources:**
- [flash_attn/cute/utils.py:286-429]()
- [flash_attn/cute/softmax.py:40-155]()

---

