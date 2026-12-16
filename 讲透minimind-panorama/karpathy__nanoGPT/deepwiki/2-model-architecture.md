<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 2 Model Architecture · fetched 2026-11-26 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)

</details>



This document details the architecture of the GPT (Generative Pre-trained Transformer) model as implemented in nanoGPT. The implementation closely follows the original GPT-2 design, prioritizing simplicity and readability while maintaining performance. For information about training the model, see [Training System](#3).

## Model Components Overview

The nanoGPT architecture consists of a standard transformer-based language model with the following key components. This diagram uses code entity names from [model.py]():

**Diagram: GPT Forward Pass with Code Entities**
```mermaid
graph TD
    Input["idx: Input Token IDs<br/>(batch, seq_len)"] --> WTE["self.transformer.wte<br/>Token Embedding"]
    Pos["pos: Position Indices<br/>torch.arange(0, t)"] --> WPE["self.transformer.wpe<br/>Position Embedding"]
    WTE --> Sum["tok_emb + pos_emb"]
    WPE --> Sum
    Sum --> Drop["self.transformer.drop<br/>Dropout"]
    Drop --> Blocks["self.transformer.h<br/>nn.ModuleList of Block"]
    Blocks --> LNF["self.transformer.ln_f<br/>LayerNorm"]
    LNF --> LMHead["self.lm_head<br/>nn.Linear"]
    LMHead --> Output["logits, loss<br/>(batch, seq_len, vocab_size)"]

    subgraph "Block (lines 94-106)"
        BInput["x"] --> LN1["self.ln_1<br/>LayerNorm"]
        LN1 --> Attn["self.attn<br/>CausalSelfAttention"]
        Attn --> Res1["x + attn_output"]
        BInput --> Res1
        Res1 --> LN2["self.ln_2<br/>LayerNorm"]
        LN2 --> MLP["self.mlp<br/>MLP"]
        MLP --> Res2["x + mlp_output"]
        Res1 --> Res2
    end
```

Sources: [model.py:118-193](), [model.py:94-106]()

## Core Components

### GPTConfig

The `GPTConfig` class defines the hyperparameters that control the model structure:

```mermaid
classDiagram
    class GPTConfig {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_head: int
        +n_embd: int
        +dropout: float
        +bias: bool
    }
```

Key configuration parameters:
- `block_size`: Maximum sequence length (default: 1024)
- `vocab_size`: Size of the vocabulary (default: 50304)
- `n_layer`: Number of transformer blocks (default: 12)
- `n_head`: Number of attention heads (default: 12)
- `n_embd`: Embedding dimension (default: 768)
- `dropout`: Dropout probability (default: 0.0)
- `bias`: Whether to use bias in linear layers and LayerNorms (default: True)

Sources: [model.py:108-116]()

### GPT Model

The `GPT` class is the main model implementation. It contains:

**Diagram: GPT Class Hierarchy**
```mermaid
classDiagram
    class GPT {
        +config: GPTConfig
        +transformer: nn.ModuleDict
        +lm_head: nn.Linear
        +forward(idx, targets)
        +generate(idx, max_new_tokens, temperature, top_k)
        +from_pretrained(model_type)
        +configure_optimizers()
        +estimate_mfu()
        +crop_block_size()
        +get_num_params()
    }
    
    GPT -- "1" GPTConfig : uses
    GPT *-- "n_layer" Block : contains
    
    class Block {
        +ln_1: LayerNorm
        +attn: CausalSelfAttention
        +ln_2: LayerNorm
        +mlp: MLP
        +forward(x)
    }
    
    Block *-- "1" CausalSelfAttention : contains
    Block *-- "1" MLP : contains
    
    class CausalSelfAttention {
        +c_attn: nn.Linear
        +c_proj: nn.Linear
        +attn_dropout: nn.Dropout
        +resid_dropout: nn.Dropout
        +n_head: int
        +n_embd: int
        +flash: bool
        +forward(x)
    }
    
    class MLP {
        +c_fc: nn.Linear
        +gelu: nn.GELU
        +c_proj: nn.Linear
        +dropout: nn.Dropout
        +forward(x)
    }
    
    class LayerNorm {
        +weight: Parameter
        +bias: Parameter or None
        +forward(input)
    }
    
    Block *-- "2" LayerNorm : contains
```

The `self.transformer` module dictionary ([model.py:126-132]()) contains:
- `wte`: Token embedding table (`nn.Embedding(vocab_size, n_embd)`)
- `wpe`: Position embedding table (`nn.Embedding(block_size, n_embd)`)
- `drop`: Dropout layer applied to sum of embeddings
- `h`: `nn.ModuleList` of `Block` objects (length `n_layer`)
- `ln_f`: Final `LayerNorm` before language model head

The `self.lm_head` ([model.py:133]()) is an `nn.Linear` layer that projects from `n_embd` to `vocab_size`. It shares weights with `self.transformer.wte` through weight tying ([model.py:138]()).

Sources: [model.py:118-148](), [model.py:18-27](), [model.py:29-76](), [model.py:78-92](), [model.py:94-106]()

## Forward Pass

The forward pass of the GPT model follows these steps:

```mermaid
sequenceDiagram
    participant Input as Input Tokens
    participant Embed as Embeddings
    participant Blocks as Transformer Blocks
    participant LN as Layer Norm
    participant Head as LM Head
    participant Output as Output Logits/Loss
    
    Input->>Embed: Token IDs (b, t)
    Note over Embed: Get token embeddings (b, t, n_embd)
    Note over Embed: Get position embeddings (t, n_embd)
    Embed->>Embed: token_emb + position_emb
    Embed->>Blocks: x = embedded tokens
    loop For each transformer block
        Blocks->>Blocks: x = x + attn(ln_1(x))
        Blocks->>Blocks: x = x + mlp(ln_2(x))
    end
    Blocks->>LN: Final hidden states
    LN->>Head: Normalized hidden states
    alt Training mode
        Head->>Output: Compute logits for all positions
        Output->>Output: Calculate cross-entropy loss
    else Inference mode
        Head->>Output: Compute logits only for last position
    end
```

Sources: [model.py:170-193]()

## Transformer Block

Each transformer block contains:

```mermaid
graph TD
    A["Input (x)"] --> B["Layer Norm 1"]
    B --> C["Self-Attention"]
    C --> D["Residual Connection"]
    A --> D
    D --> E["Layer Norm 2"]
    E --> F["MLP"]
    F --> G["Residual Connection"]
    D --> G
    G --> H["Output"]
```

The residual connections are implemented as simple additions: `x = x + self.attn(self.ln_1(x))` and `x = x + self.mlp(self.ln_2(x))`.

Sources: [model.py:94-106]()

## Attention Mechanism

The causal self-attention mechanism is implemented in the `CausalSelfAttention` class:

**Diagram: CausalSelfAttention Forward Pass**
```mermaid
graph TD
    Input["x: (B, T, C)"] --> CAttn["self.c_attn(x)<br/>nn.Linear projection"]
    CAttn --> Split["split(self.n_embd, dim=2)"]
    Split --> Q["q: (B, T, n_embd)"]
    Split --> K["k: (B, T, n_embd)"]
    Split --> V["v: (B, T, n_embd)"]
    Q --> QReshape["reshape to (B, n_head, T, head_size)"]
    K --> KReshape["reshape to (B, n_head, T, head_size)"]
    V --> VReshape["reshape to (B, n_head, T, head_size)"]
    
    QReshape --> FlashCheck{self.flash?}
    KReshape --> FlashCheck
    VReshape --> FlashCheck
    
    FlashCheck -->|"True (PyTorch >= 2.0)"| FlashAttn["F.scaled_dot_product_attention<br/>is_causal=True"]
    FlashCheck -->|"False"| ManualAttn["Manual attention computation"]
    
    subgraph "Manual Attention (lines 67-71)"
        ManualAttn --> Scores["att = (q @ k.transpose) * scale"]
        Scores --> Mask["masked_fill with self.bias"]
        Mask --> Softmax["F.softmax(att, dim=-1)"]
        Softmax --> AttnDrop["self.attn_dropout(att)"]
        AttnDrop --> Values["y = att @ v"]
    end
    
    FlashAttn --> YOut["y: (B, n_head, T, head_size)"]
    Values --> YOut
    YOut --> Transpose["transpose and reshape<br/>to (B, T, C)"]
    Transpose --> CProj["self.c_proj(y)<br/>output projection"]
    CProj --> ResidDrop["self.resid_dropout"]
    ResidDrop --> Output["output: (B, T, C)"]
```

The implementation has two paths ([model.py:62-72]()):
1. **Fast path**: Using PyTorch's `torch.nn.functional.scaled_dot_product_attention` if available (PyTorch ≥ 2.0). Flash Attention availability is detected with `hasattr(torch.nn.functional, 'scaled_dot_product_attention')` ([model.py:45]()).
2. **Manual path**: Explicit implementation with causal masking using a registered buffer `self.bias` ([model.py:49-50]()).

The attention head size is computed as `head_size = n_embd // n_head` ([model.py:295]()).

Sources: [model.py:29-76](), [model.py:52-76]()

## MLP (Feedforward Network)

The Multi-Layer Perceptron in each transformer block:

```mermaid
graph TD
    A["Input (x)"] --> B["Projection to 4x dimension (c_fc)"]
    B --> C["GELU Activation"]
    C --> D["Projection back to original dimension (c_proj)"]
    D --> E["Dropout"]
    E --> F["Output"]
```

Sources: [model.py:78-92]()

## Text Generation

The `generate` method implements autoregressive text generation:

```mermaid
graph TD
    A["Starting sequence (idx)"] --> B["Loop for max_new_tokens"]
    B --> C["Truncate if exceeds block_size"]
    C --> D["Forward pass through model"]
    D --> E["Get logits for last position"]
    E --> F["Apply temperature scaling"]
    F --> G["Optional top-k filtering"]
    G --> H["Apply softmax to get probabilities"]
    H --> I["Sample next token from distribution"]
    I --> J["Append token to sequence"]
    J --> B
    B --> K["Return generated sequence"]
```

The generation process can be controlled with:
- `temperature`: Controls randomness (lower = more deterministic)
- `top_k`: Limits sampling to the top k most likely tokens

Sources: [model.py:305-330]()

## Model Variants and Loading

nanoGPT supports loading pretrained GPT-2 variants from OpenAI/HuggingFace using the `from_pretrained` classmethod ([model.py:206-261]()):

| Model Type  | Layers (`n_layer`) | Heads (`n_head`) | Embedding Dim (`n_embd`) | Parameters |
|-------------|-------------------|-----------------|-------------------------|------------|
| `gpt2`        | 12                | 12              | 768                     | 124M       |
| `gpt2-medium` | 24                | 16              | 1024                    | 350M       |
| `gpt2-large`  | 36                | 20              | 1280                    | 774M       |
| `gpt2-xl`     | 48                | 25              | 1600                    | 1558M      |

**Usage:**
```python
model = GPT.from_pretrained('gpt2-xl', override_args={'dropout': 0.1})
```

The loading process ([model.py:216-261]()):
1. Creates a `GPTConfig` with architecture parameters from `config_args` dict ([model.py:216-221]())
2. Forces `vocab_size=50257`, `block_size=1024`, `bias=True` to match OpenAI checkpoints ([model.py:222-225]())
3. Initializes a new `GPT` model with these parameters
4. Loads weights from HuggingFace's `GPT2LMHeadModel.from_pretrained()` ([model.py:238]())
5. Transposes Conv1D weights to match linear layer format ([model.py:245-254]())

The `crop_block_size` method ([model.py:195-204]()) allows reducing the context length of a loaded model.

Sources: [model.py:206-261](), [model.py:195-204]()

## Weight Initialization

The model applies custom weight initialization in `__init__` ([model.py:140-145]()):

Weights in the model are initialized as follows:
- **Linear layers**: Normal distribution with `mean=0.0, std=0.02` ([model.py:164]())
- **Embeddings**: Normal distribution with `mean=0.0, std=0.02` ([model.py:168]())
- **Biases**: Initialized to zero ([model.py:166]())
- **Residual projection layers**: Special scaled initialization with `std=0.02/math.sqrt(2 * config.n_layer)` for parameters ending in `c_proj.weight` ([model.py:143-145]())

This scaled initialization for residual projections follows the GPT-2 paper and helps stabilize training in deep networks by accounting for the accumulation of residual connections.

Sources: [model.py:140-146](), [model.py:162-169]()

## Performance Optimization

nanoGPT implements several optimizations:
1. Weight tying between token embeddings and the language model head
2. Optional Flash Attention for faster attention computation
3. Optimization of inference by computing logits only for the last position during generation
4. Model Flops Utilization (MFU) estimation for monitoring training efficiency

Sources: [model.py:138](), [model.py:44-65](), [model.py:189-191](), [model.py:289-303]()

---

