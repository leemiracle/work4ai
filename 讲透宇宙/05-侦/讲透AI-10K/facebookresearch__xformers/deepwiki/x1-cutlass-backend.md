<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/xformers · extra page CUTLASS Backend · fetched 2026-11-19 -->

# CUTLASS Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [xformers/benchmarks/benchmark_sp24.py](xformers/benchmarks/benchmark_sp24.py)
- [xformers/csrc/attention/attention.cpp](xformers/csrc/attention/attention.cpp)
- [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp](xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp)
- [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp](xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp)
- [xformers/csrc/sparse24/compute_sparse_tile.h](xformers/csrc/sparse24/compute_sparse_tile.h)
- [xformers/csrc/sparse24/sparse24_pack.h](xformers/csrc/sparse24/sparse24_pack.h)
- [xformers/ops/fmha/cutlass.py](xformers/ops/fmha/cutlass.py)

</details>



## Purpose and Scope

This document describes the CUTLASS backend implementation for xFormers' memory-efficient attention system. The CUTLASS backend is a CUDA-based attention operator that leverages NVIDIA's CUTLASS library through PyTorch's native integration. It provides high-performance attention computation for a wide range of GPU architectures (Pascal P100 through Ada Lovelace) and supports extensive configuration options including different data types, attention biases, and tensor formats.

