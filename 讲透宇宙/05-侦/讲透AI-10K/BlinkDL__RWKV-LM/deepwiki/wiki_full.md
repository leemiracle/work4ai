# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [RWKV-eval.png](RWKV-eval.png)
- [RWKV-eval2.png](RWKV-eval2.png)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-vs-MHA.png](RWKV-vs-MHA.png)

</details>



## Purpose and Scope

This document provides a high-level introduction to the RWKV-LM repository, which implements the RWKV (Receptance Weighted Key Value) language model architecture. RWKV is a novel RNN architecture that achieves transformer-level performance while maintaining linear time and memory complexity during inference and training.

This overview covers:
- The core architectural innovation that distinguishes RWKV from traditional transformers.
- The repository's multi-version structure (v4 through v8).
- Main system components and their relationships.
- Guidance on which version to use for different purposes.

**Sources:** [README.md:1-64](), [RWKV-v7/train_temp/README.md:1-61]()

## Core Innovation: Linear Complexity RNN

RWKV fundamentally differs from transformer architectures by replacing quadratic-complexity attention mechanisms with linear-complexity recurrent operations. The key innovation is achieving transformer-like performance while maintaining $O(T)$ time complexity and $O(1)$ memory requirements per token during inference (no KV cache required).

### Complexity Comparison

| Aspect | Traditional Transformers | RWKV |
|--------|-------------------------|------|
| Time Complexity | $O(T^2)$ | $O(T)$ |
| Memory per Token | $O(T)$ (KV cache grows) | $O(1)$ (fixed state) |
| Training Parallelization | ✓ Yes | ✓ Yes |
| Inference Mode | Attention-based | RNN-based or hybrid |
| Context Length Scaling | Quadratic cost | Linear cost |

RWKV achieves this through its core WKV (Weighted Key-Value) operation, which maintains a fixed-size recurrent state that encodes context information. As stated in the README, RWKV-7 is a "meta-in-context learner," test-time-training its state on the context via in-context gradient descent at every token. [README.md:9-11]()

**Sources:** [README.md:1-13](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-64]()

## Repository Version Landscape

The repository contains multiple RWKV versions, each building upon previous iterations with architectural improvements and optimized CUDA kernels.

### Model Evolution Roadmap

```mermaid
graph TB
    subgraph Versions["RWKV Model Versions"]
        v4["RWKV-v4<br/>Basic WKV<br/>GPT class"]
        v4neo["RWKV-v4neo<br/>WKV5 CUDA<br/>BFloat16 support"]
        v5["RWKV-v5<br/>Multi-head<br/>WKV6/WKV6state"]
        v7["RWKV-v7 Goose/Heron<br/>Wind backstepping<br/>WKV7 CUDA<br/>x070 architecture"]
        v8["RWKV-v8 Heron<br/>ROSA integration<br/>Community extensions"]
    end
    
    subgraph Status["Current Status"]
        recommended["Recommended:<br/>v7 for production<br/>v8 for research"]
        legacy["Legacy:<br/>v4, v4neo<br/>for reference"]
    end
    
    v4 --> v4neo
    v4neo --> v5
    v5 --> v7
    v7 --> v8
    
    v7 --> recommended
    v4 --> legacy
    v4neo --> legacy
    
    style v7 stroke-width:3px
    style v8 stroke-width:3px
```

### Version Selection Guide

| Version | Status | Use Case | Key Features |
|---------|--------|----------|-------------|
| **RWKV-v7** | **Recommended** | Production training and inference | Strongest linear-time RNN; Wind backstepping; stable training. [README.md:9-11]() |
| RWKV-v8 | Research | Experimental features | ROSA (Rapid Online Suffix Automaton) integration. [README.md:68-72]() |
| RWKV-v5 | Maintained | Compatibility | Multi-head support; Eagle/Finch variants. [README.md:102-103]() |
| RWKV-v4neo | Legacy | Reference | Production-ready with BFloat16 optimization. |
| RWKV-v4 | Legacy | Historical | Original implementation. |

**Sources:** [README.md:9-13](), [README.md:68-72](), [RWKV-v7/train_temp/README.md:51-54]()

## Repository Structure Overview

The repository is organized by model version, with each version containing its own training scripts, model definitions, and CUDA kernels.

```mermaid
graph TB
    subgraph repo["RWKV-LM Repository"]
        readme["README.md<br/>Main documentation"]
        
        subgraph v7dir["RWKV-v7/"]
            v7train["train_temp/<br/>Reference Training scripts"]
            v7demo["Demo scripts:<br/>rwkv_v7_demo.py<br/>rwkv_v7_demo_rnn.py"]
            v7simple["rwkv7_train_simplified.py"]
        end
        
        subgraph v5dir["RWKV-v5/"]
            v5train["train.py<br/>Training pipeline"]
            v5demo["rwkv_v6_demo.py"]
        end
        
        subgraph v4neodir["RWKV-v4neo/"]
            v4train["train.py"]
        end
    end
    
    readme --> v7dir
    readme --> v5dir
    readme --> v4neodir
```

**Sources:** [README.md:106-117](), [RWKV-v7/train_temp/README.md:1-35]()

## Main System Components

### Training Pipeline

The training infrastructure is built on PyTorch Lightning (version 1.9.5 is strictly required) and supports DeepSpeed integration. [README.md:120-126]()

**Critical Training Principles:**
1. **PreLN LayerNorm:** RWKV uses PreLN LayerNorm instead of RMSNorm to facilitate better initial states. [README.md:47-48]()
2. **Selective Weight Decay:** Weight decay must only be applied to large matrix parameters (projections) such as `emb.weight`, `receptance.weight`, `key.weight`, `value.weight`, `output.weight`, and `head.weight`. [RWKV-v7/train_temp/README.md:65-110]()
3. **Initialization:** Custom "fancy initialization" is required for stability. [README.md:50-54]()

**Sources:** [README.md:37-54](), [RWKV-v7/train_temp/README.md:1-54]()

### Model Architecture Components (RWKV-v7)

The following diagram maps high-level architectural components to their specific code entities and weight names used in `RWKV-v7`.

```mermaid
graph TB
    subgraph model["RWKV-v7 Architecture (Code Entity Space)"]
        emb["emb.weight<br/>[vocab_size, n_embd]"]
        
        subgraph blocks["Block Modules (L layers)"]
            direction TB
            ln1["blocks.*.ln1<br/>Pre-Attention LN"]
            
            subgraph att["Time-Mixing (RWKV_Tmix_x070)"]
                tm_params["x_r, x_w, x_k, x_v, x_a, x_g<br/>Time-shift mix parameters"]
                wkv_kern["WindBackstepping.apply<br/>(WKV7 CUDA Kernel)"]
                proj_qkv["receptance, key, value<br/>Linear projections"]
                lnx["blocks.*.att.ln_x<br/>GroupNorm(H, C)"]
            end
            
            ln2["blocks.*.ln2<br/>Pre-FFN LN"]
            
            subgraph ffn["Channel-Mixing (RWKV_CMix_x070)"]
                ffn_k["blocks.*.ffn.key.weight"]
                ffn_v["blocks.*.ffn.value.weight"]
            end
        end
        
        head["head.weight<br/>Output projection"]
    end
    
    emb --> ln1
    ln1 --> att
    att --> ln2
    ln2 --> ffn
    ffn --> head
    
    wkv_kern -.-> |accelerates| att
```

**Sources:** [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145](), [RWKV-v7/train_temp/README.md:67-110]()

### CUDA Acceleration Space

The repository relies on custom CUDA kernels to achieve performance. The `WindBackstepping` class in RWKV-v7 interfaces directly with the compiled CUDA operators.

```mermaid
graph LR
    subgraph PythonSpace["Python (PyTorch)"]
        WBS["class WindBackstepping<br/>(torch.autograd.Function)"]
        R7G["RUN_CUDA_RWKV7g"]
    end
    
    subgraph CppSpace["C++ / CUDA"]
        WBS_CPP["cuda/wkv7_op_fp32.cpp<br/>(PyTorch Bindings)"]
        WBS_CU["cuda/wkv7_cuda_fp32.cu<br/>(Forward/Backward Kernels)"]
    end
    
    R7G --> WBS
    WBS --> WBS_CPP
    WBS_CPP --> WBS_CU
```

**Sources:** [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-64]()

### Inference Modes

RWKV supports multiple generation modes:
- **GPT Mode:** Parallelizable training/prefill ($O(T)$ for sequence). [README.md:108]()
- **RNN Mode:** Sequential generation with constant speed and VRAM ($O(1)$ per token). [README.md:110]()
- **Fast Mode:** Optimized implementation using both modes. [README.md:112]()

**Sources:** [README.md:27-31](), [README.md:106-112]()

## Getting Started

For training RWKV-7 on MiniPile:
1. Use Python 3.10+, Torch 2.5+, and CUDA 12.4+.
2. Ensure `pytorch-lightning==1.9.5` is installed.
3. Run `sh ./demo-training-prepare.sh` to generate initial weights.
4. Run `sh ./demo-training-run.sh` to start the training process.

**Sources:** [README.md:118-136](), [RWKV-v7/train_temp/README.md:1-35]()

---

# Page: Architecture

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

# Page: RWKV vs. Transformers

# RWKV vs. Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-ctxlen.png](RWKV-ctxlen.png)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-vs-MHA.png](RWKV-vs-MHA.png)

</details>



## Purpose and Scope

This page compares RWKV's architecture to traditional Transformer models, focusing on computational complexity, memory usage, and performance characteristics. It explains why RWKV achieves "Transformer-level LLM performance" while maintaining RNN-like efficiency properties.

For details on the WKV operation itself, see [2.2](). For information on RWKV's specific layer implementations, see [2.3](). For training and inference modes, see [5]().

## Fundamental Architecture Comparison

### Paradigm Overview

```mermaid
graph TB
    subgraph "Traditional Transformer"
        T_Input["Input Tokens<br/>(B, T, D)"]
        T_Attention["Multi-Head Attention<br/>O(T²·D) complexity<br/>O(T²) memory for KV-cache"]
        T_FFN["Feed-Forward Network<br/>O(T·D²) complexity"]
        T_Output["Output<br/>(B, T, D)"]
    end
    
    subgraph "RWKV Architecture"
        R_Input["Input Tokens<br/>(B, T, D)"]
        R_TimeMix["Time-Mixing (WKV)<br/>O(T·D) complexity<br/>O(D) memory per layer"]
        R_ChannelMix["Channel-Mixing<br/>O(T·D²) complexity"]
        R_Output["Output<br/>(B, T, D)"]
    end
    
    T_Input --> T_Attention
    T_Attention --> T_FFN
    T_FFN --> T_Output
    
    R_Input --> R_TimeMix
    R_TimeMix --> R_ChannelMix
    R_ChannelMix --> R_Output
    
    T_Attention -.replaced by.-> R_TimeMix
```

**Transformer Attention vs. RWKV Time-Mixing**

The key architectural difference lies in how models aggregate temporal information. Transformers use attention mechanisms that compute token-to-token similarities across the entire sequence, while RWKV uses the WKV (Weighted Key-Value) operation that processes tokens sequentially with data-independent decay.

Sources: [README.md:1-20](), [README.md:277-281]()

## Computational Complexity Analysis

### Time Complexity Comparison

| Operation | Transformer | RWKV | Advantage |
|-----------|-------------|------|-----------|
| **Attention/Time-Mixing** | O(T²·D) | O(T·D) | Linear vs. Quadratic |
| **Feed-Forward/Channel-Mix** | O(T·D²) | O(T·D²) | Same |
| **Total per Layer** | O(T²·D + T·D²) | O(T·D + T·D²) | RWKV scales linearly with T |
| **Inference (per token)** | O(T·D) | O(D) | Constant-time generation |

```mermaid
graph LR
    subgraph "Complexity Growth with Sequence Length T"
        direction TB
        
        T_Curve["Transformer Attention:<br/>O(T²·D)<br/>Quadratic growth"]
        R_Curve["RWKV Time-Mixing:<br/>O(T·D)<br/>Linear growth"]
        
        Small["Small T (128-512)<br/>Similar performance"]
        Medium["Medium T (1K-4K)<br/>RWKV advantage grows"]
        Large["Large T (8K+)<br/>RWKV significantly faster"]
    end
    
    Small --> Medium --> Large
    T_Curve -.grows faster.-> Large
    R_Curve -.scales better.-> Large
```

**Key Insight**: RWKV achieves O(T·D) complexity during training because the WKV operation can be parallelized across time steps using data-independent decay factors. During inference, RWKV achieves O(1) per-token complexity by maintaining a fixed-size hidden state.

Sources: [README.md:9](), [README.md:279-281](), [README.md:384]()

### Space Complexity Comparison

| Resource | Transformer | RWKV | Notes |
|----------|-------------|------|-------|
| **KV-Cache** | O(n_layers·T·D) | O(0) - None | RWKV has no KV-cache |
| **State Memory** | N/A | O(n_layers·D) | Fixed size, independent of T |
| **Peak Training VRAM** | Higher | Lower | No need to store attention matrices |
| **Inference VRAM Growth** | Linear with T | Constant | Critical for long sequences |

```mermaid
graph TB
    subgraph "Memory Usage During Inference"
        direction LR
        
        subgraph "Transformer KV-Cache"
            T_Short["T=1000<br/>~400MB"]
            T_Med["T=4000<br/>~1600MB"]
            T_Long["T=16000<br/>~6400MB"]
        end
        
        subgraph "RWKV State"
            R_Any["Any T<br/>~20MB<br/>(constant)"]
        end
    end
    
    T_Short --> T_Med --> T_Long
    
    Note["For 7B model<br/>32 layers × 4096 D<br/>fp16 precision"]
```

**Practical Benchmark**: RWKV-7 7.2B achieves over 145 tokens/s decoding speed at batch size 1 with constant VRAM, regardless of context length [README.md:28-31]().

Sources: [README.md:9](), [README.md:28-31](), [README.md:367-371]()

## Parallelizable Training vs. Sequential Inference

RWKV's unique characteristic is its **dual-mode capability**: trainable like a Transformer (parallel) but runnable like an RNN (sequential).

### Training Mode: GPT-Style Parallelization

```mermaid
graph LR
    subgraph "RWKV Training (GPT Mode)"
        direction TB
        T0["Token 0"] --> WKV0["WKV Forward"]
        T1["Token 1"] --> WKV1["WKV Forward"]
        T2["Token 2"] --> WKV2["WKV Forward"]
        T3["Token 3"] --> WKV3["WKV Forward"]
        
        WKV0 & WKV1 & WKV2 & WKV3 --> Loss["Compute Loss<br/>Backprop"]
        
        Note1["All tokens processed<br/>in parallel<br/>Data-independent decay"]
    end
```

In training mode, RWKV processes entire sequences in parallel because the time-decay factors are handled through custom CUDA kernels that parallelize the recurrence. This is exemplified in the `WindBackstepping` autograd function used in RWKV-7 training [RWKV-v7/train_temp/rwkv7_train_simplified.py:39-59]().

Sources: [README.md:279](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:39-59]()

### Inference Mode: RNN-Style Sequential Processing

```mermaid
graph LR
    subgraph "RWKV Inference (RNN Mode)"
        direction LR
        State0["State₀"] --> Process1["Process<br/>Token 1"]
        Process1 --> State1["State₁"]
        State1 --> Process2["Process<br/>Token 2"]
        Process2 --> State2["State₂"]
        State2 --> Process3["Process<br/>Token 3"]
        Process3 --> State3["State₃"]
        
        Note2["O(1) per token<br/>Constant memory<br/>No KV-cache"]
    end
```

In inference mode, RWKV operates as a true RNN. Each token only needs the previous hidden state, resulting in O(1) time and O(D) memory per token. The repository provides specific RNN-mode demos for each version, such as `rwkv_v7_demo_rnn.py` [README.md:110]().

Sources: [README.md:9](), [README.md:110](), [README.md:279]()

## The WKV Operation: Core Innovation

### Attention-Free Time-Mixing

Traditional attention computes a similarity matrix of size $T \times T$. RWKV replaces this with the WKV operation, which functions as a linear-time attention mechanism. In RWKV-7, this is further evolved into "meta-in-context learning," where the model test-time-trains its state via in-context gradient descent at every token [README.md:11]().

**Code Implementation Comparison**:
The `RWKV_Tmix_x070` class implements the time-mixing logic for RWKV-7 [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145](). Unlike Transformers that store a growing KV-cache, RWKV-7 uses learned parameters like `x_r`, `x_w`, `x_k`, `x_v`, `x_a`, and `x_g` to control how information is mixed and decayed into the state [RWKV-v7/train_temp/rwkv7_train_simplified.py:83-88]().

```mermaid
graph TD
    subgraph "RWKV-7 Time-Mixing Code Entities"
        X["Input x"]
        TM["RWKV_Tmix_x070.forward"]
        WKV_Kernel["WindBackstepping.apply"]
        
        X --> TM
        TM --> WKV_Kernel
        WKV_Kernel --> Y["Output y"]
    end
```

Sources: [README.md:11](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145]()

## Context Length Handling

### Transformer Context Limitations vs. RWKV's Infinite Context

Transformers suffer from quadratic memory and compute growth, effectively capping context windows. RWKV-7 is a 100% RNN architecture that is "constant-space (no kv-cache)" [README.md:9]().

**Extrapolation**: RWKV models exhibit strong extrapolation capabilities. While a Transformer's performance often degrades sharply outside its training context window, RWKV's recurrent nature allows it to process sequences theoretically of any length, provided the state does not diverge. The repository notes that RWKV-7 is particularly suitable for "infctx" (infinite context) applications using specialized fast kernels [README.md:41]().

Sources: [README.md:9](), [README.md:41](), [README.md:439]()

## Summary of Trade-offs

| Feature | Transformer | RWKV (v7) |
| :--- | :--- | :--- |
| **Complexity** | $O(T^2)$ | $O(T)$ |
| **Inference Memory** | $O(T)$ (KV-Cache) | $O(1)$ (Constant State) |
| **Training** | Parallel | Parallel |
| **Architecture Type** | Attention-based | RNN / Linear Transformer |
| **Throughput** | Decreases with context | Constant |

Sources: [README.md:9](), [README.md:28-31](), [README.md:37]()

---

# Page: WKV Operation

# WKV Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-formula.png](RWKV-formula.png)
- [RWKV-v4/src/model.py](RWKV-v4/src/model.py)
- [RWKV-v4/src/model_run.py](RWKV-v4/src/model_run.py)
- [RWKV-v4/train.py](RWKV-v4/train.py)
- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)

</details>



## Purpose and Scope

The WKV (Weighted Key-Value) operation is the fundamental computational primitive that enables RWKV's linear time and memory complexity. This page provides detailed technical documentation of the WKV operation's mathematical formulation, implementation variants across RWKV versions, and CUDA acceleration strategies.

---

## Mathematical Foundation

### Basic WKV Formulation (v4)

The core WKV operation computes a weighted combination of key-value pairs with exponential time decay. In the original v4 implementation, this is a scalar operation per channel.

```
At timestep t:
  wkv_t = (exp(u) * k_t * v_t + state_{t-1}) / (exp(u) * k_t + denominator_{t-1})
  y_t = sigmoid(r_t) * wkv_t
  
State update:
  state_t = exp(-w) * state_{t-1} + k_t * v_t
  denominator_t = exp(-w) * denominator_{t-1} + k_t
```

**Sources:** [RWKV-v4/src/model.py:164-210](), [RWKV-v4/src/model_run.py:115-148]()

---

### Matrix-Valued WKV (v5-v6)

RWKV-v5 and v6 extend this to matrix-valued formulations with multi-head attention. Instead of a scalar state per channel, each head maintains a state matrix.

```
For head h at timestep t:
  state^h_t = exp(-exp(w^h_t)) ⊙ state^h_{t-1} + k^h_t ⊗ v^h_t
  y^h_t = r^h_t ⊙ (u^h ⊙ (k^h_t ⊗ v^h_t) + state^h_{t-1})
```

The operation is applied independently per head, with `H` heads total and head size `N = C/H`.

**Sources:** [RWKV-v5/src/model.py:135-181](), [RWKV-v4neo/cuda/wkv5_cuda.cu:7-61]()

---

### Wind Backstepping WKV (v7)

RWKV-v7 introduces "wind backstepping" with additional parameters for in-context learning, allowing the state to be modulated by its own previous values.

```
At timestep t with state S^h_t ∈ ℝ^{N×N}:
  s_a = a^h_t^T · S^h_{t-1}  (state aggregation)
  S^h_t = w^h_t ⊙ S^h_{t-1} + s_a ⊗ b^h_t + v^h_t ⊗ k^h_t
  y^h_t = S^h_t · r^h_t
```

**Sources:** [RWKV-v5/src/model.py:44-76](), [RWKV-v5/cuda/wkv7_cuda.cu:10-52]()

---

## Implementation Architecture

### Version Comparison

The evolution of the WKV operation is reflected in the specialized CUDA kernels and their corresponding PyTorch autograd wrappers.

```mermaid
graph TB
    subgraph "WKV Evolution"
        WKV4["WKV (v4)<br/>Scalar state per channel<br/>Basic exponential decay"]
        WKV5["WKV5 (v4neo/v5 x052)<br/>Multi-head support<br/>Head size: C/H"]
        WKV6["WKV6 (v5 x060)<br/>Dynamic decay + mixing<br/>LoRA-based modulation"]
        WKV7["WKV7 (v7 x070)<br/>Matrix state (N×N)<br/>Wind backstepping"]
    end
    
    subgraph "CUDA Kernels"
        K4["wkv_cuda.cu<br/>wkv_cuda.forward"]
        K5["wkv5_cuda.cu<br/>cuda_forward (wkv5)"]
        K6["wkv6_cuda.cu<br/>cuda_forward (wkv6)"]
        K7["wkv7_cuda.cu<br/>wind_backstepping"]
    end
    
    subgraph "Python Interface"
        P4["class WKV (v4)"]
        P5["class WKV_5 (v5)"]
        P6["class WKV_6 (v5/v6)"]
        P7["class WindBackstepping (v7)"]
    end
    
    WKV4 --> K4 --> P4
    WKV5 --> K5 --> P5
    WKV6 --> K6 --> P6
    WKV7 --> K7 --> P7
```

**Sources:** [RWKV-v4/src/model.py:44-101](), [RWKV-v4neo/src/model.py:43-135](), [RWKV-v5/src/model.py:44-181]()

---

## Parameter Specifications

### Input Tensors (v5/v6)

| Parameter | Shape | Dtype | Description |
|-----------|-------|-------|-------------|
| `r` | `(B, T, C)` | bf16/fp16 | Receptance (output gate) |
| `k` | `(B, T, C)` | bf16/fp16 | Key (storage strength) |
| `v` | `(B, T, C)` | bf16/fp16 | Value (content to store) |
| `w` | `(B, T, C)` | bf16/fp16 | Time decay weights (v6) or scalar (v4/v5) |
| `u` | `(H, N)` | bf16/fp16 | Bonus/immediate attention |

**Sources:** [RWKV-v5/src/model.py:84-106](), [RWKV-v4neo/cuda/wkv5_op.cpp:8-13]()

---

## CUDA Kernel Implementations

### WKV6 Forward Kernel Architecture

The WKV6 kernel uses a sophisticated thread organization to handle multi-head processing efficiently.

```mermaid
graph LR
    subgraph "Thread Organization"
        BH["Block per (batch, head)<br/>B×H blocks total"]
        TN["Thread per channel<br/>N threads per block"]
    end
    
    subgraph "Shared Memory"
        SR["r[N]"]
        SK["k[N]"]
        SU["u[N]"]
        SW["w[N]"]
    end
    
    subgraph "Per-Thread State"
        TS["state[N]<br/>float32 accumulator"]
    end
    
    subgraph "Computation Loop"
        L1["Load r,k,w to shared mem"]
        L2["Sync threads"]
        L3["Compute: y = Σ r[j]×(u[j]×k[j]×v + s[j])"]
        L4["Update: s[j] = w[j]×s[j] + k[j]×v"]
        L5["Write y"]
    end
    
    BH --> SR
    TN --> TS
    L1 --> L2 --> L3 --> L4 --> L5
    L5 --> L1
```

**Sources:** [RWKV-v5/cuda/wkv6_cuda.cu:7-61]()

---

### WKV5 Forward Kernel Detail

The `kernel_forward` in `wkv5_cuda.cu` demonstrates the vectorized processing of head states.

```cuda
// Per-thread state accumulator (fp32 for numerical stability)
float state[_N_] = {0};

// ... inside loop over time T ...
#pragma unroll
for (int j = 0; j < _N_; j+=4)
{
    const float4& r_ = (float4&)(r[j]);
    const float4& k_ = (float4&)(k[j]);
    const float4& w_ = (float4&)(w[j]);
    const float4& u_ = (float4&)(u[j]);
    float4& s = (float4&)(state[j]);
    float4 x;

    x.x = k_.x * v;
    x.y = k_.y * v;
    x.z = k_.z * v;
    x.w = k_.w * v;

    y += r_.x * (u_.x * x.x + s.x);
    // ... update y ...

    s.x = s.x * w_.x + x.x;
    // ... update state s ...
}
```

**Sources:** [RWKV-v4neo/cuda/wkv5_cuda.cu:18-59]()

---

## Python Autograd Integration

### WKV Autograd Wrappers

The `WKV` class (and its variants like `WindBackstepping`) provides the interface between PyTorch and the custom CUDA kernels.

```mermaid
graph TB
    subgraph "PyTorch Autograd"
        PY_CALL["WKV.apply(B, T, C, w, u, k, v)"]
        PY_FWD["WKV.forward(ctx, ...)"]
        PY_BWD["WKV.backward(ctx, gy)"]
    end
    
    subgraph "C++ Extension"
        CPP_FWD["wkv_cuda.forward(...)"]
        CPP_BWD["wkv_cuda.backward(...)"]
    end
    
    subgraph "CUDA Implementation"
        CU_FWD["cuda_forward(...)"]
        CU_BWD["cuda_backward(...)"]
    end
    
    PY_CALL --> PY_FWD
    PY_FWD --> CPP_FWD
    CPP_FWD --> CU_FWD
    PY_BWD --> CPP_BWD
    CPP_BWD --> CU_BWD
```

**Sources:** [RWKV-v4neo/src/model.py:47-78](), [RWKV-v5/src/model.py:50-70](), [RWKV-v5/cuda/wkv6_op.cpp:8-13]()

---

## Numerical Stability Considerations

### Critical Precision Requirements

Numerical stability is maintained by performing the core accumulation in `float32`, even when input/output tensors are `bfloat16`.

1. **State Accumulation**: The hidden state is always maintained in `float32` within the CUDA kernel to prevent rounding errors over long sequences.
2. **Exponential Transformation**: Time decay `w` is often stored as a log-value and transformed using `-torch.exp(w)` before being passed to the kernel to ensure it remains negative (decaying).

**Sources:** [RWKV-v4neo/src/model.py:55-61](), [RWKV-v5/cuda/wkv6_cuda.cu:26](), [RWKV-v4/src/model.py:55-65]()

---

## Performance Characteristics

### Complexity and Memory

| Version | Complexity | State Size | Implementation |
|---------|------------|------------|----------------|
| v4 | O(T×C) | C | Vector state |
| v5 | O(T×C) | H×N×N | Matrix state (multi-head) |
| v6 | O(T×C) | H×N×N | Dynamic Matrix state |
| v7 | O(T×C) | H×N×N | Wind Backstepping |

The kernels are compiled with specific flags for performance:
- `--maxrregcount 60`: Limits register usage to increase occupancy.
- `--use_fast_math`: Uses hardware-accelerated math functions.
- `-DTmax={T_MAX}`: Compile-time constant for maximum sequence length.

**Sources:** [RWKV-v4neo/src/model.py:46](), [RWKV-v5/src/model.py:47](), [RWKV-v4/src/model.py:45]()

---

# Page: Time-Mixing and Channel-Mixing

# Time-Mixing and Channel-Mixing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-time-w.png](RWKV-time-w.png)
- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)

</details>



## Purpose and Scope

This document explains the two core layer types that compose each RWKV block: **Time-Mixing** (attention-like mechanism) and **Channel-Mixing** (FFN-like mechanism). These layers work together to process temporal dependencies and feature transformations respectively.

For details on the WKV operation that powers time-mixing, see [2.2](). For information on how hidden states are managed across these layers, see [2.4](). For version-specific implementations, see sections [3.1]() through [3.4]().

## Overview

Each RWKV block contains exactly two sub-layers applied sequentially:

| Layer Type | Purpose | Analogy | Key Operation |
|------------|---------|---------|---------------|
| Time-Mixing | Processes temporal/sequential dependencies | Transformer Attention | WKV operation on key-value pairs |
| Channel-Mixing | Processes feature transformations | Transformer FFN | Element-wise gated activation |

Both layers use a **token shift** mechanism to incorporate information from the previous time step, and both apply layer normalization before their respective operations.

```mermaid
graph TB
    Input["Input: x<br/>(B, T, C)"]
    LN1["LayerNorm:<br/>blocks.*.ln1"]
    TimeMix["Time-Mixing:<br/>blocks.*.att<br/>(RWKV_Tmix_x070)"]
    Residual1["Residual: x + att(ln1(x))"]
    LN2["LayerNorm:<br/>blocks.*.ln2"]
    ChannelMix["Channel-Mixing:<br/>blocks.*.ffn<br/>(RWKV_ChannelMix)"]
    Residual2["Residual: x + ffn(ln2(x))"]
    Output["Output: x<br/>(B, T, C)"]
    
    Input --> LN1
    LN1 --> TimeMix
    Input --> Residual1
    TimeMix --> Residual1
    Residual1 --> LN2
    LN2 --> ChannelMix
    Residual1 --> Residual2
    ChannelMix --> Residual2
    Residual2 --> Output
```

**Block Forward Pass Structure**

Sources: [RWKV-v4neo/src/model.py:668-688](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:175-185]()

## Time-Mixing Layer

Time-Mixing is the attention-like component that processes temporal dependencies. It replaces the traditional attention mechanism with the WKV operation, which is both parallelizable during training and efficient during inference.

### Token Shift and Time-Mix Interpolation

Both time-mixing and channel-mixing use a **token shift** operation to access the previous time step, followed by **time-mix interpolation** to blend current and previous information.

```mermaid
graph LR
    x["x[t]<br/>(current token)"]
    xx["xx = self.time_shift(x)<br/>(previous token x[t-1])"]
    
    xr["xr = x * self.x_r + xx * (1 - self.x_r)"]
    xw["xw = x * self.x_w + xx * (1 - self.x_w)"]
    xk["xk = x * self.x_k + xx * (1 - self.x_k)"]
    xv["xv = x * self.x_v + xx * (1 - self.x_v)"]
    
    r["r = self.receptance(xr)"]
    w["w = self.w0 + ..."]
    k["k = self.key(xk)"]
    v["v = self.value(xv)"]
    
    x --> xx
    x --> xr
    x --> xw
    x --> xk
    x --> xv
    xx --> xr
    xx --> xw
    xx --> xk
    xx --> xv
    
    xr --> r
    xw --> w
    xk --> k
    xv --> v
```

**Token Shift and Interpolation in Time-Mixing (v7)**

The `time_shift` operation is implemented as `nn.ZeroPad2d((0, 0, 1, -1))`, which shifts tokens forward by 1 position in time. The `x_*` parameters (e.g., `x_r`, `x_k`) are learnable interpolation weights initialized based on layer depth.

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:83-88](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:134-143]()

### RWKV-v7 "Goose" Time-Mixing

RWKV-v7 introduces several architectural advancements including value residuals and in-context learning through state updates.

```mermaid
graph TB
    subgraph "RWKV_Tmix_x070 Class"
        TimeShift["time_shift: nn.ZeroPad2d((0,0,1,-1))"]
        
        subgraph "Mixing Parameters"
            XR["x_r: receptance mix"]
            XW["x_w: decay mix"]
            XK["x_k: key mix"]
            XV["x_v: value mix"]
            XA["x_a: state mix"]
            XG["x_g: gate mix"]
        end
        
        subgraph "Dynamic LoRA Components"
            W_LoRA["w1, w2: Decay LoRA"]
            A_LoRA["a1, a2: State LoRA"]
            V_LoRA["v1, v2: Value LoRA"]
            G_LoRA["g1, g2: Gate LoRA"]
        end
        
        WKV7["RUN_CUDA_RWKV7g:<br/>WindBackstepping kernel"]
        
        TimeShift --> XR
        TimeShift --> XW
        TimeShift --> XK
        TimeShift --> XV
        
        W_LoRA --> WKV7
        A_LoRA --> WKV7
        V_LoRA --> WKV7
        WKV7 --> Output["output: nn.Linear"]
    end
```

**RWKV-v7 Time-Mixing Architecture**

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-170](), [RWKV-v7/rwkv_v7_demo.py:135-166]()

### Parameter Initialization (v7)

Time-mixing parameters in v7 use a "fancy" initialization strategy to ensure stability:

| Parameter | Initialization Strategy |
|-----------|-------------------------|
| `x_r`, `x_g` | `1.0 - ddd^0.2` (ratio adjusted) |
| `x_w`, `x_a` | `1.0 - ddd^0.9` (ratio adjusted) |
| `x_k`, `x_v` | `1.0 - ddd^0.7` (ratio adjusted) |
| `w0` | Base decay with `zigzag` pattern |
| `v0` | Value residual base |

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:78-132]()

## Channel-Mixing Layer

Channel-Mixing is the FFN-like component that processes feature transformations independently across the channel dimension.

### Core Channel-Mixing Components

```mermaid
graph TB
    subgraph "RWKV_ChannelMix Class"
        TimeShift["time_shift: nn.ZeroPad2d((0,0,1,-1))"]
        
        subgraph "Learnable Parameters"
            TimeMixK["x_k: interpolation weight"]
        end
        
        subgraph "Linear Projections"
            KeyProj["key: nn.Linear(n_embd, dim_ffn)"]
            ValueProj["value: nn.Linear(dim_ffn, n_embd)"]
        end
        
        Activation["Squared ReLU:<br/>relu(k)²"]
        
        TimeShift --> TimeMixK
        TimeMixK --> KeyProj
        KeyProj --> Activation
        Activation --> ValueProj
    end
```

**RWKV_ChannelMix Architecture**

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:187-206]()

### Channel-Mixing Forward Pass

The channel-mixing operation in modern RWKV versions is expressed as:

```python
xx = self.time_shift(x)
xk = x * self.x_k + xx * (1 - self.x_k)
k = self.key(xk)
k = torch.relu(k) ** 2  # Squared ReLU
kv = self.value(k)
return kv
```

Key characteristics:
1. **No WKV operation**: Processes channels independently at each time step.
2. **Squared ReLU**: Non-linearity is `relu(k)²`, which has been shown to improve performance in RWKV architectures.
3. **Dimension expansion**: The `key` projection typically expands the embedding dimension `C` to a larger `dim_ffn` (often `4*C`), which the `value` projection then contracts back.

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:202-206](), [RWKV-v7/train_temp/README.md:104-106]()

## Implementation Across Versions

### Class Name Evolution

| Version | Time-Mixing Class | Channel-Mixing Class |
|---------|-------------------|----------------------|
| v4 | `RWKV_TimeMix` | `RWKV_ChannelMix` |
| v5 | `RWKV_TimeMix_RWKV5` | `RWKV_ChannelMix` |
| v7 | `RWKV_Tmix_x070` | `RWKV_Cmix_x070` (Simplified uses `RWKV_ChannelMix`) |

### Version-Specific Features

*   **RWKV-v4**: Single-head attention-like mechanism using `RUN_CUDA`. [RWKV-v4neo/src/model.py:460-527]()
*   **RWKV-v5**: Multi-head support with `head_size` (default 64) and per-head decay. [RWKV-v4neo/src/model.py:139-150]()
*   **RWKV-v7**: Introduces **Wind Backstepping** via `RUN_CUDA_RWKV7g`, incorporating advanced LoRA-based dynamic mixing for decay (`w`), state transition (`a`), and value (`v`). [RWKV-v7/train_temp/rwkv7_train_simplified.py:60-64]()

## Block Integration

The `Block` class integrates these components into a single residual unit:

```python
def forward(self, x, v_first):
    # Time-Mixing Branch
    x = x + self.att(self.ln1(x), v_first)
    # Channel-Mixing Branch
    x = x + self.ffn(self.ln2(x))
    return x
```

Layer 0 includes an additional `ln0` (LayerNorm) applied to the embeddings before entering the first block's time-mixing layer.

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:175-185](), [RWKV-v7/train_temp/README.md:70-74]()

## Summary of Mixing Parameters

The efficiency of RWKV relies on the interpolation of the current input `x` and the previous state `xx`:

| Param | Role | File Reference |
|-------|------|----------------|
| `x_r` | Receptance (Gate) Mix | [RWKV-v7/train_temp/rwkv7_train_simplified.py:83]() |
| `x_w` | Time Decay Mix | [RWKV-v7/train_temp/rwkv7_train_simplified.py:84]() |
| `x_k` | Key Mix | [RWKV-v7/train_temp/rwkv7_train_simplified.py:85]() |
| `x_v` | Value Mix | [RWKV-v7/train_temp/rwkv7_train_simplified.py:86]() |
| `x_a` | State Mix (v7) | [RWKV-v7/train_temp/rwkv7_train_simplified.py:87]() |
| `x_g` | Output Gate Mix (v7) | [RWKV-v7/train_temp/rwkv7_train_simplified.py:88]() |

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:83-88]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4/src/model.py](RWKV-v4/src/model.py)
- [RWKV-v4/src/model_run.py](RWKV-v4/src/model_run.py)
- [RWKV-v4/train.py](RWKV-v4/train.py)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)

</details>



## Purpose and Scope

This page describes how RWKV models maintain and update their recurrent state across time steps, enabling efficient sequential token processing with constant memory requirements. The state mechanism is fundamental to RWKV's linear complexity advantage over traditional transformers.

For the mathematical foundations of how state is used in the WKV operation, see [WKV Operation](). For details on how state flows through the time-mixing and channel-mixing layers, see [Time-Mixing and Channel-Mixing]().

## Overview: Fixed-Size Recurrent State

Unlike transformers that maintain growing KV caches proportional to sequence length, RWKV maintains a fixed-size state that is updated at each time step. This state encodes the model's "memory" of previous tokens without storing the entire history.

**State vs KV Cache Comparison**

```mermaid
graph TB
    subgraph "RWKV Fixed State"
        S0["Token 0"] --> State1["State: n_layer × state_dims"]
        State1 --> S1["Token 1"]
        S1 --> State2["State: n_layer × state_dims"]
        State2 --> S2["Token 2"]
        S2 --> State3["State: n_layer × state_dims"]
        State3 --> S3["Token T"]
    end
    
    subgraph "Transformer KV Cache"
        T0["Token 0"] --> Cache1["KV: 1 × n_layer × n_embd"]
        Cache1 --> T1["Token 1"]
        T1 --> Cache2["KV: 2 × n_layer × n_embd"]
        Cache2 --> T2["Token 2"]
        T2 --> Cache3["KV: T × n_layer × n_embd"]
    end
    
    Note1["✓ Constant memory<br/>✓ O(1) per token"]
    Note2["✗ Growing memory<br/>✗ O(T) cache size"]
    
    State3 -.-> Note1
    Cache3 -.-> Note2
```

Sources: RWKV architecture design principles.

## State Structure Across Versions

The state structure has evolved across RWKV versions, with each version optimizing the state components for different architectural features.

### State Components by Version

| Version | Components per Layer | Total Size | State Elements |
|---------|---------------------|------------|----------------|
| RWKV-v4/v4neo | 5 tensors | `n_layer × 5 × n_embd` | `ffn_xx`, `att_xx`, `att_aa`, `att_bb`, `att_pp` |
| RWKV-v7 | 3 tensors | `n_layer × 3` | `att_x_prev`, `att_kv`, `ffn_x_prev` |

### RWKV-v4/v4neo State Structure

**State Organization in v4neo**

```mermaid
graph LR
    subgraph "State Array: n_layer × 5 × n_embd"
        subgraph "Layer i"
            S0["5*i+0<br/>ffn_xx<br/>(Channel-Mix prev)"]
            S1["5*i+1<br/>att_xx<br/>(Time-Mix prev)"]
            S2["5*i+2<br/>att_aa<br/>(WKV numerator)"]
            S3["5*i+3<br/>att_bb<br/>(WKV denominator)"]
            S4["5*i+4<br/>att_pp<br/>(WKV log-sum-exp)"]
        end
    end
    
    FF["FF function"] --> S0
    SA["SA function"] --> S1
    SA --> S2
    SA --> S3
    SA --> S4
```

The `RWKV_RNN` implementation in v4neo stores state as a flat tensor indexed by layer and component:

- **`state[5*i+0]`**: Previous channel-mixing input (`ffn_xx`) [RWKV-v4neo/src/model_run.py:124-134]()
- **`state[5*i+1]`**: Previous time-mixing input (`att_xx`) [RWKV-v4neo/src/model_run.py:145-158]()
- **`state[5*i+2]`**: WKV accumulator numerator (`att_aa`) [RWKV-v4neo/src/model_run.py:170]()
- **`state[5*i+3]`**: WKV accumulator denominator (`att_bb`) [RWKV-v4neo/src/model_run.py:171]()
- **`state[5*i+4]`**: WKV log-sum-exp tracker (`att_pp`) [RWKV-v4neo/src/model_run.py:172]()

Sources: [RWKV-v4neo/src/model_run.py:119-120](), [RWKV-v4neo/src/model_run.py:209-212]()

### RWKV-v7 State Structure

RWKV-v7 simplified the state structure to 3 components per layer, optimized for the new multi-head time-mixing formulation.

**v7 State Components**

```mermaid
graph LR
    subgraph "Layer i State"
        S0["state[i*3+0]<br/>att_x_prev<br/>Shape: n_embd"]
        S1["state[i*3+1]<br/>att_kv<br/>Shape: H × N × N"]
        S2["state[i*3+2]<br/>ffn_x_prev<br/>Shape: n_embd"]
    end
    
    TM["RWKV7_OP"] --> S0
    TM --> S1
    CM["Channel-Mixing"] --> S2
    
    Note["H = n_embd / head_size<br/>N = head_size (e.g., 64)"]
```

In the RWKV-v7 reference implementation, the recurrent state is updated within the `RWKV7_OP` loop:
- **`state`**: A matrix of shape `(B, H, N, N)` representing the KV memory [RWKV-v7/rwkv_v7_demo.py:181]().
- **`w`**: Time-dependent decay applied to the state [RWKV-v7/rwkv_v7_demo.py:189]().

Sources: [RWKV-v7/rwkv_v7_demo.py:170-191](), [RWKV-v7/cuda/wkv7.cu:17-48]()

## State Initialization

State must be initialized before processing the first token. Different initialization strategies are used depending on the use case.

### Zero Initialization (Standard)

The most common initialization is zero state for cold-start inference:

**v4neo Zero Initialization**
```python
# From RWKV-v4neo/src/model_run.py:209-212
state = torch.zeros(args.n_layer * 5, args.n_embd, device=self.RUN_DEVICE)
for i in range(args.n_layer):
    state[5*i+4] -= 1e30  # Initialize att_pp to large negative value
```

**v7 Zero Initialization (Reference)**
```python
# From RWKV-v7/rwkv_v7_demo.py:181
state = torch.zeros((B, H, N, N), device=r.device, dtype=torch.float)
```

Sources: [RWKV-v4neo/src/model_run.py:209-212](), [RWKV-v7/rwkv_v7_demo.py:181]()

### Precision Handling

State tensors use mixed precision to balance accuracy and performance:

- **v4neo**: State components are stored in `float32` and cast to the model's `FLOAT_MODE` (`bf16`/`fp16`) during mixing [RWKV-v4neo/src/model_run.py:123-134]().
- **v7**: The recurrent KV state is typically maintained in `float32` for accumulation stability, even when inputs are `half` or `bfloat16` [RWKV-v7/rwkv_v7_demo.py:180-181]().

Sources: [RWKV-v4neo/src/model_run.py:124-134](), [RWKV-v7/rwkv_v7_demo.py:174-181]()

## State Update Mechanics

State is updated as tokens flow through each layer's time-mixing and channel-mixing blocks.

### State Flow Through Model

**Complete State Update Path**

```mermaid
graph TB
    Input["Token embedding x"] --> L0["Layer 0"]
    
    subgraph "Layer i Processing"
        LN1["LayerNorm"] --> TM["Time-Mixing"]
        TM --> |"Update att_xx<br/>Update att_aa/bb/pp"| TMOut["TM output"]
        TMOut --> Add1["+"]
        Input2["x (residual)"] --> Add1
        Add1 --> LN2["LayerNorm"]
        LN2 --> CM["Channel-Mixing"]
        CM --> |"Update ffn_xx"| CMOut["CM output"]
        CMOut --> Add2["+"]
        Add1 --> Add2
    end
    
    Add2 --> LNext["Layer i+1"]
    
    StateIn["state (input)"] -.-> TM
    StateIn -.-> CM
    StateOut["state (updated)"] -.-> TMOut
    StateOut -.-> CMOut
```

Sources: [RWKV-v4neo/src/model_run.py:214-230](), [RWKV-v4/src/model_run.py:150-175]()

### Time-Mixing State Updates (v4neo)

The time-mixing state update in v4neo consists of:

1.  **Time-shift mixing**: Interpolate current input `x` with `state[5*i+1]` (previous `x`) using learned `time_mix_*` parameters [RWKV-v4neo/src/model_run.py:145-158]().
2.  **WKV accumulation**: Update numerator (`aa`), denominator (`bb`), and log-sum-exp tracker (`pp`) using exponential moving averages [RWKV-v4neo/src/model_run.py:170-185]().

### Time-Mixing State Updates (v7)

In RWKV-v7, the state update is performed using a matrix-based recurrence:

```python
# Reference implementation from RWKV-v7/rwkv_v7_demo.py:189
state = state * w[: , t, :, None, :] + state @ aa @ bb + vv @ kk
```

In the optimized CUDA kernel, this is implemented as:
```cpp
// From RWKV-v7/cuda/wkv7.cu:44
s = s * w[j] + k[j] * vv + sa * b[j];
```
where `s` is the state element in registers, `w` is the decay, and `sa` is a shared accumulator across the head dimension [RWKV-v7/cuda/wkv7.cu:31-45]().

Sources: [RWKV-v7/rwkv_v7_demo.py:189](), [RWKV-v7/cuda/wkv7.cu:31-45]()

## State Persistence and Reuse

State can be preserved and reused across inference sessions for efficient continuation.

### State Caching Pattern

**Efficient Prompt Prefilling with State Caching**

```mermaid
graph TB
    subgraph "Session 1: Initial"
        P1["Prompt<br/>(src_len tokens)"] --> Process1["model.forward(x, None)"]
        Process1 --> S1["init_state"]
        S1 --> Save["Save init_state"]
    end
    
    subgraph "Session 2: Continue"
        Load["Load init_state"] --> Skip["Skip prompt reprocessing"]
        New["New tokens"] --> Process2["model.forward(x, init_state)"]
        Skip --> Process2
        Process2 --> S2["New state"]
    end
    
    Save -.->|"Reuse"| Load
```

The `run.py` script demonstrates this by caching `init_state` after processing a prompt, then cloning it for every generation trial to avoid re-running the RNN on the prompt [RWKV-v4neo/run.py:186-206]().

Sources: [RWKV-v4neo/run.py:186-206](), [RWKV-v4neo/verify.py:95-100]()

## Memory Efficiency Comparison

The fixed-size state is RWKV's primary memory efficiency advantage over Transformer KV caches.

### Memory Scaling Analysis

| Model Type | State Size | Growth Rate | Memory at T=1000 | Memory at T=4096 |
|------------|------------|-------------|------------------|------------------|
| **RWKV-v4neo** (L32, D2560) | `32 * 5 * 2560` | O(1) | ~1.6 MB | ~1.6 MB |
| **RWKV-v7** (L12, D768, H64) | `12 * (H*N*N)` | O(1) | ~1.1 MB | ~1.1 MB |
| **Transformer** (L32, D2560) | `2 * T * L * D` | O(T) | ~655 MB | ~2.6 GB |

**State Size Formula**

- **RWKV-v4**: `n_layer × 5 × n_embd` floats [RWKV-v4neo/src/model_run.py:209-212]().
- **RWKV-v7**: `n_layer × (n_embd/head_size) × head_size²` floats (for the KV memory component) [RWKV-v7/rwkv_v7_demo.py:171-181]().

Sources: [RWKV-v4neo/src/model_run.py:209-212](), [RWKV-v7/rwkv_v7_demo.py:171-181]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v6.png](RWKV-v6.png)
- [RWKV-v7.png](RWKV-v7.png)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)

</details>



This page provides an overview of the different RWKV model implementations in the RWKV-LM repository. It covers the evolution of model versions, architectural differences, and key implementation details. For a detailed understanding of the RWKV architecture, refer to [Architecture](#2).

## Evolution of RWKV Model Versions

The RWKV-LM repository contains multiple generations of model implementations, each introducing improvements and new capabilities.

```mermaid
graph LR
    subgraph "RWKV Model Timeline"
        direction LR
        v4["RWKV-v4 / v4neo
        Stable production architecture"]
        v5["RWKV-v5 'Eagle'
        Multi-head support"]
        v6["RWKV-v6 'Finch'
        Dynamic mixing & WKV6"]
        v7["RWKV-v7 'Goose'
        Meta-in-context learning"]
        v8["RWKV-v8 'Heron'
        ROSA integration"]
        
        v4 --> v5
        v5 --> v6
        v6 --> v7
        v7 --> v8
    end
```

Sources: [README.md:1-15](), [README.md:68-73](), [README.md:102-117]()

## Implementation Modes

All RWKV models can operate in two modes, bridging the gap between parallel training and efficient inference:

```mermaid
graph TD
    subgraph "RWKV Implementation Modes"
        direction LR
        rwkv["RWKV Model Implementation"]
        
        rwkv --> gpt["GPT Mode
        - File: rwkv_v7_demo.py
        - Parallel processing
        - O(T) complexity"]
        
        rwkv --> rnn["RNN Mode
        - File: rwkv_v7_demo_rnn.py
        - Sequential processing
        - O(1) per token
        - Constant VRAM"]
    end
```

Sources: [README.md:108-112](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:39-64]()

## RWKV-v7 'Goose/Heron'

RWKV-v7 (codename 'Goose') is the latest production-ready architecture. It is characterized as a "meta-in-context learner" that performs test-time training on its state via in-context gradient descent at every token.

Key architectural features include:
- **Wind Backstepping**: A novel mechanism for state updates.
- **Value Residuals**: Integration of residuals within the WKV computation.
- **LoRA-based Mixing**: Extensive use of low-rank adaptation for time-decay and mixing parameters.

For details, see [RWKV-v7 'Goose/Heron'](#3.1).

Sources: [README.md:9-11](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:111-132]()

## RWKV-v8 with ROSA

RWKV-v8 (codename 'Heron') introduces **ROSA** (Rapid Online Suffix Automaton) integration. This version focuses on improving RNN capabilities and reasoning through community extensions and automaton-based state management.

For details, see [RWKV-v8 with ROSA](#3.2).

Sources: [README.md:68-72]()

## RWKV-v5 & v6 'Eagle/Finch'

RWKV-v5 and v6 introduced the multi-head WKV architecture, moving away from the single-head design of v4.
- **RWKV-v5 (Eagle)**: Introduced multi-head support and the `x052` variant.
- **RWKV-v6 (Finch)**: Introduced dynamic mixing where mixing weights are calculated based on input content (Time-MAA).

For details, see [RWKV-v5](#3.3).

Sources: [README.md:102-103](), [README.md:114-117]()

## RWKV-v4neo

RWKV-v4neo was the transition point to modern RWKV, providing a stable foundation for large-scale training on the Pile dataset. It features optimized CUDA kernels for the WKV operation and supports BFloat16.

For details, see [RWKV-v4neo](#3.4).

Sources: [README.md:358]() (implied by repository history)

## RWKV-v4 (Legacy)

RWKV-v4 was the first version to achieve performance parity with Transformers of similar scale. Earlier versions (v1, v2-RNN, v3) are preserved for historical reference and to document the evolution of the WKV formula.

For details, see [RWKV-v4 (Legacy)](#3.5).

Sources: [README.md:76]()

## CUDA Kernel Implementation

The efficiency of RWKV relies on custom CUDA kernels that implement the recurrent WKV operation in a parallelized fashion for training. The repository contains specialized kernels for different versions:
- **WKV5/6**: Multi-head kernels.
- **WKV7**: Fused kernels supporting Wind Backstepping.

For details, see [CUDA Kernel Implementation](#3.6).

Sources: [README.md:41](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-59]()

## Weight Structure and Initialization

A critical aspect of RWKV implementations is the "fancy initialization" and parameter-specific training settings.

### RWKV-v7 Weight Table (Example 1.5B)

| Component | Shape | Init Logic | Comment |
|-----------|-------|------------|---------|
| `emb.weight` | [65536, 2048] | See code | wdecay applied |
| `blocks.*.att.w0` | [1, 1, 2048] | See code | lr 2x |
| `blocks.*.att.w1` | [2048, 96] | 0 | LoRA for decay |
| `blocks.*.att.receptance.weight` | [2048, 2048] | ortho | wdecay applied |
| `blocks.*.ffn.key.weight` | [8192, 2048] | ortho | wdecay applied |

Sources: [RWKV-v7/train_temp/README.md:63-110](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:89-115]()

### Critical Implementation Rules
1. **PreLN**: Use `LayerNorm` before the block instead of `RMSNorm` for better initial state stability [README.md:47-48]().
2. **Selective Weight Decay**: Only apply weight decay to large projection matrices [README.md:49-50](), [RWKV-v7/train_temp/README.md:65]().
3. **Parameter-Specific LR**: Certain parameters like `w0` (time decay) often require different learning rates (e.g., 2x) for optimal convergence [RWKV-v7/train_temp/README.md:81]().

Sources: [README.md:47-56](), [RWKV-v7/train_temp/README.md:51-56]()

---

# Page: RWKV-v7 'Goose/Heron'

# RWKV-v7 'Goose/Heron'

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v7-loss.png](RWKV-v7-loss.png)
- [RWKV-v7-niah.png](RWKV-v7-niah.png)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



## Purpose and Scope

This document describes RWKV-v7 'Goose/Heron' (also known as x070), the latest production version of the RWKV architecture. RWKV-v7 is a meta-in-context learner that achieves linear-time and constant-space complexity while delivering performance comparable to modern transformers [README.md:9-11](). 

It introduces several architectural improvements over previous versions, including value residuals, "wind backstepping" with clamped decay parameters, and advanced LoRA-based mixing mechanisms [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145](). This page covers the x070 architecture, its implementation, training procedures, and inference capabilities.

## Architecture Overview

RWKV-v7 (x070) features a carefully designed initialization scheme, parameter-specific learning rates, and optimized CUDA kernels [README.md:54-58](). It maintains the characteristic RWKV structure of alternating Time-Mixing and Channel-Mixing blocks.

```mermaid
graph TB
    subgraph "RWKV-v7 Model Structure"
        EMB["emb.weight [vocab_size, n_embd]"]
        LN0["blocks.0.ln0 [n_embd]"]
        
        subgraph "Block 0"
            LN1_0["ln1 (LayerNorm)"]
            ATT_0["RWKV_Tmix_x070"]
            LN2_0["ln2 (LayerNorm)"]
            FFN_0["RWKV_CMix_x070"]
        end
        
        subgraph "Block 1..N"
            LN1_N["ln1 (LayerNorm)"]
            ATT_N["RWKV_Tmix_x070"]
            LN2_N["ln2 (LayerNorm)"]
            FFN_N["RWKV_CMix_x070"]
        end
        
        LNOUT["ln_out (LayerNorm)"]
        HEAD["head.weight [n_embd, vocab_size]"]
    end
    
    EMB --> LN0
    LN0 --> LN1_0
    LN1_0 --> ATT_0
    ATT_0 --> LN2_0
    LN2_0 --> FFN_0
    
    FFN_0 -.-> LN1_N
    LN1_N --> ATT_N
    ATT_N --> LN2_N
    LN2_N --> FFN_N
    
    FFN_N --> LNOUT
    LNOUT --> HEAD
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:349-372](), [RWKV-v7/train_temp/src/model.py:277-295](), [RWKV-v7/train_temp/README.md:67-110]()

## Key Architectural Innovations

### Value Residual Connection
RWKV-v7 introduces a value residual mechanism where the value output from the first layer (`v_first`) is mixed into subsequent layers [RWKV-v7/train_temp/src/model.py:180-183](). This is controlled by a sigmoid-gated LoRA projection.

```mermaid
graph LR
    V_FIRST["v_first (from layer 0)"]
    V_CURR["v (current layer)"]
    XV["xv (interpolated input)"]
    
    V0["blocks.*.att.v0"]
    V1["blocks.*.att.v1"]
    V2["blocks.*.att.v2"]
    
    SIGMOID["sigmoid gate"]
    RESIDUAL["value residual"]
    V_OUT["v_final"]
    
    V_FIRST --> RESIDUAL
    V_CURR --> RESIDUAL
    XV --> V1
    V1 --> V2
    V0 --> SIGMOID
    V2 --> SIGMOID
    SIGMOID --> RESIDUAL
    RESIDUAL --> V_OUT
```

The operation is implemented as:
`v = v + (v_first - v) * torch.sigmoid(v0 + (xv @ v1) @ v2)` [RWKV-v7/rwkv_v7_demo.py:273-276]().

**Sources:** [RWKV-v7/rwkv_v7_demo.py:273-276](), [RWKV-v7/train_temp/src/model.py:180-183](), [RWKV-v7/train_temp/README.md:87-89]()

### Wind Backstepping (Clamped W)
The decay parameter `w` is soft-clamped to ensure stability. In the training kernel `RWKV7_CLAMPW_OP`, `w` is processed through a specific scaling function before the exponential decay is calculated [RWKV-v7/train_temp/src/model.py:43-57]().

```mermaid
graph TB
    XW["xw input"]
    W0["att.w0 (base)"]
    W1["att.w1 (LoRA)"]
    W2["att.w2 (LoRA)"]
    
    TANH["tanh"]
    ADD["add"]
    CLAMP["RWKV7_CLAMPW_OP"]
    EXP["exp(-exp(w))"]
    
    XW --> W1
    W1 --> TANH
    TANH --> W2
    W2 --> ADD
    W0 --> ADD
    ADD --> CLAMP
    CLAMP --> EXP
```

**Sources:** [RWKV-v7/train_temp/src/model.py:43-82](), [RWKV-v7/cuda/wkv7.cu:25](), [RWKV-v7/train_temp/README.md:81-83]()

### In-Context Learning Rate (a)
The `a` parameter acts as a per-token adaptive learning rate for the recurrent state update [README.md:11](). It is derived via LoRA from the input `x_a` and applied during the WKV operation [RWKV-v7/rwkv_v7_demo.py:277-282]().

**Sources:** [RWKV-v7/rwkv_v7_demo.py:277-282](), [RWKV-v7/train_temp/README.md:84-86](), [RWKV-v7/train_temp/src/model.py:184-189]()

## RWKV-v7 Time-Mixing Layer

### Complete Architecture and Data Flow

```mermaid
graph TB
    X["x (Input)"]
    SHIFT["time_shift (ZeroPad2d)"]
    XX["xx = shift(x) - x"]
    
    subgraph "Interpolation Space"
        XR["xr = x + xx * x_r"]
        XW["xw = x + xx * x_w"]
        XK["xk = x + xx * x_k"]
        XV["xv = x + xx * x_v"]
        XA["xa = x + xx * x_a"]
        XG["xg = x + xx * x_g"]
    end
    
    subgraph "Core Operations"
        R["receptance(xr)"]
        W["w = w0 + tanh(xw@w1)@w2"]
        K["key(xk)"]
        V["value(xv)"]
        A["a = a0 + (xa@a1)@a2"]
        G["g = sigmoid(xg@g1)@g2"]
    end
    
    WKV7["RWKV7_OP / WKV_7"]
    LN_X["ln_x (GroupNorm)"]
    OUT["output projection"]
    
    X --> SHIFT
    SHIFT --> XX
    XX --> XR & XW & XK & XV & XA & XG
    XR --> R
    XW --> W
    XK --> K
    XV --> V
    XA --> A
    XG --> G
    
    R & W & K & V & A --> WKV7
    WKV7 --> LN_X
    LN_X --> OUT
    G --> OUT
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:209-289](), [RWKV-v7/train_temp/src/model.py:76-196](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145]()

### Parameter Definitions

| Parameter | Shape | Role | Source |
|-----------|-------|------|--------|
| `x_r, x_w, x_k, x_v, x_a, x_g` | `[1, 1, n_embd]` | Time-shift interpolation coefficients | [RWKV-v7/train_temp/README.md:75-80]() |
| `w0, w1, w2` | `[1,1,C], [C,96], [96,C]` | Decay (W) LoRA parameters | [RWKV-v7/train_temp/README.md:81-83]() |
| `a0, a1, a2` | `[1,1,C], [C,96], [96,C]` | Adaptive LR (A) LoRA parameters | [RWKV-v7/train_temp/README.md:84-86]() |
| `v0, v1, v2` | `[1,1,C], [C,64], [64,C]` | Value Residual LoRA parameters | [RWKV-v7/train_temp/README.md:87-89]() |
| `g1, g2` | `[C,256], [256,C]` | Gate (G) LoRA parameters | [RWKV-v7/train_temp/README.md:90-91]() |
| `k_k, k_a` | `[1, 1, C]` | Key normalization/modulation | [RWKV-v7/train_temp/README.md:92-93]() |
| `r_k` | `[H, N]` | Receptance-Key interaction | [RWKV-v7/train_temp/README.md:94]() |

## CUDA Kernel Implementation

RWKV-v7 utilizes highly optimized kernels for different phases:

### Inference Kernel (`wkv7.cu`)
Used in sequential RNN mode or parallel GPT mode for generation. It maintains a persistent state in shared memory [RWKV-v7/cuda/wkv7.cu:17-18]().

```mermaid
graph LR
    subgraph "wkv7_op.cpp / wkv7.cu"
        STATE["state[_N_]"]
        R_SH["r shared"]
        W_SH["w shared"]
        K_SH["k shared"]
        V_SH["v shared"]
        
        UPDATE["s = s*w + k*v + sa*b"]
        OUT["y = s * r"]
    end
```

**Sources:** [RWKV-v7/cuda/wkv7.cu:1-56](), [RWKV-v7/rwkv_v7_demo.py:135-166]()

### Training Kernel (`rwkv7_clampw`)
A fused kernel that supports autograd (forward and backward passes). It implements chunked processing (`CHUNK_LEN=16`) to balance speed and VRAM [RWKV-v7/train_temp/src/model.py:41-44]().

**Sources:** [RWKV-v7/train_temp/src/model.py:40-82](), [RWKV-v7/train_temp/README.md:9-17]()

## Training Pipeline

### Configuration and Initialization
RWKV-v7 uses "fancy initialization" and parameter-specific learning rates [README.md:47-54]().

1. **Initialization**: Use `demo-training-prepare.sh` to generate the initial weights. It applies specific orthogonal and deep-path initialization strategies [RWKV-v7/train_temp/demo-training-prepare.sh:1-37]().
2. **Weight Decay**: Apply weight decay ONLY to large matrix parameters (projections like `receptance.weight`, `key.weight`, `value.weight`, `output.weight`) [README.md:49](), [RWKV-v7/train_temp/README.md:65]().
3. **LayerNorm**: Use PreLN `LayerNorm` instead of `RMSNorm` [README.md:48]().

### Training Execution
```bash
# Prepare initial weights
sh ./demo-training-prepare.sh

# Run training with DeepSpeed
sh ./demo-training-run.sh
```

**Sources:** [RWKV-v7/train_temp/README.md:19-49](), [RWKV-v7/train_temp/demo-training-run.sh:56-62]()

## Inference Capabilities

RWKV-v7 supports three primary inference modes:

| Mode | Implementation | Description |
|------|----------------|-------------|
| **GPT Mode** | `rwkv_v7_demo.py` | Parallel processing of sequences (O(T)). Slower for autoregressive generation [RWKV-v7/rwkv_v7_demo.py:18-19](). |
| **RNN Mode** | `rwkv_v7_demo_rnn.py` | Sequential token-by-token generation (O(1) state update). Highly efficient [README.md:110](). |
| **Fast Mode** | `rwkv_v7_demo_fast.py` | Hybrid approach combining prefill efficiency with fast generation [README.md:112](). |

**Sources:** [README.md:106-113](), [RWKV-v7/rwkv_v7_demo.py:1-25]()

## Research and Performance

RWKV-v7 "Goose" is documented as the strongest linear-time and constant-space RNN architecture currently available [README.md:9](). 

- **MFU**: Achieves 35+% Model Flops Utilization (MFU) on H100 clusters [README.md:37]().
- **Throughput**: Reaches 10,000+ tokens/s on high-end hardware like RTX 5090 for large batches [README.md:27-31]().
- **Scaling**: Demonstrated stable training up to 7.2B parameters and beyond [README.md:37]().

**Sources:** [README.md:9-37](), [RWKV-v7/train_temp/README.md:51-54]()

---

# Page: RWKV-v8 with ROSA

# RWKV-v8 with ROSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-8-ROSA.png](RWKV-8-ROSA.png)
- [RWKV-8.md](RWKV-8.md)
- [RWKV-v8/251024_rosaQKV_L2_digit20.pth](RWKV-v8/251024_rosaQKV_L2_digit20.pth)
- [RWKV-v8/251024_rosaQKV_L4_digit40.pth](RWKV-v8/251024_rosaQKV_L4_digit40.pth)
- [RWKV-v8/251024_rosaQKV_run.py](RWKV-v8/251024_rosaQKV_run.py)
- [RWKV-v8/251105_reverse_L2.pth](RWKV-v8/251105_reverse_L2.pth)
- [RWKV-v8/251105_reverse_run.py](RWKV-v8/251105_reverse_run.py)
- [RWKV-v8/README.md](RWKV-v8/README.md)

</details>



## Purpose and Scope

This document describes **RWKV-v8 "Heron"**, which integrates **ROSA (Rapid Online Suffix Automaton)** with the RWKV architecture. RWKV-v8 is a community-driven evolution that augments the linear-complexity RNN strengths of RWKV-v7 with specialized pattern-matching and symbolic reasoning capabilities. 

This integration allows the model to excel at tasks requiring exact sequence manipulation—such as digit reversal and multi-digit arithmetic—while maintaining the constant-memory inference profile of the RWKV family.

**Sources:** [RWKV-v8/README.md:1-3]()

## Overview

RWKV-v8 "Heron" introduces ROSA as a mechanism to handle high-precision sequence tasks that traditional RNNs or Transformers often struggle with without extensive Chain-of-Thought (CoT). By incorporating a Suffix Automaton structure, the model can efficiently "copy and count" or perform long-range exact matches.

The development is supported by several community projects providing specialized training implementations, including `rosa_soft`, `wind_rosa`, and `ROSA-Tuning`.

**Sources:** [RWKV-v8/README.md:1-15](), [RWKV-v8/README.md:19-21]()

## ROSA Architecture and Implementation

### Logic Flow: Natural Language to Suffix Automaton

The following diagram bridges the high-level task of sequence matching to the specific implementation logic found in the RWKV-v8 demonstration scripts.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["'Reverse: 1 2 3 4 5'"]
        PatternMatch["Exact Suffix Matching"]
    end

    subgraph "Code Entity Space (251105_reverse_run.py)"
        SAMX["samx_qkv_slow<br/>(Suffix Automaton Construction)"]
        BatchRef["samx_qkv_batch_ref<br/>(Batch processing of QKV)"]
        LayerOp["samx_qkv_1bit_layer_op<br/>(Autograd Function)"]
        RosaModule["ROSA_QKV_B_1bit<br/>(Module Integration)"]
    end

    InputText --> RosaModule
    RosaModule --> LayerOp
    LayerOp --> BatchRef
    BatchRef --> SAMX
    SAMX --> PatternMatch
```

**Sources:** [RWKV-v8/251105_reverse_run.py:41-60](), [RWKV-v8/251105_reverse_run.py:74-83](), [RWKV-v8/251105_reverse_run.py:91-109]()

### Suffix Automaton Implementation Details

The core of the ROSA integration is the `samx_qkv_slow` function, which implements the suffix automaton logic. This function processes queries ($Q$), keys ($K$), and values ($V$) to perform rapid online matching.

| Code Entity | File Path | Role |
|:---|:---|:---|
| `samx_qkv_slow` | [RWKV-v8/251105_reverse_run.py:41-60]() | Core logic for Suffix Automaton matching. |
| `samx_qkv_batch_ref` | [RWKV-v8/251105_reverse_run.py:62-72]() | Wraps the automaton logic for PyTorch batch processing. |
| `samx_qkv_1bit_layer_op` | [RWKV-v8/251105_reverse_run.py:74-83]() | Custom autograd function for 1-bit ROSA operations. |
| `ROSA_QKV_B_1bit` | [RWKV-v8/251105_reverse_run.py:91-109]() | Integrates ROSA into the model block using `time_shift` and linear projections. |

**Sources:** [RWKV-v8/251105_reverse_run.py:41-109]()

## Architectural Relationship to RWKV-v7

RWKV-v8 uses the **RWKV-v7 'Goose'** time-mixing logic as its foundation, specifically the `RWKV_Tmix_x070` implementation and the `wind_backstepping` CUDA kernels.

```mermaid
graph TB
    subgraph "RWKV-v7 Core Components"
        WKV7["WindBackstepping<br/>(CUDA Kernel Wrapper)"]
        TMix["RWKV_Tmix_x070<br/>(Time-Mixing Layer)"]
    end

    subgraph "RWKV-v8 ROSA Augmentation"
        RosaQKV["ROSA_QKV_B_1bit<br/>(Pattern Matching)"]
    end

    Input["Input Tensor (x)"] --> TMix
    Input --> RosaQKV
    TMix --> WKV7
    WKV7 --> Output["Combined Hidden State"]
    RosaQKV --> Output
```

**Sources:** [RWKV-v8/251105_reverse_run.py:118-130](), [RWKV-v8/251105_reverse_run.py:144-165]()

## Key Demonstrations and Performance

RWKV-v8 has demonstrated exceptional performance on symbolic tasks with very low parameter counts.

### Digit Reversal
Using the `251105_reverse_run.py` script, a model with only **39.6K parameters** (L2-D32) achieves **99.6% accuracy** in reversing sequences of up to 120 digits.
- **Weights:** Loaded from `260123_reverse_L2.pth`.
- **Logic:** Combines `RWKV_Tmix_x070` with `ROSA_QKV_B_1bit`.

**Sources:** [RWKV-v8/251105_reverse_run.py:27-31](), [RWKV-v8/README.md:25-27]()

### Arithmetic without CoT
The `251024_rosaQKV_run.py` script demonstrates that a **1M parameter** model can solve 40-digit addition/subtraction with **99% digit accuracy** without using Chain-of-Thought.
- **Weights:** Loaded from `251024_rosaQKV_L4_digit40.pth`.
- **Vocab Size:** 13 (digits + operators).

**Sources:** [RWKV-v8/251024_rosaQKV_run.py:19-25](), [RWKV-v8/README.md:29-31]()

### Training and Loss Progressions
Different ROSA configurations result in varying convergence levels:
- **ROSA-only Embedding:** Loss ~0.65 ([RWKV-v8/README.md:37]())
- **1-bit ROSA:** Loss ~0.4 ([RWKV-v8/README.md:39]())
- **4-bit ROSA:** Loss ~0.25 ([RWKV-v8/README.md:41]())

## CUDA Kernel Support

RWKV-v8 utilizes the high-performance `wind_backstepping` kernel developed for RWKV-v7 to manage the RNN state updates efficiently.

- **Forward Pass:** `torch.ops.wind_backstepping.forward` processes weights ($w$), queries ($q$), keys ($k$), values ($v$), and additional parameters ($z, b$). [RWKV-v8/251105_reverse_run.py:128]()
- **Backward Pass:** `torch.ops.wind_backstepping.backward` computes gradients for all input tensors. [RWKV-v8/251105_reverse_run.py:137]()
- **Kernel Compilation:** Uses `torch.utils.cpp_extension.load` to compile `cuda/wkv7_cuda.cu` and `cuda/wkv7_op.cpp`. [RWKV-v8/251105_reverse_run.py:113-117]()

**Sources:** [RWKV-v8/251105_reverse_run.py:113-142]()

## Community Extensions

The RWKV-v8 ecosystem is expanded by several external repositories:
- **Training Implementations:** `rosa_soft`, `wind_rosa`, and `ROSA-Tuning`.
- **Enhanced Architectures:** `rosa-plus` by bcml-ai.
- **Logic Frameworks:** `RASP` (x-0D/RASP).

**Sources:** [RWKV-v8/README.md:5-13]()

---

# Page: RWKV-v5

# RWKV-v5

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v5-benchmark-1.png](RWKV-v5-benchmark-1.png)
- [RWKV-v5-minipile.png](RWKV-v5-minipile.png)
- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/cuda/wkv6state_cuda.cu](RWKV-v5/cuda/wkv6state_cuda.cu)
- [RWKV-v5/cuda/wkv6state_op.cpp](RWKV-v5/cuda/wkv6state_op.cpp)
- [RWKV-v5/rwkv_v6_demo.py](RWKV-v5/rwkv_v6_demo.py)
- [RWKV-v5/src/dataset.py](RWKV-v5/src/dataset.py)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)
- [RWKV-v5/train.py](RWKV-v5/train.py)

</details>



## Purpose and Scope

This document describes the RWKV-v5 model implementation located in the `RWKV-v5/` directory. RWKV-v5 introduced multi-head attention support and featured three architectural variants: **x052**, **x060**, and **x070**. Each variant has progressively sophisticated features including LoRA-based time-mixing, dynamic time decay, and optimized CUDA kernels (WKV5, WKV6, and WKV7).

The implementation supports both training and inference, with specialized kernels for state-tuning and chunk-based processing via the wind backstepping algorithm.

## Architecture Variants

RWKV-v5 provides three architectural variants that can be selected via the `RWKV_MY_TESTING` environment variable [RWKV-v5/src/model.py:21-23]().

| Variant | Environment Flag | CUDA Kernel | Key Features |
|---------|-----------------|-------------|--------------|
| x052 | `'x052'` | WKV5 | Basic multi-head, simple time-mixing [RWKV-v5/src/model.py:241-323]() |
| x060 | `'x060'` | WKV6 | LoRA-based dynamic mixing, dynamic decay [RWKV-v5/src/model.py:325-410]() |
| x070 | `'x070'` | WKV7 | Wind backstepping algorithm, chunk-based processing [RWKV-v5/src/model.py:44-75]() |

The variant determines which CUDA kernel is loaded and which `RWKV_Tmix` class is instantiated for the time-mixing layers.

**Variant Selection and CUDA Kernel Loading**

```mermaid
graph TB
    EnvVar["Environment: RWKV_MY_TESTING"]
    
    subgraph "x052 Variant"
        x052Check["'x052' in RWKV_MY_TESTING"]
        WKV5Load["load wkv5_cuda<br/>wkv5_op.cpp + wkv5_cuda.cu"]
        WKV5Class["WKV_5 autograd function"]
        RUN5["RUN_CUDA_RWKV5(B,T,C,H,r,k,v,w,u)"]
        Tmix052["RWKV_Tmix_x052"]
    end
    
    subgraph "x060 Variant"
        x060Check["'x060' in RWKV_MY_TESTING"]
        StateCheck["RWKV_TRAIN_TYPE == 'states'"]
        WKV6Load["load wkv6_cuda<br/>wkv6_op.cpp + wkv6_cuda.cu"]
        WKV6StateLoad["load wkv6state_cuda<br/>wkv6state_op.cpp + wkv6state_cuda.cu"]
        WKV6Class["WKV_6 autograd function"]
        WKV6StateClass["WKV_6STATE autograd function"]
        RUN6["RUN_CUDA_RWKV6(r,k,v,w,u)"]
        RUN6State["RUN_CUDA_RWKV6_STATE(B,T,C,H,r,k,v,w,u,s)"]
        Tmix060["RWKV_Tmix_x060"]
        Tmix060State["RWKV_Tmix_x060_state"]
    end
    
    subgraph "x070 Variant"
        x070Check["'x070' in RWKV_MY_TESTING"]
        WKV7Load["load wind_backstepping<br/>wkv7_op.cpp + wkv7_cuda.cu"]
        WindClass["WindBackstepping autograd function"]
        RUN7["RUN_CUDA_RWKV7g(q,w,k,v,a,b)"]
        Tmix070["RWKV_Tmix_x070"]
    end
    
    EnvVar --> x052Check
    EnvVar --> x060Check
    EnvVar --> x070Check
    
    x052Check --> WKV5Load
    WKV5Load --> WKV5Class
    WKV5Class --> RUN5
    RUN5 --> Tmix052
    
    x060Check --> StateCheck
    StateCheck -->|Yes| WKV6StateLoad
    StateCheck -->|No| WKV6Load
    WKV6Load --> WKV6Class
    WKV6Class --> RUN6
    RUN6 --> Tmix060
    WKV6StateLoad --> WKV6StateClass
    WKV6StateClass --> RUN6State
    RUN6State --> Tmix060State
    
    x070Check --> WKV7Load
    WKV7Load --> WindClass
    WindClass --> RUN7
    RUN7 --> Tmix070
```

Sources: [RWKV-v5/src/model.py:44-76](), [RWKV-v5/src/model.py:77-181](), [RWKV-v5/src/model.py:183-234]()

## RWKV-v5 x052: Basic Multi-Head Architecture

### Overview

The x052 variant is the foundational RWKV-v5 architecture with multi-head support and basic time-mixing parameters. It uses the WKV5 CUDA kernel for efficient computation [RWKV-v5/src/model.py:241-323]().

### Time-Mixing Architecture (x052)

The `RWKV_Tmix_x052` class implements the time-mixing mechanism with the following components [RWKV-v5/src/model.py:241-252]():

**Key Parameters:**
- `time_mix_k`, `time_mix_v`, `time_mix_r`, `time_mix_g`: Static time-mixing factors for key, value, receptance, and gate.
- `time_decay`: Per-head decay speeds (learned, shaped as `[n_head, head_size]`) [RWKV-v5/src/model.py:254-267]().
- `time_faaaa`: Per-head bonus parameter (u parameter in WKV formulation) [RWKV-v5/src/model.py:269-278]().
- `head_size_divisor`: Scaling divisor for GroupNorm [RWKV-v5/train.py:68]().

**Architecture Diagram: RWKV_Tmix_x052**

```mermaid
graph TB
    Input["x: [B, T, C]"]
    
    subgraph "Time Shifting"
        TimeShift["time_shift: ZeroPad2d"]
        xx["xx = time_shift(x)"]
    end
    
    subgraph "Time Mixing"
        MixK["xk = x * time_mix_k + xx * (1 - time_mix_k)"]
        MixV["xv = x * time_mix_v + xx * (1 - time_mix_v)"]
        MixR["xr = x * time_mix_r + xx * (1 - time_mix_r)"]
        MixG["xg = x * time_mix_g + xx * (1 - time_mix_g)"]
    end
    
    subgraph "Linear Projections"
        Recept["receptance: Linear(n_embd, dim_att)"]
        Key["key: Linear(n_embd, dim_att)"]
        Value["value: Linear(n_embd, dim_att)"]
        Gate["gate: Linear(n_embd, dim_att)"]
    end
    
    subgraph "WKV5 CUDA Kernel"
        WKV5["RUN_CUDA_RWKV5(B, T, C, H, r, k, v, w, u)<br/>w=time_decay, u=time_faaaa"]
        WKVOut["x: [B, T, C]"]
    end
    
    subgraph "Post-Processing"
        GroupNorm["ln_x: GroupNorm(n_head, dim_att)"]
        Normalize["x / head_size_divisor"]
        Output["output: Linear(dim_att, n_embd)"]
        GateMul["x * g"]
    end
    
    Result["Output: [B, T, C]"]
    
    Input --> TimeShift
    TimeShift --> xx
    xx --> MixK
    xx --> MixV
    xx --> MixR
    xx --> MixG
    
    MixK --> Key
    MixV --> Value
    MixR --> Recept
    MixG --> Gate
    
    Key --> WKV5
    Value --> WKV5
    Recept --> WKV5
    Gate --> GateMul
    
    WKV5 --> WKVOut
    WKVOut --> Normalize
    Normalize --> GroupNorm
    GroupNorm --> Output
    Output --> GateMul
    GateMul --> Result
```

Sources: [RWKV-v5/src/model.py:241-323]()

## RWKV-v5 x060: LoRA-Based Dynamic Mixing

### Overview

The x060 variant introduces **dynamic time-mixing** and **dynamic time-decay** through low-rank adaptation (LoRA). Instead of static mixing parameters, x060 computes data-dependent mixing factors for each token [RWKV-v5/src/model.py:325-410]().

### Dynamic Time-Mixing Mechanism

**Key Innovation:** The base time-mixing parameters (`time_maa_*`) are augmented by LoRA layers that compute token-specific adjustments [RWKV-v5/rwkv_v6_demo.py:105-131]().

**LoRA Parameters:**
- `time_maa_w1`: `[n_embd, D_MIX_LORA*5]` where `D_MIX_LORA=32` [RWKV-v5/src/model.py:330-331]().
- `time_maa_w2`: `[5, D_MIX_LORA, n_embd]` [RWKV-v5/src/model.py:332]().
- Generates 5 adjustment vectors: `mw, mk, mv, mr, mg` for w, k, v, r, g respectively [RWKV-v5/rwkv_v6_demo.py:114]().

**Dynamic Time Decay:**
- `time_decay_w1`: `[n_embd, D_DECAY_LORA]` where `D_DECAY_LORA=64` [RWKV-v5/src/model.py:333]().
- `time_decay_w2`: `[D_DECAY_LORA, dim_att]` [RWKV-v5/src/model.py:334]().
- Computes token-specific decay adjustment: `ww = tanh(xw @ time_decay_w1) @ time_decay_w2` [RWKV-v5/rwkv_v6_demo.py:128]().

**RWKV_Tmix_x060 Architecture**

```mermaid
graph TB
    Input["x: [B, T, C]"]
    
    subgraph "Time Difference"
        Shift["xx = time_shift(x) - x"]
    end
    
    subgraph "LoRA-Based Dynamic Mixing"
        Base["xxx = x + xx * time_maa_x"]
        Tanh["tanh(xxx @ time_maa_w1)"]
        Reshape["reshape to [B*T, 5, D_MIX_LORA]"]
        BMM["bmm with time_maa_w2"]
        Unbind["unbind → mw, mk, mv, mr, mg"]
    end
    
    subgraph "Adjusted Mixing"
        AdjW["xw = x + xx * (time_maa_w + mw)"]
        AdjK["xk = x + xx * (time_maa_k + mk)"]
        AdjV["xv = x + xx * (time_maa_v + mv)"]
        AdjR["xr = x + xx * (time_maa_r + mr)"]
        AdjG["xg = x + xx * (time_maa_g + mg)"]
    end
    
    subgraph "Dynamic Decay"
        DecayAdj["ww = tanh(xw @ time_decay_w1) @ time_decay_w2"]
        FinalDecay["w = time_decay + ww"]
    end
    
    subgraph "Projections and WKV6"
        Proj["r = receptance(xr)<br/>k = key(xk)<br/>v = value(xv)<br/>g = silu(gate(xg))"]
        WKV6["RUN_CUDA_RWKV6(r, k, v, w, u=time_faaaa)"]
    end
    
    subgraph "Output"
        Norm["GroupNorm (ln_x)"]
        Out["output(x * g)"]
    end
    
    Input --> Shift
    Shift --> Base
    Base --> Tanh
    Tanh --> Reshape
    Reshape --> BMM
    BMM --> Unbind
    
    Unbind --> AdjW
    Unbind --> AdjK
    Unbind --> AdjV
    Unbind --> AdjR
    Unbind --> AdjG
    
    AdjW --> DecayAdj
    DecayAdj --> FinalDecay
    
    AdjK --> Proj
    AdjV --> Proj
    AdjR --> Proj
    AdjG --> Proj
    FinalDecay --> WKV6
    Proj --> WKV6
    
    WKV6 --> Norm
    Norm --> Out
```

Sources: [RWKV-v5/src/model.py:325-410](), [RWKV-v5/rwkv_v6_demo.py:105-148]()

### State-Tuning Variant (x060_state)

The `RWKV_Tmix_x060_state` class adds a trainable initial state parameter `time_state` shaped as `[n_head, head_size, head_size]` [RWKV-v5/src/model.py:414-432](). This enables **state-tuning**, where only the initial recurrent state is trained while keeping model weights frozen.

**State-Tuning Features:**
- Trainable parameter: `time_state = nn.Parameter(torch.zeros(n_head, head_size, head_size))` [RWKV-v5/src/model.py:432]().
- Uses `RUN_CUDA_RWKV6_STATE` function which accepts the state tensor [RWKV-v5/src/model.py:129-130]().
- Requires `RWKV_TRAIN_TYPE='states'` environment variable [RWKV-v5/src/model.py:78]().

Sources: [RWKV-v5/src/model.py:414-513](), [RWKV-v5/src/model.py:78-130]()

### WKV6 CUDA Kernel

The WKV6 kernel is optimized for the x060 architecture with improved memory access patterns and support for the dynamic decay computation [RWKV-v5/cuda/wkv6_cuda.cu:7-65]().

**WKV6 Forward Kernel Structure**

```mermaid
graph TB
    subgraph "Kernel Configuration"
        Grid["Grid: dim3(B * H)"]
        Block["Block: dim3(HEAD_SIZE)"]
        Threads["Each thread handles one channel"]
    end
    
    subgraph "Shared Memory"
        SharedR["__shared__ float r[HEAD_SIZE]"]
        SharedK["__shared__ float k[HEAD_SIZE]"]
        SharedU["__shared__ float u[HEAD_SIZE]"]
        SharedW["__shared__ float w[HEAD_SIZE]"]
    end
    
    subgraph "Per-Thread State"
        State["float state[HEAD_SIZE] = {0}"]
    end
    
    subgraph "Time Loop: t=0 to T-1"
        LoadW["w[i] = exp(-exp(float(_w[t])))"]
        LoadRKV["r[i] = _r[t]<br/>k[i] = _k[t]<br/>v = _v[t]"]
        Compute["y = Σ r[j] * (u[j]*k[j]*v + state[j])"]
        UpdateState["state[j] = state[j]*w[j] + k[j]*v"]
        Store["_y[t] = y"]
    end
    
    Grid --> Block
    Block --> Threads
    Threads --> SharedR
    Threads --> SharedK
    Threads --> SharedU
    Threads --> SharedW
    Threads --> State
    
    State --> LoadW
    LoadW --> LoadRKV
    LoadRKV --> Compute
    Compute --> UpdateState
    UpdateState --> Store
    Store -->|next t| LoadW
```

Sources: [RWKV-v5/cuda/wkv6_cuda.cu:7-65]()

## RWKV-v5 x070: Wind Backstepping

### Overview

The x070 variant introduces the **wind backstepping algorithm**, a chunk-based processing method that improves computational efficiency for long sequences [RWKV-v5/src/model.py:44-76]().

### Wind Backstepping Algorithm

**Key Concepts:**
- Sequences are divided into chunks of `CHUNK_LEN=16` tokens [RWKV-v5/src/model.py:45]().
- States are checkpointed at chunk boundaries [RWKV-v5/src/model.py:58]().
- Memory usage: `[B, H, T//CHUNK_LEN, C, C]` for state checkpoints [RWKV-v5/src/model.py:58]().

**WindBackstepping Autograd Function**

```mermaid
graph TB
    subgraph "Forward Pass"
        InputF["Inputs:<br/>w, q, k, v, z, b<br/>[B, T, H, C] bfloat16"]
        Assert["Assert: T % CHUNK_LEN == 0"]
        AllocY["Allocate y: [B, T, H, C]"]
        AllocS["Allocate s: [B, H, T//CHUNK_LEN, C, C]"]
        AllocSA["Allocate sa: [B, T, H, C]"]
        CUDAFwd["torch.ops.wind_backstepping.forward"]
        SaveCtx["Save for backward:<br/>w, q, k, v, z, b, s, sa"]
        OutputF["Return y"]
    end
    
    subgraph "Backward Pass"
        InputB["Input: dy [B, T, H, C]"]
        LoadCtx["Load saved tensors"]
        AllocGrads["Allocate dw, dq, dk, dv, dz, db"]
        CUDABwd["torch.ops.wind_backstepping.backward"]
        OutputB["Return dw, dq, dk, dv, dz, db"]
    end
    
    InputF --> Assert
    Assert --> AllocY
    AllocY --> AllocS
    AllocS --> AllocSA
    AllocSA --> CUDAFwd
    CUDAFwd --> SaveCtx
    SaveCtx --> OutputF
    
    InputB --> LoadCtx
    LoadCtx --> AllocGrads
    AllocGrads --> CUDABwd
    CUDABwd --> OutputB
```

Sources: [RWKV-v5/src/model.py:50-75]()

## Model Components and Configuration

### Head Size Configuration

RWKV-v5 uses the `RWKV_HEAD_SIZE_A` environment variable to configure the head size for multi-head attention [RWKV-v5/src/model.py:42]().

**Common Parameters:**
- `HEAD_SIZE`: Typically 64 [RWKV-v5/train.py:67]().
- `head_size_divisor`: Defaults to 8 [RWKV-v5/train.py:68]().

Sources: [RWKV-v5/src/model.py:42](), [RWKV-v5/train.py:67-68]()

### Precision Requirements

All RWKV-v5 CUDA kernels require **bfloat16** precision for input tensors [RWKV-v5/src/model.py:55]().

**Assertions in WKV6_STATE:**
```python
assert r.dtype == torch.bfloat16
assert k.dtype == torch.bfloat16
assert v.dtype == torch.bfloat16
assert w.dtype == torch.bfloat16
assert u.dtype == torch.bfloat16
assert s.dtype == torch.bfloat16
```

Sources: [RWKV-v5/src/model.py:86-91]()

### Performance Optimization Flags

All RWKV-v5 CUDA kernels are compiled with aggressive optimization [RWKV-v5/src/model.py:47]().

```cpp
flags = ["-res-usage", "--use_fast_math", "-O3", "-Xptxas -O3", "--extra-device-vectorization"]
```

Sources: [RWKV-v5/src/model.py:47](), [RWKV-v5/src/model.py:80](), [RWKV-v5/src/model.py:133]()

---

# Page: RWKV-v4neo

# RWKV-v4neo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/20B_tokenizer.json](RWKV-v4neo/20B_tokenizer.json)
- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/cuda/wkv_cuda.cu](RWKV-v4neo/cuda/wkv_cuda.cu)
- [RWKV-v4neo/cuda/wkv_cuda_bf16.cu](RWKV-v4neo/cuda/wkv_cuda_bf16.cu)
- [RWKV-v4neo/cuda/wkv_op.cpp](RWKV-v4neo/cuda/wkv_op.cpp)
- [RWKV-v4neo/cuda/wkv_op_bf16.cpp](RWKV-v4neo/cuda/wkv_op_bf16.cpp)
- [RWKV-v4neo/src/__init__.py](RWKV-v4neo/src/__init__.py)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v4neo/src/model_img.py](RWKV-v4neo/src/model_img.py)
- [RWKV-v4neo/src/trainer.py](RWKV-v4neo/src/trainer.py)
- [RWKV-v4neo/train.py](RWKV-v4neo/train.py)

</details>



RWKV-v4neo is the production-ready version of RWKV-v4, featuring optimized multi-head WKV kernels, robust training infrastructure, and extensive model capabilities. This version introduces the WKV5 CUDA kernel with `HEAD_SIZE` templating, BFloat16 support, and production-grade training orchestration with DeepSpeed integration.

## Architecture Overview

RWKV-v4neo maintains the core RWKV architecture while introducing critical optimizations for production deployment. The primary enhancement is the WKV5 kernel with compile-time `HEAD_SIZE` configuration and multi-head support through templated CUDA kernels.

```mermaid
graph TB
    subgraph "RWKV-v4neo Model Structure"
        RWKV["RWKV<br/>(pl.LightningModule)<br/>src/model.py:717-867"]
        
        Embedding["emb<br/>(nn.Embedding)<br/>vocab_size → n_embd"]
        Blocks["blocks<br/>(nn.ModuleList)<br/>n_layer × Block"]
        LNOut["ln_out<br/>(nn.LayerNorm)"]
        Head["head<br/>(nn.Linear)<br/>n_embd → vocab_size"]
        
        Block["Block<br/>src/model.py:627-697"]
        LN1["ln1<br/>(nn.LayerNorm)"]
        LN2["ln2<br/>(nn.LayerNorm)"]
        
        TimeMix_Choice{"RWKV_MY_TESTING?"}
        TimeMix_V5["RWKV_TimeMix_RWKV5<br/>src/model.py:371-453<br/>WKV5 with multi-head"]
        TimeMix_V5P["RWKV_TimeMix_RWKV5_Preview<br/>src/model.py:139-308<br/>Chunk-based attention"]
        TimeMix_Base["RWKV_TimeMix<br/>src/model.py:460-560<br/>Base WKV"]
        
        ChannelMix_Choice{"Testing Mode?"}
        ChannelMix["RWKV_ChannelMix<br/>src/model.py:564-591"]
        MishGLU["MishGLU<br/>src/model.py:593-620"]
    end
    
    RWKV --> Embedding
    Embedding --> Blocks
    Blocks --> LNOut
    LNOut --> Head
    
    Blocks --> Block
    Block --> LN1
    LN1 --> TimeMix_Choice
    TimeMix_Choice -->|"r4"| TimeMix_V5
    TimeMix_Choice -->|"r/r2/r3"| TimeMix_V5P
    TimeMix_Choice -->|"default"| TimeMix_Base
    
    Block --> LN2
    LN2 --> ChannelMix_Choice
    ChannelMix_Choice -->|"g"| MishGLU
    ChannelMix_Choice -->|"default"| ChannelMix
```

**Sources:** [RWKV-v4neo/src/model.py:717-867](), [RWKV-v4neo/src/model.py:627-697](), [RWKV-v4neo/src/model.py:371-453]()

### Core Model Classes

The `RWKV` class ([RWKV-v4neo/src/model.py:717-867]()) extends PyTorch Lightning's `LightningModule` and implements:

- **Embedding Layer**: Token embedding with configurable vocabulary size.
- **Stacked Blocks**: `n_layer` blocks, each containing time-mixing and channel-mixing.
- **Output Head**: Linear projection from `n_embd` to `vocab_size`.
- **Optional Features**: Position embeddings (`my_pos_emb`), tiny attention (`tiny_att_dim`), and head QK mechanism (`head_qk`).

**Key Attributes:**
- `args.n_embd`: Embedding dimension.
- `args.dim_att`: Attention dimension (defaults to `n_embd`).
- `args.dim_ffn`: Feed-forward dimension (defaults to `n_embd * 4`).
- `args.n_layer`: Number of transformer blocks.

**Sources:** [RWKV-v4neo/src/model.py:717-746]()

## WKV5 CUDA Kernel Implementation

The WKV5 kernel represents a significant optimization, introducing multi-head support with compile-time `HEAD_SIZE` configuration and `float4` vectorization.

```mermaid
graph TB
    subgraph "WKV5 Integration Architecture"
        Python["Python Layer:<br/>RWKV_TimeMix_RWKV5.forward()"]
        AutogradFunc["WKV_5<br/>(torch.autograd.Function)<br/>src/model.py:320-364"]
        
        Forward["WKV_5.forward()<br/>Assertions + Preprocessing"]
        Backward["WKV_5.backward()<br/>Gradient Computation"]
        
        CPPBinding["wkv5_op.cpp<br/>PyBind11 Interface<br/>TORCH_LIBRARY registration"]
        
        CUDAForward["kernel_forward&lt;bf16&gt;<br/>wkv5_cuda.cu:6-62<br/>Grid: B*H blocks<br/>Block: _N_ threads"]
        CUDABackward["kernel_backward&lt;bf16&gt;<br/>wkv5_cuda.cu:64-188<br/>Multiple state passes"]
        
        CompileTime["Compile-Time Config:<br/>HEAD_SIZE=_N_<br/>(environment variable)"]
    end
    
    Python --> AutogradFunc
    AutogradFunc --> Forward
    AutogradFunc --> Backward
    
    Forward --> CPPBinding
    Backward --> CPPBinding
    
    CPPBinding --> CUDAForward
    CPPBinding --> CUDABackward
    
    CompileTime -.configures.-> CUDAForward
    CompileTime -.configures.-> CUDABackward
```

**Sources:** [RWKV-v4neo/src/model.py:315-367](), [RWKV-v4neo/cuda/wkv5_cuda.cu:1-203](), [RWKV-v4neo/cuda/wkv5_op.cpp:1-23]()

### WKV5 Kernel Features

The WKV5 implementation introduces several key optimizations:

1. **Multi-Head Support**: Processes `H` heads in parallel, with `HEAD_SIZE` (`_N_`) compiled as a template parameter. [RWKV-v4neo/cuda/wkv5_cuda.cu:7-12]()
2. **BFloat16 Precision**: Inputs/outputs use `bf16` dtype for memory efficiency. [RWKV-v4neo/cuda/wkv5_op.cpp:3-13]()
3. **Float4 Vectorization**: Inner loops use `float4` SIMD operations for 4x throughput. [RWKV-v4neo/cuda/wkv5_cuda.cu:36-59]()
4. **Shared Memory**: Caches `r`, `k`, `u`, `w` arrays in shared memory per block. [RWKV-v4neo/cuda/wkv5_cuda.cu:17]()
5. **State Management**: Maintains per-thread state arrays for recurrent computation. [RWKV-v4neo/cuda/wkv5_cuda.cu:18]()

**Kernel Launch Configuration:**
- Grid dimensions: `B * H` blocks (one per batch-head pair). [RWKV-v4neo/cuda/wkv5_cuda.cu:194]()
- Block dimensions: `_N_` threads (`HEAD_SIZE` threads per block). [RWKV-v4neo/cuda/wkv5_cuda.cu:194]()

**Sources:** [RWKV-v4neo/cuda/wkv5_cuda.cu:6-62](), [RWKV-v4neo/cuda/wkv5_cuda.cu:190-202]()

### WKV5 Backward Pass

The backward kernel ([RWKV-v4neo/cuda/wkv5_cuda.cu:64-188]()) implements gradient computation through four separate state accumulation passes:

1. **Pass 1**: Compute `gr` (gradient of `r`) using forward state propagation. [RWKV-v4neo/cuda/wkv5_cuda.cu:94-116]()
2. **Pass 2**: Compute `gw` (gradient of `w`) using two auxiliary states (`saaaa`, `sbbbb`). [RWKV-v4neo/cuda/wkv5_cuda.cu:119-143]()
3. **Pass 3**: Compute `gk` (gradient of `k`) using backward state propagation (`scccc`). [RWKV-v4neo/cuda/wkv5_cuda.cu:145-165]()
4. **Pass 4**: Compute `gv` (gradient of `v`) using backward state propagation (`sdddd`). [RWKV-v4neo/cuda/wkv5_cuda.cu:167-187]()

**Sources:** [RWKV-v4neo/cuda/wkv5_cuda.cu:64-188]()

## Training Infrastructure

RWKV-v4neo includes production-grade training infrastructure with sophisticated learning rate scheduling, checkpoint management, and distributed training support via PyTorch Lightning and DeepSpeed.

```mermaid
graph TB
    subgraph "Training Pipeline Components"
        TrainScript["train.py<br/>Entry Point"]
        
        TrainCallback["train_callback<br/>src/trainer.py:25-200<br/>LR scheduling, logging, checkpointing"]
        
        OnBatchStart["on_train_batch_start<br/>• Compute LR (warmup/decay/cosine)<br/>• Update optimizer param groups"]
        
        OnBatchEnd["on_train_batch_end<br/>• Log loss, LR, tokens/sec<br/>• WandB integration"]
        
        MySave["my_save()<br/>src/trainer.py:7-23<br/>• DeepSpeed Stage 3 support<br/>• AWS S3 upload (async)"]
    end
    
    TrainScript --> TrainCallback
    TrainCallback --> OnBatchStart
    TrainCallback --> OnBatchEnd
    OnBatchEnd --> MySave
```

**Sources:** [RWKV-v4neo/src/trainer.py:25-200](), [RWKV-v4neo/src/trainer.py:7-23]()

### Learning Rate Scheduling

The `train_callback` implements three LR scheduling modes ([RWKV-v4neo/src/trainer.py:36-73]()):

- **Linear Decay**: Triggered if `lr_final == 0`. [RWKV-v4neo/src/trainer.py:46-47]()
- **Exponential Decay**: Default mode using `math.exp`. [RWKV-v4neo/src/trainer.py:48-49]()
- **Cosine Decay**: Triggered if `my_exit_tokens != 0`, calculating progress based on total tokens. [RWKV-v4neo/src/trainer.py:53-64]()

**Warmup**: First `warmup_steps` use linear warmup: `lr = lr * (0.2 + 0.8 * step / warmup_steps)`. [RWKV-v4neo/src/trainer.py:72-73]()

**Sources:** [RWKV-v4neo/src/trainer.py:36-73]()

### Layerwise Learning Rate Scaling

The model applies different learning rate scales to parameter groups to accelerate convergence ([RWKV-v4neo/src/model.py:747-811]()):

- `time_decay`: LR scale up to 3x in certain stages. [RWKV-v4neo/src/model.py:750-754]()
- `time_faaaa`: LR scale 2x. [RWKV-v4neo/src/model.py:785-789]()
- `time_mix`: LR scale 2x. [RWKV-v4neo/src/model.py:771-784]()

**Sources:** [RWKV-v4neo/src/model.py:747-811]()

### Checkpoint Management

The `my_save()` function ([RWKV-v4neo/src/trainer.py:7-23]()) handles checkpointing:
- **AWS S3 Integration**: Automatically moves checkpoints to S3 for specific model runs (e.g., `14b-run1`). [RWKV-v4neo/src/trainer.py:8-18]()
- **DeepSpeed Stage 3**: Uses `trainer.save_checkpoint` for distributed weights. [RWKV-v4neo/src/trainer.py:20-21]()

**Sources:** [RWKV-v4neo/src/trainer.py:7-23]()

## Image Model Extension

RWKV-v4neo includes an image autoencoder (`RWKV_IMG`) using perceptual losses and RWKV-style encoders/decoders.

```mermaid
graph LR
    subgraph "RWKV_IMG Architecture"
        Input["RGB Image<br/>(B, 3, H, W)"]
        
        Encoder["R_ENCODER<br/>src/model_img.py:166-225<br/>• 8x downsampling<br/>• Conv blocks"]
        
        Code["Latent Code<br/>(B, my_img_bit, H/8, W/8)<br/>Sigmoid → ToBinary"]
        
        Decoder["R_DECODER<br/>src/model_img.py:229-285<br/>• 8x upsampling<br/>• Pixel shuffle"]
        
        Output["RGB Reconstruction"]
        
        DISTS["DISTS Loss<br/>src/model_img.py:52-149<br/>Perceptual similarity"]
    end
    
    Input --> Encoder
    Encoder --> Code
    Code --> Decoder
    Decoder --> Output
    Input --> DISTS
    Output --> DISTS
```

**Sources:** [RWKV-v4neo/src/model_img.py:166-285](), [RWKV-v4neo/src/model_img.py:52-149]()

### Perceptual Similarity (DISTS)

The `DISTS` class ([RWKV-v4neo/src/model_img.py:52-149]()) implements a perceptual similarity metric using a pre-trained VGG16 backbone. It computes mean and variance similarity across multiple feature stages to assess image reconstruction quality beyond simple L1/L2 pixel losses. [RWKV-v4neo/src/model_img.py:129-143]()

**Sources:** [RWKV-v4neo/src/model_img.py:52-149]()

## Configuration and Precision

RWKV-v4neo supports multiple precision modes via the `RWKV_FLOAT_MODE` environment variable:

- **bf16**: Optimized for NVIDIA Ampere+ GPUs using custom BFloat16 kernels. [RWKV-v4neo/src/model.py:45-78]()
- **fp16**: Standard half-precision. [RWKV-v4neo/src/model.py:104-105]()
- **32**: Full float32 precision for debugging or older hardware. [RWKV-v4neo/src/model.py:89-93]()

**JIT Support**: Optional TorchScript JIT compilation can be enabled via `RWKV_JIT_ON="1"`. [RWKV-v4neo/src/model.py:31-33]()

**Sources:** [RWKV-v4neo/src/model.py:31-132]()

---

# Page: RWKV-v4 (Legacy)

# RWKV-v4 (Legacy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v1/src/__init__.py](RWKV-v1/src/__init__.py)
- [RWKV-v1/src/model.py](RWKV-v1/src/model.py)
- [RWKV-v1/src/trainer.py](RWKV-v1/src/trainer.py)
- [RWKV-v1/src/utils.py](RWKV-v1/src/utils.py)
- [RWKV-v1/train.py](RWKV-v1/train.py)
- [RWKV-v2-RNN/enwik8-vocab.json](RWKV-v2-RNN/enwik8-vocab.json)
- [RWKV-v2-RNN/run.py](RWKV-v2-RNN/run.py)
- [RWKV-v2-RNN/src/model_run.py](RWKV-v2-RNN/src/model_run.py)
- [RWKV-v2-RNN/train.py](RWKV-v2-RNN/train.py)
- [RWKV-v3/src/model_run.py](RWKV-v3/src/model_run.py)
- [RWKV-v3/src/trainer.py](RWKV-v3/src/trainer.py)
- [RWKV-v3/train.py](RWKV-v3/train.py)
- [RWKV-v4/20B_tokenizer.json](RWKV-v4/20B_tokenizer.json)
- [RWKV-v4/cuda/wkv_cuda.cu](RWKV-v4/cuda/wkv_cuda.cu)
- [RWKV-v4/cuda/wkv_op.cpp](RWKV-v4/cuda/wkv_op.cpp)
- [RWKV-v4/run.py](RWKV-v4/run.py)
- [RWKV-v4/src/model.py](RWKV-v4/src/model.py)
- [RWKV-v4/src/model_run.py](RWKV-v4/src/model_run.py)
- [RWKV-v4/train.py](RWKV-v4/train.py)
- [RWKV-v4/verify.py](RWKV-v4/verify.py)

</details>



## Purpose and Scope

This page documents the original RWKV-v4 implementation, which serves as the foundational architecture for all subsequent RWKV versions. RWKV-v4 introduces the core concepts of time-mixing and channel-mixing with the basic WKV (Weighted Key-Value) CUDA kernel. This version is considered legacy and is primarily maintained for historical reference and compatibility.

For production use, see [RWKV-v4neo](#3.4). For the latest architecture, see [RWKV-v7 'Goose/Heron'](#3.1).

## Architecture Overview

RWKV-v4 implements a transformer-alternative architecture using the `GPT` class as the top-level model container. The model achieves linear complexity through recurrent state management instead of quadratic attention.

### Model Class Hierarchy

```mermaid
graph TB
    GPT["RWKV_GPT<br/>(src/model_run.py)"]
    Embedding["nn.Embedding<br/>(Token Embeddings)"]
    Blocks["nn.Sequential<br/>(Layer Stack)"]
    Block["Block<br/>(Single Layer)"]
    LN_Out["nn.LayerNorm<br/>(Final Normalization)"]
    Head["nn.Linear<br/>(Output Projection)"]
    
    LN0["nn.LayerNorm<br/>(ln0, layer 0 only)"]
    LN1["nn.LayerNorm<br/>(ln1)"]
    LN2["nn.LayerNorm<br/>(ln2)"]
    TimeMix["RWKV_TimeMix<br/>(Attention Replacement)"]
    ChannelMix["RWKV_ChannelMix<br/>(FFN Replacement)"]
    
    GPT --> Embedding
    GPT --> Blocks
    GPT --> LN_Out
    GPT --> Head
    
    Blocks --> Block
    Block --> LN0
    Block --> LN1
    Block --> LN2
    Block --> TimeMix
    Block --> ChannelMix
    
    subgraph "GPT Model Structure"
        GPT
        Embedding
        Blocks
        LN_Out
        Head
    end
    
    subgraph "Block Internal Structure"
        Block
        LN0
        LN1
        LN2
        TimeMix
        ChannelMix
    end
```

**Sources:** [RWKV-v4/src/model_run.py:150-175](), [RWKV-v4/src/model_run.py:177-210]()

### Time-Mixing Layer (RWKV_TimeMix)

The `RWKV_TimeMix` class replaces traditional multi-head attention with a linear-complexity recurrent mechanism. It uses three learned projections (key, value, receptance) and applies the WKV operation.

```mermaid
graph LR
    Input["x<br/>(B, T, C)"]
    TimeShift["time_shift<br/>(ZeroPad2d)"]
    MixedInput["xk, xv, xr<br/>(Time-mixed inputs)"]
    
    KeyProj["key<br/>(nn.Linear)"]
    ValueProj["value<br/>(nn.Linear)"]
    ReceptanceProj["receptance<br/>(nn.Linear)"]
    
    K["k"]
    V["v"]
    R["r → sr<br/>(sigmoid)"]
    
    WKV_Op["RUN_CUDA<br/>(WKV Operation)"]
    Multiply["sr * wkv"]
    Output_Proj["output<br/>(nn.Linear)"]
    Output["rwkv<br/>(B, T, C)"]
    
    Input --> TimeShift
    Input --> MixedInput
    TimeShift --> MixedInput
    
    MixedInput --> KeyProj
    MixedInput --> ValueProj
    MixedInput --> ReceptanceProj
    
    KeyProj --> K
    ValueProj --> V
    ReceptanceProj --> R
    
    K --> WKV_Op
    V --> WKV_Op
    R --> Multiply
    WKV_Op --> Multiply
    Multiply --> Output_Proj
    Output_Proj --> Output
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `time_shift` | `nn.ZeroPad2d((0,0,1,-1))` | Shifts input by 1 timestep to access previous state [RWKV-v4/src/model_run.py:122]() |
| `time_mix_k`, `time_mix_v`, `time_mix_r` | `nn.Parameter` | Interpolation weights for mixing current and previous timesteps [RWKV-v4/src/model_run.py:123-125]() |
| `time_decay` | `nn.Parameter` | Exponential decay factors for temporal weighting [RWKV-v4/src/model_run.py:119]() |
| `time_first` | `nn.Parameter` | Initial bonus for first-timestep importance [RWKV-v4/src/model_run.py:120]() |
| `key`, `value`, `receptance` | `nn.Linear` | Projection layers (no bias) [RWKV-v4/src/model_run.py:127-129]() |

**Sources:** [RWKV-v4/src/model_run.py:115-148]()

### Channel-Mixing Layer (RWKV_ChannelMix)

The `RWKV_ChannelMix` class replaces traditional feed-forward networks with a squared ReLU activation pattern.

```mermaid
graph LR
    Input["x<br/>(B, T, C)"]
    TimeShift["time_shift<br/>(ZeroPad2d)"]
    Mixed["xk, xr<br/>(Time-mixed)"]
    
    KeyProj["key<br/>(nn.Linear)<br/>n_embd → 4*n_embd"]
    ReLU["ReLU"]
    Square["Square"]
    ValueProj["value<br/>(nn.Linear)<br/>4*n_embd → n_embd"]
    
    ReceptanceProj["receptance<br/>(nn.Linear)"]
    Sigmoid["sigmoid"]
    Multiply["*"]
    Output["rkv<br/>(B, T, C)"]
    
    Input --> TimeShift
    Input --> Mixed
    TimeShift --> Mixed
    
    Mixed --> KeyProj
    Mixed --> ReceptanceProj
    
    KeyProj --> ReLU
    ReLU --> Square
    Square --> ValueProj
    ValueProj --> Multiply
    
    ReceptanceProj --> Sigmoid
    Sigmoid --> Multiply
    Multiply --> Output
```

**Formula:** The channel-mixing computation is: `sigmoid(receptance(xr)) * value(square(relu(key(xk))))` [RWKV-v4/src/model_run.py:109-112]()

**Sources:** [RWKV-v4/src/model_run.py:89-113]()

## CUDA Kernel Implementation

### WKV Operation

The core innovation of RWKV-v4 is the custom CUDA kernel for the WKV (Weighted Key-Value) operation, which achieves linear time complexity.

```mermaid
graph TB
    subgraph "Python Interface"
        RUN_CUDA["RUN_CUDA(B, T, C, w, u, k, v)"]
        WKV_Class["WKV<br/>(torch.autograd.Function)"]
    end
    
    subgraph "WKV Forward"
        Forward["WKV.forward(ctx, B, T, C, w, u, k, v)"]
        PrepareInputs["Prepare inputs:<br/>w = -exp(w)<br/>Convert to float32/contiguous"]
        CUDAForward["wkv_cuda.forward<br/>(C++ binding)"]
        OutputConvert["Convert output<br/>to fp16/bf16/fp32"]
    end
    
    subgraph "CUDA Layer"
        CPP["wkv_op.cpp<br/>(C++ bindings)"]
        CUDA["kernel_forward<br/>(wkv_cuda.cu)"]
    end
    
    RUN_CUDA --> WKV_Class
    WKV_Class --> Forward
    Forward --> PrepareInputs
    PrepareInputs --> CUDAForward
    CUDAForward --> CPP
    CPP --> CUDA
```

**Kernel Loading:**
The CUDA kernel is JIT-compiled at runtime using `torch.utils.cpp_extension.load` [RWKV-v4/src/model.py:43-45]().

**Constraints:**
- `T_MAX = 1024`: Maximum sequence length compiled into kernel [RWKV-v4/src/model.py:40]().
- `B * C % min(C, 1024) == 0`: Batch and channel size constraints for GPU parallelization [RWKV-v4/src/model.py:54]().

**Sources:** [RWKV-v4/src/model.py:40-101](), [RWKV-v4/cuda/wkv_cuda.cu:6-38]()

## Historical Context: v1, v2, and v3

Before v4, RWKV evolved through several iterations documented in this legacy section:

### RWKV-v1 and v2-RNN
The early versions established the RNN-like processing of Transformer-style embeddings. v2-RNN introduced the basic time-mixing and channel-mixing blocks with exponential decay states [RWKV-v2-RNN/src/model_run.py:88-109]().

### RWKV-v3
v3 refined the WKV calculation by using `F.conv1d` to simulate the attention-like weighting across the context length [RWKV-v3/src/model_run.py:89-92](). It introduced the "headQK trick" to improve loss by adding a tiny attention mechanism to the final output head [RWKV-v3/src/model_run.py:14-15]().

**Sources:** [RWKV-v2-RNN/src/model_run.py:13-143](), [RWKV-v3/src/model_run.py:49-95]()

## Weight Initialization

RWKV-v4 uses "fancy initialization" implemented in the `RWKV_Init` function, applying specialized strategies based on layer type and position.

**Initialization Strategy:**
- **Token Embeddings:** Scaled by `1e-4` [RWKV-v4/src/model.py:137]().
- **Final Projections:** Scaled by `0.5` [RWKV-v4/src/model.py:145]().
- **Orthogonal Init:** Used for standard weights [RWKV-v4/src/model.py:159]().
- **Zero Init:** Used for specific RWKV matrices to ensure stability [RWKV-v4/src/model.py:157]().

**Sources:** [RWKV-v4/src/model.py:107-162]()

## Training Pipeline

### Training Configuration
The training script [RWKV-v4/train.py]() supports flexible data formats and precision modes:

| Precision | Environment Variable | Note |
|-----------|----------------------|------|
| BFloat16 | `RWKV_FLOAT_MODE = 'bf16'` | Recommended for speed/stability [RWKV-v4/train.py:68]() |
| FP16 | `RWKV_FLOAT_MODE = 'fp16'` | Fast, potential overflow [RWKV-v4/train.py:65]() |
| FP32 | `RWKV_FLOAT_MODE = 'fp32'` | Slow, for verification [RWKV-v4/train.py:67]() |

### Data Formats
- **binidx:** Megatron-LM binary format [RWKV-v4/train.py:37]().
- **numpy:** Tokenized `.npy` files [RWKV-v4/train.py:43]().
- **text:** Raw text (char-level) [RWKV-v4/train.py:36]().

**Sources:** [RWKV-v4/train.py:25-75]()

## Express Pile Mode
RWKV-v4 includes `EXPRESS_PILE_MODE` for fine-tuning pre-trained models on the Pile dataset [RWKV-v4/train.py:25](). It supports specific configurations for 169M, 430M, and 1B5 models [RWKV-v4/train.py:96-108]().

**Sources:** [RWKV-v4/train.py:25-54](), [RWKV-v4/train.py:94-108]()

---

# Page: CUDA Kernel Implementation

# CUDA Kernel Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/train_temp/cuda/rwkv7_clampw_v3.cpp](RWKV-v7/train_temp/cuda/rwkv7_clampw_v3.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_clampw_v3_for_h100.cu](RWKV-v7/train_temp/cuda/rwkv7_clampw_v3_for_h100.cu)
- [RWKV-v7/train_temp/cuda/rwkv7_cmix_bf16_v5.cpp](RWKV-v7/train_temp/cuda/rwkv7_cmix_bf16_v5.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_cmix_bf16_v5.cu](RWKV-v7/train_temp/cuda/rwkv7_cmix_bf16_v5.cu)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_a_gate_bf16.cpp](RWKV-v7/train_temp/cuda/rwkv7_tmix_a_gate_bf16.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_a_gate_bf16.cu](RWKV-v7/train_temp/cuda/rwkv7_tmix_a_gate_bf16.cu)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_kk_pre_bf16_v5.cpp](RWKV-v7/train_temp/cuda/rwkv7_tmix_kk_pre_bf16_v5.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_kk_pre_bf16_v5.cu](RWKV-v7/train_temp/cuda/rwkv7_tmix_kk_pre_bf16_v5.cu)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_lnx_rkvres_xg_bf16_v1.cpp](RWKV-v7/train_temp/cuda/rwkv7_tmix_lnx_rkvres_xg_bf16_v1.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_lnx_rkvres_xg_bf16_v1.cu](RWKV-v7/train_temp/cuda/rwkv7_tmix_lnx_rkvres_xg_bf16_v1.cu)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_mix6_bf16_v5.cpp](RWKV-v7/train_temp/cuda/rwkv7_tmix_mix6_bf16_v5.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_mix6_bf16_v5.cu](RWKV-v7/train_temp/cuda/rwkv7_tmix_mix6_bf16_v5.cu)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_vres_gate_bf16_v1.cpp](RWKV-v7/train_temp/cuda/rwkv7_tmix_vres_gate_bf16_v1.cpp)
- [RWKV-v7/train_temp/cuda/rwkv7_tmix_vres_gate_bf16_v1.cu](RWKV-v7/train_temp/cuda/rwkv7_tmix_vres_gate_bf16_v1.cu)
- [RWKV-v7/train_temp/cuda/wkv7_cuda_fp32.cu](RWKV-v7/train_temp/cuda/wkv7_cuda_fp32.cu)
- [RWKV-v7/train_temp/cuda/wkv7_op_fp32.cpp](RWKV-v7/train_temp/cuda/wkv7_op_fp32.cpp)

</details>



## Purpose and Scope

This page documents the custom CUDA kernel implementations in the RWKV-LM repository, which are critical for accelerating the core WKV (Weighted Key Value) operation. These kernels (WKV5, WKV6, and WKV7) provide highly optimized forward and backward passes that enable RWKV models to maintain linear complexity $O(T)$ while achieving performance comparable to transformers on modern GPU hardware.

## Overview of RWKV CUDA Kernels

The RWKV-LM repository utilizes Just-In-Time (JIT) compilation via `torch.utils.cpp_extension.load` to build specialized kernels based on model version and sequence length constraints [RWKV-v4neo/src/model.py:43-46]().

```mermaid
flowchart TD
    subgraph "PyTorch Integration Layer"
        PyModel["RWKV_TimeMix (PyTorch)"]
        PyAF["torch.autograd.Function"]
        CPP["C++ / ATen Bindings"]
    end
    
    subgraph "CUDA Kernel Layer"
        WKV4["wkv_cuda (v4)"]
        WKV5["WKV_5 / WKV_5_STATE"]
        WKV6["WKV_6 / WKV_6STATE"]
        WKV7["WindBackstepping (v7)"]
    end
    
    PyModel -->|".apply()"| PyAF
    PyAF -->|".data_ptr()"| CPP
    CPP --> WKV4
    CPP --> WKV5
    CPP --> WKV6
    CPP --> WKV7
```

Sources: [RWKV-v4neo/src/model.py:47-81](), [RWKV-v5/src/model.py:44-50](), [RWKV-v5/src/model.py:135-181]()

## Architecture and Integration

The integration follows a standard pattern where PyTorch handles high-level tensor management, while CUDA kernels perform the heavy lifting of the recurrent scan operation.

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        direction TB
        A["RWKV_TimeMix_RWKV5"]
        B["RUN_CUDA_RWKV6"]
        C["WKV_6STATE.apply"]
        D["wkv6state_cuda.forward"]
        E["kernel_forward (CUDA)"]
    end

    subgraph "Natural Language Space"
        direction TB
        F["Time Mixing Layer"]
        G["CUDA Wrapper"]
        H["Autograd Interface"]
        I["C++ Binding"]
        J["GPU Kernel"]
    end

    A --- F
    B --- G
    C --- H
    D --- I
    E --- J
    
    A --> B --> C --> D --> E
```

Sources: [RWKV-v5/src/model.py:78-80](), [RWKV-v5/src/model.py:129-130](), [RWKV-v5/cuda/wkv6_op.cpp:8-10]()

## Version-Specific Implementations

### WKV5 and WKV6 (Vector-State)
The WKV5 and WKV6 kernels represent the state as a vector per head. The core innovation in WKV6 is the time-varying decay `w` [RWKV-v5/cuda/wkv6_cuda.cu:26]().

**Key Functions:**
- `kernel_forward`: Implements the forward scan. It uses shared memory to cache `r`, `k`, `u`, and `w` parameters for each thread block [RWKV-v4neo/cuda/wkv5_cuda.cu:17]().
- `kernel_backward`: Implements the gradient pass. In WKV6, this is split into multiple kernels (e.g., `kernel_backward_101`, `102`, `103`) to optimize different gradient paths for `r, k, v` and `w` [RWKV-v5/cuda/wkv6_cuda.cu:64-210]().

### WKV7 'Goose' (Matrix-State)
WKV7 introduces a matrix-valued state update, significantly increasing the model's expressive power. It uses a "Wind Backstepping" or "Clamp-W" approach [RWKV-v5/src/model.py:48-50]().

**Optimization Techniques in WKV7:**
1. **Chunked Processing**: Sequences are processed in chunks (e.g., `CHUNK_LEN = 16`) to improve memory locality and parallelism [RWKV-v5/src/model.py:45-54]().
2. **Preloading**: The `forward_kernel_preload` caches `r, w, k, v, a, b` in shared memory before the main loop [RWKV-v7/train_temp/cuda/rwkv7_clampw_v3_for_h100.cu:33-38]().
3. **H100 Optimization**: Specific kernels use `float4` vector loads and `__launch_bounds__` to maximize occupancy on Hopper architecture [RWKV-v7/train_temp/cuda/rwkv7_clampw_v3_for_h100.cu:23-24]().

```mermaid
sequenceDiagram
    participant P as PyTorch (model.py)
    participant C as C++ (wkv7_op.cpp)
    participant G as GPU (wkv7_cuda.cu)
    
    P->>C: WindBackstepping.forward(w, q, k, v, z, b)
    C->>G: cuda_forward(B, T, C, H, ...)
    Note over G: kernel_forward_v3
    G->>G: Load chunks to Shared Memory
    G->>G: Update Matrix State (S = S*W + sa*B + K*V)
    G->>G: Compute Output (Y = S*Q)
    G-->>P: Return Output Tensor y
```

Sources: [RWKV-v5/src/model.py:52-62](), [RWKV-v7/train_temp/cuda/rwkv7_clampw_v3_for_h100.cu:55-76]()

## Memory Management and Optimization

The kernels utilize several CUDA-specific optimizations:

- **Shared Memory**: Tensors like `r, k, u, w` are loaded into `__shared__` memory to reduce global memory transactions [RWKV-v4neo/cuda/wkv5_cuda.cu:17]().
- **Loop Unrolling**: Critical loops use `#pragma unroll` to increase instruction-level parallelism [RWKV-v4neo/cuda/wkv5_cuda.cu:35-42]().
- **BFloat16 Precision**: While storage is often `bf16`, accumulation and intermediate state updates are performed in `float32` for numerical stability [RWKV-v7/train_temp/cuda/rwkv7_clampw_v3_for_h100.cu:46-51]().
- **T_MAX Limitations**: Some kernels (v4) are compiled with a fixed `Tmax` to optimize register usage, requiring sequence slicing if exceeded [RWKV-v4neo/src/model.py:40-46]().

## Comparison of Kernel Parameters

| Kernel | Key Parameters | State Type | Complexity | File Pointer |
| :--- | :--- | :--- | :--- | :--- |
| **WKV4** | `w, u, k, v` | Vector | $O(T)$ | [RWKV-v4neo/src/model.py:49]() |
| **WKV5** | `r, k, v, w, u` | Vector | $O(T)$ | [RWKV-v4neo/cuda/wkv5_op.cpp:5]() |
| **WKV6** | `r, k, v, w, u` (Time-Varying) | Vector | $O(T)$ | [RWKV-v5/cuda/wkv6_op.cpp:5]() |
| **WKV7** | `w, q, k, v, a, b` | Matrix | $O(T)$ | [RWKV-v5/src/model.py:52]() |

## Compilation and Requirements

The kernels require the CUDA Toolkit and are compiled at runtime using `torch.utils.cpp_extension`. Key compiler flags used include:
- `--use_fast_math`: Enables faster but less precise math functions [RWKV-v4neo/src/model.py:46]().
- `--maxrregcount 60`: Limits register usage per thread to increase occupancy [RWKV-v4neo/src/model.py:46]().
- `-DTmax={T_MAX}`: Passes the maximum sequence length as a preprocessor macro [RWKV-v4neo/src/model.py:46]().

Sources: [RWKV-v4neo/src/model.py:40-46](), [RWKV-v5/src/model.py:47-48]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/src/model_img.py](RWKV-v4neo/src/model_img.py)
- [RWKV-v4neo/src/trainer.py](RWKV-v4neo/src/trainer.py)
- [RWKV-v4neo/train.py](RWKV-v4neo/train.py)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



## Purpose and Scope

This document provides an overview of the training infrastructure for RWKV models, built on PyTorch Lightning. The training pipeline orchestrates data loading, model initialization, optimization, checkpointing, and distributed training across multiple GPUs.

For version-specific training procedures, see:
- RWKV-v7 training: [RWKV-v7 Training](#4.1)
- RWKV-v5 training: [RWKV-v5 Training](#4.2)
- RWKV-v4neo training: [RWKV-v4neo Training](#4.3)

For detailed component documentation, see:
- Data preparation and formats: [Data Preparation](#4.4)
- Training hyperparameter configuration: [Training Configuration](#4.5)
- Callback system and monitoring: [Callbacks and Monitoring](#4.6)
- Weight initialization strategies: [Weight Initialization](#4.7)

## Architecture Overview

The training pipeline consists of four primary layers: configuration management, data loading, model training, and optimization/monitoring. The system is designed to support multiple RWKV versions with minimal code changes.

### Training System Components

```mermaid
graph TB
    subgraph "Configuration Layer"
        ArgParser["ArgumentParser<br/>train.py:16-61"]
        ArgsObj["args object<br/>Hyperparameters + paths"]
    end
    
    subgraph "Data Layer"
        MyDataset["MyDataset<br/>src/dataset.py"]
        DataLoader["PyTorch DataLoader<br/>train.py:68"]
        BinIdx["MMapIndexedDataset<br/>binidx format"]
        NumpyData["numpy arrays<br/>.npy files"]
    end
    
    subgraph "Model Layer"
        ModelInit["Model instantiation<br/>train.py:141-155"]
        RWKV["RWKV model<br/>src/model.py"]
        RWKV7["RWKV-v7 Kernel<br/>RWKV7_CLAMPW_CUDA"]
        LoadCheckpoint["Load checkpoint<br/>train.py:111-132"]
    end
    
    subgraph "Training Layer"
        PLTrainer["PyTorch Lightning Trainer<br/>train.py:10"]
        TrainCallback["train_callback<br/>src/trainer.py:25"]
        LRSchedule["Learning rate schedule<br/>trainer.py:36-73"]
        CheckpointSave["my_save<br/>trainer.py:7-23"]
        WandbLog["wandb logging<br/>trainer.py:105-114"]
    end
    
    ArgParser --> ArgsObj
    ArgsObj --> MyDataset
    ArgsObj --> ModelInit
    ArgsObj --> PLTrainer
    
    MyDataset --> DataLoader
    BinIdx --> MyDataset
    NumpyData --> MyDataset
    
    DataLoader --> PLTrainer
    
    ModelInit --> RWKV
    RWKV --> RWKV7
    LoadCheckpoint --> ModelInit
    
    RWKV --> PLTrainer
    
    PLTrainer --> TrainCallback
    TrainCallback --> LRSchedule
    TrainCallback --> CheckpointSave
    TrainCallback --> WandbLog
```

**Sources:** [RWKV-v7/train_temp/train.py:8-155](), [RWKV-v4neo/src/trainer.py:1-244](), [RWKV-v7/train_temp/src/model.py:43-82]()

## Training Entry Point

The main training script `train.py` serves as the entry point for all training runs. It uses Python's `ArgumentParser` to accept extensive configuration options via command line arguments.

### Command Line Configuration

The script accepts parameters organized into categories for model size, optimization, and hardware orchestration:

| Category | Key Parameters | Description |
|----------|---------------|-------------|
| Model Architecture | `n_layer`, `n_embd`, `head_size` | Model size and attention head configuration |
| Training Schedule | `epoch_count`, `epoch_steps`, `epoch_save` | Duration and checkpointing frequency |
| Optimization | `lr_init`, `lr_final`, `warmup_steps`, `beta1`, `beta2` | Adam optimizer and LR schedule settings |
| Hardware | `accelerator`, `devices`, `num_nodes`, `precision`, `strategy` | Distributed strategy (e.g., DeepSpeed Stage 2/3) |
| RWKV Specific | `my_testing`, `kernel`, `magic_prime`, `head_chunk` | Architecture variants and CUDA kernel selection |

**Sources:** [RWKV-v7/train_temp/train.py:16-61](), [RWKV-v4neo/train.py:54-131]()

### Initialization and Execution Sequence

```mermaid
sequenceDiagram
    participant CLI as Shell Script (demo-training-run.sh)
    participant Main as train.py
    participant Model as src/model.py
    participant Trainer as PL Trainer
    participant Kernel as CUDA Kernels
    
    CLI->>Main: python train.py --my_testing x070 ...
    Main->>Main: Calculate real_bsz (nodes * devices * micro_bsz)
    Main->>Main: Find latest .pth in proj_dir (if stage >= 2)
    Main->>Model: Instantiate RWKV Model
    Model->>Kernel: Load CUDA Kernels (e.g., rwkv7_clampw)
    Main->>Trainer: Initialize with DeepSpeedStrategy
    Main->>Trainer: trainer.fit(model, data_loader)
    Trainer->>Kernel: Execute Fwd/Bwd on GPU
```

**Sources:** [RWKV-v7/train_temp/demo-training-run.sh:56-62](), [RWKV-v7/train_temp/train.py:92-132](), [RWKV-v7/train_temp/src/model.py:51-57]()

### Environment Configuration

The script configures critical environment variables that affect model behavior and kernel performance:

```python
os.environ["RWKV_MY_TESTING"] = args.my_testing        # Architecture version (e.g., x070)
os.environ["RWKV_KERNEL"] = args.kernel                # Custom kernel flags (e.g., @rwkv3)
os.environ["RWKV_CTXLEN"] = str(args.ctx_len)           # Context length for training
os.environ["RWKV_HEAD_SIZE"] = str(args.head_size)     # Dimension per head
```

**Sources:** [RWKV-v7/train_temp/train.py:93-97]()

## PyTorch Lightning Integration

The training pipeline uses PyTorch Lightning for training orchestration, providing automatic handling of distributed training, gradient accumulation, and mixed precision.

### Trainer Configuration

The `Trainer` object is configured with specific settings optimized for RWKV training:

- **No validation**: RWKV training typically skips standard validation loops during large-scale pretraining [RWKV-v7/train_temp/train.py:87-88]().
- **Custom Checkpointing**: Default PL checkpointing is disabled (`enable_checkpointing = False`) in favor of the custom `train_callback` logic [RWKV-v7/train_temp/train.py:83]().
- **Gradient Clipping**: Controlled via `args.grad_clip`, typically set to 1.0 or lower for stability [RWKV-v7/train_temp/train.py:86]().

### Strategy Selection

The pipeline supports multiple distributed training strategies, with DeepSpeed being the primary choice for large models:

| Strategy | Use Case |
|----------|----------|
| `deepspeed_stage_2` | standard multi-GPU training with optimizer state sharding [RWKV-v7/train_temp/demo-training-run.sh:62]() |
| `deepspeed_stage_3` | Maximum memory efficiency with parameter sharding [RWKV-v4neo/src/trainer.py:20-21]() |
| `deepspeed_stage_2_offload` | Fine-tuning large models on limited VRAM [RWKV-v4neo/train.py:52]() |

**Sources:** [RWKV-v7/train_temp/train.py:69-70](), [RWKV-v4neo/src/trainer.py:20-21]()

## Training Callback System

The `train_callback` class implements custom training logic that executes at specific points during training. It handles the learning rate schedule, logging, and checkpoint saving.

### Learning Rate Schedule

The callback implements several LR scheduling strategies:
1. **Exponential/Linear Decay**: Controlled by `lr_init` and `lr_final` over `epoch_count` [RWKV-v4neo/src/trainer.py:38-49]().
2. **Cosine Decay**: Activated when `my_exit_tokens != 0`, calculating progress based on total tokens processed [RWKV-v4neo/src/trainer.py:53-63]().
3. **Warmup**: Linear warmup over `warmup_steps` [RWKV-v4neo/src/trainer.py:72-73]().

### Checkpoint Management

Checkpoints are saved via the `my_save` utility function. In DeepSpeed Stage 3, it uses `trainer.save_checkpoint`, while in other modes it uses standard `torch.save` [RWKV-v4neo/src/trainer.py:7-23]().

The system automatically recovers from the latest checkpoint in the project directory if `train_stage >= 2` [RWKV-v7/train_temp/train.py:111-132]().

**Sources:** [RWKV-v4neo/src/trainer.py:7-91](), [RWKV-v7/train_temp/train.py:111-132]()

## Data Loading and Sampling

The training pipeline supports various data formats, with `binidx` being the standard for large-scale training.

- **Binidx**: Memory-mapped binary format for high-performance loading [RWKV-v7/train_temp/demo-training-run.sh:60]().
- **Magic Prime Sampling**: A deterministic sampling strategy using a large prime number to ensure data coverage across GPUs without redundant loading [RWKV-v7/train_temp/demo-training-run.sh:48-50]().

For detailed data preparation, see [Data Preparation](#4.4).

**Sources:** [RWKV-v7/train_temp/demo-training-run.sh:48-60](), [RWKV-v7/train_temp/train.py:55]()

---

# Page: RWKV-v7 Training

# RWKV-v7 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [RWKV-v5/demo-training-prepare-v7-pile.sh](RWKV-v5/demo-training-prepare-v7-pile.sh)
- [RWKV-v5/demo-training-run-v7-pile.sh](RWKV-v5/demo-training-run-v7-pile.sh)
- [RWKV-v7/train_temp/demo-training-prepare-v7-pile.sh](RWKV-v7/train_temp/demo-training-prepare-v7-pile.sh)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run-v7-pile.sh](RWKV-v7/train_temp/demo-training-run-v7-pile.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/dataset.py](RWKV-v7/train_temp/src/dataset.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/src/trainer.py](RWKV-v7/train_temp/src/trainer.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



## Purpose and Scope

This document provides a complete technical guide to training RWKV-7 "Goose/Heron" models. RWKV-7 training is characterized by a two-stage process and a sophisticated per-parameter configuration system where each weight tensor has calibrated initialization, learning rates, and weight decay settings. This approach ensures stable training that scales from small 0.1B models to multi-billion parameter versions.

For information about RWKV-v7 architecture, see [3.1](). For general data preparation, see [4.4]().

---

## Overview

RWKV-7 implements a holistic model configuration where parameter-specific hyperparameters are defined at the script level during model construction. This design ensures training stability but requires using the provided training pipeline infrastructure built on PyTorch Lightning and DeepSpeed.

### Key Characteristics

| Aspect | Details |
|--------|---------|
| **Core Training Script** | `RWKV-v7/train_temp/train.py` |
| **Optimization Strategy** | Parameter-specific LR/WD via `train_callback` |
| **Stability** | Spike-free training verified for 0.1B to 7B+ models |
| **CUDA Kernels** | Uses specialized `rwkv7_clampw` and `tmix_mix6` kernels |
| **VRAM Management** | Supports Gradient Checkpointing and LM Head Chunking |

**Sources:** [RWKV-v7/train_temp/train.py:1-62](), [RWKV-v7/train_temp/demo-training-run.sh:14-44]()

---

## Training Architecture

The training process is divided into two phases: **Initialization** (Stage 1) and **Training** (Stage 3).

```mermaid
graph TB
    subgraph "Phase 1: Initialization (Stage 1)"
        PrepScript["demo-training-prepare.sh"]
        PrepConfig["Configuration<br/>--train_stage 1<br/>--lr_init 1e-5"]
        InitModel["model.py: RWKV.generate_init_weight()"]
        SaveInit["rwkv-init.pth"]
    end
    
    subgraph "Phase 2: Training (Stage 3)"
        RunScript["demo-training-run.sh"]
        RunConfig["Configuration<br/>--train_stage 3<br/>--load_model 0"]
        LoadLogic["train.py: find latest .pth"]
        TrainLoop["trainer.py: train_callback"]
        SaveCheckpoints["rwkv-*.pth"]
    end
    
    subgraph "Data Pipeline"
        DataFiles["dataset.py: MyDataset"]
        MMap["binidx.py: MMapIndexedDataset"]
        MagicPrime["Magic Prime Shuffling"]
    end
    
    PrepScript --> PrepConfig
    PrepConfig --> InitModel
    InitModel --> SaveInit
    
    SaveInit --> RunScript
    RunScript --> RunConfig
    RunConfig --> LoadLogic
    LoadLogic --> TrainLoop
    TrainLoop --> SaveCheckpoints
    
    DataFiles --> MMap
    MMap --> MagicPrime
    MagicPrime --> TrainLoop
```

**Diagram: RWKV-7 Training Data Flow and Stage Logic**

**Sources:** [RWKV-v7/train_temp/train.py:49-58](), [RWKV-v7/train_temp/train.py:111-132](), [RWKV-v7/train_temp/src/dataset.py:26-45]()

---

## Training Pipeline Components

### Data Loading and Shuffling
RWKV-7 uses a deterministic shuffling mechanism based on a "Magic Prime". This allows for resume-able training without storing the sampler state. The `MyDataset` class calculates the data offset using the prime number to ensure high-quality pseudo-random sequence selection.

```mermaid
graph LR
    subgraph "dataset.py: MyDataset"
        Idx["__getitem__(idx)"]
        Calc["i = ((factor * ii^3) % magic_prime) * ctx_len"]
        Fetch["MMapIndexedDataset.get(offset=i)"]
    end
    Idx --> Calc
    Calc --> Fetch
```

**Sources:** [RWKV-v7/train_temp/src/dataset.py:49-72](), [RWKV-v7/train_temp/demo-training-run.sh:48-50]()

### Parameter-Specific Optimization
The `train_callback` in `trainer.py` manages the learning rate schedule and weight decay. RWKV-7 uses a cosine decay schedule based on the total number of tokens processed.

| Parameter Type | Scaling / WD | Code Entity |
|------|--------|------------|
| **Base Weights** | 1.0x LR | `param_group["lr"]` |
| **Time Decay (w0)** | 2.0x LR | `my_lr_scale` in model init |
| **Weight Decay** | 0.001 to 0.1 | `args.weight_decay` |
| **Warmup** | Linear | `args.warmup_steps` |

**Sources:** [RWKV-v7/train_temp/src/trainer.py:18-56](), [RWKV-v7/train_temp/src/trainer.py:101-105]()

---

## Technical Implementation: CUDA Kernels

RWKV-7 relies on specialized CUDA kernels for its Time-Mixing (`tmix`) and Channel-Mixing (`cmix`) operations. These are JIT-compiled using `torch.utils.cpp_extension.load`.

### WKV7 ClampW Kernel
The core of the RWKV-7 architecture is the `RWKV7_CLAMPW_CUDA` operation. It handles the recurrent state update with high efficiency.

```mermaid
graph TD
    subgraph "model.py: RWKV7_CLAMPW_CUDA_OP"
        FWD["forward(r, w, k, v, a, b)"]
        BWD["backward(dy)"]
        Kernel["cuda/rwkv7_clampw.cu"]
    end
    FWD --> Kernel
    BWD --> Kernel
    Kernel --> Out["y (Output), s (State)"]
```

**Sources:** [RWKV-v7/train_temp/src/model.py:39-83](), [RWKV-v7/train_temp/src/model.py:118-154]()

---

## Training Configuration and Hyperparameters

### Model Scaling
The model size is determined by `n_layer` and `n_embd`.

| Model Size | Layers | Embedding | Script Example |
|------------|--------|-----------|----------------|
| 0.1B | 12 | 768 | `demo-training-run.sh` |
| 1.5B | 24 | 2048 | `train.py` defaults |
| 7.2B | 32 | 4096 | Pile training config |

### Training Commands
**1. Initialization Stage:**
Generates the initial weights (`rwkv-init.pth`) with proper "fancy init".
[RWKV-v7/train_temp/demo-training-prepare.sh:30-36]()

**2. Main Training Stage:**
Loads the latest checkpoint and begins training.
[RWKV-v7/train_temp/demo-training-run.sh:56-62]()

### Memory Optimization Flags
- `--grad_cp 1`: Enables gradient checkpointing to save VRAM at the cost of speed. [RWKV-v7/train_temp/train.py:45]()
- `--head_chunk`: Chunks the LM head computation (e.g., `4096` or `65536`) to drastically reduce VRAM usage for large batch sizes. [RWKV-v7/train_temp/train.py:53]()
- `--strategy deepspeed_stage_2`: Uses DeepSpeed ZeRO-2 for distributed training. [RWKV-v7/train_temp/demo-training-run.sh:62]()

**Sources:** [RWKV-v7/train_temp/train.py:16-61](), [RWKV-v7/train_temp/demo-training-run.sh:38-44]()

---

## Monitoring and Checkpointing

### Logging
The `train_callback` handles logging to both a local `train_log.txt` and optionally to Weights & Biases (WandB).
- **Metrics:** Loss, Learning Rate, Weight Decay, and Global Tokens (Gtokens).
- **Speed:** Kt/s (Kilo-tokens per second) and it/s.

**Sources:** [RWKV-v7/train_temp/src/trainer.py:81-109]()

### Checkpointing Logic
The trainer automatically saves checkpoints based on `epoch_save`.
- If `train_stage >= 2`, the script automatically finds the latest `rwkv-*.pth` in the `proj_dir` to resume training.
- Final models are saved as `rwkv-final.pth` when `my_exit_tokens` is reached.

**Sources:** [RWKV-v7/train_temp/train.py:111-132](), [RWKV-v7/train_temp/src/trainer.py:110-119](), [RWKV-v7/train_temp/src/trainer.py:130-150]()

---

# Page: RWKV-v5 Training

# RWKV-v5 Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v5/cuda/wkv6state_cuda.cu](RWKV-v5/cuda/wkv6state_cuda.cu)
- [RWKV-v5/cuda/wkv6state_op.cpp](RWKV-v5/cuda/wkv6state_op.cpp)
- [RWKV-v5/demo-training-prepare.sh](RWKV-v5/demo-training-prepare.sh)
- [RWKV-v5/demo-training-run.sh](RWKV-v5/demo-training-run.sh)
- [RWKV-v5/src/dataset.py](RWKV-v5/src/dataset.py)
- [RWKV-v5/src/trainer.py](RWKV-v5/src/trainer.py)
- [RWKV-v5/train.py](RWKV-v5/train.py)

</details>



## Purpose and Scope

This page documents the training process for RWKV-v5 models, focusing on the demo training scripts and workflow. RWKV-v5 uses the WKV6 and WKV6State CUDA kernels and supports multiple model variants including x052 (RWKV-5.2 final), x060, x070, and Mamba integration.

For training RWKV-v7 models, see [RWKV-v7 Training](#4.1). For training RWKV-v4neo models, see [RWKV-v4neo Training](#4.3). For general data preparation details, see [Data Preparation](#4.4). For weight initialization strategies, see [Weight Initialization](#4.7).

## Training Overview

RWKV-v5 training follows a two-phase approach:

1. **Preparation Phase**: Generates initial model weights using `demo-training-prepare.sh` [RWKV-v5/demo-training-prepare.sh:1-37]()
2. **Training Phase**: Executes the actual training using `demo-training-run.sh` [RWKV-v5/demo-training-run.sh:1-53]()

The training system uses PyTorch Lightning for orchestration and DeepSpeed Stage 2 for distributed optimization. The scripts are designed to automatically resume from the latest checkpoint in the output directory.

Title: RWKV-v5 Training Data Flow
```mermaid
graph TB
    subgraph "Phase 1: Preparation"
        PrepScript["demo-training-prepare.sh"]
        PrepConfig["Configuration<br/>• MODEL_TYPE (x052/x060/x070/mamba)<br/>• N_LAYER, N_EMBD<br/>• CTX_LEN, magic_prime"]
        TrainPyPrep["train.py<br/>--my_pile_stage 1"]
        InitWeights["rwkv-init.pth<br/>Initial model weights"]
    end
    
    subgraph "Phase 2: Training"
        RunScript["demo-training-run.sh"]
        RunConfig["Configuration<br/>• M_BSZ, LR_INIT, LR_FINAL<br/>• GRAD_CP, EPOCH_SAVE<br/>• N_NODE, GPU_PER_NODE"]
        TrainPyRun["train.py<br/>--my_pile_stage 3"]
        Checkpoints["Checkpoints<br/>• rwkv-0.pth<br/>• rwkv-10.pth<br/>• rwkv-20.pth<br/>..."]
    end
    
    subgraph "Data & Model"
        MinipileData["data/minipile<br/>1498226207 tokens<br/>~3GB binidx format"]
        ModelVariants["Model Variants<br/>• x052 (RWKV-5.2)<br/>• x060 (RWKV-6.0)<br/>• x070<br/>• mamba"]
    end
    
    PrepScript --> PrepConfig
    PrepConfig --> TrainPyPrep
    MinipileData --> TrainPyPrep
    TrainPyPrep --> InitWeights
    
    InitWeights --> RunScript
    RunScript --> RunConfig
    RunConfig --> TrainPyRun
    MinipileData --> TrainPyRun
    ModelVariants --> TrainPyRun
    TrainPyRun --> Checkpoints
    
    Checkpoints -.->|Resume Training| TrainPyRun
```

Sources: [RWKV-v5/demo-training-prepare.sh:1-37](), [RWKV-v5/demo-training-run.sh:1-53]()

## Phase 1: Preparation Script

The `demo-training-prepare.sh` script generates initial model weights before training begins. This is a required first step that creates the `rwkv-init.pth` file [RWKV-v5/demo-training-prepare.sh:4]().

### Configuration

Key parameters in `demo-training-prepare.sh`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `MODEL_TYPE` | `"x070"` | Model variant: x052, x060, x070, or mamba [RWKV-v5/demo-training-prepare.sh:16]() |
| `N_LAYER` | `"12"` | Number of transformer blocks [RWKV-v5/demo-training-prepare.sh:19]() |
| `N_EMBD` | `"768"` | Embedding dimension [RWKV-v5/demo-training-prepare.sh:20]() |
| `CTX_LEN` | `"512"` | Context length (affects magic_prime) [RWKV-v5/demo-training-prepare.sh:22]() |
| `PROJ_DIR` | `"out/L12-D768-x070"` | Output directory for model [RWKV-v5/demo-training-prepare.sh:23]() |

### Magic Prime Calculation

The magic prime is critical for deterministic shuffling during training. It must be calculated as:

```
magic_prime = largest 3n+2 prime < (data_tokens / ctx_len - 1)
```

For minipile with 1498226207 tokens and ctx_len=512 [RWKV-v5/demo-training-prepare.sh:27-28]():
- `1498226207 / 512 - 1 = 2926222.06`
- Largest 3n+2 prime ≤ 2926222 = `2926181`

The script uses CPU training with minimal resources (`--accelerator cpu --devices 1 --micro_bsz 1`) since it only needs to initialize weights, not perform gradient updates [RWKV-v5/demo-training-prepare.sh:34-36]().

### Execution

```bash
# Download minipile dataset first
mkdir -p data
wget --continue -O data/minipile.idx https://huggingface.co/datasets/BlinkDL/minipile-tokenized/resolve/main/rwkv_vocab_v20230424/minipile.idx
wget --continue -O data/minipile.bin https://huggingface.co/datasets/BlinkDL/minipile-tokenized/resolve/main/rwkv_vocab_v20230424/minipile.bin

# Run preparation
./demo-training-prepare.sh
```

This creates `out/L12-D768-x070/rwkv-init.pth` containing the initialized model weights.

Sources: [RWKV-v5/demo-training-prepare.sh:1-37]()

## Phase 2: Training Script

The `demo-training-run.sh` script executes the actual training process. It automatically loads the last checkpoint in the output directory, enabling seamless training continuation [RWKV-v5/demo-training-run.sh:7-9]().

### Configuration

Training-specific parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `M_BSZ` | `16` | Micro batch size per GPU (~9GB VRAM) [RWKV-v5/demo-training-run.sh:30]() |
| `LR_INIT` | `6e-4` | Initial learning rate [RWKV-v5/demo-training-run.sh:31]() |
| `LR_FINAL` | `6e-5` | Final learning rate [RWKV-v5/demo-training-run.sh:32]() |
| `GRAD_CP` | `1` | Gradient checkpointing (1=slower/less VRAM, 0=faster/more VRAM) [RWKV-v5/demo-training-run.sh:33]() |
| `EPOCH_SAVE` | `10` | Save checkpoint every N "miniepochs" [RWKV-v5/demo-training-run.sh:34]() |
| `N_NODE` | `1` | Number of compute nodes [RWKV-v5/demo-training-run.sh:41]() |
| `GPU_PER_NODE` | `1` | GPUs per node [RWKV-v5/demo-training-run.sh:42]() |
| `DS_BUCKET_MB` | `2` | DeepSpeed bucket size (2 for consumer GPUs, 200 for A100/H100) [RWKV-v5/demo-training-run.sh:44]() |

### Learning Rate Guidelines

From the script comments [RWKV-v5/demo-training-run.sh:24-28]():
- Small data → smaller batch size & slightly smaller LR
- Large data → larger batch size & slightly larger LR  
- Larger model → smaller LR
- Finetuning → very small LR (e.g., 1e-5)

### Training Continuation

The script automatically finds the latest checkpoint:

Title: Checkpoint Loading Logic
```mermaid
graph LR
    Start["Training Start"] --> CheckDir["Check PROJ_DIR"]
    CheckDir --> FindPth["Find rwkv-*.pth files"]
    FindPth --> ParseNum["Parse checkpoint numbers"]
    ParseNum --> Decision{"Latest checkpoint?"}
    Decision -->|"rwkv-init.pth"| LoadInit["Load init, start from epoch 0"]
    Decision -->|"rwkv-N.pth"| LoadN["Load rwkv-N.pth, start from epoch N+1"]
    LoadInit --> Train["Begin Training"]
    LoadN --> Train
```

The trainer looks for files matching the pattern `rwkv-*.pth` in the output directory and loads the one with the highest epoch number.

Sources: [RWKV-v5/demo-training-run.sh:1-53](), [RWKV-v5/train.py:118-122]()

## Training Script Architecture

The `train.py` script orchestrates the entire training process. It handles argument parsing, model initialization, dataset loading, and PyTorch Lightning trainer setup.

Title: train.py Code Entity Execution Flow
```mermaid
graph TB
    subgraph "train.py Execution"
        ArgParse["ArgumentParser<br/>args = parser.parse_args()"]
        EnvSetup["Environment Config<br/>os.environ['RWKV_MY_TESTING']"]
        DatasetInit["MyDataset<br/>src/dataset.py"]
        ModelInit["RWKV Model<br/>src/model.py"]
        LoadModel["Model Weight Loader<br/>torch.load(args.load_model)"]
        TrainerSetup["pl.Trainer<br/>pytorch_lightning.Trainer"]
        CallbackInit["train_callback<br/>src/trainer.py"]
        DataLoader["DataLoader<br/>torch.utils.data.DataLoader"]
        TrainerFit["trainer.fit()"]
    end
    
    ArgParse --> EnvSetup
    EnvSetup --> DatasetInit
    DatasetInit --> ModelInit
    ModelInit --> LoadModel
    LoadModel --> TrainerSetup
    TrainerSetup --> CallbackInit
    CallbackInit --> DataLoader
    DataLoader --> TrainerFit
```

Sources: [RWKV-v5/train.py:8-12](), [RWKV-v5/train.py:16-87](), [RWKV-v5/train.py:119-122](), [RWKV-v5/train.py:94](), [RWKV-v5/src/trainer.py:32]()

### Key Configuration Parameters

The training script accepts numerous parameters. Critical ones include:

**Model Architecture** [RWKV-v5/train.py:35-42]():
- `--n_layer`: Number of layers (default: 6)
- `--n_embd`: Embedding dimension (default: 512)
- `--dim_att`: Attention dimension (default: 0, means equals n_embd)
- `--dim_ffn`: FFN dimension (default: 0)
- `--head_size_a`: Head size (default: 64)

**Training Configuration** [RWKV-v5/train.py:28-33]():
- `--ctx_len`: Context length (default: 1024)
- `--epoch_steps`: Steps per mini-epoch (default: 1000)
- `--epoch_count`: Number of mini-epochs (default: 500)
- `--micro_bsz`: Micro batch size per GPU (default: 12)

**Optimizer Settings** [RWKV-v5/train.py:44-54]():
- `--lr_init`: Initial learning rate (default: 6e-4)
- `--lr_final`: Final learning rate (default: 1e-5)
- `--beta1`: Adam beta1 (default: 0.9)
- `--beta2`: Adam beta2 (default: 0.99)
- `--weight_decay`: Weight decay (default: 0)
- `--grad_clip`: Gradient clipping (default: 1.0)

Sources: [RWKV-v5/train.py:16-76]()

## Model Variants

RWKV-v5 supports multiple model variants via the `--my_testing` parameter [RWKV-v5/train.py:74]():

| Variant | Description | Status |
|---------|-------------|--------|
| `x052` | RWKV-5.2 (RWKV-5 final release) | Stable |
| `x060` | RWKV-6.0 (enhanced) | Testing |
| `x070` | Latest experimental variant | Testing |
| `mamba` | Mamba SSM integration | Requires `mamba_ssm` [RWKV-v5/demo-training-run.sh:14]() |

The variant is set via environment variable [RWKV-v5/train.py:119]():
```python
os.environ["RWKV_MY_TESTING"] = args.my_testing
```

Sources: [RWKV-v5/train.py:74](), [RWKV-v5/train.py:119](), [RWKV-v5/demo-training-run.sh:12-14]()

## Pile Stage Training

RWKV-v5 uses a multi-stage training approach controlled by `--my_pile_stage` [RWKV-v5/train.py:57]():

**Stage 1 (Initialization)** [RWKV-v5/demo-training-prepare.sh:32]():
- Generates initial weights
- Saves to `rwkv-init.pth`

**Stage 3 (Training)** [RWKV-v5/demo-training-run.sh:47]():
- Uses magic prime for deterministic shuffling
- Requires `--magic_prime` to be set correctly for the dataset size [RWKV-v5/demo-training-run.sh:38]()

The deterministic shuffling logic in `MyDataset` [RWKV-v5/src/dataset.py:141-144]():
```python
factor = (math.sqrt(5) - 1) / 2
factor = int(magic_prime * factor)
i = ((factor * ii * ii * ii) % magic_prime) * ctx_len
i = i + args.my_pile_shift
```

Sources: [RWKV-v5/train.py:57](), [RWKV-v5/src/dataset.py:120-145](), [RWKV-v5/demo-training-run.sh:38-48]()

## State-Based Training

RWKV-v5 supports state-based training via the `wkv6state` kernel, which maintains explicit state tensors during forward and backward passes.

Title: WKV6State CUDA Entity Map
```mermaid
graph TB
    subgraph "Python Interface"
        train_py["train.py<br/>--train_type states"]
        trainer_py["src/trainer.py<br/>my_save()"]
    end
    
    subgraph "CUDA Backend"
        cpp_op["wkv6state_op.cpp<br/>PYBIND11_MODULE"]
        cu_kernel["wkv6state_cuda.cu<br/>kernel_forward<br/>kernel_backward_111<br/>kernel_backward_222"]
    end
    
    train_py --> trainer_py
    trainer_py -->|Saves states only| trainer_py
    cpp_op --> cu_kernel
```

### WKV6State CUDA Kernel Architecture

**Forward Kernel** [RWKV-v5/cuda/wkv6state_cuda.cu:7-65]():
- Grid: `B * H` blocks (batch × heads) [RWKV-v5/cuda/wkv6state_cuda.cu:11-12]()
- Uses shared memory for `r`, `k`, `u`, `w` [RWKV-v5/cuda/wkv6state_cuda.cu:17]()
- State tensor shape: `[B, H, N, N]` stored per-batch-head [RWKV-v5/cuda/wkv6state_cuda.cu:15]()
- Updates state iteratively: `s.x = s.x * w_.x + x.x` [RWKV-v5/cuda/wkv6state_cuda.cu:58]()

**Backward Kernels** [RWKV-v5/cuda/wkv6state_cuda.cu:68-293]():
- `kernel_backward_111`: Computes gradients for r, k, v, u, and state [RWKV-v5/cuda/wkv6state_cuda.cu:68-70]()
- `kernel_backward_222`: Computes gradients for w (time decay) [RWKV-v5/cuda/wkv6state_cuda.cu:191-193]()
- Accumulates state gradients in `sssss` array [RWKV-v5/cuda/wkv6state_cuda.cu:182]()

**State Saving** [RWKV-v5/src/trainer.py:23-28]():
When `args.train_type == 'states'`, the trainer only saves parameters containing `time_sta`:
```python
if args.train_type == 'states':
    ddd = {}
    for k, v in dd.items():
        if 'time_sta' in k:
            ddd[k] = v.clone()
    torch.save(ddd, ff)
```

Sources: [RWKV-v5/cuda/wkv6state_cuda.cu:1-309](), [RWKV-v5/cuda/wkv6state_op.cpp:1-23](), [RWKV-v5/src/trainer.py:23-28]()

## Data Loading and Monitoring

### MyDataset Implementation

The `MyDataset` class handles data loading with support for multiple formats [RWKV-v5/src/dataset.py:14-16]():

| Data Type | Description | Use Case |
|-----------|-------------|----------|
| `binidx` | Memory-mapped binary index [RWKV-v5/src/dataset.py:18]() | Large datasets (Pile) |
| `numpy` | NumPy array [RWKV-v5/src/dataset.py:57]() | Medium datasets |
| `uint16` | Binary uint16 [RWKV-v5/src/dataset.py:63]() | Compact storage |
| `utf-8` | Text files [RWKV-v5/src/dataset.py:79]() | Small datasets |

### Training Callback

The `train_callback` in `src/trainer.py` handles:
- **Learning Rate Schedule**: Supports linear, exponential, and cosine decay [RWKV-v5/src/trainer.py:43-71]()
- **Logging**: Integration with `wandb` and local `train_log.txt` [RWKV-v5/src/trainer.py:104-121]()
- **Checkpointing**: Automatic saving of model weights via `my_save` [RWKV-v5/src/trainer.py:7-30]()

Sources: [RWKV-v5/src/dataset.py:14-201](), [RWKV-v5/src/trainer.py:32-162]()

## Training Best Practices

### DeepSpeed Configuration

DeepSpeed bucket sizes are configured for optimal memory usage [RWKV-v5/train.py:61]():
- Consumer GPUs: Set `--ds_bucket_mb 2` [RWKV-v5/demo-training-run.sh:44]()
- Enterprise GPUs (A100): Set `--ds_bucket_mb 200` [RWKV-v5/demo-training-run.sh:44]()

### Optimization Settings

- **Gradient Checkpointing**: Use `--grad_cp 1` to save VRAM at the cost of speed [RWKV-v5/train.py:50]().
- **Precision**: `bf16` is recommended for stability and performance [RWKV-v5/demo-training-run.sh:52]().
- **Weight Decay**: Default is 0, but `0.001` or `0.1` can be used for regularization [RWKV-v5/train.py:52](), [RWKV-v5/demo-training-run.sh:51]().

Sources: [RWKV-v5/train.py:16-87](), [RWKV-v5/demo-training-run.sh:1-53]()

---

# Page: RWKV-v4neo Training

# RWKV-v4neo Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4/src/trainer.py](RWKV-v4/src/trainer.py)
- [RWKV-v4/src/utils.py](RWKV-v4/src/utils.py)
- [RWKV-v4neo/src/model_img.py](RWKV-v4neo/src/model_img.py)
- [RWKV-v4neo/src/trainer.py](RWKV-v4neo/src/trainer.py)
- [RWKV-v4neo/train.py](RWKV-v4neo/train.py)

</details>



## Purpose and Scope

This document covers the RWKV-v4neo training infrastructure, focusing on stage-based Pile dataset training with deterministic shuffling, PyTorch Lightning orchestration, and DeepSpeed integration. RWKV-v4neo represents the production-ready RWKV-4 variant with BFloat16 optimization, WKV5 CUDA kernels (see [RWKV-v4neo](#3.4)), and multi-stage training support for large-scale pretraining.

**Key v4neo training features:**
- Stage-based training with magic prime deterministic shuffling [RWKV-v4neo/train.py:182-243]()
- Binidx/numpy/text data format support [RWKV-v4neo/train.py:61-63]()
- DeepSpeed ZeRO optimization stages 2/3 [RWKV-v4neo/train.py:43-52]()
- Automatic checkpoint resumption for multi-stage training [RWKV-v4neo/train.py:182-243]()
- Optional image autoencoder training mode [RWKV-v4neo/src/model_img.py:294-399]()

For RWKV-v7 training, see [RWKV-v7 Training](#4.1). For RWKV-v5 training, see [RWKV-v5 Training](#4.2). For data format details, see [Data Preparation](#4.4).

**Sources:** [RWKV-v4neo/train.py:1-384](), [RWKV-v4neo/src/trainer.py:1-244]()

---

## Training Pipeline Overview

The v4neo training pipeline is built on PyTorch Lightning and integrates with DeepSpeed for distributed training optimization. The training process is coordinated by a main entry script that handles configuration, model instantiation, data loading, and training execution.

### System Architecture

```mermaid
graph TB
    CLI["train.py __main__"]
    Args["ArgumentParser<br/>src/train.py:54-131"]
    
    Dataset["MyDataset<br/>src/dataset.py"]
    BinIdx["MMapIndexedDataset<br/>src/utils.py:24-28"]
    Numpy["numpy.load<br/>src/utils.py:29-33"]
    
    Model["Model Selection<br/>src/train.py:311-322"]
    RWKV["RWKV(args)<br/>src/model.py"]
    RWKV_IMG["RWKV_IMG(args)<br/>src/model_img.py"]
    
    GenInit["generate_init_weight()<br/>src/trainer.py:202-244"]
    
    Callback["train_callback(args)<br/>src/trainer.py:25-200"]
    OnBatchStart["on_train_batch_start()<br/>src/trainer.py:30-114"]
    OnBatchEnd["on_train_batch_end()<br/>src/trainer.py:116-158"]
    OnEpochEnd["on_train_epoch_end()<br/>src/trainer.py:171-200"]
    
    Trainer["pl.Trainer<br/>src/train.py:330-383"]
    DeepSpeed["DeepSpeedStrategy<br/>src/train.py:43-52"]
    
    Output["Checkpoint Files<br/>rwkv-{epoch}.pth"]
    Log["train_log.txt<br/>src/trainer.py:97-104"]
    
    CLI --> Args
    Args --> Dataset
    Dataset --> BinIdx
    Dataset --> Numpy
    
    Args --> Model
    Model --> RWKV
    Model --> RWKV_IMG
    
    RWKV --> GenInit
    RWKV_IMG --> GenInit
    
    GenInit --> Trainer
    Dataset --> Trainer
    Callback --> Trainer
    
    Callback --> OnBatchStart
    Callback --> OnBatchEnd
    Callback --> OnEpochEnd
    
    Trainer --> DeepSpeed
    Trainer --> Output
    Trainer --> Log
```

**Sources:** [RWKV-v4neo/train.py:8-383](), [RWKV-v4neo/src/trainer.py:25-244](), [RWKV-v4/src/utils.py:18-72]()

---

## Training Entry Point

The main training script `train.py` serves as the entry point and configuration hub for all training runs. It accepts command-line arguments for model architecture, data paths, hyperparameters, and hardware settings.

### Key Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--load_model` | str | "" | Path to pretrained checkpoint [RWKV-v4neo/train.py:56]() |
| `--wandb` | str | "" | WandB project name (empty disables) [RWKV-v4neo/train.py:57]() |
| `--proj_dir` | str | "out" | Project output directory [RWKV-v4neo/train.py:58]() |
| `--data_file` | str | "" | Path to training data [RWKV-v4neo/train.py:61]() |
| `--data_type` | str | "utf-8" | Data format: utf-8, numpy, binidx, wds_img, uint16 [RWKV-v4neo/train.py:62]() |
| `--ctx_len` | int | 1024 | Context length [RWKV-v4neo/train.py:65]() |
| `--n_layer` | int | 6 | Number of transformer blocks [RWKV-v4neo/train.py:72]() |
| `--n_embd` | int | 512 | Embedding dimension [RWKV-v4neo/train.py:73]() |
| `--micro_bsz` | int | 12 | Micro batch size per GPU [RWKV-v4neo/train.py:71]() |
| `--lr_init` | float | 6e-4 | Initial learning rate [RWKV-v4neo/train.py:81]() |
| `--lr_final` | float | 1e-5 | Final learning rate [RWKV-v4neo/train.py:82]() |
| `--precision` | str | "fp16" | Training precision: fp32, tf32, fp16, bf16 [RWKV-v4neo/train.py:155]() |
| `--strategy` | str | "auto" | Training strategy: ddp, deepspeed_stage_2, etc. [RWKV-v4neo/train.py:156]() |
| `--grad_cp` | int | 0 | Gradient checkpointing (saves VRAM) [RWKV-v4neo/train.py:87]() |

**Sources:** [RWKV-v4neo/train.py:54-131]()

### Training Configuration Setup

```mermaid
graph TB
    Args["Parsed Arguments<br/>src/train.py:54-131"]
    
    Validation["Validation<br/>src/train.py:135-161"]
    
    EnvSetup["Environment Setup<br/>src/train.py:163-292"]
    
    PileConfig["Pile Dataset Config<br/>src/train.py:182-243"]
    
    PytorchConfig["PyTorch Backend Config<br/>src/train.py:294-306"]
    
    DatasetInit["Initialize MyDataset<br/>src/train.py:308-309"]
    
    ModelInit["Initialize Model<br/>src/train.py:311-322"]
    
    Args --> Validation
    Validation --> EnvSetup
    EnvSetup --> PileConfig
    PileConfig --> PytorchConfig
    PytorchConfig --> DatasetInit
    DatasetInit --> ModelInit
```

**Sources:** [RWKV-v4neo/train.py:135-328]()

---

## Trainer Callbacks

The `train_callback` class in `src/trainer.py` implements PyTorch Lightning callbacks that handle learning rate scheduling, checkpoint saving, loss tracking, and experiment logging throughout training.

### Callback Lifecycle

```mermaid
graph TB
    TrainStart["on_train_epoch_start<br/>src/trainer.py:159-170"]
    
    BatchStart["on_train_batch_start<br/>src/trainer.py:30-114"]
    
    BatchEnd["on_train_batch_end<br/>src/trainer.py:116-158"]
    
    EpochEnd["on_train_epoch_end<br/>src/trainer.py:171-200"]
    
    TrainStart --> BatchStart
    BatchStart --> BatchEnd
    BatchEnd --> EpochEnd
    EpochEnd --> TrainStart
```

**Sources:** [RWKV-v4neo/src/trainer.py:25-200]()

### Learning Rate Scheduling

The `train_callback.on_train_batch_start()` method implements multi-mode learning rate scheduling with warmup:

```mermaid
graph TB
    CalcStep["real_step calculation<br/>src/trainer.py:34"]
    
    CheckExit{"args.my_exit_tokens != 0?"}
    
    CosineMode["Cosine Decay Mode<br/>src/trainer.py:53-71"]
    
    ExpMode["Exponential/Linear Decay<br/>src/trainer.py:36-49"]
    
    Warmup{"trainer.global_step < warmup_steps?<br/>src/trainer.py:72-73"}
    
    UpdateOptim["Update optimizer<br/>src/trainer.py:80-87"]
    
    CalcStep --> CheckExit
    CheckExit -->|Yes| CosineMode
    CheckExit -->|No| ExpMode
    
    CosineMode --> Warmup
    ExpMode --> Warmup
    Warmup --> UpdateOptim
```

**Three LR schedule modes:**

1. **Cosine decay** (`my_exit_tokens != 0`): Token-based cosine schedule with automatic exit [RWKV-v4neo/src/trainer.py:53-71]().
2. **Exponential decay** (`lr_final > 0` and `lr_init > 0`): `lr = lr_init * exp(log(lr_final/lr_init) * progress^1)` [RWKV-v4neo/src/trainer.py:48-49]().
3. **Linear decay** (`lr_final == 0` or `lr_init == 0`): `lr = lr_init + (lr_final - lr_init) * progress` [RWKV-v4neo/src/trainer.py:46-47]().

**Warmup**: All modes apply warmup scaling `lr = lr * (0.2 + 0.8 * step / warmup_steps)` for initial steps [RWKV-v4neo/src/trainer.py:72-73]().

**Sources:** [RWKV-v4neo/src/trainer.py:30-90]()

### Checkpoint Saving Strategy

Checkpoints are saved through the `train_callback` class at multiple trigger points:

| Checkpoint | Trigger | Created By |
|------------|---------|------------|
| `rwkv-init.pth` | Before training | `generate_init_weight()` [RWKV-v4neo/src/trainer.py:238]() |
| `rwkv-{epoch}.pth` | Every `epoch_save` epochs | `on_train_epoch_end()` [RWKV-v4neo/src/trainer.py:188]() |
| `rwkv-final.pth` | Training completion | `on_train_batch_end()` [RWKV-v4neo/src/trainer.py:155]() |

**`my_save()` function behavior:**
- S3 upload for specific paths: "14b-run1", "world/14b", "world/7b" [RWKV-v4neo/src/trainer.py:8-18]().
- DeepSpeed Stage 3: Uses `trainer.save_checkpoint(ff, weights_only=True)` [RWKV-v4neo/src/trainer.py:21]().
- Otherwise: Standard `torch.save(dd, ff)` [RWKV-v4neo/src/trainer.py:23]().

**Sources:** [RWKV-v4neo/src/trainer.py:7-23](), [RWKV-v4neo/src/trainer.py:116-200]()

---

## Weight Initialization

The `generate_init_weight()` function creates initial model weights, with special handling for stage 1 Pile training that reshapes weights from a pretrained checkpoint.

### Initialization Workflow

```mermaid
graph TB
    Call["generate_init_weight()<br/>src/trainer.py:202"]
    
    GenBase["model.generate_init_weight()<br/>src/trainer.py:204"]
    
    CheckStage{"my_pile_stage == 1?<br/>src/trainer.py:206"}
    
    ReshapeLoop["Reshape/Interpolate Weights<br/>src/trainer.py:216-236"]
    
    SaveWeights["torch.save(mm, ff)<br/>src/trainer.py:238"]
    
    Call --> GenBase
    GenBase --> CheckStage
    CheckStage -->|Yes| ReshapeLoop
    ReshapeLoop --> SaveWeights
    CheckStage -->|No| SaveWeights
```

**Linear interpolation formula for weight reshaping:**
This enables loading checkpoints from different model sizes (e.g., loading 1B weights into 1.5B model) by mapping indices between source and target sizes [RWKV-v4neo/src/trainer.py:220-232]().

**Sources:** [RWKV-v4neo/src/trainer.py:202-244](), [RWKV-v4neo/train.py:325-328]()

---

## Image Model Training

RWKV-v4neo includes support for image autoencoder training through the `RWKV_IMG` class, which implements a learnable image compression model with CLIP-guided training.

### Image Model Architecture

```mermaid
graph TB
    Input["Input Image"]
    Encoder["R_ENCODER<br/>src/model_img.py:166"]
    Binary["ToBinary Quantization<br/>src/model_img.py:150"]
    Decoder["R_DECODER<br/>src/model_img.py:237"]
    Output["Reconstructed Image"]
    
    Input --> Encoder
    Encoder --> Binary
    Binary --> Decoder
    Decoder --> Output
```

**Sources:** [RWKV-v4neo/src/model_img.py:166-286](), [RWKV-v4neo/src/model_img.py:294-399]()

### Image Training Loss Components

The image model uses a sophisticated multi-component loss:

**1. DISTS Loss (Perceptual)**
- Deep Image Structure and Texture Similarity [RWKV-v4neo/src/model_img.py:52-148]().
- Uses pretrained VGG16 features and L2 pooling [RWKV-v4neo/src/model_img.py:27-49]().

**2. CLIP Loss (Semantic)**
- Measures cosine similarity in CLIP embedding space [RWKV-v4neo/src/model_img.py:381-394]().
- Supports multiple CLIP variants: ViT-B/32, ViT-B/16, ViT-L/14 [RWKV-v4neo/src/model_img.py:311-316]().

**3. L1 Loss (Optional)**
- Direct pixel-level reconstruction `F.l1_loss(out, img)` [RWKV-v4neo/src/model_img.py:378]().

**Sources:** [RWKV-v4neo/src/model_img.py:52-148](), [RWKV-v4neo/src/model_img.py:372-399]()

---

## PyTorch Lightning and DeepSpeed Integration

### Trainer Configuration

The training script configures PyTorch Lightning Trainer with specific settings optimized for RWKV:

- **Precision**: Supports fp32, tf32, fp16, bf16 [RWKV-v4neo/train.py:155]().
- **Strategy**: Supports `ddp_find_unused_parameters_false`, `deepspeed_stage_2`, `deepspeed_stage_3` [RWKV-v4neo/train.py:156]().
- **Gradient Clipping**: Fixed at 1.0 [RWKV-v4neo/train.py:356]().
- **DeepSpeed Buckets**: Configurable via `ds_bucket_mb` (default 200MB) [RWKV-v4neo/train.py:376-378]().

**Sources:** [RWKV-v4neo/train.py:152-383]()

---

## Multi-Stage Pile Training

RWKV-v4neo includes special support for training on the Pile dataset with deterministic shuffling using magic primes [RWKV-v4neo/train.py:182-243]().

### Pile Training Stages

- **Stage 0**: Standard random sampling (default) [RWKV-v4neo/train.py:93]().
- **Stage 1**: Weight initialization from existing checkpoint, then exit [RWKV-v4neo/src/trainer.py:241-243]().
- **Stage 2+**: Deterministic shuffling with magic prime cubic hashing [RWKV-v4neo/train.py:182-243]().

**Magic Prime Selection:**
The script automatically selects magic primes based on `ctx_len` (e.g., 324331313 for 1024) to ensure unique sequence starting points [RWKV-v4neo/train.py:192-205]().

**Sources:** [RWKV-v4neo/train.py:182-243](), [RWKV-v4neo/src/trainer.py:202-244]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4/src/binidx.py](RWKV-v4/src/binidx.py)
- [RWKV-v4neo/src/binidx.py](RWKV-v4neo/src/binidx.py)
- [RWKV-v4neo/src/dataset.py](RWKV-v4neo/src/dataset.py)
- [RWKV-v5/demo.jsonl](RWKV-v5/demo.jsonl)
- [RWKV-v5/make_data.py](RWKV-v5/make_data.py)
- [RWKV-v5/tokenizer/__init__.py](RWKV-v5/tokenizer/__init__.py)
- [RWKV-v5/tokenizer/rwkv_tokenizer.py](RWKV-v5/tokenizer/rwkv_tokenizer.py)
- [RWKV-v7/train_temp/cuda/wkv7_cuda.cu](RWKV-v7/train_temp/cuda/wkv7_cuda.cu)
- [RWKV-v7/train_temp/cuda/wkv7_op.cpp](RWKV-v7/train_temp/cuda/wkv7_op.cpp)
- [RWKV-v7/train_temp/requirements.txt](RWKV-v7/train_temp/requirements.txt)
- [RWKV-v7/train_temp/src/__init__.py](RWKV-v7/train_temp/src/__init__.py)
- [RWKV-v7/train_temp/src/binidx.py](RWKV-v7/train_temp/src/binidx.py)

</details>



**Purpose**: This document explains how data is prepared, loaded, and processed for training RWKV models. It covers supported dataset formats, the memory-mapped data loading infrastructure, the deterministic shuffling algorithm used for distributed training, and special features like QA masking.

For information about training configuration and hyperparameters, see [Training Configuration](#4.5). For details on the overall training pipeline, see [Training Pipeline](#4). For tokenization details, see [Tokenization](#5.5).

## Supported Dataset Formats

The RWKV training pipeline supports multiple dataset formats through the `MyDataset` class, providing flexibility for different training scenarios and data sources.

### Overview of Data Types

| Format | Use Case | File Extension | Memory Efficiency | Primary Version |
|--------|----------|----------------|-------------------|-----------------|
| `binidx` | Large-scale training (The Pile) | `.bin` + `.idx` | Very High (memory-mapped) | v4neo, v5, v7 |
| `numpy` | Small to medium datasets | `.npy` | Medium | All |
| `uint16` | Pre-tokenized fixed-length samples | `.bin` (raw) | High | v4neo, v5 |
| `utf-8` / `utf-16le` | Raw text files | `.txt` | Low | All |
| `dummy` | Testing and debugging | N/A (generated) | N/A | All |
| `wds_img` | Image training with WebDataset | `.tar` | High (streaming) | v4neo |

Sources: [RWKV-v4neo/src/dataset.py:14-103](), [RWKV-v5/make_data.py:35-55]()

### binidx Format (Primary Format)

The `binidx` format is the primary format for large-scale training, particularly with The Pile dataset. It uses memory-mapped files for efficient random access without loading the entire dataset into RAM.

**File Structure**:
- `.bin` file: Binary file containing concatenated tokenized sequences.
- `.idx` file: Index file providing fast offset lookups into the `.bin` file.

**Two Versions of Pile Handling**:

1. **Version 1** (`my_pile_version=1`): Single large binidx file pair.
   - Accessed directly via `MMapIndexedDataset`.
   - Data size calculated from binary buffer size: `len(self.data._bin_buffer) // self.data._index._dtype_size`.
   
2. **Version 2** (`my_pile_version=2`): Multiple binidx file pairs with a manifest list file.
   - List file format: Each line contains `<path> <chunk_count> <cutoff>`.
   - Allows splitting large datasets across multiple files.
   - Automatic routing to correct file based on sample index.

```mermaid
graph TB
    subgraph "binidx Version 1"
        BinFile1["dataset.bin<br/>(Token Data)"]
        IdxFile1["dataset.idx<br/>(Offsets)"]
        MMap1["MMapIndexedDataset"]
    end
    
    subgraph "binidx Version 2"
        ListFile["dataset.list<br/>(File Manifest)"]
        BinFile2A["chunk_0.bin"]
        IdxFile2A["chunk_0.idx"]
        BinFile2B["chunk_1.bin"]
        IdxFile2B["chunk_1.idx"]
        MMap2A["MMapIndexedDataset"]
        MMap2B["MMapIndexedDataset"]
    end
    
    BinFile1 --> MMap1
    IdxFile1 --> MMap1
    
    ListFile --> MMap2A
    ListFile --> MMap2B
    BinFile2A --> MMap2A
    IdxFile2A --> MMap2A
    BinFile2B --> MMap2B
    IdxFile2B --> MMap2B
    
    MMap1 --> Dataset["MyDataset.__getitem__"]
    MMap2A --> Dataset
    MMap2B --> Dataset
```

**Title**: binidx Format Versions

Sources: [RWKV-v4neo/src/dataset.py:18-37](), [RWKV-v4neo/src/binidx.py:48-200](), [RWKV-v7/train_temp/src/binidx.py:46-200]()

### numpy Format

Simple numpy array format for smaller datasets or custom tokenized data.

- **Loading**: `np.load(args.data_file).astype("int")` [RWKV-v4neo/src/dataset.py:58]()
- **Access**: Direct array indexing.
- **Use Case**: Datasets that fit in memory, quick prototyping.

Sources: [RWKV-v4neo/src/dataset.py:57-62]()

### uint16 Format

Binary format storing 16-bit unsigned integers, pre-shaped into fixed-length samples.

- **Loading**: `np.fromfile(args.data_file, dtype=np.uint16).astype("int32").reshape(-1, args.my_sample_len)` [RWKV-v4neo/src/dataset.py:64]()
- **Structure**: Each row is a complete sample of length `my_sample_len`.
- **Use Case**: Pre-processed datasets with consistent sample length.

Sources: [RWKV-v4neo/src/dataset.py:63-68]()

### Text Formats

Direct text file loading with character-level tokenization or UTF encoding.

- **Encodings**: `utf-8`, `utf-16le`, or custom based on `args.data_type`.
- **Tokenization**: Character-level vocabulary built from unique characters [RWKV-v4neo/src/dataset.py:86-87]().
- **Vocabulary**: Automatically generated and saved to `vocab.json` [RWKV-v4neo/src/dataset.py:97-98]().

Sources: [RWKV-v4neo/src/dataset.py:84-102]()

## Memory-Mapped Data Loading

### MMapIndexedDataset Class

The `MMapIndexedDataset` class (defined in `binidx.py`) provides efficient memory-mapped access to large dataset files without loading them into RAM.

```mermaid
graph LR
    DiskBin["Disk Storage<br/>dataset.bin<br/>(GB to TB)"]
    DiskIdx["Disk Storage<br/>dataset.idx<br/>(MB)"]
    
    MMapBin["Memory Map<br/>_bin_buffer<br/>(Virtual Memory)"]
    MMapIdx["Index Map<br/>_index<br/>(Loaded)"]
    
    GetMethod["get(idx, offset, length)"]
    Tokens["Token Sequence<br/>numpy array"]
    
    DiskBin -.mmap.-> MMapBin
    DiskIdx -.load.-> MMapIdx
    
    MMapBin --> GetMethod
    MMapIdx --> GetMethod
    GetMethod --> Tokens
```

**Title**: MMapIndexedDataset Architecture

**Key Features**:
- **Memory Efficiency**: Only the index file is loaded; data is accessed via `np.memmap` [RWKV-v4neo/src/binidx.py:195]().
- **Dtype Support**: Supports `uint8`, `int32`, `uint16`, etc., mapped to specific codes [RWKV-v4neo/src/binidx.py:25-34]().
- **Warmup**: Optional `_warmup_mmap_file` to trigger OS page caching [RWKV-v4neo/src/binidx.py:19-23]().

Sources: [RWKV-v4neo/src/binidx.py:48-217](), [RWKV-v7/train_temp/src/binidx.py:46-217]()

## Deterministic Shuffling with Magic Primes

### The Magic Prime Algorithm

One of the most sophisticated features of RWKV data preparation is the **deterministic shuffling algorithm** using magic primes. This ensures consistent data ordering across distributed training runs without loading the full dataset into memory.

```mermaid
graph TB
    Inputs["Training Inputs"]
    Epoch["epoch<br/>(real_epoch)"]
    Idx["idx<br/>(batch item index)"]
    Rank["rank<br/>(GPU ID)"]
    WorldSize["world_size<br/>(total GPUs)"]
    
    Inputs --> Epoch
    Inputs --> Idx
    Inputs --> Rank
    Inputs --> WorldSize
    
    LinearIndex["ii = 1 + epoch × samples_per_epoch<br/>+ (idx × world_size) + rank"]
    
    Epoch --> LinearIndex
    Idx --> LinearIndex
    Rank --> LinearIndex
    WorldSize --> LinearIndex
    
    MagicPrime["Magic Prime Hashing<br/>factor = magic_prime × φ<br/>i = ((factor × ii³) % magic_prime) × ctx_len<br/>i = i + my_pile_shift"]
    
    LinearIndex --> MagicPrime
    MagicPrime --> DataAccess["data.get(idx=0, offset=i, length=req_len)"]
```

**Title**: Magic Prime Deterministic Shuffling Algorithm

**Algorithm Details**:
1. **Linear Index Calculation**: Each training step gets a unique index `ii` based on epoch, rank, and batch index [RWKV-v4neo/src/dataset.py:165-167]().
2. **Magic Prime Hashing**: Uses a cubic polynomial hashing with a golden ratio factor:
   ```python
   factor = int(magic_prime * ((math.sqrt(5) - 1) / 2))
   i = ((factor * ii * ii * ii) % magic_prime) * ctx_len
   ```
3. **Prime Constraints**: The prime must satisfy `magic_prime % 3 == 2` to ensure the cubic function is a permutation in the field [RWKV-v4neo/src/dataset.py:55]().

Sources: [RWKV-v4neo/src/dataset.py:165-189](), [RWKV-v5/make_data.py:152-160]()

## Data Creation Utilities

### make_data.py

The `make_data.py` script converts raw `.jsonl` files into the optimized `binidx` format used for training.

**Workflow**:
1. **Shuffle and Duplicate**: Shuffles the input lines `N_EPOCH` times to create a large temporary file [RWKV-v5/make_data.py:99-104]().
2. **Tokenization**: Uses `TRIE_TOKENIZER` to encode text. Tokens are appended with a `0` (end-of-document marker) [RWKV-v5/make_data.py:57-65]().
3. **MMapIndexedDatasetBuilder**: Writes tokens to `.bin` and generates the `.idx` metadata [RWKV-v5/make_data.py:40-55]().
4. **Magic Prime Calculation**: Automatically calculates the optimal `magic_prime` for the resulting dataset size [RWKV-v5/make_data.py:152-160]().

Sources: [RWKV-v5/make_data.py:1-160](), [RWKV-v5/tokenizer/rwkv_tokenizer.py:49-104]()

## QA Masking

### Purpose and Implementation

QA masking (`my_qa_mask`) allows training models to distinguish between prompt/question and response/answer sections, only calculating loss on the latter.

- **Data Mixing**: If `my_qa_mask > 0`, the loader alternates between the primary QA dataset and a general text dataset (Pile) [RWKV-v4neo/src/dataset.py:168-175]().
- **Marker Detection**: It looks for specific token sequences (e.g., `[187, 187, 34, 27]`) to identify the start of the answer section [RWKV-v4neo/src/dataset.py:215-225]().
- **Mask Vector**: Returns a mask `z` where `1` indicates positions where loss should be calculated [RWKV-v4neo/src/dataset.py:230-243]().

Sources: [RWKV-v4neo/src/dataset.py:39-45](), [RWKV-v4neo/src/dataset.py:215-243]()

## Dataset Integration

### MyDataset Class Architecture

```mermaid
graph TB
    Args["args<br/>(Training Arguments)"]
    
    subgraph "MyDataset Initialization"
        Constructor["MyDataset.__init__(args)"]
        DataType{"args.data_type"}
        
        InitBinidx["Load MMapIndexedDataset<br/>[binidx.py:172]"]
        InitNumpy["np.load(data_file)"]
        InitText["Build char-vocab<br/>[dataset.py:86]"]
    end
    
    subgraph "Data Access"
        GetItem["MyDataset.__getitem__(idx)"]
        FetchTokens["MMapIndexedDataset.get()<br/>[binidx.py:179]"]
        CreateTensors["x = dix[:-1]<br/>y = dix[1:]"]
    end
    
    Args --> Constructor
    Constructor --> DataType
    DataType -->|binidx| InitBinidx
    DataType -->|numpy| InitNumpy
    DataType -->|text| InitText
    
    GetItem --> FetchTokens
    FetchTokens --> CreateTensors
    CreateTensors --> ReturnXY["return x, y, (z)"]
```

**Title**: MyDataset Class Flow and Entity Association

Sources: [RWKV-v4neo/src/dataset.py:14-103](), [RWKV-v4neo/src/binidx.py:172-192](), [RWKV-v4neo/src/dataset.py:107-245]()

---

# Page: Training Configuration

# Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/src/model_img.py](RWKV-v4neo/src/model_img.py)
- [RWKV-v4neo/src/trainer.py](RWKV-v4neo/src/trainer.py)
- [RWKV-v4neo/train.py](RWKV-v4neo/train.py)
- [RWKV-v5/cuda/wkv6state_cuda.cu](RWKV-v5/cuda/wkv6state_cuda.cu)
- [RWKV-v5/cuda/wkv6state_op.cpp](RWKV-v5/cuda/wkv6state_op.cpp)
- [RWKV-v5/src/dataset.py](RWKV-v5/src/dataset.py)
- [RWKV-v5/train.py](RWKV-v5/train.py)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)
- [Research/better_lr_schedule.png](Research/better_lr_schedule.png)

</details>



This page documents training hyperparameters, learning rate schedules, weight decay, and DeepSpeed integration for RWKV models. It covers the configuration of model size parameters, hardware settings, and the specific optimization logic implemented in the training pipeline.

## Training Configuration Components

Training an RWKV model requires configuring several categories of parameters that work together to control how training proceeds:

```mermaid
flowchart TD
    subgraph "Training Configuration"
        direction TB
        ModelConfig["Model Configuration"] 
        TrainingParams["Training Process Parameters"]
        HardwareSettings["Hardware & Precision Settings"]
        DataConfig["Data Configuration"]
        CheckpointConfig["Checkpointing & Loading"]
    end
    
    ModelConfig --> n_layer["n_layer: Number of layers"]
    ModelConfig --> n_embd["n_embd: Embedding dimension"]
    ModelConfig --> ctx_len["ctx_len: Context length"]
    ModelConfig --> arch_params["Architecture parameters\n(pre_ffn, head_qk, etc.)"]
    
    TrainingParams --> lr["Learning rate\n(lr_init, lr_final)"]
    TrainingParams --> batch["Batch size\n(micro_bsz)"]
    TrainingParams --> optim["Optimizer settings\n(betas, eps, etc.)"]
    TrainingParams --> epochs["Epoch configuration"]
    
    HardwareSettings --> precision["Precision\n(fp16, bf16, fp32, tf32)"]
    HardwareSettings --> accelerator["Accelerator\n(GPU/CPU)"]
    HardwareSettings --> strategy["Training strategy\n(deepspeed, ddp, etc.)"]
    HardwareSettings --> devices["Device configuration\n(devices, nodes)"]
    
    DataConfig --> data_file["data_file: Training data"]
    DataConfig --> data_type["data_type: Data format"]
    DataConfig --> vocab_size["vocab_size: Vocabulary size"]
    
    CheckpointConfig --> load_model["load_model: Model to load"]
    CheckpointConfig --> proj_dir["proj_dir: Output directory"]
    CheckpointConfig --> epoch_save["epoch_save: Save frequency"]
```
Sources: [RWKV-v4neo/train.py:54-121](), [RWKV-v5/train.py:16-76](), [RWKV-v7/train_temp/train.py:16-61]()

## Model Configuration Parameters

The RWKV architecture is determined by several key parameters that affect model size, capacity, and computational requirements.

### Core Model Size Parameters

| Parameter | Description | Common Values | Impact |
|-----------|-------------|---------------|--------|
| `n_layer` | Number of RWKV blocks | 6-24+ | Directly affects model depth and capacity |
| `n_embd` | Embedding dimension | 512-2048+ | Determines model width and representation capacity |
| `ctx_len` | Context length (tokens) | 1024-8192+ | Maximum sequence length the model can process |
| `dim_att` | Attention dimension | Same as `n_embd` | Defaults to `n_embd` if unspecified |
| `dim_ffn` | FFN dimension | ~3.5-4x `n_embd` | Affects representational capacity |

Sources: [RWKV-v4neo/train.py:72-76](), [RWKV-v5/train.py:35-38](), [RWKV-v7/train_temp/train.py:98-101]()

### Architecture-Specific Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `pre_ffn` | Replace first attention layer with FFN | 0 | Can improve performance in some cases |
| `head_qk` | Use head QK trick | 0 | Model architecture variation |
| `head_size` | RWKV head size | 64 | Core parameter for v5/v6/v7 kernels |
| `head_chunk` | LM head VRAM optimization | 0 | 65536+ saves 70% VRAM on LM head; 0 is fastest |
| `my_testing` | Architecture variant | "x070" | Selects between v5.2, v6.0, v7.0 logic |

Sources: [RWKV-v4neo/train.py:76-78](), [RWKV-v7/train_temp/train.py:52-57](), [RWKV-v5/train.py:74]()

## Learning Rate Schedules and Optimization

RWKV implements a custom learning rate scheduler within the `train_callback` class. This logic supports linear decay, exponential decay, and cosine decay based on tokens or steps.

### Learning Rate Calculation Logic

The `train_callback.on_train_batch_start` function manages the learning rate transitions:

1.  **Warmup**: If `trainer.global_step < w_step`, the learning rate is scaled by `(0.2 + 0.8 * trainer.global_step / w_step)`.
2.  **Decay Type**:
    *   **Linear**: If `lr_final` or `lr_init` is 0.
    *   **Exponential**: Calculated as `lr_init * exp(log(lr_final / lr_init) * progress)`.
    *   **Cosine**: Triggered by `my_exit_tokens`. Uses `0.5 * (1 + cos(pi * progress))` factor.
3.  **Layerwise LR**: If `layerwise_lr > 0`, the learning rate for each parameter group is multiplied by its specific `my_lr_scale`.

Sources: [RWKV-v4neo/src/trainer.py:30-88](), [RWKV-v4neo/train.py:81-86]()

### Optimizer Configuration

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `beta1` | Adam β₁ | 0.9 | Momentum |
| `beta2` | Adam β₂ | 0.99 | EMA of squared gradients; use 0.999 for convergence |
| `adam_eps` | Adam epsilon | 1e-8 | Set to 1e-18 in v7 for high-precision stability |
| `weight_decay`| L2 Regularization | 0.01 | Decays exponentially if `weight_decay_final > 0` |

Sources: [RWKV-v4neo/train.py:84-90](), [RWKV-v7/train_temp/train.py:42-46](), [RWKV-v4neo/src/trainer.py:75-78]()

## Hardware and DeepSpeed Integration

RWKV utilizes PyTorch Lightning and DeepSpeed for distributed training.

### Precision and Accelerators
The repository supports `bf16`, `fp16`, and `fp32`. `bf16` is preferred for training stability on supported hardware. Gradient checkpointing (`grad_cp`) can be enabled to trade computation for memory.

Sources: [RWKV-v4neo/train.py:122-128](), [RWKV-v7/train_temp/demo-training-run.sh:41]()

### DeepSpeed Strategies
*   **deepspeed_stage_2**: Shards optimizer states and gradients.
*   **deepspeed_stage_2_offload**: Offloads optimizer states to CPU.
*   **deepspeed_stage_3**: Shards parameters, gradients, and optimizer states.

The `ds_bucket_mb` parameter (default 200) controls the communication bucket size in DeepSpeed.

Sources: [RWKV-v4neo/train.py:43-52](), [RWKV-v5/train.py:61](), [RWKV-v4neo/src/trainer.py:20-23]()

## Configuration Data Flow

The following diagram bridges the high-level configuration parameters to the internal class structures used during training.

```mermaid
graph TD
    subgraph "Natural Language Space (User Config)"
        Args["argparse.ArgumentParser\n(train.py)"]
        Shell["demo-training-run.sh\n(Environment Variables)"]
    end

    subgraph "Code Entity Space (System Implementation)"
        PL_Trainer["pytorch_lightning.Trainer"]
        RWKV_Model["RWKV_RNN (model.py)"]
        Callback["train_callback (trainer.py)"]
        DS_Config["DeepSpeedStrategy"]
    end

    Args -- "lr_init, lr_final, warmup_steps" --> Callback
    Args -- "n_layer, n_embd, vocab_size" --> RWKV_Model
    Args -- "strategy, precision, devices" --> PL_Trainer
    Args -- "ds_bucket_mb" --> DS_Config
    
    Shell -- "RWKV_MY_TESTING" --> RWKV_Model
    Shell -- "RWKV_HEAD_SIZE" --> RWKV_Model
    
    Callback -- "on_train_batch_start()" --> PL_Trainer
    PL_Trainer -- "optimizer.param_groups" --> Callback
```
Sources: [RWKV-v4neo/train.py:54-128](), [RWKV-v4neo/src/trainer.py:25-30](), [RWKV-v7/train_temp/train.py:93-97]()

## Training Sequence and Checkpointing

The training lifecycle involves initialization, the training loop managed by PyTorch Lightning, and periodic saving.

```mermaid
sequenceDiagram
    participant U as User Script
    participant T as PL Trainer
    participant C as train_callback
    participant M as RWKV Model
    participant S as Storage

    U->>M: Initialize weights (fancy_init)
    U->>T: trainer.fit(model, dataset)
    loop Every Batch
        T->>C: on_train_batch_start()
        C->>C: Calculate LR (linear/exp/cosine)
        C->>T: Update optimizer param_groups
        T->>M: Forward/Backward Pass
        T->>C: on_train_batch_end()
        Note over C: Log Loss/LR to WandB
    end
    T->>C: on_train_epoch_end()
    C->>S: my_save(checkpoint.pth)
```
Sources: [RWKV-v4neo/src/trainer.py:30-158](), [RWKV-v4neo/src/trainer.py:164-185](), [RWKV-v4neo/train.py:312-383]()

## Advanced Configuration: RWKV-v7 Specifics

RWKV-v7 ("x070") introduces specialized parameters for its advanced architecture:

| Parameter | Code Symbol | Role |
|-----------|-------------|------|
| **Head Size** | `HEAD_SIZE` | Hard-coded to 64 in custom kernels |
| **Kernel Type** | `RWKV_KERNEL` | Selects fast fused kernels (e.g., `@rwkv3`) |
| **Magic Prime** | `magic_prime` | Used for deterministic data shuffling |
| **Exit Tokens** | `my_exit_tokens` | Defines the total token budget for cosine decay |

Sources: [RWKV-v7/train_temp/src/model.py:41-57](), [RWKV-v7/train_temp/train.py:55-58](), [RWKV-v7/train_temp/demo-training-run.sh:48-62]()

---

# Page: Callbacks and Monitoring

# Callbacks and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/src/model_img.py](RWKV-v4neo/src/model_img.py)
- [RWKV-v4neo/src/trainer.py](RWKV-v4neo/src/trainer.py)
- [RWKV-v4neo/train.py](RWKV-v4neo/train.py)
- [RWKV-v5/src/trainer.py](RWKV-v5/src/trainer.py)
- [RWKV-v7/train_temp/demo-training-prepare-v7-pile.sh](RWKV-v7/train_temp/demo-training-prepare-v7-pile.sh)
- [RWKV-v7/train_temp/demo-training-run-v7-pile.sh](RWKV-v7/train_temp/demo-training-run-v7-pile.sh)
- [RWKV-v7/train_temp/src/dataset.py](RWKV-v7/train_temp/src/dataset.py)
- [RWKV-v7/train_temp/src/trainer.py](RWKV-v7/train_temp/src/trainer.py)

</details>



This page documents the callback system and monitoring infrastructure used during the training process of RWKV models. It covers how training progress is tracked, metrics are logged, and model checkpoints are saved. For information about the general training configuration, see [Training Configuration](4.5).

## 1. Callback System Overview

RWKV leverages PyTorch Lightning's callback framework to monitor and manage the training process. The primary callback implementation is the `train_callback` class, which hooks into different stages of the training lifecycle to implement learning rate scheduling, metric tracking, checkpoint saving, and logging.

### Code Entity Mapping: Callback Lifecycle
The following diagram maps the logical training stages to the specific methods implemented in the `train_callback` class.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start of Training Batch"]
        End["End of Training Batch"]
        EStart["Start of Epoch"]
        EEnd["End of Epoch"]
    end

    subgraph "Code Entity Space (src/trainer.py)"
        CBBatchStart["train_callback.on_train_batch_start"]
        CBBatchEnd["train_callback.on_train_batch_end"]
        CBEpochStart["train_callback.on_train_epoch_start"]
        CBEpochEnd["train_callback.on_train_epoch_end"]
    end

    Start --> CBBatchStart
    End --> CBBatchEnd
    EStart --> CBEpochStart
    EEnd --> CBEpochEnd

    subgraph "Logic Implementation"
        LR["LR & WD Scheduling"]
        Metrics["WandB & Console Logging"]
        Data["Dataset Rank/Epoch Sync"]
        Check["Periodic Checkpointing"]
    end

    CBBatchStart --> LR
    CBBatchEnd --> Metrics
    CBEpochStart --> Data
    CBEpochEnd --> Check
```
Sources: [RWKV-v4neo/src/trainer.py:25-30](), [RWKV-v4neo/src/trainer.py:116-116](), [RWKV-v4neo/src/trainer.py:159-159](), [RWKV-v4neo/src/trainer.py:172-172]()

## 2. Training Lifecycle Callbacks

### 2.1 Batch Start: Scheduling and Initialization
The `on_train_batch_start` method handles the dynamic adjustment of hyperparameters.

1.  **Learning Rate Scheduling**: Calculates the LR based on `warmup_steps`, `lr_init`, and `lr_final`. It supports linear, exponential, and cosine decay modes [RWKV-v4neo/src/trainer.py:36-63]().
2.  **Layerwise LR**: If `layerwise_lr` is enabled, it scales the learning rate for specific parameter groups using `my_lr_scale` [RWKV-v4neo/src/trainer.py:83-85]().
3.  **Logging Setup**: On the very first step (`global_step == 0`), it initializes the `train_log.txt` file and performs `wandb.init` if a project name is provided [RWKV-v4neo/src/trainer.py:93-114]().

### 2.2 Batch End: Monitoring and Exit Conditions
The `on_train_batch_end` method tracks real-time performance.

*   **Throughput Calculation**: Computes `Kt/s` (thousands of tokens per second) and `it/s` using `time.time_ns()` [RWKV-v4neo/src/trainer.py:121-129]().
*   **Loss Tracking**: Calculates a running average of the loss (`my_loss_sum` / `my_loss_count`) [RWKV-v4neo/src/trainer.py:135-137]().
*   **WandB Sync**: Logs loss, lr, weight decay, and total Giga-tokens processed [RWKV-v4neo/src/trainer.py:142-146]().

### 2.3 Epoch Management
*   **on_train_epoch_start**: Synchronizes the `MyDataset` instance with the current `real_epoch` and `global_rank` to ensure proper data shuffling and partitioning across nodes [RWKV-v4neo/src/trainer.py:164-170]().
*   **on_train_epoch_end**: Saves periodic checkpoints (e.g., `rwkv-5.pth`) based on the `epoch_save` parameter and writes summary statistics to the log file [RWKV-v4neo/src/trainer.py:174-200]().

Sources: [RWKV-v4neo/src/trainer.py:30-201](), [RWKV-v7/train_temp/src/trainer.py:13-157]()

## 3. Monitoring Metrics

The callback system tracks several key metrics during training.

| Metric | Code Variable | Source |
| :--- | :--- | :--- |
| **Learning Rate** | `trainer.my_lr` | [RWKV-v4neo/src/trainer.py:89]() |
| **Weight Decay** | `trainer.my_wd` | [RWKV-v4neo/src/trainer.py:90]() |
| **Current Loss** | `trainer.my_loss` | [RWKV-v4neo/src/trainer.py:132]() |
| **Epoch Avg Loss**| `trainer.my_epoch_loss`| [RWKV-v4neo/src/trainer.py:137]() |
| **Throughput** | `kt_s` | [RWKV-v4neo/src/trainer.py:125]() |
| **Total Tokens** | `Gtokens` | [RWKV-v4neo/src/trainer.py:143]() |

Sources: [RWKV-v4neo/src/trainer.py:89-146](), [RWKV-v7/train_temp/src/trainer.py:81-108]()

## 4. Logging Systems

### 4.1 Console and File Logging
RWKV uses a dual-logging strategy. Real-time progress is shown via PyTorch Lightning's progress bar [RWKV-v4neo/src/trainer.py:126-140](), while persistent history is written to `train_log.txt` [RWKV-v4neo/src/trainer.py:97-98]().

### 4.2 Weights & Biases (WandB)
WandB integration is activated via the `--wandb` flag. The system logs training dynamics every step:
```python
if len(args.wandb) > 0:
    lll = {"loss": trainer.my_loss, "lr": trainer.my_lr, "wd": trainer.my_wd, "Gtokens": real_step * token_per_step / 1e9}
    trainer.my_wandb.log(lll, step=int(real_step))
```
Sources: [RWKV-v4neo/src/trainer.py:105-114](), [RWKV-v4neo/src/trainer.py:142-146]()

## 5. Checkpoint Management

### 5.1 Saving Logic (`my_save`)
The `my_save` function handles the physical writing of model weights. It contains specialized logic for cloud synchronization (AWS S3) for large runs (e.g., 14B models) [RWKV-v4neo/src/trainer.py:7-18]().

### 5.2 Checkpoint Types and Triggers
RWKV employs three main checkpointing triggers:

```mermaid
flowchart LR
    subgraph "Triggers"
        T1["Periodic (epoch_save)"]
        T2["Exit Tokens (my_exit_tokens)"]
        T3["Magic Prime (magic_prime)"]
    end

    subgraph "Action: my_save"
        S1["torch.save(state_dict)"]
        S2["trainer.save_checkpoint (DS Stage 3)"]
    end

    T1 --> S1
    T2 --> S1
    T3 --> S1
    
    T1 -.-> S2
    T2 -.-> S2
    T3 -.-> S2
```

1.  **Periodic**: Occurs at the end of an epoch if `current_epoch % args.epoch_save == 0` [RWKV-v4neo/src/trainer.py:175]().
2.  **Exit Tokens**: If `my_exit_tokens` is reached, the model saves `rwkv-final.pth` and immediately calls `exit(0)` [RWKV-v4neo/src/trainer.py:64-71]().
3.  **Magic Prime**: A specific step calculated to ensure the dataset has been traversed in a mathematically "shuffled" prime-based order [RWKV-v4neo/src/trainer.py:148-156]().

Sources: [RWKV-v4neo/src/trainer.py:7-23](), [RWKV-v4neo/src/trainer.py:174-188](), [RWKV-v7/train_temp/src/trainer.py:111-118]()

## 6. Advanced Scheduling Features

### 6.1 Learning Rate Warmup
Warmup is implemented as a linear multiplier during the initial `w_step` steps:
`lr = lr * (0.2 + 0.8 * trainer.global_step / w_step)` [RWKV-v4neo/src/trainer.py:73](). In v5/v7 implementations, the base multiplier is adjusted to `0.01` for a steeper curve [RWKV-v5/src/trainer.py:80]().

### 6.2 Cosine Decay and Exit Tokens
When `my_exit_tokens` is set, the system ignores the standard epoch-based decay and uses a cosine schedule relative to the total tokens processed:
`lr_mult = (0.5 + lr_final_factor / 2) + (0.5 - lr_final_factor / 2) * math.cos(math.pi * progress)` [RWKV-v4neo/src/trainer.py:59]().

Sources: [RWKV-v4neo/src/trainer.py:36-73](), [RWKV-v5/src/trainer.py:60-80](), [RWKV-v7/train_temp/src/trainer.py:26-46]()

---

# Page: Weight Initialization

# Weight Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4/src/model.py](RWKV-v4/src/model.py)
- [RWKV-v4/src/model_run.py](RWKV-v4/src/model_run.py)
- [RWKV-v4/train.py](RWKV-v4/train.py)
- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



## Purpose and Scope

This page documents RWKV's sophisticated weight initialization strategies, which are critical for model stability and performance. RWKV uses parameter-specific initialization patterns that differ significantly from standard neural network initialization approaches. The initialization strategy varies by RWKV version and parameter type, with careful consideration given to layer depth, parameter role, and training dynamics.

For information about training configuration and hyperparameters, see [Training Configuration](). For information about callbacks and monitoring during training, see [Callbacks and Monitoring]().

## Overview of RWKV Initialization Philosophy

RWKV initialization is designed to:
- Ensure stable training from the start (spike-free).
- Enable proper gradient flow through deep networks.
- Support both parallel (GPT-mode) and sequential (RNN-mode) computation.
- Allow different learning rates and weight decay for different parameter types.
- Initialize time-mixing parameters based on layer depth for optimal information flow.

RWKV-7 introduces the most refined initialization scheme to date, where initialization, weight decay, and learning rate multipliers are tightly coupled for each parameter [RWKV-v7/train_temp/src/model.py:43-82]().

## RWKV-7 Weight Initialization

### Parameter Configuration Table

RWKV-7 uses a comprehensive parameter-specific initialization scheme. The following table summarizes the strategy used in recent `x070` training configurations [RWKV-v7/train_temp/demo-training-run.sh:14-62]().

| Parameter Name | Shape | Weight Decay | Learning Rate | Initialization Strategy |
|----------------|-------|--------------|---------------|-------------------------|
| `emb.weight` | `[V, D]` | Yes | 1x | SmallInitEmb (1e-4) |
| `blocks.*.ln1.weight` | `[D]` | No | 1x | 1.0 |
| `blocks.*.att.x_r/w/k/v/a/g` | `[1, 1, D]` | No | 1x | Layer-depth dependent |
| `blocks.*.att.w0` | `[1, 1, D]` | No | **2x** | Fancy logic |
| `blocks.*.att.w1` | `[D, 96]` | No | 1x | Zero |
| `blocks.*.att.output.weight` | `[D, D]` | Yes | 1x | Zero |
| `blocks.*.ffn.value.weight` | `[D, 4D]` | Yes | 1x | Zero |
| `head.weight` | `[V, D]` | Yes | 1x | Orthogonal (gain based on V/D) |

Sources: [RWKV-v7/train_temp/demo-training-run.sh:38-44](), [RWKV-v7/train_temp/train.py:103-133]()

### Code-to-Logic Mapping

The following diagram bridges the Natural Language concepts of initialization to the specific Code Entities in the training pipeline.

```mermaid
graph TB
    subgraph "Natural Language Space"
        SmallInit["SmallInitEmb Strategy"]
        ResidualIdentity["Residual Identity Strategy"]
        DecayDynamics["Time Decay Dynamics"]
    end

    subgraph "Code Entity Space (RWKV-v7/train_temp/src/model.py)"
        EmbWeight["emb.weight"]
        AttOut["blocks.N.att.output.weight"]
        FFNVal["blocks.N.ffn.value.weight"]
        W0Param["blocks.N.att.w0"]
    end

    SmallInit -- "Initializes" --> EmbWeight
    ResidualIdentity -- "Sets to 0.0" --> AttOut
    ResidualIdentity -- "Sets to 0.0" --> FFNVal
    DecayDynamics -- "Sets 2.0x LR" --> W0Param

    style SmallInit stroke-dasharray: 5 5
    style ResidualIdentity stroke-dasharray: 5 5
    style DecayDynamics stroke-dasharray: 5 5
```
Sources: [RWKV-v7/train_temp/src/model.py:118-175](), [RWKV-v7/train_temp/train.py:39-48]()

## RWKV-4/5/6 Initialization (Legacy)

### The `RWKV_Init` Function

RWKV-4 and v4neo use a unified initialization function `RWKV_Init` that applies "fancy initialization" to all linear and embedding layers [RWKV-v4/src/model.py:107]().

```mermaid
graph TB
    subgraph "RWKV_Init Implementation Logic"
        Start["RWKV_Init(model, args)"]
        IterModules["model.modules() Loop"]
        CheckLinear{"Is nn.Linear or<br/>nn.Embedding?"}
        
        CalcGain["Calculate Gain:<br/>sqrt(dim0/dim1)"]
        
        CheckRole{"Check Parameter Name"}
        TokenEmb["Token Embedding:<br/>scale = 1e-4"]
        FinalProj["Final Projection:<br/>scale = 0.5"]
        CustomScale["scale_init attribute:<br/>scale = m.scale_init"]
        
        Apply["nn.init.orthogonal_ or zeros_"]
        
        Start --> IterModules
        IterModules --> CheckLinear
        CheckLinear -->|Yes| CalcGain
        CalcGain --> CheckRole
        CheckRole -->|'emb'| TokenEmb
        CheckRole -->|'head'| FinalProj
        CheckRole -->|Custom| CustomScale
        TokenEmb --> Apply
        FinalProj --> Apply
        CustomScale --> Apply
    end
```
Sources: [RWKV-v4/src/model.py:107-162]()

### Implementation Details in v4neo

In `RWKV-v4neo/src/model.py`, the initialization logic is integrated directly into the `__init__` methods of the layers to handle complex time-mixing progressions [RWKV-v4neo/src/model.py:153-195]().

- **Time Decay**: Initialized with a spread across channels to capture different temporal scales [RWKV-v4neo/src/model.py:177-180]().
- **Time Mix**: Initialized using a power-law progression based on layer depth: `layer_id / (args.n_layer - 1)` [RWKV-v4neo/src/model.py:154-165]().

## Layer-Depth-Dependent Initialization

### Time-Mix Parameters

RWKV uses "fancy initialization" for time-mixing parameters that depends on layer depth. This ensures proper gradient flow through deep networks [RWKV-v4/src/model.py:173-175]().

| Variable | Code Implementation | Purpose |
| :--- | :--- | :--- |
| `ratio_0_to_1` | `layer_id / (config.n_layer - 1)` | Progression from 0 to 1 across layers |
| `ratio_1_to_almost0` | `1.0 - (layer_id / config.n_layer)` | Progression from 1 to near 0 across layers |
| `decay_speed` | `-5 + 8 * (h / (attn_sz-1)) ** (0.7 + 1.3 * ratio_0_to_1)` | Temporal decay rates [RWKV-v4/src/model.py:178-180]() |

Sources: [RWKV-v4/src/model.py:173-185](), [RWKV-v4neo/src/model.py:153-165]()

## SmallInitEmb: The Critical Embedding Trick

The `SmallInitEmb` trick initializes embeddings with very small values, typically `1e-4`. This is critical for RWKV's stability when using Pre-LayerNorm architecture [RWKV-v4/src/model.py:136-137]().

```mermaid
graph LR
    subgraph "SmallInitEmb Data Flow"
        Tokens["Input Tokens"]
        Emb["nn.Embedding<br/>(scale=1e-4)"]
        LN0["LayerNorm (blocks.0.ln0)"]
        Blocks["RWKV Blocks"]
        
        Tokens --> Emb
        Emb -->|Small Signal| LN0
        LN0 -->|Normalized Signal| Blocks
    end
```
Sources: [RWKV-v4/src/model.py:134-139](), [RWKV-v4/src/model.py:152-161]()

## Zero Initialization Strategy

RWKV strategically initializes certain parameters to zero to ensure that the residual path acts as an identity function at the start of training [RWKV-v4/src/model.py:155-157]().

- **Attention Output**: `blocks.*.att.output.weight` is often initialized to zero [RWKV-v4/src/model.py:157]().
- **FFN Value**: `blocks.*.ffn.value.weight` is initialized to zero [RWKV-v4/src/model.py:157]().
- **Low-rank Adapters**: In newer versions like v7, secondary projection matrices (e.g., `w1`, `a1`) start at zero [RWKV-v7/train_temp/src/model.py:118-130]().

Sources: [RWKV-v4/src/model.py:153-157](), [RWKV-v7/train_temp/src/model.py:118-130]()

## Best Practices for Training

When initializing a new RWKV model for training:

1. **Reference Implementation**: Always use the version-specific `train.py` which contains the correct initialization calls (e.g., `RWKV_Init` for v4) [RWKV-v4/train.py:158-160]().
2. **Single GPU Init**: Initialize the model on a single GPU first to save an `init.pth` checkpoint before starting multi-node distributed training [RWKV-v7/train_temp/demo-training-prepare.sh:1-36]().
3. **Magic Prime**: Ensure the `magic_prime` is correctly calculated based on the dataset size and context length to ensure proper data shuffling during the first epoch after initialization [RWKV-v7/train_temp/demo-training-run.sh:48-58]().

Sources: [RWKV-v7/train_temp/demo-training-prepare.sh:27-36](), [RWKV-v7/train_temp/train.py:111-133]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)

</details>



This document provides an overview of inference capabilities in RWKV models, covering the core concepts, execution modes, and performance optimizations that enable text generation. For version-specific inference details, see [RWKV-v7 Inference](#5.1), [RWKV-v5 Inference](#5.2), or [RWKV-v4neo Inference](#5.3). For detailed information about inference modes, tokenization, and sampling, see [RNN Mode vs GPT Mode](#5.4), [Tokenization](#5.5), and [Sampling Strategies](#5.6).

## Overview

RWKV models support multiple inference modes optimized for different use cases:

- **GPT Mode**: Parallel processing of entire sequences, efficient for prompt prefilling [RWKV-v7/rwkv_v7_demo.py:17-19]().
- **RNN Mode**: Sequential token-by-token generation with constant memory, efficient for autoregressive generation [RWKV-v7/README.md:9]().
- **Hybrid Mode**: Combines GPT mode for initial prompt processing with RNN mode for generation [RWKV-v7/README.md:11]().

All inference modes share common components including tokenization via `RWKV_TOKENIZER` [RWKV-v7/rwkv_v7_demo.py:53-57](), state management for recurrent processing [RWKV-v4neo/src/model_run.py:119-120](), and sampling strategies for token selection [RWKV-v4neo/src/utils.py:49-51]().

Sources: [RWKV-v7/README.md:1-12](), [RWKV-v7/rwkv_v7_demo.py:17-19](), [RWKV-v4neo/src/model_run.py:119-120](), [RWKV-v4neo/src/utils.py:49-51]()

## Inference Modes

```mermaid
graph TB
    subgraph "GPT Mode"
        GPT_Input["Prompt Tokens<br/>[B, T]"]
        GPT_Process["Parallel Processing<br/>RWKV7_OP in rwkv_v7_demo.py"]
        GPT_Output["Logits [B, T, vocab_size]"]
        GPT_Input --> GPT_Process
        GPT_Process --> GPT_Output
    end
    
    subgraph "RNN Mode"
        RNN_State["State<br/>List of Tensors"]
        RNN_Token["Single Token"]
        RNN_Process["RWKV_RNN.forward in model_run.py"]
        RNN_Output["Logits + Updated State"]
        RNN_State --> RNN_Process
        RNN_Token --> RNN_Process
        RNN_Process --> RNN_Output
        RNN_Output -.-> RNN_State
    end
    
    subgraph "Hybrid Mode"
        Hybrid_Prompt["Prompt Tokens"]
        Hybrid_GPT["GPT Mode Prefill<br/>forward(preprocess_only=True)"]
        Hybrid_State["Final State"]
        Hybrid_RNN["RNN Mode Generation<br/>forward(x, state)"]
        Hybrid_Tokens["Generated Tokens"]
        Hybrid_Prompt --> Hybrid_GPT
        Hybrid_GPT --> Hybrid_State
        Hybrid_State --> Hybrid_RNN
        Hybrid_RNN --> Hybrid_Tokens
    end
```

**GPT Mode** processes entire sequences in parallel. In `rwkv_v7_demo.py`, the `RWKV7_OP` handles sequence processing, utilizing either the custom CUDA kernel or a JIT-scripted loop for non-CUDA environments [RWKV-v7/rwkv_v7_demo.py:135-191]().

**RNN Mode** processes tokens sequentially. The `RWKV_RNN` class in `RWKV-v4neo/src/model_run.py` maintains a recurrent state [RWKV-v4neo/src/model_run.py:35-44](). Each call to `forward` updates the state based on the current token, achieving O(1) time complexity per token relative to context length [RWKV-v4neo/run.py:202-206]().

**Hybrid Mode** is used in `RWKV-v4neo/run.py` to handle long prompts. It first iterates through the prompt tokens with `preprocess_only=True` to build the `init_state` [RWKV-v4neo/run.py:187-192](), then switches to full generation for subsequent tokens [RWKV-v4neo/run.py:206]().

Sources: [RWKV-v7/rwkv_v7_demo.py:135-191](), [RWKV-v4neo/src/model_run.py:35-44](), [RWKV-v4neo/run.py:187-206]()

## Inference Pipeline

**Inference Pipeline: From Text to Generated Output**

```mermaid
graph LR
    Text["Input Text"]
    Tokenizer["RWKV_TOKENIZER in rwkv_v7_demo.py"]
    Tokens["Token IDs"]
    Model["RWKV_RNN in model_run.py"]
    Logits["Logits"]
    Sampler["sample_logits in utils.py"]
    NextToken["Next Token ID"]
    Decoder["tokenizer.decode"]
    Output["Generated Text"]
    
    Text --> Tokenizer
    Tokenizer --> Tokens
    Tokens --> Model
    Model --> Logits
    Logits --> Sampler
    Sampler --> NextToken
    NextToken --> Decoder
    Decoder --> Output
    NextToken -.->|"Autoregressive Loop"| Model
```

The inference pipeline consists of several stages:

1. **Tokenization**: `RWKV_TOKENIZER.encode()` converts input text to token IDs [RWKV-v7/rwkv_v7_demo.py:112-113](). It uses precomputed tables like `self.table` for fast matching [RWKV-v7/rwkv_v7_demo.py:74-77]().
2. **Model Forward Pass**: Token IDs are processed through `RWKV_RNN.forward` to produce logits and update the recurrent `state` [RWKV-v4neo/src/model_run.py:35-112]().
3. **Sampling**: `sample_logits()` selects the next token using `temperature`, `top_p`, and `top_k` [RWKV-v4neo/src/utils.py:49-82]().
4. **Decoding**: `RWKV_TOKENIZER.decode()` converts token IDs back to UTF-8 text [RWKV-v7/rwkv_v7_demo.py:115-116]().

Sources: [RWKV-v7/rwkv_v7_demo.py:53-128](), [RWKV-v4neo/src/model_run.py:35-112](), [RWKV-v4neo/src/utils.py:49-82]()

## State Management

**RWKV State Structure (per layer)**

```mermaid
graph TB
    subgraph "State Components per Layer in RWKV-v4neo"
        FFN_XX["state[5*i+0]: ffn_xx"]
        ATT_XX["state[5*i+1]: att_xx"]
        ATT_AA["state[5*i+2]: att_aa"]
        ATT_BB["state[5*i+3]: att_bb"]
        ATT_PP["state[5*i+4]: att_pp"]
    end
    
    subgraph "State Update Logic"
        FF["FF method in model_run.py"]
        SA["SA method in model_run.py"]
        FFN_XX -.-> FF
        ATT_XX -.-> SA
        ATT_AA -.-> SA
        ATT_BB -.-> SA
        ATT_PP -.-> SA
    end
```

State management is critical for RNN-mode inference. In `RWKV-v4neo`, the state is structured as a list of tensors where each layer `i` manages 5 components [RWKV-v4neo/src/model_run.py:119-120]():

- **`ffn_xx`**: Time-mixing input for Channel-Mixing [RWKV-v4neo/src/model_run.py:124-134]().
- **`att_xx`**: Time-mixing input for Time-Mixing [RWKV-v4neo/src/model_run.py:145-158]().
- **`att_aa`, `att_bb`, `att_pp`**: Recurrent accumulation buffers for the WKV operation [RWKV-v4neo/src/model_run.py:170-185]().

Sources: [RWKV-v4neo/src/model_run.py:119-185]()

## CUDA Acceleration

**WKV CUDA Kernel Integration**

```mermaid
graph TB
    subgraph "Python Layer"
        Model["RWKV7_OP in rwkv_v7_demo.py"]
        WKV7_Func["WKV_7.apply"]
        Model --> WKV7_Func
    end
    
    subgraph "Torch Extension"
        LoadExt["torch.utils.cpp_extension.load"]
        CppExt["cuda/wkv7_op.cpp"]
        CudaKernel["cuda/wkv7.cu"]
        LoadExt --> CppExt
        LoadExt --> CudaKernel
    end
    
    subgraph "CUDA Implementation"
        Forward["forward in wkv7_op.cpp"]
        CudaForward["cuda_forward in wkv7.cu"]
        KernelLaunch["kernel_forward kernel"]
        Forward --> CudaForward
        CudaForward --> KernelLaunch
    end
    
    WKV7_Func -.->|"Calls"| Forward
```

RWKV uses custom CUDA kernels for the core WKV operation to achieve high performance. In RWKV-v7, this is loaded dynamically using `torch.utils.cpp_extension.load` [RWKV-v7/rwkv_v7_demo.py:137-140](). The C++ binding in `wkv7_op.cpp` [RWKV-v7/cuda/wkv7_op.cpp:9-11]() calls the `cuda_forward` function defined in `wkv7.cu` [RWKV-v7/cuda/wkv7.cu:51-55](), which launches the `kernel_forward` GPU kernel [RWKV-v7/cuda/wkv7.cu:9-49]().

Sources: [RWKV-v7/rwkv_v7_demo.py:135-166](), [RWKV-v7/cuda/wkv7_op.cpp:1-16](), [RWKV-v7/cuda/wkv7.cu:1-56]()

## Tokenizer Implementation

The `RWKV_TOKENIZER` class implements a custom BPE-style tokenizer [RWKV-v7/rwkv_v7_demo.py:53](). It supports:
- **Encoding**: Converts strings to bytes and then to token IDs using a greedy longest-match strategy [RWKV-v7/rwkv_v7_demo.py:88-113]().
- **Decoding**: Converts token IDs back to bytes and then to a UTF-8 string [RWKV-v7/rwkv_v7_demo.py:109-116]().
- **Vocabulary**: Loads from a specific file like `rwkv_vocab_v20230424.txt` [RWKV-v7/rwkv_v7_demo.py:129]().

In `RWKV-v4neo`, the tokenizer also supports a "char mode" for character-level models and can wrap `transformers` tokenizers for the Pile dataset [RWKV-v4neo/src/utils.py:16-37]().

Sources: [RWKV-v7/rwkv_v7_demo.py:53-129](), [RWKV-v4neo/src/utils.py:16-47]()

## Sampling Strategies

The `sample_logits` function in `RWKV-v4neo/src/utils.py` controls how the model chooses the next token [RWKV-v4neo/src/utils.py:49]():
- **Temperature**: Scales the logits before softmax to control randomness [RWKV-v4neo/src/utils.py:70-80]().
- **Top-p (Nucleus)**: Filters tokens based on cumulative probability [RWKV-v4neo/src/utils.py:65-78]().
- **Device Support**: Includes specific implementations for both CPU and GPU (CUDA) sampling [RWKV-v4neo/src/utils.py:63-82]().

Sources: [RWKV-v4neo/src/utils.py:49-82]()

## Model Evaluation

RWKV-LM includes scripts for verifying model consistency and evaluating performance. `RWKV-v4neo/verify.py` compares the outputs of the training model (`RWKV`) against the inference model (`RWKV_RNN`) to ensure mathematical parity [RWKV-v4neo/verify.py:43-105](). Benchmarking datasets like LAMBADA are used to measure the model's linguistic prediction accuracy [RWKV-v7/misc/lambada_test.jsonl:1-22]().

Sources: [RWKV-v4neo/verify.py:43-105](), [RWKV-v7/misc/lambada_test.jsonl:1-22]()

---

# Page: RWKV-v7 Inference

# RWKV-v7 Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/rwkv_v7_demo_fast.py](RWKV-v7/rwkv_v7_demo_fast.py)
- [RWKV-v7/rwkv_v7_demo_rnn.py](RWKV-v7/rwkv_v7_demo_rnn.py)
- [RWKV-v7/rwkv_v7_numpy.py](RWKV-v7/rwkv_v7_numpy.py)
- [RWKV-v7/rwkv_v7a_demo.py](RWKV-v7/rwkv_v7a_demo.py)
- [RWKV-v7/rwkv_v7b_demo.py](RWKV-v7/rwkv_v7b_demo.py)
- [RWKV-v7/rwkv_vocab_v20230424.txt](RWKV-v7/rwkv_vocab_v20230424.txt)

</details>



This document describes inference procedures for RWKV-v7 "Goose" (x070 architecture) models. It covers the multiple inference modes, model architecture components, CUDA kernel integration, tokenization, and text generation pipelines. For training RWKV-v7 models, see [4.1](). For general RWKV architecture concepts, see [2]().

## Inference Modes Overview

RWKV-v7 supports several inference modes with different performance characteristics and use cases. The latest release (rc4a) includes optimized variants for standard and reasoning models.

| Mode | Script | Processing | Speed | Use Case |
|------|--------|------------|-------|----------|
| GPT Mode | `rwkv_v7_demo.py` | Parallel sequence processing | Slower for generation | Single prompt inference, evaluation |
| RNN Mode | `rwkv_v7_demo_rnn.py` | Sequential token-by-token | Very slow for prefill | Legacy compatibility |
| Fast Mode | `rwkv_v7_demo_fast.py` | Hybrid: GPT prefill → RNN generation | Fastest overall | Production inference |
| reasoning-a | `rwkv_v7a_demo.py` | Hybrid + DeepEmbed residual | Fast | Models with reasoning features |
| reasoning-b | `rwkv_v7b_demo.py` | Hybrid + KV cache prefetch | Fast | Advanced reasoning models |

**GPT Mode** processes entire sequences in parallel, computing all timesteps simultaneously. This is efficient for computing logits over a sequence but slower for autoregressive generation as it recomputes the full sequence for every new token. [RWKV-v7/rwkv_v7_demo.py:17-19]()

**RNN Mode** processes tokens sequentially one at a time, maintaining a recurrent state. This is inefficient for prefilling long prompts but demonstrates the RNN-like properties of RWKV and is O(1) in memory per token. [RWKV-v7/rwkv_v7_demo_rnn.py:25-27]()

**Fast Mode** combines both approaches: uses GPT-mode parallel processing for prompt prefill, then switches to RNN-mode for token-by-token generation. This provides optimal performance for typical inference workflows. [RWKV-v7/rwkv_v7_demo_fast.py:5-7]()

Sources: [RWKV-v7/README.md:5-12](), [RWKV-v7/rwkv_v7_demo.py:17-19](), [RWKV-v7/rwkv_v7_demo_rnn.py:25-27](), [RWKV-v7/rwkv_v7_demo_fast.py:5-7]()

## GPT Mode Inference

GPT mode processes entire sequences in parallel, computing all position outputs simultaneously. This mode is implemented in `RWKV-v7/rwkv_v7_demo.py`.

### Model Architecture

**Model Architecture - GPT Mode**

```mermaid
graph TB
    Input["idx tokens<br/>[B, T]"]
    Emb["z['emb.weight']<br/>Embedding Layer"]
    EmbOut["x [B, T, C]"]
    
    Input --> Emb
    Emb --> EmbOut
    
    VFirst["v_first<br/>torch.empty_like(x)"]
    EmbOut --> VFirst
    
    subgraph "Model Blocks (n_layer iterations)"
        Block0["blocks.0"]
        Block1["blocks.1"]
        BlockN["blocks.n_layer-1"]
        
        Block0 --> Block1
        Block1 -.-> BlockN
    end
    
    subgraph "Block Structure"
        LN0["blocks.0.ln0<br/>LayerNorm (block 0 only)"]
        LN1["blocks.i.ln1<br/>LayerNorm"]
        ATT["blocks.i.att<br/>RWKV_Tmix_x070"]
        LN2["blocks.i.ln2<br/>LayerNorm"]
        FFN["blocks.i.ffn<br/>RWKV_CMix_x070"]
        
        LN0 --> LN1
        LN1 --> ATT
        ATT -.->|"residual"| LN2
        LN2 --> FFN
        FFN -.->|"residual"| LN1
    end
    
    EmbOut --> Block0
    VFirst -.->|"pass through blocks"| Block0
    
    BlockN --> LNOut["ln_out<br/>LayerNorm"]
    LNOut --> Head["head.weight<br/>Linear(n_embd, vocab_size)"]
    Head --> Output["logits [B, T, vocab_size]"]
```

Sources: [RWKV-v7/rwkv_v7_demo.py:349-372](), [RWKV-v7/rwkv_v7_demo_rnn.py:85-108]()

The `RWKV` class (or `RWKV_RNN` in sequential scripts) manages the layer stack. Key components:

- **Embedding**: `z['emb.weight']` converts token indices to embeddings. In v7, the first layer norm `ln0` is fused into the embedding weight at load time. [RWKV-v7/rwkv_v7_demo_rnn.py:73-73]()
- **Blocks**: Sequential processing of `n_layer` blocks. [RWKV-v7/rwkv_v7_demo.py:365-370]()
- **Output**: `ln_out` LayerNorm followed by `head.weight` projection to vocabulary. [RWKV-v7/rwkv_v7_demo.py:372-372]()

### Time-Mixing Layer (RWKV_Tmix_x070)

The `RWKV_Tmix_x070` class implements the v7 "Goose" time-mixing mechanism.

**Time-Mixing Architecture**

```mermaid
graph TB
    X["Input x [B, T, C]"]
    VF["v_first (from layer 0)"]
    
    TS["time_shift<br/>nn.ZeroPad2d((0,0,1,-1))"]
    X --> TS
    TS --> XX["xx = time_shift(x) - x"]
    
    subgraph "Token Mixing Parameters"
        XX --> XR["xr = x + xx * x_r"]
        XX --> XW["xw = x + xx * x_w"]
        XX --> XK["xk = x + xx * x_k"]
        XX --> XV["xv = x + xx * x_v"]
        XX --> XA["xa = x + xx * x_a"]
        XX --> XG["xg = x + xx * x_g"]
    end
    
    subgraph "Projections"
        XR --> R["r = receptance(xr)"]
        XW --> W["w = -softplus(-(w0 + tanh(xw @ w1) @ w2)) - 0.5"]
        XK --> K["k = key(xk)"]
        XV --> V["v = value(xv)"]
        XA --> A["a = sigmoid(a0 + (xa @ a1) @ a2)"]
        XG --> G["g = sigmoid(xg @ g1) @ g2"]
    end
    
    subgraph "WKV Computation"
        K --> KK["kk = normalize(k * k_k)"]
        K --> K2["k = k * (1 + (a-1) * k_a)"]
        V --> VRes["v + value_residual (if layer_id > 0)"]
        
        R --> WKV["RWKV7_OP(r, w, k, v, -kk, kk*a)"]
        W --> WKV
        K2 --> WKV
        VRes --> WKV
    end
    
    WKV --> LNX["ln_x<br/>GroupNorm(H, C)"]
    LNX --> OUT1["x"]
    
    subgraph "Value Residual"
        R --> RES["(r * k * r_k).sum() * v"]
        RES --> ADD["x + residual"]
    end
    
    OUT1 --> ADD
    ADD --> GATE["x * g"]
    GATE --> FINAL["output(x * g)"]
```

Sources: [RWKV-v7/rwkv_v7_demo.py:209-289](), [RWKV-v7/rwkv_v7_demo_rnn.py:112-150]()

Key features of v7 Time-Mixing:
- **Learnable Interpolation**: Components (r, w, k, v, a, g) interpolate between current and shifted tokens via learnable parameters (`x_r`, `x_w`, etc.). [RWKV-v7/rwkv_v7_demo.py:255-260]()
- **LoRA-based Projections**: Decay `w`, AAA parameter `a`, and gate `g` use low-rank decompositions (w1/w2, a1/a2, g1/g2). [RWKV-v7/rwkv_v7_demo.py:263-268]()
- **WKV7 Operation**: Computes weighted key-value attention with advanced cross-head features. [RWKV-v7/rwkv_v7_demo.py:280-280]()
- **GroupNorm**: Applies group normalization `ln_x` with `H` groups (one per head). [RWKV-v7/rwkv_v7_demo.py:282-282]()
- **Value Residual**: Adds `(r * k * r_k).sum() * v` as a residual connection. [RWKV-v7/rwkv_v7_demo.py:283-283]()

### Channel-Mixing Layer (RWKV_CMix_x070)

The `RWKV_CMix_x070` class is a feed-forward network with token-shifting. [RWKV-v7/rwkv_v7_demo.py:295-314]()

**Channel-Mixing Architecture**

```mermaid
graph LR
    X["Input x [B, T, C]"]
    TS["time_shift"]
    XX["xx = time_shift(x) - x"]
    K["k = x + xx * x_k"]
    KEY["key.weight<br/>Linear(n_embd, dim_ffn)"]
    ACT["ReLU²<br/>(squared)"]
    VAL["value.weight<br/>Linear(dim_ffn, n_embd)"]
    OUT["Output"]
    
    X --> TS
    TS --> XX
    X --> K
    XX --> K
    K --> KEY
    KEY --> ACT
    ACT --> VAL
    VAL --> OUT
```

Sources: [RWKV-v7/rwkv_v7_demo.py:295-314](), [RWKV-v7/rwkv_v7_demo_rnn.py:158-166]()

### WKV7 CUDA Kernel

The RWKV7 operation is accelerated by a custom CUDA kernel defined in `RWKV-v7/cuda/wkv7.cu`.

**CUDA Kernel Integration**

```mermaid
graph TB
    subgraph "Python Layer"
        PY_CALL["RWKV7_OP(r, w, k, v, a, b)"]
        PY_CLASS["WKV_7.forward()"]
    end
    
    subgraph "PyTorch C++ Extension"
        LOAD["torch.utils.cpp_extension.load<br/>name='wkv7'<br/>sources=['wkv7_op.cpp', 'wkv7.cu']"]
        TORCH_LIB["TORCH_LIBRARY(wkv7, m)"]
        CPP_FWD["forward() in wkv7_op.cpp"]
    end
    
    subgraph "CUDA Kernel"
        CUDA_FWD["cuda_forward()"]
        KERNEL["kernel_forward<<<dim3(B*H), dim3(N)>>>"]
        
        subgraph "Kernel Computation (per head)"
            STATE["float state[N]"]
            LOOP["for t in 0..T"]
            COMPUTE["s = s * w + k * v + (a@state) * b"]
            OUTPUT["y = s @ r"]
        end
    end
    
    PY_CALL --> PY_CLASS
    PY_CLASS --> LOAD
    LOAD --> TORCH_LIB
    TORCH_LIB --> CPP_FWD
    CPP_FWD --> CUDA_FWD
    CUDA_FWD --> KERNEL
    KERNEL --> LOOP
    LOOP --> COMPUTE
    COMPUTE --> OUTPUT
```

Sources: [RWKV-v7/rwkv_v7_demo.py:135-166](), [RWKV-v7/cuda/wkv7_op.cpp:1-15](), [RWKV-v7/cuda/wkv7.cu:9-49]()

The kernel maintains a hidden state of size `HEAD_SIZE` (default 64) per head. The update rule incorporates the new `a` and `b` vectors for advanced attention dynamics. [RWKV-v7/cuda/wkv7.cu:44-44]()

## RNN Mode Inference

RNN mode processes tokens sequentially, maintaining a recurrent state. This is implemented in `RWKV-v7/rwkv_v7_demo_rnn.py`.

### State Management

The state for RNN mode is a list with `n_layer * 3` tensors. [RWKV-v7/rwkv_v7_demo_rnn.py:284-288]()

**RNN State Structure**

| Index | Name | Shape | Description |
|-------|------|-------|-------------|
| `i*3+0` | `att_x_prev` | `[n_embd]` | Previous embedding for time-mixing shift |
| `i*3+1` | `att_state` | `[H, N, N]` | Recurrent WKV matrix state (float32) |
| `i*3+2` | `ffn_x_prev` | `[n_embd]` | Previous embedding for channel-mixing shift |

Sources: [RWKV-v7/rwkv_v7_demo_rnn.py:92-102](), [RWKV-v7/rwkv_v7_demo_rnn.py:284-288]()

### Time-Mixing (RNN Mode)

In RNN mode, the `time_mixing` function performs a matrix-vector update rather than parallel sequence operations. [RWKV-v7/rwkv_v7_demo_rnn.py:112-150]()

```python
# WKV state update in RNN mode
vk = v.view(H,N,1) @ k.view(H,1,N)
ab = (-kk).view(H,N,1) @ (kk*a).view(H,1,N)
state = state * w.view(H,1,N) + state @ ab.float() + vk.float()
out = state.to(dtype=x.dtype) @ r.view(H,N,1)
```

Sources: [RWKV-v7/rwkv_v7_demo_rnn.py:143-146]()

## Fast Mode Inference (Hybrid)

Fast mode (`RWKV-v7/rwkv_v7_demo_fast.py`) uses the `wkv7s` kernel optimized for sequence prefilling while maintaining a state for subsequent RNN generation.

### RWKV_x070 Fast Forward

The `forward()` method in fast mode routes between `forward_seq` (parallel prefill) and `forward_one` (recurrent generation). [RWKV-v7/rwkv_v7_demo_fast.py:114-120]()

**Fast Mode Workflow**

```mermaid
graph TB
    PROMPT["User Prompt"]
    TOK["tokenizer.encode(prompt)"]
    
    TOK --> SEQ["forward_seq(tokens, None)<br/>Parallel Prefill"]
    
    SEQ --> OUT0["Initial logits"]
    SEQ --> STATE0["Prefilled state"]
    
    subgraph "Generation Loop"
        SAMPLE["sample_logits(out, temp, top_p)"]
        ONE["forward_one(token, state)<br/>Recurrent Generation"]
        
        OUT0 --> SAMPLE
        SAMPLE --> ONE
        STATE0 --> ONE
        ONE --> OUT1["Next logits"]
        ONE --> STATE1["Updated state"]
        OUT1 -.->|"loop"| SAMPLE
        STATE1 -.->|"loop"| ONE
    end
    
    ONE --> TOKENS["Generated tokens"]
    TOKENS --> DEC["tokenizer.decode(tokens)"]
```

Sources: [RWKV-v7/rwkv_v7_demo_fast.py:106-183](), [RWKV-v7/rwkv_v7_demo_fast.py:382-428]()

### Reasoning Variants (v7a / v7b)

RWKV-v7 includes specialized versions for reasoning:
- **v7a**: Merges embedding residuals into the FFN state for better reasoning depth. [RWKV-v7/rwkv_v7a_demo.py:105-106]()
- **v7b**: Includes a dedicated KV cache and token-shift cache for "DeepEmbed" (DEA) logic. [RWKV-v7/rwkv_v7b_demo.py:116-125]()

Sources: [RWKV-v7/rwkv_v7a_demo.py:105-106](), [RWKV-v7/rwkv_v7b_demo.py:116-125]()

## Tokenization

The `RWKV_TOKENIZER` class implements a greedy longest-match BPE tokenizer using the `rwkv_vocab_v20230424.txt` vocabulary. [RWKV-v7/rwkv_v7_demo.py:53-129]()

### Tokenizer Data Structures

- `self.idx2token`: Maps integer IDs to byte sequences. [RWKV-v7/rwkv_v7_demo.py:68-68]()
- `self.token2idx`: Maps byte sequences to integer IDs. [RWKV-v7/rwkv_v7_demo.py:72-72]()
- `self.table`: A 2D lookup table `[first_byte][second_byte]` containing lists of potential tokens, sorted by length in reverse to match longer tokens first. [RWKV-v7/rwkv_v7_demo.py:75-87]()

Sources: [RWKV-v7/rwkv_v7_demo.py:53-87]()

## Sampling and Evaluation

### Sampling Strategy

The `sample_logits` function provides `top_k`, `top_p` (nucleus), and `temperature` controls. [RWKV-v7/rwkv_v7_demo_rnn.py:170-193]()

1. **Top-K**: Zeros out all but the top $k$ probabilities. [RWKV-v7/rwkv_v7_demo_rnn.py:175-176]()
2. **Top-P**: Zeros out tokens outside the smallest set whose cumulative probability exceeds $p$. [RWKV-v7/rwkv_v7_demo_rnn.py:178-183]()
3. **Temperature**: Scales the distribution before multinomial sampling. [RWKV-v7/rwkv_v7_demo_rnn.py:190-191]()

### LAMBADA Test

Models are evaluated using the LAMBADA benchmark (`RWKV-v7/misc/lambada_test.jsonl`), measuring the accuracy and perplexity of predicting the final word in a passage. [RWKV-v7/rwkv_v7_demo.py:410-436]()

Sources: [RWKV-v7/rwkv_v7_demo_rnn.py:170-193](), [RWKV-v7/rwkv_v7_demo.py:410-436](), [RWKV-v7/misc/lambada_test.jsonl:1-22]()

---

# Page: RWKV-v5 Inference

# RWKV-v5 Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v5/cuda/wkv5_cuda.cu](RWKV-v5/cuda/wkv5_cuda.cu)
- [RWKV-v5/cuda/wkv5_op.cpp](RWKV-v5/cuda/wkv5_op.cpp)
- [RWKV-v5/rwkv_v6_demo.py](RWKV-v5/rwkv_v6_demo.py)
- [RWKV-v5/src/__init__.py](RWKV-v5/src/__init__.py)
- [RWKV-v5/src/binidx.py](RWKV-v5/src/binidx.py)
- [RWKV-v5/src/utils.py](RWKV-v5/src/utils.py)

</details>



## Purpose and Scope

This document covers inference procedures for RWKV-v5 models, including the x052, x060 (RWKV-6), and architectural variants like x060a/b. RWKV-v5 introduced multi-head attention support and enhanced CUDA kernels (WKV5/WKV6) compared to earlier versions. For RWKV-v7 inference, see [RWKV-v7 Inference](#5.1). For RWKV-v4neo inference, see [RWKV-v4neo Inference](#5.3). For detailed explanation of RNN vs GPT inference modes, see [RNN Mode vs GPT Mode](#5.4).

RWKV-v5 models support both sequential RNN-mode inference (O(1) memory per token) and parallel GPT-mode inference (O(T) for sequence length T). The architecture features dynamic time-mixing with LoRA-based parameter generation in v6, improved time-decay mechanisms, and GroupNorm for multi-head processing.

Sources: [RWKV-v5/rwkv_v6_demo.py:10-11](), [RWKV-v5/rwkv_v6_demo.py:43-48]()

## RWKV-v5 Architecture Variants

RWKV-v5 encompasses several major architectural variants. While the repository contains training-focused code, the inference logic is encapsulated in the `forward` methods of the model blocks.

### Variant Overview

| Variant | Description | CUDA Kernel | Key Features |
|---------|-------------|-------------|--------------|
| x052 | RWKV-v5 Multi-head | WKV5 | Multi-head support, static time-mixing parameters |
| x060 | RWKV-v6 Dynamic | WKV6 | LoRA-based dynamic time-mixing and decay |
| x060_state | State tuning | WKV6STATE | Trainable initial state for zero-overhead adaptation |

Sources: [RWKV-v5/rwkv_v6_demo.py:103-149](), [RWKV-v5/cuda/wkv5_op.cpp:1-22]()

### System Mapping: Natural Language to Code Entities

The following diagram bridges architectural concepts to their specific implementations in the `RWKV-v5` directory.

```mermaid
graph TB
    subgraph "Natural Language Space"
        TMix["Time-Mixing (Attention replacement)"]
        CMix["Channel-Mixing (FFN replacement)"]
        Decay["Time Decay (State persistence)"]
        Gate["Output Gating"]
    end

    subgraph "Code Entity Space (RWKV-v5)"
        TMix_Code["RWKV_TMix_x060<br/>(rwkv_v6_demo.py)"]
        CMix_Code["RWKV_CMix_x060<br/>(rwkv_v6_demo.py)"]
        WKV_Kernel["kernel_forward<br/>(wkv5_cuda.cu)"]
        LoRA_Decay["time_decay_w1 / w2<br/>(rwkv_v6_demo.py)"]
    end

    TMix -.-> TMix_Code
    CMix -.-> CMix_Code
    Decay -.-> LoRA_Decay
    Decay -.-> WKV_Kernel
    Gate -.-> TMix_Code
```

Sources: [RWKV-v5/rwkv_v6_demo.py:81-101](), [RWKV-v5/rwkv_v6_demo.py:103-149](), [RWKV-v5/cuda/wkv5_cuda.cu:7-62]()

## Architecture Details

### x060 (RWKV-6) Dynamic Mixing

The x060 variant (RWKV-6) adds dynamic parameter generation via LoRA, allowing the model to change its mixing and decay coefficients based on the input context.

**Dynamic Computation Flow:**
1. **Time Shift**: Compute the difference between current and previous token features [RWKV-v5/rwkv_v6_demo.py:108]().
2. **LoRA Projection**: Use `time_maa_w1` and `time_maa_w2` to generate dynamic offsets `mw, mk, mv, mr, mg` [RWKV-v5/rwkv_v6_demo.py:111-114]().
3. **Dynamic Decay**: The decay `w` is calculated using a static `time_decay` plus a LoRA-generated dynamic component `ww` [RWKV-v5/rwkv_v6_demo.py:128-129]().

### WKV Operator (The Core)

The WKV operator is the linear attention mechanism. In v5/v6, the embedding dimension `C` is split into multiple heads (typically `head_sz = 64`) [RWKV-v5/rwkv_v6_demo.py:152]().

For each head:
1. Compute the outer product of `k` and `v` to form a matrix `A` [RWKV-v5/rwkv_v6_demo.py:154]().
2. Accumulate `A` into state `S`, decaying over time by `w` [RWKV-v5/rwkv_v6_demo.py:156-158]().
3. Multiply `r` (receptance) with state `S` to produce the output [RWKV-v5/rwkv_v6_demo.py:160]().

Sources: [RWKV-v5/rwkv_v6_demo.py:103-162]()

## CUDA Kernel Infrastructure

RWKV-v5/v6 inference relies on custom CUDA kernels for efficient WKV computation. The `wkv5` and `wkv6` kernels are optimized for `BFloat16` precision [RWKV-v5/cuda/wkv5_op.cpp:3]().

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Python (rwkv_v6_demo.py)"
        Input["Input idx"]
        Embed["self.emb(idx)"]
        Jit1["jit_func(x)<br/>Compute r, k, v, g, w"]
    end

    subgraph "C++ / CUDA (wkv5_cuda.cu)"
        Forward["cuda_forward"]
        Kernel["kernel_forward<br/>(Parallel WKV)"]
    end

    subgraph "State Update Logic"
        State["float state[_N_]"]
        Update["s = s * w + k * v"]
    end

    Input --> Embed
    Embed --> Jit1
    Jit1 -- "r, k, v, w, u" --> Forward
    Forward --> Kernel
    Kernel --> State
    State --> Update
    Update --> Kernel
    Kernel -- "y (output)" --> Jit1
```

Sources: [RWKV-v5/rwkv_v6_demo.py:53-61](), [RWKV-v5/rwkv_v6_demo.py:145-146](), [RWKV-v5/cuda/wkv5_cuda.cu:7-62]()

### Kernel Implementation (WKV5)

The `kernel_forward` in `wkv5_cuda.cu` processes the sequence. It uses shared memory for `r, k, u, w` to minimize global memory access [RWKV-v5/cuda/wkv5_cuda.cu:17](). The core computation is unrolled for performance, processing 4 elements at a time using `float4` [RWKV-v5/cuda/wkv5_cuda.cu:36-59]().

Sources: [RWKV-v5/cuda/wkv5_cuda.cu:7-62]()

## Inference Modes

### GPT Mode (Parallel)
GPT mode is used for prefilling and training. It processes the entire sequence `T` in parallel using the CUDA kernel. While efficient for large batches, it is slower for autoregressive generation than RNN mode [RWKV-v5/rwkv_v6_demo.py:11]().

### RNN Mode (Sequential)
RNN mode is optimized for autoregressive generation. It processes one token at a time and maintains a recurrent state [RWKV-v5/rwkv_v6_demo.py:164]().

**Recurrent State Management:**
In RNN mode, the state is passed manually. The state contains the `time_shift` history and the WKV state `S` for every block [RWKV-v5/rwkv_v6_demo.py:166-192]().
- `sx = state[i1] - x`: Recovers the time-shift difference [RWKV-v5/rwkv_v6_demo.py:171]().
- `s = state[...]`: Fetches the WKV matrix state for the current block [RWKV-v5/rwkv_v6_demo.py:192]().
- `s = a + w * s`: Updates the state for the next timestep [RWKV-v5/rwkv_v6_demo.py:197]().

Sources: [RWKV-v5/rwkv_v6_demo.py:166-199]()

## Tokenization and Sampling

### Tokenizer
The `TOKENIZER` class supports both custom JSON-based character tables and `transformers`-based fast tokenizers (like GPT-2 or World tokenizer) [RWKV-v5/src/utils.py:16-38]().

### Sampling Strategy
The `sample_logits` function implements standard sampling with:
- **Temperature**: Controls randomness [RWKV-v5/src/utils.py:49]().
- **Top-p (Nucleus)**: Filters the vocabulary to the top cumulative probability [RWKV-v5/src/utils.py:75-77]().
- **Newline Penalty**: Optional separate `top_p` for newline characters to control formatting [RWKV-v5/src/utils.py:49, 56-59]().

Sources: [RWKV-v5/src/utils.py:16-82]()

## Dataset Handling for Inference Prefilling

For large-scale evaluation or prefilling, the `MMapIndexedDataset` allows efficient access to tokenized data using memory mapping [RWKV-v5/src/binidx.py:48](). It supports various dtypes including `uint16` and `int32` [RWKV-v5/src/binidx.py:25-34]().

Sources: [RWKV-v5/src/binidx.py:48-215]()

---

# Page: RWKV-v4neo Inference

# RWKV-v4neo Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4/20B_tokenizer.json](RWKV-v4/20B_tokenizer.json)
- [RWKV-v4/run.py](RWKV-v4/run.py)
- [RWKV-v4/verify.py](RWKV-v4/verify.py)
- [RWKV-v4neo/chat.py](RWKV-v4neo/chat.py)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)

</details>



## Purpose and Scope

This page documents the inference implementation for RWKV-v4neo models using the `RWKV_RNN` class. RWKV-v4neo is a production-ready version of RWKV-v4 with optimized WKV5 CUDA kernels and BFloat16 support. The inference system provides efficient sequential token generation using a fixed-size recurrent state, eliminating the need for KV caches.

This page covers the RNN-mode inference implementation specifically. For information about the parallel GPT-mode inference or comparison between modes, see [RNN Mode vs GPT Mode](). For training RWKV-v4neo models, see [RWKV-v4neo Training](). For other model versions, see [RWKV-v5 Inference]() or [RWKV-v7 Inference]().

## Architecture Overview

The RWKV-v4neo inference system consists of three primary components: the main inference script, the RNN model implementation, and utilities for tokenization and sampling.

**Diagram: RWKV-v4neo Inference Components**

```mermaid
graph TB
    subgraph "Entry_Point"
        RunPy["run.py<br/>Main inference script"]
    end
    
    subgraph "Model_Layer"
        RWKV_RNN_Class["RWKV_RNN class<br/>src/model_run.py"]
        SA_Method["SA() method<br/>Self-attention block"]
        FF_Method["FF() method<br/>Feed-forward block"]
        Forward_Method["forward() method<br/>Main inference loop"]
    end
    
    subgraph "Utilities"
        TOKENIZER_Class["TOKENIZER class<br/>src/utils.py"]
        SampleLogits["sample_logits() method<br/>Token sampling"]
    end
    
    subgraph "State_Space"
        StateVec["state tensor<br/>n_layer × 5 × n_embd"]
        StateComponents["Components:<br/>0=ffn_xx 1=att_xx<br/>2=att_aa 3=att_bb 4=att_pp"]
    end
    
    subgraph "Weights_Storage"
        ModelPth["MODEL_NAME.pth<br/>Trained weights"]
        WeightsNamespace["self.w namespace<br/>Organized weight hierarchy"]
    end
    
    RunPy --> RWKV_RNN_Class
    RunPy --> TOKENIZER_Class
    RWKV_RNN_Class --> ModelPth
    ModelPth --> WeightsNamespace
    RWKV_RNN_Class --> Forward_Method
    Forward_Method --> SA_Method
    Forward_Method --> FF_Method
    Forward_Method --> StateVec
    StateVec --> StateComponents
    TOKENIZER_Class --> SampleLogits
    
    Forward_Method --> |"returns logits"| SampleLogits
    SampleLogits --> |"returns token_id"| RunPy
```

Sources: [RWKV-v4neo/run.py:1-238](), [RWKV-v4neo/src/model_run.py:1-238](), [RWKV-v4neo/src/utils.py:1-131]()

## RWKV_RNN Class

The `RWKV_RNN` class in [RWKV-v4neo/src/model_run.py:35-238]() implements the core inference engine. It loads pretrained weights and performs token-by-token generation using a recurrent state.

### Class Structure

**Diagram: RWKV_RNN Class Architecture**

```mermaid
graph TB
    subgraph "RWKV_RNN_Initialization"
        Init["__init__(args)"]
        LoadWeights["torch.load(.pth)"]
        ProcessWeights["Refine Weights:<br/>- RWKV_RESCALE_LAYER<br/>- time_decay conversion<br/>- FLOAT_MODE casting"]
        BuildNamespace["self.w SimpleNamespace"]
    end
    
    subgraph "Core_Operations"
        LN_Method["LN(x, w)<br/>F.layer_norm"]
        SA_Block["SA(x, state, i, ...)<br/>Time-mixing layer"]
        FF_Block["FF(x, state, i, ...)<br/>Channel-mixing layer"]
        Forward_Logic["forward(ctx, state, preprocess_only)"]
    end
    
    subgraph "Recurrent_State_i"
        S0["state[5*i+0]: ffn_xx"]
        S1["state[5*i+1]: att_xx"]
        S2["state[5*i+2]: att_aa"]
        S3["state[5*i+3]: att_bb"]
        S4["state[5*i+4]: att_pp"]
    end
    
    Init --> LoadWeights
    LoadWeights --> ProcessWeights
    ProcessWeights --> BuildNamespace
    
    Forward_Logic --> LN_Method
    Forward_Logic --> SA_Block
    Forward_Logic --> FF_Block
    
    SA_Block --> S1
    SA_Block --> S2
    SA_Block --> S3
    SA_Block --> S4
    FF_Block --> S0
```

Sources: [RWKV-v4neo/src/model_run.py:35-114](), [RWKV-v4neo/src/model_run.py:116-237]()

### Weight Loading and Processing

The initialization process performs several critical transformations on the loaded weights:

| Operation | Purpose | Code Location |
|-----------|---------|---------------|
| Rescaling | Apply `x / (2^(block_id // RWKV_RESCALE_LAYER))` to output weights | [RWKV-v4neo/src/model_run.py:55-58]() |
| Time decay | Convert to `-exp(time_decay)` | [RWKV-v4neo/src/model_run.py:64-66]() |
| Precision conversion | Convert to fp32/bf16/fp16 based on `FLOAT_MODE` | [RWKV-v4neo/src/model_run.py:70-75]() |
| Device placement | Move to CUDA if specified (except embeddings) | [RWKV-v4neo/src/model_run.py:78-79]() |

The weights are organized into a nested namespace structure (`self.w`) mirroring the model architecture [RWKV-v4neo/src/model_run.py:91-110]().

Sources: [RWKV-v4neo/src/model_run.py:43-114]()

## Inference Workflow

RWKV-v4neo uses a two-phase inference strategy: preprocessing and generation.

**Diagram: Inference Execution Flow**

```mermaid
graph TD
    Start["Context input string"]
    Tokenize["tokenizer.encode(context)"]
    
    subgraph "Preprocessing_Phase"
        PreprocessLoop["For i in 0..src_len-1"]
        PreprocessForward["model.forward(ctx, state,<br/>preprocess_only=True)"]
        UpdateState["Update state tensors"]
        InitState["Store init_state / init_out"]
    end
    
    subgraph "Generation_Phase"
        GenLoop["For i in src_len..LENGTH"]
        GenForward["model.forward(x, state)"]
        GetLogits["Receive logits"]
        Sample["sample_logits(out, x, ...)"]
        AppendToken["ctx += [char]"]
        Decode["tokenizer.decode(char)"]
    end
    
    Start --> Tokenize
    Tokenize --> PreprocessLoop
    PreprocessLoop --> PreprocessForward
    PreprocessForward --> UpdateState
    UpdateState --> |"i < src_len-1"| PreprocessLoop
    UpdateState --> |"i == src_len-1"| InitState
    InitState --> GenLoop
    GenLoop --> GenForward
    GenForward --> GetLogits
    GetLogits --> Sample
    Sample --> AppendToken
    AppendToken --> Decode
    Decode --> |"i < limit"| GenLoop
```

Sources: [RWKV-v4neo/run.py:180-236]()

### Preprocessing Phase

The preprocessing phase [RWKV-v4neo/run.py:186-194]() processes the input context token-by-token to build the initial state. This is done only once on the first trial:

1. For each token position `i` from `0` to `src_len-1`:
   - Pass context `ctx[:i+1]` to `model.forward()`
   - Use `preprocess_only=True` flag for all but the last token
   - Accumulate state information

2. On the final token (`i == src_len - 1`):
   - Store both `init_out` (logits) and `init_state`

The `preprocess_only` flag [RWKV-v4neo/src/model_run.py:231-232]() causes the forward pass to skip the final layer normalization and head projection, returning only the updated state.

Sources: [RWKV-v4neo/run.py:186-194](), [RWKV-v4neo/src/model_run.py:231-232]()

### Generation Phase

The generation phase [RWKV-v4neo/run.py:198-230]() generates new tokens sequentially:

1. Initialize from preprocessed state: `out = init_out.clone()`, `state = init_state.clone()`
2. For each new token position:
   - Pass context window `ctx[-ctx_len:]` to `model.forward()`
   - Receive logits and updated state
   - Sample next token using temperature and top-p
   - Append token to context
   - Decode and print valid UTF-8 sequences

Sources: [RWKV-v4neo/run.py:198-230]()

## Forward Pass Implementation

The `forward()` method [RWKV-v4neo/src/model_run.py:195-237]() processes a single token through all layers.

### SA (Self-Attention) Method

The `SA()` method [RWKV-v4neo/src/model_run.py:142-193]() implements the time-mixing (attention-like) operation:

**Key Operations:**
1. **Time mixing:** Blend current input `x` with previous input `state[5*i+1]` using learnable coefficients `time_mix_k`, `time_mix_v`, `time_mix_r` [RWKV-v4neo/src/model_run.py:145-158]().
2. **Projection:** Apply linear transformations to get receptance `r`, key `k`, value `v` [RWKV-v4neo/src/model_run.py:160-162]().
3. **WKV computation:** Update accumulator states using exponential decay [RWKV-v4neo/src/model_run.py:170-185]():
   - `aa = state[5*i+2]` - accumulated weighted values
   - `bb = state[5*i+3]` - accumulated weights
   - `pp = state[5*i+4]` - previous maximum for numerical stability
4. **Output:** Compute `wkv = aa / bb` and return `output.weight @ (r * wkv)` [RWKV-v4neo/src/model_run.py:187-193]().

Sources: [RWKV-v4neo/src/model_run.py:142-193]()

### FF (Feed-Forward) Method

The `FF()` method [RWKV-v4neo/src/model_run.py:121-140]() implements the channel-mixing (FFN-like) operation:

**Key Operations:**
1. **Time mixing:** Blend current input `x` with previous input `state[5*i+0]` [RWKV-v4neo/src/model_run.py:124-134]().
2. **Projections:** 
   - `r = sigmoid(rw @ xr)` - gating mechanism [RWKV-v4neo/src/model_run.py:136]().
   - `k = square(relu(kw @ xk))` - squared ReLU activation [RWKV-v4neo/src/model_run.py:137]().
3. **Output:** `r * (vw @ k)` - gated value projection [RWKV-v4neo/src/model_run.py:140]().

Sources: [RWKV-v4neo/src/model_run.py:121-140]()

## State Management

The recurrent state is a tensor of shape `[n_layer * 5, n_embd]` storing 5 components per layer [RWKV-v4neo/src/model_run.py:119]().

| Index | Name | Purpose | Updated By |
|-------|------|---------|------------|
| `5*i+0` | `ffn_xx` | Previous input to FFN | `FF()` |
| `5*i+1` | `att_xx` | Previous input to attention | `SA()` |
| `5*i+2` | `att_aa` | Accumulated weighted values | `SA()` |
| `5*i+3` | `att_bb` | Accumulated weights | `SA()` |
| `5*i+4` | `att_pp` | Previous maximum (for stability) | `SA()` |

Sources: [RWKV-v4neo/src/model_run.py:119](), [RWKV-v4neo/src/model_run.py:126-134](), [RWKV-v4neo/src/model_run.py:183-185]()

## Tokenization and Sampling

### TOKENIZER Class

The `TOKENIZER` class [RWKV-v4neo/src/utils.py:16-47]() supports two modes:

**Pile Mode (BPE):**
- Uses `PreTrainedTokenizerFast` or `GPT2TokenizerFast` from Hugging Face [RWKV-v4neo/src/utils.py:21-25]().
- Vocabulary: 50,277 tokens (Pile dataset tokenizer) [RWKV-v4neo/run.py:36]().

**Character Mode:**
- Uses JSON vocabulary file with UTF-16 encoding [RWKV-v4neo/src/utils.py:29-30]().
- Includes `refine_context()` method for context cleanup [RWKV-v4neo/src/utils.py:39-47]().

Sources: [RWKV-v4neo/src/utils.py:16-47](), [RWKV-v4neo/run.py:30-36]()

### Token Sampling

The `sample_logits()` method [RWKV-v4neo/src/utils.py:49-82]() implements nucleus (top-p) sampling:

**Sampling Parameters:**
- `temperature`: Controls randomness (default: 1.0).
- `top_p_usual`: Nucleus sampling threshold for normal tokens.
- `top_p_newline`: Separate threshold for newline tokens in character mode [RWKV-v4neo/src/utils.py:56-59]().

Sources: [RWKV-v4neo/src/utils.py:49-82](), [RWKV-v4neo/run.py:124-126]()

## Configuration and Performance

### Performance Optimization

Environment variables for performance tuning:

| Variable | Purpose | Recommended Setting |
|----------|---------|---------------------|
| `RWKV_JIT_ON` | Enable TorchScript JIT compilation | `"1"` [RWKV-v4neo/run.py:28]() |
| `RWKV_RUN_DEVICE` | Device for execution | `"cuda"` or `"cpu"` [RWKV-v4neo/run.py:23]() |

Additional PyTorch optimizations [RWKV-v4neo/run.py:13-15]():
```python
torch.backends.cudnn.benchmark = True
torch.backends.cudnn.allow_tf32 = True
torch.backends.cuda.matmul.allow_tf32 = True
```

Sources: [RWKV-v4neo/run.py:10-28]()

### Verification

The repository includes a verification script [RWKV-v4neo/verify.py:1-105]() to ensure consistency between `RWKV_RNN` (inference model) and the training `RWKV` class [RWKV-v4neo/verify.py:44-74](). It compares the outputs of both implementations for the same context to ensure numerical parity [RWKV-v4neo/verify.py:90-105]().

Sources: [RWKV-v4neo/verify.py:1-105]()

---

# Page: RNN Mode vs GPT Mode

# RNN Mode vs GPT Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4/src/model.py](RWKV-v4/src/model.py)
- [RWKV-v4/src/model_run.py](RWKV-v4/src/model_run.py)
- [RWKV-v4/train.py](RWKV-v4/train.py)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/rwkv_v7_demo_fast.py](RWKV-v7/rwkv_v7_demo_fast.py)
- [RWKV-v7/rwkv_v7_demo_rnn.py](RWKV-v7/rwkv_v7_demo_rnn.py)
- [RWKV-v7/rwkv_vocab_v20230424.txt](RWKV-v7/rwkv_vocab_v20230424.txt)

</details>



## Purpose

This document explains the two inference modes supported by RWKV models: **RNN Mode** (sequential token-by-token processing) and **GPT Mode** (parallel sequence processing). These modes represent fundamentally different approaches to processing input sequences, each with distinct performance characteristics and use cases. This document covers the implementation details, state management differences, and practical trade-offs between the two modes.

For information about the underlying WKV operation that enables both modes, see [WKV Operation](#2.2). For details on state management across time steps, see [State Management](#2.4).

## Inference Mode Overview

RWKV's unique architecture allows it to operate in two distinct modes during inference, combining the benefits of both RNN and Transformer approaches.

### Processing Paradigms

```mermaid
graph TB
    subgraph "RNN Mode: Sequential Processing"
        RNN_Input["Input Tokens"]
        RNN_T0["Token t=0"]
        RNN_T1["Token t=1"]
        RNN_T2["Token t=2"]
        RNN_S0["State₀"]
        RNN_S1["State₁"]
        RNN_S2["State₂"]
        RNN_O0["Output₀"]
        RNN_O1["Output₁"]
        RNN_O2["Output₂"]
        
        RNN_Input --> RNN_T0
        RNN_T0 --> RNN_S0
        RNN_S0 --> RNN_O0
        RNN_S0 --> RNN_T1
        RNN_T1 --> RNN_S1
        RNN_S1 --> RNN_O1
        RNN_S1 --> RNN_T2
        RNN_T2 --> RNN_S2
        RNN_S2 --> RNN_O2
    end
    
    subgraph "GPT Mode: Parallel Processing"
        GPT_Input["Input Sequence"]
        GPT_Process["Parallel WKV Computation"]
        GPT_State["Final State"]
        GPT_Outputs["All Outputs"]
        
        GPT_Input --> GPT_Process
        GPT_Process --> GPT_State
        GPT_Process --> GPT_Outputs
    end
```

**Sources:** [RWKV-v7/README.md:5-11](), [RWKV-v7/rwkv_v7_demo_rnn.py:25-27](), [RWKV-v7/rwkv_v7_demo_fast.py:5-6]()

### Key Characteristics Comparison

| Aspect | RNN Mode | GPT Mode |
|--------|----------|----------|
| **Processing** | Sequential, token-by-token | Parallel, entire sequence |
| **Time Complexity** | O(1) per token | O(T) for sequence of length T |
| **Memory per Token** | O(1) - fixed state size | O(T) - grows with sequence |
| **Prompt Prefill Speed** | Slow (sequential) | Fast (parallel) |
| **Generation Speed** | Fast (single token) | Not applicable |
| **State Updates** | Incremental | Batch computed |
| **CUDA Utilization** | Lower | Higher |

**Sources:** [RWKV-v7/rwkv_v7_demo.py:17-19](), [RWKV-v7/rwkv_v7_demo_rnn.py:25-27](), [RWKV-v4neo/run.py:161-163]()

## RNN Mode Implementation

RNN mode processes tokens sequentially, maintaining a fixed-size hidden state that is updated with each token. This mode is memory-efficient but slower for processing long prompts.

### Core Implementation Structure

```mermaid
graph TB
    subgraph "RWKV_RNN Class"
        Init["RWKV_RNN.__init__(args)"]
        Forward["RWKV_RNN.forward(token, state)"]
        
        Init --> LoadWeights["torch.load(MODEL_NAME)"]
        Init --> PrepareState["Initialize state List[torch.Tensor]"]
        
        Forward --> TimeMix["time_mixing(layer_id, H, N, xx, state, ...)"]
        Forward --> ChannelMix["channel_mixing(xx, state, ...)"]
        
        TimeMix --> UpdateAttState["Update att_kv state"]
        ChannelMix --> UpdateFFNState["Update ffn_x_prev state"]
    end
    
    subgraph "State Components Per Layer (v7)"
        AttXPrev["state[i*3+0]: Tensor[n_embd]"]
        AttKV["state[i*3+1]: Tensor[H, N, N]"]
        FFNXPrev["state[i*3+2]: Tensor[n_embd]"]
    end
    
    Forward --> AttXPrev
    Forward --> AttKV
    Forward --> FFNXPrev
```

**Sources:** [RWKV-v7/rwkv_v7_demo_rnn.py:51-109](), [RWKV-v7/rwkv_v7_demo_fast.py:109-112]()

### Token-by-Token Processing

The `RWKV_RNN` class implements sequential processing where each token is processed individually, typically within a generation loop.

```mermaid
sequenceDiagram
    participant User
    participant Model as RWKV_RNN.forward
    participant TMix as time_mixing
    participant CMix as channel_mixing
    participant State
    
    User->>Model: forward(token_id, state)
    Model->>Model: x = z['emb.weight'][token_id]
    
    loop For each layer i
        Model->>TMix: time_mixing(i, H, N, xx, state[i*3+0], state[i*3+1])
        TMix->>State: Update state[i*3+1] (att_kv)
        TMix-->>Model: xx, state[i*3+0], state[i*3+1], v_first
        Model->>Model: x = x + xx (residual)
        
        Model->>CMix: channel_mixing(xx, state[i*3+2])
        CMix->>State: Update state[i*3+2] (ffn_x_prev)
        CMix-->>Model: xx, state[i*3+2]
        Model->>Model: x = x + xx (residual)
    end
    
    Model->>Model: x = z['head.weight'] @ x
    Model-->>User: logits, updated_state
```

**Sources:** [RWKV-v7/rwkv_v7_demo_rnn.py:79-108](), [RWKV-v4neo/src/model_run.py:119-186]()

### RNN Mode Time-Mixing Function

The core recurrent operation in `time_mixing` updates the state incrementally using the RWKV recurrence formula.

```mermaid
graph LR
    subgraph "RWKV_RNN Time-Mixing (v7)"
        X["x (current)"]
        XPrev["state[i*3+0] (x_prev)"]
        
        X --> XX["xx = x_prev - x"]
        XPrev --> XX
        
        XX --> XR["xr = x + xx * x_r"]
        XX --> XW["xw = x + xx * x_w"]
        
        XR --> R["r = rw @ xr"]
        XW --> W["w = decay(xw)"]
        
        State["state[i*3+1] (att_kv)"] --> Recurrence["state = state * w + state @ ab + vk"]
        Recurrence --> NewState["Updated state"]
        Recurrence --> Out["out = state @ r"]
    end
```

**Sources:** [RWKV-v7/rwkv_v7_demo_rnn.py:112-150](), [RWKV-v4neo/src/model_run.py:143-186]()

## GPT Mode Implementation

GPT mode processes entire sequences in parallel, enabling efficient prompt prefilling by computing all token outputs simultaneously using custom CUDA kernels.

### Parallel Processing Architecture

```mermaid
graph TB
    subgraph "GPT Mode Processing Flow"
        Input["Input: Token IDs [B, T]"]
        Embed["Embedding Lookup"]
        SeqX["x: Tensor[B, T, n_embd]"]
        
        Input --> Embed
        Embed --> SeqX
        
        subgraph "For Each Layer (parallel over T)"
            LN1["LayerNorm"]
            SeqTMix["RWKV7_OP (TimeMix Parallel)"]
            Residual1["x = x + xx"]
            LN2["LayerNorm"]
            SeqCMix["ChannelMix Parallel"]
            Residual2["x = x + xx"]
        end
        
        SeqX --> LN1
        LN1 --> SeqTMix
        SeqTMix --> Residual1
        Residual1 --> LN2
        LN2 --> SeqCMix
        SeqCMix --> Residual2
        
        Residual2 --> Output["Output: [B, T, vocab_size]"]
    end
    
    subgraph "CUDA Acceleration"
        RWKV7OP["RWKV7_OP (WKV kernel)"]
        WKV7cu["wkv7.cu"]
        
        SeqTMix -.->|"Uses"| RWKV7OP
        RWKV7OP -.->|"Calls"| WKV7cu
    end
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:141-163](), [RWKV-v4/src/model.py:47-74]()

### custom CUDA Kernels

The parallel mode relies on custom CUDA kernels (e.g., `WKV_7`, `WKV`) to maintain linear complexity while processing sequences.

```mermaid
graph TB
    subgraph "WKV CUDA Interface"
        PyCall["torch.ops.wkv7.forward"]
        Wrapper["WKV_7.forward (autograd.Function)"]
        CUDAKernel["kernel_forward (wkv7.cu)"]
        
        PyCall --> Wrapper
        Wrapper --> CUDAKernel
    end
    
    subgraph "Kernel Inputs"
        R["r: [B, T, C]"]
        W["w: [B, T, C]"]
        K["k: [B, T, C]"]
        V["v: [B, T, C]"]
        A["a: [B, T, C]"]
        B["b: [B, T, C]"]
    end
    
    subgraph "Kernel Output"
        Y["y: [B, T, C]"]
    end
    
    R --> CUDAKernel
    W --> CUDAKernel
    K --> CUDAKernel
    V --> CUDAKernel
    A --> CUDAKernel
    B --> CUDAKernel
    
    CUDAKernel --> Y
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:141-163](), [RWKV-v7/cuda/wkv7.cu:8-49]()

## Hybrid Mode (Fast Mode)

The "fast" implementation (found in `rwkv_v7_demo_fast.py`) combines both modes, using GPT mode for efficient prompt prefilling and RNN mode for token-by-token generation.

### Dual-Mode Architecture

```mermaid
graph TB
    subgraph "RWKV_x070 Unified Model"
        Forward["RWKV_x070.forward(idx, state, full_output)"]
        
        Forward --> TypeCheck{"Type of idx?"}
        
        TypeCheck -->|"Single token (int)"| ForwardOne["forward_one(idx, state)"]
        TypeCheck -->|"List with 1 item"| ForwardOne
        TypeCheck -->|"List with 2+ items"| ForwardSeq["forward_seq(idx, state, full_output)"]
        
        ForwardOne --> RNNTMix["RWKV_x070_TMix_one"]
        ForwardSeq --> GPTTMix["RWKV_x070_TMix_seq"]
    end
```

**Sources:** [RWKV-v7/rwkv_v7_demo_fast.py:106-120]()

### Typical Inference Workflow

```mermaid
sequenceDiagram
    participant User
    participant Model as RWKV_x070
    participant GPTMode as forward_seq
    participant RNNMode as forward_one
    
    Note over User,RNNMode: Phase 1: Prompt Prefilling
    User->>Model: forward(prompt_tokens, state=None)
    Model->>GPTMode: forward_seq(prompt_tokens, state)
    Note over GPTMode: Parallel processing<br/>Uses RWKV7_OP kernel
    GPTMode-->>Model: logits[-1], final_state
    Model-->>User: next_token_logits, state
    
    Note over User,RNNMode: Phase 2: Token Generation
    loop Generate N tokens
        User->>Model: forward(sampled_token, state)
        Model->>RNNMode: forward_one(token, state)
        Note over RNNMode: Sequential processing<br/>O(1) memory per step
        RNNMode-->>Model: logits, updated_state
        Model-->>User: next_token_logits, state
    end
```

**Sources:** [RWKV-v7/rwkv_v7_demo_fast.py:114-120](), [RWKV-v4neo/run.py:186-206]()

## Performance Characteristics

### Complexity Comparison

| Aspect | RNN Mode | GPT Mode |
|--------|----------|----------|
| **Complexity** | O(1) per token | O(T) for sequence |
| **Memory** | Fixed (State size) | Grows with T (Activations) |
| **Prefill** | Slow (Sequential) | Fast (Parallel) |
| **Generation** | Optimal | Not applicable |

**Sources:** [RWKV-v7/rwkv_v7_demo.py:17-19](), [RWKV-v4/src/model.py:40-41]()

### State Management Differences

In RNN mode, the state is explicitly passed and updated at every time step. In GPT mode, the state is usually computed internally by the kernel for the entire sequence, though it can be extracted to initialize a subsequent RNN session.

- **RNN State**: A list of tensors (e.g., `state[i*3+1]` for v7) that must be maintained by the caller. [RWKV-v7/rwkv_v7_demo_rnn.py:284-288]()
- **GPT State**: Computed over the sequence length `T`. The custom kernels like `wkv7s.cu` take an initial state and return a sequence of outputs. [RWKV-v7/rwkv_v7_demo_fast.py:63-77]()

### Precision and Numerical Stability

Both modes often use higher precision (FP32) for state updates to prevent overflow/underflow, even when weights are in FP16/BF16.

- **v4 Recurrence**: Uses `float()` for `time_decay` and `time_first` during state updates. [RWKV-v4neo/src/model_run.py:64-68]()
- **v7 Recurrence**: Fused version in `time_mixing__` ensures `w` is computed in FP32. [RWKV-v7/rwkv_v7_demo_rnn.py:138-140]()

**Sources:** [RWKV-v4neo/src/model_run.py:60-76](), [RWKV-v7/rwkv_v7_demo_rnn.py:132-145]()

---

# Page: Tokenization

# Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v5/demo.jsonl](RWKV-v5/demo.jsonl)
- [RWKV-v5/make_data.py](RWKV-v5/make_data.py)
- [RWKV-v5/tokenizer/__init__.py](RWKV-v5/tokenizer/__init__.py)
- [RWKV-v5/tokenizer/rwkv_tokenizer.py](RWKV-v5/tokenizer/rwkv_tokenizer.py)
- [RWKV-v5/tokenizer/rwkv_vocab_v20230424.txt](RWKV-v5/tokenizer/rwkv_vocab_v20230424.txt)
- [RWKV-v7/rwkv_v7_demo_fast.py](RWKV-v7/rwkv_v7_demo_fast.py)
- [RWKV-v7/rwkv_v7_demo_rnn.py](RWKV-v7/rwkv_v7_demo_rnn.py)
- [RWKV-v7/rwkv_vocab_v20230424.txt](RWKV-v7/rwkv_vocab_v20230424.txt)

</details>



## Purpose and Scope

This page documents the tokenization systems used in the RWKV codebase for converting between natural language text and token sequences. RWKV primarily utilizes two distinct tokenization approaches: a custom greedy longest-match trie-based tokenizer for v5/v7 models (often referred to as the World Tokenizer) and HuggingFace-based tokenizers for v4/v4neo models.

For details on model inference using tokenized sequences, see [Inference](5).

## Overview

The RWKV repository contains two fundamentally different tokenization systems optimized for different model versions:

| Tokenization System | Used By | Implementation | Vocabulary Size | Key Feature |
|---------------------|---------|----------------|-----------------|-------------|
| `TRIE_TOKENIZER` / `RWKV_TOKENIZER` | RWKV-v5, RWKV-v7 | Custom Python (greedy longest-match Trie) | 65,536 | Byte-level with precomputed lookup tables |
| `TOKENIZER` | RWKV-v4neo | HuggingFace wrapper | 50,277 (Pile) | `GPT2TokenizerFast` / `PreTrainedTokenizerFast` |

Both systems provide bidirectional conversion between UTF-8 text strings and integer token sequences, with special handling for multi-byte characters and validation of UTF-8 encoding during generation.

**Sources:** [RWKV-v5/tokenizer/rwkv_tokenizer.py:49-104](), [RWKV-v4neo/src/utils.py:16-83]()

## RWKV v5/v7 Custom Tokenizer

### Vocabulary Structure and Format

The RWKV v5/v7 tokenizer uses a plaintext vocabulary file (`rwkv_vocab_v20230424.txt`) where each line defines a single token. The format consists of the token index, the string representation (or byte representation), and the byte length.

```
<token_id> '<token_bytes>' <byte_length>
```

Example entries from the vocabulary:
- `1 '\x00' 1` [RWKV-v7/rwkv_vocab_v20230424.txt:1]()
- `11 '\n' 1` [RWKV-v7/rwkv_vocab_v20230424.txt:11]()
- `257 '\t\t' 2` [RWKV-v7/rwkv_vocab_v20230424.txt:257]()
- `332 ' a' 2` [RWKV-v7/rwkv_vocab_v20230424.txt:332]()

The vocabulary contains 65,536 entries, which allows for efficient representation of common subwords and multi-byte UTF-8 sequences within a 16-bit space.

**Sources:** [RWKV-v7/rwkv_vocab_v20230424.txt:1-500](), [RWKV-v5/tokenizer/rwkv_vocab_v20230424.txt:1-500]()

### TRIE and TRIE_TOKENIZER Implementation

The custom tokenizer is built on a Trie data structure to support efficient "longest match" lookups.

```mermaid
graph TB
    subgraph "Code Entity Space: TRIE Class"
        TrieNode["TRIE Node [RWKV-v5/tokenizer/rwkv_tokenizer.py:5-48]"]
        TrieAdd["add(key, val)"]
        TrieFind["find_longest(key, idx)"]
    end
    
    subgraph "Code Entity Space: TRIE_TOKENIZER Class"
        TrieTok["TRIE_TOKENIZER [RWKV-v5/tokenizer/rwkv_tokenizer.py:49-104]"]
        TrieEnc["encode(src)"]
        TrieDec["decode(tokens)"]
    end
    
    subgraph "Natural Language Space"
        Text["'Input Text'"]
        Bytes["UTF-8 Bytes"]
        TokenIDs["[102, 45, 302]"]
    end

    Text -->|encode utf-8| Bytes
    Bytes --> TrieEnc
    TrieEnc --> TrieFind
    TrieFind -->|Longest Match| TokenIDs
    TokenIDs --> TrieDec
    TrieDec -->|idx2token map| Text
```

The `TRIE` class manages the prefix tree structure using a 256-way branch at each node (`self.to = [None for ch in range(256)]`) to represent bytes [RWKV-v5/tokenizer/rwkv_tokenizer.py:11](). The `TRIE_TOKENIZER` class loads the vocabulary and populates the Trie [RWKV-v5/tokenizer/rwkv_tokenizer.py:53-70]().

**Sources:** [RWKV-v5/tokenizer/rwkv_tokenizer.py:5-70]()

### Encoding Algorithm: Greedy Longest Match

The encoding process follows a greedy approach:
1. It starts at the current byte index of the input source.
2. It traverses the Trie using `find_longest` to identify the longest byte sequence that matches an existing token [RWKV-v5/tokenizer/rwkv_tokenizer.py:75-77]().
3. It appends the corresponding token ID and advances the index by the length of that token [RWKV-v5/tokenizer/rwkv_tokenizer.py:80-81]().

**Sources:** [RWKV-v5/tokenizer/rwkv_tokenizer.py:72-81]()

## RWKV v4neo Tokenizer Wrapper

The v4neo implementation uses a wrapper class `TOKENIZER` in `src/utils.py` to handle both HuggingFace tokenizers and a legacy character-mode JSON tokenizer.

### TOKENIZER Class Structure

```mermaid
graph TD
    subgraph "Code Entity Space: TOKENIZER [RWKV-v4neo/src/utils.py:16-83]"
        Init["__init__(WORD_NAME)"]
        HF_Path["HuggingFace Wrapper"]
        Char_Path["Character Mode"]
        SampleLogits["sample_logits()"]
    end

    subgraph "External Dependencies"
        HF_Fast["PreTrainedTokenizerFast"]
        HF_GPT2["GPT2TokenizerFast"]
    end

    Init -->|WORD_NAME is list| HF_Path
    Init -->|Otherwise| Char_Path
    HF_Path --> HF_Fast
    HF_Path --> HF_GPT2
```

For the standard "Pile" models, the tokenizer loads `20B_tokenizer.json` using the HuggingFace `PreTrainedTokenizerFast` or `GPT2TokenizerFast` [RWKV-v4neo/src/utils.py:20-25]().

**Sources:** [RWKV-v4neo/src/utils.py:16-38]()

### Integrated Sampling and Logic

The v4neo tokenizer class uniquely includes `sample_logits`, which handles nucleus sampling (top-p) and temperature scaling directly within the utility class [RWKV-v4neo/src/utils.py:49-83](). It supports a specific `top_p_newline` parameter when in character mode to adjust sampling behavior for line breaks [RWKV-v4neo/src/utils.py:56-57]().

**Sources:** [RWKV-v4neo/src/utils.py:49-83]()

## Data Preparation and Binary Formats

For training, RWKV converts text datasets into binary formats (`.bin` and `.idx`) to enable efficient memory-mapped access.

### make_data.py Workflow

The `make_data.py` script in RWKV-v5 uses the `TRIE_TOKENIZER` to process JSONL files:
1. It loads text from JSON lines [RWKV-v5/make_data.py:113]().
2. It encodes the text using the World Tokenizer [RWKV-v5/make_data.py:59]().
3. It appends a `0` token, which serves as the `end_of_doc` marker for the RWKV tokenizer [RWKV-v5/make_data.py:63]().
4. The resulting sequence is saved as `uint16` arrays in a binary file via `MMapIndexedDatasetBuilder` [RWKV-v5/make_data.py:40-55]().

**Sources:** [RWKV-v5/make_data.py:33-68]()

## Summary of Tokenization Constants

| Parameter | RWKV-v4neo (Pile) | RWKV-v5/v7 (World) |
|-----------|-------------------|--------------------|
| `vocab_size` | 50,277 [RWKV-v4neo/run.py:36]() | 65,536 [RWKV-v7/rwkv_v7_demo_rnn.py:37]() |
| `end_of_doc` | 0 (typically) | 0 [RWKV-v5/make_data.py:63]() |
| `Dtype` | `np.uint16` | `np.uint16` [RWKV-v5/make_data.py:41]() |

**Sources:** [RWKV-v4neo/run.py:30-36](), [RWKV-v7/rwkv_v7_demo_rnn.py:33-37](), [RWKV-v5/make_data.py:40-65]()

---

# Page: Sampling Strategies

# Sampling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/chat.py](RWKV-v4neo/chat.py)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)

</details>



This page documents the token sampling strategies used in RWKV models during text generation. Sampling strategies control how the model selects the next token from the probability distribution produced by the model's output logits.

For information about the inference process itself, see [5. Inference](). For tokenization that occurs before and after sampling, see [5.5. Tokenization]().

---

## Overview

RWKV models output logits for each token in the vocabulary. These logits must be converted to probabilities and sampled to select the next token during autoregressive generation. The repository implements several sampling strategies that balance output quality, diversity, and coherence:

- **Temperature Scaling**: Controls randomness in token selection.
- **Top-p (Nucleus) Sampling**: Samples from the smallest set of tokens whose cumulative probability exceeds p.
- **Top-k Sampling**: Restricts sampling to the k most probable tokens.
- **Context-Aware Sampling**: Adjusts parameters based on generation context (v4neo specific).

All sampling occurs after the model produces output logits, before the selected token is decoded back to text.

---

## Sampling Pipeline

The following diagram bridges the mathematical concept of sampling to the specific code entities used in the RWKV-LM repository.

```mermaid
graph TB
    subgraph "Natural Language Space"
    Prompt["Input Text Context"]
    end

    subgraph "Code Entity Space (RWKV-v4neo / RWKV-v7)"
    Forward["model.forward() [RWKV-v4neo/run.py:206]"]
    Logits["Logits Output (torch.Tensor)"]
    
    subgraph "Sampling Logic"
    Softmax["F.softmax(out, dim=-1) [RWKV-v4neo/src/utils.py:53]"]
    Sort["torch.sort(probs) [RWKV-v4neo/src/utils.py:75]"]
    Cutoff["Find Cutoff [RWKV-v4neo/src/utils.py:77]"]
    Multinomial["torch.multinomial() [RWKV-v4neo/src/utils.py:81]"]
    end
    
    SampleFunc["sample_logits() [RWKV-v7/rwkv_v7_demo_rnn.py:170]"]
    end

    Prompt --> Forward
    Forward --> Logits
    Logits --> SampleFunc
    SampleFunc --> Softmax
    Softmax --> Sort
    Sort --> Cutoff
    Cutoff --> Multinomial
    Multinomial --> TokenID["Next Token ID"]
```

**Diagram: Token Sampling Flow and Code Mapping**

Sources: [RWKV-v4neo/run.py:206-215](), [RWKV-v4neo/src/utils.py:49-82](), [RWKV-v7/rwkv_v7_demo_rnn.py:170-193]()

---

## Temperature Scaling

Temperature controls the "randomness" of sampling by reshaping the probability distribution.

### Mathematical Formulation

Given probabilities `p` after softmax:
```
p_scaled = p^(1/T)
p_normalized = p_scaled / sum(p_scaled)
```
Where `T` is the temperature parameter.

### Implementation

In `RWKV-v4neo`, temperature scaling is applied to the probability tensor before the multinomial selection.

```python
# From RWKV-v4neo/src/utils.py:79-81
if temperature != 1.0:
    probs = probs.pow(1.0 / temperature)
out = torch.multinomial(probs, num_samples=1)[0]
```

In `RWKV-v7`, the implementation is logically identical but uses the `**` operator for exponentiation.

```python
# From RWKV-v7/rwkv_v7_demo_rnn.py:190-191
if temperature != 1.0:
    probs = probs ** (1.0 / temperature)
```

Sources: [RWKV-v4neo/src/utils.py:79-81](), [RWKV-v7/rwkv_v7_demo_rnn.py:190-191]()

---

## Top-p (Nucleus) Sampling

Top-p sampling dynamically determines the number of tokens to consider by selecting the smallest set whose cumulative probability exceeds threshold `p`.

### Algorithm Logic

```mermaid
graph TD
    A["Sort probs descending"] --> B["Compute cumulative sum"]
    B --> C["Find cutoff where sum > top_p"]
    C --> D["Set probabilities below cutoff to 0"]
    D --> E["Resample from remaining tokens"]
```

### Implementation Details

The implementation varies slightly between CPU and CUDA backends in `RWKV-v4neo`.

**CUDA Path (PyTorch):**
[RWKV-v4neo/src/utils.py:75-78]() uses `torch.sort` and `torch.cumsum` to identify the cutoff value.

**CPU Path (NumPy):**
[RWKV-v4neo/src/utils.py:64-68]() uses `np.sort` and `np.cumsum`.

**RWKV-v7 Refinement:**
The `RWKV-v7` implementation adds a boundary adjustment to ensure the probabilities sum exactly to `top_p` by distributing the remainder across tokens at the cutoff.

```python
# From RWKV-v7/rwkv_v7_demo_rnn.py:185-188
if top_p > 0:
    idx = torch.where(probs == cutoff)[0]
    if len(idx) > 0:
        probs[idx] = cutoff + (top_p - torch.sum(probs).item()) / len(idx)
```

Sources: [RWKV-v4neo/src/utils.py:63-82](), [RWKV-v7/rwkv_v7_demo_rnn.py:178-188]()

---

## Context-Aware Sampling (v4neo)

The `TOKENIZER` class in `RWKV-v4neo` implements a specialized sampling strategy that detects specific characters (like newlines) to adjust the `top_p` threshold dynamically.

### Logic Flow

```mermaid
graph LR
    subgraph "Context Check"
    LastChar["Get last token ID [run.py:212]"]
    CharMode{"charMode? [utils.py:55]"}
    IsNewline{"Is it '\n'? [utils.py:56]"}
    end

    subgraph "Parameter Selection"
    P_NL["Use top_p_newline [utils.py:57]"]
    P_U["Use top_p_usual [utils.py:59]"]
    end

    LastChar --> CharMode
    CharMode -- Yes --> IsNewline
    IsNewline -- Yes --> P_NL
    IsNewline -- No --> P_U
    CharMode -- No --> P_U
```

**Diagram: Context-Aware top_p Selection**

This allows the model to be more or less creative specifically after a line break, which is often used to control formatting in chat or code generation.

Sources: [RWKV-v4neo/run.py:124-126](), [RWKV-v4neo/src/utils.py:49-61]()

---

## Special Logit Manipulation

Before sampling, the repository often modifies specific logits to prevent unwanted behavior.

### Disabling End-of-Text
In chat applications, the `<|endoftext|>` token (ID 0 in Pile vocabulary) is often manually suppressed to ensure the model continues generating.

```python
# From RWKV-v4neo/chat.py:156
out[0] = -999999999  # disable <|endoftext|>
```

### Newline Adjustment
In `chat.py`, the probability of a newline token (ID 187) can be manually adjusted via `newline_adj` to make the bot more or less likely to finish its turn or start a new paragraph.

```python
# From RWKV-v4neo/chat.py:157
out[187] += newline_adj
```

Sources: [RWKV-v4neo/chat.py:156-157](), [RWKV-v4neo/run.py:147-149]()

---

## Parameter Reference Table

Typical values used in the demo scripts:

| Parameter | Default Value | File Reference |
| :--- | :--- | :--- |
| `TEMPERATURE` | 1.0 | [RWKV-v4neo/run.py:124]() |
| `top_p` | 0.8 | [RWKV-v4neo/run.py:125]() |
| `top_p_newline` | 0.9 | [RWKV-v4neo/run.py:126]() |
| `top_k` | 0 (disabled) | [RWKV-v7/rwkv_v7_demo_rnn.py:170]() |

Sources: [RWKV-v4neo/run.py:124-126](), [RWKV-v7/rwkv_v7_demo_rnn.py:170-175]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-eval.png](RWKV-eval.png)
- [RWKV-eval2.png](RWKV-eval2.png)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/mmlu_dev_dataset/data-00000-of-00001.arrow](RWKV-v7/mmlu_dev_dataset/data-00000-of-00001.arrow)
- [RWKV-v7/mmlu_dev_dataset/dataset_info.json](RWKV-v7/mmlu_dev_dataset/dataset_info.json)
- [RWKV-v7/mmlu_dev_dataset/state.json](RWKV-v7/mmlu_dev_dataset/state.json)
- [RWKV-v7/mmlu_test_dataset/data-00000-of-00001.arrow](RWKV-v7/mmlu_test_dataset/data-00000-of-00001.arrow)
- [RWKV-v7/mmlu_test_dataset/dataset_info.json](RWKV-v7/mmlu_test_dataset/dataset_info.json)
- [RWKV-v7/mmlu_test_dataset/state.json](RWKV-v7/mmlu_test_dataset/state.json)
- [RWKV-v7/rwkv_mmlu_eval.py](RWKV-v7/rwkv_mmlu_eval.py)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [Research/RWKV-6-MQAR.png](Research/RWKV-6-MQAR.png)

</details>



This page documents the methods, metrics, and processes used to evaluate RWKV language models across various benchmarks and tasks. RWKV models are evaluated using standard natural language processing benchmarks including LAMBADA, Massive Multitask Language Understanding (MMLU), and comprehensive benchmark suites like `lm-evaluation-harness`.

For information about running inference with RWKV models, see [5.1 RWKV-v7 Inference](), [5.2 RWKV-v5 Inference](), and [5.3 RWKV-v4neo Inference]().

## Overview of Evaluation Approaches

RWKV models are evaluated using multiple complementary approaches to validate the architecture's linear complexity performance against traditional Transformer models:

1.  **Zero-shot task performance** - Benchmarks like LAMBADA and MMLU.
2.  **Perplexity measurements** - Evaluating prediction quality on held-out data from the Pile.
3.  **Context length extrapolation** - Testing performance stability across extended sequences.
4.  **Comparative benchmarking** - Direct comparison with models like GPT-3, OPT, and Pythia.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual evaluation tasks to the specific code implementations found in the repository.

**Evaluation System Architecture**
```mermaid
flowchart TB
    subgraph "Natural Language Space"
        task_mmlu["MMLU Evaluation"]
        task_lambada["LAMBADA Benchmark"]
        task_inference["General Inference Performance"]
    end

    subgraph "Code Entity Space"
        eval_mmlu["RWKV-v7/rwkv_mmlu_eval.py"]
        eval_demo["RWKV-v7/rwkv_v7_demo.py"]
        eval_demo_fast["RWKV-v7/rwkv_v7_demo_fast.py"]
        eval_data["RWKV-v7/mmlu_test_dataset/"]
        eval_cuda["RWKV-v7/cuda/wkv7.cu"]
    end

    task_mmlu --> eval_mmlu
    task_mmlu --> eval_data
    task_lambada --> eval_demo
    task_inference --> eval_demo_fast
    eval_mmlu --> eval_cuda
    eval_demo --> eval_cuda
```
Sources: [RWKV-v7/rwkv_mmlu_eval.py:1-40](), [RWKV-v7/rwkv_v7_demo.py:1-43](), [RWKV-v7/README.md:1-12]()

## Standard Evaluation Benchmarks

### LAMBADA Benchmark
The LAMBADA (LAnguage Modeling Broadened to Account for Discourse Aspects) test evaluates the model's ability to predict the final word of a passage. This requires broad context understanding rather than local pattern matching. 

In the RWKV-v7 implementation, LAMBADA-style testing is often integrated into the general inference demos. For example, `rwkv_v7_demo.py` loads the model and processes sequences in GPT-mode to verify output quality.

Sources: [RWKV-v7/rwkv_v7_demo.py:18-25](), [RWKV-v7/README.md:7]()

### MMLU Benchmark
The Massive Multitask Language Understanding (MMLU) benchmark tests models across 57 subjects. The implementation in `rwkv_mmlu_eval.py` uses a specific prompt template to extract answers.

**MMLU Data Flow**
```mermaid
flowchart LR
    subgraph "Data Preparation"
        ds_test["mmlu_test_dataset"]
        ds_dev["mmlu_dev_dataset"]
    end

    subgraph "Processing Logic (rwkv_mmlu_eval.py)"
        template["TEMPLATE Generation"]
        tok["tokenizer.encode"]
        model_fwd["model.forward"]
    end

    subgraph "Evaluation Output"
        logits["Logits at Last Token"]
        prob["log_softmax(CHOICES)"]
        acc["Accuracy Calculation"]
    end

    ds_test --> template
    template --> tok
    tok --> model_fwd
    model_fwd --> logits
    logits --> prob
    prob --> acc
```
Sources: [RWKV-v7/rwkv_mmlu_eval.py:50-62](), [RWKV-v7/rwkv_mmlu_eval.py:109-122]()

## MMLU Evaluation Implementation

The `rwkv_mmlu_eval.py` script provides a high-performance evaluation path for RWKV-v7 "Goose" models. It supports both native RWKV implementations and HuggingFace (`HF_MODE`) compatibility.

### Prompt Template and Choices
The evaluation uses a zero-shot template to prompt the model for an answer:
- **Template**: `User: You are a very talented expert in <SUBJECT>. Answer this question: <Q> A. <|A|> B. <|B|> C. <|C|> D. <|D|> Assistant: The answer is` [RWKV-v7/rwkv_mmlu_eval.py:53-60]().
- **Choices**: The script evaluates the probability of the tokens ` A`, ` B`, ` C`, and ` D` [RWKV-v7/rwkv_mmlu_eval.py:62]().

### Performance Characteristics
Evaluation can be performed in two primary modes:
1.  **Native RWKV Mode**: Uses the custom `RWKV` class and `PIPELINE` from `rwkv.model` and `rwkv.utils`. This typically achieves higher speeds (e.g., 44.87% accuracy for 1.5B models) [RWKV-v7/rwkv_mmlu_eval.py:22-38]().
2.  **HF_MODE**: Uses the `fla` (flash-linear-attention) kernels. Currently, this runs at approximately 30% of the native speed [RWKV-v7/rwkv_mmlu_eval.py:20-22]().

### Dataset Structure
The evaluation relies on Arrow-formatted datasets stored in `mmlu_test_dataset` and `mmlu_dev_dataset`. These include:
- `dataset_info.json`: Metadata about the 14,042 test examples [RWKV-v7/mmlu_test_dataset/dataset_info.json:60]().
- `data-00000-of-00001.arrow`: The actual binary data containing questions, subjects, choices, and ground truth answers [RWKV-v7/mmlu_test_dataset/data-00000-of-00001.arrow:5]().

Sources: [RWKV-v7/rwkv_mmlu_eval.py:22-46](), [RWKV-v7/mmlu_test_dataset/dataset_info.json:1-62]()

## Hardware Acceleration in Evaluation

Model evaluation performance is heavily dependent on custom CUDA kernels, specifically for the WKV7 operation.

### CUDA Forward Kernel (`wkv7.cu`)
The evaluation scripts invoke `cuda_forward`, which launches the `kernel_forward` GPU kernel. This kernel manages the recurrent state and computes the output `y` across the sequence.

| Parameter | Code Entity | Role |
| :--- | :--- | :--- |
| **State** | `float state[_N_]` | Maintains the hidden state per thread [RWKV-v7/cuda/wkv7.cu:17]() |
| **Shared Memory** | `__shared__ float r, k, w, a, b` | Caches layer parameters for fast access [RWKV-v7/cuda/wkv7.cu:18]() |
| **Decay** | `w[i] = exp(-exp(w[t]))` | Computes the time-decay factor [RWKV-v7/cuda/wkv7.cu:25]() |
| **Output** | `_y[t] = F(y)` | Stores the computed output back to global memory [RWKV-v7/cuda/wkv7.cu:47]() |

### Evaluation Performance Metrics
RWKV-v7 demonstrates competitive performance on MMLU benchmarks:
- **RWKV-x070-World-1.5B-v3**: ~44.87% accuracy [RWKV-v7/rwkv_mmlu_eval.py:22]().
- **Precision**: Evaluations are typically conducted using `fp16` or `bf16` strategies for optimal GPU utilization [RWKV-v7/rwkv_mmlu_eval.py:37]().

Sources: [RWKV-v7/cuda/wkv7.cu:8-55](), [RWKV-v7/rwkv_mmlu_eval.py:22-37](), [RWKV-v7/rwkv_v7_demo.py:135-163]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-v8/README.md](RWKV-v8/README.md)

</details>



This page covers advanced features and research aspects of the RWKV architecture, focusing on the evolution of model variants, integration with novel data structures like ROSA, and technical findings from the latest RWKV-7 "Goose" research.

For basic training procedures, see [Training Pipeline](#4). For standard inference approaches, see [Inference](#5).

## Overview

Advanced RWKV usage involves specialized architectural integrations and the selection of specific model variants optimized for different tasks. Key areas of focus include:

- **ROSA Integration**: Combining RWKV with Rapid Online Suffix Automata for enhanced memory and logic.
- **Model Evolution**: Navigating the differences between the x052 (v5), x060 (v6), and x070 (v7) architectures.
- **State Tuning**: A parameter-efficient fine-tuning approach that modifies initial recurrent states.
- **Research Capabilities**: Understanding the "meta-in-context learning" and reasoning abilities of the latest models.

Sources: [README.md:9-11](), [RWKV-v8/README.md:1-2]()

## ROSA Integration

RWKV-8 "Heron" introduces integration with **ROSA (Rapid Online Suffix Automaton)**. ROSA is designed to improve the discrete memory and logic capabilities of RNNs, enabling them to solve complex tasks like arithmetic and sequence reversal with high accuracy and minimal parameters.

For details, see [ROSA Integration](#6.1).

### ROSA Code Entity Mapping

The following diagram bridges the conceptual ROSA integration with specific implementation files and research scripts found in the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ROSA_Concept["ROSA (Rapid Online Suffix Automaton)"]
        Task_Arithmetic["Arithmetic & Logic"]
        Task_Reversal["Sequence Reversal"]
    end

    subgraph "Code Entity Space"
        ROSA_1bit["260212_rosa1bitLM_L12.py"]
        ROSA_QKV["251024_rosaQKV_run.py"]
        ROSA_RWKV7["251105_reverse_run.py"]
        
        Community_Rosa["rosa_soft / wind_rosa"]
    end

    ROSA_Concept --> ROSA_1bit
    ROSA_Concept --> ROSA_QKV
    Task_Arithmetic --> ROSA_QKV
    Task_Reversal --> ROSA_RWKV7
    ROSA_RWKV7 --> Community_Rosa
```
**Diagram: ROSA Integration and Research Scripts**

Sources: [RWKV-v8/README.md:1-44]()

## Model Variants and Configurations

The RWKV architecture has evolved through several major iterations, each identified by a specific configuration code (e.g., x052, x060, x070). These variants introduce changes to the WKV operation, time-mixing, and initialization strategies.

For details, see [Model Variants and Configurations](#6.2).

### Architectural Differences

| Variant | Internal Name | Key Mechanism | Kernel |
| :--- | :--- | :--- | :--- |
| **RWKV-5** | `x052` | Multi-head WKV5 | `WKV_5` |
| **RWKV-6** | `x060` | Dynamic Time-Mixing (LoRA) | `WKV_6` |
| **RWKV-7** | `x070` | Wind Backstepping / Meta-Learning | `WindBackstepping` |

### Variant Entity Mapping

This diagram associates the abstract model versions with the specific class names and CUDA kernel functions used in the codebase.

```mermaid
graph LR
    subgraph "Architecture Versions"
        V5["RWKV-v5 (Eagle)"]
        V6["RWKV-v6 (Finch)"]
        V7["RWKV-v7 (Goose)"]
    end

    subgraph "Code Entities (src/model.py)"
        ClassV5["RWKV_Tmix_x052"]
        ClassV6["RWKV_Tmix_x060"]
        ClassV7["RWKV_Tmix_x070"]
        
        KernelV6["RUN_CUDA_RWKV6"]
        KernelV7["RUN_CUDA_RWKV7g"]
    end

    V5 --> ClassV5
    V6 --> ClassV6
    V6 --> KernelV6
    V7 --> ClassV7
    V7 --> KernelV7
```
**Diagram: Model Variant Code Entity Mapping**

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:66-145](), [README.md:102-114]()

## Research Notes

RWKV research focuses on pushing the boundaries of linear-time architectures. RWKV-7 "Goose" is characterized as a **meta-in-context learner**, utilizing in-context gradient descent to update its state at every token.

For details, see [Research Notes](#6.3).

### Key Research Findings
*   **Performance**: RWKV-7 7.2B achieves high throughput (e.g., 145+ tokens/s decoding on RTX 5090) while maintaining constant VRAM usage [README.md:27-31]().
*   **Stability**: The latest models utilize specific initialization and weight decay strategies (e.g., only applying weight decay to large matrix parameters) to ensure stable, "spike-free" training [README.md:47-55]().
*   **Reasoning**: Smaller models (1M to 40K parameters) integrated with ROSA demonstrate emergent abilities in arithmetic and reversing long digit sequences without Chain-of-Thought (CoT) [RWKV-v8/README.md:25-31]().

Sources: [README.md:9-13](), [README.md:37-55](), [RWKV-v8/README.md:15-35]()

---

# Page: ROSA Integration

# ROSA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-8-ROSA-260120.png](RWKV-8-ROSA-260120.png)
- [RWKV-v8/251014_rosa_1bit_layer.py](RWKV-v8/251014_rosa_1bit_layer.py)
- [RWKV-v8/251014_rosa_1bit_train.py](RWKV-v8/251014_rosa_1bit_train.py)
- [RWKV-v8/251014_rosa_onlyemb_train.py](RWKV-v8/251014_rosa_onlyemb_train.py)
- [RWKV-v8/251018_rosa_4bit_run.pth](RWKV-v8/251018_rosa_4bit_run.pth)
- [RWKV-v8/251018_rosa_4bit_run.py](RWKV-v8/251018_rosa_4bit_run.py)
- [RWKV-v8/260212_rosa1bitLM_L12.py](RWKV-v8/260212_rosa1bitLM_L12.py)
- [RWKV-v8/260222_rosa4bitLM_L12.py](RWKV-v8/260222_rosa4bitLM_L12.py)
- [RWKV-v8/README.md](RWKV-v8/README.md)

</details>



## Purpose and Scope

This document covers the integration of ROSA (Rapid Online Suffix Automaton) in RWKV-v8 "Heron" models and related community implementations. ROSA is a specialized enhancement mechanism that improves performance on tasks involving pattern recognition, reversal operations, and arithmetic reasoning by providing structured computational pathways.

For general RWKV-v8 architecture information, see [RWKV-v8 with ROSA](#3.2). For training procedures with ROSA-enhanced models, see [RWKV-v7 Training](#4.1). For inference with ROSA models, see [RWKV-v7 Inference](#5.1).

## What is ROSA?

ROSA (Rapid Online Suffix Automaton) is an enhancement mechanism for RWKV models that provides additional pattern-matching and sequence-processing capabilities. Unlike traditional model fine-tuning, ROSA adds structured computational pathways that can be trained with relatively few parameters to achieve significant performance improvements on tasks involving:

- Sequence reversal operations
- Arithmetic computations (addition/subtraction)
- Pattern recognition and matching
- String manipulation and copying

ROSA integrations can be configured with varying parameter counts and bit-widths (1-bit, 4-bit), making them efficient additions to RWKV models without requiring full model retraining.

**Sources:** [RWKV-v8/README.md:1-40](), [RWKV-v8/251018_rosa_4bit_run.py:9-28]()

## ROSA Architecture and Implementation

### Core Algorithm
The fundamental ROSA implementation is based on an online suffix automaton algorithm. It processes a sequence and maintains states that represent the suffixes encountered.

```mermaid
graph TD
    subgraph "ROSA Core Algorithm [rosa(x)]"
        Input["Input Sequence x"] --> Loop["Iterate Tokens (i, t)"]
        Loop --> StateUpdate["Update Automaton States (b, c, d, e)"]
        StateUpdate --> SuffixMatch["Find Longest Suffix Match"]
        SuffixMatch --> OutputMap["Map to Next Token a = x[e[v]+1]"]
        OutputMap --> Result["Result Sequence y"]
    end
```

**Sources:** [RWKV-v8/251018_rosa_4bit_run.py:9-28](), [RWKV-v8/251014_rosa_1bit_layer.py:6-25]()

### Implementation Classes and Data Flow

The integration bridges the discrete automaton logic with the continuous neural network space using embedding layers and bit-manipulation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Tokens["Input Tokens (Long/Int)"]
    end

    subgraph "Code Entity Space: ROSA Layers"
        ROSA_Emb["rosa_emb_layer / Emb_ROSA"]
        ROSA_4Bit["rosa_4bit_layer"]
        ROSA_1Bit["ROSA_1bit_LAYER"]
    end

    subgraph "Internal Operations"
        BatchProc["rosa_batch_python / rosa_torch"]
        Automaton["rosa(x) function"]
        BitMask["Bitwise Shifting & Masking"]
    end

    Tokens --> ROSA_Emb
    ROSA_Emb --> BatchProc
    BatchProc --> Automaton
    
    Tokens --> ROSA_4Bit
    ROSA_4Bit --> BitMask
    BitMask --> BatchProc
    
    Automaton --> WeightLookup["Embedding Parameter Lookup"]
    WeightLookup --> FinalOutput["Layer Output (Float/Half)"]
```

- **`rosa(x)`**: The core function implementing the Rapid Online Suffix Automaton logic. [RWKV-v8/251018_rosa_4bit_run.py:9-28]()
- **`rosa_emb_layer` / `Emb_ROSA`**: A wrapper that applies ROSA to raw input indices and returns embeddings based on the automaton's matched suffix state. [RWKV-v8/251018_rosa_4bit_run.py:40-47](), [RWKV-v8/251014_rosa_onlyemb_train.py:35-42]()
- **`rosa_4bit_layer`**: A layer that quantizes continuous inputs into 4-bit representations before processing through the ROSA automaton. [RWKV-v8/251018_rosa_4bit_run.py:49-68]()
- **`ROSA_1bit_LAYER`**: A layer using a custom `torch.autograd.Function` (`ROSA_1bit`) to handle gradients through the discrete automaton using a bit-flipping approximation. [RWKV-v8/251014_rosa_1bit_train.py:46-113]()

**Sources:** [RWKV-v8/251018_rosa_4bit_run.py:9-68](), [RWKV-v8/251014_rosa_1bit_train.py:35-113]()

## Integration Points

ROSA can be applied at three primary integration points:

1. **Embedding-Only ROSA** (`rosa_onlyemb`): Applies ROSA enhancements exclusively to the embedding layer.
2. **QKV-Based ROSA** (`rosaQKV`): Integrates ROSA into the Query-Key-Value computation pathways.
3. **Multi-Layer ROSA** (`rosa_1bit`, `rosa_4bit`): Applies ROSA across multiple layers of the model.

### ROSA Parameter Configurations

| Configuration | Parameter Count | Loss Target | Use Case |
|--------------|----------------|-------------|----------|
| `rosa_onlyemb` | Minimal | ~0.65 | Lightweight embedding adaptation |
| `rosa_1bit` | ~40K (L2-D32) | ~0.4 | Balanced efficiency and capacity |
| `rosa_4bit` | Higher | ~0.25 | Maximum capacity for complex tasks |
| `rosaQKV` | ~1M | Variable | Arithmetic reasoning tasks |

**Sources:** [RWKV-v8/README.md:25-41]()

## Community ROSA Implementations

The RWKV-v8 ROSA ecosystem includes multiple community-developed implementations:

| Project | Repository | Focus Area |
|---------|-----------|------------|
| **rosa_soft** | github.com/wjie98/rosa_soft | ROSA training implementation |
| **wind_rosa** | github.com/johanwind/wind_rosa | ROSA training with optimizations |
| **ROSA-Tuning** | github.com/zyaaa-ux/ROSA-Tuning | Fine-tuning procedures for ROSA |
| **rosa-plus** | github.com/bcml-ai/rosa-plus | Extended ROSA capabilities |
| **RASP** | github.com/x-0D/RASP | ROSA variant implementation |

**Sources:** [RWKV-v8/README.md:3-13]()

## Example Scripts and Demonstrations

### Digit Reversal
The `251105_reverse_run.py` script demonstrates an RWKV7+ROSA model with only 40K parameters reversing 1-60 digits with 99.8% accuracy.
**Sources:** [RWKV-v8/README.md:25-27]()

### Arithmetic Reasoning
The `251024_rosaQKV_run.py` script uses a 1M parameter model to solve 40-digit addition/subtraction with 99% accuracy without using Chain-of-Thought (CoT).
**Sources:** [RWKV-v8/README.md:29-31]()

### Language Modeling
The `260212_rosa1bitLM_L12.py` and `260222_rosa4bitLM_L12.py` scripts demonstrate pure ROSA+FFN models (no RWKV) trained on minipile that can copy and count.
**Sources:** [RWKV-v8/README.md:19-21](), [RWKV-v8/260222_rosa4bitLM_L12.py:1-19]()

## Training and Inference

### Training Workflow
ROSA training typically involves initializing specific ROSA layers (like `ROSA_1bit_LAYER`) and optimizing them using `AdamW` with `CosineAnnealingLR`.

```python
# From 251014_rosa_1bit_train.py
model=torch.compile(MODEL().to(device))
opt=torch.optim.AdamW(model.parameters(),lr=lr0)
sch=torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=steps, eta_min=lr1)
# ... training loop ...
loss=F.cross_entropy(z.reshape(-1,V),y.reshape(-1))
loss.backward()
opt.step()
```

**Sources:** [RWKV-v8/251014_rosa_1bit_train.py:149-157]()

### Inference Example
The `251018_rosa_4bit_run.py` script demonstrates loading a pre-trained ROSA model and running inference on arithmetic-style sequences.

```python
# From 251018_rosa_4bit_run.py
model=MODEL().to(device)
model.load_state_dict(torch.load('251018_rosa_4bit_run.pth', map_location=device, mmap=True, weights_only=True))
# ... inference ...
z=model(x[:,:-1]).argmax(-1)
```

**Sources:** [RWKV-v8/251018_rosa_4bit_run.py:116-124]()

---

# Page: Model Variants and Configurations

# Model Variants and Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)
- [RWKV-v7/RWKV7-G1x-templates.txt](RWKV-v7/RWKV7-G1x-templates.txt)
- [RWKV-v7/rwkv_v8_rc00_demo.py](RWKV-v7/rwkv_v8_rc00_demo.py)
- [RWKV-v7/rwkv_v8_rc00_hybrid_demo.py](RWKV-v7/rwkv_v8_rc00_hybrid_demo.py)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)
- [rwkv-x060.png](rwkv-x060.png)

</details>



This page documents the different model variants and experimental configurations available in the RWKV codebase. These variants enable testing alternative architectures, kernel implementations, and training strategies across the evolution of the RWKV architecture from v5 to v8.

---

## Overview of Model Variants

The RWKV repository includes multiple experimental variants controlled primarily through environment variables and model configuration arguments. These variants correspond to different stages of the RWKV architecture's development:

1.  **RWKV-v5 (x052)**: Multi-head attention-like RWKV with WKV5 kernels.
2.  **RWKV-v6 (x060)**: Introduction of data-dependent time decay and Multi-Aspect Attention (MAA).
3.  **RWKV-v7 (x070)**: "Goose" architecture featuring the parallelizable WindBackstepping algorithm and value residuals.
4.  **RWKV-v8 (Heron)**: The latest experimental variant incorporating ROSA (Rapid Online Suffix Automaton) concepts and hybrid GPT/RNN modes.

---

## Variant Selection Architecture

The following diagram illustrates how the system selects the appropriate model class and CUDA kernel based on environment variables.

```mermaid
graph TB
    EnvVar["Environment Variable<br/>RWKV_MY_TESTING"]
    
    subgraph V7_V8["Latest Variants"]
        x070["'x070'<br/>RWKV-7 'Goose'<br/>WindBackstepping"]
        x080["'x080' / Heron<br/>RWKV-8 Hybrid<br/>ROSA Integration"]
    end

    subgraph V5_V6["RWKV-v5/v6 Variants"]
        x060["'x060'<br/>WKV6 Kernel<br/>Data-Dependent Decay"]
        x060_state["'x060' + states<br/>WKV6 State Training"]
        x052["'x052'<br/>WKV5 Multi-head"]
    end
    
    EnvVar --> x070
    EnvVar --> x060
    EnvVar --> x052
    EnvVar --> x080
    
    x060 --> x060_state
    
    subgraph CodeEntities["Code Implementation"]
        RWKV7_OP["RWKV7_CLAMPW_CUDA<br/>(model.py)"]
        WKV6_OP["RUN_CUDA_RWKV6<br/>(model.py)"]
        WKV5_OP["RUN_CUDA_RWKV5<br/>(model.py)"]
    end

    x070 --> RWKV7_OP
    x060 --> WKV6_OP
    x052 --> WKV5_OP
```

**Diagram: Variant Selection via Environment Variables**

Sources: [RWKV-v5/src/model.py:20-23](), [RWKV-v5/src/model.py:44-77](), [RWKV-v7/train_temp/src/model.py:43-57](), [RWKV-v7/rwkv_v8_rc00_demo.py:85-110]()

---

## RWKV-v7: "Goose" (x070)

The x070 variant implements the RWKV-7 architecture, which replaces the sequential RNN update with a parallelizable "WindBackstepping" operation.

### Key Characteristics
- **Parallelization**: Uses a chunk-based approach (`CHUNK_LEN = 16`) to process tokens in parallel while maintaining RNN state consistency [RWKV-v7/train_temp/src/model.py:44-45]().
- **CUDA Kernels**: 
    - `rwkv7_clampw`: The standard RWKV-7 kernel [RWKV-v7/train_temp/src/model.py:56-57]().
    - `rwkv7_clampw_v3`: An optimized version for H100 and newer consumer GPUs, offering ~20% faster performance [RWKV-v7/train_temp/src/model.py:49-54]().
- **Mixing Mechanisms**:
    - **Time-Mixing**: Uses `tmix_mix6_bf16_v5` which integrates receptance, weight, key, value, and gate parameters [RWKV-v7/train_temp/src/model.py:118-120]().
    - **Channel-Mixing**: Uses `_CmixLayerV2Fn` for the Feed-Forward Network (FFN) equivalent [RWKV-v7/train_temp/src/model.py:86-90]().

### Configuration
```bash
export RWKV_MY_TESTING='x070'
export RWKV_HEAD_SIZE=64
export RWKV_KERNEL='@rwkv3' # Enables optimized v3 kernels
```
Sources: [RWKV-v7/train_temp/src/model.py:41-57](), [RWKV-v7/train_temp/demo-training-run.sh:14-43]()

---

## RWKV-v8: "Heron" (Experimental)

RWKV-v8 introduces hybrid modes and advanced state management, often referred to as the "Heron" model.

### Architectural Innovations
- **Hybrid Mode**: Combines GPT-mode (parallel) and RNN-mode (sequential) processing. It maintains a sophisticated state list including KV caches for attention and RNN states [RWKV-v7/rwkv_v8_rc00_hybrid_demo.py:5-6](), [RWKV-v7/rwkv_v8_rc00_hybrid_demo.py:110-120]().
- **State Structure**: The state is divided into `att_x_prev` (previous token), `att_kv` (recurrent state), and `ffn_x_prev` [RWKV-v7/rwkv_v8_rc00_hybrid_demo.py:113-116]().
- **ROSA-style Mixing**: Features `RWKV_x080_CMix_one` which incorporates an `enn` weight (Extra Neural Network) indexed by the current token, providing highly dynamic token-dependent weights [RWKV-v7/rwkv_v8_rc00_demo.py:150]().

### Code Mapping: Hybrid State Management
The following diagram bridges the high-level state concept to the specific indices used in the `forward` pass of the Heron model.

```mermaid
graph LR
    subgraph StateList["state: List[torch.Tensor]"]
        S0["Index i*3+0:<br/>att_x_prev"]
        S1["Index i*3+1:<br/>att_kv (State)"]
        S2["Index i*3+2:<br/>ffn_x_prev"]
        S3["Index n_layer*3+0:<br/>Token History (ctx)"]
        S4["Index n_layer*3+1+i*2:<br/>KV Cache (kk/vv)"]
    end

    subgraph Logic["RWKV_x070.forward_seq"]
        Input["Token idx"] --> S3
        S3 --> Enn["z[ennk.weight][ctx]"]
        Enn --> K_Comp["Compute k"]
        S1 --> WKV7["RWKV7_OP"]
    end
```

**Diagram: Heron Hybrid State Mapping**

Sources: [RWKV-v7/rwkv_v8_rc00_hybrid_demo.py:113-121](), [RWKV-v7/rwkv_v8_rc00_hybrid_demo.py:134-156]()

---

## RWKV-v5 and v6 Variants

### x060: WKV6 Enhanced
The x060 variant introduced data-dependent time decay.
- **CUDA Kernel**: `wkv6` or `wkv6state` [RWKV-v5/src/model.py:79-80](), [RWKV-v5/src/model.py:132-133]().
- **State Training**: When `RWKV_TRAIN_TYPE == 'states'`, the kernel supports backpropagating through the initial state `s`, allowing the model to learn a "prompt" or "context" directly into the recurrent weights [RWKV-v5/src/model.py:78-127]().

### x052: WKV5 Multi-Head
The first multi-head implementation of RWKV.
- **CUDA Kernel**: `wkv5` [RWKV-v5/src/model.py:184-185]().
- **Characteristics**: Simple multi-head weighted sum, less complex than the data-dependent decay of v6.

Sources: [RWKV-v5/src/model.py:77-133](), [RWKV-v5/src/model.py:183-234]()

---

## Configuration Reference

### Training Parameters (RWKV-v7)
Training is configured via `train.py` arguments, often wrapped in shell scripts.

| Argument | Description | Default |
| :--- | :--- | :--- |
| `--my_testing` | Model variant selection (e.g., `x070`) | `x070` |
| `--head_size` | Size of each attention head | `64` |
| `--ctx_len` | Maximum sequence length | `1024` |
| `--grad_cp` | Gradient checkpointing (saves VRAM) | `0` |
| `--head_chunk` | LM head chunking to save VRAM | `0` |
| `--kernel` | Kernel optimization flag (e.g., `@rwkv3`) | `""` |

Sources: [RWKV-v7/train_temp/train.py:16-61](), [RWKV-v7/train_temp/demo-training-run.sh:14-43]()

### Numerical Precision and JIT
The codebase heavily utilizes BFloat16 for training stability and performance.

- **BFloat16**: Preferred for all variants (x052, x060, x070) [RWKV-v5/src/model.py:55](), [RWKV-v7/train_temp/src/model.py:63]().
- **JIT**: Enabled via `RWKV_JIT_ON="1"`, converting modules to `torch.jit.ScriptModule` for faster execution [RWKV-v5/src/model.py:31-33](), [RWKV-v7/train_temp/src/model.py:31-33]().

---

## Summary of Variant Differences

| Feature | x052 (v5) | x060 (v6) | x070 (v7) | Heron (v8) |
| :--- | :--- | :--- | :--- | :--- |
| **Recurrence** | WKV5 | WKV6 | WindBackstepping | Hybrid/ROSA |
| **Time Decay** | Fixed/Learnable | Data-Dependent | Parallel-Clamp | Hybrid |
| **Parallelism** | Parallel | Parallel | Chunk-Parallel | Hybrid |
| **Special Feature** | Multi-head | State-Training | Value Residuals | Token-indexed Enn |
| **Primary Kernel** | `wkv5` | `wkv6` | `rwkv7_clampw` | `wkv7s` |

Sources: [RWKV-v5/src/model.py:44-234](), [RWKV-v7/train_temp/src/model.py:43-82](), [RWKV-v7/rwkv_v8_rc00_demo.py:65-82]()

---

# Page: Research Notes

# Research Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v7-niah.png](RWKV-v7-niah.png)
- [Research/RWKV-6-MQAR.png](Research/RWKV-6-MQAR.png)
- [Research/better_lr_schedule.png](Research/better_lr_schedule.png)
- [Research/rwkv7-g0-7.2b.md](Research/rwkv7-g0-7.2b.md)

</details>



## Purpose and Scope

This page presents research findings, experimental results, and demonstrated capabilities of RWKV models, particularly focusing on the RWKV-7 "G0" 7.2B model. The document covers reasoning abilities, benchmark performance, and insights from large-scale pretraining experiments.

For architectural details of RWKV-7, see [RWKV-v7 'Goose/Heron'](#3.1). For training procedures, see [RWKV-v7 Training](#4.1). For general RWKV capabilities, see [Overview](#1).

---

## RWKV-7 G0 7.2B Model Overview

The RWKV-7 "G0" 7.2B model represents a significant milestone in pure RNN research, demonstrating that **RNN + Pretrain + Scaling is all you need** for achieving strong reasoning capabilities [Research/rwkv7-g0-7.2b.md:9-9]().

### Model Specifications

| Attribute | Value |
|-----------|-------|
| Base Architecture | RWKV-7 x070 |
| Parameters | 7.2B |
| Starting Point | RWKV-6 "World-3" 7.6B + 2T additional tokens |
| Context Length | 4096 tokens |
| Training Type | Pretrained base model (no SFT, no RL) |
| Additional Data | Instruction/chat/reasoning data from HuggingFace |
| Model File | `rwkv7-g0-7.2b-20250722-ctx4096.pth` |

### Model Acquisition and Usage

The model is available from HuggingFace at `BlinkDL/rwkv7-g1/blob/main/rwkv7-g0-7.2b-20250722-ctx4096.pth` [Research/rwkv7-g0-7.2b.md:3-3](). For inference, the reference implementation is available through [RWKV-Runner](https://github.com/josStorer/RWKV-Runner/releases) [Research/rwkv7-g0-7.2b.md:5-5]().

**Recommended Sampling Parameters:**

- **Greedy decoding**: `temp=0 topp=0 penalty=0 0` (usually works, occasionally gets stuck) [Research/rwkv7-g0-7.2b.md:11-11]()
- **Light sampling**: `temp=0.3 topp=0.3 penalty=0 0` (generally better performance) [Research/rwkv7-g0-7.2b.md:11-11]()

**Sources:** [Research/rwkv7-g0-7.2b.md:1-12]()

---

## Training Evolution and Architecture

### Evolution from RWKV-6 to RWKV-7

```mermaid
graph TB
    subgraph "Model_Evolution"
        RWKV6["RWKV-6 World-3 7.6B"]
        AddData["+ 2T tokens Instruction/Chat/Reasoning"]
        RWKV7["RWKV-7 G0 7.2B"]
    end
    
    subgraph "Training_Components"
        Corpus["HuggingFace Corpus"]
        Pretrain["Pretraining Pipeline No SFT/RL"]
    end
    
    subgraph "Model_Capabilities"
        ErrorCorrect["Self-correction Reasoning"]
        ModProb["Modified Math Problems"]
        Reasoning["Strong RNN Reasoning"]
    end
    
    RWKV6 --> AddData
    AddData --> RWKV7
    Corpus --> Pretrain
    Pretrain --> AddData
    
    RWKV7 --> ErrorCorrect
    RWKV7 --> ModProb
    RWKV7 --> Reasoning
```

**Training Approach:** The RWKV-7 G0 model demonstrates that pure pretraining on diverse data, including instruction and reasoning examples, can produce strong reasoning capabilities without requiring supervised fine-tuning (SFT) or reinforcement learning (RL) [Research/rwkv7-g0-7.2b.md:7-9](). The model scales from the RWKV-6 World-3 checkpoint with an additional 2 trillion tokens [Research/rwkv7-g0-7.2b.md:1-1]().

**Sources:** [Research/rwkv7-g0-7.2b.md:1-11]()

---

## Demonstrated Reasoning Capabilities

The RWKV-7 G0 model exhibits several advanced reasoning behaviors that are noteworthy for a pure RNN architecture.

### Error Correction and Self-Rollout

The model demonstrates the ability to:
- **Detect errors** in its own reasoning process [Research/rwkv7-g0-7.2b.md:9-9]()
- **Correct mistakes** through multiple reasoning attempts ("self-rollouts") [Research/rwkv7-g0-7.2b.md:55-55]()
- **Adapt solution methods** when problem parameters change [Research/rwkv7-g0-7.2b.md:19-19]()

### Problem-Solving Adaptability

```mermaid
graph LR
    subgraph "Problem_Variations"
        Original["Original Problem"]
        ModParam["Modified Parameters 99 to 99.1"]
        ModVar["Difficulty Increase 1 to i"]
    end
    
    subgraph "Model_Response"
        Method1["Direct calculation"]
        Method2["Alternative approach"]
        SelfCorrect["Self-Correction via Rollout"]
    end
    
    subgraph "Capabilities"
        Robust["Robustness"]
        Adaptive["Adaptiveness"]
        Accurate["Accuracy"]
    end
    
    Original --> Method1
    ModParam --> SelfCorrect
    ModVar --> Method2
    
    Method1 --> Accurate
    Method2 --> Robust
    SelfCorrect --> Adaptive
```

**Examples of Demonstrated Capabilities:**

| Problem Type | Modification | Observed Behavior |
|--------------|--------------|-------------------|
| Math equation (99 variable) | Changed `99` to `99.1` | Self-corrected initial error [Research/rwkv7-g0-7.2b.md:25-27]() |
| Exponential equation | Changed `4^x` to `8^x` | Adapted solution method [Research/rwkv7-g0-7.2b.md:37-39]() |
| Exponential equation | Changed `1^` to `i^` (complex numbers) | Handled increased mathematical difficulty [Research/rwkv7-g0-7.2b.md:31-33]() |
| Fraction problem | Changed `1/5` to `1/4` | Correctly solved modified version [Research/rwkv7-g0-7.2b.md:43-45]() |
| Word problem | Changed "one hat" to "two hat" | Tested robustness [Research/rwkv7-g0-7.2b.md:49-51]() |

**Sources:** [Research/rwkv7-g0-7.2b.md:13-58]()

---

## Misleading Question Handling

The model was tested against misleading questions from research literature (arXiv:2507.14417), which are designed to trick models with superficially plausible but incorrect answer choices [Research/rwkv7-g0-7.2b.md:61-63]().

**Test Results:**
- Successfully identified misleading elements in questions [Research/rwkv7-g0-7.2b.md:67-67]()
- Provided correct reasoning despite distractors [Research/rwkv7-g0-7.2b.md:71-71]()
- Adapted correctly when numerical parameters were modified [Research/rwkv7-g0-7.2b.md:75-75]()

**Sources:** [Research/rwkv7-g0-7.2b.md:61-76]()

---

## Performance Benchmarks

### Standard Evaluation Metrics

The RWKV-7 G0 7.2B model has been evaluated on multiple benchmarks, showing competitive performance for a pure RNN architecture with 2T tokens of pretraining.

**Benchmark Summary:**

| Benchmark | Performance Note |
|-----------|------------------|
| Standard evals | Documented in evaluation screenshots [Research/rwkv7-g0-7.2b.md:91-91]() |
| UncheatableEval | High performance on specialized evaluation space [Research/rwkv7-g0-7.2b.md:93-95]() |
| AIME problems | Successfully solved "easy" AIME questions [Research/rwkv7-g0-7.2b.md:109-115]() |
| Code generation | Demonstrated on simple coding tasks [Research/rwkv7-g0-7.2b.md:79-81]() |

### AIME (American Invitational Mathematics Examination) Performance

The model demonstrated capability on AIME-level mathematics problems:
- Successfully solved multiple AIME problems [Research/rwkv7-g0-7.2b.md:111-115]()
- Maintained correctness when problem parameters were modified [Research/rwkv7-g0-7.2b.md:118-118]()

**Sources:** [Research/rwkv7-g0-7.2b.md:89-119]()

---

## Research Insights and Implications

### Core Finding: RNN + Pretrain + Scaling

The RWKV-7 G0 7.2B model provides empirical evidence for the effectiveness of the RNN approach when combined with massive pretraining [Research/rwkv7-g0-7.2b.md:9-9]().

### Implications for RNN Research

1. **Self-Correction in RNNs**: The model exhibits self-rollout behavior, reconsidering and correcting its reasoning [Research/rwkv7-g0-7.2b.md:55-57]().
2. **Method Adaptation**: The model switches solution strategies based on problem formulation [Research/rwkv7-g0-7.2b.md:19-21]().
3. **Scaling Effectiveness**: Additional pretraining tokens (2T tokens) continue to improve capabilities [Research/rwkv7-g0-7.2b.md:1-1]().

**Sources:** [Research/rwkv7-g0-7.2b.md:1-57]()

---

## Future Research Directions

The research roadmap for continuing RWKV-7 development includes:

### Planned Enhancements

| Enhancement | Description | Reference |
|-------------|-------------|-----------|
| **Scale to 8T+ tokens** | Expand pretraining to full dataset [Research/rwkv7-g0-7.2b.md:101-101]() | Current: 2T completed |
| **DeepEmbed Integration** | Add DeepEmbed mechanism [Research/rwkv7-g0-7.2b.md:103-103]() | Twitter Reference |
| **DeepEmbedAttention** | Incorporate DeepEmbedAttention variant [Research/rwkv7-g0-7.2b.md:103-103]() | Twitter Reference |
| **RWKV-7 G0 13.3B** | Scale model size to 13.3B parameters [Research/rwkv7-g0-7.2b.md:105-105]() | Training in progress |

### Scaling Trajectory

```mermaid
graph TB
    subgraph "Current_State"
        G0_7B["RWKV-7 G0 7.2B 2T tokens"]
        G0_13B["RWKV-7 G0 13.3B Training"]
    end
    
    subgraph "Near_Future"
        Scale8T["8T Token Dataset"]
        DeepEmbed["DeepEmbed Mechanism"]
        DeepEmbedAttn["DeepEmbedAttention"]
    end
    
    subgraph "Research_Goals"
        StrongerRNN["Stronger Pure RNN"]
        LongerContext["Extended Context"]
        BetterReasoning["Enhanced Reasoning"]
    end
    
    G0_7B --> Scale8T
    G0_7B --> G0_13B
    Scale8T --> DeepEmbed
    Scale8T --> DeepEmbedAttn
    G0_13B --> StrongerRNN
    DeepEmbed --> LongerContext
    DeepEmbedAttn --> BetterReasoning
```

**Sources:** [Research/rwkv7-g0-7.2b.md:99-106]()

---

## Evaluation Methodology

### Testing Approach

The research evaluation uses multiple methodologies:
1. **Direct prompting**: Single-turn question answering [Research/rwkv7-g0-7.2b.md:13-15]().
2. **Modified problems**: Testing robustness by changing parameters [Research/rwkv7-g0-7.2b.md:25-27]().
3. **Misleading questions**: Testing resistance to distractor techniques [Research/rwkv7-g0-7.2b.md:61-63]().
4. **Formal benchmarks**: Standard evaluation suites like AIME [Research/rwkv7-g0-7.2b.md:109-111]().

### Recommended Inference Settings

For reproducing research results:
- **Greedy**: `temp=0 topp=0 penalty=0 0` [Research/rwkv7-g0-7.2b.md:11-11]().
- **Recommended**: `temp=0.3 topp=0.3 penalty=0 0` [Research/rwkv7-g0-7.2b.md:11-11]().

**Sources:** [Research/rwkv7-g0-7.2b.md:11-119]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



This page provides an overview of practical tutorials and examples for using RWKV models. For step-by-step guides, see the child pages under this section. For detailed architecture explanations, see [Architecture](#2), and for in-depth model implementations, see [Model Implementations](#3).

## Overview

RWKV models can be used in two main ways:
1. **Training**: Creating or fine-tuning models on custom datasets.
2. **Inference**: Generating text using trained models.

The repository includes multiple RWKV versions (v4, v5, v6, v7, v8), with **RWKV-v7 "Goose"** being the current state-of-the-art recommendation for new projects due to its linear-time complexity and constant-space requirements [README.md:9-11]().

Sources: [README.md:1-112]()

## Prerequisites

Before using RWKV models, ensure you have the following dependencies installed:

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.10+ | Required for all versions [README.md:120]() |
| PyTorch | 2.5+ | Required for RWKV-v7 kernels [README.md:120]() |
| CUDA | 12.4+ | Required for latest training scripts [README.md:120]() |
| pytorch-lightning | 1.9.5 | **Important**: Keep at this specific version [RWKV-v7/train_temp/README.md:3]() |
| deepspeed | latest | For multi-GPU optimization [README.md:126]() |
| wandb | latest | For training monitoring [RWKV-v7/train_temp/train.py:19]() |
| ninja | latest | For JIT CUDA kernel compilation [README.md:126]() |

Sources: [README.md:120-126](), [RWKV-v7/train_temp/README.md:3-6](), [RWKV-v7/train_temp/train.py:10-19]()

## Training Workflow Overview

The RWKV training process typically consists of two main stages: preparation (initialization) and the training run. The following diagram illustrates the workflow for RWKV-v7:

**RWKV-v7 Training Workflow**
```mermaid
flowchart TD
    subgraph "Stage 1: Preparation (demo-training-prepare.sh)"
        Data["Download Dataset<br/>(MiniPile .bin + .idx)"]
        InitRun["Run train.py --train_stage 1"]
        InitWeight["Generate rwkv-init.pth<br/>(Fancy Initialization)"]
    end
    
    subgraph "Stage 2: Training (demo-training-run.sh)"
        LoadInit["Load rwkv-init.pth"]
        TrainLoop["PyTorch Lightning Trainer<br/>(DeepSpeed Stage 2)"]
        WKV7Kernels["Custom CUDA Kernels<br/>(rwkv7_clampw, rwkv7_tmix)"]
        Checkpoints["Save checkpoints<br/>(rwkv-{epoch}.pth)"]
        TrainLog["train_log.txt<br/>(Loss tracking)"]
    end
    
    Data --> InitRun
    InitRun --> InitWeight
    InitWeight --> LoadInit
    LoadInit --> TrainLoop
    TrainLoop --> WKV7Kernels
    TrainLoop --> Checkpoints
    TrainLoop --> TrainLog
```

Sources: [README.md:128-151](), [RWKV-v7/train_temp/demo-training-prepare.sh:30-36](), [RWKV-v7/train_temp/demo-training-run.sh:56-62]()

### Key Training Components

**Training Script Structure for RWKV-v7**
```mermaid
graph TB
    subgraph "RWKV-v7/train_temp/"
        Prep["demo-training-prepare.sh<br/>Init script"]
        Run["demo-training-run.sh<br/>Training script"]
        Train["train.py<br/>Main entry point"]
        Model["src/model.py<br/>RWKV7 Architecture"]
    end
    
    subgraph "Logic Entities"
        Trainer["pytorch_lightning.Trainer"]
        WKV7OP["RWKV7_CLAMPW_CUDA_OP<br/>(Autograd Function)"]
        WDLogic["Weight Decay Logic<br/>(Large tensors only)"]
    end
    
    subgraph "Outputs"
        Pth["rwkv-*.pth<br/>Model Weights"]
        Log["train_log.txt<br/>Loss Metrics"]
    end
    
    Prep --> Train
    Run --> Train
    Train --> Trainer
    Trainer --> Model
    Model --> WKV7OP
    Train --> WDLogic
    Trainer --> Pth
    Trainer --> Log
```

Sources: [RWKV-v7/train_temp/train.py:10-62](), [RWKV-v7/train_temp/src/model.py:58-82](), [RWKV-v7/train_temp/README.md:65-66]()

## Inference Workflow Overview

RWKV supports multiple inference modes optimized for different use cases. RWKV-v7 provides specific scripts for these modes:

**RWKV-v7 Inference Modes**
```mermaid
flowchart TD
    subgraph "Inference Entry Points"
        DemoGPT["rwkv_v7_demo.py<br/>GPT-like mode"]
        DemoRNN["rwkv_v7_demo_rnn.py<br/>RNN mode"]
        DemoFast["rwkv_v7_demo_fast.py<br/>Fast/Hybrid mode"]
    end
    
    subgraph "Execution Strategy"
        GPTMode["Parallel Forward<br/>O(T) Complexity"]
        RNNMode["Sequential State Update<br/>O(1) Complexity"]
        FastMode["Prefill (Parallel) +<br/>Generation (Sequential)"]
    end
    
    DemoGPT --> GPTMode
    DemoRNN --> RNNMode
    DemoFast --> FastMode
```

Sources: [README.md:106-112]()

## Available Tutorials

Detailed tutorials for specific tasks are located in the following child pages:

| Page | Title | Description |
|------|-------|-------------|
| [Quick Start Guide](#7.1) | Quick Start Guide | Get up and running with basic inference and training [README.md:39](). |
| [Training RWKV-v7](#7.2) | Training RWKV-v7 | Complete guide to training RWKV-v7 on MiniPile [RWKV-v7/train_temp/README.md:1](). |
| [Training RWKV-v5](#7.3) | Training RWKV-v5 | Tutorial for training RWKV-v5 models using demo scripts [README.md:118](). |
| [Inference Examples](#7.4) | Inference Examples | Practical generation examples including chat and fast decoding [README.md:27-31](). |

## Repository Directory Structure for Tutorials

The following directories contain the primary scripts for training and inference:

**Training Scripts by Version**

| Version | Directory | Key Files |
|---------|-----------|-----------|
| RWKV-v7 | `RWKV-v7/train_temp/` | `train.py`, `demo-training-prepare.sh`, `demo-training-run.sh` [RWKV-v7/train_temp/README.md:26-34]() |
| RWKV-v5 | `RWKV-v5/` | `train.py`, `demo-training-prepare.sh` [README.md:118]() |

**Inference Demo Scripts**

| Version | File Path | Mode |
|---------|-----------|------|
| RWKV-v7 | `RWKV-v7/rwkv_v7_demo.py` | GPT-like (parallel) [README.md:108]() |
| RWKV-v7 | `RWKV-v7/rwkv_v7_demo_rnn.py` | RNN (sequential) [README.md:110]() |
| RWKV-v7 | `RWKV-v7/rwkv_v7_demo_fast.py` | Fast (hybrid) [README.md:112]() |

## Key Training Components (RWKV-v7)

For details on the specific parameters and initialization strategies used in RWKV-v7 training, see [Training RWKV-v7](#7.2).

### Training Configuration
The training process uses several key hyperparameters defined in the run scripts:
- `M_BSZ`: Micro batch size per GPU [RWKV-v7/train_temp/demo-training-run.sh:38]().
- `LR_INIT`: Initial learning rate [RWKV-v7/train_temp/demo-training-run.sh:39]().
- `GRAD_CP`: Gradient checkpointing (1 to save VRAM, 0 for speed) [RWKV-v7/train_temp/demo-training-run.sh:41]().
- `magic_prime`: A mathematical constant used for data shuffling [RWKV-v7/train_temp/demo-training-run.sh:48-49]().

### Weight Decay and Initialization
RWKV-v7 requires strict adherence to specific initialization and weight decay rules:
- **Weight Decay**: Only apply to large matrix parameters (projections) [README.md:49](), [RWKV-v7/train_temp/README.md:65]().
- **Initialization**: Use the "fancy initialization" logic found in `train.py` [README.md:50](), [RWKV-v7/train_temp/README.md:51]().

Sources: [RWKV-v7/train_temp/demo-training-run.sh:38-62](), [RWKV-v7/train_temp/README.md:51-65](), [README.md:47-51]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v5/requirements.txt](RWKV-v5/requirements.txt)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/rwkv_v7_demo_fast.py](RWKV-v7/rwkv_v7_demo_fast.py)
- [RWKV-v7/rwkv_v7_demo_rnn.py](RWKV-v7/rwkv_v7_demo_rnn.py)
- [RWKV-v7/rwkv_vocab_v20230424.txt](RWKV-v7/rwkv_vocab_v20230424.txt)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)

</details>



This guide provides step-by-step instructions for installing RWKV and running your first inference. It covers environment setup, model downloading, and executing the three inference modes (GPT, RNN, and Fast). For training instructions, see [Training RWKV-v7](#7.2) and [Training RWKV-v5](#7.3). For detailed architecture information, see [Architecture](#2).

## Prerequisites and System Requirements

RWKV requires specific versions of key dependencies to ensure stability and performance.

```mermaid
graph TB
    subgraph "Required Dependencies"
        Python["Python 3.10+"]
        Torch["PyTorch 2.5+"]
        CUDA["CUDA 12.4+"]
        Lightning["pytorch-lightning==1.9.5<br/>(pinned version)"]
        DeepSpeed["DeepSpeed (latest stable)"]
        Ninja["Ninja Build"]
    end
    
    subgraph "Optional Tools"
        WandB["Weights & Biases<br/>(for training monitoring)"]
        Git["Git<br/>(for cloning repo)"]
    end
    
    subgraph "Hardware Requirements"
        GPU["GPU with 7GB+ VRAM<br/>(minimum for 0.1B)"]
        GPU2["GPU with 4x8xH100<br/>(for 7B training)"]
    end
    
    Python --> Torch
    Torch --> CUDA
    Lightning --> Torch
    DeepSpeed --> Lightning
    Ninja --> DeepSpeed
    
    GPU -.inference.-> CUDA
    GPU2 -.training.-> CUDA
```

**Sources:** [README.md:120-126](), [README.md:37-39](), [RWKV-v7/train_temp/README.md:3-5]()

### Version Requirements

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.10+ | Required for latest features |
| PyTorch | 2.5+ | Optimized for torch.compile and new kernels |
| CUDA | 12.4+ | 12.5+ recommended for latest kernels |
| pytorch-lightning | 1.9.5 | **Must pin to exactly 1.9.5** |
| DeepSpeed | latest | Required for distributed training |
| Ninja | latest | For fast CUDA kernel compilation |

**Sources:** [README.md:120-126](), [RWKV-v7/train_temp/README.md:3]()

## Installation

### Step 1: Install Core Dependencies

```bash
# Install PyTorch with CUDA support
pip install torch --upgrade --extra-index-url https://download.pytorch.org/whl/cu121

# Install required packages with pinned versions
pip install pytorch-lightning==1.9.5 deepspeed wandb ninja --upgrade
```

**Sources:** [README.md:125-126](), [RWKV-v7/train_temp/README.md:22-23]()

### Step 2: Clone the Repository

```bash
git clone https://github.com/BlinkDL/RWKV-LM.git
cd RWKV-LM
```

### Step 3: Verify CUDA Compilation (Optional)

The RWKV CUDA kernels are compiled just-in-time (JIT) on first use. To verify your environment can compile them:

```python
import torch
from torch.utils.cpp_extension import load

# This will compile the WKV7 kernel
HEAD_SIZE = 64
load(name="wkv7", sources=["cuda/wkv7_op.cpp", "cuda/wkv7.cu"], 
     is_python_module=False, verbose=True,
     extra_cuda_cflags=["-res-usage", "--use_fast_math", "-O3", 
                       "-Xptxas -O3", "--extra-device-vectorization", 
                       f"-D_N_={HEAD_SIZE}"])
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:135-140]()

## Downloading Pre-trained Models

### Available Model Sizes

RWKV-7 "Goose" models are available on HuggingFace:

| Model Size | Layers | Embedding Dim | Parameters | Use Case |
|------------|--------|---------------|------------|----------|
| 0.1B | 12 | 768 | ~100M | Testing, mobile |
| 1.5B | 24 | 2048 | ~1.5B | Consumer GPUs |
| 7.2B | 32 | 4096 | ~7.2B | Production |

**Model Repository:** https://huggingface.co/BlinkDL/rwkv-7-world

**Sources:** [README.md:23-31](), [RWKV-v7/rwkv_v7_demo.py:25-29](), [RWKV-v7/train_temp/README.md:63]()

## Understanding Inference Modes

RWKV-7 supports three inference modes, each optimized for different use cases:

```mermaid
graph LR
    subgraph "Inference Modes"
        GPT["GPT Mode<br/>rwkv_v7_demo.py<br/>Parallel Processing"]
        RNN["RNN Mode<br/>rwkv_v7_demo_rnn.py<br/>Sequential Processing"]
        Fast["Fast Mode<br/>rwkv_v7_demo_fast.py<br/>Hybrid Approach"]
    end
    
    subgraph "Use Cases"
        UC1["Prompt Processing<br/>Many tokens at once"]
        UC2["Token Generation<br/>One token at a time"]
        UC3["Production<br/>Best of both"]
    end
    
    GPT --> UC1
    RNN --> UC2
    Fast --> UC3
    
    subgraph "Characteristics"
        C1["O(T) parallel<br/>High throughput"]
        C2["O(1) per token<br/>Constant memory"]
        C3["GPT for prefill<br/>RNN for generation"]
    end
    
    UC1 -.implements.-> C1
    UC2 -.implements.-> C2
    UC3 -.implements.-> C3
```

**Sources:** [RWKV-v7/README.md:7-11](), [README.md:108-112]()

### Mode Comparison

| Mode | File | Prefill Speed | Generation Speed | Memory | Best For |
|------|------|---------------|------------------|--------|----------|
| GPT | `rwkv_v7_demo.py` | Fast (parallel) | Slow (autoregressive) | High | Batch processing, evaluation |
| RNN | `rwkv_v7_demo_rnn.py` | Slow (sequential) | Fast (O(1) per token) | Constant | Real-time generation, streaming |
| Fast | `rwkv_v7_demo_fast.py` | Fast (parallel) | Fast (O(1) per token) | Optimal | **Recommended for production** |

**Sources:** [RWKV-v7/rwkv_v7_demo.py:17-19](), [RWKV-v7/rwkv_v7_demo_rnn.py:25-27](), [RWKV-v7/rwkv_v7_demo_fast.py:5-7]()

## Running Your First Inference

### Quick Start Workflow

```mermaid
graph TB
    Start["Start"] --> SetPath["Set MODEL_PATH"]
    SetPath --> Config["Configure Model Parameters<br/>n_layer, n_embd, vocab_size"]
    Config --> LoadModel["Load Model Weights<br/>torch.load()"]
    LoadModel --> Tokenize["Tokenize Input<br/>RWKV_TOKENIZER.encode()"]
    Tokenize --> ChooseMode{"Choose Mode"}
    
    ChooseMode -->|GPT| GPTForward["model.forward(tokens)<br/>Parallel processing"]
    ChooseMode -->|RNN| RNNLoop["Loop: model.forward(token, state)<br/>Sequential processing"]
    ChooseMode -->|Fast| FastForward["model.forward(tokens, state)<br/>Hybrid processing"]
    
    GPTForward --> Softmax["F.softmax(logits)"]
    RNNLoop --> Softmax
    FastForward --> Softmax
    
    Softmax --> Sample["Sample next token<br/>temperature, top_p"]
    Sample --> Decode["Decode tokens<br/>RWKV_TOKENIZER.decode()"]
    Decode --> Display["Display Output"]
    Display --> End["End"]
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:387-407](), [RWKV-v7/rwkv_v7_demo_rnn.py:79-108](), [RWKV-v7/rwkv_v7_demo_fast.py:106-121]()

### Example 1: GPT Mode (Fastest for Single Inference)

GPT mode processes the sequence in parallel using the `RWKV7_OP` kernel.

```python
import torch
from RWKV_v7.rwkv_v7_demo import RWKV_TOKENIZER, RWKV7_OP

# Configuration for 0.1B model
MODEL_PATH = "RWKV-x070-World-0.1B-v2.8-20241210-ctx4096.pth"
n_layer = 12
n_embd = 768
DTYPE = torch.half

# Initialize tokenizer
tokenizer = RWKV_TOKENIZER("rwkv_vocab_v20230424.txt")

# Forward pass logic (Simplified from demo)
# The model uses RWKV7_OP(r, w, k, v, a, b) for parallel computation
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:25-38](), [RWKV-v7/rwkv_v7_demo.py:165-166]()

### Example 2: RNN Mode (Constant Memory Generation)

RNN mode updates a state tensor `[B, H, N, N]` at every step.

```python
from RWKV_v7.rwkv_v7_demo_rnn import RWKV_RNN, time_mixing

# RNN state is a list of tensors
# For each layer, it tracks [att_x_prev, att_kv, ffn_x_prev]
state = [None for _ in range(n_layer * 3)]

# The forward pass processes one token at a time
# x, state = model.forward(token, state)
```

**Sources:** [RWKV-v7/rwkv_v7_demo_rnn.py:79-108](), [RWKV-v7/rwkv_v7_demo_rnn.py:145-146]()

### Example 3: Fast Mode (Hybrid Strategy)

Fast mode uses `forward_seq` for prefilling and `forward_one` for generation.

```python
from RWKV_v7.rwkv_v7_demo_fast import RWKV_x070

model = RWKV_x070(args)
# Prefill prompt using parallel GPT mode
# out, state = model.forward(prompt_tokens, None)
# Generate next tokens using sequential RNN mode
# out, state = model.forward(next_token, state)
```

**Sources:** [RWKV-v7/rwkv_v7_demo_fast.py:106-121]()

## Tokenization Basics

The `RWKV_TOKENIZER` implements a greedy matching algorithm using a vocabulary file.

```mermaid
graph LR
    subgraph "RWKV_TOKENIZER Class"
        Init["__init__(file_name)"]
        Enc["encode(src: str)"]
        Dec["decode(tokens)"]
        Table["table: 2D list<br/>Fast matching"]
    end
    
    Init --> Table
    Enc --> Table
    Dec --> Idx2Token["idx2token dict"]
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:53-117]()

### Tokenizer Usage

```python
from rwkv_v7_demo import RWKV_TOKENIZER

tokenizer = RWKV_TOKENIZER("rwkv_vocab_v20230424.txt")

# Encoding
text = "Hello RWKV"
tokens = tokenizer.encode(text)

# Decoding
decoded = tokenizer.decode(tokens)
```

**Sources:** [RWKV-v7/rwkv_v7_demo.py:112-116](), [RWKV-v7/rwkv_v7_demo.py:129]()

## Model Configuration and Training

### Training RWKV-7 on MiniPile

The repository provides a reference implementation for training on the MiniPile dataset.

```bash
cd RWKV-v7/train_temp/ 

# 1. Prepare data and generate initial weights
sh ./demo-training-prepare.sh

# 2. Run training with DeepSpeed and PyTorch Lightning
sh ./demo-training-run.sh
```

**Sources:** [README.md:129-136](), [RWKV-v7/train_temp/README.md:26-34]()

### Important Training Guidelines

1. **Weight Decay:** Only apply weight decay to large matrix parameters (projections) like `emb.weight`, `receptance.weight`, `key.weight`, `value.weight`, and `head.weight`.
2. **LayerNorm:** Use PreLN `LayerNorm` instead of `RMSNorm` for better initial state stability.
3. **Initialization:** Use the specific RWKV-7 initialization strategies (e.g., `ortho_init`) for stability.

**Sources:** [README.md:47-50](), [RWKV-v7/train_temp/README.md:65-110](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:89-101]()

### Parameter Summary (1.5B Example)

| Component | Shape | WD? | Init |
|-----------|-------|-----|------|
| `emb.weight` | [65536, 2048] | Yes | Special |
| `att.receptance.weight` | [2048, 2048] | Yes | Special |
| `att.key.weight` | [2048, 2048] | Yes | Special |
| `att.value.weight` | [2048, 2048] | Yes | Special |
| `ffn.key.weight` | [8192, 2048] | Yes | Special |
| `head.weight` | [65536, 2048] | Yes | Special |

**Sources:** [RWKV-v7/train_temp/README.md:67-110]()

## Troubleshooting

### Common Issues

**CUDA Kernel Compilation:**
- Ensure `ninja` is installed and `nvcc` is in your path.
- RWKV-7 requires custom kernels like `wkv7` or `wind_backstepping`.

**VRAM Management:**
- The 0.1B model requires ~7G VRAM for training with default settings.
- For inference, `DTYPE = torch.half` is generally better than `bfloat16`.

**Sources:** [README.md:39](), [RWKV-v7/rwkv_v7_demo.py:38](), [RWKV-v7/train_temp/rwkv7_train_simplified.py:38]()

---

# Page: Training RWKV-v7

# Training RWKV-v7

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v5/compute_magic_prime.py](RWKV-v5/compute_magic_prime.py)
- [RWKV-v7/train_temp/demo-training-prepare-v7-pile.sh](RWKV-v7/train_temp/demo-training-prepare-v7-pile.sh)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run-v7-pile.sh](RWKV-v7/train_temp/demo-training-run-v7-pile.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/src/dataset.py](RWKV-v7/train_temp/src/dataset.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/src/trainer.py](RWKV-v7/train_temp/src/trainer.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



This page provides a complete walkthrough for training an RWKV-7 "Goose" model from scratch. It covers environment setup, data preparation using the "Magic Prime" shuffling method, weight initialization, training execution via PyTorch Lightning, and custom CUDA kernel integration.

## Overview

RWKV-7 training uses a reference implementation located in `RWKV-v7/train_temp/` that demonstrates the complete training pipeline with carefully configured parameter-specific initialization, learning rates, and weight decay settings. The architecture utilizes custom CUDA kernels (`rwkv7_clampw`, `rwkv7_cmix`, and `rwkv7_tmix`) to achieve high efficiency during both forward and backward passes.

The training process consists of two primary stages:
1.  **Stage 1 (Initialization)**: Generates initial model weights with proper "fancy" initialization.
2.  **Stage 3 (Training)**: Executes the actual training loop, loading the initialized weights or resuming from the latest checkpoint.

**Training Pipeline Overview**

```mermaid
graph TB
    Start["Start Training Process"]
    Env["Environment Setup<br/>PyTorch 2.5+, CUDA 12.x<br/>DeepSpeed 0.16.8<br/>PL 1.9.5"]
    
    Data["Data Preparation<br/>binidx format<br/>compute_magic_prime.py"]
    
    Prepare["demo-training-prepare.sh<br/>Stage 1: Init Model<br/>generate_init_weight()"]
    
    Train["demo-training-run.sh<br/>Stage 3: Train Loop<br/>MMapIndexedDataset"]
    
    Kernel["CUDA Compilation<br/>rwkv7_clampw.cu<br/>rwkv7_tmix_mix6.cu"]
    
    Monitor["Monitoring<br/>train_callback<br/>WandB / train_log.txt"]
    
    Start --> Env
    Env --> Data
    Data --> Prepare
    Prepare --> Train
    Train --> Kernel
    Kernel --> Monitor
```

Sources: [RWKV-v7/train_temp/train.py:49-58](), [RWKV-v7/train_temp/demo-training-run.sh:14-62](), [RWKV-v7/train_temp/src/model.py:39-88]()

## Prerequisites

### Environment Setup

The RWKV-7 training environment requires specific dependency versions for stability and compatibility. Note that `pytorch-lightning` is strictly pinned.

| Component | Version | Notes |
| :--- | :--- | :--- |
| Python | 3.10+ | Required for compatibility |
| PyTorch | 2.5+ | Tested with latest CUDA 12.x |
| PyTorch Lightning | 1.9.5 | **Strictly pinned**; newer versions have issues [RWKV-v7/train_temp/train.py:12]() |
| DeepSpeed | 0.16.8 | **Avoid 0.17.x** due to divergence bugs |
| Ninja | Latest | Required for JIT CUDA compilation [RWKV-v7/train_temp/src/model.py:39]() |

**Installation Commands**

```bash
pip install torch --upgrade
pip install pytorch-lightning==1.9.5 deepspeed wandb ninja --upgrade
```

Sources: [RWKV-v7/train_temp/train.py:12-14](), [RWKV-v7/train_temp/src/model.py:39-40]()

## Data Preparation

### Magic Prime Shuffling

RWKV-7 uses a deterministic shuffling algorithm based on a "Magic Prime" to ensure data is well-distributed across distributed nodes without needing a massive shuffle buffer.

1.  **Dataset Format**: Data must be in `binidx` format (binary token data + index file).
2.  **Magic Prime Calculation**: The `magic_prime` must be the largest `3n+2` prime smaller than `datalen/ctxlen - 1`.
3.  **Implementation**: The `MyDataset` class uses this prime to calculate the data offset `i` for each sample [RWKV-v7/train_temp/src/dataset.py:62-64]().

**Data Loading Architecture**

```mermaid
graph LR
    subgraph "Natural Language Space"
        TXT["Text Data"]
        TOK["Tokenizer"]
    end

    subgraph "Code Entity Space"
        BIN["MMapIndexedDataset<br/>(.bin / .idx)"]
        DS["MyDataset Class"]
        MP["magic_prime logic"]
    end

    TXT --> TOK
    TOK --> BIN
    BIN --> DS
    DS --> MP
    MP -->|"__getitem__"| BATCH["DataLoader Batch"]
```

Sources: [RWKV-v7/train_temp/src/dataset.py:26-72](), [RWKV-v5/compute_magic_prime.py:19-38]()

## Training Phase 1: Weight Initialization

### Stage 1 Execution

Initialization is handled by running `train.py` with `--train_stage 1`. This calls `generate_init_weight` to create a `rwkv-init.pth` file [RWKV-v7/train_temp/src/trainer.py:159-160]().

```bash
# Example from demo-training-prepare.sh
python train.py --train_stage 1 --n_layer 12 --n_embd 768 --vocab_size 65536 \
 --precision bf16 --strategy deepspeed_stage_2 --head_size 64
```

Sources: [RWKV-v7/train_temp/demo-training-prepare.sh:30-36](), [RWKV-v7/train_temp/src/trainer.py:159-164]()

## Training Phase 2: Model Training

### Stage 3 Training Loop

Stage 3 is the main training phase. The script automatically finds the latest checkpoint in the `proj_dir` to resume training [RWKV-v7/train_temp/train.py:111-132]().

**Key Training Parameters:**
*   `--micro_bsz`: Batch size per GPU [RWKV-v7/train_temp/train.py:33]().
*   `--ctx_len`: Sequence length [RWKV-v7/train_temp/train.py:27]().
*   `--grad_cp`: Gradient checkpointing (1 = save VRAM, 0 = faster) [RWKV-v7/train_temp/train.py:45]().
*   `--kernel`: Use `@rwkv3` for faster H100 kernels [RWKV-v7/train_temp/demo-training-run.sh:43]().

### Custom CUDA Kernels

RWKV-7 relies on specialized CUDA kernels for the `WKV` operation and channel mixing. These are loaded dynamically via `torch.utils.cpp_extension.load` [RWKV-v7/train_temp/src/model.py:39-57]().

| Kernel Name | Source Files | Purpose |
| :--- | :--- | :--- |
| `rwkv7_clampw` | `rwkv7_clampw.cu`, `.cpp` | Core WKV7 operation with clamping [RWKV-v7/train_temp/src/model.py:57]() |
| `rwkv7_cmix` | `rwkv7_cmix_bf16_v5.cu` | Optimized channel mixing [RWKV-v7/train_temp/src/model.py:86]() |
| `rwkv7_tmix` | `rwkv7_tmix_mix6_bf16_v5.cu` | Optimized time mixing [RWKV-v7/train_temp/src/model.py:118]() |

**Kernel Integration Diagram**

```mermaid
graph TB
    subgraph "PyTorch Model (src/model.py)"
        RWKV_T["RWKV_Tmix_x070 Class"]
        RWKV_C["RWKV_CMix_x070 Class"]
    end

    subgraph "CUDA Ops (Autograd Functions)"
        T_OP["_tmix_mix6_bf16_v5_jit"]
        C_OP["_CmixLayerV2Fn"]
        W_OP["RWKV7_CLAMPW_CUDA_OP"]
    end

    subgraph "C++/CUDA Source"
        T_CU["rwkv7_tmix_mix6_bf16_v5.cu"]
        C_CU["rwkv7_cmix_bf16_v5.cu"]
        W_CU["rwkv7_clampw.cu"]
    end

    RWKV_T --> T_OP
    RWKV_C --> C_OP
    T_OP --> T_CU
    C_OP --> C_CU
    T_OP --> W_OP
    W_OP --> W_CU
```

Sources: [RWKV-v7/train_temp/src/model.py:58-82](), [RWKV-v7/train_temp/src/model.py:90-114](), [RWKV-v7/train_temp/src/model.py:145-167]()

## Monitoring and Callbacks

The `train_callback` class handles logging, learning rate scheduling, and checkpointing [RWKV-v7/train_temp/src/trainer.py:13-157]().

### Learning Rate Schedule
The trainer implements a cosine decay schedule with a warmup phase [RWKV-v7/train_temp/src/trainer.py:26-46]().
*   **Warmup**: Linear increase over `warmup_steps`.
*   **Decay**: Cosine decay based on `my_exit_tokens`.

### Checkpointing
Checkpoints are saved every `epoch_save` epochs. The script saves the full `state_dict` unless DeepSpeed Stage 3 is used, in which case it uses `trainer.save_checkpoint` [RWKV-v7/train_temp/src/trainer.py:7-11]().

Sources: [RWKV-v7/train_temp/src/trainer.py:26-55](), [RWKV-v7/train_temp/src/trainer.py:130-147]()

## Troubleshooting

### Common Training Issues

*   **Launch Stuck**: Clean lock files in your `TORCH_EXTENSIONS_DIR` [RWKV-v7/train_temp/demo-training-run.sh:10]().
*   **VRAM Issues**: 
    *   Reduce `micro_bsz` [RWKV-v7/train_temp/train.py:33]().
    *   Enable `grad_cp=1` [RWKV-v7/train_temp/train.py:45]().
    *   Increase `head_chunk` (e.g., 4096 or 65536) to save VRAM on the LM head [RWKV-v7/train_temp/train.py:53]().
*   **Convergence/Loss Spikes**:
    *   Ensure `DeepSpeed` is version 0.16.8.
    *   Reduce `grad_clip` (default 1.0) to 0.2-0.5 for problematic samples [RWKV-v7/train_temp/train.py:47]().

Sources: [RWKV-v7/train_temp/demo-training-run.sh:10-42](), [RWKV-v7/train_temp/train.py:33-53]()

---

# Page: Training RWKV-v5

# Training RWKV-v5

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v5/cuda/wkv6state_cuda.cu](RWKV-v5/cuda/wkv6state_cuda.cu)
- [RWKV-v5/cuda/wkv6state_op.cpp](RWKV-v5/cuda/wkv6state_op.cpp)
- [RWKV-v5/demo-training-prepare.sh](RWKV-v5/demo-training-prepare.sh)
- [RWKV-v5/demo-training-run.sh](RWKV-v5/demo-training-run.sh)
- [RWKV-v5/demo.jsonl](RWKV-v5/demo.jsonl)
- [RWKV-v5/make_data.py](RWKV-v5/make_data.py)
- [RWKV-v5/src/dataset.py](RWKV-v5/src/dataset.py)
- [RWKV-v5/tokenizer/__init__.py](RWKV-v5/tokenizer/__init__.py)
- [RWKV-v5/tokenizer/rwkv_tokenizer.py](RWKV-v5/tokenizer/rwkv_tokenizer.py)
- [RWKV-v5/train.py](RWKV-v5/train.py)

</details>



This page provides a complete tutorial for training RWKV-v5 models from scratch using the demo scripts provided in the `RWKV-v5` directory. It covers data preparation, model initialization, and the multi-stage training process.

For conceptual information about the RWKV-v5 architecture, see [RWKV-v5](#3.3). For general training pipeline concepts, see [Training Pipeline](#4). For information about training other versions, see [Training RWKV-v7](#7.2).

## Overview

RWKV-v5 training follows a two-stage process:
1. **Preparation Stage** (`my_pile_stage=1`): Generates initial model weights (`rwkv-init.pth`) [RWKV-v5/demo-training-prepare.sh:32]()
2. **Training Stage** (`my_pile_stage=3`): Trains the model on data with automatic checkpoint management [RWKV-v5/demo-training-run.sh:47]()

The training scripts use PyTorch Lightning with DeepSpeed integration for efficient multi-GPU training [RWKV-v5/train.py:10-12](), [RWKV-v5/train.py:95-96](). RWKV-v5 supports multiple architectural variants including `x052` (final RWKV-5.2), `x060`, and `x070`, as well as experimental features like state-based training [RWKV-v5/train.py:74](), [RWKV-v5/train.py:22]().

## Training Workflow

```mermaid
graph TB
    subgraph "Prerequisites"
        Data["Download minipile<br/>1.5B tokens"]
        Env["Setup environment<br/>PyTorch, Lightning, DeepSpeed"]
    end
    
    subgraph "Stage 1: Preparation"
        PrepScript["demo-training-prepare.sh"]
        PrepRun["train.py<br/>--my_pile_stage 1"]
        InitWeight["rwkv-init.pth<br/>Initial weights"]
    end
    
    subgraph "Stage 2+: Training"
        TrainScript["demo-training-run.sh"]
        TrainRun["train.py<br/>--my_pile_stage 3"]
        CheckpointLoad["Load latest rwkv-*.pth"]
        TrainLoop["PyTorch Lightning<br/>Training Loop"]
        Checkpoint["Save rwkv-{epoch}.pth<br/>Every epoch_save epochs"]
    end
    
    Data --> PrepScript
    Env --> PrepScript
    PrepScript --> PrepRun
    PrepRun --> InitWeight
    
    InitWeight --> TrainScript
    TrainScript --> TrainRun
    TrainRun --> CheckpointLoad
    CheckpointLoad --> TrainLoop
    TrainLoop --> Checkpoint
    Checkpoint -.->|Continue training| CheckpointLoad
    
    style InitWeight fill:#f9f9f9
    style Checkpoint fill:#f9f9f9
```

**Sources:** [RWKV-v5/demo-training-prepare.sh:30-36](), [RWKV-v5/demo-training-run.sh:46-52](), [RWKV-v5/train.py:156-180]()

## Prerequisites

### Data Preparation

Download the minipile dataset (1,498,226,207 tokens, ~3GB):

```bash
mkdir -p data
wget --continue -O data/minipile.idx \
  https://huggingface.co/datasets/BlinkDL/minipile-tokenized/resolve/main/rwkv_vocab_v20230424/minipile.idx
wget --continue -O data/minipile.bin \
  https://huggingface.co/datasets/BlinkDL/minipile-tokenized/resolve/main/rwkv_vocab_v20230424/minipile.bin
```

The dataset uses binary indexed format (`.bin` + `.idx` files) for efficient random access during training [RWKV-v5/src/dataset.py:23-25](). You can also convert your own `.jsonl` data using `make_data.py` [RWKV-v5/make_data.py:110-115]().

### Environment Setup

Required dependencies:
- PyTorch (latest recommended)
- PyTorch Lightning (1.9.5 recommended, 2.x supported) [RWKV-v5/train.py:78-85]()
- DeepSpeed (latest recommended) [RWKV-v5/train.py:95-96]()
- CUDA toolkit for GPU acceleration

**Sources:** [RWKV-v5/demo-training-prepare.sh:8-11](), [RWKV-v5/train.py:91-97]()

## Stage 1: Initialization

### Running the Preparation Script

The preparation stage generates initial model weights with proper initialization:

```bash
#!/bin/bash
MODEL_TYPE="x052"  # x052 = RWKV-5.2 (final), x060, x070 also available
N_LAYER="12"
N_EMBD="768"
CTX_LEN="512"
PROJ_DIR="out/L${N_LAYER}-D${N_EMBD}-${MODEL_TYPE}"

python train.py --wandb "" --proj_dir $PROJ_DIR \
  --data_file "data/minipile" --data_type "binidx" --vocab_size 65536 \
  --my_testing $MODEL_TYPE \
  --ctx_len $CTX_LEN --my_pile_stage 1 --epoch_count 1 --epoch_begin 0 \
  --epoch_save 1 --weight_decay 0 --head_size_a 64 \
  --num_nodes 1 --micro_bsz 1 --n_layer $N_LAYER --n_embd $N_EMBD \
  --pre_ffn 0 --head_qk 0 --my_exit_tokens 1498226207 --magic_prime 2926181 \
  --lr_init 1e-5 --lr_final 1e-5 --warmup_steps 10 \
  --beta1 0.9 --beta2 0.99 --adam_eps 1e-8 --my_pile_edecay 0 \
  --accelerator cpu --devices 1 --precision bf16 \
  --strategy deepspeed_stage_2 --grad_cp 1
```

**Key Parameters:**
- `--my_pile_stage 1`: Signals preparation mode [RWKV-v5/train.py:57]()
- `--epoch_count 1`: Only runs one epoch to generate weights [RWKV-v5/train.py:30]()
- `--my_exit_tokens 1498226207`: Total tokens in minipile dataset [RWKV-v5/train.py:76]()
- `--magic_prime 2926181`: Largest `3n+2` prime < `(tokens/ctx_len) - 1` for data sampling [RWKV-v5/train.py:71]()

The script outputs `rwkv-init.pth` to `$PROJ_DIR/`.

**Sources:** [RWKV-v5/demo-training-prepare.sh:30-36](), [RWKV-v5/train.py:139-150]()

### Magic Prime Calculation

The `magic_prime` parameter is critical for deterministic data sampling [RWKV-v5/src/dataset.py:141-143](). You can calculate it using `make_data.py`:

```bash
python make_data.py your_data.jsonl 1 512
```

This script finds the largest `3n+2` prime smaller than `data_size // ctx_len - 1` [RWKV-v5/make_data.py:152-159]().

**Sources:** [RWKV-v5/make_data.py:152-160](), [RWKV-v5/src/dataset.py:53-56]()

## Stage 3: Training

### Running the Training Script

After initialization, run the main training script:

```bash
#!/bin/bash
MODEL_TYPE="x052"
N_LAYER="12"
N_EMBD="768"
CTX_LEN="512"
PROJ_DIR="out/L${N_LAYER}-D${N_EMBD}-${MODEL_TYPE}"

M_BSZ="16"        # Micro batch size per GPU (~9GB VRAM)
LR_INIT="6e-4"    # Initial learning rate
LR_FINAL="6e-5"   # Final learning rate
GRAD_CP=1         # Gradient checkpointing: 1=slower/save VRAM, 0=faster/more VRAM
EPOCH_SAVE=10     # Save every 10 epochs

N_NODE=1          # Number of nodes
GPU_PER_NODE=1    # GPUs per node
DS_BUCKET_MB=2    # DeepSpeed bucket size (2 for consumer GPUs, 200 for A100/H100)

python train.py --load_model "0" --wandb "Test" --proj_dir $PROJ_DIR \
  --my_testing $MODEL_TYPE \
  --ctx_len $CTX_LEN --my_pile_stage 3 --epoch_count 999999 --epoch_begin 0 \
  --data_file "data/minipile" --my_exit_tokens 1498226207 --magic_prime 2926181 \
  --num_nodes $N_NODE --micro_bsz $M_BSZ --n_layer $N_LAYER --n_embd $N_EMBD \
  --pre_ffn 0 --head_qk 0 \
  --lr_init $LR_INIT --lr_final $LR_FINAL --warmup_steps 10 \
  --beta1 0.9 --beta2 0.99 --adam_eps 1e-18 --my_pile_edecay 0 \
  --data_type "binidx" --vocab_size 65536 \
  --weight_decay 0.001 --epoch_save $EPOCH_SAVE --head_size_a 64 \
  --accelerator gpu --devices $GPU_PER_NODE --precision bf16 \
  --strategy deepspeed_stage_2 --grad_cp $GRAD_CP \
  --enable_progress_bar True --ds_bucket_mb $DS_BUCKET_MB
```

**Sources:** [RWKV-v5/demo-training-run.sh:46-52]()

### Automatic Checkpoint Management

The training script automatically manages checkpoints:

1. When `my_pile_stage >= 2`, it searches for existing checkpoints in `$PROJ_DIR` [RWKV-v5/train.py:156-157]().
2. Loads the latest `rwkv-{epoch}.pth` file [RWKV-v5/train.py:165-170]().
3. Continues training from that epoch [RWKV-v5/train.py:173-174]().
4. Falls back to `rwkv-init.pth` if no checkpoints exist [RWKV-v5/train.py:177-180]().

**Important:** Check the log for `### Loading rwkv-xxx.pth... ###` to verify which checkpoint is loaded [RWKV-v5/demo-training-run.sh:8]().

**Sources:** [RWKV-v5/train.py:156-180](), [RWKV-v5/demo-training-run.sh:6-9]()

## Training Components

```mermaid
graph TB
    subgraph "train.py Main Script"
        ArgParser["ArgumentParser<br/>Parse command line args"]
        ConfigSetup["Configuration Setup<br/>Set environment variables"]
        ModelInit["RWKV Model<br/>from src.model"]
        DatasetInit["MyDataset<br/>from src.dataset"]
        TrainerInit["PyTorch Lightning<br/>Trainer"]
    end
    
    subgraph "MyDataset (src/dataset.py)"
        DataType["data_type check<br/>binidx/numpy/utf-8"]
        BinIdx["MMapIndexedDataset<br/>.bin + .idx files"]
        Sampling["Data Sampling<br/>magic_prime hash"]
        GetItem["__getitem__<br/>Returns (x, y) tensors"]
    end
    
    subgraph "RWKV Model (src/model.py)"
        Embedding["Embedding Layer"]
        Blocks["n_layer Blocks<br/>TimeMix + ChannelMix"]
        Head["Output Head<br/>ln_out + head"]
        Forward["forward()<br/>RNN or GPT mode"]
    end
    
    subgraph "Training Loop"
        Callback["train_callback<br/>LR schedule, checkpointing"]
        Optimizer["AdamW Optimizer<br/>Layerwise LR"]
        GradAccum["Gradient Accumulation<br/>DeepSpeed"]
        SaveCheckpoint["Save rwkv-{epoch}.pth<br/>Every epoch_save epochs"]
    end
    
    subgraph "CUDA Kernels"
        WKV6["WKV6 CUDA<br/>wkv6_cuda.cu"]
        WKV6State["WKV6State CUDA<br/>wkv6state_cuda.cu"]
        Bindings["C++ Bindings<br/>wkv6state_op.cpp"]
    end
    
    ArgParser --> ConfigSetup
    ConfigSetup --> ModelInit
    ConfigSetup --> DatasetInit
    ConfigSetup --> TrainerInit
    
    DataType --> BinIdx
    BinIdx --> Sampling
    Sampling --> GetItem
    DatasetInit --> GetItem
    
    ModelInit --> Embedding
    Embedding --> Blocks
    Blocks --> Head
    Blocks --> Forward
    
    TrainerInit --> Callback
    TrainerInit --> Optimizer
    TrainerInit --> GradAccum
    Callback --> SaveCheckpoint
    
    Forward --> WKV6
    Forward --> WKV6State
    WKV6 --> Bindings
    WKV6State --> Bindings
    
    style BinIdx fill:#f9f9f9
    style SaveCheckpoint fill:#f9f9f9
    style WKV6State fill:#f9f9f9
```

**Sources:** [RWKV-v5/train.py:16-87](), [RWKV-v5/src/dataset.py:14-100](), [RWKV-v5/cuda/wkv6state_cuda.cu:7-9](), [RWKV-v5/cuda/wkv6state_op.cpp:14-17]()

## Configuration Reference

### Model Architecture Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--n_layer` | 6 | Number of transformer blocks [RWKV-v5/train.py:35]() |
| `--n_embd` | 512 | Embedding dimension [RWKV-v5/train.py:36]() |
| `--dim_att` | 0 | Attention dimension (0 = auto = n_embd) [RWKV-v5/train.py:37]() |
| `--dim_ffn` | 0 | FFN dimension (0 = auto = 3.5x n_embd) [RWKV-v5/train.py:38]() |
| `--head_size_a` | 64 | Head size for multi-head attention [RWKV-v5/train.py:67]() |
| `--head_size_divisor` | 8 | Divisor for head size calculation [RWKV-v5/train.py:68]() |
| `--my_testing` | x052 | Model variant: x052/x060/x070 [RWKV-v5/train.py:74]() |

**Sources:** [RWKV-v5/train.py:35-42](), [RWKV-v5/train.py:67-74]()

### Training Hyperparameters

| Parameter | Recommended | Description |
|-----------|-------------|-------------|
| `--ctx_len` | 512-2048 | Context length (must match magic_prime calculation) [RWKV-v5/train.py:28]() |
| `--micro_bsz` | 12-16 | Batch size per GPU [RWKV-v5/train.py:34]() |
| `--lr_init` | 6e-4 | Initial learning rate (smaller for larger models) [RWKV-v5/train.py:44]() |
| `--lr_final` | 1e-5 | Final learning rate [RWKV-v5/train.py:45]() |
| `--warmup_steps` | -1 | LR warmup steps [RWKV-v5/train.py:46]() |
| `--beta1` | 0.9 | Adam beta1 [RWKV-v5/train.py:47]() |
| `--beta2` | 0.99 | Adam beta2 (use 0.95 if training spikes) [RWKV-v5/train.py:48]() |
| `--adam_eps` | 1e-8 | Adam epsilon [RWKV-v5/train.py:49]() |
| `--weight_decay` | 0 | Weight decay [RWKV-v5/train.py:52]() |
| `--grad_cp` | 0 | Gradient checkpointing (1 saves VRAM) [RWKV-v5/train.py:50]() |
| `--grad_clip` | 1.0 | Gradient clipping value [RWKV-v5/train.py:54]() |

**Sources:** [RWKV-v5/train.py:28-54](), [RWKV-v5/demo-training-run.sh:24-33]()

### Data and Stage Parameters

| Parameter | Description |
|-----------|-------------|
| `--data_file` | Path to dataset (without .bin/.idx extension) [RWKV-v5/train.py:24]() |
| `--data_type` | binidx, numpy, utf-8, uint16, dummy [RWKV-v5/train.py:25]() |
| `--vocab_size` | 65536 for RWKV tokenizer, 0 for auto [RWKV-v5/train.py:26]() |
| `--my_pile_stage` | 1=prepare, 3=training [RWKV-v5/train.py:57]() |
| `--my_pile_version` | 1=single file, 2=multi-file list [RWKV-v5/train.py:56]() |
| `--magic_prime` | Large prime for deterministic sampling [RWKV-v5/train.py:71]() |
| `--my_exit_tokens` | Total tokens to train on before exiting [RWKV-v5/train.py:76]() |
| `--train_type` | "" for normal, "states" for state training [RWKV-v5/train.py:22]() |

**Sources:** [RWKV-v5/train.py:22-76](), [RWKV-v5/src/dataset.py:18-70]()

## Training Stages and Data Flow

```mermaid
graph LR
    subgraph "my_pile_stage=1: Preparation"
        Stage1Init["Initialize model<br/>generate_init_weight()"]
        Stage1Save["Save rwkv-init.pth"]
    end
    
    subgraph "my_pile_stage=3: Training"
        Stage3Load["Load latest checkpoint<br/>or rwkv-init.pth"]
        Stage3Train["Train loop<br/>epoch_steps per epoch"]
        Stage3Save["Save rwkv-{epoch}.pth<br/>every epoch_save"]
        Stage3Continue["Continue or exit<br/>based on my_exit_tokens"]
    end
    
    subgraph "Data Loading"
        MMapData["MMapIndexedDataset<br/>Memory-mapped .bin file"]
        HashSample["Hash-based sampling<br/>(magic_prime * ii^3) % prime"]
        GetTokens["Extract ctx_len+1 tokens"]
        ReturnBatch["Return (x[:-1], y[1:])"]
    end
    
    Stage1Init --> Stage1Save
    Stage1Save --> Stage3Load
    Stage3Load --> Stage3Train
    Stage3Train --> Stage3Save
    Stage3Save --> Stage3Continue
    Stage3Continue -.->|Continue| Stage3Train
    
    Stage3Train --> MMapData
    MMapData --> HashSample
    HashSample --> GetTokens
    GetTokens --> ReturnBatch
    ReturnBatch --> Stage3Train
    
    style Stage1Save fill:#f9f9f9
    style Stage3Save fill:#f9f9f9
```

**Sources:** [RWKV-v5/train.py:156-180](), [RWKV-v5/src/dataset.py:120-152]()

## State-Based Training

RWKV-v5 supports state-based training mode using the `wkv6state` CUDA kernel [RWKV-v5/cuda/wkv6state_op.cpp:14-17](), which maintains recurrent states during training:

### Enabling State Training

Set `--train_type "states"` when launching training [RWKV-v5/train.py:22](). This sets the `RWKV_TRAIN_TYPE` environment variable [RWKV-v5/train.py:122]().

### State Initialization

If a state file exists, it will be loaded into the model [RWKV-v5/train.py:283-288]():

```python
state_file = f"{args.proj_dir}/rwkv-init-state.pth"
if os.path.isfile(state_file):
    state_dict = torch.load(state_file, map_location="cpu")
    for k in state_dict:
        load_dict[k] = state_dict[k]
```

**Sources:** [RWKV-v5/train.py:22](), [RWKV-v5/train.py:122](), [RWKV-v5/train.py:283-288]()

### WKV6State CUDA Kernel

The state-based kernel (`wkv6state_cuda.cu`) maintains per-head state tensors:

| Component | Description |
|-----------|-------------|
| `kernel_forward` | Forward pass with state update [RWKV-v5/cuda/wkv6state_cuda.cu:7-65]() |
| `kernel_backward_111` | Backward pass for r, k, v, u, state gradients [RWKV-v5/cuda/wkv6state_cuda.cu:68-188]() |
| `kernel_backward_222` | Backward pass for w gradients [RWKV-v5/cuda/wkv6state_cuda.cu:191-292]() |
| State shape | `[B, H, N, N]` where B=batch, H=heads, N=head_size [RWKV-v5/cuda/wkv6state_cuda.cu:15]() |

**Sources:** [RWKV-v5/cuda/wkv6state_cuda.cu:7-292](), [RWKV-v5/cuda/wkv6state_op.cpp:5-13]()

## Monitoring Training

### Training Output

The training script prints detailed configuration at startup [RWKV-v5/train.py:189-211]():

```
############################################################################
#
# RWKV-5 BF16 on 1x1 GPU, bsz 1x1x16=16, deepspeed_stage_2 with grad_cp
#
# Data = data/minipile (binidx), ProjDir = out/L12-D768-x052
#
# Epoch = 0 to 999998, save every 10 epoch
#
# Each "epoch" = 40320 steps, 645120 samples, 330301440 tokens
#
# Model = 12 n_layer, 768 n_embd, 512 ctx_len
#
# Adam = lr 0.0006 to 6e-05, warmup 10 steps, beta (0.9, 0.99), eps 1e-18
#
############################################################################
```

**Sources:** [RWKV-v5/train.py:189-211]()

### Checkpoint Files

Training produces the following files in `$PROJ_DIR`:

| File | Purpose |
|------|---------|
| `rwkv-init.pth` | Initial model weights from stage 1 [RWKV-v5/demo-training-prepare.sh:32]() |
| `rwkv-init-state.pth` | Initial state (if using state training) [RWKV-v5/train.py:283]() |
| `rwkv-{epoch}.pth` | Checkpoint saved every `epoch_save` epochs [RWKV-v5/train.py:32]() |
| `vocab.json` | Vocabulary mapping (for text data types) [RWKV-v5/src/dataset.py:92-93]() |

**Sources:** [RWKV-v5/train.py:156-180](), [RWKV-v5/src/dataset.py:92-93]()

### Wandb Integration

Enable Weights & Biases logging by setting the project name [RWKV-v5/train.py:19]():

```bash
python train.py --wandb "MyProject" # ... other args
```

**Sources:** [RWKV-v5/train.py:19]()

## Model Variants

### Available Architectures

| Variant | Description |
|---------|-------------|
| `x052` | RWKV-5.2 (final) [RWKV-v5/demo-training-run.sh:12]() |
| `x060` | RWKV-6.0 [RWKV-v5/demo-training-run.sh:13]() |
| `x070` | RWKV-7.0 (latest) [RWKV-v5/demo-training-run.sh:13]() |

Set via `--my_testing` parameter [RWKV-v5/train.py:74]().

**Sources:** [RWKV-v5/train.py:74](), [RWKV-v5/demo-training-run.sh:12-14]()

### FFN Dimension Scaling

The FFN dimension is automatically calculated based on the model type [RWKV-v5/train.py:126-129]():

```python
if '-f4' in os.environ["RWKV_MY_TESTING"]:
    args.dim_ffn = int((args.n_embd * 4) // 32 * 32)
else:
    args.dim_ffn = int((args.n_embd * 3.5) // 32 * 32)  # default = 3.5x
```

**Sources:** [RWKV-v5/train.py:126-129]()

## Troubleshooting

### Out of VRAM

If you encounter memory issues, try the following [RWKV-v5/demo-training-run.sh:30-33]():
1. Reduce `--micro_bsz` [RWKV-v5/train.py:34]()
2. Enable gradient checkpointing: `--grad_cp 1` [RWKV-v5/train.py:50]()
3. Use a smaller `--ds_bucket_mb` [RWKV-v5/train.py:61]()

**Sources:** [RWKV-v5/train.py:34-61](), [RWKV-v5/demo-training-run.sh:30-33]()

### Memory Optimization

1. **DeepSpeed Stage 2**: Recommended for multi-GPU setups [RWKV-v5/demo-training-run.sh:52]().
2. **Precision**: Use `bf16` for stable training on Ampere+ GPUs [RWKV-v5/train.py:83]().
3. **Bucket Size**: Set `--ds_bucket_mb 2` for consumer GPUs, `200` for datacenter GPUs [RWKV-v5/demo-training-run.sh:44]().

**Sources:** [RWKV-v5/train.py:83](), [RWKV-v5/demo-training-run.sh:44-52]()

---

# Page: Inference Examples

# Inference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RWKV-v4neo/chat.py](RWKV-v4neo/chat.py)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/math_demo/run.py](RWKV-v4neo/math_demo/run.py)
- [RWKV-v4neo/math_demo/rwkv-200.pth](RWKV-v4neo/math_demo/rwkv-200.pth)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/rwkv_v7_demo_fast.py](RWKV-v7/rwkv_v7_demo_fast.py)
- [RWKV-v7/rwkv_v7_demo_rnn.py](RWKV-v7/rwkv_v7_demo_rnn.py)
- [RWKV-v7/rwkv_vocab_v20230424.txt](RWKV-v7/rwkv_vocab_v20230424.txt)

</details>



## Purpose and Scope

This document provides practical examples and technical details for running inference with RWKV models. It covers model configuration, weight loading, tokenization, and text generation across different architectural versions (v4neo and v7). The guide explains the implementation of both sequential RNN mode and parallel GPT mode for prefilling.

Sources: [RWKV-v4neo/run.py:1-6](), [RWKV-v7/rwkv_v7_demo.py:1-19]()

## Inference Architecture and Data Flow

RWKV inference bridges the gap between traditional RNN hidden state management and Transformer-like parallel processing.

### System Entity Mapping
The following diagram maps natural language concepts to specific code entities within the inference pipeline.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Prompt["User Prompt (String)"]
        GenText["Generated Text (String)"]
        Params["Sampling Parameters (Temp, Top-p)"]
    end

    subgraph "Code Entity Space (System Names)"
        Tokenizer["RWKV_TOKENIZER (v7) / TOKENIZER (v4neo)"]
        ModelRNN["RWKV_RNN Class"]
        Forward["model.forward() / forward_seq()"]
        Sampler["sample_logits() Function"]
        StateObj["state (List[Tensor] or Tensor)"]
    end

    Prompt -->|encode| Tokenizer
    Tokenizer -->|token_ids| Forward
    Params --> Sampler
    Forward -->|logits| Sampler
    Sampler -->|next_token| GenText
    Forward <-->|updates| StateObj
```

Sources: [RWKV-v4neo/run.py:133-146](), [RWKV-v7/rwkv_v7_demo_rnn.py:51-108](), [RWKV-v7/rwkv_v7_demo_rnn.py:170-193]()

### Inference Data Flow (RNN Mode)

```mermaid
sequenceDiagram
    participant U as User/Script
    participant T as Tokenizer
    participant M as RWKV_RNN
    participant S as State Management

    U->>T: encode(prompt)
    T-->>U: token_list
    loop Prefill Phase
        U->>M: forward(token, state)
        M->>S: Read/Write Hidden State
        M-->>U: logits (ignored until last)
    end
    loop Generation Phase
        U->>U: sample_logits(logits)
        U->>T: decode(token)
        U->>M: forward(sampled_token, state)
        M->>S: Update state[i]
        M-->>U: next_logits
    end
```

Sources: [RWKV-v4neo/run.py:186-206](), [RWKV-v7/rwkv_v7_demo_rnn.py:285-337]()

## Model Configuration

Before initializing the model, specific hyperparameters must be defined to match the weights file.

### Configuration Parameters by Version

| Parameter | RWKV-v4neo | RWKV-v7 |
| :--- | :--- | :--- |
| `n_layer` | Number of blocks [RWKV-v4neo/run.py:67]() | Number of blocks [RWKV-v7/rwkv_v7_demo.py:28]() |
| `n_embd` | Embedding width [RWKV-v4neo/run.py:68]() | Embedding width [RWKV-v7/rwkv_v7_demo.py:29]() |
| `vocab_size` | Typically 50277 [RWKV-v4neo/run.py:70]() | Typically 65536 [RWKV-v7/rwkv_v7_demo.py:35]() |
| `head_size` | N/A | Typically 64 [RWKV-v7/rwkv_v7_demo.py:40]() |
| `FLOAT_MODE` | fp16, fp32, bf16 [RWKV-v4neo/run.py:24]() | half, bfloat16 [RWKV-v7/rwkv_v7_demo.py:38]() |

### Implementation Detail: RWKV-v7 State Initialization
In RWKV-v7, the state is a list of tensors containing the previous x, the KV state, and the FFN previous x for each layer.

```python
# State structure for v7
state = [None for _ in range(args.n_layer * 3)]
for i in range(args.n_layer):
    state[i*3+0] = torch.zeros(args.n_embd, device="cuda") # att_x_prev
    state[i*3+1] = torch.zeros((n_head, head_size, head_size), device="cuda") # att_kv
    state[i*3+2] = torch.zeros(args.n_embd, device="cuda") # ffn_x_prev
```

Sources: [RWKV-v7/rwkv_v7_demo_fast.py:108-112]()

## Tokenization Examples

RWKV uses custom tokenizers depending on the model version. RWKV-v7 utilizes `RWKV_TOKENIZER` which includes optimized table lookups for fast matching.

### Fast Tokenization (v7)
The `RWKV_TOKENIZER` class in `rwkv_v7_demo.py` precomputes tables for byte-level matching.

```python
tokenizer = RWKV_TOKENIZER("rwkv_vocab_v20230424.txt")
tokens = tokenizer.encode("Hello RWKV!")
# [34041, 14614, 55231, 34]
```

Sources: [RWKV-v7/rwkv_v7_demo.py:53-129]()

### Pile Tokenizer (v4neo)
The v4neo models often use the Pile tokenizer based on `transformers.PreTrainedTokenizerFast`.

```python
from src.utils import TOKENIZER
tokenizer = TOKENIZER(["20B_tokenizer.json", "20B_tokenizer.json"])
ctx = tokenizer.tokenizer.encode("In a shocking finding")
```

Sources: [RWKV-v4neo/src/utils.py:16-26](), [RWKV-v4neo/run.py:145-146]()

## Generation Modes

### Sequential RNN Mode
This mode is memory-efficient (O(1) memory with respect to sequence length) and is used for autoregressive generation.

```python
# From rwkv_v7_demo_rnn.py
for token in tokenizer.encode(prompt):
    out, state = model.forward(token, state)

for i in range(LENGTH_PER_TRIAL):
    token = sample_logits(out, TEMPERATURE, TOP_P)
    print(tokenizer.decode([token]), end="", flush=True)
    out, state = model.forward(token, state)
```

Sources: [RWKV-v7/rwkv_v7_demo_rnn.py:285-337]()

### Parallel GPT Mode (Prefilling)
Used in `rwkv_v7_demo.py` to process long prompts quickly by using parallel matrix operations before switching to sequential generation.

```python
# GPT mode processing in v7
def forward(self, tokens):
    # tokens is a list/tensor of multiple tokens
    # uses RWKV7_OP which calls CUDA kernels for parallel WKV
    y = RWKV7_OP(r, w, k, v, a, b) 
```

Sources: [RWKV-v7/rwkv_v7_demo.py:135-166](), [RWKV-v7/rwkv_v7_demo.py:244-270]()

## Specialized Inference Examples

### Mathematical Reasoning
The repository includes a specialized demo for mathematical equations using a 6-layer RWKV model trained for arithmetic.

```python
# math_demo/run.py
equation = "4.2379*564.778-1209.01"
context = "\n" + equation.strip() + "="
for token in tokenizer.encode(context):
    out, state = model.forward(token, state)
# Autoregressive generation of the result
```

Sources: [RWKV-v4neo/math_demo/run.py:11-15](), [RWKV-v4neo/math_demo/run.py:135-148]()

### Chatbot Interface
The `chat.py` script implements a state-saving mechanism to handle multi-turn conversations efficiently.

```python
def save_all_stat(srv, name, last_out):
    n = f'{name}_{srv}'
    all_state[n] = {
        'out': last_out,
        'rnn': copy.deepcopy(current_state),
        'token': copy.deepcopy(model_tokens)
    }
```

Sources: [RWKV-v4neo/chat.py:163-169]()

## Performance Optimization

### CUDA Kernels
For high-performance inference, custom CUDA kernels (e.g., `wkv7.cu`) are loaded via `torch.utils.cpp_extension`. These kernels fuse the recurrence into a single operation.

```cpp
// wkv7.cu forward kernel
for (int _t = 0; _t < T; _t++) {
    // state update: s = s * w + k * v + sa * b
    // output calculation: y += s * r
}
```

Sources: [RWKV-v7/cuda/wkv7.cu:20-49](), [RWKV-v7/rwkv_v7_demo.py:135-140]()

### Precision and JIT
- **Precision**: `torch.half` (FP16) is recommended for speed on GPU [RWKV-v7/rwkv_v7_demo.py:38]().
- **JIT**: `torch.jit.script_method` is used extensively in v4neo to optimize CPU and GPU execution [RWKV-v4neo/src/model_run.py:22-24]().

Sources: [RWKV-v4neo/run.py:28](), [RWKV-v7/rwkv_v7_demo_rnn.py:19-21]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [RWKV-v5/demo-training-prepare-v7-pile.sh](RWKV-v5/demo-training-prepare-v7-pile.sh)
- [RWKV-v5/demo-training-run-v7-pile.sh](RWKV-v5/demo-training-run-v7-pile.sh)

</details>



## Purpose and Scope

This page provides essential information for developers who want to work on the RWKV codebase, contribute improvements, or build custom implementations. It covers the development environment setup, dependency requirements, build processes, and community contribution guidelines.

For detailed information about specific aspects of development:
- Build requirements and CUDA compilation: see [Build and Dependencies](#8.1)
- Codebase organization and file structure: see [Repository Structure](#8.2)
- Training setup and configuration: see [Training Pipeline](#4)
- Model implementations: see [Model Implementations](#3)

## License and Contribution Model

The RWKV project operates under an open-source model with clear licensing and governance:

### License

RWKV is licensed under **Apache License 2.0**, providing permissive terms for use, modification, and distribution. The full license text is available in [LICENSE:1-202]().

**Key permissions:**
- Commercial use allowed
- Modification and distribution permitted
- Patent grant included
- No warranty provided (AS-IS basis)

### Governance

RWKV is a **Linux Foundation AI project**, ensuring:
- Totally free and open development [README.md:15]()
- Community-driven evolution
- Production deployment in major platforms (Windows & Office) [README.md:15]()

### Project Status

```mermaid
graph LR
    subgraph "Project Governance"
        LF["Linux Foundation AI<br/>Project Oversight"]
        Community["RWKV Community<br/>9k+ Discord Members"]
        BlinkDL["BlinkDL (Lead)<br/>Core Development"]
    end
    
    subgraph "Contribution Channels"
        Discord["Discord Server<br/>discord.gg/bDSBUMeFpc"]
        GitHub["GitHub Repository<br/>github.com/BlinkDL/RWKV-LM"]
        Twitter["Twitter Updates<br/>@BlinkDL_AI"]
        Website["RWKV Website<br/>rwkv.com<br/>90+ Papers"]
    end
    
    LF --> BlinkDL
    BlinkDL --> Community
    Community --> Discord
    Community --> GitHub
    Community --> Twitter
    Community --> Website
```

**Sources:** [README.md:1-24]()

## Development Environment Setup

### Supported Python Versions

**Recommended:** Python 3.10+ [README.md:95]()

### Critical Dependency Versions

The RWKV training pipeline has **strict version requirements** to ensure stability and performance:

| Dependency | Version | Status | Notes |
|------------|---------|--------|-------|
| PyTorch | 2.5+ | Required | Use CUDA 12.1+ build [README.md:95,102]() |
| PyTorch Lightning | 1.9.5 | **PINNED** | Exact version required [README.md:95,410]() |
| DeepSpeed | 0.16.8 | Recommended | **Avoid 0.17.x** - causes divergence [README.md:97]() |
| CUDA Toolkit | 12.4+ | Required | For kernel compilation [README.md:95]() |
| Ninja | Latest | Recommended | Fast parallel compilation [README.md:103]() |

**Critical Warnings:**
1. **DeepSpeed 0.17.x has known bugs** causing worse loss or divergence during training [README.md:97]()
2. PyTorch Lightning must be exactly 1.9.5 - other versions cause compatibility issues [README.md:95,410]()
3. Torch 2.x + DeepSpeed combination has "weird bugs" affecting model performance [README.md:410]()

### Installation Commands

```bash
# Install PyTorch with CUDA support (not limited to cu121)
pip install torch --upgrade --extra-index-url https://download.pytorch.org/whl/cu121

# Install exact versions of Lightning and DeepSpeed
pip install pytorch-lightning==1.9.5 deepspeed==0.16.8 ninja --upgrade

# Optional: Install monitoring tools
pip install wandb --upgrade
```

**Sources:** [README.md:95-103]()

### Environment Configuration

```mermaid
graph TB
    subgraph "Python Environment"
        Python["Python 3.10+"]
        PyTorch["PyTorch 2.5+<br/>CUDA 12.1+"]
        Lightning["Lightning 1.9.5<br/>(EXACT VERSION)"]
        DeepSpeed["DeepSpeed 0.16.8<br/>(AVOID 0.17.x)"]
    end
    
    subgraph "Build Tools"
        CUDA["CUDA Toolkit 12.4+<br/>nvcc compiler"]
        Ninja["Ninja Build<br/>Parallel compilation"]
        CPPExtension["torch.utils.cpp_extension<br/>JIT loading"]
    end
    
    subgraph "Optional Tools"
        WandB["Weights & Biases<br/>Experiment tracking"]
        Git["Git<br/>Version control"]
    end
    
    Python --> PyTorch
    PyTorch --> Lightning
    PyTorch --> DeepSpeed
    PyTorch --> CPPExtension
    
    CUDA --> CPPExtension
    Ninja --> CPPExtension
    
    Lightning --> WandB
```

**Sources:** [README.md:95-103,410]()

## CUDA Kernel Compilation

RWKV relies on custom CUDA kernels for efficient WKV operations. These kernels are compiled at runtime using PyTorch's JIT compilation system.

### Compilation Architecture

```mermaid
graph TB
    subgraph "Source Files"
        CUDASource["wkv7_cuda.cu<br/>CUDA kernel implementation"]
        CPPBinding["wkv7_op.cpp<br/>PyTorch binding layer"]
        Macros["Compile-time macros<br/>_C_, _CHUNK_LEN_"]
    end
    
    subgraph "Compilation Process"
        LoadExtension["load_inline()<br/>torch.utils.cpp_extension"]
        NVCCCompiler["NVCC Compiler<br/>CUDA device code"]
        CPPCompiler["C++ Compiler<br/>Host code"]
        LibraryReg["TORCH_LIBRARY<br/>Operator registration"]
    end
    
    subgraph "Runtime Integration"
        AutogradFunc["Autograd Function<br/>Custom forward/backward"]
        TorchOps["torch.ops.wind_backstepping<br/>Callable operations"]
        ModelLayer["RWKV Model Layers<br/>Time-mixing blocks"]
    end
    
    CUDASource --> LoadExtension
    CPPBinding --> LoadExtension
    Macros --> LoadExtension
    
    LoadExtension --> NVCCCompiler
    LoadExtension --> CPPCompiler
    
    NVCCCompiler --> LibraryReg
    CPPCompiler --> LibraryReg
    
    LibraryReg --> TorchOps
    TorchOps --> AutogradFunc
    AutogradFunc --> ModelLayer
```

**Sources:** [RWKV-v5/cuda/wkv7_cuda.cu:1-139](), [RWKV-v5/cuda/wkv7_op.cpp:1-30]()

### Compile-Time Configuration

CUDA kernels use template parameters for optimization:

| Macro | Purpose | Example Values | Impact |
|-------|---------|----------------|--------|
| `_C_` | Head dimension size | 64, 96, 128 | Memory layout, unrolling |
| `_CHUNK_LEN_` | Chunk size for state saving | 64, 128, 256 | Checkpointing frequency |

These macros are injected during compilation and allow the CUDA compiler to optimize for specific configurations [RWKV-v5/cuda/wkv7_cuda.cu:11,44]().

### Kernel Registration

CUDA operations are registered with PyTorch using the `TORCH_LIBRARY` macro:

```cpp
TORCH_LIBRARY(wind_backstepping, m) {
    m.def("forward(...)");
    m.def("backward(...)");
}
```

This creates callable operations accessible via `torch.ops.wind_backstepping.forward()` and `torch.ops.wind_backstepping.backward()` [RWKV-v5/cuda/wkv7_op.cpp:21-29]().

**Sources:** [RWKV-v5/cuda/wkv7_cuda.cu:1-139](), [RWKV-v5/cuda/wkv7_op.cpp:1-30]()

## Version-Specific Development Guidelines

### RWKV-7 as Reference Implementation

**RWKV-7 is the canonical reference implementation** for development and should be used as the baseline for any new work [README.md:27]().

```mermaid
graph LR
    subgraph "Reference Implementation"
        TrainTemp["RWKV-v7/train_temp/<br/>Complete training code<br/>Several hundred lines"]
        DemoScripts["demo-training-*.sh<br/>Prepare & Run scripts"]
        InitWeights["rwkv-init.pth<br/>Initialized weights"]
    end
    
    subgraph "Key Properties"
        Scalable["Readily scalable<br/>Tested 0.1-2.9B"]
        Stable["Spike-free training<br/>Verified stable"]
        PerParam["Per-parameter configs<br/>Init/LR/WD settings"]
    end
    
    subgraph "Implementation Constraints"
        NoSimpleLayer["No simple RWKV-7 layer<br/>Requires full context"]
        HyperDependent["Hyperparameter dependent<br/>Must preserve settings"]
        TaskAdaptation["For new tasks<br/>Study train_temp code"]
    end
    
    TrainTemp --> Scalable
    TrainTemp --> Stable
    TrainTemp --> PerParam
    
    PerParam --> NoSimpleLayer
    NoSimpleLayer --> HyperDependent
    HyperDependent --> TaskAdaptation
```

**Important constraints:**
- RWKV-7 cannot be extracted as a simple "layer" module because proper initialization and hyperparameters are integral to its design [README.md:33-35]()
- Different init/weight decay/learning rate for each parameter is required for stability [README.md:31]()
- FLA RWKV-7 implementations are not yet aligned with reference and will have degraded performance [README.md:29]()

**Sources:** [README.md:27-35]()

### Development Workflow by Version

```mermaid
graph TB
    subgraph "RWKV-7 Development"
        V7Start["Start: train_temp/<br/>reference code"]
        V7Modify["Modify for task<br/>Preserve hyperparameters"]
        V7Test["Test stability<br/>Verify spike-free"]
    end
    
    subgraph "RWKV-5/6 Development"
        V5Start["Start: RWKV-v5/<br/>with --my_testing flag"]
        V5Configure["x060 or x070 variant"]
        V5Train["Standard training<br/>pipeline"]
    end
    
    subgraph "RWKV-4neo Development"
        V4Start["Start: RWKV-v4neo/<br/>production code"]
        V4Features["Multi-head WKV5<br/>JIT compilation"]
        V4Deploy["Deploy to production"]
    end
    
    V7Start --> V7Modify
    V7Modify --> V7Test
    
    V5Start --> V5Configure
    V5Configure --> V5Train
    
    V4Start --> V4Features
    V4Features --> V4Deploy
```

**Sources:** [README.md:27-35,176](), [RWKV-v7/README.md:1-14]()

## Testing and Verification

### Loss Validation

RWKV training includes reference loss curves for validation. The output should match these patterns:

**Expected RWKV-7 loss progression (MiniPile):**
```
Step  Loss     Perplexity  LR         Timestamp
0     4.875856 131.0863   0.00059975 2025-04-24 02:23:42
1     4.028621 56.1834    0.00059899 2025-04-24 02:28:16
2     3.801625 44.7739    0.00059773 2025-04-24 02:32:51
...
11    3.295895 27.0016    0.00056441 2025-04-24 03:14:01
```

The loss curve should be "spike-free" with smooth convergence [README.md:115-127,200-201]().

### Verification Procedures

```mermaid
graph TB
    subgraph "Training Verification"
        CheckLoss["Check train_log.txt<br/>Compare to reference"]
        ValidateSmooth["Validate smoothness<br/>No spikes or divergence"]
        MonitorWandB["Monitor WandB<br/>Real-time metrics"]
    end
    
    subgraph "Model Verification"
        CrossValidate["verify.py<br/>Cross-validate implementations"]
        RNNvsGPT["Compare RNN vs GPT mode<br/>Same outputs"]
        StateConsistency["State consistency<br/>Across tokens"]
    end
    
    subgraph "Output Validation"
        LoadCheckpoint["Load checkpoint<br/>rwkv-*.pth"]
        InferenceTest["Run inference<br/>Multiple modes"]
        SamplingTest["Test sampling<br/>Generation quality"]
    end
    
    CheckLoss --> ValidateSmooth
    ValidateSmooth --> MonitorWandB
    
    CrossValidate --> RNNvsGPT
    RNNvsGPT --> StateConsistency
    
    LoadCheckpoint --> InferenceTest
    InferenceTest --> SamplingTest
```

**Key verification steps:**
1. **Loss validation:** Compare `train_log.txt` against reference curves [README.md:115-127]()
2. **Cross-implementation validation:** Use verification scripts to ensure RNN and GPT modes produce identical outputs
3. **Checkpoint validation:** Ensure model can load and run inference successfully
4. **State consistency:** Verify RNN state propagation maintains numerical stability

**Sources:** [README.md:115-127,200-201]()

### Common Issues and Debugging

**Training spikes (RWKV-6 and earlier):**
- Use `--adam_eps 1e-18` for numerical stability [README.md:269]()
- Set `--beta2 0.95` if spikes occur [README.md:271]()
- Apply `--warmup_steps 20` with modified warmup schedule [README.md:273]()
- Consider upgrading to RWKV-7 (inherently spike-free) [README.md:200,265]()

**DeepSpeed issues:**
- Avoid DeepSpeed 0.17.x - known to cause divergence [README.md:97]()
- Use 0.16.8 or try `--layerwise_lr 0` as potential fix [README.md:97]()

**CUDA compilation issues:**
- Ensure CUDA toolkit matches PyTorch CUDA version
- Check that `ninja` is installed for fast compilation [README.md:103]()
- Verify environment variable `CUDA_HOME` is set correctly

**Sources:** [README.md:97,200,265-275]()

## Repository Structure Overview

The RWKV repository is organized by version, with each version in its own directory. Developers should respect the `.gitignore` settings which exclude large data files and build artifacts [ .gitignore:1-143]().

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>Main documentation"]
        LICENSE["LICENSE<br/>Apache 2.0"]
        GITIGNORE[".gitignore<br/>Excluded files"]
    end
    
    subgraph "Version Directories"
        V7["RWKV-v7/<br/>Latest 'Goose' version<br/>Inference demos"]
        V5["RWKV-v5/<br/>Training scripts<br/>WKV6 & WKV7 kernels"]
        V4neo["RWKV-v4neo/<br/>Production version<br/>WKV5 multi-head"]
        V4["RWKV-v4/<br/>Legacy reference"]
    end
    
    subgraph "Shared Components"
        Tokenizer["rwkv_vocab_v20230424.txt<br/>Vocabulary file"]
        Images["*.png<br/>Documentation images"]
        Research["Research/<br/>Papers and experiments"]
    end
    
    README -.documents.-> V7
    README -.documents.-> V5
    
    V7 --> Tokenizer
    V5 --> Tokenizer
```

For detailed information about directory organization and file purposes, see [Repository Structure](#8.2).

**Sources:** [README.md:1-658](), [.gitignore:1-143]()

## Contributing to RWKV

### Community Engagement

The RWKV project welcomes contributions and maintains active community channels:

**Primary channels:**
- **Discord:** 9k+ members, active discussions [README.md:7]()
  - Server: https://discord.gg/bDSBUMeFpc
  - Ask for advice on upgrades, implementation questions
  - Get help from the community
  
- **GitHub:** Issue tracking, pull requests
  - Main repository: https://github.com/BlinkDL/RWKV-LM
  - 400+ related projects [README.md:71]()
  
- **Twitter:** Latest news and updates [README.md:5]()
  - Follow: @BlinkDL_AI

### Contribution Types

```mermaid
graph LR
    subgraph "Code Contributions"
        Kernels["CUDA Kernel<br/>Optimizations"]
        Models["Model<br/>Implementations"]
        Training["Training<br/>Infrastructure"]
    end
    
    subgraph "Documentation"
        Wiki["Wiki Pages<br/>Technical docs"]
        Examples["Example Code<br/>Tutorials"]
        Papers["Research Papers<br/>rwkv.com"]
    end
    
    subgraph "Community Projects"
        Inference["Inference Engines<br/>Various platforms"]
        Applications["Applications<br/>GUI, Server, etc"]
        Tools["Tools & Utilities<br/>Data processing"]
    end
```

**Popular community projects:**
- RWKV-Runner: GUI application [README.md:61]()
- ai00_server: Inference server [README.md:63]()
- RWKV-PEFT: LoRA and state tuning [README.md:67,317]()
- RWKV-RLHF: Reinforcement learning [README.md:69]()
- RWKV.cpp: Fast CPU/GPU inference [README.md:315]()
- Vision-RWKV: Vision models [README.md:307]()
- Diffusion-RWKV: Diffusion models [README.md:309]()

**Sources:** [README.md:5-24,61-72,305-327]()

### Getting Help

When working on RWKV:

1. **Review reference implementations** first, especially RWKV-7 train_temp/ [README.md:27]()
2. **Check Discord** for similar questions and discussions [README.md:17]()
3. **Ask the community** for advice on upgrading models or implementations [README.md:17]()
4. **Study existing projects** - 400+ RWKV repositories available [README.md:71,305]()
5. **Funding:** Support for the project can be provided via Ko-fi [ .github/FUNDING.yml:1]().

### Best Practices

1. **Use reference implementations** as baseline [README.md:27]()
2. **Maintain version compatibility** - especially dependency versions [README.md:95-97]()
3. **Validate against reference losses** when training [README.md:115-127]()
4. **Document hyperparameter choices** - critical for reproducibility
5. **Test across modes** - verify both RNN and GPT modes when applicable
6. **Preserve numerical stability** - use float32 for state when needed [README.md:207]()

**Sources:** [README.md:27-35,95-127,207]()

## Advanced Development Topics

### Parameter-Specific Configuration

RWKV-7 requires careful parameter-specific settings for optimal performance. Each parameter type has designated initialization, learning rate multipliers, and weight decay settings:

**Example parameter configuration (1.5B model):**

| Parameter Type | Shape | Learning Rate | Weight Decay | Initialization |
|---------------|--------|---------------|--------------|----------------|
| `emb.weight` | [65536, 2048] | 1x | Yes | See code |
| `blocks.*.att.w0` | [1, 1, 2048] | 2x | No | See code |
| `blocks.*.att.output.weight` | [2048, 2048] | 1x | Yes | Zero |
| `blocks.*.ffn.value.weight` | [2048, 8192] | 1x | Yes | Zero |
| `blocks.*.ln*.weight` | [2048] | 1x | No | 1 or special |

Full parameter table in [README.md:130-174]().

### Custom CUDA Kernel Development

When developing custom CUDA kernels:

1. **Use compile-time templates** for optimization (`_C_`, `_CHUNK_LEN_`) [RWKV-v5/cuda/wkv7_cuda.cu:11]()
2. **Implement both forward and backward** kernels [RWKV-v5/cuda/wkv7_cuda.cu:10,54]()
3. **Use shared memory** for thread communication [RWKV-v5/cuda/wkv7_cuda.cu:15]()
4. **Handle chunk-based state saving** for gradient checkpointing [RWKV-v5/cuda/wkv7_cuda.cu:44-50]()
5. **Register with TORCH_LIBRARY** for PyTorch integration [RWKV-v5/cuda/wkv7_op.cpp:21-24]()
6. **Test numerical stability** - use float32 for accumulations

**Sources:** [RWKV-v5/cuda/wkv7_cuda.cu:1-139](), [RWKV-v5/cuda/wkv7_op.cpp:1-30]()

### Training Script Development

When creating training scripts:

```mermaid
graph TB
    subgraph "Preparation Phase"
        GenerateInit["demo-training-prepare.sh<br/>Generate rwkv-init.pth<br/>Single epoch initialization"]
        ValidateData["Validate data files<br/>.bin + .idx format"]
        ComputeMagic["Compute magic_prime<br/>For dataset size"]
    end
    
    subgraph "Training Phase"
        LoadInit["demo-training-run.sh<br/>Load rwkv-init.pth<br/>or latest checkpoint"]
        ConfigHyperparams["Set hyperparameters<br/>LR schedule, batch size<br/>Weight decay, etc"]
        Monitor["Monitor training<br/>train_log.txt, WandB"]
    end
    
    subgraph "Validation"
        CheckLoss["Compare loss curve<br/>to reference"]
        SaveCheckpoints["Save periodic checkpoints<br/>rwkv-*.pth"]
    end
    
    GenerateInit --> ValidateData
    ValidateData --> ComputeMagic
    ComputeMagic --> LoadInit
    
    LoadInit --> ConfigHyperparams
    ConfigHyperparams --> Monitor
    
    Monitor --> CheckLoss
    CheckLoss --> SaveCheckpoints
```

**Key script components:**
1. **Prepare script:** Generates initial weights, requires CPU-only, single epoch [RWKV-v5/demo-training-prepare-v7-pile.sh:1-29]()
2. **Run script:** Loads initialization and trains with full configuration [RWKV-v5/demo-training-run-v7-pile.sh:1-47]()
3. **Magic prime calculation:** Essential for deterministic shuffling [README.md:184-192]()
4. **Exit tokens:** Defines total training duration [README.md:184-192]()

**Sources:** [RWKV-v5/demo-training-prepare-v7-pile.sh:1-29](), [RWKV-v5/demo-training-run-v7-pile.sh:1-47](), [README.md:184-192]()

## Development Checklist

Before submitting changes or deploying modifications:

- [ ] Environment uses correct dependency versions (Lightning 1.9.5, DeepSpeed 0.16.8)
- [ ] CUDA kernels compile successfully with target configuration
- [ ] Training produces spike-free loss curves matching reference
- [ ] Both RNN and GPT modes verified for consistency (if applicable)
- [ ] State propagation maintains numerical stability (float32 where needed)
- [ ] Parameter-specific configurations preserved (init, LR, weight decay)
- [ ] Code tested with reference implementation as baseline
- [ ] Changes documented with clear comments and citations
- [ ] Community notified on Discord for significant changes

**Sources:** [README.md:27-35,95-127,200-275]()

---

# Page: Build and Dependencies

# Build and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [RWKV-v4neo/20B_tokenizer.json](RWKV-v4neo/20B_tokenizer.json)
- [RWKV-v4neo/cuda/wkv_cuda.cu](RWKV-v4neo/cuda/wkv_cuda.cu)
- [RWKV-v4neo/cuda/wkv_op.cpp](RWKV-v4neo/cuda/wkv_op.cpp)
- [RWKV-v4neo/src/__init__.py](RWKV-v4neo/src/__init__.py)
- [RWKV-v5/cuda/wkv5_cuda.cu](RWKV-v5/cuda/wkv5_cuda.cu)
- [RWKV-v5/cuda/wkv5_op.cpp](RWKV-v5/cuda/wkv5_op.cpp)
- [RWKV-v5/demo-training-prepare-v7-pile.sh](RWKV-v5/demo-training-prepare-v7-pile.sh)
- [RWKV-v5/demo-training-run-v7-pile.sh](RWKV-v5/demo-training-run-v7-pile.sh)
- [RWKV-v5/requirements.txt](RWKV-v5/requirements.txt)
- [RWKV-v5/src/__init__.py](RWKV-v5/src/__init__.py)
- [RWKV-v5/src/binidx.py](RWKV-v5/src/binidx.py)
- [RWKV-v5/src/utils.py](RWKV-v5/src/utils.py)
- [RWKV-v7/train_temp/cuda/wkv7_cuda.cu](RWKV-v7/train_temp/cuda/wkv7_cuda.cu)
- [RWKV-v7/train_temp/cuda/wkv7_op.cpp](RWKV-v7/train_temp/cuda/wkv7_op.cpp)
- [RWKV-v7/train_temp/requirements.txt](RWKV-v7/train_temp/requirements.txt)
- [RWKV-v7/train_temp/src/__init__.py](RWKV-v7/train_temp/src/__init__.py)
- [RWKV-v7/train_temp/src/binidx.py](RWKV-v7/train_temp/src/binidx.py)

</details>



This document covers the build requirements, dependency versions, and environment setup needed to train and run RWKV models. It includes information on framework dependencies, CUDA compilation toolchain, and data handling requirements.

For information on training configuration and hyperparameters, see [Training Configuration](#4.5). For repository structure and organization, see [Repository Structure](#8.2).

---

## Overview

The RWKV codebase requires a specific stack of dependencies due to its reliance on custom CUDA kernels and distributed training infrastructure. The build process involves both Python package installation and runtime compilation of CUDA extensions using PyTorch's JIT compilation mechanism.

**Critical Version Requirements:**
- PyTorch Lightning **must be 1.9.5** (pinned) [RWKV-v5/requirements.txt:2](), [RWKV-v7/train_temp/requirements.txt:2]()
- DeepSpeed **0.16.8 recommended** (avoid 0.17.x)
- PyTorch 2.x with CUDA support [RWKV-v5/requirements.txt:1]()
- Python 3.10+

---

## Core Framework Dependencies

### PyTorch Stack

```mermaid
graph TB
    Python["Python 3.10+"]
    PyTorch["PyTorch 2.x<br/>CUDA 11.x/12.x"]
    Lightning["PyTorch Lightning 1.9.5<br/>(PINNED VERSION)"]
    DeepSpeed["DeepSpeed 0.16.8<br/>(avoid 0.17.x)"]
    
    Python --> PyTorch
    PyTorch --> Lightning
    Lightning --> DeepSpeed
    
    PyTorch --> CUDAExt["torch.utils.cpp_extension<br/>JIT Compilation"]
    CUDAExt --> CustomOps["Custom CUDA Operators<br/>wkv4/wkv5/wkv7"]
```

### Installation Requirements

The repository specifies minimal requirements for training different versions of the model.

**Version Requirements Table:**

| Package | Version | Notes |
|---------|---------|-------|
| `torch` | Latest 2.x | Base framework [RWKV-v5/requirements.txt:1]() |
| `pytorch-lightning` | **1.9.5** | Must be exactly this version for training scripts [RWKV-v5/requirements.txt:2]() |
| `deepspeed` | 0.16.8 | Version 0.17.x is reported to cause divergence [RWKV-v5/requirements.txt:3]() |
| `ninja` | latest | Required for JIT CUDA kernel compilation |
| `numpy` | latest | Required for `binidx` data handling [RWKV-v7/train_temp/src/binidx.py:3]() |

### Critical Version Warnings

**DeepSpeed 0.17.x Issue:**
The community and maintainers have noted that DeepSpeed 0.17.x may lead to worse loss or divergence during training. Using version 0.16.8 is the established stable baseline for RWKV training.

**PyTorch Lightning Pinning:**
The codebase is heavily integrated with PyTorch Lightning 1.9.5. Training scripts like `train.py` in the v5 and v7 directories rely on the specific API surface of this version.

Sources: [RWKV-v5/requirements.txt:1-4](), [RWKV-v7/train_temp/requirements.txt:1-4]()

---

## CUDA Compilation Toolchain

### Required Components

```mermaid
graph LR
    subgraph "CUDA Toolchain"
        CUDA["CUDA Toolkit"]
        NVCC["nvcc compiler"]
    end
    
    subgraph "Build Tools"
        Ninja["Ninja Build System"]
        CPP["C++ Compiler<br/>(gcc/g++)"]
    end
    
    subgraph "PyTorch Integration"
        TorchExt["torch/extension.h"]
        TorchLib["TORCH_LIBRARY"]
    end
    
    CUDA --> NVCC
    Ninja --> TorchExt
    CPP --> TorchExt
    NVCC --> TorchExt
    
    TorchExt --> TorchLib
    
    TorchLib --> WKVOps["WKV CUDA Operators<br/>wkv_op.cpp / wkv7_op.cpp"]
```

### CUDA Kernel Files

The repository contains multiple CUDA kernel implementations that are compiled at runtime or during installation. These kernels implement the core WKV (Weighted Key-Value) operation which is the bottleneck of the architecture.

| Component | File Path | Description |
|-----------|-----------|-------------|
| **RWKV-v4neo CUDA** | `RWKV-v4neo/cuda/wkv_cuda.cu` | Implements `kernel_forward` and `kernel_backward` for v4 [RWKV-v4neo/cuda/wkv_cuda.cu:7-119]() |
| **RWKV-v4neo Binding** | `RWKV-v4neo/cuda/wkv_op.cpp` | PyBind11 and Torch Library bindings for v4 [RWKV-v4neo/cuda/wkv_op.cpp:13-21]() |
| **RWKV-v7 CUDA** | `RWKV-v7/train_temp/cuda/wkv7_cuda.cu` | Implements `forward_kernel` and `backward_kernel` for v7 [RWKV-v7/train_temp/cuda/wkv7_cuda.cu:10-130]() |
| **RWKV-v7 Binding** | `RWKV-v7/train_temp/cuda/wkv7_op.cpp` | Torch Library bindings for v7 "wind_backstepping" [RWKV-v7/train_temp/cuda/wkv7_op.cpp:21-29]() |

### Implementation Details

The CUDA kernels utilize advanced features for performance:
- **BFloat16 Support**: v7 kernels use `__nv_bfloat16` (aliased as `bf`) for high-performance training on Ampere+ GPUs [RWKV-v7/train_temp/cuda/wkv7_op.cpp:2-3]().
- **Shared Memory**: v7 kernels use shared memory arrays for `q`, `k`, `w`, `a`, and `b` to reduce global memory access [RWKV-v7/train_temp/cuda/wkv7_cuda.cu:15]().
- **Tiling/Chunking**: The v7 backward pass uses `_CHUNK_LEN_` for state management [RWKV-v7/train_temp/cuda/wkv7_cuda.cu:136]().

Sources: [RWKV-v4neo/cuda/wkv_cuda.cu:1-134](), [RWKV-v7/train_temp/cuda/wkv7_cuda.cu:1-139]()

---

## Data Dependencies: BinIdx Format

RWKV training typically uses the `binidx` format for efficient data loading. This requires `numpy` and specific handling of memory-mapped files.

```mermaid
graph LR
    RawData["Raw Text/Tokens"]
    BinFile["Dataset (.bin)"]
    IdxFile["Index (.idx)"]
    MMap["MMapIndexedDataset"]
    
    RawData --> BinFile
    RawData --> IdxFile
    BinFile --> MMap
    IdxFile --> MMap
    MMap --> Trainer["RWKV Trainer"]
```

### MMapIndexedDataset Implementation
The `MMapIndexedDataset` class in `binidx.py` manages large datasets by memory-mapping the `.bin` and `.idx` files [RWKV-v7/train_temp/src/binidx.py:46](). 

- **Index File**: Contains a magic header `MMIDIDX\x00\x00`, versioning, and data type codes [RWKV-v7/train_temp/src/binidx.py:48-62]().
- **Data Types**: Supports multiple numpy types including `uint8`, `int32`, `int64`, and `float` [RWKV-v7/train_temp/src/binidx.py:23-32]().
- **Efficiency**: Uses `np.memmap` to allow random access to gigabyte-scale datasets without loading them entirely into RAM [RWKV-v7/train_temp/src/binidx.py:126-193]().

Sources: [RWKV-v7/train_temp/src/binidx.py:1-214]()

---

## Build Configuration for Training

Training runs are typically initiated via shell scripts that configure the environment and call `train.py`.

### Training Setup Example (RWKV-v7)
The `demo-training-run-v7-pile.sh` script demonstrates the required parameters for a build/run:

```bash
# Model Configuration
MODEL_TYPE="x070"
N_LAYER="12"
N_EMBD="768"
CTX_LEN="4096"

# Hardware/Build Configuration
M_BSZ="30" # Micro-batch size
GPU_PER_NODE=8
DS_BUCKET_MB=200 # DeepSpeed bucket size for A100/H100
PRECISION="bf16" # Recommended precision
STRATEGY="deepspeed_stage_2"
```

### Key Build Parameters in `train.py`:
- `--data_type "binidx"`: Specifies the use of the MMapIndexedDataset [RWKV-v5/demo-training-run-v7-pile.sh:44]().
- `--precision bf16`: Sets the numerical precision for both PyTorch and custom CUDA kernels [RWKV-v5/demo-training-run-v7-pile.sh:46]().
- `--grad_cp 1`: Enables gradient checkpointing to save VRAM at the cost of speed [RWKV-v5/demo-training-run-v7-pile.sh:30]().

Sources: [RWKV-v5/demo-training-run-v7-pile.sh:1-47](), [RWKV-v5/demo-training-prepare-v7-pile.sh:1-29]()

---

## Hardware Requirements

| Component | Requirement |
|-----------|-------------|
| **GPU** | NVIDIA GPU with CUDA support (Ampere+ recommended for `bf16`) |
| **VRAM** | 10GB+ for small models, 80GB (A100/H100) for large-scale training [RWKV-v5/demo-training-run-v7-pile.sh:22]() |
| **Storage** | Significant space for `binidx` datasets (e.g., Pile 20B requires ~660GB for `.bin`) [RWKV-v5/demo-training-prepare-v7-pile.sh:7]() |

---

## License and Distribution

The project is distributed under the **Apache License 2.0**. This allows for free use, reproduction, and distribution, provided that the terms (including attribution and notice retention) are met [LICENSE:1-128]().

Sources: [LICENSE:1-201]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [RWKV-v1/src/__init__.py](RWKV-v1/src/__init__.py)
- [RWKV-v1/src/model.py](RWKV-v1/src/model.py)
- [RWKV-v1/src/trainer.py](RWKV-v1/src/trainer.py)
- [RWKV-v1/src/utils.py](RWKV-v1/src/utils.py)
- [RWKV-v1/train.py](RWKV-v1/train.py)
- [RWKV-v2-RNN/enwik8-vocab.json](RWKV-v2-RNN/enwik8-vocab.json)
- [RWKV-v2-RNN/run.py](RWKV-v2-RNN/run.py)
- [RWKV-v2-RNN/src/model_run.py](RWKV-v2-RNN/src/model_run.py)
- [RWKV-v2-RNN/train.py](RWKV-v2-RNN/train.py)
- [RWKV-v3/src/model_run.py](RWKV-v3/src/model_run.py)
- [RWKV-v3/src/trainer.py](RWKV-v3/src/trainer.py)
- [RWKV-v3/train.py](RWKV-v3/train.py)
- [RWKV-v5/demo-training-prepare-v7-pile.sh](RWKV-v5/demo-training-prepare-v7-pile.sh)
- [RWKV-v5/demo-training-run-v7-pile.sh](RWKV-v5/demo-training-run-v7-pile.sh)
- [RWKV-v6/README.md](RWKV-v6/README.md)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)

</details>



This document explains the organization of the RWKV-LM repository codebase, including the directory layout, version-specific folders, and key file locations. Understanding this structure is essential for navigating the codebase, locating specific implementations, and contributing to the project.

## Overview

The RWKV-LM repository is organized around multiple versions of the RWKV architecture, with each major version (v1 through v7) maintained in separate directories. The repository structure supports parallel development and allows users to work with different RWKV versions simultaneously while sharing common infrastructure components.

**Key Organizational Principles:**
- **Version isolation:** Each major RWKV version has its own directory (e.g., `RWKV-v7`, `RWKV-v5`).
- **Training/inference separation:** Training code (typically using PyTorch Lightning) and inference demos (standalone scripts) are clearly separated.
- **CUDA kernel co-location:** Custom CUDA kernels (WKV5/6/7) live alongside the Python code they support.
- **Reference implementation prioritization:** The latest version (`RWKV-v7`) serves as the canonical reference for state-of-the-art performance.

Sources: [README.md:1-17](), [README.md:106-117]()

## Top-Level Directory Structure

```mermaid
graph TB
    subgraph "RWKV-LM Repository Root"
        README["README.md<br/>Main documentation"]
        LICENSE["LICENSE<br/>Apache 2.0"]
        GITIGNORE[".gitignore<br/>Excludes data/models/logs"]
        
        subgraph "Version Directories"
            V7["RWKV-v7/<br/>Latest 'Goose' release"]
            V5["RWKV-v5/<br/>Includes v6 and x070 variants"]
            V3["RWKV-v3/<br/>Legacy transformer-style training"]
            V2["RWKV-v2-RNN/<br/>Early RNN implementation"]
            V1["RWKV-v1/<br/>Original research code"]
        end
        
        subgraph "Documentation & Assets"
            IMAGES["*.png<br/>Architecture diagrams"]
            MD8["RWKV-8.md<br/>Future directions"]
        end
    end
    
    README --> V7
    README --> V5
    README --> MD8
```

| Directory | Purpose | Status |
|-----------|---------|--------|
| `RWKV-v7/` | Latest RWKV-7 "Goose" implementation. Contains reference training and inference. | **Active (Reference)** |
| `RWKV-v5/` | RWKV-5 and RWKV-6 "Eagle/Finch". Also contains training logic for x070 variants. | **Active** |
| `RWKV-v3/` | Legacy implementation using a more standard Transformer-like training loop. | Legacy |
| `RWKV-v2-RNN/` | Early pure-RNN implementation for character-level models. | Legacy |
| `RWKV-v1/` | Original research implementation. | Legacy |

Sources: [README.md:1-100](), [.gitignore:1-10](), [RWKV-v6/README.md:1-2]()

## RWKV-v7 Directory

RWKV-v7 is the current reference implementation, containing the "Goose" architecture which features meta-in-context learning via in-context gradient descent.

```mermaid
graph LR
    subgraph "RWKV-v7/"
        subgraph "Inference Demos"
            V7_DEMO_GPT["rwkv_v7_demo.py<br/>GPT parallel mode"]
            V7_DEMO_RNN["rwkv_v7_demo_rnn.py<br/>RNN sequential mode"]
            V7_DEMO_FAST["rwkv_v7_demo_fast.py<br/>Hybrid mode (fastest)"]
            V7_NUMPY["rwkv_v7_numpy.py<br/>Pure numpy implementation"]
        end
        
        subgraph "Training Reference"
            V7_TRAIN_DIR["train_temp/<br/>Reference training code"]
        end
    end
```

**Key Files:**

| File | Purpose | Line Reference |
|------|---------|----------------|
| `rwkv_v7_demo.py` | GPT-style parallel inference for fast prompt processing. | [README.md:108]() |
| `rwkv_v7_demo_rnn.py` | RNN-style sequential inference with constant VRAM and O(1) per-token complexity. | [README.md:110]() |
| `rwkv_v7_demo_fast.py` | Hybrid mode providing the fastest execution for both context and generation. | [README.md:112]() |
| `rwkv_v7_numpy.py` | Simplified implementation for understanding the math without deep framework dependencies. | [README.md:17]() |

### Training Directory (`train_temp/`)

This subdirectory contains the canonical RWKV-7 training reference. It is optimized for stability (spike-free) and scalability.

- `rwkv7_train_simplified.py`: A standalone, simplified training script using custom CUDA kernels for the `WindBackstepping` operation [RWKV-v7/train_temp/rwkv7_train_simplified.py:38-64]().
- `demo-training-prepare.sh`: Script to generate the initial weight file (`rwkv-init.pth`) [RWKV-v7/train_temp/README.md:31]().
- `demo-training-run.sh`: Script to execute the training process using PyTorch Lightning and DeepSpeed [RWKV-v7/train_temp/README.md:34]().

Sources: [README.md:39-45](), [RWKV-v7/train_temp/README.md:1-55]()

## RWKV-v5 & v6 Directory

The `RWKV-v5/` directory serves as the hub for both RWKV-5 ("Eagle") and RWKV-6 ("Finch"). Training for RWKV-6 is enabled by passing the `--my_testing "x060"` flag to the `train.py` script within this folder.

**Key Components:**
- `train.py`: The primary training entry point using PyTorch Lightning.
- `src/model.py`: Core model definition including `RWKV_Tmix_x052` and `RWKV_Tmix_x060`.
- `cuda/`: Contains the WKV5 and WKV6 kernels (`wkv5_cuda.cu`, `wkv6_cuda.cu`).
- `demo-training-run-v7-pile.sh`: A script within the v5 directory that demonstrates training the `x070` (v7) model on the Pile dataset [RWKV-v5/demo-training-run-v7-pile.sh:12-46]().

Sources: [RWKV-v6/README.md:1-2](), [RWKV-v5/demo-training-run-v7-pile.sh:1-46]()

## Legacy Implementations (v1, v2, v3)

These directories reflect the evolution of the RWKV architecture:

### RWKV-v3
Uses a GPT-like structure (`GPT` class) but replaces standard attention with `RWKV_TimeMix` [RWKV-v3/src/model_run.py:124-140]().
- `src/model_run.py`: Implements both `RWKV_GPT` for parallel processing and `RWKV_RNN` for sequential processing [RWKV-v3/src/model_run.py:124-181]().
- `src/trainer.py`: A custom `Trainer` class managing the training loop and exponential LR decay [RWKV-v3/src/trainer.py:49-134]().

### RWKV-v2-RNN
Focuses on the recurrent aspect.
- `run.py`: Inference script supporting both CPU and CUDA devices [RWKV-v2-RNN/run.py:41-58]().
- `src/model_run.py`: Defines the `RWKV_RNN` class which manages hidden states manually for inference [RWKV-v2-RNN/run.py:14-58]().

Sources: [RWKV-v3/train.py:15-17](), [RWKV-v2-RNN/run.py:1-15](), [RWKV-v1/train.py:1-10]()

## Shared Components and Conventions

### Model and Trainer Logic
Across versions, the `src/` directory typically contains:
- `model.py`: The architecture definition (Classes like `Block`, `RWKV_TimeMix`, `RWKV_ChannelMix`).
- `trainer.py`: Training logic, often wrapping PyTorch Lightning or custom loops.
- `utils.py`: Dataset loading (`Dataset` class) and tokenization [RWKV-v3/src/utils.py:1-17]().

### CUDA Kernel Organization
Custom kernels are essential for the linear complexity of the WKV operation. They are usually organized as:
- `.cu` files: The raw CUDA/C++ implementation of the forward and backward passes.
- `.cpp` files: PyTorch bindings using `torch.utils.cpp_extension`.

For example, RWKV-v7 uses `wind_backstepping` kernels loaded dynamically:
[RWKV-v7/train_temp/rwkv7_train_simplified.py:37-38]()

### Data Handling
- `binidx` format: Used for efficient training on large datasets like the Pile.
- `MyDataset` / `Dataset` class: Handles memory-mapped data loading to minimize RAM usage during training [RWKV-v3/src/trainer.py:17-53]().

Sources: [RWKV-v7/train_temp/rwkv7_train_simplified.py:35-64](), [RWKV-v3/src/trainer.py:83-100]()

## Gitignored Artifacts

The repository excludes several types of files to maintain a clean source tree:
- `*.pth`: Model weight checkpoints [ .gitignore:3]().
- `data/`: Local copies of training datasets [ .gitignore:8]().
- `wandb/`: Local telemetry from Weights & Biases [ .gitignore:7]().
- `*log/`: Training and execution logs [ .gitignore:10]().
- `__pycache__/`: Compiled Python bytecode [ .gitignore:15]().

Sources: [.gitignore:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v4neo/cuda/wkv5_cuda.cu](RWKV-v4neo/cuda/wkv5_cuda.cu)
- [RWKV-v4neo/cuda/wkv5_op.cpp](RWKV-v4neo/cuda/wkv5_op.cpp)
- [RWKV-v4neo/img_demoAE.py](RWKV-v4neo/img_demoAE.py)
- [RWKV-v4neo/run.py](RWKV-v4neo/run.py)
- [RWKV-v4neo/src/dataset.py](RWKV-v4neo/src/dataset.py)
- [RWKV-v4neo/src/model.py](RWKV-v4neo/src/model.py)
- [RWKV-v4neo/src/model_run.py](RWKV-v4neo/src/model_run.py)
- [RWKV-v4neo/src/utils.py](RWKV-v4neo/src/utils.py)
- [RWKV-v4neo/verify.py](RWKV-v4neo/verify.py)
- [RWKV-v5/cuda/wkv6_cuda.cu](RWKV-v5/cuda/wkv6_cuda.cu)
- [RWKV-v5/cuda/wkv6_op.cpp](RWKV-v5/cuda/wkv6_op.cpp)
- [RWKV-v5/src/model.py](RWKV-v5/src/model.py)
- [RWKV-v7/README.md](RWKV-v7/README.md)
- [RWKV-v7/cuda/wkv7.cu](RWKV-v7/cuda/wkv7.cu)
- [RWKV-v7/cuda/wkv7_op.cpp](RWKV-v7/cuda/wkv7_op.cpp)
- [RWKV-v7/misc/lambada_test.jsonl](RWKV-v7/misc/lambada_test.jsonl)
- [RWKV-v7/rwkv_v7_demo.py](RWKV-v7/rwkv_v7_demo.py)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)
- [RWKV-v8/README.md](RWKV-v8/README.md)

</details>



This page provides definitions and implementation details for core concepts, architectural components, and repository-specific jargon used throughout the RWKV-LM codebase.

## Core Architectural Terms

### RWKV
The name of the architecture, derived from its four primary parameters: **R**eceptance, **W**eight, **K**ey, and **V**alue [README.md:1-1](). It is a parallelizable RNN that achieves Transformer-level performance while maintaining linear complexity $O(L)$ in time and constant complexity $O(1)$ in space for inference [README.md:9-11]().

### WKV Operation
The Weighted Key-Value (WKV) operation is the fundamental mechanism that replaces standard Dot-Product Attention. It is implemented via custom CUDA kernels to maintain efficiency [RWKV-v4neo/src/model.py:47-78]().

| Term | Description | Code Entity |
|:---|:---|:---|
| **Receptance (R)** | Acts as the "gate" for the information, similar to the "query" in Transformers but processed through a sigmoid. | `r` in `RUN_CUDA` [RWKV-v4neo/src/model.py:134-135]() |
| **Weight (W)** | Represents the time-decay factor for the hidden state. | `w` in `RWKV7_OP` [RWKV-v7/rwkv_v7_demo.py:165-166]() |
| **Key (K)** | The information "address" used to update the state. | `k` in `WKV.forward` [RWKV-v4neo/src/model.py:49-62]() |
| **Value (V)** | The actual content stored in the state. | `v` in `WKV.forward` [RWKV-v4neo/src/model.py:49-62]() |

**Data Flow: Token to Hidden State (v4neo)**
```mermaid
graph TD
    subgraph "Natural Language Space"
    Prompt["Input Text"]
    end

    subgraph "Code Entity Space"
    Tokenizer["RWKV_TOKENIZER (src/utils.py)"]
    Model["RWKV_RNN (src/model_run.py)"]
    WKV_Kernel["WKV.forward (src/model.py)"]
    
    Prompt --> Tokenizer
    Tokenizer -->|"List[int]"| Model
    Model -->|"r, w, k, v tensors"| WKV_Kernel
    WKV_Kernel -->|"y (Output)"| Model
    end
```
Sources: [RWKV-v4neo/src/model.py:47-62](), [RWKV-v4neo/run.py:133-146](), [README.md:1-1]()

---

## Model Versions & Internal Names

### RWKV-v7 "Goose"
The latest generation (internal variant `x070`) featuring "Wind Backstepping" and a meta-in-context learning approach [README.md:9-11](). It introduces complex gating and value residuals [RWKV-v7/train_temp/src/model.py:43-82]().

### RWKV-v8 "Heron"
An upcoming version integrating **ROSA** (Rapid Online Suffix Automaton) to enhance discrete memory and pattern matching capabilities [RWKV-v8/README.md:1-15]().

### x060 / x052
Internal version identifiers for RWKV-6 and RWKV-5 respectively. RWKV-6 introduced "Time-Mixing" enhancements and more granular decay controls [RWKV-v5/src/model.py:77-133]().

---

## Training & Data Jargon

### Binidx
A binary data format used for high-performance training. It consists of a `.bin` file containing raw token IDs and a `.idx` file containing metadata [RWKV-v4neo/src/dataset.py:18-25]().

### Magic Prime
A specific prime number (satisfying $3n+2$) used in the `MyDataset` class to shuffle data indices deterministically across multiple nodes without full-memory overhead [RWKV-v7/train_temp/demo-training-run.sh:48-50](), [RWKV-v4neo/src/dataset.py:54-56]().

### Fancy Initialization
A repository-specific term for the custom weight initialization strategy that ensures training stability and enables "spike-free" scaling [README.md:50-54](). Implementation varies by version but typically involves specific ratios for layer IDs [RWKV-v4neo/src/model.py:153-162]().

**Training Pipeline Entity Mapping**
```mermaid
graph LR
    subgraph "System Logic"
    DL["Data Loading"]
    OPT["Optimization"]
    CKPT["Checkpointing"]
    end

    subgraph "Code Entities"
    MDS["MyDataset (src/dataset.py)"]
    PL["PyTorch Lightning (train.py)"]
    DS["DeepSpeed (demo-training-run.sh)"]
    Init["fancy_init (src/model.py)"]
    
    DL --- MDS
    OPT --- PL
    OPT --- DS
    CKPT --- PL
    Init -.-> OPT
    end
```
Sources: [RWKV-v4neo/src/dataset.py:14-103](), [RWKV-v7/train_temp/train.py:1-50](), [RWKV-v7/train_temp/demo-training-run.sh:56-62]()

---

## Implementation Components

### Time-Mixing (TMix)
The block responsible for mixing information across different time steps (recurrent component). In RWKV-v7, this is heavily optimized via the `rwkv7_tmix_mix6` kernel [RWKV-v7/train_temp/src/model.py:118-137]().

### Channel-Mixing (CMix)
The block responsible for mixing information within the same time step across different feature channels, analogous to a Feed-Forward Network (FFN) in Transformers [RWKV-v7/train_temp/src/model.py:86-114]().

### State-Passing
A technique used to process sequences longer than the training context window by passing the final RNN state of one chunk as the initial state of the next [RWKV-v4neo/src/model.py:40-41]().

### PreLN
A design choice where LayerNorm is applied before the mixing blocks. RWKV specifically uses standard `LayerNorm` instead of `RMSNorm` to facilitate better initial states [README.md:47-48]().

| Term | Implementation File | Key Class/Function |
|:---|:---|:---|
| **Tokenizer** | `RWKV-v7/rwkv_v7_demo.py` | `RWKV_TOKENIZER` [Line 53]() |
| **WKV Kernel** | `RWKV-v5/cuda/wkv6_cuda.cu` | `kernel_forward` [Line 7]() |
| **Training Loop** | `RWKV-v7/train_temp/train.py` | `pl.LightningModule` [Line 9]() |
| **RNN Inference** | `RWKV-v4neo/src/model_run.py` | `RWKV_RNN` [Line 133]() |

Sources: [RWKV-v7/train_temp/src/model.py:86-137](), [README.md:47-50](), [RWKV-v4neo/src/model.py:40-41](), [RWKV-v7/rwkv_v7_demo.py:53-129]()