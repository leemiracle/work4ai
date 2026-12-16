<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · extra page PPO Data Handling · fetched 2026-12-07 -->

# PPO Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/ppo_data/train.json](data/ppo_data/train.json)
- [data/ppo_data/valid.json](data/ppo_data/valid.json)
- [ppo/ppo_datahelper.py](ppo/ppo_datahelper.py)

</details>



## Purpose and Scope

This document details the data handling mechanisms used in the Proximal Policy Optimization (PPO) training pipeline of the MOSS-RLHF system. It covers the dataset classes, data loading processes, batch generation, and special data transformations required for PPO training. For information about the overall PPO training process, see [PPO Training Pipeline](#3.1), and for reward model data handling, see [Reward Model Data Handling](#3.2.1).

## Dataset Class Hierarchy

The PPO data handling system is built around a hierarchical class structure that provides flexibility and reusability across different data handling requirements.

```mermaid
classDiagram
    class "IterDataset" {
        +__len__()
        +sample_generator()
        +batch_generator()
        +final_generator()
        +__iter__()
        +batchify()
    }
    class "OnlyPromptDataset" {
        +load_data()
        +format()
        +batchify()
        +batch_generator()
    }
    class "ExperienceDataset" {
        +get_advantages_and_returns()
        +format()
        +batchify()
        +batch_generator()
    }
    class "PPOSFTDataset" {
        +load_data()
        +format()
        +batchify()
        +batch_generator()
    }
    
    IterDataset <|-- OnlyPromptDataset
    IterDataset <|-- ExperienceDataset
    IterDataset <|-- PPOSFTDataset
```

Sources: [ppo/ppo_datahelper.py:55-173](), [ppo/ppo_datahelper.py:175-271](), [ppo/ppo_datahelper.py:274-360]()

### Base Class: IterDataset

`IterDataset` serves as the foundation for all dataset classes in the PPO pipeline. It provides core functionality for data iteration, sample generation, and batch preparation.

Key methods include:
- `sample_generator()`: Yields formatted samples from the dataset
- `batch_generator()`: Groups samples into batches
- `final_generator()`: Produces the final batched data ready for model input
- `batchify()`: Transforms a list of samples into a structured batch

Sources: [ppo/ppo_datahelper.py:55-99]()

## Main Dataset Classes

### OnlyPromptDataset

The `OnlyPromptDataset` class handles loading and processing of user prompts that will be used during rollout (sampling) phase of PPO.

```mermaid
flowchart LR
    A["JSON Files"] --> B["OnlyPromptDataset"]
    B --> C["Text Processing"]
    C -->|"apply_special_tokens()"| D["Tokenization"]
    D -->|"truncate_if_needed()"| E["Batched Prompts"]
    E --> F["Model for Sampling"]
    
    subgraph "OnlyPromptDataset Flow"
        B
        C
        D
        E
    end
```

Key features:
- Loads prompts from JSON files in the specified data path
- Adds special tokens for human/assistant prompts based on language
- Handles token length limitations through truncation
- Supports distributed training by partitioning data across processes
- Maintains a continuous prompt stream during training through infinite iteration

Sources: [ppo/ppo_datahelper.py:102-173]()

### ExperienceDataset

The `ExperienceDataset` processes the experiences collected during the PPO rollout phase, including model responses, rewards, and values.

```mermaid
flowchart TD
    A["Rollout Experiences"] --> B["ExperienceDataset"]
    B --> C["Calculate Advantages"]
    C --> D["Calculate Returns"]
    D --> E["Create Loss Masks"]
    E --> F["Generate Batches"]
    F --> G["PPO Training Update"]
    
    subgraph "PPO Experience Processing"
        B
        C
        D
        E
        F
    end
```

Key features:
- Calculates advantages and returns using GAE (Generalized Advantage Estimation)
- Creates loss masks to differentiate between context (prompt) and response tokens
- Structures experiences for PPO updates
- Handles distributed training scenarios
- Packages data for efficient batch processing

Sources: [ppo/ppo_datahelper.py:175-271]()

### PPOSFTDataset

The `PPOSFTDataset` handles data for supervised fine-tuning within the PPO training process.

```mermaid
flowchart LR
    A["SFT JSON Files"] --> B["PPOSFTDataset"]
    B --> C["Process Conversations"]
    C --> D["Add Special Tokens"]
    D --> E["Create Loss Masks"]
    E --> F["Generate Batches"]
    F --> G["PPO Pre-training Loss"]
    
    subgraph "PPO SFT Data Flow"
        B
        C
        D
        E
        F
    end
```

Key features:
- Loads conversation data from JSON files
- Formats conversations with appropriate special tokens
- Creates loss masks to focus training on assistant responses
- Provides additional supervised learning signal during PPO training
- Supports continuous training through infinite iteration

Sources: [ppo/ppo_datahelper.py:274-360]()

## Data Processing and Transformation

### Special Token Handling

The PPO data pipeline uses special tokens to differentiate between human and assistant turns in conversations, with support for both English and Chinese languages.

```mermaid
flowchart TD
    A["Input Text"] --> B{"Language?"}
    B -->|"English"| C["Human: / Assistant:"]
    B -->|"Chinese"| D["<|Human|> / <|MOSS|>"]
    C --> E["Apply Tokens"]
    D --> E
    E --> F["Tokenize"]
    F --> G["Format for Model"]
```

Key utility functions:
- `get_human_prompt(opt)`: Returns language-specific human prompt
- `get_assistant_prompt(opt)`: Returns language-specific assistant prompt
- `get_special_prompt(i, opt)`: Alternates between human and assistant prompts
- `get_model_prompt(context, eos_token, opt)`: Formats the entire context for model input

Sources: [ppo/ppo_datahelper.py:13-53]()

### Advantages and Returns Calculation

For PPO training, the `ExperienceDataset` calculates advantages and returns using the Generalized Advantage Estimation (GAE) algorithm:

```mermaid
flowchart LR
    A["Rewards"] --> C["GAE Calculation"]
    B["Values"] --> C
    C --> D["Advantages"]
    D --> E["Returns = Advantages + Values"]
    
    subgraph "PPO Reinforcement Signal"
        C
        D
        E
    end
```

The implementation follows the standard GAE formula:
- Initialize `lastgaelam = 0`
- For each timestep t (in reverse order):
  - Calculate δ = r_t + γV_{t+1} - V_t
  - Update lastgaelam = δ + γλ * lastgaelam
  - Set advantage_t = lastgaelam
- Calculate returns as advantages + values

Sources: [ppo/ppo_datahelper.py:192-208]()

## Data Flow in PPO Training

The following diagram illustrates how the dataset classes interact within the overall PPO training pipeline:

```mermaid
flowchart TD
    A["JSON Prompt Files"] --> B["OnlyPromptDataset"]
    B --> C["Rollout Phase"]
    C --> D["Model Generates Responses"]
    D --> E["Reward Model Evaluation"]
    
    F["SFT Data Files"] --> G["PPOSFTDataset"]
    
    E --> H["Experience Collection"]
    H --> I["ExperienceDataset"]
    I --> J["PPO Update Phase"]
    G --> J
    
    J --> K["Improved Policy Model"]
    K --> C
    
    subgraph "Data Processing Components"
        B
        G
        I
    end
```

This cycle continues until the training is complete, with each iteration potentially improving the policy model.

Sources: [ppo/ppo_datahelper.py:102-173](), [ppo/ppo_datahelper.py:175-271](), [ppo/ppo_datahelper.py:274-360]()

## Example Data Structure

The PPO training uses JSON data files containing conversation examples. Here's a representation of the data structure:

```mermaid
flowchart TD
    A["JSON File"] --> B["List of Conversations"]
    B --> C["Conversation 1"]
    B --> D["Conversation 2"]
    B --> E["..."]
    
    C --> F["Turn 1 (Human)"]
    C --> G["Turn 2 (Assistant)"]
    C --> H["..."]
    
    subgraph "Data Structure"
        B
        C
        D
        E
        F
        G
        H
    end
```

Example conversation format from the data files:
```
[
  "列出两种沙漠生物群系的名称。",
  "1. 撒哈拉绿洲生物群系 (Sahara Desert oasis biome)
   2. 地中海沙漠和灌木丛生物群系 (Mediterranean desert and shrubland biome)"
]
```

Sources: [data/ppo_data/train.json:1-139](), [data/ppo_data/valid.json:1-139]()

## Implementation Details

### Batch Processing

All dataset classes implement a `batchify` method that transforms individual samples into batches suitable for model input. Key operations include:

1. Padding sequences to equal length
2. Converting lists to PyTorch tensors
3. Creating appropriate attention masks
4. Constructing loss masks to focus on specific parts of the sequence during training

For example, `ExperienceDataset.batchify` creates tensors for:
- Input text vectors
- Loss masks
- Log probabilities
- Values, advantages, and returns
- Reward information

Sources: [ppo/ppo_datahelper.py:237-270]()

### Distributed Training Support

All dataset classes support distributed training through:
- Data partitioning based on process rank and world size
- Proper batch distribution across multiple GPUs
- Compatible batch generation for distributed environments

The implementation uses the Accelerator object to determine the process rank and total number of processes:

```python
if accelerator and self.accelerator.use_distributed:
    self.data = self.data[self.accelerator.process_index::self.accelerator.num_processes]
```

Sources: [ppo/ppo_datahelper.py:125-127](), [ppo/ppo_datahelper.py:296-297]()

## Summary

The PPO data handling system provides a flexible and efficient pipeline for training language models using the PPO algorithm. It handles data loading, processing, and batch generation for both the rollout phase (generating responses) and the update phase (optimizing the policy). The system supports both English and Chinese languages, distributed training, and additional supervised fine-tuning signals.

Key components include:
- Base `IterDataset` class with common functionality
- `OnlyPromptDataset` for handling prompts during rollout
- `ExperienceDataset` for processing experiences during updates
- `PPOSFTDataset` for additional supervised fine-tuning
- Utility functions for special token handling and data formatting

This data pipeline serves as the foundation for the PPO training process in the MOSS-RLHF system.

---

