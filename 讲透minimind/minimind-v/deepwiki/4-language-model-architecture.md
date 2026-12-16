<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 4 Language Model Architecture · fetched 2026-11-26 -->

# Language Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_minimind.py](model/model_minimind.py)
- [model/tokenizer.json](model/tokenizer.json)
- [model/tokenizer_config.json](model/tokenizer_config.json)

</details>



This page details the architecture of the MiniMind language model, which serves as the foundation for the MiniMind-V visual language model. It covers the transformer-based design, attention mechanisms, feed-forward networks (including Mixture of Experts), and text generation capabilities. For information about how this language model integrates with visual components, see [Core Components](#2.1).

## 1. Overview

The MiniMind LLM is a transformer-based causal language model following a decoder-only architecture. It is defined in `model/model_minimind.py` and implements several optimizations for efficiency, such as RMSNorm, RoPE, and optional Mixture of Experts (MoE).

```mermaid
flowchart TD
    subgraph "MiniMind Architecture [MiniMindModel]"
        input["Input Tokens"] --> embed["tok_embeddings [nn.Embedding]"]
        embed --> blocks["layers [nn.ModuleList of MiniMindBlock]"]
        blocks --> norm["norm [RMSNorm]"]
        norm --> output["output [nn.Linear]"]
        output --> logits["Vocabulary Logits"]
    end
    
    subgraph "Block Structure [MiniMindBlock]"
        in["Input"] --> attn_norm["attention_norm [RMSNorm]"]
        attn_norm --> attn["attention [Attention]"]
        attn --> add1["Residual Add"]
        in --> add1
        add1 --> ffn_norm["ffn_norm [RMSNorm]"]
        ffn_norm --> ffn["feed_forward [FeedForward/MoE]"]
        ffn --> add2["Residual Add"]
        add1 --> add2
        add2 --> out["Output"]
    end
    
    blocks -.-> in
    out -.-> blocks
```

Sources: [model/model_minimind.py:165-190](), [model/model_minimind.py:192-230]()

## 2. Core Components

### 2.1 MiniMindModel Class

The base implementation is the `MiniMindModel` class. It manages the lifecycle of the transformer blocks and the embedding layers. It uses `MiniMindConfig` for parameterization, including `hidden_size`, `num_hidden_layers`, and `vocab_size`.

```mermaid
classDiagram
    class MiniMindModel {
        +tok_embeddings: nn.Embedding
        +layers: nn.ModuleList
        +norm: RMSNorm
        +output: nn.Linear
        +forward(input_ids, labels)
    }
    
    class MiniMindBlock {
        +attention_norm: RMSNorm
        +attention: Attention
        +ffn_norm: RMSNorm
        +feed_forward: FeedForward | MoE
    }
    
    MiniMindModel --> MiniMindBlock : contains layers
```

Sources: [model/model_minimind.py:192-230](), [model/model_minimind.py:10-46]()

### 2.2 Embedding and Weight Tying

The model uses `tok_embeddings` to map token IDs to vectors. By default, `tie_word_embeddings` is set to `True` in `MiniMindConfig`, which allows the input embeddings and output linear layer to share weights, significantly reducing parameter count.

```python
# Weight tying logic in MiniMindModel.__init__
self.tok_embeddings = nn.Embedding(config.vocab_size, config.hidden_size)
self.output = nn.Linear(config.hidden_size, config.vocab_size, bias=False)
if config.tie_word_embeddings:
    self.output.weight = self.tok_embeddings.weight
```

Sources: [model/model_minimind.py:30-30](), [model/model_minimind.py:200-204]()

### 2.3 Attention Mechanisms

The `Attention` class implements Multi-Head Attention (MHA) and Grouped-Query Attention (GQA) based on the ratio between `num_attention_heads` and `num_key_value_heads`. It incorporates Rotary Positional Embeddings (RoPE) and supports Flash Attention for optimized computation.

For a deep dive into RoPE scaling (including YaRN) and Flash Attention integration, see [Attention Mechanisms](#4.1).

Sources: [model/model_minimind.py:91-140](), [model/model_minimind.py:62-78]()

### 2.4 Feed-Forward and MoE

MiniMind supports two types of Feed-Forward Networks (FFN):
1. **Standard FFN**: A `FeedForward` class implementing SwiGLU activation (`SiLU` * `Linear`).
2. **Mixture of Experts (MoE)**: A `MoE` class that routes tokens to a subset of specialized expert layers.

The choice is controlled by the `use_moe` flag in the configuration. For details on routing logic and expert implementation, see [Mixture of Experts](#4.2).

Sources: [model/model_minimind.py:143-152](), [model/model_minimind.py:233-286]()

## 3. Token Processing and Generation

The model handles sequences by processing `input_ids` through successive transformer blocks. During inference, it utilizes Key-Value (KV) caching to avoid redundant computations of previous tokens.

### 3.1 Generation Capabilities

The model provides text generation via `GenerationMixin`. It supports:
- **Streaming**: Incremental token output.
- **Sampling**: Temperature, Top-P, and Top-K techniques.
- **Penalties**: Mechanisms to prevent repetitive text.

For the implementation details of the generation loop and sampling strategies, see [Generation Capabilities](#4.3).

Sources: [model/model_minimind.py:4-5](), [model/model_minimind.py:220-225]()

## 4. Configuration Parameters

The architecture is defined by `MiniMindConfig`. Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hidden_size` | Dimension of the hidden states | 768 |
| `num_hidden_layers` | Number of transformer blocks | 8 |
| `num_attention_heads` | Number of query heads | 8 |
| `num_key_value_heads` | Number of KV heads (GQA) | 4 |
| `use_moe` | Enable Mixture of Experts | False |
| `vocab_size` | Size of the vocabulary | 6400 |
| `flash_attn` | Use Flash Attention optimization | True |

Sources: [model/model_minimind.py:10-46]()

## 5. Vocabulary and Special Tokens

The model uses a vocabulary of 6400 tokens, including special tokens for multimodal processing and chat templates.

| Token ID | Content | Purpose |
|----------|---------|---------|
| 0 | `<|endoftext|>` | End of sequence |
| 1 | `<|im_start|>` | Start of message (ChatML) |
| 2 | `<|im_end|>` | End of message (ChatML) |
| 9 | `<|vision_start|>` | Start of image tokens |
| 10 | `<|vision_end|>` | End of image tokens |
| 12 | `<|image_pad|>` | Padding for image embeddings |

Sources: [model/tokenizer_config.json:5-109](), [model/tokenizer.json:5-122]()

---

