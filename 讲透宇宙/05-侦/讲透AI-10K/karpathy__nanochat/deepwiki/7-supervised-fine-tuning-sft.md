<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanochat · page 7 Supervised Fine-Tuning (SFT) · fetched 2026-11-19 -->

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_sft.py](scripts/chat_sft.py)

</details>



This document describes the supervised fine-tuning (SFT) phase of model training, which transforms a pretrained base model into a conversational assistant. SFT teaches the model to follow instructions, engage in dialogue, and use tools like calculators. For information about pretraining the base model that serves as the starting point, see [Base Training Script Architecture](#3.1). For information about how trained chat models are deployed for inference, see [Inference Engine and KV Cache](#10.1).

## Overview

The SFT process takes a checkpoint from base pretraining and continues training on a curated mixture of conversational and task-specific datasets. The primary script [`scripts/chat_sft.py`](scripts/chat_sft.py:1-10)() orchestrates this training phase.

Key characteristics of SFT:

- **Input**: Base model checkpoint from pretraining, loaded via `load_model` [scripts/chat_sft.py:94]().
- **Data**: Task mixture combining conversations, math, multiple choice, and tool use [scripts/chat_sft.py:28-32]().
- **Output**: Chat model checkpoint saved to `chatsft_checkpoints/` [scripts/chat_sft.py:381]().
- **Training Duration**: Typically one epoch over the task mixture [scripts/chat_sft.py:45]().
- **Objective**: Minimize cross-entropy loss on conversational data with specific masking [scripts/chat_sft.py:228-231]().

For architectural details of the training script, see [SFT Training Script](#7.1).

## SFT Pipeline Architecture

The following diagram illustrates the flow from base model loading through data processing to the final chat checkpoint.

### SFT System Flow
```mermaid
graph TB
    subgraph "Input_Phase"
        BASE_CKPT["Base Model Checkpoint<br/>load_model()"]
        TOKENIZER["Tokenizer<br/>get_token_bytes()"]
    end
    
    subgraph "Task_Data_Sources"
        SMOL["SmolTalk"]
        MMLU_T["MMLU"]
        GSM8K_T["GSM8K"]
        ID["CustomJSON (Identity)"]
    end
    
    subgraph "Data_Pipeline"
        TASK_MIX["TaskMixture<br/>Combine datasets"]
        RENDER["tokenizer.render_conversation<br/>Chat template + Special tokens"]
        PACK["sft_data_generator_bos_bestfit<br/>BOS-aligned packing"]
        MASK["Loss Masking<br/>targets[padding] = -1"]
    end
    
    subgraph "Training_Loop"
        MODEL_INIT["torch.compile(model)"]
        OPT_INIT["MuonAdamW<br/>Warm-start from base"]
        TRAIN_STEP["Training Step<br/>Grad Accumulation"]
        CHAT_EVAL["run_chat_eval()<br/>ChatCORE Metric"]
    end
    
    subgraph "Output_Phase"
        SAVE["save_checkpoint()<br/>chatsft_checkpoints/"]
    end
    
    BASE_CKPT --> MODEL_INIT
    TOKENIZER --> RENDER
    
    SMOL & MMLU_T & GSM8K_T & ID --> TASK_MIX
    TASK_MIX --> RENDER
    RENDER --> PACK
    PACK --> MASK
    MASK --> TRAIN_STEP
    
    MODEL_INIT --> TRAIN_STEP
    OPT_INIT --> TRAIN_STEP
    TRAIN_STEP --> CHAT_EVAL
    TRAIN_STEP --> SAVE
```
**Sources**: [scripts/chat_sft.py:94-120](), [scripts/chat_sft.py:127-234](), [scripts/chat_sft.py:258-365]()

## Task Mixture and Data Sources

The SFT training combines multiple datasets through the `TaskMixture` class [scripts/chat_sft.py:28](). Each task contributes specific capabilities, such as general chat from `SmolTalk` [scripts/chat_sft.py:31](), mathematical reasoning from `GSM8K` [scripts/chat_sft.py:29](), and world knowledge from `MMLU` [scripts/chat_sft.py:30]().

The training mixture can be configured via CLI arguments to adjust the emphasis on specific skills, such as `--mmlu-epochs` [scripts/chat_sft.py:65]() or `--gsm8k-epochs` [scripts/chat_sft.py:66]().

For a detailed breakdown of the data composition and epoch multipliers, see [Task Mixture and Data Sources](#7.2).

## Conversation Rendering and Tokenization

Each task returns conversations as lists of message dictionaries. The tokenizer converts these to token sequences using `render_conversation()`, which applies the chat template and adds special tokens like `<|im_start|>` and `<|im_end|>`.

The SFT data loader [`sft_data_generator_bos_bestfit`](scripts/chat_sft.py:127-234)() implements a specialized packing algorithm. Unlike base pretraining which might crop documents, SFT uses **best-fit with padding** to ensure no instruction data is lost [scripts/chat_sft.py:176-187](). Padding positions have their targets masked with `-1` (the `ignore_index` for cross-entropy loss) [scripts/chat_sft.py:231]().

### Data Loader Entity Mapping
```mermaid
graph LR
    subgraph "Code_Entities"
        SFT_GEN["sft_data_generator_bos_bestfit"]
        RENDER_FUNC["tokenizer.render_conversation"]
        MIX_CLASS["TaskMixture"]
    end
    
    subgraph "Natural_Language_Concepts"
        CONV["Chat Conversation"]
        PACKING["Token Packing"]
        MASKING["Loss Masking"]
    end
    
    CONV -- "Processed by" --> MIX_CLASS
    MIX_CLASS -- "Formatted by" --> RENDER_FUNC
    RENDER_FUNC -- "Packed by" --> SFT_GEN
    SFT_GEN -- "Implements" --> PACKING
    SFT_GEN -- "Applies" --> MASKING
```
**Sources**: [scripts/chat_sft.py:127-234](), [scripts/chat_sft.py:228-231]()

## Training and Optimization

The SFT script [`scripts/chat_sft.py`](scripts/chat_sft.py:1-401)() inherits hyperparameters from the pretrained base model metadata [scripts/chat_sft.py:97-115](). It uses the hybrid `MuonAdamW` optimizer, often warm-starting the optimizer state from the base checkpoint via `load_optimizer_state` [scripts/chat_sft.py:21]().

The learning rate follows a specific schedule for SFT, typically involving a constant phase followed by a linear warmdown to zero [scripts/chat_sft.py:240-242]().

For details on the script architecture and hyperparameter inheritance, see [SFT Training Script](#7.1).

## ChatCORE Evaluation

During SFT, the model is evaluated using the `ChatCORE` metric via `run_chat_eval` [scripts/chat_sft.py:26](). This differs from the base `CORE` metric by evaluating the model's performance in a conversational context across categorical and generative tasks.

Evaluation occurs periodically as defined by `--chatcore-every` [scripts/chat_sft.py:61](). For details on how ChatCORE scores are calculated and centered, see [ChatCORE Evaluation](#7.3).

## Comparison: Base Training vs SFT

| Aspect | Base Training | SFT Training |
|--------|---------------|--------------|
| **Primary Script** | `scripts/base_train.py` | `scripts/chat_sft.py` [scripts/chat_sft.py:1]() |
| **Data Strategy** | Best-fit with cropping | Best-fit with padding [scripts/chat_sft.py:176-187]() |
| **Loss Masking** | None (predict all) | Mask padding tokens [scripts/chat_sft.py:231]() |
| **Optimizer State** | Initialized from scratch | Often warm-started [scripts/chat_sft.py:43]() |
| **LR Schedule** | 3-phase (Warmup/Const/Down) | 2-phase (Const/Warmdown) [scripts/chat_sft.py:240-242]() |
| **Evaluation** | CORE (Base) | ChatCORE [scripts/chat_sft.py:61]() |

**Sources**: [scripts/chat_sft.py:1-401](), [scripts/chat_sft.py:127-234]()

---

