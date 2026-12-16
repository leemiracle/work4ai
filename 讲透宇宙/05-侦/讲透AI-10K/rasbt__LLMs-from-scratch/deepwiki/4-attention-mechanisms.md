<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 4 Attention Mechanisms · fetched 2026-11-19 -->

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ch02/01_main-chapter-code/ch02.ipynb](ch02/01_main-chapter-code/ch02.ipynb)
- [ch02/01_main-chapter-code/dataloader.ipynb](ch02/01_main-chapter-code/dataloader.ipynb)
- [ch02/01_main-chapter-code/exercise-solutions.ipynb](ch02/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/ch03.ipynb](ch03/01_main-chapter-code/ch03.ipynb)
- [ch03/01_main-chapter-code/exercise-solutions.ipynb](ch03/01_main-chapter-code/exercise-solutions.ipynb)
- [ch03/01_main-chapter-code/multihead-attention.ipynb](ch03/01_main-chapter-code/multihead-attention.ipynb)
- [ch04/05_mla/README.md](ch04/05_mla/README.md)
- [ch04/06_swa/README.md](ch04/06_swa/README.md)
- [ch04/README.md](ch04/README.md)

</details>



## Purpose and Scope

This page covers the attention mechanisms implemented in the repository, from basic self-attention to modern efficient variants. The content progresses from foundational scaled dot-product attention through multi-head attention and causal masking, culminating in advanced alternatives like Grouped-Query Attention (GQA), Multi-Head Latent Attention (MLA), Sliding Window Attention (SWA), and Gated DeltaNet.

