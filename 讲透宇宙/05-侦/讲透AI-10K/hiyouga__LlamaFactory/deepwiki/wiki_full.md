# Page: LlamaFactory Overview

# LlamaFactory Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to LlamaFactory, a unified framework for efficient fine-tuning of 100+ large language models. It covers the system's architecture, core components, and how they interact to support training, evaluation, and inference workflows. This overview is intended to orient new developers and users to the codebase structure before diving into specific subsystems.

LlamaFactory supports a vast array of models, training methods, and advanced algorithms, ranging from standard Supervised Fine-Tuning (SFT) to complex Reinforcement Learning from Human Feedback (RLHF) pipelines.

For detailed information on specific topics, see:
- Installation and usage: Getting Started
- Configuration details: Configuration System
- Data processing: Data Pipeline
- Model operations: Model Loading and Configuration
- Training specifics: Training System
- Deployment: Inference and Deployment
- Web interface: Web UI (LLaMA Board)

**Sources:** [README.md:1-105](), [README_zh.md:1-106]()

---

## What is LlamaFactory?

LlamaFactory is a comprehensive fine-tuning framework designed to simplify and unify the process of training large language models. It provides:

- **Multi-model support**: 100+ model families including LLaMA, Qwen, GLM, Mistral, Gemma, Phi, and DeepSeek [src/llamafactory/extras/constants.py:188-274]().
- **Flexible training methods**: Full-tuning, freeze-tuning, LoRA, and OFT [src/llamafactory/extras/constants.py:76-76]().
- **Multiple training stages**: Pre-training (PT), supervised fine-tuning (SFT), reward modeling (RM), PPO, DPO, KTO, ORPO, and SimPO [src/llamafactory/extras/constants.py:108-115]().
- **Three user interfaces**: Command-line interface (`llamafactory-cli`), Web UI (LLaMA Board), and OpenAI-style API server [README.md:33-33]().
- **Multiple inference backends**: HuggingFace Transformers, vLLM, and SGLang [src/llamafactory/extras/constants.py:138-141]().
- **Advanced features**: Multimodal support (images, videos, audio), quantization (2/4/8-bit), distributed training (DeepSpeed, FSDP), and custom optimizers (GaLore, BAdam, APOLLO, Muon) [README.md:90-98]().

The framework is built on PyTorch and leverages HuggingFace Transformers, making it accessible to researchers and practitioners familiar with these ecosystems.

**Sources:** [README.md:90-98](), [src/llamafactory/extras/constants.py:76-115]()

---

## System Architecture Overview

### High-Level Component Interaction

Title: LlamaFactory Component Interaction
```mermaid
graph TB
    subgraph "Entry Points"
        CLI["llamafactory-cli<br/>(cli.py)"]
        WebUI["LLaMA Board<br/>(web_ui/interface.py)"]
        API["API Server<br/>(api/app.py)"]
    end
    
    subgraph "Core Configuration"
        Parser["HfArgumentParser<br/>(hparams/parser.py)"]
        ModelArgs["ModelArguments"]
        DataArgs["DataArguments"]
        FinetuningArgs["FinetuningArguments"]
        TrainingArgs["TrainingArguments"]
        GeneratingArgs["GeneratingArguments"]
    end
    
    subgraph "Data System"
        DataLoader["get_dataset()<br/>(data/loader.py)"]
        Templates["Template Registry<br/>(data/template.py)"]
        Collator["Data Collators<br/>(data/collator.py)"]
    end
    
    subgraph "Model System"
        ModelLoader["load_model()<br/>(model/loader.py)"]
        AdapterLoader["load_adapter()<br/>(model/adapter.py)"]
        ModelPatcher["patch_model()<br/>(model/patcher.py)"]
    end
    
    subgraph "Training System"
        CustomTrainer["CustomTrainer<br/>(train/sft/trainer.py)"]
        Callbacks["TrainerCallback"]
        Optimizers["create_optimizer()"]
    end
    
    subgraph "Inference System"
        ChatModel["ChatModel<br/>(chat/chat_model.py)"]
        HFEngine["HuggingfaceEngine"]
        VLLMEngine["VllmEngine"]
        SGLEngine["SGLangEngine"]
    end
    
    CLI --> Parser
    WebUI --> Parser
    API --> Parser
    
    Parser --> ModelArgs
    Parser --> DataArgs
    Parser --> FinetuningArgs
    Parser --> TrainingArgs
    Parser --> GeneratingArgs
    
    ModelArgs --> DataLoader
    DataArgs --> DataLoader
    ModelArgs --> ModelLoader
    FinetuningArgs --> AdapterLoader
    
    DataLoader --> Templates
    Templates --> Collator
    
    ModelLoader --> ModelPatcher
    ModelPatcher --> AdapterLoader
    
    ModelArgs --> CustomTrainer
    DataArgs --> CustomTrainer
    TrainingArgs --> CustomTrainer
    FinetuningArgs --> CustomTrainer
    
    CustomTrainer --> Callbacks
    CustomTrainer --> Optimizers
    
    ModelArgs --> ChatModel
    DataArgs --> ChatModel
    FinetuningArgs --> ChatModel
    GeneratingArgs --> ChatModel
    
    ChatModel --> HFEngine
    ChatModel --> VLLMEngine
    ChatModel --> SGLEngine
```

**Architecture Overview**

LlamaFactory follows a modular architecture where all entry points converge on a unified configuration system. The `cli.py` entry point acts as a router, dispatching to either the stable `v0` architecture or the experimental `v1` architecture based on the `USE_V1` environment variable [src/llamafactory/cli.py:16-25]().

The system is organized into major subsystems:
1. **Configuration System**: Central validation and routing hub using `HfArgumentParser`.
2. **Data System**: Handles loading via `get_dataset`, formatting using model-specific `Template` classes [src/llamafactory/data/template.py:41-58](), and batching.
3. **Model System**: Manages model loading, patching, quantization, and adapter application.
4. **Training System**: Provides stage-specific trainers (SFT, DPO, PPO, etc.) with custom loss functions.
5. **Inference System**: Offers multiple backends (`HF`, `VLLM`, `SGLANG`) for deployment scenarios via `ChatModel` [src/llamafactory/chat/chat_model.py:47-75]().

**Sources:** [src/llamafactory/cli.py:16-31](), [src/llamafactory/data/template.py:41-58](), [src/llamafactory/chat/chat_model.py:47-75]()

---

## Parallel Architectures: V0 vs. V1

LlamaFactory currently maintains two parallel architectures. The selection is controlled by the `USE_V1` environment variable.

| Feature | V0 Architecture (Stable) | V1 Architecture (Experimental) |
|---------|-------------------------|-------------------------------|
| **Entry Point** | `src/llamafactory/launcher.py` | `src/llamafactory/v1/launcher.py` |
| **Logic Flow** | Imperative, script-based workflows | Plugin-based, modular Engine architecture |
| **Configuration** | `hparams` dataclasses | Unified `config` system |
| **Distributed** | Accelerate/DeepSpeed/FSDP | Enhanced FSDP2/DeepSpeed support |
| **Primary Goal** | Stability and broad model support | Performance and modularity |

When `USE_V1` is enabled, the `main()` function in `cli.py` imports the `v1.launcher` instead of the standard `launcher` [src/llamafactory/cli.py:16-25]().

**Sources:** [src/llamafactory/cli.py:16-25](), [src/llamafactory/extras/misc.py:19-35]()

---

## Entry Points and Command Structure

### Command-Line Interface

The primary entry point is the `llamafactory-cli` command, which dispatches to different workflows:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `train` | Train models | Launches training stage workflows |
| `chat` | Interactive CLI chat | Uses `ChatModel` for inference [src/llamafactory/chat/chat_model.py:163-170]() |
| `api` | OpenAI-style API server | Launches FastAPI app |
| `webui` | LLaMA Board GUI | Launches Gradio interface |
| `export` | Merge/export models | Merges LoRA adapters and exports |

Title: Command Execution and Argument Flow
```mermaid
graph LR
    User["User"] --> CLI["llamafactory-cli"]
    
    CLI --> Train["train"]
    CLI --> Chat["chat"]
    CLI --> API["api"]
    CLI --> WebUI["webui"]
    CLI --> Export["export"]
    
    Train --> Launcher["launcher.launch()<br/>(launcher.py)"]
    Chat --> ChatModel["ChatModel<br/>(chat/chat_model.py)"]
    
    Launcher --> Parser["HfArgumentParser<br/>(hparams/parser.py)"]
    ChatModel --> Parser
```

**Command Execution Flow**

All commands follow this pattern:
1. Parse command-line arguments or YAML/JSON config files using the `hparams` system.
2. Setup hardware-specific configurations (e.g., `CUDA_VISIBLE_DEVICES` or `ASCEND_RT_VISIBLE_DEVICES`) [examples/README.md:14-14]().
3. Execute the requested workflow via the `launcher` or specialized classes like `ChatModel`.

**Sources:** [src/llamafactory/cli.py:16-31](), [src/llamafactory/chat/chat_model.py:39-75](), [examples/README.md:14-22]()

---

## Configuration System Architecture

### Argument Types

The configuration system is built around five primary argument categories:

1. **`ModelArguments`**: Model selection, quantization method (`BNB`, `GPTQ`, `AWQ`, `AQLM`, `FP8`) [src/llamafactory/extras/constants.py:151-162](), and attention mechanism (`SDPA`, `FA2`, `FA3`) [src/llamafactory/extras/constants.py:130-136]().
2. **`DataArguments`**: Dataset selection and chat templates.
3. **`FinetuningArguments`**: Training stage (PT, SFT, RM, PPO, DPO, KTO) [src/llamafactory/extras/constants.py:108-115]() and adapter parameters.
4. **`TrainingArguments`**: Distributed training settings and optimization.
5. **`GeneratingArguments`**: Inference parameters for chat and evaluation.

**Sources:** [src/llamafactory/extras/constants.py:108-162]()

---

## Major Subsystem Summary

### Data Pipeline and Templates

The data pipeline transforms raw datasets into tokenized batches. Central to this is the `Template` class [src/llamafactory/data/template.py:41-58](), which handles:
- **Role Mapping**: Formatting `USER`, `ASSISTANT`, `SYSTEM`, `FUNCTION`, and `OBSERVATION` roles [src/llamafactory/data/template.py:155-166]().
- **Tool Use**: Formatting function calls and observations via `format_tools` [src/llamafactory/data/template.py:47-47]().
- **Multimodal**: Integrating image, video, and audio placeholders via `mm_plugin` [src/llamafactory/data/template.py:58-58]().
- **Reasoning**: Support for "Thinking" models using `thought_words` [src/llamafactory/data/template.py:51-51]().

### Model and Quantization System

LlamaFactory supports diverse quantization methods and precision modes. It handles model-specific patches for:
- **Attention**: Support for `FlashAttention-2`, `FlashAttention-3`, and `SDPA` [src/llamafactory/extras/constants.py:130-136]().
- **LongLoRA**: Support for `S2-Attention` in LLaMA models [src/llamafactory/model/model_utils/longlora.py:28-28]().
- **Packing**: Sequence packing for efficient training via `get_unpad_data` [src/llamafactory/model/model_utils/packing.py:76-102]().

### Training and Optimization

The framework supports advanced optimizers like `GaLore`, `BAdam`, `APOLLO`, `Adam-mini`, and `Muon` [README.md:93-93](). It calculates performance metrics like Tokens Per Second (TPS) during training [src/llamafactory/extras/misc.py:104-115]().

**Sources:** [src/llamafactory/data/template.py:41-170](), [src/llamafactory/extras/constants.py:24-170](), [src/llamafactory/extras/misc.py:104-115](), [src/llamafactory/model/model_utils/packing.py:76-102]()

---

## Extension Points

LlamaFactory is designed for extensibility:

1. **New Models**: Registered via `register_model_group` in `constants.py` [src/llamafactory/extras/constants.py:172-186]().
2. **Hardware Support**: Currently supports CUDA, NPU (Ascend), MPS (Apple), XPU, and ROCm [src/llamafactory/extras/misc.py:144-173]().
3. **Multimodal Plugins**: Support for new media types via the `mm_plugin` system [src/llamafactory/data/template.py:25-25]().

**Sources:** [src/llamafactory/extras/constants.py:172-186](), [src/llamafactory/extras/misc.py:144-173](), [src/llamafactory/data/template.py:25-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)

</details>



This guide provides a quick introduction to installing LlamaFactory and running your first training job. It covers the essential steps to get from zero to a working fine-tuning setup in minutes. For detailed installation instructions and environment configuration, see [Installation and Environment](#2.1). For comprehensive CLI command documentation, see [CLI Commands and Usage](#2.2).

## Prerequisites Overview

LlamaFactory requires the following minimum system specifications:

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| Python | 3.11 | 3.12+ |
| PyTorch | 2.4.0 | 2.6.0+ [docker/docker-cuda/Dockerfile:2]() |
| Transformers | 4.55.0 | 4.55.0+ |
| CUDA (GPU) | 11.8+ | 12.4+ [docker/docker-cuda/Dockerfile:2]() |
| GPU Memory | 8GB | 24GB+ |

**Operating Systems**: Linux, Windows, macOS (with Apple Silicon support via MPS) [README.md:473-485]().

**Hardware Support**: NVIDIA CUDA GPUs, AMD ROCm GPUs, Ascend NPUs, Apple MPS [README.md:90-98](), [src/llamafactory/extras/constants.py:58-92]().

Sources: [README.md:90-485](), [docker/docker-cuda/Dockerfile:1-3](), [src/llamafactory/extras/constants.py:58-92]()

## Installation Quick Start

### Option 1: Install from PyPI (Recommended)

```bash
pip install llamafactory
```

### Option 2: Install from Source

```bash
git clone --depth 1 https://github.com/hiyouga/LlamaFactory.git
cd LlamaFactory
pip install -e ".[torch,metrics]"
```

### Option 3: Using Docker

LlamaFactory provides specialized Dockerfiles for different hardware backends:
- **CUDA**: `docker/docker-cuda/Dockerfile` [docker/docker-cuda/Dockerfile:1-3]()
- **NPU**: `docker/docker-npu/Dockerfile` [docker/docker-npu/Dockerfile:1-4]()
- **ROCm**: `docker/docker-rocm/Dockerfile` [docker/docker-rocm/Dockerfile:1-4]()

### Verify Installation

After installation, verify that the `llamafactory-cli` or `lmf` command is available:

```bash
llamafactory-cli version
```

Sources: [README.md:486-529](), [docker/docker-cuda/Dockerfile:1-35](), [docker/docker-npu/Dockerfile:1-41](), [docker/docker-rocm/Dockerfile:1-37]()

## System Entry Points

LlamaFactory provides multiple entry points for different use cases. Both `llamafactory-cli` and `lmf` map to the same internal `main` function.

Titled: LlamaFactory Execution Flow
```mermaid
graph TB
    User["User"]
    
    subgraph "Entry Points"
        CLI["llamafactory-cli<br/>(Command Line)"]
        LMF["lmf<br/>(CLI Shortcut)"]
    end
    
    subgraph "Internal Dispatcher [src/llamafactory/cli.py]"
        Main["main()"]
        V0["launcher.launch() [v0]"]
        V1["launcher.launch() [v1]"]
    end
    
    subgraph "Actions [src/llamafactory/extras/constants.py]"
        Train["train<br/>(TRAINING_STAGES)"]
        Chat["chat<br/>(CLI interface)"]
        API["api<br/>(OpenAI-style)"]
        WebUI["webui<br/>(LLaMA Board)"]
        Export["export<br/>(Merge/Quantize)"]
    end
    
    User --> CLI
    User --> LMF
    
    CLI --> Main
    LMF --> Main
    
    Main -->|Default| V0
    Main -->|USE_V1=1| V1
    
    V0 --> Train
    V0 --> Chat
    V0 --> API
    V0 --> WebUI
    V0 --> Export
```

**CLI Entry Point**: The `main()` function in `src/llamafactory/cli.py` acts as a traffic controller between the stable v0 architecture and the experimental v1 architecture based on the `USE_V1` environment variable [src/llamafactory/cli.py:16-24]().

Sources: [src/llamafactory/cli.py:16-24](), [src/llamafactory/extras/constants.py:108-115]()

## Your First Training Job

### Step 1: Prepare Configuration

LlamaFactory uses a hierarchical argument system. For training, it expects specific argument classes defined in the `hparams` module. You can use provided examples in the `examples/` directory as a starting point [examples/README.md:1-22]().

### Step 2: Execute Training

Run the training command using a YAML configuration:

```bash
llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml
```

This command invokes the `train` workflow [examples/README.md:21-22]().

### Step 3: Monitor Training

During training, LlamaFactory logs metrics to `trainer_log.jsonl` [src/llamafactory/extras/constants.py:104]() and standard output. Training artifacts like adapters are saved to the specified `output_dir` using standard naming conventions defined in `CHECKPOINT_NAMES` [src/llamafactory/extras/constants.py:26-33]().

Sources: [examples/README.md:1-22](), [src/llamafactory/extras/constants.py:26-104]()

## Configuration Flow

The following diagram bridges the user's natural language configuration to the code's entity space:

Titled: Configuration and Argument Parsing
```mermaid
flowchart TD
    YAML["YAML Config File"]
    CLI_ARGS["CLI Arguments"]
    
    subgraph "Parsing Logic [src/llamafactory/chat/chat_model.py]"
        GIA["get_infer_args()"]
    end
    
    subgraph "Argument Containers"
        MA["ModelArguments"]
        DA["DataArguments"]
        FA["FinetuningArguments"]
        GA["GeneratingArguments"]
    end
    
    subgraph "Execution [src/llamafactory/chat/chat_model.py]"
        CM["ChatModel.__init__"]
        Engine["BaseEngine Implementation"]
    end
    
    YAML --> GIA
    CLI_ARGS --> GIA
    GIA --> MA
    GIA --> DA
    GIA --> FA
    GIA --> GA
    
    MA --> CM
    DA --> CM
    FA --> CM
    GA --> CM
    
    CM --> Engine
```

**Key Code Entities**:
- `get_infer_args()`: Orchestrates the retrieval of arguments for inference tasks [src/llamafactory/chat/chat_model.py:48]().
- `METHODS`: Defines valid training types like `full`, `freeze`, `lora`, and `oft` [src/llamafactory/extras/constants.py:76]().
- `TRAINING_STAGES`: Maps human-readable stages to internal identifiers like `sft`, `rm`, `ppo`, and `dpo` [src/llamafactory/extras/constants.py:108-115]().

Sources: [src/llamafactory/chat/chat_model.py:48-75](), [src/llamafactory/extras/constants.py:76-115]()

## Common First-Run Issues

| Issue | Symptom | Code Reference |
|-------|---------|----------------|
| Missing Backend | `ImportError: vLLM not install...` | [src/llamafactory/chat/chat_model.py:59-63]() |
| Unknown Engine | `NotImplementedError: Unknown backend...` | [src/llamafactory/chat/chat_model.py:75]() |
| Dataset Info Missing | Fails to find `dataset_info.json` | [src/llamafactory/extras/constants.py:37]() |
| Unsupported Role | `NotImplementedError: Unexpected role...` | [src/llamafactory/data/template.py:166]() |

Sources: [src/llamafactory/chat/chat_model.py:59-75](), [src/llamafactory/extras/constants.py:37](), [src/llamafactory/data/template.py:166]()

## Next Steps

After completing this quick start:

1. **Installation and Environment**: Deep dive into hardware-specific setups (NPU/ROCm) and environment flags like `USE_V1` in [Installation and Environment](#2.1).
2. **CLI Commands**: Learn the full syntax for `train`, `chat`, `export`, and `api` in [CLI Commands and Usage](#2.2).
3. **Data Pipeline**: Understand how to register your own datasets in `dataset_info.json` [src/llamafactory/extras/constants.py:37]().
4. **Model Support**: Check the `SUPPORTED_MODELS` registry to see if your model is supported [src/llamafactory/extras/constants.py:102]().

Sources: [src/llamafactory/extras/constants.py:37-102]()

---

# Page: Installation and Environment

# Installation and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests_cuda.yml](.github/workflows/tests_cuda.yml)
- [.github/workflows/tests_npu.yml](.github/workflows/tests_npu.yml)
- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)
- [requirements/npu.txt](requirements/npu.txt)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)

</details>



This document provides detailed instructions for installing LlamaFactory and configuring the runtime environment. It covers system requirements, installation methods, dependency management, hardware support, and environment configuration including the `USE_V1` experimental flag.

---

## Overview and System Requirements

### Supported Platforms

LlamaFactory supports multiple platforms and Python versions. The testing matrix validates compatibility across:

| Component | Supported Versions |
|-----------|-------------------|
| Python | 3.11, 3.12, 3.13 |
| Operating Systems | Ubuntu (Linux), Windows, macOS |
| Transformers | 4.55.0 - 5.6.0 |
| Accelerate | 1.3.0 - 1.15.0 |

**Testing Matrix**

```mermaid
graph TB
    subgraph "CI Testing Matrix"
        Python["Python Versions<br/>3.11, 3.12, 3.13"]
        OS["Operating Systems<br/>ubuntu-latest<br/>windows-latest<br/>macos-latest"]
        Transformers["Transformers Versions<br/>4.55.0 - 5.6.0"]
    end
    
    subgraph "Hardware Acceleration"
        CUDA["CUDA<br/>GPU Support"]
        NPU["NPU<br/>Ascend Support"]
        ROCm["ROCm<br/>AMD GPU Support"]
        MPS["MPS<br/>Apple Silicon Support"]
        XPU["XPU<br/>Intel Support"]
        CPU["CPU<br/>Fallback"]
    end
    
    Python --> OS
    OS --> Transformers
    Transformers --> CUDA
    Transformers --> NPU
    Transformers --> ROCm
    Transformers --> MPS
    Transformers --> XPU
    Transformers --> CPU
```

Sources: [src/llamafactory/extras/misc.py:97-102](), [src/llamafactory/extras/misc.py:146-156](), [.github/workflows/tests_npu.yml:27-32]()

---

## Installation Methods

### Method 1: Install from Source (Recommended for Dev)

For development or to use the latest features:

```bash
git clone https://github.com/hiyouga/LlamaFactory.git
cd LlamaFactory
pip install -e ".[dev]"
```

The `-e` flag installs in editable mode, allowing you to modify the source code without reinstalling.

### Method 2: Install with UV (Faster Alternative)

LlamaFactory utilizes [uv](https://github.com/astral-sh/uv) in its CI/CD pipelines for faster dependency resolution:

```bash
# Install uv first
pip install uv

# Create virtual environment and install
uv venv
uv pip install -e .
uv pip install -r requirements/dev.txt
```

Sources: [.github/workflows/tests_npu.yml:58-70](), [src/llamafactory/extras/misc.py:82-92]()

### Method 3: Docker Installation

LlamaFactory provides specialized Dockerfiles for different hardware backends, ensuring optimized environments for CUDA, NPU (Ascend), and ROCm.

**Docker Architecture Mapping**

```mermaid
graph TD
    subgraph "Docker Entity Space"
        CUDA_DF["docker/docker-cuda/Dockerfile"]
        NPU_DF["docker/docker-npu/Dockerfile"]
        ROCM_DF["docker/docker-rocm/Dockerfile"]
    end

    subgraph "Runtime Environment"
        CUDA_ENV["Base: hiyouga/pytorch:th2.6.0-cu124..."]
        NPU_ENV["Base: quay.io/ascend/cann:9.0.0..."]
        ROCM_ENV["Base: rocm/pytorch:rocm7.2..."]
    end

    CUDA_DF --> CUDA_ENV
    NPU_DF --> NPU_ENV
    ROCM_DF --> ROCM_ENV

    subgraph "Build Arguments"
        INSTALL_FA["INSTALL_FLASHATTN"]
        PIP_IDX["PIP_INDEX"]
        PYTORCH_IDX["PYTORCH_INDEX"]
    end

    INSTALL_FA --> CUDA_DF
    PIP_IDX --> NPU_DF
    PYTORCH_IDX --> NPU_DF
```

**Common Docker Commands:**
```bash
# CUDA
docker build -f docker/docker-cuda/Dockerfile -t llamafactory:cuda .
# NPU (Ascend A2/A3)
docker build -f docker/docker-npu/Dockerfile -t llamafactory:npu .
```

Sources: [docker/docker-cuda/Dockerfile:2-43](), [docker/docker-npu/Dockerfile:3-42](), [docker/docker-rocm/Dockerfile:3-44](), [.github/workflows/docker.yml:82-117]()

---

## Core Dependencies

### Required Packages and Version Enforcement

The system performs runtime version checks via `check_dependencies()` to ensure compatibility.

| Package | Version Range | Check Function |
|---------|---------------|----------------|
| `transformers` | `>=4.55.0, <=5.6.0` | `check_version` |
| `datasets` | `>=2.16.0, <=4.0.0` | `check_version` |
| `accelerate` | `>=1.3.0, <=1.15.0` | `check_version` |
| `peft` | `>=0.18.0, <=0.20.0` | `check_version` |
| `trl` | `>=0.18.0, <=0.24.0` | `check_version` |

Sources: [src/llamafactory/extras/misc.py:95-102]()

### Optional Features

Install additional features using requirements files:

| Requirement File | Purpose |
|------------------|---------|
| `requirements/metrics.txt` | Evaluation metrics (BLEU, ROUGE, etc.) |
| `requirements/deepspeed.txt` | Distributed training support |
| `requirements/npu.txt` | Ascend NPU specific drivers and torch-npu |
| `requirements/liger-kernel.txt` | Liger kernel for memory-efficient training |

Sources: [docker/docker-cuda/Dockerfile:36](), [docker/docker-npu/Dockerfile:38-42](), [docker/docker-rocm/Dockerfile:37]()

---

## Environment Variables and Configuration

LlamaFactory uses environment variables to toggle architectures and hardware-specific behaviors.

### Core Environment Variables

| Variable | Purpose |
|----------|---------|
| `USE_V1` | Toggle experimental v1 architecture (0=v0, 1=v1) |
| `DISABLE_VERSION_CHECK` | Skip mandatory package version validation [[src/llamafactory/extras/misc.py:78]]() |
| `USE_MODELSCOPE_HUB` | Use ModelScope instead of HuggingFace [[src/llamafactory/__init__.py:24]]() |
| `USE_OPENMIND_HUB` | Use OpenMind instead of HuggingFace [[src/llamafactory/__init__.py:25]]() |
| `FLASH_ATTENTION_FORCE_BUILD` | Force local build of FlashAttention kernels [[docker/docker-cuda/Dockerfile:12]]() |
| `RECORD_VRAM` | Enable VRAM usage recording [[src/llamafactory/__init__.py:21]]() |
| `FORCE_TORCHRUN` | Force using torchrun for execution [[src/llamafactory/__init__.py:22]]() |

---

## Hardware Support and Verification

### Environment Detection Implementation

The `print_env()` function in `src/llamafactory/extras/env.py` is the primary utility for verifying the environment. It detects hardware backends and reports versions of all critical dependencies.

**Environment Detection Logic**

```mermaid
flowchart TD
    Start["print_env()"] --> BaseInfo["Collect OS, Python, Version Info"]
    BaseInfo --> CheckCUDA{"is_torch_cuda_available()"}
    CheckCUDA -- "Yes" --> CUDAInfo["Add GPU Name, Count, Memory"]
    CheckCUDA -- "No" --> CheckNPU{"is_torch_npu_available()"}
    CheckNPU -- "Yes" --> NPUInfo["Add NPU Type, CANN Version"]
    
    CUDAInfo --> OptPkg["Try Import: trl, deepspeed, bitsandbytes, vllm"]
    NPUInfo --> OptPkg
    
    OptPkg --> GitInfo["Check Git Commit Hash"]
    GitInfo --> DataDir["Detect 'data' Directory"]
    DataDir --> Output["Print OrderedDict"]
```

**Implementation Details:**
- **Version Tracking**: Defined in `VERSION = "0.9.6.dev0"` [[src/llamafactory/extras/env.py:22]]().
- **NPU Support**: Specifically detects CANN version via `torch.version.cann` [[src/llamafactory/extras/env.py:58]]().
- **Memory Monitoring**: `get_current_memory()` retrieves VRAM usage for CUDA, NPU, XPU, and MPS devices [[src/llamafactory/extras/misc.py:208-215]]().

Sources: [src/llamafactory/extras/env.py:25-102](), [src/llamafactory/extras/misc.py:144-198]()

### Verification Command

Run the following to output your current environment status:
```bash
llamafactory-cli env
```
This executes the `print_env()` function which provides a summary of:
- Platform and Python version [[src/llamafactory/extras/env.py:39-40]]()
- PyTorch and Transformers versions [[src/llamafactory/extras/env.py:41-42]]()
- Hardware acceleration status (CUDA/NPU) and device names [[src/llamafactory/extras/env.py:49-59]]()
- Git commit hash for reproducibility [[src/llamafactory/extras/env.py:91-92]]()

Sources: [src/llamafactory/extras/env.py:25-102]()

---

# Page: CLI Commands and Usage

# CLI Commands and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [examples/v1/train_lora/train_lora_dpo.yaml](examples/v1/train_lora/train_lora_dpo.yaml)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)
- [src/llamafactory/v1/launcher.py](src/llamafactory/v1/launcher.py)
- [src/llamafactory/v1/trainers/dpo_trainer.py](src/llamafactory/v1/trainers/dpo_trainer.py)
- [tests_v1/trainers/test_dpo_loss_precision.py](tests_v1/trainers/test_dpo_loss_precision.py)
- [tests_v1/trainers/test_fsdp2_dpo_trainer.py](tests_v1/trainers/test_fsdp2_dpo_trainer.py)

</details>



This document provides a comprehensive reference for the `llamafactory-cli` command-line interface, which serves as the primary entry point for all LlamaFactory operations including training, inference, model export, and launching services.

---

## Overview

The `llamafactory-cli` command (aliased as `lmf`) provides a unified interface to all LlamaFactory functionality. It routes user commands to appropriate subsystems based on the first positional argument and processes configuration from YAML/JSON files or command-line arguments.

**Entry Point Architecture**

```mermaid
graph TD
    User["User Terminal"] --> CLI["llamafactory-cli<br/>(src/llamafactory/cli.py)"]
    CLI --> Main["main()<br/>(src/llamafactory/cli.py:16)"]
    Main --> V1Check{"is_env_enabled('USE_V1')<br/>(src/llamafactory/cli.py:19)"}
    
    V1Check -->|Yes| V1Launcher["v1.launcher.launch()<br/>(src/llamafactory/v1/launcher.py:34)"]
    V1Check -->|No| Launcher["launcher.launch()<br/>(src/llamafactory/launcher.py:38)"]
    
    Launcher --> TrainLogic{"command == 'train'?"}
    TrainLogic -->|Yes| DistCheck{"FORCE_TORCHRUN or<br/>Device Count > 1?"}
    
    DistCheck -->|Yes| TorchRun["subprocess.run('torchrun')<br/>(src/llamafactory/launcher.py:93)"]
    DistCheck -->|No| RunExp["run_exp()<br/>(src/llamafactory/train/tuner.py)"]
    
    Launcher --> API["run_api()<br/>(src/llamafactory/api/app.py)"]
    Launcher --> Chat["run_chat()<br/>(src/llamafactory/chat/chat_model.py)"]
    Launcher --> WebUI["run_web_ui()<br/>(src/llamafactory/webui/interface.py)"]
    Launcher --> Export["export_model()<br/>(src/llamafactory/train/tuner.py)"]
```

**Sources:** [src/llamafactory/cli.py:16-24](), [src/llamafactory/launcher.py:38-180](), [src/llamafactory/v1/launcher.py:34-46]()

---

## Command Reference Table

| Command | Purpose | Code Entry Point | File Path |
|---------|---------|------------------|-----------|
| `train` | Train or fine-tune models | `run_exp()` | [src/llamafactory/train/tuner.py]() |
| `chat` | Interactive CLI chat interface | `run_chat()` | [src/llamafactory/chat/chat_model.py]() |
| `webchat` | Launch Gradio chat interface | `run_web_demo()` | [src/llamafactory/webui/interface.py]() |
| `api` | Start OpenAI-compatible API server | `run_api()` | [src/llamafactory/api/app.py]() |
| `export` | Merge adapters or quantize models | `export_model()` | [src/llamafactory/train/tuner.py]() |
| `webui` | Launch LLaMA Board training GUI | `run_web_ui()` | [src/llamafactory/webui/interface.py]() |
| `version` | Display version information | `WELCOME` message | [src/llamafactory/launcher.py:172]() |
| `env` | Print environment diagnostics | `print_env()` | [src/llamafactory/extras/env.py]() |

**Sources:** [src/llamafactory/launcher.py:21-35](), [src/llamafactory/launcher.py:136-177]()

---

## Command Details

### train

Executes model training (pre-training, fine-tuning, reward modeling, PPO, DPO, etc.). It supports automatic distributed initialization via `torchrun` if multiple devices are detected or `FORCE_TORCHRUN=1` is set.

**Basic Syntax:**
```bash
llamafactory-cli train <config_file.yaml> [overrides...]
```

**Distributed Training Logic:**
If the system detects more than one device (and Ray/KTransformers are not used), it wraps the execution in a `subprocess.run` call to `torchrun`.

```mermaid
flowchart TD
    Start["llamafactory-cli train"] --> EnvCheck{"FORCE_TORCHRUN=1 or<br/>devices > 1?"}
    EnvCheck -->|No| Direct["run_exp()<br/>(src/llamafactory/train/tuner.py)"]
    EnvCheck -->|Yes| Elastic{"RDZV_ID set?"}
    
    Elastic -->|Yes| TorchRunElastic["torchrun --nnodes {rdzv_nnodes}<br/>--rdzv-id {rdzv_id}<br/>--rdzv-backend c10d"]
    Elastic -->|No| TorchRunStd["torchrun --nnodes {nnodes}<br/>--node_rank {node_rank}<br/>--nproc_per_node {nproc_per_node}"]
    
    TorchRunElastic --> Subprocess["subprocess.run()<br/>(src/llamafactory/launcher.py:93)"]
    TorchRunStd --> Subprocess
```

**Examples:**
- **LoRA SFT:** `llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml` [examples/README.md:49]()
- **Multi-Node:** `FORCE_TORCHRUN=1 NNODES=2 NODE_RANK=0 MASTER_ADDR=192.168.0.1 MASTER_PORT=29500 llamafactory-cli train examples/train_lora/qwen3_lora_sft.yaml` [examples/README.md:93]()
- **DeepSpeed ZeRO-3:** `FORCE_TORCHRUN=1 llamafactory-cli train examples/train_lora/qwen3_lora_sft_ds3.yaml` [examples/README.md:100]()

**Sources:** [src/llamafactory/launcher.py:60-134](), [examples/README.md:21-106]()

---

### api

Starts an OpenAI-style API server. This can be launched via the CLI or by running `src/api.py` directly.

**Implementation Flow:**
1. Loads configuration.
2. Initializes a `ChatModel`.
3. Creates a FastAPI app via `create_app(chat_model)`.
4. Runs the server using `uvicorn`.

**Example:**
```bash
llamafactory-cli api examples/inference/qwen3_lora_sft.yaml
```

**Sources:** [src/llamafactory/launcher.py:136-139](), [src/llamafactory/chat/chat_model.py:39-80]()

---

### chat & webchat

- **chat:** Launches a terminal-based interactive session using `run_chat()`. [src/llamafactory/launcher.py:141-144]()
- **webchat:** Launches a Gradio-based web interface for inference using `run_web_demo()`. [src/llamafactory/launcher.py:159-162]()

**CLI Chat Interaction Logic:**
The `run_chat` function manages a conversation loop, maintaining state in a `messages` list and utilizing `ChatModel` for inference.

```mermaid
sequenceDiagram
    participant U as User
    participant C as run_chat()
    participant M as ChatModel
    participant E as BaseEngine (HF/vLLM)

    U->>C: Input query
    C->>M: chat(messages, system, ...)
    M->>E: achat(...)
    E-->>M: list[Response]
    M-->>C: list[Response]
    C->>U: Print response_text
```

**Example:**
```bash
llamafactory-cli chat examples/inference/qwen3_lora_sft.yaml
```

**Sources:** [src/llamafactory/chat/chat_model.py:81-182](), [examples/README.md:204-210]()

---

### export

Used for merging LoRA adapters into the base model or performing post-training quantization (e.g., AutoGPTQ).

**Example:**
```bash
llamafactory-cli export examples/merge_lora/qwen3_lora_sft.yaml
```

**Sources:** [src/llamafactory/launcher.py:149-152](), [examples/README.md:177]()

---

### webui

Launches the LLaMA Board GUI. This is the primary interface for users who prefer a graphical way to manage datasets and training jobs.

**Basic Syntax:**
```bash
llamafactory-cli webui
```

**Sources:** [src/llamafactory/launcher.py:164-167]()

---

## Shorthand and Versioning

### The `lmf` Alias
The project provides `lmf` as a shortcut for `llamafactory-cli`. [src/llamafactory/launcher.py:33]()

### V1 Architecture (Experimental)
If the environment variable `USE_V1` is set to `1`, the CLI redirects the entry point to the v1 launcher in `src/llamafactory/v1/launcher.py`. The v1 launcher supports commands like `sft`, `dpo`, `rm`, and `train`.

**V1 Routing Logic:**
```python
if is_env_enabled("USE_V1"):
    from .v1 import launcher
else:
    from . import launcher

launcher.launch()
```

**V1 Trainer Dispatch:**
- `sft` or `train`: calls `run_sft()` [src/llamafactory/v1/launcher.py:145]()
- `dpo`: calls `run_dpo()` [src/llamafactory/v1/launcher.py:149]()
- `rm`: calls `run_rm()` [src/llamafactory/v1/launcher.py:153]()

**Sources:** [src/llamafactory/cli.py:19-24](), [src/llamafactory/v1/launcher.py:142-156]()

---

## Device Selection

LlamaFactory automatically detects computing devices. Users can restrict visibility using environment variables:

- **NVIDIA GPU:** `CUDA_VISIBLE_DEVICES=0,1`
- **Ascend NPU:** `ASCEND_RT_VISIBLE_DEVICES=0,1`

**Sources:** [examples/README.md:14-16]()

---

## Summary of Launcher Logic

| Feature | Implementation Detail | Source |
|---------|-----------------------|--------|
| **Distributed** | Uses `torchrun` via `subprocess.run` | [src/llamafactory/launcher.py:93]() |
| **Elasticity** | Supports `RDZV_ID`, `MIN_NNODES`, `MAX_NNODES` | [src/llamafactory/launcher.py:85-91]() |
| **Optimization** | Sets `PYTORCH_CUDA_ALLOC_CONF` if `OPTIM_TORCH` is enabled | [src/llamafactory/launcher.py:80-83]() |
| **Port Hunting** | `find_available_port()` used if `MASTER_PORT` not set | [src/llamafactory/launcher.py:68]() |

**Sources:** [src/llamafactory/launcher.py:60-134]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



## Purpose and Scope

The Configuration System is the central nervous system of LlamaFactory, responsible for parsing, validating, and routing all user-specified parameters to the appropriate subsystems. This document covers the argument parsing pipeline, the primary argument types, validation logic, and configuration flow.

For details on specific argument categories and their parameters, see [Argument Types and Validation](#3.1). For practical examples of creating configuration files, see [Configuration Files (YAML/JSON)](#3.2).

---

## System Overview

The configuration system processes user inputs from three entry points (CLI, Web UI, API) and transforms them into typed, validated argument objects that control all aspects of training and inference.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Input_Sources"
        CLI["llamafactory-cli<br/>Command Line Args"]
        YAML["YAML/JSON Files<br/>sys.argv[1]"]
        WebUI["Web UI<br/>Gradio Components"]
        Direct["Direct Dict/List<br/>Python API"]
    end
    
    subgraph "Entry_Functions"
        ReadArgs["read_args()<br/>parser.py:85-99"]
        GetTrain["get_train_args()<br/>parser.py:343-570"]
        GetInfer["get_infer_args()<br/>parser.py:573-620"]
    end
    
    subgraph "Core_Parser"
        HfParser["HfArgumentParser<br/>(transformers)"]
        ParseDict["parse_dict()<br/>for dict inputs"]
        ParseArgs["parse_args_into_dataclasses()<br/>for list inputs"]
    end
    
    subgraph "Argument_Classes"
        ModelArgs["ModelArguments<br/>model_args.py:510"]
        DataArgs["DataArguments<br/>data_args.py"]
        TrainArgs["TrainingArguments<br/>training_args.py:143"]
        FineArgs["FinetuningArguments<br/>finetuning_args.py"]
        GenArgs["GeneratingArguments<br/>generating_args.py"]
    end
    
    subgraph "Validation_Logic"
        VerifyModel["_verify_model_args()<br/>parser.py:180-213"]
        Trackio["_verify_trackio_args()<br/>parser.py:119-164"]
        Constraints["Stage Constraint Validation<br/>parser.py:355-454"]
    end
    
    CLI --> ReadArgs
    YAML --> ReadArgs
    WebUI --> Direct
    Direct --> GetTrain
    ReadArgs --> GetTrain
    ReadArgs --> GetInfer
    
    GetTrain --> HfParser
    GetInfer --> HfParser
    
    HfParser --> ParseDict
    HfParser --> ParseArgs
    
    ParseDict --> ModelArgs
    ParseDict --> DataArgs
    ParseDict --> TrainArgs
    ParseDict --> FineArgs
    ParseDict --> GenArgs
    
    ModelArgs --> VerifyModel
    TrainArgs --> Trackio
    VerifyModel --> Constraints
```

**Sources:** [src/llamafactory/hparams/parser.py:85-164](), [src/llamafactory/hparams/parser.py:343-570]()

---

## Argument Types

LlamaFactory organizes configuration into five primary typed argument classes. These classes use Python's `@dataclass` decorator and often inherit from specialized mixins or HuggingFace base classes.

### Argument Class Hierarchy

```mermaid
graph TB
    subgraph "Compositional_Arguments"
        ModelArgs["ModelArguments<br/>model_args.py:510"]
        BaseModel["BaseModelArguments<br/>model_args.py:35"]
        Quant["QuantizationArguments<br/>model_args.py:228"]
        Proc["ProcessorArguments<br/>model_args.py:317"]
        Export["ExportArguments<br/>model_args.py:431"]
        
        ModelArgs --> BaseModel
        ModelArgs --> Quant
        ModelArgs --> Proc
        ModelArgs --> Export
    end
    
    subgraph "Training_Arguments_Inheritance"
        TrainingArgs["TrainingArguments<br/>training_args.py:143"]
        BaseTrain["BaseTrainingArguments<br/>(Seq2SeqTrainingArguments)"]
        RayArgs["RayArguments<br/>training_args.py:40"]
        Fp8Args["Fp8Arguments<br/>training_args.py:120"]
        ProfilerArgs["ProfilerArguments<br/>training_args.py:68"]
        
        TrainingArgs --> BaseTrain
        TrainingArgs --> RayArgs
        TrainingArgs --> Fp8Args
        TrainingArgs --> ProfilerArgs
    end

    subgraph "Parsing_Groups"
        TRAIN_ARGS["_TRAIN_ARGS<br/>parser.py:50"]
        TRAIN_ARGS --> ModelArgs
        TRAIN_ARGS --> DataArgs["DataArguments"]
        TRAIN_ARGS --> TrainingArgs
        TRAIN_ARGS --> FineArgs["FinetuningArguments"]
        TRAIN_ARGS --> GenArgs["GeneratingArguments"]
    end
```

**Sources:** [src/llamafactory/hparams/parser.py:50-55](), [src/llamafactory/hparams/model_args.py:35-546](), [src/llamafactory/hparams/training_args.py:40-143]()

### Key Argument Responsibilities

| Argument Type | Primary Responsibility | Example Parameters |
|--------------|----------------------|-------------------|
| `ModelArguments` | Model selection, loading, quantization, and engine config | `model_name_or_path`, `adapter_name_or_path`, `quantization_bit` |
| `DataArguments` | Dataset selection, templates, and preprocessing | `dataset`, `template`, `cutoff_len`, `packing` |
| `TrainingArguments` | Optimization, distributed training, and Ray config | `learning_rate`, `deepspeed`, `ray_num_workers`, `fp8` |
| `FinetuningArguments` | Tuning method (LoRA/Full) and training stage | `finetuning_type`, `stage`, `lora_target`, `pissa_init` |
| `GeneratingArguments` | Inference and evaluation generation strategy | `temperature`, `top_p`, `max_new_tokens` |

**Sources:** [src/llamafactory/hparams/parser.py:50-55](), [src/llamafactory/hparams/finetuning_args.py:19-202]()

---

## Configuration Files and Overrides

LlamaFactory supports YAML and JSON configuration files. The system uses `OmegaConf` to handle loading and merging.

### File Loading Logic
The `read_args` function determines how to process inputs based on file extensions [src/llamafactory/hparams/parser.py:85-99]():
1. **YAML/YML**: Loaded via `OmegaConf.load()`.
2. **JSON**: Loaded via `json.load()` and wrapped in `OmegaConf`.
3. **CLI Overrides**: Arguments provided after the config file (e.g., `llamafactory-cli train config.yaml learning_rate=1e-5`) are merged into the configuration using `OmegaConf.merge()`.

### Example YAML Configuration
```yaml
model_name_or_path: meta-llama/Llama-3-8B-Instruct
stage: sft
do_train: true
finetuning_type: lora
lora_target: all
dataset: identity,alpaca_en_demo
template: llama3
cutoff_len: 1024
output_dir: saves/Llama-3-8B/lora/sft
per_device_train_batch_size: 2
learning_rate: 1.0e-4
num_train_epochs: 3.0
fp16: true
```

For more examples, see [Configuration Files (YAML/JSON)](#3.2).

---

## Validation and Post-Processing

Validation is performed to ensure hardware compatibility and logical consistency between arguments.

### Validation Phases
1. **Model & Finetuning Check**: Verifies that adapters are only used with LoRA and that quantization is applied correctly [src/llamafactory/hparams/parser.py:185-196]().
2. **Trackio/Reporting Check**: Ensures required fields like `--project` are present when using specific experiment trackers [src/llamafactory/hparams/parser.py:119-164]().
3. **Stage Constraints**: Enforces stage-specific rules (e.g., `predict_with_generate` is primarily for SFT/PPO) [src/llamafactory/hparams/parser.py:355-366]().
4. **Distributed Training**: Validates optimizer compatibility (like GaLore or BAdam) with distributed modes [src/llamafactory/hparams/parser.py:424-438]().

### Automatic Post-Processing
The parser automatically derives several values to simplify user configuration [src/llamafactory/hparams/parser.py:551-559]():
- **Compute DType**: Sets `compute_dtype` to `torch.bfloat16` if `bf16` is enabled, otherwise `torch.float16` if `fp16` is enabled.
- **Model Max Length**: Automatically syncs `model_max_length` with the provided `cutoff_len`.
- **Device Mapping**: Configures the default `device_map` based on the current available hardware (CUDA, NPU, etc.).

**Sources:** [src/llamafactory/hparams/parser.py:180-454](), [src/llamafactory/hparams/parser.py:551-559]()

---

## Advanced Features

### Ray Integration
LlamaFactory supports distributed training via Ray. `RayArguments` manages worker counts and initialization parameters [src/llamafactory/hparams/training_args.py:40-66](). When `use_ray` is detected, the system shifts to a Ray-specific training function [src/llamafactory/train/tuner.py:151-154]().

### Megatron-Core Adapter (MCA)
For users requiring Megatron-core optimizations, setting the `USE_MCA` environment variable switches the configuration system to use `McaTrainingArguments` [src/llamafactory/hparams/training_args.py:26-36](). This also updates the `_TRAIN_MCA_ARGS` group in the parser [src/llamafactory/hparams/parser.py:63-79]().

**Sources:** [src/llamafactory/hparams/training_args.py:26-66](), [src/llamafactory/hparams/parser.py:63-79](), [src/llamafactory/train/tuner.py:146-157]()

---

# Page: Argument Types and Validation

# Argument Types and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [tests/e2e/test_sglang.py](tests/e2e/test_sglang.py)

</details>



## Purpose and Scope

This document describes the core argument types used throughout LlamaFactory (v0 hparams system) and the multi-stage validation pipeline that ensures configuration consistency. The system utilizes five primary dataclasses—`ModelArguments`, `DataArguments`, `FinetuningArguments`, `TrainingArguments`, and `GeneratingArguments`—to manage the complex configuration space required for fine-tuning 100+ large language models.

For information about configuration files (YAML/JSON), see [Configuration Files (3.2)](). For details on the data pipeline, see [Data Pipeline (4)]().

## Overview of Argument Types

LlamaFactory uses a typed argument system built upon HuggingFace's `HfArgumentParser`. All configuration parameters are organized into dataclasses that encapsulate related parameters and include field-level validation logic.

### Argument Type Structure

```mermaid
graph TB
    subgraph "Core_Dataclasses"
        MA["ModelArguments<br/>(model_name_or_path, quantization_bit, etc.)"]
        DA["DataArguments<br/>(dataset, template, cutoff_len, etc.)"]
        FA["FinetuningArguments<br/>(stage, finetuning_type, lora_rank, etc.)"]
        TA["TrainingArguments<br/>(learning_rate, deepspeed, report_to, etc.)"]
        GA["GeneratingArguments<br/>(temperature, top_p, max_new_tokens, etc.)"]
    end
    
    subgraph "Execution_Contexts"
        Train["Training Flow<br/>MA + DA + TA + FA + GA"]
        Infer["Inference Flow<br/>MA + DA + FA + GA"]
        Eval["Evaluation Flow<br/>MA + DA + EvaluationArguments + FA"]
    end
    
    MA --> Train
    DA --> Train
    TA --> Train
    FA --> Train
    GA --> Train
    
    MA --> Infer
    DA --> Infer
    FA --> Infer
    GA --> Infer
    
    MA --> Eval
    DA --> Eval
    FA --> Eval
```

**Sources:** [src/llamafactory/hparams/parser.py:50-55]()

### Context-Specific Argument Sets

The parser provides helper functions to retrieve the specific combination of arguments needed for different workflows:

| Workflow | Argument Classes Involved | Primary Parser Function |
| :--- | :--- | :--- |
| **Training** | `ModelArguments`, `DataArguments`, `TrainingArguments`, `FinetuningArguments`, `GeneratingArguments` | `get_train_args()` |
| **Inference** | `ModelArguments`, `DataArguments`, `FinetuningArguments`, `GeneratingArguments` | `get_infer_args()` |
| **Evaluation** | `ModelArguments`, `DataArguments`, `EvaluationArguments`, `FinetuningArguments` | `get_eval_args()` |

**Sources:** [src/llamafactory/hparams/parser.py:244-527]()

## ModelArguments

`ModelArguments` contains parameters for model identification, loading strategies, and architectural patches.

**Key Fields:**
- `model_name_or_path`: Identifier from HuggingFace/ModelScope or local path. [src/llamafactory/hparams/model_args.py:38-43]()
- `adapter_name_or_path`: Paths to existing adapters (LoRA/OFT) to load. [src/llamafactory/hparams/model_args.py:44-52]()
- `quantization_bit`: Precision for quantization (4/8-bit). [src/llamafactory/hparams/model_args.py:192-197]()
- `infer_backend`: Engine used for inference (`huggingface`, `vllm`, `sglang`). [src/llamafactory/hparams/model_args.py:165-168]()
- `flash_attn`: Implementation choice for FlashAttention. [src/llamafactory/hparams/model_args.py:117-120]()
- `use_unsloth`: Whether to use Unsloth's LoRA optimizations. [src/llamafactory/hparams/model_args.py:129-132]()
- `enable_liger_kernel`: Whether to enable Liger kernels for faster training. [src/llamafactory/hparams/model_args.py:137-140]()

**Sources:** [src/llamafactory/hparams/model_args.py:34-242]()

## DataArguments

`DataArguments` manages dataset selection, preprocessing, and chat template configuration.

**Key Fields:**
- `dataset`: List of datasets defined in `dataset_info.json`. [src/llamafactory/hparams/data_args.py:31-36]()
- `template`: Chat template name (e.g., `llama3`, `alpaca`). [src/llamafactory/hparams/data_args.py:55-58]()
- `cutoff_len`: Max sequence length. [src/llamafactory/hparams/data_args.py:65-68]()
- `packing`: Whether to enable sequence packing. [src/llamafactory/hparams/data_args.py:85-88]()
- `train_on_prompt`: Whether to compute loss on the prompt tokens. [src/llamafactory/hparams/data_args.py:110-113]()

**Sources:** [src/llamafactory/hparams/data_args.py:27-140]()

## FinetuningArguments

`FinetuningArguments` defines the training stage and fine-tuning method details.

**Key Fields:**
- `stage`: Training stage (`sft`, `pt`, `rm`, `ppo`, `dpo`, `kto`, `orpo`). [src/llamafactory/hparams/finetuning_args.py:236-245]()
- `finetuning_type`: Method (`full`, `freeze`, `lora`, `oft`). [src/llamafactory/hparams/finetuning_args.py:246-249]()
- `lora_rank` / `lora_alpha`: Hyperparameters for LoRA layers. [src/llamafactory/hparams/finetuning_args.py:69-80]()
- `use_galore` / `use_badam`: Selection of advanced optimizers. [src/llamafactory/hparams/finetuning_args.py:270-281]()

**Sources:** [src/llamafactory/hparams/finetuning_args.py:19-354]()

## Validation Pipeline

LlamaFactory implements a multi-stage validation logic to catch incompatible configurations before model loading.

### Stage 1: Parsing and Type Checking
The system first reads arguments from CLI, YAML, or JSON using `read_args()`. It then utilizes `HfArgumentParser` to parse these into dataclasses, enforcing basic type constraints.

**Sources:** [src/llamafactory/hparams/parser.py:69-100]()

### Stage 2: Model and Finetuning Consistency
The `_verify_model_args()` function ensures that model loading parameters are compatible with the selected fine-tuning method.

```mermaid
graph TD
    Start["_verify_model_args()"] --> CheckAdapter{"adapter_name_or_path exists?"}
    CheckAdapter -- Yes --> CheckLora{"finetuning_type == 'lora'?"}
    CheckLora -- No --> Error1["ValueError: Adapter only valid for LoRA"]
    
    CheckAdapter -- No --> CheckQuant{"quantization_bit exists?"}
    CheckLora -- Yes --> CheckQuant
    
    CheckQuant -- Yes --> CheckQuantMethod{"finetuning_type in ['lora', 'oft']?"}
    CheckQuantMethod -- No --> Error2["ValueError: Quantization only with LoRA/OFT"]
    
    CheckQuantMethod -- Yes --> CheckPissa{"pissa_init enabled?"}
    CheckPissa -- Yes --> Error3["ValueError: Use pissa_init.py for quantized models"]
    
    CheckPissa -- No --> Success["Validation Passed"]
```

**Sources:** [src/llamafactory/hparams/parser.py:180-200]()

### Stage 3: Training Stage Validation
The `get_train_args()` function performs exhaustive checks on the training workflow, including distributed training constraints and stage-specific requirements.

**Key Validation Rules:**
- **PPO Requirements:** PPO only supports `wandb` or `tensorboard` loggers and requires training mode. [src/llamafactory/hparams/parser.py:272-286]()
- **Optimizer Constraints:** GaLore and APOLLO are currently incompatible with DeepSpeed. [src/llamafactory/hparams/parser.py:306-310]()
- **Precision Checks:** `pure_bf16` training is incompatible with DeepSpeed ZeRO-3. [src/llamafactory/hparams/parser.py:326-330]()
- **Unsloth Compatibility:** Unsloth optimizations cannot be used with DeepSpeed ZeRO-3. [src/llamafactory/hparams/parser.py:341-345]()
- **Trackio Validation:** Validates `--project` and `--trackio_space_id` when using Trackio reporting. [src/llamafactory/hparams/parser.py:119-164]()

**Sources:** [src/llamafactory/hparams/parser.py:256-354]()

### Stage 4: Post-Processing and Defaults
After validation, the system performs post-processing to derive internal values:
- **Compute Dtype:** Automatically determines `compute_dtype` based on `fp16`, `bf16`, or `pure_bf16` flags. [src/llamafactory/hparams/parser.py:452-461]()
- **Sequence Packing:** Adjusts `cutoff_len` if sequence packing is enabled. [src/llamafactory/hparams/data_args.py:179-181]()
- **Checkpoint Resumption:** Automatically detects the last checkpoint in the output directory if `resume_from_checkpoint` is not specified using `get_last_checkpoint`. [src/llamafactory/hparams/parser.py:423-441]()

**Sources:** [src/llamafactory/hparams/parser.py:397-471]()

## Inference Engine Validation

When using inference engines (vLLM/SGLang), specific validation logic in `get_infer_args()` is triggered:
- **vLLM Constraints:** vLLM does not support BnB quantization, RoPE scaling, or multiple adapters simultaneously. [src/llamafactory/hparams/parser.py:483-506]()
- **Engine Selection:** Validates that the selected `infer_backend` is compatible with the model architecture and training stage. [src/llamafactory/hparams/parser.py:474-481]()

**Sources:** [src/llamafactory/hparams/parser.py:474-527]()

---

# Page: Configuration Files (YAML/JSON)

# Configuration Files (YAML/JSON)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/accelerate/fsdp_config.yaml](examples/accelerate/fsdp_config.yaml)
- [examples/accelerate/fsdp_config_offload.yaml](examples/accelerate/fsdp_config_offload.yaml)
- [examples/extras/adam_mini/qwen2_full_sft.yaml](examples/extras/adam_mini/qwen2_full_sft.yaml)
- [examples/extras/badam/llama3_full_sft.yaml](examples/extras/badam/llama3_full_sft.yaml)
- [examples/extras/fsdp_qlora/llama3_lora_sft.yaml](examples/extras/fsdp_qlora/llama3_lora_sft.yaml)
- [examples/extras/galore/llama3_full_sft.yaml](examples/extras/galore/llama3_full_sft.yaml)
- [examples/extras/llama_pro/llama3_freeze_sft.yaml](examples/extras/llama_pro/llama3_freeze_sft.yaml)
- [examples/extras/loraplus/llama3_lora_sft.yaml](examples/extras/loraplus/llama3_lora_sft.yaml)
- [examples/extras/mod/llama3_full_sft.yaml](examples/extras/mod/llama3_full_sft.yaml)
- [examples/extras/pissa/llama3_lora_sft.yaml](examples/extras/pissa/llama3_lora_sft.yaml)
- [examples/v1/train_freeze/train_freeze_sft.yaml](examples/v1/train_freeze/train_freeze_sft.yaml)
- [examples/v1/train_full/train_full_deepspeed.yaml](examples/v1/train_full/train_full_deepspeed.yaml)
- [examples/v1/train_full/train_full_fsdp2.yaml](examples/v1/train_full/train_full_fsdp2.yaml)
- [examples/v1/train_lora/train_lora_sft.yaml](examples/v1/train_lora/train_lora_sft.yaml)
- [examples/v1/train_qlora/quantization.yaml](examples/v1/train_qlora/quantization.yaml)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/plugins/model_plugins/deepspeed_utils.py](src/llamafactory/v1/plugins/model_plugins/deepspeed_utils.py)

</details>



## Purpose and Scope

Configuration files provide a declarative, version-controlled alternative to passing arguments via command line. LlamaFactory supports both YAML and JSON formats for configuration, allowing users to store training setups in files that can be committed to repositories, shared across teams, and easily modified. This page covers configuration file structure, loading mechanisms, and usage patterns for both the stable v0 architecture and the experimental v1 architecture.

For details on the argument types and their validation logic, see [Argument Types and Validation (3.1)](3.1). For CLI command usage, see [CLI Commands and Usage (2.2)](2.2).

---

## File Formats and Location

LlamaFactory accepts configuration files in two formats:

| Format | Extensions | Parser |
|--------|-----------|--------|
| YAML | `.yaml`, `.yml` | OmegaConf |
| JSON | `.json` | OmegaConf |

Configuration files can be placed anywhere in the filesystem. The most common locations are:

- **Reference Examples:** The `examples/` directory contains templates for various scenarios, including the new v1-specific configurations in `examples/v1/` [examples/v1/train_lora/train_lora_sft.yaml:1-37]().
- **Web UI:** Gradio-based interface saves configurations to the `saves/` directory or specified output paths.
- **Training Outputs:** Automatically saved as `training_args.yaml` in the output directory after a run starts.

**Sources:** [examples/v1/train_lora/train_lora_sft.yaml:1-37](), [examples/v1/train_full/train_full_fsdp2.yaml:1-29]()

---

## Configuration Structure

LlamaFactory uses two distinct configuration styles depending on the architecture version.

### v0 Configuration (Standard)
Maps directly to the five argument dataclasses: `ModelArguments`, `DataArguments`, `TrainingArguments`, `FinetuningArguments`, and `GeneratingArguments`.

### v1 Configuration (Experimental)
The v1 architecture (enabled via `USE_V1=1`) uses a more hierarchical structure where plugins (Quantization, PEFT, Distributed) are defined as nested objects with their own `name` and parameters [src/llamafactory/v1/core/model_engine.py:125-134]().

```mermaid
graph TB
    subgraph "V1 Config Space"
        V1YAML["V1 YAML File"]
        Model["model: Qwen/Qwen3-0.6B"]
        ModelClass["model_class: llm"]
        
        subgraph "Plugin Configs"
            PEFT["peft_config:<br/>name: lora<br/>r: 16"]
            Dist["dist_config:<br/>name: fsdp2"]
            Quant["quant_config:<br/>name: bnb"]
        end
    end

    V1YAML --> Model
    V1YAML --> ModelClass
    V1YAML --> PEFT
    V1YAML --> Dist
    V1YAML --> Quant

    Model --> MEngine["ModelEngine"]
    PEFT --> PPlugin["PeftPlugin"]
    Dist --> DInt["DistributedInterface"]
    Quant --> QPlugin["QuantizationPlugin"]

    MEngine -->|"init_processor()"| HFAuto["AutoProcessor"]
    MEngine -->|"init_model()"| HFModel["AutoModelForCausalLM"]
```

**Sources:** [src/llamafactory/v1/core/model_engine.py:47-109](), [src/llamafactory/v1/core/model_engine.py:125-134](), [examples/v1/train_qlora/quantization.yaml:1-28]()

---

## Loading Configuration Files

### Loading Mechanism Flow

The `llamafactory-cli` entry point determines the flow. In the v1 flow, the `ModelEngine` class is responsible for interpreting the `model_args` and initializing the underlying HuggingFace components [src/llamafactory/v1/core/model_engine.py:55-69]().

```mermaid
flowchart LR
    CLI["llamafactory-cli train<br/>config.yaml"]
    
    CLI --> ConfigLoad["OmegaConf.load()"]
    ConfigLoad --> MArgs["ModelArguments"]
    
    MArgs --> MEngine["ModelEngine.__init__"]
    
    MEngine --> Proc["_init_processor()"]
    MEngine --> MConfig["_init_model_config()"]
    
    MConfig --> DSCheck{DeepSpeed<br/>Zero3?}
    DSCheck -->|Yes| DSSetup["setup_deepspeed_zero3_model_loading"]
    DSCheck -->|No| InitModel["_init_model()"]
    
    InitModel --> QPlugin["QuantizationPlugin"]
    QPlugin --> HF["AutoModel.from_pretrained"]
```

### CLI Argument Overrides
Configuration files support runtime overrides. Values passed after the file path take precedence during the `OmegaConf` merge process.

**Sources:** [src/llamafactory/v1/core/model_engine.py:55-90](), [src/llamafactory/v1/core/model_engine.py:125-135](), [examples/v1/train_full/train_full_deepspeed.yaml:10-12]()

---

## Common Training Scenarios

### 1. QLoRA (v1 Architecture)
QLoRA in v1 combines `peft_config` and `quant_config`. The `ModelEngine` uses the `QuantizationPlugin` to wrap the model loading process [src/llamafactory/v1/core/model_engine.py:125-134]().

```yaml
# examples/v1/train_qlora/quantization.yaml
peft_config:
  name: lora
  r: 16
  target_modules: all

quant_config:
  name: bnb
  quantization_bit: 4

dist_config:
  name: fsdp2
```

### 2. Full-Parameter with DeepSpeed ZeRO-3
For full-parameter tuning, the `dist_config` points to a DeepSpeed configuration file. The `ModelEngine` handles the specific context managers required for ZeRO-3 [src/llamafactory/v1/core/model_engine.py:74-87]().

```yaml
# examples/v1/train_full/train_full_deepspeed.yaml
model: Qwen/Qwen3-0.6B
dist_config:
    name: deepspeed
    config_file: examples/deepspeed/ds_z3_config.json
```

### 3. Freeze Tuning (v1)
In v1, freeze tuning is treated as a PEFT method. The `PeftPlugin` handles the freezing of layers based on `freeze_trainable_layers` [examples/v1/train_freeze/train_freeze_sft.yaml:7-11]().

```yaml
peft_config:
  name: freeze
  freeze_trainable_layers: 2
  freeze_trainable_modules: all
```

**Sources:** [examples/v1/train_qlora/quantization.yaml:6-28](), [examples/v1/train_full/train_full_deepspeed.yaml:1-12](), [src/llamafactory/v1/core/model_engine.py:74-87](), [examples/v1/train_freeze/train_freeze_sft.yaml:6-11]()

---

## Advanced Feature Configuration

LlamaFactory supports specialized hardware and optimization configurations:

| Feature | Configuration Key | Implementation |
|---------|-------------------|----------------|
| **FSDP2** | `dist_config: {name: fsdp2}` | [examples/v1/train_full/train_full_fsdp2.yaml:12-13]() |
| **GaLore** | `use_galore: true` | [examples/extras/galore/llama3_full_sft.yaml:9]() |
| **PiSSA** | `pissa_init: true` | [examples/extras/pissa/llama3_lora_sft.yaml:11]() |
| **Kernels** | `kernel_config: {name: auto}` | [examples/v1/train_full/train_full_fsdp2.yaml:6-8]() |
| **LoRA+** | `loraplus_lr_ratio: 16.0` | [examples/extras/loraplus/llama3_lora_sft.yaml:11]() |

---

## Validation and Model Initialization

The `ModelEngine` performs critical checks during initialization:
1.  **Device Assignment:** Determines the `init_device` using the `DistributedInterface` or `InitPlugin` [src/llamafactory/v1/core/model_engine.py:115-121]().
2.  **Attention Implementation:** Configures `flash_attn` based on `model_args` [src/llamafactory/v1/core/model_engine.py:123-124]().
3.  **Meta Device Loading:** Validates that quantization is not used when loading via `init_empty_weights` (meta device) [src/llamafactory/v1/core/model_engine.py:159-162]().
4.  **Dtype Management:** Automatically converts full-tuning models to `torch.float32` unless otherwise specified [src/llamafactory/v1/core/model_engine.py:177-179]().

**Sources:** [src/llamafactory/v1/core/model_engine.py:115-124](), [src/llamafactory/v1/core/model_engine.py:159-179](), [examples/v1/train_full/train_full_fsdp2.yaml:1-29]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



## Purpose and Scope

The Data Pipeline is responsible for loading, processing, and preparing training data for all stages of model training (pre-training, supervised fine-tuning, reward modeling, preference learning). It handles data from multiple sources, applies model-specific chat templates, processes multimodal inputs (images, videos, audio), tokenizes text, generates training labels, and batches sequences for efficient training.

For model loading and configuration, see [Model Loading and Configuration](#5). For training system details, see [Training System](#6). For dataset format specifications, see [Dataset Format Reference](#10.2).

## Overview

The data pipeline flows through six major stages:

| Stage | Primary Components | Output |
|-------|-------------------|--------|
| **Dataset Loading** | `get_dataset_list()`, `_load_single_dataset()` | Raw datasets from various sources |
| **Format Alignment** | `align_dataset()` in converter | Standardized format (Alpaca/ShareGPT) |
| **Template Application** | `Template` classes, `ReasoningTemplate` | Formatted conversation strings |
| **Multimodal Processing** | `BasePlugin` and subclasses | Regularized media + placeholder expansion |
| **Tokenization** | Dataset processors (`SupervisedDatasetProcessor`, etc.) | Token IDs + labels |
| **Batching** | `MultiModalDataCollatorForSeq2Seq` | Training batches with attention masks |

**Sources:** [src/llamafactory/data/loader.py:276-337](), [src/llamafactory/data/loader.py:51-162]()

## Pipeline Architecture

```mermaid
flowchart TB
    subgraph Sources["Data Sources"]
        HF["Hugging Face Hub<br/>(hf_hub)"]
        MS["ModelScope Hub<br/>(ms_hub)"]
        OM["OpenMind Hub<br/>(om_hub)"]
        Local["Local Files<br/>(file)"]
        Script["Loading Scripts<br/>(script)"]
        Cloud["Cloud Storage<br/>(cloud_file)"]
    end
    
    subgraph Loading["Dataset Loading Stage"]
        Parser["get_dataset_list()<br/>DatasetAttr"]
        Loader["_load_single_dataset()"]
        Align["align_dataset()"]
    end
    
    subgraph Template["Template Application Stage"]
        GetTemplate["get_template_and_fix_tokenizer()"]
        TemplateObj["Template / ReasoningTemplate"]
        MMPlug["BasePlugin<br/>mm_plugin.process_messages()"]
    end
    
    subgraph Processing["Tokenization Stage"]
        ProcSelect["_get_dataset_processor()"]
        PreProc["PretrainDatasetProcessor"]
        SFTProc["SupervisedDatasetProcessor"]
        PackedProc["PackedSupervisedDatasetProcessor"]
        PairProc["PairwiseDatasetProcessor"]
        FeedProc["FeedbackDatasetProcessor"]
    end
    
    subgraph Batching["Batching Stage"]
        Collator["MultiModalDataCollatorForSeq2Seq"]
        MMInputs["mm_plugin.get_mm_inputs()"]
    end
    
    HF --> Loader
    MS --> Loader
    OM --> Loader
    Local --> Loader
    Script --> Loader
    Cloud --> Loader
    
    Parser --> Loader
    Loader --> Align
    
    Align --> GetTemplate
    GetTemplate --> TemplateObj
    TemplateObj --> MMPlug
    
    MMPlug --> ProcSelect
    ProcSelect --> PreProc
    ProcSelect --> SFTProc
    ProcSelect --> PackedProc
    ProcSelect --> PairProc
    ProcSelect --> FeedProc
    
    PreProc --> Collator
    SFTProc --> Collator
    PackedProc --> Collator
    PairProc --> Collator
    FeedProc --> Collator
    
    Collator --> MMInputs
```

**Sources:** [src/llamafactory/data/loader.py:51-162](), [src/llamafactory/data/loader.py:276-337](), [src/llamafactory/data/processor/supervised.py:51-146]()

## Dataset Loading and Sources

### Source Routing

The pipeline supports multiple data source types, configured via `dataset_info.json` and parsed into `DatasetAttr` objects.

```mermaid
flowchart LR
    Config["dataset_info.json<br/>DatasetAttr"]
    
    Config --> CheckHF{"hf_hub_url?"}
    Config --> CheckMS{"ms_hub_url?"}
    Config --> CheckOM{"om_hub_url?"}
    Config --> CheckScript{"script_url?"}
    Config --> CheckCloud{"cloud_file_name?"}
    Config --> File["file_name"]
    
    CheckHF -->|Yes| HFLoad["load_dataset(path=hf_url)"]
    CheckMS -->|Yes| MSLoad["MsDataset.load()"]
    CheckOM -->|Yes| OMLoad["OmDataset.load_dataset()"]
    CheckScript -->|Yes| ScriptLoad["load_dataset(path=script)"]
    CheckCloud -->|Yes| CloudLoad["read_cloud_json()"]
    File --> FileLoad["load_dataset(data_files)"]
    
    HFLoad --> Dataset["Dataset/IterableDataset"]
    MSLoad --> Dataset
    OMLoad --> Dataset
    ScriptLoad --> Dataset
    CloudLoad --> Dataset
    FileLoad --> Dataset
```

**Sources:** [src/llamafactory/data/parser.py:93-149](), [src/llamafactory/data/loader.py:51-162](), [src/llamafactory/data/data_utils.py:183-196]()

### DatasetAttr Configuration

The `DatasetAttr` class stores all dataset metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `load_from` | Literal | Source type: `hf_hub`, `ms_hub`, `om_hub`, `script`, `file`, `cloud_file` |
| `dataset_name` | str | Repository ID, file path, or cloud URL |
| `formatting` | Literal | Data format: `alpaca`, `sharegpt`, `openai` |
| `ranking` | bool | Whether dataset is for preference learning (DPO/RM) |
| `num_samples` | int \| None | Specific number of samples to extract |

**Sources:** [src/llamafactory/data/parser.py:26-91](), [data/README.md:7-44]()

### Loading Process

The `_load_single_dataset()` function implements the loading workflow:

1. **Parse configuration**: Extract metadata from `dataset_info.json` via `get_dataset_list()` [src/llamafactory/data/parser.py:93-149]().
2. **Load dataset**: Call appropriate loading function (e.g., `load_dataset` for HF, `MsDataset.load` for ModelScope) [src/llamafactory/data/loader.py:93-141]().
3. **Cloud Support**: Supports S3/GCS via `read_cloud_json()` and `fsspec` [src/llamafactory/data/data_utils.py:158-196]().
4. **Sampling**: If `num_samples` is specified, uses `np.random.permutation` to select indices [src/llamafactory/data/loader.py:145-155]().
5. **Align format**: Call `align_dataset()` to convert raw columns to standard internal keys [src/llamafactory/data/loader.py:161]().

For details, see [Dataset Loading and Sources](#4.1).

## Template System

The template system formats raw conversations into model-specific prompt formats.

### Template Components

A `Template` object (or `ReasoningTemplate` for thinking models) contains logic for different roles and special token handling [src/llamafactory/data/template.py:40-58]().

| Component | Purpose |
|-----------|---------|
| `encode_oneturn` | Encodes a single turn of conversation [tests/data/test_template.py:95-106]() |
| `encode_multiturn` | Encodes multiple turns of conversation [tests/data/test_template.py:110-127]() |
| `efficient_eos` | Optimization to handle EOS tokens without redundant padding [src/llamafactory/data/processor/supervised.py:102-105]() |

### Reasoning and Thinking Mode

For reasoning models (e.g., Qwen3, DeepSeek-R1), the `ReasoningTemplate` manages chain-of-thought (CoT) content.
- **Slow Thinking**: `enable_thinking=True` adds empty CoT to model responses for loss computation [tests/data/test_template.py:133-153]().
- **Fast Thinking**: `enable_thinking=False` adds CoT to user prompts (ignored in loss) [tests/data/test_template.py:158-175]().
- **Preservation**: `preserve_thinking` controls whether thinking content is kept in history turns [src/llamafactory/data/processor/supervised.py:66]().

For details, see [Dataset Formats and Templates](#4.2).

## Multimodal Processing

The multimodal plugin system (`MMPlugin`) handles images, videos, and audio inputs.

### Plugin Interface

Model-specific plugins implement specialized logic for media processing.

1. **Message Processing**: `process_messages()` expands media tags (e.g., `<image>`) into the correct number of patch tokens [src/llamafactory/data/processor/supervised.py:62]().
2. **Token ID Processing**: `process_token_ids()` adjusts labels and input IDs after tokenization [src/llamafactory/data/processor/supervised.py:63-65]().
3. **Input Generation**: Prepares the final tensors (e.g., `pixel_values`) for the model forward pass.

For details, see [Multimodal Data Processing](#4.3).

## Data Collation and Batching

### Dataset Processors

Processors like `SupervisedDatasetProcessor` handle the transition from text/media to tokenized features.
- **Multiturn Encoding**: `encode_multiturn()` processes conversation history, applying `mask_history` if configured [src/llamafactory/data/processor/supervised.py:67-100]().
- **Sequence Packing**: `PackedSupervisedDatasetProcessor` uses a `greedy_knapsack` algorithm to pack multiple short examples into a single `cutoff_len` sequence [src/llamafactory/data/processor/supervised.py:146-162]().

### Data Collators

The `MultiModalDataCollatorForSeq2Seq` and its subclasses handle batch preparation.
- **Padding and Masking**: Handles sequence padding and creates attention masks.
- **Multimodal Inputs**: Aggregates media tensors into batches for the model.

For details, see [Data Collation and Batching](#4.4).

## Key Configuration Parameters

### DataArguments

The configuration for the pipeline is defined in `DataArguments` [src/llamafactory/hparams/data_args.py:23-145]().

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dataset` | `None` | Comma-separated list of dataset names from `dataset_info.json` [src/llamafactory/hparams/data_args.py:30-33](). |
| `cutoff_len` | `2048` | Maximum sequence length for tokenization [src/llamafactory/hparams/data_args.py:46-49](). |
| `packing` | `None` | Enable sequence packing for higher throughput [src/llamafactory/hparams/data_args.py:108-111](). |
| `streaming` | `False` | Load datasets via streaming (useful for massive datasets) [src/llamafactory/hparams/data_args.py:58-61](). |
| `mix_strategy` | `"concat"` | How to merge multiple datasets (`concat` or `interleave`) [src/llamafactory/hparams/data_args.py:66-71](). |
| `enable_thinking`| `True` | Whether to enable thinking mode for reasoning models [src/llamafactory/hparams/data_args.py:124-127](). |

**Sources:** [src/llamafactory/hparams/data_args.py:23-145](), [src/llamafactory/data/data_utils.py:51-82]()

---

# Page: Dataset Loading and Sources

# Dataset Loading and Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [data/dataset_info.json](data/dataset_info.json)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



This page documents how LlamaFactory loads datasets from various sources and configures them for training and evaluation. It covers the dataset configuration system (`dataset_info.json`), supported data sources, and the loading pipeline that converts raw data into standardized datasets.

For information about how loaded datasets are formatted and processed with templates, see [Dataset Formats and Templates](#4.2). For multimodal data processing, see [Multimodal Data Processing](#4.3). For how datasets are batched for training, see [Data Collation and Batching](#4.4).

## Overview

LlamaFactory's data loading system provides a unified interface for loading datasets from multiple sources while maintaining flexibility in dataset configuration. The system uses a declarative configuration file (`dataset_info.json`) to specify dataset locations, formats, and column mappings, then loads and standardizes datasets through a multi-stage pipeline.

## Dataset Configuration System

### The dataset_info.json File

The `dataset_info.json` file is the central registry for all datasets used in LlamaFactory. It must be placed in the directory specified by the `dataset_dir` parameter (default: `./data`) [data/README.md:1-3](). This file maps dataset names to their configurations.

**Basic Structure:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `hf_hub_url` | string | conditional | Hugging Face Hub repository path [data/README.md:9]() |
| `ms_hub_url` | string | conditional | ModelScope Hub repository path [data/README.md:10]() |
| `om_hub_url` | string | conditional | OpenMind Hub repository path [data/README_zh.md:10]() |
| `script_url` | string | conditional | Local directory containing a dataset loading script [data/README.md:11]() |
| `cloud_file_name` | string | conditional | S3/GCS cloud storage file path [data/README.md:12]() |
| `file_name` | string | conditional | Local file or folder name (required if hub URLs not specified) [data/README.md:13]() |
| `formatting` | string | optional | Dataset format: `alpaca` (default) or `sharegpt` [data/README.md:14]() |
| `ranking` | boolean | optional | Whether dataset is for preference learning (default: false) [data/README.md:15]() |
| `subset` | string | optional | Dataset subset name [data/README.md:16]() |
| `split` | string | optional | Dataset split to use (default: `train`) [data/README.md:17]() |
| `folder` | string | optional | Folder within repository [data/README.md:18]() |
| `num_samples` | integer | optional | Number of samples to use from dataset [data/README.md:19]() |

**Column Mappings:**

The `columns` field maps dataset columns to LlamaFactory's standard names [src/llamafactory/data/parser.py:80-84]():

| Standard Name | Default Column | Purpose |
|---------------|----------------|---------|
| `prompt` | `instruction` | User instruction/prompt [src/llamafactory/data/parser.py:51]() |
| `query` | `input` | Additional user input [src/llamafactory/data/parser.py:52]() |
| `response` | `output` | Model response [src/llamafactory/data/parser.py:53]() |
| `history` | None | Conversation history [src/llamafactory/data/parser.py:54]() |
| `messages` | `conversations` | Message list (ShareGPT format) [src/llamafactory/data/parser.py:56]() |
| `system` | None | System prompt [src/llamafactory/data/parser.py:41]() |
| `tools` | None | Tool descriptions [src/llamafactory/data/parser.py:42]() |
| `images` | None | Image file paths [src/llamafactory/data/parser.py:43]() |
| `videos` | None | Video file paths [src/llamafactory/data/parser.py:44]() |
| `audios` | None | Audio file paths [src/llamafactory/data/parser.py:45]() |
| `chosen` | None | Preferred response (preference datasets) [src/llamafactory/data/parser.py:47]() |
| `rejected` | None | Rejected response (preference datasets) [src/llamafactory/data/parser.py:48]() |
| `kto_tag` | None | KTO feedback label [src/llamafactory/data/parser.py:49]() |

**ShareGPT Tags:**

For ShareGPT format datasets, the `tags` field customizes role identifiers [src/llamafactory/data/parser.py:86-90]():

| Tag | Default Value | Purpose |
|-----|---------------|---------|
| `role_tag` | `from` | Key for sender role [src/llamafactory/data/parser.py:58]() |
| `content_tag` | `value` | Key for message content [src/llamafactory/data/parser.py:59]() |
| `user_tag` | `human` | User role identifier [src/llamafactory/data/parser.py:60]() |
| `assistant_tag` | `gpt` | Assistant role identifier [src/llamafactory/data/parser.py:61]() |
| `observation_tag` | `observation` | Tool result role [src/llamafactory/data/parser.py:62]() |
| `function_tag` | `function_call` | Function call role [src/llamafactory/data/parser.py:63]() |
| `system_tag` | `system` | System prompt role [src/llamafactory/data/parser.py:64]() |

Sources: [data/README.md:7-44](), [src/llamafactory/data/parser.py:26-91]()

### DatasetAttr Class

The `DatasetAttr` dataclass represents a parsed dataset configuration. It is created by `get_dataset_list()` when reading `dataset_info.json` [src/llamafactory/data/parser.py:27-65]().

```mermaid
classDiagram
    class DatasetAttr {
        +load_from: Literal["hf_hub", "ms_hub", "om_hub", "script", "file"]
        +dataset_name: str
        +formatting: Literal["alpaca", "sharegpt", "openai"]
        +ranking: bool
        +subset: str | None
        +split: str
        +folder: str | None
        +num_samples: int | None
        +system: str | None
        +tools: str | None
        +images: str | None
        +videos: str | None
        +audios: str | None
        +chosen: str | None
        +rejected: str | None
        +kto_tag: str | None
        +prompt: str | None
        +query: str | None
        +response: str | None
        +history: str | None
        +messages: str | None
        +role_tag: str | None
        +content_tag: str | None
        +user_tag: str | None
        +assistant_tag: str | None
        +set_attr(key, obj, default)
        +join(attr)
    }
    
    class DataArguments {
        +dataset: list~str~ | None
        +eval_dataset: list~str~ | None
        +dataset_dir: str
        +streaming: bool
        +mix_strategy: Literal
        +interleave_probs: list~float~ | None
    }
    
    DataArguments --> DatasetAttr : "configures via\nget_dataset_list()"
```

Sources: [src/llamafactory/data/parser.py:26-91](), [src/llamafactory/hparams/data_args.py:22-187]()

## Data Sources

LlamaFactory supports several distinct data sources, determined by the `load_from` field in `DatasetAttr` [src/llamafactory/data/parser.py:31]():

### 1. Hub Sources (Hugging Face, ModelScope, OpenMind)

Loads datasets directly from remote hubs.

**Loading Logic:**
- **Hugging Face (`hf_hub`):** Uses `datasets.load_dataset()` with optional `hf_hub_token` [src/llamafactory/data/loader.py:131-141]().
- **ModelScope (`ms_hub`):** Uses `MsDataset.load()` and converts to HF format via `to_hf_dataset()` [src/llamafactory/data/loader.py:93-111]().
- **OpenMind (`om_hub`):** Uses `OmDataset.load_dataset()` [src/llamafactory/data/loader.py:112-127]().

### 2. Local Files (`file`)

Loads datasets from local files in various formats. Paths are relative to `dataset_dir` [src/llamafactory/data/loader.py:75]().

**Supported File Types:**
- `.json`, `.jsonl`, `.csv`, `.parquet`, `.arrow` [src/llamafactory/extras/constants.py:22]() (mapped via `FILEEXT2TYPE`).

**Loading Logic:**
The system checks if the path is a directory (loading all files within) or a single file [src/llamafactory/data/loader.py:76-81]().

### 3. Cloud Storage (`cloud_file`)

Loads datasets from S3 or GCS cloud storage.

**Configuration:**
- Specify `cloud_file_name` in `dataset_info.json` [data/README.md:12]().
- Uses `read_cloud_json()` which utilizes `fsspec` to fetch data from `s3://` or `gs://` paths [src/llamafactory/data/data_utils.py:183-196]().

### 4. Custom Loading Scripts (`script`)

Loads datasets using a custom Python loading script compatible with `datasets.load_dataset()` [src/llamafactory/data/loader.py:65-68]().

## Dataset Loading Pipeline

```mermaid
flowchart TD
    Start["Dataset Names from\nDataArguments.dataset"] --> ParseConfig["get_dataset_list()\nReads dataset_info.json"]
    
    ParseConfig --> CreateAttrs["Create DatasetAttr\nfor each dataset"]
    
    CreateAttrs --> CheckOnline{"dataset_dir\n== 'ONLINE'?"}
    
    CheckOnline -->|Yes| OnlineLoad["Auto-detect hub:\nms_hub/om_hub/hf_hub"]
    CheckOnline -->|No| ParseJSON["Parse dataset_info.json\nfor configuration"]
    
    ParseJSON --> DetermineSource{"Determine\nload_from"}
    
    DetermineSource -->|hf_hub_url| HFHub["load_from = 'hf_hub'"]
    DetermineSource -->|ms_hub_url| MSHub["load_from = 'ms_hub'"]
    DetermineSource -->|om_hub_url| OMHub["load_from = 'om_hub'"]
    DetermineSource -->|script_url| Script["load_from = 'script'"]
    DetermineSource -->|cloud_file_name| Cloud["load_from = 'cloud_file'"]
    DetermineSource -->|file_name| File["load_from = 'file'"]
    
    OnlineLoad --> LoadSingle
    HFHub --> LoadSingle
    MSHub --> LoadSingle
    OMHub --> LoadSingle
    Script --> LoadSingle
    Cloud --> LoadSingle
    File --> LoadSingle
    
    LoadSingle["_load_single_dataset()\nLoad from source"] --> CheckStreaming{"streaming\nenabled?"}
    
    CheckStreaming -->|No| Sample["Apply num_samples\nif specified"]
    CheckStreaming -->|Yes| Truncate["Skip sampling"]
    
    Sample --> Truncate["Apply max_samples\nif specified"]
    
    Truncate --> Align["align_dataset()\nStandardize format"]
    
    Align --> Return["Return Dataset\nor IterableDataset"]
```

Sources: [src/llamafactory/data/loader.py:51-161](), [src/llamafactory/data/parser.py:93-149]()

### Loading Process Stages

#### Stage 1: Configuration Parsing

The `get_dataset_list()` function reads `dataset_info.json` and creates `DatasetAttr` objects. If `dataset_dir` starts with `REMOTE:`, the config is fetched from a Hugging Face repository using `hf_hub_download` [src/llamafactory/data/parser.py:103-104]().

#### Stage 2: Single Dataset Loading

The `_load_single_dataset()` function handles loading from the determined source. It includes sampling logic for `num_samples` using `np.random.permutation` (with oversampling support if needed) [src/llamafactory/data/loader.py:145-155]().

#### Stage 3: Dataset Merging

The `merge_dataset()` function in `data_utils.py` combines multiple datasets using strategies defined in `DataArguments` [src/llamafactory/data/data_utils.py:51-82]():
- `concat`: Sequentially concatenate using `concatenate_datasets`.
- `interleave_under`: Interleave with `first_exhausted` strategy.
- `interleave_over`: Interleave with `all_exhausted` strategy.
- `interleave_once`: Interleave with `all_exhausted_without_replacement` strategy.

Sources: [src/llamafactory/data/data_utils.py:51-82](), [src/llamafactory/data/loader.py:164-186]()

## Main Entry Point: get_dataset()

The `get_dataset()` function in `loader.py` is the primary interface for loading datasets. It handles:
1. **Tokenized Caching:** Loading from or saving to `tokenized_path` using `has_tokenized_data()` [src/llamafactory/data/loader.py:286-336]().
2. **Preprocessing:** Orchestrating `_get_preprocessed_dataset()` which utilizes `DatasetProcessor` subclasses like `SupervisedDatasetProcessor` [src/llamafactory/data/loader.py:240-274]().
3. **Splitting:** Using `split_dataset()` to create train and validation sets based on `val_size` [src/llamafactory/data/data_utils.py:85-131]().

## Dataset Arguments Configuration

The `DataArguments` class defines all data-related configuration parameters [src/llamafactory/hparams/data_args.py:23-146]().

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dataset` | str \| None | None | Comma-separated dataset names for training [src/llamafactory/hparams/data_args.py:30]() |
| `dataset_dir` | str | `"data"` | Directory containing `dataset_info.json` [src/llamafactory/hparams/data_args.py:38]() |
| `streaming` | bool | False | Enable dataset streaming [src/llamafactory/hparams/data_args.py:58]() |
| `mix_strategy` | Literal | `"concat"` | Strategy for mixing multiple datasets [src/llamafactory/hparams/data_args.py:66]() |
| `val_size` | float | 0.0 | Validation split size (ratio or absolute count) [src/llamafactory/hparams/data_args.py:100]() |
| `tokenized_path` | str \| None | None | Path to save/load pre-tokenized datasets [src/llamafactory/hparams/data_args.py:132]() |

Sources: [src/llamafactory/hparams/data_args.py:22-141]()

## Code Entity Map

```mermaid
flowchart TB
    subgraph UserConfig["User Configuration"]
        CLI["llamafactory-cli train\n--dataset my_data"]
        DatasetJSON["dataset_info.json:\nmy_data config"]
    end
    
    subgraph ArgumentParsing["Argument Parsing"]
        DataArgs["DataArguments\n(data_args.py)"]
    end
    
    subgraph ParserModule["Parser Module (parser.py)"]
        GetList["get_dataset_list()"]
        DatasetAttr["DatasetAttr\ndataclass"]
    end
    
    subgraph LoaderModule["Loader Module (loader.py)"]
        GetDataset["get_dataset()"]
        GetMerged["_get_merged_dataset()"]
        LoadSingle["_load_single_dataset()"]
        GetPreprocessed["_get_preprocessed_dataset()"]
    end
    
    subgraph DataUtils["Data Utils Module (data_utils.py)"]
        MergeDataset["merge_dataset()"]
        SplitDataset["split_dataset()"]
        ReadCloud["read_cloud_json()"]
    end
    
    subgraph Output["Output"]
        DatasetModule["DatasetModule:\ntrain_dataset\neval_dataset"]
    end
    
    CLI --> DataArgs
    DataArgs --> GetDataset
    DatasetJSON --> GetList
    
    DataArgs --> GetList
    GetList --> DatasetAttr
    
    GetDataset --> GetMerged
    GetMerged --> LoadSingle
    
    GetDataset --> SplitDataset
    GetDataset --> GetPreprocessed
    
    GetMerged --> MergeDataset
    GetDataset --> DatasetModule
```

Sources: [src/llamafactory/data/loader.py:1-336](), [src/llamafactory/data/parser.py:1-149](), [src/llamafactory/hparams/data_args.py:1-187]()

---

# Page: Dataset Formats and Templates

# Dataset Formats and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [src/llamafactory/data/converter.py](src/llamafactory/data/converter.py)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/formatter.py](src/llamafactory/data/formatter.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/data/tool_utils.py](src/llamafactory/data/tool_utils.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [tests/data/test_formatter.py](tests/data/test_formatter.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



## Purpose and Scope

This document describes the dataset formats accepted by LlamaFactory and the chat template system that transforms these formats into model-specific input sequences. It covers the **Alpaca** and **ShareGPT** formats for supervised fine-tuning, pre-training, preference learning, and multimodal data, as well as the **Template** abstraction that handles role-based formatting and model-specific conversation structures.

For information about loading datasets from various sources, see [Dataset Loading and Sources](4.1). For multimodal data processing details, see [Multimodal Data Processing](4.3).

---

## Dataset Formats

LlamaFactory supports two primary dataset formats, defined in `dataset_info.json` configuration files [src/llamafactory/extras/constants.py:37](). The system automatically loads and processes these formats based on column mappings defined in `DatasetAttr` [src/llamafactory/data/parser.py:27-65]().

### Alpaca Format

The Alpaca format is a simple instruction-response structure suitable for supervised fine-tuning, pre-training, and preference learning.

**Structure:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `instruction` | string | Yes | User instruction or prompt |
| `input` | string | No | Additional context or query |
| `output` | string | Yes (SFT) | Model response |
| `system` | string | No | System prompt |
| `history` | list[tuple[str, str]] | No | Conversation history (instruction, response pairs) |
| `chosen` | string | Yes (preference) | Preferred response |
| `rejected` | string | Yes (preference) | Rejected response |
| `kto_tag` | boolean | Yes (KTO) | Human feedback label |
| `images` | list[string] | No | Image file paths |

**Supervised Fine-Tuning Example:**

```json
{
  "instruction": "Translate to French",
  "input": "Hello world",
  "output": "Bonjour le monde",
  "system": "You are a translator",
  "history": [
    ["What is 2+2?", "The answer is 4."]
  ]
}
```

The prompt construction concatenates `instruction` and `input` as: `instruction\ninput`. The template system then wraps this with model-specific formatting.

**Pre-training Example:**

For pre-training, only a `text` column is needed, mapped to the `prompt` field in `dataset_info.json`.

**Preference Dataset Example:**

```json
{
  "instruction": "Write a story",
  "input": "",
  "chosen": "Once upon a time...",
  "rejected": "Story goes here..."
}
```

**Configuration in `dataset_info.json`:**

```json
{
  "dataset_name": {
    "file_name": "data.json",
    "formatting": "alpaca",
    "ranking": false,
    "columns": {
      "prompt": "instruction",
      "query": "input",
      "response": "output",
      "system": "system",
      "history": "history"
    }
  }
}
```

**Sources:** [src/llamafactory/data/parser.py:27-65](), [src/llamafactory/data/loader.py:51-161]()

### ShareGPT Format

The ShareGPT format supports multi-turn conversations with various roles (user, assistant, system, function, observation) in a single `conversations` or `messages` array.

**Structure:**

The dataset contains a `conversations` (or `messages`) column with a list of message objects [src/llamafactory/data/parser.py:56]():

```json
{
  "conversations": [
    {"from": "system", "value": "System prompt"},
    {"from": "human", "value": "User message"},
    {"from": "gpt", "value": "Assistant response"},
    {"from": "function_call", "value": "Tool call"},
    {"from": "observation", "value": "Tool result"},
    {"from": "gpt", "value": "Final response"}
  ],
  "system": "Optional system override",
  "tools": "Tool descriptions",
  "images": ["image1.jpg"]
}
```

**Role Tags:**

LlamaFactory maps internal `Role` enums to dataset-specific tags [src/llamafactory/data/data_utils.py:38-44]().

| Internal Role | Default Tag | Customizable Via | Position | Loss Computed |
|---------------|-------------|------------------|----------|---------------|
| `USER` | `human` | `user_tag` | Odd (0, 2, 4...) | No |
| `ASSISTANT` | `gpt` | `assistant_tag` | Even (1, 3, 5...) | Yes |
| `SYSTEM` | `system` | `system_tag` | First position only | No |
| `FUNCTION` | `function_call`| `function_tag` | Even | Yes |
| `OBSERVATION` | `observation` | `observation_tag`| Odd | No |

**Configuration in `dataset_info.json`:**

```json
{
  "dataset_name": {
    "file_name": "data.json",
    "formatting": "sharegpt",
    "columns": {
      "messages": "conversations",
      "system": "system",
      "tools": "tools",
      "images": "images"
    },
    "tags": {
      "role_tag": "from",
      "content_tag": "value",
      "user_tag": "human",
      "assistant_tag": "gpt",
      "observation_tag": "observation",
      "function_tag": "function_call",
      "system_tag": "system"
    }
  }
}
```

**Sources:** [src/llamafactory/data/parser.py:55-65](), [src/llamafactory/data/data_utils.py:37-44](), [src/llamafactory/data/loader.py:24]()

---

## Template System Architecture

### Template Logic Flow
The diagram below illustrates how raw data is transformed into model-specific tokens using the `Template` system.

```mermaid
graph TB
    subgraph "Template Components [src/llamafactory/data/template.py]"
        Template["Template Class"]
        Formatters["Formatters"]
        StringFormatter["StringFormatter<br/>Simple string slots"]
        FunctionFormatter["FunctionFormatter<br/>Tool call formatting"]
        ToolFormatter["ToolFormatter<br/>Tool description"]
        EmptyFormatter["EmptyFormatter<br/>Prefix/BOS tokens"]
    end
    
    subgraph "Template Fields"
        format_user["format_user<br/>User message wrapper"]
        format_assistant["format_assistant<br/>Assistant message wrapper"]
        format_system["format_system<br/>System prompt wrapper"]
        format_function["format_function<br/>Function call wrapper"]
        format_observation["format_observation<br/>Tool result wrapper"]
        format_tools["format_tools<br/>Tool description"]
        format_prefix["format_prefix<br/>BOS/initial tokens"]
    end
    
    subgraph "Template Registry"
        TEMPLATES["TEMPLATES dict<br/>name -> Template"]
        get_template_and_fix_tokenizer["get_template_and_fix_tokenizer()"]
    end
    
    Template --> format_user
    Template --> format_assistant
    Template --> format_system
    Template --> format_function
    Template --> format_observation
    Template --> format_tools
    Template --> format_prefix
    
    Formatters --> StringFormatter
    Formatters --> FunctionFormatter
    Formatters --> ToolFormatter
    Formatters --> EmptyFormatter
    
    format_user --> StringFormatter
    format_assistant --> StringFormatter
    format_system --> StringFormatter
    
    TEMPLATES --> get_template_and_fix_tokenizer
```

**Template Class Architecture**

The `Template` class [src/llamafactory/data/template.py:41-58]() is the core abstraction that defines how messages are formatted for a specific model. Each template consists of:

1. **Role Formatters**: Define how to wrap each role's content using subclasses of `Formatter` [src/llamafactory/data/formatter.py:27-42]().
   - `format_user`: Wraps user messages
   - `format_assistant`: Wraps assistant responses
   - `format_system`: Wraps system prompts
   - `format_function`: Wraps function call outputs
   - `format_observation`: Wraps tool execution results
   - `format_tools`: Formats tool descriptions
   - `format_prefix`: Initial tokens (e.g., BOS token)

2. **Formatting Slots**: Each formatter contains slots with placeholders [src/llamafactory/data/formatter.py:28-29]().
   - String literals: `"### Instruction:\n"`
   - Content placeholder: `"{{content}}"` (replaced with actual text)
   - Special tokens: `{"eos_token"}`, `{"bos_token"}`
   - Token refs: `{"token": "<reserved_102>"}`

3. **Template Metadata**:
   - `default_system`: Default system prompt [src/llamafactory/data/template.py:49]()
   - `stop_words`: Additional stop tokens [src/llamafactory/data/template.py:50]()
   - `thought_words`: Delimiters for reasoning (e.g., ``) [src/llamafactory/data/template.py:51]()
   - `tool_call_words`: Delimiters for tool calls [src/llamafactory/data/template.py:52]()

**Encoding Process:**

```mermaid
sequenceDiagram
    participant Dataset
    participant Aligner as align_dataset [src/llamafactory/data/converter.py]
    participant Template as Template._encode [src/llamafactory/data/template.py]
    participant Tokenizer as tokenizer.encode
    participant Output as Token IDs

    Dataset->>Aligner: Raw data (Alpaca/ShareGPT)
    Aligner->>Template: Aligned messages list
    Note over Template: For each message
    Template->>Template: Select formatter by role
    Template->>Template: Apply slots with content
    Template->>Tokenizer: String elements
    Tokenizer->>Tokenizer: encode(text, add_special_tokens=False)
    Tokenizer->>Template: Token IDs
    Template->>Template: Add special token IDs
    Template->>Output: prompt_ids, response_ids
```

The `encode_oneturn()` method [src/llamafactory/data/template.py:60-74]() processes a single conversation turn by concatenating all but the last message as `prompt_ids`. The `encode_multiturn()` method [src/llamafactory/data/template.py:76-86]() processes multiple turns by pairing adjacent messages.

**Sources:** [src/llamafactory/data/template.py:41-170](), [src/llamafactory/data/formatter.py:27-160](), [src/llamafactory/data/data_utils.py:34]()

---

## Model-Template Mapping

Models are registered with templates in `src/llamafactory/extras/constants.py` using the `register_model_group` function [src/llamafactory/extras/constants.py:172-187]().

### Model Registration Architecture

```mermaid
graph LR
    subgraph "Model Registration [src/llamafactory/extras/constants.py]"
        register_model_group["register_model_group()"]
        SUPPORTED_MODELS["SUPPORTED_MODELS<br/>OrderedDict"]
        DEFAULT_TEMPLATE["DEFAULT_TEMPLATE<br/>defaultdict(str)"]
    end
    
    subgraph "Model Examples"
        Qwen["Qwen3-8B<br/>template: qwen3"]
        Llama["Llama-3-8B-Instruct<br/>template: llama3"]
        GLM["ChatGLM3-6B-Chat<br/>template: chatglm3"]
    end
    
    subgraph "Template Selection [src/llamafactory/data/template.py]"
        get_template_and_fix_tokenizer["get_template_and_fix_tokenizer()"]
    end
    
    register_model_group --> SUPPORTED_MODELS
    register_model_group --> DEFAULT_TEMPLATE
    
    Qwen --> DEFAULT_TEMPLATE
    Llama --> DEFAULT_TEMPLATE
    GLM --> DEFAULT_TEMPLATE
    
    DEFAULT_TEMPLATE --> get_template_and_fix_tokenizer
```

**Template Selection Logic:**
The `get_template_and_fix_tokenizer()` function [src/llamafactory/data/template.py:600-638]() selects templates using this priority:
1. **Explicit `template` argument**: Use `data_args.template` if specified.
2. **Model Default**: Look up `DEFAULT_TEMPLATE` based on the model name.
3. **Parse from tokenizer**: If tokenizer has `chat_template`, use it via `parse_template()` [src/llamafactory/data/template.py:603]().

**Sources:** [src/llamafactory/extras/constants.py:172-187](), [src/llamafactory/data/template.py:600-638]()

---

## Special Template Types

### ReasoningTemplate: Chain-of-Thought Handling
The `ReasoningTemplate` [src/llamafactory/data/template.py:404-459]() handles models with reasoning capabilities (e.g., DeepSeek-R1, Qwen3) by managing "thought" sections in responses.

**Behavior Modes (controlled by `enable_thinking` [src/llamafactory/hparams/data_args.py:124]):**

| Mode | `enable_thinking` | Thought Placement | Loss Computed |
|------|-------------------|-------------------|---------------|
| Slow Thinking | `True` (default) | Added to response | Yes |
| Fast Thinking | `False` | Added to prompt | No |

The template uses `thought_words` (e.g., ``) to identify reasoning content [src/llamafactory/data/template.py:105-107]().

**Sources:** [src/llamafactory/data/template.py:404-459](), [src/llamafactory/hparams/data_args.py:124-127](), [tests/data/test_template.py:133-153]()

### Tool Use Formatting
LlamaFactory provides tool use support via `ToolFormatter` [src/llamafactory/data/formatter.py:144-159]() and model-specific tool prompts in `src/llamafactory/data/tool_utils.py`.

**Tool Prompt Examples:**
- **Llama3**: `LLAMA3_TOOL_PROMPT` [src/llamafactory/data/tool_utils.py:58-63]()
- **Qwen**: `QWEN_TOOL_PROMPT` [src/llamafactory/data/tool_utils.py:80-86]()
- **GLM4**: `GLM4_TOOL_PROMPT` [src/llamafactory/data/tool_utils.py:41-44]()

The `FunctionFormatter` [src/llamafactory/data/formatter.py:91-141]() handles the transformation of JSON tool calls into model-specific string formats. It uses `get_tool_utils()` to retrieve the appropriate formatting logic for the selected `tool_format` [src/llamafactory/data/formatter.py:94]().

**Sources:** [src/llamafactory/data/formatter.py:91-159](), [src/llamafactory/data/tool_utils.py:31-121]()

---

## Summary Table of Template Parameters

These parameters are defined in `DataArguments` [src/llamafactory/hparams/data_args.py:23-146]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `template` | str | Identifier for the template to use (e.g., `llama3`, `qwen3`). |
| `cutoff_len` | int | Maximum sequence length for tokenization [src/llamafactory/hparams/data_args.py:46](). |
| `train_on_prompt` | bool | Whether to compute loss on the prompt [src/llamafactory/hparams/data_args.py:50](). |
| `mask_history` | bool | Whether to mask history and train on the last turn only [src/llamafactory/hparams/data_args.py:54](). |
| `enable_thinking` | bool | Enable/disable thinking mode for reasoning models [src/llamafactory/hparams/data_args.py:124](). |
| `tool_format` | str | Tool format to use for constructing function calling examples [src/llamafactory/hparams/data_args.py:116](). |

**Sources:** [src/llamafactory/hparams/data_args.py:23-146]()

---

# Page: Multimodal Data Processing

# Multimodal Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)

</details>



## Purpose and Scope

This document explains how LlamaFactory processes multimodal data (images, videos, and audio) for vision-language models (VLMs), audio-language models, and omni-modal architectures. The multimodal processing system detects media placeholders in text, regularizes media files to appropriate formats and sizes, and generates model-specific inputs for training and inference.

For dataset format specifications that include multimodal data, see [4.2 Dataset Formats and Templates](). For model-specific configuration of vision towers and projectors, see [5.5 Model Patching and Special Configurations](). For how multimodal data is batched during training, see [4.4 Data Collation and Batching]().

## System Overview

```mermaid
flowchart TD
    Messages["Messages with<br/>Placeholders"] --> Detect["MMPlugin.process_messages()<br/>Detect Placeholders"]
    MediaFiles["Media Files<br/>(images/videos/audios)"] --> Regular["_regularize_images()<br/>_regularize_videos()<br/>_regularize_audios()"]
    
    Detect --> Replace["Replace Placeholders<br/>with Tokens"]
    Regular --> Resize["Resize/Resample<br/>Convert Format"]
    
    Replace --> Tokenize["Tokenizer<br/>Encode Text"]
    Resize --> Process["Image/Video/Audio<br/>Processor"]
    
    Tokenize --> TokenIDs["Token IDs"]
    Process --> MMInputs["Multimodal Inputs<br/>(pixel_values, etc.)"]
    
    TokenIDs --> Collate["MultiModalDataCollatorForSeq2Seq"]
    MMInputs --> Collate
    
    Collate --> Batch["Training Batch<br/>with MM Inputs"]
    
    style Detect fill:#ffffff
    style Regular fill:#ffffff
    style Process fill:#ffffff
```

**Sources:** [src/llamafactory/data/mm_plugin.py:1-466](), [src/llamafactory/data/collator.py:137-145]()

The multimodal processing system operates through a plugin-based architecture where each `BasePlugin` implementation handles the specific requirements of different model families. The processing occurs in three main stages: placeholder detection and replacement, media regularization, and multimodal input generation.

## Media Placeholders

LlamaFactory uses three environment-configurable placeholder tokens to mark locations where media content should be inserted:

| Placeholder | Default Token | Environment Variable | Usage |
|------------|---------------|---------------------|--------|
| Image | `<image>` | `IMAGE_PLACEHOLDER` | Single image insertion |
| Video | `<video>` | `VIDEO_PLACEHOLDER` | Video or image sequence insertion |
| Audio | `<audio>` | `AUDIO_PLACEHOLDER` | Audio clip insertion |

**Sources:** [src/llamafactory/extras/constants.py:39](), [src/llamafactory/data/mm_plugin.py:39]()

These placeholders appear in dataset messages and are replaced with model-specific tokens during processing. For example:

```json
{
  "role": "user",
  "content": "<image>What is shown in this image?"
}
```

The `MMPlugin` validates that the number of placeholders matches the number of provided media files via `_validate_messages`:

**Sources:** [src/llamafactory/data/mm_plugin.py:192-219]()

## MMPlugin Architecture

```mermaid
classDiagram
    class MMPluginMixin {
        +str image_token
        +str video_token
        +str audio_token
        +bool expand_mm_tokens
        +_validate_input()
        +_validate_messages()
        +_preprocess_image()
        +_get_video_sample_indices()
        +_regularize_images()
        +_regularize_videos()
        +_regularize_audios()
        +_get_mm_inputs()
    }
    
    class BasePlugin {
        +process_messages()
        +process_token_ids()
        +get_mm_inputs()
    }
    
    class ErnieVLPlugin {
        +process_messages()
    }
    
    class Gemma3Plugin {
        +process_messages()
        +get_mm_inputs()
    }
    
    class LlavaPlugin {
        +process_messages()
    }
    
    class PaliGemmaPlugin {
        +process_token_ids()
        +get_mm_inputs()
    }
    
    class Qwen2VLPlugin {
        +process_messages()
    }
    
    class Qwen2OmniPlugin {
        +process_messages()
        +get_mm_inputs()
    }

    class Qwen3VLPlugin {
        +process_messages()
    }
    
    MMPluginMixin <|-- BasePlugin
    BasePlugin <|-- ErnieVLPlugin
    BasePlugin <|-- Gemma3Plugin
    BasePlugin <|-- LlavaPlugin
    BasePlugin <|-- PaliGemmaPlugin
    BasePlugin <|-- Qwen2VLPlugin
    BasePlugin <|-- Qwen2OmniPlugin
    BasePlugin <|-- Qwen3VLPlugin
```

**Sources:** [src/llamafactory/data/mm_plugin.py:141-466](), [src/llamafactory/data/mm_plugin.py:1008-1025]()

### Core Plugin Methods

Each plugin derived from `BasePlugin` implements three key methods:

1. **`process_messages(messages, images, videos, audios, processor)`** - Pre-processes messages before tokenization, replacing placeholders with model-specific tokens. [src/llamafactory/data/mm_plugin.py:413-432]()
2. **`process_token_ids(input_ids, labels, images, videos, audios, tokenizer, processor)`** - Post-processes token IDs after tokenization, potentially inserting image tokens or masking labels. [src/llamafactory/data/mm_plugin.py:434-451]()
3. **`get_mm_inputs(images, videos, audios, imglens, vidlens, audlens, batch_ids, processor)`** - Generates batched multimodal inputs (pixel values, attention masks, grid info, etc.). [src/llamafactory/data/mm_plugin.py:453-466]()

### Plugin Registration

Plugins are registered and retrieved using `get_mm_plugin()` based on the model name and required tokens:

**Sources:** [src/llamafactory/data/mm_plugin.py:23-38](), [tests/data/test_mm_plugin.py:23]()

## Media Regularization

### Image Regularization

The `_regularize_images()` method processes images to ensure they meet model requirements:

**Sources:** [src/llamafactory/data/mm_plugin.py:221-271]()

Key features:
- Accepts multiple input formats: file paths (str), binary streams, bytes, encoded dictionaries, or PIL Image objects. [src/llamafactory/data/mm_plugin.py:64]()
- Resizes images based on `image_max_pixels` and `image_min_pixels` from the processor config. [src/llamafactory/data/mm_plugin.py:255-265]()
- Maintains aspect ratio during resizing.
- Converts all images to RGB mode using `image.convert("RGB")`. [src/llamafactory/data/mm_plugin.py:268]()

### Video Regularization

The `_regularize_videos()` method handles video processing with two input modes:

**Sources:** [src/llamafactory/data/mm_plugin.py:273-302]()

1. **Nested Images Mode** - Video provided as a list of image objects (used for pre-extracted frames). [src/llamafactory/data/mm_plugin.py:135-138]()
2. **Video File Mode** - Video file processed using the PyAV library. [src/llamafactory/data/mm_plugin.py:48-50]()

For video files, frame sampling is controlled by `_get_video_sample_indices()`:

```python
sample_frames = max(1, math.floor(duration * video_fps))
sample_frames = min(total_frames, video_maxlen, sample_frames)
sample_indices = np.linspace(0, total_frames - 1, sample_frames).astype(int)
```

**Sources:** [src/llamafactory/data/mm_plugin.py:240-250]()

### Audio Regularization

The `_regularize_audios()` method processes audio inputs:

**Sources:** [src/llamafactory/data/mm_plugin.py:304-323]()

Processing steps:
1. Load audio using `torchaudio.load()`.
2. Convert stereo to mono if needed by averaging channels. [src/llamafactory/data/mm_plugin.py:315-316]()
3. Resample to target `sampling_rate` (default: 16000 Hz) using `torchaudio.transforms.Resample`. [src/llamafactory/data/mm_plugin.py:318-319]()
4. Convert to numpy array.

## Model-Specific Plugins

### Gemma3Plugin

Handles Gemma 3's vision input format with pan-and-scan cropping:

**Sources:** [src/llamafactory/data/mm_plugin.py:520-577]()

Key features:
- Replaces `<image>` with `⬖<image_soft_token>*N⬗` where N depends on image resolution. [src/llamafactory/data/mm_plugin.py:545-555]()
- Supports pan-and-scan cropping (`image_do_pan_and_scan=True`).
- Generates `token_type_ids` to mark image token positions using `_get_gemma3_token_type_ids()`. [src/llamafactory/data/mm_plugin.py:107-122]()

### Qwen2VLPlugin / Qwen3VLPlugin

Processes images/videos for Qwen2-VL and Qwen3-VL models with dynamic resolution:

**Sources:** [src/llamafactory/data/mm_plugin.py:768-874](), [src/llamafactory/data/mm_plugin.py:1008-1025]()

Key features:
- Replaces placeholders with `<|vision_start|><|image_pad|>*N<|vision_end|>` where N is computed from image dimensions via `_get_number_of_features`. [src/llamafactory/data/mm_plugin.py:796-805]()
- Computes `image_grid_thw` tensor containing (time, height, width) for each image/video. [src/llamafactory/data/mm_plugin.py:845-847]()
- `Qwen3VLPlugin` extends this logic for advanced video handling and frame sampling.

### PaliGemmaPlugin

Handles PaliGemma's unique prefix-based image encoding:

**Sources:** [src/llamafactory/data/mm_plugin.py:688-730]()

Key features:
- Removes `<image>` placeholder from messages as images are treated as prefix inputs. [src/llamafactory/data/mm_plugin.py:702-704]()
- Prepends image tokens to `input_ids` in `process_token_ids()`. [src/llamafactory/data/mm_plugin.py:714-716]()
- Masks image token positions in labels (sets to `IGNORE_INDEX`). [src/llamafactory/data/mm_plugin.py:717]()
- Generates `token_type_ids` using `_get_paligemma_token_type_ids()` to distinguish image tokens (0) from text tokens (1). [src/llamafactory/data/mm_plugin.py:90-104]()

### LlavaPlugin Family

Handles Llava-style models with varying image sequence lengths:

**Sources:** [src/llamafactory/data/mm_plugin.py:618-685]()

- **LlavaPlugin**: Base Llava models, replaces `<image>` with repeated image tokens. [src/llamafactory/data/mm_plugin.py:618-636]()
- **LlavaNextPlugin**: Llava 1.6+, dynamic image tokens based on resolution. [src/llamafactory/data/mm_plugin.py:638-662]()
- **LlavaNextVideoPlugin**: Video variant, processes video frames as a sequence of images. [src/llamafactory/data/mm_plugin.py:664-685]()

### Qwen2OmniPlugin

Handles Qwen2.5-Omni models with both vision and audio:

**Sources:** [src/llamafactory/data/mm_plugin.py:876-956]()

Key features:
- Processes both images and audio simultaneously. [src/llamafactory/data/mm_plugin.py:892-894]()
- Replaces `<audio>` with repeated `<audio>` tokens based on feature extraction length. [src/llamafactory/data/mm_plugin.py:910-918]()
- Generates `image_grid_thw` for vision and `input_features` for speech. [src/llamafactory/data/mm_plugin.py:948-952]()

### MllamaPlugin

Handles Meta's Mllama (Llama 3.2 Vision) models:

**Sources:** [src/llamafactory/data/mm_plugin.py:594-617]()

Key features:
- Replaces `<image>` with `<|image|>` (single token). [src/llamafactory/data/mm_plugin.py:605]()
- Generates complex cross-attention masks for vision-language interaction using `get_cross_attention_token_mask`. [src/llamafactory/data/mm_plugin.py:32-35]()
- Produces `aspect_ratio_ids`, `aspect_ratio_mask`, and `num_tiles`. [src/llamafactory/data/mm_plugin.py:614-616]()

## Multimodal Input Generation

The `_get_mm_inputs()` method generates model-ready tensors from regularized media:

**Sources:** [src/llamafactory/data/mm_plugin.py:325-409]()

### Common Output Formats

| Model Type | Key Tensors | Shape Description |
|-----------|-------------|-------------------|
| Llava | `pixel_values` | `(B, C, H, W)` - Standard batch of images |
| Qwen2-VL | `pixel_values`, `image_grid_thw` | Patches: `(num_patches, dim)`, Grid: `(num_images, 3)` |
| Mllama | `pixel_values`, `aspect_ratio_ids` | Tiled: `(B, max_images, max_tiles, C, H, W)` |
| Qwen2-Omni | `pixel_values`, `input_features` | Vision + Audio features |

**Sources:** [src/llamafactory/data/mm_plugin.py:330-405]()

## Integration with Data Collator

The `MultiModalDataCollatorForSeq2Seq` integrates multimodal inputs into training batches:

**Sources:** [src/llamafactory/data/collator.py:137-241]()

### MRope (Multimodal Rotary Position Embedding)

Models like Qwen2-VL require 3D position embeddings for multimodal content. The collator calls `_compute_rope_position_ids` using the model's `get_rope_index` function:

**Sources:** [src/llamafactory/data/collator.py:153-174](), [src/llamafactory/data/collator.py:185-226]()

## Visual Model Patching

The system patches VLMs before loading to handle architectural differences:

**Sources:** [src/llamafactory/model/model_utils/visual.py:162-172]()

- **`configure_visual_model`**: Sets `hidden_size` for DeepSpeed Zero3 compatibility and applies Yi-VL projector patches. [src/llamafactory/model/model_utils/visual.py:164-170]()
- **`autocast_projector_dtype`**: Casts projector outputs to the compute dtype (e.g., BF16) when fine-tuning quantized VLMs via a forward hook. [src/llamafactory/model/model_utils/visual.py:139-160]()
- **`get_forbidden_modules`**: Automatically identifies and freezes vision towers and language models during freeze-tuning based on the `model_type`. [src/llamafactory/model/model_utils/visual.py:173-200]()

**Sources:** [src/llamafactory/model/patcher.py:37](), [src/llamafactory/model/loader.py:178]()

---

# Page: Data Collation and Batching

# Data Collation and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



## Purpose and Scope

Data collation is the final stage of the data pipeline that transforms preprocessed individual examples into batched tensors ready for training. This document covers the collator implementations, sequence packing with block-diagonal attention masks, multimodal input batching, and padding strategies.

For information about data loading and preprocessing before collation, see [Dataset Loading and Sources](4.1) and [Multimodal Data Processing](4.3). For information about dataset formats and tokenization, see [Dataset Formats and Templates](4.2).

---

## Collation Pipeline Overview

The collation process transforms a list of preprocessed examples into a dictionary of batched tensors. The pipeline handles:

1.  **Standard text fields** (`input_ids`, `labels`, `attention_mask`)
2.  **Multimodal inputs** (images, videos, audios)
3.  **Special model requirements** (position IDs, RoPE deltas, token type IDs)
4.  **Sequence packing** (optional, with block-diagonal attention)

### Collation Flow Diagram

```mermaid
flowchart TD
    Input["List of Examples<br/>(preprocessed)"]
    Extract["Extract Multimodal Data<br/>(images, videos, audios)"]
    FakeInputs["Generate Fake Inputs<br/>(for Zero3/FSDP)"]
    MMInputs["Process MM Inputs<br/>mm_plugin.get_mm_inputs()"]
    Padding["Pad Text Fields<br/>DataCollatorForSeq2Seq.__call__()"]
    PositionIDs["Compute Position IDs<br/>(via get_rope_func)"]
    AttentionMask["Prepare 4D Attention Mask<br/>(if packing enabled)"]
    Output["Batched Tensors<br/>(ready for model)"]
    
    Input --> Extract
    Extract --> FakeInputs
    FakeInputs --> MMInputs
    MMInputs --> Padding
    Padding --> PositionIDs
    PositionIDs --> AttentionMask
    AttentionMask --> Output
```

**Pipeline Flow**

| Stage | Input | Output | Key Operations |
| :--- | :--- | :--- | :--- |
| Extract MM Data | List of dicts | Flat lists: `batch_images`, `batch_videos`, `batch_audios` | Extract and flatten multimodal data [src/llamafactory/data/collator.py:108-122]() |
| Fake Inputs | Empty MM lists | Fake inputs to prevent hanging | Generate dummy image/audio for Zero3/FSDP [src/llamafactory/data/collator.py:123-167]() |
| MM Processing | Flat MM lists + processor | `pixel_values`, `image_grid_thw`, etc. | Call `mm_plugin.get_mm_inputs()` [src/llamafactory/data/collator.py:168-177]() |
| Padding | Token lists | Padded tensors | Apply `DataCollatorForSeq2Seq` logic [src/llamafactory/data/collator.py:183-184]() |
| Position IDs | `input_ids` + grid info | `position_ids`, `rope_deltas` | Compute for MRoPE models [src/llamafactory/data/collator.py:185-226]() |
| 4D Attention | 2D attention mask | 4D attention mask | Convert to block-diagonal form [src/llamafactory/data/collator.py:93-133]() |

Sources: [src/llamafactory/data/collator.py:93-241]()

---

## Core Collator Classes

### MultiModalDataCollatorForSeq2Seq

The base collator that extends Transformers' `DataCollatorForSeq2Seq` to support multimodal inputs. It handles images, videos, and audios alongside text.

```mermaid
classDiagram
    class DataCollatorForSeq2Seq {
        <<transformers>>
        +tokenizer
        +model
        +padding
        +__call__(features)
    }
    
    class MultiModalDataCollatorForSeq2Seq {
        +template: Template
        +processor: ProcessorMixin
        +get_rope_func: Callable
        +__post_init__()
        +__call__(features) dict
    }
    
    class SFTDataCollatorWith4DAttentionMask {
        +block_diag_attn: bool
        +attn_implementation: str
        +compute_dtype: torch.dtype
        +__call__(features) dict
    }
    
    class PairwiseDataCollatorWithPadding {
        +__call__(features) dict
    }
    
    class KTODataCollatorWithPadding {
        +__call__(features) dict
    }
    
    DataCollatorForSeq2Seq <|-- MultiModalDataCollatorForSeq2Seq
    MultiModalDataCollatorForSeq2Seq <|-- SFTDataCollatorWith4DAttentionMask
    MultiModalDataCollatorForSeq2Seq <|-- PairwiseDataCollatorWithPadding
    MultiModalDataCollatorForSeq2Seq <|-- KTODataCollatorWithPadding
```

**Key Responsibilities:**

1.  **Extract multimodal data** from features [src/llamafactory/data/collator.py:108-122]().
2.  **Handle distributed training edge cases** (fake inputs for Zero3/FSDP) [src/llamafactory/data/collator.py:123-167]().
3.  **Process multimodal inputs** via `mm_plugin.get_mm_inputs()` [src/llamafactory/data/collator.py:168-177]().
4.  **Compute position IDs** for MRoPE models (Qwen2-VL, GLM-4V, Qwen2.5-VL, etc.) [src/llamafactory/data/collator.py:185-226]().
5.  **Pad cross-attention masks** for Mllama [src/llamafactory/data/collator.py:228-233]().

Sources: [src/llamafactory/data/collator.py:137-242]()

### SFTDataCollatorWith4DAttentionMask

Extends `MultiModalDataCollatorForSeq2Seq` to support 4D attention masks for sequence packing. When `block_diag_attn=True` and attention implementation is not Flash Attention 2, it converts 2D attention masks to 4D block-diagonal form [src/llamafactory/data/collator.py:244-262]().

### PairwiseDataCollatorWithPadding

Used for preference learning algorithms (DPO, ORPO, SimPO) that require paired chosen/rejected responses. It duplicates features to create 2n examples where the first n are chosen and the last n are rejected [src/llamafactory/data/collator.py:264-288]().

### KTODataCollatorWithPadding

Used for KTO (Kahneman-Tversky Optimization) training. It creates separate batches for target and KL inputs, then combines them, including `kto_tags` to indicate desirable/undesirable outcomes [src/llamafactory/data/collator.py:290-332]().

---

## Sequence Packing and 4D Attention

Sequence packing concatenates multiple examples into a single sequence to improve GPU utilization. To prevent attention leakage between examples, a 4D block-diagonal attention mask is used.

### 4D Attention Mask Format

The `prepare_4d_attention_mask` function converts a 2D mask containing sequence indices into a 4D causal block-diagonal mask [src/llamafactory/data/collator.py:93-133]().

**Input 2D mask (with indices):**
`[[1, 1, 2, 2, 2, 0]]` (1s represent sequence A, 2s represent sequence B, 0 is padding).

**Logic:**
- Tokens attend to others with the same index (`indices == indices_t`) [src/llamafactory/data/collator.py:130]().
- Tokens attend to non-padding positions (`non_padding_mask`) [src/llamafactory/data/collator.py:124-126]().
- Tokens follow causal masking (`tril_mask`) [src/llamafactory/data/collator.py:129-130]().

### Packing Utilities

`src/llamafactory/model/model_utils/packing.py` provides helpers for handling packed sequences:
- `get_seqlens_in_batch`: Extracts individual sequence lengths from a packed 2D mask [src/llamafactory/model/model_utils/packing.py:50-73]().
- `get_unpad_data`: Prepares indices and cumulative sequence lengths (`cu_seqlens`) for Flash Attention varlen kernels [src/llamafactory/model/model_utils/packing.py:76-102]().

Sources: [src/llamafactory/data/collator.py:93-133](), [src/llamafactory/model/model_utils/packing.py:50-103]()

---

## Multimodal Batch Preparation

### MRoPE Position IDs

Models like Qwen2-VL use Multi-dimensional RoPE. The collator computes these via `get_rope_func` (extracted from the model) [src/llamafactory/data/collator.py:153-158](). This function uses `image_grid_thw` and `video_grid_thw` to determine spatial and temporal indices [src/llamafactory/data/collator.py:162-167]().

### Token Type IDs

Specific plugins generate `token_type_ids` to help the model distinguish modalities:
- **PaliGemma**: Uses 0 for image tokens and 1 for text [src/llamafactory/data/mm_plugin.py:89-103]().
- **Gemma3**: Uses 1 for image tokens and 0 for text [src/llamafactory/data/mm_plugin.py:106-121]().

### Neat Packing for Multimodal

When packing multimodal data, `_slice_mm_inputs_for_sample` is used to correctly slice `image_grid_thw` and `video_grid_thw` for individual sub-sequences within a packed batch [src/llamafactory/data/collator.py:43-90]().

Sources: [src/llamafactory/data/collator.py:43-90](), [src/llamafactory/data/mm_plugin.py:89-121]()

---

## Batch Structure and Code Association

The following diagram bridges the high-level batch concepts with the specific code entities responsible for their creation.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Sample["Data Sample<br/>(Text + Image)"]
    end

    subgraph "Code Entity Space (llamafactory)"
        Collator["MultiModalDataCollatorForSeq2Seq<br/>[src/llamafactory/data/collator.py]"]
        Plugin["BasePlugin / Qwen2VLPlugin<br/>[src/llamafactory/data/mm_plugin.py]"]
        Template["Template<br/>[src/llamafactory/data/template.py]"]
    end

    subgraph "Batch Tensors"
        IDs["input_ids"]
        Mask["attention_mask / 4d_mask"]
        Pixel["pixel_values"]
        Grid["image_grid_thw"]
        Pos["position_ids (MRoPE)"]
    end

    Sample --> Template
    Template --> Collator
    Collator --> Plugin
    Plugin -- "get_mm_inputs()" --> Pixel
    Plugin -- "get_mm_inputs()" --> Grid
    Collator -- "prepare_4d_attention_mask()" --> Mask
    Collator -- "get_rope_func()" --> Pos
    Collator -- "DataCollatorForSeq2Seq" --> IDs
```

Sources: [src/llamafactory/data/collator.py:137-242](), [src/llamafactory/data/mm_plugin.py:23-1386]()

---

## Distributed Training Considerations

### Fake Inputs (Hanging Prevention)

In DeepSpeed Zero3 or FSDP, all ranks must participate in the same communication collectives. If one rank has no multimodal data while others do, the `processor` call might diverge. The collator detects empty multimodal batches and injects a "fake" image (usually a 64x64 white square) into the first sample of the batch [src/llamafactory/data/collator.py:123-167](). These fake tokens are assigned `IGNORE_INDEX` in the labels to ensure they do not contribute to the loss [src/llamafactory/data/collator.py:165]().

### Projector Casting

For quantized VLMs, `autocast_projector_dtype` is used to ensure the multimodal projector outputs are cast to the correct compute precision (e.g., BF16) before being passed to the language model, preventing precision mismatch errors [src/llamafactory/model/model_utils/visual.py:139-160]().

Sources: [src/llamafactory/data/collator.py:123-167](), [src/llamafactory/model/model_utils/visual.py:139-160]()

---

# Page: Model Loading and Configuration

# Model Loading and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



This document describes the model loading and configuration system in LlamaFactory. It covers the complete pipeline from loading pretrained models from various hubs through configuration patching, adapter initialization, quantization setup, and attention mechanism configuration. The system is designed to support 100+ model architectures with flexible adapter methods, quantization options, and optimization techniques.

For information about training-specific configurations, see [Training System](#6). For inference engine backends, see [Inference Engines](#7.1). For dataset and data processing configuration, see [Data Pipeline](#4).

---

## System Architecture

The model loading system follows a sequential pipeline that transforms a model from its pretrained state into a training- or inference-ready state. The following diagram shows the high-level flow:

```mermaid
flowchart TD
    Start["User Specifies<br/>ModelArguments"]
    
    Start --> GetKwargs["_get_init_kwargs()<br/>loader.py:56-68"]
    GetKwargs --> LoadTokenizer["load_tokenizer()<br/>loader.py:71-122"]
    GetKwargs --> LoadConfig["load_config()<br/>loader.py:125-128"]
    
    LoadTokenizer --> PatchTokenizer["patch_tokenizer()<br/>patcher.py:39"]
    LoadTokenizer --> LoadProcessor["AutoProcessor.from_pretrained<br/>loader.py:98-111"]
    LoadProcessor --> PatchProcessor["patch_processor()<br/>patcher.py:39"]
    
    LoadConfig --> PatchConfig["patch_config()<br/>patcher.py:39"]
    
    PatchConfig --> ConfigureAttn["configure_attn_implementation()<br/>attention.py:31"]
    PatchConfig --> ConfigureQuant["configure_quantization()<br/>quantization.py:82"]
    PatchConfig --> ConfigureMoe["configure_moe()<br/>moe.py:160"]
    PatchConfig --> ApplyLiger["apply_liger_kernel()<br/>liger_kernel.py:31"]
    
    PatchConfig --> LoadModel["load_model()<br/>loader.py:131-188"]
    
    LoadModel --> CheckUnsloth{use_unsloth?}
    CheckUnsloth -->|Yes| UnslothLoad["load_unsloth_pretrained_model()<br/>unsloth.py:51"]
    CheckUnsloth -->|No| CheckMoD{mixture_of_depths?}
    CheckMoD -->|load| MoDLoad["load_mod_pretrained_model()<br/>mod.py"]
    CheckMoD -->|No| AutoLoad["AutoModelForCausalLM<br/>.from_pretrained()"]
    
    UnslothLoad --> PatchModel
    MoDLoad --> PatchModel
    AutoLoad --> PatchModel["patch_model()<br/>patcher.py:39"]
    
    PatchModel --> InitAdapter["init_adapter()<br/>adapter.py:214"]
    
    InitAdapter --> CheckFinetuning{finetuning_type?}
    CheckFinetuning -->|full| SetupFull["_setup_full_tuning()"]
    CheckFinetuning -->|freeze| SetupFreeze["_setup_freeze_tuning()"]
    CheckFinetuning -->|lora/oft| SetupLora["_setup_lora_tuning()"]
    
    SetupLora --> CheckAdapterPath{adapter_name_or_path?}
    CheckAdapterPath -->|Yes| LoadAdapter["PeftModel.from_pretrained()"]
    CheckAdapterPath -->|No| CreateAdapter["get_peft_model()"]
    
    LoadAdapter --> FinalModel["PreTrainedModel<br/>(ready for training/inference)"]
    CreateAdapter --> FinalModel
    SetupFull --> FinalModel
    SetupFreeze --> FinalModel
```

**Sources:** [src/llamafactory/model/loader.py:131-188](), [src/llamafactory/model/patcher.py:1-40](), [src/llamafactory/model/adapter.py:214-239]()

---

## Core Components

### ModelArguments and Configuration

The system uses a centralized `ModelArguments` class that aggregates all model-related configuration. It inherits from `BaseModelArguments` and incorporates parameters for quantization, attention, and specialized kernels.

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +adapter_name_or_path: str
        +quantization_bit: int
        +flash_attn: AttentionFunction
        +rope_scaling: RopeScaling
        +use_unsloth: bool
        +enable_liger_kernel: bool
        +mixture_of_depths: str
        +moe_aux_loss_coef: float
    }
    
    class BaseModelArguments {
        +cache_dir: str
        +use_fast_tokenizer: bool
        +resize_vocab: bool
        +add_tokens: str
        +add_special_tokens: str
        +new_special_tokens_config: str
        +init_special_tokens: str
        +model_revision: str
        +low_cpu_mem_usage: bool
        +trust_remote_code: bool
    }
    
    ModelArguments --|> BaseModelArguments
```

**Sources:** [src/llamafactory/hparams/model_args.py:35-182]()

The `load_tokenizer()` function returns a `TokenizerModule` TypedDict containing the tokenizer and an optional multimodal processor:

| Field | Type | Description |
|-------|------|-------------|
| `tokenizer` | `PreTrainedTokenizer` | Main tokenizer loaded via `AutoTokenizer` [src/llamafactory/model/loader.py:78-91]() |
| `processor` | `ProcessorMixin \| None` | Optional processor for multimodal models [src/llamafactory/model/loader.py:98-111]() |

**Sources:** [src/llamafactory/model/loader.py:51-122]()

---

## Model Loading Pipeline

### Hub Selection and Model Retrieval

LlamaFactory supports loading models from multiple hubs. The `try_download_model_from_other_hub()` function is called within `_get_init_kwargs()` to handle hub-specific logic.

| Hub | Configuration | Behavior |
|-----|---------------|----------|
| Hugging Face | Default | Standard `huggingface.co` access |
| ModelScope | `USE_MODELSCOPE_HUB=1` | Downloads from `modelscope.cn` |
| OpenMind | `USE_OPENMIND_HUB=1` | Downloads from `openmind.cn` |

**Sources:** [src/llamafactory/model/loader.py:56-68](), [src/llamafactory/extras/misc.py:31]()

### Tokenizer and Processor Patching

After loading, the system applies patches to ensure compatibility:
1. **Tokenizer Patching**: `patch_tokenizer()` adjusts padding sides and handles special token initialization [src/llamafactory/model/loader.py:95]().
2. **Processor Patching**: `patch_processor()` configures multimodal settings for models like LLaVA or Qwen-VL [src/llamafactory/model/loader.py:120]().

**Sources:** [src/llamafactory/model/loader.py:71-122](), [src/llamafactory/model/patcher.py:39]()

### Model Loading Pipeline Details
For details, see [Model Loading Pipeline](#5.1).

---

## Specialized Configuration Systems

### Attention Mechanisms
The `configure_attn_implementation()` function maps the user's `flash_attn` argument to the underlying `transformers` implementation. It handles special cases like `gpt_oss` which uses FlashAttention-3.

| `flash_attn` Value | Internal Implementation |
|-------------------|-------------------------|
| `DISABLED` | `eager` |
| `SDPA` | `sdpa` |
| `FA2` | `flash_attention_2` |
| `FA3` | `vllm-flash-attn3` (gpt-oss) |

For details, see [Attention Mechanisms and Optimizations](#5.4).

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-101]()

### Quantization and Precision
The system supports on-the-fly quantization (BitsAndBytes) and loading pre-quantized models (GPTQ, AWQ, AQLM). The `configure_quantization()` function handles the configuration setup before the model is instantiated.

For details, see [Quantization and Precision](#5.3).

**Sources:** [src/llamafactory/model/model_utils/quantization.py:82-164]()

### Adapter System (LoRA/QLoRA/OFT)
Adapters are initialized via `init_adapter()`. This system handles the logic for creating new adapters, resuming from existing ones, or merging adapters for inference.

For details, see [Adapter System (LoRA/QLoRA/OFT)](#5.2).

**Sources:** [src/llamafactory/model/adapter.py:214-239]()

---

## Model Patching and Special Configurations

LlamaFactory applies extensive monkey-patching to support advanced features and fix model-specific issues:
- **MoE Configuration**: `configure_moe()` sets auxiliary loss coefficients and router outputs [src/llamafactory/model/model_utils/moe.py:160]().
- **DeepSpeed ZeRO-3**: `add_z3_leaf_module()` marks MoE blocks as leaf modules to optimize partitioning [src/llamafactory/model/model_utils/moe.py:43]().
- **Liger Kernel**: `apply_liger_kernel()` replaces standard layers with high-performance kernels for supported architectures [src/llamafactory/model/model_utils/liger_kernel.py:31]().
- **Qwen3/Qwen3.5 Patches**: Specific patches for NPU compatibility and packing-sequence forwarding [src/llamafactory/model/patcher.py:53-166]().

For details, see [Model Patching and Special Configurations](#5.5).

**Sources:** [src/llamafactory/model/patcher.py:1-214](), [src/llamafactory/model/model_utils/moe.py:43-158](), [src/llamafactory/model/model_utils/liger_kernel.py:31-110]()

---

# Page: Model Loading Pipeline

# Model Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



## Purpose and Scope

This document describes the model loading pipeline in LlamaFactory, which transforms model identifiers and configuration arguments into fully initialized, trainable or inference-ready models. The pipeline handles hub selection, model downloading, configuration patching, quantization setup, and adapter initialization.

For information about specific adapter types (LoRA, QLoRA, OFT) and their configurations, see [Adapter System (LoRA/QLoRA/OFT)](#5.2). For quantization methods and precision modes, see [Quantization and Precision](#5.3). For attention mechanism configurations, see [Attention Mechanisms and Optimizations](#5.4). For model-specific patches and configurations, see [Model Patching and Special Configurations](#5.5).

---

## High-Level Pipeline Overview

The model loading pipeline consists of six main stages executed sequentially:

```mermaid
flowchart TD
    Start["User Input:<br/>ModelArguments"] --> InitKwargs["_get_init_kwargs()<br/>Prepare initialization parameters"]
    InitKwargs --> HubSelection["try_download_model_from_other_hub()<br/>Hub selection and download"]
    HubSelection --> LoadTokenizer["load_tokenizer()<br/>Load tokenizer + processor"]
    LoadTokenizer --> LoadConfig["load_config()<br/>Load model configuration"]
    LoadConfig --> PatchConfig["patch_config()<br/>Apply config patches"]
    PatchConfig --> LoadBase["Load Base Model<br/>AutoModel.from_pretrained()"]
    LoadBase --> PatchModel["patch_model()<br/>Apply model patches"]
    PatchModel --> InitAdapter["init_adapter()<br/>Initialize adapters"]
    InitAdapter --> End["Configured Model"]
    
    LoadBase --> |"Unsloth"|UnslothLoad["load_unsloth_pretrained_model()"]
    LoadBase --> |"MoD Load"|ModLoad["load_mod_pretrained_model()"]
    LoadBase --> |"MoD Convert"|ModConvert["convert_pretrained_model_to_mod()"]
    
    UnslothLoad --> PatchModel
    ModLoad --> PatchModel
    ModConvert --> PatchModel
```

**Sources:** [src/llamafactory/model/loader.py:131-238]()

---

## Initialization Arguments Preparation

### Function: `_get_init_kwargs()`

The `_get_init_kwargs()` function prepares the standard initialization parameters used across all loading operations. It performs hub-specific model path resolution and returns a dictionary of common arguments.

```mermaid
flowchart LR
    Input["ModelArguments"] --> Skip["skip_check_imports()<br/>Disable flash attention<br/>import checks"]
    Skip --> Hub["try_download_model_from_other_hub()<br/>Resolve model path"]
    Hub --> Build["Build kwargs dict"]
    Build --> Output["Init kwargs:<br/>trust_remote_code<br/>cache_dir<br/>revision<br/>token"]
```

**Key Parameters:**
| Parameter | Source | Description |
|-----------|--------|-------------|
| `trust_remote_code` | `model_args.trust_remote_code` | Whether to execute custom model code |
| `cache_dir` | `model_args.cache_dir` | Directory for cached downloads |
| `revision` | `model_args.model_revision` | Git branch/tag/commit to use |
| `token` | `model_args.hf_hub_token` | HuggingFace Hub authentication token |

**Sources:** [src/llamafactory/model/loader.py:56-68](), [src/llamafactory/extras/misc.py:248-251]()

---

## Hub Selection and Model Download

### Function: `try_download_model_from_other_hub()`

LlamaFactory supports three model hubs: HuggingFace, ModelScope (China), and OpenMind (China). The hub is selected via environment variables and models are downloaded if not locally available.

```mermaid
flowchart TD
    Start["model_args.model_name_or_path"] --> CheckEnv{Check Environment}
    CheckEnv --> |"USE_MODELSCOPE_HUB=1"|MS["ModelScope Hub"]
    CheckEnv --> |"USE_OPENMIND_HUB=1"|OM["OpenMind Hub"]
    CheckEnv --> |"Default"|HF["HuggingFace Hub"]
    CheckEnv --> |"Local path exists"|Return["Return path as-is"]
    
    MS --> MSCheck["Check modelscope>=1.14.0"]
    MSCheck --> MSAuth{ms_hub_token?}
    MSAuth --> |Yes|MSLogin["HubApi.login()"]
    MSAuth --> |No|MSDownload
    MSLogin --> MSDownload["snapshot_download()<br/>with file lock"]
    MSDownload --> MSPath["Return local cache path"]
    
    OM --> OMCheck["Check openmind>=0.8.0"]
    OMCheck --> OMDownload["snapshot_download()<br/>with file lock"]
    OMDownload --> OMPath["Return local cache path"]
    
    HF --> Return
```

**Hub Selection Logic:**
- `use_modelscope()`: Returns `True` if `USE_MODELSCOPE_HUB` environment variable is enabled.
- `use_openmind()`: Returns `True` if `USE_OPENMIND_HUB` environment variable is enabled.
- Default: HuggingFace Hub (handled by `transformers`).

**Sources:** [src/llamafactory/extras/misc.py:267-310](), [src/llamafactory/model/loader.py:61-62]()

---

## Tokenizer and Processor Loading

### Function: `load_tokenizer()`

The tokenizer loading process attempts fast tokenizer first, falls back to slow tokenizer if needed, and optionally loads a processor for multimodal models.

```mermaid
flowchart TD
    Start["load_tokenizer()"] --> GetKwargs["_get_init_kwargs()"]
    GetKwargs --> TryFast["AutoTokenizer.from_pretrained()<br/>use_fast=model_args.use_fast_tokenizer<br/>padding_side='right'"]
    TryFast --> |ValueError|TryAgain["Retry with opposite<br/>use_fast setting"]
    TryFast --> |Exception|Error["Raise OSError"]
    TryAgain --> PatchTok["patch_tokenizer()<br/>Fix padding, extend vocab"]
    TryFast --> |Success|PatchTok
    
    PatchTok --> TryProc["AutoProcessor.from_pretrained()"]
    TryProc --> |Success|CheckProc{"Is actual Processor?"}
    TryProc --> |Exception|NoProc["processor = None"]
    CheckProc --> |"Yes"|PatchProc["patch_processor()<br/>Set image/video/audio params"]
    CheckProc --> |"No"|NoProc
    PatchProc --> Return["Return {tokenizer, processor}"]
    NoProc --> Return
```

**Tokenizer Patching:** The `patch_tokenizer()` function modifies the loaded tokenizer, including vocabulary resizing and special token handling based on `model_args.add_tokens` and `model_args.add_special_tokens`.

**Sources:** [src/llamafactory/model/loader.py:71-122](), [src/llamafactory/model/loader.py:125-128]()

---

## Configuration Loading and Patching

### Function: `load_config()` and `patch_config()`

Model configuration loading is a two-step process: load the base config, then apply extensive patches based on `ModelArguments`.

```mermaid
flowchart TD
    Start["load_config()"] --> AutoConfig["AutoConfig.from_pretrained()"]
    AutoConfig --> PatchConfig["patch_config()"]
    
    PatchConfig --> InferDtype["Infer compute_dtype<br/>Priority: bf16 > fp16 > fp32"]
    InferDtype --> ConfigAttn["configure_attn_implementation()<br/>Set flash_attn/sdpa"]
    ConfigAttn --> ConfigRope["configure_rope()<br/>Apply RoPE scaling"]
    ConfigRope --> ConfigLongLora["configure_longlora()<br/>Enable shift attention"]
    ConfigLongLora --> ConfigQuant["configure_quantization()<br/>Setup quantization"]
    ConfigQuant --> ConfigMoe["configure_moe()<br/>Configure MoE settings"]
    ConfigMoe --> ConfigVisual["configure_visual_model()<br/>Setup vision encoders"]
    ConfigVisual --> ConfigPacking["configure_packing()<br/>Setup sequence packing"]
    ConfigPacking --> ConfigKV["configure_kv_cache()<br/>Configure KV cache"]
    ConfigKV --> ModelSpecific["Model-specific patches<br/>Qwen, InternVL, etc."]
```

### Key Configuration Patches

**Compute Dtype Inference:**
The `patch_config` function determines the `compute_dtype` using `infer_optim_dtype` if the user has not explicitly set `model_args.infer_dtype`.

**Model-Specific Patches:**
The `patch_config` function handles special logic for various model families:
- **Qwen:** Configures `use_flash_attn` and precision flags.
- **Qwen Omni:** Applies MoE sparse block patches via `patch_qwen3_omni_moe_thinker_text_sparse_moe_block` [src/llamafactory/model/patcher.py:53-61]().
- **InternVL/LLaVA:** Validates that models are in HF-compatible formats.

**Sources:** [src/llamafactory/model/loader.py:125-128](), [src/llamafactory/model/patcher.py:53-61](), [src/llamafactory/model/patcher.py:106-166]()

---

## Base Model Loading

### Function: `load_model()`

The base model loading logic branches based on special loading modes (Unsloth, MoD) before falling back to standard `AutoModel` loading.

```mermaid
flowchart TD
    Start["load_model()"] --> GetInit["_get_init_kwargs()"]
    GetInit --> LoadConf["load_config()"]
    LoadConf --> PatchConf["patch_config()"]
    PatchConf --> ApplyLiger["apply_liger_kernel()<br/>Enable Liger kernel if needed"]
    
    ApplyLiger --> CheckUnsloth{use_unsloth?}
    CheckUnsloth --> |"Yes (training)"|LoadUnsloth["load_unsloth_pretrained_model()"]
    CheckUnsloth --> |"Yes (inference)"|LazyLoad["Set lazy_load=True"]
    
    CheckUnsloth --> |No|CheckMoD{mixture_of_depths?}
    CheckMoD --> |"load"|LoadMoD["load_mod_pretrained_model()"]
    CheckMoD --> |"convert"|ConvertMoD["Load standard<br/>then convert_pretrained_model_to_mod()"]
    CheckMoD --> |No|SelectAuto["Select AutoModel class"]
    
    SelectAuto --> CheckConfig{Config type?}
    CheckConfig --> |"ImageTextToText"|UseIMG["AutoModelForImageTextToText"]
    CheckConfig --> |"Seq2Seq"|UseS2S["AutoModelForSeq2SeqLM"]
    CheckConfig --> |"TextToWaveform"|UseTTW["AutoModelForTextToWaveform"]
    CheckConfig --> |"Default"|UseCLM["AutoModelForCausalLM"]
    
    UseIMG --> CheckScratch{train_from_scratch?}
    CheckScratch --> |Yes|FromConfig["AutoModel.from_config()"]
    CheckScratch --> |No|FromPretrained["AutoModel.from_pretrained()"]
    
    FromPretrained --> CheckQwen{"Qwen2.5/3 Omni?"}
    CheckQwen --> |Yes|ExtractThinker["model = model.thinker"]
    CheckQwen --> |No|StandardModel["model"]
    
    StandardModel --> PatchMdl["patch_model()"]
```

**Auto Model Class Selection:**
The system selects the appropriate `AutoModel` class based on the model's configuration:
- `AutoModelForImageTextToText`: Vision-language models.
- `AutoModelForSeq2SeqLM`: Audio-text or encoder-decoder models.
- `AutoModelForTextToWaveform`: Specialized audio generation models (e.g., Qwen Omni) [src/llamafactory/model/loader.py:163-164]().
- `AutoModelForCausalLM`: Standard text generation models.

**Sources:** [src/llamafactory/model/loader.py:131-188]()

---

## Model Patching

### Function: `patch_model()`

After loading the base model, `patch_model()` applies runtime modifications to ensure correct behavior during training or inference.

```mermaid
flowchart TD
    Start["patch_model()"] --> FixGen["Fix generation_config"]
    FixGen --> CheckVH{add_valuehead?}
    
    CheckVH --> |Yes|PrepVH["prepare_valuehead_model()<br/>Add value head for PPO"]
    CheckVH --> |No|CheckResize{resize_vocab?}
    
    CheckResize --> |Yes|ResizeEmbed["resize_embedding_layer()<br/>Expand embeddings"]
    CheckResize --> |No|CheckTrain{is_trainable?}
    
    CheckTrain --> |Yes|PrepTrain["prepare_model_for_training()"]
    PrepTrain --> AutocastProj["autocast_projector_dtype()"]
    AutocastProj --> AddZ3["add_z3_leaf_module()"]
    
    AddZ3 --> PrintAttn["print_attn_implementation()"]
```

### Key Model Patches

- **Qwen 3.5 NPU/GPU Patching:** Specialized patches for Qwen 3.5 architectures to support packing-sequence forwarding. On NPU, it replaces `chunk_gated_delta_rule` with an NPU-compatible implementation [src/llamafactory/model/patcher.py:88-140]().
- **Value Head Preparation:** Adds a value head layer for reinforcement learning (PPO) training via `prepare_valuehead_model` [src/llamafactory/model/patcher.py:36]().
- **Embedding Resizing:** Calls `resize_embedding_layer` to expand dimensions when tokens are added [src/llamafactory/model/model_utils/embedding.py:30]().
- **Training Preparation:** `prepare_model_for_training` enables gradient checkpointing and applies optimizations like Liger kernel [src/llamafactory/model/model_utils/checkpointing.py:29]().

**Sources:** [src/llamafactory/model/patcher.py:88-140](), [src/llamafactory/model/patcher.py:168-214](), [src/llamafactory/model/loader.py:180-181]()

---

## Adapter Initialization

### Function: `init_adapter()`

The final stage initializes parameter-efficient fine-tuning (PEFT) adapters or configures full/freeze tuning.

```mermaid
flowchart TD
    Start["init_adapter()"] --> CheckMethod{finetuning_type?}
    
    CheckMethod --> |"lora/oft"|SetupLora["_setup_lora_tuning()"]
    CheckMethod --> |"full"|SetupFull["_setup_full_tuning()"]
    CheckMethod --> |"freeze"|SetupFreeze["_setup_freeze_tuning()"]
    
    SetupFull --> ReturnModel["Return model"]
    SetupFreeze --> ReturnModel
    SetupLora --> ReturnModel
```

**Trainable Parameter Casting:**
The `init_adapter` function determines if trainable parameters should be cast to FP32 based on the training precision (e.g., BF16, quantization, or DeepSpeed ZeRO-3).

**Sources:** [src/llamafactory/model/adapter.py:321-366]()

---

## Complete Pipeline Code Flow

This diagram shows the complete function call hierarchy with actual function names from the codebase:

```mermaid
flowchart TD
    Entry["load_model()"] --> GetInit["_get_init_kwargs()"]
    GetInit --> Hub["try_download_model_from_other_hub()"]
    Hub --> LoadConf["load_config()"]
    LoadConf --> PatchConf["patch_config()"]
    
    PatchConf --> ConfigAttn["configure_attn_implementation()"]
    PatchConf --> ConfigQuant["configure_quantization()"]
    PatchConf --> ConfigMoe["configure_moe()"]
    
    PatchConf --> ApplyLiger["apply_liger_kernel()"]
    ApplyLiger --> LoadAuto["AutoModel.from_pretrained()"]
    
    LoadAuto --> PatchMdl["patch_model()"]
    PatchMdl --> PrepTrain["prepare_model_for_training()"]
    PatchMdl --> Resize["resize_embedding_layer()"]
    
    PatchMdl --> InitAd["init_adapter()"]
    InitAd --> SetupLora["_setup_lora_tuning()"]
    InitAd --> SetupFull["_setup_full_tuning()"]
    
    SetupLora --> PeftCreate["get_peft_model()"]
    PeftCreate --> PostLoad["Post-loading operations"]
    
    PostLoad --> Count["count_parameters()"]
    Count --> Return["Return model"]
```

**Sources:** [src/llamafactory/model/loader.py:131-238](), [src/llamafactory/model/patcher.py:106-214](), [src/llamafactory/model/adapter.py:321-366]()

---

## Summary Table: Key Functions

| Function | File | Purpose |
|----------|------|---------|
| `load_tokenizer()` | [src/llamafactory/model/loader.py:71-122]() | Load tokenizer and optional processor. |
| `load_config()` | [src/llamafactory/model/loader.py:125-128]() | Load model configuration from pretrained. |
| `load_model()` | [src/llamafactory/model/loader.py:131-238]() | Main entry point for model loading pipeline. |
| `patch_config()` | [src/llamafactory/model/patcher.py:106-166]() | Apply extensive configuration patches. |
| `patch_model()` | [src/llamafactory/model/patcher.py:168-214]() | Apply runtime model modifications. |
| `init_adapter()` | [src/llamafactory/model/adapter.py:321-366]() | Initialize PEFT adapters or full/freeze tuning. |
| `patch_qwen3_5_forward_npu()` | [src/llamafactory/model/patcher.py:88-140]() | Patch Qwen3.5 for Ascend NPU compatibility. |
| `apply_liger_kernel()` | [src/llamafactory/model/model_utils/liger_kernel.py:18]() | Enable Liger kernel for faster training. |

---

# Page: Adapter System (LoRA/QLoRA/OFT)

# Adapter System (LoRA/QLoRA/OFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/llama_pro.py](scripts/llama_pro.py)
- [scripts/loftq_init.py](scripts/loftq_init.py)
- [scripts/pissa_init.py](scripts/pissa_init.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/test_utils.py](src/llamafactory/train/test_utils.py)
- [tests/model/model_utils/test_attention.py](tests/model/model_utils/test_attention.py)
- [tests/model/test_base.py](tests/model/test_base.py)
- [tests/model/test_freeze.py](tests/model/test_freeze.py)
- [tests/model/test_full.py](tests/model/test_full.py)
- [tests/model/test_lora.py](tests/model/test_lora.py)
- [tests/model/test_pissa.py](tests/model/test_pissa.py)

</details>



## Purpose and Scope

The Adapter System provides parameter-efficient fine-tuning (PEFT) methods for large language models. This page documents the technical implementation of fine-tuning strategies including **LoRA** (Low-Rank Adaptation), **QLoRA** (Quantized LoRA), **OFT** (Orthogonal Fine-Tuning), **DoRA** (Weight-Decomposed LoRA), **PiSSA** (Principal Singular values and Singular vectors Adaptation), **LoftQ**, and **Freeze** tuning. The system manages the lifecycle of adapters from initialization and configuration to loading, merging, and integration with quantized backends.

For model loading and configuration before adapter initialization, see [Model Loading Pipeline](5.1). For quantization details independent of adapters, see [Quantization and Precision](5.3).

---

## Adapter Method Overview

LlamaFactory supports multiple fine-tuning approaches, each with different trade-offs between memory efficiency, training speed, and model capacity:

| Method | Trainable Params | Memory Efficiency | Use Case | Quantization Support |
|--------|------------------|-------------------|----------|---------------------|
| **Full** | All parameters | Low | Small models, high resources | No |
| **Freeze** | Selected layers | Medium | Layer-specific tuning, LLaMA-Pro | No |
| **LoRA/QLoRA** | Low-rank matrices | High | Most efficient, works with quantization | Yes (4/8-bit) |
| **OFT** | Orthogonal matrices | High | Alternative to LoRA | Yes (4/8-bit) |
| **DoRA** | Magnitude + Direction | High | Improved LoRA performance | Yes (BnB) |

The adapter type is specified via `finetuning_type` in `FinetuningArguments` [src/llamafactory/hparams/finetuning_args.py:464-467]().

**Sources:** [src/llamafactory/model/adapter.py:321-367](), [src/llamafactory/hparams/finetuning_args.py:464-467]()

---

## Adapter Initialization Flow

The `init_adapter` function in `src/llamafactory/model/adapter.py` is the primary entry point for setting up the fine-tuning environment after the base model is loaded.

### Initialization Sequence Diagram

```mermaid
flowchart TD
    Start["load_model()<br/>loader.py:131"] --> InitAdapter["init_adapter()<br/>adapter.py:321"]
    
    InitAdapter --> CheckTrainable{is_trainable &<br/>quantized?}
    CheckTrainable -->|Yes & not lora/oft| Error1[Raise ValueError:<br/>Quantized models only<br/>support LoRA/OFT]
    CheckTrainable -->|No| CheckCast
    CheckTrainable -->|Yes & lora/oft| CheckCast
    
    CheckCast{Determine<br/>cast_trainable_params_to_fp32} --> CastLogic["Check conditions:<br/>- pure_bf16 → False<br/>- use_badam → False<br/>- quantization + not zero3 → True<br/>- zero3 only → False<br/>- else → True"]
    
    CastLogic --> RouteMethod{finetuning_type}
    
    RouteMethod -->|"full"| FullTune["_setup_full_tuning()<br/>adapter.py:39"]
    RouteMethod -->|"freeze"| FreezeTune["_setup_freeze_tuning()<br/>adapter.py:58"]
    RouteMethod -->|"lora"| LoraTune["_setup_lora_tuning()<br/>adapter.py:142"]
    RouteMethod -->|"oft"| OftTune["_setup_lora_tuning()<br/>adapter.py:142"]
    
    FullTune --> SetForbidden1["Get forbidden modules<br/>from vision tower, projector, LM"]
    SetForbidden1 --> Freeze1["Freeze forbidden modules<br/>Set others trainable + fp32"]
    
    FreezeTune --> CalcLayers["Calculate trainable layer IDs<br/>based on num_layers"]
    CalcLayers --> SelectModules["Select modules from:<br/>freeze_trainable_modules<br/>freeze_extra_modules"]
    SelectModules --> Freeze2["Freeze non-selected layers<br/>Set selected trainable + fp32"]
    
    LoraTune --> CheckExisting{adapter_name_or_path<br/>exists?}
    CheckExisting -->|Yes| MergeAdapters["Merge N-1 adapters<br/>PeftModel.from_pretrained<br/>+ merge_and_unload"]
    CheckExisting -->|No| CreateNew
    MergeAdapters --> CheckResume{Resume last<br/>adapter?}
    CheckResume -->|Yes| LoadAdapter["Load adapter for training:<br/>PeftModel.from_pretrained<br/>or load_unsloth_peft_model"]
    CheckResume -->|No| CreateNew
    
    LoadAdapter --> ReturnModel
    CreateNew["Create new adapter"] --> FindTargets["Find target modules:<br/>all → find_all_linear_modules<br/>or use lora_target/oft_target"]
    FindTargets --> CheckLlamaPro{use_llama_pro?}
    CheckLlamaPro -->|Yes| ExpandTargets["find_expanded_modules()<br/>misc.py"]
    CheckLlamaPro -->|No| PatchTargets
    ExpandTargets --> PatchTargets["patch_target_modules()<br/>visual.py"]
    
    PatchTargets --> CheckUnsloth{use_unsloth?}
    CheckUnsloth -->|Yes| UnslothPeft["get_unsloth_peft_model()<br/>unsloth.py:68"]
    CheckUnsloth -->|No| StandardPeft["Create LoraConfig/OFTConfig<br/>get_peft_model()"]
    
    UnslothPeft --> CastParams
    StandardPeft --> CastParams
    
    OftTune --> CheckExisting
    
    CastParams{cast_trainable<br/>_params_to_fp32?} -->|Yes| CastFP32["Cast trainable params<br/>to float32"]
    CastParams -->|No| ReturnModel
    CastFP32 --> ReturnModel[Return model]
    
    Freeze1 --> ReturnModel
    Freeze2 --> ReturnModel
```

**Sources:** [src/llamafactory/model/adapter.py:321-367](), [src/llamafactory/model/adapter.py:39-57](), [src/llamafactory/model/adapter.py:58-141](), [src/llamafactory/model/adapter.py:142-319]()

---

## LoRA and QLoRA

LoRA (Low-Rank Adaptation) injects trainable rank-decomposition matrices into existing weights. QLoRA extends this by quantizing the base model to 4-bit or 8-bit precision while keeping the LoRA adapters in higher precision (usually FP32).

### Module Selection Logic

LlamaFactory can automatically identify all linear modules for LoRA application using `find_all_linear_modules` [src/llamafactory/model/model_utils/misc.py:28-52]().

```mermaid
flowchart LR
    Model["PreTrainedModel"] --> Find["find_all_linear_modules()<br/>misc.py:28"]
    Find --> Exclude["Exclude forbidden:<br/>lm_head, output_layer,<br/>vision_tower, projector"]
    Exclude --> Filter["Check module name for<br/>'Linear' and not 'Embedding'"]
    Filter --> Targets["Final lora_target list"]
```

**Sources:** [src/llamafactory/model/model_utils/misc.py:28-52](), [src/llamafactory/model/adapter.py:215-233]()

### LoRA Variants and Parameters

| Parameter | Code Reference | Description |
|-----------|----------------|-------------|
| `lora_rank` | [src/llamafactory/hparams/finetuning_args.py:56]() | Rank of the low-rank matrices (r). |
| `lora_alpha` | [src/llamafactory/hparams/finetuning_args.py:65]() | Scaling factor for LoRA. |
| `use_dora` | [src/llamafactory/hparams/finetuning_args.py:99]() | Enables Weight-Decomposed LoRA (DoRA). |
| `pissa_init` | [src/llamafactory/hparams/finetuning_args.py:107]() | Principal Singular values and Singular vectors Adaptation. |
| `loftq_init` | [src/llamafactory/hparams/finetuning_args.py:121]() | LoRA-aware Quantization (LoftQ) initialization. |

**Sources:** [src/llamafactory/hparams/finetuning_args.py:56-123]()

---

## PiSSA and LoftQ Systems

### PiSSA Lifecycle

PiSSA initialization computes singular value decomposition (SVD) of the weights to initialize LoRA matrices. LlamaFactory provides a `PissaConvertCallback` to handle the transition between initial PiSSA adapters and normal LoRA adapters during training.

```mermaid
flowchart TD
    Begin["on_train_begin()<br/>callbacks.py:134"] --> SaveInit["Save initial PiSSA adapter<br/>to 'pissa_init' directory"]
    End["on_train_end()<br/>callbacks.py:146"] --> SaveBackup["Save backup with<br/>init_lora_weights=True"]
    SaveBackup --> SaveConverted["Save converted LoRA<br/>to 'pissa_converted'"]
```

**Sources:** [src/llamafactory/train/callbacks.py:130-163](), [src/llamafactory/model/adapter.py:292-298]()

### LoftQ Initialization

LoftQ provides a way to initialize quantized models and LoRA adapters simultaneously to minimize the quantization error. This is often performed as a preprocessing step using `scripts/loftq_init.py`.

**Sources:** [scripts/loftq_init.py]()

---

## Freeze and Llama-Pro Tuning

Freeze tuning allows fine-tuning a subset of the model's layers. This is particularly useful for **LLaMA-Pro**, which expands models by inserting new layers.

### Layer Selection Patterns

- **Last N Layers**: If `freeze_trainable_layers` > 0 [src/llamafactory/model/adapter.py:90]().
- **First N Layers**: If `freeze_trainable_layers` < 0 [src/llamafactory/model/adapter.py:92]().
- **LLaMA-Pro (Stride)**: Distributes trainable layers across the model based on a stride calculated as `num_layers // freeze_trainable_layers` [src/llamafactory/model/adapter.py:88]().

**Sources:** [src/llamafactory/model/adapter.py:58-141](), [src/llamafactory/model/model_utils/misc.py:55-77](), [scripts/llama_pro.py]()

---

## Adapter Merging and Export

LlamaFactory supports merging multiple adapters sequentially. This is handled during the initialization phase if `adapter_name_or_path` contains multiple entries.

### Multi-Adapter Loading Flow

```mermaid
flowchart TD
    Paths["adapter_name_or_path list<br/>adapter.py:158"] --> CheckMerge{is_mergeable?}
    CheckMerge -->|No| SingleLoad["Load single adapter<br/>(Quantized/DS Zero3/Unsloth)"]
    CheckMerge -->|Yes| MultiMerge["Merge N-1 adapters"]
    
    MultiMerge --> Loop["For path in paths[:-1]"]
    Loop --> Load["PeftModel.from_pretrained()"]
    Load --> Merge["model.merge_and_unload()"]
    Merge --> Next["Next path"]
    
    Next --> Final["Load paths[-1] as<br/>active trainable adapter"]
```

**Constraints on Merging:**
- **Quantized Models**: Merging is skipped for quantized models to avoid instability [src/llamafactory/model/adapter.py:160]().
- **DeepSpeed ZeRO-3**: Multiple adapters are not supported due to partitioning constraints [src/llamafactory/model/adapter.py:164]().
- **Unsloth**: Supports only a single adapter [src/llamafactory/model/adapter.py:172]().

**Sources:** [src/llamafactory/model/adapter.py:158-212]()

---

## Technical Components Reference

### Key Functions and Classes

| Entity | File | Role |
|--------|------|------|
| `init_adapter` | [src/llamafactory/model/adapter.py:321]() | Orchestrates the entire adapter setup process. |
| `_setup_lora_tuning` | [src/llamafactory/model/adapter.py:142]() | Configures LoRA, DoRA, PiSSA, and LoftQ. |
| `_setup_freeze_tuning` | [src/llamafactory/model/adapter.py:58]() | Implements layer-wise freezing and Llama-Pro logic. |
| `find_all_linear_modules` | [src/llamafactory/model/model_utils/misc.py:28]() | Heuristic for identifying LoRA target modules. |
| `PissaConvertCallback` | [src/llamafactory/train/callbacks.py:130]() | Manages PiSSA adapter lifecycle. |
| `LoraConfig` | `peft` library | Configuration object for LoRA adapters [src/llamafactory/model/adapter.py:235](). |
| `OFTConfig` | `peft` library | Configuration object for OFT adapters [src/llamafactory/model/adapter.py:235](). |
| `get_peft_model` | `peft` library | Creates a PEFT model from a base model and PEFT config [src/llamafactory/model/adapter.py:19](). |
| `get_unsloth_peft_model` | [src/llamafactory/model/model_utils/unsloth.py:68]() | Creates a PEFT model optimized by Unsloth. |
| `load_unsloth_peft_model` | [src/llamafactory/model/model_utils/unsloth.py:82]() | Loads a PEFT model optimized by Unsloth for inference or training. |

### Data Flow for Trainable Parameters

When `cast_trainable_params_to_fp32` is enabled (default for most non-Zero3/non-pure-BF16 runs), the system iterates through named parameters. If a parameter `requires_grad`, its data is cast to `torch.float32` [src/llamafactory/model/adapter.py:53](), [src/llamafactory/model/adapter.py:135](), [src/llamafactory/model/adapter.py:317]().

**Sources:** [src/llamafactory/model/adapter.py:39-367](), [src/llamafactory/train/callbacks.py:130-163](), [src/llamafactory/model/model_utils/unsloth.py:68-79](), [src/llamafactory/model/model_utils/unsloth.py:82-110]()

---

# Page: Quantization and Precision

# Quantization and Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_qlora/llama3_lora_sft_aqlm.yaml](examples/train_qlora/llama3_lora_sft_aqlm.yaml)
- [examples/train_qlora/llama3_lora_sft_awq.yaml](examples/train_qlora/llama3_lora_sft_awq.yaml)
- [examples/train_qlora/llama3_lora_sft_gptq.yaml](examples/train_qlora/llama3_lora_sft_gptq.yaml)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



## Purpose and Scope

This page documents LlamaFactory's quantization and precision systems, which enable efficient model loading and training with reduced memory footprint. It covers:

- **Quantization methods**: Support for BitsAndBytes (4/8-bit), GPTQ, AWQ, AQLM, and experimental FP8/MXFP4.
- **Precision modes**: Automatic and manual selection of FP16, BF16, FP32, and FP8.
- **Implementation**: Configuration flow through `configure_quantization` and integration with model patching.
- **Compatibility**: Constraints between quantization backends and distributed training methods (ZeRO-3/FSDP).

Sources: [src/llamafactory/model/model_utils/quantization.py:82-88](), [src/llamafactory/model/patcher.py:34-34]()

---

## Overview

LlamaFactory supports three primary quantization approaches:

1.  **On-the-fly quantization**: Dynamically quantizing a full-precision model during loading (e.g., BitsAndBytes).
2.  **PTQ (Post-Training Quantization) loading**: Loading models already quantized via GPTQ, AWQ, or AQLM.
3.  **AutoGPTQ Export**: Quantizing a model during the export phase using a calibration dataset.

The system automatically selects appropriate compute precision based on hardware capabilities and user configuration, balancing performance with numerical stability via `infer_optim_dtype`.

Sources: [src/llamafactory/model/model_utils/quantization.py:89-90](), [src/llamafactory/model/model_utils/quantization.py:132-134](), [src/llamafactory/extras/misc.py:214-222]()

---

## Quantization Configuration Flow

The following diagram illustrates how quantization settings flow through the model loading pipeline and associate with specific code entities:

### Model Loading and Quantization Pipeline
```mermaid
flowchart TD
    subgraph "Input Space"
        ModelArgs["ModelArguments<br/>(quantization_bit, export_quantization_bit)"]
    end

    subgraph "Configuration Space"
        Patcher["patch_config()<br/>model/patcher.py"]
        ConfQuant["configure_quantization()<br/>model_utils/quantization.py"]
    end

    subgraph "Backend Space"
        BNB["BitsAndBytesConfig<br/>(transformers)"]
        GPTQ["GPTQConfig<br/>(transformers)"]
        EETQ["EetqConfig<br/>(transformers)"]
        HQQ["HqqConfig<br/>(transformers)"]
    end

    ModelArgs --> Patcher
    Patcher --> ConfQuant
    
    ConfQuant -->|"quantization_bit is set"| BNB
    ConfQuant -->|"export_quantization_bit is set"| GPTQ
    ConfQuant -->|"quant_method == 'eetq'"| EETQ
    ConfQuant -->|"quant_method == 'hqq'"| HQQ

    BNB --> Load["AutoModel.from_pretrained(..., quantization_config)"]
    GPTQ --> Load
    EETQ --> Load
    HQQ --> Load

    Load --> Final["Quantized Model Instance"]
```

Sources: [src/llamafactory/model/model_utils/quantization.py:82-165](), [src/llamafactory/model/patcher.py:34-34](), [src/llamafactory/model/loader.py:139-171]()

---

## Quantization Methods

### BitsAndBytes (BNB)
BNB is the primary method for QLoRA. It supports 4-bit and 8-bit quantization on-the-fly.

- **4-bit (NF4/FP4)**: Uses `BitsAndBytesConfig` with `load_in_4bit=True`.
- **8-bit**: Uses `load_in_8bit=True`.
- **Unsloth Integration**: If `use_unsloth` is enabled, `load_unsloth_pretrained_model` handles 4-bit loading directly via `FastLanguageModel.from_pretrained`.

Sources: [src/llamafactory/model/model_utils/quantization.py:167-185](), [src/llamafactory/model/model_utils/unsloth.py:30-65]()

### PTQ Backends (GPTQ, AWQ, AQLM)
When loading pre-quantized models, LlamaFactory detects the `quant_method` from the model's `config.json`.

| Method | Dependency | Bit Depth | Constraints |
| :--- | :--- | :--- | :--- |
| **GPTQ** | `gptqmodel >= 2.0.0` | 2, 3, 4, 8 | Incompatible with ZeRO-3/FSDP |
| **AWQ** | `autoawq` | 4 | Incompatible with ZeRO-3/FSDP |
| **AQLM** | `aqlm >= 1.1.0` | 2 | Incompatible with ZeRO-3/FSDP |
| **EETQ** | `eetq` | 8 | - |

**Note**: DeepSpeed ZeRO-3 and FSDP are generally incompatible with PTQ-quantized models because these backends expect to shard model weights, which is not supported for most quantized formats.

Sources: [src/llamafactory/model/model_utils/quantization.py:90-130]()

---

## Precision Modes

### FP8 and MXFP4 (Experimental)
LlamaFactory supports loading FP8 and MXFP4 quantized models with dequantization for training compatibility.

- **MXFP4**: Uses `Mxfp4Config(dequantize=True)` to allow training with ZeRO-3/FSDP.
- **FP8**: Uses `FineGrainedFP8Config(dequantize=True)` for similar compatibility.

Sources: [src/llamafactory/model/model_utils/quantization.py:103-115]()

### Automatic Dtype Inference
The system uses `infer_optim_dtype` to select the best precision based on hardware availability.

| Priority | Dtype | Condition |
| :--- | :--- | :--- |
| 1 | `torch.bfloat16` | Hardware supports BF16 and model/config dtype allows it |
| 2 | `torch.float16` | Hardware supports FP16 (CUDA/NPU) |
| 3 | `torch.float32` | Fallback for all other cases |

Sources: [src/llamafactory/extras/misc.py:214-222]()

### Liger Kernel Optimization
Liger kernels can be applied to various model architectures (Llama, Qwen2, Gemma, etc.) to improve training speed and memory efficiency by replacing standard layers with optimized Triton kernels.

Sources: [src/llamafactory/model/model_utils/liger_kernel.py:31-95]()

---

## Export Quantization (AutoGPTQ)

LlamaFactory can quantize models during export. This process requires a calibration dataset to minimize precision loss.

- **Function**: `_get_quantization_dataset` loads and tokenizes data for calibration using `load_dataset`.
- **Configuration**: Set `export_quantization_bit` (2, 3, 4, or 8) and `export_quantization_dataset`.
- **Implementation**: Uses `GPTQConfig` from Transformers, integrated with `optimum` and `gptqmodel`.

Sources: [src/llamafactory/model/model_utils/quantization.py:43-79](), [src/llamafactory/model/model_utils/quantization.py:132-165]()

---

## Compatibility and Constraints

### Distributed Training
Quantization has significant constraints when used with distributed frameworks:

- **ZeRO-3/FSDP**: Incompatible with most PTQ models (GPTQ/AWQ/AQLM).
- **Exceptions**: `MXFP4` and `FP8` methods are allowed with ZeRO-3/FSDP as they support dequantization of weights during the forward pass.
- **Adapter Constraints**: Adapter merging is disabled for quantized models or when using ZeRO-3.

Sources: [src/llamafactory/model/model_utils/quantization.py:97-116](), [src/llamafactory/model/adapter.py:159-166]()

### Parameter Counting
Standard parameter counting fails for 4-bit models because the weights are stored in packed formats. LlamaFactory adjusts the count by checking for `Params4bit` and using the `quant_storage.itemsize`.

Sources: [src/llamafactory/extras/misc.py:126-136]()

---

## Configuration Examples

### 4-bit QLoRA with Unsloth
```yaml
model_name_or_path: meta-llama/Llama-3-8B
quantization_bit: 4
use_unsloth: true
finetuning_type: lora
```
Sources: [src/llamafactory/model/model_utils/unsloth.py:40-42](), [src/llamafactory/model/loader.py:145-150]()

### Loading Pre-quantized GPTQ Model
```yaml
model_name_or_path: model_path_with_gptq_weights
# quantization_bit is not needed as it is detected from config
finetuning_type: lora
```
Sources: [src/llamafactory/model/model_utils/quantization.py:90-95](), [src/llamafactory/model/adapter.py:185-186]()

---

# Page: Attention Mechanisms and Optimizations

# Attention Mechanisms and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/rope.py](src/llamafactory/model/model_utils/rope.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)

</details>



## Purpose and Scope

This document describes LlamaFactory's attention mechanism implementations and performance optimizations for training and inference. It covers:

- Attention backend selection (FlashAttention-2/3, SDPA, eager)
- Sequence packing with block diagonal attention masks
- LongLoRA's shift-short attention for extended context
- RoPE scaling for long-context support
- Liger Kernel integration for memory-efficient operations
- Mixture-of-Experts (MoE) attention routing and DeepSpeed ZeRO-3 optimizations

For model loading and adapter configuration, see [Model Loading Pipeline](#5.1). For quantization settings, see [Quantization and Precision](#5.3). For performance techniques like gradient checkpointing, see [Performance Optimization](#9.3).

---

## Attention Implementation Selection

LlamaFactory supports multiple attention backends to balance speed, memory efficiency, and compatibility. The `flash_attn` parameter in `ModelArguments` controls which implementation is used.

### Supported Attention Types

The `AttentionFunction` enum in `src/llamafactory/extras/constants.py` defines available implementations:

| Attention Type | Value | Description | Requirements |
|----------------|-------|-------------|--------------|
| `AUTO` | `"auto"` | Let transformers auto-select | None |
| `DISABLED` | `"disabled"` | Force eager attention | None |
| `SDPA` | `"sdpa"` | PyTorch scaled dot-product attention | `torch>=2.1.1` |
| `FA2` | `"fa2"` | FlashAttention-2 | `flash-attn` package or NPU |
| `FA3` | `"fa3"` | FlashAttention-3 | GPT-OSS model only |

### Configuration Flow

```mermaid
flowchart TD
    Start["`ModelArguments.flash_attn`"] --> CheckModel{"`model_type == 'gpt_oss'`"}
    
    CheckModel -->|Yes| LoadFA3["`load_and_register_kernel('kernels-community/vllm-flash-attn3')`"]
    LoadFA3 --> SetFA3["`config._attn_implementation = flash_attn3_kernel`"]
    SetFA3 --> LogFA3["`Log: Using FlashAttention-3`"]
    
    CheckModel -->|No| CheckGemma2{"`model_type == 'gemma2'`"}
    
    CheckGemma2 -->|Yes| WarnGemma2["`Warn: Gemma 2 should use FA2`"]
    WarnGemma2 --> CheckFA2
    
    CheckGemma2 -->|No| CheckFlashAttn{"`flash_attn value`"}
    
    CheckFlashAttn -->|AUTO| Return1["`Return (use transformers default)`"]
    CheckFlashAttn -->|DISABLED| SetEager["`config._attn_implementation = 'eager'`"]
    CheckFlashAttn -->|SDPA| CheckTorch{"`torch >= 2.1.1?`"}
    CheckFlashAttn -->|FA2| CheckFA2{"`flash-attn installed?`"}
    
    CheckTorch -->|No| WarnTorch["`Warn: torch>=2.1.1 required`"]
    WarnTorch --> Return2["`Return (keep default)`"]
    CheckTorch -->|Yes| SetSdpa["`config._attn_implementation = 'sdpa'`"]
    
    CheckFA2 -->|No| WarnFA2["`Warn: FlashAttention-2 not installed`"]
    WarnFA2 --> Return3["`Return (keep default)`"]
    CheckFA2 -->|Yes| SetFA2["`config._attn_implementation = 'flash_attention_2'`"]
    
    SetEager --> End["`Attention configured`"]
    SetSdpa --> End
    SetFA2 --> End
    Return1 --> End
    Return2 --> End
    Return3 --> End
    LogFA3 --> End
```

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-101]()

### Implementation Details

The `configure_attn_implementation` function in `attention.py` handles attention backend selection:

1. **Special Cases:**
   - **GPT-OSS:** Automatically uses FlashAttention-3 via `load_and_register_kernel` from `kernels-community/vllm-flash-attn3` [src/llamafactory/model/model_utils/attention.py:34-44]().
   - **Gemma-2:** Enforces FlashAttention-2 for soft-capping support; SDPA is discouraged as it lacks soft-capping [src/llamafactory/model/model_utils/attention.py:46-59]().
   - **Youtu-VL:** SDPA is unsupported; forces eager attention [src/llamafactory/model/model_utils/attention.py:60-63]().

2. **Configuration Target:**
   - Most models: Set `config._attn_implementation` [src/llamafactory/model/model_utils/attention.py:101]().
   - **InternLM2/Youtu-VL:** Use `config.attn_implementation` [src/llamafactory/model/model_utils/attention.py:88-89](), [src/llamafactory/model/model_utils/attention.py:93-95]().
   - **Multimodal (Kimi-VL/Youtu-VL):** Updates both `vision_config` and `text_config` [src/llamafactory/model/model_utils/attention.py:90-99]().

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-102]()

---

## RoPE Scaling

Rotary Position Embedding (RoPE) scaling allows models to handle sequences longer than their original training length.

### Scaling Strategies

LlamaFactory supports multiple scaling types defined in `RopeScaling` enum:

| Strategy | Behavior |
|----------|----------|
| `LINEAR` | Linear interpolation of position IDs |
| `DYNAMIC` | Dynamic NTK scaling |
| `YARN` | YaRN (Yet another RoPE extensioN) |
| `LLAMA3` | Llama-3 specific scaling with high/low frequency factors |

### Implementation

The `configure_rope` function modifies the model configuration:
- Calculates `rope_factor` based on `model_max_length` vs `original_max_position_embeddings` [src/llamafactory/model/model_utils/rope.py:63]().
- Updates `config.max_position_embeddings` [src/llamafactory/model/model_utils/rope.py:71]().
- For **Llama-3**, it configures `low_freq_factor` (1.0) and `high_freq_factor` (4.0) [src/llamafactory/model/model_utils/rope.py:77-79]().

**Sources:** [src/llamafactory/model/model_utils/rope.py:35-85]()

---

## Sequence Packing with Block Diagonal Attention

Sequence packing concatenates multiple training examples into a single sequence to maximize GPU utilization. Block diagonal attention ensures examples don't attend to each other.

### Logic Flow

```mermaid
flowchart TD
    Input["`Packed Batch: attention_mask [bsz, seq_len]`"] --> GetSeqlens["`get_seqlens_in_batch()`"]
    
    GetSeqlens --> CountSeqs["`Sum mask values per position`"]
    CountSeqs --> Example["`Example: [[1,1,2,2,2,0]] → [2,3]`"]
    
    Example --> GetUnpad["`get_unpad_data()`"]
    
    GetUnpad --> ExtractIndices["`indices: non-masked token positions`"]
    GetUnpad --> CalcCuSeqlens["`cu_seqlens: F.pad(cumsum(seqlens))`"]
    GetUnpad --> FindMax["`max_seqlen_in_batch: seqlens.max()`"]
    
    ExtractIndices --> FlashAttn["`FlashAttention Varlen Forward`"]
    CalcCuSeqlens --> FlashAttn
```

**Sources:** [src/llamafactory/model/model_utils/packing.py:50-102]()

### Key Functions

- **`get_seqlens_in_batch`**: Identifies distinct sequences within a packed row by counting occurrences of unique integers in the `attention_mask` [src/llamafactory/model/model_utils/packing.py:50-73]().
- **`get_unpad_data`**: Prepares cumulative sequence lengths (`cu_seqlens`) and non-masked indices for FlashAttention's variable-length kernels [src/llamafactory/model/model_utils/packing.py:76-102]().
- **`configure_packing`**: Monkey-patches `transformers.modeling_flash_attention_utils._get_unpad_data` with the custom implementation [src/llamafactory/model/model_utils/packing.py:110-117]().

---

## LongLoRA / Shift-Short Attention

LongLoRA implements shift-short attention (S²-Attn) to enable context extension with low computational overhead.

### S²-Attn Mechanism

During training, attention heads are split. Half the heads attend to the standard group, while the other half are shifted by `groupsz // 2` to allow information flow across group boundaries [src/llamafactory/model/model_utils/longlora.py:91-104]().

**Sources:** [src/llamafactory/model/model_utils/longlora.py:91-136]()

### Forward Patching

LlamaFactory patches the forward pass for three different implementations:
1. `llama_attention_forward`: Standard eager implementation [src/llamafactory/model/model_utils/longlora.py:56-136]().
2. `llama_flash_attention_2_forward`: Optimized for FlashAttention-2 [src/llamafactory/model/model_utils/longlora.py:141-244]().
3. `llama_sdpa_attention_forward`: Optimized for PyTorch SDPA [src/llamafactory/model/model_utils/longlora.py:249-349]().

---

## Liger Kernel Integration

Liger Kernel provides memory-efficient Triton kernels. LlamaFactory applies these kernels based on the `model_type`.

### Implementation

The `apply_liger_kernel` function detects the model type and imports the specific Liger application function (e.g., `apply_liger_kernel_to_llama` for LLaMA models) [src/llamafactory/model/model_utils/liger_kernel.py:31-95]().

**Special Handling:**
- If the training stage requires logits (e.g., Reward Modeling), `fused_linear_cross_entropy` is disabled to ensure logits are available [src/llamafactory/model/model_utils/liger_kernel.py:97-99]().
- On NPU devices, `swiglu` and `fused_linear_cross_entropy` are disabled for hardware compatibility unless running on Ascend 910 [src/llamafactory/model/model_utils/liger_kernel.py:103-109]().

**Sources:** [src/llamafactory/model/model_utils/liger_kernel.py:31-111]()

---

## Mixture-of-Experts (MoE) Optimizations

LlamaFactory provides specific optimizations for MoE architectures, particularly when using DeepSpeed ZeRO-3.

### ZeRO-3 Leaf Modules

To prevent inefficient partitioning of MoE sparse blocks in DeepSpeed ZeRO-3, LlamaFactory marks MoE blocks as "leaf modules". This ensures the MoE router and experts are treated as a single unit during partitioning [src/llamafactory/model/model_utils/moe.py:43-46]().

| Model Type | Leaf Module Entity |
|------------|-------------------|
| `dbrx` | `DbrxFFN` [src/llamafactory/model/model_utils/moe.py:52-55]() |
| `deepseek_v3` | `"DeepseekV3MoE"` [src/llamafactory/model/model_utils/moe.py:61-63]() |
| `mixtral` | `MixtralSparseMoeBlock` [src/llamafactory/model/model_utils/moe.py:114-117]() |
| `qwen2_moe` | `Qwen2MoeSparseMoeBlock` [src/llamafactory/model/model_utils/moe.py:129-132]() |
| `qwen3_moe` | `Qwen3MoeSparseMoeBlock` [src/llamafactory/model/model_utils/moe.py:134-137]() |

### Auxiliary Loss Configuration

The `configure_moe` function sets up MoE routing:
- Enables `output_router_logits` for loss calculation [src/llamafactory/model/model_utils/moe.py:180]().
- Configures `router_aux_loss_coef` using `model_args.moe_aux_loss_coef` [src/llamafactory/model/model_utils/moe.py:199]().

**Sources:** [src/llamafactory/model/model_utils/moe.py:160-205]()

---

## Code Entity Reference

### Association Diagram: Natural Language to Code

```mermaid
flowchart LR
    subgraph "Natural Language Concepts"
        FA2["FlashAttention-2"]
        Packing["Sequence Packing"]
        Liger["Liger Kernel"]
        MoE["MoE ZeRO-3 Optimization"]
        LongLoRA["Shift-Short Attention"]
    end

    subgraph "Code Entity Space"
        FA2_Fn["configure_attn_implementation()"]
        Pack_Fn["get_unpad_data()"]
        Liger_Fn["apply_liger_kernel()"]
        MoE_Fn["add_z3_leaf_module()"]
        Long_Fn["llama_attention_forward()"]
    end

    FA2 --- FA2_Fn
    Packing --- Pack_Fn
    Liger --- Liger_Fn
    MoE --- MoE_Fn
    LongLoRA --- Long_Fn

    FA2_Fn --> |file| FA_File["src/llamafactory/model/model_utils/attention.py"]
    Pack_Fn --> |file| Pack_File["src/llamafactory/model/model_utils/packing.py"]
    Liger_Fn --> |file| Liger_File["src/llamafactory/model/model_utils/liger_kernel.py"]
    MoE_Fn --> |file| MoE_File["src/llamafactory/model/model_utils/moe.py"]
    Long_Fn --> |file| Long_File["src/llamafactory/model/model_utils/longlora.py"]
```

**Sources:** [src/llamafactory/model/model_utils/attention.py](), [src/llamafactory/model/model_utils/packing.py](), [src/llamafactory/model/model_utils/liger_kernel.py](), [src/llamafactory/model/model_utils/moe.py](), [src/llamafactory/model/model_utils/longlora.py]()

---

# Page: Model Patching and Special Configurations

# Model Patching and Special Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/multi_tokens/tokens_cfg.yaml](examples/extras/multi_tokens/tokens_cfg.yaml)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/embedding.py](src/llamafactory/model/model_utils/embedding.py)
- [src/llamafactory/model/model_utils/kv_cache.py](src/llamafactory/model/model_utils/kv_cache.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [tests/model/model_utils/test_embedding.py](tests/model/model_utils/test_embedding.py)

</details>



## Purpose and Scope

This document describes the model patching and special configuration system in LlamaFactory, which applies model-specific adjustments, performance optimizations, and compatibility fixes after loading base models. These patches ensure models work correctly with different training stages, hardware configurations, and optimization techniques.

For information about the initial model loading process, see **5.1 Model Loading Pipeline**. For adapter initialization (LoRA/QLoRA/OFT), see **5.2 Adapter System (LoRA/QLoRA/OFT)**. For quantization configuration, see **5.3 Quantization and Precision**. For attention mechanisms, see **5.4 Attention Mechanisms and Optimizations**.

---

## Model Patching Pipeline Overview

The patching system operates in three sequential phases after base model loading. The `load_model` function in `loader.py` orchestrates these calls.

### System Flow and Code Entities

The following diagram bridges the high-level patching stages to the specific functions and files in the codebase.

**Model Patching Sequence Diagram**
```mermaid
sequenceDiagram
    participant L as loader.py
    participant P as patcher.py
    participant A as attention.py
    participant M as moe.py
    participant V as visual.py
    participant LK as liger_kernel.py

    Note over L: Base Model Loaded
    L->>P: patch_config(config, tokenizer, model_args, ...)
    activate P
    P->>A: configure_attn_implementation(config, model_args)
    P->>M: configure_moe(config, model_args, is_trainable)
    P->>V: configure_visual_model(config)
    deactivate P

    L->>LK: apply_liger_kernel(config, model_args, ...)
    
    L->>P: patch_model(model, tokenizer, model_args, ...)
    activate P
    Note over P: Fix generation_config
    Note over P: Patch model.generate
    P->>M: add_z3_leaf_module(model)
    P->>V: autocast_projector_dtype(model, ...)
    deactivate P

    L->>P: patch_valuehead_model(model)
    Note right of P: Only if add_valuehead=True
```

**Sources:** [src/llamafactory/model/loader.py:131-189](), [src/llamafactory/model/patcher.py:39-40]()

---

## Configuration Patching

The `patch_config()` function applies model-specific configuration adjustments before model instantiation. This ensures compatibility with training frameworks and hardware.

### Attention Implementation Configuration

The `configure_attn_implementation()` function selects the attention backend based on `model_args.flash_attn` [src/llamafactory/hparams/model_args.py:117-120]().

| flash_attn Value | Result | Requirements / Special Cases |
|------------------|--------|------------------------------|
| `auto` | Default behavior | None |
| `disabled` | `eager` | None |
| `sdpa` | `sdpa` | PyTorch >= 2.1.1 [src/llamafactory/model/model_utils/attention.py:71-76]() |
| `fa2` | `flash_attention_2` | flash-attn package or NPU [src/llamafactory/model/model_utils/attention.py:77-84]() |
| `fa3` | `vllm-flash-attn3` | For `gpt_oss` model [src/llamafactory/model/model_utils/attention.py:34-44]() |

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-104]()

### MoE Configuration

The `configure_moe()` function enables router logit output and configures auxiliary loss coefficients.

| Model Type | Config Attribute | Source |
|------------|------------------|--------|
| `mixtral`, `qwen2_moe`, `llama4` | `router_aux_loss_coef` | [src/llamafactory/model/model_utils/moe.py:199]() |
| `deepseek` | `aux_loss_alpha` | [src/llamafactory/model/model_utils/moe.py:205]() |
| `jetmoe` | `aux_loss_coef` | [src/llamafactory/model/model_utils/moe.py:208]() |

**Sources:** [src/llamafactory/model/model_utils/moe.py:160-209]()

### Model-Specific Configuration Adjustments

LlamaFactory applies several model-specific patches to handle architectural idiosyncrasies:

*   **Qwen Legacy:** Sets `use_flash_attn` and dtype flags for older Qwen models [src/llamafactory/model/patcher.py:128-132]().
*   **Kimi VL:** Forces `topk_method="greedy"` during training to replace standard gating [src/llamafactory/model/patcher.py:138-139]().
*   **Qwen3 Omni MoE:** A critical patch is applied to `Qwen3OmniMoeThinkerTextSparseMoeBlock` to fix DeepSpeed Zero2 and FSDP2 issues in transformers versions between 4.57.0 and 4.58.0 [src/llamafactory/model/patcher.py:53-61]().

**Sources:** [src/llamafactory/model/patcher.py:128-158]()

---

## Model Runtime Patching

The `patch_model()` function applies runtime patches after model instantiation.

### Generation Method and Config Fixes

LlamaFactory automatically corrects inconsistent generation configurations. If `do_sample` is `False` but sampling parameters (temperature, top_p) are provided, it forces `do_sample = True` [src/llamafactory/model/patcher.py:175-181]().

Additionally, for models not implementing the standard `GenerationMixin` (excluding MiniCPM), LlamaFactory rebinds the `generate` method to ensure compatibility with the framework's inference logic [src/llamafactory/model/patcher.py:183-186]().

### Vocabulary Resizing and Embedding Expansion

When `model_args.resize_vocab` is enabled, the `resize_embedding_layer` function is called.

**Embedding Expansion Logic**
```mermaid
flowchart TD
    Start["resize_embedding_layer()"] --> CheckTokens{"New tokens added?"}
    CheckTokens -- No --> End["Exit"]
    CheckTokens -- Yes --> Resize["Resize model.get_input_embeddings()<br/>Resize model.get_output_embeddings()"]
    Resize --> InitMethod{"init_special_tokens?"}
    InitMethod -- noise_init --> Random["Random noise around mean"]
    InitMethod -- desc_init --> Semantic["Semantic init from descriptions<br/>(requires YAML config)"]
    InitMethod -- desc_init_w_noise --> Both["Semantic + Noise"]
    Random --> End
    Semantic --> End
    Both --> End
```

The semantic initialization uses `new_special_tokens_config` which maps tokens to natural language descriptions [src/llamafactory/hparams/model_args.py:83-92]().

**Sources:** [src/llamafactory/model/model_utils/embedding.py:153-211](), [src/llamafactory/model/patcher.py:192-197]()

---

## MoE and NPU-Specific Patches

### DeepSpeed Zero3 Leaf Modules

For MoE models, LlamaFactory identifies specific blocks that DeepSpeed ZeRO-3 should treat as "leaf modules" (not partitioned) to maintain efficiency.

*   **DeepSeek V2/V3:** `DeepseekV2MoE`, `DeepseekV3MoE` [src/llamafactory/model/model_utils/moe.py:59-64]().
*   **Qwen3.5 MoE:** `Qwen3_5MoeSparseMoeBlock` [src/llamafactory/model/model_utils/moe.py:155-157]().

**Sources:** [src/llamafactory/model/model_utils/moe.py:43-158]()

### Qwen3.5 NPU Forward Patch

For Qwen3.5 models running on Ascend 910B NPUs, LlamaFactory patches the `chunk_gated_delta_rule` with an NPU-compatible implementation from `third_party/triton` [src/llamafactory/model/patcher.py:115-139](). This requires `triton_ascend` to be installed [src/llamafactory/model/patcher.py:103-111]().

**Sources:** [src/llamafactory/model/patcher.py:88-140]()

---

## Performance Optimizations

### Liger Kernel Application

Liger Kernels provide high-performance fused operations. LlamaFactory applies these via `apply_liger_kernel` during model loading [src/llamafactory/model/loader.py:142]().

If `require_logits` is true (e.g., in stages other than PT or SFT), LlamaFactory disables `fused_linear_cross_entropy` because it does not yet support chunked cross entropy in those scenarios [src/llamafactory/model/model_utils/liger_kernel.py:97-101]().

**Sources:** [src/llamafactory/model/model_utils/liger_kernel.py:31-112]()

### KV Cache Configuration

The `configure_kv_cache` function ensures `use_cache` is disabled during training to avoid interference with gradient computation, but enables it during inference for performance [src/llamafactory/model/model_utils/kv_cache.py:29-45]().

**Sources:** [src/llamafactory/model/model_utils/kv_cache.py:29-45]()

---

## Value Head Handling

For Reinforcement Learning (RLHF) stages, the model is wrapped with a value head. The `patch_valuehead_model` function ensures the resulting `AutoModelForCausalLMWithValueHead` correctly exposes internal methods.

*   **Method Delegation:** It patches `tie_weights`, `get_input_embeddings`, and `get_output_embeddings` to point to the underlying `pretrained_model` [src/llamafactory/model/patcher.py:217-226]().
*   **RoPE Indexing:** It attempts to find and bind `get_rope_index` from the base model layers (e.g., `model.layers[0].self_attn.rotary_emb.get_rope_index`) to the top-level model [src/llamafactory/model/patcher.py:233-244]().

**Sources:** [src/llamafactory/model/patcher.py:216-252]()

---

# Page: Training System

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

# Page: Training Stages and Trainers

# Training Stages and Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/train/dpo/trainer.py](src/llamafactory/train/dpo/trainer.py)
- [src/llamafactory/train/dpo/workflow.py](src/llamafactory/train/dpo/workflow.py)
- [src/llamafactory/train/kto/trainer.py](src/llamafactory/train/kto/trainer.py)
- [src/llamafactory/train/kto/workflow.py](src/llamafactory/train/kto/workflow.py)
- [src/llamafactory/train/ppo/ppo_utils.py](src/llamafactory/train/ppo/ppo_utils.py)
- [src/llamafactory/train/ppo/trainer.py](src/llamafactory/train/ppo/trainer.py)
- [src/llamafactory/train/ppo/workflow.py](src/llamafactory/train/ppo/workflow.py)
- [src/llamafactory/train/pt/trainer.py](src/llamafactory/train/pt/trainer.py)
- [src/llamafactory/train/pt/workflow.py](src/llamafactory/train/pt/workflow.py)
- [src/llamafactory/train/rm/metric.py](src/llamafactory/train/rm/metric.py)
- [src/llamafactory/train/rm/trainer.py](src/llamafactory/train/rm/trainer.py)
- [src/llamafactory/train/rm/workflow.py](src/llamafactory/train/rm/workflow.py)
- [src/llamafactory/train/sft/metric.py](src/llamafactory/train/sft/metric.py)
- [src/llamafactory/train/sft/trainer.py](src/llamafactory/train/sft/trainer.py)
- [src/llamafactory/train/sft/workflow.py](src/llamafactory/train/sft/workflow.py)

</details>



This document describes LlamaFactory's training stage system and the custom trainer implementations for each stage. It covers how to select training stages, the purpose of each stage, and the technical implementation of stage-specific trainers.

For information about configuring training arguments, see [Argument Types and Validation](#3.1). For details on custom optimizers like GaLore and BAdam, see [Custom Optimizers](#6.2).

---

## Overview of Training Stages

LlamaFactory supports eight distinct training stages, each implemented with a specialized trainer class. The stage is selected via the `stage` parameter in `FinetuningArguments` and determines the training objective, loss function, and data requirements.

### Supported Stages

| Stage | Trainer Class | Base Class | Purpose | Dataset Requirements |
|-------|---------------|------------|---------|---------------------|
| `pt` | `CustomTrainer` | `transformers.Trainer` | Pre-training / Continued pre-training | Unsupervised text data |
| `sft` | `CustomSeq2SeqTrainer` | `transformers.Seq2SeqTrainer` | Supervised fine-tuning | Instruction-response pairs |
| `rm` | `PairwiseTrainer` | `transformers.Trainer` | Reward model training | Preference pairs (chosen/rejected) |
| `ppo` | `CustomPPOTrainer` | `trl.PPOTrainer` | Proximal Policy Optimization | Query prompts + reward model |
| `dpo` | `CustomDPOTrainer` | `trl.DPOTrainer` | Direct Preference Optimization | Preference pairs |
| `kto` | `CustomKTOTrainer` | `trl.KTOTrainer` | Kahneman-Tversky Optimization | Binary feedback (desirable/undesirable) |
| `orpo` | `CustomDPOTrainer` | `trl.DPOTrainer` | Odds Ratio Preference Optimization | Preference pairs |
| `simpo` | `CustomDPOTrainer` | `trl.DPOTrainer` | Simple Preference Optimization | Preference pairs |

**Sources:** [src/llamafactory/train/pt/trainer.py:33-34](), [src/llamafactory/train/sft/trainer.py:47-47](), [src/llamafactory/train/rm/trainer.py:43-43](), [src/llamafactory/train/ppo/trainer.py:64-64](), [src/llamafactory/train/dpo/trainer.py:44-44](), [src/llamafactory/train/kto/trainer.py:43-43]()

---

## Stage Selection and Validation

The training stage is specified in `FinetuningArguments.stage` and validated during argument parsing. The parser enforces compatibility rules between stages and other configuration options.

### Stage-Specific Validation Rules

LlamaFactory uses a centralized argument parsing logic to ensure that stage-specific constraints are met. For instance, RM and PPO stages have strict requirements regarding evaluation and generation settings.

**Key Validation Logic:**

- **RM and PPO** stages do not support `load_best_model_at_end`.
- **PPO stage** requires `do_train=True` and currently does not support evaluation datasets [src/llamafactory/train/ppo/trainer.py:83-84]().
- **SFT stage** supports `predict_with_generate` for computing similarity metrics like BLEU and ROUGE [src/llamafactory/train/sft/workflow.py:82-83]().

---

## Trainer Architecture

All custom trainers inherit from HuggingFace Transformers or TRL base classes and override key methods to inject LlamaFactory-specific behavior, such as FP8 support and custom optimizers.

### Trainer Class Hierarchy

"Trainer Class Hierarchy"
```mermaid
graph TB
    subgraph "HuggingFace_Transformers"
        BaseTrainer["transformers.Trainer"]
        Seq2SeqTrainer["transformers.Seq2SeqTrainer"]
    end
    
    subgraph "HuggingFace_TRL"
        PPOTrainer["trl.PPOTrainer"]
        DPOTrainer["trl.DPOTrainer"]
        KTOTrainer["trl.KTOTrainer"]
    end
    
    subgraph "LlamaFactory_Trainers"
        CustomTrainer["CustomTrainer<br/>train/pt/trainer.py"]
        CustomSeq2SeqTrainer["CustomSeq2SeqTrainer<br/>train/sft/trainer.py"]
        PairwiseTrainer["PairwiseTrainer<br/>train/rm/trainer.py"]
        CustomPPOTrainer["CustomPPOTrainer<br/>train/ppo/trainer.py"]
        CustomDPOTrainer["CustomDPOTrainer<br/>train/dpo/trainer.py"]
        CustomKTOTrainer["CustomKTOTrainer<br/>train/kto/trainer.py"]
    end
    
    BaseTrainer --> CustomTrainer
    Seq2SeqTrainer --> CustomSeq2SeqTrainer
    BaseTrainer --> PairwiseTrainer
    PPOTrainer --> CustomPPOTrainer
    BaseTrainer --> CustomPPOTrainer
    DPOTrainer --> CustomDPOTrainer
    BaseTrainer --> CustomDPOTrainer
    KTOTrainer --> CustomKTOTrainer
    BaseTrainer --> CustomKTOTrainer
```

### Common Override Methods

All custom trainers override these methods from the base `Trainer` class to support LlamaFactory's advanced features:

| Method | Purpose | Implemented In |
|--------|---------|----------------|
| `create_optimizer()` | Create custom optimizers (GaLore, BAdam, LoRA+, etc.) | [src/llamafactory/train/sft/trainer.py:131-134](), [src/llamafactory/train/dpo/trainer.py:126-129]() |
| `create_scheduler()` | Create custom learning rate schedulers | [src/llamafactory/train/sft/trainer.py:137-141](), [src/llamafactory/train/dpo/trainer.py:132-136]() |
| `_get_train_sampler()` | Optionally disable shuffling via `disable_shuffling` flag | [src/llamafactory/train/sft/trainer.py:144-148](), [src/llamafactory/train/rm/trainer.py:81-85]() |
| `compute_loss()` | Stage-specific loss computation | [src/llamafactory/train/sft/trainer.py:151-162](), [src/llamafactory/train/rm/trainer.py:88-110]() |

**Sources:** [src/llamafactory/train/pt/trainer.py:72-89](), [src/llamafactory/train/sft/trainer.py:131-148](), [src/llamafactory/train/rm/trainer.py:68-85](), [src/llamafactory/train/dpo/trainer.py:126-143](), [src/llamafactory/train/kto/trainer.py:123-141]()

---

## Stage-Specific Trainer Implementations

### Pre-Training (PT): CustomTrainer

**File:** [src/llamafactory/train/pt/trainer.py]()

**Purpose:** Continued pre-training on unlabeled text data using causal language modeling.

**Key Features:**
- Supports FP8 environment configuration via `configure_fp8_environment` [src/llamafactory/train/pt/trainer.py:46-47]().
- Patches the accelerator for FP8 backends like Transformer Engine [src/llamafactory/train/pt/trainer.py:48-49]().
- Automatically adds `SaveProcessorCallback` for multimodal models [src/llamafactory/train/pt/trainer.py:60-60]().

---

### Supervised Fine-Tuning (SFT): CustomSeq2SeqTrainer

**File:** [src/llamafactory/train/sft/trainer.py]()

**Purpose:** Fine-tune models on instruction-response pairs with support for generative evaluation metrics.

**Key Features:**
- Inherits from `Seq2SeqTrainer` to compute BLEU and ROUGE [src/llamafactory/train/sft/trainer.py:47-48]().
- Supports specialized loss functions like **DFT** (Data Filtering Training), **EAFT**, and **ASFT** [src/llamafactory/train/sft/trainer.py:108-125]().
- Implements `prediction_step` to remove prompt parts from generated tokens during evaluation [src/llamafactory/train/sft/trainer.py:165-173]().

**Sources:** [src/llamafactory/train/sft/trainer.py:47-173]()

---

### Reward Modeling (RM): PairwiseTrainer

**File:** [src/llamafactory/train/rm/trainer.py]()

**Purpose:** Train reward models by learning preference rankings from chosen/rejected pairs.

**Key Features:**
- Computes pairwise ranking loss by comparing scores of chosen vs. rejected responses [src/llamafactory/train/rm/trainer.py:91-110]().
- Overrides `_save` to handle state dict pruning for safetensors [src/llamafactory/train/rm/trainer.py:113-131]().
- Implements `save_predictions` to output scores in JSONL format [src/llamafactory/train/rm/trainer.py:133-150]().

**Loss Computation:**
The trainer extracts values from the value head and gathers scores at the last token position of the sequence [src/llamafactory/train/rm/trainer.py:102-103]().

**Sources:** [src/llamafactory/train/rm/trainer.py:43-150]()

---

### PPO Training: CustomPPOTrainer

**File:** [src/llamafactory/train/ppo/trainer.py]()

**Purpose:** Reinforcement learning from human feedback using Proximal Policy Optimization.

**Key Features:**
- Orchestrates four models: Policy, Reference, Reward, and Value [src/llamafactory/train/ppo/workflow.py:46-53]().
- Implements `ppo_train` to manage the experience collection and optimization cycles [src/llamafactory/train/ppo/trainer.py:200-200]().
- Supports reward retrieval from external HTTP servers [src/llamafactory/train/ppo/ppo_utils.py:46-46]().

**Sources:** [src/llamafactory/train/ppo/trainer.py:64-167](), [src/llamafactory/train/ppo/workflow.py:34-80]()

---

### Preference Learning: DPO, ORPO, SimPO

**File:** [src/llamafactory/train/dpo/trainer.py]()

**Trainer Class:** `CustomDPOTrainer`

**Purpose:** Learn from preference data without explicit reward models using various preference loss functions.

**Supported Loss Types:**
- **ORPO**: Odds Ratio Preference Optimization [src/llamafactory/train/dpo/trainer.py:150-158]().
- **SimPO**: Simple Preference Optimization [src/llamafactory/train/dpo/trainer.py:160-166]().
- **BCO**: Binary Classifier Optimization [src/llamafactory/train/dpo/trainer.py:168-185]().

**Key Features:**
- Handles reference model preparation for DeepSpeed and FSDP [src/llamafactory/train/dpo/trainer.py:95-109]().
- Supports supervised fine-tuning (SFT) loss mixing via `pref_ftx` [src/llamafactory/train/dpo/trainer.py:81-81]().

**Sources:** [src/llamafactory/train/dpo/trainer.py:44-185]()

---

### Kahneman-Tversky Optimization (KTO): CustomKTOTrainer

**File:** [src/llamafactory/train/kto/trainer.py]()

**Purpose:** Learn from binary feedback (desirable/undesirable) without paired comparisons.

**Key Features:**
- Implements the KTO forward pass to compute log probabilities for both policy and reference models [src/llamafactory/train/kto/trainer.py:149-180]().
- Supports weights for chosen and rejected examples via `kto_chosen_weight` and `kto_rejected_weight` [src/llamafactory/train/kto/trainer.py:78-79]().

**Sources:** [src/llamafactory/train/kto/trainer.py:43-180]()

---

## Workflow Orchestration

The training workflows (e.g., `run_sft`, `run_ppo`) act as the glue between model loading, data processing, and trainer initialization.

### Workflow Execution Flow

"Workflow Execution Flow"
```mermaid
graph LR
    subgraph "Setup_Phase"
        LT["load_tokenizer()"]
        GT["get_template_and_fix_tokenizer()"]
        GD["get_dataset()"]
        LM["load_model()"]
    end
    
    subgraph "Initialization_Phase"
        DC["DataCollator"]
        TR["Trainer Class"]
    end
    
    subgraph "Execution_Phase"
        Train["trainer.train()"]
        Eval["trainer.evaluate()"]
        Save["trainer.save_model()"]
    end
    
    LT --> GT --> GD
    GD --> DC
    LM --> TR
    DC --> TR
    TR --> Train --> Save
    Save --> Eval
```

### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level training concepts to specific classes and functions in the LlamaFactory codebase.

"Bridge: Natural Language to Code Entity Space"
```mermaid
graph TD
    SFT["Supervised Fine-Tuning"] --- CS2S["CustomSeq2SeqTrainer<br/>sft/trainer.py"]
    RLHF["Reinforcement Learning"] --- CPPO["CustomPPOTrainer<br/>ppo/trainer.py"]
    DPO["Direct Preference Optimization"] --- CDPO["CustomDPOTrainer<br/>dpo/trainer.py"]
    
    CS2S --- SFTWF["run_sft()<br/>sft/workflow.py"]
    CPPO --- PPOWF["run_ppo()<br/>ppo/workflow.py"]
    CDPO --- DPOWF["run_dpo()<br/>dpo/workflow.py"]
    
    SFTWF --- SM["SFTDataCollatorWith4DAttentionMask<br/>data/collator.py"]
    DPOWF --- PM["PairwiseDataCollatorWithPadding<br/>data/collator.py"]
```

**Sources:** [src/llamafactory/train/sft/workflow.py:41-117](), [src/llamafactory/train/ppo/workflow.py:34-68](), [src/llamafactory/train/dpo/workflow.py:35-77](), [src/llamafactory/train/rm/workflow.py:35-61]()

---

# Page: Custom Optimizers

# Custom Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/adam_mini/qwen2_full_sft.yaml](examples/extras/adam_mini/qwen2_full_sft.yaml)
- [examples/extras/badam/llama3_full_sft.yaml](examples/extras/badam/llama3_full_sft.yaml)
- [examples/extras/fsdp_qlora/llama3_lora_sft.yaml](examples/extras/fsdp_qlora/llama3_lora_sft.yaml)
- [examples/extras/galore/llama3_full_sft.yaml](examples/extras/galore/llama3_full_sft.yaml)
- [examples/extras/llama_pro/llama3_freeze_sft.yaml](examples/extras/llama_pro/llama3_freeze_sft.yaml)
- [examples/extras/loraplus/llama3_lora_sft.yaml](examples/extras/loraplus/llama3_lora_sft.yaml)
- [examples/extras/mod/llama3_full_sft.yaml](examples/extras/mod/llama3_full_sft.yaml)
- [examples/extras/pissa/llama3_lora_sft.yaml](examples/extras/pissa/llama3_lora_sft.yaml)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



## Purpose and Scope

This page documents the custom optimizer implementations in LlamaFactory that enable memory-efficient training of large language models. These optimizers reduce memory consumption during training through techniques like gradient projection, block-wise updates, and adaptive learning rates. For information about training stages and overall training architecture, see [Training Stages and Trainers](6.1). For configuration of training arguments, see [Argument Types and Validation](3.1).

## System Integration

Custom optimizers are created during trainer initialization and replace the standard optimizer from Hugging Face Transformers. The system supports advanced optimization algorithms: GaLore, APOLLO, BAdam, LoRA+, Adam-mini, and Muon.

### Optimizer Selection Flow

The logic for selecting and initializing these optimizers is centralized in `create_custom_optimizer` within `src/llamafactory/train/trainer_utils.py`.

```mermaid
graph TB
    subgraph "Trainer_Initialization"
        Trainer["CustomSeq2SeqTrainer<br/>CustomDPOTrainer<br/>CustomKTOTrainer<br/>CustomPPOTrainer<br/>PairwiseTrainer"]
    end
    
    subgraph "Optimizer_Creation"
        CreateOpt["create_optimizer()"]
        CreateCustom["create_custom_optimizer()"]
        
        CheckGalore{"finetuning_args<br/>.use_galore?"}
        CheckApollo{"finetuning_args<br/>.use_apollo?"}
        CheckBAdam{"finetuning_args<br/>.use_badam?"}
        CheckLoraPlus{"finetuning_args<br/>.loraplus_lr_ratio?"}
        
        GaloreFunc["_create_galore_optimizer()"]
        ApolloFunc["_create_apollo_optimizer()"]
        BAdamFunc["_create_badam_optimizer()"]
        LoraPlusFunc["_create_loraplus_optimizer()"]
        DefaultFunc["Trainer.get_optimizer_cls_and_kwargs()"]
    end
    
    subgraph "Optimizer_Types"
        GaloreOpt["GaLoreAdamW/<br/>GaLoreAdamW8bit/<br/>GaLoreAdafactor"]
        ApolloOpt["APOLLOAdamW"]
        BAdamOpt["Standard AdamW<br/>with BAdam hooks"]
        LoraPlusOpt["Standard AdamW<br/>with different LRs"]
        StandardOpt["Standard Optimizer"]
        DummyOpt["DummyOptimizer<br/>(layerwise mode)"]
    end
    
    Trainer --> CreateOpt
    CreateOpt --> CreateCustom
    
    CreateCustom --> CheckGalore
    CheckGalore -->|Yes| GaloreFunc
    CheckGalore -->|No| CheckApollo
    CheckApollo -->|Yes| ApolloFunc
    CheckApollo -->|No| CheckBAdam
    CheckBAdam -->|Yes| BAdamFunc
    CheckBAdam -->|No| CheckLoraPlus
    CheckLoraPlus -->|Yes| LoraPlusFunc
    CheckLoraPlus -->|No| DefaultFunc
    
    GaloreFunc -->|layerwise=True| DummyOpt
    GaloreFunc -->|layerwise=False| GaloreOpt
    ApolloFunc -->|layerwise=True| DummyOpt
    ApolloFunc -->|layerwise=False| ApolloOpt
    BAdamFunc --> BAdamOpt
    LoraPlusFunc --> LoraPlusOpt
    DefaultFunc --> StandardOpt
```

**Sources:** [src/llamafactory/train/trainer_utils.py:444-518](), [src/llamafactory/train/sft/trainer.py:95-98](), [src/llamafactory/train/dpo/trainer.py:119-122]()

## Optimizer Overview

| Optimizer | Memory Reduction | Key Technique | Use Case |
|-----------|-----------------|---------------|----------|
| **GaLore** | ~60% | Low-rank gradient projection | Full-parameter training with limited memory |
| **APOLLO** | ~50% | Adaptive low-rank optimizer | Memory-efficient full-parameter training |
| **BAdam** | ~40% | Block-wise parameter updates | Full training with reduced memory |
| **LoRA+** | N/A | Differential learning rates | Improved LoRA convergence |
| **Adam-mini** | ~40% | Reduced optimizer states | Memory-efficient training |
| **Muon** | Variable | Momentum-based optimization | Specialized training scenarios |

**Sources:** [src/llamafactory/hparams/finetuning_args.py:263-415]()

## GaLore (Gradient Low-Rank Projection)

### Overview
GaLore reduces memory consumption by projecting gradients into a low-rank subspace before applying optimizer updates. This allows full-parameter training with a memory footprint comparable to LoRA.

### Architecture
The implementation differentiates between standard and layerwise modes. In layerwise mode, a `DummyOptimizer` is returned while actual updates happen via hooks.

```mermaid
flowchart TD
    subgraph "Parameter_Selection"
        Model["Model Layers"]
        FindLinear["find_all_linear_modules()"]
        TargetCheck{"Module name<br/>in galore_target?"}
        GaloreParams["galore_params[]"]
        OtherParams["decay_params[]<br/>nodecay_params[]"]
    end
    
    subgraph "Optimizer_Configuration"
        LayerwiseCheck{"galore_layerwise?"}
        
        subgraph "Layerwise_Mode"
            CreatePerParam["Create optimizer<br/>per parameter"]
            RegisterHook["Register post_accumulate_grad_hook"]
            DummyOptimizer["DummyOptimizer"]
        end
        
        subgraph "Normal_Mode"
            ParamGroups["Create param_groups:<br/>1. nodecay_params<br/>2. decay_params<br/>3. galore_params"]
            GaloreOptClass["GaLoreAdamW/<br/>GaLoreAdamW8bit/<br/>GaLoreAdafactor"]
        end
    end
    
    subgraph "GaLore_Configuration"
        GaloreKwargs["rank: galore_rank<br/>update_proj_gap: update_interval<br/>scale: galore_scale<br/>proj_type: galore_proj_type"]
    end
    
    Model --> FindLinear
    FindLinear --> TargetCheck
    TargetCheck -->|Yes| GaloreParams
    TargetCheck -->|No| OtherParams
    
    GaloreParams --> LayerwiseCheck
    OtherParams --> LayerwiseCheck
    
    LayerwiseCheck -->|True| CreatePerParam
    CreatePerParam --> RegisterHook
    RegisterHook --> DummyOptimizer
    
    LayerwiseCheck -->|False| ParamGroups
    ParamGroups --> GaloreOptClass
    
    GaloreKwargs --> GaloreOptClass
    GaloreKwargs --> CreatePerParam
```

**Sources:** [src/llamafactory/train/trainer_utils.py:198-283]()

### Configuration Parameters
The `GaloreArguments` dataclass defines the configuration:
- `use_galore`: Enable GaLore optimizer [src/llamafactory/hparams/finetuning_args.py:266]().
- `galore_target`: Target modules for projection (default: `"all"`) [src/llamafactory/hparams/finetuning_args.py:267-275]().
- `galore_rank`: Rank of gradient projection (default: `16`) [src/llamafactory/hparams/finetuning_args.py:276-277]().
- `galore_layerwise`: Enable layer-wise updates (reduces peak memory but incompatible with gradient accumulation) [src/llamafactory/hparams/finetuning_args.py:289-290]().

## APOLLO Optimizer

### Overview
APOLLO (Adaptive Projected Low-rank Optimization) is similar to GaLore but uses adaptive projection matrices and different scaling strategies.

### Configuration Parameters
The `ApolloArguments` dataclass defines the configuration:
- `use_apollo`: Enable APOLLO optimizer [src/llamafactory/hparams/finetuning_args.py:305]().
- `apollo_target`: Target modules for projection [src/llamafactory/hparams/finetuning_args.py:306-314]().
- `apollo_rank`: Rank of projection (default: `16`) [src/llamafactory/hparams/finetuning_args.py:315-316]().
- `apollo_proj`: Projection algorithm (`svd` or `random`) [src/llamafactory/hparams/finetuning_args.py:321-327]().

**Sources:** [src/llamafactory/hparams/finetuning_args.py:302-349]()

## BAdam (Block-wise Adaptive Adam)

### Overview
BAdam reduces memory by updating only a subset (block) of parameters at each step, cycling through blocks according to a switch strategy.

### Configuration Parameters
- `use_badam`: Enable BAdam [src/llamafactory/hparams/finetuning_args.py:356]().
- `badam_mode`: Update mode (`layer` or `ratio`) [src/llamafactory/hparams/finetuning_args.py:357-363]().
- `badam_switch_mode`: Strategy for switching blocks (`ascending`, `descending`, `random`, `fixed`) [src/llamafactory/hparams/finetuning_args.py:369-375]().
- `badam_switch_interval`: Steps between block switches (default: `50`) [src/llamafactory/hparams/finetuning_args.py:376-377]().

**Sources:** [src/llamafactory/hparams/finetuning_args.py:353-400]()

## LoRA+ Learning Rate Strategy

LoRA+ uses differential learning rates for LoRA A and B matrices to improve convergence.

### Learning Rate Assignment
| Parameter Type | Learning Rate | Weight Decay |
|----------------|---------------|--------------|
| LoRA A matrices | `learning_rate` | `weight_decay` |
| LoRA B matrices | `learning_rate * loraplus_lr_ratio` | `weight_decay` |
| LoRA embedding | `loraplus_lr_embedding` | `weight_decay` |

**Sources:** [src/llamafactory/train/trainer_utils.py:375-404]()

## DummyOptimizer Pattern

The `DummyOptimizer` is a placeholder used when the actual optimization is handled by parameter hooks (layerwise GaLore/APOLLO).

```python
class DummyOptimizer(torch.optim.Optimizer):
    def __init__(self, lr: float = 1e-3, optimizer_dict: Optional[dict] = None) -> None:
        dummy_tensor = torch.randn(1, 1)
        self.optimizer_dict = optimizer_dict
        super().__init__([dummy_tensor], {"lr": lr})

    def zero_grad(self, set_to_none: bool = True) -> None:
        pass

    def step(self, closure: Optional[Callable] = None) -> Optional[float]:
        pass
```

### Layerwise Execution Flow
When layerwise mode is enabled, the system registers a `post_accumulate_grad_hook` on each parameter.

```mermaid
sequenceDiagram
    participant Trainer as Trainer Loop
    participant Hook as post_accumulate_grad_hook
    participant SubOpt as Per-Param Optimizer
    participant Dummy as DummyOptimizer
    
    Trainer->>Trainer: Backward Pass
    Note right of Trainer: Gradient reaches Param X
    Trainer->>Hook: Trigger Hook(Param X)
    Hook->>SubOpt: step()
    Hook->>SubOpt: zero_grad()
    Note right of Hook: Update completed for Param X
    
    Trainer->>Dummy: step()
    Note right of Dummy: No-op
    Trainer->>Dummy: zero_grad()
    Note right of Dummy: No-op
```

**Sources:** [src/llamafactory/train/trainer_utils.py:68-84](), [src/llamafactory/train/trainer_utils.py:246-270]()

## Additional Optimizers

### Adam-mini
Enabled via `use_adam_mini=True`. It reduces memory by partitioning optimizer states across parameters.
**Sources:** [src/llamafactory/hparams/finetuning_args.py:404-406]()

### Muon
Enabled via `use_muon=True`. It utilizes momentum-based orthogonalization for weight updates.
**Sources:** [src/llamafactory/hparams/finetuning_args.py:407-415]()

---

# Page: Training Callbacks and Monitoring

# Training Callbacks and Monitoring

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



This page explains the callback system used during training, including built-in callbacks for logging, checkpointing, and integration with external monitoring services like Weights & Biases (WandB) and SwanLab.

**Scope**: This page covers callback lifecycle, logging mechanisms, progress tracking, checkpoint management, and external monitoring integrations. For information about training stages and trainer implementations, see [6.1 Training Stages and Trainers](). For distributed training configurations, see [6.4 Distributed Training]().

---

## Overview

LlamaFactory uses the HuggingFace Transformers callback system to inject custom behavior at specific points during training. Callbacks are registered with trainers and receive notifications at lifecycle events (e.g., `on_train_begin`, `on_step_end`, `on_save`).

### Callback Architecture

```mermaid
graph TB
    subgraph "Trainer Initialization"
        Trainer["Trainer (Base Class)"]
        CallbackHandler["CallbackHandler"]
        DefaultCallbacks["DEFAULT_CALLBACKS"]
    end
    
    subgraph "Built-in Callbacks"
        FixValueHead["FixValueHeadModelCallback"]
        SaveProcessor["SaveProcessorCallback"]
        PissaConvert["PissaConvertCallback"]
        LogCallback["LogCallback"]
        ReporterCallback["ReporterCallback"]
        TorchProfiler["TorchProfilerCallback"]
        ModuleProfiler["ModuleProfilerCallback"]
    end
    
    subgraph "External Integration Callbacks"
        SwanLabExt["SwanLabCallbackExtension"]
        WandBCallback["WandB Integration"]
        BAdamCallback["BAdamCallback"]
    end
    
    subgraph "Lifecycle Events"
        OnInit["on_init_end"]
        OnTrainBegin["on_train_begin"]
        OnStepEnd["on_step_end"]
        OnLog["on_log"]
        OnSave["on_save"]
        OnTrainEnd["on_train_end"]
    end
    
    Trainer --> CallbackHandler
    DefaultCallbacks --> CallbackHandler
    
    FixValueHead --> CallbackHandler
    SaveProcessor --> CallbackHandler
    PissaConvert --> CallbackHandler
    LogCallback --> CallbackHandler
    ReporterCallback --> CallbackHandler
    TorchProfiler --> CallbackHandler
    ModuleProfiler --> CallbackHandler
    
    SwanLabExt --> CallbackHandler
    WandBCallback --> CallbackHandler
    BAdamCallback --> CallbackHandler
    
    CallbackHandler --> OnInit
    CallbackHandler --> OnTrainBegin
    CallbackHandler --> OnStepEnd
    CallbackHandler --> OnLog
    CallbackHandler --> OnSave
    CallbackHandler --> OnTrainEnd
```

**Sources**: [src/llamafactory/train/callbacks.py:27-32]() , [src/llamafactory/train/tuner.py:73-89]()

---

## Built-in Callbacks

### FixValueHeadModelCallback

Used in PPO and reward modeling stages to properly save checkpoints containing value head weights. The value head is a separate component that needs special handling during serialization.

**Key Functions**:
- `fix_valuehead_checkpoint()` [src/llamafactory/train/callbacks.py:55-98](): Splits state dict into decoder and value head components.
- Handles three cases: full tuning, LoRA tuning, and DeepSpeed Zero3.
- Saves value head weights to separate files defined by `V_HEAD_SAFE_WEIGHTS_NAME` or `V_HEAD_WEIGHTS_NAME` [src/llamafactory/extras/constants.py:25-25]().

```mermaid
flowchart LR
    OnSave["on_save Event"]
    CheckShould["Check args.should_save"]
    GetStateDict["Get Model State Dict"]
    SplitDict["Split State Dict"]
    SaveDecoder["Save Decoder to<br/>pytorch_model.bin"]
    SaveVHead["Save Value Head to<br/>value_head.safetensors"]
    
    OnSave --> CheckShould
    CheckShould -->|Yes| GetStateDict
    GetStateDict --> SplitDict
    SplitDict --> SaveDecoder
    SplitDict --> SaveVHead
    
    subgraph "State Dict Keys"
        FullKeys["Full: model.layers.*<br/>v_head.summary.*"]
        LoRAKeys["LoRA: v_head.summary.*"]
        DS3Keys["DS3: pretrained_model.*<br/>v_head.summary.*"]
    end
```

**Sources**: [src/llamafactory/train/callbacks.py:55-111]() , [src/llamafactory/extras/constants.py:25-25]()

---

### SaveProcessorCallback

Saves multimodal processors (image/audio/video) alongside model checkpoints. Required for models that process non-text inputs.

**Implementation**:
- `on_save()` [src/llamafactory/train/callbacks.py:121-124](): Saves processor at each checkpoint directory.
- `on_train_end()` [src/llamafactory/train/callbacks.py:127-129](): Saves processor at final output directory.

**Usage**: Automatically added in trainers when a processor is provided, such as in `CustomSeq2SeqTrainer` [src/llamafactory/train/sft/trainer.py:79-79]() or `CustomDPOTrainer` [src/llamafactory/train/dpo/trainer.py:112-112]().

**Sources**: [src/llamafactory/train/callbacks.py:114-131]() , [src/llamafactory/train/sft/trainer.py:79-79]()

---

### PissaConvertCallback

Handles lifecycle management for PiSSA (Principal Singular values and Singular vectors Adaptation) adapters, specifically converting them to normal LoRA adapters during training.

**Workflow**:
1. `on_train_begin()` [src/llamafactory/train/callbacks.py:136-146](): Saves initial PiSSA adapter to `pissa_init/`.
2. `on_train_end()` [src/llamafactory/train/callbacks.py:148-183](): Performs conversion and creates directories:
   - `pissa_init/`: Original initialization.
   - `pissa_backup/`: Backup with `init_lora_weights=True`.
   - `pissa_converted/`: Converted LoRA adapter.

**Sources**: [src/llamafactory/train/callbacks.py:132-183]() , [src/llamafactory/train/tuner.py:74-75]()

---

## LogCallback: Progress Tracking and Logging

The `LogCallback` class [src/llamafactory/train/callbacks.py:185-352]() is the primary mechanism for tracking training progress and writing logs.

### Architecture

```mermaid
flowchart TD
    subgraph "LogCallback State"
        StartTime["start_time: float"]
        CurSteps["cur_steps: int"]
        MaxSteps["max_steps: int"]
        ElapsedTime["elapsed_time: str"]
        RemainingTime["remaining_time: str"]
        ThreadPool["thread_pool: ThreadPoolExecutor"]
    end
    
    subgraph "Lifecycle Hooks"
        OnInit["on_init_end<br/>Delete old logs"]
        OnTrainBegin["on_train_begin<br/>Reset & create pool"]
        OnLog["on_log<br/>Calculate timing & write"]
        OnStepEnd["on_step_end<br/>Check abort signal"]
        OnTrainEnd["on_train_end<br/>Close thread pool"]
    end
    
    subgraph "Output"
        TrainerLog["trainer_log.jsonl"]
        Console["Console Output"]
        WebUI["Web UI Display"]
    end
    
    StartTime --> OnTrainBegin
    OnTrainBegin --> ThreadPool
    OnLog --> ElapsedTime
    OnLog --> RemainingTime
    OnLog --> TrainerLog
    OnLog --> Console
    OnLog --> WebUI
    OnStepEnd -.->|SIGABRT| Abort["Abort Training"]
    OnTrainEnd --> ThreadPool
```

**Sources**: [src/llamafactory/train/callbacks.py:185-352]()

### Logged Metrics

The `on_log()` method [src/llamafactory/train/callbacks.py:283-321]() tracks and writes the following metrics:

| Metric | Description | Source |
|--------|-------------|--------|
| `current_steps` | Current training step | `state.global_step` |
| `total_steps` | Maximum training steps | `state.max_steps` |
| `loss` | Training loss | `state.log_history[-1]` |
| `lr` | Learning rate | `state.log_history[-1]` |
| `epoch` | Current epoch | `state.log_history[-1]` |
| `percentage` | Progress percentage | Calculated from `global_step` |
| `elapsed_time` | Time since start | Calculated from `start_time` |
| `remaining_time` | Estimated remaining | Calculated from step rate |
| `vram_allocated` | GPU memory allocated (GB) | `get_peak_memory()` [src/llamafactory/extras/misc.py:26-26]() |

**Log Format**: Each entry is a JSON line in `trainer_log.jsonl` [src/llamafactory/extras/constants.py:35-35]().

**Sources**: [src/llamafactory/train/callbacks.py:283-321]() , [src/llamafactory/extras/constants.py:35-35]()

### Web UI Integration

When `LLAMABOARD_ENABLED=1`, `LogCallback` integrates with the LLaMA Board web interface:

- Registers signal handler for `SIGABRT` [src/llamafactory/train/callbacks.py:202]() to allow abort via web UI.
- Captures console output using `LoggerHandler` [src/llamafactory/train/callbacks.py:203]().
- Formats console output with key metrics for real-time display [src/llamafactory/train/callbacks.py:313-318]().

**Sources**: [src/llamafactory/train/callbacks.py:200-205]() , [src/llamafactory/train/callbacks.py:312-318]()

---

## External Monitoring Integration

### ReporterCallback

The `ReporterCallback` class [src/llamafactory/train/callbacks.py:354-398]() integrates with external experiment tracking services by updating their configurations at the start of training.

**Supported Services**:
- **WandB** (Weights & Biases): Standard HuggingFace integration, enhanced by `ReporterCallback` to include model/data arguments [src/llamafactory/train/callbacks.py:371-385]().
- **SwanLab**: Custom integration enabled via `use_swanlab` [src/llamafactory/hparams/finetuning_args.py:440-440]().

```mermaid
flowchart LR
    subgraph "Configuration"
        ModelArgs["ModelArguments"]
        DataArgs["DataArguments"]
        FinetuneArgs["FinetuningArguments"]
        GenArgs["GeneratingArguments"]
    end
    
    subgraph "ReporterCallback"
        OnTrainBegin["on_train_begin"]
        CheckWandB["Check 'wandb' in<br/>args.report_to"]
        CheckSwanLab["Check<br/>use_swanlab"]
    end
    
    subgraph "External Services"
        WandBUpdate["wandb.config.update()"]
        SwanLabUpdate["swanlab.config.update()"]
    end
    
    ModelArgs --> OnTrainBegin
    DataArgs --> OnTrainBegin
    FinetuneArgs --> OnTrainBegin
    GenArgs --> OnTrainBegin
    
    OnTrainBegin --> CheckWandB
    OnTrainBegin --> CheckSwanLab
    
    CheckWandB -->|Yes| WandBUpdate
    CheckSwanLab -->|Yes| SwanLabUpdate
```

**Sources**: [src/llamafactory/train/callbacks.py:354-398]()

---

### SwanLab Integration

SwanLab is configured through `SwanLabArguments` (part of `FinetuningArguments`) [src/llamafactory/hparams/finetuning_args.py:439-476]() and initialized via `get_swanlab_callback()` [src/llamafactory/train/trainer_utils.py:738-781]().

**SwanLabCallbackExtension**:
The integration uses a custom `SwanLabCallbackExtension` [src/llamafactory/train/trainer_utils.py:755-780]() that captures the run's public URL and saves it to `swanlab_config.json` [src/llamafactory/extras/constants.py:36-36]().

**Sources**: [src/llamafactory/train/trainer_utils.py:738-781]() , [src/llamafactory/hparams/finetuning_args.py:439-476]()

---

## Checkpoint Management

### Checkpoint Saving Flow

```mermaid
sequenceDiagram
    participant Trainer
    participant CallbackHandler
    participant FixValueHead as FixValueHeadModelCallback
    participant SaveProc as SaveProcessorCallback
    participant LogCallback
    participant Filesystem
    
    Trainer->>Trainer: Reach save_steps
    Trainer->>CallbackHandler: on_save()
    
    alt Value Head Model (PPO/RM)
        CallbackHandler->>FixValueHead: on_save()
        FixValueHead->>FixValueHead: fix_valuehead_checkpoint()
        FixValueHead->>Filesystem: Save decoder to<br/>checkpoint-N/
        FixValueHead->>Filesystem: Save value head to<br/>checkpoint-N/value_head.*
    end
    
    alt Multimodal Model
        CallbackHandler->>SaveProc: on_save()
        SaveProc->>Filesystem: processor.save_pretrained()<br/>checkpoint-N/
    end
    
    CallbackHandler->>LogCallback: on_save()
    Note over LogCallback: Asynchronous log writing
```

**Sources**: [src/llamafactory/train/callbacks.py:100-129]() , [src/llamafactory/train/callbacks.py:320-321]()

---

## BAdam Callback Integration

The BAdam optimizer requires a special callback to handle gradient clipping for partial-parameter updates. Trainers conditionally add the `BAdamCallback` when `use_badam` is enabled [src/llamafactory/train/sft/trainer.py:81-85]().

**Sources**: [src/llamafactory/train/sft/trainer.py:81-85]() , [src/llamafactory/train/tuner.py:80-82]()

---

## Callback Lifecycle Summary

| Lifecycle Event | LogCallback Action | FixValueHead Action | PissaConvert Action |
|:---|:---|:---|:---|
| `on_init_end` | Delete old logs [src/llamafactory/train/callbacks.py:200]() | - | - |
| `on_train_begin` | Reset metrics [src/llamafactory/train/callbacks.py:227]() | - | Save initial PiSSA [src/llamafactory/train/callbacks.py:136]() |
| `on_step_end` | Check abort signal [src/llamafactory/train/callbacks.py:249]() | - | - |
| `on_log` | Calculate & write [src/llamafactory/train/callbacks.py:283]() | - | - |
| `on_save` | - | Split & save weights [src/llamafactory/train/callbacks.py:104]() | - |
| `on_train_end` | Close thread pool [src/llamafactory/train/callbacks.py:341]() | - | Convert PiSSA [src/llamafactory/train/callbacks.py:148]() |

**Sources**: [src/llamafactory/train/callbacks.py:185-352]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/accelerate/fsdp2_config.yaml](examples/accelerate/fsdp2_config.yaml)
- [examples/accelerate/fsdp_config.yaml](examples/accelerate/fsdp_config.yaml)
- [examples/accelerate/fsdp_config_offload.yaml](examples/accelerate/fsdp_config_offload.yaml)
- [examples/ascend/qwen3vlmoe_lora_sft_fsdp.yaml](examples/ascend/qwen3vlmoe_lora_sft_fsdp.yaml)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/model_utils/checkpointing.py](src/llamafactory/model/model_utils/checkpointing.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/hyper_parallel/__init__.py](src/llamafactory/train/hyper_parallel/__init__.py)
- [src/llamafactory/train/hyper_parallel/trainer.py](src/llamafactory/train/hyper_parallel/trainer.py)
- [src/llamafactory/train/hyper_parallel/workflow.py](src/llamafactory/train/hyper_parallel/workflow.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [tests/model/model_utils/test_checkpointing.py](tests/model/model_utils/test_checkpointing.py)

</details>



## Purpose and Scope

This page covers LlamaFactory's distributed training infrastructure, including configuration and usage of data parallel strategies: **Data Distributed Parallel (DDP)**, **Fully Sharded Data Parallel (FSDP/FSDP2)**, **DeepSpeed ZeRO**, **Ray Integration**, and **HyperParallel**. It explains how to launch distributed training, configure each strategy, and navigate compatibility constraints with other features.

For information about training stages and trainer implementations, see [Training Stages and Trainers](6.1). For custom optimizer configuration in distributed settings, see [Custom Optimizers](6.2).

---

## Overview of Distributed Strategies

LlamaFactory supports multiple distributed training strategies, each with different trade-offs between memory efficiency, communication overhead, and ease of use:

| Strategy | Memory Efficiency | Communication | Use Case |
|----------|------------------|---------------|----------|
| **DDP** | Low (full model replica per GPU) | Gradient synchronization only | Multi-GPU on single node, small models |
| **FSDP** | High (shards parameters, gradients, optimizer states) | Parameter gathering per layer | Large models across multiple GPUs |
| **DeepSpeed ZeRO** | Highest (configurable sharding levels) | Configurable based on ZeRO stage | Very large models, MoE architectures |
| **HyperParallel** | Specialized | Sequence/Context Parallelism | Ultra-long sequence lengths |
| **Ray** | Managed Cluster | Distributed Task Orchestration | Large-scale multi-node clusters |

The system automatically detects the training mode based on launch method and configuration. All custom trainers inherit distributed training capabilities from `transformers.Trainer` [src/llamafactory/train/trainer_utils.py:27]().

---

## Distributed Training Detection and Flow

The training execution flow begins in `src/llamafactory/train/tuner.py`, which handles both standard and Ray-based launches.

```mermaid
graph TD
    subgraph "Launch Entry Points"
        A["run_exp()"] --> B{"ray_args.use_ray?"}
        B -- "Yes" --> C["_ray_training_function()"]
        B -- "No" --> D["_training_function()"]
    end

    subgraph "Training Logic (tuner.py)"
        D --> E["get_train_args(args)"]
        E --> F{"Stage & Mode?"}
        
        F -- "sft + hyper_parallel" --> G["run_sft_hp()"]
        F -- "mcore_adapter" --> H["run_pt/sft/dpo_mca()"]
        F -- "Standard Stages" --> I["run_pt/sft/rm/ppo/dpo/kto()"]
    end

    subgraph "Cleanup"
        G & H & I --> J{"Ray Initialized?"}
        J -- "No" --> K["dist.destroy_process_group()"]
    end
```

**Diagram: tuner.py Execution Flow**

**Sources:** [src/llamafactory/train/tuner.py:146-157](), [src/llamafactory/train/tuner.py:68-134](), [src/llamafactory/train/tuner.py:139-144]()

---

## Ray Integration

Ray allows LlamaFactory to scale training across a cluster of nodes. It is configured via `RayArguments` [src/llamafactory/hparams/training_args.py:40-59]().

### Configuration Parameters
- `ray_num_workers`: Number of workers for Ray training. Default is 1 worker [src/llamafactory/hparams/training_args.py:43-46]().
- `ray_init_kwargs`: Arguments passed to `ray.init` [src/llamafactory/hparams/training_args.py:47-50]().
- `master_addr` / `master_port`: Network configuration for `init_process_group` [src/llamafactory/hparams/training_args.py:51-58]().

Ray workers are managed using `PlacementGroup` to ensure proper resource allocation across the cluster [src/llamafactory/train/trainer_utils.py:51-56]().

**Sources:** [src/llamafactory/hparams/training_args.py:40-66](), [src/llamafactory/train/trainer_utils.py:51-56]()

---

## DeepSpeed ZeRO Integration

DeepSpeed is enabled by providing a configuration file path in the training arguments.

### ZeRO-3 Specific Handling
When `is_deepspeed_zero3_enabled()` is true [src/llamafactory/train/trainer_utils.py:28](), LlamaFactory provides utilities to fix checkpoints for valuehead models (used in RLHF). The `fix_valuehead_checkpoint` function handles the specific `state_dict` structure where parameters may be prefixed with `pretrained_model.` under DeepSpeed ZeRO-3 [src/llamafactory/train/callbacks.py:55-68]().

### Optimizer Handling
For algorithms like GaLore or APOLLO, LlamaFactory uses a `DummyOptimizer` [src/llamafactory/train/trainer_utils.py:68-73](). This is crucial because these algorithms manage their own parameter updates, and the `DummyOptimizer` prevents standard optimizers from interfering while maintaining compatibility with the `Trainer` loop [src/llamafactory/train/trainer_utils.py:78-85]().

**Sources:** [src/llamafactory/train/trainer_utils.py:28](), [src/llamafactory/train/trainer_utils.py:68-85](), [src/llamafactory/train/callbacks.py:55-68]()

---

## HyperParallel Integration

HyperParallel (HP) is a specialized distributed backend used for extremely long sequences, supporting Context Parallelism (CP) and FSDP2.

### Workflow and Preparation
The HP workflow overrides standard gradient checkpointing if activation optimization is enabled [src/llamafactory/train/hyper_parallel/workflow.py:41-59]().
- **Trainer**: Uses `HyperParallelTrainer` which inherits from `CustomSeq2SeqTrainer` [src/llamafactory/train/hyper_parallel/trainer.py:135-140]().
- **Model Preparation**: HP uses its own `fsdp2_prepare_model` and `cp_prepare_model` to wrap the model [src/llamafactory/train/hyper_parallel/trainer.py:178-182]().

### Data Handling
HP requires a specialized `_CPBatchRepeatedBatchSampler` to ensure that Context Parallel peers receive the same data samples [src/llamafactory/train/hyper_parallel/trainer.py:54-58]().

```mermaid
graph LR
    subgraph "HyperParallel Architecture"
        A["HyperParallelTrainer"] --> B["_prepare_model_for_hyper_parallel"]
        B --> C["cp_prepare_model"]
        C --> D["fsdp2_prepare_model"]
        A --> E["_CPBatchRepeatedBatchSampler"]
    end

    subgraph "Integration"
        E --> F["Repeat logical batches"]
        D --> G["HSDPModule / FSDP2"]
    end
```

**Diagram: HyperParallel Trainer Components**

**Sources:** [src/llamafactory/train/hyper_parallel/workflow.py:41-59](), [src/llamafactory/train/hyper_parallel/trainer.py:135-182](), [src/llamafactory/train/hyper_parallel/trainer.py:54-113]()

---

## FSDP and FP8 Training

LlamaFactory supports advanced memory saving via FSDP and FP8 precision.

### FP8 Arguments
The `Fp8Arguments` class defines the configuration for 8-bit floating point training [src/llamafactory/hparams/training_args.py:120-140]().
- `fp8`: Enables FP8 mixed precision training via HuggingFace Accelerate [src/llamafactory/hparams/training_args.py:123-129]().
- `fp8_backend`: Supports `auto`, `torchao`, `te` (Transformer Engine), and `msamp` [src/llamafactory/hparams/training_args.py:130-135]().
- `fp8_enable_fsdp_float8_all_gather`: Enables FP8 optimizations specifically for FSDP2 all-gather operations [src/llamafactory/hparams/training_args.py:136-139]().

### FSDP Configuration Example
FSDP is typically configured via an external YAML file. Key parameters include:
- `fsdp_sharding_strategy`: `FULL_SHARD` for maximum memory savings [examples/accelerate/fsdp_config.yaml:11]().
- `fsdp_auto_wrap_policy`: `TRANSFORMER_BASED_WRAP` to shard the model at layer boundaries [examples/accelerate/fsdp_config.yaml:6]().
- `fsdp_use_orig_params`: Set to `true` to allow FSDP to work with `torch.compile` or specific parameter groups [examples/accelerate/fsdp_config.yaml:14]().

**Sources:** [src/llamafactory/hparams/training_args.py:120-140](), [examples/accelerate/fsdp_config.yaml:1-26]()

---

## Gradient Checkpointing Optimizations

LlamaFactory provides multiple gradient checkpointing (GC) implementations to optimize VRAM usage.

- **Vanilla GC**: Standard PyTorch/Transformers implementation [src/llamafactory/model/model_utils/checkpointing.py:126]().
- **Unsloth GC**: A specialized implementation that saves VRAM by offloading hidden states to CPU RAM during the forward pass [src/llamafactory/model/model_utils/checkpointing.py:43-77]().
- **Custom GC**: Wraps the GC function to only apply it to trainable layers, which is essential for efficiency in LoRA or Freeze tuning [src/llamafactory/model/model_utils/checkpointing.py:80-103]().

**Sources:** [src/llamafactory/model/model_utils/checkpointing.py:43-136](), [tests/model/model_utils/test_checkpointing.py:49-53]()

---

## Distributed Compatibility Matrix

| Feature | Supported Backends | Notes |
| :--- | :--- | :--- |
| **GaLore / APOLLO** | DDP, FSDP | Uses `DummyOptimizer` to bypass standard steps [src/llamafactory/train/trainer_utils.py:68]() |
| **PiSSA** | DDP, FSDP, DeepSpeed | Requires `PissaConvertCallback` for adapter conversion [src/llamafactory/train/callbacks.py:132-134]() |
| **MoE Models** | DeepSpeed, FSDP2 | Expert kernels often require `use_v1_kernels` on NPU [examples/ascend/qwen3vlmoe_lora_sft_fsdp.yaml:6]() |
| **RLHF (PPO/DPO)** | All | Requires `FixValueHeadModelCallback` for value head saving [src/llamafactory/train/callbacks.py:100-101]() |

**Sources:** [src/llamafactory/train/trainer_utils.py:68-73](), [src/llamafactory/train/callbacks.py:132-134](), [src/llamafactory/train/callbacks.py:100-101](), [examples/ascend/qwen3vlmoe_lora_sft_fsdp.yaml:1-15]()

---

# Page: Inference and Deployment

# Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/css.py](src/llamafactory/webui/css.py)
- [tests/e2e/test_sglang.py](tests/e2e/test_sglang.py)

</details>



This document describes LlamaFactory's inference and deployment capabilities. It covers the inference engine architecture, available backends (HuggingFace, vLLM, SGLang, KTransformers), the unified `ChatModel` interface, and deployment options including CLI chat, API servers, and web interfaces.

For information about training models, see [Training System](#6). For model export and adapter merging, see [Model Export and Merging](#7.3). For detailed backend comparisons and configuration, see [Inference Engines](#7.1).

## Architecture Overview

LlamaFactory provides a flexible inference system that supports multiple backends through a unified interface. The system decouples the inference API from the underlying engine implementation, allowing users to switch between backends without code changes.

### Inference System Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["run_chat<br/>CLI Interface"]
        API["API Server<br/>OpenAI-compatible"]
        WebChat["WebChatModel<br/>webui/chatter.py"]
    end
    
    subgraph "Abstraction Layer"
        ChatModel["ChatModel<br/>chat/chat_model.py"]
        Methods["Methods:<br/>chat/achat<br/>stream_chat/astream_chat<br/>get_scores/aget_scores"]
    end
    
    subgraph "Engine Implementations"
        BaseEngine["BaseEngine<br/>base_engine.py<br/>Abstract Base Class"]
        HFEngine["HuggingfaceEngine<br/>hf_engine.py"]
        VLLMEngine["VllmEngine<br/>vllm_engine.py"]
        SGLangEngine["SGLangEngine<br/>sglang_engine.py"]
    end
    
    subgraph "Configuration"
        ModelArgs["ModelArguments<br/>infer_backend<br/>infer_dtype"]
        GenArgs["GeneratingArguments<br/>temperature, top_p<br/>max_new_tokens"]
    end
    
    subgraph "Underlying Frameworks"
        HF["Transformers<br/>PreTrainedModel.generate"]
        VLLM["vLLM<br/>AsyncLLMEngine"]
        SG["SGLang<br/>HTTP Server"]
    end
    
    CLI --> ChatModel
    API --> ChatModel
    WebChat --> ChatModel
    
    ChatModel --> Methods
    Methods --> BaseEngine
    
    BaseEngine --> HFEngine
    BaseEngine --> VLLMEngine
    BaseEngine --> SGLangEngine
    
    ModelArgs --> ChatModel
    GenArgs --> ChatModel
    
    HFEngine --> HF
    VLLMEngine --> VLLM
    SGLangEngine --> SG
```

**Sources:** [src/llamafactory/chat/chat_model.py:39-75](), [src/llamafactory/chat/base_engine.py:39-50](), [src/llamafactory/chat/hf_engine.py:44-52](), [src/llamafactory/chat/vllm_engine.py:46-54](), [src/llamafactory/chat/sglang_engine.py:46-65](), [src/llamafactory/webui/chatter.py:80-96]()

### Engine Selection Process

The inference backend is selected during `ChatModel` initialization based on the `infer_backend` parameter in `ModelArguments`:

```mermaid
flowchart TD
    Start["ChatModel Initialization"] --> GetArgs["get_infer_args"]
    GetArgs --> CheckBackend{"infer_backend?"}
    
    CheckBackend -->|hf| LoadHF["Import HuggingfaceEngine<br/>hf_engine.py"]
    CheckBackend -->|vllm| LoadVLLM["Import VllmEngine<br/>vllm_engine.py"]
    CheckBackend -->|sglang| LoadSGLang["Import SGLangEngine<br/>sglang_engine.py"]
    CheckBackend -->|other| Error["Raise NotImplementedError"]
    
    LoadHF --> CreateEngine["Create Engine Instance"]
    LoadVLLM --> CheckVLLM{"vLLM Available?"}
    LoadSGLang --> CheckSGLang{"SGLang Available?"}
    
    CheckVLLM -->|Yes| CreateEngine
    CheckVLLM -->|No| ImportError1["Raise ImportError:<br/>pip install vllm"]
    
    CheckSGLang -->|Yes| CreateEngine
    CheckSGLang -->|No| ImportError2["Raise ImportError:<br/>pip install sglang"]
    
    CreateEngine --> InitLoop["Initialize asyncio Event Loop<br/>_start_background_loop"]
    InitLoop --> Ready["ChatModel Ready"]
```

**Sources:** [src/llamafactory/chat/chat_model.py:47-80]()

## Base Engine Interface

All inference engines implement the `BaseEngine` abstract class, which defines three core async methods:

| Method | Purpose | Return Type | Use Case |
|--------|---------|-------------|----------|
| `chat()` | Generate complete response | `list[Response]` | Batch inference, single completion |
| `stream_chat()` | Generate token-by-token | `AsyncGenerator[str, None]` | Interactive chat, streaming responses |
| `get_scores()` | Score text sequences | `list[float]` | Reward modeling, ranking |

### Response Dataclass

Each engine returns `Response` objects containing:

```python
@dataclass
class Response:
    response_text: str           # Generated text
    response_length: int         # Number of generated tokens
    prompt_length: int          # Number of prompt tokens
    finish_reason: Literal["stop", "length"]  # Why generation ended
```

**Sources:** [src/llamafactory/chat/base_engine.py:31-37](), [src/llamafactory/chat/base_engine.py:64-98]()

## Inference Engine Implementations

### HuggingFace Engine

The `HuggingfaceEngine` uses the standard Transformers library for inference. It loads the model with `load_model()` and uses `PreTrainedModel.generate()` for text generation.

#### Key Features

- **Resource Loading**: Loads model and tokenizer using `load_model` and `load_tokenizer` [src/llamafactory/chat/hf_engine.py:54-61]().
- **Concurrency Control**: Uses `asyncio.Semaphore` to limit concurrent requests, defaulting to `MAX_CONCURRENT` environment variable [src/llamafactory/chat/hf_engine.py:70-70]().
- **Multimodal Support**: Processes images, videos, and audio placeholders through the `template.mm_plugin` [src/llamafactory/chat/hf_engine.py:87-116]().

**Sources:** [src/llamafactory/chat/hf_engine.py:44-71](), [src/llamafactory/chat/hf_engine.py:73-117]()

### vLLM Engine

The `VllmEngine` uses vLLM's `AsyncLLMEngine` for high-throughput inference with advanced optimizations like PagedAttention.

#### Key Features

- **High Throughput**: Uses `AsyncLLMEngine` for asynchronous request handling [src/llamafactory/chat/vllm_engine.py:105-105]().
- **LoRA Support**: Supports dynamic LoRA adapter loading via `LoRARequest` [src/llamafactory/chat/vllm_engine.py:106-109]().
- **Hardware Aware**: Automatically sets `tensor_parallel_size` based on `get_device_count()` [src/llamafactory/chat/vllm_engine.py:78-78]().

#### Architecture

```mermaid
flowchart TD
    subgraph "VllmEngine Initialization"
        Init["__init__"] --> LoadConfig["load_config<br/>Check quantization"]
        LoadConfig --> LoadTokenizer["load_tokenizer<br/>Get tokenizer + processor"]
        LoadTokenizer --> GetTemplate["get_template_and_fix_tokenizer<br/>Setup chat template"]
        GetTemplate --> BuildArgs["Build AsyncEngineArgs"]
        
        BuildArgs --> SetModel["model: model_name_or_path"]
        BuildArgs --> SetDtype["dtype: infer_dtype"]
        BuildArgs --> SetMaxLen["max_model_len: vllm_maxlen"]
        BuildArgs --> SetTP["tensor_parallel_size:<br/>get_device_count"]
        
        SetModel --> CreateEngine["AsyncLLMEngine.from_engine_args"]
        CreateEngine --> CheckAdapter{"Has Adapter?"}
        CheckAdapter -->|Yes| LoadAdapter["LoRARequest<br/>adapter_name_or_path"]
    end
```

**Sources:** [src/llamafactory/chat/vllm_engine.py:46-110](), [scripts/vllm_infer.py:108-125]()

### SGLang Engine

The `SGLangEngine` launches an SGLang HTTP server as a subprocess and communicates via REST API.

#### Key Features

- **Server-Based**: Launches subprocess with `launch_server_cmd()` and waits for it to be ready [src/llamafactory/chat/sglang_engine.py:87-116]().
- **Automatic Cleanup**: Uses `atexit` to terminate the server process when the engine is destroyed [src/llamafactory/chat/sglang_engine.py:112-112](), [src/llamafactory/chat/sglang_engine.py:130-139]().
- **TP Support**: Configurable tensor parallel size through `sglang_tp_size` [src/llamafactory/chat/sglang_engine.py:93-93]().

**Sources:** [src/llamafactory/chat/sglang_engine.py:46-129](), [src/llamafactory/chat/sglang_engine.py:130-139]()

## ChatModel Unified Interface

The `ChatModel` class provides a unified interface that abstracts engine differences. It supports both synchronous and asynchronous methods.

### Sync/Async Method Pairs

| Synchronous | Asynchronous | Description |
|-------------|--------------|-------------|
| `chat()` | `achat()` | Generate complete response(s) [src/llamafactory/chat/chat_model.py:81-108]() |
| `stream_chat()` | `astream_chat()` | Stream tokens as generated [src/llamafactory/chat/chat_model.py:110-144]() |
| `get_scores()` | `aget_scores()` | Score text sequences [src/llamafactory/chat/chat_model.py:145-161]() |

### Implementation Pattern

The synchronous methods use `asyncio.run_coroutine_threadsafe()` to bridge to the async engine implementations running on a background thread [src/llamafactory/chat/chat_model.py:77-79](), [src/llamafactory/chat/chat_model.py:92-95]().

**Sources:** [src/llamafactory/chat/chat_model.py:39-161]()

## Generation Configuration

Generation behavior is controlled by `GeneratingArguments`, which specifies decoding parameters like `temperature`, `top_p`, and `max_new_tokens`.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `do_sample` | `True` | Whether to use sampling or greedy decoding [src/llamafactory/hparams/generating_args.py:25-28]() |
| `temperature` | `0.95` | Modulates next token probabilities [src/llamafactory/hparams/generating_args.py:29-32]() |
| `top_p` | `0.7` | Nucleus sampling threshold [src/llamafactory/hparams/generating_args.py:33-40]() |
| `max_new_tokens` | `1024` | Maximum tokens to generate [src/llamafactory/hparams/generating_args.py:53-56]() |

**Sources:** [src/llamafactory/hparams/generating_args.py:22-69]()

## API and Web Interface

### OpenAI-Compatible API
The system provides an OpenAI-style API server defined in `src/llamafactory/api/chat.py`. It uses Pydantic models from `src/llamafactory/api/protocol.py` to ensure compatibility with standard clients.

- **Request Handling**: `_process_request` handles message mapping and multimodal content (images, videos, audio) [src/llamafactory/api/chat.py:73-168]().
- **Protocols**: Defines `ChatCompletionRequest` and `ChatCompletionResponse` to mirror OpenAI's interface [src/llamafactory/api/protocol.py:97-136]().

### Web UI Chatter
The `WebChatModel` class extends `ChatModel` to provide integration with the Gradio-based Web UI.

- **Model Management**: Handles dynamic loading and unloading of models via `load_model` and `unload_model` [src/llamafactory/webui/chatter.py:101-173]().
- **Interactive Chat**: Uses `stream` to provide real-time feedback in the Gradio `Chatbot` component [src/llamafactory/webui/chatter.py:193-210]().
- **Post-processing**: `_format_response` handles specialized formatting, such as rendering "thinking" blocks for reasoning models [src/llamafactory/webui/chatter.py:46-69]().

**Sources:** [src/llamafactory/api/chat.py:73-174](), [src/llamafactory/api/protocol.py:85-157](), [src/llamafactory/webui/chatter.py:80-173](), [src/llamafactory/webui/components/chatbot.py:49-92]()

## Batch Inference Script

For large-scale offline inference, LlamaFactory provides `scripts/vllm_infer.py` which uses the vLLM `LLM` engine (offline mode) for maximum performance.

### Batch Inference Pipeline

```mermaid
flowchart TD
    Start["vllm_infer.py"] --> GetArgs["get_infer_args"]
    GetArgs --> CreateLLM["Create LLM Instance<br/>vllm.LLM"]
    CreateLLM --> LoadDataset["get_dataset<br/>Load evaluation data"]
    LoadDataset --> BatchLoop{"For each batch"}
    BatchLoop --> PrepareInputs["Prepare Batch Inputs<br/>Regularize MM data"]
    PrepareInputs --> Generate["llm.generate<br/>sampling_params"]
    Generate --> Save["Write to .jsonl"]
    Save --> BatchLoop
```

**Sources:** [scripts/vllm_infer.py:47-152](), [scripts/vllm_infer.py:153-200]()

## Child Pages

For more specific details on inference components, refer to the following child pages:

- **[Inference Engines](#7.1)** — Detailed trade-offs between HF, vLLM, SGLang, and KTransformers.
- **[Chat Interface and API](#7.2)** — Documentation for the OpenAI-style API server and Gradio web interface.
- **[Model Export and Merging](#7.3)** — Instructions for merging LoRA adapters and exporting models for deployment.

---

# Page: Inference Engines

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [tests/e2e/test_sglang.py](tests/e2e/test_sglang.py)

</details>



## Purpose and Scope

This document describes the inference engine system in LlamaFactory, which provides multiple backends for model deployment and text generation. Inference engines handle model loading, prompt processing, and token generation with different optimization strategies. This page covers the architecture, available engines (HuggingFace, vLLM, SGLang, KTransformers), their trade-offs, and configuration options.

For information about the high-level chat interface that wraps these engines, see [Chat Interface and API](#7.2). For model loading and adapter configuration before inference, see [Model Loading Pipeline](#5.1) and [Adapter System (LoRA/QLoRA/OFT)](#5.2).

## Architecture Overview

All inference engines implement a common interface defined by `BaseEngine`, providing unified APIs regardless of the underlying implementation. The system selects an engine based on the `infer_backend` parameter [src/llamafactory/hparams/model_args.py:165-168]() and routes requests through the appropriate backend.

### Inference System Components

The following diagram maps the logical components to their respective classes and files in the codebase.

```mermaid
graph TB
    subgraph "User_APIs"
        CLI["llamafactory-cli chat"]
        APIServer["API Server"]
        WebUI["Web UI Chat"]
    end
    
    subgraph "Chat_Abstraction_Layer"
        ChatModel["ChatModel<br/>chat_model.py"]
        BaseEngine["BaseEngine<br/>base_engine.py"]
    end
    
    subgraph "Engine_Implementations"
        HFEngine["HuggingfaceEngine<br/>hf_engine.py"]
        VLLMEngine["VllmEngine<br/>vllm_engine.py"]
        SGLangEngine["SGLangEngine<br/>sglang_engine.py"]
    end
    
    subgraph "Backend_Libraries"
        Transformers["transformers<br/>model.generate()"]
        VLLM["vllm<br/>AsyncLLMEngine"]
        SGLang["sglang<br/>launch_server"]
    end
    
    CLI --> ChatModel
    APIServer --> ChatModel
    WebUI --> ChatModel
    
    ChatModel --> HFEngine
    ChatModel --> VLLMEngine
    ChatModel --> SGLangEngine
    
    HFEngine -- "inherits" --> BaseEngine
    VLLMEngine -- "inherits" --> BaseEngine
    SGLangEngine -- "inherits" --> BaseEngine
    
    HFEngine --> Transformers
    VLLMEngine --> VLLM
    SGLangEngine --> SGLang
```

**Sources:** [src/llamafactory/chat/hf_engine.py:44-52](), [src/llamafactory/chat/vllm_engine.py:46-54](), [src/llamafactory/chat/sglang_engine.py:46-65](), [src/llamafactory/hparams/model_args.py:165-168]()

### BaseEngine Interface

The `BaseEngine` is an abstract base class (ABC) that defines the contract for all inference backends.

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `chat()` | `list[Response]` | Synchronous generation, returns complete responses |
| `stream_chat()` | `AsyncGenerator[str, None]` | Asynchronous streaming, yields tokens incrementally |
| `get_scores()` | `list[float]` | Returns reward scores for inputs (reward models only) |
| `__init__()` | `None` | Initializes engine with model, data, finetuning, and generating args |

## HuggingFace Engine

The `HuggingfaceEngine` [src/llamafactory/chat/hf_engine.py:44-50]() uses the standard `transformers` library. It is the most compatible engine, supporting all models and quantization methods available in the library.

### Initialization

1. **Load Tokenizer**: Calls `load_tokenizer(model_args)` [src/llamafactory/chat/hf_engine.py:54]().
2. **Template Setup**: Initializes the chat template via `get_template_and_fix_tokenizer()` [src/llamafactory/chat/hf_engine.py:58]().
3. **Model Loading**: Calls `load_model()` which handles adapter merging and quantization [src/llamafactory/chat/hf_engine.py:59-61]().
4. **Concurrency Control**: Uses an `asyncio.Semaphore` based on the `MAX_CONCURRENT` environment variable [src/llamafactory/chat/hf_engine.py:70]().

### Data Flow for Generation

The diagram below illustrates how a request flows through the `HuggingfaceEngine` to the underlying `transformers` model.

```mermaid
sequenceDiagram
    participant CM as ChatModel
    participant HF as HuggingfaceEngine
    participant TMP as Template
    participant MMP as MMPlugin
    participant MD as PreTrainedModel

    CM->>HF: chat(messages)
    HF->>HF: _process_args()
    HF->>MMP: process_messages(messages)
    MMP-->>HF: processed_messages
    HF->>TMP: encode_oneturn(tokenizer, messages)
    TMP-->>HF: prompt_ids
    HF->>MD: generate(inputs=prompt_ids, **gen_kwargs)
    MD-->>HF: generate_output
    HF->>HF: tokenizer.batch_decode(generate_output)
    HF-->>CM: list[Response]
```

**Sources:** [src/llamafactory/chat/hf_engine.py:54-70](), [src/llamafactory/chat/hf_engine.py:73-117](), [src/llamafactory/model/loader.py:131-182]()

## vLLM Engine

The `VllmEngine` [src/llamafactory/chat/vllm_engine.py:46-54]() integrates the vLLM library for high-throughput serving.

### Initialization and EngineArgs

vLLM is initialized using `AsyncLLMEngine.from_engine_args()` [src/llamafactory/chat/vllm_engine.py:105](). The engine configuration includes:
- **Parallelism**: `tensor_parallel_size` is automatically set to the device count [src/llamafactory/chat/vllm_engine.py:78]().
- **Memory**: `gpu_memory_utilization` is controlled by `model_args.vllm_gpu_util` [src/llamafactory/chat/vllm_engine.py:79]().
- **LoRA**: Enabled if `adapter_name_or_path` is provided [src/llamafactory/chat/vllm_engine.py:82]().
- **Multimodal**: Limits for images/videos/audios are set if a multimodal plugin is active [src/llamafactory/chat/vllm_engine.py:93-94]().

### Multimodal Handling

vLLM requires specific handling of media placeholders in messages [src/llamafactory/chat/vllm_engine.py:121-130](). In batch inference scripts, media is regularized:
- **Images**: Regularized using `mm_plugin._regularize_images()` [scripts/vllm_infer.py:162-164]().
- **Videos**: Regularized using `mm_plugin._regularize_videos()` [scripts/vllm_infer.py:168-174]().

**Sources:** [src/llamafactory/chat/vllm_engine.py:72-109](), [scripts/vllm_infer.py:108-125](), [scripts/vllm_infer.py:160-174]()

## SGLang Engine

The `SGLangEngine` [src/llamafactory/chat/sglang_engine.py:46-65]() operates by launching a separate HTTP server process and communicating via API requests.

### Server Lifecycle

1. **Launch**: The engine builds a command string and calls `launch_server_cmd(launch_cmd)` [src/llamafactory/chat/sglang_engine.py:110]().
2. **Health Check**: It waits for the server to be ready using `wait_for_server(self.base_url)` [src/llamafactory/chat/sglang_engine.py:115]().
3. **Cleanup**: An `atexit` handler calls `_cleanup_server()` to terminate the process when the Python script exits [src/llamafactory/chat/sglang_engine.py:112](), [src/llamafactory/chat/sglang_engine.py:130-138]().

### Request Execution

Generation requests are executed asynchronously. For streaming, it communicates with the server via HTTP [src/llamafactory/chat/sglang_engine.py:111](). The engine supports LoRA by passing `--lora-paths` to the server command [src/llamafactory/chat/sglang_engine.py:102]().

**Sources:** [src/llamafactory/chat/sglang_engine.py:87-116](), [src/llamafactory/chat/sglang_engine.py:130-138](), [tests/e2e/test_sglang.py:26-34]()

## KTransformers Engine

KTransformers is supported as a backend for optimized inference, particularly for MoE models.

### Configuration

KTransformers is selected via the `infer_backend` parameter [src/llamafactory/hparams/model_args.py:165-168](). It utilizes specific model arguments:
- `vllm_maxlen`: The maximum model length for vLLM/KTransformers [src/llamafactory/hparams/model_args.py:206]().
- `vllm_gpu_util`: GPU memory utilization [src/llamafactory/hparams/model_args.py:211]().

**Sources:** [src/llamafactory/hparams/model_args.py:165-168](), [src/llamafactory/hparams/model_args.py:206-215]()

## Engine Trade-offs

| Engine | Initialization Speed | Throughput | Memory Efficiency | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **HuggingFace** | Fast | Low | Moderate | Development, Debugging, Reward Models |
| **vLLM** | Moderate | Very High | High (PagedAttention) | Production Serving, Batch Inference |
| **SGLang** | Slow (Server Launch) | High | High (RadixCache) | Complex sampling, Server-side control |
| **KTransformers** | Moderate | Moderate | High (CPU Offload) | Memory-constrained MoE inference |

### Implementation Constraints

- **GPTQ Models**: vLLM and SGLang engines automatically force `infer_dtype` to `float16` for GPTQ models if set to `auto` [src/llamafactory/chat/vllm_engine.py:60-61](), [src/llamafactory/chat/sglang_engine.py:71-72]().
- **Yi-VL Support**: vLLM requires a specific projector patch for Yi-VL derived models [src/llamafactory/chat/vllm_engine.py:99-103]().
- **Quantization**: HuggingFace engine supports diverse quantization via `configure_quantization` [src/llamafactory/model/patcher.py:34]().

**Sources:** [src/llamafactory/chat/vllm_engine.py:60-103](), [src/llamafactory/chat/sglang_engine.py:71-72](), [src/llamafactory/model/patcher.py:34]()

---

# Page: Chat Interface and API

# Chat Interface and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/README_zh.md](examples/README_zh.md)
- [src/llamafactory/api/app.py](src/llamafactory/api/app.py)
- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/chat/base_engine.py](src/llamafactory/chat/base_engine.py)
- [src/llamafactory/chat/chat_model.py](src/llamafactory/chat/chat_model.py)
- [src/llamafactory/cli.py](src/llamafactory/cli.py)
- [src/llamafactory/launcher.py](src/llamafactory/launcher.py)
- [src/llamafactory/train/mca/__init__.py](src/llamafactory/train/mca/__init__.py)
- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/css.py](src/llamafactory/webui/css.py)

</details>



This page documents the chat interface and API system in LlamaFactory, which provides unified interfaces for model inference across multiple backend engines. The system supports synchronous and asynchronous inference, streaming generation, and reward model scoring.

For information about the inference engines themselves (HuggingFace, vLLM, SGLang), see [Inference Engines](#7.1). For model export and deployment configurations, see [Model Export and Merging](#7.3).

---

## System Architecture

The chat interface system is built on a layered architecture with a unified frontend (`ChatModel`) and pluggable backend engines.

### Natural Language to Code Entity Space Mapping

The following diagram maps high-level user actions and concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "User-Facing Interface"
        ChatModel["ChatModel<br/>(src/llamafactory/chat/chat_model.py)"]
        run_chat["run_chat()<br/>(src/llamafactory/chat/chat_model.py)"]
        run_api["run_api()<br/>(src/llamafactory/api/app.py)"]
        WebChatModel["WebChatModel<br/>(src/llamafactory/webui/chatter.py)"]
    end
    
    subgraph "Core Methods"
        SyncMethods["chat()<br/>stream_chat()<br/>get_scores()"]
        AsyncMethods["achat()<br/>astream_chat()<br/>aget_scores()"]
    end
    
    subgraph "Backend Engines"
        BaseEngine["BaseEngine<br/>(src/llamafactory/chat/base_engine.py)"]
        HFEngine["HuggingfaceEngine"]
        VLLMEngine["VllmEngine"]
        SGLangEngine["SGLangEngine"]
    end
    
    ChatModel --> SyncMethods
    ChatModel --> AsyncMethods
    run_chat --> ChatModel
    run_api --> ChatModel
    WebChatModel --> ChatModel
    
    SyncMethods -->|"asyncio.run_coroutine_threadsafe"| AsyncMethods
    AsyncMethods --> BaseEngine
    
    BaseEngine --> HFEngine
    BaseEngine --> VLLMEngine
    BaseEngine --> SGLangEngine
```

**Sources:** [src/llamafactory/chat/chat_model.py:39-80](), [src/llamafactory/chat/base_engine.py:39-49](), [src/llamafactory/webui/chatter.py:80-95](), [src/llamafactory/api/app.py:127-133]()

---

## ChatModel: Unified Interface

The `ChatModel` class provides a unified interface for inference that abstracts away backend differences. It automatically selects and initializes the appropriate engine based on the `infer_backend` parameter [src/llamafactory/chat/chat_model.py:47-75]().

### Initialization and Logic Flow

```mermaid
flowchart TD
    Init["ChatModel.__init__(args)"]
    GetArgs["get_infer_args(args)"]
    CheckBackend{"model_args.infer_backend"}
    
    Init --> GetArgs
    GetArgs --> CheckBackend
    
    CheckBackend -->|"EngineName.HF"| HF["Instantiate HuggingfaceEngine"]
    CheckBackend -->|"EngineName.VLLM"| VLLM["Instantiate VllmEngine"]
    CheckBackend -->|"EngineName.SGLANG"| SG["Instantiate SGLangEngine"]
    
    HF --> ThreadInit["Start background Thread<br/>with asyncio loop"]
    VLLM --> ThreadInit
    SG --> ThreadInit
    
    ThreadInit --> Ready["ChatModel Ready"]
```

The initialization process:

1. **Parse Arguments**: Converts input dictionary to typed argument objects using `get_infer_args()` [src/llamafactory/chat/chat_model.py:48]().
2. **Select Engine**: Based on `model_args.infer_backend`, instantiates the appropriate engine class. Supported backends include `hf`, `vllm`, and `sglang` [src/llamafactory/chat/chat_model.py:50-75]().
3. **Background Loop**: Spawns a background thread running an `asyncio` event loop via `_start_background_loop` to handle async operations for synchronous callers [src/llamafactory/chat/chat_model.py:77-79]().

**Sources:** [src/llamafactory/chat/chat_model.py:34-79](), [src/llamafactory/launcher.py:136-145]()

---

## API Methods

The `ChatModel` class exposes public methods for both synchronous and asynchronous operations.

### Method Overview Table

| Synchronous | Asynchronous | Purpose | Returns |
|------------|--------------|---------|---------|
| `chat()` | `achat()` | Single complete response | `list[Response]` |
| `stream_chat()` | `astream_chat()` | Streaming token-by-token response | `Generator[str]` / `AsyncGenerator[str]` |
| `get_scores()` | `aget_scores()` | Reward model scoring | `list[float]` |

### chat() and achat()
Generates complete responses for the given conversation history. `chat()` wraps the asynchronous `achat()` using `asyncio.run_coroutine_threadsafe` [src/llamafactory/chat/chat_model.py:91-108]().

**Signature:**
```python
async def achat(
    self,
    messages: list[dict[str, str]],
    system: Optional[str] = None,
    tools: Optional[str] = None,
    images: Optional[list["ImageInput"]] = None,
    videos: Optional[list["VideoInput"]] = None,
    audios: Optional[list["AudioInput"]] = None,
    **input_kwargs,
) -> list["Response"]
```

### stream_chat() and astream_chat()
Yields response text token-by-token. This is the primary method used by the CLI and Web interfaces for interactive experiences [src/llamafactory/chat/chat_model.py:110-143]().

**Sources:** [src/llamafactory/chat/chat_model.py:81-160](), [src/llamafactory/chat/base_engine.py:31-37]()

---

## OpenAI-Style API Server

LlamaFactory provides an OpenAI-compatible API server built on FastAPI and Uvicorn. It is launched via `llamafactory-cli api` which calls `run_api()` [src/llamafactory/launcher.py:136-139]().

### Request Processing and Protocol

The API uses Pydantic models to define the protocol in `src/llamafactory/api/protocol.py`. Requests are processed in `_process_request` which handles:
1. **System Prompt Extraction**: Extracts the system role from the message list [src/llamafactory/api/chat.py:89-96]().
2. **Role Mapping**: Converts OpenAI roles (`user`, `assistant`, `system`, `function`, `tool`) to internal `DataRole` values using `ROLE_MAPPING` [src/llamafactory/api/chat.py:64-70]().
3. **Multimodal Conversion**: Decodes base64 data or fetches from URLs/local paths into `ImageInput`, `VideoInput`, or `AudioInput` [src/llamafactory/api/chat.py:116-168]().

### API Data Flow

```mermaid
graph TD
    User["Client Request<br/>(OpenAI Protocol)"]
    FastAPI["FastAPI Route<br/>(create_chat_completion)"]
    ProcessReq["_process_request()<br/>(src/llamafactory/api/chat.py)"]
    ChatModel["ChatModel.astream_chat()"]
    Engine["BaseEngine Implementation"]
    Protocol["ChatCompletionStreamResponse<br/>(src/llamafactory/api/protocol.py)"]
    
    User --> FastAPI
    FastAPI --> ProcessReq
    ProcessReq --> ChatModel
    ChatModel --> Engine
    Engine -->|"yield token"| Protocol
    Protocol -->|"SSE Event"| User
```

**Sources:** [src/llamafactory/api/chat.py:73-174](), [src/llamafactory/api/protocol.py:97-145](), [src/llamafactory/api/app.py:96-111]()

---

## Web UI Chatter (LLaMA Board)

The Web UI utilizes `WebChatModel`, a subclass of `ChatModel` designed for Gradio integration [src/llamafactory/webui/chatter.py:80]().

### Key Features
- **Dynamic Lifecycle**: Models are loaded and unloaded via `load_model` and `unload_model` which calls `torch_gc()` to free memory [src/llamafactory/webui/chatter.py:101-172]().
- **DeepSeek-style Thinking**: Supports models like DeepSeek-R1 by formatting "thinking" blocks into HTML `<details>` tags using `_format_response` [src/llamafactory/webui/chatter.py:46-69]().
- **Component Binding**: `create_chat_box` links UI components (Gradio `Chatbot`, `State`, `Textbox`) to the `chatter.append` and `chatter.stream` methods [src/llamafactory/webui/components/chatbot.py:49-143]().

### Chatbox Integration

| Component | Code Entity | Role |
|-----------|-------------|------|
| Chat Box | `chatbot` | Displays message history [src/llamafactory/webui/components/chatbot.py:61]() |
| Message State | `messages` | Stores raw conversation [src/llamafactory/webui/components/chatbot.py:62]() |
| Submit Logic | `submit_btn.click` | Triggers `chatter.append` then `chatter.stream` [src/llamafactory/webui/components/chatbot.py:95-118]() |

**Sources:** [src/llamafactory/webui/chatter.py:46-158](), [src/llamafactory/webui/components/chatbot.py:49-143](), [src/llamafactory/webui/css.py:23-48]()

---

## CLI and Usage Examples

The CLI provides simple wrappers for the `ChatModel` and API server.

### CLI Commands
- **CLI Chat**: `llamafactory-cli chat examples/inference/qwen3_lora_sft.yaml` [examples/README.md:204]()
- **Web Chat**: `llamafactory-cli webchat examples/inference/qwen3_lora_sft.yaml` [examples/README.md:210]()
- **API Server**: `llamafactory-cli api examples/inference/qwen3_lora_sft.yaml` [examples/README.md:216]()

### Score Evaluation
For Reward Models (RM), the API supports a special endpoint `/v1/score/evaluation` [src/llamafactory/api/app.py:113-122](). This calls `chat_model.aget_scores()` to return scalar values instead of generated text [src/llamafactory/chat/chat_model.py:154-160]().

**Sources:** [src/llamafactory/launcher.py:136-168](), [src/llamafactory/chat/chat_model.py:163-188](), [examples/README.md:201-218]()

---

# Page: Model Export and Merging

# Model Export and Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/llama_pro.py](scripts/llama_pro.py)
- [scripts/loftq_init.py](scripts/loftq_init.py)
- [scripts/pissa_init.py](scripts/pissa_init.py)
- [scripts/qwen_omni_merge.py](scripts/qwen_omni_merge.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)

</details>



This section covers the transition from trained adapters to standalone models. LlamaFactory provides robust utilities for merging LoRA adapters into base models, exporting them for deployment (including quantization), and preparing models for specific ecosystems like Ollama.

## Overview of Model Export

The export process in LlamaFactory is primarily handled by the `export_model` function in [src/llamafactory/train/tuner.py:159-205](). This function orchestrates the loading of base models and adapters, handles data type conversions, and saves the final artifacts to a specified directory.

### Key Export Capabilities
*   **LoRA Merging**: Permanently integrates adapter weights into the base model parameters using `merge_and_unload` [src/llamafactory/train/tuner.py:186]().
*   **Quantization**: Supports post-training quantization (GPTQ/AWQ) during the export phase [src/llamafactory/train/tuner.py:192-195]().
*   **Precision Control**: Allows specifying the inference data type via `infer_dtype` (e.g., `fp16`, `bf16`, `fp32`) [src/llamafactory/train/tuner.py:183-185]().
*   **Hub Integration**: Direct upload of exported models to Hugging Face Hub if `push_to_hub` is enabled [src/llamafactory/train/tuner.py:202-205]().

**Sources:** [src/llamafactory/train/tuner.py:159-205]()

## Implementation Flow

The following diagram illustrates the data flow from training checkpoints to an exported model directory, bridging natural language concepts to code entities.

### Model Export Data Flow
```mermaid
graph TD
    subgraph "Input Space (ModelArguments / DataArguments)"
        A["model_name_or_path"]
        B["adapter_name_or_path"]
        C["export_dir"]
        D["export_quantization_bit"]
    end

    subgraph "Processing: tuner.py (export_model)"
        E["load_tokenizer"]
        F["load_model"]
        G["model.merge_and_unload()"]
        H["Quantization Logic"]
    end

    subgraph "Output Space"
        I["export_dir/model.safetensors"]
        J["export_dir/tokenizer.json"]
        K["export_dir/config.json"]
    end

    A --> F
    B --> F
    C --> I
    D --> H
    E --> F
    F --> G
    G --> H
    H --> I
    I --> K
    J --> K
```
**Sources:** [src/llamafactory/train/tuner.py:159-205](), [src/llamafactory/model/loader.py:114-150]()

## LoRA Adapter Merging

Merging is the process of adding the $BA$ product of LoRA matrices to the original weight $W$. LlamaFactory uses the PEFT library's `merge_and_unload()` method to perform this operation [src/llamafactory/train/tuner.py:186]().

### Constraints and Logic
1.  **Quantization Conflict**: You cannot merge adapters into a pre-quantized base model (e.g., a 4-bit bitsandbytes model). The system will raise a `ValueError` if `quantization_method` is present and an adapter is provided [src/llamafactory/train/tuner.py:174-175]().
2.  **Order of Operations**: Adapters must be merged *before* the resulting model is quantized for deployment [src/llamafactory/train/tuner.py:165-166]().
3.  **Dtype Selection**: The `infer_optim_dtype` utility helps determine the best precision. If the model is in `float32`, it typically defaults to a lower precision (like `bfloat16`) to optimize for inference [src/llamafactory/train/tuner.py:183-185]().
4.  **Value Head Handling**: For PPO/RM models, a specialized `FixValueHeadModelCallback` and `fix_valuehead_checkpoint` function ensure that the `v_head` parameters are saved separately from the base decoder weights [src/llamafactory/train/callbacks.py:55-98](), [src/llamafactory/train/callbacks.py:100-112]().

**Sources:** [src/llamafactory/train/tuner.py:159-205](), [src/llamafactory/train/callbacks.py:55-112]()

## Special Merge and Initialization Scripts

LlamaFactory includes specialized scripts for advanced initialization and merging scenarios.

### PiSSA and LoftQ Initialization
These scripts initialize adapters using singular value decomposition (PiSSA) or quantization-aware initialization (LoftQ).
*   **PiSSA**: `scripts/pissa_init.py` initializes weights using Principal Singular values and Singular vectors [scripts/pissa_init.py:40-60](). It provides a `PissaConvertCallback` to handle the conversion of PiSSA adapters back to normal LoRA weights after training [src/llamafactory/train/callbacks.py:132-177]().
*   **LoftQ**: `scripts/loftq_init.py` provides LoRA-fine-tuning-aware quantization by initializing the adapter weights to minimize the quantization error of the base model [scripts/loftq_init.py:41-65]().

### Qwen Omni Merging
The `scripts/qwen_omni_merge.py` script is a specialized utility for the Qwen-Omni multimodal architecture.
*   **The Problem**: Qwen-Omni consists of a "Thinker" (LLM/Vision/Audio encoders) and a "Talker" (Audio decoder). LlamaFactory fine-tunes the Thinker [scripts/qwen_omni_merge.py:15-21]().
*   **The Solution**: The `merge_lora` function loads the original `AutoModelForTextToWaveform`, extracts the `thinker` submodule, merges the LoRA weights, and replaces it back into the omni-model [scripts/qwen_omni_merge.py:36-81](). For full fine-tuning, `save_full_model` replaces the thinker with the new weights [scripts/qwen_omni_merge.py:90-128]().

### LLaMA Pro Block Expansion
`scripts/llama_pro.py` implements block expansion, allowing models to grow by adding new identity layers between existing blocks.
*   **Expansion Logic**: It copies layers and inserts new ones where the `down_proj` and `o_proj` weights are initialized to zero, creating an identity transformation [scripts/llama_pro.py:81-90]().
*   **Post-Expansion**: The expanded model is typically fine-tuned using `freeze` tuning on the new layers [scripts/llama_pro.py:121-125]().

**Sources:** [scripts/pissa_init.py](), [scripts/loftq_init.py](), [scripts/qwen_omni_merge.py](), [scripts/llama_pro.py](), [src/llamafactory/train/callbacks.py:132-177]()

## Deployment and Integration Logic

The export system integrates with the training lifecycle and the Web UI.

### Export System Components
```mermaid
graph TD
    subgraph "tuner.py"
        T_EXP["export_model()"]
    end

    subgraph "callbacks.py"
        C_VH["FixValueHeadModelCallback"]
        C_PI["PissaConvertCallback"]
    end

    subgraph "trainer_utils.py"
        U_MC["create_modelcard_and_push()"]
    end

    T_EXP -- "Uses" --> C_VH
    T_EXP -- "Calls" --> U_MC
    C_PI -- "During Training" --> T_EXP
```

### Export Arguments Reference
The behavior of `export_model` is governed by `ModelArguments` and `FinetuningArguments`.

| Argument | Code Reference | Description |
| :--- | :--- | :--- |
| `export_dir` | [src/llamafactory/hparams/model_args.py]() | Directory to save the exported model. |
| `export_quantization_bit` | [src/llamafactory/hparams/model_args.py]() | Target bit-width for GPTQ/AWQ export. |
| `export_legacy_format` | [src/llamafactory/hparams/model_args.py]() | Whether to save in `.bin` instead of `.safetensors`. |
| `pissa_convert` | [src/llamafactory/hparams/finetuning_args.py:115-118]() | Whether to convert PiSSA to normal LoRA during export. |

**Sources:** [src/llamafactory/train/tuner.py:159-205](), [src/llamafactory/hparams/finetuning_args.py:107-122](), [src/llamafactory/train/callbacks.py:100-112]()

---

# Page: Web UI (LLaMA Board)

# Web UI (LLaMA Board)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/interface.py](src/llamafactory/webui/interface.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)
- [src/webui.py](src/webui.py)

</details>



## Purpose and Scope

The Web UI (LLaMA Board) provides a Gradio-based graphical interface for training, evaluating, chatting with, and exporting LLM models. It wraps the CLI functionality in an accessible browser interface, allowing users to configure training jobs, monitor progress, test models interactively, and export trained adapters without writing command-line arguments.

This page covers the Web UI architecture, component management, training orchestration, and chat interface. For detailed information on specific modules, see the following child pages:

*   [Web UI Architecture](#8.1) — Deep dive into the Engine, Manager, and subprocess lifecycle.
*   [Training via Web UI](#8.2) — Configuration, monitoring, and DeepSpeed integration.
*   [Chat and Evaluation via Web UI](#8.3) — Model testing, performance metrics, and export workflows.

---

## Architecture Overview

### System Components

The Web UI consists of four primary classes that coordinate to provide full functionality. The `Engine` [src/llamafactory/webui/engine.py:28-47]() acts as the central hub, initializing the `Manager` for component registry, the `Runner` for training execution, and the `WebChatModel` for inference.

**High-Level Web UI Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["llamafactory-cli webui"]
        App["create_ui / create_web_demo"]
    end
    
    subgraph "Core Classes"
        Engine["Engine<br/>webui/engine.py"]
        Manager["Manager<br/>webui/manager.py"]
        Runner["Runner<br/>webui/runner.py"]
        Chatter["WebChatModel<br/>webui/chatter.py"]
    end
    
    subgraph "UI Components"
        Top["Top Panel<br/>components/top.py"]
        Train["Train Tab<br/>components/train.py"]
        Eval["Eval Tab<br/>components/eval.py"]
        Chat["Chat Tab<br/>components/infer.py"]
        Export["Export Tab<br/>components/export.py"]
    end
    
    subgraph "State Management"
        Registry["Component Registry<br/>_id_to_elem<br/>_elem_to_id"]
        Config["YAML Config<br/>llamaboard_config<br/>user_config.yaml"]
    end
    
    subgraph "External Processes"
        Subprocess["llamafactory-cli train<br/>Subprocess"]
        Logs["trainer_log.jsonl<br/>trainer_state.json"]
    end
    
    CLI --> App
    App --> Engine
    
    Engine --> Manager
    Engine --> Runner
    Engine --> Chatter
    
    Manager --> Registry
    Manager --> Top
    Manager --> Train
    Manager --> Eval
    Manager --> Chat
    Manager --> Export
    
    Runner --> Config
    Runner --> Subprocess
    Subprocess --> Logs
    Runner --> Logs
    
    Chatter --> Chat
    
    style Engine fill:#fff
    style Manager fill:#fff
    style Runner fill:#fff
    style Chatter fill:#fff
```

**Sources:** [src/llamafactory/webui/engine.py:28-47](), [src/llamafactory/webui/manager.py:23-44](), [src/llamafactory/webui/runner.py:54-68](), [src/llamafactory/webui/interface.py:38-70]()

| Class | File | Purpose |
|-------|------|---------|
| `Engine` | [src/llamafactory/webui/engine.py:28-84]() | Central controller coordinating initialization, language changes, and component resume state. |
| `Manager` | [src/llamafactory/webui/manager.py:23-71]() | Component registry maintaining bidirectional mappings between element IDs (e.g., `"top.model_name"`) and Gradio components. |
| `Runner` | [src/llamafactory/webui/runner.py:54-506]() | Training orchestrator that validates arguments, spawns `llamafactory-cli` subprocesses, and monitors progress. |
| `WebChatModel` | [src/llamafactory/webui/chatter.py:80-247]() | Inference manager providing a streaming chat interface for both standard and multimodal models. |

For more technical details on the interaction between these classes, see [Web UI Architecture](#8.1).

---

## Component Management System

The `Manager` class [src/llamafactory/webui/manager.py:23-71]() maintains a centralized registry of all Gradio components. This allows the system to access UI elements by hierarchical string IDs rather than direct object references.

**Component ID Structure**

```mermaid
graph LR
    subgraph "Component Hierarchy"
        Top["top.*<br/>lang, model_name,<br/>model_path, template,<br/>finetuning_type"]
        Train["train.*<br/>dataset, learning_rate,<br/>batch_size, output_dir"]
        Eval["eval.*<br/>dataset, output_dir,<br/>predict"]
        Infer["infer.*<br/>chatbot, messages,<br/>system, tools"]
        Export["export.*<br/>export_dir,<br/>export_quantization_bit"]
    end
    
    Manager[Manager Registry]
    
    Manager --> Top
    Manager --> Train
    Manager --> Eval
    Manager --> Infer
    Manager --> Export
    
    style Manager fill:#fff
```

**Sources:** [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/components/top.py:33-82](), [src/llamafactory/webui/components/train.py:37-171]()

Key methods include `add_elems` for registration [src/llamafactory/webui/manager.py:26-36]() and `get_elem_by_id` for retrieval [src/llamafactory/webui/manager.py:46-49](). This structure is essential for the `Runner` to collect data from across different tabs when preparing a training command.

---

## Training Workflow

The `Runner` class manages the complete training lifecycle, from validation to subprocess monitoring.

**Training Execution Flow**

```mermaid
flowchart TD
    Start[User clicks Start button] --> Validate["_initialize<br/>Validate config"]
    
    Validate -->|Error| ShowError["Display error via gr.Warning"]
    Validate -->|Valid| Parse["_parse_train_args<br/>Build args dict"]
    
    Parse --> SaveConfig["save_cmd<br/>Save training_args.yaml"]
    SaveConfig --> SetEnv["Set environment<br/>LLAMABOARD_ENABLED=1"]
    
    SetEnv --> Spawn["Popen llamafactory-cli train"]
    
    Spawn --> Monitor["monitor loop<br/>Read trainer_log.jsonl<br/>Read trainer_state.json"]
    
    Monitor --> CheckAbort{"aborted?"}
    CheckAbort -->|Yes| Kill["abort_process<br/>SIGABRT to process tree"]
    CheckAbort -->|No| CheckDone{"returncode?"}
    
    CheckDone -->|Still running| Update["Update UI<br/>loss_viewer, progress_bar"]
    Update --> Monitor
    
    CheckDone -->|Success| LoadResults["Load all_results.json"]
    
    LoadResults --> Finalize
    Kill --> Finalize
    
    Finalize["_finalize<br/>torch_gc, reset state"]
    
    style Validate fill:#fff
    style Parse fill:#fff
    style Monitor fill:#fff
    style Finalize fill:#fff
```

**Sources:** [src/llamafactory/webui/runner.py:357-461](), [src/llamafactory/webui/common.py:202-210]()

Training is executed as a separate process via `subprocess.Popen` [src/llamafactory/webui/runner.py:376-379](), which ensures that training failures do not crash the Web UI. For a guide on configuring specific training stages like SFT or PPO through the UI, see [Training via Web UI](#8.2).

---

## Chat and Export Interface

The interface provides dedicated tabs for interacting with models and exporting them for deployment.

*   **Chat:** Managed by `WebChatModel` [src/llamafactory/webui/chatter.py:80-247](), supporting streaming responses, tool use [src/llamafactory/webui/chatter.py:231-239](), and a specialized "thinking" mode for reasoning models [src/llamafactory/webui/chatter.py:215]().
*   **Evaluation:** Allows users to run automated evaluation tasks on datasets and view scores.
*   **Export:** Provides options to merge LoRA adapters into the base model and apply quantization (e.g., 4-bit or 8-bit) before saving to disk.

For details on these features, see [Chat and Evaluation via Web UI](#8.3).

---

## Internationalization and Config

The Web UI supports multiple languages (English, Russian, Chinese, Korean, Japanese) via a centralized `LOCALES` dictionary [src/llamafactory/webui/locales.py:15-32](). Language changes are handled dynamically by the `Engine` [src/llamafactory/webui/engine.py:77-83]().

User preferences and model paths are persisted in a YAML configuration file (`user_config.yaml`) [src/llamafactory/webui/common.py:74-101](), ensuring the UI restores its previous state upon restart [src/llamafactory/webui/interface.py:66]().

---

## Summary Table: Key Modules

| Component | File | Description |
|-----------|------|-------------|
| `create_top` | [src/llamafactory/webui/components/top.py:33-82]() | Shared model selection, hub switching, and booster configuration. |
| `create_train_tab` | [src/llamafactory/webui/components/train.py:37-171]() | Training configuration including datasets, hyperparameters, and optimizers. |
| `create_ui` | [src/llamafactory/webui/interface.py:38-70]() | Main entry point for assembling the Gradio layout and tabs. |
| `run_web_ui` | [src/llamafactory/webui/interface.py:91-97]() | Launcher function configuring the Gradio server (host, port, share). |

**Sources:** [src/llamafactory/webui/components/top.py](), [src/llamafactory/webui/components/train.py](), [src/llamafactory/webui/interface.py](), [src/llamafactory/webui/locales.py]()

---

# Page: Web UI Architecture

# Web UI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/engine.py](src/llamafactory/webui/engine.py)
- [src/llamafactory/webui/interface.py](src/llamafactory/webui/interface.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/manager.py](src/llamafactory/webui/manager.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)
- [src/webui.py](src/webui.py)

</details>



The Web UI (LLaMA Board) provides a Gradio-based interface for training, evaluation, chat, and model export. This document explains the architecture of the web interface, including its core components, state management, process orchestration, and how UI components interact with the training/inference systems.

For information about using the Web UI for training workflows, see [Training via Web UI](8.2). For chat and evaluation usage, see [Chat and Evaluation via Web UI](8.3).

---

## Overview

The Web UI is built on four core classes that work together to provide a complete interface:

```mermaid
graph TB
    subgraph "Web UI Core Architecture"
        Engine["Engine<br/>(engine.py)"]
        Manager["Manager<br/>(manager.py)"]
        Runner["Runner<br/>(runner.py)"]
        WebChatModel["WebChatModel<br/>(chatter.py)"]
    end
    
    subgraph "UI Components"
        TopPanel["create_top()<br/>(components/top.py)"]
        TrainTab["create_train_tab()<br/>(components/train.py)"]
        EvalTab["create_eval_tab()<br/>(components/eval.py)"]
        ChatTab["create_chat_tab()<br/>(components/chat.py)"]
        ExportTab["create_export_tab()<br/>(components/export.py)"]
    end
    
    subgraph "External Processes"
        TrainProc["llamafactory-cli train<br/>Subprocess"]
        LogFiles["trainer_log.jsonl<br/>trainer_state.json<br/>all_results.json"]
    end
    
    subgraph "Gradio Framework"
        GradioApp["gr.Blocks<br/>Application"]
        Components["gr.Dropdown<br/>gr.Textbox<br/>gr.Button<br/>etc."]
    end
    
    Engine --> Manager
    Engine --> Runner
    Engine --> WebChatModel
    
    Manager --> Components
    
    Runner --> TrainProc
    TrainProc --> LogFiles
    Runner --> LogFiles
    
    WebChatModel --> ChatModel["ChatModel<br/>(chat/chat_model.py)"]
    
    TopPanel --> Manager
    TrainTab --> Manager
    EvalTab --> Manager
    ChatTab --> Manager
    ExportTab --> Manager
    
    TopPanel --> Engine
    TrainTab --> Engine
    EvalTab --> Engine
    ChatTab --> Engine
    ExportTab --> Engine
    
    Components --> GradioApp
```

**Sources:** [src/llamafactory/webui/engine.py:28-36](), [src/llamafactory/webui/manager.py:23-28](), [src/llamafactory/webui/runner.py:54-68](), [src/llamafactory/webui/interface.py:38-65]()

---

## Engine: The Central Controller

The `Engine` class ([src/llamafactory/webui/engine.py:28-36]()) serves as the central controller that instantiates and coordinates all other components.

### Engine Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `manager` | `Manager` | Maintains component registry and provides ID-based lookups |
| `runner` | `Runner` | Orchestrates training/evaluation subprocess execution |
| `chatter` | `WebChatModel` | Manages chat inference model loading and streaming |
| `demo_mode` | `bool` | Disables write operations and uses demo model if configured |
| `pure_chat` | `bool` | Enables chat-only mode without training tabs |

### Key Methods

**`resume()`** ([src/llamafactory/webui/engine.py:49-76]()): Initializes UI state on startup.
- Loads user configuration from `llamaboard_cache/user_config.yaml` via `load_config()` ([src/llamafactory/webui/common.py:74-80]()).
- Sets language, hub selection, and last model used ([src/llamafactory/webui/engine.py:52-66]()).
- Generates default output directories with timestamps using `get_time()` ([src/llamafactory/webui/common.py:130-132]()).
- Restores training state if a job was interrupted by checking `self.runner.running` ([src/llamafactory/webui/engine.py:70-76]()).

**`change_lang(lang: str)`** ([src/llamafactory/webui/engine.py:77-83]()): Updates all UI text.
- Iterates through all registered components using `self.manager.get_elem_iter()`.
- Applies localized strings from the `LOCALES` dictionary ([src/llamafactory/webui/locales.py:15-32]()).

**Sources:** [src/llamafactory/webui/engine.py:28-84](), [src/llamafactory/webui/common.py:74-132](), [src/llamafactory/webui/locales.py:15-91]()

---

## Manager: Component Registry

The `Manager` class ([src/llamafactory/webui/manager.py:23-28]()) maintains bidirectional mappings between string IDs and Gradio components, enabling global state access.

### Component ID System

Components are registered with hierarchical IDs: `{tab_name}.{elem_name}` ([src/llamafactory/webui/manager.py:33]()).

**Examples:**
- `top.model_name` - Model selection dropdown in top panel.
- `train.output_dir` - Output directory field in train tab.
- `infer.chat_box` - Chat history display in inference tab.

```mermaid
graph LR
    subgraph "Manager Internal State"
        IdToElem["_id_to_elem<br/>dict[str, Component]"]
        ElemToId["_elem_to_id<br/>dict[Component, str]"]
    end
    
    subgraph "Registration Flow"
        CreateTop["create_top()"] -->|"add_elems('top', elem_dict)"| Manager
        CreateTrain["create_train_tab()"] -->|"add_elems('train', elem_dict)"| Manager
        CreateEval["create_eval_tab()"] -->|"add_elems('eval', elem_dict)"| Manager
    end
    
    Manager --> IdToElem
    Manager --> ElemToId
    
    subgraph "Lookup Operations"
        GetById["get_elem_by_id('train.dataset')"] --> IdToElem
        GetByElem["get_id_by_elem(component)"] --> ElemToId
        GetBase["get_base_elems()"] --> IdToElem
    end
```

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `add_elems(tab_name, elem_dict)` | Register components from a tab ([src/llamafactory/webui/manager.py:30-35]()) | `None` |
| `get_elem_by_id(elem_id)` | Retrieve component by ID string ([src/llamafactory/webui/manager.py:46-51]()) | `Component` |
| `get_id_by_elem(elem)` | Get ID string for a component ([src/llamafactory/webui/manager.py:53-55]()) | `str` |
| `get_base_elems()` | Return commonly used top panel elements ([src/llamafactory/webui/manager.py:57-70]()) | `set[Component]` |
| `get_elem_list()` | All components as list ([src/llamafactory/webui/manager.py:37-39]()) | `list[Component]` |

**Sources:** [src/llamafactory/webui/manager.py:23-71](), [src/llamafactory/webui/components/top.py:33-83](), [src/llamafactory/webui/components/train.py:37-171]()

---

## Runner: Training Process Orchestration

The `Runner` class ([src/llamafactory/webui/runner.py:54-68]()) manages the lifecycle of training and evaluation jobs by spawning subprocesses and monitoring their progress.

### Runner State Machine

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Validating: run_train/run_eval
    Validating --> Idle: Validation Error
    Validating --> BuildingArgs: Validation Success
    
    BuildingArgs --> LaunchingProc: Popen()
    LaunchingProc --> Monitoring: Subprocess Created
    
    Monitoring --> Monitoring: monitor() loop
    Monitoring --> Aborting: set_abort()
    Monitoring --> Finished: Process Exit
    
    Aborting --> Finished: abort_process()
    
    Finished --> Idle: _finalize()
    
    note right of Monitoring
        Reads:
        - RUNNING_LOG
        - TRAINER_LOG
    end note
```

### Key Components

**Subprocess Creation**:
The runner uses `Popen` to launch the `llamafactory-cli train` command ([src/llamafactory/webui/runner.py:19-19]()). Before launching, it validates inputs in `_initialize()` ([src/llamafactory/webui/runner.py:74-114]()) and parses UI data into CLI arguments in `_parse_train_args()` ([src/llamafactory/webui/runner.py:126-178]()).

**Process Abort**:
The `set_abort()` method ([src/llamafactory/webui/runner.py:69-72]()) sets the abort flag and calls `abort_process()` ([src/llamafactory/webui/common.py:46-56]()), which recursively kills the process tree using `os.kill(pid, signal.SIGABRT)`.

### Argument Parsing

The `_parse_train_args()` method ([src/llamafactory/webui/runner.py:126-178]()) builds a complete argument dictionary from UI state:

- **Stage**: PT, SFT, RM, PPO, DPO, etc. ([src/llamafactory/webui/runner.py:133]()).
- **Model/Path**: Model path and template selection ([src/llamafactory/webui/runner.py:135-139]()).
- **Hyperparameters**: Learning rate, epochs, batch size, cutoff length ([src/llamafactory/webui/runner.py:146-151]()).
- **Optimizers**: GaLore, Apollo, BAdam support ([src/llamafactory/webui/runner.py:166-168]()).
- **Compute**: Precision settings (fp16, bf16, pure_bf16) ([src/llamafactory/webui/runner.py:171-173]()).

**Sources:** [src/llamafactory/webui/runner.py:54-180](), [src/llamafactory/webui/common.py:46-56](), [src/llamafactory/webui/control.py:107-157]()

---

## Log File Monitoring

The `get_trainer_info()` function ([src/llamafactory/webui/control.py:107-157]()) parses trainer output to update the UI:

**Files Read:**
1. `RUNNING_LOG` (`running_log.txt`): Standard output from the process ([src/llamafactory/webui/control.py:121-125]()).
2. `TRAINER_LOG` (`trainer_log.jsonl`): Structured JSON logs containing `percentage`, `current_steps`, and `loss` ([src/llamafactory/webui/control.py:126-146]()).
3. `SWANLAB_CONFIG`: Configuration for SwanLab experiment tracking ([src/llamafactory/webui/control.py:147-155]()).

**Return Values:**
- `running_log`: Formatted log text for the output box.
- `running_progress`: A `gr.Slider` updated with the current percentage.
- `running_info`: A dictionary containing the loss plot (`loss_viewer`) and tracking links.

**Sources:** [src/llamafactory/webui/control.py:107-157](), [src/llamafactory/webui/common.py:212-215]()

---

## State Management and Persistence

### User Configuration

User preferences are persisted in `llamaboard_cache/user_config.yaml` ([src/llamafactory/webui/common.py:39-43]()).
- `load_config()`: Retrieves saved language, hub source, and last used model ([src/llamafactory/webui/common.py:74-80]()).
- `save_config()`: Updates the YAML file whenever the user changes top-level settings ([src/llamafactory/webui/common.py:83-100]()).

### CLI Command Generation

The Web UI bridges the visual interface to the CLI through:
- `gen_cmd(args)`: Generates a bash-formatted command string for the "Preview Command" feature ([src/llamafactory/webui/common.py:182-199]()).
- `save_cmd(args)`: Saves the arguments to a `training_args.yaml` file in the output directory for the subprocess to consume ([src/llamafactory/webui/common.py:202-209]()).

**Sources:** [src/llamafactory/webui/common.py:39-209](), [src/llamafactory/webui/engine.py:49-68]()

---

## Component System and Localization

The UI is modularized into component functions that return dictionaries of Gradio elements.

### Top Panel
Defined in `create_top()` ([src/llamafactory/webui/components/top.py:33-82]()), it handles model selection, hub switching (HF/ModelScope/OpenMind), and basic finetuning types. It uses `get_model_info` to automatically populate paths and templates ([src/llamafactory/webui/control.py:87-93]()).

### Localization
Localization is managed via the `LOCALES` dictionary ([src/llamafactory/webui/locales.py:15]()). Each component registered in the `Manager` can have its properties (label, info, value) updated dynamically via `Engine.change_lang()` ([src/llamafactory/webui/engine.py:77-83]()).

**Sources:** [src/llamafactory/webui/components/top.py:33-83](), [src/llamafactory/webui/locales.py:15-113](), [src/llamafactory/webui/engine.py:77-83]()

---

# Page: Training via Web UI

# Training via Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/webui/common.py](src/llamafactory/webui/common.py)
- [src/llamafactory/webui/components/top.py](src/llamafactory/webui/components/top.py)
- [src/llamafactory/webui/components/train.py](src/llamafactory/webui/components/train.py)
- [src/llamafactory/webui/control.py](src/llamafactory/webui/control.py)
- [src/llamafactory/webui/locales.py](src/llamafactory/webui/locales.py)
- [src/llamafactory/webui/runner.py](src/llamafactory/webui/runner.py)

</details>



This document describes how to configure and execute training jobs through the LLaMA Board web interface. It covers the training tab UI components, parameter configuration, process management, and monitoring capabilities.

For information about the overall web UI architecture, see [Web UI Architecture](). For chat and evaluation workflows, see [Chat and Evaluation via Web UI]().

---

## Purpose and Scope

The training interface provides a graphical method to configure and launch fine-tuning jobs without writing command-line arguments or YAML files. The `Runner` class [src/llamafactory/webui/runner.py:54-55]() manages subprocess execution, monitors training progress through log files, and provides real-time feedback including loss curves and resource usage. The system supports all training stages (PT, SFT, RM, PPO, DPO, KTO, ORPO, SimPO) and fine-tuning methods (LoRA, full, freeze).

---

## Training Tab UI Components

The training tab is constructed in [src/llamafactory/webui/components/train.py]() using Gradio components organized into collapsible accordions. The `create_train_tab` function [src/llamafactory/webui/components/train.py:37-414]() builds the complete interface.

### Main Configuration Panel

```mermaid
graph TB
    subgraph "Top Panel (Shared)"
        ModelName["model_name<br/>Dropdown"]
        ModelPath["model_path<br/>Textbox"]
        Template["template<br/>Dropdown"]
        FinetuningType["finetuning_type<br/>Dropdown"]
        CheckpointPath["checkpoint_path<br/>Dropdown(multiselect)"]
    end
    
    subgraph "Training Configuration"
        Stage["training_stage<br/>Dropdown<br/>pt/sft/rm/ppo/dpo/..."]
        DatasetDir["dataset_dir<br/>Textbox"]
        Dataset["dataset<br/>Dropdown(multiselect)"]
        LearningRate["learning_rate<br/>Textbox"]
        NumEpochs["num_train_epochs<br/>Textbox"]
        MaxGradNorm["max_grad_norm<br/>Textbox"]
        MaxSamples["max_samples<br/>Textbox"]
        ComputeType["compute_type<br/>Dropdown<br/>bf16/fp16/fp32/pure_bf16"]
    end
    
    subgraph "Batch & Sequence"
        CutoffLen["cutoff_len<br/>Slider<br/>4-131072"]
        BatchSize["batch_size<br/>Slider"]
        GradAccum["gradient_accumulation_steps<br/>Slider"]
        ValSize["val_size<br/>Slider<br/>0-1"]
        LRScheduler["lr_scheduler_type<br/>Dropdown"]
    end
    
    ModelName --> Stage
    Stage --> Dataset
    Dataset --> LearningRate
    LearningRate --> CutoffLen
```

**Key Components:**
- **training_stage** [src/llamafactory/webui/components/train.py:43](): Selects training objective (PT, SFT, RM, PPO, DPO, KTO, ORPO, SimPO) via `TRAINING_STAGES` [src/llamafactory/extras/constants.py:28]().
- **dataset_dir** [src/llamafactory/webui/components/train.py:44](): Path to `dataset_info.json` directory (default: `data`).
- **dataset** [src/llamafactory/webui/components/train.py:45](): Multiselect dropdown populated via `list_datasets()` function [src/llamafactory/webui/control.py:197]().
- **learning_rate** [src/llamafactory/webui/components/train.py:52](): Initial LR for AdamW (default: `5e-5`).
- **num_train_epochs** [src/llamafactory/webui/components/train.py:53](): Training epochs (default: `3.0`).
- **cutoff_len** [src/llamafactory/webui/components/train.py:70](): Maximum sequence length after tokenization.
- **batch_size** [src/llamafactory/webui/components/train.py:71](): Per-device batch size.
- **gradient_accumulation_steps** [src/llamafactory/webui/components/train.py:72](): Steps before optimizer update.

**Sources:** [src/llamafactory/webui/components/train.py:41-85](), [src/llamafactory/webui/components/top.py:33-82](), [src/llamafactory/webui/control.py:197-224]()

---

### Advanced Configuration Accordions

The UI includes specialized settings for different training scenarios:

#### 1. Extra Configurations Accordion

**Key Parameters:**
- **logging_steps** [src/llamafactory/webui/components/train.py:89](): Log interval (default: 5).
- **save_steps** [src/llamafactory/webui/components/train.py:90](): Checkpoint interval (default: 100).
- **extra_args** [src/llamafactory/webui/components/train.py:93](): JSON object for additional arguments (e.g., `{"optim": "adamw_torch"}`).
- **packing** [src/llamafactory/webui/components/train.py:97](): Enable sequence packing.
- **neat_packing** [src/llamafactory/webui/components/train.py:98](): Use block-diagonal attention masks to prevent cross-attention.
- **train_on_prompt** [src/llamafactory/webui/components/train.py:101](): Disable label masking on prompts (SFT only).
- **mask_history** [src/llamafactory/webui/components/train.py:102](): Train only on last turn of multi-turn conversations.
- **enable_thinking** [src/llamafactory/webui/components/train.py:109](): Support for reasoning/thinking model templates.
- **report_to** [src/llamafactory/webui/components/train.py:110-114](): External logging (none/wandb/tensorboard/mlflow/neptune/trackio).

**Sources:** [src/llamafactory/webui/components/train.py:87-171]()

#### 2. Freeze Tuning Configurations

For `finetuning_type="freeze"`, this accordion [src/llamafactory/webui/components/train.py:173-187]() controls which layers/modules are trainable:

| Component | Type | Purpose | Default |
|-----------|------|---------|---------|
| `freeze_trainable_layers` | Slider | Number of trainable layers from last (+) or first (-) | 2 |
| `freeze_trainable_modules` | Textbox | Module names to train (comma-separated) | "all" |
| `freeze_extra_modules` | Textbox | Additional modules beyond hidden layers | "" |

#### 3. LoRA Configurations

For `finetuning_type="lora"`, this accordion [src/llamafactory/webui/components/train.py:189-211]() exposes PEFT parameters:

| Component | Type | Default | Purpose |
|-----------|------|---------|---------|
| `lora_rank` | Slider | 8 | LoRA attention dimension (r) |
| `lora_alpha` | Slider | 16 | LoRA scaling factor |
| `lora_dropout` | Slider | 0 | Dropout probability for LoRA layers |
| `use_rslora` | Checkbox | False | Rank-stabilized LoRA |
| `use_dora` | Checkbox | False | Weight-decomposed LoRA |
| `use_pissa` | Checkbox | False | Principal Singular values and Singular vectors Adaptation |

---

### Control Buttons and Output Panel

```mermaid
graph LR
    subgraph "Action Buttons"
        PreviewBtn["cmd_preview_btn<br/>Preview Command"]
        SaveBtn["arg_save_btn<br/>Save Config"]
        LoadBtn["arg_load_btn<br/>Load Config"]
        StartBtn["start_btn<br/>Start Training<br/>(variant=primary)"]
        StopBtn["stop_btn<br/>Stop Training<br/>(variant=stop)"]
    end
    
    subgraph "Output Display"
        OutputDir["output_dir<br/>Dropdown"]
        ConfigPath["config_path<br/>Dropdown"]
        DeviceCount["device_count<br/>Textbox(readonly)"]
        DSStage["ds_stage<br/>Dropdown(none/2/3)"]
        DSOffload["ds_offload<br/>Checkbox"]
        ProgressBar["progress_bar<br/>Slider(readonly)"]
        OutputBox["output_box<br/>Markdown"]
        LossViewer["loss_viewer<br/>Plot"]
    end
    
    PreviewBtn --> OutputBox
    StartBtn --> ProgressBar
    StartBtn --> OutputBox
    StartBtn --> LossViewer
    StopBtn --> OutputBox
```

**Key Components:**
- **cmd_preview_btn** [src/llamafactory/webui/components/train.py:367](): Generates CLI command via `gen_cmd()` [src/llamafactory/webui/common.py:182]().
- **arg_save_btn** [src/llamafactory/webui/components/train.py:368](): Saves current configuration to `llamaboard_config/`.
- **start_btn** [src/llamafactory/webui/components/train.py:370](): Launches training subprocess via `Runner.run_train()` [src/llamafactory/webui/runner.py:357]().
- **ds_stage** [src/llamafactory/webui/components/train.py:382](): DeepSpeed ZeRO stage selection.

**Sources:** [src/llamafactory/webui/components/train.py:366-414](), [src/llamafactory/webui/runner.py:357-379]()

---

## Training Execution Flow

The `Runner` class [src/llamafactory/webui/runner.py:54]() manages the complete training lifecycle.

### Initialization and Validation

The `_initialize()` method [src/llamafactory/webui/runner.py:74-114]() performs pre-flight checks:
1. Ensures no conflicting job is `running` [src/llamafactory/webui/runner.py:80]().
2. Validates that `model_name`, `model_path`, and `dataset` are provided [src/llamafactory/webui/runner.py:83-90]().
3. Checks if `output_dir` is specified [src/llamafactory/webui/runner.py:96]().
4. Validates `extra_args` JSON syntax [src/llamafactory/webui/runner.py:99-102]().
5. For PPO, verifies `reward_model` presence [src/llamafactory/webui/runner.py:105-106]().

### Argument Construction

The `_parse_train_args()` method [src/llamafactory/webui/runner.py:126-290]() builds the final argument dictionary for the trainer:

```mermaid
graph TB
    subgraph "Natural Language Space (UI)"
        UIMethod["finetuning_type<br/>(Dropdown)"]
        UIStage["training_stage<br/>(Dropdown)"]
        UIBooster["booster<br/>(Dropdown)"]
    end
    
    subgraph "Code Entity Space (Runner._parse_train_args)"
        ArgMethod["finetuning_type<br/>(str)"]
        ArgStage["stage<br/>(str)"]
        ArgBooster["flash_attn / use_unsloth<br/>(bool/str)"]
        ArgOut["output_dir<br/>(Path)"]
    end
    
    UIMethod -- "Direct Mapping" --> ArgMethod
    UIStage -- "TRAINING_STAGES lookup" --> ArgStage
    UIBooster -- "Logic Switch" --> ArgBooster
    ArgMethod & ArgStage & ArgBooster --> FinalArgs["args dict"]
```

**Logic Blocks:**
- **Booster Logic** [src/llamafactory/webui/runner.py:141-143](): Maps "flashattn2" to `flash_attn="fa2"`, "unsloth" to `use_unsloth=True`, and "liger_kernel" to `enable_liger_kernel=True`.
- **Packing** [src/llamafactory/webui/runner.py:158-159](): Configures sequence packing or block-diagonal neat packing.
- **DeepSpeed** [src/llamafactory/webui/runner.py:285-288](): Selects pre-generated JSON configs from `DEFAULT_CACHE_DIR` based on UI stage/offload selection.

**Sources:** [src/llamafactory/webui/runner.py:126-290](), [src/llamafactory/webui/common.py:228-286]()

### Subprocess Launch

Training is launched as a separate process to avoid blocking the Gradio event loop [src/llamafactory/webui/runner.py:357-379]():

1. **Environment Variables**: Sets `LLAMABOARD_ENABLED=1` and `LLAMABOARD_WORKDIR` [src/llamafactory/webui/runner.py:371-372]().
2. **Command Generation**: Uses `save_cmd()` [src/llamafactory/webui/common.py:202]() to write cleaned arguments to `training_args.yaml`.
3. **Execution**: Spawns `llamafactory-cli train` using `subprocess.Popen` [src/llamafactory/webui/runner.py:378]().

---

## Training Monitoring

The `monitor()` generator [src/llamafactory/webui/runner.py:404-460]() provides real-time updates:

```mermaid
graph TD
    subgraph "Monitoring Loop"
        ReadLog["Read trainer_log.jsonl"]
        ReadState["Read trainer_state.json"]
        GetInfo["get_trainer_info()"]
        YieldUI["Yield UI Updates"]
    end
    
    Subprocess["Training Subprocess"] -- "Writes" --> LogFiles["Filesystem logs"]
    LogFiles -- "Read by" --> ReadLog
    ReadLog & ReadState --> GetInfo
    GetInfo --> YieldUI
    YieldUI -- "Updates" --> Gradio["Gradio Components"]
```

**Monitoring Features:**
- **Progress Tracking**: Parses `trainer_log.jsonl` to update the `progress_bar` [src/llamafactory/webui/runner.py:431]().
- **Loss Visualization**: Uses `get_trainer_info()` [src/llamafactory/webui/control.py:107]() to generate Plotly figures for the `loss_viewer`.
- **Process Control**: Checks `self.aborted` flag and calls `abort_process()` [src/llamafactory/webui/common.py:46]() to kill the PID tree if the user clicks stop [src/llamafactory/webui/runner.py:69-72]().

**Sources:** [src/llamafactory/webui/runner.py:404-460](), [src/llamafactory/webui/common.py:46-56](), [src/llamafactory/webui/control.py:107-158]()

---

## Argument Persistence

The Web UI supports saving and loading training configurations to facilitate reproducibility.

- **Saving**: `save_args()` [src/llamafactory/webui/common.py:163]() serializes the UI state to YAML in `DEFAULT_CONFIG_DIR`.
- **Loading**: `load_args()` [src/llamafactory/webui/common.py:154]() reads YAML files and restores values to the corresponding Gradio components via `Runner.load_args()` [src/llamafactory/webui/runner.py:478-490]().
- **Automatic Recovery**: `check_output_dir()` [src/llamafactory/webui/runner.py:492-505]() looks for `llamaboard_config.yaml` in the output directory to restore settings from an existing checkpoint.

**Sources:** [src/llamafactory/webui/runner.py:462-505](), [src/llamafactory/webui/common.py:154-168]()

---

# Page: Chat and Evaluation via Web UI

# Chat and Evaluation via Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/api/chat.py](src/llamafactory/api/chat.py)
- [src/llamafactory/api/protocol.py](src/llamafactory/api/protocol.py)
- [src/llamafactory/webui/chatter.py](src/llamafactory/webui/chatter.py)
- [src/llamafactory/webui/components/chatbot.py](src/llamafactory/webui/components/chatbot.py)
- [src/llamafactory/webui/components/eval.py](src/llamafactory/webui/components/eval.py)
- [src/llamafactory/webui/components/export.py](src/llamafactory/webui/components/export.py)
- [src/llamafactory/webui/components/infer.py](src/llamafactory/webui/components/infer.py)
- [src/llamafactory/webui/css.py](src/llamafactory/webui/css.py)

</details>



This page documents how to use the LLaMA Board web interface for interactive chat testing, automated evaluation, and model export. These features provide a graphical interface for interacting with trained models and preparing them for deployment.

## Overview

The web interface provides three specialized tabs for post-training workflows:

1.  **Chat Tab (Inference)**: Load a model and interact with it conversationally. It supports text, images, videos, and audio inputs, as well as specialized "thinking" displays for reasoning models.
2.  **Evaluation Tab**: Run automated benchmarks on datasets to compute metrics like BLEU, ROUGE, or accuracy.
3.  **Export Tab**: Merge LoRA adapters into base models, quantize models using GPTQ, and save them in formats suitable for deployment (e.g., HuggingFace, Ollama).

---

## Chat Interface Architecture

The chat functionality is implemented through the `WebChatModel` class [src/llamafactory/webui/chatter.py:80](), which extends the core `ChatModel` [src/llamafactory/chat/chat_model.py:16]() API to handle Gradio-specific state and UI interactions.

### System Mapping: Chat Components

```mermaid
graph TB
    subgraph "Web UI Layer (components/chatbot.py)"
        ChatBox["gr.Chatbot (type='messages')<br/>[src/llamafactory/webui/components/chatbot.py:61]"]
        SubmitBtn["gr.Button<br/>[src/llamafactory/webui/components/chatbot.py:82]"]
        MMBox["Multimodal Box<br/>[src/llamafactory/webui/components/chatbot.py:71]"]
    end
    
    subgraph "Chat Logic (chatter.py)"
        WebChatModel["class WebChatModel<br/>[src/llamafactory/webui/chatter.py:80]"]
        LoadModel["load_model()<br/>[src/llamafactory/webui/chatter.py:101]"]
        Append["append()<br/>[src/llamafactory/webui/chatter.py:175]"]
        Stream["stream()<br/>[src/llamafactory/webui/chatter.py:193]"]
        FormatResp["_format_response()<br/>[src/llamafactory/webui/chatter.py:46]"]
    end
    
    subgraph "Inference Engine (chat.py)"
        ChatModel["class ChatModel<br/>[src/llamafactory/chat/chat_model.py:16]"]
        BaseEngine["BaseEngine<br/>(HF/vLLM/SGLang)<br/>[src/llamafactory/chat/base_engine.py:18]"]
    end

    SubmitBtn --> Append
    Append --> Stream
    Stream --> ChatModel
    ChatModel --> BaseEngine
    BaseEngine -- "Tokens" --> Stream
    Stream --> FormatResp
    FormatResp --> ChatBox
    MMBox --> Stream
```

**Key Implementation Details**

*   **Model Loading**: The `load_model` function [src/llamafactory/webui/chatter.py:101-159]() reads parameters from the UI (model path, adapter path, backend) and initializes the `ChatModel`. It supports `huggingface`, `vllm`, and `sglang` backends [src/llamafactory/webui/components/infer.py:37]().
*   **Streaming**: The `stream` method [src/llamafactory/webui/chatter.py:193-246]() manages the token generation loop. It handles multimodal inputs (images, video, audio) by passing them to the engine [src/llamafactory/webui/chatter.py:222-224]().
*   **Thinking Mode**: For reasoning models (e.g., DeepSeek-R1), the UI uses `_format_response` [src/llamafactory/webui/chatter.py:46-69]() to wrap "thought" tokens in an expandable HTML `<details>` block, styled via custom CSS [src/llamafactory/webui/css.py:23-47]().

**Sources**: [src/llamafactory/webui/chatter.py:46-246](), [src/llamafactory/webui/components/chatbot.py:61-118](), [src/llamafactory/webui/components/infer.py:37-64](), [src/llamafactory/webui/css.py:23-47]()

---

## Evaluation Workflow

The Evaluation tab enables batch inference on datasets to measure model performance. Unlike the Chat tab, which runs in-process, Evaluation spawns a separate subprocess via the `Runner`.

### Data Flow: Evaluation Subprocess

```mermaid
sequenceDiagram
    participant UI as "Eval Tab (eval.py)"
    participant Runner as "Runner (runner.py)"
    participant CLI as "llamafactory-cli"
    participant Logs as "all_results.json"

    UI->>Runner: start_btn.click() [src/llamafactory/webui/components/eval.py:88]
    Runner->>Runner: _parse_eval_args()
    Runner->>CLI: Popen(["llamafactory-cli", "train", ...])
    Note over CLI: Executes SFT stage<br/>with predict_with_generate=True
    CLI->>Logs: Write metrics
    Runner->>Logs: monitor() loop reads logs
    Runner->>UI: Update progress_bar & output_box [src/llamafactory/webui/components/eval.py:85]
```

**Evaluation Parameters**

The `create_eval_tab` function [src/llamafactory/webui/components/eval.py:33-94]() defines the interface for:
*   **Dataset Selection**: Multi-select dropdown for datasets defined in `dataset_info.json` [src/llamafactory/webui/components/eval.py:39]().
*   **Predict with Generate**: The UI triggers the evaluation workflow which sets `predict_with_generate=True` to enable sequence generation for metric calculation (e.g., ROUGE, BLEU) [src/llamafactory/webui/components/eval.py:49]().
*   **Output Management**: Results are displayed in the UI via the `output_box` [src/llamafactory/webui/components/eval.py:73]().

**Sources**: [src/llamafactory/webui/components/eval.py:33-94](), [src/llamafactory/webui/components/data.py:15-30]()

---

## Model Export and Quantization

The Export tab allows users to consolidate their training results into a deployable format.

### System Mapping: Export Logic

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Adapter Merging** | `export_model` [src/llamafactory/train/tuner.py:22]() | Merges LoRA/QLoRA adapters into the base model weights. |
| **Quantization** | `export_quantization_bit` [src/llamafactory/webui/components/export.py:96]() | Applies GPTQ quantization (2, 3, 4, or 8-bit). |
| **Export Format** | `export_legacy_format` [src/llamafactory/webui/components/export.py:99]() | Toggles between modern Safetensors and legacy PyTorch bin formats. |
| **Hub Integration** | `export_hub_model_id` [src/llamafactory/webui/components/export.py:94]() | Optionally pushes the exported model directly to Hugging Face Hub. |

**Export Constraints**
The UI includes logic to prevent invalid configurations, such as disabling quantization when multiple adapters are selected [src/llamafactory/webui/components/export.py:40-44](). The `save_model` function [src/llamafactory/webui/components/export.py:47-115]() validates inputs before calling the core tuner's export logic.

**Sources**: [src/llamafactory/webui/components/export.py:40-115](), [src/llamafactory/train/tuner.py:22-35]()

---

## Multimodal and Tool Support

The Web UI leverages the core API's protocol to handle complex inputs.

### Protocol and Security
The interface uses OpenAI-compatible protocols defined in `protocol.py` [src/llamafactory/api/protocol.py:85-110](). When processing multimodal content, the system handles base64, local files, and web URIs [src/llamafactory/api/chat.py:121-160]().

*   **LFI Protection**: Local file paths are checked via `check_lfi_path` [src/llamafactory/api/chat.py:127]().
*   **SSRF Protection**: Web URIs are validated via `check_ssrf_url` [src/llamafactory/api/chat.py:130]().

### Tool Call Processing
The `WebChatModel` supports tool use by allowing users to input a JSON schema in the `tools` textbox [src/llamafactory/webui/components/chatbot.py:69](). The schema is validated via `check_json_schema` [src/llamafactory/webui/components/chatbot.py:34-47](). Model responses containing tool calls are processed and can be rendered back to the UI.

**Sources**: [src/llamafactory/api/chat.py:121-160](), [src/llamafactory/api/protocol.py:85-110](), [src/llamafactory/webui/components/chatbot.py:34-93]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests_cuda.yml](.github/workflows/tests_cuda.yml)
- [.github/workflows/tests_npu.yml](.github/workflows/tests_npu.yml)
- [requirements/npu.txt](requirements/npu.txt)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)

</details>



This document provides an overview of LlamaFactory's advanced features, specialized configurations, and optimization techniques. These topics extend beyond standard fine-tuning workflows and enable cutting-edge research, hardware-specific optimizations, and production-grade deployments.

**Scope**: This page covers the architecture and integration points for advanced features. For detailed configuration and usage:
- Hardware-specific setup and optimizations: see [Hardware Support](#9.1)
- Complete environment variable reference: see [Environment Variables and Configuration](#9.2)
- Performance tuning and acceleration techniques: see [Performance Optimization](#9.3)
- MoE model training and deployment: see [Mixture-of-Experts (MoE) Models](#9.4)
- V1 Experimental Architecture: see [V1 Architecture (Experimental)](#9.5)

For basic training configuration and standard workflows, see [Configuration System](#3) and [Training System](#6).

---

## System Architecture for Advanced Features

LlamaFactory implements a modular architecture where advanced features are conditionally activated based on configuration, environment variables, and runtime checks. The system performs early validation during argument parsing to ensure compatibility and prevent expensive failures during training.

### Hardware Abstraction Layer

The system implements a unified interface for different hardware accelerators, automatically detecting available devices and configuring appropriate memory management and computation strategies.

```mermaid
flowchart LR
    subgraph "Device Detection [src/llamafactory/extras/misc.py]"
        GetDevice["get_current_device()"]
        GetCount["get_device_count()"]
        GetTorch["get_torch_device()"]
    end
    
    subgraph "Hardware Backends"
        CUDA["CUDA<br/>is_torch_cuda_available"]
        NPU["NPU (Ascend)<br/>is_torch_npu_available"]
        XPU["XPU (Intel)<br/>is_torch_xpu_available"]
        MPS["MPS (Apple)<br/>is_torch_mps_available"]
        CPU["CPU<br/>fallback"]
    end
    
    subgraph "Hardware-Specific Logic"
        CUDAOpt["FlashAttention<br/>SDPA"]
        NPUOpt["CANN version<br/>npu.is_bf16_supported"]
        XPUOpt["XPU Device<br/>Namespace"]
        MPSOpt["MPS Device<br/>Namespace"]
    end
    
    GetDevice --> CUDA
    GetDevice --> NPU
    GetDevice --> XPU
    GetDevice --> MPS
    GetDevice --> CPU
    
    CUDA --> CUDAOpt
    NPU --> NPUOpt
    XPU --> XPUOpt
    MPS --> MPSOpt
    
    GetTorch --> TorchNS["torch.cuda / torch.npu / torch.mps"]
```

**Sources**: [src/llamafactory/extras/misc.py:144-199](), [src/llamafactory/extras/env.py:49-59]()

---

## Environment Variable Configuration System

LlamaFactory uses environment variables to control system behavior without modifying code or configuration files. This enables runtime feature toggling, debugging, and platform-specific optimizations.

### Core Environment Variables

| Variable | Usage in Code | Purpose |
|----------|---------------|---------|
| `USE_MODELSCOPE_HUB` | [src/llamafactory/__init__.py:24]() | Use ModelScope as the model/dataset hub. |
| `USE_OPENMIND_HUB` | [src/llamafactory/__init__.py:25]() | Use OpenMind as the model/dataset hub. |
| `FORCE_TORCHRUN` | [src/llamafactory/__init__.py:22]() | Force the use of `torchrun` for distributed training. |
| `DISABLE_VERSION_CHECK` | [src/llamafactory/extras/misc.py:78]() | Skips dependency version validation in `check_dependencies`. |
| `RECORD_VRAM` | [src/llamafactory/__init__.py:21]() | Enables detailed VRAM recording during execution. |

**Sources**: [src/llamafactory/__init__.py:20-26](), [src/llamafactory/extras/misc.py:76-80]()

---

## Performance Optimization Framework

LlamaFactory integrates multiple performance optimization techniques that can be combined based on hardware capabilities and model characteristics.

### Sequence Packing and Attention

Sequence packing concatenates multiple training sequences into a single batch to maximize GPU utilization. The system uses specialized utilities to manage these packed sequences for attention mechanisms like FlashAttention.

```mermaid
flowchart TD
    subgraph "Packing Logic [src/llamafactory/model/model_utils/packing.py]"
        GetSeqLen["get_seqlens_in_batch()"]
        GetUnpad["get_unpad_data()"]
    end

    subgraph "Attention Forward [src/llamafactory/model/model_utils/longlora.py]"
        LlamaFA2["llama_flash_attention_2_forward"]
        LlamaSDPA["llama_sdpa_attention_forward"]
        Shift["shift() - S2-Attn"]
    end

    Mask["attention_mask"] --> GetSeqLen
    GetSeqLen --> GetUnpad
    GetUnpad -->|"cu_seqlens / max_seqlen"| LlamaFA2
    Shift -->|"group_size_ratio"| LlamaSDPA
```

**Sources**: [src/llamafactory/model/model_utils/packing.py:50-102](), [src/llamafactory/model/model_utils/longlora.py:91-104](), [src/llamafactory/model/model_utils/longlora.py:141-151]()

### Optimization Features
- **FlashAttention-2**: Integrated via custom forward patches for models like Llama to support long-context training [src/llamafactory/model/model_utils/longlora.py:141-151]().
- **S²-Attn (LongLoRA)**: Implements shifted sparse attention by rolling hidden states across groups to handle extended contexts [src/llamafactory/model/model_utils/longlora.py:96-104]().
- **NPU Kernels**: Specialized support for Ascend NPU, including CANN version detection and BF16 support checks [src/llamafactory/extras/env.py:55-59](), [src/llamafactory/extras/misc.py:41-45]().

---

## Mixture-of-Experts (MoE) Support

LlamaFactory provides specialized handling for MoE architectures. A key challenge with MoE models is the calculation of total parameters, especially when using distributed strategies like DeepSpeed ZeRO-3 where weights might be sharded or initialized empty.

The `count_parameters` utility handles these cases by checking for `ds_numel` attributes and accounting for bitsandbytes 4-bit linear layers [src/llamafactory/extras/misc.py:117-141]().

**Sources**: [src/llamafactory/extras/misc.py:122-135]()

---

## Next Steps

- **Hardware-specific optimizations**: [Hardware Support](#9.1) covers CUDA, NPU (Ascend), ROCm, and MPS.
- **Complete environment variable reference**: [Environment Variables and Configuration](#9.2) lists all system toggles.
- **Performance tuning guide**: [Performance Optimization](#9.3) provides acceleration recipes.
- **MoE model training**: [Mixture-of-Experts (MoE) Models](#9.4) covers MoE-specific configurations.
- **V1 Experimental Architecture**: [V1 Architecture (Experimental)](#9.5) details the new plugin-based engine.

---

# Page: Hardware Support

# Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-cuda/Dockerfile](docker/docker-cuda/Dockerfile)
- [docker/docker-cuda/Dockerfile.base](docker/docker-cuda/Dockerfile.base)
- [docker/docker-cuda/docker-compose.yml](docker/docker-cuda/docker-compose.yml)
- [docker/docker-npu/Dockerfile](docker/docker-npu/Dockerfile)
- [docker/docker-npu/docker-compose.yml](docker/docker-npu/docker-compose.yml)
- [docker/docker-rocm/Dockerfile](docker/docker-rocm/Dockerfile)
- [docker/docker-rocm/docker-compose.yml](docker/docker-rocm/docker-compose.yml)
- [examples/accelerate/fsdp2_config_qwen35_moe.yaml](examples/accelerate/fsdp2_config_qwen35_moe.yaml)
- [examples/ascend/qwen3_5moe_lora_sft_fsdp2.yaml](examples/ascend/qwen3_5moe_lora_sft_fsdp2.yaml)
- [examples/ascend/qwen3_full_sft_fsdp2.yaml](examples/ascend/qwen3_full_sft_fsdp2.yaml)
- [examples/ascend/qwen3moe_full_sft_fsdp.yaml](examples/ascend/qwen3moe_full_sft_fsdp.yaml)
- [examples/ascend/qwen3vlmoe_full_sft_fsdp2.yaml](examples/ascend/qwen3vlmoe_full_sft_fsdp2.yaml)
- [requirements/triton_ascend.txt](requirements/triton_ascend.txt)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/third_party/triton/chunk_delta_h.py](src/llamafactory/third_party/triton/chunk_delta_h.py)
- [src/llamafactory/third_party/triton/chunk_gated_delta_rule.py](src/llamafactory/third_party/triton/chunk_gated_delta_rule.py)
- [src/llamafactory/third_party/triton/chunk_o.py](src/llamafactory/third_party/triton/chunk_o.py)
- [src/llamafactory/third_party/triton/chunk_scaled_dot_kkt.py](src/llamafactory/third_party/triton/chunk_scaled_dot_kkt.py)
- [src/llamafactory/third_party/triton/cumsum.py](src/llamafactory/third_party/triton/cumsum.py)

</details>



## Purpose and Scope

This page documents LlamaFactory's support for diverse hardware platforms including NVIDIA GPUs (CUDA), Huawei NPUs (Ascend), AMD GPUs (ROCm), Apple Silicon (MPS), Intel GPUs (XPU), and CPU. It covers device detection, containerization, hardware-specific kernels (particularly for NPU and Triton-based optimizations), and platform-specific optimizations.

LlamaFactory provides unified abstractions that enable training and inference across multiple hardware platforms with minimal configuration changes.

---

## Hardware Detection and Device Selection

LlamaFactory implements automatic hardware detection through platform-agnostic device management functions. The system queries PyTorch's hardware availability utilities and selects the most capable device automatically.

### Device Detection Flow

Title: Device Detection Logic in get_current_device()
```mermaid
flowchart TD
    Start["get_current_device()"] --> CheckXPU{"is_torch_xpu_available()"}
    CheckXPU -->|True| UseXPU["device = 'xpu:{os.getenv(LOCAL_RANK)}'"]
    CheckXPU -->|False| CheckNPU{"is_torch_npu_available()"}
    
    CheckNPU -->|True| UseNPU["device = 'npu:{os.getenv(LOCAL_RANK)}'"]
    CheckNPU -->|False| CheckMPS{"is_torch_mps_available()"}
    
    CheckMPS -->|True| UseMPS["device = 'mps:{os.getenv(LOCAL_RANK)}'"]
    CheckMPS -->|False| CheckCUDA{"is_torch_cuda_available()"}
    
    CheckCUDA -->|True| UseCUDA["device = 'cuda:{os.getenv(LOCAL_RANK)}'"]
    CheckCUDA -->|False| UseCPU["device = 'cpu'"]
    
    UseXPU --> Return["return torch.device(device)"]
    UseNPU --> Return
    UseMPS --> Return
    UseCUDA --> Return
    UseCPU --> Return
```

**Device Detection Priority:** XPU → NPU → MPS → CUDA → CPU. The `get_current_device()` function in [src/llamafactory/extras/misc.py:144-157]() implements this logic, defaulting to the `LOCAL_RANK` environment variable for the device index.

**Sources:** [src/llamafactory/extras/misc.py:144-157](), [src/llamafactory/extras/misc.py:160-173]()

---

## Platform Containerization

LlamaFactory provides specialized Docker environments for the primary hardware backends, ensuring that drivers and specialized libraries (like CANN for NPU or ROCm for AMD) are correctly configured.

### Docker Support Matrix

| Platform | Base Image | Key Dependencies | Configuration |
|----------|------------|------------------|---------------|
| **CUDA** | `hiyouga/pytorch:th2.6.0-cu124...` | `flash-attn` | Uses `nvidia` runtime in Compose [docker/docker-cuda/docker-compose.yml:21-23]() |
| **NPU** | `quay.io/ascend/cann:9.0.0...` | `torch-npu`, `triton-ascend` | Maps `/dev/davinci*` devices [docker/docker-npu/docker-compose.yml:23-27]() |
| **ROCm** | `rocm/pytorch:rocm7.2...` | `bitsandbytes`, `liger-kernel` | Maps `/dev/kfd` and `/dev/dri` [docker/docker-rocm/docker-compose.yml:17-19]() |

### NPU Environment Setup
The NPU Dockerfile specifically handles the Huawei CANN (Compute Architecture for Neural Networks) environment. It sources the toolkit environment variables [docker/docker-npu/Dockerfile:36]() and installs NPU-specific requirements including `torch-npu` and `triton-ascend` [docker/docker-npu/Dockerfile:38-39]().

**Sources:** [docker/docker-cuda/Dockerfile:1-63](), [docker/docker-npu/Dockerfile:1-62](), [docker/docker-rocm/Dockerfile:1-70](), [docker/docker-npu/docker-compose.yml:1-59]()

---

## Hardware-Specific Optimizations

### Triton Kernels for Ascend (NPU)
LlamaFactory integrates specialized Triton kernels for Ascend hardware via the `triton-ascend` package [requirements/triton_ascend.txt:1-2](). These kernels provide high-performance implementations of chunked operations.

For example, the `chunk_bwd_kernel_dqkwg` in [src/llamafactory/third_party/triton/chunk_o.py:34-210]() implements a backward pass for chunked operations that is optimized for hardware with variable sequence length support (`IS_VARLEN`) [src/llamafactory/third_party/triton/chunk_o.py:68-73]().

### Hardware-to-Code Mapping: Triton Kernel Structure

Title: Data Flow in Triton Chunk Backward Kernel
```mermaid
graph TD
    subgraph "Triton Kernel: chunk_bwd_kernel_dqkwg"
        Input["q, k, v, do, h, dh"] --> Load["tl.load(chunk_indices)"]
        Load --> VarlenCheck{"IS_VARLEN?"}
        VarlenCheck -->|Yes| Offsets["bos, eos from cu_seqlens"]
        VarlenCheck -->|No| Offsets["Standard Block Offsets"]
        Offsets --> BlockPtr["tl.make_block_ptr(q_h, k_h, v_h)"]
        BlockPtr --> DotProds["tl.dot(b_do, b_h) / tl.dot(b_v, b_dh)"]
        DotProds --> Store["tl.store(p_dq, p_dk)"]
    end
    
    [src/llamafactory/third_party/triton/chunk_o.py:34-210] --> Triton
```

### Flash Attention and Sequence Packing
For hardware supporting Flash Attention (CUDA and NPU), LlamaFactory provides utilities to unpad data for the `varlen` function. The `get_unpad_data` function calculates cumulative sequence lengths (`cu_seqlens`) and indices of non-masked tokens [src/llamafactory/model/model_utils/packing.py:76-102]().

**Sources:** [src/llamafactory/third_party/triton/chunk_o.py:1-210](), [src/llamafactory/model/model_utils/packing.py:76-102](), [requirements/triton_ascend.txt:1-3]()

---

## Memory Management and Precision

LlamaFactory provides unified memory management APIs that work across all hardware platforms.

### Unified Memory APIs

| Function | Implementation Detail | Source |
|----------|-----------------------|--------|
| `get_current_device()` | Detects XPU/NPU/MPS/CUDA/CPU | [src/llamafactory/extras/misc.py:144-157]() |
| `get_device_count()` | Returns count for XPU/NPU/MPS/CUDA | [src/llamafactory/extras/misc.py:187-198]() |
| `get_torch_device()` | Returns the torch namespace (e.g., `torch.npu`) | [src/llamafactory/extras/misc.py:176-185]() |

### Precision Detection
Hardware-specific precision support is determined at runtime:
*   **BF16:** Supported on CUDA (Ampere+) or NPU if `torch.npu.is_bf16_supported()` returns true [src/llamafactory/extras/misc.py:43-45]().
*   **FP16:** Generally supported on CUDA and NPU [src/llamafactory/extras/misc.py:41]().

**Sources:** [src/llamafactory/extras/misc.py:41-45](), [src/llamafactory/extras/misc.py:176-198]()

---

## Configuration Examples

### NPU Full Fine-Tuning (FSDP2)
Ascend hardware supports distributed training using FSDP2. Configurations for models like Qwen2.5-7B or Qwen3-MoE on NPU often use FSDP2 for efficient memory sharding [examples/ascend/qwen3_full_sft_fsdp2.yaml:1-10]().

### FSDP2 Configuration for MoE
The FSDP2 configuration [examples/accelerate/fsdp2_config_qwen35_moe.yaml:1-21]() specifies the layer classes to wrap, which is critical for Mixture-of-Experts (MoE) models where experts are sharded across devices.

**Sources:** [examples/ascend/qwen3_full_sft_fsdp2.yaml:1-10](), [examples/accelerate/fsdp2_config_qwen35_moe.yaml:1-21](), [examples/ascend/qwen3moe_full_sft_fsdp.yaml:1-47]()

---

# Page: Environment Variables and Configuration

# Environment Variables and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.local](.env.local)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests_cuda.yml](.github/workflows/tests_cuda.yml)
- [.github/workflows/tests_npu.yml](.github/workflows/tests_npu.yml)
- [requirements/npu.txt](requirements/npu.txt)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)

</details>



This document provides a comprehensive reference for environment variables used throughout LlamaFactory and explains how they control system behavior. These variables offer runtime configuration without modifying code or configuration files, enabling flexible deployment across different environments and use cases.

For argument-based configuration (ModelArguments, DataArguments, etc.), see [Configuration System](#3). For hardware-specific settings beyond environment variables, see [Hardware Support](#9.1).

---

## Overview of Environment Variable System

LlamaFactory uses environment variables to control optional features, hub selection, logging behavior, hardware acceleration, and development settings. These variables are checked at runtime using the `is_env_enabled()` function and dedicated helper functions.

### Environment Variable Checking Mechanism

```mermaid
flowchart TD
    EnvVar["Environment Variable<br/>(e.g., USE_MODELSCOPE_HUB)"]
    GetEnv["os.getenv(env_var, default)"]
    IsEnabled["is_env_enabled()<br/>misc.py:231-233"]
    
    EnvVar --> GetEnv
    GetEnv --> IsEnabled
    
    IsEnabled --> CheckValue{"Value in<br/>['true', 'y', '1']?"}
    CheckValue -->|Yes| ReturnTrue["Return True"]
    CheckValue -->|No| ReturnFalse["Return False"]
    
    HelperFuncs["Helper Functions"]
    HelperFuncs --> UseModelScope["use_modelscope()<br/>misc.py:304-305"]
    HelperFuncs --> UseOpenMind["use_openmind()<br/>misc.py:308-309"]
    HelperFuncs --> UseRay["use_ray()<br/>misc.py:312-313"]
    HelperFuncs --> UseKT["use_kt()<br/>misc.py:316-317"]
    
    UseModelScope --> IsEnabled
    UseOpenMind --> IsEnabled
    UseRay --> IsEnabled
    UseKT --> IsEnabled
```

**Sources:** [src/llamafactory/extras/misc.py:231-233](), [src/llamafactory/extras/misc.py:304-317]()

---

## Core Environment Variables

### System-Wide Variables

| Variable | Default | Purpose | Code Reference |
|----------|---------|---------|----------------|
| `DISABLE_VERSION_CHECK` | `0` | Skip dependency version validation | [misc.py:78-80]() |
| `LLAMAFACTORY_VERBOSITY` | `INFO` | Set logging verbosity level | [__init__.py:23]() |
| `FORCE_TORCHRUN` | `0` | Force using torchrun for execution | [__init__.py:22]() |
| `FORCE_CHECK_IMPORTS` | `0` | Force import checking in custom models | [misc.py:250-251]() |
| `USE_V1` | `0` | Enable the experimental v1 architecture | [__init__.py:25]() |
| `USE_MCA` | `0` | Enable Model Controller Adapter (mcore-adapter) | [.env.local:40]() |

The `DISABLE_VERSION_CHECK` variable is particularly useful in containerized environments where version mismatches are known and acceptable. When enabled, the system logs a warning but proceeds:

```python
# From misc.py:78-80
if is_env_enabled("DISABLE_VERSION_CHECK") and not mandatory:
    logger.warning_rank0_once("Version checking has been disabled, may lead to unexpected behaviors.")
    return
```

The `USE_V1` variable is a critical toggle that switches the entire engine from the stable v0 (hparams-based) system to the new v1 (plugin-based) architecture.

**Sources:** [src/llamafactory/extras/misc.py:76-92](), [src/llamafactory/__init__.py:20-26](), [.env.local:11-23]()

---

## Hub Selection Variables

LlamaFactory supports three model hubs: Hugging Face (default), ModelScope, and OpenMind. These variables control which hub to use for downloading models and datasets.

### Hub Configuration

| Variable | Default | Purpose | Checked By |
|----------|---------|---------|------------|
| `USE_MODELSCOPE_HUB` | `0` | Use ModelScope hub (China-based) | `use_modelscope()` |
| `USE_OPENMIND_HUB` | `0` | Use OpenMind hub (China-based) | `use_openmind()` |

### Hub Selection Flow

```mermaid
flowchart TD
    LoadModel["Load Model Request"]
    CheckMS{"USE_MODELSCOPE_HUB<br/>enabled?"}
    CheckOM{"USE_OPENMIND_HUB<br/>enabled?"}
    
    LoadModel --> CheckMS
    CheckMS -->|Yes| MSDownload["ModelScope Download<br/>snapshot_download()<br/>misc.py:272-286"]
    CheckMS -->|No| CheckOM
    CheckOM -->|Yes| OMDownload["OpenMind Download<br/>snapshot_download()<br/>misc.py:291-300"]
    CheckOM -->|No| HFDownload["Hugging Face Download<br/>Default behavior"]
    
    MSDownload --> VersionCheck["check_version()<br/>'modelscope>=1.14.0'"]
    OMDownload --> VersionCheckOM["check_version()<br/>'openmind>=0.8.0'"]
    
    VersionCheck --> MSAuth{"ms_hub_token<br/>provided?"}
    MSAuth -->|Yes| MSLogin["HubApi.login()"]
    MSAuth -->|No| MSSnapshot
    MSLogin --> MSSnapshot["snapshot_download()<br/>with WeakFileLock"]
    
    VersionCheckOM --> OMSnapshot["snapshot_download()<br/>with WeakFileLock"]
    
    MSSnapshot --> Return["Return model_path"]
    OMSnapshot --> Return
    HFDownload --> Return
```

**Implementation Details:**

When `USE_MODELSCOPE_HUB=1`, the system:
1. Checks for `modelscope>=1.14.0` installation [src/llamafactory/extras/misc.py:272-273]().
2. Uses `WeakFileLock` to prevent concurrent downloads: `~/.cache/llamafactory/modelscope.lock` [src/llamafactory/extras/misc.py:274-275]().
3. Converts `main` revision to `master` for ModelScope compatibility [src/llamafactory/extras/misc.py:277-278]().
4. Supports authentication via `ms_hub_token` in ModelArguments [src/llamafactory/extras/misc.py:280-282]().

**Sources:** [src/llamafactory/extras/misc.py:267-302](), [src/llamafactory/extras/misc.py:304-309]()

---

## Training and Inference Variables

### Backend Selection

| Variable | Default | Purpose | Affects |
|----------|---------|---------|---------|
| `USE_RAY` | `0` | Enable Ray distributed training | Training launcher |
| `USE_KT` | `0` | Enable KTransformers inference backend | Inference engine selection |
| `USE_MCA` | `0` | Enable Model Controller Adapter | Hardware backend selection |

**Sources:** [src/llamafactory/extras/misc.py:312-317](), [.env.local:17-18](), [.env.local:40]()

### Performance Monitoring

| Variable | Default | Purpose | Code Location |
|----------|---------|---------|---------------|
| `RECORD_VRAM` | `0` | Record VRAM usage in training logs | [__init__.py:21]() |

When `RECORD_VRAM=1`, the system enables peak memory tracking. This uses `get_peak_memory()` which supports CUDA, NPU, MPS, and XPU devices [src/llamafactory/extras/misc.py:195-206]().

**Sources:** [src/llamafactory/__init__.py:21](), [src/llamafactory/extras/misc.py:195-206]()

---

## Web UI and Monitoring Variables

### LLaMA Board Configuration

| Variable | Default | Purpose | Usage |
|----------|---------|---------|-------|
| `LLAMABOARD_ENABLED` | `0` | Enable web UI mode | Reserved internal toggle |
| `LLAMABOARD_WORKDIR` | - | Working directory for UI logs | Log file location |
| `WANDB_PROJECT` | `llamafactory` | WandB project name | External monitoring |

**Sources:** [.env.local:31](), [.env.local:44-45]()

---

## Hardware and Device Variables

### Device Selection

The system detects hardware and sets the device string based on available backends and the `LOCAL_RANK` environment variable.

```mermaid
flowchart LR
    GetDevice["get_current_device()"]
    CheckXPU{"is_torch_xpu_available()"}
    CheckNPU{"is_torch_npu_available()"}
    CheckMPS{"is_torch_mps_available()"}
    CheckCUDA{"is_torch_cuda_available()"}
    
    GetDevice --> CheckXPU
    CheckXPU -->|Yes| XPU["xpu:{LOCAL_RANK}"]
    CheckXPU -->|No| CheckNPU
    CheckNPU -->|Yes| NPU["npu:{LOCAL_RANK}"]
    CheckNPU -->|No| CheckMPS
    CheckMPS -->|Yes| MPS["mps:{LOCAL_RANK}"]
    CheckMPS -->|No| CheckCUDA
    CheckCUDA -->|Yes| CUDA["cuda:{LOCAL_RANK}"]
    CheckCUDA -->|No| CPU["cpu"]
```

**Sources:** [src/llamafactory/extras/misc.py:144-157]()

### Network and Compilation Configuration

| Variable | Purpose | Default Behavior |
|----------|---------|------------------|
| `no_proxy` | Exclude localhost from proxy | Set to `localhost,127.0.0.1,0.0.0.0` |
| `NPU_JIT_COMPILE` | Control Ascend JIT compilation | Configurable via `.env.local` |

**Sources:** [src/llamafactory/extras/misc.py:329-338](), [.env.local:21]()

---

## Development and Debugging Variables

### Dependency Validation

The `check_dependencies` function validates the local environment against supported version ranges.

```mermaid
flowchart TD
    CheckDeps["check_dependencies()"]
    Disabled{"DISABLE_VERSION_CHECK<br/>enabled?"}
    
    CheckDeps --> CheckTransformers["check_version()<br/>'transformers>=4.55.0,<=5.6.0'"]
    CheckTransformers --> CheckDatasets["check_version()<br/>'datasets>=2.16.0,<=4.0.0'"]
    CheckDatasets --> CheckAccelerate["check_version()<br/>'accelerate>=1.3.0,<=1.15.0'"]
    CheckAccelerate --> CheckPEFT["check_version()<br/>'peft>=0.18.0,<=0.20.0'"]
    CheckPEFT --> CheckTRL["check_version()<br/>'trl>=0.18.0,<=0.24.0'"]
    
    CheckTransformers --> Disabled
    CheckDatasets --> Disabled
    CheckAccelerate --> Disabled
    CheckPEFT --> Disabled
    CheckTRL --> Disabled
    
    Disabled -->|Yes| Warn["Log Warning Once<br/>'Version checking disabled'"]
    Disabled -->|No| RequireVersion["require_version()<br/>Raise error if mismatch"]
```

**Sources:** [src/llamafactory/extras/misc.py:76-102]()

---

## Complete Environment Variable Reference Table

| Variable | Type | Default | Primary Use Case |
|----------|------|---------|------------------|
| `USE_V1` | Boolean | `0` | Toggle experimental v1 architecture |
| `USE_MCA` | Boolean | `0` | Enable Model Controller Adapter |
| `DISABLE_VERSION_CHECK` | Boolean | `0` | Skip dependency validation |
| `RECORD_VRAM` | Boolean | `0` | Log VRAM usage during training |
| `FORCE_TORCHRUN` | Boolean | `0` | Force distributed launcher |
| `USE_MODELSCOPE_HUB` | Boolean | `0` | ModelScope hub access |
| `USE_OPENMIND_HUB` | Boolean | `0` | OpenMind hub access |
| `USE_RAY` | Boolean | `0` | Ray distributed training |
| `USE_KT` | Boolean | `0` | KTransformers backend |
| `LLAMABOARD_ENABLED` | Boolean | `0` | Enable web UI logging mode |
| `WANDB_DISABLED` | Boolean | - | Disable Weights & Biases |
| `LOCAL_RANK` | Integer | `0` | Device rank (set by launcher) |
| `NPU_JIT_COMPILE` | Boolean | - | Ascend NPU JIT compilation toggle |

**Sources:** [src/llamafactory/extras/misc.py](), [src/llamafactory/__init__.py](), [.env.local:1-46]()

---

## Implementation Details

### is_env_enabled() Function

The core function for checking boolean environment variables:

```python
# From misc.py:231-233
def is_env_enabled(env_var: str, default: str = "0") -> bool:
    return os.getenv(env_var, default).lower() in ["true", "y", "1"]
```

**Sources:** [src/llamafactory/extras/misc.py:231-233]()

### Environment Variables in Distributed Training

Distributed training relies on `torchrun` standard variables like `MASTER_ADDR`, `MASTER_PORT`, `NNODES`, `NODE_RANK`, and `NPROC_PER_NODE`. LlamaFactory checks these to initialize the process group correctly across nodes.

**Sources:** [.env.local:24-28]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/extras/fp8/llama3_fp8_deepspeed_sft.yaml](examples/extras/fp8/llama3_fp8_deepspeed_sft.yaml)
- [examples/extras/fp8/llama3_fp8_fsdp_sft.yaml](examples/extras/fp8/llama3_fp8_fsdp_sft.yaml)
- [src/llamafactory/__init__.py](src/llamafactory/__init__.py)
- [src/llamafactory/extras/misc.py](src/llamafactory/extras/misc.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/longlora.py](src/llamafactory/model/model_utils/longlora.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/packing.py](src/llamafactory/model/model_utils/packing.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/fp8_utils.py](src/llamafactory/train/fp8_utils.py)

</details>



This document covers performance optimization techniques available in LlamaFactory for accelerating training and reducing memory usage. These techniques include kernel optimizations, attention mechanisms, precision control, memory-efficient training strategies, and hardware-specific optimizations.

For hardware-specific configurations (CUDA, NPU, ROCm), see [Hardware Support](src/llamafactory/extras/misc.py). For distributed training strategies (DDP, FSDP, DeepSpeed), see [Distributed Training](src/llamafactory/model/model_utils/quantization.py). For MoE-specific configurations, see [Mixture-of-Experts (MoE) Models](src/llamafactory/model/model_utils/moe.py).

---

## Overview

LlamaFactory provides multiple layers of performance optimization:

| Optimization Layer | Primary Benefit | Configuration |
|-------------------|-----------------|---------------|
| **Kernel Optimizations** | Faster computation, reduced memory | Liger kernel, Unsloth kernels |
| **Attention Mechanisms** | 2-5x speedup on long sequences | FlashAttention-2/3, SDPA |
| **Precision Control** | Reduced memory, faster training | FP16, BF16, FP8 |
| **Memory Techniques** | Lower VRAM usage | Gradient checkpointing, sequence packing |
| **Specialized Strategies** | Context-specific gains | LongLoRA, MoE leaf modules |

Performance optimizations are configured through `ModelArguments` and `TrainingArguments`, with most features auto-detecting hardware capabilities.

**Sources:** [src/llamafactory/model/model_utils/liger_kernel.py:31-111](), [src/llamafactory/model/model_utils/attention.py:31-116](), [src/llamafactory/model/model_utils/unsloth.py:30-109]()

---

## Kernel Optimizations

### Liger Kernel

Liger kernel is a collection of fused kernels that optimize transformer operations by combining multiple operations into single GPU/NPU kernels. This reduces memory bandwidth requirements and accelerates training.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserConfig["User enables Liger in YAML/CLI"]
    end

    subgraph "Code Entity Space"
        ModelArgs["ModelArguments.enable_liger_kernel"]
        ApplyFn["apply_liger_kernel()"]
        ModelDetect["PretrainedConfig.model_type"]
        
        subgraph "Kernel Mappings"
            LlamaK["apply_liger_kernel_to_llama"]
            QwenK["apply_liger_kernel_to_qwen2"]
            GemmaK["apply_liger_kernel_to_gemma"]
            MistralK["apply_liger_kernel_to_mistral"]
        end
    end

    UserConfig --> ModelArgs
    ModelArgs --> ApplyFn
    ApplyFn --> ModelDetect
    ModelDetect -->|"llama"| LlamaK
    ModelDetect -->|"qwen2"| QwenK
    ModelDetect -->|"gemma"| GemmaK
    ModelDetect -->|"mistral"| MistralK
```

**Liger Kernel Application Flow**

#### Enabling Liger Kernel
Set `enable_liger_kernel=True` in model arguments. The `apply_liger_kernel()` function [src/llamafactory/model/model_utils/liger_kernel.py:31-36]() automatically detects the model type and applies appropriate optimizations. Supported models include:

- **Gemma family**: `gemma`, `gemma2`, `gemma3`, `gemma3_text` [src/llamafactory/model/model_utils/liger_kernel.py:41-48]()
- **Llama family**: `llama`, `llava`, `mllama` [src/llamafactory/model/model_utils/liger_kernel.py:55-64]()
- **Qwen family**: `qwen2`, `qwen2_vl`, `qwen3`, `qwen3_moe` [src/llamafactory/model/model_utils/liger_kernel.py:71-80]()
- **Mistral family**: `mistral`, `mixtral` [src/llamafactory/model/model_utils/liger_kernel.py:59-62]()

#### Fused Cross-Entropy Handling
For training stages that require logits, Liger automatically adjusts parameters. If `require_logits` is true, it may disable `fused_linear_cross_entropy` to ensure the required outputs are available [src/llamafactory/model/model_utils/liger_kernel.py:97-101](). On NPU (Ascend), specific hardware checks (e.g., `Ascend910`) determine if `swiglu` or `fused_linear_cross_entropy` kernels are enabled [src/llamafactory/model/model_utils/liger_kernel.py:103-109]().

**Sources:** [src/llamafactory/model/model_utils/liger_kernel.py:31-111](), [src/llamafactory/extras/misc.py:160-173]()

---

## Unsloth Integration

Unsloth provides highly optimized kernels for LoRA and full fine-tuning. LlamaFactory integrates Unsloth via `FastLanguageModel`.

- **Pretrained Loading**: `load_unsloth_pretrained_model` handles loading with Unsloth-specific kwargs including 4-bit quantization and RoPE scaling [src/llamafactory/model/model_utils/unsloth.py:51-65]().
- **PEFT Integration**: `get_unsloth_peft_model` wraps the model with Unsloth's optimized LoRA implementation [src/llamafactory/model/model_utils/unsloth.py:68-79]().
- **Inference Mode**: `load_unsloth_peft_model` can set the model for inference using `FastLanguageModel.for_inference(model)` [src/llamafactory/model/model_utils/unsloth.py:106-107]().

**Sources:** [src/llamafactory/model/model_utils/unsloth.py:30-109](), [src/llamafactory/model/adapter.py:25-25]()

---

## Attention Mechanism Optimizations

### FlashAttention and SDPA

LlamaFactory supports multiple attention implementations with different performance characteristics:

| Implementation | Speed | Memory | Use Case |
|---------------|-------|--------|----------|
| **FlashAttention-2** | Fastest | Lowest | Training long sequences (requires GPU/NPU) |
| **FlashAttention-3** | Ultra-fast | Ultra-low | GPT-OSS models only |
| **SDPA** | Fast | Low | General purpose, PyTorch native |
| **Eager** | Baseline | High | Debugging, compatibility |

The `configure_attn_implementation()` function [src/llamafactory/model/model_utils/attention.py:31-102]() handles:

1. **FlashAttention-3**: Specifically loaded for `gpt_oss` models via `load_and_register_kernel` from `vllm-flash-attn3` [src/llamafactory/model/model_utils/attention.py:34-44]().
2. **Gemma 2 Special Handling**: Forces `flash_attention_2` if available to support soft-capping attention [src/llamafactory/model/model_utils/attention.py:46-54]().
3. **NPU Support**: Enables `flash_attention_2` on NPU hardware [src/llamafactory/model/model_utils/attention.py:78-84]().

**Sources:** [src/llamafactory/model/model_utils/attention.py:31-116]()

---

## Sequence Packing

Sequence packing (or "Neat Packing") concatenates multiple short sequences into a single fixed-length block to eliminate padding waste.

```mermaid
graph LR
    subgraph "Data Pipeline"
        Input["Input Sequences (Variable Length)"]
        Packer["Sequence Packing Logic"]
        Packed["Packed Tensor (Fixed Length)"]
    end

    subgraph "Model Forward"
        Packed --> AttnMask["4D Attention Mask / cu_seqlens"]
        AttnMask --> FlashAttn["flash_attn_varlen_func"]
    end

    subgraph "Code Entities"
        GetSeqLen["get_seqlens_in_batch()"]
        GetUnpad["get_unpad_data()"]
    end

    Packer -.-> GetSeqLen
    AttnMask -.-> GetUnpad
```

**Sequence Packing Mechanism**

#### Implementation Details
- **`get_seqlens_in_batch`**: Extracts individual sequence lengths from a packed attention mask [src/llamafactory/model/model_utils/packing.py:50-73]().
- **`get_unpad_data`**: Prepares indices and cumulative sequence lengths (`cu_seqlens`) required for FlashAttention's variable-length kernels [src/llamafactory/model/model_utils/packing.py:76-102]().

**Sources:** [src/llamafactory/model/model_utils/packing.py:50-102]()

---

## MoE-Specific Optimizations

### DeepSpeed Zero3 Leaf Modules
For Mixture-of-Experts (MoE) models, partitioning experts across GPUs in ZeRO-3 can cause significant communication overhead. `add_z3_leaf_module` identifies MoE blocks and marks them as leaf modules to skip partitioning [src/llamafactory/model/model_utils/moe.py:43-158](). Supported modules include:
- `MixtralSparseMoeBlock` [src/llamafactory/model/model_utils/moe.py:114-117]()
- `DeepseekV3MoE` [src/llamafactory/model/model_utils/moe.py:61-64]()
- `Qwen3MoeSparseMoeBlock` [src/llamafactory/model/model_utils/moe.py:134-137]()

### Auxiliary Loss
`configure_moe` enables `output_router_logits` and sets `router_aux_loss_coef` for expert balancing in models like Dbrx, Mixtral, and Qwen2/3 MoE [src/llamafactory/model/model_utils/moe.py:160-205]().

**Sources:** [src/llamafactory/model/model_utils/moe.py:36-205]()

---

## Quantization and Precision

LlamaFactory supports multiple quantization methods for memory reduction:
- **On-the-fly Quantization**: Uses `bitsandbytes` (BNB) for 4/8-bit training [src/llamafactory/model/model_utils/quantization.py:167-173]().
- **PTQ Loading**: Supports loading pre-quantized models using GPTQ, AWQ, AQLM, or FP8/MXFP4 [src/llamafactory/model/model_utils/quantization.py:90-130]().
- **AutoGPTQ Export**: Allows quantizing a model to 2/3/4/8 bits using a calibration dataset during export [src/llamafactory/model/model_utils/quantization.py:132-165]().

**Sources:** [src/llamafactory/model/model_utils/quantization.py:82-173](), [src/llamafactory/extras/misc.py:127-135]()

---

# Page: Mixture-of-Experts (MoE) Models

# Mixture-of-Experts (MoE) Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-cuda/Dockerfile.megatron](docker/docker-cuda/Dockerfile.megatron)
- [examples/megatron/qwen2_vl_full.yaml](examples/megatron/qwen2_vl_full.yaml)
- [examples/megatron/qwen3_moe_full.yaml](examples/megatron/qwen3_moe_full.yaml)
- [scripts/megatron_merge.py](scripts/megatron_merge.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/train/mca/trainer.py](src/llamafactory/train/mca/trainer.py)
- [src/llamafactory/train/mca/workflow.py](src/llamafactory/train/mca/workflow.py)

</details>



## Purpose and Scope

This document covers LlamaFactory's specialized support for Mixture-of-Experts (MoE) architectures. MoE models use multiple expert sub-networks with a routing mechanism, requiring special handling during training for proper distributed training integration and auxiliary loss computation.

For general model loading and configuration, see [Model Loading and Configuration](#5). For distributed training strategies, see [Distributed Training](#6.4). For performance optimization techniques applicable to MoE models, see [Performance Optimization](#9.3).

---

## Overview of MoE Support

LlamaFactory provides comprehensive support for MoE models through three main mechanisms:

| Feature | Purpose | Key Function |
|---------|---------|--------------|
| **Auxiliary Loss Configuration** | Enable and configure router load balancing loss | `configure_moe()` |
| **DeepSpeed Zero3 Integration** | Register MoE blocks as leaf modules to prevent partitioning | `add_z3_leaf_module()` |
| **Model-Specific Patches** | Fix compatibility issues in certain MoE implementations | `patch_qwen3_omni_moe_thinker_text_sparse_moe_block()` |

**Sources:** [src/llamafactory/model/model_utils/moe.py:36-253]()

---

## Supported MoE Architectures

LlamaFactory supports 20+ MoE model families. The following table lists all supported architectures and their specific leaf module handling:

| Model Type | Router Logits | DeepSpeed Zero3 Leaf Module | Notes |
|------------|---------------|-------------------|-------|
| `dbrx` | ✓ | `DbrxFFN` | [src/llamafactory/model/model_utils/moe.py:52-55]() |
| `deepseek_v2` | ✗ | `DeepseekV2MoE` | String registration [src/llamafactory/model/model_utils/moe.py:57-59]() |
| `deepseek_v3` | ✗ | `DeepseekV3MoE` | String registration [src/llamafactory/model/model_utils/moe.py:61-64]() |
| `ernie4_5_moe` | ✓ | `Ernie4_5_MoeSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:69-72]() |
| `granitemoe` | ✓ | `GraniteMoeMoE` | [src/llamafactory/model/model_utils/moe.py:74-77]() |
| `glm4_moe` | ✗ | `Glm4MoeMoE` | [src/llamafactory/model/model_utils/moe.py:79-82]() |
| `glm4v_moe` | ✗ | `Glm4vMoeTextMoE` | Multimodal [src/llamafactory/model/model_utils/moe.py:89-92]() |
| `gpt_oss` | ✗ | `GptOssMLP` | [src/llamafactory/model/model_utils/moe.py:94-97]() |
| `jamba` | ✓ | `JambaSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:99-102]() |
| `jetmoe` | ✗ | `JetMoeMoA`, `JetMoeMoE` | MoA + MoE [src/llamafactory/model/model_utils/moe.py:104-107]() |
| `kimi_vl` | ✗ | `DeepseekV3MoE` | Multimodal [src/llamafactory/model/model_utils/moe.py:61-64]() |
| `llama4` | ✓ | `Llama4TextMoe` | [src/llamafactory/model/model_utils/moe.py:109-112]() |
| `mixtral` | ✓ | `MixtralSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:114-117]() |
| `olmoe` | ✓ | `OlmoeSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:119-122]() |
| `phimoe` | ✓ | `PhimoeSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:124-127]() |
| `qwen2_moe` | ✓ | `Qwen2MoeSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:129-132]() |
| `qwen3_moe` | ✓ | `Qwen3MoeSparseMoeBlock` | Also in InternVL 3.5 [src/llamafactory/model/model_utils/moe.py:134-137]() |
| `qwen3_vl_moe` | ✗ | `Qwen3VLMoeTextSparseMoeBlock` | Multimodal [src/llamafactory/model/model_utils/moe.py:139-142]() |
| `qwen3_omni_moe` | ✗ | `Qwen3OmniMoeThinkerTextSparseMoeBlock` | Patched [src/llamafactory/model/model_utils/moe.py:144-147]() |
| `qwen3_5_moe` | ✗ | `Qwen3_5MoeSparseMoeBlock` | [src/llamafactory/model/model_utils/moe.py:154-157]() |

**Sources:** [src/llamafactory/model/model_utils/moe.py:36-158]()

---

## MoE Configuration System

### Configuration Parameter

MoE models use an auxiliary loss to balance expert utilization. This is configured via the `moe_aux_loss_coef` parameter in `ModelArguments`.

**Sources:** [src/llamafactory/model/model_utils/moe.py:160-162]()

### Configuration Flow

The configuration flow bridges user arguments to the internal Transformers model configuration.

"Configuration Flow: Arguments to Model Config"
```mermaid
flowchart TD
    Args["ModelArguments<br/>moe_aux_loss_coef"] --> PatchConfig["patch_config()<br/>patcher.py"]
    PatchConfig --> ConfigureMoe["configure_moe()<br/>moe.py"]
    
    ConfigureMoe --> CheckTrainable{is_trainable &<br/>aux_loss_coef?}
    CheckTrainable -->|No| Skip["Skip MoE config"]
    CheckTrainable -->|Yes| CheckType{Model Type?}
    
    CheckType -->|"Standard MoE<br/>(mixtral, qwen2_moe, etc)"| SetRouterLogits["config.output_router_logits = True"]
    CheckType -->|"deepseek"| SetAlpha["config.aux_loss_alpha = coef"]
    CheckType -->|"jetmoe"| SetCoef["config.aux_loss_coef = coef"]
    
    SetRouterLogits --> SetCoefStandard["config.router_aux_loss_coef = coef"]
    SetCoefStandard --> Complete["MoE Configured"]
    SetAlpha --> Complete
    SetCoef --> Complete
```

**Sources:** [src/llamafactory/model/model_utils/moe.py:160-205]()

### Model-Specific Configuration Logic

The `configure_moe()` function handles diverse configuration patterns used across different model families:

1.  **Standard Pattern:** Sets `output_router_logits = True` and `router_aux_loss_coef`. This applies to models like `mixtral`, `qwen2_moe`, `dbrx`, and `jamba`. [src/llamafactory/model/model_utils/moe.py:167-181]()
2.  **DeepSeek Pattern:** Uses `aux_loss_alpha` for the coefficient. [src/llamafactory/model/model_utils/moe.py:203-204]()
3.  **JetMoE Pattern:** Uses `aux_loss_coef`. [src/llamafactory/model/model_utils/moe.py:205-206]()
4.  **Multimodal Handling:** For models with a `text_config` (like InternVL 3.5), the configuration is applied to the nested text backbone configuration. [src/llamafactory/model/model_utils/moe.py:182-187]()

---

## DeepSpeed Zero3 Integration

### Leaf Module Registration

DeepSpeed Zero3 partitions model parameters. For MoE architectures, partitioning the router or individual experts can break the specialized routing logic. LlamaFactory uses `add_z3_leaf_module` to register MoE blocks as "leaf modules," instructing DeepSpeed to keep these modules intact on each device.

"Code Entity Mapping: MoE Blocks to Leaf Modules"
```mermaid
graph TB
    subgraph "llamafactory.model.model_utils.moe"
        Entry["add_z3_leaf_module(model)"]
        Helper["_set_z3_leaf_modules(model, leaf_modules)"]
    end

    subgraph "Transformers / Custom Blocks"
        Mixtral["MixtralSparseMoeBlock"]
        DeepSeek["DeepseekV3MoE"]
        Qwen["Qwen2MoeSparseMoeBlock"]
        Jamba["JambaSparseMoeBlock"]
    end

    Entry -->|model_type == 'mixtral'| Mixtral
    Entry -->|model_type == 'deepseek_v3'| DeepSeek
    Entry -->|model_type == 'qwen2_moe'| Qwen
    Entry -->|model_type == 'jamba'| Jamba
    
    Mixtral -.-> Helper
    DeepSeek -.-> Helper
    Qwen -.-> Helper
    Jamba -.-> Helper
```

**Sources:** [src/llamafactory/model/model_utils/moe.py:36-158]()

---

## Special Handling: Qwen3 Omni MoE Patching

LlamaFactory provides a custom implementation of `Qwen3OmniMoeThinkerTextSparseMoeBlock` for Transformers versions between `4.57.0` and `4.58.0`. This patch addresses routing weight calculation issues that occur during distributed training.

### Patched Implementation Logic

The patched version ensures that:
1.  **Softmax Logits:** Routing weights are calculated using softmax across all experts. [src/llamafactory/model/model_utils/moe.py:228-228]()
2.  **Top-K Masking:** Only the top-k experts are retained, while others are zeroed out, but the gradient graph remains intact for the router. [src/llamafactory/model/model_utils/moe.py:231-233]()
3.  **Expert Summation:** Hidden states are computed by summing the weighted contributions of the selected experts. [src/llamafactory/model/model_utils/moe.py:236-239]()

**Sources:** [src/llamafactory/model/model_utils/moe.py:192-253]()

---

## Performance Optimizations for MoE

### Liger Kernel Integration

LlamaFactory supports applying Liger Kernels to specific MoE architectures to reduce memory usage and increase throughput.

| Model Type | Liger Kernel Function |
|------------|-----------------------|
| `mixtral` | `apply_liger_kernel_to_mixtral` |
| `qwen3_moe` | `apply_liger_kernel_to_qwen3_moe` |
| `qwen3_5_moe` | `apply_liger_kernel_to_qwen3_5_moe` |

**Sources:** [src/llamafactory/model/model_utils/liger_kernel.py:61-62](), [src/llamafactory/model/model_utils/liger_kernel.py:79-80](), [src/llamafactory/model/model_utils/liger_kernel.py:85-86]()

### LoRA for MoE

When applying LoRA to MoE models, `find_all_linear_modules` is used to identify target modules. In MoE models, this typically includes the expert-specific linear layers within the MoE blocks.

**Sources:** [src/llamafactory/model/model_utils/misc.py:28-52]()

---

## Best Practices for MoE Training

1.  **Auxiliary Loss:** Always provide a `moe_aux_loss_coef` (e.g., `0.01`) when fine-tuning MoE models to prevent expert collapse. [src/llamafactory/model/model_utils/moe.py:160-162]()
2.  **Precision:** Use `bf16` or `fp32` for trainable parameters in MoE models to maintain routing stability. [src/llamafactory/model/adapter.py:51-53]()
3.  **Attention:** For large MoE models like Mixtral, ensure FlashAttention-2 is enabled via `flash_attn: fa2` in `ModelArguments` to handle long sequences efficiently. [src/llamafactory/model/model_utils/attention.py:77-84]()
4.  **DeepSpeed:** Use ZeRO-3 for large-scale MoE models (e.g., DeepSeek-V3, Mixtral-8x22B) to leverage leaf module registration and parameter partitioning. [src/llamafactory/model/model_utils/moe.py:43-46]()

**Sources:** [src/llamafactory/model/model_utils/moe.py:1-253](), [src/llamafactory/model/model_utils/attention.py:1-116](), [src/llamafactory/model/adapter.py:39-141]()

---

# Page: V1 Architecture (Experimental)

# V1 Architecture (Experimental)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/accelerate/fsdp2_config_qwen35.yaml](examples/accelerate/fsdp2_config_qwen35.yaml)
- [examples/ascend/qwen3_5_full_sft_fsdp2.yaml](examples/ascend/qwen3_5_full_sft_fsdp2.yaml)
- [examples/v1/train_batching_strategy/train_full_fsdp2_dynamic_padding_free.yaml](examples/v1/train_batching_strategy/train_full_fsdp2_dynamic_padding_free.yaml)
- [examples/v1/train_batching_strategy/train_full_fsdp2_padding_free.yaml](examples/v1/train_batching_strategy/train_full_fsdp2_padding_free.yaml)
- [examples/v1/train_freeze/train_freeze_sft.yaml](examples/v1/train_freeze/train_freeze_sft.yaml)
- [examples/v1/train_full/train_full_deepspeed.yaml](examples/v1/train_full/train_full_deepspeed.yaml)
- [examples/v1/train_full/train_full_fsdp2.yaml](examples/v1/train_full/train_full_fsdp2.yaml)
- [examples/v1/train_full/train_full_liger_kernel.yaml](examples/v1/train_full/train_full_liger_kernel.yaml)
- [examples/v1/train_full/train_full_ulysses_cp.yaml](examples/v1/train_full/train_full_ulysses_cp.yaml)
- [examples/v1/train_lora/export_lora.yaml](examples/v1/train_lora/export_lora.yaml)
- [examples/v1/train_lora/train_lora_dpo.yaml](examples/v1/train_lora/train_lora_dpo.yaml)
- [examples/v1/train_lora/train_lora_sft.yaml](examples/v1/train_lora/train_lora_sft.yaml)
- [examples/v1/train_qlora/quantization.yaml](examples/v1/train_qlora/quantization.yaml)
- [scripts/dcp2hf.py](scripts/dcp2hf.py)
- [scripts/hf2dcp.py](scripts/hf2dcp.py)
- [src/llamafactory/v1/accelerator/helper.py](src/llamafactory/v1/accelerator/helper.py)
- [src/llamafactory/v1/accelerator/interface.py](src/llamafactory/v1/accelerator/interface.py)
- [src/llamafactory/v1/config/arg_parser.py](src/llamafactory/v1/config/arg_parser.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/data_engine.py](src/llamafactory/v1/core/data_engine.py)
- [src/llamafactory/v1/core/model_engine.py](src/llamafactory/v1/core/model_engine.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/core/utils/checkpoint.py](src/llamafactory/v1/core/utils/checkpoint.py)
- [src/llamafactory/v1/launcher.py](src/llamafactory/v1/launcher.py)
- [src/llamafactory/v1/plugins/data_plugins/loader.py](src/llamafactory/v1/plugins/data_plugins/loader.py)
- [src/llamafactory/v1/plugins/model_plugins/deepspeed_utils.py](src/llamafactory/v1/plugins/model_plugins/deepspeed_utils.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/base.py](src/llamafactory/v1/plugins/model_plugins/kernels/base.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/interface.py](src/llamafactory/v1/plugins/model_plugins/kernels/interface.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py](src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_fused_moe.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_fused_moe.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_swiglu.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_swiglu.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rope/npu_rope.py](src/llamafactory/v1/plugins/model_plugins/kernels/ops/rope/npu_rope.py)
- [src/llamafactory/v1/plugins/model_plugins/kernels/registry.py](src/llamafactory/v1/plugins/model_plugins/kernels/registry.py)
- [src/llamafactory/v1/plugins/model_plugins/parallelization/seq_comm.py](src/llamafactory/v1/plugins/model_plugins/parallelization/seq_comm.py)
- [src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py](src/llamafactory/v1/plugins/model_plugins/parallelization/sequence_parallel.py)
- [src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py](src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py)
- [src/llamafactory/v1/plugins/model_plugins/peft.py](src/llamafactory/v1/plugins/model_plugins/peft.py)
- [src/llamafactory/v1/plugins/trainer_plugins/batching.py](src/llamafactory/v1/plugins/trainer_plugins/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py)
- [src/llamafactory/v1/trainers/dpo_trainer.py](src/llamafactory/v1/trainers/dpo_trainer.py)
- [src/llamafactory/v1/trainers/rm_trainer.py](src/llamafactory/v1/trainers/rm_trainer.py)
- [src/llamafactory/v1/trainers/sft_trainer.py](src/llamafactory/v1/trainers/sft_trainer.py)
- [src/llamafactory/v1/utils/callbacks/__init__.py](src/llamafactory/v1/utils/callbacks/__init__.py)
- [src/llamafactory/v1/utils/callbacks/logging_callback.py](src/llamafactory/v1/utils/callbacks/logging_callback.py)
- [src/llamafactory/v1/utils/callbacks/trainer_callback.py](src/llamafactory/v1/utils/callbacks/trainer_callback.py)
- [src/llamafactory/v1/utils/helper.py](src/llamafactory/v1/utils/helper.py)
- [tests_v1/accelerator/test_interface.py](tests_v1/accelerator/test_interface.py)
- [tests_v1/config/test_args_parser.py](tests_v1/config/test_args_parser.py)
- [tests_v1/core/test_data_engine.py](tests_v1/core/test_data_engine.py)
- [tests_v1/core/test_model_loader.py](tests_v1/core/test_model_loader.py)
- [tests_v1/core/utils/test_batching.py](tests_v1/core/utils/test_batching.py)
- [tests_v1/plugins/model_plugins/test_init_plugin.py](tests_v1/plugins/model_plugins/test_init_plugin.py)
- [tests_v1/plugins/model_plugins/test_peft.py](tests_v1/plugins/model_plugins/test_peft.py)
- [tests_v1/plugins/model_plugins/test_ulysses_cp.py](tests_v1/plugins/model_plugins/test_ulysses_cp.py)
- [tests_v1/trainers/test_dpo_loss_precision.py](tests_v1/trainers/test_dpo_loss_precision.py)
- [tests_v1/trainers/test_fsdp2_dpo_trainer.py](tests_v1/trainers/test_fsdp2_dpo_trainer.py)

</details>



The V1 architecture is an experimental, high-performance training and inference framework within LlamaFactory, enabled by setting the environment variable `USE_V1=1`. It transitions from the Hugging Face `Trainer`-centric approach to a modular **Plugin System**, offering fine-grained control over distributed backends (FSDP2, DeepSpeed), data orchestration, sequence parallelism, and hardware-specific kernel optimizations.

## Core System Architecture

The V1 architecture is built around three primary "Engines" that manage the lifecycle of models, data, and distributed state, coordinated by the `BaseTrainer`.

### Engine Interactions

The following diagram illustrates how the `ModelEngine`, `DataEngine`, and `BaseTrainer` coordinate to execute a training job.

**V1 Engine Coordination**
```mermaid
graph TD
    subgraph "Initialization_Space"
        MA["ModelArguments"] --> ME["ModelEngine"]
        DA["DataArguments"] --> DE["DataEngine"]
        TA["TrainingArguments"] --> BT["BaseTrainer"]
    end

    subgraph "Code_Entity_Space"
        ME -- "provides_HFModel" --> BT["BaseTrainer"]
        DE -- "provides_TorchDataset" --> BT
        
        BT -- "creates" --> BG["BatchGenerator"]
        BG -- "uses" --> DI["DistributedInterface"]
        
        BT -- "prepares" --> DP["DistributedPlugin_Hub"]
        DP -- "initializes" --> FSDP["FSDP2Engine"]
        DP -- "initializes" --> DS["DeepSpeedEngine"]
    end

    subgraph "Execution_Flow"
        BT -- "calls" --> SFT["run_sft"]
        SFT -- "iterates" --> BG
        BG -- "yields" --> Batch["BatchInput"]
    end
```
**Sources:** [src/llamafactory/v1/core/base_trainer.py:56-114](), [src/llamafactory/v1/core/model_engine.py:47-90](), [src/llamafactory/v1/core/data_engine.py:31-50](), [src/llamafactory/v1/launcher.py:144-155]()

### ModelEngine
The `ModelEngine` encapsulates the complexity of loading models across different hardware and precision states. It handles:
*   **Initialization Contexts**: Supports loading on `meta` devices via `init_empty_weights` or specific accelerators [src/llamafactory/v1/core/model_engine.py:115-163]().
*   **Plugin Integration**: Automatically applies `QuantizationPlugin`, `PeftPlugin`, and `KernelPlugin` based on the provided `ModelArguments` [src/llamafactory/v1/core/model_engine.py:124-188]().
*   **DeepSpeed ZeRO-3**: Manages the specialized model loading context required for ZeRO-3 parameter sharding via `setup_deepspeed_zero3_model_loading` [src/llamafactory/v1/core/model_engine.py:74-87]().

### DataEngine
The `DataEngine` acts as a unified interface for dataset access. It utilizes `DataConverterPlugin` to normalize various formats (Alpaca, ShareGPT) into a standard internal `Sample` format.

**Sources:** [src/llamafactory/v1/core/model_engine.py:15-30](), [src/llamafactory/v1/core/data_engine.py:22-30](), [src/llamafactory/v1/plugins/data_plugins/loader.py:1-20]()

---

## Distributed Infrastructure

V1 introduces a unified `DistributedInterface` and a robust plugin system for advanced sharding and parallelism strategies.

### DistributedInterface
This singleton class manages the `DeviceMesh` for both Model Parallelism (MP) and Data Parallelism (DP). It supports:
*   **Dimension Mapping**: Defines `Dim.DP`, `Dim.CP` (Context Parallel), `Dim.MP_REPLICATE`, and `Dim.MP_SHARD` [src/llamafactory/v1/accelerator/interface.py:45-52]().
*   **Strategy Calculation**: Automatically calculates mesh shapes based on world size and user-defined parallel sizes in `DistributedStrategy` [src/llamafactory/v1/accelerator/interface.py:55-107]().
*   **Process Group Management**: Initializes the process group with configurable timeouts [src/llamafactory/v1/accelerator/interface.py:158-165]().

### FSDP2 Backend
The `FSDP2Engine` implements PyTorch's latest Fully Sharded Data Parallel (FSDP2) logic.
*   **Sharding Policy**: Uses `get_transformer_layer_cls` to identify block boundaries (e.g., `LlamaDecoderLayer`) for sharding [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:76-89]().
*   **Checkpointing**: Implements Distributed Checkpoint (DCP) via `torch.distributed.checkpoint` for efficient, sharded saving and loading [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:106-118]().
*   **Mixed Precision**: Configures `MixedPrecisionPolicy` supporting `bf16` and `fp32` [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:176-184]().

### Sequence Parallelism (Context Parallel)
V1 supports `SequenceParallelModelPlugin` to handle long-context training by sharding sequences across the `CP` dimension.
*   **Implementation**: Currently supports `ulysses` mode, which utilizes `SeqAllToAll4D` communication to shard attention heads [src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py:55-120]().
*   **Constraint**: Optimized specifically for `flash_attention_2`. It synchronizes `attention_mask` across ranks to handle padding correctly in a distributed context [src/llamafactory/v1/plugins/model_plugins/parallelization/ulysses.py:138-156]().

**Sources:** [src/llamafactory/v1/accelerator/interface.py:109-165](), [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py:151-175](), [src/llamafactory/v1/core/base_trainer.py:142-155]()

---

## Data Pipeline and Batching

The V1 pipeline uses a stateful approach to ensure reproducibility and resume-capability.

### BatchGenerator
The `BatchGenerator` wraps a `StatefulDataLoader` to provide consistent batching across restarts [src/llamafactory/v1/core/utils/batching.py:65-126]().
*   **StatefulBuffer**: Samples are loaded into a `StatefulBuffer` before being collated into micro-batches [src/llamafactory/v1/core/utils/batching.py:117-118]().
*   **Batching Strategies**: Supports `NORMAL`, `PADDING_FREE`, and `DYNAMIC_BATCHING` [src/llamafactory/v1/core/utils/batching.py:86-111]().
*   **Rendering**: The `Renderer` class converts raw `Sample` objects into tokenized `ModelInput` using the model's specific template [src/llamafactory/v1/core/utils/rendering.py:50-67]().

**Sources:** [src/llamafactory/v1/core/utils/batching.py:181-195](), [src/llamafactory/v1/config/training_args.py:149-154]()

---

## Kernel and Performance Plugins

V1 allows for hardware-specific optimizations through the `Registry` and `KernelPlugin` system.

### Custom Kernels
The `KernelPlugin` can dynamically replace standard layer implementations with optimized versions (e.g., for NPU).
*   **Registry**: Kernels are managed in a central `Registry` that filters implementations based on the current accelerator type [src/llamafactory/v1/plugins/model_plugins/kernels/registry.py:30-71]().
*   **Operations**: Includes specialized kernels such as `npu_rms_norm`, `npu_rope`, and `npu_fused_moe` [src/llamafactory/v1/plugins/model_plugins/kernels/ops/rms_norm/npu_rms_norm.py:1-20](), [src/llamafactory/v1/plugins/model_plugins/kernels/ops/mlp/npu_fused_moe.py:1-20]().
*   **Liger Kernels**: Integrates Liger kernel operations for memory-efficient training [src/llamafactory/v1/plugins/model_plugins/kernels/liger_kernel_ops.py:1-20]().

**V1 Plugin Architecture**
```mermaid
graph LR
    subgraph "Plugin_Registry"
        KReg["KernelPlugin"]
        DReg["DistributedPlugin"]
        PReg["PeftPlugin"]
    end

    subgraph "Concrete_Implementations"
        KReg --> Liger["Liger_Kernels"]
        KReg --> NPU["NPU_Custom_Ops"]
        
        DReg --> F2["FSDP2Engine"]
        DReg --> DS3["DeepSpeedEngine"]
        
        PReg --> LoRA["LoraPlugin"]
        PReg --> Freeze["FreezePlugin"]
    end

    ModelEngine -- "calls" --> KReg
    ModelEngine -- "calls" --> PReg
    BaseTrainer -- "calls" --> DReg
```
**Sources:** [src/llamafactory/v1/core/model_engine.py:124-188](), [src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py:29-33](), [src/llamafactory/v1/plugins/model_plugins/kernels/registry.py:30-36](), [src/llamafactory/v1/plugins/model_plugins/peft.py:75-78]()

---

## V1 Samplers

V1 includes a native sampling interface for interactive testing and evaluation, accessible via `llamafactory-cli chat`.

### BaseSampler and CLISampler
*   **BaseSampler**: Provides the abstract interface for generating text from a loaded `ModelEngine`.
*   **CLISampler**: A concrete implementation for command-line interaction. It uses the `run_chat` entrypoint which initializes the model and renderer for real-time inference [src/llamafactory/v1/launcher.py:123-126]().
*   **Argument Parsing**: Uses `SampleArguments` to configure generation parameters like `temperature`, `top_p`, and `max_new_tokens` [src/llamafactory/v1/config/arg_parser.py:34-65]().

**Sources:** [src/llamafactory/v1/launcher.py:123-126](), [src/llamafactory/v1/config/arg_parser.py:27-65]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)

</details>



## Purpose and Scope

This section provides quick-lookup reference material for LlamaFactory's supported models, dataset formats, and configuration parameters. Use this documentation to:

- Find which models are supported and their corresponding templates.
- Understand dataset format specifications and the `dataset_info.json` schema.
- Look up all available configuration parameters with their types, defaults, and valid values.

For detailed information about specific subsystems:
- For model loading and configuration details, see [Model Loading and Configuration](#5).
- For data pipeline implementation, see [Data Pipeline](#4).
- For training configuration in practice, see [Training System](#6).

The reference material is organized into three main sections:
- [Supported Models](#10.1): Complete registry of 100+ supported models with templates and capabilities.
- [Dataset Format Reference](#10.2): Specification of dataset formats and `dataset_info.json` structure.
- [Configuration Parameter Reference](#10.3): Exhaustive parameter listing for all argument types.

---

## Model Registry System

LlamaFactory maintains a centralized registry system for supported models, templates, and multimodal capabilities. The system uses dictionaries and enums defined in `constants.py` to map model names to download sources, templates, and special handling requirements.

### Model Registration Architecture

```mermaid
graph TB
    subgraph "Model Registration (constants.py)"
        RegFunc["register_model_group()"]
        Models["models: dict"]
        Template["template: str"]
        MM["multimodal: bool"]
    end
    
    subgraph "Global Registries"
        SUPPORTED["SUPPORTED_MODELS<br/>OrderedDict"]
        DEFAULT["DEFAULT_TEMPLATE<br/>defaultdict"]
        MULTIMODAL["MULTIMODAL_SUPPORTED_MODELS<br/>set"]
    end
    
    subgraph "Download Sources"
        HF["DownloadSource.DEFAULT<br/>(hf)"]
        MS["DownloadSource.MODELSCOPE<br/>(ms)"]
        OM["DownloadSource.OPENMIND<br/>(om)"]
    end
    
    RegFunc --> Models
    RegFunc --> Template
    RegFunc --> MM
    
    Models --> SUPPORTED
    Template --> DEFAULT
    MM --> MULTIMODAL
    
    SUPPORTED --> HF
    SUPPORTED --> MS
    SUPPORTED --> OM
    
    DEFAULT -.-> TemplateSystem["Template System<br/>(template.py)"]
    MULTIMODAL -.-> MMPlugin["MM Plugin System<br/>(mm_plugin.py)"]
    
    style RegFunc fill:#f9f9f9
    style SUPPORTED fill:#f9f9f9
    style DEFAULT fill:#f9f9f9
    style MULTIMODAL fill:#f9f9f9
```

**Sources:** [src/llamafactory/extras/constants.py:172-186]()

The `register_model_group()` function is the entry point for registering new models. It populates three global registries:

| Registry | Type | Purpose |
|----------|------|---------|
| `SUPPORTED_MODELS` | `OrderedDict[str, dict[DownloadSource, str]]` | Maps model names to download paths for each source [src/llamafactory/extras/constants.py:102-178](). |
| `DEFAULT_TEMPLATE` | `defaultdict[str, str]` | Maps model names to their default chat templates [src/llamafactory/extras/constants.py:39-182](). |
| `MULTIMODAL_SUPPORTED_MODELS` | `set[str]` | Tracks which models support multimodal inputs [src/llamafactory/extras/constants.py:94-185](). |

### Model Name Conventions

Models in the registry follow naming patterns that indicate their type:

- **Base models**: e.g., `BLOOM-560M`, `ChatGLM3-6B-Base` [src/llamafactory/extras/constants.py:203-252]().
- **Chat/Instruct models**: Suffix with `-Chat`, `-Instruct`, `-Distill`, or `-Thinking` (automatically assigned templates if registered with a template) [src/llamafactory/extras/constants.py:179-182]().
- **Multimodal models**: Include vision/audio capabilities (e.g., `Qwen2-VL`, `PaliGemma2`) [src/llamafactory/extras/constants.py:58-92]().

**Sources:** [src/llamafactory/extras/constants.py:172-274]()

---

## Template and Plugin System

Templates define how conversations are formatted for different models, while plugins handle multimodal inputs.

### Template and MMPlugin Integration

```mermaid
graph TD
    subgraph "Data Preparation (template.py)"
        TClass["Template Class"]
        Encode["_encode()"]
        ConvIds["_convert_elements_to_ids()"]
    end

    subgraph "Multimodal Bridge (mm_plugin.py)"
        Plugin["BasePlugin / MMPlugin"]
        MMProc["process_messages()"]
    end

    subgraph "Registry (constants.py)"
        DefTemp["DEFAULT_TEMPLATE"]
        MMModels["MULTIMODAL_SUPPORTED_MODELS"]
    end

    DefTemp --> TClass
    MMModels --> Plugin
    Plugin --> TClass
    TClass --> Encode
    Encode --> MMProc
    MMProc --> ConvIds
```

**Sources:** [src/llamafactory/data/template.py:41-58](), [src/llamafactory/extras/constants.py:172-186]()

### Template Configuration

The `Template` dataclass stores formatting logic for different roles and special tokens:

| Field | Purpose |
|-------|---------|
| `format_user` | Formatter for user messages [src/llamafactory/data/template.py:42](). |
| `format_assistant` | Formatter for assistant responses [src/llamafactory/data/template.py:43](). |
| `thought_words` | Markers for reasoning/thinking content [src/llamafactory/data/template.py:51](). |
| `mm_plugin` | Plugin for handling multimodal data [src/llamafactory/data/template.py:58](). |

**Sources:** [src/llamafactory/data/template.py:41-58]()

---

## Dataset Format Reference

LlamaFactory supports two primary conversation formats, configured via `dataset_info.json`.

### Dataset Registration Schema

The `dataset_info.json` file uses a specific schema to map local or remote data to the internal pipeline.

| Key | Description | Default |
|-----|-------------|---------|
| `file_name` | Local file path [data/README.md:13](). | Required if no URL |
| `formatting` | `alpaca` or `sharegpt` [data/README.md:14](). | `alpaca` |
| `columns` | Mapping for `prompt`, `response`, `images`, etc. [data/README.md:20-34](). | - |
| `ranking` | Boolean for preference datasets (DPO/RM) [data/README.md:15](). | `False` |

**Sources:** [data/README.md:8-44](), [data/README_zh.md:8-44]()

### Supported File Types

The system automatically detects types based on extensions:
- `json`, `jsonl` -> `json`
- `csv` -> `csv`
- `parquet` -> `parquet`
- `arrow` -> `arrow`
- `txt` -> `text`

**Sources:** [src/llamafactory/extras/constants.py:41-48]()

---

## Configuration Parameter Reference

Configuration is managed through typed argument classes.

### Argument Class Architecture

```mermaid
graph TB
    subgraph "Configuration Entities (hparams/)"
        MA["ModelArguments<br/>(model_args.py)"]
        DA["DataArguments<br/>(data_args.py)"]
        FA["FinetuningArguments<br/>(finetuning_args.py)"]
        GA["GeneratingArguments<br/>(generating_args.py)"]
    end

    subgraph "Logic Controllers"
        Parser["HfArgumentParser"]
        Consts["constants.py"]
    end

    Parser --> MA
    Parser --> DA
    Parser --> FA
    Parser --> GA
    
    Consts --> AF["AttentionFunction"]
    Consts --> QM["QuantizationMethod"]
    Consts --> TS["TRAINING_STAGES"]
```

**Sources:** [src/llamafactory/extras/constants.py:108-164](), [src/llamafactory/data/template.py:31-34]()

### Key Constants and Enums

- **Training Stages**: `pt`, `sft`, `rm`, `ppo`, `dpo`, `kto` [src/llamafactory/extras/constants.py:108-115]().
- **Quantization**: `bnb`, `gptq`, `awq`, `aqlm`, `quanto`, `eetq`, `hqq`, `mxfp4`, `fp8` [src/llamafactory/extras/constants.py:151-164]().
- **Attention**: `auto`, `disabled`, `sdpa`, `fa2`, `fa3` [src/llamafactory/extras/constants.py:130-136]().

---

## Navigation

For detailed reference material:
- **[Supported Models](#10.1)**: Comprehensive list of 100+ supported models with their capabilities and templates.
- **[Dataset Format Reference](#10.2)**: Complete specification of `dataset_info.json` format and column mappings.
- **[Configuration Parameter Reference](#10.3)**: Exhaustive listing of all configuration parameters for both v0 and v1 systems.

**Sources:** [README.md:68-82](), [data/README.md:1-5]()

---

# Page: Supported Models

# Supported Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)

</details>



This page provides a comprehensive reference for all models supported by LlamaFactory. It documents the model registry system, model capabilities, default templates, and how models are organized and configured within the codebase.

For information about chat templates and formatting, see [4.2 Dataset Formats and Templates](). For model loading and configuration details, see [5.1 Model Loading Pipeline]().

---

## Model Registry System

LlamaFactory maintains a centralized model registry that maps model names to download sources and assigns default templates for instruction-tuned models. The registry is implemented through a registration system that organizes models by family.

### Core Registry Components

The model registry consists of three primary data structures defined in `src/llamafactory/extras/constants.py`:

```mermaid
graph LR
    subgraph "Registry_Data_Structures"
        SM["SUPPORTED_MODELS (OrderedDict)"]
        DT["DEFAULT_TEMPLATE (defaultdict)"]
        MM["MULTIMODAL_SUPPORTED_MODELS (set)"]
    end
    
    subgraph "Registration_Logic"
        RMG["register_model_group()"]
    end
    
    subgraph "Download_Sources"
        HF["DownloadSource.DEFAULT ('hf')"]
        MS["DownloadSource.MODELSCOPE ('ms')"]
        OM["DownloadSource.OPENMIND ('om')"]
    end
    
    RMG --> SM
    RMG --> DT
    RMG --> MM
    
    SM --> HF
    SM --> MS
    SM --> OM
    
    DT -.->|"assigns template to"| Models["Chat/Instruct/Thinking Models"]
    MM -.->|"flags multimodal"| Models
```

**Diagram: Model Registry Architecture**

The `register_model_group()` function is the entry point for adding models to the registry [src/llamafactory/extras/constants.py:172-186]():

- **`SUPPORTED_MODELS`**: Maps model names to download paths for each hub (Hugging Face, ModelScope, OpenMind) [src/llamafactory/extras/constants.py:102]().
- **`DEFAULT_TEMPLATE`**: Automatically assigns templates to models with names ending in `-Chat`, `-Distill`, `-Instruct`, `-Thinking`, or multimodal models [src/llamafactory/extras/constants.py:179-183]().
- **`MULTIMODAL_SUPPORTED_MODELS`**: Tracks which models support image/video/audio inputs [src/llamafactory/extras/constants.py:184-185]().

**Sources:** [src/llamafactory/extras/constants.py:39-102](), [src/llamafactory/extras/constants.py:172-186]()

---

## Model Organization

### Registration Pattern

Models are registered in family groups using a consistent pattern. Here is an example of the registration logic:

```mermaid
graph TB
    subgraph "register_model_group_Logic"
        RMG["register_model_group()"]
        
        subgraph "Input_Parameters"
            Models_Dict["models: dict[str, dict]"]
            Template_Name["template: str | None"]
            MM_Flag["multimodal: bool"]
        end
        
        subgraph "Internal_Checks"
            Suffix_Check{"any(suffix in name)"}
            Chat_Suffix["-Chat"]
            Inst_Suffix["-Instruct"]
            Think_Suffix["-Thinking"]
            Dist_Suffix["-Distill"]
        end
    end
    
    RMG --> Models_Dict
    RMG --> Template_Name
    RMG --> MM_Flag
    
    Models_Dict --> Suffix_Check
    Suffix_Check --> Chat_Suffix
    Suffix_Check --> Inst_Suffix
    Suffix_Check --> Think_Suffix
    Suffix_Check --> Dist_Suffix
    
    Suffix_Check -.->|"Match Found"| Assign_T["Update DEFAULT_TEMPLATE"]
    MM_Flag -.->|"True"| Assign_T
    MM_Flag -.->|"True"| Add_MM["Add to MULTIMODAL_SUPPORTED_MODELS"]
```

**Diagram: Model Registration Logic Flow**

The registration logic applies templates selectively [src/llamafactory/extras/constants.py:172-186]():
- **Base models**: No default template assigned (use `default`, `alpaca`, etc.).
- **Instruct/Chat models**: Automatically receive the family template if the name contains the specified suffixes (`-Chat`, `-Distill`, `-Instruct`, `-Thinking`).
- **Thinking models**: Special suffix models (e.g., Qwen2.5-Omni-Thinker) that include reasoning capabilities.
- **Multimodal models**: Flagged with `multimodal=True` to enable visual/audio processing.

**Sources:** [src/llamafactory/extras/constants.py:172-186]()

---

## Download Sources

Each model in the registry can be accessed from multiple hubs. The system supports three download sources defined in the `DownloadSource` enum [src/llamafactory/extras/constants.py:144-148]():

| Source | Enum Value | Typical Hub |
|--------|-----------|-------------|
| **Default** | `hf` | Hugging Face Hub |
| **ModelScope** | `ms` | ModelScope (Alibaba) |
| **OpenMind** | `om` | OpenMind Hub |

Models specify paths for each available source. For example, BLOOM models are registered with both HF and ModelScope paths [src/llamafactory/extras/constants.py:203-216](). Users can select the download source via the `model_name_or_path` and internal hub detection in `load_tokenizer` and `load_model` [src/llamafactory/model/loader.py:62-68]().

**Sources:** [src/llamafactory/extras/constants.py:144-148](), [src/llamafactory/extras/constants.py:203-216](), [src/llamafactory/model/loader.py:62-68]()

---

## Complete Model List

LlamaFactory supports **100+ language models**. Models are categorized by family, with size variants and specialized versions.

### Model Families and Templates

The following table lists major model families and their assigned templates [src/llamafactory/extras/constants.py:188-end]():

| Model Family | Parameter Sizes | Template | Multimodal |
|-------------|----------------|-------------|------------|
| **Aya-23** | 8B, 35B | `cohere` | No |
| **BLOOM** | 560M, 3B, 7B | `-` | No |
| **ChatGLM3** | 6B | `chatglm3` | No |
| **DeepSeek (V2/V3)** | 16B, 236B, 671B | `deepseek` | No |
| **DeepSeek-R1** | 1.5B - 671B | `deepseekr1` | No |
| **Gemma / Gemma 2** | 2B, 7B, 9B, 27B | `gemma` | No |
| **Gemma 3** | 1B, 4B, 12B, 27B | `gemma3` | Yes |
| **GLM-4** | 9B | `glm4` | No |
| **InternLM 2 / 3** | 7B, 8B, 20B | `intern2` | No |
| **Llama 2 / 3 / 3.1 / 3.3** | 7B - 405B | `llama2` / `llama3` | No |
| **Llama 3.2 Vision** | 11B, 90B | `mllama` | Yes |
| **Llama 4** | (Upcoming) | `llama4` | Yes |
| **Mistral / Mixtral** | 7B, 8x7B, 8x22B | `mistral` | No |
| **Phi-3 / Phi-4** | 3.8B, 14B | `phi` / `phi4` | No |
| **Qwen / Qwen2 / Qwen2.5** | 0.5B - 72B | `qwen` | No |
| **Qwen3** | 0.5B - 235B | `qwen3` | No |
| **Qwen2-VL / Qwen2.5-VL** | 2B, 7B, 72B | `qwen2_vl` | Yes |
| **Qwen3-VL** | 2B, 4B, 32B | `qwen3_vl` | Yes |

> **Note:** For base models without an assigned template, the `DEFAULT_TEMPLATE` remains empty [src/llamafactory/extras/constants.py:39]().

**Sources:** [src/llamafactory/extras/constants.py:188-end](), [README.md:90-105]()

---

## Multimodal and Specialized Support

### Multimodal Models
Models registered with `multimodal=True` are added to the `MULTIMODAL_SUPPORTED_MODELS` set [src/llamafactory/extras/constants.py:184-185](). These models support specialized placeholders:
- **Image**: `<image>` [src/llamafactory/extras/constants.py:52]()
- **Video**: `<video>` [src/llamafactory/extras/constants.py:123]()
- **Audio**: `<audio>` [src/llamafactory/extras/constants.py:24]()

### MRoPE Support
Models using Multimodal Rotary Position Embeddings (MRoPE) are explicitly tracked for proper position ID generation, including `qwen2_vl`, `glm4v`, and `qwen3_vl` [src/llamafactory/extras/constants.py:80-92]().

### Mixture-of-Experts (MoE)
Architectures using MoE or specialized adapter logic are listed in `MCA_SUPPORTED_MODELS`, including `deepseek_v3`, `mixtral`, and `qwen3_moe` [src/llamafactory/extras/constants.py:58-74]().

**Sources:** [src/llamafactory/extras/constants.py:24-123]()

---

## Template Assignment Logic

The `Template` class in `src/llamafactory/data/template.py` handles the actual encoding of messages into token IDs [src/llamafactory/data/template.py:41-58]().

### Automatic Selection
The framework matches the `template` argument (from `DataArguments`) against the registered templates. If the user does not provide a template, the system attempts to fetch it from `DEFAULT_TEMPLATE` using the model name [src/llamafactory/extras/constants.py:179-183]().

```mermaid
graph TD
    subgraph "Template_Resolution"
        Input_Template["User provided --template?"]
        Lookup_Registry["Lookup DEFAULT_TEMPLATE[model_name]"]
        Final_Template["Selected Template"]
    end
    
    Input_Template -- Yes --> Final_Template
    Input_Template -- No --> Lookup_Registry
    Lookup_Registry --> Final_Template
    
    Final_Template --> Encode["Template.encode_oneturn() / encode_multiturn()"]
```

**Diagram: Template Resolution Process**

### Specialized Forward Patching
For advanced models like Qwen3.5, the system applies patches to support features like `cu_seqlens` for sequence packing during training [src/llamafactory/model/patcher.py:141-155](). It also handles NPU-specific kernels for `chunk_gated_delta_rule` when running on Ascend hardware [src/llamafactory/model/patcher.py:88-111]().

**Sources:** [src/llamafactory/data/template.py:41-86](), [src/llamafactory/extras/constants.py:172-186](), [src/llamafactory/model/patcher.py:88-155]()

---

## Adding Custom Models

To add a new model family to LlamaFactory:

1.  **Register the Model**: Add a `register_model_group` call in `src/llamafactory/extras/constants.py` providing the paths for HuggingFace, ModelScope, or OpenMind [src/llamafactory/extras/constants.py:172-178]().
2.  **Define the Template**: If the model uses a unique chat format, define it in `src/llamafactory/data/template.py` and link it in the registration call [src/llamafactory/data/template.py:41-58]().
3.  **Handle Multimodal (Optional)**: If it's a multimodal model, set `multimodal=True` and ensure the `mm_plugin` is correctly configured in `src/llamafactory/data/mm_plugin.py` [src/llamafactory/extras/constants.py:184-185]().

**Sources:** [src/llamafactory/extras/constants.py:172-186](), [src/llamafactory/data/template.py:41-58]()

---

# Page: Dataset Format Reference

# Dataset Format Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.md](data/README.md)
- [data/README_zh.md](data/README_zh.md)
- [data/dataset_info.json](data/dataset_info.json)
- [src/llamafactory/data/data_utils.py](src/llamafactory/data/data_utils.py)
- [src/llamafactory/data/loader.py](src/llamafactory/data/loader.py)
- [src/llamafactory/data/parser.py](src/llamafactory/data/parser.py)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/hparams/data_args.py](src/llamafactory/hparams/data_args.py)
- [tests/data/test_template.py](tests/data/test_template.py)

</details>



This document provides a comprehensive specification of dataset formats supported by LlamaFactory, the structure of the `dataset_info.json` configuration file, and the column/tag mappings used to parse datasets. This reference is intended for technical users preparing custom datasets or configuring dataset loading pipelines.

---

## Overview of Dataset Configuration

LlamaFactory uses a centralized `dataset_info.json` file to register and configure datasets. This file must be placed in the directory specified by `dataset_dir` (default: `./data`) [data/README.md:1-3](). It defines metadata for each dataset including its source location, format, column mappings, and other attributes.

The system supports two primary dataset formats:
- **Alpaca format**: Instruction-input-output structure.
- **ShareGPT format**: Multi-turn conversation structure with role tags.

Supported file types include: `json`, `jsonl`, `csv`, `parquet`, and `arrow` [data/README.md:5]().

---

## Dataset Source Types

Datasets can be loaded from several source types, determined by the keys present in the `dataset_info.json` entry. The `get_dataset_list` function parses these entries into `DatasetAttr` objects [src/llamafactory/data/parser.py:93-117]().

### Data Flow from Configuration to Code

The following diagram bridges the natural language configuration in `dataset_info.json` to the code entities within the `src/llamafactory/data/` module.

```mermaid
graph TD
    subgraph "Natural Language Space (dataset_info.json)"
        Entry["Dataset Entry"]
        HF_URL["hf_hub_url"]
        MS_URL["ms_hub_url"]
        OM_URL["om_hub_url"]
        FILE_URL["file_name"]
        CLOUD_URL["cloud_file_name"]
    end

    subgraph "Code Entity Space"
        Parser["get_dataset_list (parser.py:93)"]
        Attr["DatasetAttr (parser.py:27)"]
        Loader["_load_single_dataset (loader.py:51)"]
        HF_Loader["load_dataset (datasets)"]
        MS_Loader["MsDataset.load (modelscope)"]
        OM_Loader["OmDataset.load_dataset (openmind)"]
        Cloud_Loader["read_cloud_json (data_utils.py:183)"]
    end

    Entry --> Parser
    HF_URL -.-> Attr
    MS_URL -.-> Attr
    OM_URL -.-> Attr
    FILE_URL -.-> Attr
    CLOUD_URL -.-> Attr

    Parser --> Attr
    Attr --> Loader

    Loader -->|"load_from == 'hf_hub'"| HF_Loader
    Loader -->|"load_from == 'ms_hub'"| MS_Loader
    Loader -->|"load_from == 'om_hub'"| OM_Loader
    Loader -->|"load_from == 'cloud_file'"| Cloud_Loader
```
Sources: [src/llamafactory/data/parser.py:118-149](), [src/llamafactory/data/loader.py:60-141](), [src/llamafactory/data/data_utils.py:183-196]()

---

## DatasetAttr Structure

The `DatasetAttr` class [src/llamafactory/data/parser.py:27]() defines all dataset attributes. This is the internal representation used by the loading and processing modules.

### Attributes Specification

| Field | Type | Description |
|-------|------|-------------|
| `load_from` | `Literal` | Source type: `hf_hub`, `ms_hub`, `om_hub`, `script`, `file`, or `cloud_file`. |
| `dataset_name`| `str` | Name or path of the dataset. |
| `formatting` | `Literal` | `alpaca` or `sharegpt`. |
| `ranking` | `bool` | True for preference datasets (DPO, RM, ORPO, SimPO). |
| `subset` | `str` | Dataset subset name. |
| `split` | `str` | Dataset split (default: `train`). |
| `num_samples` | `int` | Maximum samples to load from this dataset. |

**Sources:** [src/llamafactory/data/parser.py:27-64](), [data/README.md:8-19]()

---

## Column and Tag Mapping

LlamaFactory allows flexible mapping of dataset columns to internal roles.

### Column Mapping (`columns`)
Maps internal data keys to the actual column names in your data files [src/llamafactory/data/parser.py:80-84]().

| Key | Alpaca Default | ShareGPT Default | Description |
|-----|----------------|------------------|-------------|
| `prompt` | `"instruction"` | - | Primary user instruction. |
| `query` | `"input"` | - | Contextual input (appended to prompt). |
| `response` | `"output"` | - | Expected model output. |
| `history` | `null` | - | Multi-turn history (list of pairs). |
| `messages` | - | `"conversations"` | List of message objects. |
| `system` | `null` | `null` | System prompt. |
| `tools` | `null` | `null` | Tool definitions for function calling. |
| `images`/`videos`/`audios` | `null` | `null` | Media file paths. |
| `chosen`/`rejected` | `null` | `null` | Responses for preference learning. |

### ShareGPT Tag Mapping (`tags`)
Used only for `sharegpt` formatting to identify roles within the conversation list [src/llamafactory/data/parser.py:86-90]().

| Tag | Default | Description |
|-----|---------|-------------|
| `role_tag` | `"from"` | Key representing the speaker identity. |
| `content_tag` | `"value"` | Key representing the message text. |
| `user_tag` | `"human"` | Value of `role_tag` for user messages. |
| `assistant_tag` | `"gpt"` | Value of `role_tag` for model messages. |
| `observation_tag`| `"observation"` | Value for tool execution results. |
| `function_tag` | `"function_call"`| Value for model tool calls. |

**Sources:** [data/README.md:20-43](), [src/llamafactory/data/parser.py:51-64]()

---

## Alpaca Format

In Alpaca format, each row represents a single interaction or a multi-turn dialogue via a history column.

### Supervised Fine-Tuning (SFT)
The `instruction` and `input` columns are concatenated as the prompt. The `output` is the target for loss computation [data/README.md:53]().

```json
{
  "instruction": "User instruction",
  "input": "Optional input",
  "output": "Model response",
  "history": [
    ["First round instruction", "First round response"],
    ["Second round instruction", "Second round response"]
  ]
}
```

### Reasoning Models and CoT
For models with reasoning capabilities (e.g., Qwen3, DeepSeek-R1), Chain-of-Thought (CoT) should be placed in the `output` column, typically wrapped in `` tags [data/README.md:55]().

If `enable_thinking` is set to `True` in `DataArguments` [src/llamafactory/hparams/data_args.py:124](), the system handles empty CoT by either adding it to the response (slow thinking) or the prompt (fast thinking) [data/README.md:92]().

**Sources:** [data/README.md:49-74](), [src/llamafactory/data/processor/supervised.py:109-135]()

---

## ShareGPT Format

ShareGPT format uses a list of messages, supporting complex multi-turn flows and tool use [data/README.md:170-176]().

### Structure and Constraints
- **Ordering**: `human`/`observation` must be at odd positions; `gpt`/`function_call` must be at even positions [data/README.md:175]().
- **Tool Use**: Supports `tools` column for JSON-formatted tool descriptions [data/README.md:199]().

```json
{
  "conversations": [
    {"from": "human", "value": "What is the weather?"},
    {"from": "function_call", "value": "get_weather(city='London')"},
    {"from": "observation", "value": "Sunny, 22C"},
    {"from": "gpt", "value": "The weather in London is sunny and 22C."}
  ],
  "system": "You are a helpful assistant.",
  "tools": "[{'name': 'get_weather', ...}]"
}
```

**Sources:** [data/README.md:178-202](), [src/llamafactory/data/converter.py:135-162]()

---

## Multimodal Data Specification

Multimodal datasets extend the base formats by adding media file paths.

### Configuration
The `images`, `videos`, or `audios` columns must contain lists of file paths [data/README.md:313](). These paths are resolved relative to `media_dir` (which defaults to `dataset_dir`) [src/llamafactory/hparams/data_args.py:156-157]().

### Data Alignment Logic
The `align_dataset` function [src/llamafactory/data/converter.py:204]() ensures that media paths are valid and correctly associated with text placeholders.

```mermaid
graph TD
    subgraph "Processing Logic (converter.py)"
        Align["align_dataset (204)"]
        FindMedia["_find_medias (43)"]
        ConvertAlpaca["AlpacaDatasetConverter (85)"]
        ConvertShareGPT["ShareGPTDatasetConverter (135)"]
    end

    RawData["Raw Dataset Row"] --> Align
    Align --> ConvertAlpaca
    Align --> ConvertShareGPT
    
    ConvertAlpaca --> FindMedia
    ConvertShareGPT --> FindMedia
    
    FindMedia --> PathCheck{"os.path.isfile?"}
    PathCheck -->|Yes| Valid["Absolute Path"]
    PathCheck -->|No| Warn["Log Warning"]
```

**Constraints**:
- The number of media files in the list must strictly match the number of placeholders (e.g., `<image>`) in the text [data/README.md:315]().

**Sources:** [src/llamafactory/data/converter.py:43-76](), [src/llamafactory/data/processor/supervised.py:62-65]()

---

## Preference and KTO Formats

Used for RLHF stages (RM, DPO, PPO, KTO).

### Preference (DPO/ORPO/SimPO)
Requires `ranking: true` in `dataset_info.json`. It identifies a `chosen` (preferred) and `rejected` (dispreferred) response [data/README.md:120-124]().

### KTO (Kahneman-Tversky Optimization)
Requires a `kto_tag` column containing a boolean label (`true` for desirable, `false` for undesirable) [data/README.md:152-154]().

**Sources:** [data/README.md:120-154](), [src/llamafactory/data/parser.py:34](), [src/llamafactory/data/processor/supervised.py:33-48]()

---

# Page: Configuration Parameter Reference

# Configuration Parameter Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/model_args.py](src/llamafactory/hparams/model_args.py)
- [src/llamafactory/hparams/parser.py](src/llamafactory/hparams/parser.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/loader.py](src/llamafactory/model/loader.py)
- [src/llamafactory/model/patcher.py](src/llamafactory/model/patcher.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/v1/config/__init__.py](src/llamafactory/v1/config/__init__.py)
- [src/llamafactory/v1/config/model_args.py](src/llamafactory/v1/config/model_args.py)
- [src/llamafactory/v1/plugins/model_plugins/add_token.py](src/llamafactory/v1/plugins/model_plugins/add_token.py)

</details>



This page provides a comprehensive reference for all configuration parameters available in LlamaFactory. Use this page to look up parameter names, types, default values, valid values, and constraints when configuring training, inference, or export operations.

For information about creating and structuring configuration files, see [Configuration Files (YAML/JSON)](#3.2). For information about how arguments are validated and flow through the system, see [Argument Types and Validation](#3.1).

---

## Overview

LlamaFactory organizes configuration parameters into primary argument classes, each handling a specific aspect of the system. These are parsed and managed by the `HfArgumentParser` in the v0 system and a specialized parser in the v1 system.

### Argument Space to Code Entity Mapping

The following diagram bridges the natural language configuration space to the specific code entities that manage them in both the stable v0 (hparams) and experimental v1 (config) systems.

```mermaid
graph TB
    subgraph "Natural Language Space (User Config)"
        UserYAML["YAML/JSON Config"]
        UserCLI["CLI Flags"]
    end

    subgraph "Code Entity Space (v0 hparams)"
        ParserV0["HfArgumentParser<br/>(src/llamafactory/hparams/parser.py)"]
        
        MA0["ModelArguments<br/>(src/llamafactory/hparams/model_args.py)"]
        DA0["DataArguments<br/>(src/llamafactory/hparams/data_args.py)"]
        TA0["TrainingArguments<br/>(src/llamafactory/hparams/training_args.py)"]
        FA0["FinetuningArguments<br/>(src/llamafactory/hparams/finetuning_args.py)"]
        GA0["GeneratingArguments<br/>(src/llamafactory/hparams/generating_args.py)"]
    end

    subgraph "Code Entity Space (v1 config)"
        ParserV1["get_args<br/>(src/llamafactory/v1/config/arg_parser.py)"]
        
        MA1["ModelArguments<br/>(src/llamafactory/v1/config/model_args.py)"]
        DA1["DataArguments<br/>(src/llamafactory/v1/config/data_args.py)"]
        TA1["TrainingArguments<br/>(src/llamafactory/v1/config/training_args.py)"]
        SA1["SampleArguments<br/>(src/llamafactory/v1/config/sample_args.py)"]
    end

    UserYAML --> ParserV0
    UserCLI --> ParserV0
    UserYAML --> ParserV1
    UserCLI --> ParserV1
    
    ParserV0 --> MA0
    ParserV0 --> DA0
    ParserV0 --> TA0
    ParserV0 --> FA0
    ParserV0 --> GA0

    ParserV1 --> MA1
    ParserV1 --> DA1
    ParserV1 --> TA1
    ParserV1 --> SA1

    MA0 --- MA_Class["BaseModelArguments<br/>QuantizationArguments"]
    FA0 --- FA_Class["FreezeArguments<br/>LoraArguments<br/>RLHFArguments"]
```

**Sources:** [src/llamafactory/hparams/parser.py:50-56](), [src/llamafactory/v1/config/__init__.py:15-21](), [src/llamafactory/hparams/model_args.py:34-35](), [src/llamafactory/hparams/finetuning_args.py:19-20]()

---

## v0 Configuration (hparams)

The v0 system uses `dataclasses` integrated with HuggingFace's `HfArgumentParser`.

### ModelArguments

`ModelArguments` controls model loading, quantization, and basic model-specific optimizations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name_or_path` | `str \| None` | `None` | Path to model weight or identifier from huggingface.co or modelscope.cn. [src/llamafactory/hparams/model_args.py:38-43]() |
| `adapter_name_or_path` | `str \| None` | `None` | Path to adapter weight(s). Use commas to separate multiple adapters. [src/llamafactory/hparams/model_args.py:44-52]() |
| `flash_attn` | `AttentionFunction` | `"auto"` | Enable FlashAttention: `"auto"`, `"disabled"`, `"fa2"`, `"sdpa"`. [src/llamafactory/hparams/model_args.py:117-120]() |
| `use_unsloth` | `bool` | `False` | Whether or not to use unsloth's optimization for LoRA. [src/llamafactory/hparams/model_args.py:129-132]() |
| `enable_liger_kernel` | `bool` | `False` | Whether or not to enable Liger kernel for faster training. [src/llamafactory/hparams/model_args.py:137-140]() |
| `mixture_of_depths` | `Literal` | `None` | Convert model to MoD or load MoD model (`"convert"`, `"load"`). [src/llamafactory/hparams/model_args.py:125-128]() |
| `quantization_bit` | `int \| None` | `None` | Number of bits for quantization: `4`, `8`, or `None`. [src/llamafactory/hparams/model_args.py:282-285]() |

**Sources:** [src/llamafactory/hparams/model_args.py:34-285]()

### FinetuningArguments

`FinetuningArguments` controls the fine-tuning method (LoRA, Freeze, Full) and stage-specific parameters.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stage` | `Literal` | Required | Training stage: `"pt"`, `"sft"`, `"rm"`, `"ppo"`, `"dpo"`, `"kto"`, `"orpo"`, `"simpo"`. [src/llamafactory/hparams/finetuning_args.py:467-478]() |
| `finetuning_type` | `Literal` | `"lora"` | Method: `"lora"`, `"oft"`, `"freeze"`, `"full"`. [src/llamafactory/hparams/finetuning_args.py:479-482]() |
| `lora_rank` | `int` | `8` | The intrinsic dimension for LoRA fine-tuning. [src/llamafactory/hparams/finetuning_args.py:77-80]() |
| `lora_target` | `str` | `"all"` | Target modules to apply LoRA. Use `"all"` for all linear modules. [src/llamafactory/hparams/finetuning_args.py:81-90]() |
| `pref_beta` | `float` | `0.1` | The beta parameter in preference loss (DPO/KTO/ORPO). [src/llamafactory/hparams/finetuning_args.py:171-174]() |
| `pissa_convert` | `bool` | `False` | Whether or not to convert the PiSSA adapter to a normal LoRA adapter. [src/llamafactory/hparams/finetuning_args.py:115-118]() |

**Sources:** [src/llamafactory/hparams/finetuning_args.py:56-482]()

### TrainingArguments

Extends `transformers.Seq2SeqTrainingArguments` with profiling and distributed features.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fp8` | `bool` | `False` | Enable FP8 mixed precision training. [src/llamafactory/hparams/training_args.py:123-129]() |
| `ray_num_workers` | `int` | `1` | Number of workers for Ray training. [src/llamafactory/hparams/training_args.py:43-46]() |
| `enable_torch_profiler`| `bool` | `False` | Whether to enable torch profiler for performance traces. [src/llamafactory/hparams/training_args.py:71-74]() |

**Sources:** [src/llamafactory/hparams/training_args.py:40-143]()

---

## v1 Configuration (config)

The v1 system (enabled via `USE_V1=1`) uses a plugin-based architecture for model configuration.

### ModelArguments (v1)

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str` | `"Qwen/Qwen3-4B-Instruct-2507"` | Path to the model or model identifier. [src/llamafactory/v1/config/model_args.py:24-27]() |
| `template` | `str` | `"qwen3_nothink"` | Chat template for the model. [src/llamafactory/v1/config/model_args.py:28-31]() |
| `flash_attn` | `AttentionFunction` | `"sdpa"` | Attention implementation: `eager`, `sdpa`, `flash_attention_2`. [src/llamafactory/v1/config/model_args.py:36-41]() |
| `peft_config` | `PluginConfig` | `None` | Configuration for PEFT (LoRA/etc) plugins. [src/llamafactory/v1/config/model_args.py:50-53]() |
| `kernel_config` | `PluginConfig` | `None` | Configuration for high-performance kernel plugins. [src/llamafactory/v1/config/model_args.py:54-57]() |

**Sources:** [src/llamafactory/v1/config/model_args.py:23-62]()

---

## Configuration Parameter Flow

The following diagram illustrates the data flow from configuration parsing to model patching and initialization in the v0 system.

```mermaid
flowchart LR
    Config["Config File<br/>(YAML/JSON)"] --> Parser["read_args()<br/>(src/llamafactory/hparams/parser.py)"]
    
    Parser --> Args["Args Objects<br/>(ModelArgs, DataArgs, etc.)"]
    
    Args --> Loader["load_model()<br/>(src/llamafactory/model/loader.py)"]
    
    subgraph ModelPatching["Model Patching Pipeline"]
        Loader --> PatchConfig["patch_config()<br/>(src/llamafactory/model/patcher.py)"]
        PatchConfig --> PatchModel["patch_model()<br/>(src/llamafactory/model/patcher.py)"]
        PatchModel --> InitAdapter["init_adapter()<br/>(src/llamafactory/model/adapter.py)"]
    end
    
    InitAdapter --> FinalModel["Ready for Trainer"]
```

**Sources:** [src/llamafactory/hparams/parser.py:85-100](), [src/llamafactory/model/loader.py:131-183](), [src/llamafactory/model/patcher.py:39-40]()

---

## Environment Variables Reference

LlamaFactory behavior can be modified by several environment variables that affect the configuration parsing and execution flow:

| Variable | Description |
|----------|-------------|
| `USE_V1` | Enables the experimental v1 architecture. [src/llamafactory/hparams/training_args.py:22]() |
| `USE_MCA` | Enables Megatron-core adapter integration. [src/llamafactory/hparams/training_args.py:26]() |
| `LLAMAFACTORY_VERBOSITY` | Sets logging level (e.g., `DEBUG`, `INFO`). [src/llamafactory/hparams/parser.py:166]() |
| `NPU_JIT_COMPILE` | Controls JIT compilation on NPU devices. [src/llamafactory/hparams/parser.py:175]() |

**Sources:** [src/llamafactory/hparams/training_args.py:22-26](), [src/llamafactory/hparams/parser.py:166-175]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/v1/plugins/model_plugins/initialization.py](src/llamafactory/v1/plugins/model_plugins/initialization.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)
- [tests_v1/conftest.py](tests_v1/conftest.py)
- [tests_v1/plugins/model_plugins/test_kernel_plugin.py](tests_v1/plugins/model_plugins/test_kernel_plugin.py)

</details>



This page provides a high-level overview of the testing infrastructure and development workflows used in LlamaFactory. It covers the organization of test suites for both v0 and v1 architectures, the CI/CD pipelines for automated validation, and the tools used to maintain code quality.

## Test Infrastructure

LlamaFactory maintains two parallel test suites to support its evolving architecture. The standard tests for the stable v0 architecture are located in `tests/`, while the experimental v1 architecture tests reside in `tests_v1/` [[Makefile:3-28]]().

### Test Suite Organization
The testing framework is built on `pytest` and utilizes specialized markers to manage hardware requirements and execution speed:
- **`runs_on`**: Restricts tests to specific hardware backends like `cpu`, `cuda`, `mps`, or `npu` [[tests/conftest.py:41-44]]().
- **`require_distributed`**: Identifies tests that need multi-device environments, often defaulting to 2 devices [[tests/conftest.py:45-48]]().
- **`slow`**: Marks long-running integration tests that can be skipped by default to speed up development cycles [[tests/conftest.py:37-40]]().

### Shared Fixtures and Utilities
Common testing logic is managed through `conftest.py` files. The project uses `uv` for fast dependency management in CI environments [[.github/workflows/tests.yml:60-72]](). Configuration includes:
- **Environment Management**: `tests/conftest.py` manages distributed process group cleanup [[tests/conftest.py:122-128]]() and patches hardware visibility based on markers [[tests/conftest.py:130-163]]().
- **V1 Compatibility**: `tests_v1/conftest.py` includes logic to skip v1 tests if the `transformers` version is below 4.57.0 [[tests_v1/conftest.py:112-116]]().
- **Mocking**: Tests for v1 kernels use `unittest.mock` to simulate NPU environments and verify fused kernel application [[tests_v1/plugins/model_plugins/test_kernel_plugin.py:22-42]]().

For details on running tests and configuring the environment, see [Test Infrastructure](#11.1).

### Test Component Mapping
The following diagram associates natural language testing concepts with their corresponding code entities.

**Testing Entity Relationship**
```mermaid
graph TD
    subgraph "Test_Execution"
        ["pytest"] -- "uses" --> ["tests/conftest.py"]
        ["Makefile"] -- "invokes" --> ["pytest"]
    end

    subgraph "v0_Test_Suite_(tests/)"
        ["tests/data/test_collator.py"]
        ["tests/model/test_lora.py"]
    end

    subgraph "v1_Test_Suite_(tests_v1/)"
        ["tests_v1/conftest.py"]
        ["tests_v1/plugins/model_plugins/test_kernel_plugin.py"]
    end

    subgraph "v1_Entities"
        ["tests_v1/plugins/model_plugins/test_kernel_plugin.py"] -- "tests" --> ["apply_default_kernels"]
        ["tests_v1/conftest.py"] -- "uses" --> ["get_current_accelerator"]
    end

    ["tests/conftest.py"] -- "defines" --> ["runs_on_marker"]
    ["tests/conftest.py"] -- "defines" --> ["require_distributed_marker"]
```
Sources: [[Makefile:27-28]](), [[tests/conftest.py:35-49]](), [[tests/data/test_collator.py:24-29]](), [[tests_v1/conftest.py:28-33]](), [[tests_v1/plugins/model_plugins/test_kernel_plugin.py:33-41]]().

---

## Code Quality and CI/CD

LlamaFactory uses GitHub Actions and a standardized `Makefile` to enforce code quality across all contributions.

### Automated Workflows
The CI/CD pipeline consists of several specialized workflows:
- **`tests.yml`**: Validates cross-platform compatibility across Ubuntu, Windows, and macOS for Python versions 3.11 to 3.13 [[.github/workflows/tests.yml:22-34]](). It also tests backward compatibility with specific `transformers` versions like 4.55.0 [[.github/workflows/tests.yml:37-43]]().
- **Hardware Workflows**: Specific workflows (e.g., `tests_cuda.yml`) run hardware-accelerated tests on specialized runners.
- **Docker/Publishing**: Automated builds for Docker images and package publishing to PyPI are handled via dedicated actions.

### Quality Control Tools
The project utilizes `ruff` for linting and formatting, configured in `pyproject.toml` with a line length of 119 and Google-style docstring conventions [[pyproject.toml:93-143]](). Developers use the `Makefile` to run these checks locally:
- `make style`: Auto-fixes linting issues and formats code using `ruff check --fix` and `ruff format` [[Makefile:23-25]]().
- `make quality`: Checks for violations without modifying files [[Makefile:19-21]]().
- `make license`: Ensures all source files contain the Apache-2.0 license headers [[Makefile:16-17]]().
- `make build`: Packages the project using `uv build` or `python -m build` [[Makefile:9-10]]().

For details on contribution guidelines and CI configuration, see [Code Quality and CI/CD](#11.2).

### CI/CD Workflow Mapping
The following diagram bridges the high-level CI/CD stages to the specific files and tools involved.

**CI/CD Pipeline Architecture**
```mermaid
graph LR
    subgraph "Local_Dev"
        ["Makefile"] -- "calls" --> ["ruff"]
        ["Makefile"] -- "calls" --> ["pytest"]
        ["Makefile"] -- "calls" --> ["check_license.py"]
    end

    subgraph "GitHub_Actions"
        [".github/workflows/tests.yml"] -- "matrix" --> ["Python_3.11-3.13"]
        [".github/workflows/tests.yml"] -- "uses" --> ["uv"]
    end

    ["ruff"] -- "config" --> ["pyproject.toml"]
    ["pyproject.toml"] -- "defines" --> ["project.dependencies"]
    ["tests.yml"] -- "checks" --> ["make_style"]
    ["tests.yml"] -- "checks" --> ["make_test"]
```
Sources: [[Makefile:1-28]](), [[.github/workflows/tests.yml:27-34]](), [[.github/workflows/tests.yml:86-100]](), [[pyproject.toml:38-76]](), [[pyproject.toml:93-125]]().

---

## Environment Inspection

For debugging and development, LlamaFactory provides environment inspection utilities. The version of the codebase is dynamically tracked via `src/llamafactory/extras/env.py` [[pyproject.toml:89-91]](). 

Testing cache validity is managed via `tests/version.txt`, which triggers cache invalidation in CI when the version string is updated [[.github/workflows/tests.yml:84]](), [[tests/version.txt:1-2]]().

Sources: [[pyproject.toml:89-91]](), [[.github/workflows/tests.yml:79-85]](), [[tests/version.txt:1-3]]().

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/v1/plugins/model_plugins/initialization.py](src/llamafactory/v1/plugins/model_plugins/initialization.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/data/processor/test_feedback.py](tests/data/processor/test_feedback.py)
- [tests/data/processor/test_pairwise.py](tests/data/processor/test_pairwise.py)
- [tests/data/processor/test_supervised.py](tests/data/processor/test_supervised.py)
- [tests/data/processor/test_unsupervised.py](tests/data/processor/test_unsupervised.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/data/test_loader.py](tests/data/test_loader.py)
- [tests/e2e/test_train.py](tests/e2e/test_train.py)
- [tests/train/test_sft_trainer.py](tests/train/test_sft_trainer.py)
- [tests/version.txt](tests/version.txt)
- [tests_v1/conftest.py](tests_v1/conftest.py)
- [tests_v1/plugins/model_plugins/test_kernel_plugin.py](tests_v1/plugins/model_plugins/test_kernel_plugin.py)

</details>



The LlamaFactory test infrastructure provides a comprehensive suite for validating both the stable **v0** architecture and the experimental **v1** architecture. It leverages `pytest` for execution, `uv` for high-performance dependency management, and GitHub Actions for cross-platform Continuous Integration (CI).

## Test Suite Organization

The codebase maintains two distinct test directories to support parallel architectures:

*   **`tests/`**: Contains the test suite for the stable **v0** architecture. This includes unit tests for data collation, end-to-end (e2e) training experiments, and hyperparameter parsing [Makefile:3](), [tests/e2e/test_train.py:1-74]().
*   **`tests_v1/`**: Contains tests for the experimental **v1** architecture. This focuses on the new plugin system, such as kernel patching for NPU devices [Makefile:3](), [tests_v1/plugins/model_plugins/test_kernel_plugin.py:1-74]().

### Common Utilities and Configuration
Both suites share logic via `pytest` configuration files (`conftest.py`) which handle device visibility, distributed state cleanup, and environment patching.

| Feature | v0 Implementation | v1 Implementation |
| :--- | :--- | :--- |
| **Fixture Config** | `tests/conftest.py` | `tests_v1/conftest.py` |
| **Argument Parsing** | `tests/hparams/` | `tests_v1/config/` |
| **Model Loading** | `tests/model/` | `tests_v1/core/` |
| **Data Logic** | `tests/data/test_collator.py` | `tests_v1/core/` |

Sources: [Makefile:3](), [tests/conftest.py:1-199](), [tests_v1/conftest.py:1-205]()

## Pytest Configuration and Fixtures

The test infrastructure uses custom `pytest` markers and fixtures to manage the complexities of LLM testing, such as GPU requirements and large model weights.

### Custom Markers
Defined in `pytest_configure`, these markers allow selective execution:
*   `slow`: Marks tests as slow (deselect with `-m "not slow"` or set `RUN_SLOW=1` to run) [tests/conftest.py:39-40](), [tests_v1/conftest.py:40-41]().
*   `runs_on`: Restricts a test to specific device types (e.g., `['cpu', 'mps']`) [tests/conftest.py:42-44](), [tests_v1/conftest.py:43-45]().
*   `require_distributed(num_devices)`: Ensures the environment has at least `num_devices` visible [tests/conftest.py:46-49](), [tests_v1/conftest.py:47-49]().

### Key Fixtures
*   **`_manage_distributed_env`**: Automatically sets `CUDA_VISIBLE_DEVICES` or `ASCEND_RT_VISIBLE_DEVICES` based on the `require_distributed` marker and mocks `device_count` for non-distributed tests [tests/conftest.py:131-163](), [tests_v1/conftest.py:143-175]().
*   **`_cleanup_distributed_state`**: An `autouse` fixture that calls `dist.destroy_process_group()` after every test to prevent GPU memory leaks and state pollution [tests/conftest.py:122-128](), [tests_v1/conftest.py:134-140]().
*   **`bypass_mistral_regex_check`**: Monkey-patches the `transformers` library to skip network-based regex checks for Mistral-style tokenizers, enabling offline testing [tests/conftest.py:171-199](), [tests_v1/conftest.py:177-205]().

### Test Execution Flow
The following diagram illustrates how `conftest.py` interacts with `pytest` hooks to filter and prepare tests.

**Diagram: Test Selection and Environment Preparation**
```mermaid
graph TD
    subgraph "Pytest_Collection [pytest_collection_modifyitems]"
        A["pytest_collection_modifyitems"] --> B{"Check Marker"}
        B -- "runs_on" --> C["_handle_runs_on"]
        B -- "slow" --> D["_handle_slow_tests"]
        B -- "require_distributed" --> E["_handle_device_visibility"]
    end

    subgraph "Environment_Setup [_manage_distributed_env]"
        F["_manage_distributed_env"] --> G{"Is Distributed?"}
        G -- "Yes" --> H["Set CUDA_VISIBLE_DEVICES=0,1"]
        G -- "No" --> I["Set CUDA_VISIBLE_DEVICES=0"]
        I --> J["Mock torch.cuda.device_count to 1"]
    end

    C --> K["Skip if Device Mismatch"]
    D --> L["Skip if RUN_SLOW=0"]
    E --> M["Skip if Devices < Required"]
    
    K & L & M --> F
    H & J --> N["Execute Test Function"]
    N --> O["_cleanup_distributed_state"]
```
Sources: [tests/conftest.py:35-128](), [tests/conftest.py:131-163](), [tests_v1/conftest.py:110-121]()

## CI Matrix and Infrastructure

LlamaFactory utilizes GitHub Actions to ensure cross-platform compatibility and backward compatibility with older `transformers` versions.

### CI Matrix Configuration
The CI workflow (`.github/workflows/tests.yml`) runs on a matrix of:
*   **Operating Systems**: `ubuntu-latest`, `windows-latest`, `macos-latest` [ .github/workflows/tests.yml:31-34]().
*   **Python Versions**: 3.11, 3.12, 3.13 [ .github/workflows/tests.yml:27-30]().
*   **Transformers Versions**: Latest and specific backward-compatible versions (e.g., 4.55.0, 4.57.1) [ .github/workflows/tests.yml:35-43]().

### CI Workflow Steps
1.  **Dependency Installation**: Uses `uv` to install `torch` (CPU version for CI), the local `llamafactory` package, and development requirements from `requirements/dev.txt` [ .github/workflows/tests.yml:60-73]().
2.  **Caching**: Caches HuggingFace Hub assets based on a hash of `tests/version.txt` to speed up subsequent runs [ .github/workflows/tests.yml:79-85]().
3.  **Static Analysis**: Executes `make style` and `make quality` (using `ruff`) [ .github/workflows/tests.yml:86-88]().
4.  **License Check**: Runs `tests/check_license.py` to ensure Apache-2.0 headers are present [ .github/workflows/tests.yml:90-92]().
5.  **Test Execution**: Runs `make test`, which invokes `pytest` on both `tests/` and `tests_v1/` [ .github/workflows/tests.yml:98-100]().

Sources: [ .github/workflows/tests.yml:22-104](), [Makefile:27-29](), [tests/version.txt:1-3](), [pyproject.toml:93-125]()

## Running Tests Locally

Developers can use the provided `Makefile` to run the test suite.

### Command Reference
| Command | Description |
| :--- | :--- |
| `make test` | Runs all tests in `tests/` and `tests_v1/` with `WANDB_DISABLED=true` [Makefile:27-29](). |
| `make quality` | Checks code formatting and linting using `ruff` [Makefile:19-21](). |
| `make style` | Automatically fixes linting issues and formats code [Makefile:23-25](). |
| `make license` | Verifies license headers in all source and test directories [Makefile:16-17](). |

### Environment Variables
*   `RUN_SLOW=1`: Enables tests marked with `@pytest.mark.slow` [tests/conftest.py:68]().
*   `TINY_LLAMA3`: Overrides the default model used for small-scale testing (default: `llamafactory/tiny-random-Llama-3`) [tests/data/test_collator.py:32]().
*   `HF_HUB_OFFLINE`: Set to `1` in CI if a cache hit occurs to prevent external network requests [ .github/workflows/tests.yml:103]().

### v1 Kernel Testing
Testing the v1 architecture includes validating the kernel patching system. For example, `test_apply_kernel` verifies that `apply_default_kernels` successfully replaces standard module forwards with optimized versions (e.g., `npu_fused_rmsnorm`) [tests_v1/plugins/model_plugins/test_kernel_plugin.py:22-43]().

**Diagram: v1 Kernel Patching Test Flow**
```mermaid
sequenceDiagram
    participant T as test_apply_kernel
    participant K as apply_default_kernels
    participant M as AutoModelForCausalLM
    participant SYS as sys.modules

    T->>SYS: Delete existing kernel modules
    T->>M: from_pretrained("tiny-random-qwen3")
    T->>K: apply_default_kernels(model, include_kernels="npu_fused_rmsnorm")
    K->>K: Identify NPU device
    K->>K: Patch model.layers[0].input_layernorm.forward
    K-->>T: patched_model
    T->>T: assert forward is not original_rmsnorm_forward
```
Sources: [tests_v1/plugins/model_plugins/test_kernel_plugin.py:22-43](), [tests_v1/plugins/model_plugins/test_kernel_plugin.py:68-69]()

---

# Page: Code Quality and CI/CD

# Code Quality and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [.github/ISSUE_TEMPLATE/2-feature-request.yml](.github/ISSUE_TEMPLATE/2-feature-request.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/label_issue.yml](.github/workflows/label_issue.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_cuda.yml](.github/workflows/tests_cuda.yml)
- [.github/workflows/tests_npu.yml](.github/workflows/tests_npu.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [requirements/npu.txt](requirements/npu.txt)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page documents the automated systems and standards used to maintain the integrity of the LlamaFactory codebase. It covers the task automation via `Makefile`, the linting and formatting rules enforced by `ruff`, and the comprehensive GitHub Actions workflows that validate the framework across different hardware architectures (CPU, CUDA, NPU).

## Task Automation with Makefile

LlamaFactory utilizes a `Makefile` to provide a unified interface for development tasks. The automation logic detects the presence of `uv` to accelerate execution, falling back to standard `python` commands if necessary [Makefile:5-7]().

### Available Targets

| Target | Description | Implementation Details |
| :--- | :--- | :--- |
| `style` | Fixes linting and formatting issues. | Runs `ruff check --fix` and `ruff format` [Makefile:23-25](). |
| `quality` | Validates code style without modifying files. | Runs `ruff check` and `ruff format --check` [Makefile:19-21](). |
| `test` | Executes the test suite. | Runs `pytest` on `tests/` and `tests_v1/` with `WANDB_DISABLED=true` [Makefile:27-29](). |
| `license` | Verifies Apache-2.0 headers. | Executes `tests/check_license.py` against core directories `scripts`, `src`, `tests`, and `tests_v1` [Makefile:3, 16-17](). |
| `build` | Packages the project. | Uses `uv build` or `python -m build` [Makefile:9-10](). |
| `commit` | Prepares for a commit. | Installs and runs `pre-commit` hooks on all files [Makefile:12-14](). |

**Sources:** [Makefile:1-29]()

---

## Code Quality Standards

### Ruff Configuration
The project uses `ruff` for both linting and formatting, targeting Python 3.11+ [pyproject.toml:93-94](). The configuration is defined in `pyproject.toml` and includes several specialized rule sets:

*   **Isort (`I`)**: Manages import ordering, enforcing 2 lines after imports and identifying `llamafactory` as a first-party module [pyproject.toml:119, 127-130]().
*   **Pyupgrade (`UP`)**: Ensures the use of modern Python syntax [pyproject.toml:121]().
*   **Pydocstyle (`D`)**: Enforces Google-style docstring conventions [pyproject.toml:122, 142]().
*   **Complexity (`C901`)**: While monitored, complex functions are currently ignored to maintain compatibility with specific training logic [pyproject.toml:101]().
*   **Formatting**: Enforces a line length of 119 characters and uses double quotes for strings [pyproject.toml:95, 145]().

### Pre-commit Hooks
Before code is committed, several safety checks are performed via the `commit` target in the Makefile, which triggers `pre-commit` [Makefile:12-14](). These hooks ensure that:
1.  Python files are linted and formatted according to `ruff` rules.
2.  License headers are present in all source files [Makefile:16-17]().
3.  The package can be successfully built [Makefile:9-10]().

**Sources:** [pyproject.toml:93-150](), [Makefile:1-29]()

---

## CI/CD Workflows

LlamaFactory employs a robust GitHub Actions pipeline to ensure cross-platform compatibility and hardware-specific stability.

### CI/CD Logic Flow

The following diagram illustrates how code changes trigger various validation and deployment stages.

**Diagram: CI/CD Pipeline Orchestration**
```mermaid
graph TD
    subgraph "Trigger_Space"
        PR["Pull Request to main"]
        PUSH["Push to main"]
        REL["Release Published"]
    end

    subgraph "Natural_Language_Space_Validation"
        STYLE["Code Quality Check"]
        LIC["License Verification"]
        TEST_CPU["Cross-OS Unit Tests"]
        TEST_GPU["Hardware Integration Tests"]
    end

    subgraph "Code_Entity_Space_CI_Workflows"
        WF_TESTS[".github/workflows/tests.yml"]
        WF_CUDA[".github/workflows/tests_cuda.yml"]
        WF_NPU[".github/workflows/tests_npu.yml"]
        WF_DOCKER[".github/workflows/docker.yml"]
        WF_PUB[".github/workflows/publish.yml"]
    end

    PR --> WF_TESTS
    PR --> WF_CUDA
    PR --> WF_NPU
    
    WF_TESTS --> STYLE
    WF_TESTS --> LIC
    WF_TESTS --> TEST_CPU
    
    WF_CUDA --> TEST_GPU
    WF_NPU --> TEST_GPU
    
    PUSH --> WF_DOCKER
    REL --> WF_PUB
    REL --> WF_DOCKER
```
**Sources:** [.github/workflows/tests.yml:1-20](), [.github/workflows/tests_cuda.yml:1-21](), [.github/workflows/docker.yml:1-24](), [.github/workflows/publish.yml:1-8]()

### Multi-Platform Testing Matrix
The primary test suite in `tests.yml` runs on a matrix covering:
*   **Operating Systems**: `ubuntu-latest`, `windows-latest`, and `macos-latest` [tests.yml:31-34]().
*   **Python Versions**: `3.11`, `3.12`, and `3.13` [tests.yml:27-30]().
*   **Transformers Compatibility**: Specific versions like `4.55.0` and `4.57.1` are tested to ensure backward compatibility [tests.yml:37-43]().
*   **Dependency Management**: Uses `uv` for fast installation of core dependencies and development requirements [tests.yml:60-72]().

### Hardware-Specific Workflows
*   **CUDA Tests**: Executed on `linux-x86_64-gpu-2` runners. It installs `bitsandbytes` and validates GPU-accelerated training using `make test` [tests_cuda.yml:30, 64, 80]().
*   **NPU Tests**: Runs within a specialized Docker container (`ascendai/cann:9.0.0-910b-ubuntu22.04-py3.11`) on `linux-aarch64` runners to validate Huawei Ascend hardware support [tests_npu.yml:30, 41, 69, 95]().
*   **Issue Labeling**: An automated workflow `label_issue.yml` scans new issues for NPU-related keywords (e.g., "huawei", "ascend", "910") and applies the `npu` label [label_issue.yml:21-31]().

### Docker and Publishing
*   **Docker Builds**: Images are built for `cuda` and `npu` (A2/A3 architectures). NPU images are pushed to both Docker Hub and `quay.io` [docker.yml:31-33, 101-102, 115-116]().
*   **PyPI Publishing**: Upon a release, the `publish.yml` workflow builds the package using `make build` and uploads it to PyPI using `gh-action-pypi-publish` [publish.yml:34-37]().

**Sources:** [.github/workflows/tests.yml:23-44](), [.github/workflows/tests_cuda.yml:23-81](), [.github/workflows/tests_npu.yml:23-96](), [.github/workflows/docker.yml:26-117](), [.github/workflows/publish.yml:1-38](), [.github/workflows/label_issue.yml:1-33]()

---

## Contribution Guidelines

### Environment Information
When reporting issues, contributors are encouraged to use the `print_env()` utility located in `src/llamafactory/extras/env.py`. This function aggregates critical system metadata:
*   **Core Versions**: `llamafactory` version (currently `0.9.6.dev0`), `torch`, `transformers`, `accelerate`, and `peft` [src/llamafactory/extras/env.py:22, 38-46]().
*   **Hardware State**: CUDA/NPU availability, device names, and memory [src/llamafactory/extras/env.py:49-59]().
*   **Git State**: The current commit hash retrieved via `git rev-parse HEAD` [src/llamafactory/extras/env.py:91-93]().

### Development Setup Flow
The relationship between the development tools and the environment is shown below.

**Diagram: Development Environment Entities**
```mermaid
graph LR
    subgraph "Natural_Language_Space_Tools"
        LINT["Linter"]
        FMT["Formatter"]
        ENV["Env Reporter"]
        PKG["Package Manager"]
    end

    subgraph "Code_Entity_Space_Implementation"
        RUFF["ruff (pyproject.toml)"]
        PRINT_ENV["src/llamafactory/extras/env.py:print_env()"]
        UV["uv (Makefile)"]
        HATCH["hatchling (pyproject.toml)"]
    end

    LINT --- RUFF
    FMT --- RUFF
    ENV --- PRINT_ENV
    PKG --- UV
    PKG --- HATCH
```

### Dependency Management
Dependencies are managed in `pyproject.toml` using `hatchling` as the build backend [pyproject.toml:1-3](). Core dependencies include `torch>=2.4.0`, `transformers>=4.55.0`, and `peft>=0.18.0` [pyproject.toml:40-46](). Specialized requirements for NPU are maintained in `requirements/npu.txt` [requirements/npu.txt:1-4]().

**Sources:** [src/llamafactory/extras/env.py:22-103](), [pyproject.toml:1-81](), [Makefile:1-29](), [requirements/npu.txt:1-6]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [scripts/vllm_infer.py](scripts/vllm_infer.py)
- [src/llamafactory/chat/hf_engine.py](src/llamafactory/chat/hf_engine.py)
- [src/llamafactory/chat/sglang_engine.py](src/llamafactory/chat/sglang_engine.py)
- [src/llamafactory/chat/vllm_engine.py](src/llamafactory/chat/vllm_engine.py)
- [src/llamafactory/data/collator.py](src/llamafactory/data/collator.py)
- [src/llamafactory/data/mm_plugin.py](src/llamafactory/data/mm_plugin.py)
- [src/llamafactory/data/template.py](src/llamafactory/data/template.py)
- [src/llamafactory/extras/constants.py](src/llamafactory/extras/constants.py)
- [src/llamafactory/extras/packages.py](src/llamafactory/extras/packages.py)
- [src/llamafactory/hparams/finetuning_args.py](src/llamafactory/hparams/finetuning_args.py)
- [src/llamafactory/hparams/generating_args.py](src/llamafactory/hparams/generating_args.py)
- [src/llamafactory/hparams/training_args.py](src/llamafactory/hparams/training_args.py)
- [src/llamafactory/model/adapter.py](src/llamafactory/model/adapter.py)
- [src/llamafactory/model/model_utils/attention.py](src/llamafactory/model/model_utils/attention.py)
- [src/llamafactory/model/model_utils/liger_kernel.py](src/llamafactory/model/model_utils/liger_kernel.py)
- [src/llamafactory/model/model_utils/misc.py](src/llamafactory/model/model_utils/misc.py)
- [src/llamafactory/model/model_utils/moe.py](src/llamafactory/model/model_utils/moe.py)
- [src/llamafactory/model/model_utils/quantization.py](src/llamafactory/model/model_utils/quantization.py)
- [src/llamafactory/model/model_utils/unsloth.py](src/llamafactory/model/model_utils/unsloth.py)
- [src/llamafactory/model/model_utils/visual.py](src/llamafactory/model/model_utils/visual.py)
- [src/llamafactory/train/callbacks.py](src/llamafactory/train/callbacks.py)
- [src/llamafactory/train/trainer_utils.py](src/llamafactory/train/trainer_utils.py)
- [src/llamafactory/train/tuner.py](src/llamafactory/train/tuner.py)
- [src/llamafactory/v1/config/training_args.py](src/llamafactory/v1/config/training_args.py)
- [src/llamafactory/v1/core/base_trainer.py](src/llamafactory/v1/core/base_trainer.py)
- [src/llamafactory/v1/core/utils/batching.py](src/llamafactory/v1/core/utils/batching.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/deepspeed.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/fsdp2.py)
- [src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py](src/llamafactory/v1/plugins/trainer_plugins/distributed/hub.py)
- [tests/data/test_mm_plugin.py](tests/data/test_mm_plugin.py)
- [tests/e2e/test_sglang.py](tests/e2e/test_sglang.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the LlamaFactory framework. It serves as a reference for onboarding engineers to understand how high-level machine learning concepts map to specific code entities.

## 1. Core Architecture Concepts

### V0 vs. V1 Architecture
LlamaFactory maintains two parallel architectures. **V0** is the stable, `transformers.Trainer`-based implementation. **V1** is an experimental, plugin-based architecture designed for higher performance and flexibility.
*   **V0 Entry Point:** `src/llamafactory/train/tuner.py` [src/llamafactory/train/tuner.py:28-31]()
*   **V1 Entry Point:** `src/llamafactory/v1/core/base_trainer.py` [src/llamafactory/v1/core/base_trainer.py:1-10]()
*   **Switch:** Controlled by the `USE_V1` environment variable.

### Training Stages
The framework categorizes training tasks into discrete "Stages," each mapped to specific data flows and loss functions.
*   **PT (Pre-Training):** Continuous pre-training on raw text.
*   **SFT (Supervised Fine-Tuning):** Instruction tuning using query-response pairs.
*   **RM (Reward Modeling):** Training a scalar reward model on preference data.
*   **PPO/DPO/KTO/ORPO:** Various Reinforcement Learning from Human Feedback (RLHF) or direct preference optimization algorithms.
*   **Code Pointer:** Defined in `TRAINING_STAGES` [src/llamafactory/extras/constants.py:108-115]().

## 2. Data Pipeline Terminology

### Template
A `Template` object manages the transformation of raw conversation history (messages) into model-specific token sequences, including system prompts, roles (User/Assistant), and special tokens (BOS/EOS).
*   **Implementation:** `src/llamafactory/data/template.py` [src/llamafactory/data/template.py:41-58]()
*   **Key Function:** `encode_oneturn` and `encode_multiturn` [src/llamafactory/data/template.py:60-86]().

### MMPlugin (Multi-Modal Plugin)
A system for handling non-text modalities (Image, Video, Audio). It manages token replacement (e.g., `<image>` placeholders) and interacts with `ProcessorMixin` to prepare vision/audio features.
*   **Base Class:** `BasePlugin` in `src/llamafactory/data/mm_plugin.py` [src/llamafactory/data/mm_plugin.py:188-190]().
*   **Supported Modalities:** Defined via `image_token`, `video_token`, and `audio_token` [src/llamafactory/data/mm_plugin.py:141-143]().

### Data Entity Relationship Diagram
This diagram illustrates how raw data is transformed into training-ready tensors.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["dataset_info.json"] -- "Defines" --> B["Raw Dataset (JSON/CSV)"]
        B -- "Parsed by" --> C["DataArguments"]
    end

    subgraph "Code Entity Space"
        C -- "Loads" --> D["get_template_and_fix_tokenizer"]
        D -- "Returns" --> E["Template Class"]
        E -- "Uses" --> F["MMPlugin"]
        F -- "Processes" --> G["MultiModalDataCollator"]
    end

    subgraph "Tensor Space"
        G -- "Outputs" --> H["input_ids"]
        G -- "Outputs" --> I["pixel_values / audio_features"]
        G -- "Outputs" --> J["position_ids (mRoPE)"]
    end
```
**Sources:** [src/llamafactory/extras/constants.py:37-48](), [src/llamafactory/data/template.py:41-58](), [src/llamafactory/data/collator.py:137-145]().

## 3. Model & Training Jargon

### Adapter Methods
Techniques for Parameter-Efficient Fine-Tuning (PEFT).
*   **LoRA (Low-Rank Adaptation):** Injecting trainable rank decomposition matrices.
*   **QLoRA:** LoRA applied to quantized (4-bit) base models.
*   **OFT (Orthogonal Fine-Tuning):** Adapting models via orthogonal transformations.
*   **Code Pointer:** `METHODS` and `PEFT_METHODS` [src/llamafactory/extras/constants.py:76-96]().

### mRoPE (Multimodal Rotary Positional Embedding)
A specialized positional encoding for models like Qwen2-VL that handle 2D (image) or 3D (video) spatial data by calculating grid-based RoPE indices.
*   **Supported Models:** `MROPE_MODELS` [src/llamafactory/extras/constants.py:80-92]().
*   **Logic:** Calculated in `_compute_rope_position_ids` within the collator [src/llamafactory/data/collator.py:160-175]().

### Value Head (v_head)
An auxiliary linear layer added on top of the language model to output a scalar value, primarily used in Reward Modeling (RM) and PPO.
*   **Weights Name:** `value_head.bin` [src/llamafactory/extras/constants.py:125-127]().
*   **Initialization:** Handled by `load_valuehead_params` [src/llamafactory/train/trainer_utils.py:40]().

## 4. Configuration & Infrastructure

### Argument Classes
LlamaFactory uses `HfArgumentParser` to manage configuration across five main categories:
1.  **ModelArguments:** Model paths, quantization settings, and adapter configs [src/llamafactory/hparams/parser.py:41]().
2.  **DataArguments:** Dataset names, preprocessing options, and template selection [src/llamafactory/hparams/parser.py:37]().
3.  **TrainingArguments:** Batch size, learning rate, and distributed training settings [src/llamafactory/hparams/parser.py:42]().
4.  **FinetuningArguments:** Specific algorithm parameters (LoRA rank, RLHF hyperparameters) [src/llamafactory/hparams/parser.py:39]().
5.  **GeneratingArguments:** Inference parameters (top_p, temperature) [src/llamafactory/hparams/parser.py:40]().

### Inference Engines
The framework supports multiple backends for chat and evaluation:
*   **HuggingFace (HF):** Standard transformers-based generation [src/llamafactory/extras/constants.py:139]().
*   **vLLM:** High-throughput serving using PagedAttention [src/llamafactory/chat/vllm_engine.py:46-54]().
*   **SGLang:** Optimized engine for complex prompting workflows [src/llamafactory/extras/constants.py:141]().

### Inference Flow Diagram
Mapping high-level "Chat" requests to internal engine entities.

```mermaid
graph LR
    subgraph "User Interface"
        UI["llamafactory-cli chat"] -- "Calls" --> CM["ChatModel"]
    end

    subgraph "Engine Orchestration"
        CM -- "Instantiates" --> BE["BaseEngine"]
        BE -- "Branch" --> VLLM["VllmEngine"]
        BE -- "Branch" --> HF["HfEngine"]
    end

    subgraph "Engine Components"
        VLLM -- "Loads" --> T["Tokenizer"]
        VLLM -- "Uses" --> TMP["Template"]
        VLLM -- "Initializes" --> AE["AsyncLLMEngine"]
        AE -- "Processes" --> LI["LoRARequest"]
    end
```
**Sources:** [src/llamafactory/chat/chat_model.py:1-10](), [src/llamafactory/chat/base_engine.py:30](), [src/llamafactory/chat/vllm_engine.py:46-110]().

## 5. Miscellaneous Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **DummyOptimizer** | A placeholder optimizer used when gradients are managed by external kernels (e.g., GaLore, APOLLO). | `src/llamafactory/train/trainer_utils.py:68-70` |
| **Liger Kernel** | A collection of Triton-based kernels for memory-efficient training of LLMs. | `src/llamafactory/model/model_utils/liger_kernel.py` |
| **CompositeModel** | A registry for multimodal models that identifies which sub-modules are projectors, vision towers, or language models. | `src/llamafactory/model/model_utils/visual.py:40-46` |
| **Ignore Index** | The label value (usually -100) used to mask specific tokens from loss calculation. | `src/llamafactory/extras/constants.py:50` |
| **Stop Words** | Tokens that signal the end of generation, defined per model template. | `src/llamafactory/data/template.py:50` |
| **Neat Packing** | An optimization in the data pipeline to pack multiple sequences into a single training sample without cross-contamination using attention masks. | `src/llamafactory/data/collator.py:93-133` |

**Sources:** [src/llamafactory/train/trainer_utils.py:68-86](), [src/llamafactory/model/model_utils/visual.py:40-65](), [src/llamafactory/extras/constants.py:50-130](), [src/llamafactory/data/collator.py:93-133]().