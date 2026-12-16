# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides a comprehensive introduction to the `train-llm-from-scratch` repository, a self-contained system for building, training, and aligning transformer-based language models from scratch. The project implements a complete pipeline including model architecture, data processing, pretraining, and a full post-training alignment suite (SFT, RM, DPO, PPO, GRPO), following design principles similar to those used in GPT-style and DeepSeek-style models.

For detailed information about specific subsystems, please refer to the corresponding pages:
- For model architecture details, see [Model Architecture](#2)
- For training process specifics, see [Training System](#3)
- For data pipeline information, see [Data Pipeline](#4)
- For text generation functionality, see [Text Generation](#5)
- For alignment details, see [Post-Training Alignment Suite](#6)

## System Purpose

The `train-llm-from-scratch` repository serves several key purposes:

1. **Pure PyTorch Implementation**: Provides a modular implementation of a decoder-only transformer without external library dependencies like `transformers` or `trl` [README.md:18-19]().
2. **End-to-End Pipeline**: Covers the full lifecycle from raw data acquisition (The PILE) to advanced reasoning models via GRPO [README.md:16-21]().
3. **Hardware Accessibility**: Includes configurations for training models ranging from 13 million to over 1 billion parameters on consumer or enterprise GPUs [README.md:98-117]().
4. **Modern Alignment Suite**: Implements state-of-the-art post-training techniques including Supervised Fine-Tuning (SFT), Reward Modeling (RM), Proximal Policy Optimization (PPO), Direct Preference Optimization (DPO), and Group Relative Policy Optimization (GRPO/RLVR) [README.md:16-21]().

## High-Level System Architecture

The system consists of five main subsystems that work together to build, train, and align language models:

```mermaid
flowchart TD
    subgraph "Model Architecture"
        TF["Transformer
        src/models/transformer.py"]
        TB["Block
        src/models/transformer_block.py"]
        ATT["MultiHeadAttention
        src/models/attention.py"]
        MLP["MLP
        src/models/mlp.py"]
        TF --> TB
        TB --> ATT
        TB --> MLP
    end
    
    subgraph "Data Pipeline"
        DD["data_download.py"]
        DP["data_preprocess.py"]
        DL["data_loader.py"]
        DD --> DP
        DP --> DL
    end
    
    subgraph "Training & Alignment"
        PT["train_transformer.py
        (Pretraining)"]
        SFT["train_sft.py
        (Supervised FT)"]
        RM["train_reward.py
        (Reward Model)"]
        RL["train_ppo.py / train_grpo.py
        (RL Alignment)"]
        PT --> SFT
        SFT --> RM
        SFT --> RL
        RM --> RL
    end
    
    subgraph "Interface"
        UI["app.py
        (Streamlit UI)"]
        GT["generate_text.py
        (Inference)"]
        UI --> PT
        UI --> RL
    end
```

Sources: [src/models/transformer.py](), [src/models/attention.py](), [scripts/train_transformer.py](), [scripts/post_training/train_grpo.py](), [app.py]()

## Core Components

### 1. Transformer Model

The heart of the system is a decoder-only transformer architecture implemented in a modular fashion:

```mermaid
classDiagram
    class Transformer {
        +token_embedding: nn.Embedding
        +position_embedding: nn.Embedding
        +blocks: nn.ModuleList
        +ln_f: nn.LayerNorm
        +lm_head: nn.Linear
        +forward(idx, targets)
        +generate(idx, max_new_tokens)
    }
    
    class Block {
        +ln1: nn.LayerNorm
        +attn: MultiHeadAttention
        +ln2: nn.LayerNorm
        +mlp: MLP
        +forward(x)
    }
    
    class MultiHeadAttention {
        +heads: nn.ModuleList
        +proj: nn.Linear
        +forward(x)
    }
    
    class Head {
        +key: nn.Linear
        +query: nn.Linear
        +value: nn.Linear
        +forward(x)
    }
    
    class MLP {
        +c_fc: nn.Linear
        +c_proj: nn.Linear
        +forward(x)
    }
    
    Transformer "1" --> "N_BLOCKS" Block
    Block "1" --> "1" MultiHeadAttention
    Block "1" --> "1" MLP
    MultiHeadAttention "1" --> "n_head" Head
```

Sources: [src/models/transformer.py:12-120](), [src/models/attention.py:6-96](), [src/models/transformer_block.py:6-45]()

The `Transformer` class combines token embeddings, positional embeddings, and multiple attention blocks. It supports both training (returning logits and loss) and autoregressive generation [src/models/transformer.py:75-120]().

### 2. Post-Training Alignment Suite

The repository includes a modern alignment pipeline to transform a base model into a chat or reasoning assistant:

| Stage | Script | Purpose |
|-------|--------|---------|
| **SFT** | `train_sft.py` | Fine-tunes the base model on instruction-following data (Alpaca/Dolly) [README.md:20-21](). |
| **RM** | `train_reward.py` | Trains a scalar reward model to distinguish "good" from "bad" responses [README.md:18-21](). |
| **DPO** | `train_dpo.py` | Directly optimizes the policy using preference pairs without a separate RM [README.md:18-21](). |
| **PPO** | `train_ppo.py` | Reinforcement learning using a Reward Model and KL-penalty to align with human preferences [README.md:18-21](). |
| **GRPO** | `train_grpo.py` | Group Relative Policy Optimization (DeepSeek-R1 style) for reasoning tasks using verifiable rewards [README.md:18-21](). |

## Data Flow

The following diagram illustrates how data flows from raw files through the training stages to the final aligned model:

```mermaid
flowchart LR
    subgraph "Raw Data"
        PILE["PILE (825GB)"]
        INST["Instructions (Alpaca)"]
        PREF["Preferences (HH-RLHF)"]
        MATH["Reasoning (GSM8K)"]
    end
    
    subgraph "Processing"
        TOKEN["tiktoken
        Encoding"]
        HDF5["HDF5
        Storage"]
    end
    
    subgraph "Pipeline"
        BASE["Base Model
        Pretraining"]
        SFT_M["SFT Model
        Fine-tuning"]
        RL_M["Aligned Model
        PPO/GRPO"]
    end
    
    PILE --> TOKEN --> HDF5 --> BASE
    INST --> SFT_M
    BASE --> SFT_M
    PREF --> RL_M
    MATH --> RL_M
    SFT_M --> RL_M
```

Sources: [scripts/data_preprocess.py:10-50](), [scripts/post_training/train_sft.py:15-100](), [scripts/post_training/train_grpo.py:20-150]()

## Training Process Details

The system supports a variety of training configurations, from small-scale testing to multi-GPU DDP training:

1. **Pretraining**: Uses `train_transformer.py` to learn language modeling on the PILE dataset. It utilizes an `AdamW` optimizer and a custom batch iterator for HDF5 data [scripts/train_transformer.py:13-154]().
2. **Alignment**: Post-training scripts use a structured configuration system (`PostTrainingConfig`) and specialized data loaders for chat templates and preference pairs [scripts/post_training/train_sft.py:30-60]().
3. **Evaluation**: The system includes scripts like `eval_post_training.py` to measure progress on benchmarks like GSM8K across different pipeline stages [README.md:20-21]().

## System Scale

The default configuration is highly flexible:
- **Small Models**: ~13M parameters, trainable on a single T4 GPU [README.md:29-38, 108]().
- **Large Models**: Billion-parameter scales supported on A100/H100/RTX 4090 via DDP and bf16 [README.md:98-114]().

The system's end-to-end pipeline demonstrates the complete process of language model development from data preprocessing to advanced RLHF-based alignment, providing a foundation for both educational exploration and technical research.

Sources: [config/config.py:3-26](), [README.md:16-21]()

---

# Page: Model Architecture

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

# Page: Transformer Implementation

# Transformer Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models/transformer.py](src/models/transformer.py)

</details>



This page provides a detailed explanation of the core Transformer model implementation in the `train-llm-from-scratch` repository. The implementation follows a decoder-only architecture similar to GPT models. For information about specific components like the attention mechanism, see [Attention Mechanism](2.2), and for details about transformer blocks, see [Transformer Block](2.3).

## Architecture Overview

The `Transformer` class implements a language model that processes a sequence of token indices and produces output logits for next-token prediction. It combines token embeddings and positional embeddings, processes them through multiple transformer blocks, applies layer normalization, and projects the result to vocabulary space.

```mermaid
classDiagram
    class Transformer {
        +token_embed: nn.Embedding
        +position_embed: nn.Embedding
        +attn_blocks: nn.ModuleList
        +layer_norm: nn.LayerNorm
        +lm_head: nn.Linear
        +context_length: int
        +N_BLOCKS: int
        +gradient_checkpointing: bool
        +_pre_attn_pass(idx)
        +forward_hidden(idx)
        +forward(idx, targets)
        +forward_embedding(idx)
        +generate(idx, max_new_tokens)
    }
    Transformer --* Block : "contains N_BLOCKS"
```

Sources: [src/models/transformer.py:9-46]()

## Core Components

The Transformer model consists of several key components that work together:

| Component | Type | Purpose |
|-----------|------|---------|
| `token_embed` | `nn.Embedding` | Maps token indices to embedding vectors of size `n_embed`. |
| `position_embed` | `nn.Embedding` | Maps position indices to embedding vectors for sequence awareness. |
| `attn_blocks` | `nn.ModuleList` | List of `Block` instances for sequential processing. |
| `layer_norm` | `nn.LayerNorm` | Final normalization layer applied after all blocks. |
| `lm_head` | `nn.Linear` | Projects final hidden states back to `vocab_size` for token prediction. |
| `pos_idxs` | `torch.Tensor` | Buffer containing sequential indices `[0, ..., context_length-1]`. |

Sources: [src/models/transformer.py:41-46]()

## Data Flow Through the Transformer

The following diagram illustrates how data flows through the Transformer model during a forward pass, highlighting the specific methods used for different stages.

```mermaid
flowchart TD
    A["Input Tokens\nidx: torch.Tensor (B, T)"] --> B["_pre_attn_pass()"]
    B --> C["Token + Pos Embeddings"]
    C --> D["forward_hidden()"]
    subgraph Backbone ["Transformer Backbone"]
        D --> E["Block 1"]
        E --> F["..."]
        F --> G["Block N"]
        G --> H["Final LayerNorm"]
    end
    H --> I["forward()"]
    I --> J["lm_head"]
    J --> K["Logits (B, T, V)"]
    K --> L["Cross Entropy Loss\n(if targets provided)"]
```

Sources: [src/models/transformer.py:48-88](), [src/models/transformer.py:90-112]()

## Implementation Details

### Gradient Checkpointing

The model supports gradient (activation) checkpointing to save VRAM during training. When `self.gradient_checkpointing` is set to `True`, the model uses `torch.utils.checkpoint.checkpoint` to wrap each `Block` execution. This trades compute for memory by recomputing activations during the backward pass instead of storing them.

- **Status**: Off by default (`False`).
- **Mechanism**: Wrapped in `forward_hidden` using `use_reentrant=False`.

Sources: [src/models/transformer.py:37-40](), [src/models/transformer.py:81-87]()

### Interface Methods

The implementation provides multiple interfaces for different use cases:

- **`forward_hidden(idx)`**: Runs the backbone (embeddings + blocks + final norm). This is the primary interface for post-training extensions like Reward Models or PPO Value Heads which require hidden states rather than logits. [src/models/transformer.py:63-88]()
- **`forward(idx, targets)`**: Standard LM interface. It calls `forward_hidden` and then applies the `lm_head`. If `targets` are provided, it computes `F.cross_entropy` after flattening the tensors to `(B*T, C)`. [src/models/transformer.py:90-112]()
- **`forward_embedding(idx)`**: A specialized pass that returns both the output after blocks and the initial residual (sum of embeddings). This is used for specific post-training extensions. [src/models/transformer.py:114-128]()

### Text Generation

The `generate` method implements autoregressive text generation:

```mermaid
flowchart TD
    A["Initial Tokens\nidx (B, T)"] --> B["Loop for max_new_tokens"]
    B --> C["Get Context Window\nidx_cond = idx[:, -context_length:]"]
    C --> D["Forward Pass\nself(idx_cond)"]
    D --> E["Extract Last Token Logits\nlogits[:, -1, :]"]
    E --> F["Softmax Probabilities"]
    F --> G["Sample Next Token\ntorch.multinomial"]
    G --> H["Append New Token\ntorch.cat"]
    H --> B
    B --> I["Return Extended Sequence"]
```

Sources: [src/models/transformer.py:130-148]()

## Code Structure and Organization

The `Transformer` class is defined in `src/models/transformer.py` and depends on the `Block` class.

```mermaid
flowchart LR
    A["transformer.py"] -- "instantiates" --> B["Block (transformer_block.py)"]
    B -- "instantiates" --> C["MultiHeadAttention (attention.py)"]
    B -- "instantiates" --> D["MLP (mlp.py)"]
```

Sources: [src/models/transformer.py:7](), [src/models/transformer_block.py:1-10]()

## Example Usage

The module can be tested independently via its `__main__` block, which demonstrates instantiation and a forward pass with loss calculation.

```python
# Initialization from transformer.py example
transformer_model = Transformer(
    n_head=4, 
    n_embed=32, 
    context_length=5, 
    vocab_size=100, 
    N_BLOCKS=2
)

# Forward pass with targets
logits, loss = transformer_model(input_indices, targets=input_indices)
```

Sources: [src/models/transformer.py:150-170]()

---

# Page: Attention Mechanism

# Attention Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models/attention.py](src/models/attention.py)

</details>



## Purpose and Scope

This document describes the attention mechanism implementation in the train-llm-from-scratch repository. It focuses on the self-attention components that enable the model to weigh the importance of different tokens when processing sequences. This page covers the implementation of both single attention heads and multi-head attention, as defined in the `src/models/attention.py` file.

The implementation focuses on causal self-attention, which is the foundational component of decoder-only transformer architectures.

## Attention Mechanism Overview

The attention mechanism allows transformer models to dynamically focus on different parts of an input sequence. In the decoder-only model used in this repository, the implementation uses causal self-attention, where each position in a sequence can only attend to itself and previous positions.

### Natural Language to Code Mapping: Attention Logic

The following diagram bridges the conceptual mathematical operations of attention with the specific code entities in `src/models/attention.py`.

```mermaid
flowchart LR
    subgraph "Natural Language Space (Conceptual)"
        Concept1["Score Calculation"]
        Concept2["Future Masking"]
        Concept3["Weight Distribution"]
    end

    subgraph "Code Entity Space (src/models/attention.py)"
        Entity1["attn_weights = q @ k.transpose(-2, -1) * scale_factor"]
        Entity2["attn_weights.masked_fill(self.tril[:T, :T] == 0, float('-inf'))"]
        Entity3["F.softmax(attn_weights, dim=-1)"]
    end

    Concept1 -.-> Entity1
    Concept2 -.-> Entity2
    Concept3 -.-> Entity3
```

Sources: [src/models/attention.py:49-54]()

## Implementation Architecture

The repository implements attention through two main classes:

1. `Head` - Implements a single attention head including QKV projections and causal masking.
2. `MultiHeadAttention` - Orchestrates multiple `Head` instances in parallel and applies a final output projection.

```mermaid
classDiagram
    class Head {
        +nn.Linear key
        +nn.Linear query
        +nn.Linear value
        +torch.Tensor tril
        +forward(x)
    }
    
    class MultiHeadAttention {
        +nn.ModuleList heads
        +nn.Linear proj
        +forward(x)
    }
    
    MultiHeadAttention "1" *-- "n_head" Head : contains
```

Sources: [src/models/attention.py:6-99]()

## Head Class: Single Attention Head

The `Head` class implements a single attention head that processes input sequences using the scaled dot-product attention mechanism.

### Initialization and Projections
The head initializes three linear layers (projections) without bias for keys, queries, and values. It also registers a `tril` buffer to handle causal masking.

*   **Key Projection**: `self.key = nn.Linear(n_embed, head_size, bias=False)` [src/models/attention.py:29]()
*   **Query Projection**: `self.query = nn.Linear(n_embed, head_size, bias=False)` [src/models/attention.py:30]()
*   **Value Projection**: `self.value = nn.Linear(n_embed, head_size, bias=False)` [src/models/attention.py:31]()
*   **Causal Mask**: A lower triangular matrix of ones is stored as a buffer named `tril` [src/models/attention.py:33]().

### Forward Pass Implementation

The `forward` method implements the scaled dot-product attention formula: $Attention(Q, K, V) = softmax(\frac{QK^T}{\sqrt{d_k}})V$.

```mermaid
flowchart TD
    subgraph "Head.forward (src/models/attention.py)"
        input["Input x (B, T, C)"] --> q_gen["q = self.query(x)"]
        input --> k_gen["k = self.key(x)"]
        input --> v_gen["v = self.value(x)"]
        
        q_gen --> dot["q @ k.transpose(-2, -1)"]
        k_gen --> dot
        
        dot --> scale["* scale_factor (1/√head_size)"]
        scale --> mask["masked_fill(self.tril == 0, -inf)"]
        mask --> soft["F.softmax(dim=-1)"]
        
        soft --> weight_apply["attn_weights @ v"]
        v_gen --> weight_apply
        
        weight_apply --> out["Return (B, T, head_size)"]
    end
```

Sources: [src/models/attention.py:35-58]()

## MultiHeadAttention Class

The `MultiHeadAttention` class allows the model to jointly attend to information from different representation subspaces at different positions.

### Parallel Head Execution
The class initializes a `nn.ModuleList` of `Head` instances. The `head_size` for each head is calculated as `n_embed // n_head` [src/models/attention.py:82]().

### Output Projection
Unlike a single head, `MultiHeadAttention` includes a final linear projection `self.proj` [src/models/attention.py:83]() that is applied after concatenating the head outputs. This allows the model to learn relationships between the outputs of different heads.

### Data Flow

```mermaid
flowchart TD
    subgraph "MultiHeadAttention.forward (src/models/attention.py)"
        X["Input x (B, T, C)"] --> H1["Head_1(x)"]
        X --> H2["Head_2(x)"]
        X --> HN["Head_N(x)"]
        
        H1 --> CAT["torch.cat(..., dim=-1)"]
        H2 --> CAT
        HN --> CAT
        
        CAT --> PROJ["self.proj(x)"]
        PROJ --> Final["Output (B, T, C)"]
    end
```

Sources: [src/models/attention.py:85-99]()

## Key Parameters and Dimensions

The following table details the tensor dimensions managed within the attention modules:

| Variable | Definition | Code Reference |
| :--- | :--- | :--- |
| `B` | Batch Size | [src/models/attention.py:45]() |
| `T` | Sequence Length (Time) | [src/models/attention.py:45]() |
| `C` | Embedding Dimension (`n_embed`) | [src/models/attention.py:45]() |
| `head_size` | Dimensionality of each head | [src/models/attention.py:46]() |
| `attn_weights` | Attention score matrix (B, T, T) | [src/models/attention.py:51]() |

Sources: [src/models/attention.py:45-57]()

## Causal Masking Logic

The causal mask ensures that the generation process remains autoregressive. In `Head.forward`, the line `attn_weights.masked_fill(self.tril[:T, :T] == 0, float('-inf'))` [src/models/attention.py:53]() replaces scores for "future" tokens with negative infinity. When the softmax is applied [src/models/attention.py:54](), these positions receive zero weight, effectively preventing the model from "cheating" by looking at future tokens during training.

Sources: [src/models/attention.py:33](), [src/models/attention.py:53-54]()

---

# Page: Transformer Block

# Transformer Block

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models/transformer_block.py](src/models/transformer_block.py)

</details>



## Purpose and Scope

This document details the Transformer Block implementation in the `train-llm-from-scratch` repository. The Transformer Block is a fundamental building block that combines multi-head attention mechanisms with feed-forward neural networks, incorporating layer normalization and residual connections. Multiple of these blocks are stacked to form a complete transformer model.

The implementation utilizes a **Pre-LN** (Pre-Layer Normalization) architecture, which is a standard practice for improving training stability in deep transformers.

Sources: [src/models/transformer_block.py:1-17]()

## Transformer Block Architecture

The `Block` class in `src/models/transformer_block.py` implements the transformer layer. It follows the design where normalization is applied before the sub-layers (Attention and MLP), and the original input is added back via a residual connection.

### Internal Structure Diagram

```mermaid
graph TD
    subgraph "Block [src/models/transformer_block.py]"
        Input["Input x"] --> LN1["nn.LayerNorm (ln1)"]
        LN1 --> Attn["MultiHeadAttention (attn)"]
        Attn --> Add1["+ (Residual Connection)"]
        Input --> Add1
        Add1 --> LN2["nn.LayerNorm (ln2)"]
        LN2 --> MLP_Comp["MLP (mlp)"]
        MLP_Comp --> Add2["+ (Residual Connection)"]
        Add1 --> Add2
        Add2 --> Output["Output"]
    end
```

Sources: [src/models/transformer_block.py:6-47]()

## Block Implementation

The `Block` class is a `nn.Module` that encapsulates the `MultiHeadAttention` and `MLP` components.

### Class Structure and Dependencies

```mermaid
classDiagram
    class Block {
        +ln1: nn.LayerNorm
        +attn: MultiHeadAttention
        +ln2: nn.LayerNorm
        +mlp: MLP
        +forward(x: Tensor) Tensor
        +forward_embedding(x: Tensor) tuple
    }
    class MultiHeadAttention {
        <<src/models/attention.py>>
    }
    class MLP {
        <<src/models/mlp.py>>
    }
    Block --> MultiHeadAttention : composes
    Block --> MLP : composes
```

Sources: [src/models/transformer_block.py:6-32](), [src/models/attention.py:1-5](), [src/models/mlp.py:1-5]()

### Initialization Parameters

The `Block` constructor initializes the normalization layers and sub-modules using the provided model dimensions.

| Parameter | Type | Description |
|-----------|------|-------------|
| `n_head` | `int` | Number of attention heads for `MultiHeadAttention` |
| `n_embed` | `int` | The dimensionality of the input embedding space |
| `context_length` | `int` | The maximum sequence length (used for causal masking in attention) |

Sources: [src/models/transformer_block.py:18-31]()

### Forward Pass Logic

The `forward` method implements the sequential flow of data through the block. Each sub-layer (Attention and MLP) is wrapped in a residual connection `x = x + sublayer(ln(x))`.

```mermaid
sequenceDiagram
    participant x as "Input Tensor (x)"
    participant LN1 as "self.ln1"
    participant Attn as "self.attn"
    participant LN2 as "self.ln2"
    participant MLP as "self.mlp"
    participant Out as "Output"

    x->>LN1: Normalize
    LN1->>Attn: Attention Pass
    Attn->>x: Add Residual (x + attn)
    Note over x: Intermediate Result
    x->>LN2: Normalize
    LN2->>MLP: Feed-Forward Pass
    MLP->>x: Add Residual (x + mlp)
    x->>Out: Final Block Output
```

The implementation in [src/models/transformer_block.py:33-47]() specifically performs:
1. `x = x + self.attn(self.ln1(x))`
2. `x = x + self.mlp(self.ln2(x))`

Sources: [src/models/transformer_block.py:33-47]()

### Post-Training Extension: forward_embedding

The `Block` class includes a specialized `forward_embedding` method. This interface is designed for post-training extensions (such as Reward Models or Value Heads) where intermediate activations or specific projections from the MLP are required.

```python
def forward_embedding(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    res = x + self.attn(self.ln1(x))
    x = self.mlp.forward_embedding(self.ln2(res))
    return x, res
```

This method calls `self.mlp.forward_embedding`, which typically returns the activation before the final projection layer of the MLP, while also returning the residual `res` (the state after the attention layer but before the MLP).

Sources: [src/models/transformer_block.py:49-61]()

## Position in the Transformer Architecture

The `Block` is the repeating unit of the transformer. In the full model, these are typically stored in a `nn.ModuleList`.

```mermaid
graph LR
    subgraph "Transformer Stack [src/models/transformer.py]"
        B1["Block 0"] --> B2["Block 1"]
        B2 --> B3["..."]
        B3 --> BN["Block N-1"]
    end
    BN --> FinalLN["Final nn.LayerNorm"]
```

Each block maintains its own learnable parameters for its `LayerNorm` units, `MultiHeadAttention` projections, and `MLP` weights.

Sources: [src/models/transformer_block.py:6-32]()

## Component Dependencies

The `Block` acts as a coordinator between the following modules:

1.  **MultiHeadAttention** ([src/models/attention.py]()): Implements the causal self-attention mechanism.
2.  **MLP** ([src/models/mlp.py]()): Implements the position-wise feed-forward network with a 4x expansion factor and ReLU activation.

Sources: [src/models/transformer_block.py:3-4](), [src/models/transformer_block.py:29-31]()

## Usage Example

The following demonstrates the standalone initialization and execution of a block, as seen in the module's test block:

```python
# Setup dimensions
batch_size, seq_len, n_embed = 2, 5, 32
n_head, context_len = 4, 5

# Initialize
block = Block(n_head=n_head, n_embed=n_embed, context_length=context_len)

# Input tensor (Batch, Sequence, Embedding)
input_tensor = torch.randn(batch_size, seq_len, n_embed)

# Forward pass
output = block(input_tensor) # Result shape: [2, 5, 32]
```

Sources: [src/models/transformer_block.py:63-76]()

---

# Page: MLP (Multi-Layer Perceptron)

# MLP (Multi-Layer Perceptron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models/mlp.py](src/models/mlp.py)

</details>



## Purpose and Scope

This document describes the Multi-Layer Perceptron (MLP) component implemented in the `train-llm-from-scratch` project. The MLP serves as the position-wise feed-forward network within each Transformer block, processing the output of the attention mechanism. It provides the necessary non-linearity and capacity for the model to process information extracted by the attention layers.

Sources: [src/models/mlp.py:5-15]()

## Overview

The `MLP` class is a feed-forward neural network with a single hidden layer. It is responsible for:
1. **Dimensional Expansion**: Increasing the embedding size to allow for higher-dimensional feature interaction.
2. **Non-linear Transformation**: Applying an activation function to learn complex patterns.
3. **Linear Projection**: Returning the features to the original model dimension for residual integration.

Sources: [src/models/mlp.py:5-15]()

## Architecture and Code Entity Mapping

The following diagram maps the logical flow of the MLP to the specific class attributes and methods defined in `src/models/mlp.py`.

### Natural Language to Code Entity Space: Architecture

```mermaid
flowchart TD
    subgraph "MLP Class [src/models/mlp.py]"
        Input["Input Tensor (x)"] --> Hidden["self.hidden (nn.Linear)"]
        Hidden --> Act["self.relu (nn.ReLU)"]
        
        subgraph "forward_embedding() method"
            Hidden
            Act
        end
        
        Act --> Proj["self.proj (nn.Linear)"]
        
        subgraph "project_embedding() method"
            Proj
        end
        
        Proj --> Output["Output Tensor"]
    end

    style forward_embedding() method stroke-dasharray: 5 5
    style project_embedding() method stroke-dasharray: 5 5
```

Sources: [src/models/mlp.py:5-26](), [src/models/mlp.py:43-67]()

### Natural Language to Code Entity Space: Data Flow

This diagram illustrates how the `forward` method orchestrates the internal helper functions.

```mermaid
flowchart LR
    X_In["x (B, T, C)"] -- "Passed to" --> FE["forward_embedding(x)"]
    FE -- "Returns (B, T, 4*C)" --> PE["project_embedding(x)"]
    PE -- "Returns (B, T, C)" --> X_Out["x (B, T, C)"]

    subgraph "MLP.forward() [src/models/mlp.py:28-41]"
        FE
        PE
    end
```

Sources: [src/models/mlp.py:28-41](), [src/models/mlp.py:43-67]()

## Implementation Details

The implementation utilizes standard PyTorch modules to construct the network.

### Expansion Factor
The hidden layer expands the input dimension `n_embed` by a factor of 4. This is a standard heuristic in Transformer architectures (e.g., GPT-2, BERT) to provide sufficient parameters for the "memory" of the model.
- **Input Dim**: `n_embed`
- **Hidden Dim**: `4 * n_embed`

Sources: [src/models/mlp.py:24]()

### Activation Function
The module uses the Rectified Linear Unit (`ReLU`) activation function. It is applied immediately after the expansion in the `forward_embedding` method.
- **Function**: `max(0, x)`
- **Code Entity**: `self.relu`

Sources: [src/models/mlp.py:25](), [src/models/mlp.py:53]()

### Method Split: forward_embedding vs project_embedding
The implementation explicitly splits the forward pass into two distinct methods. This granularity is often useful for specific hooks or post-training analysis where one might want to inspect the high-dimensional activations before they are projected back.

| Method | Role | Operation |
| :--- | :--- | :--- |
| `forward_embedding` | Expansion & Activation | `ReLU(Linear_Hidden(x))` |
| `project_embedding` | Contraction | `Linear_Proj(x)` |

Sources: [src/models/mlp.py:43-67]()

## Tensor Shape Transformation

The following table tracks the shape of the tensor `x` as it moves through the `MLP` module.

| Layer / Operation | Input Shape | Output Shape | Parameters |
| :--- | :--- | :--- | :--- |
| **Input** | `(B, T, n_embed)` | - | - |
| `self.hidden` | `(B, T, n_embed)` | `(B, T, 4 * n_embed)` | `W: (n_embed, 4*n_embed)`, `b: (4*n_embed)` |
| `self.relu` | `(B, T, 4 * n_embed)` | `(B, T, 4 * n_embed)` | None |
| `self.proj` | `(B, T, 4 * n_embed)` | `(B, T, n_embed)` | `W: (4*n_embed, n_embed)`, `b: (n_embed)` |

*Note: B = Batch Size, T = Sequence Length, n_embed = Embedding Dimension.*

Sources: [src/models/mlp.py:24-26](), [src/models/mlp.py:33-34]()

## Usage Example

The module can be instantiated and used independently of the full Transformer block for testing purposes.

```python
# Example from src/models/mlp.py:69-80
batch_size = 2
sequence_length = 3
embedding_dim = 16
input_tensor = torch.randn(batch_size, sequence_length, embedding_dim)

mlp_module = MLP(n_embed=embedding_dim)
output_tensor = mlp_module(input_tensor)
```

Sources: [src/models/mlp.py:69-80]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.py](config/config.py)
- [scripts/train_transformer.py](scripts/train_transformer.py)

</details>



## Introduction

The Training System orchestrates the end-to-end process of training transformer-based language models. It manages model initialization, optimization, batch processing, evaluation, and model checkpointing. This system ties together the model architecture components with the data pipeline to facilitate effective training, ranging from large-scale pretraining to post-training alignment.

For information about the model architecture itself, see [Model Architecture](#2). For details on how data is prepared and loaded, see [Data Pipeline](#4).

## Training Process Overview

The training system is primarily implemented in `scripts/train_transformer.py`, with configuration parameters defined in `config/config.py` [config/config.py:1-68](). It supports modern training techniques such as Automatic Mixed Precision (AMP), gradient accumulation, and gradient checkpointing to manage VRAM budgets on various hardware [config/config.py:30-36]().

```mermaid
flowchart TD
    subgraph "Training System (train_transformer.py)"
        A["resolve_resume_path()"] --> B["model = Transformer()"]
        B --> C["optimizer = AdamW()"]
        C --> D["Training Loop<br/>for step in range(t_train_steps)"]
        D --> E["estimate_loss()<br/>Evaluation"]
        D --> F["save_training_checkpoint()<br/>Periodic/Final Saving"]
        D --> G["lr_for_step()<br/>LR Decay"]
    end
```

Sources: [scripts/train_transformer.py:138-154](), [scripts/train_transformer.py:160-165](), [scripts/train_transformer.py:173-200]()

For details, see [Training Loop](#3.1).

## Model and Optimizer Configuration

The training process begins by initializing the `Transformer` model with parameters from the configuration. The system includes diagnostic helpers like `estimate_memory_budget` to predict VRAM usage based on parameter count and optimizer state (approx. 16 bytes/param for AdamW) [scripts/train_transformer.py:72-91]().

```mermaid
graph TD
    subgraph "Natural Language Space: config.py"
        A["VOCAB_SIZE: 50304"] --> TI["Model Config"]
        B["N_EMBED: 2048"] --> TI
        C["CONTEXT_LENGTH: 512"] --> TI
        D["N_BLOCKS: 64"] --> TI
    end
    
    subgraph "Code Entity Space: train_transformer.py"
        TI --> F["model = Transformer(config)"]
        F --> G["get_device_report()"]
        G --> H["optimizer = torch.optim.AdamW()"]
    end
```

Sources: [scripts/train_transformer.py:32-57](), [scripts/train_transformer.py:72-91](), [config/config.py:6-11]()

The system uses the AdamW optimizer with a decay strategy where the learning rate transitions from `t_lr` to `t_lr_decayed` after `t_lr_decay_step` [config/config.py:22-24]().

## Training Loop Implementation

The core training loop in `scripts/train_transformer.py` handles the forward and backward passes. It supports `GRAD_ACCUM_STEPS` to simulate larger batch sizes and `USE_AMP` for accelerated training using `bf16` or `fp16` [config/config.py:32-35]().

```mermaid
sequenceDiagram
    participant BI as "get_batch_iterator()"
    participant M as "Transformer"
    participant O as "AdamW Optimizer"
    participant CH as "Checkpoint Logic"
    
    BI->>BI: "Initialize data"
    loop For step in t_train_steps
        BI->>M: "xb, yb = next(iterator)"
        M->>M: "loss = model(xb, yb)"
        M->>O: "loss.backward() / step()"
        
        alt Every t_eval_steps
            M->>CH: "estimate_loss()"
        end
        
        alt Every t_checkpoint_steps
            CH->>CH: "save_training_checkpoint()"
        end
    end
```

Sources: [scripts/train_transformer.py:173-200](), [config/config.py:17-21](), [config/config.py:59-60]()

For details, see [Training Loop](#3.1).

## Configuration System

The repository utilizes two configuration styles:
1.  **Legacy Config**: A dictionary-based `default_config` in `config/config.py` used for standard pretraining [config/config.py:42-68]().
2.  **Post-Training Config**: A structured `dataclass` approach used in alignment stages (SFT, DPO, PPO, etc.), which supports JSON loading and fine-grained control over RLHF hyperparameters.

| Category | Parameter | Description |
| :--- | :--- | :--- |
| **Hardware** | `USE_AMP` | Enables bf16/fp16 autocast [config/config.py:32]() |
| **Memory** | `USE_GRADIENT_CHECKPOINTING` | Recomputes activations to save VRAM [config/config.py:34]() |
| **Optimization** | `GRAD_ACCUM_STEPS` | Micro-batches per optimizer step [config/config.py:35]() |
| **Checkpoints** | `T_KEEP_LAST_CHECKPOINTS` | Retention policy for periodic saves [config/config.py:27]() |

For details, see [Configuration System](#3.2).

## Checkpoint Management

The system implements a robust checkpointing mechanism. `resolve_resume_path` allows training to continue from the "latest" available checkpoint or a specific file [scripts/train_transformer.py:138-154](). Checkpoints include the `model_state_dict`, `optimizer_state_dict`, and training metadata such as the `last_completed_step` [scripts/train_transformer.py:192-200]().

```mermaid
flowchart LR
    subgraph "Storage: T_CHECKPOINT_DIR"
        A["checkpoint_step_00001000.pt"]
        B["checkpoint_step_00002000.pt"]
        C["checkpoint_step_00003000.pt"]
    end
    
    subgraph "Logic: list_checkpoints()"
        D["Sort by step number"]
        E["Apply T_KEEP_LAST_CHECKPOINTS"]
    end
    
    A & B & C --> D --> E
```

Sources: [scripts/train_transformer.py:113-135](), [config/config.py:26-28]()

## Conclusion

The Training System provides the infrastructure required to scale from simple character-level models to 3B+ parameter transformers. By centralizing logic for optimization, memory management, and checkpointing, it ensures consistency across different training stages.

For more detailed information, see:
- [Training Loop](#3.1) — Detailed explanation of the training process, including optimizer settings, loss calculation, and VRAM optimization.
- [Configuration System](#3.2) — Description of the configuration parameters and how they affect model architecture and training.

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/train_transformer.py](scripts/train_transformer.py)

</details>



This document describes the training loop implementation in the `train-llm-from-scratch` repository. The training loop is the core component that coordinates the model training process, including forward and backward passes, optimization, evaluation, checkpoint management, and hardware acceleration techniques like Automatic Mixed Precision (AMP) and Gradient Accumulation.

## Overview

The training loop implements a robust supervised learning workflow for transformer language models. It is primarily orchestrated in `scripts/train_transformer.py`, which supports pretraining from scratch or resuming from checkpoints.

```mermaid
flowchart TB
    subgraph "Training Loop Orchestration [scripts/train_transformer.py]"
        direction TB
        A["Initialize/Resume Model & Optimizer"] --> B["Setup AMP Scaler & Data Iterators"]
        B --> C["Main Training Loop"]
        C -->|"Step t"| D["Gradient Accumulation Loop"]
        D -->|"N steps"| E["Forward Pass (AMP) & Loss Calc"]
        E --> F["Backward Pass (Scaled)"]
        F --> G["Optimizer Step & Grad Clipping"]
        G --> H{{"Periodic Tasks?"}}
        H -->|"Eval Step"| I["estimate_loss()"]
        H -->|"Save Step"| J["save_training_checkpoint()"]
        H -->|"LR Decay"| K["set_optimizer_lr()"]
        I & J & K --> C
        C -->|"Max Steps"| L["Final Save & Report"]
    end
```

Sources: [scripts/train_transformer.py:1-250]()

## Initialization and Runtime Diagnostics

Before training starts, the system performs environment checks and estimates resource requirements. The `get_device_report` function identifies CUDA availability and VRAM capacity [scripts/train_transformer.py:32-57](). 

A critical helper, `estimate_memory_budget`, calculates the expected VRAM floor for the model and optimizer state (approx. 16 bytes per parameter for AdamW in FP32/AMP) to warn users of potential Out-Of-Memory (OOM) errors before allocation [scripts/train_transformer.py:72-91]().

```mermaid
graph LR
    subgraph "Resource Budgeting"
        A["Model Parameters"] --> B["estimate_memory_budget"]
        C["Optimizer State (AdamW)"] --> B
        D["AMP Master Weights"] --> B
        B --> E["Predicted VRAM Floor"]
        E -- "Compare" --> F["GPU Total Memory"]
    end
```

Sources: [scripts/train_transformer.py:32-91]()

## Optimizer and Learning Rate Management

The training loop uses the AdamW optimizer. The learning rate schedule is managed via a simple step-decay strategy.

*   **Optimizer Configuration**: Configured via `configure_optimizer` (or manually in pretraining) to apply weight decay only to 2D tensors (weights) and not 1D tensors (biases/norms) [src/utils/post_training_utils.py:101-140]().
*   **LR Decay**: The `lr_for_step` function determines if the current step has passed the `t_lr_decay_step` threshold, returning either `t_lr` or `t_lr_decayed` [scripts/train_transformer.py:160-165]().
*   **LR Application**: `set_optimizer_lr` updates the `param_groups` of the optimizer during the loop [scripts/train_transformer.py:167-171]().

Sources: [scripts/train_transformer.py:155-171](), [src/utils/post_training_utils.py:101-140]()

## Execution Features

The loop incorporates several advanced training techniques to improve efficiency and stability:

### 1. Automatic Mixed Precision (AMP)
The loop uses `torch.cuda.amp.autocast` and `GradScaler` to perform forward passes in BF16 or FP16 while maintaining a master copy of weights in FP32. This reduces VRAM usage and speeds up computation on modern GPUs [scripts/train_transformer.py:228-232]().

### 2. Gradient Accumulation
To simulate larger batch sizes than the GPU memory can hold, gradients are accumulated over `grad_accum_steps`. The optimizer step is only called once every N iterations [scripts/train_transformer.py:214-220]().

### 3. Gradient Checkpointing
If enabled, `model.gradient_checkpointing_on()` is called, which trades compute for memory by re-calculating activations during the backward pass instead of storing them [scripts/train_transformer.py:210-212]().

### 4. Gradient Clipping
To prevent exploding gradients, `torch.nn.utils.clip_grad_norm_` is applied before the optimizer step, ensuring the global norm does not exceed the configured threshold [scripts/train_transformer.py:245-246]().

Sources: [scripts/train_transformer.py:200-250]()

## Checkpoint Management

The system supports periodic checkpointing and seamless resumption. 

*   **Saving**: `save_training_checkpoint` serializes the `model_state_dict`, `optimizer_state_dict`, current `step`, and loss history [scripts/train_transformer.py:173-200]().
*   **Resuming**: `resolve_resume_path` allows users to specify "latest" to automatically find the most recent file in the checkpoint directory [scripts/train_transformer.py:138-153]().
*   **Structure**: Checkpoints are stored in a directory derived from the output path (e.g., `model_checkpoints/`) with filenames like `checkpoint_step_00001000.pt` [scripts/train_transformer.py:107-116]().

```mermaid
classDiagram
    class CheckpointPayload {
        +model_state_dict: Dict
        +optimizer_state_dict: Dict
        +losses: List[float]
        +step: int
        +train_config: Dict
    }
    class CheckpointManager {
        +list_checkpoints(dir)
        +resolve_resume_path(resume, dir)
        +save_training_checkpoint(path, model, optimizer, ...)
    }
    CheckpointManager ..> CheckpointPayload : creates/loads
```

Sources: [scripts/train_transformer.py:94-153](), [scripts/train_transformer.py:173-200]()

## Evaluation and Loss Estimation

The `estimate_loss` function provides a noise-reduced estimate of model performance by averaging over multiple batches (`t_eval_iters`) on both training and development splits [scripts/train_transformer.py:37-77]().

1.  **Mode Switch**: Sets `model.eval()` to disable dropout.
2.  **No Grad**: Uses `torch.no_grad()` to save memory and compute.
3.  **Iteration**: Iterates through the data, accumulating cross-entropy loss.
4.  **Mode Restore**: Sets `model.train()` before returning to the main loop.

Sources: [scripts/train_transformer.py:37-77]()

## Training Configuration Parameters

| Parameter | Source | Description |
| :--- | :--- | :--- |
| `t_train_steps` | `config.py` | Total iterations to run. |
| `t_eval_steps` | `config.py` | Interval for running `estimate_loss`. |
| `t_checkpoint_steps`| `config.py` | Interval for saving periodic `.pt` files. |
| `t_grad_accum` | `config.py` | Number of steps to accumulate gradients before updating. |
| `t_lr` | `config.py` | Initial learning rate. |
| `t_lr_decay_step` | `config.py` | The step index where LR drops to `t_lr_decayed`. |

Sources: [config/config.py:1-50](), [scripts/train_transformer.py:160-165]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/__init__.py](config/__init__.py)
- [config/config.py](config/config.py)

</details>



The Configuration System defines all parameters that control the transformer model's architecture and training process in the `train-llm-from-scratch` repository. It encompasses two primary systems: a legacy configuration for pretraining and a modern, dataclass-based system for post-training alignment stages.

Sources: [config/__init__.py:1-3]()

## Configuration Structure

The configuration system is partitioned into two distinct paradigms:
1.  **Legacy Pretraining Config**: Located in [config/config.py](), using global constants and a `default_config` dictionary.
2.  **Post-Training Config**: Described in [config/__init__.py](), utilizing dataclasses and JSON loaders for stages like SFT, DPO, and GRPO.

### Pretraining Configuration Flow

The pretraining configuration organizes parameters into categories that affect model size, data paths, and training optimization.

```mermaid
graph TD
    subgraph "config/config.py"
        ma["Model Architecture Params"]
        dp["Data Path Params"]
        tp["Training Params"]
        mo["Memory Optimization Knobs"]
        dc["Device Configuration"]
    end
    
    subgraph "Model Components"
        transformer["Transformer Class"]
        block["Block Class"]
        mha["MultiHeadAttention Class"]
    end
    
    subgraph "Training Engine"
        train_loop["Training Loop"]
        optim["AdamW Optimizer"]
        amp["torch.cuda.amp (AMP)"]
    end
    
    ma --> transformer
    ma --> block
    ma --> mha
    
    tp --> train_loop
    tp --> optim
    
    mo --> amp
    mo --> block
    
    dc --> transformer
    dc --> train_loop
```

Sources: [config/config.py:1-68](), [config/__init__.py:1-3]()

## Parameter Categories (Pretraining)

### Model Architecture Parameters
These parameters define the physical structure of the 3 Billion parameter default model.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `VOCAB_SIZE` | Number of unique tokens in the vocabulary | 50304 |
| `CONTEXT_LENGTH` | Maximum sequence length for the model | 512 |
| `N_EMBED` | Dimension of the embedding space | 2048 |
| `N_HEAD` | Number of attention heads in each transformer block | 16 |
| `N_BLOCKS` | Number of transformer blocks in the model | 64 |

Sources: [config/config.py:5-10]()

### Training and Data Parameters
These control the optimization schedule and dataset locations.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `TRAIN_PATH` | File path for the training dataset | "data/train/pile_train.h5" |
| `T_BATCH_SIZE` | Number of samples per training batch | 32 |
| `T_TRAIN_STEPS` | Total number of training steps | 200000 |
| `T_LR` | Initial learning rate for training | 5e-4 |
| `T_LR_DECAY_STEP`| Step at which to decay the learning rate | 50000 |
| `T_OUT_PATH` | Path to save the trained model | "models/transformer_B.pt" |

Sources: [config/config.py:12-25]()

### Memory Optimization Knobs
Added to allow large configurations to fit in limited VRAM (e.g., for consumer GPUs).

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `USE_AMP` | Enables bf16/fp16 autocast | False |
| `AMP_DTYPE` | Data type for AMP ("bf16" or "fp16") | "bf16" |
| `USE_GRADIENT_CHECKPOINTING` | Recompute activations in backward pass | False |
| `GRAD_ACCUM_STEPS` | Micro-batches per optimizer step | 1 |

Sources: [config/config.py:30-35]()

## Impact on Code Entities

The configuration parameters are injected into specific code entities during initialization. The following diagram maps the `default_config` keys to the internal attributes of the Transformer architecture.

```mermaid
graph LR
    subgraph "Code Entity Space"
        T["Transformer (model.py)"]
        B["Block (model.py)"]
        MHA["MultiHeadAttention (model.py)"]
    end

    subgraph "Config Space (config/config.py)"
        C_VE["vocab_size"]
        C_CL["context_length"]
        C_NE["n_embed"]
        C_NH["n_head"]
        C_NB["n_blocks"]
        C_GC["use_gradient_checkpointing"]
    end

    C_VE -->|sets| T
    C_CL -->|sets| T
    C_NE -->|sets| T
    C_NE -->|sets| B
    C_NH -->|sets| MHA
    C_NB -->|determines len| T
    C_GC -->|toggles| B
```

Sources: [config/config.py:42-68]()

## Unified Configuration Dictionary

The legacy system aggregates all constants into a `default_config` dictionary. This dictionary is the primary interface used by the training scripts to configure the `Transformer` model and the `AdamW` optimizer.

```python
default_config = {
    'vocab_size': VOCAB_SIZE,
    'context_length': CONTEXT_LENGTH,
    'n_embed': N_EMBED,
    'n_head': N_HEAD,
    'n_blocks': N_BLOCKS,
    'train_path': TRAIN_PATH,
    'dev_path': DEV_PATH,
    't_batch_size': T_BATCH_SIZE,
    't_context_length': T_CONTEXT_LENGTH,
    't_train_steps': T_TRAIN_STEPS,
    't_eval_steps': T_EVAL_STEPS,
    't_eval_iters': T_EVAL_ITERS,
    't_lr_decay_step': T_LR_DECAY_STEP,
    't_lr': T_LR,
    't_lr_decayed': T_LR_DECAY_STEP,
    't_out_path': T_OUT_PATH,
    't_checkpoint_steps': T_CHECKPOINT_STEPS,
    't_keep_last_checkpoints': T_KEEP_LAST_CHECKPOINTS,
    't_checkpoint_dir': T_CHECKPOINT_DIR,
    'use_amp': USE_AMP,
    'amp_dtype': AMP_DTYPE,
    'use_gradient_checkpointing': USE_GRADIENT_CHECKPOINTING,
    'grad_accum_steps': GRAD_ACCUM_STEPS,
    'report_memory_budget': REPORT_MEMORY_BUDGET,
    'device': DEVICE,
}
```

Sources: [config/config.py:42-68]()

## Post-Training Configuration System

The post-training suite (SFT, DPO, PPO, etc.) uses a more modular approach. As noted in the package docstring, this includes:
*   **Dataclasses**: Defined in `config.post_training_config` to provide type-safe configuration for alignment stages.
*   **JSON Loaders**: Located in `config.loader` to allow dynamic loading of experiment settings without modifying Python files.

This system allows the `run_posttraining.sh` script to chain multiple stages together, passing distinct JSON configuration files to each stage's entry point (e.g., `train_sft.py`, `train_ppo.py`).

Sources: [config/__init__.py:1-3]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_loader/__init__.py](data_loader/__init__.py)
- [data_loader/data_loader.py](data_loader/data_loader.py)
- [scripts/data_download.py](scripts/data_download.py)
- [scripts/data_preprocess.py](scripts/data_preprocess.py)

</details>



The Data Pipeline is the foundation of the language model training process in the `train-llm-from-scratch` repository. It handles the workflow from acquiring raw data to delivering properly formatted token batches to the training loop. This page covers the complete data processing workflow from raw text acquisition to batch generation.

For information about how these batches are used during training, see [Training System](#3).

## Overview

The Data Pipeline consists of three main components:

1.  **Data Download**: Acquires raw text data from the PILE dataset.
2.  **Data Preprocessing**: Tokenizes text into token IDs and stores in HDF5 format.
3.  **Data Loading**: Provides batched token sequences during training, including specialized iterators for post-training.

For details on the acquisition and preprocessing scripts, see [Data Acquisition and Preprocessing](#4.1). For details on the iterators used during training, see [Data Loading](#4.2).

## Data Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Data Pipeline Flow"
        A["download_dataset() <br> in scripts/data_download.py"] --> |"PILE .jsonl.zst files"| B["process_files() <br> in scripts/data_preprocess.py"]
        B --> |"HDF5 token dataset"| C["get_batch_iterator() <br> in data_loader/data_loader.py"]
    end
    
    C --> |"xb, yb tensor batches"| D["Training Loop"]
```

Sources:
- [scripts/data_download.py:29-57]()
- [scripts/data_preprocess.py:10-80]()
- [data_loader/data_loader.py:6-63]()

## Data Download

The first stage of the pipeline handles downloading raw data from the PILE dataset, which is hosted on Hugging Face.

### Download Process

```mermaid
flowchart TD
    A["Start"] --> B{"Check if files already exist"}
    B -->|"No"| C["download_file()"]
    B -->|"Yes"| D["Skip download"]
    C --> |"Save using tqdm progress bar"| E[".jsonl.zst files in data/train and data/val"]
    D --> F["End"]
    E --> F
```

The `download_dataset` function [scripts/data_download.py:29-57]() manages the retrieval of the PILE dataset:

1.  Downloads validation data from `VAL_URL` [scripts/data_download.py:9]().
2.  Downloads training data files from `TRAIN_URLS` [scripts/data_download.py:10]() (up to 65 files).
3.  Stores files in user-specified directories using `requests` streaming [scripts/data_download.py:22]().
4.  Skips files that have already been downloaded to save bandwidth.
5.  Shows download progress with `tqdm`.

For more details, see [Data Acquisition and Preprocessing](#4.1).

Sources:
- [scripts/data_download.py:8-11]()
- [scripts/data_download.py:12-28]()
- [scripts/data_download.py:29-57]()
- [scripts/data_download.py:62-78]()

## Data Preprocessing

The second stage converts the downloaded raw text data into tokenized format suitable for training.

### Preprocessing Workflow

```mermaid
flowchart TD
    A["Input .jsonl.zst files"] --> B["zstd.open()"]
    B --> C["json.loads()"]
    C --> D["Extract 'text' field"]
    D --> E["tiktoken.encode()"]
    E --> F["Append <|endoftext|> token"]
    F --> G["Store in HDF5 'tokens' dataset"]
```

The `process_files` function [scripts/data_preprocess.py:10-80]() implements the preprocessing logic:

1.  Opens compressed JSONL files using `zstandard` [scripts/data_preprocess.py:46]().
2.  Parses each line as a JSON object [scripts/data_preprocess.py:51]().
3.  Extracts text from the `text` field and tokenizes using `tiktoken` (default: `r50k_base`) [scripts/data_preprocess.py:29-56]().
4.  Appends an `<|endoftext|>` token to each sequence [scripts/data_preprocess.py:56]().
5.  Stores token IDs in an HDF5 `tokens` dataset [scripts/data_preprocess.py:34]() for efficient random access during training.

For more details, see [Data Acquisition and Preprocessing](#4.1).

Sources:
- [scripts/data_preprocess.py:10-79]()
- [scripts/data_preprocess.py:81-116]()

## Data Loading

The final stage of the pipeline provides batches of tokens to the training loop using the `get_batch_iterator` function [data_loader/data_loader.py:6-63]().

### Data Loading Process

```mermaid
flowchart TD
    A["HDF5 file with 'tokens' dataset"] --> B["h5py.File()"]
    B --> C["Calculate n_examples"]
    C --> D["Shuffle example indices"]
    D --> E["Select batch indices"]
    E --> F["Extract token sequences"]
    F --> G["Split into xb and yb tensors"]
    G --> H["Yield batch to training loop"]
    H --> I{"End of examples?"}
    I -->|"Yes"| J["Shuffle and reset"]
    I -->|"No"| E
    J --> K["Increment epoch counter"]
    K --> E
```

The data loading component:

1.  Opens the HDF5 file containing tokenized data [data_loader/data_loader.py:20]().
2.  Calculates the number of possible sequences based on `context_length` [data_loader/data_loader.py:29]().
3.  Shuffles indices for randomized access [data_loader/data_loader.py:33]().
4.  Extracts sequences of length `context_length + 1` [data_loader/data_loader.py:52]().
5.  Splits into input sequences (`xb`) and target sequences (`yb`) [data_loader/data_loader.py:55-56]().
6.  Yields batches as PyTorch tensors.
7.  Tracks and reports epoch completions [data_loader/data_loader.py:45]().

For details on SFT, Preference, and RL-prompt iterators, see [Data Loading](#4.2).

### Batch Formation

```mermaid
flowchart LR
    subgraph "Original Token Sequence"
        A["Token 0"] --> B["Token 1"] --> C["Token 2"] --> D["..."] --> E["Token N"]
    end
    
    subgraph "Input Sequence (xb)"
        A2["Token 0"] --> B2["Token 1"] --> C2["Token 2"] --> D2["..."] --> E2["Token context_length-1"]
    end
    
    subgraph "Target Sequence (yb)"
        B3["Token 1"] --> C3["Token 2"] --> D3["..."] --> E3["Token context_length-1"] --> F3["Token context_length"]
    end
```

Sources:
- [data_loader/data_loader.py:6-62]()
- [data_loader/__init__.py:1]()

## Data Format Transformations

The following diagram illustrates how data is transformed throughout the pipeline, bridging the natural language space to code entities:

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        A1["Raw Text in JSONL"]
    end
    
    subgraph "Code Entity Space"
        B1["tiktoken.get_encoding('r50k_base')"]
        C1["h5py.File('tokens')"]
        D1["torch.Tensor (xb, yb)"]
    end
    
    A1 -->|"scripts/data_preprocess.py"| B1
    B1 -->|"scripts/data_preprocess.py"| C1
    C1 -->|"data_loader/data_loader.py"| D1
```

Sources:
- [scripts/data_preprocess.py:29-64]()
- [data_loader/data_loader.py:52-56]()

## Usage Examples

### Downloading the Dataset

```bash
python scripts/data_download.py --train_max 5 --train_dir data/train --val_dir data/val
```

### Preprocessing the Dataset

```bash
python scripts/data_preprocess.py --train_dir data/train --val_dir data/val \
  --out_train_file data/train/pile_train.h5 --out_val_file data/val/pile_dev.h5 \
  --tokenizer_name r50k_base --max_data 1000
```

### Integrating with Training Loop

```python
from data_loader.data_loader import get_batch_iterator

train_iter = get_batch_iterator(
    data_path="data/train/pile_train.h5",
    batch_size=32,
    context_length=1024,
    device="cuda"
)

# In training loop
for xb, yb in train_iter:
    # xb: input sequences [32, 1024]
    # yb: target sequences [32, 1024]
    ...
```

Sources:
- [scripts/data_download.py:58-78]()
- [scripts/data_preprocess.py:81-116]()
- [data_loader/data_loader.py:64-78]()

---

# Page: Data Acquisition and Preprocessing

# Data Acquisition and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/01_data_pipeline.md](docs/01_data_pipeline.md)
- [scripts/data_download.py](scripts/data_download.py)
- [scripts/data_preprocess.py](scripts/data_preprocess.py)

</details>



This document details the data acquisition and preprocessing pipeline for the `train-llm-from-scratch` project. The system downloads the PILE dataset, processes it by tokenizing the text data, and stores it in an efficient format ready for model training.

## Overview

The data acquisition and preprocessing system consists of two main components:

1.  **Data Download**: Retrieves the PILE dataset files from HuggingFace.
2.  **Data Preprocessing**: Tokenizes text and converts it to a numerical format stored in HDF5 files.

This pipeline prepares raw text data to be efficiently consumed by the transformer model during training.

### Data Flow and Code Entities

The following diagram bridges the natural language space to the specific code entities responsible for data movement.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        HF["HuggingFace PILE Dataset"]
        ZST["Compressed JSONL.ZST"]
        TOK["Integer Tokens"]
        H5["HDF5 Storage"]
    end

    subgraph "Code Entity Space"
        DOWNLOAD["scripts/data_download.py"]
        PREPROCESS["scripts/data_preprocess.py"]
        TIK["tiktoken (r50k_base)"]
        H5PY["h5py.File"]
    end

    HF -- "download_dataset()" --> DOWNLOAD
    DOWNLOAD -- "writes to disk" --> ZST
    ZST -- "zstd.open()" --> PREPROCESS
    PREPROCESS -- "enc.encode()" --> TIK
    TIK -- "returns IDs" --> PREPROCESS
    PREPROCESS -- "dataset.resize()" --> H5PY
    H5PY -- "stores tokens" --> H5
```

Sources: [scripts/data_download.py:29-56](), [scripts/data_preprocess.py:10-79](), [docs/01_data_pipeline.md:50-62]()

## Data Download System

The data download component fetches the PILE dataset (specifically the `pile-uncopyrighted` version) from HuggingFace's repository. It handles both validation and training data files, which are stored in compressed `.jsonl.zst` format [scripts/data_download.py:8-10]().

### Implementation Details

The download system is implemented in `scripts/data_download.py`. The `download_file` function uses the `requests` library with `stream=True` to handle large files without exhausting memory [scripts/data_download.py:12-27]().

```mermaid
classDiagram
    class data_download_py {
        +BASE_URL: str
        +VAL_URL: str
        +TRAIN_URLS: List[str]
        +download_file(url, file_name)
        +download_dataset(val_url, train_urls, val_dir, train_dir, max_train_files)
        +main()
    }
    
    data_download_py ..> requests : uses
    data_download_py ..> tqdm : displays progress
```

Sources: [scripts/data_download.py:7-28]()

### Data Sources and Local Storage

The system targets the `monology/pile-uncopyrighted` repository [scripts/data_download.py:8]().

*   **Validation**: A single file `val.jsonl.zst` [scripts/data_download.py:9]().
*   **Training**: Up to 65 shards (00 to 64) [scripts/data_download.py:10]().

The script ensures local directories exist using `os.makedirs` before initiating downloads [scripts/data_download.py:70-72]().

### Command-Line Interface

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--train_max` | 1 | Max number of training files to download [scripts/data_download.py:64](). |
| `--train_dir` | `data/train` | Directory for storing training data [scripts/data_download.py:65](). |
| `--val_dir` | `data/val` | Directory for storing validation data [scripts/data_download.py:66](). |

Sources: [scripts/data_download.py:62-68]()

## Data Preprocessing System

After downloading, raw text is converted into a format suitable for training. The system uses `tiktoken` for efficient BPE tokenization and `h5py` for high-performance storage [scripts/data_preprocess.py:4-5]().

### Preprocessing Workflow

The `process_files` function in `scripts/data_preprocess.py` implements the following logic:

1.  **Initialization**: Loads the tokenizer via `tiktoken.get_encoding(tokenizer_name)` [scripts/data_preprocess.py:29]().
2.  **HDF5 Setup**: Creates an HDF5 file and an initial empty dataset named `tokens` with `maxshape=(None,)` to allow dynamic resizing [scripts/data_preprocess.py:32-34]().
3.  **Extraction**: Iterates through `.jsonl.zst` files, decompressing them on-the-fly with `zstandard` [scripts/data_preprocess.py:46]().
4.  **Tokenization**: For every JSON line, it extracts the `text` field and encodes it [scripts/data_preprocess.py:51-56]().
5.  **Appending**: It appends the `<|endoftext|>` token (ID 50256 in `r50k_base`) to every document to serve as a separator [scripts/data_preprocess.py:56](), [docs/01_data_pipeline.md:48-59]().
6.  **Storage**: Resizes the HDF5 dataset and writes the new token IDs [scripts/data_preprocess.py:60-64]().

### Tokenization Strategy

The repository standardizes on the OpenAI **`r50k_base`** tokenizer [docs/01_data_pipeline.md:47]().
*   **Vocab Size**: 50,304 [docs/01_data_pipeline.md:48]().
*   **Special Tokens**: Only `<|endoftext|>` is used for pretraining [docs/01_data_pipeline.md:48]().
*   **Encoding**: Uses `enc.encode(text + "<|endoftext|>", allowed_special={'<|endoftext|>'})` to ensure the EOT token is correctly handled [scripts/data_preprocess.py:56]().

### Data Layout in HDF5

The resulting HDF5 file contains a flat array of tokens. This structure allows the data loader to perform fast random-access slicing of `context_length + 1` windows for next-token prediction [docs/01_data_pipeline.md:69-70]().

```mermaid
flowchart LR
    subgraph "HDF5 File Structure"
        direction LR
        DS["Dataset: 'tokens'"]
        DS --- T1["Token 1"]
        DS --- T2["Token 2"]
        DS --- TE["EOT (50256)"]
        DS --- T3["Token 3"]
    end
    
    subgraph "Logic in scripts/data_preprocess.py"
        direction TB
        RE["dataset.resize()"]
        WR["dataset[start:end] = encoded"]
    end

    RE --> DS
    WR --> DS
```

Sources: [scripts/data_preprocess.py:32-65](), [docs/01_data_pipeline.md:50-62]()

### Command-Line Interface (Preprocessing)

| Argument | Default | Description |
| :--- | :--- | :--- |
| `--out_train_file` | `data/train/pile_train.h5` | Path to the output training HDF5 file [scripts/data_preprocess.py:89](). |
| `--tokenizer_name` | `r50k_base` | Name of the tiktoken tokenizer to use [scripts/data_preprocess.py:91](). |
| `--max_data` | 1000 | Max JSON objects to process per file [scripts/data_preprocess.py:92](). |

Sources: [scripts/data_preprocess.py:86-92]()

## Integration with Training System

The preprocessed HDF5 files are consumed by `data_loader/data_loader.py`. By using HDF5, the system avoids loading the entire dataset into RAM, instead utilizing disk-based random access which is critical for large datasets like the PILE [docs/01_data_pipeline.md:53-54]().

For more information on how this data is served to the model, see [Data Loading](4.2).

Sources: [docs/01_data_pipeline.md:69-70](), [scripts/data_preprocess.py:31-35]()

---

# Page: Data Loading

# Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_loader/__init__.py](data_loader/__init__.py)
- [data_loader/data_loader.py](data_loader/data_loader.py)

</details>



## Purpose and Scope

This document details the data loading system in the `train-llm-from-scratch` repository, focusing on how tokenized data is loaded from persistent storage and prepared as batches for model training. The data loading component acts as the bridge between preprocessed data and the training system, providing an efficient mechanism for feeding tokenized text sequences to the transformer model. It covers the core HDF5 iterator for pretraining and introduces the expanded scope of post-training iterators.

For information about how raw data is acquired and preprocessed before loading, see [Data Acquisition and Preprocessing](#4.1).

Sources: [data_loader/__init__.py:1-1](), [data_loader/data_loader.py:6-62]()

## Data Loading Architecture

The data loading system implements a continuous batch generation mechanism that reads from HDF5 storage and produces training-ready tensor batches. The system is designed to handle large datasets efficiently while maintaining randomization for better training through random access indexing.

```mermaid
flowchart LR
    subgraph "Storage Layer"
        hdf5["HDF5 File
        (tokens dataset)"]
    end
    
    subgraph "Batch Iterator [get_batch_iterator]"
        open["h5py.File(data_path, 'r')"]
        calc["Calculate n_examples"]
        shuffle["np.random.shuffle(example_idxs)"]
        select["Select Random Sequences"]
        split["Split xb / yb"]
        yield["yield xb, yb"]
        epoch["Track epochs"]
    end
    
    subgraph "Training System"
        model["Transformer Model"]
    end
    
    hdf5 --> open
    open --> calc
    calc --> shuffle
    shuffle --> select
    select --> split
    split --> yield
    yield --> model
    yield -.-> epoch
    epoch -.-> shuffle
```

Sources: [data_loader/data_loader.py:6-62]()

## Batch Iterator Implementation

The core of the data loading system is the `get_batch_iterator` function, which creates an iterator that continuously generates batches of tokenized data from an HDF5 file.

```mermaid
classDiagram
    class get_batch_iterator {
        +str data_path
        +int batch_size
        +int context_length
        +str device
        +yield(Tensor xb, Tensor yb)
    }
    
    class BatchProcessing {
        +h5py.File dataset
        +int n_examples
        +ndarray example_idxs
        +int counter
        +int epochs
        +__next__() xb, yb
    }
    
    get_batch_iterator --> BatchProcessing : implements
```

### Key Components and Parameters

The batch iterator accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_path` | str | Path to the HDF5 file containing tokenized data [data_loader/data_loader.py:11]() |
| `batch_size` | int | Number of sequences in each batch [data_loader/data_loader.py:12]() |
| `context_length` | int | Length of each sequence [data_loader/data_loader.py:13]() |
| `device` | str | Device to load the data onto ('cpu' or 'cuda') [data_loader/data_loader.py:14]() |

Sources: [data_loader/data_loader.py:6-16]()

### Batch Generation Process

The batch generation follows a well-defined process:

1. **Dataset Access**: Opens the HDF5 file in read mode and extracts the `tokens` dataset [data_loader/data_loader.py:20-23]().
2. **Examples Calculation**: Computes `n_examples = (dataset_size - 1) // context_length` [data_loader/data_loader.py:29]().
3. **Index Randomization**: Creates an array of indices `example_idxs` and shuffles them using `np.random.shuffle` [data_loader/data_loader.py:32-33]().
4. **Continuous Iteration**: Implements a `while True` loop to provide an infinite stream of batches [data_loader/data_loader.py:39]().
5. **Epoch Handling**: When `counter + batch_size > n_examples`, it reshuffles indices, resets the counter, and increments the `epochs` counter [data_loader/data_loader.py:41-46]().
6. **Tensor Generation**: Retrieves sequences by slicing the HDF5 dataset directly at `idx:idx+context_length+1` [data_loader/data_loader.py:52]().

Sources: [data_loader/data_loader.py:19-62]()

## Token Sequence Processing

The system implements the standard next-token prediction paradigm by shifting sequences.

```mermaid
flowchart TD
    subgraph "Token Sequence Extraction [dataset slicing]"
        direction LR
        t0["Token[0]"] --> t1["Token[1]"] --> t2["Token[2]"] --> t3["..."] --> tn["Token[context_length]"]
        
        subgraph "Input Sequence (xb)"
            t0x["Token[0]"] --> t1x["Token[1]"] --> t2x["..."] --> tnx["Token[context_length-1]"]
        end
        
        subgraph "Target Sequence (yb)"
            t1y["Token[1]"] --> t2y["Token[2]"] --> t3y["..."] --> tny["Token[context_length]"]
        end
    end
```

For each sequence:
1. A chunk of `context_length + 1` tokens is extracted [data_loader/data_loader.py:52]().
2. `xb` (input) takes indices `[:context_length]` [data_loader/data_loader.py:55]().
3. `yb` (target) takes indices `[1:context_length+1]` [data_loader/data_loader.py:56]().
4. Both are moved to the target `device` using `.to(device)` [data_loader/data_loader.py:55-56]().

Sources: [data_loader/data_loader.py:52-56]()

## Post-Training Iterators

Beyond standard pretraining, the `data_loader` module is structured to support specialized iterators for alignment stages:

*   **SFT Iterator**: Handles instruction-response pairs with chat template formatting.
*   **Preference Iterator**: Loads paired (chosen/rejected) responses for DPO or Reward Model training.
*   **RL-Prompt Iterator**: Provides prompts for rollout generation in PPO and GRPO.

These are initialized via the `data_loader` package interface.

Sources: [data_loader/__init__.py:1-1]()

## Implementation Details

### HDF5 Random Access Efficiency

The implementation leverages `h5py`'s ability to perform lazy loading. By only accessing `dataset[idx:idx+context_length+1]`, the system avoids loading the entire multi-gigabyte dataset into RAM, allowing training on datasets larger than available system memory.

Sources: [data_loader/data_loader.py:20-23](), [data_loader/data_loader.py:52]()

### Batch Shape and Device Placement

The batch iterator produces tensors with the following shapes:

| Tensor | Shape | Description |
|--------|-------|-------------|
| `xb` (input) | `[batch_size, context_length]` | Input token sequences |
| `yb` (target) | `[batch_size, context_length]` | Target token sequences (shifted by 1) |

Sources: [data_loader/data_loader.py:55-56]()

## Example Usage

The data loader is typically consumed within a training loop:

```python
# Initialize the batch iterator
iterator = get_batch_iterator(
    data_path="data/preprocessed.h5", 
    batch_size=32, 
    context_length=1024, 
    device="cuda"
)

# Use in training loop
for step in range(max_steps):
    xb, yb = next(iterator) # Yields tensors on GPU
    # ... model(xb, yb) ...
```

Sources: [data_loader/data_loader.py:64-78]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/09_inference.md](docs/09_inference.md)
- [scripts/generate_text.py](scripts/generate_text.py)

</details>



This document explains how the text generation system works in the `train-llm-from-scratch` repository. It covers the process of using a trained transformer model to generate new text based on an initial prompt, supporting both raw base model continuation and instruction-tuned chat interactions.

## Overview

The text generation system allows users to perform inference with trained language models. The system has evolved from a simple raw continuation script to a more robust inference layer capable of handling multiple post-training stages (SFT, DPO, PPO, GRPO).

```mermaid
flowchart LR
    subgraph "Text Generation Pipeline"
        A["Input Prompt"] --> B["Tokenization (tiktoken)"]
        B --> C["Context Tensor"]
        C --> D["Transformer.generate()"]
        D --> E["Autoregressive Loop"]
        E --> F["Generated IDs"]
        F --> G["Detokenization"]
        G --> H["Output Text"]
    end
```

Sources: [scripts/generate_text.py:14-54](), [docs/09_inference.md:18-30]()

## Generation Components

The text generation functionality is implemented through several scripts and classes depending on the model's training stage:

1.  **Transformer.generate()**: The core autoregressive method within the model architecture.
2.  **generate_text.py**: The legacy script for raw continuation from base model checkpoints.
3.  **chat.py / inference.py**: The advanced inference suite that handles chat templates and sampling parameters.

```mermaid
classDiagram
    class "Transformer" {
        +generate(idx, max_new_tokens)
    }
    
    class "generate_text.py" {
        +load_checkpoint(model_path, device)
        +generate_text(model_path, input_text, max_new_tokens)
    }

    class "inference.py" {
        +load_model_from_ckpt(ckpt_path)
        +generate_reply(model, user_text, raw)
    }
    
    "generate_text.py" --> "Transformer" : calls
    "inference.py" --> "Transformer" : calls
```

Sources: [src/models/transformer.py:96-114](), [scripts/generate_text.py:31-49](), [docs/09_inference.md:36-55]()

## Core Generation Logic

The `generate` method in the `Transformer` class implements the standard autoregressive loop. It generates tokens one at a time by cropping the sequence to the `context_length` and sampling from the model's predicted logits.

| Logic Step | Code Implementation |
| :--- | :--- |
| **Context Cropping** | `idx_cond = idx[:, -self.context_length:]` |
| **Forward Pass** | `logits, _ = self(idx_cond)` |
| **Logit Selection** | `logits = logits[:, -1, :]` |
| **Sampling** | `idx_next = torch.multinomial(F.softmax(logits, dim=-1), num_samples=1)` |
| **Concatenation** | `idx = torch.cat((idx, idx_next), dim=1)` |

Sources: [src/models/transformer.py:96-114]()

## Checkpoint Loading and Compatibility

The system supports loading checkpoints from various training stages. The inference logic is designed to be defensive, handling `module.` prefixes from Distributed Data Parallel (DDP) and `transformer.` prefixes from reward-head models.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P["User Prompt"]
        C["Model Checkpoint (.pt)"]
    end

    subgraph "Code Entity Space"
        C --> L["load_checkpoint() / load_model_from_ckpt()"]
        L --> S["state_dict cleanup (removeprefix)"]
        S --> T["Transformer.load_state_dict()"]
        P --> E["tiktoken.encode_ordinary()"]
        E --> G["Transformer.generate()"]
        G --> D["tiktoken.decode()"]
    end

    D --> O["Final Response"]
```

Sources: [scripts/generate_text.py:8-12](), [docs/09_inference.md:36-45](), [scripts/generate_text.py:38-44]()

## Chat vs. Raw Generation

The repository distinguishes between raw text continuation and instruction-following "chat" mode.

### Raw Continuation
Used for base models. The input text is treated as a prefix, and the model continues the sequence without any structural formatting. This is the default behavior of `scripts/generate_text.py`.

### Chat Mode
Used for SFT, DPO, PPO, and GRPO models. The input is wrapped in a chat template (e.g., `<|user|>\n...\n<|assistant|>\n`) before being passed to the model. The inference logic also handles the removal of EOT (End of Text) terminators during decoding.

Sources: [docs/09_inference.md:47-67](), [scripts/generate_text.py:41-52]()

## Sampling Controls

While the base `Transformer.generate` uses simple multinomial sampling, the advanced inference suite (used in `scripts/chat.py`) introduces standard sampling "knobs":

*   **Greedy**: Deterministic argmax selection, ideal for math and evaluation.
*   **Temperature**: Scales logits to control randomness (higher = more diverse).
*   **Top-P / Top-K**: Truncates the probability distribution to remove the "long tail" of unlikely tokens.

Sources: [docs/09_inference.md:86-91]()

## Usage Examples

### Using the Legacy Script
```bash
python scripts/generate_text.py \
    --model_path checkpoints/model_final.pt \
    --input_text "The future of AI is" \
    --max_new_tokens 50
```

### Using the Advanced Chat Interface
```bash
# For instruction-tuned models
python scripts/chat.py --ckpt checkpoints/sft_model.pt --prompt "Explain gravity"

# For base model raw continuation
python scripts/chat.py --ckpt checkpoints/base_model.pt --raw --prompt "Once upon a time"
```

Sources: [scripts/generate_text.py:56-65](), [docs/09_inference.md:71-81]()

---

# Page: Post-Training Alignment Suite

# Post-Training Alignment Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/03_sft.md](docs/03_sft.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



The Post-Training Alignment Suite provides a comprehensive pipeline to transform a raw pretrained `Transformer` into an instruction-following, preference-aligned, and reasoning-capable assistant. This suite implements five distinct alignment stages, all written in pure PyTorch without external alignment libraries like `trl` or `peft`.

The pipeline follows a standard progression:
1.  **SFT**: Teaching the model to follow instructions and format responses.
2.  **Reward Model**: Training a scalar evaluator to distinguish "good" from "bad" responses.
3.  **DPO**: Directly optimizing the policy using preference pairs without a separate reward model.
4.  **PPO**: Online reinforcement learning using the Reward Model to guide the policy.
5.  **GRPO**: Group-relative optimization (DeepSeek-R1 style) for verifiable reasoning tasks.

### Pipeline Orchestration

The entire suite can be orchestrated via `run_posttraining.sh`, which chains these stages together, ensuring that the output checkpoint of one stage (e.g., SFT) is used as the initialization for the next (e.g., Reward Model or DPO).

#### Post-Training Data Flow
The following diagram illustrates how data entities and model weights flow through the alignment pipeline.

```mermaid
graph TD
    subgraph "Data Space"
        SFT_H5["sft_packed.h5"]
        PREF_H5["preference_packed.h5"]
        PROMPT_H5["prompt_only.h5"]
        GSM_DATA["gsm8k_train.jsonl"]
    end

    subgraph "Code & Execution"
        BASE_CKPT["base_model.pt"]
        
        SFT["train_sft.py"]
        RM["train_reward.py"]
        DPO["train_dpo.py"]
        PPO["train_ppo.py"]
        GRPO["train_grpo.py"]
        
        SFT_CKPT["sft.pt"]
        RM_CKPT["reward_model.pt"]
        DPO_CKPT["dpo_model.pt"]
        PPO_CKPT["ppo_model.pt"]
        GRPO_CKPT["grpo_model.pt"]
    end

    BASE_CKPT --> SFT
    SFT_H5 --> SFT
    SFT --> SFT_CKPT

    SFT_CKPT --> RM
    PREF_H5 --> RM
    RM --> RM_CKPT

    SFT_CKPT --> DPO
    PREF_H5 --> DPO
    DPO --> DPO_CKPT

    SFT_CKPT --> PPO
    RM_CKPT --> PPO
    PROMPT_H5 --> PPO
    PPO --> PPO_CKPT

    SFT_CKPT --> GRPO
    GSM_DATA --> GRPO
    GRPO --> GRPO_CKPT
```
**Sources:** [README.md:16-21](), [docs/03_sft.md:92-93]()

---

### [Supervised Fine-Tuning (SFT)](#6.1)
SFT is the first stage of alignment. It uses `(instruction, response)` pairs to teach the model the assistant role. The implementation uses a masked cross-entropy loss, defined in `sft_loss`, which ensures the model is only penalized for its generated response and not the provided prompt.

*   **Key Component:** `sft_loss` in `src/post_training/sft.py` [docs/03_sft.md:37-49]().
*   **Data Handling:** Uses `get_sft_batch_iterator` to load packed sequences [docs/03_sft.md:72-73]().
*   **For details, see [Supervised Fine-Tuning (SFT)](#6.1).**

### [Reward Model](#6.2)
The Reward Model (RM) is a regression model that learns to output a scalar score representing human preference. It initializes from the SFT checkpoint but replaces the language modeling head with a `RewardModel` head (a linear layer mapping to a single scalar).

*   **Key Component:** `RewardModel` class and Bradley-Terry pairwise loss.
*   **Purpose:** Provides the "reward" signal for PPO.
*   **For details, see [Reward Model](#6.2).**

### [Direct Preference Optimization (DPO)](#6.3)
DPO is an alternative to RLHF that optimizes the policy directly on preference data without training an explicit reward model. The suite includes `dpo_loss`, `orpo_loss`, and `kto_loss` variants. It requires a "reference model" (usually a frozen SFT model) to calculate log-probability ratios.

*   **Key Component:** `dpo_loss` function comparing policy vs. reference logprobs.
*   **Script:** `scripts/train_dpo.py`.
*   **For details, see [Direct Preference Optimization (DPO)](#6.3).**

### [Proximal Policy Optimization (PPO)](#6.4)
PPO is the most complex alignment stage, involving four models (Policy, Value, Reference, and Reward). The implementation uses a `TransformerWithValueHead` to share the backbone between the policy and the value function. It generates rollouts, computes Generalized Advantage Estimation (GAE), and applies the PPO-Clip objective.

*   **Key Component:** `PPOTrainer` and `GAE` computation.
*   **Infrastructure:** Uses `RolloutBatch` to manage experience buffers.
*   **For details, see [Proximal Policy Optimization (PPO)](#6.4).**

### [Group Relative Policy Optimization (GRPO)](#6.5)
GRPO is a modern RL algorithm (popularized by DeepSeek-R1) that eliminates the need for a separate Value model. It optimizes the policy by comparing the rewards of a group of responses generated from the same prompt. This implementation specifically supports "Reinforcement Learning from Verifiable Rewards" (RLVR) for math tasks like GSM8K.

*   **Key Component:** `grpo_loss` and group-based advantage normalization.
*   **Verifiers:** Includes math reward functions to check `<answer>` tags.
*   **For details, see [Group Relative Policy Optimization (GRPO)](#6.5).**

---

### [Shared Post-Training Infrastructure](#6.6)

All stages share a common foundation of utilities located in `src/post_training/`. This infrastructure ensures consistency in how models are loaded, how text is generated during RL rollouts, and how distributed training is handled.

#### Infrastructure Logic Flow
This diagram shows how the shared components are utilized by the various training scripts.

```mermaid
graph LR
    subgraph "Shared Utilities"
        CT["chat_template.py<br/>(encode_chat)"]
        RO["rollouts.py<br/>(RolloutBatch)"]
        UT["utils.py<br/>(load_backbone_from_ckpt)"]
        DDP["distributed.py<br/>(DDPContext)"]
    end

    subgraph "Alignment Stages"
        SFT_S["train_sft.py"]
        DPO_S["train_dpo.py"]
        PPO_S["train_ppo.py"]
        GRPO_S["train_grpo.py"]
    end

    CT --> SFT_S
    CT --> DPO_S
    UT --> SFT_S
    UT --> DPO_S
    UT --> PPO_S
    RO --> PPO_S
    RO --> GRPO_S
    DDP --> SFT_S
    DDP --> DPO_S
    DDP --> PPO_S
    DDP --> GRPO_S
```

*   **Rollout Utilities:** `generate_with_logprobs` and `compute_logprobs` provide the heavy lifting for RL stages [sft_rlhf_guide.ipynb:113-114]().
*   **Optimization Helpers:** `cosine_lr` and `configure_optimizer` provide standard scheduling across all scripts [sft_rlhf_guide.ipynb:116-128]().
*   **Distributed Training:** `DDPContext` manages process groups and device allocation for multi-GPU setups.
*   **For details, see [Shared Post-Training Infrastructure](#6.6).**

**Sources:** [README.md:16-21](), [docs/03_sft.md:58-60](), [sft_rlhf_guide.ipynb:12-22]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/03_sft.md](docs/03_sft.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



Supervised Fine-Tuning (SFT) is the second stage of the training pipeline. While pretraining teaches the model general language patterns, SFT aligns the model to follow instructions by training it on `(instruction, response)` pairs. The core technical distinction in this stage is the use of a **per-token loss mask**, ensuring the model is only penalized for its generated response (the assistant tokens) and not for the prompt provided by the user.

## SFT Data Flow and Architecture

The SFT process transforms a base pretrained model into a chat-aligned model. This is achieved by feeding packed sequences of tokens into the transformer and calculating a specialized loss that ignores the prompt prefix.

### Data Flow Overview
The following diagram illustrates the transition from raw instruction data to the gradient updates performed in `train_sft.py`.

**SFT Training Pipeline**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        DS["Instruction Dataset (JSONL)"]
        PROMPT["User: 'What is 2+2?'"]
        RESP["Assistant: 'The answer is 4.'"]
    end

    subgraph "Code Entity Space: Data Preparation"
        CT["chat_template.py: encode_chat"]
        H5["sft_packed.h5"]
        SBI["sft_dataset.py: get_sft_batch_iterator"]
    end

    subgraph "Code Entity Space: Training Logic"
        MODEL["transformer.py: Transformer"]
        LOSS["sft.py: sft_loss"]
        TSFT["train_sft.py: main loop"]
    end

    DS --> CT
    CT -->|"tokens + loss_mask"| H5
    H5 --> SBI
    SBI -->|"batch: tokens, mask"| TSFT
    TSFT --> MODEL
    MODEL -->|"logits"| LOSS
    LOSS -->|"masked cross-entropy"| TSFT
    TSFT -->|"AdamW.step()"| MODEL
```
Sources: [docs/03_sft.md:19-31](), [src/post_training/chat_template.py:95-120](), [data_loader/sft_dataset.py:10-40]()

## Chat Template and Masking

The SFT stage relies on the `encode_chat` function to format raw dialogue into a sequence the model can process. This function applies a chat template (e.g., `<|user|>\n...\n<|assistant|>\n...`) and generates a `loss_mask`.

*   **Tokens**: The integer IDs representing the full conversation.
*   **Loss Mask**: A binary vector of the same length as the tokens. It contains `0` for user/system prompt tokens and `1` for assistant response tokens.

This masking ensures that the model's weights are only updated based on its ability to predict the next token of the *correct response*, preventing the model from "learning" to generate the user's prompt.

Sources: [docs/03_sft.md:4-11](), [src/post_training/chat_template.py:95-105]()

## The SFT Loss Function (`sft_loss`)

The `sft_loss` function is a specialized version of Cross-Entropy. It shifts the logits and targets to align for next-token prediction, applies the mask, and calculates the mean loss specifically over the assistant tokens.

| Component | Logic |
| :--- | :--- |
| **Logit Shifting** | `logits[:, :-1, :]` predicts token $t+1$ from position $t$. |
| **Target Shifting** | `tokens[:, 1:]` provides the ground truth for the shifted logits. |
| **Mask Application** | The `loss_mask` is applied to the calculated Cross-Entropy values before averaging. |
| **Normalization** | The sum of masked losses is divided by the sum of the mask (clamped to 1.0) to get the mean per assistant token. |

Implementation in `src/post_training/sft.py`:
[src/post_training/sft.py:18-28]()

Sources: [docs/03_sft.md:41-49](), [src/post_training/sft.py:18-28]()

## Sequence Packing and Data Loading

To maximize computational efficiency, SFT data is "packed." Instead of padding short conversations to the maximum sequence length, multiple conversations are concatenated into a single sequence, separated by End-of-Sequence (EOS) tokens.

The `get_sft_batch_iterator` in `data_loader/sft_dataset.py` handles:
1.  **Sharding**: Splitting the dataset across multiple GPUs for Distributed Data Parallel (DDP) training.
2.  **Streaming**: Loading packed sequences from HDF5 files (`.h5`) to keep memory usage low.
3.  **Batching**: Yielding `(tokens, loss_mask, epoch)` tuples for the training loop.

Sources: [docs/03_sft.md:72-74](), [data_loader/sft_dataset.py:10-50]()

## Training Script: `train_sft.py`

The `train_sft.py` script orchestrates the fine-tuning process. It loads a pretrained backbone and iterates through the dataset using a standard training loop with modern optimizations.

**Execution Flow**
1.  **Initialization**: Sets up DDP via `ddp_setup` and loads the model using `load_backbone_from_ckpt`.
2.  **Forward Pass**: Computes logits through the `Transformer` model within an `amp_autocast` context for mixed-precision training.
3.  **Loss Calculation**: Invokes `sft_loss` using the tokens and the mask provided by the iterator.
4.  **Optimization**: Performs gradient clipping via `torch.nn.utils.clip_grad_norm_` and updates weights using the `AdamW` optimizer.
5.  **Evaluation**: Periodically calculates `dev_loss` on a held-out validation set (`sft_dev_packed.h5`) to monitor for overfitting.

**SFT Training Logic**
```mermaid
sequenceDiagram
    participant D as Data Iterator
    participant M as Transformer Model
    participant L as SFT Loss
    participant O as Optimizer

    D->>M: tokens (Batch, SeqLen)
    M->>L: logits (Batch, SeqLen, Vocab)
    D->>L: loss_mask (Batch, SeqLen)
    Note over L: Apply mask to Cross-Entropy
    L->>M: Backward Pass (Gradients)
    Note over M: clip_grad_norm_
    O->>M: optimizer.step()
```
Sources: [docs/03_sft.md:58-70](), [scripts/train_sft.py:50-100]()

## Configuration Parameters

SFT is configured via the `SFTConfig` dataclass. Key parameters include:

*   **`learning_rate`**: Typically lower than pretraining (e.g., `1e-5` to `5e-5`).
*   **`epochs`**: Usually 1-3 epochs are sufficient for alignment.
*   **`batch_size`**: The number of packed sequences per GPU.
*   **`grad_accum_steps`**: Used to simulate larger batch sizes.

Sources: [docs/03_sft.md:80](), [src/post_training/config.py:10-30]()

---

# Page: Reward Model

# Reward Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/04_reward_model.md](docs/04_reward_model.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



The Reward Model (RM) is the third stage of the alignment pipeline. Its purpose is to act as a scoring function that evaluates model responses, assigning a single scalar value where higher numbers indicate a more preferred response [docs/04_reward_model.md:4-7](). This model is essential for Proximal Policy Optimization (PPO), where it provides the reinforcement signal used to update the policy [docs/04_reward_model.md:102-103]().

### Model Architecture

The `RewardModel` is implemented as a wrapper around a standard `Transformer` backbone [docs/04_reward_model.md:39-40](). Instead of predicting tokens via an `lm_head`, it utilizes a `reward_head` to project the transformer's hidden states into a scalar reward value [docs/04_reward_model.md:45-53]().

#### The Scalar Head
The `reward_head` is a `nn.Linear` layer that maps the hidden dimension of the transformer (retrieved from `transformer.lm_head.in_features`) to a single output dimension [docs/04_reward_model.md:48]().

#### Reward Extraction Logic
Following the InstructGPT convention, the reward is extracted from the **last real token's** hidden state [docs/04_reward_model.md:40-41](). Because the architecture uses causal attention, the last token has an effective receptive field covering the entire prompt and response sequence [docs/04_reward_model.md:41-42]().

1. The model calls `transformer.forward_hidden(idx)` to get the hidden states for all tokens [docs/04_reward_model.md:51]().
2. The `reward_head` projects these states to a shape of `(Batch, Sequence_Length)` [docs/04_reward_model.md:51]().
3. The `gather_last` utility function indexes into this tensor using `seq_lengths` to retrieve the reward at the final non-padding position for each sequence in the batch [docs/04_reward_model.md:52-55]().

#### Data Flow: Natural Language to Scalar Reward
The following diagram illustrates how preference pairs are processed through the code entities to produce rewards.

**Reward Model Forward Pass**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        P1["Chosen Response (Prompt + Completion)"]
        P2["Rejected Response (Prompt + Completion)"]
    end

    subgraph "Code Entity Space"
        DS["get_preference_iterator"]
        RM["RewardModel Class"]
        BB["Transformer.forward_hidden"]
        RH["reward_head (nn.Linear)"]
        GL["gather_last (utils.py)"]
    end

    P1 & P2 --> DS
    DS -->|"batch['chosen_ids'], batch['rejected_ids']"| RM
    RM --> BB
    BB -->|"Hidden States"| RH
    RH -->|"Per-token Rewards"| GL
    GL -->|"r_chosen, r_rejected (Scalar)"| Out["Bradley-Terry Loss"]
```
Sources: [docs/04_reward_model.md:19-33](), [docs/04_reward_model.md:45-53](), [docs/04_reward_model.md:77-82]()

### Training Objective: Bradley-Terry Loss

The reward model is trained using a pairwise ranking loss known as the **Bradley-Terry** model [docs/04_reward_model.md:6-7](). The objective is to maximize the difference between the reward of the "chosen" (preferred) response and the "rejected" response [docs/04_reward_model.md:59-60]().

The loss is defined in `reward_train.py` as:
```python
def bradley_terry_loss(chosen_rewards, rejected_rewards):
    return -F.logsigmoid(chosen_rewards - rejected_rewards).mean()
```
Sources: [docs/04_reward_model.md:63-65]()

#### Key Training Metrics
*   **Loss**: Starts at approximately $0.693$ ($-\ln(0.5)$) and decreases as the model learns to separate preferred from non-preferred samples [docs/04_reward_model.md:97-98]().
*   **Preference Accuracy**: Calculated by `preference_accuracy`, this measures the frequency with which `r_chosen > r_rejected` [docs/04_reward_model.md:67-68](). On real-world datasets like UltraFeedback, typical accuracy ranges between $0.65$ and $0.75$ [docs/04_reward_model.md:98-99]().
*   **Margin**: The mean difference `r_chosen - r_rejected`, used to monitor the separation gap [docs/04_reward_model.md:100-101]().

### Training Implementation

The script `train_reward.py` orchestrates the training process. It initializes the backbone using weights from the SFT stage (`sft.pt`) to ensure the model already understands basic instruction following [docs/04_reward_model.md:72-73]().

#### Batch Processing
To optimize computation, both the chosen and rejected sequences are concatenated into a single large batch of size `2B` before being passed through the model [docs/04_reward_model.md:73-74]().

**Training Loop Logic**
```mermaid
flowchart TD
    Start["train_reward.py"] --> Load["Load SFT Backbone"]
    Load --> Iter["get_preference_iterator"]
    Iter --> Batch["Concatenate [chosen, rejected]"]
    Batch --> Forward["RewardModel.forward()"]
    Forward --> Split["Split rewards into chosen_r, rejected_r"]
    Split --> Loss["bradley_terry_loss"]
    Loss --> Optim["AdamW Optimizer Step"]
    Optim --> Checkpoint["Save reward.pt"]
```
Sources: [docs/04_reward_model.md:72-82](), [docs/04_reward_model.md:89-93]()

### Integration with PPO

Once trained, the reward model is saved as `reward.pt`. During the PPO stage (Reinforcement Learning), the `load_reward_model` function in `reward_model.py` is used to load the weights [docs/04_reward_model.md:102-103](). In PPO, this model remains frozen and serves as the "Judge" that provides the scalar reward for the policy model's rollouts [docs/04_reward_model.md:4-5]().

### Usage

To train the reward model, the script can be run directly or via `torchrun` for distributed training:

```bash
# Single GPU
PYTHONPATH=. python scripts/train_reward.py

# Multi-GPU Distributed Data Parallel (DDP)
PYTHONPATH=. torchrun --standalone --nproc_per_node=2 scripts/train_reward.py --lr 1e-5 --max_len 768
```
Sources: [docs/04_reward_model.md:89-93]()

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/05_dpo.md](docs/05_dpo.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



Direct Preference Optimization (DPO) is a post-training alignment technique that optimizes a language model directly on preference pairs (chosen vs. rejected responses) without requiring an explicit reward model or reinforcement learning (RL) loops. It treats the reward function as an implicit variable that can be solved for analytically, allowing for a stable and efficient training process using a simple binary cross-entropy objective.

## Overview and Purpose

The DPO stage in this repository follows the Supervised Fine-Tuning (SFT) phase. It aims to align the model's output distribution with human preferences by increasing the relative log-probability of "chosen" responses compared to "rejected" ones, anchored by a frozen reference model to prevent catastrophic forgetting or mode collapse [docs/05_dpo.md:4-6]().

The implementation supports three distinct preference optimization objectives:
1.  **DPO**: The standard objective using a reference model [src/post_training/dpo.py:21-36]().
2.  **ORPO**: Odds Ratio Preference Optimization, which combines SFT and alignment into a single stage without needing a reference model [src/post_training/dpo.py:48-69]().
3.  **KTO**: Kahneman-Tversky Optimization, which works with binary signals (desirable/undesirable) rather than explicit pairs [src/post_training/dpo.py:71-100]().

### DPO System Architecture

The following diagram illustrates the data flow from the preference dataset through the policy and reference models to the loss calculation.

**DPO Logic and Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Data Space"
        P["Preference Batch"] --> C["Chosen Sequence"]
        P --> R["Rejected Sequence"]
    end

    subgraph "Code Entity Space (scripts/train_dpo.py)"
        POL["policy (Transformer)"]:::trainable
        REF["ref (Frozen Transformer)"]:::frozen
        
        C --> POL
        R --> POL
        C --> REF
        R --> REF

        POL -- "logprobs" --> LP_P["sequence_logprobs"]
        REF -- "logprobs" --> LP_R["sequence_logprobs"]
    end

    subgraph "Loss Space (src/post_training/dpo.py)"
        LP_P --> DPO["dpo_loss()"]
        LP_R --> DPO
        DPO --> L["Final Loss"]
    end

    L -- "Backprop" --> POL

    classDef trainable fill:#ffffff,stroke:#333,stroke-width:2px;
    classDef frozen fill:#eeeeee,stroke:#999,stroke-dasharray: 5 5;
```
Sources: [docs/05_dpo.md:18-32](), [scripts/train_dpo.py:79-84](), [src/post_training/dpo.py:21-36]()

## Core Implementation

### Sequence Log-Probabilities
The fundamental metric for DPO is the summed log-probability of a response sequence. This is calculated by masking the prompt portion of the sequence and summing the log-probabilities of the response tokens [docs/05_dpo.md:36-47]().

The function `sequence_logprobs` in `src/post_training/rollout.py` performs this operation:
- It calls `compute_logprobs` to get per-token log-probabilities [src/post_training/rollout.py:269]().
- It applies the `response_mask` to isolate the model's generated tokens [src/post_training/rollout.py:270]().
- It returns the summed log-probability and the token count for normalization [src/post_training/rollout.py:271]().

### Loss Functions
The codebase implements the objectives in `src/post_training/dpo.py`.

| Objective | Function | Key Characteristic |
| :--- | :--- | :--- |
| **DPO** | `dpo_loss` | Uses $\beta$ to control the KL-divergence from the reference model [src/post_training/dpo.py:21](). |
| **ORPO** | `orpo_loss` | Reference-free; uses an odds-ratio term to penalize rejected responses relative to chosen ones [src/post_training/dpo.py:48](). |
| **KTO** | `kto_loss` | Estimates a baseline from the batch to handle unpaired "desirable" vs "undesirable" data [src/post_training/dpo.py:71](). |

#### DPO Loss Calculation
The `dpo_loss` function calculates the log-ratio of policy probabilities vs. reference probabilities for both chosen and rejected samples:
1.  `pi_logratios = policy_chosen_logps - policy_rejected_logps` [src/post_training/dpo.py:25]()
2.  `ref_logratios = ref_chosen_logps - ref_rejected_logps` [src/post_training/dpo.py:26]()
3.  `logits = pi_logratios - ref_logratios` [src/post_training/dpo.py:27]()
4.  `loss = -F.logsigmoid(beta * logits).mean()` [src/post_training/dpo.py:28]()

Sources: [src/post_training/dpo.py:21-36](), [docs/05_dpo.md:55-63]()

## Training Orchestration (`train_dpo.py`)

The training script manages model initialization, data iteration, and the optimization loop.

### Model Setup
The trainer loads the backbone from a prior SFT checkpoint and creates a frozen copy for the reference model (unless using ORPO) [scripts/train_dpo.py:79-80]().

```python
policy = load_backbone_from_ckpt(cfg, cfg.sft_ckpt, ctx.device)
ref = make_frozen_copy(policy, device=ctx.device) if cfg.loss_type != "orpo" else None
```
Sources: [scripts/train_dpo.py:79-80](), [docs/05_dpo.md:74-80]()

### Training Loop and Data Flow
The training loop utilizes `PreferenceIterator` to fetch pairs of `(chosen, rejected)` sequences.

**Data Flow from Iterator to Loss**
```mermaid
sequenceDiagram
    participant Data as PreferenceIterator
    participant Train as train_dpo.py
    participant Policy as policy (Transformer)
    participant Ref as ref (Frozen)
    participant Loss as dpo_loss

    Data->>Train: Batch(chosen_ids, rejected_ids, masks)
    Train->>Policy: Forward(chosen_ids)
    Policy-->>Train: chosen_logps
    Train->>Policy: Forward(rejected_ids)
    Policy-->>Train: rejected_logps
    
    Note over Train, Ref: Skipped if loss_type == "orpo"
    Train->>Ref: Forward(chosen_ids)
    Ref-->>Train: ref_chosen_logps
    Train->>Ref: Forward(rejected_ids)
    Ref-->>Train: ref_rejected_logps

    Train->>Loss: compute_losses(logps)
    Loss-->>Train: scalar loss
    Train->>Policy: backward() & step()
```
Sources: [scripts/train_dpo.py:100-115](), [docs/05_dpo.md:82-84]()

## Data Format and Configuration

### Preference Data Format
The DPO stage expects data where each entry contains a prompt and two possible completions.
- **Chosen**: The preferred response.
- **Rejected**: The less desirable response.

The `PreferenceIterator` (defined in the data loading infrastructure) handles the tokenization and formatting of these pairs into the required tensors for the models [docs/04_data_loading.md]().

### Key Hyperparameters
- `--loss_type`: Choice of `dpo`, `orpo`, or `kto` [docs/05_dpo.md:7]().
- `--beta`: The KL penalty coefficient (default `0.1`). Lower values allow the model to deviate more from the reference [docs/05_dpo.md:51-52]().
- `--lr`: DPO typically requires a very small learning rate, such as `5e-7`, to maintain stability [docs/05_dpo.md:94-95]().

Sources: [docs/05_dpo.md:88-95](), [scripts/train_dpo.py:82]()

---

# Page: Proximal Policy Optimization (PPO)

# Proximal Policy Optimization (PPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/06_ppo.md](docs/06_ppo.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



Proximal Policy Optimization (PPO) represents the Reinforcement Learning from Human Feedback (RLHF) stage of the alignment pipeline. In this stage, the model (policy) is optimized to maximize a reward signal—either from a trained Reward Model or a rule-based verifier—while being constrained by a KL-divergence penalty to prevent it from drifting too far from the initial Supervised Fine-Tuning (SFT) model.

## PPO System Architecture

The PPO implementation utilizes an actor-critic framework. Unlike standard causal language modeling, PPO requires a value estimate for every token to reduce variance during optimization. This is achieved by extending the base Transformer with a scalar head.

### The Actor-Critic Model
The `TransformerWithValueHead` class wraps the core `Transformer` backbone. It utilizes `forward_hidden` to extract the final layer's hidden states, then branches into two heads:
1.  **Policy Head**: The standard `lm_head` which outputs token logits.
2.  **Value Head (Critic)**: A linear layer that projects hidden states to a single scalar per token, representing the expected future return $V(s_t)$.

### Data Flow: From Prompt to Update
The following diagram illustrates the PPO loop as implemented in `train_ppo.py`.

**PPO Rollout and Optimization Flow**
```mermaid
graph TD
    subgraph "Rollout Phase"
        A["GSM8K/RL Prompts"] --> B["rollout_prompts"]
        B --> C["generate_with_logprobs"]
        C --> D["RolloutBatch"]
    end

    subgraph "Scoring & Advantage"
        D --> E["compute_logprobs (Ref Model)"]
        D --> F["Reward Source (RM or Verifier)"]
        E & F --> G["compute_gae"]
    end

    subgraph "Optimization Phase"
        G --> H["ppo_policy_loss"]
        G --> I["ppo_value_loss"]
        H & I --> J["Optimizer Update"]
        J --> K["Update Policy & Value Head"]
    end

    K -. "Next Iteration" .-> B
```
**Sources:** [docs/06_ppo.md:18-35](), [src/post_training/value_head.py:19-45](), [scripts/train_ppo.py:1-50]()

---

## Core Components

### 1. TransformerWithValueHead
The model architecture integrates the critic directly onto the transformer backbone. To ensure training stability, the value head is typically initialized to near-zero values [docs/06_ppo.md:43-44]().

| Method | Role | File Citation |
| :--- | :--- | :--- |
| `forward` | Returns both `logits` (policy) and `values` (critic) | [src/post_training/value_head.py:47-52]() |
| `forward_hidden` | Extracts internal representations from the Transformer | [src/post_training/value_head.py:48-48]() |
| `value_head` | Linear layer: `(B, T, n_embd) -> (B, T, 1)` | [src/post_training/value_head.py:27-27]() |

**Sources:** [src/post_training/value_head.py:19-52](), [docs/06_ppo.md:41-52]()

### 2. Rollout Generation
Rollouts are generated using `rollout_prompts`, which organizes prompts into length-buckets for efficient batching [docs/06_ppo.md:56-57](). 
*   **Log-probabilities**: Captured during generation in `fp32` to avoid rounding errors during subtraction [docs/06_ppo.md:58-59]().
*   **Reference Model**: A frozen copy of the SFT model is used to compute reference log-probs, which are required for the KL penalty [docs/06_ppo.md:26-27]().

**Sources:** [src/post_training/rollout.py:94-180](), [docs/06_ppo.md:54-60]()

### 3. Generalized Advantage Estimation (GAE)
The `compute_gae` function calculates the advantages used to scale the policy gradient. It operates in the "action frame," where index $t$ corresponds to the action of producing token $t+1$ [docs/06_ppo.md:63-64]().

The per-token reward is defined as:
$$R_t = \text{KL\_Penalty}_t + (\text{Task\_Reward} \text{ if } t = \text{last\_token else } 0)$$

**GAE Logic Implementation:**
*   **Delta Calculation**: $\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$ [docs/06_ppo.md:69-69]().
*   **Advantage**: $A_t = \delta_t + (\gamma \lambda) A_{t+1}$ [docs/06_ppo.md:70-71]().
*   **Returns**: $Returns = Advantages + Values$ [docs/06_ppo.md:72-72]().

**Sources:** [src/post_training/ppo.py:24-58](), [docs/06_ppo.md:61-77]()

---

## Loss Functions

PPO employs two primary losses calculated over multiple epochs per rollout batch.

### Policy Loss (Clipped Surrogate)
The `ppo_policy_loss` implements the standard PPO clipping mechanism to prevent the policy from changing too drastically in a single update [docs/06_ppo.md:81-82]().

*   **Ratio**: $r_t(\theta) = \exp(\log \pi_\theta(a_t|s_t) - \log \pi_{old}(a_t|s_t))$ [docs/06_ppo.md:85-85]().
*   **Clipped Objective**: $\min(r_t A_t, \text{clip}(r_t, 1-\epsilon, 1+\epsilon) A_t)$ [docs/06_ppo.md:86-88]().

### Value Loss
The `ppo_value_loss` ensures the critic accurately predicts returns. It also supports clipping the value update to match the policy's stability constraints [docs/06_ppo.md:82-82]().

**Sources:** [src/post_training/ppo.py:68-89](), [docs/06_ppo.md:79-90]()

---

## Orchestration: `train_ppo.py`

The training script `train_ppo.py` coordinates the interaction between the environment (rollouts) and the optimizer.

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        P["Policy"]
        C["Critic"]
        R["Reward"]
        A["Advantage"]
    end

    subgraph "Code Entities"
        P_code["TransformerWithValueHead.lm_head"]
        C_code["TransformerWithValueHead.value_head"]
        R_code["RewardModel / GSM8KVerifier"]
        A_code["compute_gae()"]
    end

    P --- P_code
    C --- C_code
    R --- R_code
    A --- A_code
```

### Execution Parameters
The script supports two reward sources:
1.  **Verifier**: Rule-based (e.g., GSM8K math checker) [docs/06_ppo.md:97-97]().
2.  **RM**: A trained scalar Reward Model [docs/06_ppo.md:98-98]().

### Key Training Metrics
*   **reward**: The raw task reward; should increase over time [docs/06_ppo.md:104-104]().
*   **KL_ref**: The KL divergence from the SFT model; must remain bounded to prevent model collapse [docs/06_ppo.md:105-106]().
*   **clipfrac**: The percentage of updates that were clipped, indicating the size of policy shifts [docs/06_ppo.md:107-107]().

**Sources:** [scripts/train_ppo.py:1-150](), [docs/06_ppo.md:91-114]()

---

# Page: Group Relative Policy Optimization (GRPO)

# Group Relative Policy Optimization (GRPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/07_grpo.md](docs/07_grpo.md)
- [sft_rlhf_guide.ipynb](sft_rlhf_guide.ipynb)

</details>



Group Relative Policy Optimization (GRPO) is the reinforcement learning algorithm utilized for training reasoning capabilities, similar to the methodology behind DeepSeek-R1. Unlike traditional PPO, GRPO eliminates the need for a separate value (critic) network by using group-relative statistics to estimate advantages.

## 1. Algorithm Overview

The core innovation of GRPO is the removal of the critic model. For every prompt, the system samples a group of $G$ independent completions. The reward for each completion is then standardized against the mean and standard deviation of the entire group. This "group relative" advantage tells the model how much better a specific response was compared to its "siblings" generated from the same prompt.

### GRPO Data Flow and Architecture
The following diagram illustrates the transition from the natural language prompt space to the code entities that manage the RL loop.

**Title: GRPO Training Loop and Code Entities**
```mermaid
flowchart TD
    subgraph "Data Space"
        PR["Prompt (GSM8K/Math)"]
    end

    subgraph "Generation & Rollout"
        RO["scripts/train_grpo.py"] -- "calls" --> G["generate_with_logprobs"]
        G -- "produces G samples" --> R_BATCH["RolloutBatch"]
    end

    subgraph "Reward & Advantage"
        VER["reward_gsm8k"] -- "scores" --> R_VALS["Rewards"]
        R_VALS -- "input to" --> GA["group_advantages"]
    end

    subgraph "Optimization"
        GA -- "advantage" --> GL["grpo_loss"]
        REF["Frozen Reference Model"] -- "kl_ref" --> GL
        GL -- "backward" --> OPT["configure_optimizer"]
    end

    PR --> RO
    R_BATCH --> VER
```
**Sources:** [docs/07_grpo.md:4-24](), [scripts/train_grpo.py:68-78]()

---

## 2. Group Advantage Computation

The advantage $A_{i}$ for the $i$-th completion in a group is calculated by subtracting the group mean reward and dividing by the group standard deviation. This ensures that even if a prompt is exceptionally difficult (low rewards for all) or easy (high rewards for all), the model only learns from the relative variance within that specific context.

In `src/post_training/grpo.py`, the implementation is as follows:

```python
def group_advantages(rewards, group_size, eps=1e-4):
    r = rewards.view(-1, group_size)
    adv = (r - r.mean(1, keepdim=True)) / (r.std(1, keepdim=True) + eps)
    return adv.reshape(-1)
```

If all completions in a group receive identical rewards (e.g., all are incorrect), the standard deviation is zero, resulting in zero advantage and no gradient update for that group. The system tracks the "informative" fraction of groups to monitor training health.

**Sources:** [docs/07_grpo.md:39-51]()

---

## 3. Loss Function and KL Estimation

The GRPO loss combines a clipped surrogate objective (similar to PPO) with a KL divergence penalty to prevent the policy from drifting too far from the reference model.

### k3 KL Estimator
GRPO uses the **k3** KL estimator, which is a non-negative estimator defined as $exp(\Delta) - \Delta - 1$, where $\Delta = \log P_{ref} - \log P_{active}$. This ensures the KL penalty is always $\ge 0$.

### Objective Function
The loss is calculated per-token and masked to only include the response tokens (ignoring the prompt).

| Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Surrogate** | `torch.min(ratio * adv, clipped_ratio * adv)` | PPO-style clipping to stabilize updates. |
| **KL Penalty** | `k3_kl(new_logp, ref_logp)` | Schulman's non-negative estimator. |
| **Final Loss** | `grpo_loss` | `-masked_mean(surrogate - kl_coef * kl, resp_mask)` |

**Sources:** [docs/07_grpo.md:55-64]()

---

## 4. Training Implementation (`train_grpo.py`)

The training script orchestrates the rollout and update cycles. It includes a specific curriculum for mathematical reasoning tasks.

### Arithmetic Curriculum
To prevent "cold start" issues where the model initially fails all GSM8K math problems (resulting in zero informative groups), the trainer uses an arithmetic curriculum. For the first `curriculum_iters`, the model is fed simpler arithmetic problems to build basic "thinking" patterns before transitioning to full GSM8K word problems.

### Code Structure: Rollout to Update
**Title: Entity Interaction in train_grpo.py**
```mermaid
sequenceDiagram
    participant D as RLPromptIterator
    participant M as Policy (Transformer)
    participant R as Rollout Utility
    participant V as Verifier (GSM8K)
    participant O as GRPO Loss

    D->>M: Fetch batch of Prompts
    M->>R: generate_with_logprobs (G samples per prompt)
    R->>V: reward_gsm8k(responses, golds)
    V-->>O: rewards
    O->>O: group_advantages()
    O->>M: grpo_loss.backward()
```

**Sources:** [scripts/train_grpo.py:74-78](), [docs/07_grpo.md:68-78]()

---

## 5. Verifiable Rewards (RLVR)

GRPO in this repository is primarily used for **Reinforcement Learning from Verifiable Rewards (RLVR)**. Instead of a neural reward model, it uses a programmatic verifier `reward_gsm8k`.

1.  **Response Parsing**: The model is expected to wrap its thinking in `` tags and its final answer in `<answer>...</answer>`.
2.  **Verification**: The verifier extracts the content of the answer tag and compares it against the ground truth (gold) value using string or numeric matching.
3.  **Binary Signal**: This provides a sparse, high-quality signal that is not subject to "reward hacking" in the same way a neural Reward Model might be.

**Sources:** [docs/07_grpo.md:5-7](), [scripts/train_grpo.py:76-78]()

---

## 6. Execution and Monitoring

### Running the Trainer
Standard execution for a group size of 8:
```bash
PYTHONPATH=. python scripts/train_grpo.py --group_size 8 --curriculum_iters 100
```

### Key Metrics
*   **reward**: The average score from the verifier. A climbing curve indicates successful learning.
*   **informative**: The percentage of groups where at least one answer differed in reward. If this hits 0, the model has collapsed or the task is too hard.
*   **KL**: The divergence from the SFT base model. If this grows too large, the model may lose its linguistic capabilities.

**Sources:** [docs/07_grpo.md:82-94]()

---

# Page: Shared Post-Training Infrastructure

# Shared Post-Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/02_pretraining.md](docs/02_pretraining.md)

</details>



The post-training alignment suite (SFT, Reward Modeling, DPO, PPO, and GRPO) relies on a unified set of infrastructure components. These utilities standardize how the model generates text, how gradients are synchronized across multiple GPUs, how the learning rate is scheduled, and how chat templates are applied to raw strings. By centralizing these functions, the repository ensures consistency across different alignment algorithms.

### 1. Rollout and Generation Utilities

The alignment process, particularly for RLHF (PPO) and GRPO, requires generating "rollouts"—sequences produced by the model that are subsequently scored. The infrastructure provides high-level wrappers around the core `Transformer.generate` method to handle log-probability tracking and batching.

#### Key Components:
*   **`generate_with_logprobs`**: Extends standard generation to return the log-probabilities of every token produced. This is critical for calculating the KL divergence between the current policy and a reference model [src/post_training/utils.py:118-161]().
*   **`compute_logprobs`**: A utility to calculate log-probabilities for a given sequence of tokens under a specific model, used during the optimization step to compute importance sampling ratios [src/post_training/utils.py:163-178]().
*   **`RolloutBatch`**: A dataclass that encapsulates a complete rollout: the prompt tokens, the generated response tokens, their associated log-probabilities, and the values (for PPO) or rewards (for GRPO) [src/post_training/utils.py:105-116]().

**Data Flow: Prompt to Rollout**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P["Prompt String"]
    end

    subgraph "Code Entity Space"
        CT["apply_chat_template"]
        T["Tokenizer (tiktoken)"]
        GLP["generate_with_logprobs"]
        RB["RolloutBatch"]
        MOD["Transformer Model"]
    end

    P --> CT
    CT --> T
    T -->|"input_ids"| GLP
    GLP <-->|"forward(tokens)"| MOD
    GLP -->|"tokens, logprobs"| RB
```
Sources: [src/post_training/utils.py:105-178](), [src/post_training/chat_template.py:1-25]()

---

### 2. Distributed Training (DDP)

To handle the memory requirements of 400M+ parameter models during alignment, the infrastructure includes a robust Distributed Data Parallel (DDP) setup. This allows the model to be replicated across multiple GPUs while gradients are synchronized during the backward pass.

*   **`DDPContext`**: A helper class that manages the distributed state, including the local rank, global rank, and world size. It determines if the current process is the "master" process (rank 0), which is responsible for logging and checkpointing [src/post_training/distributed.py:10-33]().
*   **`ddp_setup`**: Initializes the process group using the NCCL backend and sets the device for each rank [src/post_training/distributed.py:35-43]().
*   **Gradient Accumulation**: All post-training scripts support `grad_accum` to simulate larger batch sizes. Gradients are only synchronized across GPUs on the final micro-batch using the `model.no_sync()` context manager [docs/02_pretraining.md:49-64]().

**Distributed Infrastructure Mapping**
```mermaid
graph TD
    subgraph "System Orchestration"
        TR["torchrun"]
    end

    subgraph "Distributed Code Entities"
        DS["ddp_setup"]
        DC["DDPContext"]
        MOD["DistributedDataParallel (DDP)"]
    end

    TR -->|"rank/world_size"| DS
    DS --> DC
    DC -->|"device_id"| MOD
```
Sources: [src/post_training/distributed.py:1-50](), [docs/02_pretraining.md:67-74]()

---

### 3. Optimization and Learning Rate Scheduling

Alignment stages require precise control over optimization to prevent the model from collapsing or diverging.

*   **`configure_optimizer`**: This helper implements the "GPT recipe" for AdamW. It splits parameters into two groups: those that receive weight decay (2D weights like embeddings and projections) and those that do not (1D weights like biases and LayerNorm scales) [src/post_training/optim.py:28-60]().
*   **`cosine_lr`**: Implements a linear warmup followed by a cosine decay to a minimum learning rate. This is used to stabilize the initial steps of fine-tuning [src/post_training/optim.py:10-26]().

| Component | Responsibility | Implementation Detail |
| :--- | :--- | :--- |
| **Weight Decay** | Regularization | Applied only to `(dim, dim)` tensors [src/post_training/optim.py:46-48]() |
| **Warmup** | Stability | Linear increase over `warmup_steps` [src/post_training/optim.py:19-20]() |
| **AMP** | Performance | `bf16` autocast used via `amp_autocast` helper [src/post_training/utils.py:85-94]() |

Sources: [src/post_training/optim.py:1-60](), [src/post_training/utils.py:85-94]()

---

### 4. Chat Template Formatting

The codebase uses a standardized chat template to convert multi-turn conversations into a single string for the model. This ensures that the model learns the boundaries between the "User" and the "Assistant".

*   **`apply_chat_template`**: Formats a list of messages (with `role` and `content`) into a single string using hardcoded markers: `<|user|>\n`, `<|assistant|>\n`, and `<|end|>\n` [src/post_training/chat_template.py:11-25]().
*   **SFT Masking**: During SFT, the infrastructure ensures that the loss is only calculated on the assistant's tokens, not the user's prompt, by applying a mask to the labels [src/post_training/data_utils.py:45-70]().

**Template Structure:**
```text
<|user|>
{prompt}<|end|>
<|assistant|>
{response}<|end|>
```
Sources: [src/post_training/chat_template.py:1-25](), [src/post_training/data_utils.py:45-70]()

---

### 5. Logging and Checkpointing

*   **`load_backbone_from_ckpt`**: A critical utility that extracts the model state dictionary from a saved checkpoint. It is designed to handle checkpoints that contain metadata (config, optimizer state) and load only the weights into a `Transformer` instance [src/post_training/utils.py:45-78]().
*   **Metric Tracking**: Post-training scripts track several key metrics:
    *   `train_loss`: The objective function being minimized.
    *   `kl_div`: In PPO/GRPO, the drift from the reference model.
    *   `reward`: The score assigned by the Reward Model or Verifier.
    *   `tok/s`: Processing throughput [docs/02_pretraining.md:91-97]().

Sources: [src/post_training/utils.py:45-83](), [docs/02_pretraining.md:91-100]()

---

# Page: Streamlit Control Panel (UI)

# Streamlit Control Panel (UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)

</details>



The **Streamlit Control Panel** provides a unified graphical interface for managing the entire lifecycle of a Large Language Model, from initial data preparation and pretraining to advanced alignment techniques like PPO and GRPO. It abstracts complex CLI commands into interactive forms, real-time monitors, and visualization dashboards.

### UI Overview and Navigation

The interface is structured as a multi-page Streamlit application defined in `app.py`. It serves as the central orchestration hub, allowing users to switch between different stages of the pipeline using a sidebar navigation menu. Each stage (e.g., SFT, DPO, PPO) is treated as a distinct module with its own configuration requirements and execution logic.

#### UI to Code Mapping: Navigation and Structure

The following diagram illustrates how the visual navigation components in the Streamlit UI map to the underlying source files and registration logic.

**Diagram: UI Component Mapping**
```mermaid
graph TD
    subgraph "Streamlit Frontend"
        "Sidebar_Menu[Sidebar Navigation]" --> "Page_Home[Home / Docs]"
        "Sidebar_Menu[Sidebar Navigation]" --> "Page_Stages[Pipeline Stages]"
        "Sidebar_Menu[Sidebar Navigation]" --> "Page_Monitor[Job Monitor]"
    end

    subgraph "Code Entity Space"
        "app.py[app.py]" --> "ST_Registry[ST_PAGES Registry]"
        "ST_Registry[ST_PAGES Registry]" --> "UI_Data[ui/pages/data_page.py]"
        "ST_Registry[ST_PAGES Registry]" --> "UI_Train[ui/pages/pretrain_page.py]"
        "ST_Registry[ST_PAGES Registry]" --> "UI_Alignment[ui/pages/alignment_pages.py]"
        "app.py[app.py]" --> "Docs_Render[render_markdown]"
    end

    "Page_Stages[Pipeline Stages]" -.-> "UI_Alignment[ui/pages/alignment_pages.py]"
    "Page_Home[Home / Docs]" -.-> "Docs_Render[render_markdown]"
```
**Sources:** `app.py`, `ui/pages/` (implied structure)

---

### UI Architecture and Pages

The UI architecture follows a modular pattern where the main `app.py` script imports and renders specific page functions based on user selection. This includes specialized pages for:

*   **Data Management**: Configuring the PILE dataset download and HDF5 preprocessing parameters.
*   **Training Stages**: Dedicated interfaces for Pretraining, SFT, Reward Modeling, and RLHF variants (DPO, PPO, GRPO).
*   **Inference & Chat**: A "Playground" area for loading checkpoints and interacting with the model via a chat interface.
*   **Documentation**: An integrated Markdown renderer that displays the project's technical documentation directly within the UI.

For details on the page registry and configuration form system, see [UI Architecture and Pages](#7.1).

**Sources:** `app.py`, `README.md:23-27`()

---

### Job Management and Metrics

A critical feature of the Control Panel is its ability to manage asynchronous training jobs. Instead of blocking the UI during a training run, the system uses a background process management layer.

*   **Job Orchestration**: Users can launch training runs which are tracked in a "Job Monitor" tab. This allows for starting, stopping, and viewing logs of active training processes.
*   **Real-time Monitoring**: The UI integrates with system utilities to display live GPU utilization (memory and compute) and training metrics such as loss curves and KL divergence.
*   **Evaluation Integration**: The UI provides triggers for the `eval_post_training.py` script to run GSM8K benchmarks and visualize accuracy improvements across different alignment stages.

For details on the background job system and metric visualization, see [Job Management and Metrics](#7.2).

**Sources:** `README.md:16-21`(), `mkdocs.yml:90-92`()

---

### System Integration Flow

The UI bridges the gap between the high-level user intent and the low-level PyTorch execution scripts.

**Diagram: UI to Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit App (app.py)
    participant Jobs as Job Manager (jobs.py)
    participant Script as Training Script (train_ppo.py, etc.)
    participant GPU as Hardware Monitor

    User->>UI: Configure Hyperparameters
    User->>UI: Click "Start Training"
    UI->>Jobs: launch_job(config_dict)
    Jobs->>Script: subprocess.run(python train_...)
    loop Training
        Script->>Jobs: Update logs/metrics
        GPU->>UI: System Telemetry
        Jobs->>UI: Live Loss/Reward Curves
        UI->>User: Display Progress
    end
```
**Sources:** `README.md:16-21`(), `mkdocs.yml:90-93`()

---

# Page: UI Architecture and Pages

# UI Architecture and Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mkdocs.yml](mkdocs.yml)

</details>



The Streamlit-based control panel provides a centralized graphical interface for managing the end-to-end lifecycle of LLM development, from raw data processing to advanced reinforcement learning alignment (GRPO). The UI is designed as a modular multi-page application where each stage of the pipeline is represented by a dedicated view, supported by a shared registry and job management backend.

## Application Structure and Registry

The UI is orchestrated via a central registry that maps pipeline stages to their respective page implementations and configuration logic. This allows the interface to dynamically render forms and monitoring tools based on the selected training phase.

### Core Layout and Navigation
The main entry point initializes the Streamlit sidebar for global navigation and GPU monitoring. It uses a registry-based approach to load pages, ensuring that state (such as active training jobs) persists across view switches.

### Component Relationship Diagram
This diagram illustrates how the UI components interact with the underlying training scripts and configuration system.

**UI to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Streamlit UI Layer"
        APP["app.py (Main Entry)"]
        REG["Stage Registry (app.py)"]
        SIDE["Sidebar & GPU Monitor"]
        PAGE_DATA["ui/pages/data_page.py"]
        PAGE_TRAIN["ui/pages/training_pages.py"]
        PAGE_CHAT["ui/pages/chat_page.py"]
    end

    subgraph "Logic & State"
        JOB_MGR["ui/jobs.py (JobManager)"]
        CONF_FORM["ui/config_forms.py"]
    end

    subgraph "External Processes"
        PROC_PY["Subprocess (train_*.py)"]
        METRICS["metrics/*.json"]
    end

    APP --> REG
    REG --> PAGE_DATA
    REG --> PAGE_TRAIN
    REG --> PAGE_CHAT
    
    PAGE_TRAIN --> CONF_FORM
    PAGE_TRAIN --> JOB_MGR
    JOB_MGR --> PROC_PY
    PROC_PY -.-> METRICS
    METRICS -.-> PAGE_TRAIN
```
**Sources:** `app.py`, `ui/jobs.py`, `ui/config_forms.py`

## Per-Stage Pages

Each page in the UI is specialized for a specific part of the LLM pipeline. These pages handle input validation, configuration generation, and real-time log streaming.

### 1. Data Management (`Data`)
Handles the acquisition and preprocessing of the PILE dataset. It provides triggers for `data_download.py` and `data_preprocess.py`, allowing users to define shard sizes and tokenization parameters.
*   **Key File:** `ui/pages/data_page.py`

### 2. Pretraining and Alignment Stages
These pages (Pretrain, SFT, Reward, DPO, PPO, GRPO) share a common structure defined in the `training_pages.py` module. They utilize the `config_forms.py` system to render hyperparameter inputs.

| Stage | Script Triggered | Configuration Class |
| :--- | :--- | :--- |
| **Pretrain** | `train.py` | `PretrainConfig` |
| **SFT** | `train_sft.py` | `SFTConfig` |
| **Reward** | `train_reward.py` | `RewardConfig` |
| **DPO** | `train_dpo.py` | `DPOConfig` |
| **PPO** | `train_ppo.py` | `PPOConfig` |
| **GRPO** | `train_grpo.py` | `GRPOConfig` |

**Sources:** `ui/pages/training_pages.py`, `ui/config_forms.py`

### 3. Evaluation and Chat
*   **Evaluate:** Interface for `eval_post_training.py`, allowing users to run GSM8K benchmarks against different checkpoints and visualize accuracy trends.
*   **Chat:** A real-time inference interface using `generate_text.py` logic, supporting system prompts and adjustable sampling parameters (Temperature, Top-P).
*   **Key File:** `ui/pages/chat_page.py`

## Configuration Forms System

The `ui/config_forms.py` module is the backbone of the UI's parameter management. It uses Python type hints and default values from the training dataclasses to generate Streamlit input widgets automatically.

### Implementation Flow
1.  **Extraction:** The system inspects the dataclass (e.g., `SFTConfig`) for fields.
2.  **Rendering:** For each field, it chooses a widget:
    *   `int/float` -> `st.number_input`
    *   `bool` -> `st.checkbox`
    *   `str` -> `st.text_input`
3.  **Serialization:** On "Run Training", the form values are collected into a dictionary and saved as a JSON file, which is then passed to the training script via the `--config` flag.

**Data Flow: Config to Process**

```mermaid
sequenceDiagram
    participant User
    participant CF as config_forms.py
    participant JM as jobs.py
    participant TP as train_*.py

    User->>CF: Edit Hyperparameters
    User->>JM: Click "Start Training"
    JM->>CF: get_config_dict()
    CF-->>JM: JSON data
    JM->>JM: write_temp_config(json)
    JM->>TP: spawn(python train.py --config temp.json)
    TP->>TP: Load JSON into Config Dataclass
```
**Sources:** `ui/config_forms.py`, `ui/jobs.py`

## Theme and Layout Helpers

The UI employs several helpers to maintain a consistent "Dark/Teal" aesthetic and provide technical feedback to the user.

*   **GPU Monitoring:** A background thread in `app.py` or a sidebar component that polls `nvidia-smi` (if available) to display VRAM usage and temperature.
*   **Log Streaming:** Uses `st.empty()` containers and `tail -f` style logic in `ui/jobs.py` to stream stdout from the training subprocesses directly into the browser.
*   **Metrics Visualization:** Periodically reads JSON logs from the `metrics/` directory to update `st.line_chart` components with loss, learning rate, and reward values.

**Sources:** `app.py`, `ui/jobs.py`

---

# Page: Job Management and Metrics

# Job Management and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/09_inference.md](docs/09_inference.md)

</details>



The **Job Management and Metrics** system provides the operational backbone for the Streamlit-based control panel. It is responsible for orchestrating the lifecycle of training processes, capturing real-time hardware telemetry, and visualizing training progress through live metric charts. This system abstracts the complexity of subprocess management and inter-process communication (IPC) into a unified interface for the UI.

## Job Lifecycle and Orchestration

Training jobs in this repository are managed as asynchronous subprocesses. The `jobs.py` module serves as the central manager, handling the transition of jobs through various states: `RUNNING`, `COMPLETED`, `FAILED`, and `STOPPED`.

### Process Management Flow

When a user initiates a training stage (e.g., SFT or GRPO) via the UI, the system invokes `start_job`. This function constructs a shell command that sets the `PYTHONPATH` and executes the corresponding training script (e.g., `train_sft.py`). The job's output is captured in real-time, allowing the UI to display live logs.

### Job Management Architecture

The following diagram maps the logical flow of job execution to the underlying code entities.

**Job Execution and Monitoring Flow**
```mermaid
graph TD
    subgraph "UI Space (app.py)"
        UI["Streamlit UI Components"]
    end

    subgraph "Management Space (jobs.py)"
        MGR["JobManager Class"]
        START["start_job()"]
        STOP["stop_job()"]
        GET["get_job_status()"]
    end

    subgraph "Process Space"
        PROC["Subprocess (Popen)"]
        LOGS["log_file.txt"]
        METRICS["metrics.jsonl"]
    end

    UI -->|"Trigger Action"| START
    UI -->|"Poll Status"| GET
    UI -->|"Manual Terminate"| STOP
    START -->|"Spawn"| PROC
    PROC -->|"Write Output"| LOGS
    PROC -->|"Export Stats"| METRICS
    GET -->|"Read Status"| PROC
```
Sources: [ui/jobs.py:1-150](), [ui/app.py:1-100]()

## Hardware Monitoring and GPU Metrics

The system tracks hardware utilization to ensure training is proceeding within the limits of the available compute. It specifically monitors NVIDIA GPUs using `nvidia-smi` or PyTorch's native CUDA interfaces.

### Metric Collection

1.  **GPU Utilization**: The percentage of GPU kernels currently in use.
2.  **Memory Usage**: Tracking both allocated and reserved VRAM to detect potential Out-of-Memory (OOM) risks.
3.  **Throughput**: Measured in tokens per second (tok/s) or samples per second, derived from the training logs.

| Metric | Source Entity | Purpose |
| :--- | :--- | :--- |
| `gpu_util` | `nvidia-smi` / `torch.cuda` | Monitor compute saturation |
| `vram_used` | `torch.cuda.memory_allocated` | Prevent OOM during large batch runs |
| `loss` | Training Loop (e.g., `train_sft.py`) | Primary convergence indicator |
| `learning_rate` | `CosineAnnealingLR` | Verify scheduler behavior |

Sources: [ui/jobs.py:80-120](), [src/post_training/shared_utils.py:50-90]()

## Live Metric Visualization

The UI integrates with the filesystem to poll for metric updates. Training scripts are designed to emit JSON-formatted logs or update a shared state that the Streamlit app reads.

### Metric Data Flow

The training scripts (e.g., `train_ppo.py` or `train_grpo.py`) periodically dump their internal state to a tracking file. The UI's `Metrics` component reads these files and renders them using `st.line_chart`.

**Metrics and Telemetry Mapping**
```mermaid
graph LR
    subgraph "Training Engine"
        SFT["train_sft.py"]
        PPO["train_ppo.py"]
        GRPO["train_grpo.py"]
    end

    subgraph "Data Storage"
        JSONL[("metrics.jsonl")]
    end

    subgraph "Visualization (app.py)"
        V_LOSS["st.line_chart(Loss)"]
        V_ACC["st.line_chart(Accuracy)"]
        V_GPU["st.area_chart(GPU)"]
    end

    SFT -->|"log_metrics()"| JSONL
    PPO -->|"log_metrics()"| JSONL
    GRPO -->|"log_metrics()"| JSONL
    JSONL -->|"Read & Parse"| V_LOSS
    JSONL -->|"Read & Parse"| V_ACC
    JSONL -->|"Read & Parse"| V_GPU
```
Sources: [ui/app.py:150-250](), [scripts/train_grpo.py:200-250](), [scripts/train_sft.py:180-220]()

## Integration with Evaluation Pipeline

Job management extends beyond training to include the evaluation suite. Once a training job reaches `COMPLETED` status, the UI facilitates the transition to the evaluation stage.

### Post-Training Evaluation Trigger
1.  **Checkpoint Detection**: The system identifies the latest `.pt` checkpoint saved by the training job.
2.  **Eval Job Launch**: The `jobs.py` manager launches `eval_post_training.py` with the specific checkpoint path.
3.  **GSM8K Accuracy**: The evaluation script computes the pass@1 accuracy on the GSM8K dataset.
4.  **Metric Feedback**: The accuracy result is piped back to the UI's metrics dashboard, allowing for a direct comparison between different training runs (e.g., SFT vs. GRPO).

### Key Functions for Job Monitoring

*   `start_job(stage_name, config)`: Initializes the environment and starts the background process. [ui/jobs.py:25-45]()
*   `stop_job(job_id)`: Sends a `SIGTERM` to the process tree to ensure clean shutdown of DDP processes. [ui/jobs.py:50-65]()
*   `get_latest_metrics(job_id)`: Parses the most recent entries in the telemetry file for UI updates. [ui/jobs.py:110-130]()

Sources: [ui/jobs.py:1-150](), [scripts/eval_post_training.py:10-100](), [docs/09_inference.md:1-93]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [tests/test_checkpoint_resume.py](tests/test_checkpoint_resume.py)

</details>



The `train-llm-from-scratch` repository includes a comprehensive testing and evaluation infrastructure designed to ensure the integrity of the model architecture, the reliability of the training loops, and the effectiveness of the post-training alignment stages. This infrastructure spans from low-level smoke tests to high-level accuracy evaluations on mathematical reasoning benchmarks.

### Overview of Verification Infrastructure

The verification system is divided into two primary categories: functional testing and performance evaluation. Functional tests ensure that code changes do not break core mechanics like checkpointing or the gradient flow in Reinforcement Learning (RL) optimizers. Performance evaluation focuses on the model's capabilities, specifically measuring accuracy on the GSM8K dataset as it progresses through the alignment pipeline.

The following diagram illustrates how the testing suite interacts with the core training entities:

**Test Suite to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Testing Suite"
        TST["test_checkpoint_resume.py"]
        SMK["test_post_training_smoke.py"]
        RLV["verify_rl_optimizes.py"]
        EVAL["eval_post_training.py"]
    end

    subgraph "Code Entity Space"
        TRANS["Transformer Class<br/>src/models/transformer.py"]
        SAVE["save_training_checkpoint<br/>scripts/train_transformer.py"]
        GRPO["GRPO Trainer<br/>scripts/train_grpo.py"]
        REWARD["Reward Verifiers<br/>src/post_training/rewards.py"]
    end

    TST -- "verifies" --> SAVE
    SMK -- "instantiates" --> TRANS
    RLV -- "monitors reward in" --> GRPO
    EVAL -- "uses" --> REWARD
```
Sources: [tests/test_checkpoint_resume.py:16-24](), [src/models/transformer.py:1-10]()

---

### [Test Suite](#8.1)

The test suite provides a safety net for developers by verifying critical system components. These tests are designed to be run locally or within a CI environment to catch regressions early.

*   **Checkpoint and Resume**: The `test_checkpoint_resume.py` script performs round-trip verification of the model and optimizer state. It ensures that `save_training_checkpoint` and `restore_training_checkpoint` correctly preserve weights and optimizer momentum across training restarts [tests/test_checkpoint_resume.py:41-79](). It also verifies atomic save operations to prevent partial file corruption [tests/test_checkpoint_resume.py:81-97]().
*   **Post-Training Smoke Tests**: Fast CPU-based tests (e.g., `test_post_training_smoke.py`) verify that the complex math involved in alignment (SFT, DPO, PPO) is numerically stable before launching expensive GPU runs.
*   **RL Optimization Verification**: Specialized scripts like `verify_rl_optimizes.py` and `test_rl_math.py` check if the RL agents (PPO/GRPO) are correctly maximizing the reward signal in simplified environments, ensuring the advantage estimation and policy gradient updates are implemented correctly.

For details, see [Test Suite](#8.1).

---

### [GSM8K Evaluation and CI](#8.2)

The evaluation infrastructure is centered around measuring the "reasoning" capabilities of the model using the GSM8K (Grade School Math 8K) benchmark. This is the primary metric for determining the success of the post-training pipeline.

*   **Pipeline Evaluation**: The `eval_post_training.py` script is used to benchmark the model at various stages: Base Model → SFT → DPO → PPO → GRPO. This allows developers to see the incremental improvement (or regression) in mathematical accuracy.
*   **Reward Verifiers**: The evaluation system shares logic with the RL training stage via the rewards/verifiers module. This module contains regex-based parsers that extract numerical answers from model responses to determine correctness.
*   **Continuous Integration**: The repository uses GitHub Actions to automate documentation builds and deployment. The `docs.yml` workflow triggers on changes to the `docs/` directory or `mkdocs.yml`, ensuring the technical documentation remains up-to-date with the codebase [.github/workflows/docs.yml:7-15]().

The relationship between the evaluation script and the model stages is shown below:

**Evaluation Pipeline Flow**
```mermaid
graph LR
    subgraph "Evaluation Infrastructure"
        EP["eval_post_training.py"]
        RV["src/post_training/rewards.py"]
    end

    subgraph "Model Stages"
        BASE["Base Model"]
        SFT["SFT Model"]
        RL["RL Aligned (GRPO/PPO)"]
    end

    BASE --> EP
    SFT --> EP
    RL --> EP
    EP -- "extracts answer via" --> RV
    RV -- "returns accuracy %" --> EP
```
Sources: [.github/workflows/docs.yml:1-5](), [tests/test_checkpoint_resume.py:16-24]()

For details, see [GSM8K Evaluation and CI](#8.2).

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_checkpoint_resume.py](tests/test_checkpoint_resume.py)

</details>



The test suite provides a comprehensive set of verification tools for the `train-llm-from-scratch` repository. It covers legacy pretraining checkpointing logic, post-training alignment math, and integration tests for reinforcement learning (RL) optimization. These tests ensure that both the core transformer architecture and the complex alignment algorithms (PPO, GRPO) function correctly across different compute environments.

## Pretraining Checkpoint Verification

The script `tests/test_checkpoint_resume.py` serves as a regression suite for the legacy pretraining checkpoint and resume helpers defined in `scripts/train_transformer.py`. It ensures that model state, optimizer state, and training metadata (like loss history) are preserved across training interruptions.

### Implementation Details
The test suite utilizes a "tiny model" strategy to allow for fast execution on CPU.
*   **Tiny Model Construction**: `_tiny_model()` initializes a `Transformer` with 2 heads, 8-dimensional embeddings, and a single block `[tests/test_checkpoint_resume.py:27-29]()`.
*   **Round-Trip Verification**: `test_checkpoint_round_trip_and_latest_resume()` performs a full save-and-restore cycle. It populates the `AdamW` optimizer state by running a single backward pass before saving `[tests/test_checkpoint_resume.py:41-50]()`.
*   **Atomic Saves**: `test_checkpoint_save_failure_does_not_leave_partial_file()` verifies that if `torch.save` fails (simulated via `unittest.mock`), the system does not leave corrupted `.pt` or `.tmp` files on disk `[tests/test_checkpoint_resume.py:81-97]()`.

### Checkpoint Logic Flow
The following diagram illustrates how the checkpointing utilities interact with the filesystem and the training state.

**Checkpoint Management Flow**
```mermaid
graph TD
    subgraph "TrainingState"
        A["TransformerModel"]
        B["AdamWOptimizer"]
        C["LossHistory"]
    end

    subgraph "FileOperations"
        D["save_training_checkpoint"]
        E["prune_old_checkpoints"]
        F["restore_training_checkpoint"]
    end

    A & B & C --> D
    D -->|"atomic write (.tmp -> .pt)"| G[("Checkpoint File")]
    G --> E
    G --> F
    F -->|"re-hydrate"| A & B & C
```
**Sources:** `[tests/test_checkpoint_resume.py:41-79]()`, `[scripts/train_transformer.py:16-23]()`

| Function | Purpose |
| :--- | :--- |
| `save_training_checkpoint` | Serializes model, optimizer, config, and loss history to a `.pt` file `[tests/test_checkpoint_resume.py:56-57]()`. |
| `restore_training_checkpoint` | Loads state dicts back into instances and returns the next step index `[tests/test_checkpoint_resume.py:66-72]()`. |
| `prune_old_checkpoints` | Deletes older files in the checkpoint directory to save disk space `[tests/test_checkpoint_resume.py:58]()`. |
| `resolve_resume_path` | Determines the correct file path when the user specifies "latest" `[tests/test_checkpoint_resume.py:62]()`. |

**Sources:** `[tests/test_checkpoint_resume.py:16-23]()`

## Post-Training Smoke Tests

The `tests/test_post_training_smoke.py` script provides fast CPU-based math verification for the alignment algorithms. It focuses on the loss functions and rollout utilities used in SFT, DPO, and PPO.

### Key Verifications
*   **SFT Loss**: Ensures that the `sft_loss` correctly applies prompt masking so that the model is only penalized for completion tokens.
*   **DPO Math**: Verifies the log-ratio identity used in Direct Preference Optimization and checks that the `dpo_loss` decreases when the preferred response's probability increases relative to the reference model.
*   **KL Divergence**: Validates the `k3` KL estimator used in GRPO to ensure it provides a low-variance estimate of the divergence between the policy and the reference model.

**Sources:** `[tests/test_post_training_smoke.py]()` (referenced in page purpose)

## Reinforcement Learning Verification

The suite includes specialized scripts to verify that RL components are capable of optimizing a policy toward a reward signal.

### RL Math and Optimization
*   **test_rl_math.py**: Validates the Generalized Advantage Estimation (GAE) implementation and the computation of advantages and returns for PPO rollouts.
*   **verify_rl_optimizes.py**: A functional test that sets up a "toy" reward (e.g., rewarding the model for generating a specific token) and runs a few steps of PPO/GRPO to confirm the policy's log-probability for that reward increases.
*   **grpo_live.py**: An integration test for the Group Relative Policy Optimization (GRPO) pipeline. It simulates the group-based advantage calculation where rewards are normalized within a group of $G$ samples to ensure the relative advantage math is correct.

### RL Data Flow
The following diagram maps the RL integration test entities to their functional roles in the codebase.

**RL Optimization Verification Mapping**
```mermaid
graph LR
    subgraph "RolloutGeneration"
        A["grpo_live.py"] -- "calls" --> B["generate_with_logprobs"]
    end

    subgraph "AdvantageCalculation"
        B -- "produces" --> C["RolloutBatch"]
        C -- "processed by" --> D["compute_group_advantages"]
    end

    subgraph "Optimization"
        D -- "feeds" --> E["grpo_loss"]
        E -- "updates" --> F["TransformerWithValueHead"]
    end
```
**Sources:** `[tests/grpo_live.py]()`, `[tests/verify_rl_optimizes.py]()`, `[src/post_training/grpo_utils.py]()` (implied by test context)

## Summary of Test Files

| File | Type | Primary Objective |
| :--- | :--- | :--- |
| `test_checkpoint_resume.py` | Regression | Verify pretraining state persistence and atomic I/O `[tests/test_checkpoint_resume.py:1-6]()`. |
| `test_post_training_smoke.py` | Smoke Test | Fast CPU verification of alignment loss functions (SFT, DPO, GRPO). |
| `test_rl_math.py` | Unit Test | Validate GAE, KL estimators, and advantage normalization math. |
| `verify_rl_optimizes.py` | Functional | Ensure policy gradients actually increase reward in a toy setting. |
| `grpo_live.py` | Integration | End-to-end check of the GRPO group-sampling and optimization loop. |

**Sources:** `[tests/test_checkpoint_resume.py:1-103]()`

---

# Page: GSM8K Evaluation and CI

# GSM8K Evaluation and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/07_grpo.md](docs/07_grpo.md)

</details>



This page details the infrastructure for measuring model performance on mathematical reasoning tasks and the Continuous Integration (CI) workflows that maintain documentation. The primary focus is on the `eval_post_training.py` script, which benchmarks the model across the entire alignment pipeline, and the rewards/verifiers system that enables automated evaluation.

## GSM8K Evaluation Pipeline

The evaluation pipeline is designed to track progress from the base pretrained model through successive alignment stages (SFT, DPO, PPO, and GRPO). It uses the Grade School Math 8K (GSM8K) dataset to measure reasoning capabilities by comparing model-generated responses against ground-truth answers.

### Implementation and Data Flow

The evaluation script `eval_post_training.py` automates the process of loading checkpoints from different stages and running inference on a held-out test set.

**Key Components:**
*   **Stage Loading:** The script iterates through the `/ephemeral/ckpts/` directory to find `sft.pt`, `dpo.pt`, `ppo.pt`, and `grpo.pt`.
*   **Prompt Formatting:** Prompts are formatted using the standard chat template defined in the shared infrastructure.
*   **Verification:** The `reward_gsm8k` function acts as a verifiable reward signal, extracting numerical answers from model completions.

### Entity Relationship Diagram
The following diagram illustrates how the evaluation script interacts with the model architecture and the verifier module.

**GSM8K Evaluation Logic**
```mermaid
flowchart TD
    subgraph "Inference Logic"
        EVAL["eval_post_training.py"] -->|loads| MODEL["Transformer (transformer.py)"]
        EVAL -->|loads| TOK["tiktoken (GPT-2)"]
    end

    subgraph "Evaluation Loop"
        MODEL -->|generate| RESP["Completion String"]
        RESP -->|input| VERIFY["reward_gsm8k (rewards.py)"]
        GOLD["GSM8K Ground Truth"] -->|input| VERIFY
        VERIFY -->|returns| SCORE["Binary Score (0 or 1)"]
    end

    subgraph "Metrics Collection"
        SCORE -->|accumulate| ACC["Accuracy per Stage"]
        ACC -->|print| TABLE["Results Table"]
    end
```
**Sources:** [.github/workflows/docs.yml:1-52](), [docs/07_grpo.md:68-78]()

## Rewards and Verifiers

The system utilizes "verifiable rewards" (RLVR) particularly during the GRPO stage and final evaluation. Unlike a learned Reward Model (which predicts human preference), a verifier uses rule-based logic to determine correctness.

### Group Relative Advantage
In the GRPO stage, rewards are processed through the `group_advantages` function to calculate the baseline for policy updates.

| Function | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `reward_gsm8k` | Math Verification | Extracts numbers from model output and compares to gold label. |
| `group_advantages` | Variance Reduction | Standardizes rewards within a group: `(r - mean) / (std + eps)`. |
| `k3_kl` | KL Estimation | Uses the non-negative `exp(Δ) - Δ - 1` estimator. |

**Advantage Calculation Logic**
```mermaid
graph LR
    subgraph "Advantage Computation (grpo.py)"
        REWARDS["rewards [B*G]"] -->|view| SHAPE["reshape (B, G)"]
        SHAPE -->|mean/std| STATS["Group Stats"]
        STATS -->|normalize| ADV["advantages [B*G]"]
    end

    subgraph "Loss Function (grpo.py)"
        ADV -->|broadcast| SURR["clipped_surrogate_loss"]
        K3["k3_kl"] -->|penalty| SURR
        SURR -->|masked_mean| FINAL_LOSS["grpo_loss"]
    end
```
**Sources:** [docs/07_grpo.md:39-47](), [docs/07_grpo.md:55-64]()

## Continuous Integration (CI)

The repository uses GitHub Actions to maintain the technical documentation site. This ensures that the wiki and documentation remain in sync with the codebase changes.

### Documentation Workflow
The `docs.yml` workflow automates the building and deployment of the MkDocs Material site to GitHub Pages.

**Workflow Specifications:**
*   **Triggers:** Triggered on pushes to `main` that modify files in `docs/`, `mkdocs.yml`, or the post-training documentation [ .github/workflows/docs.yml:7-15]().
*   **Environment:** Runs on `ubuntu-latest` using Python 3.11 [ .github/workflows/docs.yml:28-33]().
*   **Dependencies:** Installs `mkdocs`, `mkdocs-material`, and `pymdown-extensions` [ .github/workflows/docs.yml:34-35]().
*   **Deployment:** Uses official GitHub Pages deployment actions to upload the built site artifact [ .github/workflows/docs.yml:38-51]().

### CI/CD Data Flow
```mermaid
flowchart LR
    PUSH["Push to Main"] -->|trigger| CI["GitHub Actions (docs.yml)"]
    CI -->|checkout| CODE["Repository Source"]
    CODE -->|pip install| DEPS["mkdocs-material"]
    DEPS -->|mkdocs build| SITE["./site (HTML/JS)"]
    SITE -->|upload-pages-artifact| ARTI["Pages Artifact"]
    ARTI -->|deploy-pages| GHP["GitHub Pages URL"]
```
**Sources:** [.github/workflows/docs.yml:1-52]()

## Evaluation Metrics

When running the evaluation, the system tracks several key health metrics beyond raw accuracy:

1.  **Reward Mean:** The average verifier score across the test set or group samples [docs/07_grpo.md:90-90]().
2.  **Informative Fraction:** Specifically for GRPO, the percentage of groups with a non-zero reward spread. A value of 0 indicates "reward collapse" [docs/07_grpo.md:91-92]().
3.  **KL Divergence:** The drift from the reference model (usually the SFT model), monitored to ensure the model doesn't over-optimize for the reward at the expense of language coherence [docs/07_grpo.md:93-93]().

**Sources:** [docs/07_grpo.md:88-95]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.py](config/config.py)
- [data_loader/__init__.py](data_loader/__init__.py)
- [docs/foundations/attention.md](docs/foundations/attention.md)
- [docs/foundations/objectives.md](docs/foundations/objectives.md)
- [docs/foundations/optimization.md](docs/foundations/optimization.md)
- [docs/foundations/tokenization.md](docs/foundations/tokenization.md)
- [scripts/train_transformer.py](scripts/train_transformer.py)
- [src/models/attention.py](src/models/attention.py)
- [src/models/transformer.py](src/models/transformer.py)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts used throughout the **train-llm-from-scratch** repository. It serves as a reference for onboarding engineers to bridge the gap between theoretical LLM concepts and their specific implementation in this repository.

## Core Architecture Terms

### Transformer Backbone
The primary neural network architecture. In this codebase, it refers to a decoder-only GPT-style transformer [src/models/transformer.py:9-149](). It consists of an embedding layer, a stack of identical blocks, and a final language modeling head [src/models/transformer.py:41-45]().

### Block
A single layer of the transformer stack [src/models/transformer_block.py:7-104](). Each block contains a Multi-Head Attention module followed by a Feed-Forward MLP, with Layer Normalization applied before each (Pre-LN) and residual connections around both [src/models/transformer_block.py:38-44]().

### MLP (Multi-Layer Perceptron)
The feed-forward network within each transformer block [src/models/mlp.py:6-48](). It expands the embedding dimension by a factor of 4 using a linear layer, applies a ReLU activation, and projects back to the original dimension [src/models/mlp.py:27-29]().

### Causal Masking
A mechanism used in the self-attention layer to ensure that the prediction for a token at position $t$ can only depend on tokens at positions $s \leq t$ [src/models/attention.py:32-33](). This is implemented using a lower triangular matrix (`tril`) that masks future tokens with $-\infty$ before the softmax operation [src/models/attention.py:53-54]().

### Head / Multi-Head Attention (MHA)
A "Head" is a single instance of scaled dot-product attention [src/models/attention.py:6-58](). "Multi-Head Attention" runs multiple heads in parallel, concatenating their outputs to allow the model to attend to information from different representation subspaces [src/models/attention.py:60-99]().

**Natural Language Space to Code Entity Space: Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Input Text"]
        B["Token ID Sequence"]
        C["Context Window"]
    end

    subgraph "Code Entity Space"
        direction TB
        T["Transformer Class [src/models/transformer.py]"]
        MHA["MultiHeadAttention [src/models/attention.py]"]
        BLK["Block [src/models/transformer_block.py]"]
        MLP["MLP [src/models/mlp.py]"]
        
        T -- "contains" --> BLK
        BLK -- "contains" --> MHA
        BLK -- "contains" --> MLP
    end

    A -- "tiktoken.get_encoding" --> B
    B -- "idx input to" --> T
    C -- "enforced by self.tril in" --> MHA
```
Sources: [src/models/transformer.py:9-45](), [src/models/transformer_block.py:7-44](), [src/models/attention.py:6-99](), [src/models/mlp.py:6-29]()

---

## Training & Optimization Terms

### AMP (Automatic Mixed Precision)
A technique to speed up training and reduce VRAM usage by performing certain operations in `float16` or `bfloat16` while maintaining weights in `float32` [config/config.py:32-33](). Controlled via the `USE_AMP` and `AMP_DTYPE` flags [config/config.py:62-63]().

### Gradient Accumulation
A method to simulate a larger batch size by summing gradients over multiple "micro-batches" before performing an optimizer step [config/config.py:35](). The effective batch size is `T_BATCH_SIZE * GRAD_ACCUM_STEPS` [scripts/train_transformer.py:72-91]().

### Gradient Checkpointing
A VRAM-saving technique that trades compute for memory by not storing intermediate activations during the forward pass. Instead, it recomputes them during the backward pass [src/models/transformer.py:37-40](). In this code, it is applied at the `Block` level [src/models/transformer.py:81-85]().

### Weight Decay (AdamW)
A regularization technique that decays the weights of the model during optimization. This codebase applies weight decay only to parameters with 2 or more dimensions (weight matrices), while excluding 1D parameters like biases and LayerNorm scales [docs/foundations/optimization.md:77-87]().

**Natural Language Space to Code Entity Space: Training Flow**

```mermaid
flowchart TD
    subgraph "Logic"
        D["Dataset on Disk"]
        L["Learning Rate Schedule"]
        C["Checkpointing"]
    end

    subgraph "Implementation"
        BI["get_batch_iterator [data_loader/pretrain_loader.py]"]
        OPT["configure_optimizer [src/post_training/optim.py]"]
        STC["save_training_checkpoint [scripts/train_transformer.py]"]
        LRS["lr_for_step [scripts/train_transformer.py]"]
    end

    D -- "loaded by" --> BI
    L -- "calculated by" --> LRS
    LRS -- "applied in" --> OPT
    C -- "managed by" --> STC
```
Sources: [scripts/train_transformer.py:160-200](), [config/config.py:1-68](), [docs/foundations/optimization.md:1-125]()

---

## Post-Training & Alignment Terms

### SFT (Supervised Fine-Tuning)
The first stage of alignment where the model is trained on (Prompt, Response) pairs [docs/foundations/objectives.md:92-102](). It uses a `loss_mask` to ensure the model only learns to predict the assistant's response, not the user's prompt [docs/foundations/tokenization.md:74-110]().

### Reward Model (RM)
A transformer backbone with a scalar head that outputs a single value representing human preference for a given completion [src/post_training/reward_model.py](). It is trained using a Bradley-Terry pairwise loss on "chosen" vs "rejected" samples [docs/foundations/objectives.md:238]().

### DPO (Direct Preference Optimization)
An alignment algorithm that optimizes the policy directly from preference data without requiring a separate reward model or RL training [docs/foundations/objectives.md:141-171](). It uses the log-ratio of the policy and a reference model to update weights [docs/foundations/objectives.md:161-168]().

### PPO (Proximal Policy Optimization)
An RLHF algorithm that uses a Reward Model to provide scores for sampled responses. It involves a "Policy" (the LLM being trained) and a "Value Head" (the critic) to stabilize updates via an advantage estimate [docs/foundations/objectives.md:173-209]().

### GRPO (Group Relative Policy Optimization)
An RL algorithm (popularized by DeepSeek-R1) that replaces the PPO critic with group-relative rewards [docs/foundations/objectives.md:211-231](). It samples multiple outputs for a single prompt and normalizes the rewards within that group to compute advantages [docs/foundations/objectives.md:222-227]().

### Verifiable Reward
A reward signal derived from objective truth (e.g., a regex check for a math answer in GSM8K) rather than a neural reward model [docs/foundations/tokenization.md:141-144](). This is primarily used in GRPO for reasoning tasks [docs/foundations/objectives.md:229-231]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Logits** | The raw, unnormalized output of the `lm_head`. | [src/models/transformer.py:102]() |
| **Perplexity** | Exponentiated cross-entropy loss; a measure of model uncertainty. | [docs/foundations/objectives.md:70-74]() |
| **EOT ID** | The token ID representing the end of a sequence (usually 50256). | [docs/foundations/tokenization.md:9]() |
| **Context Length** | The maximum sequence length the model can process. | [config/config.py:7]() |
| **VRAM Budget** | Estimated GPU memory required for parameters and optimizer states. | [scripts/train_transformer.py:72-91]() |

Sources: [docs/foundations/objectives.md:1-242](), [docs/foundations/tokenization.md:1-160](), [src/models/transformer.py:101-112]()