For the complete GPT model architecture that integrates these attention mechanisms, see [Model Architectures](#5). For data preparation that creates the embeddings fed into attention layers, see [Data Processing and Tokenization](#3).

## Self-Attention Fundamentals

### Basic Self-Attention Without Trainable Weights

The simplest form of self-attention computes context vectors as weighted sums of input embeddings, where weights are derived from dot-product similarities. This simplified version has no trainable parameters and serves purely for pedagogical purposes.

**Computing Attention for a Single Query**

```mermaid
graph TD
    X2["x⁽²⁾<br/>(query token)"]
    X1["x⁽¹⁾"]
    X3["x⁽³⁾"]
    X4["x⁽⁴⁾"]
    X5["x⁽⁵⁾"]
    X6["x⁽⁶⁾"]
    
    X2 --> S1["ω₂₁ = x⁽¹⁾ · x⁽²⁾"]
    X2 --> S2["ω₂₂ = x⁽²⁾ · x⁽²⁾"]
    X2 --> S3["ω₂₃ = x⁽³⁾ · x⁽²⁾"]
    X2 --> S4["ω₂₄ = x⁽⁴⁾ · x⁽²⁾"]
    X2 --> S5["ω₂₅ = x⁽⁵⁾ · x⁽²⁾"]
    X2 --> S6["ω₂₆ = x⁽⁶⁾ · x⁽²⁾"]
    
    S1 --> SM["softmax(ω₂)"]
    S2 --> SM
    S3 --> SM
    S4 --> SM
    S5 --> SM
    S6 --> SM
    
    SM --> W["α₂ = [0.14, 0.24, 0.23, 0.12, 0.11, 0.16]"]
    
    W --> Z["z⁽²⁾ = Σ α₂ᵢ · x⁽ⁱ⁾"]
    X1 --> Z
    X3 --> Z
    X4 --> Z
    X5 --> Z
    X6 --> Z
```

The computation involves three steps:
1. **Attention scores (ω)**: Dot products between query and all tokens
2. **Attention weights (α)**: Softmax normalization of scores  
3. **Context vector (z)**: Weighted sum of input embeddings

Sources: [ch03/01_main-chapter-code/ch03.ipynb:256-502]()

### Implementation: Computing All Context Vectors

```mermaid
graph LR
    I["inputs<br/>[6, 3]"] --> MM["inputs @ inputs.T"]
    MM --> AS["attn_scores<br/>[6, 6]"]
    AS --> SF["softmax(scores, dim=-1)"]
    SF --> AW["attn_weights<br/>[6, 6]"]
    AW --> MM2["attn_weights @ inputs"]
    I --> MM2
    MM2 --> CV["context_vecs<br/>[6, 3]"]
```

The attention score matrix is computed via matrix multiplication: `attn_scores = inputs @ inputs.T`, resulting in an *n* × *n* matrix where *n* is the sequence length. Each row is then normalized via softmax, and the final context vectors are computed as `attn_weights @ inputs`.

Sources: [ch03/01_main-chapter-code/ch03.ipynb:562-714]()

## Trainable Self-Attention

### Query, Key, Value Projections

Real attention mechanisms use separate trainable weight matrices to project inputs into query (Q), key (K), and value (V) representations. This allows the model to learn which features to use for computing attention scores versus which features to aggregate.

**Self-Attention Architecture**

```mermaid
graph TB
    X["input x<br/>[n_tokens, d_in]"]
    
    X --> WQ["W_query<br/>[d_in, d_out]"]
    X --> WK["W_key<br/>[d_in, d_out]"]
    X --> WV["W_value<br/>[d_in, d_out]"]
    
    WQ --> Q["queries<br/>[n_tokens, d_out]"]
    WK --> K["keys<br/>[n_tokens, d_out]"]
    WV --> V["values<br/>[n_tokens, d_out]"]
    
    Q --> QK["Q @ K.T"]
    K --> QK
    QK --> SC["scores / √d_out"]
    SC --> SM["softmax(·, dim=-1)"]
    SM --> AW["attn_weights<br/>[n_tokens, n_tokens]"]
    
    AW --> AV["attn_weights @ values"]
    V --> AV
    AV --> Z["context_vec<br/>[n_tokens, d_out]"]
```

**Two Implementation Variants**

The repository provides two equivalent implementations:

| Class | Weight Structure | Implementation |
|-------|------------------|----------------|
| `SelfAttention_v1` | `nn.Parameter(torch.rand(...))` | Manual parameter registration |
| `SelfAttention_v2` | `nn.Linear(..., bias=False)` | PyTorch linear layers |

Sources: [ch03/01_main-chapter-code/ch03.ipynb:717-902]()

### Scaled Dot-Product Attention

The scaling factor `1 / sqrt(d_out)` prevents the dot products from growing too large, which would cause softmax to produce near-one-hot distributions and vanishing gradients. This is the "scaled" in "scaled dot-product attention."

The attention computation formula:

```
Attention(Q, K, V) = softmax(QK^T / √d_k) V
```

Sources: [ch03/01_main-chapter-code/ch03.ipynb:904-1007]()

## Causal Self-Attention

### Autoregressive Masking

For language modeling, each token can only attend to previous tokens (including itself), not future tokens. This is enforced via a causal mask applied before the softmax.

**Causal Mask Pattern**

```mermaid
graph LR
    M["mask = torch.triu(torch.ones(n, n), diagonal=1)"]
    M --> B["mask.bool()"]
    B --> F["attn_scores.masked_fill_(mask, -inf)"]
```

The upper triangular matrix (excluding diagonal) identifies future positions. These are filled with `-inf` so that softmax produces zero weights for future tokens.

**Attention Pattern Example**

| Token | Your | journey | starts | with | one | step |
|-------|------|---------|--------|------|-----|------|
| Your | 0.30 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| journey | 0.19 | 0.81 | 0.00 | 0.00 | 0.00 | 0.00 |
| starts | 0.13 | 0.54 | 0.33 | 0.00 | 0.00 | 0.00 |
| with | 0.10 | 0.41 | 0.25 | 0.24 | 0.00 | 0.00 |
| one | 0.08 | 0.33 | 0.20 | 0.19 | 0.20 | 0.00 |
| step | 0.07 | 0.27 | 0.17 | 0.16 | 0.16 | 0.17 |

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1009-1252]()

### CausalAttention Implementation

The `CausalSelfAttention` class extends `SelfAttention_v2` with:
- A registered buffer `mask` for the causal mask (not a trainable parameter)
- Dropout applied to attention weights for regularization
- Batch dimension support `[batch_size, num_tokens, d_in]`

Key differences from basic self-attention:

```
# Transpose changes from (2D) to (3D with batch dimension)
attn_scores = queries @ keys.T                    # Old
attn_scores = queries @ keys.transpose(1, 2)      # New

# Masking
attn_scores.masked_fill_(self.mask.bool()[:n_tokens, :n_tokens], -torch.inf)

# Dropout
attn_weights = self.dropout(attn_weights)
```

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1254-1406](), [ch03/01_main-chapter-code/multihead-attention.ipynb:196-209]()

## Multi-Head Attention

