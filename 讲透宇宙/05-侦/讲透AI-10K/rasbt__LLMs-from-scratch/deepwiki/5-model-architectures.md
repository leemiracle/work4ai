<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 5 Model Architectures · fetched 2026-11-19 -->

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [ch04/01_main-chapter-code/ch04.ipynb](ch04/01_main-chapter-code/ch04.ipynb)
- [ch04/01_main-chapter-code/exercise-solutions.ipynb](ch04/01_main-chapter-code/exercise-solutions.ipynb)
- [ch05/01_main-chapter-code/exercise-solutions.ipynb](ch05/01_main-chapter-code/exercise-solutions.ipynb)
- [ch05/README.md](ch05/README.md)

</details>



## Purpose and Scope

This page documents the neural network architectures implemented in this repository, from the foundational GPT-2 model to modern production architectures. The material covers:

- The base `GPTModel` implementation and its configurable parameters
- Transformer block components (`TransformerBlock`, `LayerNorm`, `FeedForward`, `MultiHeadAttention`)
- Modern architectural variants (Llama3, Qwen3, Gemma3, Olmo3)
- Attention mechanism alternatives (GQA, MLA, SWA, DeltaNet)
- Architecture extensions (KV cache, Mixture-of-Experts)
- Weight loading utilities for pretrained models

