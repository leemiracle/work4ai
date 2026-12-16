<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/ESFT · page 3 Training System · fetched 2026-11-22 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)
- [train_ep.py](train_ep.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ESFT training system, which is responsible for fine-tuning models using the Expert-Specialized Fine-Tuning approach. This system enables efficient customization of Large Language Models (LLMs) with Mixture-of-Experts (MoE) architecture by selectively training only task-relevant experts while keeping others frozen.

The document covers the standard training pipeline, expert parallelism training, data preparation, and the distributed architecture used for efficient multi-GPU training. For information about expert evaluation and scoring, see [Expert Evaluation System](#2).

## Training System Overview

The ESFT training system consists of two main implementations:

1. **Standard Training Pipeline** - A single-process implementation suitable for smaller models or limited GPU resources
2. **Expert Parallelism (EP) Training** - A distributed implementation optimized for multi-GPU training with expert parallelism

Both implementations are built on the Hugging Face Trainer API but differ in how they distribute model components across GPUs and synchronize gradients.

```mermaid
flowchart TD
    A["Input Data"] --> B["Data Preparation"]
    B --> C["Model Initialization"]
    C --> D{"Training Type"}
    D -->|"Standard Pipeline"| E["train.py"]
    D -->|"Expert Parallelism"| F["train_ep.py"]
    E --> G["Single Process Training"]
    F --> H["Distributed Training"]
    H --> I["EP Group Initialization"]
    I --> J["Expert Distribution"]
    J --> K["Gradient Synchronization"]
    G --> L["Model Checkpoints"]
    K --> L
    
    subgraph "Configuration"
        M["base_model_path"]
        N["expert_config.json"]
        O["train_config.yaml"]
    end
    
    M --> C
    N --> C
    O --> E
    O --> F
```

Sources: [train.py:1-117](), [train_ep.py:1-162](), [README.md:79-97]()

## Standard Training Pipeline

The standard training pipeline (`train.py`) is designed for simpler deployment scenarios where expert parallelism is not required. This pipeline:

1. Loads a pre-trained DeepseekV2 model
2. Applies ESFT adaptation based on expert configuration
3. Prepares training data
4. Initializes the Hugging Face Trainer
5. Trains the model with selective expert fine-tuning
6. Saves checkpoints

```mermaid
sequenceDiagram
    participant User as "User"
    participant Train as "train.py"
    participant Data as "Data Preparation"
    participant Model as "DeepseekV2ForCausalLM"
    participant ESFT as "to_esft()"
    participant Trainer as "Trainer"
    
    User->>Train: Run with arguments
    Train->>Data: Load and process dataset
    Train->>Model: Load base model
    Model-->>Train: Return model
    Train->>ESFT: Apply expert configuration
    ESFT->>Model: Selectively freeze experts
    Train->>Trainer: Initialize with model and data
    Trainer->>Model: Train with selective experts
    Trainer-->>Train: Return trained model
    Train->>User: Save model checkpoints
```

### Key Components

- **Model Loading**: Loads the DeepseekV2ForCausalLM model with flash attention
- **ESFT Adaptation**: Applies expert configuration to selectively enable/disable training for specific experts
- **Data Preparation**: Processes training data from JSONL files
- **Training Configuration**: Uses YAML configuration for training parameters
- **Checkpointing**: Saves model state at regular intervals and at the end of training

Sources: [train.py:17-114]()

## Expert Parallelism Training

The expert parallelism training pipeline (`train_ep.py`) is an optimized implementation for distributed training across multiple GPUs. It:

1. Initializes parallel processing groups
2. Distributes experts across GPUs
3. Synchronizes gradients across expert parallelism (EP) and expert data parallelism (EDP) groups
4. Handles custom gradient communication between GPUs

```mermaid
flowchart TD
    A["Input Arguments"] --> B["Initialize Distributed Training"]
    B --> C["Expert Parallel Groups"]
    B --> D["Expert Data Parallel Groups"]
    C --> E["Distribute Model Experts"]
    D --> F["Synchronize Gradients"]
    E --> G["Custom Forward/Backward"]
    G --> F
    F --> H["Model Update"]
    H --> I["Save Checkpoints"]
    
    subgraph "Expert Parallelism Architecture"
        J["EP Group 1: GPUs 0,1"]
        K["EP Group 2: GPUs 2,3"]
        L["EP Group N: GPUs 2N-2,2N-1"]
        
        J <--> K
        K <--> L
        J <--> L
    end
    
    C --> J
    C --> K
    C --> L
```

### Key Components

- **Parallel Group Initialization**: Initializes EP and EDP process groups for distributed training
- **Expert Distribution**: Assigns experts to different GPU groups
- **Custom All-to-All Communication**: Handles cross-GPU communication for expert outputs
- **Gradient Synchronization**: Custom implementation for synchronizing gradients across distributed experts
- **EP Size Configuration**: Controls number of GPUs per expert parallel group

Sources: [train_ep.py:17-159]()

## Data Preparation Pipeline

Both training implementations use the same data preparation approach:

```mermaid
flowchart LR
    A["JSONL Dataset"] --> B["Load Samples"]
    B --> C["Format Inputs & Targets"]
    C --> D["Concatenate Examples"]
    D --> E["Create TensorDataset"]
    E --> F["Split Train/Validation"]
    F --> G["Data Collator"]
    G --> H["Trainer"]
```

The data preparation process involves:

1. Loading JSONL-formatted training data
2. Tokenizing and formatting inputs and targets
3. Optional concatenation of examples to fixed sequence length
4. Creating PyTorch TensorDatasets
5. Splitting into training and validation sets

Sources: [train.py:45-57](), [train_ep.py:53-65]()

## Training Configuration

The training system uses a YAML configuration file to specify training parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| seed | Random seed for reproducibility | 42 |
| steps | Maximum training steps | 1000 |
| per_device_batch_size | Batch size per GPU | 4 |
| warmup_steps | Learning rate warmup steps | 100 |
| weight_decay | Weight decay for optimization | 0.01 |
| logging_steps | Steps between logging | 10 |
| save_steps | Steps between checkpoints | 100 |
| eval_steps | Steps between evaluations | 100 |
| gradient_accumulation_steps | Steps for gradient accumulation | 1 |
| learning_rate | Learning rate | 5e-5 |
| optim | Optimizer type | 'adamw_torch' |
| seq_length | Maximum sequence length | 2048 |
| random_concat_ratio | Ratio for random concatenation | 0.5 |
| gradient_checkpointing | Enable gradient checkpointing | true |
| ep_size | Expert parallelism group size | 1 |

Additional expert parallelism parameters are configured through the EP initialization process.

Sources: [train.py:60-85](), [train_ep.py:68-94]()

## Expert Distribution Architecture

The expert parallelism training distributes experts across GPU groups for efficient parallel processing:

```mermaid
graph TD
    subgraph "Process/GPU Distribution"
        A["Process 0: GPU 0,1"]
        B["Process 1: GPU 2,3"]
        C["Process N-1: GPU 2N-2,2N-1"]
    end
    
    subgraph "Expert Group Architecture"
        D["Expert Group 0"] 
        E["Expert Group 1"]
        F["Expert Group N-1"]
        
        D --> G["Expert 0,2,..."]
        E --> H["Expert 1,3,..."]
        F --> I["Expert N-2,N,..."]
    end
    
    A --> D
    B --> E
    C --> F
    
    subgraph "Synchronization"
        J["EP Group: Experts in same position"]
        K["EDP Group: Same Expert Group"]
        
        J --> L["all2all communication"]
        K --> M["gradient synchronization"]
    end
    
    D --> J
    E --> J
    F --> J
    D --> K
    E --> K
    F --> K
```

The expert distribution architecture allows:

1. **Expert Parallelism (EP)**: Distributes different experts across GPU groups
2. **Expert Data Parallelism (EDP)**: Synchronizes gradients for same expert group across processes
3. **Custom All-to-All Communication**: Handles routing between experts during forward/backward pass

Sources: [train_ep.py:49-51](), [train_ep.py:102-121]()

## ESFT Model Adaptation

The adaptation process converts a standard DeepseekV2 model to an ESFT-enabled model:

```mermaid
flowchart LR
    A["DeepseekV2ForCausalLM"] --> B["to_esft()"]
    B --> C["ESFT-enabled Model"]
    
    D["expert_config.json"] --> B
    
    subgraph "ESFT Adaptation"
        E["Identify Experts"]
        F["Apply Selective Freezing"]
        G["Configure Expert Routing"]
        
        E --> F
        F --> G
    end
    
    B --> E
```

The ESFT adaptation selectively enables or disables training for specific experts based on the expert configuration generated during the evaluation phase.

Sources: [train.py:93-94](), [train_ep.py:101-106]()

## Gradient Synchronization

For expert parallelism training, custom gradient synchronization is implemented:

```mermaid
sequenceDiagram
    participant Model as "Model"
    participant Accelerator as "Accelerator"
    participant Backward as "Custom Backward"
    participant AllReduce as "All-Reduce Operation"
    participant EPGroup as "EP Group"
    participant EDPGroup as "EDP Group"
    
    Model->>Accelerator: Forward Pass
    Accelerator->>Backward: Calculate Gradients
    Backward->>AllReduce: Sync Expert Gradients
    AllReduce->>EPGroup: Synchronize within EP
    AllReduce->>EDPGroup: Synchronize within EDP
    EDPGroup->>Model: Apply Synchronized Gradients
```

The custom gradient synchronization:

1. Overrides the default backward method of the accelerator
2. Identifies expert parameters requiring synchronization
3. Performs all-reduce operations across EDP groups
4. Ensures consistent gradient updates across distributed experts

Sources: [train_ep.py:132-142]()

## Checkpointing and Model Saving

Both training implementations implement model checkpointing with different approaches for distributed training:

### Standard Training
- Saves complete model and tokenizer at regular intervals
- Supports resuming from checkpoints
- Stores best model based on evaluation loss

### Expert Parallelism Training
- Coordinates checkpoint saving across processes
- Only process 0 (or processes < `ep_size`) save their portion of the model
- Handles proper resumption from distributed checkpoints

Sources: [train.py:105-112](), [train_ep.py:145-156]()

---

