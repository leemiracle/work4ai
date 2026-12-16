<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 3 Python API Reference · fetched 2026-11-19 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [flash_attn/__init__.py](flash_attn/__init__.py)
- [flash_attn/cute/flash_fwd.py](flash_attn/cute/flash_fwd.py)
- [flash_attn/cute/flash_fwd_sm100.py](flash_attn/cute/flash_fwd_sm100.py)
- [flash_attn/cute/interface.py](flash_attn/cute/interface.py)
- [flash_attn/cute/mask.py](flash_attn/cute/mask.py)
- [flash_attn/cute/softmax.py](flash_attn/cute/softmax.py)
- [flash_attn/cute/utils.py](flash_attn/cute/utils.py)
- [hopper/flash.h](hopper/flash.h)
- [hopper/flash_api.cpp](hopper/flash_api.cpp)
- [hopper/flash_attn_interface.py](hopper/flash_attn_interface.py)
- [hopper/flash_fwd_launch_template.h](hopper/flash_fwd_launch_template.h)
- [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp](hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp)
- [hopper/setup.py](hopper/setup.py)
- [hopper/test_flash_attn.py](hopper/test_flash_attn.py)
- [hopper/utils.h](hopper/utils.h)
- [setup.py](setup.py)
- [tests/cute/test_flash_attn.py](tests/cute/test_flash_attn.py)
- [tests/cute/test_flash_attn_race_condition.py](tests/cute/test_flash_attn_race_condition.py)
- [training/Dockerfile](training/Dockerfile)

</details>



## Purpose and Scope

This page documents the user-facing Python API for all three FlashAttention implementations available in this repository. It covers function signatures, parameter specifications, tensor shapes, and return values for FlashAttention-2 (FA2), FlashAttention-3 (FA3), and FlashAttention-4 (FA4).

