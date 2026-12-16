<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/pku-ai.png](images/pku-ai.png)
- [images/pku-cfcs.png](images/pku-cfcs.png)
- [safe_rlhf/models/pretrained.py](safe_rlhf/models/pretrained.py)
- [safe_rlhf/trainers/supervised_trainer.py](safe_rlhf/trainers/supervised_trainer.py)
- [safe_rlhf/utils.py](safe_rlhf/utils.py)

</details>



This document explains the high-level architecture of the Safe-RLHF framework, focusing on the fundamental components and their interactions. It provides a technical overview of how the system is structured to enable constrained value alignment through safe reinforcement learning from human feedback.

For detailed information about specific subsystems, refer to:
- [Dataset System](#3.1) - Data loading, processing, and batching
- [Model System](#3.2) - Model structure and initialization
- [Trainer Framework](#3.3) - Base training infrastructure
- [Training Pipeline](#4) - Complete training workflow

## System Overview

The Safe-RLHF framework is designed with modularity and extensibility in mind, allowing researchers to experiment with different algorithms for aligning language models with human values while enforcing safety constraints.

```mermaid
graph TD
    subgraph "Core System Architecture"
        DataSystem["Dataset System"]
        ModelSystem["Model System"]
        TrainerSystem["Trainer Framework"]
        Algorithms["RL Algorithms"]
        Serving["Serving & Evaluation"]
    end

    DataSystem --> ModelSystem
    ModelSystem --> TrainerSystem
    TrainerSystem --> Algorithms
    Algorithms --> Serving

    subgraph "Supporting Components"
        Utils["Utilities"]
        Config["Configuration"]
    end

    Utils -.-> DataSystem
    Utils -.-> ModelSystem
    Utils -.-> TrainerSystem
    Utils -.-> Algorithms
    Config -.-> TrainerSystem
    Config -.-> Algorithms
```

Sources:
- README.md

## Key Components

### Dataset System

The dataset system abstracts the data handling process, supporting various data formats and types required for different training stages:

- `RawDataset`: Base class for raw, unprocessed datasets
- `TokenizedDataset`: Processed datasets ready for model training
- Specialized datasets for SFT, preference learning, and RL training

The dataset system is designed to handle both helpful and harmless preference data, which is crucial for the Safe-RLHF approach.

### Model System

The model system manages the loading, initialization, and interaction with various model types:

- Actor Models: Language models that generate text
- Reward Models: Models that evaluate helpfulness
- Cost Models: Models that evaluate safety/harmlessness
- Critic Models: Value function approximators for RL training

```mermaid
classDiagram
    class PreTrainedModel {
        <<transformers>>
    }
    class AutoModelForCausalLM {
        +from_pretrained()
        +generate()
    }
    class AutoModelForScore {
        +from_pretrained()
        +get_scores()
    }
    class ScoreModelMixin {
        +init_score_head()
        +get_scores()
    }
    
    PreTrainedModel <|-- AutoModelForCausalLM
    PreTrainedModel <|-- AutoModelForScore
    ScoreModelMixin <|-- AutoModelForScore
```

Sources:
- safe_rlhf/models/pretrained.py

### Trainer Framework

The trainer framework provides the infrastructure for implementing different training algorithms:

- `TrainerBase`: Abstract base class with common functionality
- `SupervisedTrainer`: Base class for supervised training (SFT, reward model, cost model)
- `RLTrainer`: Base class for reinforcement learning algorithms (PPO, PPO-Lag)

```mermaid
classDiagram
    class TrainerBase {
        <<abstract>>
        +init_logger()
        +init_models()
        +init_datasets()
        +init_engines()
    }
    
    class SupervisedTrainer {
        +TRAINING_TYPE: "supervised"
        +model: DeepSpeedEngine
        +tokenizer
        +train_dataloader
        +eval_dataloader
        +train()
        +eval()
        #loss()* 
        #train_step()*
    }
    
    class RLTrainer {
        +TRAINING_TYPE: "reinforcement"
        +actor: DeepSpeedEngine
        +reward_model
        +cost_model
        +critic
        +train()
        +eval()
        #post_rollout()*
        #rl_step()*
        #eval_step()*
    }
    
    TrainerBase <|-- SupervisedTrainer
    TrainerBase <|-- RLTrainer
```

Sources:
- safe_rlhf/trainers/supervised_trainer.py

### RL Algorithms

The framework implements several key reinforcement learning algorithms:

- PPO (Proximal Policy Optimization): Standard RLHF approach
- PPO-Lagrangian: Constrained RL for safety-aware optimization
- PPO with Reward Shaping: Alternative approach incorporating safety through reward modification

## Initialization and Training Flow

The following diagram illustrates the initialization and training flow in the Safe-RLHF framework:

```mermaid
sequenceDiagram
    participant Script as Training Script
    participant Trainer as Trainer
    participant Models as Models
    participant Dataset as Dataset
    participant DeepSpeed as DeepSpeed

    Script->>Trainer: Initialize(args, ds_config)
    activate Trainer
    Trainer->>Trainer: init_models()
    Trainer->>Models: load_pretrained_models()
    Models-->>Trainer: model, tokenizer
    
    Trainer->>Trainer: init_datasets()
    Trainer->>Dataset: Create datasets
    Dataset-->>Trainer: train_dataset, eval_dataset
    Trainer->>Dataset: Create dataloaders
    
    Trainer->>Trainer: init_engines()
    Trainer->>DeepSpeed: initialize(model, optimizer)
    DeepSpeed-->>Trainer: model as DeepSpeedEngine
    
    Trainer->>Trainer: init_logger()
    deactivate Trainer
    
    Script->>Trainer: train()
    activate Trainer
    loop For each epoch
        loop For each batch
            Trainer->>Dataset: Get batch
            Dataset-->>Trainer: batch
            Trainer->>Trainer: train_step(batch)
            Trainer->>Models: Forward pass
            Models-->>Trainer: outputs
            Trainer->>Trainer: Compute loss
            Trainer->>DeepSpeed: backward(loss)
            DeepSpeed->>Models: Update parameters
            Trainer->>Trainer: Log metrics
        end
        
        alt if need_eval
            Trainer->>Trainer: eval()
            Trainer->>Models: Evaluate model
            Models-->>Trainer: eval metrics
            Trainer->>Trainer: Log eval metrics
        end
    end
    deactivate Trainer
```

Sources:
- safe_rlhf/trainers/supervised_trainer.py:40-243

## Model Loading Pipeline

The model loading process is a critical part of the system, handled by the `load_pretrained_models` function:

```mermaid
graph TD
    A["load_pretrained_models()"] --> B["Parse model path and parameters"]
    B --> C["Create HfDeepSpeedConfig (if needed)"]
    C --> D["AutoModelForCausalLM/AutoModelForScore.from_pretrained()"]
    D --> E["AutoTokenizer.from_pretrained()"]
    E --> F["resize_tokenizer_embedding()"]
    F --> G["Return model and tokenizer"]
```

Sources:
- safe_rlhf/models/pretrained.py:149-208

The function handles:
1. Loading the appropriate model type (causal LM or score model)
2. Setting up tokenizer with correct parameters
3. Ensuring consistency between model and tokenizer vocabularies
4. Handling DeepSpeed integration if enabled

## Data Processing Pipeline

Data processing is another key component, with utilities to move data efficiently through the system:

```mermaid
graph LR
    A["Raw Data"] --> B["RawDataset"]
    B --> C["TokenizedDataset"]
    C --> D["DataLoader & Collation"]
    D --> E["to_device() Function"]
    E --> F["Model Input"]
```

Sources:
- safe_rlhf/utils.py:136-142

## DeepSpeed Integration

Deep integration with DeepSpeed enables efficient distributed training and optimization:

```mermaid
graph TD
    subgraph "DeepSpeed Integration"
        A["TrainerBase"] --> B["init_engines()"]
        B --> C["Setup optimizer_grouped_parameters"]
        C --> D["Create FusedAdam/DeepSpeedCPUAdam"]
        D --> E["Create learning rate scheduler"]
        E --> F["deepspeed.initialize()"]
        F --> G["DeepSpeedEngine"]
    end
```

Sources:
- safe_rlhf/trainers/supervised_trainer.py:123-169

DeepSpeed provides:
- Efficient distributed training
- Memory optimization (ZeRO optimizer)
- CPU offloading capabilities
- Gradient checkpointing

## Key System Interactions

The core architecture components interact in specific ways during different phases of the training pipeline:

| Phase | Components | Interaction |
|-------|------------|-------------|
| SFT | SupervisedTrainer, AutoModelForCausalLM, TokenizedDataset | Supervised fine-tuning of the base language model |
| Reward/Cost Model Training | SupervisedTrainer, AutoModelForScore, PreferenceDataset | Training value models from human preferences |
| RL Training | RLTrainer, Actor, Reward Model, Cost Model, Critics | Policy optimization with safety constraints |
| Evaluation | Trained Models, Evaluation Metrics | Performance assessment on helpfulness and safety |
| Serving | Chatbot, CLI, Arena | End-user interfaces for model interaction |

These interactions enable the complete Safe-RLHF pipeline, from initial model fine-tuning to constrained reinforcement learning for safe and helpful language models.

Sources:
- README.md:56-80
- safe_rlhf/trainers/supervised_trainer.py

## Core Architectural Principles

The Safe-RLHF architecture follows several key design principles:

1. **Modularity**: Components can be replaced or extended independently
2. **Extensibility**: New algorithms can be implemented by extending base classes
3. **Reproducibility**: Training processes are deterministic and configurable
4. **Efficiency**: DeepSpeed integration enables training on limited hardware
5. **Safety-aware**: Architecture explicitly models both reward and cost signals

These principles enable researchers to experiment with different approaches to safe alignment of large language models.

---

