<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind · page 4 Datasets · fetched 2026-11-26 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [dataset/__init__.py](dataset/__init__.py)
- [dataset/dataset.md](dataset/dataset.md)
- [dataset/lm_dataset.py](dataset/lm_dataset.py)

</details>





This document describes MiniMind's comprehensive dataset ecosystem, covering all training stages from pretraining through supervised fine-tuning to alignment. It details the dataset classes, JSONL format specifications, loss masking mechanisms, and the data preparation pipeline. For information about training algorithms that consume these datasets, see [Training Pipeline](#5). For tokenizer configuration that processes these datasets, see [Tokenizer System](#3).

---

## Dataset Ecosystem Overview

MiniMind provides a suite of datasets optimized for different training stages and resource constraints. All datasets follow a standardized JSONL format to ensure compatibility across the training pipeline.

```mermaid
graph TB
    subgraph "Raw Data Sources"
        SRC1["JiangShu LLM Dataset<br/>10M Chinese + 2M English"]
        SRC2["Magpie-SFT<br/>1M Qwen2/2.5 distillation"]
        SRC3["Magpie-DPO<br/>200k Llama3.1 annotations"]
        SRC4["DeepSeek-R1 Distillation<br/>Multiple sources"]
    end
    
    subgraph "Processed Datasets"
        PT["pretrain_hq.jsonl<br/>Plain Text"]
        SFT_MINI["sft_mini_512.jsonl<br/>Conversations"]
        SFT_512["sft_512.jsonl<br/>Conversations"]
        SFT_1024["sft_1024.jsonl<br/>Conversations"]
        DPO["dpo.jsonl<br/>Preference Pairs"]
        RLAIF["rlaif-mini.jsonl<br/>Prompts-only"]
        REASON["r1_mix_1024.jsonl<br/>Reasoning Content"]
        AGENT["agent_trajectories.jsonl<br/>Tool Use"]
    end
    
    subgraph "Dataset Classes"
        CLS_PT["PretrainDataset"]
        CLS_SFT["SFTDataset"]
        CLS_DPO["DPODataset"]
        CLS_RLAIF["RLAIFDataset"]
        CLS_AGENT["AgentRLDataset"]
    end
    
    SRC1 --> PT
    SRC1 --> SFT_512
    SRC2 --> SFT_1024
    SRC2 --> SFT_MINI
    SRC3 --> DPO
    SRC4 --> REASON
    
    PT --> CLS_PT
    SFT_MINI --> CLS_SFT
    SFT_512 --> CLS_SFT
    SFT_1024 --> CLS_SFT
    REASON --> CLS_SFT
    DPO --> CLS_DPO
    RLAIF --> CLS_RLAIF
    AGENT --> CLS_AGENT
```

**Sources:** [dataset/lm_dataset.py:37-234](), [dataset/dataset.md:1-5]()

---

## Dataset Classes

