<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Intern-S1 · page 6 Fine-tuning Guide · fetched 2026-11-22 -->

# Fine-tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sft.md](docs/sft.md)

</details>



This document provides a comprehensive guide for fine-tuning the Intern-S1-mini model using the LLaMA-Factory framework. The guide covers both parameter-efficient fine-tuning with LoRA (Low-Rank Adaptation) and full supervised fine-tuning approaches.

For information about model deployment and inference optimization, see [Deployment Options](#4). For advanced model capabilities that can be enhanced through fine-tuning, see [Advanced Features](#5).

## Overview

The Intern-S1 repository supports fine-tuning of the Intern-S1-mini model through integration with LLaMA-Factory, a unified framework for efficient fine-tuning of large language models. The system provides two distinct approaches:

- **LoRA SFT**: Parameter-efficient fine-tuning that freezes the base model and trains low-rank adaptation layers
- **Full SFT**: Complete model fine-tuning with optional DeepSpeed integration for distributed training

### Fine-tuning Architecture

```mermaid
graph TB
    subgraph "LLaMA-Factory Framework"
        LF["llamafactory-cli"]
        CONFIG["YAML Configuration"]
        TRAINER["SFTTrainer"]
    end
    
    subgraph "Intern-S1-mini Model Components"
        VM["Vision Model<br/>freeze_vision_tower: true"]
        MMP["Multi-Modal Projector<br/>freeze_multi_modal_projector: true"]
        LM["Language Model<br/>freeze_language_model: false"]
    end
    
    subgraph "Fine-tuning Methods"
        LORA["LoRA Adapter<br/>lora_rank: 8<br/>lora_target: all"]
        FULL["Full SFT<br/>finetuning_type: full"]
        DS["DeepSpeed<br/>ds_z3_config.json"]
    end
    
    subgraph "Training Data"
        DATASETS["mllm_demo,identity,alpaca_en_demo"]
        TEMPLATE["intern_s1"]
        CUTOFF["cutoff_len: 2048"]
    end
    
    CONFIG --> LF
    LF --> TRAINER
    
    TRAINER --> VM
    TRAINER --> MMP
    TRAINER --> LM
    
    LM --> LORA
    LM --> FULL
    FULL --> DS
    
    DATASETS --> TRAINER
    TEMPLATE --> TRAINER
    CUTOFF --> TRAINER
```

Sources: [docs/sft.md:1-130]()

## Prerequisites

Before starting the fine-tuning process, ensure the following requirements are met:

| Requirement | Specification | Notes |
|-------------|---------------|--------|
| Python Package | `transformers>=4.55.2` | Required for model compatibility |
| Framework | LLaMA-Factory | See integration PR for setup details |
| GPU Memory | ≥22GB | For single GPU training |
| CUDA | Compatible version | For GPU acceleration |

### Environment Setup

The fine-tuning process requires the LLaMA-Factory framework with Intern-S1 support. The integration enables the `intern_s1` template and model compatibility through the `trust_remote_code: true` configuration.

Sources: [docs/sft.md:3, 129]()

## LoRA SFT Configuration

LoRA (Low-Rank Adaptation) provides parameter-efficient fine-tuning by training small adapter layers while keeping the base model frozen. This approach significantly reduces memory requirements and training time.

### Configuration Structure

```mermaid
graph LR
    subgraph "Model Configuration"
        MODEL["model_name_or_path: internlm/Intern-S1-mini"]
        TRUST["trust_remote_code: true"]
    end
    
    subgraph "LoRA Method Settings"
        STAGE["stage: sft"]
        TYPE["finetuning_type: lora"]
        RANK["lora_rank: 8"]
        TARGET["lora_target: all"]
    end
    
    subgraph "Freeze Configuration"
        FVT["freeze_vision_tower: true"]
        FMMP["freeze_multi_modal_projector: true"]
        FLM["freeze_language_model: false"]
    end
    
    subgraph "Training Parameters"
        BATCH["per_device_train_batch_size: 1"]
        GRAD["gradient_accumulation_steps: 2"]
        LR["learning_rate: 1.0e-5"]
        EPOCHS["num_train_epochs: 3.0"]
    end
    
    MODEL --> TYPE
    TRUST --> TYPE
    TYPE --> RANK
    TYPE --> TARGET
    
    FVT --> FLM
    FMMP --> FLM
    FLM --> BATCH
    
    BATCH --> GRAD
    GRAD --> LR
    LR --> EPOCHS
```

The LoRA configuration file `examples/train_full/interns1_mini_lora_sft.yaml` defines the complete training setup with the following key parameters:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `lora_rank` | 8 | Dimensionality of LoRA adaptation layers |
| `lora_target` | all | Apply LoRA to all applicable layers |
| `freeze_vision_tower` | true | Keep vision encoder frozen |
| `freeze_multi_modal_projector` | true | Keep projection layers frozen |
| `freeze_language_model` | false | Allow language model adaptation |

Sources: [docs/sft.md:7-59]()

### LoRA Training Execution

The LoRA fine-tuning process uses the `llamafactory-cli` command with specific environment variables:

```bash
CUDA_VISIBLE_DEVICES=0 DISABLE_VERSION_CHECK=1 llamafactory-cli train examples/train_full/interns1_lora_sft.yaml
```

The command structure includes:
- `CUDA_VISIBLE_DEVICES=0`: Restricts training to a single GPU
- `DISABLE_VERSION_CHECK=1`: Bypasses version compatibility checks
- `llamafactory-cli train`: Invokes the LLaMA-Factory training interface

Sources: [docs/sft.md:63-65]()

## Full SFT Configuration

Full supervised fine-tuning updates all trainable parameters of the language model while maintaining frozen vision components. This approach provides maximum adaptation capability but requires more computational resources.

### DeepSpeed Integration

```mermaid
graph TB
    subgraph "Full SFT Configuration"
        CONFIG_FULL["interns1_mini_full_sft.yaml"]
        FTYPE["finetuning_type: full"]
        DS_CONFIG["deepspeed: examples/deepspeed/ds_z3_config.json"]
    end
    
    subgraph "DeepSpeed ZeRO Stage 3"
        Z3["Zero Redundancy Optimizer"]
        PARTITION["Parameter Partitioning"]
        OFFLOAD["CPU/NVMe Offloading"]
    end
    
    subgraph "Training Execution"
        CLI["llamafactory-cli train"]
        TORCHRUN["FORCE_TORCHRUN=1"]
        MULTI_GPU["Multi-GPU Distribution"]
    end
    
    CONFIG_FULL --> FTYPE
    FTYPE --> DS_CONFIG
    DS_CONFIG --> Z3
    
    Z3 --> PARTITION
    PARTITION --> OFFLOAD
    
    CLI --> TORCHRUN
    TORCHRUN --> MULTI_GPU
    MULTI_GPU --> Z3
```

The full SFT configuration enables complete parameter updates with DeepSpeed ZeRO Stage 3 for memory optimization. Key differences from LoRA include:

| Configuration | LoRA SFT | Full SFT |
|---------------|----------|----------|
| `finetuning_type` | lora | full |
| `deepspeed` | Not specified | `examples/deepspeed/ds_z3_config.json` |
| Memory usage | Lower | Higher |
| Adaptation capability | Parameter-efficient | Complete |

Sources: [docs/sft.md:69-119]()

### Full SFT Training Execution

Full SFT supports both single-node and distributed training configurations:

```bash
# Standard execution
DISABLE_VERSION_CHECK=1 llamafactory-cli train examples/train_full/interns1_mini_full_sft.yaml

# Force distributed execution
DISABLE_VERSION_CHECK=1 FORCE_TORCHRUN=1 llamafactory-cli train examples/train_full/interns1_mini_full_sft.yaml
```

The `FORCE_TORCHRUN=1` environment variable enables distributed training coordination for multi-GPU setups.

Sources: [docs/sft.md:123-127]()

## Dataset and Template Configuration

Both LoRA and Full SFT use identical dataset configurations optimized for multimodal training:

### Dataset Pipeline

```mermaid
graph LR
    subgraph "Dataset Sources"
        MLLM["mllm_demo"]
        IDENTITY["identity"]
        ALPACA["alpaca_en_demo"]
    end
    
    subgraph "Processing Configuration"
        TEMPLATE["template: intern_s1"]
        CUTOFF["cutoff_len: 2048"]
        SAMPLES["max_samples: 1000"]
        CACHE["overwrite_cache: true"]
    end
    
    subgraph "DataLoader Settings"
        PREPROC["preprocessing_num_workers: 16"]
        DATALOAD["dataloader_num_workers: 4"]
    end
    
    MLLM --> TEMPLATE
    IDENTITY --> TEMPLATE
    ALPACA --> TEMPLATE
    
    TEMPLATE --> CUTOFF
    CUTOFF --> SAMPLES
    SAMPLES --> CACHE
    
    CACHE --> PREPROC
    PREPROC --> DATALOAD
```

| Parameter | Value | Function |
|-----------|--------|----------|
| `dataset` | `mllm_demo,identity,alpaca_en_demo` | Comma-separated dataset list |
| `template` | `intern_s1` | Chat template for Intern-S1 format |
| `cutoff_len` | 2048 | Maximum sequence length |
| `max_samples` | 1000 | Training sample limit |
| `preprocessing_num_workers` | 16 | Parallel preprocessing threads |
| `dataloader_num_workers` | 4 | Data loading worker processes |

Sources: [docs/sft.md:24-31, 85-92]()

## Training Parameters and Optimization

Both fine-tuning approaches share common training hyperparameters optimized for the Intern-S1-mini architecture:

### Optimization Configuration

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `per_device_train_batch_size` | 1 | Batch size per GPU device |
| `gradient_accumulation_steps` | 2 | Gradient accumulation for effective batch size |
| `learning_rate` | 1.0e-5 | Base learning rate |
| `num_train_epochs` | 3.0 | Total training epochs |
| `lr_scheduler_type` | cosine | Cosine annealing scheduler |
| `warmup_ratio` | 0.1 | Learning rate warmup proportion |
| `bf16` | true | Mixed precision training |

### Output and Logging

The training configuration includes comprehensive logging and checkpointing:

| Parameter | Value | Function |
|-----------|--------|----------|
| `output_dir` | `saves/interns1_mini/full/sft` | Model checkpoint directory |
| `logging_steps` | 10 | Logging frequency |
| `save_steps` | 500 | Checkpoint save frequency |
| `plot_loss` | true | Generate loss visualization |
| `overwrite_output_dir` | true | Overwrite existing outputs |

Sources: [docs/sft.md:42-52, 103-113]()

## Hardware Requirements and Considerations

### Memory Requirements

The fine-tuning process has specific hardware requirements based on the chosen approach:

| Method | GPU Memory | Recommended Hardware | Notes |
|--------|------------|---------------------|--------|
| LoRA SFT | ≥22GB | Single A100/H100 | Parameter-efficient approach |
| Full SFT | Higher | Multiple GPUs with DeepSpeed | Requires distributed setup |

### Performance Optimization

For optimal training performance:

1. **Single GPU Training**: Use LoRA SFT with `CUDA_VISIBLE_DEVICES=0`
2. **Multi-GPU Training**: Enable `FORCE_TORCHRUN=1` for distributed coordination
3. **Memory Optimization**: Leverage DeepSpeed ZeRO Stage 3 for full SFT
4. **Mixed Precision**: Enable `bf16: true` for faster training

Sources: [docs/sft.md:58, 126]()

---

