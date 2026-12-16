<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/autoresearch · extra page GPT Model Architecture · fetched 2026-11-19 -->

# GPT Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This page documents the GPT model architecture implemented in `train.py`, which is the **mutable core** of the autoresearch system. The model is a decoder-only transformer with several architectural innovations including multi-scale residuals, value embeddings, sliding window attention, and QK normalization. This page focuses on the model structure and forward pass; for training loop mechanics, see [3.1.3 Training Loop and Scheduling](), and for the optimizer used to train this model, see [3.1.2 MuonAdamW Optimizer]().

**Sources:** [train.py:1-29]()

---

## High-Level Architecture Overview

The GPT model follows a standard transformer decoder architecture with several key innovations:

```mermaid
graph TB
    Input["Token IDs<br/>(B, T)"]
    
    subgraph "Embedding Layer"
        WTE["wte: nn.Embedding<br/>[train.py:130]"]
        Norm1["norm(x): RMS Norm<br/>[train.py:43]"]
    end
    
    subgraph "Transformer Blocks (n_layer)"
        direction TB
        ResidScale["Residual Scaling:<br/>resid_lambdas * x + x0_lambdas * x0<br/>[train.py:277]"]
        
        subgraph "Block i [train.py:112]"
            direction LR
            AttnNorm["norm(x)"]
            Attn["CausalSelfAttention<br/>- Value Embeddings (VE)<br/>- RoPE + QK Norm<br/>- FA3 + Sliding Window<br/>[train.py:61]"]
            MLPNorm["norm(x)"]
            MLP["MLP<br/>- ReSquared activation<br/>[train.py:99]"]
        end
        
        ResidAdd["Residual Addition"]
    end
    
    subgraph "Output Layer"
        FinalNorm["norm(x)"]
        LMHead["lm_head: nn.Linear<br/>[train.py:133]"]
        Softcap["Softcap(15):<br/>15 * tanh(logits / 15)<br/>[train.py:286]"]
    end
    
    Output["Logits (B, T, vocab_size)"]
    
    Input --> WTE
    WTE --> Norm1
    Norm1 --> ResidScale
    
    ResidScale --> AttnNorm
    AttnNorm --> Attn
    Attn --> ResidAdd
    ResidScale --> MLPNorm
    MLPNorm --> MLP
    MLP --> ResidAdd
    
    ResidAdd -.-> ResidScale
    
    ResidAdd --> FinalNorm
    FinalNorm --> LMHead
    LMHead --> Softcap
    Softcap --> Output
```

**Diagram: Complete GPT Model Architecture**

Key architectural features:
- **Value Embeddings**: Alternating layers include learnable value embeddings mixed with standard value projections [train.py:47-49]().
- **Sliding Window Attention**: Configurable attention window patterns (e.g., "SSSL" = Short, Short, Short, Long) [train.py:40-41]().
- **QK Normalization**: RMS normalization is applied to both Queries and Keys before attention [train.py:91-92]().
- **Multi-scale Residuals**: Per-layer learnable scalars control residual contribution and $x_0$ skip connections [train.py:134-135]().
- **Softcapped Logits**: Output logits are softcapped to $\pm15$ to stabilize training [train.py:286]().

**Sources:** [train.py:32-148](), [train.py:274-286]()

---

## Model Configuration

The model is configured via the `GPTConfig` dataclass:

```mermaid
classDiagram
    class GPTConfig {
        +int sequence_len = 2048
        +int vocab_size = 32768
        +int n_layer = 12
        +int n_head = 6
        +int n_kv_head = 6
        +int n_embd = 768
        +str window_pattern = "SSSL"
    }
    
    class GPT {
        +GPTConfig config
        +ModuleDict transformer
        +Linear lm_head
        +Parameter resid_lambdas
        +Parameter x0_lambdas
        +ModuleDict value_embeds
        +Tensor cos
        +Tensor sin
        +forward(idx, targets)
        +init_weights()
    }
    
    GPT --> GPTConfig : uses
```

