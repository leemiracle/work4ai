<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 6 Data Processing Pipeline · fetched 2026-11-26 -->

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/datasets/prompts_dataset.py](openrlhf/datasets/prompts_dataset.py)
- [openrlhf/datasets/reward_dataset.py](openrlhf/datasets/reward_dataset.py)
- [openrlhf/datasets/sft_dataset.py](openrlhf/datasets/sft_dataset.py)
- [openrlhf/datasets/utils.py](openrlhf/datasets/utils.py)
- [tests/test_dataset_utils.py](tests/test_dataset_utils.py)

</details>





## Purpose and Scope

This document provides a high-level overview of OpenRLHF's data processing pipeline, which transforms raw datasets into properly formatted, tokenized, and batched inputs for model training. The pipeline handles all training methods including Supervised Fine-Tuning (SFT), reward model training, Direct Preference Optimization (DPO), and Reinforcement Learning (PPO/REINFORCE++).

As a parent page, this section introduces the core architecture and dataset mapping. For detailed information about specific dataset classes, parallel map processing, and collation strategies, see [Dataset Classes and Preprocessing](#6.1). For chat template application, input formatting, multi-turn handling, and VLM image tags, see [Chat Templates and Data Formatting](#6.2).

Sources: [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/prompts_dataset.py:26-45](), [openrlhf/datasets/utils.py:10-99]()

## Overview

OpenRLHF's data processing pipeline follows a three-stage transformation workflow:

1. **Raw Dataset Loading** - Loads data from HuggingFace Hub, ModelScope, or local files via `blending_datasets` [openrlhf/datasets/utils.py:10-99]().
2. **Preprocessing and Tokenization** - Applies chat templates, tokenizes text sequences, and computes loss masks or response ranges [openrlhf/datasets/sft_dataset.py:9-30]().
3. **Batching and Collation** - Pads sequences and constructs mini-batches for distributed trainers using utility functions like `zero_pad_sequences` [openrlhf/utils/utils.py:6]().

Each training method utilizes a specialized dataset class that implements method-specific logic while sharing common patterns for template application and tokenization.

Sources: [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45](), [openrlhf/datasets/prompts_dataset.py:26-45](), [openrlhf/datasets/utils.py:10-99]()

## Data Processing Architecture

The following diagram illustrates the flow from natural language data sources to tensor entities consumed by distributed trainers, bridging high-level concepts with exact code entities.

### Data Flow Pipeline
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HF["HuggingFace Datasets"]
        MS["ModelScope Datasets"]
        Local["Local JSON/JSONL/Parquet Files"]
    end
    
    subgraph "CodeEntitySpace"
        Blend["blending_datasets()<br/>openrlhf/datasets/utils.py"]
        SFT["SFTDataset<br/>openrlhf/datasets/sft_dataset.py"]
        RM["RewardDataset<br/>openrlhf/datasets/reward_dataset.py"]
        Prompt["PromptDataset<br/>openrlhf/datasets/prompts_dataset.py"]
        ChatTemplate["apply_chat_template()<br/>tokenizer.apply_chat_template"]
        Tokenizer["tokenizer()<br/>HF AutoTokenizer"]
        LossMask["Loss Mask & Response Ranges<br/>sft_dataset.py:92-134"]
        Collate["collate_fn()<br/>Dataset-specific"]
        Padding["zero_pad_sequences()<br/>openrlhf/utils/utils.py"]
        DataLoader["DistributedDataLoader"]
    end
    
    HF --> Blend
    MS --> Blend
    Local --> Blend
    
    Blend --> SFT
    Blend --> RM
    Blend --> Prompt
    
    SFT --> ChatTemplate
    RM --> ChatTemplate
    Prompt --> ChatTemplate
    
    ChatTemplate --> Tokenizer
    Tokenizer --> LossMask
    
    LossMask --> Collate
    Collate --> Padding
    Padding --> DataLoader
```

Sources: [openrlhf/datasets/sft_dataset.py:33-87](), [openrlhf/datasets/reward_dataset.py:48-100](), [openrlhf/datasets/prompts_dataset.py:48-90](), [openrlhf/datasets/utils.py:10-99]()

## Training Method to Dataset Mapping

OpenRLHF maps each training strategy to a dedicated PyTorch `Dataset` subclass:

| Training Method | Dataset Class | Primary File | Key Features |
| :--- | :--- | :--- | :--- |
| **SFT** (Supervised Fine-Tuning) | `SFTDataset` | [openrlhf/datasets/sft_dataset.py:33]() | Loss mask for prompt vs response, pretrain mode, multi-turn support |
| **Reward Model** | `RewardDataset` | [openrlhf/datasets/reward_dataset.py:48]() | Paired chosen/rejected sequences, left padding, margin support |
| **DPO/IPO/cDPO** | `RewardDataset` (`is_dpo=True`) | [openrlhf/datasets/reward_dataset.py:69]() | Right padding, prompt length tracking for concatenated forward |
| **PPO/REINFORCE++** | `PromptDataset` | [openrlhf/datasets/prompts_dataset.py:48]() | Prompt-only dataset, optional labels, VLM image support |

Sources: [openrlhf/datasets/sft_dataset.py:33-61](), [openrlhf/datasets/reward_dataset.py:48-86](), [openrlhf/datasets/prompts_dataset.py:48-73]()

## Dataset Class Architecture

The following diagram details the class hierarchy and relationships between dataset implementations and utility modules.

### Dataset Class Hierarchy and Dependencies
```mermaid
graph TB
    subgraph "Base_Classes"
        TorchDataset["torch.utils.data.Dataset"]
    end
    
    subgraph "OpenRLHF_Dataset_Classes"
        SFTDataset["SFTDataset<br/>openrlhf/datasets/sft_dataset.py"]
        RewardDataset["RewardDataset<br/>openrlhf/datasets/reward_dataset.py"]
        PromptDataset["PromptDataset<br/>openrlhf/datasets/prompts_dataset.py"]
    end
    
    subgraph "Preprocessing_Functions"
        SFTPre["preprocess_data()<br/>sft_dataset.py:9"]
        RMPre["preprocess_data()<br/>reward_dataset.py:9"]
        PromptPre["preprocess_data()<br/>prompts_dataset.py:26"]
    end
    
    subgraph "Shared_Utilities"
        ZeroPad["zero_pad_sequences()<br/>openrlhf/utils/utils.py"]
        Blending["blending_datasets()<br/>openrlhf/datasets/utils.py"]
    end
    
    TorchDataset --> SFTDataset
    TorchDataset --> RewardDataset
    TorchDataset --> PromptDataset
    
    SFTDataset --> SFTPre
    RewardDataset --> RMPre
    PromptDataset --> PromptPre
    
    SFTDataset --> ZeroPad
    RewardDataset --> ZeroPad
    
    SFTDataset --> Blending
    RewardDataset --> Blending
    PromptDataset --> Blending
```

For detailed class implementations, parallel processing logic (`num_proc`), and batch collation methods, see [Dataset Classes and Preprocessing](#6.1).

Sources: [openrlhf/datasets/sft_dataset.py:33-168](), [openrlhf/datasets/reward_dataset.py:48-200](), [openrlhf/datasets/prompts_dataset.py:48-109]()

## Common Processing Patterns

1. **Configuration from Strategy Arguments**: Dataset classes extract configuration attributes from `strategy.args.data` during initialization, such as `input_key`, `prompt_key`, `output_key`, and `apply_chat_template` [openrlhf/datasets/sft_dataset.py:63-65](), [openrlhf/datasets/reward_dataset.py:76-79]().
2. **Dataset Blending**: The `blending_datasets` function merges multiple data sources with optional probability sampling or concatenation [openrlhf/datasets/utils.py:10-99]().
3. **Template Application**: Text is formatted using either HuggingFace chat templates or custom string templates via `preprocess_data` [openrlhf/datasets/sft_dataset.py:9-30](), [openrlhf/datasets/reward_dataset.py:9-45]().
4. **Tokenization and EOS Handling**: Datasets ensure EOS tokens are correctly appended and preserved during tokenization to prevent unexpected truncation [openrlhf/datasets/reward_dataset.py:141-169]().

For deeper coverage on chat templates, structured message handling, and VLM image tag parsing (`_str_to_content_list`), see [Chat Templates and Data Formatting](#6.2).

Sources: [openrlhf/datasets/sft_dataset.py:9-65](), [openrlhf/datasets/reward_dataset.py:9-169](), [openrlhf/datasets/utils.py:10-99]()

## Summary

OpenRLHF's data processing pipeline unifies dataset loading, preprocessing, tokenization, and batch collation across all training paradigms. For further details, navigate to the child pages:
- [Dataset Classes and Preprocessing](#6.1)
- [Chat Templates and Data Formatting](#6.2)

Sources: [openrlhf/datasets/sft_dataset.py](), [openrlhf/datasets/reward_dataset.py](), [openrlhf/datasets/prompts_dataset.py]()

---

