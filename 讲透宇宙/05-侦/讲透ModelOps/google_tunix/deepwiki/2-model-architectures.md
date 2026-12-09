<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 2 Model Architectures · fetched 2026-11-28 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tunix/models/gemma/model.py](tunix/models/gemma/model.py)
- [tunix/models/gemma3/model.py](tunix/models/gemma3/model.py)
- [tunix/models/llama3/model.py](tunix/models/llama3/model.py)
- [tunix/models/qwen2/model.py](tunix/models/qwen2/model.py)
- [tunix/models/qwen3/model.py](tunix/models/qwen3/model.py)

</details>



Tunix implements several modern large language model architectures as JAX/NNX modules, optimized for TPU training and inference. This page provides a high-level overview of the supported model families, their components, and their integration into Tunix's training and generation systems. 

As a parent page, this document outlines the common architectural patterns and defers deep technical details to the following child pages:
- [Shared Components and Design Patterns](#2.1) — Document common building blocks across model families including attention mechanisms, feed-forward networks, normalization layers, KV cache utilities, and architectural patterns
- [Qwen Models (Qwen2 and Qwen3)](#2.2) — Detailed documentation of Qwen2 and Qwen3 model implementations, including MoE support and backend key mappings
- [Gemma Models (Gemma, Gemma2, and Gemma3)](#2.3) — Document Gemma model family implementations, including multimodal Gemma3 with vision encoder integration and embedding merging
- [Gemma4 Multimodal Architecture](#2.3.1) — Document the gemma4 package: model, attention, MoE layers, config, vision and audio encoders, image/audio processors, and safetensors params loading
- [Llama3 Models](#2.4) — Document Llama3 model architecture, params loading, and implementation details
- [Configuration and Sharding Strategies](#2.5) — Explain model configuration dataclasses, sharding specifications, distributed strategies (FSDP, TP), mesh/topology utilities
- [Model Loading and AutoModel System](#2.6) — Document the AutoModel factory, naming/registry conventions, safetensors loader/saver, loading from HuggingFace/Kaggle/GCS, dummy model creation, and LoRA/QLoRA integration

---

## Supported Model Architectures

Tunix supports major LLM families with multiple variants each. All implementations are decoder-only transformers with causal attention, KV caching, and distributed sharding support.

| Model Family | Variants | Implementation | Key Distinguishing Features |
|-------------|----------|---------------|----------------------------|
| **Qwen2** | 0.5B, 1.5B, 3B, 7B | [tunix/models/qwen2/model.py]() | QKV biases, tied embeddings (small models), high RoPE theta |
| **Qwen3** | 0.6B, 1.7B, 4B, 8B, 14B, 30B | [tunix/models/qwen3/model.py]() | Q/K normalization, MoE support (30B: 128 experts, top-8) |
| **Gemma** | 2B, 7B | [tunix/models/gemma/model.py]() | Standard transformer, GELU activation |
| **Gemma2** | 2B, 9B | [tunix/models/gemma/model.py]() | Alternating local/global attention, soft-capping |
| **Gemma3** | 270M, 1B, 4B, 12B, 27B | [tunix/models/gemma3/model.py]() | 5:1 local/global pattern, dual RoPE frequencies |
| **Llama3.2** | 1B, 3B | [tunix/models/llama3/model.py]() | Weight tying, standard architecture |
| **Llama3.1** | 8B, 70B, 405B | [tunix/models/llama3/model.py]() | Separate LM head, SiLU activation |

**Note:** Instruction-tuned (IT) variants share the same architecture as their base counterparts and differ only in checkpoint weights. For deep dives into specific model implementations, refer to [Qwen Models (Qwen2 and Qwen3)](#2.2), [Gemma Models (Gemma, Gemma2, and Gemma3)](#2.3), and [Llama3 Models](#2.4).

Sources: [tunix/models/gemma/model.py:108-210](), [tunix/models/gemma3/model.py:113-287](), [tunix/models/llama3/model.py:98-174](), [tunix/models/qwen2/model.py:104-198](), [tunix/models/qwen3/model.py:105-213]()

---

## Architecture Overview

All Tunix models are implemented as `nnx.Module` classes following a consistent decoder-only transformer pattern. The diagram below bridges natural language model descriptions to concrete code entities in the codebase.

Title: Model to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        TopModels["Top-Level Transformer Models"]
        Layers["Decoder Layers & Blocks"]
        Norms["Normalization Layers"]
        AttentionSys["Attention Mechanisms"]
    end
    
    subgraph "CodeEntitySpace"
        Qwen2["tunix/models/qwen2/model.py:Qwen2"]
        Qwen3["tunix/models/qwen3/model.py:Qwen3"]
        Gemma["tunix/models/gemma/model.py:Gemma"]
        Gemma3["tunix/models/gemma3/model.py:Gemma3"]
        Llama3["tunix/models/llama3/model.py:Llama3"]
        
        DecoderLayer["DecoderLayer / Block"]
        RMSNorm["RMSNorm"]
        Attention["Attention"]
        Embedder["Embedder"]
        MLP["MLP / MoELayer"]
    end
    
    TopModels --> Qwen2
    TopModels --> Qwen3
    TopModels --> Gemma
    TopModels --> Gemma3
    TopModels --> Llama3
    
    Qwen2 --> DecoderLayer
    Qwen3 --> DecoderLayer
    Gemma --> DecoderLayer
    Gemma3 --> DecoderLayer
    Llama3 --> DecoderLayer
    
    DecoderLayer --> Embedder
    DecoderLayer --> RMSNorm
    DecoderLayer --> Attention
    DecoderLayer --> MLP
```
Sources: [tunix/models/qwen2/model.py:609-717](), [tunix/models/qwen3/model.py:662-780](), [tunix/models/gemma/model.py:827-949](), [tunix/models/gemma3/model.py:880-1004](), [tunix/models/llama3/model.py:527-625]()

### Component Composition

```mermaid
graph TB
    subgraph "Component Hierarchy"
        InputTokens["input_tokens [B, L]"] --> EmbedderMod["Embedder.encode()"]
        EmbedderMod --> DecLayer["DecoderLayer / Block"]
        DecLayer --> PreNorm["RMSNorm (pre_attention_norm)"]
        PreNorm --> AttnMod["Attention (q_proj, k_proj, v_proj, o_proj)"]
        AttnMod --> PostNorm["RMSNorm (post_attention_norm)"]
        PostNorm --> FfnNorm["RMSNorm (pre_ffw_norm)"]
        FfnNorm --> MlpMod["MLP / MoELayer"]
        MlpMod --> FinalNormMod["RMSNorm (final_norm)"]
        FinalNormMod --> DecodeMod["Embedder.decode() / lm_head"]
        DecodeMod --> LogitsOut["logits [B, L, V]"]
    end
```
Sources: [tunix/models/qwen2/model.py:609-717](), [tunix/models/qwen3/model.py:662-780](), [tunix/models/gemma/model.py:827-949](), [tunix/models/gemma3/model.py:880-1004](), [tunix/models/llama3/model.py:527-625]()

For detailed component implementations, shared building blocks, and design patterns, see [Shared Components and Design Patterns](#2.1).

---

## Model Interface and Forward Pass

All models implement a uniform call signature for forward execution and cache updating:

```python
def __call__(
    self,
    input_tokens: Array,      # [B, L] - Input token IDs
    positions: Array,          # [B, L] - Absolute positions for RoPE
    cache: Cache | None,       # Optional KV cache for generation
    attention_mask: Array,     # [B, L, L'] - Causal/padding mask
    output_hidden_states: bool = False  # For distillation/RL
) -> tuple[Array, Cache | None]:
    """Returns (logits, new_cache)"""
```

### Cache Management

The KV cache is structured as nested dictionaries per layer to track keys, values, and sequence positions during autoregressive generation:

```python
LayerCache = dict[str, Array]  # {'k': Array, 'v': Array, 'end_index': Array}
Cache = dict[str, LayerCache]  # {'layer_0': LayerCache, ..., 'layer_N': LayerCache}
```

Sources: [tunix/models/gemma/model.py:888-936](), [tunix/models/llama3/model.py:573-616](), [tunix/models/qwen2/model.py:643-695](), [tunix/models/qwen3/model.py:672-715]()

---

## Configuration and Distributed Sharding

All models integrate with JAX's sharding infrastructure via `ShardingConfig` dataclasses [tunix/models/qwen3/model.py:118-159](), [tunix/models/gemma3/model.py:51-90](), [tunix/models/llama3/model.py:48-82](). Tensors are mapped across logical mesh dimensions (such as `'tp'` for tensor parallelism and `'fsdp'` for fully sharded data parallelism).

For comprehensive details on sharding specifications, mesh topologies, and configuration dataclasses, refer to [Configuration and Sharding Strategies](#2.5).

Sources: [tunix/models/gemma/model.py:51-85](), [tunix/models/llama3/model.py:46-78](), [tunix/models/qwen2/model.py:45-83]()

---

## Model Loading and Integration

Models integrate with the `AutoModel` system, checkpoint safetensors loaders, and HuggingFace/Kaggle/GCS integration layers. For details on loading workflows, naming conventions, and parameter initialization, see [Model Loading and AutoModel System](#2.6).

Sources: [tunix/generate/mappings.py:28](), [tunix/models/gemma/model.py:827-848]()

---