**Diagram: Model Configuration Structure**

| Parameter | Purpose | Typical Range |
|-----------|---------|---------------|
| `sequence_len` | Maximum sequence length (context window) | Fixed at 2048 (from `MAX_SEQ_LEN`) [train.py:34]() |
| `vocab_size` | Tokenizer vocabulary size | ~32K (determined by BPE tokenizer) [train.py:35]() |
| `n_layer` | Number of transformer blocks | 12 (default) [train.py:36]() |
| `n_head` | Number of attention heads | 6 (default) [train.py:37]() |
| `n_kv_head` | Number of key/value heads (GQA) | 6 (default) [train.py:38]() |
| `n_embd` | Model dimensionality | 768 (default) [train.py:39]() |
| `window_pattern` | Sliding window pattern string | "SSSL" (Short/Long pattern) [train.py:40]() |

**Sources:** [train.py:32-41]()

---

## Token Embeddings and Positional Encoding

### Token Embedding Layer

The model uses standard learned token embeddings stored in `transformer.wte`. The embedding is normalized immediately via RMS normalization and stored as `x0` for use in skip connections throughout the model [train.py:274-276]().

**Sources:** [train.py:130](), [train.py:274-276]()

---

### Rotary Positional Embeddings (RoPE)

The model uses **Rotary Position Embeddings (RoPE)** instead of absolute positional encodings. These are precomputed and cached in buffers [train.py:144-147]().

```mermaid
graph TB
    subgraph "Precomputation [train.py:183]"
        SeqLen["rotary_seq_len<br/>=sequence_len * 10"]
        Freqs["Compute frequencies<br/>inv_freq = 1.0 / (10000 ** (i/head_dim))"]
        CosSin["cos(freqs), sin(freqs)<br/>→ (1, seq_len, 1, head_dim//2)"]
    end
    
    subgraph "Runtime Application [train.py:52]"
        Q["Query (B, T, n_head, head_dim)"]
        K["Key (B, T, n_kv_head, head_dim)"]
        Apply["apply_rotary_emb(x, cos, sin)"]
        QRot["Q with rotary encoding"]
        KRot["K with rotary encoding"]
    end
    
    SeqLen --> Freqs
    Freqs --> CosSin
    
    Q --> Apply
    K --> Apply
    CosSin -.->|slice [:T]| Apply
    Apply --> QRot
    Apply --> KRot
```

**Diagram: Rotary Embeddings Computation and Application**

The `apply_rotary_emb` function splits each head dimension in half and applies the rotation using:
- $y_1 = x_1 \cdot \cos + x_2 \cdot \sin$
- $y_2 = x_1 \cdot (-\sin) + x_2 \cdot \cos$ [train.py:56-57]()

**Sources:** [train.py:52-59](), [train.py:144-148](), [train.py:183-194]()

---

## Causal Self-Attention with Value Embeddings

The `CausalSelfAttention` module implements multi-head attention with several key enhancements:

### Value Residual (ResFormer)
Value embeddings (VE) are an architectural innovation where:
1. **Alternating layers** include value embeddings (determined by `has_ve(layer_idx, n_layer)`) [train.py:47-49]().
2. The last layer always has VE.
3. VE provides a learnable value residual, mixed with an input-dependent gate [train.py:84-87]().

The gating mechanism computes:
- `gate = 2 * sigmoid(ve_gate(x[..., :32]))` [train.py:86]()
- `v = v + gate.unsqueeze(-1) * ve` [train.py:87]()

### Attention Forward Pass
The attention mechanism utilizes **Flash Attention 3** (FA3) for high-performance computation [train.py:93]().

