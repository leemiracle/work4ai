<!-- source: DeepWiki mcp.deepwiki.com · repo RLHFlow/Online-RLHF · page 4 Supervised Fine-Tuning · fetched 2026-12-07 -->

# Supervised Fine-Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sft/llama3-8b-it.yaml](sft/llama3-8b-it.yaml)
- [sft/sft.py](sft/sft.py)

</details>



## Purpose and Scope

This document covers the Supervised Fine-Tuning (SFT) phase of the Online RLHF system, which serves as the foundational step before iterative RLHF training. SFT transforms the base LLaMA3 model into an instruction-following model that can be used as the starting point for the iterative reinforcement learning process.

For information about the iterative RLHF training that follows SFT, see [Iterative RLHF Process](#5). For details about the overall system architecture, see [System Architecture](#2).

## Overview

Supervised Fine-Tuning is the first phase of the three-phase Online RLHF pipeline. It takes a base language model and fine-tunes it on instruction-following data to create a model capable of responding to user prompts in a conversational format.

### SFT Training Flow

```mermaid
graph TB
    A[meta-llama/Meta-Llama-3-8B] --> B[axolotl.cli.train]
    C[RLHFlow/RLHFlow-SFT-Dataset-ver2] --> B
    D[llama3-8b-it.yaml] --> B
    E[sft_environment] --> B
    B --> F[pm_models/llama3-8b_bs128_lr2e-5_rlhflow]
    F --> G[RLHFlow/LLaMA3-SFT]
    G --> H[Iterative_RLHF_Phase]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [README.md:134-146](), [sft/llama3-8b-it.yaml:1-22]()

## Configuration Management

The SFT process is controlled by the `llama3-8b-it.yaml` configuration file, which defines all training parameters and data sources.

### Core Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `base_model` | `meta-llama/Meta-Llama-3-8B` | Base model from Hugging Face |
| `dataset.path` | `RLHFlow/RLHFlow-SFT-Dataset-ver2` | SFT training dataset |
| `conversation` | `llama3` | Conversation format |
| `output_dir` | `./pm_models/llama3-8b_bs128_lr2e-5_rlhflow` | Model output directory |
| `learning_rate` | `2.0e-5` | Learning rate |
| `micro_batch_size` | `1` | Batch size per GPU |
| `gradient_accumulation_steps` | `16` | Gradient accumulation |
| `num_epochs` | `3` | Training epochs |

### Training Configuration Details

```mermaid
graph LR
    A[llama3-8b-it.yaml] --> B[base_model]
    A --> C[datasets]
    A --> D[training_params]
    A --> E[optimization]
    
    B --> B1[meta-llama/Meta-Llama-3-8B]
    C --> C1[RLHFlow/RLHFlow-SFT-Dataset-ver2]
    C --> C2[sharegpt_format]
    C --> C3[llama3_conversation]
    
    D --> D1[sequence_len_8192]
    D --> D2[sample_packing_true]
    D --> D3[gradient_checkpointing]
    
    E --> E1[paged_adamw_32bit]
    E --> E2[cosine_lr_scheduler]
    E --> E3[warmup_ratio_0.05]
```

Sources: [sft/llama3-8b-it.yaml:1-99]()

## Training Process

### Environment Setup

SFT training requires the `sft` conda environment with specific dependencies:

- `axolotl` framework for training
- `torch==2.1.2` with CUDA support
- `flash-attn` for attention optimization
- `deepspeed` for distributed training

### Training Execution

The training process uses `axolotl.cli.train` with distributed training across 8 GPUs:

```bash
torchrun --nproc_per_node 8 --master_port 20001 -m axolotl.cli.train llama3-8b-it.yaml
```

For memory-constrained environments, DeepSpeed Stage 3 can be enabled:

```bash
torchrun --nproc_per_node 8 --master_port 20001 -m axolotl.cli.train llama3-8b-it.yaml --deepspeed ../configs/deepspeed_stage3.json
```

### Data Processing Pipeline

```mermaid
graph TB
    A[RLHFlow/RLHFlow-SFT-Dataset-ver2] --> B[dataset_processes_48]
    B --> C[sharegpt_conversation_format]
    C --> D[llama3_roles_mapping]
    D --> E[sequence_len_8192]
    E --> F[sample_packing]
    F --> G[pad_to_sequence_len]
    G --> H[axolotl_trainer]
    H --> I[model_checkpoints]
    
    D --> D1[input_system_user]
    D --> D2[output_assistant]
    
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [sft/llama3-8b-it.yaml:9-40](), [README.md:137-146]()

## Model Outputs and Variants

The SFT process produces several model variants with different training configurations:

### Available SFT Models

| Model | Training Epochs | Description |
|-------|----------------|-------------|
| `RLHFlow/LLaMA3-SFT` | 1 | v1.0 baseline model |
| `RLHFlow/LLaMA3-SFT-v2` | 2 | v2.0 improved model |
| `RLHFlow/Llama3-SFT-v2.0-epoch1` | 1 | v2.0 single epoch |
| `RLHFlow/Llama3-SFT-v2.0-epoch3` | 3 | v2.0 extended training |

### Performance Metrics

The SFT models serve as baselines for the iterative RLHF process:

| Model | LC AlpacaEval | MATH | GSM8K | HumanEval | MMLU |
|-------|---------------|------|-------|-----------|------|
| `RLHFlow/LLaMA3-SFT` | 12.47 | 30.0 | 76.9 | 0.634 | 0.6462 |
| `RLHFlow/LLaMA3-SFT-v2` | 12.66 | 41.1 | 83.4 | 0.665 | 0.648 |

### Model Integration with RLHF Pipeline

```mermaid
graph TB
    A[axolotl_training] --> B[pm_models/llama3-8b_bs128_lr2e-5_rlhflow]
    B --> C[RLHFlow/LLaMA3-SFT]
    C --> D[gen_hf2.py]
    C --> E[vllm_inference]
    D --> F[iterative_rlhf_loop]
    E --> F
    
    F --> G[get_rewards.py]
    F --> H[run_dpo.py]
    F --> I[updated_model_iterations]
    
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [README.md:10-36](), [sft/llama3-8b-it.yaml:21]()

## Alternative SFT Implementation

The repository also includes an alternative SFT implementation using TRL's `SFTTrainer` in `sft/sft.py`. This implementation provides:

- Direct integration with Hugging Face transformers
- Configurable training parameters via command-line arguments
- Support for different optimizers and learning rate schedulers
- Custom chat template formatting

### Key Components

| Component | Default Value | Purpose |
|-----------|---------------|---------|
| `ScriptArguments` | - | Command-line argument parser |
| `model_name` | `meta-llama/Meta-Llama-3-8B` | Base model identifier |
| `dataset_name` | `RLHFlow/SFT-OpenHermes-2.5-Standard` | Training dataset |
| `SFTTrainer` | - | Training orchestrator |
| `max_length` | 4096 | Maximum sequence length |

Sources: [sft/sft.py:20-155]()

---

