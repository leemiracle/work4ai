<!-- source: DeepWiki mcp.deepwiki.com · repo DLLXW/baby-llama2-chinese · page 4 Model Training · fetched 2026-11-26 -->

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pretrain.py](pretrain.py)
- [sft.py](sft.py)

</details>



This page provides a detailed overview of the model training process in the Baby-Llama2-Chinese project. It covers both pre-training and supervised fine-tuning workflows, explaining the implementations, configurations, and optimizations used to train Chinese language models. For information about data preparation before training, see [Data Processing](#3).

## Introduction to Training Workflow

Baby-Llama2-Chinese implements a two-stage training approach:

1. **Pre-training**: Training the model from scratch on a large corpus of Chinese text data to learn general language patterns and knowledge
2. **Supervised Fine-tuning (SFT)**: Adapting the pre-trained model to follow instructions and generate helpful responses using curated instruction-response pairs

The system supports training on both single and multiple GPUs through PyTorch's Distributed Data Parallel (DDP) framework.

```mermaid
flowchart TD
    subgraph "Pre-training"
        A["Pre-training Data (bin format)"] --> B["PretrainDataset"]
        B --> C["DataLoader"]
        C --> D["Transformer Model"]
        D --> E["Next Token Prediction Loss"]
        E --> F["Optimizer Update"]
        F --> G["Save Checkpoints"]
    end
    
    subgraph "Supervised Fine-tuning"
        H["SFT Data (CSV format)"] --> I["SFTDataset"]
        I --> J["DataLoader"]
        G --> K["Load Pre-trained Model"]
        J --> K
        K --> L["Masked Loss (only on responses)"]
        L --> M["Optimizer Update"]
        M --> N["Fine-tuned Model"]
    end
```

Sources: [pretrain.py:299-301](), [sft.py:293]()

## Pre-training Process

The pre-training process trains a transformer model from scratch using next-token prediction on a large corpus of Chinese text data. This enables the model to learn language patterns, grammar, and factual knowledge embedded in the training data.

### Pre-training Configuration

The pre-training configuration includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_seq_len | Maximum sequence length | 512 or 1024 |
| dim | Model dimension size | 512 or 1024 |
| n_layers | Number of transformer layers | 8 or 12 |
| n_heads | Number of attention heads | 8 |
| batch_size | Batch size per GPU | 32 |
| learning_rate | Maximum learning rate | 3e-4 |
| weight_decay | AdamW weight decay | 1e-1 |
| grad_clip | Gradient clipping threshold | 1.0 |
| max_epoch | Maximum training epochs | 1 |

Sources: [pretrain.py:174-191]()

### Pre-training Data Pipeline

```mermaid
flowchart LR
    A["Binary Data Files"] --> B["PretrainDataset"]
    B --> C["Distributed Sampler (if DDP)"]
    C --> D["DataLoader"]
    D --> E["Transformer Model"]
    E --> F["Next Token Prediction Loss"]
```

The pre-training data pipeline loads tokenized data from binary files into memory-mapped arrays for efficient processing. This approach allows the system to handle large datasets without loading everything into memory at once.

Sources: [pretrain.py:273-291]()

### Training Loop Implementation

The training loop in pre-training follows these steps:

1. **Batch Preparation**: Load data batches from the DataLoader
2. **Forward Pass**: Process input sequences through the transformer model
3. **Loss Calculation**: Calculate the next token prediction loss
4. **Backward Pass**: Compute gradients with respect to the loss
5. **Optimization**: Update model parameters using the AdamW optimizer
6. **Checkpointing**: Save model checkpoints at regular intervals

```mermaid
flowchart TD
    A["Start Training"] --> B["For each epoch"]
    B --> C["For each batch"]
    C --> D["Move data to GPU"]
    D --> E["Calculate learning rate"]
    E --> F["Forward pass"]
    F --> G["Calculate loss"]
    G --> H["Backward pass"]
    H --> I["Gradient accumulation check"]
    I -->|Yes| J["Clip gradients"]
    J --> K["Optimizer step"]
    K --> L["Zero gradients"]
    I -->|No| C
    C --> M["Save checkpoint"]
    M --> B
    B --> N["End Training"]
```

Sources: [pretrain.py:49-106]()

### Learning Rate Scheduling

The pre-training process uses a learning rate schedule consisting of:

1. Linear warmup for the first `warmup_iters` iterations
2. Cosine decay from the peak learning rate to the minimum learning rate

```mermaid
flowchart LR
    A["Current Iteration"] --> B{"< warmup_iters?"}
    B -->|Yes| C["Linear Warmup"]
    B -->|No| D{"> lr_decay_iters?"}
    D -->|Yes| E["Return min_lr"]
    D -->|No| F["Cosine Decay"]
    C --> G["Calculate LR"]
    F --> G
    E --> G
```

Sources: [pretrain.py:36-47]()

### Distributed Training

The codebase supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel (DDP). This allows efficient scaling of training to multiple GPUs and machines.

```mermaid
flowchart TD
    A["Initialize Process Group"] --> B["Set up DDP Environment"]
    B --> C["Create Model"]
    C --> D["Move Model to GPU"]
    D --> E["Wrap Model in DDP"]
    E --> F["Initialize Distributed Sampler"]
    F --> G["Training Loop"]
    G --> H["Synchronize Gradients"]
    H --> I["Update Model Parameters"]
```

Key DDP features implemented:
- Process group initialization with NCCL backend for NVIDIA GPUs
- Distributed samplers to ensure each GPU processes different data
- Gradient synchronization across devices

Sources: [pretrain.py:225-246](), [pretrain.py:313-319]()

## Supervised Fine-tuning Process

Supervised fine-tuning adapts the pre-trained model to follow instructions and generate helpful responses using instruction-response pairs.

### SFT Configuration

The SFT configuration includes:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| max_seq_len | Maximum sequence length | 512 |
| learning_rate | Maximum learning rate | 2e-5 |
| weight_decay | AdamW weight decay | 1e-4 |
| max_epoch | Maximum training epochs | 2 |
| batch_size | Batch size per GPU | 32 |

Sources: [sft.py:166-185]()

### SFT Data Structure

The SFT data is structured as instruction-response pairs in CSV format. The model is trained to predict the response given the instruction.

```mermaid
flowchart TD
    A["CSV Data (prompt, answer)"] --> B["SFTDataset"]
    B --> C["Tokenization"]
    C --> D["Format Data as:
    [prompt tokens]<bos>[answer tokens]<eos>"]
    D --> E["Create Loss Mask
    0 for prompt, 1 for answer"]
    E --> F["Return Input Tokens, Target Tokens, and Loss Mask"]
```

Sources: [sft.py:257-273]()

### Loss Masking

A key difference in SFT is the use of loss masking, where the loss is only calculated on the response tokens, not the instruction tokens. This focuses the training on generating good responses rather than predicting the instructions.

```mermaid
flowchart LR
    A["Model Output Logits"] --> B["Cross Entropy Loss"]
    C["Loss Mask"] --> D["Apply Mask to Loss"]
    B --> D
    D --> E["Calculate Final Loss"]
```

Sources: [sft.py:68-70]()

### Loading Pre-trained Weights

The SFT process starts by loading weights from a pre-trained model checkpoint before fine-tuning.

```mermaid
flowchart TD
    A["Initialize Model Architecture"] --> B["Load Pre-trained Weights"]
    B --> C["Move Model to GPU"]
    C --> D["Configure Optimizer"]
    D --> E["Begin Fine-tuning"]
```

Sources: [sft.py:293]()

## Optimization Techniques

Both pre-training and SFT employ several optimization techniques to improve training efficiency and model performance:

### Mixed Precision Training

The system uses mixed precision training with float16 to reduce memory usage and increase training speed. A GradScaler is used to prevent underflow issues.

```mermaid
flowchart TD
    A["Model Forward Pass (fp16)"] --> B["Calculate Loss"]
    B --> C["Scale Loss"]
    C --> D["Backward Pass"]
    D --> E["Unscale Gradients"]
    E --> F["Clip Gradients"]
    F --> G["Optimizer Step"]
    G --> H["Update Scaler"]
```

Sources: [pretrain.py:305](), [sft.py:296]()

### Gradient Accumulation

Gradient accumulation is implemented to simulate larger batch sizes on limited GPU memory by accumulating gradients over multiple forward and backward passes before updating the model.

```mermaid
flowchart TD
    A["Process Batch"] --> B["Forward Pass"]
    B --> C["Calculate Loss"]
    C --> D["Scale Loss by 1/accumulation_steps"]
    D --> E["Backward Pass"]
    E --> F{"Accumulated enough steps?"}
    F -->|No| A
    F -->|Yes| G["Optimizer Step"]
    G --> H["Zero Gradients"]
    H --> A
```

Sources: [pretrain.py:73-82]()

### Gradient Clipping

Gradient clipping is used to prevent exploding gradients, especially important during the early stages of pre-training.

Sources: [pretrain.py:75-77](), [sft.py:78-80]()

## Model Checkpointing

Both pre-training and SFT save model checkpoints at regular intervals and at the end of each epoch.

```mermaid
flowchart TD
    A["Training Loop"] --> B{"Regular Checkpoint?"}
    B -->|Yes| C["Save Model State"]
    B -->|No| D{"End of Epoch?"}
    D -->|Yes| E["Save Epoch Checkpoint"]
    D -->|No| A
    C --> A
    E --> A
```

Pre-training saves checkpoints both at regular intervals (controlled by the `save_interval` parameter) and at the end of each epoch. SFT primarily saves checkpoints at the end of each epoch.

Sources: [pretrain.py:96-105](), [pretrain.py:327-331](), [sft.py:319-323]()

## Summary

The Baby-Llama2-Chinese training system implements a comprehensive two-stage approach:

1. **Pre-training** builds a foundation model with general Chinese language understanding
2. **Supervised Fine-tuning** adapts the model to follow instructions and generate helpful responses

The system incorporates modern training optimizations including:
- Distributed training with DDP
- Mixed precision training
- Learning rate scheduling with warmup and decay
- Gradient accumulation and clipping

This approach allows for training effective Chinese language models even with limited computational resources.

---

