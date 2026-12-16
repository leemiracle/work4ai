<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 7 Training · fetched 2026-11-26 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/dpo/workflow.py](src/llamafactory/train/dpo/workflow.py)
- [src/llamafactory/train/kto/workflow.py](src/llamafactory/train/kto/workflow.py)
- [src/llamafactory/train/ppo/workflow.py](src/llamafactory/train/ppo/workflow.py)
- [src/llamafactory/train/pt/workflow.py](src/llamafactory/train/pt/workflow.py)
- [src/llamafactory/train/rm/workflow.py](src/llamafactory/train/rm/workflow.py)
- [src/llamafactory/train/sft/workflow.py](src/llamafactory/train/sft/workflow.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



## Purpose and Scope

This document covers the training system in LLaMA Factory, which orchestrates the fine-tuning of large language models across multiple training paradigms. The system supports six training stages (Pre-Training, Supervised Fine-Tuning, Reward Modeling, PPO, DPO, and KTO), three fine-tuning methods (full, freeze, LoRA/OFT), and various advanced optimizers (GaLore, APOLLO, BAdam, Adam-mini, Muon).

For details on specific components, see the following child pages:
- [Training Methods and Stages](#7.1) — Details on PT, SFT, RM, PPO, DPO, and KTO workflows.
- [Custom Trainers](#7.2) — Documentation for `CustomSeq2SeqTrainer`, `CustomDPOTrainer`, and utilities.
- [Advanced Optimizers](#7.3) — Memory-efficient optimizers like GaLore, APOLLO, and BAdam.
- [Training Callbacks](#7.4) — Logging, saving, and progress reporting via `TrainerCallback`.
- [Training Execution and Monitoring](#7.5) — The `run_exp` entry point and experiment tracking.
- [Advanced Training Features](#7.6) — Memory optimizations (Packing, FP8, Gradient Checkpointing).
- [v1 Training Engine](#7.7) — The experimental padding-free distributed training subsystem.
- [v1 Plugin System](#7.8) — Plugin architecture for kernels, models, and trainers.
- [Hyper-Parallel and MCA Training](#7.9) — Megatron-style parallelization and Multi-head Control Adapters.

---

## Training System Architecture

The training system is organized around a central orchestration function `run_exp` [src/llamafactory/train/tuner.py:163-175]() that dispatches to stage-specific training functions. Each stage uses a custom trainer that extends HuggingFace's `Trainer` class with specialized loss functions, optimizer creation, and callbacks.

### Training Flow and Entity Mapping

The following diagram bridges the natural language training stages to their corresponding code entities and workflows.

```mermaid
graph TB
    subgraph "Entry Point & Dispatcher"
        RunExp["run_exp()<br/>[tuner.py:163]"]
        TuningFunc["_training_function()<br/>[tuner.py:69]"]
    end
    
    subgraph "Workflow Dispatches [tuner.py:138-149]"
        PT["run_pt()"]
        SFT["run_sft()"]
        RM["run_rm()"]
        PPO["run_ppo()"]
        DPO["run_dpo()"]
        KTO["run_kto()"]
    end
    
    subgraph "Custom Trainer Classes"
        CT["CustomTrainer<br/>[pt/trainer.py]"]
        CS2S["CustomSeq2SeqTrainer<br/>[sft/trainer.py]"]
        PTrainer["PairwiseTrainer<br/>[rm/trainer.py]"]
        CPPO["CustomPPOTrainer<br/>[ppo/trainer.py]"]
        CDPO["CustomDPOTrainer<br/>[dpo/trainer.py]"]
        CKTO["CustomKTOTrainer<br/>[kto/trainer.py]"]
    end

    RunExp --> TuningFunc
    TuningFunc --> PT & SFT & RM & PPO & DPO & KTO
    PT --> CT
    SFT --> CS2S
    RM --> PTrainer
    PPO --> CPPO
    DPO --> CDPO
    KTO --> CKTO
```
**Sources:** [src/llamafactory/train/tuner.py:69-151](), [src/llamafactory/train/sft/workflow.py:106-117]()

---

## Training Stages

LLaMA Factory supports six distinct training stages, each with its own data format requirements and loss functions. The stage is selected via `FinetuningArguments.stage` [src/llamafactory/hparams/finetuning_args.py:228]().

### Stage Overview Table

| Stage | Purpose | Trainer Class | Workflow Entry |
|-------|---------|---------------|---------------|
| `pt` | Pre-training on raw text | `CustomTrainer` | `run_pt` [src/llamafactory/train/pt/workflow.py:36]() |
| `sft` | Supervised fine-tuning | `CustomSeq2SeqTrainer` | `run_sft` [src/llamafactory/train/sft/workflow.py:41]() |
| `rm` | Reward model training | `PairwiseTrainer` | `run_rm` [src/llamafactory/train/rm/workflow.py:35]() |
| `ppo` | Reinforcement learning | `CustomPPOTrainer` | `run_ppo` [src/llamafactory/train/ppo/workflow.py:34]() |
| `dpo` | Preference learning | `CustomDPOTrainer` | `run_dpo` [src/llamafactory/train/dpo/workflow.py:35]() |
| `kto` | Kahneman-Tversky Optimization | `CustomKTOTrainer` | `run_kto` [src/llamafactory/train/kto/workflow.py:35]() |

For details, see [Training Methods and Stages](#7.1).

---

## Optimizer and Scheduler System

The optimizer selection happens in `create_custom_optimizer()` [src/llamafactory/train/trainer_utils.py:522](), which checks `FinetuningArguments` flags to initialize non-standard optimizers.

### Optimizer Logic Mapping

```mermaid
graph LR
    subgraph "Optimizer Factory [trainer_utils.py]"
        Factory["create_custom_optimizer()"]
        GaLore["_create_galore_optimizer()"]
        Apollo["_create_apollo_optimizer()"]
        LoraPlus["_create_loraplus_optimizer()"]
        BAdam["_create_badam_optimizer()"]
    end

    subgraph "Code Entities"
        G_Class["GaLoreAdamW"]
        A_Class["APOLLOAdamW"]
        B_Class["BAdamOptimizer"]
    end

    Factory --> GaLore --> G_Class
    Factory --> Apollo --> A_Class
    Factory --> BAdam --> B_Class
```

**Key Optimizers:**
- **GaLore**: Gradient Low-Rank Projection for full-parameter training on consumer GPUs [src/llamafactory/train/trainer_utils.py:195-280]().
- **APOLLO**: Adaptive low-rank parameter-efficient learning [src/llamafactory/train/trainer_utils.py:283-364]().
- **BAdam**: Block-wise Adam optimizer for updating specific layers [src/llamafactory/train/trainer_utils.py:407-465]().
- **LoRA+**: Differential learning rates for LoRA A and B matrices [src/llamafactory/train/trainer_utils.py:367-404]().

For details, see [Advanced Optimizers](#7.3).

---

## Callbacks and Monitoring

LLaMA Factory uses a comprehensive callback system to handle logging, checkpointing, and external integrations like Weights & Biases or SwanLab.

- **Logging**: `LogCallback` [src/llamafactory/train/callbacks.py:170]() handles progress reporting and JSON logging.
- **Checkpointing**: `FixValueHeadModelCallback` [src/llamafactory/train/callbacks.py:100]() ensures reward model value-heads are saved correctly.
- **Reporting**: `ReporterCallback` [src/llamafactory/train/callbacks.py:339]() syncs experiment metadata to tracking platforms.

For details, see [Training Callbacks](#7.4).

---

## Advanced Training Features

LLaMA Factory implements several state-of-the-art memory and throughput optimizations:

- **Sequence Packing**: `neat_packing` [src/llamafactory/train/sft/workflow.py:68]() concatenates multiple samples into a single sequence with specialized attention masks.
- **Mixed Precision**: Supports `fp16`, `bf16`, and experimental `fp8` training [src/llamafactory/hparams/training_args.py:123-129]().
- **Distributed Training**: Integrates with DeepSpeed ZeRO-3, FSDP2, and Ray [src/llamafactory/train/tuner.py:170-173]().
- **Kernel Optimizations**: Liger Kernel and Unsloth integrations for accelerated LoRA training.

For details, see [Advanced Training Features](#7.6).

---

## Training Execution

The `run_exp` function serves as the primary entry point for all training tasks. It handles:
1. Argument reading and validation via `read_args` [src/llamafactory/train/tuner.py:164]().
2. Distributed environment setup (Ray vs. standard `torchrun`).
3. Callback registration (Log, Pissa, SwanLab, EarlyStopping) [src/llamafactory/train/tuner.py:74-90]().
4. Dispatching to the appropriate stage workflow.

For details, see [Training Execution and Monitoring](#7.5).

**Sources:** [src/llamafactory/train/tuner.py:69-175](), [src/llamafactory/train/trainer_utils.py:522-544](), [src/llamafactory/train/callbacks.py:53-168](), [src/llamafactory/hparams/finetuning_args.py:168-202]()

---

