<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/quest_slides.pdf](assets/quest_slides.pdf)
- [evaluation/quest_attention.py](evaluation/quest_attention.py)

</details>



## Purpose and Scope

This page provides an overview of Quest's fundamental design principles and architectural components. It covers the high-level organization of the system, the interaction between major components, and the two-phase inference pipeline. For detailed explanations of specific mechanisms, see:
- Query-aware sparsity algorithm: [Query-Aware Sparsity](#2.1)
- Memory management and page structures: [Paged KV Cache](#2.2)  
- Attention computation details: [Quest Attention Mechanism](#2.3)
- Model integration specifics: [Model Integration](#3.2)

## Overview

Quest is a long-context LLM inference framework that reduces memory bandwidth bottlenecks through **query-aware sparsity**. The architecture consists of three major layers:

1. **CUDA Kernel Layer**: Custom kernels for paged KV cache operations and rotary position embeddings
2. **PyTorch Extension Layer**: Python bindings exposing kernel operations to PyTorch via PyBind11
3. **Model Integration Layer**: Modified transformer attention modules that integrate with HuggingFace Transformers

The key architectural innovation is that Quest dynamically selects which portions of the KV cache to load based on the current query vector, rather than loading the entire cache or using query-independent eviction policies.

**Sources:** [README.md:11-17](), [README.md:106]()

## Key Design Principles

### Query-Aware Token Selection

Unlike prior work (H2O, StreamingLLM) that uses global or query-independent heuristics, Quest estimates token criticality specifically for each query. The system maintains **min/max metadata** for key vectors within each cache page, enabling fast approximation of attention scores without materializing the full attention matrix.

### Page-Based Memory Management

Quest organizes the KV cache into fixed-size pages (typically 16 tokens per page). This granularity provides:
- Efficient partial loading (load only selected pages)
- Reduced memory fragmentation
- Alignment with GPU memory access patterns
- Fast metadata-based page ranking

### Two-Phase Optimization

Quest distinguishes between:
- **Prefill phase**: Process the entire input context in one pass
- **Decode phase**: Autoregressive generation with per-token query-aware selection

Different CUDA kernels optimize for each phase's distinct access patterns.

**Sources:** [README.md:14-17](), [evaluation/quest_attention.py:146-184]()

## Architectural Components

```mermaid
graph TB
    subgraph CUDALayer["CUDA Kernel Layer"]
        AppendPrefill["AppendPagedKVCachePrefill<br/>(kernels/src/)"]
        AppendDecode["AppendPagedKVCacheDecode<br/>(kernels/src/)"]
        RoPEKernel["QKApplyRotaryInPlace<br/>(kernels/src/)"]
    end
    
    subgraph PyTorchExt["PyTorch Extension Layer"]
        KernelsModule["_kernels module<br/>(quest/ops/csrc/)"]
        PyBindOps["PyBind11 bindings<br/>append_paged_kv_cache()"]
    end
    
    subgraph ModelLayer["Model Integration Layer"]
        QuestAttn["Quest Attention<br/>forward()"]
        FlashForward["flash_forward()<br/>fallback"]
        CriticalityEst["Token Criticality<br/>quantized_weight computation"]
        MaskGen["local_heavy_hitter_mask()<br/>page selection"]
    end
    
    subgraph TransformersInt["HuggingFace Integration"]
        LlamaAttn["LlamaAttention<br/>MistralAttention"]
        DynCache["DynamicCache<br/>cache_utils"]
    end
    
    AppendDecode --> KernelsModule
    AppendPrefill --> KernelsModule
    RoPEKernel --> KernelsModule
    
    KernelsModule --> PyBindOps
    PyBindOps --> QuestAttn
    
    QuestAttn --> CriticalityEst
    CriticalityEst --> MaskGen
    MaskGen --> QuestAttn
    
    QuestAttn --> FlashForward
    LlamaAttn --> QuestAttn
    DynCache --> QuestAttn
```

### CUDA Kernel Layer

The foundational layer implements three core operations:

| Kernel | Purpose | Phase |
|--------|---------|-------|
| `AppendPagedKVCachePrefill` | Initialize KV cache with full context | Prefill |
| `AppendPagedKVCacheDecode` | Append single token to cache | Decode |
| `QKApplyRotaryInPlace` | Apply rotary position embeddings | Both |

These kernels operate on the `paged_kv_t` data structure, which stores KV cache in page-granular format with accompanying min/max metadata.

### PyTorch Extension Layer

The `_kernels` Python module [quest/ops/csrc/]() wraps CUDA kernels using PyBind11, exposing them as PyTorch operations. This layer handles:
- Tensor type conversions (PyTorch ↔ CUDA)
- Device memory management
- Error propagation to Python

### Model Integration Layer

The top layer modifies transformer attention modules. The `enable_quest_attention_eval()` function [evaluation/quest_attention.py:247-266]() patches `LlamaAttention` and `MistralAttention` instances by:

1. Saving the original `forward()` as `flash_forward()`
2. Replacing `forward()` with Quest's query-aware implementation
3. Injecting configuration parameters (`token_budget`, `chunk_size`, `layer_id`)

**Sources:** [evaluation/quest_attention.py:1-267](), [README.md:106]()

## Two-Phase Inference Pipeline

```mermaid
sequenceDiagram
    participant Input as "Input Tokens"
    participant Attn as "Quest Attention"
    participant Criticality as "Criticality Estimator"
    participant Cache as "Paged KV Cache"
    participant FlashAttn as "Flash Attention 2"
    
    Note over Input,FlashAttn: Prefill Phase (q_len > 1)
    Input->>Attn: hidden_states (q_len > 1)
    Attn->>FlashAttn: Use flash_forward()
    FlashAttn->>Cache: AppendPagedKVCachePrefill
    Cache-->>Attn: Initialize cache pages
    
    Note over Input,FlashAttn: Decode Phase (q_len = 1)
    Input->>Attn: hidden_states (q_len = 1)
    Attn->>Attn: Project Q, K, V
    Attn->>Criticality: query_states
    Criticality->>Criticality: Compute quantized_weight<br/>using min/max metadata
    Criticality->>Criticality: local_heavy_hitter_mask()<br/>select top-K pages
    Criticality-->>Attn: mask_bottom (selected pages)
    Attn->>Cache: Load only selected pages
    Cache-->>Attn: Subset of K, V tensors
    Attn->>Attn: Compute attention on subset
    Attn->>Cache: AppendPagedKVCacheDecode
    Attn-->>Input: attn_output
```

### Prefill Phase

When `q_len > 1`, Quest uses the standard Flash Attention 2 path via `flash_forward()` [evaluation/quest_attention.py:84-93](). This processes the entire input context efficiently without sparsity, populating the paged KV cache structure.

### Decode Phase

When `q_len == 1` (autoregressive generation), Quest activates query-aware selection [evaluation/quest_attention.py:95-240]():

1. **Project Q, K, V** through linear layers (`q_proj`, `k_proj`, `v_proj`)
2. **Apply RoPE** using `apply_rotary_pos_emb()`
3. **Compute quantized_weight**: Fast attention score approximation [evaluation/quest_attention.py:146-184]()
   - Sign-based transformation: `sign = (query_states > 0) + (~(query_states > 0)) * -1`
   - Max key per chunk: `chunk_max_key` [evaluation/quest_attention.py:166-179]()
   - Approximate score: `matmul(postive_query, chunk_max_key.transpose())`
4. **Select pages**: `local_heavy_hitter_mask()` chooses top-K chunks [evaluation/quest_attention.py:211-213]()
5. **Compute attention**: Only on selected tokens [evaluation/quest_attention.py:142-224]()
6. **Update cache**: Append new token via `AppendPagedKVCacheDecode`

### Early Layer Bypass

Layers below `layer_id < 2` always use Flash Attention [evaluation/quest_attention.py:84](). This is because early layers typically need broader context and benefit less from sparsity.

**Sources:** [evaluation/quest_attention.py:72-240]()

## Component Interactions

```mermaid
graph LR
    subgraph Configuration["Configuration Parameters"]
        TokenBudget["token_budget<br/>(256-32768)"]
        ChunkSize["chunk_size<br/>(typically 16)"]
        PageSize["page_size<br/>(16 tokens)"]
    end
    
    subgraph Runtime["Runtime State"]
        QueryVec["query_states<br/>(current query)"]
        KVPages["KV cache pages<br/>with min/max metadata"]
        LayerID["layer_id<br/>(0-31)"]
    end
    
    subgraph Selection["Page Selection Logic"]
        SignTransform["sign-based transformation"]
        ChunkMax["chunk_max_key computation"]
        QuantWeight["quantized_weight = Q @ chunk_max_key.T"]
        TopK["topk() selection"]
    end
    
    subgraph Execution["Attention Execution"]
        MaskGen["mask_bottom generation"]
        AttnCompute["Sparse attention computation"]
        CacheUpdate["Cache append operation"]
    end
    
    TokenBudget --> TopK
    ChunkSize --> ChunkMax
    PageSize --> KVPages
    
    QueryVec --> SignTransform
    KVPages --> ChunkMax
    LayerID --> Selection
    
    SignTransform --> QuantWeight
    ChunkMax --> QuantWeight
    QuantWeight --> TopK
    
    TopK --> MaskGen
    MaskGen --> AttnCompute
    AttnCompute --> CacheUpdate
    CacheUpdate --> KVPages
```

The diagram above illustrates how configuration parameters, runtime state, and selection logic interact during decode-phase attention:

### Configuration → Selection

- `token_budget`: Controls how many tokens to retain [evaluation/quest_attention.py:206]()
- `chunk_size`: Determines granularity of page selection [evaluation/quest_attention.py:55-56]()
- `page_size`: Defines KV cache page structure (typically 16 tokens)

### Runtime State → Computation

- `query_states`: Current query vector driving selection [evaluation/quest_attention.py:95-99]()
- `KVPages` with min/max metadata: Enable fast score approximation
- `layer_id`: Determines whether to use Quest or Flash Attention [evaluation/quest_attention.py:84]()

### Selection Logic Flow

1. Sign-based transformation converts query and keys to positive domain [evaluation/quest_attention.py:146-148]()
2. Chunk-level max computation aggregates key information [evaluation/quest_attention.py:166-179]()
3. `quantized_weight` approximates attention scores efficiently [evaluation/quest_attention.py:181-184]()
4. `topk()` selects critical pages based on `token_budget` [evaluation/quest_attention.py:55-56]()

**Sources:** [evaluation/quest_attention.py:72-240]()

## Configuration Parameters

Quest's behavior is controlled by several key parameters injected into attention modules:

| Parameter | Type | Default Range | Description |
|-----------|------|---------------|-------------|
| `token_budget` | int | 256-32768 | Maximum tokens to load from KV cache per query |
| `chunk_size` | int | 16 | Tokens per chunk for local heavy hitter masking |
| `layer_id` | int | 0-31 | Layer index (0=bottom, 31=top) |
| `page_size` | int | 16 | Tokens per KV cache page (kernel-level) |

### Token Budget

The `token_budget` parameter [evaluation/quest_attention.py:206]() provides the primary trade-off between efficiency and accuracy:
- **Lower values (256-2048)**: Maximum speedup, potential accuracy loss
- **Higher values (8192-32768)**: Closer to full attention, less speedup
- **Dynamic capping**: `token_budget = min(kv_seq_len, self.token_budget)` [evaluation/quest_attention.py:206]()

### Chunk Size

The `chunk_size` parameter [evaluation/quest_attention.py:266]() controls page selection granularity:
- Smaller chunks: Finer-grained selection, more overhead
- Larger chunks: Coarser selection, less overhead
- Interacts with `local_heavy_hitter_mask()` [evaluation/quest_attention.py:23-69]()

### Layer-Specific Behavior

The `layer_id` parameter [evaluation/quest_attention.py:258-259]() enables layer-specific policies:
- `layer_id < 2`: Always use Flash Attention [evaluation/quest_attention.py:84]()
- Higher layers: Quest attention with full query-aware selection
- Assigned during model initialization via `enable_quest_attention_eval()` [evaluation/quest_attention.py:247-266]()

**Sources:** [evaluation/quest_attention.py:206](), [evaluation/quest_attention.py:247-266]()

## Cache Management Integration

Quest integrates with HuggingFace's cache infrastructure:

```mermaid
graph TB
    subgraph CacheFormats["Cache Format Support"]
        Legacy["Legacy Cache<br/>Tuple[Tensor, Tensor]"]
        Dynamic["DynamicCache<br/>cache_utils"]
    end
    
    subgraph CacheOps["Cache Operations"]
        GetSeqLen["get_seq_length()"]
        UpdateCache["update(k, v, layer_idx)"]
        ConcatKV["torch.cat([past_k, k])"]
    end
    
    subgraph PagedStruct["Paged Structure"]
        Pages["Page array<br/>(page_size=16)"]
        Metadata["Min/Max metadata<br/>per page"]
        Indices["Page indices<br/>for selection"]
    end
    
    Legacy --> ConcatKV
    Dynamic --> GetSeqLen
    Dynamic --> UpdateCache
    
    GetSeqLen --> Pages
    UpdateCache --> Pages
    ConcatKV --> Pages
    
    Pages --> Metadata
    Metadata --> Indices
```

### Cache Format Handling

Quest supports both cache formats used by transformers [evaluation/quest_attention.py:112-137]():

**DynamicCache** (New format):
```python
if isinstance(past_key_value, DynamicCache):
    kv_seq_len = past_key_value.get_seq_length()
    key_states, value_states = past_key_value.update(
        key_states, value_states, layer_idx=self.layer_idx
    )
```

**Legacy Cache** (Tuple format):
```python
else:
    kv_seq_len = key_states.shape[-2]
    if past_key_value is not None:
        key_states = torch.cat([past_key_value[0], key_states], dim=2)
        value_states = torch.cat([past_key_value[1], value_states], dim=2)
    past_key_value = (key_states, value_states) if use_cache else None
```

Both paths ultimately feed into the paged structure managed by Quest's CUDA kernels.

**Sources:** [evaluation/quest_attention.py:112-137]()

## Error Handling and Edge Cases

Quest includes several safety checks and edge case handlers:

### Dimension Validation

```python
if attn_weights.size() != (bsz, self.num_heads, q_len, kv_seq_len):
    raise ValueError(...)
```
[evaluation/quest_attention.py:186-190]()

### Attention Mask Handling

Quest properly handles causal attention masks [evaluation/quest_attention.py:192-204]():
- Applies mask to both `attn_weights` and `quantized_weight`
- Clamps values to dtype minimum to prevent overflow
- Respects triangular masking via `torch.tril()` [evaluation/quest_attention.py:217]()

### Token Budget Clamping

Prevents requesting more tokens than available [evaluation/quest_attention.py:206]():
```python
token_budget = min(kv_seq_len, self.token_budget)
```

### GQA Support

Quest handles Grouped Query Attention through `repeat_kv()` [evaluation/quest_attention.py:139-140]():
```python
key_states = repeat_kv(key_states, self.num_key_value_groups)
value_states = repeat_kv(value_states, self.num_key_value_groups)
```

**Sources:** [evaluation/quest_attention.py:139-140](), [evaluation/quest_attention.py:186-217]()

---

