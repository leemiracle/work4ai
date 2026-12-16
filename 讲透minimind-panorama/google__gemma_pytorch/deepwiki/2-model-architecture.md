<!-- source: DeepWiki mcp.deepwiki.com · repo google/gemma_pytorch · page 2 Model Architecture · fetched 2026-11-26 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gemma/config.py](gemma/config.py)
- [gemma/model.py](gemma/model.py)
- [gemma/model_xla.py](gemma/model_xla.py)

</details>



This document provides a technical overview of the Gemma model architecture and its variants. It explains the core components, architectural differences between model generations, and how different model sizes are structured. For information about multimodal capabilities, see [Multimodal Capabilities](#3), and for implementation details of model parallelism, see [Model Parallelism](#2.4).

## High-Level Architecture Overview

Gemma is a decoder-only transformer language model that follows a similar architecture to other modern LLMs. The model processes token IDs through an embedding layer, passes the embeddings through a series of transformer decoder layers, and finally projects the output representations to the vocabulary space for next-token prediction.

```mermaid
flowchart TD
    subgraph "GemmaForCausalLM"
        InputTokens[/"Input Token IDs"/]
        Embedder["Embedder\n(Embedding Layer)"]
        TransformerStack["GemmaModel\n(Stack of Decoder Layers)"]
        Sampler["Sampler\n(Output Distribution)"]
        OutputTokens[/"Output Token IDs"/]
        
        InputTokens --> Embedder
        Embedder --> TransformerStack
        TransformerStack --> Sampler
        Sampler --> OutputTokens
    end
    
    subgraph "Decoder Layer (GEMMA_1)" 
        Self_Attn1["GemmaAttention"]
        MLP1["GemmaMLP"]
        LN1["RMSNorm\n(input_layernorm)"]
        LN2["RMSNorm\n(post_attention_layernorm)"]
        
        LN1 --> Self_Attn1
        Self_Attn1 ---> Add1["+"]
        Add1 --> LN2
        LN2 --> MLP1
        MLP1 ---> Add2["+"]
    end
    
    subgraph "Decoder Layer (GEMMA_2/3)"
        Self_Attn2["GemmaAttention\n(Global or Local)"]
        MLP2["GemmaMLP"]
        LN3["RMSNorm\n(input_layernorm)"]
        LN4["RMSNorm\n(post_attention_layernorm)"]
        LN5["RMSNorm\n(pre_feedforward_layernorm)"]
        LN6["RMSNorm\n(post_feedforward_layernorm)"]
        
        LN3 --> Self_Attn2
        Self_Attn2 --> LN4
        LN4 ----> Add3["+"]
        Add3 --> |"Optional"| LN5
        LN5 ---> MLP2
        MLP2 --> |"Optional"| LN6
        LN6 ----> Add4["+"]
    end
    
    TransformerStack -.-> |"GEMMA_1"| Self_Attn1
    TransformerStack -.-> |"GEMMA_2/3"| Self_Attn2
```

Sources: [gemma/model.py:509-736](), [gemma/model.py:461-506](), [gemma/model.py:342-390](), [gemma/model.py:394-457]()

## Core Components

### Embedding Layer

The embedding layer converts input token IDs to dense vector representations. Gemma normalizes these embeddings by dividing by the square root of the hidden size.

```python
hidden_states = self.embedder(input_token_ids)
normalizer = torch.tensor(self.config.hidden_size**0.5, dtype=hidden_states.dtype)
hidden_states = hidden_states * normalizer
```

Sources: [gemma/model.py:142-163](), [gemma/model.py:593-598]()

### Attention Mechanism

Gemma's attention mechanism follows the standard multi-head attention pattern with several optimizations:

1. **Rotary Position Embeddings (RoPE)**: Applied to queries and keys to encode positional information
2. **KV Caching**: Maintains previously computed key and value tensors to speed up autoregressive generation
3. **Key-Value Grouping**: Supports grouped-query attention where multiple query heads can share a single key-value head
4. **Softcapping**: Optional attention logit clamping through a tanh function to stabilize training

The model supports two types of attention:
- **Global Attention**: Standard attention that attends to all tokens in the context
- **Local Sliding Window Attention**: Attention mechanism that only attends to nearby tokens within a sliding window

```mermaid
flowchart TD
    subgraph "GemmaAttention"
        Input["Hidden States"]
        QKV["QKV Projection"]
        RoPE["Rotary Position Embedding"]
        MatMul["Matrix Multiplication\nQ × K^T"]
        Scale["Scaling × 1/√(head_dim)"]
        Softcap["Optional Softcapping"]
        Softmax["Softmax"]
        AttentionOutput["Attention Output"]
        OutputProj["Output Projection"]
        
        Input --> QKV
        QKV --> Split["Split into Q, K, V"]
        Split --> |"Q"| RoPE
        Split --> |"K"| RoPE
        Split --> |"V"| V["Value Tensor"]
        
        RoPE --> |"Q"| Scale
        RoPE --> |"K"| K["Key Tensor"]
        
        Scale --> MatMul
        K --> MatMul
        
        MatMul --> Mask["Apply attention mask"]
        Mask --> Softcap
        Softcap --> Softmax
        
        Softmax --> WeightedSum["Weighted Sum"]
        V --> WeightedSum
        
        WeightedSum --> AttentionOutput
        AttentionOutput --> OutputProj
    end
    
    subgraph "KV Cache Management"
        KVCache["KV Cache\n(k_cache, v_cache)"]
        KVWrite["Write new KV values"]
        InputPositions["Input positions tensor"]
        
        KVWrite --> KVCache
        InputPositions --> KVWrite
    end
    
    Split -.-> KVWrite
```

Sources: [gemma/model.py:215-338](), [gemma/model.py:103-113](), [gemma/model.py:91-101]()

### Feed-Forward Network (GemmaMLP)

The feed-forward network in Gemma follows the typical structure with SwiGLU activation:

1. Two parallel projections (gate and up)
2. GELU activation on the gate branch
3. Element-wise multiplication with the up branch
4. Projection back to the original dimension

```mermaid
flowchart LR
    Input["Hidden States"]
    
    Input --> GateProj["Gate Projection"]
    Input --> UpProj["Up Projection"]
    
    GateProj --> GELU["GELU Activation"]
    
    GELU --> Multiply["×"]
    UpProj --> Multiply
    
    Multiply --> DownProj["Down Projection"]
    DownProj --> Output["Output"]
```

Sources: [gemma/model.py:193-211]()

### Normalization Layer (RMSNorm)

Gemma uses RMSNorm for layer normalization, which normalizes by the root mean square of the inputs:

```python
def _norm(self, x):
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps)
```

Gemma can optionally add a unit offset to the weight parameter (1 + weight) versus just using the weight directly.

Sources: [gemma/model.py:166-190]()

### Sampling Module

The Sampler module handles the conversion of hidden states to output token probabilities and implements:

1. Projection to vocabulary logits using the embedding matrix (weight tying)
2. Optional temperature scaling
3. Top-p (nucleus) and top-k sampling
4. Multinomial sampling for generating diverse outputs

Sources: [gemma/model.py:28-88]()

## Architecture Variants

Gemma has three primary architecture variants, each with different internal structures and capabilities.

### GEMMA_1 Architecture

The original Gemma architecture follows a standard transformer decoder structure:

1. Pre-norm design with RMSNorm before attention and MLP blocks
2. Residual connections around each block
3. Global attention mechanism only

### GEMMA_2 Architecture

The second generation introduced several architectural changes:

1. Modified residual connections and normalization flow
2. Added additional pre-FFW and post-FFW layer normalizations
3. Introduced local sliding window attention
4. Added attention and logit softcapping
5. Alternating global and local attention layers for different depths

### GEMMA_3 Architecture

The third generation extends GEMMA_2 with:

1. Support for larger context lengths (up to 131,072 tokens)
2. Different rotary embedding wave lengths for local and global attention layers
3. Query-key normalization
4. Enhanced multimodal capabilities with support for vision inputs
5. A specific pattern of attention types through the network

```mermaid
flowchart TD
    subgraph "Comparison of Architecture Variants"
        GEMMA1[/"GEMMA_1 (7B, 2B)"/]
        GEMMA2[/"GEMMA_2 (2B-v2, 9B, 27B)"/]
        GEMMA3[/"GEMMA_3 (1B, 4B, 12B, 27B-v3)"/]
        
        GEMMA1 --> G1_Residual["Residual: Input + Attn\nInput + MLP"]
        GEMMA1 --> G1_Norm["Pre-Norm Only"]
        GEMMA1 --> G1_Attn["Global Attention Only"]
        
        GEMMA2 --> G2_Residual["Residual: Input + (Attn+Norm)\nInput + (MLP+Norm)"]
        GEMMA2 --> G2_Norm["Pre+Post Norm"]
        GEMMA2 --> G2_Attn["Alternating Global and\nLocal Sliding Window"]
        
        GEMMA3 --> G3_Residual["Same as GEMMA_2"]
        GEMMA3 --> G3_Norm["Additional QK Norm"]
        GEMMA3 --> G3_Attn["Pattern: 5× Local + 1× Global"]
        GEMMA3 --> G3_RoPE["Different RoPE Parameters\nfor Global/Local Layers"]
    end
```

Sources: [gemma/config.py:39-42](), [gemma/model.py:470-482](), [gemma/config.py:155-174](), [gemma/config.py:211-240](), [gemma/config.py:277-309]()

## Model Sizes and Configurations

Gemma provides configurations for multiple model sizes across all three architecture variants:

| Architecture | Model Size | Layers | Heads | KV Heads | Hidden Size | Intermediate Size | Attention Types |
|--------------|------------|--------|-------|----------|-------------|-------------------|-----------------|
| GEMMA_1      | 2B         | 18     | 8     | 1        | 2048        | 16384             | Global Only     |
| GEMMA_1      | 7B         | 28     | 16    | 16       | 3072        | 24576             | Global Only     |
| GEMMA_2      | 2B-v2      | 26     | 8     | 4        | 2304        | 9216              | Alternating G/L |
| GEMMA_2      | 9B         | 42     | 16    | 8        | 3584        | 14336             | Alternating G/L |
| GEMMA_2      | 27B        | 46     | 32    | 16       | 4608        | 36864             | Alternating G/L |
| GEMMA_3      | 1B         | 26     | 4     | 1        | 1152        | 6912              | 5L+1G Pattern   |
| GEMMA_3      | 4B         | 34     | 8     | 4        | 2560        | 10240             | 5L+1G Pattern   |
| GEMMA_3      | 12B        | 48     | 16    | 8        | 3840        | 15360             | 5L+1G Pattern   |
| GEMMA_3      | 27B-v3     | 62     | 32    | 16       | 5376        | 21504             | 5L+1G Pattern   |

The "5L+1G Pattern" refers to a repeating pattern of 5 Local Attention layers followed by 1 Global Attention layer.

Sources: [gemma/config.py:104-340]()

## Implementation Details

### Rotary Position Embeddings

Gemma implements Rotary Position Embeddings (RoPE) to encode positional information into the queries and keys:

```python
def precompute_freqs_cis(dim: int, end: int, theta: float = 10000.0):
    """Precomputes the frequency cis."""
    freqs = 1.0 / (theta**(torch.arange(0, dim, 2)[:(dim // 2)].float() / dim))
    t = torch.arange(end, device=freqs.device)
    freqs = torch.outer(t, freqs).float()
    freqs_cis = torch.polar(torch.ones_like(freqs), freqs)  # complex64
    return freqs_cis
```

Gemma 3 uses different RoPE wave lengths for global attention (1,000,000) and local attention (10,000), allowing it to better model both local and global dependencies.

Sources: [gemma/model.py:91-113](), [gemma/config.py:231-234](), [gemma/config.py:298-302]()

### Key-Value Caching

For efficient autoregressive generation, Gemma implements key-value caching:

```python
# Write new kv cache.
k_cache, v_cache = kv_cache
k_cache.index_copy_(1, kv_write_indices, xk)
v_cache.index_copy_(1, kv_write_indices, xv)
```

This allows reusing previously computed key and value tensors during text generation, significantly speeding up inference.

Sources: [gemma/model.py:295-297](), [gemma/model.py:645-652]()

## Model Initialization and Loading

The Gemma implementation supports loading pre-trained weights from either a single checkpoint file or from multiple sharded files:

```mermaid
flowchart TD
    GemmaForCausalLM["GemmaForCausalLM"]
    LoadWeights["load_weights(model_path)"]
    GemmaForCausalLM --> LoadWeights
    
    LoadWeights --> CheckPath{"Check if\nfile or dir"}
    CheckPath --> |"File"| LoadFile["Load .bin file"]
    CheckPath --> |"Directory"| LoadIndex["Load index.json"]
    
    LoadIndex --> IterateShards["Iterate through shard files"]
    IterateShards --> LoadShard["Load each shard"]
    LoadShard --> MergeWeights["Apply weights to model"]
    
    LoadFile --> MergeWeights
```

Sources: [gemma/model.py:737-755]()

## Relationship to XLA Model Implementation

The standard PyTorch implementation (`model.py`) and the XLA-optimized implementation (`model_xla.py`) share the same architectural design but differ in how linear layers and embeddings are implemented to support model parallelism:

```mermaid
graph TD
    subgraph "Standard Implementation (model.py)"
        LinearStd["Linear"]
        EmbeddingStd["Embedding"]
    end
    
    subgraph "XLA Implementation (model_xla.py)"
        LinearCol["ColumnParallelLinear"]
        LinearRow["RowParallelLinear"]
        EmbeddingPar["ParallelEmbedding"]
        
        Comm["Communication Primitives"]
        
        LinearCol --> Comm
        LinearRow --> Comm
        EmbeddingPar --> Comm
    end
    
    GemmaModel["GemmaModel"] -.-> StandardModel["GemmaForCausalLM\n(model.py)"]
    GemmaModel -.-> XLAModel["GemmaForCausalLM\n(model_xla.py)"]
    
    StandardModel --> LinearStd
    StandardModel --> EmbeddingStd
    
    XLAModel --> LinearCol
    XLAModel --> LinearRow
    XLAModel --> EmbeddingPar
```

For more detailed information about the XLA implementation and model parallelism, see [Model Parallelism](#2.4).

Sources: [gemma/model.py:116-163](), [gemma/model_xla.py:28-33](), [gemma/model_xla.py:170-213]()

---

