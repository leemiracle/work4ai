<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 4 Blackwell (SM100/SM120) Architecture · fetched 2026-11-17 -->

# Blackwell (SM100) Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [tests/cute/test_flash_attn.py](tests/cute/test_flash_attn.py)
- [tests/cute/test_flash_attn_race_condition.py](tests/cute/test_flash_attn_race_condition.py)

</details>



This document describes the SM100 (Blackwell architecture) implementation of FlashAttention, which represents the most advanced GPU architecture support in the codebase. The SM100 implementation leverages cutting-edge hardware features including TMA (Tensor Memory Accelerator), UMMA (Unified MMA), and TMEM (Tensor Memory) to achieve high performance.

For general architecture dispatch and interface details, see [Architecture Dispatch System](#2.2). For forward pass algorithms, see [Forward Pass Algorithm](#4.1). For backward pass algorithms, see [Backward Pass Algorithm](#4.2).

## Overview and Architecture Selection

The SM100 implementation is written entirely in Python using the CuTe DSL (Domain Specific Language) rather than C++/CUDA. It is automatically selected when running on Blackwell GPUs (compute capability 10.x) through the architecture dispatch system in `interface.py`.

**Architecture Dispatch Flow**

```mermaid
graph TD
    A["flash_attn_func<br/>(interface.py)"]
    B["Get compute capability"]
    C{"Compute<br/>capability?"}
    D["FlashAttentionForwardSm100<br/>(flash_fwd_sm100.py)"]
    E["FlashAttentionForwardSm90<br/>(flash_fwd_sm90.py)"]
    F["FlashAttentionForwardSm80<br/>(flash_fwd.py)"]
    
    A --> B
    B --> C
    C -->|"10.x"| D
    C -->|"9.x"| E
    C -->|"8.x"| F
```

Sources: [flash_attn/cute/interface.py:245-471]()

## Hardware Features

The SM100 implementation exploits several Blackwell-specific hardware capabilities:

| Feature | Description | Usage in Implementation |
|---------|-------------|------------------------|
| **TMA** | Tensor Memory Accelerator for efficient bulk memory transfers | Asynchronous loading of Q, K, V tensors from global memory to shared memory |
| **UMMA** | Unified Matrix Multiply-Accumulate with TMEM support | Matrix multiplications with one operand in TMEM |
| **TMEM** | On-chip Tensor Memory (512 columns capacity) | Stores intermediate S, P, O tensors during computation |
| **Named Barriers** | Hardware synchronization primitives | Coordinates multiple warp groups |
| **Warp Groups** | Groups of 128 threads (4 warps) | Specialized roles: softmax, correction, MMA, load, epilogue |

Sources: [flash_attn/cute/flash_fwd_sm100.py:1-57](), [flash_attn/cute/flash_bwd_sm100.py:1-41]()

## Forward Pass Architecture

### Class Structure

The `FlashAttentionForwardSm100` class encapsulates the forward pass implementation with the following key attributes:

**FlashAttentionForwardSm100 Configuration**

```mermaid
graph TB
    subgraph "FlashAttentionForwardSm100 Class"
        A["Tile Configuration"]
        B["Memory Layout"]
        C["Warp Organization"]
        D["Pipeline Stages"]
    end
    
    A --> A1["m_block_size: 128<br/>n_block_size: 128<br/>head_dim_padded<br/>head_dim_v_padded"]
    B --> B1["TMEM Offsets<br/>Shared Memory Layouts<br/>TMA Descriptors"]
    C --> C1["softmax0_warp_ids: 0-3<br/>softmax1_warp_ids: 4-7<br/>correction_warp_ids: 8-11<br/>mma_warp_id: 12<br/>epilogue_warp_ids: 13<br/>load_warp_ids: 14<br/>empty_warp_ids: 15"]
    D --> D1["q_stage: 2<br/>kv_stage: 3-4<br/>acc_stage: 1<br/>epi_stage: 2"]
```

Sources: [flash_attn/cute/flash_fwd_sm100.py:68-215]()

### TMEM Memory Layout

The TMEM (Tensor Memory) provides 512 columns of on-chip storage allocated as follows:

```mermaid
graph LR
    subgraph "TMEM Layout (512 columns total)"
        A["S0/P0<br/>offset: 0<br/>size: n_block_size"]
        B["S1/P1<br/>offset: n_block_size<br/>size: n_block_size"]
        C["O0<br/>offset: S1+n_block<br/>size: head_dim_v"]
        D["O1<br/>offset: O0+hdim_v<br/>size: head_dim_v"]
    end
    
    A --> B
    B --> C
    C --> D
```

The TMEM stores:
- **S (scores)**: Intermediate attention scores from Q@K^T
- **P (probabilities)**: Softmax-normalized attention weights
- **O (output)**: Accumulated output for two Q tiles (double buffering)

Sources: [flash_attn/cute/flash_fwd_sm100.py:179-193]()

### Forward Pass Pipeline

The forward pass uses a multi-stage pipeline to overlap computation with memory transfers:

**Forward Pipeline Stages**

```mermaid
graph TD
    subgraph "Per N-Block Iteration"
        A["TMA Load K, V<br/>(warp 14)"]
        B["UMMA: S = Q @ K^T<br/>(warp 12, TMEM)"]
        C["Softmax0 & Softmax1<br/>(warps 0-7)"]
        D["UMMA: O += P @ V<br/>(warp 12, TMEM)"]
        E["Correction<br/>(warps 8-11)"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

Key warp specialization:
- **Load warps (14)**: Execute TMA operations to load K, V from global memory
- **MMA warp (12)**: Execute UMMA instructions for Q@K^T and P@V
- **Softmax warps (0-7)**: Two groups process softmax in parallel for two Q tiles
- **Correction warps (8-11)**: Rescale accumulated output when row max changes
- **Epilogue warps (13)**: Store final output to global memory

Sources: [flash_attn/cute/flash_fwd_sm100.py:148-178]()

### Forward Kernel Entry Point

```mermaid
graph TD
    A["__call__<br/>(Python entry point)"]
    B["Setup tensor layouts<br/>Transpose to (s,d,h,b)"]
    C["Create TMA descriptors<br/>for Q, K, V, O"]
    D["Initialize TileScheduler<br/>(persistent/varlen)"]
    E["Launch kernel<br/>with grid/block config"]
    F["kernel method<br/>(CUDA kernel)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

The `__call__` method performs setup and launches the actual CUDA kernel:
- Transposes input tensors to optimize memory access patterns
- Creates TMA descriptors for bulk tensor operations
- Configures tile scheduler based on sequence length and causality
- Launches kernel with 512 threads (16 warps) per CTA

Sources: [flash_attn/cute/flash_fwd_sm100.py:246-598]()

## Backward Pass Architecture

The SM100 backward pass implements a sophisticated three-stage pipeline that enables better parallelization and memory efficiency compared to single-stage approaches.

### Three-Stage Pipeline Overview

```mermaid
graph LR
    A["Stage 1:<br/>Preprocess<br/>(compute dPsum, LSE)"]
    B["Stage 2:<br/>Main Kernel<br/>(compute dK, dV, dQaccum)"]
    C["Stage 3:<br/>Postprocess<br/>(finalize dQ)"]
    
    A --> B
    B --> C
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

This three-stage approach allows:
- **Preprocessing** to be done once per sequence independently
- **Main kernel** to run in parallel across different n-blocks
- **Postprocessing** to efficiently reduce partial results

Sources: [flash_attn/cute/flash_bwd_sm100.py:43-129]()

### Backward Class Configuration

The `FlashAttentionBackwardSm100` class manages the backward pass with specialized warp assignments:

**Backward Warp Organization**

```mermaid
graph TB
    subgraph "16 Warps (512 threads)"
        A["Reduce Warps<br/>IDs: 0-3<br/>dQ reduction"]
        B["Compute Warps<br/>IDs: 4-11<br/>Main computation"]
        C["MMA Warp<br/>ID: 12<br/>UMMA ops"]
        D["Load Warp<br/>ID: 13<br/>TMA loads"]
        E["Epilogue Warp<br/>ID: 14<br/>dK/dV store"]
        F["Empty Warp<br/>ID: 15<br/>Unused"]
    end
    
    A -.-> G["NamedBarrier:<br/>dQaccReduce"]
    B -.-> H["NamedBarrier:<br/>Compute"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [flash_attn/cute/flash_bwd_sm100.py:123-155]()

### Backward TMEM Layout

```mermaid
graph LR
    subgraph "TMEM Allocation (512 columns)"
        A["S/P<br/>offset: 0<br/>overlap"]
        B["dV<br/>offset: tile_n"]
        C["dP/dQ<br/>offset: dV+hdim_v<br/>overlap"]
        D["dK/dS<br/>offset: dP+tile_m<br/>overlap"]
    end
    
    A --> B
    B --> C
    C --> D
```

The backward pass carefully overlaps TMEM allocations:
- S and P share the same space (used at different times)
- dP and dQ share space (different computation phases)
- dK and dS share space (different computation phases)

Sources: [flash_attn/cute/flash_bwd_sm100.py:169-176]()

### Main Backward Kernel Computation

The main backward kernel computes gradients through the following sequence:

**Backward Computation Flow**

```mermaid
graph TD
    A["Load Q, K, V, dO, LSE, dPsum"]
    B["Compute S = K @ Q^T<br/>(to TMEM)"]
    C["Compute P = softmax(S)<br/>(in TMEM)"]
    D["Compute dP = V @ dO^T"]
    E["Apply online softmax backward<br/>dS = P * (dP - dPsum)"]
    F["Accumulate dV += P^T @ dO<br/>(to shared mem)"]
    G["Accumulate dK += dS^T @ Q<br/>(to shared mem)"]
    H["Accumulate dQ += dS @ K<br/>(to dQaccum)"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
```

Sources: [flash_attn/cute/flash_bwd_sm100.py:780-1027]()

### Backward Preprocessing Kernel

The preprocessing kernel (`FlashAttentionBackwardPreprocess`) computes values needed by the main backward kernel:

```mermaid
graph TD
    A["Input: Q, K, V, O, dO, LSE"]
    B["Compute dPsum = sum(dO * O)<br/>per row"]
    C["Convert LSE to log2 scale"]
    D["Store dPsum, LSE_log2<br/>to global memory"]
    
    A --> B
    B --> C
    C --> D
```

These preprocessed values are used by the main kernel to:
- Compute the softmax backward pass correctly (via dPsum)
- Avoid recomputing exponentials (via pre-scaled LSE)

Sources: [flash_attn/cute/flash_bwd_preprocess.py:1-200]()

### Backward Postprocessing Kernel

The postprocessing kernel (`FlashAttentionBackwardPostprocess`) finalizes dQ gradients:

```mermaid
graph TD
    A["Input: dQaccum<br/>(partial sums)"]
    B["Load dQaccum tile"]
    C["Convert FP32 -> FP16/BF16"]
    D["TMA store to dQ"]
    E["Handle deterministic<br/>semaphore if needed"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

For deterministic mode, the postprocessing kernel uses semaphores to ensure atomic accumulation order when GQA requires multiple CTAs to write to the same dK/dV locations.

Sources: [flash_attn/cute/flash_bwd_postprocess.py:1-300]()

## Shared Memory Layouts

Both forward and backward passes use carefully designed shared memory layouts optimized for the SM100 architecture.

### Swizzling and Bank Conflict Avoidance

Shared memory layouts use swizzling patterns to avoid bank conflicts:

```mermaid
graph TD
    A["make_smem_layout_a<br/>make_smem_layout_b"]
    B["Apply swizzle pattern<br/>S<3,4,3> for 128-bit"]
    C["Align to TMEM copy atoms"]
    D["Multi-stage buffering<br/>(2-4 stages)"]
    
    A --> B
    B --> C
    C --> D
```

The swizzle pattern `S<3,4,3>` means:
- Bit manipulation with 3 bits, 4 elements per group, 3-bit shift
- Ensures different threads access different banks
- Compatible with 128-bit vectorized loads

Sources: [flash_attn/cute/flash_fwd_sm100.py:375-432](), [flash_attn/cute/flash_bwd_sm100.py:258-365]()

### Shared Memory Stage Management

The forward pass manages multiple pipeline stages:

| Buffer | Stages | Purpose |
|--------|--------|---------|
| Q | 2 | Double buffer for two Q tiles per CTA |
| K | 3-4 | Pipeline K tiles (4 stages for FP8) |
| V | 3-4 | Pipeline V tiles (4 stages for FP8) |
| O | 2 | Epilogue double buffering |

Sources: [flash_attn/cute/flash_fwd_sm100.py:216-244]()

## Tile Scheduling

The SM100 implementation supports multiple tile scheduling strategies based on the attention pattern and sequence configuration.

### Tile Scheduler Selection

```mermaid
graph TD
    A["Determine tile scheduler"]
    B{"Varlen?"}
    C{"Causal/Local?"}
    D{"Persistent?"}
    E["SingleTileVarlenScheduler"]
    F["SingleTileLPTScheduler<br/>(Longest Processing Time)"]
    G["StaticPersistentTileScheduler"]
    H["SingleTileScheduler"]
    
    A --> B
    B -->|Yes| E
    B -->|No| C
    C -->|Yes| F
    C -->|No| D
    D -->|Yes| G
    D -->|No| H
```

Scheduler characteristics:
- **SingleTileVarlenScheduler**: Handles variable-length sequences with cu_seqlens
- **SingleTileLPTScheduler**: Processes causal attention in reverse order for load balancing
- **StaticPersistentTileScheduler**: Keeps CTAs persistent for better cache utilization
- **SingleTileScheduler**: Basic dynamic scheduling

Sources: [flash_attn/cute/flash_fwd_sm100.py:554-591](), [flash_attn/cute/flash_bwd_sm100.py:591-620]()

## Score Modification and FlexAttention

The SM100 implementation includes full support for score modification (FlexAttention), enabling user-defined attention patterns.

### Score Modification Application

```mermaid
graph TD
    A["Compute S = Q @ K^T"]
    B["Apply score_mod function<br/>per element"]
    C["score_mod receives:<br/>- batch_idx<br/>- head_idx<br/>- q_idx<br/>- kv_idx<br/>- aux_tensors"]
    D["Return modified score"]
    E["Continue with softmax"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

When `score_mod` is provided:
- Each element of S is passed to the user function
- Function receives position indices and optional auxiliary tensors
- Modified scores are used for subsequent softmax computation
- Backward pass also supports `score_mod_bwd` for gradient modification

Sources: [flash_attn/cute/flash_fwd_sm100.py:84-133](), [flash_attn/cute/softmax.py:320-446]()

### Vector Size for Score Modification

When auxiliary tensors are present (for FlexAttention), the implementation uses:
- `vec_size = 1`: Process elements individually to handle per-element indices
- `vec_size = 2`: Default for standard attention (process pairs for efficiency)

This trade-off balances flexibility with performance.

Sources: [flash_attn/cute/flash_fwd_sm100.py:130-134]()

## Deterministic Mode

The backward pass supports deterministic execution, ensuring reproducible results even with parallel accumulation.

### Deterministic Accumulation Strategy

```mermaid
graph TD
    A["Multiple CTAs compute<br/>partial dK/dV"]
    B["Use atomic semaphores<br/>for ordering"]
    C["Wait for previous CTA<br/>to finish"]
    D["Accumulate partial result"]
    E["Signal next CTA"]
    F["Postprocess reduces<br/>to final gradient"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Deterministic mode is required for:
- GQA (Grouped Query Attention) where multiple Q heads share K/V heads
- Ensuring bit-exact reproducibility across runs
- Debugging and testing scenarios

The implementation uses:
- `mdQ_semaphore`, `mdK_semaphore`, `mdV_semaphore` tensors
- Atomic operations via named barriers
- Ordered accumulation per n-block

Sources: [flash_attn/cute/flash_bwd_sm100.py:103](), [flash_attn/cute/interface.py:571](), [flash_attn/cute/interface.py:689-693]()

## Key API Methods

### FlashAttentionForwardSm100.__call__

Entry point for forward pass:
- Input: Q, K, V tensors with shapes `(b, s, h, d)` or varlen format
- Output: O (output), LSE (log-sum-exp for backward pass)
- Handles tensor layout transformations and TMA descriptor creation
- Launches CUDA kernel with appropriate grid/block configuration

Sources: [flash_attn/cute/flash_fwd_sm100.py:246-279]()

### FlashAttentionBackwardSm100.__call__

Entry point for backward pass main kernel:
- Input: Q, K, V, dO, LSE, dPsum (from preprocessing)
- Output: dQ (via accumulator), dK, dV
- Manages three-stage pipeline coordination
- Handles GQA accumulation with deterministic semaphores

Sources: [flash_attn/cute/flash_bwd_sm100.py:367-779]()

### TMA Operations

Tensor Memory Accelerator operations are set up through helper functions:

```mermaid
graph LR
    A["make_tiled_tma_atom_A/B"]
    B["Create TMA descriptor"]
    C["Bind to global tensor"]
    D["Configure tile shape"]
    E["Return tma_atom, tma_tensor"]
    
    A --> B
    B --> C
    C --> D
    D --> E
```

TMA atoms enable:
- Asynchronous bulk transfers between global and shared memory
- Automatic address calculation and striding
- Integration with async pipelines for overlapped execution

Sources: [flash_attn/cute/flash_fwd_sm100.py:492-575](), [flash_attn/cute/flash_bwd_sm100.py:531-575]()

## Performance Characteristics

The SM100 implementation achieves high performance through:

| Optimization | Mechanism | Benefit |
|--------------|-----------|---------|
| **TMA Loads** | Hardware-accelerated bulk transfers | Reduces load latency, increases bandwidth |
| **TMEM Storage** | On-chip storage for S, P, O | Eliminates shared memory bottleneck |
| **Warp Specialization** | Dedicated warps for different tasks | Better instruction throughput |
| **Multi-stage Pipeline** | Overlap load, compute, store | Hides memory latency |
| **Persistent Kernels** | CTAs reuse loaded data | Better cache utilization |
| **Double Buffering** | Process two Q tiles per CTA | Amortizes overhead |

The backward pass's three-stage design specifically enables:
- Parallel processing of different n-blocks without synchronization
- Reduced shared memory pressure (preprocessing separates concerns)
- Efficient accumulation patterns for GQA

Sources: [flash_attn/cute/flash_fwd_sm100.py:1-57](), [flash_attn/cute/flash_bwd_sm100.py:1-129]()

## Integration Points

### Interface Integration

The SM100 kernels are instantiated and compiled through `_flash_attn_fwd` and `_flash_attn_bwd` in `interface.py`:

```python
if compute_capability == 10:
    fa_fwd = FlashAttentionForwardSm100(
        head_dim, head_dim_v, qhead_per_kvhead=qhead_per_kvhead,
        is_causal=causal, is_local=local, is_split_kv=is_split_kv,
        pack_gqa=pack_gqa, m_block_size=m_block_size, 
        n_block_size=n_block_size, is_persistent=...,
        score_mod=score_mod, mask_mod=mask_mod, has_aux_tensors=...
    )
```

Sources: [flash_attn/cute/interface.py:446-472]()

### Compilation and Caching

The implementation uses CuTe DSL's JIT compilation with caching:
- Kernels are compiled on first use for specific configurations
- Compile cache key includes dtype, head_dim, causality, score_mod hash, etc.
- Subsequent calls with same configuration reuse compiled kernel
- Enables fast iteration while maintaining performance

Sources: [flash_attn/cute/interface.py:374-494]()

---

