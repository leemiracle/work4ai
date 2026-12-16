<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama · page 3 Model Architecture · fetched 2026-11-26 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_CARD.md](MODEL_CARD.md)
- [llama/model.py](llama/model.py)

</details>



This page provides a technical overview of the Llama 2 model architecture - a decoder-only transformer architecture optimized for language modeling tasks. We cover the core components, their implementation details, and the relationships between architectural elements and code entities.

For information about how the model generates text, see [Text Generation System](#4). For details about specific components like rotary embeddings, see [Rotary Embeddings](#3.2).

## High-Level Architecture Overview

Llama 2 follows a decoder-only transformer architecture implemented in the `Transformer` class. The model processes token IDs through embeddings, multiple transformer blocks, and an output projection to produce next-token predictions.

```mermaid
graph TD
    Input["Input Tokens\n(int tensor)"] --> |"tok_embeddings"| Embeddings["Token Embeddings\n(dim)"]
    Embeddings --> |"layers[0..n_layers-1]"| Blocks["Transformer Blocks\n(TransformerBlock)"]
    Blocks --> |"norm"| NormOutput["RMSNorm Output\n(dim)"]
    NormOutput --> |"output"| Logits["Output Logits\n(vocab_size)"]
```

Sources: [llama/model.py:413-496]()

## Model Parameters and Configuration

The model is configured through the `ModelArgs` dataclass which defines key parameters such as dimensions and attention heads.

```mermaid
classDiagram
    class ModelArgs {
        +dim: int = 4096
        +n_layers: int = 32
        +n_heads: int = 32
        +n_kv_heads: Optional[int] = None
        +vocab_size: int = -1
        +multiple_of: int = 256
        +ffn_dim_multiplier: Optional[float] = None
        +norm_eps: float = 1e-5
        +max_batch_size: int = 32
        +max_seq_len: int = 2048
    }
```

Llama 2 comes in three main sizes:

| Parameter | 7B | 13B | 70B |
|-----------|-----|-----|-----|
| dim | 4096 | 5120 | 8192 |
| n_layers | 32 | 40 | 80 |
| n_heads | 32 | 40 | 64 |
| n_kv_heads | 32 | 40 | 8 |
| Context Length | 4096 | 4096 | 4096 |

The 70B model uses Grouped-Query Attention (GQA) where `n_kv_heads` is less than `n_heads`, reducing memory and computation requirements.

Sources: [llama/model.py:19-32](), [MODEL_CARD.md:15-21]()

## Code-to-Architecture Mapping

The following diagram shows how the conceptual architecture maps to actual code classes in the repository:

```mermaid
classDiagram
    Transformer *-- TransformerBlock: layers[n_layers]
    Transformer *-- RMSNorm: norm
    Transformer *-- ParallelEmbedding: tok_embeddings
    Transformer *-- ColumnParallelLinear: output

    TransformerBlock *-- Attention: attention
    TransformerBlock *-- FeedForward: feed_forward
    TransformerBlock *-- RMSNorm: attention_norm, ffn_norm

    Attention *-- ColumnParallelLinear: wq, wk, wv
    Attention *-- RowParallelLinear: wo

    FeedForward *-- ColumnParallelLinear: w1, w3
    FeedForward *-- RowParallelLinear: w2

    class Transformer {
        +tok_embeddings: ParallelEmbedding
        +layers: ModuleList[TransformerBlock]
        +norm: RMSNorm
        +output: ColumnParallelLinear
        +freqs_cis: Tensor
        +forward(tokens, start_pos): Tensor
    }
    
    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attention_norm: RMSNorm
        +ffn_norm: RMSNorm
        +forward(x, start_pos, freqs_cis, mask): Tensor
    }
    
    class Attention {
        +wq: ColumnParallelLinear
        +wk: ColumnParallelLinear
        +wv: ColumnParallelLinear
        +wo: RowParallelLinear
        +cache_k: Tensor
        +cache_v: Tensor
        +forward(x, start_pos, freqs_cis, mask): Tensor
    }
    
    class FeedForward {
        +w1: ColumnParallelLinear
        +w2: RowParallelLinear
        +w3: ColumnParallelLinear
        +forward(x): Tensor
    }
    
    class RMSNorm {
        +weight: Parameter
        +eps: float
        +forward(x): Tensor
    }
```

Sources: [llama/model.py:34-496]()

## Transformer Block

The `TransformerBlock` class is the fundamental building block of the model, combining attention and feed-forward mechanisms with residual connections.

```mermaid
graph TD
    Input["Input x"] --> AttentionNorm["attention_norm\n(RMSNorm)"]
    AttentionNorm --> Attention["attention\n(Attention)"]
    Attention --> ResidualAttn["Residual Connection\nx + attention(...)"]
    
    ResidualAttn --> FFNorm["ffn_norm\n(RMSNorm)"]
    FFNorm --> FeedForward["feed_forward\n(FeedForward)"]
    FeedForward --> ResidualFF["Residual Connection\nh + feed_forward(...)"]
    
    ResidualFF --> Output["Output"]
```

The `TransformerBlock.forward` method processes input by:
1. Applying attention normalization
2. Computing attention with positional information
3. Adding the attention output to the input (residual connection)
4. Applying feed-forward normalization
5. Computing feed-forward transformation
6. Adding feed-forward output to the intermediate result (residual connection)

Sources: [llama/model.py:351-410]()

## Attention Mechanism

The `Attention` class implements multi-head attention with support for grouped-query attention and rotary position embeddings.

```mermaid
graph TD
    Input["Input x\n(batch_size, seq_len, dim)"] --> QKVProj["Linear Projections\nwq, wk, wv"]
    QKVProj --> |"Reshape"| HeadsSplit["Query, Key, Value Heads\n(batch_size, seq_len, n_heads, head_dim)"]
    HeadsSplit --> RotaryEmb["apply_rotary_emb\n(Rotary Position Embeddings)"]
    
    RotaryEmb --> |"Cache Keys/Values"| KVCache["Key-Value Cache\ncache_k, cache_v"]
    KVCache --> |"Repeat KV heads if needed"| RepeatKV["repeat_kv\n(Grouped-Query Attention)"]
    
    RepeatKV --> |"Matrix Multiplication"| Scores["Attention Scores"]
    Scores --> |"Scale by 1/sqrt(head_dim)"| ScaledScores["Scaled Scores"]
    ScaledScores --> |"Add Causal Mask"| MaskedScores["Masked Scores"]
    MaskedScores --> |"Softmax"| AttentionWeights["Attention Weights"]
    
    AttentionWeights --> |"Matrix Multiplication with Values"| WeightedValues["Weighted Values"]
    WeightedValues --> |"Reshape"| CombinedHeads["Combined Heads"]
    CombinedHeads --> |"Linear Projection wo"| Output["Output"]
```

Key implementation details:
- Each attention head operates on a slice of the input with dimension `head_dim = dim / n_heads`
- For the 70B model with GQA, `n_kv_heads` (8) is less than `n_heads` (64), requiring key-value repetition
- The `n_rep` parameter determines how many query heads share the same key-value head
- Key-value caching enables efficient autoregressive generation

Sources: [llama/model.py:176-304](), [llama/model.py:164-173]()

## Feed-Forward Network

The `FeedForward` class implements a variant of the standard transformer feed-forward network using SwiGLU activation.

```mermaid
graph LR
    Input["Input\n(dim)"] --> W1["w1\n(dim → hidden_dim)"]
    Input --> W3["w3\n(dim → hidden_dim)"]
    
    W1 --> SiLU["F.silu(...)"]
    W3 --> Multiply["Element-wise Multiply"]
    SiLU --> Multiply
    
    Multiply --> W2["w2\n(hidden_dim → dim)"]
    W2 --> Output["Output\n(dim)"]
```

The feed-forward network uses:
- Two initial projections (w1, w3) to expand the input dimensionality
- SiLU activation function applied to the w1 projection
- Element-wise multiplication of the activated w1 projection with the w3 projection
- Final projection (w2) back to the original dimension

The hidden dimension calculation includes adjustments for efficient computation:
```python
hidden_dim = int(2 * hidden_dim / 3)
if ffn_dim_multiplier is not None:
    hidden_dim = int(ffn_dim_multiplier * hidden_dim)
hidden_dim = multiple_of * ((hidden_dim + multiple_of - 1) // multiple_of)
```

Sources: [llama/model.py:307-348]()

## Normalization

Llama 2 uses Root Mean Square Normalization (RMSNorm) instead of standard Layer Normalization. The `RMSNorm` class implements this simpler normalization approach.

```mermaid
graph TD
    Input["Input x"] --> Square["x^2\nSquare Element-wise"]
    Square --> Mean["Mean\nAlong Last Dimension"]
    Mean --> Sqrt["sqrt(mean(x^2) + eps)"]
    Input --> Normalize["x / sqrt(mean(x^2) + eps)"]
    Sqrt --> Normalize
    Normalize --> Scale["weight * normalized_x"]
    Scale --> Output["Output"]
```

RMSNorm is implemented as:
```python
x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + self.eps) * self.weight
```

This normalization is applied:
- Before attention calculation (`attention_norm`)
- Before feed-forward network (`ffn_norm`)
- At the end of the transformer (`norm`)

Sources: [llama/model.py:34-77]()

## Rotary Position Embeddings

Llama 2 uses Rotary Position Embeddings (RoPE) to encode token positions in the sequence. This mechanism is implemented in two main functions:

1. `precompute_freqs_cis`: Precomputes frequency tensors for positional encoding
2. `apply_rotary_emb`: Applies the rotary embeddings to query and key tensors

```mermaid
graph TD
    Dim["head_dim"] --> FreqCalc["Calculate Base Frequencies\n1.0 / (theta^(arange(dim/2)/dim))"]
    FreqCalc --> FreqTensor["Frequency Tensor"]
    FreqTensor --> ComplexExp["Convert to Complex Exponentials\ntorch.polar(ones, freqs)"]
    ComplexExp --> FreqsCis["freqs_cis"]
    
    QueryKey["Query/Key Tensors"] --> ComplexView["View as Complex Tensors"]
    FreqsCis --> Reshape["Reshape for Broadcasting"]
    
    ComplexView --> ComplexMult["Complex Multiplication\nRotation in Complex Plane"]
    Reshape --> ComplexMult
    
    ComplexMult --> RealView["Convert Back to Real Tensors"]
    RealView --> RotatedQK["Rotated Query/Key"]
```

The rotary embeddings:
- Encode absolute position information
- Preserve relative positional relationships between tokens
- Allow the model to generalize to longer sequences than seen during training
- Are precomputed for up to `max_seq_len * 2` positions to support longer sequences

Sources: [llama/model.py:80-161](), [llama/model.py:450-454]()

## Forward Pass Flow

The complete forward pass through the model is implemented in the `Transformer.forward` method and follows this sequence:

```mermaid
sequenceDiagram
    participant Input as Input Tokens
    participant Embed as tok_embeddings
    participant Freq as freqs_cis
    participant Mask as Attention Mask
    participant Blocks as Transformer Blocks
    participant FinalNorm as norm
    participant Output as output
    
    Input->>Embed: tokens
    Embed->>Freq: Extract position-specific frequencies
    
    alt seqlen > 1
        Freq->>Mask: Create causal mask (upper triangular)
    end
    
    Embed->>Blocks: Process through all layers
    loop Each layer in layers
        Blocks->>Blocks: Apply TransformerBlock.forward
    end
    
    Blocks->>FinalNorm: Apply final RMSNorm
    FinalNorm->>Output: Project to vocabulary size
    Output->>Output: Return logits
```

Key aspects of the forward pass:
- Token embeddings are processed by each transformer block sequentially
- Position-dependent frequencies are extracted from the precomputed tensor
- A causal mask ensures tokens only attend to previous positions
- The output is normalized and projected to vocabulary logits

Sources: [llama/model.py:456-496]()

## Model Parallelism

Llama 2 uses model parallelism from the Fairscale library to distribute computation across multiple GPUs, which is essential for the larger models.

```mermaid
graph TD
    ModelParallelism["Model Parallelism\n(fairscale.nn.model_parallel)"] --> ParEmbed["ParallelEmbedding\n(tok_embeddings)"]
    ModelParallelism --> ColParLinear["ColumnParallelLinear\n(wq, wk, wv, w1, w3, output)"]
    ModelParallelism --> RowParLinear["RowParallelLinear\n(wo, w2)"]
    
    ParEmbed --> ShardWeight["Sharded Embedding Table"]
    ColParLinear --> ShardColWeight["Column-Sharded Weight Matrix"]
    RowParLinear --> ShardRowWeight["Row-Sharded Weight Matrix"]
```

The implementation includes:
- `ParallelEmbedding`: Divides the embedding table across GPUs
- `ColumnParallelLinear`: Splits weight matrices along the output dimension
- `RowParallelLinear`: Splits weight matrices along the input dimension

This approach enables efficient distribution of computation and memory, allowing larger models to be run efficiently across multiple GPUs.

Sources: [llama/model.py:8-15](), [llama/model.py:200-234](), [llama/model.py:337-345](), [llama/model.py:437-448]()

## Conclusion

The Llama 2 architecture implements a highly optimized decoder-only transformer with several key features:
- RMSNorm for efficient normalization
- Rotary position embeddings for positional encoding
- Grouped-query attention in the 70B model for efficiency
- SwiGLU activation in feed-forward networks
- Comprehensive model parallelism for distributed computation
- Key-value caching for efficient autoregressive generation

These architectural choices enable Llama 2 to achieve strong performance across different model sizes while maintaining flexibility for various compute environments.

---

