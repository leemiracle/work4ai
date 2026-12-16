<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 10 Positional Encodings · fetched 2026-11-19 -->

# Positional Encodings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/flash_attn/src/block_info.h](csrc/flash_attn/src/block_info.h)
- [csrc/flash_attn/src/flash_bwd_preprocess_kernel.h](csrc/flash_attn/src/flash_bwd_preprocess_kernel.h)
- [csrc/flash_attn/src/kernel_traits.h](csrc/flash_attn/src/kernel_traits.h)
- [csrc/flash_attn/src/rotary.h](csrc/flash_attn/src/rotary.h)
- [csrc/flash_attn/src/utils.h](csrc/flash_attn/src/utils.h)
- [flash_attn/models/gpt.py](flash_attn/models/gpt.py)
- [flash_attn/modules/block.py](flash_attn/modules/block.py)
- [flash_attn/modules/mha.py](flash_attn/modules/mha.py)
- [flash_attn/modules/mlp.py](flash_attn/modules/mlp.py)
- [flash_attn/ops/fused_dense.py](flash_attn/ops/fused_dense.py)
- [hopper/flash.h](hopper/flash.h)
- [hopper/flash_api.cpp](hopper/flash_api.cpp)
- [hopper/flash_attn_interface.py](hopper/flash_attn_interface.py)
- [hopper/flash_fwd_launch_template.h](hopper/flash_fwd_launch_template.h)
- [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp](hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp)
- [hopper/setup.py](hopper/setup.py)
- [hopper/test_flash_attn.py](hopper/test_flash_attn.py)
- [hopper/utils.h](hopper/utils.h)
- [tests/modules/test_mlp_parallel.py](tests/modules/test_mlp_parallel.py)

</details>



## Purpose and Scope

This document describes the positional encoding mechanisms supported in FlashAttention. Positional encodings provide the attention mechanism with information about token positions in sequences, which is critical for many transformer architectures.

The codebase supports several positional encoding strategies:

1. **Rotary Position Embeddings (RoPE)** - The primary mechanism, implemented as a standalone module
2. **Learnable Sink Tokens** - Position-specific learnable embeddings for designated tokens
3. **Position-Aware Score Modifications** - Framework for implementing ALiBi and other position-dependent biases
4. **Position-Aware Masking** - Causal and local attention windows (covered in detail in [Causal and Local Attention](#5.2))

For general attention masking patterns, see [Causal and Local Attention](#5.2). For advanced score modifications including softcapping, see [Softmax and Score Modifications](#4.4).

## Rotary Position Embeddings (RoPE)

### Overview

Rotary Position Embeddings (RoPE) encode position information by rotating the query and key vectors in the complex plane. Unlike absolute positional encodings that are added to token embeddings, RoPE is applied during the attention computation itself by rotating Q and K tensors based on their positions.

**Key Properties:**
- Applied to Q and K tensors only (not V)
- Preserves relative position information
- Enables length extrapolation
- Supports both interleaved and non-interleaved rotation modes
- Efficient Triton kernel implementation

**Architecture Overview:**

```mermaid
graph TB
    subgraph "RoPE Module Architecture"
        Input["Input Tensor<br/>(batch, seqlen, nheads, headdim)"]
        RotaryEmb["RotaryEmbedding Module<br/>rotary.py:RotaryEmbedding"]
        CosSin["cos/sin Embeddings<br/>(seqlen_rotary, rotary_dim/2)"]
        
        ApplyFunc["apply_rotary_emb()<br/>rotary.py:93-123"]
        ApplyClass["ApplyRotaryEmb (autograd)<br/>rotary.py:38-90"]
        
        subgraph "Implementation Paths"
            TritonKernel["Triton Kernel<br/>ops/triton/rotary.py:rotary_kernel"]
            TorchRef["PyTorch Reference<br/>rotary.py:apply_rotary_emb_torch"]
        end
        
        Output["Rotated Tensor<br/>(batch, seqlen, nheads, headdim)"]
    end
    
    Input --> ApplyFunc
    RotaryEmb --> CosSin
    CosSin --> ApplyFunc
    ApplyFunc --> ApplyClass
    ApplyClass --> TritonKernel
    ApplyClass -.reference.-> TorchRef
    TritonKernel --> Output
```

**Sources:** [flash_attn/layers/rotary.py:1-600](), [flash_attn/ops/triton/rotary.py:1-186]()

### RotaryEmbedding Module

The `RotaryEmbedding` class generates the cos/sin embeddings used for rotation:

```mermaid
graph LR
    subgraph "RotaryEmbedding Class"
        Init["__init__()<br/>dim, base, interleaved<br/>scale_base, pos_idx_in_fp32"]
        
        Forward["forward()<br/>Input: (max_seqlen, ...)<br/>Output: (cos, sin)"]
        
        InvFreq["inv_freq buffer<br/>1/(base^(2i/dim))"]
        Scale["_scale buffer<br/>For XPos variant"]
    end
    
    Init --> InvFreq
    Init --> Scale
    InvFreq --> Forward
    Scale --> Forward
    
    Forward --> Cos["cos embeddings<br/>(seqlen, rotary_dim/2)"]
    Forward --> Sin["sin embeddings<br/>(seqlen, rotary_dim/2)"]
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dim` | int | Rotary dimension (typically head_dim or a fraction) |
| `base` | float | Base for inverse frequency (default: 10000.0) |
| `interleaved` | bool | Rotation mode: interleaved (GPT-J) vs halves (GPT-NeoX) |
| `scale_base` | float | If set, enables XPos length extrapolation |
| `pos_idx_in_fp32` | bool | Compute position indices in FP32 for precision |

**Sources:** [flash_attn/layers/rotary.py:260-440]()

### Core Application Functions

The main entry points for applying RoPE:

```mermaid
graph TB
    subgraph "User Interface"
        User["User Code"]
        QKV["Q, K, V Tensors<br/>(batch, seqlen, nheads, headdim)"]
    end
    
    subgraph "Python API"
        ApplyRotary["apply_rotary_emb()<br/>rotary.py:93-123"]
        ApplyRotaryQKV["apply_rotary_emb_qkv_()<br/>rotary.py:236-276"]
        
        AutogradSingle["ApplyRotaryEmb.forward/backward<br/>rotary.py:38-90"]
        AutogradQKV["ApplyRotaryEmbQKV_.forward/backward<br/>rotary.py:194-233"]
    end
    
    subgraph "Kernel Dispatch"
        TritonApply["apply_rotary()<br/>ops/triton/rotary.py:102-185"]
        TritonKernel["rotary_kernel (Triton JIT)<br/>ops/triton/rotary.py:13-100"]
    end
    
    User --> QKV
    QKV --> ApplyRotary
    QKV --> ApplyRotaryQKV
    
    ApplyRotary --> AutogradSingle
    ApplyRotaryQKV --> AutogradQKV
    
    AutogradSingle --> TritonApply
    AutogradQKV --> TritonApply
    
    TritonApply --> TritonKernel
    
    TritonKernel --> Output["Rotated Output"]
```

**Function Signatures:**

| Function | Purpose | In-place |
|----------|---------|----------|
| `apply_rotary_emb(x, cos, sin, ...)` | Apply RoPE to single tensor | Optional |
| `apply_rotary_emb_qkv_(qkv, cos, sin, ...)` | Apply RoPE to packed QKV | Yes |
| `apply_rotary_emb_torch(x, cos, sin, ...)` | PyTorch reference implementation | No |

**Sources:** [flash_attn/layers/rotary.py:93-123](), [flash_attn/layers/rotary.py:236-276]()

### Rotation Modes

RoPE supports two rotation modes that affect how the dimensions are paired:

```mermaid
graph TB
    subgraph "Non-Interleaved Mode (GPT-NeoX)"
        X1["x = [x₀, x₁, ..., x_{d/2-1}, x_{d/2}, ..., x_{d-1}]"]
        Split1["Split into halves"]
        FirstHalf1["x[:d/2]"]
        SecondHalf1["x[d/2:]"]
        Rotate1["Rotate pairs:<br/>(x_i, x_{i+d/2})"]
        Result1["[x₀cos - x_{d/2}sin, ..., x₀sin + x_{d/2}cos, ...]"]
        
        X1 --> Split1
        Split1 --> FirstHalf1
        Split1 --> SecondHalf1
        FirstHalf1 --> Rotate1
        SecondHalf1 --> Rotate1
        Rotate1 --> Result1
    end
    
    subgraph "Interleaved Mode (GPT-J)"
        X2["x = [x₀, x₁, x₂, x₃, ..., x_{d-1}]"]
        Split2["Split into even/odd"]
        Even["x[::2] = x₀, x₂, ..."]
        Odd["x[1::2] = x₁, x₃, ..."]
        Rotate2["Rotate pairs:<br/>(x_{2i}, x_{2i+1})"]
        Result2["[x₀cos - x₁sin, x₀sin + x₁cos, ...]"]
        
        X2 --> Split2
        Split2 --> Even
        Split2 --> Odd
        Even --> Rotate2
        Odd --> Rotate2
        Rotate2 --> Result2
    end
```

The rotation formula for a pair (x₀, x₁) with angle θ:
- x'₀ = x₀ · cos(θ) - x₁ · sin(θ)
- x'₁ = x₀ · sin(θ) + x₁ · cos(θ)

**Sources:** [flash_attn/layers/rotary.py:14-35](), [flash_attn/ops/triton/rotary.py:43-99]()

### Triton Kernel Implementation

The optimized Triton kernel handles the core RoPE computation:

```mermaid
graph TB
    subgraph "rotary_kernel Parameters"
        Input["Input: X, COS, SIN, CU_SEQLENS, SEQLEN_OFFSETS"]
        Config["Config: ROTARY_DIM, INTERLEAVED,<br/>CONJUGATE, IS_VARLEN"]
        BlockSize["Block Sizes: BLOCK_H, BLOCK_M"]
    end
    
    subgraph "Kernel Execution Grid"
        Grid["3D Grid:<br/>(nheads/BLOCK_H, seqlen/BLOCK_M, batch)"]
        Thread["Each thread block processes<br/>BLOCK_H heads × BLOCK_M positions"]
    end
    
    subgraph "Computation Steps"
        LoadCosSin["Load cos/sin for positions<br/>with seqlen_offsets"]
        LoadX["Load X tensor block"]
        
        NonInterleaved{"Interleaved<br/>mode?"}
        
        ComputeNI["Non-interleaved:<br/>Load x[:d/2] and x[d/2:]<br/>Compute o₀ = x₀·cos - x₁·sin<br/>Compute o₁ = x₀·sin + x₁·cos"]
        
        ComputeI["Interleaved:<br/>Load x[::2] and x[1::2]<br/>Compute rotation<br/>Reshape and join"]
        
        Store["Store output"]
    end
    
    Input --> Grid
    Config --> Grid
    BlockSize --> Grid
    
    Grid --> Thread
    Thread --> LoadCosSin
    Thread --> LoadX
    
    LoadCosSin --> NonInterleaved
    LoadX --> NonInterleaved
    
    NonInterleaved -->|No| ComputeNI
    NonInterleaved -->|Yes| ComputeI
    
    ComputeNI --> Store
    ComputeI --> Store
```

**Key Features:**
- Vectorized loads/stores (LDG.128 when possible)
- Handles variable-length sequences via `cu_seqlens`
- Supports sequence offsets for KV cache inference
- Conjugate mode for backward pass
- Block sizes: BLOCK_M=4 or 8, BLOCK_H=2

**Sources:** [flash_attn/ops/triton/rotary.py:13-100]()

### Variable Length and Sequence Offsets

RoPE supports flexible sequence handling for efficient inference and training:

```mermaid
graph TB
    subgraph "Fixed Batch Mode"
        FixedBatch["Input: (batch, seqlen, nheads, headdim)"]
        SeqOffset["seqlen_offsets: int or (batch,)"]
        FixedCompute["Each sequence can have offset<br/>for incremental decoding"]
        FixedOutput["Output: (batch, seqlen, nheads, headdim)"]
        
        FixedBatch --> FixedCompute
        SeqOffset --> FixedCompute
        FixedCompute --> FixedOutput
    end
    
    subgraph "Variable Length Mode (Varlen)"
        VarlenInput["Input: (total_seqlen, nheads, headdim)"]
        CuSeqlens["cu_seqlens: (batch+1,)<br/>Cumulative sequence lengths"]
        MaxSeqlen["max_seqlen: int"]
        
        VarlenCompute["Each sequence has variable length<br/>Positions computed per sequence"]
        
        VarlenOutput["Output: (total_seqlen, nheads, headdim)"]
        
        VarlenInput --> VarlenCompute
        CuSeqlens --> VarlenCompute
        MaxSeqlen --> VarlenCompute
        VarlenCompute --> VarlenOutput
    end
```

**Parameters:**

| Parameter | Type | Purpose | Use Case |
|-----------|------|---------|----------|
| `seqlen_offsets` | `int` or `Tensor` | Position offset for each sequence | KV cache in inference |
| `cu_seqlens` | `Tensor (batch+1,)` | Cumulative sequence lengths | Variable-length batches |
| `max_seqlen` | `int` | Maximum sequence length | Required with `cu_seqlens` |

**Sources:** [flash_attn/layers/rotary.py:99-123](), [flash_attn/ops/triton/rotary.py:102-185]()

### Usage Patterns

**Basic Usage:**

```python
from flash_attn.layers.rotary import RotaryEmbedding, apply_rotary_emb

# Create RoPE module
rotary_emb = RotaryEmbedding(dim=64, base=10000.0)

# Generate cos/sin for max sequence length
max_seqlen = 2048
cos, sin = rotary_emb(max_seqlen)

# Apply to Q and K tensors
q_rotated = apply_rotary_emb(q, cos, sin)
k_rotated = apply_rotary_emb(k, cos, sin)
```

**With Sequence Offsets (Incremental Decoding):**

```python
# During generation, offset positions for KV cache
position_offset = past_kv_length  # int
q_rotated = apply_rotary_emb(q, cos, sin, seqlen_offsets=position_offset)
```

**With Variable-Length Sequences:**

```python
# For efficient training with variable lengths
q_rotated = apply_rotary_emb(
    q,  # (total_seqlen, nheads, headdim)
    cos,
    sin,
    cu_seqlens=cu_seqlens,  # (batch+1,)
    max_seqlen=max_seqlen
)
```

**Sources:** [flash_attn/layers/rotary.py:93-123]()

## Learnable Sink Tokens

### Overview

Learnable sink tokens provide a mechanism for designated tokens (typically the first token) to have position-specific learnable embeddings that are added during the softmax computation. This allows the model to learn special attention patterns for certain positions.

**Implementation Location:** The learnable sink mechanism is integrated into the softmax finalization stage of attention computation.

```mermaid
graph TB
    subgraph "Learnable Sink Integration"
        Input["learnable_sink parameter<br/>(num_heads,) BF16 tensor"]
        
        ForwardCall["flash_attn_func(..., learnable_sink=...)<br/>interface.py:95-536"]
        
        Kernel["Forward Kernel<br/>flash_fwd_sm100.py or flash_fwd.py"]
        
        subgraph "Softmax Computation"
            RowMax["Compute row max"]
            RowSum["Compute row sum"]
            SinkContrib["Add sink contribution:<br/>exp(sink_val · log2(e) - row_max · scale)"]
            Finalize["Finalize: scale = 1/row_sum"]
        end
        
        Output["Attention output with sink"]
    end
    
    Input --> ForwardCall
    ForwardCall --> Kernel
    
    Kernel --> RowMax
    RowMax --> RowSum
    RowSum --> SinkContrib
    SinkContrib --> Finalize
    Finalize --> Output
```

**Sources:** [flash_attn/cute/interface.py:195-197](), [flash_attn/cute/softmax.py:113-144]()

### Softmax Finalization with Sink

The sink value is incorporated during the softmax finalization step:

```mermaid
graph LR
    subgraph "Standard Softmax"
        Standard["softmax(x) = exp(x - max) / sum(exp(x - max))"]
    end
    
    subgraph "With Learnable Sink"
        WithSink["row_sum += exp(sink_val · log2(e) - row_max · scale)<br/>softmax scale = 1 / row_sum"]
    end
    
    Standard -.upgrade.-> WithSink
```

**Implementation Details:**

The sink contribution is added in the `finalize()` method of the softmax module:

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Convert sink to log2 space | `sink_val * log2(e)` |
| 2 | Subtract row_max (scaled) | `- row_max * scale_log2` |
| 3 | Exponentiate | `exp2(...)` |
| 4 | Add to row_sum | Incorporates sink into normalization |

**Sources:** [flash_attn/cute/softmax.py:112-143](), [flash_attn/cute/flash_fwd_sm100.py:262]()

### Usage

```python
import torch
from flash_attn.cute.interface import flash_attn_func

# Create learnable sink embeddings per head
learnable_sink = torch.randn(num_heads, dtype=torch.bfloat16, device='cuda')

# Use in attention computation
output, lse = flash_attn_func(
    q, k, v,
    learnable_sink=learnable_sink,  # (num_heads,)
    # ... other parameters
)
```

**Requirements:**
- Shape: `(num_heads,)`
- dtype: `torch.bfloat16`
- Device: CUDA

**Sources:** [flash_attn/cute/interface.py:109](), [tests/cute/test_flash_attn.py:170-172]()

## Score Modifications for Position-Aware Attention

### FlexAttention Framework

The `score_mod` and `mask_mod` system provides a flexible framework for implementing custom position-dependent modifications to attention scores, including ALiBi (Attention with Linear Biases).

```mermaid
graph TB
    subgraph "Score Modification Pipeline"
        PreMask["Score Computation<br/>S = Q @ K.T"]
        
        ScoreMod["score_mod(scores, batch_idx,<br/>head_idx, q_idx, kv_idx, aux_tensors)"]
        
        MaskMod["mask_mod(batch_idx, head_idx,<br/>q_idx, kv_idx, aux_tensors) → Boolean"]
        
        ApplyMask["Apply mask: S = -inf if masked"]
        
        Softmax["Softmax computation"]
    end
    
    PreMask --> ScoreMod
    ScoreMod --> MaskMod
    MaskMod --> ApplyMask
    ApplyMask --> Softmax
```

**Sources:** [flash_attn/cute/softmax.py:228-263](), [flash_attn/cute/mask.py:129-180]()

### Score Modification Implementation

The score modification functions are applied element-wise to attention scores:

```mermaid
graph TB
    subgraph "apply_score_mod_inner"
        Input["acc_S: Attention scores<br/>(tile_m × tile_n)"]
        
        Indices["Per-element indices:<br/>batch_idx, head_idx,<br/>global_row_idx, global_col_idx"]
        
        UserFunc["score_mod callable:<br/>Takes indices + aux_tensors<br/>Returns modified score"]
        
        Apply["Apply modification<br/>element-wise"]
        
        Output["Modified scores"]
    end
    
    Input --> Indices
    Indices --> UserFunc
    UserFunc --> Apply
    Apply --> Output
```

**Function Signature:**
```python
def score_mod(
    scores: SSA,           # Current attention scores
    batch_idx: Int32,      # Batch index
    head_idx: Int32,       # Head index  
    q_idx: Int32,          # Query position
    kv_idx: Int32,         # Key/Value position
    aux_tensors: list      # Optional auxiliary data
) -> SSA:
    # Return modified scores
    pass
```

**Sources:** [flash_attn/cute/softmax.py:228-263]()

### ALiBi Implementation Pattern

ALiBi can be implemented using the score_mod framework:

```python
def alibi_score_mod(scores, batch_idx, head_idx, q_idx, kv_idx, aux_tensors):
    """
    ALiBi: Attention with Linear Biases
    Adds position-dependent bias: -slope * |q_idx - kv_idx|
    """
    # aux_tensors[0] contains per-head slopes
    slope = aux_tensors[0][head_idx]
    position_bias = -slope * abs(q_idx - kv_idx)
    return scores + position_bias
```

**Key Properties:**
- Linear bias based on relative position distance
- Different slopes per attention head
- No learned parameters (slopes are predetermined)
- Enables length extrapolation

**Sources:** [flash_attn/cute/interface.py:119-121](), [flash_attn/cute/softmax.py:228-263]()

### Softcap as Score Modification

Softcapping is implemented as a special case of score modification:

```mermaid
graph LR
    subgraph "Softcap Pattern"
        Score["score"]
        Scale["score / softcap"]
        Tanh["tanh(scaled)"]
        Mult["scaled * tanh(scaled)"]
        Result["softcap · result"]
    end
    
    Score --> Scale
    Scale --> Tanh
    Tanh --> Mult
    Mult --> Result
```

**Implementation:**
```python
def create_softcap_scoremod(softcap_val):
    inv_softcap = 1.0 / softcap_val
    
    def scoremod_fn(acc_S, batch_idx, head_idx, q_idx, kv_idx, aux_tensors):
        scores = acc_S * inv_softcap
        return scores * tanh(scores)
    
    return scoremod_fn
```

**Sources:** [flash_attn/cute/utils.py:66-74](), [flash_attn/cute/interface.py:312-314]()

### Auxiliary Tensors

The score_mod and mask_mod functions can access auxiliary tensors for position-dependent data:

```mermaid
graph TB
    subgraph "Auxiliary Tensor Flow"
        UserCode["User provides aux_tensors list"]
        
        Interface["flash_attn_func(..., aux_tensors=[...])<br/>interface.py"]
        
        CuteTensors["Convert to cute tensors<br/>with fully_dynamic layouts"]
        
        Kernel["Pass to kernel"]
        
        ScoreMod["Access in score_mod/mask_mod:<br/>aux_tensors[i][indices...]"]
    end
    
    UserCode --> Interface
    Interface --> CuteTensors
    CuteTensors --> Kernel
    Kernel --> ScoreMod
```

**Usage Pattern:**
```python
# Prepare auxiliary data
slopes = torch.randn(num_heads, device='cuda')  # For ALiBi

# Pass to attention
output = flash_attn_func(
    q, k, v,
    score_mod=alibi_score_mod,
    aux_tensors=[slopes],  # Accessible in score_mod
)
```

**Sources:** [flash_attn/cute/interface.py:125](), [flash_attn/cute/interface.py:418-419]()

## Position-Aware Masking

Position-aware masking is closely integrated with the attention computation. While detailed coverage is in [Causal and Local Attention](#5.2), we briefly cover the position-dependent aspects here.

### Causal Masking

Causal masking prevents attending to future positions:

```mermaid
graph LR
    subgraph "Causal Mask Logic"
        Position["row_idx vs col_idx"]
        Compare["col_idx > row_idx?"]
        Mask["Set score to -inf"]
    end
    
    Position --> Compare
    Compare -->|Yes| Mask
```

**Implementation:** The mask is applied based on relative positions:
- For each query position `m`, mask all key positions `n` where `n > m`
- Implemented efficiently using the R2P (Register-to-Predicate) instruction on SM90+

**Sources:** [flash_attn/cute/mask.py:181-222]()

### Sliding Window / Local Attention

Local attention restricts attention to a window around each position:

```mermaid
graph TB
    subgraph "Local Window Parameters"
        Left["window_size_left:<br/>How far to look back"]
        Right["window_size_right:<br/>How far to look ahead"]
    end
    
    subgraph "Window Computation"
        Position["Query position: m<br/>Key position: n"]
        
        LeftBound["n >= m - window_size_left"]
        RightBound["n <= m + window_size_right"]
        
        InWindow["Keep if in window"]
        OutWindow["Mask to -inf if outside"]
    end
    
    Left --> LeftBound
    Right --> RightBound
    Position --> LeftBound
    Position --> RightBound
    
    LeftBound --> InWindow
    RightBound --> InWindow
    
    LeftBound --> OutWindow
    RightBound --> OutWindow
```

**Configuration:**
- `window_size_left=None, window_size_right=0`: Causal attention
- `window_size_left=W, window_size_right=0`: Causal with lookback window of W
- `window_size_left=W, window_size_right=W`: Bidirectional window of size 2W+1

**Sources:** [flash_attn/cute/mask.py:222-257](), [flash_attn/cute/interface.py:107-108]()

### Integration with Score Modifications

Position-aware masking and score modifications work together:

```mermaid
graph TB
    ComputeScores["Compute S = Q @ K.T"]
    
    ApplyScoreMod["Apply score_mod<br/>(if provided)"]
    
    ApplyMaskMod["Apply mask_mod<br/>(if provided)"]
    
    ApplyCausal["Apply causal/local mask<br/>(if specified)"]
    
    ApplySeqlen["Apply sequence length mask"]
    
    Softmax["Compute softmax"]
    
    ComputeScores --> ApplyScoreMod
    ApplyScoreMod --> ApplyMaskMod
    ApplyMaskMod --> ApplyCausal
    ApplyCausal --> ApplySeqlen
    ApplySeqlen --> Softmax
```

**Sources:** [flash_attn/cute/mask.py:81-180](), [flash_attn/cute/softmax.py:228-263]()

---

