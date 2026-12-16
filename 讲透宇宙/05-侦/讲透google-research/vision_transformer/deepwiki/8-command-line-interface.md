<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 8 Command Line Interface · fetched 2026-11-24 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [vit_jax/main.py](vit_jax/main.py)

</details>



This document explains how to use the command line interface (CLI) for the Vision Transformer (ViT) repository. The CLI provides functionality for training, fine-tuning, and evaluating ViT, MLP-Mixer, and LiT models using JAX/Flax. For information on Python API usage, see [Tutorials and Examples](#7).

## Overview

The command line interface serves as the primary entry point for working with the Vision Transformer models. It allows users to:

1. Fine-tune pre-trained models on custom datasets
2. Measure inference time performance
3. Configure model parameters, training schedules, and evaluation settings

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["main.py Entry Point"]
        Args["Command Line Arguments"]
        Config["Configuration System"]
    end
    
    subgraph "Core Systems"
        Train["Training System"]
        Infer["Inference System"]
        Models["Model Registry"]
        Data["Data Pipeline"]
    end
    
    CLI -->|"--config flag"| Config
    CLI -->|"--workdir flag"| Train
    CLI -->|"parse arguments"| Args
    
    Args --> Train
    Args --> Infer
    
    Config -->|"load model configuration"| Models
    Config -->|"load dataset configuration"| Data
    
    Models --> Train
    Data --> Train
    Models --> Infer
```

Sources: [vit_jax/main.py:15-78](), [README.md:112-170]()

## Command Structure

The basic structure of the command line interface revolves around the `main.py` entry point, which accepts flags to control its behavior.

### Required Flags

| Flag | Description | Example |
|------|-------------|---------|
| `--workdir` | Directory to store logs and model data | `--workdir=/tmp/vit-run1` |
| `--config` | Path to configuration file with optional parameters | `--config=vit_jax/configs/vit.py:b16,cifar10` |

### Optional Flags

| Flag | Description | Default |
|------|-------------|---------|
| `--jax_backend_target` | JAX backend target | System default |
| `--jax_xla_backend` | JAX XLA backend | System default |

Sources: [vit_jax/main.py:27-38](), [README.md:112-170]()

## Command Line Workflow

This diagram illustrates the control flow when using the command line interface:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main.py"
    participant Config as "Configuration System"
    participant Trainer as "train_and_evaluate"
    participant InferenceTime as "inference_time"
    
    User->>CLI: python -m vit_jax.main --workdir=X --config=Y
    CLI->>CLI: Process command line arguments
    CLI->>Config: Load configuration file
    
    alt trainer = train
        CLI->>Trainer: Call train_and_evaluate()
        Trainer->>User: Training results and checkpoints
    else trainer = inference_time
        CLI->>InferenceTime: Call inference_time()
        InferenceTime->>User: Performance metrics
    end
```

Sources: [vit_jax/main.py:40-72]()

## Configuration System

The configuration system is a key part of the CLI that determines the model architecture, datasets, and training parameters. Configurations are specified using the `--config` flag with optional parameters.

### Configuration Format

The configuration is specified with a path to a config file and optional parameters:

```
--config=PATH_TO_CONFIG[:PARAM1,PARAM2,...]
```

For example:
```
--config=vit_jax/configs/vit.py:b16,cifar10
```

This loads the `vit.py` configuration file and sets parameters for the ViT-B/16 model and CIFAR-10 dataset.

Sources: [README.md:112-126]()

## Common Command Examples

### Fine-tuning a ViT Model

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/vit.py:b16,cifar10 \
    --config.pretrained_dir='gs://vit_models/imagenet21k'
```

This command:
- Creates a timestamped working directory
- Loads the ViT configuration for B/16 model on CIFAR10
- Uses pretrained weights from the specified Google Cloud Storage bucket

### Fine-tuning an MLP-Mixer Model

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/mixer_base16_cifar10.py \
    --config.pretrained_dir='gs://mixer_models/imagenet21k'
```

### Fine-tuning with AugReg Models

```bash
python -m vit_jax.main --workdir=/tmp/vit-$(date +%s) \
    --config=$(pwd)/vit_jax/configs/augreg.py:R_Ti_16 \
    --config.dataset=oxford_iiit_pet \
    --config.base_lr=0.01
```

Sources: [README.md:112-154]()

## CLI Component Relationship

This diagram shows how the CLI connects to the core components of the Vision Transformer system:

```mermaid
graph TD
    subgraph "Command Line Interface"
        main["vit_jax.main"]
        flags["Command Line Flags"]
    end
    
    subgraph "Configuration System"
        config_files["Configuration Files"]
        model_configs["MODEL_CONFIGS Dictionary"]
        dataset_presets["DATASET_PRESETS"]
    end
    
    subgraph "Training System"
        train_and_evaluate["train_and_evaluate()"]
        checkpoint_mgmt["Checkpoint Management"]
    end
    
    subgraph "Data System"
        get_datasets["get_datasets()"]
        tfds["TensorFlow Datasets"]
        custom_dirs["Custom Image Directories"]
    end
    
    subgraph "Model System"
        ViT["Vision Transformer Models"]
        MLP["MLP-Mixer Models"]
        LiT["LiT Models"]
    end
    
    main -->|"parses"| flags
    flags -->|"specifies"| config_files
    config_files -->|"references"| model_configs
    config_files -->|"references"| dataset_presets
    
    main -->|"calls"| train_and_evaluate
    main -->|"calls"| inference_time["inference_time()"]
    
    train_and_evaluate -->|"uses"| checkpoint_mgmt
    train_and_evaluate -->|"uses"| get_datasets
    
    get_datasets -->|"loads from"| tfds
    get_datasets -->|"loads from"| custom_dirs
    
    model_configs -->|"instantiates"| ViT
    model_configs -->|"instantiates"| MLP
    model_configs -->|"instantiates"| LiT
    
    train_and_evaluate -->|"trains"| ViT
    train_and_evaluate -->|"trains"| MLP
    train_and_evaluate -->|"trains"| LiT
```

Sources: [vit_jax/main.py:15-78](), [README.md:26-45]()

## Memory and Performance Considerations

When using the CLI, consider the following memory and performance tips:

### Memory Management
- If you encounter out-of-memory errors, increase `--config.accum_steps=8`
- Alternatively, decrease the batch size with `--config.batch=512` (and adjust `--config.base_lr` accordingly)
- For host memory issues, decrease the shuffle buffer with `--config.shuffle_buffer=50000`

### Hardware Considerations
- The CLI automatically uses all available GPUs/TPUs for fine-tuning
- TPUs can be significantly faster than GPUs for larger models
- For detailed information on setting up cloud resources for training, see [Running on cloud](#4) section

Sources: [README.md:155-174](), [README.md:349-456]()

## Multi-Host Training

For multi-host training scenarios, the CLI includes flags for configuring JAX's distributed training capabilities:

```mermaid
flowchart LR
    subgraph "Command Line Interface"
        main["vit_jax.main"]
        jax_flags["JAX CLI Flags"]
    end
    
    subgraph "Host 0"
        process0["JAX Process 0"]
        devices0["Local Devices"]
    end
    
    subgraph "Host 1"
        process1["JAX Process 1"]
        devices1["Local Devices"]
    end
    
    subgraph "Host N"
        processN["JAX Process N"]
        devicesN["Local Devices"]
    end
    
    main -->|"configures"| jax_flags
    jax_flags -->|"--jax_backend_target"| backend["JAX Backend"]
    jax_flags -->|"--jax_xla_backend"| xla["XLA Backend"]
    
    backend --> process0
    backend --> process1
    backend --> processN
    
    process0 -->|"controls"| devices0
    process1 -->|"controls"| devices1
    processN -->|"controls"| devicesN
```

The CLI provides system information during startup:
- JAX process index and count
- Available local devices
- XLA backend in use

These details help with debugging distributed training configurations.

Sources: [vit_jax/main.py:50-56](), [README.md:396-418]()

## Summary of CLI Entry Points

The command line interface provides two main entry points based on the configuration's `trainer` parameter:

1. `train` - Calls the `train_and_evaluate` function for model training and evaluation
2. `inference_time` - Calls the `inference_time` function for performance measurement

When not specified, `train` is used as the default trainer.

Sources: [vit_jax/main.py:67-72]()

---

