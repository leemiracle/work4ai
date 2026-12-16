# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VERSION](VERSION)
- [_quarto.yml](_quarto.yml)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [examples/llama-3/lora-1b.yml](examples/llama-3/lora-1b.yml)
- [examples/llama-3/qlora-1b.yml](examples/llama-3/qlora-1b.yml)
- [src/axolotl/__init__.py](src/axolotl/__init__.py)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/cli/test_cli_version.py](tests/cli/test_cli_version.py)
- [tests/e2e/multigpu/test_eval.py](tests/e2e/multigpu/test_eval.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to Axolotl, an open-source framework designed for efficient fine-tuning of large language models (LLMs). Axolotl streamlines the post-training pipeline—from dataset preparation and tokenization to distributed training, evaluation, and inference—using a declarative YAML configuration file. 

This is a parent page. For detailed guides on environment setup, installation options, and containerized deployments, refer to the child pages:
- **[Getting Started](#1.1)** — Quick start guide with basic installation, first training jobs, and the YAML config pattern.
- **[Installation](#1.2)** — Installation methods including `pip`, development setups, and optional dependencies like `flash-attn` and `deepspeed`.
- **[Docker & Containers](#1.3)** — Docker image hierarchies, SLURM integration, and serverless deployments.

Sources:
- [README.md:1-11]()
- [src/axolotl/train.py:1-45]()

## What is Axolotl?

Axolotl is a modular Python library and command-line interface (CLI) that supports a wide range of state-of-the-art training paradigms, hardware architectures, and memory-saving optimizations out of the box.

| Feature Category | Capabilities & Supported Methods | Code / Documentation Reference |
|-----------------|----------------------------------|--------------------------------|
| **Model Architectures** | Causal LMs, MoE models, Vision-Language Multimodal models (LLaMA, Mistral, Qwen, Gemma, etc.) | [src/axolotl/loaders/model.py:31-39]() |
| **Training Methods** | Supervised Fine-Tuning (SFT), LoRA, QLoRA, ReLoRA, DPO, IPO, KTO, ORPO, SimPO, GRPO, EBFT, DFT, EAFT | [src/axolotl/utils/schemas/config.py:83-195]() |
| **Optimizations** | Flash Attention, Liger Kernels, Cut Cross Entropy, SageAttention, Sample Packing (`MultipackBatchSampler`) | [src/axolotl/utils/trainer.py:28]() |
| **Distributed Runtime** | FSDP (v1/v2), DeepSpeed ZeRO (Stages 1-3), Tensor/Context/Expert Parallelism via DeviceMesh, Ray Train | [src/axolotl/loaders/model.py:30]() |
| **Quantization** | QAT (NVFP4), bitsandbytes 4/8-bit, TorchAO FP8, MoE expert quantization, Post-Training Quantization (PTQ) | [src/axolotl/loaders/model.py:34-36]() |

Sources:
- [README.md:31-60]()
- [src/axolotl/utils/schemas/config.py:83-195]()
- [src/axolotl/loaders/model.py:30-39]()

## System Architecture

Axolotl bridges human-readable YAML configurations to high-performance distributed execution engines through a structured subsystem hierarchy. 

```mermaid
graph TB
    subgraph CLI["CLI & Config Entrypoints"]
        DoCli["cli.train:do_cli"]
        NormalizeConfig["utils.config:normalize_config"]
    end
    
    subgraph Core["Core Orchestration"]
        SetupModelAndTokenizer["train:setup_model_and_tokenizer"]
        ModelLoader["loaders.model:ModelLoader"]
        PatchManager["loaders.patch_manager:PatchManager"]
        SetupTrainer["utils.trainer:setup_trainer"]
    end
    
    subgraph Data["Data & Prompt Pipeline"]
        LoadDatasets["common.datasets:load_datasets"]
        TokenStrategy["prompt_strategies:PromptTokenizingStrategy"]
        Multipack["utils.samplers:MultipackBatchSampler"]
    end
    
    subgraph Runtime["Distributed & Execution"]
        Accelerator["accelerate:Accelerator"]
        FSDP["torch.distributed.fsdp:FSDP"]
        DeepSpeed["transformers.integrations:is_deepspeed_zero3_enabled"]
    end
    
    DoCli --> NormalizeConfig
    NormalizeConfig --> SetupModelAndTokenizer
    SetupModelAndTokenizer --> ModelLoader
    ModelLoader --> PatchManager
    SetupModelAndTokenizer --> SetupTrainer
    
    DoCli --> LoadDatasets
    LoadDatasets --> TokenStrategy
    TokenStrategy --> Multipack
    
    SetupTrainer --> Accelerator
    Accelerator --> FSDP
    Accelerator --> DeepSpeed
```

**Architecture Overview:**
1. **CLI & Config Layer**: `cli.train:do_cli` reads the YAML input, while `utils.config:normalize_config` validates parameters and resolves device targets and dtypes [src/axolotl/utils/config/__init__.py:128-200]().
2. **Core Orchestration**: `train:setup_model_and_tokenizer` delegates instantiation to `loaders.model:ModelLoader`, which coordinates runtime monkey-patching via `loaders.patch_manager:PatchManager` [src/axolotl/loaders/model.py:83-84]().
3. **Data & Prompt Pipeline**: Datasets are processed through prompt strategies and grouped efficiently using `utils.samplers:MultipackBatchSampler` [src/axolotl/utils/trainer.py:28]().
4. **Distributed Runtime**: Execution is managed through Hugging Face `Accelerator`, supporting `FSDP`, DeepSpeed ZeRO, and Ray [src/axolotl/core/trainers/base.py:19]().

Sources:
- [src/axolotl/train.py:54-124]()
- [src/axolotl/loaders/model.py:83-84]()
- [src/axolotl/utils/config/__init__.py:128-200]()
- [src/axolotl/utils/trainer.py:28]()

## Core Training Workflow

The end-to-end execution flow from CLI invocation to model checkpointing follows a deterministic pipeline across core modules:

```mermaid
flowchart TD
    Start["CLI Command: axolotl train"] --> LoadConfig["utils.config:normalize_config"]
    LoadConfig --> InitPlugins["integrations.base:PluginManager"]
    InitPlugins --> LoadModel["train:setup_model_and_tokenizer"]
    
    subgraph Loading["Model & Patch Loading"]
        LoadModel --> ModelLoaderLoad["loaders.model:ModelLoader.load"]
        ModelLoaderLoad --> ApplyPatches["loaders.patch_manager:PatchManager.apply_pre_model_load_patches"]
    end
    
    ApplyPatches --> PrepData["common.datasets:load_datasets"]
    PrepData --> BuildTrainer["utils.trainer:setup_trainer"]
    BuildTrainer --> RunTrain["train:execute_training"]
    RunTrain --> SaveModel["PreTrainedModel:save_pretrained"]
```

**Key Execution Functions:**
- `setup_model_and_tokenizer`: Loads tokenizers, processors, and base models via `ModelLoader` [src/axolotl/train.py:54-124]().
- `PatchManager`: Applies pre- and post-load runtime monkey-patches for attention mechanisms, memory offloading, and kernel optimizations [src/axolotl/loaders/patch_manager.py:46-154]().
- `setup_trainer`: Instantiates customized training builders (such as `HFCausalTrainerBuilder` or `HFRLTrainerBuilder`) [src/axolotl/train.py:47]().
- `execute_training`: Manages the main training loop and gradient accumulation steps.

Sources:
- [src/axolotl/train.py:54-124]()
- [src/axolotl/loaders/patch_manager.py:46-154]()
- [src/axolotl/utils/trainer.py:43]()

## Configuration System

Axolotl relies on a Pydantic-backed YAML configuration schema (`AxolotlInputConfig`) that undergoes automated normalization and validation [src/axolotl/utils/schemas/config.py:196-217](). The configuration system automatically resolves hardware capabilities, handles precision settings (`bf16`/`fp16`/`tf32`), and infers dependent hyperparameters such as gradient accumulation steps [src/axolotl/utils/config/__init__.py:128-200]().

For detailed schema definitions, validation rules, and template files, see [Configuration System](#2).

Sources:
- [src/axolotl/utils/schemas/config.py:196-217]()
- [src/axolotl/utils/config/__init__.py:128-200]()

## CLI Interface

The command-line interface provides distinct subcommands for each phase of the fine-tuning lifecycle:
- `axolotl train`: Executes training runs using Accelerate, torchrun, or Python launchers [src/axolotl/cli/train.py:37]().
- `axolotl preprocess`: Tokenizes and caches datasets independently for rapid debugging [src/axolotl/cli/preprocess.py:29]().
- `axolotl merge-lora`: Merges PEFT adapters back into base model weights.
- `axolotl inference`: Launches interactive terminal or Gradio chat evaluations.
- `axolotl vllm-serve`: Serves models for online RLHF/EBFT training workflows.

For complete CLI options and usage patterns, see [CLI Interface](#7).

Sources:
- [src/axolotl/cli/train.py:37-91]()
- [src/axolotl/cli/preprocess.py:29-97]()

## Performance Optimizations

Axolotl integrates advanced speed and memory optimizations designed to scale model training across constrained hardware configurations:
- **Sample Packing**: Packs variable-length sequences into fixed-size tensors using `MultipackBatchSampler` to minimize padding waste [src/axolotl/core/trainers/base.py:168-201]().
- **Fused Kernels**: Built-in support for Liger kernels and Cut Cross Entropy to reduce VRAM footprint [README.md:38]().
- **Attention Backends**: Flash Attention (v2/v4), SageAttention, xFormers, and FlexAttention integration via `PatchManager` [src/axolotl/loaders/patch_manager.py:117-145]().
- **Gradient Checkpointing & Offloading**: Selective activation checkpointing and CPU/disk activation offloading [src/axolotl/core/trainers/base.py:37-46]().

For implementation details, see [Performance Optimizations](#5).

Sources:
- [src/axolotl/loaders/patch_manager.py:117-145]()
- [src/axolotl/core/trainers/base.py:37-201]()
- [README.md:38-50]()

## Child Pages

- **[Getting Started](#1.1)** — Quick start guide with basic installation and first training job examples, the YAML config pattern, and key CLI commands.
- **[Installation](#1.2)** — Installation methods including pip install, development setup, optional dependencies (`flash-attn`, `deepspeed`), and version management.
- **[Docker & Containers](#1.3)** — Docker image hierarchy, uv-based container setups, SLURM integration, and RunPod serverless deployment.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started.qmd](docs/getting-started.qmd)
- [docs/inference.qmd](docs/inference.qmd)
- [examples/llama-2/fft_optimized.yml](examples/llama-2/fft_optimized.yml)
- [examples/llama-2/lisa.yml](examples/llama-2/lisa.yml)
- [examples/llama-2/loftq.yml](examples/llama-2/loftq.yml)
- [examples/llama-2/lora.yml](examples/llama-2/lora.yml)
- [examples/llama-2/qlora.yml](examples/llama-2/qlora.yml)
- [examples/llama-2/relora.yml](examples/llama-2/relora.yml)
- [examples/mistral/config.yml](examples/mistral/config.yml)
- [examples/mistral/qlora.yml](examples/mistral/qlora.yml)
- [src/axolotl/cli/chat.py](src/axolotl/cli/chat.py)
- [src/axolotl/utils/callbacks/lisa.py](src/axolotl/utils/callbacks/lisa.py)
- [tests/cli/test_chat_repl.py](tests/cli/test_chat_repl.py)

</details>



This guide walks through running your first LLM fine-tuning job with Axolotl, from installation to a trained model. Axolotl is a unified framework for fine-tuning various AI models, supporting methods like SFT, LoRA, QLoRA, RLHF, and EBFT [README.md:9-10](), [docs/getting-started.qmd:12-16]().

Sources: `[README.md:9-10]`, `[docs/getting-started.qmd:12-16]()`

---

## Prerequisites

Before starting, ensure your environment meets these requirements:

| Requirement | Specification |
|------------|---------------|
| **GPU** | NVIDIA GPU (Ampere or newer recommended for `bf16` and Flash Attention) or AMD GPU [src/axolotl/utils/config/__init__.py:11-12]() |
| **Python** | Python ≥ 3.11 |
| **PyTorch** | PyTorch ≥ 2.4 (Recommended for modern kernels like SageAttention) [README.md:50-50]() |
| **OS** | Linux (Ubuntu recommended) or WSL2 |

Sources: `[src/axolotl/utils/config/__init__.py:8-15]`, `[README.md:32-60]()`

---

## Quick Installation

### Option 1: uv-first (Recommended)
Axolotl is `uv-first`, providing faster and more reliable dependency management [README.md:39]().

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install Axolotl
uv venv
source .venv/bin/activate
uv pip install --no-build-isolation axolotl[deepspeed]
```
Sources: `[README.md:39-39]()`

### Option 2: Docker (Recommended for Production)
Axolotl provides several Docker image variants, including `uv`-based images [README.md:39-39]().

```bash
# Run the latest main image with uv support
docker run --gpus '"all"' --rm -it --ipc=host axolotlai/axolotl-uv:main-latest
```

Sources: `[README.md:39-39]()`

---

## Your First Training Run

### Step 1: Fetch Example Configurations
You can fetch pre-configured YAML examples using the Axolotl CLI [docs/getting-started.qmd:19-22]():

```bash
axolotl fetch examples
```

Sources: `[docs/getting-started.qmd:19-22]()`

### Step 2: Examine a Configuration File
A typical LoRA fine-tuning config (e.g., `examples/llama-3/lora-1b.yml`) defines the base model, adapters, and datasets [examples/llama-2/lora.yml:1-27](), [docs/getting-started.qmd:37-49]():

```yaml
base_model: NousResearch/Llama-3.2-1B
load_in_8bit: true
adapter: lora
datasets:
  - path: teknium/GPT4-LLM-Cleaned
    type: alpaca
dataset_prepared_path: last_run_prepared
val_set_size: 0.1
output_dir: ./outputs/lora-out
```

**Key Training Toggles:**
- **LoRA:** Set `adapter: lora` and `load_in_8bit: true` [docs/getting-started.qmd:51-52]().
- **QLoRA:** Replace with `load_in_4bit: true` and `adapter: qlora` [docs/getting-started.qmd:55-55]().
- **Full Fine-Tuning:** Remove adapter lines and quantization settings [docs/getting-started.qmd:54-54]().

Sources: `[examples/llama-2/lora.yml:1-27]`, `[docs/getting-started.qmd:37-56]()`

### Step 3: Launch Training
Run the training job using the CLI [docs/getting-started.qmd:24-27]():

```bash
axolotl train examples/llama-3/lora-1b.yml
```

This command invokes `do_cli` in `axolotl.cli.train`, parsing the configuration and orchestrating the execution pipeline [src/axolotl/cli/train.py:92-139]().

Sources: `[docs/getting-started.qmd:24-27]`, `[src/axolotl/cli/train.py:92-139]()`

---

## Training Workflow Architecture

The following diagram maps the logical flow of a training job to the specific code entities responsible for each stage.

### Training Execution Flow

```mermaid
flowchart TD
    subgraph "CLI Entry"
        Entry["do_cli()<br/>(axolotl.cli.train)"]
    end

    subgraph "Configuration Processing"
        LoadCfg["load_cfg()<br/>(axolotl.cli.config)"]
        Normalize["normalize_config()<br/>(axolotl.utils.config)"]
        Resolve["resolve_dtype()<br/>(axolotl.utils.config)"]
    end

    subgraph "Data & Model Setup"
        PrepData["load_datasets()<br/>(axolotl.common.datasets)"]
        ModelSetup["setup_model_and_tokenizer()<br/>(axolotl.train)"]
        ModelLoad["ModelLoader.load()<br/>(axolotl.loaders.model)"]
    end

    subgraph "Execution"
        SetupTrainer["setup_trainer()<br/>(axolotl.utils.trainer)"]
        ExecTrain["execute_training()<br/>(axolotl.train)"]
        TrainLoop["Trainer.train()"]
    end

    Entry --> LoadCfg
    LoadCfg --> Normalize
    Normalize --> Resolve
    Resolve --> PrepData
    PrepData --> ModelSetup
    ModelSetup --> ModelLoad
    ModelLoad --> SetupTrainer
    SetupTrainer --> ExecTrain
    ExecTrain --> TrainLoop
```

Sources: `[src/axolotl/cli/train.py:92-139]`, `[src/axolotl/train.py:54-121]`, `[src/axolotl/utils/config/__init__.py:198-213]`, `[src/axolotl/utils/trainer.py:43-43]()`

---

## CLI Commands Overview

Axolotl provides a comprehensive set of commands for the model lifecycle [src/axolotl/cli/train.py:14-28]().

| Command | Purpose | Key Module |
|---------|---------|-------------------|
| `preprocess` | Tokenizes and caches datasets before training to avoid bottlenecks [src/axolotl/cli/preprocess.py:29-36](). | `axolotl.cli.preprocess` |
| `train` | Executes the fine-tuning process, including SFT and RLHF [src/axolotl/cli/train.py:37-46](). | `axolotl.cli.train` |
| `merge-lora` | Merges LoRA adapters into base model weights for deployment [docs/getting-started.qmd:159-167](). | `axolotl.cli.merge_lora` |
| `inference` | Runs interactive testing via CLI or Gradio [docs/getting-started.qmd:131-145](). | `axolotl.cli.inference` |
| `vllm-serve` | Starts a vLLM server for GRPO/EBFT training. | `axolotl.cli.vllm_serve` |

Sources: `[src/axolotl/cli/train.py:14-28]`, `[src/axolotl/cli/preprocess.py:29-36]`, `[docs/getting-started.qmd:131-167]()`

---

## Data Flow: From YAML to Trainer

This diagram illustrates how configuration values flow through the system to instantiate the training environment.

### Configuration and Model Data Flow

```mermaid
flowchart LR
    YAML["YAML Config File"]
    
    subgraph "Logic Entities"
        CfgObj["DictDefault<br/>(axolotl.utils.dict)"]
        Token["PreTrainedTokenizer<br/>(axolotl.loaders.load_tokenizer)"]
        Model["PreTrainedModel<br/>(axolotl.loaders.ModelLoader)"]
    end

    subgraph "Processors"
        Normalizer["normalize_config()<br/>(axolotl.utils.config)"]
        DtypeResolver["resolve_dtype()<br/>(axolotl.utils.config)"]
    end

    subgraph "Final Object"
        Trainer["Trainer Instance<br/>(axolotl.utils.trainer.setup_trainer)"]
    end

    YAML --> CfgObj
    CfgObj --> Normalizer
    Normalizer --> DtypeResolver
    DtypeResolver --> Model
    CfgObj --> Token
    Model --> Trainer
    Token --> Trainer
```

Sources: `[src/axolotl/train.py:54-121]`, `[src/axolotl/utils/config/__init__.py:155-197]`, `[src/axolotl/utils/trainer.py:43-43]()`

---

## Post-Training Tasks

### Testing Your Model
Run inference using the same config file to verify model behavior, pointing to the saved LoRA adapter directory [docs/getting-started.qmd:131-135]():

```bash
axolotl inference my_training.yml --lora-model-dir="./outputs/lora-out"
```

You can also launch an interactive Gradio web interface [docs/getting-started.qmd:139-145]():
```bash
axolotl inference my_training.yml --lora-model-dir="./outputs/lora-out" --gradio
```

### Preprocessing Large Datasets
For large datasets, use the `preprocess` command to pre-tokenize and cache data [docs/getting-started.qmd:147-157]():

```bash
axolotl preprocess my_training.yml
```

### Merging LoRA Weights
To merge LoRA weights back into the base model, execute [docs/getting-started.qmd:159-167]():

```bash
axolotl merge-lora my_training.yml --lora-model-dir="./outputs/lora-out"
```

Sources: `[docs/getting-started.qmd:131-167]()`

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/base.yml](.github/workflows/base.yml)
- [.github/workflows/docker-e2e.yml](.github/workflows/docker-e2e.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/multi-gpu-e2e.yml](.github/workflows/multi-gpu-e2e.yml)
- [.github/workflows/nightlies.yml](.github/workflows/nightlies.yml)
- [.github/workflows/precommit-autoupdate.yml](.github/workflows/precommit-autoupdate.yml)
- [.github/workflows/preview-docs.yml](.github/workflows/preview-docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/tests-nightly.yml](.github/workflows/tests-nightly.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [MANIFEST.in](MANIFEST.in)
- [docs/docker.qmd](docs/docker.qmd)
- [docs/installation.qmd](docs/installation.qmd)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the installation of Axolotl on your system, including system requirements, package manager setups (`uv` and `pip`), development environments, optional dependency extras, version management via `VERSION` and `pyproject.toml`, and post-installation verification. For running Axolotl inside containerized environments, refer to [docs/installation.qmd]() and the Docker documentation.

## Purpose and Scope

Axolotl supports multiple installation pathways depending on whether you are running production training workloads, contributing to the source code, or configuring specialized hardware platforms. This guide details how core dependencies are declared in `pyproject.toml`, how versioning is tied to the `VERSION` file, and how optional dependency groups are resolved.

Sources: [pyproject.toml:5-144](), [docs/installation.qmd:12-14]()

## System Requirements

Axolotl requires specific hardware and software dependencies for optimal operation:

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **GPU** | NVIDIA GPU (Ampere or newer) or AMD GPU | Required for `bf16`, `fp16`, and Flash Attention support [docs/installation.qmd:16-16]() |
| **Python** | ≥ 3.12 | Enforced via `pyproject.toml` [pyproject.toml:10-10](), [docs/installation.qmd:17-17]() |
| **PyTorch** | ≥ 2.13.0, < 2.15.0 | Core ML stack requirement [pyproject.toml:15-15](), [docs/installation.qmd:18-18]() |
| **CUDA** | 12.8 / 13.0 | Recommended for modern architectures and Blackwell GPUs [docs/installation.qmd:23-23]() |

Sources: [docs/installation.qmd:14-19](), [pyproject.toml:10-15]()

## Installation Methods Overview

The following decision flow illustrates the installation strategies available for setting up Axolotl.

```mermaid
flowchart TB
    Start["User wants to install Axolotl"]
    ChoiceMethod{"Installation Method?"}

    subgraph uv_install ["uv Installation (Recommended)"]
        UVInstall["curl -LsSf uv install"]
        UVBackend["export UV_TORCH_BACKEND=cu130"]
        UVPip["uv pip install --no-build-isolation axolotl[deepspeed]"]
    end

    subgraph pip_install ["pip Installation (Alternative)"]
        PipUpgrade["pip3 install -U packaging setuptools wheel ninja"]
        PipAxolotl["pip3 install --no-build-isolation axolotl[deepspeed]"]
    end

    subgraph dev_install ["Development Setup"]
        GitClone["git clone axolotl-ai-cloud/axolotl"]
        DevEnv["uv venv"]
        DevInstall["uv pip install --no-build-isolation -e '.[deepspeed]'"]
    end

    Verify["axolotl --help"]
    Success["Installation Complete"]

    Start --> ChoiceMethod
    ChoiceMethod -->|"uv"| UVInstall
    UVInstall --> UVBackend
    UVBackend --> UVPip
    UVPip --> Verify

    ChoiceMethod -->|"pip"| PipUpgrade
    PipUpgrade --> PipAxolotl
    PipAxolotl --> Verify

    ChoiceMethod -->|"Source"| GitClone
    GitClone --> DevEnv
    DevEnv --> DevInstall
    DevInstall --> Verify

    Verify --> Success
```

Sources: [docs/installation.qmd:28-61](), [docs/installation.qmd:150-169]()

### Using uv (Recommended)

`uv` is the preferred package manager for Axolotl due to its speed and reliable dependency resolution [docs/installation.qmd:30-30]().

```bash
# Install uv
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env

# Setup environment
export UV_TORCH_BACKEND=cu130  # or cu128
uv venv
source .venv/bin/activate

# Install Axolotl with optional extras
uv pip install --no-build-isolation axolotl[deepspeed]
```

Sources: [docs/installation.qmd:32-44]()

### Development Setup

For contributors or users requiring edge features from the repository:

```bash
git clone https://github.com/axolotl-ai-cloud/axolotl.git
cd axolotl

export UV_TORCH_BACKEND=cu130
uv venv
source .venv/bin/activate

# Install in editable mode with development extras
uv pip install --no-build-isolation -e '.[deepspeed]'
```

Sources: [docs/installation.qmd:50-61]()

## Dependency and Version Management

### VERSION and pyproject.toml Configuration

Axolotl manages package metadata and versioning via PEP 517 build standards. The version string is read dynamically from the `VERSION` file at the repository root by `setuptools` [pyproject.toml:2-7](), [pyproject.toml:202-203]().

```mermaid
graph TD
    subgraph config_space ["Configuration Space"]
        VFile["VERSION file"]
        PyProject["pyproject.toml"]
        DynamicSection["[tool.setuptools.dynamic]\nversion = { file = 'VERSION' }"]
    end

    subgraph build_space ["Build Engine"]
        Setuptools["setuptools.build_meta"]
        CLIEntry["[project.scripts]\naxolotl = axolotl.cli.main:main"]
    end

    VFile -->|"Read dynamically"| DynamicSection
    DynamicSection --> Setuptools
    PyProject --> Setuptools
    Setuptools --> CLIEntry
```

Sources: [pyproject.toml:1-7](), [pyproject.toml:167-168](), [pyproject.toml:202-203]()

### Optional Dependencies (Extras)

Axolotl defines a comprehensive list of optional feature extras in `pyproject.toml` under `[project.optional-dependencies]` [pyproject.toml:91-144]():

| Extra Key | Associated Packages | Purpose |
|-----------|---------------------|---------`|
| `deepspeed` | `deepspeed`, `deepspeed-kernels` | Distributed ZeRO training optimization [pyproject.toml:98-101]() |
| `vllm` | `vllm>=0.30.0` | High-throughput inference for GRPO/EBFT [pyproject.toml:130-132]() |
| `ray` | `ray[train]>=2.59.0` | Distributed training orchestration via Ray [pyproject.toml:127-129]() |
| `mamba-ssm` | `mamba-ssm==1.2.0.post1`, `causal_conv1d` | State-space model support [pyproject.toml:102-105]() |
| `optimizers` | `galore_torch`, `apollo-torch`, `lomo-optim`, `came_pytorch`, etc. | Advanced memory-efficient optimizers [pyproject.toml:118-126]() |
| `llmcompressor`| `llmcompressor>=0.10.0` | Quantization and sparse compression [pyproject.toml:133-135]() |
| `fla` | `flash-linear-attention`, `tilelang` | Linear attention backends [pyproject.toml:92-92]() |

Sources: [pyproject.toml:91-144]()

### Platform-Specific Constraints

To prevent installation failures on non-supported platforms, dependencies are conditioned using environment markers in `pyproject.toml` [pyproject.toml:79-88]():
- **Linux/WSL2 (`sys_platform != 'darwin'`):** Installs `bitsandbytes`, `triton`, `liger-kernel`, and `torchao` [pyproject.toml:80-84]().
- **Non-ARM64 (`platform_machine != 'aarch64'`):** Installs `xformers`, `torchao`, and `fla-core` [pyproject.toml:82-87]().

Sources: [pyproject.toml:79-89]()

## Verification and CLI Entry Points

Upon successful installation, the `axolotl` command-line console script is registered via `pyproject.toml` entry points, mapping to `axolotl.cli.main:main` [pyproject.toml:167-168]().

```bash
axolotl --help
```

Sources: [pyproject.toml:167-168](), [.github/workflows/tests.yml:140-142]()

---

# Page: Docker & Containers

# Docker & Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-e2e-jobs.yml](.github/workflows/docker-e2e-jobs.yml)
- [.github/workflows/gpu-label.yml](.github/workflows/gpu-label.yml)
- [.github/workflows/gpu-pr-gate.yml](.github/workflows/gpu-pr-gate.yml)
- [.github/workflows/multi-gpu-e2e-jobs.yml](.github/workflows/multi-gpu-e2e-jobs.yml)
- [.github/workflows/testmon-baseline.yml](.github/workflows/testmon-baseline.yml)
- [.github/workflows/testmon-cpu.yml](.github/workflows/testmon-cpu.yml)
- [.runpod/README.md](.runpod/README.md)
- [.runpod/src/config/config.yaml](.runpod/src/config/config.yaml)
- [cicd/Dockerfile-uv.jinja](cicd/Dockerfile-uv.jinja)
- [cicd/multigpu.py](cicd/multigpu.py)
- [cicd/single_gpu.py](cicd/single_gpu.py)
- [docker/Dockerfile-cloud-uv](docker/Dockerfile-cloud-uv)
- [docker/Dockerfile-uv](docker/Dockerfile-uv)
- [docker/Dockerfile-uv-base](docker/Dockerfile-uv-base)
- [examples/archived/stablelm-2/1.6b/fft.yml](examples/archived/stablelm-2/1.6b/fft.yml)
- [scripts/cloud-entrypoint.sh](scripts/cloud-entrypoint.sh)
- [scripts/cuda13_env.sh](scripts/cuda13_env.sh)
- [scripts/uv-entrypoint.sh](scripts/uv-entrypoint.sh)
- [src/axolotl/utils/cuda13.py](src/axolotl/utils/cuda13.py)
- [tests/e2e/multigpu/_cpu_ram_efficient_load_probe.py](tests/e2e/multigpu/_cpu_ram_efficient_load_probe.py)
- [tests/e2e/multigpu/test_fsdp2.py](tests/e2e/multigpu/test_fsdp2.py)
- [tests/e2e/test_streaming.py](tests/e2e/test_streaming.py)
- [tests/loaders/test_materialize_trainable_meta_params.py](tests/loaders/test_materialize_trainable_meta_params.py)
- [tests/utils/test_cuda13.py](tests/utils/test_cuda13.py)

</details>



This document explains Axolotl's Docker image hierarchy, build process, and usage patterns for containerized training environments. It covers the multi-stage image architecture, the transition to `uv`-based builds for performance, and specialized variants for cloud, CI/CD, and distributed training.

## Image Hierarchy

Axolotl utilizes a tiered Docker image hierarchy to optimize build times and support diverse hardware configurations. This architecture separates the heavy foundation (CUDA/PyTorch) from the application logic.

### Architecture Overview

```mermaid
graph TB
    subgraph "Tier 1: Base Foundation"
        BASE["docker/Dockerfile-uv-base<br/>(axolotlai/axolotl-base-uv)"]
    end
    
    subgraph "Tier 2: Application Layer"
        APP["docker/Dockerfile-uv<br/>(axolotlai/axolotl-uv)"]
    end
    
    subgraph "Tier 3: Deployment & Test Variants"
        CLOUD["docker/Dockerfile-cloud-uv<br/>(axolotlai/axolotl-cloud-uv)"]
        TESTS["cicd/Dockerfile-uv.jinja<br/>(Dynamic Test Images)"]
    end
    
    BASE --> APP
    APP --> CLOUD
    BASE --> TESTS
    
    subgraph "Code Entity Mapping"
        BASE_CODE["NVIDIA devel-ubuntu + uv + PyTorch (docker/Dockerfile-uv-base)"]
        APP_CODE["axolotl source + [deepspeed,optimizers,ray] (docker/Dockerfile-uv)"]
        CLOUD_CODE["Jupyter + SSH + scripts/cloud-entrypoint.sh (docker/Dockerfile-cloud-uv)"]
    end

    BASE -.-> BASE_CODE
    APP -.-> APP_CODE
    CLOUD -.-> CLOUD_CODE
```

**Sources:** [docker/Dockerfile-uv:1-3](), [docker/Dockerfile-cloud-uv:1-3](), [docker/Dockerfile-uv-base:8-51]()

### Tier 1: Base Images (`axolotl-base-uv`)
The base images provide the pre-compiled dependency foundation. They are built to avoid recompiling heavy packages like `causal-conv1d` or `mamba-ssm` on every code change.

*   **UV-Based Foundation**: Built using `docker/Dockerfile-uv-base`. It installs the `uv` package manager for high-speed dependency resolution [docker/Dockerfile-uv-base:27]().
*   **Virtual Environment**: It creates a relocatable virtual environment at `/workspace/axolotl-venv` [docker/Dockerfile-uv-base:35-37]().
*   **Hardware Targeting**: Uses `TORCH_CUDA_ARCH_LIST` to ensure kernels are compiled for architectures ranging from Pascal (7.0) to Blackwell and PTX [docker/Dockerfile-uv-base:16]().

**Sources:** [docker/Dockerfile-uv-base:8-51]()

### Tier 2: Application Images (`axolotl-uv`)
These images layer the Axolotl source code onto the base foundation.

*   **Editable Installation**: The source is copied and installed in editable mode (`-e .`) to allow runtime flexibility [docker/Dockerfile-uv:16-30]().
*   **Architecture-Specific Extras**: Logic inside the Dockerfile detects `arm64` vs `amd64`. It excludes `deepspeed` for `arm64` builds to maintain compatibility while standard builds include `deepspeed,optimizers,ray,fla,ringmaster` [docker/Dockerfile-uv:22-26]().
*   **Kernel Installation**: Runs `scripts/cutcrossentropy_install.py --uv` during the build process to integrate optimized cross-entropy kernels [docker/Dockerfile-uv:32]().

**Sources:** [docker/Dockerfile-uv:1-45]()

### Tier 3: Specialized Variants
*   **Cloud Images (`axolotl-cloud-uv`)**: Designed for providers like RunPod, Vast.ai, and Lambda. Built from `docker/Dockerfile-cloud-uv`, they include `jupyterlab`, `openssh-server`, and `scripts/cloud-entrypoint.sh` [docker/Dockerfile-cloud-uv:3-20]().
*   **Test Images**: CI/CD workflows utilize `cicd/Dockerfile-uv.jinja` to dynamically generate container images via `cicd/multigpu.py` and `cicd/single_gpu.py` for specific matrix combinations of Python and PyTorch [.github/workflows/multi-gpu-e2e-jobs.yml:79](), [cicd/multigpu.py:21]().

**Sources:** [docker/Dockerfile-cloud-uv:1-33](), [cicd/Dockerfile-uv.jinja:1-40](), [cicd/multigpu.py:20-53]()

## Implementation Details

### Build Logic & Dependencies
Axolotl relies on `uv` across all Docker workflows to optimize dependency installation and caching.

| Feature | Implementation |
| :--- | :--- |
| **Package Manager** | `uv` (Astral) replaces standard `pip` for rapid parallel dependency resolution [docker/Dockerfile-uv-base:27]() |
| **Base Image** | `nvidia/cuda:$CUDA_VERSION-cudnn$CUDNN_VERSION-devel-ubuntu$UBUNTU_VERSION` [docker/Dockerfile-uv-base:8]() |
| **Python Support** | Configurable via `PYTHON_VERSION` (supporting Python 3.12 through 3.14) [docker/Dockerfile-uv-base:11]() |
| **PyTorch Support** | Targets PyTorch versions with backend indexes (`TORCH_BACKEND`, `TORCH_INDEX_URL`) [docker/Dockerfile-uv-base:12-15]() |

**Sources:** [docker/Dockerfile-uv-base:1-51](), [docker/Dockerfile-uv:1-45]()

### Cloud Entrypoint & Environment Setup
The `scripts/cloud-entrypoint.sh` script manages the transition from a generic container to a fully configured training node.

```mermaid
sequenceDiagram
    participant OS as Container OS
    participant EP as scripts/cloud-entrypoint.sh
    participant ENV as /etc/rp_environment
    participant SVC as Services (sshd/jupyter)

    EP->>OS: Source cuda13_env.sh (if CUDA 13 present)
    EP->>ENV: Export HF_*, CUDA_*, NCCL_*, RUNPOD_* variables
    EP->>OS: add_keys_to_authorized (Injects PUBLIC_KEY or SSH_KEY)
    EP->>SVC: Start ssh service (Port 22 or $SSH_PORT)
    EP->>SVC: Start jupyter lab (Port 8888)
    EP->>OS: Symlink /workspace/data/axolotl-artifacts to outputs/
    EP->>OS: exec "$@" (Execute CMD/Training)
```

**Sources:** [scripts/cloud-entrypoint.sh:1-99]()

## CI/CD Pipeline

The Docker build process is automated via GitHub Actions, integrating with Modal runners for distributed GPU testing [.github/workflows/multi-gpu-e2e-jobs.yml:53]().

### Multi-GPU E2E Testing
Axolotl uses `cicd/multigpu.py` and `cicd/single_gpu.py` to run end-to-end tests on Modal GPU runners. The pipeline renders `cicd/Dockerfile-uv.jinja` using Jinja2 with the required `BASE_TAG`, `CUDA`, and `PYTORCH_VERSION` parameters [.github/workflows/multi-gpu-e2e-jobs.yml:79](), [cicd/multigpu.py:16-53]().

### Nightly Upstream Builds
Workflows build images against the `main` branches of Hugging Face ecosystem libraries (`transformers`, `peft`, `accelerate`, `trl`, `datasets`) to ensure upstream compatibility when `NIGHTLY_BUILD=true` [cicd/Dockerfile-uv.jinja:32-40]().

**Sources:** [cicd/multigpu.py:1-163](), [cicd/Dockerfile-uv.jinja:1-53](), [.github/workflows/multi-gpu-e2e-jobs.yml:1-87]()

## Container Usage for Training

### Recommended Execution Flags
When deploying Axolotl containers in production or custom clusters, the following flags ensure runtime stability:

*   **Shared Memory**: `--shm-size 10g` or higher is required for inter-process communication during multi-GPU NCCL broadcasts.
*   **Memory Locking**: `--ulimit memlock=-1` prevents memory swapping and page faults under heavy GPU workloads.
*   **IPC Mode**: `--ipc=host` enables efficient host-level IPC sharing for DeepSpeed and FSDP setups.

### SLURM Integration
For managed HPC clusters using SLURM, `scripts/cloud-entrypoint.sh` checks for an initialization script at `SLURM_INIT` (defaulting to `/slurm-init.sh`) and executes it prior to starting the primary command [scripts/cloud-entrypoint.sh:90-96]().

### RunPod Serverless & Cloud
The `axolotl-cloud-uv` images are pre-configured for RunPod and serverless nodes. They persist runtime environment variables by writing matching environment patterns into `/etc/rp_environment`, which is sourced in `~/.bashrc` to ensure variables like `HF_TOKEN` and `WANDB_API_KEY` remain active across terminal sessions and SSH logins [docker/Dockerfile-cloud-uv:1-33](), [scripts/cloud-entrypoint.sh:4-12]().

**Sources:** [docker/Dockerfile-cloud-uv:1-33](), [scripts/cloud-entrypoint.sh:1-99]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/dict.py](src/axolotl/utils/dict.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/test_dict.py](tests/test_dict.py)

</details>



## Purpose and Scope

This document describes Axolotl's YAML-based configuration system, which controls all aspects of model training, evaluation, and inference. The configuration system provides schema validation, normalization, and plugin integration capabilities to ensure consistent and correct training setups.

For information about specific configuration fields and their meanings, see [Configuration Schema](#2.1). For details on how configurations are validated and normalized, see [Validation & Normalization](#2.2). For practical examples, see [Example Configurations](#2.3).

Sources: [src/axolotl/utils/schemas/config.py:188-217](), [src/axolotl/utils/config/__init__.py:128-199]()

## Overview

Axolotl uses a centralized configuration system built on Pydantic schemas and Python dictionaries. The configuration flows from YAML files through multiple processing stages before being used to initialize models, datasets, and trainers.

### Configuration Flow: YAML to Runtime

```mermaid
graph LR
    YAML["YAMLConfigfile"]
    CLI["CLIArguments"]
    LoadCfg["load_cfg()"]
    DictDefault["DictDefault"]
    Pydantic["AxolotlInputConfig"]
    Normalize["normalize_config()"]
    Validate["validate_config()"]
    Plugin["PluginManager"]
    Final["NormalizedConfig"]
    
    YAML --> LoadCfg
    CLI --> LoadCfg
    LoadCfg --> DictDefault
    DictDefault --> Plugin
    Plugin --> Pydantic
    Pydantic --> Validate
    Validate --> Normalize
    Normalize --> Final
```

Sources: [src/axolotl/utils/schemas/config.py:188-217](), [src/axolotl/utils/config/__init__.py:128-199]()

## Configuration Loading and Initialization

The configuration loading process begins with parsing YAML files and command-line arguments via `load_cfg`, then proceeds through several transformation stages.

### DictDefault Wrapper

Configurations are stored in a `DictDefault` object [src/axolotl/utils/dict.py:1-50](), which provides nested dictionary access with default value support. This allows safe access to configuration values without explicit existence checks, which is critical for the framework's dynamic patching system.

```mermaid
graph TD
    YAMLFile["YAMLFile"]
    Parser["load_cfg()"]
    DictInstance["DictDefault"]
    Access["cfg.field"]
    
    YAMLFile --> Parser
    Parser --> DictInstance
    DictInstance --> Access
    
    subgraph "KeyFeatures"
        Nested["NestedAccess"]
        Defaults["DefaultValues"]
        ToDict["to_dict()"]
    end
    
    Access --> Nested
    Access --> Defaults
    Access --> ToDict
```

Sources: [src/axolotl/utils/dict.py:1-50](), [src/axolotl/utils/config/__init__.py:1-42]()

### Device and Dtype Resolution

Axolotl determines the appropriate hardware device and data type based on availability and configuration. The system checks for CUDA, MPS (Apple Silicon), and NPU (Huawei Ascend) support via `choose_device` and `resolve_dtype` [src/axolotl/utils/config/__init__.py:128-199]().

### Device & Dtype Resolution Logic

```mermaid
graph TD
    ChooseDevice["choose_device()"]
    CheckCUDA{"CUDAAvailable"}
    CheckMPS{"MPSAvailable"}
    CheckNPU{"NPUAvailable"}
    
    SetCUDA["cuda_device"]
    SetMPS["mps_device"]
    SetNPU["npu_device"]
    SetCPU["cpu_device"]
    
    DeviceMap["SetDeviceMap"]
    
    ChooseDevice --> CheckCUDA
    CheckCUDA -->|Yes| SetCUDA
    CheckCUDA -->|No| CheckMPS
    CheckMPS -->|Yes| SetMPS
    CheckMPS -->|No| CheckNPU
    CheckNPU -->|Yes| SetNPU
    CheckNPU -->|No| SetCPU
    
    SetCUDA --> DeviceMap
    SetMPS --> DeviceMap
    SetNPU --> DeviceMap
    SetCPU --> DeviceMap
```

Sources: [src/axolotl/utils/config/__init__.py:128-199]()

## Pydantic Schema Architecture

Axolotl uses Pydantic v2 for schema definition and validation. The main configuration schema is `AxolotlInputConfig`, which inherits from multiple mixin classes to organize configuration fields by domain [src/axolotl/utils/schemas/config.py:188-217]().

### AxolotlInputConfig Inheritance Hierarchy

```mermaid
graph TD
    BaseModel["BaseModel"]
    
    ModelInputConfig["ModelInputConfig"]
    ModelOutputConfig["ModelOutputConfig"]
    LoraConfig["LoraConfig"]
    ReLoRAConfig["ReLoRAConfig"]
    HyperparametersConfig["HyperparametersConfig"]
    WandbConfig["WandbConfig"]
    MultiModalConfig["MultiModalConfig"]
    ValidationMixin["ValidationMixin"]
    
    AxInputConfig["AxolotlInputConfig"]
    
    BaseModel --> ModelInputConfig
    BaseModel --> ModelOutputConfig
    BaseModel --> LoraConfig
    BaseModel --> ReLoRAConfig
    BaseModel --> HyperparametersConfig
    BaseModel --> WandbConfig
    BaseModel --> MultiModalConfig
    BaseModel --> ValidationMixin
    
    ModelInputConfig --> AxInputConfig
    ModelOutputConfig --> AxInputConfig
    LoraConfig --> AxInputConfig
    ReLoRAConfig --> AxInputConfig
    HyperparametersConfig --> AxInputConfig
    WandbConfig --> AxInputConfig
    MultiModalConfig --> AxInputConfig
    ValidationMixin --> AxInputConfig
```

Sources: [src/axolotl/utils/schemas/config.py:188-217]()

## Validation System

Axolotl implements extensive validation through Pydantic validators and custom validation mixins (`ValidationMixin`) to catch hardware and configuration mismatches early [src/axolotl/utils/schemas/validation.py:1-100](). 

For details on validation rules, device checks, and normalization routines, see [Validation & Normalization](#2.2).

Sources: [src/axolotl/utils/schemas/validation.py:1-100]()

## Plugin Integration

The configuration system supports plugins that can extend or modify the configuration schema. The `PluginManager` handles the registration and lifecycle of these extensions, merging configuration via `merge_input_args` [src/axolotl/utils/config/__init__.py:17-17]().

Sources: [src/axolotl/utils/config/__init__.py:17-17](), [src/axolotl/loaders/model.py:46-56]()

## Configuration Usage Patterns

### In Model Loading & Patching

The `ModelLoader` class receives the configuration and orchestrates model initialization. It uses a `PatchManager` to apply runtime fixes (monkey patches) based on the config [src/axolotl/loaders/patch_manager.py:46-145]().

Sources: [src/axolotl/loaders/model.py:31-75](), [src/axolotl/loaders/patch_manager.py:46-145]()

---

For details on specific schema fields, see [Configuration Schema](#2.1).
For the validation and normalization process, see [Validation & Normalization](#2.2).
For practical YAML examples, see [Example Configurations](#2.3).

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/optimizations.qmd](docs/optimizations.qmd)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [examples/voxtral/voxtral-mini-audio-qlora.yml](examples/voxtral/voxtral-mini-audio-qlora.yml)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/integrations/liger/README.md](src/axolotl/integrations/liger/README.md)
- [src/axolotl/integrations/liger/__init__.py](src/axolotl/integrations/liger/__init__.py)
- [src/axolotl/integrations/liger/args.py](src/axolotl/integrations/liger/args.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/loaders/processor.py](src/axolotl/loaders/processor.py)
- [src/axolotl/loaders/tokenizer.py](src/axolotl/loaders/tokenizer.py)
- [src/axolotl/prompt_strategies/_synthetic.py](src/axolotl/prompt_strategies/_synthetic.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/mistral/mistral3_processor.py](src/axolotl/utils/mistral/mistral3_processor.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/datasets.py](src/axolotl/utils/schemas/datasets.py)
- [src/axolotl/utils/schemas/model.py](src/axolotl/utils/schemas/model.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/prompt_strategies/test_synthetic.py](tests/prompt_strategies/test_synthetic.py)
- [tests/test_dataset_weight.py](tests/test_dataset_weight.py)
- [tests/test_model_support_callsites.py](tests/test_model_support_callsites.py)
- [tests/test_revision_parameter.py](tests/test_revision_parameter.py)
- [tests/utils/test_mistral3_processor.py](tests/utils/test_mistral3_processor.py)

</details>



## Overview and Scope

This page documents the Pydantic-based configuration schema that validates and structures YAML configuration files for Axolotl training. The complete input schema is defined by `AxolotlInputConfig` and its parent model classes in `src/axolotl/utils/schemas/config.py`, providing strong typing, validation rules, default resolution, and environment normalization.

Sources:
- [src/axolotl/utils/schemas/config.py:1-217]()

---

## Schema Architecture and Code Mapping

Axolotl uses a multiple-inheritance pattern in Pydantic to compose configuration domains into a single unified object. The mapping between conceptual configuration domains and their underlying code entities is illustrated below.

### Conceptual Domain to Code Entity Mapping

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModelSettings["Model and Tokenizer Paths"]
        TrainingParams["Hyperparameters and Optimizers"]
        DatasetDefs["Dataset Sources and Formatting"]
        RLSettings["RL Objectives and TRL Configs"]
    end
    
    subgraph "CodeEntitySpace"
        ModelInputConfig["ModelInputConfig\nsrc/axolotl/utils/schemas/model.py"]
        HyperparametersConfig["HyperparametersConfig\nsrc/axolotl/utils/schemas/training.py"]
        DatasetConfig["DatasetConfig classes\nsrc/axolotl/utils/schemas/datasets.py"]
        AxolotlInputConfig["AxolotlInputConfig\nsrc/axolotl/utils/schemas/config.py"]
    end
    
    ModelSettings --> ModelInputConfig
    TrainingParams --> HyperparametersConfig
    DatasetDefs --> DatasetConfig
    RLSettings --> AxolotlInputConfig
    
    ModelInputConfig --> AxolotlInputConfig
    HyperparametersConfig --> AxolotlInputConfig
    DatasetConfig --> AxolotlInputConfig
```

Sources:
- [src/axolotl/utils/schemas/config.py:196-217]()
- [src/axolotl/utils/schemas/model.py:1-138]()
- [src/axolotl/utils/schemas/training.py:1-80]()
- [src/axolotl/utils/schemas/datasets.py:1-100]()

---

## Configuration Processing and Validation Flow

Configuration processing passes through raw dictionary loading, fallback resolution for inherited defaults, Pydantic field/model validation, and device/dtype resolution routines.

### Processing and Validation Pipeline

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        YAMLInput["YAML Configuration File"]
    end
    
    subgraph "CodeEntitySpace"
        YAMLInput --> LoadRaw["load_cfg()\nsrc/axolotl/utils/config/__init__.py"]
        LoadRaw --> Fallback["_model_with_inherited_default_fallback()\nsrc/axolotl/utils/config/__init__.py"]
        Fallback --> PydanticParse["AxolotlInputConfig.model_validate()\nsrc/axolotl/utils/schemas/config.py"]
        PydanticParse --> Validators["ValidationMixin & Validators\nsrc/axolotl/utils/schemas/validation.py"]
        Validators --> DeviceDtype["choose_device() & resolve_dtype()\nsrc/axolotl/utils/config/__init__.py"]
        DeviceDtype --> ValidConfig["Validated AxolotlInputConfig"]
    end
```

Sources:
- [src/axolotl/utils/config/__init__.py:97-199]()
- [src/axolotl/utils/schemas/validation.py:1-100]()

---

## Configuration Categories and Available Fields

The configuration schema organizes settings into clear functional categories.

| Category | Primary Pydantic Class | Key Fields |
|----------|------------------------|------------|
| **Model & Tokenizer** | `ModelInputConfig`, `SpecialTokensConfig` | `base_model`, `base_model_config`, `tokenizer_config`, `tokenizer_type`, `trust_remote_code` |
| **Output & Hub** | `ModelOutputConfig`, `ExportConfig` | `output_dir`, `hub_model_id`, `hub_strategy`, `save_safetensors` |
| **Hyperparameters** | `HyperparametersConfig`, `JaggedLRConfig` | `num_epochs`, `max_steps`, `micro_batch_size`, `gradient_accumulation_steps`, `learning_rate`, `optimizer` |
| **PEFT Adapters** | `LoraConfig`, `MixLoraConfig`, `ReLoRAConfig` | `adapter`, `lora_r`, `lora_alpha`, `lora_target_modules`, `relora`, `mixlora` |
| **RL & Preference** | `TRLConfig`, `EBFTConfig` | `rl` (`RLType`), `trl`, `ebft` |
| **Datasets** | `DatasetConfig` and dataset subclasses | `datasets`, `dataset_configs`, `train_on_inputs`, `sample_packing`, `max_seq_length` |
| **Multimodal** | `MultiModalConfig` | `vision_tower`, `image_size`, `image_resize_algorithm` |

Sources:
- [src/axolotl/utils/schemas/config.py:188-217]()
- [src/axolotl/utils/schemas/model.py:1-100]()
- [src/axolotl/utils/schemas/training.py:1-50]()

---

## Reinforcement Learning (RL) Types and Options

The `rl` configuration property accepts values defined by the `RLType` enumeration, which dictates the optimization objective and trainer construction path.

| RL Type Value | Corresponding Strategy / Trainer | Key Supporting Fields |
|---------------|----------------------------------|----------------------|
| `dpo` | Direct Preference Optimization | `trl.beta`, `dpo_loss_type`, `dpo_use_logits_to_keep` |
| `ipo` | Identity Preference Optimization | `trl.beta`, `dpo_loss_type: ipo` |
| `kto` | Kahneman-Tversky Optimization | `trl.beta`, `remove_unused_columns: false` |
| `orpo` | Odds Ratio Preference Optimization | `orpo_alpha`, single-stage preference objective |
| `simpo` | Simple Preference Optimization | Reference-free TRL CPOTrainer integration |
| `grpo` | Group Relative Policy Optimization | vLLM generation integration, `reward_funcs`, async replay |
| `ebft` | Energy-Based Fine-Tuning | `ebft:` block (`EBFTConfig`), feature extraction layers |

Sources:
- [src/axolotl/utils/schemas/enums.py:1-50]()
- [src/axolotl/utils/schemas/config.py:83-195]()

---

## Attention Backends and Parallelism Options

### Attention Backends
Axolotl supports multiple attention implementations through boolean configuration flags or specialized attention strings:
- Flash Attention (`flash_attention`)
- xFormers (`xformers_attention`)
- Scaled Dot Product (`sdp_attention`)
- FlexAttention (`flex_attention`)
- SageAttention (`sage_attention`)
- Eager Attention (`eager_attention`)

### Parallelism Options
Parallelism and distributed training parameters are validated via `DistributedParallelMixin` and related configuration schemas:
- `tensor_parallel_size`: Tensor parallelism degree.
- `dp_shard_size`: Data parallel sharding size (FSDP2).
- `context_parallel_size`: Context parallelism (Ulysses / Ring attention).
- `fsdp` / `fsdp_config`: Fully Sharded Data Parallel configuration (`FSDPConfig`).
- DeepSpeed integration flags and configuration references.

Sources:
- [src/axolotl/utils/schemas/config.py:40-75]()
- [src/axolotl/utils/schemas/fsdp.py:1-50]()

---

## Dataset Schemas

Dataset inputs are defined as lists of typed dataset configuration objects inheriting from base dataset schemas.

| Dataset Class | Purpose | Key Fields |
|---------------|---------|------------|
| `DatasetConfig` | Base dataset specification | `path`, `type`, `split`, `field`, `ds_type` |
| `SFTDataset` | Supervised Fine-Tuning datasets | `train_on_inputs`, `roles_to_train`, prompt formatting |
| `DPODataset` | Preference pairs for DPO/IPO | `chosen_field`, `rejected_field` |
| `KTODataset` | Unpaired binary feedback for KTO | `completion_field`, `label_field` |
| `PretrainingDataset` | Raw text streaming datasets | Streaming parameters, block sizes |
| `SyntheticDataset` | Generated or dynamic dataset entries | Strategy mappings |

Sources:
- [src/axolotl/utils/schemas/datasets.py:1-120]()

---

# Page: Validation & Normalization

# Validation & Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [examples/llama-3/3b-fp8-fsdp2.yaml](examples/llama-3/3b-fp8-fsdp2.yaml)
- [examples/qwen2/adamw-pretrain-fsdp2.yaml](examples/qwen2/adamw-pretrain-fsdp2.yaml)
- [examples/qwen2/muon-pretrain-fsdp2.yaml](examples/qwen2/muon-pretrain-fsdp2.yaml)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/fsdp.py](src/axolotl/utils/schemas/fsdp.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/test_normalize_config.py](tests/test_normalize_config.py)
- [tests/test_train.py](tests/test_train.py)
- [tests/test_validation_dataset.py](tests/test_validation_dataset.py)
- [tests/utils/schemas/validation/test_fsdp.py](tests/utils/schemas/validation/test_fsdp.py)

</details>



This page explains how Axolotl validates and normalizes configuration before training begins. Validation ensures configuration values are valid and compatible, while normalization derives additional settings and resolves device/dtype configurations.

For information about the configuration schema structure itself, see [Configuration Schema](2.1). For example configurations, see [Example Configurations](2.3).

## Overview

Configuration processing in Axolotl follows a two-stage pipeline:

1.  **Validation**: Pydantic-based validation checks field types, cross-field constraints, and configuration compatibility via the `ValidationMixin` [src/axolotl/utils/schemas/config.py:74-76](), [src/axolotl/utils/schemas/config.py:196-217]().
2.  **Normalization**: Post-validation processing via `normalize_config` that derives additional settings, resolves device mappings, and computes training hyperparameters [src/axolotl/utils/config/__init__.py:128-200]().

This separation ensures that invalid configurations are caught early while allowing normalization to make intelligent decisions based on the validated inputs.

Sources: [src/axolotl/utils/schemas/config.py:74-217](), [src/axolotl/utils/config/__init__.py:128-200]()

## Validation Architecture

### ValidationMixin Structure

The `ValidationMixin` class provides validation logic for `AxolotlInputConfig` through composition of specialized validation mixins:

```mermaid
graph TB
    subgraph "Natural Language Space"
        ConfigInput["User Configuration File"]
        Rules["Business Logic Rules"]
    end

    subgraph "Code Entity Space"
        AxolotlInputConfig["class AxolotlInputConfig"]
        ValidationMixin["class ValidationMixin"]
        
        DatasetValidation["DatasetValidationMixin"]
        AttentionValidation["AttentionValidationMixin"]
        TrainingValidation["TrainingValidationMixin"]
        LoRAValidation["LoRAValidationMixin"]
        
        AxolotlInputConfig --> ValidationMixin
        ValidationMixin --> DatasetValidation
        ValidationMixin --> AttentionValidation
        ValidationMixin --> TrainingValidation
        ValidationMixin --> LoRAValidation
        
        DatasetValidation --> dv_field["@field_validator"]
        DatasetValidation --> dv_model["@model_validator"]
        
        AttentionValidation --> av_field["@field_validator"]
        AttentionValidation --> av_model["@model_validator"]
    end

    ConfigInput --> AxolotlInputConfig
    Rules --> ValidationMixin
```

Sources: [src/axolotl/utils/schemas/config.py:74-217](), [src/axolotl/utils/schemas/validation.py:1-2613]()

### Validation Categories

| Category | Mixin Class | Responsibilities |
| :--- | :--- | :--- |
| Dataset | `DatasetValidationMixin` | Dataset requirement, eval/test compatibility, sample packing settings [src/axolotl/utils/schemas/validation.py:1-2613]() |
| Attention | `AttentionValidationMixin` | Attention mechanism compatibility (flash, xformers, sdp, flex, sage) [src/axolotl/utils/schemas/validation.py:1-2613]() |
| Training | `TrainingValidationMixin` | Batch size calculations, warmup settings, save/eval strategies [src/axolotl/utils/schemas/validation.py:1-2613]() |
| LoRA | `LoRAValidationMixin` | Adapter configuration, frozen parameters, LoRA kernel compatibility [src/axolotl/utils/schemas/validation.py:1-2613]() |

Sources: [src/axolotl/utils/schemas/validation.py:1-2613]()

### Validator Types

Axolotl utilizes Pydantic's validation decorators to enforce schema integrity:

**Field Validators** (`@field_validator`): Validate individual fields, such as checking default seeds or formatting constraints [src/axolotl/utils/schemas/validation.py:11-15]().

**Model Validators** (`@model_validator`): Validate relationships between multiple fields, such as ensuring mutual exclusivity among specialized attention backends or validating dataset fields [src/axolotl/utils/schemas/validation.py:11-15]().

Sources: [src/axolotl/utils/schemas/validation.py:11-15]()

## Common Validation Patterns

### Dataset Validation Flow

```mermaid
flowchart TD
    Start["User YAML Config"] --> Check1["check_dataset_or_pretraining_dataset"]
    Check1 -->|Missing both| Error1["ValueError: either datasets or pretraining_dataset is required"]
    Check1 -->|Has one| Check2["check_val_w_test_datasets"]
    
    Check2 -->|Both val_set_size & test_datasets| Error2["ValueError: non-zero val_set_size should not be used with test_datasets"]
    Check2 -->|No conflict| Check3["check_eval_packing"]
    
    Check3 -->|sample_packing & eval_table_size| Error3["ValueError: eval_table_size not supported with sample_packing"]
    
    Check3 -->|No conflict| Success["Validation passes"]
```

**Key Dataset Validations:**
*   **Requirement Check**: Ensures at least one data source (`datasets` or `pretraining_dataset`) is defined [src/axolotl/utils/schemas/validation.py:1-2613]().
*   **Exclusivity**: Prevents mixing automatic validation splits (`val_set_size`) with explicit test datasets [src/axolotl/utils/schemas/validation.py:1-2613]().
*   **Packing Compatibility**: Ensures evaluation settings are adjusted correctly when `sample_packing` is enabled [src/axolotl/utils/schemas/validation.py:1-2613]().

Sources: [src/axolotl/utils/schemas/validation.py:1-2613]()

### Attention Mechanism Validation

Axolotl enforces that only one specialized attention mechanism is active to prevent conflicting monkey patches [src/axolotl/utils/schemas/validation.py:1-2613]().

| Field | Validator | Logic |
| :--- | :--- | :--- |
| `xformers_attention` | `check_attention_fields` | Mutually exclusive checks across attention backends |
| `sdp_attention` | `check_attention_fields` | Mutually exclusive with Flash/Flex/Sage |
| `flash_attention` | `check_attention_fields` | Checked against other attention implementations |
| `flex_attention` | `check_attention_fields` | Checked against other attention implementations |
| `sage_attention` | `check_attention_fields` | Checked against other attention implementations |

Sources: [src/axolotl/utils/schemas/validation.py:1-2613]()

## Normalization Process

The normalization routines resolve hardware-specific and derived training parameters.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Hardware["GPU / NPU / MPS Hardware"]
        Precision["Training Precision (FP16/BF16)"]
    end

    subgraph "Code Entity Space"
        NC["normalize_config"]
        CD["choose_device"]
        RD["resolve_dtype"]
        
        NC --> CD
        NC --> RD
        NC --> Derived["Calculate Derived Values"]
        
        CD -->|"sets"| cfg_device["cfg.device"]
        CD -->|"sets"| cfg_device_map["cfg.device_map"]
        RD -->|"sets"| cfg_torch_dtype["cfg.torch_dtype"]
        Derived -->|"sets"| cfg_gas["cfg.gradient_accumulation_steps"]
    end

    Hardware --> CD
    Precision --> RD
```

Sources: [src/axolotl/utils/config/__init__.py:128-200]()

### Device Selection (`choose_device`)

The `choose_device` utility determines the execution environment [src/axolotl/utils/config/__init__.py:128-161]():
1.  **CUDA**: Detects NVIDIA GPUs (`cuda:local_rank`) [src/axolotl/utils/config/__init__.py:130-132]().
2.  **MPS**: Detects Apple Silicon (`mps`) [src/axolotl/utils/config/__init__.py:134-135]().
3.  **NPU**: Detects Huawei Ascend NPUs (`npu:local_rank`) [src/axolotl/utils/config/__init__.py:137-138]().
4.  **Device Map**: 
    *   If `world_size == 1`, defaults to `"auto"` for automatic layer distribution [src/axolotl/utils/config/__init__.py:145-146]().
    *   If `world_size > 1`, pins to the current rank's device [src/axolotl/utils/config/__init__.py:147-153]().
    *   If Accelerate launcher environment variables (`ACCELERATE_USE_*`) are present, `device_map` is cleared to `None` to let Accelerate manage layer placement [src/axolotl/utils/config/__init__.py:157-160]().

Sources: [src/axolotl/utils/config/__init__.py:128-161]()

### Dtype Resolution (`resolve_dtype`)

This function resolves the `torch_dtype` based on hardware support and user configuration [src/axolotl/utils/config/__init__.py:162-200]():
*   **Auto-BF16**: If `bf16: auto` and not using Ray, Axolotl checks `is_torch_bf16_gpu_available()` to determine support [src/axolotl/utils/config/__init__.py:163-171]().
*   **MPS Handling**: If using MPS, it disables 8-bit loading and enforces FP16/BF16 rules [src/axolotl/utils/config/__init__.py:178-183]().
*   **Precision Priority**: Resolves to `torch.bfloat16`, `torch.float16`, or `torch.float32` depending on flags (`bf16`, `fp16`, `load_in_8bit`) [src/axolotl/utils/config/__init__.py:193-199]().

Sources: [src/axolotl/utils/config/__init__.py:162-200]()

## Integration with Patching & Model Support

Once normalized and validated, configuration flags drive model loading and patching stages via `PatchManager` and model support registries [src/axolotl/loaders/patch_manager.py:46-64](). Pre-config and pre-load hooks inspect the validated configuration to determine which model architectures, tokenizers, and custom attention kernels to apply.

Sources: [src/axolotl/loaders/patch_manager.py:46-64](), [src/axolotl/utils/schemas/config.py:74-217]()

---

# Page: Example Configurations

# Example Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gemma2/qlora.yml](examples/gemma2/qlora.yml)
- [examples/gemma4-unified/12b-text-lora.yaml](examples/gemma4-unified/12b-text-lora.yaml)
- [examples/gemma4-unified/12b-vision-lora.yaml](examples/gemma4-unified/12b-vision-lora.yaml)
- [examples/gemma4/26b-a4b-moe-bnb-lora.yaml](examples/gemma4/26b-a4b-moe-bnb-lora.yaml)
- [examples/gemma4/26b-a4b-moe-nvfp4-lora.yaml](examples/gemma4/26b-a4b-moe-nvfp4-lora.yaml)
- [examples/gemma4/26b-a4b-moe-qlora.yaml](examples/gemma4/26b-a4b-moe-qlora.yaml)
- [examples/gemma4/31b-lora-fsdp.yaml](examples/gemma4/31b-lora-fsdp.yaml)
- [examples/gemma4/31b-qlora.yaml](examples/gemma4/31b-qlora.yaml)
- [examples/gemma4/README.md](examples/gemma4/README.md)
- [examples/gemma4/e2b-vision-lora.yaml](examples/gemma4/e2b-vision-lora.yaml)
- [examples/gpt-oss/README.md](examples/gpt-oss/README.md)
- [examples/gpt-oss/gpt-oss-120b-fft-fsdp2-offload.yaml](examples/gpt-oss/gpt-oss-120b-fft-fsdp2-offload.yaml)
- [examples/gpt-oss/gpt-oss-20b-fft-deepspeed-zero3.yaml](examples/gpt-oss/gpt-oss-20b-fft-deepspeed-zero3.yaml)
- [examples/gpt-oss/gpt-oss-20b-fft-fsdp2-offload.yaml](examples/gpt-oss/gpt-oss-20b-fft-fsdp2-offload.yaml)
- [examples/gpt-oss/gpt-oss-20b-fft-fsdp2.yaml](examples/gpt-oss/gpt-oss-20b-fft-fsdp2.yaml)
- [examples/gpt-oss/gpt-oss-20b-sft-lora-singlegpu.yaml](examples/gpt-oss/gpt-oss-20b-sft-lora-singlegpu.yaml)
- [examples/gpt-oss/gpt-oss-safeguard-20b-sft-lora-singlegpu.yaml](examples/gpt-oss/gpt-oss-safeguard-20b-sft-lora-singlegpu.yaml)
- [examples/llama-3/README.md](examples/llama-3/README.md)
- [examples/llama-3/fft-8b.yaml](examples/llama-3/fft-8b.yaml)
- [examples/llama-3/instruct-dpo-lora-8b.yml](examples/llama-3/instruct-dpo-lora-8b.yml)
- [examples/llama-3/instruct-lora-8b.yml](examples/llama-3/instruct-lora-8b.yml)
- [examples/llama-3/lora-8b.yml](examples/llama-3/lora-8b.yml)
- [examples/llama-3/qlora.yml](examples/llama-3/qlora.yml)
- [examples/qwen3.5/122b-a10b-moe-qlora-fsdp.yaml](examples/qwen3.5/122b-a10b-moe-qlora-fsdp.yaml)
- [examples/qwen3.5/122b-a10b-moe-qlora.yaml](examples/qwen3.5/122b-a10b-moe-qlora.yaml)
- [examples/qwen3.5/27b-qlora-fsdp.yaml](examples/qwen3.5/27b-qlora-fsdp.yaml)
- [examples/qwen3.5/27b-qlora.yaml](examples/qwen3.5/27b-qlora.yaml)
- [examples/qwen3.5/35b-a3b-moe-qlora-fsdp.yaml](examples/qwen3.5/35b-a3b-moe-qlora-fsdp.yaml)
- [examples/qwen3.5/35b-a3b-moe-qlora.yaml](examples/qwen3.5/35b-a3b-moe-qlora.yaml)
- [examples/qwen3.5/9b-lora-vision.yaml](examples/qwen3.5/9b-lora-vision.yaml)
- [examples/qwen3.5/README.md](examples/qwen3.5/README.md)

</details>



This page provides a comprehensive guide to common configuration examples for training and fine-tuning language models using Axolotl. It covers diverse model families (Llama 3, OpenAI GPT-OSS, Qwen 3.5, Gemma 4), training paradigms (Supervised Fine-Tuning, LoRA, QLoRA, Full Fine-Tuning with FSDP2, DPO preference training), multimodal processors, and Mixture of Experts (MoE) architectures.

---

## 1. Configuration Structure & Execution Flow

Axolotl uses declarative YAML configurations to orchestrate the entire training lifecycle. These configuration files map user-facing training parameters directly to underlying Hugging Face Transformers, PEFT, TRL, and custom Axolotl execution modules.

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        YAML["YAML Configuration File"]
        Model["Base Model Definition"]
        Dataset["Dataset Path & Type"]
        Adapter["Adapter / PEFT Method"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Config["AxolotlInputConfig"]
        Loader["ModelLoader"]
        Strategy["PromptTokenizingStrategy"]
        Builder["HFCausalTrainerBuilder"]
        Trainer["transformers.Trainer"]
    end

    YAML --> Config
    Model --> Loader
    Dataset --> Strategy
    Adapter --> Builder
    Config --> Loader
    Loader --> Trainer
    Strategy --> Trainer
    Builder --> Trainer
```

Sources: [examples/llama-3/lora-8b.yml:1-32](), [examples/llama-3/instruct-dpo-lora-8b.yml:1-33]()

---

## 2. Parameter-Efficient Fine-Tuning (PEFT)

### LoRA & QLoRA Configurations
Parameter-Efficient Fine-Tuning methods such as LoRA and QLoRA allow training large base models under restricted VRAM constraints by freezing base weights and injecting trainable low-rank adapters (`lora_r`, `lora_alpha`).

| Configuration Key | LoRA (8-bit) | QLoRA (4-bit) |
|-------------------|--------------|---------------|
| `load_in_8bit` | `true` | `false` |
| `load_in_4bit` | `false` | `true` |
| `adapter` | `lora` | `qlora` |
| `optimizer` | `adamw_bnb_8bit` | `adamw_torch_8bit` |

**Example: Llama 3 8B LoRA (`examples/llama-3/lora-8b.yml`)**
```yaml
base_model: NousResearch/Meta-Llama-3-8B
model_type: LlamaForCausalLM
tokenizer_type: AutoTokenizer

load_in_8bit: true
load_in_4bit: false

datasets:
  - path: mhenrichsen/alpaca_2k_test
    type: alpaca

adapter: lora
lora_r: 32
lora_alpha: 16
lora_dropout: 0.05
lora_target_linear: true
lora_modules_to_save:
  - embed_tokens
  - lm_head
```

Sources: [examples/llama-3/lora-8b.yml:1-32]()

---

## 3. Full Fine-Tuning & Advanced FSDP2

For full fine-tuning (FFT) of massive models (e.g., OpenAI GPT-OSS 20B/120B or Qwen 3.5 27B), Axolotl integrates Fully Sharded Data Parallel version 2 (`fsdp_version: 2`) alongside activation offloading and quantization config loaders.

### OpenAI GPT-OSS FSDP2 Offload Configuration
The following configuration illustrates sharded state dict checkpointing, activation offloading, and experimental GPU memory protection (`experimental_skip_move_to_device`) for the OpenAI GPT-OSS 20B model [examples/gpt-oss/gpt-oss-20b-fft-fsdp2-offload.yaml:1-69]():

```yaml
base_model: openai/gpt-oss-20b
use_kernels: true
model_quantization_config: Mxfp4Config
model_quantization_config_kwargs:
  dequantize: true

plugins:
  - axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin

experimental_skip_move_to_device: true  # prevent OOM by NOT putting model to GPU before sharding

datasets:
  - path: HuggingFaceH4/Multilingual-Thinking
    type: chat_template
    field_thinking: thinking
    template_thinking_key: thinking

sequence_len: 4096
sample_packing: true

optimizer: adamw_torch_fused
lr_scheduler: constant_with_warmup
learning_rate: 2e-5

bf16: true
tf32: true
gradient_checkpointing: true
activation_offloading: true

fsdp_version: 2
fsdp_config:
  offload_params: true
  state_dict_type: SHARDED_STATE_DICT
  auto_wrap_policy: TRANSFORMER_BASED_WRAP
  transformer_layer_cls_to_wrap: GptOssDecoderLayer
  reshard_after_forward: true
```

Sources: [examples/gpt-oss/gpt-oss-20b-fft-fsdp2-offload.yaml:1-69]()

---

## 4. Preference Training (RLHF / DPO)

Axolotl supports preference optimization methods (such as DPO, KTO, ORPO, GRPO) via TRL integration [examples/llama-3/instruct-dpo-lora-8b.yml:1-33](). Preference configs require designating `chosen` and `rejected` fields within conversation-formatted datasets.

**Example: Llama 3 8B Instruct DPO LoRA (`examples/llama-3/instruct-dpo-lora-8b.yml`)**
```yaml
base_model: meta-llama/Meta-Llama-3-8B-Instruct
chat_template: llama3
rl: dpo

datasets:
  - path: fozziethebeat/alpaca_messages_2k_dpo_test
    type: chat_template.default
    field_messages: conversation
    field_chosen: chosen
    field_rejected: rejected
    message_property_mappings:
      role: role
      content: content

adapter: lora
lora_r: 32
lora_alpha: 16
lora_target_linear: true
```

Sources: [examples/llama-3/instruct-dpo-lora-8b.yml:1-33]()

---

## 5. Mixture of Experts (MoE) & Advanced Architectures

MoE models require specialized handling because routed experts often consist of 3D parameter tensors (`nn.Parameter`) instead of standard `nn.Linear` layers. Axolotl uses `lora_target_parameters` alongside `use_scattermoe` to target these weights efficiently [examples/gemma4/26b-a4b-moe-qlora.yaml:1-64]().

```mermaid
flowchart TD
    subgraph "MoE Architecture"
        Input["Token Input"] --> Router["Router / Gate Layer"]
        Router --> Expert1["Routed Expert 1 (3D Tensor)"]
        Router --> Expert2["Routed Expert 2 (3D Tensor)"]
        Shared["Dense Shared MLP"] --> Output["Layer Output"]
        Expert1 --> Output
        Expert2 --> Output
    end

    subgraph "Axolotl Target Configuration"
        TargetParams["lora_target_parameters: mlp.experts.gate_up_proj"] --> Expert1
        TargetModules["lora_target_modules: gate_proj, up_proj"] --> Shared
        Scatter["use_scattermoe: true"] --> Router
    end
```

### Gemma 4 MoE QLoRA Configuration Sample
```yaml
base_model: google/gemma-4-26B-A4B
plugins:
  - axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin
  - axolotl.integrations.kernels.KernelsPlugin
  - axolotl.integrations.liger.LigerPlugin
use_kernels: true
use_scattermoe: true
experts_implementation: scattermoe

load_in_4bit: true
quantize_moe_experts: true
adapter: qlora
lora_r: 16
lora_alpha: 32

lora_target_parameters:
  - experts.gate_up_proj
  - experts.down_proj

lora_mlp_kernel: true
lora_qkv_kernel: true
```

Sources: [examples/gemma4/26b-a4b-moe-qlora.yaml:1-64]()

---

## 6. Multimodal & Hybrid Attention Models

Multimodal vision-language models (such as Qwen 3.5 and Gemma 4) combine visual encoders with text decoders and often employ hybrid attention mechanisms (e.g., sliding-window attention combined with global attention or Gated DeltaNet linear attention) [examples/qwen3.5/README.md:1-50](), [examples/gemma4/README.md:1-35]().

### Qwen 3.5 Gated DeltaNet Linear Attention Targeting
When training Qwen 3.5 models that interleave standard attention with Gated DeltaNet linear attention, target modules must explicitly reference the linear attention projections [examples/qwen3.5/README.md:38-48]():

```yaml
lora_target_modules:
  - q_proj
  - k_proj
  - v_proj
  - o_proj
  - linear_attn.in_proj_qkv
  - linear_attn.in_proj_z
  - linear_attn.out_proj
```

Sources: [examples/qwen3.5/README.md:38-48](), [examples/gemma4/README.md:1-35]()

---

## 7. Optimization Features Summary

Axolotl configurations can mix and match various optimization plugins and execution flags to maximize hardware utilization:

| Optimization Feature | YAML Configuration Key | Technical Impact |
|----------------------|------------------------|------------------|
| **Flash Attention** | `attn_implementation: flash_attention_2` | Speeds up self-attention and reduces memory footprint via fused kernels. |
| **Sample Packing** | `sample_packing: true` | Concatenates multiple short sequences up to `sequence_len` to avoid padding waste. |
| **Cut Cross Entropy** | `plugins: [axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin]` | Fuses cross-entropy loss computation to save substantial VRAM in the final projection layer. |
| **Liger Kernels** | `liger_rms_norm: true`, `liger_glu_activation: true` | Applies optimized Triton kernels for RMSNorm, SwiGLU, and RoPE. |
| **Activation Offloading** | `activation_offloading: true` | Offloads activation checkpoints to CPU memory during training passes. |

Sources: [examples/gemma4/31b-qlora.yaml:3-10](), [examples/gemma4/31b-qlora.yaml:57-61]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)

</details>



## Purpose and Scope

This page documents the complete training lifecycle from configuration loading through model persistence. The training pipeline orchestrates configuration validation, environment setup, dataset preparation, model loading, trainer construction, training execution, and checkpoint management.

As a parent page, this section provides a high-level overview of the end-to-end execution flow. For detailed technical implementations, refer to the child pages covering each major stage:
- Training orchestration and execution: [Training Orchestration](#3.1)
- Model loading, device mapping, and patching: [Model Loading & Patching](#3.2)
- Dataset preprocessing, tokenization, and caching: [Dataset Preparation](#3.3)
- Trainer setup and builder design patterns: [Trainer Setup & Builders](#3.4)
- LoRA, QLoRA, and PEFT fine-tuning strategies: [PEFT & LoRA Fine-tuning](#3.5)
- Preference learning and RLHF methods: [RLHF & Preference Training](#3.6)
- Periodic merging and optimizer resets: [ReLoRA Training](#3.7)
- Vision-Language and Multimodal support: [Multimodal & Vision-Language Models](#3.8)
- Energy-Based Fine-Tuning and advanced RL: [EBFT & Advanced RL Training](#3.9)
- Diffusion Language Model workflows: [Diffusion Language Models](#3.10)

Sources: [src/axolotl/train.py:1-124](), [src/axolotl/cli/train.py:1-90]()

---

## High-Level Training Flow

The training pipeline executes coordinated phases managed by `do_train` in `src/axolotl/cli/train.py` and `train()` in [src/axolotl/train.py](). 

**Training Pipeline Phases**

```mermaid
graph TD
    subgraph "Phase 1: Configuration"
    [CLI_ENTRY] --> [LOAD_CFG]
    [LOAD_CFG] --> [NORMALIZE_CFG]
    end

    subgraph "Phase 2: Environment"
    [NORMALIZE_CFG] --> [PREP_ENV]
    [PREP_ENV] --> [INIT_DIST]
    end
    
    subgraph "Phase 3: Data"
    [INIT_DIST] --> [LOAD_DS]
    [LOAD_DS] --> [PREP_DS]
    end
    
    subgraph "Phase 4: Model"
    [PREP_DS] --> [SETUP_MODEL]
    [SETUP_MODEL] --> [PATCH_MANAGER]
    end
    
    subgraph "Phase 5: Orchestration"
    [PATCH_MANAGER] --> [SETUP_TRAINER]
    [SETUP_TRAINER] --> [REGISTER_CALLBACKS]
    end
    
    subgraph "Phase 6: Execution"
    [REGISTER_CALLBACKS] --> [EXECUTE_TRAINING]
    [EXECUTE_TRAINING] --> [SAVE_MODEL]
    end

    [CLI_ENTRY]["axolotl train config.yml"]
    [LOAD_CFG]["load_cfg()"]
    [NORMALIZE_CFG]["normalize_config()<br/>src/axolotl/utils/config/__init__.py"]
    [PREP_ENV]["prepare_optim_env()<br/>src/axolotl/utils/trainer.py"]
    [INIT_DIST]["init_distributed_state()"]
    [LOAD_DS]["load_datasets() / load_preference_datasets()"]
    [PREP_DS]["prepare_datasets()"]
    [SETUP_MODEL]["setup_model_and_tokenizer()<br/>src/axolotl/train.py"]
    [PATCH_MANAGER]["PatchManager.apply_patches()<br/>src/axolotl/loaders/patch_manager.py"]
    [SETUP_TRAINER]["setup_trainer()<br/>src/axolotl/utils/trainer.py"]
    [REGISTER_CALLBACKS]["get_callbacks()"]
    [EXECUTE_TRAINING]["execute_training()<br/>trainer.train()"]
    [SAVE_MODEL]["save_trained_model()"]
```

Sources: [src/axolotl/train.py:54-121](), [src/axolotl/utils/config/__init__.py:198-238](), [src/axolotl/utils/trainer.py:23-25](), [src/axolotl/cli/train.py:37-90]()

**Phase Responsibilities**

| Phase | Entry Function | Output | Key Operations |
|-------|---------------|--------|----------------|
| Configuration | `load_cfg()` | `DictDefault` | Parse YAML, apply CLI overrides, validate schema via `AxolotlInputConfig` |
| Environment Setup | `prepare_optim_env()` | Env Vars | Set FSDP/DeepSpeed/parallelism environment variables |
| Dataset Loading | `load_datasets()` | `TrainDatasetMeta` | Load from sources, tokenize, filter, pack, cache |
| Model Loading | `setup_model_and_tokenizer()` | `PreTrainedModel` | Load model via `ModelLoader`, apply patches, load adapters |
| Trainer Building | `setup_trainer()` | `AxolotlTrainer` | Construct trainer, configure optimizer, register callbacks |
| Training | `execute_training()` | Trained model | Execute training loop, save checkpoints, run evaluation |

Sources: [src/axolotl/train.py:54-121](), [src/axolotl/utils/config/__init__.py:198-238](), [src/axolotl/utils/trainer.py:23-25](), [src/axolotl/cli/train.py:37-90]()

---

## Configuration to Code Entities

The pipeline bridges user-facing configuration YAML files and command-line overrides into strongly typed internal structures and execution routines.

**CLI Configuration Space to Code Entity Space**

```mermaid
graph LR
    subgraph "Natural Language / CLI Space"
    [YAML_FILE]
    [CLI_OVERRIDE]
    end

    subgraph "Code Entity Space"
    [DICT_DEFAULT]
    [INPUT_CONFIG]
    [NORM_FUNC]
    end

    [YAML_FILE]["config.yml"] --> [DICT_DEFAULT]
    [CLI_OVERRIDE]["--learning_rate 2e-5"] --> [DICT_DEFAULT]
    [DICT_DEFAULT]["DictDefault<br/>(Raw Dictionary)"] --> [INPUT_CONFIG]
    [INPUT_CONFIG]["AxolotlInputConfig<br/>(src/axolotl/utils/schemas/config.py)"] --> [NORM_FUNC]
    [NORM_FUNC]["normalize_config()<br/>(src/axolotl/utils/config/__init__.py)"]
```

Sources: [src/axolotl/cli/__init__.py:1-11](), [src/axolotl/utils/config/__init__.py:198-238](), [src/axolotl/utils/schemas/config.py:188-208]()

---

## Training Pipeline Stages & Child Page Mapping

Each stage of the training pipeline delegates to specialized modules and builders. Below is an overview of the component areas, linking directly to their respective child documentation.

### 3.1 Training Orchestration
Coordinates the high-level loop (`do_train`), environment configuration, signal handling (`SIGINT` graceful saves), execution hooks, checkpoint persistence, and post-training quantization conversion.
- For details, see [Training Orchestration](#3.1).

Sources: [src/axolotl/train.py:157-216](), [src/axolotl/cli/train.py:37-90]()

### 3.2 Model Loading & Patching
Managed via `ModelLoader` and `PatchManager`, this stage handles pre/post model load monkeypatches, attention mechanism swapping (FlashAttention, xFormers, SDP), device map resolution, quantized weight loading (bitsandbytes, torchao), and PEFT adapter injection.
- For details, see [Model Loading & Patching](#3.2).

Sources: [src/axolotl/loaders/model.py:72-201](), [src/axolotl/loaders/patch_manager.py:46-160]()

### 3.3 Dataset Preparation
Processes raw data sources through tokenization, prompt formatting, length filtering (`filter_sequences_by_length()`), masking (`IGNORE_TOKEN_ID`), and batch/sample packing (`MultipackBatchSampler`) with `FileLockLoader` ensuring distributed safety.
- For details, see [Dataset Preparation](#3.3).

Sources: [src/axolotl/utils/trainer.py:101-215](), [src/axolotl/core/trainers/base.py:168-202]()

### 3.4 Trainer Setup & Builders
Constructs trainers using `TrainerBuilderBase`, `HFCausalTrainerBuilder`, and `HFRLTrainerBuilder`. Handles data collator selection, custom optimizer configuration, loss scaling (`weighted_cross_entropy()`), and callback aggregation.
- For details, see [Trainer Setup & Builders](#3.4).

Sources: [src/axolotl/core/builders/base.py:56-184](), [src/axolotl/core/trainers/base.py:101-167]()

### 3.5 PEFT & LoRA Fine-tuning
Configures Parameter-Efficient Fine-Tuning parameters (`LoraConfig`), adapter loading, LoRA optimizations (DoRA, rsLoRA, LoRA+), MixLoRA router integration, and the `merge-lora` workflow.
- For details, see [PEFT & LoRA Fine-tuning](#3.5).

Sources: [src/axolotl/loaders/adapter.py:1-60](), [src/axolotl/utils/schemas/peft.py:1-40]()

### 3.6 RLHF & Preference Training
Integrates TRL for preference optimization methods including DPO, IPO, KTO, ORPO, GRPO, and SIMPO. Configures reward modelling, vLLM acceleration for GRPO rollouts, and preference chat template strategies.
- For details, see [RLHF & Preference Training](#3.6).

Sources: [src/axolotl/train.py:126-164](), [src/axolotl/core/trainers/grpo/trainer.py:1-50]()

### 3.7 ReLoRA Training
Implements the ReLoRA training procedure via `ReLoRACallback`, managing periodic adapter merging, base weight updates, and optimizer state resets.
- For details, see [ReLoRA Training](#3.7).

Sources: [src/axolotl/monkeypatch/relora.py:1-50]()

### 3.8 Multimodal & Vision-Language Models
Handles multimodal processor loading (`load_processor()`), support for diverse VLM architectures (Image-Text-To-Text), and specialized vision-language data collators and assistant-only loss masking.
- For details, see [Multimodal & Vision-Language Models](#3.8).

Sources: [src/axolotl/train.py:75-79](), [src/axolotl/loaders/processor.py:1-40]()

### 3.9 EBFT & Advanced RL Training
Supports Energy-Based Fine-Tuning (`EBFTConfig`), asynchronous GRPO trainers (`AsyncGRPOTrainer`), NeMo Gym integration for reinforcement learning environments, and remote training APIs.
- For details, see [EBFT & Advanced RL Training](#3.9).

Sources: [src/axolotl/utils/schemas/config.py:83-195](), [src/axolotl/core/trainers/ebft/trainer.py:1-40]()

### 3.10 Diffusion Language Models
Enables diffusion-based language model training via the diffusion plugin, `diffusion_decision` dataset readers, sequence grouping, prepared caches, and dedicated diffusion examples.
- For details, see [Diffusion Language Models](#3.10).

Sources: [src/axolotl/utils/schemas/diffusion.py:1-30]()

---

## Task to Trainer Builder Mapping

Different training tasks and objectives instantiate distinct trainer builder classes to assemble the underlying `AxolotlTrainer` or TRL trainer instance.

**Training Task to Builder Mapping**

```mermaid
graph TD
    subgraph "Task Space"
    [SFT_TASK]
    [RL_TASK]
    [EBFT_TASK]
    end

    subgraph "Builder Entity Space"
    [CAUSAL_BUILDER]
    [RL_BUILDER]
    [TRAINER_INSTANCE]
    end

    [SFT_TASK]["Supervised Fine-Tuning (SFT)"] --> [CAUSAL_BUILDER]
    [RL_TASK]["Preference Learning (DPO/GRPO)"] --> [RL_BUILDER]
    [EBFT_TASK]["Energy-Based FT (EBFT)"] --> [RL_BUILDER]
    
    [CAUSAL_BUILDER]["HFCausalTrainerBuilder<br/>(src/axolotl/core/builders/causal.py)"] --> [TRAINER_INSTANCE]
    [RL_BUILDER]["HFRLTrainerBuilder<br/>(src/axolotl/core/builders/rl.py)"] --> [TRAINER_INSTANCE]
    [TRAINER_INSTANCE]["AxolotlTrainer<br/>(src/axolotl/core/trainers/base.py)"]
```

Sources: [src/axolotl/core/builders/base.py:56-112](), [src/axolotl/train.py:46-48]()

---

# Page: Training Orchestration

# Training Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/dataset-formats/stepwise_supervised.qmd](docs/dataset-formats/stepwise_supervised.qmd)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [examples/phi/phi3-ft.yml](examples/phi/phi3-ft.yml)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/callbacks/__init__.py](src/axolotl/utils/callbacks/__init__.py)
- [src/axolotl/utils/callbacks/perplexity.py](src/axolotl/utils/callbacks/perplexity.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/environment.py](src/axolotl/utils/environment.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/e2e/test_process_reward_model_smollm2.py](tests/e2e/test_process_reward_model_smollm2.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/test_perplexity.py](tests/test_perplexity.py)

</details>



## Purpose and Scope

This page documents the **training orchestration layer** in Axolotl, which coordinates the end-to-end training lifecycle from configuration parsing and environment setup to dataset preparation, trainer execution, model saving, and post-training Quantization-Aware Training (QAT) conversion. The orchestration logic resides primarily in `src/axolotl/train.py` and `src/axolotl/utils/trainer.py`.

The orchestration subsystem is responsible for:
- Configuring hardware environments, device selection (`choose_device`), and precision resolution (`resolve_dtype`).
- Instantiating models, tokenizers, processors, and reference models via `ModelLoader` and `PatchManager`.
- Constructing customized trainers through `setup_trainer` and the builder hierarchy (`HFCausalTrainerBuilder`, `HFRLTrainerBuilder`).
- Executing the training loop via `execute_training` with hardware-specific context managers.
- Saving trained checkpoints across distributed paradigms (FSDP, DeepSpeed, ZeRO-3) and executing post-training QAT conversions.

---

## Training Orchestration Flow

The training orchestration follows a structured multi-stage pipeline. The primary entry point is the `train` function in `src/axolotl/train.py`, which accepts a validated configuration and dataset metadata.

### Natural Language to Code Entity Space: Training Lifecycle

```mermaid
flowchart TD
    CLI["axolotl.cli.train.do_cli"] --> LOAD_CFG["axolotl.cli.config.load_cfg"]
    LOAD_CFG --> NORMALIZE["axolotl.utils.config.choose_device / resolve_dtype"]
    NORMALIZE --> TRAIN_FUNC["axolotl.train.train"]
    
    subgraph ModelSetup["Model & Tokenizer Loading"]
        TRAIN_FUNC --> SETUP_MODEL["axolotl.train.setup_model_and_tokenizer"]
        SETUP_MODEL --> LOAD_TOK["axolotl.loaders.load_tokenizer"]
        SETUP_MODEL --> MODEL_LOADER["axolotl.loaders.ModelLoader.load"]
    end

    subgraph TrainerSetup["Trainer Construction"]
        TRAIN_FUNC --> SETUP_REF["axolotl.train.setup_reference_model"]
        TRAIN_FUNC --> SETUP_TRAINER["axolotl.utils.trainer.setup_trainer"]
        SETUP_TRAINER --> BUILDER_BASE["axolotl.core.builders.base.TrainerBuilderBase"]
    end

    subgraph Execution["Training & Saving"]
        TRAIN_FUNC --> EXEC_TRAIN["axolotl.train.execute_training"]
        EXEC_TRAIN --> TRAINER_TRAIN["transformers.Trainer.train"]
        TRAINER_TRAIN --> SAVE_MODEL["axolotl.train.save_trained_model"]
    end

    SAVE_MODEL --> CLEANUP["axolotl.utils.distributed.cleanup_distributed"]
```

**Sources:** `[src/axolotl/cli/train.py:37-139]()`, `[src/axolotl/train.py:54-154]()`, `[src/axolotl/train.py:547-598]()`, `[src/axolotl/utils/config/__init__.py:128-199]()`

---

## Environment Configuration & Normalization

Before training execution, Axolotl normalizes configuration parameters, initializes device mappings, and resolves numeric precisions.

### Device and DType Resolution
- **Device Selection (`choose_device`)**: Inspects available accelerators (`torch.cuda`, `torch.backends.mps`, `is_torch_npu_available`) and assigns `cfg.device` and `cfg.device_map` [src/axolotl/utils/config/__init__.py:128-160]().
- **Precision Resolution (`resolve_dtype`)**: Automatically checks `bfloat16` capability (`is_torch_bf16_gpu_available`), configures `torch_set_float32_matmul_precision("high")` when `tf32` is enabled, and sets `cfg.torch_dtype` (`torch.bfloat16`, `torch.float16`, or `torch.float32`) [src/axolotl/utils/config/__init__.py:162-199]().

**Sources:** `[src/axolotl/utils/config/__init__.py:128-199]()`

---

## Model and Trainer Setup

The `setup_model_and_trainer` workflow orchestrates model loading, adapter attachment, and trainer instantiation.

### Model and Tokenizer Loading
The function `setup_model_and_tokenizer` initializes tokenizers, multimodal processors, and model instances via `ModelLoader` [src/axolotl/train.py:54-124](). It handles layer freezing (`freeze_layers_except`) and multimodal module freezing (`freeze_mm_modules`) [src/axolotl/train.py:109-122]().

### Reference Model Setup
For reinforcement learning configurations (e.g., DPO, GRPO, EBFT), `setup_reference_model` instantiates a secondary model instance when required, handling exceptions such as ORPO or zero-beta reinforcement runs [src/axolotl/train.py:126-164]().

### Trainer Construction (`setup_trainer`)
The function `setup_trainer` builds the trainer instance by selecting between causal language modeling builders and reinforcement learning builders based on the configuration [src/axolotl/utils/trainer.py:662-703]().

```mermaid
flowchart TD
    START["axolotl.utils.trainer.setup_trainer"] --> CHECK_RL{"cfg.rl present?"}
    CHECK_RL -->|Yes| RL_BUILDER["axolotl.core.builders.HFRLTrainerBuilder"]
    CHECK_RL -->|No| CAUSAL_BUILDER["axolotl.core.builders.HFCausalTrainerBuilder"]
    
    RL_BUILDER --> BUILD["builder.build(total_num_steps)"]
    CAUSAL_BUILDER --> BUILD
    BUILD --> RETURN["Return AxolotlTrainer / Trainer"]
```

**Sources:** `[src/axolotl/train.py:54-164]()`, `[src/axolotl/utils/trainer.py:662-703]()`

---

## Training Execution (`execute_training`)

The `execute_training` function manages the training loop invocation under hardware-specific context managers [src/axolotl/train.py:183-208]().

1. **Flash Optimum / SDP Kernels**: If enabled, wraps execution with `torch.backends.cuda.sdp_kernel` [src/axolotl/train.py:196-203]().
2. **Context Parallelism**: Manages sequence parallelism context when `context_parallel_size > 1` [src/axolotl/train.py:205-207]().
3. **Trainer Invocation**: Calls `trainer.train(resume_from_checkpoint=resume_from_checkpoint)` [src/axolotl/train.py:204]().

**Sources:** `[src/axolotl/train.py:183-208]()`

---

## Post-Training Operations & Model Saving

The `save_trained_model` function coordinates checkpoint saving, adapter merging, and quantization conversions [src/axolotl/train.py:210-346]().

### Model Saving & QAT Conversion
- **Distributed Checkpoints**: Consolidates FSDP sharded state dicts and DeepSpeed ZeRO-3 parameters.
- **Adapter Merging**: Unloads and merges PEFT adapters if `merge_lora` is specified [src/axolotl/train.py:226-231]().
- **Post-Training QAT Conversion**: If `cfg.qat` or quantization settings are active, applies post-training quantization or QAT transformations (e.g., via `torchao` integration) prior to final artifact export [src/axolotl/utils/schemas/config.py:67]() [src/axolotl/train.py:210-346]().

**Sources:** `[src/axolotl/train.py:210-346]()`, `[src/axolotl/utils/schemas/config.py:67]()`

---

# Page: Model Loading & Patching

# Model Loading & Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/expert_quantization.qmd](docs/expert_quantization.qmd)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/nf4.py](src/axolotl/loaders/nf4.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/loaders/utils.py](src/axolotl/loaders/utils.py)
- [src/axolotl/monkeypatch/peft/utils.py](src/axolotl/monkeypatch/peft/utils.py)
- [src/axolotl/monkeypatch/utils.py](src/axolotl/monkeypatch/utils.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/nf4.py](src/axolotl/utils/nf4.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/monkeypatch/test_llama_attn_hijack_flash.py](tests/monkeypatch/test_llama_attn_hijack_flash.py)
- [tests/monkeypatch/test_nf4_loading.py](tests/monkeypatch/test_nf4_loading.py)
- [tests/monkeypatch/test_peft_prep_patch.py](tests/monkeypatch/test_peft_prep_patch.py)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)

</details>



This page details the model loading and patching subsystem in Axolotl (`ModelLoader` and `PatchManager`), which handles initialization from HuggingFace repositories or local paths, device mapping, quantization configuration, attention backend selection, adapter injection, and the execution of monkey patches across model lifecycle phases.

## Overview

Model initialization and preparation in Axolotl are coordinated by two primary components:
- **`ModelLoader`**: Manages model instantiation, device mapping (`device_map`), dtype resolution (`torch_dtype`), quantization loading (`bitsandbytes`, `torchao`, `gptq`, `awq`), and PEFT/adapter integration (`PeftModel`) [src/axolotl/loaders/model.py:72-105]().
- **`PatchManager`**: Orchestrates pre-load, post-plugin, post-build, and post-load monkey patches to inject performance optimizations, adapt attention kernels, and resolve architectural edge cases in `transformers` [src/axolotl/loaders/patch_manager.py:46-51]().

Sources: [src/axolotl/loaders/model.py:72-105](), [src/axolotl/loaders/patch_manager.py:46-51]()

## Model Loading Flow

The lifecycle of model loading is driven by `ModelLoader.load()`, which hooks into the `PluginManager` and invokes `PatchManager` at distinct phases before and after model instantiation.

Title: Model Loading Lifecycle Architecture
```mermaid
flowchart TD
    Start["ModelLoader.load"] --> PrePatches["PatchManager.apply_pre_model_load_patches"]
    PrePatches --> PreSetup["ModelLoader._apply_pre_model_load_setup"]
    PreSetup --> PluginPre["PluginManager.pre_model_load"]
    PluginPre --> PostPluginPre["PatchManager.apply_post_plugin_pre_model_load_patches"]
    PostPluginPre --> BuildModel["ModelLoader._build_model"]
    BuildModel --> AutoModel["AutoModelForCausalLM.from_pretrained"]
    AutoModel --> PostBuild["PatchManager.apply_post_model_build_patches"]
    PostBuild --> PluginPost["PluginManager.post_model_build"]
    PluginPost --> PostSetup["ModelLoader._apply_post_model_load_setup"]
    PostSetup --> LoadAdapters["ModelLoader._load_adapters"]
    LoadAdapters --> PostModelPatches["PatchManager.apply_post_model_load_patches"]
    PostModelPatches --> ReturnModel["Return (model, peft_config)"]
```

Sources: [src/axolotl/loaders/model.py:167-198](), [src/axolotl/loaders/patch_manager.py:122-173]()

## ModelLoader Class & Configuration Logic

`ModelLoader` reads configurations from the `DictDefault` config object, instantiates the model configuration via `load_model_config()`, and sets up keyword arguments for HuggingFace `from_pretrained` calls.

The following diagram bridges user configuration options (Natural Language Space) to internal classes and keyword structures (Code Entity Space):

Title: Configuration to Code Entity Space Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        YML_ATTN["YAML: flash_attention: true"]
        YML_ADAPTER["YAML: adapter: qlora"]
        YML_QUANT["YAML: load_in_4bit: true"]
    end

    subgraph "Code Entity Space"
        ML["ModelLoader (src/axolotl/loaders/model.py)"]
        MK["ModelLoader.model_kwargs"]
        PM["PatchManager (src/axolotl/loaders/patch_manager.py)"]
        BNB["BitsAndBytesConfig"]
    end

    YML_ATTN -->|"maps to"| MK
    MK -->|"contains attn_implementation"| ATTN_VAL["'flash_attention_2'"]
    YML_ADAPTER -->|"triggers"| ML
    YML_QUANT -->|"instantiates"| BNB
    BNB -->|"assigned to"| MK
    ML -->|"instantiates"| PM
```

Sources: [src/axolotl/loaders/model.py:72-150](), [src/axolotl/utils/schemas/config.py:184-204]()

## PatchManager & Patch Application Timeline

`PatchManager` executes targeted monkey patches across different stages of execution to modify model forward passes, attention mechanisms, and loss calculations.

| Phase | Method | Key Responsibilities |
|-------|--------|---------------------|
| Pre-Config | `apply_pre_config_load_patches` | Intercepts remote code loading before `AutoConfig.from_pretrained` [src/axolotl/loaders/patch_manager.py:50-65]() |
| Pre-Tokenizer | `apply_pre_tokenizer_load_patches` | Intercepts tokenizer loading hooks [src/axolotl/loaders/patch_manager.py:67-82]() |
| Pre-Model Load | `apply_pre_model_load_patches` | Applies Flash Attention, SageAttention, FSDP, and SDPA varlen patches [src/axolotl/loaders/patch_manager.py:122-154]() |
| Post-Plugin Pre-Load | `apply_post_plugin_pre_model_load_patches` | Applies Tiled MLP and MoE expert quantization patches [src/axolotl/loaders/patch_manager.py:155-159]() |
| Post-Build | `apply_post_model_build_patches` | Runs model support hooks and custom hybrid attention wrappers [src/axolotl/loaders/patch_manager.py:175-189]() |

Sources: [src/axolotl/loaders/patch_manager.py:46-189]()

Title: Optimization Patch Integration Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ_ATTN["Requirement: High Performance Attention"]
        REQ_LOSS["Requirement: VRAM Reduction via Chunked Loss"]
        REQ_PACK["Requirement: Sample Multipack Binning"]
    end

    subgraph "Code Entity Space"
        PM_FA["PatchManager._apply_flash_attention_patches"]
        PM_CCE["PatchManager._apply_chunked_cross_entropy_patch"]
        PM_MP["PatchManager._apply_multipack_patches"]
        MOD_FA["flash_attn library"]
        MOD_CCE["axolotl.monkeypatch.loss.chunked"]
        MOD_MP["axolotl.monkeypatch.multipack"]
    end

    REQ_ATTN --> PM_FA --> MOD_FA
    REQ_LOSS --> PM_CCE --> MOD_CCE
    REQ_PACK --> PM_MP --> MOD_MP
```

Sources: [src/axolotl/loaders/patch_manager.py:122-154](), [src/axolotl/monkeypatch/multipack.py:19-36]()

## Quantization, Device Mapping & Adapter Injection

`ModelLoader` supports a wide array of quantization formats and PEFT adapter integration strategies:

- **Quantization Loaders**: Integrates `BitsAndBytesConfig`, `AwqConfig`, `GPTQConfig`, and `torchao` quantization routines to shrink memory footprints during loading [src/axolotl/loaders/model.py:30-36]().
- **CPU-Staged FSDP2 QLoRA**: Materializes quantized weights stage-by-stage across FSDP ranks to prevent OOM errors on multi-GPU nodes.
- **Adapter Injection**: Automatically invokes `load_adapter()` or `prepare_model_for_kbit_training()` when `adapter` is set to `lora` or `qlora` [src/axolotl/loaders/model.py:23-28]().

Sources: [src/axolotl/loaders/model.py:23-44](), [src/axolotl/loaders/adapter.py:42-48]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/batch_vs_grad.qmd](docs/batch_vs_grad.qmd)
- [docs/dataset-formats/index.qmd](docs/dataset-formats/index.qmd)
- [docs/dataset-formats/inst_tune.qmd](docs/dataset-formats/inst_tune.qmd)
- [docs/dataset-formats/pretraining.qmd](docs/dataset-formats/pretraining.qmd)
- [docs/dataset-formats/template_free.qmd](docs/dataset-formats/template_free.qmd)
- [docs/dataset-formats/tokenized.qmd](docs/dataset-formats/tokenized.qmd)
- [docs/dataset_loading.qmd](docs/dataset_loading.qmd)
- [docs/fsdp_qlora.qmd](docs/fsdp_qlora.qmd)
- [docs/input_output.qmd](docs/input_output.qmd)
- [src/axolotl/common/datasets.py](src/axolotl/common/datasets.py)
- [src/axolotl/prompt_strategies/pretrain.py](src/axolotl/prompt_strategies/pretrain.py)
- [src/axolotl/utils/data/rl.py](src/axolotl/utils/data/rl.py)
- [src/axolotl/utils/data/sft.py](src/axolotl/utils/data/sft.py)
- [src/axolotl/utils/data/shared.py](src/axolotl/utils/data/shared.py)
- [src/axolotl/utils/data/utils.py](src/axolotl/utils/data/utils.py)
- [src/axolotl/utils/distributed.py](src/axolotl/utils/distributed.py)
- [src/axolotl/utils/samplers/__init__.py](src/axolotl/utils/samplers/__init__.py)
- [src/axolotl/utils/samplers/utils.py](src/axolotl/utils/samplers/utils.py)
- [tests/fixtures/alpaca/alpaca.json](tests/fixtures/alpaca/alpaca.json)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_datasets.py](tests/test_datasets.py)
- [tests/test_exact_deduplication.py](tests/test_exact_deduplication.py)
- [tests/test_packed_dataset.py](tests/test_packed_dataset.py)
- [tests/utils/data/test_rl.py](tests/utils/data/test_rl.py)
- [tests/utils/data/test_utils.py](tests/utils/data/test_utils.py)

</details>



## Purpose and Scope

This page documents the dataset preparation pipeline that transforms raw datasets into training-ready batches. It covers dataset loading from various sources (HuggingFace Hub, local disk, cloud storage), preprocessing operations (filtering, deduplication, validation), reinforcement learning (RL) specific preparation, and training step calculation.

For detailed information about prompt formatting and tokenization, see [Prompt Processing](4). For sample packing algorithm details, see [Sample Packing](4.4).

Sources: `[src/axolotl/utils/data/sft.py:48-66]()`, `[src/axolotl/utils/data/rl.py:38-54]()`

## Overview

The data processing pipeline transforms raw datasets through several stages before they reach the trainer. The main entry point is `prepare_datasets` (for SFT) or `prepare_preference_datasets` (for RL), which orchestrate loading, preprocessing, caching, and validation operations.

### End-to-End Data Pipeline (Code Entity Mapping)

```mermaid
graph TB
    subgraph Natural Language Space
        A1["Raw Dataset Input"] --> A2["Streaming vs Standard Check"]
        A2 --> A3["Distributed Coordination"]
        A3 --> A4["Tokenization and Caching"]
        A4 --> A5["Sequence Filtering and Packing"]
    end

    subgraph Code Entity Space
        B1["load_datasets()"] --> B2["prepare_datasets()"]
        B2 --> B3["_prepare_standard_dataset()"]
        B3 --> B4["FileLockLoader.load()"]
        B4 --> B5["load_dataset_with_config()"]
        B5 --> B6["handle_long_seq_in_dataset()"]
        B6 --> B7["process_datasets_for_packing()"]
    end

    A1 -.-> B1
    A2 -.-> B2
    A3 -.-> B4
    A4 -.-> B5
    A5 -.-> B6
```

**Sources:** `[src/axolotl/common/datasets.py:40-66]()`, `[src/axolotl/utils/data/sft.py:48-130]()`

## Dataset Loading

### Entry Point: `prepare_datasets()`

The main entry point for Supervised Fine-Tuning (SFT) dataset preparation is `prepare_datasets`, which branches between standard and streaming modes based on configuration flags `cfg.streaming` or `cfg.pretraining_dataset` `[src/axolotl/utils/data/sft.py:48-66]()`.

```mermaid
graph LR
    subgraph Code Entity Space
        D1["prepare_datasets()"] --> D2{"cfg.streaming or<br/>cfg.pretraining_dataset"}
        D2 -->|Yes| D3["_prepare_streaming_dataset()"]
        D2 -->|No| D4["_prepare_standard_dataset()"]
    end
```

**Sources:** `[src/axolotl/utils/data/sft.py:48-66]()`

### Standard Dataset Loading

Standard loading uses `FileLockLoader` to ensure that only the local main process handles the initial load and preprocessing, preventing race conditions on the cache in distributed environments `[src/axolotl/utils/data/sft.py:96-100]()`.

| Function/Class | Purpose | File Location |
|---------------|---------|---------------|
| `prepare_datasets` | Orchestrates SFT dataset prep | `[src/axolotl/utils/data/sft.py:48]()` |
| `_prepare_standard_dataset` | Handles file-locked standard loading | `[src/axolotl/utils/data/sft.py:68]()` |
| `load_dataset_with_config` | Loads from local, HF Hub, or Cloud (S3/GCS/Azure/OCI) | `[src/axolotl/utils/data/shared.py:155]()` |
| `datasets_with_name_generator` | Expands configs for multiple names or shards | `[src/axolotl/utils/data/shared.py:122]()` |
| `FileLockLoader` | Distributed safety for loading/preprocessing | `[src/axolotl/utils/data/lock.py:18]()` |

**Sources:** `[src/axolotl/utils/data/sft.py:68-122]()`, `[src/axolotl/utils/data/shared.py:155-211]()`, `[src/axolotl/utils/data/lock.py:18-50]()`

### Preference Dataset Loading (RL)

For Reinforcement Learning (DPO, KTO, ORPO, etc.), `prepare_preference_datasets` is used `[src/axolotl/utils/data/rl.py:38]()`. It supports similar caching and deduplication but focuses on pairs (`chosen`/`rejected`) or completions `[src/axolotl/utils/data/rl.py:143-178]()`.

```mermaid
graph TB
    subgraph Code Entity Space
        RL1["prepare_preference_datasets()"] --> RL2["FileLockLoader.load()"]
        RL2 --> RL3["_load_or_create_dataset_split()"]
        RL3 --> RL4["load_dataset_with_config()"]
        RL4 --> RL5["_map_dataset()"]
        RL5 --> RL6["deduplicate_and_log_datasets()"]
    end
```

**Sources:** `[src/axolotl/utils/data/rl.py:38-84]`, `[src/axolotl/utils/data/rl.py:192-225]()`

## Dataset Caching Strategy

Axolotl generates a unique MD5 hash for each dataset configuration to manage caching `[src/axolotl/utils/data/shared.py:29]()`.

1.  **Hash Generation**: `generate_dataset_hash_from_config` creates a hash based on the dataset path, name, type, and preprocessing parameters `[src/axolotl/utils/data/shared.py:42-100]()`.
2.  **Hub Check**: If configured, it attempts `try_load_from_hub` `[src/axolotl/utils/data/shared.py:27]()`.
3.  **Disk Check**: It checks for a preprocessed version in `DEFAULT_DATASET_PREPARED_PATH` using `load_preprocessed_dataset` `[src/axolotl/utils/data/shared.py:24]()`.
4.  **Save**: New preprocessed datasets are stored via `save_preprocessed_dataset` `[src/axolotl/utils/data/shared.py:26]()`.

Sources: `[src/axolotl/utils/data/sft.py:260-308]()`, `[src/axolotl/utils/data/shared.py:22-29]()`

## Preprocessing Operations

### Filtering Long Sequences

The `handle_long_seq_in_dataset` function manages sequences exceeding `sequence_len` `[src/axolotl/utils/data/sft.py:346]()`.

*   **Drop Strategy**: Uses `keep_min_len` `[src/axolotl/utils/data/utils.py:164]()` and `filter_sequences_by_length` `[src/axolotl/utils/data/utils.py:18]()` to remove sequences.
*   **Truncate Strategy**: Uses `truncate_long_seq` `[src/axolotl/utils/data/utils.py:180]()` to slice `input_ids`, `labels`, and `attention_mask` in-place.
*   **Raise Strategy**: `_raise_on_long_sequences` `[src/axolotl/utils/data/rl.py:184]()` throws an error if any sample exceeds the limit.

Sources: `[src/axolotl/utils/data/utils.py:151-196]()`, `[src/axolotl/utils/data/sft.py:346]()`, `[src/axolotl/utils/data/rl.py:184-209]()`

### Deduplication

Axolotl provides exact deduplication using SHA256 hashes of dataset rows `[src/axolotl/utils/data/utils.py:87]()`.

*   `_deduplicate_dataset`: Iterates through a dataset, hashes each row using `sha256`, and selects only unique indices `[src/axolotl/utils/data/utils.py:92-115]()`.
*   `deduplicate_and_log_datasets`: Performs deduplication on a primary dataset and can optionally deduplicate a secondary dataset (e.g., eval) against the primary to prevent data leakage `[src/axolotl/utils/data/utils.py:118-161]()`.

Sources: `[src/axolotl/utils/data/utils.py:87-161]()`, `[src/axolotl/utils/data/rl.py:79-84]()`

### RL-Specific Filtering

RL datasets are filtered using `_drop_long_sequences`, which checks the combined length of `prompt` + `chosen`/`rejected` (for DPO/ORPO/SIMPO) or `prompt` + `completion` (for KTO) `[src/axolotl/utils/data/rl.py:143-181]()`.

Sources: `[src/axolotl/utils/data/rl.py:143-181]()`

## Sample Packing Preparation

When `sample_packing` is enabled, datasets undergo specific transformations in `process_datasets_for_packing` `[src/axolotl/utils/data/sft.py:42]()`.

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| Drop Empty | `drop_no_trainable_tokens` | Removes samples where all labels are `IGNORE_TOKEN_ID` (-100). |
| Add Length | `add_length` | Adds a `length` column for grouping/sorting in samplers. |
| Position IDs | `add_position_ids` | Generates sequential IDs `[0...N]` for each sample. |

Sources: `[src/axolotl/utils/trainer.py:42()`, `[src/axolotl/utils/data/sft.py:42()`

## Distributed Safety: `FileLockLoader`

`FileLockLoader` `[src/axolotl/utils/data/lock.py:18]()` ensures that in a distributed training setup, only the local main process (rank 0 on each node) performs the dataset loading and tokenization. Other ranks wait for a file lock to be released before loading the resulting cached dataset `[src/axolotl/utils/data/sft.py:96-100]()`.

```mermaid
sequenceDiagram
    participant Main as FileLockLoader.load() (Rank 0)
    participant Worker as FileLockLoader.load() (Rank > 0)
    participant Disk as Disk / Cache Storage

    Worker->>Main: "Wait for File Lock"
    Main->>Disk: "Check Cache"
    alt Cache Miss
        Main->>Disk: "Load Raw & Tokenize"
        Main->>Disk: "Save Preprocessed Dataset"
    else Cache Hit
        Main->>Disk: "Load Preprocessed Dataset"
    end
    Main->>Worker: "Release File Lock"
    Worker->>Disk: "Load Preprocessed Dataset"
```

Sources: `[src/axolotl/utils/data/lock.py:18-72]()`, `[src/axolotl/utils/data/sft.py:96-100]()`

## Training Step Calculation

`calculate_total_num_steps` determines the training duration based on dataset size and packing efficiency `[src/axolotl/utils/data/sft.py:40]()`.

1.  **Token Counting**: Sums all `input_ids` lengths.
2.  **Efficiency Estimation**: If `sample_packing` is enabled, it uses `sample_packing_eff_est`. If missing, it simulates packing with `MultipackBatchSampler` to measure efficiency.
3.  **Distributed Scaling**: Adjusts for `micro_batch_size`, `gradient_accumulation_steps`, and world size.

Sources: `[src/axolotl/utils/data/sft.py:40()`, `[src/axolotl/utils/data/sft.py:115-128()`

## Error Handling & Validation

### Retry Mechanism
Network-dependent functions like `prepare_datasets` `[src/axolotl/utils/data/sft.py:48]()` and `prepare_preference_datasets` `[src/axolotl/utils/data/rl.py:38]()` are wrapped in `retry_on_request_exceptions` `[src/axolotl/utils/data/utils.py:31]()`. It supports `CONSTANT`, `LINEAR`, and `EXPONENTIAL` backoff for `ReadTimeout`, `ConnectionError`, and `HTTPError`.

Sources: `[src/axolotl/utils/data/utils.py:31-70]()`, `[src/axolotl/utils/data/sft.py:48()`

### Validation
`_prepare_standard_dataset` validates that the evaluation split is not empty after sample packing is applied `[src/axolotl/utils/data/sft.py:114-121]()`. If `total_eval_steps == 0`, it raises a `ValueError` advising the user to disable `eval_sample_packing`.

Sources: `[src/axolotl/utils/data/sft.py:114-121()`

---

# Page: Trainer Setup & Builders

# Trainer Setup & Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/reward_modelling.md](docs/agents/reward_modelling.md)
- [docs/optimizers.qmd](docs/optimizers.qmd)
- [docs/reward_modelling.qmd](docs/reward_modelling.qmd)
- [examples/qwen3/reward-model.yaml](examples/qwen3/reward-model.yaml)
- [src/axolotl/core/builders/base.py](src/axolotl/core/builders/base.py)
- [src/axolotl/core/builders/causal.py](src/axolotl/core/builders/causal.py)
- [src/axolotl/core/trainers/mixins/optimizer.py](src/axolotl/core/trainers/mixins/optimizer.py)
- [src/axolotl/core/trainers/trl.py](src/axolotl/core/trainers/trl.py)
- [src/axolotl/core/trainers/utils.py](src/axolotl/core/trainers/utils.py)
- [src/axolotl/core/training_args.py](src/axolotl/core/training_args.py)
- [src/axolotl/utils/callbacks/tokens_per_second.py](src/axolotl/utils/callbacks/tokens_per_second.py)
- [src/axolotl/utils/collators/batching.py](src/axolotl/utils/collators/batching.py)
- [src/axolotl/utils/optimizers/loraplus.py](src/axolotl/utils/optimizers/loraplus.py)
- [src/axolotl/utils/schemas/enums.py](src/axolotl/utils/schemas/enums.py)
- [tests/core/test_builders.py](tests/core/test_builders.py)
- [tests/e2e/test_optimizers.py](tests/e2e/test_optimizers.py)
- [tests/test_fa_varlen_collator.py](tests/test_fa_varlen_collator.py)
- [tests/utils/callbacks/test_tokens_per_second.py](tests/utils/callbacks/test_tokens_per_second.py)

</details>



## Purpose and Scope

This document describes the trainer setup and builder system in Axolotl, which orchestrates the construction of HuggingFace `Trainer` instances with appropriate configurations, callbacks, data collators, and optimizations. The builder pattern provides a clean abstraction for creating trainers for different training modes (SFT, Reward Modeling, RLHF, EBFT, GRPO) [src/axolotl/core/builders/base.py:56-112](), [src/axolotl/core/builders/causal.py:70-178]().

For information about the training orchestration process that calls this system, see [Training Orchestration](3.1). For details on data preparation before trainer setup, see [Dataset Preparation](3.3). For information about specific training configurations like LoRA, see [PEFT & LoRA Fine-tuning](3.5).

Sources: `[src/axolotl/core/builders/base.py:56-112]()`, `[src/axolotl/core/builders/causal.py:70-178]()`

---

## System Overview

The trainer setup system follows a builder pattern where setup routines delegate to specialized builder classes [src/axolotl/core/builders/base.py:56-112](), [src/axolotl/core/builders/causal.py:70-178](). The system handles:

- Selection of appropriate trainer class based on training mode (SFT vs RLHF/Preference/GRPO) [src/axolotl/core/builders/causal.py:149-176]().
- Construction of training arguments with derived hyperparameters [src/axolotl/core/training_args.py:21-68]().
- Configuration of data collators for different packing and multimodal strategies [src/axolotl/utils/collators/batching.py:15-115]().
- Registration of callbacks for logging, evaluation, and optimizations [src/axolotl/core/builders/base.py:114-193](), [src/axolotl/core/builders/causal.py:76-91]().
- Integration with the plugin system for extensibility [src/axolotl/core/builders/base.py:117-120]().
- Setup of custom optimizers and learning rate groups via `OptimizerMixin` [src/axolotl/core/trainers/mixins/optimizer.py:18-108]().

**High-Level Trainer Setup Flow**

```mermaid
graph TB
    Entry["setup_trainer()"]
    CheckRL["cfg.rl"]
    CausalBuilder["HFCausalTrainerBuilder"]
    RLBuilder["HFRLTrainerBuilder"]
    
    SetDatasets["Set train_dataset and eval_dataset"]
    BuildMethod["builder.build(total_num_steps)"]
    
    CreateArgs["Create AxolotlTrainingArguments"]
    SelectCollator["Select Data Collator"]
    GetCallbacks["Get Callbacks"]
    CreateTrainer["Instantiate Trainer"]
    PostCallbacks["Add Post-Trainer Callbacks"]
    
    Entry --> CheckRL
    CheckRL -->|Yes| RLBuilder
    CheckRL -->|No| CausalBuilder
    RLBuilder --> SetDatasets
    CausalBuilder --> SetDatasets
    SetDatasets --> BuildMethod
    
    BuildMethod --> CreateArgs
    CreateArgs --> SelectCollator
    SelectCollator --> GetCallbacks
    GetCallbacks --> CreateTrainer
    CreateTrainer --> PostCallbacks
```

Sources: `[src/axolotl/core/builders/base.py:56-112]()`, `[src/axolotl/core/builders/causal.py:70-178]()`, `[src/axolotl/core/training_args.py:21-68]()`, `[src/axolotl/core/trainers/mixins/optimizer.py:18-108]()`

---

## Builder Architecture

The builder system uses an abstract base class `TrainerBuilderBase` with specialized implementations for different training scenarios [src/axolotl/core/builders/base.py:56-112](), [src/axolotl/core/builders/causal.py:70-178]().

**Builder Class Hierarchy**

```mermaid
classDiagram
    class TrainerBuilderBase {
        <<abstract>>
        +cfg: DictDefault
        +model: PreTrainedModel
        +tokenizer: PreTrainedTokenizerBase
        +processor: ProcessorMixin
        +train_dataset: Dataset
        +eval_dataset: Dataset
        +model_ref: PreTrainedModel
        +peft_config: PeftConfig
        +build(total_num_steps)* Trainer
        +get_callbacks() list~TrainerCallback~
    }
    
    class HFCausalTrainerBuilder {
        +_get_trainer_cls() Type~Trainer~
        +build(total_num_steps) Trainer
        +get_callbacks() list~TrainerCallback~
        +get_post_trainer_create_callbacks(trainer) list
    }
    
    TrainerBuilderBase <|-- HFCausalTrainerBuilder
```

Sources: `[src/axolotl/core/builders/base.py:56-112]`, `[src/axolotl/core/builders/causal.py:70-178]`

### TrainerBuilderBase

The abstract base class located at `[src/axolotl/core/builders/base.py:56-112]` provides:

- **Property Management**: Exposes `train_dataset`, `eval_dataset`, `model_ref`, and `peft_config` as properties with explicit setters [src/axolotl/core/builders/base.py:78-109]().
- **Axolotl Tagging**: Automatically adds the `"axolotl"` tag to models supporting `add_model_tags` [src/axolotl/core/builders/base.py:73-74]().
- **Callback Collection**: `get_callbacks()` aggregates callbacks from the `PluginManager`, telemetry, and core features [src/axolotl/core/builders/base.py:114-193]().
- **LR Patching**: Applies `patch_trainer_get_lr()` during initialization to support custom learning rate scheduling [src/axolotl/core/builders/base.py:76]().

### HFCausalTrainerBuilder

The causal trainer builder at `[src/axolotl/core/builders/causal.py:70-178]` handles:

- **Trainer Class Selection**: `_get_trainer_cls()` selects between `AxolotlTrainer`, `AxolotlRewardTrainer`, `AxolotlPRMTrainer`, or custom modules [src/axolotl/core/builders/causal.py:149-176]().
- **Callback Registration**: Appends `ReLoRACallback`, `LossWatchDogCallback`, `QATCallback`, and `TokensPerSecondCallback` based on configuration parameters [src/axolotl/core/builders/causal.py:76-91]().
- **Post-Trainer Callbacks**: Sets up logging prediction callbacks, benchmark evaluation callbacks, and early stopping callbacks via `get_post_trainer_create_callbacks()` [src/axolotl/core/builders/causal.py:93-143]().

Sources: `[src/axolotl/core/builders/base.py:56-112]`, `[src/axolotl/core/builders/causal.py:70-178]`

---

## Trainer Instance Implementation & Optimizer Setup

Axolotl trainers extend HuggingFace or TRL trainers by inheriting from functional mixins to support custom behaviors.

### Trainer Mixins and Arguments
- **OptimizerMixin**: Extends parameter grouping logic to support custom learning rate groups (`lr_groups`), separate embedding learning rates (`embedding_lr`, `embedding_lr_scale`), and advanced decay parameter separation [src/axolotl/core/trainers/mixins/optimizer.py:18-108]().
- **AxolotlTrainingArguments**: Combines `TrainingArguments` with Axolotl-specific extensions (`AxolotlTrainingMixins`) to handle output directories and custom configuration flags [src/axolotl/core/training_args.py:21-68]().

Sources: `[src/axolotl/core/trainers/mixins/optimizer.py:18-108]()`, `[src/axolotl/core/training_args.py:21-68]()`

---

## Data Collator Selection

The builder selects an appropriate data collator based on model architecture and padding/packing configurations [src/axolotl/utils/collators/batching.py:15-60]().

| Collator Class | Use Case | Source |
| :--- | :--- | :--- |
| `DataCollatorForSeq2Seq` | Dynamic padding for inputs, labels, and position IDs | `[src/axolotl/utils/collators/batching.py:15-60]()` |
| `BatchSamplerDataCollatorForSeq2Seq` | Sample packing batch collation | `[tests/core/test_builders.py:17-21]()` |
| `V2BatchSamplerDataCollatorForSeq2Seq` | V2 sample packing support | `[tests/core/test_builders.py:17-21]()` |
| `MultiModalChatDataCollator` | Multimodal chat vision-language alignment | `[src/axolotl/core/builders/causal.py:46]()` |

Sources: `[src/axolotl/utils/collators/batching.py:15-60]()`, `[tests/core/test_builders.py:17-21]()`, `[src/axolotl/core/builders/causal.py:40-46]()`

---

## Callback Aggregation

Axolotl aggregates callbacks from multiple sources during the builder's `get_callbacks()` and `get_post_trainer_create_callbacks()` methods [src/axolotl/core/builders/base.py:114-193](), `[src/axolotl/core/builders/causal.py:76-143]()`.

**Code Entity to Callback Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        WandB["WandB Prediction Logging"]
        RL["ReLoRA Training"]
        QAT["Quantization Aware Training"]
        Lisa["LISA Optimization"]
        Bench["Benchmark Evaluation"]
    end

    subgraph "CodeEntitySpace"
        LPC["log_prediction_callback_factory"]
        ReLoRACB["ReLoRACallback"]
        QATCB["QATCallback"]
        LisaCB["lisa_callback_factory"]
        BenchCB["bench_eval_callback_factory"]
    end

    WandB --> LPC
    RL --> ReLoRACB
    QAT --> QATCB
    Lisa --> LisaCB
    Bench --> BenchCB
```

Sources: `[src/axolotl/core/builders/base.py:114-193]()`, `[src/axolotl/core/builders/causal.py:76-143]()`

### Key Built-in Callbacks
- **ReLoRACallback**: Manages periodic weight merging and optimizer resets for ReLoRA [src/axolotl/core/builders/causal.py:79-80]().
- **LossWatchDogCallback**: Monitors training loss and stops execution if thresholds are violated [src/axolotl/core/builders/causal.py:83-84]().
- **QATCallback**: Configures and controls Quantization-Aware Training execution [src/axolotl/core/builders/causal.py:86-87]().
- **TokensPerSecondCallback**: Restores cumulative token counters when resuming from checkpoints [src/axolotl/utils/callbacks/tokens_per_second.py:20-65]().

Sources: `[src/axolotl/core/builders/causal.py:76-143]()`, `[src/axolotl/utils/callbacks/tokens_per_second.py:20-65]()`

---

# Page: PEFT & LoRA Fine-tuning

# PEFT & LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/lora.qmd](docs/lora.qmd)
- [docs/lora_optims.qmd](docs/lora_optims.qmd)
- [docs/nvfp4_lora.qmd](docs/nvfp4_lora.qmd)
- [src/axolotl/cli/merge_lora.py](src/axolotl/cli/merge_lora.py)
- [src/axolotl/cli/utils/lora_merge.py](src/axolotl/cli/utils/lora_merge.py)
- [src/axolotl/integrations/kernels/merge_aware_linear.py](src/axolotl/integrations/kernels/merge_aware_linear.py)
- [src/axolotl/integrations/mixlora/README.md](src/axolotl/integrations/mixlora/README.md)
- [src/axolotl/integrations/mixlora/__init__.py](src/axolotl/integrations/mixlora/__init__.py)
- [src/axolotl/integrations/mixlora/constants.py](src/axolotl/integrations/mixlora/constants.py)
- [src/axolotl/integrations/mixlora/loss.py](src/axolotl/integrations/mixlora/loss.py)
- [src/axolotl/integrations/mixlora/model.py](src/axolotl/integrations/mixlora/model.py)
- [src/axolotl/integrations/mixlora/patching.py](src/axolotl/integrations/mixlora/patching.py)
- [src/axolotl/integrations/mixlora/plugin.py](src/axolotl/integrations/mixlora/plugin.py)
- [src/axolotl/integrations/mixlora/trainer.py](src/axolotl/integrations/mixlora/trainer.py)
- [src/axolotl/loaders/adapter.py](src/axolotl/loaders/adapter.py)
- [src/axolotl/utils/schemas/peft.py](src/axolotl/utils/schemas/peft.py)
- [tests/integrations/kernels/test_kernels_config.py](tests/integrations/kernels/test_kernels_config.py)
- [tests/utils/lora/test_merge_lora.py](tests/utils/lora/test_merge_lora.py)
- [tests/utils/schemas/validation/test_config_validators.py](tests/utils/schemas/validation/test_config_validators.py)

</details>



## Purpose and Scope

This page details how Axolotl implements Parameter-Efficient Fine-Tuning (PEFT) methods, focusing on LoRA (Low-Rank Adaptation), QLoRA (Quantized LoRA), MixLoRA (Mixture-of-Experts LoRA), adapter loading workflows, custom Triton kernel optimizations, memory-efficient adapter merging (`axolotl merge-lora`), and the underlying Pydantic configuration schemas.

For non-adapter full fine-tuning, consult [Training Orchestration](#3.1). For preference optimization methods (like DPO or GRPO) that leverage adapters, refer to [RLHF & Preference Training](#3.6).

---

## Overview & Architecture

PEFT methods minimize memory overhead and accelerate fine-tuning by restricting gradient updates to a small subset of model weights. Axolotl integrates directly with Hugging Face `peft` while supplying custom model patching, quantization metadata guards, optimized Triton kernels, and sharded merging pipelines.

### Natural Language to Code Entity Space: PEFT Initialization

```mermaid
graph TD
    YAML["YAML Configuration<br/>(AxolotlInputConfig)"] --> LoadAdapter["_build_peft_lora_config()<br/>(src/axolotl/loaders/adapter.py)"]
    
    subgraph "Model & Adapter Loading"
        LoadAdapter --> FindLinear["find_all_linear_names()<br/>(src/axolotl/loaders/adapter.py)"]
        LoadAdapter --> TaskType["_get_peft_task_type()<br/>(src/axolotl/loaders/adapter.py)"]
        LoadAdapter --> MetaPatch["setup_quantized_meta_for_peft()<br/>(src/axolotl/loaders/adapter.py)"]
        LoadAdapter --> ClipPatch["_patch_peft_clippable_linear()<br/>(src/axolotl/loaders/adapter.py)"]
    end
    
    MetaPatch --> PeftModel["get_peft_model()<br/>(peft library)"]
    ClipPatch --> PeftModel
    FindLinear --> PeftModel
    TaskType --> PeftModel
```

Sources: [src/axolotl/utils/schemas/peft.py:32-152](), [src/axolotl/loaders/adapter.py:39-200]()

---

## LoRA Configuration & Pydantic Schema

Axolotl validates all adapter settings through the `LoraConfig` Pydantic model (`src/axolotl/utils/schemas/peft.py`). Core parameters govern rank, scaling, quantization integration, and precision choices.

### Key Configuration Fields

- **`adapter`**: Selects the adapter type (`"lora"`, `"qlora"`, `"mixlora"`, or `null` for full fine-tuning) [src/axolotl/utils/schemas/peft.py:50-55]().
- **`lora_r` / `lora_alpha`**: Controls the intrinsic rank and scaling factor $\alpha$ for adaptation matrices [src/axolotl/utils/schemas/peft.py:69-70]().
- **`lora_target_modules` / `lora_target_linear`**: Target specific module names via regex or automatically discover all linear layers (`find_all_linear_names`) [src/axolotl/loaders/adapter.py:59-76](), [src/axolotl/utils/schemas/peft.py:72-77]().
- **`lora_fp32_gradients`**: Opt-in boolean maintaining trainable LoRA parameters and accumulated gradients in `FP32` across single-device, DDP, and FSDP2 setups [docs/lora_optims.qmd:143-157]().
- **`lora_rank_pattern` / `lora_alpha_pattern`**: Dictionaries mapping regular expressions to module-specific rank/alpha overrides [docs/lora.qmd:6-19]().

Sources: [src/axolotl/utils/schemas/peft.py:32-152](), [docs/lora.qmd:6-45](), [docs/lora_optims.qmd:143-176]()

---

## Adapter Loading Process

When initializing an adapter-backed model, Axolotl executes a structured loading sequence inside `src/axolotl/loaders/adapter.py`:

1. **Quantization Metadata Guard**: For 4-bit models (`load_in_4bit`), `setup_quantized_meta_for_peft()` replaces `quant_state.to` with a dummy method to prevent PEFT from prematurely migrating quantization states to the `meta` device [src/axolotl/loaders/adapter.py:39-49](). Training resumption restores the original method via `setup_quantized_peft_meta_for_training()` [src/axolotl/loaders/adapter.py:51-57]().
2. **Linear Layer Discovery**: If `lora_target_linear` is enabled, `find_all_linear_names()` scans the model for `bitsandbytes` linear layers and standard `torch.nn.Linear` modules while stripping output embedding heads in 16-bit configurations [src/axolotl/loaders/adapter.py:59-76]().
3. **Model Architecture Patches**: Special wrappers such as `_patch_peft_clippable_linear()` intercept non-standard modules (e.g., Gemma4's `Gemma4ClippableLinear`) and redirect LoRA injection to the inner `.linear` child [src/axolotl/loaders/adapter.py:79-134]().
4. **Task Type Resolution**: `_get_peft_task_type()` inspects model class names to map appropriate PEFT `TaskType` enums (`CAUSAL_LM`, `SEQ_CLS`, `TOKEN_CLS`) [src/axolotl/loaders/adapter.py:136-149]().

Sources: [src/axolotl/loaders/adapter.py:39-200]()

---

## LoRA Optimizations & Triton Kernels

Axolotl embeds custom autograd functions and Triton kernels (inspired by Unsloth) to accelerate forward and backward passes through operator fusion [docs/lora_optims.qmd:6-12]().

### Configuration and Activation Kernels

Enabled via configuration flags in your YAML:
```yaml
lora_mlp_kernel: true
lora_qkv_kernel: true
lora_o_kernel: true
```
These parameters swap standard projection blocks for fused Triton equivalents in supported architectures (`llama`, `mistral`, `qwen2`, `gemma`, `gemma2`, `gemma3`) [docs/lora_optims.qmd:16-21, 75-86](). 

### FP32 Gradient Accumulation
Setting `lora_fp32_gradients: true` ensures that LoRA parameters and gradient accumulators run in `FP32` precision while keeping base model weights frozen in their native compute dtype [docs/lora_optims.qmd:143-157](). Fused QKV, output, gated-MLP, and GatedDeltaNet kernels retain `FP32` gradient reduction outputs without materializing full-size `FP32` activation copies [docs/lora_optims.qmd:159-172]().

Sources: [docs/lora_optims.qmd:1-176]()

---

## MixLoRA Integration

MixLoRA introduces Mixture-of-Experts (MoE) routing to LoRA fine-tuning by replacing Feed-Forward Network (FFN) blocks with parallel LoRA experts managed by a trainable router, while keeping standard attention adapters operating via PEFT [src/axolotl/integrations/mixlora/README.md:3-5]().

### Usage and Configuration
To enable MixLoRA, register the plugin and specify expert counts [src/axolotl/integrations/mixlora/README.md:17-43]():
```yaml
plugins:
  - axolotl.integrations.mixlora.MixLoraPlugin

adapter: mixlora
mixlora_num_experts: 8
mixlora_top_k: 2
mixlora_router_aux_loss_coef: 0.01
```

### Implementation Details
- **Model Patching**: `patch_model_with_mixlora()` scans transformer layers for SwiGLU FFN patterns (`gate_proj`, `up_proj`, `down_proj`) and swaps them out for `MixLoraFFN` modules [src/axolotl/integrations/mixlora/patching.py:37-79]().
- **Merging Constraint**: `merge-lora` is unsupported for `adapter: mixlora`; trained checkpoints must be loaded directly via `lora_model_dir` [src/axolotl/cli/merge_lora.py:30-35](), [src/axolotl/integrations/mixlora/README.md:50]().

Sources: [src/axolotl/integrations/mixlora/plugin.py:22-35](), [src/axolotl/integrations/mixlora/README.md:1-64](), [src/axolotl/integrations/mixlora/patching.py:37-178]()

---

## Merge LoRA Workflow

The `axolotl merge-lora` CLI command consolidates trained LoRA adapters back into the base model weights [src/axolotl/cli/merge_lora.py:1-23]().

### Natural Language to Code Entity Space: Merge Pipeline

```mermaid
graph TD
    CLI["axolotl merge-lora"] --> DoMerge["do_merge_lora()<br/>(src/axolotl/cli/merge_lora.py)"]
    
    DoMerge --> CheckMix["adapter == mixlora?"]
    CheckMix -- Yes --> RaiseErr["NotImplementedError"]
    CheckMix -- No --> ResolveMethod["resolve_lora_merge_method()<br/>(src/axolotl/cli/merge_lora.py)"]
    
    ResolveMethod --> MethodChoice{Merge Method}
    
    MethodChoice -- legacy --> LegacyPath["_do_merge_lora_legacy()<br/>(src/axolotl/cli/merge_lora.py)"]
    MethodChoice -- memory_efficient --> EfficientPath["_do_merge_lora_efficient()<br/>(src/axolotl/cli/merge_lora.py)"]
    
    LegacyPath --> MergeUnload["model.merge_and_unload()"]
    EfficientPath --> ShardMerge["merge_lora_sharded_efficient()<br/>(src/axolotl/cli/utils/lora_merge.py)"]
```

Sources: [src/axolotl/cli/merge_lora.py:23-55](), [src/axolotl/cli/utils/lora_merge.py:1-25]()

### Merge Strategies
- **Legacy Merge (`_do_merge_lora_legacy`)**: Loads the entire model into memory and invokes `model.merge_and_unload()` [src/axolotl/cli/merge_lora.py:57-66](). Incompatible with staged `torchao` NF4 training [src/axolotl/cli/merge_lora.py:43-49]().
- **Memory-Efficient Merge (`_do_merge_lora_efficient`)**: Processes checkpoints shard-by-shard via `merge_lora_sharded_efficient()` without materializing the full model simultaneously [src/axolotl/cli/merge_lora.py:119-173](). Supports standard LoRA, RSLoRA, and DoRA [src/axolotl/cli/merge_lora.py:124]().

Sources: [src/axolotl/cli/merge_lora.py:23-173](), [src/axolotl/cli/utils/lora_merge.py:1-105]()

---

## PEFT Schema Summary

| Feature / Setting | YAML Key | Implementation Reference |
|-------------------|----------|--------------------------|
| 8-bit Quantization | `load_in_8bit` | `src/axolotl/utils/schemas/peft.py:35-40` |
| 4-bit Quantization | `load_in_4bit` | `src/axolotl/utils/schemas/peft.py:41-43` |
| NF4 Backend | `nf4_backend` | `src/axolotl/utils/schemas/peft.py:45-48` |
| DoRA Support | `peft_use_dora` | `src/axolotl/utils/schemas/peft.py:105-107` |
| RSLoRA Support | `peft_use_rslora` | `src/axolotl/utils/schemas/peft.py:108-110` |
| Trainable Tokens | `peft_trainable_token_indices` | `src/axolotl/utils/schemas/peft.py:121-130` |
| FP32 Gradients | `lora_fp32_gradients` | `src/axolotl/utils/schemas/peft.py:140-145` |
| Rank / Alpha Patterns | `lora_rank_pattern` / `lora_alpha_pattern` | `src/axolotl/utils/schemas/peft.py:84-95` |

Sources: [src/axolotl/utils/schemas/peft.py:32-152]()

---

# Page: RLHF & Preference Training

# RLHF & Preference Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/grpo.qmd](docs/grpo.qmd)
- [docs/rlhf.qmd](docs/rlhf.qmd)
- [docs/vllm_serving.qmd](docs/vllm_serving.qmd)
- [src/axolotl/cli/vllm_serve.py](src/axolotl/cli/vllm_serve.py)
- [src/axolotl/core/builders/rl.py](src/axolotl/core/builders/rl.py)
- [src/axolotl/core/trainers/dpo/__init__.py](src/axolotl/core/trainers/dpo/__init__.py)
- [src/axolotl/core/trainers/dpo/args.py](src/axolotl/core/trainers/dpo/args.py)
- [src/axolotl/core/trainers/dpo/trainer.py](src/axolotl/core/trainers/dpo/trainer.py)
- [src/axolotl/core/trainers/grpo/__init__.py](src/axolotl/core/trainers/grpo/__init__.py)
- [src/axolotl/core/trainers/grpo/trainer.py](src/axolotl/core/trainers/grpo/trainer.py)
- [src/axolotl/monkeypatch/trainer/trl_vllm.py](src/axolotl/monkeypatch/trainer/trl_vllm.py)
- [src/axolotl/prompt_strategies/base.py](src/axolotl/prompt_strategies/base.py)
- [src/axolotl/prompt_strategies/bradley_terry/chat_template.py](src/axolotl/prompt_strategies/bradley_terry/chat_template.py)
- [src/axolotl/prompt_strategies/dpo/__init__.py](src/axolotl/prompt_strategies/dpo/__init__.py)
- [src/axolotl/prompt_strategies/dpo/chat_template.py](src/axolotl/prompt_strategies/dpo/chat_template.py)
- [src/axolotl/prompt_strategies/dpo/chatml.py](src/axolotl/prompt_strategies/dpo/chatml.py)
- [src/axolotl/prompt_strategies/dpo/user_defined.py](src/axolotl/prompt_strategies/dpo/user_defined.py)
- [src/axolotl/prompt_strategies/dpo/zephyr.py](src/axolotl/prompt_strategies/dpo/zephyr.py)
- [src/axolotl/prompt_strategies/kto/__init__.py](src/axolotl/prompt_strategies/kto/__init__.py)
- [src/axolotl/prompt_strategies/kto/chatml.py](src/axolotl/prompt_strategies/kto/chatml.py)
- [src/axolotl/prompt_strategies/kto/llama3.py](src/axolotl/prompt_strategies/kto/llama3.py)
- [src/axolotl/prompt_strategies/kto/user_defined.py](src/axolotl/prompt_strategies/kto/user_defined.py)
- [src/axolotl/prompt_strategies/orpo/__init__.py](src/axolotl/prompt_strategies/orpo/__init__.py)
- [src/axolotl/prompt_strategies/orpo/chat_template.py](src/axolotl/prompt_strategies/orpo/chat_template.py)
- [src/axolotl/utils/schemas/deprecated.py](src/axolotl/utils/schemas/deprecated.py)
- [src/axolotl/utils/schemas/trl.py](src/axolotl/utils/schemas/trl.py)
- [src/axolotl/utils/schemas/vllm.py](src/axolotl/utils/schemas/vllm.py)
- [tests/cli/test_cli_vllm_serve.py](tests/cli/test_cli_vllm_serve.py)
- [tests/e2e/multigpu/solo/test_grpo.py](tests/e2e/multigpu/solo/test_grpo.py)
- [tests/e2e/test_dpo.py](tests/e2e/test_dpo.py)
- [tests/prompt_strategies/test_dpo_chat_templates.py](tests/prompt_strategies/test_dpo_chat_templates.py)
- [tests/prompt_strategies/test_dpo_user_defined.py](tests/prompt_strategies/test_dpo_user_defined.py)
- [tests/prompt_strategies/test_kto_chatml.py](tests/prompt_strategies/test_kto_chatml.py)
- [tests/prompt_strategies/test_kto_llama3.py](tests/prompt_strategies/test_kto_llama3.py)
- [tests/prompt_strategies/test_kto_user_defined.py](tests/prompt_strategies/test_kto_user_defined.py)
- [tests/utils/test_grpo_rw_fnc.py](tests/utils/test_grpo_rw_fnc.py)

</details>



## Purpose and Scope
This page documents Axolotl's support for Reinforcement Learning from Human Feedback (RLHF) and preference-based training algorithms. These methods optimize language models using preference data (paired chosen/rejected responses, binary feedback, or verifiable programmatic rewards) rather than standard supervised fine-tuning (SFT). Axolotl wraps around the [TRL](https://github.com/huggingface/trl) library while introducing custom trainers, specialized strategies (`GRPOStrategy`, `DPOStrategy`), and deep integrations for vLLM rollout generation and context-parallel training.

Sources: [docs/rlhf.qmd:1-31](), [src/axolotl/core/builders/rl.py:1-29]()

---

## Supported Preference Algorithms & Strategy Classes

Axolotl implements a strategy pattern via `HFRLTrainerBuilder` [src/axolotl/core/builders/rl.py:28-102]() and dedicated strategy classes to map configuration flags to Hugging Face TRL and custom Axolotl trainers:

| Algorithm | Configuration Value | Description | Strategy Class / Trainer Class |
|-----------|-------------------|-------------|--------------------------------|
| DPO | `rl: dpo` | Direct Preference Optimization | `DPOStrategy` / `AxolotlDPOTrainer` [src/axolotl/core/trainers/dpo/__init__.py:7-12]() |
| IPO | `rl: ipo` | Identity Preference Optimization | `DPOStrategy` / `AxolotlDPOTrainer` [src/axolotl/core/trainers/dpo/__init__.py:7-12]() |
| KTO | `rl: kto` | Kahneman-Tversky Optimization | `AxolotlKTOTrainer` [src/axolotl/core/builders/rl.py:80-81]() |
| SimPO | `rl: simpo` | Simple Preference Optimization | `AxolotlCPOTrainer` (CPO-based) [src/axolotl/core/builders/rl.py:82-83]() |
| ORPO | `rl: orpo` | Odds Ratio Preference Optimization | `AxolotlORPOTrainer` [src/axolotl/core/builders/rl.py:78-79]() |
| GRPO | `rl: grpo` | Group Relative Policy Optimization | `GRPOStrategy` / `AxolotlGRPOTrainer` [src/axolotl/core/trainers/grpo/__init__.py:28-58]() |
| GDPO | `rl: gdpo` | Group Reward-Decoupled Policy Optimization | `GRPOStrategy` / `AxolotlGRPOTrainer` [src/axolotl/core/builders/rl.py:24-58]() |
| EBFT | `rl: ebft` | Energy-Based Fine-Tuning | `EBFTStrategy` [src/axolotl/core/builders/rl.py:84-88]() |

Sources: [src/axolotl/core/builders/rl.py:54-90](), [src/axolotl/core/trainers/dpo/__init__.py:7-18](), [src/axolotl/core/trainers/grpo/__init__.py:28-58]()

---

## Training Orchestration & Trainer Builders

The `HFRLTrainerBuilder` class acts as the factory for instantiating RL trainers, building training arguments, and aggregating callbacks such as `QATCallback` [src/axolotl/core/builders/rl.py:28-37](). 

Depending on `cfg.rl`, `_get_trainer_cls` resolves the target trainer class and passes model references (such as `self.model_ref` for DPO/IPO) [src/axolotl/core/builders/rl.py:43-90]().

### Pipeline Architecture: Natural Language Space to Code Entity Space

```mermaid
flowchart TD
    YAML["YAMLConfig (rl: grpo/dpo/simpo)"] --> Builder["HFRLTrainerBuilder (core/builders/rl.py)"]
    
    subgraph "Trainer Selection Logic"
        Builder --> StratSelect{"Check self.cfg.rl"}
        StratSelect -- "RLType.GRPO / GDPO" --> GRPOStrat["GRPOStrategy (core/trainers/grpo/__init__.py)"]
        StratSelect -- "RLType.DPO / IPO" --> DPOStrat["DPOStrategy (core/trainers/dpo/__init__.py)"]
        StratSelect -- "RLType.SIMPO" --> CPO["AxolotlCPOTrainer (core/trainers/trl.py)"]
        StratSelect -- "RLType.ORPO" --> ORPO["AxolotlORPOTrainer (core/trainers/trl.py)"]
        StratSelect -- "RLType.KTO" --> KTO["AxolotlKTOTrainer (core/trainers/trl.py)"]
    end
    
    GRPOStrat --> GRPOTrainer["AxolotlGRPOTrainer / AxolotlAsyncGRPOTrainer (core/trainers/grpo/trainer.py)"]
    DPOStrat --> DPOTrainer["AxolotlDPOTrainer (core/trainers/dpo/trainer.py)"]
    
    subgraph "Tokenization & Data Flow"
        DPOTrainer --> Tokenize["AxolotlDPOTrainer._tokenize (core/trainers/dpo/trainer.py)"]
        Tokenize --> RemoveBOS["remove_double_bos_token (utils/data/utils.py)"]
    end
```

Sources: [src/axolotl/core/builders/rl.py:28-102](), [src/axolotl/core/trainers/dpo/trainer.py:59-91](), [src/axolotl/core/trainers/grpo/__init__.py:28-59]()

---

## Preference Dataset Preparation & Chat Templates

Preference datasets require specific structures (paired prompts with `chosen` and `rejected` targets, or binary outcomes for KTO). Axolotl provides prompt strategies inside `src/axolotl/prompt_strategies/dpo/` and related directories to convert raw records into tokenized sequences.

### Chat Template Strategy
The `chat_template.default` and `chat_template.argilla_chat` handlers extract chat messages, map roles (`user`, `assistant`, `system`), and apply Jinja chat templates via `tokenizer.apply_chat_template` [src/axolotl/prompt_strategies/dpo/chat_template.py:10-140]().

```yaml
datasets:
  - path: argilla/ultrafeedback-binarized-preferences
    type: chat_template.default
    field_messages: "messages"
    field_chosen: "chosen"
    field_rejected: "rejected"
    roles:
      user: ["user"]
      assistant: ["assistant"]
      system: ["system"]
```

Sources: [docs/rlhf.qmd:241-260](), [src/axolotl/prompt_strategies/dpo/chat_template.py:10-130]()

---

## GRPO & vLLM Integration

Group Relative Policy Optimization (GRPO) generates multiple completions (rollouts) per prompt using either the policy model directly or an external vLLM server. 

### vLLM Configuration & Argument Mapping
`GRPOStrategy.get_vllm_kwargs` maps `trl.vllm_*` and the top-level `vllm:` configuration block onto TRL's vLLM training arguments [src/axolotl/core/trainers/grpo/__init__.py:69-96]().

```yaml
rl: grpo
trl:
  use_vllm: true
  vllm_mode: "colocate"
  num_generations: 4
  max_completion_length: 256
  reward_funcs: ["rewards.rand_reward_func"]
vllm:
  gpu_memory_utilization: 0.8
  tensor_parallel_size: 1
```

### Rollout Pipeline: Natural Language Space to Code Entity Space

```mermaid
flowchart LR
    subgraph "Configuration Space"
        YAMLConfig["YAML Config (trl.use_vllm: true)"] --> Strategy["GRPOStrategy.set_training_args_kwargs (core/trainers/grpo/__init__.py)"]
    end

    subgraph "Execution & Serving Space"
        Strategy --> VLLMKwargs["GRPOStrategy.get_vllm_kwargs"]
        VLLMKwargs --> VLLMServer["do_vllm_serve / vLLM Server (cli/vllm_serve.py)"]
        VLLMServer --> Trainer["AxolotlGRPOTrainer (core/trainers/grpo/trainer.py)"]
        Trainer --> Rollouts["Generate Completions & Compute Rewards"]
    end
```

Sources: [src/axolotl/core/trainers/grpo/__init__.py:68-116](), [src/axolotl/cli/vllm_serve.py:190-204](), [src/axolotl/core/trainers/grpo/trainer.py:57-74]()

---

## Reward Modelling & Custom Rewards

Axolotl supports both offline reward model training and online programmatic reward evaluation for GRPO.
- **Reward Functions (GRPO)**: Python callables specified via `trl.reward_funcs` in the configuration are dynamically loaded and evaluated against generated completions.
- **Async GRPO Training**: Enabling `async_prefetch` or `use_data_producer` instantiates `AxolotlAsyncGRPOTrainer`, decoupling rollout generation from gradient updates [src/axolotl/core/builders/rl.py:60-66](), [src/axolotl/core/trainers/grpo/trainer.py:76-88]().

Sources: [src/axolotl/core/builders/rl.py:57-73](), [src/axolotl/utils/schemas/trl.py:57-68](), [src/axolotl/core/trainers/grpo/trainer.py:76-88]()

---

# Page: ReLoRA Training

# ReLoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/monkeypatch/relora.py](src/axolotl/monkeypatch/relora.py)
- [tests/e2e/solo/test_relora_llama.py](tests/e2e/solo/test_relora_llama.py)

</details>



## Purpose and Scope

This document describes ReLoRA (Restart Low-Rank Adaptation) training in Axolotl, a technique for periodically merging LoRA adapter weights into the base model and resetting the adapters during fine-tuning. This approach aims to improve training efficiency and model quality by allowing the model to escape local minima through periodic restarts.

This page covers the ReLoRA callback implementation, configuration, and training lifecycle. For general LoRA/QLoRA adapter loading, see [PEFT & LoRA Fine-tuning](3.5). For trainer setup and callback integration, see [Trainer Setup & Builders](3.4).

**Sources:** [src/axolotl/monkeypatch/relora.py:1-2]()

---

## Overview

ReLoRA implements the training procedure from the [ReLoRA paper](https://arxiv.org/abs/2307.05695), excluding the initial full fine-tune phase. The technique works by:

1. Training with LoRA adapters for a fixed number of steps.
2. Merging the LoRA weights into the base model parameters.
3. Resetting the LoRA adapters to their initial state.
4. Pruning the optimizer state to reduce memory overhead or clearing it for restarts.
5. Continuing training from the merged model.

This creates a "jagged" training schedule where the model periodically restarts with an updated base, potentially finding better solutions than continuous LoRA training.

### ReLoRA Training Cycle

```mermaid
stateDiagram-v2
    [*] --> LoadBaseModel: "Initialize"
    LoadBaseModel --> TrainLoRA: "Start training"
    TrainLoRA --> CheckStep: "Every step"
    CheckStep --> TrainLoRA: "Not restart step"
    CheckStep --> MergeWeights: "At restart step (jagged_restart_steps)"
    MergeWeights --> ResetAdapters: "Merge LoRA → Base"
    ResetAdapters --> PruneOptimizer: "Reinitialize LoRA (reinit=True)"
    PruneOptimizer --> SaveCheckpoint: "Apply pruning (magnitude/random/reset)"
    SaveCheckpoint --> TrainLoRA: "Continue training"
    TrainLoRA --> FinalMerge: "Training complete"
    FinalMerge --> [*]
    
    note right of MergeWeights
        Handled by ReLoRACallback.on_step_begin()
    end note
    
    note right of PruneOptimizer
        Zeros out optimizer states
        via reset_optimizer()
    end note
```

**Sources:** [src/axolotl/monkeypatch/relora.py:1-40](), [src/axolotl/monkeypatch/relora.py:114-181]()

---

## Configuration Parameters

ReLoRA training is configured through the following parameters in the YAML configuration:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `relora` | `bool` | Yes | Must be set to `true` to enable ReLoRA logic. |
| `jagged_restart_steps` | `int` | Yes | Number of training steps between LoRA restarts. |
| `relora_cpu_offload` | `bool` | No | Whether to offload weight merging operations to CPU to save GPU memory. |
| `relora_prune_ratio` | `float` | No | Pruning ratio for optimizer states (default: 0.9). |
| `relora_prune_method` | `str` | No | Method for pruning: `magnitude`, `random`, or `reset`. |
| `load_in_4bit` or `load_in_8bit` | `bool` | No | Enable quantized training (affects merge behavior). |
| `base_model` | `str` | Yes | Must be a local path or downloadable for ReLoRA. |

### Example Configuration

An example for Llama-2 7B with 4-bit QLoRA and ReLoRA:

```yaml
base_model: NousResearch/Llama-2-7b-hf
adapter: qlora
lora_r: 8
lora_alpha: 16
load_in_4bit: true

# ReLoRA specific settings
relora: true
relora_prune_ratio: 0.9
relora_prune_method: magnitude
relora_cpu_offload: false
jagged_restart_steps: 150
jagged_restart_warmup_steps: 10
```

**Sources:** [src/axolotl/monkeypatch/relora.py:117-130](), [tests/e2e/solo/test_relora_llama.py:22-69]()

---

## Callback Lifecycle

The `ReLoRACallback` class integrates with the Hugging Face `Trainer` through lifecycle hooks to manage the merge-and-restart process.

### Callback Integration Architecture

```mermaid
graph TB
    Trainer["transformers.Trainer"]
    Callback["axolotl.monkeypatch.relora.ReLoRACallback"]
    
    subgraph "Lifecycle Hooks"
        OnTrainBegin["on_train_begin()<br/>Handle resume_from_checkpoint"]
        OnStepBegin["on_step_begin()<br/>Periodic merge & reset"]
        OnSave["on_save()<br/>Move full weights to checkpoint"]
        OnLog["on_log()<br/>Track num_lora_restarts"]
        OnTrainEnd["on_train_end()<br/>Final merge & save"]
    end
    
    subgraph "Core Logic (relora.py)"
        LoadWeights["load_weight_checkpoint()"]
        MergeAndSave["merge_and_save()"]
        ResetOpt["reset_optimizer()"]
        Pruning["magnitude_pruning_() / random_pruning_()"]
    end
    
    Trainer --> Callback
    Callback --> OnTrainBegin
    Callback --> OnStepBegin
    Callback --> OnSave
    Callback --> OnLog
    Callback --> OnTrainEnd
    
    OnTrainBegin --> LoadWeights
    OnStepBegin --> MergeAndSave
    OnStepBegin --> ResetOpt
    ResetOpt --> Pruning
    OnSave --> MergeAndSave
    OnTrainEnd --> MergeAndSave
```

**Sources:** [src/axolotl/monkeypatch/relora.py:114-253]()

### on_train_begin

Executed at the start of training. If `resume_from_checkpoint` is provided, it attempts to load adjusted base weights from a `relora` subdirectory within the checkpoint folder using `load_weight_checkpoint`.

**Sources:** [src/axolotl/monkeypatch/relora.py:135-152]()

### on_step_begin

The core logic of ReLoRA occurs here. Every `jagged_restart_steps`:

1. **Adapter Save**: The current LoRA state is saved to the checkpoint directory under `/adapter`.
2. **Weight Merge**: `merge_and_save()` is called to fold the current LoRA weights into the base model weights.
3. **Optimizer Reset**: `reset_optimizer()` is triggered to clear the momentum of the LoRA parameters, preventing previous gradients from interfering with the new "restart" phase.
4. **Counter Increment**: `num_lora_restarts` is incremented.

**Sources:** [src/axolotl/monkeypatch/relora.py:154-181]()

### on_save

Handles the persistence of the full model weights. For quantized models, it ensures that the latest full parameter save is copied into the newest checkpoint folder so that standard checkpoint rotation (pruning old checkpoints) does not delete the only copy of the current base weights.

**Sources:** [src/axolotl/monkeypatch/relora.py:183-219]()

### on_train_end

Performs a final `merge_and_save()` to the output directory to ensure the final artifact is a fully merged model rather than just an adapter.

**Sources:** [src/axolotl/monkeypatch/relora.py:232-253]()

---

## Weight Merging Process

The `merge_and_save()` function handles the critical operation of merging LoRA adapter weights into the base model. The process differs based on quantization:

### Merge Process Flow

```mermaid
flowchart TD
    Start["merge_and_save()"]
    FindMods["find_lora_modules()<br/>Locate all LoRA layers"]
    CheckQuant{"Quantized?"}
    
    subgraph "Non-Quantized Path"
        SimpleUpdate["For each module:<br/>weight += get_delta_weight()"]
        CheckReinit1{"reinit?"}
        ResetLora1["reset_lora_parameters()"]
        Done1["Return (no save needed)"]
    end
    
    subgraph "Quantized Path"
        LoadShards["Load shards from model_src<br/>using sharded_paths()"]
        IterateShards["For each shard file"]
        LoadTensors["Load tensors from shard<br/>(safetensors or pytorch)"]
        ComputeDelta["lora_delta_weight()"]
        AddDelta["new_weight = orig_weight + delta"]
        SaveShard["save_file() to model_dst"]
        UpdateModel["update_weights()<br/>Requantize and load"]
        CheckReinit2{"reinit?"}
        ResetLora2["reset_lora_parameters()"]
        SaveIndex["Save .index.json if sharded"]
    end
    
    Start --> FindMods
    FindMods --> CheckQuant
    CheckQuant -->|"No"| SimpleUpdate
    CheckQuant -->|"Yes"| LoadShards
    
    SimpleUpdate --> CheckReinit1
    CheckReinit1 -->|"Yes"| ResetLora1
    CheckReinit1 -->|"No"| Done1
    ResetLora1 --> Done1
    
    LoadShards --> IterateShards
    IterateShards --> LoadTensors
    LoadTensors --> ComputeDelta
    ComputeDelta --> AddDelta
    AddDelta --> SaveShard
    SaveShard --> UpdateModel
    UpdateModel --> CheckReinit2
    CheckReinit2 -->|"Yes"| ResetLora2
    CheckReinit2 -->|"No"| SaveIndex
    ResetLora2 --> SaveIndex
```

**Sources:** [src/axolotl/monkeypatch/relora.py:331-419]()

### LoRA Delta Weight Calculation

For quantized LoRA layers (4-bit or 8-bit), the delta weight is computed in `lora_delta_weight()` as:

```
delta_weight = (lora_B @ lora_A) * scaling
```

Where `lora_B` and `lora_A` are the LoRA adapter matrices and `scaling` is the LoRA scaling factor. This computation is performed on CPU if `cpu_offload=True` to reduce GPU memory pressure.

**Sources:** [src/axolotl/monkeypatch/relora.py:271-287]()

---

## Optimizer Reset and Pruning

The `reset_optimizer()` function reduces memory overhead and clears stale momentum by pruning optimizer state tensors based on the selected method.

### Pruning Methods

| Method | Implementation | Description |
|--------|----------------|-------------|
| `magnitude` | `magnitude_pruning_` | Zeros the lowest fraction of values by absolute magnitude. |
| `random` | `random_pruning_` | Zeros a random fraction of values. |
| `reset` | `random_pruning_` | Performs random pruning using the configured `relora_prune_ratio`. |

**Sources:** [src/axolotl/monkeypatch/relora.py:64-83]()

### Magnitude Pruning Implementation

The `magnitude_pruning_` function zeros out optimizer state values below a magnitude threshold determined by `torch.quantile`:

```python
# From magnitude_pruning_ function
threshold = torch.quantile(tensor_magnitude.flatten().to(dtype=torch.float32), prune_ratio)
mask = tensor_magnitude > threshold
tensor.mul_(mask.to(dtype=tensor.dtype))  # In-place zeroing
```

With `relora_prune_ratio: 0.9`, this retains only the top 10% of values by magnitude.

**Sources:** [src/axolotl/monkeypatch/relora.py:36-45]()

### Supported Optimizers

The callback identifies optimizer state keys based on the optimizer type in `on_step_begin`:

| Optimizer | State Keys Pruned |
|-----------|------------|
| Adam, AdamW | `exp_avg`, `exp_avg_sq` |
| 8-bit Adam (BnB) | `exp_avg`, `exp_avg_sq`, `state1`, `state2` |

**Sources:** [src/axolotl/monkeypatch/relora.py:172-177]()

---

## Checkpoint Management

ReLoRA maintains specialized checkpoint subdirectories to ensure training can be resumed and the final model is usable.

### Checkpoint Structure

```
output_dir/
├── checkpoint-{step}/
│   ├── adapter/              # LoRA adapter weights (saved every restart)
│   │   ├── adapter_config.json
│   │   └── adapter_model.safetensors
│   └── relora/               # Full merged model weights
│       ├── model.safetensors (or sharded .safetensors)
│       └── model.safetensors.index.json
└── final_model/              # Final merged output after training ends
```

**Sources:** [src/axolotl/monkeypatch/relora.py:166-170](), [src/axolotl/monkeypatch/relora.py:186-192](), [src/axolotl/monkeypatch/relora.py:194-202]()

---

## Key Classes and Functions

| Symbol | Location | Purpose |
|--------|----------|---------|
| `ReLoRACallback` | [src/axolotl/monkeypatch/relora.py:114]() | Main callback implementing the ReLoRA lifecycle hooks. |
| `reset_optimizer` | [src/axolotl/monkeypatch/relora.py:64]() | Logic for clearing optimizer states of LoRA parameters. |
| `magnitude_pruning_` | [src/axolotl/monkeypatch/relora.py:36]() | Utility for zeroing out small-magnitude optimizer values. |
| `random_pruning_` | [src/axolotl/monkeypatch/relora.py:49]() | Utility for zeroing out random optimizer values. |
| `merge_and_save` | [src/axolotl/monkeypatch/relora.py:331]() | Handles weight merging for both full-precision and quantized models. |
| `update_weights` | [src/axolotl/monkeypatch/relora.py:306]() | Low-level weight injection for quantized `Linear4bit` or `Linear8bitLt` layers. |
| `lora_delta_weight` | [src/axolotl/monkeypatch/relora.py:271]() | Mathematically reconstructs the full delta from LoRA A and B matrices. |

**Sources:** [src/axolotl/monkeypatch/relora.py:1-438]()

---

# Page: Multimodal & Vision-Language Models

# Multimodal & Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/multimodal.qmd](docs/multimodal.qmd)
- [docs/scripts/examples-allowlist.yml](docs/scripts/examples-allowlist.yml)
- [examples/archived/deepcoder/deepcoder-14B-preview-lora.yml](examples/archived/deepcoder/deepcoder-14B-preview-lora.yml)
- [examples/deepcogito/cogito-v1-preview-llama-3B-lora.yml](examples/deepcogito/cogito-v1-preview-llama-3B-lora.yml)
- [examples/deepcogito/cogito-v1-preview-qwen-14B-lora.yml](examples/deepcogito/cogito-v1-preview-qwen-14B-lora.yml)
- [examples/gemma3n/gemma-3n-e2b-qlora.yml](examples/gemma3n/gemma-3n-e2b-qlora.yml)
- [examples/gemma3n/gemma-3n-e2b-vision-audio-qlora.yml](examples/gemma3n/gemma-3n-e2b-vision-audio-qlora.yml)
- [examples/gemma3n/gemma-3n-e2b-vision-qlora.yml](examples/gemma3n/gemma-3n-e2b-vision-qlora.yml)
- [examples/llama-3-vision/lora-11b.yaml](examples/llama-3-vision/lora-11b.yaml)
- [examples/llava/lora-7b.yaml](examples/llava/lora-7b.yaml)
- [examples/ministral3/README.md](examples/ministral3/README.md)
- [examples/phi/lora-3.5.yaml](examples/phi/lora-3.5.yaml)
- [examples/pixtral/lora-12b.yml](examples/pixtral/lora-12b.yml)
- [examples/qwen2-vl/lora-7b.yaml](examples/qwen2-vl/lora-7b.yaml)
- [examples/qwen2_5-vl/lora-7b.yaml](examples/qwen2_5-vl/lora-7b.yaml)
- [examples/qwen3-next/qwen3-next-80b-a3b-nvfp4-lora.yaml](examples/qwen3-next/qwen3-next-80b-a3b-nvfp4-lora.yaml)
- [examples/qwen3/30b-a3b-nvfp4-lora.yaml](examples/qwen3/30b-a3b-nvfp4-lora.yaml)
- [examples/qwen3/README.md](examples/qwen3/README.md)
- [examples/shieldstral/README.md](examples/shieldstral/README.md)
- [examples/shieldstral/shieldstral-3b-lora.yaml](examples/shieldstral/shieldstral-3b-lora.yaml)
- [examples/shieldstral/shieldstral-3b-vision-lora.yaml](examples/shieldstral/shieldstral-3b-vision-lora.yaml)
- [src/axolotl/integrations/kernels/adapters/glm_moe_dsa.py](src/axolotl/integrations/kernels/adapters/glm_moe_dsa.py)
- [src/axolotl/integrations/kernels/adapters/qwen3_moe.py](src/axolotl/integrations/kernels/adapters/qwen3_moe.py)
- [src/axolotl/integrations/liger/plugin.py](src/axolotl/integrations/liger/plugin.py)
- [src/axolotl/loaders/constants.py](src/axolotl/loaders/constants.py)
- [src/axolotl/model_support/registry.py](src/axolotl/model_support/registry.py)
- [src/axolotl/processing_strategies.py](src/axolotl/processing_strategies.py)
- [src/axolotl/telemetry/whitelist.yaml](src/axolotl/telemetry/whitelist.yaml)
- [src/axolotl/utils/chat_templates/templates/qwen3.jinja](src/axolotl/utils/chat_templates/templates/qwen3.jinja)
- [src/axolotl/utils/collators/mm_chat.py](src/axolotl/utils/collators/mm_chat.py)
- [src/axolotl/utils/mistral/mistral_tokenizer.py](src/axolotl/utils/mistral/mistral_tokenizer.py)
- [tests/test_mm_chat_collator.py](tests/test_mm_chat_collator.py)
- [tests/test_model_support.py](tests/test_model_support.py)
- [tests/test_processing_strategies.py](tests/test_processing_strategies.py)
- [tests/utils/test_mistral_tokenizer.py](tests/utils/test_mistral_tokenizer.py)

</details>



Axolotl provides robust support for fine-tuning Multimodal and Vision-Language Models (VLMs) by integrating specialized processors, multimodal data collators, and flexible dataset processing strategies. This enables training models that process images, audio, and text simultaneously within the Hugging Face `transformers` ecosystem.

Sources: [docs/multimodal.qmd:1-8](), [src/axolotl/utils/collators/mm_chat.py:1-4]()

## Overview of Multimodal Support

Multimodal training in Axolotl differs from standard LLM training in several key operational ways:
1. **Processor Loading**: Instead of loading only a tokenizer, Axolotl loads a `ProcessorMixin` (such as `AutoProcessor`) to handle non-text modalities [src/axolotl/processing_strategies.py:17-21]().
2. **Configuration Requirements**: Specific YAML flags must be configured to prevent standard text pipelines from dropping multimodal tensor columns [docs/multimodal.qmd:41-47]().
3. **Data Collators**: The `MultiModalChatDataCollator` coordinates the processor's `apply_chat_template` with multimodal inputs [src/axolotl/utils/collators/mm_chat.py:17-34]().

### Required Configuration Flags

| Parameter | Value | Reason |
| --- | --- | --- |
| `processor_type` | `AutoProcessor` | Loads the modality-specific processor [docs/multimodal.qmd:42]() |
| `skip_prepare_dataset` | `true` | Bypasses standard text-only preprocessing [docs/multimodal.qmd:44]() |
| `remove_unused_columns` | `false` | Keeps image/audio columns required during training [docs/multimodal.qmd:45]() |
| `sample_packing` | `false` | Disabled as packing is not yet supported for multimodal inputs [docs/multimodal.qmd:46]() |

Sources: [docs/multimodal.qmd:35-66](), [src/axolotl/utils/collators/mm_chat.py:30-32]()

## Supported Architectures

Axolotl supports a wide range of multimodal architectures, each mapping to specific chat templates and processing strategies defined in `docs/multimodal.qmd`:

| Model Family | Configuration / Template | Notes |
| --- | --- | --- |
| **Gemma 4** | `chat_template: gemma4` | All variants load as multimodal; requires `freeze_mm_modules: true` for text-only training [docs/multimodal.qmd:147-156]() |
| **Llama 3.2 Vision** | `chat_template: llama3_2_vision` | Requires vision-specific prompt strategy [docs/multimodal.qmd:77-83]() |
| **Llama 4** | `chat_template: llama4` | Configured via `chat_template: llama4` [docs/multimodal.qmd:85-91]() |
| **Pixtral** | `chat_template: pixtral` | Configured via `chat_template: pixtral` [docs/multimodal.qmd:93-99]() |
| **Qwen2-VL / 2.5-VL / 3-VL** | `chat_template: qwen2_vl` | Shared processor strategy across Qwen-VL variants [docs/multimodal.qmd:211-233]() |
| **Gemma 3** | `chat_template: gemma3` | Supports 4B/12B/27B multimodal models [docs/multimodal.qmd:181-193]() |
| **Gemma 3n** | `chat_template: gemma3n` | Requires `timm==1.0.17` [docs/multimodal.qmd:195-209]() |
| **Mistral Small 3.1** | `mistral-common` | Requires `mistral-common[opencv]` [docs/multimodal.qmd:109-117]() |
| **Voxtral** | `processor_type: VoxtralProcessor` | Audio support; requires `librosa` and `mistral_common[audio]` [docs/multimodal.qmd:135-145]() |

Sources: [docs/multimodal.qmd:9-34](), [docs/multimodal.qmd:77-242]()

## Data Flow & Processing Strategy

The `ProcessingStrategy` class and its subclasses bridge raw dataset rows and model-ready tensors [src/axolotl/processing_strategies.py:71-80](). It normalizes conversation messages and processes media inputs before collation.

### Multimodal Data Pipeline Diagram

```mermaid
graph TD
    DatasetRow["DatasetRow (JSON/HF)"] --> ProcessingStrategyCall["ProcessingStrategy.__call__"]
    
    subgraph "Processing Strategy (src/axolotl/processing_strategies.py)"
        ProcessingStrategyCall --> NormalizeMsgs["ProcessingStrategy._normalize_field_messages"]
        NormalizeMsgs --> LoadMedia["transformers.image_utils.load_image"]
        LoadMedia --> ResizeImg["resize_image (PIL.Image.resize)"]
    end

    subgraph "Collation (src/axolotl/utils/collators/mm_chat.py)"
        ResizeImg --> Collator["MultiModalChatDataCollator.process_rows"]
        Collator --> ApplyChatTemplate["Processor.apply_chat_template"]
        ApplyChatTemplate --> ProcessLabels["ProcessingStrategy.process_labels"]
        ProcessLabels --> RoleBoundaries["_apply_role_boundaries"]
    end

    RoleBoundaries --> ModelInputs["input_ids, pixel_values, labels"]
```
Sources: [src/axolotl/processing_strategies.py:40-100](), [src/axolotl/utils/collators/mm_chat.py:33-59]()

## Implementation Details

### Processor Loading
Processors are initialized via helper routines that instantiate the appropriate `ProcessorMixin` subclass based on `processor_type` and model configuration [src/axolotl/processing_strategies.py:17-21](). They also manage processor-specific arguments like `image_size` and resize algorithms [src/axolotl/processing_strategies.py:80-99]().

### MultiModalChatDataCollator
The `MultiModalChatDataCollator` inherits from `DataCollatorMixin` and coordinates batch assembly [src/axolotl/utils/collators/mm_chat.py:17-25](). It asserts that packing is disabled (`packing: false`) and invokes `apply_chat_template` on the underlying processor to construct padded tensors and labels [src/axolotl/utils/collators/mm_chat.py:29-59]().

### Mistral Tokenizer & Processor Integration
For Mistral and Voxtral models, Axolotl wraps `mistral_common` tokenization primitives inside `HFMistralTokenizer` to maintain compatibility with Hugging Face trainer APIs [src/axolotl/utils/mistral/mistral_tokenizer.py:19-35]().

```mermaid
graph LR
    subgraph "Axolotl Collator & Strategy"
        MMCollator["MultiModalChatDataCollator"] --> ProcStrat["ProcessingStrategy"]
    end

    subgraph "HuggingFace Ecosystem"
        ProcStrat --> AutoProc["AutoProcessor / ProcessorMixin"]
        AutoProc --> Tokenizer["PreTrainedTokenizerBase"]
    end

    subgraph "Mistral Integration"
        Tokenizer --> MistralWrapper["HFMistralTokenizer"]
        MistralWrapper --> MistralCommon["mistral_common.tokens.tokenizers"]
    end
```
Sources: [src/axolotl/utils/collators/mm_chat.py:17-34](), [src/axolotl/utils/mistral/mistral_tokenizer.py:19-45]()

## Gemma 4 Multimodal Specifics

Gemma 4 variants load as multimodal models even during text-only fine-tuning [docs/multimodal.qmd:147-150]().

### Key Configuration Practices
* **Freezing Encoders**: Use `freeze_mm_modules: true` to freeze vision/audio encoders during text-only or vision LoRA training [docs/multimodal.qmd:155]()
* **LoRA Targeting**: Target modules specifically within the language model backbone, e.g., `model.language_model.layers...` [docs/multimodal.qmd:165]()
* **MoE Expert LoRA**: For the 26B-A4B MoE variant, `use_scattermoe: true` and expert parameter targets like `experts.gate_up_proj` are required [docs/multimodal.qmd:157-171]()

Sources: [docs/multimodal.qmd:147-179]()

## Dataset Format & Assistant Loss Masking

Axolotl uses an extended OpenAI-style message format for multimodal datasets where the `content` field can contain text and media reference objects [src/axolotl/processing_strategies.py:37-38](). 

By default, loss is masked across non-trainable roles using `roles_to_train: ["assistant"]` and token boundary scanners (`_apply_role_boundaries`) [src/axolotl/processing_strategies.py:104-108]()

Sources: [src/axolotl/processing_strategies.py:37-142]()

---

# Page: EBFT & Advanced RL Training

# EBFT & Advanced RL Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/README.md](.vscode/README.md)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [devtools/README.md](devtools/README.md)
- [examples/llama-3/diffusion/pretrain-1b.yaml](examples/llama-3/diffusion/pretrain-1b.yaml)
- [examples/llama-3/diffusion/sft-1b.yaml](examples/llama-3/diffusion/sft-1b.yaml)
- [src/axolotl/core/trainers/grpo/async_trainer.py](src/axolotl/core/trainers/grpo/async_trainer.py)
- [src/axolotl/core/trainers/grpo/fast_async_trainer.py](src/axolotl/core/trainers/grpo/fast_async_trainer.py)
- [src/axolotl/integrations/diffusion/README.md](src/axolotl/integrations/diffusion/README.md)
- [src/axolotl/integrations/llm_compressor/README.md](src/axolotl/integrations/llm_compressor/README.md)
- [src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_env.yaml](src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_env.yaml)
- [src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_turn.yaml](src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_turn.yaml)
- [src/axolotl/integrations/nemo_gym/examples/nemo_gym_sudoku.yaml](src/axolotl/integrations/nemo_gym/examples/nemo_gym_sudoku.yaml)
- [tests/core/test_async_grpo.py](tests/core/test_async_grpo.py)
- [tests/e2e/solo/test_batch_flattening.py](tests/e2e/solo/test_batch_flattening.py)

</details>



Axolotl provides advanced reinforcement learning (RL) and energy-based fine-tuning capabilities designed for high-throughput, distributed environments. This includes Energy-Based Fine-Tuning (EBFT), an asynchronous GRPO trainer with importance sampling correction, experimental extensions like deferred re-rolling and zero-advantage skipping, and deep integration with NVIDIA NeMo Gym for multi-turn RL environments.

Sources: [src/axolotl/core/trainers/grpo/async_trainer.py:1-21](), [src/axolotl/core/trainers/grpo/fast_async_trainer.py:15-22]()

## Energy-Based Fine-Tuning (EBFT) & Tiled MLP Optimization

EBFT is supported through specialized configurations that allow for structured and strided fine-tuning modes. It leverages high-performance kernels and synchronization mechanisms to optimize the training of energy-based models.

For models utilizing large sequence lengths, Axolotl implements a `patch_tiled_mlp` utility [src/axolotl/monkeypatch/tiled_mlp/patch.py:15-100](). This monkey-patch replaces standard MLP forward passes with a tiled implementation that reduces peak memory by sharding the sequence dimension during the activation and projection steps. It supports both standard `transformers` models and DeepSpeed-specific implementations like `DeepSpeedTiledMLP` [src/axolotl/monkeypatch/tiled_mlp/patch.py:16-18]().

Sources: [src/axolotl/monkeypatch/tiled_mlp/patch.py:15-100]()

## Async GRPO Training & Experimental Extensions

The `AsyncGRPOTrainer` [src/axolotl/core/trainers/grpo/async_trainer.py:19-19]() is a high-performance implementation of Group Relative Policy Optimization (GRPO) designed to decouple generation from training. It is configured via `AsyncGRPOConfig` [src/axolotl/core/trainers/grpo/async_trainer.py:100-188]() and extended by `FastAsyncGRPOConfig` [src/axolotl/core/trainers/grpo/fast_async_trainer.py:52-112]() for experimental features.

### Key Architectural Features
*   **Async Prefetch**: A background thread generates completions via vLLM while the main thread performs training on the previous rollout [src/axolotl/core/trainers/grpo/async_trainer.py:7-8]().
*   **Importance Sampling (IS) Correction**: Corrects for distribution mismatch when vLLM weights become stale relative to the training model [src/axolotl/core/trainers/grpo/async_trainer.py:13-13]().
*   **Streaming Group Scoring**: Overlaps reward computation with logprob computation for the next group [src/axolotl/core/trainers/grpo/async_trainer.py:11-12]().
*   **Off-Policy Sequence Mask (OPSM)**: Drops sequences with high KL divergence and negative advantage to stabilize training [src/axolotl/core/trainers/grpo/async_trainer.py:14-14]().
*   **Batch Flattening**: Reduces attention FLOPs by removing padding tokens before the forward pass, utilizing `flash_attention_2` [src/axolotl/core/trainers/grpo/async_trainer.py:134-143](). Validated for correctness via test suites [tests/e2e/solo/test_batch_flattening.py:4-8]().
*   **Deferred Re-rolling (`RerollDataProducer`)**: Buffers zero-signal prompt groups and re-injects them into later training steps when the model is more capable [src/axolotl/core/trainers/grpo/fast_async_trainer.py:118-163]().
*   **Zero-Advantage Skipping**: Skips gradient computation for micro-batches where all advantages are zero, avoiding unnecessary forward/backward passes [src/axolotl/core/trainers/grpo/fast_async_trainer.py:94-101]().

Sources: [src/axolotl/core/trainers/grpo/async_trainer.py:7-186](), [src/axolotl/core/trainers/grpo/fast_async_trainer.py:52-112](), [src/axolotl/core/trainers/grpo/fast_async_trainer.py:118-163](), [tests/e2e/solo/test_batch_flattening.py:4-8]()

### Configuration and Strategy
The `GRPOStrategy` class manages the selection of trainer classes and configuration objects based on the user's YAML settings [src/axolotl/core/trainers/grpo/__init__.py:26-48]().

| Feature | Configuration Field | Class Selected |
| :--- | :--- | :--- |
| Standard GRPO | `rl: grpo` | `AxolotlGRPOTrainer` |
| Async Mode | `trl.async_prefetch: true` | `AxolotlAsyncGRPOTrainer` |
| Sequence Parallel | `context_parallel_size > 1` | `AxolotlGRPOSequenceParallelTrainer` |

Sources: [src/axolotl/core/trainers/grpo/__init__.py:26-56](), [src/axolotl/core/trainers/grpo/trainer.py:57-81](), [src/axolotl/core/trainers/grpo/async_trainer.py:98-186]()

### System Data Flow: Async GRPO & Experimental Producers
The following diagram bridges natural language configuration concepts to their underlying code entities during async training and re-roll data production.

**Diagram: Async GRPO Data Flow to Code Entities**
```mermaid
graph TD
    subgraph "Training Process Space"
        T["AsyncGRPOTrainer"]
        C["AsyncGRPOConfig"]
        FC["FastAsyncGRPOConfig"]
        RB["ReplayBuffer"]
    end

    subgraph "Data Production Space"
        DP["RerollDataProducer"]
    end

    subgraph "External Infrastructure"
        VLLM["vLLMServer"]
    end

    FC -- "inherits" --> C
    DP -- "reads_reroll_buffer" --> T
    DP -- "generates_rollouts" --> VLLM
    T -- "samples_replay" --> RB
    T -- "syncs_weights" --> VLLM
```
Sources: [src/axolotl/core/trainers/grpo/async_trainer.py:19-20](), [src/axolotl/core/trainers/grpo/fast_async_trainer.py:52-112](), [src/axolotl/core/trainers/grpo/fast_async_trainer.py:118-163](), [src/axolotl/core/trainers/grpo/replay_buffer.py:1-44]()

## vLLM Native LoRA Synchronization

Axolotl extends TRL's vLLM integration to support native LoRA adapter loading via `vllm_serve_lora.py` [src/axolotl/scripts/vllm_serve_lora.py:1-14](). Instead of merging adapter weights into the base model before every sync, this script allows vLLM to load LoRA adapters directly from the filesystem using Punica kernels [src/axolotl/scripts/vllm_serve_lora.py:11-13]().

The `FastAsyncGRPOConfig` parameter `vllm_lora_sync` enables syncing LoRA adapter weights via the filesystem rather than merging parameters globally [src/axolotl/core/trainers/grpo/fast_async_trainer.py:102-110](). The synchronization logic is optimized using `batch_update_named_params` in `trl_vllm.py` [src/axolotl/monkeypatch/trainer/trl_vllm.py:21-85]().

Sources: [src/axolotl/scripts/vllm_serve_lora.py:1-74](), [src/axolotl/core/trainers/grpo/fast_async_trainer.py:102-110](), [src/axolotl/monkeypatch/trainer/trl_vllm.py:21-85]()

## NeMo Gym Integration

The `NemoGymPlugin` integrates NVIDIA NeMo Gym environments as reward sources and execution servers for single-turn and multi-turn RL training [src/axolotl/integrations/nemo_gym/plugin.py:24-24]().

### Interaction Modes
1.  **Single-turn**: The reward function calls a `/verify` endpoint after each generation to obtain a score [src/axolotl/integrations/nemo_gym/plugin.py:14-14]().
2.  **Multi-turn**: Orchestrated via configuration flags (`nemo_gym_multi_turn: true`), supporting multi-step tool interactions against reasoning environments [src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_turn.yaml:53-56]().

### Data Production
The `NemoGymDataProducer` acts as a drop-in replacement for standard GRPO data producers, generating rollouts by calling agent `/run` endpoints and managing `RolloutDataset` payloads [src/axolotl/integrations/nemo_gym/data_producer.py:32-70]().

**Diagram: NeMo Gym Multi-Turn Entity Mapping**
```mermaid
graph LR
    subgraph "Plugin & Producer Space"
        P["NemoGymPlugin"]
        DP["NemoGymDataProducer"]
        R["reward_nemo_gym_verify"]
    end

    subgraph "External Server Space"
        AS["AgentServerRunEndpoint"]
        RS["ResourceServerVerifyEndpoint"]
    end

    DP -- "invokes" --> AS
    AS -- "executes_tool" --> RS
    R -- "http_post" --> RS
    P -- "registers" --> DP
```
Sources: [src/axolotl/integrations/nemo_gym/plugin.py:24-156](), [src/axolotl/integrations/nemo_gym/data_producer.py:32-70](), [src/axolotl/integrations/nemo_gym/rewards.py:149-169]()

## Fused Kernels for Advanced Models

Axolotl provides custom Triton kernels to optimize architectures like Gemma 4 during RL training.

### Gemma 4 Fused RMSNorm + RoPE
The `fused_rms_norm_rope` kernel fuses RMSNorm, Rotary Positional Embeddings (RoPE), and optional partial rotary pass-through into a single kernel launch [src/axolotl/kernels/gemma4_fused_rope.py:32-68](). This eliminates intermediate tensor materialization for Query and Key projections [src/axolotl/kernels/gemma4_fused_rope.py:4-7]().

*   **RMSNorm**: Normalization with a learnable weight calculated in FP32 [src/axolotl/kernels/gemma4_fused_rope.py:82-96]().
*   **RoPE Application**: Uses `rotate_half` logic within the rotary span `n_rot` [src/axolotl/kernels/gemma4_fused_rope.py:111-136]().
*   **Memory Leak Prevention**: The `patch_gemma4_fused_attn` utility includes workarounds for `shared_kv_states` during activation checkpointing [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:193-198]().

Sources: [src/axolotl/kernels/gemma4_fused_rope.py:32-143](), [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:193-198]()

## Hatchery Remote Training API

Hatchery provides a plugin and API for remote training orchestration, specifically tailored for RL workflows.

*   **Plugin Integration**: `HatcheryPlugin` manages the lifecycle of remote training jobs and configuration merging [src/axolotl/integrations/hatchery/plugin.py:1-10]().
*   **Reward Modeling**: Includes pre-defined reward functions such as `math_reward` for mathematical reasoning tasks [src/axolotl/integrations/hatchery/rewards/math_reward.py:1-10]().
*   **Trainer Extensions**: The `HatcheryRLTrainer` extends standard RL trainers to support Hatchery-specific data protocols and logging [src/axolotl/integrations/hatchery/rl_trainer.py:1-10]().

Sources: [src/axolotl/integrations/hatchery/plugin.py:1-10](), [src/axolotl/integrations/hatchery/rewards/math_reward.py:1-10](), [src/axolotl/integrations/hatchery/rl_trainer.py:1-10]()

---

# Page: Diffusion Language Models

# Diffusion Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/diffusion_lm.qmd](docs/diffusion_lm.qmd)
- [examples/nemotron-diffusion/README.md](examples/nemotron-diffusion/README.md)
- [src/axolotl/cli/utils/diffusion.py](src/axolotl/cli/utils/diffusion.py)
- [src/axolotl/integrations/diffusion/args.py](src/axolotl/integrations/diffusion/args.py)
- [src/axolotl/integrations/diffusion/callbacks.py](src/axolotl/integrations/diffusion/callbacks.py)
- [src/axolotl/integrations/diffusion/generation.py](src/axolotl/integrations/diffusion/generation.py)
- [src/axolotl/integrations/diffusion/plugin.py](src/axolotl/integrations/diffusion/plugin.py)
- [src/axolotl/integrations/diffusion/trainer.py](src/axolotl/integrations/diffusion/trainer.py)
- [src/axolotl/integrations/diffusion/utils.py](src/axolotl/integrations/diffusion/utils.py)
- [src/axolotl/integrations/diffusion_decision/adapters/jsonl.py](src/axolotl/integrations/diffusion_decision/adapters/jsonl.py)
- [src/axolotl/integrations/diffusion_decision/args.py](src/axolotl/integrations/diffusion_decision/args.py)
- [src/axolotl/integrations/diffusion_decision/datasets.py](src/axolotl/integrations/diffusion_decision/datasets.py)
- [src/axolotl/integrations/diffusion_decision/grouping.py](src/axolotl/integrations/diffusion_decision/grouping.py)
- [src/axolotl/integrations/diffusion_decision/hygiene.py](src/axolotl/integrations/diffusion_decision/hygiene.py)
- [src/axolotl/integrations/diffusion_decision/manifest.py](src/axolotl/integrations/diffusion_decision/manifest.py)
- [src/axolotl/integrations/diffusion_decision/plugin.py](src/axolotl/integrations/diffusion_decision/plugin.py)
- [src/axolotl/integrations/diffusion_decision/prepared_cache.py](src/axolotl/integrations/diffusion_decision/prepared_cache.py)
- [src/axolotl/integrations/diffusion_decision/prompts.py](src/axolotl/integrations/diffusion_decision/prompts.py)
- [src/axolotl/integrations/diffusion_decision/readers/base.py](src/axolotl/integrations/diffusion_decision/readers/base.py)
- [src/axolotl/integrations/diffusion_decision/template.py](src/axolotl/integrations/diffusion_decision/template.py)
- [tests/integrations/diffusion_decision/test_dataset_slots.py](tests/integrations/diffusion_decision/test_dataset_slots.py)
- [tests/integrations/diffusion_decision/test_datasets.py](tests/integrations/diffusion_decision/test_datasets.py)
- [tests/integrations/diffusion_decision/test_grouping.py](tests/integrations/diffusion_decision/test_grouping.py)
- [tests/integrations/diffusion_decision/test_permutation.py](tests/integrations/diffusion_decision/test_permutation.py)
- [tests/integrations/diffusion_decision/test_prepared_cache.py](tests/integrations/diffusion_decision/test_prepared_cache.py)

</details>



## Purpose and Scope
This page documents the diffusion language model training infrastructure in Axolotl. It covers native diffusion LM profiles (such as Nemotron-Labs-Diffusion, Dream v0, and DiffusionGemma), attention backend routing (including `flex_attention` and variable-length THD format), and the model-agnostic `diffusion_decision` dataset pipeline encompassing typed JSONL readers, record grouping, slot allocation, and versioned prepared caches.

---

## Native Diffusion Architectures and Profiles
Axolotl supports native diffusion language model fine-tuning without requiring external plugins for supported architectures [docs/diffusion_lm.qmd:7-10](). Model profiles select the underlying noise process, attention layout, logit alignment, and reference loss.

| Model | Noise and Layout | Default Native Objective |
|---|---|---|
| Nemotron-Labs-Diffusion (3B, 8B) | Absorbing mask, full sequence, aligned logits [docs/diffusion_lm.qmd:13]() | Inverse-time weighted CE at masked positions [docs/diffusion_lm.qmd:13]() |
| Dream v0 | Absorbing mask, full sequence, shifted logits [docs/diffusion_lm.qmd:14]() | Source-compatible masked CE with inverse-time weighting [docs/diffusion_lm.qmd:14]() |
| DiffusionGemma | Uniform token noise, causal encoder and bidirectional canvas [docs/diffusion_lm.qmd:15]() | Canvas CE, encoder AR CE, and two-pass self-conditioning [docs/diffusion_lm.qmd:15Index]() |

Models without a native profile can use the legacy masked-diffusion objective by setting `diffusion_lm.from_causal_lm: true` alongside the legacy `diffusion` plugin [docs/diffusion_lm.qmd:17-18]().

```mermaid
graph TD
    Config["YAML Configuration"] --> CheckModel{{"Has Native Profile?"}}
    CheckModel -->|Yes| NativeTrainer["Native Diffusion Trainer & Profile"]
    CheckModel -->|No| LegacyPlugin{{"diffusion_lm.from_causal_lm: true"}}
    LegacyPlugin -->|Yes| LegacyPluginLoad["Legacy Diffusion Plugin"]
    LegacyPlugin -->|No| Reject["Reject Configuration"]

    NativeTrainer --> Nemotron["Nemotron-Labs-Diffusion"]
    NativeTrainer --> Dream["Dream v0"]
    NativeTrainer --> Gemma["DiffusionGemma"]
    
    subD1["docs/diffusion_lm.qmd:7-21"]
```
*Diagram 1: Diffusion Model Profile Selection Flow*

Sources: `docs/diffusion_lm.qmd:7-21`

---

## Diffusion Decision Dataset Pipeline
The `diffusion_decision` integration provides robust dataset reading, structured state serialization, record grouping, canvas validation, and cached preprocessing for decision-making tasks.

### Dataset Readers and Loading
Datasets are loaded from JSONL files or Hugging Face datasets using `_rows()` [src/axolotl/integrations/diffusion_decision/datasets.py:69-98](). Relative image references are resolved against the local data file directory using `_with_resolved_images()` [src/axolotl/integrations/diffusion_decision/datasets.py:124-142](). Prompts are tokenized via `decision_prompt()` using the model's chat template [src/axolotl/integrations/diffusion_decision/prompts.py:63-124]().

### Record Grouping and Merging
Records sharing identical serving contexts are grouped and split into canvases of bounded question counts via `group_records()` [src/axolotl/integrations/diffusion_decision/grouping.py:12-35](). The grouping key combines source, group, family, state, instructions, and image references [src/axolotl/integrations/diffusion_decision/grouping.py:41-58](). Question identifier collisions are stably renamed (`_split_group`) [src/axolotl/integrations/diffusion_decision/grouping.py:97-156]().

### Canvas Validation
Before model execution, `validate_canvas()` enforces structural invariants [src/axolotl/integrations/diffusion_decision/readers/base.py:59-62]() such as non-negative token IDs [src/axolotl/integrations/diffusion_decision/readers/base.py:77-86](), matching canvas widths across attention masks [src/axolotl/integrations/diffusion_decision/readers/base.py:91-98](), and valid label positions within the template boundary [src/axolotl/integrations/diffusion_decision/readers/base.py:117-130]().

```mermaid
graph TD
    JSONL["JSONL / HF Datasets"] --> LoadRows["datasets._rows()"]
    LoadRows --> ResolveImg["_with_resolved_images()"]
    ResolveImg --> PromptTok["decision_prompt()"]
    PromptTok --> Group["group_records()"]
    Group --> SplitGrp["_split_group()"]
    SplitGrp --> ValCanvas["validate_canvas()"]
    ValCanvas --> Cache["store_prepared_cache()"]

    subD2["src/axolotl/integrations/diffusion_decision/datasets.py:69-97", "src/axolotl/integrations/diffusion_decision/grouping.py:12-35", "src/axolotl/integrations/diffusion_decision/readers/base.py:59-64"]
```
*Diagram 2: Diffusion Decision Dataset Preparation Flow*

Sources: `src/axolotl/integrations/diffusion_decision/datasets.py:69-98`, `src/axolotl/integrations/diffusion_decision/grouping.py:12-35`, `src/axolotl/integrations/diffusion_decision/readers/base.py:59-148`

---

## Prepared Cache and Versioning
Dataset preparation results can be cached locally using `prepared_cache.py` [src/axolotl/integrations/diffusion_decision/prepared_cache.py:1-32](). The cache tracks semantic configuration changes (base model, revision, batch sizes, sequence length, and diffusion parameters) to invalidate stale prepared data. Tokenizer revisions are recovered from local Hub snapshots if commit hashes are absent [src/axolotl/integrations/diffusion_decision/prepared_cache.py:148-179]().

Sources: `src/axolotl/integrations/diffusion_decision/prepared_cache.py:1-203`

---

## Attention Backends and Packed Training
Native diffusion supports multiple attention backends [docs/diffusion_lm.qmd:60-81]():
- **FlexAttention**: The default backend when `attn_implementation` is omitted; supports tile-size tuning via `flex_attn_compile_kwargs` [docs/diffusion_lm.qmd:62-65, 87-98]().
- **Variable-Length (`varlen`)**: Gathers valid Q/K/V tokens into THD format using `torch.nn.attention.varlen.varlen_attn` for Nemotron models (requires Torch 2.14+, uncached bidirectional attention, and zero attention dropout) [docs/diffusion_lm.qmd:67-78]().
- **SDPA & Eager**: Explicit dense reference fallbacks [docs/diffusion_lm.qmd:63]().

### Sample Packing
Enabling `sample_packing: true` packs multiple logical examples into a single physical row while isolating attention boundaries and resetting position IDs [docs/diffusion_lm.qmd:102-108](). Total row budgets are derived as `sequence_len * micro_batch_size` [docs/diffusion_lm.qmd:115-117](). Oversized examples are handled according to `overflow_policy` (`error` or `drop`) [docs/diffusion_lm.qmd:126-128]().

Sources: `docs/diffusion_lm.qmd:60-135`

---

## Nemotron-Diffusion Example Configuration
Smoke test configurations and integration recipes are provided under `examples/nemotron-diffusion/` [docs/diffusion_lm.qmd:42-59](). 

Example training execution:
```bash
axolotl preprocess examples/nemotron-diffusion/lora-smoke.yaml
axolotl train examples/nemotron-diffusion/lora-smoke.yaml
```
[docs/diffusion_lm.qmd:48-49]()

This configuration pins the model and remote-code revision using `revision_of_model`, applies published bidirectional diffusion, aligned logits, and reuses the EOS token for padding without expanding the vocabulary [docs/diffusion_lm.qmd:52-58]().

Sources: `docs/diffusion_lm.qmd:42-59`

---

# Page: Prompt Processing

# Prompt Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/datasets.py](src/axolotl/datasets.py)
- [src/axolotl/prompt_strategies/alpaca_chat.py](src/axolotl/prompt_strategies/alpaca_chat.py)
- [src/axolotl/prompt_strategies/alpaca_w_system.py](src/axolotl/prompt_strategies/alpaca_w_system.py)
- [src/axolotl/prompt_strategies/context_qa.py](src/axolotl/prompt_strategies/context_qa.py)
- [src/axolotl/prompt_strategies/user_defined.py](src/axolotl/prompt_strategies/user_defined.py)
- [src/axolotl/prompt_tokenizers.py](src/axolotl/prompt_tokenizers.py)
- [src/axolotl/prompters.py](src/axolotl/prompters.py)
- [src/axolotl/utils/data/work_queue.py](src/axolotl/utils/data/work_queue.py)
- [src/axolotl/utils/tokenization.py](src/axolotl/utils/tokenization.py)
- [tests/fixtures/conversation.json](tests/fixtures/conversation.json)
- [tests/fixtures/conversation.tokenized.json](tests/fixtures/conversation.tokenized.json)
- [tests/test_prompt_tokenizers.py](tests/test_prompt_tokenizers.py)
- [tests/test_prompters.py](tests/test_prompters.py)
- [tests/utils/data/test_work_queue.py](tests/utils/data/test_work_queue.py)

</details>



Prompt processing transforms raw dataset examples into tokenized sequences suitable for language model training. This pipeline handles diverse dataset formats (instruction-based, conversational, tool-calling), applies formatting templates, tokenizes text, and generates label masks to control loss calculation [src/axolotl/prompt_tokenizers.py:1-67](), [src/axolotl/prompters.py:26-31]().

For details on dataset preparation and caching, see [Dataset Preparation](#3.3).

---

## Overview

The prompt processing system bridges raw training examples and model-ready token tensors. It is organized into several hierarchical subsystems that handle specific dataset types, conversational templates, tokenization strategies, masking rules, and sequence batching.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RawData["RawDataset<br/>JSON/JSONL/Parquet"]
        UserPrompts["User Prompts & Conversations"]
    end

    subgraph "CodeEntitySpace"
        Prompter["Prompter / AlpacaPrompter<br/>src/axolotl/prompters.py"]
        Strategy["PromptTokenizingStrategy<br/>src/axolotl/prompt_tokenizers.py"]
        DatasetWrapper["TokenizedPromptDataset<br/>src/axolotl/datasets.py"]
        Sampler["MultipackBatchSampler<br/>src/axolotl/utils/samplers.py"]
    end

    RawData --> Prompter
    UserPrompts --> Prompter
    Prompter --> Strategy
    Strategy --> DatasetWrapper
    DatasetWrapper --> Sampler
```

**Prompt Processing System Overview**

The architecture maps raw natural language inputs through Axolotl's prompter and strategy classes into tokenized datasets and packed batches.

**Sources**: [src/axolotl/prompt_tokenizers.py:1-67](), [src/axolotl/prompters.py:26-31](), [src/axolotl/datasets.py:18-42]()

---

## 4.1. Prompt Strategies

Prompt strategies define how specific dataset formats are parsed and converted into prompt strings. The codebase implements a hierarchy of `Prompter` classes [src/axolotl/prompters.py:26-104]() and `PromptTokenizingStrategy` classes [src/axolotl/prompt_tokenizers.py:43-67]() to support formats like Alpaca, OpenAssistant, Jeopardy, and custom instruction sets [src/axolotl/prompt_tokenizers.py:162-221]().

For deep technical details on prompter hierarchies, strategy loading mechanisms, and dataset format mappings, see [Prompt Strategies](#4.1).

**Sources**: [src/axolotl/prompt_tokenizers.py:43-221](), [src/axolotl/prompters.py:26-104]()

---

## 4.2. Chat Templates

For multi-turn conversations and instruction tuning with standard chat formats, Axolotl utilizes `ChatTemplatePrompter` and chat-specific tokenizing strategies [src/axolotl/prompt_strategies/chat_template.py:28-151](). These components handle message transformations, Jinja2 template rendering, role mappings (`human`, `gpt`, `user`, `assistant`), tool calling integrations, and thinking block parsing (`split_thinking`) [src/axolotl/prompt_strategies/chat_template.py:61-128]().

For comprehensive documentation on Jinja template handling, role configurations, and tool calls, see [Chat Templates](#4.2).

**Sources**: [src/axolotl/prompt_strategies/chat_template.py:28-151]()

---

## 4.3. Tokenization & Label Masking

Tokenization converts formatted strings into `input_ids` via Hugging Face tokenizers while generating corresponding `labels` and `attention_mask` tensors [src/axolotl/prompt_tokenizers.py:73-105](). Axolotl applies fine-grained label masking using `IGNORE_INDEX` (-100) to control training behavior via flags like `train_on_inputs`, role-based filtering (`roles_to_train`), and token-level offsets (`training_detail`) [src/axolotl/prompt_tokenizers.py:133-141](), [src/axolotl/prompt_strategies/chat_template.py:158-253]().

For full details on tokenization workflows, label masking configurations, and tokenizer loading, see [Tokenization & Label Masking](#4.3).

**Sources**: [src/axolotl/prompt_tokenizers.py:73-141](), [src/axolotl/prompt_strategies/chat_template.py:158-253]()

---

## 4.4. Sample Packing

To maximize training efficiency and avoid padding waste, Axolotl supports sample packing. Short tokenized sequences are concatenated together up to the maximum sequence length using bin-packing algorithms managed by `MultipackBatchSampler`, supporting efficient multi-sequence batching and streaming datasets [src/axolotl/datasets.py:18-88]().

For detailed mechanics on bin packing algorithms, packing efficiency, and batch fetchers, see [Sample Packing](#4.4).

**Sources**: [src/axolotl/datasets.py:18-88]()

---

# Page: Prompt Strategies

# Prompt Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/datasets.py](src/axolotl/datasets.py)
- [src/axolotl/logging_config.py](src/axolotl/logging_config.py)
- [src/axolotl/prompt_strategies/__init__.py](src/axolotl/prompt_strategies/__init__.py)
- [src/axolotl/prompt_strategies/alpaca_chat.py](src/axolotl/prompt_strategies/alpaca_chat.py)
- [src/axolotl/prompt_strategies/alpaca_instruct.py](src/axolotl/prompt_strategies/alpaca_instruct.py)
- [src/axolotl/prompt_strategies/alpaca_w_system.py](src/axolotl/prompt_strategies/alpaca_w_system.py)
- [src/axolotl/prompt_strategies/completion.py](src/axolotl/prompt_strategies/completion.py)
- [src/axolotl/prompt_strategies/context_qa.py](src/axolotl/prompt_strategies/context_qa.py)
- [src/axolotl/prompt_strategies/creative_acr.py](src/axolotl/prompt_strategies/creative_acr.py)
- [src/axolotl/prompt_strategies/pygmalion.py](src/axolotl/prompt_strategies/pygmalion.py)
- [src/axolotl/prompt_strategies/user_defined.py](src/axolotl/prompt_strategies/user_defined.py)
- [src/axolotl/prompt_tokenizers.py](src/axolotl/prompt_tokenizers.py)
- [src/axolotl/prompters.py](src/axolotl/prompters.py)
- [src/axolotl/utils/data/work_queue.py](src/axolotl/utils/data/work_queue.py)
- [src/axolotl/utils/tokenization.py](src/axolotl/utils/tokenization.py)
- [tests/fixtures/conversation.json](tests/fixtures/conversation.json)
- [tests/fixtures/conversation.tokenized.json](tests/fixtures/conversation.tokenized.json)
- [tests/test_prompt_tokenizers.py](tests/test_prompt_tokenizers.py)
- [tests/test_prompters.py](tests/test_prompters.py)
- [tests/utils/data/test_work_queue.py](tests/utils/data/test_work_queue.py)

</details>



## Purpose and Scope

Prompt strategies define how raw dataset samples are transformed into tokenized prompts for training. They consist of two complementary components: **Prompters** that format text according to specific templates, and **PromptTokenizingStrategy** classes that parse dataset fields, apply the template, tokenize, and implement label masking logic.

This page covers the architecture, built-in strategies, and customization options for prompt formatting. For information about chat-specific templates, see [4.2 Chat Templates]().

## Architecture Overview

The prompt processing pipeline bridges the gap between raw data (JSON/Parquet) and the tensor inputs required by the model.

### Natural Language to Code Entity Mapping

The following diagram illustrates how abstract prompting concepts map to specific classes and functions within the Axolotl codebase.

**Prompting Component Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Instruction Template"]
        B["System Message"]
        C["User Input"]
        D["Model Response"]
    end

    subgraph "Code Entity Space (axolotl.prompters)"
        E["AlpacaPrompter"]
        F["system_prompt"]
        G["turn_format"]
        H["build_prompt()"]
    end

    subgraph "Code Entity Space (axolotl.prompt_tokenizers)"
        I["PromptTokenizingStrategy"]
        J["tokenize_prompt()"]
        K["_tokenize()"]
        L["InstructionPromptTokenizingStrategy"]
    end

    A --> G
    B --> F
    C --> H
    D --> J
    E --> H
    I --> J
    J --> K
    L --"Inherits"--> I
```
Sources: [src/axolotl/prompters.py:26-42](), [src/axolotl/prompt_tokenizers.py:43-67](), [src/axolotl/prompt_tokenizers.py:108-112]()

## Prompter Classes

Prompters are responsible for the string-level formatting of prompts. They manage system messages and the structure of conversation turns.

### `AlpacaPrompter`
The primary prompter for instruction-based datasets. It supports multiple `PromptStyle` variants via the `match_prompt_style()` method [src/axolotl/prompters.py:48-71]().

| Style | Description | Example Format |
| --- | --- | --- |
| `instruct` | Standard Alpaca format | `### Instruction:\n{instruction}\n\n### Response:\n` |
| `chat` | Simple USER/ASSISTANT | `USER: {instruction}\nASSISTANT:` |
| `chatml` | OpenAI-style ChatML | `<|im_start|>user\n{instruction}<|im_end|>\n<|im_start|>assistant\n` |
| `phi` | Microsoft Phi format | `<|user|>\n{instruction}<|end|>\n<|assistant|>\n` |

### `ReflectAlpacaPrompter`
A specialized prompter used for chain-of-thought or reflection-based training. It injects a complex system prompt instructing the model to generate an abstract, a methodology, and an "Agent Reflection" before the final response [src/axolotl/prompters.py:174-184]().

### `SystemDataPrompter`
Used when the system prompt is not static but provided as a field within each dataset row. It implements `build_prompt_w_system()` to dynamically prepend the system message [src/axolotl/prompt_strategies/alpaca_w_system.py:55-86]().

Sources: [src/axolotl/prompters.py:32-105](), [src/axolotl/prompters.py:15-24](), [src/axolotl/prompt_strategies/alpaca_w_system.py:55-61]()

## Tokenizing Strategies

`PromptTokenizingStrategy` is an abstract base class that defines the workflow for converting a formatted prompt into token IDs and labels.

### Data Flow and Label Masking

The strategy ensures that models are trained to predict the response, while optionally masking the instruction/input to avoid loss calculation on the prompt itself.

**Tokenization Data Flow**
```mermaid
sequenceDiagram
    participant D as Raw Dataset Row
    participant S as PromptTokenizingStrategy
    participant P as Prompter
    participant T as Tokenizer (HF)
    
    D->>S: tokenize_prompt(prompt)
    S->>S: parse_instruction_fields(prompt)
    S->>P: build_prompt(instruction, input)
    P-->>S: formatted_user_prompt
    S->>T: _tokenize(formatted_user_prompt)
    T-->>S: input_ids (Prompt)
    Note over S: If train_on_inputs=False:<br/>labels = IGNORE_INDEX (-100)
    S->>T: _tokenize(response)
    T-->>S: input_ids (Response)
    Note over S: labels += response_ids
    S->>D: Return {input_ids, labels, attention_mask}
```
Sources: [src/axolotl/prompt_tokenizers.py:118-144](), [src/axolotl/prompt_tokenizers.py:73-105]()

### Key Implementations

1.  **`InstructionPromptTokenizingStrategy`**: The base for most instruction tasks. It splits the process into prompt tokenization and response tokenization [src/axolotl/prompt_tokenizers.py:108-144]().
2.  **`AlpacaPromptTokenizingStrategy`**: Maps standard Alpaca fields (`instruction`, `input`, `output`) to the instruction parser [src/axolotl/prompt_tokenizers.py:163-174]().
3.  **`JeopardyPromptTokenizingStrategy`**: Specialized mapping for Jeopardy data, formatting the response as "what is {answer}" [src/axolotl/prompt_tokenizers.py:189-200]().
4.  **`AlpacaMultipleChoicePromptTokenizingStrategy`**: Formats questions and choices into a list for multiple-choice tasks [src/axolotl/prompt_tokenizers.py:176-187]().
5.  **`PygmalionPromptTokenizingStrategy`**: Implements multi-turn conversation tokenization with specific role prefixes like `<|user|>` and `<|model|>` [src/axolotl/prompt_strategies/pygmalion.py:19-79]().

Sources: [src/axolotl/prompt_tokenizers.py:108-200](), [src/axolotl/prompt_strategies/pygmalion.py:19-79]()

## Integration with Datasets

Prompt strategies are applied to datasets via the `TokenizedPromptDataset` class. This class acts as a wrapper that invokes the strategy's `tokenize_prompt` method during the dataset mapping phase [src/axolotl/datasets.py:18-42]().

### Strategy Loading Mechanism

Axolotl uses a flexible mapping system to resolve the `type` field in the dataset configuration to a specific `PromptTokenizingStrategy`. The `load` function in `src/axolotl/prompt_strategies/__init__.py` dynamically imports modules and calls their respective `load` or `load_` prefixed functions [src/axolotl/prompt_strategies/__init__.py:12-53]().

**Dataset Format Mapping**
```mermaid
graph LR
    subgraph "Configuration (YAML)"
        DS["dataset type: 'alpaca'"]
    end

    subgraph "Strategy Resolution (axolotl.prompt_strategies)"
        INIT["load() in __init__.py"]
        MOD["importlib.import_module()"]
        FUNC["func(tokenizer, cfg, ds_cfg)"]
    end

    subgraph "Strategy Instance"
        STRAT["AlpacaPromptTokenizingStrategy"]
    end

    DS --> INIT
    INIT --> MOD
    MOD --> FUNC
    FUNC --> STRAT
```
Sources: [src/axolotl/prompt_strategies/__init__.py:12-53](), [src/axolotl/prompt_strategies/alpaca_chat.py:12-22](), [src/axolotl/datasets.py:72-87]()

### Validation and Debugging
The `axolotl.utils.tokenization` module provides utilities like `check_example_labels` to verify that tokenization and label masking are occurring correctly. It prints colored tokens to the console where:
*   **Green**: Tokens included in loss calculation (labels) [src/axolotl/utils/tokenization.py:38]().
*   **Red**: Masked tokens (`IGNORE_INDEX` / -100) [src/axolotl/utils/tokenization.py:37]().
*   **Yellow**: Tokens with value 0 or input prompts in RL mode [src/axolotl/utils/tokenization.py:37](), [src/axolotl/utils/tokenization.py:95]().

The `IGNORE_INDEX` constant is globally defined as `-100` to signify tokens that should not contribute to the loss [src/axolotl/prompt_tokenizers.py:14](), [src/axolotl/prompters.py:11]().

Sources: [src/axolotl/datasets.py:44-69](), [src/axolotl/utils/tokenization.py:25-54](), [src/axolotl/prompt_tokenizers.py:14]()

---

# Page: Chat Templates

# Chat Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/dataset-formats/conversation.qmd](docs/dataset-formats/conversation.qmd)
- [src/axolotl/prompt_strategies/chat_template.py](src/axolotl/prompt_strategies/chat_template.py)
- [src/axolotl/prompt_strategies/llama2_chat.py](src/axolotl/prompt_strategies/llama2_chat.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/conversation.tokenized_llama2chat.json](tests/fixtures/conversation.tokenized_llama2chat.json)
- [tests/prompt_strategies/conftest.py](tests/prompt_strategies/conftest.py)
- [tests/prompt_strategies/test_chat_template_ds_schema_unification.py](tests/prompt_strategies/test_chat_template_ds_schema_unification.py)
- [tests/prompt_strategies/test_chat_templates.py](tests/prompt_strategies/test_chat_templates.py)
- [tests/prompt_strategies/test_chat_templates_advanced.py](tests/prompt_strategies/test_chat_templates_advanced.py)
- [tests/prompt_strategies/test_chat_templates_thinking.py](tests/prompt_strategies/test_chat_templates_thinking.py)
- [tests/prompt_strategies/test_chat_templates_tool_call_string_arguments.py](tests/prompt_strategies/test_chat_templates_tool_call_string_arguments.py)
- [tests/prompt_strategies/test_dpo_chatml.py](tests/prompt_strategies/test_dpo_chatml.py)

</details>



This document explains the Chat Template system in Axolotl, which transforms conversational data into tokenized training inputs using Jinja2 templates. Chat templates define how multi-turn conversations are formatted for different models, handling role markers, special tokens, message boundaries, tool calling, and reasoning content (`split_thinking`).

For information about other prompt formatting strategies (Alpaca, ShareGPT legacy), see [Prompt Strategies](#4.1). For details on tokenization and label masking logic, see [Tokenization & Label Masking](#4.3).

## Overview

The chat template system provides a flexible way to format conversations for training. It uses Jinja2 templates (either from the tokenizer's default template or custom templates) to convert a list of messages into a formatted prompt string, then tokenizes this string and applies appropriate label masking based on role, turn, and configuration.

Key responsibilities:
- Apply chat templates to message lists using `ChatTemplatePrompter` [src/axolotl/prompt_strategies/chat_template.py:40-168]().
- Transform message properties to match template expectations via `ChatTemplateStrategy.transform_message` [src/axolotl/prompt_strategies/chat_template.py:721-814]().
- Locate turn boundaries in tokenized output using dummy message comparison in `find_turn` [src/axolotl/prompt_strategies/chat_template.py:607-686]().
- Apply label masking based on role, turn, and configuration [src/axolotl/prompt_strategies/chat_template.py:417-579]().
- Handle special tokens (EOT, EOS) appropriately for training [docs/dataset-formats/conversation.qmd:123-148]().
- Support advanced features like tool calling and reasoning (thinking) splits for reasoning models [src/axolotl/prompt_strategies/chat_template.py:67-96]().

Sources: [src/axolotl/prompt_strategies/chat_template.py:40-168](), [src/axolotl/prompt_strategies/chat_template.py:417-579](), [src/axolotl/prompt_strategies/chat_template.py:607-814]()

## Architecture & Core Classes

The following diagram bridges the high-level natural language concepts of conversation formatting to the concrete code entities (`ChatTemplatePrompter`, `ChatTemplateStrategy`, `JinjaTemplateAnalyzer`) responsible for executing them.

Diagram: Architecture to Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Conv["ConversationMessages"]
        Template["JinjaTemplate"]
        RoleNorm["RoleMapping"]
        ThinkSplit["ReasoningExtraction"]
    end

    subgraph "CodeEntitySpace"
        CP["ChatTemplatePrompter<br/>src/axolotl/prompt_strategies/chat_template.py"]
        CS["ChatTemplateStrategy<br/>src/axolotl/prompt_strategies/chat_template.py"]
        JTA["JinjaTemplateAnalyzer<br/>src/axolotl/prompt_strategies/jinja_template_analyzer.py"]
        
        CP -->|build_prompt| TokenizerApply["tokenizer.apply_chat_template"]
        CS -->|transform_message| TransformLogic["transform_message()"]
        CS -->|tokenize_prompt| TokenizeLogic["tokenize_prompt()"]
        JTA -->|get_template_variables| VarAnalysis["Analyze AST Variables"]
    end

    Conv --> CP
    Template --> CP
    RoleNorm --> CS
    ThinkSplit --> CS
    CP -.->|used by| CS
    JTA -.->|used by| CP
```
Sources: [src/axolotl/prompt_strategies/chat_template.py:40-168](), [src/axolotl/prompt_strategies/jinja_template_analyzer.py:43-131]()

### Core Classes Reference

| Class Name | Module Path | Role & Purpose |
|------------|-------------|----------------|
| `ChatTemplatePrompter` | `src/axolotl/prompt_strategies/chat_template.py` | Manages Jinja template rendering, prompter properties, tool arguments, and processor integration. |
| `ChatTemplateStrategy` | `src/axolotl/prompt_strategies/chat_template.py` | Handles message transformation, turn boundary searching (`find_turn`), and label masking (`tokenize_prompt`). |
| `JinjaTemplateAnalyzer` | `src/axolotl/prompt_strategies/jinja_template_analyzer.py` | Parses Jinja templates using AST analysis to discover variables referenced in templates. |

Sources: [src/axolotl/prompt_strategies/chat_template.py:40-259](), [src/axolotl/prompt_strategies/jinja_template_analyzer.py:43-131]()

## Template Resolution

Chat templates are resolved in order of priority by `get_chat_template_from_config()`:

1. **Custom Jinja**: Via `chat_template_jinja` (string or path to `.jinja2` file) [docs/dataset-formats/conversation.qmd:104-117]().
2. **Tokenizer Default**: If `chat_template: tokenizer_default` is set [docs/dataset-formats/conversation.qmd:84-84]().
3. **Built-in Templates**: Names like `llama3`, `chatml`, `gemma`, `qwen3` [tests/prompt_strategies/test_chat_templates_advanced.py:25-42]().
4. **Fallbacks**: Patterns like `tokenizer_default_fallback_chatml` [docs/dataset-formats/conversation.qmd:92-92]().

Sources: [docs/dataset-formats/conversation.qmd:84-117](), [tests/prompt_strategies/test_chat_templates_advanced.py:25-42]()

## Message Transformation Pipeline

### Message Property Mapping and Normalization

Dataset fields are mapped to template variables using `message_property_mappings`. This allows datasets with different schemas (e.g., ShareGPT `from`/`value` vs OpenAI `role`/`content`) to use identical chat templates.

Diagram: Message Transformation Flow
```mermaid
graph LR
    subgraph "RawInput"
        RMsg["Dataset Message<br/>{from: 'human', value: 'Hi'}"]
    end
    
    subgraph "ChatTemplateStrategy"
        TM["transform_message()<br/>src/axolotl/prompt_strategies/chat_template.py"]
        Map["message_property_mappings<br/>role <- from, content <- value"]
        Roles["roles dict mapping<br/>human -> user"]
        Think["split_thinking extraction"]
    end
    
    subgraph "OutputTemplateFormat"
        OMsg["Normalized Message<br/>{role: 'user', content: 'Hi'}"]
    end
    
    RMsg --> TM
    TM --> Map
    Map --> Roles
    Roles --> Think
    Think --> OMsg
```
Sources: [src/axolotl/prompt_strategies/chat_template.py:721-814]()

The `transform_message()` method handles:
1. **Property Mapping**: Maps keys based on configuration dictionaries [src/axolotl/prompt_strategies/chat_template.py:721-731]().
2. **Role Normalization**: Maps input roles (e.g., `gpt` -> `assistant`, `human` -> `user`) using the `roles` dictionary [src/axolotl/prompt_strategies/chat_template.py:71-80](), [src/axolotl/prompt_strategies/chat_template.py:733-736]().
3. **Reasoning Extraction**: If `split_thinking` is enabled, it identifies reasoning tags (e.g., `<think>`, `<|begin_of_thought|>`) and separates reasoning from content into `reasoning_content` [src/axolotl/prompt_strategies/chat_template.py:738-784]().
4. **Variable Retention**: Retains properties that `JinjaTemplateAnalyzer` identified as being used in the template [src/axolotl/prompt_strategies/chat_template.py:786-796]().

Sources: [src/axolotl/prompt_strategies/chat_template.py:71-80](), [src/axolotl/prompt_strategies/chat_template.py:721-814]()

## Tokenization and Label Masking

### Turn Boundary Detection

Axolotl uses a "dummy message" comparison strategy in `find_turn()` to identify exact token indices of a message within a formatted prompt, accounting for template-added headers and footers.

Sources: [src/axolotl/prompt_strategies/chat_template.py:607-686]()

### Label Masking Logic

Labels are assigned in `tokenize_prompt` based on the following hierarchy:
1. **Explicit Flags**: If a message has a `training` field (boolean), it overrides other logic [src/axolotl/prompt_strategies/chat_template.py:463-470]().
2. **Training Detail**: If `training_detail` (list of offsets) is present, it provides character-level masking [src/axolotl/prompt_strategies/chat_template.py:504-522]().
3. **Role Training**: If the normalized role is in `roles_to_train` (default `["assistant"]`), the turn is trained [src/axolotl/prompt_strategies/chat_template.py:472-474]().
4. **Input Training**: If `train_on_inputs` is true, all turns are trained [src/axolotl/prompt_strategies/chat_template.py:476-477]().

Sources: [src/axolotl/prompt_strategies/chat_template.py:417-579]()

## Advanced Template Handling

### Reasoning Models (`split_thinking`)

For reasoning models like Qwen3 or Phi-4, reasoning is often enclosed in tags (e.g., `<think>`). When `split_thinking: True` is configured:
- `ChatTemplateStrategy.transform_message` identifies these tags [src/axolotl/prompt_strategies/chat_template.py:738-784]().
- It extracts the reasoning text into a `reasoning_content` property.
- The `ChatTemplatePrompter` passes this to the Jinja template via `template_thinking_key` [src/axolotl/prompt_strategies/chat_template.py:67-68](), [src/axolotl/prompt_strategies/chat_template.py:96-96]().

Sources: [src/axolotl/prompt_strategies/chat_template.py:67-96](), [src/axolotl/prompt_strategies/chat_template.py:738-784](), [tests/prompt_strategies/test_chat_templates_thinking.py:63-124]()

### Tool Calling

Axolotl supports structured tool calling where tools are passed as a separate column or field and loaded via the chat template:
- `ChatTemplatePrompter.build_prompt` passes `tools` to the tokenizer or processor's `apply_chat_template` method [src/axolotl/prompt_strategies/chat_template.py:127-129]().
- Built-in templates dynamically render tool definitions and handle tool-call message blocks.

Sources: [src/axolotl/prompt_strategies/chat_template.py:127-129](), [docs/dataset-formats/conversation.qmd:170-217]()

### Jinja Template Analyzer

The `JinjaTemplateAnalyzer` class performs static analysis of Jinja templates using Jinja2 AST parsing to discover which message variables (e.g., `message.tool_calls`, `message.reasoning_content`) are accessed [src/axolotl/prompt_strategies/jinja_template_analyzer.py:43-62](). This enables selective extraction of required fields from the raw dataset, improving performance [src/axolotl/prompt_strategies/chat_template.py:82-84]().

Sources: [src/axolotl/prompt_strategies/chat_template.py:82-84](), [src/axolotl/prompt_strategies/jinja_template_analyzer.py:43-131]()

---

# Page: Tokenization & Label Masking

# Tokenization & Label Masking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ministral3/README.md](examples/ministral3/README.md)
- [examples/qwen3-next/qwen3-next-80b-a3b-nvfp4-lora.yaml](examples/qwen3-next/qwen3-next-80b-a3b-nvfp4-lora.yaml)
- [examples/qwen3/30b-a3b-nvfp4-lora.yaml](examples/qwen3/30b-a3b-nvfp4-lora.yaml)
- [examples/qwen3/README.md](examples/qwen3/README.md)
- [examples/shieldstral/README.md](examples/shieldstral/README.md)
- [examples/shieldstral/shieldstral-3b-lora.yaml](examples/shieldstral/shieldstral-3b-lora.yaml)
- [examples/shieldstral/shieldstral-3b-vision-lora.yaml](examples/shieldstral/shieldstral-3b-vision-lora.yaml)
- [src/axolotl/datasets.py](src/axolotl/datasets.py)
- [src/axolotl/integrations/kernels/adapters/glm_moe_dsa.py](src/axolotl/integrations/kernels/adapters/glm_moe_dsa.py)
- [src/axolotl/integrations/kernels/adapters/qwen3_moe.py](src/axolotl/integrations/kernels/adapters/qwen3_moe.py)
- [src/axolotl/prompt_strategies/alpaca_chat.py](src/axolotl/prompt_strategies/alpaca_chat.py)
- [src/axolotl/prompt_strategies/alpaca_w_system.py](src/axolotl/prompt_strategies/alpaca_w_system.py)
- [src/axolotl/prompt_strategies/context_qa.py](src/axolotl/prompt_strategies/context_qa.py)
- [src/axolotl/prompt_strategies/user_defined.py](src/axolotl/prompt_strategies/user_defined.py)
- [src/axolotl/prompt_tokenizers.py](src/axolotl/prompt_tokenizers.py)
- [src/axolotl/prompters.py](src/axolotl/prompters.py)
- [src/axolotl/utils/chat_templates/templates/qwen3.jinja](src/axolotl/utils/chat_templates/templates/qwen3.jinja)
- [src/axolotl/utils/data/work_queue.py](src/axolotl/utils/data/work_queue.py)
- [src/axolotl/utils/mistral/mistral_tokenizer.py](src/axolotl/utils/mistral/mistral_tokenizer.py)
- [src/axolotl/utils/tokenization.py](src/axolotl/utils/tokenization.py)
- [tests/fixtures/conversation.json](tests/fixtures/conversation.json)
- [tests/fixtures/conversation.tokenized.json](tests/fixtures/conversation.tokenized.json)
- [tests/hf_offline_utils.py](tests/hf_offline_utils.py)
- [tests/test_prompt_tokenizers.py](tests/test_prompt_tokenizers.py)
- [tests/test_prompters.py](tests/test_prompters.py)
- [tests/test_tokenizers.py](tests/test_tokenizers.py)
- [tests/utils/data/test_work_queue.py](tests/utils/data/test_work_queue.py)
- [tests/utils/test_mistral_tokenizer.py](tests/utils/test_mistral_tokenizer.py)

</details>



## Purpose and Scope

This page documents how Axolotl tokenizes text prompts, loads tokenizers, and applies label masking to control which tokens are used for training loss computation. Label masking determines which parts of a conversation or document the model learns from by setting targets to `IGNORE_TOKEN_ID` for tokens that should be excluded from loss calculation.

For information about prompt formatting strategies, see [Prompt Strategies](#4.1). For chat template configuration, see [Chat Templates](#4.2). For efficient batching of tokenized sequences, see [Sample Packing](#4.4).

**Sources:** [src/axolotl/prompt_tokenizers.py:1-105](), [src/axolotl/prompters.py:1-26]()

---

## Tokenizer Loading & Backend Initialization

Axolotl initializes tokenizers via `load_tokenizer` [tests/test_tokenizers.py:9](), which wraps Hugging Face's `PreTrainedTokenizer` and custom backends like `HFMistralTokenizer` [src/axolotl/utils/mistral/mistral_tokenizer.py:19-35](). 

Key responsibilities during tokenizer loading include:
*   Configuring fast versus slow tokenizer implementations based on configuration flags [tests/test_tokenizers.py:22-42]().
*   Adding special tokens or additional special tokens (e.g., `<|im_start|>`) and managing vocabulary expansion [tests/test_tokenizers.py:79-94]().
*   Applying `added_tokens_overrides` to map specific token IDs to reserved or custom strings [tests/test_tokenizers.py:96-119]().
*   Handling special token modules to save constraints when training PEFT/LoRA adapters [tests/test_tokenizers.py:44-77]().

```mermaid
graph TB
    Config["DictDefault(tokenizer_config)"] --> LoadTokenizer["load_tokenizer"]
    LoadTokenizer -->|StandardHF| PreTrained["PreTrainedTokenizerFast"]
    LoadTokenizer -->|MistralBackend| MistralTok["HFMistralTokenizer"]
    PreTrained --> SpecialTokens["Special Tokens & Added Overrides"]
    MistralTok --> SpecialTokens
    SpecialTokens --> FinalTokenizer["Configured Tokenizer Instance"]
```

**Tokenizer Loading Pipeline from Configuration to Runtime Object**

**Sources:** [tests/test_tokenizers.py:15-161](), [src/axolotl/utils/mistral/mistral_tokenizer.py:19-35]()

---

## Core Concepts & Data Structures

### The IGNORE_TOKEN_ID Constant

Axolotl uses the constant `IGNORE_TOKEN_ID = -100` (also referenced as `IGNORE_INDEX` in prompt tokenizers) to mark tokens that should be excluded from loss computation. This matches PyTorch's default `CrossEntropyLoss(ignore_index=-100)`.

```python
# From prompt_tokenizers.py
IGNORE_INDEX = -100

# From prompters.py  
IGNORE_TOKEN_ID = -100
```

**Sources:** [src/axolotl/prompt_tokenizers.py:14](), [src/axolotl/prompters.py:11]()

### Labels as Copies of Input IDs

During tokenization inside `PromptTokenizingStrategy._tokenize()`, the `labels` field is initially created as an exact copy of `input_ids`. Masking is then applied selectively:

```python
# From PromptTokenizingStrategy._tokenize
result["labels"] = result["input_ids"].copy()
```

**Sources:** [src/axolotl/prompt_tokenizers.py:73-105]()

---

## Tokenization Process Flow

```mermaid
graph TB
    RawTextPrompt["NaturalLanguagePrompt"] --> TokenizeMethod["PromptTokenizingStrategy._tokenize"]
    TokenizeMethod --> InputIDs["input_ids: [1, 319, 13563, ...]"]
    TokenizeMethod --> AttentionMask["attention_mask: [1, 1, 1, ...]"]
    InputIDs --> CopyLabels["labels = input_ids.copy()"]
    CopyLabels --> MaskingStrategy["InstructionPromptTokenizingStrategy.tokenize_prompt"]
    MaskingStrategy --> MaskedLabels["labels: [-100, -100, 13563, ...]"]
    MaskedLabels --> TokenizedDataset["TokenizedPromptDataset"]
    InputIDs --> TokenizedDataset
    AttentionMask --> TokenizedDataset
```

**Tokenization Process Bridge from Natural Language Space to Code Entities**

The `_tokenize` method in `PromptTokenizingStrategy` handles base tokenization mechanics:
1. Calls the `tokenizer` with truncation and `max_length` limits [src/axolotl/prompt_tokenizers.py:81-87]().
2. Appends `eos_token_id` if missing and the sequence is shorter than `max_length` [src/axolotl/prompt_tokenizers.py:92-99]().
3. Optionally strips `bos_token_id` if requested [src/axolotl/prompt_tokenizers.py:100-103]().
4. Copies `input_ids` into `labels` [src/axolotl/prompt_tokenizers.py:104]().

**Sources:** [src/axolotl/prompt_tokenizers.py:73-105](), [src/axolotl/datasets.py:19-79]()

---

## Label Masking Mechanisms

### Basic Instruction-Based Masking and `train_on_inputs`

For instruction-response datasets, `InstructionPromptTokenizingStrategy` checks the `train_on_inputs` configuration flag. When `train_on_inputs=False`, the instruction/prompt portion of the tokens has its labels replaced with `IGNORE_INDEX` (`-100`), ensuring the model only computes loss on the generated response tokens.

```mermaid
graph LR
    UserPromptTokens["UserPromptTokens"] -->|TrainOnInputsFalse| Masked["labels: IGNORE_INDEX (-100)"]
    ResponseTokens["ResponseTokens"] -->|AlwaysTrained| Kept["labels: token_ids"]
```

**Instruction Masking Behavior**

Implementation logic in `InstructionPromptTokenizingStrategy.tokenize_prompt`:
```python
if not self.train_on_inputs:
    user_prompt_len = len(tokenized_prompt["input_ids"])
    tokenized_prompt["labels"] = [IGNORE_INDEX] * user_prompt_len
```

**Sources:** [src/axolotl/prompt_tokenizers.py:118-143](), [tests/test_prompt_tokenizers.py:62-82]()

### Fine-Grained Masking: Roles, Train Detail, and Content Parts

For advanced prompt strategies and chat templates:
*   **`roles_to_train`**: Restricts loss computation to specific message authors (e.g., `["assistant"]`), masking out system and user turns.
*   **`train_on_eos`**: Determines whether End-of-Sequence tokens are included in loss calculations (`turn`, `last`, or `all`).
*   **`train_detail` & Content Parts**: Allows precise subset masking within a message based on character offsets or specialized content markers mapped via utility functions [src/axolotl/prompt_strategies/chat_template.py:169-192]().

**Sources:** [src/axolotl/prompt_strategies/alpaca_chat.py:1-23](), [src/axolotl/prompt_strategies/alpaca_w_system.py:11-52]()

---

## Implementation Components & Class Hierarchy

```mermaid
classDiagram
    class PromptTokenizingStrategy {
        +Prompter prompter
        +PreTrainedTokenizer tokenizer
        +bool train_on_inputs
        +int sequence_len
        +tokenize_prompt(prompt) dict
        +_tokenize(prompt, add_eos_token, strip_bos_token) BatchEncoding
    }
    
    class InstructionPromptTokenizingStrategy {
        +tokenize_prompt(prompt) dict
        +parse_instruction_fields(prompt) tuple
        +_build_full_prompt(instruction, input, response) str
    }
    
    class AlpacaPromptTokenizingStrategy {
        +parse_instruction_fields(prompt) tuple
    }

    class TokenizedPromptDataset {
        +PromptTokenizingStrategy prompt_tokenizer
        +process(dataset) Dataset
    }
    
    PromptTokenizingStrategy <|-- InstructionPromptTokenizingStrategy
    InstructionPromptTokenizingStrategy <|-- AlpacaPromptTokenizingStrategy
    TokenizedPromptDataset --> PromptTokenizingStrategy : utilizes
```

**Prompt Tokenizing Strategy Class Hierarchy and Dataset Wrapping**

**Sources:** [src/axolotl/prompt_tokenizers.py:43-174](), [src/axolotl/datasets.py:19-79]()

---

## Validation and Debugging Utilities

Axolotl includes diagnostic tools in `src/axolotl/utils/tokenization.py` to inspect and color-code token labels prior to training:
*   `check_example_labels`: Iterates over dataset examples, rendering tokens in green (actively trained, `label_id != -100`), red (`IGNORE_TOKEN_ID`, `-100`), or yellow (padding/special tokens) [src/axolotl/utils/tokenization.py:25-54]().
*   `check_rl_example_labels`: Provides specialized debugging for RLHF/preference datasets, segregating prompts, chosen completions, and rejected completions [src/axolotl/utils/tokenization.py:76-120]().

**Sources:** [src/axolotl/utils/tokenization.py:10-120](), [tests/test_prompt_tokenizers.py:78-82]()

---

# Page: Sample Packing

# Sample Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/4d-mask.png](docs/images/4d-mask.png)
- [examples/colab-notebooks/colab-axolotl-example.ipynb](examples/colab-notebooks/colab-axolotl-example.ipynb)
- [examples/minimax/m2-qlora.yaml](examples/minimax/m2-qlora.yaml)
- [scripts/cutcrossentropy_install.py](scripts/cutcrossentropy_install.py)
- [src/axolotl/common/architectures.py](src/axolotl/common/architectures.py)
- [src/axolotl/integrations/cut_cross_entropy/README.md](src/axolotl/integrations/cut_cross_entropy/README.md)
- [src/axolotl/integrations/cut_cross_entropy/__init__.py](src/axolotl/integrations/cut_cross_entropy/__init__.py)
- [src/axolotl/integrations/cut_cross_entropy/args.py](src/axolotl/integrations/cut_cross_entropy/args.py)
- [src/axolotl/monkeypatch/data/__init__.py](src/axolotl/monkeypatch/data/__init__.py)
- [src/axolotl/monkeypatch/data/batch_dataset_fetcher.py](src/axolotl/monkeypatch/data/batch_dataset_fetcher.py)
- [src/axolotl/monkeypatch/multipack.py](src/axolotl/monkeypatch/multipack.py)
- [src/axolotl/utils/samplers/multipack.py](src/axolotl/utils/samplers/multipack.py)
- [tests/e2e/integrations/test_cut_cross_entropy.py](tests/e2e/integrations/test_cut_cross_entropy.py)
- [tests/e2e/multigpu/test_cce_lora_lm_head.py](tests/e2e/multigpu/test_cce_lora_lm_head.py)
- [tests/e2e/patched/test_cli_integrations.py](tests/e2e/patched/test_cli_integrations.py)
- [tests/integrations/test_cut_cross_entropy_args.py](tests/integrations/test_cut_cross_entropy_args.py)
- [tests/test_packed_batch_sampler.py](tests/test_packed_batch_sampler.py)

</details>



Sample packing is an optimization technique that reduces padding waste during training by combining multiple variable-length sequences into fixed-capacity batches. This page covers the implementation, configuration, and operational details of Axolotl's sample packing system, including the `MultipackBatchSampler`, bin packing algorithms, and integration with both map-style and streaming datasets.

---

## Overview and Purpose

Sample packing addresses the inefficiency of padding sequences to a fixed length by intelligently combining shorter sequences into "bins" (batches) up to a maximum token capacity. Instead of training on individual padded sequences where a large portion of the tensor might be `pad_token`, the model trains on densely packed batches that minimize wasted computation.

**Key benefits:**
- **Increased Throughput:** Maximizes training throughput by maximizing token utilization per batch [src/axolotl/utils/samplers/multipack.py:2-4]().
- **Efficiency:** The First-Fit Decreasing (FFD) algorithm ensures optimal sequence placement [src/axolotl/utils/samplers/multipack.py:39-40]().
- **Memory Optimization:** By packing samples, the framework can maintain higher effective batch sizes without increasing VRAM consumption from padding overhead.

Sources: [src/axolotl/utils/samplers/multipack.py:1-4](), [src/axolotl/utils/samplers/multipack.py:25-38]()

---

## Core Components

### MultipackBatchSampler

The `MultipackBatchSampler` class is the primary engine for sample packing. It extends PyTorch's `BatchSampler` to produce batches where each batch contains multiple "bins" (packed sequences).

```python
class MultipackBatchSampler(BatchSampler):
    def __init__(
        self,
        sampler: Union[Sampler[int], Iterable[int]],
        batch_size: int,              # Number of bins per batch
        batch_max_len: int,            # Maximum sequence length (bin capacity)
        lengths: np.ndarray,           # Sequence lengths
        # ... other parameters
    )
```
[src/axolotl/utils/samplers/multipack.py:244-255]()

**Key methods:**
- `generate_batches(set_stats: bool)`: Executes the packing logic and returns a list of batches [src/axolotl/utils/samplers/multipack.py:333-334]().
- `efficiency()`: Calculates the packing efficiency ratio (total tokens used / total token slots) [src/axolotl/utils/samplers/multipack.py:395-404]().
- `gather_efficiency()`: Synchronizes efficiency statistics across distributed ranks using `reduce_and_broadcast` [src/axolotl/utils/samplers/multipack.py:406-430]().

Sources: [src/axolotl/utils/samplers/multipack.py:244-473](), [src/axolotl/utils/distributed.py:18-18]()

### Multipack Batch Fetcher

Axolotl uses monkey patching to allow the standard PyTorch `DataLoader` to handle the nested batch structures (list-of-lists) produced by the `MultipackBatchSampler`.

Title: "Multipack Data Loading and Fetching Flow"
```mermaid
graph TD
    subgraph "PyTorch Data Loading"
        DL["DataLoader"]
        Fetcher["_MapDatasetFetcher"]
    end

    subgraph "Axolotl Multipack Logic"
        MPS["MultipackBatchSampler"]
        Patch["apply_multipack_dataloader_patch()"]
    end

    DL -->|Uses| MPS
    Patch -->|Overwrites| Fetcher
    MPS -->|Yields| NestedIdx["NestedIndices"]
    NestedIdx --> Fetcher
    Fetcher -->|Unpacks & Collates| FinalBatch["PackedTrainingBatch"]
```
Sources: [src/axolotl/monkeypatch/data/batch_dataset_fetcher.py:12-76](), [tests/test_packed_batch_sampler.py:51-57]()

---

## Bin Packing Algorithms

### First-Fit Decreasing (FFD)

The FFD algorithm sorts sequences by length in descending order and places each sequence in the first bin with sufficient remaining capacity. Axolotl implements this using `numba.njit` for high performance.

```python
@numba.njit
def ffd_check(sequence_lengths: np.ndarray, bin_capacity: int, num_bins: int) -> bool:
    """Checks if sequences fit in specified number of bins."""
    sequence_lengths = np.sort(sequence_lengths)[::-1]
    bins = np.full((num_bins,), bin_capacity, dtype=sequence_lengths.dtype)
    # ... logic to try placing each size in the first bin it fits
```
[src/axolotl/utils/samplers/multipack.py:24-57]()

### Implementation: pack_group

The `pack_group` function performs the actual binning. It tracks `bins_remaining_space` and `bins_assigned_sequences` to ensure sequences are placed optimally without exceeding `bin_capacity` or `bin_size` (maximum sequences per bin) [src/axolotl/utils/samplers/multipack.py:82-83]().

Sources: [src/axolotl/utils/samplers/multipack.py:60-112]()

---

## Parallel vs Sequential Packing

### Parallel Packing

Parallel packing divides sequences into groups and processes them concurrently using `pack_parallel`. It utilizes a `ProcessPoolExecutor` to map the `_process_group` function across available CPU cores [src/axolotl/utils/samplers/multipack.py:184-188]().

Title: "Parallel Bin Packing Pipeline"
```mermaid
flowchart TD
    Start["pack_parallel"] --> CreateTasks["SplitSequenceLengthsIntoGroups"]
    CreateTasks --> CheckProc{"NumProcessesGreaterThanOne"}
    CheckProc -->|Yes| Parallel["ProcessPoolExecutorMap(_process_group)"]
    CheckProc -->|No| Sequential["RunProcessGroupSequentially"]
    Parallel --> Merge["ExtendAllBinsList"]
    Sequential --> Merge
    Merge --> Return["ReturnListOfBins"]
```
Sources: [src/axolotl/utils/samplers/multipack.py:125-190]()

### Sequential Packing

Sequential packing via `allocate_sequentially` preserves the relative order of examples while still performing packing. This is critical for certain training regimes where data order matters. It distributes bins across ranks using a round-robin approach to ensure balanced workloads [src/axolotl/utils/samplers/multipack.py:193-241]().

Sources: [src/axolotl/utils/samplers/multipack.py:193-241]()

---

## Model Patching for Multipack

When sample packing is used, the model's attention mechanism must be patched to handle the concatenated sequences within a single bin. Without patching, the model would treat multiple samples in one bin as a single continuous sequence, leading to incorrect causal attention.

Axolotl provides `patch_for_multipack` in `src/axolotl/monkeypatch/multipack.py`. This redirects `_get_unpad_data` for Flash Attention models to Axolotl's version, which handles the segment IDs encoded in the attention mask [src/axolotl/monkeypatch/multipack.py:70-79]().

**Supported Model Types:**
- Llama (v1-v4), Mistral, Mixtral, Qwen (v2-v3.5), Gemma (v1-v3), Phi, and many others [src/axolotl/monkeypatch/multipack.py:13-67]().

Sources: [src/axolotl/monkeypatch/multipack.py:13-95]()

---

## Streaming Dataset Support

For large-scale pretraining or when memory constraints prevent loading the entire dataset, Axolotl supports packing for streaming (iterable) datasets via `_prepare_streaming_dataset` [src/axolotl/utils/data/sft.py:125-129]().

- **Wrapping:** The dataset is wrapped using `wrap_streaming_dataset` [src/axolotl/utils/data/sft.py:29-29]().
- **Packing Logic:** When `cfg.sample_packing` is enabled for streaming, it loads the dataset incrementally [src/axolotl/utils/data/sft.py:138-145]().
- **Validation:** For evaluation datasets, Axolotl validates that the split is large enough for packing to avoid division by zero errors [src/axolotl/utils/data/sft.py:106-112]().

Sources: [src/axolotl/utils/data/sft.py:125-173](), [tests/test_packed_batch_sampler.py:25-50]()

---

## Configuration and Validation

### Config Parameters

| Parameter | Description |
|-----------|-------------|
| `sample_packing` | Enables packing for training [src/axolotl/utils/data/sft.py:106-106](). |
| `eval_sample_packing` | Enables packing for evaluation. Set automatically to match `sample_packing` unless explicitly disabled [examples/colab-notebooks/colab-axolotl-example.ipynb:163-163](). |
| `sample_packing_group_size` | Number of sequences to process in each parallel packing group [src/axolotl/utils/data/shared.py:59-59](). |
| `sample_packing_bin_size` | Maximum number of sequences allowed in a single packed bin [src/axolotl/utils/data/shared.py:58-58](). |
| `sample_packing_sequentially` | If true, uses `allocate_sequentially` to preserve example order [src/axolotl/utils/data/shared.py:60-60](). |

### Memory Leak Prevention
When `sample_packing` is enabled, Axolotl's configuration validator often enforces `pad_to_sequence_len: true` to prevent memory leaks associated with variable-length tensors in certain backends [examples/colab-notebooks/colab-axolotl-example.ipynb:164-164]().

Sources: [examples/colab-notebooks/colab-axolotl-example.ipynb:161-166](), [src/axolotl/utils/data/shared.py:51-63]()

---

# Page: Performance Optimizations

# Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/optimizations.qmd](docs/optimizations.qmd)
- [examples/voxtral/voxtral-mini-audio-qlora.yml](examples/voxtral/voxtral-mini-audio-qlora.yml)
- [src/axolotl/integrations/liger/README.md](src/axolotl/integrations/liger/README.md)
- [src/axolotl/integrations/liger/__init__.py](src/axolotl/integrations/liger/__init__.py)
- [src/axolotl/integrations/liger/args.py](src/axolotl/integrations/liger/args.py)
- [src/axolotl/loaders/processor.py](src/axolotl/loaders/processor.py)
- [src/axolotl/loaders/tokenizer.py](src/axolotl/loaders/tokenizer.py)
- [src/axolotl/utils/mistral/mistral3_processor.py](src/axolotl/utils/mistral/mistral3_processor.py)
- [src/axolotl/utils/schemas/model.py](src/axolotl/utils/schemas/model.py)
- [tests/test_model_support_callsites.py](tests/test_model_support_callsites.py)
- [tests/test_revision_parameter.py](tests/test_revision_parameter.py)
- [tests/utils/test_mistral3_processor.py](tests/utils/test_mistral3_processor.py)

</details>



Axolotl provides a comprehensive suite of performance and memory optimizations designed to maximize training throughput, reduce VRAM consumption, and support large-scale language model fine-tuning. These capabilities span specialized Triton and CUDA kernels, advanced attention backends, memory management routines like activation and layer offloading, distributed sequence/context parallelism, and alternative optimization algorithms.

## Optimization Overview

The following architecture diagram illustrates how Axolotl translates high-level configuration flags into low-level monkey-patches and plugin integrations during model loading and trainer construction.

### Optimization Architecture
```mermaid
graph TD
    subgraph "Configuration Space"
        CFG["AxolotlInputConfig"]
        OPT_FLG["Optimization Flags"]
    end

    subgraph "Code Entity Space"
        ML["ModelLoader"]
        PM["PatchManager"]
        TB["TrainerBuilderBase"]
        LOM["LayerOffloadingMixin"]
        SPCM["SequenceParallelContextManager"]
    end

    CFG -->|"defines"| OPT_FLG
    OPT_FLG -->|"triggers"| PM
    PM -->|"patches"| ML
    TB -->|"integrates"| LOM
    TB -->|"uses"| SPCM

    subgraph "Specific Optimizations"
        CCE["CutCrossEntropyPlugin"]
        Liger["LigerPlugin"]
        FA["FlashAttention Hijacks"]
        MP["MultipackBatchSampler"]
    end

    PM --> CCE
    PM --> Liger
    PM --> FA
    TB --> MP
```
Sources:
- [src/axolotl/utils/schemas/model.py:12-111]()
- [src/axolotl/integrations/liger/__init__.py:22-27]()

### Code Entity Mapping
The following diagram bridges high-level performance concepts directly to concrete code entities and plugin classes within the Axolotl codebase.

```mermaid
graph LR
    subgraph "Optimization Concepts"
        CCE_CNCPT["VRAM Reduction Loss"]
        PACK_CNCPT["Throughput Packing"]
        KERN_CNCPT["Fused Kernels Liger"]
        ATTN_CNCPT["Attention Speedup"]
    end

    subgraph "Code Entities"
        CCE_CODE["CutCrossEntropyPlugin"]
        MP_CODE["patch_for_multipack"]
        LIG_CODE["LigerPlugin"]
        F_ATTN["patch_fa_llama_cross_entropy"]
    end

    CCE_CNCPT --- CCE_CODE
    PACK_CNCPT --- MP_CODE
    KERN_CNCPT --- LIG_CODE
    ATTN_CNCPT --- F_ATTN
```
Sources:
- [src/axolotl/integrations/liger/__init__.py:22-27]()
- [src/axolotl/integrations/liger/args.py:30-82]()

## Key Optimization Categories

### 1. Cut Cross Entropy
Cut Cross Entropy reduces peak VRAM usage during loss calculation by chunking logit matrices and avoiding full materialization. This optimization is integrated via a dedicated plugin architecture and requires specific runtime support forks.

For details, see [Cut Cross Entropy](#5.1).

Sources:
- [src/axolotl/integrations/liger/__init__.py:15-20]()

### 2. Multipack Optimizations
Multipack sample packing optimizes GPU utilization by packing multiple shorter sequences into a single tensor block up to the sequence length limit. Axolotl patches sequence unpadding functions and handles distributed coordination via specialized samplers.

For details, see [Multipack Optimizations](#5.2).

Sources:
- [docs/optimizations.qmd:14-20]()

### 3. Attention Mechanisms
Axolotl supports multiple attention backends, including Flash Attention 2, xFormers, SDP, Flex Attention, and SageAttention. It handles architecture-specific attention adjustments through dynamic monkey-patching strategies and variable-length sequence support.

For details, see [Attention Mechanisms](#5.3).

Sources:
- [docs/optimizations.qmd:21-30]()

### 4. Gradient Checkpointing & Activation Offloading
To fit larger models into limited hardware, Axolotl provides selective activation checkpointing, tiled MLP computations, and offloading mechanisms that stream intermediate states to CPU RAM or disk.

For details, see [Gradient Checkpointing & Activation Offloading](#5.4).

Sources:
- [docs/optimizations.qmd:49-55]()

### 5. Liger Kernels
Liger Kernel integration provides performant, lightweight Triton-native fused operators (such as RMSNorm, gated activations, and cross-entropy losses) [src/axolotl/integrations/liger/__init__.py:15-20]() configurable via `LigerArgs` [src/axolotl/integrations/liger/args.py:30-82](). It supports alternative backends like `cutile` and `cutedsl` [src/axolotl/integrations/liger/args.py:27-82]().

For details, see [Liger Kernels](#5.5).

Sources:
- [src/axolotl/integrations/liger/args.py:30-82]()

### 6. Quantization & QAT
Axolotl supports quantization-aware training (QAT), post-training quantization (PTQ), and formats such as NF4, NVFP4, and MX formats via `torchao` and `model_quantization_config` bindings [src/axolotl/utils/schemas/model.py:96-101]().

For details, see [Quantization & QAT](#5.6).

Sources:
- [src/axolotl/utils/schemas/model.py:96-101]()

### 7. Custom Optimizers & Schedulers
Non-standard memory-efficient or speed-focused optimizers (such as Muon, DistMuon, Dion, ADOPT, CAME, QGaLore, and LoRA+) along with specialized learning rate schedulers and mixed precision/FP8 recipes are fully integrated.

For details, see [Custom Optimizers & Schedulers](#5.7).

Sources:
- [docs/optimizations.qmd:1-123]()

## Memory Management Techniques

| Technique | Requirement | Description |
|-----------|------------|-------------|
| **Gradient Checkpointing** | Native HF / Trainer | Trades compute for memory by re-calculating activations during backward passes. |
| **Layer Offloading** | `layer_offloading: true` | Offloads frozen decoder layer parameters to CPU and streams them back via CUDA prefetching. |
| **Liger Fused Kernels** | `liger_*` flags | Replaces standard layers with memory-efficient Triton operations [src/axolotl/integrations/liger/args.py:30-82](). |

### Offloading Logic Flow
```mermaid
sequenceDiagram
    participant CPU as "CPU/Disk Pinned Memory"
    participant GPU as "GPU VRAM"
    participant Stream as "CUDA Prefetch Stream"

    Note over CPU, GPU: Forward Pass Offloading
    CPU->>Stream: Async Load Weights/Activations
    GPU->>GPU: Execute Layer N
    Stream->>GPU: Sync Data for Layer N+1
    GPU->>CPU: Offload/Free Layer N
```
Sources:
- [docs/optimizations.qmd:49-63]()

## Compatibility Matrix

| Optimization Category | Supported Backends / Libraries | Primary Target Models |
|-----------------------|--------------------------------|-----------------------|
| **Liger Kernels** | Triton, `cutile`, `cutedsl` [src/axolotl/integrations/liger/args.py:27-82]() | Llama, Mistral, Qwen, Gemma families |
| **Attention Backends** | FlashAttention 2, xFormers, SDPA, Flex | Causal LM & Multimodal architectures |
| **Quantization** | `torchao`, bitsandbytes, `llmcompressor` [src/axolotl/utils/schemas/model.py:96-101]() | MoE and Dense transformer models |

Sources:
- [src/axolotl/integrations/liger/args.py:27-82]()
- [src/axolotl/utils/schemas/model.py:96-101]()

---

# Page: Cut Cross Entropy

# Cut Cross Entropy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/colab-notebooks/colab-axolotl-example.ipynb](examples/colab-notebooks/colab-axolotl-example.ipynb)
- [examples/minimax/m2-qlora.yaml](examples/minimax/m2-qlora.yaml)
- [scripts/cutcrossentropy_install.py](scripts/cutcrossentropy_install.py)
- [src/axolotl/common/architectures.py](src/axolotl/common/architectures.py)
- [src/axolotl/integrations/cut_cross_entropy/README.md](src/axolotl/integrations/cut_cross_entropy/README.md)
- [src/axolotl/integrations/cut_cross_entropy/__init__.py](src/axolotl/integrations/cut_cross_entropy/__init__.py)
- [src/axolotl/integrations/cut_cross_entropy/args.py](src/axolotl/integrations/cut_cross_entropy/args.py)
- [src/axolotl/monkeypatch/multipack.py](src/axolotl/monkeypatch/multipack.py)
- [tests/e2e/integrations/test_cut_cross_entropy.py](tests/e2e/integrations/test_cut_cross_entropy.py)
- [tests/e2e/multigpu/test_cce_lora_lm_head.py](tests/e2e/multigpu/test_cce_lora_lm_head.py)
- [tests/e2e/patched/test_cli_integrations.py](tests/e2e/patched/test_cli_integrations.py)
- [tests/integrations/test_cut_cross_entropy_args.py](tests/integrations/test_cut_cross_entropy_args.py)

</details>



Cut Cross Entropy (CCE) is a performance optimization plugin that reduces VRAM usage during loss calculation by optimizing the cross-entropy operation. It is based on Apple's ML research (`https://github.com/apple/ml-cross-entropy`) and integrated into Axolotl through the plugin system [src/axolotl/integrations/cut_cross_entropy/__init__.py:16-20]().

For information about other performance optimizations, see [Performance Optimizations](#5). For details on the plugin system architecture, see [Plugin Architecture](#8.1).

## Purpose and Scope

This document covers:
- The CCE optimization technique, VRAM reduction benefits, and numerical stability options.
- The `CutCrossEntropyPlugin` implementation and lifecycle integration [src/axolotl/integrations/cut_cross_entropy/__init__.py:44-122]().
- Installation requirements, package source requirements, and the `AXOLOTL_CCE_FORK` check [src/axolotl/integrations/cut_cross_entropy/__init__.py:52-87]().
- Configuration options and validation logic in `CutCrossEntropyArgs` [src/axolotl/integrations/cut_cross_entropy/args.py:28-81]().
- Supported model architectures and dynamic patching mechanisms [src/axolotl/integrations/cut_cross_entropy/README.md:46-136](), [src/axolotl/integrations/cut_cross_entropy/__init__.py:165-181]().

Sources: [src/axolotl/integrations/cut_cross_entropy/README.md:1-5](), [src/axolotl/integrations/cut_cross_entropy/__init__.py:16-20]()

## Overview

Cut Cross Entropy optimizes the standard cross-entropy loss computation used during language model training. The standard approach computes logits for the entire vocabulary at each position, then applies cross-entropy loss. CCE reduces memory footprint by restructuring this computation, allowing larger batch sizes or longer sequences with the same VRAM budget.

### Key Benefits

| Benefit | Description |
|---------|-------------|
| **Reduced VRAM** | Lower memory usage during loss calculation by avoiding full logit materialization. |
| **Larger Batches** | Enables larger effective batch sizes or longer sequence lengths. |
| **FP32 Accumulation** | Optional `cut_cross_entropy_accum_c_fp32` for numerical stability with large vocabularies [src/axolotl/integrations/cut_cross_entropy/args.py:34-39](). |
| **Gradient Chunking** | Optional `cut_cross_entropy_c_grad_chunk_size` to bound peak backward memory via `recommend_c_grad_chunk_size` [src/axolotl/integrations/cut_cross_entropy/args.py:40-45](), [src/axolotl/integrations/cut_cross_entropy/__init__.py:152-163](). |
| **Broad Compatibility** | Supports 100+ model variants including Llama, Qwen, and DeepSeek [src/axolotl/integrations/cut_cross_entropy/README.md:46-136](). |

Sources: [src/axolotl/integrations/cut_cross_entropy/README.md:1-5](), [src/axolotl/integrations/cut_cross_entropy/__init__.py:18-20](), [src/axolotl/integrations/cut_cross_entropy/args.py:34-45]()

## Integration Architecture & Data Flow

The following diagram bridges natural language configuration concepts to the underlying code entities (`CutCrossEntropyPlugin`, `_check_requirements`, `cce_patch`, `_resolve_c_grad_chunk_size`) during the initialization lifecycle.

Title: "Cut Cross Entropy Initialization and Patching Workflow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        YAMLConfig["YAML Configuration File<br/>plugins: [CutCrossEntropyPlugin]<br/>cut_cross_entropy: true"]
        Validation["Config Validation<br/>CutCrossEntropyArgs"]
    end

    subgraph "CodeEntitySpace"
        PluginClass["axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin"]
        ReqCheck["CutCrossEntropyPlugin._check_requirements()"]
        ChunkResolver["CutCrossEntropyPlugin._resolve_c_grad_chunk_size()"]
        UpstreamPatch["cut_cross_entropy.transformers.patch.cce_patch()"]
    end

    YAMLConfig --> Validation
    Validation --> PluginClass
    PluginClass --> ReqCheck
    ReqCheck --> ChunkResolver
    ChunkResolver --> UpstreamPatch
```

Sources: [src/axolotl/integrations/cut_cross_entropy/__init__.py:44-123](), [src/axolotl/integrations/cut_cross_entropy/args.py:28-81]()

## Requirements & AXOLOTL_CCE_FORK

### PyTorch Version
CCE requires PyTorch 2.4.0 or higher. The plugin explicitly validates this version in `_check_requirements()` [src/axolotl/integrations/cut_cross_entropy/__init__.py:52-61]().

### Package Installation & Fork Requirement
CCE requires Axolotl's specific fork of Apple's `cut-cross-entropy` package with transformers support (`cut-cross-entropy[transformers]`). The plugin verifies the presence of `cut_cross_entropy.transformers` and checks the `AXOLOTL_CCE_FORK` flag defined in the patch module [src/axolotl/integrations/cut_cross_entropy/__init__.py:63-87]().

- **Installation Command**:
  ```bash
  pip3 uninstall -y cut-cross-entropy && pip3 install "cut-cross-entropy[transformers] @ git+https://github.com/axolotl-ai-cloud/ml-cross-entropy.git@v0.1.0-rc0"
  ```
- **Helper Script**:
  ```bash
  python scripts/cutcrossentropy_install.py | sh
  ```

Sources: [src/axolotl/integrations/cut_cross_entropy/README.md:7-23](), [src/axolotl/integrations/cut_cross_entropy/__init__.py:38-87](), [scripts/cutcrossentropy_install.py:1-33]()

## Configuration Options

### YAML Configuration Pattern
Enable CCE and configure its advanced options in your training YAML configuration file:

```yaml
plugins:
  - axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin

cut_cross_entropy: true
cut_cross_entropy_accum_c_fp32: true
cut_cross_entropy_c_grad_chunk_size: auto
```

### Validation Logic (`CutCrossEntropyArgs`)
The `CutCrossEntropyArgs` model enforces constraints before training starts [src/axolotl/integrations/cut_cross_entropy/args.py:28-81]():
1. **DType Check**: Requires `bf16` or `fp16` to be enabled (`check_dtype_is_half`) [src/axolotl/integrations/cut_cross_entropy/args.py:47-56]().
2. **Exclusivity**: Cannot be used simultaneously with `chunked_cross_entropy` (`check_chunked_cross_entropy_not_set`) [src/axolotl/integrations/cut_cross_entropy/args.py:58-66]().
3. **Chunk Size Validation**: `cut_cross_entropy_c_grad_chunk_size` must be `'auto'` or a positive multiple of 128, and requires `cut_cross_entropy_accum_c_fp32: true` (`check_c_grad_chunk_size`) [src/axolotl/integrations/cut_cross_entropy/args.py:68-81]().

Sources: [src/axolotl/integrations/cut_cross_entropy/args.py:28-81](), [src/axolotl/integrations/cut_cross_entropy/README.md:27-43]()

## Plugin Implementation & Execution Flow

The following diagram maps natural language plugin operations to exact Python methods and classes within the Axolotl codebase.

Title: "Plugin Execution and Chunk Size Resolution Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        PreLoadDesc["Pre-Model Load Phase Hook"]
        AutoChunkDesc["Automatic Chunk Size Recommendation"]
    end

    subgraph "CodeEntitySpace"
        PreLoadFunc["axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin.pre_model_load()"]
        CheckReq["axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin._check_requirements()"]
        ResolveChunk["axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin._resolve_c_grad_chunk_size()"]
        RecommendFunc["cut_cross_entropy.recommend_c_grad_chunk_size()"]
    end

    PreLoadDesc --> PreLoadFunc
    PreLoadFunc --> CheckReq
    PreLoadFunc --> ResolveChunk
    AutoChunkDesc --> ResolveChunk
    ResolveChunk --> RecommendFunc
```

Sources: [src/axolotl/integrations/cut_cross_entropy/__init__.py:44-164]()

## Supported Models

CCE supports a vast range of modern LLM architectures, including dense and Mixture-of-Experts (MoE) models [src/axolotl/integrations/cut_cross_entropy/README.md:46-136]():
- **Llama Family**: `llama`, `llama4`, `llama4_text`, `mllama` [src/axolotl/integrations/cut_cross_entropy/README.md:94-106]()
- **Qwen Family**: `qwen2`, `qwen2_5_vl`, `qwen2_moe`, `qwen2_vl`, `qwen3`, `qwen3_5`, `qwen3_5_text`, `qwen3_5_moe`, `qwen3_moe`, `qwen3_next`, `qwen3_vl`, `qwen3_vl_moe`, `qwen4_exp`, `qwen4_exp_text` [src/axolotl/integrations/cut_cross_entropy/README.md:116-130]()
- **Gemma Family**: `gemma`, `gemma2`, `gemma3`, `gemma3_text`, `gemma3n`, `gemma3n_text`, `gemma4`, `gemma4_text`, `gemma4_unified`, `gemma4_unified_text` [src/axolotl/integrations/cut_cross_entropy/README.md:63-72]()
- **Mistral Family**: `mistral`, `mistral3`, `mistral4`, `mixtral`, `ministral`, `ministral3` [src/axolotl/integrations/cut_cross_entropy/README.md:100-105]()
- **DeepSeek Family**: `deepseek_v2`, `deepseek_v3`, `deepseek_v4` [src/axolotl/integrations/cut_cross_entropy/README.md:57-59]()
- **Other Architectures**: `cohere`, `glm4`, `phi4_multimodal`, `olmo3`, `smollm3`, etc. [src/axolotl/integrations/cut_cross_entropy/README.md:51-135]()

Sources: [src/axolotl/integrations/cut_cross_entropy/README.md:46-136]()

---

# Page: Multipack Optimizations

# Multipack Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/4d-mask.png](docs/images/4d-mask.png)
- [examples/colab-notebooks/colab-axolotl-example.ipynb](examples/colab-notebooks/colab-axolotl-example.ipynb)
- [examples/minimax/m2-qlora.yaml](examples/minimax/m2-qlora.yaml)
- [scripts/cutcrossentropy_install.py](scripts/cutcrossentropy_install.py)
- [src/axolotl/common/architectures.py](src/axolotl/common/architectures.py)
- [src/axolotl/integrations/cut_cross_entropy/README.md](src/axolotl/integrations/cut_cross_entropy/README.md)
- [src/axolotl/integrations/cut_cross_entropy/__init__.py](src/axolotl/integrations/cut_cross_entropy/__init__.py)
- [src/axolotl/integrations/cut_cross_entropy/args.py](src/axolotl/integrations/cut_cross_entropy/args.py)
- [src/axolotl/monkeypatch/data/__init__.py](src/axolotl/monkeypatch/data/__init__.py)
- [src/axolotl/monkeypatch/data/batch_dataset_fetcher.py](src/axolotl/monkeypatch/data/batch_dataset_fetcher.py)
- [src/axolotl/monkeypatch/multipack.py](src/axolotl/monkeypatch/multipack.py)
- [src/axolotl/utils/samplers/multipack.py](src/axolotl/utils/samplers/multipack.py)
- [tests/e2e/integrations/test_cut_cross_entropy.py](tests/e2e/integrations/test_cut_cross_entropy.py)
- [tests/e2e/multigpu/test_cce_lora_lm_head.py](tests/e2e/multigpu/test_cce_lora_lm_head.py)
- [tests/e2e/patched/test_cli_integrations.py](tests/e2e/patched/test_cli_integrations.py)
- [tests/integrations/test_cut_cross_entropy_args.py](tests/integrations/test_cut_cross_entropy_args.py)
- [tests/test_packed_batch_sampler.py](tests/test_packed_batch_sampler.py)

</details>



## Purpose and Scope

This page documents the performance optimizations and compatibility patches that enable efficient sample packing in Axolotl. These optimizations ensure that packed sequences work correctly with various attention mechanisms (Flash Attention, xFormers) and distributed training frameworks (FSDP, DeepSpeed Zero3).

For information about the core sample packing concept and the `MultipackBatchSampler`, see [Sample Packing](4.4). For general memory optimizations, see [Performance Optimizations](5). For attention mechanism details, see [Attention Mechanisms](5.3).

Sources: [src/axolotl/monkeypatch/multipack.py:1-11](), [src/axolotl/utils/samplers/multipack.py:1-4](), [tests/test_packed_batch_sampler.py:1-15]()

---

## Flash Attention Compatibility Patching

When using sample packing with Flash Attention, Axolotl must override the `_get_unpad_data` function from transformers to correctly handle packed sequences with multiple samples in a single batch.

### The _get_unpad_data Override

The core patch replaces `transformers.modeling_flash_attention_utils._get_unpad_data` with a custom implementation (`axolotl.monkeypatch.utils.get_unpad_data`) that understands packed sequence boundaries. While modern in-tree Hugging Face models often handle packing natively via `position_ids`, remote-code modeling files still require this override to prevent attention leakage between packed segments.

Title: Flash Attention Patching Flow
```mermaid
graph TB
    subgraph "Before Patching"
        A["transformers.modeling_flash_attention_utils._get_unpad_data"] --> B["Standard Flash Attention Assumes 1 sequence per batch item"]
    end
    
    subgraph "After Patching"
        C["patch_for_multipack()"] --> D["axolotl.monkeypatch.utils.get_unpad_data"]
        D --> E["Flash Attention with Multipack Support Handles multiple sequences per batch item"]
    end
    
    A --> C
```
Sources: [src/axolotl/monkeypatch/multipack.py:75-84](), [src/axolotl/monkeypatch/multipack.py:98-99]()

### Patch Application Process

The `patch_for_multipack` function is called during model setup and applies patches based on the model type and whether remote code is used.

Title: Multipack Patch Logic
```mermaid
graph LR
    A["patch_for_multipack"] --> B["has_remote_code?"]
    B -->|"Yes"| C["patch_remote"]
    B -->|"No"| D["Check Model Type"]
    D --> E["mixtral + Zero3?"]
    E -->|"Yes"| F["patch_mixtral_moe_forward_zero3"]
```
Sources: [src/axolotl/monkeypatch/multipack.py:75-87]()

### Remote Code Patching

For models using `trust_remote_code=True`, the patching process must load the model's custom modeling code and patch it directly:

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Load model configuration | `AutoConfig.from_pretrained` [src/axolotl/monkeypatch/multipack.py:90-90]() |
| 2 | Initialize empty model to import modules | `AutoModelForCausalLM.from_pretrained` with `init_empty_weights` [src/axolotl/monkeypatch/multipack.py:92-93]() |
| 3 | Locate modeling module | Parse `configuration_*` → `modeling_*` module path [src/axolotl/monkeypatch/multipack.py:94-97]() |
| 4 | Patch `_get_unpad_data` if present | `modeling_arch._get_unpad_data = get_unpad_data` [src/axolotl/monkeypatch/multipack.py:98-99]() |

Sources: [src/axolotl/monkeypatch/multipack.py:89-99]()

---

## Supported Model Types

Axolotl maintains a whitelist (`SUPPORTED_MULTIPACK_MODEL_TYPES`) of model types validated for multipack optimizations. This list includes architectures like `llama4`, `gemma3`, `qwen3_5`, and various Mixture-of-Experts (MoE) variants.

### SUPPORTED_MULTIPACK_MODEL_TYPES

The following model architectures are explicitly supported:
`apertus`, `mllama_text_model`, `llama`, `llama4`, `mistral`, `mixtral`, `qwen2`, `qwen2_moe`, `qwen3`, `qwen3_moe`, `qwen3_next`, `qwen3_5`, `qwen3_5_moe`, `falcon`, `phi`, `phi3`, `gemma`, `gemma2`, `gemma3`, `gemma3_text`, `cohere`, `cohere2`, `gemmoe`, `starcoder2`, `deepseek_v2`, `deepseek_v3`, `glm`, `glm4`, `glm4_moe`, `glm_moe_dsa`, `smollm3`, `granite`, `granitemoe`, `granitemoeshared`, `granitemoehybrid`, `hunyuan_v1_dense`, `hunyuan_v1_moe`, `gpt_oss`, `arcee`, `seed_oss`, `lfm2`, `lfm2_moe`, `ernie4_5`, `ernie4_5_moe`, `olmo`, `olmo2`, `olmo3`, `ministral`, `ministral3`, `mistral4`, `afmoe`, `nemotron`, `nemotron_h`, `falcon_h1`, `minimax_m2`, `bailing_hybrid`, `k2_horizon`.

Sources: [src/axolotl/monkeypatch/multipack.py:12-72]()

---

## Packing Strategies

Axolotl provides two distinct packing strategies (`pack_parallel` and sequential allocation), each optimized for different use cases.

Title: Packing Strategy Architecture
```mermaid
graph TB
    subgraph "Parallel Packing Strategy"
        A["pack_parallel()"] --> B["Split dataset into groups"]
        B --> C["ProcessPoolExecutor"]
        C --> D["pack_group() FFD Algorithm"]
        D --> E["Merge results"]
    end
    
    subgraph "Sequential Packing Strategy"
        F["allocate_sequentially()"] --> G["Process in order"]
        G --> H["Fill bins sequentially"]
        H --> I["Preserve example order"]
    end
```
Sources: [src/axolotl/utils/samplers/multipack.py:125-187]()

### Parallel Packing

Parallel packing uses the First-Fit Decreasing (FFD) bin packing algorithm (`ffd_check`, `pack_group`) with multiprocessing. It leverages `numba.njit` to accelerate the bin-filling logic.

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `group_size` | Number of sequences per parallel task | 100,000 [tests/test_packed_batch_sampler.py:88-88]() |
| `num_processes` | Worker processes for packing | `min(num_items // group_size, cpu_count(), 16)` [src/axolotl/utils/samplers/multipack.py:150-151]() |
| `mp_start_method` | Multiprocessing context (`fork`/`spawn`) | `fork` [src/axolotl/utils/samplers/multipack.py:132-132]() |
| `safe_mode` | Conservative packing to prevent instability | `True` [src/axolotl/utils/samplers/multipack.py:131-131]() |

Sources: [src/axolotl/utils/samplers/multipack.py:24-113](), [src/axolotl/utils/samplers/multipack.py:125-187]()

### Sequential Packing

Sequential packing preserves the original dataset order, which is critical for curriculum learning or data with temporal dependencies. The sequential allocation fills bins in order without reordering.

**Algorithm:**
1. Iterate through sequences in original order.
2. Add sequence to current bin if it fits.
3. Create new bin when sequence doesn't fit.
4. Distribute bins to ranks in round-robin fashion.

Sources: [src/axolotl/utils/samplers/multipack.py:16-17](), [tests/test_packed_batch_sampler.py:90-90]()

---

## Distributed Training Coordination

When using multipack with distributed training (FSDP, DeepSpeed), Axolotl must coordinate across ranks to ensure balanced training and avoid hanging.

Title: Distributed Coordination
```mermaid
graph TB
    subgraph "Distributed Ranks"
        R0["Rank 0 batches"] --> S["reduce_and_broadcast"]
        R1["Rank 1 batches"] --> S
        RN["Rank N batches"] --> S
    end
    
    subgraph "Synchronization Logic"
        S --> MIN["Synchronize global metrics"]
        MIN --> OUT["Synchronized batch allocation"]
    end
```
Sources: [src/axolotl/utils/samplers/multipack.py:18-18]()

### Efficiency Gathering

The efficiency gathering mechanism synchronizes packing efficiency estimates across all ranks. This is used to adjust the training progress and reporting.

**Process:**
1. Each rank calculates local efficiency: `tokens_used / total_token_slots`.
2. All ranks broadcast their efficiency via `reduce_and_broadcast`.
3. Calculate conservative estimate based on global metrics.

Sources: [src/axolotl/utils/samplers/multipack.py:18-18](), [tests/test_packed_batch_sampler.py:167-171]()

### Batch Length Synchronization

Batch length synchronization ensures all ranks process the same number of batches to prevent distributed deadlocks during training steps.

Sources: [src/axolotl/utils/samplers/multipack.py:18-18]()

---

## Integration with Cut Cross Entropy

Multipack optimizations work seamlessly with the Cut Cross Entropy (CCE) plugin (`CutCrossEntropyPlugin`) to reduce VRAM during the cross-entropy operation by optimizing memory during loss calculation.

**Requirements:**
- PyTorch >= 2.4.0 [src/axolotl/integrations/cut_cross_entropy/__init__.py:56-61]()
- Axolotl's fork of `cut-cross-entropy` [src/axolotl/integrations/cut_cross_entropy/__init__.py:76-86]()

**Usage:**
```yaml
plugins:
  - axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin
sample_packing: true
```
Sources: [src/axolotl/integrations/cut_cross_entropy/README.md:27-30](), [src/axolotl/integrations/cut_cross_entropy/__init__.py:44-51]()

---

## Configuration Reference

| Configuration Key | Type | Default | Description |
|------------------|------|---------|-------------|
| `sample_packing` | bool | `False` | Enable sample packing [tests/test_packed_batch_sampler.py:29-31]() |
| `sample_packing_bin_size` | int | `sequence_len` | Max sequences per bin [tests/test_packed_batch_sampler.py:88-88]() |
| `sample_packing_group_size` | int | 100,000 | Sequences per parallel group [tests/test_packed_batch_sampler.py:87-87]() |
| `sample_packing_sequential` | bool | `False` | Use sequential packing [tests/test_packed_batch_sampler.py:89-89]() |
| `pad_to_sequence_len` | bool | `True` | Set to prevent memory leaks with packing [examples/colab-notebooks/colab-axolotl-example.ipynb:164-164]() |

Sources: [src/axolotl/utils/samplers/multipack.py:125-187](), [tests/test_packed_batch_sampler.py:83-92]()

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit](.bandit)
- [.mypy.ini](.mypy.ini)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/agents/new_model_support.md](docs/agents/new_model_support.md)
- [docs/attention.qmd](docs/attention.qmd)
- [src/axolotl/core/trainers/prm/LICENSE](src/axolotl/core/trainers/prm/LICENSE)
- [src/axolotl/core/trainers/prm/NOTICE](src/axolotl/core/trainers/prm/NOTICE)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/dequant_grouped.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/dequant_grouped.py)
- [src/axolotl/model_support/__init__.py](src/axolotl/model_support/__init__.py)
- [src/axolotl/model_support/base.py](src/axolotl/model_support/base.py)
- [src/axolotl/model_support/profile.py](src/axolotl/model_support/profile.py)
- [src/axolotl/model_support/templates.py](src/axolotl/model_support/templates.py)
- [src/axolotl/monkeypatch/attention/flash_attn_4.py](src/axolotl/monkeypatch/attention/flash_attn_4.py)
- [src/axolotl/monkeypatch/attention/flash_attn_d512.py](src/axolotl/monkeypatch/attention/flash_attn_d512.py)
- [src/axolotl/monkeypatch/attention/flex_attn.py](src/axolotl/monkeypatch/attention/flex_attn.py)
- [src/axolotl/monkeypatch/attention/large_head.py](src/axolotl/monkeypatch/attention/large_head.py)
- [src/axolotl/monkeypatch/gemma4_hybrid_mask.py](src/axolotl/monkeypatch/gemma4_hybrid_mask.py)
- [src/axolotl/monkeypatch/llama_attn_hijack_flash.py](src/axolotl/monkeypatch/llama_attn_hijack_flash.py)
- [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py](src/axolotl/monkeypatch/llama_attn_hijack_xformers.py)
- [src/axolotl/monkeypatch/mistral_attn_hijack_flash.py](src/axolotl/monkeypatch/mistral_attn_hijack_flash.py)
- [src/axolotl/monkeypatch/tiled_mlp/__init__.py](src/axolotl/monkeypatch/tiled_mlp/__init__.py)
- [src/axolotl/monkeypatch/tiled_mlp/base.py](src/axolotl/monkeypatch/tiled_mlp/base.py)
- [src/axolotl/monkeypatch/tiled_mlp/patch.py](src/axolotl/monkeypatch/tiled_mlp/patch.py)
- [tests/e2e/multigpu/test_tiled_mlp_fsdp2.py](tests/e2e/multigpu/test_tiled_mlp_fsdp2.py)
- [tests/integrations/kernels/scattermoe_lora/test_shared_dequant_helper.py](tests/integrations/kernels/scattermoe_lora/test_shared_dequant_helper.py)
- [tests/integrations/monkeypatch/__init__.py](tests/integrations/monkeypatch/__init__.py)
- [tests/monkeypatch/test_gemma4_hybrid_mask.py](tests/monkeypatch/test_gemma4_hybrid_mask.py)
- [tests/monkeypatch/test_large_head_compile_hoist.py](tests/monkeypatch/test_large_head_compile_hoist.py)
- [tests/test_attn_implementation.py](tests/test_attn_implementation.py)

</details>



## Purpose and Scope
This page documents the attention mechanism implementations, routing logic, capability derivation, and monkey-patching strategies supported in Axolotl. It covers standard and advanced attention backends (Flash Attention 2/3/4, Flex Attention, xFormers, SDPA, SageAttention, FP8), dynamic hybrid masks for architectures like Gemma 4, sequence-parallel Tiled MLP integrations, and varlen sequence packing mechanisms.

Sources: [docs/attention.qmd:1-14](), [docs/attention.qmd:39-52]()

## Overview & Backend Capabilities
Axolotl routes attention via the `attn_implementation` configuration field, which is passed through to Hugging Face `transformers` verbatim (`model.config._attn_implementation`) [docs/attention.qmd:6-14](). Based on the chosen backend, Axolotl dynamically computes boolean capability flags (`cfg.attn_supports_packing`, `cfg.attn_uses_flash_lib`, `cfg.attn_needs_dtype_cast`) that govern data preparation, attention mask handling, and kernel patches [docs/attention.qmd:39-52]().

| `attn_implementation` | Description | Requirements / Notes |
|---|---|---|
| `eager` | Plain PyTorch attention | No packing support [docs/attention.qmd:20]() |
| `sdpa` | PyTorch `scaled_dot_product_attention` | Native PyTorch, no packing support [docs/attention.qmd:21]() |
| `flash_attention_2` | Dao-AILab Flash Attention 2 | Ampere, Ada, or Hopper GPUs [docs/attention.qmd:22](), [docs/attention.qmd:73-80]() |
| `flash_attention_3` | Dao-AILab Flash Attention 3 | Hopper GPUs, CUDA 12.8 [docs/attention.qmd:23](), [docs/attention.qmd:88-96]() |
| `flash_attention_4` | Dao-AILab Flash Attention 4 | Hopper/Blackwell, `quack-kernels>=0.6.0`, head dim ≤ 128 [docs/attention.qmd:24](), [docs/attention.qmd:98-158]() |
| `flex_attention` | Torch Flex Attention | Torch ≥ 2.6 [docs/attention.qmd:26](), [docs/attention.qmd:165-173]() |
| `xformers` | xFormers memory-efficient attention | Turing or below (e.g., T4) [docs/attention.qmd:28](), [docs/attention.qmd:195-205]() |
| `sage` | SageAttention (QK int8 / PV fp16) | Ampere+, `sageattention==2.2.0` [docs/attention.qmd:29](), [docs/attention.qmd:174-193]() |
| `fp8` | torchao low-precision attention | SM90+, PyTorch ≥ 2.11, torchao ≥ 0.17 [docs/attention.qmd:31](), [docs/attention.qmd:207-212]() |

Sources: [docs/attention.qmd:18-35](), [docs/attention.qmd:39-52]()

## Monkey Patching Strategy & Code Entity Mapping
Axolotl applies targeted monkey patches during model loading to swap attention implementations, wrap MLP blocks, and inject optimized loss functions.

Diagram: Natural Language to Code Entity Space - Attention Hijacks
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        N_FA["Flash Attention Hijack"]
        N_XF["xFormers Attention Hijack"]
        N_GM["Gemma 4 Hybrid Mask"]
        N_TM["Tiled MLP Sharding"]
    end

    subgraph "Code Entity Space"
        C_FA["src/axolotl/monkeypatch/llama_attn_hijack_flash.py"]
        C_XF["src/axolotl/monkeypatch/llama_attn_hijack_xformers.py"]
        C_GM["src/axolotl/monkeypatch/gemma4_hybrid_mask.py"]
        C_TM["src/axolotl/monkeypatch/tiled_mlp/patch.py"]
        C_FL["src/axolotl/monkeypatch/attention/flex_attn.py"]
    end

    N_FA -->|"patch_fa_llama_cross_entropy"| C_FA
    N_XF -->|"hijack_llama_attention"| C_XF
    N_GM -->|"_register_global_packed_sdpa"| C_GM
    N_TM -->|"patch_tiled_mlp"| C_TM
    N_FL -->|"patch_flex_wrapper"| C_FL
```
Sources: [src/axolotl/monkeypatch/llama_attn_hijack_flash.py:47-72](), [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-24](), [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:103-111](), [src/axolotl/monkeypatch/tiled_mlp/patch.py:118-137](), [src/axolotl/monkeypatch/attention/flex_attn.py:15-16]()

Diagram: Model Loader to Patch Manager Data Flow
```mermaid
flowchart TD
    subgraph "Model Loading Pipeline"
        ML["ModelLoader"] --> PM["PatchManager"]
    end

    subgraph "Attention Patches"
        PM -->|FA2/FA3| LFA["patch_fa_llama_cross_entropy"]
        PM -->|xFormers| XFA["xformers_forward"]
        PM -->|Flex| FA["patch_flex_wrapper"]
        PM -->|Gemma 4| GHM["_register_global_packed_sdpa"]
    end

    LFA --> LCX["transformers.loss.loss_utils.fixed_cross_entropy"]
    XFA --> LA["transformers.models.llama.modeling_llama.LlamaAttention.forward"]
    GHM --> AF["ALL_ATTENTION_FUNCTIONS"]
    FA --> WFA["transformers.integrations.flex_attention.WrappedFlexAttention"]
```
Sources: [src/axolotl/monkeypatch/llama_attn_hijack_flash.py:47-72](), [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-24](), [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:103-111](), [src/axolotl/monkeypatch/attention/flex_attn.py:15-82]()

## Flash Attention & Specialized Optimizations
Axolotl enhances Flash Attention (FA2, FA3, FA4) deployments with fused loss functions and fused MLP kernels.
- **Fused Cross Entropy**: `patch_fa_llama_cross_entropy` replaces `transformers.loss.loss_utils.fixed_cross_entropy` with `flash_attn.ops.triton.cross_entropy` to reduce memory overhead during backward passes [src/axolotl/monkeypatch/llama_attn_hijack_flash.py:47-72](). For Mistral, `patch_mistral_cross_entropy` applies `flash_attn.losses.cross_entropy.CrossEntropyLoss` with `inplace_backward=True` [src/axolotl/monkeypatch/mistral_attn_hijack_flash.py:12-18]().
- **Fused SwiGLU**: `replace_llama_mlp_with_swiglu` swaps standard `LlamaMLP` modules with xFormers' `FusedMLP` if `xformers::swiglu_packedw` operators are available in the environment [src/axolotl/monkeypatch/llama_attn_hijack_flash.py:33-45]().

Sources: [src/axolotl/monkeypatch/llama_attn_hijack_flash.py:33-72](), [src/axolotl/monkeypatch/mistral_attn_hijack_flash.py:12-18]()

## Alternative Attention Backends
- **Flex Attention**: `patch_flex_wrapper` in `src/axolotl/monkeypatch/attention/flex_attn.py` implements a singleton `WrappedFlexAttention` class that compiles `torch.nn.attention.flex_attention` once upon initial invocation, handling version-specific compilation flags (e.g., `max-autotune-no-cudagraphs` for PyTorch 2.6.0) [src/axolotl/monkeypatch/attention/flex_attn.py:15-82]().
- **xFormers**: `hijack_llama_attention` replaces `LlamaAttention.forward` with `xformers_forward`, leveraging `xformers.ops.memory_efficient_attention` with either `LowerTriangularMask` or no bias depending on attention mask structures [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-131]().
- **SageAttention & FP8**: Registered via Axolotl's backend registration hooks in `tests/test_attn_implementation.py` and Hugging Face integration registries to support quantized QK int8 / PV fp16 and torchao low-precision operations [tests/test_attn_implementation.py:164-197](), [docs/attention.qmd:29-31]().

Sources: [src/axolotl/monkeypatch/attention/flex_attn.py:15-82](), [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-131](), [tests/test_attn_implementation.py:164-197]()

## Hybrid Attention & Complex Models (Gemma 4)
Gemma 4 incorporates mixed global (full-attention) and sliding-window layers, where global layers feature `head_dim=512`, exceeding standard Flash Attention 2 size constraints [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:8-10](). Axolotl resolves this via a hybrid attention mask strategy:
- **`GLOBAL_PACKED_SDPA`**: Registered in `ALL_ATTENTION_FUNCTIONS` to route global layers through an efficient SDPA path with custom block-diagonal causal masks [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:73](), [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:103-138]().
- **Block-Diagonal Mask Construction**: `_packing_block_causal_mask` constructs an additive `[B, 1, S, S]` mask from packed `position_ids` (which reset at document boundaries) to ensure global layers respect document borders without crossing boundaries [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:86-100](), [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:111-138]().
- **Triton `flash_d512` Router**: When enabled, large-head attention routes packed rows through a specialized Triton kernel (`flash_d512`) optimized for `d=512` register/SMEM tile constraints [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:78-84](), [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:121-126]().

Sources: [src/axolotl/monkeypatch/gemma4_hybrid_mask.py:8-138]()

## Tiled MLP & Sequence Parallelism Integration
For long-context training or memory-constrained GPU environments, `patch_tiled_mlp` shards MLP and MoE block inputs along the sequence dimension [src/axolotl/monkeypatch/tiled_mlp/patch.py:118-137]().
- **Shard Calculation**: Dynamically computes `num_shards` targeting ~32K tokens per shard (adjustable via `cfg_num_shards`) and coordinates across distributed ranks via `dist.all_reduce` [src/axolotl/monkeypatch/tiled_mlp/patch.py:53-74]().
- **Implementation Dispatch**: Selects between `DeepSpeedTiledMLP`, `DeepSpeedTiledMLPMoE`, and base `TiledMLP` based on distributed execution and model architecture [src/axolotl/monkeypatch/tiled_mlp/patch.py:89-99]().

Sources: [src/axolotl/monkeypatch/tiled_mlp/patch.py:53-137]()

---

# Page: Gradient Checkpointing & Activation Offloading

# Gradient Checkpointing & Activation Offloading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.runpod/Dockerfile](.runpod/Dockerfile)
- [docs/gradient_checkpointing.qmd](docs/gradient_checkpointing.qmd)
- [src/axolotl/cli/merge_sharded_fsdp_weights.py](src/axolotl/cli/merge_sharded_fsdp_weights.py)
- [src/axolotl/core/trainers/mixins/activation_checkpointing.py](src/axolotl/core/trainers/mixins/activation_checkpointing.py)
- [src/axolotl/core/training_args_base.py](src/axolotl/core/training_args_base.py)
- [src/axolotl/kernels/utils.py](src/axolotl/kernels/utils.py)
- [src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py](src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py)
- [src/axolotl/monkeypatch/gradient_checkpointing/offload_disk.py](src/axolotl/monkeypatch/gradient_checkpointing/offload_disk.py)
- [src/axolotl/monkeypatch/selective_checkpointing.py](src/axolotl/monkeypatch/selective_checkpointing.py)
- [src/axolotl/monkeypatch/selective_checkpointing_offload.py](src/axolotl/monkeypatch/selective_checkpointing_offload.py)
- [src/axolotl/utils/schemas/training.py](src/axolotl/utils/schemas/training.py)
- [tests/e2e/test_activation_offloading.py](tests/e2e/test_activation_offloading.py)
- [tests/monkeypatch/test_offload_amp_device_type.py](tests/monkeypatch/test_offload_amp_device_type.py)
- [tests/monkeypatch/test_selective_checkpointing.py](tests/monkeypatch/test_selective_checkpointing.py)
- [tests/monkeypatch/test_selective_checkpointing_offload.py](tests/monkeypatch/test_selective_checkpointing_offload.py)
- [tests/utils/schemas/validation/test_activation_offloading.py](tests/utils/schemas/validation/test_activation_offloading.py)
- [tests/utils/schemas/validation/test_lora_kernels_auto_enable.py](tests/utils/schemas/validation/test_lora_kernels_auto_enable.py)
- [tests/utils/schemas/validation/test_selective_checkpointing_validation.py](tests/utils/schemas/validation/test_selective_checkpointing_validation.py)

</details>



## Purpose and Scope

This document details Axolotl's implementation of gradient checkpointing, activation offloading variants (CPU, disk, and hidden states), Selective Activation Checkpointing (SAC), and related trainer mixins. These optimization features reduce the VRAM footprint during large language model training, enabling training at larger sequence lengths or batch sizes.

Sources: [docs/gradient_checkpointing.qmd:1-6](), [src/axolotl/core/trainers/mixins/activation_checkpointing.py:1-20]()

## Activation Offloading Modes

Axolotl supports several activation offloading configurations that interoperate with standard Hugging Face gradient checkpointing and TRL offloaders.

| Mode | What moves | Best for |
|------|-----------|----------|
| `true` | All activations → CPU, stream-overlapped | General use; LoRA/QLoRA (offloads instead of recomputing) [docs/gradient_checkpointing.qmd:43-45]() |
| `legacy` | All activations → CPU, synchronous | Lowest resident GPU memory; when the streamed path's in-flight buffering inflates peak [docs/gradient_checkpointing.qmd:43-46]() |
| `disk` | Activations → disk | Severely CPU-RAM-constrained hosts [docs/gradient_checkpointing.qmd:43-47]() |
| `hidden_states` | Per-layer checkpoint input only → CPU, stream-overlapped | Long-context training where full activation offload is CPU-memory or bandwidth-bound [docs/gradient_checkpointing.qmd:43-48]() |

Sources: [docs/gradient_checkpointing.qmd:21-49]()

## TRL Offloader Integration & Stream Synchronization

Axolotl patches TRL's `OffloadActivations` to ensure data transfers synchronize correctly against the live compute stream rather than the default CUDA stream. This prevents data corruption, NaNs, or illegal memory accesses when training under FSDP2 or with custom autograd functions (such as scattermoe NVFP4 MoE).

Key patching functions in `src/axolotl/core/trainers/mixins/activation_checkpointing.py`:
- `_patch_trl_offload_current_stream`: Overrides `OffloadActivations.s0` to query `torch.cuda.current_stream()` or accelerator-specific streams dynamically [src/axolotl/core/trainers/mixins/activation_checkpointing.py:27-60]().
- `_install_live_fsdp_parameter_storage_hooks`: Manages active parameter storage pointers when using `DTensor` under FSDP2 to avoid stale pointer reuse [src/axolotl/core/trainers/mixins/activation_checkpointing.py:87-142]().
- `_patch_trl_offload_compute_stream_clone`: Clones offset/non-contiguous saved tensors on the compute stream prior to TRL's pack hook [src/axolotl/core/trainers/mixins/activation_checkpointing.py:144-156]().

### Diagram: Activation Offloading & Stream Sync Architecture

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL_Config["Enable Activation Offloading"]
        NL_Sync["Stream Synchronization"]
    end

    subgraph "Code Entity Space"
        Mixin["ActivationOffloadingMixin"]
        PatchStream["_patch_trl_offload_current_stream"]
        HookFSDP["_install_live_fsdp_parameter_storage_hooks"]
        PatchClone["_patch_trl_offload_compute_stream_clone"]
        OffloadClass["OffloadActivations"]
    end

    NL_Config --> Mixin
    NL_Sync --> PatchStream
    Mixin --> OffloadClass
    PatchStream --> OffloadClass
    HookFSDP --> OffloadClass
    PatchClone --> OffloadClass
```
Sources: [src/axolotl/core/trainers/mixins/activation_checkpointing.py:27-156](), [tests/e2e/test_activation_offloading.py:86-149]()

## CPU & Disk Offloaded Checkpointers

For explicit custom checkpointing flows, Axolotl implements offloaded checkpointers like `CPU_Offloaded_Gradient_Checkpointer` and `DiskOffloadManager`.

- `CPU_Offloaded_Gradient_Checkpointer`: A `torch.autograd.Function` implementation that moves hidden states to CPU during the forward pass (`non_blocking=True`) and restores them during backward [src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py:24-61](). Uses AMP custom forward/backward decorators configured via `src/axolotl/kernels/utils.py` [src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py:21-22]().
- `DiskOffloadManager`: Manages offloading tensors to temporary disk storage with background prefetching threads (`_prefetch_worker` and `_save_worker`) to hide disk I/O latency [src/axolotl/monkeypatch/gradient_checkpointing/offload_disk.py:43-103]().

Sources: [src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py:1-61](), [src/axolotl/monkeypatch/gradient_checkpointing/offload_disk.py:43-156](), [src/axolotl/kernels/utils.py:1-12]()

## Selective Activation Checkpointing (SAC)

Plain gradient checkpointing recomputes every operation within a decoder layer during backward passes. Selective Activation Checkpointing (SAC) saves specific expensive operations (such as scaled dot-product attention) while recomputing cheap ops, recovering performance overhead.

### Configuration & Schema
Configured via `SelectiveCheckpointConfig` in `src/axolotl/utils/schemas/training.py`:
- `save`: List of operator names or groups (default `["attention"]`) to save instead of recompute [src/axolotl/utils/schemas/training.py:21-34]().
- `save_sliding_window`: Boolean flag for hybrid full/sliding-window attention models [src/axolotl/utils/schemas/training.py:35-44]().
- `offload`: Boolean flag to offload saved tensors to pinned CPU memory with side-stream copies [src/axolotl/utils/schemas/training.py:57-65]().
- `save_modules`: Specific module names or globs whose base matmul outputs are saved [src/axolotl/utils/schemas/training.py:66-79]().
- `save_matmul_min_k`: Minimum contraction dimension $K$ threshold for saving matmuls [src/axolotl/utils/schemas/training.py:80-93]().

### Implementation Mechanics
SAC runs eagerly using PyTorch's dispatcher-level policy API (`create_selective_checkpoint_contexts`) without requiring `torch.compile` [src/axolotl/monkeypatch/selective_checkpointing.py:1-7](). 
- `build_sac_policy`: Constructs the checkpoint policy function matching ATEN attention operations and custom rules [tests/monkeypatch/test_selective_checkpointing.py:76-125]().
- `_SaveRegistry`: Tracks forced saves, namespaces, CPU copies, and module scopes (`_ModuleScope`) [src/axolotl/monkeypatch/selective_checkpointing.py:117-179]().

### Diagram: Selective Activation Checkpointing Data Flow

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ConfigSAC["User Config: selective_checkpointing"]
        PolicyChoice["Save Attention / Matmuls vs Recompute"]
    end

    subgraph "Code Entity Space"
        Schema["SelectiveCheckpointConfig"]
        ApplySAC["apply_selective_checkpointing"]
        BuildPolicy["build_sac_policy"]
        ContextFn["create_selective_checkpoint_contexts"]
    end

    ConfigSAC --> Schema
    ConfigSAC --> ApplySAC
    ApplySAC --> BuildPolicy
    BuildPolicy --> ContextFn
    PolicyChoice --> ContextFn
```
Sources: [src/axolotl/utils/schemas/training.py:21-106](), [src/axolotl/monkeypatch/selective_checkpointing.py:1-180](), [docs/gradient_checkpointing.qmd:54-140]()

---

# Page: Liger Kernels

# Liger Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/multimodal.qmd](docs/multimodal.qmd)
- [docs/optimizations.qmd](docs/optimizations.qmd)
- [docs/scripts/examples-allowlist.yml](docs/scripts/examples-allowlist.yml)
- [examples/voxtral/voxtral-mini-audio-qlora.yml](examples/voxtral/voxtral-mini-audio-qlora.yml)
- [src/axolotl/integrations/liger/README.md](src/axolotl/integrations/liger/README.md)
- [src/axolotl/integrations/liger/__init__.py](src/axolotl/integrations/liger/__init__.py)
- [src/axolotl/integrations/liger/args.py](src/axolotl/integrations/liger/args.py)
- [src/axolotl/integrations/liger/plugin.py](src/axolotl/integrations/liger/plugin.py)
- [src/axolotl/loaders/processor.py](src/axolotl/loaders/processor.py)
- [src/axolotl/loaders/tokenizer.py](src/axolotl/loaders/tokenizer.py)
- [src/axolotl/model_support/registry.py](src/axolotl/model_support/registry.py)
- [src/axolotl/processing_strategies.py](src/axolotl/processing_strategies.py)
- [src/axolotl/telemetry/whitelist.yaml](src/axolotl/telemetry/whitelist.yaml)
- [src/axolotl/utils/mistral/mistral3_processor.py](src/axolotl/utils/mistral/mistral3_processor.py)
- [src/axolotl/utils/schemas/model.py](src/axolotl/utils/schemas/model.py)
- [tests/test_model_support.py](tests/test_model_support.py)
- [tests/test_model_support_callsites.py](tests/test_model_support_callsites.py)
- [tests/test_processing_strategies.py](tests/test_processing_strategies.py)
- [tests/test_revision_parameter.py](tests/test_revision_parameter.py)
- [tests/utils/test_mistral3_processor.py](tests/utils/test_mistral3_processor.py)

</details>



## Purpose and Scope

This page documents the Liger Kernel integration in Axolotl (`src/axolotl/integrations/liger/`) [src/axolotl/integrations/liger/__init__.py:16-20](). Liger Kernel is a collection of Triton-native operators designed for high-performance and lightweight LLM training [src/axolotl/integrations/liger/__init__.py:18-20](). This integration provides memory reductions and throughput gains by fusing operations like cross-entropy loss, rotary position embeddings (RoPE), activation functions (SwiGLU/GLU), and normalization layers.

For related optimization pages, see:
- Cut Cross Entropy: [5.1]()
- Multipack Optimizations: [5.2]()
- Attention Mechanisms: [5.3]()
- Gradient Checkpointing & Activation Offloading: [5.4]()

Sources:
- [src/axolotl/integrations/liger/__init__.py:16-20]()

---

## Overview & Plugin Architecture

The Liger integration is implemented through `LigerPlugin`, which inherits from `BasePlugin` [src/axolotl/integrations/liger/plugin.py:34-40](). It intercepts the configuration lifecycle during pre-model loading (`pre_model_load`) to monkey-patch HuggingFace Transformers models with Triton-accelerated operator equivalents [src/axolotl/integrations/liger/plugin.py:114-155]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserYAML["User YAML Configuration"]
        PluginManager["Axolotl Plugin Manager"]
    end

    subgraph "Code Entity Space"
        LigerPlugin["LigerPlugin <br/> src/axolotl/integrations/liger/plugin.py"]
        LigerArgs["LigerArgs <br/> src/axolotl/integrations/liger/args.py"]
        PreModelLoad["LigerPlugin.pre_model_load() <br/> src/axolotl/integrations/liger/plugin.py:114"]
        CheckCapability["check_capability() <br/> src/axolotl/model_support/__init__.py"]
    end

    UserYAML --> PluginManager
    PluginManager -->|"registers"| LigerPlugin
    LigerPlugin -->|"validates with"| LigerArgs
    LigerPlugin -->|"triggers"| PreModelLoad
    PreModelLoad -->|"verifies model support"| CheckCapability
```

**Figure 1: Natural Language to Code Entity mapping for plugin registration and configuration initialization.**

Sources:
- [src/axolotl/integrations/liger/plugin.py:34-42]()
- [src/axolotl/integrations/liger/args.py:30-33]()

---

## Configuration Options & Schema (`LigerArgs`)

All user-facing Liger flags are declared inside the `LigerArgs` Pydantic model located at `src/axolotl/integrations/liger/args.py` [src/axolotl/integrations/liger/args.py:30-82]().

| Configuration Key | Type | Description |
|-------------------|------|-------------|
| `liger_rope` | `bool \| None` | Enables Liger's fused RoPE kernel [src/axolotl/integrations/liger/args.py:35-44](). |
| `liger_rms_norm` | `bool \| None` | Enables fused RMS Normalization [src/axolotl/integrations/liger/args.py:45]() |
| `liger_rms_norm_gated` | `bool \| None` | Enables fused RMSNorm+SiLU gate Triton kernel for models with gated RMSNorm [src/axolotl/integrations/liger/args.py:46-54](). |
| `liger_layer_norm` | `bool \| None` | Enables fused Layer Normalization [src/axolotl/integrations/liger/args.py:55](). |
| `liger_glu_activation` | `bool \| None` | Enables fused GLU/SwiGLU MLP kernels [src/axolotl/integrations/liger/args.py:56-57](). |
| `liger_cross_entropy` | `bool \| None` | Enables optimized Cross Entropy loss [src/axolotl/integrations/liger/args.py:58](). |
| `liger_fused_linear_cross_entropy` | `bool \| None` | Fused linear layer + cross entropy loss (FLCE) [src/axolotl/integrations/liger/args.py:59](). |
| `liger_use_token_scaling` | `bool \| None` | Multiplies each token's loss by its predicted probability in FLCE [src/axolotl/integrations/liger/args.py:60-68](). |
| `liger_kernel_impl` | `Literal["cutile", "cutedsl"] \| None` | Selects alternative backend via `LIGER_KERNEL_IMPL` environment variable [src/axolotl/integrations/liger/args.py:69-82](). |

Sources:
- [src/axolotl/integrations/liger/args.py:30-82]()

---

## Backend Selection & Kernel Implementation

Liger supports alternative backends via `liger_kernel_impl` (`cutile` or `cutedsl`) [src/axolotl/integrations/liger/args.py:27](). The `LigerPlugin` manages environment variable propagation (`LIGER_KERNEL_IMPL`) prior to importing `liger_kernel.ops` [src/axolotl/integrations/liger/plugin.py:15-80]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserBackend["User Selects Backend (cutile/cutedsl)"]
    end

    subgraph "Code Entity Space"
        LigerPluginReg["LigerPlugin.register() <br/> src/axolotl/integrations/liger/plugin.py:42"]
        SetKernelImpl["LigerPlugin._set_kernel_impl() <br/> src/axolotl/integrations/liger/plugin.py:55"]
        EnvVar["os.environ['LIGER_KERNEL_IMPL'] <br/> src/axolotl/integrations/liger/plugin.py:77"]
        LoadedCheck["LigerPlugin._loaded_kernel_impl() <br/> src/axolotl/integrations/liger/plugin.py:85"]
        ImplRegistry["IMPL_REGISTRY <br/> liger_kernel.ops.backends.registry"]
    end

    UserBackend --> LigerPluginReg
    LigerPluginReg -->|"writes impl"| SetKernelImpl
    SetKernelImpl --> EnvVar
    SetKernelImpl --> LoadedCheck
    LoadedCheck --> ImplRegistry
```

**Figure 2: Mapping of user configuration backend selection to `LigerPlugin` environment handlers and `IMPL_REGISTRY`.**

Sources:
- [src/axolotl/integrations/liger/plugin.py:42-93]()
- [src/axolotl/integrations/liger/args.py:27]()

---

## Constraints, Validators, and Conflicts

`LigerArgs` implements several model-validators (`@model_validator`) to catch incompatible configuration combinations early [src/axolotl/integrations/liger/args.py:84-140]().

1. **Deprecated Swiglu Check**: Replaces deprecated `liger_swiglu` with `liger_glu_activation` and emits a warning [src/axolotl/integrations/liger/args.py:84-98]().
2. **Tiled MLP Conflict**: Prevents simultaneous usage of `liger_glu_activation: true` and `tiled_mlp: true` unless `tiled_mlp_use_original_mlp: true` is set [src/axolotl/integrations/liger/args.py:100-112]().
3. **Tensor Parallelism Checks**: Raises a `ValueError` if `liger_rms_norm` or `liger_fused_linear_cross_entropy` are paired with `tensor_parallel_size > 1` [src/axolotl/integrations/liger/args.py:114-140]().
4. **Token Scaling Dependency**: Enforces that `liger_use_token_scaling: true` requires `liger_fused_linear_cross_entropy: true` [src/axolotl/integrations/liger/args.py:123-134]().

Sources:
- [src/axolotl/integrations/liger/args.py:84-140]()

---

# Page: Quantization & QAT

# Quantization & QAT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/1_58bit_finetuning.qmd](docs/1_58bit_finetuning.qmd)
- [docs/expert_quantization.qmd](docs/expert_quantization.qmd)
- [docs/qat.qmd](docs/qat.qmd)
- [examples/neutrino/8b-ternary-qat-cpt-fsdp2.yml](examples/neutrino/8b-ternary-qat-cpt-fsdp2.yml)
- [examples/neutrino/8b-ternary-qat-sft-fsdp2.yml](examples/neutrino/8b-ternary-qat-sft-fsdp2.yml)
- [src/axolotl/cli/quantize.py](src/axolotl/cli/quantize.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/nvfp4_fsdp.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/nvfp4_fsdp.py)
- [src/axolotl/loaders/nf4.py](src/axolotl/loaders/nf4.py)
- [src/axolotl/loaders/utils.py](src/axolotl/loaders/utils.py)
- [src/axolotl/monkeypatch/accelerate/fsdp2_nf4.py](src/axolotl/monkeypatch/accelerate/fsdp2_nf4.py)
- [src/axolotl/monkeypatch/accelerate/fsdp2_quantized.py](src/axolotl/monkeypatch/accelerate/fsdp2_quantized.py)
- [src/axolotl/monkeypatch/moe_quant.py](src/axolotl/monkeypatch/moe_quant.py)
- [src/axolotl/monkeypatch/peft/utils.py](src/axolotl/monkeypatch/peft/utils.py)
- [src/axolotl/utils/callbacks/qat.py](src/axolotl/utils/callbacks/qat.py)
- [src/axolotl/utils/nf4.py](src/axolotl/utils/nf4.py)
- [src/axolotl/utils/quantization.py](src/axolotl/utils/quantization.py)
- [src/axolotl/utils/quantization_ternary.py](src/axolotl/utils/quantization_ternary.py)
- [src/axolotl/utils/schemas/quantization.py](src/axolotl/utils/schemas/quantization.py)
- [tests/core/conftest.py](tests/core/conftest.py)
- [tests/core/test_builders_rl.py](tests/core/test_builders_rl.py)
- [tests/e2e/test_qat.py](tests/e2e/test_qat.py)
- [tests/e2e/test_quantization.py](tests/e2e/test_quantization.py)
- [tests/integrations/kernels/scattermoe_lora/test_nvfp4_fsdp_sharding.py](tests/integrations/kernels/scattermoe_lora/test_nvfp4_fsdp_sharding.py)
- [tests/monkeypatch/_torchao_lora_fsdp2.py](tests/monkeypatch/_torchao_lora_fsdp2.py)
- [tests/monkeypatch/test_fsdp2_quantized.py](tests/monkeypatch/test_fsdp2_quantized.py)
- [tests/monkeypatch/test_moe_quant_cache_hooks.py](tests/monkeypatch/test_moe_quant_cache_hooks.py)
- [tests/monkeypatch/test_nf4_loading.py](tests/monkeypatch/test_nf4_loading.py)
- [tests/monkeypatch/test_peft_checkpoint_wrapper_state_dict.py](tests/monkeypatch/test_peft_checkpoint_wrapper_state_dict.py)
- [tests/monkeypatch/test_peft_prep_patch.py](tests/monkeypatch/test_peft_prep_patch.py)
- [tests/monkeypatch/test_qwen4_exp_modeling_patch.py](tests/monkeypatch/test_qwen4_exp_modeling_patch.py)
- [tests/monkeypatch/test_torchao_lora_fsdp2.py](tests/monkeypatch/test_torchao_lora_fsdp2.py)
- [tests/utils/schemas/validation/test_moe_quant.py](tests/utils/schemas/validation/test_moe_quant.py)

</details>



Axolotl provides comprehensive support for reducing model memory footprint and improving inference efficiency through **Post-Training Quantization (PTQ)** and **Quantization-Aware Training (QAT)**. These features are primarily powered by the [torchao](https://github.com/pytorch/ao) library integration, offering high-performance kernels and flexible bit-depth configurations, including support for modern hardware formats like NVFP4 and MXFP4.

## Overview of Quantization Methods

Axolotl supports three primary paths for quantization:

1.  **Post-Training Quantization (PTQ):** Quantizing a pre-trained or fine-tuned model's weights to lower precision (e.g., 4-bit or 8-bit) without further training [docs/quantize.qmd:9-10]().
2.  **Quantization-Aware Training (QAT):** Applying "fake" quantization during the fine-tuning process. This allows the model to learn to compensate for the precision loss, resulting in higher accuracy for the final quantized model [docs/qat.qmd:11-15]().
3.  **MoE Expert Quantization:** A specialized memory optimization for Mixture-of-Experts (MoE) models that quantizes expert weights on-the-fly during loading to prevent VRAM spikes [src/axolotl/monkeypatch/moe_quant.py:118-121]().

### Supported Quantization Schemas

Axolotl maps user-defined dtypes to specific `torchao` configuration classes via `get_quantization_config` [src/axolotl/utils/quantization.py:66-70]().

| Schema | Implementation | Use Case |
| :--- | :--- | :--- |
| `Int4WeightOnly` | `Int4WeightOnlyConfig` | Fast 4-bit weight inference [src/axolotl/utils/quantization.py:90-95](). |
| `Int8DynamicActivationInt4Weight` | `Int8DynamicActivationIntxWeightConfig` | Balanced 8-bit activation / 4-bit weight [src/axolotl/utils/quantization.py:110-117](). |
| `Float8DynamicActivationFloat8Weight` | `Float8DynamicActivationFloat8WeightConfig` | H100/L40S optimized FP8 training/inference [src/axolotl/utils/quantization.py:119-122](). |
| `NVFP4` | `NVFP4WeightOnlyConfig` | Blackwell-optimized 4-bit floating point [src/axolotl/utils/quantization.py:128-143](). |
| `MXFP4` | `MXLinearConfig` | OCP Microscaling Formats (requires group_size 32) [src/axolotl/utils/quantization.py:145-159](). |

Sources: [src/axolotl/utils/quantization.py:66-163](), [docs/qat.qmd:32-39]()

## Quantization-Aware Training (QAT)

QAT is implemented by wrapping model layers in fake quantization modules that simulate the rounding errors of lower precision during the forward pass while maintaining high-precision weights for gradient updates.

### Configuration
To enable QAT, define the `qat` block in the YAML configuration. Axolotl uses `QATConfig` for validation [tests/e2e/test_quantization.py:29-29]().

```yaml
qat:
  weight_dtype: int4      # Options: int4, int8, fp8, nvfp4, mxfp4, ternary
  activation_dtype: int8  # Options: int4, int8, float8
  group_size: 32          # Elements per quantization group
  quantize_embedding: true
  fake_quant_after_n_steps: 100 # Delay fake quantization until model stabilizes
```
Sources: [docs/qat.qmd:22-30]()

### Implementation Flow
The QAT process follows this lifecycle:
1.  **Preparation:** `prepare_model_for_qat` wraps supported layers (Linear, Embedding) with modules like `FakeQuantizedLinear` and `FakeQuantizedEmbedding` [tests/e2e/test_quantization.py:9-11]().
2.  **Training:** The `QATCallback` manages the state of quantization [tests/e2e/test_quantization.py:20](). If `fake_quant_after_n_steps` is set, it enables the fake quantization observers after the specified step threshold.
3.  **Conversion:** After training, `convert_qat_model` is used to transform the fake-quantized layers into actual quantized tensors for inference [tests/e2e/test_quantization.py:22-22]().

### Data Flow Diagram: QAT Model Transformation

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["YAML Config (qat: ...)"]
    end

    subgraph "Code Entity Space"
        A["AutoModelForCausalLM"] --> B["prepare_model_for_qat()"]
        B --> C["FakeQuantizedLinear / FakeQuantizedEmbedding"]
        C --> D["Trainer Loop"]
        D --> E["QATCallback"]
        E -- "step > fake_quant_after_n_steps" --> F["Enable Fake Quantization"]
        F --> G["Trained Checkpoint (BF16 weights + QAT state)"]
        G --> H["axolotl quantize CLI"]
        H --> I["convert_qat_model()"]
        I --> J["Final Quantized Model (INT4/FP8/MX)"]
    end
```
Sources: [src/axolotl/utils/quantization.py:20-28](), [tests/e2e/test_quantization.py:20-28](), [docs/qat.qmd:40-41]()

## Post-Training Quantization (PTQ)

Axolotl provides a dedicated CLI for PTQ using `torchao`. This can be used on base models or models fine-tuned with QAT to produce the final deployable artifact.

### CLI Usage
```bash
axolotl quantize config.yaml --weight_dtype int4 --group_size 128
```
Sources: [src/axolotl/cli/quantize.py:24-64](), [docs/quantize.qmd:48-50]()

### Logic and Execution
The `do_quantize` function in `src/axolotl/cli/quantize.py` orchestrates the conversion:
1.  **Config Resolution:** Loads the model configuration and determines whether to use `qat` or `quantization` settings [src/axolotl/cli/quantize.py:36-50]().
2.  **Model Loading:** Loads the model in its native precision (e.g., BF16) to ensure the highest quality source for quantization [src/axolotl/cli/quantize.py:77-79]().
3.  **Quantization:** Calls `quantize_model`, which applies `torchao.quantization.quantize_` using the specified `AOBaseConfig` [src/axolotl/cli/quantize.py:89-91](), [src/axolotl/utils/quantization.py:6-7]().
4.  **Preservation:** Calls `_attach_torchao_quantizer` to ensure that `save_pretrained` uses the `TorchAoHfQuantizer` path, preserving quantized weights in the safetensors file [src/axolotl/utils/quantization.py:166-187]().

### Code Entity Association: Quantization Logic

```mermaid
graph LR
    subgraph "src/axolotl/utils/quantization.py"
        GQC["get_quantization_config()"]
        QM["quantize_model()"]
        ATQ["_attach_torchao_quantizer()"]
    end

    subgraph "TorchAO Config Classes"
        I4W["Int4WeightOnlyConfig"]
        I8A4W["Int8DynamicActivationIntxWeightConfig"]
        F8A8W["Float8DynamicActivationFloat8WeightConfig"]
        MXC["MXDynamicActivationMXWeightConfig"]
    end

    GQC -- "weight_dtype=int4" --> I4W
    GQC -- "act=int8, weight=int4" --> I8A4W
    GQC -- "act=fp8, weight=fp8" --> F8A8W
    GQC -- "weight_dtype=mxfp4" --> MXC
    
    QM --> GQC
    QM --> TAOQ["torchao.quantization.quantize_()"]
    
    DQ["do_quantize()"] --> QM
    DQ --> ATQ
```
Sources: [src/axolotl/utils/quantization.py:66-187](), [src/axolotl/cli/quantize.py:89-106]()

## Mixture-of-Experts (MoE) Quantization

For large MoE models, Axolotl implements loading-time quantization to fit models that would otherwise exceed VRAM during initialization.

### On-the-fly Patching
The `patch_moe_quantization_on_load` function intercepts `transformers` weight loading via `set_param_for_module` [src/axolotl/monkeypatch/moe_quant.py:118-121, 148-150](). As weights for experts are loaded from disk, they are immediately quantized to 4-bit or 8-bit using `bitsandbytes` before being placed on the GPU [src/axolotl/monkeypatch/moe_quant.py:98-110, 169-177](). This function also releases the high-precision tensor immediately to free CUDA memory [src/axolotl/monkeypatch/moe_quant.py:179-181]().

### PEFT Integration for MoE
Axolotl patches PEFT's `_inject_parameters` via `patch_peft_target_parameters_matching` to handle quantized MoE experts [tests/tests/utils/schemas/validation/test_moe_quant.py:141-163](). This ensures that `lora_target_parameters` can target 3D expert tensors and maintains definition order for compatibility with vLLM [src/axolotl/monkeypatch/moe_quant.py:44-48]().

### Configuration
```yaml
load_in_4bit: true
quantize_moe_experts: true
adapter: qlora
lora_target_parameters:
  - mlp.experts.gate_up_proj
  - mlp.experts.down_proj
```
Sources: [src/axolotl/monkeypatch/moe_quant.py:1-182](), [tests/utils/schemas/validation/test_moe_quant.py:51-62]()

## Technical Limitations & Requirements

- **Hardware Compatibility:** 
    - **FP8:** Requires NVIDIA Ada Lovelace (e.g., L40, 4090) or Hopper (H100) architectures [tests/e2e/test_quantization.py:129-136]().
    - **NVFP4/MXFP4:** Requires Blackwell architecture (SM 100+) [tests/e2e/test_quantization.py:138-146]().
- **Software Dependencies:** 
    - `torch >= 2.8.0` is required for advanced formats like `mxfp4` and `nvfp4` [src/axolotl/utils/quantization.py:33-47]().
    - `Int4WeightOnly` requires `fbgemm-gpu` or `mslk >= 1.0.0` for specific tensor classes [docs/qat.qmd:34](), [tests/e2e/test_quantization.py:181-190]().
- **MXFP4 Constraints:** Must use a `block_size` (group_size) of 32 [src/axolotl/utils/quantization.py:145-159]().
- **NVFP4 Constraints:** Must use a `group_size` of 16 [src/axolotl/utils/quantization.py:131-132]().
- **MoE Constraints:** When using `lora_target_parameters` for MoE experts, `lora_dropout` must be 0 [tests/utils/schemas/validation/test_moe_quant.py:109-125]().

Sources:
- [src/axolotl/utils/quantization.py:1-190]()
- [src/axolotl/cli/quantize.py:24-128]()
- [src/axolotl/monkeypatch/moe_quant.py:1-182]()
- [docs/qat.qmd:20-70]()
- [tests/e2e/test_quantization.py:71-190]()
- [tests/utils/schemas/validation/test_moe_quant.py:25-139]()

---

# Page: Custom Optimizers & Schedulers

# Custom Optimizers & Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mixed_precision.qmd](docs/mixed_precision.qmd)
- [docs/optimizers.qmd](docs/optimizers.qmd)
- [src/axolotl/core/builders/base.py](src/axolotl/core/builders/base.py)
- [src/axolotl/core/builders/causal.py](src/axolotl/core/builders/causal.py)
- [src/axolotl/core/fp8.py](src/axolotl/core/fp8.py)
- [src/axolotl/core/trainers/mixins/optimizer.py](src/axolotl/core/trainers/mixins/optimizer.py)
- [src/axolotl/core/trainers/utils.py](src/axolotl/core/trainers/utils.py)
- [src/axolotl/monkeypatch/trainer_accelerator_args.py](src/axolotl/monkeypatch/trainer_accelerator_args.py)
- [src/axolotl/utils/callbacks/tokens_per_second.py](src/axolotl/utils/callbacks/tokens_per_second.py)
- [src/axolotl/utils/optimizers/loraplus.py](src/axolotl/utils/optimizers/loraplus.py)
- [src/axolotl/utils/schedulers.py](src/axolotl/utils/schedulers.py)
- [src/axolotl/utils/schemas/enums.py](src/axolotl/utils/schemas/enums.py)
- [src/axolotl/utils/schemas/fp8.py](src/axolotl/utils/schemas/fp8.py)
- [tests/core/test_builders.py](tests/core/test_builders.py)
- [tests/core/test_fp8_recipe.py](tests/core/test_fp8_recipe.py)
- [tests/e2e/test_optimizers.py](tests/e2e/test_optimizers.py)
- [tests/monkeypatch/test_trainer_accelerator_args.py](tests/monkeypatch/test_trainer_accelerator_args.py)
- [tests/test_schedulers.py](tests/test_schedulers.py)
- [tests/utils/callbacks/test_tokens_per_second.py](tests/utils/callbacks/test_tokens_per_second.py)

</details>



## Overview & Scope

Axolotl provides a comprehensive suite of non-standard optimizers, specialized learning rate schedulers, and mixed precision/FP8 training recipes designed to improve memory efficiency, hardware utilization, and training stability for Large Language Models. These components integrate directly into Axolotl's builder pattern [src/axolotl/core/builders/base.py:56-112]() and trainer mixins [src/axolotl/core/trainers/mixins/optimizer.py:18-110](), allowing users to toggle advanced optimization methods via YAML configuration files.

---

## Custom Optimizers

Axolotl supports a wide array of cutting-edge optimizers beyond standard AdamW, managed through the `CustomSupportedOptimizers` enum [src/axolotl/utils/schemas/enums.py:86-107]() and instantiated via `OptimizerMixin.create_optimizer` [src/axolotl/core/trainers/mixins/optimizer.py:110-174]().

### Supported Optimizer Ecosystem

| Optimizer | Description | Key Code Reference |
| --- | --- | --- |
| **Muon** | Orthogonalized momentum-based optimizer for faster matrix convergence [docs/optimizers.qmd:136-144](). | `CustomSupportedOptimizers.muon` [src/axolotl/utils/schemas/enums.py:96]() |
| **ADOPT** | Adaptive Gradient Descent with Optimal Stepsize [docs/optimizers.qmd:81-88](). | `CustomSupportedOptimizers.adopt_adamw` [src/axolotl/utils/schemas/enums.py:93]() |
| **CAME** | Confidence-guided Adaptive Momentum Estimation [docs/optimizers.qmd:120-134](). | `CustomSupportedOptimizers.came_pytorch` [src/axolotl/utils/schemas/enums.py:95]() |
| **SinkGD** | Stateless optimizer using SR-Sinkhorn row/column normalization for 2D linear weights [docs/optimizers.qmd:182-211](). | `CustomSupportedOptimizers.sinkgd` [src/axolotl/utils/schemas/enums.py:98]() |
| **Dion** | Distributed OrthoNormalization using low-rank approximations [docs/optimizers.qmd:145-160](). | `CustomSupportedOptimizers.dion` [src/axolotl/utils/schemas/enums.py:97]() |
| **AdamC** | AdamW with weight decay corrected for learning rate schedule [docs/optimizers.qmd:90-119](). | `CustomSupportedOptimizers.adamc` [src/axolotl/utils/schemas/enums.py:94]() |
| **Q-GaLore** | Low-rank gradient projection with 8-bit quantization [docs/optimizers.qmd:39-44](). | `CustomSupportedOptimizers.q_galore_adamw8bit` [src/axolotl/utils/schemas/enums.py:106]() |
| **LoRA+** | Differential learning rates for LoRA A and B matrices [src/axolotl/core/trainers/mixins/optimizer.py:145-161](). | `peft.optimizers.create_loraplus_optimizer` [src/axolotl/core/trainers/mixins/optimizer.py:3]() |

### Implementation & Parameter Grouping

Optimizers are initialized within `OptimizerMixin.create_optimizer()` [src/axolotl/core/trainers/mixins/optimizer.py:110-174](). Parameter groups are segregated by `OptimizerMixin.create_optimizer_grouped_parameters()` [src/axolotl/core/trainers/mixins/optimizer.py:23-108](), which separates parameters into:
1. Weight decay targets (Linear weights subject to regularization).
2. Embeddings and LM heads (with independent scaling via `embedding_lr` or `embedding_lr_scale`) [src/axolotl/core/trainers/mixins/optimizer.py:43-87]().
3. Non-decay parameters (LayerNorms and biases).
4. Custom `lr_groups` defined in the YAML configuration [src/axolotl/core/trainers/mixins/optimizer.py:34-42]().

**Optimizer Entity Mapping**
```mermaid
graph TD
    subgraph "YAML Config Space"
        Y_MUON["optimizer: muon"]
        Y_ADOPT["optimizer: adopt_adamw"]
        Y_SINK["optimizer: sinkgd"]
        Y_LORAPLUS["loraplus_lr_ratio: 16.0"]
    end

    subgraph "Code Entity Space (axolotl.utils.schemas)"
        E_ENUM["CustomSupportedOptimizers"]
        E_MUON["CustomSupportedOptimizers.muon"]
        E_ADOPT["CustomSupportedOptimizers.adopt_adamw"]
        E_SINK["CustomSupportedOptimizers.sinkgd"]
    end

    subgraph "Implementation Space"
        I_ADOPT["axolotl.utils.optimizers.adopt.ADOPT"]
        I_SINK["axolotl.utils.optimizers.sinkgd.SinkGD"]
        I_LORAPLUS["peft.optimizers.create_loraplus_optimizer"]
        I_TRANS["OptimizerMixin.create_optimizer"]
    end

    Y_MUON --> E_MUON
    Y_ADOPT --> E_ADOPT
    Y_SINK --> E_SINK
    Y_LORAPLUS --> I_LORAPLUS
    E_ADOPT --> I_ADOPT
    E_SINK --> I_SINK
    E_ENUM -.-> I_TRANS
    I_TRANS -.-> I_LORAPLUS
```
Sources: [src/axolotl/utils/schemas/enums.py:86-107](), [src/axolotl/core/trainers/mixins/optimizer.py:18-174](), [docs/optimizers.qmd:1-215]().

---

## Custom Learning Rate Schedulers

Axolotl implements specialized learning rate schedulers in `src/axolotl/utils/schedulers.py` to support non-standard training dynamics.

### RexLR (Reflected Exponential)
`RexLR` implements a reflected exponential decay schedule based on theoretical scaling laws, maintaining higher learning rates for longer periods before a controlled decay [src/axolotl/utils/schedulers.py:12-86](). It validates bounds between `min_lr` and `max_lr` and injects `initial_lr` into parameter groups for checkpoint resumption safety [src/axolotl/utils/schedulers.py:32-54]().

### Interpolating Log Scheduler
`InterpolatingLogScheduler` sweeps learning rates in a logarithmic progression between `min_lr` and `max_lr` over a specified step count [src/axolotl/utils/schedulers.py:88-125]().

### Cosine with Quadratic Warmup
`get_cosine_schedule_with_quadratic_warmup` provides a quadratic warmup phase transitioning smoothly into standard cosine annealing [src/axolotl/utils/schedulers.py:144-180]().

**Scheduler Logic Flow**
```mermaid
graph LR
    subgraph "Axolotl YAML Config"
        C1["lr_scheduler: rex"]
        C2["lr_scheduler: cosine_quadratic"]
        C3["lr_scheduler: log"]
    end

    subgraph "axolotl.utils.schedulers"
        S1["RexLR"]
        S2["get_cosine_schedule_with_quadratic_warmup"]
        S3["InterpolatingLogScheduler"]
    end

    C1 --> S1
    C2 --> S2
    C3 --> S3
```
Sources: [src/axolotl/utils/schedulers.py:12-180]()

---

## Mixed Precision & FP8 Recipes

Axolotl natively supports FP16, BF16, and experimental FP8 mixed precision training via PyTorch and TorchAO integration [docs/mixed_precision.qmd:13-85]().

### FP16 & BF16 Mixed Precision
- **FP16 (`fp16: true`)**: Traditional half-precision; requires loss scaling to prevent underflow on older architectures [docs/mixed_precision.qmd:19-37]().
- **BF16 (`bf16: true` or `bf16: auto`)**: Recommended for Ampere and newer GPUs, offering identical dynamic range to FP32 [docs/mixed_precision.qmd:38-56]().
- **FP32 Norms (`fp32_norms: true`)**: Keeps LayerNorm and RMSNorm computations in FP32 under FSDP2 for numerical stability [docs/mixed_precision.qmd:57-75]().

### FP8 Training Recipes
FP8 mixed precision is supported on NVIDIA Hopper and Blackwell hardware through TorchAO scaling recipes [docs/mixed_precision.qmd:76-85](). 

Configuration requires enabling FP8, selecting a recipe, and enabling `torch.compile` for kernel fusion [docs/mixed_precision.qmd:92-110]():

```yaml
fp8: true
fp8_config:
  recipe: tensorwise  # Options: tensorwise, rowwise, rowwise_with_gw_hp
fp8_enable_fsdp_float8_all_gather: true
torch_compile: true
```

Under the hood, Axolotl patches `Trainer.create_accelerator_and_postprocess` via `src/axolotl/monkeypatch/trainer_accelerator_args.py` to inject TorchAO FP8 arguments and FSDP float8 all-gather flags into the Accelerator instance [src/axolotl/monkeypatch/trainer_accelerator_args.py:41-86]().

**Mixed Precision Data Flow**
```mermaid
graph TD
    subgraph "YAML Configuration"
        CFG_FP8["fp8: true\nrecipe: tensorwise"]
        CFG_BF16["bf16: auto"]
        CFG_FSDP["fsdp_version: 2\nfp32_norms: true"]
    end

    subgraph "Axolotl Monkeypatches"
        PATCH_ACC["patch_create_accelerate_code_for_fp8\n(src/axolotl/monkeypatch/trainer_accelerator_args.py)"]
    end

    subgraph "Runtime Execution"
        ACCEL["Accelerate Accelerator()"]
        TORCHAO["TorchAO FP8 / FSDP All-Gather"]
    end

    CFG_FP8 --> PATCH_ACC
    CFG_FSDP --> PATCH_ACC
    PATCH_ACC --> ACCEL
    ACCEL --> TORCHAO
```
Sources: [docs/mixed_precision.qmd:1-174](), [src/axolotl/monkeypatch/trainer_accelerator_args.py:41-86]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/multi-gpu.qmd](docs/multi-gpu.qmd)
- [src/axolotl/core/trainers/mixins/distributed_parallel.py](src/axolotl/core/trainers/mixins/distributed_parallel.py)
- [src/axolotl/integrations/expert_parallel/args.py](src/axolotl/integrations/expert_parallel/args.py)
- [src/axolotl/integrations/expert_parallel/experts_fn.py](src/axolotl/integrations/expert_parallel/experts_fn.py)
- [src/axolotl/integrations/expert_parallel/shard.py](src/axolotl/integrations/expert_parallel/shard.py)
- [src/axolotl/monkeypatch/accelerate/fsdp2.py](src/axolotl/monkeypatch/accelerate/fsdp2.py)
- [src/axolotl/monkeypatch/accelerate/parallelism_config.py](src/axolotl/monkeypatch/accelerate/parallelism_config.py)
- [tests/core/test_quantized_lora_checkpoint_resume.py](tests/core/test_quantized_lora_checkpoint_resume.py)

</details>



This page provides a high-level overview of the distributed training strategies and synchronization mechanisms available in Axolotl. Axolotl leverages industry-standard backends like PyTorch FSDP, DeepSpeed, and Ray to enable training of large models across multiple GPUs and nodes.

For details, see child pages: [FSDP Setup](#6.1), [DeepSpeed Integration](#6.2), [Ray Distributed Training](#6.3), [Multi-GPU Testing](#6.4), [Distributed Synchronization](#6.5), and [N-D Parallelism](#6.6).

Sources: [docs/multi-gpu.qmd:13-24]()

## Overview of Distributed Strategies

Axolotl supports three primary sharding and parallelism strategies, which are generally mutually exclusive [docs/multi-gpu.qmd:17-19](). These strategies allow for scaling models that exceed the VRAM of a single accelerator.

*   **FSDP (Fully Sharded Data Parallel)**: PyTorch's native implementation for sharding model parameters, gradients, and optimizer states. Axolotl supports FSDP2, with FSDP1 having been removed [docs/multi-gpu.qmd:72-80]().
*   **DeepSpeed**: A powerful optimization library supporting ZeRO stages 1, 2, and 3. Axolotl handles DeepSpeed environment setup and config normalization, supporting various offloading and precision modes [docs/multi-gpu.qmd:30-62]().
*   **DDP (Distributed Data Parallel)**: The default PyTorch parallelism implementation used if neither FSDP nor DeepSpeed is configured [docs/multi-gpu.qmd:21-23]().

### Advanced Parallelism Layers
In addition to data parallelism, Axolotl supports N-Dimensional parallelism by layering the following:
*   **Sequence Parallelism (SP)**: Splits long sequences across multiple GPUs via `ring-flash-attention` [docs/multi-gpu.qmd:27-27]()
*   **Tensor Parallelism (TP)**: Can be combined with FSDP2 for large-scale training using `DeviceMesh` [src/axolotl/monkeypatch/accelerate/parallelism_config.py:170-174]()
*   **Expert Parallelism (EP)**: Integrates expert-parallel placement inside the data-parallel group [src/axolotl/monkeypatch/accelerate/parallelism_config.py:5-8]()

Sources: [docs/multi-gpu.qmd:17-29](), [src/axolotl/monkeypatch/accelerate/parallelism_config.py:5-8]()

## Distributed Training Architecture

The transition from a single-device setup to a distributed environment involves several key components across orchestration, patching, and synchronization modules.

### System Mapping: Logic to Code

The following diagram maps high-level distributed concepts to the specific code entities that implement them.

**Diagram: Distributed Logic to Code Entity Mapping**
```mermaid
graph TD
    OrchestrationLayer["OrchestrationLayer"] --> Config["YAMLConfig"]
    Config --> DistState["init_distributed_state"]
    DistState --> PState["PartialState"]
    
    ExecutionLayer["ExecutionLayer"] --> FSDP_Schema["FSDPConfig"]
    FSDP_Schema --> FSDP_Logic["shard_norms_fp32"]
    Trainer["setup_trainer"] --> DistParallelMixin["DistributedParallelMixin"]
    
    SynchronizationUtilities["SynchronizationUtilities"] --> Barrier["barrier"]
    SynchronizationUtilities --> Broadcast["broadcast_dict"]
    SynchronizationUtilities --> Gather["gather_scalar_from_all_ranks"]

    DistState -.-> [src/axolotl/utils/distributed.py:50-59]()
    FSDP_Logic -.-> [src/axolotl/utils/fp32_norms.py:15-15]()
    DistParallelMixin -.-> [src/axolotl/core/trainers/mixins/distributed_parallel.py:20-20]()
```
Sources: [src/axolotl/utils/distributed.py:50-59](), [src/axolotl/utils/fp32_norms.py:15-15](), [src/axolotl/core/trainers/mixins/distributed_parallel.py:20-20]()

## Key Distributed Components

### 1. FSDP Setup
Axolotl provides a robust schema for FSDP via `FSDPConfig` [docs/multi-gpu.qmd:84-93](). It handles FSDP2 migration, sharded state dict checkpointing, and advanced features like `fp32_norms` to maintain stability [docs/multi-gpu.qmd:72-80](), [src/axolotl/monkeypatch/accelerate/fsdp2.py:1-154]().
For details, see [FSDP Setup](#6.1).

### 2. DeepSpeed Integration
DeepSpeed integration allows using various ZeRO stages to offload optimizer states and parameters to CPU. Axolotl provides default configurations for ZeRO 1, 2, and 3, including variants with CPU offloading and `torch.compile` support [docs/multi-gpu.qmd:52-62](), [src/axolotl/core/trainers/mixins/distributed_parallel.py:52-83]().
For details, see [DeepSpeed Integration](#6.2).

### 3. Ray Distributed Training
Ray Train integration allows for multi-node setup using the `TorchTrainer` interface. This is particularly useful for complex orchestration where Axolotl is part of a larger pipeline.
For details, see [Ray Distributed Training](#6.3).

### 4. Distributed Synchronization
Axolotl provides utilities in `src/axolotl/utils/distributed.py` to handle cross-process communication. These ensure that tasks like dataset downloading or model saving are synchronized via barriers or performed only on the main process.

**Diagram: Process Synchronization Flow**
```mermaid
sequenceDiagram
    participant P0 as "MainProcessRank0"
    participant Pn as "WorkerProcessRankN"
    participant DS as "PartialState"

    Note over P0,Pn: init_distributed_state
    P0->>DS: is_main_process_True
    Pn->>DS: is_main_process_False

    rect gray
    Note right of P0: zero_first
    P0->>P0: prepare_datasets
    end

    Pn->>Pn: barrier
    P0->>P0: barrier

    Note over P0,Pn: TrainingLoopStarts
    P0->>Pn: broadcast_dict
```
Sources: [src/axolotl/utils/distributed.py:50-138]()

For details, see [Distributed Synchronization](#6.5).

### 5. N-D Parallelism
Axolotl supports composing multiple parallelism strategies (TP + CP + EP + FSDP) via `ParallelismConfig` extensions and device meshes [src/axolotl/monkeypatch/accelerate/parallelism_config.py:5-24](), [src/axolotl/integrations/expert_parallel/args.py:20-55]().
For details, see [N-D Parallelism](#6.6).

## Multi-GPU Testing Infrastructure
Distributed training logic is validated using multi-GPU E2E testing suites on Modal runners, covering FSDP, DeepSpeed, and expert parallel configurations [docs/multi-gpu.qmd:1-204]().
For details, see [Multi-GPU Testing](#6.4).

## Summary Table: Distributed Configs

| Feature | YAML Config Key | Code Reference |
| :--- | :--- | :--- |
| **FSDP Version** | `fsdp_version` | [docs/multi-gpu.qmd:85-85]() |
| **FSDP Config** | `fsdp_config` | [docs/multi-gpu.qmd:86-86]() |
| **DeepSpeed** | `deepspeed` | [docs/multi-gpu.qmd:37-37]() |
| **Expert Parallel Size** | `expert_parallel_size` | [src/axolotl/integrations/expert_parallel/args.py:23-23]() |
| **Parallelism Mesh Order** | `MESH_ORDER` | [src/axolotl/monkeypatch/accelerate/parallelism_config.py:24-24]() |

Sources: [docs/multi-gpu.qmd:37-86](), [src/axolotl/integrations/expert_parallel/args.py:23-23](), [src/axolotl/monkeypatch/accelerate/parallelism_config.py:24-24]()

---

# Page: FSDP Setup

# FSDP Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.runpod/README.md](.runpod/README.md)
- [.runpod/src/config/config.yaml](.runpod/src/config/config.yaml)
- [docs/multi-gpu.qmd](docs/multi-gpu.qmd)
- [examples/archived/stablelm-2/1.6b/fft.yml](examples/archived/stablelm-2/1.6b/fft.yml)
- [examples/llama-4/do-no-use-fa2/scout-qlora-single-h100.yaml](examples/llama-4/do-no-use-fa2/scout-qlora-single-h100.yaml)
- [examples/llama-4/scout-qlora-flexattn-fsdp2.yaml](examples/llama-4/scout-qlora-flexattn-fsdp2.yaml)
- [examples/llama-4/scout-qlora-single-h100-flex.yaml](examples/llama-4/scout-qlora-single-h100-flex.yaml)
- [examples/llama-4/scout-vision-qlora-fsdp2-flex.yaml](examples/llama-4/scout-vision-qlora-fsdp2-flex.yaml)
- [examples/qwen3/8b-qat-fsdp2.yml](examples/qwen3/8b-qat-fsdp2.yml)
- [src/axolotl/core/trainers/mixins/distributed_parallel.py](src/axolotl/core/trainers/mixins/distributed_parallel.py)
- [src/axolotl/integrations/expert_parallel/args.py](src/axolotl/integrations/expert_parallel/args.py)
- [src/axolotl/integrations/expert_parallel/experts_fn.py](src/axolotl/integrations/expert_parallel/experts_fn.py)
- [src/axolotl/integrations/expert_parallel/shard.py](src/axolotl/integrations/expert_parallel/shard.py)
- [src/axolotl/monkeypatch/accelerate/fsdp2.py](src/axolotl/monkeypatch/accelerate/fsdp2.py)
- [src/axolotl/monkeypatch/accelerate/parallelism_config.py](src/axolotl/monkeypatch/accelerate/parallelism_config.py)
- [tests/core/test_quantized_lora_checkpoint_resume.py](tests/core/test_quantized_lora_checkpoint_resume.py)
- [tests/e2e/multigpu/_cpu_ram_efficient_load_probe.py](tests/e2e/multigpu/_cpu_ram_efficient_load_probe.py)
- [tests/e2e/multigpu/test_fsdp2.py](tests/e2e/multigpu/test_fsdp2.py)
- [tests/e2e/test_streaming.py](tests/e2e/test_streaming.py)
- [tests/loaders/test_materialize_trainable_meta_params.py](tests/loaders/test_materialize_trainable_meta_params.py)
- [tests/monkeypatch/test_fsdp2_state_dict_naming.py](tests/monkeypatch/test_fsdp2_state_dict_naming.py)

</details>



This page documents the Fully Sharded Data Parallel (FSDP) implementation in Axolotl, including configuration, environment setup, state dict handling, checkpointing, FSDP2 monkeypatches, Expert Parallel (EP) integration, and environment variables. FSDP is PyTorch's native distributed training strategy that shards model parameters, gradients, and optimizer states across data parallel workers to reduce per-device memory usage.

## FSDP Overview

FSDP shards model parameters and optimizer states across multiple GPUs, executing all-gather operations during forward and backward passes to reconstruct layer weights on demand. 

### FSDP Versions

Only FSDP2 is supported in current Axolotl releases; FSDP1 has been fully removed, and setting `fsdp_version: 1` or using legacy FSDP lists raises an configuration error [docs/multi-gpu.qmd:76-80]().

| Version | PyTorch Support | Status | Key Features |
|---------|----------------|--------|--------------|
| FSDP1 | PyTorch < 2.6 | Removed | Original sharding policy (raises error) [docs/multi-gpu.qmd:76-80]() |
| FSDP2 | PyTorch ≥ 2.6 | Active | `DTensor`-based sharding, native `SHARDED_STATE_DICT` support, enhanced mesh integration [docs/multi-gpu.qmd:85-93]() |

**FSDP Architecture and Sharding Diagram**

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        FSDPPlugin["FSDPPlugin (Accelerate)"]
        MeshConfig["parallelism_config.py:MESH_ORDER"]
        ParallelConfig["ParallelismConfig"]
        DCP["dist_checkpointing (DCP)"]
    end

    subgraph "SystemExecutionSpace"
        GPU0["GPU 0 (Rank 0)"] -- "Full Checkpoint Assemble" --> CPUHost["Host CPU RAM"]
        GPU1["GPU 1 (Rank 1)"] -- "Parameter Shard 1/N" --> FSDPUnit1["FSDP2 Unit 1"]
        GPU2["GPU 2 (Rank 2)"] -- "Parameter Shard 2/N" --> FSDPUnit2["FSDP2 Unit 2"]
        FSDPUnit1 <-.->|"All-Gather & Reduce-Scatter"| FSDPUnit2
    end

    FSDPPlugin --> FSDPUnit1
    MeshConfig --> ParallelConfig
```
Sources: [docs/multi-gpu.qmd:72-93](), [src/axolotl/monkeypatch/accelerate/fsdp2.py:1-159](), [src/axolotl/monkeypatch/accelerate/parallelism_config.py:22-25]()

## Configuration Parameters

FSDP settings are specified via the `fsdp_config` block in the YAML configuration [docs/multi-gpu.qmd:84-93]().

### Configuration Reference

```yaml
fsdp_version: 2
fsdp_config:
  offload_params: false
  cpu_ram_efficient_loading: true
  auto_wrap_policy: TRANSFORMER_BASED_WRAP
  transformer_layer_cls_to_wrap: Qwen2DecoderLayer
  state_dict_type: FULL_STATE_DICT
  reshard_after_forward: true
```

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `fsdp_version` | int | FSDP implementation version (must be 2) | 2 [docs/multi-gpu.qmd:117-117]() |
| `transformer_layer_cls_to_wrap` | str | Transformer decoder layer class name to wrap | `None` [docs/multi-gpu.qmd:90-90]() |
| `state_dict_type` | str | Checkpoint format (`FULL_STATE_DICT` or `SHARDED_STATE_DICT`) | `None` [docs/multi-gpu.qmd:91-91]() |
| `auto_wrap_policy` | str | Wrapping policy (`TRANSFORMER_BASED_WRAP` or `SIZE_BASED_WRAP`) | `None` [docs/multi-gpu.qmd:89-89]() |
| `offload_params` | bool | Offload parameters to CPU host memory | `false` [docs/multi-gpu.qmd:87-87]() |
| `cpu_ram_efficient_loading` | bool | Load model directly into sharded format on CPU | `false` [docs/multi-gpu.qmd:88-88]() |
| `reshard_after_forward` | bool | Reshard parameters immediately after forward pass | `true` [docs/multi-gpu.qmd:92-92]() |

Sources: [docs/multi-gpu.qmd:82-130]()

## Migration from FSDP1 to FSDP2

Migrating older configurations requires removing top-level `fsdp:` lists and mapping deprecated parameters to `fsdp_config:` fields [docs/multi-gpu.qmd:115-130]().

| FSDP1 Parameter | FSDP2 Equivalent / Action |
|-----------------|---------------------------|
| `fsdp_sharding_strategy` | `reshard_after_forward` [docs/multi-gpu.qmd:124-124]() |
| `fsdp_backward_prefetch_policy` | Removed (dropped with warning) [docs/multi-gpu.qmd:125-125]() |
| `fsdp_forward_prefetch` | Removed (rejected with error) [docs/multi-gpu.qmd:127-127]() |
| `fsdp_sync_module_states` | Removed (dropped with warning) [docs/multi-gpu.qmd:128-128]() |
| `fsdp_cpu_ram_efficient_loading` | `cpu_ram_efficient_loading` [docs/multi-gpu.qmd:130-130]() |
| `fsdp_state_dict_type` | `state_dict_type` [docs/multi-gpu.qmd:131-131]() |

Sources: [docs/multi-gpu.qmd:115-131]()

## FSDP2 Implementation Details & Monkeypatches

Axolotl injects specialized patches via `src/axolotl/monkeypatch/accelerate/fsdp2.py` and `src/axolotl/monkeypatch/accelerate/parallelism_config.py` to support advanced hardware formats and distributed topologies.

### NVFP4 and Quantized Sharding
For models utilizing `torchao` NVFP4 or MX formats (`NVFP4Tensor`), standard `distribute_tensor` routines fail because collective operations do not natively support custom block-quantized layouts. Axolotl intercepts parameter broadcasting via `_broadcast_nvfp4_param` to scatter constituent component tensors (`qdata`, `scale`, `per_tensor_scale`) across ranks before rebuilding local `NVFP4Tensor` instances [src/axolotl/monkeypatch/accelerate/fsdp2.py:79-152]().

### Expert Parallelism (EP) Integration
When `expert_parallel_size > 1`, EP is integrated into the Accelerate `ParallelismConfig` mesh order: `(dp_replicate, dp_shard, cp, ep, sp, tp)` [src/axolotl/monkeypatch/accelerate/parallelism_config.py:22-24]().
- `_patched_dp_dim_names` treats `ep` as a data-parallel axis since each EP rank processes distinct token subsets [src/axolotl/monkeypatch/accelerate/parallelism_config.py:114-125]().
- `_patched_dp_shard_cp_dim_names` groups `ep`, `dp_shard`, and `cp` so non-expert gradients reduce-scatter globally while experts are pre-wrapped on the expert mesh [src/axolotl/monkeypath/accelerate/parallelism_config.py:127-140]().

**Expert Parallel Sharding and Mesh Initialization Flow**

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ParallelConfig["ParallelismConfig._patched_post_init"]
        MeshBuild["ParallelismConfig._patched_build_device_mesh"]
        DetectExperts["_detect_experts_modules"]
        ShardExperts["shard_expert_weights"]
    end

    Start["YAML Config (expert_parallel_size > 1)"] --> ParallelConfig
    ParallelConfig --> MeshBuild
    MeshBuild --> DetectExperts
    DetectExperts --> ShardExperts
    ShardExperts --> EpLocal["_ep_expert_from_local"]
```
Sources: [src/axolotl/monkeypatch/accelerate/fsdp2.py:79-159](), [src/axolotl/monkeypatch/accelerate/parallelism_config.py:72-175](), [src/axolotl/integrations/expert_parallel/shard.py:134-168]()

## Sharded State Dict Checkpointing and Resume

Checkpoint persistence behavior depends on `state_dict_type` and model architecture [docs/multi-gpu.qmd:97-108]().

- **`FULL_STATE_DICT`**: Gathers all weights on rank 0's CPU using bounded transfer buffers and writes a unified checkpoint [docs/multi-gpu.qmd:103-103](). Expert-parallel checkpoints gather every EP group's experts into the global base layout upon saving and correctly slice ownership ranges on restore [docs/multi-gpu.qmd:99-99]().
- **Quantized / LoRA Checkpoints**: When training LoRA or QLoRA with FSDP2, state dict sharding limits direct DCP persistence on frozen quantized base weights. Axolotl's `AxolotlTrainer._save_checkpoint` saves adapter tensors via `_save_gathered_lora_adapter` while preserving critical optimizer, scheduler, RNG, and `trainer_state` bookkeeping [tests/core/test_quantized_lora_checkpoint_resume.py:1-39]().
- **Optimizer State Persistence**: For `adamw_torch_8bit`, checkpoint files record quantized block scales and shard ownership, allowing seamless resumption when mesh configurations match [docs/multi-gpu.qmd:101-101]().

Sources: [docs/multi-gpu.qmd:97-108](), [tests/core/test_quantized_lora_checkpoint_resume.py:1-58]()

## Environment Variables

| Variable | Description |
|----------|-------------|
| `PARALLELISM_CONFIG_EP_SIZE` | Configures the expert parallel group size when initializing `ParallelismConfig` [src/axolotl/monkeypatch/accelerate/parallelism_config.py:73-74]() |
| `ACCELERATE_ALLOW_CP_STANDALONE` | Permits pure standalone Context Parallelism without forcing an outer FSDP wrap [src/axolotl/monkeypatch/accelerate/parallelism_config.py:4-4]() |

Sources: [src/axolotl/monkeypatch/accelerate/parallelism_config.py:1-12](), [src/axolotl/monkeypatch/accelerate/fsdp2.py:1-18]()

---

# Page: DeepSpeed Integration

# DeepSpeed Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepspeed_configs/zero1.json](deepspeed_configs/zero1.json)
- [deepspeed_configs/zero2.json](deepspeed_configs/zero2.json)
- [deepspeed_configs/zero3.json](deepspeed_configs/zero3.json)
- [deepspeed_configs/zero3_bf16.json](deepspeed_configs/zero3_bf16.json)
- [deepspeed_configs/zero3_bf16_cpuoffload_all.json](deepspeed_configs/zero3_bf16_cpuoffload_all.json)
- [deepspeed_configs/zero3_bf16_cpuoffload_params.json](deepspeed_configs/zero3_bf16_cpuoffload_params.json)
- [examples/mistral/README.md](examples/mistral/README.md)

</details>



This document explains Axolotl's integration with DeepSpeed for distributed training of large language models. DeepSpeed is a deep learning optimization library that enables efficient training across multiple GPUs and nodes by implementing the ZeRO (Zero Redundancy Optimizer) family of algorithms.

## Overview

DeepSpeed in Axolotl is integrated through the Hugging Face Trainer architecture. It provides memory optimizations such as parameter and optimizer state sharding, mixed precision training (FP16/BF16), and CPU offloading for extremely large models. Axolotl supports ZeRO stages 1, 2, and 3.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CLI["Train Command"]
        YAML["Configuration File"]
        DS["DeepSpeed Engine"]
    end

    subgraph "CodeEntitySpace"
        TrainCLI["axolotl.cli.train"]
        Normalize["normalize_config()"]
        DS_JSON["deepspeed_configs/*.json"]
        ST["setup_trainer()"]
        HFT["transformers.Trainer"]
    end

    CLI --> TrainCLI
    YAML --> Normalize
    Normalize -->|Reads JSON path| DS_JSON
    Normalize --> ST
    ST --> HFT
    HFT --> DS
```
Sources: [examples/mistral/README.md:9-12](), [deepspeed_configs/zero3.json:1-31]()

## Configuration Handling

DeepSpeed can be configured in Axolotl by providing a path to a JSON configuration file in the YAML `deepspeed` field.

### Configuration Loading and Normalization
The normalization function and associated validation logic process the `deepspeed` key. If it points to a file path, the configuration is loaded for the trainer. This happens before the model or trainer are initialized.

### Predefined Configurations
Axolotl includes several optimized configurations in the `deepspeed_configs/` directory:

| Config File | ZeRO Stage | Key Features |
|-------------|------------|--------------|
| `zero1.json` | 1 | Partitions optimizer states. [deepspeed_configs/zero1.json:3]() |
| `zero2.json` | 2 | Partitions optimizer states + gradients and CPU offload for optimizer. [deepspeed_configs/zero2.json:3-6]() |
| `zero3.json` | 3 | Partitions parameters + states + gradients. [deepspeed_configs/zero3.json:3-5]() |
| `zero3_bf16.json` | 3 | ZeRO-3 with BF16 enabled. [deepspeed_configs/zero3_bf16.json:14-16]() |
| `zero3_bf16_cpuoffload_params.json` | 3 | ZeRO-3 with model parameters offloaded to CPU. [deepspeed_configs/zero3_bf16_cpuoffload_params.json:6-9]() |
| `zero3_bf16_cpuoffload_all.json` | 3 | ZeRO-3 with both parameters and optimizer states on CPU. [deepspeed_configs/zero3_bf16_cpuoffload_all.json:6-13]() |

Sources: [deepspeed_configs/zero1.json:1-23](), [deepspeed_configs/zero2.json:1-27](), [deepspeed_configs/zero3.json:1-31](), [deepspeed_configs/zero3_bf16.json:1-22](), [deepspeed_configs/zero3_bf16_cpuoffload_all.json:1-32](), [deepspeed_configs/zero3_bf16_cpuoffload_params.json:1-28]()

## ZeRO-3 Specific Considerations

ZeRO-3 is the most aggressive memory optimization, sharding the model parameters themselves across the distributed world.

### Precision and Auto-scaling
ZeRO-3 configs in Axolotl use `"auto"` for batch sizes and precision fields. This allows the values defined in the Axolotl YAML (like `micro_batch_size` or `bf16: true`) to be automatically injected into the DeepSpeed engine by the Transformers integration [deepspeed_configs/zero3.json:14-30]().

### CPU Offloading
To train models that are larger than the aggregate GPU VRAM, CPU offloading can be enabled. 
- **Optimizer Offload**: Configured via `offload_optimizer` with `device: "cpu"` [deepspeed_configs/zero3_bf16_cpuoffload_all.json:6-9]().
- **Parameter Offload**: Configured via `offload_param` with `device: "cpu"` [deepspeed_configs/zero3_bf16_cpuoffload_params.json:6-9]().

Sources: [deepspeed_configs/zero3.json:14-30](), [deepspeed_configs/zero3_bf16_cpuoffload_all.json:6-9](), [deepspeed_configs/zero3_bf16_cpuoffload_params.json:6-9]()

## Implementation Detail: Setup Environment

Axolotl sets up the distributed environment, including DeepSpeed specific variables, during the trainer initialization process.

```mermaid
sequenceDiagram
    participant CLI as "axolotl.cli.train"
    participant Cfg as "normalize_config"
    participant Val as "validate_config"
    participant ST as "setup_trainer"

    CLI->>Cfg: "normalize_config(cfg)"
    Cfg-->>CLI: "return normalized cfg"
    CLI->>Val: "validate_config(cfg)"
    Val-->>CLI: "return validated cfg"
    CLI->>ST: "Create Trainer with ds_config"
    Note over ST: "HF Trainer handles DeepSpeed engine init"
```
Sources: [examples/mistral/README.md:9-12]()

## Checkpoint Handling

DeepSpeed ZeRO-3 requires special handling for saving checkpoints. Axolotl's configurations typically set `gather_16bit_weights_on_model_save: true` to ensure that when the trainer saves a checkpoint, the sharded weights are consolidated into a single standard PyTorch state dict [deepspeed_configs/zero3.json:12](), [deepspeed_configs/zero3_bf16.json:12](), [deepspeed_configs/zero3_bf16_cpuoffload_all.json:22]().

Sources: [deepspeed_configs/zero3.json:12](), [deepspeed_configs/zero3_bf16.json:12](), [deepspeed_configs/zero3_bf16_cpuoffload_all.json:22]()

## Execution via CLI

To use DeepSpeed, the `axolotl train` command is used, either by specifying the config in the YAML or via the CLI argument.

**Example via YAML:**
```yaml
deepspeed: deepspeed_configs/zero1.json
```

**Example via CLI:**
```bash
# Launch training with deepspeed config
accelerate launch -m axolotl.cli.train examples/mistral/config.yml --deepspeed deepspeed_configs/zero2.json
```

Sources: [examples/mistral/README.md:9-12]()

---

# Page: Ray Distributed Training

# Ray Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [tests/e2e/multigpu/patched/__init__.py](tests/e2e/multigpu/patched/__init__.py)
- [tests/e2e/multigpu/patched/test_sp.py](tests/e2e/multigpu/patched/test_sp.py)
- [tests/e2e/multigpu/solo/test_flex.py](tests/e2e/multigpu/solo/test_flex.py)
- [tests/e2e/multigpu/test_gemma3.py](tests/e2e/multigpu/test_gemma3.py)
- [tests/e2e/multigpu/test_llama.py](tests/e2e/multigpu/test_llama.py)
- [tests/e2e/multigpu/test_ray.py](tests/e2e/multigpu/test_ray.py)
- [tests/e2e/patched/test_activation_checkpointing.py](tests/e2e/patched/test_activation_checkpointing.py)
- [tests/e2e/patched/test_fa_xentropy.py](tests/e2e/patched/test_fa_xentropy.py)
- [tests/e2e/solo/test_flex.py](tests/e2e/solo/test_flex.py)
- [tests/e2e/test_embeddings_lr.py](tests/e2e/test_embeddings_lr.py)
- [tests/e2e/test_llama_pretrain.py](tests/e2e/test_llama_pretrain.py)
- [tests/e2e/test_packing_loss.py](tests/e2e/test_packing_loss.py)
- [tests/test_packed_pretraining.py](tests/test_packed_pretraining.py)

</details>



## Purpose and Scope

This page documents Axolotl's integration with Ray for multi-node distributed training. Ray enables scaling training jobs across multiple machines using the `TorchTrainer` API from Ray's train module. This integration is optional and activated via configuration flags.

For information about other distributed training strategies, see [FSDP Setup](6.1) and [DeepSpeed Integration](6.2).

---

## Overview

Axolotl's Ray integration provides transparent multi-node distributed training by wrapping the standard training function in Ray's `TorchTrainer`. When enabled, Ray coordinates worker processes across nodes, serializes configuration, and manages distributed execution. The integration preserves all existing Axolotl functionality while extending it to multi-node clusters.

Sources: `[src/axolotl/cli/train.py:117-137]()`

---

## Configuration Parameters

Ray integration is controlled by specific configuration parameters in the YAML or CLI:

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_ray` | boolean | Enables Ray distributed training `[src/axolotl/cli/train.py:117]()` |
| `ray_num_workers` | integer | Number of distributed workers `[src/axolotl/cli/train.py:126]()` |
| `resources_per_worker` | dict | Resource requirements per worker (CPU, GPU, memory) `[src/axolotl/cli/train.py:127]()` |
| `ray_run_name` | string | Name for the Ray training run `[src/axolotl/cli/train.py:131]()` |

Sources: `[src/axolotl/cli/train.py:117-137]()`, `[tests/e2e/multigpu/test_ray.py:59-60]()`

---

## Architecture Overview

```mermaid
graph TB
    CLI["do_cli()"]
    CHECK_RAY{"use_ray enabled?"}
    RAY_SETUP["TorchTrainer Setup"]
    STANDARD["do_train()"]
    
    subgraph "Ray Coordinator"
        TORCH_TRAINER["TorchTrainer<br/>- train_loop_config<br/>- ScalingConfig<br/>- RunConfig"]
        SERIALIZE["Serialize Config to dict"]
    end
    
    subgraph "Ray Workers (N nodes)"
        RAY_FUNC["ray_train_func()<br/>Entry on worker"]
        DESERIALIZE["DictDefault reconstruction"]
        GPU_CAPS["gpu_capabilities()"]
        VALIDATE["validate_config()"]
        RENORMALIZE["normalize_config()<br/>resolve_dtype()"]
        PLUGIN_PREP["prepare_plugins()"]
        WORKER_TRAIN["do_train() on worker"]
    end
    
    CLI --> CHECK_RAY
    CHECK_RAY -->|Yes| RAY_SETUP
    CHECK_RAY -->|No| STANDARD
    
    RAY_SETUP --> SERIALIZE
    SERIALIZE --> TORCH_TRAINER
    
    TORCH_TRAINER -->|Spawn workers| RAY_FUNC
    RAY_FUNC --> DESERIALIZE
    DESERIALIZE --> GPU_CAPS
    GPU_CAPS --> VALIDATE
    VALIDATE --> RENORMALIZE
    RENORMALIZE --> PLUGIN_PREP
    PLUGIN_PREP --> WORKER_TRAIN
```

**Ray Integration Architecture**: When `use_ray` is enabled in `do_cli`, the coordinator process sets up `TorchTrainer` with a serialized `train_loop_config`. Ray spawns worker processes on distributed nodes, where `ray_train_func` reconstructs the `DictDefault` configuration, performs deferred `gpu_capabilities` detection, re-validates and re-normalizes runtime values, and re-registers plugins before calling the standard `do_train` pipeline.

Sources: `[src/axolotl/cli/train.py:117-142]`, `[src/axolotl/cli/train.py:142-195]()`

---

## Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant do_cli
    participant TorchTrainer
    participant Worker1
    participant WorkerN
    
    User->>do_cli: axolotl train config.yml
    do_cli->>do_cli: load_cfg()
    do_cli->>do_cli: parse CLI args
    
    alt use_ray == True
        do_cli->>do_cli: Convert cfg to dict
        do_cli->>TorchTrainer: Create TorchTrainer<br/>with train_loop_config
        Note over TorchTrainer: ScalingConfig:<br/>num_workers, resources_per_worker<br/>RunConfig: name, storage_path
        
        TorchTrainer->>Worker1: Spawn worker 1<br/>call ray_train_func()
        TorchTrainer->>WorkerN: Spawn worker N<br/>call ray_train_func()
        
        Worker1->>Worker1: DictDefault reconstruction
        Worker1->>Worker1: gpu_capabilities() detection
        Worker1->>Worker1: validate_config()
        Worker1->>Worker1: normalize_config() / resolve_dtype()
        Worker1->>Worker1: Initialize Accelerator
        Worker1->>Worker1: prepare_plugins()
        Worker1->>Worker1: do_train()
        
        WorkerN->>WorkerN: Same initialization
        WorkerN->>WorkerN: do_train()
        
        Worker1-->>TorchTrainer: Training complete
        WorkerN-->>TorchTrainer: Training complete
        TorchTrainer-->>do_cli: Return results
    else use_ray == False
        do_cli->>do_cli: do_train() directly
    end
    
    do_cli-->>User: Training complete
```

**Ray Training Execution Flow**: The `do_cli` function checks the `use_ray` flag and either directly executes `do_train` or sets up `TorchTrainer`. Ray workers each run independent initialization, including deferred GPU capability detection via `gpu_capabilities`, before training.

Sources: `[src/axolotl/cli/train.py:117-137]()`, `[src/axolotl/cli/train.py:142-195]()`

---

## TorchTrainer Configuration

The `TorchTrainer` is configured with three main components:

### train_loop_config
The training loop configuration dictionary contains:
- `cfg`: Configuration dictionary (converted from `DictDefault` to `dict` for serialization).
- `cli_args`: Parsed `TrainerCliArgs` instance.

Sources: `[src/axolotl/cli/train.py:121]()`

### ScalingConfig
Defines the distributed execution parameters:
- `num_workers`: Number of distributed workers (from `parsed_cfg.ray_num_workers`).
- `resources_per_worker`: Resource requirements dictionary (from `parsed_cfg.resources_per_worker`).
- `use_gpu`: Boolean flag set to `True` for GPU training.

Sources: `[src/axolotl/cli/train.py:125-129]()`

### RunConfig
Manages the training run metadata:
- `name`: Run identifier (from `parsed_cfg.ray_run_name`).
- `storage_path`: Absolute path for checkpoints and outputs (derived from `parsed_cfg.output_dir`).

Sources: `[src/axolotl/cli/train.py:130-133]()`

---

## Worker Initialization Process

### ray_train_func Entry Point

The `ray_train_func` function serves as the entry point on each Ray worker `[src/axolotl/cli/train.py:143]()`. It receives a dictionary containing the serialized configuration and CLI arguments.

**Key Steps:**

1. **Configuration Reconstruction** `[src/axolotl/cli/train.py:150]()`
   - Cast `kwargs["cfg"]` back to `DictDefault` because Ray serialization removes custom class attributes.

2. **Plugin Preparation** `[src/axolotl/cli/train.py:156-160]()`
   - Plugins must be registered before `validate_config` so the plugin-extended pydantic schema is in scope.

3. **Deferred GPU Detection** `[src/axolotl/cli/train.py:164-176]()`
   - Detect `gpu_capabilities()` on the worker node.
   - Run `validate_config()` now that the actual training hardware is visible.

4. **Environment Preparation** `[src/axolotl/cli/train.py:167-168]()`
   - Call `prepare_optim_env`, `normalize_config`, and `resolve_dtype` to finalize worker state.

Sources: `[src/axolotl/cli/train.py:143-195]()`

---

## Configuration Serialization

### Why Serialization is Needed

Ray uses pickle/deepcopy to serialize objects passed to workers. The `DictDefault` custom class does not survive this serialization, so the configuration is converted to a standard dictionary before passing to `TorchTrainer` `[src/axolotl/cli/train.py:121]()`.

```mermaid
graph LR
    subgraph "Coordinator"
        CFG_DD["DictDefault"]
        TO_DICT["to_dict()"]
        DICT["Standard dict"]
    end
    
    subgraph "Ray Transport"
        PICKLE["pickle/deepcopy"]
    end
    
    subgraph "Worker"
        RECV_DICT["Received dict"]
        FROM_DICT["DictDefault()"]
        CFG_WORKER["DictDefault (Worker)"]
    end
    
    CFG_DD --> TO_DICT
    TO_DICT --> DICT
    DICT --> PICKLE
    PICKLE --> RECV_DICT
    RECV_DICT --> FROM_DICT
    FROM_DICT --> CFG_WORKER
```

**Configuration Serialization Pipeline**: Configuration is converted to dict for Ray serialization, then reconstructed on workers using `DictDefault(kwargs["cfg"])` `[src/axolotl/cli/train.py:151]()`.

Sources: `[src/axolotl/cli/train.py:121]()`, `[src/axolotl/cli/train.py:151]()`

---

## Deferred Validation on Workers

### Why Deferred Validation is Required

Hardware-specific checks (like Flash Attention support or BF16 compatibility) cannot be reliably performed on the driver node if it lacks GPUs or has different hardware than the workers.

### Validation Sequence

```mermaid
graph TD
    WORKER_START["ray_train_func"]
    GPU_CAPS["gpu_capabilities()"]
    VALIDATE["validate_config()"]
    PREPARE_OPTIM["prepare_optim_env()"]
    NORMALIZE["normalize_config()"]
    RESOLVE_DTYPE["resolve_dtype()"]
    ACCEL["Accelerator Initialization"]
    
    WORKER_START --> GPU_CAPS
    GPU_CAPS --> VALIDATE
    VALIDATE --> PREPARE_OPTIM
    PREPARE_OPTIM --> NORMALIZE
    NORMALIZE --> RESOLVE_DTYPE
    RESOLVE_DTYPE --> ACCEL
```

**Worker Validation Sequence**: Workers execute hardware detection via `gpu_capabilities` and validation via `validate_config` before re-normalizing the configuration `[src/axolotl/cli/train.py:164-176]()`.

Sources: `[src/axolotl/cli/train.py:164-176]()`

---

## Integration with Distributed Training Frameworks

Ray integration is compatible with both FSDP and DeepSpeed, as demonstrated in E2E tests:

| Framework | Compatibility | Notes |
|-----------|---------------|-------|
| FSDP | ✓ Full support | Tested with `fsdp_version: 2` and `FULL_STATE_DICT` `[tests/e2e/multigpu/test_ray.py:144-184]()`. |
| DeepSpeed | ✓ Full support | Tested with ZeRO-2. Config must be standard dict on workers `[tests/e2e/multigpu/test_ray.py:88-121]()`. |
| Standard DDP | ✓ Full support | Default multi-GPU strategy within workers `[tests/e2e/multigpu/test_ray.py:24-66]()`. |

Sources: `[tests/e2e/multigpu/test_ray.py:24-184]()`

---

## Key Implementation Details

### Storage Path Resolution `[src/axolotl/cli/train.py:133]()`
The `RunConfig` storage path is converted to an absolute POSIX path to ensure consistency across nodes:
```python
storage_path=Path(parsed_cfg.output_dir).absolute().as_posix()
```

### Return Value `[src/axolotl/cli/train.py:137]()`
The `TorchTrainer.fit()` method is called and its execution is managed by the Ray cluster.

Sources: `[src/axolotl/cli/train.py:133-137]()`

---

# Page: Multi-GPU Testing

# Multi-GPU Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/docker-e2e-jobs.yml](.github/workflows/docker-e2e-jobs.yml)
- [.github/workflows/gpu-label.yml](.github/workflows/gpu-label.yml)
- [.github/workflows/gpu-pr-gate.yml](.github/workflows/gpu-pr-gate.yml)
- [.github/workflows/multi-gpu-e2e-jobs.yml](.github/workflows/multi-gpu-e2e-jobs.yml)
- [.github/workflows/testmon-baseline.yml](.github/workflows/testmon-baseline.yml)
- [.github/workflows/testmon-cpu.yml](.github/workflows/testmon-cpu.yml)
- [AGENTS.md](AGENTS.md)
- [cicd/cicd.sh](cicd/cicd.sh)
- [cicd/cicd_cuda_kernels.sh](cicd/cicd_cuda_kernels.sh)
- [cicd/multigpu.sh](cicd/multigpu.sh)
- [docker/Dockerfile-uv-base](docker/Dockerfile-uv-base)
- [tests/e2e/multigpu/patched/__init__.py](tests/e2e/multigpu/patched/__init__.py)
- [tests/e2e/multigpu/patched/test_sp.py](tests/e2e/multigpu/patched/test_sp.py)
- [tests/e2e/multigpu/solo/test_flex.py](tests/e2e/multigpu/solo/test_flex.py)
- [tests/e2e/multigpu/test_gemma3.py](tests/e2e/multigpu/test_gemma3.py)
- [tests/e2e/multigpu/test_llama.py](tests/e2e/multigpu/test_llama.py)
- [tests/e2e/multigpu/test_ray.py](tests/e2e/multigpu/test_ray.py)
- [tests/e2e/patched/test_activation_checkpointing.py](tests/e2e/patched/test_activation_checkpointing.py)
- [tests/e2e/patched/test_fa_xentropy.py](tests/e2e/patched/test_fa_xentropy.py)
- [tests/e2e/solo/test_flex.py](tests/e2e/solo/test_flex.py)
- [tests/e2e/test_embeddings_lr.py](tests/e2e/test_embeddings_lr.py)
- [tests/e2e/test_llama_pretrain.py](tests/e2e/test_llama_pretrain.py)
- [tests/e2e/test_packing_loss.py](tests/e2e/test_packing_loss.py)
- [tests/test_packed_pretraining.py](tests/test_packed_pretraining.py)

</details>



This document describes the multi-GPU testing framework within Axolotl, designed to validate the distributed training capabilities of the codebase. It covers how multi-GPU tests are organized, executed, and integrated with the continuous integration/continuous deployment (CI/CD) pipeline using Modal runners.

## Overview

Axolotl's multi-GPU testing system ensures that the framework can effectively utilize multiple GPUs for training large language models. This testing infrastructure validates various distributed training scenarios, including Fully Sharded Data Parallel (FSDP), DeepSpeed ZeRO, and Ray Train integration.

Title: "Multi-GPU Testing Infrastructure and Code Entities"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CI["GitHub Actions Workflow"]
        Runner["Modal Runner"]
        Script["CI/CD Script"]
        Tests["Multi-GPU E2E Tests"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        WFL[".github/workflows/multi-gpu-e2e-jobs.yml"]
        MOD["cicd/multigpu.py"]
        SH["cicd/multigpu.sh"]
        TST["tests/e2e/multigpu/"]
    end

    CI -->|"triggers"| WFL
    Runner -->|"executes"| MOD
    Script -->|"invokes"| SH
    Tests -->|"contains"| TST
```
Sources: [.github/workflows/multi-gpu-e2e-jobs.yml:1-87](), [cicd/multigpu.sh:1-26](), [tests/e2e/multigpu/test_llama.py:1-20]()

## Test Execution Environment

The multi-GPU tests run in a specialized cloud environment provided by Modal. This environment is dynamically constructed to allow testing across different PyTorch and CUDA versions.

### Environment Configuration

The CI environment uses specialized scripts to prepare the environment, including a high-performance Hugging Face cache. The `cicd/multigpu.sh` script handles the extraction of a pre-built cache from `https://axolotl-ci.b-cdn.net/hf-cache.tar.zst` to avoid hitting Hub API rate limits during massive parallel testing [cicd/multigpu.sh:8-22]().

### Resource Allocation

| Parameter | Code Entity / Value | File Reference |
|-----------|---------------------|----------------|
| **GPU Config** | `H100:N_GPUS` | [.github/workflows/multi-gpu-e2e-jobs.yml:76]() |
| **Orchestrator** | `pytest-xdist` (`-n2`) | [cicd/multigpu.sh:32]() |
| **Timeout** | `180 minutes` | [.github/workflows/multi-gpu-e2e-jobs.yml:54]() |
| **Framework** | `accelerate` / `torchrun` | [tests/e2e/multigpu/test_llama.py:84-94]() |

Sources: [cicd/multigpu.sh:1-26](), [.github/workflows/multi-gpu-e2e-jobs.yml:50-87](), [tests/e2e/multigpu/test_llama.py:84-94]()

## Test Organization & Strategy

The multi-GPU test suite is partitioned to manage resource contention and ensure stability.

1.  **Standard Multi-GPU Tests**: Located in `tests/e2e/multigpu/`. These run with `-n2` (2 parallel processes) to maximize throughput while avoiding GPU OOM [cicd/multigpu.sh:31-37]().
2.  **Solo Tests**: Located in `tests/e2e/multigpu/solo/`. These run with `-n1` (sequentially) because they often require exclusive control over all available GPUs [cicd/multigpu.sh:45-49]().
3.  **Patched Tests**: Located in `tests/e2e/multigpu/patched/`. These specifically test monkey-patched functionality like Sequence Parallelism [cicd/multigpu.sh:56-59]().

Title: "Multi-GPU Test Execution Mapping"
```mermaid
flowchart LR
    subgraph CodeEntitySpace["Code Entity Space"]
        T1["tests/e2e/multigpu/test_llama.py"]
        T2["tests/e2e/multigpu/test_ray.py"]
        T3["tests/e2e/multigpu/patched/test_sp.py"]
        T4["tests/e2e/multigpu/test_gemma3.py"]
        T5["tests/e2e/multigpu/solo/test_flex.py"]
    end

    subgraph ExecutionStrategy["Execution Strategy"]
        S1["Parallel (pytest -n2)"]
        S2["Sequential (pytest -n1)"]
    end

    T1 --> S1
    T2 --> S1
    T4 --> S1
    T5 --> S2
    T3 --> S2
```

Sources: [cicd/multigpu.sh:31-60](), [tests/e2e/multigpu/test_llama.py:1-20](), [tests/e2e/multigpu/test_ray.py:1-25]()

## Key Test Implementations

### Distributed Data Parallel (DDP) & LoRA
The `TestMultiGPULlama` class validates standard DDP training. It uses `execute_subprocess_async` to invoke the `axolotl train` command with `--num-processes 2` [tests/e2e/multigpu/test_llama.py:84-94](). It verifies success by checking TensorBoard logs for expected loss values using `check_tensorboard` [tests/e2e/multigpu/test_llama.py:96-98]().

### Ray Train Integration
The `TestMultiGPURay` class tests multi-GPU orchestration via Ray. It sets `use_ray: True` and `ray_num_workers: 2` in the configuration [tests/e2e/multigpu/test_ray.py:61-63](). The CLI call includes the `--use-ray` flag and worker count [tests/e2e/multigpu/test_ray.py:73-81]().

### Sequence Parallelism (SP) & FSDP2
The framework includes specific tests for FSDP2 (Fully Sharded Data Parallel version 2) and sequence parallelism. Tests like `test_sft_fsdp2_packed` in `TestMultiGPURay` ensure compatibility between FSDP2, Ray, and sample packing by setting `fsdp_version: 2` in the configuration [tests/e2e/multigpu/test_ray.py:144-183]().

Sources: [tests/e2e/multigpu/test_llama.py:34-98](), [tests/e2e/multigpu/test_ray.py:24-198]()

## Distributed Test Utilities

Axolotl utilizes standard `accelerate` and `transformers` utilities to ensure robust distributed execution within tests.

| Function | Source | Purpose |
|----------|--------|---------|
| `execute_subprocess_async` | `accelerate.test_utils` | Launches the training process in a way that captures output and handles distributed signals [tests/e2e/multigpu/test_llama.py:10](). |
| `get_torch_dist_unique_port` | `transformers.testing_utils` | Prevents port collisions when multiple distributed tests run on the same host [tests/e2e/multigpu/test_llama.py:13](). |
| `check_tensorboard` | `tests.e2e.utils` | Post-training validation of loss convergence [tests/e2e/multigpu/test_llama.py:17](). |

Sources: [tests/e2e/multigpu/test_llama.py:10-17]()

## Coverage Reporting

The CI pipeline aggregates coverage from multiple test runs to ensure high-fidelity reporting of distributed code paths.
1.  **Initial Run**: Specialized checkpoint and integration tests generate base coverage using `--cov=axolotl` [cicd/multigpu.sh:26-29]().
2.  **Append Mode**: Standard multi-GPU, slow, solo, and patched tests use `--cov-append` to merge their results into the existing data [cicd/multigpu.sh:31-59]().
3.  **Upload**: If a `CODECOV_TOKEN` is present, the final `multigpu-coverage.xml` is uploaded to Codecov with specific flags like `multigpu`, `docker-tests`, and `pytorch-${PYTORCH_VERSION}` [cicd/multigpu.sh:61-64]().

Sources: [cicd/multigpu.sh:26-64]()

---

# Page: Distributed Synchronization

# Distributed Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/common/datasets.py](src/axolotl/common/datasets.py)
- [src/axolotl/prompt_strategies/pretrain.py](src/axolotl/prompt_strategies/pretrain.py)
- [src/axolotl/utils/data/rl.py](src/axolotl/utils/data/rl.py)
- [src/axolotl/utils/data/sft.py](src/axolotl/utils/data/sft.py)
- [src/axolotl/utils/data/shared.py](src/axolotl/utils/data/shared.py)
- [src/axolotl/utils/data/utils.py](src/axolotl/utils/data/utils.py)
- [src/axolotl/utils/distributed.py](src/axolotl/utils/distributed.py)
- [src/axolotl/utils/samplers/__init__.py](src/axolotl/utils/samplers/__init__.py)
- [src/axolotl/utils/samplers/utils.py](src/axolotl/utils/samplers/utils.py)
- [tests/fixtures/alpaca/alpaca.json](tests/fixtures/alpaca/alpaca.json)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_datasets.py](tests/test_datasets.py)
- [tests/test_exact_deduplication.py](tests/test_exact_deduplication.py)
- [tests/test_packed_dataset.py](tests/test_packed_dataset.py)
- [tests/utils/data/test_rl.py](tests/utils/data/test_rl.py)
- [tests/utils/data/test_utils.py](tests/utils/data/test_utils.py)

</details>



This page documents the distributed synchronization primitives and coordination utilities used across Axolotl for multi-GPU and multi-node training. These utilities ensure data consistency, process coordination, and resource management when training is distributed across multiple processes.

For information about configuring FSDP or DeepSpeed training strategies, see [6.1 FSDP Setup]() and [6.2 DeepSpeed Integration](). For multi-node orchestration via Ray, see [6.3 Ray Distributed Training]().

## Overview

Distributed synchronization in Axolotl is built on PyTorch's `torch.distributed` module and `accelerate`, primarily implemented in `src/axolotl/utils/distributed.py` [src/axolotl/utils/distributed.py:1-443](). The system provides:

- **Barrier operations** for process synchronization (`barrier`) [src/axolotl/utils/distributed.py:117-124]().
- **Gather operations** to collect scalar data from all ranks (`gather_scalar_from_all_ranks`) [src/axolotl/utils/distributed.py:183-208]().
- **Broadcast operations** to distribute dictionaries or computed values from rank 0 [src/axolotl/utils/distributed.py:1-443]().
- **Process role detection** to identify main and local main processes (`is_main_process`, `is_local_main_process`) [src/axolotl/utils/distributed.py:126-148]().

All synchronization utilities automatically detect whether distributed training is active and gracefully fall back to single-process behavior when training on a single device [src/axolotl/utils/distributed.py:107-115]().

Sources: [src/axolotl/utils/distributed.py:1-443]()

## Distributed State Initialization

Axolotl uses `accelerate.PartialState` to manage the distributed environment. This state is lazily initialized via `init_distributed_state()` and provides metadata about the current process rank and device configuration [src/axolotl/utils/distributed.py:70-101]().

### Initialization Logic
The initialization respects the `AXOLOTL_NCCL_TIMEOUT` environment variable (defaulting to 1800 seconds) to prevent premature hangs during slow network operations or large model broadcasts [src/axolotl/utils/distributed.py:77-81]().

The following diagram maps the logical flow of initialization to the code entities responsible for managing distributed state.

**Title: Distributed State Management**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Start["CallInitialization"]
        Timeout["SetNetworkTimeout"]
        CheckDist["IsDistributed"]
    end

    subgraph "Code Entity Space"
        init_ds["init_distributed_state()"]
        AX_NCCL["AXOLOTL_NCCL_TIMEOUT"]
        PartialState["PartialState"]
        distributed_state["distributed_state"]
        is_dist["is_distributed()"]
    end

    Start --> init_ds
    init_ds -- "Reads" --> AX_NCCL
    init_ds -- "Instantiates" --> PartialState
    PartialState -- "Stored in" --> distributed_state
    distributed_state -- "Queried by" --> is_dist
    CheckDist -.-> is_dist
```
Sources: [src/axolotl/utils/distributed.py:70-115]()

## Core Synchronization Primitives

### Barrier Operations and Context Managers
The `barrier()` function wraps `torch.distributed.barrier()`. It ensures all processes reach a synchronization point before any can proceed [src/axolotl/utils/distributed.py:117-124]().

The `zero_first(is_main)` context manager is a common pattern used to ensure the main process performs a task (like downloading a model or preprocessing a dataset) before other ranks attempt to access the result [src/axolotl/utils/distributed.py:171-181]().

```python
with zero_first(is_main_process()):
    # Rank 0 executes this first
    # Other ranks wait at the entry barrier
    prepare_shared_resource()
# All ranks wait at the exit barrier until Rank 0 finishes
```

Sources: [src/axolotl/utils/distributed.py:117-124](), [src/axolotl/utils/distributed.py:171-181]()

### Gather and Broadcast Utilities
Axolotl provides specialized wrappers for moving data between ranks:

| Function | Data Flow | Use Case |
|----------|-----------|----------|
| `gather_scalar_from_all_ranks` | All Ranks → Rank 0 | Collecting metrics like batch lengths or loss [src/axolotl/utils/distributed.py:183-208]() |
| `broadcast_dict` | Rank 0 → All Ranks | Distributing config updates or shared metadata [src/axolotl/utils/distributed.py:1-443]() |

Sources: [src/axolotl/utils/distributed.py:183-208]()

## Distributed Communication Patterns

Axolotl implements communication patterns to keep ranks in sync. The following sequence illustrates the execution of distributed collection and broadcasting functions.

**Title: Distributed Communication Sequences**
```mermaid
sequenceDiagram
    participant R0 as Rank0Main
    participant R1 as Rank1
    participant RN as RankN
    
    Note over R0,RN: gather_scalar_from_all_ranks(fn)
    R0->>R0: ExecuteFn -> value_scalar
    R0->>R0: ConvertToTorchTensor
    R0-->>R1: dist.gather(value_tensor, dst=0)
    R0-->>RN: dist.gather(value_tensor, dst=0)
    R1->>R0: SendTensorToRank0
    RN->>R0: SendTensorToRank0
    R0->>R0: GatherTensorsList
```
Sources: [src/axolotl/utils/distributed.py:183-208]()

## Distributed Data Loading & Locking

Distributed synchronization is critical during dataset preparation to avoid redundant processing or file corruption across ranks. Axolotl uses `FileLockLoader` to coordinate dataset loading [src/axolotl/utils/data/sft.py:96-102]().

### FileLockLoader Integration
The `FileLockLoader` ensures that only the local main process performs heavy lifting (like tokenization or downloading) while other ranks wait. Once the main process completes the task, it releases the lock, allowing other ranks to load the preprocessed data from cache [src/axolotl/utils/data/sft.py:96-102]().

**Title: Distributed Dataset Loading Pattern**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Coord["CoordinateDatasetLoading"]
        WaitOther["WaitOnBarrier"]
        LoadCache["LoadFromCache"]
    end

    subgraph "Code Entity Space"
        FileLockLoader["FileLockLoader"]
        prepare_datasets["prepare_datasets()"]
        barrier["barrier()"]
        load_preprocessed_dataset["load_preprocessed_dataset()"]
    end

    Coord --> FileLockLoader
    FileLockLoader -- "Rank0Executes" --> prepare_datasets
    FileLockLoader -- "OtherRanks" --> WaitOther
    WaitOther --> barrier
    barrier --> LoadCache
    LoadCache --> load_preprocessed_dataset
```
Sources: [src/axolotl/utils/data/sft.py:96-102](), [src/axolotl/utils/distributed.py:117-124]()

## Environment and Device Management

The synchronization logic is device-agnostic, supporting CUDA, NPU, MPS, and CPU backends [src/axolotl/utils/distributed.py:21-29]().

- **`get_device_type()`**: Returns the appropriate `torch.device` based on availability [src/axolotl/utils/distributed.py:21-29]().
- **`get_device_count()`**: Detects the number of available devices for the current device type [src/axolotl/utils/distributed.py:32-38]().
- **`cleanup_distributed()`**: Ensures that CUDA/XPU synchronization calls (`torch.cuda.synchronize()`) are executed before destroying the process group via `torch.distributed.destroy_process_group()` to prevent race conditions during shutdown [src/axolotl/utils/distributed.py:154-169]().

Sources: [src/axolotl/utils/distributed.py:21-48](), [src/axolotl/utils/distributed.py:154-169]()

---

# Page: N-D Parallelism

# N-D Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/distributed-cpu.yml](.github/workflows/distributed-cpu.yml)
- [docs/nd_parallelism.qmd](docs/nd_parallelism.qmd)
- [docs/sequence_parallelism.qmd](docs/sequence_parallelism.qmd)
- [src/axolotl/integrations/context_parallel/README.md](src/axolotl/integrations/context_parallel/README.md)
- [src/axolotl/integrations/context_parallel/plugin.py](src/axolotl/integrations/context_parallel/plugin.py)
- [src/axolotl/integrations/context_parallel/settings.py](src/axolotl/integrations/context_parallel/settings.py)
- [src/axolotl/integrations/expert_parallel/README.md](src/axolotl/integrations/expert_parallel/README.md)
- [src/axolotl/monkeypatch/accelerate/fsdp2_checkpoint.py](src/axolotl/monkeypatch/accelerate/fsdp2_checkpoint.py)
- [src/axolotl/monkeypatch/models/gated_delta_net_ops.py](src/axolotl/monkeypatch/models/gated_delta_net_ops.py)
- [src/axolotl/monkeypatch/models/qwen3_5/modeling.py](src/axolotl/monkeypatch/models/qwen3_5/modeling.py)
- [src/axolotl/monkeypatch/models/qwen3_next/modeling.py](src/axolotl/monkeypatch/models/qwen3_next/modeling.py)
- [tests/e2e/multigpu/_fla_cp_parity.py](tests/e2e/multigpu/_fla_cp_parity.py)
- [tests/e2e/multigpu/solo/test_ep_checkpoint_resume_state.py](tests/e2e/multigpu/solo/test_ep_checkpoint_resume_state.py)
- [tests/e2e/multigpu/test_dist_muon_fsdp2.py](tests/e2e/multigpu/test_dist_muon_fsdp2.py)
- [tests/e2e/multigpu/test_ringmaster.py](tests/e2e/multigpu/test_ringmaster.py)
- [tests/integrations/context_parallel/test_mesh.py](tests/integrations/context_parallel/test_mesh.py)
- [tests/integrations/expert_parallel/_ep_checkpoint_resume_worker.py](tests/integrations/expert_parallel/_ep_checkpoint_resume_worker.py)
- [tests/integrations/expert_parallel/test_ep_checkpoint_resume.py](tests/integrations/expert_parallel/test_ep_checkpoint_resume.py)
- [tests/integrations/expert_parallel/test_nvfp4_wrap.py](tests/integrations/expert_parallel/test_nvfp4_wrap.py)
- [tests/integrations/expert_parallel/test_plugin.py](tests/integrations/expert_parallel/test_plugin.py)
- [tests/integrations/expert_parallel/test_torch_backend.py](tests/integrations/expert_parallel/test_torch_backend.py)
- [tests/integrations/expert_parallel/test_validation.py](tests/integrations/expert_parallel/test_validation.py)
- [tests/loaders/test_patch_manager_linear_attn.py](tests/loaders/test_patch_manager_linear_attn.py)
- [tests/monkeypatch/test_gdn_cp_kernel_interface.py](tests/monkeypatch/test_gdn_cp_kernel_interface.py)
- [tests/monkeypatch/test_qwen3_5_packing_patch.py](tests/monkeypatch/test_qwen3_5_packing_patch.py)
- [tests/monkeypatch/test_qwen3_next_modeling_patch.py](tests/monkeypatch/test_qwen3_next_modeling_patch.py)

</details>



N-Dimensional (N-D) parallelism in Axolotl enables training large-scale models and long-context inputs by composing multiple distributed strategies. By coordinating **Data Parallelism (DP)**, **Tensor Parallelism (TP)**, **Context Parallelism (CP)**, and **Expert Parallelism (EP)** via PyTorch `DeviceMesh`, Axolotl maximizes memory efficiency and interconnect bandwidth utilization [docs/nd_parallelism.qmd:5-16]().

---

## Core Parallelism Dimensions

Axolotl uses PyTorch's `DeviceMesh` to construct a logical multi-dimensional topology over available accelerators [docs/nd_parallelism.qmd:15-16](). Parallelism strategies map onto different axes of the mesh:

| Dimension | Strategy | Description | Key Configuration |
| :--- | :--- | :--- | :--- |
| **DP (Shard)** | FSDP / FSDP2 | Shards parameters, gradients, and optimizer states across the data-parallel group [docs/nd_parallelism.qmd:23-23](). | `dp_shard_size`, `fsdp_version: 2` |
| **DP (Replicate)** | DDP / HSDP | Replicates model parameters across groups (typically across nodes) [docs/nd_parallelism.qmd:21-21]() | `dp_replicate_size` |
| **TP** | Tensor Parallel | Splits individual weight matrices column-wise/row-wise across GPUs [docs/nd_parallelism.qmd:30-32](). | `tensor_parallel_size` |
| **CP** | Context Parallel | Splits sequence length across a group using Ulysses, Ring, or USP [docs/nd_parallelism.qmd:36-42]() | `context_parallel_size`, `context_parallel` |
| **EP** | Expert Parallel | Shards Mixture-of-Experts (MoE) across GPUs using `deep_ep` or `torch` backends [docs/nd_parallelism.qmd:46-50]() | `expert_parallel_size`, `expert_parallel_backend` |

**N-D Parallel Mesh Topology**
```mermaid
graph TD
    subgraph "DeviceMesh_Logical_Grid"
        MESH["DeviceMesh(world_size)"] --> DP_AXIS["DP Axis (FSDP/DDP)"]
        MESH --> CP_AXIS["CP Axis (Ringmaster / Ulysses)"]
        MESH --> EP_AXIS["EP Axis (Expert Parallel)"]
        MESH --> TP_AXIS["TP Axis (Tensor Parallel)"]
    end

    subgraph "Workload_Distribution"
        DP_AXIS --> SHARD_MOD["Sharded Parameters & Gradients"]
        CP_AXIS --> SPLIT_SEQ["Chunked Sequence Tokens"]
        EP_AXIS --> SPLIT_EXP["Routed Expert Shards"]
        TP_AXIS --> SPLIT_MAT["Column/Row Linear Splits"]
    end

    style MESH stroke-dasharray: 5 5
    style DP_AXIS stroke-dasharray: 5 5
```
Sources: [docs/nd_parallelism.qmd:13-16](), [docs/nd_parallelism.qmd:21-52]()

---

## [Experimental] Tensor Parallelism (TP)

Tensor Parallelism (horizontal model parallelism) splits individual weight matrices (such as linear layers) across GPUs [docs/nd_parallelism.qmd:28-30]().

- **Mechanism**: For a linear layer $Y = XA$, weight matrix $A$ is split column-wise ($A = [A_1, A_2]$), allowing parallel computation $Y_1 = XA_1$ and $Y_2 = XA_2$, followed by communication collectives [docs/nd_parallelism.qmd:32-32]().
- **Requirements & Limits**: TP requires extremely fast interconnects like NVLink and is generally restricted to intra-node setups [docs/nd_parallelism.qmd:33-33](). Full-parameter training or LoRA on native NVFP4 bases (`torchao_tp_lora`) are supported, whereas standard bf16 PEFT adapters are rejected at model load because PEFT sizes adapters from already-sharded base weights [docs/nd_parallelism.qmd:34-34](). `fsdp_config.cpu_ram_efficient_loading` is automatically disabled under TP [docs/nd_parallelism.qmd:34-34]().

Sources: [docs/nd_parallelism.qmd:28-35]()

---

## Context Parallelism (CP) & Sequence Parallelism

Context Parallelism distributes sequence length across a group of GPUs to alleviate activation memory bottlenecks during long-context training [docs/sequence_parallelism.qmd:6-8](). Axolotl integrates the standalone **Ringmaster** package to handle CP [docs/sequence_parallelism.qmd:8-9]().

### Backends and Strategies
Axolotl supports multiple CP backends configured under `context_parallel:` [docs/sequence_parallelism.qmd:33-47]():
- **Ulysses**: All-to-alls attention heads across the group so each rank processes ordinary attention on a subset of heads over the full sequence [docs/nd_parallelism.qmd:42-42]().
- **Ring**: Passes KV blocks between neighboring ranks in a ring topology [docs/nd_parallelism.qmd:42-42]().
- **USP (Ulysses + Ring)**: Combines Ulysses for head parallelism and Ring for sequence chunks [docs/nd_parallelism.qmd:42-42]().

```yaml
context_parallel_size: 4
context_parallel:
  size: 4
  backend: auto
  load_balance: auto
```
Sources: [docs/sequence_parallelism.qmd:23-37]()

### Hybrid Models (Mamba / SSM / Linear Attention)
For recurrent and hybrid architectures (e.g., Nemotron-H, Falcon-H1, Mamba2), Ringmaster shards recurrent states and applies convolution-halo/state-passing exchanges across ranks [docs/nd_parallelism.qmd:44-44](), [docs/sequence_parallelism.qmd:90-93](). These require `micro_batch_size: 1` or `batch_flattening: true`, contiguous shards, and disabled KV caching [docs/sequence_parallelism.qmd:57-60]().

Sources: [docs/nd_parallelism.qmd:44-45](), [docs/sequence_parallelism.qmd:56-60]()

---

## Expert Parallelism (EP) & The `expert_parallel` Plugin

Expert Parallelism shards Mixture-of-Experts (MoE) layers across ranks, ensuring each rank owns a subset (`num_experts / ep_size`) of the total experts [docs/nd_parallelism.qmd:46-49]().

### Backends
The `ExpertParallelPlugin` supports two dispatch backends [src/axolotl/integrations/expert_parallel/README.md:3-11]():
1. **`deep_ep`**: Utilizes DeepEP's fused NVSHMEM kernels. Requires NVLink (intranode) or RDMA (internode) and a dedicated build [src/axolotl/integrations/expert_parallel/README.md:9-9]().
2. **`torch`**: Uses standard `all_to_all_single` primitives over NCCL or Gloo. Compatible with any GPU topology (including PCIe-only setups) without custom binaries [src/axolotl/integrations/expert_parallel/README.md:10-10]().

```yaml
plugins:
  - axolotl.integrations.expert_parallel.ExpertParallelPlugin
expert_parallel_size: 2
expert_parallel_backend: torch
```
Sources: [src/axolotl/integrations/expert_parallel/README.md:1-17]()

### Chunked Dispatch & Checkpointing (`torch` Backend)
- **Chunked Dispatch**: Setting `expert_parallel_dispatch_chunks: N` splits tokens into $N$ pipelined chunks, overlapping communication (`all_to_all`) with expert GEMM compute [src/axolotl/integrations/expert_parallel/README.md:25-27]().
- **Checkpointing Policy**: To prevent desynchronization under activation checkpointing, router `topk` decisions are saved rather than recomputed [src/axolotl/integrations/expert_parallel/README.md:23-23]().

Sources: [src/axolotl/integrations/expert_parallel/README.md:21-29]()

---

## FSDP2 and Checkpoint Synchronization

When combining EP with FSDP2, state dict saving requires tracking expert ownership per parameter [src/axolotl/monkeypatch/accelerate/fsdp2_checkpoint.py:31-36]() to prevent duplicated or missing expert parameters across shards.

**Expert Ownership and Checkpoint Flow**
```mermaid
graph TD
    subgraph "Model_Inspection"
        MOD["Model Modules"] --> CHECK_WRAP["_is_param_wrapper"]
        CHECK_WRAP --> GET_OWNER["expert_ownership(model)"]
        GET_OWNER --> MAP_ID["Map Parameter ID to Local Offset & Total Experts"]
    end

    subgraph "Checkpoint_Gathering"
        MAP_ID --> FSDP_SAVE["FSDP2 Full State Dict Save"]
        FSDP_SAVE --> GATHER_TENSOR["_gather_tensor()"]
        GATHER_TENSOR --> RECON_EXPERT["Reconstruct Full Expert Weights (dim 0/1)"]
    end

    style GET_OWNER stroke-dasharray: 5 5
    style RECON_EXPERT stroke-dasharray: 5 5
```
Sources: [src/axolotl/monkeypatch/accelerate/fsdp2_checkpoint.py:31-63](), [src/axolotl/monkeypatch/accelerate/fsdp2_checkpoint.py:107-116]()

---

## Sources
- [docs/nd_parallelism.qmd]()
- [docs/sequence_parallelism.qmd]()
- [src/axolotl/integrations/expert_parallel/README.md]()
- [src/axolotl/integrations/context_parallel/plugin.py]()
- [src/axolotl/monkeypatch/accelerate/fsdp2_checkpoint.py]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.qmd](docs/cli.qmd)
- [examples/cloud/baseten.yaml](examples/cloud/baseten.yaml)
- [examples/cloud/modal.yaml](examples/cloud/modal.yaml)
- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/args.py](src/axolotl/cli/args.py)
- [src/axolotl/cli/cloud/__init__.py](src/axolotl/cli/cloud/__init__.py)
- [src/axolotl/cli/cloud/base.py](src/axolotl/cli/cloud/base.py)
- [src/axolotl/cli/cloud/baseten/__init__.py](src/axolotl/cli/cloud/baseten/__init__.py)
- [src/axolotl/cli/cloud/modal_.py](src/axolotl/cli/cloud/modal_.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/main.py](src/axolotl/cli/main.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [src/axolotl/integrations/lm_eval/README.md](src/axolotl/integrations/lm_eval/README.md)
- [src/axolotl/integrations/lm_eval/__init__.py](src/axolotl/integrations/lm_eval/__init__.py)
- [src/axolotl/integrations/lm_eval/args.py](src/axolotl/integrations/lm_eval/args.py)
- [src/axolotl/integrations/lm_eval/cli.py](src/axolotl/integrations/lm_eval/cli.py)
- [src/axolotl/utils/__init__.py](src/axolotl/utils/__init__.py)
- [tests/cli/test_cli_config_path.py](tests/cli/test_cli_config_path.py)

</details>



This page provides an overview of Axolotl's command-line interface (CLI), which serves as the primary entry point for configuring, training, fine-tuning, preprocessing datasets, evaluating, and serving large language models. The CLI abstracts complex distributed execution routines and configuration pipelines into clean, modular commands.

For detailed documentation on specific command groups, refer to the following child pages:
- [Train Command](#7.1) — Covers `axolotl train`, `do_train`, launcher configurations (`accelerate`, `torchrun`, `python`), hyperparameter sweeps, and cloud deployments via `--cloud`.
- [Preprocess Command](#7.2) — Covers `axolotl preprocess`, dataset tokenization, caching behavior, and `--debug` flags for inspecting tokenized samples.
- [Merge LoRA Command](#7.3) — Covers `axolotl merge-lora` for merging LoRA and QLoRA adapters back into base model weights.
- [Inference & Evaluation Commands](#7.4) — Covers interactive terminal inference, Gradio web UIs, `axolotl evaluate`, and `axolotl lm-eval` harnesses.
- [Checkpoint Merge & Export Commands](#7.5) — Covers `axolotl merge-sharded-fsdp-weights` for consolidating distributed checkpoints, plus model export utilities.
- [vLLM Serve & Quantize Commands](#7.6) — Covers `axolotl vllm-serve` for GRPO/EBFT inference servers and `axolotl quantize` for post-training quantization.

Sources: [src/axolotl/cli/main.py:41-65]()

## CLI Architecture Overview

The Axolotl CLI is built using the `click` library and structured around a plugin-aware command group (`PluginCommandGroup`) defined in `src/axolotl/cli/main.py` [src/axolotl/cli/main.py:57-58](). When invoked, it initializes runtime environment variables (such as `TOKENIZERS_PARALLELISM` and PyTorch CUDA allocator configurations) before dispatching execution to specialized subcommand modules [src/axolotl/cli/__init__.py:3-11](), [src/axolotl/cli/main.py:62-65]().

**CLI Command Mapping to Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User CLI Command"]
    end

    subgraph "Code Entity Space"
        Main["src/axolotl/cli/main.py:cli()"]
        TrainCmd["src/axolotl/cli/main.py:train()"]
        PreCmd["src/axolotl/cli/main.py:preprocess()"]
        DoTrain["src/axolotl/cli/train.py:do_train()"]
        DoPre["src/axolotl/cli/preprocess.py:do_preprocess()"]
        LoadCfg["src/axolotl/cli/config.py:load_cfg()"]
        TrainerArgs["src/axolotl/cli/args.py:TrainerCliArgs"]
    end

    User -->|"axolotl train"| Main
    User -->|"axolotl preprocess"| Main
    Main --> TrainCmd
    Main --> PreCmd
    TrainCmd --> LoadCfg
    TrainCmd --> TrainerArgs
    TrainCmd --> DoTrain
    PreCmd --> DoPre
```
Sources: [src/axolotl/cli/main.py:57-137](), [src/axolotl/cli/train.py:37-140](), [src/axolotl/cli/config.py:101-107]()

## Summary of Command Groups

Axolotl organizes its core workflows into distinct command groups, each mapped to specific backend modules and data structures:

| Command Group | Implementation Module | Primary Responsibilities |
|---------------|-----------------------|--------------------------|
| `train` | `axolotl.cli.train` | Orchestrates training pipelines, hyperparameter sweeps, and multi-node/multi-GPU launching [src/axolotl/cli/main.py:95-137]() |
| `preprocess` | `axolotl.cli.preprocess` | Tokenizes datasets and writes preprocessed files to `dataset_prepared_path` [src/axolotl/cli/main.py:67-93]() |
| `merge-lora` | `axolotl.cli.merge_lora` | Folds PEFT adapter weights into base model checkpoints [src/axolotl/cli/main.py:230-244]() |
| `inference` / `evaluate` | `axolotl.cli.inference`, `axolotl.cli.evaluate` | Provides interactive generation loops, Gradio web UIs, and evaluation metric logging [src/axolotl/cli/main.py:162-213]() |
| `vllm-serve` / `quantize` | `axolotl.cli.main` | Launches vLLM generation servers and handles model quantization [src/axolotl/cli/main.py:255-296]() |

For comprehensive command usage, options, and advanced workflows, see the dedicated child pages linked above.

Sources: [src/axolotl/cli/main.py:67-296](), [src/axolotl/cli/train.py:37-140]()

## Configuration Loading and Overrides

All CLI commands accept a path to a YAML configuration file (or a remote HTTPS URL) [src/axolotl/cli/main.py:43-55](), [src/axolotl/cli/config.py:96-107](). Configuration files are loaded and normalized via `load_cfg`, which resolves device settings, data types, and plugin extensions [src/axolotl/cli/config.py:101-107]().

The CLI also supports inline overrides for any configuration field. String arguments passed from the command line are automatically coerced to their appropriate Python types (boolean, integer, float, or `None`) via `_coerce_value` [src/axolotl/cli/config.py:35-88](). For multi-GPU commands, execution parameters intended for launchers like `torchrun` or `accelerate` can be passed cleanly after a double-dash (`--`) separator [src/axolotl/cli/main.py:135-136]().

Sources: [src/axolotl/cli/config.py:35-107](), [src/axolotl/cli/main.py:135-136]()

---

# Page: Train Command

# Train Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/nebius-serverless.qmd](docs/nebius-serverless.qmd)
- [docs/skypilot.qmd](docs/skypilot.qmd)
- [examples/cloud/nebius.yaml](examples/cloud/nebius.yaml)
- [examples/nebius-serverless/lora-1b.yml](examples/nebius-serverless/lora-1b.yml)
- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/cloud/registry.py](src/axolotl/cli/cloud/registry.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/cli/utils/sweeps.py](src/axolotl/cli/utils/sweeps.py)
- [src/axolotl/cli/utils/train.py](src/axolotl/cli/utils/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [src/axolotl/integrations/nebius/__init__.py](src/axolotl/integrations/nebius/__init__.py)
- [src/axolotl/integrations/nebius/args.py](src/axolotl/integrations/nebius/args.py)
- [src/axolotl/integrations/nebius/cloud.py](src/axolotl/integrations/nebius/cloud.py)
- [tests/cli/test_cli_base.py](tests/cli/test_cli_base.py)
- [tests/cli/test_cli_evaluate.py](tests/cli/test_cli_evaluate.py)
- [tests/cli/test_cli_preprocess.py](tests/cli/test_cli_preprocess.py)
- [tests/cli/test_cli_train.py](tests/cli/test_cli_train.py)

</details>



## Purpose and Scope

The `axolotl train` command is the primary CLI entry point for training language models. It orchestrates configuration loading, dataset preparation, plugin initialization, and execution of the training loop. This document covers the command-line interface, argument parsing, configuration processing, and the handoff to the core training pipeline.

For information about the core training pipeline that executes after the CLI setup, see [Training Orchestration](#3.1). For preprocessing datasets without training, see [Preprocess Command](#7.2). For other CLI commands, see [CLI Interface](#7).

Sources: [src/axolotl/cli/train.py:1-90]()

---

## Command Invocation

The train command is invoked from the command line using the `axolotl` entry point:

```bash
axolotl train path/to/config.yml [--option value]
```

The command accepts a path to a YAML configuration file and optional keyword arguments that override configuration values. It supports advanced features like hyperparameter sweeps, cloud deployment via `--cloud` (supporting providers like Nebius, Modal, and Baseten), and different execution launchers (`accelerate`, `torchrun`, `python`).

**Entry Point**: The command maps to the `train` function which handles launcher logic before calling the underlying training logic in `do_train` [src/axolotl/cli/train.py:37-90]().

Sources: [src/axolotl/cli/train.py:37-90](), [src/axolotl/cli/utils/train.py:109-132]()

---

## CLI Architecture

```mermaid
graph TB
    CLI["CLIEntry[axolotl train config.yml]"]
    MainCLI["do_cli()<br/>src/axolotl/cli/train.py:88"]
    
    SweepCheck{"Sweep Config?<br/>src/axolotl/cli/utils/train.py:69"}
    GenConfigs["generate_config_files()<br/>src/axolotl/cli/utils/train.py:69"]
    
    LaunchTrain["launch_training()<br/>src/axolotl/cli/utils/train.py:109"]
    
    subgraph Launchers
        Acc["_launch_accelerate_training<br/>src/axolotl/cli/utils/train.py:157"]
        Torch["_launch_torchrun_training<br/>src/axolotl/cli/utils/train.py:195"]
        Py["_launch_python_training<br/>src/axolotl/cli/utils/train.py:128"]
        Cloud["_launch_cloud_training<br/>src/axolotl/cli/utils/train.py:134"]
    end
    
    DoCli["do_cli()<br/>src/axolotl/cli/train.py:88"]
    DoTrain["do_train()<br/>src/axolotl/cli/train.py:37"]
    
    CLI --> MainCLI
    MainCLI --> SweepCheck
    SweepCheck -->|"Yes"| GenConfigs
    GenConfigs --> LaunchTrain
    SweepCheck -->|"No"| LaunchTrain
    
    LaunchTrain --> Acc
    LaunchTrain --> Torch
    LaunchTrain --> Py
    LaunchTrain --> Cloud
    
    Acc -. "execvpe -m axolotl.cli.train" .-> DoCli
    Torch -. "execvpe -m axolotl.cli.train" .-> DoCli
    Py --> DoCli
    
    DoCli --> DoTrain
```

**Title**: Train Command Execution Flow

The architecture uses a two-stage CLI. The first stage ([src/axolotl/cli/train.py]()) handles the environment (launchers like `accelerate` or `torchrun`), cloud orchestration, and configuration management (sweeps). The second stage ([src/axolotl/cli/train.py]()) runs inside the training process to perform actual model loading and training orchestration.

Sources: [src/axolotl/cli/train.py:37-141](), [src/axolotl/cli/utils/train.py:69-132]()

---

## Configuration Loading and Normalization

Configuration loading is a multi-step process that merges file-based settings with CLI overrides.

| Step | Function | Purpose |
|------|----------|---------|
| YAML Loading | `load_cfg` | Parses the YAML file into a `DictDefault` [src/axolotl/cli/train.py:107]() |
| CLI Parsing | `HfArgumentParser` | Parses `TrainerCliArgs` from the command line [src/axolotl/cli/train.py:109]() |
| Validation | `validate_config` | Validates the config against hardware capabilities [src/axolotl/cli/train.py:172]() |
| Normalization | `normalize_config` | Validates and fills default values, calculates batch sizes [src/axolotl/cli/train.py:166]() |
| DType Resolution | `resolve_dtype` | Determines precision (bf16/fp16/fp32) [src/axolotl/cli/train.py:168]() |
| Env Setup | `prepare_optim_env` | Configures optimizer-specific environment variables [src/axolotl/cli/train.py:167]() |

Sources: [src/axolotl/cli/train.py:107-176](), [src/axolotl/cli/config.py:1-32]()

---

## Main Training Orchestrator: do_train

The `do_train` function is the primary coordinator once the training process has started.

```mermaid
graph TD
    Entry["do_train()<br/>src/axolotl/cli/train.py:37"]
    Checks["check_accelerate_default_config()<br/>check_user_token()<br/>src/axolotl/cli/train.py:50-52"]
    
    Plugins["PluginManager.get_instance()<br/>src/axolotl/cli/train.py:69"]
    
    LoadDS{"Dataset Source?<br/>src/axolotl/cli/train.py:73-77"}
    PluginDS["plugin_manager.load_datasets<br/>src/axolotl/cli/train.py:70"]
    RLDS["load_preference_datasets()<br/>src/axolotl/cli/train.py:74"]
    SFTDS["load_datasets()<br/>src/axolotl/cli/train.py:76"]
    
    CoreTrain["train()<br/>src/axolotl/cli/train.py:79"]
    
    Cleanup["gc.collect()<br/>plugin_manager.post_train_unload()<br/>src/axolotl/cli/train.py:81-85"]
    
    Entry --> Checks
    Checks --> Plugins
    Plugins --> LoadDS
    LoadDS --> PluginDS
    LoadDS --> RLDS
    LoadDS --> SFTDS
    
    PluginDS --> CoreTrain
    RLDS --> CoreTrain
    SFTDS --> CoreTrain
    
    CoreTrain --> Cleanup
```

**Title**: do_train Internal Logic

Key responsibilities of `do_train`:
1. **Pre-flight Checks**: Validates the local environment and HuggingFace tokens [src/axolotl/cli/train.py:50-52]().
2. **Dataset Routing**: Priority is given to plugins, then RL/Preference datasets if `cfg.rl` is true, otherwise standard SFT datasets [src/axolotl/cli/train.py:68-77]().
3. **Execution**: Calls the core `train` function which returns the model, tokenizer, and trainer [src/axolotl/cli/train.py:79]().
4. **Memory Management**: Explicitly deletes heavy objects and calls `gc.collect()` to prevent OOM in multi-stage runs [src/axolotl/cli/train.py:80-85]().

Sources: [src/axolotl/cli/train.py:37-90]()

---

## Ray Distributed Training

Axolotl supports Ray Train for multi-node orchestration. When `use_ray: true` is detected in the config, `do_cli` shifts from local execution to `TorchTrainer`.

1. **Setup**: Configures `ScalingConfig` and `RunConfig` based on YAML settings [src/axolotl/cli/train.py:126-134]().
2. **Worker Function**: `ray_train_func` is executed on each worker. It re-initializes the environment because Ray serializes the configuration as a standard dict [src/axolotl/cli/train.py:143-151]().
3. **Re-normalization**: Workers call `validate_config`, `normalize_config`, and `resolve_dtype` locally to ensure hardware-specific settings are correct for the worker node [src/axolotl/cli/train.py:166-176]().
4. **Accelerator**: An `Accelerator` instance is created before model instantiation to manage distributed state [src/axolotl/cli/train.py:164]().

Sources: [src/axolotl/cli/train.py:113-194]()

---

## Cloud Deployment via --cloud

Axolotl supports cloud execution via the `--cloud` flag, allowing seamless submission to managed cloud providers such as Nebius, Modal, and Baseten.

1. **Cloud Registry**: Cloud launchers are discovered via entry points in `axolotl.cloud_providers` or built-in providers defined in [src/axolotl/cli/cloud/registry.py:14-18](). `load_cloud_provider` resolves the requested provider class [src/axolotl/cli/cloud/registry.py:21-77]().
2. **Cloud Orchestration**: When `--cloud` is passed, `launch_training` delegates to `_launch_cloud_training` [src/axolotl/cli/utils/train.py:120](), which invokes `do_cli_train` with the specified provider config and launcher [src/axolotl/cli/utils/train.py:134-154]().
3. **Provider Execution**: Cloud handlers package the configuration, training script, and launcher args to run remotely on provisioned GPU instances (e.g., Nebius Serverless Jobs [docs/nebius-serverless.qmd:6-10]() or SkyPilot clusters [docs/skypilot.qmd:6-10]()).

Sources: [src/axolotl/cli/utils/train.py:120-154](), [src/axolotl/cli/cloud/registry.py:1-77](), [docs/nebius-serverless.qmd:1-175]()

---

## Launcher Logic and Hyperparameter Sweeps

The CLI provides built-in support for launching across multiple GPUs and running experiments.

### Hyperparameter Sweeps
If a `--sweep` file is provided, `generate_config_files` creates temporary YAML files for every permutation of the sweep parameters [src/axolotl/cli/utils/train.py:69-107](). Each configuration is then executed sequentially via `launch_training` [src/axolotl/cli/utils/train.py:109-132]().

### Launchers
Axolotl supports three primary launchers:
- **accelerate**: Uses `accelerate launch` with support for custom config files and process counts [src/axolotl/cli/utils/train.py:157-193]().
- **torchrun**: Uses `torchrun` with automatic RDZV (Rendezvous) argument generation for distributed coordination [src/axolotl/cli/utils/train.py:195-212]().
- **python**: Runs the training script directly in the current process, useful for debugging or Ray workers [src/axolotl/cli/utils/train.py:128]().

Sources: [src/axolotl/cli/utils/train.py:46-212]()

---

## Comparison with Preprocess Command

The `preprocess` command shares dataset loading logic but terminates before model instantiation.

| Feature | Train Command | Preprocess Command |
|------|----------|---------|
| **Primary CLI** | `axolotl train` [src/axolotl/cli/train.py:37]() | `axolotl preprocess` [src/axolotl/cli/preprocess.py:29]() |
| **Logic Entry** | `do_train` [src/axolotl/cli/train.py:37]() | `do_preprocess` [src/axolotl/cli/preprocess.py:29]() |
| **Dataset Prep** | Prepares and trains [src/axolotl/cli/train.py:79]() | Prepares and caches only [src/axolotl/cli/preprocess.py:67-75]() |
| **Cloud Support** | Supported via `--cloud` [src/axolotl/cli/utils/train.py:120]() | Supported |

Sources: [src/axolotl/cli/train.py:37-90](), [src/axolotl/cli/preprocess.py:29-75]()

---

# Page: Preprocess Command

# Preprocess Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/common/datasets.py](src/axolotl/common/datasets.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [src/axolotl/prompt_strategies/pretrain.py](src/axolotl/prompt_strategies/pretrain.py)
- [src/axolotl/utils/data/rl.py](src/axolotl/utils/data/rl.py)
- [src/axolotl/utils/data/sft.py](src/axolotl/utils/data/sft.py)
- [src/axolotl/utils/data/shared.py](src/axolotl/utils/data/shared.py)
- [src/axolotl/utils/data/utils.py](src/axolotl/utils/data/utils.py)
- [src/axolotl/utils/distributed.py](src/axolotl/utils/distributed.py)
- [src/axolotl/utils/samplers/__init__.py](src/axolotl/utils/samplers/__init__.py)
- [src/axolotl/utils/samplers/utils.py](src/axolotl/utils/samplers/utils.py)
- [tests/fixtures/alpaca/alpaca.json](tests/fixtures/alpaca/alpaca.json)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_datasets.py](tests/test_datasets.py)
- [tests/test_exact_deduplication.py](tests/test_exact_deduplication.py)
- [tests/test_packed_dataset.py](tests/test_packed_dataset.py)
- [tests/utils/data/test_rl.py](tests/utils/data/test_rl.py)
- [tests/utils/data/test_utils.py](tests/utils/data/test_utils.py)

</details>



## Purpose and Scope

The `axolotl preprocess` command prepares and caches datasets for training without executing the training loop itself. This command tokenizes raw data, applies prompt strategies, performs data quality checks (such as length filtering), and saves the processed dataset to disk. By preprocessing datasets ahead of time, training iterations can start faster by skipping the data preparation pipeline and leveraging cached Arrow files.

For information about executing training with preprocessed data, see [Train Command](7.1). For the underlying data preparation pipeline mechanics, see [Dataset Preparation](3.3).

Sources: [src/axolotl/cli/preprocess.py:29-36](), [src/axolotl/cli/preprocess.py:99-120]()

## Command Syntax

The preprocess command is invoked via the CLI with the following syntax:

```bash
axolotl preprocess <config_file> [--download] [options]
```

**Arguments:**
- `config`: Path to YAML configuration file [src/axolotl/cli/preprocess.py:100]().
- `--cloud`: Path to a cloud accelerator configuration file for remote preprocessing [src/axolotl/cli/train.py:120-121]().
- `**kwargs`: Override configuration values via command-line arguments (e.g., `--dataset_prepared_path=./my_cache`) [src/axolotl/cli/preprocess.py:101]().

Sources: [src/axolotl/cli/preprocess.py:99-124](), [src/axolotl/cli/args.py:8-26]()

## CLI Arguments

The `PreprocessCliArgs` dataclass defines preprocessing-specific arguments:

| Argument | Type | Description |
|----------|------|-------------|
| `download` | `bool` | Download model weights after preprocessing completes (default: `True`) [src/axolotl/cli/args.py:15]() |
| `iterable` | `bool` | **Deprecated** - No longer supported in the preprocess CLI [src/axolotl/cli/preprocess.py:40-47]() |
| `debug` | `bool` | Enable debug logging for inspecting tokenized samples [src/axolotl/cli/args.py:17]() |
| `prompter` | `str` | Optional prompter class name to use [src/axolotl/cli/args.py:18]() |

The `--iterable` argument is no longer supported. For training with streaming data, users should set `streaming: true` in the YAML configuration or use the `--streaming` flag with `axolotl train` [src/axolotl/cli/preprocess.py:40-47]().

Sources: [src/axolotl/cli/args.py:8-26](), [src/axolotl/cli/preprocess.py:40-47]()

## Execution Flow

The following diagram illustrates the internal logic of the `do_preprocess` function and its interactions with the configuration and dataset loading systems.

### Preprocess Execution Flow
```mermaid
flowchart TD
    START["do_cli"] --> ENV["Set AXOLOTL_IS_PREPROCESS"]
    ENV --> LOAD["load_cfg"]
    LOAD --> DO_PREP["do_preprocess"]
    
    DO_PREP --> CHECK_ACC["check_accelerate_default_config"]
    CHECK_ACC --> CHECK_TOKEN["check_user_token"]
    
    CHECK_TOKEN --> CHECK_ITER{"iterable"}
    CHECK_ITER -->|Yes| ERR_ITER["LOG.error"]
    
    CHECK_ITER -->|No| CHECK_SKIP{"skip_prepare_dataset"}
    CHECK_SKIP -->|Yes| ERR_SKIP["LOG.error"]
    
    CHECK_SKIP -->|No| CHECK_PATH{"dataset_prepared_path"}
    CHECK_PATH -->|No| SET_DEFAULT["DEFAULT_DATASET_PREPARED_PATH"]
    SET_DEFAULT --> DISABLE_CACHE
    CHECK_PATH -->|Yes| DISABLE_CACHE["disable_datasets_caching"]
    
    DISABLE_CACHE --> PLUGIN_MGR["PluginManager.load_datasets"]
    
    PLUGIN_MGR -->|No datasets| CHECK_RL{"cfg.rl"}
    
    CHECK_RL -->|Yes| LOAD_PREF["load_preference_datasets"]
    CHECK_RL -->|No| LOAD_SFT["load_datasets"]
    
    LOAD_PREF --> COMPLETE
    LOAD_SFT --> COMPLETE
    
    COMPLETE["Dataset preprocessing complete"]
    
    COMPLETE --> DOWNLOAD_CHECK{"download"}
    DOWNLOAD_CHECK -->|Yes| DOWNLOAD["AutoModelForCausalLM.from_pretrained"]
    DOWNLOAD_CHECK -->|No| SUCCESS
    
    DOWNLOAD --> SUCCESS["LOG.info"]
```

**Execution Flow Description:**

The preprocessing flow begins with `do_cli()` setting the `AXOLOTL_IS_PREPROCESS` environment variable [src/axolotl/cli/preprocess.py:111](). This flag informs the underlying dataset preparation functions to focus on tokenization and serialization rather than training-specific calculations.

1. **Environment Checks**: Validates accelerate configuration and Hugging Face token [src/axolotl/cli/preprocess.py:37-38]().
2. **Configuration Validation**: Rejects incompatible settings such as `skip_prepare_dataset` or `pretraining_dataset` [src/axolotl/cli/preprocess.py:49-55]().
3. **Path Configuration**: Sets `dataset_prepared_path` to `DEFAULT_DATASET_PREPARED_PATH` if not specified in the YAML [src/axolotl/cli/preprocess.py:57-65]().
4. **Dataset Loading**: Attempts plugin-based loading first [src/axolotl/cli/preprocess.py:68-70](). If no plugin handles the data, it falls back to `load_preference_datasets` for RL tasks [src/axolotl/cli/preprocess.py:71-72]() or `load_datasets` for SFT [src/axolotl/cli/preprocess.py:73-74]().
5. **Caching Behavior**: The operation occurs within a `disable_datasets_caching()` context manager [src/axolotl/cli/preprocess.py:67](). This ensures that standard Hugging Face datasets caches are bypassed in favor of Axolotl's explicit `dataset_prepared_path` [src/axolotl/utils/trainer.py:92-99]().
6. **Optional Download**: If `--download` is set, it attempts to download model weights using `init_empty_weights` to avoid VRAM allocation while ensuring the model is cached locally [src/axolotl/cli/preprocess.py:76-90]().

Sources: [src/axolotl/cli/preprocess.py:29-120](), [src/axolotl/common/datasets.py:1-20](), [src/axolotl/utils/trainer.py:92-99]()

## Preprocessing vs Training Comparison

The logic for dataset preparation is shared between the `preprocess` and `train` commands, but the execution context and final outcomes differ.

### Data Flow Comparison
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        RAW["RawJsonData"]
        PROMPT["PromptStrategy"]
    end

    subgraph "CodeEntitySpace"
        P_CLI["do_cli"]
        P_SFT["load_datasets"]
        P_RL["load_preference_datasets"]
        P_MGR["PluginManager"]
    end

    subgraph "OutputSpace"
        CACHE["dataset_prepared_path"]
    end

    RAW --> P_CLI
    PROMPT --> P_SFT
    P_CLI --> P_MGR
    P_MGR --> P_SFT
    P_MGR --> P_RL
    P_SFT --> CACHE
    P_RL --> CACHE
```

| Aspect | Preprocess Command | Train Command |
|--------|-------------------|---------------|
| **Entry Point** | `do_preprocess` [src/axolotl/cli/preprocess.py:29]() | `do_train` [src/axolotl/cli/train.py:37]() |
| **Env Var** | `AXOLOTL_IS_PREPROCESS=1` [src/axolotl/cli/preprocess.py:111]() | Not set |
| **Loading Context** | `disable_datasets_caching()` [src/axolotl/cli/preprocess.py:67]() | Standard caching behavior |
| **Model Interaction** | `init_empty_weights` (optional) [src/axolotl/cli/preprocess.py:82]() | Full model load + Trainer setup [src/axolotl/train.py:54-121]() |

Sources: [src/axolotl/cli/preprocess.py:27-120](), [src/axolotl/cli/train.py:37-79](), [src/axolotl/train.py:54-121]()

## Debugging Tokenization

The `--debug` flag is used to inspect the results of tokenization [src/axolotl/cli/args.py:17](). When enabled, Axolotl logs detailed information about the tokenized samples, allowing developers to verify:

1. **Prompt Formatting**: Ensuring the prompt strategy (e.g., `alpaca`, `sharegpt`) is applied correctly to the raw text.
2. **Label Masking**: Verifying that labels are correctly masked (e.g., using `IGNORE_TOKEN_ID`) for non-trainable parts of the sequence.
3. **Special Tokens**: Checking if `bos_token`, `eos_token`, and any custom tokens are placed correctly in the `input_ids`.

The `filter_sequences_by_length` function is often invoked during this stage to drop samples that are too short or exceed the `sequence_len` [src/axolotl/utils/trainer.py:210-216]().

Sources: [src/axolotl/cli/args.py:17](), [src/axolotl/cli/preprocess.py:35](), [src/axolotl/utils/trainer.py:210-216]()

---

# Page: Merge LoRA Command

# Merge Cure / Merge LoRA Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/lora.qmd](docs/lora.qmd)
- [src/axolotl/cli/merge_lora.py](src/axolotl/cli/merge_lora.py)
- [src/axolotl/cli/utils/lora_merge.py](src/axolotl/cli/utils/lora_merge.py)
- [src/axolotl/loaders/adapter.py](src/axolotl/loaders/adapter.py)
- [src/axolotl/utils/schemas/peft.py](src/axolotl/utils/schemas/peft.py)
- [tests/utils/lora/test_merge_lora.py](tests/utils/lora/test_merge_lora.py)
- [tests/utils/schemas/validation/test_config_validators.py](tests/utils/schemas/validation/test_config_validators.py)

</details>



## Purpose and Scope

The `axolotl merge-lora` command merges trained LoRA (Low-Rank Adaptation) adapters into their base model, producing a single unified model directory. This eliminates the need to load adapters separately during inference and improves serving performance. Axolotl supports both a standard legacy merge and a memory-efficient sharded merge specifically designed for large models, QLoRA training dynamics, and staged NF4 quantization.

**Sources:** [src/axolotl/cli/merge_lora.py:1-29]()

---

## Overview

The `merge-lora` command consolidates PEFT adapter weights back into the base model's weight matrices. It supports standard LoRA, RSLoRA, and DoRA [src/axolotl/cli/merge_lora.py:124-127](). 

Axolotl implements two primary execution paths governed by `merge_method` [src/axolotl/cli/merge_lora.py:37-55]():
1. **Memory-Efficient (`_do_merge_lora_efficient`)**: Uses `merge_lora_sharded_efficient` to process model shards iteratively without loading the full model into VRAM [src/axolotl/cli/merge_lora.py:53-54](), [src/axolotl/cli/merge_lora.py:170-173]().
2. **Legacy (`_do_merge_lora_legacy`)**: Loads the full model and tokenizer into memory via `load_model_and_tokenizer` and invokes PEFT's `merge_and_unload()` [src/axolotl/cli/merge_lora.py:57-66]().

**Sources:** [src/axolotl/cli/merge_lora.py:37-66](), [src/axolotl/cli/merge_lora.py:170-173]()

---

## Command Usage

### Basic Invocation
```bash
axolotl merge-lora config.yml
```

### Configuration Parameters
The command reads from the standard Axolotl YAML configuration:

| Parameter | Description |
|-----------|-------------|
| `base_model` | Path or Hugging Face ID of the base model [src/axolotl/cli/merge_lora.py:171-171](). |
| `lora_model_dir` | Directory containing the trained adapter weights (`adapter_model.safetensors`, `adapter_config.json`) [src/axolotl/cli/merge_lora.py:172-172](). |
| `merge_method` | Strategy to use: `memory_efficient` (default) or `legacy` [src/axolotl/cli/merge_lora.py:37-42](). |
| `output_dir` | Destination parent directory; merged model is saved to `<output_dir>/merged` [src/axolotl/cli/merge_lora.py:130-130](). |

**Sources:** [src/axolotl/cli/merge_lora.py:37-42](), [src/axolotl/cli/merge_lora.py:130-130](), [src/axolotl/cli/merge_lora.py:170-173]()

---

## Execution Flow

### High-Level Merge Dispatch Flow
The CLI entry point `do_merge_lora` inspects model support overrides (e.g., via `get_model_support().resolve_lora_merge_method`) and checks for incompatible configurations like `adapter: mixlora`, which raises a `NotImplementedError` [src/axolotl/cli/merge_lora.py:30-42]().

```mermaid
sequenceDiagram
    title "Merge LoRA Execution Flow"
    participant User as "User"
    participant CLI as "do_merge_lora()"
    participant Support as "get_model_support()"
    participant Eff as "_do_merge_lora_efficient()"
    participant Leg as "_do_merge_lora_legacy()"
    participant ShardMerge as "merge_lora_sharded_efficient()"

    User->>CLI: "axolotl merge-lora config.yml"
    CLI->>CLI: "Check adapter != mixlora"
    CLI->>Support: "resolve_lora_merge_method(cfg)"
    Support-->>CLI: "merge_method ('memory_efficient' or 'legacy')"
    
    alt merge_method == "legacy"
        CLI->>Leg: "_do_merge_lora_legacy(cfg)"
        Note over Leg: "Loads full model into memory via load_model_and_tokenizer()"
    else merge_method == "memory_efficient"
        CLI->>Eff: "_do_merge_lora_efficient(cfg)"
        Eff->>ShardMerge: "merge_lora_sharded_efficient(...)"
        Note over ShardMerge: "Shard-by-shard processing without full model load"
    end
```

**Sources:** [src/axolotl/cli/merge_lora.py:30-55]()

---

## Memory-Efficient vs. Legacy Merging

### Memory-Efficient Merge (`_do_merge_lora_efficient`)
- **Shard-by-shard processing**: Iterates through base weight shards without fully instantiating the model graph [src/axolotl/cli/merge_lora.py:119-122]().
- **QLoRA & Staged NF4 Support**: Detects `load_in_4bit`, `_original_load_in_4bit`, or `torchao` NF4 backends to correctly reconstruct quantized base weights [src/axolotl/cli/utils/lora_merge.py:1-12](), [src/axolotl/cli/merge_lora.py:137-168]().
- **Supported Adapters**: Standard LoRA, RSLoRA, and DoRA [src/axolotl/cli/merge_lora.py:124-125](). Unsupported dynamic structures like AdaLoRA or VeRA require the legacy method (unless blocked by staged NF4 constraints) [src/axolotl/cli/merge_lora.py:43-49](), [src/axolotl/cli/merge_lora.py:124-127]().

### Legacy Merge (`_do_merge_lora_legacy`)
- **Full Model Instantiation**: Calls `load_model_and_tokenizer(cfg=cfg)` to load weights into RAM/VRAM [src/axolotl/cli/merge_lora.py:63-63]().
- **PEFT Unload**: Invokes `model.merge_and_unload(progressbar=True)` [src/axolotl/cli/merge_lora.py:66-66]().
- **Remote Code Copying**: Automatically copies custom architecture `.py` files from `base_model` directory using `_copy_remote_code_files` [src/axolotl/cli/merge_lora.py:83-90](), [src/axolotl/cli/merge_lora.py:105-117]().

**Sources:** [src/axolotl/cli/merge_lora.py:43-127](), [src/axolotl/cli/merge_lora.py:137-173]()

---

## Implementation Details and Code Architecture

The merge subsystem bridges CLI commands, model support registries, and utility functions.

```mermaid
graph TD
    subgraph "CLI Space"
        CLI_DO["do_merge_lora()"]
        LEGACY_FUNC["_do_merge_lora_legacy()"]
        EFF_FUNC["_do_merge_lora_efficient()"]
    end

    subgraph "Support and Plugins"
        MODEL_SUPP["get_model_support()"]
        PLUGIN_MGR["PluginManager.get_instance()"]
    end

    subgraph "Merge Utilities"
        SHARD_EFF["merge_lora_sharded_efficient()"]
        COPY_FILES["_copy_remote_code_files()"]
    end

    CLI_DO --> MODEL_SUPP
    CLI_DO -->|legacy| LEGACY_FUNC
    CLI_DO -->|memory_efficient| EFF_FUNC
    
    LEGACY_FUNC --> COPY_FILES
    LEGACY_FUNC --> PLUGIN_MGR
    
    EFF_FUNC --> SHARD_EFF
    SHARD_EFF --> PLUGIN_MGR
```

### Plugin Integration Hooks
Both merging paths invoke plugin life-cycle hooks upon completion. Specifically, `PluginManager.get_instance().post_lora_merge(cfg, adapter_path, output_path)` is executed on rank 0 to allow custom integrations to process the resulting merged directory [src/axolotl/cli/merge_lora.py:98-102](), [tests/utils/lora/test_merge_lora.py:53-108]().

**Sources:** [src/axolotl/cli/merge_lora.py:98-102](), [tests/utils/lora/test_merge_lora.py:53-108]()

---

## Output Structure

Upon successful merge, Axolotl writes the consolidated artifact to `<output_dir>/merged`:
- **Model weights**: Saved in Safetensors format (`save_safetensors: true`) [src/axolotl/cli/merge_lora.py:130-131]().
- **Tokenizer & Jinja Files**: Serializes vocabulary and chat template configurations [src/axolotl/cli/merge_lora.py:91-94]().
- **Multimodal Processor**: Preserves multimodal processor configs if applicable [src/axolotl/cli/merge_lora.py:96-97]().
- **Remote Code**: Replicates any custom model implementation scripts from the source path [src/axolotl/cli/merge_lora.py:83-90]().

**Sources:** [src/axolotl/cli/merge_lora.py:77-103]()

---

# Page: Inference & Evaluation Commands

# Inference & Evaluation Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cli.qmd](docs/cli.qmd)
- [docs/getting-started.qmd](docs/getting-started.qmd)
- [docs/inference.qmd](docs/inference.qmd)
- [examples/cloud/baseten.yaml](examples/cloud/baseten.yaml)
- [examples/cloud/modal.yaml](examples/cloud/modal.yaml)
- [src/axolotl/cli/args.py](src/axolotl/cli/args.py)
- [src/axolotl/cli/chat.py](src/axolotl/cli/chat.py)
- [src/axolotl/cli/cloud/__init__.py](src/axolotl/cli/cloud/__init__.py)
- [src/axolotl/cli/cloud/base.py](src/axolotl/cli/cloud/base.py)
- [src/axolotl/cli/cloud/baseten/__init__.py](src/axolotl/cli/cloud/baseten/__init__.py)
- [src/axolotl/cli/cloud/modal_.py](src/axolotl/cli/cloud/modal_.py)
- [src/axolotl/cli/evaluate.py](src/axolotl/cli/evaluate.py)
- [src/axolotl/cli/main.py](src/axolotl/cli/main.py)
- [src/axolotl/evaluate.py](src/axolotl/evaluate.py)
- [src/axolotl/integrations/lm_eval/README.md](src/axolotl/integrations/lm_eval/README.md)
- [src/axolotl/integrations/lm_eval/__init__.py](src/axolotl/integrations/lm_eval/__init__.py)
- [src/axolotl/integrations/lm_eval/args.py](src/axolotl/integrations/lm_eval/args.py)
- [src/axolotl/integrations/lm_eval/cli.py](src/axolotl/integrations/lm_eval/cli.py)
- [src/axolotl/utils/__init__.py](src/axolotl/utils/__init__.py)
- [tests/cli/test_chat_repl.py](tests/cli/test_chat_repl.py)
- [tests/cli/test_cli_config_path.py](tests/cli/test_cli_config_path.py)
- [tests/e2e/test_evaluate.py](tests/e2e/test_evaluate.py)

</details>



This page covers Axolotl's command-line interface and integration modules for model interaction, evaluation, and benchmarking. These components include `axolotl inference` for CLI, interactive chat REPL, and Gradio web UIs, `axolotl evaluate` for loss and perplexity computation, and the `axolotl lm-eval` integration for standard benchmarks via `lm-evaluation-harness`.

---

## 1. Inference Command & Interactive REPL

The `axolotl inference` command provides interactive inference capabilities for trained models. It loads a model from configuration and runs an interactive loop where users can submit prompts and receive generated completions. It supports command-line interface (CLI) streaming, multi-turn chat sessions with slash commands, Gradio-based web UIs, and diffusion model denoising [docs/cli.qmd:138-161](), [docs/inference.qmd:38-109]().

### Purpose and Scope

| Execution Mode | Description |
|----------------|-------------|
| **CLI Mode** | Single-turn or stream-based prompt evaluation via `transformers.TextStreamer` [src/axolotl/cli/inference.py:148-153](). |
| **Interactive Chat (`--chat`)** | Multi-turn conversational REPL with session management, chat template re-application, and special tokens handling [docs/inference.qmd:38-95](). |
| **Gradio Web UI (`--gradio`)** | Browser-based interface using `transformers.TextIteratorStreamer` running in a worker thread [src/axolotl/cli/inference.py:262-271](). |
| **Diffusion Mode** | Denoising masked completion blocks for native diffusion language models [docs/inference.qmd:96-103](). |

**Sources:** [src/axolotl/cli/main.py:201-212](), [docs/cli.qmd:138-156](), [docs/inference.qmd:38-103]()

### Architecture and Data Flow

The inference command resolves the model and tokenizer via `setup_model_and_tokenizer` with `inference=True` [src/axolotl/evaluate.py:81](), routing execution depending on CLI flags.

```mermaid
graph TD
    CLI["cli() [src/axolotl/cli/main.py]"] -->|inference cmd| DO_INF["axolotl.cli.inference.do_inference()"]
    DO_INF --> LOAD["setup_model_and_tokenizer() [src/axolotl/train.py]"]
    DO_INF --> CHAT_CHK{"--chat?"}
    CHAT_CHK -->|yes| CHAT["axolotl.cli.chat.do_chat() [src/axolotl/cli/chat.py]"]
    CHAT_CHK -->|no| STREAM["transformers.TextStreamer"]
    DO_INF --> GRAD_CHK{"--gradio?"}
    GRAD_CHK -->|yes| GRAD["axolotl.cli.inference.do_inference_gradio()"]
```

**Sources:** [src/axolotl/cli/main.py:201-215](), [src/axolotl/cli/inference.py:47-61]()

### Interactive Chat REPL Features

When running with `--chat`, Axolotl starts an interactive REPL supporting slash commands and state management:
*   **Slash Commands**: `/help`, `/new` (or `/clear`), `/system`, `/set`, `/status`, `/history`, `/retry`, `/undo`, `/save`, and `/quit` [docs/inference.qmd:51-62]().
*   **Thinking Models**: Streamlines `` blocks into collapsible UI elements and parses response tokens correctly [docs/inference.qmd:72-90]().
*   **Diffusion Chat**: Appends masked blocks to conversation histories and executes iterative denoising steps [docs/inference.qmd:96-103]().

**Sources:** [docs/inference.qmd:38-109]()

---

## 2. Evaluate Command

The `axolotl evaluate` command calculates model metrics (such as loss and perplexity) on hold-out validation datasets or training sets specified in the YAML configuration [src/axolotl/evaluate.py:68-78]().

### Execution Flow & Pipeline

The command initializes distributed states, loads datasets using `load_datasets` or `load_preference_datasets`, sets up the HuggingFace `Trainer`, and evaluates the model across splits [src/axolotl/cli/evaluate.py:21-41]().

```mermaid
graph TD
    CMD["axolotl evaluate [src/axolotl/cli/main.py]"] --> EVAL_CLI["do_evaluate() [src/axolotl/cli/evaluate.py]"]
    EVAL_CLI --> LOAD_DS["load_datasets() / load_preference_datasets() [src/axolotl/common/datasets.py]"]
    EVAL_CLI --> EVAL_FN["evaluate() [src/axolotl/evaluate.py]"]
    EVAL_FN --> SETUP_TR["setup_trainer() [src/axolotl/utils/trainer.py]"]
    EVAL_FN --> EVAL_DS["evaluate_dataset() [src/axolotl/evaluate.py]"]
    EVAL_DS --> HF_EVAL["trainer.evaluate() [transformers.trainer.Trainer]"]
    EVAL_DS --> CSV["eval_summary.csv [src/axolotl/evaluate.py]"]
```

**Sources:** [src/axolotl/cli/main.py:162-200](), [src/axolotl/cli/evaluate.py:21-41](), [src/axolotl/evaluate.py:68-151]()

### Key Functions and Modules

*   **`evaluate_dataset`**: Wraps `trainer.evaluate()`, optionally enclosing evaluation within `torch.backends.cuda.sdp_kernel` when `flash_optimum` is active [src/axolotl/evaluate.py:30-64]().
*   **Result Export**: Aggregates metric dictionaries and writes summaries to `eval_summary.csv` inside `output_dir` [src/axolotl/evaluate.py:111-144]().

**Sources:** [src/axolotl/evaluate.py:30-64](), [src/axolotl/evaluate.py:111-144]()

---

## 3. LM Evaluation Harness Integration

Axolotl integrates with EleutherAI's `lm-evaluation-harness` via the `LMEvalPlugin` and `axolotl lm-eval` command [src/axolotl/integrations/lm_eval/__init__.py:13-37](), [docs/cli.qmd:211-234]().

### Standalone and Post-Training Evaluation

Users can manually invoke the evaluation harness via CLI or configure automatic post-training execution by adding `axolotl.integrations.lm_eval.LMEvalPlugin` to the `plugins` configuration parameter [src/axolotl/integrations/lm_eval/__init__.py:21-22]().

```mermaid
graph LR
    TRAIN["axolotl train"] --> LOOP["Training Loop"]
    LOOP --> SAVE["Save Model"]
    SAVE --> PLUGIN_HOOK["LMEvalPlugin.post_train_unload() [src/axolotl/integrations/lm_eval/__init__.py]"]
    PLUGIN_HOOK --> BUILD_CMD["build_lm_eval_command() [src/axolotl/integrations/lm_eval/cli.py]"]
    BUILD_CMD --> RUN["subprocess.run('lm_eval')"]
```

**Sources:** [src/axolotl/integrations/lm_eval/__init__.py:13-37](), [docs/cli.qmd:206-228]()

### Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `lm_eval_tasks` | List of benchmark task identifiers (e.g., `arc_challenge`, `hellaswag`) [docs/cli.qmd:226-228](). |
| `lm_eval_model` | Model path or HuggingFace Hub repository string [docs/cli.qmd:223](). |
| `lm_eval_batch_size` | Evaluation batch size [docs/cli.qmd:229](). |
| `lm_eval_post_train` | Boolean flag to trigger automated evaluation upon training completion [src/axolotl/integrations/lm_eval/__init__.py:21-22](). |

**Sources:** [docs/cli.qmd:215-233](), [src/axolotl/integrations/lm_eval/__init__.py:21-37]()

---

## 4. Specialized Commands

*   **Delinearize Llama 4 (`axolotl delinearize-llama4`)**: Converts linearized Llama 4 architectures back into standard HuggingFace layout for interoperability [docs/cli.qmd:235-244]().
*   **vLLM Serving (`axolotl vllm-serve`)**: Spins up a vLLM server instance configured via `VllmServeCliArgs`, used for high-throughput generation and GRPO/EBFT reward rollouts [src/axolotl/cli/main.py:18](), [src/axolotl/cli/args.py:40-107]().
*   **Quantize Command (`axolotl quantize`)**: Performs post-training quantization using parameter mappings defined in `QuantizeCliArgs` [src/axolotl/cli/main.py:16](), [src/axolotl/cli/args.py:109-120]().

**Sources:** [src/axolotl/cli/main.py:11-19](), [src/axolotl/cli/args.py:40-120](), [docs/cli.qmd:235-249]()

---

# Page: Checkpoint Merge & Export Commands

# Checkpoint Merge & Export Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/export.qmd](docs/export.qmd)
- [docs/faq.qmd](docs/faq.qmd)
- [examples/ministral/README.md](examples/ministral/README.md)
- [examples/ministral3/think/ministral3-3b-think-qlora.yaml](examples/ministral3/think/ministral3-3b-think-qlora.yaml)
- [examples/ministral3/vision/ministral3-3b-vision-qlora.yml](examples/ministral3/vision/ministral3-3b-vision-qlora.yml)
- [examples/mistral-small/README.md](examples/mistral-small/README.md)
- [src/axolotl/cli/export.py](src/axolotl/cli/export.py)
- [src/axolotl/cli/merge_sharded_fsdp_weights.py](src/axolotl/cli/merge_sharded_fsdp_weights.py)
- [src/axolotl/kernels/utils.py](src/axolotl/kernels/utils.py)
- [src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py](src/axolotl/monkeypatch/gradient_checkpointing/offload_cpu.py)
- [src/axolotl/monkeypatch/gradient_checkpointing/offload_disk.py](src/axolotl/monkeypatch/gradient_checkpointing/offload_disk.py)
- [src/axolotl/utils/gguf.py](src/axolotl/utils/gguf.py)
- [tests/monkeypatch/test_offload_amp_device_type.py](tests/monkeypatch/test_offload_amp_device_type.py)
- [tests/utils/schemas/validation/test_lora_kernels_auto_enable.py](tests/utils/schemas/validation/test_lora_kernels_auto_enable.py)

</details>



## Purpose and Scope

This document describes Axolotl's checkpoint post-processing and export commands: `axolotl merge-sharded-fsdp-weights`, which consolidates distributed Fully Sharded Data Parallel (FSDP) checkpoint files into a single merged model checkpoint [src/axolotl/cli/merge_sharded_fsdp_weights.py:1-2](), and `axolotl export`, which converts trained HuggingFace checkpoints into the GGUF deployment format via a local `llama.cpp` checkout [src/axolotl/cli/export.py:1-2](), [src/axolotl/utils/gguf.py:1-2](). 

Consolidating FSDP shards or converting models to GGUF is necessary for standard inference, evaluation, deployment on runtimes like `llama.cpp`, Ollama, or LM Studio, or uploading models to the Hugging Face Hub.

For information about FSDP training setup, see [FSDP Setup](). For merging LoRA adapters into base models, see [Merge LoRA Command](). For general training workflows, see [Training Pipeline]().

Sources: [src/axolotl/cli/merge_sharded_fsdp_weights.py:1-2](), [src/axolotl/cli/export.py:1-2](), [src/axolotl/utils/gguf.py:1-2]()

---

## FSDP Sharded Checkpoint Consolidation

When training models with FSDP using the `SHARDED_STATE_DICT` save strategy, PyTorch distributes model weights across multiple checkpoint files to enable efficient distributed checkpointing. The `merge-sharded-fsdp-weights` command reconstructs the complete model state dictionary from these sharded files and saves it in a standard format compatible with HuggingFace's model loading infrastructure.

The command performs the following operations:
1. Locates the FSDP checkpoint directory (typically `pytorch_model_fsdp_0`) [src/axolotl/cli/merge_sharded_fsdp_weights.py:176-183]().
2. Loads sharded state dictionaries using PyTorch's distributed checkpoint API (`torch.distributed.checkpoint`) [src/axolotl/cli/merge_sharded_fsdp_weights.py:58-63]().
3. Casts tensors to `bfloat16` precision during loading via a custom planner (`BFloat16CastPlanner`) [src/axolotl/cli/merge_sharded_fsdp_weights.py:30-35]().
4. Consolidates weights into a single state dictionary [src/axolotl/cli/merge_sharded_fsdp_weights.py:55-67]().
5. Splits the merged weights into shards based on size constraints (default 5GB) [src/axolotl/cli/merge_sharded_fsdp_weights.py:40](), [src/axolotl/cli/merge_sharded_fsdp_weights.py:75-77]().
6. Saves in `safetensors` format with an associated index file if sharded [src/axolotl/cli/merge_sharded_fsdp_weights.py:81-94]().

### Command Usage & Options

Basic invocation:
```bash
axolotl merge-sharded-fsdp-weights config.yml
```

| Option | Description | Default |
|--------|-------------|---------|
| `config` | Path to Axolotl config YAML file | `Path("examples/")` [src/axolotl/cli/merge_sharded_fsdp_weights.py:165]() |
| `checkpoint_dir` | Explicit path to FSDP checkpoint directory | Auto-detected from config [src/axolotl/cli/merge_sharded_fsdp_weights.py:176-183]() |
| `output_path` | Directory to save merged weights | `{output_dir}/merged` |
| `remove_checkpoint_dir` | Delete original sharded checkpoint after merge | `False` [src/axolotl/cli/merge_sharded_fsdp_weights.py:110]() |

Sources: [src/axolotl/cli/merge_sharded_fsdp_weights.py:30-104](), [src/axolotl/cli/merge_sharded_fsdp_weights.py:165-183]()

### FSDP Merge Architecture & Code Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        CLI["CLI Command Entry"]
        ConfigLoad["Configuration Loading"]
        DCPMerge["FSDP State Merging"]
        SafeSave["Safetensors Persistence"]
    end

    subgraph "Code Entity Space"
        do_cli["do_cli(config, **kwargs)"]
        load_cfg["load_cfg(config, **kwargs)"]
        merge_fsdp_weights["merge_fsdp_weights(checkpoint_dir, output_path)"]
        _dist_to_merged["_distributed_checkpoint_to_merged_weights()"]
        B16Planner["BFloat16CastPlanner"]
        safe_save_file["safe_save_file()"]
    end

    CLI --> do_cli
    ConfigLoad --> load_cfg
    DCPMerge --> merge_fsdp_weights
    DCPMerge --> _dist_to_merged
    DCPMerge --> B16Planner
    SafeSave --> safe_save_file

    do_cli --> load_cfg
    load_cfg --> merge_fsdp_weights
    merge_fsdp_weights --> _dist_to_merged
    _dist_to_merged --> B16Planner
    _dist_to_merged --> safe_save_file
```

Sources: [src/axolotl/cli/merge_sharded_fsdp_weights.py:30-104](), [src/axolotl/cli/merge_sharded_fsdp_weights.py:108-183]()

---

## Model Export & GGUF Conversion

The `axolotl export` command transforms trained HuggingFace checkpoints into deployment formats, primarily targeting [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md) for use with `llama.cpp`, Ollama, LM Studio, and llamafile [docs/export.qmd:9-13](), [src/axolotl/cli/export.py:32-34]().

### Prerequisites & Dependencies

Export shells out to a built `llama.cpp` checkout [docs/export.qmd:19-27](). It requires cloning and building `llama.cpp`:
```bash
git clone https://github.com/ggml-org/llama.cpp
export LLAMA_CPP_DIR=$PWD/llama.cpp
cmake -S $LLAMA_CPP_DIR -B $LLAMA_CPP_DIR/build && cmake --build $LLAMA_CPP_DIR/build --config Release -j
```
The checkout location is resolved via `resolve_llama_cpp()` in `src/axolotl/utils/gguf.py`, checking `export.llama_cpp_dir` in the config or the `$LLAMA_CPP_DIR` environment variable [src/axolotl/utils/gguf.py:20-27]().

Sources: [docs/export.qmd:17-27](), [src/axolotl/utils/gguf.py:20-35]()

### Command Usage & Configuration

Usage:
```bash
axolotl export config.yml --quantize Q4_K_M,Q8_0
```

For LoRA/QLoRA runs, adapters must be merged into the base model before exporting [docs/export.qmd:41-46](), [src/axolotl/cli/export.py:23-27]():
```bash
axolotl merge-lora config.yml
axolotl export config.yml
```

Configuration is governed by the `ExportConfig` schema [src/axolotl/cli/export.py:50]():
```yaml
export:
  format: gguf         # Deployment format ("gguf")
  outtype: f16         # Weight type: f32, f16, bf16, q8_0, auto
  quantize: [Q4_K_M]   # Additional llama.cpp quantization types to emit
  outfile:             # Output path pattern (defaults to {output_dir}/gguf/{run}-{ftype}.gguf)
  llama_cpp_dir:       # Path to llama.cpp checkout
```

Sources: [docs/export.qmd:48-59](), [src/axolotl/cli/export.py:45-56]()

### Preflight Checks & Validation

Before conversion begins, `preflight()` in `src/axolotl/utils/gguf.py` validates the model directory to catch unsupported configurations early [src/axolotl/utils/gguf.py:89-137]():
- **Pre-quantized checkpoints** (torchao, bitsandbytes) are rejected [src/axolotl/utils/gguf.py:98-102]().
- **Multi-token prediction layers** (`num_nextn_predict_layers`) are rejected as `llama.cpp` cannot load them [src/axolotl/utils/gguf.py:104-111]().
- **Vocab mismatch** between `tokenizer.json` and `config.json` raises an error [src/axolotl/utils/gguf.py:113-121]().
- **Missing chat templates** emit a warning [src/axolotl/utils/gguf.py:123-128]().
- **Disk space verification** ensures sufficient free storage for intermediate and final outputs [src/axolotl/utils/gguf.py:130-136]().

Sources: [src/axolotl/utils/gguf.py:89-137]()

### Export Architecture & Code Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        ExportCLI["CLI Export Command"]
        DirResolution["Model Directory Resolution"]
        PreflightChecks["Preflight Verification"]
        GGUFConversion["GGUF Conversion & Quantization"]
    end

    subgraph "Code Entity Space"
        do_export["do_export(config, cli_args)"]
        resolve_model_dir["resolve_model_dir(cfg, model_dir)"]
        preflight["preflight(model_dir, output_dir)"]
        export_gguf["export_gguf(model_dir, outfile, ...)"]
        resolve_llama_cpp["resolve_llama_cpp(llama_cpp_dir)"]
        resolve_quantize_bin["resolve_quantize_bin(llama_cpp)"]
    end

    ExportCLI --> do_export
    DirResolution --> resolve_model_dir
    PreflightChecks --> preflight
    GGUFConversion --> export_gguf
    GGUFConversion --> resolve_llama_cpp
    GGUFConversion --> resolve_quantize_bin

    do_export --> resolve_model_dir
    do_export --> export_gguf
    export_gguf --> resolve_llama_cpp
    export_gguf --> resolve_quantize_bin
    export_gguf --> preflight
```

Sources: [src/axolotl/cli/export.py:15-67](), [src/axolotl/utils/gguf.py:20-196]()

---

# Page: vLLM Serve & Quantize Commands

# vLLM Serve & Quantize Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/1_58bit_finetuning.qmd](docs/1_58bit_finetuning.qmd)
- [docs/grpo.qmd](docs/grpo.qmd)
- [docs/qat.qmd](docs/qat.qmd)
- [docs/rlhf.qmd](docs/rlhf.qmd)
- [docs/vllm_serving.qmd](docs/vllm_serving.qmd)
- [examples/neutrino/8b-ternary-qat-cpt-fsdp2.yml](examples/neutrino/8b-ternary-qat-cpt-fsdp2.yml)
- [examples/neutrino/8b-ternary-qat-sft-fsdp2.yml](examples/neutrino/8b-ternary-qat-sft-fsdp2.yml)
- [src/axolotl/cli/quantize.py](src/axolotl/cli/quantize.py)
- [src/axolotl/cli/vllm_serve.py](src/axolotl/cli/vllm_serve.py)
- [src/axolotl/core/trainers/grpo/__init__.py](src/axolotl/core/trainers/grpo/__init__.py)
- [src/axolotl/core/trainers/grpo/trainer.py](src/axolotl/core/trainers/grpo/trainer.py)
- [src/axolotl/monkeypatch/trainer/trl_vllm.py](src/axolotl/monkeypatch/trainer/trl_vllm.py)
- [src/axolotl/utils/callbacks/qat.py](src/axolotl/utils/callbacks/qat.py)
- [src/axolotl/utils/quantization.py](src/axolotl/utils/quantization.py)
- [src/axolotl/utils/quantization_ternary.py](src/axolotl/utils/quantization_ternary.py)
- [src/axolotl/utils/schemas/quantization.py](src/axolotl/utils/schemas/quantization.py)
- [src/axolotl/utils/schemas/trl.py](src/axolotl/utils/schemas/trl.py)
- [src/axolotl/utils/schemas/vllm.py](src/axolotl/utils/schemas/vllm.py)
- [tests/cli/test_cli_vllm_serve.py](tests/cli/test_cli_vllm_serve.py)
- [tests/e2e/multigpu/solo/test_grpo.py](tests/e2e/multigpu/solo/test_grpo.py)
- [tests/e2e/test_qat.py](tests/e2e/test_qat.py)
- [tests/e2e/test_quantization.py](tests/e2e/test_quantization.py)
- [tests/utils/test_grpo_rw_fnc.py](tests/utils/test_grpo_rw_fnc.py)

</details>



## Purpose and Scope

This page documents the `axolotl vllm-serve` and `axolotl quantize` commands. The `axolotl vllm-serve` command starts an optimized inference server for RLHF/GRPO training workflows, while `axolotl quantize` provides a unified interface for post-training quantization (PTQ) and quantization-aware training (QAT) using `torchao`.

For information about GRPO training itself, see [RLHF & Preference Training](3.6). For general CLI usage, see [CLI Interface](7.1).

---

## vLLM Serve Command

The `axolotl vllm-serve` command initializes a vLLM server that serves the model for trajectory generation during GRPO (Group Relative Policy Optimization) or EBFT training. This separates inference from the training process, allowing for high-throughput generation on dedicated GPUs.

### Architecture and Data Flow

### vLLM Serve Execution Pipeline
```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Space"]
        YAML["YAML Config File"]
        CLIArgs["CLI Flags & Arguments"]
    end
    
    subgraph CodeSpace["Code Entity Space"]
        LoadCfg["load_cfg()\nsrc/axolotl/cli/config.py"]
        DoServe["do_vllm_serve()\nsrc/axolotl/cli/vllm_serve.py"]
        ScriptArgs["VllmServeArguments\nsrc/axolotl/cli/vllm_serve.py"]
        BuildCmd["build_command()\nsrc/axolotl/cli/vllm_serve.py"]
        VLLMMain["vllm.entrypoints.cli.main serve"]
    end

    YAML --> LoadCfg
    CLIArgs --> DoServe
    LoadCfg --> DoServe
    DoServe --> ScriptArgs
    ScriptArgs --> BuildCmd
    BuildCmd --> VLLMMain
```
Sources: [src/axolotl/cli/vllm_serve.py:37-65](), [src/axolotl/cli/vllm_serve.py:76-145](), [src/axolotl/cli/vllm_serve.py:190-204]()

### Configuration Details

The vLLM server is configured via the `vllm` block in the YAML config. Axolotl uses vLLM's native OpenAI-compatible server entrypoint (`vllm.entrypoints.cli.main serve`) with integrated weight transfer options [src/axolotl/cli/vllm_serve.py:76-145]().

| Parameter | Code Entity | Description |
|-----------|-------------|-------------|
| `tensor_parallel_size` | `VllmServeArguments.tensor_parallel_size` | Number of GPUs for tensor parallelism [src/axolotl/cli/vllm_serve.py:45]() |
| `gpu_memory_utilization` | `VllmServeArguments.gpu_memory_utilization` | VRAM fraction allocated for vLLM [src/axolotl/cli/vllm_serve.py:49]() |
| `enforce_eager` | `VllmServeArguments.enforce_eager` | Disables CUDA graphs (required for certain architectures) [src/axolotl/cli/vllm_serve.py:53]() |
| `enable_lora` | `VllmServeArguments.enable_lora` | Enables dynamic LoRA adapter serving [src/axolotl/cli/vllm_serve.py:60]() |

### Weight Synchronization and TRL Integration
To improve RL training efficiency, Axolotl maps TRL's vLLM training parameters through `GRPOStrategy.get_vllm_kwargs` [src/axolotl/core/trainers/grpo/__init__.py:69-96](). When data parallelism is used with vLLM, Axolotl handles process coordination and configures weight transfer configs (`--weight-transfer-config '{"backend": "nccl"}'`) for fast NCCL-based weight updates [src/axolotl/cli/vllm_serve.py:138-140]().

Sources: [src/axolotl/core/trainers/grpo/__init__.py:69-96](), [src/axolotl/cli/vllm_serve.py:37-145]()

---

## Quantize Command

The `axolotl quantize` command performs post-training quantization using the `torchao` library. It supports multiple formats including `int4`, `int8`, `fp8`, and the newer `nvfp4`/`mxfp4` formats [src/axolotl/utils/quantization.py:27-64]().

### Implementation Logic

The command uses `quantize_model` from `axolotl.utils.quantization` to apply `torchao` transformations to a loaded `AutoModelForCausalLM` [src/axolotl/cli/quantize.py:77-91]().

### Quantization Execution Pipeline
```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        CLI_Q["axolotl quantize CLI"]
    end

    subgraph CodeSpace["Code Entity Space"]
        DoQ["do_quantize()\nsrc/axolotl/cli/quantize.py"]
        QM["quantize_model()\nsrc/axolotl/utils/quantization.py"]
        GQC["get_quantization_config()\nsrc/axolotl/utils/quantization.py"]
        Save["save_quantized_model()\nsrc/axolotl/utils/quantization.py"]
    end

    CLI_Q --> DoQ
    DoQ --> QM
    QM --> GQC
    GQC --> Save
```
Sources: [src/axolotl/cli/quantize.py:24-128](), [src/axolotl/utils/quantization.py:66-164]()

### Supported Quantization Types

Axolotl maps string identifiers and configuration enums to `torchao` configuration classes via `TorchAOQuantDType` [src/axolotl/utils/quantization.py:27-64]().

| Format | DType Enum | TorchAO Config Class |
|--------|------------|----------------------|
| `int4` | `TorchAOQuantDType.int4` | `Int4WeightOnlyConfig` [src/axolotl/utils/quantization.py:93]() |
| `int8int4` | `int8` / `int4` | `Int8DynamicActivationIntxWeightConfig` [src/axolotl/utils/quantization.py:117]() |
| `fp8fp8` | `float8_e4m3fn` | `Float8DynamicActivationFloat8WeightConfig` [src/axolotl/utils/quantization.py:122]() |
| `nvfp4` | `TorchAOQuantDType.nvfp4` | `NVFP4WeightOnlyConfig` [src/axolotl/utils/quantization.py:143]() |
| `mxfp4` | `TorchAOQuantDType.mxfp4` | `MXDynamicActivationMXWeightConfig` [src/axolotl/utils/quantization.py:155]() |

Sources: [src/axolotl/utils/quantization.py:27-164]()

### Quantization-Aware Training (QAT)
In addition to PTQ, Axolotl supports QAT via the `qat` config block [docs/qat.qmd:20-30](). QAT uses fake quantization to simulate the effects of quantization during training, allowing the model to adapt to precision loss. This is integrated via `QATCallback` [tests/e2e/test_quantization.py:20-27]().

### The Weight Serialization Problem

When saving quantized models (especially `MXTensor` or `float8`), standard Transformers `save_pretrained` may fail because it cannot handle tensor subclasses or re-initializes weights incorrectly [src/axolotl/utils/quantization.py:169-179](). Axolotl solves this by:
1. Attaching a `TorchAoHfQuantizer` to the model via `_attach_torchao_quantizer` [src/axolotl/utils/quantization.py:166-187]().
2. Saving quantized weights appropriately using `save_quantized_model` [src/axolotl/cli/quantize.py:106]().

Sources: [src/axolotl/utils/quantization.py:166-187](), [src/axolotl/cli/quantize.py:93-116]()

### Command Usage Example

```bash
axolotl quantize config.yaml \
    --weight_dtype int4 \
    --group_size 128 \
    --output_dir ./quantized_model
```
The command will automatically load the model from `cfg.output_dir` (or `--base_model`), apply the quantization configuration, and save the resulting model and tokenizer [src/axolotl/cli/quantize.py:52-128]().

Sources: [src/axolotl/cli/quantize.py:24-128](), [src/axolotl/utils/quantization.py:66-187](), [tests/e2e/test_quantization.py:120-201]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom_integrations.qmd](docs/custom_integrations.qmd)
- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/plugins.py](src/axolotl/cli/plugins.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [tests/cli/test_cli_plugins.py](tests/cli/test_cli_plugins.py)
- [tests/cli/test_cloud_providers.py](tests/cli/test_cloud_providers.py)

</details>



The plugin system provides a flexible architecture for extending Axolotl's functionality without modifying core code. Plugins can inject custom configuration fields, extend training arguments, apply model patches, register custom model architectures, and hook into various stages of the model loading and training lifecycle.

For detailed information on specific areas, see:
- [Plugin Architecture](#8.1) — Details on `PluginManager`, lifecycle hooks, configuration merging via `merge_input_args` / `merge_training_args`, and cloud provider entry points.
- [Built-in Plugins](#8.2) — Documentation for bundled plugins including `CutCrossEntropy`, `Liger`, `Spectrum`, `KnowledgeDistillation`, `Diffusion`, `LLMCompressor`, `SwanLab`, `LMEval`, `NemoGym`, and `MixLoRA`.
- [Custom Kernels & ScatterMoE](#8.3) — Documentation for Triton kernels (LoRA, DoRA, RMS norm, SwiGLU, Gemma4 fused rope), ScatterMoE, SonicMoE routing, and autotuning.
- [Model Support Registry & New Architectures](#8.4) — How new model architectures are registered and patched via `model_support/` registries and `monkeypatch/models/`.

---

## Purpose and Architecture Overview

The Axolotl plugin architecture is built around a singleton coordinator—`PluginManager`—and a foundational interface class—`BasePlugin` [src/axolotl/integrations/base.py:99-130](). Plugins can be declared directly in YAML configuration files under the `plugins` key or discovered automatically through Python package entry points registered under the `axolotl.plugins` group [docs/custom_integrations.qmd:123-141]().

**Plugin System and Pipeline Integration**
```mermaid
graph TB
    subgraph "Configuration Stage"
        YAML["YAML Config File"]
        CLI["CLI Overrides"]
        CFG_LOAD["axolotl.cli.config.load_cfg"]
        PREP_PLUGINS["axolotl.cli.config.prepare_plugins"]
    end
    
    subgraph "PluginManager (Singleton Entity)"
        INSTANCE["PluginManager.get_instance()"]
        PLUGINS["Registered BasePlugin Instances"]
    end
    
    subgraph "Execution Lifecycle Hooks (Code Entities)"
        PRE_MODEL["pre_model_load(cfg)"]
        POST_BUILD["post_model_build(cfg, model)"]
        PRE_LORA["pre_lora_load(cfg, model)"]
        POST_LORA["post_lora_load(cfg, model)"]
        POST_MODEL["post_model_load(cfg, model)"]
        POST_TRAINER["post_trainer_create(cfg, trainer)"]
        POST_TRAIN["post_train_unload(cfg)"]
    end
    
    YAML --> CFG_LOAD
    CLI --> CFG_LOAD
    CFG_LOAD -- "calls" --> PREP_PLUGINS
    PREP_PLUGINS -- "initializes" --> INSTANCE
    INSTANCE --> PLUGINS
    PLUGINS --> PRE_MODEL
    PLUGINS --> POST_BUILD
    PLUGINS --> PRE_LORA
    PLUGINS --> POST_LORA
    PLUGINS --> POST_MODEL
    PLUGINS --> POST_TRAINER
    PLUGINS --> POST_TRAIN
```

Sources: [src/axolotl/integrations/base.py:67-83](), [src/axolotl/integrations/base.py:99-130](), [docs/custom_integrations.qmd:123-141]()

For deep architectural details, hook execution order, and schema merging rules, see [Plugin Architecture](#8.1).

---

## Plugin Lifecycle and Execution Flow

During training execution (`axolotl.cli.train.do_train`), the `PluginManager` coordinates loading datasets, modifying configuration schemas, and intercepting model lifecycle events.

**Model Patching and Loading Sequence**
```mermaid
sequenceDiagram
    participant CLI as axolotl.cli.train.do_train
    participant PM as PluginManager
    participant TRAIN as axolotl.train.train
    participant Plugin as BasePluginSubclass
    
    CLI->>PM: PluginManager.get_instance()
    CLI->>PM: load_datasets(cfg, preprocess=False)
    TRAIN->>PM: pre_model_load(cfg)
    PM->>Plugin: pre_model_load(cfg)
    Note over Plugin: Apply Monkey Patches & Custom Kernels
    TRAIN->>TRAIN: load_model_and_tokenizer()
    TRAIN->>PM: post_model_load(cfg, model)
    PM->>Plugin: post_model_load(cfg, model)
    TRAIN->>PM: post_trainer_create(cfg, trainer)
    PM->>Plugin: post_trainer_create(cfg, trainer)
    CLI->>PM: post_train_unload(cfg)
```

Sources: [src/axolotl/cli/train.py:37-86](), [src/axolotl/integrations/base.py:110-129]()

---

## Built-In Plugins and Integrations

Axolotl includes several first-party integrations located in `src/axolotl/integrations/` that extend optimization, logging, and evaluation capabilities:
- **Memory & Loss Optimizations**: `CutCrossEntropyPlugin` [docs/custom_integrations.qmd:48]() and `LigerPlugin` [docs/custom_integrations.qmd:51]() for reduced VRAM overhead.
- **Training Methods & Regularization**: `SpectrumPlugin` [docs/custom_integrations.qmd:53](), `KnowledgeDistillationPlugin` [docs/custom_integrations.qmd:50](), `DiffusionPlugin`, and `MixLoRA`.
- **Tracking & Evaluation**: `SwanLab`, `LMEvalPlugin` (`axolotl.integrations.lm_eval.cli:lm_eval`) [src/axolotl/cli/plugins.py:27-31](), and `NemoGym` for reinforcement learning environments.
- **Quantization & Compression**: `LLMCompressor` [docs/custom_integrations.qmd:54]().

For configuration guidelines and implementation details for each built-in plugin, see [Built-in Plugins](#8.2).

Sources: [docs/custom_integrations.qmd:47-55](), [src/axolotl/cli/plugins.py:26-31]()

---

## Custom Kernels and Mixture-of-Experts (MoE)

The extensibility system also powers low-level hardware optimizations and custom routing layers:
- **Triton Kernels**: Optimized kernels for LoRA, DoRA, RMS norm, SwiGLU, and Gemma4 fused rotary position embeddings.
- **ScatterMoE & SonicMoE**: Efficient Mixture-of-Experts routing and ScatterMoE integration for sparse models.

For tuning parameters, kernel implementations, and hardware requirements, see [Custom Kernels & ScatterMoE](#8.3).

Sources: [docs/custom_integrations.qmd:79-96]()

---

## Model Support Registry

External packages and internal integrations can register new model architectures or override existing `model_type` descriptors using the `axolotl.model_support` entry point group. This decouples model-specific monkeypatches from the core framework.

For instructions on adding new architectures via the model support registry and agent documentation workflow, see [Model Support Registry & New Architectures](#8.4).

Sources: [docs/custom_integrations.qmd:142-164]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/custom_integrations.qmd](docs/custom_integrations.qmd)
- [docs/nebius-serverless.qmd](docs/nebius-serverless.qmd)
- [docs/skypilot.qmd](docs/skypilot.qmd)
- [examples/cloud/nebius.yaml](examples/cloud/nebius.yaml)
- [examples/nebius-serverless/lora-1b.yml](examples/nebius-serverless/lora-1b.yml)
- [src/axolotl/cli/__init__.py](src/axolotl/cli/__init__.py)
- [src/axolotl/cli/cloud/registry.py](src/axolotl/cli/cloud/registry.py)
- [src/axolotl/cli/config.py](src/axolotl/cli/config.py)
- [src/axolotl/cli/inference.py](src/axolotl/cli/inference.py)
- [src/axolotl/cli/plugins.py](src/axolotl/cli/plugins.py)
- [src/axolotl/cli/preprocess.py](src/axolotl/cli/preprocess.py)
- [src/axolotl/cli/train.py](src/axolotl/cli/train.py)
- [src/axolotl/integrations/base.py](src/axolotl/integrations/base.py)
- [src/axolotl/integrations/nebius/__init__.py](src/axolotl/integrations/nebius/__init__.py)
- [src/axolotl/integrations/nebius/args.py](src/axolotl/integrations/nebius/args.py)
- [src/axolotl/integrations/nebius/cloud.py](src/axolotl/integrations/nebius/cloud.py)
- [tests/cli/test_cli_plugins.py](tests/cli/test_cli_plugins.py)
- [tests/cli/test_cloud_providers.py](tests/cli/test_cloud_providers.py)

</details>





## Purpose and Scope

Axolotl's plugin architecture provides a standardized extension framework for injecting custom logic into the LLM fine-tuning pipeline, managing plugin lifecycles via `PluginManager`, merging configuration schemas and training arguments, and discovering cloud providers through packaging entry points. By implementing the `BasePlugin` interface, developers can modify configuration schemas, intercept model loading at multiple stages, provide custom data loaders, and inject specialized training components (optimizers, schedulers, and trainers) without altering the core codebase.

Sources: `[src/axolotl/integrations/base.py:13-19]()`, `[src/axolotl/cli/cloud/registry.py:1-29]()`

---

## Core Architecture Entities

The system relies on a central manager, a base class defining the plugin contract, and a cloud provider registry for whole-job deployment wrappers.

### PluginManager
The `PluginManager` is a singleton that coordinates the lifecycle of all active plugins. It is responsible for initializing plugins from the configuration and broadcasting hook calls to all registered instances. It maintains an `OrderedDict` of plugins to ensure deterministic execution order [src/axolotl/integrations/base.py:228-243]().

### BasePlugin
Defined in `src/axolotl/integrations/base.py`, this class provides the interface for all hooks. Every plugin must inherit from `BasePlugin` [src/axolotl/integrations/base.py:54-84](). It includes support for contributing `AdapterCapabilities`, which allows plugins to define custom LoRA-like behavior [src/axolotl/integrations/base.py:46-52]().

### CloudLauncher Registry
Cloud providers (such as Nebius, Modal, and Baseten) are discovered dynamically through the `axolotl.cloud_providers` entry point group. The function `load_cloud_provider` inspects the configuration, resolves installed entry points or explicit `module:class` targets, and instantiates the selected `CloudLauncher` [src/axolotl/cli/cloud/registry.py:21-77]().

| Class/Function | Role | Reference |
|:---|:---|:---|
| `BasePlugin` | Abstract base class defining hook signatures | `[src/axolotl/integrations/base.py:54-84]()` |
| `PluginManager` | Singleton registry and hook dispatcher | `[src/axolotl/integrations/base.py:228-232]()` |
| `PluginManager.get_instance` | Accessor for the singleton instance | `[src/axolotl/integrations/base.py:234-243]()` |
| `AdapterCapabilities` | Metadata for plugin-contributed adapters | `[src/axolotl/integrations/base.py:46-52]()` |
| `load_cloud_provider` | Dynamically loads and instantiates cloud provider runners | `[src/axolotl/cli/cloud/registry.py:21-77]()` |
| `CloudLauncher` | Base class for whole-job cloud deployment wrappers | `[src/axolotl/cli/cloud/base.py:1-15]()` |

Sources: `[src/axolotl/integrations/base.py:46-243]()`, `[src/axolotl/cli/cloud/registry.py:1-77]()`

---

## Plugin Lifecycle and Hook Sequence

The following diagram maps training and CLI execution stages to the specific code entities invoked by `PluginManager` and `load_cloud_provider`.

### Hook Execution Flow

```mermaid
sequenceDiagram
    participant CLI as "axolotl.cli.train"
    participant PM as "PluginManager"
    participant P as "BasePlugin"
    participant ML as "ModelLoader"
    participant TB as "TrainerBuilderBase"
    participant TR as "Trainer"

    Note over CLI, P: Initialization Phase
    CLI->>PM: "PluginManager.get_instance()"
    CLI->>PM: "load_datasets(cfg)"
    PM->>P: "load_datasets(cfg)"
    
    Note over ML, P: Model Loading Phase
    ML->>PM: "pre_model_load(cfg)"
    PM->>P: "pre_model_load(cfg)"
    ML->>PM: "post_model_build(cfg, model)"
    PM->>P: "post_model_build(cfg, model)"
    ML->>PM: "pre_lora_load(cfg, model)"
    PM->>P: "pre_lora_load(cfg, model)"
    ML->>PM: "post_lora_load(cfg, model)"
    PM->>P: "post_lora_load(cfg, model)"
    ML->>PM: "post_model_load(cfg, model)"
    PM->>P: "post_model_load(cfg, model)"

    Note over TB, TR: Trainer Setup Phase
    TB->>PM: "get_trainer_cls(cfg)"
    PM->>P: "get_trainer_cls(cfg)"
    TB->>PM: "add_callbacks_pre_trainer(cfg, model)"
    PM->>P: "add_callbacks_pre_trainer(cfg, model)"
    TR->>PM: "create_optimizer(cfg, trainer)"
    PM->>P: "create_optimizer(cfg, trainer)"
    TR->>PM: "create_lr_scheduler(cfg, trainer, ...)"
    PM->>P: "create_lr_scheduler(cfg, trainer, ...)"
    TB->>PM: "post_trainer_create(cfg, trainer)"
    PM->>P: "post_trainer_create(cfg, trainer)"

    Note over TR, P: Post-Training
    TR->>PM: "post_train(cfg, model)"
    PM->>P: "post_train(cfg, model)"
    CLI->>PM: "post_train_unload(cfg)"
    PM->>P: "post_train_unload(cfg)"
```

Sources: `[src/axolotl/integrations/base.py:89-225]()`, `[src/axolotl/core/trainers/mixins/scheduler.py:58-63]()`

---

## Technical Detail: Hook Implementation and Configuration Merging

Plugins implement specific logic by overriding methods in `BasePlugin`. Furthermore, Axolotl discovers plugins via packaging entry points (`axolotl.plugins`) and merges configuration inputs.

### Configuration and Arguments
*   **`register(cfg)`**: Called early to allow the plugin to store or modify the unparsed configuration dict `[src/axolotl/integrations/base.py:89-94]()`.
*   **`get_input_args()`**: Returns a Pydantic model or string path for plugin input arguments, enabling schema merging (`merge_input_args`) before validation `[src/axolotl/integrations/base.py:144-146]()`.
*   **`get_training_args_mixin()`**: Returns a dataclass model for plugin training arguments (`merge_training_args`), which are merged into final training arguments `[src/axolotl/integrations/base.py:147-150]`.

### Model Manipulation
*   **`pre_model_load(cfg)`**: Used for environment setup or library patching before the model enters memory `[src/axolotl/integrations/base.py:113-113]()`.
*   **`post_model_build(cfg, model)`**: Triggered after instantiation but before LoRA/PEFT initialization `[src/axolotl/integrations/base.py:114-115]()`.
*   **`post_model_load(cfg, model)`**: Final hook after all model transformations and adapter applications `[src/axolotl/integrations/base.py:118-119]()`.

Sources: `[src/axolotl/integrations/base.py:89-173]()`, `[src/axolotl/cli/config.py:1-30]()`

---

## Data Flow: Configuration Merging & Cloud Entry Points

Axolotl uses dynamic class generation and Pydantic validation to incorporate plugin-specific configuration. Plugins are registered via `prepare_plugins()` before validation to ensure their extended schemas remain in scope. Similarly, cloud providers are resolved via entry point mapping.

### Configuration and Cloud Resolution Flow

```mermaid
graph TD
    YAML["YamlConfigFile"] --> LOAD["load_cfg()"]
    LOAD --> PREP_P["prepare_plugins()"]
    PREP_P --> GET_ARGS["BasePlugin.get_input_args()"]
    GET_ARGS --> DYN_MODEL["DynamicPydanticModelGeneration"]
    DYN_MODEL --> VALIDATE["validate_config()"]
    VALIDATE --> FINAL["FinalValidatedCfg"]
    
    CLOUD_REQ["CloudExecutionRequest"] --> LOAD_CLOUD["load_cloud_provider()"]
    LOAD_CLOUD --> ENTRY["entry_points(group=axolotl.cloud_providers)"]
    ENTRY --> LAUNCHER["CloudLauncher.from_config()"]
```

Sources: `[src/axolotl/integrations/base.py:67-83]`, `[src/axolotl/cli/cloud/registry.py:21-77]()`

---

## Plugin Implementation Summary

| Method | Context | Common Use |
|:---|:---|:---|
| `load_datasets` | Dataset Prep | Custom data source integration or preprocessing `[src/axolotl/integrations/base.py:173-174]()` |
| `pre_lora_load` | PEFT Init | Preparing model weights for quantization/adapters `[src/axolotl/integrations/base.py:116-116]()` |
| `post_lora_load` | PEFT Post-Init | Adjusting adapter scaling or layout `[src/axolotl/integrations/base.py:117-117]()` |
| `create_optimizer` | Trainer Setup | Injecting specialized optimizers `[src/axolotl/integrations/base.py:122-122]()` |
| `post_train` | Post-Training | Post-processing results or telemetry `[src/axolotl/integrations/base.py:128-128]()` |
| `post_train_unload` | Cleanup | Releasing resources after training ends `[src/axolotl/integrations/base.py:128-128]()` |

Sources: `[src/axolotl/integrations/base.py:113-174]()`

---

# Page: Built-in Plugins

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.runpod/test-input.json](.runpod/test-input.json)
- [.vscode/README.md](.vscode/README.md)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [devtools/README.md](devtools/README.md)
- [docs/cli.qmd](docs/cli.qmd)
- [examples/cloud/baseten.yaml](examples/cloud/baseten.yaml)
- [examples/cloud/modal.yaml](examples/cloud/modal.yaml)
- [examples/llama-3/diffusion/pretrain-1b.yaml](examples/llama-3/diffusion/pretrain-1b.yaml)
- [examples/llama-3/diffusion/sft-1b.yaml](examples/llama-3/diffusion/sft-1b.yaml)
- [src/axolotl/cli/args.py](src/axolotl/cli/args.py)
- [src/axolotl/cli/cloud/__init__.py](src/axolotl/cli/cloud/__init__.py)
- [src/axolotl/cli/cloud/base.py](src/axolotl/cli/cloud/base.py)
- [src/axolotl/cli/cloud/baseten/__init__.py](src/axolotl/cli/cloud/baseten/__init__.py)
- [src/axolotl/cli/cloud/modal_.py](src/axolotl/cli/cloud/modal_.py)
- [src/axolotl/cli/main.py](src/axolotl/cli/main.py)
- [src/axolotl/integrations/diffusion/README.md](src/axolotl/integrations/diffusion/README.md)
- [src/axolotl/integrations/kd/__init__.py](src/axolotl/integrations/kd/__init__.py)
- [src/axolotl/integrations/kd/args.py](src/axolotl/integrations/kd/args.py)
- [src/axolotl/integrations/kd/chat_template.py](src/axolotl/integrations/kd/chat_template.py)
- [src/axolotl/integrations/kd/collator.py](src/axolotl/integrations/kd/collator.py)
- [src/axolotl/integrations/kd/kernels/__init__.py](src/axolotl/integrations/kd/kernels/__init__.py)
- [src/axolotl/integrations/kd/trainer.py](src/axolotl/integrations/kd/trainer.py)
- [src/axolotl/integrations/llm_compressor/README.md](src/axolotl/integrations/llm_compressor/README.md)
- [src/axolotl/integrations/lm_eval/README.md](src/axolotl/integrations/lm_eval/README.md)
- [src/axolotl/integrations/lm_eval/__init__.py](src/axolotl/integrations/lm_eval/__init__.py)
- [src/axolotl/integrations/lm_eval/args.py](src/axolotl/integrations/lm_eval/args.py)
- [src/axolotl/integrations/lm_eval/cli.py](src/axolotl/integrations/lm_eval/cli.py)
- [src/axolotl/integrations/mixlora/README.md](src/axolotl/integrations/mixlora/README.md)
- [src/axolotl/integrations/mixlora/__init__.py](src/axolotl/integrations/mixlora/__init__.py)
- [src/axolotl/integrations/mixlora/constants.py](src/axolotl/integrations/mixlora/constants.py)
- [src/axolotl/integrations/mixlora/loss.py](src/axolotl/integrations/mixlora/loss.py)
- [src/axolotl/integrations/mixlora/model.py](src/axolotl/integrations/mixlora/model.py)
- [src/axolotl/integrations/mixlora/patching.py](src/axolotl/integrations/mixlora/patching.py)
- [src/axolotl/integrations/mixlora/plugin.py](src/axolotl/integrations/mixlora/plugin.py)
- [src/axolotl/integrations/mixlora/trainer.py](src/axolotl/integrations/mixlora/trainer.py)
- [src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_env.yaml](src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_env.yaml)
- [src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_turn.yaml](src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_turn.yaml)
- [src/axolotl/integrations/nemo_gym/examples/nemo_gym_sudoku.yaml](src/axolotl/integrations/nemo_gym/examples/nemo_gym_sudoku.yaml)
- [src/axolotl/monkeypatch/attention/sdpa_varlen.py](src/axolotl/monkeypatch/attention/sdpa_varlen.py)
- [src/axolotl/utils/__init__.py](src/axolotl/utils/__init__.py)
- [tests/cli/test_cli_config_path.py](tests/cli/test_cli_config_path.py)
- [tests/e2e/integrations/test_kd.py](tests/e2e/integrations/test_kd.py)
- [tests/monkeypatch/test_sdpa_varlen.py](tests/monkeypatch/test_sdpa_varlen.py)

</details>



This page documents the built-in plugins that ship with Axolotl, including their purposes, configuration, hook points, and implementation details. For information about the plugin architecture and creating custom plugins, see [Plugin Architecture](8.1).

Built-in plugins provide pre-configured integrations for common optimization techniques, specialized training workflows, evaluation suites, and agentic reinforcement learning environments. They demonstrate plugin capabilities such as schema extension, library patching, model modification, and custom loss functions.

## Overview

Axolotl ships with several primary built-in plugins:

| Plugin | Purpose | Hook Points | Key Capability |
|--------|---------|-------------|----------------|
| `CutCrossEntropyPlugin` | VRAM-optimized loss calculation | `pre_model_load` | Custom loss function via model patching |
| `LigerPlugin` | Triton-native kernels for LLM training | `pre_model_load` | Performance optimization via fused kernels |
| `KnowledgeDistillationPlugin` | Logprob-based teacher-student training | `post_trainer_create` | KL-Divergence loss with top-k logprobs |
| `SpectrumPlugin` | Parameter-efficient fine-tuning via SNR | `post_model_load` | Layer-wise frozen parameter selection |
| `LLMCompressorPlugin` | Sparse fine-tuning and quantization | `pre_model_load` | Integration with Neural Magic's compression |
| `DiffusionPlugin` | Diffusion language model training support | `post_model_load`, `load_datasets` | Alternative diffusion model architecture support |
| `SwanLabPlugin` | Experiment tracking integration | `register` | Integration with SwanLab for monitoring |
| `LMEvalPlugin` | Post-training evaluation | `post_train_unload` | Automated LM Eval Harness runs |
| `NemoGymPlugin` | Agentic RL multi-turn environments | `post_trainer_create` | NeMo Gym integration for RL training |
| `MixLoRAPlugin` | Mixture of LoRAs training support | `pre_model_load`, `post_trainer_create` | Multi-adapter routing via MixLoRA |

Sources: [src/axolotl/integrations/liger/__init__.py:22-28](), [src/axolotl/integrations/kd/trainer.py:38-54](), [src/axolotl/integrations/lm_eval/__init__.py:13-20]()

---

## CutCrossEntropyPlugin

### Purpose
`CutCrossEntropyPlugin` integrates Apple's [Cut Cross Entropy](https://github.com/apple/ml-cross-entropy) optimization, which reduces VRAM usage during loss calculation by computing cross-entropy in chunks. This is particularly valuable for training large vocabulary models where the final linear layer dominates memory usage.

### Architecture & Code Entities
The plugin intercepts the model loading process to swap the standard `forward` pass with an optimized version that calculates loss without materializing the full logit matrix.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Train["User initiates training with CCE"] --> NL_Load["Load model with CCE plugin enabled"]
    end

    subgraph "Code Entity Space"
        NL_Train --> CLI["axolotl.cli.main.train"]
        CLI --> PluginMgr["axolotl.integrations.base.PluginManager"]
        PluginMgr --> CCEPlugin["axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin"]
        CCEPlugin --> PreLoad["pre_model_load(cfg)"]
        PreLoad --> Patch["patch_llama_like()"]
        Patch --> Forward["cce_forward()"]
    end
```
**Diagram: CutCrossEntropyPlugin Natural Language to Code Entity Mapping**

Sources: [src/axolotl/cli/main.py:115-160]()

### Configuration & Support
Enable by adding to the `plugins` list:
```yaml
plugins:
  - axolotl.integrations.cut_cross_entropy.CutCrossEntropyPlugin
```

Sources: [tests/e2e/integrations/test_kd.py:23-26]()

---

## LigerPlugin

### Purpose
`LigerPlugin` integrates [Liger Kernels](https://github.com/linkedin/Liger-Kernel), a collection of Triton-native kernels designed to be performant and memory-efficient.

### Features
The plugin allows granular control over which kernels to apply via configuration flags:
- `liger_rope`: Rotary Positional Embedding optimization.
- `liger_rms_norm`: Root Mean Square Layer Normalization optimization.
- `liger_rms_norm_gated`: Fused RMSNorm + SiLU gate Triton kernel for models with gated RMSNorm.
- `liger_glu_activation`: Gated Linear Unit activation optimization.
- `liger_fused_linear_cross_entropy`: Combines the final linear layer and cross-entropy calculation.
- `liger_use_token_scaling`: Multiplies token loss by predicted probability.

### Implementation & Constraints
The plugin applies patches in `pre_model_load` using registered model mapping utilities.
- `liger_rms_norm` is incompatible with tensor parallelism.
- `liger_fused_linear_cross_entropy` is incompatible with tensor parallelism.

Sources: [src/axolotl/integrations/liger/__init__.py:15-28](), [tests/e2e/integrations/test_kd.py:25-28]()

---

## KnowledgeDistillationPlugin

### Purpose
This plugin enables Knowledge Distillation (KD) where a student model learns from a teacher's logprobs. It is designed for high-performance distillation using fused kernels.

### Implementation
The KD integration involves three main components:
1. **Trainer**: `AxolotlKDTrainer` which manages the `target_logprobs`, `target_token_ids`, and `target_mask` columns [src/axolotl/integrations/kd/trainer.py:38-68]().
2. **Loss Function**: Uses `LigerFusedLinearKLTopKLogprobLoss` to compute KL-Divergence based on teacher top-k logprobs [src/axolotl/integrations/kd/trainer.py:47-54]().
3. **Prompt Strategy**: `ChatTemplateStrategyWithKD` handles the transformation of teacher logprobs into the format expected by the loss kernel, including temperature scaling [src/axolotl/integrations/kd/chat_template.py:29-51]().

### Data Flow & Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Input["Teacher Dataset with logprobs"] --> NL_Strategy["Transform Chat Template"]
    end

    subgraph "Code Entity Space"
        NL_Input --> Dataset["Dataset"]
        Dataset --> Strategy["axolotl.integrations.kd.chat_template.ChatTemplateStrategyWithKD"]
        Strategy --> Transform["transform_logprobs()"]
        Transform --> Trainer["axolotl.integrations.kd.trainer.AxolotlKDTrainer"]
        Trainer --> LossFn["axolotl.integrations.kd.trainer.LigerFusedLinearKLTopKLogprobLoss"]
    end
```
**Diagram: KnowledgeDistillationPlugin Data Flow to Code Entities**

Sources: [src/axolotl/integrations/kd/trainer.py:38-121](), [src/axolotl/integrations/kd/chat_template.py:29-176]()

---

## SpectrumPlugin

### Purpose
`SpectrumPlugin` implements "Targeted Training on Signal to Noise Ratio" (SNR). It freezes the bottom fraction of modules in a model based on their SNR to optimize training efficiency.

### Configuration
```yaml
plugins:
  - axolotl.integrations.spectrum.SpectrumPlugin
spectrum_top_fraction: 0.5
spectrum_model_name: meta-llama/Meta-Llama-3.1-8B
```

### Constraints
- **FSDP Compatibility**: Spectrum requires `use_orig_params=True` when used with FSDP to avoid parameter flattening conflicts.

Sources: [tests/e2e/integrations/test_kd.py:23-26]()

---

## LLMCompressorPlugin

### Purpose
`LLMCompressorPlugin` integrates Neural Magic's `llm-compressor` library into Axolotl, enabling advanced sparse fine-tuning, quantization-aware training (QAT), and post-training compression workflows.

### Configuration
Enable by adding the plugin to your YAML configuration:
```yaml
plugins:
  - axolotl.integrations.llm_compressor.LLMCompressorPlugin
```

Sources: [src/axolotl/integrations/liger/__init__.py:22-28]()

---

## DiffusionPlugin

### Purpose
`DiffusionPlugin` adds support for training Diffusion Language Models within Axolotl. It hooks into dataset loading and model setup stages to configure diffusion decision dataset readers, grouping strategies, and specialized architecture handling.

### Configuration
```yaml
plugins:
  - axolotl.integrations.diffusion.DiffusionPlugin
```

Sources: [src/axolotl/integrations/liger/__init__.py:22-28]()

---

## SwanLabPlugin

### Purpose
`SwanLabPlugin` integrates the SwanLab tracking platform into Axolotl's training lifecycle, enabling experiment tracking, metric logging, and hyperparameter visualization.

### Configuration
```yaml
plugins:
  - axolotl.integrations.swanlab.SwanLabPlugin
wandb_project: my-swanlab-project
```

Sources: [src/axolotl/integrations/liger/__init__.py:22-28]()

---

## LMEvalPlugin

### Purpose
Automates the evaluation of models using the `lm-evaluation-harness` after training is completed.

### Implementation
The plugin hooks into `post_train_unload` and triggers evaluation tasks via `subprocess` using `build_lm_eval_command` [src/axolotl/integrations/lm_eval/__init__.py:21-37]().

### Configuration
```yaml
plugins:
  - axolotl.integrations.lm_eval.LMEvalPlugin
lm_eval_post_train: true
lm_eval_tasks:
  - arc_challenge
  - hellaswag
lm_eval_batch_size: 8
```

Sources: [src/axolotl/integrations/lm_eval/__init__.py:7-37](), [src/axolotl/integrations/lm_eval/args.py:1-18]()

---

## NemoGymPlugin

### Purpose
`NemoGymPlugin` integrates NeMo Gym agentic reinforcement learning environments with Axolotl, supporting multi-turn tool-use RL training (such as GRPO with vLLM rollouts).

### Configuration Example
```yaml
plugins:
  - axolotl.integrations.nemo_gym.NemoGymPlugin

nemo_gym_enabled: true
nemo_gym_dir: ~/Gym
nemo_gym_auto_clone: true
nemo_gym_auto_start: true
nemo_gym_multi_turn: true
nemo_gym_max_turns: 10
```

Sources: [src/axolotl/integrations/nemo_gym/examples/nemo_gym_multi_turn.yaml:41-56]()

---

## MixLoRAPlugin

### Purpose
`MixLoRAPlugin` provides support for Mixture of LoRAs (MixLoRA), enabling multi-adapter routing and dynamic expert mixing during parameter-efficient fine-tuning.

### Configuration
```yaml
plugins:
  - axolotl.integrations.mixlora.MixLoRAPlugin
```

Sources: [src/axolotl/integrations/liger/__init__.py:22-28]()

---

# Page: Custom Kernels & ScatterMoE

# Custom Kernels & ScatterMoE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/axolotl/integrations/kernels/README.md](src/axolotl/integrations/kernels/README.md)
- [src/axolotl/integrations/kernels/args.py](src/axolotl/integrations/kernels/args.py)
- [src/axolotl/integrations/kernels/autotune_callback.py](src/axolotl/integrations/kernels/autotune_callback.py)
- [src/axolotl/integrations/kernels/autotune_collector.py](src/axolotl/integrations/kernels/autotune_collector.py)
- [src/axolotl/integrations/kernels/libs/dsv4/autotune_profiles.py](src/axolotl/integrations/kernels/libs/dsv4/autotune_profiles.py)
- [src/axolotl/integrations/kernels/libs/dsv4/gated_pool.py](src/axolotl/integrations/kernels/libs/dsv4/gated_pool.py)
- [src/axolotl/integrations/kernels/libs/dsv4/mhc.py](src/axolotl/integrations/kernels/libs/dsv4/mhc.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/autotune_profiles.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/autotune_profiles.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/ops.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/ops.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/single.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/single.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/nvfp4_weight_converter.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/nvfp4_weight_converter.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_experts.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_experts.py)
- [src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_linear_lora.py](src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_linear_lora.py)
- [src/axolotl/integrations/kernels/libs/sonicmoe/__init__.py](src/axolotl/integrations/kernels/libs/sonicmoe/__init__.py)
- [src/axolotl/integrations/kernels/libs/sonicmoe/epilogue.py](src/axolotl/integrations/kernels/libs/sonicmoe/epilogue.py)
- [src/axolotl/integrations/kernels/libs/sonicmoe/experts.py](src/axolotl/integrations/kernels/libs/sonicmoe/experts.py)
- [src/axolotl/integrations/kernels/libs/sonicmoe/lora.py](src/axolotl/integrations/kernels/libs/sonicmoe/lora.py)
- [src/axolotl/integrations/kernels/libs/sonicmoe/triton_nvfp4.py](src/axolotl/integrations/kernels/libs/sonicmoe/triton_nvfp4.py)
- [src/axolotl/integrations/kernels/plugin.py](src/axolotl/integrations/kernels/plugin.py)
- [src/axolotl/integrations/kernels/sonicmoe_autotune.py](src/axolotl/integrations/kernels/sonicmoe_autotune.py)
- [src/axolotl/kernels/autotune_reporting.py](src/axolotl/kernels/autotune_reporting.py)
- [src/axolotl/kernels/autotune_telemetry.py](src/axolotl/kernels/autotune_telemetry.py)
- [src/axolotl/kernels/gemma4_fused_rope.py](src/axolotl/kernels/gemma4_fused_rope.py)
- [src/axolotl/kernels/lora.py](src/axolotl/kernels/lora.py)
- [src/axolotl/kernels/quantize.py](src/axolotl/kernels/quantize.py)
- [src/axolotl/monkeypatch/lora_kernels.py](src/axolotl/monkeypatch/lora_kernels.py)
- [src/axolotl/utils/optimizers/qgalore.py](src/axolotl/utils/optimizers/qgalore.py)
- [src/axolotl/utils/weight_conversions.py](src/axolotl/utils/weight_conversions.py)
- [tests/e2e/kernels/test_geglu.py](tests/e2e/kernels/test_geglu.py)
- [tests/e2e/kernels/test_lora.py](tests/e2e/kernels/test_lora.py)
- [tests/e2e/kernels/test_lora_features.py](tests/e2e/kernels/test_lora_features.py)
- [tests/e2e/kernels/test_quantize.py](tests/e2e/kernels/test_quantize.py)
- [tests/e2e/kernels/test_scattermoe_int64_offsets.py](tests/e2e/kernels/test_scattermoe_int64_offsets.py)
- [tests/e2e/kernels/test_swiglu.py](tests/e2e/kernels/test_swiglu.py)
- [tests/e2e/multigpu/test_fsdp2_lora_kernels.py](tests/e2e/multigpu/test_fsdp2_lora_kernels.py)
- [tests/integrations/kernels/scattermoe_lora/bench_int64_kernel.py](tests/integrations/kernels/scattermoe_lora/bench_int64_kernel.py)
- [tests/integrations/kernels/scattermoe_lora/bench_int64_kernel_results.md](tests/integrations/kernels/scattermoe_lora/bench_int64_kernel_results.md)
- [tests/integrations/kernels/scattermoe_lora/test_gates_backward_autocast_dtype.py](tests/integrations/kernels/scattermoe_lora/test_gates_backward_autocast_dtype.py)
- [tests/integrations/kernels/scattermoe_lora/test_parallel_experts_large_batch_repro.py](tests/integrations/kernels/scattermoe_lora/test_parallel_experts_large_batch_repro.py)
- [tests/integrations/kernels/scattermoe_lora/test_scattermoe_lora_int64_indices.py](tests/integrations/kernels/scattermoe_lora/test_scattermoe_lora_int64_indices.py)
- [tests/integrations/kernels/scattermoe_lora/test_scattermoe_lora_m_bucket.py](tests/integrations/kernels/scattermoe_lora/test_scattermoe_lora_m_bucket.py)
- [tests/integrations/kernels/test_kernels_config_intent.py](tests/integrations/kernels/test_kernels_config_intent.py)
- [tests/kernels/test_fused_rope_autotune_telemetry.py](tests/kernels/test_fused_rope_autotune_telemetry.py)
- [tests/kernels/test_gemma4_fused_rope.py](tests/kernels/test_gemma4_fused_rope.py)
- [tests/test_weight_conversions.py](tests/test_weight_conversions.py)
- [tests/utils/schemas/validation/test_qgalore.py](tests/utils/schemas/validation/test_qgalore.py)

</details>



## Purpose and Scope

This wiki page covers Axolotl's high-performance custom kernel integrations, focusing on Triton-based LoRA/DoRA adapters, activation function fusions (SwiGLU, GeGLU), Gemma 4 fused attention/RoPE, and optimized Mixture of Experts (MoE) execution via **ScatterMoE** and **SonicMoE**. It details implementation mechanics, configuration handling through `KernelsArgs`, dynamic autotuning collection, and the orchestration provided by `KernelsPlugin`.

---

## Custom LoRA & DoRA Kernels

Axolotl implements optimized Triton kernels for LoRA and DoRA that fuse matrix multiplications, scaling, and bias additions to minimize kernel launch overhead and intermediate VRAM allocations. 

### Parameter Extraction and Quantization Integration
The core parameters are extracted via `get_lora_parameters` [src/axolotl/kernels/lora.py:100-190](), which inspects projection modules to retrieve base weight tensors `W`, biases `b`, quantization states (`quant_state`), LoRA matrices `A` and `B`, scaling factors `s`, and DoRA magnitude vectors. For FSDP2 compatibility, DTensors are explicitly unshaded before computation [src/axolotl/kernels/lora.py:160-163](). Dequantization of quantized base weights (such as NF4 via bitsandbytes or blockwise FP8) is coordinated through `dequantize` [src/axolotl/kernels/quantize.py:181-198]() and custom autograd operations [src/axolotl/kernels/quantize.py:104-120]().

### Monkey Patching and Forward Flow
To substitute standard Hugging Face/PEFT forward passes with custom Triton kernels, Axolotl uses `patch_self_attn_lora` [src/axolotl/monkeypatch/lora_kernels.py:202-243]() (see implementation in `src/axolotl/monkeypatch/lora_kernels.py`). The patching mechanism inspects the model configuration via `get_attention_cls_from_config` [src/axolotl/monkeypatch/lora_kernels.py:155-186]() and replaces attention projection methods with optimized wrappers (`apply_lora_qkv`, `apply_o`) [src/axolotl/monkeypatch/lora_kernels.py:40-92]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["LoRA Attention Forward"]
        NL2["Triton QKV Fusion"]
    end

    subgraph "Code Entity Space"
        CE1["patch_self_attn_lora(cfg)"] --> CE2["get_attention_cls_from_config(cfg)"]
        CE2 --> CE3["apply_qkv(hidden_states)"]
        CE3 --> CE4["apply_lora_qkv()"]
        CE4 --> CE5["matmul_lora()"]
    end

    NL1 -.-> CE1
    NL2 -.-> CE4
```
*Diagram: Bridging natural language LoRA attention concepts to code symbols in `src/axolotl/monkeypatch/lora_kernels.py` and `src/axolotl/kernels/lora.py`.*

Sources: [src/axolotl/kernels/lora.py:100-190](), [src/axolotl/kernels/quantize.py:104-198](), [src/axolotl/monkeypatch/lora_kernels.py:40-243]()

---

## MoE Kernels (ScatterMoE & SonicMoE)

Mixture of Experts layers are accelerated via two primary backends registered into Transformers' `ExpertsInterface` [src/axolotl/integrations/kernels/README.md:6-12]().

### ScatterMoE with LoRA
ScatterMoE utilizes scatter-to-scatter Triton kernels to avoid padding overhead [src/axolotl/integrations/kernels/README.md:14](). 
* **`ScatterMoELoRA`**: Defined in `src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_linear_lora.py`, this `torch.autograd.Function` implements fused forward and backward passes where expert weights `W` are frozen, and gradients are calculated exclusively for LoRA adapters `A` and `B` [src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_linear_lora.py:43-51]().
* **Token Rounding**: `round_expert_counts` pads per-expert token counts to multiples of `BLOCK_M` (128) to eliminate partial-tile efficiency loss during backward passes [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py:90-103]().
* **Large-scale Indexing**: Automatic detection via `_needs_int64_indices` ensures that pointer-offset calculations switch to 64-bit integers when token counts or hidden dimensions exceed `INT_MAX` [src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_experts.py:33-40]().

### SonicMoE Routing and Materialization
SonicMoE targets NVIDIA Hopper (`sm_90`) and Blackwell (`sm_100+`) GPUs using CUTLASS and cute-DSL kernels [src/axolotl/integrations/kernels/plugin.py:20-37]().
* **LoRA Materialization**: For dense BF16 experts, `sonicmoe_experts_forward_with_lora` materializes the effective expert weight `W_eff = W + scaling * (B @ A)` inside `MoELoRAMaterialize` before invoking the CUTLASS kernel [src/axolotl/integrations/kernels/libs/sonicmoe/experts.py:148-164]().
* **Hardware Validation**: `_check_sonicmoe_gpu_compat` validates compute capabilities and automatically configures environment variables like `USE_QUACK_GEMM=1` on Blackwell architectures [src/axolotl/integrations/kernels/plugin.py:20-43]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_MoE["MoE Expert Dispatch"]
        NL_Scatter["ScatterMoE LoRA Training"]
        NL_Sonic["SonicMoE CUTLASS GEMM"]
    end

    subgraph "Code Entity Space"
        CP["KernelsPlugin.pre_model_load"] --> EI["ExpertsInterface"]
        EI --> SML["ScatterMoELoRA"]
        EI --> SFW["sonicmoe_experts_forward_with_lora"]
        SML --> OPS["scatter2scatter_lora"]
        SFW --> MEM["MoELoRAMaterialize"]
    end

    NL_MoE -.-> CP
    NL_Scatter -.-> SML
    NL_Sonic -.-> SFW
```
*Diagram: Mapping MoE execution abstractions to `KernelsPlugin`, `ScatterMoELoRA`, and `sonicmoe_experts_forward_with_lora`.*

Sources: [src/axolotl/integrations/kernels/plugin.py:20-159](), [src/axolotl/integrations/kernels/libs/scattermoe_lora/parallel_linear_lora.py:43-123](), [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py:90-103](), [src/axolotl/integrations/kernels/libs/sonicmoe/experts.py:148-164]()

---

## Autotuning and Telemetry Collection

To prevent frequent recompilation churn during sequence length variations or imbalanced distributed routing, Triton kernels utilize bucketed configuration dimensions [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py:59-74](). 
* **Bucketing (`_bucket_m`)**: The `M` dimension (token count) is bucketed at coarse intervals (e.g., granularity of 1024 or 131072 for expert-parallel regimes) to stabilize autotune cache keys across ranks [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py:59-74]().
* **Cache Inspection (`collect_autotune_configs`)**: The module `src/axolotl/integrations/kernels/autotune_collector.py` scans `sys.modules` for decorated `@triton.autotune` instances, extracts their `.cache` dictionaries, and formats selected block sizes, thread counts (`num_warps`), and pipeline stages into structured metadata without external telemetry dependencies [src/axolotl/integrations/kernels/autotune_collector.py:5-138]().

Sources: [src/axolotl/integrations/kernels/libs/scattermoe_lora/kernels/lora_ops.py:59-74](), [src/axolotl/integrations/kernels/autotune_collector.py:5-138]()

---

## Configuration System (`KernelsArgs`)

Kernel behavior is governed by the `KernelsArgs` Pydantic model located in `src/axolotl/integrations/kernels/args.py` [src/axolotl/integrations/kernels/args.py:34-101](). Key configuration attributes include:
* `expert_backend`: High-level capability selector supporting `scattermoe`, `sonicmoe`, `eager`, or `builtin` [src/axolotl/integrations/kernels/args.py:38]()
* `nonexpert_quantization`: Policy for non-expert linear layers (`none`, `bf16`, `fp8_blockwise`, `nf4`) [src/axolotl/integrations/kernels/args.py:41]()
* `moe_grouped_backend`: Selection for grouped NVFP4 base GEMM backends (`auto`, `marlin`, `cutlass`, `deepgemm`) [src/axolotl/integrations/kernels/args.py:44]()
* `nvfp4_merge_aware`: Enables format-preserving merge-aware training for NVFP4 checkpoints using QAT simulation on expert adapters [src/axolotl/integrations/kernels/args.py:92-96]()

Sources: [src/axolotl/integrations/kernels/args.py:34-101]()

---

# Page: Model Support Registry & New Architectures

# Model Support Registry & New Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/model_architectures.md](docs/agents/model_architectures.md)
- [examples/falcon-h1/falcon-h1-1b-qlora-cp.yaml](examples/falcon-h1/falcon-h1-1b-qlora-cp.yaml)
- [examples/mamba/config.yml](examples/mamba/config.yml)
- [examples/nemotron-h/120b-a12b-qlora.yaml](examples/nemotron-h/120b-a12b-qlora.yaml)
- [examples/nemotron-h/README.md](examples/nemotron-h/README.md)
- [examples/nemotron-h/nano-30b-a3b-qlora-cp.yaml](examples/nemotron-h/nano-30b-a3b-qlora-cp.yaml)
- [examples/nemotron-h/nano-30b-a3b-qlora.yaml](examples/nemotron-h/nano-30b-a3b-qlora.yaml)
- [examples/nemotron-h/nemotron-3_5-lightning-30b-a3b-qlora.yaml](examples/nemotron-h/nemotron-3_5-lightning-30b-a3b-qlora.yaml)
- [src/axolotl/integrations/liger/models/glm4_moe_lite.py](src/axolotl/integrations/liger/models/glm4_moe_lite.py)
- [src/axolotl/kernels/glm4_moe_lite.py](src/axolotl/kernels/glm4_moe_lite.py)
- [src/axolotl/model_support/glm4_moe_lite/__init__.py](src/axolotl/model_support/glm4_moe_lite/__init__.py)
- [src/axolotl/monkeypatch/models/falcon_h1/__init__.py](src/axolotl/monkeypatch/models/falcon_h1/__init__.py)
- [src/axolotl/monkeypatch/models/falcon_h1/modeling.py](src/axolotl/monkeypatch/models/falcon_h1/modeling.py)
- [src/axolotl/monkeypatch/models/gemma4/fused_attn.py](src/axolotl/monkeypatch/models/gemma4/fused_attn.py)
- [src/axolotl/monkeypatch/models/glm4_moe_lite/__init__.py](src/axolotl/monkeypatch/models/glm4_moe_lite/__init__.py)
- [src/axolotl/monkeypatch/models/glm4_moe_lite/fused_attn.py](src/axolotl/monkeypatch/models/glm4_moe_lite/fused_attn.py)
- [src/axolotl/monkeypatch/models/granitemoehybrid/__init__.py](src/axolotl/monkeypatch/models/granitemoehybrid/__init__.py)
- [src/axolotl/monkeypatch/models/granitemoehybrid/modeling.py](src/axolotl/monkeypatch/models/granitemoehybrid/modeling.py)
- [src/axolotl/monkeypatch/models/mamba/modeling.py](src/axolotl/monkeypatch/models/mamba/modeling.py)
- [src/axolotl/monkeypatch/models/mamba_utils.py](src/axolotl/monkeypatch/models/mamba_utils.py)
- [src/axolotl/monkeypatch/models/nemotron_h/__init__.py](src/axolotl/monkeypatch/models/nemotron_h/__init__.py)
- [src/axolotl/monkeypatch/models/nemotron_h/modeling.py](src/axolotl/monkeypatch/models/nemotron_h/modeling.py)
- [tests/e2e/test_mamba.py](tests/e2e/test_mamba.py)
- [tests/monkeypatch/test_gemma4_fused_attn.py](tests/monkeypatch/test_gemma4_fused_attn.py)
- [tests/monkeypatch/test_gemma4_fused_attn_patch.py](tests/monkeypatch/test_gemma4_fused_attn_patch.py)
- [tests/monkeypatch/test_mamba_packing_patch.py](tests/monkeypatch/test_mamba_packing_patch.py)

</details>



## Purpose and Scope

This page details how Axolotl integrates, registers, and patches new model architectures. It covers the `model_support/` configuration profiles, the modular monkeypatch architecture under `monkeypatch/models/` (addressing hybrid models like Gemma4, Nemotron-H, Mamba/Mamba2, and GLM MoE variants), and the developer agent workflow documented in `docs/agents/` for adding new model families.

---

## 1. Model Support Registry & Configuration Profiles (`model_support/`)

Axolotl uses model support profiles and registries to normalize configuration parameters, auto-detect model requirements (such as gradient checkpointing reentrant flags or unused parameter states in DDP), and route architectures to the correct monkeypatch managers during model loading.

When a base model is specified in a configuration YAML, Axolotl inspects the configuration metadata and `model_type` from the Hugging Face `config.json`. The registry maps these identifiers to architecture-specific adjustments, ensuring specialized layers (like shared KV states or state-space model mixers) are correctly wired prior to training or PEFT adapter attachment.

```mermaid
graph TD
    A["UserYAMLConfig"] --> B["validate_config"]
    B --> C["normalize_config"]
    C --> D["ModelLoader"]
    D --> E["ModelSupportRegistry"]
    E --> F["PatchManager"]
    F --> G["Gemma4TextDecoderLayer"]
    F --> H["NemotronHBlock"]
    F --> I["MambaMixer"]

    sub-graph Code Entities
        D
        E
        F
        G
        H
        I
    end
```

Sources: [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:1-192](), [src/axolotl/monkeypatch/models/nemotron_h/modeling.py:1-150]()

---

## 2. Monkeypatch Architecture (`monkeypatch/models/`)

The `axolotl.monkeypatch.models` namespace contains modular patches that adapt upstream Hugging Face model implementations for advanced optimization features like sample packing, context parallelism, fused Triton kernels, and memory-efficient gradient checkpointing.

### 2.1 Gemma 4 Fused Attention & Shared KV Side-Channels

Gemma 4 models (e.g., `google/gemma-4-26B-A4B`, `google/gemma-4-31B`) feature hybrid sliding-window and full-attention layers with partial rotary embedding factors (`partial_rotary_factor`). To eliminate intermediate tensor allocations from `rotate_half` and `apply_rotary_pos_emb`, Axolotl provides a fused Triton kernel monkeypatch [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:1-11]().

To prevent memory leaks during gradient checkpointing with shared KV layers (PR #3611), the patch utilizes a module-level dictionary side-channel `_GEMMA4_SHARED_KV_STORE` rather than passing shared states through keyword arguments that get pinned by partial execution [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:21-31]().

```python
# Conceptual data flow in Gemma 4 fused forward patch
_GEMMA4_SHARED_KV_STORE: dict = {"store": None}
```

The decoder layer call is wrapped to strip and manage `shared_kv_states` dynamically:
- `_patch_decoder_layer_call()` intercepts `Gemma4TextDecoderLayer.__call__`, popping `shared_kv_states` and storing them in the module-level side channel before invoking the original forward method [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:171-191]().
- `_make_fused_forward()` replaces `Gemma4TextAttention.forward` with a fused routine executing `fused_rms_norm_rope` and managing shared key-value read/store keys [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:47-168]().

Sources: [src/axolotl/monkeypatch/models/gemma4/fused_attn.py:1-192](), [tests/monkeypatch/test_gemma4_fused_attn.py:1-198]()

### 2.2 Mamba & Mamba2 Sample Packing & Context Parallelism (`mamba_utils.py`)

Pure state-space models (Mamba, Mamba2, Falcon-Mamba) and hybrid models require specialized handling for sample packing because standard position IDs are absent or need translation into `seq_idx` arrays for underlying selective scan kernels.

```mermaid
graph TD
    A["PositionIdsTensor[B, T]"] --> B["get_seq_idx"]
    B --> C["SeqIdxTensor[B, T]"]
    C --> D["Mamba2SSMKernel"]
    
    sub-graph Context Parallelism
        E["ring_shift_ssm_state"] --> F["mamba2_cp_correction"]
    end
    
    D --> F
```

- `get_seq_idx(position_ids)` converts `[B, T]` position IDs into an `int32` sequence index tensor [src/axolotl/monkeypatch/models/mamba_utils.py:16-31](). It normalizes chunks starting mid-sample under context parallelism by subtracting the first element of the cumulative sum rather than standard zero-indexing [src/axolotl/monkeypatch/models/mamba_utils.py:16-31]().
- `ring_shift_ssm_state(h_final)` handles peer-to-peer ring communication across context parallel ranks, exchanging final hidden states `h_final` via synchronous `dist.batch_isend_irecv` [src/axolotl/monkeypatch/models/mamba_utils.py:57-96]().
- `mamba2_cp_correction(...)` analytically adds the contribution of the previous rank's SSM state (`h_prev`) across cumulative transitions (`decay = torch.exp(cum_A)`), while masking out updates where `seq_idx > 0` to prevent data leakage across packed sequence boundaries [src/axolotl/monkeypatch/models/mamba_utils.py:98-178]().

Sources: [src/axolotl/monkeypatch/models/mamba_utils.py:1-178](), [src/axolotl/monkeypatch/models/mamba/modeling.py:1-184]()

### 2.3 Nemotron-H Hybrid Model Patching

Nemotron-H (`model_type: nemotron_h`) combines Mamba2 SSM mixers, sparse attention, and Mixture-of-Experts (MoE) blocks [src/axolotl/monkeypatch/models/nemotron_h/modeling.py:1-9](). 
- `patch_nemotron_h_modeling_packing()` injects `seq_idx` threading into `NemotronHBlock` forward passes for linear attention mixer layers [src/axolotl/monkeypatch/models/nemotron_h/modeling.py:71-150]().
- `guard_nemotron_h_fused_scan()` intercepts `mamba2_split_conv1d_scan_combined` calls, returning `None` (falling back to uncombined conv/chunk-scan paths) whenever context parallelism is active or weights are quantized (e.g., via BitsAndBytes), as fused kernels cannot surface final SSM states required by CP corrections [src/axolotl/monkeypatch/models/nemotron_h/modeling.py:32-59]().

Sources: [src/axolotl/monkeypatch/models/nemotron_h/modeling.py:1-150](), [examples/nemotron-h/README.md:1-63]()

### 2.4 GLM MoE Lite & Custom Kernels

Architectures like `glm4_moe_lite` integrate Liger kernel optimizations (RMSNorm, SwiGLU, rotary embeddings) with specialized MoE routing backends (such as SonicMoE or ScatterMoE). 
- Fused attention implementations handle partial rotary embeddings and MLA (Multi-head Latent Attention) Q/K/V assembly while preserving packed-sequence metadata.
- Routed experts utilize custom grouped GEMM kernels, while dense/shared projections map directly to standard linear or LoRA parameter targets.

Sources: [docs/agents/model_architectures.md:68-89]()

---

## 3. Agent Documentation & New Model Integration Workflow (`docs/agents/`)

When contributing a new architecture or debugging training failures on specific model families, Axolotl developers consult the agent references located in `docs/agents/model_architectures.md` [docs/agents/model_architectures.md:1-4]().

### VLM & Multimodal Quick Start Rules
All Vision-Language Models (VLMs) and wrapped multimodal architectures mandate specific baseline configuration adjustments:
```yaml
processor_type: AutoProcessor
skip_prepare_dataset: true
remove_unused_columns: false
sample_packing: false
```[docs/agents/model_architectures.md:7-13]()

### Decision Tree for New Model Integration
1. **Multimodal Encoders**: If the model has vision/audio encoders, set `freeze_mm_modules: true` for text-only fine-tuning and restrict `lora_target_modules` regex patterns to the language backbone [docs/agents/model_architectures.md:15-21]().
2. **MoE Expert Targets**: For Mixture-of-Experts models where experts are stored as 3D parameter tensors rather than `nn.Linear` modules (e.g., `experts.gate_up_proj`, `experts.down_proj`), configure `lora_target_parameters` instead of `lora_target_modules` [docs/agents/model_architectures.md:23-26]() and evaluate ScatterMoE kernel integration for training speedups [docs/agents/model_architectures.md:46-63]().
3. **Gradient Checkpointing Compatibility**: Ensure non-reentrant gradient checkpointing (`use_reentrant: false`) is enforced for architectures containing shared per-layer normalization weights or complex module wrapping [docs/agents/model_architectures.md:101-103]().

Sources: [docs/agents/model_architectures.md:1-181]()

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug-report.yaml](.github/ISSUE_TEMPLATE/bug-report.yaml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs.yml](.github/ISSUE_TEMPLATE/docs.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yaml](.github/ISSUE_TEMPLATE/feature-request.yaml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [cicd/cicd.sh](cicd/cicd.sh)
- [cicd/cicd_cuda_kernels.sh](cicd/cicd_cuda_kernels.sh)
- [cicd/multigpu.sh](cicd/multigpu.sh)

</details>



This page serves as a high-level guide for developers contributing to Axolotl. It outlines the foundational development practices, quality checks, continuous integration pipelines, testing architectures, and telemetry utilities. 

For detailed information on specific topics, refer to the following child pages:
- **[Development Workflow](#9.1)** — Detailed environment setup, pre-commit hooks, linting with `ruff`, type checking with `mypy`, bandit security scanning, debugging, and agent-docs for AI-assisted development.
- **[CI/CD Pipeline](#9.2)** — GitHub Actions workflows, Docker image builds, test matrix configurations, PyPI release process, nightly builds, and codecov integration.
- **[Testing Framework](#9.3)** — Test organization (unit, integration, E2E, patched, solo), Modal GPU runners, multi-GPU test scenarios, HuggingFace cache CDN extraction, and test fixtures.
- **[Telemetry & Benchmarking](#9.4)** — `TelemetryManager` event tracking, opt-out flags, whitelists, runtime metrics callbacks, and GPU memory benchmarking utilities.

---

## Development Workflow Overview

Axolotl uses modern tooling like `uv` for fast dependency management and virtual environment creation [.github/CONTRIBUTING.md:37-40](). Contributors are expected to install the package in editable mode with development and testing dependencies, and configure `pre-commit` hooks to enforce styling, typing, and security standards before submitting changes [.github/CONTRIBUTING.md:38-41]().

AI-assisted contributions and copilots are supported under strict guidelines requiring human review of the complete diff and transparent disclosure of tools used [.github/CONTRIBUTING.md:102-112](). 

### Development Infrastructure Map

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Environment Setup"
        "Code Linting"
        "Security Scanning"
    end

    subgraph "Code_Entity_Space"
        uv_venv["uv venv"]
        ruff_bin["ruff"]
        bandit_bin["bandit"]
        mypy_bin["mypy"]
    end

    "Environment Setup" --- uv_venv
    "Code Linting" --- ruff_bin
    "Code Linting" --- mypy_bin
    "Security Scanning" --- bandit_bin
```

For details, see [Development Workflow](#9.1).

Sources: [.github/CONTRIBUTING.md:33-45](), [.github/CONTRIBUTING.md:102-112]()

---

## CI/CD Pipeline Overview

The CI/CD pipeline validates every pull request across a matrix of Python and PyTorch versions [url: .github/CONTRIBUTING.md](). Automated scripts such as `cicd/cicd.sh` and `cicd/multigpu.sh` orchestrate single-GPU, multi-GPU, kernel parity, and integration test suites, uploading code coverage metrics to Codecov [cicd/cicd.sh:16-72](), [cicd/multigpu.sh:26-64]().

Docker image builds and scheduled nightly releases ensure that cloud runners have pre-built environments containing necessary CUDA extensions and HuggingFace assets.

For details, see [CI/CD Pipeline](#9.2).

Sources: [cicd/cicd.sh:1-72](), [cicd/multigpu.sh:1-64]()

---

## Testing Framework Overview

Axolotl organizes tests into clear boundaries: unit tests, patched model tests, integration tests, E2E single-GPU runs, and multi-GPU scenarios. GPU-dependent tests are isolated using pytest markers (e.g., `@pytest.mark.gpu`) and executed on specialized runners [.github/CONTRIBUTING.md:47-87]().

Shared HuggingFace model caches are fetched via CDN scripts to accelerate remote CI runners without redundant network overhead [cicd/multigpu.sh:7-22]().

### Testing Architecture Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Unit Test Suite"
        "GPU Integration"
        "Multi-GPU Scenario"
    end

    subgraph "Code_Entity_Space"
        pytest_unit["pytest tests/ (CPU/General)"]
        pytest_e2e["pytest tests/e2e/"]
        multigpu_script["cicd/multigpu.sh"]
    end

    "Unit Test Suite" --- pytest_unit
    "GPU Integration" --- pytest_e2e
    "Multi-GPU Scenario" --- multigpu_script
```

For details, see [Testing Framework](#9.3).

Sources: [.github/CONTRIBUTING.md:47-87](), [cicd/cicd.sh:16-70](), [cicd/multigpu.sh:26-64]()

---

## Telemetry & Benchmarking Overview

Axolotl incorporates telemetry tracking to understand usage patterns and diagnose performance bottlenecks across training runs. The `TelemetryManager` records event metrics while respecting user opt-out flags and whitelists. In addition, benchmarking utilities monitor GPU memory usage and throughput during intensive fine-tuning jobs.

For details, see [Telemetry & Benchmarking](#9.4).

Sources: [AGENTS.md:29-47]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit](.bandit)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.mypy.ini](.mypy.ini)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [cicd/cicd.sh](cicd/cicd.sh)
- [cicd/cicd_cuda_kernels.sh](cicd/cicd_cuda_kernels.sh)
- [cicd/multigpu.sh](cicd/multigpu.sh)
- [devtools/dev_chat_template.yml](devtools/dev_chat_template.yml)
- [docs/debugging.qmd](docs/debugging.qmd)
- [scripts/motd](scripts/motd)
- [src/axolotl/core/trainers/prm/LICENSE](src/axolotl/core/trainers/prm/LICENSE)
- [src/axolotl/core/trainers/prm/NOTICE](src/axolotl/core/trainers/prm/NOTICE)
- [src/axolotl/monkeypatch/llama_attn_hijack_flash.py](src/axolotl/monkeypatch/llama_attn_hijack_flash.py)
- [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py](src/axolotl/monkeypatch/llama_attn_hijack_xformers.py)
- [src/axolotl/monkeypatch/mistral_attn_hijack_flash.py](src/axolotl/monkeypatch/mistral_attn_hijack_flash.py)

</details>



This page documents the development workflow for contributors to the Axolotl project, including environment setup, pre-commit hooks, static analysis tools (`ruff`, `mypy`, `bandit`), debugging practices, and `agent-docs` for AI-assisted development.

## Overview

The Axolotl development workflow enforces code quality through automated tooling and a comprehensive testing pipeline. The workflow consists of:

- **Pre-commit hooks** for immediate feedback during development.
- **Local testing** with `pytest`.
- **Static Analysis** using `ruff` for linting/formatting, `mypy` for type checking, and `bandit` for security.
- **AI-Assisted Development** via `agent-docs` for LLM context and strict contributor guardrails.
- **Docker-based E2E testing** on GPU runners.

All quality checks must pass before code can be merged to the `main` branch.

Sources: [.github/CONTRIBUTING.md:1-113](), [.pre-commit-config.yaml:1-45]()

## Development Environment Setup

### Installation for Development

Axolotl uses `uv` as its primary package manager for development. Setup involves creating a virtual environment and installing the project in editable mode with development and test extras `[.github/CONTRIBUTING.md:37-41]()`.

```bash
# Install axolotl + dev and test dependencies
export UV_TORCH_BACKEND=cu128  # or cu130
uv venv --no-project --relocatable
source .venv/bin/activate
uv pip install --no-build-isolation -e '.[deepspeed]' --group dev --group test
pre-commit install
```

Sources: [.github/CONTRIBUTING.md:34-45]()

### Testing Infrastructure

Axolotl maintains a rigorous testing suite divided into CPU unit tests, GPU end-to-end tests (`cicd/cicd.sh`), and multi-gpu configurations (`cicd/multigpu.sh`) `[cicd/cicd.sh:1-73]`, `[cicd/multigpu.sh:1-64]()`.

*   **CPU Suite**: Run locally using `pytest -m "not slow"` `[.github/CONTRIBUTING.md:47-51]()`.
*   **GPU Suite**: Requires NVIDIA hardware and is executed via scripts like `cicd/cicd.sh` or inside official Docker runners `[.github/CONTRIBUTING.md:53-61]`, `[cicd/cicd.sh:1-72]()`.
*   **Kernel Tests**: Isolated kernel parity and performance tests run via `cicd/cicd_cuda_kernels.sh` `[cicd/cicd_cuda_kernels.sh:1-27]()`.

Sources: [.github/CONTRIBUTING.md:47-90](), [cicd/cicd.sh:1-72](), [cicd/multigpu.sh:1-64]()

## Code Quality Tools

### Pre-commit Hook Configuration

Axolotl uses pre-commit hooks to enforce code quality standards before commits. The configuration is defined in `[.pre-commit-config.yaml:1-45]()`.

```mermaid
graph LR
    subgraph "git_commit"
        Commit["git commit"]
    end

    subgraph "pre_commit_hooks"
        PreCommit["pre-commit run"]
        YAML["check-yaml"]
        EOF["end-of-file-fixer"]
        Trailing["trailing-whitespace"]
        NoCommit["no-commit-to-branch"]
        Ruff["ruff --fix"]
        RuffFormat["ruff-format"]
        MyPy["mypy"]
        Bandit["bandit"]
        CLI_Check["check-cli-config-options"]
    end
    
    Commit --> PreCommit
    PreCommit --> YAML
    PreCommit --> EOF
    PreCommit --> Trailing
    PreCommit --> NoCommit
    PreCommit --> Ruff
    PreCommit --> RuffFormat
    PreCommit --> MyPy
    PreCommit --> Bandit
    PreCommit --> CLI_Check
    
    YAML --> Pass{"All Pass?"}
    EOF --> Pass
    Trailing --> Pass
    NoCommit --> Pass
    Ruff --> Pass
    RuffFormat --> Pass
    MyPy --> Pass
    Bandit --> Pass
    CLI_Check --> Pass
    
    Pass -->|Yes| CommitSuccess["Commit Successful"]
    Pass -->|No| CommitFail["Commit Blocked"]
```

**Diagram: Pre-commit Hook Execution Flow**

Sources: [.pre-commit-config.yaml:1-45]()

### Ruff Linting and Formatting

The project uses `ruff` (version 0.15.8) for both linting and code formatting (`.pre-commit-config.yaml`). It runs with `--fix` during pre-commit to automatically resolve style deviations.

Sources: [.pre-commit-config.yaml:15-20]()

### Type Checking with MyPy

MyPy performs static type checking governed by `[.mypy.ini:1-71]()`. It integrates `pydantic.mypy` and explicitly ignores missing imports or dynamic model monkeypatches.

| Module Pattern | Reason |
|---------------|--------|
| `axolotl.monkeypatch.*` | Dynamic runtime modifications `[.mypy.ini:8-9]()` |
| `axolotl.core.trainers.prm.*` | Specialized PRM trainer code `[.mypy.ini:11-12]()` |
| `axolotl.integrations.kernels.libs.*` | Triton/CuTe DSL kernels not statically analyzable `[.mypy.ini:24-26]()` |

Sources: [.mypy.ini:1-71](), [.pre-commit-config.yaml:21-29]()

### Security Scanning with Bandit

Bandit performs security-focused static analysis using the configuration specified in `.bandit` `[.pre-commit-config.yaml:30-37]()`.

Sources: [.pre-commit-config.yaml:30-37]()

## AI-Assisted Development & Agent-Docs

Axolotl provides structured guidance for AI agents and human contributors via `AGENTS.md` and bundled agent reference documents.

- **Intent & Review Policy**: Contributions assisted by AI require clear project alignment, user adoption context or maintainer direction, and mandatory human review of the diff before opening pull requests `[AGENTS.md:5-21]`, `[.github/CONTRIBUTING.md:102-113]()`.
- **CLI Utilities**: The command `axolotl agent-docs` provides context-specific documentation for features like GRPO, SFT, and model architectures `[AGENTS.md:44-46]()`.

Sources: [AGENTS.md:1-68](), [.github/CONTRIBUTING.md:102-113]()

## Code Entity Mapping

The following diagram maps development workflow components and quality control mechanisms to underlying code symbols and configuration files.

```mermaid
classDiagram
    class DeveloperWorkflow {
        +uv venv
        +pre-commit install
        +pytest tests/
    }
    class QualityConfig {
        +.pre-commit-config.yaml
        +.mypy.ini
        +.bandit
    }
    class AttentionMonkeypatch {
        +hijack_llama_attention()
        +xformers_forward()
        +patch_fa_llama_cross_entropy()
    }
    class CrossEntropyPatch {
        +patch_mistral_cross_entropy()
        +fa2_fixed_cross_entropy()
    }

    DeveloperWorkflow ..> QualityConfig : "Enforced by"
    AttentionMonkeypatch ..> QualityConfig : "Ignored by MyPy (Dynamic)"
    CrossEntropyPatch ..> AttentionMonkeypatch : "Optimizes Training"
```

**Diagram: Development Workflow Entity Mapping**

Sources: [.pre-commit-config.yaml:1-45](), [.mypy.ini:1-71](), [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-24](), [src/axolotl/monkeypatch/mistral_attn_hijack_flash.py:12-18]()

## Specialized Workflows: Monkeypatching

Axolotl utilizes runtime monkeypatching to swap standard attention mechanisms with highly optimized CUDA kernels such as FlashAttention and xFormers `[src/axolotl/monkeypatch/llama_attn_hijack_flash.py:47-73]`, `[src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-25]()`.

```mermaid
sequenceDiagram
    participant Config as YAML_Config
    participant Loader as ModelLoader
    participant Patch as PatchManager
    participant Hijack as xformers_forward

    Config->>Loader: load base_model & tokenizer
    Loader->>Patch: apply attention backend patches
    Patch->>Hijack: replace LlamaAttention.forward
    Hijack->>Hijack: execute memory_efficient_attention()
```

**Diagram: Attention Monkeypatching Sequence**

Sources: [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:23-25](), [src/axolotl/monkeypatch/llama_attn_hijack_xformers.py:120-131]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/base.yml](.github/workflows/base.yml)
- [.github/workflows/docker-e2e-jobs.yml](.github/workflows/docker-e2e-jobs.yml)
- [.github/workflows/docker-e2e.yml](.github/workflows/docker-e2e.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/gpu-label.yml](.github/workflows/gpu-label.yml)
- [.github/workflows/gpu-pr-gate.yml](.github/workflows/gpu-pr-gate.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/multi-gpu-e2e-jobs.yml](.github/workflows/multi-gpu-e2e-jobs.yml)
- [.github/workflows/multi-gpu-e2e.yml](.github/workflows/multi-gpu-e2e.yml)
- [.github/workflows/nightlies.yml](.github/workflows/nightlies.yml)
- [.github/workflows/precommit-autoupdate.yml](.github/workflows/precommit-autoupdate.yml)
- [.github/workflows/preview-docs.yml](.github/workflows/preview-docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/testmon-baseline.yml](.github/workflows/testmon-baseline.yml)
- [.github/workflows/testmon-cpu.yml](.github/workflows/testmon-cpu.yml)
- [.github/workflows/tests-nightly.yml](.github/workflows/tests-nightly.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [MANIFEST.in](MANIFEST.in)
- [codecov.yml](codecov.yml)
- [docker/Dockerfile-uv-base](docker/Dockerfile-uv-base)
- [pyproject.toml](pyproject.toml)

</details>



This document describes Axolotl's continuous integration and continuous deployment infrastructure. The CI/CD pipeline enforces code quality through pre-commit hooks, runs comprehensive test suites across multiple PyTorch and CUDA versions, builds Docker images in a multi-stage hierarchy using `uv`, and executes GPU-intensive end-to-end tests on cloud infrastructure.

For information about local development setup and pre-commit hooks, see [9.1 Development Workflow](). For details about the test framework structure and writing new tests, see [9.3 Testing Framework]().

## Overview

Axolotl's CI/CD system consists of several primary GitHub Actions workflows that handle different aspects of the development lifecycle:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `tests.yml` | Push to main, PRs, merge_group | Unit tests, Matrix testing (Py3.12/3.14, PyTorch 2.13.0/2.14.1) |
| `main.yml` | Push to main, tags | Build and publish Docker images (`axolotl-uv` & `axolotl-cloud-uv`) |
| `base.yml` | Changes to base Dockerfiles | Build base Docker images (`axolotl-base-uv`) |
| `tests-nightly.yml` | Daily schedule, manual | Test against upstream main branches (HF Transformers, PEFT, TRL, etc.) |
| `multi-gpu-e2e.yml` | Bi-weekly schedule, manual | Multi-GPU distributed training tests via Modal |
| `nightlies.yml` | Daily schedule, manual | Build nightly Docker images |
| `pypi.yml` | Version tags (`v*`), manual | Publish source distribution and wheel to PyPI via trusted publishing |

**Sources:** [.github/workflows/tests.yml:1-24](), [.github/workflows/main.yml:1-10](), [.github/workflows/base.yml:1-15](), [.github/workflows/pypi.yml:1-8]()

## GitHub Actions Workflows

### Test Workflow Architecture

The `tests.yml` workflow implements a multi-stage testing pipeline designed to catch regressions early and optimize resource usage across CPU and GPU environments [.github/workflows/tests.yml:1-182]().

```mermaid
graph TB
    subgraph "Trigger_Events"
        Push["PushToMain"]
        PR["PullRequest"]
        Manual["WorkflowDispatch"]
        MergeGroup["MergeGroup"]
    end
    
    subgraph "tests_yml_Jobs"
        PreCommit["pre-commit<br/>.github/workflows/tests.yml:40"]
        PrimeCache["prime-cdn-s3-cache<br/>.github/workflows/tests.yml:58"]
        PyTest["pytest<br/>.github/workflows/tests.yml:77"]
        DistCPU["distributed-cpu<br/>.github/workflows/tests.yml:69"]
    end
    
    Push --> PreCommit
    PR --> PreCommit
    MergeGroup --> PreCommit
    Manual --> PreCommit
    
    PreCommit --> PrimeCache
    PrimeCache --> PyTest
    PrimeCache --> DistCPU
```

**Workflow: tests.yml**

The primary test workflow implements the following stages:

1. **Pre-commit stage** ([.github/workflows/tests.yml:40-57]()): Runs on `ubuntu-latest`, executing linting and checks via `pre-commit/action` while skipping config checks that require an installed axolotl package.
2. **CDN Priming** ([.github/workflows/tests.yml:58-68]কারীর): Performs a range request to `axolotl-ci.b-cdn.net` to prime the HuggingFace cache CDN.
3. **Distributed CPU stage** ([.github/workflows/tests.yml:69-76]()): Executes distributed CPU tests via reusable workflow `distributed-cpu.yml`.
4. **PyTest stage** ([.github/workflows/tests.yml:77-176]()): Tests against a matrix of Python (`3.12`, `3.14`) and PyTorch versions (`2.13.0`, `2.14.1`), installing dependencies via `uv` and uploading coverage reports to Codecov [.github/workflows/tests.yml:82-90, 117-135, 169-175]().

**Sources:** [.github/workflows/tests.yml:1-182]()

### PyTest Job Configuration

The `pytest` job performs the following execution steps:

1. **Node Cleanup** ([.github/workflows/tests.yml:96-99]()): Removes unused toolchains and caches to optimize disk space.
2. **Cache Restoration** ([.github/workflows/tests.yml:105-110]()): Restores the HuggingFace cache from the S3/CDN archive using `unzstd`.
3. **Dependency Installation** ([.github/workflows/tests.yml:112-135]()): Installs pinned PyTorch versions, editable Axolotl with extras (`[modal,baseten,ringmaster]`), `cut-cross-entropy` via `scripts/cutcrossentropy_install.py --uv`, and test runners.
4. **Test Execution & Coverage** ([.github/workflows/tests.yml:156-164]()): Runs `pytest` partitioned across `tests/`, `tests/monkeypatch/`, `tests/patched/`, `tests/cli/`, `tests/utils/`, and `tests/integrations/`, generating consolidated coverage via `--cov=axolotl`.

**Sources:** [.github/workflows/tests.yml:77-176]()

## Docker Image Build Pipeline

### Image Hierarchy

Axolotl maintains a robust Docker hierarchy using `uv` across base, application, and cloud tiers [docker/Dockerfile-uv-base:1-51](), [.github/workflows/base.yml:24-115](), [.github/workflows/main.yml:19-150]().

```mermaid
graph TB
    subgraph "Base_Layer"
        BaseUVDF["docker/Dockerfile-uv-base"]
        BaseImg["axolotlai/axolotl-base-uv"]
    end
    
    subgraph "Application_Layer"
        AppUVDF["docker/Dockerfile-uv"]
        AppImg["axolotlai/axolotl-uv"]
    end
    
    subgraph "Cloud_Layer"
        CloudUVDF["docker/Dockerfile-cloud-uv"]
        CloudImg["axolotlai/axolotl-cloud-uv"]
    end
    
    BaseUVDF --> BaseImg
    BaseImg --> AppUVDF
    AppUVDF --> AppImg
    AppImg --> CloudUVDF
    CloudUVDF --> CloudImg
```

1. **Base Images (`base.yml`)**: Built from `docker/Dockerfile-uv-base`, supplying CUDA (`13.0.3`, `13.2.1`), Python (`3.12`, `3.14`), and PyTorch (`2.13.0`, `2.14.1`), along with precompiled `mamba_ssm` and `causal_conv1d` packages [.github/workflows/base.yml:34-74](), [docker/Dockerfile-uv-base:8-51]().
2. **Application Images (`main.yml`)**: Built from `docker/Dockerfile-uv`, packaging the `axolotl` library with core ML dependencies [.github/workflows/main.yml:19-97]().
3. **Cloud Images (`main.yml`)**: Built from `docker/Dockerfile-cloud-uv` to provide cloud provider integrations and runtime tooling [.github/workflows/main.yml:99-160]().

**Sources:** [.github/workflows/base.yml:24-115](), [.github/workflows/main.yml:19-160](), [docker/Dockerfile-uv-base:1-51]()

## Release Process & PyPI Publishing

### PyPI Publishing Workflow

When a version tag matching `v*` is pushed or triggered via `workflow_dispatch`, `pypi.yml` executes the release pipeline [.github/workflows/pypi.yml:1-8]().

```mermaid
graph LR
    subgraph "Release_Pipeline"
        Tag["PushTag v*"] --> Setup["setup_release<br/>.github/workflows/pypi.yml:12"]
        Setup --> Checkout["Checkout Code"]
        Checkout --> VersionSync["Update VERSION file<br/>.github/workflows/pypi.yml:60"]
        VersionSync --> Build["uv build (sdist/wheel)<br/>.github/workflows/pypi.yml:67"]
        Build --> Publish["pypa/gh-action-pypi-publish<br/>.github/workflows/pypi.yml:69"]
    end
```

1. **Release Creation** ([.github/workflows/pypi.yml:12-29]()): Uses GitHub CLI (`gh release create`) to create a release with auto-generated notes.
2. **Version Synchronization** ([.github/workflows/pypi.yml:60-62]()): Reads the Git tag, strips the leading `v`, and updates the root `VERSION` file, which `setuptools` reads dynamically via `pyproject.toml` (`version = { file = "VERSION" }`) [pyproject.toml:202-203]().
3. **Build & Publish** ([.github/workflows/pypi.yml:64-70]()): Runs `uv build` to construct source distributions and wheels, then publishes to PyPI using trusted publishing (OIDC `id-token: write`).

**Sources:** [.github/workflows/pypi.yml:1-70](), [pyproject.toml:202-203]()

## Nightly Testing & Upstream Sync

To guard against regressions in fast-moving upstream dependencies, Axolotl runs scheduled workflows:

1. **Upstream Nightly Tests** ([.github/workflows/tests-nightly.yml:1-117]()): Runs daily at 00:00 UTC, installing nightly `@main` branches of `transformers`, `peft`, `accelerate`, `trl`, `datasets`, and `kernels` over pinned base environments [.github/workflows/tests-nightly.yml:7-8, 108-116]().
2. **Nightly Docker Builds** (`nightlies.yml`): Builds and pushes daily container snapshots tagged with branch and date identifiers (`{{ branch }}-{{ date 'YYYYMMDD' }}`) [.github/workflows/nightlies.yml:1-120]().

**Sources:** [.github/workflows/tests-nightly.yml:1-143](), [.github/workflows/nightlies.yml:1-120]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/base.yml](.github/workflows/base.yml)
- [.github/workflows/docker-e2e.yml](.github/workflows/docker-e2e.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/multi-gpu-e2e.yml](.github/workflows/multi-gpu-e2e.yml)
- [.github/workflows/nightlies.yml](.github/workflows/nightlies.yml)
- [.github/workflows/precommit-autoupdate.yml](.github/workflows/precommit-autoupdate.yml)
- [.github/workflows/preview-docs.yml](.github/workflows/preview-docs.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [.github/workflows/tests-nightly.yml](.github/workflows/tests-nightly.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [MANIFEST.in](MANIFEST.in)
- [pyproject.toml](pyproject.toml)
- [tests/e2e/multigpu/patched/__init__.py](tests/e2e/multigpu/patched/__init__.py)
- [tests/e2e/multigpu/patched/test_sp.py](tests/e2e/multigpu/patched/test_sp.py)
- [tests/e2e/multigpu/solo/test_flex.py](tests/e2e/multigpu/solo/test_flex.py)
- [tests/e2e/multigpu/test_gemma3.py](tests/e2e/multigpu/test_gemma3.py)
- [tests/e2e/multigpu/test_llama.py](tests/e2e/multigpu/test_llama.py)
- [tests/e2e/multigpu/test_ray.py](tests/e2e/multigpu/test_ray.py)
- [tests/e2e/patched/test_4d_multipack_llama.py](tests/e2e/patched/test_4d_multipack_llama.py)
- [tests/e2e/patched/test_activation_checkpointing.py](tests/e2e/patched/test_activation_checkpointing.py)
- [tests/e2e/patched/test_fa_xentropy.py](tests/e2e/patched/test_fa_xentropy.py)
- [tests/e2e/patched/test_falcon_samplepack.py](tests/e2e/patched/test_falcon_samplepack.py)
- [tests/e2e/patched/test_fused_llama.py](tests/e2e/patched/test_fused_llama.py)
- [tests/e2e/patched/test_lora_llama_multipack.py](tests/e2e/patched/test_lora_llama_multipack.py)
- [tests/e2e/patched/test_mistral_samplepack.py](tests/e2e/patched/test_mistral_samplepack.py)
- [tests/e2e/patched/test_mixtral_samplepack.py](tests/e2e/patched/test_mixtral_samplepack.py)
- [tests/e2e/patched/test_model_patches.py](tests/e2e/patched/test_model_patches.py)
- [tests/e2e/patched/test_phi_multipack.py](tests/e2e/patched/test_phi_multipack.py)
- [tests/e2e/patched/test_resume.py](tests/e2e/patched/test_resume.py)
- [tests/e2e/solo/test_flex.py](tests/e2e/solo/test_flex.py)
- [tests/e2e/test_embeddings_lr.py](tests/e2e/test_embeddings_lr.py)
- [tests/e2e/test_falcon.py](tests/e2e/test_falcon.py)
- [tests/e2e/test_llama_pretrain.py](tests/e2e/test_llama_pretrain.py)
- [tests/e2e/test_lora_llama.py](tests/e2e/test_lora_llama.py)
- [tests/e2e/test_mistral.py](tests/e2e/test_mistral.py)
- [tests/e2e/test_packing_loss.py](tests/e2e/test_packing_loss.py)
- [tests/e2e/test_phi.py](tests/e2e/test_phi.py)
- [tests/e2e/utils.py](tests/e2e/utils.py)
- [tests/test_packed_pretraining.py](tests/test_packed_pretraining.py)
- [tests/utils/schemas/validation/test_flash_attn_availability.py](tests/utils/schemas/validation/test_flash_attn_availability.py)

</details>



## Purpose and Scope

This document details Axolotl's comprehensive testing infrastructure, covering unit tests, end-to-end (E2E) tests, patched tests, solo tests, multi-GPU distributed testing scenarios, and the CI/CD pipeline orchestration. The testing suite relies on `pytest` for unit and component verification [.github/workflows/tests.yml:77-91]() and [Modal](https://modal.com/) runners for GPU-accelerated E2E and multi-GPU integration testing [.github/workflows/tests-nightly.yml:145-151](). For details on the CI/CD pipeline and Docker image builds, see [9.2 CI/CD Pipeline]().

---

## Test Organization

Axolotl organizes its test suite into distinct categories to optimize execution speed, avoid global monkeypatch pollution, and manage hardware resource allocation effectively.

| Test Category | Directory | Execution Environment | Parallelization / Runner |
|--------------|-----------|----------------------|--------------------------|
| Unit Tests | `tests/` (root level) | CPU-only (GitHub Runner) | `-n4` / `-n8` via `pytest-xdist` [.github/workflows/tests.yml:159]() |
| Patched Tests | `tests/patched/` or `tests/e2e/patched/` | GPU (Modal / Self-hosted) | Sequential / Isolated [.github/workflows/tests.yml:161]() |
| CLI Tests | `tests/cli/` | GPU (Modal / Self-hosted) | Sequential [.github/workflows/tests.yml:162]() |
| Solo Tests | `tests/e2e/solo/` | GPU (Modal / Self-hosted) | `-n1` (Strict Isolation) |
| Integration Tests | `tests/integrations/` | GPU (Modal / Self-hosted) | Parallel / Sequential [.github/workflows/tests.yml:164]() |
| Multi-GPU Tests | `tests/e2e/multigpu/` | Modal with 2+ GPUs | `-n2` [tests/e2e/multigpu/test_llama.py:84-93]() |

**Sources:** [.github/workflows/tests.yml:143-165](), [tests/e2e/multigpu/test_llama.py:84-93]()

---

## Fixture Management & HF Cache CDN

To mitigate HuggingFace Hub rate limits and accelerate CI provisioning, Axolotl uses a specialized dataset fixture bundle (`axolotl-ai-internal/axolotl-oss-dataset-fixtures`) [.github/workflows/tests.yml:149-152]() and a CDN-cached HuggingFace hub archive (`https://axolotl-ci.b-cdn.net/hf-cache.tar.zst`) [.github/workflows/tests.yml:67]() extracted during environment setup [.github/workflows/tests.yml:105-110]().

```mermaid
graph TD
    subgraph "Fixture_Lifecycle"
        S_DL["snapshot_download"]
        H_OFF["hf_offline_context"]
        
        S_DL -->|Step_1| H_OFF_T["Check_Local_Cache"]
        H_OFF_T -->|NotFound| H_OFF_F["Download_from_Hub"]
    end

    subgraph "Code_Entities"
        DS_FIX["download_ds_fixture_bundle"]
        MOD_FIX["snapshot_download_SmolLM2"]
        CDN_CACHE["hf-cache.tar.zst"]
    end

    CDN_CACHE -->|Extract| H_OFF_T
    H_OFF_F --> DS_FIX
    H_OFF_F --> MOD_FIX
```

**Sources:** [.github/workflows/tests.yml:58-68](), [.github/workflows/tests.yml:105-110]()

---

## End-to-End (E2E) & Patched Testing

E2E tests validate complete training cycles from configuration parsing to model weights persistence and loss trajectory checks. They typically use lightweight models like `HuggingFaceTB/SmolLM2-135M` to minimize compute overhead [tests/e2e/multigpu/test_llama.py:24-27]().

### Utilities and Error Protection
- **Loss Verification**: Helper functions (such as `check_tensorboard`) assert that training loss trends downward and stays within expected numeric bounds [tests/e2e/multigpu/test_llama.py:96-98]().
- **CUDA Poisoning Protection**: Custom pytest hooks monitor test execution for fatal device-side assertions, immediately aborting the session to prevent cascading runner failures.

**Sources:** [tests/e2e/multigpu/test_llama.py:24-98]()

---

## Modal GPU Runners & Multi-GPU Scenarios

GPU-intensive workflows and multi-GPU configurations execute on cloud-backed Modal runners or dedicated self-hosted GPU nodes [.github/workflows/tests-nightly.yml:145-151]().

```mermaid
sequenceDiagram
    participant GHA as GitHub_Action
    participant M_CLI as Modal_CLI
    participant M_APP as Modal_App
    participant S as Shell_Runner
    participant P as PyTest

    GHA->>M_CLI: modal_run_multigpu
    M_CLI->>M_APP: Deploy_Container_Image
    M_APP->>S: execute_subprocess_async
    S->>P: pytest_tests_e2e_multigpu
    P->>P: TestMultiGPULlama_test_lora_ddp
    P-->>S: Exit_Code_0
    S-->>M_APP: Success
    M_APP-->>GHA: Report_Results
```

**Sources:** [.github/workflows/tests-nightly.yml:145-187](), [tests/e2e/multigpu/test_llama.py:34-94]()

### Multi-GPU Test Scenarios (`TestMultiGPULlama`)
Multi-GPU test cases validate distributed training behavior across multiple ranks using `accelerate` and PyTorch distributed primitives [tests/e2e/multigpu/test_llama.py:34-94]().
- **DDP & LoRA (`test_lora_ddp`)**: Configures Distributed Data Parallel with LoRA adapters over `SmolLM2-135M`, executing subprocess training via `execute_subprocess_async` with a dynamic port [tests/e2e/multigpu/test_llama.py:40-94]().
- **Packed Datasets (`test_lora_ddp_packed`)**: Validates sample packing correctness across multiple gradient accumulation steps in a distributed setting [tests/e2e/multigpu/test_llama.py:100-165]().

**Sources:** [tests/e2e/multigpu/test_llama.py:34-165]()

---

## Tokenizer & Specialized Component Tests

Tokenizer loading, special token additions, and vocab size expansion are verified via targeted test suites ensuring robust prompt formatting under diverse configurations.

| Test Case | Validation Target | Key Code Entity |
|-----------|------------------|-----------------|
| `test_add_additional_special_tokens` | Vocabulary length updates upon adding tokens | Tokenizer loading logic |
| `test_added_tokens_overrides` | Custom token ID mappings via config | Configuration parser |
| `test_special_tokens_modules_to_save` | LoRA modules to save requirements for special tokens | PEFT integration |

**Sources:** [pyproject.toml:5-43]()

---

# Page: Telemetry & Benchmarking

# Telemetry & Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/telemetry.qmd](docs/telemetry.qmd)
- [src/axolotl/telemetry/callbacks.py](src/axolotl/telemetry/callbacks.py)
- [src/axolotl/telemetry/errors.py](src/axolotl/telemetry/errors.py)
- [src/axolotl/telemetry/manager.py](src/axolotl/telemetry/manager.py)
- [src/axolotl/telemetry/runtime_metrics.py](src/axolotl/telemetry/runtime_metrics.py)
- [src/axolotl/utils/bench.py](src/axolotl/utils/bench.py)
- [src/axolotl/utils/datasets.py](src/axolotl/utils/datasets.py)
- [tests/telemetry/test_callbacks.py](tests/telemetry/test_callbacks.py)
- [tests/telemetry/test_errors.py](tests/telemetry/test_errors.py)
- [tests/telemetry/test_manager.py](tests/telemetry/test_manager.py)
- [tests/telemetry/test_runtime_metrics.py](tests/telemetry/test_runtime_metrics.py)

</details>



## Purpose and Scope
This page details Axolotl's telemetry and benchmarking infrastructure. Axolotl implements anonymous event tracking via PostHog to assist maintainers in prioritizing features and diagnosing runtime failures. In addition, the framework provides robust runtime metrics tracking, exception reporting with path sanitization, and hardware benchmarking utilities for monitoring GPU/CPU allocations.

---

## 1. Telemetry Architecture & `TelemetryManager`

The telemetry subsystem is managed by the `TelemetryManager` class, implemented as a thread-safe singleton that coordinates event capture and transmission [src/axolotl/telemetry/manager.py:100-147](). To prevent duplicate reporting in distributed environments, telemetry events are strictly restricted to the main process using `is_main_process()`, which inspects environment variables like `RANK`, `GLOBAL_RANK`, `SLURM_PROCID`, and `OMPI_COMM_WORLD_RANK` when PyTorch distributed is uninitialized [src/axolotl/telemetry/manager.py:63-98]().

```mermaid
graph TD
    A["UserTrainingScript"] -->|Calls| B["TelemetryManager.get_instance()"]
    B -->|Checks| C["is_main_process()"]
    C -->|Rank == 0| D["_check_telemetry_enabled()"]
    D -->|Enabled| E["_load_whitelist()"]
    D -->|Enabled| F["_init_posthog()"]
    F --> G["PostHogClient"]
    
    subsource [("Sources: src/axolotl/telemetry/manager.py")]
```
*Diagram 1: Telemetry Initialization Flow connecting architectural components to `TelemetryManager` and `is_main_process()`.*

Sources: `[src/axolotl/telemetry/manager.py:63-147]()`

---

## 2. Opt-Out, Privacy, and Whitelisting

Telemetry is enabled by default on an opt-out basis. Users can disable tracking by setting either `AXOLOTL_DO_NOT_TRACK=1` or `DO_NOT_TRACK=1` [src/axolotl/telemetry/manager.py:148-174]().

### Privacy Controls
- **Path Redaction**: Sensitive configuration keys (`base_model`, `tokenizer_config`, `pretraining_dataset`, etc.) are automatically redacted based on `FIELDS_TO_REDACT` and `PREFIXES_TO_REDACT` [src/axolotl/telemetry/manager.py:27-37]().
- **Model Whitelisting**: Model strings are filtered against an organization whitelist loaded from `whitelist.yaml` (`WHITELIST_PATH`) to ensure unwhitelisted private or custom models are scrubbed [src/axolotl/telemetry/manager.py:176-211]().

| Variable / Set | Purpose | Default / Values |
| :--- | :--- | :--- |
| `AXOLOTL_DO_NOT_TRACK` | Primary opt-out environment flag | `0` (enabled) / `1` (disabled) |
| `DO_NOT_TRACK` | Standard universal opt-out flag | `1` disables telemetry |
| `FIELDS_TO_REDACT` | Sensitive keys scrubbed from events | `base_model`, `resume_from_checkpoint`, etc. |
| `PREFIXES_TO_REDACT` | Integration prefixes scrubbed | `wandb_`, `mlflow_`, `swanlab_`, etc. |

Sources: `[src/axolotl/telemetry/manager.py:27-60](), [src/axolotl/telemetry/manager.py:148-211]()`

---

## 3. Runtime Metrics & Trainer Callbacks

During training, `TelemetryCallback` monitors step execution, epoch transitions, and memory high-water marks [src/axolotl/telemetry/callbacks.py:31-185](). It delegates metric aggregation to `RuntimeMetricsTracker` and `RuntimeMetrics` [src/axolotl/telemetry/runtime_metrics.py:16-186]().

```mermaid
graph TD
    A["Trainer.on_step_end()"] -->|Triggers| B["TelemetryCallback.on_step_end()"]
    B -->|Updates| C["RuntimeMetricsTracker.update_step()"]
    C -->|Queries Memory| D["RuntimeMetricsTracker._get_allocated_memory()"]
    C -->|Interval Reached| E["TelemetryManager.send_event()"]
    E -->|Dispatches| F["train-progress Event"]
    
    subsource [("Sources: src/axolotl/telemetry/callbacks.py, src/axolotl/telemetry/runtime_metrics.py")]
```
*Diagram 2: Runtime Metrics Collection linking `TelemetryCallback`, `RuntimeMetricsTracker`, and `TelemetryManager`.*

Sources: `[src/axolotl/telemetry/callbacks.py:31-185](), [src/axolotl/telemetry/runtime_metrics.py:116-186]()`

---

## 4. Error Tracking & Sanitization

Exceptions raised during execution can be automatically intercepted and reported via the `@send_errors` decorator [src/axolotl/telemetry/errors.py:61-102](). 

### Stack Trace Sanitization Pipeline
1. **Exception Interception**: The `@send_errors` wrapper catches unhandled exceptions within decorated functions [src/axolotl/telemetry/errors.py:75-77]().
2. **Context Deduplication**: `_REPORTED_ERRORS` (`ContextVar`) prevents duplicate reporting of identical propagating exceptions [src/axolotl/telemetry/errors.py:15-17](), [src/axolotl/telemetry/errors.py:62-79]().
3. **Path Sanitization**: `sanitize_stack_trace()` and `sanitize_filename()` strip absolute user directories, isolating paths relative to `site-packages`, `dist-packages`, or `axolotl` [src/axolotl/telemetry/errors.py:20-40]().

Sources: `[src/axolotl/telemetry/errors.py:1-102]()`

---

## 5. GPU Memory Benchmarking Utilities

Low-level memory tracking and benchmarking helpers reside in `src/axolotl/utils/bench.py`. These utilities support CUDA, MPS, and NPU backends.

### Key Benchmarking Functions
- `check_cuda_device(default_value)`: Decorator ensuring CUDA operations only execute when compatible hardware is present [src/axolotl/utils/bench.py:25-50]().
- `gpu_memory_usage(device)`: Returns current CUDA memory allocated in gigabytes [src/axolotl/utils/bench.py:53-55]().
- `gpu_memory_usage_all(device)`: Retrieves active peak bytes, max memory allocated, and max memory reserved, resetting peak stats [src/axolotl/utils/bench.py:58-64]().
- `log_gpu_memory_usage(log, msg, device)`: Formats and logs current active and allocated memory stats at `DEBUG` level [src/axolotl/utils/bench.py:110-130]().

Sources: `[src/axolotl/utils/bench.py:1-130]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [_quarto.yml](_quarto.yml)
- [docs/optimizers.qmd](docs/optimizers.qmd)
- [docs/support-matrix.qmd](docs/support-matrix.qmd)
- [src/axolotl/cli/config_options.py](src/axolotl/cli/config_options.py)
- [src/axolotl/common/datasets.py](src/axolotl/common/datasets.py)
- [src/axolotl/core/builders/base.py](src/axolotl/core/builders/base.py)
- [src/axolotl/core/builders/causal.py](src/axolotl/core/builders/causal.py)
- [src/axolotl/core/trainers/base.py](src/axolotl/core/trainers/base.py)
- [src/axolotl/core/trainers/mixins/optimizer.py](src/axolotl/core/trainers/mixins/optimizer.py)
- [src/axolotl/core/trainers/utils.py](src/axolotl/core/trainers/utils.py)
- [src/axolotl/loaders/model.py](src/axolotl/loaders/model.py)
- [src/axolotl/loaders/patch_manager.py](src/axolotl/loaders/patch_manager.py)
- [src/axolotl/prompt_strategies/pretrain.py](src/axolotl/prompt_strategies/pretrain.py)
- [src/axolotl/train.py](src/axolotl/train.py)
- [src/axolotl/utils/callbacks/tokens_per_second.py](src/axolotl/utils/callbacks/tokens_per_second.py)
- [src/axolotl/utils/config/__init__.py](src/axolotl/utils/config/__init__.py)
- [src/axolotl/utils/data/rl.py](src/axolotl/utils/data/rl.py)
- [src/axolotl/utils/data/sft.py](src/axolotl/utils/data/sft.py)
- [src/axolotl/utils/data/shared.py](src/axolotl/utils/data/shared.py)
- [src/axolotl/utils/data/utils.py](src/axolotl/utils/data/utils.py)
- [src/axolotl/utils/distributed.py](src/axolotl/utils/distributed.py)
- [src/axolotl/utils/optimizers/loraplus.py](src/axolotl/utils/optimizers/loraplus.py)
- [src/axolotl/utils/samplers/__init__.py](src/axolotl/utils/samplers/__init__.py)
- [src/axolotl/utils/samplers/utils.py](src/axolotl/utils/samplers/utils.py)
- [src/axolotl/utils/schemas/config.py](src/axolotl/utils/schemas/config.py)
- [src/axolotl/utils/schemas/enums.py](src/axolotl/utils/schemas/enums.py)
- [src/axolotl/utils/schemas/validation.py](src/axolotl/utils/schemas/validation.py)
- [src/axolotl/utils/trainer.py](src/axolotl/utils/trainer.py)
- [tests/core/test_builders.py](tests/core/test_builders.py)
- [tests/e2e/test_optimizers.py](tests/e2e/test_optimizers.py)
- [tests/fixtures/alpaca/alpaca.json](tests/fixtures/alpaca/alpaca.json)
- [tests/patched/test_validation.py](tests/patched/test_validation.py)
- [tests/test_data.py](tests/test_data.py)
- [tests/test_datasets.py](tests/test_datasets.py)
- [tests/test_exact_deduplication.py](tests/test_exact_deduplication.py)
- [tests/test_packed_dataset.py](tests/test_packed_dataset.py)
- [tests/utils/callbacks/test_tokens_per_second.py](tests/utils/callbacks/test_tokens_per_second.py)
- [tests/utils/data/test_rl.py](tests/utils/data/test_rl.py)
- [tests/utils/data/test_utils.py](tests/utils/data/test_utils.py)

</details>



This glossary provides definitions for codebase-specific terms, optimization techniques, domain concepts, and architectural components used throughout Axolotl. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the framework.

## Training Methods & RLHF

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **SFT** | Supervised Fine-Tuning. The standard process of training a model on prompt-response pairs. | [src/axolotl/utils/schemas/datasets.py:26-26]() |
| **DPO** | Direct Preference Optimization. A method to align LLMs with human preferences without a separate reward model. | [src/axolotl/utils/schemas/enums.py:43-43]() |
| **GRPO** | Group Relative Policy Optimization. A reinforcement learning algorithm that uses group-based relative rewards, often used for reasoning models like DeepSeek-R1. Supported via `Async GRPO` for up to 58% faster steps. | [src/axolotl/utils/schemas/enums.py:43-43](), [README.md:58-58]() |
| **ORPO** | Odds Ratio Preference Optimization. Combines SFT and preference alignment into a single objective. | [src/axolotl/utils/schemas/enums.py:43-43]() |
| **EBFT** | Energy-Based Fine-Tuning. A method that uses feature extraction at fractional layer depths to calculate alignment and diversity rewards. Supports `structured` (QA with vLLM) and `strided` (unstructured text) modes. | [src/axolotl/utils/schemas/config.py:83-142]() |
| **ReLoRA** | A technique for high-rank training using low-rank adapters by periodically merging and resetting the optimizer state. | [src/axolotl/utils/schemas/peft.py:66-66]() |
| **EAFT** | Entropy-Aware Focal Training. Weights loss by the entropy of the top-k logit distribution. | [README.md:50-52]() |

**Sources:** [src/axolotl/utils/schemas/config.py:83-142](), [src/axolotl/utils/schemas/enums.py:43-43](), [src/axolotl/utils/schemas/peft.py:66-66](), [README.md:50-58]()

## Optimization Techniques

### Sample Packing (Multipacking)
A technique to improve training throughput by concatenating multiple short sequences into a single window of `max_seq_length`. This minimizes padding tokens. Axolotl uses a `MultipackBatchSampler` to calculate efficient bin packing.

*   **Implementation**: The `MultipackBatchSampler` manages the indices of the dataset to create batches where the sum of sequence lengths is maximized relative to the `batch_max_len` [src/axolotl/core/trainers/base.py:192-201]().
*   **Decontamination**: When packing, Axolotl uses specialized attention masking (e.g., via Flash Attention) to ensure that tokens in one sequence do not attend to tokens in another sequence within the same pack.
*   **Multipack Patching**: Axolotl applies monkey patches to model classes (e.g., Llama, Mistral, Qwen) to handle the `position_ids` and attention masks correctly for packed sequences via `patch_for_multipack` [src/axolotl/loaders/patch_manager.py:33-36]().

### Cut Cross Entropy (CCE)
An optimization that reduces VRAM usage by computing the cross-entropy loss in chunks, avoiding the materialization of the full logits tensor for the entire vocabulary at once.

*   **Plugin**: `CutCrossEntropyPlugin` [README.md:38-40]().
*   **Requirement**: Requires the `ml-cross-entropy` library, typically installed via the `cut-cross-entropy[transformers]` extra.

### Liger Kernels
Fused Triton kernels designed for LLM training (e.g., fused linear cross-entropy, RMSNorm) that reduce memory overhead and increase speed. Axolotl supports these via the `LigerPlugin`.

### Selective Activation Checkpointing (SAC)
Allows configuration rules to save specific projections or large matrix multiplications during activation checkpointing, balancing the memory/recomputation tradeoff with optional CPU offload [README.md:43-43]().

**Sources:** [src/axolotl/core/trainers/base.py:192-201](), [src/axolotl/loaders/patch_manager.py:33-36](), [README.md:38-43]()

## Axolotl Internals

### Configuration & Loading
The system uses Pydantic for strict validation of YAML inputs.

*   **AxolotlInputConfig**: The primary schema that inherits from multiple sub-configs (Lora, Hyperparameters, etc.) [src/axolotl/utils/schemas/config.py:196-217]().
*   **ModelLoader**: Responsible for instantiating the model, applying initial patches, and loading adapters [src/axolotl/train.py:83-84]().
*   **PatchManager**: A central utility to apply monkey patches (e.g., for attention mechanisms or multipack support) before and after the model is loaded [src/axolotl/loaders/patch_manager.py:46-64]().
*   **normalize_config**: Function that resolves hardware-specific settings like `torch_dtype` and calculates effective `batch_size` based on world size [src/axolotl/utils/config/__init__.py:128-160]().

### Prompt Processing
Axolotl abstracts prompt construction into "Strategies" and "Prompters".

*   **ChatTemplatePrompter**: Handles formatting using HuggingFace Jinja2 templates, supporting tools, system messages, and reasoning content.
*   **IGNORE_TOKEN_ID**: A constant (usually `-100`) used in labels to tell the loss function to ignore specific tokens, typically used for masking out user prompts.

### Data Flow: Config to Trainer
The following diagram maps the transition from natural language configuration to code entities.

**Configuration to Model Loading Flow**
```mermaid
graph TD
    YAML["YAML Config File"] -->|"load_cfg()"| DictDefault["DictDefault (axolotl.utils.dict)"]
    DictDefault -->|"AxolotlInputConfig"| Pydantic["Pydantic Validation (axolotl.utils.schemas.config)"]
    Pydantic -->|"normalize_config()"| ResolvedCfg["Resolved Config (axolotl.utils.config)"]
    ResolvedCfg -->|"ModelLoader.load()"| HFModel["PreTrainedModel (Transformers)"]
    HFModel -->|"PatchManager.apply_pre_model_load_patches()"| PatchedModel["Patched Model (axolotl.loaders.patch_manager)"]
    PatchedModel -->|"setup_trainer()"| AxolotlTrainer["AxolotlTrainer (axolotl.core.trainers.base)"]
```
**Sources:** [src/axolotl/utils/schemas/config.py:196-217](), [src/axolotl/train.py:54-124](), [src/axolotl/loaders/patch_manager.py:46-64](), [src/axolotl/core/trainers/base.py:101-112](), [src/axolotl/utils/config/__init__.py:128-160]()

## Distributed Strategies

| Strategy | Description | Implementation |
| :--- | :--- | :--- |
| **FSDP** | Fully Sharded Data Parallel. Shards model parameters, gradients, and optimizer states across GPUs. Supports FSDP2 and QLoRA loading [README.md:37-37](). | [src/axolotl/utils/schemas/fsdp.py:48-48]() |
| **DeepSpeed** | Suite of optimizations (ZeRO-1/2/3) for distributed training, including Ulysses context parallel support [README.md:34-34](). | [src/axolotl/train.py:25-25]() |
| **Context Parallelism** | Parallelizes training across the sequence dimension (Ringmaster, Ulysses, and combined USP), enabling very long context lengths [README.md:41-41](). | [src/axolotl/train.py:36-36]() |
| **Expert Parallelism (EP)** | Torch all-to-all and DeepEP integrations for distributed MoE training over NVLink or PCIe [README.md:42-50](). | [README.md:42-50]() |
| **ND Parallelism** | Composition of TP (Tensor Parallel), CP (Context Parallel), EP (Expert Parallel), and DP (Data Parallel) [README.md:42-42](). | [README.md:42-42]() |

**Sources:** [src/axolotl/utils/schemas/fsdp.py:48-48](), [src/axolotl/train.py:25-36](), [README.md:34-50]()

## Domain Specific Jargon

*   **PoSE (Positional Skip-wise Training)**: A technique to extend context length by randomly skipping positions in the context during training [src/axolotl/utils/trainer.py:134-154]().
*   **Weighted Cross Entropy**: A custom loss implementation `weighted_cross_entropy` that applies weights to the cross-entropy loss based on a generated mask [src/axolotl/utils/trainer.py:33-47]().
*   **SonicMoE**: Fused LoRA support for Mixture of Experts models using custom Triton kernels [README.md:59-59]().
*   **ScatterMoE**: Custom Triton kernels for LoRA fine-tuning directly on MoE expert weights, including NVFP4 support [README.md:48-48]().
*   **TiledMLP**: Support for single-GPU to multi-GPU training with DDP/DeepSpeed/FSDP to support Arctic Long Sequence Training [src/axolotl/loaders/patch_manager.py:157-157]().
*   **Muon**: A high-performance optimizer; Axolotl supports a distributed version for FSDP2 pretraining [README.md:50-55]().

### Prompt Tokenization Logic
This diagram illustrates how a raw prompt is transformed into model-ready tensors.

**Tokenization and Masking Pipeline**
```mermaid
graph LR
    RawData["Dataset Row"] --> Prompter["ChatTemplatePrompter.build_prompt()"]
    Prompter --> FormattedStr["Formatted String (Jinja2)"]
    FormattedStr --> Tokenizer["Tokenizer.apply_chat_template()"]
    Tokenizer --> InputIDs["input_ids"]
    Tokenizer --> Labels["labels (IGNORE_TOKEN_ID masking)"]
    InputIDs --> Sampler["MultipackBatchSampler (axolotl.utils.samplers)"]
    Labels --> Sampler
    Sampler --> Batch["AxolotlTrainer Batch"]
```
**Sources:** [src/axolotl/core/trainers/base.py:192-201](), [src/axolotl/utils/trainer.py:33-47]()