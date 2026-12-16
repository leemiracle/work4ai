# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dev/LEADERBOARD.md](dev/LEADERBOARD.md)
- [nanochat/tokenizer.py](nanochat/tokenizer.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to nanochat: its purpose as a minimal full-stack LLM training system, the single-complexity-dial design philosophy, and the Time-to-GPT-2 leaderboard concept that drives development. For detailed instructions on installation and running your first training, see [Getting Started](). For in-depth documentation of specific subsystems, consult the relevant sections (e.g., [Base Model Pretraining](), [Model Architecture](), [Data Pipeline]()).

**Sources:** [README.md:1-6]()

## What is nanochat?

nanochat is a minimal experimental harness for training large language models from scratch. It is designed to be:

- **Complete**: Covers the entire LLM lifecycle including tokenization, pretraining, supervised fine-tuning (SFT), reinforcement learning (RL), evaluation, and deployment [README.md:1-6]().
- **Accessible**: Runs on a single GPU node (typically 8xH100 or 8xA100) [README.md:32-35]().
- **Minimal**: The codebase is small, readable, and hackable with no configuration objects or framework abstractions [README.md:1-6]().
- **Cost-effective**: Trains a GPT-2 capability model in ~1.65 - 1.8 hours for approximately $40-$50 (vs. $43,000 in 2019) [README.md:21-24]().

The repository enables you to train your own ChatGPT-like model and interact with it through either a command-line interface ([scripts/chat_cli.py]()) or web interface ([scripts/chat_web.py]()).

### Key Capabilities

| Stage | Script | Output | Description |
|-------|--------|--------|-------------|
| Tokenization | [scripts/tok_train.py]() | `tokenizer.pkl` | Trains BPE tokenizer with 32,768 vocab using `rustbpe` [nanochat/tokenizer.py:42-61]() |
| Base Pretraining | [scripts/base_train.py]() | Base checkpoint | Trains transformer from scratch using scaling laws [README.md:6]() |
| SFT | [scripts/chat_sft.py]() | Chat checkpoint | Adapts base model for conversation using Task Mixture [nanochat/tokenizer.py:140-146]() |
| RL (Optional) | [scripts/chat_rl.py]() | Aligned checkpoint | Further aligns model using GRPO/SimPO |
| Evaluation | [scripts/base_eval.py](), [scripts/chat_eval.py]() | Metrics | Measures CORE score, val_bpb, task accuracy [README.md:12-24]() |
| Inference | [scripts/chat_cli.py](), [scripts/chat_web.py]() | Interactive chat | Deploys model for user interaction using `Engine` [nanochat/tokenizer.py:140-146]() |

**Sources:** [README.md:1-6](), [nanochat/tokenizer.py:9-21](), [nanochat/tokenizer.py:42-61]()

## The Single Complexity Dial Philosophy

nanochat's defining design principle is the **single complexity dial**: the `--depth` argument (number of transformer layers) automatically determines all other hyperparameters to produce compute-optimal models [README.md:6-8](). Users specify only the model size they want; the system calculates:

- Model width (`n_embd`), number of attention heads (`n_head`)
- Learning rates (base LR, embedding LR, with `dmodel_lr_scale`)
- Training horizon (total tokens based on scaling laws)
- Batch size (optimal for the given depth)
- Weight decay schedules
- Warmup and warmdown durations

This is implemented through scaling law formulas in `scripts/base_train.py` that map depth to optimal hyperparameters [README.md:6](). The result is that sweeping `--depth` produces a **miniseries** of compute-optimal models at various scales [README.md:88-98]().

### Depth-to-Capability Mapping

| Depth | Approximate Capability | Parameters | Training Time (8xH100) |
|-------|----------------------|------------|----------------------|
| 12 | GPT-1 scale | ~124M | ~5 minutes |
| 16 | Intermediate | ~220M | ~15 minutes |
| 20 | Approaching GPT-2 | ~343M | ~45 minutes |
| 24-26 | **GPT-2** | ~475-600M | **~1.65 - 1.8 hours** |

The philosophy eliminates the need for exhaustive hyperparameter tuning: any improvement to the codebase must work across all depths, ensuring principled changes rather than single-model overfitting [README.md:6](), [dev/LEADERBOARD.md:51-51]().

**Sources:** [README.md:6](), [README.md:88-98](), [dev/LEADERBOARD.md:51-51]()

## Time-to-GPT-2 Leaderboard

The primary development focus is the **Time-to-GPT-2** leaderboard, which tracks wall-clock time to train a model that exceeds GPT-2's CORE score of **0.256525** on an 8xH100 node [README.md:10-24]().

### Current Leaderboard (Recent Entries)

| # | Time (hours) | val_bpb | CORE | Description | Date | Commit |
|---|--------------|---------|------|-------------|------|--------|
| 0 | 168.00 | - | 0.2565 | Original OpenAI GPT-2 (1.6B) | 2019 | - |
| 4 | 2.02 | 0.71854 | 0.2571 | NVIDIA ClimbMix dataset | Mar 4 2026 | 324e69c |
| 5 | 1.80 | 0.71808 | 0.2690 | Autoresearch round 1 | Mar 9 2026 | 6ed7d1d |
| 6 | **1.65** | 0.71800 | 0.2626 | Autoresearch round 2 | Mar 14 2026 | a825e63 |

### Leaderboard Metrics

- **Time**: Wall-clock training time (`total_training_time`) excluding evaluation/logging [README.md:24](), [dev/LEADERBOARD.md:49-49]().
- **val_bpb**: Validation loss in bits-per-byte (vocabulary-size invariant metric) [README.md:100-102]().
- **CORE**: Centered accuracy across 22 ICL tasks from the DCLM paper [README.md:12-24]().

To participate, run [runs/speedrun.sh]() (which implements the current SOTA), verify `core_metric > 0.256525`, and submit a PR with improved training time [README.md:10-26]().

**Sources:** [README.md:10-25](), [dev/LEADERBOARD.md:5-5](), [dev/LEADERBOARD.md:49-49]()

## System Architecture Overview

The following diagram shows the main entry points and how they orchestrate the core subsystems:

```mermaid
graph TB
    subgraph "EntryPoints"
        ["runs/speedrun.sh"]
        ["runs/runcpu.sh"]
    end
    
    subgraph "TrainingScripts"
        ["scripts.tok_train"]
        ["scripts.base_train"]
        ["scripts.chat_sft"]
        ["scripts.chat_rl"]
    end
    
    subgraph "EvaluationScripts"
        ["scripts.base_eval"]
        ["scripts.chat_eval"]
    end
    
    subgraph "InferenceScripts"
        ["scripts.chat_cli"]
        ["scripts.chat_web"]
    end
    
    subgraph "CoreModules"
        ["nanochat.gpt.GPT"]
        ["nanochat.engine.Engine"]
        ["nanochat.dataloader.make_dataloader"]
        ["nanochat.dataset.Dataset"]
        ["nanochat.tokenizer.RustBPETokenizer"]
        ["nanochat.optim.MuonAdamW"]
        ["nanochat.checkpoint_manager.save_checkpoint"]
        ["nanochat.common.compute_init"]
    end
    
    ["runs/speedrun.sh"] --> ["scripts.tok_train"]
    ["runs/speedrun.sh"] --> ["scripts.base_train"]
    ["runs/speedrun.sh"] --> ["scripts.chat_sft"]
    ["runs/speedrun.sh"] --> ["scripts.base_eval"]
    
    ["runs/runcpu.sh"] --> ["scripts.base_train"]
    
    ["scripts.tok_train"] --> ["nanochat.tokenizer.RustBPETokenizer"]
    
    ["scripts.base_train"] --> ["nanochat.gpt.GPT"]
    ["scripts.base_train"] --> ["nanochat.dataloader.make_dataloader"]
    ["scripts.base_train"] --> ["nanochat.optim.MuonAdamW"]
    ["scripts.base_train"] --> ["nanochat.checkpoint_manager.save_checkpoint"]
    ["scripts.base_train"] --> ["nanochat.common.compute_init"]
    
    ["scripts.chat_sft"] --> ["nanochat.gpt.GPT"]
    ["scripts.chat_sft"] --> ["nanochat.dataloader.make_dataloader"]
    ["scripts.chat_sft"] --> ["nanochat.optim.MuonAdamW"]
    ["scripts.chat_sft"] --> ["nanochat.checkpoint_manager.save_checkpoint"]
    
    ["scripts.chat_rl"] --> ["nanochat.gpt.GPT"]
    
    ["scripts.base_eval"] --> ["nanochat.gpt.GPT"]
    ["scripts.base_eval"] --> ["nanochat.engine.Engine"]
    ["scripts.base_eval"] --> ["nanochat.dataloader.make_dataloader"]
    
    ["scripts.chat_eval"] --> ["nanochat.engine.Engine"]
    
    ["scripts.chat_cli"] --> ["nanochat.engine.Engine"]
    ["scripts.chat_web"] --> ["nanochat.engine.Engine"]
    
    ["nanochat.engine.Engine"] --> ["nanochat.gpt.GPT"]
    ["nanochat.dataloader.make_dataloader"] --> ["nanochat.tokenizer.RustBPETokenizer"]
```

**Entry Points and Scripts Architecture**

**Sources:** [README.md:43-60](), [runs/speedrun.sh:1-80](), [nanochat/tokenizer.py:34-35]()

### Training Pipeline Flow

The complete pipeline from raw data to deployed chat interface follows these stages:

```mermaid
graph LR
    subgraph "DataPreparation"
        ["ClimbMix-400B"]
        ["scripts.tok_train"]
    end
    
    subgraph "BasePretraining"
        ["scripts.base_train"]
        ["base_checkpoints"]
    end
    
    subgraph "SFT"
        ["scripts.chat_sft"]
        ["chatsft_checkpoints"]
    end
    
    subgraph "Deployment"
        ["scripts.chat_cli"]
    end
    
    ["ClimbMix-400B"] --> ["scripts.tok_train"]
    ["scripts.tok_train"] --> ["scripts.base_train"]
    ["ClimbMix-400B"] --> ["scripts.base_train"]
    ["scripts.base_train"] --> ["base_checkpoints"]
    ["base_checkpoints"] --> ["scripts.chat_sft"]
    ["scripts.chat_sft"] --> ["chatsft_checkpoints"]
    ["chatsft_checkpoints"] --> ["scripts.chat_cli"]
```

**Complete Training Pipeline from Data to Deployment**

Each stage is independent: base pretraining checkpoints can be evaluated directly, or used to warm-start SFT.

**Sources:** [runs/speedrun.sh:43-80](), [README.md:20-20]()

### Core Module Responsibilities

The `nanochat/` directory contains the implementation modules:

| Module | Primary Classes/Functions | Responsibility |
|--------|--------------------------|----------------|
| `gpt.py` | `GPT`, `GPTConfig` | Transformer architecture with Flash Attention 3 support. |
| `engine.py` | `Engine` | Inference engine with KV cache and sampling strategies [nanochat/tokenizer.py:140-146](). |
| `dataloader.py` | `make_dataloader` | BOS-aligned packing and distributed data loading. |
| `tokenizer.py` | `RustBPETokenizer` | BPE tokenizer using `rustbpe` for training and `tiktoken` for inference [nanochat/tokenizer.py:34-36](). |
| `optim.py` | `MuonAdamW`, `DistMuonAdamW` | Hybrid optimizer (Muon for matrices, AdamW for rest). |
| `checkpoint_manager.py` | `save_checkpoint`, `load_checkpoint` | Checkpoint I/O with rank-aware saving [dev/LEADERBOARD.md:31-31](). |
| `common.py` | `compute_init` | DDP setup and hardware-specific precision selection. |

**Sources:** [README.md:1-60](), [nanochat/tokenizer.py:34-61](), [dev/LEADERBOARD.md:31-31]()

## Precision and Hardware Support

nanochat uses an **explicit precision system** rather than PyTorch's `autocast`. The global `COMPUTE_DTYPE` variable is auto-detected based on hardware:

| Hardware | Default `COMPUTE_DTYPE` | Rationale |
|----------|------------------------|-----------|
| CUDA SM 80+ (A100, H100) | `bfloat16` | Native BF16 tensor cores |
| CUDA SM < 80 (V100, T4) | `float32` | No BF16 support; requires manual override for FP16 |
| CPU / MPS | `float32` | No reduced-precision tensor cores |

Optional **FP8 training** is available via the `--fp8` flag on Hopper+ GPUs, using `torchao` for tensorwise scaling [dev/LEADERBOARD.md:24-24](), [dev/LEADERBOARD.md:117-117]().

**Sources:** [dev/LEADERBOARD.md:24-24](), [dev/LEADERBOARD.md:117-117]()

## Key Design Decisions

nanochat makes several architectural choices that distinguish it from typical LLM frameworks:

1. **Tiktoken/RustBPE Integration**: Uses `rustbpe` for training the BPE vocabulary and `tiktoken` for high-performance inference [nanochat/tokenizer.py:34-36]().
2. **ClimbMix Dataset**: Uses NVIDIA ClimbMix 400B for pretraining to achieve faster convergence to GPT-2 capability [README.md:20-20]().
3. **Hybrid Optimization**: Employs `Muon` for internal transformer matrices to accelerate training via orthogonalization [dev/LEADERBOARD.md:117-117]().
4. **Special Token Handling**: Includes specific tokens like `<|bos|>`, `<|user_start|>`, and `<|python_start|>` to support chat and tool-use capabilities [nanochat/tokenizer.py:9-21]().
5. **Single Dial**: Depth-based scaling law auto-configures all training parameters [README.md:6]().

**Sources:** [README.md:6](), [README.md:20-20](), [nanochat/tokenizer.py:9-61]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [runs/runcpu.sh](runs/runcpu.sh)
- [runs/speedrun.sh](runs/speedrun.sh)
- [uv.lock](uv.lock)

</details>



This page guides you through the initial setup and first run of nanochat. It covers hardware prerequisites, installation using `uv`, and executing your first training run via `runs/speedrun.sh`. For detailed installation instructions, see [Installation and Setup](#2.1). For a step-by-step walkthrough of the speedrun pipeline, see [Quick Start: Running the Speedrun](#2.2). For an architectural overview of the training stages, see [Training Pipeline Overview](#2.3).

---

## Purpose and Scope

nanochat is designed to be the simplest path to training your own ChatGPT-like model end-to-end. This page provides:

- Hardware and software prerequisites
- Installation via the `uv` package manager
- Instructions for executing the full training pipeline
- Configuration of precision and device types
- Access to the trained model via CLI and web interfaces

After completing this guide, you will have trained a GPT-2 capability model (~1.5 hours on 8×H100) and be able to interact with it [runs/speedrun.sh:4-5]().

---

## Hardware and Software Prerequisites

### Supported Hardware Configurations

nanochat supports various hardware configurations with different performance characteristics:

| Configuration | Training Time (GPT-2 grade) | Primary Use Case |
|---------------|----------------------------|------------------|
| 8×H100 (80GB) | ~1.5 hours | Production speedrun [runs/speedrun.sh:4-5]() |
| Single GPU | ~12-20 hours | Budget training |
| CPU / Apple Silicon | ~30-40 minutes (tiny models) | Educational/Demo [runs/runcpu.sh:30-32]() |

**VRAM Requirements**: The speedrun assumes 80GB VRAM per GPU. For lower memory, reduce `--device-batch-size` (e.g., to 16 or 8) [runs/speedrun.sh:67]().

### Software Requirements

- **Operating System**: Linux (primary), macOS (CPU/MPS).
- **Python**: ≥3.10 [pyproject.toml:6]().
- **PyTorch**: 2.9.1 [pyproject.toml:15]().
- **CUDA**: 12.8 (recommended for GPU training) [pyproject.toml:40]().
- **uv**: Package manager for dependency management [runs/speedrun.sh:22]().

**Sources**: [pyproject.toml:6-17](), [runs/speedrun.sh:1-10](), [runs/runcpu.sh:1-10]()

---

## Installation

nanochat uses [`uv`](https://github.com/astral-sh/uv) for dependency management, providing fast, reproducible installs via hardware-specific indices [pyproject.toml:37-52]().

### Installation Flow

```mermaid
graph TB
    START["User on clean system"]
    INSTALL_UV["Install uv package manager"]
    CLONE["git clone nanochat repository"]
    
    subgraph "uv sync process"
        READ_PYPROJECT["Read pyproject.toml"]
        DECIDE{"Hardware<br/>extra?"}
        
        INSTALL_GPU["Install torch==2.9.1<br/>index: pytorch-cu128<br/>extra: gpu"]
        INSTALL_CPU["Install torch==2.9.1<br/>index: pytorch-cpu<br/>extra: cpu"]
        
        INSTALL_DEPS["Install core dependencies:<br/>tiktoken, rustbpe, numpy,<br/>wandb, pyarrow, etc."]
    end
    
    VENV_ACTIVE[".venv virtual environment<br/>activated and ready"]
    
    START --> INSTALL_UV
    INSTALL_UV --> CLONE
    CLONE --> READ_PYPROJECT
    
    READ_PYPROJECT --> DECIDE
    
    DECIDE -->|"gpu"| INSTALL_GPU
    DECIDE -->|"cpu"| INSTALL_CPU
    
    INSTALL_GPU --> INSTALL_DEPS
    INSTALL_CPU --> INSTALL_DEPS
    
    INSTALL_DEPS --> VENV_ACTIVE
```
**Sources**: [pyproject.toml:7-17](), [pyproject.toml:37-60](), [runs/speedrun.sh:21-28]()

### Step-by-Step Installation

**1. Install uv**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**2. Clone and Sync**

For GPU systems:
```bash
git clone https://github.com/karpathy/nanochat.git
cd nanochat
uv sync --extra gpu
source .venv/bin/activate
```

For CPU or Apple Silicon:
```bash
uv sync --extra cpu
source .venv/bin/activate
```

The `pyproject.toml` file defines mutually exclusive extras that pull PyTorch from specific indices [pyproject.toml:64-69]().

**Sources**: [pyproject.toml:37-69](), [runs/speedrun.sh:22-28]()

---

## Configuration Options

### Precision and Performance

nanochat explicitly manages precision to optimize for modern hardware via environment variables and CLI flags.

| Feature | Description | Requirement |
|----------|--------------|-----------|
| **FP8** | Tensorwise scaling for Linear layers | H100 GPUs [runs/speedrun.sh:67]() |
| **NANOCHAT_BASE_DIR** | Cache directory for datasets and checkpoints | Default: `~/.cache/nanochat` [runs/speedrun.sh:15]() |
| **WANDB_RUN** | Logging run name | Optional (defaults to `dummy`) [runs/speedrun.sh:37-40]() |

### Key Training Flags

| Flag | Purpose | Default |
|------|---------|---------|
| `--depth` | Complexity dial: sets layers and scales width/LR | Required [runs/speedrun.sh:67]() |
| `--target-param-data-ratio` | Controls training horizon (tokens per parameter) | 10.5 |
| `--device-batch-size` | Batch size per GPU | 32 (GPU) / 16 (CPU) |
| `--fp8` | Enable FP8 training (Hopper only) | False |

**Sources**: [runs/speedrun.sh:13-17](), [runs/speedrun.sh:67](), [runs/runcpu.sh:32-44]()

---

## Running Your First Training Pipeline

### The Speedrun Script: runs/speedrun.sh

The `runs/speedrun.sh` script implements the complete end-to-end pipeline on an 8-GPU node [runs/speedrun.sh:4]().

```mermaid
graph LR
    SPEEDRUN["runs/speedrun.sh<br/>Orchestration"]
    
    subgraph "Data & Tokenizer"
        DATA["python -m nanochat.dataset<br/>Download ClimbMix shards"]
        TOK["python -m scripts.tok_train<br/>Train BPE Tokenizer"]
    end
    
    subgraph "Base Pretraining"
        BASE["torchrun -m scripts.base_train<br/>--depth=24 --fp8"]
    end
    
    subgraph "Fine-tuning"
        SFT["torchrun -m scripts.chat_sft<br/>Chat capability"]
    end
    
    subgraph "Inference"
        CLI["python -m scripts.chat_cli<br/>Interactive Chat"]
    end
    
    SPEEDRUN --> DATA
    DATA --> TOK
    TOK --> BASE
    BASE --> SFT
    SFT --> CLI
```
**Sources**: [runs/speedrun.sh:45-79]()

### Execution

**1. Run the speedrun**

```bash
bash runs/speedrun.sh
```

**2. Chat with the model**

```bash
python -m scripts.chat_cli -p "Why is the sky blue?"
```

**Sources**: [runs/speedrun.sh:7-11](), [runs/speedrun.sh:79]()

---

## Running on CPU (Educational Demo)

For local development on laptops, `runs/runcpu.sh` provides a tuned configuration that completes in ~40 minutes on high-end Macbooks [runs/runcpu.sh:30-48]().

```bash
bash runs/runcpu.sh
```

This script uses a smaller `--depth=6` model and a reduced sequence length to fit CPU constraints [runs/runcpu.sh:33-36]().

**Sources**: [runs/runcpu.sh:1-58]()

---

## Next Steps

- **[Installation and Setup](#2.1)**: Detailed environment configuration and dependency management.
- **[Quick Start: Running the Speedrun](#2.2)**: Step-by-step walkthrough of the full training pipeline.
- **[Training Pipeline Overview](#2.3)**: High-level explanation of the stages from pretraining to chat.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides detailed instructions for installing nanochat and its dependencies. It covers the use of the `uv` package manager, handling CPU vs GPU PyTorch variants, and configuring the environment for training or inference. For running the complete training pipeline after installation, see [Quick Start: Running the Speedrun]().

## Prerequisites

Nanochat requires Python 3.10 or higher [pyproject.toml:6](). The system is designed to work on three hardware configurations:

| Hardware Type | Precision | Use Case |
|---------------|-----------|----------|
| NVIDIA GPU (SM80+) | BF16 | Training and inference |
| NVIDIA GPU (pre-Ampere) | FP32 | Inference only (limited training support) |
| CPU / Apple MPS | FP32 | Inference and lightweight testing |

**Sources:** [pyproject.toml:6]()

## Installing the uv Package Manager

Nanochat uses `uv` as its package manager for fast, reliable dependency resolution. If you don't have `uv` installed:

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Verify installation
uv --version
```

**Sources:** [pyproject.toml:37-70]()

## Installing Dependencies

### Basic Installation Flow

The following diagram illustrates how `uv` resolves the environment based on the requested hardware extras defined in the configuration [pyproject.toml:53-60]().

**Dependency Resolution Flow**
```mermaid
graph TB
    START["User: uv sync"]
    
    DETECT["uv detects hardware"]
    
    CPU_DECISION{"CPU or GPU?"}
    
    CPU_INSTALL["Install torch from<br/>'pytorch-cpu' index<br/>--extra cpu"]
    
    GPU_INSTALL["Install torch from<br/>'pytorch-cu128' index<br/>--extra gpu"]
    
    BASE_DEPS["Install base dependencies:<br/>numpy, rustbpe, tiktoken,<br/>wandb, psutil, pyarrow, etc."]
    
    LOCK["Generate/verify uv.lock"]
    
    COMPLETE["Installation complete"]
    
    START --> DETECT
    DETECT --> CPU_DECISION
    CPU_DECISION -->|CPU| CPU_INSTALL
    CPU_DECISION -->|GPU| GPU_INSTALL
    CPU_INSTALL --> BASE_DEPS
    GPU_INSTALL --> BASE_DEPS
    BASE_DEPS --> LOCK
    LOCK --> COMPLETE
```

**Sources:** [pyproject.toml:37-70]()

### Installing for GPU Training

For NVIDIA GPUs with CUDA 12.8 support:

```bash
# Clone the repository
git clone https://github.com/karpathy/nanochat.git
cd nanochat

# Install with GPU support
uv sync --extra gpu
```

This installs PyTorch 2.9.1 [pyproject.toml:15]() with CUDA 12.8 binaries from the custom index `pytorch-cu128` located at `https://download.pytorch.org/whl/cu128` [pyproject.toml:48-51]().

**Sources:** [pyproject.toml:15](), [pyproject.toml:48-51](), [pyproject.toml:58-60]()

### Installing for CPU-Only Usage

For CPU-only environments (development, testing, or lightweight inference):

```bash
# Install with CPU support
uv sync --extra cpu
```

This installs PyTorch 2.9.1 [pyproject.toml:15]() with CPU-only binaries from the `pytorch-cpu` index at `https://download.pytorch.org/whl/cpu` [pyproject.toml:43-46]().

**Sources:** [pyproject.toml:15](), [pyproject.toml:43-46](), [pyproject.toml:54-57]()

### Understanding the CPU/GPU Conflict Resolution System

The `pyproject.toml` defines a conflict between `cpu` and `gpu` extras to prevent installing both PyTorch variants simultaneously [pyproject.toml:64-69](). This is enforced in the `uv.lock` file through resolution markers that ensure only one set of hardware-specific dependencies is active [uv.lock:27-30]().

**Hardware Variant Conflict Logic**
```mermaid
graph LR
    subgraph "pyproject.toml Configuration"
        SOURCES["[tool.uv.sources]<br/>torch variants"]
        
        CPU_EXTRA["[project.optional-dependencies]<br/>'cpu' extra"]
        
        GPU_EXTRA["[project.optional-dependencies]<br/>'gpu' extra"]
        
        CONFLICTS["[tool.uv.conflicts]<br/>Mutual exclusion"]
    end
    
    subgraph "PyTorch Indices"
        CPU_INDEX["'pytorch-cpu'<br/>download.pytorch.org/whl/cpu"]
        
        GPU_INDEX["'pytorch-cu128'<br/>download.pytorch.org/whl/cu128"]
    end
    
    subgraph "Resolution"
        SINGLE_TORCH["Single 'torch==2.9.1'<br/>installation"]
    end
    
    SOURCES --> CPU_INDEX
    SOURCES --> GPU_INDEX
    
    CPU_EXTRA --> CPU_INDEX
    GPU_EXTRA --> GPU_INDEX
    
    CONFLICTS --> CPU_EXTRA
    CONFLICTS --> GPU_EXTRA
    
    CPU_INDEX --> SINGLE_TORCH
    GPU_INDEX --> SINGLE_TORCH
```

The conflict mechanism ensures that `uv sync --extra cpu` and `uv sync --extra gpu` cannot both be active, preventing version conflicts and disk space waste [pyproject.toml:64-69]().

**Sources:** [pyproject.toml:37-70](), [uv.lock:27-30]()

## Core Dependencies

Nanochat's core dependencies are managed in `pyproject.toml` [pyproject.toml:7-17]():

| Category | Packages | Purpose |
|----------|----------|---------|
| Data Processing | `pyarrow`, `numpy` | Data loading and shard handling |
| Tokenization | `rustbpe`, `tiktoken` | BPE tokenizer training and inference |
| Deep Learning | `torch==2.9.1` | Core PyTorch framework |
| Optimization | `kernels` | Specialized CUDA kernels |
| Utilities | `psutil`, `filelock` | System monitoring and multi-process locks |
| Experiment Tracking | `wandb` | Optional training metrics logging |
| Development | `pytest`, `ipykernel`, `matplotlib`, `python-dotenv` | Testing and notebook support |

**Sources:** [pyproject.toml:7-17](), [pyproject.toml:19-25]()

## Environment Configuration

### Precision Control

The system supports explicit precision control. While not explicitly defined in the provided `pyproject.toml`, the project uses `COMPUTE_DTYPE` systems to handle hardware-specific precision selection.

### Optional: Weights & Biases Integration

For experiment tracking with Weights & Biases, the `wandb` package is included in dependencies [pyproject.toml:16]():

```bash
# Set your API key
export WANDB_API_KEY=your_key_here

# Or disable wandb entirely
export WANDB_MODE=disabled
```

**Sources:** [pyproject.toml:16]()

## Verifying Installation

After installation, verify that all components are working:

```bash
# Activate the uv virtual environment
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows

# Check Python version
python --version  # Should be 3.10+ [pyproject.toml:6]

# Check PyTorch installation and CUDA availability
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"

# Check core dependencies
python -c "import numpy, rustbpe, tiktoken; print('Core dependencies OK')"
```

Expected output for GPU installation:
```
Python 3.10.x (or higher)
PyTorch: 2.9.1
CUDA available: True
Core dependencies OK
```

**Sources:** [pyproject.toml:6](), [pyproject.toml:15]()

## Development Installation

For contributors who need testing capabilities, `pytest` is provided in the `dev` dependency group [pyproject.toml:23](). The test suite is configured to look in the `tests` directory [pyproject.toml:31]().

```bash
# Install with dev dependencies
uv sync --extra gpu --group dev  # or --extra cpu --group dev

# Run tests to verify
pytest
```

The test configuration in `pyproject.toml` defines markers such as `slow` for long-running tests [pyproject.toml:28-30]() and specifies patterns for test discovery [pyproject.toml:32-34]().

**Sources:** [pyproject.toml:19-25](), [pyproject.toml:27-34]()

## Dependency Resolution and Lock File

The `uv.lock` file provides cryptographic hashes and pinned versions for every dependency in the tree [uv.lock:1-26](). It handles complex resolution markers to ensure that specific extras (like `gpu` vs `cpu`) result in the correct wheel selection for the target platform [uv.lock:4-26]().

**Lockfile and Sync Architecture**
```mermaid
graph TB
    PYPROJECT["'pyproject.toml'<br/>Dependency specifications<br/>Version constraints"]
    
    UV_RESOLVE["'uv' resolver"]
    
    LOCK["'uv.lock'<br/>Exact pinned versions<br/>Content hashes"]
    
    INSTALL["Installation<br/>Reproducible environment"]
    
    PYPROJECT --> UV_RESOLVE
    UV_RESOLVE --> LOCK
    LOCK --> INSTALL
    
    UPDATE["'uv lock --upgrade'<br/>Update dependencies"]
    UPDATE -.-> UV_RESOLVE
```

The `uv.lock` file ensures reproducible installations across different machines by resolving specific platform markers and extras [uv.lock:4-26](). To update dependencies:

```bash
# Update all dependencies to latest compatible versions
uv lock --upgrade

# Then sync to install updated versions
uv sync --extra gpu  # or --extra cpu
```

**Sources:** [pyproject.toml:1-70](), [uv.lock:1-30]()

---

# Page: Quick Start: Running the Speedrun

# Quick Start: Running the Speedrun

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runs/runcpu.sh](runs/runcpu.sh)
- [runs/speedrun.sh](runs/speedrun.sh)

</details>



## Purpose and Scope

This page walks through executing [runs/speedrun.sh:1-80](), the complete end-to-end pipeline that trains a GPT-2 grade language model from scratch in approximately 1.5 hours on an 8xH100 GPU node. The speedrun encompasses data download, tokenizer training, base model pretraining, and supervised fine-tuning (SFT).

For detailed explanations of each training phase, see **2.3 Training Pipeline Overview**. For installation instructions and hardware requirements, see **2.1 Installation and Setup**. For information about the evaluation metrics and leaderboard criteria, see **9.2 Time-to-GPT-2 Leaderboard**.

**Sources**: [runs/speedrun.sh:1-80]()

---

## Prerequisites

Before running the speedrun, ensure the environment meets these specifications:

| Requirement | Specification | Notes |
|------------|---------------|-------|
| **Hardware** | 8xH100 GPUs (80GB each) | Optimized for Hopper [runs/speedrun.sh:4](). |
| **Disk Space** | ~20GB free | For data shards (~17GB) + checkpoints [runs/speedrun.sh:53-54](). |
| **Memory** | Sufficient RAM | For data loading and preprocessing [runs/speedrun.sh:50](). |
| **Network** | Stable connection | To download ClimbMix dataset shards [runs/speedrun.sh:50-54](). |
| **Optional** | wandb account | For experiment tracking and visualization [runs/speedrun.sh:31-40](). |

**Sources**: [runs/speedrun.sh:1-60]()

---

## Launching the Speedrun

### Basic Launch

The simplest way to start the speedrun:

```bash
bash runs/speedrun.sh
```
[runs/speedrun.sh:6-7]()

### Recommended: Screen Session Launch

Since the run takes ~1.5 hours, it is recommended to use a screen session with logging to prevent interruption:

```bash
screen -L -Logfile runs/speedrun.log -S speedrun bash runs/speedrun.sh
```
[runs/speedrun.sh:8-9]()

### With wandb Logging

To enable Weights & Biases logging for experiment tracking, set the `WANDB_RUN` environment variable:

```bash
# First, ensure you're logged in
wandb login

# Then launch
WANDB_RUN=speedrun_v1 bash runs/speedrun.sh
```
If `WANDB_RUN` is not set, the script defaults to `"dummy"`, which disables wandb logging [runs/speedrun.sh:37-40]().

**Sources**: [runs/speedrun.sh:6-40]()

---

## Environment Configuration

### Speedrun Execution Flow

```mermaid
flowchart TD
    Start["bash runs/speedrun.sh"] --> EnvSetup["Environment Setup"]
    
    EnvSetup --> SetOMP["export OMP_NUM_THREADS=1"]
    EnvSetup --> SetBase["export NANOCHAT_BASE_DIR"]
    SetOMP --> UVSetup
    SetBase --> UVSetup
    
    UVSetup["Python Environment Setup"] --> CheckUV{"uv installed?"}
    CheckUV -->|No| InstallUV["curl -LsSf https://astral.sh/uv/install.sh | sh"]
    CheckUV -->|Yes| CheckVenv
    InstallUV --> CheckVenv
    
    CheckVenv{"'.venv' exists?"} -->|No| CreateVenv["uv venv"]
    CheckVenv -->|Yes| SyncDeps
    CreateVenv --> SyncDeps
    
    SyncDeps["uv sync --extra gpu"] --> Activate["source .venv/bin/activate"]
    
    Activate --> WandbCheck{"WANDB_RUN set?"}
    WandbCheck -->|No| DefaultWandb["WANDB_RUN='dummy'"]
    WandbCheck -->|Yes| PhaseOne["Phase 1: Tokenizer"]
    DefaultWandb --> PhaseOne
    
    PhaseOne --> PhaseTwo["Phase 2: Base Pretraining"]
    PhaseTwo --> PhaseThree["Phase 3: SFT"]
    PhaseThree --> End["Complete"]
```

The speedrun sets critical environment variables at [runs/speedrun.sh:14-16]():
- **`OMP_NUM_THREADS=1`**: Prevents OpenMP from spawning excessive threads that interfere with PyTorch's parallelism.
- **`NANOCHAT_BASE_DIR`**: Defaults to `~/.cache/nanochat`, where all intermediate artifacts (data shards, checkpoints, tokenizer) are stored.

### Python Virtual Environment Setup

The speedrun handles dependency installation via `uv` at [runs/speedrun.sh:21-28]():
1. **Install uv**: Downloads and installs the `uv` package manager if missing.
2. **Create `.venv`**: Creates a local virtual environment.
3. **Install dependencies**: Runs `uv sync --extra gpu` to install PyTorch with CUDA support and all project dependencies.
4. **Activate environment**: Sources `.venv/bin/activate` so subsequent Python commands use the correct environment.

**Sources**: [runs/speedrun.sh:14-28]()

---

## The Three-Phase Pipeline

### Phase 1: Tokenizer Training

#### Data Download and Tokenizer Training Flow

```mermaid
flowchart LR
    subgraph "Initial Download"
        DownloadCmd1["python -m nanochat.dataset -n 8"]
        DownloadCmd1 --> Shards8["8 parquet shards<br/>~2B characters<br/>~800MB on disk"]
    end
    
    subgraph "Background Download"
        DownloadCmd2["python -m nanochat.dataset -n 170 &"]
        DownloadCmd2 --> Shards170["170 parquet shards<br/>~17GB on disk"]
        SavePID["DATASET_DOWNLOAD_PID=$!"]
        DownloadCmd2 --> SavePID
    end
    
    subgraph "Tokenizer Training"
        Shards8 --> TokTrain["python -m scripts.tok_train"]
        TokTrain --> Tokenizer["RustBPETokenizer<br/>vocab_size=32768<br/>Saved to tokenizer/"]
        Tokenizer --> TokEval["python -m scripts.tok_eval"]
    end
    
    Shards170 --> WaitCmd["wait $DATASET_DOWNLOAD_PID"]
    TokEval --> WaitCmd
```

Phase 1 executes the following at [runs/speedrun.sh:50-64]():
1. **Initial Download**: Downloads 8 shards (~2B characters) for tokenizer training using `nanochat.dataset` [runs/speedrun.sh:50]().
2. **Background Download**: Immediately kicks off a background process to download 170 shards required for the full pretraining [runs/speedrun.sh:54]().
3. **`scripts.tok_train`**: Trains a `RustBPETokenizer` with `vocab_size=32768` on the initial 8 shards [runs/speedrun.sh:57]().
4. **`scripts.tok_eval`**: Evaluates tokenizer compression ratio on news, code, and math samples [runs/speedrun.sh:59]().

**Sources**: [runs/speedrun.sh:50-64]()

---

### Phase 2: Base Model Pretraining

#### Pretraining Command Breakdown

The base pretraining is executed via `torchrun` at [runs/speedrun.sh:67]():

```bash
torchrun --standalone --nproc_per_node=8 -m scripts.base_train -- \
    --depth=24 \
    --target-param-data-ratio=8 \
    --device-batch-size=16 \
    --fp8 \
    --run=$WANDB_RUN
```

**Command Component Analysis**:

| Component | Purpose | Notes |
|-----------|---------|-------|
| `--nproc_per_node=8` | Spawns 8 processes | One per GPU in the node [runs/speedrun.sh:67](). |
| `--depth=24` | Model size | Controls hyperparameters via scaling laws [runs/speedrun.sh:67](). |
| `--target-param-data-ratio=8` | Training horizon | Ratio of tokens to parameters; 8 is slightly undertrained to beat GPT-2 [runs/speedrun.sh:66-67](). |
| `--device-batch-size=16` | Sequences per GPU | Local batch size before accumulation [runs/speedrun.sh:67](). |
| `--fp8` | Enable FP8 training | Uses `torchao` for hardware acceleration on H100 [runs/speedrun.sh:67](). |

#### Base Model Evaluation

After training, the model is evaluated at [runs/speedrun.sh:69]():
- **CORE metric**: Accuracy on a suite of benchmarks.
- **BPB**: Bits-per-byte on train/val splits.
- **Sampling**: Generates example completions to verify text quality.

**Sources**: [runs/speedrun.sh:66-70]()

---

### Phase 3: Supervised Fine-Tuning (SFT)

The SFT phase executes at [runs/speedrun.sh:75-76]():
1. **`scripts.chat_sft`**: Loads the base model checkpoint and fine-tunes it to teach the model conversation special tokens, tool use, and multiple-choice formatting [runs/speedrun.sh:72-75]().
2. **`scripts.chat_eval`**: Evaluates the resulting chat model to verify instruction-following capabilities [runs/speedrun.sh:76]().

**Sources**: [runs/speedrun.sh:72-76]()

---

## Interacting with Your Trained Model

### Command Line Interface

After the speedrun completes, you can chat with the model via the CLI:

```bash
python -m scripts.chat_cli -p "Why is the sky blue?"
```
[runs/speedrun.sh:79-80]()

### CPU/Macbook Alternative

For local testing on hardware without 8xH100 GPUs, `runs/runcpu.sh` provides a scaled-down version that trains a 6-layer model in approximately 40 minutes on an M3 Max [runs/runcpu.sh:1-58]().

Key differences in `runs/runcpu.sh`:
- Uses `uv sync --extra cpu` [runs/runcpu.sh:18]().
- Smaller model architecture (`--depth=6`, `--head-dim=64`) [runs/runcpu.sh:33-34]().
- Shorter training horizon (`--num-iterations=5000`) [runs/runcpu.sh:43]().
- Skips distributed `torchrun` in favor of single-process `python` calls [runs/runcpu.sh:32]().

**Sources**: [runs/speedrun.sh:79-80](), [runs/runcpu.sh:1-58]()

---

# Page: Training Pipeline Overview

# Training Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [runs/runcpu.sh](runs/runcpu.sh)
- [runs/speedrun.sh](runs/speedrun.sh)

</details>



**Purpose and Scope**: This page provides a high-level overview of nanochat's training pipeline that transforms raw text data into a deployable chat model. The pipeline is designed for speed and efficiency, capable of reaching GPT-2 grade performance in approximately 2 hours on an 8xH100 GPU node [README.md:12-24](). For detailed configuration and training mechanics of base pretraining, see **3. Base Model Pretraining**. For supervised fine-tuning implementation details, see **7. Supervised Fine-Tuning (SFT)**.

## Pipeline Architecture

The nanochat training pipeline consists of three primary sequential phases, with an optional reinforcement learning stage. These are orchestrated by `runs/speedrun.sh` [runs/speedrun.sh:1-80](). Each phase produces artifacts consumed by the next:

### Data Flow and Code Entity Mapping
The following diagram bridges the conceptual training stages with the specific scripts and data structures used in the codebase.

```mermaid
graph LR
    subgraph "Phase 1: Tokenizer Training"
        RawData["ClimbMix-400B<br/>Raw Parquet Shards"]
        TokScript["scripts.tok_train"]
        TokArtifact["tokenizer.json<br/>vocab_size=32768"]
        
        RawData --> TokScript
        TokScript --> TokArtifact
    end
    
    subgraph "Phase 2: Base Pretraining"
        BaseScript["scripts.base_train<br/>torchrun --nproc_per_node=8"]
        BaseArtifact["base_checkpoints/d24/<br/>model.pt + optim_rank*.pt"]
        
        RawData --> BaseScript
        TokArtifact --> BaseScript
        BaseScript --> BaseArtifact
    end
    
    subgraph "Phase 3: Supervised Fine-Tuning"
        SFTData["TaskMixture:<br/>SmolTalk, MMLU, GSM8K,<br/>identity_conversations.jsonl"]
        SFTScript["scripts.chat_sft<br/>torchrun --nproc_per_node=8"]
        SFTArtifact["chatsft_checkpoints/d24/<br/>model.pt + optim_rank*.pt"]
        
        BaseArtifact --> SFTScript
        TokArtifact --> SFTScript
        SFTData --> SFTScript
        SFTScript --> SFTArtifact
    end

    subgraph "Phase 4: Optional RL"
        RLScript["scripts.chat_rl<br/>GRPO-style Reinforce"]
        RLArtifact["rl_checkpoints/d24/<br/>model.pt"]
        
        SFTArtifact --> RLScript
        RLScript --> RLArtifact
    end
```

**Sources**: [runs/speedrun.sh:1-80](), [README.md:12-24](), [scripts/chat_cli.py:1-101]()

---

## Phase 1: Tokenizer Training

### Inputs and Execution

Phase 1 trains a Byte-Pair Encoding (BPE) tokenizer. It operates on a subset of the pretraining corpus to allow training to begin while the full dataset is still downloading [runs/speedrun.sh:45-57]().

| Component | Details |
|-----------|---------|
| **Script** | `scripts.tok_train` [runs/speedrun.sh:57]() |
| **Input Data** | First 2B characters of ClimbMix-400B [runs/speedrun.sh:45-50]() |
| **Vocabulary Size** | 32,768 tokens (2^15) [runs/speedrun.sh:56]() |
| **Data Fetching** | `nanochat.dataset` handles shard downloading [runs/speedrun.sh:50-54]() |

```mermaid
graph TB
    Download["python -m nanochat.dataset -n 8"]
    ParallelDownload["python -m nanochat.dataset -n 170 &<br/>(background process)"]
    Train["python -m scripts.tok_train"]
    
    Download --> Train
    Download --> ParallelDownload
    Train --> Output["tokenizer.json<br/>$NANOCHAT_BASE_DIR/tokenizer/"]
```

**Sources**: [runs/speedrun.sh:43-60](), [nanochat/dataset.py]()

### Output Artifacts

- **`tokenizer.json`**: BPE vocabulary and merge rules.
- **Evaluation**: The script `scripts.tok_eval` is run immediately after training to report compression ratios and verify the vocabulary [runs/speedrun.sh:59]().

---

## Phase 2: Base Model Pretraining

### The Complexity Dial

The `--depth` parameter is the central "complexity dial" that auto-configures the transformer architecture and training hyperparameters [README.md:6](). `scripts.base_train` uses this to calculate width, heads, batch size, and learning rates [README.md:6]().

| Target | Depth | Approx Params | Purpose |
|--------|-------|---------------|---------|
| GPT-1 Size | 12 | ~125M | Quick research iterations [README.md:88-92]() |
| Speedrun | 24 | ~730M | Default leaderboard target [runs/speedrun.sh:67]() |
| GPT-2 Grade | 26 | ~850M | High-capability target [README.md:6]() |

### Data Loading and Optimization

The pretraining phase utilizes the ClimbMix dataset [README.md:20](). Training is optimized using a hybrid approach (Muon for matrices, AdamW for others) and can utilize `--fp8` precision for improved throughput [runs/speedrun.sh:67](). Periodic evaluation is performed using the CORE metric via `scripts.base_eval` [runs/speedrun.sh:69]().

**Sources**: [README.md:6-24](), [runs/speedrun.sh:62-70]()

---

## Phase 3: Supervised Fine-Tuning (SFT)

### Transition to Chat

SFT transitions the model from next-token prediction to a conversational agent by teaching it special tokens and instruction following [runs/speedrun.sh:72-75]().

- **Tool Use**: Models are taught to use a calculator or execute code via specific task mixtures [runs/speedrun.sh:72]().
- **Task Mixture**: SFT combines multiple data sources including conversation datasets (SmolTalk) and reasoning tasks [runs/speedrun.sh:75]().
- **Evaluation**: The `scripts.chat_eval` script measures the performance of the SFT model on conversational benchmarks [runs/speedrun.sh:76]().

### Chat State Machine

The model uses a specific state machine for multi-turn dialogue, wrapping user and assistant turns in start/end tokens during generation in `scripts.chat_cli` [scripts/chat_cli.py:30-32]().

**Sources**: [runs/speedrun.sh:72-76](), [scripts/chat_cli.py:30-32]()

---

## Phase 4: Optional Reinforcement Learning (RL)

For specific reasoning tasks like GSM8K, an optional RL stage can be applied. While not in the primary `speedrun.sh` flow, it is a supported stage for advanced capability tuning.

### RL Implementation: Simplified REINFORCE

The RL implementation is a simplified on-policy algorithm that focuses on maximizing rewards (correct answers) using a policy gradient approach.

| Feature | Implementation |
|---------|----------------|
| **Task** | Typically GSM8K (math word problems) |
| **Rollouts** | Batched generation via `Engine.generate_batch` |
| **Reward** | Binary or scalar based on correct output execution/parsing |
| **Advantage** | `(reward - mean_reward)` used to scale gradients |

### RL Data Flow and Entities

```mermaid
graph TD
    SFTModel["GPT Model (from SFT)"]
    Prompt["Task.train_task[example_idx]"]
    Engine["Engine.generate_batch"]
    Reward["Task.reward()"]
    Grad["Policy Gradient Update<br/>(Muon + AdamW)"]
    
    SFTModel --> Prompt
    Prompt --> Engine
    Engine --> Reward
    Reward --> Grad
    Grad --> SFTModel
```

**Sources**: [README.md:1-6](), [runs/speedrun.sh:72-76]()

---

## Resumption and Checkpointing

All training scripts utilize a centralized checkpointing strategy to handle distributed state and loading across phases.

- **Loading**: Models are loaded via a standard utility that handles locating the correct checkpoint from previous phases (e.g., `scripts.chat_sft` loading the output of `scripts.base_train`) [runs/speedrun.sh:75]().
- **Inference**: The `Engine` class (in `nanochat/engine.py`) is used across SFT evaluation and CLI scripts to provide a unified interface for token generation [scripts/chat_cli.py:35]().

**Sources**: [runs/speedrun.sh:1-80](), [scripts/chat_cli.py:27-35]()

---

# Page: Base Model Pretraining

# Base Model Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/base_train.py](scripts/base_train.py)

</details>



## Purpose and Scope

Base model pretraining is the core training phase that produces GPT-2-level language modeling capability. This stage trains a transformer model on the **ClimbMix-400B** dataset [scripts/base_train.py:20]() to predict next tokens, establishing general language understanding before conversational fine-tuning.

The primary entry point is `scripts/base_train.py`, which orchestrates all aspects of pretraining: model initialization, data loading, optimization, distributed training, evaluation, and checkpointing. This page provides a comprehensive overview of the base pretraining system. For detailed implementation coverage, see the subsections:

- **[Base Training Script Architecture](#3.1)**: Deep dive into `base_train.py` structure, CLI arguments, initialization flow, and main training loop.
- **[The Complexity Dial: Auto-Configuration System](#3.2)**: How the `--depth` parameter controls all hyperparameters via empirical scaling laws [scripts/base_train.py:248-355]().
- **[Training Loop and Optimization Steps](#3.3)**: Detailed walkthrough of gradient accumulation, forward/backward passes, and optimizer stepping [scripts/base_train.py:500-533]().
- **[Evaluation and Checkpointing During Training](#3.4)**: Periodic validation, CORE metric evaluation, sampling, and checkpoint management [scripts/base_train.py:417-491]().

For related systems, see:
- Model architecture: [GPT Transformer Architecture](#4.1)
- Optimizer details: [MuonAdamW Hybrid Optimizer](#5.1)
- Data pipeline: [BOS-Aligned Best-Fit DataLoader](#6.2)
- Next pipeline stage: [SFT Training Script](#7.1)

---

## System Architecture Overview

The `base_train.py` script integrates eight major subsystems into a unified training pipeline. The architecture emphasizes explicit control over precision, distributed training, and scaling law-based auto-configuration.

**Component Integration and Data Flow**

```mermaid
graph TB
    subgraph "scripts/base_train.py"
        MAIN["Main Training Loop<br/>lines 408-587"]
    end
    
    subgraph "Model (nanochat/gpt.py)"
        GPT["GPT(GPTConfig)<br/>Transformer model"]
        SETUP_OPT["setup_optimizer()<br/>→ MuonAdamW"]
        NUM_PARAMS["num_scaling_params()<br/>transformer_matrices + lm_head"]
        ESTIMATE_FLOPS["estimate_flops()<br/>FLOPs per token"]
    end
    
    subgraph "Data (nanochat/dataloader.py)"
        TRAIN_LOADER["tokenizing_distributed_data_loader_with_state_bos_bestfit<br/>resume_state_dict support"]
        VAL_LOADER["tokenizing_distributed_data_loader_bos_bestfit<br/>validation split"]
        GET_TOK["get_tokenizer()<br/>nanochat/tokenizer.py"]
    end
    
    subgraph "Optimization (nanochat/optim.py)"
        MUONADAMW["MuonAdamW<br/>Muon for matrices<br/>AdamW for embeddings"]
    end
    
    subgraph "Evaluation (scripts/base_eval.py, nanochat/loss_eval.py)"
        EVAL_BPB["evaluate_bpb(model, val_loader)<br/>bits per byte"]
        EVAL_CORE["evaluate_core(model, tokenizer)<br/>22-task metric"]
        ENGINE_GEN["Engine(model, tokenizer)<br/>generate_batch()"]
    end
    
    subgraph "Infrastructure (nanochat/)"
        COMPUTE_INIT["compute_init(device_type)<br/>common.py: DDP setup"]
        SAVE_CKPT["save_checkpoint()<br/>checkpoint_manager.py"]
        LOAD_CKPT["load_checkpoint()<br/>checkpoint_manager.py"]
        FP8_CONV["convert_to_float8_training<br/>fp8.py or torchao"]
    end
    
    MAIN --> COMPUTE_INIT
    MAIN --> GPT
    MAIN --> SETUP_OPT
    MAIN --> TRAIN_LOADER
    MAIN --> VAL_LOADER
    MAIN --> EVAL_BPB
    MAIN --> EVAL_CORE
    MAIN --> ENGINE_GEN
    MAIN --> SAVE_CKPT
    MAIN --> LOAD_CKPT
    MAIN --> FP8_CONV
    
    GPT --> SETUP_OPT
    GPT --> NUM_PARAMS
    GPT --> ESTIMATE_FLOPS
    SETUP_OPT --> MUONADAMW
    
    GET_TOK --> TRAIN_LOADER
    GET_TOK --> VAL_LOADER
    GET_TOK --> EVAL_CORE
    GET_TOK --> ENGINE_GEN
```

**Sources:** [scripts/base_train.py:1-623](), [nanochat/dataloader.py:74-162]()

**Script Execution Phases:**

1. **Initialization [scripts/base_train.py:84-324]()**: 
   - DDP setup via `compute_init()` [scripts/base_train.py:86]().
   - Model construction: `build_model_meta(depth)` → `GPT(config)` [scripts/base_train.py:129-143]().
   - Scaling laws: compute `target_tokens`, `total_batch_size`, LR scaling [scripts/base_train.py:248-303]().
   - Optimizer setup: `model.setup_optimizer()` → `MuonAdamW` [scripts/base_train.py:307-315]().
   - Optional FP8 conversion: `convert_to_float8_training(model)` [scripts/base_train.py:173-192]().
   - Data loaders: `tokenizing_distributed_data_loader_with_state_bos_bestfit()` [scripts/base_train.py:329-332]().

2. **Training Loop [scripts/base_train.py:408-587]()**: 
   - Gradient accumulation over micro-batches [scripts/base_train.py:502-510]().
   - Periodic evaluation: `evaluate_bpb()`, `evaluate_core()`, `Engine.generate_batch()`.
   - Dynamic scheduling: LR warmup/warmdown, momentum ramp, weight decay cosine.
   - Checkpoint saving: `save_checkpoint()` at intervals or end.

3. **Cleanup [scripts/base_train.py:620-622]()**: 
   - Wandb logging finalization and `compute_cleanup()` for distributed teardown.

Detailed breakdowns of each phase are in subsection [Base Training Script Architecture](#3.1).

---

## Command-Line Interface

The script exposes 30+ CLI arguments [scripts/base_train.py:41](), organized into seven categories. The `--depth` parameter serves as the "complexity dial" that auto-configures batch size, learning rates, and training duration via scaling laws.

**Key Configuration Parameters**

| Category | Critical Parameters | Default | Auto-Configured By `--depth` |
|----------|---------------------|---------|------------------------------|
| **Model** | `--depth` | 20 | ❌ (user must set) |
| | `--max-seq-len` | 2048 | ❌ |
| | `--window-pattern` | "SSSL" | ❌ |
| **Training Horizon** | `--target-param-data-ratio` | 12 | Used in computation |
| | `--num-iterations` | -1 | ✅ (from ratio × params) |
| **Optimization** | `--total-batch-size` | -1 | ✅ (B ∝ D^0.383) |
| | `--matrix-lr` | 0.02 | ✅ (scaled by √(B/B_ref)) |
| | `--weight-decay` | 0.28 | ✅ (T_epoch framework) |
| **Evaluation** | `--eval-every` | 250 | ❌ |
| | `--core-metric-every` | 2000 | ❌ |
| **FP8** | `--fp8` | False | ❌ |
| **Checkpointing** | `--save-every` | -1 | ❌ |
| **Resumption** | `--resume-from-step` | -1 | ❌ |

**Sources:** [scripts/base_train.py:40-81]()

The auto-configuration system is detailed in subsection [The Complexity Dial: Auto-Configuration System](#3.2).

---

## High-Level Execution Flow

The script follows a standard initialization → training loop → cleanup pattern, with key decision points for resumption, FP8 conversion, and auto-configuration.

**Initialization and Training Lifecycle**

```mermaid
flowchart TD
    START["torchrun or python -m scripts.base_train"]
    
    START --> PARSE["argparse.ArgumentParser<br/>Parse CLI args"]
    
    PARSE --> INIT_DDP["compute_init(device_type)<br/>line 86<br/>→ ddp, rank, world_size, device"]
    
    INIT_DDP --> TOKENIZER["get_tokenizer()<br/>line 121<br/>→ tiktoken BPE"]
    
    TOKENIZER --> BUILD["build_model_meta(args.depth)<br/>lines 129-143<br/>GPTConfig → GPT on meta device"]
    
    BUILD --> MATERIALIZE["model.to_empty(device)<br/>model.init_weights()<br/>lines 150-151"]
    
    MATERIALIZE --> RESUME{args.resume_from_step<br/>!= -1?}
    
    RESUME -->|Yes| LOAD["load_checkpoint(step, rank)<br/>lines 160-162<br/>model + optimizer + metadata"]
    
    RESUME -->|No| FP8_CHECK
    LOAD --> FP8_CHECK
    
    FP8_CHECK{args.fp8?}
    
    FP8_CHECK -->|Yes| FP8["convert_to_float8_training<br/>lines 173-192<br/>nn.Linear → Float8Linear"]
    
    FP8_CHECK -->|No| COMPILE
    FP8 --> COMPILE
    
    COMPILE["torch.compile(model)<br/>line 245<br/>dynamic=False"]
    
    COMPILE --> SCALING["Scaling Laws<br/>lines 248-378<br/>batch_size, lr_scale, wd_scale"]
    
    SCALING --> OPT["model.setup_optimizer()<br/>lines 307-315<br/>→ MuonAdamW"]
    
    OPT --> DATA["train_loader, build_val_loader<br/>lines 329-332"]
    
    DATA --> LOOP["while True loop<br/>lines 408-587"]
    
    LOOP --> PERIODIC["if eval_every/core_metric_every/sample_every:<br/>evaluate_bpb(), evaluate_core(), generate_batch()"]
    
    PERIODIC --> SAVE{save_every or<br/>last_step?}
    
    SAVE -->|Yes| CKPT["save_checkpoint()<br/>lines 470-491"]
    SAVE -->|No| DONE_CHECK
    CKPT --> DONE_CHECK
    
    DONE_CHECK{last_step?}
    
    DONE_CHECK -->|Yes| CLEANUP["compute_cleanup()<br/>wandb_run.finish()<br/>lines 621-622"]
    
    DONE_CHECK -->|No| TRAIN_STEP["Gradient Accumulation<br/>Forward/Backward<br/>Optimizer Step<br/>lines 500-575"]
    
    TRAIN_STEP --> LOOP
    
    CLEANUP --> END["End"]
```

**Sources:** [scripts/base_train.py:84-622]()

---

## The Complexity Dial: Overview

The `--depth` parameter controls model size (number of transformer layers), which triggers automatic configuration of all training hyperparameters via empirical scaling laws. This "single-dial" design eliminates manual tuning for different model sizes.

**Scaling Law Chain of Derivations**

```mermaid
graph LR
    DEPTH["args.depth<br/>(e.g., 12, 26, 50)"]
    
    DEPTH --> DIM["model_dim =<br/>((depth × 64) / 128) × 128<br/>line 134"]
    
    DIM --> CONFIG["GPTConfig(n_layer=depth,<br/>n_embd=model_dim)<br/>lines 136-140"]
    
    CONFIG --> COUNT["num_scaling_params =<br/>transformer_matrices + lm_head<br/>get_scaling_params(model)<br/>lines 262-266"]
    
    COUNT --> TOKENS["target_tokens =<br/>12.0 × num_scaling_params<br/>line 268"]
    
    TOKENS --> BATCH["total_batch_size =<br/>B_REF × (D/D_REF)^0.383<br/>lines 275-282<br/>(Power Lines paper)"]
    
    BATCH --> LR["lr_scale =<br/>√(B/B_REF)<br/>lines 286-293"]
    
    LR --> WD["weight_decay_scaled =<br/>wd × √(B/B_REF) × (D_REF/D)<br/>lines 296-303<br/>(T_epoch framework)"]
    
    WD --> ITERS["num_iterations =<br/>target_tokens / total_batch_size<br/>lines 347-350"]
```

**Sources:** [scripts/base_train.py:248-355]()

The complete scaling law implementation, including reference model construction and edge case handling, is documented in [The Complexity Dial: Auto-Configuration System](#3.2).

---

## Training Loop Overview

Each training iteration processes `total_batch_size` tokens via gradient accumulation over multiple micro-batches [scripts/base_train.py:502-510](). The loop interleaves training steps with periodic evaluation and checkpointing.

**Single Training Iteration Structure**

```mermaid
graph TB
    LOOP_START["Loop Iteration<br/>lines 408-587"]
    
    LOOP_START --> EVAL_CHECK{step % eval_every == 0?}
    
    EVAL_CHECK -->|Yes| EVAL_BPB["evaluate_bpb(orig_model, val_loader)<br/>line 418<br/>with disable_fp8(model)"]
    
    EVAL_CHECK -->|No| CORE_CHECK
    EVAL_BPB --> CORE_CHECK
    
    CORE_CHECK{step % core_metric_every == 0?}
    
    CORE_CHECK -->|Yes| EVAL_CORE["evaluate_core(orig_model, tokenizer)<br/>line 437"]
    
    CORE_CHECK -->|No| SAMPLE_CHECK
    EVAL_CORE --> SAMPLE_CHECK
    
    SAMPLE_CHECK{step % sample_every == 0?}
    
    SAMPLE_CHECK -->|Yes| SAMPLE["Engine(orig_model, tokenizer).generate_batch()<br/>lines 460-465"]
    
    SAMPLE_CHECK -->|No| SAVE_CHECK
    SAMPLE --> SAVE_CHECK
    
    SAVE_CHECK{save_every or last_step?}
    
    SAVE_CHECK -->|Yes| SAVE["save_checkpoint(dir, step, model, optimizer, meta)<br/>lines 470-491"]
    
    SAVE_CHECK -->|No| LAST_CHECK
    SAVE --> LAST_CHECK
    
    LAST_CHECK{last_step?}
    
    LAST_CHECK -->|Yes| END["break → cleanup"]
    
    LAST_CHECK -->|No| TRAIN_STEP["Training Step:<br/>Gradient Accumulation Loop<br/>lines 500-533"]
    
    TRAIN_STEP --> SCHEDULE["Update schedulers:<br/>get_lr_multiplier(step)<br/>get_muon_momentum(step)<br/>get_weight_decay(step)<br/>lines 512-519"]
    
    SCHEDULE --> OPT_STEP["optimizer.step()<br/>model.zero_grad(set_to_none=True)<br/>lines 520-532"]
    
    OPT_STEP --> LOG["Logging:<br/>EMA loss, tok/sec, MFU<br/>print0(), wandb.log()<br/>lines 539-572"]
    
    LOG --> GC["if step == 1: gc.freeze(), gc.disable()<br/>lines 581-586"]
    
    GC --> LOOP_START
```

**Sources:** [scripts/base_train.py:408-587]()

The detailed mechanics of gradient accumulation, scheduler updates, and optimizer stepping are in [Training Loop and Optimization Steps](#3.3).

---

## Distributed Training Integration

Multi-GPU training uses PyTorch DDP (DistributedDataParallel) with automatic gradient synchronization. The script is launched via `torchrun` for distributed mode or `python -m` for single-device mode.

**DDP Setup and Data Sharding**

```python
# Line 86: Initialize DDP environment
ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)

# Lines 329-332: Data loaders automatically shard by rank
train_loader = tokenizing_distributed_data_loader_with_state_bos_bestfit(
    tokenizer, args.device_batch_size, args.max_seq_len, split="train", device=device,
    resume_state_dict=dataloader_resume_state_dict
)
```

**Communication During Training Step**

```mermaid
graph LR
    subgraph "All Ranks"
        FWD["Forward Pass<br/>loss = model(x, y)<br/>Independent per rank"]
        BWD["Backward Pass<br/>loss.backward()<br/>DDP hooks trigger"]
        ALLREDUCE["All-Reduce Gradients<br/>NCCL backend<br/>Automatic in DDP"]
        OPT["Optimizer Step<br/>optimizer.step()<br/>Synchronized params"]
    end
    
    FWD --> BWD
    BWD --> ALLREDUCE
    ALLREDUCE --> OPT
```

**Sources:** [scripts/base_train.py:86](), [scripts/base_train.py:329-332]()

For implementation details, see [Base Training Script Architecture](#3.1) and [Distributed Training with DDP](#8.2).

---

## FP8 Training (Optional)

When the `--fp8` flag is set [scripts/base_train.py:47](), the script converts eligible `nn.Linear` layers to `Float8Linear` for performance gains on H100+ GPUs. Evaluation always runs in BF16 for consistency via the `disable_fp8()` context manager [scripts/base_train.py:195-239]().

**FP8 Layer Conversion [lines 168-192]():**

```python
from nanochat.fp8 import Float8LinearConfig, convert_to_float8_training

# Filter: dimensions must be divisible by 16, size ≥ 128
def fp8_module_filter(mod: nn.Module, fqn: str) -> bool:
    if not isinstance(mod, nn.Linear): return False
    if mod.in_features % 16 != 0 or mod.out_features % 16 != 0: return False
    if min(mod.in_features, mod.out_features) < 128: return False
    return True

fp8_config = Float8LinearConfig.from_recipe_name(args.fp8_recipe)  # tensorwise or rowwise
convert_to_float8_training(model, config=fp8_config, module_filter_fn=fp8_module_filter)
```

**Sources:** [scripts/base_train.py:168-239](), [scripts/base_train.py:417-464]()

FP8 training details are in [FP8 Training with torchao](#8.1).

---

## Checkpointing and Resumption

Checkpoints are saved to `base_checkpoints/<model_tag>/` with three file types per step: `model_<step>.pt`, `optim_<step>_rank<N>.pt`, and `meta_<step>.json` [scripts/base_train.py:470-491]().

**Metadata Structure [lines 475-489]():**

```python
{
    "step": step,
    "val_bpb": val_bpb,
    "model_config": model_config_kwargs,  # GPTConfig as dict
    "user_config": user_config,           # CLI args
    "dataloader_state_dict": {"epoch": ..., "pq_idx": ..., "rg_idx": ...},
    "loop_state": {
        "min_val_bpb": min_val_bpb,
        "smooth_train_loss": smooth_train_loss,
        "total_training_time": total_training_time,
    }
}
```

**Resumption Flow [lines 157-162]():**

If `--resume-from-step` is specified, the script calls `load_checkpoint()` to restore the model, optimizer, and dataloader state [scripts/base_train.py:160-162]().

**Sources:** [scripts/base_train.py:157-162](), [scripts/base_train.py:470-491]()

---

## Performance Monitoring

Training metrics are logged to Weights & Biases (or stdout if `--run=dummy`) at regular intervals [scripts/base_train.py:539-572](). Key performance indicators include throughput (tokens/sec), hardware utilization (MFU), and convergence (loss, validation BPB).

**Logged Metrics and Logging Frequency**

| Metric | Formula | Frequency | Purpose |
|--------|---------|-----------|---------|
| `train/loss` | EMA: `0.9 × prev + 0.1 × current` | Every 100 steps | Convergence tracking |
| `train/tok_per_sec` | `total_batch_size / dt` | Every 100 steps | Throughput |
| `train/mfu` | `(FLOPs/sec) / (peak_flops × world_size) × 100` | Every 100 steps | GPU utilization % |
| `val/bpb` | `evaluate_bpb()` | Every `eval_every` steps | Generalization |
| `core_metric` | `evaluate_core()` | Every `core_metric_every` steps | GPT-2 capability |

**Sources:** [scripts/base_train.py:539-572]()

Model FLOPs Utilization (MFU) quantifies the percentage of theoretical hardware peak achieved. Performance optimization details are in [Performance Metrics: MFU and Throughput](#9.3).

---

## Relationship to Other Pipeline Stages

Base pretraining is the second of four stages in the complete nanochat pipeline:

1. **Tokenizer Training** ([scripts/tok_train.py]()): Produces the 32,768-token BPE vocabulary.
2. **Base Pretraining** (this stage): Trains language modeling capability on ClimbMix-400B dataset.
3. **Supervised Fine-Tuning** ([scripts/chat_sft.py]()): Adapts the base model to conversational format.
4. **Reinforcement Learning** ([scripts/chat_rl.py]()): Further optimizes conversational quality.

The base model checkpoint serves as the initialization for SFT training. The model architecture and vocabulary remain unchanged across stages; only the training objective and data change.

---

# Page: Base Training Script Architecture

# Base Training Script Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/base_train.py](scripts/base_train.py)

</details>



## Purpose and Scope

This document describes the architecture of `scripts/base_train.py`, the central orchestrator for base model pretraining in nanochat. This script integrates the model, optimizer, data pipeline, evaluation systems, and distributed training infrastructure into a cohesive training workflow [scripts/base_train.py:1-37]().

**Scope:** This page covers the script's structure, CLI interface, initialization sequence, and main training loop. For details on specific subsystems, see:
- Scaling laws and hyperparameter auto-configuration: [3.2]()
- Training loop internals and gradient accumulation: [3.3]()
- Evaluation and checkpointing mechanisms: [3.4]()
- Model architecture: [4.1]()
- Optimizer details: [5.1]()
- Data loading: [6.2]()

**Sources:** [scripts/base_train.py:1-37]()

---

## Script Overview and Entry Point

The base training script can be executed in three modes:

**Single-Process (CPU/MPS):**
```bash
python -m scripts.base_train
```

**Distributed Multi-GPU:**
```bash
torchrun --nproc_per_node=8 -m scripts.base_train
```

**Minimal CPU Example:**
```bash
python -m scripts.base_train --depth=4 --max-seq-len=512 --device-batch-size=1 \
  --eval-tokens=512 --core-metric-every=-1 --total-batch-size=512 --num-iterations=20
```

The script is structured as a procedural execution flow that orchestrates setup, training, and cleanup phases [scripts/base_train.py:1-12]().

**Sources:** [scripts/base_train.py:1-12]()

---

## High-Level Script Structure

The following diagram illustrates the initialization flow and main loop of `base_train.py`.

```mermaid
flowchart TD
    START["Entry Point:<br/>scripts.base_train"] --> CLI["Parse CLI Arguments<br/>argparse.ArgumentParser"]
    CLI --> COMPUTE["Compute Initialization<br/>compute_init()"]
    COMPUTE --> WANDB["Weights & Biases Setup<br/>wandb.init()"]
    WANDB --> TOKENIZER["Load Tokenizer<br/>get_tokenizer()"]
    TOKENIZER --> MODEL["Build Model Pipeline<br/>build_model_meta()<br/>to_empty()<br/>init_weights()"]
    MODEL --> RESUME{"Resume from<br/>Checkpoint?"}
    RESUME -->|Yes| LOAD["load_checkpoint()<br/>Load model + optimizer"]
    RESUME -->|No| FRESH["Fresh initialization"]
    LOAD --> FP8
    FRESH --> FP8["FP8 Training Setup<br/>convert_to_float8_training()"]
    FP8 --> COMPILE["Model Compilation<br/>torch.compile()"]
    COMPILE --> SCALING["Scaling Laws Calculation<br/>Batch size, LR, weight decay"]
    SCALING --> OPTIMIZER["Optimizer Setup<br/>model.setup_optimizer()"]
    OPTIMIZER --> DATALOADERS["DataLoader Construction<br/>train_loader, val_loader"]
    DATALOADERS --> SCHEDULES["Setup Schedulers<br/>LR, momentum, weight decay"]
    SCHEDULES --> LOOP["Training Loop"]
    LOOP --> EVAL["Periodic Evaluation<br/>BPB, CORE, sampling"]
    EVAL --> CKPT["Checkpointing<br/>save_checkpoint()"]
    CKPT --> STEP["Training Step<br/>Forward/backward/optimizer"]
    STEP --> CHECK{"Last step?"}
    CHECK -->|No| LOOP
    CHECK -->|Yes| REPORT["Reporting<br/>get_report().log()"]
    REPORT --> CLEANUP["Cleanup<br/>wandb.finish()<br/>compute_cleanup()"]
```

**Sources:** [scripts/base_train.py:14-600]()

---

## Command-Line Interface

The script defines command-line arguments organized into categories using `argparse.ArgumentParser` [scripts/base_train.py:40-80]().

### Key Arguments by Category

| Category | Argument | Default | Purpose |
|----------|----------|---------|---------|
| **Logging** | `--run` | `"dummy"` | W&B run name (`"dummy"` disables W&B) [scripts/base_train.py:43]() |
| **Runtime** | `--device-type` | `""` | Device: `cuda`, `cpu`, `mps` (empty = autodetect) [scripts/base_train.py:45]() |
| **FP8** | `--fp8` | `False` | Enable FP8 training (H100+ only) [scripts/base_train.py:47]() |
| | `--fp8-recipe` | `"tensorwise"` | FP8 scaling: `tensorwise` or `rowwise` [scripts/base_train.py:48]() |
| **Architecture** | `--depth` | `20` | Number of transformer layers [scripts/base_train.py:50]() |
| | `--aspect-ratio` | `64` | Model dimension = depth × aspect_ratio [scripts/base_train.py:51]() |
| | `--head-dim` | `128` | Target attention head dimension [scripts/base_train.py:52]() |
| | `--max-seq-len` | `2048` | Maximum context length [scripts/base_train.py:53]() |
| | `--window-pattern` | `"SSSL"` | Sliding window pattern: `L`=full, `S`=half [scripts/base_train.py:54]() |
| **Horizon** | `--num-iterations` | `-1` | Explicit iteration count (overrides auto-calc) [scripts/base_train.py:56]() |
| | `--target-flops` | `-1.0` | Calculate iterations from target FLOPs [scripts/base_train.py:57]() |
| | `--target-param-data-ratio` | `12` | Data:param ratio (Chinchilla=20) [scripts/base_train.py:58]() |
| **Optimization** | `--device-batch-size` | `32` | Per-device batch size (reduce if OOM) [scripts/base_train.py:60]() |
| | `--total-batch-size` | `-1` | Total batch size in tokens (-1 = auto) [scripts/base_train.py:61]() |
| | `--matrix-lr` | `0.02` | Muon learning rate for matrices [scripts/base_train.py:65]() |
| | `--embedding-lr` | `0.3` | AdamW learning rate for embeddings [scripts/base_train.py:62]() |
| | `--weight-decay` | `0.28` | Cautious weight decay for Muon [scripts/base_train.py:64]() |
| **Evaluation** | `--eval-every` | `250` | Validation BPB every N steps [scripts/base_train.py:72]() |
| | `--eval-tokens` | `41943040` | Tokens for validation (80*524288) [scripts/base_train.py:73]() |
| | `--core-metric-every` | `2000` | CORE metric every N steps [scripts/base_train.py:74]() |
| | `--sample-every` | `2000` | Text sampling every N steps [scripts/base_train.py:76]() |
| | `--save-every` | `-1` | Checkpoint every N steps (-1 = only end) [scripts/base_train.py:77]() |

**Sources:** [scripts/base_train.py:40-80]()

---

## Module Dependencies and Integration

The script integrates major subsystems from the `nanochat` package plus external evaluation logic [scripts/base_train.py:14-36]().

### Core Module Integration Diagram

```mermaid
graph TB
    SCRIPT["scripts.base_train.py<br/>Main Orchestrator"]
    
    subgraph "Model & Inference"
        GPT["nanochat.gpt.GPT<br/>GPTConfig"]
        ENGINE["nanochat.engine.Engine"]
    end
    
    subgraph "Data Pipeline"
        DATALOADER["nanochat.dataloader<br/>tokenizing_distributed_data_loader_bos_bestfit"]
        TOKENIZER["nanochat.tokenizer<br/>get_tokenizer()<br/>get_token_bytes()"]
    end
    
    subgraph "Optimization"
        OPTIM["nanochat.optim.MuonAdamW<br/>(via model.setup_optimizer())"]
    end
    
    subgraph "Infrastructure"
        COMMON["nanochat.common<br/>compute_init()<br/>compute_cleanup()<br/>print0()"]
        CKPT["nanochat.checkpoint_manager<br/>save_checkpoint()<br/>load_checkpoint()"]
        FA["nanochat.flash_attention<br/>HAS_FA3"]
    end
    
    subgraph "Evaluation"
        LOSS_EVAL["nanochat.loss_eval<br/>evaluate_bpb()"]
        CORE_EVAL["scripts.base_eval<br/>evaluate_core()"]
    end
    
    SCRIPT --> GPT
    SCRIPT --> ENGINE
    SCRIPT --> DATALOADER
    SCRIPT --> TOKENIZER
    SCRIPT --> OPTIM
    SCRIPT --> COMMON
    SCRIPT --> CKPT
    SCRIPT --> FA
    SCRIPT --> LOSS_EVAL
    SCRIPT --> CORE_EVAL
    
    GPT --> OPTIM
    DATALOADER --> TOKENIZER
```

**Sources:** [scripts/base_train.py:14-36]()

---

## Initialization Sequence

### Compute and Device Setup

The script begins by setting environment variables and initializing distributed training infrastructure [scripts/base_train.py:15-86]():

```python
# Line 15: Memory optimization
os.environ["PYTORCH_ALLOC_CONF"] = "expandable_segments:True"

# Lines 86-91: Device detection and DDP setup
device_type = autodetect_device_type() if args.device_type == "" else args.device_type
ddp, ddp_rank, ddp_local_rank, ddp_world_size, device = compute_init(device_type)
master_process = ddp_rank == 0
```

The `compute_init()` function [scripts/base_train.py:86]() returns distributed training parameters and the target device.

**Sources:** [scripts/base_train.py:15-86]()

### Weights & Biases and Flash Attention Detection

```python
# Lines 100-101: W&B initialization (disabled if run="dummy" or non-master)
use_dummy_wandb = args.run == "dummy" or not master_process
wandb_run = DummyWandb() if use_dummy_wandb else wandb.init(project="nanochat", name=args.run, config=user_config)

# Lines 104-113: Flash Attention 3 availability check
if USE_FA3:
    print0("✓ Using Flash Attention 3 (Hopper GPU detected)")
else:
    print0("WARNING: Flash Attention 3 not available, using PyTorch SDPA fallback")
```

The script warns extensively if Flash Attention 3 is unavailable, especially when using sliding window patterns (`window_pattern != "L"`), as SDPA does not support sliding windows efficiently [scripts/base_train.py:108-116]().

**Sources:** [scripts/base_train.py:100-116]()

### Tokenizer Loading

```python
# Lines 117-120: Load tokenizer and compute vocabulary size
tokenizer = get_tokenizer()
token_bytes = get_token_bytes(device=device)
vocab_size = tokenizer.get_vocab_size()
```

The `token_bytes` tensor maps each token ID to its UTF-8 byte length, used for bits-per-byte evaluation [scripts/base_train.py:118]().

**Sources:** [scripts/base_train.py:117-120]()

---

## Model Construction Pipeline

### Three-Phase Meta Device Pattern

The script uses a memory-efficient construction pattern to avoid duplicate model weight allocation [scripts/base_train.py:125-148]():

```mermaid
sequenceDiagram
    participant Script as "base_train.py"
    participant Meta as "Meta Device<br/>(torch.device('meta'))"
    participant Target as "Target Device<br/>(cuda:0, cpu, etc)"
    participant Memory as "GPU Memory"
    
    Script->>Meta: 1. build_model_meta(depth)
    Note over Meta: Creates GPT with shapes/dtypes only<br/>No memory allocated
    Meta-->>Script: model_meta
    
    Script->>Target: 2. model.to_empty(device=device)
    Note over Target: Allocates uninitialized storage<br/>on target device
    Target-->>Script: model (garbage data)
    
    Script->>Memory: 3. model.init_weights()
    Note over Memory: Initialize in-place<br/>No extra allocation
    Memory-->>Script: model (initialized)
    
    alt Resuming from checkpoint
        Script->>Script: 4. load_checkpoint()
        Script->>Memory: model.load_state_dict(..., assign=True)
        Note over Memory: Overwrite weights in-place<br/>Still no extra allocation
    end
```

**Implementation:**

```python
# Lines 125-148: Model construction
def build_model_meta(depth):
    """Build a model on meta device for a given depth (shapes/dtypes only, no data)."""
    # ... configuration calculation ...
    with torch.device("meta"):
        model_meta = GPT(config)
    return model_meta

model = build_model_meta(args.depth)  # 1) Meta device
model.to_empty(device=device)          # 2) Allocate storage
model.init_weights()                   # 3) Initialize
```

**Sources:** [scripts/base_train.py:125-148]()

### Checkpoint Resumption

```python
# Lines 150-158: Resume from checkpoint if requested
resuming = args.resume_from_step != -1
if resuming:
    model_data, optimizer_data, meta_data = load_checkpoint(
        checkpoint_dir, args.resume_from_step, device, 
        load_optimizer=True, rank=ddp_rank
    )
    model.load_state_dict(model_data, strict=True, assign=True)
    del model_data  # free up memory
```

The `assign=True` parameter [scripts/base_train.py:157]() allows in-place assignment without creating temporary copies.

**Sources:** [scripts/base_train.py:150-158]()

---

## FP8 Training Support

### Float8Linear Conversion

When `--fp8` is enabled, the script converts eligible `nn.Linear` layers to `Float8Linear` [scripts/base_train.py:164-188]():

```python
# Lines 164-188: FP8 conversion with filtering
if args.fp8:
    from nanochat.fp8 import Float8LinearConfig, convert_to_float8_training
    # ... filter logic ...
    fp8_config = Float8LinearConfig.from_recipe_name(args.fp8_recipe)
    convert_to_float8_training(model, config=fp8_config, module_filter_fn=fp8_module_filter)
```

**Sources:** [scripts/base_train.py:164-188]()

### disable_fp8 Context Manager

Evaluation uses BF16 for consistency, so the script provides a context manager to temporarily disable FP8 [scripts/base_train.py:191-235]():

```python
# Lines 191-235: Context manager to swap Float8Linear → nn.Linear
@contextmanager
def disable_fp8(model):
    """Temporarily swap Float8Linear modules with nn.Linear for BF16 evaluation."""
    # ... swap logic ...
    try:
        yield
    finally:
        # Restore Float8Linear modules
```

**Sources:** [scripts/base_train.py:191-235]()

---

## Model Compilation

The script compiles the model using PyTorch 2's `torch.compile` for performance [scripts/base_train.py:239-241]():

```python
# Lines 239-241: Compile with dynamic=False
orig_model = model  # Keep reference to uncompiled model
model = torch.compile(model, dynamic=False)
```

The `orig_model` reference is retained for evaluation and sampling, which use dynamic input shapes [scripts/base_train.py:240]().

**Sources:** [scripts/base_train.py:239-241]()

---

## Scaling Laws and Auto-Configuration

The script implements auto-configuration based on empirical scaling laws, calculating the training horizon, batch size, learning rates, and weight decay from the `--depth` parameter [scripts/base_train.py:258-299]().

### Parameter Hierarchy

```mermaid
graph LR
    DEPTH["--depth<br/>(user input)"]
    
    DEPTH --> PARAMS["num_scaling_params<br/>(transformer matrices + lm_head)"]
    PARAMS --> TOKENS["target_tokens<br/>= depth × target_param_data_ratio"]
    
    TOKENS --> ITERS["num_iterations<br/>= target_tokens / total_batch_size"]
    TOKENS --> BATCH["total_batch_size<br/>∝ (target_tokens / D_REF)^0.383"]
    
    BATCH --> LR_SCALE["batch_lr_scale<br/>∝ √(batch_size / B_REF)"]
    BATCH --> WD_SCALE["weight_decay_scaled<br/>∝ √(B/B_REF) × (D_REF/target_tokens)"]
    
    LR_SCALE --> FINAL_LRS["Final Learning Rates<br/>matrix_lr, embedding_lr, etc."]
    WD_SCALE --> FINAL_WD["Final Weight Decay"]
```

**Sources:** [scripts/base_train.py:258-299]()

---

## Optimizer and DataLoader Setup

### Optimizer Initialization

```python
# Lines 303-312: MuonAdamW via model.setup_optimizer()
optimizer = model.setup_optimizer(
    unembedding_lr=args.unembedding_lr * batch_lr_scale,
    embedding_lr=args.embedding_lr * batch_lr_scale,
    scalar_lr=args.scalar_lr * batch_lr_scale,
    matrix_lr=args.matrix_lr * batch_lr_scale,
    weight_decay=weight_decay_scaled,
)
```

The `model.setup_optimizer()` method creates a hybrid optimizer with Muon for matrices and AdamW for other parameters [scripts/base_train.py:303-312]().

**Sources:** [scripts/base_train.py:303-316]()

### DataLoader Construction

```python
# Lines 320-323: DataLoader setup with resumption support
dataloader_resume_state_dict = None if not resuming else meta_data["dataloader_state_dict"]
train_loader = tokenizing_distributed_data_loader_with_state_bos_bestfit(
    tokenizer, args.device_batch_size, args.max_seq_len, split="train", 
    device=device, resume_state_dict=dataloader_resume_state_dict
)
```

**Sources:** [scripts/base_train.py:320-323]()

---

## Training Loop Architecture

### Gradient Accumulation and Step

```python
# Lines 489-515: Single training step with gradient accumulation
synchronize()
t0 = time.time()

for micro_step in range(grad_accum_steps):
    with autocast_ctx:
        loss = model(x, y)
    loss = loss / grad_accum_steps
    loss.backward()
    x, y, dataloader_state_dict = next(train_loader)

# ... update schedulers ...
optimizer.step()
model.zero_grad(set_to_none=True)
synchronize()
t1 = time.time()
```

The training step implements gradient accumulation to achieve the desired `total_batch_size` [scripts/base_train.py:489-515]().

**Sources:** [scripts/base_train.py:489-515]()

### Learning Rate and Momentum Schedules

- **LR Schedule**: Piecewise linear (Warmup-Constant-Warmdown) [scripts/base_train.py:350-359]().
- **Muon Momentum**: Ramps from 0.85 to 0.95 over 300 steps [scripts/base_train.py:362-365]().
- **Weight Decay**: Linearly decays to 0 over the training duration [scripts/base_train.py:368-369]().

**Sources:** [scripts/base_train.py:350-369]()

---

## Evaluation and Checkpointing

### Periodic Tasks

- **Validation BPB**: Evaluates bits-per-byte on the validation set every `eval_every` steps [scripts/base_train.py:404-419]().
- **CORE Metric**: Evaluates base model capabilities every `core_metric_every` steps [scripts/base_train.py:421-436]().
- **Sampling**: Generates text samples for qualitative analysis every `sample_every` steps [scripts/base_train.py:438-457]().
- **Checkpointing**: Saves model, optimizer, and dataloader state every `save_every` steps [scripts/base_train.py:460-482]().

**Sources:** [scripts/base_train.py:404-482]()

### Garbage Collection Management

To optimize performance, the script manually manages garbage collection [scripts/base_train.py:559-564]():

```python
# Lines 559-564: Manual GC management
if first_step_of_run:
    gc.collect()
    gc.freeze()
    gc.disable()
elif step % 5000 == 0:
    gc.collect()
```

**Sources:** [scripts/base_train.py:559-564]()

---

## Reporting and Cleanup

The script concludes by logging final statistics to a structured report and cleaning up distributed resources [scripts/base_train.py:573-600]().

**Sources:** [scripts/base_train.py:573-600]()

---

# Page: The Complexity Dial: Auto-Configuration System

# The Complexity Dial: Auto-Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/base_train.py](scripts/base_train.py)

</details>



## Purpose and Scope

This document describes nanochat's auto-configuration system, which allows users to specify model complexity via a single parameter (`--depth`) while all other hyperparameters are automatically calculated to produce compute-optimal models. This eliminates manual hyperparameter tuning across model scales and ensures that architectural changes, learning rates, batch sizes, weight decay, and training horizons are all properly coordinated.

For details on how the training loop uses these computed hyperparameters, see [scripts/base_train.py:465-570](). For the overall structure of the base training script, see [scripts/base_train.py:40-80]().

---

## The Single-Dial Philosophy

nanochat's design centers on a single complexity dial: the `--depth` parameter, which specifies the number of Transformer layers in the model [scripts/base_train.py:50-50](). From this single integer, the system automatically derives:

| Hyperparameter | Auto-Computed From |
|----------------|-------------------|
| Model width (`n_embd`) | `depth * aspect_ratio`, rounded to `head_dim` alignment [scripts/base_train.py:138-140]() |
| Number of attention heads | `n_embd / head_dim` [scripts/base_train.py:141-141]() |
| Total batch size | Power law scaling from reference model (`B_opt ∝ D^0.383`) [scripts/base_train.py:272-285]() |
| Training horizon (iterations) | Target tokens-to-parameters ratio (default 12) [scripts/base_train.py:340-360]() |
| Learning rates | Batch size scaling with √(B/B_ref) [scripts/base_train.py:287-295]() |
| Weight decay | T_epoch framework scaling [scripts/base_train.py:297-306]() |

Users specify only `--depth` (e.g., 12, 20, 24) and the system ensures the resulting model is trained in a compute-optimal way for that scale [scripts/base_train.py:50-80](). GPT-2 capability corresponds to approximately depth 26 with the current ClimbMix-400B dataset [README.md:6-6](), [README.md:24-24]().

**Sources:** [scripts/base_train.py:50-82](), [README.md:6-24]()

---

## Architecture Auto-Scaling

### Model Dimension Calculation

The model dimension is computed from depth using the aspect ratio and head dimension constraints in `build_model_meta` [scripts/base_train.py:131-145]():

```python
base_dim = depth * aspect_ratio
model_dim = math.ceil(base_dim / head_dim) * head_dim
num_heads = model_dim // head_dim
```

This ensures that `n_embd` is always a multiple of `head_dim` (default 128), which is required by Flash Attention 3 and produces clean head dimensions [scripts/base_train.py:51-53]().

**Example:** For `--depth=24` with `--aspect-ratio=64` and `--head-dim=128`:
- `base_dim = 24 * 64 = 1536`
- `model_dim = ceil(1536/128) * 128 = 1536`
- `num_heads = 1536 / 128 = 12`

### Architecture to Code Mapping

```mermaid
graph TB
    depth["--depth CLI argument"]
    aspect["--aspect-ratio<br/>(default: 64)"]
    head["--head-dim<br/>(default: 128)"]
    
    depth --> base_dim["base_dim = depth × aspect_ratio"]
    base_dim --> model_dim["model_dim = round_to_multiple(base_dim, head_dim)"]
    head --> model_dim
    
    model_dim --> n_embd["GPTConfig.n_embd"]
    model_dim --> num_heads["n_head = n_embd / head_dim"]
    head --> num_heads
    
    n_embd --> config["GPTConfig"]
    num_heads --> config
    depth --> n_layer["GPTConfig.n_layer = depth"]
    n_layer --> config
    
    config --> meta_model["build_model_meta()<br/>torch.device('meta')"]
```

**Sources:** [scripts/base_train.py:50-53](), [scripts/base_train.py:131-145]()

---

## Scaling Parameters and Training Horizon

### Effective Parameter Count

The system uses a specific subset of parameters for scaling law calculations, determined by `get_scaling_params()` [scripts/base_train.py:264-270](). 

By default, the training script uses:
```python
scaling_params = transformer_matrices + lm_head
```
This excludes embeddings (`wte`), value embeddings (`value_embeds`), and scalar parameters. The rationale is that transformer weight matrices plus the output projection provide the most stable scaling relationships for compute budgets [scripts/base_train.py:264-270]().

### Training Horizon Calculation

The number of training iterations is determined by the target tokens-to-parameters ratio [scripts/base_train.py:340-360]():

```python
target_tokens = target_param_data_ratio * num_scaling_params
num_iterations = target_tokens // total_batch_size
```

The default `--target-param-data-ratio=12` is the baseline [scripts/base_train.py:58-58]().

### Training Horizon Data Flow

```mermaid
graph LR
    subgraph "Input Parameters"
        depth_param["--depth"]
        ratio_param["--target-param-data-ratio<br/>(default: 12)"]
        batch_param["--total-batch-size<br/>(auto or manual)"]
    end
    
    subgraph "Model Analysis"
        depth_param --> build["build_model_meta(depth)"]
        build --> param_counts["num_scaling_params()<br/>transformer_matrices + lm_head"]
    end
    
    subgraph "Horizon Calculation"
        param_counts --> scaling["scaling_params"]
        ratio_param --> target["target_tokens = ratio × scaling_params"]
        scaling --> target
        target --> iterations["num_iterations = target_tokens / batch_size"]
        batch_param --> iterations
    end
    
    iterations --> training_loop["Training Loop<br/>(runs num_iterations steps)"]
```

**Sources:** [scripts/base_train.py:58-58](), [scripts/base_train.py:264-270](), [scripts/base_train.py:340-360]()

---

## Batch Size Auto-Scaling

### The Power Lines Law

nanochat implements automatic batch size scaling based on empirical findings that optimal batch size scales as a power function of the total training tokens [scripts/base_train.py:272-285]():

```
B_opt ∝ D^0.383
```

### Reference Model Approach

The system uses `d12` as a reference point with empirically validated hyperparameters [scripts/base_train.py:273-275]():

```python
d12_ref = build_model_meta(12)
D_REF = target_param_data_ratio * get_scaling_params(d12_ref)
B_REF = 524288  # 2^19 tokens
```

For any target depth, the optimal batch size is calculated and "snapped" to the nearest power of 2 [scripts/base_train.py:280-285]():

```python
batch_size_ratio = target_tokens / D_REF
predicted_batch_size = B_REF * batch_ratio ** 0.383
total_batch_size = 2 ** round(math.log2(predicted_batch_size))
```

**Sources:** [scripts/base_train.py:272-285]()

---

## Learning Rate Scaling

### Batch Size Scaling

When batch size differs from the reference, learning rates are adjusted using square-root scaling [scripts/base_train.py:287-295]():

```python
batch_ratio = total_batch_size / B_REF
batch_lr_scale = batch_ratio ** 0.5
```

This scaling applies to all parameter groups. The √(B/B_ref) scaling is standard for AdamW and is applied to Muon in this codebase to allow larger batches to use higher learning rates stably [scripts/base_train.py:287-295]().

### Per-Component Learning Rates

The system maintains distinct base learning rates, each scaled by the batch size correction and, for transformer matrices, model dimension [scripts/base_train.py:309-318]():

| Parameter Group | Base LR | Optimizer | Scaling |
|----------------|---------|-----------|---------|
| `lm_head` | 0.008 | AdamW | × `batch_lr_scale` |
| `wte` / `value_embeds` | 0.3 | AdamW | × `batch_lr_scale` |
| Scalars (`resid_lambdas`) | 0.5 | AdamW | × `batch_lr_scale` |
| Transformer matrices | 0.02 | Muon | × `batch_lr_scale` × √(768/n_embd) |

**Sources:** [scripts/base_train.py:62-66](), [scripts/base_train.py:287-295](), [scripts/base_train.py:309-318]()

---

## Weight Decay Scaling

### The T_epoch Framework

Weight decay scaling follows the T_epoch framework, ensuring effective regularization remains constant across scales [scripts/base_train.py:297-306]():

```python
weight_decay_scaled = weight_decay * math.sqrt(batch_ratio) * (D_REF / target_tokens)
```

### Dynamic Decay Schedule

Weight decay is scheduled during training using a cosine decay in `get_weight_decay` [scripts/base_train.py:379-381]():

```python
def get_weight_decay(it):
    return weight_decay_scaled * 0.5 * (1 + math.cos(math.pi * it / num_iterations))
```

### Weight Decay Data Flow

```mermaid
graph TB
    subgraph "Inputs"
        base_wd["args.weight_decay<br/>(default: 0.28)"]
        batch_size["total_batch_size<br/>(auto-computed)"]
        target_tokens["target_tokens<br/>(from scaling params)"]
    end
    
    subgraph "Reference Values"
        B_REF["B_REF = 524,288"]
        D_REF["D_REF = d12 target tokens"]
    end
    
    subgraph "Scaling Calculation"
        base_wd --> scale_calc["weight_decay_scaled = base_wd × √(B/B_ref) × (D_ref/D)"]
        batch_size --> scale_calc
        B_REF --> scale_calc
        target_tokens --> scale_calc
        D_REF --> scale_calc
    end
    
    subgraph "Training Loop"
        scale_calc --> scheduler["get_weight_decay(step)<br/>= weight_decay_scaled × 0.5 × (1 + cos(π×step/num_iterations))"]
        scheduler --> apply["Applied to Muon param groups<br/>each optimization step"]
    end
```

**Sources:** [scripts/base_train.py:297-306](), [scripts/base_train.py:379-381](), [scripts/base_train.py:516-522]()

---

## Complete Auto-Configuration Flow

The following diagram shows the complete data flow from the single `--depth` parameter to all derived training hyperparameters:

```mermaid
graph TB
    subgraph "User Input"
        depth_input["--depth<br/>(e.g., 12, 20, 24)"]
        optional["Optional Overrides:<br/>--aspect-ratio<br/>--head-dim<br/>--total-batch-size<br/>--target-param-data-ratio"]
    end
    
    subgraph "Architecture Derivation"
        depth_input --> arch_calc["Model Architecture Calculation"]
        optional --> arch_calc
        arch_calc --> model_dim["n_embd = (depth × aspect_ratio)<br/>rounded to head_dim multiple"]
        arch_calc --> num_heads["n_head = n_embd / head_dim"]
        arch_calc --> n_layer["n_layer = depth"]
        
        model_dim --> gpt_config["GPTConfig"]
        num_heads --> gpt_config
        n_layer --> gpt_config
    end
    
    subgraph "Scaling Laws Computation"
        gpt_config --> meta_model["build_model_meta(depth)"]
        meta_model --> scaling_params["get_scaling_params()<br/>(transformer matrices + lm_head)"]
        
        scaling_params --> target_tokens["target_tokens = ratio × scaling_params"]
        optional --> target_tokens
        
        target_tokens --> batch_calc["Auto Batch Size:<br/>B = B_ref × (D/D_ref)^0.383"]
        optional --> batch_calc
        
        batch_calc --> batch_size["total_batch_size"]
        target_tokens --> iterations["num_iterations = target_tokens / batch_size"]
        batch_size --> iterations
    end
    
    subgraph "Hyperparameter Scaling"
        batch_size --> lr_scale["LR Scaling:<br/>lr_mult = √(B/B_ref)"]
        batch_size --> wd_scale["WD Scaling:<br/>wd = base_wd × √(B/B_ref) × (D_ref/D)"]
        
        lr_scale --> all_lrs["All Learning Rates:<br/>embedding_lr, matrix_lr,<br/>scalar_lr, unembedding_lr"]
        wd_scale --> wd_final["weight_decay<br/>(for Muon)"]
    end
    
    subgraph "Optimizer & Training"
        all_lrs --> optimizer["setup_optimizer()"]
        wd_final --> optimizer
        gpt_config --> model["GPT Model"]
        model --> optimizer
        
        iterations --> train_loop["Training Loop<br/>(num_iterations steps)"]
        optimizer --> train_loop
    end
```

**Sources:** [scripts/base_train.py:131-360](), [scripts/base_train.py:50-82]()

---

## Overriding Auto-Configuration

While the system is designed to work with defaults, all auto-computed values can be overridden for experimentation [scripts/base_train.py:55-61]():

### Common Overrides

```bash
# Use explicit batch size instead of auto-computed
--total-batch-size=524288

# Target specific FLOPs budget (for scaling law experiments)
--target-flops=1e19

# Change data:param ratio (default 12)
--target-param-data-ratio=20
```

### Priority Order

When multiple training horizon specifications are given, the precedence is [scripts/base_train.py:340-356]():

1. `--num-iterations` (explicit step count)
2. `--target-flops` (calculate iterations to reach FLOPs budget)
3. `--target-param-data-ratio` (default scaling law calculation)

**Sources:** [scripts/base_train.py:55-58](), [scripts/base_train.py:340-356]()

---

# Page: Training Loop and Optimization Steps

# Training Loop and Optimization Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/base_train.py](scripts/base_train.py)

</details>



## Purpose and Scope

This page documents the core training loop in [scripts/base_train.py](), focusing on the gradient accumulation mechanism, optimizer stepping, and dynamic hyperparameter scheduling that occurs during each training iteration. This covers the innermost loop of training execution—how gradients are computed, accumulated, and applied to update model parameters.

For information about overall script architecture and initialization, see [Base Training Script Architecture](3.1). For details on how hyperparameters are initially computed from scaling laws, see [The Complexity Dial: Auto-Configuration System](3.2). For periodic evaluation and checkpointing logic, see [Evaluation and Checkpointing During Training](3.4). For the optimizer implementation itself, see [MuonAdamW Hybrid Optimizer](5.1) and [Learning Rate and Weight Decay Schedules](5.4).

---

## Training Loop Architecture

The main training loop [scripts/base_train.py:399-564]() executes `num_iterations + 1` times, performing training steps followed by periodic evaluation, sampling, and checkpointing. The loop maintains several state variables across iterations and coordinates distributed training across all DDP ranks.

### Main Loop Flow

The loop structure prioritizes evaluation and checkpointing before the training step to ensure that step 0 (initial state) and the final step are always captured.

Title: Training Loop Iteration Flow
```mermaid
flowchart TD
    START["while True (step 0 to num_iterations)"]
    
    CHECK_LAST{"last_step = <br/>(step == num_iterations)"}
    
    EVAL_VAL{"eval_every > 0 and<br/>(last_step or <br/>step % eval_every == 0)"}
    EVAL_CORE{"core_metric_every > 0 and<br/>(last_step or <br/>step % core_metric_every == 0)"}
    SAMPLE{"sample_every > 0 and<br/>master_process and<br/>(last_step or <br/>step % sample_every == 0)"}
    SAVE{"last_step or<br/>(save_every > 0 and<br/>step % save_every == 0)"}
    
    DO_EVAL_VAL["evaluate_bpb()<br/>log val/bpb to wandb"]
    DO_EVAL_CORE["evaluate_core()<br/>log core_metric to wandb"]
    DO_SAMPLE["Engine.generate_batch()<br/>print samples"]
    DO_SAVE["save_checkpoint()"]
    
    BREAK{"last_step?"}
    
    TRAIN_STEP["Single Training Step:<br/>1. Gradient Accumulation<br/>2. Optimizer Step<br/>3. Zero Gradients"]
    
    LOG["Log metrics:<br/>- loss, lrm, dt<br/>- tok/sec, mfu<br/>- epoch, eta"]
    
    GC{"first_step_of_run or<br/>step % 5000 == 0"}
    GC_MANAGE["gc.collect()<br/>gc.freeze()<br/>gc.disable()"]
    
    INCREMENT["step += 1"]
    
    START --> CHECK_LAST
    CHECK_LAST --> EVAL_VAL
    EVAL_VAL -->|yes| DO_EVAL_VAL
    EVAL_VAL -->|no| EVAL_CORE
    DO_EVAL_VAL --> EVAL_CORE
    
    EVAL_CORE -->|yes| DO_EVAL_CORE
    EVAL_CORE -->|no| SAMPLE
    DO_EVAL_CORE --> SAMPLE
    
    SAMPLE -->|yes| DO_SAMPLE
    SAMPLE -->|no| SAVE
    DO_SAMPLE --> SAVE
    
    SAVE -->|yes| DO_SAVE
    SAVE -->|no| BREAK
    DO_SAVE --> BREAK
    
    BREAK -->|yes| END["break<br/>(exit loop)"]
    BREAK -->|no| TRAIN_STEP
    
    TRAIN_STEP --> LOG
    LOG --> GC
    GC -->|yes| GC_MANAGE
    GC -->|no| INCREMENT
    GC_MANAGE --> INCREMENT
    INCREMENT --> START
```
Sources: [scripts/base_train.py:399-564]()

### Loop State Variables

The loop maintains several state variables that are checkpointed for resumption:

| Variable | Type | Purpose | Initial Value | Checkpointed |
|----------|------|---------|---------------|--------------|
| `step` | `int` | Current iteration number | `0` | Yes |
| `val_bpb` | `float` | Last validation BPB | `None` | Yes |
| `min_val_bpb` | `float` | Best validation BPB seen | `float("inf")` | Yes (in `loop_state`) |
| `smooth_train_loss` | `float` | EMA of training loss | `0` | Yes (in `loop_state`) |
| `total_training_time` | `float` | Cumulative wall-clock time | `0` | Yes (in `loop_state`) |
| `dataloader_state_dict` | `dict` | DataLoader resumption state | `None` | Yes |

Sources: [scripts/base_train.py:374-387]()

---

## Gradient Accumulation Mechanism

To achieve large batch sizes (e.g., 524K tokens) that exceed GPU memory capacity, the training loop uses gradient accumulation [scripts/base_train.py:493-499](). This splits the total batch size into `grad_accum_steps` micro-batches, accumulating gradients before performing a single optimizer step.

### Accumulation Calculation

```python
tokens_per_fwdbwd = args.device_batch_size * args.max_seq_len
world_tokens_per_fwdbwd = tokens_per_fwdbwd * ddp_world_size
grad_accum_steps = total_batch_size // world_tokens_per_fwdbwd
```
Sources: [scripts/base_train.py:390-396]()

### Gradient Accumulation Loop

Title: Micro-batch Accumulation Logic
```mermaid
flowchart TD
    START["for micro_step in range(grad_accum_steps)"]
    
    AUTOCAST["with autocast_ctx:<br/>(Mixed precision context)"]
    
    FORWARD["loss = model(x, y)<br/>(forward pass)"]
    
    DETACH["train_loss = loss.detach()<br/>(for logging, breaks grad chain)"]
    
    NORMALIZE["loss = loss / grad_accum_steps<br/>(normalize for accumulation)"]
    
    BACKWARD["loss.backward()<br/>(accumulate gradients)"]
    
    PREFETCH["x, y, state = next(train_loader)<br/>(async prefetch next batch)"]
    
    LOOP_CHECK{"micro_step < <br/>grad_accum_steps - 1?"}
    
    NEXT_ITER["Continue to next<br/>micro_step"]
    
    EXIT["Exit accumulation loop<br/>(proceed to optimizer step)"]
    
    START --> AUTOCAST
    AUTOCAST --> FORWARD
    FORWARD --> DETACH
    DETACH --> NORMALIZE
    NORMALIZE --> BACKWARD
    BACKWARD --> PREFETCH
    PREFETCH --> LOOP_CHECK
    LOOP_CHECK -->|yes| NEXT_ITER
    NEXT_ITER --> START
    LOOP_CHECK -->|no| EXIT
```

**Key implementation details:**

1. **Loss Normalization**: Each `.backward()` call accumulates gradients additively. To maintain correct gradient magnitudes, the loss is divided by `grad_accum_steps` before backward [scripts/base_train.py:497]().
2. **Detached Loss**: The `train_loss` variable stores a detached copy for logging, preventing the logging operation from affecting the computation graph [scripts/base_train.py:496]().
3. **Async Prefetch**: While the GPU computes forward/backward passes, the next batch is prefetched from the DataLoader, overlapping CPU and GPU work [scripts/base_train.py:499]().
4. **Autocast Context**: All forward passes occur within `autocast_ctx`, which uses `COMPUTE_DTYPE` (typically `bfloat16`) for mixed precision training [scripts/base_train.py:494](), [nanochat/common.py:22-26]().

Sources: [scripts/base_train.py:493-499](), [nanochat/common.py:22-26]()

---

## Optimizer Step and Parameter Updates

After gradient accumulation completes, the optimizer updates model parameters based on accumulated gradients and dynamically scheduled hyperparameters.

### Optimizer Step Sequence

Title: Optimization Phase
```mermaid
flowchart LR
    SCHEDULE["Compute Dynamic Schedules:<br/>- lrm = get_lr_multiplier(step)<br/>- muon_momentum = get_muon_momentum(step)<br/>- muon_weight_decay = get_weight_decay(step)"]
    
    UPDATE_GROUPS["Update param_groups:<br/>for group in optimizer.param_groups:<br/>  group['lr'] = initial_lr * lrm<br/>  if group['kind'] == 'muon':<br/>    group['momentum'] = muon_momentum<br/>    group['weight_decay'] = muon_weight_decay"]
    
    STEP["optimizer.step()<br/>(MuonAdamW parameter updates)"]
    
    ZERO["model.zero_grad(set_to_none=True)<br/>(release gradient memory)"]
    
    SCHEDULE --> UPDATE_GROUPS
    UPDATE_GROUPS --> STEP
    STEP --> ZERO
```
Sources: [scripts/base_train.py:501-510]()

### Parameter Group Updates

The optimizer contains multiple parameter groups with different optimization strategies. Each group has an `initial_lr` set during initialization, which is then multiplied by the learning rate schedule multiplier:

```python
for group in optimizer.param_groups:
    group["lr"] = group["initial_lr"] * lrm
    if group['kind'] == 'muon':
        group["momentum"] = muon_momentum
        group["weight_decay"] = muon_weight_decay
```

**Key points:**
- **AdamW groups** (embeddings, unembedding, scalars): Only learning rate is updated via `adamw_step_fused` [nanochat/optim.py:21-50]().
- **Muon groups** (matrices): Learning rate, momentum, and weight decay are all scheduled dynamically and updated via `muon_step_fused` [nanochat/optim.py:112-149]().
- **Initial LR preservation**: The `initial_lr` field preserves the base learning rate, allowing the schedule to multiply it without accumulating errors [scripts/base_train.py:505]().

Sources: [scripts/base_train.py:501-510](), [nanochat/optim.py:21-149]()

---

## Learning Rate Schedules

The learning rate follows a three-phase schedule: linear warmup, constant plateau, and linear warmdown [scripts/base_train.py:350-359]().

### Schedule Function: `get_lr_multiplier(it)`

Title: LR Multiplier Phases
```mermaid
graph LR
    subgraph "Phase 1: Warmup"
        W1["it < warmup_iters"]
        W2["lrm = (it + 1) / warmup_iters"]
        W1 --> W2
    end
    
    subgraph "Phase 2: Constant"
        C1["it <= num_iterations - warmdown_iters"]
        C2["lrm = 1.0"]
        C1 --> C2
    end
    
    subgraph "Phase 3: Warmdown"
        D1["it > num_iterations - warmdown_iters"]
        D2["progress = (num_iterations - it) / warmdown_iters"]
        D3["lrm = progress * 1.0 + (1 - progress) * final_lr_frac"]
        D1 --> D2
        D2 --> D3
    end
```

**Schedule parameters:**

| Parameter | CLI Argument | Default | Purpose |
|-----------|--------------|---------|---------|
| `warmup_iters` | `--warmup-steps` | 40 | Linear increase to initial LR |
| `warmdown_iters` | `--warmdown-ratio` | 0.65 | `warmdown_ratio * num_iterations` |
| `final_lr_frac` | `--final-lr-frac` | 0.05 | Final LR as fraction of initial LR |

Sources: [scripts/base_train.py:67-69](), [scripts/base_train.py:350-359]()

---

## Momentum and Weight Decay Schedules

In addition to learning rate scheduling, the Muon optimizer uses dynamic momentum and weight decay schedules.

### Momentum Schedule: `get_muon_momentum(it)`

The Muon momentum parameter warms up from 0.85 to 0.95 over the first 300 steps [scripts/base_train.py:362-365]():

```python
def get_muon_momentum(it):
    frac = min(it / 300, 1)
    momentum = (1 - frac) * 0.85 + frac * 0.95
    return momentum
```

Starting with lower momentum (0.85) provides more exploratory behavior early in training, while ramping to higher momentum (0.95) adds stability as training progresses.

Sources: [scripts/base_train.py:362-365]()

### Weight Decay Schedule: `get_weight_decay(it)`

Weight decay linearly decays from its initial value to zero over the course of training [scripts/base_train.py:368-369]():

```python
def get_weight_decay(it):
    return weight_decay_scaled * (1 - it / num_iterations)
```

Decaying weight decay to zero prevents excessive regularization near the end of training, allowing the model to fit the data more precisely.

Sources: [scripts/base_train.py:368-369]()

---

## Timing and Synchronization

The training loop uses explicit synchronization points to measure accurate wall-clock time for each training step.

### Synchronization Points

```python
synchronize()  # Ensure all GPU work from previous step is complete
t0 = time.time()

# Gradient accumulation loop (forward/backward passes)
for micro_step in range(grad_accum_steps):
    ...

# Optimizer step
optimizer.step()
model.zero_grad(set_to_none=True)
train_loss_f = train_loss.item()  # CPU-GPU sync point

synchronize()  # Ensure all GPU work from this step is complete
t1 = time.time()
dt = t1 - t0
```

**Key synchronization mechanisms:**
1. **`synchronize()`**: Wrapper around `torch.cuda.synchronize()` that blocks until all CUDA kernels complete [scripts/base_train.py:88-90]().
2. **`.item()`**: Converts a GPU tensor to Python scalar, which implicitly synchronizes [scripts/base_train.py:511]().

Sources: [scripts/base_train.py:88-514]()

### Throughput Metrics

After each training step, several throughput metrics are computed:

| Metric | Formula | Purpose |
|--------|---------|---------|
| `tok_per_sec` | `total_batch_size / dt` | Tokens processed per second |
| `flops_per_sec` | `num_flops_per_token * total_batch_size / dt` | Floating point operations per second |
| `mfu` | `100 * flops_per_sec / (gpu_peak_flops * ddp_world_size)` | Model FLOPs Utilization percentage |

Sources: [scripts/base_train.py:522-524]()

---

## Memory Management

The training loop employs several memory optimization techniques to maximize batch sizes and minimize memory fragmentation.

### Garbage Collection Control

Python's garbage collector can cause unexpected latency spikes during training. The loop disables automatic GC after the first step [scripts/base_train.py:559-564]():

```python
if first_step_of_run:
    gc.collect()  # Manually collect garbage from initialization
    gc.freeze()   # Freeze all surviving objects (exclude from future GC)
    gc.disable()  # Disable automatic GC
elif step % 5000 == 0:
    gc.collect()  # Periodic manual collection for very long runs
```

Sources: [scripts/base_train.py:556-564]()

### FP8 Context Management

When FP8 training is enabled via `--fp8`, evaluation and sampling must temporarily disable FP8 to maintain precision. The `disable_fp8()` context manager [scripts/base_train.py:191-235]() temporarily swaps `Float8Linear` modules with standard `Linear` modules:

```python
with disable_fp8(model), autocast_ctx:
    val_bpb = evaluate_bpb(model, val_loader, eval_steps, token_bytes)
```

This ensures validation metrics are computed in consistent precision regardless of the training precision mode.

Sources: [scripts/base_train.py:47-48](), [scripts/base_train.py:191-235](), [scripts/base_train.py:408]()

### Memory Configuration

The script sets `PYTORCH_ALLOC_CONF` at the top of the file [scripts/base_train.py:15]():

```python
os.environ["PYTORCH_ALLOC_CONF"] = "expandable_segments:True"
```

This enables PyTorch's expandable segments allocator, which reduces memory fragmentation by allowing the CUDA caching allocator to expand existing memory segments rather than allocating new ones.

Sources: [scripts/base_train.py:15]()

---

## Training Step Code Map

Title: Code Entity Association Map
| Code Entity | File Reference | Role in Loop |
| :--- | :--- | :--- |
| `grad_accum_steps` | [scripts/base_train.py:396]() | Number of micro-batches per optimization step |
| `autocast_ctx` | [scripts/base_train.py:308]() | Context for mixed-precision forward passes |
| `muon_step_fused` | [nanochat/optim.py:112]() | Low-level kernel for matrix parameter updates |
| `adamw_step_fused` | [nanochat/optim.py:24]() | Low-level kernel for embedding/scalar updates |
| `get_lr_multiplier` | [scripts/base_train.py:350]() | Implements the 3-phase learning rate schedule |
| `smooth_train_loss` | [scripts/base_train.py:519]() | EMA of training loss for logging |

Sources: [scripts/base_train.py:308-519](), [nanochat/optim.py:24-112]()

---

# Page: Evaluation and Checkpointing During Training

# Evaluation and Checkpointing During Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/checkpoint_manager.py](nanochat/checkpoint_manager.py)
- [scripts/base_train.py](scripts/base_train.py)

</details>



## Purpose and Scope

This page documents how the base training script performs periodic evaluation and saves checkpoints during the training loop. It covers the three types of evaluation (validation BPB, CORE metric, and sampling), checkpoint saving strategies, and the state management that enables exact training resumption.

For information about the overall training loop structure, see [Base Training Script Architecture](3.1). For checkpoint loading and warm-start strategies used in SFT, see [Checkpoint Management](11.1). For details about the CORE metric itself, see [CORE Score and Validation Metrics](9.1).

---

## Overview: Evaluation and Checkpoint Integration

The training loop in `base_train.py` interleaves training steps with periodic evaluation and checkpoint saving. All operations occur at configurable intervals controlled by CLI arguments.

Title: Training Loop Evaluation and Checkpointing Flow
```mermaid
graph TB
    LOOP["Training Loop<br/>while step <= num_iterations"]
    
    subgraph "Conditional Evaluation (DDP-aware)"
        EVAL_BPB["step % eval_every == 0<br/>or last_step?"]
        EVAL_CORE["step % core_metric_every == 0<br/>or last_step?"]
        EVAL_SAMPLE["step % sample_every == 0<br/>or last_step?"]
    end
    
    subgraph "Evaluation Handlers"
        BPB["evaluate_bpb()<br/>All ranks participate<br/>val_loader"]
        CORE["evaluate_core()<br/>All ranks participate<br/>orig_model, disable_fp8"]
        SAMPLE["Engine.generate_batch()<br/>Master process only<br/>Fixed prompts"]
    end
    
    subgraph "Checkpoint Saving"
        SAVE_CHECK["step % save_every == 0<br/>or last_step?"]
        SAVE["save_checkpoint()<br/>Rank 0: model + meta<br/>All ranks: optimizer shard"]
    end
    
    TRAIN_STEP["Training Step<br/>grad accumulation<br/>optimizer.step()"]
    
    LOOP --> EVAL_BPB
    EVAL_BPB -->|Yes| BPB
    EVAL_BPB -->|No| EVAL_CORE
    BPB --> EVAL_CORE
    
    EVAL_CORE -->|Yes| CORE
    EVAL_CORE -->|No| EVAL_SAMPLE
    CORE --> EVAL_SAMPLE
    
    EVAL_SAMPLE -->|Yes| SAMPLE
    EVAL_SAMPLE -->|No| SAVE_CHECK
    SAMPLE --> SAVE_CHECK
    
    SAVE_CHECK -->|Yes| SAVE
    SAVE_CHECK -->|No| CHECK_LAST
    SAVE --> CHECK_LAST
    
    CHECK_LAST["last_step?"]
    CHECK_LAST -->|Yes| END["Break loop"]
    CHECK_LAST -->|No| TRAIN_STEP
    
    TRAIN_STEP --> LOOP
```

**Default Evaluation Schedule**

| Evaluation Type | Default Frequency | CLI Argument | All Ranks? |
|----------------|-------------------|--------------|------------|
| Validation BPB | Every 250 steps | `--eval-every` | Yes |
| CORE Metric | Every 2000 steps | `--core-metric-every` | Yes |
| Sampling | Every 2000 steps | `--sample-every` | Master only |
| Checkpoint Save | End of run only | `--save-every` | Rank-aware |

Sources: [scripts/base_train.py:72-77](), [scripts/base_train.py:408-495]()

---

## Validation BPB Evaluation

### Purpose and Execution

Validation BPB (bits per byte) measures the model's loss on held-out validation data, normalized to be vocabulary-invariant. This is the primary metric for tracking training progress.

Title: Validation BPB Evaluation Data Flow
```mermaid
graph LR
    TRIGGER["step % eval_every == 0<br/>or last_step"]
    
    subgraph "Evaluation Setup"
        SET_EVAL["model.eval()<br/>Switch to eval mode"]
        BUILD_LOADER["build_val_loader()<br/>tokenizing_distributed_data_loader_bos_bestfit"]
        CALC_STEPS["eval_steps = eval_tokens /<br/>(device_batch_size * max_seq_len * ddp_world_size)"]
    end
    
    subgraph "FP8 Handling"
        DISABLE["disable_fp8(model)<br/>Context manager<br/>Swaps Float8Linear -> Linear"]
    end
    
    subgraph "Evaluation"
        EVAL["evaluate_bpb(model, val_loader,<br/>eval_steps, token_bytes)"]
        REDUCE["DDP all_reduce<br/>Average loss across ranks"]
    end
    
    subgraph "Logging"
        TRACK["min_val_bpb = min(val_bpb, min_val_bpb)"]
        LOG["wandb.log({<br/>val/bpb,<br/>step,<br/>total_training_flops,<br/>total_training_time<br/>})"]
    end
    
    RESTORE["model.train()<br/>Return to training mode"]
    
    TRIGGER --> SET_EVAL
    SET_EVAL --> BUILD_LOADER
    BUILD_LOADER --> CALC_STEPS
    CALC_STEPS --> DISABLE
    DISABLE --> EVAL
    EVAL --> REDUCE
    REDUCE --> TRACK
    TRACK --> LOG
    LOG --> RESTORE
```

### Implementation Details

The validation evaluation happens at [scripts/base_train.py:413-428](). Key aspects:

**Token Budget**: The `--eval-tokens` argument (default: `80*524288` = 41,943,040 tokens) controls how many validation tokens to evaluate [scripts/base_train.py:73](). This is divided equally across all DDP ranks.

**FP8 Disabling**: When FP8 training is enabled, the `disable_fp8` context manager [scripts/base_train.py:196-239]() temporarily swaps `Float8Linear` modules with standard `Linear` modules to ensure consistent BF16 evaluation.

**All-Ranks Participation**: Unlike sampling, all DDP ranks participate in validation evaluation. The `evaluate_bpb` function [nanochat/loss_eval.py:9-65]() performs internal all-reduce operations to aggregate losses across ranks [nanochat/loss_eval.py:55-58]().

**Bits Per Byte Calculation**: Instead of a naive mean loss, `evaluate_bpb` calculates the sum of negative log-likelihoods (nats) and divides by the sum of bytes represented by those tokens, then converts to bits [nanochat/loss_eval.py:11-16](). It uses `token_bytes` to mask special tokens or ignore indices [nanochat/loss_eval.py:23-25]().

Sources: [scripts/base_train.py:413-428](), [scripts/base_train.py:196-239](), [scripts/base_train.py:73](), [nanochat/loss_eval.py:9-65]()

---

## CORE Metric Evaluation

### Purpose and Execution

CORE (Centered-over-Random Evaluation) measures zero-shot and few-shot performance on in-context learning tasks. This metric correlates with general model capability and is the primary target for the Time-to-GPT-2 Leaderboard.

Title: CORE Metric Evaluation Pipeline
```mermaid
graph TB
    TRIGGER["step % core_metric_every == 0<br/>and step > 0<br/>or last_step"]
    
    subgraph "Model Preparation"
        SET_EVAL["model.eval()"]
        USE_ORIG["Use orig_model<br/>(uncompiled)<br/>Inputs change shape"]
        DISABLE_FP8["disable_fp8(orig_model)<br/>Context manager"]
    end
    
    subgraph "CORE Evaluation Function"
        DOWNLOAD["Download eval_bundle.zip<br/>if not exists"]
        LOAD_CONFIG["Load core.yaml<br/>Load eval_meta_data.csv"]
        
        subgraph "For each ICL task"
            LOAD_DATA["Load task data<br/>from eval_data/"]
            SHUFFLE["Shuffle with seed 1337<br/>Subsample if max_per_task > 0"]
            EVAL_TASK["evaluate_task()<br/>from nanochat.core_eval"]
            COMPUTE_CENTERED["centered = (acc - baseline) /<br/>(1 - baseline)"]
        end
        
        AVERAGE["core_metric = mean(centered_results)"]
    end
    
    LOG["wandb.log({<br/>core_metric,<br/>centered_results,<br/>step,<br/>total_training_flops<br/>})"]
    
    RESTORE["model.train()"]
    
    TRIGGER --> SET_EVAL
    SET_EVAL --> USE_ORIG
    USE_ORIG --> DISABLE_FP8
    DISABLE_FP8 --> DOWNLOAD
    DOWNLOAD --> LOAD_CONFIG
    LOAD_CONFIG --> LOAD_DATA
    LOAD_DATA --> SHUFFLE
    SHUFFLE --> EVAL_TASK
    EVAL_TASK --> COMPUTE_CENTERED
    COMPUTE_CENTERED --> AVERAGE
    AVERAGE --> LOG
    LOG --> RESTORE
```

### Implementation Details

CORE evaluation happens at [scripts/base_train.py:434-445]() and delegates to `evaluate_core` from [scripts/base_eval.py:107-173]().

**Uncompiled Model**: The evaluation uses `orig_model` instead of the compiled model because task inputs have varying sequence lengths, which would cause recompilation overhead [scripts/base_train.py:436]().

**Task Subsampling**: The `--core-metric-max-per-task` argument (default: 500) limits the number of examples per task for faster evaluation during training [scripts/base_train.py:75](). Full evaluation uses all examples.

**DDP Participation**: All ranks evaluate CORE tasks. The `evaluate_task` function handles DDP-aware batching and reduction internally.

**Eval Bundle**: The evaluation bundle contains:
- `core.yaml`: Task configuration (task types, num_fewshot, dataset URIs) [scripts/base_eval.py:124]()
- `eval_data/`: JSON lines files for each task [scripts/base_eval.py:149]()
- `eval_meta_data.csv`: Random baseline values for centered scoring [scripts/base_eval.py:120]()

The bundle is downloaded once and cached at `<base_dir>/eval_bundle/` [scripts/base_eval.py:95-105]().

**Centered Scoring**: Each task's raw accuracy is centered using the formula:
`centered = (accuracy - 0.01 * random_baseline) / (1.0 - 0.01 * random_baseline)` [scripts/base_eval.py:162]().
The CORE metric is the average of all centered scores [scripts/base_eval.py:167]().

Sources: [scripts/base_train.py:434-445](), [scripts/base_eval.py:107-173](), [scripts/base_eval.py:92-105](), [scripts/base_eval.py:162-167]()

---

## Sampling from the Model

### Purpose and Execution

Periodic sampling generates text from fixed prompts to qualitatively track the model's generation quality over training. This provides human-readable progress indicators.

Title: Model Sampling and Generation Flow
```mermaid
graph LR
    TRIGGER["step % sample_every == 0<br/>and master_process<br/>and step > 0<br/>or last_step"]
    
    subgraph "Setup"
        SET_EVAL["model.eval()"]
        PROMPTS["prompts = [<br/>'The capital of France is',<br/>'The chemical symbol of gold is',<br/>'If yesterday was Friday...',<br/>... 7 prompts total<br/>]"]
        ENGINE["engine = Engine(orig_model, tokenizer)"]
    end
    
    subgraph "Generation Loop"
        TOKENIZE["tokens = tokenizer(prompt,<br/>prepend='<|bos|>')"]
        DISABLE["disable_fp8(orig_model)"]
        GENERATE["sample = engine.generate_batch(<br/>tokens,<br/>num_samples=1,<br/>max_tokens=16,<br/>temperature=0<br/>)"]
        DECODE["text = tokenizer.decode(sample[0])"]
        PRINT["print0(text)"]
    end
    
    RESTORE["model.train()"]
    
    TRIGGER --> SET_EVAL
    SET_EVAL --> PROMPTS
    PROMPTS --> ENGINE
    ENGINE --> TOKENIZE
    TOKENIZE --> DISABLE
    DISABLE --> GENERATE
    GENERATE --> DECODE
    DECODE --> PRINT
    PRINT -->|Next prompt| TOKENIZE
    PRINT -->|Done| RESTORE
```

### Implementation Details

Sampling occurs at [scripts/base_train.py:449-466]() with several key characteristics:

**Master Process Only**: Unlike BPB and CORE evaluation, sampling runs only on rank 0 to avoid redundant output [scripts/base_train.py:449]().

**Deterministic Generation**: Temperature is set to 0 for greedy decoding, ensuring deterministic outputs that can be compared across training steps [scripts/base_train.py:464]().

**Fixed Prompts**: Seven prompts cover factual knowledge, logic, and general text generation [scripts/base_train.py:450-458]().

**Short Generations**: `max_tokens=16` keeps outputs concise while still demonstrating the model's understanding [scripts/base_train.py:464]().

**Uncompiled Model**: Uses `orig_model` to avoid recompilation overhead from varying input lengths [scripts/base_train.py:460]().

Sources: [scripts/base_train.py:449-466]()

---

## Checkpoint Saving

### What Gets Saved

Checkpoints consist of three components, saved as separate files:

Title: Checkpoint Component Architecture
```mermaid
graph TB
    subgraph "Checkpoint Components"
        MODEL["model_NNNNNN.pt<br/><b>Model State Dict</b><br/>Saved by: Rank 0 only<br/>Contents:<br/>- All parameter tensors<br/>- Buffer states<br/>From: orig_model.state_dict()"]
        
        OPTIM["optim_NNNNNN_rankR.pt<br/><b>Optimizer State Dict</b><br/>Saved by: Each rank separately<br/>Contents:<br/>- Momentum buffers<br/>- Adam state (m, v)<br/>- Step counts<br/>From: optimizer.state_dict()"]
        
        META["meta_NNNNNN.json<br/><b>Metadata</b><br/>Saved by: Rank 0 only<br/>Contents:<br/>- step, val_bpb<br/>- model_config<br/>- user_config<br/>- device_batch_size<br/>- max_seq_len<br/>- total_batch_size<br/>- dataloader_state_dict<br/>- loop_state"]
    end
    
    subgraph "Dataloader State"
        DL_STATE["dataloader_state_dict:<br/>- epoch (int)<br/>- pq_idx (int)<br/>- rg_idx (int)<br/>Enables exact resumption"]
    end
    
    subgraph "Loop State"
        LOOP_STATE["loop_state:<br/>- min_val_bpb<br/>- smooth_train_loss<br/>- total_training_time<br/>Preserves training metrics"]
    end
    
    META --> DL_STATE
    META --> LOOP_STATE
```

### Checkpoint Metadata Structure

The metadata JSON file contains comprehensive training state [scripts/base_train.py:475-489]():

| Field | Type | Purpose |
|-------|------|---------|
| `step` | int | Training step number |
| `val_bpb` | float | Validation BPB at this step |
| `model_config` | dict | Full `GPTConfig` as dict |
| `user_config` | dict | All CLI arguments (`args`) |
| `device_batch_size` | int | Per-device batch size |
| `max_seq_len` | int | Sequence length |
| `total_batch_size` | int | Total batch size in tokens |
| `dataloader_state_dict` | dict | Dataloader position (epoch, pq_idx, rg_idx) |
| `loop_state` | dict | Training metrics (min_val_bpb, smooth_train_loss, total_training_time) |

Sources: [scripts/base_train.py:475-489]()

---

## Checkpoint Saving Logic

### When Checkpoints Are Saved

Title: Checkpoint Saving Decision Logic
```mermaid
graph TD
    CHECK{"Checkpoint condition"}
    
    LAST["last_step<br/>(step == num_iterations)"]
    PERIODIC["step % save_every == 0<br/>and save_every > 0<br/>and step > 0"]
    SKIP_RESUME["step != resume_from_step"]
    
    subgraph "Checkpoint Save Operation"
        RANK0_MODEL["Rank 0:<br/>Save model_NNNNNN.pt<br/>Save meta_NNNNNN.json"]
        ALL_OPTIM["All ranks:<br/>Save optim_NNNNNN_rankR.pt"]
    end
    
    SKIP["Skip checkpoint save"]
    
    CHECK --> LAST
    CHECK --> PERIODIC
    
    LAST -->|True| SKIP_RESUME
    PERIODIC -->|True| SKIP_RESUME
    
    SKIP_RESUME -->|True| RANK0_MODEL
    SKIP_RESUME -->|False| SKIP
    
    RANK0_MODEL --> ALL_OPTIM
```

**Default Behavior**: By default (`--save-every=-1`), checkpoints are saved only at the end of training [scripts/base_train.py:77]().

**Periodic Saving**: Setting `--save-every=N` saves checkpoints every N steps [scripts/base_train.py:469]().

**Resume Skip**: When resuming from a checkpoint, the first step after resumption does not save to avoid duplicate checkpoints [scripts/base_train.py:469]().

### Directory Structure

Checkpoints are saved to `<base_dir>/base_checkpoints/<model_tag>/` [scripts/base_train.py:154-156](). The `model_tag` can be overridden with `--model-tag=custom_name` [scripts/base_train.py:79]().

Sources: [scripts/base_train.py:469-491](), [scripts/base_train.py:154-156](), [scripts/base_train.py:77-79]()

---

## Rank-Aware Saving

The checkpoint saving process is DDP-aware:

Title: Distributed Checkpoint Saving Implementation
```mermaid
graph LR
    subgraph "save_checkpoint() Logic"
        CALL["save_checkpoint(<br/>checkpoint_dir,<br/>step,<br/>model_state_dict,<br/>optimizer_state_dict,<br/>metadata,<br/>rank=ddp_rank<br/>)"]
    end
    
    subgraph "Rank 0 Operations"
        R0_MODEL["torch.save(<br/>model_state_dict,<br/>'model_NNNNNN.pt'<br/>)"]
        R0_META["json.dump(<br/>metadata,<br/>'meta_NNNNNN.json'<br/>)"]
    end
    
    subgraph "All Ranks Operations"
        ALL_OPTIM["torch.save(<br/>optimizer_state_dict,<br/>'optim_NNNNNN_rankR.pt'<br/>)"]
    end
    
    CALL -->|if rank == 0| R0_MODEL
    CALL -->|if rank == 0| R0_META
    CALL -->|all ranks| ALL_OPTIM
```

**Model Redundancy Avoidance**: Only rank 0 saves the model state dict to avoid writing identical copies across ranks [nanochat/checkpoint_manager.py:42-48]().

**Optimizer Sharding**: Each rank saves its own optimizer state because distributed optimizers maintain separate states for parameter shards [nanochat/checkpoint_manager.py:54-58]().

Sources: [nanochat/checkpoint_manager.py:41-59](), [scripts/base_train.py:32]()

---

## Training Resumption

### Resume Mechanism

Training can be resumed from any saved checkpoint using `--resume-from-step=NNNNNN` [scripts/base_train.py:70]().

Title: Training Resumption Data Flow
```mermaid
graph TB
    subgraph "Resume Initialization"
        ARG["--resume-from-step=NNNNNN"]
        CHECK_FLAG["resuming = (args.resume_from_step != -1)"]
    end
    
    subgraph "Checkpoint Loading"
        LOAD["load_checkpoint(<br/>checkpoint_dir,<br/>step,<br/>device,<br/>load_optimizer=True,<br/>rank=ddp_rank<br/>)"]
        RETURN["Returns:<br/>- model_data<br/>- optimizer_data<br/>- meta_data"]
    end
    
    subgraph "State Restoration"
        LOAD_MODEL["model.load_state_dict(<br/>model_data,<br/>strict=True,<br/>assign=True<br/>)"]
        LOAD_OPT["optimizer.load_state_dict(<br/>optimizer_data<br/>)"]
        LOAD_DATALOADER["dataloader_resume_state_dict =<br/>meta_data['dataloader_state_dict']"]
        LOAD_LOOP["step = meta_data['step']<br/>val_bpb = meta_data['val_bpb']<br/>loop_state = meta_data['loop_state']"]
    end
    
    CONTINUE["Training continues<br/>from step+1"]
    
    ARG --> CHECK_FLAG
    CHECK_FLAG -->|True| LOAD
    LOAD --> RETURN
    RETURN --> LOAD_MODEL
    RETURN --> LOAD_OPT
    RETURN --> LOAD_DATALOADER
    RETURN --> LOAD_LOOP
    LOAD_LOOP --> CONTINUE
```

### State Components Restored

| Component | Restoration Point | Purpose |
|-----------|------------------|---------|
| Model Parameters | [scripts/base_train.py:161]() | Exact model weights |
| Optimizer State | [scripts/base_train.py:318]() | Momentum, Adam m/v buffers |
| Training Step | [scripts/base_train.py:391]() | Iteration counter |
| Validation BPB | [scripts/base_train.py:393]() | Last measured val loss |
| Loop State | [scripts/base_train.py:392-396]() | min_val_bpb, smooth_train_loss, total_training_time |
| Dataloader State | [scripts/base_train.py:329-330]() | Exact position: epoch, pq_idx, rg_idx |

### Exact Resumption Guarantees

The resume mechanism ensures **bit-exact** continuation of training:

**Data Position**: The dataloader state dict captures the exact position in the dataset (parquet index, row group index, epoch) [scripts/base_train.py:329-330](). This ensures no data is skipped or repeated.

**Optimizer Momentum**: Loading the optimizer state dict restores all momentum buffers and Adam statistics, ensuring identical gradient updates [scripts/base_train.py:318]().

**Learning Rate Schedule**: The step counter is restored, so learning rate schedules (warmup, warmdown) continue from the correct phase [scripts/base_train.py:391]().

Sources: [scripts/base_train.py:157-163](), [scripts/base_train.py:329-330](), [scripts/base_train.py:384-396](), [scripts/base_train.py:318]()

---

## Evaluation and Checkpoint Code Entities

### Key Functions and Classes

Title: Evaluation and Checkpointing Entity Relationship
```mermaid
graph TB
    subgraph "Evaluation Functions"
        EVAL_BPB["evaluate_bpb()<br/>File: nanochat/loss_eval.py<br/>Purpose: Compute validation BPB<br/>DDP-aware: Yes"]
        
        EVAL_CORE["evaluate_core()<br/>File: scripts/base_eval.py:107<br/>Purpose: Compute CORE metric<br/>DDP-aware: Yes"]
        
        ENGINE_GEN["Engine.generate_batch()<br/>File: nanochat/engine.py<br/>Purpose: Generate text samples<br/>DDP-aware: No (master only)"]
    end
    
    subgraph "Checkpoint Functions"
        SAVE_CKPT["save_checkpoint()<br/>File: nanochat/checkpoint_manager.py:41<br/>Args: checkpoint_dir, step, model_data,<br/>optimizer_data, meta_data, rank<br/>Rank-aware: Yes"]
        
        LOAD_CKPT["load_checkpoint()<br/>File: nanochat/checkpoint_manager.py:60<br/>Args: checkpoint_dir, step, device,<br/>load_optimizer, rank<br/>Returns: model_data, optimizer_data, meta_data"]
    end
    
    subgraph "Context Managers"
        DISABLE_FP8["disable_fp8(model)<br/>File: scripts/base_train.py:196<br/>Purpose: Temporarily swap Float8Linear -> Linear<br/>Used during: Evaluation"]
    end
    
    subgraph "Data Classes"
        LOOP_STATE["loop_state dict<br/>Fields: min_val_bpb, smooth_train_loss,<br/>total_training_time"]
        
        DL_STATE["dataloader_state_dict<br/>Fields: epoch, pq_idx, rg_idx"]
    end
    
    SAVE_CKPT --> LOOP_STATE
    SAVE_CKPT --> DL_STATE
```

### Training Loop Integration Points

| Code Location | Purpose | Frequency |
|--------------|---------|-----------|
| [scripts/base_train.py:413-428]() | Validation BPB evaluation | Every `eval_every` steps |
| [scripts/base_train.py:434-445]() | CORE metric evaluation | Every `core_metric_every` steps |
| [scripts/base_train.py:449-466]() | Model sampling | Every `sample_every` steps |
| [scripts/base_train.py:469-491]() | Checkpoint saving | Every `save_every` steps or at end |
| [scripts/base_train.py:157-163]() | Resume checkpoint loading | Once if `resume_from_step != -1` |
| [scripts/base_train.py:329-330]() | Resume dataloader state | Once if resuming |

Sources: [scripts/base_train.py:413-491](), [scripts/base_train.py:157-163](), [scripts/base_train.py:329-330](), [nanochat/checkpoint_manager.py:41-73]()

---

## CLI Arguments Reference

### Evaluation Control

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--eval-every` | int | 250 | Evaluate validation BPB every N steps (-1 = disable) |
| `--eval-tokens` | int | 80*524288 | Number of tokens for validation evaluation |
| `--core-metric-every` | int | 2000 | Evaluate CORE metric every N steps (-1 = disable) |
| `--core-metric-max-per-task` | int | 500 | Examples per task for CORE (for faster eval) |
| `--sample-every` | int | 2000 | Sample from model every N steps (-1 = disable) |

### Checkpoint Control

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--save-every` | int | -1 | Save checkpoints every N steps (-1 = only at end) |
| `--resume-from-step` | int | -1 | Resume training from this step (-1 = disable) |
| `--model-tag` | str | None | Override model tag for checkpoint directory (default: `d{depth}`) |

Sources: [scripts/base_train.py:72-77](), [scripts/base_train.py:70](), [scripts/base_train.py:79]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/gpt.py](nanochat/gpt.py)

</details>



The nanochat model is a decoder-only transformer implemented in the `GPT` class at [nanochat/gpt.py:156-425](). The architecture includes several modern improvements: rotary embeddings, QK normalization, untied embeddings, value embeddings, per-layer residual scalars, and sliding window attention via Flash Attention 3.

This page provides a structural overview of the model architecture. For implementation details, see the child pages:
- **GPT Transformer Architecture** ([GPT Transformer Architecture](#4.1)): Core `GPT` class, `Block` module, untied weights, and per-layer scalars.
- **Attention Mechanisms and Flash Attention** ([Attention Mechanisms and Flash Attention](#4.2)): `CausalSelfAttention` implementation, Flash Attention 3 integration, sliding windows, rotary embeddings, QK normalization, and KV cache.
- **Model Configuration and Weight Initialization** ([Model Configuration and Weight Initialization](#4.3)): `GPTConfig` dataclass, parameter initialization strategies, and the `init_weights` method.

## GPT Class Structure

The `GPT` class inherits from `nn.Module` and contains the following components defined in `__init__()`:

```mermaid
graph TB
    GPT["GPT(nn.Module)"]
    
    subgraph "self.transformer (nn.ModuleDict)"
        WTE["wte: nn.Embedding<br/>(padded_vocab_size, n_embd)"]
        H["h: nn.ModuleList<br/>[Block_0, Block_1, ..., Block_n_layer-1]"]
    end
    
    subgraph "Top-level modules"
        LMHead["self.lm_head<br/>nn.Linear(n_embd, padded_vocab_size, bias=False)"]
        ValueEmbeds["self.value_embeds<br/>nn.ModuleDict<br/>{str(i): nn.Embedding for alternating i}"]
    end
    
    subgraph "Learnable scalars"
        ResidLambdas["self.resid_lambdas<br/>nn.Parameter(shape=(n_layer,))"]
        X0Lambdas["self.x0_lambdas<br/>nn.Parameter(shape=(n_layer,))"]
    end
    
    subgraph "Buffers (non-persistent)"
        Cos["self.cos<br/>Precomputed rotary embeddings<br/>shape: (1, rotary_seq_len, 1, head_dim/2)"]
        Sin["self.sin<br/>Precomputed rotary embeddings<br/>shape: (1, rotary_seq_len, 1, head_dim/2)"]
    end
    
    subgraph "Configuration"
        Config["self.config: GPTConfig<br/>- sequence_len: int<br/>- vocab_size: int<br/>- n_layer: int<br/>- n_head: int<br/>- n_kv_head: int<br/>- n_embd: int<br/>- window_pattern: str"]
        WindowSizes["self.window_sizes: List[Tuple[int, int]]<br/>Per-layer (left, right) window sizes"]
    end
    
    GPT --> WTE
    GPT --> H
    GPT --> LMHead
    GPT --> ValueEmbeds
    GPT --> ResidLambdas
    GPT --> X0Lambdas
    GPT --> Cos
    GPT --> Sin
    GPT --> Config
    GPT --> WindowSizes
```

**GPT Class Structure Diagram**: The `GPT` class contains `self.transformer` (a `ModuleDict` with `wte` embedding and `h` list of blocks), `self.lm_head` for unembedding, `self.value_embeds` for alternating layers, per-layer scalar parameters (`resid_lambdas`, `x0_lambdas`), precomputed rotary embeddings as buffers, and configuration objects.

Sources: [nanochat/gpt.py:163-195]()

## Block and Module Hierarchy

Each `Block` in `self.transformer.h` contains an attention layer and MLP:

```mermaid
graph TB
    Block["Block(nn.Module)<br/>nanochat/gpt.py:144-153"]
    
    subgraph "Block components"
        Attn["self.attn<br/>CausalSelfAttention(config, layer_idx)"]
        MLP_["self.mlp<br/>MLP(config)"]
    end
    
    subgraph "CausalSelfAttention (67-129)"
        AttnAttrs["Attributes:<br/>- layer_idx: int<br/>- n_head, n_kv_head, n_embd, head_dim<br/>"]
        CQ["self.c_q<br/>Linear(n_embd, n_head*head_dim, bias=False)"]
        CK["self.c_k<br/>Linear(n_embd, n_kv_head*head_dim, bias=False)"]
        CV["self.c_v<br/>Linear(n_embd, n_kv_head*head_dim, bias=False)"]
        CProj["self.c_proj<br/>Linear(n_embd, n_embd, bias=False)"]
        VEGate["self.ve_gate: Linear | None<br/>Linear(12, n_kv_head, bias=False)<br/>Only if has_ve(layer_idx, n_layer)"]
    end
    
    subgraph "MLP (131-141)"
        CFC["self.c_fc<br/>Linear(n_embd, 4*n_embd, bias=False)"]
        CProjMLP["self.c_proj<br/>Linear(4*n_embd, n_embd, bias=False)"]
    end
    
    Block --> Attn
    Block --> MLP_
    
    Attn --> AttnAttrs
    Attn --> CQ
    Attn --> CK
    Attn --> CV
    Attn --> CProj
    Attn --> VEGate
    
    MLP_ --> CFC
    MLP_ --> CProjMLP
```

**Block and Module Hierarchy Diagram**: Each `Block` contains `self.attn` (`CausalSelfAttention`) and `self.mlp` (`MLP`). The attention layer has Q/K/V projections (supporting GQA when `n_kv_head < n_head`), output projection `c_proj`, and optional `ve_gate` for value embeddings. The MLP has expansion layer `c_fc` (4× hidden dim) and projection `c_proj`. Note that `Linear` is a custom subclass that handles weight casting [nanochat/gpt.py:45-51]().

Sources: [nanochat/gpt.py:144-153](), [nanochat/gpt.py:67-129](), [nanochat/gpt.py:131-141]()

## Configuration

The `GPTConfig` dataclass at [nanochat/gpt.py:28-40]() defines model hyperparameters:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `sequence_len` | `int` | 2048 | Maximum sequence length for context window |
| `vocab_size` | `int` | 32768 | Vocabulary size (padded to multiple of 64 in `__init__`) |
| `n_layer` | `int` | 12 | Number of transformer blocks in `self.transformer.h` |
| `n_head` | `int` | 6 | Number of query heads |
| `n_kv_head` | `int` | 6 | Number of key/value heads (for Group-Query Attention) |
| `n_embd` | `int` | 768 | Embedding dimension |
| `window_pattern` | `str` | `"SSSL"` | Sliding window pattern: S=short (quarter context), L=long (full) |

**Group-Query Attention (GQA)**: When `n_kv_head < n_head`, multiple query heads share key/value projections [nanochat/gpt.py:76-79](). This reduces KV cache memory during inference.

**Sliding Window Pattern**: The `window_pattern` string is tiled across layers. `"SSSL"` creates layers with windows `[Short, Short, Short, Long, ...]`. The final layer always uses full context [nanochat/gpt.py:36-39](). The `_compute_window_sizes()` method at [nanochat/gpt.py:262-289]() converts the pattern to `(left, right)` tuples for Flash Attention 3.

For details, see [Model Configuration and Weight Initialization](#4.3).

Sources: [nanochat/gpt.py:28-40](), [nanochat/gpt.py:262-289]()

## Forward Pass Flow

The `forward()` method at [nanochat/gpt.py:390-425]() implements the forward pass:

```mermaid
graph TB
    Input["Input: idx (B, T)<br/>Optional: targets, kv_cache"]
    
    Embed["x = self.transformer.wte(idx)<br/>(B, T, n_embd)"]
    NormEmbed["x = norm(x)<br/>norm() calls F.rms_norm(x, (x.size(-1),))"]
    SaveX0["x0 = x<br/>Store initial embedding"]
    
    RotarySlice["T0 = kv_cache.get_pos() if kv_cache else 0<br/>cos_sin = (self.cos[:, T0:T0+T], self.sin[:, T0:T0+T])"]
    
    LoopStart["for i, block in enumerate(self.transformer.h):"]
    
    ResidMix["x = self.resid_lambdas[i] * x + self.x0_lambdas[i] * x0"]
    
    GetVE["ve = self.value_embeds[str(i)](idx) if str(i) in self.value_embeds else None"]
    
    BlockCall["x = block(x, ve, cos_sin, self.window_sizes[i], kv_cache)"]
    
    LoopEnd{{"Loop continues"}}
    
    NormFinal["x = norm(x)"]
    
    LMHeadProj["logits = self.lm_head(x)<br/>(B, T, padded_vocab_size)"]
    SliceVocab["logits = logits[..., :self.config.vocab_size]"]
    ToFloat["logits = logits.float()"]
    Softcap["softcap = 15<br/>logits = softcap * torch.tanh(logits / softcap)"]
    
    CheckTargets{"targets is not None?"}
    ComputeLoss["loss = F.cross_entropy(logits.view(-1, vocab_size),<br/>targets.view(-1), ignore_index=-1, reduction=loss_reduction)<br/>return loss"]
    ReturnLogits["return logits"]
    
    Input --> Embed
    Embed --> NormEmbed
    NormEmbed --> SaveX0
    SaveX0 --> RotarySlice
    RotarySlice --> LoopStart
    LoopStart --> ResidMix
    ResidMix --> GetVE
    GetVE --> BlockCall
    BlockCall --> LoopEnd
    LoopEnd -->|"i+1 < n_layer"| LoopStart
    LoopEnd -->|"Done"| NormFinal
    NormFinal --> LMHeadProj
    LMHeadProj --> SliceVocab
    SliceVocab --> ToFloat
    ToFloat --> Softcap
    Softcap --> CheckTargets
    CheckTargets -->|"Yes"| ComputeLoss
    CheckTargets -->|"No"| ReturnLogits
```

**Forward Pass Flow Diagram**: The `GPT.forward()` method performs token embedding, RMSNorm, saves `x0`, extracts rotary embeddings slice, loops through blocks with residual scaling, final norm, LM head projection, vocabulary slicing (removes padding), float conversion, softcap via `tanh`, and either returns loss (training) or logits (inference).

Each `Block.forward()` at [nanochat/gpt.py:150-153]() applies pre-norm residual:
```python
x = x + self.attn(norm(x), ve, cos_sin, window_size, kv_cache)
x = x + self.mlp(norm(x))
```

Sources: [nanochat/gpt.py:390-425](), [nanochat/gpt.py:150-153](), [nanochat/gpt.py:42-44]()

## Key Architectural Features

The model includes several modern architectural choices:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Positional Encoding** | Rotary embeddings (RoPE) via `apply_rotary_emb()` at [nanochat/gpt.py:57-65]() | Relative position encoding, no learned parameters |
| **Attention Normalization** | QK normalization via `norm()` at [nanochat/gpt.py:102]() | Stabilizes training, prevents attention entropy collapse |
| **Attention Backend** | `flash_attn` module routes to FA3 or SDPA | Hardware-adaptive performance optimization |
| **Sliding Windows** | `window_pattern` in config, computed by `_compute_window_sizes()` | Reduces computational cost for long contexts |
| **Untied Embeddings** | Separate `wte` and `lm_head` weights | Independent optimization of input/output embeddings |
| **Activation** | ReLU² (`F.relu(x).square()`) at [nanochat/gpt.py:139]() | Squared ReLU in MLP feedforward |
| **Normalization** | RMSNorm via `norm()` function, no learnable params | Simplified normalization using `F.rms_norm()` [nanochat/gpt.py:42-43]() |
| **Bias Terms** | All `Linear(..., bias=False)` | Reduces parameter count |
| **Value Embeddings** | Alternating layers via `has_ve()` at [nanochat/gpt.py:53-55]() | Adds model capacity with minimal FLOPs |
| **Per-Layer Scalars** | `resid_lambdas` and `x0_lambdas` parameters | Learnable residual stream routing [nanochat/gpt.py:403]() |
| **Logit Softcapping** | `15 * tanh(logits / 15)` at [nanochat/gpt.py:416]() | Bounds logits to prevent training instability |

For details, see [GPT Transformer Architecture](#4.1) and [Attention Mechanisms and Flash Attention](#4.2).

Sources: [nanochat/gpt.py:1-13](), [nanochat/gpt.py:42-65](), [nanochat/gpt.py:102](), [nanochat/gpt.py:139](), [nanochat/gpt.py:416]()

## Parameter Counting and FLOPs Estimation

The model provides methods for analyzing computational cost and parameter distribution:

**Parameter Counting**: The `num_scaling_params()` method at [nanochat/gpt.py:321-348]() returns a dictionary with parameter counts for different groups, enabling scaling law analysis using different parameter counting conventions.

**FLOPs Estimation**: The `estimate_flops()` method at [nanochat/gpt.py:294-319]() computes FLOPs per token for forward + backward pass, accounting for both matmuls and attention (with sliding window adjustments).

Sources: [nanochat/gpt.py:294-319](), [nanochat/gpt.py:321-348]()

## Optimizer Setup

The `setup_optimizer()` method at [nanochat/gpt.py:350-388]() implements a hybrid optimization strategy that groups parameters by type, using Muon for 2D matrices and AdamW for embeddings and scalars.

For details on the optimizer implementation and parameter grouping, see [Model Configuration and Weight Initialization](#4.3).

Sources: [nanochat/gpt.py:350-388]()

---

# Page: GPT Transformer Architecture

# GPT Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/gpt.py](nanochat/gpt.py)

</details>



This page documents the core GPT model implementation in `nanochat/gpt.py`, which defines the neural network architecture used for both base pretraining and fine-tuned chat models. The architecture is a decoder-only Transformer with several modern enhancements: rotary embeddings, untied weights, ReLU² activations, QK normalization, value embeddings, learnable per-layer scalars, and Flash Attention 3 integration.

---

## Architecture Overview

The GPT model follows a standard decoder-only Transformer design with modern modifications optimized for training efficiency and inference speed. It explicitly manages precision via a custom `Linear` layer rather than relying on `torch.amp.autocast`. [dev/LOG.md:72-83]()

### Natural Language to Code Entity Mapping

This diagram bridges the conceptual model components to the specific class and variable names used in the implementation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Tokens["Input Tokens"]
        Embedding["Word Embeddings"]
        Blocks["Transformer Layers"]
        Heads["Output Head"]
        Logits["Vocabulary Probabilities"]
    end

    subgraph "Code Entity Space (nanochat/gpt.py)"
        IDX["idx: torch.Tensor (B, T)"]
        WTE["GPT.transformer.wte: nn.Embedding"]
        BLOCK_CLASS["class Block(nn.Module)"]
        LM_HEAD["GPT.lm_head: Linear"]
        SOFTCAP["softcap: float = 20.0"]
    end

    Tokens -.->|represented by| IDX
    Embedding -.->|implemented by| WTE
    Blocks -.->|implemented by| BLOCK_CLASS
    Heads -.->|implemented by| LM_HEAD
    Logits -.->|scaled by| SOFTCAP

    IDX --> WTE
    WTE --> BLOCK_CLASS
    BLOCK_CLASS --> LM_HEAD
    LM_HEAD --> SOFTCAP
```

**Sources:** [nanochat/gpt.py:156-212](), [nanochat/gpt.py:419-423]()

### GPTConfig Dataclass

The `GPTConfig` dataclass defines all architectural hyperparameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sequence_len` | int | 2048 | Maximum sequence length for training/inference |
| `vocab_size` | int | 32768 | Vocabulary size (tokenizer dependent) |
| `n_layer` | int | 12 | Number of transformer blocks |
| `n_head` | int | 6 | Number of query attention heads |
| `n_kv_head` | int | 6 | Number of key/value heads (enables GQA when < n_head) |
| `n_embd` | int | 768 | Model dimension (embedding size) |
| `window_pattern` | str | "SSSL" | Sliding window pattern (S=short, L=long) |

**Sources:** [nanochat/gpt.py:28-39]()

---

## Block Architecture

Each `Block` consists of a `CausalSelfAttention` layer followed by an `MLP` layer, both with pre-normalization and residual connections. [nanochat/gpt.py:144-153]()

### Detailed Data Flow

The following diagram tracks the data flow through a single block, highlighting the specific tensor operations and normalization points.

```mermaid
graph TD
    X["x (Residual Stream)"]
    X0["x0 (Initial Embedding)"]
    
    subgraph "Residual Modulation"
        RL["resid_lambdas[i]"]
        XL["x0_lambdas[i]"]
        MOD["x = RL * x + XL * x0"]
    end

    subgraph "Attention Branch"
        NORM1["norm(x) (RMSNorm)"]
        ATTN["CausalSelfAttention.forward"]
        ADD1["x = x + attn_out"]
    end

    subgraph "MLP Branch"
        NORM2["norm(x) (RMSNorm)"]
        MLP_OP["MLP.forward"]
        ADD2["x = x + mlp_out"]
    end

    X --> MOD
    X0 --> MOD
    MOD --> NORM1
    NORM1 --> ATTN
    ATTN --> ADD1
    MOD --> ADD1
    ADD1 --> NORM2
    NORM2 --> MLP_OP
    MLP_OP --> ADD2
    ADD1 --> ADD2
```

**Sources:** [nanochat/gpt.py:144-153](), [nanochat/gpt.py:406-417]()

### MLP Implementation

The MLP uses a two-layer feedforward network with ReLU² activation. This activation was chosen over standard ReLU or GeLU for improved training stability and performance in this architecture. [nanochat/gpt.py:7-7]()

```python
# From nanochat/gpt.py:131-141
class MLP(nn.Module):
    def __init__(self, config):
        super().__init__()
        self.c_fc = Linear(config.n_embd, 4 * config.n_embd, bias=False)
        self.c_proj = Linear(4 * config.n_embd, config.n_embd, bias=False)

    def forward(self, x):
        x = self.c_fc(x)
        x = F.relu(x).square() # ReLU² activation
        x = self.c_proj(x)
        return x
```

**Sources:** [nanochat/gpt.py:131-141]()

---

## Special Architectural Features

### Learnable Per-Layer Scalars

The model includes two types of learnable per-layer scalar parameters that modulate the residual stream. These scalars allow the network to learn the optimal depth and contribution of each block:

1.  **`resid_lambdas`**: Shape `(n_layer,)`, initialized to 1.0. Scales the incoming residual stream at the start of each block. [nanochat/gpt.py:174-179](), [nanochat/gpt.py:226-227]()
2.  **`x0_lambdas`**: Shape `(n_layer,)`, initialized to 0.1. Blends the initial normalized embedding (`x0`) back into every layer, acting as a "highway" for low-level features. [nanochat/gpt.py:174-179](), [nanochat/gpt.py:413]()

**Sources:** [nanochat/gpt.py:174-179](), [nanochat/gpt.py:226-227](), [nanochat/gpt.py:413]()

### Value Embeddings (ResFormer-style)

Value embeddings provide additional capacity by adding learned embeddings directly to the value vectors in attention, allowing the model to attend to fixed global features. [nanochat/gpt.py:93-97]()

*   **Placement**: Alternating layers, determined by `has_ve(layer_idx, n_layer)`. The last layer is always included to ensure high-level semantic features are available for prediction. [nanochat/gpt.py:53-55]()
*   **Gating**: An input-dependent gate is learned per head using the first 12 channels of the residual stream. [nanochat/gpt.py:81-82]()
*   **Formula**: `v = v + gate * value_embedding`, where `gate` is `3 * sigmoid(ve_gate(x))`. [nanochat/gpt.py:94-97]()

**Sources:** [nanochat/gpt.py:53-55](), [nanochat/gpt.py:81-82](), [nanochat/gpt.py:94-97](), [nanochat/gpt.py:181-183]()

### Untied Embeddings and Logit Softcapping

Unlike standard GPT-2, nanochat uses **untied weights** for the token embedding (`wte`) and the language model head (`lm_head`). [nanochat/gpt.py:6-9]() This allows for independent optimization and initialization of these layers, which is particularly important when using the Muon optimizer. [nanochat/gpt.py:169-173]()

The output logits are processed through a **softcap** of 20.0 to prevent training instability and logit drift:
`logits = 20.0 * torch.tanh(logits / 20.0)` [nanochat/gpt.py:419-423]()

**Sources:** [nanochat/gpt.py:6-9](), [nanochat/gpt.py:169-173](), [nanochat/gpt.py:419-423]()

### Custom Linear Layer and Explicit Dtype

To replace the "magic" of `torch.amp.autocast`, nanochat uses a custom `Linear` class. It ensures that matmuls occur in the activation's dtype (e.g., `bf16`) while keeping master weights in `fp32` for precision. [nanochat/gpt.py:45-50](), [dev/LOG.md:77-83]()

```python
# From nanochat/gpt.py:45-50
class Linear(nn.Linear):
    """nn.Linear that casts weights to match input dtype in forward.
    Replaces autocast: master weights stay fp32 for optimizer precision,
    but matmuls run in the activation dtype (typically bf16 from embeddings)."""
    def forward(self, x):
        return F.linear(x, self.weight.to(dtype=x.dtype))
```

**Sources:** [nanochat/gpt.py:45-50](), [dev/LOG.md:77-83]()

---

## Model Initialization

### Initialization Pattern: Meta Device

The `GPT` model utilizes a two-phase initialization to support large-scale distributed training and memory efficiency. This prevents OOM (Out Of Memory) errors during the setup phase on high-rank nodes.

1.  **`__init__`**: Executed in a `torch.device("meta")` context. It defines the module structure and parameter shapes without allocating real memory. [nanochat/gpt.py:157-162]()
2.  **`init_weights()`**: Materializes parameters on the actual device and performs initialization (e.g., normal distribution for weights, zeros for projections). [nanochat/gpt.py:194-250]()

**Sources:** [nanochat/gpt.py:157-162](), [nanochat/gpt.py:194-250]()

### Parameter Counting and FLOPs

The model provides methods to estimate its computational footprint, which is critical for scaling laws and performance benchmarking:

*   **`num_scaling_params()`**: Categorizes parameters into groups (e.g., `wte`, `value_embeds`, `transformer_matrices`). This is used for scaling law calculations in the complexity dial. [nanochat/gpt.py:300-354]()
*   **`estimate_flops()`**: Calculates FLOPs per token for forward and backward passes, accounting for the `window_pattern` which reduces attention compute in layers with short windows. [nanochat/gpt.py:356-383]()

**Sources:** [nanochat/gpt.py:300-354](), [nanochat/gpt.py:356-383]()

---

# Page: Attention Mechanisms and Flash Attention

# Attention Mechanisms and Flash Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/flash_attention.py](nanochat/flash_attention.py)
- [nanochat/fp8.py](nanochat/fp8.py)
- [nanochat/gpt.py](nanochat/gpt.py)
- [tests/test_attention_fallback.py](tests/test_attention_fallback.py)

</details>



## Purpose and Scope

This document details the attention mechanism implementation in nanochat's GPT model. It covers the unified Flash Attention interface (supporting Flash Attention 3 and SDPA fallback), Rotary Positional Embeddings (RoPE), QK Normalization, sliding window patterns, and the integration of Value Embeddings (ResFormer). For the broader transformer architecture, see [GPT Transformer Architecture](nanochat/gpt.py).

---

## Attention Architecture Overview

The nanochat model implements causal self-attention with several modern enhancements:

- **Flash Attention 3** on Hopper GPUs (H100) with automatic fallback to PyTorch SDPA on other hardware.
- **Sliding window attention** with configurable per-layer patterns.
- **Group-Query Attention (GQA)** for memory-efficient inference.
- **Rotary Positional Embeddings (RoPE)** for relative position encoding.
- **QK Normalization** for training stability.
- **Value Embeddings** (ResFormer-style) for increased capacity at low FLOP cost.

### CausalSelfAttention Module Structure

```mermaid
graph TB
    Input["Input x<br/>(B, T, C)"]
    
    subgraph Projections["Linear Projections"]
        ProjQ["c_q: Linear [nanochat/gpt.py:77]"]
        ProjK["c_k: Linear [nanochat/gpt.py:78]"]
        ProjV["c_v: Linear [nanochat/gpt.py:79]"]
    end
    
    subgraph Preprocessing["Preprocessing"]
        Reshape["view(B, T, H, D) [nanochat/gpt.py:89]"]
        RoPE["apply_rotary_emb [nanochat/gpt.py:57]"]
        QKNorm["norm(q), norm(k) [nanochat/gpt.py:102]"]
        VEGate["ve_gate: Linear [nanochat/gpt.py:82]"]
    end
    
    subgraph Attention["Flash Attention Interface [nanochat/flash_attention.py]"]
        FA3["flash_attn_func [nanochat/flash_attention.py:115]"]
        FA3KV["flash_attn_with_kvcache [nanochat/flash_attention.py:139]"]
    end
    
    Output["c_proj: Linear [nanochat/gpt.py:80]"]
    
    Input --> ProjQ
    Input --> ProjK
    Input --> ProjV
    
    ProjQ --> Reshape
    ProjK --> Reshape
    ProjV --> Reshape
    
    Reshape --> RoPE
    RoPE --> QKNorm
    Input --> VEGate
    
    QKNorm --> FA3
    QKNorm --> FA3KV
    VEGate --> FA3
    VEGate --> FA3KV
    
    FA3 --> Output
    FA3KV --> Output
```

**Sources:** [nanochat/gpt.py:67-128](), [nanochat/flash_attention.py:115-185]()

---

## Flash Attention 3 and SDPA Fallback

The codebase uses a unified interface in `nanochat/flash_attention.py` that automatically detects hardware capabilities and selects the most efficient kernel.

### Hardware Detection and Dispatch
The system attempts to load Flash Attention 3 (FA3) if a compatible GPU (Hopper sm90, Ada sm89, or Ampere sm80/86) is detected and the compute dtype is `bfloat16` [nanochat/flash_attention.py:23-68](). Specifically, for H100/Hopper, it uses the `varunneal/flash-attention-3` kernel [nanochat/flash_attention.py:35-37](). If these conditions are not met (e.g., on Blackwell sm100 or CPU/MPS), it falls back to PyTorch's `scaled_dot_product_attention` (SDPA) [nanochat/flash_attention.py:71-110]().

### Unified Interface Methods
The `flash_attn` object is a `SimpleNamespace` [nanochat/flash_attention.py:191-193]() providing two primary methods:
1.  `flash_attn_func`: Used during training. It handles causal masking and sliding windows [nanochat/flash_attention.py:115-136]().
2.  `flash_attn_with_kvcache`: Used during inference. It manages the `k_cache` and `v_cache` tensors in-place, matching the FA3 API [nanochat/flash_attention.py:139-185]().

### Layout Optimization
FA3 uses a native `(B, T, H, D)` layout [nanochat/gpt.py:89](). When falling back to SDPA, the implementation automatically transposes tensors to `(B, H, T, D)` and back to maintain consistency with the model's expectations [nanochat/flash_attention.py:131-136]().

**Sources:** [nanochat/flash_attention.py:1-193](), [nanochat/gpt.py:25-26](), [nanochat/gpt.py:88-91](), [tests/test_attention_fallback.py:1-46]()

---

## Sliding Window Attention

Sliding window attention limits the context a token can attend to, reducing the quadratic complexity of the attention matrix.

### Window Pattern Configuration
The `GPTConfig.window_pattern` string (e.g., `"SSSL"`) defines the pattern of "Short" (quarter context) and "Long" (full context) windows tiled across layers [nanochat/gpt.py:36-39](). The final layer is always forced to a "Long" window to ensure global context aggregation [nanochat/gpt.py:269-270]().

| Window Type | Logical Size | Implementation Tuple |
| :--- | :--- | :--- |
| **Short (S)** | `sequence_len // 4` | `(seq // 4, 0)` |
| **Long (L)** | `sequence_len` | `(-1, 0)` |

### Implementation in Attention
The window size is passed as a `(left, right)` tuple to the attention functions [nanochat/gpt.py:110, 119](). In the SDPA fallback, a boolean mask is explicitly constructed to enforce the window [nanochat/flash_attention.py:99-110]().

**Sources:** [nanochat/gpt.py:36-39](), [nanochat/gpt.py:260-287](), [nanochat/flash_attention.py:99-110]()

---

## Group-Query Attention (GQA)

GQA shares Key and Value heads across multiple Query heads to reduce memory bandwidth and KV cache size during inference.

- **Configuration**: Controlled by `n_head` (queries) and `n_kv_head` (keys/values) [nanochat/gpt.py:33-34]().
- **Projections**: `c_q` projects to `n_head * head_dim`, while `c_k` and `c_v` project to `n_kv_head * head_dim` [nanochat/gpt.py:77-79]().
- **SDPA Support**: The fallback explicitly sets `enable_gqa=True` when head counts differ [nanochat/flash_attention.py:134, 182]().

**Sources:** [nanochat/gpt.py:33-34](), [nanochat/gpt.py:77-79](), [nanochat/flash_attention.py:134, 182]()

---

## Rotary Positional Embeddings (RoPE)

RoPE encodes relative position by rotating pairs of dimensions in the Query and Key vectors.

### Precomputation and Application
Rotation frequencies are precomputed during `GPT` initialization [nanochat/gpt.py:243-258](). The `apply_rotary_emb` function splits the head dimension into two halves and applies the rotation [nanochat/gpt.py:57-65](). Note that the implementation rotates by `-theta` (transpose of textbook convention) for checkpoint compatibility [nanochat/gpt.py:58-59]().

```mermaid
graph LR
    subgraph RoPE_Logic ["apply_rotary_emb [nanochat/gpt.py:57]"]
        Split["Split x into x1, x2 [nanochat/gpt.py:62]"]
        Rotate1["y1 = x1*cos + x2*sin"]
        Rotate2["y2 = x1*(-sin) + x2*cos"]
        Concat["cat([y1, y2]) [nanochat/gpt.py:65]"]
    end
    
    Q_K["q, k (B, T, H, D)"] --> Split
    Rotate1 --> Concat
    Rotate2 --> Concat
    Concat --> Out["Rotated q, k"]
```

**Sources:** [nanochat/gpt.py:57-65](), [nanochat/gpt.py:243-258]()

---

## QK Normalization and Scaling

To improve training stability, nanochat applies `rms_norm` to both Queries and Keys after the RoPE application [nanochat/gpt.py:102]().

- **Normalization**: Uses a functional `rms_norm` without learnable parameters [nanochat/gpt.py:42-43]().
- **Sharpening**: After normalization, `q` and `k` are scaled by `1.2` to sharpen the attention distribution [nanochat/gpt.py:103-104]().

**Sources:** [nanochat/gpt.py:42-43](), [nanochat/gpt.py:102-104]()

---

## Value Embeddings (ResFormer)

Value Embeddings (VE) provide a direct path for token-specific information to enter the attention output, bypassing the standard projection for a subset of the signal.

### Implementation
- **Presence**: VEs are present on alternating layers, determined by `has_ve(layer_idx, n_layer)` [nanochat/gpt.py:53-55]().
- **Gating**: A small linear layer `ve_gate` (12 channels) produces an input-dependent scalar per KV head [nanochat/gpt.py:81-82]().
- **Mixing**: The gate (scaled to range `0-3` via `3 * sigmoid`) multiplies the retrieved value embedding before adding it to the projected value `v` [nanochat/gpt.py:96-97]().

**Sources:** [nanochat/gpt.py:53-55](), [nanochat/gpt.py:81-82](), [nanochat/gpt.py:94-97]()

---

## KV Cache Management

During inference, the `KVCache` class (from `nanochat/engine.py`) manages the memory buffers for keys and values across layers.

- **Structure**: Pre-allocated tensors of shape `(B, T_max, H_kv, D)` per layer [nanochat/gpt.py:113-114]().
- **In-place Updates**: The `flash_attn_with_kvcache` interface allows the attention kernel to write new keys and values directly into the pre-allocated cache [nanochat/flash_attention.py:168-170]().
- **Position Tracking**: `kv_cache.cache_seqlens` tracks the current write head for each sequence in the batch [nanochat/flash_attention.py:117](). The position is advanced after the last layer processes [nanochat/gpt.py:122-123]().

**Sources:** [nanochat/gpt.py:113-123](), [nanochat/flash_attention.py:139-185](), [nanochat/flash_attention.py:168-170]()

---

# Page: Model Configuration and Weight Initialization

# Model Configuration and Weight Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/gpt.py](nanochat/gpt.py)

</details>



This page documents the configuration and weight initialization system for the GPT model. It covers the `GPTConfig` dataclass, the meta-device initialization pattern used in `GPT.__init__()`, and the detailed weight initialization schemes in `GPT.init_weights()`. For the overall transformer architecture and forward pass, see [GPT Transformer Architecture](). For optimizer parameter grouping that depends on these initialization choices, see [MuonAdamW Hybrid Optimizer]().

---

## GPTConfig Dataclass

The `GPTConfig` dataclass [nanochat/gpt.py:28-40]() defines all architectural hyperparameters for the model. It uses Python's `@dataclass` decorator for clean, typed configuration.

```python
@dataclass
class GPTConfig:
    sequence_len: int = 2048
    vocab_size: int = 32768
    n_layer: int = 12
    n_head: int = 6          # number of query heads
    n_kv_head: int = 6       # number of key/value heads (GQA)
    n_embd: int = 768
    # Sliding window attention pattern string, tiled across layers. Final layer always L.
    # Characters: L=long (full context), S=short (quarter context)
    window_pattern: str = "SSSL"
```

**Key Configuration Parameters:**

| Parameter | Purpose | Default | Notes |
|-----------|---------|---------|-------|
| `sequence_len` | Maximum context length | 2048 | Used for sliding window sizing and rotary embedding precomputation [nanochat/gpt.py:30]() |
| `vocab_size` | Tokenizer vocabulary size | 32768 | Actual vocab size before padding [nanochat/gpt.py:31]() |
| `n_layer` | Number of transformer blocks | 12 | Depth of the model [nanochat/gpt.py:32]() |
| `n_head` | Number of query heads | 6 | For multi-head attention [nanochat/gpt.py:33]() |
| `n_kv_head` | Number of key/value heads | 6 | Enables Group-Query Attention (GQA) when `n_kv_head < n_head` [nanochat/gpt.py:34]() |
| `n_embd` | Model dimension | 768 | Width of the residual stream [nanochat/gpt.py:35]() |
| `window_pattern` | Sliding window pattern | "SSSL" | String of 'S' (short) and 'L' (long) tiled across layers [nanochat/gpt.py:39]() |

The configuration is passed to `GPT.__init__()` to construct the model. The "complexity dial" auto-configuration system (see [The Complexity Dial: Auto-Configuration System]()) automatically derives these values from a single `--depth` parameter.

**Sources:** [nanochat/gpt.py:28-40]()

---

## Meta-Device Initialization Pattern

The `GPT.__init__()` method [nanochat/gpt.py:157-193]() uses a critical design pattern: **it runs on the meta device**. This means the entire `__init__` performs shape and dtype calculations only, without allocating actual memory.

### Code-to-System Mapping: Initialization Flow
This diagram associates the conceptual initialization stages with the specific code entities in `nanochat/gpt.py`.

```mermaid
graph TB
    subgraph "nanochat/gpt.py: Initialization Flow"
        MetaContext["torch.device('meta') context<br/>(no actual memory allocation)"]
        Init["GPT.__init__(config)"]
        ShapeCalc["Shape calculations:<br/>- padded_vocab_size [170]<br/>- _compute_window_sizes() [167]"]
        ModuleTree["Build module tree:<br/>- nn.Embedding (wte) [172]<br/>- nn.ModuleList (h) [176]<br/>- nn.Parameter (resid_lambdas) [184]"]
        BufferReg["Register buffers:<br/>- cos, sin (meta tensors)<br/>persistent=False [191-192]"]
        
        MetaContext --> Init
        Init --> ShapeCalc
        ShapeCalc --> ModuleTree
        ModuleTree --> BufferReg
        
        InitWeights["GPT.init_weights() [194]"]
        RealData["Allocate real memory:<br/>- torch.nn.init.normal_()<br/>- torch.nn.init.uniform_()<br/>- torch.nn.init.zeros_()"]
        DtypeCast["Cast to COMPUTE_DTYPE:<br/>- wte/value_embeds → bf16/fp16 [244-246]<br/>- matrices stay fp32"]
        
        BufferReg --> InitWeights
        InitWeights --> RealData
        RealData --> DtypeCast
    end
```

**Why Meta-Device?**

The docstring at [nanochat/gpt.py:159-162]() explains:
```
NOTE a major footgun: this __init__ function runs in meta device context (!!)
Therefore, any calculations inside here are shapes and dtypes only, no actual data.
=> We actually initialize all data (parameters, buffers, etc.) in init_weights() instead.
```

This pattern enables:
1. **Lazy initialization**: Model structure is defined without memory allocation.
2. **Flexibility**: Weights can be initialized to real devices later (CPU, CUDA, distributed).
3. **Checkpoint loading**: Model can be built using `to_empty(device=device)` [nanochat/checkpoint_manager.py:103](), then weights loaded from disk without redundant initialization.

**Operations in `__init__`:**

- **Vocab padding** [nanochat/gpt.py:168-170](): Rounds `vocab_size` up to multiples of 64 for tensor core efficiency.
- **Window size computation** [nanochat/gpt.py:167](): Calls `_compute_window_sizes()` to generate per-layer sliding window tuples.
- **Module construction** [nanochat/gpt.py:171-185](): Builds the full module tree on meta device.
- **Buffer registration** [nanochat/gpt.py:191-192](): Registers `cos` and `sin` buffers with `persistent=False` (not saved to checkpoints).

**Sources:** [nanochat/gpt.py:157-193](), [nanochat/checkpoint_manager.py:100-105]()

---

## Weight Initialization Schemes

The `init_weights()` method [nanochat/gpt.py:194-250]() performs the actual parameter initialization. It uses specific schemes for each parameter type, carefully chosen for training stability.

### Code-to-System Mapping: Parameter Distributions
This diagram maps specific `GPT` class parameters to their initialization strategies defined in `init_weights()`.

```mermaid
graph LR
    subgraph "GPT.init_weights() [194-250]"
        WTE["GPT.transformer.wte<br/>Normal(0, 1.0) [211]"]
        LMHead["GPT.lm_head<br/>Normal(0, 0.001) [212]"]
        
        AttnQ["CausalSelfAttention.c_q<br/>Uniform(-s, s) [218]"]
        AttnK["CausalSelfAttention.c_k<br/>Uniform(-s, s) [219]"]
        AttnV["CausalSelfAttention.c_v<br/>Uniform(-s, s) [220]"]
        AttnProj["CausalSelfAttention.c_proj<br/>Zeros [221]"]
        
        MLPFC["MLP.c_fc<br/>Uniform(-s, s) [222]"]
        MLPProj["MLP.c_proj<br/>Zeros [223]"]
        
        ResidLambda["GPT.resid_lambdas<br/>Fill(1.0) [226]"]
        X0Lambda["GPT.x0_lambdas<br/>Fill(0.1) [227]"]
        
        VE["GPT.value_embeds<br/>Uniform(-s, s) [231]"]
        VEGate["CausalSelfAttention.ve_gate<br/>Zeros [236]"]
    end
```

### Embeddings and Output Head

**Token Embedding (`wte`)** [nanochat/gpt.py:211]():
```python
torch.nn.init.normal_(self.transformer.wte.weight, mean=0.0, std=1.0)
```
- **Standard deviation: 1.0** - Standard practice for embeddings.
- **Distribution: Normal** - Gaussian initialization.

**Language Model Head (`lm_head`)** [nanochat/gpt.py:212]():
```python
torch.nn.init.normal_(self.lm_head.weight, mean=0.0, std=0.001)
```
- **Standard deviation: 0.001** - Very small to prevent large initial logits.
- **Purpose**: Untied embedding output layer that projects residual stream to vocabulary logits.

**Sources:** [nanochat/gpt.py:210-212]()

### Transformer Block Parameters

All transformer block weights use a **uniform distribution** with carefully chosen bounds [nanochat/gpt.py:214-223]().

**Standard Deviation Calculation** [nanochat/gpt.py:216]():
```python
n_embd = self.config.n_embd
s = 3**0.5 * n_embd**-0.5  # sqrt(3) multiplier for Uniform to match Normal std
```

The multiplier `√3` ensures the uniform distribution `U(-s, s)` has the same standard deviation as `Normal(0, std)`.

**Attention Weights:**
- `c_q`, `c_k`, `c_v`: Uniform `U(-s, s)` [nanochat/gpt.py:218-220]().
- `c_proj`: Zero-initialized [nanochat/gpt.py:221]().

**MLP Weights:**
- `c_fc`: Uniform `U(-s, s)` [nanochat/gpt.py:222]().
- `c_proj`: Zero-initialized [nanochat/gpt.py:223]().

**Why Uniform Instead of Normal?**
The comment at [nanochat/gpt.py:218]() explains: *"weights use Uniform to avoid outliers"*. Uniform distributions have bounded support, preventing extreme initializations that can destabilize early training.

**Why Zero Projections?**
Zero-initializing `c_proj` weights [nanochat/gpt.py:221, 223]() makes each transformer block behave as the identity function at initialization. This follows the residual network principle: start with skip connections, then gradually learn transformations.

**Sources:** [nanochat/gpt.py:214-223]()

### Per-Layer Learnable Scalars

The model includes per-layer scalar parameters that modulate the residual stream [nanochat/gpt.py:225-227]().

**Residual Lambdas** (`resid_lambdas`):
- **Shape**: `(n_layer,)` [nanochat/gpt.py:184]().
- **Initial value**: 1.0 (neutral, preserves standard residual behavior) [nanochat/gpt.py:226]().

**x0 Lambdas** (`x0_lambdas`):
- **Shape**: `(n_layer,)` [nanochat/gpt.py:185]().
- **Initial value**: 0.1 (small contribution) [nanochat/gpt.py:227]().

These scalars are used in the forward pass to blend the initial embedding `x0` and scale the residual stream [nanochat/gpt.py:413]().

**Sources:** [nanochat/gpt.py:225-227](), [nanochat/gpt.py:413]()

### Value Embeddings and Gates

**Value Embeddings** [nanochat/gpt.py:229-231]():
- **Distribution**: Uniform with same `std = 1/√n_embd` as attention weights.
- **Alternating pattern**: Only layers where `has_ve(layer_idx, n_layer)` [nanochat/gpt.py:53-55]() returns `True`.

**Gate Weights** [nanochat/gpt.py:234-236]():
- **Zero initialization**: Gates start at `sigmoid(0) = 0.5`, scaled by 3 → 1.5 [nanochat/gpt.py:96]().
- **Purpose**: Input-dependent gating for ResFormer-style value residuals [nanochat/gpt.py:93-97]().

**Sources:** [nanochat/gpt.py:229-236](), [nanochat/gpt.py:53-55](), [nanochat/gpt.py:93-97]()

---

## COMPUTE_DTYPE and Precision Management

After initialization, the model selectively casts embeddings to the compute dtype for memory efficiency [nanochat/gpt.py:243-249]().

```mermaid
graph TB
    subgraph "Precision Casting Strategy"
        Init["init_weights()<br/>All params in fp32"]
        Check{"COMPUTE_DTYPE<br/>!= fp16?"}
        Cast["Cast embeddings:<br/>wte → COMPUTE_DTYPE<br/>value_embeds → COMPUTE_DTYPE [244-246]"]
        Skip["Keep fp32:<br/>fp16 requires GradScaler<br/>for unscaling gradients"]
        
        Init --> Check
        Check -->|Yes<br/>(bf16 or fp32)| Cast
        Check -->|No<br/>(fp16)| Skip
        
        Forward["Forward Pass"]
        CustomLinear["Custom Linear.forward() [49-50]:<br/>Casts weights to input dtype"]
        
        Cast --> Forward
        Skip --> Forward
        Forward --> CustomLinear
    end
```

**COMPUTE_DTYPE Detection** [nanochat/common.py:17-31]():
The `COMPUTE_DTYPE` global is auto-detected at import time based on hardware capabilities (bfloat16 for Ampere+, float32 otherwise).

**Selective Casting Logic** [nanochat/gpt.py:243-249]():
If not using `float16` (which requires a `GradScaler`), embeddings are cast to `COMPUTE_DTYPE` immediately to save memory.

**Custom Linear Layer** [nanochat/gpt.py:45-50]():
The `Linear` class overrides `forward` to cast its weights to the activation dtype on-the-fly. This ensures matmuls run in reduced precision while the master weights remain in fp32 for the optimizer.

**Sources:** [nanochat/gpt.py:243-249](), [nanochat/gpt.py:45-50](), [nanochat/common.py:17-31]()

---

## Rotary Embeddings Initialization

Rotary embeddings (RoPE) are precomputed once in `init_weights()` and cached as buffers.

**Precomputation** [nanochat/gpt.py:238-241]():
The model calculates `cos` and `sin` tables for a length defined by `self.rotary_seq_len`.

**Cache Size** [nanochat/gpt.py:188]():
```python
self.rotary_seq_len = config.sequence_len * 10  # 10X over-compute for inference
```

**Computation Details** [nanochat/gpt.py:251-266]():
The `_precompute_rotary_embeddings` method generates the frequency tables using an inverse frequency scale based on the `head_dim`.

**Usage in Forward Pass** [nanochat/gpt.py:399-405]():
The cache is sliced to the current sequence length `T`, with offset `T0` for KV cache continuation during inference.

**Sources:** [nanochat/gpt.py:238-241](), [nanochat/gpt.py:251-266](), [nanochat/gpt.py:399-405]()

---

## Initialization Summary Table

| Parameter Group | Method | Distribution | Std/Value | Lines |
|----------------|--------|--------------|-----------|-------|
| `wte` | `torch.nn.init.normal_` | Normal | 1.0 | [nanochat/gpt.py:211]() |
| `lm_head` | `torch.nn.init.normal_` | Normal | 0.001 | [nanochat/gpt.py:212]() |
| `attn.c_q/c_k/c_v` | `torch.nn.init.uniform_` | Uniform | `√3/√n_embd` | [nanochat/gpt.py:218-220]() |
| `attn.c_proj` | `torch.nn.init.zeros_` | Zeros | 0 | [nanochat/gpt.py:221]() |
| `mlp.c_fc` | `torch.nn.init.uniform_` | Uniform | `√3/√n_embd` | [nanochat/gpt.py:222]() |
| `mlp.c_proj` | `torch.nn.init.zeros_` | Zeros | 0 | [nanochat/gpt.py:223]() |
| `resid_lambdas` | `.fill_()` | Constant | 1.0 | [nanochat/gpt.py:226]() |
| `x0_lambdas` | `.fill_()` | Constant | 0.1 | [nanochat/gpt.py:227]() |
| `value_embeds` | `torch.nn.init.uniform_` | Uniform | `√3/√n_embd` | [nanochat/gpt.py:230-231]() |
| `ve_gate` | `torch.nn.init.zeros_` | Zeros | 0 | [nanochat/gpt.py:236]() |

**Sources:** [nanochat/gpt.py:194-250]()

---

# Page: Optimization System

# Optimization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/optim.py](nanochat/optim.py)

</details>



**Purpose**: This document covers the hybrid optimization system in `nanochat`, which combines the **Muon** optimizer for matrix parameters with **AdamW** for embeddings and scalars. It details the core algorithms (Polar Express orthogonalization, NorMuon variance reduction, cautious weight decay), parameter grouping strategies, and the distributed implementation using ZeRO-2-style optimizer state sharding.

The system is implemented in `nanochat/optim.py`, providing both single-GPU (`MuonAdamW`) and distributed (`DistMuonAdamW`) versions [nanochat/optim.py:1-10]().

---

## Hybrid Optimizer Architecture

The optimization system splits parameters into groups based on their shape and role, applying different algorithms to each to maximize training efficiency.

### Optimizer Selection Logic

```mermaid
graph TB
    subgraph "GPT Model Structure"
    WTE["wte (Embedding) [nanochat/gpt.py:175]"]
    LM_HEAD["lm_head (Linear) [nanochat/gpt.py:202]"]
    BLOCKS["Transformer Blocks [nanochat/gpt.py:156]"]
    end

    WTE -->|"AdamW Group"| ADAMW["adamw_step_fused [nanochat/optim.py:24]"]
    LM_HEAD -->|"Muon Group"| MUON["muon_step_fused [nanochat/optim.py:112]"]
    BLOCKS -->|"Linear Weights"| MUON
    BLOCKS -->|"Scalars/Norms"| ADAMW
    
    subgraph "Muon Pipeline [nanochat/optim.py:112-155]"
    MUON --> MOMENTUM_M["Nesterov Momentum"]
    MOMENTUM_M --> EQUIL["MuonEq Row Equilibration"]
    EQUIL --> POLAR["Polar Express Orthogonalization"]
    POLAR --> NORMUON["NorMuon Variance Reduction"]
    NORMUON --> CAUTIOUS["Cautious Update/WD"]
    end
    
    subgraph "AdamW Pipeline [nanochat/optim.py:24-64]"
    ADAMW --> WD_DECOUPLE["Decoupled Weight Decay"]
    WD_DECOUPLE --> MOMENTUM_A["Momentum lerp_"]
    MOMENTUM_A --> ADAPTIVE["Second Moment lerp_"]
    ADAPTIVE --> BIAS_CORR["Bias Correction & Update"]
    end
```

**Sources**: [nanochat/optim.py:1-10](), [nanochat/optim.py:24-64](), [nanochat/optim.py:112-155](), [nanochat/gpt.py:175-202]()

### Parameter Groups

The grouping is typically performed by examining `param.ndim` and the parameter name. Matrix parameters (2D) are optimized via Muon, while embeddings and 1D/0D parameters use AdamW.

| Parameter Type | Group | Implementation Details |
|---|---|---|
| **Linear Weights** | Muon | `c_q`, `c_k`, `c_v`, `c_proj`, `c_fc`, `lm_head`. Uses orthogonalization. |
| **Embeddings** | AdamW | `wte`, `value_embeds`. Typically high learning rate. |
| **Scalars/Biases** | AdamW | `ve_gate`, `resid_scale`, `norm` scales. No weight decay usually. |

For details, see [Parameter Groups and Learning Rate Scaling](#5.2).

**Sources**: [nanochat/optim.py:158-183](), [nanochat/gpt.py:77-82](), [nanochat/gpt.py:134-135](), [scripts/base_train.py:145-163]()

---

## Core Optimization Algorithms

### 1. Muon: Orthogonalized SGD
Muon replaces standard updates with the nearest orthogonal matrix. This prevents feature collapse and ensures that updates across different dimensions remain uncorrelated.

*   **Nesterov Momentum**: Applied before orthogonalization to maintain directional consistency [nanochat/optim.py:130-133]().
*   **MuonEq Row Equilibration**: Rescales each row to the mean row norm to improve the conditioning of the spectrum entering orthogonalization [nanochat/optim.py:138-141]().
*   **Polar Express**: An iterative method (5 iterations) using precomputed `polar_express_coeffs` to compute the orthogonal update [nanochat/optim.py:102-108](), [nanochat/optim.py:143-147]().
*   **NorMuon**: A variance reduction technique that normalizes update scales per-neuron (row or column) based on historical variance [nanochat/optim.py:84-87](), [nanochat/optim.py:149-152]().
*   **Cautious Update**: Only applies the update if the update and the gradient have the same sign (cautious optimizer logic) [nanochat/optim.py:154-155]().

### 2. AdamW: Fused Adaptive Optimizer
For non-matrix parameters, a standard AdamW implementation is used. It features:
*   **Fused Kernel**: The entire update (weight decay, momentum, bias correction) is wrapped in a `@torch.compile` block (`adamw_step_fused`) to eliminate Python overhead [nanochat/optim.py:23-64]().
*   **0-D CPU Tensors**: Hyperparameters (LR, betas, eps) are passed as 0-D tensors to avoid frequent `torch.compile` recompilations when values change during scheduling [nanochat/optim.py:29-34]().

For details, see [MuonAdamW Hybrid Optimizer](#5.1).

**Sources**: [nanochat/optim.py:24-155]()

---

## Distributed Optimizer (DistMuonAdamW)

The `DistMuonAdamW` class implements a memory-efficient distributed optimizer that shards optimizer states across available GPUs (ZeRO-2 style).

### Communication and Sharding Flow

```mermaid
graph TD
    subgraph "Distributed Pipeline [nanochat/optim.py:321-557]"
    GRAD["Full Gradients"] -- "dist.reduce_scatter" --> GS["Gradient Shards"]
    GS -- "muon_step_fused / adamw_step_fused" --> PS["Updated Param Shards"]
    PS -- "dist.all_gather" --> P_FULL["Full Parameters"]
    end

    subgraph "Code Entities"
    GS_ENTITY["self.sharded_grads [nanochat/optim.py:473]"]
    PS_ENTITY["self.sharded_params [nanochat/optim.py:473]"]
    MOM_BUFFER["self.momentum_buffers [nanochat/optim.py:476]"]
    end

    GS --- GS_ENTITY
    PS --- PS_ENTITY
    PS --- MOM_BUFFER
```

**Key Features**:
*   **Async Overlap**: Uses a three-phase execution (Launch Reduces → Wait/Compute/Launch Gathers → Wait Gathers) to overlap communication with computation [nanochat/optim.py:531-557]().
*   **Small Param Optimization**: Parameters with fewer than 1024 elements (like scalars) use `dist.all_reduce` and replicated states to avoid the overhead of sharding [nanochat/optim.py:393-409]().
*   **Buffer Reuse**: In Muon groups, gradients and parameters are stacked into contiguous buffers to perform collective communications efficiently [nanochat/optim.py:473-489]().

For details, see [Distributed Optimizer (DistMuonAdamW)](#5.3).

**Sources**: [nanochat/optim.py:321-557]()

---

## Learning Rate and Schedules

The optimization system employs a 3-phase schedule and heterogeneous learning rates based on the parameter group.

### LR Scaling and Schedules
*   **3-Phase Schedule**: Training follows a linear warmup, a constant LR phase, and a linear warmdown (decay) to a fraction of the peak LR [scripts/base_train.py:165-175]().
*   **Matrix LR**: The base learning rate for Muon, controlled by `--matrix-lr` [scripts/base_train.py:68]().
*   **Embedding/Scalar Scaling**: Embeddings and scalars often use a different LR scale, defined by `dmodel_lr_scale` or specific CLI flags [scripts/base_train.py:65-69]().
*   **Muon Momentum Ramping**: Muon momentum (`muon_beta1`) is often ramped during training to stabilize the early stages of orthogonalization [scripts/base_train.py:177-181]().

For details, see [Learning Rate and Weight Decay Schedules](#5.4).

**Sources**: [scripts/base_train.py:65-181](), [nanochat/optim.py:117-122]()

---

## Child Pages

- [MuonAdamW Hybrid Optimizer](#5.1) — Deep dive into the mathematical components (Polar Express, NorMuon, Cautious WD).
- [Parameter Groups and Learning Rate Scaling](#5.2) — Rationale and implementation of heterogeneous optimization.
- [Distributed Optimizer (DistMuonAdamW)](#5.3) — Implementation details of ZeRO-2 sharding and async communication.
- [Learning Rate and Weight Decay Schedules](#5.4) — Documentation of the 3-phase training schedule and momentum ramping.

---

# Page: MuonAdamW Hybrid Optimizer

# MuonAdamW Hybrid Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/gpt.py](nanochat/gpt.py)
- [nanochat/optim.py](nanochat/optim.py)

</details>



## Purpose and Scope

This page documents the `MuonAdamW` optimizer, nanochat's hybrid optimization strategy that applies different algorithms to different parameter types. The optimizer uses preconditioned momentum with orthogonalization for weight matrices and standard AdamW for embeddings and scalar parameters. This page focuses on the core architectural design, the fused kernel implementations, and the key algorithmic components.

**Sources:** [nanochat/optim.py:1-10](), [nanochat/gpt.py:356-394](), [dev/LOG.md:951-1007]()

## Hybrid Optimizer Design

The `MuonAdamW` optimizer implements a two-path strategy based on parameter geometry. The classification happens in `GPT.configure_optimizers()` which separates all parameters into distinct groups before passing them to the optimizer factory.

| Parameter Type | Algorithm | Rationale |
|---------------|-----------|-----------|
| **Weight matrices** (Attention, MLP) | Muon with Polar Express | Matrices benefit from preconditioned momentum that respects the manifold structure. |
| **Embeddings** (token, value) | AdamW | Large embedding tables lack geometric structure; standard adaptive methods work well. |
| **Scalars** (lambdas) | AdamW | Few parameters, simple optimization is sufficient. |
| **lm_head** | AdamW | Classification layer behaves differently from internal weights. |

```mermaid
graph TB
    subgraph "Parameter Classification [GPT.configure_optimizers]"
        AllParams["All Model Parameters"]
        
        AllParams --> MatrixCheck{"Is 2D weight<br/>matrix?"}
        MatrixCheck -->|Yes| Matrices["Weight Matrices<br/>(c_q, c_k, c_v, c_proj,<br/>c_fc, c_proj MLP)"]
        MatrixCheck -->|No| NonMatrix["Non-Matrix Parameters"]
        
        NonMatrix --> EmbedCheck{"Is embedding<br/>table?"}
        EmbedCheck -->|Yes| Embeddings["Embeddings<br/>(wte, value_embeds)"]
        EmbedCheck -->|No| ScalarCheck{"Is scalar?"}
        ScalarCheck -->|Yes| Scalars["Scalars<br/>(resid_lambdas,<br/>x0_lambdas)"]
        ScalarCheck -->|No| Unembedding["Unembedding<br/>(lm_head)"]
    end
    
    subgraph "Optimizer Implementation [nanochat/optim.py]"
        Matrices --> MuonPath["muon_step_fused"]
        Embeddings --> AdamWPath["adamw_step_fused"]
        Scalars --> AdamWPath
        Unembedding --> AdamWPath
    end
    
    subgraph "Muon Internal Flow"
        MuonPath --> Mom["Nesterov Momentum"]
        Mom --> Eq["MuonEq Row Equilibration"]
        Eq --> PE["Polar Express Orthogonalization"]
        PE --> NV["NorMuon Variance Reduction"]
        NV --> CWD["Cautious Weight Decay + Update"]
    end
```

**Diagram: MuonAdamW Parameter Classification and Code Entry Points**

**Sources:** [nanochat/optim.py:152-160](), [nanochat/gpt.py:356-394](), [dev/LOG.md:951-1007]()

## Muon Path: Matrix Parameters

The Muon path applies to all 2D weight matrices. It uses a single fused kernel, `muon_step_fused`, which is decorated with `@torch.compile` to eliminate Python overhead between operations [nanochat/optim.py:111-112]().

### Nesterov Momentum
Muon uses Nesterov momentum where the gradient `g` is updated using a look-ahead step:
- `momentum_buffer.lerp_(stacked_grads, 1 - momentum)` [nanochat/optim.py:132]()
- `g = stacked_grads.lerp_(momentum_buffer, momentum)` [nanochat/optim.py:133]()

### MuonEq Row Equilibration
Before orthogonalization, the optimizer performs **MuonEq row equilibration**. This rescales each row to the mean row norm so the spectrum entering orthogonalization is better conditioned [nanochat/optim.py:89-90]().
- `target = X.float().norm(dim=(-2, -1), keepdim=True) / (X.size(-2) ** 0.5)` [nanochat/optim.py:139]()
- `row_norm = X.float().norm(dim=-1, keepdim=True).clamp_min(1e-6)` [nanochat/optim.py:140]()
- `X = X * (target / row_norm).to(X.dtype)` [nanochat/optim.py:141]()

### Polar Express Orthogonalization
**Polar Express** is the core preconditioning mechanism that projects gradient updates onto the orthogonal group. It replaces the Newton-Schulz iteration used in earlier versions [nanochat/optim.py:79-82](). The algorithm computes the orthogonal polar factor through iterative sign matrix computation using five pre-computed coefficient tuples `polar_express_coeffs` [nanochat/optim.py:102-108]().

The implementation handles both "Tall" and "Wide" matrices by checking the dimension size:
- **Tall Matrix:** `X.mT @ X` [nanochat/optim.py:154-158]()
- **Wide Matrix:** `X @ X.mT` [nanochat/optim.py:159-163]()

### NorMuon Variance Reduction
**NorMuon** adds per-neuron/column adaptive learning rate scaling. It maintains a `second_momentum_buffer` tracking the squared gradients along the reduction dimension `red_dim` [nanochat/optim.py:84-86]().
- It updates the buffer with `beta2_t` using `lerp_` [nanochat/optim.py:172]().
- It computes a `final_scale` to normalize update scales after orthogonalization [nanochat/optim.py:173-176]().

### Cautious Weight Decay
**Cautious weight decay** modifies standard L2 regularization to only decay weights when the gradient and weight have the same sign:
- `mask = (g * stacked_params) >= 0` [nanochat/optim.py:182]()
- The update then applies: `stacked_params.sub_(lr * g + lr * wd * stacked_params * mask)` [nanochat/optim.py:183]().

**Sources:** [nanochat/optim.py:111-184](), [dev/LOG.md:957-983]()

## AdamW Path: Embeddings and Scalars

The AdamW path handles parameters without geometric structure using `adamw_step_fused`. This kernel implements the standard AdamW algorithm with a decoupled weight decay applied before the momentum update [nanochat/optim.py:19-21]().

| Step | Operation | Code Reference |
|------|-----------|----------------|
| 1 | Weight Decay | `p32.mul_(1 - lr_t * wd_t)` [nanochat/optim.py:49]() |
| 2 | Momentum Update | `exp_avg32.lerp_(grad32, 1 - beta1_t)` [nanochat/optim.py:51]() |
| 3 | Variance Update | `exp_avg_sq32.lerp_(grad32.square(), 1 - beta2_t)` [nanochat/optim.py:52]() |
| 4 | Bias Correction | `bias1 = 1 - beta1_t ** step_t` [nanochat/optim.py:54-55]() |
| 5 | Param Update | `p32.add_(exp_avg32 / denom, alpha=-step_size)` [nanochat/optim.py:59]() |

**Sources:** [nanochat/optim.py:24-64]()

## Implementation Classes

### MuonAdamW (Single GPU)
The `MuonAdamW` class manages the state for both AdamW and Muon parameters.
- It initializes state buffers (momentum, exp_avg, etc.) for each parameter [nanochat/optim.py:215-245]().
- The `step()` function iterates through `param_groups`. If a group has `muon=True`, it calls `muon_step_fused`; otherwise, it calls `adamw_step_fused` [nanochat/optim.py:263-297]().

### DistMuonAdamW (Distributed)
The `DistMuonAdamW` class is optimized for Multi-GPU training using `torch.distributed`.
- **Large Parameters (Muon):** It uses `dist.reduce_scatter` to sum gradients across ranks into a shard, performs the update on the shard, and then `dist.all_gather` to synchronize the updated parameters [nanochat/optim.py:473-485]().
- **Small Parameters (AdamW):** It uses `dist.all_reduce` to synchronize gradients across all ranks before performing the local update [nanochat/optim.py:458-466]().

```mermaid
graph LR
    subgraph "DistMuonAdamW.step() [nanochat/optim.py]"
        Start["Step Start"] --> GroupLoop["Loop param_groups"]
        GroupLoop --> TypeCheck{"group['muon']?"}
        
        TypeCheck -->|No| AdamW["AdamW Path<br/>(Small Params)"]
        AdamW --> AllReduce["dist.all_reduce(grad)"]
        AllReduce --> AdamWStep["adamw_step_fused"]
        
        TypeCheck -->|Yes| Muon["Muon Path<br/>(Large Matrices)"]
        Muon --> RedScat["dist.reduce_scatter(shard, grad)"]
        RedScat --> MuonStep["muon_step_fused (on shard)"]
        MuonStep --> AllGath["dist.all_gather(param, shard)"]
    end
```

**Diagram: Distributed Step Logic in DistMuonAdamW**

**Sources:** [nanochat/optim.py:187-299](), [nanochat/optim.py:302-498]()

## Evolution and Design History

The MuonAdamW optimizer is the result of extensive experimentation documented in `dev/LOG.md`:

*   **Polar Express Adoption:** Replaced Newton-Schulz iteration with the Polar Express Sign Method to improve convergence properties [dev/LOG.md:957-961]().
*   **NorMuon Integration:** Added per-neuron/column adaptive learning rate to normalize update scales after orthogonalization [dev/LOG.md:963-968]().
*   **Cautious Weight Decay:** Implemented selective decay that only applies when update and weight have the same sign, improving stability [dev/LOG.md:970-983]().
*   **MuonEq & Muon+:** Integrated row equilibration and Frobenius norm snapping to correct for under-convergence [nanochat/optim.py:88-92]().
*   **Weight Decay Scaling Law:** Found that weight decay should scale as **WD ∝ 1/width²** for optimal transfer across scales [dev/LOG.md:320-338]().

**Sources:** [dev/LOG.md:951-1007](), [dev/LOG.md:320-338](), [nanochat/optim.py:88-92]()

---

# Page: Parameter Groups and Learning Rate Scaling

# Parameter Groups and Learning Rate Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/optim.py](nanochat/optim.py)
- [scripts/base_train.py](scripts/base_train.py)

</details>



This page documents how nanochat divides model parameters into groups and applies differentiated learning rates to each group. The hybrid optimizer strategy uses AdamW for embeddings and scalars, and Muon for matrix parameters, with each group receiving carefully tuned learning rate scaling factors.

For information about the optimizer algorithms themselves (Muon vs AdamW), see [5.1 MuonAdamW Hybrid Optimizer](). For learning rate schedules over time, see [5.4 Learning Rate and Weight Decay Schedules]().

## Parameter Grouping Strategy

The model parameters are separated into six distinct groups based on their role and shape characteristics. This logic is implemented in `GPT.setup_optimizer` [nanochat/gpt.py:348-386]().

| Parameter Group | Description | Optimizer | Base LR | Notes |
|----------------|-------------|-----------|---------|-------|
| `lm_head_params` | Output projection to vocabulary | AdamW | 0.008 | Untied from input embedding [nanochat/gpt.py:175-177](), [scripts/base_train.py:63]() |
| `embedding_params` | Token embedding (`wte`) | AdamW | 0.3 | High LR for rapid adaptation [nanochat/gpt.py:365](), [scripts/base_train.py:62]() |
| `value_embeds_params` | Value embeddings (ResFormer) | AdamW | 0.3 | Same as token embeddings [nanochat/gpt.py:367]() |
| `resid_lambdas` | Per-layer residual scalars | AdamW | 0.005 | Multiplicative: needs low LR [nanochat/gpt.py:371]() |
| `x0_lambdas` | Per-layer x0 skip scalars | AdamW | 0.5 | Additive: can tolerate higher LR [nanochat/gpt.py:372]() |
| `matrix_params` | All transformer weights | Muon | 0.02 | Grouped by shape for efficiency [nanochat/gpt.py:375-380](), [scripts/base_train.py:65]() |

Matrix parameters are further subdivided by shape to enable efficient stacking in the optimizer.

**Diagram: Parameter Groups and Optimizer Assignment**

```mermaid
graph TB
    subgraph "GPT_Model_Parameters"
        WTE["wte: (vocab_size, n_embd)"]
        LMHEAD["lm_head: (vocab_size, n_embd)"]
        VE["value_embeds: (vocab_size, kv_dim)"]
        RESID["resid_lambdas: (n_layer,)"]
        X0["x0_lambdas: (n_layer,)"]
        
        subgraph "Transformer_Matrix_Params"
            CQ["c_q: (n_embd, n_head*head_dim)"]
            CK["c_k: (n_embd, n_kv_head*head_dim)"]
            CV["c_v: (n_embd, n_kv_head*head_dim)"]
            CPROJ_A["c_proj (attn): (n_embd, n_embd)"]
            CFC["c_fc: (n_embd, 4*n_embd)"]
            CPROJ_M["c_proj (mlp): (4*n_embd, n_embd)"]
        end
    end
    
    subgraph "MuonAdamW_Groups"
        ADAMW1["AdamW Group 1<br/>lr=0.008*scale<br/>lm_head_params"]
        ADAMW2["AdamW Group 2<br/>lr=0.3*scale<br/>embedding_params"]
        ADAMW3["AdamW Group 3<br/>lr=0.3*scale<br/>value_embeds_params"]
        ADAMW4["AdamW Group 4<br/>lr=0.005<br/>resid_params"]
        ADAMW5["AdamW Group 5<br/>lr=0.5, beta1=0.96<br/>x0_params"]
        
        subgraph "Muon_Groups_by_Shape"
            MUON1["Muon Group<br/>shape=(768,768)<br/>lr=0.02*shape_scale"]
            MUON2["Muon Group<br/>shape=(768,3072)<br/>lr=0.02*shape_scale"]
            MUON3["Muon Group<br/>shape=(3072,768)<br/>lr=0.02*shape_scale"]
        end
    end
    
    LMHEAD --> ADAMW1
    WTE --> ADAMW2
    VE --> ADAMW3
    RESID --> ADAMW4
    X0 --> ADAMW5
    
    CQ --> MUON1
    CK --> MUON1
    CV --> MUON1
    CPROJ_A --> MUON1
    
    CFC --> MUON2
    CPROJ_M --> MUON3
```
Sources: [nanochat/gpt.py:348-386](), [nanochat/gpt.py:65-80](), [nanochat/gpt.py:129-133](), [scripts/base_train.py:62-66]()

## Model Dimension Scaling

All AdamW groups (embeddings, lm_head, scalars) apply a learning rate scaling factor inversely proportional to the square root of the model dimension:

```python
dmodel_lr_scale = (model_dim / 768) ** -0.5
```

This scaling ensures that as models grow wider, the effective learning rate decreases proportionally. The reference point is 768 dimensions (the d12 model width) [nanochat/gpt.py:361-363]().

| Model | Width (`n_embd`) | Scale Factor | Effect |
|-------|------------------|--------------|--------|
| d8 | 512 | 1.22 | +22% LR |
| d12 | 768 | 1.00 | baseline |
| d16 | 1024 | 0.86 | -14% LR |
| d20 | 1280 | 0.77 | -23% LR |

The scaling is applied in `GPT.setup_optimizer` [nanochat/gpt.py:361-363](). Matrix parameters (Muon groups) do **not** use this scaling; they utilize a shape-based scaling mechanism instead.

Sources: [nanochat/gpt.py:361-363]()

## Shape-Based Learning Rate for Matrix Parameters

Matrix parameters in Muon groups receive an additional learning rate multiplier based on their shape. The multiplier boosts the learning rate for "tall" matrices (more rows than columns):

```python
lr_multiplier = max(1.0, rows / cols) ** 0.5
```

**Rationale**: Tall matrices like `c_fc` (e.g., 768 → 3072) project from a smaller space to a larger space. The square root of the aspect ratio provides a geometric mean scaling that balances update magnitudes across different projection directions [nanochat/optim.py:263]().

**Examples for d12 model (768-dim)**:

| Layer | Shape | Aspect Ratio | LR Multiplier | Effective LR |
|-------|-------|--------------|---------------|--------------|
| `c_q`, `c_k`, `c_v` | (768, 768) | 1.0 | 1.0 | 0.02 |
| `c_proj` (attn) | (768, 768) | 1.0 | 1.0 | 0.02 |
| `c_fc` | (768, 3072) | 4.0 | 2.0 | 0.04 |
| `c_proj` (mlp) | (3072, 768) | 0.25 | 1.0 | 0.02 |

The tall matrix `c_fc` gets 2× higher learning rate, while the wide matrix `c_proj` (mlp) gets no boost (clamped to 1.0). This scaling is applied inside the `MuonAdamW` and `DistMuonAdamW` optimizers during the step update [nanochat/optim.py:263](), [nanochat/optim.py:488]().

Sources: [nanochat/optim.py:263](), [nanochat/optim.py:488]()

## Complete Parameter Group Setup

The `setup_optimizer` method in [nanochat/gpt.py:348-386]() assembles all parameter groups with their learning rates and optimizer assignments:

**Diagram: setup_optimizer Data Flow**

```mermaid
graph TB
    START["GPT.setup_optimizer()<br/>(gpt.py:348)"]
    
    SEPARATE["Separate parameters into groups:<br/>lm_head, embedding, value_embeds,<br/>resid_lambdas, x0_lambdas, matrix_params<br/>(gpt.py:353-359)"]
    
    SCALE["Compute dmodel_lr_scale<br/>= (n_embd/768)^-0.5<br/>(gpt.py:362)"]
    
    START --> SEPARATE
    SEPARATE --> SCALE
    
    subgraph "Parameter_Group_List_Construction"
        PG1["Group: lm_head_params<br/>lr = unembedding_lr * scale"]
        PG2["Group: embedding_params<br/>lr = embedding_lr * scale"]
        PG3["Group: value_embeds_params<br/>lr = embedding_lr * scale"]
        PG4["Group: resid_lambdas<br/>lr = 0.005"]
        PG5["Group: x0_lambdas<br/>lr = scalar_lr, beta1 = 0.96"]
        
        MUON_LOOP["Iterate unique shapes<br/>in matrix_params"]
        PG_MUON["Group: [params_of_shape]<br/>lr = matrix_lr"]
    end
    
    SCALE --> PG1
    SCALE --> PG2
    SCALE --> PG3
    SCALE --> PG4
    SCALE --> PG5
    SCALE --> MUON_LOOP
    MUON_LOOP --> PG_MUON
    
    FACTORY["Optimizer Class Selection:<br/>DistMuonAdamW if DDP else MuonAdamW<br/>(gpt.py:382)"]
    
    PG1 --> FACTORY
    PG2 --> FACTORY
    PG3 --> FACTORY
    PG4 --> FACTORY
    PG5 --> FACTORY
    PG_MUON --> FACTORY
    
    OPT["optimizer = Optimizer(param_groups)<br/>(gpt.py:383)"]
    
    FACTORY --> OPT
```
Sources: [nanochat/gpt.py:348-386](), [scripts/base_train.py:62-66]()

## Special Cases and Design Decisions

### Why Different LRs for Scalars?

The two scalar parameter groups have very different learning rates:

- **`resid_lambdas` (0.005)**: These are multiplicative scalars that scale the residual stream [nanochat/gpt.py:228-229](). Small changes compound through layers, so a low learning rate prevents instability [nanochat/gpt.py:371]().
- **`x0_lambdas` (0.5)**: These are additive scalars that blend in the initial embedding [nanochat/gpt.py:230](). Adding a fraction of `x0` is more forgiving, allowing a higher learning rate. Additionally, they use `beta1=0.96` (higher than the default 0.8) for smoother momentum [nanochat/gpt.py:372]().

### Why Group Muon Params by Shape?

Muon's optimization algorithm operates on stacked tensors for efficiency [nanochat/optim.py:112-123](). All parameters in a Muon group must have identical shapes so they can be stacked into a single 3D tensor [nanochat/gpt.py:375-380](). This enables the optimizer to process all parameters of a given shape in a single batched kernel call, significantly improving throughput on modern GPUs.

Sources: [nanochat/gpt.py:371-372](), [nanochat/gpt.py:375-380](), [nanochat/optim.py:112-123]()

---

# Page: Distributed Optimizer (DistMuonAdamW)

# Distributed Optimizer (DistMuonAdamW)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/optim.py](nanochat/optim.py)

</details>



The `DistMuonAdamW` optimizer implements a distributed version of the hybrid MuonAdamW optimizer for data-parallel training across multiple GPUs. It employs a two-tier communication strategy: large parameters (weight matrices) use `reduce_scatter`/`all_gather` for memory-efficient gradient aggregation and parameter synchronization, while small parameters (scalars, small embeddings) use `all_reduce` to avoid the `world_size` divisibility requirement.

For details on the hybrid MuonAdamW optimizer structure and parameter grouping, see [5.1]() and [5.2](). For learning rate schedules, see [5.4]().

---

## Overview: Two-Tier Communication Strategy

The distributed optimizer handles two distinct classes of parameters with different communication patterns to balance memory efficiency and implementation simplicity. The classification is typically handled during the optimizer initialization in the training scripts.

| Parameter Type | Examples | Communication Pattern | Rationale |
|----------------|----------|----------------------|-----------|
| **Large params** | Attention/MLP weight matrices, `lm_head` | `reduce_scatter` + `all_gather` | Memory-efficient sharding; each rank stores 1/world_size of optimizer state |
| **Small params** | `resid_lambdas`, `x0_lambdas`, small embeddings | `all_reduce` | Shape not divisible by world_size; full replica on each rank |

The implementation classifies parameters based on element count: parameters with `numel() < 1024` are typically handled via `all_reduce` to avoid crashes from indivisible tensor shapes during sharding.

**Sources:** [nanochat/optim.py:2-10](), [nanochat/common.py:82-87]()

---

## Large Parameter Communication: reduce_scatter + all_gather

### Communication Pattern

For weight matrices and other large parameters, the optimizer uses a two-phase communication strategy that shards the optimizer states (like momentum buffers) across the available GPUs.

Title: "Distributed Communication for Large Parameters"
```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant R1 as "Rank 1"
    participant R2 as "Rank 2"
    participant R3 as "Rank 3"
    
    Note over R0,R3: Phase 1: Gradient Aggregation (reduce_scatter)
    R0->>R0: "Local grad: [g0, g1, g2, g3]"
    R1->>R1: "Local grad: [g0, g1, g2, g3]"
    R2->>R2: "Local grad: [g0, g1, g2, g3]"
    R3->>R3: "Local grad: [g0, g1, g2, g3]"
    
    R0-->>R0: "dist.reduce_scatter"
    R1-->>R1: "dist.reduce_scatter"
    R2-->>R2: "dist.reduce_scatter"
    R3-->>R3: "dist.reduce_scatter"
    
    R0->>R0: "Receives: sum(g0)"
    R1->>R1: "Receives: sum(g1)"
    R2->>R2: "Receives: sum(g2)"
    R3->>R3: "Receives: sum(g3)"
    
    Note over R0,R3: Each rank updates its shard via muon_step_fused or adamw_step_fused
    R0->>R0: "Update param_shard[0]"
    R1->>R1: "Update param_shard[1]"
    R2->>R2: "Update param_shard[2]"
    R3->>R3: "Update param_shard[3]"
    
    Note over R0,R3: Phase 2: Parameter Synchronization (all_gather)
    R0-->>R0: "dist.all_gather"
    R1-->>R1: "dist.all_gather"
    R2-->>R2: "dist.all_gather"
    R3-->>R3: "dist.all_gather"
    
    R0->>R0: "Full param: [p0, p1, p2, p3]"
    R1->>R1: "Full param: [p0, p1, p2, p3]"
    R2->>R2: "Full param: [p0, p1, p2, p3]"
    R3->>R3: "Full param: [p0, p1, p2, p3]"
```

### Memory Efficiency

The `reduce_scatter`/`all_gather` pattern provides significant memory efficiency by sharding the optimizer state:

- **AdamW state:** `exp_avg` and `exp_avg_sq` are sharded across ranks [nanochat/optim.py:27-28]().
- **Muon state:** `momentum_buffer` and `second_momentum_buffer` are sharded [nanochat/optim.py:115-116]().

In a standard DDP setup, without this sharding, every rank would store a full copy of all momentum buffers. With `DistMuonAdamW`, each rank only stores `1/world_size` of the optimizer state for these large parameters.

**Sources:** [nanochat/optim.py:24-35](), [nanochat/optim.py:112-123]()

---

## Small Parameter Communication: all_reduce

### The Divisibility Problem

Parameters with small element counts (like per-layer scalars or small embeddings) often cannot be evenly divided across the `WORLD_SIZE`. For example, if training on a cluster where the number of GPUs doesn't divide the parameter count, sharding via `reduce_scatter` would fail due to shape mismatches.

### Solution: Full Replication with all_reduce

Small parameters bypass sharding and use `dist.all_reduce` to sum gradients across all ranks. Every rank then performs the full optimizer update locally.

Title: "Small Parameter Synchronization via all_reduce"
```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant R1 as "Rank 1"
    participant R7 as "Rank 7"
    
    Note over R0,R7: Each rank has local gradients
    R0->>R0: "grad: [0.1, -0.2, 0.05, ...]"
    R1->>R1: "grad: [0.08, -0.18, 0.06, ...]"
    R7->>R7: "grad: [0.09, -0.21, 0.04, ...]"
    
    Note over R0,R7: dist.all_reduce sums gradients
    R0-->>R0: "dist.all_reduce(SUM)"
    R1-->>R1: "dist.all_reduce(SUM)"
    R7-->>R7: "dist.all_reduce(SUM)"
    
    R0->>R0: "summed_grad: [sum0, sum1, sum2, ...]"
    R1->>R1: "summed_grad: [sum0, sum1, sum2, ...]"
    R7->>R7: "summed_grad: [sum0, sum1, sum2, ...]"
    
    Note over R0,R7: Each rank updates full parameter via adamw_step_fused
    R0->>R0: "param -= lr * summed_grad"
    R1->>R1: "param -= lr * summed_grad"
    R7->>R7: "param -= lr * summed_grad"
```

The memory overhead is negligible since these parameters constitute a tiny fraction of the total model size.

**Sources:** [nanochat/optim.py:24-35](), [nanochat/common.py:82-87]()

---

## Integration with DDP Training

### Gradient Synchronization Flow

The optimizer step occurs after gradient accumulation is complete. The training loop manages the micro-batching and then calls the optimizer step.

Title: "DistMuonAdamW Step Logic"
```mermaid
graph TB
    subgraph "Forward/Backward (per micro-batch)"
        FWD["Forward Pass"]
        LOSS["Loss Calculation<br/>loss.backward()"]
    end
    
    subgraph "Gradient Accumulation"
        ACCUM["Accumulate over<br/>grad_accum_steps"]
    end
    
    subgraph "Optimizer Step (DistMuonAdamW)"
        subgraph "Large Parameters"
            RS["dist.reduce_scatter<br/>Aggregate gradients"]
            UPDATE_L["Update local shard<br/>muon_step_fused / adamw_step_fused"]
            AG["dist.all_gather<br/>Broadcast parameters"]
        end
        
        subgraph "Small Parameters"
            AR["dist.all_reduce<br/>Sum gradients"]
            UPDATE_S["Update full parameter<br/>adamw_step_fused"]
        end
        
        ZERO["Zero Gradients<br/>set_to_none=True"]
    end
    
    FWD --> LOSS
    LOSS --> ACCUM
    ACCUM --> RS
    ACCUM --> AR
    
    RS --> UPDATE_L
    UPDATE_L --> AG
    
    AR --> UPDATE_S
    
    AG --> ZERO
    UPDATE_S --> ZERO
```

### Synchronization of Training State

When training in distributed mode, `nanochat` uses `dist.init_process_group` to retrieve the rank and world size to configure the optimizer correctly.

The `print0` utility is used throughout the training process to ensure that logging only occurs on the master rank (Rank 0), preventing interleaved log output from multiple processes [nanochat/common.py:117-120]().

**Sources:** [nanochat/common.py:117-120](), [nanochat/optim.py:4-10](), [nanochat/optim.py:24-35]()

---

## Code Flow: Fused Optimizer Kernels

Both `adamw_step_fused` and `muon_step_fused` are decorated with `@torch.compile` to eliminate Python overhead and enable kernel fusion.

### AdamW Fused Step
The `adamw_step_fused` function performs weight decay, momentum updates, bias correction, and parameter updates in a single compiled graph [nanochat/optim.py:24-63](). It handles parameters like `wte` and `value_embeds` which may be stored in `bf16` by performing internal math in `fp32` [nanochat/optim.py:41-47]().

### Muon Fused Step
The `muon_step_fused` function handles Nesterov momentum [nanochat/optim.py:130-133](), Polar Express orthogonalization [nanochat/optim.py:143-149](), NorMuon variance reduction [nanochat/optim.py:151-155](), and cautious weight decay updates [nanochat/optim.py:157-160]().

To avoid recompilation when hyperparameters change (e.g., during learning rate decay), values like `lr_t`, `momentum_t`, and `wd_t` are passed as 0-D CPU tensors [nanochat/optim.py:29-34](), [nanochat/optim.py:117-120]().

**Sources:** [nanochat/optim.py:24-63](), [nanochat/optim.py:112-160]()

---

## Summary: Key Design Decisions

1.  **Two-tier communication:** Large parameters use memory-efficient `reduce_scatter`/`all_gather` sharding; small parameters use simpler `all_reduce` to avoid divisibility issues.
2.  **Fused Kernels:** `muon_step_fused` and `adamw_step_fused` eliminate Python overhead and enable `torch.compile` optimizations across the entire update step [nanochat/optim.py:23](), [nanochat/optim.py:111]().
3.  **0-D CPU Tensors:** Hyperparameters are passed as tensors to avoid graph breaks or recompilations during LR schedules [nanochat/optim.py:29-34](), [nanochat/optim.py:117-120]().
4.  **Mixed Precision Awareness:** The Muon step specifically casts to `bfloat16` for speed when `COMPUTE_DTYPE` allows, ensuring high-performance orthogonalization [nanochat/optim.py:136]().
5.  **Muon Improvements:** The implementation includes modern Muon enhancements like `MuonEq` row equilibration [nanochat/optim.py:138-141]() and `Muon+` renormalization [nanochat/optim.py:91-92]().

**Sources:** [nanochat/optim.py:1-10](), [nanochat/optim.py:24-63](), [nanochat/optim.py:112-160]()

---

# Page: Learning Rate and Weight Decay Schedules

# Learning Rate and Weight Decay Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/base_train.py](scripts/base_train.py)
- [scripts/chat_sft.py](scripts/chat_sft.py)

</details>



## Purpose and Scope

This page documents the learning rate, momentum, and weight decay schedules used during training in `nanochat`. These schedules dynamically adjust optimizer hyperparameters throughout the training duration to improve convergence speed and final model quality. The system supports a 3-phase LR schedule (warmup, constant, warmdown), a ramped momentum schedule for the Muon optimizer, and a linear decay for weight decay in base pretraining.

For details on the MuonAdamW optimizer architecture itself, see [5.1](). For parameter grouping and base learning rate values, see [5.2]().

## Learning Rate Schedule Overview

Nanochat uses a **warmup-constant-warmdown** learning rate schedule. This schedule produces a **learning rate multiplier** (`lrm`) that scales the base learning rates of all parameter groups (Muon matrices, AdamW embeddings, and scalars) uniformly.

| Phase | Duration | Behavior |
|-------|----------|----------|
| **Warmup** | `warmup_steps` (Base) or `warmup_ratio` (SFT) | Linear ramp from 0 to 1.0 |
| **Constant** | Middle phase | Maintains 1.0 (full learning rate) |
| **Warmdown** | `warmdown_ratio × num_iterations` | Linear decay from 1.0 to `final_lr_frac` |

### Base Training Implementation

In `base_train.py`, the schedule uses absolute iteration counts. The default `warmup_steps` is 40 [scripts/base_train.py:67](), and `warmdown_ratio` is 0.65 [scripts/base_train.py:68]().

```python
def get_lr_multiplier(it):
    warmdown_iters = round(args.warmdown_ratio * num_iterations)
    if it < args.warmup_steps:
        return (it + 1) / args.warmup_steps
    elif it <= num_iterations - warmdown_iters:
        return 1.0
    else:
        # linear warmdown from 1.0 to final_lr_frac
        progress = (num_iterations - it) / warmdown_iters
        return progress * 1.0 + (1 - progress) * args.final_lr_frac
```

**Application in training loop:**
The multiplier is calculated at every step and applied to each parameter group's `initial_lr`.
Sources: [scripts/base_train.py:349-359](), [scripts/base_train.py:501-505]()

### SFT Implementation

The supervised fine-tuning script `chat_sft.py` uses a **progress-based** schedule (0.0 to 1.0) because SFT is driven by epochs over a task mixture where the exact iteration count is derived from the dataset size.

```python
def get_lr_multiplier(progress):
    if progress < args.warmup_ratio:
        return (progress + 1e-8) / args.warmup_ratio
    elif progress <= 1.0 - args.warmdown_ratio:
        return 1.0
    else:
        # linear warmdown from 1.0 to final_lr_frac
        decay = (progress - (1.0 - args.warmdown_ratio)) / args.warmdown_ratio
        return (1 - decay) * 1.0 + decay * args.final_lr_frac
```

Sources: [scripts/chat_sft.py:298-305](), [scripts/chat_sft.py:427-430]()

### Default Hyperparameters

| Parameter | Base Training Default | SFT Default | Description |
|-----------|----------------------|-------------|-------------|
| `warmup_steps` / `ratio` | 40 | 0.0 | Steps (Base) or Fraction (SFT) for warmup [scripts/base_train.py:67](), [scripts/chat_sft.py:55]() |
| `warmdown_ratio` | 0.65 | 0.5 | Fraction of training for warmdown [scripts/base_train.py:68](), [scripts/chat_sft.py:56]() |
| `final_lr_frac` | 0.05 | 0.0 | Final LR as fraction of initial [scripts/base_train.py:69](), [scripts/chat_sft.py:57]() |
| `init_lr_frac` | 1.0 | 0.8 | Initial LR multiplier (SFT starts at 80% of base LR) [scripts/chat_sft.py:54]() |

Sources: [scripts/base_train.py:67-69](), [scripts/chat_sft.py:54-57]()

## Learning Rate Schedule Diagram

This diagram illustrates how the `get_lr_multiplier` function maps training progress to the actual learning rate applied to the `optimizer`.

```mermaid
graph TB
    subgraph "LR_Multiplier_Logic_(scripts/base_train.py)"
        STEP["step_(it)"]
        NUM_ITERS["num_iterations"]
        WARMUP_S["args.warmup_steps_(40)"]
        WARMDOWN_R["args.warmdown_ratio_(0.65)"]
        
        CALC_WD["warmdown_iters_=_warmdown_ratio_*_num_iterations"]
        
        COND1{"it_<_warmup_steps?"}
        COND2{"it_<=_num_iterations_-_warmdown_iters?"}
        
        VAL_WARMUP["lrm_=_(it+1)_/_warmup_steps"]
        VAL_CONST["lrm_=_1.0"]
        VAL_DECAY["lrm_=_linear_decay(1.0,_final_lr_frac)"]
        
        STEP --> COND1
        WARMUP_S --> COND1
        
        COND1 -- "Yes" --> VAL_WARMUP
        COND1 -- "No" --> COND2
        
        NUM_ITERS --> CALC_WD
        WARMDOWN_R --> CALC_WD
        CALC_WD --> COND2
        
        COND2 -- "Yes" --> VAL_CONST
        COND2 -- "No" --> VAL_DECAY
    end
    
    subgraph "Optimizer_Update"
        APPLY["for_group_in_optimizer.param_groups:<br/>group['lr']_=_group['initial_lr']_*_lrm"]
        VAL_WARMUP --> APPLY
        VAL_CONST --> APPLY
        VAL_DECAY --> APPLY
    end
```

Sources: [scripts/base_train.py:349-359](), [scripts/base_train.py:501-508]()

## Momentum Schedule for Muon

The Muon optimizer uses **Nesterov momentum** that ramps up during the first 300 steps of training to stabilize early gradients.

```python
def get_muon_momentum(it):
    frac = min(it / 300, 1)
    momentum = (1 - frac) * 0.85 + frac * 0.95
    return momentum
```

**Timeline:**
- **Step 0:** momentum = 0.85 (more responsive to immediate gradients)
- **Step 300+:** momentum = 0.95 (maximum stability)

This schedule is applied only to parameter groups where `group['kind'] == 'muon'`.

Sources: [scripts/base_train.py:362-365](), [scripts/base_train.py:502-507](), [scripts/chat_sft.py:308-311](), [scripts/chat_sft.py:428-432]()

## Weight Decay Schedule

In base pretraining, weight decay for Muon parameters **linearly decays to zero** over the course of training. This allows for strong regularization during the initial fitting phase and fine-grained optimization near the end.

```python
def get_weight_decay(it):
    # linear decay of weight decay to 0
    return weight_decay_scaled * (1 - it / num_iterations)
```

### Initial Weight Decay Scaling

The `weight_decay_scaled` value is derived from the CLI argument `--weight-decay` (default 0.28) [scripts/base_train.py:64]() and adjusted based on the training horizon and batch size to maintain consistent regularization strength.

```python
# Scale weight decay based on batch size and data horizon (T_epoch framework)
weight_decay_scaled = args.weight_decay * math.sqrt(total_batch_size / B_REF) * (D_REF / target_tokens)
```
Where `B_REF` is 524,288 and `D_REF` is the optimal token count for a depth-12 model [scripts/base_train.py:291-299]().

Sources: [scripts/base_train.py:291-299](), [scripts/base_train.py:368-369](), [scripts/base_train.py:503-508]()

### SFT Weight Decay

In Supervised Fine-Tuning (`chat_sft.py`), weight decay is typically set to **zero**. The optimizer is initialized with `weight_decay=0.0` in the `model.setup_optimizer` call [scripts/chat_sft.py:135]().

Sources: [scripts/chat_sft.py:135]()

## Schedule Application in Training Loop

The training loop coordinates the application of these schedules at the start of every optimization step.

```mermaid
graph LR
    subgraph "Training_Iteration_(scripts/base_train.py)"
        START["Start_Step_(it)"]
        COMP_LR["lrm_=_get_lr_multiplier(it)"]
        COMP_MOM["mom_=_get_muon_momentum(it)"]
        COMP_WD["wd_=_get_weight_decay(it)"]
        
        UPDATE["Update_optimizer.param_groups"]
        
        SET_LR["group['lr']_=_group['initial_lr']_*_lrm"]
        SET_MUON["if_kind_==_'muon':<br/>group['momentum']_=_mom<br/>group['weight_decay']_=_wd"]
        
        STEP["optimizer.step()"]
        
        START --> COMP_LR
        START --> COMP_MOM
        START --> COMP_WD
        
        COMP_LR --> UPDATE
        COMP_MOM --> UPDATE
        COMP_WD --> UPDATE
        
        UPDATE --> SET_LR
        UPDATE --> SET_MUON
        SET_LR --> STEP
        SET_MUON --> STEP
    end
```

Sources: [scripts/base_train.py:501-510](), [scripts/chat_sft.py:427-433]()

## Per-Parameter-Group Learning Rates

The learning rate multiplier (`lrm`) scales the base learning rates defined for different parameter groups. In `nanochat`, different components of the model use different learning rates:

| Parameter Group | CLI Argument | Default Base LR | Optimizer |
|-----------------|--------------|-----------------|-----------|
| Embeddings (`wte`) | `--embedding-lr` | 0.3 | AdamW |
| Unembedding (`lm_head`) | `--unembedding-lr` | 0.008 | AdamW |
| Matrices (Linear layers) | `--matrix-lr` | 0.02 | Muon |
| Scalars (Lambdas) | `--scalar-lr` | 0.5 | AdamW |

The `initial_lr` for each group is further scaled by `batch_lr_scale` (derived from the total batch size) before training begins [scripts/base_train.py:311-322]().

Sources: [scripts/base_train.py:62-66](), [scripts/base_train.py:311-322]()

## Code Entity Reference

### Schedule Functions

| Function | File | Role |
|----------|------|------|
| `get_lr_multiplier` | [scripts/base_train.py:350-359]() | Computes LR multiplier for pretraining |
| `get_muon_momentum` | [scripts/base_train.py:362-365]() | Computes Nesterov momentum ramp |
| `get_weight_decay` | [scripts/base_train.py:368-369]() | Computes decaying weight decay |
| `get_lr_multiplier` | [scripts/chat_sft.py:298-305]() | Computes progress-based LR multiplier for SFT |

### Application Sites

| Site | File | Logic |
|------|------|-------|
| Base Training Loop | [scripts/base_train.py:501-510]() | Updates `lr`, `momentum`, and `weight_decay` per group |
| SFT Training Loop | [scripts/chat_sft.py:427-433]() | Updates `lr` and `momentum` (WD is 0) |

Sources: [scripts/base_train.py:350-369](), [scripts/chat_sft.py:298-311]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/dataloader.py](nanochat/dataloader.py)
- [nanochat/dataset.py](nanochat/dataset.py)

</details>



The data pipeline system manages the flow of training data from raw Parquet shards to GPU tensors, implementing a sophisticated BOS-aligned Best-Fit packing algorithm that achieves 100% token utilization with zero padding. The pipeline handles distributed data loading across DDP ranks, supports exact resumption of training, and provides efficient memory transfer through a multi-stage buffer architecture.

This page provides an overview of the data pipeline architecture and data flow. For detailed information on specific components:
- Dataset structure and tokenizer training: see [Dataset and Tokenizer](#6.1)
- BOS-aligned packing algorithm internals: see [BOS-Aligned Best-Fit DataLoader](#6.2)
- DDP sharding and resume mechanics: see [Distributed Data Loading and State Management](#6.3)
- SFT-specific data handling: see [SFT Data Loader and Task Mixture](#6.4)

## Pipeline Architecture Overview

The data pipeline consists of three major layers: the dataset layer (Parquet files), the distributed loading layer (document iteration and DDP sharding), and the packing layer (BOS-aligned Best-Fit with memory buffers).

Title: "Data Pipeline Architecture"
```mermaid
graph TB
    subgraph "Dataset Layer"
        ["download_single_file"] -- "Fetch" --> ["Local_Parquet_Shards"]
        ["Local_Parquet_Shards"] -- "list_parquet_files" --> ["File_Paths"]
    end
    
    subgraph "Document Iteration Layer"
        ["File_Paths"] -- "parquets_iter_batched" --> ["Row_Groups"]
        ["Row_Groups"] -- "_document_batches" --> ["Text_Batches"]
        ["Text_Batches"] -- "tokenizer.encode" --> ["Token_Lists"]
    end
    
    subgraph "Packing & Buffer Layer"
        ["Token_Lists"] --> ["doc_buffer"]
        ["doc_buffer"] -- "Best-Fit Search" --> ["row_buffer"]
        ["row_buffer"] -- "Pin Memory" --> ["cpu_buffer"]
        ["cpu_buffer"] -- "HtoD Transfer" --> ["gpu_buffer"]
    end
    
    subgraph "Output Tensors"
        ["gpu_buffer"] -- "View" --> ["inputs"]
        ["gpu_buffer"] -- "View" --> ["targets"]
        ["_document_batches"] -- "Metadata" --> ["state_dict"]
    end
```

**Sources:** [nanochat/dataloader.py:1-167](), [nanochat/dataset.py:1-161]()

## Dataset: ClimbMix-400B

The base pretraining dataset is ClimbMix-400B, a curated mixture of high-quality web text, code, and math [nanochat/dataset.py:20-28]().

| Property | Value |
|----------|-------|
| Dataset Name | ClimbMix-400B |
| HuggingFace Path | `karpathy/climbmix-400b-shuffle` |
| Base URL | `https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle/resolve/main` |
| Number of Shards | 6543 (0-6542) |
| Filename Pattern | `shard_{index:05d}.parquet` |
| Local Directory | `base_data_climbmix/` |
| Validation Shard | Last shard (6542) |
| Training Shards | All except last (0-6541) |

The dataset is downloaded on-demand via `download_single_file()` [nanochat/dataset.py:84-133]() with exponential backoff retry logic. The `list_parquet_files()` [nanochat/dataset.py:32-65]() function discovers all `.parquet` files in the data directory and returns their full paths, excluding temporary `.tmp` files. It includes a migration warning for users still using the legacy FineWeb-EDU directory [nanochat/dataset.py:38-56]().

**Sources:** [nanochat/dataset.py:20-28](), [nanochat/dataset.py:32-65](), [nanochat/dataset.py:84-134]()

## Tokenizer Training

The tokenizer is a Byte Pair Encoding (BPE) model trained using the `RustBPETokenizer` library [scripts/tok_train.py:9-9](). It is trained on up to 2 billion characters from the `ClimbMix` dataset [scripts/tok_train.py:17-17]().

Title: "Tokenizer Training and Evaluation Flow"
```mermaid
graph LR
    subgraph "Training Process"
        ["parquets_iter_batched"] -- "Text Stream" --> ["text_iterator"]
        ["text_iterator"] -- "2B Chars" --> ["RustBPETokenizer.train_from_iterator"]
        ["RustBPETokenizer.train_from_iterator"] -- "Save" --> ["tokenizer_dir"]
    end

    subgraph "Metadata Generation"
        ["tokenizer_dir"] -- "decode_single_token_bytes" --> ["token_bytes.pt"]
    end
```

Key features of the tokenizer pipeline include:
- **Vocabulary Size**: Defaulted to 32,768 (2^15) [scripts/tok_train.py:19-19]().
- **Token Byte Mapping**: The script generates a `token_bytes.pt` file mapping every token ID to its raw byte length [scripts/tok_train.py:76-91](). This is used for calculating Bits Per Byte (BPB), a metric invariant to vocabulary size [scripts/tok_train.py:72-75]().
- **Evaluation**: The `scripts/tok_eval.py` script measures compression ratios across diverse text types including Korean, Math (LaTeX), and Python code [scripts/tok_eval.py:18-65]().

**Sources:** [scripts/tok_train.py:1-92](), [scripts/tok_eval.py:1-65]()

## Core Dataloader: BOS-Aligned Best-Fit

The primary dataloader is `tokenizing_distributed_data_loader_with_state_bos_bestfit()` [nanochat/dataloader.py:74-79](), which implements a packing algorithm that ensures every sequence row starts with a BOS token and achieves 100% token utilization by cropping documents when necessary.

Title: "Best-Fit Packing Logic"
```mermaid
graph LR
    subgraph "tokenizing_distributed_data_loader_with_state_bos_bestfit"
        ["refill_buffer"] -- "Fetch & Tokenize" --> ["doc_buffer"]
        
        subgraph "Packing Loop"
            ["doc_buffer"] -- "Find Largest Fitting" --> ["row_buffer"]
            ["row_buffer"] -- "If None Fit" --> ["Crop Shortest"]
        end
        
        ["row_buffer"] -- "B*T View" --> ["cpu_inputs"]
        ["row_buffer"] -- "B*T View" --> ["cpu_targets"]
        ["cpu_buffer"] -- "copy_" --> ["gpu_buffer"]
    end
```

### Key Properties

- **BOS Alignment**: Every row begins with `BOS` token [nanochat/dataloader.py:100-107](), ensuring every token can attend back to the start of a document [nanochat/dataloader.py:11-13]().
- **100% Utilization**: No padding tokens—every position contains a training token [nanochat/dataloader.py:93-93]().
- **Cropping Waste**: Approximately 35% of tokens are cropped at `T=2048` to maintain alignment [nanochat/dataloader.py:94-94]().
- **Best-Fit Strategy**: Searches `doc_buffer` for the largest fitting document to minimize waste [nanochat/dataloader.py:132-140]().
- **Fallback Cropping**: When no document fits, the loader crops the shortest document in the buffer to fill the remaining space exactly [nanochat/dataloader.py:147-151]().

**Sources:** [nanochat/dataloader.py:1-167]()

## Distributed Data Loading and DDP Sharding

The `_document_batches()` [nanochat/dataloader.py:25-32]() iterator handles DDP sharding by offsetting the row group index by rank and stepping by world size [nanochat/dataloader.py:68-68](). This ensures each rank processes disjoint subsets of the data without overlap.

### Resume Mechanism

The dataloader supports exact resumption by tracking three indices in the state dictionary:
- `pq_idx`: Which parquet file is currently being read [nanochat/dataloader.py:102-102]().
- `rg_idx`: Which row group within that file is being processed [nanochat/dataloader.py:102-102]().
- `epoch`: How many times the dataset has been fully traversed [nanochat/dataloader.py:102-102]().

When resuming, the loader advances by one step (`base_idx += 1`) [nanochat/dataloader.py:55-55]() to avoid repeating the last batch seen before the checkpoint.

**Sources:** [nanochat/dataloader.py:25-72]()

## Memory Buffer Architecture

The dataloader employs a three-stage buffer architecture to minimize memory allocations and achieve a single efficient Host-to-Device transfer per batch.

1. **`row_buffer`**: Shape `(B, T+1)`, used to construct individual rows using best-fit packing [nanochat/dataloader.py:114-114](). The extra token allows shifting to create input/target pairs.
2. **`cpu_buffer`**: Shape `(2*B*T)`, pinned memory on CPU. Provides contiguous layout for both inputs and targets [nanochat/dataloader.py:115-115]().
3. **`gpu_buffer`**: Shape `(2*B*T)`, allocated on GPU device. Receives the single `copy_` operation with `non_blocking=True` [nanochat/dataloader.py:116-116]().

The layout `[inputs (B*T) | targets (B*T)]` in both CPU and GPU buffers allows the use of convenient views (`cpu_inputs`, `cpu_targets`, `inputs`, `targets`) without additional memory overhead [nanochat/dataloader.py:117-120]().

**Sources:** [nanochat/dataloader.py:111-161]()

## Data Flow Summary

The complete data flow from Parquet files to GPU tensors:

1. **Download Phase**: `download_single_file()` fetches shards from HuggingFace with retry logic.
2. **Discovery Phase**: `list_parquet_files()` identifies available shards, separating train/val.
3. **DDP Iteration**: `_document_batches()` yields document batches with DDP sharding and state tracking.
4. **Tokenization**: Documents are tokenized in parallel threads with BOS prepended.
5. **Best-Fit Packing**: Documents are packed into fixed-length rows using the best-fit algorithm.
6. **Buffer Transfer**: Row data is copied to CPU staging, then transferred to GPU in a single operation.
7. **Training Consumption**: The `inputs` and `targets` views provide training data to the model.

For detailed explanations of each component, see the subsection pages [Dataset and Tokenizer](#6.1), [BOS-Aligned Best-Fit DataLoader](#6.2), [Distributed Data Loading and State Management](#6.3), and [SFT Data Loader and Task Mixture](#6.4).

**Sources:** [nanochat/dataloader.py:1-167](), [nanochat/dataset.py:1-161]()

---

# Page: Dataset and Tokenizer

# Dataset and Tokenizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/LEADERBOARD.md](dev/LEADERBOARD.md)
- [nanochat/dataloader.py](nanochat/dataloader.py)
- [nanochat/dataset.py](nanochat/dataset.py)
- [nanochat/tokenizer.py](nanochat/tokenizer.py)
- [scripts/tok_eval.py](scripts/tok_eval.py)
- [scripts/tok_train.py](scripts/tok_train.py)

</details>



## Purpose and Scope

This page documents nanochat's tokenization system and pretraining dataset. It covers the BPE tokenizer implementations, the **ClimbMix-400B** dataset, and the infrastructure for training tokenizers and downloading data shards. For information about how tokenized data is loaded into training batches, see [6.2 BOS-Aligned Best-Fit DataLoader](). For the SFT conversation rendering system, see [6.4 SFT Data Loader and Task Mixture]().

---

## BPE Tokenizer Overview

nanochat uses a high-performance `RustBPETokenizer` that leverages the `rustbpe` library for training and `tiktoken` for efficient inference [nanochat/tokenizer.py:2-3](). The system defaults to a vocabulary size of **32,768 tokens** ($2^{15}$) [scripts/tok_train.py:19]().

### Tokenizer Component Diagram

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        RAW["Raw Text Strings"]
        DOCS["Document Batches"]
    end

    subgraph "Tokenizer_Interface"
        RUST_WRAP["RustBPETokenizer"]
        ENC["encode(text, prepend, append)"]
        DEC["decode(ids)"]
        RENDER["render_conversation()"]
    end
    
    subgraph "Backend_Engines"
        RB_LIB["rustbpe (Training)"]
        TT_LIB["tiktoken (Inference)"]
    end
    
    subgraph "Special_Tokens_Definition"
        BOS["<|bos|>"]
        User["<|user_start|> / <|user_end|>"]
        Asst["<|assistant_start|> / <|assistant_end|>"]
        Tool["<|python_start|> / <|python_end|>"]
    end
    
    RAW --> ENC
    ENC --> RUST_WRAP
    RUST_WRAP --> RB_LIB
    RUST_WRAP --> TT_LIB
    
    RUST_WRAP -.-> Special_Tokens_Definition
    
    DEC --> RAW
    RENDER --> RUST_WRAP
```

**Sources:** [nanochat/tokenizer.py:2-3](), [nanochat/tokenizer.py:34-40](), [nanochat/tokenizer.py:140-146]()

---

## Tokenizer Configuration

### Vocabulary and Special Tokens

The tokenizer uses a **32,768 token vocabulary**. This size is optimized for smaller models to avoid wasting parameter budget on the embedding table while maintaining a high compression rate [scripts/tok_train.py:19-23]().

| Token | Purpose |
|-------|---------|
| `<|bos|>` | Beginning of Sequence (delimits documents) |
| `<|user_start|>` / `<|user_end|>` | Chat turns for user messages |
| `<|assistant_start|>` / `<|assistant_end|>` | Chat turns for model responses |
| `<|python_start|>` / `<|python_end|>` | Assistant invoking the Python REPL tool |
| `<|python_end|>` | End of tool invocation |
| `<|output_start|>` / `<|output_end|>` | Tool execution results returned to assistant |

**Sources:** [nanochat/tokenizer.py:9-21](), [scripts/tok_train.py:19-23]()

### Number Token Splitting Pattern

nanochat uses a specialized regex pattern for pre-tokenization that deviates from GPT-4 by limiting number chunks to 1-2 digits (`\p{N}{1,2}`) instead of 1-3 [nanochat/tokenizer.py:23-26](). This was determined to be the "sweet spot" for a 32K vocabulary size to prevent wasting tokens on numbers [nanochat/tokenizer.py:25]().

```python
SPLIT_PATTERN = r"""'(?i:[sdmt]|ll|ve|re)|[^\r\n\p{L}\p{N}]?+\p{L}+|\p{N}{1,2}| ?[^\s\p{L}\p{N}]++[\r\n]*|\s*[\r\n]|\s+(?!\S)|\s+"""
```

**Sources:** [nanochat/tokenizer.py:23-26]()

---

## ClimbMix-400B Dataset

### Dataset Composition

**ClimbMix-400B** is the default pretraining mixture, replacing the legacy FinewebEdu-100B [nanochat/dataset.py:47-52](). It is hosted on HuggingFace as a series of **6,543 parquet shards** [nanochat/dataset.py:23-24]().

- **Total Shards:** 6,543 (0 to 6542) [nanochat/dataset.py:24]()
- **Validation Shard:** The last shard (`shard_06542.parquet`) is reserved exclusively for validation [nanochat/dataset.py:38](), [nanochat/dataset.py:149]()
- **Format:** Parquet files containing a `text` column [nanochat/dataset.py:80](), [nanochat/dataloader.py:65]()

### Dataset Structure Diagram

```mermaid
graph TD
    subgraph "Remote_Storage_(HuggingFace)"
        HF["karpathy/climbmix-400b-shuffle"]
    end
    
    subgraph "Local_Data_Directory"
        DIR["base_data_climbmix/"]
        S_TRAIN["shard_00000.parquet ... shard_06541.parquet"]
        S_VAL["shard_06542.parquet"]
    end
    
    subgraph "Code_Entity_Space"
        LIST_F["list_parquet_files()"]
        PARQ_ITER["parquets_iter_batched()"]
        DOC_BATCH["_document_batches()"]
    end
    
    HF -- "download_single_file()" --> DIR
    DIR --> S_TRAIN
    DIR --> S_VAL
    
    S_TRAIN --> LIST_F
    S_VAL --> LIST_F
    
    LIST_F --> PARQ_ITER
    PARQ_ITER --> DOC_BATCH
```

**Sources:** [nanochat/dataset.py:23-27](), [nanochat/dataset.py:32-34](), [nanochat/dataset.py:67-72](), [nanochat/dataloader.py:25-32]()

---

## Tokenizer Training

Tokenizers are trained using `scripts/tok_train.py`. The script iterates through the training split of the parquet shards using `parquets_iter_batched`, extracting text until a character limit (`--max-chars`, default 2B) is reached [scripts/tok_train.py:17-44](). Training is performed using `RustBPETokenizer.train_from_iterator`, which internally calls `rustbpe` [scripts/tok_train.py:49](), [nanochat/tokenizer.py:44-48]().

### Token Bits-Per-Byte (BPB) Mapping

A critical part of the tokenizer training is the generation of `token_bytes.pt`. This file maps every token ID to the number of UTF-8 bytes it represents [scripts/tok_train.py:72-75]().

- **Special tokens:** Counted as 0 bytes [scripts/tok_train.py:80-81]()
- **Standard tokens:** Counted by their UTF-8 encoded length using `decode_single_token_bytes` [scripts/tok_train.py:85-86]()

This mapping allows the training loop to calculate **Bits-Per-Byte (BPB)**, a primary metric for model quality that is invariant to vocabulary size [scripts/tok_train.py:73-75]().

**Sources:** [scripts/tok_train.py:72-91](), [nanochat/tokenizer.py:129-130]()

---

## Dataset Download and Management

The `nanochat.dataset` module handles parallelized downloads using `multiprocessing.Pool` [nanochat/dataset.py:15-156]().

### Download Process

1. **Targeting:** Users specify the number of training shards (`-n`). The validation shard is always included by appending `MAX_SHARD` to the download list [nanochat/dataset.py:147-149]().
2. **Persistence:** Files are downloaded to `.tmp` first and renamed upon completion to prevent corruption [nanochat/dataset.py:105-111]().
3. **Robustness:** Includes 5 retry attempts with exponential backoff [nanochat/dataset.py:99-128]().

### Data Loading Flow

The pretraining data flow moves from Parquet files to GPU tensors via the following chain:

1. `list_parquet_files()`: Scans the directory for valid shards [nanochat/dataset.py:32]().
2. `_document_batches()`: An infinite iterator that handles DDP sharding by offsetting row group indices by `ddp_rank` and stepping by `ddp_world_size` [nanochat/dataloader.py:25-68]().
3. `tokenizing_distributed_data_loader_with_state_bos_bestfit()`: Consumes the batches, tokenizes them using `tokenizer.encode` with the `bos_token`, and performs the Best-Fit packing into `(B, T)` tensors [nanochat/dataloader.py:74-161]().

**Sources:** [nanochat/dataset.py:32-82](), [nanochat/dataloader.py:25-161]()

---

# Page: BOS-Aligned Best-Fit DataLoader

# BOS-Aligned Best-Fit DataLoader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/dataloader.py](nanochat/dataloader.py)
- [nanochat/dataset.py](nanochat/dataset.py)

</details>



## Purpose and Scope

This document covers the BOS-aligned dataloader implementation in [nanochat/dataloader.py:1-166](). This dataloader ensures that every training sequence begins with a BOS (Beginning of Sequence) token, allowing the model to always have full document context during training. It uses a best-fit bin packing algorithm to minimize token waste while maintaining 100% batch utilization.

For the overall data pipeline context, see [Data Pipeline](#6). For tokenizer details, see [Dataset and Tokenizer](#6.1). For conversation rendering during fine-tuning, see [SFT Data Loader and Task Mixture](#6.4).

Sources: [nanochat/dataloader.py:1-17](), [nanochat/dataloader.py:74-95]()

## Overview

The BOS-aligned dataloader solves a fundamental problem with naive token streaming: sequences that start mid-document provide incomplete context to the model. The standard approach of streaming tokens into a flat buffer and reshaping into batches can result in rows like `[...doc1_end, doc2_middle, doc3_start...]` where the model must predict tokens without seeing document boundaries.

**Key Properties:**
- Every row starts with a BOS token [nanochat/dataloader.py:5]()
- 100% batch utilization (no padding tokens) [nanochat/dataloader.py:8]()
- Approximately 35% of tokens discarded due to cropping (at T=2048) [nanochat/dataloader.py:11]()
- Distributed data sharding at the row group level [nanochat/dataloader.py:62-68]()
- Resumption support via `(pq_idx, rg_idx, epoch)` state tracking [nanochat/dataloader.py:40-42]()

**Function Signature:**
[nanochat/dataloader.py:74-79]()
```python
def tokenizing_distributed_data_loader_with_state_bos_bestfit(
    tokenizer, B, T, split,
    tokenizer_threads=4, tokenizer_batch_size=128,
    device="cuda", resume_state_dict=None,
    buffer_size=1000
):
```

Sources: [nanochat/dataloader.py:1-17](), [nanochat/dataloader.py:74-95]()

## The Problem: Mid-Document Sequences

### Original Dataloader Behavior

```mermaid
graph LR
    subgraph "Original Streaming Approach"
        D1["Document 1<br/>(BOS + 500 tokens)"]
        D2["Document 2<br/>(BOS + 1800 tokens)"]
        D3["Document 3<br/>(BOS + 300 tokens)"]
        Buffer["Flat Token Buffer"]
        Row1["Row 1: [BOS, doc1..., BOS, doc2_partial]"]
        Row2["Row 2: [doc2_middle, doc2_end, BOS, doc3...]"]
        
        D1 --> Buffer
        D2 --> Buffer
        D3 --> Buffer
        Buffer --> Row1
        Buffer --> Row2
    end
```

**Problem:** Row 2 starts with `doc2_middle` - the model has no BOS token and no document context for the first ~1300 tokens of this row. This "confusing" data is eliminated by the BOS-aligned loader.

Sources: [nanochat/dataloader.py:10-13]()

## Best-Fit Packing Algorithm

### Algorithm Overview

The best-fit algorithm balances two competing goals:
1. Minimize wasted tokens (cropping)
2. Maintain 100% batch utilization (no padding)

**Algorithm per Row:**

```mermaid
flowchart TD
    Start["Start Row<br/>pos=0, capacity=T+1"]
    Fill{"pos < capacity?"}
    Buffer["Ensure buffer has<br/>documents<br/>(refill if needed)"]
    Find["Find LARGEST doc<br/>that fits entirely:<br/>doc_len ≤ remaining<br/>AND doc_len is max"]
    Found{"Found doc?"}
    Pack["Pack entire doc<br/>into row<br/>pos += doc_len"]
    Crop["Crop shortest doc<br/>to fill remaining:<br/>doc[:remaining]<br/>pos = capacity"]
    Done["Row Complete"]
    
    Start --> Fill
    Fill --> Find
    Find --> Found
    Found -->|"Yes"| Pack
    Pack --> Fill
    Found -->|"No"| Crop
    Crop --> Done
```

Sources: [nanochat/dataloader.py:86-90](), [nanochat/dataloader.py:123-152]()

### Step-by-Step Example

Consider packing rows with `T=2048` (capacity = 2049 tokens including BOS):

| Step | Buffer Contents | Remaining Space | Action |
|------|----------------|-----------------|--------|
| 1 | [400, 1500, 200, 800] | 2049 | Pick 1500 (largest that fits) |
| 2 | [400, 200, 800] | 549 | Pick 400 (largest that fits) |
| 3 | [200, 800] | 149 | Pick none (800 > 149, 200 > 149) |
| 3b | [200, 800] | 149 | **Crop** shortest (200) → use first 149 tokens |

**Result:** One row contains 1500 + 400 + 149 = 2049 tokens, all starting from document boundaries except the final cropped segment.

Sources: [nanochat/dataloader.py:132-151]()

## Implementation Architecture

### Component Flow

```mermaid
graph TB
    subgraph "Document Source"
        Parquet["Parquet Files<br/>(base_data_climbmix/)"]
        DocBatch["_document_batches()<br/>Infinite iterator<br/>DDP-sharded"]
    end
    
    subgraph "Tokenization Layer"
        Tokenizer["tokenizer.encode()<br/>prepend=BOS<br/>num_threads=4"]
        DocBuffer["doc_buffer<br/>(list of token lists)<br/>buffer_size=1000"]
    end
    
    subgraph "Packing Layer"
        BestFit["Best-Fit Algorithm<br/>Search for largest fit<br/>Crop when needed"]
        RowBuffer["row_buffer<br/>[B, T+1]<br/>torch.Tensor"]
    end
    
    subgraph "GPU Transfer"
        PinnedCPU["Pinned CPU Buffer<br/>[2*B*T]<br/>(inputs + targets)"]
        GPU["GPU Buffer<br/>[2*B*T]<br/>device=cuda"]
    end
    
    Parquet --> DocBatch
    DocBatch -->|"(text_batch,<br/>state)"| Tokenizer
    Tokenizer -->|"token lists"| DocBuffer
    DocBuffer --> BestFit
    BestFit --> RowBuffer
    RowBuffer -->|"copy_"| PinnedCPU
    PinnedCPU -->|"HtoD transfer<br/>non_blocking"| GPU
    GPU -->|"yield<br/>(inputs, targets,<br/>state_dict)"| Output["Training Loop"]
    
    style BestFit fill:#f9f9f9
    style DocBatch fill:#f9f9f9
```

Sources: [nanochat/dataloader.py:74-161](), [nanochat/dataset.py:27]()

### Buffer Management

The implementation uses three levels of buffering:

**1. Document Buffer** [nanochat/dataloader.py:101-109]()
```python
doc_buffer = []  # List of tokenized documents (List[List[int]])
buffer_size = 1000  # Target number of documents to keep buffered
```

**2. Row Buffer** [nanochat/dataloader.py:114]()
```python
row_buffer = torch.empty((B, row_capacity), dtype=torch.long)
# Capacity = T+1 to hold inputs[:-1] and targets[1:]
```

**3. Transfer Buffers** [nanochat/dataloader.py:115-120]()
```python
# Single allocation for both inputs and targets
cpu_buffer = torch.empty(2 * B * T, dtype=torch.long, pin_memory=use_cuda)
gpu_buffer = torch.empty(2 * B * T, dtype=torch.long, device=device)

# Views into the buffers
cpu_inputs = cpu_buffer[:B * T].view(B, T)
cpu_targets = cpu_buffer[B * T:].view(B, T)
```

**Efficiency:** The pinned CPU buffer and pre-allocated GPU buffer enable a single efficient host-to-device transfer per batch via `gpu_buffer.copy_(cpu_buffer, non_blocking=use_cuda)`.

Sources: [nanochat/dataloader.py:111-121](), [nanochat/dataloader.py:160]()

## Distributed Data Sharding

### DDP Row Group Sharding

```mermaid
graph TB
    subgraph "Parquet File Structure"
        PF["shard_00042.parquet<br/>row groups total"]
    end
    
    subgraph "8 DDP Ranks (world_size=8)"
        R0["Rank 0<br/>rg: 0, 8, 16, 24, ..."]
        R1["Rank 1<br/>rg: 1, 9, 17, 25, ..."]
        R2["Rank 2<br/>rg: 2, 10, 18, 26, ..."]
        R7["Rank 7<br/>rg: 7, 15, 23, 31, ..."]
    end
    
    PF --> R0
    PF --> R1
    PF --> R2
    PF --> R7
    
    subgraph "Sharding Formula"
        Formula["rg_idx = ddp_rank + N * ddp_world_size<br/>where N = 0, 1, 2, ..."]
    end
```

Each DDP rank processes a non-overlapping subset of row groups. The pattern ensures no data duplication across ranks.

**Implementation:** [nanochat/dataloader.py:62-68]()
```python
rg_idx = ddp_rank
while rg_idx < pf.num_row_groups:
    rg = pf.read_row_group(rg_idx)
    batch = rg.column('text').to_pylist()
    # ... process batch ...
    rg_idx += ddp_world_size  # Step by world_size
```

Sources: [nanochat/dataloader.py:25-72](), [nanochat/dataset.py:76-81]()

## State Management and Resumption

### Resume State Dictionary

The dataloader tracks three pieces of state for exact resumption:

```python
state_dict = {
    "pq_idx": int,    # Current parquet file index
    "rg_idx": int,    # Current row group index within file
    "epoch": int      # How many times we've cycled through dataset (starts at 1)
}
```

**Resumption Logic:** [nanochat/dataloader.py:40-60]()
- When resuming, start from `resume_rg_idx // ddp_world_size` 
- Advance by +1 to avoid repeating the last processed batch [nanochat/dataloader.py:55]()
- Resume only on first pass, then reset to normal DDP sharding [nanochat/dataloader.py:60]()

```mermaid
flowchart LR
    subgraph "Normal Training"
        T1["Step 100<br/>pq=5, rg=24"]
        T2["Step 101<br/>pq=5, rg=32"]
        T3["Step 102<br/>pq=5, rg=40"]
    end
    
    subgraph "Crash & Resume"
        Save["Checkpoint saved<br/>state={pq:5, rg:24, epoch:1}"]
        Restart["Restart from checkpoint"]
        R1["Resume at<br/>base=(24//8)=3<br/>actual_rg=(3+1)*8+rank=32+rank"]
        Continue["Continue training<br/>from rg=32+rank"]
    end
    
    T1 --> Save
    Save --> Restart
    Restart --> R1
    R1 --> Continue
    Continue --> T2
```

**Key Insight:** Adding +1 to the base index ensures we skip the last batch seen before the checkpoint, preventing data duplication.

Sources: [nanochat/dataloader.py:40-60]()

### Multi-Epoch Training

```mermaid
graph LR
    subgraph "Epoch Tracking"
        E1["Epoch 1<br/>pq: 0→169"]
        E2["Epoch 2<br/>pq: 0→169"]
        E3["Epoch 3<br/>pq: 0→169"]
    end
    
    E1 -->|"pq_idx wraps"| E2
    E2 -->|"pq_idx wraps"| E3
    
    subgraph "State Updates"
        Loop["while True:<br/>  for pq in files:<br/>    yield batches<br/>  epoch += 1"]
    end
```

The outer infinite loop [nanochat/dataloader.py:47-71]() increments the epoch counter each time all parquet files are exhausted. This enables:
- Training for more than one pass through the dataset
- Tracking training progress in terms of epochs
- Proper resumption even in multi-epoch scenarios [nanochat/dataloader.py:42-45]()

Sources: [nanochat/dataloader.py:47-71]()

## Performance Characteristics

### Token Waste Analysis

The implementation achieves 100% token utilization (no padding) while discarding roughly 35% of tokens to maintain BOS alignment.

| Metric | Value | Notes |
|--------|-------|-------|
| **Tokens Cropped** | ~35% | Discarded when documents don't fit [nanochat/dataloader.py:8]() |
| **Batch Utilization** | 100% | No padding tokens [nanochat/dataloader.py:8]() |

**Algorithm Comparison:**
The `best-fit` search (Step 1) picks the LARGEST doc that fits entirely [nanochat/dataloader.py:87](). When nothing fits (Step 2), it crops the SHORTEST doc in the buffer to fill the remaining space [nanochat/dataloader.py:148-150](). This combination minimizes waste compared to a naive greedy approach.

Sources: [nanochat/dataloader.py:4-17](), [nanochat/dataloader.py:81-95]()

## Code Structure

### Main Entry Points

**1. With State Tracking** [nanochat/dataloader.py:74-161]()
```python
tokenizing_distributed_data_loader_with_state_bos_bestfit(...)
# Yields: (inputs, targets, state_dict)
```
Used by training scripts that need checkpoint resumption.

**2. Without State Tracking** [nanochat/dataloader.py:163-166]()
```python
tokenizing_distributed_data_loader_bos_bestfit(...)
# Yields: (inputs, targets)
```
Helper that omits state_dict from yields for simpler iteration.

### Internal Functions

**Document Iteration:** [nanochat/dataloader.py:25-72]()
```python
def _document_batches(split, resume_state_dict, tokenizer_batch_size):
    """
    Infinite iterator over document batches from parquet files.
    Handles DDP sharding and approximate resume.
    
    Yields: (text_batch, (pq_idx, rg_idx, epoch))
    """
```

This function:
- Loads parquet files via `list_parquet_files()` [nanochat/dataset.py:32-65]()
- Splits train/val: last parquet is validation [nanochat/dataloader.py:38]()
- Shards row groups across DDP ranks [nanochat/dataloader.py:62-68]()
- Handles multi-epoch cycling [nanochat/dataloader.py:47-71]()
- Manages resumption state [nanochat/dataloader.py:40-60]()

Sources: [nanochat/dataloader.py:25-72]()

---

# Page: Distributed Data Loading and State Management

# Distributed Data Loading and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/dataloader.py](nanochat/dataloader.py)
- [nanochat/dataset.py](nanochat/dataset.py)

</details>



## Purpose and Scope

This page documents how nanochat distributes data across multiple GPUs during training and manages state for exact resumption. The system implements DDP (Distributed Data Parallel) sharding at the row group level, uses pinned memory buffers for efficient host-to-device transfers, and tracks `(pq_idx, rg_idx, epoch)` state to enable resumption without data repetition.

For the overall BOS-aligned best-fit packing algorithm, see [6.2](). For DDP training setup and gradient synchronization, see [8.2](). For checkpoint saving and loading, see [11.1]().

---

## DDP Sharding Strategy

### Row Group Level Sharding

The dataloader implements row group level sharding where each rank processes a disjoint subset of row groups from the parquet files. Each rank starts at `offset=ddp_rank` and advances by `step=ddp_world_size`:

- **Rank 0**: processes row groups 0, 8, 16, 24, ...
- **Rank 1**: processes row groups 1, 9, 17, 25, ...
- **Rank 7**: processes row groups 7, 15, 23, 31, ...

This ensures that no two ranks ever see the same data, eliminating redundant computation while maintaining deterministic ordering.

**DDP Sharding via rg_idx Offset and Stride**

```mermaid
graph TB
    subgraph PF["ParquetFile(shard_00000.parquet)"]
        RG0["pf.read_row_group(0)<br/>~1024 docs"]
        RG1["pf.read_row_group(1)<br/>~1024 docs"]
        RG2["pf.read_row_group(2)<br/>~1024 docs"]
        RG7["pf.read_row_group(7)<br/>~1024 docs"]
        RG8["pf.read_row_group(8)<br/>~1024 docs"]
        RG16["pf.read_row_group(16)<br/>~1024 docs"]
    end
    
    RG0 --> R0["ddp_rank=0<br/>rg_idx: 0,8,16,..."]
    RG1 --> R1["ddp_rank=1<br/>rg_idx: 1,9,17,..."]
    RG2 --> R2["ddp_rank=2<br/>rg_idx: 2,10,18,..."]
    RG7 --> R7["ddp_rank=7<br/>rg_idx: 7,15,23,..."]
    RG8 --> R0
    RG16 --> R0
    
    R0 --> B0["rg.column('text').to_pylist()"]
    R1 --> B1["rg.column('text').to_pylist()"]
    R7 --> B7["rg.column('text').to_pylist()"]
```

**Why Row Groups?** Parquet files organize data into row groups. Sharding at this level provides:
- **Efficient I/O**: Reads entire row groups without seeking via `pf.read_row_group(rg_idx)` [nanochat/dataloader.py:64]().
- **Balanced Load**: Each row group has a fixed number of documents.
- **Deterministic Ordering**: Fixed mapping from `(pq_idx, rg_idx)` to data.

Sources: [nanochat/dataloader.py:33-68](), [nanochat/dataset.py:77-81]()

### Implementation in `_document_batches`

The sharding logic is implemented in the `_document_batches` generator function. The function retrieves DDP configuration using `get_dist_info()` [nanochat/dataloader.py:33]() and implements strided iteration:

```python
# Core sharding pattern from nanochat/dataloader.py:33-68
ddp, ddp_rank, ddp_local_rank, ddp_world_size = get_dist_info()
# ...
rg_idx = ddp_rank  # Start at rank offset
while rg_idx < pf.num_row_groups:
    rg = pf.read_row_group(rg_idx)
    batch = rg.column('text').to_pylist()
    # ... yield batches ...
    rg_idx += ddp_world_size  # Advance by world size
```

The variable `rg_idx` acts as both the row group identifier and the sharding mechanism. By initializing to `ddp_rank` and incrementing by `ddp_world_size`, each rank processes a disjoint subset.

Sources: [nanochat/dataloader.py:25-72](), [nanochat/common.py:150-160]()

---

## State Tracking for Resumption

### The State Tuple: `(pq_idx, rg_idx, epoch)`

The dataloader tracks three indices to enable exact resumption:

| Field | Type | Description |
|-------|------|-------------|
| `pq_idx` | `int` | Index into the list of parquet files (0 to num_files-1) [nanochat/dataloader.py:44]() |
| `rg_idx` | `int` | **Global** row group index within the current parquet file [nanochat/dataloader.py:63]() |
| `epoch` | `int` | Number of complete passes through the dataset (starts at 1) [nanochat/dataloader.py:42]() |

**Important**: `rg_idx` is the **global row group index**, not the rank-local index. For example, if Rank 3 processes row group 27, it yields `rg_idx=27` in the state dict, not the local count.

Sources: [nanochat/dataloader.py:29-31](), [nanochat/dataloader.py:157]()

### State Propagation Through the System

**State Flow: _document_batches to Checkpoint**

```mermaid
flowchart TD
    DocBatches["_document_batches(split, resume_state_dict, tokenizer_batch_size)<br/>nanochat/dataloader.py:25-72"]
    Yield1["yield batch, (pq_idx, rg_idx, epoch)<br/>nanochat/dataloader.py:67"]
    RefillBuffer["refill_buffer() closure<br/>nanochat/dataloader.py:104-109<br/>Captures nonlocal pq_idx, rg_idx, epoch"]
    Tokenize["tokenizer.encode(doc_batch, prepend=bos_token)<br/>nanochat/dataloader.py:107"]
    PackRows["Best-fit packing loop<br/>nanochat/dataloader.py:122-151<br/>Fills row_buffer[B, T+1]"]
    BuildStateDict["state_dict = {<br/>'pq_idx': pq_idx,<br/>'rg_idx': rg_idx,<br/>'epoch': epoch<br/>}<br/>nanochat/dataloader.py:157"]
    YieldFinal["yield inputs, targets, state_dict<br/>nanochat/dataloader.py:161"]
    TrainLoop["base_train.py training loop"]
    
    DocBatches -->|"text_batch, tuple"| Yield1
    Yield1 --> RefillBuffer
    RefillBuffer -->|"Updates nonlocal vars"| Tokenize
    Tokenize --> PackRows
    PackRows --> BuildStateDict
    BuildStateDict --> YieldFinal
    YieldFinal --> TrainLoop
```

The state tuple propagates through several layers:
1. **Generated** by `_document_batches` each time a new text batch is fetched from a row group [nanochat/dataloader.py:67]().
2. **Captured** by the `refill_buffer` closure using `nonlocal` declarations [nanochat/dataloader.py:104-109]().
3. **Packaged** into `state_dict` before yielding [nanochat/dataloader.py:157]().
4. **Yielded** alongside `inputs` and `targets` tensors [nanochat/dataloader.py:161]().

Sources: [nanochat/dataloader.py:99-161]()

### Multi-Epoch Support

The dataloader supports infinite iteration across epochs. When all parquet files have been exhausted, it loops back to the beginning and increments the epoch counter:

```python
# From nanochat/dataloader.py:47-71
while True:  # iterate infinitely (multi-epoch)
    pq_idx = resume_pq_idx if first_pass else 0
    while pq_idx < len(parquet_paths):
        # ... process file ...
        pq_idx += 1
    first_pass = False
    epoch += 1
```

The epoch counter enables analysis of training dynamics across multiple passes through the data.

Sources: [nanochat/dataloader.py:47-71]()

---

## Memory Management and Efficient Transfer

### Pinned Memory Architecture

The dataloader uses pinned memory (page-locked CPU memory) to enable fast asynchronous GPU transfers. This optimization reduces the host-to-device transfer overhead from a bottleneck to near-negligible.

**Buffer Allocation and Transfer Pattern (Lines 111-161)**

```mermaid
graph TB
    subgraph CPU["CPU Memory Space"]
        RowBuffer["row_buffer = torch.empty((B, row_capacity), dtype=torch.long)<br/>nanochat/dataloader.py:114<br/>Construction area, unpinned"]
        CPUBuffer["cpu_buffer = torch.empty(2*B*T, dtype=torch.long, pin_memory=use_cuda)<br/>nanochat/dataloader.py:115<br/>Staging buffer, pinned"]
        CPUInputs["cpu_inputs = cpu_buffer[:B*T].view(B, T)<br/>nanochat/dataloader.py:117"]
        CPUTargets["cpu_targets = cpu_buffer[B*T:].view(B, T)<br/>nanochat/dataloader.py:118"]
    end
    
    subgraph GPU["GPU Memory Space"]
        GPUBuffer["gpu_buffer = torch.empty(2*B*T, dtype=torch.long, device=device)<br/>nanochat/dataloader.py:116"]
        GPUInputs["inputs = gpu_buffer[:B*T].view(B, T)<br/>nanochat/dataloader.py:119"]
        GPUTargets["targets = gpu_buffer[B*T:].view(B, T)<br/>nanochat/dataloader.py:120"]
    end
    
    RowBuffer -->|"cpu_inputs.copy_(row_buffer[:, :-1])<br/>nanochat/dataloader.py:154"| CPUInputs
    RowBuffer -->|"cpu_targets.copy_(row_buffer[:, 1:])<br/>nanochat/dataloader.py:155"| CPUTargets
    CPUInputs -.->|"View of"| CPUBuffer
    CPUTargets -.->|"View of"| CPUBuffer
    CPUBuffer -->|"gpu_buffer.copy_(cpu_buffer, non_blocking=use_cuda)<br/>nanochat/dataloader.py:160<br/>Single HtoD transfer"| GPUBuffer
    GPUInputs -.->|"View of"| GPUBuffer
    GPUTargets -.->|"View of"| GPUBuffer
```

This design implements three key optimizations:

1. **Single Allocation**: `cpu_buffer` and `gpu_buffer` are allocated once outside the `while True` loop [nanochat/dataloader.py:115-116]().
2. **Contiguous Layout**: Inputs and targets are packed into a single tensor `[inputs | targets]` for a single transfer [nanochat/dataloader.py:115-120]().
3. **Asynchronous Transfer**: `non_blocking=True` allows GPU transfer to overlap with CPU computation [nanochat/dataloader.py:160]().

Sources: [nanochat/dataloader.py:111-161]()

---

## Exact Resumption Mechanism

### Avoiding Data Repetition

When resuming from a checkpoint, the dataloader must avoid repeating data that was already processed. The challenge: the state dict captures the global `rg_idx` of the last batch yielded, but each rank has its own local position in the strided iteration.

**Resume Logic in _document_batches (Lines 52-60)**

```mermaid
flowchart TD
    LoadState["resume_state_dict from checkpoint<br/>resume_rg_idx = 27 (example)<br/>nanochat/dataloader.py:41"]
    FirstPass["first_pass = True<br/>pq_idx = resume_pq_idx<br/>nanochat/dataloader.py:43-44"]
    CheckCondition["if first_pass and (resume_rg_idx is not None)<br/>and (pq_idx == resume_pq_idx)<br/>nanochat/dataloader.py:53"]
    CalcBase["base_idx = resume_rg_idx // ddp_world_size<br/>= 27 // 8 = 3<br/>nanochat/dataloader.py:54"]
    Advance["base_idx += 1<br/>= 4<br/>nanochat/dataloader.py:55<br/>CRITICAL: Advance to next block"]
    CalcRGIdx["rg_idx = base_idx * ddp_world_size + ddp_rank<br/>= 4 * 8 + 3 = 35<br/>nanochat/dataloader.py:56"]
    CheckBounds["if rg_idx >= pf.num_row_groups<br/>nanochat/dataloader.py:57"]
    NextFile["pq_idx += 1<br/>continue<br/>nanochat/dataloader.py:58-59"]
    ProcessRG["Process row group rg_idx<br/>nanochat/dataloader.py:64"]
    ClearResume["resume_rg_idx = None<br/>nanochat/dataloader.py:60"]
    
    LoadState --> FirstPass
    FirstPass --> CheckCondition
    CheckCondition -->|"True"| CalcBase
    CheckCondition -->|"False"| ProcessRG
    CalcBase --> Advance
    Advance --> CalcRGIdx
    CalcRGIdx --> CheckBounds
    CheckBounds -->|"True"| NextFile
    CheckBounds -->|"False"| ProcessRG
    ProcessRG --> ClearResume
```

The critical operation is the `base_idx += 1` increment on line 55:

```python
# From nanochat/dataloader.py:52-60
if first_pass and (resume_rg_idx is not None) and (pq_idx == resume_pq_idx):
    base_idx = resume_rg_idx // ddp_world_size
    base_idx += 1  # advance by 1 so we don't repeat data after resuming
    rg_idx = base_idx * ddp_world_size + ddp_rank
    if rg_idx >= pf.num_row_groups:
        pq_idx += 1
        continue
    resume_rg_idx = None  # only do this once
```

Without the `+= 1`, each rank would reprocess the row group stored in `resume_rg_idx`. With it, each rank jumps to the next block in its stride.

Sources: [nanochat/dataloader.py:52-60]()

---

## Dataloader Function Signatures

### Key Functions and Signatures

**`_document_batches(split, resume_state_dict, tokenizer_batch_size)`**

Located at [nanochat/dataloader.py:25-72](), this generator implements the core DDP sharding and state tracking:

| Parameter | Type | Description |
|-----------|------|-------------|
| `split` | `str` | `"train"` or `"val"` - determines which parquet files to use [nanochat/dataloader.py:38]() |
| `resume_state_dict` | `dict` or `None` | Dictionary with keys `{pq_idx, rg_idx, epoch}` for resumption [nanochat/dataloader.py:40-42]() |
| `tokenizer_batch_size` | `int` | Number of documents to batch for parallel tokenization [nanochat/dataloader.py:66-67]() |

**Yields**: `tuple` of `(text_batch, (pq_idx, rg_idx, epoch))` where `text_batch` is a list of document strings.

Sources: [nanochat/dataloader.py:25-32]()

---

**`tokenizing_distributed_data_loader_with_state_bos_bestfit(...)`**

Located at [nanochat/dataloader.py:74-161](), this is the main dataloader function that implements BOS-aligned best-fit packing with state tracking:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tokenizer` | Tokenizer | - | Tokenizer instance for encoding text |
| `B` | `int` | - | Batch size |
| `T` | `int` | - | Sequence length |
| `split` | `str` | - | `"train"` or `"val"` |
| `tokenizer_threads` | `int` | `4` | Number of threads for parallel tokenization |
| `tokenizer_batch_size` | `int` | `128` | Documents per tokenization batch |
| `device` | `str` | `"cuda"` | Target device (`"cuda"` or `"cpu"`) |
| `resume_state_dict` | `dict` or `None` | `None` | State dict for resumption |
| `buffer_size` | `int` | `1000` | Number of documents to buffer for best-fit search |

**Yields**: `tuple` of `(inputs, targets, state_dict)` where:
- `inputs`: `torch.Tensor` of shape `(B, T)` on `device` [nanochat/dataloader.py:119]()
- `targets`: `torch.Tensor` of shape `(B, T)` on `device` [nanochat/dataloader.py:120]()
- `state_dict`: `dict` with keys `{pq_idx: int, rg_idx: int, epoch: int}` [nanochat/dataloader.py:157]()

Sources: [nanochat/dataloader.py:74-95]()

---

## Related Utilities in `dataset.py`

### `list_parquet_files(data_dir=None, warn_on_legacy=False)`

Located at [nanochat/dataset.py:32-65](), this utility function:
- Returns a sorted list of full paths to all `.parquet` files in the data directory [nanochat/dataset.py:60-64]().
- Handles legacy migration (ClimbMix-400B upgrade) with fallback to old `base_data` directory [nanochat/dataset.py:38-58]().
- Filters out incomplete downloads (files ending in `.tmp`) [nanochat/dataset.py:62]().

Sources: [nanochat/dataset.py:32-65]()

### `parquets_iter_batched(split, start=0, step=1)`

Located at [nanochat/dataset.py:67-81](), this is a simpler iterator that demonstrates the same DDP sharding pattern:

| Parameter | Description |
|-----------|-------------|
| `split` | `"train"` or `"val"` - last parquet is validation [nanochat/dataset.py:75]() |
| `start` | Starting row group index (typically `ddp_rank` for DDP) [nanochat/dataset.py:78]() |
| `step` | Stride for iteration (typically `ddp_world_size` for DDP) [nanochat/dataset.py:78]() |

Sources: [nanochat/dataset.py:67-81]()

---

## Summary

The distributed data loading system achieves:

1. **Zero Overlap**: DDP sharding at row group level ensures no rank processes the same data [nanochat/dataloader.py:68]().
2. **Exact Resumption**: State tracking via `(pq_idx, rg_idx, epoch)` with careful "+1 advance" logic [nanochat/dataloader.py:52-60]().
3. **Memory Efficiency**: Pinned memory buffers and single HtoD transfer per batch [nanochat/dataloader.py:115-160]().
4. **Multi-Epoch Support**: Infinite iteration with epoch counting [nanochat/dataloader.py:47-71]().
5. **ClimbMix Dataset Integration**: Automated downloading and shard management for the 400B token dataset [nanochat/dataset.py:20-30]().

Sources: [nanochat/dataloader.py:1-167](), [nanochat/dataset.py:1-161]()

---

# Page: SFT Data Loader and Task Mixture

# SFT Data Loader and Task Mixture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_sft.py](scripts/chat_sft.py)
- [tasks/common.py](tasks/common.py)

</details>



## Purpose and Scope

The SFT (Supervised Fine-Tuning) data loader is responsible for preparing conversational data for fine-tuning a pretrained base model into a chat-capable assistant. Unlike the base pretraining data loader which processes raw text documents (see [6.2]()), the SFT loader handles structured conversations with user-assistant turns, loss masking to train only on assistant responses, and a curated mixture of tasks designed to teach specific capabilities.

This page documents the SFT-specific dataloader implementation in `scripts/chat_sft.py`, the task mixture composition, conversation rendering, and how loss masking ensures the model learns to generate appropriate assistant responses.

Sources: [scripts/chat_sft.py:35-68](), [scripts/chat_sft.py:163-308]()

---

## Task Mixture Composition

The SFT training data consists of a carefully designed mixture of tasks, each teaching different capabilities. The mixture is controlled by `TaskMixture` which deterministically shuffles examples from multiple `Task` sources [tasks/common.py:129-148]().

### Training Task Mixture

```mermaid
graph TB
    TaskMixture["TaskMixture (train_dataset)"]
    
    SmolTalk["SmolTalk(split='train')<br/>460K rows<br/>General conversation"]
    Identity1["CustomJSON(identity_conversations.jsonl)<br/>1K rows × 2 epochs<br/>Identity & safety"]
    MMLU["MMLU(auxiliary_train)<br/>100K rows × mmlu_epochs<br/>Multiple choice reasoning"]
    GSM8K["GSM8K(main)<br/>8K rows × gsm8k_epochs<br/>Math & calculator tool use"]
    SimpleSpelling["SimpleSpelling<br/>200K rows<br/>Basic spelling tasks"]
    SpellingBee["SpellingBee<br/>80K rows<br/>Letter counting tasks"]
    
    TaskMixture -->|tasks/smoltalk.py| SmolTalk
    TaskMixture -->|tasks/customjson.py| Identity1
    TaskMixture -->|tasks/mmlu.py| MMLU
    TaskMixture -->|tasks/gsm8k.py| GSM8K
    TaskMixture -->|tasks/spellingbee.py| SimpleSpelling
    TaskMixture -->|tasks/spellingbee.py| SpellingBee
```

**Task mixture details**

| Task | Source | Rows | Default Epochs | Purpose |
|------|--------|------|----------------|---------|
| `SmolTalk` | `HuggingFaceTB/smol-smoltalk` | 460K | 1 | General conversational ability [tasks/smoltalk.py:9-16]() |
| `CustomJSON` | `identity_conversations.jsonl` | 1K | 2 | Identity, safety, refusals [scripts/chat_sft.py:168]() |
| `MMLU` | `cais/mmlu` (auxiliary_train) | 100K | 3 | Multiple choice format, knowledge [scripts/chat_sft.py:65](), [tasks/mmlu.py:9-12]() |
| `GSM8K` | `openai/gsm8k` (main) | 8K | 4 | Math reasoning, calculator tool [scripts/chat_sft.py:66](), [tasks/gsm8k.py:37-43]() |
| `SimpleSpelling` | Synthetic | 200K | 1 | Basic spelling ("spell 'apple'") [scripts/chat_sft.py:171]() |
| `SpellingBee` | Synthetic | 80K | 1 | Letter counting ("how many 'r' in 'strawberry'") [scripts/chat_sft.py:172]() |

The total training mixture size is approximately **~1M rows** with default settings. The validation mixture mirrors this composition with smaller test splits [scripts/chat_sft.py:176-180]().

### Configurable Epoch Multipliers

The `--mmlu-epochs` and `--gsm8k-epochs` arguments control task emphasis by passing the task objects into the `TaskMixture` list multiple times [scripts/chat_sft.py:169-170](). This allows tuning the relative importance of multiple choice reasoning versus math/tool use without modifying code [scripts/chat_sft.py:65-66]().

Sources: [scripts/chat_sft.py:163-180](), [tasks/common.py:129-161](), [tasks/gsm8k.py:37-43](), [tasks/smoltalk.py:9-16]()

---

## Conversation Rendering and Loss Masking

### Conversation Structure

Each task provides conversations as structured data with user and assistant turns. The `tokenizer.render_conversation` method converts these into token sequences with an associated loss mask [scripts/chat_sft.py:215](). For tasks like `GSM8K`, this rendering includes parsing tool-use tags (e.g., `<<expr=result>>`) into specific token types like `python` and `python_output` [tasks/gsm8k.py:59-81](). `MMLU` uses a specific `render_mc` function to ensure multiple-choice letters are rendered without leading whitespace to match the assistant's expected response token [tasks/mmlu.py:35-47]().

```mermaid
graph LR
    Conversation["Conversation Dictionary<br/>{messages: [{role:user, content:...}, ...]}"]
    Tokenizer["tokenizer.render_conversation"]
    TokenIDs["Token IDs<br/>[BOS, user_tokens..., asst_tokens...]"]
    LossMask["Loss Mask<br/>[0, 0, 0, ..., 1, 1, 1, ...]"]
    
    Conversation --> Tokenizer
    Tokenizer --> TokenIDs
    Tokenizer --> LossMask
```

**Loss Mask Semantics**

The loss mask determines which tokens contribute to the training loss:

| Mask Value | Meaning | Examples |
|------------|---------|----------|
| `0` | Ignore (no loss) | BOS token, user prompts, special tokens, tool outputs [scripts/chat_sft.py:296]() |
| `1` | Train (compute loss) | Assistant responses [scripts/chat_sft.py:292]() |

This ensures the model learns to generate only assistant content, not user prompts or system tokens [scripts/chat_sft.py:292-297]().

### Target Masking Implementation

The targets tensor is created by shifting the input sequence by one position (next-token prediction), then masked positions are set to `-1` (PyTorch's `ignore_index` for cross-entropy loss):

```mermaid
graph TB
    BatchTensor["batch_tensor [B, T+1]"]
    Inputs["inputs = batch_tensor[:, :-1]"]
    Targets["targets = batch_tensor[:, 1:]"]
    MaskTensor["mask_tensor [B, T+1]"]
    MaskTargets["mask_targets = mask_tensor[:, 1:]"]
    MaskedTargets["targets[mask_targets == 0] = -1"]
    PaddingMask["targets[i, content_len-1:] = -1"]
    
    BatchTensor --> Inputs
    BatchTensor --> Targets
    MaskTensor --> MaskTargets
    Targets --> MaskedTargets
    MaskedTargets --> PaddingMask
```

Two types of masking are applied:
1. **Conversation masking**: Positions with `mask=0` (user prompts, special tokens) are set to `-1` [scripts/chat_sft.py:296-297]().
2. **Padding masking**: For padded rows, positions beyond content length are set to `-1` [scripts/chat_sft.py:300-303]().

Sources: [scripts/chat_sft.py:215](), [scripts/chat_sft.py:289-303](), [tasks/gsm8k.py:59-81](), [tasks/mmlu.py:35-47]()

---

## BOS-Aligned Best-Fit Packing with Padding

### Packing Algorithm Overview

The SFT loader uses a BOS-aligned best-fit algorithm similar to base pretraining, but with a critical difference: **padding instead of cropping** when no conversation fits.

```mermaid
graph TB
    Buffer["conv_buffer (List of tuples)"]
    
    Refill["refill_buffer()<br/>Fetch from TaskMixture"]
    
    BestFit["Best-fit search<br/>Find largest fit in remaining space"]
    
    FoundFit{"Conversation fits?"}
    
    UseFit["Pop from buffer<br/>Append to row + mask_row"]
    
    Pad["Pad with BOS tokens<br/>Extend mask_row with 0s"]
    
    RowFull{"Row capacity reached?"}
    
    NextRow["Next row in batch"]
    
    Buffer --> Refill
    Refill --> Buffer
    Buffer --> BestFit
    BestFit --> FoundFit
    FoundFit -->|Yes| UseFit
    FoundFit -->|No| Pad
    UseFit --> RowFull
    Pad --> RowFull
    RowFull -->|No| BestFit
    RowFull -->|Yes| NextRow
```

**Key Difference from Base Pretraining**: Base pretraining crops the shortest document when nothing fits. SFT **pads** instead of cropping because conversations are curated and discarding partial conversations would lose coherence. Padding is masked out via `targets[i, content_len-1:] = -1` [scripts/chat_sft.py:300-303]().

Sources: [scripts/chat_sft.py:187-306](), [scripts/chat_sft.py:253-260]()

### Packing Algorithm Details

**Conversation Buffer Management**
The buffer maintains a pool of tokenized conversations. Each rank offsets its `cursor` by `ddp_rank` and steps by `ddp_world_size` to avoid data duplication in DDP [scripts/chat_sft.py:206-220]().

**Best-Fit Search**
For each row, the algorithm searches `conv_buffer` for the largest conversation that fits in the `remaining` space. If `best_idx >= 0`, the conversation is popped and appended. Otherwise, the row is marked as `padded` [scripts/chat_sft.py:238-260]().

**Row Length Tracking**
To properly mask padding in targets, each row tracks its content length:
```python
row_lengths = []  # Track actual content length per row
if padded:
    row_lengths.append(content_len)  # Length before padding
else:
    row_lengths.append(row_capacity)  # Full row
```
This enables precise padding masking: `targets[i, content_len-1:] = -1` [scripts/chat_sft.py:262-266](), [scripts/chat_sft.py:300-303]().

Sources: [scripts/chat_sft.py:206-268](), [scripts/chat_sft.py:238-260]()

---

## Progress Tracking and Stopping Conditions

### Dataset-Driven Stopping

Unlike base pretraining which usually runs for a fixed token count, SFT can operate in two modes:

1. **Fixed iterations** (`--num-iterations > 0`): Stops after specified steps [scripts/chat_sft.py:273]().
2. **Full epoch** (`--num-iterations = -1`): Stops after consuming entire dataset once [scripts/chat_sft.py:277]().

```mermaid
graph TB
    NumIter{"--num-iterations > 0?"}
    
    FixedStop["Progress = it / num_iterations<br/>last_step = (it >= num_iterations)"]
    
    EpochStop["Progress = consumed / dataset_size<br/>last_step = (consumed >= dataset_size)"]
    
    SyncStop["dist.all_reduce(MAX)<br/>Synchronize last_step"]
    
    NumIter -->|Yes| FixedStop
    NumIter -->|No| EpochStop
    FixedStop --> SyncStop
    EpochStop --> SyncStop
```

The `consumed` counter tracks actual consumption (incremented when a conversation is popped from the buffer), distinct from `cursor` which tracks fetching [scripts/chat_sft.py:252](), [scripts/chat_sft.py:276-284]().

### Distributed Synchronization

In DDP, the `last_step` flag must be synchronized across all ranks to prevent hangs if one rank finishes slightly earlier due to packing variance [scripts/chat_sft.py:341-344]().

Sources: [scripts/chat_sft.py:272-284](), [scripts/chat_sft.py:341-344]()

---

## Memory and Tensor Construction

The SFT loader follows a multi-stage buffer architecture for efficient memory management:

1. **Row construction** (Python lists): Build `rows` and `mask_rows` via best-fit packing [scripts/chat_sft.py:224-268]().
2. **CPU tensor** (pinned memory): Convert to `torch.tensor(..., pin_memory=True)` for faster H2D transfer [scripts/chat_sft.py:288]().
3. **GPU transfer** (non-blocking): Single `.to(device, non_blocking=True)` call [scripts/chat_sft.py:289-290]().

The mask tensor is transferred separately and applied to targets on the device to zero out user-side loss [scripts/chat_sft.py:295-297]().

Sources: [scripts/chat_sft.py:286-303]()

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_sft.py](scripts/chat_sft.py)

</details>



This document describes the supervised fine-tuning (SFT) phase of model training, which transforms a pretrained base model into a conversational assistant. SFT teaches the model to follow instructions, engage in dialogue, and use tools like calculators. For information about pretraining the base model that serves as the starting point, see [Base Training Script Architecture](#3.1). For information about how trained chat models are deployed for inference, see [Inference Engine and KV Cache](#10.1).

## Overview

The SFT process takes a checkpoint from base pretraining and continues training on a curated mixture of conversational and task-specific datasets. The primary script [`scripts/chat_sft.py`](scripts/chat_sft.py:1-10)() orchestrates this training phase.

Key characteristics of SFT:

- **Input**: Base model checkpoint from pretraining, loaded via `load_model` [scripts/chat_sft.py:94]().
- **Data**: Task mixture combining conversations, math, multiple choice, and tool use [scripts/chat_sft.py:28-32]().
- **Output**: Chat model checkpoint saved to `chatsft_checkpoints/` [scripts/chat_sft.py:381]().
- **Training Duration**: Typically one epoch over the task mixture [scripts/chat_sft.py:45]().
- **Objective**: Minimize cross-entropy loss on conversational data with specific masking [scripts/chat_sft.py:228-231]().

For architectural details of the training script, see [SFT Training Script](#7.1).

## SFT Pipeline Architecture

The following diagram illustrates the flow from base model loading through data processing to the final chat checkpoint.

### SFT System Flow
```mermaid
graph TB
    subgraph "Input_Phase"
        BASE_CKPT["Base Model Checkpoint<br/>load_model()"]
        TOKENIZER["Tokenizer<br/>get_token_bytes()"]
    end
    
    subgraph "Task_Data_Sources"
        SMOL["SmolTalk"]
        MMLU_T["MMLU"]
        GSM8K_T["GSM8K"]
        ID["CustomJSON (Identity)"]
    end
    
    subgraph "Data_Pipeline"
        TASK_MIX["TaskMixture<br/>Combine datasets"]
        RENDER["tokenizer.render_conversation<br/>Chat template + Special tokens"]
        PACK["sft_data_generator_bos_bestfit<br/>BOS-aligned packing"]
        MASK["Loss Masking<br/>targets[padding] = -1"]
    end
    
    subgraph "Training_Loop"
        MODEL_INIT["torch.compile(model)"]
        OPT_INIT["MuonAdamW<br/>Warm-start from base"]
        TRAIN_STEP["Training Step<br/>Grad Accumulation"]
        CHAT_EVAL["run_chat_eval()<br/>ChatCORE Metric"]
    end
    
    subgraph "Output_Phase"
        SAVE["save_checkpoint()<br/>chatsft_checkpoints/"]
    end
    
    BASE_CKPT --> MODEL_INIT
    TOKENIZER --> RENDER
    
    SMOL & MMLU_T & GSM8K_T & ID --> TASK_MIX
    TASK_MIX --> RENDER
    RENDER --> PACK
    PACK --> MASK
    MASK --> TRAIN_STEP
    
    MODEL_INIT --> TRAIN_STEP
    OPT_INIT --> TRAIN_STEP
    TRAIN_STEP --> CHAT_EVAL
    TRAIN_STEP --> SAVE
```
**Sources**: [scripts/chat_sft.py:94-120](), [scripts/chat_sft.py:127-234](), [scripts/chat_sft.py:258-365]()

## Task Mixture and Data Sources

The SFT training combines multiple datasets through the `TaskMixture` class [scripts/chat_sft.py:28](). Each task contributes specific capabilities, such as general chat from `SmolTalk` [scripts/chat_sft.py:31](), mathematical reasoning from `GSM8K` [scripts/chat_sft.py:29](), and world knowledge from `MMLU` [scripts/chat_sft.py:30]().

The training mixture can be configured via CLI arguments to adjust the emphasis on specific skills, such as `--mmlu-epochs` [scripts/chat_sft.py:65]() or `--gsm8k-epochs` [scripts/chat_sft.py:66]().

For a detailed breakdown of the data composition and epoch multipliers, see [Task Mixture and Data Sources](#7.2).

## Conversation Rendering and Tokenization

Each task returns conversations as lists of message dictionaries. The tokenizer converts these to token sequences using `render_conversation()`, which applies the chat template and adds special tokens like `<|im_start|>` and `<|im_end|>`.

The SFT data loader [`sft_data_generator_bos_bestfit`](scripts/chat_sft.py:127-234)() implements a specialized packing algorithm. Unlike base pretraining which might crop documents, SFT uses **best-fit with padding** to ensure no instruction data is lost [scripts/chat_sft.py:176-187](). Padding positions have their targets masked with `-1` (the `ignore_index` for cross-entropy loss) [scripts/chat_sft.py:231]().

### Data Loader Entity Mapping
```mermaid
graph LR
    subgraph "Code_Entities"
        SFT_GEN["sft_data_generator_bos_bestfit"]
        RENDER_FUNC["tokenizer.render_conversation"]
        MIX_CLASS["TaskMixture"]
    end
    
    subgraph "Natural_Language_Concepts"
        CONV["Chat Conversation"]
        PACKING["Token Packing"]
        MASKING["Loss Masking"]
    end
    
    CONV -- "Processed by" --> MIX_CLASS
    MIX_CLASS -- "Formatted by" --> RENDER_FUNC
    RENDER_FUNC -- "Packed by" --> SFT_GEN
    SFT_GEN -- "Implements" --> PACKING
    SFT_GEN -- "Applies" --> MASKING
```
**Sources**: [scripts/chat_sft.py:127-234](), [scripts/chat_sft.py:228-231]()

## Training and Optimization

The SFT script [`scripts/chat_sft.py`](scripts/chat_sft.py:1-401)() inherits hyperparameters from the pretrained base model metadata [scripts/chat_sft.py:97-115](). It uses the hybrid `MuonAdamW` optimizer, often warm-starting the optimizer state from the base checkpoint via `load_optimizer_state` [scripts/chat_sft.py:21]().

The learning rate follows a specific schedule for SFT, typically involving a constant phase followed by a linear warmdown to zero [scripts/chat_sft.py:240-242]().

For details on the script architecture and hyperparameter inheritance, see [SFT Training Script](#7.1).

## ChatCORE Evaluation

During SFT, the model is evaluated using the `ChatCORE` metric via `run_chat_eval` [scripts/chat_sft.py:26](). This differs from the base `CORE` metric by evaluating the model's performance in a conversational context across categorical and generative tasks.

Evaluation occurs periodically as defined by `--chatcore-every` [scripts/chat_sft.py:61](). For details on how ChatCORE scores are calculated and centered, see [ChatCORE Evaluation](#7.3).

## Comparison: Base Training vs SFT

| Aspect | Base Training | SFT Training |
|--------|---------------|--------------|
| **Primary Script** | `scripts/base_train.py` | `scripts/chat_sft.py` [scripts/chat_sft.py:1]() |
| **Data Strategy** | Best-fit with cropping | Best-fit with padding [scripts/chat_sft.py:176-187]() |
| **Loss Masking** | None (predict all) | Mask padding tokens [scripts/chat_sft.py:231]() |
| **Optimizer State** | Initialized from scratch | Often warm-started [scripts/chat_sft.py:43]() |
| **LR Schedule** | 3-phase (Warmup/Const/Down) | 2-phase (Const/Warmdown) [scripts/chat_sft.py:240-242]() |
| **Evaluation** | CORE (Base) | ChatCORE [scripts/chat_sft.py:61]() |

**Sources**: [scripts/chat_sft.py:1-401](), [scripts/chat_sft.py:127-234]()

---

# Page: SFT Training Script

# SFT Training Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_sft.py](scripts/chat_sft.py)

</details>



## Purpose and Scope

The `chat_sft.py` script at [scripts/chat_sft.py]() converts a pretrained base language model into a conversational chat model through supervised fine-tuning (SFT) on structured dialogue datasets. The script loads a base checkpoint, continues training on conversation data with loss masking, and produces a model capable of following chat formats with system/user/assistant roles and tool use (including calculator functionality).

The training duration is approximately 30 minutes on 8xH100 GPUs for a full epoch over the task mixture. For task composition details, see **7.2 Task Mixture and Data Sources**. For the ChatCORE evaluation metric, see **7.3 ChatCORE Evaluation**.

**Sources:** [scripts/chat_sft.py:1-10](), [scripts/chat_sft.py:28-34]()

---

## Script Architecture and Entry Point

The script can be executed in two modes:

1. **Single-process mode** (CPU/single GPU): `python -m scripts.chat_sft` [scripts/chat_sft.py:5]()
2. **Distributed mode** (multi-GPU): `torchrun --standalone --nproc_per_node=8 -m scripts.chat_sft -- --device-batch-size=16` [scripts/chat_sft.py:9]()

The script follows a structure designed to inherit state from base training while adapting to conversational data:

### SFT Training Flow
```mermaid
graph TB
    START["Entry Point:<br/>scripts.chat_sft.py"]
    INIT["compute_init()<br/>DDP setup + device"]
    LOAD["load_model('base', device,<br/>phase='train')"]
    INHERIT["Inherit hyperparams<br/>from meta dict"]
    OPTIM["model.setup_optimizer()<br/>Optional load_optimizer_state()"]
    DATA["sft_data_generator_bos_bestfit()<br/>TaskMixture data"]
    LOOP["Training loop:<br/>while not last_step"]
    EVAL["evaluate_bpb() +<br/>run_chat_eval()"]
    SAVE["save_checkpoint()<br/>chatsft_checkpoints/"]
    
    START --> INIT
    INIT --> LOAD
    LOAD --> INHERIT
    INHERIT --> OPTIM
    OPTIM --> DATA
    DATA --> LOOP
    LOOP --> EVAL
    LOOP --> SAVE
    EVAL --> LOOP
```

**Sources:** [scripts/chat_sft.py:72-94](), [scripts/chat_sft.py:118-151](), [scripts/chat_sft.py:183-200](), [scripts/chat_sft.py:314-422]()

---

## Command-Line Interface

The script accepts arguments organized into several categories:

### Logging and Runtime
| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--run` | str | `"dummy"` | wandb run name [scripts/chat_sft.py:37]() |
| `--device-type` | str | `""` | `cuda|cpu|mps` (empty = autodetect) [scripts/chat_sft.py:39]() |

### Model Loading and Horizon
| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model-tag` | str | `None` | model tag to load from [scripts/chat_sft.py:41]() |
| `--model-step` | int | `None` | model step to load from [scripts/chat_sft.py:42]() |
| `--load-optimizer` | int | `1` | warm-start optimizer (0=no, 1=yes) [scripts/chat_sft.py:43]() |
| `--num-iterations` | int | `-1` | steps (-1 = full epoch) [scripts/chat_sft.py:45]() |

### Optimization (Defaults Inherited)
| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--init-lr-frac` | float | `0.8` | initial LR as fraction of base LR [scripts/chat_sft.py:54]() |
| `--warmup-ratio` | float | `0.0` | ratio of iterations for LR warmup [scripts/chat_sft.py:55]() |
| `--warmdown-ratio` | float | `0.5` | ratio of iterations for LR warmdown [scripts/chat_sft.py:56]() |

**Sources:** [scripts/chat_sft.py:35-68]()

---

## Model Loading and Hyperparameter Inheritance

### Loading the Pretrained Base Model
The script uses `load_model` (which wraps `load_model_from_dir` in [nanochat/checkpoint_manager.py:148-165]()) to retrieve the base weights and metadata.

```python
model, tokenizer, meta = load_model("base", device, phase="train", model_tag=args.model_tag, step=args.model_step)
```

**Sources:** [scripts/chat_sft.py:94](), [nanochat/checkpoint_manager.py:148-165]()

### Hyperparameter Inheritance Logic
SFT inherits key hyperparameters from the base checkpoint when not explicitly overridden by CLI arguments.

### Inheritance Mapping
```mermaid
graph TD
    subgraph "Inheritance Logic [scripts/chat_sft.py:98-116]"
    ARG["CLI Argument<br/>(e.g. --matrix-lr)"]
    PRETRAIN["Pretrained Value<br/>(meta['user_config'])"]
    FALLBACK["Hardcoded Fallback"]
    
    CHECK1{"CLI arg<br/>is None?"}
    CHECK2{"Pretrain value<br/>exists?"}
    
    ARG --> CHECK1
    CHECK1 -->|No| USE_ARG["Use CLI override"]
    CHECK1 -->|Yes| CHECK2
    CHECK2 -->|Yes| USE_PRETRAIN["Use base value"]
    CHECK2 -->|No| USE_FALLBACK["Use fallback"]
    end
```

The inherited parameters include `max_seq_len`, `device_batch_size`, `total_batch_size`, `embedding_lr`, `unembedding_lr`, and `matrix_lr`.

**Sources:** [scripts/chat_sft.py:98-116]()

---

## Optimizer Configuration

### Optimizer Warm-Start
When `--load-optimizer=1` (default), the script loads optimizer state from the base checkpoint to warm-start momentum buffers via `load_optimizer_state` [nanochat/checkpoint_manager.py:167-168]().

**Critical Step:** After `optimizer.load_state_dict()`, the script restores the fresh SFT learning rates because `load_state_dict` overwrites the `lr` values with the near-zero values from the end of base training.

```python
if args.load_optimizer:
    optimizer_data = load_optimizer_state("base", device, rank=ddp_rank, model_tag=args.model_tag, step=args.model_step)
    if optimizer_data is not None:
        base_lrs = [group['lr'] for group in optimizer.param_groups]
        optimizer.load_state_dict(optimizer_data)
        for group, base_lr in zip(optimizer.param_groups, base_lrs):
            group['lr'] = base_lr
```

**Sources:** [scripts/chat_sft.py:140-151](), [nanochat/checkpoint_manager.py:167-168]()

### Learning Rate and Momentum Schedules
SFT uses a progress-based LR schedule (0.0 → 1.0) calculated by `get_lr_multiplier(progress)`.

- **LR Schedule:** Defaults to a constant phase followed by a linear warmdown over the second half of training (`warmdown_ratio=0.5`). [scripts/chat_sft.py:56](), [scripts/chat_sft.py:314-321]()
- **Muon Momentum:** Ramped from 0.85 to 0.95 over the first 300 steps via `get_muon_momentum(step)`. [scripts/chat_sft.py:324-327]()

---

## Data Pipeline: BOS-Aligned Bestfit with Padding

### SFT Data Generator Architecture
The generator `sft_data_generator_bos_bestfit()` implements a packing algorithm that prioritizes conversation integrity.

```mermaid
flowchart TD
    subgraph "Data Generator [scripts/chat_sft.py:183-311]"
    BUFFER["Conversation buffer<br/>(100 conversations)"]
    PACK_START["Start new row"]
    BESTFIT["Find largest conv<br/>that fits remaining space"]
    FOUND{"Found?"}
    APPEND["Append conversation<br/>to row"]
    PAD["Pad remainder with BOS<br/>(instead of cropping)"]
    MASK["Mask padding and<br/>prompts in targets"]
    
    BUFFER --> PACK_START
    PACK_START --> BESTFIT
    BESTFIT --> FOUND
    FOUND -->|Yes| APPEND
    FOUND -->|No| PAD
    APPEND --> BESTFIT
    PAD --> MASK
    end
```

**Key Difference from Base:** Unlike the base loader which crops long sequences, the SFT loader uses **padding** when no conversation in the buffer fits the remaining row capacity. This ensures conversations are never truncated. [scripts/chat_sft.py:252-260]()

### Target Masking
Two types of masking are applied to `targets`:
1. **Prompt Masking:** User prompts and system instructions are masked (set to -1) so the model only learns to predict assistant responses. [scripts/chat_sft.py:295-298]()
2. **Padding Masking:** Trailing BOS tokens used for padding are masked. [scripts/chat_sft.py:300-303]()

**Sources:** [scripts/chat_sft.py:183-311]()

---

## Training Loop and Evaluation

### Main Training Iteration
The training loop manages gradient accumulation, forward/backward passes, and periodic evaluation.

1. **Gradient Accumulation:** Calculated as `args.total_batch_size // world_tokens_per_fwdbwd`. [scripts/chat_sft.py:124]()
2. **Evaluation:** Periodic validation BPB and ChatCORE metrics. [scripts/chat_sft.py:347-396]()
3. **Checkpointing:** Final model, optimizer state, and metadata are saved to `chatsft_checkpoints/` via `save_checkpoint` [nanochat/checkpoint_manager.py:41-58]().

### Evaluation Metrics
- **Validation BPB:** Bits-per-byte on the SFT task mixture validation split. [scripts/chat_sft.py:354]()
- **ChatCORE:** A suite of tasks (ARC-Easy, ARC-Challenge, MMLU, GSM8K, HumanEval, SpellingBee) evaluated using `run_chat_eval`. [scripts/chat_sft.py:366-385]()

**Sources:** [scripts/chat_sft.py:314-474](), [nanochat/checkpoint_manager.py:41-58]()

---

## Memory Management

The script implements aggressive garbage collection to prevent stalls during the training loop:
- **Step 1:** `gc.collect()`, `gc.freeze()`, and `gc.disable()`. [scripts/chat_sft.py:492-495]()
- **Periodic:** Manual `gc.collect()` every 5000 steps. [scripts/chat_sft.py:496-497]()

**Sources:** [scripts/chat_sft.py:492-497]()

---

# Page: Task Mixture and Data Sources

# Task Mixture and Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_sft.py](scripts/chat_sft.py)
- [tasks/common.py](tasks/common.py)
- [tasks/gsm8k.py](tasks/gsm8k.py)
- [tasks/mmlu.py](tasks/mmlu.py)
- [tasks/smoltalk.py](tasks/smoltalk.py)

</details>



This document describes the composition of training and validation datasets used during Supervised Fine-Tuning (SFT). The SFT phase trains a base pretrained model to follow conversational patterns and perform specific tasks through a carefully balanced mixture of datasets.

For information about the SFT training loop and optimizer warm-starting, see `scripts/chat_sft.py` [scripts/chat_sft.py:1-10](). For details about the BOS-aligned best-fit packing algorithm and loss masking, see `scripts/chat_sft.py:187-305]().

## Task Mixture Overview

The SFT training dataset is assembled from multiple task sources, each contributing specific capabilities to the model. The mixture is constructed using the `TaskMixture` class in `tasks/common.py`, which concatenates individual task datasets and handles multi-epoch sampling for smaller datasets via a deterministic shuffle of all `(task_idx, local_idx)` pairs [tasks/common.py:129-148]().

### Task Mixture Composition (Training)

The total training mixture is defined in `scripts/chat_sft.py` and contains approximately **1.16M rows** with default settings (`--mmlu-epochs=3`, `--gsm8k-epochs=4`) [scripts/chat_sft.py:65-66]().

```mermaid
graph TB
    TM["TaskMixture (tasks/common.py:129)"]
    
    ST["SmolTalk (tasks/smoltalk.py:9)<br/>split='train'<br/>460K rows"]
    ID1["IdentityConversations<br/>identity_conversations.jsonl<br/>2 Epochs"]
    
    MMLU1["MMLU (tasks/mmlu.py:8)<br/>subset='all'<br/>3 Epochs"]
    
    GSM1["GSM8K (tasks/gsm8k.py:36)<br/>subset='main'<br/>4 Epochs"]
    
    SS["SimpleSpelling<br/>(tasks/spellingbee.py:205)"]
    SB["SpellingBee<br/>(tasks/spellingbee.py:115)"]
    
    TM --> ST
    TM --> ID1
    TM --> MMLU1
    TM --> GSM1
    TM --> SS
    TM --> SB
```

**Sources:** [scripts/chat_sft.py:164-175](), [tasks/common.py:129-162](), [scripts/chat_sft.py:65-66]()

The composition includes:
- **SmolTalk**: 460K rows of general conversation [tasks/smoltalk.py:10]().
- **Identity conversations**: 2K rows (2 epochs) teaching model persona [scripts/chat_sft.py:167-168]().
- **MMLU**: ~300K rows (3 epochs) for general knowledge [scripts/chat_sft.py:169]().
- **GSM8K**: ~32K rows (4 epochs) for math and tool use [scripts/chat_sft.py:170]().
- **SimpleSpelling**: 200K rows for character-level awareness [scripts/chat_sft.py:171]().
- **SpellingBee**: 80K rows for counting and reasoning [scripts/chat_sft.py:172]().

## Individual Data Sources

### SmolTalk

`SmolTalk` provides general conversational data. It uses the "smol" version of the HuggingFace dataset, appropriate for smaller models [tasks/smoltalk.py:3-5](). The implementation ensures that `user` and `assistant` roles alternate correctly throughout the conversation [tasks/smoltalk.py:35-38]().

| Property | Value |
|----------|-------|
| Task Class | `tasks.smoltalk.SmolTalk` [tasks/smoltalk.py:9]() |
| Training Split | `split="train"` [tasks/smoltalk.py:14]() |
| Purpose | General conversation ability |

**Sources:** [tasks/smoltalk.py:9-45](), [scripts/chat_sft.py:166]()

### MMLU (Massive Multitask Language Understanding)

MMLU teaches the model to answer multiple-choice questions across 57 academic subjects [tasks/mmlu.py:11](). The task uses `render_mc` to format questions with letters (A, B, C, D) [tasks/mmlu.py:36-37](). It uses `load_hub_dataset` to pull data from the HuggingFace Hub [tasks/mmlu.py:19]().

| Property | Value |
|----------|-------|
| Task Class | `tasks.mmlu.MMLU` [tasks/mmlu.py:8]() |
| Training Subset | `subset="all"` [tasks/mmlu.py:15]() |
| Default Epochs | 3 (configurable via `--mmlu-epochs`) [scripts/chat_sft.py:65]() |

**Sources:** [tasks/mmlu.py:8-55](), [scripts/chat_sft.py:65](), [tasks/common.py:45-82]()

### GSM8K (Grade School Math 8K)

GSM8K teaches mathematical reasoning and calculator tool use [tasks/gsm8k.py:1-15](). The task implementation parses tool calls inside `<< >>` tags into structured message parts containing `python` and `python_output` types [tasks/gsm8k.py:58-75]().

| Property | Value |
|----------|-------|
| Task Class | `tasks.gsm8k.GSM8K` [tasks/gsm8k.py:36]() |
| Training Subset | `subset="main"` [tasks/gsm8k.py:40]() |
| Default Epochs | 4 (configurable via `--gsm8k-epochs`) [scripts/chat_sft.py:66]() |

**Sources:** [tasks/gsm8k.py:36-84](), [scripts/chat_sft.py:66]()

### Spelling Tasks

These synthetic tasks address character-level manipulation difficulties inherent in subword tokenization.
*   **SimpleSpelling**: Basic spelling of words [tasks/spellingbee.py:205]().
*   **SpellingBee**: Advanced counting and spelling that utilizes Python tool calls to model reasoning [tasks/spellingbee.py:115]().

**Sources:** [tasks/spellingbee.py:115](), [tasks/spellingbee.py:205](), [scripts/chat_sft.py:171-172]()

## Task Instantiation and Code Flow

The following diagram bridges the high-level task concepts to the specific code entities that manage data flow from raw sources to the training loop.

### Data Source to DataLoader Flow

```mermaid
graph LR
    subgraph "Task_Sources [tasks/]"
        ST_CLS["SmolTalk (tasks/smoltalk.py:9)"]
        MMLU_CLS["MMLU (tasks/mmlu.py:8)"]
        GSM_CLS["GSM8K (tasks/gsm8k.py:36)"]
        SS_CLS["SimpleSpelling (tasks/spellingbee.py:205)"]
        SB_CLS["SpellingBee (tasks/spellingbee.py:115)"]
    end
    
    subgraph "Mixture_Assembly [scripts/chat_sft.py]"
        TRAIN_TASKS["train_tasks (list)"]
        TM_CLS["TaskMixture (tasks/common.py:129)"]
        TRAIN_DS["train_dataset"]
    end
    
    subgraph "Data_Generation [scripts/chat_sft.py]"
        GEN["sft_data_generator_bos_bestfit (scripts/chat_sft.py:187)"]
        TRAIN_LOADER["train_loader (generator)"]
    end
    
    ST_CLS --> TRAIN_TASKS
    MMLU_CLS --> TRAIN_TASKS
    GSM_CLS --> TRAIN_TASKS
    SS_CLS --> TRAIN_TASKS
    SB_CLS --> TRAIN_TASKS
    
    TRAIN_TASKS --> TM_CLS
    TM_CLS --> TRAIN_DS
    
    TRAIN_DS --> GEN
    GEN --> TRAIN_LOADER
```

**Sources:** [scripts/chat_sft.py:28-31](), [scripts/chat_sft.py:164-175](), [scripts/chat_sft.py:187](), [scripts/chat_sft.py:307]()

## Validation Dataset Composition

The validation dataset mirrors the training mixture but uses test splits and applies proportional limiting to maintain balance during evaluation [scripts/chat_sft.py:176-180]().

```mermaid
graph TB
    VAL_DS["val_dataset (TaskMixture)"]
    
    ST_VAL["SmolTalk (tasks/smoltalk.py:9)<br/>split='test'"]
    MMLU_VAL["MMLU (tasks/mmlu.py:8)<br/>split='test'<br/>stop=5200"]
    GSM_VAL["GSM8K (tasks/gsm8k.py:36)<br/>split='test'<br/>stop=420"]
    
    VAL_DS --> ST_VAL
    VAL_DS --> MMLU_VAL
    VAL_DS --> GSM_VAL
```

**Sources:** [scripts/chat_sft.py:176-180]()

## BOS-Aligned Best-Fit Packing for SFT

Unlike base pretraining which uses document-level packing with cropping, the SFT dataloader uses a **BOS-aligned best-fit with padding** strategy implemented in `sft_data_generator_bos_bestfit` [scripts/chat_sft.py:187-305](). This ensures that every sequence in a batch starts with the `<|begin_of_text|>` token.

### SFT Packing Algorithm

```mermaid
graph TB
    START["Start row (empty)"]
    BUFFER["conv_buffer (size=100) (scripts/chat_sft.py:231)"]
    FIND["Find largest conversation<br/>that fits in remaining space"]
    FIT{"Conversation found?"}
    PACK["Append conversation<br/>(extend row, mask_row)"]
    PAD["Pad remainder with BOS<br/>mask as ignore_index"]
    FULL{"Row full?"}
    CONSUME["consumed += world_size"]
    TARGETS["Build targets tensor<br/>Apply loss mask (scripts/chat_sft.py:292)"]
    
    START --> FIND
    FIND --> FIT
    FIT -->|"Yes"| PACK
    FIT -->|"No"| PAD
    PACK --> CONSUME
    CONSUME --> FULL
    FULL -->|"No"| FIND
    FULL -->|"Yes"| TARGETS
    PAD --> FULL
```

**Sources:** [scripts/chat_sft.py:187-305](), [scripts/chat_sft.py:231](), [scripts/chat_sft.py:292]()

### Loss Masking Strategy

The SFT dataloader applies a loss masking strategy to ensure the model only learns to predict the assistant's responses and not the user's prompts or padding tokens [scripts/chat_sft.py:292-303]().

1.  **Assistant Masking**: Tokens corresponding to user messages or system prompts are masked out of the loss calculation.
2.  **Padding Masking**: Any positions beyond the packed content length are set to `-1` (the `ignore_index` for cross-entropy loss) [scripts/chat_sft.py:295]().

**Sources:** [scripts/chat_sft.py:292-303]()

## Configuration and CLI Arguments

The task mixture can be customized via command-line arguments in `scripts/chat_sft.py`:

| Argument | Default | Description |
|----------|---------|-------------|
| `--mmlu-epochs` | 3 | Number of MMLU epochs in mixture [scripts/chat_sft.py:65]() |
| `--gsm8k-epochs` | 4 | Number of GSM8K epochs in mixture [scripts/chat_sft.py:66]() |
| `--num-iterations` | -1 | Number of optimization steps (-1 = full epoch) [scripts/chat_sft.py:45]() |

**Sources:** [scripts/chat_sft.py:45-68]()

---

# Page: ChatCORE Evaluation

# ChatCORE Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_eval.py](scripts/chat_eval.py)
- [scripts/chat_sft.py](scripts/chat_sft.py)

</details>



## Purpose and Scope

This document describes the **ChatCORE evaluation metric**, a 6-task benchmark used to assess chat model capabilities after supervised fine-tuning (SFT). ChatCORE measures performance across diverse domains including reasoning, math, coding, and spelling through a centered scoring approach that normalizes against random baseline performance.

For evaluation of base (non-chat) models before SFT, see [CORE Score and Validation Metrics](). For details on the SFT training process that uses ChatCORE, see [SFT Training Script]().

**Sources:** [scripts/chat_sft.py:26-34](), [scripts/chat_sft.py:348-383]()

---

## Overview

ChatCORE is implemented as part of the SFT training pipeline and evaluates chat models on six distinct tasks that span multiple capability dimensions. Unlike CORE (which uses 22 tasks for base model evaluation), ChatCORE focuses on a smaller set of tasks specifically relevant to chat model performance.

The metric produces a centered score ranging from 0 (random baseline) to 1 (perfect performance) by normalizing raw accuracies against task-specific random baselines. This centering allows meaningful comparison across tasks with different difficulty levels and answer formats.

**Sources:** [scripts/chat_sft.py:348-383]()

---

## Task Composition

ChatCORE evaluates six tasks divided into two categories:

### Task Taxonomy

| Task | Type | Domain | Baseline | Description |
|------|------|--------|----------|-------------|
| **ARC-Easy** | Categorical | Science Reasoning | 0.25 | Elementary-level science questions with 4 choices |
| **ARC-Challenge** | Categorical | Science Reasoning | 0.25 | Challenging science questions with 4 choices |
| **MMLU** | Categorical | General Knowledge | 0.25 | Massive Multitask Language Understanding with 4 choices |
| **GSM8K** | Generative | Math Reasoning | 0.0 | Grade school math word problems |
| **HumanEval** | Generative | Code Generation | 0.0 | Python function synthesis from docstrings |
| **SpellingBee** | Generative | Spelling | 0.0 | Character counting tasks (e.g., count 'r' in "strawberry") |

**Categorical tasks** use multiple-choice format where the model selects from 4 options (random baseline = 0.25). **Generative tasks** require producing free-form text that matches an exact answer (random baseline ≈ 0.0).

**Sources:** [scripts/chat_sft.py:354-359](), [scripts/chat_eval.py:20-24]()

---

## Task Evaluation Flow

The following diagram illustrates the flow from the `scripts/chat_sft.py` training loop through the evaluation logic in `scripts/chat_eval.py`.

```mermaid
graph TB
    SFT["SFT Training Loop<br/>(scripts/chat_sft.py)"]
    
    subgraph "Evaluation Trigger"
        CHECK{"Step % chatcore_every == 0<br/>OR last_step?"}
        EVAL_START["Set model.eval()<br/>Create Engine instance"]
    end
    
    subgraph "Task Execution"
        ARC_E["run_chat_eval()<br/>Task: ARC-Easy<br/>limit: chatcore_max_cat"]
        ARC_C["run_chat_eval()<br/>Task: ARC-Challenge<br/>limit: chatcore_max_cat"]
        MMLU["run_chat_eval()<br/>Task: MMLU<br/>limit: chatcore_max_cat"]
        GSM8K["run_chat_eval()<br/>Task: GSM8K<br/>limit: chatcore_max_sample"]
        HUMAN["run_chat_eval()<br/>Task: HumanEval<br/>limit: chatcore_max_sample"]
        SPELL["run_chat_eval()<br/>Task: SpellingBee<br/>limit: chatcore_max_sample"]
    end
    
    subgraph "Score Computation"
        RAW["Raw Accuracies<br/>task_results dict"]
        CENTER["Centered Scoring<br/>(acc - baseline) / (1 - baseline)"]
        CHATCORE["ChatCORE<br/>Mean of all 6 tasks"]
        CHATCORE_CAT["ChatCORE_cat<br/>Mean of 3 categorical tasks"]
    end
    
    subgraph "Logging"
        WANDB["wandb.log()<br/>chatcore_metric<br/>chatcore_cat<br/>chatcore/task_name"]
        TRAIN_RESUME["Set model.train()<br/>Resume training"]
    end
    
    SFT --> CHECK
    CHECK -->|"Yes"| EVAL_START
    EVAL_START --> ARC_E
    EVAL_START --> ARC_C
    EVAL_START --> MMLU
    EVAL_START --> GSM8K
    EVAL_START --> HUMAN
    EVAL_START --> SPELL
    
    ARC_E --> RAW
    ARC_C --> RAW
    MMLU --> RAW
    GSM8K --> RAW
    HUMAN --> RAW
    SPELL --> RAW
    
    RAW --> CENTER
    CENTER --> CHATCORE
    CENTER --> CHATCORE_CAT
    
    CHATCORE --> WANDB
    CHATCORE_CAT --> WANDB
    WANDB --> TRAIN_RESUME
    TRAIN_RESUME --> SFT
```

**Sources:** [scripts/chat_sft.py:348-383](), [scripts/chat_eval.py:157-200]()

---

## Centered Scoring Methodology

ChatCORE uses **centered scoring** to normalize task performance relative to random baseline and perfect performance. For each task, the centered score is computed as:

```
centered_score = (accuracy - baseline_accuracy) / (1.0 - baseline_accuracy)
```

Where:
- `accuracy`: Raw accuracy on the task (0 to 1)
- `baseline_accuracy`: Expected performance of random guessing
- `centered_score`: Normalized score (0 to 1)

### Interpretation

- **0.0**: Performance equivalent to random guessing
- **0.5**: Halfway between random and perfect
- **1.0**: Perfect accuracy

### Aggregation

Two aggregate metrics are computed:

1. **ChatCORE**: Mean of centered scores across all 6 tasks
2. **ChatCORE_cat**: Mean of centered scores across only the 3 categorical tasks (ARC-Easy, ARC-Challenge, MMLU)

The formula for ChatCORE is:

```python
chatcore = sum((task_results[t] - baseline_accuracies[t]) / (1.0 - baseline_accuracies[t]) 
               for t in all_tasks) / len(all_tasks)
```

**Sources:** [scripts/chat_sft.py:369-374]()

---

## Implementation in Training Loop

### Evaluation Trigger

ChatCORE evaluation is triggered periodically during SFT training based on two conditions:

1. **Periodic evaluation**: Every `chatcore_every` steps (default: 200)
2. **Final evaluation**: On the last training step (`last_step == True`)

```python
if args.chatcore_every > 0 and (last_step or (step > 0 and step % args.chatcore_every == 0)):
    # Run ChatCORE evaluation
```

**Sources:** [scripts/chat_sft.py:63](), [scripts/chat_sft.py:351]()

### Evaluation Execution

The sequence below details how `scripts/chat_eval.py` interacts with the model and the `Engine` class.

```mermaid
sequenceDiagram
    participant TL as "Training Loop (scripts/chat_sft.py)"
    participant M as "GPT Model (nanochat/model.py)"
    participant E as "Engine (nanochat/engine.py)"
    participant CE as "run_chat_eval (scripts/chat_eval.py)"
    participant T as "Task Dataset (tasks/)"
    
    TL->>M: model.eval()
    TL->>E: Engine(orig_model, tokenizer)
    
    loop For each task
        TL->>CE: run_chat_eval(task_name, model, tokenizer, engine)
        CE->>T: Load task dataset
        alt Generative Task
            CE->>E: generate_batch(encoded_prompt)
            E->>M: Forward passes with KV cache
            M-->>E: Predictions
            CE->>T: task_object.evaluate(conv, completion)
        else Categorical Task
            CE->>M: forward(prompt_ids)
            M-->>CE: Logits
            CE->>CE: Focus logits on letter_ids
            CE->>T: task_object.evaluate(conv, predicted_letter)
        end
        CE-->>TL: Task accuracy
    end
    
    TL->>TL: Compute centered scores
    TL->>TL: Compute ChatCORE & ChatCORE_cat
    TL->>TL: wandb.log(metrics)
    TL->>M: model.train()
```

The evaluation uses the **original uncompiled model** (`orig_model`) because evaluation inputs vary in shape, which is incompatible with compiled models:

```python
model.eval()
engine = Engine(orig_model, tokenizer)
```

**Sources:** [scripts/chat_sft.py:352-353](), [scripts/chat_eval.py:44-55](), [scripts/chat_eval.py:115-138]()

### Task Execution

Each task is evaluated independently with configurable problem limits:

```python
all_tasks = ['ARC-Easy', 'ARC-Challenge', 'MMLU', 'GSM8K', 'HumanEval', 'SpellingBee']
categorical_tasks = {'ARC-Easy', 'ARC-Challenge', 'MMLU'}

for task_name in all_tasks:
    limit = args.chatcore_max_cat if task_name in categorical_tasks else args.chatcore_max_sample
    max_problems = None if limit < 0 else limit  # -1 means no limit
    with autocast_ctx:
        acc = run_chat_eval(task_name, orig_model, tokenizer, engine,
                           batch_size=args.device_batch_size, max_problems=max_problems)
    task_results[task_name] = acc
```

**Sources:** [scripts/chat_sft.py:354-368]()

---

## Configuration Options

ChatCORE evaluation behavior is controlled by command-line arguments:

### Evaluation Frequency

```bash
--chatcore-every N
```

Evaluate ChatCORE every N steps. Default: `200`. Set to `-1` to disable.

**Sources:** [scripts/chat_sft.py:63]()

### Problem Limits

```bash
--chatcore-max-cat N
--chatcore-max-sample N
```

- `--chatcore-max-cat`: Maximum problems per **categorical** task (ARC-Easy, ARC-Challenge, MMLU). Default: `-1` (no limit)
- `--chatcore-max-sample`: Maximum problems per **generative** task (GSM8K, HumanEval, SpellingBee). Default: `24`

Setting limits reduces evaluation time at the cost of statistical precision. For fast iteration during development, use small limits (e.g., `--chatcore-max-sample=10`). For final evaluation, use `-1` for no limit.

**Sources:** [scripts/chat_sft.py:64-65]()

---

## Baseline Accuracies

Baseline accuracies represent expected random performance:

```python
baseline_accuracies = {
    'ARC-Easy': 0.25,       # 4-choice multiple choice
    'ARC-Challenge': 0.25,  # 4-choice multiple choice  
    'MMLU': 0.25,           # 4-choice multiple choice
    'GSM8K': 0.0,           # Generative (exact match required)
    'HumanEval': 0.0,       # Generative (code execution required)
    'SpellingBee': 0.0,     # Generative (exact numerical match)
}
```

For categorical tasks, the baseline is 0.25 (1/4 chance of random guess). For generative tasks, the baseline is effectively 0.0 since random text almost never produces the correct answer.

**Sources:** [scripts/chat_sft.py:356-360]()

---

## Logging and Monitoring

### WandB Integration

ChatCORE results are logged to Weights & Biases with the following keys:

```python
wandb_run.log({
    "step": step,
    "total_training_flops": flops_so_far,
    "chatcore_metric": chatcore,           # Overall ChatCORE
    "chatcore_cat": chatcore_cat,          # Categorical-only ChatCORE
    **{f"chatcore/{task_name}": acc        # Individual task accuracies
       for task_name, acc in task_results.items()},
})
```

This creates the following metrics in WandB:
- `chatcore_metric`: Aggregate score (all 6 tasks)
- `chatcore_cat`: Categorical subset score (3 tasks)
- `chatcore/ARC-Easy`, `chatcore/ARC-Challenge`, etc.: Per-task raw accuracies

**Sources:** [scripts/chat_sft.py:375-381]()

### Console Output

Progress is printed to console for each task via `run_chat_eval` which handles rank-aware logging and result aggregation across ranks using `dist.all_reduce`.

**Sources:** [scripts/chat_eval.py:63](), [scripts/chat_eval.py:72-75](), [scripts/chat_eval.py:147-150](), [scripts/chat_sft.py:374]()

---

## Comparison with CORE Metric

ChatCORE differs from the base model CORE metric in several key ways:

| Aspect | CORE (Base Models) | ChatCORE (Chat Models) |
|--------|-------------------|------------------------|
| **Number of tasks** | 22 tasks | 6 tasks |
| **Purpose** | Measure base language modeling capability | Measure chat-specific capabilities |
| **Task selection** | Broad coverage from DCLM paper | Focused on reasoning, math, code, spelling |
| **Evaluation context** | During base pretraining | During/after SFT |
| **Threshold** | 0.256525 (GPT-2 level) | No specific threshold |
| **Input format** | Raw text completion | Conversational format with system/user/assistant roles |

Both metrics use centered scoring to normalize against random baseline, but CORE is used to gate progression to SFT (must exceed GPT-2 threshold), while ChatCORE tracks incremental improvements during fine-tuning.

**Sources:** [scripts/chat_sft.py:348-383](), [scripts/chat_eval.py:157-200](), [nanochat/core_eval.py:1-7]()

---

## Code Entity Reference

### Key Functions and Classes

- **`run_chat_eval()`**: Main evaluation function defined in `scripts/chat_eval.py`.
  - Parameters: `task_name`, `model`, `tokenizer`, `engine`, `batch_size`, `max_problems`. [scripts/chat_eval.py:156-173]()
  - Routes to `run_generative_eval` [scripts/chat_eval.py:28-80]() or `run_categorical_eval` [scripts/chat_eval.py:87-152]() based on task type.

- **`Engine`**: Inference engine for generating model responses, defined in `nanochat/engine.py`.
  - Provides `generate_batch` [scripts/chat_eval.py:43-49]() which uses the KV cache for efficiency.

- **Task definitions**: Located in `tasks/` module.
  - `tasks.gsm8k.GSM8K` [scripts/chat_eval.py:23]()
  - `tasks.mmlu.MMLU` [scripts/chat_eval.py:21]()
  - `tasks.arc.ARC` [scripts/chat_eval.py:22]()
  - `tasks.humaneval.HumanEval` [scripts/chat_eval.py:20]()

### Variables

- `task_results`: Dictionary mapping task names to raw accuracies. [scripts/chat_sft.py:354]()
- `baseline_accuracies`: Dictionary of random baseline performance. [scripts/chat_sft.py:356-361]()
- `all_tasks`: List of 6 task names. [scripts/chat_sft.py:354]()
- `categorical_tasks`: Set of 3 categorical task names. [scripts/chat_sft.py:355]()
- `chatcore`: Overall ChatCORE score (0 to 1). [scripts/chat_sft.py:372]()
- `chatcore_cat`: Categorical subset ChatCORE score (0 to 1). [scripts/chat_sft.py:373]()

**Sources:** [scripts/chat_sft.py:354-374](), [scripts/chat_eval.py:1-24]()

---

# Page: Advanced Training Features

# Advanced Training Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/common.py](nanochat/common.py)
- [nanochat/flash_attention.py](nanochat/flash_attention.py)
- [nanochat/fp8.py](nanochat/fp8.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)
- [tests/test_attention_fallback.py](tests/test_attention_fallback.py)

</details>



This page documents specialized training techniques that enable efficient training at scale. These features are critical for the speedrun challenge: achieving GPT-2 capability in under 3 hours on 8xH100 GPUs. For the core training loop, see [Base Model Pretraining](#3). For optimizer details, see [Optimization System](#5).

## Overview

The advanced training system has three main components:

| Component | Purpose | Key Feature |
|-----------|---------|-------------|
| FP8 Training | Quantized matmuls on H100 | ~2x faster matmuls via `torch._scaled_mm` |
| Distributed Training | Multi-GPU synchronization | Linear scaling via NCCL and `torchrun` |
| Precision Management | Hardware-aware dtypes | `COMPUTE_DTYPE` auto-detection and fallback |

All features are optional but critical for competitive speedrun times. Training works on CPU/single GPU without them, but performance degrades significantly.

---

## 8.1 FP8 Training with torchao

FP8 (8-bit floating point) training uses lower-precision arithmetic for matrix multiplications while maintaining model weights and optimizer state in BF16/FP32. The implementation in `nanochat/fp8.py` is a minimal ~150 line alternative to `torchao`, focusing on tensorwise dynamic scaling [nanochat/fp8.py:1-7]().

### Implementation Logic
The system wraps the three matmuls of a standard `nn.Linear` layer (forward, grad_input, grad_weight) using a custom `torch.autograd.Function` named `_Float8Matmul` [nanochat/fp8.py:125-132](). It uses `float8_e4m3fn` for inputs/weights and `float8_e5m2` for gradients to balance precision and dynamic range [nanochat/fp8.py:24-30]().

**Code Entity Space to Natural Language Space**

```mermaid
graph TB
    subgraph "nanochat/fp8.py"
        F8L["[Float8Linear]"]
        F8M["[_Float8Matmul]"]
        TO8["[_to_fp8]"]
        SMM["torch._scaled_mm"]
    end

    subgraph "Training Logic"
        FWD["Forward Pass"]
        BWD["Backward Pass"]
        QUANT["Quantization"]
    end

    F8L -- "wraps nn.Linear" --> F8M
    F8M -- "calls during forward/backward" --> TO8
    TO8 -- "converts to" --> E4["float8_e4m3fn"]
    TO8 -- "converts to" --> E5["float8_e5m2"]
    F8M -- "executes kernel" --> SMM
    
    FWD -- "invokes" --> F8M
    BWD -- "invokes" --> F8M
    QUANT -- "handled by" --> TO8
```
**Sources:** [nanochat/fp8.py:1-70](), [nanochat/fp8.py:125-155]()

For implementation details on `Float8Linear` conversion and the `disable_fp8` context manager, see [FP8 Training with torchao](#8.1).

---

## 8.2 Distributed Training with DDP

PyTorch Distributed Data Parallel (DDP) enables training across multiple GPUs with gradient synchronization via NCCL. The system relies on `torchrun` to provide environment variables like `RANK`, `LOCAL_RANK`, and `WORLD_SIZE` [nanochat/common.py:151-160]().

### Initialization and Sync
The `compute_init` function handles the boilerplate of setting the local device and initializing the process group [nanochat/common.py:173-188](). It ensures that only the master rank (rank 0) performs certain operations like downloading data or printing banners [nanochat/common.py:117-121]().

**Distributed System Architecture**

```mermaid
graph TD
    subgraph "Process Rank 0 (Master)"
        M0["[GPT]"]
        DDP0["[DistributedDataParallel]"]
        L0["[print0]"]
    end

    subgraph "Process Rank N"
        MN["[GPT]"]
        DDPN["[DistributedDataParallel]"]
    end

    TR["torchrun"] -- "sets env vars" --> M0
    TR -- "sets env vars" --> MN
    
    DDP0 -- "NCCL All-Reduce" --> DDPN
    M0 -- "calls compute_init" --> DDP0
    
    L0 -- "checks RANK == 0" --> STDOUT["Console Output"]
```
**Sources:** [nanochat/common.py:117-121](), [nanochat/common.py:151-188]()

For details on process group setup and rank-aware logging, see [Distributed Training with DDP](#8.2).

---

## 8.3 Precision and Memory Management

The codebase uses an explicit `COMPUTE_DTYPE` system instead of standard `autocast`. This allows the model to adapt to hardware capabilities automatically by checking CUDA compute capabilities [nanochat/common.py:17-31]().

### Hardware-Specific Selection
- **Ampere+ (A100/H100):** Defaults to `torch.bfloat16` if capability is >= 8.0 [nanochat/common.py:25-26]().
- **Pre-Ampere (V100/T4):** Defaults to `torch.float32` unless forced via `NANOCHAT_DTYPE`, as `float16` training requires a `GradScaler` which is handled separately [nanochat/common.py:27-29]().

### Memory Optimizations
The system employs several low-level tricks to maximize throughput:
- **Unified Attention Interface:** The `flash_attn` module automatically switches between Flash Attention 3 (FA3) for H100/A100 and PyTorch SDPA for older hardware or CPU [nanochat/flash_attention.py:2-15](). It performs detection based on `torch.cuda.get_device_capability()` [nanochat/flash_attention.py:23-46]().
- **KV Cache Management:** For inference, the `Engine` class manages a pre-allocated `KVCache` to avoid repeated memory allocations during generation [scripts/infer_bench.py:44-50]().

**Precision Selection Logic**

| Condition | Selected Dtype | Mechanism |
|-----------|----------------|-----------|
| `NANOCHAT_DTYPE` set | User preference | `_DTYPE_MAP` lookup [nanochat/common.py:18-20]() |
| CUDA Capability >= 8.0 | `torch.bfloat16` | Native BF16 support [nanochat/common.py:25-26]() |
| CUDA Capability < 8.0 | `torch.float32` | Avoids underflow [nanochat/common.py:27-29]() |
| CPU / MPS | `torch.float32` | Standard fallback [nanochat/common.py:30-31]() |

**Sources:** [nanochat/common.py:17-31](), [nanochat/flash_attention.py:2-46](), [scripts/infer_bench.py:51-54]()

For details on the `GradScaler` for fp16 and memory buffer architecture, see [Precision and Memory Management](#8.3).

---

# Page: FP8 Training with torchao

# FP8 Training with torchao

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/flash_attention.py](nanochat/flash_attention.py)
- [nanochat/fp8.py](nanochat/fp8.py)
- [scripts/base_train.py](scripts/base_train.py)
- [tests/test_attention_fallback.py](tests/test_attention_fallback.py)

</details>



FP8 training accelerates `Linear` layer matrix multiplications on H100+ GPUs by using 8-bit floating-point tensor cores. This document describes nanochat's minimal FP8 implementation, which provides significant throughput speedups and memory savings while maintaining model capability.

---

## Overview

FP8 (8-bit floating point) uses specialized tensor cores (available on NVIDIA Hopper/H100+ and some Ada/Ampere architectures) to perform matrix multiplications approximately 2× faster than BF16. The trade-off is quantization overhead: computing scaling factors and casting tensors to and from FP8. 

nanochat implements FP8 training as a drop-in replacement for `nn.Linear` layers through the `Float8Linear` class. The implementation is intentionally minimal (~150 lines) compared to torchao's full-featured implementation (~2000 lines), supporting "tensorwise" dynamic scaling (one scalar scale per tensor).

**Sources:** [nanochat/fp8.py:1-70](), [scripts/base_train.py:46-48]()

---

## FP8 Data Types

FP8 training uses two different 8-bit floating-point formats, each optimized for different numerical characteristics:

| Format | Exponent Bits | Mantissa Bits | Range | Used For |
|--------|--------------|---------------|-------|----------|
| `float8_e4m3fn` | 4 | 3 | [-448, 448] | Forward pass (input, weight) |
| `float8_e5m2` | 5 | 2 | [-57344, 57344] | Backward pass (gradients) |

- **`float8_e4m3fn`**: Higher precision (more mantissa bits) for activations and weights where accuracy matters most. [nanochat/fp8.py:27-28]()
- **`float8_e5m2`**: Wider range (more exponent bits) for gradients which can have large dynamic range. [nanochat/fp8.py:29-30]()

**Sources:** [nanochat/fp8.py:24-31]()

---

## Architecture: Three FP8 GEMMs

A standard `Linear` layer performs one matmul in forward and two in backward. FP8 training wraps each of these three matmuls with quantization logic using a custom autograd function.

### Data Flow Diagram
"Natural Language Space" to "Code Entity Space" mapping for FP8 operations.

```mermaid
graph TD
    subgraph "Standard_Linear_Logic"
        INPUT["input [B, K]"]
        WEIGHT["weight [N, K]"]
        GO["grad_output [B, N]"]
    end
    
    subgraph "FP8_Primitives_(nanochat/fp8.py)"
        TO_FP8["_to_fp8() function"]
        SCALED_MM["torch._scaled_mm() kernel"]
    end

    INPUT --> TO_FP8
    WEIGHT --> TO_FP8
    GO --> TO_FP8

    subgraph "The_Three_GEMMs_(_Float8Matmul)"
        F["Forward: input @ weight.T"]
        BI["Backward Input: grad_output @ weight"]
        BW["Backward Weight: grad_output.T @ input"]
    end

    TO_FP8 --> F
    TO_FP8 --> BI
    TO_FP8 --> BW
    
    F --> SCALED_MM
    BI --> SCALED_MM
    BW --> SCALED_MM
```

**Float8Linear FP8 Wrapping:**
1. **Compute scale factor**: `scale = FP8_MAX / max(|tensor|)` via `_to_fp8`. [nanochat/fp8.py:91-97]()
2. **Quantize**: `fp8_tensor = clamp(tensor * scale, -FP8_MAX, FP8_MAX).to(fp8_dtype)`. [nanochat/fp8.py:101-103]()
3. **Matmul**: Call `torch._scaled_mm` (cuBLAS FP8 kernel). [nanochat/fp8.py:143-153]()
4. **Dequantize**: `_scaled_mm` handles this internally using the `inverse_scale`. [nanochat/fp8.py:106]()

**Sources:** [nanochat/fp8.py:8-22](), [nanochat/fp8.py:125-190]()

---

## Implementation: Float8Linear and Conversion

The system converts standard `nn.Linear` modules into `Float8Linear` modules that use the `_Float8Matmul` custom autograd function.

### System Architecture Diagram
Mapping conversion logic to code entities.

```mermaid
graph TB
    subgraph "Initialization_(scripts/base_train.py)"
        CLI["--fp8 flag"]
        FILTER["fp8_module_filter()"]
        CONV_CALL["convert_to_float8_training()"]
    end

    subgraph "Core_Logic_(nanochat/fp8.py)"
        F8L["class Float8Linear"]
        F8M["class _Float8Matmul(autograd.Function)"]
        FROM_F["Float8Linear.from_float()"]
    end

    CLI --> CONV_CALL
    FILTER --> CONV_CALL
    CONV_CALL --> FROM_F
    FROM_F --> F8L
    F8L --> F8M
```

### Key Components

**`Float8Linear` class** [nanochat/fp8.py:193-227]():
- Inherits from `nn.Linear`, overriding only the `forward()` method to use `_Float8Matmul`. [nanochat/fp8.py:196-213]()
- **Explicit Dtype Management**: Unlike previous versions relying on autocast, `Float8Linear.forward` now explicitly casts input to `COMPUTE_DTYPE`. [nanochat/fp8.py:99-100](), [dev/LOG.md:98-100]()
- `from_float()` class method converts existing `nn.Linear` layers by sharing weight/bias tensors. [nanochat/fp8.py:215-227]()

**`_Float8Matmul` autograd function** [nanochat/fp8.py:125-190]():
- Marked with `@torch._dynamo.allow_in_graph` to prevent `torch.compile` from decomposing it, treating it as an opaque node. [nanochat/fp8.py:124]()
- **Forward**: Quantizes input and weight to `float8_e4m3fn`. [nanochat/fp8.py:134-136]()
- **Backward**: Quantizes `grad_output` to `float8_e5m2` for gradients. [nanochat/fp8.py:160]()

**`fp8_module_filter`** [scripts/base_train.py:175-184]():
- Ensures `in_features` and `out_features` are divisible by 16 (H100 hardware requirement). [scripts/base_train.py:179]()
- Skips layers smaller than 128 to avoid quantization overhead. [scripts/base_train.py:182]()

**Sources:** [nanochat/fp8.py:125-227](), [scripts/base_train.py:170-194](), [dev/LOG.md:98-101]()

---

## Memory Layout Requirements

The cuBLAS FP8 kernel (`torch._scaled_mm`) requires specific memory layouts to avoid expensive copies:

| Argument | Requirement | Logic in `_Float8Matmul` |
|----------|-------------|-------------------------|
| **First (A)** | Row-major (contiguous) | Satisfied by contiguous inputs. [nanochat/fp8.py:35]() |
| **Second (B)** | Column-major | Handled by `_to_col_major()` or `.t()`. [nanochat/fp8.py:36-38]() |

**`_to_col_major(x)`** [nanochat/fp8.py:110-118]():
Rearranges a 2D tensor's memory to column-major layout via `x.t().contiguous().t()`. [nanochat/fp8.py:118]()

**Sources:** [nanochat/fp8.py:32-38](), [nanochat/fp8.py:110-118]()

---

## Evaluation: disable_fp8 Context Manager

FP8 quantization introduces slight numerical differences compared to BF16. To ensure consistent evaluation metrics (BPB, CORE score), nanochat uses a context manager to temporarily swap `Float8Linear` back to standard `Linear` (specifically the custom `nanochat.gpt.Linear` which handles explicit dtypes).

**`disable_fp8(model)`** [scripts/base_train.py:196-241]():
1. Identifies all `Float8Linear` modules. [scripts/base_train.py:209]()
2. Creates standard `Linear` replacements (from `nanochat.gpt`) sharing the same `.weight` and `.bias`. [scripts/base_train.py:215-218](), [dev/LOG.md:100-101]()
3. Swaps them into the model for the duration of the context. [scripts/base_train.py:220]()
4. Restores the original FP8 modules after the `yield`. [scripts/base_train.py:223-224]()

**Usage in Training Loop:**
- **Validation Loss**: `with disable_fp8(model): evaluate_bpb(...)` [scripts/base_train.py:420-421]()
- **CORE Metric**: `with disable_fp8(orig_model): evaluate_core(...)` [scripts/base_train.py:439-440]()
- **Sampling**: `with disable_fp8(orig_model): engine.generate_batch(...)` [scripts/base_train.py:466-467]()

**Sources:** [scripts/base_train.py:196-241](), [scripts/base_train.py:420-467](), [dev/LOG.md:100-101]()

---

## Performance Characteristics

### Tensorwise vs. Rowwise Scaling
- **Tensorwise** (default): One scalar scale for the entire tensor. Faster because cuBLAS handles scaling directly. [nanochat/fp8.py:83-87]()
- **Rowwise**: One scale per row. More accurate but slower as it requires CUTLASS/Triton kernels. The `--fp8-recipe` flag allows choosing between them. [scripts/base_train.py:48]()

### Precision and Accuracy
The implementation uses `float64` for scale computation to ensure consistent numerics between `torch.compile` and eager mode. [nanochat/fp8.py:94-97]() It also uses `use_fast_accum=True` in `_scaled_mm` to accumulate dot products in lower precision for maximum speed. [nanochat/fp8.py:149-151]()

**Sources:** [nanochat/fp8.py:82-107](), [nanochat/fp8.py:149-153](), [scripts/base_train.py:48]()

---

# Page: Distributed Training with DDP

# Distributed Training with DDP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/common.py](nanochat/common.py)
- [scripts/base_train.py](scripts/base_train.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)

</details>



This page documents how `nanochat` implements multi-GPU distributed training using PyTorch's DistributedDataParallel (DDP) concepts. It covers the initialization process via `compute_init`, process group management, gradient synchronization, and rank-aware logging and checkpointing.

---

## Overview of Distributed Data Parallel

Distributed Data Parallel (DDP) in `nanochat` replicates the model on each GPU and parallelizes training by:

1.  **Data Parallelism**: Each GPU processes a unique shard of the data provided by the `tokenizing_distributed_data_loader_with_state_bos_bestfit` [scripts/base_train.py:29]().
2.  **Gradient Synchronization**: After the backward pass, gradients are synchronized across all GPUs. While standard DDP uses all-reduce, `nanochat` utilizes a distributed optimizer approach that combines `reduce_scatter` and `all_gather` for efficiency [nanochat/optim.py:383-400]().
3.  **Rank-Aware Execution**: Coordination tasks (logging, sampling, model saving) are restricted to the master process (rank 0) [scripts/base_train.py:87]().

### DDP vs Single GPU Comparison

| Aspect | Single GPU | DDP (e.g., 8 GPUs) |
| :--- | :--- | :--- |
| **Launcher** | `python -m scripts.base_train` | `torchrun --nproc_per_node=8 ...` |
| **Process Group** | None | NCCL Backend [nanochat/common.py:200]() |
| **Effective Batch Size** | `device_batch_size` | `device_batch_size * world_size` |
| **Gradient Sync** | Local accumulation | `reduce_scatter` / `all_reduce` [nanochat/optim.py:383-400]() |
| **Logging** | Standard `print` | `print0` (Rank 0 only) [nanochat/common.py:118]() |

Sources: [scripts/base_train.py:1-12](), [nanochat/common.py:118-121](), [nanochat/optim.py:383-400]()

---

## DDP Initialization and Process Group Setup

The `compute_init` function in `nanochat/common.py` handles the transition from a single-process execution to a distributed environment.

### Distributed Launch Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User runs torchrun"]
        InitPG["Initialize Process Group"]
        SyncRanks["Synchronize all GPUs"]
    end

    subgraph "Code Entity Space"
        torchrun["torchrun (CLI)"]
        compute_init["compute_init()"]
        get_dist_info["get_dist_info()"]
        init_pg["dist.init_process_group()"]
        barrier["dist.barrier()"]
    end

    UserCmd -.-> torchrun
    torchrun --> compute_init
    compute_init --> get_dist_info
    get_dist_info -- "Reads RANK/WORLD_SIZE" --> init_pg
    init_pg --> barrier
    barrier -.-> SyncRanks
    SyncRanks -.-> InitPG
```
Sources: [nanochat/common.py:151-208](), [scripts/base_train.py:86]()

### The `compute_init` Logic
1.  **Detection**: It calls `get_dist_info()` to check for environment variables (`RANK`, `LOCAL_RANK`, `WORLD_SIZE`) set by `torchrun` [nanochat/common.py:151-159]().
2.  **Device Assignment**: Each process is assigned a specific GPU via `torch.cuda.set_device(device)` based on its `local_rank` [nanochat/common.py:198-199]().
3.  **Backend Initialization**: It initializes the NCCL backend for GPU communication [nanochat/common.py:200]().
4.  **Barrier**: A `dist.barrier()` ensures no rank proceeds to model construction until all ranks are ready [nanochat/common.py:201]().

Sources: [nanochat/common.py:174-208]()

---

## Rank-Aware Logging and Operations

To prevent interleaved output and redundant file operations, `nanochat` uses rank-aware logic.

### Master Process Identification
The script defines `master_process = ddp_rank == 0` [scripts/base_train.py:87](). This boolean controls:
*   **WandB Initialization**: Only initialized if `master_process` is true [scripts/base_train.py:100]().
*   **Console Output**: Uses `print0(s)`, which checks the `RANK` environment variable and only prints if it is 0 [nanochat/common.py:118-121]().
*   **Sampling**: Text generation during training (e.g., every 2000 steps) is only performed by the master process [scripts/base_train.py:452-453]().

### File Locking for Downloads
When downloading datasets or tokenizers, `nanochat` uses a `FileLock` to ensure that even if multiple ranks attempt to download simultaneously, only one performs the I/O while others wait [nanochat/common.py:82-116]().

Sources: [nanochat/common.py:82-121](), [scripts/base_train.py:87-100](), [scripts/base_train.py:452-468]()

---

## Gradient Synchronization and Accumulation

In `nanochat`, training steps involve micro-batching and gradient accumulation to reach the desired total batch size.

### Training Step Data Flow

```mermaid
sequenceDiagram
    participant R0 as "Rank 0 (Master)"
    participant R1 as "Rank 1"
    participant NCCL as "NCCL Communication"
    
    Note over R0, R1: Forward Pass (Micro-batches)
    R0->>R0: "model(x0, y0)"
    R1->>R1: "model(x1, y1)"
    
    Note over R0, R1: Backward Pass
    R0->>R0: "loss.backward()"
    R1->>R1: "loss.backward()"
    
    Note over R0, R1: Distributed Optimizer Step (Muon)
    R0->>NCCL: "dist.reduce_scatter(grads)"
    R1->>NCCL: "dist.reduce_scatter(grads)"
    Note over R0, R1: Local Update on Shard
    R0->>NCCL: "dist.all_gather(params)"
    R1->>NCCL: "dist.all_gather(params)"
```
Sources: [scripts/base_train.py:505-534](), [nanochat/optim.py:383-400]()

### Effective Batch Size Calculation
The `total_batch_size` is distributed across all ranks and accumulation steps. The system calculates `grad_accum_steps` such that:
`total_batch_size = device_batch_size * max_seq_len * world_size * grad_accum_steps` [scripts/base_train.py:402-408]().

### Distributed Optimizer Implementation
`nanochat` uses `DistMuonAdamW`, a specialized optimizer that shards parameters across ranks to save memory and optimize communication [nanochat/optim.py:284-300](). 

1.  **Large Parameters (Muon)**: Uses `reduce_scatter` to sum gradients across ranks while distributing them. Each rank updates its own shard and then uses `all_gather` to synchronize the full parameter back to all ranks [nanochat/optim.py:383-400]().
2.  **Small Parameters (AdamW)**: Uses `all_reduce` to synchronize gradients before performing a local update on every rank [nanochat/optim.py:402-408]().

Sources: [scripts/base_train.py:402-408](), [nanochat/optim.py:284-408]()

---

## Distributed Checkpointing

`nanochat` implements a "sharded" checkpointing strategy to handle the optimizer state in DDP efficiently.

### Checkpoint Components
1.  **Model State**: The model weights are saved only by `rank 0` to a central `.pt` file [scripts/base_train.py:474]().
2.  **Metadata (JSON)**: Saved only by `rank 0`, containing training configuration and dataloader state (shards, indices) [scripts/base_train.py:476-492]().
3.  **Optimizer State**: Each rank saves its own optimizer shard (e.g., `optim_001000_rank0.pt`) [scripts/base_train.py:475](). This is necessary because in `DistMuonAdamW`, each rank only owns a portion of the optimizer states (like Muon momentum buffers) [nanochat/optim.py:326-335]().

### Resume Logic
When resuming, the `load_checkpoint` function (referenced in [scripts/base_train.py:162]()) identifies the correct optimizer file based on the current process's `ddp_rank`. This ensures that the internal states are restored correctly for each specific shard.

Sources: [scripts/base_train.py:160-164](), [scripts/base_train.py:472-494](), [nanochat/optim.py:326-335]()

---

# Page: Precision and Memory Management

# Precision and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [nanochat/common.py](nanochat/common.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)

</details>



This page documents nanochat's explicit precision management system, which replaces PyTorch's `torch.amp.autocast` with a simpler, more transparent approach. The system centers on a single global `COMPUTE_DTYPE` constant that determines the precision for all compute operations (matmuls, activations), while maintaining FP32 master weights for optimizer precision.

## Design Philosophy: No Autocast Magic

nanochat explicitly manages precision instead of relying on `torch.amp.autocast`. The rationale is that autocast introduces "magic we don't control" — it silently decides which operations run in which precision via internal allowlists. For nanochat's architecture, the only thing autocast actually cast was `nn.Linear` weights from FP32 to BF16 for matmuls, while other operations (`F.rms_norm`, `F.cross_entropy`, and Flash Attention) already handle their own dtypes.

By making precision explicit, nanochat gains:
- **Fine-grained control** over which operations use which precision (e.g., experimenting with FP32 norms).
- **Transparency** — no hidden casting decisions.
- **Simplicity** — one global constant instead of context managers throughout the codebase.

**Sources:** [nanochat/common.py:13-15](), [scripts/infer_bench.py:51-53]()

## COMPUTE_DTYPE Auto-Detection

The `COMPUTE_DTYPE` global variable is defined in `nanochat/common.py` and auto-detected based on hardware capabilities [nanochat/common.py:32]().

Title: COMPUTE_DTYPE Selection Logic
```mermaid
graph TB
    Start["COMPUTE_DTYPE Detection [common.py]"]
    EnvCheck{"NANOCHAT_DTYPE<br/>env var set?"}
    UseEnv["Use _DTYPE_MAP[env]"]
    CUDACheck{"CUDA available?"}
    CapCheck{"GPU capability<br/>>= SM 80?"}
    UseBF16["COMPUTE_DTYPE = torch.bfloat16"]
    UseFP32_old["COMPUTE_DTYPE = torch.float32<br/>(pre-Ampere)"]
    UseFP32_cpu["COMPUTE_DTYPE = torch.float32<br/>(CPU/MPS)"]
    
    Start --> EnvCheck
    EnvCheck -->|"Yes"| UseEnv
    EnvCheck -->|"No"| CUDACheck
    CUDACheck -->|"Yes"| CapCheck
    CapCheck -->|"Yes"| UseBF16
    CapCheck -->|"No"| UseFP32_old
    CUDACheck -->|"No"| UseFP32_cpu
```

**Hardware Detection Table**

| Hardware | Default COMPUTE_DTYPE | Rationale |
|----------|----------------------|-----------|
| **CUDA SM 80+** (A100, H100, etc.) | `torch.bfloat16` | Native BF16 support [nanochat/common.py:25-26]() |
| **CUDA SM < 80** (V100, T4, etc.) | `torch.float32` | BF16 not supported; falls back to FP32 by default to avoid GradScaler overhead unless forced [nanochat/common.py:27-29]() |
| **CPU / MPS** | `torch.float32` | No reduced-precision tensor cores [nanochat/common.py:30-31]() |

Users can override detection via the `NANOCHAT_DTYPE` environment variable using "bfloat16", "float16", or "float32" [nanochat/common.py:15-20]().

**Sources:** [nanochat/common.py:13-33]()

## Custom Linear Layer: Replacing Autocast

The core mechanism replacing autocast is an explicit casting strategy where weights are cast to match input dtypes in the forward pass. Model weights stay FP32 for optimizer precision [nanochat/common.py:13-14]().

Title: Explicit Precision Data Flow
```mermaid
graph LR
    subgraph "GPT.forward() [nanochat/gpt.py]"
        Embed["wte(idx)"]
        CastIn["x.to(COMPUTE_DTYPE)"]
    end
    
    subgraph "Linear Forward Logic"
        W_FP32["self.weight (FP32)"]
        W_Cast["weight.to(x.dtype)"]
        F_Lin["F.linear(x, weight_cast)"]
    end
    
    Embed --> CastIn
    CastIn -->|"x (COMPUTE_DTYPE)"| F_Lin
    W_FP32 --> W_Cast
    W_Cast -->|"weight (COMPUTE_DTYPE)"| F_Lin
```

**Implementation Details:**
- **Master Weights:** Model weights are stored in **FP32** to maintain optimizer precision [nanochat/common.py:13]().
- **Dynamic Casting:** Linear layers cast their weights to `COMPUTE_DTYPE` in the forward pass [nanochat/common.py:14]().
- **Memory Optimization:** In benchmarking and inference, `weight_bytes` is calculated by multiplying the number of elements by the size of the stored precision [scripts/infer_bench.py:51-53]().

**Sources:** [nanochat/common.py:13-15](), [scripts/infer_bench.py:51-53]()

## Memory Buffer Architecture

nanochat optimizes memory by varying storage dtypes based on the parameter type and training mode. The `weight_bytes` function in benchmarking scripts accounts for these variations to calculate memory utilization [scripts/infer_bench.py:51-53]().

| Component | Precision Management |
|-----------|----------------------|
| **Matmuls** | Performed in `COMPUTE_DTYPE` [nanochat/common.py:13](). |
| **Activations** | Stored/processed in `COMPUTE_DTYPE` [nanochat/common.py:13](). |
| **Master Weights** | Stored in `float32` for precision [nanochat/common.py:13](). |
| **KV Cache** | Size depends on architecture; benchmarking accounts for `kv_bytes_per_token` [scripts/infer_bench.py:48-53](). |

**Sources:** [nanochat/common.py:13-15](), [scripts/infer_bench.py:48-53]()

## Hardware to Precision Mapping

The system automatically scales based on the available GPU resources, particularly focusing on CUDA capability and peak memory bandwidth.

Title: Hardware to Precision Mapping
```mermaid
graph LR
    subgraph "Hardware [common.py]"
        SM90["Hopper (SM90)"]
        SM80["Ampere (SM80)"]
        SM70["Volta (SM70)"]
    end
    
    subgraph "Precision Config"
        BF16["BF16 (Default)"]
        FP16["FP16 (Manual)"]
        FP32["FP32 (Fallback)"]
    end
    
    subgraph "Memory Metrics [infer_bench.py]"
        MBU["MBU (Bandwidth Utilization)"]
        PeakBW["Peak Bandwidth"]
    end
    
    SM90 --> BF16
    SM80 --> BF16
    SM70 --> FP32
    
    PeakBW --> MBU
    BF16 --> MBU
```

**Sources:** [nanochat/common.py:17-31](), [scripts/infer_bench.py:15-17]()

---

# Page: Evaluation and Benchmarking

# Evaluation and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/base_eval.py](scripts/base_eval.py)
- [scripts/chat_eval.py](scripts/chat_eval.py)

</details>



This page documents the evaluation and benchmarking systems used to measure model quality and training efficiency in nanochat. It covers validation metrics during training, the CORE score for base model capability assessment, the Time-to-GPT-2 leaderboard for measuring training speed, and performance metrics like Model FLOPs Utilization (MFU). For information about supervised fine-tuning evaluation with ChatCORE, see [ChatCORE Evaluation](#7.3).

---

## Evaluation Metrics Overview

nanochat employs multiple evaluation metrics at different stages of the training pipeline:

| Metric | Purpose | Frequency | Target |
|--------|---------|-----------|--------|
| **Validation BPB** | Measure base model loss in vocab-size-invariant units | Every 250 steps (default) | Lower is better |
| **CORE Score** | 22-task ensemble for base model capability | Every 2000 steps (default) | ≥ 0.256525 (GPT-2 grade) |
| **Text Sampling** | Qualitative assessment of model behavior | Every 2000 steps (default) | Human evaluation |
| **MFU** | Hardware utilization efficiency | Every step | > 40% is good |
| **Tokens/sec** | Training throughput | Every step | Higher is better |

**Sources:** [scripts/base_train.py:72-78](), [nanochat/loss_eval.py:9-26]()

---

## Evaluation Integration in Training Loop

The following diagram shows how different evaluation types are integrated into the base training loop, specifically showing the interaction between the training script `base_train.py` and evaluation modules.

```mermaid
flowchart TB
    subgraph "Training Loop (scripts/base_train.py)"
        [START_STEP] --> [FORWARD_BACKWARD]
        [FORWARD_BACKWARD] --> [OPTIMIZER_STEP]
        [OPTIMIZER_STEP] --> [LOG_METRICS]
    end
    
    subgraph "Evaluation Modules"
        [VAL_CHECK] -- "Yes" --> [evaluate_bpb]
        [CORE_CHECK] -- "Yes" --> [evaluate_core]
        [SAMPLE_CHECK] -- "Yes" --> [Engine_generate_batch]
    end
    
    [LOG_METRICS] --> [VAL_CHECK]
    [VAL_CHECK] -- "No" --> [CORE_CHECK]
    [evaluate_bpb] --> [CORE_CHECK]
    
    [CORE_CHECK] -- "No" --> [SAMPLE_CHECK]
    [evaluate_core] --> [SAMPLE_CHECK]
    
    [SAMPLE_CHECK] -- "No" --> [NEXT_STEP]
    [Engine_generate_batch] --> [NEXT_STEP]
```

**Sources:** [scripts/base_train.py:399-565](), [nanochat/loss_eval.py:31-33](), [scripts/base_eval.py:57-123]()

---

## CORE Score and Validation Metrics

### Validation Bits Per Byte (BPB)

Validation BPB measures the model's compression efficiency on held-out data. It is calculated by converting the cross-entropy loss to bits and normalizing by the UTF-8 byte length of tokens. This metric is vocab-size-invariant, making it useful for comparing models with different tokenizers [nanochat/loss_eval.py:11-16]().

**Implementation:**
- Evaluation occurs at intervals specified by `--eval-every` (default: 250 steps) [scripts/base_train.py:72]().
- Uses `args.eval_tokens` worth of validation data (default: 20,971,520 tokens) [scripts/base_train.py:73]().
- All DDP ranks participate, aggregating `total_nats` and `total_bytes` across the cluster using `dist.all_reduce` [nanochat/loss_eval.py:54-58]().
- The `token_bytes` tensor is used to mask out special tokens (length 0) and ignore padded/masked targets [nanochat/loss_eval.py:23-26](), [nanochat/loss_eval.py:42-53]().

For details, see [CORE Score and Validation Metrics](#9.1).

**Sources:** [scripts/base_train.py:404-419](), [nanochat/loss_eval.py:9-65]()

### CORE Score: 22-Task Ensemble

The CORE score is a capability metric that aggregates performance across 22 diverse NLP tasks including knowledge, reasoning, and language understanding. It uses the `evaluate_task` function to handle different task types like Multiple Choice (MC), Schema, and Language Modeling (LM) [nanochat/core_eval.py:168-173]().

**GPT-2 Threshold**: The benchmark target is to exceed `0.256525`, the CORE score achieved by the OpenAI GPT-2 (1.6B) checkpoint [scripts/base_eval.py:14-17]().

**Calculation Process:**

```mermaid
flowchart LR
    [load_model] --> [evaluate_core]
    
    subgraph "Task Types (nanochat/core_eval.py)"
        [batch_sequences_mc]
        [batch_sequences_schema]
        [batch_sequences_lm]
    end
    
    [evaluate_core] --> [batch_sequences_mc]
    [evaluate_core] --> [batch_sequences_schema]
    [evaluate_core] --> [batch_sequences_lm]
    
    [batch_sequences_mc] --> [evaluate_task]
    [batch_sequences_schema] --> [evaluate_task]
    [batch_sequences_lm] --> [evaluate_task]
    
    [evaluate_task] --> [centered_result]
    [centered_result] --> [core_metric]
```

**Implementation Details:**
- Evaluation triggered by `--core-metric-every` (default: 2000 steps) [scripts/base_train.py:74]().
- `--max-per-task` in `scripts/base_eval.py` limits examples per task for faster estimation [scripts/base_eval.py:133]().
- Random baselines for centering are loaded from `eval_meta_data.csv` [scripts/base_eval.py:78-83]().
- Prompt rendering utilizes Jinja2 templates for different task formats [nanochat/core_eval.py:17-83]().

For details, see [CORE Score and Validation Metrics](#9.1).

**Sources:** [scripts/base_eval.py:57-123](), [nanochat/core_eval.py:113-142]()

---

## Time-to-GPT-2 Leaderboard

The Time-to-GPT-2 leaderboard measures wall-clock time to train a model that exceeds GPT-2's CORE score on a standard 8×H100 GPU node.

### Leaderboard Concept

```mermaid
graph TB
    subgraph "Required Metrics"
        [total_training_time]
        [core_metric_threshold]
        [val_bpb]
    end
    
    subgraph "Submission Validation"
        [Codebase_Bloat_Check]
        [Miniseries_Generalization]
        [Wandb_Run_Link]
    end
    
    subgraph "Hardware Baseline"
        [H100_8x_Node]
        [Peak_BF16_TFLOPS]
    end
    
    [total_training_time] --> [core_metric_threshold]
    [core_metric_threshold] --> [Miniseries_Generalization]
    [H100_8x_Node] --> [total_training_time]
```

**Submission Requirements:**
- Must exceed the CORE threshold of 0.256525 [scripts/base_eval.py:14-17]().
- `total_training_time` is the primary ranking metric.
- Changes must be "miniseries" compatible, meaning they generalize across different `--depth` settings.

For details, see [Time-to-GPT-2 Leaderboard](#9.2).

---

## Performance Metrics: MFU and Throughput

### Model FLOPs Utilization (MFU)

MFU measures the percentage of theoretical peak hardware performance achieved during training.

```
MFU = (actual_flops_per_sec) / (peak_flops_per_sec × num_gpus) × 100
```

**Calculation Details:**
1. **FLOP Estimation**: Calculated via `model.estimate_flops()` based on parameter count and sequence length [scripts/base_train.py:92-96]().
2. **Peak FLOPS**: Detected via `get_peak_flops(device_name)` in `nanochat/common.py` [nanochat/common.py:34]().
3. **Throughput**: Calculated as `total_batch_size / dt` where `dt` is the step time [scripts/base_train.py:522-524]().

### Performance Optimization
The codebase includes several optimizations to maximize MFU:
- **Flash Attention 3**: Integrated for H100 GPUs [nanochat/gpt.py:25-30]().
- **FP8 Training**: Tensorwise and rowwise scaling using `torchao` [scripts/base_train.py:116-120]().
- **Distributed Muon**: Efficient large-matrix optimization with reduced communication overhead [nanochat/distributed_muon.py:10-15]().

For details, see [Performance Metrics: MFU and Throughput](#9.3).

**Sources:** [scripts/base_train.py:522-550](), [nanochat/common.py:34-56](), [nanochat/gpt.py:541-570]()

---

## Chat Model Evaluation

Supervised Fine-Tuned (SFT) models are evaluated using `scripts/chat_eval.py`. This script supports two primary evaluation modes:

1.  **Generative Evaluation**: Used for tasks like `GSM8K` and `HumanEval`. The `Engine` generates completions, which are then parsed and checked for correctness [scripts/chat_eval.py:28-80]().
2.  **Categorical Evaluation**: Used for tasks like `MMLU` and `ARC`. Instead of full generation, the script checks the model's logits at the answer position for the highest probability choice (e.g., A, B, C, D) [scripts/chat_eval.py:87-152]().

**Sources:** [scripts/chat_eval.py:1-152]()

---

## Command-Line Configuration

| Argument | Default | Purpose |
|----------|---------|---------|
| `--eval-every` | 250 | Steps between validation BPB [scripts/base_train.py:72]() |
| `--eval-tokens` | 20,971,520 | Validation dataset size [scripts/base_train.py:73]() |
| `--core-metric-every` | 2000 | Steps between CORE eval [scripts/base_train.py:74]() |
| `--core-metric-max-per-task` | 500 | Max examples per task [scripts/base_train.py:75]() |
| `--sample-every` | 2000 | Steps between text sampling [scripts/base_train.py:76]() |

**Sources:** [scripts/base_train.py:72-81]()

---

# Page: CORE Score and Validation Metrics

# CORE Score and Validation Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [nanochat/__init__.py](nanochat/__init__.py)
- [nanochat/core_eval.py](nanochat/core_eval.py)
- [scripts/base_eval.py](scripts/base_eval.py)

</details>



## Purpose and Scope

This page documents the two primary validation metrics used in nanochat: the **CORE score** and **bits per byte (BPB)**. These metrics measure model quality from different perspectives—CORE evaluates downstream task performance on 22 benchmarks using In-Context Learning (ICL) [nanochat/core_eval.py:1-4](), while BPB measures validation loss in vocabulary-size-invariant units [nanochat/loss_eval.py:11-16](). Both metrics are critical for tracking training progress and determining when a model has reached GPT-2-level capability.

For information about training performance metrics like MFU and throughput, see page 9.3. For details about the specific tasks evaluated in chat models (ARC, MMLU, GSM8K), see page 7.3 on ChatCORE Evaluation.

Sources: [scripts/base_eval.py:1-10](), [nanochat/loss_eval.py:1-4](), [nanochat/core_eval.py:1-7]()

---

## CORE Score: The DCLM Benchmark

### What is CORE?

The CORE score is an ensemble metric introduced in the DCLM (DataComp for Language Models) paper that aggregates performance across 22 diverse evaluation tasks [nanochat/core_eval.py:1-4](). These tasks span multiple-choice science questions (ARC), general knowledge (MMLU), reasoning benchmarks, and other capabilities. The score is computed by centering each task's accuracy around a reference model's performance and averaging the centered results [scripts/base_eval.py:117-122]().

**The GPT-2 Threshold**: OpenAI's GPT-2 (124M) achieves a CORE score of **0.256525**. This is the primary target for nanochat's "Time-to-GPT-2" leaderboard—models must exceed this score to be considered GPT-2-grade.

Sources: [scripts/base_eval.py:5-9](), [scripts/base_eval.py:117-122]()

### How CORE is Computed

The CORE metric evaluation is implemented in `scripts/base_eval.py` via the `evaluate_core()` function [scripts/base_eval.py:57-123](). The evaluation process:

1.  **Bundle Placement**: Downloads and unzips the `eval_bundle.zip` from S3 if not present [scripts/base_eval.py:42-54](), [scripts/base_eval.py:65-66]().
2.  **Task Loading**: Loads 22 task definitions from `eval_bundle/core.yaml` [scripts/base_eval.py:72-74]().
3.  **Sampling**: For each task, samples up to `max_per_task` examples (default -1 for all) and shuffles with a fixed seed (1337) for consistency [scripts/base_eval.py:104-107]().
4.  **Accuracy**: Computes per-task accuracy using `evaluate_task()` from `nanochat.core_eval` [scripts/base_eval.py:109]().
5.  **Centering**: Centers each task's score around a random baseline found in `eval_meta_data.csv`: `centered_result = (accuracy - 0.01 * random_baseline) / (1.0 - 0.01 * random_baseline)` [scripts/base_eval.py:77-83](), [scripts/base_eval.py:112-113]().
6.  **Aggregation**: Averages the centered scores to produce the final `core_metric` [scripts/base_eval.py:117]().

Sources: [scripts/base_eval.py:57-123](), [nanochat/core_eval.py:168-173]()

### Task Types and Prompt Rendering

The `nanochat/core_eval.py` module handles the logic for different ICL (In-Context Learning) task types using Jinja2 templates:

*   **Multiple Choice (MC)**: Renders prompts where the model chooses between several options. The context remains the same across choices [nanochat/core_eval.py:17-33]().
*   **Schema**: Renders prompts where contexts vary but the continuation (the "gold" answer) is the same [nanochat/core_eval.py:36-53]().
*   **Language Modeling (LM)**: Compares prompts with and without the continuation to calculate log-likelihood. It ensures the prompt without the continuation is a strict prefix of the prompt with it [nanochat/core_eval.py:56-83]().

Sources: [nanochat/core_eval.py:17-83](), [nanochat/core_eval.py:113-142]()

---

## Bits Per Byte (BPB): Vocabulary-Size-Invariant Loss

### What is BPB?

**Bits per byte (BPB)** is a vocabulary-size-invariant metric for measuring validation loss. Unlike raw cross-entropy loss, which depends on vocabulary size, BPB normalizes the loss by the number of bytes represented by each token [nanochat/loss_eval.py:11-16](). This makes it possible to compare models with different vocabularies fairly (e.g., GPT-2 vs. Llama-3 tokenizers).

The relationship between cross-entropy loss (in nats) and BPB is:
`bpb = total_nats / (math.log(2) * total_bytes)` [nanochat/loss_eval.py:64]().

Sources: [nanochat/loss_eval.py:11-16](), [nanochat/loss_eval.py:64]()

### Implementation Details

The BPB metric is implemented in `nanochat/loss_eval.py` via the `evaluate_bpb()` function [nanochat/loss_eval.py:9-65](). 

1.  **Token Bytes Mapping**: Uses a `token_bytes` tensor (1D tensor of shape `vocab_size`) indicating the number of bytes for each token ID. This is passed to the function and used to weight the loss [nanochat/loss_eval.py:23-26](), [scripts/base_eval.py:152]().
2.  **Masking**: Special tokens or ignored targets (index < 0) are handled by checking the `valid` mask. Targets with 0 bytes are excluded from the calculation [nanochat/loss_eval.py:20-21](), [nanochat/loss_eval.py:36-48]().
3.  **Distributed Reduction**: Accumulates `total_nats` and `total_bytes` across all ranks using `dist.all_reduce(op=dist.ReduceOp.SUM)` to ensure the metric is calculated over the full evaluation batch [nanochat/loss_eval.py:55-58]().

Sources: [nanochat/loss_eval.py:9-65](), [scripts/base_eval.py:152]()

---

## Evaluation Pipeline Flow

```mermaid
graph TB
    subgraph "Execution Entry (scripts/base_eval.py)"
        MAIN["main()"]
        LOAD_MOD["load_model()"]
    end
    
    subgraph "BPB Evaluation"
        EVAL_BPB["evaluate_bpb()<br/>nanochat.loss_eval"]
        FORWARD_VAL["model(x, y, loss_reduction='none')"]
        COMPUTE_BPB["total_nats / (log(2) * total_bytes)"]
        REDUCE_BPB["dist.all_reduce()<br/>Sum Nats & Bytes"]
    end
    
    subgraph "CORE Evaluation"
        EVAL_CORE["evaluate_core()<br/>scripts.base_eval"]
        LOAD_TASKS["Load DCLM tasks<br/>eval_bundle/core.yaml"]
        TASK_ACC["evaluate_task()<br/>nanochat.core_eval"]
        CENTER["Center vs Random Baseline<br/>eval_meta_data.csv"]
        AGGREGATE["Average Centered Scores"]
    end
    
    MAIN --> LOAD_MOD
    MAIN -->|"if 'bpb' in modes"| EVAL_BPB
    EVAL_BPB --> FORWARD_VAL
    FORWARD_VAL --> REDUCE_BPB
    REDUCE_BPB --> COMPUTE_BPB
    
    MAIN -->|"if 'core' in modes"| EVAL_CORE
    EVAL_CORE --> LOAD_TASKS
    LOAD_TASKS --> TASK_ACC
    TASK_ACC --> CENTER
    CENTER --> AGGREGATE
```

**Diagram: Evaluation Pipeline Flow**

This diagram illustrates the flow of metrics during the evaluation script. BPB measures tokenization-invariant loss [nanochat/loss_eval.py:11-16](), while CORE evaluates downstream capabilities using the DCLM benchmark suite [nanochat/core_eval.py:1-4]().

Sources: [scripts/base_eval.py:128-180](), [nanochat/loss_eval.py:9-65](), [nanochat/core_eval.py:168-173]()

---

## Code Entity Mapping: Evaluation Components

```mermaid
graph TB
    subgraph "Entry Point: scripts/base_eval.py"
        CORE_ENTRY["evaluate_core()"]
        PLACE_BUNDLE["place_eval_bundle()"]
        DL_LOCK["download_file_with_lock()"]
    end
    
    subgraph "Core Logic: nanochat/core_eval.py"
        TASK_EVAL["evaluate_task()"]
        MC_RENDER["render_prompts_mc()"]
        LM_RENDER["render_prompts_lm()"]
        SCHEMA_RENDER["render_prompts_schema()"]
        FWD_MODEL["forward_model()"]
        FIND_LEN["find_common_length()"]
    end
    
    subgraph "Loss Logic: nanochat/loss_eval.py"
        BPB_ENTRY["evaluate_bpb()"]
    end
    
    subgraph "Data Space"
        BUNDLE["eval_bundle.zip<br/>(S3 Storage)"]
        TASKS_DATA["eval_data/*.jsonl"]
        META_DATA["eval_meta_data.csv"]
    end

    CORE_ENTRY --> DL_LOCK
    DL_LOCK -.-> BUNDLE
    DL_LOCK --> PLACE_BUNDLE
    CORE_ENTRY --> TASK_EVAL
    TASK_EVAL --> MC_RENDER
    TASK_EVAL --> LM_RENDER
    TASK_EVAL --> SCHEMA_RENDER
    TASK_EVAL --> FWD_MODEL
    MC_RENDER --> FIND_LEN
    
    CORE_ENTRY --> TASKS_DATA
    CORE_ENTRY --> META_DATA
    
    BPB_ENTRY --> FWD_MODEL
```

**Diagram: Code Entity Relationships for Evaluation**

This diagram maps the high-level evaluation functions to the underlying logic and data sources. `evaluate_core` acts as the orchestrator [scripts/base_eval.py:57](), while `core_eval.py` provides the prompt engineering and model forward pass logic required for different ICL task formats [nanochat/core_eval.py:17-164](). Utility functions like `find_common_length` help identify continuation boundaries in token space [nanochat/core_eval.py:86-101]().

Sources: [scripts/base_eval.py:42-123](), [nanochat/core_eval.py:17-164](), [nanochat/loss_eval.py:8-33]()

---

## Summary of Validation Metrics

| Metric | Code Reference | Implementation | Purpose |
| :--- | :--- | :--- | :--- |
| **CORE Score** | `scripts/base_eval.py` | `evaluate_core()` | Measure downstream ICL capability; GPT-2 parity check (0.2565) [scripts/base_eval.py:57-123](). |
| **BPB** | `nanochat/loss_eval.py` | `evaluate_bpb()` | Vocab-invariant validation loss; convergence monitoring [nanochat/loss_eval.py:9-65](). |
| **Task Accuracy** | `nanochat/core_eval.py` | `evaluate_task()` | Raw performance on specific datasets (ARC, MMLU, etc.) [nanochat/core_eval.py:168-173](). |

Sources: [scripts/base_eval.py:5-9](), [scripts/base_eval.py:117-122](), [nanochat/loss_eval.py:11-16](), [nanochat/core_eval.py:168-173]()

---

# Page: Time-to-GPT-2 Leaderboard

# Time-to-GPT-2 Leaderboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dev/LEADERBOARD.md](dev/LEADERBOARD.md)
- [nanochat/tokenizer.py](nanochat/tokenizer.py)

</details>



This document describes nanochat's Time-to-GPT-2 Leaderboard, which tracks the wall-clock time required to train a model to GPT-2 capability on an 8xH100 GPU node. The leaderboard incentivizes research progress and community collaboration by establishing a clear, reproducible benchmark and fostering competition to improve training efficiency.

For information about the CORE evaluation metric itself, see **9.1 CORE Score and Validation Metrics**. For details on the auto-configuration system that enables the miniseries requirement, see **3.2 The Complexity Dial: Auto-Configuration System**.

---

## The GPT-2 Benchmark Target

The leaderboard measures time to reach **GPT-2 capability**, defined as achieving a CORE score of **0.256525 or higher**. This threshold represents the performance of OpenAI's original GPT-2 (1.6B parameter) model from 2019 [README.md:16-16](), [README.md:24-24]().

**Historical Context:**
- **Original GPT-2 training (2019)**: 168 hours on 32 TPUv3 chips [dev/LEADERBOARD.md:5-5]().
- **Estimated cost**: ~$43,000 ($8/hour/TPUv3) [dev/LEADERBOARD.md:5-5]().
- **Current nanochat record**: ~1.65 hours on 8xH100 GPUs [README.md:22-22]().

This represents over **100x speedup** and **1000x cost reduction** due to advances across the stack, including the Muon optimizer, Flash Attention 3, and the NVIDIA ClimbMix dataset [README.md:20-24]().

**Sources:** [README.md:10-24](), [dev/LEADERBOARD.md:1-5]()

---

## Leaderboard Structure and Current Standings

The leaderboard tracks several key metrics for each submission to ensure both speed and quality:

| Metric | Description | Units |
|--------|-------------|-------|
| **time** | Wall-clock training time (excluding eval) | hours |
| **val_bpb** | Validation bits-per-byte at convergence | bits/byte |
| **CORE** | DCLM CORE ensemble score | 0-1 scale |
| **Description** | Summary of approach/changes | text |
| **Commit** | Git commit hash for reproducibility | SHA |

### Current Leaderboard Progression

```mermaid
graph LR
    subgraph "Leaderboard Evolution"
        R0["Run 0<br/>OpenAI GPT-2<br/>168 hours<br/>CORE: 0.2565"]
        R1["Run 1<br/>d24 baseline<br/>3.04 hours<br/>CORE: 0.2585"]
        R2["Run 2<br/>d26 + FP8<br/>2.91 hours<br/>CORE: 0.2578"]
        R3["Run 3<br/>1M batch size<br/>2.76 hours<br/>CORE: 0.2602"]
        R4["Run 4<br/>ClimbMix data<br/>2.02 hours<br/>CORE: 0.2571"]
        R5["Run 5<br/>autoresearch r1<br/>1.80 hours<br/>CORE: 0.2690"]
        R6["Run 6<br/>autoresearch r2<br/>1.65 hours<br/>CORE: 0.2626"]
    end
    
    R0 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> R4
    R4 --> R5
    R5 --> R6
    
    R1 -."-55x speedup-".-> R0
    R6 -."-101x speedup-".-> R0
```

**Sources:** [README.md:14-22](), [dev/LEADERBOARD.md:59-154]()

---

## Metrics and Requirements

### Primary Metric: total_training_time

The leaderboard ranks by `total_training_time` reported by `wandb`. This metric is calculated as the sum of wall-clock time for all training iterations alone [dev/LEADERBOARD.md:49-49]().

- **Included**: Forward passes, backward passes, and optimizer steps [dev/LEADERBOARD.md:49-49]().
- **Excluded**: Evaluations (CORE, validation bpb), sampling, logging overhead, and checkpoint saving [dev/LEADERBOARD.md:49-49]().

### Qualification Threshold

A submission qualifies if it meets the following criteria:
1. **CORE score ≥ 0.256525**: The model must outperform the original GPT-2 (1.6B) baseline [README.md:24-24]().
2. **Standard Hardware**: Results should be obtained on an 8xH100 GPU node for fair comparison [README.md:24-24]().
3. **Miniseries Generalization**: Changes must be principled enough to generalize across different model depths, not just a single point [dev/LEADERBOARD.md:51-51]().

**Sources:** [README.md:24-26](), [dev/LEADERBOARD.md:49-51]()

---

## The Speedrun Reference Implementation

The file `runs/speedrun.sh` implements the current state-of-the-art configuration. It handles the full pipeline from data acquisition to a functional chat interface [README.md:12-12]().

### Data and Training Flow

```mermaid
graph TD
    subgraph "Data Preparation [runs/speedrun.sh]"
        D1["python -m nanochat.dataset -n 8"] --> D2["Download Initial Shards"]
        D2 --> T1["python -m scripts.tok_train"]
        T1 --> T2["Train BPE (vocab=32768)"]
        D1 --> D3["python -m nanochat.dataset -n 170 &"]
        D3 --> D4["Download Remaining Shards"]
    end

    subgraph "Training Phase [scripts.base_train]"
        T2 --> TR1["torchrun --nproc_per_node=8"]
        TR1 --> TR2["--depth=24"]
        TR2 --> TR3["--target-param-data-ratio=8"]
        TR3 --> TR4["--fp8"]
    end

    subgraph "Verification [scripts.base_eval]"
        TR4 --> EV1["CORE Metric Calculation"]
        EV1 --> EV2["Target: > 0.256525"]
    end
    
    D4 -.-> TR1
```

**Key Parameters in `speedrun.sh`:**
- **`--depth`**: Controls the size of the Transformer and auto-configures width and heads [dev/LEADERBOARD.md:29-29]().
- **`--target-param-data-ratio`**: Controls the training horizon (tokens per non-embedding parameter). The compute-optimal ratio is approximately 10.5, but `speedrun.sh` may use a lower ratio (e.g., 8) to target GPT-2 exactly [dev/LEADERBOARD.md:36-36](), [runs/speedrun.sh:73-73]().
- **`--fp8`**: Enables FP8 training using `torchao` with tensorwise scaling for Linear layers [dev/LEADERBOARD.md:117-117](), [runs/speedrun.sh:73-73]().

**Sources:** [runs/speedrun.sh:49-76](), [dev/LEADERBOARD.md:9-37](), [README.md:32-35]()

---

## Submission and Contribution Guidelines

### Contribution Workflow

1. **Configure Run**: Use `scripts.base_train` with desired optimizations. To exclude evaluation time from the primary metric, set `--core-metric-every=999999` to only evaluate at the final step [dev/LEADERBOARD.md:35-35]().
2. **Verify Performance**: Ensure the `core_metric` in the `wandb` summary exceeds the threshold [dev/LEADERBOARD.md:42-43]().
3. **Check Generalization**: Verify that the improvement holds across the "miniseries" (e.g., d12, d16, d20) using `runs/miniseries.sh` [runs/miniseries.sh:30-31]().
4. **Pull Request**: Submit a PR updating the `README.md` table and providing a detailed description in `dev/LEADERBOARD.md` [dev/LEADERBOARD.md:50-52]().

### Miniseries Requirement

Nanochat adheres to a **single complexity dial** philosophy [README.md:6-6](). Any architectural or optimizer change must be compatible with the auto-configuration system that scales hyperparameters based on `--depth` [README.md:6-6]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        S1["scripts.base_train"] -- "reads" --> S2["--depth"]
        S2 -- "passed to" --> S3["GPTConfig"]
        S3 -- "instantiates" --> S4["GPT Model"]
        S1 -- "calculates" --> S5["num_iterations"]
    end

    subgraph "Generalization Requirement"
        G1["Feature X"] -- "must work at" --> G2["d12 (GPT-1 size)"]
        G1 -- "must work at" --> G3["d24 (GPT-2 size)"]
        G1 -- "must work at" --> G4["d26+ (Current SOTA)"]
    end

    S1 -.-> G1
```

**Sources:** [README.md:6-6](), [dev/LEADERBOARD.md:50-51](), [runs/miniseries.sh:30-31]()

---

## Performance Analysis Tools

### Scaling Laws Analysis
The repository includes `runs/scaling_laws.sh` for analyzing how performance scales with compute. Researchers monitor `val_bpb` and `core_score` as functions of `total_training_time` and `total_training_flops` across various depths [runs/scaling_laws.sh:11-11](), [runs/scaling_laws.sh:45-129]().

### Miniseries Validation
The `runs/miniseries.sh` script automates the training of a range of model depths (12, 14, 16, 18, 20, 22, 24, 26) to ensure that code changes maintain scaling performance across the entire family of models [runs/miniseries.sh:31-31](). It extracts key stats like `val_bpb`, `core_score`, and `train_time_sec` into a `results.csv` for analysis [runs/miniseries.sh:39-44]().

**Sources:** [runs/miniseries.sh:30-111](), [runs/scaling_laws.sh:1-138]()

---

# Page: Performance Metrics: MFU and Throughput

# Performance Metrics: MFU and Throughput

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/common.py](nanochat/common.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)

</details>



## Purpose and Scope

This page documents the performance metrics used to measure training efficiency and inference speed in `nanochat`: **Model FLOPs Utilization (MFU)**, **Model Bandwidth Utilization (MBU)**, and **tokens per second (throughput)**. These metrics quantify how efficiently the training and inference processes utilize available GPU compute and memory resources. For evaluation of model quality, see [9.1 CORE Score and Validation Metrics](). For wall-clock time measurements in the leaderboard context, see [9.2 Time-to-GPT-2 Leaderboard]().

---

## Overview

Training and inference efficiency are measured through several complementary metrics:

| Metric | Symbol | Unit | Context | What It Measures |
|--------|--------|------|---------|------------------|
| **Throughput** | `tok_per_sec` | tokens/sec | Training/Inference | Raw data processing speed |
| **Model FLOPs Utilization** | `mfu` | percentage | Training | Hardware efficiency (actual vs theoretical peak FLOPS) |
| **Model Bandwidth Utilization** | `mbu` | percentage | Inference | Memory efficiency (actual vs theoretical peak GB/s) |
| **Time to First Token** | `ttft` | seconds | Inference | Prefill latency for the initial prompt |

These metrics are calculated during each training step and logged to both console output and `wandb`. In inference, they are used to trace the trade-off curve between latency and throughput.

**Sources:** [scripts/base_train.py:547-562](), [scripts/infer_bench.py:9-17](), [nanochat/common.py:118-121]()

---

## Training Step Performance Calculation

The core performance measurement happens within the training loop after each optimization step in `scripts/base_train.py`.

### Performance Calculation Data Flow

```mermaid
flowchart TB
    [Start] --> [Sync0]
    [Sync0] --> [T0]
    
    subgraph "Optimization Step"
        [Forward]
        [Backward]
        [Opt]
    end
    
    [T0] --> [Forward]
    [Forward] --> [Backward]
    [Backward] --> [Opt]
    [Opt] --> [Sync1]
    
    [Sync1] --> [T1]
    [T1] --> [Measure]
    
    [Measure] --> [CalcTok]
    [Measure] --> [CalcFlops]
    [CalcFlops] --> [CalcMFU]
    
    [CalcTok] --> [Log]
    [CalcMFU] --> [Log]

    [Sync0]["torch.cuda.synchronize()"]
    [T0]["t0 = time.time()"]
    [Forward]["model.forward()"]
    [Backward]["loss.backward()"]
    [Opt]["optimizer.step()"]
    [Sync1]["torch.cuda.synchronize()"]
    [T1]["t1 = time.time()"]
    [Measure]["dt = t1 - t0"]
    [CalcTok]["tok_per_sec = total_batch_size / dt"]
    [CalcFlops]["flops_per_sec = num_flops_per_token * total_batch_size / dt"]
    [CalcMFU]["mfu = 100 * flops_per_sec / (gpu_peak_flops * ddp_world_size)"]
    [Log]["Log to Console & Wandb"]
```

**Timing Methodology:**
- [scripts/base_train.py:503-504](): The timer starts with `torch.cuda.synchronize()` before the forward pass to ensure the GPU is ready.
- [scripts/base_train.py:536-539](): The timer ends with `torch.cuda.synchronize()` after the `optimizer.step()` to wait for all asynchronous GPU kernels to finish.
- The `dt` (delta time) represents the full wall-clock duration of one optimization step, including gradient accumulation if applicable [scripts/base_train.py:540]().

**Sources:** [scripts/base_train.py:503-540]()

---

## Model FLOPs Utilization (MFU)

### Definition

MFU measures what percentage of the GPU's theoretical peak FLOPS are actually being utilized during training:

```
MFU = (Actual FLOPS per second / Theoretical Peak FLOPS) × 100%
```

### Calculation Formula

In `scripts/base_train.py`, MFU is calculated as:

```python
flops_per_sec = num_flops_per_token * total_batch_size / dt
mfu = 100 * flops_per_sec / (gpu_peak_flops * ddp_world_size)
```

**Components:**
1. **`num_flops_per_token`**: Estimated FLOPs per token from `model.estimate_flops()` [scripts/base_train.py:259]().
2. **`total_batch_size`**: Tokens processed per step [scripts/base_train.py:402]().
3. **`dt`**: Time per step in seconds [scripts/base_train.py:540]().
4. **`gpu_peak_flops`**: Theoretical peak FLOPS for the specific GPU detected by `get_peak_flops()` [nanochat/common.py:224]().
5. **`ddp_world_size`**: Number of GPUs in the distributed group [scripts/base_train.py:86]().

**Sources:** [scripts/base_train.py:548-549](), [nanochat/common.py:224-278]()

---

## FLOP Estimation: `estimate_flops` Method

The `estimate_flops()` method in `nanochat/gpt.py` calculates the number of floating-point operations required to process a single token through the model architecture.

### Components of FLOP Calculation

```mermaid
graph TB
    [EstFlops] --> [Embed]
    [EstFlops] --> [Attn]
    [EstFlops] --> [MLP]
    [EstFlops] --> [Unembed]
    [EstFlops] --> [Scores]
    [Scores] --> [Window]

    [EstFlops]["GPT.estimate_flops()"]
    subgraph "Linear Operations (6N)"
        [Embed]["Token Embeddings (vocab_size * n_embd)"]
        [Attn]["Attention Projections (c_q, c_k, c_v, c_proj)"]
        [MLP]["MLP Projections (c_fc, c_proj)"]
        [Unembed]["Unembedding Head (n_embd * vocab_size)"]
    end
    subgraph "Attention Mechanism"
        [Scores]["Attention Scores (2 * n_layer * n_head * head_dim * seq_len)"]
        [Window]["Window Pattern Adjustment"]
    end
```

### Sliding Window Correction

The `estimate_flops` method accounts for sliding window attention patterns specified by `window_pattern` in `GPTConfig` [nanochat/gpt.py:29-39]().
- **"L"** (Long/Full): Standard $O(T^2)$ attention.
- **"S"** (Short/Sliding): Attention limited to a quarter window, reducing FLOPs for those layers [nanochat/gpt.py:330-334]().
The pattern is tiled across the model depth to provide an accurate estimate of total operations [nanochat/gpt.py:330-336]().

**Sources:** [nanochat/gpt.py:29-39](), [nanochat/gpt.py:314-345]()

---

## Peak FLOPS Lookup: `get_peak_flops`

The `get_peak_flops()` function in `nanochat/common.py` provides theoretical peak BF16 FLOPS for various GPU architectures by parsing the device name.

### Implementation Logic

```mermaid
flowchart LR
    [Input] --> [Parse]
    [Parse] --> [H100]
    [Parse] --> [A100]
    [Parse] --> [L40S]
    [Parse] --> [AMD]
    [Parse] --> [RTX]
    
    [H100] --> [Output]
    [A100] --> [Output]
    [L40S] --> [Output]
    [AMD] --> [Output]
    [RTX] --> [Output]
    
    [Parse] -.->|"No Match"| [Fallback]
    [Fallback] --> [Output]

    [Input]["torch.cuda.get_device_name(0)"]
    [Parse]["Pattern Match Name"]
    [H100]["H100 (SXM/PCIe)"]
    [A100]["A100 (SXM/PCIe)"]
    [L40S]["L40S / L4"]
    [AMD]["MI300X / MI250X"]
    [RTX]["RTX 4090 / 3090"]
    [Output]["Peak FLOPS (float)"]
    [Fallback]["Unknown GPU -> inf"]
```

### Peak FLOPS Table (Selected)

| GPU | BF16 Peak FLOPS | Reference |
|-----|-----------------|-----------|
| **NVIDIA H100 SXM5** | 989 TFLOPS | [nanochat/common.py:233]() |
| **NVIDIA H100 PCIe** | 756 TFLOPS | [nanochat/common.py:235]() |
| **NVIDIA A100 SXM4** | 312 TFLOPS | [nanochat/common.py:240]() |
| **AMD MI300X** | 1,307 TFLOPS | [nanochat/common.py:255]() |
| **RTX 4090** | 165 TFLOPS | [nanochat/common.py:263]() |

The function returns `float('inf')` for unknown GPUs to prevent misleading MFU calculations [nanochat/common.py:277]().

**Sources:** [nanochat/common.py:224-278]()

---

## Inference Benchmarking (MBU and Throughput)

Inference performance is measured in `scripts/infer_bench.py` across two regimes: **Prefill** (compute-bound) and **Decode** (memory-bandwidth-bound) [scripts/infer_bench.py:9-13]().

### Model Bandwidth Utilization (MBU)

MBU is the decode counterpart of training MFU. It measures achieved bytes/sec over the peak bandwidth of the GPU [scripts/infer_bench.py:15-17]().

**Calculation:**
In `scripts/infer_bench.py`, the calculation involves comparing weight and KV cache reads against the peak bandwidth [scripts/infer_bench.py:132-136]().
```python
# Every decode step reads all weights + KV cache
bytes_per_step = weight_bytes + kv_read_bytes
mbu = (bytes_per_step / step_time) / peak_bandwidth
```

### Inference Metrics

| Metric | Calculation / Definition | Code Reference |
|--------|--------------------------|----------------|
| **Weight Bytes** | `sum(p.numel() * p.element_size())` | [scripts/infer_bench.py:51-53]() |
| **KV Cache Size** | Bytes per token based on `n_layer`, `n_kv_head`, and `head_dim` | [nanochat/gpt.py:347-350]() |
| **TTFT** | Time to First Token (Prefill + first sample) | [scripts/infer_bench.py:61-68]() |
| **TPOT** | Time Per Output Token (Average decode step time) | [scripts/infer_bench.py:71-79]() |

**Sources:** [scripts/infer_bench.py:9-17](), [scripts/infer_bench.py:51-82](), [nanochat/gpt.py:347-360]()

---

## Real-Time Monitoring and Logging

### Console Output

Performance metrics appear in the training loop's console output via `print0` every step [scripts/base_train.py:562]():

```
step 01234/20000 (6.17%) | loss: 2.3456 | lrm: 1.00 | dt: 180.23ms | tok/sec: 2,912,711 | bf16_mfu: 52.34 | ...
```

### Wandb Logging

Metrics are logged to `wandb` with the following keys [scripts/base_train.py:563-575]():

| Wandb Key | Description |
|-----------|-------------|
| `train/tok_per_sec` | Tokens processed per second |
| `train/mfu` | Model FLOPs Utilization (%) |
| `train/dt` | Wall-clock duration of the optimization step (seconds) |
| `total_training_time` | Cumulative time spent in optimization (excluding first 10 steps) |

**Warmup Exclusion:** The first 10 training steps are excluded from `total_training_time` to avoid skewing the average with JIT compilation or initialization overhead [scripts/base_train.py:550-551]().

**Sources:** [scripts/base_train.py:550-575]()

---

## Optimization and Hardware Efficiency

### Efficiency Checklist

1. **Flash Attention 3 (FA3):** Integrated via `nanochat/flash_attention.py`. FA3 is significantly more efficient on Hopper GPUs. If unavailable, the system falls back to PyTorch SDPA [nanochat/flash_attention.py:11-20]().
2. **FP8 Training:** Enabled with `--fp8` [scripts/base_train.py:47](). This uses `torchao` to perform linear operations in 8-bit, typically increasing throughput on H100s.
3. **Sliding Window Attention:** Controlled by `window_pattern` [nanochat/gpt.py:39](). Patterns like "SSSL" reduce total FLOPs and memory pressure during inference.
4. **Compute Dtype:** Automatically detected via `_detect_compute_dtype()` [nanochat/common.py:17](). `bfloat16` is preferred for hardware acceleration on Ampere+ GPUs [nanochat/common.py:25]().

**Sources:** [nanochat/flash_attention.py:11-20](), [nanochat/gpt.py:39](), [nanochat/common.py:17-31](), [scripts/base_train.py:47]()

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/engine.py](nanochat/engine.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



This page documents the inference and deployment systems in nanochat. These components handle efficient text generation from trained models, including KV caching, sampling strategies, and tool integration. For information about training models, see [Base Model Pretraining](#3). For evaluation benchmarks and metrics, see [Evaluation and Benchmarking](#9).

The inference system is designed around the `Engine` class in `nanochat/engine.py`, which provides efficient generation with Flash Attention 3 compatible KV caching, batch generation support, and built-in calculator tool use.

## System Architecture Overview

The inference pipeline consists of several layers working together to transform token sequences into generated text:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["chat_cli.py<br/>Command Line Interface"]
        WEB["chat_web.py<br/>FastAPI Web Server"]
        RL["chat_rl.py<br/>Rollout Generation"]
    end
    
    subgraph "Engine Layer (engine.py)"
        ENGINE["Engine class<br/>generate()<br/>generate_batch()"]
        ROWSTATE["RowState<br/>Per-sequence tracking"]
    end
    
    subgraph "Core Generation"
        PREFILL["Prefill Phase<br/>batch=1<br/>Process prompt once"]
        DECODE["Decode Phase<br/>batch=num_samples<br/>Parallel generation"]
        SAMPLE["sample_next_token()<br/>temperature, top_k"]
    end
    
    subgraph "Memory Management"
        KVCACHE["KVCache class<br/>Flash Attention 3<br/>B,T,H,D layout"]
        PREFILL_CACHE["kv_cache_prefill<br/>batch=1"]
        DECODE_CACHE["kv_cache_decode<br/>batch=num_samples"]
    end
    
    subgraph "Model Layer"
        GPT["GPT.forward()<br/>flash_attn_with_kvcache"]
    end
    
    subgraph "Tool System"
        CALC["use_calculator()<br/>Safe eval"]
        FORCED["forced_tokens deque<br/>Token injection"]
    end
    
    CLI --> ENGINE
    WEB --> ENGINE
    RL --> ENGINE
    
    ENGINE --> PREFILL
    ENGINE --> ROWSTATE
    
    PREFILL --> PREFILL_CACHE
    PREFILL --> GPT
    
    PREFILL_CACHE -.replicate.-> DECODE_CACHE
    
    DECODE_CACHE --> GPT
    DECODE --> GPT
    DECODE --> SAMPLE
    
    SAMPLE --> ROWSTATE
    ROWSTATE --> FORCED
    ROWSTATE --> CALC
    
    KVCACHE -.instantiate.-> PREFILL_CACHE
    KVCACHE -.instantiate.-> DECODE_CACHE
```

**Diagram: Inference System Component Relationships**

Sources: [nanochat/engine.py:1-12](), [nanochat/engine.py:82-138](), [nanochat/engine.py:160-168](), [nanochat/engine.py:169-351](), [scripts/chat_rl.py:74-75](), [scripts/chat_cli.py:34-35]()

### Two-Phase Generation Strategy

The `Engine` implements a two-phase generation approach to maximize efficiency when generating multiple samples:

| Phase | Batch Size | Purpose | KV Cache |
|-------|------------|---------|----------|
| Prefill | 1 | Process prompt tokens once | `kv_cache_prefill` |
| Decode | `num_samples` | Generate tokens in parallel | `kv_cache_decode` |

This strategy avoids redundant computation by processing the prompt only once, then replicating the KV cache to enable parallel generation of multiple samples [nanochat/engine.py:193-217](). This is heavily utilized during RL rollouts to generate multiple candidate responses for a single prompt [scripts/chat_rl.py:106-113]().

Sources: [nanochat/engine.py:193-217](), [scripts/chat_rl.py:106-113]()

## Inference Engine and KV Cache <a name="10.1"></a>

### Engine Class

The `Engine` class ([nanochat/engine.py:169-351]()) is the main interface for text generation. It coordinates the model, tokenizer, KV cache, and sampling logic. It uses a `RowState` object per batch element to track sequence progression, Python block status, and tool usage status [nanochat/engine.py:160-168]().

### KVCache Architecture

The `KVCache` class ([nanochat/engine.py:82-138]()) provides Flash Attention 3 compatible caching. Unlike Flash Attention 2, FA3 requires a specific tensor layout and in-place updates.

**Key differences from FA2:**

| Aspect | FA2 Style | FA3 Style (nanochat) |
|--------|-----------|---------------------|
| Layout | `(B, H, T, D)` | `(B, T, H, D)` |
| Update | Manual slicing | In-place via `flash_attn_with_kvcache` |
| Position Tracking | Manual | `cache_seqlens` tensor (int32) |

The `prefill()` method [nanochat/engine.py:123-138]() is critical for batch generation; it copies the prompt's KV state from a `batch=1` cache into a larger multi-sample cache, ensuring each sample can then diverge independently [tests/test_engine.py:158-199]().

For details, see [Inference Engine and KV Cache](#10.1).

Sources: [nanochat/engine.py:82-138](), [tests/test_engine.py:84-156](), [tests/test_engine.py:158-199]()

## Text Generation and Sampling <a name="10.2"></a>

### generate() and generate_batch()

The `Engine` provides two primary generation interfaces:
- `generate()`: A streaming generator yielding tokens and masks as they are produced [nanochat/engine.py:176-298]().
- `generate_batch()`: A wrapper that accumulates full sequences and handles terminal token stripping [nanochat/engine.py:300-351](). This is used by RL training scripts to gather rollouts [scripts/chat_rl.py:106-113]().

### Sampling Strategies

The `sample_next_token()` function [nanochat/engine.py:141-157]() supports:
- **Greedy Decoding**: Used when `temperature=0.0` [nanochat/engine.py:144-145]().
- **Temperature Scaling**: Adjusts probability distribution sharpness [nanochat/engine.py:149-154]().
- **Top-K Filtering**: Limits sampling to the most likely `k` tokens [nanochat/engine.py:146-152]().

Reproducibility is maintained via a `torch.Generator` initialized with a user-provided `seed` [nanochat/engine.py:183-184](). For details, see [Text Generation and Sampling](#10.2).

Sources: [nanochat/engine.py:141-157](), [nanochat/engine.py:176-351](), [tests/test_engine.py:201-224](), [scripts/chat_rl.py:106-113]()

## Calculator Tool Integration <a name="10.3"></a>

The model can perform calculations by emitting `<|python_start|>` and `<|python_end|>` tokens [nanochat/engine.py:252-278]().

**Safety and Execution:**
- **`use_calculator()`**: Safely evaluates math or string `.count()` expressions using a restricted environment [nanochat/engine.py:46-80](). It explicitly disallows dangerous patterns like `import` or `exec` [nanochat/engine.py:67-72]().
- **`timeout()`**: Enforces a time limit on execution via `signal.alarm` to prevent hangs [nanochat/engine.py:25-44]().
- **Forced Injection**: Once an expression is evaluated, the result is queued in `RowState.forced_tokens` and injected into the sequence, bypassing sampling [nanochat/engine.py:241-246]().

For details, see [Calculator Tool Integration and Code Execution](#10.3).

Sources: [nanochat/engine.py:25-80](), [nanochat/engine.py:160-168](), [nanochat/engine.py:241-278]()

## Chat Interfaces (CLI and Web) <a name="10.4"></a>

Nanochat provides high-level scripts for interacting with models:

### CLI Interface (chat_cli.py)
The `chat_cli.py` script provides an interactive terminal interface. It manages a `conversation_tokens` list that tracks the chat history, appending user and assistant special tokens to maintain the chat format [scripts/chat_cli.py:43-96]().

### Web-to-Engine Bridge

```mermaid
graph LR
    subgraph "Web Layer (chat_web.py)"
        API["FastAPI /chat/completions"]
        POOL["WorkerPool"]
        WORKER["Worker (GPU N)"]
    end
    
    subgraph "Engine Layer (engine.py)"
        ENG["Engine instance"]
        TOK["Tokenizer"]
    end
    
    subgraph "Generation"
        GEN["Engine.generate()"]
        STREAM["AsyncGenerator"]
    end
    
    API --> POOL
    POOL --> WORKER
    WORKER --> ENG
    WORKER --> TOK
    ENG --> GEN
    GEN --> STREAM
    STREAM --> API
```

**Diagram: Web Server to Inference Engine Mapping**

For details, see [Chat Interfaces (CLI and Web)](#10.4).

Sources: [scripts/chat_cli.py:34-96](), [nanochat/engine.py:176-180]()

---

# Page: Inference Engine and KV Cache

# Inference Engine and KV Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/engine.py](nanochat/engine.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



## Purpose and Scope

This document describes the inference system used to generate text from trained nanochat models. It covers the `Engine` class architecture and the `KVCache` implementation that enables efficient batch generation through a two-phase prefill/decode strategy. The engine is designed to be purely token-based, agnostic of string tokenization, and optimized for performance.

**Sources:** [nanochat/engine.py:1-12]()

---

## System Architecture Overview

The inference system consists of three main components that work together to generate token sequences efficiently:

**Diagram: Inference System Component Relationships**

```mermaid
graph TB
    subgraph "User Code"
        [SCRIPT_ENTRY]["chat_cli.py / chat_web.py / base_eval.py"]
    end
    
    subgraph "nanochat/engine.py"
        [ENGINE_CLS]["Engine Class"]
        [KVCACHE_CLS]["KVCache Class"]
        [ROWSTATE_CLS]["RowState Class"]
        [SAMPLE_FUNC]["sample_next_token()"]
    end
    
    subgraph "nanochat/gpt.py"
        [GPT_MOD]["GPT Model"]
        [TBLOCKS]["TransformerBlock[]"]
    end
    
    subgraph "nanochat/tokenizer.py"
        [TOK_CLS]["Tokenizer"]
    end
    
    [SCRIPT_ENTRY] -->|"initialize"| [ENGINE_CLS]
    [SCRIPT_ENTRY] -->|"calls generate() or generate_batch()"| [ENGINE_CLS]
    
    [ENGINE_CLS] -->|"stores reference"| [GPT_MOD]
    [ENGINE_CLS] -->|"stores reference"| [TOK_CLS]
    [ENGINE_CLS] -->|"creates & manages"| [KVCACHE_CLS]
    [ENGINE_CLS] -->|"creates per-sample"| [ROWSTATE_CLS]
    [ENGINE_CLS] -->|"uses for sampling"| [SAMPLE_FUNC]
    
    [ENGINE_CLS] -->|"calls forward(ids, kv_cache)"| [GPT_MOD]
    [GPT_MOD] -->|"processes layers"| [TBLOCKS]
    [TBLOCKS] -->|"updates cache in-place"| [KVCACHE_CLS]
    
    [KVCACHE_CLS] -->|"stores k_cache, v_cache"| [KVCACHE_CLS]
    [KVCACHE_CLS] -->|"tracks cache_seqlens"| [KVCACHE_CLS]
```

**Sources:** [nanochat/engine.py:82-90](), [nanochat/engine.py:160-175](), [tests/test_engine.py:25-48]()

---

## KVCache: Flash Attention 3 Compatible Cache

The `KVCache` class implements a key-value cache specifically designed for Flash Attention 3's `flash_attn_with_kvcache` API. It differs significantly from FA2-style caches in tensor layout and update semantics.

### Tensor Layout and Structure

**Key design characteristics:**

| Aspect | Flash Attention 3 (nanochat) | Flash Attention 2 (legacy) |
|--------|------------------------------|----------------------------|
| Tensor shape | `(B, T, H, D)` | `(B, H, T, D)` |
| Update mechanism | In-place during `flash_attn_with_kvcache` | Manual copy after attention |
| Position tracking | Per-batch via `cache_seqlens` (int32) | Single global position |

The cache pre-allocates tensors for the maximum sequence length:

```python
# (n_layers, B, T, H, D)
self.k_cache = torch.zeros(num_layers, batch_size, seq_len, num_heads, head_dim, device=device, dtype=dtype)
self.v_cache = torch.zeros(num_layers, batch_size, seq_len, num_heads, head_dim, device=device, dtype=dtype)
# Current sequence length per batch element
self.cache_seqlens = torch.zeros(batch_size, dtype=torch.int32, device=device)
```

**Sources:** [nanochat/engine.py:82-102]()

### KVCache Methods and Lifecycle

**Diagram: KVCache Method Usage During Generation**

```mermaid
graph LR
    [INIT_METH]["__init__()"]
    [RESET_METH]["reset()"]
    [GETLAYER_METH]["get_layer_cache(layer_idx)"]
    [ADVANCE_METH]["advance(num_tokens)"]
    [GETPOS_METH]["get_pos()"]
    [PREFILL_METH]["prefill(other)"]
    
    [INIT_METH] -->|"creates cache tensors"| [RESET_METH]
    [RESET_METH] -->|"zeros cache_seqlens"| [GETPOS_METH]
    [GETPOS_METH] -->|"returns cache_seqlens[0]"| [GETPOS_METH]
    
    [INIT_METH] -->|"during generation"| [GETLAYER_METH]
    [GETLAYER_METH] -->|"returns (k_cache[layer], v_cache[layer])"| [ADVANCE_METH]
    [ADVANCE_METH] -->|"cache_seqlens += num_tokens"| [GETPOS_METH]
    
    [INIT_METH] -->|"for batch replication"| [PREFILL_METH]
    [PREFILL_METH] -->|"copies K/V from other cache"| [ADVANCE_METH]
```

**Method descriptions:**

| Method | Purpose | Usage |
|--------|---------|-------|
| `__init__` | Allocate cache tensors | Called once per generation request |
| `reset()` | Zero out `cache_seqlens` | Resets cache to empty state |
| `get_pos()` | Returns current position (assumes all batch elements at same position) | Query current cache fill level |
| `get_layer_cache(layer_idx)` | Returns `(k_cache[layer], v_cache[layer])` views | Called by each transformer layer |
| `advance(num_tokens)` | Increments `cache_seqlens` by `num_tokens` | Called after model forward pass |
| `prefill(other)` | Copies cached KV from another cache | Enables cache replication for batch generation |

**Sources:** [nanochat/engine.py:106-134](), [tests/test_engine.py:84-122]()

### Cache Prefill for Batch Generation

The `prefill()` method enables efficient batch generation by copying a batch=1 cache to a batch=N cache. This is critical for generating multiple samples from a single prompt without re-computing the prompt KV values for every sample.

**Diagram: Cache Prefill Process**

```mermaid
sequenceDiagram
    participant SRC as "Source Cache (B=1)"
    participant DST as "Dest Cache (B=N)"
    
    Note over SRC: Prefill phase completed<br/>cache_seqlens = [16]<br/>k_cache[:,:,:16,:,:] filled
    
    SRC->>DST: prefill(src_cache)
    
    Note over DST: Assert get_pos() == 0
    Note over DST: Assert dimensions match
    
    DST->>DST: Copy k_cache[:,:,:16,:,:]
    DST->>DST: Copy v_cache[:,:,:16,:,:]
    DST->>DST: cache_seqlens.fill_(16)
    
    Note over DST: Ready for batch decode<br/>all N samples start from<br/>same prompt state
```

This design allows a single prefill pass for the prompt, then parallel generation of multiple samples. It also handles the "smear" state (previous token's normalized embedding) by expanding the `prev_embedding` from the source cache to the destination batch size.

**Sources:** [nanochat/engine.py:123-138](), [tests/test_engine.py:124-156]()

---

## Engine Class: Orchestrating Inference

The `Engine` class coordinates model forward passes, KV cache management, and token generation logic.

### Initialization and Dependencies

The `Engine` is initialized with a model and a tokenizer. The tokenizer is required specifically for handling tool-use logic (like the calculator), where the engine must decode and encode tokens to interact with Python evaluation.

**Sources:** [nanochat/engine.py:169-173]()

### Two-Phase Generation Architecture

The `generate()` method implements a two-phase strategy to maximize efficiency:

**Diagram: Two-Phase Generation Flow**

```mermaid
graph TB
    [START_NODE]["Input: tokens (list of int)<br/>num_samples=N"]
    
    subgraph "Phase 1: Prefill (Batch=1)"
        [CREATE1]["Create KVCache(batch_size=1,<br/>seq_len=len(tokens))"]
        [FORWARD1]["model.forward(tokens,<br/>kv_cache=prefill_cache)"]
        [LOGITS1]["Extract logits[:,-1,:]<br/>from last position"]
        [EXPAND_NODE]["Expand logits to<br/>(num_samples, vocab_size)"]
    end
    
    subgraph "Phase 2: Decode (Batch=N)"
        [CREATE2]["Create KVCache(batch_size=N,<br/>seq_len=hint)"]
        [REPLICATE_NODE]["decode_cache.prefill(<br/>prefill_cache)"]
        [INITSTATE_NODE]["Create N × RowState"]
        
        [LOOP_NODE]["Generation Loop"]
        [SAMPLE_NODE]["Sample next_ids for<br/>each batch element"]
        [PROCESS_NODE]["Process each row:<br/>forced tokens, tool logic,<br/>completion check"]
        [FORWARD2]["model.forward([next_ids],<br/>kv_cache=decode_cache)"]
        [YIELD_NODE]["Yield (token_column,<br/>token_masks)"]
    end
    
    [START_NODE] --> [CREATE1]
    [CREATE1] --> [FORWARD1]
    [FORWARD1] --> [LOGITS1]
    [LOGITS1] --> [EXPAND_NODE]
    
    [EXPAND_NODE] --> [CREATE2]
    [CREATE2] --> [REPLICATE_NODE]
    [REPLICATE_NODE] --> [INITSTATE_NODE]
    
    [INITSTATE_NODE] --> [LOOP_NODE]
    [LOOP_NODE] --> [SAMPLE_NODE]
    [SAMPLE_NODE] --> [PROCESS_NODE]
    [PROCESS_NODE] --> [FORWARD2]
    [FORWARD2] --> [YIELD_NODE]
    [YIELD_NODE] -->|"continue until<br/>max_tokens or<br/>all completed"| [LOOP_NODE]
```

**Phase 1 (Prefill):** Processes the prompt with batch=1 to fill the KV cache efficiently. The last logit is expanded to `num_samples` to allow independent sampling for each row. This ensures that when generating multiple samples, each sample gets an independently sampled first token.

**Phase 2 (Decode):** Replicates the cache to batch=N and generates tokens in parallel for all samples.

**Sources:** [nanochat/engine.py:182-275](), [tests/test_engine.py:158-199]()

---

## Generation State Management

### RowState: Per-Sample State Tracking

Each generated sample maintains its own state through the `RowState` class. This allows the engine to handle samples that finish at different times or trigger tool use independently.

**Diagram: RowState Usage in Generation Loop**

```mermaid
graph TB
    [ROWSTATES_NODE]["row_states = [RowState(tokens.copy())<br/>for _ in range(num_samples)]"]
    
    [LOOP_GEN]["For each generation step"]
    
    [SAMPLE_STEP]["Sample next_ids from logits"]
    
    [PROCESS_STEP]["For i, state in enumerate(row_states)"]
    
    [CHECKFORCED_NODE]{"state.forced_tokens<br/>not empty?"}
    [USEFORCED_NODE]["next_token = state.forced_tokens.popleft()<br/>mask = 0"]
    [USESAMPLED_NODE]["next_token = sampled_tokens[i]<br/>mask = 1"]
    
    [APPEND_NODE]["state.current_tokens.append(next_token)"]
    
    [CHECKEND_NODE]{"next_token in<br/>[assistant_end, bos]?"}
    [COMPLETE_NODE]["state.completed = True"]
    
    [ADDCOL_NODE]["token_column.append(next_token)<br/>token_masks.append(mask)"]
    
    [ROWSTATES_NODE] --> [LOOP_GEN]
    [LOOP_GEN] --> [SAMPLE_STEP]
    [SAMPLE_STEP] --> [PROCESS_STEP]
    [PROCESS_STEP] --> [CHECKFORCED_NODE]
    [CHECKFORCED_NODE] -->|"Yes"| [USEFORCED_NODE]
    [CHECKFORCED_NODE] -->|"No"| [USESAMPLED_NODE]
    [USEFORCED_NODE] --> [APPEND_NODE]
    [USESAMPLED_NODE] --> [APPEND_NODE]
    [APPEND_NODE] --> [CHECKEND_NODE]
    [CHECKEND_NODE] -->|"Yes"| [COMPLETE_NODE]
    [CHECKEND_NODE] -->|"No"| [ADDCOL_NODE]
    [COMPLETE_NODE] --> [ADDCOL_NODE]
    [ADDCOL_NODE] -->|"Next row"| [PROCESS_STEP]
    [ADDCOL_NODE] -->|"All rows done"| [LOOP_GEN]
```

The `forced_tokens` deque enables tool use by injecting calculator results or control tokens into the generation stream.

**Sources:** [nanochat/engine.py:160-168](), [nanochat/engine.py:236-267]()

### Generation Termination Conditions

Generation stops when any of these conditions is met:

1. **Max tokens reached:** The loop iterates up to `max_tokens`.
2. **All samples completed:** `all(state.completed for state in row_states)`.

A sample completes when it generates:
- `<|assistant_end|>` token (normal conversation end)
- `<|bos|>` token (beginning-of-sequence, often used as a stop signal in base models)

**Sources:** [nanochat/engine.py:224-230](), [nanochat/engine.py:247-249]()

---

## Generation Methods

### generate(): Streaming Token Generation

The `generate` method returns a generator that yields `(token_column, token_masks)` tuples. 
- `token_column`: A list of token IDs (one per sample).
- `token_masks`: A list of integers (1 if sampled, 0 if forced).

**Sources:** [nanochat/engine.py:182-275]()

### generate_batch(): Non-Streaming Wrapper

This is a convenience wrapper that collects all generated tokens into lists and returns `(results, masks)`. It automatically filters out terminal tokens (`assistant_end`, `bos`) from the final output for a cleaner API result.

**Sources:** [nanochat/engine.py:276-298]()

---

## Device and Dtype Management

The Engine handles device and dtype selection for KV cache allocation based on the model's location. If the model is on a CUDA device, it defaults to `torch.bfloat16` to leverage hardware acceleration; otherwise, it falls back to `torch.float32`.

**Sources:** [nanochat/engine.py:188-194]()

---

## Integration with Model Forward Pass

The Engine coordinates with the GPT model's forward method to update the KV cache during each step of decoding.

**Diagram: Model-Cache Interaction During Decode**

```mermaid
sequenceDiagram
    participant E as "Engine"
    participant M as "GPT Model"
    participant KC as "KVCache"
    
    E->>KC: cache_seqlens = [10, 10, ..., 10]
    E->>M: forward(ids=[next_ids], kv_cache)
    
    Note over M: Process layers...
    M->>KC: get_layer_cache(layer_idx)
    Note over M: FA3 updates cache in-place
    
    M->>E: logits (B, 1, vocab_size)
    
    E->>KC: advance(1)
    Note over KC: cache_seqlens += 1<br/>now [11, 11, ..., 11]
```

**Sources:** [nanochat/engine.py:273-274](), [tests/test_engine.py:39-47]()

---

## Testing and Validation

The test suite validates critical Engine behaviors, ensuring that the complex logic of cache replication and tool injection functions correctly.

| Test | Purpose | File |
|------|---------|------|
| `test_kv_cache_basic()` | Validates initialization, `advance`, `reset`, and layer view retrieval. | [tests/test_engine.py:84-122]() |
| `test_kv_cache_prefill()` | Ensures `prefill()` correctly copies data and updates position across different cache sizes. | [tests/test_engine.py:124-156]() |
| `test_multi_sample_first_token_diversity()` | Verifies that first tokens are independently sampled rather than broadcasted. | [tests/test_engine.py:158-199]() |
| `test_seed_reproducibility()` | Confirms that setting a seed produces deterministic results across multiple runs. | [tests/test_engine.py:201-212]() |

**Sources:** [tests/test_engine.py:1-212]()

---

# Page: Text Generation and Sampling

# Text Generation and Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/engine.py](nanochat/engine.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



This document describes the text generation and sampling system implemented in the `Engine` class. It covers the core sampling strategies (temperature, top-k), the streaming generation workflow, per-row state tracking, forced token injection, and the tool use state machine that enables calculator functionality during generation.

For information about KV cache management and the prefill-replicate-decode pattern, see [10.1 Inference Engine and KV Cache](). For calculator tool implementation details, see [10.3 Calculator Tool Integration and Code Execution]().

---

## Sampling Strategies

The `sample_next_token()` function implements three sampling modes: greedy decoding, temperature-scaled sampling, and top-k sampling.

**Sampling Modes:**

| Mode | Condition | Behavior |
|------|-----------|----------|
| Greedy | `temperature == 0.0` | Deterministic argmax over logits [nanochat/engine.py:144-145]() |
| Temperature-scaled | `temperature > 0.0`, `top_k == None` | Softmax over `logits / temperature`, multinomial sample [nanochat/engine.py:153-156]() |
| Top-k | `temperature > 0.0`, `top_k > 0` | Softmax over top-k logits scaled by temperature, multinomial sample [nanochat/engine.py:146-152]() |

**Implementation Details:**

```python
sample_next_token(logits, rng, temperature=1.0, top_k=None) -> (B, 1) tensor
```

The function accepts logits of shape `(B, vocab_size)` and returns a tensor of shape `(B, 1)` containing the sampled token indices [nanochat/engine.py:141-142](). Each row in the batch is sampled independently using the provided `torch.Generator` for reproducibility [nanochat/engine.py:151]().

**Temperature Scaling:**
- `temperature = 0.0`: Deterministic, always selects the token with highest logit [nanochat/engine.py:145]()
- `temperature < 1.0`: Sharpens distribution, favoring high-probability tokens.
- `temperature = 1.0`: Unmodified softmax distribution.
- `temperature > 1.0`: Flattens distribution, increasing diversity.

**Top-k Filtering:**
When `top_k` is specified, only the k tokens with highest logits are considered for sampling [nanochat/engine.py:147-148](). The top-k values are extracted, scaled by temperature, and normalized to form a probability distribution [nanochat/engine.py:149-150]().

**Sources:** [nanochat/engine.py:140-157]()

---

## The generate() Method Workflow

The `generate()` method implements a single-prefill, multi-sample generation pattern. It performs one forward pass to process the prompt tokens, then replicates the resulting KV cache across multiple sample rows for parallel generation.

```mermaid
flowchart TD
    START["generate(tokens, num_samples)"] --> SETUP["Setup: device, dtype, rng, special tokens"]
    SETUP --> PREFILL["Prefill Phase: batch=1 forward pass<br/>Create kv_cache_prefill"]
    PREFILL --> EXPAND["Expand logits[:, -1, :]<br/>to (num_samples, vocab_size)"]
    EXPAND --> REPLICATE["Create kv_cache_decode with batch=num_samples<br/>Call kv_cache_decode.prefill(kv_cache_prefill)"]
    REPLICATE --> INIT["Initialize row_states[i] for each sample<br/>RowState(tokens.copy())"]
    
    INIT --> LOOP_START{Main Loop}
    LOOP_START --> CHECK_MAX{"num_generated >= max_tokens?"}
    CHECK_MAX -->|Yes| END[Return]
    CHECK_MAX -->|No| CHECK_COMPLETE{"All rows completed?"}
    CHECK_COMPLETE -->|Yes| END
    CHECK_COMPLETE -->|No| SAMPLE["sample_next_token(logits)<br/>Returns (B, 1) sampled_tokens"]
    
    SAMPLE --> PROCESS_ROWS["For each row i:"]
    PROCESS_ROWS --> CHECK_FORCED{"len(forced_tokens) > 0?"}
    CHECK_FORCED -->|Yes| USE_FORCED["next_token = forced_tokens.popleft()<br/>mask = 0"]
    CHECK_FORCED -->|No| USE_SAMPLED["next_token = sampled_tokens[i]<br/>mask = 1"]
    USE_FORCED --> UPDATE_STATE["state.current_tokens.append(next_token)"]
    USE_SAMPLED --> UPDATE_STATE
    
    UPDATE_STATE --> CHECK_TERMINAL{"next_token == assistant_end<br/>or bos?"}
    CHECK_TERMINAL -->|Yes| MARK_COMPLETE["state.completed = True"]
    CHECK_TERMINAL -->|No| TOOL_CHECK["Handle tool logic:<br/>python_start/end detection"]
    MARK_COMPLETE --> TOOL_CHECK
    
    TOOL_CHECK --> YIELD["yield token_column, token_masks"]
    YIELD --> FORWARD["ids = tensor(token_column)<br/>logits = model.forward(ids, kv_cache_decode)"]
    FORWARD --> LOOP_START
```

**Diagram: generate() Method Execution Flow**

**Key Design Decisions:**

1. **Single Prefill:** The prompt is processed once with `batch_size=1` to minimize computation [nanochat/engine.py:199-204](). The resulting `kv_cache_prefill` contains the cached keys and values for all prompt tokens.
2. **KV Cache Replication:** The `kv_cache_decode.prefill(kv_cache_prefill)` call copies the cached prompt state to all sample rows [nanochat/engine.py:214](). This enables parallel generation of multiple samples from the same prompt without recomputing attention over the prompt tokens [nanochat/engine.py:123-138]().
3. **Streaming Interface:** The method yields `(token_column, token_masks)` tuples at each generation step [nanochat/engine.py:269](). `token_column` is a list of length `num_samples` containing the next token for each row. `token_masks` indicates whether each token was sampled (1) or forced (0).
4. **Independent Sampling:** The prefill logits are expanded to `(num_samples, vocab_size)` before the first sampling step, ensuring each row gets an independently sampled first token [nanochat/engine.py:206](). This fixes a bug where the first token was broadcast to all rows [tests/test_engine.py:158-170]().

**Sources:** [nanochat/engine.py:170-276](), [tests/test_engine.py:158-198]()

---

## Per-Row State Management

The `RowState` class tracks the generation state for each sample row independently. This enables features like forced token injection, tool use, and per-row completion tracking.

```mermaid
classDiagram
    class RowState {
        +list current_tokens
        +deque forced_tokens
        +bool in_python_block
        +list python_expr_tokens
        +bool completed
        +__init__(current_tokens=None)
    }
    
    class Engine {
        -model
        -tokenizer
        -list~RowState~ row_states
        +generate(tokens, num_samples, ...)
        +generate_batch(tokens, num_samples, ...)
    }
    
    Engine --> RowState : "creates num_samples instances"
```

**Diagram: RowState Class and Engine Relationship**

**State Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `current_tokens` | `list[int]` | Complete token sequence generated so far (includes prompt) [nanochat/engine.py:163]() |
| `forced_tokens` | `deque[int]` | Queue of tokens to inject before next sampled token [nanochat/engine.py:164]() |
| `in_python_block` | `bool` | Flag indicating whether currently inside `<|python_start|>...<|python_end|>` [nanochat/engine.py:165]() |
| `python_expr_tokens` | `list[int]` | Accumulated tokens of Python expression for calculator [nanochat/engine.py:166]() |
| `completed` | `bool` | Flag set when `<|assistant_end|>` or `<|bos|>` is generated [nanochat/engine.py:167]() |

**State Transitions:**

1. **Initialization:** `RowState(tokens.copy())` creates a copy of the prompt tokens for each sample row [nanochat/engine.py:217]().
2. **Token Addition:** After each generation step, `state.current_tokens.append(next_token)` records the generated token [nanochat/engine.py:246]().
3. **Completion:** When `next_token == assistant_end or next_token == bos`, the row is marked `completed = True` [nanochat/engine.py:248-249](). The generation loop continues but skips completed rows [nanochat/engine.py:230-231]().
4. **Tool Use:** The `in_python_block` flag is toggled when `<|python_start|>` or `<|python_end|>` tokens are encountered [nanochat/engine.py:252-267](). While inside a Python block, tokens are accumulated in `python_expr_tokens` for later evaluation [nanochat/engine.py:255]().

**Sources:** [nanochat/engine.py:160-168](), [nanochat/engine.py:217-268]()

---

## Forced Token Injection Mechanism

Forced token injection allows the engine to override the sampling process and insert predetermined tokens into the generation stream. This is used primarily for tool use, where the calculator's output tokens must be injected after evaluating a Python expression.

```mermaid
flowchart LR
    SAMPLE["sample_next_token(logits)"] --> CHECK{"len(forced_tokens) > 0?"}
    CHECK -->|Yes| POP["next_token = forced_tokens.popleft()<br/>mask = 0 (forced)"]
    CHECK -->|No| USE["next_token = sampled_tokens[i]<br/>mask = 1 (sampled)"]
    POP --> APPEND["state.current_tokens.append(next_token)"]
    USE --> APPEND
    APPEND --> FORWARD["Forward pass with next_token"]
    
    CALC["Calculator evaluates expression"] -.->|"Enqueues result tokens"| QUEUE["forced_tokens.append(output_start)<br/>forced_tokens.extend(result_tokens)<br/>forced_tokens.append(output_end)"]
    QUEUE -.->|"Next iteration"| CHECK
```

**Diagram: Forced Token Injection Flow**

**Priority Mechanism:**

The forced tokens queue has strict priority over sampling [nanochat/engine.py:238-244](). At each generation step:

1. Check if `len(state.forced_tokens) > 0` [nanochat/engine.py:238]()
2. If yes, dequeue and use the forced token (set `mask = 0`) [nanochat/engine.py:239-240]()
3. If no, use the sampled token from `sample_next_token()` (set `mask = 1`) [nanochat/engine.py:242-243]()

The `token_masks` array indicates whether each token was sampled (1) or forced (0) [nanochat/engine.py:269](). This is important for evaluation metrics that need to distinguish between model-generated and tool-injected tokens.

**Use Cases:**

1. **Calculator Output:** When a Python expression is evaluated, the result is tokenized and enqueued as forced tokens wrapped in `<|output_start|>...<|output_end|>` markers [nanochat/engine.py:264-267]().
2. **Future Extensions:** The mechanism supports other tool outputs, guided generation, or constrained decoding patterns.

**Sources:** [nanochat/engine.py:238-268]()

---

## Tool Use State Machine

The engine implements a state machine that detects Python code blocks, evaluates them using the calculator, and injects the results back into the generation stream.

```mermaid
stateDiagram-v2
    [*] --> Normal : "in_python_block = False"
    
    Normal --> InPython : "<|python_start|> sampled<br/>in_python_block = True<br/>python_expr_tokens = []"
    
    InPython --> InPython : "Other token sampled<br/>python_expr_tokens.append(token)"
    
    InPython --> Normal : "<|python_end|> sampled<br/>in_python_block = False<br/>expr = decode(python_expr_tokens)<br/>result = use_calculator(expr)<br/>if result: enqueue forced tokens"
    
    Normal --> Normal : "Other tokens (normal generation)"
    
    Normal --> [*] : "<|assistant_end|> or <|bos|><br/>state.completed = True"
```

**Diagram: Tool Use State Machine**

**Special Token Protocol:**

| Token | Purpose |
|-------|---------|
| `<|python_start|>` | Begin Python expression (enter tool mode) [nanochat/engine.py:186]() |
| `<|python_end|>` | End Python expression (evaluate and inject result) [nanochat/engine.py:187]() |
| `<|output_start|>` | Begin calculator output (forced token) [nanochat/engine.py:188]() |
| `<|output_end|>` | End calculator output (forced token) [nanochat/engine.py:189]() |
| `<|assistant_end|>` | End assistant turn (row completion) [nanochat/engine.py:190]() |
| `<|bos|>` | Beginning of sequence (row completion) [nanochat/engine.py:191]() |

**State Machine Logic:**

1. **Entering Python Block:** When `<|python_start|>` is sampled [nanochat/engine.py:252]():
   - Set `state.in_python_block = True` [nanochat/engine.py:253]()
   - Initialize `state.python_expr_tokens = []` [nanochat/engine.py:254]()
2. **Accumulating Expression:** While `in_python_block == True`:
   - Append each sampled token to `python_expr_tokens` [nanochat/engine.py:255]()
3. **Exiting Python Block:** When `<|python_end|>` is sampled [nanochat/engine.py:256]():
   - Set `state.in_python_block = False` [nanochat/engine.py:257]()
   - Decode `python_expr_tokens` to string: `expr = self.tokenizer.decode(state.python_expr_tokens)` [nanochat/engine.py:258]()
   - Evaluate: `result = use_calculator(expr)` [nanochat/engine.py:259]()
   - If result is not None, enqueue forced tokens [nanochat/engine.py:263-267]().

**Sources:** [nanochat/engine.py:252-267](), [nanochat/engine.py:186-192]()

---

## Batch Generation Mode

The `generate_batch()` method provides a non-streaming interface that returns complete token sequences after generation finishes. It wraps the streaming `generate()` method and filters out terminal tokens [nanochat/engine.py:277-299]().

**Key Differences from generate():**

| Aspect | `generate()` | `generate_batch()` |
|--------|-------------|-------------------|
| Interface | Streaming (yields per-token) | Batch (returns complete sequences) |
| Returns | `(token_column, token_masks)` generator | `(results, masks)` lists |
| Terminal Tokens | Included in stream | Filtered out from results [nanochat/engine.py:291]() |
| Use Case | Interactive chat, real-time display | Evaluation, benchmarking |

**Completion Detection:**

The method tracks which rows have completed and stops accumulating tokens after `<|assistant_end|>` or `<|bos|>` is encountered [nanochat/engine.py:290-292](). The terminal tokens themselves are excluded from the results.

**Sources:** [nanochat/engine.py:277-299]()

---

## Sampling Reproducibility and Testing

The engine supports deterministic generation through seed control and `temperature=0` mode. Several test cases verify correct behavior.

**Reproducibility Guarantees:**

1. **Same Seed:** Calling `generate()` with the same seed and parameters produces identical token sequences [tests/test_engine.py:201-211]().
2. **Temperature=0:** Greedy decoding is deterministic regardless of seed [tests/test_engine.py:214-223]().
3. **Independent Samples:** Each sample row uses independent random draws from the same generator [tests/test_engine.py:158-198]().

**Test Coverage:**

| Test | File | Purpose |
|------|------|---------|
| `test_multi_sample_first_token_diversity` | tests/test_engine.py:158-198 | Verifies first token is independently sampled per row |
| `test_seed_reproducibility` | tests/test_engine.py:201-211 | Same seed produces identical output |
| `test_temperature_zero_determinism` | tests/test_engine.py:214-223 | Temperature=0 is deterministic |
| `test_max_tokens_respected` | tests/test_engine.py:226-235 | Generation stops at max_tokens |

**Sources:** [tests/test_engine.py:158-267](), [nanochat/engine.py:206]()

---

## Integration with Model and Tokenizer

The `Engine` class requires both a model and tokenizer instance to operate [nanochat/engine.py:171-173]().

```mermaid
graph TB
    subgraph "Engine Initialization"
        INIT["Engine(model, tokenizer)"]
    end
    
    subgraph "Model Interface"
        MODEL_DEV["model.get_device()"]
        MODEL_CFG["model.config"]
        MODEL_FWD["model.forward(ids, kv_cache)"]
    end
    
    subgraph "Tokenizer Interface"
        TOK_SPECIAL["tokenizer.encode_special(s)"]
        TOK_BOS["tokenizer.get_bos_token_id()"]
        TOK_ENCODE["tokenizer.encode(text)"]
        TOK_DECODE["tokenizer.decode(tokens)"]
    end
    
    INIT --> MODEL_DEV
    INIT --> MODEL_CFG
    INIT --> MODEL_FWD
    INIT --> TOK_SPECIAL
    INIT --> TOK_BOS
    INIT --> TOK_ENCODE
    INIT --> TOK_DECODE
```

**Diagram: Engine Dependencies on Model and Tokenizer**

**Model Requirements:**

The engine expects the model to implement:
- `get_device()` → `torch.device` [nanochat/engine.py:176]()
- `config` with fields: `n_kv_head`, `n_head`, `n_embd`, `n_layer`, `sequence_len` [nanochat/engine.py:177-178]()
- `forward(ids, kv_cache=None)` → logits tensor [nanochat/engine.py:202]()

**Tokenizer Requirements:**

The engine expects the tokenizer to implement:
- `encode_special(token_string)` → token id [nanochat/engine.py:186-189]()
- `get_bos_token_id()` → BOS token id [nanochat/engine.py:191]()
- `encode(text)` → list of token ids [nanochat/engine.py:265]()
- `decode(tokens)` → string [nanochat/engine.py:258]()

**Sources:** [nanochat/engine.py:169-193]()

---

# Page: Calculator Tool Integration and Code Execution

# Calculator Tool Integration and Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/engine.py](nanochat/engine.py)
- [nanochat/execution.py](nanochat/execution.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



## Purpose and Scope

This page documents the calculator tool integration in nanochat's inference engine and the broader code execution sandbox. The system enables the model to perform arithmetic and string operations during text generation by emitting specially formatted token sequences that trigger expression evaluation. 

This page covers the token protocol, safety mechanisms for simple expressions via `eval`, and the more robust `execution.py` sandbox used for evaluating complex code in benchmarks like HumanEval.

---

## Token Protocol and Tool Integration

The calculator tool uses a four-token protocol to mark Python expressions and their outputs within the generated text.

| Token | ID Retrieval | Purpose |
|-------|-------------|---------|
| `<|python_start|>` | `tokenizer.encode_special("<|python_start|>")` | Marks the beginning of a Python expression [nanochat/engine.py:250]() |
| `<|python_end|>` | `tokenizer.encode_special("<|python_end|>")` | Marks the end of a Python expression, triggers evaluation [nanochat/engine.py:252]() |
| `<|output_start|>` | `tokenizer.encode_special("<|output_start|>")` | Marks the beginning of the calculator's output [nanochat/engine.py:262]() |
| `<|output_end|>` | `tokenizer.encode_special("<|output_end|>")` | Marks the end of the calculator's output [nanochat/engine.py:264]() |

### Token Sequence Flow

```mermaid
sequenceDiagram
    participant Model as "GPT Model"
    participant Engine as "Engine.generate"
    participant Calculator as "use_calculator"
    participant State as "RowState"
    
    Model->>Engine: "Generates <|python_start|>"
    Engine->>State: "Sets in_python_block = True" [nanochat/engine.py:250]
    Engine->>State: "Initializes python_expr_tokens = []" [nanochat/engine.py:251]
    
    Model->>Engine: "Generates expression tokens"
    Engine->>State: "Appends to python_expr_tokens" [nanochat/engine.py:269]
    
    Model->>Engine: "Generates <|python_end|>"
    Engine->>State: "Sets in_python_block = False" [nanochat/engine.py:253]
    Engine->>Calculator: "use_calculator(expr)" [nanochat/engine.py:256]
    Calculator-->>Engine: "Returns result or None"
    
    alt Result is not None
        Engine->>State: "forced_tokens.append(<|output_start|>)" [nanochat/engine.py:262]
        Engine->>State: "forced_tokens.extend(result_tokens)" [nanochat/engine.py:263]
        Engine->>State: "forced_tokens.append(<|output_end|>)" [nanochat/engine.py:264]
    end
    
    Engine->>Model: "Forced tokens injected in next iterations" [nanochat/engine.py:238-241]
```

**Sources:** [nanochat/engine.py:160-168](), [nanochat/engine.py:238-270]()

---

## Calculator Functions and Safety

### `use_calculator(expr)`

This function acts as a gateway for safe expression evaluation. It handles comma removal and implements a character whitelist for non-math expressions [nanochat/engine.py:46-80]().

```mermaid
flowchart TD
    A["use_calculator(expr)"] --> B["Remove commas from numbers"] [nanochat/engine.py:52]
    B --> C{"Is pure math expression?<br/>(only 0-9*+-/.() )"} [nanochat/engine.py:55]
    
    C -->|Yes| D{"Contains ** operator?"} [nanochat/engine.py:56]
    D -->|Yes| E["Return None<br/>(disallow power)"]
    D -->|No| F["eval_with_timeout(expr)"] [nanochat/engine.py:58]
    
    C -->|No| G["Check allowed_chars<br/>(letters, numbers, quotes, etc)"] [nanochat/engine.py:62]
    G --> H{"All chars allowed?"} [nanochat/engine.py:63]
    H -->|No| E
    H -->|Yes| I["Check dangerous_patterns<br/>(__,import,exec,eval,etc)"] [nanochat/engine.py:71]
    I --> J{"Any dangerous patterns?"}
    J -->|Yes| E
    J -->|No| K{"Contains .count()?"} [nanochat/engine.py:75]
    K -->|No| E
    K -->|Yes| F
    
    F --> L["Return result or None"]
```

**Safety Restrictions:**
- **Pure Math**: Only digits and standard operators. Power (`**`) is forbidden to prevent DoS via massive numbers [nanochat/engine.py:56-57]().
- **String Operations**: Only `.count()` is currently permitted [nanochat/engine.py:75]().
- **Blacklist**: Patterns like `import`, `exec`, `eval`, `__`, and `getattr` are strictly forbidden [nanochat/engine.py:67-72]().

**Sources:** [nanochat/engine.py:46-80]()

### `eval_with_timeout(formula, max_time=3)`

Uses `signal.SIGALRM` via a `timeout` context manager to wrap the Python `eval()` call [nanochat/engine.py:25-33](). It executes with `{"__builtins__": {}}` to strip access to the standard library and built-in functions [nanochat/engine.py:35-45]().

---

## The Execution Sandbox (`execution.py`)

For complex coding tasks like HumanEval, nanochat uses a robust, process-isolated sandbox defined in `nanochat/execution.py`. This system is adapted from the OpenAI HumanEval repository [nanochat/execution.py:1-4]().

### Sandbox Features
- **Process Isolation**: Each execution runs in a fresh Python subprocess via `subprocess.run` [nanochat/execution.py:103]().
- **Resource Limits**: Enforces memory limits (default 256MB) using `resource.setrlimit` in the subprocess [nanochat/execution.py:53-55]().
- **Environment Scrubbing**: Runs in a temporary directory with a restricted `PATH` and no `stdin` [nanochat/execution.py:101-110]().
- **Reliability Guard**: The `GUARD` string is prepended to the code to nullify dangerous `os` and `shutil` methods (e.g., `os.system`, `os.fork`, `shutil.rmtree`) and disable `builtins.exit` [nanochat/execution.py:47-71]().

### Execution Result Tracking

The result of the sandboxed execution is returned as an `ExecutionResult` dataclass, providing structured feedback on success, output, and failure reasons.

```mermaid
classDiagram
    class ExecutionResult {
        +bool success
        +str stdout
        +str stderr
        +Optional~str~ error
        +bool timeout
        +bool memory_exceeded
    }

    class execute_code {
        <<function>>
        +str code
        +float timeout
        +int maximum_memory_bytes
    }

    execute_code ..> ExecutionResult : returns
```

**Sources:** [nanochat/execution.py:32-41](), [nanochat/execution.py:74-78]()

---

## State Machine Integration

The calculator tool is integrated into the `Engine.generate` method via the `RowState` class, which tracks per-row generation state.

### RowState Structure

The `RowState` class maintains tool-related state for each sample being generated:

```mermaid
classDiagram
    class RowState {
        +list current_tokens
        +deque forced_tokens
        +bool in_python_block
        +list python_expr_tokens
        +bool completed
    }
    
    class Engine {
        +generate(tokens, num_samples, ...)
    }
    
    Engine --> RowState : "Creates num_samples instances" [nanochat/engine.py:224]
    
    note for RowState "forced_tokens: Queue of tokens\nto inject before sampling" [nanochat/engine.py:164]
    note for RowState "in_python_block: True between\npython_start and python_end" [nanochat/engine.py:165]
```

**Sources:** [nanochat/engine.py:160-168](), [nanochat/engine.py:224-225]()

### Forced Token Injection

During generation, the engine checks if `forced_tokens` are queued for a specific row. If so, it bypasses the standard model sampling for that step [nanochat/engine.py:238-241](). This is how the calculator's result is "injected" into the conversation.

```python
# Logic from nanochat/engine.py:238-241
is_forced = len(state.forced_tokens) > 0
if is_forced:
    token = state.forced_tokens.popleft()
else:
    # ... sample from logits ...
```

**Sources:** [nanochat/engine.py:238-241]()

---

## Testing

The tool use system is validated in `tests/test_engine.py` using mock models and tokenizers to ensure the state machine correctly transitions through `python_start`, accumulation, and injection phases.

**Sources:** [tests/test_engine.py:50-82](), [tests/test_engine.py:158-211]()

---

# Page: Chat Interfaces (CLI and Web)

# Chat Interfaces (CLI and Web)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/chat_cli.py](scripts/chat_cli.py)
- [scripts/chat_rl.py](scripts/chat_rl.py)

</details>



This document describes the two user-facing interfaces for interacting with trained nanochat models: a command-line interface (CLI) for terminal-based chat and a high-performance web interface. Both interfaces provide a layer on top of the inference engine to enable conversational interactions with fine-tuned models, supporting features like streaming and role-based state management.

---

## Overview

Nanochat provides two primary scripts for model interaction. While both utilize the `Engine` class for generation, the web interface is designed for production-like scaling with multi-GPU support and a robust API.

| Interface | Script | Purpose | Key Features |
|-----------|--------|---------|--------------|
| **CLI** | `scripts/chat_cli.py` | Terminal-based interaction | Single-GPU, interactive/prompt modes, simple state machine. |
| **Web** | `scripts/chat_web.py` | Browser-based UI & API | FastAPI, Multi-GPU worker pool, Streaming API, Abuse prevention. |

**Sources:** [scripts/chat_cli.py:1-11](), [scripts/chat_web.py:1-31]()

---

## Architecture and Data Flow

The following diagram illustrates how user inputs move from the interface layer through the `Engine` to the underlying model and back.

### System Entity Mapping: Interface to Engine
```mermaid
graph TB
    subgraph "User Layer"
        USER["User (Web/CLI)"]
    end
    
    subgraph "Interface Layer (scripts/)"
        CLI["chat_cli.py"]
        WEB["chat_web.py (FastAPI)"]
        POOL["WorkerPool (Multi-GPU)"]
    end
    
    subgraph "Inference Logic (nanochat/)"
        ENG["Engine Class"]
        GEN["Engine.generate()"]
        TOK["Tokenizer"]
    end

    subgraph "Model & Hardware"
        GPU0["GPU 0: GPT Instance"]
        GPU1["GPU 1: GPT Instance"]
        CKPT["load_model()"]
    end
    
    USER -- "Text Input" --> CLI
    USER -- "HTTP POST /chat/completions" --> WEB
    WEB -- "acquire_worker()" --> POOL
    POOL -- "Worker.engine" --> ENG
    CLI --> ENG
    
    ENG -- "tokenizer.encode()" --> TOK
    ENG -- "Yields Tokens" --> GEN
    GEN -- "Forward Pass" --> GPU0
    GEN -- "Forward Pass" --> GPU1
    
    CKPT -- "Weights" --> GPU0
    CKPT -- "Weights" --> GPU1
```

**Sources:** [scripts/chat_web.py:94-106](), [scripts/chat_cli.py:34-35](), [scripts/chat_web.py:122-124](), [nanochat/engine.py:169-173]()

---

## Web Interface (chat_web.py)

The web interface is a unified server that serves both a ChatGPT-style UI and an OpenAI-compatible streaming API. It is built using FastAPI [scripts/chat_web.py:41]() and supports data-parallel request distribution across multiple GPUs.

### Multi-GPU Worker Pool
To handle concurrent requests efficiently, `chat_web.py` implements a `WorkerPool` [scripts/chat_web.py:94-106](). 
- **Initialization**: It detects available GPUs and creates a `Worker` for each [scripts/chat_web.py:107-133]().
- **Concurrency**: Each worker contains its own `Engine` and model replica [scripts/chat_web.py:87-92]().
- **Request Handling**: Incoming requests call `WorkerPool.acquire_worker()` [scripts/chat_web.py:135-137](), which uses an `asyncio.Queue` to distribute tasks to available GPUs. This allows the server to scale linearly with the number of GPUs provided via `--num-gpus` [scripts/chat_web.py:63]().

### FastAPI Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Serves the `ui.html` frontend [nanochat/ui.html:1-250](). |
| `/chat/completions` | POST | Streaming API for chat [scripts/chat_web.py:20](). |
| `/health` | GET | Returns worker pool status and GPU health [scripts/chat_web.py:21](). |
| `/stats` | GET | Returns utilization statistics [scripts/chat_web.py:22](). |

### Abuse Prevention and Validation
The server enforces strict limits via `validate_chat_request` [scripts/chat_web.py:153-182]():
- **Max Messages**: 500 per request [scripts/chat_web.py:52]().
- **Max Message Length**: 8,000 characters [scripts/chat_web.py:53]().
- **Max Conversation Length**: 32,000 characters [scripts/chat_web.py:54]().
- **Temperature Range**: 0.0 to 2.0 [scripts/chat_web.py:55-56]().

**Sources:** [scripts/chat_web.py:41-60](), [scripts/chat_web.py:107-142](), [scripts/chat_web.py:153-182]()

---

## Command-Line Interface (chat_cli.py)

The CLI is a lightweight script for rapid testing. It manages a simple state machine using special tokens to transition between User and Assistant roles.

### Conversation Loop
1. **Input**: Captures user text or a single prompt via `--prompt` [scripts/chat_cli.py:47-56]().
2. **Formatting**: Wraps text in `<|user_start|>` and `<|user_end|>` tokens [scripts/chat_cli.py:72-74]().
3. **Generation**: Appends `<|assistant_start|>` and calls `engine.generate()` [scripts/chat_cli.py:77-86]().
4. **Streaming**: Decodes and prints tokens to the console in real-time [scripts/chat_cli.py:89-90]().
5. **Finalization**: Ensures the `<|assistant_end|>` token is appended to the `conversation_tokens` list to maintain state for the next turn [scripts/chat_cli.py:94-96]().

### Special Commands
- `clear`: Resets the `conversation_tokens` list to just the `BOS` token [scripts/chat_cli.py:63-66]().
- `exit`/`quit`: Terminates the script [scripts/chat_cli.py:59-61]().

**Sources:** [scripts/chat_cli.py:43-96]()

---

## Token-Based State Management

Both interfaces rely on specific token sequences to maintain the "Chat" persona. The tokenizer provides specialized methods to retrieve these IDs.

### Token Sequence Flow
```mermaid
graph LR
    subgraph "Input Sequence (List[int])"
        BOS["BOS"]
        US["user_start"]
        UT["User Text Tokens"]
        UE["user_end"]
        AS["assistant_start"]
    end
    
    subgraph "Engine Output"
        AT["Assistant Generated Tokens"]
        AE["assistant_end"]
    end

    BOS --> US --> UT --> UE --> AS
    AS -- "Engine.generate()" --> AT
    AT --> AE
```

**Implementation Detail**: 
- In `chat_cli.py`, the `conversation_tokens` list grows with every turn, effectively providing the model with its full history [scripts/chat_cli.py:43-96](). 
- In `chat_web.py`, the history is passed via the `messages` list in the `ChatRequest` (defined as a Pydantic model) and processed similarly by the `Engine` [scripts/chat_web.py:143-152]().

**Sources:** [scripts/chat_cli.py:30-32](), [scripts/chat_cli.py:72-78](), [scripts/chat_web.py:143-152]()

---

## Integration with Engine

The `Engine` class in `nanochat/engine.py` is the core utility used by both scripts to manage KV caching and token generation.

### Generation Features
- **KV Caching**: The `KVCache` class manages (B, T, H, D) tensors for Flash Attention 3 compatibility [nanochat/engine.py:82-104](). It supports a `prefill` method to copy cached keys and values from a single-batch prefill to multiple parallel samples [nanochat/engine.py:123-138]().
- **Sampling**: The `sample_next_token` function handles temperature and top-k filtering [nanochat/engine.py:141-156]().
- **Tool Use**: The `Engine` includes logic to detect `<|python_start|>` and `<|python_end|>` tokens, automatically executing Python code using `eval_with_timeout` and injecting the result back into the token stream [nanochat/engine.py:46-80](), [nanochat/engine.py:214-230]().

### Script Usage
- **Loading**: Both scripts use `load_model` from `checkpoint_manager` to initialize the model and tokenizer [scripts/chat_cli.py:27](), [scripts/chat_web.py:122]().
- **Streaming**: The `generate()` method is used as an iterator that yields tokens one by one, allowing for the "typing" effect in the UI and terminal [scripts/chat_cli.py:86-90](), [nanochat/engine.py:178-230]().
- **Device Management**: Scripts utilize `autodetect_device_type` and `compute_init` to handle hardware initialization across CUDA, CPU, or MPS [scripts/chat_cli.py:25-26](), [scripts/chat_web.py:83-84]().

**Sources:** [nanochat/engine.py:82-230](), [scripts/chat_cli.py:25-35](), [scripts/chat_web.py:83-84](), [scripts/chat_web.py:122-124]()

---

# Page: Infrastructure and Utilities

# Infrastructure and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/checkpoint_manager.py](nanochat/checkpoint_manager.py)
- [nanochat/common.py](nanochat/common.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)

</details>



## Purpose and Scope

This document covers the core infrastructure components that support the nanochat training and inference pipelines. These utilities handle checkpoint persistence, distributed computing setup, device detection, logging, file downloads, and dependency management. They provide the foundation upon which the training and serving systems operate.

For details on how training utilizes these systems, see [Base Model Pretraining](#3). For model architecture details that are persisted via checkpoints, see [Model Architecture](#4). For deployment infrastructure that consumes checkpoints, see [Inference and Deployment](#10).

---

## Checkpoint Management System

The checkpoint management system in `nanochat/checkpoint_manager.py` provides a unified interface for saving and loading model states, optimizer states, and training metadata. It handles backward compatibility, model reconstruction, and distributed checkpoint sharding across DDP ranks.

### Architecture and File Organization

The checkpoint system uses a hierarchy starting from the base directory (defaulting to `~/.cache/nanochat`) [nanochat/common.py:71-80](). It separates base training from SFT [nanochat/checkpoint_manager.py:165-173]() and organizes by model depth (the "complexity dial") [nanochat/checkpoint_manager.py:118-135]().

**Checkpoint Directory Structure**
```mermaid
graph TB
    subgraph "Storage Hierarchy"
        BASE_DIR["get_base_dir() -> ~/.cache/nanochat/"]
        
        BASE_CKPTS["base_checkpoints/<br/>(pretraining)"]
        SFT_CKPTS["chatsft_checkpoints/<br/>(supervised fine-tuning)"]
        
        MODEL_TAG["model_tag/<br/>e.g., d12, d24, d26"]
        
        MODEL_FILE["model_XXXXXX.pt<br/>(state_dict)"]
        META_FILE["meta_XXXXXX.json<br/>(GPTConfig + meta)"]
        OPTIM_FILE["optim_XXXXXX_rankN.pt<br/>(per-rank shards)"]
    end
    
    subgraph "Code Entities"
        SAVE_FN["save_checkpoint()"]
        LOAD_FN["load_checkpoint()"]
        BUILD["build_model()"]
    end
    
    BASE_DIR --> BASE_CKPTS
    BASE_DIR --> SFT_CKPTS
    
    BASE_CKPTS --> MODEL_TAG
    SFT_CKPTS --> MODEL_TAG
    
    MODEL_TAG --> MODEL_FILE
    MODEL_TAG --> META_FILE
    MODEL_TAG --> OPTIM_FILE
    
    SAVE_FN --> MODEL_FILE
    SAVE_FN --> META_FILE
    SAVE_FN --> OPTIM_FILE
    
    MODEL_FILE --> LOAD_FN
    META_FILE --> LOAD_FN
    OPTIM_FILE --> LOAD_FN
    
    LOAD_FN --> BUILD
```

Sources: [nanochat/checkpoint_manager.py:41-180](), [nanochat/common.py:71-80]()

### Checkpoint Components

| Component | File Pattern | Saved By | Contents |
|-----------|-------------|----------|----------|
| **Model Weights** | `model_{step:06d}.pt` | Rank 0 [nanochat/checkpoint_manager.py:42-47]() | Full `state_dict()` |
| **Metadata** | `meta_{step:06d}.json` | Rank 0 [nanochat/checkpoint_manager.py:49-52]() | `GPTConfig` kwargs and training stats |
| **Optimizer State** | `optim_{step:06d}_rank{N}.pt` | All Ranks [nanochat/checkpoint_manager.py:54-58]() | Sharded states (Muon/AdamW) |

**Design Rationale:**
- **Rank-Aware Saving**: Only rank 0 saves the model and metadata to avoid redundant I/O, while every rank saves its own optimizer shard because distributed optimizers shard parameters across the world size [nanochat/checkpoint_manager.py:54-58]().
- **JSON Metadata**: Stores `model_config` to allow model reconstruction without hardcoded parameters [nanochat/checkpoint_manager.py:94-97]().

Sources: [nanochat/checkpoint_manager.py:41-73]()

### Model Building and Compatibility

The `build_model` function reconstructs a `GPT` instance from a checkpoint, applying patches for backward compatibility [nanochat/checkpoint_manager.py:76-114]().

**Model Reconstruction Flow**
```mermaid
graph TD
    START["build_model()"] --> LOAD["load_checkpoint()"]
    LOAD --> BF16_CHECK{"Device is CPU/MPS?"}
    BF16_CHECK -->|Yes| TO_FP32["Cast BF16 to FP32"]
    BF16_CHECK -->|No| STRIP_COMPILE["Strip '_orig_mod.' prefix"]
    TO_FP32 --> STRIP_COMPILE
    STRIP_COMPILE --> PATCH_CFG["_patch_missing_config_keys()"]
    PATCH_CFG --> PATCH_VAL["_patch_missing_keys()"]
    PATCH_VAL --> META_INIT["Init GPT on 'meta' device"]
    META_INIT --> LOAD_DICT["model.load_state_dict(assign=True)"]
```

**Backward Compatibility Patches:**
- **Config Patches**: Adds `window_pattern="L"` if missing from older checkpoints [nanochat/checkpoint_manager.py:22-28]().
- **Parameter Patches**: Defaults `resid_lambdas` to 1.0 and `x0_lambdas` to 0.0 if not present in the saved state [nanochat/checkpoint_manager.py:29-40]().

For more details on rank-aware saving and patching, see [Checkpoint Management](#11.1).

Sources: [nanochat/checkpoint_manager.py:22-40](), [nanochat/checkpoint_manager.py:76-114]()

---

## Common Utilities and Device Management

The `nanochat/common.py` module provides the foundational environment setup for both single-device and distributed (DDP) execution.

### Device and Precision Management

The system uses a `COMPUTE_DTYPE` system to manage numerical precision across different hardware [nanochat/common.py:13-32]().

| Feature | Logic |
|---------|-------|
| **Device Detection** | Priority: CUDA > MPS > CPU [nanochat/common.py:163-172]() |
| **Compute Dtype** | Defaults to `bfloat16` on Ampere+ (SM 80+), otherwise `float32` [nanochat/common.py:17-31]() |
| **TF32** | Enabled for CUDA matmuls in `compute_init` [nanochat/common.py:182-183]() |

### Distributed Initialization (`compute_init`)

`compute_init` handles the boilerplate for setting up `torch.distributed` and environment-wide settings [nanochat/common.py:174-191]().

**Key Utilities:**
- **`print0`**: A wrapper that only prints on rank 0 to prevent log flooding in DDP [nanochat/common.py:118-121]().
- **`get_peak_flops`**: A lookup table for various GPU architectures (H100, A100, RTX 4090, etc.) used to calculate Model FLOPs Utilization (MFU) [nanochat/common.py:204-258]().
- **`download_file_with_lock`**: Uses `FileLock` to ensure only one rank downloads a file (like the tokenizer or dataset) while others wait [nanochat/common.py:82-116]().
- **`DummyWandb`**: A null-object pattern implementation for logging when Weights & Biases is disabled [nanochat/common.py:263-271]().

For details on `COMPUTE_DTYPE` and `get_peak_flops`, see [Common Utilities and Device Management](#11.2).

Sources: [nanochat/common.py:13-32](), [nanochat/common.py:82-116](), [nanochat/common.py:118-121](), [nanochat/common.py:174-191](), [nanochat/common.py:204-258](), [nanochat/common.py:263-271]()

---

## Performance and Bandwidth Analysis

The infrastructure includes tools for analyzing model efficiency beyond training metrics. `scripts/infer_bench.py` measures the hardware-level performance of trained checkpoints.

### Inference Benchmarking

The benchmarking tool sweeps over batch sizes to trace the tradeoff between latency and throughput [scripts/infer_bench.py:9-17](). It calculates:
- **Weight Bytes**: Memory footprint of parameters [scripts/infer_bench.py:51-53]().
- **MBU (Model Bandwidth Utilization)**: Measures achieved bytes/sec relative to peak theoretical bandwidth [scripts/infer_bench.py:15-17]().
- **TTFT (Time To First Token)**: Latency for the initial prefill phase [scripts/infer_bench.py:61-69]().

**Hardware Analysis Entities**
```mermaid
graph LR
    subgraph "Hardware Metrics"
        BW["get_peak_bandwidth()"]
        FLOPS["get_peak_flops()"]
    end
    
    subgraph "Architecture Costs"
        W_BYTES["weight_bytes()"]
        KV_STORE["kv_bytes_per_token()"]
        KV_READ["kv_read_bytes()"]
    end
    
    subgraph "Efficiency Metrics"
        MBU["MBU = achieved_BW / peak_BW"]
        MFU["MFU = achieved_FLOPS / peak_FLOPS"]
    end
    
    BW --> MBU
    W_BYTES --> MBU
    KV_READ --> MBU
    
    FLOPS --> MFU
```

Sources: [scripts/infer_bench.py:42-53](), [scripts/infer_bench.py:127-139](), [nanochat/common.py:204-258]()

---

## Dependency Management with uv

Nanochat utilizes `uv` for high-performance dependency management and reproducible environments via `pyproject.toml`.

### Environment Configuration
The project defines specific dependency groups and sources to handle the complexity of PyTorch hardware variants [pyproject.toml:37-60]().

- **CPU vs GPU**: Handles standard PyTorch vs CUDA-optimized builds via environment-specific extras (`cpu` vs `gpu`) [pyproject.toml:53-60]().
- **Custom Indices**: Points to `pytorch-cpu` and `pytorch-cu128` URLs for hardware-specific wheels [pyproject.toml:43-51]().
- **Conflict Resolution**: Explicitly prevents concurrent installation of `cpu` and `gpu` extras [pyproject.toml:64-69]().

**Natural Language to Code Entity Space: uv Configuration**
```mermaid
graph LR
    subgraph "pyproject.toml"
        DEP["dependencies"] --> TORCH["torch==2.9.1"]
        SOURCES["tool.uv.sources"] --> CU128["pytorch-cu128"]
        SOURCES --> CPU["pytorch-cpu"]
        INDEX["tool.uv.index"] --> CU_URL["download.pytorch.org/whl/cu128"]
        INDEX --> CPU_URL["download.pytorch.org/whl/cpu"]
        OPT["project.optional-dependencies"] --> GPU_EXTRA["gpu"]
        OPT --> CPU_EXTRA["cpu"]
    end
```

For details on the `pyproject.toml` structure and conflict resolution, see [Dependency Management with uv](#11.3).

Sources: [pyproject.toml:7-17](), [pyproject.toml:37-69]()

---

# Page: Checkpoint Management

# Checkpoint Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/checkpoint_manager.py](nanochat/checkpoint_manager.py)

</details>



## Purpose and Scope

The checkpoint management system provides comprehensive state persistence for distributed training in `nanochat`. It handles saving and loading of model parameters, optimizer state, and training metadata, with special consideration for Distributed Data Parallel (DDP) training where optimizer state is sharded across ranks.

This document covers the checkpoint saving/loading mechanisms and backward compatibility features. For the broader training loop context that uses these checkpoints, see [Base Training Script Architecture](3.1) and [SFT Training Script](7.1). For the distributed training concepts, see [Distributed Training with DDP](8.2).

**Sources:** [nanochat/checkpoint_manager.py:1-21]()

## Checkpoint File Structure

Checkpoints are organized in a hierarchical directory structure with separate files for model weights, optimizer state, and metadata:

```
base_checkpoints/
├── d24/                          # Model tag (depth=24)
│   ├── model_000000.pt           # Model state dict
│   ├── meta_000000.json          # Training metadata
│   ├── optim_000000_rank0.pt     # Optimizer shard for rank 0
│   ├── optim_000000_rank1.pt     # Optimizer shard for rank 1
│   └── ...
└── d26/                          # Another model size
    └── ...

chatsft_checkpoints/
└── d24/
    └── ...

chatrl_checkpoints/
└── d24/
    └── ...
```

### File Naming Convention

| File Pattern | Content | Saved By |
|--------------|---------|----------|
| `model_{step:06d}.pt` | Model state dict (weights, buffers) | Rank 0 only [nanochat/checkpoint_manager.py:42-47]() |
| `meta_{step:06d}.json` | JSON metadata (config, hyperparameters, loop state) | Rank 0 only [nanochat/checkpoint_manager.py:49-52]() |
| `optim_{step:06d}_rank{rank}.pt` | Optimizer state shard for specific rank | Each rank saves its own shard [nanochat/checkpoint_manager.py:54-58]() |

The step number is zero-padded to 6 digits to ensure proper lexicographic sorting.

**Sources:** [nanochat/checkpoint_manager.py:41-59]()

## Core Checkpoint Functions

### save_checkpoint Function

```mermaid
graph TB
    subgraph "save_checkpoint(checkpoint_dir, step, model_data, optimizer_data, meta_data, rank)"
        RankCheck["rank == 0?"]
        
        CreateDir["Create checkpoint_dir"]
        SaveModel["Save model_data<br/>to model_{step:06d}.pt"]
        SaveMeta["Save meta_data<br/>to meta_{step:06d}.json"]
        
        OptCheck["optimizer_data<br/>is not None?"]
        SaveOpt["Save optimizer_data<br/>to optim_{step:06d}_rank{rank}.pt"]
        
        RankCheck -->|Yes| CreateDir
        CreateDir --> SaveModel
        SaveModel --> SaveMeta
        
        RankCheck -->|No| OptCheck
        SaveMeta --> OptCheck
        OptCheck -->|Yes| SaveOpt
    end
    
    style SaveModel stroke-dasharray: 5 5
    style SaveMeta stroke-dasharray: 5 5
    style SaveOpt stroke-dasharray: 5 5
```

**Rank-Aware Saving Strategy**

The checkpoint system uses different strategies for different state components to optimize storage and I/O:

| Component | Saved By | Rationale |
|-----------|----------|-----------|
| Model weights | Rank 0 only | Identical across all ranks in DDP, no need for redundancy [nanochat/checkpoint_manager.py:42-47]() |
| Metadata | Rank 0 only | Training configuration and loop state are the same for all ranks [nanochat/checkpoint_manager.py:49-52]() |
| Optimizer state | All ranks | Sharded across ranks in distributed optimizer, each rank must save its own shard [nanochat/checkpoint_manager.py:54-58]() |

This design prevents redundant writes while ensuring all distributed state is preserved.

**Sources:** [nanochat/checkpoint_manager.py:41-59]()

### load_checkpoint Function

The `load_checkpoint` function mirrors the saving logic, loading model and metadata from rank 0's files, and optionally loading the optimizer shard for a specific rank:

```python
# Signature
load_checkpoint(checkpoint_dir, step, device, load_optimizer=False, rank=0)
```

**Key Parameters:**
- `device`: Target device for loading (supports device mapping during load via `map_location`) [nanochat/checkpoint_manager.py:63]()
- `load_optimizer`: Whether to load optimizer state (used for resume/warm-start, not for inference) [nanochat/checkpoint_manager.py:66-68]()
- `rank`: Which optimizer shard to load (must match the current process's DDP rank) [nanochat/checkpoint_manager.py:67]()

The function uses PyTorch's `map_location` parameter to handle device mapping, enabling loading GPU checkpoints on CPU or transferring between devices.

**Sources:** [nanochat/checkpoint_manager.py:60-73]()

## The Three Use Cases

The checkpoint system supports three distinct usage patterns, each with different requirements:

### Use Case 1: Exact Resume

Restoring all training state to continue from an interruption:

```mermaid
graph LR
    subgraph "Resume Training Flow"
        Checkpoint["Checkpoint Files<br/>model + meta + optim shards"]
        LoadAll["load_checkpoint<br/>with load_optimizer=True"]
        RestoreLoop["Restore loop state:<br/>- step counter<br/>- random seed<br/>- dataloader position"]
        RestoreOpt["Restore optimizer state:<br/>- momentum buffers<br/>- variance estimates"]
        Continue["Continue training<br/>from exact point"]
        
        Checkpoint --> LoadAll
        LoadAll --> RestoreLoop
        LoadAll --> RestoreOpt
        RestoreLoop --> Continue
        RestoreOpt --> Continue
    end
```

**Metadata for Resumption:**
The `meta_data` dict contains loop state needed for exact resume:
- `step`: Current training step [nanochat/checkpoint_manager.py:41]()
- `val_bpb`: Last validation BPB score
- `loop_state`: Random number generator states
- `dataloader_state`: Parquet index, row group index, epoch (see [Distributed Data Loading and State Management](6.3))

**Sources:** [nanochat/checkpoint_manager.py:60-73]()

### Use Case 2: Warm-start Optimizer

Loading optimizer momentum from a base checkpoint to initialize SFT training:

```python
# Example logic in chat_sft.py or via load_optimizer_state helper
if args.optimizer_state_from == "base":
    # Load base model's optimizer state to warm-start SFT
    optimizer_data = load_optimizer_state("base", device, rank, 
                                         model_tag=args.model_tag, 
                                         step=args.base_step)
```

This allows SFT to benefit from the momentum accumulated during base pretraining, potentially accelerating fine-tuning convergence.

**Sources:** [nanochat/checkpoint_manager.py:174-194]()

### Use Case 3: Inference/Evaluation

Loading only model weights without optimizer state for generation or evaluation:

```python
# build_model always sets load_optimizer=False
model_data, _, meta_data = load_checkpoint(checkpoint_dir, step, device, 
                                           load_optimizer=False)
```

Inference and evaluation scripts use the `build_model` helper which handles additional concerns like dtype conversion for CPU devices [nanochat/checkpoint_manager.py:86-91]().

**Sources:** [nanochat/checkpoint_manager.py:76-114]()

## Backward Compatibility Patching

As `nanochat` evolves, new model parameters and configuration keys are added. The checkpoint system maintains backward compatibility with older checkpoints through automatic patching:

```mermaid
graph TB
    subgraph "Patching Pipeline"
        LoadRaw["Load raw checkpoint"]
        
        PatchConfig["_patch_missing_config_keys<br/>Add defaults for new config"]
        
        CreateModel["Create GPTConfig and GPT"]
        
        PatchParams["_patch_missing_keys<br/>Add defaults for new parameters"]
        
        LoadState["model.load_state_dict"]
        
        LoadRaw --> PatchConfig
        PatchConfig --> CreateModel
        CreateModel --> PatchParams
        PatchParams --> LoadState
    end
    
    subgraph "Config Patches"
        WP["window_pattern → 'L'<br/>Old models had full context"]
    end
    
    subgraph "Parameter Patches"
        RL["resid_lambdas → 1.0<br/>Identity scaling for old models"]
        XL["x0_lambdas → 0.0<br/>Disabled for old models"]
    end
    
    PatchConfig -.-> WP
    PatchParams -.-> RL
    PatchParams -.-> XL
```

### _patch_missing_config_keys

This function patches the model configuration before creating the `GPTConfig` object:

| Missing Key | Default Value | Rationale |
|-------------|---------------|-----------|
| `window_pattern` | `"L"` | Old models were trained with full context (no sliding windows) [nanochat/checkpoint_manager.py:25-27]() |

**Sources:** [nanochat/checkpoint_manager.py:22-28]()

### _patch_missing_keys

This function patches the model state dict after creating the model but before loading weights:

| Missing Parameter | Default Value | Rationale |
|-------------------|---------------|-----------|
| `resid_lambdas` | `torch.ones(n_layer)` | Identity scaling (1.0) preserves original behavior [nanochat/checkpoint_manager.py:33-35]() |
| `x0_lambdas` | `torch.zeros(n_layer)` | Feature was disabled (0.0) in old models [nanochat/checkpoint_manager.py:37-39]() |

The patching is performed on-the-fly during load and logged for transparency.

**Sources:** [nanochat/checkpoint_manager.py:29-40]()

## Helper Functions for Checkpoint Discovery

The checkpoint manager provides utilities to automatically discover checkpoints when specific step numbers or model tags are not provided:

```mermaid
graph TB
    subgraph "Checkpoint Discovery Helpers"
        FindModel["find_largest_model(checkpoints_dir)"]
        FindStep["find_last_step(checkpoint_dir)"]
        LoadDir["load_model_from_dir(checkpoints_dir, ...)"]
        LoadSource["load_model(source, ...)"]
    end
    
    subgraph "find_largest_model Logic"
        ListDirs["List subdirectories"]
        RegexMatch{"Match d&lt;number&gt;?"}
        ParseDepth["Parse depth number"]
        SortDepth["Sort by depth DESC"]
        FallbackMtime["Fallback: sort by mtime"]
        
        ListDirs --> RegexMatch
        RegexMatch -->|Yes| ParseDepth
        ParseDepth --> SortDepth
        RegexMatch -->|No| FallbackMtime
    end
    
    subgraph "find_last_step Logic"
        GlobModels["Glob model_*.pt files"]
        ParseSteps["Parse step numbers"]
        MaxStep["Return max(steps)"]
        
        GlobModels --> ParseSteps
        ParseSteps --> MaxStep
    end
    
    LoadDir --> FindModel
    LoadDir --> FindStep
    LoadSource --> LoadDir
```

### find_largest_model

Guesses the best model tag to use when not specified:

1. **Primary strategy**: Parse directories matching `d(\d+)` pattern (e.g., `d24`, `d26`) and select the one with the largest depth number [nanochat/checkpoint_manager.py:124-131]().
2. **Fallback strategy**: If no `d<number>` directories exist, select the most recently modified directory [nanochat/checkpoint_manager.py:133-134]().

This heuristic assumes larger models are generally more interesting for evaluation.

**Sources:** [nanochat/checkpoint_manager.py:117-135]()

### find_last_step

Finds the latest checkpoint step in a directory by:
1. Globbing all `model_*.pt` files [nanochat/checkpoint_manager.py:139]().
2. Parsing the step number from each filename [nanochat/checkpoint_manager.py:142]().
3. Returning the maximum step number [nanochat/checkpoint_manager.py:142]().

**Sources:** [nanochat/checkpoint_manager.py:137-143]()

### load_model and load_model_from_dir

These convenience functions combine checkpoint discovery with model loading:

```python
# Load from specific source directory
model, tokenizer, meta_data = load_model("base", device, "eval")
# Internally maps to: base_checkpoints/
```

The `load_model_from_dir` function automatically:
- Finds the largest model tag if not specified [nanochat/checkpoint_manager.py:151]().
- Finds the last step if not specified [nanochat/checkpoint_manager.py:156]().
- Calls `build_model` to construct the `GPT` instance [nanochat/checkpoint_manager.py:161]().
- Returns model, tokenizer, and metadata.

**Sources:** [nanochat/checkpoint_manager.py:148-172]()

## build_model: Complete Model Construction

The `build_model` function handles the full pipeline from checkpoint files to a ready-to-use model:

```mermaid
graph TB
    subgraph "build_model Pipeline"
        LoadCkpt["load_checkpoint<br/>get model_data, meta_data"]
        
        CPUCheck{"device is cpu/mps?"}
        ConvertFP32["Convert bfloat16 → float32"]
        
        StripPrefix["Remove '_orig_mod.' prefix<br/>(torch.compile artifact)"]
        
        PatchConfig["_patch_missing_config_keys"]
        CreateConfig["GPTConfig(**model_config_kwargs)"]
        
        PatchParams["_patch_missing_keys"]
        
        MetaDevice["Create model on meta device"]
        ToEmpty["model.to_empty(device)"]
        InitWeights["model.init_weights()<br/>(for rotary embeddings)"]
        LoadState["model.load_state_dict"]
        
        PhaseCheck{"phase == 'eval'?"}
        SetEval["model.eval()"]
        SetTrain["model.train()"]
        
        LoadTok["Load tokenizer"]
        ValidateVocab["Validate vocab size match"]
        
        LoadCkpt --> CPUCheck
        CPUCheck -->|Yes| ConvertFP32
        CPUCheck -->|No| StripPrefix
        ConvertFP32 --> StripPrefix
        
        StripPrefix --> PatchConfig
        PatchConfig --> CreateConfig
        CreateConfig --> PatchParams
        
        PatchParams --> MetaDevice
        MetaDevice --> ToEmpty
        ToEmpty --> InitWeights
        InitWeights --> LoadState
        
        LoadState --> PhaseCheck
        PhaseCheck -->|Yes| SetEval
        PhaseCheck -->|No| SetTrain
        
        SetEval --> LoadTok
        SetTrain --> LoadTok
        LoadTok --> ValidateVocab
    end
```

### Special Handling Details

**BFloat16 → Float32 Conversion:**
CPU and MPS devices don't fully support bfloat16, so the function automatically converts checkpoint tensors to float32 when loading on these devices [nanochat/checkpoint_manager.py:86-91]().

**torch.compile Prefix Removal:**
Compiled models prepend `_orig_mod.` to all parameter keys. This prefix is stripped to ensure compatibility with standard `GPT` state dicts [nanochat/checkpoint_manager.py:93]().

**Meta Device Pattern:**
The model is first created on the meta device (no memory allocation) [nanochat/checkpoint_manager.py:99-100](), then moved to the target device with `to_empty` [nanochat/checkpoint_manager.py:102](), and finally weights are loaded with `load_state_dict` using `assign=True` [nanochat/checkpoint_manager.py:104](). This avoids unnecessary memory allocation for default weights.

**Note:** The `init_weights()` call after `to_empty()` is acknowledged as "dumb" in the code comments—it's only needed to initialize rotary embeddings, which aren't saved in the checkpoint [nanochat/checkpoint_manager.py:103]().

**Sources:** [nanochat/checkpoint_manager.py:76-114]()

## Integration with Training Scripts

The checkpoint system is tightly integrated into the training pipeline through periodic saves and resume logic:

### Base Training Checkpointing

During base training, checkpoints are saved at regular intervals. The metadata includes:

- `model_config`: `GPTConfig` parameters [nanochat/checkpoint_manager.py:94]()
- `user_config`: All training arguments
- `step`: Current optimization step [nanochat/checkpoint_manager.py:41]()
- `val_bpb`: Latest validation bits-per-byte score
- `loop_state`: Random seed and RNG state
- `dataloader_state`: Position in the dataset for exact resumption

**Sources:** [nanochat/checkpoint_manager.py:41-59]()

### SFT Warm-start

SFT training can optionally warm-start the optimizer from base training using `load_optimizer_state` [nanochat/checkpoint_manager.py:174-194](). This allows the SFT phase to benefit from the momentum and variance estimates accumulated during base pretraining.

**Sources:** [nanochat/checkpoint_manager.py:174-194]()

## Checkpoint Metadata Structure

The metadata JSON file contains comprehensive information about the checkpoint:

```json
{
  "model_config": {
    "depth": 24,
    "n_head": 12,
    "n_embd": 768,
    "vocab_size": 32768,
    "window_pattern": "LLLLSSSS"
  },
  "user_config": {
    "batch_size": 524288,
    "lr": 0.0001
  },
  "step": 12000,
  "val_bpb": 0.956,
  "dataloader_state": {
    "pq_idx": 1234,
    "rg_idx": 5,
    "epoch": 0
  }
}
```

This structure enables full reproducibility and provides a complete record of the training configuration.

**Sources:** [nanochat/checkpoint_manager.py:41-52]()

---

# Page: Common Utilities and Device Management

# Common Utilities and Device Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/common.py](nanochat/common.py)
- [scripts/infer_bench.py](scripts/infer_bench.py)

</details>



This document covers the `nanochat/common.py` module, which provides foundational utilities used throughout the codebase. This module handles device initialization, distributed training setup, precision management, logging, file downloads, and performance measurement. Nearly every other module depends on `common.py` for core infrastructure services.

---

## Overview: The Foundation Layer

The `common.py` module serves as the foundation layer for nanochat, providing six categories of utilities:

| Category | Key Functions/Objects | Purpose |
|----------|----------------------|---------|
| **Precision Management** | `COMPUTE_DTYPE`, `_detect_compute_dtype()` | Auto-detect and configure training precision (bf16/fp16/fp32) |
| **Device Initialization** | `compute_init()`, `compute_cleanup()` | Set up device, DDP, reproducibility, and precision |
| **Distributed Training** | `is_ddp_requested()`, `get_dist_info()`, `is_ddp_initialized()` | Query and manage distributed process group state |
| **Logging** | `ColoredFormatter`, `print0()`, `print_banner()` | Colored logging and rank-aware output |
| **File System** | `get_base_dir()`, `download_file_with_lock()` | Manage cache directory and concurrent downloads |
| **Performance** | `get_peak_flops()`, `get_peak_bandwidth()` | Hardware capability lookup for MFU/MBU calculation |

**Diagram: Common Module Architecture**

```mermaid
graph TB
    subgraph "Precision_System"
        EnvVar["NANOCHAT_DTYPE<br/>Environment Variable"]
        DetectFunc["_detect_compute_dtype()"]
        ComputeDtype["COMPUTE_DTYPE<br/>Global Constant"]
        DtypeReason["COMPUTE_DTYPE_REASON<br/>Global String"]
        
        EnvVar -->|override| DetectFunc
        DetectFunc -->|SM80+ → bf16<br/>SM70-79 → fp32<br/>CPU/MPS → fp32| ComputeDtype
        DetectFunc --> DtypeReason
    end
    
    subgraph "Device_Initialization"
        ComputeInit["compute_init(device_type)"]
        SetSeed["torch.manual_seed(42)"]
        SetMatmul["torch.set_float32_matmul_precision('high')"]
        DDPInit["dist.init_process_group(backend='nccl')"]
        DeviceObj["torch.device"]
        
        ComputeInit --> SetSeed
        ComputeInit --> SetMatmul
        ComputeInit -->|if ddp_requested| DDPInit
        ComputeInit --> DeviceObj
    end
    
    subgraph "DDP_Query_System"
        IsDDPReq["is_ddp_requested()"]
        GetDistInfo["get_dist_info()"]
        IsDDPInit["is_ddp_initialized()"]
        EnvVars["RANK, LOCAL_RANK,<br/>WORLD_SIZE env vars"]
        
        EnvVars -->|check presence| IsDDPReq
        EnvVars -->|parse values| GetDistInfo
        IsDDPInit -->|check| dist.is_initialized
    end
    
    subgraph "Logging_System"
        ColoredFmt["ColoredFormatter"]
        Print0["print0()"]
        Logger["logging.getLogger(__name__)"]
        
        ColoredFmt -->|ANSI colors| Logger
        Print0 -->|rank 0 only| Logger
    end
    
    subgraph "File_System"
        GetBase["get_base_dir()"]
        Download["download_file_with_lock()"]
        FileLock["FileLock"]
        BaseDir["~/.cache/nanochat<br/>or NANOCHAT_BASE_DIR"]
        
        GetBase --> BaseDir
        Download --> FileLock
        Download --> GetBase
    end
    
    subgraph "Performance"
        GetPeak["get_peak_flops(device_name)"]
        GetBW["get_peak_bandwidth(device_name)"]
        PeakTable["_PEAK_FLOPS_TABLE"]
        BWTable["_PEAK_BW_TABLE"]
        
        GetPeak --> PeakTable
        GetBW --> BWTable
    end
    
    ComputeDtype -.->|used by| ComputeInit
    GetDistInfo -.->|used by| ComputeInit
```
Sources: [nanochat/common.py:1-321]()

---

## COMPUTE_DTYPE: Explicit Precision Management

nanochat **does not use `torch.amp.autocast`**. Instead, precision is managed explicitly through a single global constant `COMPUTE_DTYPE` [nanochat/common.py:32](), which is auto-detected at module import time.

### Detection Logic

The detection follows this priority order:

1. **Environment Override**: If `NANOCHAT_DTYPE` is set, use that value [nanochat/common.py:18-20](). Supported values are `bfloat16`, `float16`, and `float32` [nanochat/common.py:16]().
2. **CUDA Capability**: Check GPU compute capability (SM version) [nanochat/common.py:24-29]().
   - **SM 80+** (Ampere/Hopper: A100, H100): Use `torch.bfloat16` [nanochat/common.py:25-26]().
   - **SM 70-79** (Volta/Turing: V100, T4): Use `torch.float32` as `bf16` is not supported and `fp16` training requires a `GradScaler` which is not yet implemented [nanochat/common.py:27-29]().
3. **Fallback**: CPU/MPS defaults to `torch.float32` [nanochat/common.py:30-31]().

**Diagram: COMPUTE_DTYPE Detection Flow**

```mermaid
flowchart TD
    Start["Module Import:<br/>_detect_compute_dtype()"]
    
    CheckEnv{"NANOCHAT_DTYPE<br/>env var set?"}
    UseEnv["Return _DTYPE_MAP[env]<br/>Reason: 'set via NANOCHAT_DTYPE'"]
    
    CheckCUDA{"torch.cuda<br/>.is_available()?"}
    
    GetCap["capability = torch.cuda<br/>.get_device_capability()"]
    CheckSM{"capability >= (8, 0)?"}
    
    UseBF16["Return torch.bfloat16<br/>Reason: 'CUDA SM XX (bf16 supported)'"]
    UseFP32CUDA["Return torch.float32<br/>Reason: 'CUDA SM XX (pre-Ampere)'"]
    
    UseFP32CPU["Return torch.float32<br/>Reason: 'no CUDA (CPU/MPS)'"]
    
    Start --> CheckEnv
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| CheckCUDA
    
    CheckCUDA -->|Yes| GetCap
    GetCap --> CheckSM
    CheckSM -->|Yes| UseBF16
    CheckSM -->|No| UseFP32CUDA
    
    CheckCUDA -->|No| UseFP32CPU
```
Sources: [nanochat/common.py:17-32]()

---

## Device Initialization: compute_init()

The `compute_init()` function is the centralized entry point for device setup, called at the start of training and inference scripts [nanochat/common.py:174]().

### Initialization Sequence

**Diagram: compute_init() Execution Flow**

```mermaid
sequenceDiagram
    participant Script as "Training/Inference Script"
    participant CI as "compute_init(device_type)"
    participant Torch as "torch"
    participant Dist as "torch.distributed"
    
    Script->>CI: compute_init("cuda")
    
    Note over CI: 1. Validate device_type
    CI->>CI: assert device_type in ["cuda", "mps", "cpu"]
    CI->>Torch: torch.cuda.is_available()
    
    Note over CI: 2. Set Seeds (Reproducibility)
    CI->>Torch: torch.manual_seed(42)
    CI->>Torch: torch.cuda.manual_seed(42)
    
    Note over CI: 3. Precision Config
    CI->>Torch: torch.set_float32_matmul_precision("high")
    
    Note over CI: 4. Check DDP Request
    CI->>CI: get_dist_info()
    CI-->>CI: is_ddp_requested, rank, local_rank, world_size
    
    alt DDP Requested
        CI->>Torch: torch.device("cuda", local_rank)
        CI->>Torch: torch.cuda.set_device(device)
        CI->>Dist: dist.init_process_group(backend="nccl")
        CI->>Dist: dist.barrier()
    else Single GPU/CPU
        CI->>Torch: torch.device(device_type)
    end
    
    CI-->>Script: is_ddp_requested, rank, local_rank, world_size, device
```
Sources: [nanochat/common.py:174-208]()

### Cleanup

Every script that calls `compute_init()` should call `compute_cleanup()` before exit [nanochat/common.py:210]():

```python
def compute_cleanup():
    if is_ddp_initialized():
        dist.destroy_process_group()
```
This function safely destroys the process group only if it was initialized [nanochat/common.py:144-149, 210-213]().

---

## Distributed Training Utilities

nanochat provides query functions for DDP state management:

| Function | Logic | Source |
|----------|-------|--------|
| `is_ddp_requested()` | Returns `True` if `RANK`, `LOCAL_RANK`, and `WORLD_SIZE` env vars are present. | [nanochat/common.py:137-142]() |
| `get_dist_info()` | Parses env vars to return `(is_ddp, rank, local_rank, world_size)`. | [nanochat/common.py:151-161]() |
| `is_ddp_initialized()` | Checks `dist.is_initialized()`. | [nanochat/common.py:144-149]() |

---

## Logging Utilities

### ColoredFormatter: ANSI-Colored Logs

The `ColoredFormatter` class enhances `logging.Formatter` with ANSI color codes [nanochat/common.py:34-43](). It specifically highlights numbers, percentages, and units (GB, MB, %, docs) in `INFO` messages using regex substitution [nanochat/common.py:54-58]().

### print0(): Rank 0 Output

```python
def print0(s="",**kwargs):
    ddp_rank = int(os.environ.get('RANK', 0))
    if ddp_rank == 0:
        print(s, **kwargs)
```
**Purpose**: Print only from rank 0 to avoid duplicate output in DDP mode [nanochat/common.py:118-121]().

---

## File System Utilities

### get_base_dir(): Cache Directory

```python
def get_base_dir():
    if os.environ.get("NANOCHAT_BASE_DIR"):
        nanochat_dir = os.environ.get("NANOCHAT_BASE_DIR")
    else:
        home_dir = os.path.expanduser("~")
        cache_dir = os.path.join(home_dir, ".cache")
        nanochat_dir = os.path.join(cache_dir, "nanochat")
    os.makedirs(nanochat_dir, exist_ok=True)
    return nanochat_dir
```
**Default Path**: `~/.cache/nanochat/`. This can be overridden via `NANOCHAT_BASE_DIR` [nanochat/common.py:71-80]().

### download_file_with_lock(): Concurrent-Safe Downloads

This function uses a `.lock` file via `FileLock` to prevent race conditions when multiple ranks attempt to download the same file simultaneously [nanochat/common.py:82-116]().

**Diagram: File Lock Download Flow**

```mermaid
sequenceDiagram
    participant R0 as "Rank 0"
    participant Lock as "FileLock(.lock file)"
    participant FS as "File System"
    participant R1 as "Rank 1-7"
    
    par Rank 0 Path
        R0->>FS: Check if file exists
        FS-->>R0: Not found
        R0->>Lock: Acquire lock
        Lock-->>R0: Lock granted
        R0->>R0: Download file via urllib
        R0->>FS: Write file
        R0->>Lock: Release lock
    and Rank 1-7 Path
        R1->>FS: Check if file exists
        FS-->>R1: Not found
        R1->>Lock: Request lock
        Note over R1,Lock: Blocks here until R0 releases
        Lock-->>R1: Lock granted
        R1->>FS: Check if file exists (recheck)
        FS-->>R1: Found (R0 downloaded it)
        R1->>Lock: Release lock immediately
    end
```
Sources: [nanochat/common.py:82-116]()

---

## Performance Measurement: Hardware Capability Lookup

The codebase includes lookups for peak hardware performance used in MFU (Model FLOPs Utilization) and MBU (Model Bandwidth Utilization) calculations [scripts/infer_bench.py:15-17]().

### get_peak_flops()

Returns the peak BF16 TFLOPS of a GPU based on its name [nanochat/common.py:225-280](). It uses a pattern matching table `_PEAK_FLOPS_TABLE` [nanochat/common.py:228-272]().

| GPU Family | Model Substring | Peak BF16 TFLOPS |
|------------|-----------------|------------------|
| **Blackwell** | "GB200" | 2.5e15 |
| **Hopper** | "H100" (SXM) | 989e12 |
| **Ampere** | "A100" | 312e12 |
| **Ada** | "4090" | 165.2e12 |

### get_peak_bandwidth()

Returns the theoretical peak memory bandwidth in bytes/sec [nanochat/common.py:282-321](). This is critical for benchmarking the decode phase of inference, which is typically memory-bandwidth bound [scripts/infer_bench.py:10-13]().

| GPU Model | Peak Bandwidth |
|-----------|----------------|
| **H100 SXM** | 3.35 TB/s |
| **A100 80GB** | 2.04 TB/s |
| **RTX 4090** | 1.01 TB/s |

Sources: [nanochat/common.py:225-321](), [scripts/infer_bench.py:9-17]()

---

## Auxiliary Utilities

### autodetect_device_type()

Detects the best available hardware in the order: CUDA > MPS > CPU [nanochat/common.py:163-172]().

### DummyWandb

A no-op class that mimics the `wandb` API for environments where Weights & Biases is not configured or desired [nanochat/common.py:215-223]().

```python
class DummyWandb:
    def log(self, *args, **kwargs): pass
    def finish(self): pass
```
Sources: [nanochat/common.py:215-223]()

---

# Page: Dependency Management with uv

# Dependency Management with uv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document explains nanochat's dependency management system using `uv`, a high-performance Python package installer and resolver. It details the `pyproject.toml` configuration, the mechanism for handling specialized PyTorch builds (CPU vs. GPU), custom package indices, and the lock file system that ensures reproducible training environments. This system is designed to support the project's "single-complexity-dial" philosophy by providing a stable, high-performance foundation for both local development and large-scale GPU training.

---

## Dependency Configuration Overview

The nanochat project utilizes `pyproject.toml` to define its environment. Dependencies are stratified into core requirements, environment-specific extras (for hardware acceleration), and development tools.

**Diagram: Dependency Configuration Structure**

```mermaid
graph TB
    subgraph "pyproject.toml"
        ProjectMeta["[project]<br/>name='nanochat'<br/>version='0.1.0'<br/>requires-python='>=3.10'"]
        CoreDeps["dependencies=[]<br/>Core Dependencies"]
        OptDeps["[project.optional-dependencies]<br/>cpu=[...]<br/>gpu=[...]"]
        DevGroup["[dependency-groups]<br/>dev=[]"]
    end
    
    subgraph "Core Dependencies"
        PT["torch==2.9.1"]
        WB["wandb>=0.21.3"]
        TOK["tiktoken>=0.11.0<br/>rustbpe>=0.1.0"]
        Kernels["kernels>=0.11.7"]
        Utils["psutil>=7.1.0<br/>pyarrow>=21.0.0<br/>filelock>=3.19.0"]
        Num["numpy>=1.26.0"]
    end
    
    subgraph "Optional Extras"
        CPUExtra["cpu extra<br/>torch==2.9.1<br/>from pytorch-cpu index<br/>setuptools>=65.0.0"]
        GPUExtra["gpu extra<br/>torch==2.9.1<br/>from pytorch-cu128 index"]
    end
    
    subgraph "Dev Dependencies"
        Pytest["pytest>=8.0.0"]
        IPY["ipykernel>=7.1.0"]
        Plot["matplotlib>=3.10.8"]
        Env["python-dotenv>=1.2.1"]
    end
    
    ProjectMeta --> CoreDeps
    ProjectMeta --> OptDeps
    ProjectMeta --> DevGroup
    
    CoreDeps --> PT
    CoreDeps --> WB
    CoreDeps --> TOK
    CoreDeps --> Kernels
    CoreDeps --> Utils
    CoreDeps --> Num
    
    OptDeps --> CPUExtra
    OptDeps --> GPUExtra
    
    DevGroup --> Pytest
    DevGroup --> IPY
    DevGroup --> Plot
    DevGroup --> Env
```

**Sources:** [pyproject.toml:1-17](), [pyproject.toml:19-25](), [pyproject.toml:53-60]()

---

## Core Dependencies

The `dependencies` list in `pyproject.toml` includes the essential packages required for the full training and inference lifecycle.

| Category | Packages | Purpose |
|:---|:---|:---|
| **Deep Learning** | `torch==2.9.1`, `kernels` | Core framework and optimized GPU kernels. |
| **Data & Serialization** | `pyarrow`, `filelock`, `numpy` | Parquet shard handling and cross-process locking for data loading. |
| **Tokenization** | `tiktoken`, `rustbpe` | Fast BPE processing and encoding. |
| **Monitoring** | `wandb`, `psutil` | Experiment tracking and system resource logging. |

The strict pin of `torch==2.9.1` is essential for compatibility with advanced features like **Flash Attention 3** and specific hardware-aligned kernels used in the training pipeline. [pyproject.toml:15-15]()

**Sources:** [pyproject.toml:7-17]()

---

## PyTorch Installation Strategy

Nanochat uses `uv`'s advanced indexing to manage the large disparity between CPU and GPU builds of PyTorch. This allows the same configuration to serve both local development (Mac/Laptop) and high-performance clusters (H100/A100).

**Diagram: PyTorch Backend Resolution with uv**

```mermaid
graph LR
    subgraph "Installation Commands"
        CPUCmd["uv sync --extra cpu"]
        GPUCmd["uv sync --extra gpu"]
        DefaultCmd["uv sync<br/>(no extra)"]
    end
    
    subgraph "uv Resolution Logic"
        Sources["[tool.uv.sources]<br/>torch conditional routing"]
        CPUIndex["[[tool.uv.index]]<br/>name='pytorch-cpu'<br/>url='.../whl/cpu'"]
        GPUIndex["[[tool.uv.index]]<br/>name='pytorch-cu128'<br/>url='.../whl/cu128'"]
    end
    
    subgraph "Resolved Artifacts"
        CPUTorch["torch==2.9.1<br/>CPU-only build"]
        GPUTorch["torch==2.9.1<br/>CUDA 12.8 build"]
        DefaultTorch["torch==2.9.1<br/>PyPI default"]
    end
    
    CPUCmd --> Sources
    GPUCmd --> Sources
    DefaultCmd --> DefaultTorch
    
    Sources -->|extra=cpu| CPUIndex
    Sources -->|extra=gpu| GPUIndex
    
    CPUIndex --> CPUTorch
    GPUIndex --> GPUTorch
```

### Custom Index Declaration
The `[[tool.uv.index]]` blocks define the specific PyTorch wheel repositories. The `explicit = true` setting is crucial—it prevents `uv` from searching these indices for other packages, which speeds up resolution and prevents "dependency confusion" attacks. [pyproject.toml:43-51]()

```toml
[[tool.uv.index]]
name = "pytorch-cpu"
url = "https://download.pytorch.org/whl/cpu"
explicit = true

[[tool.uv.index]]
name = "pytorch-cu128"
url = "https://download.pytorch.org/whl/cu128"
explicit = true
```

### Conditional Source Routing
The `[tool.uv.sources]` section maps the `torch` package to a specific index based on which "extra" is active during the `uv sync` command. [pyproject.toml:37-41]()

```toml
[tool.uv.sources]
torch = [
    { index = "pytorch-cpu", extra = "cpu" },
    { index = "pytorch-cu128", extra = "gpu" },
]
```

**Sources:** [pyproject.toml:37-51]()

---

## Dependency Conflict Management

To prevent users from accidentally installing both CPU and GPU versions of PyTorch (which would lead to non-deterministic library loading or runtime crashes), `uv` is configured with an explicit conflict rule. [pyproject.toml:64-69]()

```toml
[tool.uv]
default-groups = []
conflicts = [
    [
        { extra = "cpu" },
        { extra = "gpu" },
    ],
]
```

If a user attempts `uv sync --extra cpu --extra gpu`, the resolver will throw an error immediately rather than attempting to merge the incompatible requirements.

**Sources:** [pyproject.toml:62-69]()

---

## Reproducible Builds with uv.lock

The `uv.lock` file provides a cryptographic snapshot of the entire dependency tree. It contains distinct resolution markers to handle the complexity of different Python versions and system platforms across both CPU and GPU variants.

### Lock File Mechanism
The lock file includes:
- **Exact Hashes:** Every package (e.g., `annotated-types` version `0.7.0`) is stored with its `sha256` hash and source URL to ensure supply chain security. [uv.lock:36-43]()
- **Transitive Resolution:** It maps out dependencies of dependencies (e.g., `cffi` requiring `pycparser`). [uv.lock:72-78]()
- **Resolution Markers:** Complex boolean logic (e.g., `python_full_version >= '3.12' and sys_platform == 'linux' and extra == 'extra-8-nanochat-gpu'`) ensures the correct wheel is selected for the specific environment and hardware extra requested. [uv.lock:4-26]()
- **Conflict Enforcement:** The lock file mirrors the `pyproject.toml` conflict rules, ensuring the `cpu` and `gpu` extras remain mutually exclusive in the locked state. [uv.lock:27-30]()

**Sources:** [uv.lock:1-83]()

---

## Development and Testing Configuration

### Dependency Groups
Non-production dependencies are isolated in the `dev` group. This includes tools for interactive development (`ipykernel`), visualization (`matplotlib`), and testing (`pytest`). [pyproject.toml:19-25]()

```toml
[dependency-groups]
dev = [
    "ipykernel>=7.1.0",
    "matplotlib>=3.10.8",
    "pytest>=8.0.0",
    "python-dotenv>=1.2.1",
]
```

### Pytest Options
The project uses specific markers to manage tests, particularly the "slow" markers for computationally expensive training or evaluation tests. [pyproject.toml:27-34]()

| Option | Value | Purpose |
|:---|:---|:---|
| `markers` | `slow` | Allows running `pytest -m "not slow"` to skip long-running tests. |
| `testpaths` | `["tests"]` | Restricts discovery to the `tests/` directory. |
| `python_files` | `test_*.py` | Standardizes test naming conventions. |

**Sources:** [pyproject.toml:20-34]()

---

## Summary of Installation Workflows

| Target Environment | Command | Result |
|:---|:---|:---|
| **Local Dev (No GPU)** | `uv sync --extra cpu --all-groups` | Installs CPU torch + all dev tools. |
| **GPU Cluster Training** | `uv sync --extra gpu` | Installs CUDA 12.8 torch and core training deps. |
| **Production Inference** | `uv sync` | Installs core dependencies only (minimal footprint). |

**Sources:** [pyproject.toml:1-70]()

---

# Page: Research and Development

# Research and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/LOG.md](dev/LOG.md)

</details>



This page documents the experimental research process behind nanochat's design decisions, primarily captured in [dev/LOG.md](). The experiment log tracks over 6 months of development (Jan-May 2026) with over 320 hyperparameter sweeps, architectural experiments, and optimization iterations that shaped the current codebase.

For information about the final training pipeline execution, see [Getting Started](#2). For details on the production model architecture, see [Model Architecture](#4). For the optimization system implementation, see [Optimization System](#5).

---

## 12.1 Experiment Log and Design History

The development log in [dev/LOG.md:1-1025]() chronicles the iterative research process that produced nanochat's current capabilities. Major milestones include precision management overhaul, dataset migration to ClimbMix, dataloader redesign, and Flash Attention 3 integration.

### Major System Evolution Timeline

```mermaid
gantt
    title "nanochat Research Timeline (Jan-May 2026)"
    dateFormat YYYY-MM-DD
    section Precision
    "COMPUTE_DTYPE explicit management" :done, 2026-03-04, 1d
    "FP16 GradScaler support" :done, 2026-03-04, 1d
    section Data
    "BOS-aligned dataloader" :done, 2026-01-13, 1d
    "ClimbMix dataset migration" :done, 2026-03-04, 1d
    section Architecture
    "Flash Attention 3 integration" :done, 2026-01-11, 1d
    "Sliding window attention" :done, 2026-01-11, 1d
    "Bigram hash embeddings" :done, 2026-01-27, 1d
    "Value embeddings" :done, 2026-01-17, 1d
    "Per-layer residual scalars" :done, 2026-01-11, 1d
    section Optimization
    "Polar Express orthogonalization" :done, 2026-01-10, 1d
    "NorMuon variance reduction" :done, 2026-01-10, 1d
    "Cautious weight decay" :done, 2026-01-10, 1d
    "320 hyperparameter sweeps" :done, 2026-01-19, 4d
    section Training
    "FP8 training with torchao" :done, 2026-02-02, 1d
    "Auto batch size scaling" :done, 2026-02-05, 1d
    section Negative
    "DyT Normalization attempt" :done, 2026-05-05, 1d
```

**Sources:** [dev/LOG.md:1-1025]()

### COMPUTE_DTYPE Precision Management

One of the most significant architectural changes was replacing `torch.amp.autocast` with explicit dtype management via a single global `COMPUTE_DTYPE` [dev/LOG.md:72-74](). This eliminated the "magic" of autocast's internal allowlists and provided fine-grained control over precision.

**Implementation:**
- [nanochat/common.py:18-22]() defines `COMPUTE_DTYPE` with auto-detection (SM 80+ → bf16, else fp32).
- [nanochat/gpt.py:112-115]() implements a custom `Linear` class that casts weights to match input dtype: `F.linear(x, self.weight.to(dtype=x.dtype))`.
- [scripts/base_train.py:228-232]() and [scripts/chat_sft.py:214-218]() add `GradScaler` support specifically for fp16 training.

**Key findings from [dev/LOG.md:72-105]():**
- Autocast was redundant for most ops (RMSNorm, CrossEntropy, Flash Attention) which handle their own dtypes [dev/LOG.md:78-79]().
- Custom `Linear` class provides identical functionality with explicit control [dev/LOG.md:82-84]().
- FP16 training requires `GradScaler` with distributed inf-sync via `all_reduce` with `ReduceOp.MAX` [dev/LOG.md:95-95]().

**Sources:** [dev/LOG.md:72-105](), [nanochat/common.py:18-22](), [nanochat/gpt.py:112-115](), [scripts/base_train.py:228-232]()

### Dataset Migration: FineWeb-EDU → ClimbMix

The most impactful single change to speedrun time was migrating from FineWeb-EDU 100B to ClimbMix 400B on 2026-03-04, reducing training time from 2h 46m to 2h 1m (**27% reduction**) [dev/LOG.md:107-109]().

**Changes made:**
- **Dataset:** Switched to `karpathy/climbmix-400b-shuffle` [dev/LOG.md:111-113]().
- **Model depth:** Reduced from d26 to d24 as ClimbMix trains more efficiently [dev/LOG.md:119-119]().
- **Validation:** Doubled evaluation tokens from 40 to 80 batches for stability [dev/LOG.md:121-121]().

**Sources:** [dev/LOG.md:107-124](), [nanochat/dataset.py:116-148]()

### BOS-Aligned Dataloader with Best-Fit Packing

The dataloader redesign ensured every training sequence starts with a BOS token, preventing the model from training on confusing mid-document tokens [dev/LOG.md:680-682]().

```mermaid
graph TB
    subgraph "BOS-Aligned Best-Fit Dataloader"
        Raw2["Raw Documents"]
        BOS2["Prepend BOS to each doc"]
        Buffer2["Buffer N documents"]
        Pack2["Best-Fit Packing Algorithm"]
        Result2["✓ Every row starts with BOS token<br/>✓ 100% utilization<br/>✓ 34.6% crop waste"]
        
        Raw2 --> BOS2
        BOS2 --> Buffer2
        Buffer2 --> Pack2
        Pack2 --> Result2
    end
```

**Implementation:** [nanochat/dataloader.py:175-230]() implements `tokenizing_distributed_data_loader_bos_bestfit()`. It uses a "BestFit-Crop" algorithm that buffers documents and picks the largest that fits entirely before cropping a document to fill the remaining space exactly [dev/LOG.md:710-720]().

**Sources:** [dev/LOG.md:680-742](), [nanochat/dataloader.py:175-230]()

For more details on the iterative development process, negative results, and architectural evolution, see [Experiment Log and Design History](#12.1).

---

## 12.2 Optimizer Evolution and Ablations

The optimizer evolved from basic implementations to a sophisticated hybrid system through systematic experimentation.

### Optimizer Architecture Evolution

```mermaid
graph TB
    subgraph "Optimizer Components"
        Matrices["Linear Weights"]
        Others["Embeddings/Scalars"]
        
        Matrices --> Muon["Muon Optimizer<br/>(Polar Express)"]
        Others --> AdamW["AdamW Optimizer"]
        
        Muon --> NorMuon["NorMuon Variance Reduction"]
        Muon --> Cautious["Cautious Weight Decay"]
    end
```

**Key Improvements:**
- **Polar Express:** Replaced Newton-Schulz with a 5-coefficient sign method for orthogonalization [dev/LOG.md:957-961]().
- **NorMuon:** Added per-neuron adaptive LR using a `second_momentum_buffer` [dev/LOG.md:963-967]().
- **Cautious WD:** Only decays weights where the update and weight have the same sign [dev/LOG.md:970-975]().

**Sources:** [dev/LOG.md:950-1007](), [nanochat/optim.py:284-350]()

For documentation on optimizer experiments including failed attempts like Hyperball and per-layer scalar tuning, see [Optimizer Evolution and Ablations](#12.2).

---

## 12.3 Architecture Experiments and Negative Results

Nanochat is the result of many "failed" experiments that informed the final lean architecture.

### Critical Negative Results

| Experiment | Status | Result/Reason | Log Entry |
|------------|--------|---------------|-----------|
| **DyT Normalization** | ❌ Rejected | Net worse on wall clock; 10% lower throughput vs master | [dev/LOG.md:7-15]() |
| **Mixture of Experts (MoE)** | ❌ Rejected | Dispatch overhead via `torch._grouped_mm` regressed MFU from 35% to 33% | [dev/LOG.md:122-124]() |
| **SwiGLU** | ❌ Rejected | Worse on step efficiency and wall clock vs ReLU² at our scale | [dev/LOG.md:208-230]() |
| **Multi-token prediction** | ❌ Rejected | +13GB memory overhead with no net wall-clock gain | [dev/LOG.md:820-842]() |
| **LeakyReLU(0.5)²** | ❌ Rejected | Slightly better quality but slower; net worse on wall clock | [dev/LOG.md:41-43]() |
| **SoftCap tuning** | ✅ Default | Tuned logit softcap; 20 was found to be the optimal value [dev/LOG.md:118-121]() |

### Scaling Laws Research

The "complexity dial" (controlled by `--depth`) was derived from extensive scaling law sweeps [runs/scaling_laws.sh:1-127](). Analysis of these sweeps is performed in [dev/scaling_analysis.ipynb]().

- **Batch Size:** Follows `Bopt ∝ D^0.383` [dev/LOG.md:159-206]().
- **Weight Decay:** Follows `WD ∝ 1/width²` [dev/LOG.md:982-1005]().
- **Tokens/Params:** Settled on a Kaplan-style ratio of ~10.5 [scripts/base_train.py:165-210]().

**Sources:** [dev/LOG.md:7-58](), [runs/scaling_laws.sh:1-127](), [scripts/base_train.py:165-210](), [dev/scaling_analysis.ipynb:1-175]()

For details on what didn't work and the lessons learned from architectural experiments, see [Architecture Experiments and Negative Results](#12.3).

---

# Page: Experiment Log and Design History

# Experiment Log and Design History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/LOG.md](dev/LOG.md)

</details>



This page documents the iterative research and development process behind nanochat. It provides a technical history of architectural evolution, optimization strategies, and the "negative results" (failed experiments) that shaped the final system. The primary record of these experiments is maintained in `dev/LOG.md`.

## Architectural Evolution and Precision Management

The codebase evolved from a "magic" abstraction layer to explicit, high-performance control over hardware resources.

### Explicit DType Management (Removing Autocast)
On March 4, 2026, `torch.amp.autocast` was removed from the entire codebase [dev/LOG.md:72-74](). The motivation was that `autocast` silently manages precision via internal allowlists, which was unnecessary as core components like `F.rms_norm`, `F.cross_entropy`, and Flash Attention already handle their own dtypes [dev/LOG.md:76-79]().

**Implementation Details:**
- **Global Precision Control**: A `COMPUTE_DTYPE` global is auto-detected in `nanochat/common.py`: SM 80+ (Ampere/Hopper) uses `bf16`, while older hardware or CPUs default to `fp32` [dev/LOG.md:83-84](). This can be overridden via the `NANOCHAT_DTYPE` environment variable [dev/LOG.md:83-84]().
- **Custom Linear Layer**: A custom `Linear(nn.Linear)` class was implemented in `nanochat/gpt.py` [nanochat/gpt.py:23-28]() to replace `autocast`. It explicitly casts weights to the input's dtype during the forward pass: `F.linear(x, self.weight.to(dtype=x.dtype))` [dev/LOG.md:84-84]().
- **Flash Attention 3 Fallback**: Since FA3 Hopper kernels do not support `fp16` or `fp32`, the system automatically falls back to SDPA when those precisions are active by setting `USE_FA3 = False` [dev/LOG.md:102-104]().

### FP16 Training with GradScaler
To support pre-Ampere GPUs (like V100/T4), explicit `fp16` support was added using `torch.amp.GradScaler` [dev/LOG.md:92-97]().
- **Scaling Logic**: The scaler is only initialized in `base_train.py` if `COMPUTE_DTYPE == torch.float16` [scripts/base_train.py:100-100]().
- **Sync Mechanism**: After gradient accumulation, the system performs a distributed infinity-sync via `scaler._found_inf_per_device` all-reduced with `ReduceOp.MAX` before the optimizer step [dev/LOG.md:95-95]().

Sources: [dev/LOG.md:72-105](), [nanochat/common.py:12-38](), [nanochat/gpt.py:23-28](), [scripts/base_train.py:90-110]()

## Dataset Evolution: The ClimbMix Upgrade

A pivotal moment in the project's history was the transition from FineWeb-EDU to ClimbMix.

| Date | Change | Impact |
| :--- | :--- | :--- |
| 2026-03-04 | FineWeb-EDU 100B → ClimbMix 400B | 27% reduction in Time-to-GPT-2 (2h 46m → 2h 1m) |
| 2026-03-04 | Model Depth d26 → d24 | Smaller model achieved GPT-2 capability due to data quality |
| 2026-03-04 | Eval Batches 40 → 80 | Doubled for more stable validation loss estimates |

ClimbMix is a curated 400B-token pretraining mixture hosted at `karpathy/climbmix-400b-shuffle` on HuggingFace [dev/LOG.md:111-114](). This change allowed the project to reach the GPT-2 performance threshold (CORE score 0.256525) with significantly fewer tokens (~7B tokens across 150 shards) [dev/LOG.md:117-121]().

Sources: [dev/LOG.md:107-123](), [nanochat/dataloader.py:1-50]()

## Advanced Optimizer Research

The optimizer evolved from a standard AdamW to a hybrid `DistMuonAdamW` system incorporating several research-grade enhancements.

### Muon Enhancements
The Muon optimizer, used for large 2D internal matrices in `nanochat/muon.py`, underwent several upgrades recorded in the log:
- **Polar Express**: Replaced Newton-Schulz with the Polar Express Sign Method, using 5 iteration steps with specific coefficients [dev/LOG.md:414-419]().
- **NorMuon Variance Reduction**: Added a low-rank variance estimator (beta2=0.95) to normalize updates [dev/LOG.md:421-427]().
- **Cautious Weight Decay**: Implemented a mask where decay is only applied if `update * weight >= 0`, preventing the optimizer from pulling weights across zero unnecessarily [dev/LOG.md:429-434]().

### Weight Decay Scaling Law
Experimental sweeps established a scaling law for weight decay: **WD ∝ 1/width²** [dev/LOG.md:441-463]().
- d8 (width 512): WD ~0.40
- d20 (width 1280): WD ~0.08

Sources: [dev/LOG.md:410-467](), [nanochat/muon.py:1-120]()

## Negative Results (What Didn't Work)

A significant portion of the design history involves features that were implemented but ultimately rejected because they did not improve the wall-clock Time-to-GPT-2.

### Parameter-Golf Sweep (2026-03-24)
A systematic sweep of ideas from `openai/parameter-golf` yielded mostly negative results for the nanochat scale [dev/LOG.md:19-69]():
- **LeakyReLU(0.5)^2**: Slightly better per-step quality but slower wall-clock due to compute overhead [dev/LOG.md:41-43]().
- **Partial RoPE**: Applying rotary embeddings to only 1/4 of dimensions was slightly worse [dev/LOG.md:46-48]().
- **LN Scale**: Multiplying block inputs by `1/sqrt(layer_idx+1)` before attention and MLP did not help [dev/LOG.md:49-51]().
- **Orthogonal Init**: Switched non-zero transformer matrices to orthogonal init; no improvement [dev/LOG.md:53-55]().
- **Exclusive Self Attention (XSA)**: Implemented on the deepest 3 non-VE layers; better step quality but not wall-clock efficient [dev/LOG.md:57-59]().

### DyT Normalization (2026-05-05)
Tried replacing standard normalization with Dynamic Tanh (DyT) [dev/LOG.md:7-16]().
- **Result**: Failed to outperform the baseline d12 model even after parameter tuning. Throughput was ~10% lower [dev/LOG.md:15-15]().

### Mixture of Experts (MoE)
A DeepSeekV3-style MoE was implemented as a drop-in replacement for the dense MLP [dev/LOG.md:122-124]().
- **Result**: While it improved per-step validation loss, the overhead of dispatching made it slower in wall-clock time for GPT-2 scale models [dev/LOG.md:123-124]().

### Multi-Token Prediction (MTP)
Predicted multiple tokens at once using an auxiliary loss [dev/LOG.md:280-285]().
- **Result**: Memory usage increased significantly (34GB to 47GB) with no improvement in wall-clock convergence [dev/LOG.md:295-300]().

### Varlen Attention
Used `flash_attn_varlen_func` to prevent attention leakage across document boundaries in packed sequences [dev/LOG.md:110-115]().
- **Result**: Negligible improvement (~0.0002 bpb), indicating the model handles document boundaries effectively without explicit masking [dev/LOG.md:130-137]().

Sources: [dev/LOG.md:7-16](), [dev/LOG.md:19-69](), [dev/LOG.md:122-137](), [dev/LOG.md:219-303]()

## Design History Diagrams

### Data and Precision Flow Evolution
This diagram illustrates how the system transitioned from `autocast` to explicit `COMPUTE_DTYPE` management.

```mermaid
graph TD
    subgraph "Legacy Logic (Pre-2026-03-04)"
        AC["torch.amp.autocast"]
        AC -.->|"Implicit Cast"| LIN_OLD["nn.Linear"]
    end

    subgraph "Current Logic (Explicit Precision)"
        ENV["NANOCHAT_DTYPE Env Var"] --> CD["COMPUTE_DTYPE (nanochat/common.py)"]
        HW["Hardware Detection (SM 80+)"] --> CD
        
        CD -->|"Cast at Init"| WTE["GPT.transformer.wte (nanochat/gpt.py)"]
        CD -->|"Cast in Forward"| LIN_NEW["Linear(nn.Linear) (nanochat/gpt.py)"]
        
        LIN_NEW -->|"F.linear(x, w.to(dtype=x.dtype))"| MATMUL["MatMul"]
    end

    subgraph "FP16 Path"
        SCALER["torch.amp.GradScaler (scripts/base_train.py)"]
        SCALER -->|"scale(loss)"| BACKWARD["loss.backward()"]
        BACKWARD -->|"unscale_(optimizer)"| SYNC["All-Reduce Inf Sync"]
    end
```
Sources: [dev/LOG.md:72-105](), [nanochat/common.py:12-35](), [nanochat/gpt.py:23-50](), [scripts/base_train.py:100-150]()

### Architectural Experimentation Landscape
This diagram maps the various components tested during the R&D phase to their implementation files.

```mermaid
graph LR
    subgraph "Successful Integrations"
        VE["Value Embeddings"] --> GPT["GPT (nanochat/gpt.py)"]
        SWA["Sliding Window"] --> FA["flash_attention.py"]
        BF["Best-Fit Packing"] --> DL["DataLoader (nanochat/dataloader.py)"]
        MU["Muon Upgrades"] --> OPT["DistMuonAdamW (nanochat/muon.py)"]
    end

    subgraph "Negative Results (Rejected)"
        MOE["Mixture of Experts"] -.->|"Overhead"| REJ((REJECTED))
        MTP["Multi-Token Pred"] -.->|"Memory"| REJ
        VAR["Varlen Attention"] -.->|"Complexity"| REJ
        XSA["Exclusive Self Attn"] -.->|"Wall Clock"| REJ
        DYT["DyT Normalization"] -.->|"Throughput"| REJ
    end

    GPT -->|"CORE Metric"| EVAL["scripts/base_eval.py"]
    DL -->|"ClimbMix"| GPT
```
Sources: [dev/LOG.md:7-16](), [dev/LOG.md:19-69](), [dev/LOG.md:107-123](), [dev/LOG.md:122-137](), [nanochat/gpt.py:1-250]()

---

# Page: Optimizer Evolution and Ablations

# Optimizer Evolution and Ablations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/LOG.md](dev/LOG.md)
- [nanochat/optim.py](nanochat/optim.py)

</details>



## Purpose and Scope

This page chronicles the evolution of the `MuonAdamW` optimizer from its initial implementation to its current state, documenting major enhancements and ablation experiments. The focus is on algorithmic improvements to the Muon optimizer component (Polar Express, NorMuon, cautious weight decay) and hyperparameter tuning experiments, both successful and unsuccessful.

For the final optimizer architecture and usage in training, see [Optimization System](#5). For hyperparameter scaling laws and auto-configuration, see [The Complexity Dial: Auto-Configuration System](#3.2).

## Optimizer Evolution Timeline

The `MuonAdamW` optimizer evolved through several major enhancements from January to May 2026. Each enhancement was validated empirically before adoption.

```mermaid
timeline
    title "Optimizer Evolution Timeline (Jan-May 2026)"
    section "Initial Implementation"
        Jan 8 : "Gradient clipping removed"
              : "Base Muon + AdamW hybrid"
    section "Major Enhancements"
        Jan 10 : "Polar Express orthogonalization"
               : "NorMuon variance reduction"
               : "Cautious weight decay"
               : "Weight decay schedule (1.0 to 0.0)"
    section "Scaling Laws"
        Jan 11-17 : "Per-layer residual scalars (x0_lambdas)"
        Jan 19-22 : "Hyperparameter sweep (320 experiments)"
                  : "Weight decay scaling law (1/width^2)"
    section "Recent Refinements"
        Feb 19 : "Mixture of Experts (negative)"
        Mar 2 : "SoftCap tuning (logit cap 20)"
        Mar 4 : "Explicit dtype management (autocast removal)"
        Mar 24 : "Parameter-Golf Sweep (Negative)"
        May 5 : "DyT Normalization (Negative)"
```

**Sources:** [dev/LOG.md:1-963](), [dev/LOG.md:7-17]()

## Major Optimizer Enhancements

### Polar Express Orthogonalization

The original Muon implementation used Newton-Schulz iteration for orthogonalization. In January 2026, this was replaced with the "Polar Express Sign Method" from [Amsel et al., arXiv:2505.16932](https://arxiv.org/abs/2505.16932).

**Implementation Details:**

The Polar Express method uses 5 iterations with pre-computed coefficients optimized for convergence. The implementation in `muon_step_fused` [nanochat/optim.py:112-150]() handles both tall and wide matrices to ensure correct orthogonalization regardless of layer dimensions.

```mermaid
graph TB
    subgraph "Polar_Express_Orthogonalization_Flow"
        G["Gradient G (M x N matrix)"]
        NORM["Normalize: G / (||G|| x 1.01 + eps)"]
        ITER["5 Iterations with coefficient tuples (a,b,c)"]
        
        subgraph "Per_Iteration_Tall_Matrix_M_gt_N"
            A["A = X.mT @ X"]
            B["B = b*A + c*(A @ A)"]
            UPDATE["X = a*X + X @ B"]
        end
        
        subgraph "Per_Iteration_Wide_Matrix_M_le_N"
            A2["A = X @ X.mT"]
            B2["B = b*A + c*(A @ A)"]
            UPDATE2["X = a*X + B @ X"]
        end
        
        ORTHO["Orthogonalized Update"]
        
        G --> NORM
        NORM --> ITER
        ITER --> A
        A --> B
        B --> UPDATE
        ITER --> A2
        A2 --> B2
        B2 --> UPDATE2
        UPDATE --> ORTHO
        UPDATE2 --> ORTHO
    end
```

The coefficients are stored in `polar_express_coeffs` [nanochat/optim.py:102-108]() and computed for `num_iters=5`, `safety_factor=2e-2`, `cushion=2`.

**Sources:** [nanochat/optim.py:102-108](), [nanochat/optim.py:112-150](), [dev/LOG.md:889-900]()

### NorMuon Variance Reduction

NorMuon adds per-neuron adaptive learning rates to normalize update scales after orthogonalization. The orthogonalization process produces non-uniform scales across neurons; NorMuon compensates by maintaining per-row or per-column variance estimates.

**Algorithm Flow:**

```mermaid
graph LR
    subgraph "NorMuon_Variance_Reduction"
        ORTHO["Orthogonalized Update G"]
        VMEAN["Compute per-row/col variance: v_mean = G.square().mean(dim=red_dim)"]
        VNORM["Original norm: v_norm = sqrt(sum(v_mean * dim_size))"]
        BUFFER["Update momentum buffer: second_momentum_buffer.lerp_(v_mean, 1 - beta2)"]
        STEP["Compute step_size: second_momentum_buffer.rsqrt()"]
        SCALE["Rescale to preserve norm: v_norm_new from scaled values"]
        FINAL["Final update: G * (step_size * v_norm/v_norm_new)"]
        
        ORTHO --> VMEAN
        VMEAN --> VNORM
        VMEAN --> BUFFER
        BUFFER --> STEP
        STEP --> SCALE
        VNORM --> FINAL
        SCALE --> FINAL
    end
```

**Memory Overhead:** The `second_momentum_buffer` has shape `(12, 768, 1)` or `(12, 1, 3072)` [nanochat/optim.py:116](), adding negligible memory per parameter compared to the full gradient buffer.

**Implementation:** The reduction dimension is chosen based on matrix shape [nanochat/optim.py:155-164]():
- **Tall matrices (rows > cols):** Reduce over columns (`red_dim = -1`), buffer shape `[..., rows, 1]` [nanochat/optim.py:159-160]()
- **Wide matrices (rows <= cols):** Reduce over rows (`red_dim = -2`), buffer shape `[..., 1, cols]` [nanochat/optim.py:163-164]()

**Sources:** [nanochat/optim.py:112-168](), [dev/LOG.md:901-907]()

### Cautious Weight Decay

Standard weight decay always pulls parameters toward zero. Cautious weight decay only applies decay when the gradient and weight have the same sign (both pushing in the same direction).

**Motivation:** When a gradient is pushing a weight away from zero, standard weight decay fights against the gradient. Cautious decay only regularizes when it aligns with the optimization direction.

**Implementation Details:**

```mermaid
graph TB
    subgraph "Cautious_Weight_Decay_Logic"
        UPDATE["Update direction: g"]
        WEIGHT["Current weight: stacked_params"]
        MASK["mask = (g * stacked_params) >= 0 (same sign check)"]
        APPLY["params.sub_(lr*g + lr*wd*params*mask)"]
        
        UPDATE --> MASK
        WEIGHT --> MASK
        MASK --> APPLY
    end
```

The implementation inline computes the mask during the update to avoid `torch.compile` recompilation issues [nanochat/optim.py:166-170]().

**Sources:** [nanochat/optim.py:166-170](), [dev/LOG.md:908-917]()

## Negative Results and Failed Experiments

### DyT Normalization (May 5, 2026)

**Hypothesis:** Replacing standard normalization with Dynamic Transformation (DyT) could improve stability or performance.

**Implementation:**
- Used `gamma * tanh(alpha * x) + beta` with learnable scalar `alpha` [dev/LOG.md:11]().
- Added separate initializers for attention vs other sites [dev/LOG.md:12]().
- Included LLM-specific `sqrt(d_model)` embedding scale [dev/LOG.md:13]().

**Result:** Failed to outperform the baseline d12 model on master, even with extensive parameter tuning. Throughput was also ~10% lower [dev/LOG.md:15]().

**Sources:** [dev/LOG.md:7-17]()

### Parameter-Golf Ideas Sweep (Mar 24, 2026)

A sweep of ideas from `openai/parameter-golf` was conducted to find cheap improvements to wall-clock time. Most were unsuccessful:

- **LeakyReLU(0.5)²**: Replaced `relu²` in MLP. Better per-step but slower wall-clock [dev/LOG.md:42-43]().
- **Partial RoPE**: Applied rotary embeddings to only 1/4 of head dimension. Resulted in slightly worse performance [dev/LOG.md:47-48]().
- **LN Scale**: Multiplied normalized input by `1/sqrt(layer_idx+1)`. No improvement [dev/LOG.md:49-51]().
- **Orthogonal Init**: Switched non-zero matrices to orthogonal init. No improvement [dev/LOG.md:53-55]().
- **Exclusive Self Attention (XSA)**: Projected against plain `v` path on deep layers. Better per-step but too slow for wall-clock [dev/LOG.md:57-59]().

**Sources:** [dev/LOG.md:19-68]()

### Mixture of Experts (Feb 19, 2026)

**Hypothesis:** A DeepSeekV3-style MoE layer could improve the Pareto frontier of performance vs compute.

**Implementation:**
- 8 routed experts, top-2 routing with sigmoid gating [dev/LOG.md:77-78]().
- 1 shared expert processing all tokens [dev/LOG.md:78]().
- Used `torch._grouped_mm` for dispatching tokens to experts [dev/LOG.md:81]().

**Result:** While it improved per-step validation loss, it was not a net improvement on wall clock time due to MoE overhead at the GPT-2 scale [dev/LOG.md:71-72](). `torch._grouped_mm` also lacked FP8 support, complicating precision management [dev/LOG.md:94-96]().

**Sources:** [dev/LOG.md:69-96]()

### Hyperball/MuonH Optimization (Jan 29, 2026)

**Hypothesis:** Constraining weights to a hypersphere of fixed radius might improve optimization by preventing magnitude drift.

**Method:** Implemented Hyperball optimization [dev/LOG.md:258-261]().

**Result:** Abandoned. It performed worse than the baseline Muon across multiple experiments, including LR sweeps and learnable RMSNorm scales [dev/LOG.md:263-273]().

**Sources:** [dev/LOG.md:258-276]()

### Gradient Clipping Removal (Jan 8, 2026)

**Hypothesis:** Gradient clipping may be unnecessary overhead if gradients are naturally well-behaved.

**Results:**
- No benefit at any scale (d12, d20) [dev/LOG.md:951]().
- Gradient norm never exceeds 1.0 naturally [dev/LOG.md:954]().
- Clipping adds ~2% time overhead from all-reduce [dev/LOG.md:955]().

**Result:** All gradient clipping code deleted to improve MFU [dev/LOG.md:963]().

**Sources:** [dev/LOG.md:948-963]()

## Hyperparameter Sweep Results

A comprehensive sweep of ~320 experiments across d12 → d16 → d20 explored optimal optimizer hyperparameters [dev/LOG.md:419-421]().

### Weight Decay Scaling Law: WD ∝ 1/width²

Experiments revealed that optimal weight decay scales inversely with the square of model width [dev/LOG.md:919-944]():

| Depth | Width (channels) | Optimal WD |
|-------|------------------|------------|
| d8    | 512              | 0.40       |
| d12   | 768              | 0.22       |
| d16   | 1024             | 0.10       |
| d20   | 1280             | 0.08       |

**Sources:** [dev/LOG.md:919-944]()

### Per-Layer Scalar Tuning (x0_lambdas)

**Finding:** Adding momentum to the residual connection scalars (`x0_lambdas`) provided small but consistent gains [dev/LOG.md:424-427]().

**x0_beta1 Sweep at d20:**
- **0.96** was found to be the optimal value, yielding a -0.0007 val/bpb improvement [dev/LOG.md:444]().
- Values above 0.97 led to sharp performance cliffs [dev/LOG.md:445-446]().

**Sources:** [dev/LOG.md:419-474]()

## Final Optimizer Architecture

The `MuonAdamW` and `DistMuonAdamW` classes implement the hybrid optimizer with all enhancements.

```mermaid
graph TB
    subgraph "Hybrid_Optimizer_Architecture"
        GROUPS["Parameter Groups"]
        
        MUON_GROUP["Muon Group: 2D matrix parameters (transformer weights)"]
        
        ADAMW_GROUP["AdamW Group: embeddings, scalars (wte, lm_head, lambdas)"]
        
        MUON_STEP["muon_step_fused: Nesterov momentum, Polar Express, NorMuon, Cautious WD"]
        
        ADAMW_STEP["adamw_step_fused: Standard momentum, Adam bias correction, WD"]
        
        GROUPS --> MUON_GROUP
        GROUPS --> ADAMW_GROUP
        MUON_GROUP --> MUON_STEP
        ADAMW_GROUP --> ADAMW_STEP
    end
```

### Class Hierarchy

**`MuonAdamW` [nanochat/optim.py:174]():** Single-GPU reference implementation.
**`DistMuonAdamW` [nanochat/optim.py:319]():** Multi-GPU distributed implementation using ZeRO-2 style sharding and async communication [nanochat/optim.py:470-532]().

**Sources:** [nanochat/optim.py:174-556]()

---

# Page: Architecture Experiments and Negative Results

# Architecture Experiments and Negative Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/LOG.md](dev/LOG.md)

</details>



## Purpose and Scope

This page documents architectural features, optimizations, and training techniques that were implemented and tested but ultimately **not adopted** into nanochat. Each experiment includes motivation, implementation details, results, and lessons learned. Understanding these negative results is crucial for avoiding redundant work and appreciating the design decisions that shaped the current architecture.

For experiments that **succeeded** and were integrated, see the Optimization System and Model Architecture sections. For the overall development history, see the Experiment Log and Design History.

---

## DyT Normalization (May 2026)

### Motivation
Following industry discussion regarding Dynamic Tanh (DyT) normalization, an experiment was conducted to replace standard `F.rms_norm` [nanochat/gpt.py:43]() with DyT for d12-scale pretraining [dev/LOG.md:7-9]().

### Implementation
DyT was implemented using the formula `gamma * tanh(alpha * x) + beta`, featuring a learnable scalar `alpha` and per-channel `gamma`/`beta` [dev/LOG.md:11](). The experiment included:
- Separate `alpha` initializers for attention versus other normalization sites [dev/LOG.md:12]().
- Optional embedding DyT [dev/LOG.md:13]().
- Integration of the LLM-specific `sqrt(d_model)` embedding scale [dev/LOG.md:13]().

### Results
Despite parameter tuning, no variation of the idea outperformed the baseline d12 model [dev/LOG.md:15](). Furthermore, the implementation resulted in a **~10% reduction in throughput** (tokens per second) [dev/LOG.md:15]().

**Sources:** [dev/LOG.md:7-17](), [nanochat/gpt.py:42-43]()

---

## Parameter-Golf Ideas Sweep (March 2026)

### Motivation
A review of the `openai/parameter-golf` repository was conducted to identify small, simple architectural tweaks that might transfer to nanochat pretraining without bloating the codebase [dev/LOG.md:19-21]().

### Ideas Tried and Results

| Experiment | Implementation | Result | Source |
| :--- | :--- | :--- | :--- |
| **LeakyReLU(0.5)²** | Replaced `relu^2` in `MLP` [nanochat/gpt.py:137]() with `leaky_relu(x, 0.5)^2` | Slightly better per-step quality, but slower. Net worse on wall clock. | [dev/LOG.md:41-43]() |
| **Partial RoPE** | Applied rotary embeddings [nanochat/gpt.py:57-63]() to only the first quarter of head dimension | Slightly worse. | [dev/LOG.md:45-47]() |
| **LN Scale** | Multiplied block normalized input by `1/sqrt(layer_idx+1)` | Did not help. | [dev/LOG.md:49-51]() |
| **Orthogonal Init** | Switched non-zero matrices to orthogonal initialization | Did not help. | [dev/LOG.md:53-55]() |
| **Exclusive Self Attention (XSA)** | Projected against plain `v` path rather than `v + VE` on deep layers | Better step quality, worse wall-clock. Not worth compute. | [dev/LOG.md:57-59]() |

**Sources:** [dev/LOG.md:19-69](), [nanochat/gpt.py:57-137]()

---

## Multi-Token Prediction

### Motivation
Multi-token prediction (MTP) predicts not just the next token but the next `n` tokens at each position. The hypothesis was that this additional training signal would improve learning efficiency.

### Implementation

Title: Multi-Token Prediction Architecture
```mermaid
graph TB
    subgraph "Standard Next-Token Prediction"
        "INPUT1"["Input Sequence<br/>[t₁, t₂, ..., tₙ]"]
        "LOGITS1"["Logits<br/>[L₁, L₂, ..., Lₙ]"]
        "TARGET1"["Targets<br/>[t₂, t₃, ..., tₙ₊₁]"]
        "LOSS1"["Loss = CE(Lᵢ, tᵢ₊₁)"]
        
        "INPUT1" --> "LOGITS1"
        "LOGITS1" --> "LOSS1"
        "TARGET1" --> "LOSS1"
    end
    
    subgraph "Multi-Token Prediction (n=3)"
        "INPUT2"["Input Sequence<br/>[t₁, t₂, ..., tₙ]"]
        "LOGITS2"["Logits<br/>[L₁, L₂, ..., Lₙ]"]
        "TARGET2A"["Targets +1<br/>[t₂, t₃, ..., tₙ₊₁]"]
        "TARGET2B"["Targets +2<br/>[t₃, t₄, ..., tₙ₊₂]"]
        "TARGET2C"["Targets +3<br/>[t₄, t₅, ..., tₙ₊₃]"]
        "LOSS2"["Loss = w₁·CE(Lᵢ, tᵢ₊₁) +<br/>w₂·CE(Lᵢ, tᵢ₊₂) +<br/>w₃·CE(Lᵢ, tᵢ₊₃)"]
        
        "INPUT2" --> "LOGITS2"
        "LOGITS2" --> "LOSS2"
        "TARGET2A" --> "LOSS2"
        "TARGET2B" --> "LOSS2"
        "TARGET2C" --> "LOSS2"
    end
    
    subgraph "Annealing Schedule"
        "PHASE1"["0-33%: w=[1.0, 0.5, 0.25→0]"]
        "PHASE2"["33-67%: w=[1.0, 0.5→0]"]
        "PHASE3"["67-100%: w=[1.0]"]
        
        "PHASE1" --> "PHASE2" --> "PHASE3"
    end
```

The implementation used batched computation with `unfold` operations to avoid multiple loss function calls.

**Sources:** [dev/LOG.md:19-69]() (General reference to architectural sweeps)

### Results

| Metric | Baseline | MTP (n=3) |
| :--- | :--- | :--- |
| GPU Memory | 34 GB | 47 GB (+38%) |
| MFU | 41% | 40% |
| val/bpb (wall clock) | baseline | **noticeably worse** |

**Verdict**: The 13GB memory overhead and reduced MFU made this approach strictly worse on wall-clock time.

---

## Activation Functions: SwiGLU

### Motivation
SwiGLU (Swish-Gated Linear Unit) is used in modern LLMs like LLaMA. It was tested against the `relu^2` activation currently used in `nanochat/gpt.py` [nanochat/gpt.py:137]().

### Implementation

Title: MLP Activation Function Comparison
```mermaid
graph LR
    subgraph "ReLU² MLP (nanochat/gpt.py:129-139)"
        "X1"["x<br/>(n_embd)"]
        "FC1"["c_fc<br/>Linear(n, 4n)"]
        "RELU"["ReLU²"]
        "PROJ1"["c_proj<br/>Linear(4n, n)"]
        
        "X1" --> "FC1" --> "RELU" --> "PROJ1"
    end
    
    subgraph "SwiGLU MLP (Experimental)"
        "X2"["x<br/>(n_embd)"]
        "W1"["w1 (gate)<br/>Linear(n, 8n/3)"]
        "W2"["w2 (up)<br/>Linear(n, 8n/3)"]
        "W3"["w3 (down)<br/>Linear(8n/3, n)"]
        "SILU"["SiLU"]
        "MUL"["×"]
        
        "X2" --> "W1" --> "SILU" --> "MUL"
        "X2" --> "W2" --> "MUL"
        "MUL" --> "W3"
    end
```

**Sources:** [nanochat/gpt.py:129-139](), [dev/LOG.md:41-43]()

### Results
SwiGLU underperformed `relu^2` on step efficiency and wall-clock time at the GPT-2 scale. **ReLU² remains the choice for this architecture** [nanochat/gpt.py:7]().

---

## Mixture of Experts (MoE)

### Motivation
MoE provides conditional computation. A DeepSeekV3-style MoE was implemented as a drop-in replacement for the dense `MLP` class [nanochat/gpt.py:129]().

### Implementation

Title: Mixture of Experts Architecture
```mermaid
graph TB
    subgraph "Dense MLP (nanochat/gpt.py:129-139)"
        "X1"["Tokens<br/>(B×T, n_embd)"]
        "MLP1"["MLP<br/>(4× expansion)"]
        "OUT1"["Output<br/>(B×T, n_embd)"]
        
        "X1" --> "MLP1" --> "OUT1"
    end
    
    subgraph "MoE Layer (DeepSeekV3-style Experiment)"
        "X2"["Tokens<br/>(B×T, n_embd)"]
        
        subgraph "Routing Logic"
            "ROUTER"["Router<br/>Linear(n, num_experts)"]
            "TOPK"["Sigmoid + Top-2"]
            "SORT"["Sort by expert"]
        end
        
        subgraph "Expert Computation"
            "E0"["Expert 0"]
            "E1"["Expert 1"]
            "EDOT"["..."]
            "E7"["Expert 7"]
            "SHARED"["Shared Expert"]
            "GROUPED"["torch._grouped_mm"]
        end
        
        "SCATTER"["Scatter back"]
        "COMBINE"["Weighted combine"]
        "OUT2"["Output<br/>(B×T, n_embd)"]
        
        "X2" --> "ROUTER" --> "TOPK" --> "SORT"
        "SORT" --> "GROUPED"
        "E0" -.-> "GROUPED"
        "E1" -.-> "GROUPED"
        "EDOT" -.-> "GROUPED"
        "E7" -.-> "GROUPED"
        "X2" --> "SHARED"
        "GROUPED" --> "SCATTER" --> "COMBINE"
        "SHARED" --> "COMBINE"
        "COMBINE" --> "OUT2"
    end
```

**Key findings**:
- Grouped matmul dispatch overhead plus token sorting exceeded FLOP savings at this scale.
- Maintenance complexity did not justify the marginal gains in specific narrow regimes.

**Sources:** [dev/LOG.md:19-69](), [nanochat/gpt.py:129-139]()

---

## Attention Mechanism Experiments

### Varlen Attention
**Motivation**: Use `flash_attn_varlen_func` to prevent attention leakage across document boundaries in packed sequences.
**Result**: The improvement in validation metrics was negligible and did not justify the code complexity. The current implementation uses `flash_attn_func` which handles causal masking and sliding windows efficiently [nanochat/gpt.py:108]().

### Attention Gates and Smear Gates
**Motivation**: Learnable gates on attention output or token blending.
**Result**: No significant improvement; increased memory usage and parameter count. The current architecture uses a `ve_gate` for Value Residuals [nanochat/gpt.py:80](), which was found to be more effective than general attention gating.

**Sources:** [nanochat/gpt.py:80-126](), [dev/LOG.md:57-59]()

---

## Optimizer Experiments

### Hyperball (MuonH)
**Motivation**: Constrain weights to a sphere of initial radius.
**Result**: Could not outperform the baseline `MuonAdamW` [nanochat/gpt.py:23]() despite LR sweeps and scaling tweaks.

### Gradient Clipping
**Motivation**: Standard practice in LLM training to prevent instability.
**Result**: Gradient norms in nanochat naturally stay below 1.0. Clipping added overhead due to the required `all_reduce` for global norm calculation. The codebase currently relies on stable initialization and `Muon`'s inherent stability [nanochat/gpt.py:23]().

**Sources:** [nanochat/gpt.py:22-24](), [dev/LOG.md:53-55]()

---

## Key Lessons Learned

1. **Complexity Tax**: Features must provide substantial improvements to justify maintenance.
2. **Dataset Quality Dominates**: The switch to **ClimbMix 400B** [dev/LOG.md:107-109]() provided a 27% speedup, far exceeding any architectural tweak.
3. **Wall Clock is the Metric**: Step-wise improvements (like LeakyReLU² or XSA) are discarded if they increase training time per token [dev/LOG.md:43-59]().
4. **Precision Matters**: Explicit dtype management and removing `autocast` in favor of custom `Linear` layers [nanochat/gpt.py:45-51]() provided better control and eliminated "magic" behavior [dev/LOG.md:72-79]().

**Sources:** [dev/LOG.md:1-125](), [nanochat/gpt.py:45-51]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_optim.py](tests/test_optim.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



This guide provides essential information for developers contributing to `nanochat`. It covers the repository structure, development workflows, testing conventions, and contribution guidelines. The goal is to help you navigate the codebase, understand where different components live, and follow the project's development practices.

For information about training models, see [Base Model Pretraining](#3). For details on the model architecture, see [Model Architecture](#4). For inference deployment, see [Inference and Deployment](#10).

---

## Repository Structure

The `nanochat` repository is organized into a simple, flat directory structure that separates concerns clearly: core library code, executable scripts, evaluation tasks, orchestration scripts, development artifacts, and tests.

For a detailed breakdown of the file system, see [Repository Structure](#13.1).

### Directory Layout

| Directory | Purpose |
|:---|:---|
| `nanochat/` | Core library modules (infrastructure) [nanochat/]() |
| `scripts/` | Executable entry points (training, eval, inference) [scripts/]() |
| `tasks/` | Evaluation benchmark implementations [tasks/]() |
| `runs/` | Orchestration shell scripts [runs/]() |
| `dev/` | Development logs, documentation, and leaderboard [dev/]() |
| `tests/` | Test suite [tests/]() |

### Core Library (`nanochat/`)

The `nanochat/` directory contains the foundational modules used across all training, evaluation, and inference scripts. These are pure Python library code with no entry points.

| Module | Purpose | Key Entities |
|:---|:---|:---|
| `common.py` | Device management, DDP utilities, logging | `COMPUTE_DTYPE`, `compute_init()`, `autodetect_device_type()` [nanochat/common.py:20]() |
| `gpt.py` | Transformer model definition | `GPT`, `GPTConfig`, `Block` |
| `optim.py` | Hybrid optimizer | `MuonAdamW`, `DistMuonAdamW` [nanochat/optim.py:19]() |
| `dataloader.py` | Distributed data loading with packing | `tokenizing_distributed_data_loader_bos_bestfit()` |
| `engine.py` | Inference engine with KV cache | `Engine`, `KVCache`, `sample_next_token` [nanochat/engine.py:82-169]() |
| `flash_attention.py` | Unified FA3/SDPA interface | `flash_attn_func`, `flash_attn_with_kvcache` [nanochat/flash_attention.py:107-131]() |
| `checkpoint_manager.py` | Model serialization | `save_checkpoint()`, `load_model()` [nanochat/checkpoint_manager.py:21]() |
| `execution.py` | Sandboxed code execution | `execute_code()`, `ExecutionResult` [nanochat/execution.py:11]() |

### Repository Structure Diagram

```mermaid
graph TB
    subgraph "EntryPoints"
        [Scripts] --> ["scripts/<br/>Python modules (-m)<br/>★ Executable"]
        [Runs] --> ["runs/<br/>Shell scripts<br/>★ Orchestration"]
    end
    
    subgraph "CoreInfrastructure"
        [Nanochat] --> ["nanochat/<br/>Library modules<br/>★ Imported by scripts"]
        [Tasks] --> ["tasks/<br/>Benchmark definitions<br/>★ Evaluation logic"]
    end
    
    subgraph "SupportingFiles"
        [Tests] --> ["tests/<br/>pytest test suite"]
        [Dev] --> ["dev/<br/>Logs & utilities"]
        [Config] --> ["pyproject.toml<br/>Dependencies"]
        [Lock] --> ["uv.lock<br/>Reproducible builds"]
    end
    
    [Runs] -->|"bash runs/speedrun.sh"| [Scripts]
    [Scripts] -->|"import nanochat.*"| [Nanochat]
    [Scripts] -->|"import tasks.*"| [Tasks]
    [Tests] -->|"import nanochat.*"| [Nanochat]
    [Tests] -->|"import scripts.*"| [Scripts]
    
    [Config] -->|"uv sync"| [Lock]
```

**Sources:** [nanochat/engine.py:1-12](), [nanochat/checkpoint_manager.py:21](), [nanochat/flash_attention.py:1-15](), [nanochat/execution.py:11](), [nanochat/optim.py:19]()

---

## Development Workflow

### Setting Up the Development Environment

`nanochat` uses `uv` for dependency management, providing fast, reproducible builds with a lockfile.

**1. Clone and Install:**
The project uses `pyproject.toml` to manage dependencies, including specific indices for CPU and GPU variants of PyTorch.

```bash
uv sync --extra gpu --group dev
source .venv/bin/activate
```

### Making Changes

**Quick Iteration Loop:**
For rapid experimentation, the recommended workflow is to train a small model (e.g., depth 12, ~5 minutes), observe metrics, modify code, and repeat.

```bash
OMP_NUM_THREADS=1 torchrun --standalone --nproc_per_node=8 -m scripts.base_train -- \
    --depth=12 \
    --run="d12" \
    --model-tag="d12" \
    --core-metric-every=999999 \
    --sample-every=-1 \
    --save-every=-1
```

**Key metrics to monitor in wandb:**
1. `val_bpb` (bits per byte) vs `step`, `total_training_time`, and `total_training_flops`.
2. `core_metric` (DCLM CORE score).
3. `train/mfu` (Model FLOPs Utilization) and `train/tok_per_sec`.

### The "Complexity Dial" Design Philosophy

All changes must work across the entire model size spectrum via the `--depth` parameter. When you set `--depth`, the system automatically scales hyperparameters like width, heads, and learning rates. Your improvements must be principled enough to generalize via scaling laws.

### Development Workflow Diagram

```mermaid
graph LR
    subgraph "LocalDevelopment"
        [Edit] --> ["Edit code<br/>nanochat/*.py<br/>scripts/*.py"]
        [Test] --> ["Run tests<br/>pytest tests/"]
        [Experiment] --> ["Quick experiment<br/>scripts.base_train --depth=12"]
    end
    
    subgraph "Validation"
        [Monitor] --> ["Monitor metrics<br/>val_bpb, core_metric<br/>mfu, tok_per_sec"]
        [Sweep] --> ["Test across depths<br/>d12, d16, d20, d24"]
        [Speedrun] --> ["Full speedrun<br/>runs/speedrun.sh"]
    end
    
    subgraph "Contribution"
        [PR] --> ["Create Pull Request"]
        [Review] --> ["Qualitative review<br/>Not gnarly/bloated<br/>Generalizable<br/>Principled"]
        [Merge] --> ["Merge to master<br/>Update leaderboard"]
    end
    
    [Edit] --> [Test]
    [Test] --> [Experiment]
    [Experiment] --> [Monitor]
    [Monitor] -->|"Improvement?"| [Sweep]
    [Sweep] -->|"Works for all depths?"| [Edit]
    [Speedrun] -->|"CORE > 0.256525?"| [PR]
    [PR] --> [Review]
    [Review] --> [Merge]
    
    [Monitor] -->|"No improvement"| [Edit]
    [Sweep] -->|"Fails at some depth"| [Edit]
```

**Sources:** [nanochat/common.py:20](), [nanochat/optim.py:19]()

---

## Testing and Validation

For detailed documentation on the test suite and validation patterns, see [Testing and Validation](#13.2).

### Running Tests

`nanochat` uses `pytest` for its test suite. Tests are located in the `tests/` directory.

**Run all tests:**
```bash
python -m pytest tests/ -v
```

### Key Test Coverage

The test suite includes critical validation for hardware compatibility, optimizer behavior, and engine logic:
- **Attention Fallback:** Ensuring that the `flash_attn` module correctly switches between Flash Attention 3 (FA3) on Hopper GPUs and PyTorch SDPA on other hardware [nanochat/flash_attention.py:2-15]().
- **Optimizer Determinism:** `MuonAdamW` is tested to ensure identical parameters across bitwise identical runs [tests/test_optim.py:64-78]().
- **Sandboxed Execution:** The tool-use execution environment is tested against memory limits, timeouts, and adversarial system calls [tests/test_execution.py:26-51]().
- **Tokenizer Round-trips:** Verifying BPE encoding/decoding and conversation masking [tests/test_tokenizer.py:31-80]().
- **Task Mixture:** Ensuring `TaskMixture` covers examples deterministically and handles oversampling [tests/test_tasks.py:46-64]().

### Testing and Validation Diagram

```mermaid
graph TB
    subgraph "AutomatedTests"
        [Pytest] --> ["pytest tests/"]
        [AttnTests] --> ["Attention Fallback<br/>tests/test_attention_fallback.py"]
        [OptimTests] --> ["MuonAdamW Logic<br/>tests/test_optim.py"]
        [ExecTests] --> ["Sandbox Security<br/>tests/test_execution.py"]
    end
    
    subgraph "HardwareAndSafety"
        [FA3] --> ["_load_flash_attention_3<br/>Hopper/sm90 Check"]
        [SDPA] --> ["_sdpa_attention<br/>Fallback Logic"]
        [Sandbox] --> ["execute_code<br/>timeout & memory limits"]
    end
    
    subgraph "CoreLogic"
        [Muon] --> ["Muon Update<br/>Orthogonalization check"]
        [KVCache] --> ["KVCache<br/>In-place updates"]
    end
    
    [Pytest] --> [AttnTests]
    [Pytest] --> [OptimTests]
    [Pytest] --> [ExecTests]
    
    [AttnTests] --> [FA3]
    [AttnTests] --> [SDPA]
    [ExecTests] --> [Sandbox]
    [OptimTests] --> [Muon]
    [AttnTests] --> [KVCache]
```

**Sources:** [nanochat/flash_attention.py:23-102](), [tests/test_optim.py:64-115](), [tests/test_execution.py:11-51](), [tests/test_tokenizer.py:10-80](), [tests/test_tasks.py:46-64]()

---

## Infrastructure and Utilities

### Checkpoint Management

`nanochat` includes a robust checkpointing system capable of saving and loading model states for resuming training or inference [nanochat/checkpoint_manager.py:21]().

### Calculator Tool Integration

The `Engine` supports a secure calculator tool that allows the model to perform math and string operations during generation. This is backed by `nanochat.execution` which provides:
- **Safety:** Disabling destructive functions like `os.system` or `shutil.rmtree` [tests/test_execution.py:41-51]().
- **Resource Limits:** Enforcement of timeouts and memory limits to prevent runaway processes [tests/test_execution.py:26-39]().
- **Isolation:** Environment scrubbing and temporary directory management for file writes [tests/test_execution.py:58-71]().

**Sources:** [nanochat/flash_attention.py:1-15](), [nanochat/checkpoint_manager.py:21](), [nanochat/execution.py:11](), [tests/test_execution.py:11-84]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document outlines the directory layout and organization of the `nanochat` codebase. It describes the purpose of each top-level directory and the key files within them, providing a map for navigating the repository.

---

## Directory Overview

The `nanochat` repository follows a clear separation between library code, executable scripts, training workflows, dataset implementations, and development artifacts.

| Directory | Purpose | Key Contents |
|:---|:---|:---|
| `nanochat/` | Core library modules | `gpt.py`, `optim.py`, `dataloader.py`, `engine.py`, `core_eval.py`, `report.py` |
| `scripts/` | Executable entry points | `base_train.py`, `chat_sft.py`, `chat_web.py`, `chat_cli.py` |
| `tasks/` | Dataset and task implementations | `mmlu.py`, `gsm8k.py`, `spellingbee.py`, `common.py` |
| `runs/` | Complete training workflows | `speedrun.sh`, `miniseries.sh`, `scaling_laws.sh` |
| `dev/` | Research artifacts and utilities | `LOG.md`, `LEADERBOARD.md`, `nanochat.png` |
| `tests/` | Test suite | `test_engine.py`, `test_dataloader.py` |

**Sources:** [README.md:12-22](), [README.md:32-44](), [README.md:48-60]()

---

## Repository Structure Diagram

The following diagram bridges the high-level functional stages of the LLM lifecycle to the specific code entities and scripts responsible for them.

Title: System Architecture and Entity Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserIntent["User wants to train/chat"]
    end

    subgraph "Code_Entity_Space_(scripts/)"
        direction LR
        SPEEDRUN["runs/speedrun.sh<br/>(Orchestrator)"]
        BASE_TRAIN["scripts.base_train<br/>(Pretraining)"]
        CHAT_SFT["scripts.chat_sft<br/>(Fine-tuning)"]
        CHAT_WEB["scripts.chat_web<br/>(Deployment)"]
    end

    subgraph "Core_Library_(nanochat/)"
        GPT_MODEL["gpt.py<br/>class GPT"]
        MUON_OPT["optim.py<br/>class DistMuonAdamW"]
        LOADER["dataloader.py<br/>class DataLoader"]
        INFERENCE["engine.py<br/>class Engine"]
        CORE_EVAL["core_eval.py<br/>evaluate_example"]
        REPORT["report.py<br/>generate_header"]
    end

    subgraph "Data_&_Tasks_(tasks/)"
        TASK_MIX["tasks.common<br/>class TaskMixture"]
        HUB_LOADER["tasks.common<br/>load_hub_dataset"]
        SFT_DATA["tasks.mmlu<br/>tasks.gsm8k<br/>tasks.spellingbee"]
    end

    UserIntent --> SPEEDRUN
    SPEEDRUN --> BASE_TRAIN
    SPEEDRUN --> CHAT_SFT
    SPEEDRUN --> CHAT_WEB

    BASE_TRAIN --> GPT_MODEL
    BASE_TRAIN --> MUON_OPT
    BASE_TRAIN --> LOADER
    BASE_TRAIN --> CORE_EVAL

    CHAT_SFT --> TASK_MIX
    TASK_MIX --> SFT_DATA
    SFT_DATA --> HUB_LOADER

    CHAT_WEB --> INFERENCE
    INFERENCE --> GPT_MODEL
```

**Sources:** [README.md:48-52](), [tasks/common.py:45-51](), [tasks/common.py:129-135]()

---

## Core Library Directory (`nanochat/`)

The `nanochat/` directory contains the foundational building blocks. These modules are imported by training and inference scripts.

| Module | Purpose | Key Implementation Details |
|:---|:---|:---|
| `gpt.py` | Model Architecture | Implements `class GPT` with `class TransformerBlock`. Includes `class GPTConfig` for hyperparameter scaling. |
| `optim.py` | Optimization | Implements `class MuonAdamW` and `class DistMuonAdamW` for distributed matrix optimization. |
| `dataloader.py` | Data Ingestion | Implements `class DataLoader` using a best-fit packing algorithm for 100% token utilization. |
| `engine.py` | Inference | Implements `class Engine` with `class KVCache` for autoregressive decoding. |
| `core_eval.py` | Evaluation | Functions like `evaluate_example` and `render_prompts_mc` for DCLM CORE metrics. |
| `report.py` | Diagnostics | Utilities for generating training report cards, including git info, GPU stats, and "bloat" metrics. |
| `common.py` | Infrastructure | Shared utilities: `compute_init()`, `print0()`, and `COMPUTE_DTYPE` selection. |

**Sources:** [tasks/common.py:18-18](), [README.md:88-98]()

---

## Scripts Directory (`scripts/`)

The `scripts/` directory contains the main entry points for the different stages of the LLM pipeline. These are typically executed via `torchrun` or `python -m`.

### Training Pipeline Flow

This diagram illustrates how data flows through the different scripts during a full training run, starting from raw dataset preparation to a deployable chat interface.

Title: Data Flow from Pretraining to Inference
```mermaid
graph LR
    subgraph "Data_Preparation"
        REPACKAGE["dev/repackage_data_reference.py"]
        DATA_SHARDS["ClimbMix-400B<br/>Parquet Shards"]
    end

    subgraph "Base_Pretraining"
        BASE_TRAIN["scripts.base_train"]
        BASE_CKPT["model_XXXXX.pt"]
    end

    subgraph "Alignment_(SFT)"
        CHAT_SFT["scripts.chat_sft"]
        CHAT_CKPT["model_sft.pt"]
    end

    subgraph "Inference"
        CHAT_WEB["scripts.chat_web"]
        CHAT_CLI["scripts.chat_cli"]
    end

    REPACKAGE --> DATA_SHARDS
    DATA_SHARDS --> BASE_TRAIN
    BASE_TRAIN --> BASE_CKPT
    BASE_CKPT --> CHAT_SFT
    CHAT_SFT --> CHAT_CKPT
    CHAT_CKPT --> CHAT_WEB
    CHAT_CKPT --> CHAT_CLI
```

**Sources:** [README.md:48-58](), [README.md:12-22]()

---

## Development and Research (`dev/`)

The `dev/` directory is the research hub of the project, containing documentation of the iterative development process and assets.

*   **`LOG.md`**: A chronological record of architectural changes, hyperparameter sweeps, and "negative results" (what didn't work). [README.md:100-103]()
*   **`LEADERBOARD.md`**: Detailed instructions on how to participate in the "Time-to-GPT-2" challenge and reference metrics. [README.md:26-26]()
*   **`nanochat.png`**: The project logo. [README.md:3-3]()
*   **`scaling_laws_jan26.png`**: Visual representation of the scaling laws used to calculate hyperparameters based on model depth. [README.md:4-6]()

**Sources:** [README.md:26-26](), [README.md:100-103]()

---

## Task Implementation (`tasks/`)

The `tasks/` directory contains the logic for supervised fine-tuning and evaluation tasks.

*   **`tasks/common.py`**: Defines the base `Task` class [tasks/common.py:85-90](), the `TaskMixture` utility [tasks/common.py:129-135]() used to blend different data sources, and the `HubDataset` [tasks/common.py:21-25]() wrapper for HuggingFace parquet exports.
*   **`tasks/common.py` Implementation**: Includes `load_hub_dataset` [tasks/common.py:45-51]() which uses `FileLock` [tasks/common.py:59-59]() to handle multi-process downloads safely under `torchrun`.
*   **`tasks/mmlu.py`**: Implements the MMLU dataset task for categorical evaluation.
*   **`tasks/gsm8k.py`**: Implements the GSM8K math benchmark, including handling of tool calls.
*   **`tasks/spellingbee.py`**: Implements tasks designed to improve model spelling and counting.
*   **`tasks/customjson.py`**: Allows loading conversations from custom JSONL files, often used for identity conversations.

**Sources:** [tasks/common.py:21-82](), [tasks/common.py:129-150]()

---

## Key Files in Root

*   **`pyproject.toml`**: Manages dependencies via `uv`. It includes specific configurations for `torch`, `tiktoken`, and hardware-specific extras like `gpu` (for CUDA) and `cpu`. [README.md:32-44]()
*   **`README.md`**: The primary entry point for the project, containing the "Time-to-GPT-2" leaderboard and quick-start instructions. [README.md:1-24]()
*   **`uv.lock`**: The lockfile for deterministic dependency resolution.
*   **`.gitignore`**: Specifies files and directories to be ignored by version control, such as `.venv/`, `__pycache__/`, `wandb/`, and `eval_bundle/`. [.gitignore:1-14]()

**Sources:** [README.md:1-44](), [.gitignore:1-14]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanochat/engine.py](nanochat/engine.py)
- [nanochat/flash_attention.py](nanochat/flash_attention.py)
- [nanochat/fp8.py](nanochat/fp8.py)
- [tests/test_attention_fallback.py](tests/test_attention_fallback.py)
- [tests/test_engine.py](tests/test_engine.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_optim.py](tests/test_optim.py)
- [tests/test_tasks.py](tests/test_tasks.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)

</details>



This page documents the testing infrastructure and validation workflows used in nanochat. The project employs a layered validation strategy: (1) **unit tests** for critical inference components, (2) **integration tests** for model equivalence and optimizer behavior, and (3) **evaluation-based validation** through the CORE metric and sandboxed execution tests. Testing focuses on the inference engine, attention mechanisms, and the custom optimizer, ensuring high-performance kernels and fallback paths remain numerically consistent.

## Testing Infrastructure

The project uses `pytest` as its test framework, configured through `pyproject.toml`. Tests are organized in the `tests/` directory and follow standard discovery patterns [pyproject.toml:31-34]().

### Pytest Configuration

The configuration defines markers and discovery rules to balance speed and coverage:

| Setting | Value | Purpose |
|---------|-------|---------|
| `testpaths` | `["tests"]` | Root directory for test discovery [pyproject.toml:31]() |
| `python_files` | `test_*.py` | Pattern for test modules [pyproject.toml:32]() |
| `markers` | `slow` | Mark expensive tests (e.g., long generations) [pyproject.toml:28-30]() |

The `slow` marker allows developers to skip time-intensive tests during rapid iteration using `pytest -m "not slow"`. This is essential when testing non-critical paths where fast feedback is prioritized.

### Running Tests

Tests are executed using standard commands:

```bash
# Run all tests
python -m pytest tests/ -v

# Skip slow tests
python -m pytest -m "not slow" -v

# Run specific test file
python -m pytest tests/test_engine.py -v
```

The test suite is included in the `dev` dependency group [pyproject.toml:20-25](), allowing installation via `uv sync --group dev`.

**Sources:** [pyproject.toml:20-34]()

## Unit Test Coverage

Unit testing focuses on the `Engine`, `flash_attention`, `optim`, and `tokenizer` modules, which handle complex state management and hardware-specific optimizations.

### Engine and KV Cache Validation

The `Engine` [nanochat/engine.py:169]() and `KVCache` [nanochat/engine.py:82]() are tested to ensure correctness of the two-phase generation (prefill/decode) and state management.

- **KV Cache State**: `test_kv_cache_basic` [tests/test_engine.py:84-121]() verifies that the cache correctly tracks position via `cache_seqlens` [nanochat/engine.py:102]() and returns correct views for each layer.
- **Prefill Copying**: `test_kv_cache_prefill` [tests/test_engine.py:124-156]() ensures that `KVCache.prefill()` [nanochat/engine.py:123]() correctly duplicates cached KV tensors and smear state from a batch-1 prefill to a multi-sample generation batch.
- **Sampling Diversity**: `test_multi_sample_first_token_diversity` [tests/test_engine.py:158-198]() validates that when generating multiple samples, the first token is independently sampled for each row rather than broadcast, preventing identical sample starts.
- **Reproducibility**: `test_seed_reproducibility` [tests/test_engine.py:201-213]() ensures that providing the same seed to `generate_batch` [nanochat/engine.py:208]() results in bit-identical token sequences.

**Sources:** [nanochat/engine.py:82-210](), [tests/test_engine.py:84-213]()

### Tokenizer and Task Machinery

The `tokenizer` tests ensure that the custom `RustBPETokenizer` [nanochat/tokenizer.py:10]() handles BPE merges and special tokens correctly.

```mermaid
graph TD
    subgraph "Tokenizer Validation (tests/test_tokenizer.py)"
        RoundTrip["test_encode_decode_roundtrip"]
        Specials["test_special_tokens"]
        ConvRender["test_render_conversation_masks"]
    end

    subgraph "Task Machinery (tests/test_tasks.py)"
        Mixture["TaskMixture"]
        HubDS["HubDataset"]
        Slicing["test_task_slicing"]
    end

    subgraph "Code Entities"
        RustBPE["RustBPETokenizer"]
        TaskClass["Task"]
        RenderConv["render_conversation"]
    end

    RoundTrip --> RustBPE
    Specials --> RustBPE
    ConvRender --> RenderConv
    Mixture --> TaskClass
    HubDS --> Slicing
```

**Sources:** [tests/test_tokenizer.py:10-137](), [tests/test_tasks.py:10-92]()

#### Conversation Rendering
The `test_render_conversation_masks` [tests/test_tokenizer.py:61-80]() is a critical test that verifies the SFT loss masking logic. It ensures that only assistant responses are supervised (mask=1), while user prompts and system messages are ignored (mask=0). It also validates that tool outputs (from the interpreter) are masked out while the tool calls themselves are supervised [tests/test_tokenizer.py:95-115]().

### Optimizer Validation

The `MuonAdamW` optimizer [nanochat/optim.py:19]() is tested for numerical parity and convergence.

- **AdamW Parity**: `test_adamw_matches_torch_reference` [tests/test_optim.py:48-61]() ensures the fused AdamW implementation matches `torch.optim.AdamW` exactly.
- **Muon Orthogonality**: `test_muon_update_is_orthogonalized` [tests/test_optim.py:99-115]() verifies that the Muon update (after Polar iteration) produces semi-orthogonal matrices by checking the spread of singular values.
- **Convergence**: `test_convergence` [tests/test_optim.py:80-97]() runs a toy optimization problem to ensure the hybrid optimizer correctly minimizes a loss surface.

**Sources:** [tests/test_optim.py:19-115]()

### Attention Fallback Tests

The `flash_attention` module provides a unified interface that switches between Flash Attention 3 (FA3) and PyTorch SDPA [nanochat/flash_attention.py:2-15]().

```mermaid
graph TD
    subgraph "Test Class: TestFA3VsSDPA"
        FA3["FA3 Path (Hopper Only)"]
        SDPA["SDPA Fallback Path"]
        Compare["assert_close()"]
    end

    subgraph "Scenarios (tests/test_attention_fallback.py)"
        Causal["test_basic_causal"]
        Sliding["test_sliding_window"]
        GQA["test_gqa"]
        KV["test_kvcache_single_token"]
    end

    FA3 --> Compare
    SDPA --> Compare
    Compare --> Causal
    Compare --> Sliding
    Compare --> GQA
    Compare --> KV
```

**Sources:** [tests/test_attention_fallback.py:51-165](), [nanochat/flash_attention.py:115-185]()

#### FA3 vs SDPA Equivalence
If a Hopper GPU is detected (`HAS_FA3` [nanochat/flash_attention.py:50]()), `TestFA3VsSDPA` [tests/test_attention_fallback.py:52]() runs identical inputs through both `_fa3.flash_attn_func` and the SDPA fallback `_sdpa_attention`.
- **Sliding Window**: Validates that SDPA's explicit mask generation [nanochat/flash_attention.py:99-110]() matches FA3's kernel-level windowing [tests/test_attention_fallback.py:86-99]().
- **KV Cache**: Verifies that in-place cache updates in the SDPA fallback [nanochat/flash_attention.py:168-171]() produce bit-equivalent results to FA3's `flash_attn_with_kvcache` [tests/test_attention_fallback.py:155-165]().

## Sandboxed Execution Validation

A dedicated test suite `tests/test_execution.py` validates the Python sandbox used for tool use and HumanEval evaluation.

| Test Case | Purpose | Implementation |
|-----------|---------|----------------|
| `test_timeout_kills_infinite_loop` | Resource exhaustion protection | `execute_code("while True: pass", timeout=2.0)` [tests/test_execution.py:26-31]() |
| `test_memory_limit` | Memory safety | 1GB allocation vs 256MB limit [tests/test_execution.py:34-38]() |
| `test_destructive_functions_disabled` | Security | Blocks `os.system`, `shutil.rmtree`, etc. [tests/test_execution.py:41-50]() |
| `test_writes_go_to_tempdir` | Filesystem isolation | Ensures files don't leak outside sandbox [tests/test_execution.py:58-61]() |
| `test_environment_is_scrubbed` | Secret protection | Checks `os.environ` is cleared [tests/test_execution.py:64-70]() |

**Sources:** [tests/test_execution.py:8-84](), [nanochat/execution.py:11]()

## FP8 Validation

The `fp8` module [nanochat/fp8.py:1]() implements a minimal tensorwise scaling strategy. While primarily validated through training stability, the implementation includes a `_Float8Matmul` autograd function [nanochat/fp8.py:125]() that is marked with `@torch._dynamo.allow_in_graph` to ensure compatibility with `torch.compile` [nanochat/fp8.py:124](). The quantization logic in `_to_fp8` [nanochat/fp8.py:82]() uses `double` precision for scale calculation to ensure consistent numerics between eager mode and compiled kernels [nanochat/fp8.py:95-97]().

**Sources:** [nanochat/fp8.py:72-150]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dev/LOG.md](dev/LOG.md)
- [nanochat/dataloader.py](nanochat/dataloader.py)
- [nanochat/dataset.py](nanochat/dataset.py)
- [nanochat/engine.py](nanochat/engine.py)
- [nanochat/gpt.py](nanochat/gpt.py)
- [nanochat/optim.py](nanochat/optim.py)
- [scripts/base_train.py](scripts/base_train.py)
- [tests/test_engine.py](tests/test_engine.py)

</details>



This page provides definitions for codebase-specific terminology, architectural components, and domain concepts used throughout the `nanochat` repository. It serves as a technical reference for engineers to understand the specific implementation of optimization algorithms, data structures, and hardware-specific abstractions.

## Core Architectural Concepts

### The Complexity Dial (`--depth`)
The primary hyperparameter in `nanochat`. It is a single integer representing the number of layers in the GPT transformer [README.md:6-7](). Setting this dial triggers an auto-configuration system that scales width, heads, learning rates, and training horizons to maintain compute-optimality [README.md:77-87]().

### CORE Score
A benchmark metric used to evaluate model capability, derived from the DCLM paper [README.md:12](). It aggregates performance across 22 evaluations (e.g., ARC, MMLU). The "GPT-2 threshold" is defined as **0.256525** [README.md:24]().

### BPB (Bits Per Byte)
A vocabulary-size-invariant unit for validation loss [README.md:101-102](). It allows for comparing models trained with different tokenizers or vocabulary sizes by normalizing the negative log-likelihood.

---

## Optimization & Precision

### Muon
A high-performance optimizer for matrix parameters (2D weights). It uses **Polar Express** for orthogonalization and **NorMuon** for variance reduction [nanochat/optim.py:67-87]().
*   **Polar Express**: An orthogonalization method using a sign-based iteration to compute the zeroth power of the gradient [nanochat/optim.py:79-82](). It uses specific coefficients for quintic iteration [nanochat/optim.py:100-108]().
*   **NorMuon**: A variance reduction technique that applies a per-neuron/column adaptive learning rate to normalize update scales [nanochat/optim.py:84-86]().
*   **MuonEq**: Row equilibration that rescales each row to the mean row norm to improve the conditioning of the spectrum entering orthogonalization [nanochat/optim.py:89-90]().
*   **Cautious Weight Decay**: A mechanism implemented in the fused step that applies updates only when the gradient and parameter signs align [nanochat/optim.py:125-126]().

### COMPUTE_DTYPE
A global configuration that manages explicit precision across the model, replacing the "magic" of `torch.amp.autocast` [dev/LOG.md:74-79](). It is auto-detected based on hardware: `bf16` for Ampere+ (SM 80+), `fp16` for pre-Ampere (requiring a `GradScaler`), and `fp32` for CPU/MPS [nanochat/common.py:17-32]().

### Linear (Custom Layer)
A specialized `nn.Linear` subclass that explicitly casts weights to the input's `dtype` during the forward pass [nanochat/gpt.py:45-51](). This ensures matmuls occur in `COMPUTE_DTYPE` while keeping master weights in `fp32` for optimizer precision [nanochat/common.py:13-15]().

### System Flow: Optimizer to Hardware
The following diagram bridges the high-level optimizer logic to the specific code entities that execute the training step.

**Diagram: Optimization and Precision Pipeline**
```mermaid
graph TD
    subgraph "LogicSpace"
        [A_TrainingLoop] --> [B_WeightUpdate]
        [B_WeightUpdate] --> [C_PrecisionManagement]
    end

    subgraph "CodeEntitySpace"
        [B_WeightUpdate] --> [D_MuonAdamW]
        [D_MuonAdamW] --> [F_muon_step_fused]
        [D_MuonAdamW] --> [G_adamw_step_fused]
        
        [C_PrecisionManagement] --> [H_COMPUTE_DTYPE]
        [C_PrecisionManagement] --> [I_Linear_forward]
    end

    subgraph "Execution"
        [F_muon_step_fused] --> [J_PolarExpressIteration]
        [G_adamw_step_fused] --> [K_FusedAdamWKernel]
        [I_Linear_forward] --> [L_F_linear_cast]
    end
```
**Sources:** [nanochat/optim.py:24-64](), [nanochat/optim.py:112-149](), [nanochat/gpt.py:45-51](), [nanochat/common.py:13-32]()

---

## Data Pipeline Terms

### ClimbMix-400B
The default pretraining dataset, a 400-billion token mixture of web text, code, and math [dev/LOG.md:107-114](). It is stored as Parquet shards hosted on HuggingFace [nanochat/dataset.py:23-27]().

### BOS-Aligned Best-Fit
The data packing strategy used in the `dataloader` [nanochat/dataloader.py:4-8](). 
*   **BOS-Aligned**: Every sequence in a batch begins with the `<|bos|>` token [nanochat/dataloader.py:5]().
*   **Best-Fit**: An algorithm that searches a document buffer to find the largest document that fits the remaining space in a sequence, minimizing waste while maintaining 100% token utilization (no padding) [nanochat/dataloader.py:81-94]().

### Row Group (RG)
The unit of sharding within a Parquet file. The dataloader uses `rg_idx` to manage distributed data loading and resumption [nanochat/dataloader.py:29-31]().

---

## RL Training Terms

### GRPO (nanochat variant)
A simplified reinforcement learning approach mentioned in research notes for tasks like GSM8K.
*   **Trust-Region Removal**: Simplification by removing KL regularization to a reference model.
*   **DAPO Normalization**: Usage of token-level normalization instead of sequence-level.
*   **Advantage Calculation**: Usage of simple group-relative rewards (e.g., reward - mean_reward).

---

## Inference & Engine Concepts

### Engine
The inference orchestrator that manages token generation, tool use, and the KV cache [nanochat/engine.py:169-173](). It handles the transition from **Prefill** (processing the prompt) to **Decode** (generating new tokens) [nanochat/engine.py:181-205]().

### KVCache (FA3 Style)
A Key-Value cache designed for **Flash Attention 3**. Unlike traditional caches, it stores tensors in `(B, T, H, D)` layout and allows for in-place updates via the `flash_attn_with_kvcache` API [nanochat/engine.py:82-90]().

### Calculator Tool
A "tool use" mechanism where the model can trigger Python execution by generating specific tokens (e.g., `<|python_start|>`). The `Engine` intercepts these, evaluates the expression safely with a timeout, and injects the result back into the generation stream [nanochat/engine.py:46-80]().

### System Flow: Inference Request to Hardware
The following diagram maps the inference lifecycle from natural language prompt to code-level cache management.

**Diagram: Inference Engine Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        [P_UserPrompt] --> [G_GeneratedResponse]
    end

    subgraph "CodeEntitySpace"
        [P_UserPrompt] --> [E_Engine_generate]
        [E_Engine_generate] --> [PRE_Engine_prefill]
        [PRE_Engine_prefill] --> [KVC_P_KVCache_prefill]
        [E_Engine_generate] --> [LOOP_GenerationLoop]
        [LOOP_GenerationLoop] --> [SNT_sample_next_token]
        [LOOP_GenerationLoop] --> [TOOL_use_calculator]
        [LOOP_GenerationLoop] --> [ADV_KVCache_advance]
    end

    subgraph "HardwareSpace"
        [LOOP_GenerationLoop] --> [FA3_CausalSelfAttention_forward]
        [FA3_CausalSelfAttention_forward] --> [KVC_L_KVCache_get_layer_cache]
        [FA3_CausalSelfAttention_forward] --> [KERNEL_flash_attn_with_kvcache]
    end
```
**Sources:** [nanochat/engine.py:82-138](), [nanochat/engine.py:141-156](), [nanochat/engine.py:169-220](), [nanochat/gpt.py:106-122]()

---

## Table of Code Pointers

| Term | File Reference | Primary Role |
| :--- | :--- | :--- |
| `GPTConfig` | [nanochat/gpt.py:29-40]() | Defines model dimensions and sliding window patterns. |
| `MuonAdamW` | [nanochat/optim.py:23-24]() | Hybrid optimizer combining AdamW and Muon. |
| `list_parquet_files` | [nanochat/dataset.py:32-65]() | Discovers data shards and handles legacy path fallbacks. |
| `apply_rotary_emb` | [nanochat/gpt.py:57-65]() | Implements RoPE (Rotary Positional Embeddings). |
| `ve_gate` | [nanochat/gpt.py:81-82]() | Gating mechanism for ResFormer-style Value Embeddings. |
| `RowState` | [nanochat/engine.py:160-168]() | Tracks per-sequence state (Python blocks, forced tokens) during batch inference. |
| `KVCache` | [nanochat/engine.py:82-105]() | Manages memory for KV pairs during inference. |
| `muon_step_fused` | [nanochat/optim.py:112-149]() | Compiled kernel for the Muon optimization step. |
| `adamw_step_fused` | [nanochat/optim.py:24-64]() | Compiled kernel for the AdamW optimization step. |

**Sources:** [nanochat/gpt.py:29-82](), [nanochat/optim.py:23-149](), [nanochat/dataset.py:32-65](), [nanochat/engine.py:82-168]()