For information about training these architectures, see page [Training Pipeline](#6). For details on attention mechanism implementations, see page [Attention Mechanisms](#4). For data processing pipelines, see page [Data Processing and Tokenization](#3).

---

## Architecture Evolution Overview

The repository implements a progression from educational GPT-2 to state-of-the-art production models through a configuration-based approach that allows instantiation of different model sizes and architectures.

### Configuration-Based Architecture Design

```mermaid
graph TB
    subgraph "Base Configuration"
        Config["GPT_CONFIG_124M<br/>vocab_size: 50257<br/>context_length: 1024<br/>emb_dim: 768<br/>n_heads: 12<br/>n_layers: 12"]
    end
    
    subgraph "Model Variants"
        Config --> GPT2Small["GPTModel<br/>124M params"]
        Config --> GPT2Med["GPTModel<br/>355M params<br/>emb_dim=1024, n_layers=24"]
        Config --> GPT2Large["GPTModel<br/>774M params<br/>emb_dim=1280, n_layers=36"]
        Config --> GPT2XL["GPTModel<br/>1558M params<br/>emb_dim=1600, n_layers=48"]
    end
    
    subgraph "Modern Architectures"
        GPT2Small --> Llama3["Llama3Model<br/>RMSNorm + RoPE + GQA"]
        GPT2Small --> Qwen3["Qwen3Model<br/>QKNorm + SwiGLU + GQA"]
        GPT2Small --> Gemma3["Gemma3Model<br/>Similar to Llama3"]
    end
```

**Diagram: Architecture configuration hierarchy showing how base configuration extends to different model sizes and modern variants**

The configuration dictionary approach enables easy experimentation with different model sizes. All variants share the same core architecture code but differ in dimensional parameters.

Sources: [ch04/01_main-chapter-code/ch04.ipynb:119-133](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:196-213](), [README.md:63-77]()

---

## GPT Architecture Components

### Model Class Hierarchy

```mermaid
graph TB
    GPTModel["GPTModel<br/>nn.Module"]
    
    GPTModel --> tok_emb["tok_emb<br/>nn.Embedding<br/>vocab_size × emb_dim"]
    GPTModel --> pos_emb["pos_emb<br/>nn.Embedding<br/>context_length × emb_dim"]
    GPTModel --> drop_emb["drop_emb<br/>nn.Dropout"]
    GPTModel --> trf_blocks["trf_blocks<br/>nn.Sequential<br/>n_layers × TransformerBlock"]
    GPTModel --> final_norm["final_norm<br/>LayerNorm"]
    GPTModel --> out_head["out_head<br/>nn.Linear<br/>emb_dim → vocab_size"]
    
    trf_blocks --> TransformerBlock["TransformerBlock<br/>nn.Module"]
    
    TransformerBlock --> att["att<br/>MultiHeadAttention"]
    TransformerBlock --> ff["ff<br/>FeedForward"]
    TransformerBlock --> norm1["norm1<br/>LayerNorm"]
    TransformerBlock --> norm2["norm2<br/>LayerNorm"]
    TransformerBlock --> drop_shortcut["drop_shortcut<br/>nn.Dropout"]
    
    att --> W_query["W_query<br/>nn.Linear"]
    att --> W_key["W_key<br/>nn.Linear"]
    att --> W_value["W_value<br/>nn.Linear"]
    att --> out_proj["out_proj<br/>nn.Linear"]
    
    ff --> layers["layers<br/>nn.Sequential<br/>Linear → GELU → Linear"]
```

**Diagram: GPTModel component hierarchy with actual class and attribute names**

Sources: [ch04/01_main-chapter-code/ch04.ipynb:166-216](), [ch04/01_main-chapter-code/gpt.py]()

### Forward Pass Data Flow

The `GPTModel.forward()` method processes input token IDs through the following pipeline:

```mermaid
graph LR
    input["in_idx<br/>shape: batch × seq_len<br/>dtype: long"]
    
    input --> tok_emb["tok_emb(in_idx)<br/>shape: batch × seq_len × emb_dim"]
    
    pos_idx["torch.arange(seq_len)"] --> pos_emb_lookup["pos_emb(pos_idx)<br/>shape: seq_len × emb_dim"]
    
    tok_emb --> add["x = tok_embeds + pos_embeds"]
    pos_emb_lookup --> add
    
    add --> drop["drop_emb(x)"]
    drop --> blocks["trf_blocks(x)<br/>12 TransformerBlocks"]
    blocks --> fnorm["final_norm(x)"]
    fnorm --> head["out_head(x)<br/>shape: batch × seq_len × vocab_size"]
    
    head --> output["logits"]
```

**Diagram: Token processing pipeline through GPTModel layers**

The model produces unnormalized logits for each position in the vocabulary. During training, these logits are compared against target tokens using cross-entropy loss [ch05/01_main-chapter-code/gpt_train.py:28-32](). During inference, they are converted to probabilities via softmax for token sampling.

Sources: [ch04/01_main-chapter-code/ch04.ipynb:187-196]()

### Configuration Parameters

| Parameter | Purpose | GPT2-124M | GPT2-355M | GPT2-774M | GPT2-1558M |
|-----------|---------|-----------|-----------|-----------|------------|
| `vocab_size` | Vocabulary size (BPE tokens) | 50257 | 50257 | 50257 | 50257 |
| `context_length` | Maximum sequence length | 1024 | 1024 | 1024 | 1024 |
| `emb_dim` | Embedding dimension | 768 | 1024 | 1280 | 1600 |
| `n_heads` | Number of attention heads | 12 | 16 | 20 | 25 |
| `n_layers` | Number of transformer blocks | 12 | 24 | 36 | 48 |
| `drop_rate` | Dropout probability | 0.1 | 0.1 | 0.1 | 0.1 |
| `qkv_bias` | Include bias in Q/K/V projections | False | False | False | False |

**Table: GPT-2 model size configurations**

The `head_dim` is computed as `emb_dim / n_heads`, resulting in 64 dimensions per head for GPT2-124M. Setting `qkv_bias=False` is standard for modern LLMs, though the original GPT-2 weights use `qkv_bias=True` [ch04/01_main-chapter-code/ch04.ipynb:148]().

Sources: [ch04/01_main-chapter-code/ch04.ipynb:119-149](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:196-213]()

---

## Transformer Block Components

The `TransformerBlock` implements the core repeating unit of the architecture, containing attention and feed-forward sublayers with residual connections and layer normalization. For details, see [Transformer Block Components](#5.2).

### TransformerBlock Structure

```mermaid
graph TB
    input["x<br/>shape: batch × num_tokens × emb_dim"]
    
    input --> shortcut1["shortcut = x"]
    input --> norm1["norm1(x)<br/>LayerNorm"]
    norm1 --> att["att(x)<br/>MultiHeadAttention"]
    att --> drop1["drop_shortcut(x)"]
    drop1 --> add1["x + shortcut"]
    shortcut1 --> add1
    
    add1 --> shortcut2["shortcut = x"]
    add1 --> norm2["norm2(x)<br/>LayerNorm"]
    norm2 --> ff["ff(x)<br/>FeedForward"]
    ff --> drop2["drop_shortcut(x)"]
    drop2 --> add2["x + shortcut"]
    shortcut2 --> add2
    
    add2 --> output["output"]
```

**Diagram: TransformerBlock forward pass with Pre-LN architecture**

This uses pre-layer normalization (Pre-LN), where `LayerNorm` is applied before the attention/feed-forward sublayers rather than after. Pre-LN improves training stability for deep models.

Sources: [ch04/01_main-chapter-code/ch04.ipynb](), [ch04/01_main-chapter-code/exercise-solutions.ipynb:369-399]()

### LayerNorm Implementation

The `LayerNorm` class normalizes activations across the feature dimension:

```mermaid
graph LR
    x["x<br/>batch × seq × emb_dim"] --> mean["mean = x.mean(dim=-1)<br/>batch × seq × 1"]
    x --> var["var = x.var(dim=-1)<br/>batch × seq × 1"]
    
    mean --> sub["x - mean"]
    var --> sqrt["sqrt(var + eps)"]
    
    sub --> div["(x - mean) / sqrt(var + eps)"]
    sqrt --> div
    
    div --> scale["norm_x * scale"]
    scale_param["scale<br/>nn.Parameter<br/>shape: emb_dim"] --> scale
    
    scale --> shift["norm_x + shift"]
    shift_param["shift<br/>nn.Parameter<br/>shape: emb_dim"] --> shift
    
    shift --> output["output"]
```

**Diagram: LayerNorm computation with trainable scale and shift parameters**

Key implementation details:
- `eps=1e-5` prevents division by zero [ch04/01_main-chapter-code/ch04.ipynb:528]()
- `unbiased=False` for variance computation matches GPT-2 training [ch04/01_main-chapter-code/ch04.ipynb:534]()
- `scale` and `shift` are learned per feature, initialized to 1 and 0 respectively [ch04/01_main-chapter-code/ch04.ipynb:529-530]()

The normalization centers each token's feature vector to mean 0 and variance 1, while `scale` and `shift` allow the model to learn optimal feature distributions. For more details, see [Transformer Block Components](#5.2).

Sources: [ch04/01_main-chapter-code/ch04.ipynb:525-537](), [ch04/01_main-chapter-code/ch04.ipynb:336-338]()

### GELU Activation

The Gaussian Error Linear Unit (GELU) activation is used instead of ReLU:

$$\text{GELU}(x) \approx 0.5 \cdot x \cdot \left(1 + \tanh\left[\sqrt{\frac{2}{\pi}} \cdot \left(x + 0.044715 \cdot x^3\right)\right]\right)$$

This approximation is computationally efficient and was used in the original GPT-2 training [ch04/01_main-chapter-code/ch04.ipynb:640-642](). For more details, see [Transformer Block Components](#5.2).

Sources: [ch04/01_main-chapter-code/ch04.ipynb:652-661](), [ch04/01_main-chapter-code/ch04.ipynb:628-633]()

### FeedForward Network

The `FeedForward` module implements a two-layer MLP with expansion:

```python
# Simplified structure (actual implementation in ch04/01_main-chapter-code/gpt.py)
FeedForward(
    Linear(emb_dim, 4 * emb_dim),  # Expansion layer
    GELU(),
    Linear(4 * emb_dim, emb_dim)   # Projection layer
)
```

The 4× expansion factor is standard across GPT models. For GPT2-124M with `emb_dim=768`, this creates a 3072-dimensional hidden layer [ch04/01_main-chapter-code/exercise-solutions.ipynb:119-125]().

Parameter counts per `TransformerBlock`:
- **FeedForward**: 4,722,432 parameters
- **MultiHeadAttention**: 2,360,064 parameters

The feed-forward network contains approximately 2× more parameters than the attention mechanism [ch04/01_main-chapter-code/exercise-solutions.ipynb:57-154](). For more details, see [Transformer Block Components](#5.2).

Sources: [ch04/01_main-chapter-code/exercise-solutions.ipynb:57-179]()

---

## Modern Architecture Variants

This section provides a high-level overview of modern LLM architectures. For detailed explanations of each, refer to their respective child pages.

### Llama3 Architecture

Llama3 modifies the base GPT architecture with several modern components. Key differences include the use of `RMSNorm` instead of `LayerNorm`, `SwiGLU` activation instead of `GELU`, `RoPE` for positional encoding, and `Grouped-Query Attention (GQA)` for efficiency. For a detailed explanation, see [Llama3 Architecture](#5.3).

| Component | GPT-2 | Llama3 |
|-----------|-------|--------|
| Normalization | LayerNorm | RMSNorm |
| Activation | GELU | SwiGLU |
| Position Encoding | Learned embeddings | RoPE (Rotary Position Embeddings) |
| Attention | Multi-Head Attention (MHA) | Grouped-Query Attention (GQA) |
| Context Extension | Fixed | RoPE frequency scaling |

**Table: Key architectural differences between GPT-2 and Llama3**

#### RMSNorm

RMSNorm (Root Mean Square Layer Normalization) simplifies LayerNorm by removing the mean centering. This reduces computation while maintaining training stability. Unlike LayerNorm, RMSNorm has no `shift` parameter.

```python
# RMSNorm formula (implemented in ch05/07_gpt_to_llama/)
norm_x = x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps)
output = norm_x * scale
```

#### SwiGLU Activation

SwiGLU replaces GELU in the feed-forward network. This gated mechanism requires two linear layers for the upward projection instead of one, changing the parameter count calculation.

```python
# SwiGLU structure (in Llama3Model)
gate = W_gate(x)  # Linear projection
up = W_up(x)      # Linear projection  
hidden = F.silu(gate) * up  # Element-wise gating
output = W_down(hidden)
```

#### Rotary Position Embeddings (RoPE)

RoPE replaces learned position embeddings by rotating key and query vectors based on position. RoPE enables better length extrapolation, allowing models to handle sequences longer than training length through frequency scaling.

```mermaid
graph LR
    q["queries<br/>batch × n_heads × seq × head_dim"] --> qrot["apply_rope(q, freqs_cis)"]
    k["keys<br/>batch × n_heads × seq × head_dim"] --> krot["apply_rope(k, freqs_cis)"]
    
    freqs["precompute_freqs_cis()<br/>seq × head_dim//2 × 2"] --> qrot
    freqs --> krot
    
    qrot --> attn["scaled_dot_product_attention"]
    krot --> attn
    v["values"] --> attn
    
    attn --> output["context"]
```

**Diagram: RoPE application in attention mechanism**

#### Grouped-Query Attention (GQA)

GQA reduces memory by sharing key/value projections across multiple query heads. This reduces KV cache size by 4× compared to standard MHA while maintaining similar performance.

```python
# GQA configuration (Llama3-8B)
n_heads = 32          # Number of query heads
n_kv_heads = 8        # Number of key/value heads
n_rep = n_heads // n_kv_heads  # 4 query heads per KV head
```

Sources: [ch05/07_gpt_to_llama/](), [ch04/04_gqa/](), [README.md:185-187]()

### Qwen3 Architecture

Qwen3 builds on Llama3's improvements with additional innovations, including Query/Key Normalization (QKNorm) and the use of Gated DeltaNet in some variants. It also supports Mixture-of-Experts (MoE). For a detailed explanation, see [Qwen3 Architecture](#5.4).

```mermaid
graph TB
    subgraph "Qwen3 Variants"
        Qwen3Base["Qwen3Model (Base)<br/>GQA + SwiGLU + RoPE + QKNorm"]
        Qwen3MoE["Qwen3MoEModel<br/>+ Mixture-of-Experts<br/>128 experts, top-8 routing"]
        Qwen3Next["Qwen3-Next<br/>+ Gated DeltaNet<br/>3:1 DeltaNet:Attention ratio"]
    end
    
    Qwen3Base --> Qwen3MoE
    Qwen3Base --> Qwen3Next
```

**Diagram: Qwen3 architecture family**

#### Query/Key Normalization (QKNorm)

QKNorm applies L2 normalization to queries and keys before attention. This improves training stability and replaces the traditional scaling factor in attention computation.

```python
# QKNorm in Qwen3 (ch05/11_qwen3/)
queries = l2norm(queries, dim=-1) / sqrt(head_dim)
keys = l2norm(keys, dim=-1)
```

#### Gated DeltaNet

Qwen3-Next uses Gated DeltaNet as a linear-attention alternative. Instead of computing O(n²) attention weights, it maintains a recurrent state. The hybrid architecture uses 3 DeltaNet layers for every 1 full attention layer, balancing efficiency and modeling capacity.

```python
# Simplified DeltaNet update (ch04/08_deltanet/)
S = x.new_zeros(batch, n_heads, head_dim, head_dim)  # Memory state

for t in range(num_tokens):
    S = S * alpha[t]  # Decay gate
    kv_mem = (S * k[t]).sum(dim=-2)
    delta = (v[t] - kv_mem) * beta[t]  # Update gate
    S = S + k[t] * delta  # Update state
    output[t] = (S * q[t]).sum(dim=-2)
```

Sources: [ch05/11_qwen3/](), [ch04/08_deltanet/README.md]()

### Gemma, Olmo and Tiny-Aya Architectures

The repository also includes standalone implementations of Gemma 3, Gemma 4, Olmo 3, and Tiny-Aya. These models feature their own distinctive normalization and attention details. For a detailed overview, see [Gemma, Olmo and Tiny-Aya Architectures](#5.7).

Sources: [ch05/12_gemma3/](), [ch05/13_olmo3/](), [ch05/17_gemma4/]()

---

## Architecture Extensions and Optimizations

This section provides a high-level overview of architecture extensions and optimizations. For detailed explanations, refer to their respective child pages.

### KV Cache for Inference Acceleration

The KV cache stores computed key and value tensors to avoid redundant computation during autoregressive generation. This significantly speeds up inference, especially for longer sequences. For more details, see [Architecture Extensions and Optimizations](#5.5).

```mermaid
graph LR
    subgraph "First Token"
        x1["x[0]"] --> q1["Q[0]"]
        x1 --> k1["K[0]"]
        x1 --> v1["V[0]"]
        
        q1 --> attn1["attention"]
        k1 --> cache_k["KV Cache<br/>keys: [K[0]]<br/>values: [V[0]]"]
        v1 --> cache_v["KV Cache"]
        cache_k --> attn1
        cache_v --> attn1
    end
    
    subgraph "Second Token"
        x2["x[1]"] --> q2["Q[1]"]
        x2 --> k2["K[1]"]
        x2 --> v2["V[1]"]
        
        q2 --> attn2["attention"]
        k2 --> update_k["KV Cache<br/>keys: [K[0], K[1]]<br/>values: [V[0], V[1]]"]
        v2 --> update_v["KV Cache"]
        update_k --> attn2
        update_v --> attn2
    end
```

**Diagram: KV cache accumulation during generation**

For a model with `n_layers` transformer blocks, the cache stores:

```
cache_size = n_layers × 2 × batch × n_heads × seq_len × head_dim × bytes_per_param
```

With GPT2-124M (12 layers, 12 heads, 64 head_dim, bf16 precision):
- At context length 1024: ~37 MB per batch item
- At context length 8192: ~295 MB per batch item

The speedup from KV caching increases with generation length. For GPT2-124M generating 50 tokens, speedup is approximately 68× on CPU and 137× with torch.compile [ch04/03_kv-cache/]().

Sources: [ch04/03_kv-cache/](), [README.md:167]()

### Mixture-of-Experts (MoE)

MoE replaces the standard feed-forward network with multiple expert networks and a routing mechanism. This allows models to scale up parameter count without a proportional increase in computational cost during inference. For more details, see [Architecture Extensions and Optimizations](#5.5).

```mermaid
graph TB
    x["x<br/>batch × seq × emb_dim"]
    
    x --> router["router(x)<br/>Linear → softmax<br/>output: batch × seq × n_experts"]
    x --> experts["experts<br/>ModuleList of FeedForward"]
    
    router --> topk["top_k(router_logits, k=2)<br/>select top-2 experts per token"]
    
    topk --> route1["expert_weights, expert_indices"]
    experts --> route1
    
    route1 --> combine["weighted sum of expert outputs"]
    
    combine --> output["output"]
```

**Diagram: MoE layer structure with top-k routing**

Example configuration (Qwen3-30B-A3B):
- Total experts: 128
- Active experts per token: 8
- Effective compute: ~3B active parameters per token (from 30B total)

The routing is learned during training. Load balancing losses encourage uniform expert utilization [ch04/07_moe/]().

Sources: [ch04/07_moe/](), [README.md:173]()

### Attention Mechanism Comparison

The repository explores various attention mechanisms beyond standard Multi-Head Attention (MHA) to optimize for memory and computational efficiency. These include Grouped-Query Attention (GQA), Multi-Head Latent Attention (MLA), Sliding Window Attention (SWA), and Gated DeltaNet. For a detailed comparison, see [Architecture Extensions and Optimizations](#5.5).

| Mechanism | Complexity | KV Cache Growth | Use Case |
|-----------|------------|-----------------|----------|
| Multi-Head Attention (MHA) | O(n²) | O(n) | Standard, full context |
| Grouped-Query Attention (GQA) | O(n²) | O(n / g) | Memory-efficient, g = group size |
| Multi-Head Latent Attention (MLA) | O(n²) | O(n × d_c / d) | DeepSeek, compressed KV |
| Sliding Window Attention (SWA) | O(n × w) | O(w) | Local context, w = window size |
| Gated DeltaNet | O(n) | O(1) | Linear attention, fixed memory |

**Table: Attention variants with computational and memory characteristics**

- **GQA** [ch04/04_gqa/](): Shares K/V across query head groups, reducing cache by 4-8×
- **MLA** [ch04/05_mla/](): Projects K/V to low-rank space before caching
- **SWA** [ch04/06_swa/](): Each token only attends to w previous tokens
- **DeltaNet** [ch04/08_deltanet/](): Recurrent state update, no quadratic attention matrix

Sources: [ch04/04_gqa/](), [ch04/05_mla/](), [ch04/06_swa/](), [ch04/08_deltanet/](), [ch04/README.md:18-30]()

---

## Weight Loading and Model Conversion

This section provides an overview of how pretrained weights are loaded and how models can be converted between different architectures. For detailed procedures, see [Weight Loading and Model Conversion](#5.6).

### Loading Pretrained Weights from HuggingFace

The repository provides utilities to load pretrained weights into custom architecture implementations, often involving downloading `.safetensors` files and mapping their parameter names to the custom model's structure.

```mermaid
graph TB
    hf["HuggingFace Hub<br/>.safetensors files"]
    
    hf --> download["download_and_load_gpt2()<br/>or load_safetensors()"]
    
    download --> params["params dict<br/>parameter name → tensor"]
    
    params --> mapping["Parameter name mapping<br/>HF format → custom format"]
    
    mapping --> assign["load_weights_into_gpt()<br/>Assign to model.state_dict()"]
    
    model["GPTModel / Llama3Model / Qwen3Model"] --> assign
    
    assign --> loaded["Model with pretrained weights"]
```

**Diagram: Weight loading pipeline from HuggingFace to custom models**

### GPT-2 Weight Conversion

Example parameter mapping for GPT-2 [ch05/01_main-chapter-code/]():

| HuggingFace Name | Custom Model Name | Shape |
|------------------|-------------------|-------|
| `wte.weight` | `tok_emb.weight` | [50257, 768] |
| `wpe.weight` | `pos_emb.weight` | [1024, 768] |
| `h.0.ln_1.weight` | `trf_blocks.0.norm1.scale` | [768] |
| `h.0.attn.c_attn.weight` | Split into `W_query`, `W_key`, `W_value` | [768, 2304] → 3×[768, 768] |
| `h.0.mlp.c_fc.weight` | `trf_blocks.0.ff.layers.0.weight` | [768, 3072] |

**Table: Example parameter name mappings between HuggingFace and custom implementation**

The `c_attn.weight` tensor contains concatenated Q, K, V weights that must be split during loading [ch05/02_alternative_weight_loading/]().

Sources: [ch05/02_alternative_weight_loading/](), [README.md:176]()

### Architecture Conversion: GPT to Llama

Converting a GPT architecture to Llama involves replacing several core components, including normalization layers, positional embeddings, activation functions, and attention mechanisms. This process is detailed in [Weight Loading and Model Conversion](#5.6).

1. **Replace `LayerNorm` with `RMSNorm`** in all normalization layers
2. **Replace learned position embeddings with RoPE**:
   ```python
   # Remove: self.pos_emb = nn.Embedding(context_length, emb_dim)
   # Add: self.rope = RoPE(head_dim, context_length)
   ```
3. **Replace `GELU` with `SwiGLU` in FeedForward**:
   ```python
   # Change from: Linear → GELU → Linear
   # To: (W_gate, W_up) → SiLU(gate) * up → W_down
   ```
4. **Replace `MultiHeadAttention` with `GroupedQueryAttention`**
5. **Update configuration parameters**:
   ```python
   config.update({
       "qkv_bias": True,  # Llama uses bias
       "n_kv_heads": 8,   # For GQA (if n_heads=32)
   })
   ```

The step-by-step conversion is documented in [ch05/07_gpt_to_llama/]() with intermediate verification at each step.

Sources: [ch05/07_gpt_to_llama/](), [README.md:181-182]()

### Weight Format Conversion

The repository supports loading from multiple weight formats, including OpenAI's TensorFlow checkpoints, HuggingFace `safetensors`, and standard PyTorch checkpoints. Memory-efficient loading techniques are employed for large models.

```python
# From OpenAI's TensorFlow checkpoints (ch05/02_alternative_weight_loading/)
settings, params = download_and_load_gpt2(model_size="124M", models_dir="gpt2")

# From HuggingFace safetensors (ch05/07_gpt_to_llama/)  
from safetensors.torch import load_file
weights = load_file("model.safetensors")

# From PyTorch checkpoint (ch05/01_main-chapter-code/)
model.load_state_dict(torch.load("model.pth", weights_only=True))
```

Memory-efficient loading for large models uses `weights_only=True` and loads parameters directly to target device without duplicating in CPU memory [ch05/08_memory_efficient_weight_loading/]().

Sources: [ch05/02_alternative_weight_loading/](), [ch05/08_memory_efficient_weight_loading/](), [README.md:176-183]()

---

