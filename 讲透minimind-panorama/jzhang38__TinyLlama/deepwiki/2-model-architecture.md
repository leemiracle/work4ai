<!-- source: DeepWiki mcp.deepwiki.com · repo jzhang38/TinyLlama · page 2 Model Architecture · fetched 2026-11-26 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lit_gpt/config.py](lit_gpt/config.py)
- [lit_gpt/model.py](lit_gpt/model.py)

</details>



This document describes the technical architecture of the TinyLlama model, including its structure, components, and configuration details. For information about the tokenizer used in TinyLlama, see [Tokenizer](#2.1). For specific configuration options available when using the model, see [Model Configuration](#2.2).

TinyLlama is a 1.1B parameter language model that adopts the same architecture as Llama 2 but at a smaller scale. It maintains the key architectural features of larger Llama models while being compact enough for applications with limited computational resources.

## Overview

TinyLlama follows the standard decoder-only transformer architecture with several optimizations that make it efficient while maintaining strong performance. The model consists of an embedding layer, a stack of transformer blocks, and an output layer (language model head).

```mermaid
graph TD
    subgraph "TinyLlama Model Architecture"
        Input["Input Tokens"] --> Embed["Token Embeddings (wte)"]
        Embed --> Blocks["Transformer Blocks (22 layers)"]
        Blocks --> LN["Final Layer Normalization (ln_f)"]
        LN --> LMHead["Language Model Head (lm_head)"]
        LMHead --> Output["Output Logits"]
    end
```

Sources: [README.md:15-15](), [lit_gpt/model.py:22-114]()

## Key Specifications

TinyLlama has the following key architectural specifications:

| Feature | Value |
|---------|-------|
| Parameters | 1.1B |
| Layers | 22 |
| Attention Heads | 32 |
| Query Groups | 4 |
| Embedding Size | 2048 |
| Intermediate Size (MLP) | 5632 |
| Context Length | 2048 tokens |
| Attention Variant | Grouped Query Attention (GQA) |

Sources: [README.md:69-77](), [lit_gpt/config.py:246-265]()

## Detailed Architecture

The following diagram shows the detailed architecture of TinyLlama, including the internal components of the transformer blocks:

```mermaid
graph TD
    subgraph "TinyLlama Architecture Details"
        Input["Input Tokens"] --> Embed["Token Embeddings (wte)"]
        
        subgraph "Transformer Block x 22"
            Embed --> Norm1["Layer Normalization (norm_1)"]
            Norm1 --> Attn["Attention Layer (attn)"]
            Attn --> Add1["Add & Residual"]
            Add1 --> Norm2["Layer Normalization (norm_2)"]
            Norm2 --> MLP["MLP Layer (mlp)"]
            MLP --> Add2["Add & Residual"]
        end
        
        Add2 --> FinalNorm["Final Layer Normalization (ln_f)"]
        FinalNorm --> LMHead["Language Model Head (lm_head)"]
        LMHead --> Output["Output Logits"]
    end
```

Sources: [lit_gpt/model.py:22-39](), [lit_gpt/model.py:150-183]()

## Core Components

### 1. Token Embeddings

The token embedding layer (`wte`) converts input token IDs into continuous vector representations. For TinyLlama, these embeddings have a dimension of 2048.

```mermaid
graph LR
    subgraph "Token Embedding Layer"
        TokenIDs["Token IDs"] --> Embedding["Embedding Lookup (wte)"]
        Embedding --> EmbeddingVectors["Embedding Vectors (dimension=2048)"]
    end
```

Sources: [lit_gpt/model.py:31-31]()

### 2. Transformer Block

TinyLlama uses 22 transformer blocks, each following a standard structure with attention and MLP sub-layers. Each block implements the following operations:

1. Input normalization using RMSNorm
2. Self-attention computation
3. Residual connection
4. Second normalization
5. MLP computation
6. Second residual connection

```mermaid
graph TD
    subgraph "Transformer Block"
        In["Input"] --> Norm1["RMSNorm (norm_1)"]
        Norm1 --> Attn["Causal Self-Attention (attn)"]
        In --> Add1["Add"]
        Attn --> Add1
        Add1 --> Norm2["RMSNorm (norm_2)"]
        Norm2 --> MLP["LLaMA MLP (SwiGLU)"]
        Add1 --> Add2["Add"]
        MLP --> Add2
        Add2 --> Out["Output"]
    end
```

Sources: [lit_gpt/model.py:150-183]()

### 3. Attention Mechanism

TinyLlama uses Grouped Query Attention (GQA), a more efficient alternative to Multi-Head Attention that reduces memory requirements while maintaining performance. The key difference is that multiple query heads share the same key and value heads.

In TinyLlama:
- There are 32 total attention heads
- These are organized into 4 query groups
- Each query group has 8 query heads sharing the same key and value heads

```mermaid
graph TD
    subgraph "Grouped Query Attention (GQA)"
        Input["Input"] --> QKV["QKV Projection (attn)"]
        QKV --> Split["Split into Q, K, V"]
        
        subgraph "Query Groups (4)"
            Split --> Q["Query Heads (8 per group)"]
            Split --> K["Key Heads (1 per group)"]
            Split --> V["Value Heads (1 per group)"]
        end
        
        Q --> ScaledDotProduct["Scaled Dot-Product Attention"]
        K --> ScaledDotProduct
        V --> ScaledDotProduct
        ScaledDotProduct --> Concat["Concatenate Heads"]
        Concat --> ProjOut["Output Projection (proj)"]
    end
```

Sources: [lit_gpt/model.py:186-266](), [lit_gpt/model.py:210-214](), [lit_gpt/config.py:246-265]()

### 4. Rotary Positional Embeddings (RoPE)

TinyLlama uses Rotary Positional Embeddings (RoPE) to incorporate positional information. This technique applies a rotation to the query and key embeddings based on their positions, enabling better handling of relative positions.

```mermaid
graph LR
    subgraph "Rotary Positional Embeddings"
        Q["Query Vectors"] --> ApplyRoPE["apply_rotary_emb_func"]
        K["Key Vectors"] --> ApplyRoPE
        RotMatrix["Rotation Matrices (cos, sin)"] --> ApplyRoPE
        ApplyRoPE --> QRoped["Position-Encoded Q"]
        ApplyRoPE --> KRoped["Position-Encoded K"]
    end
```

Sources: [lit_gpt/model.py:230-235](), [lit_gpt/model.py:321-347]()

### 5. MLP Block

TinyLlama uses the LLaMA MLP architecture with SwiGLU activation, which consists of:

1. Two linear projections from input dimension to intermediate dimension
2. SiLU activation on one of the projections
3. Element-wise multiplication of the two projected vectors
4. Final linear projection back to input dimension

The SwiGLU implementation comes from the xformers library for performance optimization.

```mermaid
graph TD
    subgraph "LLaMA MLP with SwiGLU"
        Input["Input (dim=2048)"] --> SwiGLU["SwiGLU (from xformers)"]
        SwiGLU --> Output["Output (dim=2048)"]
    end
```

Sources: [lit_gpt/model.py:306-318](), [lit_gpt/config.py:262-262]()

### 6. Normalization

TinyLlama uses RMSNorm (Root Mean Square Layer Normalization) for all normalization layers. This is a simplified variant of Layer Normalization that only uses root mean square statistics, making it more efficient.

```mermaid
graph LR
    subgraph "RMSNorm"
        Input["Input"] --> RMS["Calculate RMS"]
        Input --> Scale["Scale by RMS⁻¹"]
        RMS --> Scale
        Scale --> Gamma["Multiply by Gamma Parameters"]
        Gamma --> Output["Normalized Output"]
    end
```

Sources: [lit_gpt/config.py:261-261]()

### 7. Language Model Head

The final layer of TinyLlama is the language model head, which projects the model's hidden states to logits over the vocabulary. It consists of a linear layer without bias.

```mermaid
graph LR
    subgraph "Language Model Head"
        Hidden["Hidden States (dim=2048)"] --> Linear["Linear Projection (lm_head)"]
        Linear --> Logits["Logits (dim=padded_vocab_size)"]
    end
```

Sources: [lit_gpt/model.py:28-28](), [lit_gpt/model.py:112-112]()

## Model Implementation Details

The TinyLlama model is implemented in the `GPT` class in [lit_gpt/model.py](), which consists of:

1. `transformer.wte`: Token embedding layer
2. `transformer.h`: List of transformer blocks
3. `transformer.ln_f`: Final layer normalization
4. `lm_head`: Output projection to vocabulary

Each transformer block (`Block` class) contains:
- `norm_1`: First normalization layer
- `attn`: Attention layer
- `norm_2`: Second normalization layer
- `mlp`: MLP layer

The attention mechanism is implemented in the `CausalSelfAttention` class, which:
- Projects input to query, key, and value
- Applies rotary positional embeddings
- Computes attention scores
- Projects outputs back to hidden dimension

For inference, the model supports key-value caching to avoid redundant computation across generation steps.

Sources: [lit_gpt/model.py:22-114](), [lit_gpt/model.py:150-183](), [lit_gpt/model.py:186-291]()

## Configuration

TinyLlama's configuration is defined in the `Config` class from [lit_gpt/config.py]() with the specific settings for the 1.1B model defined on lines 246-265. The model uses the following key configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `block_size` | 2048 | Maximum context length |
| `vocab_size` | 32000 | Vocabulary size |
| `n_layer` | 22 | Number of transformer layers |
| `n_head` | 32 | Number of attention heads |
| `n_embd` | 2048 | Embedding dimension |
| `rotary_percentage` | 1.0 | Fraction of head dimension for RoPE |
| `parallel_residual` | False | Whether to use parallel residual connections |
| `bias` | False | Whether to use bias in linear layers |
| `_norm_class` | "FusedRMSNorm" | Normalization type |
| `_mlp_class` | "LLaMAMLP" | MLP architecture |
| `intermediate_size` | 5632 | Intermediate dimension in MLP |
| `n_query_groups` | 4 | Number of query groups for GQA |

Sources: [lit_gpt/config.py:246-265]()

## Performance Optimizations

TinyLlama incorporates several performance optimizations:

1. **Flash Attention 2**: Efficient attention implementation for faster training and inference
2. **Fused LayerNorm**: Optimized normalization computation
3. **Fused SwiGLU**: Faster MLP computation from xformers
4. **Fused Rotary Positional Embedding**: Optimized RoPE implementation
5. **Grouped Query Attention**: Memory-efficient attention variant

These optimizations contribute to TinyLlama's efficiency, allowing it to achieve high throughput during both training and inference.

Sources: [README.md:90-100]()

## Model Size and Efficiency

At 1.1B parameters, TinyLlama is significantly smaller than most modern language models while maintaining strong capabilities. This makes it suitable for:

1. Speculative decoding to accelerate larger models
2. Edge deployment with limited resources
3. Real-time applications requiring low latency

The model can be efficiently quantized to further reduce its memory footprint, with the 4-bit quantized version requiring only 637MB of storage.

Sources: [README.md:58-63]()

---

