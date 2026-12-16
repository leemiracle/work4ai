<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/StableLM · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/stablelm-2-12b.yml](configs/stablelm-2-12b.yml)
- [configs/stablelm-2-1_6b.yml](configs/stablelm-2-1_6b.yml)

</details>



This document provides a technical overview of the architecture used in StableLM models. It covers the core architectural components, design choices, and variants across the model family. For information about training processes and data, see [Training Process](#3).

## Core Architecture Overview

StableLM models follow a decoder-only transformer architecture, similar to models like LLaMA and GPT, but with specific architectural modifications. These models process text through a series of transformer layers, using self-attention mechanisms to capture relationships between tokens in the input sequence.

```mermaid
flowchart TB
    subgraph "StableLM Model Architecture"
        direction TB
        Input["Input Tokens"]
        Embed["Token Embeddings"]
        
        subgraph TransformerBlock["Transformer Block × N"]
            direction TB
            PreNorm1["Pre-Normalization"]
            Attention["Self-Attention"]
            PostAttention["Residual Connection"]
            PreNorm2["Pre-Normalization"]
            MLP["MLP Block"]
            PostMLP["Residual Connection"]
        end
        
        Output["Output Logits"]
        UnembeddingLayer["Linear Layer (Unembedding)"]
        
        Input --> Embed
        Embed --> TransformerBlock
        TransformerBlock --> UnembeddingLayer
        UnembeddingLayer --> Output
        
        %% Inside the transformer block
        PreNorm1 --> Attention
        Attention --> PostAttention
        PostAttention --> PreNorm2
        PreNorm2 --> MLP
        MLP --> PostMLP
    end
    
    PositionalEncodings["Rotary Positional\nEncodings (RoPE)"] -.-> Attention
```

Sources: [README.md:40-50](), [configs/stablelm-2-1_6b.yml:6-22](), [configs/stablelm-2-12b.yml:6-28]()

## Model Variants and Parameters

StableLM comes in several variants with different parameter counts and architectural configurations. The following table compares key parameters across model variants:

| Model | Parameters | Layers | Hidden Size | Heads | Sequence Length | Attention Type |
|-------|------------|--------|------------|-------|----------------|---------------|
| StableLM-3B-4E1T | 2.80B | 32 | 2560 | 32 | 4096 | Standard multihead |
| StableLM-Alpha-3B (v1/v2) | 2.80B | 32 | 2560 | 32 | 4096 | Standard multihead |
| StableLM-Alpha-7B (v1/v2) | 6.89B | Varies | Varies | Varies | 4096 | Standard multihead |
| StableLM-2-1.6B | 1.6B | 24 | 2048 | 32 | 4096 | Standard multihead |
| StableLM-2-12B | ~12B | 40 | 5120 | 32 (8 KV heads) | 4096 | Grouped query attention |

```mermaid
graph TD
    subgraph "StableLM Family Architecture Variants"
        direction TB
        
        Standard["Standard Attention\nModels"]
        GQA["Grouped Query\nAttention Models"]
        
        Standard --> SLM3B["StableLM-3B-4E1T\n32 layers, 2560 hidden size"]
        Standard --> SLMAlpha3B["StableLM-Alpha-3B\n32 layers, 2560 hidden size"]
        Standard --> SLMAlpha7B["StableLM-Alpha-7B"]
        Standard --> SLM2_1_6B["StableLM-2-1.6B\n24 layers, 2048 hidden size"]
        
        GQA --> SLM2_12B["StableLM-2-12B\n40 layers, 5120 hidden size\n8 KV heads"]
    end
```

Sources: [README.md:36-50](), [README.md:95-100](), [configs/stablelm-2-1_6b.yml:6-22](), [configs/stablelm-2-12b.yml:6-28]()

## Attention Mechanism

StableLM models implement different attention mechanisms depending on the variant. The base models use standard multi-head attention, while StableLM-2-12B implements grouped query attention for higher efficiency.

```mermaid
flowchart LR
    subgraph "Self-Attention Mechanisms in StableLM"
        direction TB
        
        subgraph "Standard Multi-Head Attention"
            direction TB
            Input1["Input"]
            QKV1["Q, K, V Linear Projections"]
            Heads1["32 Attention Heads"]
            Output1["Output"]
            
            Input1 --> QKV1
            QKV1 --> Heads1
            Heads1 --> Output1
        end
        
        subgraph "Grouped Query Attention (GQA)"
            direction TB
            Input2["Input"]
            QKV2["Q, K, V Linear Projections"]
            Heads2["32 Query Heads"]
            KVHeads["8 Key-Value Heads"]
            Output2["Output"]
            
            Input2 --> QKV2
            QKV2 --> Heads2
            QKV2 --> KVHeads
            Heads2 --> Output2
            KVHeads --> Output2
        end
    end
```

Key attention features:
- Standard multi-head attention in most models
- Grouped query attention in StableLM-2-12B (32 query heads sharing 8 key-value heads)
- Flash attention implementation for computational efficiency
- Optional QK normalization in some variants (StableLM-2-12B)
- No bias terms in attention linear layers (`use_bias_in_attn_linear: false`)

Sources: [configs/stablelm-2-1_6b.yml:14-18, 33-35, 41-45](), [configs/stablelm-2-12b.yml:14-20, 36-38, 42-45]()

## Position Embeddings

All StableLM models use Rotary Position Embeddings (RoPE) instead of absolute or learned position embeddings. This implementation allows the model to better generalize to unseen sequence lengths.

```mermaid
flowchart TB
    subgraph "Rotary Position Embeddings in StableLM"
        direction TB
        
        Input["Query/Key Vectors"]
        
        subgraph "RoPE Application"
            direction TB
            Split["Split into Head Dimensions"]
            Apply["Apply RoPE to first 25% of dimensions"]
            Recombine["Recombine Dimensions"]
        end
        
        Output["Position-Encoded Vectors"]
        
        Input --> Split
        Split --> Apply
        Apply --> Recombine
        Recombine --> Output
    end
```

Key RoPE characteristics:
- Applied to the first 25% of head dimensions (`rotary_pct: 0.25`)
- Not interleaved (GPT-NeoX style implementation)
- Base frequency of 10,000 for StableLM-2-12B (configurable in some models)
- Enables better handling of variable sequence lengths
- Helps with context length extension

Sources: [README.md:48](), [configs/stablelm-2-1_6b.yml:16-18](), [configs/stablelm-2-12b.yml:18-21]()

## MLP and Activation Functions

The feed-forward network in StableLM models uses a gated MLP architecture with SiLU (Swish) activation functions. The v2 models incorporate SwiGLU activations for improved performance.

```mermaid
flowchart LR
    subgraph "MLP Block in StableLM"
        direction TB
        
        Input["Layer Input"]
        
        subgraph "Gated MLP"
            direction TB
            Split["Split into Gate and Value Paths"]
            
            subgraph "Gate Path"
                Gate["Linear Projection"]
                Activate1["SiLU Activation"]
            end
            
            subgraph "Value Path"
                Value["Linear Projection"]
            end
            
            Multiply["Element-wise Multiplication"]
            Project["Output Projection"]
        end
        
        Output["Layer Output"]
        
        Input --> Split
        Split --> Gate
        Split --> Value
        Gate --> Activate1
        Activate1 --> Multiply
        Value --> Multiply
        Multiply --> Project
        Project --> Output
    end
```

MLP features:
- Gated MLP architecture (`mlp_type: "gated"`)
- SiLU activation function (`activation: "silu"`)
- SwiGLU in Alpha v2 models
- Dimensions multiple of 256 for efficiency (`mlp_multiple_of: 256`)
- No bias terms in MLP layers (`use_bias_in_mlp: false`)

Sources: [README.md:95-96](), [configs/stablelm-2-1_6b.yml:19-24, 35](), [configs/stablelm-2-12b.yml:22-27, 38]()

## Normalization Layers

StableLM models use different normalization approaches:

- StableLM-3B-4E1T uses LayerNorm with learned bias terms
- Later models use LayerNorm without bias terms
- Pre-normalization architecture (norm before attention and MLP)
- StableLM-2-12B includes QK normalization for attention stability

```mermaid
flowchart TB
    subgraph "Normalization in StableLM"
        direction TB
        
        subgraph "LayerNorm with Bias (3B-4E1T)"
            LNB["x → (x - mean(x)) / sqrt(var(x) + ε) * γ + β"]
        end
        
        subgraph "LayerNorm without Bias (Later Models)"
            LN["x → (x - mean(x)) / sqrt(var(x) + ε) * γ"]
        end
        
        subgraph "QK Normalization (StableLM-2-12B)"
            QKN["Normalize Query and Key Vectors\nBefore Attention Computation"]
        end
    end
```

Sources: [README.md:49](), [configs/stablelm-2-1_6b.yml:16, 33](), [configs/stablelm-2-12b.yml:16-17, 36-37]()

## Residual Connections

StableLM models employ different residual connection patterns:

- Standard residual connections in most models
- GPT-J style residual connections in StableLM-2-12B

```mermaid
flowchart TB
    subgraph "Residual Connection Patterns"
        direction TB
        
        subgraph "Standard Residual"
            SR_In["x"]
            SR_Block["f(x)"]
            SR_Out["x + f(x)"]
            
            SR_In --> SR_Block
            SR_In --> SR_Out
            SR_Block --> SR_Out
        end
        
        subgraph "GPT-J Style Residual"
            GPT_In["x"]
            GPT_Block["f(x)"]
            GPT_Out["x + f(x)"]
            GPT_Norm["Normalization"]
            
            GPT_In --> GPT_Block
            GPT_In --> GPT_Out
            GPT_Block --> GPT_Norm
            GPT_Norm --> GPT_Out
        end
    end
```

Sources: [configs/stablelm-2-1_6b.yml:23-24](), [configs/stablelm-2-12b.yml:26-27]()

## Weight Initialization

StableLM models use carefully selected initialization methods:

- Normal initialization for most weights (`init_method: "normal"`)
- Scaled normal initialization for output layers (`output_layer_init_method: "scaled_normal"`)
- Standard deviation typically set to 0.01-0.02
- No weight tying between embedding and output layers in most models

Sources: [configs/stablelm-2-1_6b.yml:27-30, 22](), [configs/stablelm-2-12b.yml:30-33, 25]()

## Context Length Extension

A key feature of StableLM models is their ability to handle up to 4096 tokens in context. This is achieved through:

- Rotary position embeddings that generalize better to unseen positions
- Multi-stage training approach for context length extension
- Training first at 2048 context length, then extended to 4096

For more details on context length extension, see the dedicated page: [Context Length Extension](#2.3).

Sources: [README.md:95-107]()

## Tokenization

StableLM models use different tokenizers depending on the variant:

- StableLM-3B-4E1T uses the GPT-NeoX tokenizer
- StableLM-2 models use a Tiktoken tokenizer

The choice of tokenizer affects the model's handling of text and its vocabulary size.

Sources: [README.md:50](), [configs/stablelm-2-1_6b.yml:121-122](), [configs/stablelm-2-12b.yml:128-129]()

## Model Specific Architectures

For detailed architecture information about specific model variants, see these dedicated pages:

- [StableLM-2 Architecture](#2.1) - Details on StableLM-2 1.6B and 12B variants
- [StableLM-Alpha Architecture](#2.2) - Information on StableLM-Alpha base and tuned models

---

