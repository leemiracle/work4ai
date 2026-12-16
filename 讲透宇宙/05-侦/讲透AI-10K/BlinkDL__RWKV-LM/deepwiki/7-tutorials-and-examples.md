<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/RWKV-LM · page 7 Tutorials and Examples · fetched 2026-11-19 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RWKV-v7/train_temp/README.md](RWKV-v7/train_temp/README.md)
- [RWKV-v7/train_temp/demo-training-prepare.sh](RWKV-v7/train_temp/demo-training-prepare.sh)
- [RWKV-v7/train_temp/demo-training-run.sh](RWKV-v7/train_temp/demo-training-run.sh)
- [RWKV-v7/train_temp/rwkv7_train_simplified.py](RWKV-v7/train_temp/rwkv7_train_simplified.py)
- [RWKV-v7/train_temp/src/model.py](RWKV-v7/train_temp/src/model.py)
- [RWKV-v7/train_temp/train.py](RWKV-v7/train_temp/train.py)

</details>



This page provides an overview of practical tutorials and examples for using RWKV models. For step-by-step guides, see the child pages under this section. For detailed architecture explanations, see [Architecture](#2), and for in-depth model implementations, see [Model Implementations](#3).

## Overview

RWKV models can be used in two main ways:
1. **Training**: Creating or fine-tuning models on custom datasets.
2. **Inference**: Generating text using trained models.

The repository includes multiple RWKV versions (v4, v5, v6, v7, v8), with **RWKV-v7 "Goose"** being the current state-of-the-art recommendation for new projects due to its linear-time complexity and constant-space requirements [README.md:9-11]().

Sources: [README.md:1-112]()

## Prerequisites

Before using RWKV models, ensure you have the following dependencies installed:

| Component | Version | Notes |
|-----------|---------|-------|
| Python | 3.10+ | Required for all versions [README.md:120]() |
| PyTorch | 2.5+ | Required for RWKV-v7 kernels [README.md:120]() |
| CUDA | 12.4+ | Required for latest training scripts [README.md:120]() |
| pytorch-lightning | 1.9.5 | **Important**: Keep at this specific version [RWKV-v7/train_temp/README.md:3]() |
| deepspeed | latest | For multi-GPU optimization [README.md:126]() |
| wandb | latest | For training monitoring [RWKV-v7/train_temp/train.py:19]() |
| ninja | latest | For JIT CUDA kernel compilation [README.md:126]() |

Sources: [README.md:120-126](), [RWKV-v7/train_temp/README.md:3-6](), [RWKV-v7/train_temp/train.py:10-19]()

## Training Workflow Overview

The RWKV training process typically consists of two main stages: preparation (initialization) and the training run. The following diagram illustrates the workflow for RWKV-v7:

**RWKV-v7 Training Workflow**
```mermaid
flowchart TD
    subgraph "Stage 1: Preparation (demo-training-prepare.sh)"
        Data["Download Dataset<br/>(MiniPile .bin + .idx)"]
        InitRun["Run train.py --train_stage 1"]
        InitWeight["Generate rwkv-init.pth<br/>(Fancy Initialization)"]
    end
    
    subgraph "Stage 2: Training (demo-training-run.sh)"
        LoadInit["Load rwkv-init.pth"]
        TrainLoop["PyTorch Lightning Trainer<br/>(DeepSpeed Stage 2)"]
        WKV7Kernels["Custom CUDA Kernels<br/>(rwkv7_clampw, rwkv7_tmix)"]
        Checkpoints["Save checkpoints<br/>(rwkv-{epoch}.pth)"]
        TrainLog["train_log.txt<br/>(Loss tracking)"]
    end
    
    Data --> InitRun
    InitRun --> InitWeight
    InitWeight --> LoadInit
    LoadInit --> TrainLoop
    TrainLoop --> WKV7Kernels
    TrainLoop --> Checkpoints
    TrainLoop --> TrainLog
```

Sources: [README.md:128-151](), [RWKV-v7/train_temp/demo-training-prepare.sh:30-36](), [RWKV-v7/train_temp/demo-training-run.sh:56-62]()

### Key Training Components

**Training Script Structure for RWKV-v7**
```mermaid
graph TB
    subgraph "RWKV-v7/train_temp/"
        Prep["demo-training-prepare.sh<br/>Init script"]
        Run["demo-training-run.sh<br/>Training script"]
        Train["train.py<br/>Main entry point"]
        Model["src/model.py<br/>RWKV7 Architecture"]
    end
    
    subgraph "Logic Entities"
        Trainer["pytorch_lightning.Trainer"]
        WKV7OP["RWKV7_CLAMPW_CUDA_OP<br/>(Autograd Function)"]
        WDLogic["Weight Decay Logic<br/>(Large tensors only)"]
    end
    
    subgraph "Outputs"
        Pth["rwkv-*.pth<br/>Model Weights"]
        Log["train_log.txt<br/>Loss Metrics"]
    end
    
    Prep --> Train
    Run --> Train
    Train --> Trainer
    Trainer --> Model
    Model --> WKV7OP
    Train --> WDLogic
    Trainer --> Pth
    Trainer --> Log
```

Sources: [RWKV-v7/train_temp/train.py:10-62](), [RWKV-v7/train_temp/src/model.py:58-82](), [RWKV-v7/train_temp/README.md:65-66]()

## Inference Workflow Overview

RWKV supports multiple inference modes optimized for different use cases. RWKV-v7 provides specific scripts for these modes:

**RWKV-v7 Inference Modes**
```mermaid
flowchart TD
    subgraph "Inference Entry Points"
        DemoGPT["rwkv_v7_demo.py<br/>GPT-like mode"]
        DemoRNN["rwkv_v7_demo_rnn.py<br/>RNN mode"]
        DemoFast["rwkv_v7_demo_fast.py<br/>Fast/Hybrid mode"]
    end
    
    subgraph "Execution Strategy"
        GPTMode["Parallel Forward<br/>O(T) Complexity"]
        RNNMode["Sequential State Update<br/>O(1) Complexity"]
        FastMode["Prefill (Parallel) +<br/>Generation (Sequential)"]
    end
    
    DemoGPT --> GPTMode
    DemoRNN --> RNNMode
    DemoFast --> FastMode
```

Sources: [README.md:106-112]()

## Available Tutorials

Detailed tutorials for specific tasks are located in the following child pages:

| Page | Title | Description |
|------|-------|-------------|
| [Quick Start Guide](#7.1) | Quick Start Guide | Get up and running with basic inference and training [README.md:39](). |
| [Training RWKV-v7](#7.2) | Training RWKV-v7 | Complete guide to training RWKV-v7 on MiniPile [RWKV-v7/train_temp/README.md:1](). |
| [Training RWKV-v5](#7.3) | Training RWKV-v5 | Tutorial for training RWKV-v5 models using demo scripts [README.md:118](). |
| [Inference Examples](#7.4) | Inference Examples | Practical generation examples including chat and fast decoding [README.md:27-31](). |

## Repository Directory Structure for Tutorials

The following directories contain the primary scripts for training and inference:

**Training Scripts by Version**

| Version | Directory | Key Files |
|---------|-----------|-----------|
| RWKV-v7 | `RWKV-v7/train_temp/` | `train.py`, `demo-training-prepare.sh`, `demo-training-run.sh` [RWKV-v7/train_temp/README.md:26-34]() |
| RWKV-v5 | `RWKV-v5/` | `train.py`, `demo-training-prepare.sh` [README.md:118]() |

**Inference Demo Scripts**

| Version | File Path | Mode |
|---------|-----------|------|
| RWKV-v7 | `RWKV-v7/rwkv_v7_demo.py` | GPT-like (parallel) [README.md:108]() |
| RWKV-v7 | `RWKV-v7/rwkv_v7_demo_rnn.py` | RNN (sequential) [README.md:110]() |
| RWKV-v7 | `RWKV-v7/rwkv_v7_demo_fast.py` | Fast (hybrid) [README.md:112]() |

## Key Training Components (RWKV-v7)

For details on the specific parameters and initialization strategies used in RWKV-v7 training, see [Training RWKV-v7](#7.2).

### Training Configuration
The training process uses several key hyperparameters defined in the run scripts:
- `M_BSZ`: Micro batch size per GPU [RWKV-v7/train_temp/demo-training-run.sh:38]().
- `LR_INIT`: Initial learning rate [RWKV-v7/train_temp/demo-training-run.sh:39]().
- `GRAD_CP`: Gradient checkpointing (1 to save VRAM, 0 for speed) [RWKV-v7/train_temp/demo-training-run.sh:41]().
- `magic_prime`: A mathematical constant used for data shuffling [RWKV-v7/train_temp/demo-training-run.sh:48-49]().

### Weight Decay and Initialization
RWKV-v7 requires strict adherence to specific initialization and weight decay rules:
- **Weight Decay**: Only apply to large matrix parameters (projections) [README.md:49](), [RWKV-v7/train_temp/README.md:65]().
- **Initialization**: Use the "fancy initialization" logic found in `train.py` [README.md:50](), [RWKV-v7/train_temp/README.md:51]().

Sources: [RWKV-v7/train_temp/demo-training-run.sh:38-62](), [RWKV-v7/train_temp/README.md:51-65](), [README.md:47-51]()

---

