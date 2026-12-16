<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanochat · page 2 Getting Started · fetched 2026-11-26 -->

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

