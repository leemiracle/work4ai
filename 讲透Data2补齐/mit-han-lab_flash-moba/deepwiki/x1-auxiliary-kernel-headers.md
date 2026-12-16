<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · extra page Auxiliary Kernel Headers · fetched 2026-11-22 -->

# Auxiliary Kernel Headers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_moba/src/alibi.h](csrc/flash_moba/src/alibi.h)
- [csrc/flash_moba/src/block_info.h](csrc/flash_moba/src/block_info.h)
- [csrc/flash_moba/src/dropout.h](csrc/flash_moba/src/dropout.h)
- [csrc/flash_moba/src/philox.cuh](csrc/flash_moba/src/philox.cuh)
- [csrc/flash_moba/src/philox_unpack.cuh](csrc/flash_moba/src/philox_unpack.cuh)
- [csrc/flash_moba/src/rotary.h](csrc/flash_moba/src/rotary.h)

</details>



This page documents the supporting C++/CUDA headers used by the FlashMoBA attention kernels. These headers provide essential functionality for positional encoding (ALiBi, RoPE), stochastic regularization (Dropout), random number generation (Philox), and sequence metadata management (`BlockInfo`).

## Overview of Auxiliary Headers

The auxiliary headers provide modular implementations of transformer-specific features that are fused into the main attention loops in `flash_fwd_kernel.h` and `flash_bwd_kernel.h`.

| Header | Purpose | Key Entities |
|:---|:---|:---|
| `block_info.h` | Tracks sequence boundaries for variable-length (varlen) batches. | `BlockInfo` |
| `alibi.h` | Implements Attention with Linear Biases (ALiBi). | `Alibi` |
| `rotary.h` | Implements Rotary Positional Embeddings (RoPE). | `copy_rotary_interleaved`, `copy_rotary_contiguous` |
| `dropout.h` | Philox-based dropout implementation for training. | `Dropout` |
| `philox.cuh` | Core Philox 4x32 random number generator. | `philox`, `philox_single_round` |

### Code Entity Mapping

The following diagram shows how high-level attention features map to specific C++ structs and functions within the auxiliary headers.

**Feature to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Sequence Indexing"]
        B["Positional Bias"]
        C["Rotary Embedding"]
        D["Stochasticity"]
    end

    subgraph "Code Entity Space"
        A1["struct BlockInfo"]
        B1["struct Alibi"]
        C1["copy_rotary_interleaved()"]
        C2["copy_rotary_contiguous()"]
        D1["struct Dropout"]
        D2["philox()"]
    end

    A --> A1
    B --> B1
    C --> C1
    C --> C2
    D --> D1
    D1 --> D2
    
    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
Sources: [csrc/flash_moba/src/block_info.h:15-47](), [csrc/flash_moba/src/alibi.h:18-73](), [csrc/flash_moba/src/rotary.h:25-81](), [csrc/flash_moba/src/dropout.h:15-95]()

---

## BlockInfo: Varlen Sequence Tracking

The `BlockInfo` struct is responsible for calculating offsets and lengths for sequences within a packed "varlen" batch. It interprets the `cu_seqlens_q` and `cu_seqlens_k` arrays to locate the start of a specific sequence for a given batch ID `bidb`.

### Implementation Details
- **Cumulative Sums**: It calculates `sum_s_q` and `sum_s_k`, which are the starting indices of the current sequence in the packed tensor [csrc/flash_moba/src/block_info.h:19-20]().
- **Actual Sequence Length**: It derives `actual_seqlen_q` and `actual_seqlen_k` by subtracting consecutive cumulative sum values [csrc/flash_moba/src/block_info.h:21-26]().
- **Offset Calculation**: The `q_offset` and `k_offset` functions provide the global memory pointer offset for the specific batch element [csrc/flash_moba/src/block_info.h:31-38]().

Sources: [csrc/flash_moba/src/block_info.h:1-51]()

---

## ALiBi (Attention with Linear Biases)

The `Alibi` struct implements the slope-based bias added to the attention scores before the softmax operation.

### Logic Flow
The bias is calculated differently based on whether the kernel is in causal mode:
1. **Causal**: The bias vector is identical across rows, calculated as `alibi_slope * col_idx` [csrc/flash_moba/src/alibi.h:39-51]().
2. **Non-Causal**: The bias depends on both row and column indices: `-alibi_slope * abs(row_idx + max_seqlen_k - max_seqlen_q - col_idx)` [csrc/flash_moba/src/alibi.h:52-70]().

Sources: [csrc/flash_moba/src/alibi.h:1-75]()

---

## Rotary Embeddings (RoPE)

`rotary.h` provides functions to apply rotary embeddings to Query (Q) and Key (K) tensors during the loading process from global memory to shared memory/registers.

### Supported Modes
- **Interleaved**: `copy_rotary_interleaved` applies RoPE where real and imaginary components are adjacent (e.g., $[x_0, x_1, x_2, x_3, ...]$ becomes $[(x_0+ix_1)e^{i\theta}, ...]$) [csrc/flash_moba/src/rotary.h:25-81]().
- **Contiguous**: `copy_rotary_contiguous` applies RoPE where real and imaginary components are separated by a half-dimension offset [csrc/flash_moba/src/rotary.h:88-94]().

### Precision Handling
The kernel converts `half_t` or `bfloat16_t` values to `float` to perform the rotation (complex multiplication) for numerical stability before converting back to the original type [csrc/flash_moba/src/rotary.h:57-72]().

Sources: [csrc/flash_moba/src/rotary.h:1-123]()

---

## Dropout and Philox RNG

FlashMoBA uses a Philox-based counter-mode random number generator to ensure deterministic dropout masks across forward and backward passes.

### Philox RNG
The `philox` function in `philox.cuh` implements 10 rounds of the Philox algorithm [csrc/flash_moba/src/philox.cuh:33-51](). It takes a `seed`, `subsequence` (usually based on batch/head index), and an `offset` (usually based on thread/pixel index).

### Dropout Application
The `Dropout` struct manages the thresholding logic:
- **Seed/Offset Setup**: The offset is uniquely calculated per batch, head, and thread to ensure no overlap in the random stream [csrc/flash_moba/src/dropout.h:20-26]().
- **Vectorized Masking**: For performance, it uses the `set.le.u32.f16x2` PTX instruction to compare two 16-bit random values against the dropout threshold simultaneously [csrc/flash_moba/src/dropout.h:58-76]().

**Data Flow: Random Number Generation to Dropout Mask**
```mermaid
graph LR
    subgraph "Input Parameters"
        Seed["seed"]
        Offset["offset"]
        BID["bid"]
        HID["hid"]
    end

    subgraph "philox.cuh"
        P1["philox_single_round"]
        P2["philox()"]
    end

    subgraph "dropout.h"
        D1["Dropout constructor"]
        D2["apply_dropout()"]
        D3["PTX: set.le.u32.f16x2"]
    end

    Seed --> D1
    BID --> D1
    HID --> D1
    D1 --> P2
    P2 --> P1
    P1 --> D2
    D2 --> D3
    D3 --> Result["Masked Tensor"]
```
Sources: [csrc/flash_moba/src/philox.cuh:33-51](), [csrc/flash_moba/src/dropout.h:15-95]()

---

