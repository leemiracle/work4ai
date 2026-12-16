<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 5 Command Line Interface and Training · fetched 2026-11-24 -->

# Command Line Interface and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bit_common.py](bit_common.py)
- [bit_hyperrule.py](bit_hyperrule.py)

</details>



This document covers the unified command-line interface for training BiT models across all three framework implementations (TensorFlow 2, PyTorch, and JAX/Flax). It explains the common argument structure, hyperparameter configuration system, and training workflow orchestration.

For information about the specific framework implementations that power this CLI, see [Framework Implementations](#3). For details about the shared utilities and argument parsing, see [Utilities and Common Components](#7).

## Unified Command Structure

The Big Transfer repository provides a consistent command-line interface across all three supported frameworks through the module execution pattern `python3 -m bit_{framework}.train`. Each framework implementation shares the same argument parser and core training orchestration logic while maintaining framework-specific model loading and training loops.

### Command Line Interface Architecture

```mermaid
graph TD
    User["User Command"]
    CLI_Parser["argparser() in bit_common.py"]
    HyperRule["bit_hyperrule.py"]
    Logger["setup_logger() in bit_common.py"]
    
    subgraph "Framework Modules"
        TF2_Train["bit_tf2.train"]
        PyTorch_Train["bit_pytorch.train"] 
        JAX_Train["bit_jax.train"]
    end
    
    subgraph "Common Arguments"
        Name["--name"]
        Model["--model"]
        LogDir["--logdir"]
        Dataset["--dataset"]
        Batch["--batch"]
        BaseLR["--base_lr"]
        EvalEvery["--eval_every"]
        ExamplesPerClass["--examples_per_class"]
    end
    
    User --> CLI_Parser
    CLI_Parser --> Name
    CLI_Parser --> Model
    CLI_Parser --> LogDir
    CLI_Parser --> Dataset
    CLI_Parser --> Batch
    CLI_Parser --> BaseLR
    CLI_Parser --> EvalEvery
    CLI_Parser --> ExamplesPerClass
    
    CLI_Parser --> HyperRule
    CLI_Parser --> Logger
    
    HyperRule --> TF2_Train
    HyperRule --> PyTorch_Train
    HyperRule --> JAX_Train
    
    Logger --> TF2_Train
    Logger --> PyTorch_Train
    Logger --> JAX_Train
```

Sources: [bit_common.py:26-55](), [README.md:42-52]()

## Core Command Arguments

The shared argument parser in `bit_common.py` defines the standard interface used across all framework implementations:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--name` | string | Yes | Run identifier for monitoring and checkpointing |
| `--model` | choice | Yes | Model variant (e.g., BiT-M-R50x1, BiT-M-R101x3) |
| `--logdir` | string | Yes | Directory for training logs and checkpoints |
| `--dataset` | choice | Yes | Dataset name from supported options |
| `--batch` | int | No | Batch size (default: 512) |
| `--base_lr` | float | No | Base learning rate (default: 0.003) |
| `--examples_per_class` | int | No | Few-shot learning sample limit |
| `--batch_split` | int | No | Micro-batching split factor |
| `--eval_every` | int | No | Validation evaluation frequency |

### Training Command Pattern

```mermaid
sequenceDiagram
    participant User
    participant argparser as "argparser()"
    participant setup_logger as "setup_logger()"
    participant get_resolution_from_dataset as "get_resolution_from_dataset()"
    participant get_schedule as "get_schedule()"
    participant Framework as "Framework Train Module"
    
    User->>+argparser: "python3 -m bit_pytorch.train --name run1 --model BiT-M-R50x1"
    argparser->>argparser: "Parse known_models choices"
    argparser->>argparser: "Parse known_dataset_sizes keys"
    argparser-->>-User: "Parsed args object"
    
    User->>setup_logger: "args"
    setup_logger->>setup_logger: "Create logdir/name directory"
    setup_logger->>setup_logger: "Configure stderr and file handlers"
    setup_logger-->>User: "Configured logger"
    
    User->>get_resolution_from_dataset: "dataset name"
    get_resolution_from_dataset->>get_resolution_from_dataset: "Lookup in known_dataset_sizes"
    get_resolution_from_dataset-->>User: "(precrop, crop) tuple"
    
    User->>get_schedule: "dataset_size"
    get_schedule->>get_schedule: "Calculate learning rate schedule"
    get_schedule-->>User: "Step schedule array"
    
    User->>Framework: "Begin training with configured parameters"
```

Sources: [bit_common.py:26-55](), [bit_common.py:58-97](), [bit_hyperrule.py:30-46]()

## BiT-HyperRule System

The hyperparameter configuration system is centralized in `bit_hyperrule.py` and provides dataset-aware parameter selection that generalizes across different datasets and scales.

### Hyperparameter Resolution Logic

```mermaid
flowchart TD
    Dataset["Dataset Selection"]
    KnownSizes["known_dataset_sizes dict"]
    GetResolution["get_resolution()"]
    GetMixup["get_mixup()"]
    GetSchedule["get_schedule()"]
    GetLR["get_lr()"]
    
    Dataset --> KnownSizes
    KnownSizes --> GetResolution
    KnownSizes --> GetMixup
    KnownSizes --> GetSchedule
    GetSchedule --> GetLR
    
    subgraph "Resolution Rules"
        SmallDataset["area < 96×96<br/>(160, 128)"]
        LargeDataset["area >= 96×96<br/>(512, 480)"]
    end
    
    subgraph "Mixup Rules"
        NoMixup["size < 20K<br/>mixup = 0.0"]
        WithMixup["size >= 20K<br/>mixup = 0.1"]
    end
    
    subgraph "Schedule Rules"
        SmallSchedule["< 20K: [100,200,300,400,500]"]
        MediumSchedule["< 500K: [500,3K,6K,9K,10K]"]
        LargeSchedule[">= 500K: [500,6K,12K,18K,20K]"]
    end
    
    GetResolution --> SmallDataset
    GetResolution --> LargeDataset
    GetMixup --> NoMixup
    GetMixup --> WithMixup
    GetSchedule --> SmallSchedule
    GetSchedule --> MediumSchedule
    GetSchedule --> LargeSchedule
```

Sources: [bit_hyperrule.py:15-64]()

### Supported Datasets

The `known_dataset_sizes` dictionary defines the base resolution for each supported dataset:

| Dataset | Resolution | Usage Context |
|---------|------------|---------------|
| `cifar10` | (32, 32) | Small-scale classification |
| `cifar100` | (32, 32) | Small-scale classification |
| `oxford_iiit_pet` | (224, 224) | Medium-scale transfer learning |
| `oxford_flowers102` | (224, 224) | Medium-scale transfer learning |
| `imagenet2012` | (224, 224) | Large-scale classification |

Sources: [bit_hyperrule.py:21-27]()

## Training Workflow Orchestration

The training process follows a consistent pattern across all framework implementations, coordinated through the shared command-line interface and hyperparameter system.

### Complete Training Pipeline

```mermaid
graph TD
    Start["Training Start"]
    ParseArgs["Parse CLI Arguments"]
    SetupLogging["setup_logger()"]
    LoadHyperparams["Load BiT-HyperRule Parameters"]
    InitModel["Initialize Model Architecture"]
    LoadWeights["Load Pre-trained Weights"]
    PrepareData["Prepare Dataset Pipeline"]
    TrainingLoop["Training Loop"]
    Evaluation["Periodic Evaluation"]
    Checkpointing["Save Checkpoints"]
    Complete["Training Complete"]
    
    Start --> ParseArgs
    ParseArgs --> SetupLogging
    SetupLogging --> LoadHyperparams
    LoadHyperparams --> InitModel
    InitModel --> LoadWeights
    LoadWeights --> PrepareData
    PrepareData --> TrainingLoop
    TrainingLoop --> Evaluation
    Evaluation --> Checkpointing
    Checkpointing --> TrainingLoop
    TrainingLoop --> Complete
    
    subgraph "Hyperparameter Components"
        Resolution["get_resolution_from_dataset()"]
        Schedule["get_schedule()"]
        LearningRate["get_lr()"]
        Mixup["get_mixup()"]
    end
    
    LoadHyperparams --> Resolution
    LoadHyperparams --> Schedule
    LoadHyperparams --> LearningRate
    LoadHyperparams --> Mixup
    
    subgraph "Logging Components"
        FileHandler["logdir/name/train.log"]
        StderrHandler["Console Output"]
    end
    
    SetupLogging --> FileHandler
    SetupLogging --> StderrHandler
```

Sources: [bit_common.py:58-97](), [bit_hyperrule.py:40-64](), [README.md:42-52]()

## Memory and Performance Optimization

The command-line interface provides several options for optimizing memory usage and training performance, particularly important when running on GPU hardware instead of the original Cloud TPU setup.

### Batch Splitting and Memory Management

| Parameter | Purpose | Framework Support | Example Usage |
|-----------|---------|-------------------|---------------|
| `--batch_split` | Micro-batching for memory reduction | PyTorch, JAX | `--batch_split 8` |
| `--batch` | Total batch size | All frameworks | `--batch 128` |
| `--base_lr` | Adjusted learning rate | All frameworks | `--base_lr 0.001` |

The PyTorch implementation specifically supports the `--batch_split` option for gradient accumulation across smaller micro-batches, enabling training with larger effective batch sizes on memory-constrained hardware.

Sources: [bit_common.py:46-51](), [README.md:112-114](), [README.md:164-172]()

## Few-Shot Learning Configuration

The CLI supports few-shot learning scenarios through the `--examples_per_class` parameter, which limits the number of training samples per class:

```bash
# Few-shot learning with 5 examples per class
python3 -m bit_pytorch.train \
  --name few_shot_run \
  --model BiT-M-R50x1 \
  --dataset cifar10 \
  --examples_per_class 5 \
  --examples_per_class_seed 0
```

The `--examples_per_class_seed` parameter ensures reproducible few-shot sample selection across runs.

Sources: [bit_common.py:40-44](), [README.md:50]()

## Framework-Specific Considerations

While the command-line interface is unified, each framework implementation handles certain aspects differently:

### Model Weight Formats
- **TensorFlow 2**: Uses `.h5` format files
- **PyTorch**: Uses `.npz` format files  
- **JAX/Flax**: Uses `.npz` format files

### Memory Optimization Support
- **PyTorch**: Full `--batch_split` support for gradient accumulation
- **JAX**: Limited batch splitting capabilities
- **TensorFlow 2**: Relies on framework-level memory optimization

### Data Pipeline Integration
- **TensorFlow 2**: Uses TensorFlow Datasets (TFDS)
- **JAX**: Uses TensorFlow Datasets (TFDS) via `input_pipeline_tf2_or_jax.py`
- **PyTorch**: Uses torchvision data loaders

Sources: [README.md:40-46](), [README.md:112-114]()

---

