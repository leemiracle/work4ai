<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · page 3 Attention Mechanisms · fetched 2026-11-22 -->

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inf_llm/attention/dot_production_attention/__init__.py](inf_llm/attention/dot_production_attention/__init__.py)
- [inf_llm/attention/infinite_lm.py](inf_llm/attention/infinite_lm.py)
- [inf_llm/attention/stream_llm.py](inf_llm/attention/stream_llm.py)

</details>



This document provides an overview of the attention mechanisms available in InfLLM for processing infinite-length contexts. These mechanisms implement multi-stage attention patterns that combine local context, initial context, and efficient caching strategies to enable processing of arbitrarily long sequences without retraining existing models.

For details on the underlying attention computation implementations, see [Dot Product Attention Implementations](#3.3). For information on how these attention mechanisms integrate with pre-trained models, see [Model Integration](#4).

## Architecture Overview

InfLLM implements multiple attention variants that share a common multi-stage attention architecture. Each variant optimizes different aspects of long-context processing while maintaining compatibility with standard transformer attention interfaces.

```mermaid
graph TD
    subgraph "Attention Variant Factory"
        factory["get_multi_stage_dot_production_attention()"]
        triton_check{"fattn parameter"}
        triton_impl["TritonMultiStageDotProductionAttention"]
        torch_impl["TorchMultiStageDotProductionAttention"]
    end
    
    subgraph "Attention Variants"
        infinite_lm["infinite_lm_forward()"]
        stream_lm["stream_llm_forward()"]
    end
    
    subgraph "Multi-Stage Attention Pattern"
        local_stage["Local Attention Stage"]
        init_stage["Initial Context Stage"]
        combine["attn.append() operations"]
        result["attn.get_result()"]
    end
    
    factory --> triton_check
    triton_check -->|"True"| triton_impl
    triton_check -->|"False or error"| torch_impl
    
    infinite_lm --> factory
    stream_lm --> factory
    
    triton_impl --> local_stage
    torch_impl --> local_stage
    
    local_stage --> combine
    init_stage --> combine
    combine --> result
```

Sources: [inf_llm/attention/dot_production_attention/__init__.py:4-26](), [inf_llm/attention/infinite_lm.py:6-7](), [inf_llm/attention/stream_llm.py:6-7]()

## Attention Variant Implementations

InfLLM provides two primary attention variants, each optimized for different use cases while sharing the same underlying multi-stage attention framework.

### Function Signatures and Parameters

| Variant | Function | Key Parameters | Use Case |
|---------|----------|----------------|----------|
| Infinite LM | `infinite_lm_forward` | `n_local`, `n_init`, `fattn` | Infinite context with sliding window |
| Stream LM | `stream_llm_forward` | `n_local`, `n_init`, `fattn` | Streaming processing with enhanced position encoding |

**Common Parameters:**
- `n_local`: Number of recent tokens to keep in local attention window
- `n_init`: Number of initial tokens to preserve from sequence start  
- `fattn`: Whether to use Triton flash attention implementation

Sources: [inf_llm/attention/infinite_lm.py:6](), [inf_llm/attention/stream_llm.py:6]()

## Multi-Stage Attention Computation Flow

Both attention variants implement a consistent multi-stage computation pattern that processes different context regions separately before combining results.

```mermaid
graph LR
    subgraph "Input Processing"
        query["query tensor"]
        key_value["key_value tensor"]
        past_kv["past_key_value cache"]
    end
    
    subgraph "Projection & Reshaping"
        project_q["project_q()"]
        project_k["project_k()"]
        project_v["project_v()"]
        reshape["view() & permute()"]
    end
    
    subgraph "Context Partitioning"
        local_ctx["Local Context (n_local)"]
        init_ctx["Initial Context (n_init)"]
        pos_bias["position_bias application"]
    end
    
    subgraph "Multi-Stage Attention"
        attn_obj["Attn object creation"]
        append_local["attn.append() local"]
        append_init["attn.append() init"]
        get_result["attn.get_result()"]
    end
    
    subgraph "Output Processing"
        attention_out["attention_out()"]
        cache_update["Cache update"]
    end
    
    query --> project_q
    key_value --> project_k
    key_value --> project_v
    past_kv --> reshape
    
    project_q --> reshape
    project_k --> reshape
    project_v --> reshape
    
    reshape --> local_ctx
    reshape --> init_ctx
    pos_bias --> local_ctx
    pos_bias --> init_ctx
    
    local_ctx --> attn_obj
    init_ctx --> attn_obj
    attn_obj --> append_local
    append_local --> append_init
    append_init --> get_result
    
    get_result --> attention_out
    attention_out --> cache_update
```

Sources: [inf_llm/attention/infinite_lm.py:17-94](), [inf_llm/attention/stream_llm.py:17-104]()

## Key-Value Caching Strategy

Both attention variants implement efficient caching that maintains only essential tokens while discarding intermediate context to bound memory usage.

### Cache Management Logic

```mermaid
graph TD
    subgraph "Cache Decision Logic"
        len_check{"len_k <= n_local + n_init?"}
        full_cache["Store full h_k, h_v"]
        selective_cache["Selective caching"]
    end
    
    subgraph "Selective Cache Construction"
        init_tokens["h_k[:, :, :n_init, :]"]
        recent_tokens["h_k[:, :, max(0, len_k - n_local):, :]"]
        concat_cache["torch.cat([init_tokens, recent_tokens])"]
    end
    
    subgraph "Cache Tuple"
        cache_tuple["(h_k_cache, h_v_cache, len_k)"]
    end
    
    len_check -->|"True"| full_cache
    len_check -->|"False"| selective_cache
    
    selective_cache --> init_tokens
    selective_cache --> recent_tokens
    init_tokens --> concat_cache
    recent_tokens --> concat_cache
    concat_cache --> cache_tuple
    full_cache --> cache_tuple
```

**Cache Structure:**
- **Initial Context**: First `n_init` tokens preserved throughout sequence
- **Local Context**: Most recent `n_local` tokens maintained in sliding window
- **Discarded Context**: Intermediate tokens between initial and local windows

Sources: [inf_llm/attention/infinite_lm.py:40-49](), [inf_llm/attention/stream_llm.py:42-50]()

## Position Encoding Differences

The key difference between `infinite_lm_forward` and `stream_llm_forward` lies in their position encoding strategies:

### Infinite LM Position Encoding
```python
# Single angle application for initial context
init_h_q = position_bias.apply_rotary_pos_emb_one_angle(h_q, n_local)
init_h_k = h_k[:, :, :n_init, :].contiguous()
```

### Stream LM Position Encoding  
```python
# Offset angle for query, explicit encoding for keys
init_h_q = position_bias.apply_rotary_pos_emb_one_angle(h_q, n_local + n_init)
init_h_k = position_bias.apply_rotary_pos_emb(
    h_k[:, :, :n_init, :].contiguous(), 
    n_init, n_init, position_bias._cos_cached, position_bias._sin_cached
)
```

The `stream_llm_forward` variant applies more sophisticated position encoding that accounts for the streaming nature of input processing.

Sources: [inf_llm/attention/infinite_lm.py:64-69](), [inf_llm/attention/stream_llm.py:69-76]()

## Implementation Backend Selection

InfLLM automatically selects the optimal attention implementation backend based on availability and configuration:

```mermaid
graph TD
    subgraph "Backend Selection Flow"
        fattn_param{"fattn parameter"}
        triton_attempt["Attempt Triton import"]
        triton_success{"Import successful?"}
        use_triton["Use TritonMultiStageDotProductionAttention"]
        use_torch["Use TorchMultiStageDotProductionAttention"]
        warn_fallback["Emit warning about fallback"]
    end
    
    fattn_param -->|"True"| triton_attempt
    fattn_param -->|"False"| use_torch
    triton_attempt --> triton_success
    triton_success -->|"Yes"| use_triton
    triton_success -->|"No"| warn_fallback
    warn_fallback --> use_torch
```

**Backend Characteristics:**
- **Triton Implementation**: High-performance GPU kernels with fused operations
- **PyTorch Implementation**: Standard PyTorch operations as reliable fallback
- **Automatic Fallback**: Graceful degradation when Triton unavailable

Sources: [inf_llm/attention/dot_production_attention/__init__.py:8-24]()

---