```mermaid
graph TB
    X["x (B, T, n_embd)"]
    VE["ve: value embeddings<br/>(B, T, n_kv_head, head_dim)"]
    
    subgraph "Projection [train.py:79]"
        QProj["c_q(x)"]
        KProj["c_k(x)"]
        VProj["c_v(x)"]
    end
    
    subgraph "Value Residual [train.py:84]"
        Gate["gate = 2*sigmoid(ve_gate(x[:,:,:32]))"]
        Mix["v = v + gate * ve"]
    end
    
    subgraph "Positional Encoding [train.py:90]"
        RoPE["apply_rotary_emb"]
        QKNorm["norm(q), norm(k)"]
    end
    
    subgraph "Attention [train.py:93]"
        FA3["flash_attn_func(q, k, v,<br/>causal=True,<br/>window_size=window_size)"]
    end
    
    Output["y = c_proj(attn_out)"]
    
    X --> QProj
    X --> KProj
    X --> VProj
    X --> Gate
    
    VProj --> Mix
    VE --> Mix
    Gate --> Mix
    
    QProj --> RoPE
    KProj --> RoPE
    RoPE --> QKNorm
    
    QKNorm --> FA3
    Mix --> FA3
    FA3 --> Output
```

**Diagram: Attention Forward Pass with Value Embeddings**

**Sources:** [train.py:61-97](), [train.py:139-142]()

---

## Sliding Window Attention

The model supports configurable sliding window patterns specified by `window_pattern` [train.py:40]().

| Pattern Character | Window Size | Description |
|-------------------|-------------|-------------|
| `L` | `sequence_len` | Full attention (long window) |
| `S` | `sequence_len // 2` | Half context (short window) |

The window sizes are computed once during initialization and stored in `self.window_sizes`. The last layer is always forced to a long window for global context [train.py:196-207]().

**Sources:** [train.py:128](), [train.py:196-207]()

---

## MLP with ReSquared Activation

The MLP uses a simple architecture with **ReSquared** activation (ReLU squared) [train.py:107]():

```python
def forward(self, x):
    x = self.c_fc(x)
    x = F.relu(x).square()
    x = self.c_proj(x)
    return x
```

**Sources:** [train.py:99-109]()

---

## Multi-scale Residual Connections

The model uses two types of learnable residual mechanisms:

### Per-Layer Residual Scaling
Before each block, the input is transformed:
`x = resid_lambdas[i] * x + x0_lambdas[i] * x0` [train.py:277]()

Where:
- `resid_lambdas[i]`: Scales the current residual stream (initialized to 1.0) [train.py:165]().
- `x0_lambdas[i]`: Scales the skip connection from initial embeddings (initialized to 0.1) [train.py:166]().
- `x0`: The normalized token embeddings saved at the start [train.py:276]().

This provides per-layer control over residual vs skip-connection strength, optimized via specialized learning rates in Muon.

**Sources:** [train.py:134-135](), [train.py:165-166](), [train.py:276-278]()

---

## Output Layer and Logit Softcapping

The final transformation converts hidden states to logits with softcapping [train.py:286]():

1. **RMS Norm**: `norm(x)` [train.py:281]()
2. **Linear Head**: `lm_head(x)` [train.py:283]()
3. **Softcap**: `logits = 15 * torch.tanh(logits / 15)` [train.py:286]()

This prevents extremely large logit values that can destabilize training while preserving the relative ordering of predictions.

**Sources:** [train.py:281-286]()

---

## Weight Initialization

The model uses custom initialization strategies [train.py:150-182]():

| Parameter Type | Initialization | Rationale |
|----------------|----------------|-----------|
| Token embeddings (`wte`) | `N(0, 1.0)` | Standard embedding init |
| Unembedding (`lm_head`) | `N(0, 0.001)` | Small values for stable early training |
| Matrix weights (`c_q`, `c_fc`, etc.) | `Uniform(-s, s)` | $s = \sqrt{3} \cdot n\_embd^{-0.5}$ |
| Projection weights (`c_proj`) | Zeros | Residual branches start at identity |
| VE gate weights | Zeros | Gate starts at neutral (1.0) |
| Residual lambdas | 1.0 | Start with standard residual |
| $x_0$ lambdas | 0.1 | Small skip connection contribution |

**Sources:** [train.py:150-182]()

---

