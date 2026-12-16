<!-- source: DeepWiki mcp.deepwiki.com · repo ContextualAI/HALOs · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



This document provides an introduction to HALOs (Human-centered Alignment Loss Optimization), a framework designed for aligning Large Language Models (LLMs) using various preference optimization methods. HALOs is built with modularity, extensibility, and simplicity in mind, making it suitable for researchers and practitioners working on LLM alignment.

For detailed information about specific components of HALOs, see [System Architecture](#2) and [Training Framework](#3).

## What is HALOs?

HALOs is a comprehensive framework that enables the alignment of LLMs using methods such as Direct Preference Optimization (DPO), Kahneman-Tversky Optimization (KTO), and an offline version of Proximal Policy Optimization (PPO). The framework has been tested at scales from 1B to 30B parameters and was used to train the Archangel suite of models available on Hugging Face.

Key features of HALOs include:
- Modularity: Dataloading, training, and sampling are separate components
- Extensibility: Easy to implement new dataloader or alignment losses
- Simplicity: Small, hackable codebase
- Support for LoRA (Low-Rank Adaptation) training
- Reference logit caching to reduce memory usage
- FlashAttention support for efficient training
- Distributed training with FSDP (Fully Sharded Data Parallel)

Sources: [README.md:1-12]()

## System Architecture Overview

HALOs follows a modular architecture centered around the training process, with distinct components for configuration, model management, data loading, and training algorithms.

### High-Level Architecture Diagram

```mermaid
graph TD
    A["launch.py"] --> B["Configuration"]
    A --> C["Models"]
    A --> D["Data Loaders"]
    A --> E["Trainers"]
    
    B --> B1["Hydra Config"]
    B --> B2["Loss Config"]
    B --> B3["Model Config"]
    
    C --> C1["Policy Model"]
    C --> C2["Reference Model"]
    C --> C3["Reward Model"]
    
    D --> D1["Train Iterator"]
    D --> D2["Eval Iterator"]
    
    E --> E1["BasicTrainer"]
    E1 --> E2["Training Algorithms"]
    
    subgraph "Training Algorithms"
        E2 --> DPO["DPOTrainer"]
        E2 --> KTO["KTOTrainer"]
        E2 --> PPO["PPOTrainer"]
        E2 --> SFT["SFTTrainer"]
        E2 --> SIMPO["SimPOTrainer"]
        E2 --> IPO["IPOTrainer"]
        E2 --> CDPO["CDPOTrainer"]
        E2 --> SLIC["SLiCTrainer"]
    end
```

Sources: [launch.py:1-21](), [train/trainers.py:1-18]()

The central component of the system is `launch.py`, which orchestrates the entire training process. It loads configurations via Hydra, initializes models, sets up data loaders, and instantiates the appropriate trainer based on the specified loss function.

## Training Framework Hierarchy

The HALOs training framework is built around a hierarchy of trainer classes, each specialized for different alignment methods.

```mermaid
classDiagram
    class "BasicTrainer" {
        +policy
        +reference_model
        +train()
        +eval()
        +loss() [abstract]
        +get_batch_metrics() [abstract]
    }
    
    "BasicTrainer" <|-- "SFTTrainer"
    "BasicTrainer" <|-- "PairedPreferenceTrainer"
    "BasicTrainer" <|-- "UnpairedPreferenceTrainer"
    "BasicTrainer" <|-- "PPOTrainer"
    
    "PairedPreferenceTrainer" <|-- "DPOTrainer"
    "PairedPreferenceTrainer" <|-- "CDPOTrainer"
    "PairedPreferenceTrainer" <|-- "IPOTrainer"
    "PairedPreferenceTrainer" <|-- "SimPOTrainer"
    "PairedPreferenceTrainer" <|-- "SLiCTrainer"
    "PairedPreferenceTrainer" <|-- "BradleyTerryTrainer"
    
    "UnpairedPreferenceTrainer" <|-- "KTOTrainer"
    "UnpairedPreferenceTrainer" <|-- "KTOZeroTrainer"
```

Sources: [train/trainers.py:58-76](), [train/trainers.py:379-409](), [train/trainers.py:412-477](), [train/trainers.py:480-567](), [train/trainers.py:869-1296]()

Each trainer implements a specific alignment algorithm:

| Trainer | Purpose | Parent Class |
|---------|---------|-------------|
| `SFTTrainer` | Standard supervised fine-tuning | `BasicTrainer` |
| `DPOTrainer` | Direct Preference Optimization | `PairedPreferenceTrainer` |
| `KTOTrainer` | Kahneman-Tversky Optimization | `UnpairedPreferenceTrainer` |
| `PPOTrainer` | Proximal Policy Optimization | `BasicTrainer` |
| `SimPOTrainer` | Simplified Policy Optimization | `PairedPreferenceTrainer` |
| `IPOTrainer` | Identity Policy Optimization | `PairedPreferenceTrainer` |
| `CDPOTrainer` | Conservative DPO | `PairedPreferenceTrainer` |
| `SLiCTrainer` | Sequence Likelihood Calibration | `PairedPreferenceTrainer` |
| `BradleyTerryTrainer` | Train Bradley-Terry reward model | `PairedPreferenceTrainer` |

Sources: [train/trainers.py:570-586](), [train/trainers.py:689-822](), [train/trainers.py:640-660](), [train/trainers.py:588-605](), [train/trainers.py:609-637](), [train/trainers.py:663-686](), [train/trainers.py:1298-1388]()

## Data Management System

HALOs uses a modular data loading system that supports various dataset types and formats.

```mermaid
classDiagram
    class "DataLoader" {
        +tokenizer
        +process_index
        +num_processes
        +split
        +tokenize_batch_element()
        +__iter__()
        +get_num_training_steps()
    }
    
    "DataLoader" <|-- "SFTDataLoader"
    "DataLoader" <|-- "PairedPreferenceDataLoader"
    "DataLoader" <|-- "UnpairedPreferenceDataLoader"
    "UnpairedPreferenceDataLoader" <|-- "ScoreDataLoader"
    "UnpairedPreferenceDataLoader" <|-- "HalfPrefDataLoader"
```

Sources: [launch.py:124-154]()

The data loading system supports:
- Hugging Face datasets (specified by name in the configuration)
- Local JSON files with preference data
- Different data formats for different training paradigms (SFT, paired preferences, unpaired preferences)

## Configuration System

HALOs uses Hydra for configuration management, with a hierarchical structure:

```mermaid
graph TD
    A["config.yaml"] -->|"references"| B["model/base_model.yaml"]
    A -->|"references"| C["loss/*.yaml"]
    
    B --> B1["model parameters"]
    B --> B2["optimizer settings"]
    B --> B3["LoRA/PEFT config"]
    
    C --> C1["trainer specification"]
    C --> C2["dataloader specification"]
    C --> C3["loss hyperparameters"]
    
    A --> D["experiment settings"]
    A --> E["evaluation config"]
    A --> F["wandb settings"]
```

Sources: [launch.py:43-99]()

The configuration system allows:
- Specifying the loss function to use (DPO, KTO, etc.)
- Configuring model parameters (model size, precision, etc.)
- Setting training hyperparameters (learning rate, batch size, etc.)
- Configuring evaluation settings
- Setting up experiment tracking with Weights & Biases

## Training Pipeline

The HALOs training pipeline integrates all components into a seamless workflow:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "launch.py" as L
    participant "Config" as C
    participant "Tokenizer" as T
    participant "DataLoader" as D
    participant "Models" as M
    participant "Trainer" as TR
    
    U->>L: Run with args
    L->>C: Load Hydra config
    L->>T: Initialize tokenizer
    L->>D: Create train/eval iterators
    L->>M: Initialize models
    L->>TR: Initialize trainer
    L->>TR: Start training
    
    loop Training Loop
        TR->>D: Get batch
        TR->>M: Forward pass
        TR->>TR: Compute loss
        TR->>M: Update policy
        
        alt Evaluation Step
            TR->>M: Evaluate model
            TR->>TR: Log metrics
        end
        
        alt Checkpoint Step
            TR->>TR: Save checkpoint
        end
    end
    
    TR->>TR: Save final model
    L->>U: Training complete
```

Sources: [launch.py:42-308](), [train/trainers.py:239-317]()

## Key Features

### Reference Model Caching

HALOs can cache log probabilities from the reference model to save memory during training:

```mermaid
graph TD
    A["Policy Model"] --> B["Forward Pass"]
    C["Reference Model"] --> D["Cached Log Probs?"]
    
    D -->|"Yes"| E["Load from Cache"]
    D -->|"No"| F["Compute and Cache"]
    
    B --> G["Loss Computation"]
    E --> G
    F --> G
```

Sources: [launch.py:158-195](), [train/trainers.py:453-454](), [train/trainers.py:549-550]()

### LoRA Support

HALOs supports training with LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning:

```mermaid
graph TD
    A["Model Config"] -->|"use_peft=true"| B["LoRA Configuration"]
    B --> C["Target Modules"]
    B --> D["LoRA Rank (r)"]
    B --> E["LoRA Alpha"]
    
    F["Base Model"] --> G["Apply LoRA"]
    B --> G
    G --> H["Training"]
    H --> I["Merge Weights"]
    I --> J["Save Final Model"]
```

Sources: [launch.py:211-244]()

## Conclusion

HALOs provides a comprehensive framework for aligning LLMs using various preference optimization methods. Its modular architecture makes it easy to extend with new methods and datasets, while its support for advanced features like LoRA and distributed training enables efficient training of large models.

For more detailed information about specific components, refer to the relevant wiki pages:
- [System Architecture](#2) for a detailed look at the system components
- [Training Framework](#3) for information about the training algorithms
- [Data Management](#4) for details about data loading and processing
- [Model Configuration](#5) for information about configuring models
- [Launch Scripts](#6) for guidance on using the launch scripts
- [Sampling and Evaluation](#7) for information about evaluating models

Sources: [README.md:25-97]()

---

