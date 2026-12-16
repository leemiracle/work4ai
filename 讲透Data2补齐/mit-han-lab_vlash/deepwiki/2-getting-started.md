<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides instructions for installing VLASH and preparing your environment for training and running Vision-Language-Action (VLA) policies. It covers system requirements, dependency installation, and verification of the setup.

For detailed installation steps and troubleshooting, see [Installation](#2.1). For quick training examples, see [Quick Start: Training](#2.2). For quick inference examples, see [Quick Start: Inference](#2.3).

## System Requirements

VLASH requires the following minimum specifications:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python Version | ≥ 3.10, < 3.13 | Tested on 3.10, 3.11, 3.12 |
| GPU | NVIDIA GPU with CUDA support | Required for training and inference |
| GPU Memory (Training) | ≥ 12GB | For LoRA fine-tuning |
| GPU Memory (Inference) | ≥ 8GB | For π₀.₅ policy deployment |
| Operating System | Linux or macOS | Windows may require WSL |
| Disk Space | ≥ 20GB | For models, datasets, and dependencies |

**Sources:** [README.md:40-47](), [pyproject.toml:10-16]()

## Installation Overview

VLASH installation follows a three-step process: environment creation, system dependency installation, and Python package installation.

### Installation Flow Diagram

```mermaid
graph TD
    Start["User Machine"]
    CondaEnv["conda create -n vlash python=3.10<br/>conda activate vlash"]
    FFmpeg["conda install ffmpeg=7.1.1 -c conda-forge"]
    PipInstall["pip install -e ."]
    
    subgraph "Installed Components"
        LeRobot["lerobot==0.4.1<br/>Datasets, Models, Robots"]
        Transformers["transformers<br/>fix/lerobot_openpi branch"]
        PEFT["peft==0.18.0<br/>LoRA Backend"]
        BitsBytes["bitsandbytes==0.48.2<br/>Quantization"]
        Other["flask, reachy2_sdk"]
    end
    
    subgraph "CLI Commands Available"
        TrainCMD["vlash train<br/>vlash.cli:main"]
        RunCMD["vlash run<br/>vlash.cli:main"]
    end
    
    Start --> CondaEnv
    CondaEnv --> FFmpeg
    FFmpeg --> PipInstall
    
    PipInstall --> LeRobot
    PipInstall --> Transformers
    PipInstall --> PEFT
    PipInstall --> BitsBytes
    PipInstall --> Other
    
    PipInstall --> TrainCMD
    PipInstall --> RunCMD
```

**Sources:** [README.md:42-46](), [pyproject.toml:19-26](), [pyproject.toml:32-33]()

### Quick Installation Commands

```bash
# Create and activate conda environment
conda create -n vlash python=3.10
conda activate vlash

# Install system dependency
conda install ffmpeg=7.1.1 -c conda-forge

# Install VLASH and all Python dependencies
pip install -e .
```

**Sources:** [README.md:42-46]()

## Dependency Architecture

VLASH integrates with multiple external systems. Understanding these dependencies helps troubleshoot installation issues and understand system capabilities.

### Dependency Graph with Code Entities

```mermaid
graph TB
    VLASH["vlash Package<br/>pyproject.toml"]
    
    subgraph "Core External Dependencies"
        LR["lerobot[feetech,smolvla]==0.4.1<br/>Datasets/Models/Robots"]
        TF["transformers<br/>github.com/huggingface/transformers<br/>@fix/lerobot_openpi"]
        PEFT["peft==0.18.0<br/>LoRA Implementation"]
        BNB["bitsandbytes==0.48.2<br/>Model Quantization"]
    end
    
    subgraph "System Dependencies"
        FFMPEG["ffmpeg=7.1.1<br/>Video Encoding/Decoding"]
        CUDA["CUDA Toolkit<br/>GPU Acceleration"]
    end
    
    subgraph "Optional Dependencies"
        Flask["flask>=3.1.2<br/>Web Server"]
        Reachy["reachy2_sdk<br/>Reachy Robot Interface"]
    end
    
    subgraph "VLASH Modules"
        Train["vlash.train<br/>Training Pipeline"]
        Run["vlash.run<br/>Inference Pipeline"]
        Datasets["vlash.datasets<br/>Dataset Compatibility"]
        CLI["vlash.cli<br/>Command Interface"]
    end
    
    VLASH --> LR
    VLASH --> TF
    VLASH --> PEFT
    VLASH --> BNB
    VLASH --> Flask
    VLASH --> Reachy
    
    Train --> LR
    Train --> PEFT
    Train --> TF
    
    Run --> LR
    Run --> TF
    Run --> BNB
    
    Datasets --> LR
    
    CLI --> Train
    CLI --> Run
    
    LR -.-> FFMPEG
    TF -.-> CUDA
    BNB -.-> CUDA
```

**Sources:** [pyproject.toml:19-26](), [pyproject.toml:35-36]()

### Key Dependencies Explained

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| `lerobot` | 0.4.1 | Provides dataset loaders, pretrained models, robot interfaces | Training and inference |
| `transformers` | fix/lerobot_openpi branch | Base model architecture (custom OpenPI support) | Training and inference |
| `peft` | 0.18.0 | LoRA adapter implementation for parameter-efficient fine-tuning | Training only |
| `bitsandbytes` | 0.48.2 | GPU memory optimization and quantization | Inference only |
| `ffmpeg` | 7.1.1 | Video encoding/decoding for camera feeds and dataset playback | Data loading |

**Note:** The `transformers` dependency uses a specific git branch (`fix/lerobot_openpi`) that includes patches required for LeRobot's OpenPI policy architecture. This is automatically installed during `pip install`.

**Sources:** [pyproject.toml:19-23](), [README.md:76]()

## Command-Line Interface Structure

After installation, VLASH provides two primary commands through the `vlash` CLI entry point defined in [pyproject.toml:32-33]().

### CLI Command Mapping

```mermaid
graph LR
    CLI["vlash<br/>Entry Point"]
    Main["vlash.cli:main<br/>CLI Router"]
    
    Train["vlash train<br/>vlash.train module"]
    Run["vlash run<br/>vlash.run module"]
    
    TrainConfig["Training Config<br/>examples/train/*.yaml"]
    InferConfig["Inference Config<br/>examples/inference/*.yaml"]
    
    CLI --> Main
    Main --> Train
    Main --> Run
    
    Train --> TrainConfig
    Run --> InferConfig
```

**Sources:** [pyproject.toml:32-33](), [README.md:53-66]()

### Basic Command Patterns

VLASH uses YAML configuration files to specify all parameters, making experiments reproducible and easy to manage.

**Training Command:**
```bash
vlash train <path/to/training_config.yaml>
```

**Inference Command:**
```bash
vlash run <path/to/inference_config.yaml> [--override_param=value]
```

Example training command from [README.md:54]():
```bash
vlash train examples/train/pi05/async.yaml
```

Example inference command from [README.md:60]():
```bash
vlash run examples/inference/async.yaml
```

**Sources:** [README.md:51-66]()

## Verification

After installation, verify your setup by checking the CLI is accessible:

```bash
# Verify CLI installation
vlash --help

# Check installed version
python -c "import vlash; print('VLASH installed successfully')"
```

If the commands execute without errors, your installation is complete. You can now proceed to training or inference.

## Next Steps

- **[Installation](#2.1):** Detailed installation instructions, including troubleshooting common issues with CUDA, conda, and dependencies
- **[Quick Start: Training](#2.2):** Train your first policy using example configurations for π₀ or π₀.₅ architectures
- **[Quick Start: Inference](#2.3):** Deploy a trained policy on robot hardware with asynchronous inference

For understanding the core concepts before diving into usage, see [Core Concepts](#3).

For complete CLI reference, see [vlash train](#9.1) and [vlash run](#9.2).

**Sources:** [README.md:40-66](), [pyproject.toml:1-36]()

---

