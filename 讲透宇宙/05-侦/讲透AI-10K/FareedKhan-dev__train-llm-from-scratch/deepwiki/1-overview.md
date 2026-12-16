<!-- source: DeepWiki mcp.deepwiki.com · repo FareedKhan-dev/train-llm-from-scratch · page 1 Overview · fetched 2026-11-19 -->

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

