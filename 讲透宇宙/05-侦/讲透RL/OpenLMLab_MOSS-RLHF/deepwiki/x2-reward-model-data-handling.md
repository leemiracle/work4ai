<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · extra page Reward Model Data Handling · fetched 2026-12-07 -->

# Reward Model Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rm/reward_datahelper.py](rm/reward_datahelper.py)

</details>



This page documents the data handling system for the Reward Model component of the MOSS-RLHF system. The Reward Model is a critical part of the RLHF pipeline that learns to predict human preferences between pairs of responses. This document specifically covers how dialogue data is loaded, processed, and transformed into training batches for the reward model. For information about the Reward Model Training Pipeline, see [Reward Model Training Pipeline](#3.2).

## Overview

The Reward Model data handling system processes preference data pairs (chosen vs rejected responses) for training a model that can score responses according to human preferences. It supports distributed training and provides efficient batching with appropriate padding and truncation.

```mermaid
graph TD
    A["JSON Files<br>(Preference Pairs)"] --> B["RMDialogDataset"]
    B -->|"_load_data()"| C["Raw Data Tuples<br>(context, chosen, rejected)"]
    C -->|"_encode_sample()"| D["Tokenized Samples"]
    D -->|"batch_generator()"| E["Batched Samples"]
    E -->|"_batchify()"| F["Training Tensors"]
    F --> G["Reward Model Training"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [rm/reward_datahelper.py:37-207]()

## Core Data Structure

The reward model training data consists of preference pairs where human evaluators have indicated which of two model responses they prefer for a given prompt/context. The system handles this data through several transformations:

```mermaid
graph LR
    A["JSON Data"] -->|"Loading"| B["Internal Representation<br>(context, chosen, rejected)"]
    B -->|"Processing"| C["Tokenized Vectors"]
    C -->|"Batching"| D["Tensor Batches<br>- text_vec<br>- loss_mask<br>- text_len<br>- n_tokens"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [rm/reward_datahelper.py:83-103](), [rm/reward_datahelper.py:157-172]()

## RMDialogDataset Class

The primary class for reward model data handling is `RMDialogDataset`, which inherits from PyTorch's `IterableDataset`. This class handles:

1. Loading preference data from JSON files
2. Processing dialogue contexts and responses
3. Tokenizing text data
4. Generating batches for training
5. Distributed dataset splitting

```mermaid
classDiagram
    class RMDialogDataset {
        -tokenizer
        -data: List[Tuple]
        -batch_size: int
        -c_trunc: int
        +__init__(opt, accelerator, mode)
        +__iter__()
        +__len__()
        -_load_data(dpath)
        -_build_prompt(context)
        -_encode_sample(sample)
        -_batchify(batch_samples)
        +sample_generator()
        +batch_generator()
    }
    
    class IterableDataset {
        +__iter__()
    }
    
    IterableDataset <|-- RMDialogDataset
```

Sources: [rm/reward_datahelper.py:37-207]()

### Initialization and Data Loading

When initialized, `RMDialogDataset` loads data from JSON files matching the specified mode (train or valid). The class supports distributed training by partitioning the dataset across multiple processes.

The dataset loading workflow:

1. Scan the data directory for files ending with "{mode}.json" (e.g., "train.json")
2. Load and parse each JSON file
3. Extract valid samples as (context, chosen, rejected) tuples
4. For distributed training, split data among processes

Sources: [rm/reward_datahelper.py:38-71](), [rm/reward_datahelper.py:83-103]()

## Data Format and Validation

The system expects data in a specific format and performs validation to ensure quality:

| Field | Description |
|-------|-------------|
| chosen | List of dialogue turns with the chosen response at the end |
| rejected | List of dialogue turns with the rejected response at the end |

The system validates samples by checking:
- Equal length of chosen and rejected dialogue histories
- Non-empty turn content
- Different final responses between chosen and rejected

Invalid samples are logged and skipped during processing.

Sources: [rm/reward_datahelper.py:83-103]()

## Sample Processing and Encoding

The `_encode_sample` method transforms raw data samples into tokenized vectors suitable for model input:

1. Add appropriate prefixes to dialogue turns (Human:/Assistant:)
2. Tokenize the chosen and rejected responses
3. Tokenize the dialogue context
4. Handle truncation if contexts exceed the maximum allowed length
5. Create loss masks to focus training on specific parts of the input

The processing includes special token handling (BOS, EOS, and padding tokens) and truncation strategies that prioritize preserving the most recent dialogue context.

Sources: [rm/reward_datahelper.py:106-155]()

## Batch Generation

The batch generation process:

1. Collects samples until the batch size is reached
2. Pads sequences to uniform length
3. Creates tensors for model input
4. Handles distributed dataset splitting for multi-worker setups

```mermaid
graph TD
    A["sample_generator()"] -->|"yields samples"| B["batch_generator()"]
    B -->|"collects samples"| C["_batchify()"]
    C -->|"creates tensors"| D["Training Batch"]
    
    E["Dataset"] -->|"__iter__()"| A
    
    subgraph "Batch Contents"
        D --> F["text_vec: Token IDs<br>(chosen & rejected)"]
        D --> G["loss_mask: Boolean mask"]
        D --> H["text_len: Original lengths"]
        D --> I["n_tokens: Total tokens"]
        D --> J["n_exps: Batch size"]
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
    style G fill:#f5f5f5,stroke:#333,stroke-width:1px
    style H fill:#f5f5f5,stroke:#333,stroke-width:1px
    style I fill:#f5f5f5,stroke:#333,stroke-width:1px
    style J fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [rm/reward_datahelper.py:157-207]()

### Batch Structure

The final batched data structure contains:

| Field | Description | Type |
|-------|-------------|------|
| text_vec | Tokenized IDs for chosen and rejected responses with context | torch.LongTensor |
| loss_mask | Masks to focus training on specific parts | torch.BoolTensor |
| text_len | Original text lengths before padding | List[int] |
| n_tokens | Total number of tokens in the batch | int |
| text_trunc | Flags indicating if samples were truncated | List[int] |
| n_exps | Number of examples in the batch | int |

Sources: [rm/reward_datahelper.py:157-172]()

## Tokenization and Special Token Handling

The reward model data handling system uses the LlamaTokenizer with specific configuration for special tokens:

- BOS token: `<s>`
- EOS token: `</s>`
- PAD token: `<unk>` (with ID 0)
- All tokenized samples end with the EOS token ID

The tokenization process ensures consistent handling of dialogues and maintains the conversation structure needed for the reward model to properly learn human preferences.

Sources: [rm/reward_datahelper.py:20-35]()

## Integration with Training Pipeline

In the training pipeline, the `RMDialogDataset` integrates with PyTorch's DataLoader system, which handles:

1. Multi-worker data loading for increased throughput
2. Automatic shuffling for training data
3. Batch prefetching for improved training efficiency

The dataset's compatibility with PyTorch's IterableDataset interface allows for streaming large datasets without loading them entirely into memory.

Sources: [rm/reward_datahelper.py:173-207]()

This data handling system provides the foundation for training the Reward Model, which is a critical component in the RLHF pipeline for aligning language models with human preferences.

---

