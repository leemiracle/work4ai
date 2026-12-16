<!-- source: DeepWiki mcp.deepwiki.com · repo hyunwoongko/nanoRLHF · page 5 kernels: GPU Optimization Library · fetched 2026-12-07 -->

# kernels: GPU Optimization Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/one_step.png](assets/one_step.png)
- [nanorlhf/kernels/flash_attn_decode/ops.py](nanorlhf/kernels/flash_attn_decode/ops.py)
- [nanorlhf/kernels/flash_attn_decode/split_k.py](nanorlhf/kernels/flash_attn_decode/split_k.py)
- [nanorlhf/kernels/utils/vllm.py](nanorlhf/kernels/utils/vllm.py)
- [nanorlhf/nanosets/io/json_io.py](nanorlhf/nanosets/io/json_io.py)
- [nanorlhf/nanosets/utils.py](nanorlhf/nanosets/utils.py)
- [nanorlhf/nanovllm/core/scheduler.py](nanorlhf/nanovllm/core/scheduler.py)
- [nanorlhf/nanovllm/core/sequence.py](nanorlhf/nanovllm/core/sequence.py)

</details>



## Purpose and Scope

The `kernels` module provides a collection of custom Triton kernels optimized for Large Language Model (LLM) training and inference. These GPU operations are performance-critical components that directly impact throughput and memory efficiency. The module focuses on two primary areas: Flash Attention implementations for both prefill and decode phases, and efficient KV cache management operations.

