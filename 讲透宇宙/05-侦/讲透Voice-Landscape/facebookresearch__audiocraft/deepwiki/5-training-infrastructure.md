<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/audiocraft · page 5 Training Infrastructure · fetched 2026-12-09 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [audiocraft/__init__.py](audiocraft/__init__.py)
- [audiocraft/optim/fsdp.py](audiocraft/optim/fsdp.py)
- [audiocraft/solvers/musicgen.py](audiocraft/solvers/musicgen.py)
- [config/solver/musicgen/default.yaml](config/solver/musicgen/default.yaml)
- [docs/WATERMARKING.md](docs/WATERMARKING.md)

</details>



This document describes the training infrastructure used in AudioCraft for training audio generation models such as MusicGen, AudioGen, MAGNeT, and JASCO. It covers the solver architecture, distributed training capabilities, optimization strategies, and data management systems that enable efficient training of large generative audio models.

For information about specific model architectures, see [Core Models](#2). For information about training datasets, see [Utilities and Tools](#7).

## Overview of Training Infrastructure

AudioCraft implements a comprehensive training infrastructure centered around solver classes that handle the training loop, optimization, distributed training, and evaluation. The infrastructure is designed to efficiently train large language models for audio generation while managing complexities like gradient accumulation, mixed precision, and distributed training.

```mermaid
flowchart TD
    A["Dora Configuration"] --> B["StandardSolver"]
    B --> C["MusicGenSolver"]
    B --> D["MagnetSolver"]
    B --> E["JascoSolver"]
    B --> F["WatermarkSolver"]
    
    G["FSDP Wrapper"] --> C
    G --> D
    G --> E
    G --> F
    
    H["DataLoaders"] --> B
    I["Optimizer/LR Scheduler"] --> B
    J["Checkpoint Manager"] --> B
    
    K["EMA (Exponential Moving Average)"] --> B
    
    style B fill:#ddd,stroke:#000
    style G fill:#ddd,stroke:#000
```

Sources: [audiocraft/solvers/musicgen.py:32-102](), [docs/WATERMARKING.md:18-21](), [audiocraft/optim/fsdp.py:52-117]()

## Solver Architecture

The training infrastructure is built around the concept of "solvers" which manage the training process for different model types.

### StandardSolver

The `StandardSolver` serves as the base class for all model-specific solvers. It implements common functionality such as:

- Training and evaluation loops
- Checkpoint saving and loading
- Logging and metrics tracking
- Optimization setup
- Distributed training coordination

### Model-Specific Solvers

AudioCraft provides specialized solvers for each model type:

- **MusicGenSolver**: Training system for text-to-music generation models
- **MagnetSolver**: For MAGNeT non-autoregressive text-to-audio models
- **JascoSolver**: For JASCO models with fine-grained control capabilities
- **WatermarkSolver**: For AudioSeal watermarking models

Each solver extends the base solver with model-specific training logic, loss functions, and data processing.

```mermaid
classDiagram
    class StandardSolver {
        +initialize_optimization()
        +build_model()
        +build_dataloaders()
        +train()
        +evaluate()
        +log_progress()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class MusicGenSolver {
        +run_step()
        +generate_audio()
        +evaluate_audio_generation()
        +_compute_cross_entropy()
    }
    
    class MagnetSolver {
        +specific_methods()
    }
    
    class JascoSolver {
        +specific_methods()
    }
    
    class WatermarkSolver {
        +specific_methods()
    }
    
    StandardSolver <|-- MusicGenSolver
    StandardSolver <|-- MagnetSolver
    StandardSolver <|-- JascoSolver
    StandardSolver <|-- WatermarkSolver
```

Sources: [audiocraft/solvers/musicgen.py:32-35](), [audiocraft/__init__.py:10-21](), [CHANGELOG.md:17-17]()

## Configuration System

AudioCraft uses the Dora framework for configuration management. Each solver and its components are configured through YAML files.

### Configuration Files

Configurations are defined in YAML files in the `config/` directory, structured hierarchically:

- Base configurations: `config/solver/default.yaml`
- Model-specific configurations: `config/solver/musicgen/default.yaml`
- Specialized configurations: `config/solver/watermark/robustness.yaml`

### Key Configuration Parameters

Key parameters for training infrastructure include:

| Parameter | Description | Location |
|-----------|-------------|----------|
| `optim.epochs` | Total number of training epochs | solver config |
| `optim.updates_per_epoch` | Updates per epoch | solver config |
| `optim.lr` | Learning rate | solver config |
| `optim.max_norm` | Gradient clipping norm | solver config |
| `fsdp.use` | Enable FSDP distributed training | solver config |
| `fsdp.sharding_strategy` | FSDP sharding strategy | solver config |
| `autocast` | Enable mixed precision | solver config |
| `dataset.batch_size` | Batch size for training | solver config |
| `cache.path` | Path for caching training data | solver config |

For example, a typical configuration for MusicGen includes:

```yaml
optim:
  epochs: 200
  updates_per_epoch: 2000
  lr: 1e-4
  optimizer: adamw
  max_norm: 1.0
```

Sources: [config/solver/musicgen/default.yaml:118-129](), [audiocraft/solvers/musicgen.py:39-47]()

## Distributed Training with FSDP

AudioCraft uses PyTorch's Fully Sharded Data Parallel (FSDP) system for efficient distributed training of large models across multiple GPUs.

### FSDP Overview

FSDP is a distributed training technique that shards model parameters, gradients, and optimizer states across data-parallel workers, enabling training of larger models with lower memory requirements per GPU.

```mermaid
flowchart LR
    subgraph "GPU 0"
        A["Model Shard 1"]
    end
    
    subgraph "GPU 1"
        B["Model Shard 2"]
    end
    
    subgraph "GPU 2"
        C["Model Shard 3"]
    end
    
    subgraph "GPU 3"
        D["Model Shard 4"]
    end
    
    A <--> B
    A <--> C
    A <--> D
    B <--> C
    B <--> D
    C <--> D
```

### FSDP Implementation in AudioCraft

AudioCraft provides a wrapper function `wrap_with_fsdp` that handles the complexity of setting up FSDP:

- Defines mixed precision configurations
- Supports different sharding strategies
- Handles module wrapping policies
- Fixes issues with state dict loading and saving

Key FSDP options include:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `param_dtype` | Data type for parameters | float32, float16, bfloat16 |
| `reduce_dtype` | Data type for gradient reduction | float32, float16, bfloat16 |
| `sharding_strategy` | How to shard the model | no_shard, shard_grad_op, full_shard |
| `per_block` | Whether to wrap at module level | true, false |

Sources: [audiocraft/optim/fsdp.py:52-117](), [audiocraft/solvers/musicgen.py:114-118](), [audiocraft/optim/fsdp.py:77-108]()

## Training Pipeline

The training pipeline in AudioCraft manages the entire process from data loading to model evaluation.

```mermaid
flowchart TD
    A["Configuration"] --> B["Solver Initialization"]
    B --> C["Model Building"]
    C --> D["Data Loading"]
    D --> E["Optimization Setup"]
    
    subgraph "Training Loop"
        F["Forward Pass"] --> G["Loss Calculation"]
        G --> H["Backward Pass"]
        H --> I["Gradient Clipping"]
        I --> J["Optimizer Step"]
        J --> K["LR Scheduler Step"]
        K --> L["EMA Update"]
        L --> M["Checkpoint Saving"]
        M --> F
    end
    
    E --> F
    
    F --> N["Periodic Evaluation"]
    N --> O["Audio Generation"]
    O --> P["Metrics Computation"]
    P --> F
```

### Training Stages

The AudioCraft training pipeline includes several stages:

1. **Model Building**: Creating the model architecture (e.g., MusicGen, JASCO)
2. **Dataloader Creation**: Setting up dataset loaders with appropriate configurations
3. **Optimization Setup**: Configuring optimizers, learning rate schedulers, and mixed precision
4. **Training Loop**: Executing forward and backward passes with loss computation
5. **Evaluation**: Periodically evaluating the model on validation data
6. **Generation**: Generating audio samples to monitor training progress
7. **Checkpointing**: Saving model state for resumption and deployment

### Optimization Strategies

AudioCraft implements several optimization strategies:

- **Mixed Precision Training**: Using lower precision (float16/bfloat16) to accelerate training and reduce memory usage
- **Gradient Clipping**: Preventing exploding gradients with norm-based clipping
- **Exponential Moving Average (EMA)**: Maintaining a moving average of model weights for better stability
- **Learning Rate Scheduling**: Supporting various LR scheduling strategies

Sources: [audiocraft/solvers/musicgen.py:114-139](), [audiocraft/solvers/musicgen.py:362-442](), [config/solver/musicgen/default.yaml:118-131]()

## Data Loading and Caching

AudioCraft implements efficient data loading and caching mechanisms to optimize training performance.

### Data Loading

The system uses PyTorch's DataLoader with custom datasets:
- `AudioDataset`: Base class for audio datasets
- `MusicDataset`: Specialized dataset for music data with metadata

### Batch Caching

To improve efficiency, AudioCraft implements batch caching:

```mermaid
flowchart TD
    A["Data Source"] --> B{"Cache Enabled?"}
    B -->|"Yes (First Run)"| C["CachedBatchWriter"]
    B -->|"No"| D["Standard DataLoader"]
    C --> E["Disk Cache"]
    E --> F["CachedBatchLoader"]
    B -->|"Yes (Subsequent Runs)"| F
    F --> G["Training Process"]
    D --> G
```

The caching system works in two modes:
1. **Write Mode**: Processes data once and saves to disk
2. **Read Mode**: Reads pre-processed batches from disk, avoiding repeated computation

This approach is particularly useful for:
- Computationally expensive preprocessing (e.g., audio encoding)
- Repeated training runs on the same data
- Fine-tuning experiments

Key configuration parameters for caching:

| Parameter | Description |
|-----------|-------------|
| `cache.path` | Path to store cached batches |
| `cache.write` | Whether to write cache (True) or read from cache (False) |
| `cache.write_shard` | Shard index for parallel cache writing |
| `cache.write_num_shards` | Total number of shards for parallel cache writing |

Sources: [audiocraft/solvers/musicgen.py:50-63](), [audiocraft/solvers/musicgen.py:253-361](), [config/solver/musicgen/default.yaml:31-35]()

## Example Training Command

To train a model using this infrastructure, you would use the Dora framework with appropriate configuration:

```bash
dora run solver=musicgen/default dset=audio/my_dataset
```

For distributed training with FSDP:

```bash
dora run solver=musicgen/default dset=audio/my_dataset fsdp.use=true fsdp.sharding_strategy=shard_grad_op
```

Sources: [docs/WATERMARKING.md:27-34]()

---

