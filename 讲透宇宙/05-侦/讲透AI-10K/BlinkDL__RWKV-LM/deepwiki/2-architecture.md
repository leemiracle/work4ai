<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-formula.png](RWKV-formula.png)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the RWKV model architecture, explaining its core design principles and how the major components fit together. For detailed comparisons with transformers, see [RWKV vs. Transformers](#2.1). For deep dives into specific mechanisms, see [WKV Operation](#2.2), [Time-Mixing and Channel-Mixing](#2.3), and [State Management](#2.4). For version-specific implementations, see [Model Implementations](#3).

## Design Philosophy

RWKV (Receptance Weighted Key Value) is a neural network architecture that achieves transformer-level language modeling performance while maintaining the efficiency characteristics of RNNs. The fundamental innovation is replacing quadratic-complexity attention mechanisms with linear-complexity recurrent operations.

**Key architectural principles:**

| Principle | Implementation | Benefit |
|-----------|---------------|---------|
| Linear complexity | Time-decay channels instead of attention matrix | O(T) time and memory vs O(T²) |
| Constant memory | Fixed-size recurrent state | No growing KV cache |
| Parallelizable training | Data-independent time-decay | GPU-friendly training like transformers |
| Sequential inference | RNN-mode token-by-token generation | O(1) memory per token during inference |

The architecture is a "meta-in-context learner" [README.md:11](), test-time-training its state on context via in-context gradient descent at every token. It incorporates token-shift mixing, custom initialization strategies, and highly optimized CUDA kernels for the core WKV operation.

**Sources:** [README.md:1-13](), [README.md:47-54]()

## High-Level Model Structure

```mermaid
graph TB
    subgraph "RWKV Model Structure (Code Entities)"
        Input["Input Token IDs<br/>[B, T]"]
        Emb["emb.weight<br/>[V, C]"]
        LN0["blocks.0.ln0<br/>(LayerNorm)"]
        
        subgraph "Block Stack"
            B0["blocks.0<br/>(Block)"]
            B1["blocks.1<br/>(Block)"]
            Bdots["..."]
            BN["blocks.n_layer-1<br/>(Block)"]
        end
        
        LNOut["ln_out<br/>(LayerNorm)"]
        Head["head.weight<br/>[V, C]"]
        Output["Logits<br/>(torch.tensor)"]
    end
    
    Input --> Emb
    Emb --> LN0
    LN0 --> B0
    B0 --> B1
    B1 --> Bdots
    Bdots --> BN
    BN --> LNOut
    LNOut --> Head
    Head --> Output
```

The RWKV model follows a standard architecture with three main components:

1. **Embedding layer** (`emb.weight`): Maps token IDs to dense vectors [RWKV-v7/train_temp/README.md:69]().
2. **Block stack** (`blocks.0` through `blocks.n_layer-1`): Sequential processing layers.
3. **Output head** (`head.weight`): Projects to vocabulary logits [RWKV-v7/train_temp/README.md:110]().

Each block contains two primary sub-layers that operate in sequence with residual connections.

**Sources:** [RWKV-v7/train_temp/README.md:67-110](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:160-178]()

## RWKV Block Architecture

```mermaid
graph TB
    subgraph "RWKV Block (rwkv7_train_simplified.py)"
        X_in["x<br/>(input)"]
        
        subgraph "Time-Mixing Path"
            LN1["ln1<br/>(LayerNorm)"]
            ATT["att<br/>(RWKV_Tmix_x070)"]
        end
        
        X_mid["x + att(ln1(x))<br/>(Residual)"]
        
        subgraph "Channel-Mixing Path"
            LN2["ln2<br/>(LayerNorm)"]
            FFN["ffn<br/>(RWKV_Cmix_x070)"]
        end
        
        X_out["x + ffn(ln2(x))<br/>(Residual)"]
    end
    
    X_in --> LN1
    LN1 --> ATT
    X_in --> X_mid
    ATT --> X_mid
    X_mid --> LN2
    LN2 --> FFN
    X_mid --> X_out
    FFN --> X_out
```

Each RWKV block implements a PreLN (Pre-LayerNorm) architecture:

1. **Time-Mixing Layer** (`att`): Processes information across the time dimension using the `RWKV_Tmix_x070` class [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-158]().
2. **Channel-Mixing Layer** (`ffn`): Processes information across the channel dimension using the `RWKV_Cmix_x070` class [RWKV-v7/train_temp/rwkv7_train_simplified.py:170-174]().

RWKV-7 specifically recommends `PreLN LayerNorm` instead of `RMSNorm` to facilitate better initial state management [README.md:48]().

**Sources:** [README.md:48-50](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:170-178]()

## Time-Mixing Layer Components

The time-mixing layer implements the core RWKV mechanism, specifically the `WKV` operation. In RWKV-7, this involves complex parameterizations for time-decay and gating.

- **Token-shift mixing**: Uses `time_shift` to interpolate the current token with the previous token using learnable parameters like `x_r`, `x_w`, `x_k`, `x_v`, `x_a`, and `x_g` [RWKV-v7/train_temp/rwkv7_train_simplified.py:83-88]().
- **Projections**: Generates receptance (`receptance`), key (`key`), and value (`value`) vectors [RWKV-v7/train_temp/rwkv7_train_simplified.py:135-137]().
- **WKV Operation**: In RWKV-7, this is computed via `WindBackstepping` (or `RUN_CUDA_RWKV7g`) which handles the linear recurrence efficiently [RWKV-v7/train_temp/rwkv7_train_simplified.py:39-64]().

**Sources:** [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-158](), [RWKV-v7/train_temp/README.md:75-100]()

## Channel-Mixing Layer Components

The channel-mixing layer is analogous to a feed-forward network but incorporates RWKV's token-shift mechanism:

1. **Token-shift mixing**: Interpolates between current and previous tokens using `x_k` [RWKV-v7/train_temp/README.md:104]().
2. **Projections**: `key.weight` expands the hidden dimension, and `value.weight` projects it back [RWKV-v7/train_temp/README.md:105-106]().
3. **Activation**: Typically uses a non-linear activation function (like squared ReLU) on the key projection.

**Sources:** [RWKV-v7/train_temp/README.md:102-106](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:170-174]()

## WKV Operation and State Evolution

The WKV operation is the core recurrent mechanism. In RWKV-7, this is formalized as a "Wind Backstepping" operation.

- **w (time_decay)**: Channel-wise decay factor, parameterized in RWKV-7 using `w0`, `w1`, and `w2` LoRA-style weights [RWKV-v7/train_temp/rwkv7_train_simplified.py:112-114]().
- **k (key)**: Strength of current token in memory.
- **v (value)**: Content to remember, often modified by `v_first` residuals in v7 [RWKV-v7/train_temp/rwkv7_train_simplified.py:147-154]().
- **r (receptance)**: Output gate controlling how much of the recurrent state is emitted.

The state evolves as an exponential moving average, allowing the model to selectively remember important information with trainable decay rates per channel.

**Sources:** [RWKV-v7/train_temp/rwkv7_train_simplified.py:39-64](), [README.md:9-11]()

## Dual Computation Modes

RWKV supports two distinct computation modes that are mathematically equivalent:

### GPT Mode (Parallel)
- Processes entire sequences in parallel during training.
- Complexity: O(T) for sequence length T.
- Implementation: `rwkv_v7_demo.py` [README.md:108]().

### RNN Mode (Sequential)
- Processes one token at a time with a fixed-size state.
- Complexity: O(1) time and constant memory per token.
- Implementation: `rwkv_v7_demo_rnn.py` [README.md:110]().

**Hybrid Strategy**: Use parallel mode for prefilling context and RNN mode for token generation. This is demonstrated in `rwkv_v7_demo_fast.py` [README.md:112]().

## Version Evolution Overview

| Version | Key Features | Implementation Reference |
|---------|-------------|--------------------------|
| **v4neo** | Production model with BFloat16 support | [README.md:114]() |
| **v5/v6** | Multi-head support, WKV6 kernels | [README.md:102]() |
| **v7** | "Goose", linear-time, value residuals | [README.md:9](), [RWKV-v7/train_temp/README.md:1]() |
| **v8** | ROSA (Rapid Online Suffix Automaton) | [README.md:68-72]() |

**Sources:** [README.md:1-117](), [RWKV-v7/train_temp/README.md:1-63]()

## Initialization and Stability

RWKV-7 uses a specific initialization and training strategy to ensure stability ("spike-free"):
- **Initialization**: Different strategies for each parameter (e.g., `ortho_init` for LoRA weights) [RWKV-v7/train_temp/rwkv7_train_simplified.py:89-101]().
- **Weight Decay**: Only apply to large matrix parameters (projections) [README.md:49]().
- **LayerNorm**: Uses PreLN LayerNorm [README.md:48]().

**Sources:** [README.md:47-54](), [RWKV-v7/train_temp/README.md:67-110]()

---

