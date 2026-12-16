# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/config.yaml](config/config.yaml)
- [config/model/base_model.yaml](config/model/base_model.yaml)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the HALOs (Human-centered Alignment Loss Optimization) system architecture, detailing how the system components interact to enable training and alignment of Large Language Models (LLMs). It covers the high-level system design, core components, data flow, and execution pipeline.

For information on specific training methods and algorithms, see [Training Framework](#3). For detailed dataset handling, see [Data Management](#4).

## High-Level Architecture Overview

HALOs is built with a modular, extensible architecture centered around a core training pipeline that supports various alignment techniques. The system enables training LLMs with different optimization methods including DPO (Direct Preference Optimization), KTO (Kahneman-Tversky Optimization), PPO (Proximal Policy Optimization), and more.

### Core System Architecture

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
    E1 --> E2["Various Training Algorithms"]
    
    A --> F["Accelerator"]
    A --> G["Optimizer & Scheduler"]
    A --> H["Experiment Tracking"]
```

Sources:
- [launch.py:1-316]()
- [README.md:1-10]()
- [config/config.yaml:1-83]()

The system is architected around `launch.py`, which serves as the entry point and orchestrator for the entire training process. It loads configurations using Hydra, initializes models, sets up data loaders, and instantiates trainers based on the specified alignment method.

## Launch System

The launch system is the entry point for all training jobs. It handles command-line arguments, loads configuration files, initializes components, and manages the training process.

```mermaid
flowchart TD
    A["launch.py:main()"] --> B["Load Hydra Config"]
    B --> C["Initialize Accelerator"]
    C --> D["Prepare Tokenizer"]
    D --> E["Create Data Loaders"]
    E --> F["Set Up Models"]
    F --> G["Initialize Optimizer/Scheduler"]
    G --> H["Create Trainer"]
    H --> I["Launch Training"]
    I --> J["Save Final Model"]
```

Sources:
- [launch.py:42-310]()

The launch system performs several key setup steps:

1. **Configuration Loading**: Uses Hydra to load and resolve configuration files from the `config/` directory.
2. **Accelerator Setup**: Initializes distributed training via Hugging Face Accelerator.
3. **Model Initialization**: Loads policy, reference, and optionally reward models.
4. **Data Loading**: Sets up appropriate data iterators based on the selected training approach.
5. **Optimizer Configuration**: Creates optimizers and learning rate schedulers.
6. **Trainer Initialization**: Instantiates the appropriate trainer class based on the chosen alignment method.

Key code blocks:
- Model initialization: [launch.py:196-245]()
- Data loader setup: [launch.py:126-154]()
- Trainer initialization: [launch.py:287-300]()

## Trainer Hierarchy

HALOs uses a hierarchical trainer system to support different alignment approaches while sharing core functionality. All trainers inherit from `BasicTrainer`, which provides fundamental training loop management, model handling, and evaluation procedures.

```mermaid
classDiagram
    class "BasicTrainer" {
        +policy
        +reference_model
        +train_iterator
        +eval_iterator
        +get_batch_logps()
        +get_batch_samples()
        +loss()
        +train()
        +eval()
        +save()
    }
    
    BasicTrainer <|-- "SFTTrainer"
    BasicTrainer <|-- "PairedPreferenceTrainer"
    BasicTrainer <|-- "UnpairedPreferenceTrainer"
    BasicTrainer <|-- "PPOTrainer"
    
    "PairedPreferenceTrainer" <|-- "DPOTrainer"
    "PairedPreferenceTrainer" <|-- "CDPOTrainer"
    "PairedPreferenceTrainer" <|-- "IPOTrainer"
    "PairedPreferenceTrainer" <|-- "SimPOTrainer"
    "PairedPreferenceTrainer" <|-- "SLiCTrainer"
    
    "UnpairedPreferenceTrainer" <|-- "KTOTrainer"
    "UnpairedPreferenceTrainer" <|-- "KTOZeroTrainer"
    
    class "PairedPreferenceTrainer" {
        +concatenated_inputs()
        +forward()
        +get_batch_metrics()
    }
    
    class "UnpairedPreferenceTrainer" {
        +forward()
        +get_batch_metrics()
    }
```

Sources:
- [train/trainers.py:58-376]()
- [train/trainers.py:379-409]()
- [train/trainers.py:412-477]()
- [train/trainers.py:480-567]()

Each trainer implements specific alignment algorithms:

1. **BasicTrainer**: The base class that provides core functionality like forward propagation, evaluation, and checkpointing.
2. **SFTTrainer**: For standard supervised fine-tuning.
3. **PairedPreferenceTrainer**: For methods that use paired preferences (chosen vs. rejected responses), such as DPO.
4. **UnpairedPreferenceTrainer**: For methods that use unpaired preferences, such as KTO.
5. **PPOTrainer**: For reinforcement learning with policy gradients.

The specific algorithm trainers (DPO, KTO, etc.) override the `loss()` method to implement their respective optimization techniques.

## Model System

HALOs supports multiple model types and configurations, with special handling for policy and reference models.

```mermaid
graph TD
    A["PolicyModel"] --> B["AutoModelForCausalLM"]
    A --> C["AutoModelForCausalLMWithValueHead<br/>(for PPO)"]
    
    D["ReferenceModel"] --> E["AutoModelForCausalLM"]
    D --> F["ReferenceModelWrapper<br/>(for caching)"]
    
    G["RewardModel"] --> H["AutoModelForBradleyTerry"]
    
    I["PEFT/LoRA"] -.-> A
    
    subgraph "Model Initialization"
        J["load_from_pretrained()"]
        K["resize_tokens()"]
        L["enable_checkpointing()"]
        M["apply_lora()"]
    end
```

Sources:
- [launch.py:157-205]()
- [launch.py:211-243]()
- [config/model/base_model.yaml:1-71]()

The model system supports:

1. **Policy Model**: The model being trained, which can be initialized from scratch or from a pretrained checkpoint.
2. **Reference Model**: Used in RLHF methods as a baseline for computing rewards or KL penalties.
3. **Reward Model**: Optional, used in methods like PPO to provide explicit reward signals.

Key features:
- Support for PEFT/LoRA for parameter-efficient fine-tuning
- Flexible model architecture with support for different model types
- Reference logit caching to reduce memory usage

## Data Management

HALOs includes a flexible data loading system that can handle different types of preference datasets.

```mermaid
classDiagram
    class "DataLoader" {
        +tokenizer
        +process_index
        +num_processes
        +split
        +__iter__()
        +get_num_training_steps()
    }
    
    DataLoader <|-- "SFTDataLoader"
    DataLoader <|-- "PairedPreferenceDataLoader"
    DataLoader <|-- "UnpairedPreferenceDataLoader"
    
    UnpairedPreferenceDataLoader <|-- "ScoreDataLoader"
    UnpairedPreferenceDataLoader <|-- "HalfPrefDataLoader"
    
    class "SFTDataLoader" {
        +tokenize_batch_element()
        +collate()
    }
    
    class "PairedPreferenceDataLoader" {
        +tokenize_batch_element()
        +collate()
    }
    
    class "UnpairedPreferenceDataLoader" {
        +tokenize_batch_element()
        +collate()
    }
```

Sources:
- [launch.py:126-154]()

Data loaders in HALOs:
1. **SFTDataLoader**: For standard supervised fine-tuning data.
2. **PairedPreferenceDataLoader**: For data with explicit pairs of preferred and non-preferred responses.
3. **UnpairedPreferenceDataLoader**: For data where preferences are not paired (e.g., score-based feedback).

The data loading system handles:
- Tokenization of inputs and targets
- Batching and padding
- Distributed data loading across multiple GPUs
- Dataset mixing when training on multiple datasets

## Configuration System

HALOs uses Hydra for configuration management, with a hierarchical structure of configuration files.

```mermaid
graph TD
    A["config.yaml<br/>(Root Config)"] --> B["model/*.yaml<br/>(Model Configs)"]
    A --> C["loss/*.yaml<br/>(Loss Configs)"]
    
    B --> B1["base_model.yaml"]
    B --> B2["llama.yaml"]
    B --> B3["..."]
    
    C --> C1["dpo.yaml"]
    C --> C2["kto.yaml"]
    C --> C3["sft.yaml"]
    C --> C4["..."]
    
    D["Command Line Args"] -.-> A
    D -.-> B
    D -.-> C
```

Sources:
- [config/config.yaml:1-83]()
- [config/model/base_model.yaml:1-71]()
- [launch.py:42-50]()

The configuration system:
1. **Root Config**: `config/config.yaml` defines experiment-wide settings.
2. **Model Config**: Files in `config/model/` define model architecture and parameters.
3. **Loss Config**: Files in `config/loss/` define the training method and its hyperparameters.

Configuration parameters can be overridden via command line arguments, making it easy to experiment with different settings.

## Training Workflow

The training workflow in HALOs follows a structured process:

```mermaid
sequenceDiagram
    participant U as "User"
    participant L as "launch.py"
    participant T as "Trainer"
    participant M as "Policy Model"
    participant R as "Reference Model"
    participant D as "Data Iterator"
    participant E as "Evaluator"
    
    U->>L: Execute with args
    L->>T: Initialize
    
    loop Training Loop
        T->>D: Get batch
        D->>T: Return batch
        
        alt Use Reference Model
            T->>R: Compute reference logprobs
            R->>T: Return reference logprobs
        end
        
        T->>M: Forward pass
        M->>T: Return logits/logprobs
        
        T->>T: Compute loss
        T->>M: Backward pass (update)
        
        alt Evaluation Step
            T->>E: Run evaluation
            E->>T: Return metrics
            
            opt Save Checkpoint
                T->>T: Save model
            end
        end
    end
    
    T->>L: Complete training
    L->>L: Save final model
    L->>U: Return results
```

Sources:
- [train/trainers.py:239-322]()
- [launch.py:302-306]()

Key aspects of the training workflow:
1. **Initialization**: Set up models, data iterators, and optimizers.
2. **Training Loop**: Iterate through batches, compute losses, and update the policy model.
3. **Evaluation**: Periodically evaluate the model on test data.
4. **Checkpointing**: Save model checkpoints at regular intervals or after evaluation.
5. **Finalization**: Save the final model and clean up resources.

The specific computations within the training loop depend on the chosen training algorithm (DPO, KTO, etc.).

## Integration with External Libraries

HALOs integrates with several external libraries to enable its functionality:

| Library | Purpose |
|---------|---------|
| Hugging Face Transformers | Model loading and management |
| Hugging Face Accelerate | Distributed training and device management |
| Hydra | Configuration management |
| PEFT | Parameter-efficient fine-tuning |
| Weights & Biases | Experiment tracking |

Sources:
- [launch.py:22-38]()
- [train/trainers.py:20-56]()

## Conclusion

The HALOs architecture is designed for flexibility and extensibility, allowing researchers and practitioners to implement and experiment with various alignment techniques for large language models. The modular design separates concerns across different components (data loading, model management, training algorithms), making it easy to add new methods or adapt existing ones.

The system provides a unified interface for training LLMs with different optimization objectives while sharing common infrastructure for data handling, model management, and evaluation.

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



The HALOs Training Framework provides the core architecture for training language models with various alignment methods. This page covers the design of the training system, explaining how different trainers are structured and how they work together with other components to enable the training of language models.

For specific implementations of individual trainers, see [BasicTrainer](#3.1), [Paired Preference Trainers](#3.2), [Unpaired Preference Trainers](#3.3), [Reinforcement Learning Trainers](#3.4), and [Supervised Fine-Tuning](#3.5).

## Overview

The HALOs Training Framework is designed with modularity and extensibility in mind. It provides a hierarchy of trainer classes that implement different alignment techniques while sharing common functionality. The framework supports various training approaches including:

- Supervised Fine-Tuning (SFT)
- Direct Preference Optimization (DPO) and variants
- Kahneman-Tversky Optimization (KTO)
- Proximal Policy Optimization (PPO)
- Other preference-based methods

Each trainer handles specific aspects of the training process including forward/backward passes, loss calculation, metric logging, and checkpointing.

Sources: [train/trainers.py:6-18](train/trainers.py:6-18), [README.md:7-10](README.md:7-10)

## Trainer Hierarchy

The training framework is organized as a class hierarchy with a base `BasicTrainer` class that provides core functionality, and specialized subclasses that implement specific alignment algorithms.

### Trainer Class Hierarchy Diagram

```mermaid
classDiagram
    class BasicTrainer {
        +__init__()
        +prepare_accelerator()
        +get_batch_logps()
        +get_batch_samples()
        +loss() [abstract]
        +get_batch_metrics() [abstract]
        +eval()
        +train()
        +save()
        +free_memory()
    }
    
    BasicTrainer <|-- SFTTrainer
    BasicTrainer <|-- PairedPreferenceTrainer
    BasicTrainer <|-- UnpairedPreferenceTrainer
    BasicTrainer <|-- PPOTrainer
    
    PairedPreferenceTrainer <|-- DPOTrainer
    PairedPreferenceTrainer <|-- CDPOTrainer
    PairedPreferenceTrainer <|-- IPOTrainer
    PairedPreferenceTrainer <|-- SimPOTrainer
    PairedPreferenceTrainer <|-- SLiCTrainer
    PairedPreferenceTrainer <|-- BradleyTerryTrainer
    
    UnpairedPreferenceTrainer <|-- KTOTrainer
    UnpairedPreferenceTrainer <|-- KTOZeroTrainer
    
    class SFTTrainer {
        +get_batch_metrics()
    }
    
    class PairedPreferenceTrainer {
        +forward()
        +get_batch_metrics()
        +concatenated_inputs()
    }
    
    class UnpairedPreferenceTrainer {
        +forward()
        +get_batch_metrics()
    }
    
    class PPOTrainer {
        +forward()
        +get_batch_metrics()
        +compute_advantages()
        +get_reward_scores()
    }
```

Sources: [train/trainers.py:58-376](train/trainers.py:58-376), [train/trainers.py:379-409](train/trainers.py:379-409), [train/trainers.py:412-477](train/trainers.py:412-477), [train/trainers.py:480-567](train/trainers.py:480-567), [train/trainers.py:869-1296](train/trainers.py:869-1296)

## Trainer Categories

There are four main categories of trainers in the HALOs framework:

1. **Basic Trainer**: Provides core functionality like accelerator setup, batch processing, evaluation, and checkpointing.
2. **Paired Preference Trainers**: Handle methods that use paired examples (chosen/rejected), like DPO.
3. **Unpaired Preference Trainers**: Handle methods that use unpaired examples, like KTO.
4. **Specialized Trainers**: Include SFT for supervised learning and PPO for reinforcement learning.

Each trainer implements its own `loss` and `get_batch_metrics` methods to define the specific training algorithm.

Sources: [train/trainers.py:6-18](train/trainers.py:6-18)

## Training Workflow

The training process follows a standard workflow defined in the base `BasicTrainer` class and customized by specific subclasses.

### Training Workflow Diagram

```mermaid
flowchart TD
    A["launch.py"] --> B["Initialize config"]
    B --> C["Create data loaders"]
    C --> D["Initialize models"]
    D --> E["Create trainer"]
    E --> F["Start training loop"]
    
    subgraph "Training Loop"
        F --> G["Process batch"]
        G --> H["Compute metrics"]
        H --> I["Calculate loss"]
        I --> J["Backward pass"]
        J --> K["Update model"]
        K --> L["Log metrics"]
        L --> M{"Evaluation time?"}
        M -- Yes --> N["Run evaluation"]
        M -- No --> G
        N --> O{"Save checkpoint?"}
        O -- Yes --> P["Save model"]
        O -- No --> G
        P --> G
    end
```

Sources: [train/trainers.py:239-321](train/trainers.py:239-321), [launch.py:42-310](launch.py:42-310)

## Key Components and Interaction

The training framework interacts with several other components of the HALOs system:

### System Component Interaction Diagram

```mermaid
flowchart LR
    A["launch.py"] --> B["trainers.py\nBasicTrainer"]
    A --> C["dataloader.py\nDataLoader"]
    A --> D["models.py\nAutoModelForCausalLM"]
    
    B <--> C
    B <--> D
    B <--> E["Hydra Config"]
    B <--> F["Accelerator"]
    B <--> G["Optimizer"]
    
    subgraph "Training Framework"
        B --- B1["SFTTrainer"]
        B --- B2["PairedPreferenceTrainer"]
        B --- B3["UnpairedPreferenceTrainer"]
        B --- B4["PPOTrainer"]
        
        B2 --- DPO["DPOTrainer"]
        B2 --- CDPO["CDPOTrainer"]
        B2 --- IPO["IPOTrainer"]
        B2 --- SimPO["SimPOTrainer"]
        B2 --- SLiC["SLiCTrainer"]
        B2 --- BT["BradleyTerryTrainer"]
        
        B3 --- KTO["KTOTrainer"]
        B3 --- KTOZero["KTOZeroTrainer"]
    end
```

Sources: [launch.py:42-310](launch.py:42-310), [train/trainers.py:58-376](train/trainers.py:58-376)

## Core Trainer Functionality

The `BasicTrainer` class provides the foundation for all training implementations with several key methods:

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize the trainer with tokenizer, models, optimizers, etc. |
| `prepare_accelerator` | Set up distributed training with Accelerator |
| `get_batch_logps` | Compute token-level log probabilities |
| `get_batch_samples` | Generate samples from the policy model |
| `loss` | Abstract method, implemented by subclasses to define loss |
| `get_batch_metrics` | Abstract method, implemented by subclasses to compute metrics |
| `eval` | Run evaluation on test data |
| `train` | Implement the main training loop |
| `save` | Save model checkpoints |
| `free_memory` | Clean up GPU memory |

Sources: [train/trainers.py:58-376](train/trainers.py:58-376)

## Training Process

### Initialization

The training process begins in `launch.py`, which:

1. Loads configuration from Hydra
2. Initializes the Accelerator for distributed training
3. Creates data loaders for training and evaluation
4. Loads policy and reference models
5. Sets up optimizer and learning rate scheduler
6. Initializes the appropriate trainer class

Sources: [launch.py:42-300](launch.py:42-300)

### Training Loop

The training loop, implemented in `BasicTrainer.train()`, follows these steps:

1. Set models to training mode
2. Process batches of data
3. Compute loss and metrics
4. Perform gradient accumulation if needed
5. Update model parameters
6. Log metrics and update progress
7. Periodically evaluate on test data
8. Save checkpoints

Sources: [train/trainers.py:239-321](train/trainers.py:239-321)

### Model Components in Training

```mermaid
flowchart TB
    subgraph "Model Components"
        A["Policy Model"] --> A1["get_batch_logps()"]
        A --> A2["generate()"]
        
        B["Reference Model"] --> B1["get_batch_logps()"]
        
        C["BasicTrainer"] --> C1["loss()"]
        C --> C2["get_batch_metrics()"]
        C --> C3["train()"]
        C --> C4["eval()"]
        
        A1 --> C1
        B1 --> C1
        C1 --> C2
        C2 --> C3
        C2 --> C4
    end
```

Sources: [train/trainers.py:120-153](train/trainers.py:120-153), [train/trainers.py:155-175](train/trainers.py:155-175)

## Specific Training Methods

The framework implements various training methods through specialized trainers:

### Supervised Fine-Tuning (SFT)

`SFTTrainer` implements standard supervised learning by maximizing the log probability of target sequences.

Sources: [train/trainers.py:379-409](train/trainers.py:379-409)

### Paired Preference Optimization

`PairedPreferenceTrainer` provides the foundation for methods that use paired examples (chosen/rejected):
- `DPOTrainer`: Direct Preference Optimization
- `CDPOTrainer`: Conservative DPO
- `IPOTrainer`: Identity Preference Optimization
- `SimPOTrainer`: Simple Preference Optimization
- `SLiCTrainer`: Sequence Likelihood Calibration

Each implements its own loss function based on comparing chosen and rejected examples.

Sources: [train/trainers.py:480-567](train/trainers.py:480-567), [train/trainers.py:570-686](train/trainers.py:570-686)

### Unpaired Preference Optimization

`UnpairedPreferenceTrainer` supports methods that work with unpaired examples:
- `KTOTrainer`: Kahneman-Tversky Optimization
- `KTOZeroTrainer`: KTO variant with zero reference point

Sources: [train/trainers.py:412-477](train/trainers.py:412-477), [train/trainers.py:689-866](train/trainers.py:689-866)

### Reinforcement Learning

`PPOTrainer` implements offline Proximal Policy Optimization, using a value head to estimate advantages and a reward model to judge examples.

Sources: [train/trainers.py:869-1296](train/trainers.py:869-1296)

## Integration with Launch System

The training framework is designed to be launched via `launch.py`, which handles configuration and initialization:

```mermaid
sequenceDiagram
    participant User
    participant Launch as "launch.py"
    participant Config as "Hydra Config"
    participant DataLoader
    participant Models
    participant Trainer
    
    User->>Launch: Run with arguments
    Launch->>Config: Load configuration
    Launch->>DataLoader: Initialize data loaders
    Launch->>Models: Initialize policy & reference models
    Launch->>Trainer: Create trainer
    Launch->>Trainer: Start training
    
    loop Training
        Trainer->>DataLoader: Get batch
        DataLoader->>Trainer: Return batch
        Trainer->>Models: Forward pass
        Trainer->>Trainer: Compute loss
        Trainer->>Models: Backward pass
        Trainer->>Models: Update parameters
        
        alt Evaluation step
            Trainer->>DataLoader: Get evaluation batch
            DataLoader->>Trainer: Return evaluation batch
            Trainer->>Models: Forward pass (eval mode)
            Trainer->>Trainer: Log metrics
        end
        
        alt Checkpoint step
            Trainer->>Models: Save checkpoint
        end
    end
    
    Launch->>Models: Save final model
    Launch->>User: Return results
```

Sources: [launch.py:42-310](launch.py:42-310)

## Extending the Framework

The HALOs training framework is designed to be easily extended with new training methods. To add a new trainer:

1. Subclass an appropriate base trainer (`PairedPreferenceTrainer`, `UnpairedPreferenceTrainer`, etc.)
2. Implement the `loss` method to define your custom loss function
3. Optionally override `get_batch_metrics` for custom metrics
4. Add a configuration file in `config/loss/` to specify your trainer and other parameters

Sources: [README.md:40-65](README.md:40-65)

## Key Design Patterns

The framework employs several important design patterns:

- **Template Method Pattern**: Base classes define the skeleton of the training algorithm, while subclasses implement specific steps.
- **Strategy Pattern**: Different loss functions can be swapped in and out without changing the main training loop.
- **Factory Pattern**: The `launch.py` script acts as a factory, creating the appropriate trainer based on configuration.

These patterns make the framework modular, extensible, and easy to customize for different alignment techniques.

Sources: [train/trainers.py:6-18](train/trainers.py:6-18)

---

# Page: BasicTrainer

# BasicTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



## Overview

The `BasicTrainer` class serves as the foundation for all trainers in the HALOs (Human-centered Alignment Loss Optimization) framework. It provides core functionality for training language models using various alignment methods, handling distributed training, evaluation, logging, and model saving. Specific training algorithms like DPO (Direct Preference Optimization), KTO (Kahneman-Tversky Optimization), and PPO (Proximal Policy Optimization) are implemented through subclasses that inherit from `BasicTrainer`.

For specific training algorithms, see [Paired Preference Trainers](#3.2), [Unpaired Preference Trainers](#3.3), [Reinforcement Learning Trainers](#3.4), and [Supervised Fine-Tuning](#3.5).

Sources: [train/trainers.py:7-18]()

## Class Hierarchy

```mermaid
classDiagram
    class BasicTrainer {
        +policy_hf_model_class
        +reference_hf_model_class
        +use_reference_model
        +__init__()
        +prepare_accelerator()
        +get_batch_logps()
        +get_batch_samples()
        +loss() [abstract]
        +get_batch_metrics() [abstract]
        +eval()
        +train()
        +save()
        +free_memory()
    }
    BasicTrainer <|-- SFTTrainer
    BasicTrainer <|-- PairedPreferenceTrainer
    BasicTrainer <|-- UnpairedPreferenceTrainer
    BasicTrainer <|-- PPOTrainer
    
    class SFTTrainer {
        +get_batch_metrics()
    }
    
    class PairedPreferenceTrainer {
        +concatenated_inputs()
        +forward()
        +get_batch_metrics()
    }
    
    class UnpairedPreferenceTrainer {
        +forward()
        +get_batch_metrics()
    }
    
    class PPOTrainer {
        +prepare_accelerator()
        +forward()
        +get_reward_scores()
        +compute_advantages()
        +loss()
        +get_global_batch_dict()
        +get_batch_metrics()
        +eval()
        +train()
        +save()
    }
    
    PairedPreferenceTrainer <|-- DPOTrainer
    PairedPreferenceTrainer <|-- CDPOTrainer
    PairedPreferenceTrainer <|-- IPOTrainer
    PairedPreferenceTrainer <|-- SimPOTrainer
    PairedPreferenceTrainer <|-- SLiCTrainer
    PairedPreferenceTrainer <|-- BradleyTerryTrainer
    
    UnpairedPreferenceTrainer <|-- KTOTrainer
    UnpairedPreferenceTrainer <|-- KTOZeroTrainer
```

Sources: [train/trainers.py:58-1389]()

## Key Class Properties

The `BasicTrainer` class defines important class properties that determine how it interfaces with models:

```python
policy_hf_model_class = AutoModelForCausalLM
reference_hf_model_class = AutoModelForCausalLM
use_reference_model = True
```

These properties indicate:
- Which Hugging Face model class to use for the policy model
- Which Hugging Face model class to use for the reference model
- Whether a reference model is required

Subclasses can override these properties to specify different model types or requirements.

Sources: [train/trainers.py:58-61]()

## Initialization

The `BasicTrainer` is initialized with the following components:

```mermaid
flowchart TB
    subgraph "BasicTrainer.__init__()"
        A["Set random seeds"] --> B["Store configuration"]
        B --> C["Load models"]
        C --> D["Store iterators"]
        D --> E["Store optimizer & scheduler"]
        E --> F["Prepare accelerator"]
    end

    subgraph "Input Components"
        T["tokenizer"] 
        C1["config"] 
        TI["train_iterator"]
        EI["eval_iterator"]
        AC["accelerator"]
        OP["optimizer"]
        SC["scheduler"]
        PM["policy model"]
        RM["reference_model (optional)"]
        RM_RM["reward_model (optional)"]
    end

    T --> C
    C1 --> B
    TI --> D
    EI --> D
    AC --> F
    OP --> E
    SC --> E
    PM --> C
    RM --> C
    RM_RM --> C
```

Sources: [train/trainers.py:63-106](), [launch.py:286-301]()

## Core Methods

### Preparing the Accelerator

The `prepare_accelerator` method ensures models, optimizer, and scheduler are properly set up for distributed training:

```python
def prepare_accelerator(self):
    """Prepare the Accelerator."""
    self.policy, self.reference_model, self.optimizer, self.scheduler = self.accelerator.prepare(
        self.policy,
        self.reference_model,
        self.optimizer, 
        self.scheduler
    )

    if self.reward_model:
        self.reward_model = self.accelerator.prepare(self.reward_model)
```

Sources: [train/trainers.py:108-119]()

### Computing Log Probabilities

The `get_batch_logps` method calculates token-level log probabilities:

```python
def get_batch_logps(self, logits: torch.FloatTensor, labels: torch.LongTensor):
    """Compute the token-level log probabilities of the given labels under the given logits."""
    # ignoring vocab size, batch size x length should be equal
    assert logits.shape[:-1] == labels.shape

    labels = labels[:, 1:].clone()
    logits = logits[:, :-1, :]
    loss_mask = (labels != -100)

    # dummy token; we'll ignore the losses on these tokens later
    labels[labels == -100] = 0

    distribution_logps = logits.float().log_softmax(-1)
    per_token_logps = torch.gather(distribution_logps, dim=2, index=labels.unsqueeze(2)).squeeze(2)

    return per_token_logps * loss_mask
```

This method:
1. Shifts labels and logits to align properly (teacher forcing approach)
2. Creates a mask to ignore padding tokens (-100)
3. Computes log probabilities for each token
4. Applies the mask to zero out padding tokens

Sources: [train/trainers.py:120-136]()

### Generating Samples

The `get_batch_samples` method generates text completions from the policy model:

```python
def get_batch_samples(self, batch: Dict[str, torch.LongTensor]) -> Tuple[str, str]:
    """Generate samples from the policy."""
    with self.accelerator.autocast():
        policy_output = self.policy.generate(
            batch['prompt_input_ids'],
            attention_mask=batch['prompt_attention_mask'],
            max_length=self.config.model.max_length,
            do_sample=True,
            pad_token_id=self.tokenizer.pad_token_id,
            top_p=self.config.top_p,
        )
    
    policy_output = pad_to_length(policy_output, self.config.model.max_length, self.tokenizer.pad_token_id)
    policy_output = self.accelerator.gather(policy_output)
    policy_output_decoded = self.tokenizer.batch_decode(policy_output, skip_special_tokens=True)

    return policy_output_decoded
```

Sources: [train/trainers.py:137-153]()

### Abstract Methods

`BasicTrainer` defines two abstract methods that must be implemented by subclasses:

1. **Loss Calculation** (`loss`): Computes the loss based on policy and reference model outputs:

```python
def loss(self,
         batch: Dict,
         policy_chosen_logps: torch.FloatTensor,
         policy_rejected_logps: torch.FloatTensor,
         reference_chosen_logps: torch.FloatTensor,
         reference_rejected_logps: torch.FloatTensor) -> Tuple[torch.FloatTensor, torch.FloatTensor, torch.FloatTensor]:
    """
    Args:
        batch: batch of data, mapping keys to Tensors
        policy_chosen_logps: Log probabilities of the policy model for the chosen responses. Shape: (microbatch_size,)
        policy_rejected_logps: Log probabilities of the policy model for the rejected responses. Shape: (microbatch_size,)
        reference_chosen_logps: Log probabilities of the reference model for the chosen responses. Shape: (microbatch_size,)
        reference_rejected_logps: Log probabilities of the reference model for the rejected responses. Shape: (microbatch_size,)

    Returns:
        A tuple of three tensors: (losses, chosen_rewards, rejected_rewards).
        The losses tensor contains the losses, one for each example (sif chosen_only or rejected_only, only n/2 losses).
        The chosen_rewards and rejected_rewards tensors contain the rewards for the chosen and rejected responses, respectively, for reporting.
        Note that rejected responses do not factor into the loss, only the reward calculation.
    """
    raise NotImplementedError
```

2. **Batch Metrics** (`get_batch_metrics`): Calculates loss and other metrics for a batch:

```python
def get_batch_metrics(self, batch: Dict[str, Union[List, torch.LongTensor]], mode: str=None) -> Tuple[torch.FloatTensor, Dict]:
    """Compute the loss and other metrics for the given batch of inputs.
    
    Arg:
        batch: dictionary of inputs for the batch (what is required will vary depending on the trainer)
        mode: one of 'train', 'eval', 'sample'

    Returns:
        A tuple of a scalar loss and a dict of metrics.
    """
    raise NotImplementedError
```

Sources: [train/trainers.py:155-187]()

## Training and Evaluation Flow

### Training Loop

The `train` method implements the main training loop:

```mermaid
flowchart TD
    Start["train()"] --> SetupModels["Set models to appropriate modes"]
    SetupModels --> InitVariables["Initialize metrics tracking"]
    InitVariables --> A["Fetch next batch"]

    A --> CheckSkip{"Batch counter < skip batches?"}
    CheckSkip -- Yes --> SkipBatch["Skip batch and increment counters"]
    SkipBatch --> A
    
    CheckSkip -- No --> CheckEval{"Time for evaluation?"}
    CheckEval -- Yes --> RunEval["Run evaluation"]
    RunEval --> CheckSave{"Should save checkpoint?"}
    CheckSave -- Yes --> SaveModel["Save checkpoint"]
    CheckSave -- No --> TrainStep
    
    CheckEval -- No --> TrainStep["Set policy to train mode"]
    TrainStep --> Accumulate["Begin gradient accumulation"]
    Accumulate --> ForwardPass["Run forward pass and compute metrics"]
    ForwardPass --> BackwardPass["Run backward pass"]
    BackwardPass --> ClipGradients["Clip gradients"]
    ClipGradients --> OptimizerStep["Optimizer step"]
    OptimizerStep --> SchedulerStep["Scheduler step"]
    SchedulerStep --> ZeroGrad["Zero gradients"]
    
    ZeroGrad --> UpdateCounters["Update batch and example counters"]
    UpdateCounters --> LoggingCheck{"Time to log metrics?"}
    LoggingCheck -- Yes --> ComputeMetrics["Compute mean metrics"]
    ComputeMetrics --> LogMetrics["Log metrics"]
    LogMetrics --> ClearMetrics["Clear metrics"]
    ClearMetrics --> CheckMemory
    
    LoggingCheck -- No --> CheckMemory{"Accumulated >= grad_accum_steps?"}
    CheckMemory -- Yes --> FreeMemory["Free memory"]
    FreeMemory --> A
    
    CheckMemory -- No --> A
    
    A -- "End of dataset" --> End["End training"]
```

The training loop handles:
- Batch skipping for resuming from checkpoints
- Periodic evaluation
- Checkpoint saving
- Gradient accumulation
- Metrics logging
- Memory management

Sources: [train/trainers.py:239-321]()

### Evaluation Process

The `eval` method performs model evaluation:

```mermaid
flowchart TD
    Start["eval()"] --> SetupModels["Set models to evaluation mode"]
    SetupModels --> InitMetrics["Initialize metrics tracking"]
    InitMetrics --> A["Fetch next eval batch"]
    
    A --> NoGradContext["Enter no_grad context"]
    NoGradContext --> ComputeMetrics["Compute batch metrics"]
    ComputeMetrics --> CollectMetrics["Collect metrics"]
    CollectMetrics --> A
    
    A -- "End of dataset" --> AggregateMetrics["Compute mean metrics"]
    AggregateMetrics --> LogMetrics["Log metrics"]
    LogMetrics --> CleanupMemory["Free memory"]
    CleanupMemory --> FormatResults["Format and return results"]
    FormatResults --> End["End evaluation"]
```

Sources: [train/trainers.py:189-237]()

## Model Saving

The `save` method handles saving the trained model and training state:

```mermaid
flowchart TD
    Start["save()"] --> CheckOutputDir{"Output dir provided?"}
    CheckOutputDir -- No --> CreateDefaultDir["Create default directory"]
    CheckOutputDir -- Yes --> UseProvidedDir["Use provided directory"]
    
    CreateDefaultDir --> IsMainProcess{"Is main process?"}
    UseProvidedDir --> IsMainProcess
    
    IsMainProcess -- Yes --> SaveTokenizer["Save tokenizer"]
    SaveTokenizer --> SaveMetrics["Save metrics"]
    
    IsMainProcess -- No --> WaitForEveryone1["Wait for all processes"]
    SaveMetrics --> WaitForEveryone1
    
    WaitForEveryone1 --> SaveStateDict["Save optimizer and scheduler"]
    SaveStateDict --> WaitForEveryone2["Wait for all processes"]
    
    WaitForEveryone2 --> CheckPeft{"Using PEFT?"}
    CheckPeft -- Yes --> GetBaseModelState["Get base model state dict"]
    CheckPeft -- No --> GetRegularState["Get regular state dict"]
    
    GetBaseModelState --> SaveModel["Save model"]
    GetRegularState --> SaveModel
    
    SaveModel --> WaitForEveryone3["Wait for all processes"]
    WaitForEveryone3 --> End["End saving"]
```

Sources: [train/trainers.py:322-376]()

## Integration with Launch Script

The `launch.py` script serves as the entry point for training and initializes the `BasicTrainer` or one of its subclasses:

```mermaid
flowchart TB
    Start["main()"] --> LoadConfig["Load and validate configuration"]
    LoadConfig --> InitAccelerator["Initialize Accelerator"]
    InitAccelerator --> PrepareTokenizer["Prepare tokenizer"]
    PrepareTokenizer --> CreateDataLoaders["Create data loaders"]
    
    CreateDataLoaders --> GetTrainerClass["Get trainer class from config"]
    GetTrainerClass --> CheckUseReference{"Trainer uses reference model?"}
    
    CheckUseReference -- Yes --> LoadReferenceModel["Load reference model"]
    CheckUseReference -- No --> SkipReference["Skip reference model"]
    
    LoadReferenceModel --> LoadPolicyModel["Load policy model"]
    SkipReference --> LoadPolicyModel
    
    LoadPolicyModel --> CheckPeft{"Using PEFT?"}
    CheckPeft -- Yes --> ApplyPeft["Apply PEFT to model"]
    CheckPeft -- No --> SkipPeft["Skip PEFT"]
    
    ApplyPeft --> CreateOptimizer["Create optimizer and scheduler"]
    SkipPeft --> CreateOptimizer
    
    CreateOptimizer --> CheckRewardModel{"Using reward model?"}
    CheckRewardModel -- Yes --> LoadRewardModel["Load reward model"]
    CheckRewardModel -- No --> SkipRewardModel["Skip reward model"]
    
    LoadRewardModel --> InitTrainer["Initialize trainer"]
    SkipRewardModel --> InitTrainer
    
    InitTrainer --> RunTrain["Run trainer.train()"]
    RunTrain --> SaveFinal["Save final model"]
    SaveFinal --> CleanupAccelerator["Clean up accelerator"]
    CleanupAccelerator --> End["End training"]
```

Sources: [launch.py:42-310]()

## Memory Management

The `free_memory` method helps manage GPU memory during training:

```python
def free_memory(self):
    torch.cuda.empty_cache()
    self.accelerator.free_memory()
    gc.collect()
```

This method is called periodically during training to prevent out-of-memory errors, especially when working with large models.

Sources: [train/trainers.py:373-376]()

## Example Usage

The following example shows how `BasicTrainer` is instantiated in the launch script:

```python
# Dynamic loading of the trainer class
TrainerClass = getattr(trainers, config.loss.trainer)

# Initialize trainer with all required components
trainer = TrainerClass(
    tokenizer, 
    config, 
    train_iterator, 
    eval_iterator,
    accelerator, 
    optimizer,
    scheduler,
    policy, 
    reference_model=reference_model,
    num_skip_batches=num_skip_batches,
    reward_model=reward_model,
    reward_tokenizer=reward_tokenizer,
)

# Run training
trainer.train()

# Save final model
trainer.save(
    os.path.join(config.local_run_dir, 'FINAL'), 
    metrics={'counter': trainer.example_counter}
)
```

Sources: [launch.py:156-306]()

## Summary

The `BasicTrainer` serves as the foundation for the HALOs training framework. It provides:

1. Core functionality for training and evaluating language models
2. Support for distributed training via Accelerator
3. Common utilities like log probability calculation and sample generation
4. Abstract methods that specific trainers must implement for their loss functions
5. Standardized training loop with evaluation, checkpointing, and logging
6. Memory management utilities for working with large models

Specific training algorithms (DPO, KTO, PPO, etc.) subclass `BasicTrainer` and implement the abstract methods to define their specific behavior, allowing for a consistent interface while supporting a wide range of alignment techniques.

---

# Page: Paired Preference Trainers

# Paired Preference Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/loss/ipo.yaml](config/loss/ipo.yaml)
- [config/loss/ppo.yaml](config/loss/ppo.yaml)
- [config/loss/sft.yaml](config/loss/sft.yaml)
- [config/loss/simpo.yaml](config/loss/simpo.yaml)
- [config/loss/slic.yaml](config/loss/slic.yaml)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



## Overview

Paired Preference Trainers in HALOs are specialized trainers designed to work with paired preference data, where each training example consists of a prompt with corresponding chosen (preferred) and rejected (less preferred) responses. These trainers implement various algorithms for aligning language models using direct preference optimization techniques.

For trainers that work with unpaired preference data, see [Unpaired Preference Trainers](#3.3).

Sources: [train/trainers.py:480-567]()

## Trainer Hierarchy

The following diagram shows how Paired Preference Trainers fit into the overall trainer architecture:

```mermaid
classDiagram
    class BasicTrainer {
        +get_batch_logps()
        +loss() abstract
        +get_batch_metrics() abstract
        +train()
    }
    
    class PairedPreferenceTrainer {
        +use_reference_model = True
        +concatenated_inputs()
        +forward()
        +get_batch_metrics()
    }
    
    BasicTrainer <|-- PairedPreferenceTrainer
    PairedPreferenceTrainer <|-- DPOTrainer
    PairedPreferenceTrainer <|-- CDPOTrainer
    PairedPreferenceTrainer <|-- IPOTrainer
    PairedPreferenceTrainer <|-- SimPOTrainer
    PairedPreferenceTrainer <|-- SLiCTrainer
    
    DPOTrainer : +loss()
    CDPOTrainer : +loss()
    IPOTrainer : +loss()
    SimPOTrainer : +loss()
    SLiCTrainer : +loss()
    SLiCTrainer : +use_reference_model = False
```

Sources: [train/trainers.py:480-567](), [train/trainers.py:570-686]()

## Core Functionality

The `PairedPreferenceTrainer` class provides core functionality for working with paired preference data:

```mermaid
flowchart TD
    A["Input Batch"] --> B["concatenated_inputs()"]
    B --> C["forward()"]
    C --> D["policy_chosen_logps\npolicy_rejected_logps"]
    
    E["Reference Model"] --> F["forward()"]
    F --> G["reference_chosen_logps\nreference_rejected_logps"]
    
    D --> H["loss()"]
    G --> H
    H --> I["losses, rewards"]
    
    I --> J["get_batch_metrics()"]
    J --> K["loss value, metrics dict"]
```

Sources: [train/trainers.py:484-567]()

### Key Methods

1. **concatenated_inputs()**
   - Concatenates chosen and rejected inputs into a single tensor
   - First half contains chosen outputs, second half contains rejected outputs
   - Allows for efficient batch processing through the model

2. **forward()**
   - Runs the model (policy or reference) on the concatenated inputs
   - Returns log probabilities for both chosen and rejected sequences

3. **get_batch_metrics()**
   - Computes loss and metrics for a batch of inputs
   - Gathers results across all processes when using distributed training

Sources: [train/trainers.py:484-567]()

## Trainer Implementations

HALOs implements several paired preference trainers, each with its own loss function:

### DPO (Direct Preference Optimization)

DPO implements the loss function:

```
loss = -log_sigmoid(β * (policy_chosen_logps - reference_chosen_logps) - β * (policy_rejected_logps - reference_rejected_logps))
```

Where β is a temperature parameter controlling the strength of the optimization.

Sources: [train/trainers.py:570-586](), [config/loss/dpo.yaml]()

### CDPO (Conservative DPO)

CDPO extends DPO by adding a conservative term that occasionally swaps chosen and rejected examples:

```
forward_loss = -log_sigmoid(chosen_rewards - rejected_rewards)
reverse_loss = -log_sigmoid(rejected_rewards - chosen_rewards)
loss = (1 - ε) * forward_loss + ε * reverse_loss
```

Where ε is a small probability (epsilon) that controls the conservative regularization.

Sources: [train/trainers.py:588-605]()

### IPO (Interventional Preference Optimization)

IPO implements a different loss function that normalizes log probabilities by sequence length:

```
loss = (chosen_rewards - rejected_rewards - (1/(2*τ)))²
```

Where τ is a temperature parameter.

Sources: [train/trainers.py:608-637](), [config/loss/ipo.yaml]()

### SimPO (Simple Preference Optimization)

SimPO uses a simpler loss function that doesn't explicitly use the reference model in the final loss calculation:

```
loss = -log_sigmoid(β * (chosen_rewards - rejected_rewards - γ))
```

Where β is a temperature parameter and γ is a margin hyperparameter.

Sources: [train/trainers.py:640-660](), [config/loss/simpo.yaml]()

### SLiC (Sequence Likelihood Calibration)

SLiC is unique in that it doesn't require a reference model (`use_reference_model = False`). It uses a calibration loss combined with a standard cross-entropy loss:

```
cal_loss = max(0, β - policy_chosen_logps + policy_rejected_logps)
reg_loss = -policy_chosen_logps
loss = cal_loss + λ * reg_loss
```

Where β is a margin and λ controls the strength of the regularization.

Sources: [train/trainers.py:663-686](), [config/loss/slic.yaml]()

## Training Data Flow

The following diagram illustrates how data flows through the Paired Preference Trainer system:

```mermaid
flowchart TD
    subgraph "Data Loading"
        A["PairedPreferenceDataLoader"] --> B["Batch of Paired Examples"]
        B --> C1["Chosen Input IDs + Labels"]
        B --> C2["Rejected Input IDs + Labels"]
    end
    
    subgraph "Concatenation"
        C1 --> D["concatenated_inputs()"]
        C2 --> D
        D --> E["Concatenated Batch"]
    end
    
    subgraph "Forward Pass"
        E --> F1["Policy Model forward()"]
        E --> F2["Reference Model forward()"]
        F1 --> G1["Policy Logits"]
        F2 --> G2["Reference Logits"]
        G1 --> H1["get_batch_logps()"]
        G2 --> H2["get_batch_logps()"]
        H1 --> I1["Policy Log Probs"]
        H2 --> I2["Reference Log Probs"]
    end
    
    subgraph "Loss Calculation"
        I1 --> J["loss()"]
        I2 --> J
        J --> K["Losses"]
        J --> L1["Chosen Rewards"]
        J --> L2["Rejected Rewards"]
    end
    
    subgraph "Metrics & Optimization"
        K --> M["get_batch_metrics()"]
        L1 --> M
        L2 --> M
        M --> N["Loss Value"]
        M --> O["Metrics Dict"]
        N --> P["backward()"]
        P --> Q["optimizer.step()"]
    end
```

Sources: [train/trainers.py:539-567]()

## Initialization and Configuration

Paired Preference Trainers are initialized through the `launch.py` script based on configurations specified in YAML files:

```mermaid
flowchart LR
    A["launch.py"] --> B["Load Config"]
    B --> C["Create DataLoader"]
    B --> D["Initialize Models"]
    B --> E["Create Trainer"]
    
    C --> F["PairedPreferenceDataLoader"]
    D --> G1["Policy Model"]
    D --> G2["Reference Model"]
    
    F --> E
    G1 --> E
    G2 --> E
    
    E --> H["Trainer.train()"]
    
    subgraph "Config Files"
        I1["config/loss/dpo.yaml"] --> B
        I2["config/loss/simpo.yaml"] --> B
        I3["config/loss/ipo.yaml"] --> B
        I4["config/loss/cdpo.yaml"] --> B
        I5["config/loss/slic.yaml"] --> B
    end
```

Sources: [launch.py:286-302](), [config/loss/simpo.yaml](), [config/loss/slic.yaml](), [config/loss/ipo.yaml]()

### Configuration Parameters

Each trainer is configured through its corresponding YAML file. Common parameters include:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `trainer` | Class name of the trainer | `SimPOTrainer` |
| `dataloader` | Class name of the data loader | `PairedPreferenceDataLoader` |
| `beta` | Temperature parameter (varies by trainer) | `10.0` |

Additional parameters specific to each trainer:

- **SimPO**: `gamma_beta_ratio` (margin size)
- **IPO**: `tau` (temperature parameter)
- **SLiC**: `lambda_coef` (KL penalty weight)
- **CDPO**: `epsilon` (conservative regularization factor)

Sources: [config/loss/simpo.yaml](), [config/loss/ipo.yaml](), [config/loss/slic.yaml]()

## Implementation Details

### Data Processing

The `PairedPreferenceTrainer` processes paired preference data by:

1. Receiving a batch containing both chosen and rejected examples
2. Concatenating them into a single tensor for efficient processing
3. Running the policy and reference models on the concatenated batch
4. Splitting the results back into chosen and rejected parts
5. Computing the loss and rewards based on the specific trainer's algorithm

Sources: [train/trainers.py:484-512](), [train/trainers.py:513-537]()

### Reward Calculation

Most paired preference trainers calculate rewards as the difference between policy and reference log probabilities:

```
chosen_rewards = policy_chosen_logps - reference_chosen_logps
rejected_rewards = policy_rejected_logps - reference_rejected_logps
```

This reflects the core principle of preference optimization: we want to increase the likelihood of chosen completions relative to the reference model, while decreasing the likelihood of rejected completions.

Sources: [train/trainers.py:570-586](), [train/trainers.py:608-637](), [train/trainers.py:640-660]()

### Metrics Collection

All paired preference trainers collect and report metrics including:

- Rewards for chosen and rejected sequences
- Accuracy (percentage of cases where chosen_reward > rejected_reward)
- Reward margins (chosen_reward - rejected_reward)
- Log probabilities for both chosen and rejected sequences
- Loss values

These metrics are gathered across all processes in distributed training and can be logged to wandb if enabled.

Sources: [train/trainers.py:539-567]()

## Usage Example

To train a model using a Paired Preference Trainer, you would typically:

1. Create a configuration file or select an existing one (e.g., `config/loss/simpo.yaml`)
2. Prepare your paired preference dataset (with prompts, chosen responses, and rejected responses)
3. Run the training script with appropriate parameters:

```
accelerate launch --config_file fsdp_config.yaml launch.py loss=simpo model=llama datasets=[ultrabin] exp_name=llama-simpo-example
```

Sources: [launch.py:9-21](), [train/trainers.py:480-567]()

## Comparison of Trainers

| Trainer | Reference Model Required | Key Characteristics | Typical Use Case |
|---------|--------------------------|---------------------|------------------|
| DPO     | Yes                      | Simple, effective preference optimization | General alignment |
| CDPO    | Yes                      | More conservative version of DPO | When stability is important |
| IPO     | Yes                      | Normalized by sequence length | When responses vary in length |
| SimPO   | Yes                      | Simpler loss function with margin | Simpler implementation, less computational overhead |
| SLiC    | No                       | Uses calibration loss | When reference model unavailable |

Sources: [train/trainers.py:570-686]()

## Conclusion

Paired Preference Trainers in HALOs provide a powerful framework for aligning language models using direct preference optimization techniques. By implementing various loss functions and training algorithms, they enable fine-grained control over the alignment process. Each trainer offers different trade-offs in terms of computational requirements, training stability, and alignment quality.

---

# Page: Unpaired Preference Trainers

# Unpaired Preference Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/loss/dpo.yaml](config/loss/dpo.yaml)
- [config/loss/kto-zero.yaml](config/loss/kto-zero.yaml)
- [config/loss/kto.yaml](config/loss/kto.yaml)
- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



Unpaired Preference Trainers are a family of training algorithms in the HALOs framework that align language models using unpaired preference data. Unlike [Paired Preference Trainers](#3.2) which require explicit pairs of chosen/rejected outputs for the same prompt, unpaired trainers work with independent examples labeled as either desirable or undesirable. This approach offers greater flexibility in dataset construction and can utilize a wider range of feedback data.

## Overview of Unpaired Preference Training

Unpaired preference training operates on a dataset where examples are individually labeled as either "chosen" (desirable) or "rejected" (undesirable). The key distinction from paired methods is that examples aren't organized into explicit preference pairs for the same prompt.

```mermaid
flowchart TD
    A["Input Data"] --> B["Unpaired Examples"]
    B --> C["Chosen Examples (positive)"]
    B --> D["Rejected Examples (negative)"]
    C --> E["UnpairedPreferenceTrainer"]
    D --> E
    E --> F["Policy Model Alignment"]
    
    subgraph "Unpaired Structure"
        B
        C
        D
    end
```

Sources: [train/trainers.py:412-478]()

## Trainer Hierarchy

The `UnpairedPreferenceTrainer` is a direct subclass of `BasicTrainer` and serves as the base class for specific unpaired preference optimization methods.

```mermaid
classDiagram
    class BasicTrainer {
        +__init__()
        +prepare_accelerator()
        +get_batch_logps()
        +get_batch_metrics()
        +loss()
        +eval()
        +train()
    }
    
    class UnpairedPreferenceTrainer {
        +use_reference_model: bool
        +forward()
        +get_batch_metrics()
    }
    
    class KTOTrainer {
        +loss()
        +forward()
    }
    
    class KTOZeroTrainer {
        +loss()
    }
    
    BasicTrainer <|-- UnpairedPreferenceTrainer
    UnpairedPreferenceTrainer <|-- KTOTrainer
    UnpairedPreferenceTrainer <|-- KTOZeroTrainer
```

Sources: [train/trainers.py:412-414](), [train/trainers.py:689-690]()

## UnpairedPreferenceTrainer Base Class

The `UnpairedPreferenceTrainer` class serves as the foundation for all unpaired preference trainers in HALOs. It defines the core functionality for processing unpaired preference data and computing losses.

### Key Characteristics

- Always uses a reference model (`use_reference_model = True`)
- Works with datasets where examples are individually labeled as "chosen" or "rejected"
- Processes batches containing mixed chosen and rejected examples
- Calculates separate rewards for chosen and rejected examples

### Core Methods

The class implements two primary methods that subclasses can build upon:

1. **`forward()`**: Runs a model on a batch of examples and separates the outputs into chosen and rejected log probabilities based on their status.

2. **`get_batch_metrics()`**: Computes losses and metrics for a batch, handling the case where a batch might contain only chosen or only rejected examples.

Sources: [train/trainers.py:412-478]()

## Implemented Trainers

### KTOTrainer (Kahneman-Tversky Optimization)

KTO is an unpaired preference optimization method inspired by prospect theory from behavioral economics. It uses separate approaches for handling desirable and undesirable examples.

```mermaid
flowchart TD
    A["Input Batch"] --> B["Extract Examples"]
    B --> C["Chosen Examples"]
    B --> D["Rejected Examples"]
    B --> E["KL Examples"]
    
    C --> F["Policy Model"]
    D --> F
    E --> F
    
    C --> G["Reference Model"]
    D --> G
    E --> G
    
    F --> H["Policy Log Probs"]
    G --> I["Reference Log Probs"]
    
    H --> J["Compute KL Divergence"]
    I --> J
    
    H --> K["Compute Rewards"]
    I --> K
    J --> K
    
    K --> L["Calculate Loss"]
    L --> M["Update Policy"]
```

#### KTO Loss Function

For desirable examples (y ~ p_desirable):
```
L(x, y) := 1 - sigmoid(beta * ([log p_policy(y|x) - log p_reference(y|x)] - KL(p_policy || p_reference)))
```

For undesirable examples (y ~ p_undesirable):
```
L(x, y) := 1 - sigmoid(beta * (KL(p_policy || p_reference) - [log p_policy(y|x) - log p_reference(y|x)]))
```

The KL term is estimated using unrelated outputs, allowing the method to work without requiring equal numbers of desirable and undesirable examples.

Sources: [train/trainers.py:689-743](), [config/loss/kto.yaml:1-17]()

### KTOZeroTrainer

KTOZeroTrainer is a variant of KTO that uses a zero reward reference point, making it conceptually similar to unlikelihood training. This trainer is primarily included for ablation studies and is not recommended for practical use.

Sources: [config/loss/kto-zero.yaml:1-9]()

## Comparison with Paired Methods

| Feature | Unpaired Preference Trainers | Paired Preference Trainers |
|---------|----------------------------|---------------------------|
| Data Structure | Individual examples labeled as chosen/rejected | Explicit (chosen, rejected) pairs for each prompt |
| Dataset Requirements | Can handle imbalanced datasets | Requires equal numbers of chosen/rejected examples |
| Key Example | KTO (Kahneman-Tversky Optimization) | DPO (Direct Preference Optimization) |
| Reference Model | Always required | Required for most implementations |
| Batch Processing | Separates examples by status | Concatenates chosen and rejected examples |

Sources: [train/trainers.py:412-478](), [train/trainers.py:480-567]()

## Data Flow in Unpaired Preference Training

The following diagram illustrates how data flows through the `UnpairedPreferenceTrainer`:

```mermaid
sequenceDiagram
    participant D as UnpairedPreferenceDataLoader
    participant T as UnpairedPreferenceTrainer
    participant P as Policy Model
    participant R as Reference Model
    
    D->>T: Batch with mixed chosen/rejected examples
    T->>T: Extract chosen and rejected indices
    T->>P: Forward pass for target examples
    P->>T: Return logits
    T->>T: Convert to log probabilities
    T->>T: Split into chosen and rejected logps
    
    alt Has Reference Model
        T->>R: Forward pass for target examples
        R->>T: Return logits
        T->>T: Convert to log probabilities
        T->>T: Split into chosen and rejected logps
    end
    
    T->>T: Calculate KL divergence (for KTO)
    T->>T: Compute loss based on chosen/rejected status
    T->>T: Calculate rewards and metrics
    T->>T: Return loss for optimization
```

Sources: [train/trainers.py:443-477]()

## Configuration and Usage

To use an unpaired preference trainer, you need to configure your training run with the appropriate loss configuration file. The HALOs framework provides configuration files for the implemented unpaired preference trainers.

### KTO Configuration Example

```yaml
# Temperature parameter (lower values mean less influence from reference model)
beta: 0.1

# Trainer class to use
trainer: KTOTrainer

# Data loader class
dataloader: UnpairedPreferenceDataLoader

# Weights for balancing datasets with uneven distributions
desirable_weight: 1.0
undesirable_weight: 1.0

# Method to estimate KL divergence
type: 'z2'
```

### Launch Command Example

```bash
accelerate launch --config_file fsdp_config.yaml launch.py loss=kto model=llama datasets=[ultrabin] exp_name=llama-kto-training
```

Sources: [config/loss/kto.yaml:1-17](), [launch.py:9-12]()

## Implementation Details

### Handling Imbalanced Datasets

Unpaired preference trainers can handle imbalanced datasets through:

1. Separate weights for desirable and undesirable examples (`desirable_weight` and `undesirable_weight`)
2. Smart batching that can process batches with only chosen or only rejected examples
3. Robust metrics calculation that properly handles empty tensors when gathering across devices

### KL Divergence Estimation

For KTO, calculating the KL divergence between policy and reference models is crucial. This is done by:

1. Using unrelated prompt-response pairs to estimate the expected log ratio
2. Supporting different estimation methods (controlled by the `type` parameter):
   - `'z1'`: Mean reward clamped to be non-negative
   - `'z2'`: Mean over rewards where responses are more probable under policy than reference

Sources: [train/trainers.py:693-743]()

## Common Issues and Troubleshooting

- **Imbalanced datasets**: If your dataset has significantly more chosen than rejected examples (or vice versa), adjust the `desirable_weight` and `undesirable_weight` parameters accordingly.
- **Loss stability**: KTO can be sensitive to the `beta` parameter. Lower values (0.05-0.1) are often more stable.
- **Performance monitoring**: Track the rewards margins between chosen and rejected examples to assess training progress.

Sources: [train/trainers.py:466-469]()

---

# Page: Reinforcement Learning Trainers

# Reinforcement Learning Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



This document describes the Reinforcement Learning (RL) trainers in the HALOs framework, specifically focusing on the PPO (Proximal Policy Optimization) implementation. Unlike other trainers that use direct preference optimization (see [Paired Preference Trainers](#3.2) and [Unpaired Preference Trainers](#3.3)), the RL trainers use policy gradient methods to optimize language models based on rewards.

## Overview of Reinforcement Learning in HALOs

Reinforcement Learning is a paradigm where models are trained through interaction with an environment, receiving rewards or penalties based on their actions. In the context of language models, the "actions" are generated text, and rewards come from an external reward model or from preference data.

```mermaid
flowchart TD
    A["BasicTrainer"] --> B["PPOTrainer"]
    
    subgraph "PPOTrainer Components"
        C["Policy Model with Value Head"]
        D["Reference Model"]
        E["Reward Model (Optional)"]
        F["Advantage Estimation"]
        G["PPO Loss Calculation"]
    end
    
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    
    C -->|"Generates Outputs"| H["Text Generation"]
    E -->|"Evaluates Quality"| H
    H -->|"Rewards"| F
    F -->|"Advantages"| G
    G -->|"Updates"| C
```

Sources: [train/trainers.py:869-872]()

## Architecture of PPOTrainer

The `PPOTrainer` extends the `BasicTrainer` class but includes significant modifications to support reinforcement learning. The key difference is the use of a value head alongside the policy model.

### Model Structure

Unlike other trainers, PPOTrainer uses `AutoModelForCausalLMWithValueHead`, which adds an additional value network to the base language model. This value head predicts the expected future reward for each token position.

```mermaid
classDiagram
    class BasicTrainer {
        +policy
        +reference_model
        +tokenizer
        +train()
        +eval()
    }
    
    class PPOTrainer {
        +policy_hf_model_class = AutoModelForCausalLMWithValueHead
        +use_reference_model = True
        +prepare_accelerator()
        +forward()
        +get_reward_scores()
        +compute_advantages()
        +loss()
        +train()
    }
    
    class AutoModelForCausalLMWithValueHead {
        +pretrained_model
        +v_head
        +forward()
    }
    
    BasicTrainer <|-- PPOTrainer
    PPOTrainer *-- AutoModelForCausalLMWithValueHead : uses
```

Sources: [train/trainers.py:869-885]()

### Components and Data Flow

The PPOTrainer involves several specialized components:

1. **Policy Model with Value Head**: Generates text and estimates value functions
2. **Reference Model**: Used as a behavioral baseline to prevent large policy deviations
3. **Reward Model**: Optional external model that evaluates text quality
4. **Advantage Estimation**: Computes advantages to guide policy updates
5. **PPO Loss**: Combines policy and value losses with KL penalty

Sources: [train/trainers.py:869-885](), [train/trainers.py:952-996]()

## Key Methods in PPOTrainer

### Forward Method

The `forward` method in PPOTrainer processes inputs through either the policy or reference model, returning log probabilities, logits, and value predictions.

Sources: [train/trainers.py:886-918]()

### Reward Scoring

The `get_reward_scores` method determines rewards for generated sequences, either using:
- An external reward model that predicts scores for text
- Binary labels based on chosen/rejected status

```mermaid
flowchart TD
    A["get_reward_scores()"]
    
    B{"Reward Model\nAvailable?"}
    
    C["Get sequences from batch"]
    D["Encode with reward tokenizer"]
    E["Run through reward model"]
    F["Extract positive class logits"]
    
    G["Use binary labels\n(1 for chosen, -1 for rejected)"]
    
    A --> B
    
    B -->|"Yes"| C
    C --> D
    D --> E
    E --> F
    
    B -->|"No"| G
    
    F --> H["Return reward scores"]
    G --> H
```

Sources: [train/trainers.py:920-951]()

### Advantage Computation

The `compute_advantages` method calculates advantages and returns for each token position using Generalized Advantage Estimation (GAE):

Sources: [train/trainers.py:952-996]()

### Loss Calculation

The PPO loss consists of three components:
1. **Policy Loss**: Clipped policy gradient loss
2. **Value Loss**: Mean squared error between predicted values and returns
3. **KL Penalty**: Penalty for diverging too far from the reference policy

Sources: [train/trainers.py:998-1032]()

## Training Process

The PPO training process differs from other trainers in the HALOs framework:

```mermaid
sequenceDiagram
    participant P as Policy Model
    participant R as Reference Model
    participant RM as Reward Model
    participant T as PPOTrainer
    
    T->>P: Initialize with value head
    T->>R: Initialize
    T->>RM: Initialize (if provided)
    
    loop For each batch
        T->>T: get_global_batch_dict()
        T->>R: Get reference log probabilities
        T->>P: Get initial values
        T->>RM: Get reward scores
        T->>T: Compute advantages and returns
        
        loop For ppo_epochs
            T->>P: Forward pass
            T->>T: Calculate PPO loss
            T->>P: Update policy
        end
    end
```

Sources: [train/trainers.py:1123-1202]()

### Batch Processing

The training process first prepares global batch data with the `get_global_batch_dict` method, which:
1. Gets log probabilities from the reference model
2. Gets initial value estimates from the policy
3. Computes rewards, advantages, and returns

Sources: [train/trainers.py:1034-1074]()

### PPO Update Loop

For each batch, the trainer performs multiple PPO epochs (`ppo_epochs` parameter), where:
1. The policy model makes forward passes
2. PPO loss is calculated with clipping
3. The policy is updated via gradient descent

Sources: [train/trainers.py:1162-1175]()

## Configuration and Usage

To use the PPO trainer, you need to specify it in your configuration file, typically under `config/loss/ppo.yaml`.

### Essential Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `loss.trainer` | Set to `"PPOTrainer"` | - |
| `loss.gamma` | Discount factor for future rewards | 0.99 |
| `loss.lam` | GAE lambda parameter | 0.95 |
| `loss.cliprange` | PPO clipping range | 0.2 |
| `loss.critic_coef` | Weight for value loss | 0.5 |
| `loss.KL_coef` | Weight for KL penalty | 0.0 |
| `loss.ppo_epochs` | Update epochs per batch | 4 |
| `model.reward_model.path` | Path to reward model (optional) | - |

Sources: [train/trainers.py:998-1032](), [launch.py:270-284]()

### Using a Reward Model

The PPOTrainer can use an external reward model to evaluate the quality of generated text:

```mermaid
flowchart TD
    A["launch.py"]
    B["PPOTrainer"]
    C["Policy Model\nwith Value Head"]
    D["Reference Model"]
    E["Reward Model"]
    
    A -->|"Initialize"| B
    A -->|"Load"| C
    A -->|"Load"| D
    A -->|"Load if specified"| E
    
    B --> C
    B --> D
    B --> E
    
    C -->|"Generate text"| F["Text Generation"]
    F -->|"Evaluate"| E
    E -->|"Provide rewards"| B
    B -->|"Update"| C
```

Sources: [launch.py:270-284](), [train/trainers.py:920-951]()

## Differences from Other Trainers

The PPOTrainer has several unique aspects compared to other trainers in the HALOs framework:

1. **Value Head**: Uses a model with an additional value prediction network
2. **Reward Integration**: Can use explicit reward models or binary preference data
3. **Multiple Updates**: Performs multiple policy updates per batch
4. **Advantage Calculation**: Uses GAE to estimate advantages for each token
5. **Specialized Save Method**: Modified to handle the value head component

Sources: [train/trainers.py:1242-1296]()

## Implementation Details

### Model Initialization

When using PPOTrainer, the policy model is initialized as an `AutoModelForCausalLMWithValueHead`, which wraps a base language model with an additional value prediction head:

Sources: [launch.py:197-207]()

### PEFT Integration

The PPOTrainer supports parameter-efficient fine-tuning (PEFT) through LoRA, with special handling for the value head:

Sources: [launch.py:214-242]()

### Memory Management

Like other trainers, PPOTrainer includes memory management features to handle large models efficiently:

Sources: [train/trainers.py:1237-1240]()

## Conclusion

The Reinforcement Learning trainers in HALOs, particularly the PPOTrainer, provide a powerful approach to aligning language models using policy gradient methods. By incorporating value prediction and reward modeling, they enable optimization based on arbitrary reward signals, whether from preference data or external reward models.

---

# Page: Supervised Fine-Tuning

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [launch.py](launch.py)
- [train/trainers.py](train/trainers.py)

</details>



## Introduction

Supervised Fine-Tuning (SFT) is the most straightforward alignment method in the HALOs framework, serving as a foundation for more complex preference optimization approaches. SFT focuses on standard supervised learning where a model is trained to predict the next token given a context, using demonstrations of desired behavior.

This page documents the implementation and usage of the SFT training mechanism in HALOs. For information about preference-based training approaches that build upon SFT, see [Paired Preference Trainers](#3.2) and [Unpaired Preference Trainers](#3.3).

Sources: [train/trainers.py:379-409](train/trainers.py:379-409)

## SFT in the Training Hierarchy

SFTTrainer is one of the simplest trainers in the HALOs framework, implementing standard supervised learning without requiring paired examples or preference information.

```mermaid
classDiagram
    BasicTrainer <|-- SFTTrainer
    BasicTrainer <|-- PairedPreferenceTrainer
    BasicTrainer <|-- UnpairedPreferenceTrainer
    BasicTrainer <|-- PPOTrainer
    
    class BasicTrainer {
        +__init__()
        +prepare_accelerator()
        +get_batch_logps()
        +loss() [abstract]
        +get_batch_metrics() [abstract]
        +train()
        +eval()
        +save()
    }
    
    class SFTTrainer {
        +use_reference_model = false
        +get_batch_metrics()
    }
    
    class PairedPreferenceTrainer {
        +use_reference_model = true
        +forward()
        +get_batch_metrics()
    }
    
    class UnpairedPreferenceTrainer {
        +use_reference_model = true
        +forward()
        +get_batch_metrics()
    }
    
    class PPOTrainer {
        +use_reference_model = true
        +forward()
        +compute_advantages()
        +get_batch_metrics()
    }
```

Sources: [train/trainers.py:58-377](train/trainers.py:58-377), [train/trainers.py:379-409](train/trainers.py:379-409)

## SFTTrainer Implementation

The `SFTTrainer` class is a straightforward implementation that inherits from `BasicTrainer` and overrides the `get_batch_metrics` method.

Key features:

1. **No Reference Model Required**: Unlike other alignment methods, SFT doesn't require a reference model (`use_reference_model = False`).

2. **Simple Loss Function**: The loss is the negative log probability of the target tokens.

3. **Batch Processing**: Processes batched inputs through the policy model to get logits, then calculates losses directly.

```mermaid
flowchart TD
    A["Input Batch"] --> B["Policy Model"]
    B --> C["Calculate Logits"]
    C --> D["Compute Log Probabilities\n(get_batch_logps)"]
    D --> E["Calculate Loss\n(-log_probs)"]
    E --> F["Gather Metrics"]
    F --> G["Return Loss & Metrics"]
    
    subgraph "SFTTrainer.get_batch_metrics()"
        B
        C
        D
        E
        F
        G
    end
```

Sources: [train/trainers.py:382-409](train/trainers.py:382-409)

## Training Data Flow

The SFT training process follows this data flow:

```mermaid
flowchart TD
    A["Dataset Files"] --> B["SFTDataLoader"]
    B --> C["target_combined_input_ids\ntarget_combined_attention_mask\ntarget_labels"]
    C --> D["SFTTrainer.get_batch_metrics()"]
    D --> E["Policy Model Forward Pass"]
    E --> F["Loss Calculation"]
    F --> G["Backward Pass & Optimization"]
    G --> H["Trained Model"]
```

Sources: [train/trainers.py:382-409](train/trainers.py:382-409), [launch.py:126-154](launch.py:126-154)

## SFTTrainer Code Structure

The core method of `SFTTrainer` is `get_batch_metrics` which:

1. Processes input through the policy model
2. Calculates log probabilities using `get_batch_logps`
3. Computes the loss as the negative log probability
4. Gathers metrics across processes (using accelerator)

```python
# Simplified structure of SFTTrainer.get_batch_metrics
def get_batch_metrics(self, batch, mode='train'):
    # Forward pass through policy model
    policy_chosen_logits = self.policy(
        batch['target_combined_input_ids'], 
        attention_mask=batch['target_combined_attention_mask'],
    ).logits
    
    # Calculate log probabilities
    policy_chosen_logps = self.get_batch_logps(policy_chosen_logits, batch['target_labels'])
    
    # Loss is negative log probability
    losses = -policy_chosen_logps
    
    # Gather metrics
    metrics = {
        f'logps_{mode}/chosen': gathered_logps,
        f'loss/{mode}': gathered_losses
    }
    
    return losses.sum(), metrics
```

Sources: [train/trainers.py:382-409](train/trainers.py:382-409)

## Data Format Requirements

SFTTrainer expects the following keys in each batch:

| Key | Description |
|-----|-------------|
| `target_combined_input_ids` | Input token IDs for model (prompt + completion) |
| `target_combined_attention_mask` | Attention mask for inputs |
| `target_labels` | Target labels for computing loss (-100 for tokens not to be predicted) |

The data loader responsible for preparing these batches is specified in the configuration and is typically an instance of `SFTDataLoader`. For more information about data loaders, see [DataLoader Classes](#4.1).

Sources: [train/trainers.py:382-409](train/trainers.py:382-409), [launch.py:126-154](launch.py:126-154)

## Using SFTTrainer in HALOs

To use SFTTrainer in HALOs, you need to configure the loss file to specify this trainer. Here's how the system connects components:

```mermaid
flowchart TD
    A["launch.py"] --> B["Load config"]
    B --> C["Specify SFTTrainer\n(config.loss.trainer)"]
    B --> D["Specify SFTDataLoader\n(config.loss.dataloader)"]
    C --> E["TrainerClass = trainers.SFTTrainer"]
    D --> F["data_loader_class = dataloader.SFTDataLoader"]
    E --> G["Initialize trainer with models,\noptimizer, iterators"]
    F --> H["Create data iterators"]
    G --> I["trainer.train()"]
    I --> J["Output: Trained model"]
```

Sources: [launch.py:42-307](launch.py:42-307), [launch.py:126-154](launch.py:126-154), [launch.py:156-306](launch.py:156-306)

## Advantages and Limitations

### Advantages
- Simplest alignment method to implement and understand
- Doesn't require reference models
- Resource-efficient training
- Straightforward loss function
- Good baseline performance

### Limitations
- Can't directly optimize for preferences between responses
- May suffer from exposure bias (distribution shift)
- Can learn to mimic undesirable patterns present in training data
- No explicit optimization for helpfulness, harmlessness, or other objectives

## Comparison with Other Trainers

| Trainer Type | Reference Model | Loss Calculation | Use Case |
|--------------|-----------------|-----------------|----------|
| SFTTrainer | Not required | Direct log probability | Basic supervised learning |
| PairedPreferenceTrainer | Required | Preferences between chosen/rejected responses | DPO, SimPO, IPO, CDPO, SLiC |
| UnpairedPreferenceTrainer | Required | Independent preference scoring | KTO, KTOZero |
| PPOTrainer | Required | Policy gradient with rewards | RL-based alignment |

Sources: [train/trainers.py:58-1296](train/trainers.py:58-1296)

## Conclusion

`SFTTrainer` provides the foundation for language model alignment in HALOs through standard supervised learning. It implements a straightforward training loop that optimizes the model to predict target tokens given input context. While simpler than preference-based trainers, it forms the building block upon which more sophisticated alignment methods are constructed.

For more complex alignment approaches, refer to [Paired Preference Trainers](#3.2), [Unpaired Preference Trainers](#3.3), and [Reinforcement Learning Trainers](#3.4).

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/dataloader.py](train/dataloader.py)

</details>



This page provides an overview of the data management system in the HALOs framework, explaining how data is structured, loaded, and processed for model training. It covers the core data structures, supported datasets, and the various data loader implementations available for different training paradigms.

## Core Data Structures

The HALOs framework uses two primary data structures for managing training data: `Example` and `Dataset`. These structures are designed to handle various types of data, including preference pairs, supervised learning examples, and feedback data.

### Example Class

The `Example` class represents a single example in a dataset, containing a prompt, one or more generations, and metadata about how these generations relate to each other.

```mermaid
classDiagram
    class Example {
        +prompt: List[Dict]
        +generations: List[List[Dict]]
        +sft_index: int
        +scores: List[float]
        +pairs: List[Tuple[int, int]]
        +desirable: List[bool]
        +truncation_mode: str
        +dataset_name: str
        +original_prompt: str
        +num_generations()
        +remove_extra_spaces()
    }
```

Key fields:
- `prompt`: List of conversation turns (each with "role" and "content")
- `generations`: List of generated responses
- `sft_index`: Index of the generation for supervised fine-tuning
- `scores`: Numerical scores for each generation
- `pairs`: Preference pairs as tuples (preferred_idx, less_preferred_idx)
- `desirable`: Boolean flags indicating whether generations are desirable
- `truncation_mode`: How to truncate if maximum token length is exceeded

### Dataset Class

The `Dataset` class serves as a container for multiple `Example` instances, indexed by prompt.

```mermaid
classDiagram
    class Dataset {
        +name: str
        +data: Dict[str, Example]
        +__setitem__(key, value)
        +__getitem__(key)
        +__len__()
        +__iter__()
    }
```

Sources: [train/dataloader.py:37-97]()

## Data Flow

The following diagram illustrates how data flows through the HALOs system, from dataset loading to model training:

```mermaid
flowchart TD
    A["Dataset Sources
    (HF, JSON, etc)"] --> B["Dataset Loaders
    (get_shp, get_hh, etc)"]
    B --> C["Dataset Objects
    (collections of Examples)"]
    C --> D["DataLoader Classes"]
    D --> E["Batched Data"]
    E --> F["Training Pipeline"]

    subgraph "Data Processing"
        B
        C
        D
        E
    end
```

Sources: [train/dataloader.py:99-531]()

## Supported Datasets

HALOs supports several standard preference and instruction datasets out of the box.

### Standard Preference Datasets

| Dataset | Loader Function | Description |
|---------|----------------|-------------|
| Stanford Human Preferences (SHP) | `get_shp` | Human preferences with score ratios |
| Anthropic HH | `get_hh` | Helpful and harmless preference pairs |
| Open Assistant (OASST) | `get_oasst` | Ranked responses converted to paired preferences |
| UltraFeedback (Binarized) | `get_ultrabin` | Chosen/rejected pairs from UltraFeedback |
| UltraFeedback ARM | `get_ultrafeedback_armorm` | ARM-optimized version of UltraFeedback |

### Custom Data Formats

HALOs also supports loading custom data from:

- Samples generated by the framework via `get_sampled_data`
- Human feedback collected via `get_feedback`
- Standard instruction datasets like UltraChat via `get_ultrachat`

### Data Format

Data is stored in a consistent format throughout the pipeline, with conversations represented as lists of dictionaries with "role" and "content" fields, following chat template conventions.

```mermaid
flowchart LR
    A["Raw Dataset"] --> B["Parsed Data"]
    B --> C["Example Objects"]
    C --> D["Tokenized Batches"]
    
    subgraph "Example Format"
        C1["prompt: [{'role': 'user', 'content': '...'}]"]
        C2["generations: [[{'role': 'assistant', 'content': '...'}], ...]"]
        C3["pairs: [(0, 1), ...]"]
    end
    
    C --> C1
    C --> C2
    C --> C3
```

Sources: [train/dataloader.py:99-531]()

## DataLoader Architecture

The HALOs framework implements a hierarchical structure of DataLoader classes to support different training paradigms.

```mermaid
classDiagram
    DataLoader <|-- SFTDataLoader
    DataLoader <|-- ConditionalSFTDataLoader
    DataLoader <|-- UnpairedPreferenceDataLoader
    DataLoader <|-- PairedPreferenceDataLoader
    UnpairedPreferenceDataLoader <|-- ScoreDataLoader
    UnpairedPreferenceDataLoader <|-- HalfPrefDataLoader
    
    class DataLoader {
        +tokenizer
        +process_index
        +num_processes
        +split
        +collate()
        +tokenize_batch_element()
        +__iter__()
        +get_num_training_steps()
    }
    
    class SFTDataLoader {
        +__iter__()
        +get_num_training_steps()
    }
    
    class PairedPreferenceDataLoader {
        +__iter__()
        +get_num_training_steps()
    }
    
    class UnpairedPreferenceDataLoader {
        +get_flat_data()
        +__iter__()
        +get_num_training_steps()
    }
```

### Base DataLoader

The `DataLoader` base class provides common functionality:
- Loading datasets based on specified names
- Tokenization and preparation of examples
- Batching and collation of data
- Distributed processing support

Key methods:
- `collate()`: Handles padding and batching of examples
- `tokenize_batch_element()`: Converts text to tokenized form
- `__iter__()`: Abstract method for iterating through data

### Specialized DataLoaders

#### SFTDataLoader

For standard supervised fine-tuning. Each example has a single target output for training.

#### ConditionalSFTDataLoader

For token-conditioned supervised fine-tuning using control tokens (e.g., `<|good|>` or `<|bad|>`) to indicate output quality.

#### PairedPreferenceDataLoader

For methods requiring paired preferences (DPO, SimPO, etc.). Creates batches where each example has both chosen and rejected responses.

#### UnpairedPreferenceDataLoader

For methods that don't require explicit pairs (KTO, etc.). Handles unpaired examples and can extract unpaired data from paired datasets.

#### Specialized Variants

- `ScoreDataLoader`: Uses score information to select examples
- `HalfPrefDataLoader`: Optimized for training by using only one preference pair per input

Sources: [train/dataloader.py:532-1180]()

## Data Processing Workflow

### Loading and Preprocessing

```mermaid
sequenceDiagram
    participant User as "User"
    participant Launch as "launch.py"
    participant Loader as "DataLoader"
    participant Dataset as "Dataset Functions"
    participant HF as "Hugging Face/External"
    participant Tokenizer as "Tokenizer"
    
    User->>Launch: Specify datasets
    Launch->>Loader: Initialize with dataset_names
    Loader->>Dataset: Call get_dataset functions
    Dataset->>HF: Load raw data
    HF->>Dataset: Return data
    Dataset->>Dataset: Process into Example objects
    Dataset->>Loader: Return Dataset
    Loader->>Tokenizer: Process examples
    Tokenizer->>Loader: Return tokenized data
    Loader->>Launch: Yield batches during training
```

### Tokenization Process

The tokenization process in HALOs:

1. Formats the conversation using the chat template
2. Tokenizes the prompt and generation separately
3. Creates attention masks and labels
4. Handles truncation based on maximum length constraints
5. Combines the prompt and generation for training

### Batching Strategy

Batching involves:
1. Collecting examples based on the dataloader type
2. Shuffling data to ensure diverse batches
3. Distributing examples across processes for parallel training
4. Padding sequences to consistent lengths
5. Creating tensors for model inputs

Sources: [train/dataloader.py:596-726]()

## Practical Usage

### Dataset Selection

To use specific datasets for training, specify their names in the configuration:

```yaml
dataloader:
  dataset_names:
    - "shp"
    - "hh"
    - "oasst"
  split: "train"
```

### Custom Data

For custom data, provide a path to a JSON file:

```yaml
dataloader:
  dataset_names:
    - "/path/to/feedback_data.json"
  split: "train"
```

### DataLoader Selection

The appropriate DataLoader class is selected based on the training method:

- SFT training uses `SFTDataLoader`
- DPO and similar methods use `PairedPreferenceDataLoader`
- KTO uses `UnpairedPreferenceDataLoader`

For more detailed information on specific data loaders, see [DataLoader Classes](#4.1).

Sources: [train/dataloader.py:532-1180]()

---

# Page: DataLoader Classes

# DataLoader Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/dataloader.py](train/dataloader.py)

</details>



This page details the different DataLoader classes in the HALOs framework that facilitate loading, processing, and batching data for various alignment training methods. These classes are designed to handle different types of data structures based on the training algorithm being used (SFT, DPO, KTO, etc.). For information about the supported datasets, see [Supported Datasets](#4.2).

## Core Data Structures

Before diving into the DataLoader classes, it's important to understand the two fundamental data structures they work with:

### Example Class

The `Example` class represents a single training instance, containing all necessary information for various training paradigms:

```mermaid
classDiagram
    class Example {
        +prompt: List[Dict]
        +generations: List[List[Dict]]
        +sft_index: int
        +scores: List[float]
        +pairs: List[Tuple[int, int]]
        +desirable: List[bool]
        +truncation_mode: str
        +dataset_name: str
        +original_prompt: str
        +num_generations()
        +remove_extra_spaces()
    }
```

Key fields:
- `prompt`: List of conversation turns, each with "role" and "content" keys
- `generations`: List of response sequences
- `sft_index`: Index of the generation to use for SFT training
- `pairs`: For preference data, tuples of (preferred_idx, rejected_idx)
- `desirable`: For binary feedback data, boolean flags indicating desirable generations
- `truncation_mode`: How to truncate sequences that exceed max length

Sources: [train/dataloader.py:37-70]()

### Dataset Class

The `Dataset` class acts as a collection of `Example` instances, indexed by prompt:

```mermaid
classDiagram
    class Dataset {
        +name: str
        +data: DefaultDict[str, Example]
        +__setitem__(key, value)
        +__getitem__(key)
        +__len__()
        +__iter__()
    }
```

Various functions like `get_shp()`, `get_hh()`, `get_oasst()`, etc. load specific datasets and convert them into `Dataset` objects.

Sources: [train/dataloader.py:72-97]()

## DataLoader Hierarchy

The HALOs framework implements several DataLoader classes for different training scenarios:

```mermaid
classDiagram
    DataLoader <|-- SFTDataLoader
    DataLoader <|-- ConditionalSFTDataLoader
    DataLoader <|-- UnpairedPreferenceDataLoader
    DataLoader <|-- PairedPreferenceDataLoader
    UnpairedPreferenceDataLoader <|-- ScoreDataLoader
    UnpairedPreferenceDataLoader <|-- HalfPrefDataLoader
    
    class DataLoader{
        +tokenizer
        +process_index
        +num_processes
        +split
        +microbatch_size
        +max_length
        +max_prompt_length
        +collate()
        +tokenize_batch_element()
        +__iter__()
        +get_num_training_steps()
    }
    
    class SFTDataLoader{
        +__iter__()
        +get_num_training_steps()
    }
    
    class ConditionalSFTDataLoader{
        +control_tokens
        +get_flat_data()
        +__iter__()
        +get_num_training_steps()
    }
    
    class PairedPreferenceDataLoader{
        +__iter__()
        +get_num_training_steps()
    }
    
    class UnpairedPreferenceDataLoader{
        +get_flat_data()
        +__iter__()
        +get_num_training_steps()
    }
```

Sources: [train/dataloader.py:532-1180]()

## Base DataLoader Class

The `DataLoader` class serves as the foundation for all specialized dataloaders:

```mermaid
flowchart TD
    A["Dataset Loading functions<br>(get_shp, get_hh, etc)"] --> B["Dataset Objects"]
    B --> C["DataLoader.__init__()"]
    C --> D["self.full_data (Dictionary of Examples)"]
    D --> E["__iter__() (Implemented by subclasses)"]
    E --> F["tokenize_batch_element()"]
    F --> G["collate()"]
    G --> H["Batched Data for Training"]
```

Key responsibilities of the base class:
- Loading and managing datasets
- Tokenization via `tokenize_batch_element()`
- Batch creation and padding via `collate()`
- Distributing data across multiple processes
- Tracking epoch/example counts

The base `DataLoader` defines abstract methods that subclasses must implement:
- `__iter__()`: Yields batches of data
- `get_num_training_steps()`: Returns expected number of training steps

Sources: [train/dataloader.py:532-733]()

## Supervised Fine-Tuning Loaders

### SFTDataLoader

The `SFTDataLoader` is designed for standard supervised fine-tuning:

```mermaid
flowchart LR
    A["Input: prompt"] --> B["Example with sft_index"]
    B --> C["Model Input: prompt"]
    B --> D["Target: generation[sft_index]"]
    C --> E["SFT Loss"]
    D --> E
```

This loader processes examples where a single "correct" output is selected via the `sft_index` field. It batches these prompt-response pairs for standard language modeling training.

Sources: [train/dataloader.py:737-814]()

### ConditionalSFTDataLoader

The `ConditionalSFTDataLoader` implements token-conditioned SFT, based on Korbak et al.'s (2023) "Pretraining Models with Human Feedback":

```mermaid
flowchart LR
    A["Input: prompt"] --> B["Example with pairs (i,j)"]
    B --> C["Chosen: generations[i]"]
    B --> D["Rejected: generations[j]"]
    C --> E["Control token: <|good|> + generations[i]"]
    D --> F["Control token: <|bad|> + generations[j]"]
    E --> G["SFT Loss"]
    F --> G
```

This approach prepends control tokens (`<|good|>` or `<|bad|>`) to outputs, allowing the model to learn the difference between desirable and undesirable completions through supervised learning.

Sources: [train/dataloader.py:816-922]()

## Preference-Based Loaders

### PairedPreferenceDataLoader

The `PairedPreferenceDataLoader` is designed for algorithms that require explicit preference pairs (like DPO, SimPO, etc.):

```mermaid
flowchart TD
    A["Example with pairs (i,j)"] --> B["Chosen: generations[i]"]
    A --> C["Rejected: generations[j]"]
    B --> D["tokenize_batch_element with prefix='chosen'"]
    C --> E["tokenize_batch_element with prefix='rejected'"]
    D --> F["Combined batch element"]
    E --> F
    F --> G["collate()"]
    G --> H["Batched paired data for preference optimization"]
```

This loader processes paired examples where `i` is the index of the preferred response and `j` is the index of the rejected response. Each batch contains both responses for each prompt.

Sources: [train/dataloader.py:1117-1180]()

### UnpairedPreferenceDataLoader

The `UnpairedPreferenceDataLoader` is for algorithms that don't require paired data (like KTO):

```mermaid
flowchart TD
    A["Example with pairs or desirable flags"] --> B["Extract flat_data list"]
    B --> C["Each batch has mixed chosen/rejected"]
    C --> D["For KL estimation: create mismatched pairs"]
    D --> E["tokenize with 'target' and 'KL' prefixes"]
    E --> F["collate()"]
    F --> G["Batched data for KTO-style training"]
```

Key features:
- Can handle naturally unpaired data with desirable/undesirable flags
- Can extract unpaired examples from paired data
- Creates mismatched input-output pairs for KL divergence estimation

Sources: [train/dataloader.py:925-1057]()

### Specialized Unpaired Loaders

Two specialized subclasses of `UnpairedPreferenceDataLoader` exist:

1. **ScoreDataLoader**: Handles data with explicit scores, treating min/max scores as chosen/rejected
2. **HalfPrefDataLoader**: Only uses one output per input, potentially reducing data utilization but simplifying training

Sources: [train/dataloader.py:1059-1115]()

## Key Configuration Parameters

| Parameter | Description | Default | Used By |
|-----------|-------------|---------|---------|
| `dataset_names` | List of datasets to load | - | All |
| `tokenizer` | Tokenizer for processing text | - | All |
| `process_index`/`num_processes` | For distributed training | 0/1 | All |
| `split` | Dataset split ('train'/'test') | 'train' | All |
| `microbatch_size` | Batch size per process | 1 | All |
| `max_length` | Max sequence length | 512 | All |
| `max_prompt_length` | Max prompt length | 128 | All |
| `max_prompt_count` | Max number of pairs per prompt | None | All except SFT |
| `n_epochs`/`n_examples` | Training duration control | - | All |
| `control_tokens` | Tokens for conditional training | {} | ConditionalSFT |

Sources: [train/dataloader.py:538-552]()

## Tokenization and Batching

A key component in all dataloaders is the tokenization process:

```mermaid
flowchart TD
    A["Conversation + Generation"] --> B["tokenize_batch_element()"]
    B --> C["Apply chat template"]
    C --> D["Truncate if needed"]
    D --> E["Create input_ids"]
    D --> F["Create attention_mask"]
    D --> G["Create labels (-100 for prompt)"]
    E --> H["Batch element dictionary"]
    F --> H
    G --> H
    H --> I["collate() for padding"]
    I --> J["Final batch for training"]
```

The `tokenize_batch_element()` method handles:
- Applying the tokenizer's chat template
- Truncating sequences based on max length
- Creating input IDs, attention masks, and labels
- Setting labels for non-generation tokens to -100

The `collate()` method then:
- Pads sequences to consistent lengths
- Handles attention masking
- Converts to PyTorch tensors

Sources: [train/dataloader.py:596-726]()

## Data Flow From Datasets to Model

```mermaid
flowchart TD
    A["Dataset Files"] --> B["get_dataset() Functions"]
    B --> C["Dataset Objects"]
    C --> D["DataLoader.__init__"]
    D --> E["self.full_data Dictionary"]
    E --> F["DataLoader.__iter__"]
    F --> G["tokenize_batch_element()"]
    G --> H["collate()"]
    H --> I["Training Batch"]
    I --> J["Trainer Classes"]
    J --> K["Model Input"]
```

This diagram illustrates how raw data flows through the HALOs system, from dataset files to model input. The DataLoader classes are the crucial bridge between raw data and the structured tensors that models require.

Sources: [train/dataloader.py:532-1180]()

---

# Page: Supported Datasets

# Supported Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train/dataloader.py](train/dataloader.py)

</details>



This page documents the datasets that HALOs can work with, their structure, and how they're accessed by the training framework. For information about the DataLoader classes that process these datasets, see [DataLoader Classes](#4.1).

## Dataset Structure Overview

All datasets in HALOs are represented using a common `Example` class structure, which standardizes how different types of data (preference pairs, binary feedback, etc.) are stored and processed.

```mermaid
classDiagram
    class Example {
        +prompt: List
        +generations: List
        +sft_index: int
        +scores: List[float]
        +pairs: List[Tuple[int, int]]
        +desirable: List[bool]
        +truncation_mode: str
        +dataset_name: str
        +original_prompt: str
        +num_generations()
        +remove_extra_spaces()
    }
    
    class Dataset {
        +name: str
        +data: dict
        +__setitem__()
        +__getitem__()
        +__len__()
        +__iter__()
    }
    
    Dataset --> Example : "contains"
```

Sources: [train/dataloader.py:37-70](). [train/dataloader.py:72-97]()

The `Example` class represents a single data point with:
- `prompt`: List of conversation turns, each with "role" and "content" fields
- `generations`: List of possible responses/completions
- `sft_index`: Which generation is the target for supervised fine-tuning
- `scores`: Numerical ratings for each generation
- `pairs`: For preference data - tuples of indices (i,j) where generation i is preferred over j
- `desirable`: For binary feedback - boolean flags indicating if each generation is desirable
- `truncation_mode`: How to handle text that exceeds max length ('keep_start' or 'keep_end')

All datasets are wrapped in a `Dataset` class that maps prompts to their corresponding examples.

## Dataset Flow in HALOs

```mermaid
flowchart TD
    A["Dataset Sources"]
    B["Dataset Instances"]
    C["DataLoader Classes"]
    D["Trainer Classes"]
    
    A --> |"get_dataset() functions"| B
    B --> |"Example objects"| C
    C --> |"Tokenized batches"| D
    
    subgraph "Dataset Sources"
        A1["HuggingFace Datasets"]
        A2["Local JSON Files"]
        A3["Sampled Model Outputs"]
    end
    
    subgraph "Dataset Types"
        B1["Preference Pairs"]
        B2["Binary Feedback"]
        B3["SFT Training Data"]
    end
    
    A1 --> B
    A2 --> B
    A3 --> B
    
    B --> B1
    B --> B2
    B --> B3
```

Sources: [train/dataloader.py:532-556](). [README.md:32-39]()

## Built-in Datasets

HALOs provides built-in support for multiple alignment datasets from different sources. Each dataset is accessed via a dedicated `get_dataset_name()` function.

| Dataset | Function | Description | Data Type | Purpose |
|---------|----------|-------------|-----------|---------|
| AlpacaEval | `get_alpacaeval` | AlpacaEval benchmark dataset | Evaluation-only | Standardized evaluation of model responses |
| Stanford Human Preferences (SHP) | `get_shp` | Human preference data from Stanford | Paired preferences | Human feedback alignment |
| Anthropic HH | `get_hh` | Anthropic's Helpful-Harmless dataset | Paired preferences | Helpfulness and harmlessness alignment |
| Anthropic HH Helpful | `get_hh_helpful` | Helpful subset of HH | Paired preferences | Helpfulness alignment |
| Anthropic HH Harmless | `get_hh_harmless` | Harmless subset of HH | Paired preferences | Harmlessness alignment |
| Open Assistant (OASST) | `get_oasst` | Open-source assistant dataset | Ranked preferences | General assistant alignment |
| UltraFeedback (binarized) | `get_ultrabin` | Binarized UltraFeedback dataset | Paired preferences | High-quality alignment data |
| UltraFeedback ARMoRM | `get_ultrafeedback_armorm` | ARMoRM version of UltraFeedback | Paired preferences | Advanced alignment data |
| UltraChat | `get_ultrachat` | UltraChat conversation dataset | SFT data | Conversation training |
| Sampled Data | `get_sampled_data` | Outputs from model sampling | Various | Iterative alignment |
| Feedback Data | `get_feedback` | Generated feedback data | Binary or paired | Iterative alignment |

Sources: [train/dataloader.py:99-130](). [train/dataloader.py:132-252](). [train/dataloader.py:255-357](). [train/dataloader.py:360-366](). [train/dataloader.py:369-430](). [train/dataloader.py:433-479](). [train/dataloader.py:483-508](). [train/dataloader.py:512-529]()

### Dataset Details and Formats

#### AlpacaEval
- Purpose: Used for evaluation only
- Format: Single-turn instruction-response pairs
- Key fields: Instruction and model output
- Usage: Loads from the `tatsu-lab/alpaca_eval` HuggingFace dataset

```mermaid
flowchart LR
    A["get_alpacaeval()"] --> B["HF Dataset tatsu-lab/alpaca_eval"]
    B --> C["Dataset Instance"]
    C --> D{"For each row"}
    D --> E["Example with:
    prompt = [user: instruction]
    generations = [assistant: output]"]
```

Sources: [train/dataloader.py:99-130]()

#### Stanford Human Preferences (SHP)
- Purpose: Human preference data for alignment
- Format: Pairs of responses with preference labels
- Key fields: History prompt and two human reference responses
- Special handling: Filters preference pairs where score ratio is at least 2
- Usage: Loads from the `stanfordnlp/SHP` HuggingFace dataset

```mermaid
flowchart LR
    A["get_shp()"] --> B["HF Dataset stanfordnlp/SHP"]
    B --> C["Dataset Instance"]
    C --> D{"For each row"}
    D --> E["Filter by score ratio"]
    E --> F["Example with:
    prompt = [user: history]
    generations = [assistant: ref_A, assistant: ref_B]
    pairs = [(i,j)] based on preference
    truncation_mode = 'keep_start'"]
```

Sources: [train/dataloader.py:255-298]()

#### Anthropic Helpful-Harmless (HH)
- Purpose: Alignment for helpfulness and harmlessness
- Format: Paired comparisons with preferred and rejected responses
- Key fields: Chosen and rejected assistant responses to prompts
- Usage: Loads from the `Anthropic/hh-rlhf` HuggingFace dataset

```mermaid
flowchart LR
    A["get_hh()/get_hh_helpful()/get_hh_harmless()"] --> B["HF Dataset Anthropic/hh-rlhf"]
    B --> C["Dataset Instance"]
    C --> D{"For each row"}
    D --> E["Split conversation and responses"]
    E --> F["Example with:
    prompt = conversation history
    generations = [chosen response, rejected response]
    pairs = [(0,1)]"]
```

Sources: [train/dataloader.py:301-366]()

#### Open Assistant (OASST)
- Purpose: Community-created assistant training data
- Format: Ranked responses (converted to pairwise preferences)
- Key fields: Messages with parent-child relationships and rankings
- Special handling: Converts rankings to pairwise preferences
- Usage: Loads from the `OpenAssistant/oasst1` HuggingFace dataset

```mermaid
flowchart LR
    A["get_oasst()"] --> B["HF Dataset OpenAssistant/oasst1"]
    B --> C["Filter English data"]
    C --> D["Dataset Instance"]
    D --> E{"For each ranked message"}
    E --> F["Construct path to root"]
    F --> G["Build conversation"]
    G --> H["Example with:
    prompt = conversation history
    generations = [better response, worse response]
    pairs = [(0,1)]
    scores = [better rank, worse rank]"]
```

Sources: [train/dataloader.py:369-430]()

#### UltraFeedback (Binarized)
- Purpose: High-quality alignment data with binary preferences
- Format: Paired preferences between chosen and rejected outputs
- Key fields: Prompt, chosen response, rejected response
- Usage: Loads from the `HuggingFaceH4/ultrafeedback_binarized` HuggingFace dataset

```mermaid
flowchart LR
    A["get_ultrabin()"] --> B["HF Dataset HuggingFaceH4/ultrafeedback_binarized"]
    B --> C["Dataset Instance"]
    C --> D{"For each row"}
    D --> E["Extract prompt and responses"]
    E --> F["Example with:
    prompt = [user: prompt]
    generations = [chosen response, rejected response]
    pairs = [(0,1)]
    truncation_mode = 'keep_start'"]
```

Sources: [train/dataloader.py:433-479]()

## Custom Datasets and Local Files

HALOs allows loading custom datasets from local JSON files in two main formats:

### 1. Binary Feedback Format
For datasets with binary labels (desirable/undesirable):

```json
{
  "prompt": [{"role": "user", "content": "Write a story about dragons"}],
  "output": [{"role": "assistant", "content": "Once upon a time..."}],
  "label": 1,  // 1 for desirable, 0 for undesirable
  "reward": 0.85,  // Optional score
  "type": "binary_feedback",
  "split": "train"  // Or "test"
}
```

### 2. Pairwise Feedback Format
For datasets with paired preferences:

```json
{
  "prompt": [{"role": "user", "content": "Write a story about dragons"}],
  "output_A": [{"role": "assistant", "content": "Once upon a time..."}],
  "output_B": [{"role": "assistant", "content": "In a land far away..."}],
  "label": 1,  // 1 if A is preferred, 0 if B is preferred
  "reward_A": 0.85,  // Optional score for A
  "reward_B": 0.65,  // Optional score for B
  "type": "pairwise_feedback",
  "split": "train"  // Or "test"
}
```

Sources: [train/dataloader.py:157-252](). [README.md:32-39]()

## Adding Custom Dataset Support

To add a new dataset, implement a `get_dataset_name` function in `dataloader.py` with the following signature:

```python
def get_custom_dataset(split: str, *args, **kwargs) -> Dataset:
    """
    Load the custom dataset and convert it into a Dataset.
    
    Args:
        - split: one of 'test', 'train'
        
    Returns:   
        A Dataset instance.
    """
    # Implementation goes here
    data = Dataset('custom_dataset_name')
    
    # Process your dataset and add examples
    for item in your_dataset:
        key = item['prompt']
        data[key].prompt = [{"role": "user", "content": item['prompt']}]
        data[key].generations.append([{"role": "assistant", "content": item['response']}])
        # Set other fields as needed
        
    return data
```

After adding this function, you can reference the dataset using `datasets=[custom_dataset]` in your training command.

Sources: [README.md:32-39](). [train/dataloader.py:536-556]()

## Dataset Loading Mechanism

The process for loading datasets in HALOs follows these steps:

```mermaid
flowchart TD
    A["launch.py calls DataLoader with dataset names"] --> B["DataLoader.__init__()"]
    B --> C{"For each dataset name"}
    C --> D["Check if get_{name} exists"]
    D -- "Yes" --> E["Call get_{name}(split)"]
    D -- "No" --> F["Try loading as JSON file"]
    F -- "Contains 'sample' type" --> G["get_sampled_data()"]
    F -- "Contains 'feedback' type" --> H["get_feedback()"]
    E --> I["Add to full_data dict"]
    G --> I
    H --> I
    I --> J["Process data through DataLoader iterator"]
    J --> K["Return tokenized batches to trainer"]
```

Sources: [train/dataloader.py:572-592](). [README.md:14-22]()

### Dataset Access in Command Line

Datasets can be specified in the command line when launching a training job:

```bash
accelerate launch launch.py loss=kto model=llama datasets=[ultrabin,shp] exp_name=experiment_name
```

Multiple datasets can be combined by including them in the list. You can also use a path to a JSON file:

```bash
accelerate launch launch.py loss=kto model=llama datasets=[ultrabin,examples/binary_feedback.json] exp_name=experiment_name
```

Sources: [README.md:14-22](). [README.md:86-87]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.yaml](config/config.yaml)
- [config/loss/bradley-terry.yaml](config/loss/bradley-terry.yaml)
- [config/model/base_model.yaml](config/model/base_model.yaml)
- [train/models.py](train/models.py)

</details>



This page explains how to configure models for training in HALOs. It covers model architecture selection, hyperparameter settings, and Parameter-Efficient Fine-Tuning (PEFT) options. For information about loss functions and training algorithms, see the [Loss Function Reference](#12).

## Overview

In HALOs, model configuration is primarily managed through YAML configuration files. The main model configuration file is specified in the `defaults` section of the top-level config file. This document covers how to configure language models for various training scenarios including SFT, preference learning, and reinforcement learning.

```mermaid
graph TD
    A["config.yaml"] -->|"imports via defaults"| B["model/base_model.yaml"]
    A -->|"references"| C["loss/*.yaml"]
    B -->|"configures"| D["Model Architecture"]
    B -->|"configures"| E["Training Hyperparameters"]
    B -->|"configures"| F["PEFT Settings"]
    B -->|"configures"| G["Reward Model"]
```

Sources: [config/config.yaml:35-38](), [config/model/base_model.yaml]()

## Base Model Configuration

The base model configuration is defined in `config/model/base_model.yaml`. This file contains settings for the model architecture, tokenizer, data types, sequence lengths, and other training parameters.

### Model and Tokenizer Selection

```yaml
# Path to Hugging Face model or local directory
name_or_path: ???

# Tokenizer path (if different from model)
tokenizer_name_or_path: null

# Override pre-trained weights with local model
load_from: null

# Directory containing checkpoint
from_checkpoint: null
```

The `name_or_path` parameter is required and can reference either a Hugging Face model ID (e.g., `gpt2-xl`, `huggyllama/llama-7b`) or a local path. The tokenizer can be specified separately using `tokenizer_name_or_path`. For resuming training from a checkpoint, use `from_checkpoint` or `load_from`.

Sources: [config/model/base_model.yaml:1-12]()

### Data Types and Precision

```yaml
# Data type for policy model parameters/optimizer state
policy_dtype: bfloat16

# Data type for reference model (inference only)
reference_dtype: bfloat16
```

HALOs supports mixed precision training. The `policy_dtype` configures the data type for the training model, while `reference_dtype` sets the data type for reference models used in preference optimization algorithms.

Sources: [config/model/base_model.yaml:18-22]()

### Sequence Length Configuration

```mermaid
graph LR
    A["Input Sequence"] --> B["max_length (1024)"]
    B --> C["max_prompt_length (512)"]
    B --> D["Completion Length (max_length - max_prompt_length)"]
```

Sources: [config/model/base_model.yaml:30-34]()

The sequence length configuration controls how input sequences are processed:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_length` | Maximum combined length (prompt + response) | 1024 |
| `max_prompt_length` | Maximum prompt length | 512 |

The completion length is implicitly defined as `max_length - max_prompt_length`.

### Batch Size and Gradient Accumulation

```yaml
# Per-step batch size (across all machines)
batch_size: 32
microbatch_size: null

# Number of steps to accumulate for each batch
gradient_accumulation_steps: 1

# Batch size during evaluation and sampling
eval_batch_size: 32
eval_microbatch_size: null
```

Batch sizes can be configured for both training and evaluation. If `microbatch_size` is null, it will be calculated as `batch_size / num_devices`. The effective batch size is `batch_size * gradient_accumulation_steps`.

Sources: [config/model/base_model.yaml:39-48]()

### Gradient Clipping

```yaml
# Maximum gradient norm to clip to
max_grad_norm: 5.0

# Gradient norm for clipping value head gradient (for PPO)
v_head_max_grad_norm: 0.10
```

Gradient clipping prevents exploding gradients during training. A separate clipping parameter is provided for the value head in PPO training.

Sources: [config/model/base_model.yaml:24-28]()

## Parameter-Efficient Fine-Tuning (PEFT)

HALOs supports PEFT methods like Low-Rank Adaptation (LoRA) for efficient fine-tuning of large language models.

```mermaid
graph TD
    A["Model Configuration"] --> B["use_peft: true/false"]
    B -->|"when true"| C["PEFT Settings"]
    C --> D["lora_r: 64"]
    C --> E["lora_alpha: 256"]
    C --> F["lora_dropout: 0.05"]
    C --> G["target_modules: all-linear"]
    A --> H["load_lora_from: path"]
```

Sources: [config/model/base_model.yaml:53-64]()

### LoRA Configuration

```yaml
# Whether to use LoRA training
use_peft: false

# Path to load LoRA weights from
load_lora_from: null

# LoRA hyperparameters
peft:
  lora_r: 64
  lora_alpha: 256 
  lora_dropout: 0.05
  target_modules: "all-linear"
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_peft` | Enable/disable PEFT | false |
| `load_lora_from` | Path to load existing LoRA weights (optional) | null |
| `lora_r` | Rank of the LoRA update matrices | 64 |
| `lora_alpha` | Scaling factor for the LoRA parameterization | 256 |
| `lora_dropout` | Dropout probability for LoRA layers | 0.05 |
| `target_modules` | Which modules to apply LoRA to | "all-linear" |

The `target_modules` parameter can be set to "all-linear" to apply LoRA to all linear layers, or a list of specific module names.

Sources: [config/model/base_model.yaml:53-64]()

## Reward Model Configuration

For reinforcement learning methods like PPO, a reward model can be configured:

```yaml
# Auxiliary reward model (e.g., for PPO)
reward_model:
  path: null
  model_class: AutoModelForBradleyTerry
  dtype: float32
  attn_implementation: flash_attention_2
```

The reward model is implemented as a Bradley-Terry model for pairwise preference learning by default. The `AutoModelForBradleyTerry` class ensures the reward model outputs binary classification scores.

Sources: [config/model/base_model.yaml:66-71](), [train/models.py:553-617](), [config/loss/bradley-terry.yaml]()

## Advanced Configuration Options

### Activation Checkpointing

```yaml
# Enable activation checkpointing (memory optimization)
activation_checkpointing: true
```

Activation checkpointing trades computation for memory by recomputing activations during the backward pass instead of storing them. This is particularly useful for training large models.

Sources: [config/model/base_model.yaml:36-37]()

### Attention Implementation

```yaml
# Attention implementation method
attn_implementation: eager
```

Options include:
- `eager`: Standard PyTorch attention
- `flash_attention_2`: Optimized flash attention (if available)

Sources: [config/model/base_model.yaml:50-51]()

### FSDP Configuration

```yaml
# Module class to wrap with FSDP
block_name: null
```

For distributed training with Fully Sharded Data Parallelism (FSDP), specify the transformer block name (e.g., `GPT2Block`, `LlamaDecoderLayer`).

Sources: [config/model/base_model.yaml:14-16]()

## Integration with Model Wrappers

HALOs uses several model wrapper classes to extend the functionality of base Hugging Face models:

```mermaid
classDiagram
    class PreTrainedModelWrapper {
        +pretrained_model
        +from_pretrained()
        +push_to_hub()
        +save_pretrained()
    }
    
    class AutoModelForCausalLMWithValueHead {
        +v_head: ValueHead
        +forward()
        +generate()
    }
    
    class ReferenceModelWrapper {
        +_precompute_log_probs()
        +forward()
    }
    
    class AutoModelForBradleyTerry {
        +from_pretrained()
        +save_pretrained()
    }
    
    PreTrainedModelWrapper <|-- AutoModelForCausalLMWithValueHead
    
    class ValueHead {
        +summary: Sequential
        +forward()
    }
    
    AutoModelForCausalLMWithValueHead *-- ValueHead
```

Sources: [train/models.py:25-199](), [train/models.py:201-237](), [train/models.py:239-423](), [train/models.py:425-551](), [train/models.py:553-617]()

### Value Head for PPO

For PPO training, a value head is added to the model to predict the value of states. The `v_head_max_grad_norm` parameter in the model configuration controls gradient clipping for this component.

```python
class ValueHead(nn.Module):
    def __init__(self, config, **kwargs):
        # ...
        self.summary = nn.Sequential(
            nn.Linear(hidden_size, hidden_size),
            nn.Dropout(summary_dropout_prob),
            nn.ReLU(),
            nn.Linear(hidden_size, hidden_size),
            nn.Dropout(summary_dropout_prob),
            nn.ReLU(),
            nn.Linear(hidden_size, 1)    
        )
```

Sources: [train/models.py:201-237]()

## Example Configurations

### Basic Model Configuration

```yaml
name_or_path: huggyllama/llama-7b
tokenizer_name_or_path: null
policy_dtype: bfloat16
reference_dtype: bfloat16
max_length: 1024
max_prompt_length: 512
batch_size: 32
gradient_accumulation_steps: 1
```

### LoRA Fine-Tuning Configuration

```yaml
name_or_path: huggyllama/llama-7b
tokenizer_name_or_path: null
policy_dtype: bfloat16
reference_dtype: bfloat16
max_length: 1024
max_prompt_length: 512
batch_size: 32
gradient_accumulation_steps: 1
use_peft: true
peft:
  lora_r: 64
  lora_alpha: 256 
  lora_dropout: 0.05
  target_modules: "all-linear"
```

### PPO Configuration with Reward Model

```yaml
name_or_path: huggyllama/llama-7b
policy_dtype: bfloat16
reference_dtype: bfloat16
max_length: 1024
max_prompt_length: 512
batch_size: 32
v_head_max_grad_norm: 0.10
reward_model:
  path: path/to/reward/model
  model_class: AutoModelForBradleyTerry
  dtype: float32
```

---

# Page: Launch Scripts

# Launch Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/launch_llama_instruct_kto.sh](scripts/launch_llama_instruct_kto.sh)
- [scripts/launch_llama_kto.sh](scripts/launch_llama_kto.sh)
- [scripts/launch_multinode_batch.sh](scripts/launch_multinode_batch.sh)
- [scripts/launch_multinode_interactive.sh](scripts/launch_multinode_interactive.sh)
- [scripts/launch_singlenode_batch.sh](scripts/launch_singlenode_batch.sh)

</details>



This page documents the various launch scripts and methods for running training jobs in the HALOs framework. It covers how to use both command-line launches with `accelerate` and batch job scripts for both single-node and multi-node training scenarios.

For information about the training framework itself, see [Training Framework](#3).

## Overview of Launching Methods

HALOs provides multiple ways to launch training jobs, depending on your environment and requirements:

1. **Direct command-line launching** - Using `accelerate launch` directly with configuration parameters
2. **Batch job scripts** - SLURM scripts for launching jobs in batch environments
3. **Interactive job scripts** - Scripts for launching jobs in interactive SLURM sessions

### Launch Process Diagram

```mermaid
flowchart TD
    A["User Input"] --> B["Environment Setup"]
    B --> C["Configuration Loading"]
    C --> D["Model Initialization"]
    D --> E["Data Loading"]
    E --> F["Training"]
    F --> G["Evaluation"]
    G --> H["Model Saving"]
    
    subgraph "Environment Setup"
        B1["Set Environment Variables"]
        B2["Configure Distributed Training"]
        B3["Set up Accelerator"]
    end
    
    subgraph "Configuration Loading"
        C1["Load Hydra Configs"]
        C2["Process Command-line Overrides"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
    C --> C1
    C1 --> C2
```

Sources: [README.md:78-97](), [scripts/launch_llama_kto.sh:17-51]()

## Direct Command-line Launching

The simplest way to launch a training job is directly from the command line using `accelerate launch`. This approach is suitable for local machines or when you have direct access to compute resources.

### Basic Command Structure

```
accelerate launch \
   --config_file accelerate_config/fsdp_8gpu.yaml \  # Accelerate config
   --main_process_port 29500 \                      # Port for GPU communication
   launch.py \                                      # Main launch script
   loss=kto \                                       # Loss function (from config/loss/)
   model=llama \                                    # Model type (from config/model/)
   datasets=[ultrabin] \                            # Dataset name(s)
   exp_name=my_experiment \                         # Experiment name
   ++cache_dir=/path/to/models \                    # Cache directory
   ++model.name_or_path=model_name_or_path \        # Base model
   ++<additional parameters> \                      # Other parameters
```

### Key Components of Launch Command

| Component | Description | Example Values |
|-----------|-------------|---------------|
| `--config_file` | Accelerate configuration file | `fsdp_8gpu.yaml`, `fsdp_4gpu.yaml` |
| `loss` | Loss function to use | `kto`, `dpo`, `sft`, `simpo` |
| `model` | Model architecture | `llama`, `qwen` |
| `datasets` | List of datasets to use | `[ultrabin]`, `[ultrabin,examples/binary_feedback.json]` |
| `exp_name` | Experiment name (used for saving) | `llama3-8b_sft_kto` |
| `++cache_dir` | Directory for model cache | `/data/models` |
| `++model.name_or_path` | HF model path | `meta-llama/Meta-Llama-3-8B` |
| `++model.load_from` | Path to existing model | `/data/models/llama3-8b_sft/FINAL/` |
| `++lr` | Learning rate | `5e-6` |

Sources: [README.md:15-22](), [README.md:78-97]()

## Components of the Launch Process

```mermaid
graph LR
    A["launch.py"] --> B["Configuration"]
    A --> C["Models"]
    A --> D["Data Loaders"]
    A --> E["Trainers"]
    
    B --> B1["Hydra Config"]
    B --> B2["Loss Config"]
    B --> B3["Model Config"]
    
    C --> C1["Policy Model"]
    C --> C2["Reference Model"]
    
    D --> D1["Train Iterator"]
    D --> D2["Eval Iterator"]
    
    E --> E1["BasicTrainer"]
    E1 --> E2["Specific Trainer \n(DPO, KTO, etc.)"]
```

Sources: [README.md:15-22](), [README.md:78-97]()

## Batch Job Scripts

For cluster environments using SLURM, HALOs provides several batch job scripts to facilitate training. These scripts handle all the necessary environment setup for distributed training.

### Single-Node Batch Jobs

For running jobs on a single node with multiple GPUs, use scripts like `launch_llama_kto.sh` or `launch_singlenode_batch.sh`.

```mermaid
flowchart TD
    A["SLURM Submission"] --> B["Environment Setup"]
    B --> C["Port Selection"]
    C --> D["Accelerate Launch"]
    D --> E["Training"]
    E --> F["Evaluation"]
    F --> G["Sample Generation"]
    
    subgraph "Environment Setup"
        B1["Load Modules"]
        B2["Activate Conda"]
        B3["Set MASTER_ADDR/PORT"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
```

Example usage:
```bash
sbatch scripts/launch_llama_kto.sh 0.1 5e-6  # Args: beta value, learning rate
```

Sources: [scripts/launch_llama_kto.sh:1-80](), [scripts/launch_singlenode_batch.sh:1-82]()

### Multi-Node Batch Jobs

For running jobs across multiple nodes, use `launch_multinode_batch.sh`. This script handles the additional complexity of coordinating training across multiple machines.

```mermaid
flowchart TD
    A["SLURM Multi-node Allocation"] --> B["Per-node Initialization"]
    B --> C["Master Node Detection"]
    C --> D["Port Selection"]
    D --> E["Distributed Training Setup"]
    E --> F["Accelerate Launch with FSDP"]
    
    subgraph "Per-node Setup (for each node)"
        B1["Get Machine Rank"] 
        B2["Set Environment Variables"]
        B3["Configure Node-specific Parameters"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
```

Key differences for multi-node jobs:
- Uses different accelerate configurations (`fsdp_2x2gpu.yaml` for 2 nodes with 2 GPUs each)
- Sets `--machine_rank` based on SLURM process ID
- Sets `--main_process_ip` to master node address
- Requires coordination between nodes via shared variables

Sources: [scripts/launch_multinode_batch.sh:1-68](), [scripts/launch_multinode_interactive.sh:1-49]()

## Interactive Job Scripts

For interactive sessions, HALOs provides `launch_multinode_interactive.sh` which can be used after allocating resources with `salloc`.

Example usage:
```bash
# First, allocate resources
salloc --nodes=2 -c 8 --mem=40G --time=23:55:00 --gres=gpu:4 --partition=your_partition

# Then run the interactive launch script
. scripts/launch_multinode_interactive.sh
```

This is particularly useful for debugging or when you need to monitor the training process more closely.

Sources: [scripts/launch_multinode_interactive.sh:1-49]()

## Common Parameters and Customization

The scripts allow customization through command-line arguments and by editing the scripts directly. Common parameters that you might want to modify include:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `loss` | Loss function (kto, dpo, simpo, etc.) | Command line |
| `model` | Model architecture (llama, qwen, etc.) | Command line |
| `datasets` | Training datasets | Command line |
| `exp_name` | Experiment name | Command line |
| `++lr` | Learning rate | Command line |
| `++loss.beta` | Beta parameter for losses | Command line |
| `++model.batch_size` | Training batch size | Command line |
| `++model.gradient_accumulation_steps` | Gradient accumulation steps | Command line |
| `++model.eval_batch_size` | Evaluation batch size | Command line |
| `++cache_dir` | Model cache directory | Command line |
| `--gres` | GPU resources | SLURM header |
| `--nodes` | Number of nodes | SLURM header |
| `--mem` | Memory allocation | SLURM header |
| `--time` | Time limit | SLURM header |
| `--partition` | SLURM partition | SLURM header |

Sources: [scripts/launch_llama_kto.sh:56-79](), [scripts/launch_multinode_batch.sh:54-67](), [scripts/launch_singlenode_batch.sh:55-78]()

## Launch Script Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant S as SLURM
    participant L as "launch.py"
    participant A as "Accelerate"
    participant T as "Trainer"
    participant E as "Evaluator"
    
    U->>S: Submit job (sbatch)
    S->>S: Allocate resources
    S->>+L: Execute launch script
    L->>L: Setup environment
    L->>A: Initialize distributed setup
    A->>+T: Start training
    T->>T: Train for n steps
    T->>-A: Complete training
    A->>E: Run evaluation
    E->>L: Return metrics
    L->>L: Save model
    L->>-S: Complete job
    S->>U: Return results
```

Sources: [scripts/launch_llama_kto.sh:56-79](), [scripts/launch_multinode_batch.sh:54-67]()

## Evaluation and Post-Training Steps

Most launch scripts include post-training evaluation and sample generation. These steps typically include:

1. Running `lm_eval` on standard benchmarks
2. Generating samples with `train.sample`
3. Optional: creating feedback datasets for further training

```bash
# Typical evaluation pattern in launch scripts
lm_eval --model hf \
  --model_args pretrained=$CKPT,tokenizer=$CKPT,parallelize=True \
  --tasks arc_easy,arc_challenge,winogrande,bbh_cot_fewshot,gsm8k_cot \
  --batch_size 4

# Sample generation
python -m train.sample $CKPT --gpu_count 2 --output_file outputs/samples.json
```

Sources: [scripts/launch_llama_kto.sh:74-79](), [scripts/launch_singlenode_batch.sh:73-78]()

## Launch Script Development

When developing your own launch script, consider the following template structure:

1. SLURM headers for resource allocation
2. Environment setup functions
3. Port selection logic for distributed training
4. Main training command with appropriate parameters
5. Evaluation commands

The most important functions to include are:
- `init_env()`: Sets up the environment (modules, conda, variables)
- `find_free_port()`: Finds an available port for communication

Sources: [scripts/launch_llama_kto.sh:17-51](), [scripts/launch_multinode_batch.sh:14-51]()

## Troubleshooting

Common issues when launching jobs include:

1. **Port conflicts**: If you get socket timeout errors, ensure your port is not in use by another job.
2. **wandb errors**: If you see errors about wandb, make sure to run `wandb login` and optionally `wandb offline` if your machines are not connected to the Internet.
3. **GPU memory errors**: Adjust batch size, gradient accumulation steps, or use LoRA training.
4. **Communication errors in multi-node jobs**: Ensure all nodes can communicate with each other and the master node is correctly identified.

Sources: [README.md:126-130](), [README.md:154-155]()

---

# Page: Sampling and Evaluation

# Sampling and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [install.sh](install.sh)
- [train/sample.py](train/sample.py)
- [train/utils.py](train/utils.py)

</details>



## Purpose and Scope

This document details the sampling and evaluation functionality in HALOs (Human-centered Alignment Loss Optimization). It covers how to generate text from trained models and evaluate their performance using standardized benchmarks. The primary focus is on the sampling script `train.sample.py`, which enables efficient generation from models trained with the HALOs framework, and on the evaluation process using lm-evaluation-harness.

For information about generating feedback datasets for further training, see [Feedback Dataset Generation](#8).

## Sampling Process Overview

HALOs provides a dedicated script for sampling from trained models. This process allows you to generate text completions from models for various datasets, which can then be used for human evaluation, automatic evaluation, or to create new training data.

```mermaid
flowchart TD
    A["Trained Model"] --> B["train.sample.py"]
    B --> |"Uses vLLM"| C["Batched Generation"]
    B --> |"Configure via CLI"| D["Sampling Parameters"]
    D --> |"temperature, top_p, etc."| C
    C --> E["JSON Output File"]
    E --> F["Evaluation"]
    E --> G["Human Review"]
    E --> H["New Training Data"]
    
    subgraph "Sampling Parameters"
        D1["temperature"]
        D2["top_p"]
        D3["max_tokens"]
        D4["num_samples_per_prompt"]
    end
```

Sources: [train/sample.py:1-148]()

## Using the Sampling Script

The sampling script `train.sample.py` leverages vLLM for efficient batched generation. It supports multi-GPU inference and can generate multiple samples per prompt.

### Command Line Interface

The basic usage pattern is:

```
python -m train.sample /path/to/model --output_file samples.json --datasets dataset_name
```

Key command-line arguments include:

| Argument | Description | Default |
|----------|-------------|---------|
| `model_path` | Path to the local model folder or HuggingFace repo | (required) |
| `--output_file` | Path to save the output JSON file | outputs.json |
| `--datasets` | Space-separated list of datasets to sample from | alpacaeval |
| `--gpu_count` | Number of GPUs to use | 1 |
| `--temperature` | Sampling temperature | 0.7 |
| `--top_p` | Top-p sampling parameter | 0.95 |
| `--max_tokens` | Maximum number of tokens to generate | 2048 |
| `--num_samples_per_prompt` | Number of samples per input prompt | 1 |
| `--split` | Dataset split to use (train/test) | test |

Sources: [train/sample.py:131-147]()

### Example Command

To generate 4 samples per prompt from the AlpacaEval dataset using a locally saved model:

```
python -m train.sample /models/llama3-8B-sft/FINAL --output_file outputs.json --gpu_count 4 --datasets alpacaeval --num_samples_per_prompt 4
```

Sources: [train/sample.py:4-5]()

## Output Format

The sampling script produces a JSON file with structured entries containing the following fields:

```mermaid
classDiagram
    class "Output JSON Entry" {
        +prompt: Array~Dict~
        +instruction: String
        +output: String
        +generator: String
        +dataset: String
        +split: String
        +prompt_id: Integer
        +sample_id: Integer
        +type: String
    }
```

Each JSON entry contains:

| Field | Description |
|-------|-------------|
| `prompt` | List of key-value pairs with speaker and content |
| `instruction` | Only for one-turn eval datasets like alpacaeval |
| `output` | Clean output text, without chat template |
| `generator` | Path to the model used for generation |
| `dataset` | Name of the source dataset |
| `split` | Either 'train' or 'test' |
| `prompt_id` | Unique integer ID for the prompt |
| `sample_id` | Integer from 0 to k-1 for one of k samples per prompt |
| `type` | "sample" |

The combination of `prompt_id` and `sample_id` uniquely identifies each entry.

Sources: [train/sample.py:7-20](), [train/sample.py:105-121]()

## Implementation Details

### Sampling Architecture

The sampling process in HALOs uses vLLM to efficiently generate text from models:

```mermaid
flowchart TD
    A["main()"] --> B["validate_datasets()"]
    A --> C["set_offline_if_needed()"]
    A --> D["Load model & tokenizer"]
    D --> |"vLLM.LLM"| E["llm"]
    D --> |"AutoTokenizer"| F["tokenizer"]
    
    A --> G["Create SamplingParams"]
    G --> |"temperature, top_p, etc."| H["sampling_params"]
    
    A --> I["Process each dataset"]
    I --> J["Initialize SFTDataLoader"]
    J --> K["Process batches"]
    K --> L["llm.generate()"]
    L --> M["Process responses"]
    M --> N["StreamingJSONWriter"]
    N --> O["Write outputs to file"]
```

Sources: [train/sample.py:58-129]()

### Key Components

1. **Model Loading**: Models are loaded using vLLM, which enables efficient distributed inference
2. **Tokenizer Setup**: The tokenizer is loaded from the model path, with a chat template from 'config/template.jinja'
3. **Dataset Processing**: Each requested dataset is processed through an `SFTDataLoader`
4. **Batched Generation**: Prompts are processed in batches for efficiency
5. **Output Formatting**: Responses are cleaned and formatted into a structured JSON format

Sources: [train/sample.py:64-68](), [train/sample.py:88-96]()

## Evaluation

HALOs integrates with `lm-evaluation-harness` for standardized evaluation of models on popular benchmarks.

### Supported Benchmarks

The default installation includes several key benchmarks:

| Benchmark | Description |
|-----------|-------------|
| winogrande | Common sense reasoning |
| mmlu | Massive Multitask Language Understanding |
| gsm8k_cot | Grade School Math with chain-of-thought |
| bbh_cot_fewshot | Big Bench Hard with chain-of-thought few-shot |
| arc_easy | AI2 Reasoning Challenge (easy) |
| arc_challenge | AI2 Reasoning Challenge (challenge) |
| hellaswag | Commonsense NLI task |
| ifeval | Instruction-following evaluation |
| alpaca_eval | Human preference alignment evaluation |

Sources: [install.sh:23-31]()

### Evaluation Workflow

```mermaid
flowchart LR
    A["Trained Model"] --> B["train.sample.py"]
    B --> C["Generated Samples (JSON)"]
    C --> D["lm-evaluation-harness"]
    D --> E["Evaluation Metrics"]
    E --> F["Model Comparison"]
    
    subgraph "lm-evaluation-harness tasks"
        G["winogrande"]
        H["mmlu"]
        I["gsm8k_cot"]
        J["bbh_cot_fewshot"]
        K["arc_easy/challenge"]
        L["hellaswag"]
        M["ifeval"]
        N["alpaca_eval"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
    D --> N
```

Sources: [install.sh:19-31]()

## Practical Tips for Sampling and Evaluation

### Multi-GPU Sampling

For faster generation with large models, you can distribute inference across multiple GPUs using the `--gpu_count` parameter. vLLM will automatically handle tensor parallelism for efficient inference.

```
python -m train.sample /models/llama3-70B-sft/FINAL --gpu_count 8 --datasets alpacaeval
```

### Efficient JSON Writing

The sampling system uses `StreamingJSONWriter` to write outputs in a streaming fashion, which means:
- Output file is written incrementally as samples are generated
- Disk writes are flushed after each sample
- Progress is preserved even if the process is interrupted

This is particularly useful for large sampling runs that may take hours or days to complete.

Sources: [train/utils.py:20-39]()

### Offline Mode Support

The sampling script includes support for offline mode. If no valid HuggingFace token is found or if offline mode is explicitly enabled, the system will operate in offline mode, which is useful for environments without internet access.

Sources: [train/utils.py:70-81]()

## Integration with Training Pipeline

In a typical workflow, sampling and evaluation are part of an iterative training process:

```mermaid
flowchart TD
    A["Initial Model"] --> B["HALOs Training"]
    B --> C["Trained Model"]
    C --> D["train.sample.py"]
    D --> E["Generated Samples"]
    E --> F["lm-evaluation-harness"]
    F --> G["Evaluation Metrics"]
    G --> |"Inform next iteration"| H["Hyperparameter Tuning"]
    H --> B
    
    E --> I["Human Labeling"]
    I --> J["New Preference Dataset"]
    J --> |"Feed into next training"| B
```

This cycle allows for continuous improvement of models through:
1. Initial training with HALOs
2. Sampling from the trained model
3. Evaluation using standardized benchmarks
4. Creation of new preference data from model outputs
5. Training the next iteration with the new data

Sources: [train/sample.py:1-21]()

## Conclusion

The sampling and evaluation capabilities in HALOs provide essential tools for assessing model performance and generating data for further training iterations. The `train.sample.py` script offers a flexible interface for generating text from trained models, while integration with `lm-evaluation-harness` enables standardized evaluation on common benchmarks.

---

# Page: Feedback Dataset Generation

# Feedback Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/binary_feedback.json](examples/binary_feedback.json)
- [examples/pairwise_feedback.json](examples/pairwise_feedback.json)
- [label.py](label.py)

</details>



## Purpose and Scope

The Feedback Dataset Generation system in HALOs provides a framework for creating structured feedback datasets that can be used to train alignment models. This system enables the conversion of model outputs into labeled training data, which is essential for alignment techniques such as DPO (Direct Preference Optimization) and other preference-based learning approaches.

This page covers the process of generating feedback datasets from sampled model outputs, the components involved, supported feedback formats, and how to use the system. For information about sampling model outputs, see [Sampling and Evaluation](#7).

Sources: [label.py:1-11]()

## Overview of the Process

Feedback dataset generation in HALOs follows a pipeline that transforms raw model outputs into structured feedback datasets. The process involves scoring model responses using a reward model and then converting the scored data into specific feedback formats.

```mermaid
flowchart TD
    subgraph "Feedback Dataset Generation Process"
        A["Sample Outputs"] --> B["Reward Model Scoring"]
        B --> C["Format Conversion"]
        C --> D1["Binary Feedback"]
        C --> D2["Pairwise Feedback"]
        D1 --> E["Training Data"]
        D2 --> E
    end
```

The generated feedback datasets serve as training data for various alignment trainers in the HALOs framework, enabling the fine-tuning of language models to better align with human preferences.

Sources: [label.py:135-202]()

## Components

### Input Data

The input for feedback dataset generation consists of sampled model outputs, typically produced by the `train.sample.py` script. These samples contain prompts and corresponding model-generated responses.

### Reward Model

A reward model is used to score the quality of model responses. This is typically a fine-tuned language model that assigns a score to each response, indicating its quality or alignment with desired criteria.

### Processing Pipeline

The processing pipeline consists of the following steps:

1. **Loading Samples**: The system loads sample data from JSON files
2. **Processing Batches**: Each batch is processed through the reward model
3. **Scoring**: The reward model assigns scores to each response
4. **Conversion**: Scored data is converted into a specific feedback format
5. **Split Generation**: Data is split into training and test sets
6. **Output**: The processed data is written to a JSON file

```mermaid
flowchart LR
    subgraph "Feedback Processing Pipeline"
        A["LoadSamples"] --> B["ProcessBatch"]
        B --> C["ScoreResponses"]
        C --> D["ConvertToFeedback"]
        D --> E["SplitTrainTest"]
        E --> F["WriteOutput"]
    end
```

The pipeline is implemented in the `main` function in `label.py`, which coordinates these steps and handles the processing of data through the reward model.

Sources: [label.py:135-202]()

## Feedback Formats

HALOs supports two primary feedback formats:

### Binary Feedback

Binary feedback assigns a binary label (0 or 1) to individual responses, indicating whether they are desirable or undesirable. This format is useful for training models to distinguish between good and bad responses.

```mermaid
classDiagram
    class BinaryFeedbackItem {
        prompt: List
        output: List
        label: int
        reward: float
        type: string
        split: string
    }
```

The binary feedback conversion is implemented in the `convert_batch_to_binary_feedback` function, which assigns labels based on a threshold applied to reward scores.

Sample structure of a binary feedback item:

```json
{
  "prompt": [{"role": "user", "content": "What is the capital of France?"}],
  "output": [{"role": "assistant", "content": "Paris is the capital of France."}],
  "label": 1,
  "reward": 0.85,
  "type": "binary_feedback",
  "split": "train"
}
```

Sources: [label.py:65-81](), [examples/binary_feedback.json:1-20]()

### Pairwise Feedback

Pairwise feedback presents pairs of responses to the same prompt and indicates which one is preferred. This format is particularly useful for training models with preference optimization techniques like DPO.

```mermaid
classDiagram
    class PairwiseFeedbackItem {
        prompt: List
        output_A: List
        output_B: List
        label: int
        reward_A: float
        reward_B: float
        reward_difference: float
        type: string
        split: string
    }
```

The pairwise feedback conversion is implemented in the `convert_to_pairwise_feedback` function, which groups responses by prompt and creates preference pairs based on their reward scores.

Sample structure of a pairwise feedback item:

```json
{
  "prompt": [{"role": "user", "content": "What is the capital of France?"}],
  "output_A": [{"role": "assistant", "content": "Paris is the capital of France."}],
  "output_B": [{"role": "assistant", "content": "The capital of France is Paris."}],
  "label": 1,
  "reward_A": 0.75,
  "reward_B": 0.85,
  "reward_difference": 0.10,
  "type": "pairwise_feedback",
  "split": "train"
}
```

Sources: [label.py:83-133](), [examples/pairwise_feedback.json:1-20]()

## Batch Processing

The feedback generation system processes data in batches to efficiently handle large datasets. The process_batch function handles the core processing logic:

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        A["Load Batch"] --> B["Tokenize"]
        B --> C["Forward Pass Through Reward Model"]
        C --> D["Extract Reward Scores"]
        D --> E["Create Processed Samples"]
        E --> F["Gather Across Processes"]
    end
```

The batch processing is distributed across multiple processes using the Accelerator library, allowing for efficient parallel processing.

Sources: [label.py:27-63]()

## Usage

### Command Line Interface

The feedback dataset generation system can be run using the Accelerate library for distributed processing:

```
accelerate launch --config_file accelerate_config/fsdp_4gpu.yaml --main_process_port 29500 \
    label.py models/llama3-8B-bt/FINAL outputs.json reward_data.json --feedback_type pairwise
```

### Command Line Arguments

The following arguments are available:

| Argument | Description |
|----------|-------------|
| `reward_model_path` | Path to the reward model |
| `samples_path` | Path to the JSON file containing samples |
| `output_path` | Path to save the feedback file |
| `--batch_size` | Batch size for processing (default: 16) |
| `--max_length` | Maximum sequence length (default: 1024) |
| `--max_prompt_length` | Maximum prompt length (default: 512) |
| `--feedback_type` | Type of feedback to generate (binary, pairwise, or none) |
| `--threshold` | Reward threshold for feedback |
| `--seed` | Random seed for reproducibility (default: 0) |
| `--fraction_test` | Fraction of prompts to use for test set (default: 0.1) |

Sources: [label.py:209-225]()

## Integration with HALOs Framework

The feedback dataset generation system integrates with the broader HALOs framework, providing training data for various alignment trainers:

```mermaid
flowchart LR
    subgraph "HALOs Alignment Pipeline"
        A["Sample Generation"] --> B["Feedback Dataset Generation"]
        B --> C1["DPO Trainer"]
        B --> C2["KTO Trainer"]
        B --> C3["Other Trainers"]
        C1 --> D["Aligned Model"]
        C2 --> D
        C3 --> D
    end
```

The feedback datasets can be directly used by trainers like DPOTrainer, KTOTrainer, and others to train models that better align with human preferences.

Sources: [label.py:1-11]()

## Example Workflow

A typical workflow for generating and using feedback datasets:

1. **Generate samples** using `train.sample.py`
2. **Create a reward model** or use an existing one
3. **Generate feedback dataset** using `label.py`
4. **Train an alignment model** using the generated feedback dataset

This workflow enables the continuous improvement of language models through iterative feedback and training cycles.

```mermaid
flowchart TD
    A["Train Initial Model"] --> B["Generate Samples"]
    B --> C["Create Feedback Dataset"]
    C --> D["Train Alignment Model"]
    D --> E["Evaluate Aligned Model"]
    E -->|Iterate| B
```

The ability to generate structured feedback datasets is a critical component of the HALOs framework, enabling the fine-tuning of language models to better align with human preferences and values.

Sources: [label.py:1-11]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



This document provides comprehensive instructions for setting up the environment required to run HALOs (Human-centered Alignment Loss Optimization). It covers installation of dependencies, configuration of development tools, and preparation of the runtime environment for training and evaluation workflows.

For information about launching training jobs after setup, see [Launch Scripts](#6).

## System Requirements

Before beginning the installation process, ensure your system meets the following requirements:

- **CUDA-compatible GPU(s)**: The framework is optimized for multi-GPU training
- **CUDA 12.1**: Required for compatibility with PyTorch 2.4.0
- **Sufficient disk space**: At least 50GB for models, datasets, and checkpoints
- **Adequate RAM**: 16GB minimum, 32GB or more recommended
- **Operating System**: Linux (tested on Ubuntu 20.04+)

Sources: [install.sh:10-11](), [README.md:14-23]()

## Installation Process

The installation process consists of creating a conda environment, installing PyTorch and related packages, and setting up evaluation tools.

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Create conda environment"]
    B --> C["Install PyTorch with CUDA"]
    C --> D["Install core dependencies"]
    D --> E["Install evaluation tools"]
    E --> F["Download task data"]
    
    subgraph "Core Dependencies"
        D1["flash-attn"] 
        D2["transformers"]
        D3["peft"]
        D4["datasets"]
        D5["accelerate"]
        D6["vllm"]
        D7["utility packages"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> D6
    D --> D7
```

### Using the Install Script

The simplest way to set up the environment is to use the provided installation script:

```bash
./install.sh
```

This script performs the following actions:
1. Creates a conda environment named `halos` with Python 3.10.14
2. Installs PyTorch 2.4.0 with CUDA 12.1 support
3. Installs all required packages with specific versions for compatibility
4. Clones and installs the LM Evaluation Harness for benchmarking
5. Downloads necessary tasks for offline evaluation

Sources: [install.sh:1-31]()

### Manual Installation Steps

If you prefer to perform the installation manually or need to customize certain aspects, follow these steps:

1. **Create and activate a conda environment**:
   ```bash
   conda create --name halos python=3.10.14
   conda activate halos
   ```

2. **Install PyTorch with CUDA support**:
   ```bash
   conda install pip
   pip install packaging ninja
   conda install pytorch=2.4.0 pytorch-cuda=12.1 -c pytorch -c nvidia
   ```

3. **Install core dependencies**:
   ```bash
   pip install flash-attn==2.6.3 --no-build-isolation
   pip install transformers==4.46.2
   pip install peft==0.12.0
   pip install datasets==2.20.0
   pip install accelerate==0.33.0
   pip install vllm==0.6.3.post1
   pip install alpaca-eval immutabledict langdetect wandb omegaconf openai hydra-core==1.3.2
   ```

4. **Set up evaluation tools**:
   ```bash
   git clone --depth 1 https://github.com/EleutherAI/lm-evaluation-harness
   cd lm-evaluation-harness
   pip install -e .
   ```

5. **Download task data for offline evaluation** (optional but recommended):
   ```python
   from lm_eval import tasks
   task_names = ["winogrande", "mmlu", "gsm8k_cot", "bbh_cot_fewshot", "arc_easy", "arc_challenge", "hellaswag", "ifeval"]
   task_dict = tasks.get_task_dict(task_names)
   
   from datasets import load_dataset
   load_dataset("tatsu-lab/alpaca_eval", "alpaca_eval")
   ```

Sources: [install.sh:3-31]()

## Configuration Setup

After installing the dependencies, you need to configure several components to enable proper functioning of the HALOs framework.

```mermaid
flowchart TD
    A["Configuration Setup"] --> B["Weights & Biases"]
    A --> C["Accelerate"]
    A --> D["Directory Structure"]
    
    B --> B1["wandb login"]
    B --> B2["wandb offline (optional)"]
    
    C --> C1["Choose configuration file"]
    C --> C2["Setup port for GPU communication"]
    C1 --> C3["FSDP for single node"]
    C1 --> C4["FSDP for multi-node"]
    
    D --> D1["Model cache directory"]
    D --> D2["Checkpoint directory"]
    D --> D3["Outputs directory"]
```

### Weights & Biases Setup

HALOs uses Weights & Biases (wandb) for experiment tracking:

1. **Login to wandb**:
   ```bash
   wandb login
   ```

2. **Configure offline mode** (if your GPUs don't have internet access):
   ```bash
   wandb offline
   ```

Failing to set up wandb properly can cause training failures, especially in multi-GPU scenarios where process 0 waits for wandb setup while other processes time out.

Sources: [README.md:154-156]()

### Accelerate Configuration

HALOs uses HuggingFace Accelerate for distributed training. Configuration files are provided for different scenarios:

1. **Single-node Multi-GPU Training**:
   - Use `accelerate_config/fsdp_8gpu.yaml` for 8 GPU setups
   - Customize the config file based on your GPU count

2. **Multi-node Training**:
   - Use configs from `accelerate_config` as templates for multi-node setups
   - Reference `scripts/launch_multinode_batch.sh` and `scripts/launch_multinode_interactive.sh` for examples

3. **Communication Port**:
   - Specify a port for GPU communication using `--main_process_port` (e.g., 29500)

Sources: [README.md:14-23](), [README.md:128-130]()

### Directory Structure

Set up the following directory structure for the HALOs framework:

1. **Cache Directory**:
   - Define a directory for model caching with `++cache_dir=/path/to/models`
   - This directory will store downloaded models and saved checkpoints

2. **Outputs Directory**:
   - The repository automatically creates an `outputs/` directory for generated samples
   - Ensure you have sufficient disk space for this directory

3. **Experiment Organization**:
   - Models are saved to `$cache_dir/$exp_name/FINAL/`
   - Intermediate checkpoints (if enabled) are saved to `$cache_dir/$exp_name/`

Sources: [README.md:14-23](), [README.md:132-135]()

## Package Relationship Diagram

The following diagram illustrates how the installed packages relate to different components of the HALOs framework:

```mermaid
graph TD
    subgraph "HALOs Framework"
        L["launch.py"]
        T["trainers.py"]
        D["dataloaders.py"]
        M["models.py"] 
    end
    
    subgraph "Installed Packages"
        P1["transformers"]
        P2["peft"]
        P3["datasets"]
        P4["accelerate"]
        P5["flash-attn"]
        P6["vllm"]
        P7["wandb"]
        P8["hydra-core"]
        P9["lm-eval"]
    end
    
    P1 --> M
    P2 --> M
    P3 --> D
    P4 --> L
    P4 --> T
    P5 --> M
    P6 --> T
    P7 --> L
    P8 --> L
    P9 -.-> "Evaluation"
    
    subgraph "Configuration"
        C1["accelerate_config/*.yaml"]
        C2["config/model/*.yaml"]
        C3["config/loss/*.yaml"]
    end
    
    C1 --> P4
    C2 --> M
    C3 --> T
```

## Troubleshooting Common Issues

### Socket Timeout in Multi-GPU Setup

**Issue**: Error message like `torch.distributed.DistBackendError: [1] is setting up NCCL communicator and retrieving ncclUniqueId from [0] via c10d key-value store by key '0', but store->get('0') got error: Socket Timeout`

**Solution**: This occurs when wandb is not properly configured. Ensure you run:
```bash
wandb login
# If GPUs don't have internet access
wandb offline
```

Sources: [README.md:154-156]()

### Memory Issues During Training

**Issue**: Out of memory errors during training, especially with larger models

**Solutions**:
1. Use LoRA training by setting `++model.use_peft=true`
2. Cache reference model logprobs with `++cache_reference_logprobs=true`
3. Adjust batch size or gradient accumulation steps
4. Use lower precision (e.g., bf16 instead of fp32)

Sources: [README.md:141-151]()

### Flash Attention Support

**Issue**: Not using optimized attention implementation

**Solution**: Enable Flash Attention 2 by adding the following to your command:
```bash
++model.attn_implementation=flash_attention_2
```

Sources: [README.md:145-147]()

## Verifying Installation

To verify that your installation is working correctly:

1. **Check CUDA availability**:
   ```python
   import torch
   print(f"CUDA available: {torch.cuda.is_available()}")
   print(f"CUDA device count: {torch.cuda.device_count()}")
   ```

2. **Verify accelerate configuration**:
   ```bash
   accelerate env
   ```

3. **Test a simple training job**:
   ```bash
   accelerate launch --config_file accelerate_config/fsdp_8gpu.yaml --main_process_port 29500 launch.py loss=sft model=llama datasets=[ultrabin] exp_name=test_run ++model.name_or_path=meta-llama/Meta-Llama-3-8B
   ```

This minimal test run will verify that all components are working together correctly.

Sources: [README.md:14-23]()

## Next Steps

After successfully setting up the environment:

- Follow the [Launch Scripts](#6) documentation to learn how to run different training scenarios
- Explore creating custom datasets and trainers as described in the [Data Management](#4) section
- See [Sampling and Evaluation](#7) for instructions on evaluating your trained models

Sources: [README.md:25-40](), [README.md:98-113]()

---

# Page: Advanced Online Training

# Advanced Online Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/launch_online_dpo_interactive.sh](scripts/launch_online_dpo_interactive.sh)

</details>



This document describes how to implement advanced online training workflows in the HALOs framework. Online training refers to the iterative process of model alignment where models generate outputs, receive feedback (either from humans or automated systems), and then are further aligned based on that feedback in a continuous feedback loop.

## Purpose and Scope

The HALOs framework supports implementation of online training workflows that enable:

1. Training an initial model using a preference optimization method
2. Generating samples from that model
3. Evaluating or labeling those samples with a reward model
4. Creating a new dataset from those labeled samples
5. Training an improved model on the new dataset
6. Repeating the process to continuously enhance model alignment

This document focuses specifically on the implementation of these feedback loops. For information about specific training algorithms, see [Paired Preference Trainers](#3.2) and [Unpaired Preference Trainers](#3.3).

Sources: [README.md:115-121](), [scripts/launch_online_dpo_interactive.sh:1-116]()

## Online Training Workflow

The online training approach creates a continuous improvement cycle that allows models to learn from their own outputs and improve iteratively.

### Online Training Cycle

```mermaid
flowchart TD
    A["Initial Model Training"]
    B["Sample Generation"]
    C["Feedback/Labeling"]
    D["New Dataset Creation"]
    E["Model Refinement"]
    
    A -->|"Trained Model"| B
    B -->|"Model Outputs"| C
    C -->|"Labeled Outputs"| D
    D -->|"Preference Dataset"| E
    E -->|"Improved Model"| B
    
    subgraph "Code Components"
        A <-->|"launch.py"| training["Trainer Classes"]
        B <-->|"train.sample.py"| sampling["Sample Generation"]
        C <-->|"label.py"| labeling["Labeling Process"]
        D <-->|"JSON Dataset"| dataset["Data Storage"]
    end
```

Sources: [README.md:115-121](), [scripts/launch_online_dpo_interactive.sh:60-110]()

## Implementation Components

To implement an online training workflow, you need the following components:

1. **Initial Model Training**: A base model trained with SFT or a preference-based method
2. **Reward Model**: A model that can evaluate generated samples
3. **Sample Generation System**: Functionality to generate outputs from the model
4. **Labeling Mechanism**: System to evaluate or label the generated samples
5. **Dataset Creation**: Process to convert labeled samples into a training dataset
6. **Iterative Training**: Method to train improved models using the new datasets

### Component Relationships

```mermaid
classDiagram
    class "launch.py" {
        +main()
        +configure_training()
    }
    
    class "train.sample.py" {
        +generate_samples()
        +save_samples()
    }
    
    class "label.py" {
        +label_samples()
        +create_dataset()
    }
    
    class "JSON Dataset" {
        +prompts
        +chosen_responses
        +rejected_responses
    }
    
    class "BasicTrainer" {
        +train()
        +eval()
        +save()
    }
    
    class "PairedPreferenceTrainer" {
        +loss()
        +get_batch_metrics()
    }
    
    "launch.py" --> "BasicTrainer": instantiates
    "BasicTrainer" <|-- "PairedPreferenceTrainer": extends
    "train.sample.py" --> "JSON Dataset": produces
    "label.py" --> "JSON Dataset": produces
    "JSON Dataset" --> "launch.py": consumed by
```

Sources: [README.md:7-11](), [README.md:115-121](), [scripts/launch_online_dpo_interactive.sh:60-110]()

## Example Online Training Workflow

Below is a detailed description of an example online training workflow using DPO, as implemented in the HALOs framework. This example demonstrates a three-round iterative improvement process.

### Workflow Steps

1. **Train a reward model** to evaluate generated outputs
2. **Train an initial model (R1)** using DPO on a base dataset
3. **Generate samples** from the R1 model
4. **Label the samples** using the reward model
5. **Create a new dataset** from the labeled samples
6. **Train an improved model (R2)** using the new dataset
7. **Generate samples** from the R2 model
8. **Label these new samples** using the reward model
9. **Create another dataset** for potential further training
10. **Evaluate the improved model** on benchmark tasks

### Implementation Detail

The following table outlines the specific commands and their purposes in the online training workflow:

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `accelerate launch launch.py loss=bradley-terry...` | Train a reward model using Bradley-Terry preference training |
| 2 | `accelerate launch launch.py loss=dpo...` | Train initial policy model (R1) using DPO |
| 3 | `python -m train.sample $R1_CKPT...` | Generate samples from R1 model |
| 4 | `accelerate launch label.py $REWARD_CKPT...` | Label generated samples using the reward model |
| 5 | Output to `R2_data.json` | Create dataset from labeled samples |
| 6 | `accelerate launch launch.py loss=dpo... datasets=[R2_data.json]` | Train R2 model using the new dataset |
| 7 | `python -m train.sample $R2_CKPT...` | Generate samples from improved R2 model |
| 8 | `accelerate launch label.py $REWARD_CKPT...` | Label R2 samples using the reward model |
| 9 | Output to `R3_data.json` | Create another dataset for further training |
| 10 | `lm_eval --model hf...` | Evaluate the R2 model on benchmark tasks |

Sources: [scripts/launch_online_dpo_interactive.sh:60-115]()

## Detailed Workflow Diagram

```mermaid
sequenceDiagram
    participant RM as "Reward Model"
    participant R1 as "Policy Model (R1)"
    participant R2 as "Improved Model (R2)"
    participant DS as "Datasets"
    participant Eval as "Evaluation"
    
    Note over RM: Train Reward Model
    Note over R1: Train Initial Policy Model (R1)
    
    R1->>DS: Generate Samples
    DS->>RM: Process Samples
    RM->>DS: Label Samples
    DS->>R2: Create R2_data.json
    
    Note over R2: Train Improved Model (R2)
    
    R2->>DS: Generate New Samples
    DS->>RM: Process New Samples
    RM->>DS: Label New Samples
    DS->>DS: Create R3_data.json
    
    R2->>Eval: Evaluate on Benchmarks
```

Sources: [scripts/launch_online_dpo_interactive.sh:60-115]()

## Implementation Example

Below is an analysis of the script that implements the online training workflow:

### Script Structure

The script [scripts/launch_online_dpo_interactive.sh]() performs the following key functions:

1. **Environment Setup** (lines 7-41): Defines helper functions to find free ports and initialize the environment
2. **Model Path Setup** (lines 49-53): Sets paths for different model checkpoints
3. **Reward Model Training** (lines 55-66): Trains a reward model using Bradley-Terry loss
4. **Initial Policy Training** (lines 68-79): Trains R1 policy model using DPO
5. **Sample Generation** (line 81): Generates samples from R1 model
6. **Sample Labeling** (lines 83-88): Labels samples using the reward model
7. **Improved Model Training** (lines 90-101): Trains R2 model on the labeled data
8. **Second Sample Generation** (line 103): Generates samples from R2 model
9. **Second Sample Labeling** (lines 105-110): Labels new samples using the reward model
10. **Model Evaluation** (lines 112-115): Evaluates the improved model on benchmarks

### Key Configuration Parameters

For each training step, the script configures:
- Loss function type (e.g., `bradley-terry`, `dpo`)
- Learning rate (`$LR`)
- Beta parameter (`$BETA`): Controls the balance between preference optimization and reference model
- Batch size and gradient accumulation
- Number of examples for training (`n_examples`)

Sources: [scripts/launch_online_dpo_interactive.sh:1-116]()

## Best Practices for Online Training

When implementing online training workflows, consider the following best practices:

1. **Reward Model Quality**: The quality of your reward model significantly impacts the effectiveness of the entire workflow
2. **Dataset Diversity**: Ensure that the generated samples cover a wide range of scenarios
3. **Checkpoint Management**: Keep track of all model checkpoints to enable comparison between iterations
4. **Evaluation**: Consistently evaluate models on the same benchmarks to measure improvement
5. **Parameter Tuning**: The beta parameter in preference optimization methods significantly affects training outcomes

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Degraded performance after iterations | Overfitting to reward model | Incorporate diverse feedback sources |
| Mode collapse | Too aggressive preference optimization | Adjust beta parameter to a lower value |
| Slow convergence | Learning rate too low | Gradually increase learning rate |
| Inconsistent improvements | Insufficient training data | Generate more samples in each iteration |
| Resource limitations | Large model sizes | Use LoRA or parameter-efficient fine-tuning |

Sources: [README.md:126-156](), [scripts/launch_online_dpo_interactive.sh:1-116]()

## Advanced Configuration

To customize the online training workflow, you can modify:

1. **Number of Iterations**: Add more rounds of sample generation and training
2. **Sampling Parameters**: Adjust temperature, top_p, or other generation parameters
3. **Training Methods**: Switch between different training algorithms (DPO, KTO, etc.)
4. **Data Filtering**: Implement filtering of generated samples before labeling
5. **Multi-Reward Models**: Use multiple reward models for more robust feedback

### Example Extension: Model Distillation

An advanced extension of the online training workflow could include distillation steps where a smaller model learns from the improved larger model:

```mermaid
flowchart TD
    A["Large Model Training"] -->|"Trained Model"| B["Sample Generation"]
    B -->|"Model Outputs"| C["Labeling"]
    C -->|"Labeled Data"| D["New Dataset"]
    D -->|"Training Data"| E["Smaller Model Training"]
    E -->|"Distilled Model"| F["Deployment"]
```

Sources: [README.md:1-168]()

## Conclusion

Advanced online training provides a powerful framework for iteratively improving model alignment through continuous feedback loops. By generating samples, labeling them, and training on the resulting dataset, models can be progressively aligned to better meet desired objectives.

The HALOs framework provides all the necessary components to implement these workflows, from model training and sample generation to labeling and dataset creation. By following the examples and best practices outlined in this document, you can create effective online training pipelines for your specific use cases.

---

# Page: Loss Function Reference

# Loss Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/loss/ipo.yaml](config/loss/ipo.yaml)
- [config/loss/kto.yaml](config/loss/kto.yaml)
- [config/loss/ppo.yaml](config/loss/ppo.yaml)
- [config/loss/sft.yaml](config/loss/sft.yaml)
- [config/loss/simpo.yaml](config/loss/simpo.yaml)
- [config/loss/slic.yaml](config/loss/slic.yaml)

</details>



This document provides a comprehensive reference for all loss functions implemented in the HALOs framework. It covers the mathematical formulations, configuration options, and implementation details for each loss function. For information about the trainers that implement these loss functions, see [Training Framework](#3).

## Loss Function Taxonomy

HALOs implements a variety of loss functions that can be categorized based on their optimization approach and data requirements. The following diagram illustrates the taxonomy of loss functions in the framework:

```mermaid
graph TD
    A["HALOs Loss Functions"] --> B["Supervised Learning"]
    A --> C["Preference Optimization"]
    A --> D["Reinforcement Learning"]

    B --> B1["SFT (Supervised Fine-Tuning)"]

    C --> C1["Paired Preference Methods"]
    C --> C2["Unpaired Preference Methods"]

    C1 --> C11["DPO (Direct Preference Optimization)"]
    C1 --> C12["CDPO (Conditional DPO)"]
    C1 --> C13["IPO (Ψ-Preference Optimization)"]
    C1 --> C14["SimPO (Simple Preference Optimization)"]
    C1 --> C15["SLiC (Sequence Likelihood Calibration)"]
    C1 --> C16["BradleyTerry"]

    C2 --> C21["KTO (Kahneman-Tversky Optimization)"]
    C2 --> C22["KTOZero"]

    D --> D1["PPO (Proximal Policy Optimization)"]
```

Sources: [config/loss/kto.yaml](config/loss/kto.yaml), [config/loss/simpo.yaml](config/loss/simpo.yaml), [config/loss/slic.yaml](config/loss/slic.yaml), [config/loss/sft.yaml](config/loss/sft.yaml), [config/loss/ppo.yaml](config/loss/ppo.yaml), [config/loss/ipo.yaml](config/loss/ipo.yaml)

## Implementation Architecture

The loss functions in HALOs are implemented through a hierarchy of trainer classes. Each trainer specializes in a specific loss function and inherits core functionality from base trainer classes:

```mermaid
classDiagram
    class BasicTrainer {
        +loss()* : abstract method
        +get_batch_metrics()* : abstract method
    }
    class SFTTrainer {
        +loss() : implements SFT loss
    }
    class PairedPreferenceTrainer {
        +loss() : abstract method for paired preferences
    }
    class UnpairedPreferenceTrainer {
        +loss() : abstract method for unpaired preferences
    }
    class PPOTrainer {
        +loss() : implements PPO loss
    }
    
    BasicTrainer <|-- SFTTrainer
    BasicTrainer <|-- PairedPreferenceTrainer
    BasicTrainer <|-- UnpairedPreferenceTrainer
    BasicTrainer <|-- PPOTrainer
    
    PairedPreferenceTrainer <|-- DPOTrainer
    PairedPreferenceTrainer <|-- CDPOTrainer
    PairedPreferenceTrainer <|-- IPOTrainer
    PairedPreferenceTrainer <|-- SimPOTrainer
    PairedPreferenceTrainer <|-- SLiCTrainer
    PairedPreferenceTrainer <|-- BradleyTerryTrainer
    
    UnpairedPreferenceTrainer <|-- KTOTrainer
    UnpairedPreferenceTrainer <|-- KTOZeroTrainer
```

Sources: [config/loss/kto.yaml:6](config/loss/kto.yaml:6), [config/loss/simpo.yaml:9](config/loss/simpo.yaml:9), [config/loss/slic.yaml:9](config/loss/slic.yaml:9), [config/loss/sft.yaml:3](config/loss/sft.yaml:3), [config/loss/ppo.yaml:9](config/loss/ppo.yaml:9), [config/loss/ipo.yaml:6](config/loss/ipo.yaml:6)

## Common Concepts

### Reference and Policy Models

Most alignment loss functions involve two models:
- **Policy Model**: The model being trained (parameters θ)
- **Reference Model**: A fixed model used as a baseline (parameters θ_ref), typically the initial checkpoint of the policy model

### KL Divergence Regularization

Many loss functions include a KL divergence term to prevent the policy model from diverging too far from the reference model:

```
KL(π_θ || π_ref) = E[log(π_θ(y|x)) - log(π_ref(y|x))]
```

This term helps maintain the general capabilities of the base model while improving alignment.

### Temperature Parameters

Temperature parameters (typically denoted as `beta` or `tau`) control the trade-off between following human preferences and staying close to the reference model. Lower values generally mean less penalty for diverging from the reference model.

## Supervised Fine-Tuning (SFT)

### Description
The most basic approach that trains the model to predict the next token given the context using standard cross-entropy loss.

### Mathematical Formulation
```
L_SFT(θ) = -E_(x,y)~D[log π_θ(y|x)]
```
where (x,y) are prompt-response pairs from dataset D.

### Configuration
```yaml
# Supervised Finetuning
trainer: SFTTrainer
dataloader: SFTDataLoader
```

Sources: [config/loss/sft.yaml](config/loss/sft.yaml)

### Implementation Notes
- Uses `SFTTrainer` which directly implements the negative log-likelihood loss
- Requires a dataset of demonstration examples in the SFT format
- No additional hyperparameters beyond standard training parameters

## Kahneman-Tversky Optimization (KTO)

### Description
An unpaired preference optimization method inspired by Prospect Theory from behavioral economics, working with separate sets of desirable and undesirable responses.

### Mathematical Formulation
```
L_KTO(θ) = -E_(x,y+)~D+[log π_θ(y+|x)] + E_(x,y-)~D-[log π_θ(y-|x)] + β·KL(π_θ || π_ref)
```
where D+ and D- are datasets of desirable and undesirable responses respectively.

### Configuration
```yaml
# Kahneman-Tversky Optimization
beta: 0.1  # Temperature parameter for KTO
trainer: KTOTrainer
dataloader: UnpairedPreferenceDataLoader
desirable_weight: 1.0  # Weight for desirable examples
undesirable_weight: 1.0  # Weight for undesirable examples
type: 'z2'  # KL estimation method (z1: clamped mean, z2: rejection sampled)
```

Sources: [config/loss/kto.yaml](config/loss/kto.yaml)

### Implementation Notes
- Uses `KTOTrainer` which inherits from `UnpairedPreferenceTrainer`
- Requires a dataset with separate sets of desirable and undesirable responses
- Can handle imbalanced datasets through weighting parameters
- Offers two methods for KL estimation: clamped mean ('z1') or rejection sampling ('z2')
- Default temperature `beta` of 0.1 means relatively weak regularization toward reference model

## Simple Preference Optimization (SimPO)

### Description
A simplified preference optimization method that enforces a margin between the log probabilities of preferred and non-preferred responses.

### Mathematical Formulation
```
L_SimPO(θ) = E_(x,yw,yl)~D[max(0, γ - (log π_θ(yw|x) - log π_θ(yl|x)))]
```
where γ is a margin hyperparameter determined by `gamma_beta_ratio * beta`.

### Configuration
```yaml
# Simple Preference Optimization
beta: 10.0  # Temperature parameter for SimPO
gamma_beta_ratio: 0.3  # Hyperparam for margin size
trainer: SimPOTrainer
dataloader: PairedPreferenceDataLoader
```

Sources: [config/loss/simpo.yaml](config/loss/simpo.yaml)

### Implementation Notes
- Uses `SimPOTrainer` which inherits from `PairedPreferenceTrainer`
- Requires paired preference data (preferred vs. non-preferred responses for same prompt)
- High default `beta` value (10.0) suggests strong saturation effects
- The margin γ is calculated as `gamma_beta_ratio * beta` (default: 3.0)

## Ψ-Preference Optimization (IPO)

### Description
An improvement over DPO that uses a different functional form for preference modeling, providing better theoretical properties.

### Mathematical Formulation
```
L_IPO(θ) = -E_(x,yw,yl)~D[log Ψ(τ·(log π_θ(yw|x)/π_ref(yw|x) - log π_θ(yl|x)/π_ref(yl|x)))]
```
where Ψ is a specific function chosen to have better properties than sigmoid.

### Configuration
```yaml
# Ψ-Preference Optimisation
tau: 0.1  # Temperature parameter for IPO
trainer: IPOTrainer
dataloader: PairedPreferenceDataLoader
```

Sources: [config/loss/ipo.yaml](config/loss/ipo.yaml)

### Implementation Notes
- Uses `IPOTrainer` which inherits from `PairedPreferenceTrainer`
- Requires paired preference data
- Uses `tau` as temperature parameter (serves similar function as `beta` in other methods)
- Low default value (0.1) indicates less emphasis on staying close to the reference model

## Sequence Likelihood Calibration (SLiC)

### Description
A method for calibrating sequence likelihoods to align with human preferences while maintaining KL regularization.

### Mathematical Formulation
```
L_SLiC(θ) = L_pref(θ) + λ·KL(π_θ || π_ref)
```
where L_pref is a preference-based loss function.

### Configuration
```yaml
# Sequence Likelihood Calibration
beta: 1.0  # Temperature parameter for SLiC
lambda_coef: 0.1  # Lambda value for KL penalty
trainer: SLiCTrainer
dataloader: PairedPreferenceDataLoader
```

Sources: [config/loss/slic.yaml](config/loss/slic.yaml)

### Implementation Notes
- Uses `SLiCTrainer` which inherits from `PairedPreferenceTrainer`
- Requires paired preference data
- Uses both a temperature parameter `beta` and a separate KL penalty coefficient `lambda_coef`
- More balanced default temperature (1.0) suggests moderate trade-off between preference and reference

## Proximal Policy Optimization (PPO)

### Description
A reinforcement learning algorithm that optimizes policies through a clipped surrogate objective, using a trust region approach.

### Mathematical Formulation
```
L_PPO(θ) = E_t[min(r_t(θ)·A_t, clip(r_t(θ), 1-ε, 1+ε)·A_t)] - KL_coef·KL(π_θ || π_ref)
```
where:
- r_t(θ) = π_θ(a_t|s_t) / π_θ_old(a_t|s_t) is the probability ratio
- A_t is the advantage estimate
- ε is the clip range

### Configuration
```yaml
# Proximal Policy Optimization
ppo_epochs: 1  # Number of times to iterate over the same batch
cliprange: 0.5  # Used to clip probability ratio
trainer: PPOTrainer
dataloader: UnpairedPreferenceDataLoader
lam: 0.95  # Lambda for advantage estimation
gamma: 0.99  # Discount factor
critic_coef: 0.01  # Coefficient on critic loss
KL_coef: 0.1  # Coefficient on KL penalty
```

Sources: [config/loss/ppo.yaml](config/loss/ppo.yaml)

### Implementation Notes
- Uses `PPOTrainer` which directly inherits from `BasicTrainer`
- Requires a dataset that can be used to compute rewards during training
- Has several key hyperparameters:
  - `cliprange`: Controls maximum policy update size (default: 0.5)
  - `lam` and `gamma`: Used in Generalized Advantage Estimation
  - `critic_coef`: Weights the value function loss
  - `KL_coef`: Controls the KL penalty strength
- More computationally intensive due to the need for multiple forward and backward passes (controlled by `ppo_epochs`)

## Data Requirements

The following diagram illustrates the data requirements for each loss function:

```mermaid
graph TD
    A["Data Types"] --> B["Supervised Examples (prompt, response)"]
    A --> C["Paired Preferences (prompt, preferred, non-preferred)"]
    A --> D["Unpaired Preferences (desirable/undesirable responses)"]
    
    B --> B1["SFTDataLoader"]
    B1 --> L1["SFT"]
    
    C --> C1["PairedPreferenceDataLoader"]
    C1 --> L2["DPO"]
    C1 --> L3["CDPO"]
    C1 --> L4["IPO"]
    C1 --> L5["SimPO"]
    C1 --> L6["SLiC"]
    C1 --> L7["BradleyTerry"]
    
    D --> D1["UnpairedPreferenceDataLoader"]
    D1 --> L8["KTO"]
    D1 --> L9["KTOZero"]
    D1 --> L10["PPO"]
```

Sources: [config/loss/kto.yaml:8](config/loss/kto.yaml:8), [config/loss/simpo.yaml:11](config/loss/simpo.yaml:11), [config/loss/slic.yaml:11](config/loss/slic.yaml:11), [config/loss/sft.yaml:5](config/loss/sft.yaml:5), [config/loss/ppo.yaml:11](config/loss/ppo.yaml:11), [config/loss/ipo.yaml:8](config/loss/ipo.yaml:8)

## Loss Function Selection Guide

The following table provides guidance on selecting the appropriate loss function based on various considerations:

| Loss Function | Data Requirements | Computational Efficiency | Alignment Strength | Key Hyperparameters |
|---------------|-------------------|--------------------------|-------------------|---------------------|
| SFT | Demonstrations only | High | Low | Standard training params |
| KTO | Unpaired preferences | Medium | Medium | `beta`, weights |
| SimPO | Paired preferences | High | Medium | `beta`, `gamma_beta_ratio` |
| IPO | Paired preferences | High | Medium-High | `tau` |
| SLiC | Paired preferences | Medium | Medium-High | `beta`, `lambda_coef` |
| PPO | Reward function | Low | High | `cliprange`, `lam`, `gamma`, `KL_coef` |

Sources: [config/loss/kto.yaml](config/loss/kto.yaml), [config/loss/simpo.yaml](config/loss/simpo.yaml), [config/loss/slic.yaml](config/loss/slic.yaml), [config/loss/sft.yaml](config/loss/sft.yaml), [config/loss/ppo.yaml](config/loss/ppo.yaml), [config/loss/ipo.yaml](config/loss/ipo.yaml)

## Configuring Loss Functions

To configure a loss function, specify the appropriate configuration options in the corresponding YAML file. The configuration is typically structured as follows:

1. Define the trainer class (e.g., `trainer: KTOTrainer`)
2. Specify the dataloader type (e.g., `dataloader: UnpairedPreferenceDataLoader`)
3. Set the loss-specific hyperparameters (e.g., `beta: 0.1`)

These configurations are loaded by the `launch.py` script at runtime and used to initialize the appropriate trainer with the specified parameters.