For information about other attention backends, see [Flash Attention Integration](#2.1.1), [Triton Split-K Backend](#2.1.3), and [Composable Kernel (CK) Backend](#2.1.4). For details on how backends are selected, see [Dispatch System](#2.2).

## Overview

The CUTLASS backend consists of two primary operator classes defined in `xformers/ops/fmha/cutlass.py`:
- **`FwOp`**: Forward pass operator implementing `AttentionFwOpBase`. [xformers/ops/fmha/cutlass.py:6-6]()
- **`BwOp`**: Backward pass operator implementing `AttentionBwOpBase`. [xformers/ops/fmha/cutlass.py:6-6]()

Both operators call PyTorch's native CUTLASS-based attention kernels registered under the `aten` namespace as `_efficient_attention_forward` and `_efficient_attention_backward`.

**Key Characteristics:**
- Supports CUDA compute capabilities 5.0 through 9.0 (P100 through H100).
- Maximum head dimension: 65,536 (significantly higher than other backends).
- Supports float32, float16, and bfloat16 data types.
- Works on GPUs without TensorCores (e.g., P100).
- LSE format: **padded** (not packed) for variable-length sequences.

Sources: [xformers/ops/fmha/cutlass.py:1-7](), [xformers/csrc/attention/attention.cpp:1-24]()

## Operator Classes

### FwOp: Forward Pass Operator

```mermaid
graph TB
    subgraph "FwOp Class Entity"
        FwOp["FwOp<br/>(AttentionFwOpBase)"]
        OPERATOR["OPERATOR:<br/>aten::_efficient_attention_forward"]
        apply["apply(inp, needs_gradient)"]
        apply_bmhk["apply_bmhk(inp, needs_gradient)"]
        not_supported["not_supported_reasons(d)"]
    end
    
    subgraph "Configuration Constants"
        devices["SUPPORTED_DEVICES:<br/>{'cuda'}"]
        dtypes["SUPPORTED_DTYPES:<br/>{float, half, bfloat16}"]
        max_k["SUPPORTED_MAX_K: 65536"]
        bias_types["SUPPORTED_ATTN_BIAS_TYPES:<br/>11 types"]
        features["SUPPORTS_DROPOUT: True<br/>SUPPORTS_CUSTOM_SCALE: True<br/>SUPPORTS_DIFFERENT_VALUE_EMBED: True<br/>SUPPORTS_BMGHK: True"]
    end
    
    subgraph "Tensor Layouts"
        inp_3d["BMK format<br/>(batch, seq, K)"]
        inp_4d["BMHK format<br/>(batch, seq, heads, K)"]
        inp_5d["BMGHK format<br/>(batch, seq, groups, heads, K)"]
    end
    
    FwOp --> OPERATOR
    FwOp --> apply
    apply --> apply_bmhk
    apply --> inp_3d
    apply --> inp_4d
    apply --> inp_5d
    
    inp_5d --> |"Multi-stream execution"|apply_bmhk
    
    FwOp --> devices
    FwOp --> dtypes
    FwOp --> max_k
    FwOp --> bias_types
    FwOp --> features
```

**Primary Methods:**

The forward operator handles various input dimensions and dispatches to the underlying CUDA implementation. While the Python entry points are in `xformers/ops/fmha/cutlass.py`, the logic mirrors the grouped/batched dispatch seen in C++ backends like Composable Kernel.

| Method | Purpose |
|--------|---------|
| `apply()` | Main entry point, handles format conversion. |
| `apply_bmhk()` | Core implementation for BMHK (Batch, M-sequence, Heads, K-dim) format. |
| `not_supported_reasons()` | Validates input compatibility (alignment, dtype, etc.). |

**Special Handling for BMGHK Format:**

For 5D tensors (grouped query attention), the operator:
1. If `H=1` (heads per group), squeezes the dimension for efficiency.
2. Otherwise, creates separate CUDA streams for each group and runs them in parallel.
3. Concatenates results across the group dimension.

Sources: [xformers/ops/fmha/cutlass.py:6-6](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:50-71]()

### BwOp: Backward Pass Operator

```mermaid
graph TB
    subgraph "BwOp Class Entity"
        BwOp["BwOp<br/>(AttentionBwOpBase)"]
        OPERATOR_BW["OPERATOR:<br/>aten::_efficient_attention_backward"]
        apply_bw["apply(ctx, inp, grad)"]
        not_supported_bw["not_supported_reasons(d)"]
    end
    
    subgraph "Operator Capabilities"
        bias_grad["SUPPORTS_ATTN_BIAS_GRAD:<br/>True"]
        dropout_bw["SUPPORTS_DROPOUT:<br/>True"]
        scale_bw["SUPPORTS_CUSTOM_SCALE:<br/>True"]
        embed_bw["SUPPORTS_DIFFERENT_VALUE_EMBED:<br/>True"]
    end
    
    subgraph "Data Inputs"
        ctx["Context:<br/>out, lse, rng_state"]
        inp_bw["Inputs:<br/>query, key, value, attn_bias"]
        grad_out["grad: gradient from upstream"]
    end
    
    subgraph "Gradient Outputs"
        grads["Gradients:<br/>dq, dk, dv, db"]
    end
    
    BwOp --> OPERATOR_BW
    BwOp --> apply_bw
    BwOp --> bias_grad
    BwOp --> dropout_bw
    BwOp --> scale_bw
    BwOp --> embed_bw
    
    ctx --> apply_bw
    inp_bw --> apply_bw
    grad_out --> apply_bw
    apply_bw --> grads
```

**Key Differences from Forward:**
- Maximum K limited to 65,536 (same as forward).
- Fewer supported bias types (7 vs 11) due to gradient computation constraints.
- Requires properly formatted LSE (LogSumExp) from the forward pass.
- Can compute bias gradients when `attn_bias` requires gradient.

Sources: [xformers/ops/fmha/cutlass.py:6-6](), [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:36-61]()

## Supported Features

### Data Types and Devices

The CUTLASS backend supports a wide variety of hardware by utilizing generic CUDA kernels.

- **float32**: Supported on SM 6.0+ (Pascal).
- **float16**: Supported on SM 6.0+ (Pascal).
- **bfloat16**: Supported on SM 8.0+ (Ampere).

**Alignment Requirements:**
The CUTLASS backend has specific memory alignment requirements based on GPU architecture:
- SM 8.0+: 4-element alignment for matrix dimensions.
- SM 7.0+ with TensorCores: 128-bit alignment.
- Query and value tensors must have stride-1 in the last dimension.

Sources: [xformers/csrc/sparse24/sparse24_pack.h:17-22](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:113-117]()

### Attention Bias Types

The CUTLASS backend supports 11 forward bias types including `None`, `LowerTriangularMask`, `BlockDiagonalMask`, and `BlockDiagonalCausalLocalAttentionMask`. The backward pass supports a subset (7 types) that allow for efficient gradient calculation.

### Custom Mask Type Encoding

The C++ backend uses integer codes to identify causal mask patterns.
- `NoCustomMask = 0`
- `CausalFromTopLeft = 1`
- `CausalFromBottomRight = 2`

Sources: [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:66-66]()

## Architecture and Data Flow

### Forward Pass Execution Flow

1. **Input Validation**: Determines tensor format (BMK, BMHK, BMGHK).
2. **Format Conversion**: BMGHK tensors are either squeezed or split by group.
3. **Sequence Info Extraction**: For block-diagonal masks, extracts `seqstart_q`, `seqstart_k`, and max lengths. [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:56-63]()
4. **Kernel Invocation**: Calls PyTorch's CUTLASS operator.
5. **Context Creation**: Packages outputs (out, logsumexp, rng_state) for the backward pass. [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:130-140]()

### Backward Pass Execution Flow

1. **RNG Recovery**: Extracts `rng_seed` and `rng_offset` from context if dropout was used. [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:57-58]()
2. **Gradient Allocation**: Allocates tensors for `dq`, `dk`, `dv`. It may create a single contiguous chunk for `dk` and `dv` if they were aliased in the forward pass. [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:142-155]()
3. **Bias Gradient**: If the bias requires gradient, `db` is computed. [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:179-189]()
4. **Kernel Execution**: Invokes the `aten::_efficient_attention_backward` operator.

Sources: [xformers/csrc/attention/hip_fmha/attention_backward_generic_ck_tiled.cpp:36-191]()

## Variable Sequence Length Handling

### LSE Format: Padded vs Packed

CUTLASS uses **padded LSE format** for variable-length sequences. This means the LogSumExp tensor is shaped `[num_seq, heads, max_seqlen]`, where `max_seqlen` is the maximum length across all sequences in the batch.

### Sequence Info Extraction

The C++ layer receives `seqstart_q` and `seqstart_k` as `at::Tensor` objects. These contain the cumulative sequence lengths (offsets) used to index into the concatenated query and key/value tensors.

Sources: [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:58-61](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:94-105]()

## 2:4 Structured Sparsity Support

The CUTLASS backend infrastructure also supports 2:4 structured sparsity operations. This includes greedy algorithms for selecting the largest values in 4x4 tiles to satisfy the 2:4 constraint (at most 2 values per row and column).

```mermaid
graph LR
    subgraph "Sparsification Logic"
        LargestValuesGreedy["LargestValuesGreedy"]
        LineByLine["LineByLine"]
        IdentityOp["IdentityOp"]
        AbsOp["AbsOp"]
    end
    
    subgraph "Data Flow"
        Tile4x4["Tile4x4Accessor"]
        Indices["Indices4x4 (bitmask)"]
        Packed["Tile4x4Packed"]
    end
    
    Tile4x4 --> LargestValuesGreedy
    LargestValuesGreedy --> |"Greedy Selection"|Indices
    Indices --> pack_4x4
    pack_4x4 --> Packed
```

**Key Sparsity Functions:**
- `LargestValuesGreedy`: Selects the largest 8 values in a 4x4 tile that fit row/column constraints. [xformers/csrc/sparse24/compute_sparse_tile.h:68-119]()
- `warp_shuffle_meta`: Orchestrates warp-level communication to pack sparsity metadata into the format required by NVIDIA Tensor Cores. [xformers/csrc/sparse24/sparse24_pack.h:45-101]()

Sources: [xformers/csrc/sparse24/compute_sparse_tile.h:1-188](), [xformers/csrc/sparse24/sparse24_pack.h:1-210](), [xformers/benchmarks/benchmark_sp24.py:101-108]()

## Performance Characteristics

### When CUTLASS is Selected

The dispatch system prioritizes CUTLASS in the following scenarios:
1. **Large Head Dimensions**: When `K > 256`, as Flash Attention is typically restricted to smaller K.
2. **Older Hardware**: On Pascal or Volta GPUs where Flash Attention v2/v3 may not be available.
3. **High Precision**: When `float32` is required for numerical stability.
4. **Complex Bias**: For specific attention bias combinations not yet optimized in Triton or Flash backends.

Sources: [xformers/benchmarks/benchmark_sp24.py:115-167](), [xformers/csrc/attention/hip_fmha/attention_forward_generic_ck_tiled.cpp:120-126]()

---

