<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/MobileLLM · page 2 System Architecture · fetched 2026-11-26 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/1.5B/config.json](configs/1.5B/config.json)
- [configs/125M/config.json](configs/125M/config.json)

</details>



## Purpose and Scope

This document describes the overall system architecture of MobileLLM, focusing on its structural design decisions and architectural innovations. MobileLLM is designed for efficient language modeling with fewer than one billion parameters while maintaining competitive performance. For details on the training process, see [Training Process](#3), and for evaluation methodologies, see [Evaluation System](#4).

## High-Level Architecture Overview

MobileLLM follows a transformer-based architecture derived from the Llama model family but with specific optimizations for efficiency. The system is designed around a core principle of maximizing performance-per-parameter through thoughtful architectural choices.

```mermaid
graph TD
    subgraph "MobileLLM Architecture"
        input["Input Tokens"] --> embed["Token Embeddings"]
        embed --> pos["Rotary Position Encoding"]
        pos --> transformer["Transformer Stack"]
        transformer --> lmhead["Language Model Head"]
        lmhead --> output["Output Probabilities"]
        
        subgraph "Transformer Layer (x N)"
            direction LR
            in["Layer Input"] --> norm1["RMSNorm"]
            norm1 --> attn["Grouped-Query Attention"]
            attn --> res1["Residual Connection"]
            res1 --> norm2["RMSNorm"]
            norm2 --> ffn["SwiGLU Feed-Forward"]
            ffn --> res2["Residual Connection"]
            res2 --> out["Layer Output"]
        end
    end
```

Sources: [README.md:5-5](), [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

## Key Architectural Innovations

MobileLLM's architecture integrates four key innovations that contribute to its efficiency:

1. **SwiGLU Activation**: Replaces standard activation functions in the feed-forward layers
2. **Deep & Thin Design**: Uses more layers with smaller width compared to standard architectures
3. **Embedding Sharing**: Shares parameters between input and output embeddings
4. **Grouped-Query Attention**: Reduces computation by using fewer key/value heads than query heads

### Architecture Components Relationship

```mermaid
flowchart TD
    subgraph "LlamaForCausalLM"
        direction TB
        tok["Token Input"] --> emb["Shared Embeddings\nvocab_size x hidden_size"]
        emb --> layers["Transformer Layers\nnum_hidden_layers"]
        layers --> norm["RMSNorm\nhidden_size"]
        norm --> out["Output\ntie_word_embeddings"]

        subgraph "Single Transformer Layer"
            direction LR
            in["Input\nhidden_size"] --> ln1["Attention Pre-Norm\nRMSNorm"]
            ln1 --> gqa["Grouped-Query Attention\nnum_attention_heads\nnum_key_value_heads"]
            gqa --> res1["Residual Connection"]
            res1 --> ln2["FFN Pre-Norm\nRMSNorm"]
            ln2 --> ffn["SwiGLU FFN\nintermediate_size"]
            ffn --> res2["Residual Output"]
        end
    end
```

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

### Deep & Thin Architecture

MobileLLM employs a "deep and thin" architecture strategy with more layers but smaller hidden dimensions compared to other models of similar parameter counts:

| Model | Hidden Size | Intermediate Size | Num Layers | Attention Heads | KV Heads |
|-------|-------------|-------------------|------------|-----------------|----------|
| MobileLLM-125M | 576 | 1536 | 30 | 9 | 3 |
| MobileLLM-1.5B | 1600 | 4352 | 54 | 25 | 5 |

This approach allows the model to maintain high representational capacity while reducing the total parameter count.

Sources: [configs/125M/config.json:9-16](), [configs/1.5B/config.json:9-16]()

### Grouped-Query Attention Mechanism

```mermaid
graph TD
    subgraph "Standard Self-Attention"
        direction LR
        input1["Input"] --> qkv1["Query/Key/Value Projections"]
        qkv1 --> heads1["N Attention Heads"]
        heads1 --> attn1["Attention Matrix"]
        attn1 --> out1["Output Projection"]
    end
    
    subgraph "Grouped-Query Attention"
        direction LR
        input2["Input"] --> q2["Query Projection\nnum_attention_heads"]
        input2 --> kv2["Key/Value Projections\nnum_key_value_heads"]
        q2 --> remap["Head Remapping/Grouping"]
        kv2 --> remap
        remap --> attn2["Attention Matrix"]
        attn2 --> out2["Output Projection"]
    end
```

Grouped-Query Attention (GQA) reduces computational costs by using fewer key/value heads than query heads. For example, in MobileLLM-125M, there are 9 query heads but only 3 key/value heads. This means each key/value head is shared across multiple query heads, reducing memory requirements and computational complexity while maintaining most of the modeling capacity.

Sources: [configs/125M/config.json:14-16](), [configs/1.5B/config.json:14-16](), [README.md:5-5]()

## SwiGLU Activation

MobileLLM uses SwiGLU activation functions in the feed-forward networks. This is represented in the configuration as `"hidden_act": "silu"`. The SwiGLU activation provides better gradient flow and performance compared to traditional activation functions like ReLU or GELU, contributing to the model's efficiency.

The feed-forward network in each transformer layer uses:
- Input dimension: `hidden_size` (e.g., 576 for 125M model)
- Intermediate dimension: `intermediate_size` (e.g., 1536 for 125M model)
- Activation function: SwiGLU (silu)

Sources: [configs/125M/config.json:8-10](), [configs/1.5B/config.json:8-10]()

## Embedding Sharing

MobileLLM implements embedding sharing as indicated by the `tie_word_embeddings` configuration parameter. While this is set to `false` in the raw configuration, the model structure is designed to share parameters between the input embeddings and output language model head, which reduces the overall parameter count.

Sources: [configs/125M/config.json:21-21](), [configs/1.5B/config.json:21-21](), [README.md:5-5]()

## Architecture Scaling

MobileLLM's architecture is designed to scale efficiently across different model sizes (125M to 1.5B parameters). The scaling follows specific patterns to maintain performance efficiency:

```mermaid
graph LR
    subgraph "Model Size Scaling"
        direction TB
        size125["125M\nhidden_size: 576\nlayers: 30\nheads: 9\nkv_heads: 3"] --> 
        size350["350M\nScaled Up"] --> 
        size600["600M\nScaled Up"] --> 
        size1B["1B\nScaled Up"] --> 
        size15B["1.5B\nhidden_size: 1600\nlayers: 54\nheads: 25\nkv_heads: 5"]
    end
```

As model size increases:
1. Hidden dimension increases (from 576 to 1600)
2. Number of layers increases (from 30 to 54)
3. Number of attention heads increases (from 9 to 25)
4. Number of key/value heads increases at a slower rate (from 3 to 5)

This careful scaling approach ensures that larger models maintain the efficiency benefits of the core architectural innovations.

Sources: [configs/125M/config.json:9-16](), [configs/1.5B/config.json:9-16](), [README.md:60-62]()

## Performance Characteristics

The architectural choices in MobileLLM result in significant performance improvements over comparable models of the same size. According to the evaluation results, MobileLLM models consistently outperform prior state-of-the-art models across zero-shot common sense reasoning tasks.

| Model Size | Training Time (32 A100s) | Zero-Shot Performance |
|------------|--------------------------|------------------------|
| 125M       | ~3 days                  | 46.3%                  |
| 350M       | ~6 days                  | 51.3%                  |
| 600M       | ~8 days                  | 54.3%                  |
| 1B         | ~12 days                 | 57.3%                  |
| 1.5B       | ~18 days                 | 59.4%                  |

This demonstrates that the architectural innovations in MobileLLM effectively enable building high-performance language models in the sub-billion parameter range.

Sources: [README.md:60-118]()

## Comparison with Other Architectures

MobileLLM's unique combination of architectural features distinguishes it from other small language models:

```mermaid
graph TD
    subgraph "Architecture Comparison"
        direction LR
        mobile["MobileLLM\nDeep & Thin\nSwiGLU\nEmbedding Sharing\nGQA"]
        opt["OPT\nStandard Width/Depth\nReLU\nNo Sharing\nFull Attention"]
        pythia["Pythia\nStandard Width/Depth\nGELU\nNo Sharing\nFull Attention"]
        
        mobile --- opt
        mobile --- pythia
    end
```

For models of equivalent size (e.g., 125M parameters), MobileLLM achieves higher performance by strategically allocating parameters to depth rather than width and using more efficient attention and activation mechanisms.

Sources: [README.md:5-5](), [README.md:67-118]()

## Model Configuration System

The model architecture is defined through configuration files in the `configs/` directory. Each model size has its own configuration with parameters that define:

1. Model dimensions (hidden size, intermediate size)
2. Depth (number of layers)
3. Attention structure (total heads and key/value heads)
4. Activation functions
5. Other model behavior parameters

For more details on the configuration system, see [Configuration System](#5).

Sources: [configs/125M/config.json:1-26](), [configs/1.5B/config.json:1-26]()

---