For installation instructions, see [Installation and Build System](#2). For detailed implementation architecture, see [FlashAttention-2 Python Interface](#3.1), [FlashAttention-3 C++ API](#3.3), and [FlashAttention-4 Python Interface](#3.2). For architecture-specific optimizations, see [Blackwell (SM100/SM120) Architecture](#4), [Hopper (SM90) Implementations](#5), and [Ampere (SM80) and Legacy Architectures](#6).

---

## API Implementation Overview

```mermaid
graph TB
    subgraph "User Code"
        UserImport["from flash_attn import flash_attn_func<br/>from flash_attn.cute import flash_attn_func"]
    end
    
    subgraph "FA2: Production CUDA/C++ (SM80+)"
        FA2Init["flash_attn/__init__.py"]
        FA2Interface["flash_attn_interface.py"]
        FA2Funcs["flash_attn_func<br/>flash_attn_qkvpacked_func<br/>flash_attn_varlen_func<br/>flash_attn_with_kvcache"]
        FA2Torch["torch.ops.flash_attn_2"]
        FA2CUDA["_C extension<br/>csrc/flash_attn/flash_api.cpp"]
        
        FA2Init --> FA2Funcs
        FA2Funcs --> FA2Interface
        FA2Interface --> FA2Torch
        FA2Torch --> FA2CUDA
    end
    
    subgraph "FA3: Hopper C++ (SM90)"
        FA3Interface["hopper/flash_attn_interface.py"]
        FA3Funcs["flash_attn_func<br/>flash_attn_varlen_func<br/>flash_attn_with_kvcache"]
        FA3Torch["torch.ops.flash_attn_3"]
        FA3CUDA["hopper/flash_api.cpp"]
        
        FA3Funcs --> FA3Interface
        FA3Interface --> FA3Torch
        FA3Torch --> FA3CUDA
    end
    
    subgraph "FA4: CuTe DSL (SM80/90/100/120)"
        FA4Interface["flash_attn/cute/interface.py"]
        FA4Fwd["_flash_attn_fwd"]
        FA4Bwd["_flash_attn_bwd"]
        FA4Compile["cute.compile<br/>JIT compilation"]
        FA4Kernel["FlashAttentionForwardSm80/90/100/120<br/>FlashAttentionBackwardSm80/90/100/120"]
        
        FA4Interface --> FA4Fwd
        FA4Interface --> FA4Bwd
        FA4Fwd --> FA4Compile
        FA4Bwd --> FA4Compile
        FA4Compile --> FA4Kernel
    end
    
    UserImport --> FA2Init
    UserImport --> FA3Interface
    UserImport --> FA4Interface
    
    style FA2Init fill:#ffe1e1
    style FA3Interface fill:#fff4e1
    style FA4Interface fill:#e1ffe1
```

**Sources:** [flash_attn/__init__.py:1-17](), [flash_attn/cute/interface.py:1-70](), [hopper/flash_attn_interface.py:1-30]()

---

## Core Function Signatures

### FlashAttention-2 API

The FA2 API provides six primary functions exported from `flash_attn`:

```mermaid
graph LR
    subgraph "Input Tensor Configurations"
        Separate["Q, K, V separate<br/>flash_attn_func"]
        KVPacked["K, V packed<br/>flash_attn_kvpacked_func"]
        QKVPacked["Q, K, V packed<br/>flash_attn_qkvpacked_func"]
    end
    
    subgraph "Sequence Length Handling"
        FixedLen["Fixed length<br/>standard functions"]
        VarLen["Variable length<br/>flash_attn_varlen_*"]
    end
    
    subgraph "Specialized Functions"
        KVCache["KV cache management<br/>flash_attn_with_kvcache"]
    end
    
    Separate --> FixedLen
    Separate --> VarLen
    KVPacked --> FixedLen
    KVPacked --> VarLen
    QKVPacked --> FixedLen
    QKVPacked --> VarLen
    
    FixedLen --> KVCache
```

**Sources:** [flash_attn/__init__.py:8-16]()

#### flash_attn_func

The primary attention function with separate Q, K, V tensors:

**Signature:**
```python
flash_attn_func(
    q,                      # (batch, seqlen_q, nheads, headdim)
    k,                      # (batch, seqlen_k, nheads_k, headdim)
    v,                      # (batch, seqlen_k, nheads_k, headdim)
    dropout_p=0.0,         # float
    softmax_scale=None,    # float, default: 1/sqrt(headdim)
    causal=False,          # bool
    window_size=(-1, -1),  # (left, right) tuple
    alibi_slopes=None,     # (nheads,) or (batch, nheads)
    deterministic=False,   # bool
    return_attn_probs=False # bool
) -> (out, softmax_lse, attn_scores)
```

**Parameters:**

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `q` | Tensor | `(batch, seqlen_q, nheads, headdim)` | Query tensor |
| `k` | Tensor | `(batch, seqlen_k, nheads_k, headdim)` | Key tensor (supports MQA/GQA) |
| `v` | Tensor | `(batch, seqlen_k, nheads_k, headdim)` | Value tensor |
| `dropout_p` | float | - | Dropout probability (0.0 for eval) |
| `softmax_scale` | float or None | - | QK^T scaling factor |
| `causal` | bool | - | Apply causal masking |
| `window_size` | tuple[int, int] | - | Sliding window size (left, right) |
| `alibi_slopes` | Tensor or None | `(nheads,)` or `(batch, nheads)` | ALiBi attention bias slopes |
| `deterministic` | bool | - | Use deterministic backward pass |
| `return_attn_probs` | bool | - | Return attention scores |

**Returns:**

| Return Value | Type | Shape | Description |
|--------------|------|-------|-------------|
| `out` | Tensor | `(batch, seqlen_q, nheads, headdim)` | Attention output |
| `softmax_lse` | Tensor | `(batch, nheads, seqlen_q)` | Log-sum-exp of softmax (if `requires_grad=True`) |
| `attn_scores` | Tensor or None | `(batch, nheads, seqlen_q, seqlen_k)` | Attention probabilities (if `return_attn_probs=True`) |

**Sources:** [README.md:234-263](), [flash_attn/__init__.py:8-16]()

#### flash_attn_qkvpacked_func

Optimized function when Q, K, V are already packed into a single tensor:

**Signature:**
```python
flash_attn_qkvpacked_func(
    qkv,                    # (batch, seqlen, 3, nheads, headdim)
    dropout_p=0.0,
    softmax_scale=None,
    causal=False,
    window_size=(-1, -1),
    alibi_slopes=None,
    deterministic=False,
    return_attn_probs=False
) -> (out, softmax_lse, attn_scores)
```

**Key Difference:** Faster backward pass since gradients are already concatenated. Input shape is `(batch, seqlen, 3, nheads, headdim)` where dimension 2 contains [Q, K, V].

**Sources:** [README.md:210-231]()

#### flash_attn_varlen_func

Variable-length sequence handling using cumulative sequence lengths:

**Signature:**
```python
flash_attn_varlen_func(
    q,                      # (total_q, nheads, headdim)
    k,                      # (total_k, nheads_k, headdim)
    v,                      # (total_k, nheads_k, headdim)
    cu_seqlens_q,          # (batch + 1,) int32
    cu_seqlens_k,          # (batch + 1,) int32
    max_seqlen_q,          # int
    max_seqlen_k,          # int
    dropout_p=0.0,
    softmax_scale=None,
    causal=False,
    window_size=(-1, -1),
    alibi_slopes=None,
    deterministic=False,
    return_attn_probs=False
) -> (out, softmax_lse, attn_scores)
```

**Varlen-Specific Parameters:**

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `q` | Tensor | `(total_q, nheads, headdim)` | Packed queries (no batch dim) |
| `k` | Tensor | `(total_k, nheads_k, headdim)` | Packed keys |
| `v` | Tensor | `(total_k, nheads_k, headdim)` | Packed values |
| `cu_seqlens_q` | Tensor | `(batch + 1,)` | Cumulative query sequence lengths |
| `cu_seqlens_k` | Tensor | `(batch + 1,)` | Cumulative key sequence lengths |
| `max_seqlen_q` | int | - | Maximum query sequence length |
| `max_seqlen_k` | int | - | Maximum key sequence length |

**Sources:** [flash_attn/__init__.py:12]()

#### flash_attn_with_kvcache

Incremental decoding with KV cache management:

**Signature:**
```python
flash_attn_with_kvcache(
    q,                      # (batch, seqlen_q, nheads, headdim)
    k_cache,               # (batch_cache, seqlen_cache, nheads_k, headdim)
    v_cache,               # (batch_cache, seqlen_cache, nheads_k, headdim)
    k=None,                # (batch, seqlen_new, nheads_k, headdim)
    v=None,                # (batch, seqlen_new, nheads_k, headdim)
    rotary_cos=None,       # (seqlen_ro, rotary_dim / 2)
    rotary_sin=None,       # (seqlen_ro, rotary_dim / 2)
    cache_seqlens=None,    # int or (batch,) int32
    cache_batch_idx=None,  # (batch,) int32
    block_table=None,      # (batch, max_num_blocks_per_seq) int32
    softmax_scale=None,
    causal=False,
    window_size=(-1, -1),
    rotary_interleaved=True,
    alibi_slopes=None
) -> out
```

**KV Cache Parameters:**

| Parameter | Type | Shape | Description |
|-----------|------|-------|-------------|
| `k_cache` | Tensor | `(batch_cache, seqlen_cache, nheads_k, headdim)` or<br/>`(num_blocks, page_size, nheads_k, headdim)` | Pre-allocated KV cache |
| `v_cache` | Tensor | Same as `k_cache` | Pre-allocated V cache |
| `k` | Tensor or None | `(batch, seqlen_new, nheads_k, headdim)` | New keys to append |
| `v` | Tensor or None | `(batch, seqlen_new, nheads_k, headdim)` | New values to append |
| `rotary_cos` | Tensor or None | `(seqlen_ro, rotary_dim / 2)` | RoPE cos coefficients |
| `rotary_sin` | Tensor or None | `(seqlen_ro, rotary_dim / 2)` | RoPE sin coefficients |
| `cache_seqlens` | int or Tensor | `(batch,)` | Current cache sequence lengths |
| `block_table` | Tensor or None | `(batch, max_num_blocks_per_seq)` | Paged KV block indices |

**Note:** This function updates `k_cache` and `v_cache` in-place and does not support backward pass.

**Sources:** [README.md:266-348](), [flash_attn/__init__.py:15]()

---

### FlashAttention-3 API

FA3 provides a similar interface to FA2 but is optimized specifically for Hopper (SM90) architecture. The main functions are registered as `torch.ops.flash_attn_3`:

```mermaid
graph TB
    subgraph "FA3 Python Interface"
        FA3Func["flash_attn_func"]
        FA3Varlen["flash_attn_varlen_func"]
        FA3KVCache["flash_attn_with_kvcache"]
    end
    
    subgraph "Torch Operator Registration"
        TorchFwd["torch.ops.flash_attn_3._flash_attn_forward"]
        TorchBwd["torch.ops.flash_attn_3._flash_attn_backward"]
        TorchCombine["torch.ops.flash_attn_3._flash_attn_forward_combine"]
    end
    
    subgraph "C++ Implementation"
        CPPAPI["hopper/flash_api.cpp"]
        Params["Flash_fwd_params<br/>Flash_bwd_params"]
        Launcher["run_flash_fwd<br/>run_flash_bwd"]
    end
    
    FA3Func --> TorchFwd
    FA3Func --> TorchBwd
    FA3Varlen --> TorchFwd
    FA3KVCache --> TorchFwd
    
    TorchFwd --> CPPAPI
    TorchBwd --> CPPAPI
    TorchCombine --> CPPAPI
    
    CPPAPI --> Params
    CPPAPI --> Launcher
```

**Sources:** [hopper/flash_attn_interface.py:51-87](), [hopper/flash_api.cpp:19-36]()

#### FA3-Specific Features

FA3 supports additional parameters beyond FA2:

**Extended Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_splits` | int | Number of KV splits for split-KV parallelism |
| `pack_gqa` | bool or None | Enable packed GQA optimization |
| `sm_margin` | int | SM allocation margin for scheduling |
| `attention_chunk` | int | Attention chunking for local attention |
| `q_descale` | Tensor or None | FP8 Q descaling factors |
| `k_descale` | Tensor or None | FP8 K descaling factors |
| `v_descale` | Tensor or None | FP8 V descaling factors |

**Sources:** [hopper/flash_attn_interface.py:51-87](), [hopper/flash_api.cpp:50-158]()

---

### FlashAttention-4 API

FA4 provides a unified Python interface using the CuTe DSL with JIT compilation. It supports the most advanced features including block sparsity and custom mask/score modifiers:

```mermaid
graph TB
    subgraph "FA4 User Functions"
        MainFunc["flash_attn_func"]
        VarlenFunc["flash_attn_varlen_func"]
    end
    
    subgraph "Internal Functions"
        FwdInternal["_flash_attn_fwd"]
        BwdInternal["_flash_attn_bwd"]
        BwdPreprocess["_bwd_preprocess"]
        BwdPostprocess["_bwd_postprocess"]
        Combine["_flash_attn_fwd_combine"]
    end
    
    subgraph "Compilation System"
        CompileCache["compile_cache dict"]
        JITCache["JITPersistentCache"]
        CuteCompile["cute.compile"]
    end
    
    subgraph "Kernel Classes"
        Fwd80["FlashAttentionForwardSm80"]
        Fwd90["FlashAttentionForwardSm90"]
        Fwd100["FlashAttentionForwardSm100"]
        Fwd120["FlashAttentionForwardSm120"]
        Bwd80["FlashAttentionBackwardSm80"]
        Bwd90["FlashAttentionBackwardSm90"]
        Bwd100["FlashAttentionBackwardSm100"]
    end
    
    MainFunc --> FwdInternal
    MainFunc --> BwdInternal
    VarlenFunc --> FwdInternal
    VarlenFunc --> BwdInternal
    
    FwdInternal --> CompileCache
    BwdInternal --> BwdPreprocess
    BwdInternal --> BwdPostprocess
    
    CompileCache --> JITCache
    CompileCache --> CuteCompile
    
    CuteCompile --> Fwd80
    CuteCompile --> Fwd90
    CuteCompile --> Fwd100
    CuteCompile --> Fwd120
    CuteCompile --> Bwd80
    CuteCompile --> Bwd90
    CuteCompile --> Bwd100
```

**Sources:** [flash_attn/cute/interface.py:288-320](), [flash_attn/cute/interface.py:819-820]()

#### flash_attn_func (FA4)

The FA4 version of `flash_attn_func` supports advanced features:

**Extended Signature:**
```python
flash_attn_func(
    q,                          # (batch, seqlen_q, nheads, headdim)
    k,                          # (batch, seqlen_k, nheads_k, headdim)
    v,                          # (batch, seqlen_k, nheads_k, headdim_v)
    softmax_scale=None,
    causal=False,
    window_size_left=None,      # int or None
    window_size_right=None,     # int or None
    softcap=None,               # float or None
    deterministic=False,
    score_mod=None,             # Callable or None
    mask_mod=None,              # Callable or None
    block_sparse_tensors=None,  # BlockSparseTensorsTorch or None
    num_splits=1,               # int
    pack_gqa=None,              # bool or None
    return_lse=False,           # bool
    out=None,                   # Tensor or None
    lse=None,                   # Tensor or None
    aux_tensors=None,           # list[Tensor] or None
) -> (out, lse)
```

**FA4-Specific Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `softcap` | float or None | Softcapping value for attention scores |
| `score_mod` | Callable or None | Custom score modification function |
| `mask_mod` | Callable or None | Custom masking function |
| `block_sparse_tensors` | BlockSparseTensorsTorch or None | Block sparsity configuration |
| `num_splits` | int | Split-KV parallelism degree |
| `pack_gqa` | bool or None | Pack GQA heads for optimization |
| `return_lse` | bool | Always return LSE (supports grad) |
| `out` | Tensor or None | Pre-allocated output tensor |
| `lse` | Tensor or None | Pre-allocated LSE tensor |
| `aux_tensors` | list[Tensor] or None | Auxiliary tensors for score/mask mods |

**Sources:** [flash_attn/cute/interface.py:288-332]()

#### Score and Mask Modifiers

FA4 supports FlexAttention-compatible custom functions:

**score_mod Signature:**
```python
def score_mod(
    scores: TensorSSA,      # Attention scores for current tile
    batch_idx: Int32,       # Batch index
    head_idx: Int32,        # Head index
    q_idx: Int32,           # Query position
    kv_idx: Int32,          # Key/value position
    aux_tensors: list       # Auxiliary tensors
) -> TensorSSA:             # Modified scores
    pass
```

**mask_mod Signature:**
```python
def mask_mod(
    batch_idx: Int32,
    head_idx: Int32,
    q_idx: Int32,
    kv_idx: Int32,
    aux_tensors: list
) -> Boolean:               # True = keep, False = mask
    pass
```

**Sources:** [flash_attn/cute/interface.py:324-326]()

#### Block Sparsity

FA4 supports block-sparse attention via `BlockSparseTensorsTorch`:

**Block Sparsity Tensors:**

| Tensor | Shape | Description |
|--------|-------|-------------|
| `mask_block_cnt` | `(batch, nheads, num_q_tiles)` | Number of masked blocks per Q tile |
| `mask_block_idx` | `(batch, nheads, num_q_tiles, max_blocks)` | Indices of masked blocks |
| `full_block_cnt` | `(batch, nheads, num_q_tiles)` | Number of full (unmasked) blocks |
| `full_block_idx` | `(batch, nheads, num_q_tiles, max_blocks)` | Indices of full blocks |

**Sources:** [flash_attn/cute/block_sparsity.py:1-70]()

---

## Tensor Shape Conventions

### Standard (Fixed-Length) Tensors

```mermaid
graph LR
    subgraph "Input Shapes"
        Q["Q: (batch, seqlen_q, nheads, headdim)"]
        K["K: (batch, seqlen_k, nheads_k, headdim)"]
        V["V: (batch, seqlen_k, nheads_k, headdim_v)"]
    end
    
    subgraph "Output Shapes"
        O["O: (batch, seqlen_q, nheads, headdim_v)"]
        LSE["LSE: (batch, nheads, seqlen_q)"]
    end
    
    Q --> Attention
    K --> Attention
    V --> Attention
    
    Attention["Attention<br/>Computation"] --> O
    Attention --> LSE
```

**Shape Constraints:**

| Constraint | Description |
|------------|-------------|
| `nheads % nheads_k == 0` | Number of Q heads must be divisible by KV heads (for MQA/GQA) |
| `headdim % 8 == 0` | Head dimension must be multiple of 8 (alignment) |
| `headdim <= 256` | Maximum head dimension supported |
| `seqlen_q, seqlen_k` | Arbitrary positive integers |

**Sources:** [flash_attn/cute/interface.py:333-413]()

### Variable-Length (Varlen) Tensors

```mermaid
graph TB
    subgraph "Packed Tensors (No Batch Dimension)"
        QVar["Q: (total_q, nheads, headdim)"]
        KVar["K: (total_k, nheads_k, headdim)"]
        VVar["V: (total_k, nheads_k, headdim_v)"]
    end
    
    subgraph "Sequence Length Metadata"
        CuSeqlensQ["cu_seqlens_q: (batch + 1,) int32<br/>[0, len_1, len_1+len_2, ..., total_q]"]
        CuSeqlensK["cu_seqlens_k: (batch + 1,) int32<br/>[0, len_1, len_1+len_2, ..., total_k]"]
    end
    
    subgraph "Output (Packed)"
        OVar["O: (total_q, nheads, headdim_v)"]
        LSEVar["LSE: (nheads, total_q)"]
    end
    
    QVar --> VarlenAttention
    KVar --> VarlenAttention
    VVar --> VarlenAttention
    CuSeqlensQ --> VarlenAttention
    CuSeqlensK --> VarlenAttention
    
    VarlenAttention["Variable-Length<br/>Attention"] --> OVar
    VarlenAttention --> LSEVar
```

**Varlen Tensor Interpretation:**

```python
# Example: batch_size=3 with sequences of length [4, 2, 5]
cu_seqlens_q = torch.tensor([0, 4, 6, 11], dtype=torch.int32)
# Batch 0: positions 0:4
# Batch 1: positions 4:6
# Batch 2: positions 6:11
total_q = 11  # sum of sequence lengths
```

**Sources:** [flash_attn/cute/interface.py:335-378]()

---

## Data Type Support

### Supported Data Types by Implementation

| Data Type | FA2 | FA3 | FA4 | Notes |
|-----------|-----|-----|-----|-------|
| `torch.float16` | ✓ | ✓ | ✓ | FP16 (standard) |
| `torch.bfloat16` | ✓ | ✓ | ✓ | BF16 (recommended) |
| `torch.float8_e4m3fn` | ✗ | ✓ | ✗ | FP8 (SM90+ only) |

**Head Dimension Support:**

| Head Dim | FA2 | FA3 | FA4 (SM80/90) | FA4 (SM100) | FA4 (SM120) |
|----------|-----|-----|---------------|-------------|-------------|
| 32-64 | ✓ | ✓ | ✓ | ✓ | ✓ |
| 96 | ✓ | ✓ | ✓ | ✓ | ✓ |
| 128 | ✓ | ✓ | ✓ | ✓ | ✓ |
| 192 | ✓ | ✓ | ✓ | (192, 128)* | ✗ |
| 256 | ✓ | ✓ | ✓ | ✗ | ✗ |

*FA4 SM100 supports (head_dim=192, head_dim_v=128) for DeepSeek architecture.

**Sources:** [flash_attn/cute/interface.py:379-380](), [flash_attn/cute/interface.py:101-117]()

---

## Function Dispatch and Architecture Selection

### FA2 Architecture Dispatch

FA2 automatically dispatches to architecture-specific kernels at runtime:

```mermaid
graph TB
    FA2Call["flash_attn_func call"]
    
    DeviceCheck["Get device capability"]
    
    SM80Dispatch["SM80 (Ampere)<br/>CUTLASS kernels"]
    SM90Dispatch["SM90 (Hopper)<br/>TMA kernels"]
    
    FA2Call --> DeviceCheck
    
    DeviceCheck -->|"arch < 90"| SM80Dispatch
    DeviceCheck -->|"arch >= 90"| SM90Dispatch
    
    SM80Dispatch --> Execute["Execute kernel"]
    SM90Dispatch --> Execute
```

**Sources:** [flash_attn/flash_attn_interface.py:1-100]()

### FA4 Architecture Dispatch with JIT Compilation

FA4 uses runtime architecture detection and JIT compilation:

```mermaid
graph TB
    FA4Call["flash_attn_func call"]
    
    GetArch["_get_device_arch()<br/>FLASH_ATTENTION_ARCH override"]
    
    CompileKey["Build compile_key:<br/>dtype, headdim, arch, causal, etc."]
    
    CacheCheck{"compile_key in<br/>cache?"}
    
    CacheHit["Retrieve compiled kernel"]
    CacheCompile["cute.compile()"]
    
    SelectKernel{"arch?"}
    
    K80["FlashAttentionForwardSm80<br/>4 warps, 128 threads"]
    K90["FlashAttentionForwardSm90<br/>12 warps, TMA"]
    K100["FlashAttentionForwardSm100<br/>16 warps, TMEM"]
    K120["FlashAttentionForwardSm120<br/>4 warps, SM80 MMA"]
    
    FA4Call --> GetArch
    GetArch --> CompileKey
    CompileKey --> CacheCheck
    
    CacheCheck -->|"Yes"| CacheHit
    CacheCheck -->|"No"| SelectKernel
    
    SelectKernel -->|"80"| K80
    SelectKernel -->|"90"| K90
    SelectKernel -->|"100/110"| K100
    SelectKernel -->|"120"| K120
    
    K80 --> CacheCompile
    K90 --> CacheCompile
    K100 --> CacheCompile
    K120 --> CacheCompile
    
    CacheCompile --> CacheStore["Store in compile_cache"]
    CacheStore --> CacheHit
    
    CacheHit --> Execute["Execute compiled kernel"]
```

**Architecture Override:**

Users can override architecture detection:
```python
import os
os.environ["FLASH_ATTENTION_ARCH"] = "sm_90"  # Force SM90 path
```

**Sources:** [flash_attn/cute/interface.py:82-99](), [flash_attn/cute/interface.py:408-409](), [flash_attn/cute/interface.py:666-760]()

---

## Parameter Validation and Constraints

### Common Validation Rules

All implementations enforce these constraints:

```mermaid
graph TB
    Input["User input tensors"]
    
    subgraph "Shape Validation"
        CheckDims["headdim % 8 == 0<br/>headdim <= max_headdim"]
        CheckHeads["nheads % nheads_k == 0"]
        CheckBatch["Consistent batch dims"]
    end
    
    subgraph "Type Validation"
        CheckDtype["dtype in [fp16, bf16, fp8*]"]
        CheckDevice["All tensors on CUDA"]
        CheckContiguous["Last dim stride == 1"]
    end
    
    subgraph "Feature Validation"
        CheckWindow["window_size compatible<br/>with causal"]
        CheckSplits["num_splits valid for headdim"]
        CheckVarlen["cu_seqlens shape<br/>(batch + 1,)"]
    end
    
    Input --> CheckDims
    Input --> CheckHeads
    Input --> CheckBatch
    Input --> CheckDtype
    Input --> CheckDevice
    Input --> CheckContiguous
    Input --> CheckWindow
    Input --> CheckSplits
    Input --> CheckVarlen
    
    CheckDims --> Pass["Validation passed"]
    CheckHeads --> Pass
    CheckBatch --> Pass
    CheckDtype --> Pass
    CheckDevice --> Pass
    CheckContiguous --> Pass
    CheckWindow --> Pass
    CheckSplits --> Pass
    CheckVarlen --> Pass
```

**Validation Code Locations:**

- FA2: [flash_attn/flash_attn_interface.py:50-150]()
- FA4: [flash_attn/cute/interface.py:333-450]()

**Sources:** [flash_attn/cute/interface.py:333-450]()

---

## Return Values and Gradients

### Output Tensors

```mermaid
graph LR
    subgraph "Forward Pass Outputs"
        Out["out: (batch, seqlen_q, nheads, headdim_v)<br/>Attention output"]
        LSE["lse: (batch, nheads, seqlen_q)<br/>Log-sum-exp"]
    end
    
    subgraph "Gradient Computation"
        BackwardCall["out.backward(dout)"]
        
        Recompute["Recompute attention<br/>from Q, K, V, LSE"]
        
        dQ["dQ: same shape as Q"]
        dK["dK: same shape as K"]
        dV["dV: same shape as V"]
    end
    
    Out --> BackwardCall
    LSE --> Recompute
    
    BackwardCall --> Recompute
    
    Recompute --> dQ
    Recompute --> dK
    Recompute --> dV
```

**Gradient Details:**

1. **LSE Storage:** When `requires_grad=True` on any input, LSE is computed and stored for backward pass
2. **Recomputation:** Attention scores are recomputed during backward (not materialized in forward)
3. **Deterministic Mode:** Uses semaphores for ordered accumulation (slower but reproducible)

**Sources:** [flash_attn/cute/interface.py:426-442]()

---

## Advanced Features

### Split-KV Parallelism

FA3 and FA4 support splitting the KV sequence dimension for parallel processing:

```mermaid
graph TB
    subgraph "Input"
        Q["Q: (batch, seqlen_q, nheads, headdim)"]
        K["K: (batch, seqlen_k, nheads_k, headdim)"]
    end
    
    subgraph "Split Processing (num_splits=3)"
        Split1["Split 0:<br/>K[:, 0:seqlen_k//3]"]
        Split2["Split 1:<br/>K[:, seqlen_k//3:2*seqlen_k//3]"]
        Split3["Split 2:<br/>K[:, 2*seqlen_k//3:]"]
        
        Partial1["out_partial[0]<br/>lse_partial[0]"]
        Partial2["out_partial[1]<br/>lse_partial[1]"]
        Partial3["out_partial[2]<br/>lse_partial[2]"]
    end
    
    subgraph "Combination"
        Combine["flash_attn_combine:<br/>Merge partial outputs<br/>using LSE"]
        FinalOut["out: final output"]
    end
    
    Q --> Split1
    Q --> Split2
    Q --> Split3
    
    K --> Split1
    K --> Split2
    K --> Split3
    
    Split1 --> Partial1
    Split2 --> Partial2
    Split3 --> Partial3
    
    Partial1 --> Combine
    Partial2 --> Combine
    Partial3 --> Combine
    
    Combine --> FinalOut
```

**Split-KV Constraints:**
- Not supported for `headdim >= 192` (memory constraints)
- Automatically disabled for small `num_n_blocks <= 4`
- Heuristic: `min(num_SMs // total_mblocks, max_splits, num_n_blocks)`

**Sources:** [flash_attn/cute/interface.py:255-263](), [flash_attn/cute/interface.py:504-515]()

### Packed GQA Optimization

When `pack_gqa=True`, Q heads are packed to match KV head layout:

```mermaid
graph LR
    subgraph "Standard GQA (pack_gqa=False)"
        QStd["Q: 6 heads"]
        KStd["K: 2 heads"]
        
        Map1["Head 0,1,2 → K head 0"]
        Map2["Head 3,4,5 → K head 1"]
    end
    
    subgraph "Packed GQA (pack_gqa=True)"
        QPacked["Q packed:<br/>(h_kv, qhead_per_kvhead, ...)<br/>(2, 3, ...)"]
        KPacked["K: 2 heads"]
        
        Efficient["Efficient indexing:<br/>Single memory layout"]
    end
    
    QStd --> Map1
    QStd --> Map2
    KStd --> Map1
    KStd --> Map2
    
    QPacked --> Efficient
    KPacked --> Efficient
```

**PackGQA Requirements:**
- `m_block_size % qhead_per_kvhead == 0` for FA4 SM100
- `128 % qhead_per_kvhead == 0` for FA4 SM100/110
- Disabled for block sparsity with non-broadcasted head dimensions

**Sources:** [flash_attn/cute/interface.py:419-421](), [flash_attn/cute/interface.py:484-486]()

---

## Example Usage Patterns

### Basic Attention

```python
import torch
from flash_attn import flash_attn_func

batch, seqlen, nheads, headdim = 4, 2048, 32, 128
q = torch.randn(batch, seqlen, nheads, headdim, dtype=torch.bfloat16, device='cuda')
k = torch.randn(batch, seqlen, nheads, headdim, dtype=torch.bfloat16, device='cuda')
v = torch.randn(batch, seqlen, nheads, headdim, dtype=torch.bfloat16, device='cuda')

# Standard attention
out, lse = flash_attn_func(q, k, v)

# Causal attention (for autoregressive models)
out, lse = flash_attn_func(q, k, v, causal=True)
```

### Grouped Query Attention (GQA)

```python
# Q has 32 heads, K/V have 8 heads (4:1 ratio)
q = torch.randn(batch, seqlen, 32, headdim, dtype=torch.bfloat16, device='cuda')
k = torch.randn(batch, seqlen, 8, headdim, dtype=torch.bfloat16, device='cuda')
v = torch.randn(batch, seqlen, 8, headdim, dtype=torch.bfloat16, device='cuda')

out, lse = flash_attn_func(q, k, v)  # Automatically handles GQA
```

### Variable-Length Sequences

```python
from flash_attn import flash_attn_varlen_func

# Three sequences: lengths [512, 256, 1024]
total_q = 512 + 256 + 1024  # 1792
q = torch.randn(total_q, nheads, headdim, dtype=torch.bfloat16, device='cuda')
k = torch.randn(total_q, nheads, headdim, dtype=torch.bfloat16, device='cuda')
v = torch.randn(total_q, nheads, headdim, dtype=torch.bfloat16, device='cuda')

cu_seqlens = torch.tensor([0, 512, 768, 1792], dtype=torch.int32, device='cuda')

out, lse = flash_attn_varlen_func(
    q, k, v,
    cu_seqlens_q=cu_seqlens,
    cu_seqlens_k=cu_seqlens,
    max_seqlen_q=1024,
    max_seqlen_k=1024,
    causal=True
)
```

### KV Cache with RoPE

```python
from flash_attn import flash_attn_with_kvcache

batch, seqlen_cache, nheads, headdim = 4, 2048, 32, 128

# Pre-allocate cache
k_cache = torch.zeros(batch, seqlen_cache, nheads, headdim, dtype=torch.bfloat16, device='cuda')
v_cache = torch.zeros(batch, seqlen_cache, nheads, headdim, dtype=torch.bfloat16, device='cuda')

# New token (seqlen_new=1 for incremental decoding)
q = torch.randn(batch, 1, nheads, headdim, dtype=torch.bfloat16, device='cuda')
k_new = torch.randn(batch, 1, nheads, headdim, dtype=torch.bfloat16, device='cuda')
v_new = torch.randn(batch, 1, nheads, headdim, dtype=torch.bfloat16, device='cuda')

# RoPE coefficients
cache_seqlens = torch.tensor([127, 127, 127, 127], dtype=torch.int32, device='cuda')
rotary_dim = 64
rotary_cos = torch.randn(seqlen_cache, rotary_dim // 2, dtype=torch.float32, device='cuda')
rotary_sin = torch.randn(seqlen_cache, rotary_dim // 2, dtype=torch.float32, device='cuda')

# This updates k_cache and v_cache in-place
out = flash_attn_with_kvcache(
    q, k_cache, v_cache,
    k=k_new, v=v_new,
    cache_seqlens=cache_seqlens,
    rotary_cos=rotary_cos,
    rotary_sin=rotary_sin,
    causal=True
)
```

### FA4 with Custom Score Modifier

```python
from flash_attn.cute import flash_attn_func
import cutlass.cute as cute

# Define custom score modification
@cute.jit
def my_score_mod(scores, batch_idx, head_idx, q_idx, kv_idx, aux_tensors):
    # Apply custom transformation (e.g., relative position bias)
    return scores * 1.5  # Example: scale scores

q = torch.randn(batch, seqlen, nheads, headdim, dtype=torch.bfloat16, device='cuda')
k = torch.randn(batch, seqlen, nheads, headdim, dtype=torch.bfloat16, device='cuda')
v = torch.randn(batch, seqlen, nheads, headdim, dtype=torch.bfloat16, device='cuda')

out, lse = flash_attn_func(q, k, v, score_mod=my_score_mod)
```

**Sources:** [README.md:202-263](), [flash_attn/cute/interface.py:288-332]()

---

## Implementation Comparison Summary

| Feature | FA2 | FA3 | FA4 |
|---------|-----|-----|-----|
| **Target Architecture** | SM80+ | SM90 | SM80/90/100/120 |
| **Implementation** | C++/CUDA | C++/CUDA | Python CuTe DSL |
| **Compilation** | Build-time | Build-time | JIT runtime |
| **FP8 Support** | ✗ | ✓ | ✗ |
| **Block Sparsity** | ✗ | ✗ | ✓ |
| **Custom score_mod** | ✗ | ✗ | ✓ |
| **Custom mask_mod** | ✗ | ✗ | ✓ |
| **Split-KV** | ✓ | ✓ | ✓ |
| **Packed GQA** | ✗ | ✓ | ✓ |
| **Max headdim** | 256 | 256 | 256 (SM90), 192 (SM100) |
| **Backward Pass** | ✓ | ✓ | ✓ |
| **Deterministic Mode** | ✓ | ✓ | ✓ |

**Sources:** [flash_attn/__init__.py:1-17](), [hopper/flash_attn_interface.py:1-100](), [flash_attn/cute/interface.py:1-70]()

---

