<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/LLM-structure-moe.jpg](images/LLM-structure-moe.jpg)
- [model/model_minimind.py](model/model_minimind.py)

</details>



## Purpose and Scope

This document provides a comprehensive high-level overview of MiniMind's transformer-based neural network architecture. It covers the core components, configuration parameters, and implementation differences across its Dense and Mixture of Experts (MoE) variants. MiniMind's architecture is fully aligned with the **Qwen3** and **Qwen3-MoE** design ecosystem.

- For details on fundamental building blocks, see [Core Components](#2.1).
- For configuration parameters, see [Configuration System](#2.2).
- For model variants and design philosophy, see [Model Variants](#2.3).
- For the sparse MoE implementation, see [Mixture of Experts (MoE)](#2.4).
- For positional encoding and context extension, see [RoPE and Context Extension](#2.5).

Sources: [model/model_minimind.py:10-293]()

---

## Architecture Overview

MiniMind implements a **decoder-only transformer architecture** utilizing modern LLM design patterns. The codebase uses a clean hierarchy of classes: `MiniMindForCausalLM` as the high-level wrapper, `MiniMindModel` as the transformer backbone, and `MiniMindBlock` as the repeating transformer layer.

### System Hierarchy and Code Entities

The diagram below associates logical system components with their corresponding code entities and file locations in the codebase.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Input[""Token IDs [batch, seq_len]""]
        Output[""Next Token Logits [batch, seq_len, vocab_size]""]
    end

    subgraph "CodeEntitySpace"
        subgraph "TopLevelWrapper"
            LMHead[""MiniMindForCausalLM (model/model_minimind.py)""]
            TiedWeights[""Weight Tying: embed_tokens = lm_head""]
        end

        subgraph "TransformerBackbone"
            Backbone[""MiniMindModel (model/model_minimind.py)""]
            Embed[""embed_tokens: Embedding""]
            Blocks[""layers: ModuleList[MiniMindBlock]""]
            FinalNorm[""norm: RMSNorm""]
        end

        subgraph "TransformerLayer"
            Block[""MiniMindBlock (model/model_minimind.py)""]
            Attn[""self_attn: Attention""]
            FFN[""mlp: FeedForward | MOEFeedForward""]
            PreNorm[""input_layernorm: RMSNorm""]
            PostNorm[""post_attention_layernorm: RMSNorm""]
        end
    end

    Input --> LMHead
    LMHead --> Backbone
    Backbone --> Embed
    Embed --> Blocks
    Blocks -. "n_layers" .-> Block
    Block --> PreNorm
    PreNorm --> Attn
    Attn --> PostNorm
    PostNorm --> FFN
    Blocks --> FinalNorm
    FinalNorm --> LMHead
    LMHead --> Output

    TiedWeights -. "references" .-> Embed
    TiedWeights -. "references" .-> LMHead
```
Sources: [model/model_minimind.py:90-293]()

### Key Architectural Decisions

MiniMind mirrors `Qwen3` design patterns to maximize performance on lightweight hardware:

| Feature | Implementation | Code Entity | Benefit |
|---------|----------------|-------------|---------|
| **Normalization** | RMSNorm | `RMSNorm` [model/model_minimind.py:49-59]() | Eliminates mean-centering overhead for faster training. |
| **Activation** | SwiGLU | `FeedForward` [model/model_minimind.py:219-232]() | Enhances representation capacity via gated nonlinearities. |
| **Positioning** | RoPE + YaRN | `apply_rotary_pos_emb` [model/model_minimind.py:79-83]() | Provides relative positional encoding with long-context scaling. |
| **Attention** | GQA | `Attention` [model/model_minimind.py:90-147]() | Grouped Query Attention reduces memory footprint of KV cache. |
| **MoE Design** | Dense-aligned | `MOEFeedForward` [model/model_minimind.py:291-293]() | Streamlines sparse routing without shared experts. |

Sources: [model/model_minimind.py:49-147](), [model/model_minimind.py:219-293]()

---

## Configuration System

The `MiniMindConfig` class manages all architectural hyperparameters and inherits from `transformers.PretrainedConfig` for native compatibility with the HuggingFace ecosystem.

### Configuration Structure

The configuration dictates whether the model initializes as a standard Dense transformer or a sparse Mixture of Experts model via the `use_moe` flag.

```mermaid
graph LR
    subgraph "ConfigSpace"
        Core[""Core Architecture: hidden_size, num_hidden_layers, vocab_size""]
        Attn[""Attention Logic: num_attention_heads, num_key_value_heads, flash_attn""]
        MoE[""MoE Settings: use_moe, num_experts, num_experts_per_tok""]
        Context[""Context & RoPE: max_position_embeddings, rope_theta, inference_rope_scaling""]
    end

    Core --> Attn
    Attn --> MoE
    MoE --> Context
```
Sources: [model/model_minimind.py:10-46]()

For details on customizing these parameters, see [Configuration System](#2.2).

---

## Model Variants

MiniMind supports two core variants optimized for resource-constrained training and evaluation:

| Variant | Parameters | d_model | n_layers | MoE Config | Target Ecosystem |
|---------|------------|---------|----------|------------|------------------|
| **MiniMind-3** | ~64M | 768 | 8 | N/A (Dense) | Qwen3 Dense |
| **MiniMind-3-MoE** | ~198M (Total) / ~64M (Active) | 768 | 8 | 4 Experts, Top-1 | Qwen3-MoE |

### Design Philosophy
MiniMind adopts a "Narrow-Tall" paradigm, favoring model depth and efficient parameter distribution over raw width. The `minimind-3-moe` variant uses **Top-1 routing** across 4 experts, keeping the active parameters per token identical to the Dense counterpart while boosting total capacity.

For a detailed comparative analysis, see [Model Variants](#2.3).

Sources: [model/model_minimind.py:10-46]()

---

## Core Components

The foundational building blocks include:
- **RMSNorm**: Applied prior to attention and feed-forward blocks [model/model_minimind.py:49-59]().
- **Grouped Query Attention (GQA)**: Configures `num_key_value_heads` lower than `num_attention_heads` to reduce KV memory overhead [model/model_minimind.py:90-107]().
- **SwiGLU**: Realized through `gate_proj`, `up_proj`, and `down_proj` layers [model/model_minimind.py:219-232]().
- **Residual Blocks**: Encapsulated within `MiniMindBlock` to facilitate deep gradient propagation [model/model_minimind.py:293]().

For detailed implementations, see [Core Components](#2.1).

Sources: [model/model_minimind.py:49-293]()

---

## Mixture of Experts (MoE)

MiniMind's MoE routing strategy aligns directly with **Qwen3-MoE**:
- **Sparse Routing**: Employs `MoEGate` to compute routing weights [model/model_minimind.py:235-288]().
- **Top-1 Selection**: Routes each token to the single highest-scoring expert (`num_experts_per_tok=1`) [model/model_minimind.py:41]().
- **No Shared Experts**: Omits shared expert layers to keep routing logic clean and memory-efficient.
- **Auxiliary Loss**: Computes load-balancing loss (`router_aux_loss_coef`) to prevent expert collapse [model/model_minimind.py:269-286]().

For deep dives into routing mechanics, see [Mixture of Experts (MoE)](#2.4).

Sources: [model/model_minimind.py:40-46](), [model/model_minimind.py:235-293]()

---

## RoPE and Context Extension

Positional information is injected via Rotary Position Embeddings:
- **Frequency Precomputation**: Frequencies are calculated via `precompute_freqs_cis` [model/model_minimind.py:61-77]().
- **YaRN Scaling**: Supports long-context extrapolation up to 32,768 tokens via YaRN interpolation parameters [model/model_minimind.py:63-72]().
- **Inference Scaling**: Toggleable through the `inference_rope_scaling` configuration flag [model/model_minimind.py:30-38]().

For mathematical derivations and scaling logic, see [RoPE and Context Extension](#2.5).

Sources: [model/model_minimind.py:27-83]()

---