### Motivation and Architecture

Multi-head attention runs multiple attention mechanisms in parallel, allowing the model to attend to different representation subspaces simultaneously. Each "head" learns different attention patterns.

**Multi-Head Attention System Diagram**

```mermaid
graph TB
    subgraph "Input"
        X["x: [batch, tokens, d_in]"]
    end
    
    subgraph "MultiHeadAttention Module"
        WQ["W_query: Linear(d_in, d_out)"]
        WK["W_key: Linear(d_in, d_out)"]
        WV["W_value: Linear(d_in, d_out)"]
        
        X --> WQ
        X --> WK
        X --> WV
        
        WQ --> R1["reshape & transpose<br/>[b, num_heads, tokens, head_dim]"]
        WK --> R2["reshape & transpose<br/>[b, num_heads, tokens, head_dim]"]
        WV --> R3["reshape & transpose<br/>[b, num_heads, tokens, head_dim]"]
        
        R1 --> ATN["Scaled Dot-Product<br/>Per Head"]
        R2 --> ATN
        R3 --> ATN
        
        ATN --> R4["transpose & reshape<br/>[b, tokens, d_out]"]
        R4 --> OP["out_proj: Linear(d_out, d_out)"]
    end
    
    OP --> OUT["output: [batch, tokens, d_out]"]
```

**Head Dimension Calculation**

```
head_dim = d_out / num_heads
```

For GPT-2 Small (124M parameters):
- `d_out = 768`
- `num_heads = 12`  
- `head_dim = 64`

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1408-1742]()

### Implementation Variants

**Variant A: MultiHeadAttentionWrapper**

Simple implementation using a `ModuleList` of individual `CausalSelfAttention` heads. Each head processes the full input independently, then outputs are concatenated.

```mermaid
graph LR
    X["input"] --> H1["CausalSelfAttention<br/>head 1"]
    X --> H2["CausalSelfAttention<br/>head 2"]
    X --> HN["CausalSelfAttention<br/>head n"]
    
    H1 --> C["torch.cat(·, dim=-1)"]
    H2 --> C
    HN --> C
    
    C --> O["out_proj"]
    O --> OUT["output"]
```

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:190-266]()

**Variant B: MultiHeadAttention**

Efficient implementation that performs all heads in a single matrix multiplication, then splits along the head dimension. This is the standard approach used in production.

Key operations:
1. Project to Q, K, V: `[batch, tokens, d_out]`
2. Reshape: `[batch, tokens, num_heads, head_dim]`
3. Transpose: `[batch, num_heads, tokens, head_dim]`
4. Compute attention per head in parallel
5. Transpose back and reshape: `[batch, tokens, d_out]`

Sources: [ch03/01_main-chapter-code/multihead-attention.ipynb:276-366]()

### Comparison: Wrapper vs. Efficient Implementation

| Aspect | MultiHeadAttentionWrapper | MultiHeadAttention |
|--------|---------------------------|-------------------|
| Structure | Separate modules per head | Single fused computation |
| Memory | Higher (duplicate parameters) | Lower (shared projections) |
| Speed | Slower (sequential concatenation) | Faster (parallel computation) |
| Code Clarity | More intuitive | More complex reshaping |

Both produce equivalent outputs but `MultiHeadAttention` is preferred for actual training.

Sources: [ch03/01_main-chapter-code/ch03.ipynb:1744-1950]()

## Advanced Attention Variants

### Grouped-Query Attention (GQA)