This module is primarily consumed by **nanovllm** (see [nanovllm: High-Performance Inference Engine](#6)) for inference operations and by **nanoverl** (see [nanoverl: RLHF Training Framework](#7)) for training with attention optimizations. For the complete inference engine architecture that uses these kernels, see [LLM Engine and Model Runner Architecture](#6.1). For KV cache lifecycle and scheduling, see [Paged KV Cache and Context Management](#6.3).

**Sources:** [README.md:64-71](), [nanorlhf/kernels/flash_attn_decode/ops.py:1-324]()

---

## Architecture Overview

The kernels module is organized into several functional categories, each addressing specific computational bottlenecks in LLM workloads:

```mermaid
graph TB
    subgraph "Kernels Module Architecture"
        FlashAttn["flash_attn_varlen_func<br/>Variable-length prefill attention"]
        PagedDecode["flash_attn_decode_paged<br/>Paged decode attention"]
        SplitK["flash_attn_decode_kernel_split_k_paged<br/>Split-K kernel"]
        ReduceK["flash_attn_decode_kernel_reduce_k<br/>Reduce-K kernel"]
        
        StoreKV["store_kv_to_cache<br/>KV cache store operation"]
        LoadKV["load_kv_from_cache_prefill<br/>KV cache load operation"]
        
        Context["Context<br/>Global state for prefill/decode"]
        PagedForward["paged_flash_attention_forward<br/>Integration entrypoint"]
    end
    
    subgraph "Consumers"
        NanoVLLM["nanovllm<br/>Inference Engine"]
        NanoVerl["nanoverl<br/>Training Framework"]
    end
    
    FlashAttn --> PagedForward
    PagedDecode --> PagedForward
    SplitK --> PagedDecode
    ReduceK --> PagedDecode
    StoreKV --> PagedForward
    LoadKV --> PagedForward
    Context --> PagedForward
    
    PagedForward --> NanoVLLM
    PagedForward --> NanoVerl
```

**Kernel Categories:**

| Category | Purpose | Key Functions |
|----------|---------|---------------|
| **Flash Attention** | Memory-efficient attention computation | `flash_attn_varlen_func`, `flash_attn_decode_paged` |
| **Split-K/Reduce-K** | Parallelization for long sequences | `flash_attn_decode_kernel_split_k_paged`, `flash_attn_decode_kernel_reduce_k` |
| **KV Cache Ops** | Store/load key-value tensors | `store_kv_to_cache`, `load_kv_from_cache_prefill` |
| **Integration Layer** | Context management and dispatch | `Context`, `paged_flash_attention_forward` |

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:1-324](), [nanorlhf/kernels/utils/vllm.py:1-338]()

---

## Flash Attention Operations

### Variable-Length Prefill Attention

During the prefill phase, multiple sequences of varying lengths are processed simultaneously using packed batch representation. The `flash_attn_varlen_func` kernel handles this efficiently without padding overhead.

**Key characteristics:**
- **Input format:** Packed sequences with cumulative sequence length arrays (`cu_seq_lens_q`, `cu_seq_lens_k`)
- **Memory layout:** Contiguous tensor of shape `(total_tokens, num_heads, dim)` where `total_tokens` is the sum of all sequence lengths
- **Causal masking:** Applied automatically when `causal=True`
- **Zero padding overhead:** No padding tokens are processed

**Usage pattern in inference:**
```python
# From compute_prefill in nanorlhf/kernels/utils/vllm.py:96-171
output = flash_attn_varlen_func(
    q,                    # (total_q, num_heads, dim)
    k_bh,                 # (total_k, num_heads, dim) 
    v_bh,                 # (total_k, num_heads, dim)
    cu_seq_lens_q=cu_seq_lens_q,  # [0, len1, len1+len2, ...]
    cu_seq_lens_k=cu_seq_lens_k,
    max_seq_len_q=max_seq_len_q,
    max_seq_len_k=max_seq_len_k,
    softmax_scale=scaling,
    causal=is_causal,
)
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:96-171]()

### Paged Decode Attention

The decode phase processes one token per sequence, requiring efficient access to the growing KV cache. The `flash_attn_decode_paged` function uses a paged memory layout to avoid memory fragmentation and enable preemption.

**Block structure:**
- **Block size:** 256 tokens (defined as `KVCACHE_BLOCK_SIZE`)
- **Block table:** Maps logical KV positions to physical memory blocks
- **Slot mapping:** Converts token positions to cache slots

**Invocation signature:**

[nanorlhf/kernels/flash_attn_decode/ops.py:42-73]()

```python
def flash_attn_decode_paged(
    q_bh: torch.Tensor,           # (batch*heads, 1, dim)
    k_slots: torch.Tensor,        # (num_slots, kv_heads, dim)
    v_slots: torch.Tensor,        # (num_slots, kv_heads, dim)
    block_tables: torch.Tensor,   # (batch, max_blocks)
    context_lens: torch.Tensor,   # (batch,)
    num_heads: int,
    kv_heads: int,
    causal: bool = True,
    softmax_scale: Optional[float] = None,
    block_size_k: int = 64,
    kv_block_size: int = KVCACHE_BLOCK_SIZE,
) -> torch.Tensor
```

**Two-stage execution:**

```mermaid
graph LR
    Query["Query<br/>(batch*heads, 1, dim)"] --> SplitK["Split-K Kernel<br/>Compute partial results"]
    KVCache["Paged KV Cache<br/>(num_slots, kv_heads, dim)"] --> SplitK
    BlockTable["Block Tables<br/>(batch, max_blocks)"] --> SplitK
    
    SplitK --> PartialOut["ez_dot_v<br/>max_q<br/>ez_sum"]
    PartialOut --> ReduceK["Reduce-K Kernel<br/>Aggregate splits"]
    ReduceK --> Output["Output<br/>(batch*heads, 1, dim)"]
```

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:42-173](), [nanorlhf/nanovllm/core/sequence.py:5]()

### Split-K Parallelization Strategy

For decode operations with long KV sequences, the Split-K approach parallelizes computation across the key/value dimension rather than the query dimension (which is always 1 during decode).

**Rationale (from kernel comments):**

[nanorlhf/kernels/flash_attn_decode/split_k.py:49-65]()

> Q. Why Split-K is needed for decoding?
> 
> In decoding, the query length (seq_len_q) is just 1 (for one token at a time), so it does not make sense to split along the query length dimension. However, the key/value cache can grow very long (seq_len_k) as more tokens are generated. To efficiently handle long key/value caches, we split along the key/value length dimension (Split-K).
>
> Q. Can we compute the final output directly in this kernel?
>
> No. We can't directly compute the final softmax output from partial results of each split, because softmax is a non-linear operation. To address this, we call Reduce-K kernel after this kernel. The Reduce-K kernel will aggregate the partial results from all splits to produce the final output.

**Split computation:**

| Stage | Kernel | Computation | Output |
|-------|--------|-------------|--------|
| 1. Split | `flash_attn_decode_kernel_split_k_paged` | Compute `exp(scores - max) * V` for each K split | `ez_dot_v`, `max_q`, `ez_sum` per split |
| 2. Reduce | `flash_attn_decode_kernel_reduce_k` | Aggregate across splits using online softmax | Final attention output |

**Heuristic for split_k selection:**

[nanorlhf/kernels/flash_attn_decode/ops.py:15-39]()

The `get_split_k` function determines the optimal number of splits based on batch size, number of heads, and sequence length. However, for CUDA graph compatibility, `split_k` is fixed to 1 in the current implementation [nanorlhf/kernels/flash_attn_decode/ops.py:78]().

**Sources:** [nanorlhf/kernels/flash_attn_decode/split_k.py:5-191](), [nanorlhf/kernels/flash_attn_decode/ops.py:15-39]()

---

## KV Cache Management

### Paged Memory Architecture

The KV cache uses a block-based allocation scheme to avoid memory fragmentation and enable efficient sequence preemption:

```mermaid
graph TB
    subgraph "Physical Memory"
        Block0["Block 0<br/>256 slots"]
        Block1["Block 1<br/>256 slots"]
        Block2["Block 2<br/>256 slots"]
        BlockN["Block N<br/>256 slots"]
    end
    
    subgraph "Logical Sequences"
        Seq0["Sequence 0<br/>512 tokens"]
        Seq1["Sequence 1<br/>300 tokens"]
    end
    
    subgraph "Block Tables"
        BT0["block_table[0] = [0, 1]"]
        BT1["block_table[1] = [2, N]"]
    end
    
    Seq0 --> BT0
    Seq1 --> BT1
    BT0 --> Block0
    BT0 --> Block1
    BT1 --> Block2
    BT1 --> BlockN
```

**Key parameters:**
- **KVCACHE_BLOCK_SIZE:** 256 tokens per block [nanorlhf/kernels/flash_attn_decode/ops.py:12]()
- **Cache layout:** `(num_blocks, block_size, kv_heads, head_dim)`
- **Slot mapping:** Maps token positions to `(block_id, offset_in_block)`

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:12](), [nanorlhf/nanovllm/core/sequence.py:49]()

### Store Operations

The `store_kv_to_cache` kernel writes new key and value states into the paged cache based on slot mapping:

**Prefill store pattern:**
```python
# Store all tokens in the prefill batch
store_kv_to_cache(
    key_states_not_repeated,    # (bsz, length, kv_heads, dim)
    value_states_not_repeated,
    key_cache,                  # (num_blocks, block_size, kv_heads, dim)
    value_cache,
    slot_mapping,               # (total_tokens,)
)
```

**Decode store pattern:**
```python
# Store only the last token (newly generated)
k_for_cache = key_states_not_repeated[:, -1:, :, :]
v_for_cache = value_states_not_repeated[:, -1:, :, :]
store_kv_to_cache(k_for_cache, v_for_cache, key_cache, value_cache, slot_mapping)
```

**Sources:** [nanorlhf/kernels/utils/vllm.py:64-93]()

### Load Operations

During prefill with cached KV (e.g., for RL training with prompt caching), the `load_kv_from_cache_prefill` kernel reconstructs key and value tensors from the block table:

**Load pattern:**
```python
k_bh, v_bh = load_kv_from_cache_prefill(
    context=context,
    cu_seq_lens_k=cu_seq_lens_k,
    key_cache=key_cache,
    value_cache=value_cache,
    num_heads=num_heads,
    dim=dim,
)
```

This is used when `context.block_tables is not None` during prefill [nanorlhf/kernels/utils/vllm.py:143-151](), indicating that KV states should be loaded from cache rather than computed fresh.

**Sources:** [nanorlhf/kernels/utils/vllm.py:143-151]()

---

## Integration with nanovllm

### Context Mechanism

The `Context` dataclass serves as global state that coordinates kernel selection and parameter passing between prefill and decode phases:

[nanorlhf/kernels/utils/vllm.py:14-26]()

```python
@dataclass
class Context:
    is_prefill: bool = False
    slot_mapping: Optional[torch.Tensor] = None
    context_lens: Optional[torch.Tensor] = None
    block_tables: Optional[torch.Tensor] = None
    cu_seq_lens_q: Optional[torch.Tensor] = None
    cu_seq_lens_k: Optional[torch.Tensor] = None
    max_seq_len_q: Optional[int] = None
    max_seq_len_k: Optional[int] = None
```

**Context lifecycle:**

```mermaid
sequenceDiagram
    participant ModelRunner
    participant set_context
    participant GLOBAL_CONTEXT
    participant paged_flash_attention_forward
    participant Kernel
    
    ModelRunner->>set_context: Configure for prefill/decode
    set_context->>GLOBAL_CONTEXT: Update state
    ModelRunner->>paged_flash_attention_forward: Forward pass
    paged_flash_attention_forward->>GLOBAL_CONTEXT: get_context()
    paged_flash_attention_forward->>Kernel: Dispatch appropriate kernel
    Kernel-->>paged_flash_attention_forward: Output
    paged_flash_attention_forward-->>ModelRunner: Attention output
```

**Usage pattern:**

[nanorlhf/kernels/utils/vllm.py:33-61]()

The context is set before each forward pass and provides all necessary metadata for kernel dispatch. The global `GLOBAL_CONTEXT` variable allows stateless kernel invocations while maintaining execution context.

**Sources:** [nanorlhf/kernels/utils/vllm.py:14-61]()

### Prefill vs Decode Execution Paths

The `paged_flash_attention_forward` function serves as the unified entrypoint for attention computation, dispatching to prefill or decode kernels based on context state:

**Dispatch logic:**

```mermaid
graph TB
    Entry["paged_flash_attention_forward<br/>Unified entrypoint"]
    
    GetCtx["get_context()"]
    StoreCheck{"slot_mapping<br/>not empty?"}
    Store["store_cache()<br/>Write new KV to cache"]
    
    PhaseCheck{"is_prefill?"}
    Prefill["compute_prefill()<br/>flash_attn_varlen_func"]
    Decode["compute_decode()<br/>flash_attn_decode_paged"]
    
    Entry --> GetCtx
    GetCtx --> StoreCheck
    StoreCheck -->|Yes| Store
    StoreCheck -->|No| PhaseCheck
    Store --> PhaseCheck
    PhaseCheck -->|True| Prefill
    PhaseCheck -->|False| Decode
    Prefill --> Output["Return attention output"]
    Decode --> Output
```

**Execution flow:**

| Phase | Context Checks | Kernel Path | KV Cache Behavior |
|-------|---------------|-------------|-------------------|
| **Prefill** | `is_prefill=True`, `cu_seq_lens_q` set | `compute_prefill` → `flash_attn_varlen_func` | Store all tokens via `slot_mapping` |
| **Decode** | `is_prefill=False`, `block_tables` set | `compute_decode` → `flash_attn_decode_paged` | Store only last token |

**Sources:** [nanorlhf/kernels/utils/vllm.py:236-337](), [nanorlhf/kernels/utils/vllm.py:96-171](), [nanorlhf/kernels/utils/vllm.py:174-233]()

---

## CUDA Graph Compatibility

CUDA graphs capture a sequence of kernel launches and replay them with minimal CPU overhead. The kernels module is designed for CUDA graph compatibility with specific considerations:

**Deprecated vs Graph-Compatible Kernels:**

The module includes a deprecated `flash_attn_decode` function [nanorlhf/kernels/flash_attn_decode/ops.py:177-323]() that loads KV tensors in Python before kernel invocation. This approach is incompatible with CUDA graphs because:

1. **Dynamic control flow:** Python-side KV loading introduces dynamic operations that cannot be captured
2. **Variable tensor shapes:** The loading logic adapts to sequence lengths

The current `flash_attn_decode_paged` function resolves this by:

1. **Direct cache access:** The kernel directly accesses the paged KV cache via block tables
2. **Fixed grid dimensions:** Split-K is fixed to 1 to ensure constant grid dimensions [nanorlhf/kernels/flash_attn_decode/ops.py:78]()
3. **No Python preprocessing:** All indexing logic is within the Triton kernel

**Design implications:**

[nanorlhf/kernels/flash_attn_decode/split_k.py:61-65]()

> Q. What is difference between this paged kernel and the deprecated kernel?
> 
> This kernel gets the huge KV cache directly and loads only the needed KV tensors based on the block table. But the deprecated kernel requires preloaded KV tensors by Python code. The problem is the KV cache loading function written in Python can not be used with CUDA graphs, because it has dynamic control flow.

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:77-78](), [nanorlhf/kernels/flash_attn_decode/split_k.py:61-65](), [nanorlhf/kernels/flash_attn_decode/ops.py:204-205]()

---

## Summary

The `kernels` module provides three critical GPU optimizations for nanoRLHF:

1. **Flash Attention implementations** with separate optimized paths for prefill (variable-length batching) and decode (paged access) phases
2. **Split-K/Reduce-K parallelization** to handle long KV sequences efficiently during decode
3. **Paged KV cache operations** with 256-token block granularity for memory efficiency and preemption support

These kernels integrate seamlessly with nanovllm's inference engine through the `Context` mechanism, which coordinates prefill/decode dispatch and manages metadata flow. The design prioritizes CUDA graph compatibility by moving all dynamic logic into Triton kernels and maintaining fixed grid dimensions.

**Sources:** [nanorlhf/kernels/flash_attn_decode/ops.py:1-324](), [nanorlhf/kernels/flash_attn_decode/split_k.py:1-344](), [nanorlhf/kernels/utils/vllm.py:1-338]()

---