All dataset classes are implemented in `dataset/lm_dataset.py` and inherit from PyTorch's `Dataset` class. They use HuggingFace's `datasets.load_dataset()` for efficient loading. For details on method implementations, see [Dataset Classes](#4.1).

### Class Hierarchy and Responsibilities

```mermaid
graph LR
    subgraph "PyTorch Base"
        BASE["torch.utils.data.Dataset"]
    end
    
    subgraph "MiniMind Dataset Classes"
        PT["PretrainDataset<br/>━━━━━━━━━━<br/>__getitem__ → (input_ids, labels)"]
        SFT["SFTDataset<br/>━━━━━━━━━━<br/>__getitem__ → (input_ids, labels)"]
        DPO["DPODataset<br/>━━━━━━━━━━<br/>__getitem__ → dict[chosen, rejected]"]
        RLAIF["RLAIFDataset<br/>━━━━━━━━━━<br/>__getitem__ → dict[prompt, answer]"]
        AGENT["AgentRLDataset<br/>━━━━━━━━━━<br/>__getitem__ → dict[prompt, gt]"]
    end
    
    BASE --> PT
    BASE --> SFT
    BASE --> DPO
    BASE --> RLAIF
    BASE --> AGENT
```

**Sources:** [dataset/lm_dataset.py:37-234]()

### PretrainDataset
Handles plain text pretraining data. It tokenizes raw text from the `text` field, adds `bos_token` and `eos_token`, and generates labels identical to `input_ids` but with padding tokens masked to `-100` for `CrossEntropyLoss` compatibility [dataset/lm_dataset.py:37-55]().

### SFTDataset
Processes multi-turn conversation data. It utilizes `create_chat_prompt` to apply the tokenizer's chat template [dataset/lm_dataset.py:71-86](), injects system prompts via `pre_processing_chat` [dataset/lm_dataset.py:9-29](), and masks loss on user turns so the model only learns from assistant responses [dataset/lm_dataset.py:88-104]().

### DPODataset
Handles preference pairs for Direct Preference Optimization. It returns both `chosen` and `rejected` trajectories, each processed through `apply_chat_template` and assigned its own `input_ids` and `loss_mask` [dataset/lm_dataset.py:122-168]().

### RLAIFDataset & AgentRLDataset
Used for reinforcement learning stages. `RLAIFDataset` provides formatted prompts for online generation during RLAIF/GRPO [dataset/lm_dataset.py:171-203](), while `AgentRLDataset` handles agent trajectories including tool-use data and ground truth (`gt`) fields for reward calculation [dataset/lm_dataset.py:206-234]().

---

## Data Formats

MiniMind uses a standardized JSONL format across all stages. For specific schema definitions and example entries, see [Data Formats](#4.2).

| Dataset Type | Key Fields | Structure |
|--------------|------------|-----------|
| **Pretrain** | `text` | Plain string |
| **SFT** | `conversations` | List of `{role, content, reasoning_content, tools, tool_calls}` |
| **DPO** | `chosen`, `rejected` | Two lists of conversation turns |
| **RLAIF** | `conversations` | Prompts-only (assistant content ignored) |
| **AgentRL** | `conversations`, `gt` | Trajectory turns + ground truth for rewards |

**Sources:** [dataset/lm_dataset.py:42-230]()

---

## Loss Masking Strategy

Loss masking ensures the model trains only on meaningful tokens (assistant responses) and ignores prompts or padding. For a detailed explanation of the sliding window logic, see [Loss Masking Strategy](#4.3).

- **Padding Masking:** Tokens equal to `pad_token_id` are set to `-100` in labels to be ignored by the loss function [dataset/lm_dataset.py:54-54]().
- **SFT Masking:** The `generate_labels` function scans for the `bos_id` (e.g., `assistant\n`) and `eos_id` (e.g., `<|im_end|>\n`) to isolate and mark the assistant's turn for gradient calculation [dataset/lm_dataset.py:88-104]().
- **DPO Masking:** `generate_loss_mask` creates a binary mask (0 or 1) to identify response tokens within the `chosen` and `rejected` sequences [dataset/lm_dataset.py:156-159]().

**Sources:** [dataset/lm_dataset.py:54-159]()

---

## Data Preparation Pipeline

The pipeline transforms raw data into curated training sets. For details on cleaning and system prompt injection, see [Data Preparation Pipeline](#4.4).

### Chat Processing Utilities
- **`pre_processing_chat`**: Randomly injects system prompts from a predefined list (e.g., "You are minimind...") based on `add_system_ratio`. It bypasses processing if `tools` are present to preserve tool-use structure [dataset/lm_dataset.py:9-29]().
- **`post_processing_chat`**: Randomly removes empty `\n\n` tags with an 80% default probability to clean up reasoning data and prevent the model from learning empty thinking patterns [dataset/lm_dataset.py:31-35]().

### Pipeline Flow
```mermaid
graph LR
    RAW["Raw JSONL Data"] --> PRE["pre_processing_chat<br/>(System Prompts)"]
    PRE --> TEMP["apply_chat_template<br/>(Jinja2 Template)"]
    TEMP --> POST["post_processing_chat<br/>(Think Tag Cleanup)"]
    POST --> TOK["Tokenizer<br/>(Truncation/Padding)"]
    TOK --> MASK["generate_labels/loss_mask"]
```

**Sources:** [dataset/lm_dataset.py:9-35](), [dataset/lm_dataset.py:108-113]()

---

## Dataset Selection Guide

Choosing the right dataset depends on your training stage and hardware constraints. For recommendations on `max_seq_len` and size-quality trade-offs, see [Dataset Selection Guide](#4.5).

- **Pretraining:** Use `pretrain_hq.jsonl` with `PretrainDataset` for base knowledge acquisition [dataset/lm_dataset.py:37-42]().
- **SFT:** Select between `sft_mini_512.jsonl` (fast) or `sft_1024.jsonl` (high quality) depending on context length requirements [dataset/lm_dataset.py:58-64]().
- **Reasoning:** Use `r1_mix_1024.jsonl` containing `reasoning_content` to train the model to use `<think>` tags [dataset/lm_dataset.py:63-64]().
- **Agentic:** Use tool-use data with `AgentRLDataset` for function calling capabilities [dataset/lm_dataset.py:206-215]().

**Sources:** [dataset/lm_dataset.py:37-234](), [dataset/dataset.md:1-5]()

---