GQA reduces memory consumption by sharing key and value projections across multiple query heads. Used in Llama 3, Qwen3, Gemma 3, and other modern LLMs. For details, see [Advanced Attention Variants](#4.3).

**Architecture Comparison**

```mermaid
graph TB
    subgraph "Multi-Head Attention (MHA)"
        X1["input"] --> Q1["Query heads: 12"]
        X1 --> K1["Key heads: 12"]
        X1 --> V1["Value heads: 12"]
    end
    
    subgraph "Grouped-Query Attention (GQA)"
        X2["input"] --> Q2["Query heads: 12"]
        X2 --> K2["Key/Value heads: 4"]
        X2 --> V2["(shared across 3 queries each)"]
    end
```

**Memory Savings**

For GQA with 12 query heads and 4 KV heads:
- KV cache size: **4×** smaller than MHA
- Computation: Similar to MHA (queries still parallel)
- Quality: Minimal degradation from full MHA

The `num_kv_groups` parameter controls sharing:
```
num_kv_groups = num_heads // num_kv_heads
```

Sources: [ch04/04_gqa/groupedquery-attention.ipynb](), [ch04/README.md:20-29]()

### Multi-Head Latent Attention (MLA)

MLA compresses key and value representations into a low-rank latent space before computing attention. This dramatically reduces KV cache size, as used in DeepSeek V3. For details, see [Advanced Attention Variants](#4.3).

**MLA Architecture**

```mermaid
graph TB
    X["input<br/>[batch, tokens, d_model]"]
    
    X --> DQ["down_proj_q<br/>[d_model, d_latent]"]
    X --> DKV["down_proj_kv<br/>[d_model, d_latent]"]
    
    DQ --> UQ["up_proj_q<br/>[d_latent, d_qk]"]
    DKV --> UK["up_proj_k<br/>[d_latent, d_qk]"]
    DKV --> UV["up_proj_v<br/>[d_latent, d_v]"]
    
    UQ --> Q["Q: [b, n_heads, tokens, head_dim]"]
    UK --> K["K: [b, n_heads, tokens, head_dim]"]
    UV --> V["V: [b, n_heads, tokens, d_v/n_heads]"]
    
    Q --> ATN["Attention"]
    K --> ATN
    V --> ATN
    ATN --> OUT["output"]
```

**Compression Ratios**

For DeepSeek-V3 configuration:
- `d_model = 7168`
- `d_latent = 1536` (compression ratio: **4.7×**)
- KV cache stores only `d_latent` dimensions per token instead of full `d_model`

Sources: [ch04/05_mla/multihead-latent-attention.ipynb](), [ch04/README.md:27](), [ch04/05_mla/README.md:10-14]()

### Sliding Window Attention (SWA)

SWA restricts each token to only attend to a fixed window of surrounding tokens, reducing the attention matrix from *n*² to *n* × *window_size*. For details, see [Advanced Attention Variants](#4.3).

**Attention Pattern Visualization**

```mermaid
graph LR
    T1["Token 1"] --> W1["Window: [1]"]
    T2["Token 2"] --> W2["Window: [1,2]"]
    T3["Token 3"] --> W3["Window: [1,2,3]"]
    T4["Token 4"] --> W4["Window: [2,3,4]"]
    T5["Token 5"] --> W5["Window: [3,4,5]"]
    T6["Token 6"] --> W6["Window: [4,5,6]"]
```

With `window_size=3`, token 5 only attends to tokens 3, 4, 5 (not 1, 2, 6+).

**Memory Complexity**

| Mechanism | Memory per Token | Total Memory |
|-----------|------------------|--------------|
| Full Attention | O(n) | O(n²) |
| Sliding Window | O(window_size) | O(n × window_size) |

Used in Gemma 3 and other long-context models to balance local attention with computational efficiency.

Sources: [ch04/06_swa/sliding-window-attention.ipynb](), [ch04/README.md:28](), [ch04/06_swa/README.md:10-14]()

### Gated DeltaNet

DeltaNet is a linear attention mechanism that processes tokens recurrently with a fixed-size state, achieving O(n) complexity instead of O(n²). For details, see [Advanced Attention Variants](#4.3).

**DeltaNet vs. Standard Attention**

```mermaid
graph TB
    subgraph "Standard Attention (Quadratic)"
        QS["Q @ K.T → [n, n] matrix"]
        QS --> SoftS["softmax → [n, n] weights"]
        SoftS --> VS["weights @ V"]
    end
    
    subgraph "DeltaNet (Linear)"
        S["State S: [n_heads, d_head, d_head]"]
        
        Loop["for each token t:"]
        Loop --> D1["S = S * α_t (decay)"]
        D1 --> D2["kv_mem = S @ k_t"]
        D2 --> D3["delta = (v_t - kv_mem) * β_t"]
        D3 --> D4["S += k_t ⊗ delta"]
        D4 --> D5["y_t = S @ q_t"]
        D5 --> Loop
    end
```

**Gate Functions**

- **α (alpha)**: Decay gate controlling memory retention
  ```
  alpha = exp(-A_log.exp() * softplus(W_alpha(x) + dt_bias))
  ```
  
- **β (beta)**: Update gate controlling how much new input modifies state
  ```
  beta = sigmoid(W_beta(x))
  ```

- **Output gate**: SiLU gating similar to gated attention
  ```
  output = RMSNorm(context) * silu(W_gate(x))
  ```

**Memory Savings vs. Standard Attention**

For a model with:
- `num_heads = 16`
- `head_dim = 128`
- `n_tokens = 8192`

| Mechanism | KV Cache Size | Scales with |
|-----------|---------------|-------------|
| Standard MHA | `2 × 16 × 8192 × 128 = 33.6 MB` | O(n_tokens) |
| DeltaNet | `16 × 128 × 128 = 0.26 MB` | O(1) |

The state `S` remains fixed size regardless of context length.

**Hybrid Architecture**

Qwen3-Next and Kimi Linear use a 3:1 ratio:
- 3 transformer blocks with DeltaNet (linear attention)
- 1 transformer block with full attention

This balances efficiency with global context modeling.

Sources: [ch04/08_deltanet/README.md:1-359](), [ch04/README.md:29]()

## Performance Optimizations

### Efficient MHA Implementations

The repository includes several optimized attention implementations with varying performance characteristics. For details, see [Efficient MHA Implementations](#4.2).

**Implementation Comparison**

| Implementation | Method | Relative Speed |
|----------------|--------|----------------|
| Manual loops | Python for-loops over tokens | 1.0× (baseline) |
| Matrix multiplication | `Q @ K.T` operations | ~10× faster |
| `torch.einsum` | Einstein summation notation | ~10× faster |
| `scaled_dot_product_attention` | PyTorch native | ~15× faster |
| FlashAttention | Fused kernel (GPU) | ~20-30× faster |

Sources: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]()

### PyTorch Native Functions

**scaled_dot_product_attention**

PyTorch provides `torch.nn.functional.scaled_dot_product_attention` which automatically selects the best available kernel (FlashAttention if available):

```python
from torch.nn.functional import scaled_dot_product_attention

context = scaled_dot_product_attention(
    queries, keys, values,
    attn_mask=None,
    dropout_p=dropout,
    is_causal=True  # Automatically applies causal masking
)
```

This function:
- Auto-detects and uses FlashAttention when available
- Falls back to optimized math kernel on CPU
- Handles causal masking efficiently via `is_causal=True`
- Typically 2-3× faster than manual PyTorch implementation

Sources: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]()

### torch.compile Integration

For PyTorch 2.0+, wrapping the attention module with `torch.compile` enables JIT compilation for additional speedups:

```python
mha = MultiHeadAttention(d_in, d_out, context_length, dropout, num_heads)
mha_compiled = torch.compile(mha)
```

Typical speedups: ~1.5× on top of other optimizations.

Sources: [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]()

## Code Organization

### Primary Implementations

**Chapter 3: Core Attention Mechanisms**

- [ch03/01_main-chapter-code/ch03.ipynb:256-714]() - Simple self-attention without weights
- [ch03/01_main-chapter-code/ch03.ipynb:717-1007]() - `SelfAttention_v1` and `SelfAttention_v2` with trainable weights
- [ch03/01_main-chapter-code/ch03.ipynb:1009-1406]() - `CausalSelfAttention` with masking and dropout
- [ch03/01_main-chapter-code/ch03.ipynb:1408-1950]() - `MultiHeadAttention` implementations

**Chapter 4: Advanced Variants**

- [ch04/04_gqa/groupedquery-attention.ipynb]() - `GroupedQueryAttention` class
- [ch04/05_mla/multihead-latent-attention.ipynb]() - `MultiHeadLatentAttention` class
- [ch04/06_swa/sliding-window-attention.ipynb]() - `SlidingWindowAttention` class
- [ch04/08_deltanet/README.md:136-250]() - `GatedDeltaNet` class

### Summary Notebooks

- [ch03/01_main-chapter-code/multihead-attention.ipynb]() - Standalone MHA implementation with data loading
- [ch03/02_bonus_efficient-multihead-attention/mha-implementations.ipynb]() - Performance comparisons

### Integration Points

The attention mechanisms defined here are integrated into the full GPT architecture in:
- [ch04/01_main-chapter-code/gpt.py]() - `GPTModel` class using `MultiHeadAttention`
- [ch05/07_gpt_to_llama/standalone-llama32.ipynb]() - Llama 3.2 with GQA
- [ch05/11_qwen3/]() - Qwen3 with GQA and optional DeltaNet

---

