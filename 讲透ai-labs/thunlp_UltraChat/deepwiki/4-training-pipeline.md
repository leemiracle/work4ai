<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/UltraChat · page 4 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train/requirements.txt](train/requirements.txt)
- [train/train_bm.py](train/train_bm.py)

</details>



This document provides an in-depth overview of the training pipeline used for the UltraLM models in the UltraChat project. The training pipeline is responsible for fine-tuning large language models (specifically LLaMA-based models) on the UltraChat dataset to create the UltraLM model family. For information about the UltraChat dataset itself, see [UltraChat Dataset](#2), and for details about the resulting models, see [UltraLM Models](#3).

## Overview

The UltraChat training pipeline employs distributed training using BMTrain (bmt) to efficiently fine-tune large language models. The pipeline is designed to handle large-scale training with support for gradient accumulation, learning rate scheduling, and model checkpointing.

```mermaid
graph TD
    A["UltraChat Dataset"] --> B["Training Pipeline"]
    B --> C["UltraLM Models"]
    
    subgraph "Training Pipeline Components"
        D["BMTrain<br>Distributed Training"]
        E["LlamaForCausalLM<br>Base Model"]
        F["PromptIterableDataset<br>Data Processing"]
        G["AdamOffloadOptimizer<br>Optimization"]
        H["LR Schedulers<br>Learning Rate Control"]
        I["Monitoring<br>WandB / Tensorboard"]
    end
    
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```

Sources: [train/train_bm.py:1-240]()

## Key Components

The training pipeline consists of several key components that work together to enable efficient training of large language models:

### 1. Model and Tokenizer Initialization

The pipeline loads a pre-trained LlamaForCausalLM model and corresponding tokenizer, then wraps the model with BMTrain for distributed training.

```mermaid
graph LR
    A["LlamaForCausalLM"] -->|"Load from<br>Hugging Face"| B["Base Model"]
    C["LlamaTokenizer"] -->|"Load from<br>Hugging Face"| D["Tokenizer"]
    D -->|"Add Pad Token"| E["Modified Tokenizer"]
    B -->|"Resize Token<br>Embeddings"| F["Resized Model"]
    F -->|"Wrap with<br>BMTrainModelWrapper"| G["Distributed Model"]
    
    subgraph "get_model_tokenizer()"
        B
        D
        E
        F
        G
    end
```

Sources: [train/train_bm.py:14-20]()

### 2. Optimization Strategy

The pipeline uses BMTrain's `AdamOffloadOptimizer` to handle optimizer states efficiently, which is especially important for large models. Multiple learning rate schedulers are supported, including linear, cosine, and Noam scheduling with configurable warmup periods.

```mermaid
graph TD
    A["Model Parameters"] --> B["AdamOffloadOptimizer"]
    B --> C["Learning Rate Scheduler"]
    
    C -->|"lr_decay_style=linear"| D["Linear Scheduler"]
    C -->|"lr_decay_style=cosine"| E["Cosine Scheduler"]
    C -->|"lr_decay_style=noam"| F["Noam Scheduler"]
    
    subgraph "Optimization Components"
        B
        C
        D
        E
        F
    end
    
    G["start_lr (--lr)"] --> D & E & F
    H["warmup_ratio"] --> D & E & F
    I["end_iter (--lr_decay_iters)"] --> D & E & F
```

Sources: [train/train_bm.py:22-62](), [train/train_bm.py:93-94]()

### 3. Distributed Training Setup

BMTrain is initialized with Zero-level optimization (ZeRO level 3) to reduce memory footprint during training:

| Configuration Parameter | Description |
|------------------------|-------------|
| `seed` | Random seed for reproducibility |
| `zero_level` | ZeRO optimization level (3 = most memory efficient) |

Sources: [train/train_bm.py:76-79]()

### 4. Dataset Handling

The UltraChat dataset is loaded and processed using a `PromptIterableDataset`, which handles tokenization and sequence preparation:

```mermaid
graph TD
    A["Raw Dataset JSON"] -->|"load_raw_data()"| B["Original Dataset"]
    B -->|"Random Shuffling"| C["Shuffled Dataset"]
    C -->|"Data Partitioning<br>for Distributed Training"| D["Per-GPU Dataset Partition"]
    D -->|"PromptIterableDataset"| E["Tokenized Dataset"]
    E -->|"DataLoader<br>with Collator"| F["Batched Dataset"]
    
    subgraph "Dataset Processing"
        B
        C
        D
        E
        F
    end
```

Key dataset parameters:
- `max_seq_length`: Maximum sequence length for model input
- `teacher_forcing`: Whether to use teacher forcing during training
- `truncate_method`: Method for truncating sequences ("tail" in this implementation)

Sources: [train/train_bm.py:98-118]()

### 5. Training Loop

The training loop iterates through epochs and batches, handling forward and backward passes, gradient accumulation, and optimization steps:

```mermaid
sequenceDiagram
    participant Epoch
    participant Batch
    participant Model
    participant Optimizer
    
    Epoch->>Epoch: Shuffle dataset
    Epoch->>Epoch: Partition data for GPUs
    Epoch->>Batch: Process batch
    loop Each Batch
        Batch->>Model: Forward pass
        Model->>Batch: Return loss
        Batch->>Optimizer: Backward pass
        Note over Batch,Optimizer: Accumulate gradients if needed
        alt Every gradient_accumulation_steps
            Optimizer->>Optimizer: Clip gradients
            Optimizer->>Optimizer: Step
            Optimizer->>Optimizer: Zero gradients
        end
        Batch->>Batch: Update progress
        Batch->>Batch: Log metrics
        alt Every save_step
            Batch->>Batch: Save checkpoint
        end
    end
```

Sources: [train/train_bm.py:109-188]()

## Monitoring and Checkpointing

The training pipeline supports two monitoring options:

1. **Weights & Biases (wandb)**: For experiment tracking and visualization
2. **TensorBoard**: For local monitoring and visualization

Metrics logged include:
- Loss value
- Average loss
- Learning rate
- Training time

Checkpoints are saved at regular intervals (defined by `save_step`), storing:
- Model weights
- Optimizer state
- Learning rate scheduler state

Sources: [train/train_bm.py:81-91](), [train/train_bm.py:155-186]()

## Configuration Parameters

The training pipeline is highly configurable via command-line arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--lr` | 1e-5 | Learning rate |
| `--model` | 'llama' | Base model type |
| `--model_name_or_path` | '/path/to/huggingface/llama' | Path to model weights |
| `--epochs` | 3 | Number of training epochs |
| `--max_seq_length` | 2048 | Maximum sequence length |
| `--batch_size_per_device` | 2 | Batch size per GPU |
| `--gradient_accumulation_steps` | 1 | Number of steps for gradient accumulation |
| `--clip-grad` | 1.0 | Gradient clipping value |
| `--weight-decay` | 0.0 | Weight decay rate |
| `--warmup-ratio` | 0.03 | Portion of training steps for warmup |
| `--lr-decay-style` | "cosine" | Learning rate schedule type |
| `--train-iters` | 2000000 | Total training iterations |
| `--logging_step` | 100 | Steps between logging |
| `--save_step` | 50000 | Steps between model checkpoints |

Sources: [train/train_bm.py:194-240]()

## Technical Requirements

The training pipeline has the following dependencies:

| Dependency | Version |
|------------|---------|
| bmtrain | 0.2.1 |
| torch | 1.13.1 |
| transformers | 4.28.1 |
| tqdm | * |
| wandb | * |
| scikit_learn | 1.0 |

Sources: [train/requirements.txt:1-6]()

## Complete Training Workflow

The following diagram illustrates the complete workflow of the training pipeline, from initialization to model production:

```mermaid
flowchart TD
    A["Parse Command-Line Arguments"] --> B["Initialize BMTrain"]
    B --> C["Setup Monitoring (WandB/TensorBoard)"]
    C --> D["Load Model and Tokenizer"]
    D --> E["Setup Optimizer and LR Scheduler"]
    E --> F["Load and Process Dataset"]
    
    F --> G["Training Loop"]
    
    subgraph "Training Loop"
        H["Shuffle Data"] --> I["Partition Data for GPUs"]
        I --> J["Create PromptIterableDataset"]
        J --> K["Create DataLoader"]
        K --> L["Process Batches"]
        
        subgraph "Batch Processing"
            M["Forward Pass"] --> N["Calculate Loss"]
            N --> O["Backward Pass"]
            O --> P["Gradient Accumulation"]
            P --> Q["Gradient Clipping"]
            Q --> R["Optimizer Step"]
            R --> S["Zero Gradients"]
            S --> T["Log Metrics"]
            T --> U["Save Checkpoint"]
        end
        
        L --> V["Check Training Completion"]
        V -->|"Not Complete"| H
        V -->|"Complete"| W["Save Final Model"]
    end
    
    G --> X["UltraLM Model"]
```

Sources: [train/train_bm.py:73-191]()

This training pipeline is the core process that transforms the UltraChat dataset into the UltraLM models, leveraging modern distributed training techniques to efficiently handle large language models.

---

