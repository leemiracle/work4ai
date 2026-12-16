<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 6 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/dpo/trainer.py](src/llamafactory/train/dpo/trainer.py)
- [src/llamafactory/train/kto/trainer.py](src/llamafactory/train/kto/trainer.py)
- [src/llamafactory/train/ppo/ppo_utils.py](src/llamafactory/train/ppo/ppo_utils.py)
- [src/llamafactory/train/ppo/trainer.py](src/llamafactory/train/ppo/trainer.py)
- [src/llamafactory/train/pt/trainer.py](src/llamafactory/train/pt/trainer.py)
- [src/llamafactory/train/rm/trainer.py](src/llamafactory/train/rm/trainer.py)
- [src/llamafactory/train/sft/trainer.py](src/llamafactory/train/sft/trainer.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



The Training System provides the core infrastructure for training language models using various fine-tuning methods. It orchestrates model training through custom trainer implementations, optimizer configuration, callback management, and distributed training support. This system bridges the gap between validated configuration (from the [Configuration System](#3)) and actual model training execution.

For model loading and adapter configuration, see [Model Loading and Configuration](#5). For inference after training, see [Inference and Deployment](#7). For the web interface to training, see [Web UI (LLaMA Board)](#8).

---

## System Architecture

The training system is organized around core components that route training logic based on the selected `stage`. The `run_exp` function in `tuner.py` serves as the primary entry point, directing flow to specific workflows via the `_training_function`.

```mermaid
graph TB
    subgraph "Entry Point"
        RunExp["run_exp()<br/>tuner.py:146"]
        TrainFunc["_training_function()<br/>tuner.py:68"]
    end
    
    subgraph "Workflow Routers"
        StageCheck{stage?}
        PT["run_pt()<br/>pt/workflow.py"]
        SFT["run_sft()<br/>sft/workflow.py"]
        RM["run_rm()<br/>rm/workflow.py"]
        PPO["run_ppo()<br/>ppo/workflow.py"]
        DPO["run_dpo()<br/>dpo/workflow.py"]
        KTO["run_kto()<br/>kto/workflow.py"]
    end
    
    subgraph "Trainer Implementations"
        CustomTrainer["CustomTrainer<br/>pt/trainer.py:33"]
        CustomSeq2SeqTrainer["CustomSeq2SeqTrainer<br/>sft/trainer.py:47"]
        PairwiseTrainer["PairwiseTrainer<br/>rm/trainer.py:43"]
        CustomPPOTrainer["CustomPPOTrainer<br/>ppo/trainer.py:64"]
        CustomDPOTrainer["CustomDPOTrainer<br/>dpo/trainer.py:44"]
        CustomKTOTrainer["CustomKTOTrainer<br/>kto/trainer.py:43"]
    end
    
    RunExp --> TrainFunc
    TrainFunc --> StageCheck
    
    StageCheck -->|"pt"| PT --> CustomTrainer
    StageCheck -->|"sft"| SFT --> CustomSeq2SeqTrainer
    StageCheck -->|"rm"| RM --> PairwiseTrainer
    StageCheck -->|"ppo"| PPO --> CustomPPOTrainer
    StageCheck -->|"dpo"| DPO --> CustomDPOTrainer
    StageCheck -->|"kto"| KTO --> CustomKTOTrainer
```

**Training System Component Flow**

The system follows a modular pattern where specific workflows handle data collation, model preparation (including reference models for RLHF), and trainer initialization for each training stage.

Sources: [src/llamafactory/train/tuner.py:68-134](), [src/llamafactory/train/tuner.py:146-157]()

---

## Training Configuration Flow

The configuration system validates hardware and software compatibility before training begins.

```mermaid
flowchart TD
    Start["User Config<br/>YAML/JSON/CLI"] --> GetTrainArgs["get_train_args()<br/>hparams/parser.py"]
    
    GetTrainArgs --> Return["Return Args Classes"]
    
    Return --> Workflow["Workflow Execution<br/>(e.g., run_sft)"]
    
    subgraph "Workflow Steps"
        LoadTok["load_tokenizer()<br/>model/loader.py"]
        GetTemplate["get_template_and_fix_tokenizer()<br/>data/template.py"]
        GetDS["get_dataset()<br/>data/loader.py"]
        LoadMod["load_model()<br/>model/loader.py"]
        CreateRef["create_ref_model()<br/>train/trainer_utils.py"]
    end
    
    Workflow --> LoadTok --> GetTemplate --> GetDS --> LoadMod --> CreateRef
    CreateRef --> InitTrainer["Initialize Trainer"]
```

**Workflow Initialization Sequence**

Each workflow (PT, SFT, etc.) is responsible for coordinating the loading of the tokenizer, template fixing, dataset preparation, and model initialization before handing control to the trainer.

Sources: [src/llamafactory/train/tuner.py:71-72](), [src/llamafactory/train/trainer_utils.py:116-148]()

---

## Trainer Class Hierarchy

LlamaFactory extends standard libraries (Transformers, TRL) to provide specialized features like GaLore support, FP8 training, and custom loss functions.

| Stage | Base Class | LlamaFactory Implementation | Key Feature |
|-------|------------|-----------------------------|-------------|
| **PT** | `transformers.Trainer` | `CustomTrainer` | Custom optimizer/scheduler hooks [src/llamafactory/train/pt/trainer.py:33]() |
| **SFT** | `transformers.Seq2SeqTrainer` | `CustomSeq2SeqTrainer` | DFT/ASFT loss functions, FP8 support [src/llamafactory/train/sft/trainer.py:47]() |
| **RM** | `transformers.Trainer` | `PairwiseTrainer` | Pairwise ranking loss, ValueHead fixing [src/llamafactory/train/rm/trainer.py:43]() |
| **PPO** | `trl.PPOTrainer` | `CustomPPOTrainer` | ValueHead model checkpoint fixing [src/llamafactory/train/ppo/trainer.py:64]() |
| **DPO** | `trl.DPOTrainer` | `CustomDPOTrainer` | ORPO/SimPO/BCO loss integration [src/llamafactory/train/dpo/trainer.py:44]() |
| **KTO** | `trl.KTOTrainer` | `CustomKTOTrainer` | Preference tuning with random sampling [src/llamafactory/train/kto/trainer.py:43]() |

Sources: [src/llamafactory/train/pt/trainer.py:33-51](), [src/llamafactory/train/sft/trainer.py:47-129](), [src/llamafactory/train/rm/trainer.py:43-60](), [src/llamafactory/train/ppo/trainer.py:64-152](), [src/llamafactory/train/dpo/trainer.py:44-124](), [src/llamafactory/train/kto/trainer.py:43-121]()

---

## Optimizer and Scheduler Infrastructure

The system supports advanced memory-efficient optimizers through a unified interface in `trainer_utils.py`.

### Custom Optimizers

The framework integrates several state-of-the-art optimizers:
- **GaLore**: Gradient Low-Rank Projection for memory-efficient full-parameter tuning.
- **APOLLO**: Adaptive low-rank projection.
- **BAdam**: Block-wise Adam for large model tuning on limited hardware.
- **LoRA+**: Optimized learning rates for LoRA adapters.
- **Adam-mini / Muon**: Modern efficient optimizers.

For details on configuration, see [Custom Optimizers](#6.2).

### DummyOptimizer Pattern
For layer-wise optimizers like GaLore or APOLLO, LlamaFactory uses a `DummyOptimizer` to bypass the standard trainer's optimizer step, allowing the algorithm-specific logic to handle parameter updates.
Sources: [src/llamafactory/train/trainer_utils.py:68-84]()

---

## Reference and Reward Model Management

For RLHF stages (PPO, DPO, KTO), the system manages auxiliary models.

- **Reference Models**: Created using `create_ref_model()` to provide baseline log-probabilities. It can be a separate model or a frozen version of the model being trained (especially for LoRA). [src/llamafactory/train/trainer_utils.py:116-148]()
- **Reward Models**: Created using `create_reward_model()` for PPO. Supports both local models (including LoRA-based reward adapters) and external API-based reward servers. [src/llamafactory/train/trainer_utils.py:151-189]()

---

## Distributed Training and Acceleration

LlamaFactory supports multiple distributed backends and acceleration techniques:

- **Distributed Backends**: Integration with DeepSpeed ZeRO (1/2/3), FSDP, and FSDP2. [src/llamafactory/train/sft/trainer.py:92-105]()
- **Ray Integration**: Support for multi-node training managed by Ray, including placement group management. [src/llamafactory/hparams/training_args.py:40-61](), [src/llamafactory/train/tuner.py:153-154]()
- **HyperParallel**: Specialized sequence parallelism for long-context training in PT/SFT stages. [src/llamafactory/train/tuner.py:91-103]()
- **Precision**: Support for FP16, BF16, and FP8 training via HuggingFace Accelerate and multiple backends (torchao, te, msamp). [src/llamafactory/hparams/training_args.py:120-140]()

For detailed setup, see [Distributed Training](#6.4).

---

## Training Callbacks and Monitoring

The system uses a callback architecture to handle side effects without modifying core training loops:
- **Logging**: `LogCallback` for standard progress tracking. [src/llamafactory/train/tuner.py:73]()
- **Metric Reporting**: `ReporterCallback` for Web UI integration. [src/llamafactory/train/tuner.py:89]()
- **Specialized Logic**: `PissaConvertCallback` for PiSSA lifecycle management and `FixValueHeadModelCallback` for RLHF valuehead checkpointing. [src/llamafactory/train/tuner.py:74-75](), [src/llamafactory/train/callbacks.py:100-113]()
- **Monitoring**: Integration with WandB and SwanLab via specialized callbacks. [src/llamafactory/train/tuner.py:77-78]()

For more information, see [Training Callbacks and Monitoring](#6.3).

---

## Training Stages Overview

For detailed technical documentation on specific stages, refer to the child pages:

- [Training Stages and Trainers](#6.1) — Detailed guide on PT, SFT, RM, PPO, DPO, KTO, ORPO, and SimPO.
- [Custom Optimizers](#6.2) — Configuration for GaLore, BAdam, APOLLO, Adam-mini, and LoRA+.
- [Training Callbacks and Monitoring](#6.3) — Progress tracking and integration with WandB/SwanLab.
- [Distributed Training](#6.4) — DeepSpeed, FSDP, Ray, and multi-node setup.

---

