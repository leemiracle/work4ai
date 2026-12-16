<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 2 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models/__init__.py](src/models/__init__.py)
- [src/models/transformer.py](src/models/transformer.py)

</details>



This document provides a high-level overview of the transformer-based language model architecture implemented in the `train-llm-from-scratch` repository. The architecture follows a decoder-only transformer design similar to GPT models, focusing on next-token prediction and autoregressive generation.

## Overview

The model implements a decoder-only transformer architecture with causal self-attention. It consists of token and positional embeddings, multiple stacked transformer blocks, and a language modeling head. A key feature of this implementation is the inclusion of specialized interfaces like `forward_hidden` and `forward_embedding` to support post-training alignment tasks.

```mermaid
flowchart TD
    subgraph "Input Processing"
        idx["Input Tensor (idx)"]
        TokenEmbed["token_embed\n(nn.Embedding)"]
        PosEmbed["position_embed\n(nn.Embedding)"]
        AddOp["+"]
    end

    subgraph "Backbone"
        Blocks["attn_blocks\n(nn.ModuleList of Block)"]
        LN["layer_norm\n(nn.LayerNorm)"]
    end

    subgraph "Heads"
        LMHead["lm_head\n(nn.Linear)"]
        AuxHeads["Auxiliary Heads\n(Reward/Value)"]
    end

    idx --> TokenEmbed
    idx --> PosEmbed
    TokenEmbed --> AddOp
    PosEmbed --> AddOp
    AddOp --> Blocks
    Blocks --> LN
    LN --> LMHead
    LN -.-> AuxHeads
    LMHead --> Logits["Logits / Loss"]
```

Sources: [src/models/transformer.py:9-47](), [src/models/transformer.py:63-88]()

## Core Components

The architecture is modular, with the `Transformer` class acting as the top-level orchestrator for several sub-modules.

### Transformer Implementation
The `Transformer` class ([src/models/transformer.py:9-22]()) manages the embedding layers and the stack of `Block` modules. It supports gradient checkpointing to save VRAM during training [src/models/transformer.py:37-40]() and provides a `generate` method for autoregressive sampling [src/models/transformer.py:130-148](). 

For details, see [Transformer Implementation](#2.1).

### Attention Mechanism
Self-attention is the core of the transformer, implemented via `Head` and `MultiHeadAttention` classes. It uses a causal mask to ensure that the prediction for a specific position only depends on known outputs at previous positions.

For details, see [Attention Mechanism](#2.2).

### Transformer Block
The `Block` class ([src/models/transformer_block.py]()) represents a single layer of the transformer. It follows the Pre-LN (Layer Normalization before the sub-layer) convention and utilizes residual connections around both the attention and MLP components.

For details, see [Transformer Block](#2.3).

### MLP (Multi-Layer Perceptron)
Each block contains a position-wise feed-forward network (`MLP`). It features a hidden layer that expands the embedding dimension by 4x before projecting it back, using ReLU activation.

For details, see [MLP (Multi-Layer Perceptron)](#2.4).

## System Entity Map

The following diagram bridges the mathematical concepts to the specific Python classes and methods used in the codebase.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Text["Raw Text"]
        Tokens["Token IDs"]
    end

    subgraph "Code Entity Space (src/models/)"
        TClass["Transformer class"]
        FHidden["forward_hidden()"]
        FEmbed["forward_embedding()"]
        Gen["generate()"]
        BClass["Block class"]
        MHA["MultiHeadAttention"]
        MLP["MLP class"]
    end

    Text -- "Tokenizer" --> Tokens
    Tokens -- "idx" --> TClass
    TClass -- "Backbone logic" --> FHidden
    FHidden -- "Calls" --> BClass
    BClass -- "Residual 1" --> MHA
    BClass -- "Residual 2" --> MLP
    TClass -- "Sampling" --> Gen
```

Sources: [src/models/transformer.py:9-148](), [src/models/__init__.py:1-5]()

## Specialized Interfaces

The model implementation includes specific methods designed for the alignment pipeline (SFT, PPO, Reward Modeling):

| Method | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `forward_hidden` | Returns final hidden states after `layer_norm`. | Used by auxiliary heads (e.g., `RewardModel`) to reuse the backbone [src/models/transformer.py:63-88](). |
| `forward_embedding` | Returns outputs after blocks and the residual. | Facilitates post-training extensions and specialized loss calculations [src/models/transformer.py:114-128](). |
| `generate` | Autoregressive token generation. | Uses `torch.multinomial` for sampling based on `softmax` probabilities [src/models/transformer.py:130-148](). |

Sources: [src/models/transformer.py:63-148]()

## Model Parameters

The architecture is defined by the following configuration parameters:

| Parameter | Description | Code Reference |
| :--- | :--- | :--- |
| `n_head` | Number of attention heads. | [src/models/transformer.py:28]() |
| `n_embed` | Embedding dimensionality. | [src/models/transformer.py:29]() |
| `context_length` | Maximum sequence length. | [src/models/transformer.py:30]() |
| `vocab_size` | Size of the token vocabulary. | [src/models/transformer.py:31]() |
| `N_BLOCKS` | Number of transformer layers. | [src/models/transformer.py:32]() |

Sources: [src/models/transformer.py:23-33]()

---

