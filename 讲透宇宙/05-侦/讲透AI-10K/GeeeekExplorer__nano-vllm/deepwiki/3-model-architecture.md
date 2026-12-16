<!-- source: DeepWiki mcp.deepwiki.com · repo GeeeekExplorer/nano-vllm · page 3 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/layers/attention.py](nanovllm/layers/attention.py)
- [nanovllm/layers/linear.py](nanovllm/layers/linear.py)
- [nanovllm/models/qwen3.py](nanovllm/models/qwen3.py)

</details>



This document provides an overview of the neural network model implementation in nano-vLLM. It covers the `Qwen3ForCausalLM` architecture, including its decoder layers, attention mechanisms, and supporting components. The model is implemented in [nanovllm/models/qwen3.py]() and integrates with the engine's execution pipeline described in [Architecture Overview](#1.2).

For detailed information about specific components:
- Model structure and integration: [Qwen3 Model Architecture](#3.1)
- Attention implementation and KV cache: [Attention Mechanism](#3.2)
- Distributed weight sharding: [Linear Layers and Tensor Parallelism](#3.3)
- Feed-forward layers: [MLP and Activation Functions](#3.4)
- Input/output layers: [Embeddings and Language Model Head](#3.5)
- Normalization implementation: [Normalization Layers](#3.6)

## Model Overview

The model implementation follows a standard transformer decoder architecture adapted for causal language modeling. The `Qwen3ForCausalLM` class serves as the top-level interface, exposing two primary methods:
- `forward()` - Processes input tokens and returns hidden states [nanovllm/models/qwen3.py:205-212]()
- `compute_logits()` - Converts hidden states to vocabulary logits [nanovllm/models/qwen3.py:214-216]()

The architecture is designed for tensor parallel execution, with weights automatically sharded across multiple GPUs when `tp_size > 1`. All parallel linear layers coordinate through NCCL collectives to maintain mathematical equivalence with single-GPU execution [nanovllm/layers/linear.py:154-155]().

**Sources:** [nanovllm/models/qwen3.py:186-216](), [nanovllm/layers/linear.py:1-157]()

## Model Class Hierarchy

The following diagram shows the class structure and composition relationships in the model implementation:

```mermaid
classDiagram
    class Qwen3ForCausalLM {
        +Qwen3Model model
        +ParallelLMHead lm_head
        +dict packed_modules_mapping
        +forward(input_ids, positions) Tensor
        +compute_logits(hidden_states) Tensor
    }
    
    class Qwen3Model {
        +VocabParallelEmbedding embed_tokens
        +ModuleList layers
        +RMSNorm norm
        +forward(input_ids, positions) Tensor
    }
    
    class Qwen3DecoderLayer {
        +Qwen3Attention self_attn
        +Qwen3MLP mlp
        +RMSNorm input_layernorm
        +RMSNorm post_attention_layernorm
        +forward(positions, hidden_states, residual) tuple
    }
    
    class Qwen3Attention {
        +QKVParallelLinear qkv_proj
        +RowParallelLinear o_proj
        +BaseRotaryEmbedding rotary_emb
        +Attention attn
        +RMSNorm q_norm
        +RMSNorm k_norm
        +forward(positions, hidden_states) Tensor
    }
    
    class Qwen3MLP {
        +MergedColumnParallelLinear gate_up_proj
        +RowParallelLinear down_proj
        +SiluAndMul act_fn
        +forward(x) Tensor
    }
    
    class VocabParallelEmbedding {
        +Parameter weight
        +forward(input_ids) Tensor
    }
    
    class ParallelLMHead {
        +Parameter weight
        +forward(hidden_states) Tensor
    }
    
    Qwen3ForCausalLM *-- Qwen3Model
    Qwen3ForCausalLM *-- ParallelLMHead
    Qwen3Model *-- VocabParallelEmbedding
    Qwen3Model *-- Qwen3DecoderLayer
    Qwen3Model *-- RMSNorm
    Qwen3DecoderLayer *-- Qwen3Attention
    Qwen3DecoderLayer *-- Qwen3MLP
    Qwen3DecoderLayer *-- RMSNorm
    Qwen3Attention *-- QKVParallelLinear
    Qwen3Attention *-- RowParallelLinear
    Qwen3Attention *-- Attention
    Qwen3MLP *-- MergedColumnParallelLinear
    Qwen3MLP *-- RowParallelLinear
```

**Sources:** [nanovllm/models/qwen3.py:14-216]()

## Forward Pass Data Flow

The model processes tokens through a sequential pipeline. The following diagram illustrates the data flow through `Qwen3ForCausalLM.forward()` and `compute_logits()`:

```mermaid
flowchart TD
    input_ids["input_ids: Tensor"]
    positions["positions: Tensor"]
    
    subgraph Qwen3Model["Qwen3Model.forward()"]
        embed["VocabParallelEmbedding.embed_tokens"]
        hidden1["hidden_states"]
        residual["residual = None"]
        
        subgraph DecoderLoop["for layer in layers"]
            subgraph Qwen3DecoderLayer["Qwen3DecoderLayer.forward()"]
                ln1["RMSNorm.input_layernorm"]
                
                subgraph Qwen3Attention["Qwen3Attention"]
                    qkv["QKVParallelLinear.qkv_proj"]
                    split["split into q, k, v"]
                    qknorm["Optional: q_norm, k_norm"]
                    rope["RotaryEmbedding.rotary_emb"]
                    attn["Attention.attn"]
                    o_proj["RowParallelLinear.o_proj"]
                end
                
                ln2["RMSNorm.post_attention_layernorm"]
                
                subgraph Qwen3MLP["Qwen3MLP"]
                    gate_up["MergedColumnParallelLinear.gate_up_proj"]
                    silu["SiluAndMul.act_fn"]
                    down["RowParallelLinear.down_proj"]
                end
            end
        end
        
        final_norm["RMSNorm.norm"]
        hidden_final["hidden_states"]
    end
    
    logits_compute["Qwen3ForCausalLM.compute_logits()"]
    lm_head["ParallelLMHead.lm_head"]
    logits["logits"]
    
    input_ids --> embed
    positions --> rope
    embed --> hidden1
    hidden1 --> residual
    residual --> ln1
    ln1 --> qkv
    qkv --> split
    split --> qknorm
    qknorm --> rope
    rope --> attn
    attn --> o_proj
    o_proj --> ln2
    ln2 --> gate_up
    gate_up --> silu
    silu --> down
    down --> DecoderLoop
    DecoderLoop --> final_norm
    final_norm --> hidden_final
    hidden_final --> logits_compute
    logits_compute --> lm_head
    lm_head --> logits
```

**Sources:** [nanovllm/models/qwen3.py:72-88, 113-117, 146-159, 173-183, 205-216]()

## Component Summary

### Top-Level Model Classes

| Class | File Location | Purpose |
|-------|--------------|---------|
| `Qwen3ForCausalLM` | [nanovllm/models/qwen3.py:186-216]() | Top-level model interface. Exposes `forward()` for hidden state computation and `compute_logits()` for vocabulary projection. Contains `packed_modules_mapping` for weight loading. |
| `Qwen3Model` | [nanovllm/models/qwen3.py:162-183]() | Core transformer stack. Manages embeddings, decoder layers, and final normalization. |
| `Qwen3DecoderLayer` | [nanovllm/models/qwen3.py:120-159]() | Individual transformer block. Implements pre-normalization architecture with attention and MLP sub-layers, fused residual connections. |

See [Qwen3 Model Architecture](#3.1) for detailed documentation of these classes and their integration with the engine.

**Sources:** [nanovllm/models/qwen3.py:120-216]()

### Attention Components

The `Qwen3Attention` class ([nanovllm/models/qwen3.py:14-88]()) implements multi-head attention with grouped query attention (GQA) support. Key features:

- **QKV Projection**: Single `QKVParallelLinear` layer projects to query, key, and value simultaneously [nanovllm/models/qwen3.py:42-48]().
- **Optional Q/K Normalization**: When `qkv_bias=False`, applies `RMSNorm` to queries and keys ([nanovllm/models/qwen3.py:68-70, 82-84]()).
- **RoPE Embeddings**: Rotary positional embeddings applied to queries and keys ([nanovllm/models/qwen3.py:56-61, 85]()).
- **FlashAttention**: Core attention computation with KV cache management through a custom Triton kernel `store_kvcache_kernel` ([nanovllm/layers/attention.py:11-31, 62-63]()).
- **Output Projection**: `RowParallelLinear` with all-reduce for tensor parallelism ([nanovllm/models/qwen3.py:49-53, 87]()).

The attention mechanism handles both prefill (processing all prompt tokens) and decode (processing one token) phases transparently using `flash_attn_varlen_func` and `flash_attn_with_kvcache` [nanovllm/layers/attention.py:64-74](). See [Attention Mechanism](#3.2) for implementation details.

**Sources:** [nanovllm/models/qwen3.py:14-88](), [nanovllm/layers/attention.py:11-75]()

### MLP Components

The `Qwen3MLP` class ([nanovllm/models/qwen3.py:91-117]()) implements the feed-forward network with SwiGLU activation:

```
gate_up_proj: hidden_size → [intermediate_size, intermediate_size]
act_fn: gate * silu(up)
down_proj: intermediate_size → hidden_size
```

The `gate_up_proj` uses `MergedColumnParallelLinear` to compute gate and up projections in a single operation, reducing memory overhead [nanovllm/models/qwen3.py:100-104](). The `down_proj` applies `RowParallelLinear` with all-reduce to aggregate results across tensor parallel ranks [nanovllm/models/qwen3.py:105-109](). See [MLP and Activation Functions](#3.4) for details.

**Sources:** [nanovllm/models/qwen3.py:91-117]()

### Embedding and Head Layers

Input and output layers handle vocabulary mapping with tensor parallelism:

| Layer | Location | Sharding Strategy |
|-------|----------|-------------------|
| `VocabParallelEmbedding` | [nanovllm/models/qwen3.py:169]() | Vocabulary dimension sharded across `tp_size` ranks |
| `ParallelLMHead` | [nanovllm/models/qwen3.py:201]() | Vocabulary dimension sharded, requires gather for full logits |

When `tie_word_embeddings=True` in the model config, the `lm_head.weight` parameter shares storage with `embed_tokens.weight` ([nanovllm/models/qwen3.py:202-203]()). This reduces memory usage while maintaining mathematical equivalence. See [Embeddings and Language Model Head](#3.5) for implementation details.

**Sources:** [nanovllm/models/qwen3.py:169, 201-203]()

### Normalization

All normalization uses `RMSNorm` ([nanovllm/models/qwen3.py:8]()), which implements Root Mean Square Layer Normalization. The implementation supports fused residual connections to minimize memory traffic:

```python
# Without residual
hidden_states = norm(hidden_states)

# With residual (fused)
hidden_states, residual = norm(hidden_states, residual)
```

Each `Qwen3DecoderLayer` contains two `RMSNorm` instances: `input_layernorm` (pre-attention) and `post_attention_layernorm` (pre-MLP) ([nanovllm/models/qwen3.py:143-144]()). The `Qwen3Model` has a final `norm` layer ([nanovllm/models/qwen3.py:171]()). See [Normalization Layers](#3.6) for technical details.

**Sources:** [nanovllm/models/qwen3.py:8, 69-70, 143-144, 171]()

## Key Architecture Features

### Tensor Parallelism Integration

The model architecture is designed for seamless tensor parallel execution. Key design choices:

1. **Head Sharding**: Attention heads are divided evenly across ranks ([nanovllm/models/qwen3.py:29-35]())
   ```python
   self.num_heads = self.total_num_heads // tp_size
   self.num_kv_heads = self.total_num_kv_heads // tp_size
   ```

2. **Vocabulary Sharding**: Embeddings and LM head are sharded along vocabulary dimension ([nanovllm/models/qwen3.py:169, 201]())

3. **Communication Patterns**: 
   - Column-parallel layers: No communication needed [nanovllm/layers/linear.py:72-73]()
   - Row-parallel layers: All-reduce after computation ([nanovllm/layers/linear.py:154-155]())
   - LM head: Gather operation to rank 0 (handled by `ModelRunner`)

See [Linear Layers and Tensor Parallelism](#3.3) for detailed communication patterns.

**Sources:** [nanovllm/models/qwen3.py:29-35, 169, 201](), [nanovllm/layers/linear.py:72-73, 154-155]()

### Weight Packing for Efficient Loading

The `packed_modules_mapping` dictionary ([nanovllm/models/qwen3.py:187-193]()) enables efficient weight loading from checkpoints that store weights separately:

```python
packed_modules_mapping = {
    "q_proj": ("qkv_proj", "q"),      # Query projection
    "k_proj": ("qkv_proj", "k"),      # Key projection
    "v_proj": ("qkv_proj", "v"),      # Value projection
    "gate_proj": ("gate_up_proj", 0), # Gate projection
    "up_proj": ("gate_up_proj", 1),   # Up projection
}
```

This mapping instructs the weight loader to pack separate `q_proj`, `k_proj`, and `v_proj` weights into a single `qkv_proj` tensor, and similarly for `gate_proj` and `up_proj` into `gate_up_proj`. See [Model Loading and Weight Management](#5.1) for loading details.

**Sources:** [nanovllm/models/qwen3.py:187-193]()

### Configuration and Initialization

The model is initialized from a `Qwen3Config` object, which provides:

- Model dimensions: `hidden_size`, `intermediate_size`, `num_hidden_layers` [nanovllm/models/qwen3.py:128-142]()
- Attention configuration: `num_attention_heads`, `num_key_value_heads`, `head_dim` [nanovllm/models/qwen3.py:129-134]()
- Normalization: `rms_norm_eps` [nanovllm/models/qwen3.py:132]()
- RoPE parameters: `rope_theta`, `rope_scaling`, `max_position_embeddings` [nanovllm/models/qwen3.py:131, 135-136]()
- Additional flags: `attention_bias`, `tie_word_embeddings`, `hidden_act` [nanovllm/models/qwen3.py:133, 141, 202]()

The configuration system is documented in [Configuration System](#4.1).

**Sources:** [nanovllm/models/qwen3.py:124-142, 163-170, 195-203]()

## Integration with Execution Pipeline

The model integrates with the execution pipeline through the `ModelRunner` ([ModelRunner - Distributed Execution Engine](#2.2)):

1. **Input Preparation**: `ModelRunner` constructs `input_ids` and `positions` tensors.
2. **Forward Pass**: `model.forward(input_ids, positions)` computes hidden states [nanovllm/models/qwen3.py:205-212]().
3. **Logits Computation**: `model.compute_logits(hidden_states)` projects to vocabulary [nanovllm/models/qwen3.py:214-216]().
4. **Distributed Gathering**: If `tp_size > 1`, logits are gathered to rank 0.
5. **Token Sampling**: The `Sampler` selects next tokens from logits.

This separation allows the model to remain agnostic to batching, KV cache management, and distributed coordination, which are handled by the `ModelRunner` and `Context` system ([Context Management](#4.4)).

**Sources:** [nanovllm/models/qwen3.py:205-216]()

---

