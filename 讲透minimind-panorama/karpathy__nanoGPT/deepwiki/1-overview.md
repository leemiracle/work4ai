<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive introduction to nanoGPT, a minimalist implementation of the GPT (Generative Pre-trained Transformer) architecture designed for training and fine-tuning medium-sized language models. This overview covers the repository's purpose, architecture, and key components, providing a foundation for understanding how the system works.

For detailed installation instructions, see [Installation and Requirements](#1.1). For a breakdown of the repository structure, see [Repository Structure](#1.2).

## Purpose and Design Philosophy

nanoGPT is a rewrite of [minGPT](https://github.com/karpathy/minGPT) that prioritizes performance over educational value. It provides a streamlined, efficient codebase for training transformer-based language models with minimal complexity. The core implementation consists of approximately 600 lines of code split between the model definition and training loop.

Key design principles:
- Simplicity and readability over abstraction
- Efficiency in training and inference
- Flexibility to scale from small experiments to large model training
- Easy customization for different use cases

With nanoGPT, users can train models from scratch on custom datasets, reproduce OpenAI's GPT-2 results, or fine-tune existing checkpoints on new data.

Sources: [README.md:1-10]()

## System Architecture

nanoGPT comprises several core components that work together to implement the complete lifecycle of language model development, from data preparation to text generation.

```mermaid
graph TD
    A["train.py"] -->|uses| B["model.py"]
    C["sample.py"] -->|uses| B
    D["bench.py"] -->|benchmarks| B
    
    E["Configuration Files"] -->|configure| A
    E -->|configure| C
    E -->|configure| D
    
    F["Data Preparation Scripts"] -->|create| G[("Training Data\n(train.bin, val.bin)")]
    G -->|consumed by| A
    
    A -->|produces| H[("Model Checkpoints\n(ckpt.pt)")]
    H -->|loaded by| C
    H -->|loaded by| D
    
    subgraph "Core Components"
        A
        B
        C
        D
    end
```

**Diagram: nanoGPT System Architecture**

The architecture follows a modular design where:
- `model.py` defines the GPT architecture
- `train.py` implements the training loop
- `sample.py` handles text generation
- `bench.py` provides benchmarking capabilities
- Configuration files specify parameters for training and generation
- Data preparation scripts process raw data into tokenized binary files

Sources: [README.md:6-7](), [README.md:102-109](), [README.md:187-196](), [README.md:199-202]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Data Preparation"
        A["Raw Text Data"] -->|"prepare.py"| B[("Tokenized Data\n(train.bin, val.bin)")]
    end
    
    subgraph "Training"
        C["Configuration"] -->|parameters| D["train.py"]
        B -->|loaded in batches| D
        D -->|produces| E[("Model Checkpoint\n(ckpt.pt)")]
    end
    
    subgraph "Inference"
        F["Text Prompt"] -->|input| G["sample.py"]
        E -->|loaded by| G
        G -->|generates| H["Generated Text"]
    end
    
    subgraph "Evaluation"
        E -->|loaded by| I["bench.py"]
        I -->|measures| J["Performance Metrics"]
    end
```

**Diagram: nanoGPT Data Flow**

This diagram illustrates how data flows through the nanoGPT system:
1. Raw text data is processed and tokenized into binary files
2. The training script loads data in batches and trains the model
3. The model checkpoints are saved periodically during training
4. The sample script loads a checkpoint and generates text from prompts
5. The bench script evaluates model performance

Sources: [README.md:30-48](), [README.md:102-126](), [README.md:187-196]()

## GPT Model Architecture

The model implementation follows the architecture described in the GPT-2 paper, with a transformer-based design:

```mermaid
classDiagram
    class GPTConfig {
        +block_size: int
        +vocab_size: int
        +n_layer: int
        +n_head: int
        +n_embd: int
        +dropout: float
        +bias: bool
    }
    
    class GPT {
        +config: GPTConfig
        +transformer: nn.Module
        +lm_head: nn.Linear
        +forward(idx, targets)
        +generate(idx, max_new_tokens)
        +configure_optimizers()
    }
    
    class Block {
        +ln_1: LayerNorm
        +ln_2: LayerNorm
        +attn: CausalSelfAttention
        +mlp: MLP
        +forward(x)
    }
    
    class CausalSelfAttention {
        +c_attn: nn.Linear
        +c_proj: nn.Linear
        +attn_dropout: nn.Dropout
        +resid_dropout: nn.Dropout
        +forward(x)
    }
    
    class MLP {
        +c_fc: nn.Linear
        +c_proj: nn.Linear
        +dropout: nn.Dropout
        +forward(x)
    }
    
    GPT -- GPTConfig : configured by
    GPT *-- "n_layer" Block : contains
    Block *-- CausalSelfAttention : has
    Block *-- MLP : has
```

**Diagram: GPT Model Class Structure**

The model structure consists of:
- `GPTConfig`: Stores configuration parameters like vocabulary size, context length, etc.
- `GPT`: The main model class that contains the transformer blocks and language model head
- `Block`: Individual transformer blocks with attention and MLP components
- `CausalSelfAttention`: Implements causal self-attention mechanism
- `MLP`: Implements the position-wise feed-forward network

For more details on the model architecture, see [Model Architecture](#2).

Sources: [README.md:6]()

## Training Workflow

```mermaid
flowchart TD
    A["Data Preparation"] --> B["Model Configuration"]
    B --> C["Training Initialization"]
    C --> D["Training Loop"]
    D --> E["Model Evaluation"]
    E -->|Validation Loss Improved| F["Save Checkpoint"]
    E -->|Continue Training| D
    
    subgraph "Training Steps"
        G["Get Batch"] --> H["Forward Pass"]
        H --> I["Calculate Loss"]
        I --> J["Backward Pass"]
        J --> K["Optimizer Step"]
        K --> G
    end
    
    D -.-> G
```

**Diagram: nanoGPT Training Workflow**

The training workflow involves:
1. Preparing data and configuring the model
2. Initializing the model, optimizer, and data loader
3. Running the training loop:
   - Fetching batches of data
   - Performing forward and backward passes
   - Updating model parameters
4. Evaluating model performance on validation data
5. Saving checkpoints of the best models

For a detailed explanation of the training process, see [Training System](#3).

Sources: [README.md:102-126]()

## Capabilities and Use Cases

nanoGPT supports several common use cases for language model development:

1. **Training from scratch**: Train new models on custom datasets
   ```bash
   python train.py config/train_shakespeare_char.py
   ```

2. **Reproducing GPT-2**: Recreate OpenAI's GPT-2 models on OpenWebText
   ```bash
   torchrun --standalone --nproc_per_node=8 train.py config/train_gpt2.py
   ```

3. **Fine-tuning**: Adapt pre-trained models to new domains
   ```bash
   python train.py config/finetune_shakespeare.py
   ```

4. **Text generation**: Generate text using trained models
   ```bash
   python sample.py --out_dir=out-shakespeare
   ```

5. **Benchmarking**: Measure model performance
   ```bash
   python bench.py
   ```

The system is designed to scale from small experiments on CPUs or single GPUs to large distributed training runs on multiple GPU nodes.

| Model Size | Parameters | Example Training Setup | Typical Use Case |
|------------|------------|------------------------|------------------|
| Tiny       | <10M       | CPU or single GPU      | Debugging, experimentation |
| Small      | 10-100M    | Single GPU             | Education, small-scale research |
| Medium     | 100M-1B    | Multi-GPU single node  | Research, production prototype |
| Large      | 1B+        | Multi-node             | Production, advanced research |

For detailed instructions on using nanoGPT, see [Using nanoGPT](#5).

Sources: [README.md:30-48](), [README.md:100-126](), [README.md:152-183](), [README.md:187-196]()

## System Requirements

nanoGPT is built on PyTorch and requires several dependencies:
- PyTorch
- NumPy
- Transformers (for loading pre-trained OpenAI GPT-2 checkpoints)
- Datasets (for downloading and preprocessing data)
- Tiktoken (for OpenAI's BPE tokenization)
- Wandb (optional, for logging)
- Tqdm (for progress bars)

The hardware requirements vary depending on the model size:
- Small models can run on CPU or a single GPU
- Medium models typically require one or more high-end GPUs
- Larger models benefit from distributed training across multiple GPU nodes

For details on installation and hardware requirements, see [Installation and Requirements](#1.1).

Sources: [README.md:12-27](), [README.md:75-98]()

---

