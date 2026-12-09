# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/deep_dives/configs.rst](docs/source/deep_dives/configs.rst)
- [docs/source/deep_dives/recipe_deepdive.rst](docs/source/deep_dives/recipe_deepdive.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/tutorials/chat.rst](docs/source/tutorials/chat.rst)
- [docs/source/tutorials/first_finetune_tutorial.rst](docs/source/tutorials/first_finetune_tutorial.rst)
- [docs/source/tutorials/lora_finetune.rst](docs/source/tutorials/lora_finetune.rst)
- [docs/source/tutorials/qat_finetune.rst](docs/source/tutorials/qat_finetune.rst)
- [pyproject.toml](pyproject.toml)
- [torchtune/__init__.py](torchtune/__init__.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)

</details>



This document provides a high-level introduction to torchtune: what it is, its core design principles, system architecture, and key features. 

For installation instructions, see [Getting Started](#2). For detailed information about specific subsystems, see [Core Concepts](#3), [Training Recipes](#4), [Distributed Training](#5), and other specialized sections.

**Sources:** [README.md:1-383](), [docs/source/overview.rst:1-83]()

---

## What is torchtune?

torchtune is a PyTorch-native library for authoring, fine-tuning, and experimenting with Large Language Models (LLMs). It provides hackable, easy-to-understand implementations of popular training methods, model architectures, and utilities for working with LLMs.

The library emphasizes four core aspects:
- **Simplicity and Extensibility**: Native-PyTorch implementations with minimal abstraction [docs/source/overview.rst:14-14]().
- **Correctness**: High bar for component and recipe-level validation [docs/source/overview.rst:15-15]().
- **Stability**: Reliable, well-tested functionality [docs/source/overview.rst:16-16]().
- **Democratization**: Works out-of-the-box on different hardware configurations [docs/source/overview.rst:17-17]().

**Sources:** [README.md:25-34](), [docs/source/overview.rst:10-28]()

---

## Core Features

torchtune provides a comprehensive suite of tools for the LLM post-training lifecycle [README.md:39-40]():

| Feature Category | Details |
|-----------------|---------|
| **Training Methods** | Full fine-tuning, LoRA/QLoRA, DPO, PPO, GRPO, QAT, Knowledge Distillation [README.md:30-30]() |
| **Model Support** | Llama (2/3/3.1/3.2/3.3/4), Gemma/Gemma2, Mistral, Phi3/4, Qwen2/2.5/3 [README.md:31-31]() |
| **Distributed Training** | FSDP2, Tensor Parallelism, Context Parallelism, multi-node support [README.md:15-15](), [docs/source/overview.rst:26-26]() |
| **Memory Optimizations** | Activation checkpointing, offloading, optimizer-in-backward, torch.compile [README.md:32-32]() |
| **Ecosystem Integration** | HuggingFace Hub, EleutherAI Eval Harness, torchao, WandB, Comet, MLFlow [docs/source/overview.rst:25-25]() |
| **Configuration** | YAML-based declarative configs with CLI overrides [README.md:33-33]() |

**Sources:** [README.md:28-34](), [README.md:89-107](), [torchtune/_recipe_registry.py:1-704]()

---

## Design Philosophy

torchtune embodies `PyTorch’s design philosophy`, especially "usability over everything else" [docs/source/overview.rst:58-58]():

### Native PyTorch
All core functionality is written in native PyTorch [docs/source/overview.rst:63-63](). While we provide integrations with the surrounding ecosystem (e.g., Hugging Face Datasets), the library does not depend on monolithic external training frameworks [docs/source/overview.rst:62-63]().

### Composition Over Inheritance
torchtune favors composition over implementation inheritance. Deep layers of inheritance for code re-use are avoided as they make code hard to read and extend [docs/source/overview.rst:70-70]().

### No Training Frameworks
Explicitly outlining training logic in recipes makes it easy to extend for custom use cases [docs/source/overview.rst:71-71](). There is no "hidden" magic behind a massive trainer class.

### Code Duplication and Modularity
Code duplication is preferred over unnecessary abstractions if it preserves clarity [docs/source/overview.rst:72-72](). The library uses modular building blocks over monolithic components [docs/source/overview.rst:73-73]().

**Sources:** [docs/source/overview.rst:53-83](), [README.md:28-34]()

---

## System Architecture

The following diagram bridges the high-level system concepts with the specific code entities used in the repository.

### Architecture Overview: Config to Model
```mermaid
graph TB
    subgraph "User Interface & Config"
        CLI["tune CLI<br/>torchtune._cli.tune:main"]
        YAML["YAML Configs<br/>recipes/configs/*.yaml"]
        INST["config.instantiate()<br/>torchtune.config.instantiate"]
    end
    
    subgraph "Recipe Layer (Orchestration)"
        RECIPE_SCRIPT["Recipe Script<br/>e.g., full_finetune_distributed.py"]
        RECIPE_CLASS["Recipe Class<br/>e.g., FullFinetuneRecipeDistributed"]
    end
    
    subgraph "Core Components (Building Blocks)"
        MODEL_BUILDERS["Model Builders<br/>torchtune.models.llama3.llama3_8b"]
        TOKENIZERS["Tokenizers<br/>torchtune.models.llama3.llama3_tokenizer"]
        DATASETS["Dataset Builders<br/>torchtune.datasets.alpaca_dataset"]
        CHECKPOINTER["Checkpointers<br/>torchtune.utils.FullModelHFCheckpointer"]
        LOGGERS["Metric Loggers<br/>torchtune.training.metric_logging.WandBLogger"]
    end
    
    subgraph "Model Architecture (Modules)"
        TRANSFORMER["TransformerDecoder<br/>torchtune.modules.TransformerDecoder"]
        ATTENTION["MultiHeadAttention<br/>torchtune.modules.MultiHeadAttention"]
        LORA["LoRALinear<br/>torchtune.modules.peft.LoRALinear"]
    end
    
    CLI --> YAML
    YAML --> RECIPE_SCRIPT
    RECIPE_SCRIPT --> RECIPE_CLASS
    RECIPE_CLASS --> INST
    INST --> MODEL_BUILDERS
    INST --> TOKENIZERS
    INST --> DATASETS
    
    MODEL_BUILDERS --> TRANSFORMER
    TRANSFORMER --> ATTENTION
    TRANSFORMER --> LORA
    
    RECIPE_CLASS --> CHECKPOINTER
    RECIPE_CLASS --> LOGGERS
```

**Sources:** [torchtune/config/__init__.py](), [torchtune/_cli/tune.py:49-49](), [docs/source/deep_dives/configs.rst:50-86](), [docs/source/deep_dives/recipe_deepdive.rst:17-54]()

---

## Key Components

### 1. Recipe System

Recipes are targeted end-to-end pipelines for training and optionally evaluating LLMs [docs/source/overview.rst:46-47](). Each recipe implements a training method (e.g., full fine-tuning) with features like FSDP2, Activation Checkpointing, and Gradient Accumulation [docs/source/overview.rst:48-49]().

**Recipe Structure:**
- **Recipe Script**: The `.py` file executed by `tune run` [torchtune/_recipe_registry.py:19-19]().
- **Recipe Class**: Implements the `FTRecipeInterface` (or similar) with `setup()`, `train()`, and `cleanup()` methods.
- **YAML Config**: Defines all parameters for a specific run [docs/source/overview.rst:42-43]().

**Sources:** [docs/source/deep_dives/recipe_deepdive.rst:17-166](), [torchtune/_recipe_registry.py:17-21]()

### 2. Configuration System

torchtune uses YAML configurations with the `_component_` pattern for declarative component instantiation [docs/source/deep_dives/configs.rst:54-56]().

```yaml
# Example snippet from my_config.yaml
dataset:
  _component_: torchtune.datasets.alpaca_dataset
  train_on_input: False
```

The `torchtune.config.instantiate()` function creates Python objects from these specifications [docs/source/deep_dives/configs.rst:78-78]().

**Sources:** [docs/source/deep_dives/configs.rst:1-160]()

### 3. Model Architecture

Models are built using composable modules. For example, the Llama family uses `TransformerDecoder` [torchtune/models/llama3/_model_builders.py]().

```mermaid
graph TB
    BUILDER["Model Builder<br/>llama3_8b()"]
    DECODER["TransformerDecoder<br/>torchtune.modules.TransformerDecoder"]
    LAYER["TransformerSelfAttentionLayer"]
    ATTN["MultiHeadAttention<br/>torchtune.modules.MultiHeadAttention"]
    MLP["FeedForward"]
    ROPE["RotaryPositionalEmbeddings"]
    
    BUILDER --> DECODER
    DECODER --> LAYER
    LAYER --> ATTN
    LAYER --> MLP
    ATTN --> ROPE
```

**Sources:** [torchtune/models/llama3/_model_builders.py:1-100](), [docs/source/api_ref_models.rst:162-175]()

### 4. PEFT (Parameter-Efficient Fine-Tuning)

torchtune implements LoRA and QLoRA for memory-efficient training. The `LoRALinear` module adds low-rank adapters to frozen base weights [docs/source/tutorials/lora_finetune.rst]().

**Sources:** [docs/source/tutorials/lora_finetune.rst:1-100](), [docs/source/tutorials/qlora_finetune.rst:1-100]()

### 5. Checkpointing System

torchtune supports multiple checkpoint formats through specialized checkpointers:
- `FullModelHFCheckpointer`: HuggingFace format (`.safetensors`) [torchtune/utils/_checkpointing/_checkpointer.py]().
- `FullModelMetaCheckpointer`: Meta/Llama format (`.pth`).
- `DistributedCheckpointer`: Distributed Checkpointing (DCP).

**Sources:** [docs/source/deep_dives/checkpointer.rst:1-100]()

---

## Usage Flow

The typical workflow for using torchtune follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant CLI as tune CLI
    participant Config as YAML Config
    participant Recipe
    participant Checkpointer
    
    User->>CLI: tune download llama3_2/3B
    CLI->>User: Model weights & tokenizer saved
    
    User->>CLI: tune cp llama3_2/3B_lora_single_device custom.yaml
    CLI->>User: Config file created
    
    User->>Config: Edit hyperparameters (lr, batch_size)
    
    User->>CLI: tune run lora_finetune_single_device --config custom.yaml
    CLI->>Recipe: setup()
    Recipe->>Checkpointer: load_checkpoint()
    Recipe->>Recipe: train() loop
    Recipe->>Checkpointer: save_checkpoint()
    Recipe-->>User: Fine-tuned weights saved
```

**Sources:** [docs/source/tutorials/first_finetune_tutorial.rst:1-183](), [README.md:206-223]()

---

## Supported Training Methods

torchtune provides recipes for various training methodologies [README.md:37-85]():

| Method | Type | Recipe Examples |
|--------|------|-----------------|
| **SFT** | Full/LoRA | `full_finetune_distributed`, `lora_finetune_single_device` |
| **Alignment** | DPO/PPO/GRPO | `lora_dpo_distributed`, `grpo_full_finetune_distributed` |
| **Distillation** | Knowledge Distillation | `knowledge_distillation_distributed` |
| **Quantization** | QAT | `qat_distributed` |

**Sources:** [README.md:37-85](), [torchtune/_recipe_registry.py:24-698]()

---

## Supported Models

torchtune supports major open-source LLM families, including text-only and multimodal variants:

- **Llama Family**: Llama2, Llama3, Llama3.1, Llama3.2 (Text & Vision), Llama3.3, Llama4 (Scout & Maverick) [README.md:95-99](), [docs/source/api_ref_models.rst:9-190]().
- **Qwen Family**: Qwen2, Qwen2.5, Qwen3 [README.md:13-13](), [README.md:103-103]().
- **Gemma Family**: Gemma, Gemma2 [README.md:18-18](), [README.md:101-101]().
- **Mistral**: Mistral 7B [README.md:100-100]().
- **Phi Family**: Phi3, Phi4 [torchtune/_recipe_registry.py:73-79]().

**Sources:** [README.md:89-107](), [docs/source/api_ref_models.rst:1-458]()

---

## Ecosystem Integration

torchtune integrates with popular tools from the ML ecosystem:

- **HuggingFace Hub**: Download models via `tune download` [README.md:20-20]().
- **torchao**: Powering quantization APIs for QLoRA and QAT [torchtune/__init__.py:31-40]().
- **Metric Logging**: Support for WandB, Comet, MLFlow, and TensorBoard [torchtune/_recipe_registry.py:440-450]().
- **Evaluation**: Integration with EleutherAI's Eval Harness [docs/source/overview.rst:25-25]().

**Sources:** [README.md:319-333](), [torchtune/__init__.py:31-40]()

---

## CLI Reference

The `tune` CLI is the primary interface for torchtune [pyproject.toml:49-49]():

- `tune download`: Download model weights from Hugging Face or Kaggle [README.md:206-210]().
- `tune ls`: List all available recipes and configs [README.md:49-49]().
- `tune cp`: Copy a built-in config for local modification [README.md:163-163]().
- `tune run`: Execute a training, inference, or evaluation recipe [README.md:48-48]().
- `tune validate`: Verify a YAML configuration file [docs/source/deep_dives/configs.rst:155-159]().

**Sources:** [README.md:206-223](), [docs/source/install.rst:45-45]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/deep_dives/configs.rst](docs/source/deep_dives/configs.rst)
- [docs/source/deep_dives/recipe_deepdive.rst](docs/source/deep_dives/recipe_deepdive.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/tune_cli.rst](docs/source/tune_cli.rst)
- [docs/source/tutorials/chat.rst](docs/source/tutorials/chat.rst)
- [docs/source/tutorials/first_finetune_tutorial.rst](docs/source/tutorials/first_finetune_tutorial.rst)
- [docs/source/tutorials/lora_finetune.rst](docs/source/tutorials/lora_finetune.rst)
- [docs/source/tutorials/qat_finetune.rst](docs/source/tutorials/qat_finetune.rst)
- [tests/torchtune/_cli/__init__.py](tests/torchtune/_cli/__init__.py)
- [tests/torchtune/_cli/test_cp.py](tests/torchtune/_cli/test_cp.py)
- [tests/torchtune/_cli/test_download.py](tests/torchtune/_cli/test_download.py)
- [tests/torchtune/_cli/test_ls.py](tests/torchtune/_cli/test_ls.py)
- [tests/torchtune/_cli/test_tune.py](tests/torchtune/_cli/test_tune.py)
- [torchtune/_cli/__init__.py](torchtune/_cli/__init__.py)
- [torchtune/_cli/cp.py](torchtune/_cli/cp.py)
- [torchtune/_cli/download.py](torchtune/_cli/download.py)
- [torchtune/_cli/ls.py](torchtune/_cli/ls.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)

</details>



**Purpose and Scope**: This page provides installation instructions, introduces the torchtune CLI, and walks you through your first fine-tuning job. It covers the essential commands `tune download`, `tune ls`, `tune cp`, `tune run`, and `tune validate` used to manage the fine-tuning lifecycle.

---

## Installation

torchtune requires PyTorch (>=2.4.0), along with `torchvision` (for multimodal models) and `torchao` (for quantization). Install these dependencies first, then install torchtune.

### Install Stable Version

```bash
# Install stable version of PyTorch libraries using pip
pip install torch torchvision torchao

# Install torchtune via PyPI
pip install torchtune
```

**Sources**: [docs/source/install.rst:11-33](), [README.md:180-192]()

### Install Nightly Version

For the latest features, use nightly builds. Note that `torchtune` nightlies are built every evening with the latest commits to the `main` branch.

```bash
# Install PyTorch nightlies (adjust index-url for your hardware: cpu/cu118/cu124/cu126/xpu/rocm)
pip install --pre torch torchvision torchao --index-url https://download.pytorch.org/whl/nightly/cu126

# Install torchtune nightly
pip install --pre torchtune --extra-index-url https://download.pytorch.org/whl/nightly/cpu --no-cache-dir
```

**Sources**: [docs/source/install.rst:21-22](), [docs/source/install.rst:73-81]()

### Install from Source

For contributors or developers needing the latest unreleased features:

```bash
git clone https://github.com/pytorch/torchtune.git
cd torchtune
pip install -e .

# Or for a developer installation with extra testing dependencies
pip install -e ".[dev]"
```

**Sources**: [docs/source/install.rst:56-69]()

---

## CLI Basics

The `tune` CLI is the primary entry point for interacting with torchtune. It is automatically available after installation [docs/source/install.rst:35-40]().

### Command Structure

```mermaid
graph TD
    subgraph "tune CLI [torchtune/_cli/subcommand.py]"
        TUNE["tune"] --> DOWNLOAD["download [torchtune/_cli/download.py]"]
        TUNE --> LS["ls [torchtune/_cli/ls.py]"]
        TUNE --> CP["cp [torchtune/_cli/cp.py]"]
        TUNE --> RUN["run [torchtune/_cli/run.py]"]
        TUNE --> VALIDATE["validate [torchtune/_cli/validate.py]"]
    end
```
**Sources**: [docs/source/tune_cli.rst:19-31](), [torchtune/_cli/download.py:29-30]()

### 1. `tune download`
Downloads model weights and tokenizers from Hugging Face Hub or Kaggle Model Hub.

**Example**:
```bash
# Download Llama-3.2-1B from Hugging Face (requires token for gated models)
tune download meta-llama/Llama-3.2-1B-Instruct --hf-token <HF_TOKEN>
```

**Key Arguments**:
* `--output-dir`: Directory to save weights (defaults to `/tmp/<model_name>`) [torchtune/_cli/download.py:84-89]().
* `--source`: Either `huggingface` (default) or `kaggle` [torchtune/_cli/download.py:105-111]().
* `--ignore-patterns`: Filter files to avoid downloading duplicates (e.g., `*.safetensors`) [torchtune/_cli/download.py:98-103]().

**Sources**: [docs/source/tune_cli.rst:42-61](), [torchtune/_cli/download.py:43-65]()

### 2. `tune ls`
Lists all built-in recipes and their associated YAML configs registered in the library.

**Example**:
```bash
tune ls
```
This lists recipes like `full_finetune_single_device` and `lora_finetune_distributed` alongside their compatible configs (e.g., `llama3/8B_full`) [docs/source/tune_cli.rst:128-140]().

**Sources**: [torchtune/_recipe_registry.py:24-130](), [docs/source/tune_cli.rst:120-125]()

### 3. `tune cp`
Copies a built-in recipe script or configuration file to your local directory for modification.

**Example**:
```bash
# Copy a LoRA config for Llama3
tune cp llama3/8B_lora_single_device ./my_config.yaml
```

**Sources**: [docs/source/tune_cli.rst:144-160](), [torchtune/_cli/cp.py:25-26]()

### 4. `tune run`
Executes a training recipe. It acts as a wrapper around `torchrun` for distributed jobs [docs/source/tune_cli.rst:166-168]().

**Example**:
```bash
# Single GPU run
tune run lora_finetune_single_device --config llama3/8B_lora_single_device

# Multi-GPU run (2 GPUs)
tune run --nproc_per_node 2 full_finetune_distributed --config llama3/8B_full
```

**Sources**: [docs/source/tune_cli.rst:171-177](), [README.md:48-49]()

### 5. `tune validate`
Verifies that a configuration file is well-formed and that all specified components can be instantiated properly.

**Example**:
```bash
tune validate ./my_config.yaml
```

**Sources**: [docs/source/deep_dives/configs.rst:155-165]()

---

## First Fine-Tuning Example

This example demonstrates fine-tuning **Llama3.2-3B** using LoRA on a single device.

### Data Flow Diagram

The following diagram maps the natural language steps to the internal code entities and CLI commands.

```mermaid
graph LR
    subgraph "Natural Language Space"
        STEP1["1. Download Weights"]
        STEP2["2. Customize Config"]
        STEP3["3. Execute Training"]
    end

    subgraph "Code Entity Space"
        DL_CMD["tune download"]
        CP_CMD["tune cp"]
        RUN_CMD["tune run"]
        
        CONFIG["YAML Config"]
        RECIPE["Recipe Class<br/>(e.g. LoRAFinetuneRecipeSingleDevice)"]
        COMP["_component_ Pattern"]
    end

    STEP1 -.-> DL_CMD
    STEP2 -.-> CP_CMD
    STEP3 -.-> RUN_CMD

    DL_CMD --> WEIGHTS["Checkpoints<br/>(HF/Meta Format)"]
    CP_CMD --> CONFIG
    RUN_CMD --> RECIPE
    CONFIG -- "Parsed by" --> COMP
    COMP -- "Instantiates" --> RECIPE
    WEIGHTS -- "Loaded by" --> RECIPE
```
**Sources**: [docs/source/overview.rst:40-50](), [docs/source/deep_dives/configs.rst:27-32](), [torchtune/_recipe_registry.py:45-46]()

### Step-by-Step Workflow

1.  **Download Model**:
    ```bash
    tune download meta-llama/Llama-3.2-3B-Instruct --hf-token <HF_TOKEN>
    ```
    *Note: Access must be granted on Hugging Face for Llama models [docs/source/api_ref_models.rst:72-78]().*

2.  **Get Local Config**:
    ```bash
    tune cp llama3_2/3B_lora_single_device ./custom_lora.yaml
    ```

3.  **Run Training**:
    Update the `checkpointer` paths in `custom_lora.yaml` to point to your downloaded weights, then run:
    ```bash
    tune run lora_finetune_single_device --config ./custom_lora.yaml
    ```

**Sources**: [README.md:20-21](), [docs/source/tutorials/first_finetune_tutorial.rst:31-36](), [docs/source/tune_cli.rst:173-174]()

---

## Configuration System Basics

torchtune uses YAML files to configure everything from model architecture to optimizer hyperparameters. The system relies on the `_component_` pattern to map config keys to Python functions or classes [docs/source/deep_dives/configs.rst:52-57]().

### The `_component_` Pattern

When a config contains a `_component_` key, `torchtune.config.instantiate` uses the dotpath to import and initialize the object.

| Config Key | Code Entity (Dotpath) | Purpose |
| :--- | :--- | :--- |
| `model` | `torchtune.models.llama3_2.lora_llama3_2_3b` | Builder function for the model [torchtune/_recipe_registry.py:238]() |
| `tokenizer` | `torchtune.models.llama3.llama3_tokenizer` | Builder for the Llama3 tokenizer [docs/source/api_ref_models.rst:174]() |
| `dataset` | `torchtune.datasets.alpaca_dataset` | Builder for the SFT dataset [docs/source/deep_dives/configs.rst:58-59]() |

**Sources**: [docs/source/deep_dives/configs.rst:50-81](), [torchtune/_recipe_registry.py:235-241]()

### CLI Overrides

You can override any value in the YAML file directly from the command line using dot-notation.

```bash
tune run lora_finetune_single_device \
    --config llama3_2/3B_lora_single_device \
    epochs=3 \
    batch_size=4 \
    optimizer.lr=2e-5
```

**Sources**: [docs/source/deep_dives/configs.rst:27-32](), [docs/source/tune_cli.rst:173-174]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/deep_dives/configs.rst](docs/source/deep_dives/configs.rst)
- [docs/source/deep_dives/recipe_deepdive.rst](docs/source/deep_dives/recipe_deepdive.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/tutorials/chat.rst](docs/source/tutorials/chat.rst)
- [docs/source/tutorials/first_finetune_tutorial.rst](docs/source/tutorials/first_finetune_tutorial.rst)
- [docs/source/tutorials/lora_finetune.rst](docs/source/tutorials/lora_finetune.rst)
- [docs/source/tutorials/qat_finetune.rst](docs/source/tutorials/qat_finetune.rst)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)

</details>



## Purpose and Scope

This document provides an overview of the fundamental architectural patterns and design principles of torchtune. The library is built around a layered architecture that balances ease of use with deep hackability.

The core of torchtune is defined by six primary pillars:

1.  **Configuration System** - A YAML-based declarative system for defining training parameters and instantiating Python objects.
2.  **Recipe System** - Structured, end-to-end training pipelines that implement specific methodologies (e.g., SFT, RLHF).
3.  **Model Architecture** - Modular transformer building blocks and model builders for popular LLM families.
4.  **PEFT and LoRA** - Parameter-efficient fine-tuning abstractions including LoRA, QLoRA, and DoRA.
5.  **Multimodal Support** - Architectures and data pipelines for Vision-Language models like Llama 3.2 Vision.
6.  **Mixture of Experts (MoE)** - Specialized architectures for sparse models like Llama4 Scout and Maverick.

For detailed technical deep-dives into each area, refer to the following child pages:
- [Configuration System](#3.1)
- [Recipe System](#3.2)
- [Model Architecture](#3.3)
- [PEFT and LoRA](#3.4)
- [Multimodal Models](#3.5)
- [Mixture of Experts (MoE)](#3.6)

Sources: [docs/source/overview.rst:37-51](), [README.md:25-34]()

---

## Design Philosophy

torchtune adheres to [PyTorch’s design philosophy](https://pytorch.org/docs/stable/community/design.html), prioritizing "usability over everything else."

*   **Native PyTorch**: No heavy-weight wrappers or complex training frameworks. Recipes are written in standard PyTorch, making them easy to read and debug [docs/source/overview.rst:60-64]().
*   **Simplicity and Extensibility**: torchtune prefers composition over inheritance. It avoids deep class hierarchies, favoring modular building blocks that can be easily rearranged [docs/source/overview.rst:66-74]().
*   **Correctness**: A high bar is set for numerical parity. Components are verified against reference implementations through unit, checkpoint, and integration tests [docs/source/overview.rst:76-83]().
*   **Airtight Configs**: Configs should only contain fields that are actually used by the recipe, ensuring full clarity on the options used for a specific run [docs/source/deep_dives/configs.rst:170-177]().

Sources: [docs/source/overview.rst:55-83](), [README.md:28-34]()

---

## System Architecture: From Config to Code

The following diagram bridges the gap between the "Natural Language" configuration space and the "Code Entity" space, showing how a user command translates into specific class instantiations.

### Configuration and Component Dispatch

```mermaid
graph TD
    subgraph "Natural Language / User Space"
        YAML["YAML Config File<br/>(e.g., llama3_1/8B_lora.yaml)"]
        CLI["CLI Overrides<br/>(e.g., epochs=1)"]
    end

    subgraph "torchtune.config (Code Entity Space)"
        PARSE["@config.parse<br/>Decorator"]
        DICT_CFG["DictConfig<br/>(OmegaConf Object)"]
        INSTANTIATE["config.instantiate()<br/>Function"]
    end

    subgraph "torchtune.models (Code Entity Space)"
        BUILDER["Model Builder Function<br/>(e.g., lora_llama3_1_8b)"]
        MODEL_CLASS["TransformerDecoder<br/>Class"]
    end

    subgraph "torchtune.datasets (Code Entity Space)"
        DATA_BUILDER["Dataset Builder<br/>(e.g., alpaca_dataset)"]
        DATA_CLASS["SFTDataset<br/>Class"]
    end

    YAML --> PARSE
    CLI --> PARSE
    PARSE --> DICT_CFG
    DICT_CFG --> INSTANTIATE
    
    INSTANTIATE -- "Uses _component_: torchtune.models..." --> BUILDER
    INSTANTIATE -- "Uses _component_: torchtune.datasets..." --> DATA_BUILDER
    
    BUILDER --> MODEL_CLASS
    DATA_BUILDER --> DATA_CLASS
```

**Diagram: Mapping Config Definitions to Code Entities**

Sources: [docs/source/deep_dives/configs.rst:24-139](), [docs/source/overview.rst:37-51]()

---

## The Recipe Lifecycle

Recipes orchestrate the interaction between models, datasets, and optimizers. They are the primary entry points for users and follow a strict lifecycle to ensure consistency across different training methods.

### Recipe Execution Flow

```mermaid
graph TB
    subgraph "tune run Dispatch"
        REGISTRY["_recipe_registry.py<br/>_ALL_RECIPES"]
        RUNNER["tune CLI runner"]
    end

    subgraph "Recipe Lifecycle (FTRecipeInterface)"
        INIT["__init__(cfg)<br/>Basic state setup"]
        SETUP["setup(cfg)<br/>Heavy object instantiation"]
        TRAIN["train()<br/>The training loop"]
        CLEANUP["cleanup()<br/>Resource release"]
    end

    subgraph "Orchestration"
        LOAD_CKPT["checkpointer.load_checkpoint()"]
        FSDP_WRAP["Distributed Training Setup<br/>(FSDP/TP)"]
        STEP["Optimizer Step"]
        SAVE["checkpointer.save_checkpoint()"]
    end

    REGISTRY --> RUNNER
    RUNNER -- "Instantiates" --> INIT
    INIT --> SETUP
    SETUP --> LOAD_CKPT
    SETUP --> FSDP_WRAP
    SETUP --> TRAIN
    TRAIN --> STEP
    TRAIN --> SAVE
    TRAIN --> CLEANUP
```

**Diagram: Recipe Lifecycle and Orchestration**

Sources: [docs/source/deep_dives/recipe_deepdive.rst:55-120](), [torchtune/_recipe_registry.py:24-44]()

---

## Core Pillars Overview

### 1. Configuration System
torchtune uses YAML configs to define every aspect of a training run. The system relies on the `_component_` key to specify the dotpath of the Python class or function to be created [docs/source/deep_dives/configs.rst:52-60](). The `config.instantiate` function then resolves these dotpaths at runtime [docs/source/deep_dives/configs.rst:90-95]().
For details, see [Configuration System](#3.1).

### 2. Recipe System
Recipes are "targeted" end-to-end pipelines. Unlike monolithic trainers, torchtune provides separate recipes for different hardware setups (single-device vs. distributed) and methods (Full vs. LoRA) to keep the code readable [docs/source/tutorials/first_finetune_tutorial.rst:92-97]().
For details, see [Recipe System](#3.2).

### 3. Model Architecture
Models are built using modular components like `TransformerDecoder`, `MultiHeadAttention`, and `FeedForward` [torchtune/models/gemma2/_model_builders.py:19-41](). Builders like `llama3_8b` provide a high-level API to construct specific configurations [torchtune/models/llama3/_model_builders.py]().
For details, see [Model Architecture](#3.3).

### 4. PEFT and LoRA
Parameter-Efficient Fine-Tuning is a first-class citizen. torchtune implements `LoRALinear` which wraps standard linear layers to add trainable low-rank adapters while freezing the base weights [docs/source/tutorials/lora_finetune.rst:90-128](). It also supports advanced variants like QLoRA (quantized base weights) and DoRA.
For details, see [PEFT and LoRA](#3.4).

### 5. Multimodal Models
torchtune supports Vision-Language Models (VLMs) through architectures like `EarlyFusionModel` and `DeepFusionModel`. These integrate vision encoders (e.g., CLIP) with transformer decoders to process interleaved text and image data [torchtune/models/llama3_2_vision/_model_builders.py]().
For details, see [Multimodal Models](#3.5).

### 6. Mixture of Experts (MoE)
Sparse architectures like Llama4 utilize MoE to scale model capacity efficiently. torchtune implements these using `TokenChoiceTopKRouter` and `GroupedExperts` to route tokens to a subset of available parameters [torchtune/models/llama4/_model_builders.py]().
For details, see [Mixture of Experts (MoE)](#3.6).

Sources: [README.md:28-34](), [docs/source/overview.rst:37-51](), [docs/source/deep_dives/recipe_deepdive.rst:17-34]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_config.rst](docs/source/api_ref_config.rst)
- [docs/source/deep_dives/configs.rst](docs/source/deep_dives/configs.rst)
- [docs/source/deep_dives/recipe_deepdive.rst](docs/source/deep_dives/recipe_deepdive.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/tutorials/chat.rst](docs/source/tutorials/chat.rst)
- [docs/source/tutorials/first_finetune_tutorial.rst](docs/source/tutorials/first_finetune_tutorial.rst)
- [docs/source/tutorials/lora_finetune.rst](docs/source/tutorials/lora_finetune.rst)
- [docs/source/tutorials/qat_finetune.rst](docs/source/tutorials/qat_finetune.rst)
- [tests/torchtune/config/test_config_utils.py](tests/torchtune/config/test_config_utils.py)
- [tests/torchtune/config/test_parse.py](tests/torchtune/config/test_parse.py)
- [tests/torchtune/utils/test_logging.py](tests/torchtune/utils/test_logging.py)
- [torchtune/_cli/run.py](torchtune/_cli/run.py)
- [torchtune/config/__init__.py](torchtune/config/__init__.py)
- [torchtune/config/_instantiate.py](torchtune/config/_instantiate.py)
- [torchtune/config/_parse.py](torchtune/config/_parse.py)
- [torchtune/config/_utils.py](torchtune/config/_utils.py)
- [torchtune/modules/common_utils.py](torchtune/modules/common_utils.py)
- [torchtune/utils/_logging.py](torchtune/utils/_logging.py)

</details>



## Purpose and Scope

This document explains torchtune's configuration system, which enables declarative specification of training parameters, model architectures, and dataset configurations through YAML files and command-line overrides. The system is built on [OmegaConf](https://omegaconf.readthedocs.io/) and emphasizes an "airtight" philosophy where configs serve as the single source of truth for reproducing a training run.

Key features documented here include the `_component_` pattern for dynamic object creation, the `config.instantiate` API, CLI overrides, and the `@config.parse` decorator used to bridge YAML files with recipe logic.

---

## Configuration Architecture

The configuration system decouples the **Recipe Class** (the training logic) from the **Config** (the parameters). This allows the same recipe to support different model families or datasets simply by swapping the configuration file.

### System Flow: From YAML to Python Object

The following diagram illustrates how a string-based configuration is transformed into live Python entities within a recipe.

**Config Entity Mapping**
```mermaid
graph TD
    YAML["YAML Config File<br/>(e.g., llama3/8B_lora.yaml)"]
    CLI["CLI Overrides<br/>(e.g., model.lora_rank=16)"]
    
    subgraph "torchtune.config namespace"
        PARSE["@config.parse<br/>(Decorator)"]
        MERGE["_merge_yaml_and_cli_args()"]
        INST["instantiate()"]
        GET_COMP["_get_component_from_path()"]
    end

    subgraph "Recipe Execution"
        DICT["OmegaConf DictConfig"]
        RECIPE["Recipe Class<br/>(e.g., LoRAFinetuneRecipeDistributed)"]
    end

    YAML --> PARSE
    CLI --> PARSE
    PARSE --> MERGE
    MERGE --> DICT
    DICT --> RECIPE
    RECIPE -- "calls" --> INST
    INST -- "uses" --> GET_COMP
    
    GET_COMP -- "imports" --> OBJ["Python Entity<br/>(Class/Function)"]
    OBJ -- "returns" --> INSTANCE["Live Component Instance<br/>(Model, Dataset, etc.)"]
```
**Sources:** [torchtune/config/_parse.py:1-100](), [torchtune/config/_instantiate.py:69-167](), [torchtune/config/_utils.py:121-210]()

---

## YAML Configuration Files

### Structure and Location
Configs are YAML files typically located in `recipes/configs/`. They define scalar hyperparameters (e.g., `batch_size`, `epochs`) and complex components.

```yaml
# Example snippet from llama3/8B_lora.yaml
seed: 42
device: cuda
dtype: bf16

# Component definition
model:
  _component_: torchtune.models.llama3.lora_llama3_8b
  lora_rank: 8
  lora_alpha: 16

# Interpolation syntax
output_dir: /tmp/lora_finetune
metric_logger:
  _component_: torchtune.training.metric_logging.DiskLogger
  log_dir: ${output_dir}
```

### Interpolation Syntax
torchtune supports OmegaConf interpolation, allowing one field to reference another using `${key}`. This ensures consistency across related parameters like `output_dir` and logging paths [docs/source/deep_dives/configs.rst:140-152]().

**Sources:** [docs/source/deep_dives/configs.rst:35-49](), [torchtune/config/_instantiate.py:152-153]()

---

## The `_component_` Pattern and `instantiate`

### The `_component_` Field
The core of the system is the `_component_` key. Its value must be a **dotted path** to a Python callable (class or function). All other keys at the same level are passed as keyword arguments to that callable [docs/source/deep_dives/configs.rst:50-68]().

### `torchtune.config.instantiate`
The `instantiate` function is the primary mechanism for turning a config section into an object. It recursively processes the dictionary:
1. Resolves the dotted path via `_get_component_from_path` [torchtune/config/_utils.py:37-119]().
2. Recursively instantiates any nested components [torchtune/config/_instantiate.py:27-66]().
3. Calls the resolved component with merged arguments from the config and any manual overrides passed to `instantiate` [torchtune/config/_instantiate.py:148-150]().

**Example Usage in Recipe:**
```python
# Inside Recipe.setup()
self._model = config.instantiate(cfg.model)
self._tokenizer = config.instantiate(cfg.tokenizer)
```
**Sources:** [torchtune/config/_instantiate.py:69-167](), [docs/source/deep_dives/configs.rst:70-86]()

---

## CLI Overrides and `@config.parse`

### The `@config.parse` Decorator
Recipes use the `@config.parse` decorator on their entry-point function. This decorator handles the heavy lifting of:
1. Using `TuneRecipeArgumentParser` to find the `--config` flag [torchtune/config/_parse.py:141-150]().
2. Loading the YAML file via `OmegaConf.load`.
3. Merging unknown command-line arguments as overrides using `_merge_yaml_and_cli_args` [torchtune/config/_utils.py:121-210]().

### Override Syntax
Overrides follow a `key=value` pattern. Nested fields are accessed via dot notation.
- **Addition/Update:** `model.lora_rank=32`
- **Removal:** Use the `~` prefix to remove a key from the config, e.g., `~optimizer.weight_decay` [torchtune/config/_utils.py:161-173]().

**Component Overrides:**
If a CLI arg overrides a field containing a `_component_`, the user can provide just the new dotted path:
`dataset=torchtune.datasets.alpaca_dataset` [torchtune/config/_utils.py:127-130]().

**Sources:** [torchtune/config/_parse.py:120-160](), [torchtune/config/_utils.py:121-210](), [docs/source/deep_dives/configs.rst:211-230]()

---

## Config Validation

torchtune provides a `tune validate` command to verify that a configuration is well-formed before starting a potentially expensive training run.

**Data Flow in Validation:**
```mermaid
graph LR
    CLI_CMD["tune validate config.yaml"]
    REGISTRY["_recipe_registry.py"]
    PARSER["TuneRecipeArgumentParser"]
    INST["config.instantiate()"]
    VALID["Validation Result"]

    CLI_CMD --> PARSER
    PARSER --> REGISTRY
    REGISTRY -- "checks paths" --> INST
    INST -- "dry run init" --> VALID
```
Validation ensures that:
- All `_component_` paths are importable [torchtune/config/_utils.py:105-118]().
- Required arguments for components are present in the config [docs/source/deep_dives/configs.rst:83-86]().
- Dotpaths do not use relative imports (e.g., `.models.llama`) [torchtune/config/_utils.py:70-76]().

**Sources:** [docs/source/deep_dives/configs.rst:153-165](), [torchtune/config/_utils.py:67-119]()

---

## Airtight Config Philosophy

The library encourages **Airtight Configs**:
1. **No Hidden Defaults:** Recipes should ideally get all parameters from the config rather than hardcoding defaults in Python.
2. **Minimalism:** Only include fields that are actually used by the recipe. Unused "alternative" components should be removed to prevent confusion [docs/source/deep_dives/configs.rst:170-190]().
3. **Public APIs:** Configs should only use public dotted paths (e.g., `torchtune.models.llama3.llama3_8b`) rather than internal file paths [docs/source/deep_dives/configs.rst:191-208]().

**Sources:** [docs/source/deep_dives/configs.rst:166-208]()

---

# Page: Recipe System

# Recipe System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/deep_dives/configs.rst](docs/source/deep_dives/configs.rst)
- [docs/source/deep_dives/recipe_deepdive.rst](docs/source/deep_dives/recipe_deepdive.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [docs/source/overview.rst](docs/source/overview.rst)
- [docs/source/tutorials/chat.rst](docs/source/tutorials/chat.rst)
- [docs/source/tutorials/first_finetune_tutorial.rst](docs/source/tutorials/first_finetune_tutorial.rst)
- [docs/source/tutorials/lora_finetune.rst](docs/source/tutorials/lora_finetune.rst)
- [docs/source/tutorials/qat_finetune.rst](docs/source/tutorials/qat_finetune.rst)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)

</details>



## Purpose and Scope

This document describes the Recipe System in torchtune, which provides the core execution layer for LLM training workflows. Recipes are the primary entry points for fine-tuning operations, orchestrating all training components including model initialization, data loading, optimization, and checkpointing.

For information about configuring recipes, see **Section 3.1 Configuration System**. For details on specific training techniques (full fine-tuning, LoRA, DPO, etc.), see **Section 4 Training Recipes**.

---

## What Are Recipes?

Recipes are **targeted, end-to-end training scripts** that implement specific fine-tuning methodologies with carefully chosen features. Each recipe is a self-contained Python module that coordinates all aspects of a training run without relying on complex training frameworks or deep inheritance hierarchies.

Key characteristics:
- **Self-contained**: Each recipe explicitly outlines its training logic [docs/source/deep_dives/recipe_deepdive.rst:1-20]().
- **Feature-focused**: Implements a specific set of optimizations (e.g., FSDP + Activation Checkpointing) [recipes/full_finetune_distributed.py:58-82]().
- **Hackable**: Written in native PyTorch with minimal abstraction layers [README.md:28-30]().
- **Configuration-driven**: All parameters specified via YAML configs and CLI overrides [README.md:33-34]().

Recipes handle:
- Model instantiation and weight loading [recipes/full_finetune_distributed.py:584-600]().
- Distributed training setup (FSDP, Tensor Parallelism) [recipes/full_finetune_distributed.py:143-189]().
- Data pipeline construction [recipes/full_finetune_distributed.py:796-845]().
- Optimizer and learning rate scheduler configuration [recipes/full_finetune_distributed.py:743-794]().
- Training loop execution with gradient accumulation [recipes/full_finetune_distributed.py:91-101]().
- Checkpoint saving and loading [recipes/full_finetune_distributed.py:103-111]().
- Metric logging [recipes/full_finetune_distributed.py:113-114]().

Sources: [docs/source/deep_dives/recipe_deepdive.rst:1-51](), [docs/source/overview.rst:46-50](), [recipes/full_finetune_distributed.py:53-121]()

---

## Recipe Interface

All training recipes implement the `FTRecipeInterface` base class, which defines a standard lifecycle:

### Recipe Interface Structure
Title: FTRecipeInterface Lifecycle
```mermaid
graph TB
    Interface["FTRecipeInterface"]
    Init["__init__(cfg: DictConfig)"]
    Setup["setup(cfg: DictConfig)"]
    Train["train()"]
    
    Interface --> Init
    Interface --> Setup
    Interface --> Train
    
    Init --> |"Parse config<br/>Initialize attributes"| InitDetails["• Device setup<br/>• Dtype configuration<br/>• Distributed backend<br/>• Logging attributes<br/>• Recipe state (epochs, seed)"]
    
    Setup --> |"Initialize components"| SetupDetails["• Load checkpoint<br/>• Instantiate model<br/>• Setup optimizer<br/>• Setup data pipeline<br/>• Setup LR scheduler<br/>• Setup metric logger"]
    
    Train --> |"Execute training"| TrainDetails["• Epoch loop<br/>• Batch iteration<br/>• Forward/backward pass<br/>• Gradient accumulation<br/>• Optimizer step<br/>• Checkpoint saving<br/>• Metric logging"]
```

**Core Interface Methods**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `__init__(cfg)` | Initialize recipe state and training configuration | Once at recipe instantiation [recipes/full_finetune_distributed.py:133-134]() |
| `setup(cfg)` | Load checkpoints and instantiate all training components | Once before training starts [recipes/full_finetune_distributed.py:325-326]() |
| `train()` | Execute the main training loop | Once after setup completes [recipes/full_finetune_distributed.py:847-848]() |

Sources: [torchtune/recipe_interfaces.py:15-40](), [recipes/full_finetune_distributed.py:53-133](), [recipes/lora_finetune_distributed.py:49-132]()

---

## Recipe Lifecycle

### Recipe Execution Flow

The following diagram shows how a recipe progresses from instantiation to completion:

Title: Recipe Execution Sequence
```mermaid
sequenceDiagram
    participant User
    participant CLI as tune CLI
    participant Config as Config Parser
    participant Recipe as Recipe Instance
    participant Components as Model/Optimizer/Data
    
    User->>CLI: tune run recipe_name --config cfg.yaml
    CLI->>Config: @config.parse decorator
    Config->>Recipe: __init__(cfg)
    
    Note over Recipe: Initialize recipe state
    Recipe->>Recipe: Set device, dtype, distributed backend
    Recipe->>Recipe: Initialize logging attributes
    
    CLI->>Recipe: setup(cfg)
    
    Note over Recipe: Load checkpoint and initialize components
    Recipe->>Recipe: _checkpoint_client.load_base_checkpoint()
    Recipe->>Components: _setup_model(model_state_dict)
    Recipe->>Components: _setup_optimizer(opt_state_dict)
    Recipe->>Components: _setup_data(cfg_dataset)
    
    Note over Recipe: Update recipe state from checkpoint
    Recipe->>Recipe: _update_recipe_state(ckpt_dict)
    
    CLI->>Recipe: train()
    
    loop For each epoch
        loop For each batch
            Recipe->>Components: Forward/backward pass
            alt Gradient Accumulation Step
                Recipe->>Components: Optimizer step
                Recipe->>Recipe: Log metrics
            end
        end
        Recipe->>Recipe: Save epoch checkpoint
    end
    
    Recipe->>Recipe: Save final checkpoint
    Recipe->>User: Training complete
```

Sources: [recipes/full_finetune_distributed.py:325-500](), [recipes/lora_finetune_single_device.py:245-367](), [torchtune/training/checkpointing/_checkpoint_client.py:40-60]()

---

### Setup Phase Details

The `setup()` method follows a specific order to correctly initialize all components:

Title: Component Initialization Order
```mermaid
graph TD
    Start["setup(cfg) called"]
    LoadCkpt["Load base checkpoint<br/>_checkpoint_client.load_base_checkpoint()"]
    SetupModel["Setup model<br/>_setup_model()"]
    SetupTokenizer["Setup tokenizer<br/>config.instantiate(cfg.tokenizer)"]
    SetupOptim["Setup optimizer<br/>_setup_optimizer()"]
    SetupLoss["Setup loss function<br/>config.instantiate(cfg.loss)"]
    SetupData["Setup dataloader<br/>_setup_data()"]
    UpdateState["Update recipe state<br/>_update_recipe_state()"]
    SetupLR["Setup LR scheduler<br/>_setup_lr_scheduler()"]
    End["Ready for train()"]
    
    Start --> LoadCkpt
    LoadCkpt --> SetupModel
    SetupModel --> SetupTokenizer
    SetupTokenizer --> SetupOptim
    SetupOptim --> UpdateState
    UpdateState --> SetupLoss
    SetupLoss --> SetupData
    SetupData --> SetupLR
    SetupLR --> End
```

**Critical Dependencies:**
1. Model must be instantiated before optimizer (optimizer needs model parameters) [recipes/full_finetune_distributed.py:336-390]().
2. Tokenizer and loss function must exist before dataloader (for collate function) [recipes/full_finetune_distributed.py:336-425]().
3. Dataloader must be set up before LR scheduler (to compute `steps_per_epoch`) [recipes/full_finetune_distributed.py:425-460]().

Sources: [recipes/full_finetune_distributed.py:325-500](), [recipes/lora_finetune_distributed.py:295-437]()

---

## Recipe Registry and Dispatch

The recipe registry serves as the central mapping between human-readable names used in the CLI and the underlying Python scripts and YAML configurations.

### Recipe Taxonomy
Title: Recipe Registry Organization
```mermaid
graph TB
    Registry["_ALL_RECIPES (torchtune/_recipe_registry.py)"]
    
    RecipeEntry["Recipe Object"]
    Registry --> RecipeEntry
    
    RecipeEntry --> Name["name: 'full_finetune_distributed'"]
    RecipeEntry --> File["file_path: 'full_finetune_distributed.py'"]
    RecipeEntry --> Configs["configs: List[Config]"]
    RecipeEntry --> Dist["supports_distributed: bool"]
    
    Configs --> C1["name: 'llama3/8B_full'"]
    Configs --> C2["name: 'mistral/7B_full'"]
```

**tune run Dispatch Flow:**
1. **Lookup**: When `tune run <name>` is called, the CLI searches `_ALL_RECIPES` for a matching `Recipe.name` [torchtune/_recipe_registry.py:24-130]().
2. **Path Resolution**: The `file_path` is resolved relative to the `recipes/` directory.
3. **Execution**: The script is executed, and the `@config.parse` decorator handles the YAML configuration loading [recipes/full_finetune_distributed.py:1552-1560]().

Sources: [torchtune/_recipe_registry.py:7-23](), [torchtune/_recipe_registry.py:131-180]()

---

## Recipe Types and Variants

torchtune provides recipes organized by training methodology and device configuration:

### Recipe Feature Matrix

| Recipe Class | FSDP | AC | AO | GA | OiB | Precisions |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| `FullFinetuneRecipeDistributed` | ✓ | ✓ | ✓ | ✓ | ✓ | bf16/fp32 |
| `FullFinetuneRecipeSingleDevice` | ✗ | ✓ | ✓ | ✓ | ✓ | bf16/fp32 |
| `LoRAFinetuneRecipeDistributed` | ✓ | ✓ | ✓ | ✓ | ✗ | bf16/fp32 |
| `LoRAFinetuneRecipeSingleDevice` | ✗ | ✓ | ✓ | ✓ | ✗ | bf16/fp32 |
| `QATRecipeDistributed` | ✓ | ✓ | ✓ | ✓ | ✓ | bf16/fp32 |

*AC: Activation Checkpointing, AO: Activation Offloading, GA: Gradient Accumulation, OiB: Optimizer in Backward.*

Sources: [recipes/full_finetune_distributed.py:53-131](), [recipes/lora_finetune_distributed.py:49-132](), [recipes/qat_distributed.py:48-135](), [recipes/full_finetune_single_device.py:39-122]()

---

## Memory Optimization Features

Recipes implement multiple memory optimization techniques configurable via YAML:

Title: Memory Optimization Logic
```mermaid
graph TB
    Optimizations["Memory Optimizations"]
    
    AC["Activation Checkpointing<br/>enable_activation_checkpointing"]
    AO["Activation Offloading<br/>enable_activation_offloading"]
    FSDP["FSDP Sharding<br/>fsdp_cpu_offload"]
    GA["Gradient Accumulation<br/>gradient_accumulation_steps"]
    OIB["Optimizer in Backward<br/>optimizer_in_bwd"]
    
    Optimizations --> AC
    Optimizations --> AO
    Optimizations --> FSDP
    Optimizations --> GA
    Optimizations --> OIB
```

**Feature Details:**
- **Activation Offloading**: Drops activations to CPU during forward and brings them back during backward. Requires `enable_activation_checkpointing=True` [recipes/full_finetune_distributed.py:72-82]().
- **Optimizer in Backward**: Fuses the optimizer step into the backward pass to reduce gradient memory. Incompatible with `gradient_accumulation_steps > 1` [recipes/full_finetune_single_device.py:82-87]().
- **FSDP Sharding**: Supports `FULL_SHARD` and `SHARD_GRAD_OP` strategies via `fsdp_reshard_after_forward` [recipes/full_finetune_distributed.py:59-62]().

Sources: [recipes/full_finetune_distributed.py:58-118](), [recipes/full_finetune_single_device.py:44-108]()

---

## Recipe State and Checkpointing

Recipes maintain internal state variables that are persisted to checkpoints for resumption.

**Key State Variables:**
- `epochs_run`: Tracks completed training epochs [recipes/full_finetune_distributed.py:154-155]().
- `global_step`: Tracks total optimization steps across epochs [recipes/full_finetune_distributed.py:143]().
- `seed`: Persisted to ensure deterministic resumption [recipes/full_finetune_distributed.py:157-164]().

**Resumption Logic:**
When `resume_from_checkpoint=True`, the `CheckpointClient` loads the recipe state dictionary. The recipe then updates its attributes via `_update_recipe_state()` [recipes/full_finetune_distributed.py:284-323]().

Sources: [recipes/full_finetune_distributed.py:133-323](), [torchtune/training/checkpointing/_checkpoint_client.py:40-55]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_generation.rst](docs/source/api_ref_generation.rst)
- [docs/source/api_ref_modules.rst](docs/source/api_ref_modules.rst)
- [tests/torchtune/generation/test_generation.py](tests/torchtune/generation/test_generation.py)
- [tests/torchtune/modules/test_attention.py](tests/torchtune/modules/test_attention.py)
- [tests/torchtune/modules/test_common_utils.py](tests/torchtune/modules/test_common_utils.py)
- [tests/torchtune/modules/test_early_exit_loss.py](tests/torchtune/modules/test_early_exit_loss.py)
- [tests/torchtune/modules/test_embedding_utils.py](tests/torchtune/modules/test_embedding_utils.py)
- [tests/torchtune/modules/test_kv_cache.py](tests/torchtune/modules/test_kv_cache.py)
- [tests/torchtune/modules/test_layer_dropout.py](tests/torchtune/modules/test_layer_dropout.py)
- [tests/torchtune/modules/test_transformer_decoder.py](tests/torchtune/modules/test_transformer_decoder.py)
- [torchtune/generation/__init__.py](torchtune/generation/__init__.py)
- [torchtune/generation/_generation.py](torchtune/generation/_generation.py)
- [torchtune/models/gemma2/_attention.py](torchtune/models/gemma2/_attention.py)
- [torchtune/modules/__init__.py](torchtune/modules/__init__.py)
- [torchtune/modules/attention.py](torchtune/modules/attention.py)
- [torchtune/modules/attention_utils.py](torchtune/modules/attention_utils.py)
- [torchtune/modules/early_exit_loss.py](torchtune/modules/early_exit_loss.py)
- [torchtune/modules/embedding_utils.py](torchtune/modules/embedding_utils.py)
- [torchtune/modules/kv_cache.py](torchtune/modules/kv_cache.py)
- [torchtune/modules/layer_dropout.py](torchtune/modules/layer_dropout.py)
- [torchtune/modules/moe/experts.py](torchtune/modules/moe/experts.py)
- [torchtune/modules/moe/indices.py](torchtune/modules/moe/indices.py)
- [torchtune/modules/moe/moe.py](torchtune/modules/moe/moe.py)
- [torchtune/modules/moe/utils.py](torchtune/modules/moe/utils.py)
- [torchtune/modules/transformer.py](torchtune/modules/transformer.py)

</details>



## Purpose and Scope

This page documents the core transformer architecture components in torchtune. These components form the foundation for all LLM models supported in torchtune (Llama, Gemma, Mistral, Phi, Qwen, etc.).

**What this page covers:**
- `TransformerDecoder` - The top-level decoder architecture.
- `TransformerSelfAttentionLayer` and `TransformerCrossAttentionLayer` - Layer building blocks.
- `MultiHeadAttention` - Multi-head, grouped-query (GQA), and multi-query (MQA) attention.
- `KVCache` - Key-value caching for efficient inference.
- Core building blocks: `FeedForward`, `RoPE`, `RMSNorm`.

**Related pages:**
- For parameter-efficient fine-tuning with LoRA, see [PEFT and LoRA](3.4)
- For configuration of models, see [Configuration System](3.1)
- For training workflows using these models, see [Recipe System](3.2)

---

## Architecture Overview

torchtune implements a standard decoder-only transformer architecture. All supported models share this core architecture with variations in hyperparameters and specific components.

The architecture follows a layered design:

```mermaid
graph TB
    Input["Input Tokens<br/>[batch, seq_len]"]
    TokEmbed["tok_embeddings<br/>nn.Embedding"]
    Layers["layers<br/>nn.ModuleList of TransformerLayers"]
    Norm["norm<br/>RMSNorm/LayerNorm"]
    Output["output<br/>nn.Linear"]
    OutputTokens["Output Logits<br/>[batch, seq_len, vocab_size]"]
    
    Input --> TokEmbed
    TokEmbed --> Layers
    Layers --> Norm
    Norm --> Output
    Output --> OutputTokens
    
    subgraph "TransformerDecoder [torchtune/modules/transformer.py]"
        TokEmbed
        Layers
        Norm
        Output
    end
```
**Sources:** [torchtune/modules/transformer.py:331-402]()

---

## TransformerDecoder

`TransformerDecoder` is the top-level module that orchestrates the entire decoder architecture. It manages token embeddings, a stack of transformer layers, output normalization, and the output projection.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| Token embedding | `tok_embeddings: nn.Embedding` |
| Layer stack | `layers: nn.ModuleList` of transformer layers |
| Output normalization | `norm: nn.Module` (e.g., `RMSNorm`) |
| Output projection | `output: nn.Linear` or `TiedLinear` |
| KV-cache management | `setup_caches()`, `reset_caches()` |
| Hidden state tracking | `output_hidden_states: list[int]` |

### Forward Pass Logic

The forward pass processes input tokens through the following stages:

```mermaid
graph LR
    Tokens["tokens<br/>[b, s]"]
    Embed["tok_embeddings<br/>[b, s, d]"]
    Layer1["layers[0]<br/>TransformerSelfAttentionLayer"]
    Layer2["layers[1]"]
    LayerN["layers[n-1]"]
    Norm["norm<br/>RMSNorm"]
    Output["output<br/>nn.Linear"]
    Logits["logits<br/>[b, s, vocab]"]
    
    Tokens --> Embed
    Embed --> Layer1
    Layer1 --> Layer2
    Layer2 -.-> LayerN
    LayerN --> Norm
    Norm --> Output
    Output --> Logits
```

**Key methods:**

| Method | Purpose |
|--------|---------|
| `forward()` | Main forward pass through the decoder [torchtune/modules/transformer.py:535-612]() |
| `setup_caches()` | Initialize KV caches for inference [torchtune/modules/transformer.py:413-461]() |
| `caches_are_setup()` | Check if caches are initialized [torchtune/modules/transformer.py:463-470]() |
| `reset_caches()` | Clear cache contents without deallocation [torchtune/modules/transformer.py:484-490]() |

**Sources:** [torchtune/modules/transformer.py:331-675]()

---

## Transformer Layers

torchtune provides two primary types of transformer layers. Both follow a pre-normalization pattern (norm-first).

### TransformerSelfAttentionLayer

`TransformerSelfAttentionLayer` implements a standard decoder layer with self-attention and feed-forward components.

**Architecture diagram:**

```mermaid
graph TB
    Input["x<br/>[b, s, d]"]
    SaNorm["sa_norm<br/>RMSNorm"]
    Attn["attn<br/>MultiHeadAttention"]
    SaScale["sa_scale<br/>Optional scaling"]
    Residual1["Residual +"]
    MlpNorm["mlp_norm<br/>RMSNorm"]
    Mlp["mlp<br/>FeedForward / MoE"]
    MlpScale["mlp_scale<br/>Optional scaling"]
    Residual2["Residual +"]
    Output["output<br/>[b, s, d]"]
    
    Input --> SaNorm
    SaNorm --> Attn
    Attn --> SaScale
    SaScale --> Residual1
    Input --> Residual1
    Residual1 --> MlpNorm
    MlpNorm --> Mlp
    Mlp --> MlpScale
    MlpScale --> Residual2
    Residual1 --> Residual2
    Residual2 --> Output
```

**Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `attn` | `MultiHeadAttention` | Self-attention mechanism [torchtune/modules/attention.py:18]() |
| `mlp` | `nn.Module` | Feed-forward network (e.g., `FeedForward`) [torchtune/modules/feed_forward.py:13]() |
| `sa_norm` | `nn.Module` | Pre-attention normalization [torchtune/modules/rms_norm.py:16]() |
| `mlp_norm` | `nn.Module` | Pre-MLP normalization |

**Sources:** [torchtune/modules/transformer.py:17-141]()

### TransformerCrossAttentionLayer

Used in multimodal models (like Llama 3.2 Vision), this layer allows decoder tokens to attend to external encoder outputs (e.g., vision embeddings).

**Key differences:**
- Attention operates between `x` (decoder) and `encoder_input` (encoder embeddings).
- Includes `ca_scale` and `mlp_scale` often implemented as `TanhGate` [torchtune/modules/tanh_gate.py:11]().

**Sources:** [torchtune/modules/transformer.py:144-313]()

---

## MultiHeadAttention

`MultiHeadAttention` implements the core attention mechanism with support for Multi-Head Attention (MHA), Grouped Query Attention (GQA), and Multi-Query Attention (MQA).

### Attention Variants

torchtune supports three attention patterns through the `num_kv_heads` parameter:

| Variant | `num_kv_heads` | Description |
|---------|----------------|-------------|
| **MHA** | `num_heads` | Each query head has a unique KV head. |
| **GQA** | `< num_heads` | Multiple query heads share a single KV head. [torchtune/modules/attention.py:20-26]() |
| **MQA** | `1` | All query heads share one KV head. |

### Core Components and Data Flow

```mermaid
graph LR
    X["x (query)<br/>[b, s_x, d]"]
    Y["y (key/value)<br/>[b, s_y, d]"]
    
    X --> QProj["q_proj [nn.Linear]"]
    Y --> KProj["k_proj [nn.Linear]"]
    Y --> VProj["v_proj [nn.Linear]"]
    
    QProj --> QNorm["q_norm<br/>Optional"]
    KProj --> KNorm["k_norm<br/>Optional"]
    
    QNorm --> PosEmbed["pos_embeddings<br/>RotaryPositionalEmbeddings"]
    KNorm --> PosEmbed
    VProj --> Attention["_attention_call<br/>SDPA or FlexAttention"]
    PosEmbed --> Attention
    
    Attention --> OutProj["output_proj"]
    OutProj --> Out["output<br/>[b, s_x, d]"]
```

**Implementation Details:**
- **Positional Embeddings:** Uses `RotaryPositionalEmbeddings` (RoPE) [torchtune/modules/position_embeddings.py:18]().
- **Attention Backend:** Automatically selects between `scaled_dot_product_attention` and `flex_attention` based on hardware and sample packing [torchtune/modules/attention_utils.py:185-212]().

**Sources:** [torchtune/modules/attention.py:18-303](), [torchtune/modules/attention_utils.py:12-61]()

---

## KVCache

`KVCache` is a standalone `nn.Module` for caching key and value tensors during autoregressive inference.

### Implementation

```mermaid
graph TB
    subgraph "KVCache [torchtune/modules/kv_cache.py]"
        KCache["k_cache [Buffer]<br/>[B, H, MaxS, D]"]
        VCache["v_cache [Buffer]<br/>[B, H, MaxS, D]"]
        CachePos["cache_pos [Buffer]<br/>[MaxS] tracker"]
    end
    
    Update["update(k_val, v_val)"]
    Update --> KCache
    Update --> VCache
    Update --> CachePos
```

### Key Characteristics
- **Persistent=False:** Caches are registered as buffers but not saved in model checkpoints [torchtune/modules/kv_cache.py:33-41]().
- **Compile-Friendly:** Uses `cache_pos.add_(seq_len)` to track the current index without dynamic integer shapes, aiding `torch.compile` [torchtune/modules/kv_cache.py:114]().

**Sources:** [torchtune/modules/kv_cache.py:11-117]()

---

## Text Generation Utilities

Generation logic is decoupled from the model architecture but relies heavily on `TransformerDecoder` and `KVCache`.

| Function | Purpose |
|----------|---------|
| `generate_next_token` | Runs one forward pass and samples the next token [torchtune/generation/_generation.py:72-112](). |
| `sample` | Handles temperature and top-k sampling logic [torchtune/generation/_generation.py:19-69](). |
| `get_causal_mask_from_padding_mask` | Converts a 1D padding mask to a 2D causal mask for SDPA [torchtune/generation/_generation.py:127-183](). |

**Sources:** [torchtune/generation/_generation.py:1-200]()

---

## Design Patterns across Model Families

torchtune uses **Component Builders** to compose these blocks into specific architectures like Llama, Mistral, or Qwen.

### Mixture of Experts (MoE) Integration
In models like Llama4 (Scout/Maverick), the `mlp` in `TransformerSelfAttentionLayer` is replaced with an `MoE` module.
- **Router:** `TokenChoiceTopKRouter` selects experts for each token.
- **Experts:** `GroupedExperts` uses `torch._grouped_mm` for efficient multi-expert computation [torchtune/modules/moe/experts.py:18-122]().

### Normalization and Activation
- **RMSNorm:** Standard for most modern LLMs [torchtune/modules/rms_norm.py:16]().
- **SwiGLU:** Implemented via `FeedForward` with `gate_proj`, `up_proj`, and `down_proj` [torchtune/modules/feed_forward.py:13]().

**Sources:** [torchtune/modules/moe/experts.py:18-122](), [torchtune/modules/feed_forward.py:13-73]()

---

# Page: PEFT and LoRA

# PEFT and LoRA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama3_2_vision/11B_qlora.yaml](recipes/configs/llama3_2_vision/11B_qlora.yaml)
- [recipes/configs/llama3_2_vision/11B_qlora_single_device.yaml](recipes/configs/llama3_2_vision/11B_qlora_single_device.yaml)
- [recipes/configs/llama3_2_vision/90B_full.yaml](recipes/configs/llama3_2_vision/90B_full.yaml)
- [recipes/configs/llama3_2_vision/90B_lora.yaml](recipes/configs/llama3_2_vision/90B_lora.yaml)
- [recipes/configs/llama3_2_vision/90B_qlora.yaml](recipes/configs/llama3_2_vision/90B_qlora.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/modules/peft/test_dora.py](tests/torchtune/modules/peft/test_dora.py)
- [tests/torchtune/modules/peft/test_lora.py](tests/torchtune/modules/peft/test_lora.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/modules/peft/__init__.py](torchtune/modules/peft/__init__.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/modules/peft/dora.py](torchtune/modules/peft/dora.py)
- [torchtune/modules/peft/lora.py](torchtune/modules/peft/lora.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



## Purpose and Scope

This page documents torchtune's implementation of **Parameter-Efficient Fine-Tuning (PEFT)** techniques, with a focus on **LoRA (Low-Rank Adaptation)** and its variants. It covers the core PEFT modules, adapter management utilities, and integration with model architectures.

For information about how PEFT is used in training workflows, see [Training Recipes](#4). For details on the underlying model architecture that LoRA modifies, see [Model Architecture](#3.3).

---

## PEFT Overview

Parameter-Efficient Fine-Tuning (PEFT) refers to techniques that fine-tune only a small subset of model parameters while keeping the majority frozen. This drastically reduces:
- Number of trainable parameters (often <1% of total parameters)
- Memory footprint for gradients and optimizer states
- Storage requirements for fine-tuned checkpoints

torchtune implements PEFT through **adapter modules** - small trainable components inserted into frozen base models. The `AdapterModule` interface defines the contract for all PEFT implementations:

```python
# From torchtune/modules/peft/_utils.py
@runtime_checkable
class AdapterModule(Protocol):
    def adapter_params(self) -> list[str]:
        """Return names of adapter parameters."""
```

Sources: [torchtune/modules/peft/_utils.py:19-37]()

---

## LoRA Fundamentals

### Theory

LoRA approximates weight updates with low-rank decomposition. For a linear layer with weight matrix **W₀**, instead of updating all elements during fine-tuning, LoRA adds a trainable low-rank perturbation:

**h = W₀x + (α/r)BAx**

Where:
- **W₀**: Frozen pretrained weights [torchtune/modules/peft/lora.py:82-86]()
- **B** (out_dim × rank): Learned "up-projection" (`lora_b`) [torchtune/modules/peft/lora.py:99]()
- **A** (rank × in_dim): Learned "down-projection" (`lora_a`) [torchtune/modules/peft/lora.py:98]()
- **r**: Rank (typically 4-64, much smaller than dimensions) [torchtune/modules/peft/lora.py:40]()
- **α**: Scaling factor (`alpha`) [torchtune/modules/peft/lora.py:41]()

Sources: [torchtune/modules/peft/lora.py:27-50]()

---

## LoRALinear Implementation

### Class Structure

The `LoRALinear` class implements the standard LoRA layer, supporting optional bias and quantization of the base weights.

```mermaid
graph TB
    LoRALinear["LoRALinear<br/>(nn.Module + AdapterModule)"]
    
    LoRALinear --> weight["weight: nn.Parameter<br/>Frozen base weights<br/>(out_dim × in_dim)"]
    LoRALinear --> bias["bias: Optional[nn.Parameter]<br/>Optional bias term"]
    LoRALinear --> lora_a["lora_a: nn.Linear<br/>Down-projection<br/>(in_dim → rank)<br/>bias=False"]
    LoRALinear --> lora_b["lora_b: nn.Linear<br/>Up-projection<br/>(rank → out_dim)<br/>bias=False"]
    LoRALinear --> dropout["dropout: nn.Dropout<br/>Applied before lora_a"]
    LoRALinear --> disabled["disabled: bool<br/>Flag to turn off adapters"]
    
    style LoRALinear stroke-width:2px
```

Sources: [torchtune/modules/peft/lora.py:26-101]()

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `in_dim` | int | Input dimension |
| `out_dim` | int | Output dimension |
| `rank` | int | Rank of low-rank decomposition |
| `alpha` | float | Scaling factor for adapter output |
| `dropout` | float | Dropout probability (default: 0.0) |
| `use_bias` | bool | Include bias in base linear (default: False) |
| `quantize_base` | bool | Quantize base weight to NF4 (default: False) |
| `**quantization_kwargs` | dict | Arguments for `to_nf4` (e.g., `block_size`, `scaler_block_size`) |

Sources: [torchtune/modules/peft/lora.py:56-66]()

### Forward Pass

The forward computation calculates the frozen base output and adds the scaled low-rank adapter contribution.

```python
# From torchtune/modules/peft/lora.py:127-147
def forward(self, x: torch.Tensor) -> torch.Tensor:
    if self._quantize_base:
        out = linear_nf4(input=x, weight=self.weight)
        if self.use_bias:
            out = out + self.bias
    else:
        out = F.linear(x, self.weight, self.bias)
    if self.disabled:
        return out
    lora_out = self.lora_a(self.dropout(x))
    lora_out = (self.alpha / self.rank) * self.lora_b(lora_out)
    return out + lora_out
```

Sources: [torchtune/modules/peft/lora.py:127-147]()

---

## QLoRA: Quantized LoRA

`LoRALinear` supports **QLoRA** by quantizing the frozen base weights to 4-bit NF4 format using `torchao`. This allows fine-tuning large models on consumer hardware by significantly reducing the memory footprint of the base weights.

```python
# Example from tests/torchtune/modules/peft/test_lora.py:126-136
qlora_linear = LoRALinear(
    in_dim=in_dim,
    out_dim=out_dim,
    rank=RANK,
    alpha=ALPHA,
    use_bias=True,
    dtype=torch.bfloat16,
    block_size=8,
    scaler_block_size=4,
    quantize_base=True
)
# qlora_linear.weight is now an NF4Tensor
```

Sources: [torchtune/modules/peft/lora.py:64-86](), [tests/torchtune/modules/peft/test_lora.py:119-136]()

---

## QATLoRALinear: Quantization-Aware Training

`QATLoRALinear` extends `LoRALinear` to support **Quantization-Aware Training (QAT)**. It uses fake quantization to simulate quantization noise during training, improving the accuracy of the model when it is finally quantized for inference.

```mermaid
graph LR
    Input["Input Tensor x"]
    
    Input --> ActFQ["Activation<br/>Fake Quantizer"]
    Input --> LoraPath["LoRA Path<br/>dropout → lora_a → lora_b"]
    
    ActFQ --> WgtFQ["Weight<br/>Fake Quantizer"]
    
    subgraph "Fake Quantized Linear"
        WgtFQ --> Linear["F.linear(x_fq, w_fq)"]
    end
    
    Linear --> Add["Add"]
    LoraPath --> Scale["Scale by (alpha / rank)"]
    Scale --> Add
    
    Add --> Output["Output Tensor"]
```

Sources: [torchtune/modules/peft/lora.py:149-264]()

### Forward Pass with Fake Quantization

```python
# From torchtune/modules/peft/lora.py:248-264
def forward(self, x: torch.Tensor) -> torch.Tensor:
    x_fq = self.activation_fake_quantizer(x)
    weight_fq = self.weight_fake_quantizer(self.weight)
    out = F.linear(x_fq, weight_fq, self.bias)

    if self.disabled:
        return out

    lora_out = self.lora_a(self.dropout(x))
    lora_out = (self.alpha / self.rank) * self.lora_b(lora_out)

    return out + lora_out
```

Sources: [torchtune/modules/peft/lora.py:248-264]()

---

## DoRA: Weight-Decomposed LoRA

DoRA (Weight-Decomposed Low-Rank Adaptation) decomposes the pre-trained weights into **magnitude** and **direction**. The magnitude is a learnable scalar vector, while the direction is updated via LoRA.

```python
# From torchtune/modules/peft/dora.py:116-139
@torch.no_grad()
def initialize_dora_magnitude(self):
    """
    DoRA initializes the magnitude vector such that its outputs are initially
    identical to standard LoRA's outputs.
    """
    base_weight = self.weight.to(self.lora_a.weight.dtype)
    lora_weight = self.lora_b.weight @ self.lora_a.weight
    self.magnitude.copy_(self._get_weight_norm(base_weight, lora_weight))
```

Sources: [torchtune/modules/peft/dora.py:20-153]()

---

## Adapter Management Utilities

torchtune provides a suite of utilities to manage adapter parameters, toggle their state, and merge them back into the base model.

```mermaid
graph TB
    subgraph "torchtune/modules/peft/_utils.py"
        get_adapter["get_adapter_params(model)"]
        set_trainable["set_trainable_params(model, adapter_params)"]
        get_state["get_adapter_state_dict(state_dict)"]
        merge_lora["get_merged_lora_ckpt(state_dict, rank, alpha)"]
        disable["disable_adapter(model)"]
    end

    Recipe["Recipe (e.g. LoRAFinetuneRecipe)"] --> get_adapter
    Recipe --> set_trainable
    
    CheckpointClient["CheckpointClient"] --> get_state
    CheckpointClient --> merge_lora
```

Sources: [torchtune/modules/peft/_utils.py:1-210](), [torchtune/training/checkpointing/_checkpoint_client.py:160-182]()

### Key Functions

| Function | Purpose |
|----------|---------|
| `get_adapter_params` | Returns a dictionary of parameters that belong to adapters (e.g., `lora_a.weight`). [torchtune/modules/peft/_utils.py:39-65]() |
| `set_trainable_params` | Sets `requires_grad=True` for adapter parameters and `False` for all others. [torchtune/modules/peft/_utils.py:68-83]() |
| `get_adapter_state_dict` | Filters a full state dict to return only keys containing "lora" or "magnitude". [torchtune/modules/peft/_utils.py:115-133]() |
| `get_merged_lora_ckpt` | Merges LoRA weights into the base weight matrix: $W = W_0 + \frac{\alpha}{r}BA$. [torchtune/modules/peft/_utils.py:194-210]() |
| `disable_adapter` | Sets the `disabled` flag on all `AdapterModule` instances in a model. [torchtune/modules/peft/_utils.py:139-157]() |

Sources: [torchtune/modules/peft/_utils.py:39-210]()

---

## Checkpointing and PEFT

The `CheckpointClient` and `DistributedCheckpointer` handle saving adapter weights separately from the base model, which is critical for maintaining small checkpoint sizes.

- **Adapter-Only Saving**: When `adapter_only=True`, the checkpointer only saves the parameters returned by `get_adapter_state_dict`. [torchtune/training/checkpointing/_checkpoint_client.py:186-191]()
- **Merging**: Before saving a final "merged" checkpoint, `get_merged_lora_ckpt` is called to bake the adapter weights into the base model weights. [torchtune/training/checkpointing/_checkpoint_client.py:177-182]()
- **Async Checkpointing**: Distributed training can save checkpoints asynchronously to minimize training downtime. [torchtune/training/checkpointing/_checkpoint_client.py:130-154]()

Sources: [torchtune/training/checkpointing/_checkpoint_client.py:130-191](), [torchtune/training/checkpointing/_checkpointer.py:54-121]()

### TrainableParams Enum

The `TrainableParams` enum is used to specify the fine-tuning strategy in configurations.

```python
# From torchtune/modules/peft/lora.py:20-23
class TrainableParams(Enum):
    FULL = "full"
    LORA = "lora"
    FROZEN = "frozen"
```

Sources: [torchtune/modules/peft/lora.py:20-23]()

---

# Page: Multimodal Models

# Multimodal Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/basics/model_transforms.rst](docs/source/basics/model_transforms.rst)
- [docs/source/basics/multimodal_datasets.rst](docs/source/basics/multimodal_datasets.rst)
- [recipes/configs/llama4/scout_17B_16E_generation_distributed.yaml](recipes/configs/llama4/scout_17B_16E_generation_distributed.yaml)
- [tests/assets/rgb_pytorch.png](tests/assets/rgb_pytorch.png)
- [tests/assets/vqa_tiny.json](tests/assets/vqa_tiny.json)
- [tests/torchtune/data/test_collate.py](tests/torchtune/data/test_collate.py)
- [tests/torchtune/datasets/multimodal/test_llava_instruct_dataset.py](tests/torchtune/datasets/multimodal/test_llava_instruct_dataset.py)
- [tests/torchtune/datasets/multimodal/test_multimodal_chat_dataset.py](tests/torchtune/datasets/multimodal/test_multimodal_chat_dataset.py)
- [tests/torchtune/datasets/multimodal/test_the_cauldron_dataset.py](tests/torchtune/datasets/multimodal/test_the_cauldron_dataset.py)
- [tests/torchtune/datasets/multimodal/test_vqa_dataset.py](tests/torchtune/datasets/multimodal/test_vqa_dataset.py)
- [tests/torchtune/datasets/test_packed_dataset.py](tests/torchtune/datasets/test_packed_dataset.py)
- [tests/torchtune/models/clip/test_clip_image_transform.py](tests/torchtune/models/clip/test_clip_image_transform.py)
- [tests/torchtune/models/clip/test_pos_embedding_interpolation.py](tests/torchtune/models/clip/test_pos_embedding_interpolation.py)
- [tests/torchtune/models/flamingo/test_flamingo_decoder.py](tests/torchtune/models/flamingo/test_flamingo_decoder.py)
- [tests/torchtune/models/flamingo/test_flamingo_encoder.py](tests/torchtune/models/flamingo/test_flamingo_encoder.py)
- [tests/torchtune/models/llama3_2_vision/test_llama_vision_lora.py](tests/torchtune/models/llama3_2_vision/test_llama_vision_lora.py)
- [tests/torchtune/models/phi3/test_phi3_position_embeddings.py](tests/torchtune/models/phi3/test_phi3_position_embeddings.py)
- [tests/torchtune/modules/model_fusion/__init__.py](tests/torchtune/modules/model_fusion/__init__.py)
- [tests/torchtune/modules/model_fusion/test_deep_fusion.py](tests/torchtune/modules/model_fusion/test_deep_fusion.py)
- [tests/torchtune/modules/model_fusion/test_early_fusion.py](tests/torchtune/modules/model_fusion/test_early_fusion.py)
- [tests/torchtune/modules/model_fusion/test_fusion_layers.py](tests/torchtune/modules/model_fusion/test_fusion_layers.py)
- [tests/torchtune/modules/model_fusion/test_fusion_utils.py](tests/torchtune/modules/model_fusion/test_fusion_utils.py)
- [tests/torchtune/modules/test_feed_forward.py](tests/torchtune/modules/test_feed_forward.py)
- [tests/torchtune/modules/test_position_embeddings.py](tests/torchtune/modules/test_position_embeddings.py)
- [tests/torchtune/modules/test_rms_norm.py](tests/torchtune/modules/test_rms_norm.py)
- [tests/torchtune/modules/test_vision_transformer.py](tests/torchtune/modules/test_vision_transformer.py)
- [tests/torchtune/modules/transforms/test_transforms.py](tests/torchtune/modules/transforms/test_transforms.py)
- [torchtune/data/_collate.py](torchtune/data/_collate.py)
- [torchtune/datasets/_packed.py](torchtune/datasets/_packed.py)
- [torchtune/datasets/multimodal/__init__.py](torchtune/datasets/multimodal/__init__.py)
- [torchtune/datasets/multimodal/_llava_instruct.py](torchtune/datasets/multimodal/_llava_instruct.py)
- [torchtune/datasets/multimodal/_multimodal.py](torchtune/datasets/multimodal/_multimodal.py)
- [torchtune/datasets/multimodal/_the_cauldron.py](torchtune/datasets/multimodal/_the_cauldron.py)
- [torchtune/datasets/multimodal/_vqa.py](torchtune/datasets/multimodal/_vqa.py)
- [torchtune/models/clip/_component_builders.py](torchtune/models/clip/_component_builders.py)
- [torchtune/models/clip/_position_embeddings.py](torchtune/models/clip/_position_embeddings.py)
- [torchtune/models/clip/_transform.py](torchtune/models/clip/_transform.py)
- [torchtune/models/clip/inference/_transform.py](torchtune/models/clip/inference/_transform.py)
- [torchtune/models/llama3_2_vision/_component_builders.py](torchtune/models/llama3_2_vision/_component_builders.py)
- [torchtune/models/llama3_2_vision/_model_builders.py](torchtune/models/llama3_2_vision/_model_builders.py)
- [torchtune/models/llama3_2_vision/_transform.py](torchtune/models/llama3_2_vision/_transform.py)
- [torchtune/models/llama4/_convert_weights.py](torchtune/models/llama4/_convert_weights.py)
- [torchtune/models/llama4/_encoder.py](torchtune/models/llama4/_encoder.py)
- [torchtune/models/llama4/_model_builders.py](torchtune/models/llama4/_model_builders.py)
- [torchtune/models/phi3/_position_embeddings.py](torchtune/models/phi3/_position_embeddings.py)
- [torchtune/modules/feed_forward.py](torchtune/modules/feed_forward.py)
- [torchtune/modules/model_fusion/__init__.py](torchtune/modules/model_fusion/__init__.py)
- [torchtune/modules/model_fusion/_deep_fusion.py](torchtune/modules/model_fusion/_deep_fusion.py)
- [torchtune/modules/model_fusion/_early_fusion.py](torchtune/modules/model_fusion/_early_fusion.py)
- [torchtune/modules/model_fusion/_fusion_layers.py](torchtune/modules/model_fusion/_fusion_layers.py)
- [torchtune/modules/model_fusion/_fusion_utils.py](torchtune/modules/model_fusion/_fusion_utils.py)
- [torchtune/modules/position_embeddings.py](torchtune/modules/position_embeddings.py)
- [torchtune/modules/rms_norm.py](torchtune/modules/rms_norm.py)
- [torchtune/modules/tanh_gate.py](torchtune/modules/tanh_gate.py)
- [torchtune/modules/transforms/_transforms.py](torchtune/modules/transforms/_transforms.py)
- [torchtune/modules/transforms/vision_utils/pad_dim_to_size.py](torchtune/modules/transforms/vision_utils/pad_dim_to_size.py)
- [torchtune/modules/vision_transformer.py](torchtune/modules/vision_transformer.py)

</details>



Torchtune provides a modular framework for building and fine-tuning Vision-Language Models (VLMs). The architecture supports various fusion strategies, including early-fusion (input-level) and deep-fusion (layer-level cross-attention), alongside specialized vision encoders and data transformation pipelines for high-resolution tiled images.

## Architectural Patterns

Torchtune implements two primary abstractions for multimodal fusion: `EarlyFusionModel` and `DeepFusionModel`.

### Early Fusion
In early fusion, visual embeddings are interleaved with text embeddings at the model's input layer. The vision encoder's output is projected to the LLM's embedding dimension and substituted into the sequence where special image tokens are located [torchtune/modules/model_fusion/_early_fusion.py:18-32]().

### Deep Fusion
Deep fusion (e.g., Llama 3.2 Vision) maintains separate encoder and decoder stacks. The decoder incorporates visual information through cross-attention layers interleaved between standard self-attention layers [torchtune/modules/model_fusion/_deep_fusion.py:17-30]().

**Fusion Architecture Overview**
```mermaid
graph TD
    subgraph "DeepFusionModel [DeepFusionModel]"
        I["Image Input"] --> VE["Vision Encoder [VisionTransformer]"]
        T["Text Tokens"] --> TE["Text Embeddings [nn.Embedding]"]
        VE --> PROJ["Vision Projection"]
        PROJ --> CA["Cross-Attention Layers [TransformerCrossAttentionLayer]"]
        TE --> SA["Self-Attention Layers [TransformerSelfAttentionLayer]"]
        SA <--> CA
    end

    subgraph "EarlyFusionModel [EarlyFusionModel]"
        I2["Image Input"] --> VE2["Vision Encoder"]
        VE2 --> PROJ2["Vision Projection"]
        T2["Text Tokens"] --> TE2["Text Embeddings"]
        PROJ2 --> INTER["Interleave Tokens"]
        TE2 --> INTER
        INTER --> DEC["TransformerDecoder"]
    end
```
Sources: [torchtune/modules/model_fusion/_early_fusion.py:17-81](), [torchtune/modules/model_fusion/_deep_fusion.py:17-55]()

## Vision Components

### Vision Transformer (ViT)
The core vision component is the `VisionTransformer`, which processes images as a sequence of patches [torchtune/modules/vision_transformer.py:25-45](). It supports:
*   **Patching**: Dividing tiles into fixed-size patches [torchtune/models/clip/_component_builders.py:59-64]().
*   **CLS Token**: Optional inclusion of a global class token at the beginning or end of the sequence [torchtune/models/clip/_component_builders.py:108-110]().
*   **Rotary Positional Embeddings (RoPE)**: 2D axial RoPE for encoding spatial relationships between patches [torchtune/modules/position_embeddings.py:125-148]().

### Tiled Image Processing
To handle high-resolution images without losing detail, torchtune uses a tiling strategy. Images are resized and padded to fit a "best-fit" canvas of multiple tiles [torchtune/models/clip/_transform.py:28-50]().
*   **CLIPImageTransform**: Dynamically resizes images into a grid of tiles (e.g., 2x2, 1x4) based on `max_num_tiles` [torchtune/models/clip/_transform.py:94-115]().
*   **TiledTokenPositionalEmbedding**: Applies both local (per-tile) and global (across-tiles) positional embeddings [torchtune/models/clip/_position_embeddings.py:53-75]().

Sources: [torchtune/models/clip/_component_builders.py:31-47](), [torchtune/modules/position_embeddings.py:125-172](), [torchtune/models/clip/_transform.py:26-92]()

## Model Implementations

### Llama 3.2 Vision
Llama 3.2 Vision is a `DeepFusionModel`. It utilizes a CLIP-based `VisionTransformer` and a Llama 3 decoder with added cross-attention layers every $n$ layers (defined by `fusion_interval`) [torchtune/models/llama3_2_vision/_model_builders.py:67-116]().

### Llama4 Vision
Llama4 introduces specialized encoder architectures and MoE-based decoders. The architecture uses `Llama4VisionEncoder` which can be configured for different parameter scales (e.g., Scout and Maverick) [torchtune/models/llama4/_model_builders.py:25-45]().

### Flamingo
Flamingo uses a `GatedCrossAttention` mechanism to fuse vision into a frozen LLM. It employs a `PerceiverResampler` to convert a variable number of visual features into a fixed set of visual tokens [tests/torchtune/models/flamingo/test_flamingo_decoder.py:15-30]().

## Data Pipeline and Collation

Multimodal data requires complex collation to handle varying numbers of image tiles and sequence lengths.

### Multimodal Transforms
The `model_transform` (e.g., `Llama3VisionTransform`) coordinates both text tokenization and image transformations [torchtune/models/llama3_2_vision/_model_builders.py:24-64](). It returns a dictionary containing `tokens`, `encoder_input` (images and aspect ratios), and `encoder_mask`.

### Collation
`padded_collate_tiled_images_and_mask` is the specialized collator for tiled VLMs [torchtune/data/_collate.py:242-260]().
1.  **Text Padding**: Pads token sequences to the longest in the batch [torchtune/data/_collate.py:165-172]().
2.  **Image Stacking**: Flattens and stacks image tiles across the batch dimension [torchtune/data/_collate.py:151-155]().
3.  **Mask Padding**: Pads `encoder_mask` to ensure the decoder can attend to the correct number of visual tokens per sample [torchtune/data/_collate.py:242-255]().

**Multimodal Data Flow**
```mermaid
graph LR
    subgraph "Dataset [TheCauldronDataset]"
        Sample["Raw Sample (PIL + Text)"]
    end

    subgraph "Transform [Llama3VisionTransform]"
        Sample --> Tok["Tokenizer"]
        Sample --> ImgT["CLIPImageTransform"]
        Tok --> MT["Message Transform"]
        ImgT --> Tile["Tiling & Padding"]
    end

    subgraph "Collate [padded_collate_tiled_images_and_mask]"
        MT --> PadT["Pad Tokens"]
        Tile --> StackI["Stack Tiles"]
        StackI --> EM["Generate encoder_mask"]
    end

    PadT --> Model["DeepFusionModel"]
    StackI --> Model
    EM --> Model
```
Sources: [torchtune/data/_collate.py:151-172](), [torchtune/datasets/multimodal/_the_cauldron.py:124-150](), [torchtune/models/llama3_2_vision/_transform.py:28-60]()

## Training and PEFT

Torchtune supports fine-tuning multimodal models using LoRA or full parameter updates.

*   **Trainable Parameters**: `DeepFusionModel` allows granular control over which components are trainable: `encoder_trainable`, `decoder_trainable`, and `fusion_trainable` [torchtune/modules/model_fusion/_deep_fusion.py:40-50]().
*   **LoRA Application**: LoRA can be applied to the vision encoder, the language decoder, or the fusion (cross-attention) layers [torchtune/models/llama3_2_vision/_model_builders.py:119-164]().
*   **Loss Calculation**: Standard `CrossEntropyLoss` is used, but labels are masked (set to `CROSS_ENTROPY_IGNORE_IDX`) for all visual token positions to ensure the model only learns to predict text [torchtune/data/_common.py:11-12]().

Sources: [torchtune/modules/model_fusion/_deep_fusion.py:32-60](), [torchtune/models/llama3_2_vision/_model_builders.py:119-132](), [torchtune/data/_collate.py:11-12]()

---

# Page: Mixture of Experts (MoE)

# Mixture of Experts (MoE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama4/maverick_17B_128E_full.yaml](recipes/configs/llama4/maverick_17B_128E_full.yaml)
- [recipes/configs/llama4/scout_17B_16E_full.yaml](recipes/configs/llama4/scout_17B_16E_full.yaml)
- [torchtune/modules/attention_utils.py](torchtune/modules/attention_utils.py)
- [torchtune/modules/moe/experts.py](torchtune/modules/moe/experts.py)
- [torchtune/modules/moe/indices.py](torchtune/modules/moe/indices.py)
- [torchtune/modules/moe/moe.py](torchtune/modules/moe/moe.py)
- [torchtune/modules/moe/utils.py](torchtune/modules/moe/utils.py)
- [torchtune/training/_grad_scaler.py](torchtune/training/_grad_scaler.py)

</details>



The Mixture of Experts (MoE) architecture is a sparse model design that allows for scaling model capacity (total parameters) without a proportional increase in the computational cost per token. In `torchtune`, this architecture is primarily utilized in the Llama4 family, including models like Scout (17B x 16E) and Maverick (17B x 128E) [recipes/configs/llama4/scout_17B_16E_full.yaml:19](), [recipes/configs/llama4/maverick_17B_128E_full.yaml:18]().

## Architectural Overview

The MoE implementation in `torchtune` replaces standard Feed-Forward Networks (FFN) with an MoE layer. Each layer consists of a router and a set of experts.

### Key Components
- **`MoE`**: The top-level module that orchestrates routing, expert execution, and result aggregation [torchtune/modules/moe/moe.py:87-108]().
- **`TokenChoiceTopKRouter`**: Implements token-choice routing, where each token is assigned to the top-K experts based on learned scores [torchtune/modules/moe/moe.py:15-38]().
- **`GroupedExperts`**: A specialized module that manages multiple experts efficiently, often utilizing grouped matrix multiplication (grouped MM) for performance [torchtune/modules/moe/experts.py:18-44]().
- **Shared Experts**: An optional dense FFN that processes every token regardless of the router's decision, providing a stable base representation [torchtune/modules/moe/moe.py:103-108]().

### Data Flow in MoE Layer

The following diagram illustrates how a batch of tokens moves through the MoE module.

**MoE Logic and Code Entities**
```mermaid
graph TD
    Input["Input Tensor (bs, slen, dim)"] --> Router["TokenChoiceTopKRouter"]
    Router --> Scores["top_scores (bs*slen*K,)"]
    Router --> Indices["token_indices (bs*slen*K,)"]
    Router --> Counts["num_tokens_per_expert (num_experts,)"]
    
    Input --> Gather["torch.gather (routed_input)"]
    Indices --> Gather
    Gather --> Scale["Apply top_scores"]
    
    Scale --> Permute["generate_permute_indices (if grouped_mm)"]
    Permute --> Experts["GroupedExperts.forward"]
    Counts --> Experts
    
    Experts --> Scatter["out.scatter_add"]
    Indices --> Scatter
    
    Input --> Shared["shared_expert (Optional)"]
    Shared --> Scatter
    
    Scatter --> Output["Output Tensor (bs, slen, dim)"]
```
Sources: [torchtune/modules/moe/moe.py:111-186](), [torchtune/modules/moe/experts.py:81-122]()

---

## TokenChoiceTopKRouter

The router determines which experts should process which tokens. It uses a linear gate to produce scores for every expert per token.

1.  **Gating**: A linear layer maps the input dimension to the number of experts [torchtune/modules/moe/moe.py:56]().
2.  **Scoring**: Scores are processed via `torch.sigmoid` (often in `float32` for stability) [torchtune/modules/moe/moe.py:59]().
3.  **Selection**: `torch.topk` selects the best `experts_per_token` (K) for each token [torchtune/modules/moe/moe.py:62-64]().
4.  **Grouping**: Tokens are sorted and grouped by expert ID to facilitate efficient batch processing [torchtune/modules/moe/moe.py:69-84]().

Sources: [torchtune/modules/moe/moe.py:15-84]()

---

## GroupedExperts and Performance

To avoid the overhead of multiple small matrix multiplications (one per expert), `torchtune` implements `GroupedExperts`.

### Grouped Matrix Multiplication (Grouped MM)
If the hardware supports it (NVIDIA SM90/H100 or later), `torchtune` uses `torch._grouped_mm` [torchtune/modules/moe/utils.py:19-27](). This allows executing multiple expert kernels in a single operation.

- **Alignment**: Grouped MM requires shapes to be multiples of 16. The `generate_permute_indices` utility handles the necessary padding and indexing to satisfy these constraints without host-device synchronization [torchtune/modules/moe/moe.py:144-165](), [torchtune/modules/moe/indices.py:144-195]().
- **Fallback**: On older hardware, the module falls back to a loop-based implementation (`_forward_no_grouped_mm`) which splits the input tensor and processes each expert sequentially [torchtune/modules/moe/experts.py:53-76]().

### Expert Architecture
Each expert is a Gated Linear Unit (GLU) variant, consisting of:
- `gate_proj`: Project input to hidden dimension.
- `up_proj`: Parallel projection to hidden dimension.
- `down_proj`: Project back to input dimension.
- Activation: Typically `SiLU` [torchtune/modules/moe/experts.py:40-43]().

Sources: [torchtune/modules/moe/experts.py:18-122](), [torchtune/modules/moe/moe.py:139-165](), [torchtune/modules/moe/indices.py:144-195]()

---

## MoE Integration and Training

MoE layers are integrated into the `TransformerDecoder` by replacing standard `FeedForward` modules.

### Parameter Efficiency (LoRA)
`torchtune` supports LoRA for MoE via `LoRAGroupedExperts`. This class adds low-rank adapters (`lora_gate_a`, `lora_gate_b`, etc.) to every projection within the experts [torchtune/modules/moe/experts.py:125-172]().

### Chunked Attention and Flex Attention
MoE models often use large sequence lengths. `torchtune` provides utilities for packed sequences and block causal masks to optimize attention in these scenarios.
- **`packed_block_causal_mask`**: Generates masks for packed sequences, using `flex_attention` if supported to reduce memory overhead [torchtune/modules/attention_utils.py:133-182]().

### Configuration Example
MoE models are configured by specifying the MoE component in the model builder. For Llama4 Scout:
```yaml
model:
  _component_: torchtune.models.llama4.llama4_scout_17b_16e
```
[recipes/configs/llama4/scout_17B_16E_full.yaml:18-19]()

**MoE System Component Map**
```mermaid
classDiagram
    class MoE {
        +experts: GroupedExperts
        +router: TokenChoiceTopKRouter
        +shared_expert: FeedForward
        +forward(x)
    }
    class GroupedExperts {
        +gate_proj: Parameter
        +up_proj: Parameter
        +down_proj: Parameter
        +forward(x, num_tokens_per_expert)
    }
    class TokenChoiceTopKRouter {
        +gate: nn.Linear
        +forward(x)
    }
    class LoRAGroupedExperts {
        +lora_gate_a: Parameter
        +lora_gate_b: Parameter
    }

    MoE *-- GroupedExperts
    MoE *-- TokenChoiceTopKRouter
    GroupedExperts <|-- LoRAGroupedExperts
```
Sources: [torchtune/modules/moe/moe.py:87-108](), [torchtune/modules/moe/experts.py:18-44](), [torchtune/modules/moe/experts.py:125-172]()

---

# Page: Training Recipes

# Training Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)

</details>



## Purpose and Scope

Training recipes are the core orchestration layer in torchtune that coordinate all components required for fine-tuning LLMs. Each recipe implements a complete training workflow including model initialization, data loading, optimization, checkpointing, and logging. Recipes are designed to be self-contained, hackable Python scripts that can be easily modified or extended for custom training scenarios.

This document covers the design, implementation, and usage of training recipes. For detailed deep-dives into specific recipe categories, see the following child pages:
- [Full Fine-tuning](#4.1)
- [LoRA Fine-tuning](#4.2)
- [Preference Optimization](#4.3)
- [Advanced Training Techniques](#4.4)
- [Async GRPO and Experimental RL](#4.5)

**Sources:** [README.md:25-39](), [recipes/full_finetune_distributed.py:53-131]()

---

## Recipe Architecture

### FTRecipeInterface

All training recipes implement the `FTRecipeInterface` which defines the standard contract for recipe execution. This interface ensures consistency across all recipes and enables seamless integration with the CLI and configuration system.

| Method | Role | Implementation Example |
| :--- | :--- | :--- |
| `__init__(cfg)` | Parse config, set device/dtype, initialize state | [recipes/full_finetune_distributed.py:133-283]() |
| `setup(cfg)` | Load checkpoints, instantiate model/optimizer/dataloader | [recipes/full_finetune_distributed.py:325-501]() |
| `train()` | Execute training loop, gradient updates, logging | [recipes/full_finetune_distributed.py:503-605]() |
| `save_checkpoint()` | Handle state serialization during or after training | [recipes/full_finetune_distributed.py:607-615]() |

**Sources:** [recipes/full_finetune_distributed.py:53-133](), [recipes/lora_finetune_single_device.py:55-135]()

### Recipe Lifecycle and Code Entities

The following diagram bridges the high-level training stages to the specific code entities and methods that handle them within a recipe class.

**Recipe Execution Flow**
```mermaid
graph TD
    subgraph "Initialization Phase"
        INIT["__init__(cfg)"]
        DEV["utils.get_device()"]
        DT["training.get_dtype()"]
        INIT --> DEV
        INIT --> DT
    end
    
    subgraph "Setup Phase"
        SETUP["setup(cfg)"]
        LOAD["CheckpointClient.load_checkpoint()"]
        MOD["config.instantiate(cfg.model)"]
        OPT["config.instantiate(cfg.optimizer)"]
        DS["config.instantiate(cfg.dataset)"]
        SETUP --> LOAD
        SETUP --> MOD
        SETUP --> OPT
        SETUP --> DS
    end
    
    subgraph "Training Phase"
        TRAIN["train()"]
        LOOP["for batch in dataloader"]
        FWD["model.forward()"]
        BWD["loss.backward()"]
        STEP["optimizer.step()"]
        TRAIN --> LOOP
        LOOP --> FWD
        FWD --> BWD
        BWD --> STEP
    end

    subgraph "Checkpointing"
        SAVE["_save_checkpoint()"]
        CLIENT["CheckpointClient.save_checkpoint()"]
        SAVE --> CLIENT
    end

    STEP -.-> SAVE
```

**Sources:** [recipes/full_finetune_distributed.py:133-615](), [recipes/lora_finetune_single_device.py:137-410]()

---

## Recipe Categories

### Supervised Fine-Tuning (SFT)

Supervised fine-tuning recipes train models on instruction-following or task-specific datasets using next-token prediction loss. torchtune provides both single-device and distributed implementations.

*   **Full Fine-tuning**: Updates all model parameters. Supported by `FullFinetuneRecipeSingleDevice` and `FullFinetuneRecipeDistributed`. These recipes support features like `OptimizerInBackward` to save memory and FSDP for scaling. For details, see [Full Fine-tuning](#4.1).
*   **LoRA Fine-tuning**: Updates only low-rank adapter weights. Supported by `LoRAFinetuneRecipeSingleDevice` and `LoRAFinetuneRecipeDistributed`. Includes support for QLoRA and DoRA. For details, see [LoRA Fine-tuning](#4.2).

**Sources:** [recipes/full_finetune_single_device.py:39-122](), [recipes/full_finetune_distributed.py:53-131](), [recipes/lora_finetune_single_device.py:55-135]()

### Preference Optimization

Preference optimization recipes align models with human preferences using paired (chosen/rejected) data.

*   **DPO (Direct Preference Optimization)**: Optimizes the policy directly against a reference model. Supported via `LoRADPORecipeDistributed` and `LoRADPORecipeSingleDevice`.
*   **PPO (Proximal Policy Optimization)**: An online RL method involving a policy model, value model, and reward model. Supported via `PPOFullFinetuneRecipeSingleDevice`.
*   **GRPO (Group Relative Policy Optimization)**: Samples groups of responses to compute relative rewards.

For details, see [Preference Optimization](#4.3).

**Sources:** [recipes/lora_dpo_distributed.py:45-128](), [recipes/lora_dpo_single_device.py:41-83](), [recipes/ppo_full_finetune_single_device.py:37-56]()

### Advanced Training Techniques

torchtune includes specialized recipes for production and experimental workflows:

*   **Quantization-Aware Training (QAT)**: Simulates quantization during training using `QATRecipeDistributed` and `QATLoRAFinetuneRecipeDistributed`.
*   **Knowledge Distillation (KD)**: Transfers knowledge from a teacher to a student model using `KDRecipeSingleDevice` and `KDRecipeDistributed`.
*   **Early Exit**: Adds intermediate classifiers to layers for faster inference, implemented in `dev/early_exit_finetune_distributed.py`.

For details, see [Advanced Training Techniques](#4.4).

**Sources:** [recipes/qat_distributed.py:48-135](), [recipes/knowledge_distillation_single_device.py:40-105](), [recipes/dev/early_exit_finetune_distributed.py:1-20]()

### Reinforcement Learning and Async GRPO

Experimental recipes for high-throughput RL training, utilizing asynchronous generation and training workers.

*   **Async GRPO**: Uses Ray and vLLM to overlap model generation with gradient updates.
*   **Sync GRPO**: Standard synchronous implementation for multi-GPU setups.

For details, see [Async GRPO and Experimental RL](#4.5).

**Sources:** [torchtune/_recipe_registry.py:24-43](), [README.md:61-73]()

---

## Recipe Registry and CLI Integration

Recipes are registered in `torchtune/_recipe_registry.py` and invoked via the `tune run` command. The registry maps recipe names to their script locations and provides a list of valid configurations.

**Recipe Discovery to Code Mapping**
```mermaid
graph LR
    subgraph "CLI Command"
        CMD["tune run lora_finetune_distributed --config llama3/8B_lora"]
    end

    subgraph "Registry (torchtune/_recipe_registry.py)"
        REG["_ALL_RECIPES"]
        REC_OBJ["Recipe(name='lora_finetune_distributed', ... )"]
        REG --> REC_OBJ
    end

    subgraph "Script Execution"
        SCRIPT["recipes/lora_finetune_distributed.py"]
        CLASS["LoRAFinetuneRecipeDistributed"]
        SCRIPT --> CLASS
    end

    CMD --> REG
    REC_OBJ --> SCRIPT
```

**Sources:** [torchtune/_recipe_registry.py:1-180](), [README.md:48-83]()

### Common Recipe Configuration Parameters

| Parameter | Purpose | Source |
| :--- | :--- | :--- |
| `gradient_accumulation_steps` | Simulate larger batch sizes by accumulating gradients. | [recipes/full_finetune_distributed.py:91-97]() |
| `enable_activation_checkpointing` | Reduce memory by recomputing activations in backward pass. | [recipes/full_finetune_distributed.py:65-71]() |
| `enable_activation_offloading` | Offload activations to CPU to prevent OOMs. | [recipes/full_finetune_distributed.py:72-83]() |
| `optimizer_in_bwd` | Fuse optimizer step into backward pass (Single Device). | [recipes/full_finetune_single_device.py:82-87]() |
| `resume_from_checkpoint` | Resume training from a saved state. | [recipes/full_finetune_distributed.py:107-111]() |

**Sources:** [recipes/full_finetune_distributed.py:53-131](), [recipes/full_finetune_single_device.py:39-122]()

---

# Page: Full Fine-tuning

# Full Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/dev/8B_full_experimental.yaml](recipes/configs/dev/8B_full_experimental.yaml)
- [recipes/configs/llama2/13B_qlora_single_device.yaml](recipes/configs/llama2/13B_qlora_single_device.yaml)
- [recipes/configs/llama2/70B_lora.yaml](recipes/configs/llama2/70B_lora.yaml)
- [recipes/configs/llama2/70B_qlora.yaml](recipes/configs/llama2/70B_qlora.yaml)
- [recipes/configs/llama2/7B_qat_full.yaml](recipes/configs/llama2/7B_qat_full.yaml)
- [recipes/configs/llama2/7B_qlora.yaml](recipes/configs/llama2/7B_qlora.yaml)
- [recipes/configs/llama3/70B_full.yaml](recipes/configs/llama3/70B_full.yaml)
- [recipes/configs/llama3/70B_lora.yaml](recipes/configs/llama3/70B_lora.yaml)
- [recipes/configs/llama3/8B_full.yaml](recipes/configs/llama3/8B_full.yaml)
- [recipes/configs/llama3/8B_full_single_device.yaml](recipes/configs/llama3/8B_full_single_device.yaml)
- [recipes/configs/llama3/8B_lora.yaml](recipes/configs/llama3/8B_lora.yaml)
- [recipes/configs/llama3/8B_lora_single_device.yaml](recipes/configs/llama3/8B_lora_single_device.yaml)
- [recipes/configs/llama3/8B_qat_full.yaml](recipes/configs/llama3/8B_qat_full.yaml)
- [recipes/configs/llama3/8B_qlora_single_device.yaml](recipes/configs/llama3/8B_qlora_single_device.yaml)
- [recipes/configs/llama3_1/405B_qlora.yaml](recipes/configs/llama3_1/405B_qlora.yaml)
- [recipes/configs/llama3_1/70B_full.yaml](recipes/configs/llama3_1/70B_full.yaml)
- [recipes/configs/llama3_1/70B_lora.yaml](recipes/configs/llama3_1/70B_lora.yaml)
- [recipes/configs/llama3_1/8B_full.yaml](recipes/configs/llama3_1/8B_full.yaml)
- [recipes/configs/llama3_1/8B_full_single_device.yaml](recipes/configs/llama3_1/8B_full_single_device.yaml)
- [recipes/configs/llama3_3/70B_full.yaml](recipes/configs/llama3_3/70B_full.yaml)
- [recipes/configs/llama3_3/70B_lora.yaml](recipes/configs/llama3_3/70B_lora.yaml)
- [recipes/configs/llama3_3/70B_qlora.yaml](recipes/configs/llama3_3/70B_qlora.yaml)
- [recipes/configs/qwen2_5/14B_lora_single_device.yaml](recipes/configs/qwen2_5/14B_lora_single_device.yaml)
- [recipes/configs/qwen2_5/32B_lora.yaml](recipes/configs/qwen2_5/32B_lora.yaml)
- [recipes/configs/qwen2_5/72B_lora.yaml](recipes/configs/qwen2_5/72B_lora.yaml)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)

</details>



This page documents the full fine-tuning recipes in torchtune, which train all parameters of a language model. For parameter-efficient alternatives that train only a small subset of parameters, see [LoRA Fine-tuning](4.2).

## Overview

Full fine-tuning updates all model parameters during training, as opposed to parameter-efficient methods like LoRA which only train adapter weights. torchtune provides two primary full fine-tuning recipes:

- **FullFinetuneRecipeDistributed**: For distributed training across multiple GPUs (1 to 8 GPUs on a single node) using FSDP.
- **FullFinetuneRecipeSingleDevice**: Optimized for single GPU training, supporting features like Optimizer-in-Backward and 8-bit optimizers.

Both recipes share a common structure and support similar memory optimization techniques, but the distributed variant adds multi-GPU parallelism capabilities.

Sources: [recipes/full_finetune_distributed.py:53-131](), [recipes/full_finetune_single_device.py:39-122]()

---

## Recipe Variants

### FullFinetuneRecipeDistributed

The `FullFinetuneRecipeDistributed` class provides distributed training capabilities using PyTorch's FSDP (Fully Sharded Data Parallel) APIs. This recipe is designed for training on 1-8 GPUs on a single node.

**Key capabilities:**
- **FSDP Sharding**: Supports `FULL_SHARD` (default) and `SHARD_GRAD_OP` strategies.
- **CPU Offload**: Offloading of parameters, gradients, and optimizer states via `fsdp_cpu_offload`.
- **Parallelism**: Support for Tensor Parallelism (TP), Context Parallelism (CP), and 2D parallelism.
- **Activation Management**: Selective activation checkpointing and offloading to CPU.

**When to use:**
- Training models that do not fit on a single GPU (e.g., Llama3-70B).
- Scaling training across multiple GPUs to reduce wall-clock time.
- Utilizing advanced parallelism strategies like TP for very large models.

Sources: [recipes/full_finetune_distributed.py:53-131](), [recipes/full_finetune_distributed.py:629-720]()

### FullFinetuneRecipeSingleDevice

The `FullFinetuneRecipeSingleDevice` class is optimized for single GPU training with a simpler setup compared to the distributed variant.

**Key capabilities:**
- **Optimizer in Backward**: Fuses the optimizer step into the backward pass to reduce memory footprint.
- **Lower Precision Optimizers**: Support for `bitsandbytes` 8-bit AdamW and Paged AdamW.
- **Memory Efficiency**: Activation checkpointing and offloading are supported to fit larger batches.

**When to use:**
- Model and batch size fit on a single GPU (e.g., Llama3-8B on an A100/H100).
- Using quantized optimizers to save memory.
- Simplified debugging without distributed overhead.

Sources: [recipes/full_finetune_single_device.py:39-122](), [recipes/full_finetune_single_device.py:270-280]()

---

## Recipe Architecture

Both full fine-tuning recipes implement the `FTRecipeInterface`, which defines a standard lifecycle for training recipes.

### Logic Flow and Code Entities

```mermaid
graph TB
    subgraph "Recipe Interface [torchtune/recipe_interfaces.py]"
        Interface["FTRecipeInterface<br/>setup(), train()"]
    end
    
    subgraph "Recipe Implementations"
        DistRecipe["FullFinetuneRecipeDistributed<br/>[recipes/full_finetune_distributed.py:53]"]
        SingleRecipe["FullFinetuneRecipeSingleDevice<br/>[recipes/full_finetune_single_device.py:39]"]
    end
    
    subgraph "Setup Phase"
        LoadCkpt["CheckpointClient.load_base_checkpoint()<br/>[torchtune/training/checkpointing/_checkpoint_client.py]"]
        SetupModel["_setup_model()<br/>Initialize on meta device<br/>Apply FSDP/TP/AC"]
        SetupOptim["_setup_optimizer()<br/>Instantiate Optimizer<br/>[torch.optim]"]
        SetupData["_setup_data()<br/>StatefulDataLoader<br/>[torchdata.stateful_dataloader]"]
    end
    
    subgraph "Training Loop"
        Forward["Model Forward<br/>[torchtune/modules/transformer.py]"]
        Backward["loss.backward()"]
        GradAccum{"gradient_accumulation_steps > 1?"}
        OptimStep["optimizer.step()<br/>lr_scheduler.step()"]
    end
    
    Interface -.-> DistRecipe
    Interface -.-> SingleRecipe
    
    DistRecipe --> LoadCkpt
    SingleRecipe --> LoadCkpt
    
    LoadCkpt --> SetupModel
    SetupModel --> SetupOptim
    SetupOptim --> SetupData
    
    SetupData --> Forward
    Forward --> Backward
    Backward --> GradAccum
    GradAccum -->|No| OptimStep
    GradAccum -->|Yes| Forward
```

**Recipe Lifecycle:**

1. **Initialization** (`__init__`): Parse configuration, set up device, and initialize the `CheckpointClient`.
2. **Setup** (`setup`): Load checkpoints, initialize the model (often on meta device), setup the optimizer, and prepare the `StatefulDataLoader`.
3. **Training** (`train`): Execute the training loop, managing gradient accumulation and periodic checkpointing.

Sources: [recipes/full_finetune_distributed.py:133-282](), [recipes/full_finetune_single_device.py:124-200](), [recipes/full_finetune_distributed.py:325-501]()

---

## Memory Optimization Techniques

Full fine-tuning is memory-intensive. torchtune provides several techniques to manage this:

### Activation Checkpointing and Offloading

Activation checkpointing recomputes activations during the backward pass. Activation offloading moves them to CPU memory.

- **Selective Checkpointing**: Applied via `apply_selective_activation_checkpointing` to specific layers.
- **Offloading**: Enabled via `enable_activation_offloading`. Must be used with checkpointing.

Sources: [recipes/full_finetune_distributed.py:39](), [recipes/full_finetune_distributed.py:72-82](), [recipes/full_finetune_single_device.py:68-78]()

### Optimizer in Backward

Fusing the optimizer step into the backward pass allows gradients to be freed immediately after they are used to update parameters, significantly reducing peak memory.

- **Constraint**: Cannot be used with gradient accumulation (`gradient_accumulation_steps > 1`).
- **Implementation**: Uses `OptimizerInBackward` wrapper.

Sources: [recipes/full_finetune_single_device.py:27](), [recipes/full_finetune_single_device.py:82-86](), [recipes/full_finetune_single_device.py:118]()

### Gradient Accumulation

Simulates larger batch sizes by accumulating gradients over multiple steps.
- **Total Batch Size** = `batch_size` * `num_gpus` * `gradient_accumulation_steps`.

Sources: [recipes/full_finetune_distributed.py:91-97](), [recipes/full_finetune_single_device.py:71-76]()

---

## Distributed Training Features

The `FullFinetuneRecipeDistributed` recipe utilizes PyTorch FSDP and advanced parallelism strategies.

### Parallelism Strategy Mapping

```mermaid
graph LR
    subgraph "Distributed Setup [recipes/full_finetune_distributed.py]"
        PD["ParallelDims<br/>[torchtune/utils/_distributed.py]"]
        DM["DeviceMesh<br/>[torch.distributed.device_mesh]"]
        
        subgraph "Parallelism Modes"
            FSDP["FSDP (Data Parallel)<br/>shard_model()"]
            TP["Tensor Parallel<br/>parallelize_module()"]
            CP["Context Parallel<br/>get_context_parallel_manager()"]
        end
    end
    
    PD --> DM
    DM --> FSDP
    DM --> TP
    DM --> CP
```

- **FSDP**: Shards model parameters, gradients, and optimizer states across the `data_parallel_shard_mesh`.
- **Tensor Parallelism (TP)**: Splits layers (like Attention and MLP) across the `tensor_parallel_mesh`. Requires a `tensor_parallel_plan`.
- **Context Parallelism (CP)**: Shards the sequence dimension for long-context training.

Sources: [recipes/full_finetune_distributed.py:59-62](), [recipes/full_finetune_distributed.py:629-651](), [recipes/full_finetune_distributed.py:715-720]()

---

## Configuration Examples

### Llama 3.1 8B Full Fine-tuning (Single Device)
Config: `recipes/configs/llama3_1/8B_full_single_device.yaml`

```yaml
model:
  _component_: torchtune.models.llama3_1.llama3_1_8b
tokenizer:
  _component_: torchtune.models.llama3_1.llama3_1_tokenizer
optimizer:
  _component_: torch.optim.AdamW
  lr: 2e-5
batch_size: 2
gradient_accumulation_steps: 8
enable_activation_checkpointing: True
```

### Llama 3.3 70B Full Fine-tuning (Distributed)
Config: `recipes/configs/llama3_3/70B_full.yaml`

```yaml
model:
  _component_: torchtune.models.llama3_3.llama3_3_70b
checkpointer:
  _component_: torchtune.training.FullModelHFCheckpointer
fsdp_cpu_offload: True
enable_activation_checkpointing: True
```

Sources: [recipes/configs/llama3_1/8B_full_single_device.yaml](), [recipes/configs/llama3_3/70B_full.yaml]()

---

## Summary of Key Classes

| Class | File Path | Role |
| :--- | :--- | :--- |
| `FullFinetuneRecipeDistributed` | [recipes/full_finetune_distributed.py:53]() | Orchestrates multi-GPU full fine-tuning using FSDP. |
| `FullFinetuneRecipeSingleDevice` | [recipes/full_finetune_single_device.py:39]() | Orchestrates single-GPU full fine-tuning with memory optimizations. |
| `CheckpointClient` | [torchtune/training/checkpointing/_checkpoint_client.py:40]() | Manages loading and saving of model and recipe state. |
| `OptimizerInBackward` | [torchtune/modules/optim.py:27]() | Wrapper for executing optimizer steps during the backward pass. |

Sources: [recipes/full_finetune_distributed.py:53](), [recipes/full_finetune_single_device.py:39](), [torchtune/training/checkpointing/_checkpoint_client.py:40](), [torchtune/modules/optim.py:27]()

---

# Page: LoRA Fine-tuning

# LoRA Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama2/13B_full.yaml](recipes/configs/llama2/13B_full.yaml)
- [recipes/configs/llama2/13B_lora.yaml](recipes/configs/llama2/13B_lora.yaml)
- [recipes/configs/llama2/7B_full.yaml](recipes/configs/llama2/7B_full.yaml)
- [recipes/configs/llama2/7B_full_low_memory.yaml](recipes/configs/llama2/7B_full_low_memory.yaml)
- [recipes/configs/llama2/7B_lora.yaml](recipes/configs/llama2/7B_lora.yaml)
- [recipes/configs/llama2/7B_lora_single_device.yaml](recipes/configs/llama2/7B_lora_single_device.yaml)
- [recipes/configs/llama2/7B_qlora_single_device.yaml](recipes/configs/llama2/7B_qlora_single_device.yaml)
- [recipes/configs/llama3/8B_dora.yaml](recipes/configs/llama3/8B_dora.yaml)
- [recipes/configs/llama3/8B_dora_single_device.yaml](recipes/configs/llama3/8B_dora_single_device.yaml)
- [recipes/configs/llama3/8B_qat_lora.yaml](recipes/configs/llama3/8B_qat_lora.yaml)
- [recipes/configs/llama3/8B_qdora_single_device.yaml](recipes/configs/llama3/8B_qdora_single_device.yaml)
- [recipes/configs/mistral/7B_full.yaml](recipes/configs/mistral/7B_full.yaml)
- [recipes/configs/mistral/7B_full_low_memory.yaml](recipes/configs/mistral/7B_full_low_memory.yaml)
- [recipes/configs/mistral/7B_lora.yaml](recipes/configs/mistral/7B_lora.yaml)
- [recipes/configs/mistral/7B_lora_single_device.yaml](recipes/configs/mistral/7B_lora_single_device.yaml)
- [recipes/configs/mistral/7B_qlora_single_device.yaml](recipes/configs/mistral/7B_qlora_single_device.yaml)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [tests/torchtune/modules/peft/test_lora.py](tests/torchtune/modules/peft/test_lora.py)
- [torchtune/modules/peft/__init__.py](torchtune/modules/peft/__init__.py)
- [torchtune/modules/peft/lora.py](torchtune/modules/peft/lora.py)

</details>



## Purpose and Scope

This document covers LoRA (Low-Rank Adaptation) fine-tuning recipes and components in torchtune. LoRA is a parameter-efficient fine-tuning (PEFT) technique that trains only a small set of adapter parameters while keeping the base model frozen, dramatically reducing memory requirements and enabling fine-tuning on consumer hardware.

**Scope:**
- LoRA recipe implementations (single-device and distributed) [recipes/lora_finetune_single_device.py:55-135](), [recipes/lora_finetune_distributed.py:49-132]()
- QLoRA (quantized base weights with LoRA adapters) [torchtune/modules/peft/lora.py:136-141]()
- DoRA (Weight-Decomposed Low-Rank Adaptation) [torchtune/modules/peft/lora.py:31-33]()
- Memory efficiency characteristics and configuration strategies [recipes/lora_finetune_single_device.py:60-121]()

For the underlying PEFT architecture and adapter modules, see [PEFT and LoRA](#3.4). For full fine-tuning without adapters, see [Full Fine-tuning](#4.1).

Sources: [recipes/lora_finetune_distributed.py:1-50](), [recipes/lora_finetune_single_device.py:1-56](), [torchtune/modules/peft/lora.py:26-54]()

## LoRA Recipe Variants

torchtune provides two primary LoRA fine-tuning recipes, optimized for different hardware configurations.

### Recipe Comparison

| Feature | Single Device | Distributed |
|---------|--------------|-------------|
| **Class** | `LoRAFinetuneRecipeSingleDevice` | `LoRAFinetuneRecipeDistributed` |
| **File** | [recipes/lora_finetune_single_device.py:55]() | [recipes/lora_finetune_distributed.py:49]() |
| **Hardware** | 1 GPU | 1-8 GPUs (single node) |
| **Parallelism** | None | FSDP, optional Context Parallel |
| **CPU Offload** | Not supported | FSDP CPU offload supported |
| **Typical Use Case** | 7B models on 24GB GPU | 7B-70B models on multiple GPUs |

Sources: [recipes/lora_finetune_single_device.py:57-135](), [recipes/lora_finetune_distributed.py:51-132]()

### Recipe Architecture

The following diagram maps the high-level recipe flow to the specific code entities used in torchtune's LoRA implementation.

```mermaid
graph TB
    subgraph "torchtune LoRA Pipeline"
        CFG["Config (YAML)"]
        RECIPE["LoRAFinetuneRecipeDistributed<br/>(recipes/lora_finetune_distributed.py)"]
        
        subgraph "Model Setup"
            INST["config.instantiate(model)"]
            PEFT_UTILS["torchtune.modules.peft.utils"]
            GET_ADAPT["get_adapter_params()"]
            SET_TRAIN["set_trainable_params()"]
        end

        subgraph "Training Components"
            LORA_MOD["LoRALinear<br/>(torchtune/modules/peft/lora.py)"]
            FSDP["FSDP Wrapper<br/>(torch.distributed.fsdp)"]
            OPT["Optimizer<br/>(torch.optim)"]
        end

        CFG --> RECIPE
        RECIPE --> INST
        INST --> LORA_MOD
        RECIPE --> PEFT_UTILS
        PEFT_UTILS --> GET_ADAPT
        PEFT_UTILS --> SET_TRAIN
        LORA_MOD --> FSDP
        RECIPE --> OPT
    end
```

**Diagram: Recipe to Code Entity Mapping**

Sources: [recipes/lora_finetune_distributed.py:300-450](), [torchtune/modules/peft/lora.py:26-54]()

## Core LoRA Components

### LoRALinear Module

The `LoRALinear` class is the fundamental building block for LoRA fine-tuning, implementing low-rank adapter matrices alongside frozen base weights [torchtune/modules/peft/lora.py:26-54]().

**Mathematical Formulation:**
For input $x$, the `LoRALinear` layer computes:
$out = W_{base}x + \frac{\alpha}{r}BAx$ [torchtune/modules/peft/lora.py:31-33]()

Where:
- $W_{base}$: Frozen base weight matrix (NF4 or bf16) [torchtune/modules/peft/lora.py:82-87]()
- $A$: `lora_a` (in_dim $\to$ rank) [torchtune/modules/peft/lora.py:98]()
- $B$: `lora_b` (rank $\to$ out_dim) [torchtune/modules/peft/lora.py:99]()
- $r$: `rank` [torchtune/modules/peft/lora.py:40]()
- $\alpha$: `alpha` scaling factor [torchtune/modules/peft/lora.py:41]()

```mermaid
graph LR
    subgraph "LoRALinear.forward (torchtune/modules/peft/lora.py)"
        X["Input x"]
        BASE["Base Weight W<br/>(Frozen)"]
        DROP["Dropout"]
        LA["lora_a<br/>(Trainable)"]
        LB["lora_b<br/>(Trainable)"]
        SCALE["Scale (alpha/r)"]
        ADD["+"]
        OUT["Output"]

        X --> BASE
        X --> DROP
        DROP --> LA
        LA --> LB
        LB --> SCALE
        BASE --> ADD
        SCALE --> ADD
        ADD --> OUT
    end
```

**Diagram: LoRALinear Forward Pass Data Flow**

Sources: [torchtune/modules/peft/lora.py:127-147]()

### Adapter Configuration

LoRA hyperparameters are configured via the model builder in the YAML config. Key parameters include:
- `lora_attn_modules`: List of attention modules to apply LoRA (e.g., `q_proj`, `v_proj`) [recipes/lora_finetune_distributed.py:32]().
- `apply_lora_to_mlp`: Boolean to toggle adapters on the FeedForward network [recipes/lora_finetune_distributed.py:33]().
- `lora_rank`: The rank $r$ of the decomposition [torchtune/modules/peft/lora.py:40]().
- `lora_alpha`: The scaling factor $\alpha$ [torchtune/modules/peft/lora.py:41]().

Sources: [recipes/lora_finetune_distributed.py:24-35](), [torchtune/modules/peft/lora.py:56-72]()

## QLoRA and DoRA

### QLoRA: 4-bit Quantization
QLoRA uses `NF4Tensor` to store base weights in 4-bit precision while keeping adapters in high precision (bf16/fp32). This is enabled by setting `quantize_base=True` [torchtune/modules/peft/lora.py:45]().

- **Base Weight:** Converted to NF4 using `to_nf4` [torchtune/modules/peft/lora.py:85]().
- **Computation:** Uses `linear_nf4` for efficient 4-bit matrix multiplication [torchtune/modules/peft/lora.py:137]().

### DoRA: Weight-Decomposed LoRA
DoRA decomposes the weight update into magnitude and direction. It is implemented in `DoRALinear` (inherited from `LoRALinear`) [recipes/qat_lora_finetune_distributed.py:31](). DoRA requires an additional initialization step `initialize_dora_magnitude` to set the initial magnitude vector from the base weights [recipes/lora_finetune_single_device.py:446-449]().

Sources: [torchtune/modules/peft/lora.py:136-141](), [recipes/lora_finetune_single_device.py:446-449](), [recipes/qat_lora_finetune_distributed.py:31]()

## Memory Efficiency Benefits

LoRA recipes significantly reduce the VRAM footprint compared to full fine-tuning by:
1. **Freezing Base Weights:** Only adapter parameters require gradients and optimizer states [recipes/lora_finetune_single_device.py:100-103]().
2. **Optimizer State Reduction:** For an 8B model, full fine-tuning optimizer states (AdamW) take ~32GB, while LoRA (rank 8) takes <100MB [recipes/lora_finetune_single_device.py:98-101]().
3. **Activation Checkpointing:** Recomputes activations during backward pass to save memory at the cost of compute [recipes/lora_finetune_distributed.py:61-70]().
4. **Activation Offloading:** Moves activations to CPU memory during the forward pass [recipes/lora_finetune_distributed.py:68-79]().

| Optimization | Benefit | Recipe Support |
|--------------|---------|----------------|
| **QLoRA (NF4)** | ~4x reduction in weight memory | Single & Distributed |
| **FSDP Sharding** | Shards parameters across GPUs | Distributed Only |
| **Optimizer in Bwd** | Fuses step into backward pass | Single Device |
| **8-bit Optimizers** | Uses bitsandbytes for 75% state reduction | Single Device |

Sources: [recipes/lora_finetune_distributed.py:55-118](), [recipes/lora_finetune_single_device.py:61-121]()

## Example Configurations

### Llama 3.1 8B LoRA (Distributed)
```yaml
model:
  _component_: torchtune.models.llama3_1.lora_llama3_1_8b
  lora_attn_modules: ['q_proj', 'v_proj']
  apply_lora_to_mlp: True
  lora_rank: 16
  lora_alpha: 32

tokenizer:
  _component_: torchtune.models.llama3.llama3_tokenizer
  path: /path/to/tokenizer.model

optimizer:
  _component_: torch.optim.AdamW
  lr: 2e-4

batch_size: 2
epochs: 1
dtype: bf16
device: cuda
```

### Llama 2 7B QLoRA (Single Device)
```yaml
model:
  _component_: torchtune.models.llama2.lora_llama2_7b
  lora_attn_modules: ['q_proj', 'k_proj', 'v_proj', 'output_proj']
  apply_lora_to_mlp: True
  lora_rank: 8
  lora_alpha: 16
  quantize_base: True  # Enables QLoRA

optimizer:
  _component_: bitsandbytes.optim.PagedAdamW8bit
  lr: 2e-4
```

Sources: [recipes/configs/llama2/7B_qlora_single_device.yaml](), [recipes/configs/llama3/8B_lora_single_device.yaml]()

---

# Page: Preference Optimization

# Preference Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_rlhf.rst](docs/source/api_ref_rlhf.rst)
- [docs/source/recipes/dpo.rst](docs/source/recipes/dpo.rst)
- [recipes/configs/dev/3B_full_grpo.yaml](recipes/configs/dev/3B_full_grpo.yaml)
- [recipes/configs/llama2/7B_lora_dpo.yaml](recipes/configs/llama2/7B_lora_dpo.yaml)
- [recipes/configs/llama2/7B_lora_dpo_single_device.yaml](recipes/configs/llama2/7B_lora_dpo_single_device.yaml)
- [recipes/configs/llama3_1/8B_lora_dpo.yaml](recipes/configs/llama3_1/8B_lora_dpo.yaml)
- [recipes/configs/llama3_1/8B_lora_dpo_single_device.yaml](recipes/configs/llama3_1/8B_lora_dpo_single_device.yaml)
- [recipes/dev/async_grpo_full_finetune_distributed.py](recipes/dev/async_grpo_full_finetune_distributed.py)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/grpo_full_finetune_distributed.py](recipes/dev/grpo_full_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [tests/torchtune/modules/loss/test_ce_chunked_output_loss.py](tests/torchtune/modules/loss/test_ce_chunked_output_loss.py)
- [tests/torchtune/modules/loss/test_kd_losses.py](tests/torchtune/modules/loss/test_kd_losses.py)
- [tests/torchtune/rlhf/loss/test_dpo_loss.py](tests/torchtune/rlhf/loss/test_dpo_loss.py)
- [torchtune/dev/grpo/data.py](torchtune/dev/grpo/data.py)
- [torchtune/dev/grpo/loss.py](torchtune/dev/grpo/loss.py)
- [torchtune/dev/grpo/rewards.py](torchtune/dev/grpo/rewards.py)
- [torchtune/dev/grpo/types.py](torchtune/dev/grpo/types.py)
- [torchtune/dev/rl/types.py](torchtune/dev/rl/types.py)
- [torchtune/modules/loss/__init__.py](torchtune/modules/loss/__init__.py)
- [torchtune/modules/loss/ce_chunked_output_loss.py](torchtune/modules/loss/ce_chunked_output_loss.py)
- [torchtune/modules/loss/kd_losses.py](torchtune/modules/loss/kd_losses.py)
- [torchtune/rlhf/__init__.py](torchtune/rlhf/__init__.py)
- [torchtune/rlhf/_types.py](torchtune/rlhf/_types.py)
- [torchtune/rlhf/loss/__init__.py](torchtune/rlhf/loss/__init__.py)
- [torchtune/rlhf/loss/dpo.py](torchtune/rlhf/loss/dpo.py)
- [torchtune/rlhf/sequence_processing.py](torchtune/rlhf/sequence_processing.py)
- [torchtune/training/_compile.py](torchtune/training/_compile.py)

</details>



This document covers recipes for aligning language models to human preferences using Reinforcement Learning from Human Feedback (RLHF) techniques. TorchTune provides recipes for **Direct Preference Optimization (DPO)**, **Proximal Policy Optimization (PPO)**, and experimental **Group Relative Policy Optimization (GRPO)**.

## Overview

Preference optimization recipes enable training models to better align with human preferences by learning from comparison data (DPO) or from reward signals (PPO/GRPO). TorchTune implements these algorithms with support for both parameter-efficient fine-tuning (LoRA) and full fine-tuning approaches.

**Available Recipes:**
- `lora_dpo_distributed` - DPO with LoRA adapters (distributed) [recipes/lora_dpo_distributed.py:49]()
- `lora_dpo_single_device` - DPO with LoRA adapters (single GPU) [recipes/lora_dpo_single_device.py:41]()
- `full_dpo_distributed` - DPO with full parameter updates (distributed) [recipes/full_dpo_distributed.py:40]()
- `ppo_full_finetune_single_device` - PPO with full parameter updates (single GPU) [recipes/ppo_full_finetune_single_device.py:37]()
- `grpo_full_finetune_distributed` - Experimental GRPO implementation (distributed) [recipes/dev/grpo_full_finetune_distributed.py:44]()

Sources: [recipes/lora_dpo_distributed.py:1-50](), [recipes/lora_dpo_single_device.py:1-50](), [recipes/full_dpo_distributed.py:1-50](), [recipes/ppo_full_finetune_single_device.py:1-50](), [recipes/dev/grpo_full_finetune_distributed.py:1-50]()

## Recipe Architecture

The following diagram maps the natural language concepts of preference optimization to the specific code entities in TorchTune.

### Preference Optimization System Map
```mermaid
graph TB
    subgraph "Optimization Recipes [Code Entity Space]"
        DPO_DIST["LoRADPORecipeDistributed<br/>recipes/lora_dpo_distributed.py"]
        DPO_SINGLE["LoRADPORecipeSingleDevice<br/>recipes/lora_dpo_single_device.py"]
        FULL_DPO["FullDPORecipeDistributed<br/>recipes/full_dpo_distributed.py"]
        PPO["PPOFullFinetuneRecipeSingleDevice<br/>recipes/ppo_full_finetune_single_device.py"]
        GRPO["GRPOFullFinetuneRecipeDistributed<br/>recipes/dev/grpo_full_finetune_distributed.py"]
    end
    
    subgraph "Loss & Rewards [Logic Space]"
        DPO_LOSS["DPOLoss<br/>torchtune.rlhf.loss.DPOLoss"]
        RSOP_LOSS["RSOPLoss<br/>torchtune.rlhf.loss.RSOPLoss"]
        GRPO_LOSS["GRPOLoss<br/>torchtune.dev.grpo.loss.GRPOLoss"]
        REWARD_FN["RewardFn<br/>torchtune.dev.grpo.rewards.RewardFn"]
    end
    
    subgraph "Data Handling [Data Space]"
        DPO_COLLATE["padded_collate_dpo<br/>torchtune.data.padded_collate_dpo"]
        GRPO_DATA["GRPOData<br/>torchtune.dev.grpo.types.GRPOData"]
        TRAJECTORY["Trajectory<br/>torchtune.rlhf.Trajectory"]
    end
    
    DPO_DIST --> DPO_LOSS
    DPO_SINGLE --> RSOP_LOSS
    GRPO --> GRPO_LOSS
    GRPO --> REWARD_FN
    
    DPO_DIST --> DPO_COLLATE
    GRPO --> GRPO_DATA
    PPO --> TRAJECTORY
```

Sources: [recipes/lora_dpo_distributed.py:45-128](), [recipes/lora_dpo_single_device.py:41-83](), [recipes/full_dpo_distributed.py:40-115](), [recipes/ppo_full_finetune_single_device.py:37-98](), [torchtune/rlhf/_types.py:14-38](), [torchtune/dev/grpo/loss.py:15-30]()

## Direct Preference Optimization (DPO)

DPO trains models directly on preference data without requiring a separate reward model. It optimizes the policy to maximize the log-likelihood of preferred (chosen) completions over non-preferred (rejected) ones, relative to a reference model.

### DPO Training Flow

The DPO recipe uses a specific data flow to compute log probabilities for both the policy and the reference model.

### DPO Logic Flow
```mermaid
graph TD
    STEP_START["_train_step()"] --> BATCH_LOAD["Load Batch<br/>chosen_tokens, rejected_tokens"]
    
    subgraph "Policy Forward Pass"
        FWD_POLICY["model.forward()"]
        LOGPS_POLICY["_compute_logps()<br/>Compute policy logprobs"]
    end
    
    subgraph "Reference Forward Pass"
        DISABLE_ADAPTER["disable_adapter(model)"]
        FWD_REF["model.forward()"]
        LOGPS_REF["_compute_logps()<br/>Compute reference logprobs"]
    end
    
    BATCH_LOAD --> FWD_POLICY
    FWD_POLICY --> LOGPS_POLICY
    
    BATCH_LOAD --> DISABLE_ADAPTER
    DISABLE_ADAPTER --> FWD_REF
    FWD_REF --> LOGPS_REF
    
    LOGPS_POLICY --> LOSS_CALC["DPOLoss.forward()"]
    LOGPS_REF --> LOSS_CALC
    
    LOSS_CALC --> BACKWARD["loss.backward()"]
```

Sources: [recipes/lora_dpo_distributed.py:549-703](), [recipes/lora_dpo_single_device.py:408-549](), [torchtune/modules/peft/__init__.py:29-30]()

### DPO Implementation Details

#### Reference Model Handling
In LoRA-based DPO recipes, the reference model is the base model without adapters. TorchTune uses the `disable_adapter` context manager [torchtune/modules/peft/__init__.py:29]() to temporarily remove LoRA weights during the reference forward pass, avoiding the need to keep two separate model copies in memory [recipes/lora_dpo_distributed.py:650-655]().

#### Supported Loss Functions
- **`DPOLoss`**: Standard DPO implementation [torchtune/rlhf/loss/dpo.py:15]().
- **`RSOPLoss`**: Rejection Sampling Optimization, which uses a different objective for preference learning [recipes/lora_dpo_distributed.py:114]().

## Proximal Policy Optimization (PPO)

PPO is an actor-critic RL algorithm that learns from reward signals. It involves three models: the **Policy** (actor), the **Value Model** (critic), and a frozen **Reward Model**.

### PPO Model Components
| Component | Code Entity | Role |
|-----------|-------------|------|
| Policy | `self._model` | Generates tokens and provides logprobs [recipes/ppo_full_finetune_single_device.py:410]() |
| Value Model | `self._value_model` | Predicts expected future rewards [recipes/ppo_full_finetune_single_device.py:417]() |
| Reward Model | `self._reward_model` | Provides external scalar rewards [recipes/ppo_full_finetune_single_device.py:423]() |

### PPO Execution Phases
1. **Trajectory Generation**: The policy generates completions for a batch of prompts. `self._reward_model` and `self._value_model` score these completions to create a `Trajectory` [recipes/ppo_full_finetune_single_device.py:500-590]().
2. **Optimization**: The policy and value models are updated using the PPO clipped surrogate objective and value loss [recipes/ppo_full_finetune_single_device.py:595-695]().

Sources: [recipes/ppo_full_finetune_single_device.py:37-110](), [torchtune/rlhf/_types.py:14-25]()

## Group Relative Policy Optimization (GRPO)

GRPO is a reinforcement learning algorithm (popularized by DeepSeek-V3) that eliminates the need for a separate value/critic model by using group-relative rewards.

### GRPO Mechanism
For each prompt, the model generates a group of $G$ completions. Rewards are normalized within the group (subtracting the mean and dividing by the standard deviation), and the policy is optimized to favor higher-than-average completions.

### GRPO Code Entities
- **`GRPOFullFinetuneRecipeDistributed`**: Orchestrates the group generation and relative optimization [recipes/dev/grpo_full_finetune_distributed.py:44]().
- **`GRPOLoss`**: Implements the clipped surrogate objective using group-relative advantages [torchtune/dev/grpo/loss.py:15]().
- **`RewardFn`**: Interface for defining custom reward logic (e.g., format checking, correctness) [torchtune/dev/grpo/rewards.py:14]().

### GRPO Generation and Reward Flow
```mermaid
graph LR
    subgraph "GRPO Group Generation"
        PROMPT["Prompt"] --> GEN["model.generate()"]
        GEN --> G1["Completion 1"]
        GEN --> G2["Completion 2"]
        GEN --> GN["Completion N"]
    end
    
    subgraph "Relative Reward Calculation"
        G1 & G2 & GN --> R_FN["RewardFn"]
        R_FN --> RAW_R["Raw Rewards"]
        RAW_R --> NORM["Relative Advantage<br/>(R - mean) / std"]
    end
    
    NORM --> LOSS["GRPOLoss"]
```

Sources: [recipes/dev/grpo_full_finetune_distributed.py:44-150](), [torchtune/dev/grpo/loss.py:15-50](), [torchtune/dev/grpo/rewards.py:14-25]()

## Distributed Training and Memory

### FSDP and Sharding
Distributed recipes (`lora_dpo_distributed`, `full_dpo_distributed`, `grpo_full_finetune_distributed`) utilize PyTorch FSDP for memory efficiency.
- **CPU Offload**: Supported via `fsdp_cpu_offload` [recipes/full_finetune_distributed.py:59]().
- **Activation Checkpointing**: Recomputes activations during backward pass to save memory [recipes/full_finetune_distributed.py:65]().

### Concatenated Forward Pattern
In DPO, rather than running two separate forward passes for chosen and rejected completions, TorchTune often uses a "concatenated forward" where chosen and rejected sequences are combined into a single batch. This improves hardware utilization by increasing effective batch size during the forward pass [recipes/lora_dpo_distributed.py:640-660]().

Sources: [recipes/lora_dpo_distributed.py:51-115](), [recipes/full_finetune_distributed.py:53-118]()

---

# Page: Advanced Training Techniques

# Advanced Training Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/img/kd-finetune-student.png](docs/source/_static/img/kd-finetune-student.png)
- [docs/source/_static/img/kd-finetune-teacher.png](docs/source/_static/img/kd-finetune-teacher.png)
- [docs/source/_static/img/kd-hyperparam-kd-ratio.png](docs/source/_static/img/kd-hyperparam-kd-ratio.png)
- [docs/source/_static/img/kd-hyperparam-lr.png](docs/source/_static/img/kd-hyperparam-lr.png)
- [docs/source/_static/img/kd-qwen2-res.png](docs/source/_static/img/kd-qwen2-res.png)
- [docs/source/_static/img/kd-simplified.png](docs/source/_static/img/kd-simplified.png)
- [docs/source/tutorials/llama_kd_tutorial.rst](docs/source/tutorials/llama_kd_tutorial.rst)
- [recipes/configs/llama3_2/8B_to_1B_KD_lora_distributed.yaml](recipes/configs/llama3_2/8B_to_1B_KD_lora_distributed.yaml)
- [recipes/configs/llama3_2/8B_to_1B_KD_lora_single_device.yaml](recipes/configs/llama3_2/8B_to_1B_KD_lora_single_device.yaml)
- [recipes/configs/llama3_2/evaluation.yaml](recipes/configs/llama3_2/evaluation.yaml)
- [recipes/configs/qwen2/1.5_to_0.5B_KD_lora_distributed.yaml](recipes/configs/qwen2/1.5_to_0.5B_KD_lora_distributed.yaml)
- [recipes/configs/qwen2/1.5_to_0.5B_KD_lora_single_device.yaml](recipes/configs/qwen2/1.5_to_0.5B_KD_lora_single_device.yaml)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [recipes/quantization.md](recipes/quantization.md)
- [tests/recipes/test_configs.py](tests/recipes/test_configs.py)
- [tests/recipes/test_qat_lora_finetune_distributed.py](tests/recipes/test_qat_lora_finetune_distributed.py)
- [torchtune/data/_torchdata.py](torchtune/data/_torchdata.py)
- [torchtune/training/quantization.py](torchtune/training/quantization.py)
- [torchtune/utils/_import_guard.py](torchtune/utils/_import_guard.py)
- [torchtune/utils/_version.py](torchtune/utils/_version.py)

</details>



This page documents specialized training techniques in TorchTune that go beyond standard fine-tuning. These recipes implement advanced methods for improving model quality, reducing memory footprint, or enabling specific training scenarios. For basic full fine-tuning, see [Full Fine-tuning](#4.1). For LoRA-based fine-tuning, see [LoRA Fine-tuning](#4.2). For preference-based alignment methods like DPO and PPO, see [Preference Optimization](#4.3).

The techniques covered here include:
- **Quantization-Aware Training (QAT)**: Training with fake quantization to minimize accuracy loss when quantizing models.
- **Knowledge Distillation**: Transferring knowledge from a larger teacher model to a smaller student model.
- **Early Exit Training**: Training models to exit early from intermediate layers for efficiency.
- **Multi-Dataset Training**: Training on multiple datasets simultaneously with configurable sampling strategies.

## Quantization-Aware Training (QAT)

Quantization-Aware Training performs fake quantization on weights and/or activations during fine-tuning, with the goal of producing a model that can be quantized post-training with minimal accuracy degradation.

### QAT Architecture

```mermaid
graph TB
    subgraph "QAT Recipe Components"
        RECIPE["QATRecipeDistributed<br/>recipes/qat_distributed.py"]
        LORA_RECIPE["QATLoRAFinetuneRecipeDistributed<br/>recipes/qat_lora_finetune_distributed.py"]
    end
    
    subgraph "Model Setup"
        BASE_MODEL["Base Model<br/>Standard weights"]
        QUANTIZER["Quantizer Config<br/>Int8DynActInt4WeightQATQuantizer"]
        QAT_MODEL["QAT Model<br/>With fake quantization"]
    end
    
    subgraph "Training Loop"
        FAKE_QUANT["Fake Quantization<br/>Simulates quantization"]
        DELAYED["Delayed Activation<br/>fake_quant_after_n_steps"]
        TRAINING["Standard Training<br/>Forward/backward pass"]
    end
    
    subgraph "Output"
        UNQUANT["Unquantized Model<br/>Original dtype"]
        CONVERT["Conversion to PTQ<br/>Via quantize recipe"]
        QUANT_MODEL["Quantized Model<br/>int8/int4"]
    end
    
    RECIPE --> BASE_MODEL
    LORA_RECIPE --> BASE_MODEL
    BASE_MODEL --> QUANTIZER
    QUANTIZER --> QAT_MODEL
    
    QAT_MODEL --> FAKE_QUANT
    FAKE_QUANT --> DELAYED
    DELAYED --> TRAINING
    
    TRAINING --> UNQUANT
    UNQUANT --> CONVERT
    CONVERT --> QUANT_MODEL
```

**QAT Training Flow**

Sources: [recipes/qat_distributed.py:48-62](), [recipes/qat_lora_finetune_distributed.py:51-61]()

### Key Classes and Methods

| Component | Location | Purpose |
|-----------|----------|---------|
| `QATRecipeDistributed` | [recipes/qat_distributed.py:48]() | Full model QAT with FSDP |
| `QATLoRAFinetuneRecipeDistributed` | [recipes/qat_lora_finetune_distributed.py:51]() | LoRA + QAT combination |
| `Int8DynActInt4WeightQATQuantizer` | [torchtune/training/quantization.py:41]() | Quantizer for int8 activations, int4 weights |
| `swap_lora_linear_with_qat` | [torchtune/training/quantization.py:205]() | Converts LoRA layers to QAT versions |

Sources: [recipes/qat_distributed.py:48-135](), [recipes/qat_lora_finetune_distributed.py:51-135](), [torchtune/training/quantization.py:1-210]()

### Configuration Parameters

The QAT recipes introduce specific configuration options to control the quantization lifecycle:

```yaml
# Delayed fake quantization - allows model to stabilize before quantizing
fake_quant_after_n_steps: 100  # Start fake quantization after 100 steps

# Quantizer configuration using torchao integration
quantizer:
  _component_: torchtune.training.quantization.Int8DynActInt4WeightQATQuantizer
  groupsize: 256
```

Sources: [recipes/qat_distributed.py:59-62](), [torchtune/training/quantization.py:41-43]()

### Delayed Fake Quantization

The `fake_quant_after_n_steps` parameter enables delayed fake quantization. During the initial training steps, the model trains without quantization simulation. After the specified number of steps, fake quantization is enabled via `_get_enable_fake_quant`. This allows weight and activation values to stabilize before quantization, potentially improving final quantized accuracy.

```mermaid
sequenceDiagram
    participant Recipe as QATRecipeDistributed
    participant Quantizer as Quantization Utilities
    participant Model as FakeQuantizedLinear
    
    Recipe->>Quantizer: get_quantizer_mode(quantizer)
    Quantizer-->>Recipe: "8da4w-qat"
    Note over Recipe, Model: Initial training steps...
    
    alt global_step < fake_quant_after_n_steps
        Recipe->>Quantizer: _get_disable_fake_quant("8da4w-qat")
        Quantizer->>Model: enabled = False
    else global_step >= fake_quant_after_n_steps
        Recipe->>Quantizer: _get_enable_fake_quant("8da4w-qat")
        Quantizer->>Model: enabled = True
    end
```

**Delayed Fake Quantization State Management**

Sources: [recipes/qat_distributed.py:59-62](), [torchtune/training/quantization.py:189-202]()

### QAT with LoRA

The `QATLoRAFinetuneRecipeDistributed` combines quantization-aware training with LoRA adapters. This enables parameter-efficient fine-tuning with QAT, significantly reducing memory requirements compared to full QAT.

The recipe uses `swap_lora_linear_with_qat()` to replace standard `LoRALinear` layers with `QATLoRALinear` layers that support fake quantization.

```mermaid
graph LR
    subgraph "torchtune.modules.peft.lora"
        LORA_LINEAR["LoRALinear<br/>lora_a, lora_b<br/>frozen base"]
    end
    
    subgraph "torchtune.modules.peft.qat_lora"
        QAT_LINEAR["QATLoRALinear<br/>lora_a, lora_b<br/>fake quantizers"]
        ACT_QUANT["Activation Quantizer<br/>Int8"]
        WEIGHT_QUANT["Weight Quantizer<br/>Int4"]
    end
    
    LORA_LINEAR -->|"swap_lora_linear_with_qat()"| QAT_LINEAR
    QAT_LINEAR --> ACT_QUANT
    QAT_LINEAR --> WEIGHT_QUANT
```

**QAT LoRA Layer Structure**

Sources: [recipes/qat_lora_finetune_distributed.py:47](), [torchtune/training/quantization.py:32](), [torchtune/training/quantization.py:205-210]()

## Knowledge Distillation

Knowledge Distillation (KD) transfers knowledge from a larger, more capable "teacher" model to a smaller "student" model. The student learns to mimic both the teacher's predictions (logits) and the ground truth labels.

### Knowledge Distillation Architecture

```mermaid
graph TB
    subgraph "Recipe Initialization"
        KD_SINGLE["KDRecipeSingleDevice<br/>recipes/knowledge_distillation_single_device.py"]
        KD_DIST["KDRecipeDistributed<br/>recipes/knowledge_distillation_distributed.py"]
    end
    
    subgraph "Model Setup"
        TEACHER_MODEL["Teacher Model<br/>eval mode, no grad"]
        STUDENT_MODEL["Student Model<br/>train mode, trainable"]
    end
    
    subgraph "Training Step"
        BATCH["Input Batch"]
        TEACHER_FWD["Teacher Forward<br/>with torch.no_grad()"]
        STUDENT_FWD["Student Forward"]
        TEACHER_LOGITS["Teacher Logits"]
        STUDENT_LOGITS["Student Logits"]
    end
    
    subgraph "Loss Calculation"
        KD_LOSS["KDLoss<br/>Forward KL Divergence"]
        CE_LOSS["SFTLoss<br/>Ground truth"]
        COMBINED["Combined Loss<br/>kd_ratio * kd_loss +<br/>(1 - kd_ratio) * ce_loss"]
    end
    
    KD_SINGLE --> TEACHER_MODEL
    KD_DIST --> TEACHER_MODEL
    
    BATCH --> TEACHER_FWD
    BATCH --> STUDENT_FWD
    TEACHER_FWD --> TEACHER_LOGITS
    STUDENT_FWD --> STUDENT_LOGITS
    
    TEACHER_LOGITS --> KD_LOSS
    STUDENT_LOGITS --> KD_LOSS
    STUDENT_LOGITS --> CE_LOSS
    
    KD_LOSS --> COMBINED
    CE_LOSS --> COMBINED
    COMBINED --> STUDENT_MODEL
```

**Knowledge Distillation Training Flow**

Sources: [recipes/knowledge_distillation_single_device.py:40-105](), [recipes/knowledge_distillation_distributed.py:43-106]()

### Key Classes and Methods

| Component | Location | Purpose |
|-----------|----------|---------|
| `KDRecipeSingleDevice` | [recipes/knowledge_distillation_single_device.py:40]() | Single-device KD recipe |
| `KDRecipeDistributed` | [recipes/knowledge_distillation_distributed.py:43]() | Multi-GPU KD recipe with FSDP |
| `load_teacher_checkpoint()` | [recipes/knowledge_distillation_single_device.py:149]() | Loads teacher model weights |
| `kd_ratio` | [recipes/knowledge_distillation_single_device.py:143]() | Balance between KD loss and CE loss |

Sources: [recipes/knowledge_distillation_single_device.py:40-148](), [recipes/knowledge_distillation_distributed.py:43-160]()

### Loss Calculation and `kd_ratio`

The KD loss typically combines two components: the standard cross-entropy loss against labels and the distillation loss (KL divergence) against teacher logits. The `kd_ratio` configuration parameter controls this balance:

```python
# Conceptual loss calculation in KD recipes
combined_loss = kd_ratio * kd_loss + (1 - kd_ratio) * ce_loss
```

A `kd_ratio` of 1.0 means the student learns exclusively from the teacher's logits, while 0.0 reduces the recipe to standard supervised fine-tuning.

Sources: [recipes/knowledge_distillation_single_device.py:143](), [recipes/knowledge_distillation_distributed.py:160]()

## Early Exit Training

Early Exit training enables models to produce predictions at intermediate layers. This allows the model to "exit early" for easier examples during inference, saving computation.

### Early Exit Architecture

```mermaid
graph TB
    subgraph "Recipe Components"
        RECIPE["EarlyExitFinetuneRecipeDistributed<br/>recipes/dev/early_exit_finetune_distributed.py"]
    end
    
    subgraph "Model Layers"
        LAYER_1["Layer 1..N/4"]
        EXIT_1["Exit Head 1"]
        LAYER_2["Layer N/4..N/2"]
        EXIT_2["Exit Head 2"]
        LAYER_FINAL["Final Layers"]
        EXIT_FINAL["Final Head"]
    end
    
    RECIPE --> LAYER_1
    LAYER_1 --> EXIT_1
    LAYER_1 --> LAYER_2
    LAYER_2 --> EXIT_2
    LAYER_2 --> LAYER_FINAL
    LAYER_FINAL --> EXIT_FINAL
```

**Early Exit Training Sequence**

Sources: [recipes/dev/early_exit_finetune_distributed.py:1-50]()

### Implementation Details
The `EarlyExitFinetuneRecipeDistributed` orchestrates training where losses are calculated at multiple points in the transformer stack. This requires specialized model builders that expose intermediate activations to auxiliary "exit heads."

Sources: [recipes/dev/early_exit_finetune_distributed.py:48-60]()

## Multi-Dataset Training

Multi-dataset training allows for combining different data sources with specific sampling weights. This is implemented via the `ConcatDataset` and specialized sampler logic.

### Multi-Dataset Data Flow

```mermaid
graph TD
    subgraph "Dataset Setup"
        DS_A["Dataset A<br/>(e.g. Alpaca)"]
        DS_B["Dataset B<br/>(e.g. Code)"]
        CONCAT["torchtune.datasets.ConcatDataset"]
    end
    
    subgraph "Sampling"
        SAMPLER["StatefulDistributedSampler"]
        LOADER["StatefulDataLoader"]
    end
    
    DS_A --> CONCAT
    DS_B --> CONCAT
    CONCAT --> SAMPLER
    SAMPLER --> LOADER
    LOADER -->|"Mixed Batches"| TRAIN["Training Loop"]
```

**Multi-Dataset Sampling Flow**

Sources: [recipes/full_finetune_distributed.py:29](), [recipes/dev/lora_finetune_distributed_multi_dataset.py:1-100]()

### Key Components
- **`ConcatDataset`**: Merges multiple dataset instances into a single iterable unit.
- **Sampling Weights**: Configurable ratios that determine how often samples from each constituent dataset appear in a training batch.
- **`StatefulDistributedSampler`**: Ensures that dataset state (including progress through concatenated sets) is preserved across checkpoints.

Sources: [recipes/full_finetune_distributed.py:24-29](), [recipes/dev/lora_finetune_distributed_multi_dataset.py:1-50]()

## Advanced Precision Techniques

Beyond standard precision, TorchTune supports specialized floating-point formats for advanced training scenarios.

### Float8 Training
Full fine-tuning recipes support `convert_to_float8_training`, which utilizes `torchao` to enable FP8 training on supported hardware (e.g., NVIDIA H100).

```python
# torchtune/training/quantization.py
from torchao.float8 import convert_to_float8_training
```

Sources: [recipes/full_finetune_distributed.py:23](), [recipes/full_finetune_distributed.py:46](), [torchtune/training/quantization.py:12-15]()

### Optimizer in Backward
To further reduce memory, recipes like `FullFinetuneRecipeSingleDevice` support `OptimizerInBackward`. This technique fuses the optimizer step into the backward pass, preventing the need to store full gradient buffers.

Sources: [recipes/full_finetune_single_device.py:27](), [recipes/full_finetune_single_device.py:82-87]()

---

# Page: Async GRPO and Experimental RL

# Async GRPO and Experimental RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/dev/3B_full_grpo.yaml](recipes/configs/dev/3B_full_grpo.yaml)
- [recipes/configs/dev/qwen3B_async_grpo.yaml](recipes/configs/dev/qwen3B_async_grpo.yaml)
- [recipes/configs/dev/qwen3B_sync_grpo.yaml](recipes/configs/dev/qwen3B_sync_grpo.yaml)
- [recipes/dev/async_grpo_full_finetune_distributed.py](recipes/dev/async_grpo_full_finetune_distributed.py)
- [recipes/dev/grpo_full_finetune_distributed.py](recipes/dev/grpo_full_finetune_distributed.py)
- [tests/torchtune/dev/rl/rewards/__init__.py](tests/torchtune/dev/rl/rewards/__init__.py)
- [tests/torchtune/dev/rl/rewards/test_rewards.py](tests/torchtune/dev/rl/rewards/test_rewards.py)
- [tests/torchtune/dev/rl/workers/test_postprocessing.py](tests/torchtune/dev/rl/workers/test_postprocessing.py)
- [torchtune/dev/grpo/data.py](torchtune/dev/grpo/data.py)
- [torchtune/dev/grpo/loss.py](torchtune/dev/grpo/loss.py)
- [torchtune/dev/grpo/rewards.py](torchtune/dev/grpo/rewards.py)
- [torchtune/dev/grpo/types.py](torchtune/dev/grpo/types.py)
- [torchtune/dev/rl/datatypes/trajectory.py](torchtune/dev/rl/datatypes/trajectory.py)
- [torchtune/dev/rl/rewards.py](torchtune/dev/rl/rewards.py)
- [torchtune/dev/rl/types.py](torchtune/dev/rl/types.py)
- [torchtune/dev/rl/workers/datacollectors/sync.py](torchtune/dev/rl/workers/datacollectors/sync.py)
- [torchtune/dev/rl/workers/postprocessing.py](torchtune/dev/rl/workers/postprocessing.py)
- [torchtune/dev/rl/workers/trainers/training.py](torchtune/dev/rl/workers/trainers/training.py)

</details>



This section documents torchtune's experimental Reinforcement Learning (RL) capabilities, specifically focusing on Group Relative Policy Optimization (GRPO). The module provides both a synchronous distributed recipe and a high-performance asynchronous architecture leveraging Ray and vLLM to overlap generation and training.

## Overview of GRPO in torchtune

Group Relative Policy Optimization (GRPO) is a reinforcement learning algorithm that eliminates the need for a separate value function (critic) by estimating advantages relative to a group of completions generated from the same prompt [recipes/dev/grpo_full_finetune_distributed.py:35-36]().

Torchtune implements two primary flavors of GRPO:
1.  **Synchronous GRPO**: A standard distributed recipe where generation and training happen sequentially on the same set of GPUs [recipes/dev/grpo_full_finetune_distributed.py:121-125]().
2.  **Asynchronous GRPO**: An experimental architecture using Ray to orchestrate separate workers for generation, post-processing, and training, allowing these phases to run in parallel [recipes/dev/async_grpo_full_finetune_distributed.py:15-16]().

## Async Worker Architecture

The asynchronous implementation decouples the RL pipeline into specialized workers. This architecture is designed to maximize GPU utilization by ensuring that the Training Workers are never idle while waiting for new rollouts from the Inference Workers.

### Component Entities and Data Flow

The system is composed of four main Ray actor types:

*   **`SyncLLMCollector` (Inference Worker)**: Wraps a vLLM engine to generate completions. It samples prompts from the dataset and pushes raw trajectories into a `rollout_queue` [torchtune/dev/rl/workers/datacollectors/sync.py:35-43]().
*   **`PostProcessingWorker`**: Retrieves trajectories from the `rollout_queue`, computes log probabilities using a reference model, and calculates rewards using configured `Reward` functions [torchtune/dev/rl/workers/postprocessing.py:22-33]().
*   **`TrainingWorker`**: Samples processed trajectories from a `RayReplayBuffer`, computes the GRPO loss, and updates the policy model parameters [torchtune/dev/rl/workers/trainers/training.py:35-58]().
*   **Parameter Server (Implicit)**: Weights are periodically synchronized from the `TrainingWorker` back to the `SyncLLMCollector` to ensure the generator uses the latest policy [torchtune/dev/rl/workers/trainers/training.py:149-152]().

### Async GRPO System Diagram

The following diagram illustrates the interaction between Ray actors and the flow of the `Trajectory` object.

```mermaid
graph TD
    subgraph "Inference Cluster (vLLM)"
        A["SyncLLMCollector (Worker 1)"]
        B["SyncLLMCollector (Worker N)"]
    end

    subgraph "Processing Cluster"
        C["PostProcessingWorker"]
    end

    subgraph "Training Cluster (FSDP)"
        D["TrainingWorker (Rank 0)"]
        E["TrainingWorker (Rank 1)"]
    end

    F[("rollout_queue (Ray Queue)")]
    G[("RayReplayBuffer")]

    A -->|"Trajectory (Raw)"| F
    B -->|"Trajectory (Raw)"| F
    F --> C
    C -->|"Trajectory (Processed + Rewards)"| G
    G -->|"Sample Batch"| D
    G -->|"Sample Batch"| E
    D -.->|"Weight Sync"| A
    D -.->|"Weight Sync"| B

    Sources: ["torchtune/dev/rl/workers/datacollectors/sync.py", "torchtune/dev/rl/workers/postprocessing.py", "torchtune/dev/rl/workers/trainers/training.py"]
```

## Data Structures and Reward Modeling

### The Trajectory Object
The primary unit of data moving through the pipeline is the `Trajectory` (or `GRPOTrajectory` in sync mode). It encapsulates everything needed for the loss calculation.

| Attribute | Description |
| :--- | :--- |
| `query_responses` | Combined prompt and completion tokens [torchtune/dev/rl/types.py:31]() |
| `logprobs` | Log probabilities from the active policy [torchtune/dev/rl/types.py:32]() |
| `ref_logprobs` | Log probabilities from the reference policy [torchtune/dev/rl/types.py:33]() |
| `advantages` | Relative rewards within the group [torchtune/dev/rl/types.py:34]() |
| `reward_outputs` | Detailed reward breakdown for logging [torchtune/dev/rl/datatypes/trajectory.py:22]() |

### Reward Functions
Rewards are implemented as classes inheriting from the `Reward` base class [torchtune/dev/rl/rewards.py:76-80](). Torchtune provides several experimental reward functions for verifiable tasks:

*   **`FormattedMathCorrectnessReward`**: Uses `math_verify` to check if the extracted answer matches the ground truth [torchtune/dev/rl/rewards.py:103-120]().
*   **`ThinkingAnswerFormattingReward`**: Rewards the model for following specific XML-style tags (e.g., `<think>` and `<answer>`) [torchtune/dev/rl/rewards.py:149-166]().

Sources: [torchtune/dev/rl/types.py:13-42](), [torchtune/dev/rl/rewards.py:20-100]()

## Implementation Details

### Synchronous vs. Off-Policy Training
In the synchronous recipe (`grpo_full_finetune_distributed.py`), the model used for generation is the same one being trained. In the async recipe, the training is effectively **off-policy** because the `TrainingWorker` might be processing trajectories generated by a slightly older version of the policy [torchtune/dev/rl/workers/trainers/training.py:151-152]().

### Weight Synchronization
To mitigate the lag between training and inference, the `TrainingWorker` tracks a `policy_version`. Every `steps_before_weight_sync`, the updated weights are broadcast back to the vLLM engines [torchtune/dev/rl/workers/trainers/training.py:149-152]().

### Code Mapping: Logic to Classes

```mermaid
classDiagram
    class Trajectory {
        +Tensor query_responses
        +Tensor logprobs
        +Tensor ref_logprobs
        +List[RewardOutput] reward_outputs
    }
    class SyncLLMCollector {
        +LLM inference_server
        +run()
        -_postprocess_for_queue()
    }
    class PostProcessingWorker {
        +TransformerDecoder ref_model
        +List[Reward] reward_functions
        +run()
    }
    class TrainingWorker {
        +TransformerDecoder model
        +RLLoss loss_fn
        +train()
    }

    SyncLLMCollector ..> Trajectory : Creates
    PostProcessingWorker ..> Trajectory : Enriches
    TrainingWorker ..> Trajectory : Consumes

    Sources: ["torchtune/dev/rl/datatypes/trajectory.py", "torchtune/dev/rl/workers/datacollectors/sync.py", "torchtune/dev/rl/workers/postprocessing.py", "torchtune/dev/rl/workers/trainers/training.py"]
```

## Configuration

The async recipe is configured via YAML, defining the orchestration of workers and inference parameters.

Key configuration blocks in `qwen3B_async_grpo.yaml`:
*   **`orchestration`**: Defines the number of inference, post-processing, and training workers [recipes/configs/dev/qwen3B_async_grpo.yaml:38-43]().
*   **`inference`**: Configures vLLM parameters like `tensor_parallel_dim` and `group_size` (the "G" in GRPO) [recipes/configs/dev/qwen3B_async_grpo.yaml:46-57]().
*   **`reward_functions`**: A list of reward components to instantiate [recipes/configs/dev/qwen3B_async_grpo.yaml:100-109]().

Sources: [recipes/configs/dev/qwen3B_async_grpo.yaml:1-124]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)

</details>



## Purpose and Scope

This document covers TorchTune's distributed training infrastructure for multi-GPU fine-tuning. It explains the parallelism strategies (FSDP, Tensor Parallelism, Context Parallelism), configuration mechanisms, and state management utilities that enable efficient training across multiple devices.

For specific parallelism strategies and memory optimizations, see [Parallelism Strategies](#5.1) and [Memory Optimizations](#5.2). For checkpoint handling in distributed settings, see [Checkpointing System](#6).

---

## Overview

TorchTune's distributed training system is built on PyTorch's native distributed APIs and supports multi-dimensional parallelism for efficient large model training. The system is designed to work seamlessly with all training recipes (full fine-tuning, LoRA, DPO, QAT, etc.) and provides a unified interface for configuring various parallelism strategies.

### Key Components

| Component | Purpose | Primary File |
|-----------|---------|--------------|
| `ParallelDims` | Configuration object for multi-dimensional parallelism | [torchtune/training/_distributed.py:62-177]() |
| `DeviceMesh` | N-dimensional device organization | [torchtune/training/_distributed.py:92-134]() |
| `shard_model` | Apply FSDP sharding to model | [torchtune/training/_distributed.py:492-576]() |
| `prepare_mha_for_tp` | Prepare attention layers for tensor parallelism | [torchtune/training/_distributed.py:724-784]() |
| `load_from_full_model_state_dict` | Load distributed model from full state dict | [torchtune/training/_distributed.py:336-445]() |

**Sources:** [torchtune/training/_distributed.py:1-1000](), [torchtune/training/__init__.py:1-155]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Recipe Layer"
        RECIPE["Recipe (e.g., FullFinetuneRecipeDistributed)"]
    end
    
    subgraph "Configuration"
        CFG["DictConfig<br/>(YAML Configuration)"]
        PDIMS["ParallelDims<br/>dp_replicate, dp_shard, tp, cp"]
    end
    
    subgraph "Device Organization"
        MESH["DeviceMesh<br/>build_mesh()"]
        SUBMESH["Submeshes<br/>dp, tp, cp, dp_shard_cp"]
    end
    
    subgraph "Model Sharding"
        SHARD["shard_model()<br/>Apply FSDP"]
        TP_PREP["prepare_mha_for_tp()<br/>Scale attention heads"]
        PARALLELIZE["parallelize_module()<br/>Tensor parallel plan"]
    end
    
    subgraph "State Management"
        LOAD_SD["load_from_full_model_state_dict()"]
        SAVE_SD["gather_cpu_state_dict()"]
        OPT_SD["get_full_optimizer_state_dict()"]
    end
    
    subgraph "PyTorch Primitives"
        FSDP["torch.distributed.fsdp<br/>fully_shard()"]
        PG["torch.distributed<br/>ProcessGroup"]
        DTENSOR["DTensor"]
    end
    
    CFG --> RECIPE
    CFG --> PDIMS
    PDIMS --> MESH
    MESH --> SUBMESH
    
    RECIPE --> SHARD
    RECIPE --> TP_PREP
    RECIPE --> PARALLELIZE
    RECIPE --> LOAD_SD
    RECIPE --> SAVE_SD
    RECIPE --> OPT_SD
    
    SHARD --> FSDP
    TP_PREP --> DTENSOR
    PARALLELIZE --> DTENSOR
    MESH --> FSDP
    MESH --> DTENSOR
    
    LOAD_SD --> FSDP
    SAVE_SD --> FSDP
    OPT_SD --> FSDP
    
    FSDP --> PG
    DTENSOR --> PG
```

**Diagram: Distributed Training System Components**

This diagram shows how distributed training configuration flows from YAML configs through `ParallelDims` and `DeviceMesh` to PyTorch's distributed primitives (FSDP, DTensor). Recipes like `FullFinetuneRecipeDistributed` [recipes/full_finetune_distributed.py:53]() or `LoRAFinetuneRecipeDistributed` [recipes/lora_finetune_distributed.py:49]() orchestrate model sharding and state management operations.

**Sources:** [recipes/full_finetune_distributed.py:53-151](), [torchtune/training/_distributed.py:62-177]()

---

## Parallelism Configuration with ParallelDims

The `ParallelDims` [torchtune/training/_distributed.py:62]() dataclass is the central configuration object for multi-dimensional parallelism. It defines how GPUs are organized across different parallelism dimensions.

### ParallelDims Fields

```mermaid
classDiagram
    class ParallelDims {
        +int dp_replicate
        +int dp_shard
        +int tp
        +int cp
        +int world_size
        +_validate()
        +build_mesh(device_type) DeviceMesh
        +bool dp_enabled
        +bool tp_enabled
        +bool cp_enabled
        +int min_seq_len_divisor
    }
    
    class Recipe {
        +ParallelDims parallel_dims
        +DeviceMesh world_mesh
        +setup()
    }
    
    class DeviceMesh {
        +ProcessGroup
        +get_local_rank()
        +size()
    }
    
    Recipe --> ParallelDims
    ParallelDims --> DeviceMesh : builds
```

**Diagram: ParallelDims Class Structure**

**Sources:** [torchtune/training/_distributed.py:62-177]()

### Dimension Semantics

| Dimension | Purpose | Default | Config Key |
|-----------|---------|---------|------------|
| `dp_replicate` | Data parallel replication (FSDP NO_SHARD) | 1 | `data_parallel_replicate_dim` |
| `dp_shard` | Data parallel sharding (FSDP FULL_SHARD) | -1 (inferred) | `data_parallel_shard_dim` |
| `tp` | Tensor parallel degree | 1 | `tensor_parallel_dim` |
| `cp` | Context parallel degree | 1 | `context_parallel_dim` |

The constraint `dp_replicate * dp_shard * tp * cp = world_size` must hold. When `dp_shard=-1`, it is automatically inferred [torchtune/training/_distributed.py:83-85]().

**Sources:** [torchtune/training/_distributed.py:62-90]()

---

## Device Mesh Construction

The `DeviceMesh` [torchtune/training/_distributed.py:31]() organizes GPUs into an N-dimensional grid for multi-dimensional parallelism. It creates submeshes for different parallelism types and initializes all required process groups.

```mermaid
graph TB
    subgraph "Example: 8 GPUs with TP=2, CP=2, DP_SHARD=2"
        MESH["DeviceMesh(dims=[2,2,2], names=['dp_shard','cp','tp'])"]
        
        MESH --> DP_MESH["dp submesh<br/>dims: [dp_shard]<br/>flattened"]
        MESH --> TP_MESH["tp submesh<br/>dims: [tp]"]
        MESH --> CP_MESH["cp submesh<br/>dims: [cp]"]
        MESH --> DPCP_MESH["dp_shard_cp submesh<br/>dims: [dp_shard, cp]<br/>flattened"]
    end
    
    subgraph "GPU Layout"
        G0["GPU 0"] --> G1["GPU 1"]
        G1 --> G2["GPU 2"]
        G2 --> G3["GPU 3"]
        G3 --> G4["GPU 4"]
        G4 --> G5["GPU 5"]
        G5 --> G6["GPU 6"]
        G6 --> G7["GPU 7"]
    end
```

**Diagram: Device Mesh Construction**

The `build_mesh()` [torchtune/training/_distributed.py:92]() method creates submeshes for data loading (`dp`), FSDP sharding (`dp_shard_cp`), and other parallelism dimensions. The `dp_shard_cp` submesh is used for FSDP when context parallelism is enabled [torchtune/training/_distributed.py:127-130]().

**Sources:** [torchtune/training/_distributed.py:92-134]()

---

## Distributed Recipes

TorchTune provides specialized recipes for distributed training. These classes implement the `FTRecipeInterface` [torchtune/recipe_interfaces.py:33]() and handle the complexities of multi-GPU orchestration.

### Supported Distributed Recipes

| Recipe Class | Purpose | Primary File |
|--------------|---------|--------------|
| `FullFinetuneRecipeDistributed` | Standard full parameter fine-tuning | [recipes/full_finetune_distributed.py:53]() |
| `LoRAFinetuneRecipeDistributed` | Parameter-efficient fine-tuning with LoRA | [recipes/lora_finetune_distributed.py:49]() |
| `LoRADPORecipeDistributed` | Preference optimization with LoRA | [recipes/lora_dpo_distributed.py:45]() |
| `QATRecipeDistributed` | Quantization-aware full fine-tuning | [recipes/qat_distributed.py:48]() |
| `QATLoRAFinetuneRecipeDistributed` | Combined QAT and LoRA training | [recipes/qat_lora_finetune_distributed.py:51]() |
| `KDRecipeDistributed` | Knowledge Distillation in distributed settings | [recipes/knowledge_distillation_distributed.py:43]() |

### Recipe Features

Distributed recipes typically support:
- **FSDP**: Sharding of parameters, gradients, and optimizer states [recipes/full_finetune_distributed.py:59]().
- **Activation Checkpointing/Offloading**: Memory-saving techniques that recompute or move activations to CPU [recipes/full_finetune_distributed.py:65-82]().
- **Gradient Accumulation**: Simulating larger batch sizes across multiple steps [recipes/full_finetune_distributed.py:91]().
- **Precision**: Full `fp32` and `bf16` training [recipes/full_finetune_distributed.py:84]().

**Sources:** [recipes/full_finetune_distributed.py:53-131](), [recipes/lora_finetune_distributed.py:49-132]()

---

## State Management in Distributed Training

Managing model and optimizer states across multiple GPUs is handled via specialized utilities in `torchtune.training`.

### Loading and Saving

- `load_from_full_model_state_dict`: Converts a full state dict into a sharded state dict compatible with FSDP models [torchtune/training/_distributed.py:336]().
- `gather_cpu_state_dict`: Collects sharded parameters from all ranks into a full state dict on rank 0 for saving [torchtune/training/_distributed.py:447]().
- `get_full_optimizer_state_dict`: Aggregates sharded optimizer states into a single state dict [torchtune/training/_distributed.py:16]().

```mermaid
graph LR
    FULL_SD["Full State Dict<br/>(all parameters on rank 0)"] --> CONVERT["load_from_full_model_state_dict()"]
    META_SD["Model state_dict()<br/>(meta tensors)"] --> CONVERT
    
    CONVERT --> DTYPE["Convert dtypes"]
    DTYPE --> SET_SD["set_model_state_dict()"]
    SET_SD --> SHARDED["Sharded State Dict<br/>(distributed across ranks)"]
```

**Diagram: State Dict Loading Flow**

**Sources:** [torchtune/training/_distributed.py:336-445](), [torchtune/training/__init__.py:12-30]()

---

## Summary

TorchTune's distributed training infrastructure provides:

1. **Multi-dimensional parallelism** via `ParallelDims` [torchtune/training/_distributed.py:62]() and `DeviceMesh` [torchtune/training/_distributed.py:31]().
2. **Flexible FSDP sharding** with CPU offload and custom shard conditions [torchtune/training/_distributed.py:492]().
3. **Tensor parallelism** for splitting layers across GPUs [torchtune/training/_distributed.py:724]().
4. **Context parallelism** for longer sequences [torchtune/training/_distributed.py:835]().
5. **Distributed-aware recipes** that handle initialization and synchronization [recipes/full_finetune_distributed.py:53]().
6. **Unified State Management** for loading and saving consolidated checkpoints [torchtune/training/_distributed.py:336]().

For deep dives into these specific areas, see the child pages on [Parallelism Strategies](#5.1) and [Memory Optimizations](#5.2).

**Sources:** [torchtune/training/_distributed.py:1-1000](), [recipes/full_finetune_distributed.py:1-1000]()

---

# Page: Parallelism Strategies

# Parallelism Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [tests/torchtune/training/test_quantization.py](tests/torchtune/training/test_quantization.py)
- [torchtune/models/llama3/_parallelism.py](torchtune/models/llama3/_parallelism.py)
- [torchtune/models/llama4/_parallelism.py](torchtune/models/llama4/_parallelism.py)
- [torchtune/modules/loss/cross_entropy_loss.py](torchtune/modules/loss/cross_entropy_loss.py)
- [torchtune/modules/loss/loss_types.py](torchtune/modules/loss/loss_types.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)

</details>



This page documents the parallelism strategies available in torchtune for distributed training. torchtune supports multi-dimensional parallelism including Data Parallelism (DP), Tensor Parallelism (TP), and Context Parallelism (CP), which can be combined to scale training across multiple GPUs and nodes.

For information about memory optimizations during distributed training, see [Memory Optimizations](5.2). For checkpoint handling in distributed settings, see [State Management](6.2).

## Overview

torchtune's parallelism system is built around the `ParallelDims` dataclass and PyTorch's distributed primitives. The system supports:

- **Data Parallelism with Replication** (`dp_replicate`): Traditional data parallelism with gradient all-reduce.
- **Data Parallelism with Sharding** (`dp_shard`): FSDP-style parameter sharding via `fully_shard`.
- **Tensor Parallelism** (`tp`): Splitting model layers and activations across devices.
- **Context Parallelism** (`cp`): Sharding sequences along the sequence dimension.
- **N-Dimensional Parallelism**: Arbitrary combinations of the above coordinated via `DeviceMesh`.

Sources: [torchtune/training/_distributed.py:61-177](), [torchtune/training/_distributed.py:661-715]()

## ParallelDims and DeviceMesh

The `ParallelDims` dataclass is the primary interface for configuring parallelism dimensions. It validates that the product of all dimensions equals the world size and automatically infers unspecified dimensions.

```mermaid
classDiagram
    class ParallelDims {
        +int dp_replicate
        +int dp_shard
        +int tp
        +int cp
        +int world_size
        +_validate()
        +build_mesh(device_type)
        +bool cp_enabled
        +bool dp_enabled
        +bool tp_enabled
        +int non_data_parallel_size
        +int min_seq_len_divisor
    }
    
    class DeviceMesh {
        +Size mesh_dim_names
        +ProcessGroup[] process_groups
        +get_group(mesh_dim)
        +_flatten(mesh_dim_name)
    }
    
    ParallelDims --> DeviceMesh : "build_mesh()"
    
    note for ParallelDims "dp_replicate * dp_shard * tp * cp = world_size\nSet dp_shard=-1 for auto-inference"
```

### Mesh Construction

The `build_mesh` method initializes a `torch.distributed.device_mesh.DeviceMesh` and creates flattened submeshes for specific communication patterns:

| Submesh Name | Dimensions Included | Purpose |
| :--- | :--- | :--- |
| `dp` | `dp_replicate`, `dp_shard` | Data loading and global DP synchronization. |
| `dp_shard_cp` | `dp_shard`, `cp` | Combined mesh for sharding and context parallel communication. |
| `dp_cp` | `dp_replicate`, `dp_shard`, `cp` | All dimensions excluding Tensor Parallelism. |

Sources: [torchtune/training/_distributed.py:61-134](), [torchtune/training/_distributed.py:156-177]()

## Data Parallelism (FSDP)

torchtune uses PyTorch's composable FSDP (`fully_shard`) for data parallel sharding. The `shard_model` function applies sharding to a model based on specific conditions.

### `shard_model` Implementation

The sharding process iterates through the model's modules and applies `fully_shard` to modules that meet the `shard_conditions`.

**Key Parameters:**
- `model`: The `nn.Module` to shard.
- `shard_conditions`: A list of callables `(name, module) -> bool`.
- `cpu_offload`: If True, uses `CPUOffloadPolicy`.
- `reshard_after_forward`: If False, uses `ShardingStrategy.SHARD_GRAD_OP` (retains parameters after forward pass).

```python
# Shard conditions typically match transformer layers
def layer_shard_condition(name, module):
    return isinstance(module, TransformerSelfAttentionLayer)

shard_model(
    model=model,
    shard_conditions=[layer_shard_condition],
    dp_mesh=mesh["dp_shard"]
)
```

Sources: [torchtune/training/_distributed.py:661-715](), [torchtune/training/_distributed.py:612-659]()

## Tensor Parallelism (TP)

Tensor Parallelism splits individual layers across devices. In torchtune, this is primarily applied to the `MultiHeadAttention` and `FeedForward` modules.

### `prepare_mha_for_tp`

This function scales the number of heads and embedding dimensions in a model's attention layers to match the local shard size before sharding the weights.

**Requirements:**
- `num_heads` must be divisible by `tp` size.
- `num_kv_heads` must be divisible by `tp` size.
- `embed_dim` must be divisible by `tp` size.

### Parallel Plans

Model families define specific "plans" for TP using `ParallelStyle` classes like `ColwiseParallel`, `RowwiseParallel`, and `SequenceParallel`.

```mermaid
graph LR
    subgraph "Llama 3 TP Plan (Training)"
        TOK["tok_embeddings<br/>RowwiseParallel"]
        NORM["norm<br/>SequenceParallel"]
        ATTN["attn.q_proj<br/>ColwiseParallel"]
        OUT["attn.output_proj<br/>RowwiseParallel"]
        MLP["mlp.w1<br/>ColwiseParallel"]
    end
    
    TOK --> NORM
    NORM --> ATTN
    ATTN --> OUT
    OUT --> MLP
```

Sources: [torchtune/training/_distributed.py:717-779](), [torchtune/models/llama3/_parallelism.py:25-59](), [torchtune/models/llama4/_parallelism.py:26-108]()

## Context Parallelism (CP)

Context Parallelism shards sequences along the sequence dimension, enabling training with context lengths that exceed a single GPU's memory.

### `get_context_parallel_manager`

This function returns a context manager that orchestrates sequence sharding. It:
1. Shards the `tokens` and `labels` tensors along the sequence dimension (dimension 1).
2. Configures the `sdpa_kernel` to use `FLASH_ATTENTION`, `EFFICIENT_ATTENTION`, or `CUDNN_ATTENTION`.
3. Patches the attention mechanism to use ring-attention communication.

**Constraints:**
- Sequence length must be divisible by `2 * tp * cp`.
- CP is currently only supported for text-only models.

Sources: [torchtune/training/_distributed.py:811-887](), [torchtune/training/_distributed.py:162-177]()

## Multi-Dimensional Parallelism Flow

Combining these strategies requires a specific orchestration order:
1. **Initialize Mesh**: Build the multi-dimensional `DeviceMesh`.
2. **Apply TP**: Configure module attributes for TP and apply TP plans.
3. **Apply CP**: Set up the sequence sharding context.
4. **Apply FSDP**: Shard the resulting model across the DP dimension.

```mermaid
graph TD
    START["init_distributed()"] --> MESH["ParallelDims.build_mesh()"]
    MESH --> TP["prepare_mha_for_tp()"]
    TP --> TP_PLAN["Apply Model TP Plan"]
    TP_PLAN --> FSDP["shard_model()"]
    FSDP --> CP_CTX["get_context_parallel_manager()"]
    CP_CTX --> TRAIN["Training Loop"]
```

Sources: [torchtune/training/_distributed.py:92-134](), [torchtune/training/_distributed.py:717-779](), [torchtune/training/_distributed.py:661-715]()

## State Dict Utilities

Managing checkpoints in a distributed environment requires gathering sharded parameters.

- `gather_cpu_state_dict`: Collects sharded parameters from all ranks to Rank 0's CPU memory. [torchtune/training/_distributed.py:486-530]()
- `load_from_full_model_state_dict`: Distributes a full model state dict from Rank 0 to the shards on all other ranks. [torchtune/training/_distributed.py:336-460]()
- `get_full_optimizer_state_dict`: Gathers the optimizer state (e.g., Adam moments) for checkpointing. [torchtune/training/_distributed.py:532-579]()

### Loss Parallelism

For models with large vocabularies, torchtune supports `LinearCrossEntropyLoss` which can parallelize the final projection and loss calculation to save memory. This is enabled via `patch_tp_plan` and `tp_requires_loss_parallel_ctx_manager`.

Sources: [torchtune/modules/loss/cross_entropy_loss.py:19-86](), [torchtune/modules/loss/loss_types.py:39-50]()

---

# Page: Memory Optimizations

# Memory Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [docs/source/recipes/lora_finetune_single_device.rst](docs/source/recipes/lora_finetune_single_device.rst)
- [docs/source/recipes/recipes_overview.rst](docs/source/recipes/recipes_overview.rst)
- [docs/source/tutorials/memory_optimizations.rst](docs/source/tutorials/memory_optimizations.rst)
- [tests/conftest.py](tests/conftest.py)
- [tests/recipes/dev/test_async_grpo_full_finetune_distributed.py](tests/recipes/dev/test_async_grpo_full_finetune_distributed.py)
- [tests/torchtune/modules/loss/test_ce_chunked_output_loss.py](tests/torchtune/modules/loss/test_ce_chunked_output_loss.py)
- [tests/torchtune/modules/loss/test_kd_losses.py](tests/torchtune/modules/loss/test_kd_losses.py)
- [tests/torchtune/modules/test_optim.py](tests/torchtune/modules/test_optim.py)
- [tests/torchtune/rl/test_parameter_server.py](tests/torchtune/rl/test_parameter_server.py)
- [tests/torchtune/training/test_activation_offloading.py](tests/torchtune/training/test_activation_offloading.py)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [tests/torchtune/training/test_precision.py](tests/torchtune/training/test_precision.py)
- [torchtune/modules/loss/__init__.py](torchtune/modules/loss/__init__.py)
- [torchtune/modules/loss/ce_chunked_output_loss.py](torchtune/modules/loss/ce_chunked_output_loss.py)
- [torchtune/modules/loss/kd_losses.py](torchtune/modules/loss/kd_losses.py)
- [torchtune/modules/optim.py](torchtune/modules/optim.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_activation_offloading.py](torchtune/training/_activation_offloading.py)
- [torchtune/training/_compile.py](torchtune/training/_compile.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/_profiler.py](torchtune/training/_profiler.py)
- [torchtune/training/memory.py](torchtune/training/memory.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)
- [torchtune/training/precision.py](torchtune/training/precision.py)
- [torchtune/training/seed.py](torchtune/training/seed.py)
- [torchtune/utils/_device.py](torchtune/utils/_device.py)

</details>



This document covers memory optimization techniques available in torchtune to reduce GPU memory usage during training. For information about distributed training strategies like FSDP and tensor parallelism, see [Parallelism Strategies](#5.1).

## Purpose and Scope

Memory optimizations are critical for training large language models on limited GPU resources. torchtune provides several complementary techniques that can be combined to significantly reduce memory footprint:

- **Activation Checkpointing**: Trade compute for memory by recomputing activations during backward pass.
- **Activation Offloading**: Offload activations to CPU during forward pass.
- **Optimizer in Backward**: Fuse optimizer step into backward pass to eliminate gradient storage.
- **Gradient Accumulation**: Simulate larger batch sizes without additional memory.
- **torch.compile**: Optimize memory access patterns and kernel fusion.
- **Lower Precision Training**: Use `bfloat16` or `float16` to halve memory usage.
- **Lower Precision Optimizers**: Use 8-bit optimizers to reduce optimizer state memory.
- **CPU Offload**: Offload parameters, gradients, and optimizer states to CPU via FSDP.

## Memory Optimization Overview

The following diagram illustrates how different techniques target specific components of the training memory footprint.

**Memory Footprint Components to Optimization Techniques**

```mermaid
graph TB
    subgraph "Memory_Footprint_Components"
        MODEL["Model Parameters"]
        GRADS["Gradients"]
        OPT_STATE["Optimizer State"]
        ACTS["Activations"]
    end
    
    subgraph "Optimization_Techniques"
        AC["Activation Checkpointing<br/>Recompute activations"]
        AO["Activation Offloading<br/>CPU storage"]
        OIB["Optimizer in Backward<br/>No gradient storage"]
        LP["Lower Precision<br/>bf16/fp16"]
        LPO["8-bit Optimizer<br/>Quantized states"]
        CPU_OFF["CPU Offload<br/>FSDP offload"]
    end
    
    MODEL -->|"Reduce precision"| LP
    MODEL -->|"Offload to CPU"| CPU_OFF
    GRADS -->|"Eliminate storage"| OIB
    GRADS -->|"Reduce precision"| LP
    OPT_STATE -->|"Quantize"| LPO
    OPT_STATE -->|"Offload to CPU"| CPU_OFF
    ACTS -->|"Recompute"| AC
    ACTS -->|"Offload to CPU"| AO
```

Sources: [docs/source/tutorials/memory_optimizations.rst:13-26](), [torchtune/training/memory.py:1-10]()

## Activation Checkpointing

Activation checkpointing reduces memory by not storing intermediate activations during the forward pass. Instead, activations are recomputed during the backward pass when needed for gradient computation [docs/source/tutorials/memory_optimizations.rst:71-82]().

### Implementation

torchtune applies activation checkpointing at the transformer layer level using `set_activation_checkpointing` [torchtune/training/memory.py:120-120]().

```mermaid
graph LR
    subgraph "Without_Checkpointing"
        F1["Forward Pass<br/>Store all activations"]
        B1["Backward Pass<br/>Use stored activations"]
        F1 --> B1
    end
    
    subgraph "With_Checkpointing"
        F2["Forward Pass<br/>Store only checkpoints"]
        R2["Backward Pass<br/>Recompute activations"]
        B2["Compute Gradients"]
        F2 --> R2 --> B2
    end
```

**Selective Activation Checkpointing**
torchtune also supports selective activation checkpointing via `apply_selective_activation_checkpointing` [torchtune/training/activations.py:42-42](), which allows users to specify an `ac_mode` (e.g., "full", "selective") and `ac_option` [torchtune/training/__init__.py:42-42]().

Sources: [torchtune/training/memory.py:120-120](), [torchtune/training/activations.py:42-42](), [docs/source/tutorials/memory_optimizations.rst:67-87]()

## Activation Offloading

Activation offloading moves activations to CPU memory during the forward pass and brings them back to GPU during the backward pass. This is implemented via `OffloadActivations` [torchtune/training/_activation_offloading.py:24-24](), a context manager using `torch.autograd.graph.saved_tensors_hooks` [torchtune/training/_activation_offloading.py:15-15]().

### Stream Optimization
The implementation can use a separate CUDA stream (`s1`) to overlap CPU-GPU communication with computation on the default stream (`s0`) [torchtune/training/_activation_offloading.py:93-101]().

**Activation Offloading Data Flow**

```mermaid
sequenceDiagram
    participant GPU_s0 as GPU Computation (s0)
    participant GPU_s1 as GPU Comm Stream (s1)
    participant CPU as CPU RAM
    
    Note over GPU_s0: Forward Pass
    GPU_s0->>GPU_s1: Trigger Offload
    GPU_s1->>CPU: copy_ (async)
    Note over GPU_s0: Continue Compute
    
    Note over GPU_s0: Backward Pass
    CPU->>GPU_s1: copy_ (async)
    GPU_s1->>GPU_s0: Sync Activation
    Note over GPU_s0: Compute Gradients
```

### Configuration Parameters
| Parameter | Default | Description |
|-----------|---------|-------------|
| `use_pin_memory` | `True` | Uses pinned CPU memory for faster transfers [torchtune/training/_activation_offloading.py:68-68](). |
| `use_streams` | `True` | Overlaps communication with computation [torchtune/training/_activation_offloading.py:69-69](). |
| `max_fwd_stash_size`| `5` | Number of activations to keep alive during forward for overlap [torchtune/training/_activation_offloading.py:70-70](). |
| `min_offload_size` | `1024` | Minimum tensor size in bytes to qualify for offloading [torchtune/training/_activation_offloading.py:71-71](). |

Sources: [torchtune/training/_activation_offloading.py:24-112](), [docs/source/tutorials/memory_optimizations.rst:90-114]()

## Optimizer in Backward

Optimizer in Backward fuses the optimizer step into the backward pass. This eliminates the need to store full gradients in memory by performing updates as soon as a parameter's gradient is computed [docs/source/tutorials/memory_optimizations.rst:22-22]().

### Implementation
This is achieved by wrapping the optimizer in `OptimizerInBackwardWrapper` [torchtune/training/memory.py:71-71]() and registering hooks on parameters via `register_optim_in_bwd_hooks` [torchtune/training/memory.py:72-72]().

```mermaid
graph TB
    subgraph "Standard_Training"
        F1["Forward"]
        B1["Backward (Accumulate Grads)"]
        O1["Optimizer Step (Global)"]
        F1 --> B1 --> O1
    end
    
    subgraph "Optimizer_In_Backward"
        F2["Forward"]
        B2["Backward (Hook: Param Grad Computed)"]
        U2["Immediate Param Update"]
        F2 --> B2 --> U2
    end
```

### Restrictions
- **Gradient Accumulation**: Not compatible because gradients are consumed immediately [docs/source/tutorials/memory_optimizations.rst:130-132]().
- **Gradient Clipping**: Not compatible with standard global norm clipping [docs/source/tutorials/memory_optimizations.rst:22-22]().

Sources: [torchtune/training/memory.py:68-72](), [docs/source/tutorials/memory_optimizations.rst:130-136]()

## Gradient Accumulation

Gradient accumulation simulates larger batch sizes by accumulating gradients over multiple micro-batches before updating parameters [docs/source/tutorials/memory_optimizations.rst:117-128]().

### Gradient Scaling
When using accumulation, loss must be scaled to ensure gradients represent the average over the total batch. torchtune provides `scale_grads` [torchtune/training/_grad_scaler.py:31-31]() for this purpose.

```python
# Conceptual logic in recipes
loss = loss / gradient_accumulation_steps
loss.backward()
```

Sources: [docs/source/tutorials/memory_optimizations.rst:117-128](), [torchtune/training/_grad_scaler.py:31-31]()

## torch.compile

`torch.compile` optimizes the compute graph. torchtune provides utilities to compile models and loss functions [torchtune/training/_compile.py:11-11]().

### Per-Layer Compilation
`compile_model` [torchtune/training/_compile.py:24-24]() iterates through model modules and applies `torch.compile` specifically to layers like `TransformerSelfAttentionLayer` or `TransformerCrossAttentionLayer` to reduce initial compilation time [torchtune/training/_compile.py:49-53]().

### Loss Compilation
`compile_loss` [torchtune/training/_compile.py:56-56]() compiles the loss function, checking for an `apply_compile_strategy` method if the loss module implements custom optimization [torchtune/training/_compile.py:70-71]().

Sources: [torchtune/training/_compile.py:24-75](), [torchtune/training/__init__.py:11-11]()

## Precision and Data Types

torchtune supports `fp32`, `bf16`, and `fp16` precisions [torchtune/training/precision.py:18-23]().

### bfloat16 Support
The `verify_bf16_support` [torchtune/training/precision.py:48-48]() function checks hardware compatibility (Compute Capability >= 8 for CUDA, NCCL >= 2.10, etc.) [torchtune/training/precision.py:63-73]().

### NF4 Handling in Distributed
When using QLoRA in distributed settings, torchtune handles `NF4Tensor` [torchtune/training/_distributed.py:39-39](). Distributed state dict operations like `gather_cpu_state_dict` [torchtune/training/_distributed.py:13-13]() must account for quantized weights.

Sources: [torchtune/training/precision.py:18-123](), [torchtune/training/_distributed.py:39-39]()

## Profiler Integration

torchtune integrates with `torch.profiler` via `setup_torch_profiler` [torchtune/training/_profiler.py:178-178]().

### Features
- **Memory Snapshot**: Dumps `memory_snapshot.pickle` if `profile_memory` is enabled [torchtune/training/_profiler.py:115-119]().
- **Trace Handler**: Exports Chrome/Tensorboard traces and event averages [torchtune/training/_profiler.py:56-139]().
- **DummyProfiler**: A no-op drop-in replacement used when profiling is disabled to avoid conditional logic in recipes [torchtune/training/_profiler.py:140-160]().

Sources: [torchtune/training/_profiler.py:56-195](), [torchtune/training/__init__.py:33-41]()

---

# Page: Checkpointing System

# Checkpointing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



The Checkpointing System in torchtune manages the saving and loading of model weights, optimizer states, and training metadata. It provides a unified interface for working with multiple checkpoint formats (HuggingFace, Meta, TorchTune) and supports both synchronous and asynchronous checkpointing for distributed training scenarios.

**Scope**: This document covers checkpoint loading, saving, format conversion, and state management. For details on specific formats, see [Checkpoint Formats](#6.1). For details on state dict handling and resumption, see [State Management](#6.2).

## Core Design Principles

### State-Dict Invariance

torchtune is designed to be "state-dict invariant," meaning:
- **Loading**: Accepts checkpoints from multiple formats without requiring manual conversion.
- **Saving**: Produces checkpoints in the same format as the source checkpoint.

This enables seamless interoperability with the broader ecosystem. Fine-tuned models can be used directly with inference engines and other tools that support the original format.

Sources: [torchtune/training/checkpointing/_checkpointer.py:54-113](), [torchtune/training/checkpointing/_checkpointer.py:66-73]()

### Checkpoint Format Flow

```mermaid
graph TB
    subgraph "Input_Formats"
        HF["HuggingFace_Format<br/>*.safetensors<br/>model.safetensors.index.json"]
        META["Meta_Format<br/>consolidated.*.pth"]
        TUNE["TorchTune_Format<br/>*.bin"]
    end
    
    subgraph "Checkpointer_Entities"
        HF_CKPT["FullModelHFCheckpointer"]
        META_CKPT["FullModelMetaCheckpointer"]
        TUNE_CKPT["FullModelTorchTuneCheckpointer"]
        DIST_CKPT["DistributedCheckpointer"]
    end
    
    subgraph "Internal_Representation"
        TORCHTUNE["TorchTune_State_Dict<br/>{MODEL_KEY: {...}}"]
    end
    
    HF --> HF_CKPT
    META --> META_CKPT
    TUNE --> TUNE_CKPT
    
    HF_CKPT --> TORCHTUNE
    META_CKPT --> TORCHTUNE
    TUNE_CKPT --> TORCHTUNE
    DIST_CKPT --> TORCHTUNE
    
    TORCHTUNE --> HF_CKPT
    TORCHTUNE --> META_CKPT
    TORCHTUNE --> TUNE_CKPT
    TORCHTUNE --> DIST_CKPT
    
    HF_CKPT --> HF
    META_CKPT --> META
    TUNE_CKPT --> TUNE
```

**Diagram: Checkpoint Format Flow**

Each format differs in key naming conventions (e.g., `tok_embeddings.weight` vs `model.embed_tokens.weight`) and weight layout. Converters in `torchtune/models/` handle these transitions.

Sources: [torchtune/training/checkpointing/_checkpointer.py:30-31](), [torchtune/training/checkpointing/_checkpointer.py:66-73]()

## Checkpoint Types

### End-of-Training Checkpoints
Contain only model weights, formatted identically to the source checkpoint. These are used for inference or further training.

Sources: [torchtune/training/checkpointing/_checkpointer.py:75-87]()

### Mid-Training Checkpoints
Include additional state needed to resume training, saved separately to avoid mixing training metadata with model weights.

```yaml
# Model Checkpoint (e.g., model-00001-of-00001.bin)
{
    "key_1": weight_tensor,
    ...
}

# Recipe State (recipe_state.pt)
{
    "optimizer": {...},
    "epochs_run": int,
    "total_epochs": int,
    "max_steps_per_epoch": int,
    "seed": int,
    "dataloader": {...}
}
```

Sources: [torchtune/training/checkpointing/_checkpointer.py:90-112](), [torchtune/training/checkpointing/_utils.py:59-78]()

## Checkpointer Classes

All checkpointers implement the `_CheckpointerInterface` protocol, requiring `load_checkpoint` and `save_checkpoint` methods.

```mermaid
classDiagram
    class _CheckpointerInterface {
        <<Protocol>>
        +load_checkpoint(**kwargs) dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class FullModelHFCheckpointer {
        +load_checkpoint() dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class FullModelMetaCheckpointer {
        +load_checkpoint() dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class FullModelTorchTuneCheckpointer {
        +load_checkpoint() dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    class DistributedCheckpointer {
        +load_checkpoint(state_dict, **kwargs) dict
        +save_checkpoint(state_dict, **kwargs) None
    }
    
    _CheckpointerInterface <|.. FullModelHFCheckpointer
    _CheckpointerInterface <|.. FullModelMetaCheckpointer
    _CheckpointerInterface <|.. FullModelTorchTuneCheckpointer
    _CheckpointerInterface <|.. DistributedCheckpointer
```

**Diagram: Checkpointer Class Hierarchy**

### Primary Checkpointers
- **FullModelHFCheckpointer**: Handles HuggingFace format (`.safetensors` or `.bin`). Reads `model.safetensors.index.json` for sharded weight maps. [torchtune/training/checkpointing/_checkpointer.py:369-411]()
- **FullModelMetaCheckpointer**: Handles Meta's original format (`consolidated.*.pth`). Reads `params.json` for model configuration. [torchtune/training/checkpointing/_checkpointer.py:850-891]()
- **FullModelTorchTuneCheckpointer**: Handles torchtune's native format. No weight conversion required. [torchtune/training/checkpointing/_checkpointer.py:122-162]()
- **DistributedCheckpointer**: Uses PyTorch Distributed Checkpoint (DCP) for sharded and asynchronous saving across multiple ranks. [torchtune/training/checkpointing/_checkpointer.py:1257-1296]()

For details on configuration and weight conversion, see [Checkpoint Formats](#6.1).

## CheckpointClient

The `CheckpointClient` orchestrates checkpoint operations within recipes. It manages the lifecycle of both user-configured checkpointers and the `DistributedCheckpointer` for async operations.

```mermaid
graph LR
    subgraph "Recipe_Layer"
        RECIPE["Recipe_Script<br/>(e.g. full_finetune_distributed)"]
    end
    
    subgraph "CheckpointClient_Entity"
        CLIENT["CheckpointClient"]
        SAVE_ASYNC["_save_checkpoint_async()"]
        SAVE_SYNC["_save_checkpoint_sync()"]
    end
    
    subgraph "Checkpointer_Logic"
        USER_CKPTR["FullModelHFCheckpointer<br/>FullModelMetaCheckpointer<br/>FullModelTorchTuneCheckpointer"]
        DCP_CKPTR["DistributedCheckpointer"]
    end
    
    RECIPE --> CLIENT
    CLIENT --> SAVE_ASYNC
    CLIENT --> SAVE_SYNC
    
    SAVE_ASYNC --> DCP_CKPTR
    SAVE_SYNC --> USER_CKPTR
```

**Diagram: CheckpointClient Orchestration**

**Key Responsibilities**:
- **Async Management**: Routes saves to `DistributedCheckpointer` if `enable_async_checkpointing` is set. [torchtune/training/checkpointing/_checkpoint_client.py:130-154]()
- **Progress Tracking**: Uses `TrainingProgress` to capture `epochs_run`, `steps_run`, and `dataloader_state_dict`. [torchtune/training/checkpointing/_checkpoint_client.py:35-60]()
- **Resumption**: Automatically finds the most recent checkpoint in the output directory if `resume_from_checkpoint` is True. [torchtune/training/checkpointing/_checkpoint_client.py:447-465]()

Sources: [torchtune/training/checkpointing/_checkpoint_client.py:63-99](), [torchtune/training/checkpointing/_checkpoint_client.py:100-128]()

## State Management

### Key Components
State management involves coordinating several distinct data blobs:
- **Model State**: Always stored under the `model` key. [torchtune/training/checkpointing/_utils.py:62]()
- **Optimizer State**: Captured for mid-training resumes. [torchtune/training/checkpointing/_utils.py:63]()
- **Adapter State**: For PEFT/LoRA, adapter weights are extracted via `get_adapter_state_dict` and can be saved independently. [torchtune/modules/peft/_utils.py:115-133]()
- **Recipe State**: Metadata including random `seed`, `epochs_run`, and `total_epochs`. [torchtune/training/checkpointing/_utils.py:59-68]()

### LoRA Handling
During LoRA training, the system can save only adapter weights for efficiency (`save_adapter_weights_only: True`). When merging is required, `get_merged_lora_ckpt` combines LoRA A and B weights back into the base model parameters. [torchtune/modules/peft/_utils.py:193-200]()

For details on distributed gathering and pruning old checkpoints, see [State Management](#6.2).

## File Management Utilities

The system includes several utilities for managing checkpoint files on disk:
- **FormattedCheckpointFiles**: A helper for handling sharded filenames like `model-{}-of-{}.safetensors`. [torchtune/training/checkpointing/_utils.py:131-148]()
- **prune_surplus_checkpoints**: Automatically removes older epoch/step directories to stay within a configured limit. [torchtune/training/checkpointing/_utils.py:709-722]()
- **copy_files**: Ensures essential non-weight files (tokenizer, config, license) are propagated from the source directory to the output directory. [torchtune/training/checkpointing/_utils.py:360-375]()

Sources: [torchtune/training/checkpointing/_utils.py:177-189](), [torchtune/training/checkpointing/_utils.py:44-54]()

---

# Page: Checkpoint Formats

# Checkpoint Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/models/llama2/scripts/compare_attention.py](tests/torchtune/models/llama2/scripts/compare_attention.py)
- [tests/torchtune/models/llama2/scripts/compare_decoder.py](tests/torchtune/models/llama2/scripts/compare_decoder.py)
- [tests/torchtune/models/llama2/scripts/compare_decoder_layer.py](tests/torchtune/models/llama2/scripts/compare_decoder_layer.py)
- [tests/torchtune/models/llama2/scripts/compare_feed_forward.py](tests/torchtune/models/llama2/scripts/compare_feed_forward.py)
- [tests/torchtune/models/llama2/scripts/compare_fused_attention.py](tests/torchtune/models/llama2/scripts/compare_fused_attention.py)
- [tests/torchtune/models/llama2/scripts/compare_lora.py](tests/torchtune/models/llama2/scripts/compare_lora.py)
- [tests/torchtune/models/llama2/scripts/compare_lora_attention.py](tests/torchtune/models/llama2/scripts/compare_lora_attention.py)
- [tests/torchtune/models/llama2/scripts/compare_lora_llama2.py](tests/torchtune/models/llama2/scripts/compare_lora_llama2.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/models/convert_weights.py](torchtune/models/convert_weights.py)
- [torchtune/models/gemma/__init__.py](torchtune/models/gemma/__init__.py)
- [torchtune/models/llama2/_model_utils.py](torchtune/models/llama2/_model_utils.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



This page explains the different checkpoint formats supported by torchtune, how to load and save checkpoints in each format, and how weight conversion between formats works. For information about managing checkpoint state (loading/saving state dicts, distributed checkpointing, async operations), see [State Management](#6.2).

## Overview

torchtune supports three checkpoint formats for model weights:

1. **HuggingFace (HF) Format** - Checkpoints from the HuggingFace Hub, typically using `.safetensors` or `.bin` files.
2. **Meta Format** - Native checkpoint format from Meta's model releases, using `.pt` or `.pth` files.
3. **TorchTune Format** - torchtune's native format for models trained within the library.

All three formats are supported for both loading and saving, with automatic weight conversion handled transparently by the checkpointer classes. torchtune is designed to be **state-dict invariant**, meaning output checkpoints maintain the same format, keys, and file structure as the input checkpoint [torchtune/training/checkpointing/_checkpointer.py:66-73]().

### Code Entity Space: Checkpointing Architecture

The following diagram maps the high-level concepts to specific classes and functions in the codebase.

```mermaid
graph TB
    subgraph "Checkpoint Formats (Natural Language)"
        HF["HuggingFace Format"]
        META["Meta Format"]
        TUNE["TorchTune Format"]
    end
    
    subgraph "Code Entity Space: Checkpointer Classes"
        HF_CKP["FullModelHFCheckpointer"]
        META_CKP["FullModelMetaCheckpointer"]
        TUNE_CKP["FullModelTorchTuneCheckpointer"]
        DCP_CKP["DistributedCheckpointer"]
    end
    
    subgraph "Code Entity Space: Weight Converters"
        M_TO_T["meta_to_tune()"]
        H_TO_T["hf_to_tune()"]
        T_TO_H["tune_to_hf()"]
        T_TO_M["tune_to_meta()"]
        MODEL_ENUM["ModelType Enum"]
    end
    
    HF --> HF_CKP
    META --> META_CKP
    TUNE --> TUNE_CKP
    
    HF_CKP --> H_TO_T
    HF_CKP --> T_TO_H
    META_CKP --> M_TO_T
    META_CKP --> T_TO_M
    
    MODEL_ENUM --> H_TO_T
    MODEL_ENUM --> T_TO_H
```

**Sources:** [torchtune/training/checkpointing/_checkpointer.py:54-120](), [torchtune/training/checkpointing/_utils.py:81-129](), [torchtune/models/convert_weights.py:76-170]()

## HuggingFace Format

### Format Specification

The HuggingFace format is the standard for the open-source LLM ecosystem. It consists of:

- **Model weights**: Stored in `.safetensors` or `.bin` files.
- **Configuration**: `config.json` containing model hyperparameters [torchtune/training/checkpointing/_checkpointer.py:466-472]().
- **Index file**: `model.safetensors.index.json` or `pytorch_model.bin.index.json` for multi-file checkpoints [torchtune/training/checkpointing/_utils.py:36-37]().
- **Tokenizer files**: `tokenizer.model`, `tokenizer_config.json`, etc.

Multi-file checkpoints follow the naming pattern: `model-{idx:05d}-of-{total:05d}.safetensors` [torchtune/training/checkpointing/_utils.py:186-188]().

### Key Naming Convention

HuggingFace checkpoints use a specific key naming pattern defined in the mapping dictionaries [torchtune/models/convert_weights.py:39-53]():
- Token embeddings: `model.embed_tokens.weight`
- Layer format: `model.layers.{layer_idx}.self_attn.{q_proj|k_proj|v_proj|o_proj}.weight`
- Output head: `lm_head.weight`
- MLP: `model.layers.{layer_idx}.mlp.{gate_proj|up_proj|down_proj}.weight`

### FullModelHFCheckpointer Implementation

The `FullModelHFCheckpointer` class handles the lifecycle of HF checkpoints.

```mermaid
sequenceDiagram
    participant Recipe
    participant HF_CKP as FullModelHFCheckpointer
    participant Conv as convert_weights.py
    
    Recipe->>HF_CKP: load_checkpoint()
    HF_CKP->>HF_CKP: _load_weights()
    Note over HF_CKP: Merges shards into single state_dict
    HF_CKP->>Conv: hf_to_tune(merged_sd, heads, dim)
    Conv-->>HF_CKP: Converted state_dict
    HF_CKP-->>Recipe: { "model": converted_sd }
    
    Recipe->>HF_CKP: save_checkpoint(state_dict)
    HF_CKP->>Conv: tune_to_hf(state_dict["model"])
    Conv-->>HF_CKP: HF-formatted state_dict
    HF_CKP->>HF_CKP: _save_weights()
    Note over HF_CKP: Splits into original shards via _weight_map
```

**Sources:** [torchtune/training/checkpointing/_checkpointer.py:548-732](), [torchtune/training/checkpointing/_checkpointer.py:742-840]()

## Meta Format

The Meta format is used for models released directly by Meta (e.g., original Llama-2).

- **Model weights**: `.pt` or `.pth` files.
- **Configuration**: `params.json` containing model hyperparameters.
- **FullModelMetaCheckpointer**: Operates similarly to the HF checkpointer but uses `meta_to_tune` and `tune_to_meta` for conversion [torchtune/models/convert_weights.py:76-119]().

## TorchTune Format

### Format Specification

TorchTune's native format requires no conversion. It uses a single file or simple shards with keys matching the internal model architecture exactly.

- **File naming**: `model-{idx}-of-{num_shards}` [torchtune/training/checkpointing/_utils.py:40]().
- **No conversion**: Weights are loaded directly into the model [torchtune/training/checkpointing/_checkpointer.py:247-249]().

### FullModelTorchTuneCheckpointer

The `FullModelTorchTuneCheckpointer` is the default for resuming torchtune-native training runs [torchtune/training/checkpointing/_checkpointer.py:122](). It supports loading:
1. **Model weights** [torchtune/training/checkpointing/_checkpointer.py:247]().
2. **Adapter weights** (e.g., `adapter_model.pt`) [torchtune/training/checkpointing/_checkpointer.py:251]().
3. **Recipe state** (e.g., `recipe_state.pt` containing optimizer state and epochs run) [torchtune/training/checkpointing/_checkpointer.py:255]().

**Sources:** [torchtune/training/checkpointing/_checkpointer.py:122-367]()

## Weight Conversion Logic

Weight conversion is gated by the `ModelType` enum, which identifies the specific architecture and conversion requirements.

| ModelType | Key Features | Code Reference |
| :--- | :--- | :--- |
| `LLAMA3` | standard permute for RoPE | [torchtune/models/convert_weights.py:162-165]() |
| `PHI3_MINI` | GQA and specific MLP naming | [torchtune/training/checkpointing/_checkpointer.py:617-624]() |
| `QWEN2` | Tied embeddings and specific layer mapping | [torchtune/training/checkpointing/_checkpointer.py:640-659]() |
| `LLAMA3_VISION` | Multimodal encoder/decoder mapping | [torchtune/training/checkpointing/_checkpointer.py:660-681]() |

### The Permute Operation

A critical part of HF conversion for Llama-style models is the RoPE permutation. HF stores query/key weights in a different interleaved format than torchtune. The `_permute` function handles this transformation [torchtune/models/convert_weights.py:152-157]().

**Sources:** [torchtune/training/checkpointing/_utils.py:81-129](), [torchtune/models/convert_weights.py:122-168]()

## Checkpoint Management Utilities

### FormattedCheckpointFiles

To avoid long lists of filenames in YAML configs, `FormattedCheckpointFiles` allows defining a pattern [torchtune/training/checkpointing/_utils.py:131-148]().

```python
# In Config:
# checkpoint_files:
#   filename_format: "model-{}-of-{}.safetensors"
#   max_filename: "00003"

# In Code:
f = FormattedCheckpointFiles(filename_format="model-{}-of-{}.safetensors", max_filename="00003")
files = f.build_checkpoint_filenames()
# Result: ['model-00001-of-00003.safetensors', 'model-00002-of-00003.safetensors', 'model-00003-of-00003.safetensors']
```

**Sources:** [torchtune/training/checkpointing/_utils.py:177-197]()

### Adapter Weight Handling

When training with PEFT, torchtune can extract only the adapter parameters for saving, reducing storage requirements.

- `get_adapter_params`: Returns a dictionary of parameters that belong to the adapter modules [torchtune/modules/peft/_utils.py:39-65]().
- `get_adapter_state_dict`: Filters a full state dict for keys containing "lora" or "magnitude" [torchtune/modules/peft/_utils.py:115-134]().
- `get_merged_lora_ckpt`: Merges LoRA weights back into the base model weights for inference-ready checkpoints [torchtune/modules/peft/_utils.py:193-241]().

**Sources:** [torchtune/modules/peft/_utils.py:39-241]()

## CheckpointClient Integration

The `CheckpointClient` orchestrates the interaction between recipes and checkpointers. It handles the logic for choosing between standard checkpointers and the `DistributedCheckpointer` (DCP) used for asynchronous saving [torchtune/training/checkpointing/_checkpoint_client.py:63-100]().

```mermaid
graph LR
    subgraph "CheckpointClient (torchtune/training/checkpointing/_checkpoint_client.py)"
        CLIENT["CheckpointClient"]
        ASYNC_SAVE["_save_checkpoint_async()"]
        LOAD_BASE["load_base_checkpoint()"]
    end

    subgraph "Checkpointers"
        USER_CKP["_checkpointer (HF/Meta/Tune)"]
        DCP["_dcp_checkpointer (Distributed)"]
    end

    CLIENT --> USER_CKP
    CLIENT --> DCP
    ASYNC_SAVE --> DCP
    LOAD_BASE --> USER_CKP
```

**Sources:** [torchtune/training/checkpointing/_checkpoint_client.py:63-129](), [torchtune/training/checkpointing/_checkpoint_client.py:130-205]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



## Purpose and Scope

This document describes how torchtune manages state dictionaries for models, optimizers, and training metadata during checkpoint save and load operations. State management is responsible for converting between distributed (sharded) and full state representations, handling adapter weights, and managing training progress information.

For information about checkpoint formats and file I/O, see [Checkpoint Formats](#6.1). For distributed training parallelism strategies, see [Parallelism Strategies](#5.1).

## State Dictionary Keys

torchtune uses standardized keys to organize checkpoint state dictionaries. These keys are defined in [`torchtune/training/checkpointing/_utils.py:27-79`]() and exported through [`torchtune/training/checkpointing/__init__.py:14-31`]().

| Key | Constant | Purpose |
|-----|----------|---------|
| `"model"` | `MODEL_KEY` | Model parameters (base weights + adapter weights if present) |
| `"optimizer"` | `OPT_KEY` | Optimizer state (momentum, variance, etc.) |
| `"adapter"` | `ADAPTER_KEY` | Adapter-only weights (LoRA, DoRA parameters) |
| `"adapter_config"` | `ADAPTER_CONFIG` | Adapter configuration metadata (rank, alpha, etc.) |
| `"epochs_run"` | `EPOCHS_KEY` | Number of completed epochs |
| `"total_epochs"` | `TOTAL_EPOCHS_KEY` | Total training epochs planned |
| `"max_steps_per_epoch"` | `MAX_STEPS_KEY` | Maximum steps per epoch |
| `"steps_run"` | `STEPS_KEY` | Number of completed steps (for PPO) |
| `"seed"` | `SEED_KEY` | Random seed for reproducibility |
| `"rng_state"` | `RNG_KEY` | RNG state for correct resumption |
| `"dataloader"` | `DATALOADER_KEY` | Dataloader state for resumption |
| `"val_dataloader"` | `VAL_DATALOADER_KEY` | Validation dataloader state |

**Checkpoint State Dictionary Structure:**

```mermaid
graph TB
    subgraph "Full Checkpoint State Dict"
        ROOT["checkpoint_dict"]
        MODEL["MODEL_KEY: state_dict<br/>Model parameters"]
        OPT["OPT_KEY: state_dict<br/>Optimizer state"]
        ADAPTER["ADAPTER_KEY: state_dict<br/>Adapter weights only"]
        CONFIG["ADAPTER_CONFIG: dict<br/>rank, alpha, etc."]
        PROGRESS["Training Progress<br/>EPOCHS_KEY, SEED_KEY, etc."]
    end
    
    ROOT --> MODEL
    ROOT --> OPT
    ROOT --> ADAPTER
    ROOT --> CONFIG
    ROOT --> PROGRESS
    
    MODEL --> BASE_PARAMS["Base model weights"]
    MODEL --> ADAPTER_PARAMS["Adapter weights<br/>(when merged)"]
    
    ADAPTER --> LORA_A["lora_a.weight"]
    ADAPTER --> LORA_B["lora_b.weight"]
    ADAPTER --> MAGNITUDE["magnitude<br/>(DoRA only)"]
    
    OPT --> PARAM_GROUPS["param_groups"]
    OPT --> STATE["state<br/>per-parameter state"]
    
    STATE --> EXP_AVG["exp_avg<br/>(momentum)"]
    STATE --> EXP_AVG_SQ["exp_avg_sq<br/>(variance)"]
```

**Sources:** [`torchtune/training/checkpointing/_utils.py:27-79`](), [`torchtune/training/checkpointing/__init__.py:14-31`]()

## Model State Management

### CheckpointClient

The `CheckpointClient` is the primary interface for recipes to manage state. It handles the logic for both synchronous (standard) and asynchronous (distributed) checkpointing. It is initialized with a configuration object and optional checkpointer overrides [`torchtune/training/checkpointing/_checkpoint_client.py:63-99`]().

**Key Functions:**
- `_get_checkpointer()`: Instantiates the user-configured checkpointer (e.g., `FullModelHFCheckpointer`) [`torchtune/training/checkpointing/_checkpoint_client.py:100-114`]().
- `_get_dcp_checkpointer()`: Instantiates a `DistributedCheckpointer` for async operations [`torchtune/training/checkpointing/_checkpoint_client.py:116-128`]().

### Distributed Checkpointing

The `DistributedCheckpointer` implements the `_CheckpointerInterface` using PyTorch Distributed Checkpoint (DCP) APIs [`torchtune/training/checkpointing/_checkpointer.py:674-678`](). It is designed for multi-rank environments where state is sharded across devices.

**Functionality:**
- **Loading**: Uses `torch.distributed.checkpoint.load` to restore sharded state into the model and optimizer [`torchtune/training/checkpointing/_checkpointer.py:734-756`]().
- **Saving**: Supports both synchronous and asynchronous saving using `async_save` [`torchtune/training/checkpointing/_checkpointer.py:758-824`]().

### Async Checkpointing

When `enable_async_checkpointing: True` is set in the config, `CheckpointClient` uses `_save_checkpoint_async` [`torchtune/training/checkpointing/_checkpoint_client.py:130-141`](). This allows training to resume immediately while rank 0 handles the I/O in the background.

**Implementation Flow:**
1. Retrieve full state dict (if using FSDP) or local state dict.
2. If LoRA is used, extract adapter weights and optionally merge them [`torchtune/training/checkpointing/_checkpoint_client.py:167-182`]().
3. Call `DistributedCheckpointer.save_checkpoint(..., save_async=True)` [`torchtune/training/checkpointing/_checkpoint_client.py:184-213`]().
4. Prune old checkpoints using `prune_surplus_checkpoints` to manage disk space [`torchtune/training/checkpointing/_checkpoint_client.py:228-231`]().

**Sources:** [`torchtune/training/checkpointing/_checkpoint_client.py:130-238`](), [`torchtune/training/checkpointing/_checkpointer.py:674-824`]()

## Adapter Weight Handling

### Getting Adapter Parameters

The `get_adapter_params()` function extracts only adapter parameters from a model by searching for modules that implement the `AdapterModule` protocol [`torchtune/modules/peft/_utils.py:39-66`]().

```python
def get_adapter_params(model: nn.Module) -> dict[str, nn.Parameter]:
    adapter_params = {}
    for k, v in model.named_modules():
        if hasattr(v, "adapter_params") and callable(v.adapter_params):
            current_adapter_params = v.adapter_params()
            # ... logic to extract parameters ...
    return adapter_params
```

**Sources:** [`torchtune/modules/peft/_utils.py:19-66`]()

### Merging LoRA Weights

The `get_merged_lora_ckpt()` function merges LoRA adapter weights into base model weights. This is critical for state-dict invariance, allowing the output to match the original model format [`torchtune/modules/peft/_utils.py:194-272`]().

**Merging Formula:**
For vanilla LoRA:
`merged_weight = base_weight + (alpha / rank) * lora_b @ lora_a` [`torchtune/modules/peft/_utils.py:245-246`]()

For DoRA (with magnitude):
1. `lora_weight = (alpha / rank) * lora_b @ lora_a`
2. `merged_weight = base_weight + lora_weight`
3. `weight_norm = torch.linalg.norm(merged_weight, dim=1)`
4. `merged_weight *= (magnitude / weight_norm)` [`torchtune/modules/peft/_utils.py:252-258`]()

**Sources:** [`torchtune/modules/peft/_utils.py:193-272`]()

## Recipe State Management

Recipes maintain a `TrainingProgress` object to track the current state of training, which is persisted in `recipe_state.pt` [`torchtune/training/checkpointing/_checkpoint_client.py:35-61`]().

**State Keys used in Recipe State:**
- `epochs_run`: Number of completed epochs [`torchtune/training/checkpointing/_utils.py:60`]().
- `steps_run`: Number of completed steps (used in RLHF recipes like PPO) [`torchtune/training/checkpointing/_utils.py:71`]().
- `max_steps_per_epoch`: Maximum steps per epoch [`torchtune/training/checkpointing/_utils.py:61`]().

**Checkpointer Resumption Logic:**
Checkpointers like `FullModelTorchTuneCheckpointer` use the `should_load_recipe_state` flag to decide whether to load the `recipe_state.pt` file from the `RECIPE_STATE_DIRNAME` directory [`torchtune/training/checkpointing/_checkpointer.py:161-226`]().

```mermaid
graph LR
    subgraph "Recipe Lifecycle"
        INIT["Recipe Setup"]
        LOAD["CheckpointClient.load_base_checkpoint()"]
        RESUME{"resume_from_checkpoint?"}
        TRAIN["Training Loop"]
        SAVE["CheckpointClient.save_checkpoint()"]
    end

    INIT --> LOAD
    LOAD --> RESUME
    RESUME -->|Yes| LOAD_DIST["load_distributed_checkpoint()"]
    RESUME -->|No| TRAIN
    LOAD_DIST --> TRAIN
    TRAIN --> SAVE
    SAVE --> PRUNE["prune_surplus_checkpoints()"]
```

**Sources:** [`torchtune/training/checkpointing/_checkpoint_client.py:35-61`](), [`torchtune/training/checkpointing/_checkpointer.py:122-162`](), [`torchtune/training/checkpointing/_utils.py:41-71`]()

## Checkpoint Utilities

### Pruning Surplus Checkpoints

To prevent disk overflow, torchtune provides `prune_surplus_checkpoints`. This function scans the output directory and removes older epoch/step directories, keeping only a specified number of recent checkpoints [`torchtune/training/checkpointing/_utils.py:421-460`]().

### Formatted Checkpoint Files

The `FormattedCheckpointFiles` class provides a structured way to handle sharded checkpoint filenames (e.g., `model-00001-of-00004.safetensors`). It validates the format string and builds the full list of required files [`torchtune/training/checkpointing/_utils.py:131-190`]().

**Sources:** [`torchtune/training/checkpointing/_utils.py:131-190`](), [`torchtune/training/checkpointing/_utils.py:421-460`]()

## Key State Management Entities

| Class/Function | File Path | Role |
|----------------|-----------|------|
| `CheckpointClient` | [`torchtune/training/checkpointing/_checkpoint_client.py:63`]() | Main recipe interface for state ops |
| `DistributedCheckpointer` | [`torchtune/training/checkpointing/_checkpointer.py:674`]() | DCP-based state saving/loading |
| `TrainingProgress` | [`torchtune/training/checkpointing/_checkpoint_client.py:35`]() | Dataclass for recipe metadata |
| `get_merged_lora_ckpt` | [`torchtune/modules/peft/_utils.py:194`]() | Merges adapter state into base state |
| `prune_surplus_checkpoints` | [`torchtune/training/checkpointing/_utils.py:421`]() | Deletes old checkpoint directories |
| `get_adapter_params` | [`torchtune/modules/peft/_utils.py:39`]() | Extracts trainable adapter parameters |

**Sources:** [`torchtune/training/checkpointing/_checkpoint_client.py`](), [`torchtune/training/checkpointing/_checkpointer.py`](), [`torchtune/modules/peft/_utils.py`](), [`torchtune/training/checkpointing/_utils.py`]()

---

# Page: Evaluation and Inference

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/eleuther_evaluation.yaml](recipes/configs/eleuther_evaluation.yaml)
- [recipes/configs/generation.yaml](recipes/configs/generation.yaml)
- [recipes/configs/llama3_1/8B_qat_full.yaml](recipes/configs/llama3_1/8B_qat_full.yaml)
- [recipes/configs/llama3_2/3B_qat_full.yaml](recipes/configs/llama3_2/3B_qat_full.yaml)
- [recipes/configs/quantization.yaml](recipes/configs/quantization.yaml)
- [recipes/eleuther_eval.py](recipes/eleuther_eval.py)
- [recipes/generate.py](recipes/generate.py)
- [recipes/quantize.py](recipes/quantize.py)
- [torchtune/models/llama3/__init__.py](torchtune/models/llama3/__init__.py)

</details>



This page documents how to evaluate trained models and perform inference in TorchTune. After fine-tuning a model using one of the training recipes (see [Training Recipes](#4)), you can assess its performance using structured benchmarks, generate text, and optimize it for faster inference through quantization.

**Related Pages:**
- For training models, see [Training Recipes](#4)
- For checkpoint management, see [Checkpointing System](#6)
- For working with datasets during training, see [Data and Datasets](#8)

**Scope:** This page covers the three main post-training workflows: (1) evaluating models on benchmark tasks via EleutherAI's evaluation harness, (2) generating text with trained models, and (3) quantizing models to reduce memory and increase inference speed.

---

## System Architecture

TorchTune provides three dedicated recipes for post-training workflows, each designed to work with checkpoints from any training recipe.

```mermaid
graph TB
    subgraph "Training Output"
        CKPT["Trained Checkpoint<br/>(HF/Meta/TorchTune format)"]
    end
    
    subgraph "Post-Training Recipes"
        EVAL["EleutherEvalRecipe<br/>recipes/eleuther_eval.py"]
        GEN["InferenceRecipe<br/>recipes/generate.py"]
        QUANT["QuantizationRecipe<br/>recipes/quantize.py"]
    end
    
    subgraph "Evaluation Harness"
        WRAPPER_LLM["_LLMEvalWrapper<br/>Adapts TransformerDecoder"]
        WRAPPER_VLM["_VLMEvalWrapper<br/>Adapts DeepFusionModel"]
        HARNESS["lm_eval.evaluator.evaluate<br/>EleutherAI harness"]
    end
    
    subgraph "Generation System"
        CONVERT["convert_prompt_to_tokens<br/>Message formatting"]
        CACHE["local_kv_cache<br/>Setup KV cache"]
        GENERATE["generation.generate<br/>Autoregressive sampling"]
    end
    
    subgraph "Quantization System"
        PTQ["Post-Training Quantization<br/>Int8DynActInt4WeightQuantizer"]
        QAT_CONVERT["QAT Conversion<br/>Int8DynActInt4WeightQATQuantizer"]
        SAVE["Save quantized checkpoint<br/>FullModelTorchTuneCheckpointer"]
    end
    
    subgraph "Output"
        METRICS["Evaluation Metrics<br/>make_table results"]
        TEXT["Generated Text<br/>Decoded tokens"]
        QUANT_MODEL["Quantized Checkpoint<br/>.ckpt file"]
    end
    
    CKPT --> EVAL
    CKPT --> GEN
    CKPT --> QUANT
    
    EVAL --> WRAPPER_LLM
    EVAL --> WRAPPER_VLM
    WRAPPER_LLM --> HARNESS
    WRAPPER_VLM --> HARNESS
    HARNESS --> METRICS
    
    GEN --> CONVERT
    CONVERT --> CACHE
    CACHE --> GENERATE
    GENERATE --> TEXT
    
    QUANT --> PTQ
    QUANT --> QAT_CONVERT
    PTQ --> SAVE
    QAT_CONVERT --> SAVE
    SAVE --> QUANT_MODEL
```

**Diagram: Post-Training Recipe Architecture**

Each recipe follows a common pattern:
1. Load checkpoint using a `Checkpointer` (see [Checkpointing System](#6))
2. Instantiate the model with appropriate dtype
3. Execute the specific workflow (evaluate, generate, or quantize)
4. Output results or save artifacts

**Sources:** [recipes/eleuther_eval.py:445-593](), [recipes/generate.py:22-209](), [recipes/quantize.py:22-132]()

---

## Model Evaluation

The `EleutherEvalRecipe` integrates TorchTune models with the [EleutherAI evaluation harness](https://github.com/EleutherAI/lm-evaluation-harness) to run standardized benchmark tasks. For deep details on evaluation tasks and interpreting results, see [Model Evaluation](#7.1).

### Recipe Structure

```mermaid
graph LR
    subgraph "EleutherEvalRecipe"
        INIT["__init__<br/>Setup device, dtype, seed"]
        SETUP["setup<br/>Load model and tokenizer"]
        EVALUATE["evaluate<br/>Run harness tasks"]
    end
    
    subgraph "Model Loading"
        CKPTR["config.instantiate(cfg.checkpointer)"]
        MODEL["config.instantiate(cfg.model)"]
        QUANTIZE{"quantization_mode?"}
        LOAD["load_state_dict"]
    end
    
    subgraph "Evaluation Execution"
        WRAPPER{"Model type?"}
        LLM["_LLMEvalWrapper"]
        VLM["_VLMEvalWrapper"]
        TASKS["get_task_dict<br/>TaskManager"]
        RUN["lm_eval.evaluator.evaluate"]
        TABLE["make_table<br/>Format results"]
    end
    
    INIT --> SETUP
    SETUP --> CKPTR
    CKPTR --> MODEL
    MODEL --> QUANTIZE
    QUANTIZE -->|"Yes"| LOAD
    QUANTIZE -->|"No"| LOAD
    SETUP --> EVALUATE
    
    EVALUATE --> WRAPPER
    WRAPPER -->|"TransformerDecoder"| LLM
    WRAPPER -->|"DeepFusionModel"| VLM
    LLM --> TASKS
    VLM --> TASKS
    TASKS --> RUN
    RUN --> TABLE
```

**Diagram: EleutherEvalRecipe Workflow**

**Sources:** [recipes/eleuther_eval.py:445-593]()

### Wrapper Classes

TorchTune provides two wrapper classes to adapt its models to the EleutherAI harness interface:

#### _LLMEvalWrapper
Adapts text-only `TransformerDecoder` models for evaluation. It implements the `HFLM` interface required by the harness, handling tokenization via `tok_encode` [recipes/eleuther_eval.py:353-363]() and batching with left padding [recipes/eleuther_eval.py:365-382]().

#### _VLMEvalWrapper
Adapts vision-language `DeepFusionModel` models for multimodal evaluation. It handles RGB conversion [recipes/eleuther_eval.py:170-174](), multimodal message construction using `format_content_with_images` [recipes/eleuther_eval.py:178-181](), and specialized generation with encoder masks [recipes/eleuther_eval.py:208-281]().

**Sources:** [recipes/eleuther_eval.py:43-282](), [recipes/eleuther_eval.py:284-443]()

---

## Text Generation

The `InferenceRecipe` handles autoregressive text generation from trained models. For details on prompt formatting, KV-cache usage, and sampling parameters, see [Text Generation](#7.2).

### Key Components

- **Prompt Formatting:** The `convert_prompt_to_tokens` method [recipes/generate.py:102-120]() transforms dictionary-based prompts into tokenized sequences using `Message` objects.
- **KV Cache:** Efficient generation is enabled via `model.setup_caches` [recipes/generate.py:134-138](), which initializes the cache on the target device with a size based on `max_new_tokens`.
- **Optimization:** For quantized models, the recipe utilizes `torch.compile` on the `generate_next_token` function [recipes/generate.py:144-146]() to improve performance.

**Sources:** [recipes/generate.py:102-120](), [recipes/generate.py:132-138](), [recipes/generate.py:142-159]()

---

## Quantization

The `QuantizationRecipe` applies post-training quantization (PTQ) or converts QAT checkpoints to reduce model size. For details on `Int8DynActInt4WeightQuantizer` and the 8da4w mode, see [Quantization](#7.3).

### Quantization Modes

- **Post-Training Quantization (PTQ):** Uses `Int8DynActInt4WeightQuantizer` [recipes/quantize.py:29-30]() with a configurable `groupsize` to quantize weights to 4 bits and activations to 8 bits.
- **QAT Conversion:** Uses `Int8DynActInt4WeightQATQuantizer` [recipes/quantize.py:38-39]() to convert checkpoints trained with quantization-aware training. This involves a `prepare()` step before loading weights [recipes/quantize.py:78]() and a `convert()` step after [recipes/quantize.py:92]().

**Sources:** [recipes/quantize.py:22-46](), [recipes/quantize.py:77-95]()

### Configuration Example

A typical quantization config specifies the model, checkpointer, and the `quantizer` component:

```yaml
# recipes/configs/quantization.yaml
quantizer:
  _component_: torchtune.training.quantization.Int8DynActInt4WeightQuantizer
  groupsize: 256
```

**Sources:** [recipes/configs/quantization.yaml:28-31]()

---

## Integration with Training

These recipes integrate seamlessly with the training workflow by consuming the checkpoints produced by training recipes.

```mermaid
graph LR
    subgraph "Training Phase"
        TRAIN["Training Recipe<br/>full_finetune_*<br/>lora_finetune_*<br/>qat_*"]
        TRAIN_OUT["Checkpoint<br/>epoch_N/"]
    end
    
    subgraph "Post-Training Phase"
        EVAL["EleutherEvalRecipe<br/>Benchmark performance"]
        GEN["InferenceRecipe<br/>Interactive testing"]
        QUANT["QuantizationRecipe<br/>Compress model"]
    end
    
    TRAIN --> TRAIN_OUT
    TRAIN_OUT --> EVAL
    TRAIN_OUT --> GEN
    TRAIN_OUT --> QUANT
```

**Diagram: Post-Training Integration**

**Sources:** [recipes/configs/eleuther_evaluation.yaml:12-21](), [recipes/configs/generation.yaml:17-25](), [recipes/configs/quantization.yaml:13-22]()

---

## Best Practices

### Evaluation
- **Task Selection:** Choose tasks like `truthfulqa_mc2` or `hellaswag` for general LLM benchmarks [recipes/configs/eleuther_evaluation.yaml:35]().
- **KV Cache:** Always enable `enable_kv_cache: True` for efficient evaluation generation [recipes/configs/eleuther_evaluation.yaml:39]().

### Generation
- **Sampling:** Adjust `temperature` (e.g., 0.6) and `top_k` (e.g., 300) to balance creativity and coherence [recipes/configs/generation.yaml:44-45]().
- **Quantized Inference:** Use `torch.compile` via the `InferenceRecipe` to recover speed lost during quantization [recipes/generate.py:144-146]().

### Quantization
- **Group Size:** A smaller `groupsize` (e.g., 32) provides higher accuracy but higher memory overhead compared to larger sizes like 256 [recipes/quantize.py:34-35]().
- **Checkpointers:** Quantization currently requires `FullModelTorchTuneCheckpointer` for saving and loading quantized states [recipes/generate.py:51-56]().

**Sources:** [recipes/configs/eleuther_evaluation.yaml:35-39](), [recipes/configs/generation.yaml:44-45](), [recipes/quantize.py:32-35](), [recipes/generate.py:51-56]()

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_docs.yaml](.github/workflows/build_docs.yaml)
- [.github/workflows/gpu_test.yaml](.github/workflows/gpu_test.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/regression_test.yaml](.github/workflows/regression_test.yaml)
- [.github/workflows/rl_test.yaml](.github/workflows/rl_test.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [recipes/configs/eleuther_evaluation.yaml](recipes/configs/eleuther_evaluation.yaml)
- [recipes/configs/generation.yaml](recipes/configs/generation.yaml)
- [recipes/configs/llama3_1/8B_qat_full.yaml](recipes/configs/llama3_1/8B_qat_full.yaml)
- [recipes/configs/llama3_2/3B_qat_full.yaml](recipes/configs/llama3_2/3B_qat_full.yaml)
- [recipes/configs/quantization.yaml](recipes/configs/quantization.yaml)
- [recipes/eleuther_eval.py](recipes/eleuther_eval.py)
- [recipes/generate.py](recipes/generate.py)
- [recipes/quantize.py](recipes/quantize.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/recipes/test_eleuther_eval.py](tests/recipes/test_eleuther_eval.py)
- [torchtune/models/llama3/__init__.py](torchtune/models/llama3/__init__.py)

</details>



## Purpose and Scope

This document describes the model evaluation system in torchtune, which enables assessment of trained models on standard benchmark tasks using the EleutherAI evaluation harness. The evaluation system supports both text-only decoder models and vision-language models (VLMs), with optional quantization support.

For information about text generation and inference, see [Text Generation](7.2). For information about model quantization, see [Quantization](7.3).

---

## Architecture Overview

The evaluation system integrates torchtune models with the EleutherAI `lm-evaluation-harness` library by providing adapter classes that wrap torchtune models to conform to the harness's expected interface. This enables evaluation on a wide range of standard benchmarks without modifying model code.

### System Components and Code Entities

The following diagram bridges the conceptual evaluation flow with specific code entities in the `torchtune` repository.

```mermaid
graph TB
    subgraph "User Interface & Config"
        CLI["tune run eleuther_eval"]
        CONFIG["eleuther_evaluation.yaml"]
    end
    
    subgraph "Evaluation Recipe Space"
        RECIPE["EleutherEvalRecipe<br/>recipes/eleuther_eval.py"]
        SETUP["setup()<br/>[line 489]"]
        EVALUATE["evaluate()<br/>[line 559]"]
    end
    
    subgraph "Model Wrapper Space"
        LLM_WRAP["_LLMEvalWrapper<br/>[line 284]"]
        VLM_WRAP["_VLMEvalWrapper<br/>[line 43]"]
    end
    
    subgraph "External Integration"
        LM_EVAL["lm_eval.evaluator.evaluate<br/>[line 16]"]
        HF_LM["lm_eval.models.huggingface.HFLM"]
        HF_VLM["lm_eval.models.hf_vlms.HFMultimodalLM"]
    end
    
    subgraph "Core Components"
        MODEL["TransformerDecoder<br/>DeepFusionModel"]
        TOK["ModelTokenizer<br/>Transform"]
        CKPT["FullModelTorchTuneCheckpointer<br/>FullModelHFCheckpointer"]
    end
    
    CLI --> CONFIG
    CONFIG --> RECIPE
    RECIPE --> SETUP
    SETUP --> CKPT
    SETUP --> MODEL
    SETUP --> TOK
    
    RECIPE --> EVALUATE
    EVALUATE --> LM_EVAL
    
    LLM_WRAP --"inherits"--> HF_LM
    VLM_WRAP --"inherits"--> HF_VLM
    
    LM_EVAL --> LLM_WRAP
    LM_EVAL --> VLM_WRAP
    
    LLM_WRAP --> MODEL
    VLM_WRAP --> MODEL
```

**Sources:** [recipes/eleuther_eval.py:16-558](), [recipes/configs/eleuther_evaluation.yaml:1-43]()

---

## EleutherEvalRecipe Class

The `EleutherEvalRecipe` class implements the `EvalRecipeInterface` and orchestrates the evaluation workflow. It is designed to be run via the `tune run` CLI.

### Initialization and Version Requirements

The recipe enforces strict versioning for the EleutherAI harness to ensure compatibility with torchtune's internal wrappers.

| Requirement | Value / Logic |
|-----------|-------------|
| **Library** | `lm-eval` |
| **Supported Versions** | `0.4.5` to `0.4.8` |
| **Installation** | `pip install lm-eval==0.4.8` |

**Sources:** [recipes/eleuther_eval.py:467-471](), [.github/workflows/gpu_test.yaml:54-54]()

### Setup Process

The `setup` method prepares the model for evaluation by handling checkpoint loading and optional quantization.

1. **Instantiate quantizer**: Uses `config.instantiate(cfg.quantizer)` [recipes/eleuther_eval.py:491]().
2. **Checkpointer validation**: If quantization is enabled, it requires `FullModelTorchTuneCheckpointer` [recipes/eleuther_eval.py:503-507]().
3. **Model Initialization**: Instantiates the model (e.g., `torchtune.models.llama3.llama3_8b`) on the target device [recipes/eleuther_eval.py:498-499]().
4. **Quantization**: Applies PTQ (Post-Training Quantization) via `quantizer.quantize(model)` [recipes/eleuther_eval.py:515](). QAT (Quantization-Aware Training) quantizers are explicitly rejected here [recipes/eleuther_eval.py:508-513]().
5. **Wrapper Creation**: Logic branches based on whether the model is a text-only `TransformerDecoder` or a multimodal `DeepFusionModel` [recipes/eleuther_eval.py:540-558]().

**Sources:** [recipes/eleuther_eval.py:489-558](), [tests/recipes/test_eleuther_eval.py:177-182]()

---

## Model Wrapper Implementation

The wrappers translate between torchtune's native API and the expectations of the `lm-evaluation-harness`.

### _LLMEvalWrapper (Text Models)

This wrapper handles standard decoder-only models. It uses `left_pad_sequence` for batching, as evaluation tasks typically require inputs to be aligned at the end of the sequence [recipes/eleuther_eval.py:371-375]().

**Key Functions:**
- `tok_encode`: Encodes text without BOS/EOS tokens by default to match standard harness behavior [recipes/eleuther_eval.py:353-363]().
- `_model_generate`: Implements greedy decoding. It pads batches to the full `batch_size` to maintain static shapes for KV cache optimization [recipes/eleuther_eval.py:410-435]().

**Sources:** [recipes/eleuther_eval.py:284-442]()

### _VLMEvalWrapper (Multimodal Models)

The `_VLMEvalWrapper` enables evaluation of Vision-Language Models (VLMs) like Llama 3.2 Vision on tasks such as `MMMU`.

```mermaid
sequenceDiagram
    participant Harness as lm-eval Harness
    participant Wrap as _VLMEvalWrapper
    participant Trans as Transform/Tokenizer
    participant Model as DeepFusionModel
    
    Harness->>Wrap: tok_batch_multimodal_encode(texts, images)
    Wrap->>Trans: format_content_with_images()
    Wrap->>Trans: model_transform(messages)
    Wrap->>Wrap: padded_collate_tiled_images_and_mask()
    Wrap-->>Harness: Padded Batch (tokens, images, masks)
    
    Harness->>Wrap: _model_multimodal_generate(batch)
    Wrap->>Model: setup_caches(batch_size, max_seq_len)
    Wrap->>Model: generate(batch)
    Model-->>Wrap: Generated Tokens
    Wrap-->>Harness: Result
```

**Key Multimodal Details:**
- **Image Handling**: Converts all input images to `RGB` mode before processing [recipes/eleuther_eval.py:170-174]().
- **Tiling Support**: Uses `padded_collate_tiled_images_and_mask` to handle high-resolution image tiling required by models like Llama 3.2 Vision [recipes/eleuther_eval.py:189-194]().
- **KV Cache**: Defaulted to `True` for multimodal generation to ensure performance [recipes/eleuther_eval.py:85-86]().

**Sources:** [recipes/eleuther_eval.py:43-282](), [recipes/eleuther_eval.py:189-194]()

---

## Configuration and Usage

Evaluation is driven by YAML configs, typically found in `recipes/configs/eleuther_evaluation.yaml`.

### Example Config Structure

```yaml
# Model and Checkpointer
model:
  _component_: torchtune.models.llama2.llama2_7b
checkpointer:
  _component_: torchtune.training.FullModelHFCheckpointer
  checkpoint_dir: /tmp/Llama-2-7b-hf
  model_type: LLAMA2

# Evaluation Tasks
tasks: ["truthfulqa_mc2"]
limit: null # Run all samples
batch_size: 8
dtype: bf16
device: cuda
```

**Sources:** [recipes/configs/eleuther_evaluation.yaml:1-43]()

### Interpreting Results

The recipe uses `lm_eval.utils.make_table` to output a formatted ASCII table of results to the logs. For tasks like `truthfulqa`, it typically reports metrics like `acc` (accuracy) or `acc_norm`.

| Task | Metric | Expected (Example) |
|------|--------|-------------------|
| `truthfulqa_gen` | `acc` | ~0.18 |
| `truthfulqa_mc2` | `acc` | ~0.30 |

**Sources:** [recipes/eleuther_eval.py:20](), [tests/recipes/test_eleuther_eval.py:51-56]()

---

## Evaluation Workflow Summary

1. **CLI Trigger**: User runs `tune run eleuther_eval --config <config_name>`.
2. **Environment Setup**: Recipe verifies `lm-eval` version and sets global seeds (default `1234` to match EleutherAI defaults) [recipes/eleuther_eval.py:467-488]().
3. **Model Loading**: Checkpointer loads weights; optional `torchao` quantization is applied [recipes/eleuther_eval.py:491-526]().
4. **Harness Execution**: The `lm_eval.evaluator.evaluate` function is called, passing the torchtune wrapper [recipes/eleuther_eval.py:570-578]().
5. **Metric Logging**: Results are captured and logged via the torchtune `MetricLoggerInterface` [recipes/eleuther_eval.py:580-583]().

**Sources:** [recipes/eleuther_eval.py:463-596]()

---

# Page: Text Generation

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_generation.rst](docs/source/api_ref_generation.rst)
- [recipes/configs/eleuther_evaluation.yaml](recipes/configs/eleuther_evaluation.yaml)
- [recipes/configs/generation.yaml](recipes/configs/generation.yaml)
- [recipes/configs/llama3/70B_generation_distributed.yaml](recipes/configs/llama3/70B_generation_distributed.yaml)
- [recipes/configs/llama3_1/70B_generation_distributed.yaml](recipes/configs/llama3_1/70B_generation_distributed.yaml)
- [recipes/configs/llama3_1/8B_qat_full.yaml](recipes/configs/llama3_1/8B_qat_full.yaml)
- [recipes/configs/llama3_2/3B_qat_full.yaml](recipes/configs/llama3_2/3B_qat_full.yaml)
- [recipes/configs/llama3_2_vision/11B_generation_v2.yaml](recipes/configs/llama3_2_vision/11B_generation_v2.yaml)
- [recipes/configs/llama3_3/70B_generation_distributed.yaml](recipes/configs/llama3_3/70B_generation_distributed.yaml)
- [recipes/configs/quantization.yaml](recipes/configs/quantization.yaml)
- [recipes/dev/generate_v2.py](recipes/dev/generate_v2.py)
- [recipes/dev/generate_v2_distributed.py](recipes/dev/generate_v2_distributed.py)
- [recipes/eleuther_eval.py](recipes/eleuther_eval.py)
- [recipes/generate.py](recipes/generate.py)
- [recipes/quantize.py](recipes/quantize.py)
- [tests/torchtune/generation/test_generation.py](tests/torchtune/generation/test_generation.py)
- [tests/torchtune/modules/test_attention.py](tests/torchtune/modules/test_attention.py)
- [tests/torchtune/modules/test_kv_cache.py](tests/torchtune/modules/test_kv_cache.py)
- [tests/torchtune/modules/test_transformer_decoder.py](tests/torchtune/modules/test_transformer_decoder.py)
- [torchtune/generation/__init__.py](torchtune/generation/__init__.py)
- [torchtune/generation/_generation.py](torchtune/generation/_generation.py)
- [torchtune/models/gemma2/_attention.py](torchtune/models/gemma2/_attention.py)
- [torchtune/models/llama3/__init__.py](torchtune/models/llama3/__init__.py)
- [torchtune/modules/attention.py](torchtune/modules/attention.py)
- [torchtune/modules/kv_cache.py](torchtune/modules/kv_cache.py)
- [torchtune/modules/transformer.py](torchtune/modules/transformer.py)

</details>



This document explains how to perform text generation (inference) using trained models in torchtune. Text generation is the process of producing new tokens autoregressively from a prompt using a trained language model. For information about training models, see [Training Recipes](#4). For model evaluation on benchmarks, see [Model Evaluation](#7.1). For post-training quantization, see [Quantization](#7.3).

## Overview

Text generation in torchtune is primarily handled by the `InferenceRecipe` class, which orchestrates:
- Loading trained model checkpoints (with optional quantization).
- Converting prompts into tokenized format using chat templates.
- Generating tokens autoregressively with KV-caching for efficiency.
- Measuring generation performance (tokens/sec, bandwidth, memory).

The generation process uses the `generate` and `generate_next_token` APIs from `torchtune.generation`, which implement autoregressive decoding with support for temperature scaling and top-k sampling.

**Sources:** [recipes/generate.py:22-35](), [torchtune/generation/_generation.py:72-112]()

## InferenceRecipe Workflow

The following diagram shows the complete workflow of the `InferenceRecipe`:

```mermaid
graph TD
    Config["generation.yaml<br/>Configuration File"] --> Init["InferenceRecipe.__init__<br/>Initialize device, dtype, quantizer"]
    Init --> Setup["InferenceRecipe.setup<br/>Load checkpoint & model"]
    Setup --> LoadCkpt["checkpointer.load_checkpoint<br/>Load model weights"]
    Setup --> Quantize{Quantization<br/>Enabled?}
    Quantize -->|Yes| ApplyQuant["_quantizer.quantize(model)<br/>Apply quantization"]
    Quantize -->|No| ModelReady["Model Ready"]
    ApplyQuant --> ModelReady
    ModelReady --> Generate["InferenceRecipe.generate<br/>Main generation loop"]
    Generate --> ConvertPrompt["convert_prompt_to_tokens<br/>Format prompt as Messages"]
    ConvertPrompt --> SetupCache["_model.setup_caches<br/>Initialize KV cache"]
    SetupCache --> Warmup{Quantized<br/>Model?}
    Warmup -->|Yes| CompileWarmup["torch.compile warmup run<br/>2 token generation"]
    Warmup -->|No| MainGen["generation.generate<br/>Autoregressive generation"]
    CompileWarmup --> ResetCache["_model.reset_caches<br/>Clear cache"]
    ResetCache --> MainGen
    MainGen --> Decode["_tokenizer.decode<br/>Convert tokens to text"]
    Decode --> Metrics["Log Performance Metrics<br/>tokens/sec, bandwidth, memory"]
```

**Sources:** [recipes/generate.py:37-196](), [recipes/configs/generation.yaml:1-50]()

## Key Components

### InferenceRecipe Class

The `InferenceRecipe` class is defined in [recipes/generate.py:22-197]() and provides three main methods:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__` | Initialize recipe parameters | Set device, dtype, quantizer, seed |
| `setup` | Load model and tokenizer | Load checkpoint, apply quantization, instantiate tokenizer |
| `generate` | Perform text generation | Format prompt, setup caches, generate tokens, measure performance |

The `__init__` method initializes basic configuration:

```python
self._device = utils.get_device(device=cfg.device)
self._dtype = training.get_dtype(dtype=cfg.dtype, device=self._device)
self._quantizer = config.instantiate(cfg.quantizer)
self._quantization_mode = training.get_quantizer_mode(self._quantizer)
```

**Sources:** [recipes/generate.py:37-45]()

### Model Setup

The `_setup_model` method [recipes/generate.py:77-100]() handles model instantiation and checkpoint loading:

1. Instantiate model with `config.instantiate(model_cfg)` within `training.set_default_dtype` context.
2. If quantization is enabled:
   - Apply quantization via `self._quantizer.quantize(model)`.
   - Move model to device and dtype.
   - Load state dict with `assign=True` for quantized tensors [recipes/generate.py:90]().
3. If no quantization:
   - Load state dict directly via `model.load_state_dict(model_state_dict)`.

**Sources:** [recipes/generate.py:77-100]()

### Prompt Formatting

The `convert_prompt_to_tokens` method [recipes/generate.py:102-120]() converts raw text prompts into tokenized format using `Message` objects:

```mermaid
graph LR
    PromptDict["Prompt Dict<br/>{system: str, user: str}"] --> BuildMessages["Build Messages List"]
    BuildMessages --> SysMsg["Message(role='system', content=...)"]
    BuildMessages --> UserMsg["Message(role='user', content=...)"]
    BuildMessages --> AssistMsg["Message(role='assistant', content='')"]
    SysMsg --> Tokenize["_tokenizer({'messages': messages})<br/>Apply chat template"]
    UserMsg --> Tokenize
    AssistMsg --> Tokenize
    Tokenize --> Tokens["Token IDs List"]
```

The empty assistant message serves to "kick-start" generation by positioning the model at the beginning of the assistant's response [recipes/generate.py:117]().

**Sources:** [recipes/generate.py:102-120]()

## KV-Cache for Efficient Generation

KV-caching is critical for efficient autoregressive generation. It stores previously computed key and value tensors from attention layers, avoiding redundant recomputation at each generation step.

### Cache Architecture

```mermaid
graph TB
    subgraph "TransformerDecoder"
        SetupCaches["setup_caches(batch_size, dtype,<br/>decoder_max_seq_len)"]
        ResetCaches["reset_caches()"]
        CachesEnabled["caches_are_enabled() -> bool"]
    end
    
    subgraph "TransformerSelfAttentionLayer"
        LayerSetup["setup_caches(batch_size, dtype,<br/>decoder_max_seq_len)"]
        LayerEnabled["caches_are_enabled() -> bool"]
        LayerReset["reset_cache()"]
    end
    
    subgraph "MultiHeadAttention"
        AttnSetup["setup_cache(batch_size, dtype,<br/>max_seq_len)"]
        KVCacheObj["kv_cache: KVCache"]
        CacheEnabledFlag["cache_enabled: bool"]
    end
    
    subgraph "KVCache Module"
        KCacheTensor["k_cache: Tensor[B, H, S, D]"]
        VCacheTensor["v_cache: Tensor[B, H, S, D]"]
        CachePos["cache_pos: Tensor[S]<br/>Position tracker"]
        UpdateMethod["update(k_val, v_val)<br/>Returns updated cache"]
        ResetMethod["reset()<br/>Zero out cache"]
        SizeProperty["size: int<br/>Current cache position"]
    end
    
    SetupCaches --> LayerSetup
    LayerSetup --> AttnSetup
    AttnSetup --> KVCacheObj
    KVCacheObj --> KCacheTensor
    KVCacheObj --> VCacheTensor
    KVCacheObj --> CachePos
    KVCacheObj --> UpdateMethod
    
    ResetCaches --> LayerReset
    LayerReset --> ResetMethod
    
    CachesEnabled --> LayerEnabled
    LayerEnabled --> CacheEnabledFlag
```

**Sources:** [torchtune/modules/transformer.py:413-490](), [torchtune/modules/attention.py:147-179](), [torchtune/modules/kv_cache.py:11-117]()

### Cache Setup Process

In the `generate` method [recipes/generate.py:132-138](), caches are set up before generation:

```python
if cfg.enable_kv_cache:
    with self._device:
        self._model.setup_caches(
            batch_size=1,
            dtype=self._dtype,
            decoder_max_seq_len=prompt.numel() + cfg.max_new_tokens,
        )
```

This calls `TransformerDecoder.setup_caches`, which iterates through all transformer layers and calls `layer.setup_caches` on each `TransformerSelfAttentionLayer` [torchtune/modules/transformer.py:52-68](). Each attention module then initializes its `KVCache` instance [torchtune/modules/kv_cache.py:23-42]().

### KVCache Implementation

The `KVCache` class [torchtune/modules/kv_cache.py:11-117]() maintains two buffers:

| Buffer | Shape | Purpose |
|--------|-------|---------|
| `k_cache` | `[batch_size, num_kv_heads, max_seq_len, head_dim]` | Stores key tensors |
| `v_cache` | `[batch_size, num_kv_heads, max_seq_len, head_dim]` | Stores value tensors |
| `cache_pos` | `[max_seq_len]` | Position indices `[0, 1, 2, ..., max_seq_len-1]` |

The `update` method [torchtune/modules/kv_cache.py:54-116]() stores new key-value pairs:
1. Validates batch size doesn't exceed cache capacity [torchtune/modules/kv_cache.py:94]().
2. Stores `k_val` and `v_val` at current cache positions using `self.cache_pos[:seq_len]` [torchtune/modules/kv_cache.py:104-105]().
3. Advances `cache_pos` by `seq_len` positions via `self.cache_pos.add_(seq_len)` [torchtune/modules/kv_cache.py:114]().
4. Returns full cache tensors.

This design is **compile-friendly**: it avoids dynamic indexing by using a static position buffer that shifts forward [torchtune/modules/kv_cache.py:107-113]().

**Sources:** [torchtune/modules/kv_cache.py:54-116]()

## Generation APIs

The core generation logic resides in `torchtune.generation`.

### generate function

The `generate` function [torchtune/generation/_generation.py:13-171]() (referenced via import in `recipes/generate.py:15]()) implements the main autoregressive loop. It handles:
- Token-by-token generation until `max_generated_tokens` is reached or a stop token is encountered.
- Support for padding and mask management.
- Integration with `compiled_generate_next_token`.

### generate_next_token API

The `generate_next_token` function [torchtune/generation/_generation.py:72-112]() produces a single token:
1. Runs a model forward pass with `input_pos` and `mask` [torchtune/generation/_generation.py:108]().
2. Extracts the last token's logits.
3. Calls `sample` to select the next token ID [torchtune/generation/_generation.py:110]().

### Sampling (Temperature and Top-K)

The `sample` function [torchtune/generation/_generation.py:19-70]() supports:
- **Temperature Scaling**: Logits are divided by `max(temperature, 1e-5)` [torchtune/generation/_generation.py:48]().
- **Top-K Sampling**: If `top_k` is specified, only the top-k most probable tokens are kept; others are set to `-inf` [torchtune/generation/_generation.py:49-55]().
- **Softmax Sampling**: Probabilities are computed via softmax, and a token is sampled using a multinomial distribution [torchtune/generation/_generation.py:58-69]().

**Sources:** [torchtune/generation/_generation.py:19-112]()

## Quantization and Optimization

Text generation supports quantized models and `torch.compile` for high-performance inference.

### Quantized Inference

When using a quantized model (e.g., via `Int8DynActInt4WeightQuantizer`), the `InferenceRecipe` handles:
- Loading checkpoints with `weights_only=False` [recipes/generate.py:69]().
- Applying the quantizer to the model [recipes/generate.py:86]().
- Using `assign=True` in `load_state_dict` to properly load quantized weights [recipes/generate.py:90]().

### torch.compile for Speedup

Quantized models benefit significantly from `torch.compile`. The recipe implements a warmup phase [recipes/generate.py:142-159]():
1. Compiles `generate_next_token` using `mode="max-autotune"` and `fullgraph=True`.
2. Executes a short generation (2 tokens) to trigger compilation.
3. Resets caches before starting the actual generation.

**Sources:** [recipes/generate.py:142-159](), [recipes/quantize.py:28-46]()

## Configuration

Generation is configured via YAML files. A standard configuration includes model paths, tokenizer settings, and generation parameters.

```yaml
# Model arguments
model:
  _component_: torchtune.models.llama2.llama2_7b

# Generation arguments
prompt:
  system: null
  user: "Tell me a joke."
max_new_tokens: 300
temperature: 0.6
top_k: 300
enable_kv_cache: True
```

**Sources:** [recipes/configs/generation.yaml:1-50]()

## Performance Metrics

The `InferenceRecipe` logs detailed metrics after generation [recipes/generate.py:177-196]():
- **Tokens/sec**: Throughput of the generation process.
- **Bandwidth**: Achieved GiB/s based on model size and throughput.
- **Max memory allocated**: Peak memory usage on the device.

**Sources:** [recipes/generate.py:177-196]()

---

# Page: Quantization

# Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/eleuther_evaluation.yaml](recipes/configs/eleuther_evaluation.yaml)
- [recipes/configs/generation.yaml](recipes/configs/generation.yaml)
- [recipes/configs/llama3_1/8B_qat_full.yaml](recipes/configs/llama3_1/8B_qat_full.yaml)
- [recipes/configs/llama3_2/3B_qat_full.yaml](recipes/configs/llama3_2/3B_qat_full.yaml)
- [recipes/configs/llama3_2/evaluation.yaml](recipes/configs/llama3_2/evaluation.yaml)
- [recipes/configs/quantization.yaml](recipes/configs/quantization.yaml)
- [recipes/eleuther_eval.py](recipes/eleuther_eval.py)
- [recipes/generate.py](recipes/generate.py)
- [recipes/quantization.md](recipes/quantization.md)
- [recipes/quantize.py](recipes/quantize.py)
- [tests/recipes/test_configs.py](tests/recipes/test_configs.py)
- [tests/recipes/test_qat_lora_finetune_distributed.py](tests/recipes/test_qat_lora_finetune_distributed.py)
- [tests/torchtune/modules/low_precision/test_nf4_linear.py](tests/torchtune/modules/low_precision/test_nf4_linear.py)
- [torchtune/data/_torchdata.py](torchtune/data/_torchdata.py)
- [torchtune/models/llama3/__init__.py](torchtune/models/llama3/__init__.py)
- [torchtune/modules/low_precision/__init__.py](torchtune/modules/low_precision/__init__.py)
- [torchtune/modules/low_precision/nf4_linear.py](torchtune/modules/low_precision/nf4_linear.py)
- [torchtune/training/quantization.py](torchtune/training/quantization.py)
- [torchtune/utils/_import_guard.py](torchtune/utils/_import_guard.py)
- [torchtune/utils/_version.py](torchtune/utils/_version.py)

</details>



## Purpose and Scope

This page documents torchtune's quantization functionality for reducing model size and improving inference performance. It covers:

- The `QuantizationRecipe` for post-training quantization (PTQ).
- QAT (Quantization-Aware Training) model conversion workflows.
- Available quantizers including `Int8DynActInt4WeightQuantizer`.
- Integration with `torchao` for low-bit kernels and packing formats.
- `FrozenNF4Linear` for QLoRA base model quantization.

For information about training with QAT, see [Advanced Training Techniques](#4.4). For using quantized models in evaluation, see [Model Evaluation](#7.1). For using quantized models in generation, see [Text Generation](#7.2).

---

## QuantizationRecipe Overview

The `QuantizationRecipe` provides a standalone recipe for quantizing models after training. It loads a trained model checkpoint, applies quantization via `torchao` integrations, and saves the quantized model for downstream use.

### System Architecture

```mermaid
graph TB
    subgraph "Recipe Entry Point [recipes/quantize.py]"
        RecipeMain["main()<br/>@config.parse"]
        RecipeClass["QuantizationRecipe"]
    end
    
    subgraph "Setup Phase"
        LoadCkpt["load_checkpoint()"]
        SetupModel["_setup_model()"]
        Quantizer["Quantizer Instance<br/>Int8DynActInt4WeightQuantizer<br/>Int8DynActInt4WeightQATQuantizer"]
    end
    
    subgraph "Quantization Phase"
        QuantMethod["quantize()"]
        PTQPath["quantizer.quantize(model)<br/>Post-Training Quantization"]
        QATPath["quantizer.convert(model)<br/>QAT Model Conversion"]
    end
    
    subgraph "Save Phase"
        SaveCkpt["save_checkpoint()"]
        OutputFile["Quantized Model<br/>.ckpt file"]
    end
    
    RecipeMain --> RecipeClass
    RecipeClass --> LoadCkpt
    LoadCkpt --> SetupModel
    SetupModel --> Quantizer
    Quantizer --> QuantMethod
    
    QuantMethod --> PTQPath
    QuantMethod --> QATPath
    
    PTQPath --> SaveCkpt
    QATPath --> SaveCkpt
    SaveCkpt --> OutputFile
```

**Sources:** [recipes/quantize.py:22-131](), [torchtune/training/quantization.py:79-91]()

### Recipe Workflow

The `QuantizationRecipe` follows this lifecycle:

1. **Initialization** (`__init__`): Configures device, dtype, and instantiates the `quantizer` via `config.instantiate`. [recipes/quantize.py:48-55]()
2. **Setup** (`setup`): Loads the checkpoint and initializes the model structure. For QAT modes, it calls `quantizer.prepare(model)` before loading the state dict. [recipes/quantize.py:62-86]()
3. **Quantization** (`quantize`): Executes the actual weight/activation transformation. [recipes/quantize.py:89-101]()
4. **Save** (`save_checkpoint`): Saves the transformed state dict using `torch.save`. [recipes/quantize.py:103-118]()

**Sources:** [recipes/quantize.py:48-127]()

---

## Available Quantizers

torchtune integrates with `torchao` to provide several quantization schemes. These are defined in `torchtune/training/quantization.py`.

### Quantizer Types

| Quantizer Class | Mode String | Activation | Weight | Description |
|----------------|-------------|------------|--------|-------------|
| `Int8DynActInt4WeightQuantizer` | `8da4w` | int8 dynamic | int4 per-group | Standard PTQ for inference. [torchtune/training/quantization.py:79-91]() |
| `Int8DynActInt4WeightQATQuantizer` | `8da4w-qat` | int8 dynamic | int4 per-group | Converts QAT-trained models. [torchtune/training/quantization.py:95]() |
| `Int4WeightOnlyQuantizer` | `4w` | None | int4 packed | Uses `TILE_PACKED_TO_4D` format. [torchtune/training/quantization.py:105-122]() |

**Sources:** [torchtune/training/quantization.py:35-43](), [torchtune/training/quantization.py:79-122]()

### The groupsize Parameter

The `groupsize` parameter controls the granularity of weight quantization. Smaller values (e.g., 32) provide higher accuracy but increase memory overhead due to more quantization scales. Larger values (e.g., 256) are more memory-efficient.

- **Int8DynActInt4WeightQuantizer**: Defaults to `groupsize=256`. [torchtune/training/quantization.py:85]()
- **Int4WeightOnlyQuantizer**: Defaults to `groupsize=128`. [torchtune/training/quantization.py:111]()

**Sources:** [torchtune/training/quantization.py:85-111]()

---

## Post-Training Quantization (PTQ)

PTQ is applied to a standard model (e.g., `bf16`) without further training.

### PTQ Implementation Details

The `Int8DynActInt4WeightQuantizer` uses `torchao.quantization.quantize_` with an `Int8DynamicActivationIntxWeightConfig`.

```python
# torchtune/training/quantization.py:88-91
def quantize(self, model):
    quantize_fn = Int8DynamicActivationIntxWeightConfig(
        weight_dtype=torch.int4, 
        weight_granularity=PerGroup(self.groupsize)
    )
    quantize_(model, quantize_fn)
    return model
```

**Sources:** [torchtune/training/quantization.py:88-91]()

---

## QAT Model Conversion

Quantization-Aware Training (QAT) uses fake quantization during fine-tuning. To use these models for inference, they must be "converted" to actual low-precision tensors.

### QAT Lifecycle in Recipes

1. **Prepare**: In `QuantizationRecipe._setup_model`, if the mode is `qat`, `quantizer.prepare(model)` is called to insert fake quantization observers. [recipes/quantize.py:77-78]()
2. **Load**: The QAT checkpoint is loaded into the prepared model. [recipes/quantize.py:79]()
3. **Convert**: In `QuantizationRecipe.quantize`, `quantizer.convert(model)` is called to swap fake-quantized layers for actual quantized kernels. [recipes/quantize.py:91-92]()

**Sources:** [recipes/quantize.py:69-94]()

---

## NF4Linear for QLoRA

For QLoRA, torchtune provides `FrozenNF4Linear`, which uses the 4-bit NormalFloat (NF4) data type from `torchao`.

### FrozenNF4Linear Implementation

`FrozenNF4Linear` inherits from `nn.Linear` but swaps the weight tensor for an `NF4Tensor`.

```python
# torchtune/modules/low_precision/nf4_linear.py:44-53
def __init__(self, in_dim, out_dim, bias=False, device=None, dtype=None, **quantization_kwargs):
    super().__init__(in_dim, out_dim, bias=bias, device=device, dtype=dtype)
    self.weight.requires_grad_(False)
    nf4_weight = to_nf4(self.weight, **quantization_kwargs)
    torch.utils.swap_tensors(
        self.weight, torch.nn.Parameter(nf4_weight, requires_grad=False)
    )
```

The forward pass uses `linear_nf4` to perform computation in the input's precision (e.g., `bf16`) while keeping weights in 4-bit storage. [torchtune/modules/low_precision/nf4_linear.py:66]()

**Sources:** [torchtune/modules/low_precision/nf4_linear.py:15-70](), [tests/torchtune/modules/low_precision/test_nf4_linear.py:25-30]()

---

## Integration with Generation and Evaluation

Quantized models require specific handling during inference to ensure speedups and correct weight loading.

### Checkpoint Loading

Quantized models must be loaded with `weights_only=False` because the `NF4Tensor` or `torchao` quantized tensors contain custom metadata and classes that are not in the default torch `weights_only` allowlist.

```python
# recipes/generate.py:65-69
if self._quantization_mode is None:
    ckpt_dict = checkpointer.load_checkpoint()
else:
    # weights_only needs to be False when loading a quantized model
    ckpt_dict = checkpointer.load_checkpoint(weights_only=False)
```

**Sources:** [recipes/generate.py:65-69](), [recipes/eleuther_eval.py:516-526]()

### Compilation for Performance

Quantized kernels (especially 4-bit TinyGEMM) achieve peak performance when used with `torch.compile`. The `InferenceRecipe` warms up the model with a compilation run using `mode="max-autotune"`.

```python
# recipes/generate.py:142-146
if self._quantization_mode is not None:
    logger.info("Starting compilation to improve generation performance ...")
    custom_generate_next_token = torch.compile(
        generation.generate_next_token, mode="max-autotune", fullgraph=True
    )
```

**Sources:** [recipes/generate.py:140-160]()

---

## Quantization Entities and Data Flow

The following diagram maps the relationship between the recipe, the quantizer components, and the underlying `torchao` primitives.

```mermaid
classDiagram
    class QuantizationRecipe {
        +_quantizer: Quantizer
        +_quantization_mode: str
        +setup(cfg)
        +quantize(cfg)
    }
    class Int8DynActInt4WeightQuantizer {
        +groupsize: int
        +quantize(model)
    }
    class Int4WeightOnlyQuantizer {
        +groupsize: int
        +quantize(model)
    }
    class FrozenNF4Linear {
        +weight: NF4Tensor
        +forward(input)
    }
    
    QuantizationRecipe --> Int8DynActInt4WeightQuantizer : uses
    QuantizationRecipe --> Int4WeightOnlyQuantizer : uses
    Int8DynActInt4WeightQuantizer ..> torchao_quantize_ : calls
    Int4WeightOnlyQuantizer ..> torchao_quantize_ : calls
    FrozenNF4Linear ..> torchao_to_nf4 : calls
```

**Sources:** [recipes/quantize.py:22-46](), [torchtune/training/quantization.py:79-122](), [torchtune/modules/low_precision/nf4_linear.py:15-53]()

---

## Summary Table: Quantization Modes

| Mode | Quantizer Component | Target Layer | Logic |
|------|---------------------|--------------|-------|
| `8da4w` | `Int8DynActInt4WeightQuantizer` | `nn.Linear` | Dynamic int8 act + int4 weight per group. [torchtune/training/quantization.py:79-91]() |
| `4w` | `Int4WeightOnlyQuantizer` | `nn.Linear` | Weight-only int4 with `TILE_PACKED_TO_4D`. [torchtune/training/quantization.py:105-122]() |
| `8da4w-qat` | `Int8DynActInt4WeightQATQuantizer` | `FakeQuantizedLinear` | Swaps fake quant for real quant kernels. [torchtune/training/quantization.py:95]() |
| QLoRA | `FrozenNF4Linear` | `nn.Linear` | Manual swap to `NF4Tensor` base weight. [torchtune/modules/low_precision/nf4_linear.py:44-53]() |

**Sources:** [torchtune/training/quantization.py:35-43](), [torchtune/modules/low_precision/nf4_linear.py:15-33]()

---

# Page: Data and Datasets

# Data and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_data.rst](docs/source/api_ref_data.rst)
- [tests/torchtune/data/test_data_utils.py](tests/torchtune/data/test_data_utils.py)
- [tests/torchtune/data/test_messages.py](tests/torchtune/data/test_messages.py)
- [tests/torchtune/data/test_prompt_templates.py](tests/torchtune/data/test_prompt_templates.py)
- [torchtune/data/__init__.py](torchtune/data/__init__.py)
- [torchtune/data/_messages.py](torchtune/data/_messages.py)
- [torchtune/data/_prompt_templates.py](torchtune/data/_prompt_templates.py)
- [torchtune/data/_utils.py](torchtune/data/_utils.py)
- [torchtune/datasets/_alpaca.py](torchtune/datasets/_alpaca.py)
- [torchtune/datasets/_chat.py](torchtune/datasets/_chat.py)
- [torchtune/datasets/_grammar.py](torchtune/datasets/_grammar.py)
- [torchtune/datasets/_hh_rlhf_helpful.py](torchtune/datasets/_hh_rlhf_helpful.py)
- [torchtune/datasets/_instruct.py](torchtune/datasets/_instruct.py)
- [torchtune/datasets/_samsum.py](torchtune/datasets/_samsum.py)
- [torchtune/datasets/_slimorca.py](torchtune/datasets/_slimorca.py)
- [torchtune/datasets/_stack_exchange_paired.py](torchtune/datasets/_stack_exchange_paired.py)

</details>



This document covers the architecture and design of the data and dataset system in torchtune. It explains how datasets are configured, built, processed, and integrated into training recipes. For specific information about chat datasets and prompt templates, see [Chat Datasets and Templates](#8.1). For guidance on creating your own datasets, see [Custom Datasets](#8.2). For vision-language data handling, see [Multimodal Datasets](#8.3).

## Purpose and Scope

The data system in torchtune provides:

- **Dataset builders** that instantiate datasets from various sources (HuggingFace Hub, local files).
- **Transforms** that convert raw data into tokenized sequences via `ModelTokenizer` [torchtune/datasets/_chat.py:12]().
- **Configuration-driven** dataset specification through YAML files using the `_component_` pattern.
- **Standardized Messaging**: A unified `Message` class [torchtune/data/_messages.py:29-64]() to represent data across text and multimodal tasks.

Sources: [torchtune/datasets/_chat.py:15-27](), [torchtune/data/_messages.py:29-64]()

## Dataset System Architecture

The following diagram shows how datasets fit into the overall torchtune training pipeline:

### Data Pipeline Architecture
```mermaid
graph TB
    subgraph "Configuration Layer"
        YAML["YAML Config<br/>dataset section"]
        CLI["CLI Overrides"]
    end
    
    subgraph "Dataset Builder Layer"
        BUILDER["Dataset Builder<br/>chat_dataset()<br/>instruct_dataset()"]
        SOURCE["Data Source<br/>load_dataset()"]
    end
    
    subgraph "Transformation Layer"
        TOKENIZER["ModelTokenizer<br/>tokenize_messages()"]
        MSG_TRANSFORM["Message Transform<br/>InputOutputToMessages<br/>ShareGPTToMessages"]
    end
    
    subgraph "Dataset Layer"
        SFT_DS["SFTDataset<br/>__getitem__"]
        PACKED_DS["PackedDataset<br/>(Optional)"]
    end
    
    subgraph "DataLoader Layer"
        COLLATE["Collate Function<br/>padded_collate_sft<br/>padded_collate_dpo"]
        DATALOADER["DataLoader<br/>Batches for Recipe"]
    end
    
    YAML --> BUILDER
    CLI --> BUILDER
    BUILDER --> SOURCE
    
    BUILDER --> MSG_TRANSFORM
    MSG_TRANSFORM --> SFT_DS
    TOKENIZER --> SFT_DS
    
    SOURCE --> SFT_DS
    SFT_DS --> PACKED_DS
    PACKED_DS --> COLLATE
    SFT_DS --> COLLATE
    COLLATE --> DATALOADER
```

**Dataset Flow:**
1. **Configuration**: Specifies the builder (e.g., `chat_dataset`) and parameters [torchtune/datasets/_chat.py:141-150]().
2. **Builder**: Loads data via `load_dataset` and initializes a message transform like `ShareGPTToMessages` [torchtune/datasets/_chat.py:158-163]().
3. **Transformation**: `SFTDataset` uses the transform to turn raw rows into `Message` objects [torchtune/datasets/_sft.py:46]().
4. **Tokenization**: The `ModelTokenizer` converts these messages into token IDs [torchtune/datasets/_chat.py:72]().
5. **Collation**: Functions like `padded_collate_sft` handle padding to the maximum sequence length in the batch [torchtune/data/_collate.py:84]().

Sources: [torchtune/datasets/_chat.py:15-59](), [torchtune/datasets/_instruct.py:15-26](), [torchtune/data/_collate.py:7-14]()

## Dataset Builders

Dataset builders are factory functions that instantiate dataset objects. They handle loading data from various sources and applying the appropriate transformations.

### Common Dataset Builders

| Builder | Purpose | Key Parameters |
|---------|---------|----------------|
| `chat_dataset` | Multi-turn conversations | `conversation_column`, `conversation_style` [torchtune/datasets/_chat.py:15]() |
| `instruct_dataset` | Instruction-following data | `column_map`, `train_on_input` [torchtune/datasets/_instruct.py:15]() |
| `alpaca_dataset` | Alpaca-style prompt format | `source`, `train_on_input` [torchtune/datasets/_alpaca.py:18]() |
| `slimorca_dataset` | SlimOrca-style conversations | `new_system_prompt`, `packed` [torchtune/datasets/_slimorca.py:16]() |
| `samsum_dataset` | Summarization tasks | `SummarizeTemplate` recommended [torchtune/datasets/_samsum.py:16]() |

### Message Transform Logic
```mermaid
graph LR
    subgraph "Raw Data Row"
        RAW["{'input': '...', 'output': '...'}"]
    end
    
    subgraph "Message Transform Entity"
        TRANSFORM["InputOutputToMessages"]
    end
    
    subgraph "Internal State"
        MSG_LIST["List[Message]"]
        USER_MSG["Message(role='user')"]
        ASST_MSG["Message(role='assistant')"]
    end
    
    RAW --> TRANSFORM
    TRANSFORM --> USER_MSG
    TRANSFORM --> ASST_MSG
    USER_MSG --> MSG_LIST
    ASST_MSG --> MSG_LIST
```

**Builder Responsibilities:**
- Load raw data using `datasets.load_dataset()`.
- Apply `Message` transforms (e.g., `AlpacaToMessages`) to convert data to a standard list of `Message` objects [torchtune/datasets/_alpaca.py:78-80]().
- Handle **Packing**: If `packed=True`, the builder wraps the dataset in a `PackedDataset` for training efficiency [torchtune/datasets/_instruct.py:149-154]().

Sources: [torchtune/datasets/_chat.py:152-154](), [torchtune/datasets/_instruct.py:134-155](), [torchtune/data/_messages.py:152-170]()

## Dataset Configuration

Datasets are configured declaratively in YAML files using the `_component_` pattern.

### Single Dataset Configuration
```yaml
dataset:
  _component_: torchtune.datasets.chat_dataset
  source: json
  data_files: my_dataset.json
  conversation_column: conversations
  conversation_style: sharegpt
  train_on_input: False
  packed: False
  split: train
```
Sources: [torchtune/datasets/_chat.py:141-150]()

### Common Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `source` | Path to HF repo or local file type (json, csv) [torchtune/datasets/_chat.py:73](). |
| `train_on_input` | Whether the model is trained on the prompt. If False, prompt tokens are replaced with -100 [torchtune/datasets/_chat.py:64-69](). |
| `packed` | Whether to pack multiple samples into `max_seq_len` to reduce padding [torchtune/datasets/_chat.py:85](). |
| `new_system_prompt` | Optional string to prepend as a system message [torchtune/datasets/_chat.py:83](). |

Sources: [torchtune/datasets/_chat.py:71-92]()

## Data Processing Utilities

torchtune provides several utilities for manipulating data during the transformation phase:

- **Truncation**: `truncate()` can trim tokens from the "left" or "right" and optionally append an `eos_id` [torchtune/data/_utils.py:25-48]().
- **Image Loading**: `load_image()` handles loading images from local paths or remote URLs into `torch.Tensor` format [torchtune/data/_utils.py:66-92]().
- **Content Formatting**: `format_content_with_images()` splits raw text by tags (e.g., `<|image|>`) to interleave text and image dictionaries for multimodal `Message` objects [torchtune/data/_utils.py:113-157]().
- **Masking**: `mask_messages()` is used to apply labels masking based on the `Message.masked` attribute [torchtune/data/_messages.py:20]().

Sources: [torchtune/data/_utils.py:25-173](), [torchtune/data/_messages.py:16-26]()

## Collation and Batching

The collation layer is responsible for turning a list of samples into a batch tensor.

- **`padded_collate_sft`**: Standard collator for Supervised Fine-Tuning. Pads `tokens` and `labels` to the longest sequence in the batch [torchtune/data/_collate.py:84]().
- **`padded_collate_dpo`**: Specialized for preference datasets, handling chosen and rejected pairs [torchtune/data/_collate.py:10]().
- **`padded_collate_tiled_images_and_mask`**: Used for multimodal models (like Llama 3.2 Vision) to handle tiled image tensors and their corresponding masks [torchtune/data/_collate.py:13]().

Sources: [torchtune/data/_collate.py:7-14](), [torchtune/data/__init__.py:7-14]()

## Child Pages

For detailed deep-dives into specific dataset categories, refer to the following:

- **[Chat Datasets and Templates](#8.1)**: Detailed guide on `Message`, `Role`, and formatting conversations for specific models.
- **[Custom Datasets](#8.2)**: How to implement your own dataset builders and integrate custom data formats.
- **[Multimodal Datasets](#8.3)**: Handling images, tiling, and vision-language specific transforms.

---

# Page: Chat Datasets and Templates

# Chat Datasets and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/img/torchtune_datasets.svg](docs/source/_static/img/torchtune_datasets.svg)
- [docs/source/api_ref_data.rst](docs/source/api_ref_data.rst)
- [docs/source/basics/chat_datasets.rst](docs/source/basics/chat_datasets.rst)
- [docs/source/basics/custom_datasets.rst](docs/source/basics/custom_datasets.rst)
- [docs/source/basics/datasets_overview.rst](docs/source/basics/datasets_overview.rst)
- [docs/source/basics/instruct_datasets.rst](docs/source/basics/instruct_datasets.rst)
- [docs/source/basics/message_transforms.rst](docs/source/basics/message_transforms.rst)
- [docs/source/basics/messages.rst](docs/source/basics/messages.rst)
- [docs/source/basics/preference_datasets.rst](docs/source/basics/preference_datasets.rst)
- [docs/source/basics/prompt_templates.rst](docs/source/basics/prompt_templates.rst)
- [docs/source/basics/text_completion_datasets.rst](docs/source/basics/text_completion_datasets.rst)
- [docs/source/basics/tokenizers.rst](docs/source/basics/tokenizers.rst)
- [tests/assets/generation_config.json](tests/assets/generation_config.json)
- [tests/assets/generation_config_gemma.json](tests/assets/generation_config_gemma.json)
- [tests/assets/tokenizer.json](tests/assets/tokenizer.json)
- [tests/assets/tokenizer_config.json](tests/assets/tokenizer_config.json)
- [tests/assets/tokenizer_config_gemma.json](tests/assets/tokenizer_config_gemma.json)
- [tests/assets/tokenizer_gemma_cropped.json](tests/assets/tokenizer_gemma_cropped.json)
- [tests/torchtune/data/test_data_utils.py](tests/torchtune/data/test_data_utils.py)
- [tests/torchtune/data/test_messages.py](tests/torchtune/data/test_messages.py)
- [tests/torchtune/data/test_prompt_templates.py](tests/torchtune/data/test_prompt_templates.py)
- [tests/torchtune/modules/transforms/tokenizers/test_hf_tokenizer.py](tests/torchtune/modules/transforms/tokenizers/test_hf_tokenizer.py)
- [torchtune/data/__init__.py](torchtune/data/__init__.py)
- [torchtune/data/_messages.py](torchtune/data/_messages.py)
- [torchtune/data/_prompt_templates.py](torchtune/data/_prompt_templates.py)
- [torchtune/data/_utils.py](torchtune/data/_utils.py)
- [torchtune/datasets/_alpaca.py](torchtune/datasets/_alpaca.py)
- [torchtune/datasets/_chat.py](torchtune/datasets/_chat.py)
- [torchtune/datasets/_grammar.py](torchtune/datasets/_grammar.py)
- [torchtune/datasets/_hh_rlhf_helpful.py](torchtune/datasets/_hh_rlhf_helpful.py)
- [torchtune/datasets/_instruct.py](torchtune/datasets/_instruct.py)
- [torchtune/datasets/_samsum.py](torchtune/datasets/_samsum.py)
- [torchtune/datasets/_slimorca.py](torchtune/datasets/_slimorca.py)
- [torchtune/datasets/_stack_exchange_paired.py](torchtune/datasets/_stack_exchange_paired.py)
- [torchtune/modules/transforms/tokenizers/__init__.py](torchtune/modules/transforms/tokenizers/__init__.py)
- [torchtune/modules/transforms/tokenizers/_hf_tokenizer.py](torchtune/modules/transforms/tokenizers/_hf_tokenizer.py)

</details>



This page explains how torchtune handles chat-style datasets, including conversation formats, message transforms, special tokens, and the `chat_dataset` builder.

## Overview

Chat datasets represent multi-turn conversations between users and assistants. In torchtune, these are processed through a pipeline that converts raw data into a list of `Message` objects, which are then tokenized using model-specific logic (e.g., Llama2 prompt templates vs. Llama3 special tokens).

## Core Entities: Message and Role

The fundamental unit of chat data in torchtune is the `Message` class. It represents a single turn in a conversation.

### Message Class
The `Message` class [torchtune/data/_messages.py:29-64]() supports:
- **Text content**: Standard strings.
- **Multimodal content**: Interleaved text and images [torchtune/data/_messages.py:41-48]().
- **Tool calls**: Support for `ipython` and `tool` roles [torchtune/data/_messages.py:18-20]().
- **Masking**: The `masked` flag determines if the message contributes to the loss [torchtune/data/_messages.py:50-51]().

### Role
The `Role` type [torchtune/data/_messages.py:14-20]() defines the origin of a message:
- `system`: System prompts providing instructions.
- `user`: Human input.
- `assistant`: Model output.
- `tool` / `ipython`: Returns from tool calls.

**Sources:** [torchtune/data/_messages.py:14-80]()

## The Chat Dataset Pipeline

The `chat_dataset` builder function [torchtune/datasets/_chat.py:15-27]() orchestrates the flow from raw data to tokenized tensors.

```mermaid
graph TD
    subgraph "Natural Language Space (Data)"
        RAW_DATA["Raw JSON/HF Sample<br/>(e.g. ShareGPT or OpenAI)"]
    end

    subgraph "Code Entity Space (Transforms)"
        TRANSFORM_FUNC["chat_dataset()<br/>torchtune.datasets._chat"]
        
        MSG_TRANSFORM["Message Transform<br/>(ShareGPTToMessages or OpenAIToMessages)"]
        
        SFT_DS["SFTDataset<br/>torchtune.datasets._sft"]
        
        TOKENIZER["ModelTokenizer.tokenize_messages()"]
    end

    subgraph "Tensor Space (Model Input)"
        TOKENS["Tokens (LongTensor)"]
        MASKS["Labels/Masks (LongTensor)"]
    end

    RAW_DATA --> MSG_TRANSFORM
    MSG_TRANSFORM -->|"List[Message]"| SFT_DS
    SFT_DS --> TOKENIZER
    TOKENIZER --> TOKENS
    TOKENIZER --> MASKS
```

**Sources:** [torchtune/datasets/_chat.py:15-180](), [torchtune/data/_messages.py:152-170]()

## Conversation Formats and Transforms

torchtune provides built-in transforms to convert common JSON formats into `Message` objects.

### ShareGPT Format
Used by datasets like SlimOrca. It typically uses `from` and `value` keys.
- **Transform**: `ShareGPTToMessages` [torchtune/data/_messages.py:24-25]().
- **Default Column**: `conversations` [torchtune/datasets/_chat.py:161]().

### OpenAI Format
Matches the OpenAI Chat Completions API structure using `role` and `content`.
- **Transform**: `OpenAIToMessages` [torchtune/data/_messages.py:22]().
- **Default Column**: `messages` [torchtune/datasets/_chat.py:167]().

### Instruct Format (Input/Output)
For datasets with distinct "input" and "output" columns (e.g., Alpaca, GSM8K).
- **Transform**: `InputOutputToMessages` [torchtune/data/_messages.py:152-162]().
- **Usage**: Typically via `instruct_dataset` [torchtune/datasets/_instruct.py:15-26]().

| Format | Builder | Message Transform | Key Logic |
| :--- | :--- | :--- | :--- |
| **Chat** | `chat_dataset` | `ShareGPTToMessages` | Maps "human"/"gpt" to roles [torchtune/datasets/_chat.py:158-163]() |
| **Chat** | `chat_dataset` | `OpenAIToMessages` | Maps standard OpenAI roles [torchtune/datasets/_chat.py:164-169]() |
| **Instruct** | `instruct_dataset` | `InputOutputToMessages` | Creates User (Input) + Assistant (Output) pair [torchtune/datasets/_instruct.py:134-138]() |
| **Alpaca** | `alpaca_dataset` | `AlpacaToMessages` | Handles instruction/input/output fields [torchtune/datasets/_alpaca.py:78-80]() |

**Sources:** [torchtune/datasets/_chat.py:15-171](), [torchtune/datasets/_instruct.py:15-156](), [torchtune/data/_messages.py:152-200]()

## Prompt Templates vs. Special Tokens

The way `Message` objects are converted into final token IDs depends on the model family.

### Llama2: Text-Based Templates
Llama2 models rely on specific text tags (like `[INST]` and `<<SYS>>`) to delineate roles. These tags are tokenized as normal strings.
- **Class**: `Llama2ChatTemplate` (referenced in [docs/source/api_ref_data.rst:22]()).
- **Mechanism**: The template formats the messages into a single string before the tokenizer converts that string to IDs.

### Llama3: Special Token IDs
Llama3 uses reserved special tokens (e.g., `<|start_header_id|>`, `<|eot_id|>`) that exist as single entries in the vocabulary.
- **Mechanism**: The `ModelTokenizer.tokenize_messages` implementation for Llama3 directly inserts these special token IDs between message contents. This is more robust as it avoids issues where the tokenizer might split a text-based tag into multiple sub-tokens.

**Sources:** [torchtune/data/_prompt_templates.py:27-34](), [torchtune/modules/transforms/tokenizers/_hf_tokenizer.py:12-20]()

## Implementation Detail: Masking Strategy

The `train_on_input` flag [torchtune/datasets/_chat.py:21]() controls which tokens contribute to the loss:
- `train_on_input=False` (Default): User and system prompts are masked (replaced with `-100` in labels) [torchtune/datasets/_chat.py:69]().
- `train_on_input=True`: All tokens contribute to the loss [torchtune/datasets/_chat.py:67-68]().

This is implemented via `MaskingStrategy` [torchtune/data/_messages.py:23-26]() and the `mask_messages` utility [torchtune/data/_messages.py:20]().

```mermaid
graph LR
    subgraph "Message Sequence"
        M1["System Message"]
        M2["User Message"]
        M3["Assistant Message"]
    end

    subgraph "Labels (train_on_input=False)"
        L1["-100 (Masked)"]
        L2["-100 (Masked)"]
        L3["Token IDs (Active)"]
    end

    M1 --> L1
    M2 --> L2
    M3 --> L3
```

**Sources:** [torchtune/datasets/_chat.py:64-70](), [torchtune/data/_messages.py:23-26]()

## Usage in Configuration

The `chat_dataset` is designed to be easily instantiated via YAML.

```yaml
dataset:
  _component_: torchtune.datasets.chat_dataset
  source: json
  data_files: my_custom_data.json
  conversation_column: conversations
  conversation_style: sharegpt
  train_on_input: False
  packed: False
```

**Sources:** [torchtune/datasets/_chat.py:139-150]()

## Truncation and Padding

During processing, the data pipeline applies:
1. **Truncation**: `truncate` function [torchtune/data/_utils.py:25-30]() ensures sequences don't exceed `max_seq_len`. It can replace the last token with an `eos_id` [torchtune/data/_utils.py:60-62]().
2. **Collation**: `padded_collate_sft` [torchtune/data/_collate.py:65]() handles batching and padding tokens to the same length.

**Sources:** [torchtune/data/_utils.py:25-63](), [torchtune/data/__init__.py:7-14]()

---

# Page: Custom Datasets

# Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_datasets.rst](docs/source/api_ref_datasets.rst)
- [tests/assets/dog_on_skateboard.jpg](tests/assets/dog_on_skateboard.jpg)
- [tests/assets/hh_rlhf_tiny.json](tests/assets/hh_rlhf_tiny.json)
- [tests/torchtune/datasets/test_alpaca_dataset.py](tests/torchtune/datasets/test_alpaca_dataset.py)
- [tests/torchtune/datasets/test_chat_dataset.py](tests/torchtune/datasets/test_chat_dataset.py)
- [tests/torchtune/datasets/test_cnn_dailymail_dataset.py](tests/torchtune/datasets/test_cnn_dailymail_dataset.py)
- [tests/torchtune/datasets/test_concat_dataset.py](tests/torchtune/datasets/test_concat_dataset.py)
- [tests/torchtune/datasets/test_grammar_dataset.py](tests/torchtune/datasets/test_grammar_dataset.py)
- [tests/torchtune/datasets/test_hh_rlhf_helpful_dataset.py](tests/torchtune/datasets/test_hh_rlhf_helpful_dataset.py)
- [tests/torchtune/datasets/test_instruct_dataset.py](tests/torchtune/datasets/test_instruct_dataset.py)
- [tests/torchtune/datasets/test_preference_dataset.py](tests/torchtune/datasets/test_preference_dataset.py)
- [tests/torchtune/datasets/test_samsum_dataset.py](tests/torchtune/datasets/test_samsum_dataset.py)
- [tests/torchtune/datasets/test_sft_dataset.py](tests/torchtune/datasets/test_sft_dataset.py)
- [tests/torchtune/datasets/test_slimorca_dataset.py](tests/torchtune/datasets/test_slimorca_dataset.py)
- [tests/torchtune/datasets/test_stack_exchange_paired_dataset.py](tests/torchtune/datasets/test_stack_exchange_paired_dataset.py)
- [tests/torchtune/datasets/test_text_completion_dataset.py](tests/torchtune/datasets/test_text_completion_dataset.py)
- [tests/torchtune/datasets/test_wikitext_dataset.py](tests/torchtune/datasets/test_wikitext_dataset.py)
- [torchtune/datasets/__init__.py](torchtune/datasets/__init__.py)
- [torchtune/datasets/_cnn_dailymail.py](torchtune/datasets/_cnn_dailymail.py)
- [torchtune/datasets/_concat.py](torchtune/datasets/_concat.py)
- [torchtune/datasets/_preference.py](torchtune/datasets/_preference.py)
- [torchtune/datasets/_sft.py](torchtune/datasets/_sft.py)
- [torchtune/datasets/_text_completion.py](torchtune/datasets/_text_completion.py)
- [torchtune/datasets/_wikitext.py](torchtune/datasets/_wikitext.py)

</details>



## Purpose and Scope

This document explains how to create and use custom datasets in torchtune for fine-tuning LLMs. It covers dataset builders, message transforms, data formatting, and integration with recipes. For information about chat dataset formats and prompt templates, see [Chat Datasets and Templates](#8.1). For general configuration patterns, see [Configuration System](#3.1).

---

## Dataset System Overview

torchtune provides a flexible dataset system that allows you to fine-tune models on custom data without writing recipe code. The system is built around three key concepts:

1.  **Dataset Builders**: Functions that create PyTorch Dataset instances from data sources.
2.  **Message Transforms**: Functions that convert raw data into standardized `Message` formats.
3.  **Model Transforms/Tokenizers**: Components that convert text or multimodal data to token sequences for model input.

All datasets in torchtune are configured through YAML files using the `_component_` pattern, making it easy to swap datasets without modifying recipe code.

Sources: [torchtune/datasets/_sft.py:19-79](), [torchtune/datasets/_text_completion.py:84-124](), [docs/source/api_ref_datasets.rst:42-58]()

---

## Dataset Lifecycle

The following diagram shows how datasets flow from configuration to training:

```mermaid
graph TB
    subgraph "Configuration"
        YAML["YAML Config<br/>dataset: _component_"]
        CLI["CLI Overrides<br/>dataset.source=..."]
    end
    
    subgraph "Instantiation"
        PARSE["config.parse()<br/>Merge config + overrides"]
        INST["config.instantiate()<br/>Create dataset object"]
    end
    
    subgraph "Dataset Builder"
        BUILDER["Dataset Builder<br/>chat_dataset()<br/>instruct_dataset()"]
        LOAD["HuggingFace<br/>load_dataset()"]
        M_TRANSFORM["SFTTransform<br/>message_transform()"]
        MOD_TRANSFORM["Model Transform<br/>tokenizer()"]
    end
    
    subgraph "Output"
        DATASET["SFTDataset / TextCompletionDataset<br/>Returns tokens + labels"]
        DATALOADER["DataLoader<br/>Batches for training"]
    end
    
    YAML --> PARSE
    CLI --> PARSE
    PARSE --> INST
    INST --> BUILDER
    BUILDER --> LOAD
    LOAD --> M_TRANSFORM
    M_TRANSFORM --> MOD_TRANSFORM
    MOD_TRANSFORM --> DATASET
    DATASET --> DATALOADER
```

**Dataset Lifecycle Flow**

Sources: [torchtune/datasets/_sft.py:101-131](), [torchtune/datasets/_text_completion.py:43-65]()

---

## Built-in Dataset Builders

torchtune provides several dataset builders for common use cases. Each builder handles loading data, applying transforms, and tokenization:

| Dataset Builder | Purpose | Key Parameters |
|-----------------|---------|----------------|
| `chat_dataset` | Multi-turn conversations | `conversation_column`, `conversation_style` |
| `instruct_dataset` | Instruction-following data | `template`, `column_map` |
| `preference_dataset` | RLHF preference pairs | `message_transform`, `tokenizer` |
| `text_completion_dataset` | Unstructured text corpus | `column`, `add_eos`, `packed` |
| `alpaca_dataset` | Alpaca format data | `train_on_input` |
| `wikitext_dataset` | Wikipedia articles | `subset`, `max_seq_len` |

All builders are located in the `torchtune.datasets` module and follow a consistent API pattern.

Sources: [torchtune/datasets/__init__.py:8-25](), [torchtune/datasets/_text_completion.py:84-124](), [torchtune/datasets/_preference.py:102-111](), [docs/source/api_ref_datasets.rst:12-73]()

---

## Multi-Dataset Training with ConcatDataset

For training on multiple datasets simultaneously, torchtune uses `ConcatDataset`. This allows the unified handling of different datasets as if they were a single source.

```mermaid
graph TD
    subgraph "ConcatDataset"
        DS1["Dataset 1 (SFTDataset)"]
        DS2["Dataset 2 (TextCompletionDataset)"]
        DS3["Dataset 3 (Instruct)"]
        INDEX["_indexes mapping<br/>cumulative_index"]
    end

    DL["DataLoader"]
    DS1 --> INDEX
    DS2 --> INDEX
    DS3 --> INDEX
    INDEX --> DL
```

**Multi-Dataset Aggregation**

### Configuration Example

```yaml
dataset:
  _component_: torchtune.datasets.ConcatDataset
  datasets:
    - _component_: torchtune.datasets.instruct_dataset
      source: vicgalle/alpaca-gpt4
      split: train
      packed: True
    - _component_: torchtune.datasets.grammar_dataset
      split: train[:1%]
      packed: True
```

Note: `ConcatDataset` requires that all constituent datasets are either all packed or all non-packed.

Sources: [torchtune/datasets/_concat.py:16-74](), [torchtune/datasets/_concat.py:48-59]()

---

## Text Completion Datasets

The `TextCompletionDataset` is designed for freeform, unstructured text corpora, similar to pre-training data.

### Implementation Details
- **Data Loading**: Uses HuggingFace `load_dataset` internally [torchtune/datasets/_text_completion.py:53]().
- **Tokenization**: Encodes the text using `tokenizer.encode` and adds BOS/EOS tokens [torchtune/datasets/_text_completion.py:70]().
- **Label Shifting**: Labels are shifted by 1 from the logits for causal language modeling [torchtune/datasets/_text_completion.py:78-79]().

### Configuration
```yaml
dataset:
  _component_: torchtune.datasets.text_completion_dataset
  source: allenai/c4
  column: text
  packed: False
  split: train
```

Sources: [torchtune/datasets/_text_completion.py:18-81](), [torchtune/datasets/_text_completion.py:137-146]()

---

## Preference Datasets

`PreferenceDataset` is used for techniques like DPO or RLHF. It requires the dataset to have "chosen" and "rejected" model responses.

### Data Flow
1.  **Message Transform**: Extracts prompt and chosen/rejected columns into `Message` format [torchtune/datasets/_preference.py:44-46]().
2.  **Tokenization**: Uses `tokenizer.tokenize_messages` on both the chosen and rejected paths [torchtune/datasets/_preference.py:136-149]().
3.  **Masking**: Uses `CROSS_ENTROPY_IGNORE_IDX` to mask non-assistant tokens in the labels [torchtune/datasets/_preference.py:141]().

Sources: [torchtune/datasets/_preference.py:19-97](), [torchtune/datasets/_preference.py:131-155]()

---

## Supervised Fine-Tuning (SFT) Datasets

The `SFTDataset` is the primary class for instruct, chat, tool, or multimodal data.

### SFTTransform Pipeline
The core of `SFTDataset` is the `SFTTransform`, which sequences two main operations:
-   **message_transform**: Standardizes raw samples into a list of `Message` objects [torchtune/datasets/_sft.py:147-148]().
-   **model_transform**: Applies model-specific tokenization and modality-specific transforms (e.g., image tiling) [torchtune/datasets/_sft.py:149-150]().

```mermaid
graph LR
    subgraph "SFTTransform"
        RAW["Raw Sample<br/>(Dict)"]
        MT["Message Transform<br/>(To List[Message])"]
        MODT["Model Transform<br/>(To Tokens/Masks)"]
    end
    
    RAW --> MT
    MT --> MODT
    MODT --> OUT["Dataset Output<br/>(tokens, labels, ...)"]
```

Sources: [torchtune/datasets/_sft.py:19-79](), [torchtune/datasets/_sft.py:133-154]()

---

## Creating a Custom Dataset Builder

When built-in builders don't fit, you can implement a custom builder function that returns an `SFTDataset` or `TextCompletionDataset`.

### Example: Custom SFT Dataset
```python
from torchtune.datasets import SFTDataset
from torchtune.modules.transforms import Transform

class MyMessageTransform(Transform):
    def __call__(self, sample):
        # Custom logic to extract messages
        return {"messages": [Message(role="user", content=sample["q"]), 
                            Message(role="assistant", content=sample["a"])]}

def my_custom_dataset(tokenizer, source, **kwargs):
    return SFTDataset(
        source=source,
        message_transform=MyMessageTransform(),
        model_transform=tokenizer,
        **kwargs
    )
```

Sources: [torchtune/datasets/_sft.py:101-131](), [tests/torchtune/datasets/test_sft_dataset.py:18-22]()

---

## Dataset Configuration Reference

### Common Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tokenizer` | ModelTokenizer | Tokenizer instance used for encoding [torchtune/datasets/_text_completion.py:52](). |
| `source` | str | Path to HF repository or local file type [torchtune/datasets/_sft.py:81](). |
| `packed` | bool | Whether to pack samples to `max_seq_len` [torchtune/datasets/_text_completion.py:113](). |
| `filter_fn` | Callable | Optional function to filter data before processing [torchtune/datasets/_text_completion.py:57](). |
| `train_on_input` | bool | If False, masks user prompt tokens in labels [tests/torchtune/datasets/test_instruct_dataset.py:21](). |

### Integration with HuggingFace
torchtune passes `**load_dataset_kwargs` directly to the underlying HuggingFace `load_dataset` call, allowing for parameters like `data_files`, `data_dir`, or `revision`.

Sources: [torchtune/datasets/_text_completion.py:38-40](), [torchtune/datasets/_sft.py:96-98](), [torchtune/datasets/_preference.py:94-96]()

---

## Summary

Custom datasets in torchtune leverage a modular architecture:
-   **Generic Builders** (`instruct_dataset`, `chat_dataset`) handle standard formats.
-   **Base Classes** (`SFTDataset`, `TextCompletionDataset`, `PreferenceDataset`) provide the core logic for different training paradigms.
-   **Aggregation** (`ConcatDataset`) enables multi-source training.
-   **Transformation** (`MessageTransform`, `ModelTransform`) separates data parsing from model-specific tokenization.

Sources: [torchtune/datasets/__init__.py:27-47](), [docs/source/api_ref_datasets.rst:42-73]()

---

# Page: Multimodal Datasets

# Multimodal Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/basics/model_transforms.rst](docs/source/basics/model_transforms.rst)
- [docs/source/basics/multimodal_datasets.rst](docs/source/basics/multimodal_datasets.rst)
- [tests/assets/rgb_pytorch.png](tests/assets/rgb_pytorch.png)
- [tests/assets/vqa_tiny.json](tests/assets/vqa_tiny.json)
- [tests/torchtune/data/test_collate.py](tests/torchtune/data/test_collate.py)
- [tests/torchtune/datasets/multimodal/test_llava_instruct_dataset.py](tests/torchtune/datasets/multimodal/test_llava_instruct_dataset.py)
- [tests/torchtune/datasets/multimodal/test_multimodal_chat_dataset.py](tests/torchtune/datasets/multimodal/test_multimodal_chat_dataset.py)
- [tests/torchtune/datasets/multimodal/test_the_cauldron_dataset.py](tests/torchtune/datasets/multimodal/test_the_cauldron_dataset.py)
- [tests/torchtune/datasets/multimodal/test_vqa_dataset.py](tests/torchtune/datasets/multimodal/test_vqa_dataset.py)
- [tests/torchtune/models/clip/test_clip_image_transform.py](tests/torchtune/models/clip/test_clip_image_transform.py)
- [tests/torchtune/models/flamingo/test_flamingo_decoder.py](tests/torchtune/models/flamingo/test_flamingo_decoder.py)
- [tests/torchtune/models/flamingo/test_flamingo_encoder.py](tests/torchtune/models/flamingo/test_flamingo_encoder.py)
- [tests/torchtune/modules/transforms/test_transforms.py](tests/torchtune/modules/transforms/test_transforms.py)
- [torchtune/data/_collate.py](torchtune/data/_collate.py)
- [torchtune/datasets/multimodal/__init__.py](torchtune/datasets/multimodal/__init__.py)
- [torchtune/datasets/multimodal/_llava_instruct.py](torchtune/datasets/multimodal/_llava_instruct.py)
- [torchtune/datasets/multimodal/_multimodal.py](torchtune/datasets/multimodal/_multimodal.py)
- [torchtune/datasets/multimodal/_the_cauldron.py](torchtune/datasets/multimodal/_the_cauldron.py)
- [torchtune/datasets/multimodal/_vqa.py](torchtune/datasets/multimodal/_vqa.py)
- [torchtune/models/clip/_transform.py](torchtune/models/clip/_transform.py)
- [torchtune/models/clip/inference/_transform.py](torchtune/models/clip/inference/_transform.py)
- [torchtune/models/llama3_2_vision/_transform.py](torchtune/models/llama3_2_vision/_transform.py)
- [torchtune/modules/transforms/_transforms.py](torchtune/modules/transforms/_transforms.py)
- [torchtune/modules/transforms/vision_utils/pad_dim_to_size.py](torchtune/modules/transforms/vision_utils/pad_dim_to_size.py)

</details>



Multimodal datasets in torchtune enable training Vision-Language Models (VLMs) by combining text and image data. The codebase provides structured builders for popular datasets, specialized image transformations for tiling and padding, and a unified `model_transform` pipeline to synchronize text tokenization with vision processing.

## High-Level Data Flow

The multimodal data pipeline transforms raw dataset samples (images and text) into tensors ready for the model. This involves converting raw rows into a list of `Message` objects, applying model-specific transforms (tokenization and image tiling), and finally collating them into batches with appropriate padding and masks.

### From Sample to Batch

Title: Multimodal Data Transformation Pipeline
```mermaid
graph TD
    subgraph Dataset_Loading ["Dataset Loading"]
        A["Raw Sample (HF/Local)"] --> B["Message Transform"]
        B --> C["List[Message]"]
    end

    subgraph Model_Transform ["Model Transform (Llama3VisionTransform)"]
        C --> D["Tokenizer"]
        C --> E["CLIPImageTransform"]
        D --> F["Tokens & Labels"]
        E --> G["Tiled Images & Aspect Ratio"]
        F & G --> H["VisionCrossAttentionMask"]
        H --> I["Encoder Mask"]
    end

    subgraph Collation ["Collation"]
        I & F & G --> J["padded_collate_tiled_images_and_mask"]
        J --> K["Batched Tensors (B, L)"]
    end

    style A fill:none,stroke-width:2px
    style K fill:none,stroke-width:2px
```
Sources: [torchtune/datasets/multimodal/_the_cauldron.py:14-121](), [torchtune/models/llama3_2_vision/_transform.py:18-106](), [torchtune/data/_collate.py:228-250]()

## Multimodal Dataset Builders

torchtune provides high-level functions to load and format multimodal data. These builders typically return an `SFTDataset` configured with a `model_transform`.

| Builder | Description | Format |
| :--- | :--- | :--- |
| `multimodal_chat_dataset` | Generic builder for text+image conversations. | ShareGPT |
| `the_cauldron_dataset` | Support for the "The Cauldron" family of VQA datasets. | The Cauldron |
| `llava_instruct_dataset` | Specifically for LLaVA-Instruct-150K with COCO images. | ShareGPT |

### Multimodal Message Construction
The `TheCauldronToMessages` class demonstrates how multimodal messages are constructed. Images are typically prepended to the first user message as specific content types within a `Message` object [torchtune/datasets/multimodal/_the_cauldron.py:89-121]().

Sources: [torchtune/datasets/multimodal/_multimodal.py:15-142](), [torchtune/datasets/multimodal/_the_cauldron.py:124-174](), [torchtune/datasets/multimodal/_llava_instruct.py:15-142]()

## Vision Transforms and Tiling

To handle high-resolution images without losing detail or distorting aspect ratios, torchtune uses a tiling strategy via `CLIPImageTransform`.

### CLIPImageTransform Logic
The transform calculates the "best fit" canvas based on supported resolutions and the image's aspect ratio [torchtune/models/clip/_transform.py:28-50]().
1.  **Resolution Selection**: It picks a resolution from `possible_resolutions` that minimizes downscaling [torchtune/models/clip/_transform.py:106-122]().
2.  **Resize and Pad**: The image is resized to fit within the chosen canvas and padded to fill it [torchtune/models/clip/_transform.py:157-174]().
3.  **Tiling**: The padded image is broken into `tile_size x tile_size` blocks using `tile_crop` [torchtune/models/clip/_transform.py:138-140]().

The output shape is typically `(num_tiles, channels, tile_size, tile_size)` [torchtune/models/clip/_transform.py:88-89]().

Sources: [torchtune/models/clip/_transform.py:26-105](), [torchtune/models/clip/_transform.py:142-178]()

## The Model Transform Pipeline

The `model_transform` (e.g., `Llama3VisionTransform`) acts as the orchestrator for all modality-specific processing.

### Component Association

Title: Model Transform Entity Mapping
```mermaid
classDiagram
    class Llama3VisionTransform {
        +tokenizer: Llama3Tokenizer
        +transform_image: CLIPImageTransform
        +xattn_mask: VisionCrossAttentionMask
        +__call__(sample)
    }
    class Llama3Tokenizer {
        +tokenize_messages()
    }
    class CLIPImageTransform {
        +__call__(image)
    }
    class VisionCrossAttentionMask {
        +__call__(tokens, images)
    }

    Llama3VisionTransform *-- Llama3Tokenizer : "Text processing"
    Llama3VisionTransform *-- CLIPImageTransform : "Image tiling"
    Llama3VisionTransform *-- VisionCrossAttentionMask : "Attention logic"
```
Sources: [torchtune/models/llama3_2_vision/_transform.py:18-97](), [torchtune/modules/transforms/_transforms.py:24-60]()

### Vision Cross-Attention Masking
The `VisionCrossAttentionMask` computes which text tokens attend to which image tokens. It follows the Flamingo-style interleaved structure where text tokens attend to the image immediately preceding them [torchtune/modules/transforms/_transforms.py:24-52](). It calculates intervals based on the `image_token_id` found in the tokenized sequence [torchtune/modules/transforms/_transforms.py:72-122]().

Sources: [torchtune/modules/transforms/_transforms.py:124-160](), [torchtune/models/llama3_2_vision/_transform.py:93-97]()

## Collation and Padding

Multimodal batches require complex collation because images can have a variable number of tiles and text sequences have variable lengths.

### `padded_collate_tiled_images_and_mask`
This specialized collator handles the `encoder_input` (images and aspect ratios) and `encoder_mask` generated by the model transform [torchtune/data/_collate.py:228-250]().

*   **Tokens/Labels**: Standard right or left padding using `padding_idx` and `ignore_idx` [torchtune/data/_collate.py:252-271]().
*   **Images**: Tiled images are flattened and padded to the maximum number of tiles present in the batch [torchtune/data/_collate.py:273-286]().
*   **Encoder Masks**: Cross-attention masks are padded to match the maximum text sequence length and maximum image sequence length (tiles * patches) [torchtune/data/_collate.py:288-305]().

Sources: [torchtune/data/_collate.py:228-314](), [tests/torchtune/data/test_collate.py:126-188]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [docs/source/api_ref_utilities.rst](docs/source/api_ref_utilities.rst)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py](torchtune/modules/low_precision/_register_nf4_dispatch_ops.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)
- [torchtune/utils/__init__.py](torchtune/utils/__init__.py)

</details>



This page documents the supporting utilities and infrastructure components in torchtune that enable training workflows. These utilities provide foundational services including device management, logging, precision handling, seed management, and version checking.

**Scope**: This page covers core utility functions and helper modules. For specific subsystems, see:
- Metric logging systems: [Metric Logging](#9.1)
- Device and precision management: [Device and Precision Management](#9.2)
- Distributed training utilities: [Parallelism Strategies](#5.1)
- Memory optimization utilities: [Memory Optimizations](#5.2)
- Checkpointing infrastructure: [Checkpointing System](#6)

---

## Overview of Utility Modules

torchtune organizes utilities across two main modules:

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `torchtune.utils` | Core utilities for device, logging, versioning | Device management, logger factory, version checking |
| `torchtune.training` | Training-specific utilities | Precision, seed, profiling, pooling helpers |

**Architecture**: Utility modules provide stateless helper functions and factory methods. They are designed to be imported directly by recipes and other components without creating circular dependencies.

### Natural Language to Code Entity Space: Utility Organization

```mermaid
graph TB
    subgraph "torchtune.utils"
        DEVICE["_device.py<br/>get_device, batch_to_device<br/>get_world_size_and_rank"]
        LOGGING["_logging.py<br/>get_logger, log_rank_zero<br/>deprecated"]
        VERSION["_version.py<br/>torch_version_ge"]
    end
    
    subgraph "torchtune.training"
        PRECISION["precision.py<br/>get_dtype, set_default_dtype<br/>validate_expected_param_dtype"]
        SEED["seed.py<br/>set_seed"]
        POOLING["pooling.py<br/>get_unmasked_sequence_lengths"]
        PROFILER["_profiler.py<br/>setup_torch_profiler"]
        MODEL_UTIL["_model_util.py<br/>disable_dropout"]
    end
    
    subgraph "Child Pages (Detailed Coverage)"
        METRIC_LOG["Metric Logging<br/>Page 9.1"]
        DEVICE_PREC["Device & Precision<br/>Page 9.2"]
    end
    
    RECIPES["Recipes"] --> DEVICE
    RECIPES --> LOGGING
    RECIPES --> PRECISION
    RECIPES --> SEED
    
    DEVICE -.Detail in.-> DEVICE_PREC
    PRECISION -.Detail in.-> DEVICE_PREC
    LOGGING -.Detail in.-> METRIC_LOG
```

Sources: [torchtune/utils/__init__.py:7-31](), [torchtune/training/__init__.py:6-154]()

---

## Logging Infrastructure

torchtune provides a comprehensive logging system with utilities for creating loggers, rank-aware logging, and deprecation warnings.

### Logger Factory

The `get_logger()` function creates Python loggers with consistent formatting:

```mermaid
graph LR
    FACTORY["get_logger(name)"]
    CONFIG["Logger Configuration<br/>- Format: timestamp + level<br/>- Handler: StreamHandler<br/>- Level: INFO/DEBUG"]
    LOGGER["Python Logger<br/>ready to use"]
    
    FACTORY --> CONFIG
    CONFIG --> LOGGER
```

**Key Functions**:
- `get_logger(name, level="INFO")` - Creates a configured logger instance [torchtune/utils/_logging.py:15]()
- `log_rank_zero(logger, msg, level)` - Logs only on rank 0 in distributed training [torchtune/utils/_logging.py:15]()
- `log_once(logger, msg, level)` - Logs a message only once per process [torchtune/utils/_logging.py:15]()
- `deprecated(msg)` - Decorator to mark functions/classes as deprecated [torchtune/utils/_logging.py:15]()

**Usage Pattern**: Recipes typically create module-level loggers:
```python
from torchtune.utils import get_logger
_log = get_logger(__name__)
```

Sources: [torchtune/utils/__init__.py:15](), [torchtune/training/_distributed.py:47]()

---

## Version Checking Utilities

torchtune includes version comparison utilities to handle PyTorch version-specific features.

### torch_version_ge

```mermaid
graph TB
    INPUT["torch_version_ge(version_str)"]
    CHECK{"Parse & Compare<br/>Current vs Target"}
    RESULT_TRUE["Returns True<br/>Feature available"]
    RESULT_FALSE["Returns False<br/>Feature unavailable"]
    
    INPUT --> CHECK
    CHECK -->|">="| RESULT_TRUE
    CHECK -->|"<"| RESULT_FALSE
```

**Purpose**: Enables conditional logic based on PyTorch version for API compatibility.

**Example**: The distributed state dict API check in `_distributed.py`:
```python
_DISTRIBUTED_STATE_DICT_API_IS_AVAILABLE = (
    "dev" not in torch_version and torch_version_ge("2.6.0")
) or ("dev" in torch_version and torch_version.split("dev")[1] >= "20241220")
```

This pattern allows graceful degradation when newer PyTorch features are unavailable.

Sources: [torchtune/training/_distributed.py:50-55](), [torchtune/utils/__init__.py:17]()

---

## Seed Management

Deterministic training requires consistent random seed initialization across all random number generators.

### set_seed Function

The `set_seed()` utility initializes seeds for:
- Python's `random` module
- NumPy random state
- PyTorch CPU random state
- PyTorch CUDA random state (all devices)

```mermaid
graph TD
    SET_SEED["set_seed(seed)"]
    PYTHON["random.seed(seed)"]
    NUMPY["np.random.seed(seed)"]
    TORCH_CPU["torch.manual_seed(seed)"]
    TORCH_CUDA["torch.cuda.manual_seed_all(seed)"]
    
    SET_SEED --> PYTHON
    SET_SEED --> NUMPY
    SET_SEED --> TORCH_CPU
    SET_SEED --> TORCH_CUDA
```

**Usage in Recipes**: Called during setup to ensure reproducibility:
```python
from torchtune.training import set_seed
set_seed(seed=cfg.seed)
```

Sources: [torchtune/training/__init__.py:82](), [torchtune/training/seed.py:1-25]()

---

## Profiling Infrastructure

torchtune provides utilities for PyTorch profiler integration to analyze performance bottlenecks.

### setup_torch_profiler

```mermaid
graph TB
    CONFIG["Profiler Config<br/>- activities<br/>- schedule<br/>- output_dir"]
    SETUP["setup_torch_profiler(cfg)"]
    PROFILER["torch.profiler.profile<br/>Context Manager"]
    DUMMY["DummyProfiler<br/>No-op Context"]
    
    CONFIG --> SETUP
    SETUP -->|Enabled| PROFILER
    SETUP -->|Disabled| DUMMY
```

**Default Settings**:
- `DEFAULT_PROFILER_ACTIVITIES` - CPU and CUDA activities [torchtune/training/_profiler.py:35]()
- `DEFAULT_SCHEDULE` - Wait=5, warmup=5, active=2, repeat=1 [torchtune/training/_profiler.py:36]()
- `DEFAULT_TRACE_OPTS` - Chrome trace export options [torchtune/training/_profiler.py:37]()
- `DEFAULT_PROFILE_DIR` - "./profiling_outputs" [torchtune/training/_profiler.py:34]()

**Profiler Key**: Config key `PROFILER_KEY = "_profiler"` identifies profiler config sections [torchtune/training/_profiler.py:39]().

Sources: [torchtune/training/__init__.py:33-41](), [torchtune/training/_profiler.py:1-150]()

---

## Helper Utilities

### Pooling Utilities

**get_unmasked_sequence_lengths**: Computes actual sequence lengths by counting non-padding tokens. Used for pooling operations in classification tasks.

```mermaid
graph LR
    INPUT["Input IDs<br/>+ Padding Mask"]
    COUNT["Count<br/>Non-masked Tokens"]
    OUTPUT["Sequence Lengths<br/>Per Sample"]
    
    INPUT --> COUNT
    COUNT --> OUTPUT
```

Sources: [torchtune/training/pooling.py:1-20](), [torchtune/training/__init__.py:75]()

### Model Utilities

**disable_dropout**: Disables all dropout layers in a model. Useful for evaluation or when dropout is controlled separately.

```mermaid
graph TB
    MODEL["Model<br/>with Dropout Layers"]
    TRAVERSE["Traverse Modules"]
    DISABLE["Set p=0 for<br/>nn.Dropout modules"]
    RESULT["Model with<br/>Disabled Dropout"]
    
    MODEL --> TRAVERSE
    TRAVERSE --> DISABLE
    DISABLE --> RESULT
```

Sources: [torchtune/training/_model_util.py:1-20](), [torchtune/training/__init__.py:32]()

---

## Gradient Scaling Utilities

For mixed precision training without autocast, manual gradient scaling may be required.

### Gradient Scaling Functions

```mermaid
graph LR
    GRADS["Gradients<br/>model.parameters()"]
    SCALE_["scale_grads_()<br/>In-place scaling"]
    SCALE["scale_grads()<br/>Returns scaled grads"]
    OUTPUT["Scaled Gradients"]
    
    GRADS --> SCALE_
    GRADS --> SCALE
    SCALE_ --> OUTPUT
    SCALE --> OUTPUT
```

**Functions**:
- `scale_grads_(grads, scale_factor)` - In-place gradient scaling [torchtune/training/_grad_scaler.py:31]()
- `scale_grads(grads, scale_factor)` - Returns new scaled gradients [torchtune/training/_grad_scaler.py:31]()

Sources: [torchtune/training/_grad_scaler.py:1-40](), [torchtune/training/__init__.py:31]()

---

## Distributed Utilities (Core Functions)

While detailed distributed training is covered in [Parallelism Strategies](#5.1), core helper functions are managed here.

### World Size and Rank

```mermaid
graph TB
    CHECK{"torch.distributed<br/>initialized?"}
    DIST["dist.get_world_size()<br/>dist.get_rank()"]
    SINGLE["world_size=1<br/>rank=0"]
    RESULT["(world_size, rank)"]
    
    CHECK -->|Yes| DIST
    CHECK -->|No| SINGLE
    DIST --> RESULT
    SINGLE --> RESULT
```

**Function**: `get_world_size_and_rank()` returns `(world_size, rank)` tuple, handling both distributed and single-device cases [torchtune/training/_distributed.py:306-317]().

Sources: [torchtune/training/_distributed.py:306-317](), [torchtune/utils/__init__.py:13]()

### is_distributed

Checks if environment is configured for distributed training by verifying `MASTER_PORT`, `MASTER_ADDR`, `WORLD_SIZE`, and `RANK` environment variables [torchtune/training/_distributed.py:184-205]().

Sources: [torchtune/training/_distributed.py:184-205]()

---

## Tensor Management

### Natural Language to Code Entity Space: Infrastructure Operations

| Operation | Code Entity | Description |
|-----------|-------------|-------------|
| Broadcast | `_broadcast_tensor` | Broadcasts tensors across ranks, handling device-specific backends (NCCL, XCCL, HCCL) [torchtune/training/_distributed.py:207-231]() |
| Threading | `set_torch_num_threads` | Optimizes CPU thread usage by setting `torch.set_num_threads` based on `os.cpu_count()` and GPU count [torchtune/training/_distributed.py:286-300]() |
| Backend | `get_distributed_backend` | Detects hardware and returns `nccl`, `gloo`, `xccl`, or `hccl` [torchtune/training/_distributed.py:233-260]() |
| Memory Stats | `VALID_BACKENDS_FOR_MEMORY_STATS` | Defines backends (`cuda`, `xpu`, `npu`, `hpu`) supporting memory profiling [torchtune/training/_distributed.py:58]() |

### NF4 Tensor Dispatch

For QLoRA and low-precision operations, torchtune implements custom dispatch logic for `NF4Tensor`.

**clone**: Implemented via `to_nf4(args[0][0].get_original_weight())` to handle cloning of quantized weights [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py:11-20]().

Sources: [torchtune/training/_distributed.py:207-300](), [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py:11-20]()

---

## Integration with Recipes

Utilities are designed for seamless integration into recipe workflows:

```mermaid
sequenceDiagram
    participant Recipe
    participant Utils as "torchtune.utils"
    participant Training as "torchtune.training"
    
    Recipe->>Utils: get_logger(__name__)
    Recipe->>Utils: get_device(device_type)
    Recipe->>Training: set_seed(cfg.seed)
    Recipe->>Training: set_default_dtype(dtype)
    Recipe->>Utils: get_world_size_and_rank()
    
    Note over Recipe,Training: Setup Phase Complete
    
    loop Training Loop
        Recipe->>Utils: batch_to_device(batch, device)
        Recipe->>Utils: log_rank_zero(logger, msg)
    end
```

**Pattern**: Utilities are imported and called during recipe setup and used throughout training loops. They provide foundational services without introducing complex state management.

Sources: [torchtune/training/__init__.py:1-155](), [torchtune/utils/__init__.py:1-32]()

---

# Page: Metric Logging

# Metric Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/img/comet_torchtune_project.png](docs/source/_static/img/comet_torchtune_project.png)
- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [docs/source/deep_dives/comet_logging.rst](docs/source/deep_dives/comet_logging.rst)
- [docs/source/deep_dives/wandb_logging.rst](docs/source/deep_dives/wandb_logging.rst)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)

</details>



## Purpose and Scope

This document covers the metric logging infrastructure in torchtune, which provides a unified interface for logging training metrics to various backends during model fine-tuning. The metric logging system enables tracking of scalars like loss, learning rate, memory usage, and other training statistics across different logging platforms.

For information about checkpointing and saving model state, see [Checkpointing System](6.1). For information about distributed training coordination, see [Parallelism Strategies](5.1).

**Sources:** [torchtune/training/metric_logging.py:1-600](), [docs/source/api_ref_training.rst:89-106]()

---

## System Architecture

The metric logging system in torchtune is built around a protocol-based design that allows recipes to log metrics to multiple backends without changing code. All loggers implement the `MetricLoggerInterface` protocol, ensuring consistent behavior across different logging platforms.

### Logger Class Hierarchy

```mermaid
graph TB
    Interface["MetricLoggerInterface<br/>(Protocol)"]
    Disk["DiskLogger<br/>txt/jsonl files"]
    Stdout["StdoutLogger<br/>console output"]
    WandB["WandBLogger<br/>wandb.ai"]
    TB["TensorBoardLogger<br/>TensorBoard"]
    Comet["CometLogger<br/>comet.com"]
    MLFlow["MLFlowLogger<br/>mlflow"]
    
    Interface -.implements.-> Disk
    Interface -.implements.-> Stdout
    Interface -.implements.-> WandB
    Interface -.implements.-> TB
    Interface -.implements.-> Comet
    Interface -.implements.-> MLFlow
    
    Disk --> File["log_{timestamp}.txt<br/>or .jsonl"]
    WandB --> WandBAPI["wandb Python API"]
    TB --> TBWriter["torch.utils.tensorboard<br/>SummaryWriter"]
    Comet --> CometAPI["comet_ml Python API"]
    MLFlow --> MLFlowAPI["mlflow Python API"]
```

**Sources:** [torchtune/training/metric_logging.py:80-121](), [torchtune/training/metric_logging.py:123-550]()

---

## MetricLoggerInterface Protocol

The `MetricLoggerInterface` defines the contract that all metric loggers must implement. It is defined as a Python `Protocol` to enable structural subtyping.

### Core Methods

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `log()` | `name: str, data: Scalar, step: int` | Log a single scalar value |
| `log_dict()` | `payload: Mapping[str, Scalar], step: int` | Log multiple scalar values at once |
| `log_config()` | `config: DictConfig` | Save the training configuration |
| `close()` | None | Close log resources and flush buffers |

The `Scalar` type is defined as `Union[torch.Tensor, ndarray, int, float]`, allowing flexible input types.

**Sources:** [torchtune/training/metric_logging.py:80-121](), [torchtune/training/metric_logging.py:22]()

---

## Available Loggers

### DiskLogger

Logs metrics to local disk in either text (`.txt`) or JSON Lines (`.jsonl`) format. This is the default logger in most torchtune configs.

**Key Features:**
- Creates timestamped log files: `log_{unixtimestamp}.{txt|jsonl}` [torchtune/training/metric_logging.py:156-157]()
- Supports two output formats controlled by `output_fmt` parameter [torchtune/training/metric_logging.py:150-154]()
- Thread-unsafe (single process only) [torchtune/training/metric_logging.py:135]()
- Automatically creates log directory if missing [torchtune/training/metric_logging.py:149]()

**Configuration Example:**
```yaml
metric_logger:
  _component_: torchtune.training.metric_logging.DiskLogger
  log_dir: /tmp/training/logs
  output_fmt: txt  # or "jsonl"
```

**Output Format (txt):**
```
Step 0 | loss:1.943998098373413
Step 1 | loss:1.892341232142857 lr:0.0001
```

**Output Format (jsonl):**
```json
{"step": 0, "loss": 1.943998098373413}
{"step": 1, "loss": 1.892341232142857, "lr": 0.0001}
```

**Sources:** [torchtune/training/metric_logging.py:123-207]()

---

### StdoutLogger

Logs metrics directly to standard output (console). Useful for debugging or when output is captured by external logging systems.

**Key Features:**
- No file I/O overhead
- Immediate visibility during training
- Flushes on close

**Configuration Example:**
```yaml
metric_logger:
  _component_: torchtune.training.metric_logging.StdoutLogger
```

**Sources:** [torchtune/training/metric_logging.py:209-229]()

---

### WandBLogger

Integrates with Weights & Biases (wandb.ai) for experiment tracking and visualization.

**Key Features:**
- Automatic run tracking and organization
- Supports project, entity, and group organization
- Automatically labels runs with `repo="torchtune"`
- Defines `global_step` as default x-axis metric
- Only rank 0 logs in distributed training [torchtune/training/metric_logging.py:293]()

**Configuration Example:**
```yaml
metric_logger:
  _component_: torchtune.training.metric_logging.WandBLogger
  project: my_llama_finetune
  entity: my_team
  group: experiment_v1
  log_dir: /tmp/wandb
```

**Important Notes:**
- Requires `wandb` package: `pip install wandb` [docs/source/deep_dives/wandb_logging.rst:33]()
- Requires authentication: `wandb login` [docs/source/deep_dives/wandb_logging.rst:39]()
- Checks if `wandb.run` already exists to avoid duplicate initialization [torchtune/training/metric_logging.py:293]()
- Saves configs to wandb artifacts using `wandb.save()` [torchtune/training/metric_logging.py:321]()

**Sources:** [torchtune/training/metric_logging.py:231-348](), [docs/source/deep_dives/wandb_logging.rst:1-98]()

---

### TensorBoardLogger

Logs metrics to TensorBoard format for visualization with TensorBoard.

**Key Features:**
- Uses `torch.utils.tensorboard.SummaryWriter` [torchtune/training/metric_logging.py:365]()
- Creates event files in specified log directory [torchtune/training/metric_logging.py:365]()
- Supports scalar logging via the standard interface [torchtune/training/metric_logging.py:372]()

**Configuration Example:**
```yaml
metric_logger:
  _component_: torchtune.training.metric_logging.TensorBoardLogger
  log_dir: /tmp/tensorboard_logs
```

**Sources:** [torchtune/training/metric_logging.py:351-400]()

---

### CometLogger

Integrates with Comet ML for experiment tracking.

**Key Features:**
- Uses `comet_ml.start()` for experiment initialization [torchtune/training/metric_logging.py:438]()
- Supports both online and offline modes
- Logs parameters and metrics separately
- Flattens nested config dictionaries [torchtune/training/metric_logging.py:456]()

**Configuration Example:**
```yaml
metric_logger:
  _component_: torchtune.training.metric_logging.CometLogger
  project: my_project
  workspace: my_workspace
  api_key: ${oc.env:COMET_API_KEY}
```

**Sources:** [torchtune/training/metric_logging.py:403-485](), [docs/source/deep_dives/comet_logging.rst:1-61]()

---

### MLFlowLogger

Integrates with MLFlow for experiment tracking and model registry.

**Key Features:**
- Uses `mlflow.start_run()` for run management [torchtune/training/metric_logging.py:515]()
- Supports experiment organization
- Logs artifacts and parameters
- Flattens nested configs using `flatten_dict()` [torchtune/training/metric_logging.py:533]()

**Configuration Example:**
```yaml
metric_logger:
  _component_: torchtune.training.metric_logging.MLFlowLogger
  tracking_uri: file:///tmp/mlruns
  experiment_name: llama_finetuning
```

**Sources:** [torchtune/training/metric_logging.py:488-550]()

---

## Configuration and Instantiation Flow

The metric logger is instantiated as part of the recipe setup process using torchtune's configuration system.

```mermaid
graph LR
    YAML["Recipe Config YAML<br/>metric_logger:<br/>_component_: ..."]
    Parse["@config.parse<br/>decorator"]
    DictCfg["OmegaConf<br/>DictConfig"]
    Instantiate["config.instantiate()"]
    Logger["Logger Instance<br/>(e.g., DiskLogger)"]
    Recipe["Recipe setup()<br/>method"]
    
    YAML --> Parse
    Parse --> DictCfg
    DictCfg --> Instantiate
    Instantiate --> Logger
    Logger --> Recipe
    
    Recipe --> Train["Training Loop"]
    Train --> LogMethod["logger.log()<br/>logger.log_dict()"]
    Train --> Close["logger.close()"]
```

**Sources:** [torchtune/training/metric_logging.py:27-50]()

---

## Usage in Training Recipes

### Single Metric Logging

Recipes log individual metrics using the `log()` method during training:

```python
# Example usage in training loop
self._metric_logger.log(
    name="loss", 
    data=loss.item(), 
    step=self.global_step
)
```

### Batch Metric Logging

For efficiency, multiple metrics can be logged at once using `log_dict()`:

```python
# Log multiple metrics at once
metrics = {
    "loss": loss.item(),
    "lr": self._optimizer.param_groups[0]["lr"],
    "grad_norm": grad_norm,
}
self._metric_logger.log_dict(
    payload=metrics,
    step=self.global_step
)
```

**Sources:** [torchtune/training/metric_logging.py:83-95](), [torchtune/training/metric_logging.py:106-113]()

---

## Distributed Training Considerations

In distributed training scenarios, torchtune follows these conventions:

### Rank-Based Logging

```mermaid
graph TB
    subgraph "Distributed Training"
        R0["Rank 0<br/>(Main Process)"]
        R1["Rank 1"]
        R2["Rank 2"]
        Rn["Rank N"]
    end
    
    R0 --> Logger["Metric Logger<br/>logs metrics"]
    R1 --> NoLog["No logging"]
    R2 --> NoLog
    Rn --> NoLog
    
    Logger --> Backend["WandB/TensorBoard/etc."]
```

Most loggers (especially `WandBLogger`) check the process rank and only log from rank 0:

```python
# From WandBLogger
_, self.rank = get_world_size_and_rank()

if self._wandb.run is None and self.rank == 0:
    run = self._wandb.init(...)
```

This prevents duplicate logs and conflicts when multiple processes try to write to the same backend.

**Sources:** [torchtune/training/metric_logging.py:286-296](), [torchtune/training/_distributed.py:184-203]()

---

## Helper Utilities

### Config Saving

The `save_config()` function saves OmegaConf configurations to YAML format:

```python
def save_config(config: DictConfig) -> Path:
    """
    Save the OmegaConf configuration to a YAML file at 
    {config.output_dir}/torchtune_config.yaml
    """
    output_dir = Path(config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_config_fname = output_dir / "torchtune_config.yaml"
    OmegaConf.save(config, output_config_fname)
    return output_config_fname
```

This is called by all loggers in their `log_config()` implementation.

**Sources:** [torchtune/training/metric_logging.py:27-50]()

---

### Dictionary Flattening

The `flatten_dict()` utility recursively flattens nested dictionaries for logging systems that don't support nested structures:

```python
def flatten_dict(d: dict[str, Any], *, sep: str = ".", parent_key: str = ""):
    """
    Recursively flattens nested dictionaries.
    
    Example:
        flatten_dict({"foo": {"bar": "baz"}, "qux": "quux"}, sep="--")
        # Returns: {"foo--bar": "baz", "qux": "quux"}
    """
```

Used by `CometLogger` and `MLFlowLogger` to convert nested configs into flat key-value pairs.

**Sources:** [torchtune/training/metric_logging.py:52-78]()

---

## Integration with Recipe Lifecycle

The metric logger participates in the full recipe lifecycle:

```mermaid
sequenceDiagram
    participant Recipe
    participant Logger as MetricLogger
    participant Backend as "Logging Backend"
    
    Recipe->>Logger: Instantiate from config
    Recipe->>Logger: log_config(cfg)
    Logger->>Backend: Initialize connection
    
    loop Training Loop
        Recipe->>Recipe: Forward pass
        Recipe->>Recipe: Backward pass
        Recipe->>Logger: log_dict(metrics, step)
        Logger->>Backend: Write metrics
    end
    
    Recipe->>Logger: close()
    Logger->>Backend: Flush buffers
    Logger->>Backend: Close connection
```

**Typical Recipe Pattern:**

1. **Setup Phase:** Logger instantiated via `config.instantiate()` in `setup()` method.
2. **Initialization:** Config logged once with `log_config()`.
3. **Training Loop:** Metrics logged periodically with `log()` or `log_dict()`.
4. **Cleanup:** `close()` called to flush buffers and close connections.

**Sources:** [torchtune/training/metric_logging.py:80-121]()

---

## Memory and Performance Considerations

### DiskLogger I/O

The `DiskLogger` flushes after every write to ensure data persistence:

```python
def log(self, name: str, data: Scalar, step: int) -> None:
    # Write to file
    self._file.write(...)
    self._file.flush()  # Immediate flush
```

This guarantees metrics are saved even if training crashes, but may have performance implications for high-frequency logging.

### Tensor Conversion

All loggers handle tensor conversion automatically:

```python
# From DiskLogger jsonl format
json.dump(
    {"step": step, name: data},
    self._file,
    default=lambda x: x.tolist() if isinstance(x, torch.Tensor) else str(x)
)
```

Tensors are converted to lists or scalars before logging to ensure JSON serialization compatibility.

**Sources:** [torchtune/training/metric_logging.py:165-180](), [torchtune/training/metric_logging.py:169-173]()

---

## Testing Infrastructure

The metric logging system has comprehensive tests covering each logger implementation:

### Test Coverage

| Logger | Test Class | Key Tests |
|--------|-----------|-----------|
| DiskLogger | `TestDiskLogger` | txt/jsonl formats, dict logging [tests/torchtune/training/test_metric_logging.py:33-98]() |
| StdoutLogger | `TestStdoutLogger` | console output capture [tests/torchtune/training/test_metric_logging.py:100-142]() |
| TensorBoardLogger | `TestTensorBoardLogger` | event file parsing [tests/torchtune/training/test_metric_logging.py:144-171]() |
| WandBLogger | `TestWandBLogger` | mocked API calls [tests/torchtune/training/test_metric_logging.py:174-211]() |
| CometLogger | `TestCometLogger` | experiment tracking [tests/torchtune/training/test_metric_logging.py:213-244]() |
| MLFlowLogger | `TestMLFlowLogger` | run management [tests/torchtune/training/test_metric_logging.py:246-289]() |

**Sources:** [tests/torchtune/training/test_metric_logging.py:1-289]()

---

## Error Handling

### Missing Dependencies

Loggers that require external packages handle import errors gracefully:

```python
# From WandBLogger
try:
    import wandb
except ImportError as e:
    raise ImportError(
        "``wandb`` package not found. Please install wandb using "
        "`pip install wandb` to use WandBLogger. "
        "Alternatively, use the ``StdoutLogger``..."
    ) from e
```

This provides clear guidance when dependencies are missing.

**Sources:** [torchtune/training/metric_logging.py:270-276]()

### Log Directory Creation

Loggers automatically create missing directories:

```python
# From DiskLogger
self.log_dir = Path(log_dir)
self.log_dir.mkdir(parents=True, exist_ok=True)
```

This prevents common filesystem errors during training setup.

**Sources:** [torchtune/training/metric_logging.py:148-149]()

---

## API Export

The metric logging classes are exported through the training module and documented in the API reference:

```python
# From torchtune/training/__init__.py
# Loggers are available under the metric_logging namespace
```

**Available Loggers in API Reference:**
- `CometLogger` [docs/source/api_ref_training.rst:100]()
- `WandBLogger` [docs/source/api_ref_training.rst:101]()
- `TensorBoardLogger` [docs/source/api_ref_training.rst:102]()
- `StdoutLogger` [docs/source/api_ref_training.rst:103]()
- `DiskLogger` [docs/source/api_ref_training.rst:104]()
- `MLFlowLogger` [docs/source/api_ref_training.rst:105]()

**Sources:** [torchtune/training/__init__.py:1-154](), [docs/source/api_ref_training.rst:89-106]()

---

# Page: Device and Precision Management

# Device and Precision Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_utilities.rst](docs/source/api_ref_utilities.rst)
- [tests/torchtune/training/test_precision.py](tests/torchtune/training/test_precision.py)
- [tests/torchtune/utils/test_device.py](tests/torchtune/utils/test_device.py)
- [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py](torchtune/modules/low_precision/_register_nf4_dispatch_ops.py)
- [torchtune/training/_profiler.py](torchtune/training/_profiler.py)
- [torchtune/training/memory.py](torchtune/training/memory.py)
- [torchtune/training/precision.py](torchtune/training/precision.py)
- [torchtune/training/seed.py](torchtune/training/seed.py)
- [torchtune/utils/__init__.py](torchtune/utils/__init__.py)
- [torchtune/utils/_device.py](torchtune/utils/_device.py)

</details>



This document covers the device and precision management utilities in torchtune. These utilities handle device detection, hardware-specific setup, tensor placement, low-precision data type support, and performance profiling across the codebase.

**Scope**: This page focuses on low-level utilities for device management (`get_device`, `batch_to_device`), precision handling (`get_dtype`, NF4 support), memory management, and profiler integration. For distributed parallelism strategies like FSDP or Tensor Parallelism, see [Parallelism Strategies](#5.1).

---

## Device Management

torchtune provides utilities that abstract device detection and tensor placement across CPU, CUDA, NPU (Ascend), XPU (Intel), HPU (Habana), and MPS (Metal) backends.

### Device Detection and Support

The `DeviceSupport` enum and related utilities identify available hardware and map them to appropriate communication backends (e.g., NCCL for CUDA/NPU, HCcl for HPU).

```mermaid
graph TD
    subgraph "Hardware Detection Logic"
        START["get_device_support()"]
        CHECK_CUDA{"torch.cuda.is_available()?"}
        CHECK_NPU{"is_npu_available()?"}
        CHECK_HPU{"is_hpu_available()?"}
        CHECK_XPU{"torch.xpu.is_available()?"}
        CHECK_MPS{"torch.mps.is_available()?"}
    end

    subgraph "DeviceSupport Entities"
        CUDA_ENUM["DeviceSupport.CUDA<br/>Backend: nccl"]
        NPU_ENUM["DeviceSupport.NPU<br/>Backend: nccl"]
        HPU_ENUM["DeviceSupport.HPU<br/>Backend: hccl"]
        XPU_ENUM["DeviceSupport.XPU<br/>Backend: ccl"]
        MPS_ENUM["DeviceSupport.MPS<br/>Backend: gloo"]
        CPU_ENUM["DeviceSupport.CPU<br/>Backend: gloo"]
    end

    START --> CHECK_CUDA
    CHECK_CUDA -- Yes --> CUDA_ENUM
    CHECK_CUDA -- No --> CHECK_NPU
    CHECK_NPU -- Yes --> NPU_ENUM
    CHECK_NPU -- No --> CHECK_HPU
    CHECK_HPU -- Yes --> HPU_ENUM
    CHECK_HPU -- No --> CHECK_XPU
    CHECK_XPU -- Yes --> XPU_ENUM
    CHECK_XPU -- No --> CHECK_MPS
    CHECK_MPS -- Yes --> MPS_ENUM
    CHECK_MPS -- No --> CPU_ENUM
```
**Sources**: [torchtune/utils/_device.py:37-60](), [torchtune/utils/_device.py:110-130](), [torchtune/utils/_device.py:221-250]()

### Core Device Utilities

| Function | Role | Implementation Detail |
| :--- | :--- | :--- |
| `get_device` | Returns a `torch.device` | Infers type from env if None; validates `LOCAL_RANK` in distributed runs [torchtune/utils/_device.py:167-191](). |
| `batch_to_device` | In-place tensor movement | Recursively moves dicts/tensors; supports `FlexAttention` `BlockMask` [torchtune/utils/_device.py:194-219](). |
| `get_world_size_and_rank` | Distributed metadata | Returns `(1, 0)` if distributed is not initialized [torchtune/utils/_device.py:24-34](). |
| `get_torch_device_namespace` | Hardware API access | Returns the module (e.g., `torch.cuda` or `torch.npu`) for the current device [torchtune/utils/_device.py:255-275](). |

### Distributed Device Setup
When `get_device` is called in a distributed context, it automatically invokes `_setup_device`. This function retrieves the `LOCAL_RANK` from the environment and calls `set_device` (e.g., `torch.cuda.set_device(local_rank)`) to ensure the process is pinned to the correct hardware index [torchtune/utils/_device.py:75-107]().

**Sources**: [torchtune/utils/_device.py:7-107](), [torchtune/utils/_device.py:167-219]()

---

## Precision Management

torchtune manages floating-point precision through string-to-dtype mapping and hardware capability verification.

### Data Type Resolution
The `get_dtype` function converts configuration strings (e.g., "bf16", "fp32") into `torch.dtype` objects. It includes a critical check for `bfloat16` support via `verify_bf16_support`, which validates CUDA compute capability (>= 8), NCCL version (>= 2.10), or specific NPU/XPU/HPU support [torchtune/training/precision.py:48-123]().

```python
# torchtune/training/precision.py:18-23
PRECISION_STR_TO_DTYPE: dict[str, torch.dtype] = {
    "fp16": torch.float16,
    "bf16": torch.bfloat16,
    "fp32": torch.float32,
    "fp64": torch.float64,
}
```

### Float32 Matrix Multiplication
For models running in `fp32`, `_set_float32_precision` configures the hardware's internal precision for matmuls and convolutions. It sets `torch.set_float32_matmul_precision` and toggles `torch.backends.cudnn.allow_tf32` based on the requested level ("high" vs "highest") [torchtune/training/precision.py:26-46]().

### Context and Validation
- `set_default_dtype`: A context manager that temporarily changes `torch.set_default_dtype` (useful during model initialization) [torchtune/training/precision.py:126-151]().
- `validate_expected_param_dtype`: Ensures all parameters in a model match a target dtype, raising a `ValueError` if a mismatch is found (e.g., accidental `fp32` parameters in a `bf16` recipe) [torchtune/training/precision.py:153-176]().

**Sources**: [torchtune/training/precision.py:1-176]()

---

## Low-Precision NF4 Dispatch

torchtune utilizes `NF4Tensor` (4-bit Normal Float) from `torchao` for memory-efficient fine-tuning (QLoRA). To maintain compatibility with standard PyTorch operations, custom dispatch overrides are registered.

### NF4 Dispatch Logic
The `__torch_dispatch__` mechanism is used to handle operations on quantized tensors. For example, a `clone` operation on an `NF4Tensor` is implemented by dequantizing the original weight and re-quantizing it to ensure a fresh copy [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py:11-20]().

```mermaid
graph LR
    subgraph "NF4 Operation Dispatch"
        OP["torch.ops.aten.clone.default"]
        DISPATCH["_register_nf4_dispatch_ops.py"]
        ORIG["get_original_weight()"]
        REQUANT["to_nf4()"]
    end

    OP --> DISPATCH
    DISPATCH --> ORIG
    ORIG --> REQUANT
    REQUANT --> RESULT["New NF4Tensor"]
```
**Sources**: [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py:1-20]()

---

## Memory Utilities

torchtune provides utilities to manage memory pressure during large-scale training.

### Activation Checkpointing
The `set_activation_checkpointing` utility wraps model layers with `apply_activation_checkpointing`. It supports both a `set` of module types (wrapped via `ModuleWrapPolicy`) or a custom callable policy [torchtune/training/memory.py:26-43]().

### Optimizer-In-Backward
The `OptimizerInBackwardWrapper` is a specialized class for single-device training that manages optimizers whose steps are triggered during the backward pass. It handles state-dict serialization and learning rate scheduler synchronization across multiple per-parameter optimizers [torchtune/training/memory.py:58-184]().

### Training Cleanup
`cleanup_before_training` triggers manual garbage collection and clears the device cache (except for HPU) to maximize available memory before the training loop starts [torchtune/training/memory.py:46-56]().

**Sources**: [torchtune/training/memory.py:26-184]()

---

## Profiler Integration

The `torchtune.training._profiler` module provides a wrapper around `torch.profiler` to simplify performance analysis in recipes.

### Profiler Architecture
The system supports a `DummyProfiler` (no-op) and a full `torch.profiler.profile` setup. The `trace_handler` manages the export of Chrome/TensorBoard traces, memory snapshots, and stack traces [torchtune/training/_profiler.py:56-139]().

```mermaid
graph TD
    subgraph "Recipe Execution"
        RECIPE["Recipe Loop"]
        STEP["prof.step()"]
    end

    subgraph "Profiler Components"
        SETUP["setup_torch_profiler()"]
        HAND["trace_handler()"]
        DUMMY["DummyProfiler"]
    end

    subgraph "Artifacts"
        TB["TensorBoard Trace"]
        MEM["Memory Snapshot (.pickle)"]
        STACK["Stack Traces (.txt)"]
    end

    RECIPE --> SETUP
    SETUP -- enabled=False --> DUMMY
    SETUP -- enabled=True --> HAND
    HAND --> TB
    HAND --> MEM
    HAND --> STACK
    STEP --> HAND
```

### Configuration and Scheduling
The profiler is typically configured via YAML through the `setup_torch_profiler` component. It uses a default schedule of 5 wait steps, 5 warmup steps, and 2 active steps to capture stable performance metrics [torchtune/training/_profiler.py:33-47](), [torchtune/training/_profiler.py:178-216]().

**Sources**: [torchtune/training/_profiler.py:26-216](), [torchtune/utils/_device.py:24-34]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_docs.yaml](.github/workflows/build_docs.yaml)
- [.github/workflows/gpu_test.yaml](.github/workflows/gpu_test.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/regression_test.yaml](.github/workflows/regression_test.yaml)
- [.github/workflows/rl_test.yaml](.github/workflows/rl_test.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [recipes/configs/mistral/7B_full_ppo_low_memory.yaml](recipes/configs/mistral/7B_full_ppo_low_memory.yaml)
- [tests/__init__.py](tests/__init__.py)
- [tests/cache_artifacts.sh](tests/cache_artifacts.sh)
- [tests/recipes/test_eleuther_eval.py](tests/recipes/test_eleuther_eval.py)
- [tests/recipes/test_full_finetune_distributed.py](tests/recipes/test_full_finetune_distributed.py)
- [tests/recipes/test_full_finetune_single_device.py](tests/recipes/test_full_finetune_single_device.py)
- [tests/recipes/test_knowledge_distillation_distributed.py](tests/recipes/test_knowledge_distillation_distributed.py)
- [tests/recipes/test_knowledge_distillation_single_device.py](tests/recipes/test_knowledge_distillation_single_device.py)
- [tests/recipes/test_lora_dpo_distributed.py](tests/recipes/test_lora_dpo_distributed.py)
- [tests/recipes/test_lora_dpo_single_device.py](tests/recipes/test_lora_dpo_single_device.py)
- [tests/recipes/test_lora_finetune_distributed.py](tests/recipes/test_lora_finetune_distributed.py)
- [tests/recipes/test_lora_finetune_single_device.py](tests/recipes/test_lora_finetune_single_device.py)
- [tests/recipes/test_ppo_full_finetune_single_device.py](tests/recipes/test_ppo_full_finetune_single_device.py)
- [tests/recipes/test_qat_distributed.py](tests/recipes/test_qat_distributed.py)
- [tests/recipes/utils.py](tests/recipes/utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the testing infrastructure, CI/CD pipelines, and development workflows for torchtune. It explains how to run tests locally, write new tests, and understand the automated testing system. For information about individual recipe implementations and their usage, see [Training Recipes](#4).

---

## Test Infrastructure Overview

The torchtune codebase uses pytest as its testing framework with a comprehensive suite of unit tests, integration tests, and GPU tests. Tests are organized by component type and include specialized fixtures and markers for different testing scenarios.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TESTS["tests/"]
        RECIPES_TESTS["tests/recipes/"]
        MODULE_TESTS["tests/torchtune/"]
        UTILS["tests/test_utils.py"]
        RECIPE_UTILS["tests/recipes/utils.py"]
        COMMON["tests/common.py"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        GPU["GPU Tests"]
        REGRESSION["Regression Tests"]
        RL["RL Tests"]
    end
    
    subgraph "Test Artifacts"
        CACHE["cache_artifacts.sh"]
        CKPTS["Model Checkpoints<br/>/tmp/test-artifacts/"]
        TOKENIZERS["Tokenizers<br/>tokenizer.model"]
    end
    
    TESTS --> RECIPES_TESTS
    TESTS --> MODULE_TESTS
    TESTS --> UTILS
    
    RECIPES_TESTS --> RECIPE_UTILS
    RECIPES_TESTS --> INTEGRATION
    MODULE_TESTS --> UNIT
    
    INTEGRATION --> GPU
    INTEGRATION --> REGRESSION
    INTEGRATION --> RL
    
    CACHE --> CKPTS
    CACHE --> TOKENIZERS
    
    style TESTS fill:#f9f9f9
    style INTEGRATION fill:#f9f9f9
    style CACHE fill:#f9f9f9
```

**Sources:** [tests/test_utils.py:1-190](), [tests/recipes/utils.py:1-214](), [tests/cache_artifacts.sh:1-129]()

---

## Test Utilities and Fixtures

The test infrastructure provides reusable utilities, fixtures, and helper functions to simplify test writing and reduce code duplication.

### Core Test Utilities

| Utility | Purpose | Location |
|---------|---------|----------|
| `CKPT_MODEL_PATHS` | Dictionary mapping model names to checkpoint paths | [tests/test_utils.py:26-37]() |
| `TOKENIZER_PATHS` | Dictionary mapping model names to tokenizer paths | [tests/test_utils.py:39-43]() |
| `DummyTokenizer` | Simplified tokenizer for testing | [tests/test_utils.py:98-190]() |
| `gpu_test` | Pytest marker for GPU tests | [tests/test_utils.py:22-22]() (in `tests/recipes/test_full_finetune_distributed.py`) |
| `get_loss_values_from_metric_logger` | Parse loss values from log files | [tests/test_utils.py:21-21]() (in `tests/recipes/test_full_finetune_distributed.py`) |

### Key Test Fixtures and Helpers

```mermaid
graph LR
    subgraph "Test Data"
        CKPT_PATHS["CKPT_MODEL_PATHS"]
        TOKENIZER_PATHS["TOKENIZER_PATHS"]
        CHAT_SAMPLE["CHAT_SAMPLE"]
        MESSAGE_SAMPLE["MESSAGE_SAMPLE"]
    end
    
    subgraph "Test Utilities"
        DUMMY_TOKENIZER["DummyTokenizer"]
        RECIPE_UTILS["tests/recipes/utils.py"]
    end
    
    subgraph "Pytest Markers"
        GPU_TEST["@gpu_test(gpu_count)"]
        INTEGRATION_MARK["@pytest.mark.integration_test"]
    end
    
    CKPT_PATHS --> RECIPE_UTILS
    TOKENIZER_PATHS --> DUMMY_TOKENIZER
    DUMMY_TOKENIZER --> INTEGRATION_MARK
    RECIPE_UTILS --> GPU_TEST
    
    style CKPT_PATHS fill:#f9f9f9
    style DUMMY_TOKENIZER fill:#f9f9f9
    style GPU_TEST fill:#f9f9f9
```

**Sources:** [tests/test_utils.py:26-190](), [tests/recipes/utils.py:15-214]()

### Recipe Test Configuration Builders

The `tests/recipes/utils.py` module provides configuration builders for testing different model architectures:

```mermaid
graph TB
    subgraph "Model Config Builders"
        LLAMA2["llama2_test_config()"]
        LLAMA3["llama3_test_config()"]
        LLAMA3_138M["llama3_test_config_138m()"]
        LLAMA3_VISION["llama3_2_vision_test_config()"]
    end
    
    subgraph "LoRA Config Builders"
        LORA_LLAMA2["lora_llama2_test_config()"]
    end
    
    subgraph "Dataset Config Builders"
        DUMMY_ALPACA["dummy_alpaca_dataset_config()"]
        DUMMY_STACK["dummy_stack_exchange_dataset_config()"]
        DUMMY_TEXT["dummy_text_completion_alpaca_dataset_config()"]
    end
    
    subgraph "MODEL_TEST_CONFIGS"
        CONFIGS["Dictionary of<br/>pre-built configs"]
    end
    
    LLAMA2 --> CONFIGS
    LLAMA3 --> CONFIGS
    LORA_LLAMA2 --> CONFIGS
    
    style CONFIGS fill:#f9f9f9
```

**Sources:** [tests/recipes/utils.py:91-214]()

### DummyTokenizer Implementation

The `DummyTokenizer` class simplifies testing by providing deterministic tokenization:

- **Tokenization:** Splits text by whitespace, assigns token IDs based on word length [tests/test_utils.py:102-109]()
- **Message Tokenization:** Implements a simplified version of message-based tokenization [tests/test_utils.py:111-166]()
- **Special Tokens:** Provides `bos_id`, `eos_id`, and `image_id` properties [tests/test_utils.py:179-189]()

**Sources:** [tests/test_utils.py:98-190]()

---

## Test Categories and Markers

TorchTune uses pytest markers to categorize and selectively run different types of tests.

### Pytest Markers

| Marker | Purpose | Usage |
|--------|---------|-------|
| `@pytest.mark.integration_test` | Full end-to-end recipe tests | Run with `--with-integration` |
| `@gpu_test(gpu_count=N)` | Tests requiring N GPUs | Skipped if insufficient GPUs |

### Integration Test Pattern

Integration tests follow a consistent pattern for testing training recipes:

```mermaid
graph TB
    START["Test Start"]
    
    subgraph "Setup Phase"
        TMPDIR["Create tmpdir"]
        CKPT["Load checkpoint path"]
        CMD["Build CLI command"]
        OVERRIDES["Add config overrides"]
    end
    
    subgraph "Execution Phase"
        MONKEYPATCH["Monkeypatch sys.argv"]
        RUNPY["runpy.run_path(TUNE_PATH)"]
    end
    
    subgraph "Validation Phase"
        PARSE_LOG["Parse metric logger output"]
        ASSERT["Assert loss values"]
        CHECK_CKPT["Verify checkpoint saved"]
    end
    
    START --> TMPDIR
    TMPDIR --> CKPT
    CKPT --> CMD
    CMD --> OVERRIDES
    OVERRIDES --> MONKEYPATCH
    MONKEYPATCH --> RUNPY
    RUNPY --> PARSE_LOG
    PARSE_LOG --> ASSERT
    ASSERT --> CHECK_CKPT
    
    style RUNPY fill:#f9f9f9
    style ASSERT fill:#f9f9f9
```

**Example:** [tests/recipes/test_full_finetune_distributed.py:63-109]()

**Sources:** [tests/recipes/test_full_finetune_distributed.py:63-109](), [tests/recipes/test_lora_finetune_single_device.py:73-125]()

---

## Running Tests Locally

### Prerequisites

1. Install torchtune with dev dependencies:
   ```bash
   pip install -e ".[dev]"
   ```

2. Cache test artifacts (checkpoints and tokenizers):
   ```bash
   ./tests/cache_artifacts.sh --run-recipe-tests
   ```

### Running Different Test Suites

| Command | Description |
|---------|-------------|
| `pytest tests` | Run all unit tests |
| `pytest tests --with-integration` | Include integration tests |
| `pytest tests --cov=. --cov-report=xml` | Run with coverage |

### GPU Test Requirements

GPU tests use the `@gpu_test` marker to specify required GPU count:

```python
@pytest.mark.integration_test
@gpu_test(gpu_count=2)
def test_loss(self, micro_batch_size, gradient_accumulation_steps, ...):
    # Test requires 2 GPUs
    ...
```

**Sources:** [tests/recipes/test_full_finetune_distributed.py:62-63]()

---

## CI/CD Pipeline Architecture

TorchTune uses GitHub Actions for continuous integration and testing across multiple environments.

### CI/CD Workflow Overview

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to main"]
        PR["Pull Request"]
        SCHEDULE["Daily Schedule"]
    end
    
    subgraph "Lint and Unit Tests"
        LINT["Lint Workflow<br/>pre-commit"]
        UNIT["Unit Test<br/>Python 3.9-3.11<br/>Ubuntu CPU"]
    end
    
    subgraph "GPU Tests"
        GPU["GPU Test<br/>Python 3.9-3.11<br/>Stable + Nightly"]
        RL["RL Test<br/>Ray + vLLM"]
    end
    
    subgraph "Documentation"
        DOCS["Build Docs<br/>Sphinx HTML"]
    end
    
    PUSH --> UNIT
    PR --> UNIT
    PUSH --> GPU
    PR --> GPU
    PUSH --> DOCS
    PR --> DOCS
    
    SCHEDULE --> GPU
    
    style GPU fill:#f9f9f9
```

**Sources:** [.github/workflows/unit_test.yaml:1-43](), [.github/workflows/gpu_test.yaml:1-61](), [.github/workflows/build_docs.yaml:1-132]()

### Workflow Details

#### Unit Test Workflow

**File:** [.github/workflows/unit_test.yaml:1-43]()

- **Triggers:** Push to main, pull requests
- **Matrix:** Python 3.9, 3.10, 3.11
- **Platform:** Ubuntu (CPU-only)
- **Commands:** `pytest tests --cov=. --cov-report=xml --durations=20 -vv`

#### GPU Test Workflow

**File:** [.github/workflows/gpu_test.yaml:1-61]()

- **Triggers:** Push to main, pull requests, daily schedule
- **Matrix:** Python 3.9, 3.10, 3.11 × PyTorch stable/nightly
- **Hardware:** `linux.g5.12xlarge.nvidia.gpu`
- **Commands:** `pytest tests --with-integration --cov=. --cov-report=xml --durations=20 -vv`

#### Build Docs Workflow

**File:** [.github/workflows/build_docs.yaml:1-132]()

- **Triggers:** Push to main, tags, pull requests
- **Process:** Builds Sphinx HTML and uploads to `gh-pages` branch for production or S3 for PR previews.

---

## Test Artifact Management

The `cache_artifacts.sh` script manages downloading and caching test artifacts from S3.

### Available Test Checkpoints

| Key | Format | Path |
|-----|--------|------|
| `llama2_tune` | TorchTune | `/tmp/test-artifacts/small-ckpt-tune-03082024.pt` |
| `llama3_tune` | TorchTune | `/tmp/test-artifacts/small-ckpt-tune-llama3-05052024.pt` |
| `llama3_hf_138m` | HuggingFace | `/tmp/test-artifacts/llama3-hf-06112025/` |
| `llama3_reward_hf` | HuggingFace | `/tmp/test-artifacts/small-ckpt-hf-reward-06092025.pt` |

**Sources:** [tests/test_utils.py:26-37]()

---

## Writing Integration Tests for Recipes

Integration tests use `runpy` to execute the `tune` CLI entry point with mocked arguments.

### Standard Integration Test Pattern

```python
# Example from tests/recipes/test_full_finetune_distributed.py
@pytest.mark.integration_test
@gpu_test(gpu_count=2)
def test_loss(self, micro_batch_size, gradient_accumulation_steps, 
              config, model_ckpt, tmpdir, monkeypatch):
    ckpt_dir = Path(CKPT_MODEL_PATHS[model_ckpt])
    log_file = gen_log_file_name(tmpdir)
    
    cmd = f"tune run --nnodes 1 --nproc_per_node 2 full_finetune_distributed --config {config} ...".split()
    cmd = cmd + self._get_test_config_overrides()
    
    monkeypatch.setattr(sys, "argv", cmd)
    runpy.run_path(TUNE_PATH, run_name="__main__")
    
    loss_values = get_loss_values_from_metric_logger(log_file)
    torch.testing.assert_close(loss_values, expected_loss_values, rtol=1e-4, atol=1e-4)
```

**Sources:** [tests/recipes/test_full_finetune_distributed.py:63-109]()

### Testing Checkpoint Resume Functionality

Tests often involve training for a few steps, deleting the final state, and resuming from an intermediate checkpoint to ensure the loss remains consistent.

**Sources:** [tests/recipes/test_full_finetune_distributed.py:238-329](), [tests/recipes/test_lora_finetune_single_device.py:193-254]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/mistral/7B_full_ppo_low_memory.yaml](recipes/configs/mistral/7B_full_ppo_low_memory.yaml)
- [tests/cache_artifacts.sh](tests/cache_artifacts.sh)
- [tests/recipes/test_full_finetune_distributed.py](tests/recipes/test_full_finetune_distributed.py)
- [tests/recipes/test_full_finetune_single_device.py](tests/recipes/test_full_finetune_single_device.py)
- [tests/recipes/test_knowledge_distillation_distributed.py](tests/recipes/test_knowledge_distillation_distributed.py)
- [tests/recipes/test_knowledge_distillation_single_device.py](tests/recipes/test_knowledge_distillation_single_device.py)
- [tests/recipes/test_lora_dpo_distributed.py](tests/recipes/test_lora_dpo_distributed.py)
- [tests/recipes/test_lora_dpo_single_device.py](tests/recipes/test_lora_dpo_single_device.py)
- [tests/recipes/test_lora_finetune_distributed.py](tests/recipes/test_lora_finetune_distributed.py)
- [tests/recipes/test_lora_finetune_single_device.py](tests/recipes/test_lora_finetune_single_device.py)
- [tests/recipes/test_ppo_full_finetune_single_device.py](tests/recipes/test_ppo_full_finetune_single_device.py)
- [tests/recipes/test_qat_distributed.py](tests/recipes/test_qat_distributed.py)
- [tests/recipes/utils.py](tests/recipes/utils.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents the testing infrastructure in TorchTune, including test utilities, pytest markers, test fixtures, CI/CD pipelines, and common testing patterns. It covers both unit tests and integration tests for recipes, models, and infrastructure components.

For information about CI/CD deployment workflows, see [CI/CD Pipelines](#10.2).

---

## Overview

TorchTune's test infrastructure is organized into several categories:

- **Unit Tests**: Fast tests for individual components (modules, utilities, data processing).
- **Integration Tests**: End-to-end recipe tests that validate complete training workflows.
- **GPU Tests**: Tests requiring GPU hardware, marked with the `@gpu_test` decorator.
- **Regression Tests**: Nightly tests on full-size models to catch performance regressions.

Tests are located in the `tests/` directory with the following structure:

```text
tests/
├── test_utils.py              # Core test utilities and fixtures
├── cache_artifacts.sh         # Script to download test artifacts
├── recipes/                   # Recipe integration tests
│   ├── test_full_finetune_distributed.py
│   ├── test_lora_finetune_single_device.py
│   └── ...
├── torchtune/                 # Unit tests mirroring source structure
│   ├── modules/
│   ├── data/
│   └── ...
└── assets/                    # Small test data files (alpaca_tiny.json, etc.)
```

Sources: [tests/test_utils.py:1-25](), [tests/recipes/test_full_finetune_distributed.py:1-25](), [tests/recipes/utils.py:48-71]()

---

## Test Utilities and Fixtures

### Core Test Utilities

The `test_utils.py` module provides essential utilities for writing tests:

**Model and Tokenizer Paths**
The `CKPT_MODEL_PATHS` and `TOKENIZER_PATHS` dictionaries map model identifiers to local paths (typically in `/tmp/test-artifacts/`) where test checkpoints are stored. Tests use these paths to load small models for fast validation.

```python
CKPT_MODEL_PATHS = {
    "llama2_tune": "/tmp/test-artifacts/small-ckpt-tune-03082024.pt",
    "llama3_hf_138m": "/tmp/test-artifacts/llama3-hf-06112025/",
    "llama3_reward_hf": "/tmp/test-artifacts/small-ckpt-hf-reward-06092025.pt",
    # ... more checkpoint paths
}
```

**Deterministic Initialization**
Functions like `fixed_init_model` ensure tests produce identical results across runs by initializing models with deterministic weights instead of random values.

**Metric Parsing Utilities**
The `get_loss_values_from_metric_logger` function extracts loss values from metric logger output files (like those produced by `DiskLogger`) for validation against expected benchmarks.

```python
def get_loss_values_from_metric_logger(log_file_path: str) -> list[float]:
    with open(log_file_path, "r") as f:
        logs = f.read()
    losses = [float(x) for x in re.findall(r"loss:(\d+\.\d+)", logs)]
    return losses
```

Sources: [tests/test_utils.py:26-43](), [tests/test_utils.py:346-354]()

---

### DummyTokenizer for Testing

A simplified tokenizer implementation, `DummyTokenizer`, is used for fast unit tests that don't require a real SentencePiece or Tiktoken model. It implements the `ModelTokenizer` interface and converts words to tokens based on their character length.

```python
class DummyTokenizer(ModelTokenizer, Transform):
    def encode(self, text, add_bos=True, add_eos=True, **kwargs) -> list[int]:
        words = text.split()
        tokens = [len(word) for word in words]
        if add_bos:
            tokens = [self.bos_id] + tokens
        if add_eos:
            tokens = tokens + [self.eos_id]
        return tokens
```

Sources: [tests/test_utils.py:98-110]()

---

### Distributed Testing Utilities

**single_box_init Context Manager**
Sets up environment variables (`MASTER_ADDR`, `MASTER_PORT`, `RANK`, `WORLD_SIZE`) for distributed testing on a single machine. This allows testing distributed code paths (like FSDP or Tensor Parallelism) without requiring actual multi-node hardware.

Sources: [tests/test_utils.py:278-306]()

---

## Pytest Markers and Decorators

### GPU Test Marker

The `@gpu_test` decorator skips tests when insufficient GPUs are available on the host machine.

```python
def gpu_test(gpu_count: int = 1):
    local_gpu_count: int = torch.cuda.device_count()
    return pytest.mark.skipif(local_gpu_count < gpu_count, reason=f"Requires {gpu_count} GPUs")
```

Usage in a recipe test:
```python
@pytest.mark.integration_test
@gpu_test(gpu_count=2)
def test_loss(self, tmpdir, monkeypatch):
    # This test requires 2 GPUs to run
    ...
```

Sources: [tests/test_utils.py:329-336](), [tests/recipes/test_full_finetune_distributed.py:62-63]()

---

### Integration Test Marker

The `@pytest.mark.integration_test` marker identifies end-to-end tests. These tests typically invoke the `tune run` CLI via `runpy.run_path` to validate the full lifecycle of a recipe, including data loading, model initialization, training loops, and checkpointing.

Sources: [tests/recipes/test_full_finetune_single_device.py:55-67](), [tests/recipes/test_lora_finetune_distributed.py:61-62]()

---

## Test Artifacts and Caching

### Artifact Management

Test artifacts (model checkpoints, tokenizers) are stored in S3 and cached locally to `/tmp/test-artifacts/` via the `cache_artifacts.sh` script.

**Title**: Test Artifact Infrastructure
```mermaid
graph TD
    subgraph "External Storage"
        S3["S3 Bucket (ossci-datasets)"]
    end

    subgraph "Local Cache [/tmp/test-artifacts/]"
        SCR["cache_artifacts.sh"]
        M1["small-ckpt-tune-llama3.pt"]
        M2["llama3-hf-138m/"]
        TOK["tokenizer_llama3.model"]
    end

    subgraph "Test Suite"
        IT["Integration Tests (Pytest)"]
        UT["Unit Tests (Pytest)"]
    end

    S3 -- "Download (curl/aws s3 cp)" --> SCR
    SCR --> M1
    SCR --> M2
    SCR --> TOK
    M1 -.-> IT
    M2 -.-> IT
    TOK -.-> IT
    TOK -.-> UT
```
Sources: [tests/cache_artifacts.sh:1-39](), [tests/test_utils.py:26-43]()

### cache_artifacts.sh Script

The script accepts flags to download specific artifact sets:
- `--run-recipe-tests`: Fetches small models (~100MB-500MB) and tokenizers.
- `--run-regression-tests`: Fetches full 7B model checkpoints for nightly regression testing.

Sources: [tests/cache_artifacts.sh:44-77]()

---

## Test Model Configurations

TorchTune uses tiny model configurations to keep tests fast. These are defined in `tests/recipes/utils.py` and stored in `MODEL_TEST_CONFIGS`.

| Model Key | Component | Layers | Embed Dim |
| :--- | :--- | :--- | :--- |
| `llama3` | `torchtune.models.llama3.llama3` | 2 | 64 |
| `llama3_hf_138m` | `torchtune.models.llama3.llama3` | 2 | 512 |
| `llama3_classifier` | `torchtune.modules.classifier_model` | 2 | 64 |

These "tiny" models enable end-to-end training tests to complete in seconds while still exercising all code paths (attention, MLP, norm, etc.).

Sources: [tests/recipes/utils.py:120-130](), [tests/recipes/utils.py:149-162](), [tests/recipes/utils.py:104-117]()

---

## Common Test Patterns

### Recipe Integration Test Flow

Recipe tests use `monkeypatch` to set `sys.argv` and `runpy.run_path` to execute the `tune` entry point.

**Title**: Recipe Test Execution Pattern
```mermaid
sequenceDiagram
    participant P as Pytest
    participant M as Monkeypatch
    participant R as runpy.run_path(TUNE_PATH)
    participant REC as Recipe Class (e.g. FullFinetuneRecipe)
    participant L as DiskLogger

    P->>M: Set sys.argv (tune run recipe --config ...)
    P->>R: Execute torchtune/bin/tune.py
    R->>REC: Instantiate and .setup()
    R->>REC: .train()
    REC->>L: Log "loss: 11.8934" to log_file
    P->>L: get_loss_values_from_metric_logger(log_file)
    P->>P: torch.testing.assert_close(loss, expected)
```
Sources: [tests/recipes/test_full_finetune_single_device.py:83-110](), [tests/recipes/test_full_finetune_distributed.py:78-105]()

### Testing Training State on Resume

A critical part of the infrastructure is verifying that training can be resumed identically from a checkpoint. This is tested by:
1. Training for $N$ epochs and saving a checkpoint.
2. Resuming from that checkpoint for the remaining epochs.
3. Comparing the final loss values against a continuous run.

Sources: [tests/recipes/test_lora_finetune_single_device.py:193-210](), [tests/recipes/test_ppo_full_finetune_single_device.py:146-168]()

### RL and Knowledge Distillation Tests

Specialized recipes like PPO or Knowledge Distillation (KD) require multiple models. The test infrastructure handles this by providing teacher/reward model configs and loading multiple checkpoints simultaneously.

- **PPO**: Loads a policy model and a reward/value model (classifier).
- **KD**: Loads a student model and a teacher model.

Sources: [tests/recipes/test_ppo_full_finetune_single_device.py:83-113](), [tests/recipes/test_knowledge_distillation_single_device.py:89-109]()

---

## CI/CD Pipelines

The testing infrastructure is integrated into GitHub Actions:

1. **unit_test.yaml**: Runs fast CPU tests on every PR.
2. **gpu_test.yaml**: Runs integration tests on PRs and nightly.
3. **rl_test.yaml**: Runs RL-specific tests (PPO, GRPO) on PRs and nightly.
4. **regression_test.yaml**: Runs full-model 7B tests nightly to detect performance drift.

Sources: [tests/cache_artifacts.sh:10-12](), [tests/recipes/test_full_finetune_distributed.py:111-114]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/pre_build_script.sh](.github/scripts/pre_build_script.sh)
- [.github/workflows/build_docs.yaml](.github/workflows/build_docs.yaml)
- [.github/workflows/build_linux_wheels.yaml](.github/workflows/build_linux_wheels.yaml)
- [.github/workflows/gpu_test.yaml](.github/workflows/gpu_test.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [.github/workflows/regression_test.yaml](.github/workflows/regression_test.yaml)
- [.github/workflows/rl_test.yaml](.github/workflows/rl_test.yaml)
- [.github/workflows/unit_test.yaml](.github/workflows/unit_test.yaml)
- [tests/__init__.py](tests/__init__.py)
- [tests/recipes/test_eleuther_eval.py](tests/recipes/test_eleuther_eval.py)
- [version.txt](version.txt)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for torchtune, implemented using GitHub Actions workflows. These pipelines automate testing, documentation building, linting, and binary distribution to ensure code reliability and maintainability across various environments.

For information about the test utilities and pytest markers used within these pipelines, see [Test Infrastructure](#10.1).

---

## Overview

The torchtune CI/CD system consists of several GitHub Actions workflows that handle different aspects of automated testing, documentation, and release management.

### Workflow Architecture

The following diagram illustrates the relationship between triggers, workflows, and execution environments:

**Workflow Orchestration**
```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        PUSH["Push to main/nightly"]
        TAG["Release Tags (v*)"]
        SCHEDULE["Daily Cron Schedule"]
    end
    
    subgraph "Testing Workflows"
        UNIT["unit_test.yaml<br/>CPU unit tests<br/>Py 3.9-3.11"]
        GPU["gpu_test.yaml<br/>GPU integration tests<br/>Stable/Nightly Torch"]
        REGRESSION["regression_test.yaml<br/>Slow integration tests<br/>S3 Integration"]
        RL["rl_test.yaml<br/>RL/GRPO tests<br/>async_rl extras"]
    end
    
    subgraph "Release & Quality"
        LINT["lint.yaml<br/>pre-commit hooks"]
        DOCS["build_docs.yaml<br/>Sphinx/gh-pages"]
        WHEELS["build_linux_wheels.yaml<br/>Binary Distribution"]
    end
    
    PR --> UNIT
    PR --> GPU
    PR --> LINT
    PR --> DOCS
    PR --> RL
    
    PUSH --> UNIT
    PUSH --> GPU
    PUSH --> WHEELS
    
    TAG --> WHEELS
    TAG --> DOCS
    
    SCHEDULE --> GPU
    SCHEDULE --> REGRESSION
    SCHEDULE --> RL
```

**Sources:** [.github/workflows/unit_test.yaml:1-7](), [.github/workflows/gpu_test.yaml:1-10](), [.github/workflows/regression_test.yaml:1-7](), [.github/workflows/lint.yaml:1-5](), [.github/workflows/build_docs.yaml:1-12](), [.github/workflows/rl_test.yaml:1-18](), [.github/workflows/build_linux_wheels.yaml:1-12]()

---

## Testing Workflows

### Unit Test Workflow
**File:** `.github/workflows/unit_test.yaml`

Runs CPU-based tests on every PR and push to `main`. It excludes modules that require specialized environments (like `_export`).

- **Runner:** `ubuntu-latest` [.github/workflows/unit_test.yaml:19]()
- **Matrix:** Python 3.9, 3.10, 3.11 [.github/workflows/unit_test.yaml:22]()
- **Command:** `pytest tests --ignore tests/torchtune/modules/_export --cov=. --cov-report=xml --durations=20 -vv` [.github/workflows/unit_test.yaml:40]()

### GPU Test Workflow
**File:** `.github/workflows/gpu_test.yaml`

Executes integration tests on NVIDIA hardware. It uses a matrix strategy to test against both stable and nightly PyTorch builds.

- **Runner:** `linux.g5.12xlarge.nvidia.gpu` [.github/workflows/gpu_test.yaml:27]()
- **Matrix Strategy:** 
    - Tests 3 Python versions (3.9, 3.10, 3.11) [.github/workflows/gpu_test.yaml:30]()
    - Tests 2 Torch versions (`stable`, `nightly`) [.github/workflows/gpu_test.yaml:31]()
    - **Optimization:** Nightly builds are excluded on Pull Requests to save resources [.github/workflows/gpu_test.yaml:33-34]().
- **Integration:** Uses `--with-integration` to trigger tests decorated with `@pytest.mark.integration_test` [.github/workflows/gpu_test.yaml:58]().

### RL Test Workflow
**File:** `.github/workflows/rl_test.yaml`

Specifically targets Reinforcement Learning (RL) components like GRPO. It is triggered only when RL-related paths are modified.

- **Trigger Paths:** `torchtune/recipes/dev/**grpo**`, `torchtune/dev/rl/**`, etc. [.github/workflows/rl_test.yaml:5-15]()
- **Extras:** Installs `[async_rl]` for Python 3.10+ [.github/workflows/rl_test.yaml:65-67]()
- **Command:** `pytest tests/torchtune/dev/rl tests/recipes/dev --run-rl-tests --with-integration ...` [.github/workflows/rl_test.yaml:69]()

### Regression Test Workflow
**File:** `.github/workflows/regression_test.yaml`

Runs daily slow integration tests that involve AWS S3 interactions.

- **AWS Integration:** Uses OIDC to assume an IAM role for S3 access [.github/workflows/regression_test.yaml:41-46]().
- **Test Target:** Filters for `@pytest.mark.slow_integration_test` [.github/workflows/regression_test.yaml:61]().

**Sources:** [.github/workflows/unit_test.yaml:1-43](), [.github/workflows/gpu_test.yaml:1-61](), [.github/workflows/rl_test.yaml:1-72](), [.github/workflows/regression_test.yaml:1-64]()

---

## Documentation and Linting

### Documentation Pipeline
**File:** `.github/workflows/build_docs.yaml`

Automates the generation of Sphinx documentation and manages multi-version hosting on GitHub Pages.

**Doc Deployment Logic**
```mermaid
graph TD
    BUILD["Build Docs<br/>make html"]
    ARTIFACT["Upload Artifact<br/>Built-Docs"]
    
    subgraph "PR Context"
        PREVIEW["Upload to S3<br/>doc-previews/PR_NUM"]
        NOINDEX_PR["Add noindex meta"]
    end
    
    subgraph "Release/Main Context"
        GHPAGES["Checkout gh-pages"]
        VERSIONING["Determine TARGET_FOLDER<br/>'main' or '1.1'"]
        DEPLOY["Commit to gh-pages"]
    end
    
    BUILD --> ARTIFACT
    ARTIFACT --> PREVIEW
    ARTIFACT --> GHPAGES
    PREVIEW --> NOINDEX_PR
    GHPAGES --> VERSIONING
    VERSIONING --> DEPLOY
```

- **Versioning:** Extracts version numbers from tags (e.g., `v0.1.0` becomes folder `0.1`) [.github/workflows/build_docs.yaml:115-120]().
- **Bot:** Uses `pytorchbot` for automated commits to the `gh-pages` branch [.github/workflows/build_docs.yaml:127-131]().

### Linting
**File:** `.github/workflows/lint.yaml`

Enforces code style on modified files using `pre-commit`.

- **Efficiency:** Uses `tj-actions/changed-files` to only lint files touched in the PR [.github/workflows/lint.yaml:36-40]().

**Sources:** [.github/workflows/build_docs.yaml:1-132](), [.github/workflows/lint.yaml:1-41]()

---

## Release and Distribution

### Linux Wheel Building
**File:** `.github/workflows/build_linux_wheels.yaml`

Builds binary wheels for distribution on PyPI or the PyTorch nightly index.

- **Triggers:** Pushes to `nightly`, `release/*` branches, or release candidate tags (e.g., `v1.11.0-rc1`) [.github/workflows/build_linux_wheels.yaml:4-11]().
- **Matrix Generation:** Utilizes `pytorch/test-infra` to generate a build matrix supporting CUDA, ROCm, and XPU [.github/workflows/build_linux_wheels.yaml:19-30]().
- **Pre-build Script:** Runs `.github/scripts/pre_build_script.sh` to inject the `BUILD_VERSION` into `torchtune/__init__.py` [.github/workflows/build_linux_wheels.yaml:44](), [.github/scripts/pre_build_script.sh:5-6]().

### Versioning Utility
**File:** `.github/scripts/pre_build_script.sh`

A bash script used during the wheel build process to synchronize the library's internal `__version__` string with the CI environment variable.

```bash
# Update __version__ in __init__.py using BUILD_VERSION
sed "s/^__version__ = .*/__version__ = '$BUILD_VERSION'/" "$python_file"
```

**Sources:** [.github/workflows/build_linux_wheels.yaml:1-50](), [.github/scripts/pre_build_script.sh:1-11](), [version.txt:1]()

---

## Implementation Details

### Concurrency and Defaults
All workflows share common configuration patterns to optimize runner usage and ensure script reliability.

- **Concurrency Groups:** Workflows are grouped by name and branch/PR reference. `cancel-in-progress: true` ensures that pushing new code to a PR immediately stops the previous CI run [.github/workflows/unit_test.yaml:8-10]().
- **Shell Defaults:** Workflows use `bash -l -eo pipefail {0}`. This ensures that any failure in a command chain (even within a pipe) causes the job to fail immediately [.github/workflows/unit_test.yaml:12-14]().

### Dependency Management
The pipelines handle complex dependencies between stable and nightly versions of PyTorch, `torchvision`, and `torchao`.

- **Manual Verification:** Both `torchtune/__init__.py` and `tests/__init__.py` contain explicit checks for `torchao` to prevent runtime errors if the CI environment is misconfigured [.github/tests/__init__.py:27-36]().
- **Evaluation Harness:** GPU-based recipes require specific versions of the EleutherAI evaluation harness (`lm-eval==0.4.8`), which is installed explicitly in the GPU and Regression workflows [.github/workflows/gpu_test.yaml:54](), [.github/workflows/regression_test.yaml:58]().

**Sources:** [.github/workflows/unit_test.yaml:8-14](), [tests/__init__.py:22-37](), [.github/workflows/gpu_test.yaml:54]()

---

# Page: Model Families

# Model Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)
- [torchtune/models/gemma/_model_builders.py](torchtune/models/gemma/_model_builders.py)
- [torchtune/models/llama2/__init__.py](torchtune/models/llama2/__init__.py)
- [torchtune/models/llama2/_model_builders.py](torchtune/models/llama2/_model_builders.py)
- [torchtune/models/llama3/_model_builders.py](torchtune/models/llama3/_model_builders.py)
- [torchtune/models/mistral/__init__.py](torchtune/models/mistral/__init__.py)
- [torchtune/models/mistral/_model_builders.py](torchtune/models/mistral/_model_builders.py)
- [torchtune/models/phi3/__init__.py](torchtune/models/phi3/__init__.py)
- [torchtune/models/phi3/_model_builders.py](torchtune/models/phi3/_model_builders.py)
- [torchtune/models/qwen2/_component_builders.py](torchtune/models/qwen2/_component_builders.py)
- [torchtune/models/qwen2/_model_builders.py](torchtune/models/qwen2/_model_builders.py)

</details>



torchtune supports a wide variety of state-of-the-art Large Language Models (LLMs) and Vision-Language Models (VLMs) [README.md:91-92](). Each model family is implemented using a modular approach where **model builders** instantiate specific architectures by composing **component builders** [torchtune/models/llama2/_model_builders.py:19-22]().

The library provides native support for popular families including Llama (Meta), Gemma (Google), Mistral, Phi (Microsoft), and Qwen (Alibaba) [README.md:31]().

### Architectural Organization

Models in torchtune are generally organized into two categories: text-only transformer decoders and multimodal models that incorporate additional encoders (e.g., vision) or specialized mechanisms like Mixture of Experts (MoE).

The following diagram illustrates the relationship between high-level model families and the underlying code entities used to construct them.

**Diagram: Model Family Construction Pipeline**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CB["Component Builders<br/>(e.g., llama2, lora_llama2)"]
        MB["Model Builders<br/>(e.g., llama2_7b, lora_llama2_7b)"]
        TD["TransformerDecoder"]
        TOK["Tokenizer<br/>(e.g., Llama2Tokenizer)"]
    end

    subgraph "Natural Language Space"
        FAM["Model Families<br/>(Llama2, Mistral, etc.)"]
        VAR["Variants<br/>(7B, 13B, 70B)"]
    end

    FAM --> MB
    VAR --> MB
    MB --> CB
    CB --> TD
    MB --> TOK
```
Sources: [torchtune/models/llama2/_model_builders.py:19-42](), [torchtune/models/mistral/_model_builders.py:24-48]().

### Supported Families Overview

torchtune categorizes its models to ensure that users can easily find the right recipe for their specific hardware and use case.

| Family | Variants Supported | Primary Architecture |
| :--- | :--- | :--- |
| **Llama** | 2, 3, 3.1, 3.2, 3.3, 4 | `TransformerDecoder` / `EarlyFusionModel` |
| **Mistral** | 7B, Reward | `TransformerDecoder` |
| **Gemma** | 2B, 7B, Gemma2 (2B, 9B, 27B) | `TransformerDecoder` |
| **Phi** | Phi3 Mini, Phi4 | `TransformerDecoder` |
| **Qwen** | 2, 2.5, 3 (0.5B to 72B) | `TransformerDecoder` |

Sources: [README.md:93-107](), [torchtune/_recipe_registry.py:150-163](), [docs/source/api_ref_models.rst:9-101]().

### Text-Only LLMs
These models follow the standard causal transformer decoder architecture. torchtune provides specialized builders for full-parameter finetuning, LoRA, and QLoRA variants [torchtune/models/llama2/_model_builders.py:65-120](). Each family includes a dedicated tokenizer implementation to handle specific special tokens and chat templates [torchtune/models/llama3/_model_builders.py:68-109]().

For detailed specifications of each text family, including builder functions and configuration variants, see **[Text LLM Families](#11.1)**.

### Multimodal and Specialized Models
Beyond standard text LLMs, torchtune supports complex architectures:
*   **Multimodal (VLM):** Models like Llama 3.2 Vision use an `EarlyFusionModel` to combine vision encoders with the transformer backbone [docs/source/api_ref_models.rst:101-128]().
*   **Mixture of Experts (MoE):** Llama 4 (Scout and Maverick) variants utilize MoE layers to scale parameter counts efficiently [README.md:95](), [docs/source/api_ref_models.rst:32-33]().
*   **Reward Models:** Specialized classifiers for RLHF tasks, such as `llama2_reward_7b` [torchtune/models/llama2/_model_builders.py:241-260]().

For details on vision encoders, MoE routers, and cross-attention components, see **[Multimodal and Specialized Models](#11.2)**.

### Entity Mapping
The following diagram maps the logical concept of a "Model Family" to the specific file structure and class types found in the repository.

**Diagram: Repository Structure for Model Families**
```mermaid
graph LR
    ROOT["torchtune/models/"] --> FAM_DIR["{family_name}/"]
    FAM_DIR --> INIT["__init__.py<br/>(Exposes builders)"]
    FAM_DIR --> COMP["_component_builders.py<br/>(Low-level modules)"]
    FAM_DIR --> MOD["_model_builders.py<br/>(High-level configs)"]
    FAM_DIR --> TOK_FILE["_tokenizer.py<br/>(Family Tokenizer)"]

    MOD --> MB_FUNC["llama3_8b()"]
    MB_FUNC --> TD_CLASS["TransformerDecoder"]
    TOK_FILE --> TOK_CLASS["Llama3Tokenizer"]
```
Sources: [torchtune/models/llama2/__init__.py:1-54](), [torchtune/models/llama3/_model_builders.py:1-23](), [torchtune/models/qwen2/_model_builders.py:1-20]().

---

# Page: Text LLM Families

# Text LLM Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tune_cli.rst](docs/source/tune_cli.rst)
- [recipes/configs/phi4/evaluation.yaml](recipes/configs/phi4/evaluation.yaml)
- [tests/torchtune/models/gemma/test_gemma_tokenizer.py](tests/torchtune/models/gemma/test_gemma_tokenizer.py)
- [tests/torchtune/models/llama2/test_llama2_tokenizer.py](tests/torchtune/models/llama2/test_llama2_tokenizer.py)
- [tests/torchtune/models/llama3/test_llama3_tokenizer.py](tests/torchtune/models/llama3/test_llama3_tokenizer.py)
- [tests/torchtune/models/llama3_1/test_position_embeddings.py](tests/torchtune/models/llama3_1/test_position_embeddings.py)
- [tests/torchtune/models/mistral/scripts/compare_mistral_classifier.py](tests/torchtune/models/mistral/scripts/compare_mistral_classifier.py)
- [tests/torchtune/models/mistral/test_mistral_tokenizer.py](tests/torchtune/models/mistral/test_mistral_tokenizer.py)
- [tests/torchtune/models/phi3/test_phi3_tokenizer.py](tests/torchtune/models/phi3/test_phi3_tokenizer.py)
- [tests/torchtune/models/phi4/test_phi4_tokenizer.py](tests/torchtune/models/phi4/test_phi4_tokenizer.py)
- [tests/torchtune/models/qwen2/test_qwen2_tokenizer.py](tests/torchtune/models/qwen2/test_qwen2_tokenizer.py)
- [tests/torchtune/models/qwen2_5/test_tokenizer.py](tests/torchtune/models/qwen2_5/test_tokenizer.py)
- [torchtune/models/gemma/_component_builders.py](torchtune/models/gemma/_component_builders.py)
- [torchtune/models/gemma/_model_builders.py](torchtune/models/gemma/_model_builders.py)
- [torchtune/models/gemma/_tokenizer.py](torchtune/models/gemma/_tokenizer.py)
- [torchtune/models/llama2/__init__.py](torchtune/models/llama2/__init__.py)
- [torchtune/models/llama2/_component_builders.py](torchtune/models/llama2/_component_builders.py)
- [torchtune/models/llama2/_model_builders.py](torchtune/models/llama2/_model_builders.py)
- [torchtune/models/llama2/_tokenizer.py](torchtune/models/llama2/_tokenizer.py)
- [torchtune/models/llama3/_component_builders.py](torchtune/models/llama3/_component_builders.py)
- [torchtune/models/llama3/_model_builders.py](torchtune/models/llama3/_model_builders.py)
- [torchtune/models/llama3/_tokenizer.py](torchtune/models/llama3/_tokenizer.py)
- [torchtune/models/llama3_1/__init__.py](torchtune/models/llama3_1/__init__.py)
- [torchtune/models/llama3_1/_component_builders.py](torchtune/models/llama3_1/_component_builders.py)
- [torchtune/models/llama3_1/_model_builders.py](torchtune/models/llama3_1/_model_builders.py)
- [torchtune/models/llama3_1/_position_embeddings.py](torchtune/models/llama3_1/_position_embeddings.py)
- [torchtune/models/mistral/__init__.py](torchtune/models/mistral/__init__.py)
- [torchtune/models/mistral/_component_builders.py](torchtune/models/mistral/_component_builders.py)
- [torchtune/models/mistral/_model_builders.py](torchtune/models/mistral/_model_builders.py)
- [torchtune/models/mistral/_tokenizer.py](torchtune/models/mistral/_tokenizer.py)
- [torchtune/models/phi3/__init__.py](torchtune/models/phi3/__init__.py)
- [torchtune/models/phi3/_component_builders.py](torchtune/models/phi3/_component_builders.py)
- [torchtune/models/phi3/_model_builders.py](torchtune/models/phi3/_model_builders.py)
- [torchtune/models/phi3/_tokenizer.py](torchtune/models/phi3/_tokenizer.py)
- [torchtune/models/phi4/__init__.py](torchtune/models/phi4/__init__.py)
- [torchtune/models/phi4/_model_builders.py](torchtune/models/phi4/_model_builders.py)
- [torchtune/models/phi4/_tokenizer.py](torchtune/models/phi4/_tokenizer.py)
- [torchtune/models/qwen2/__init__.py](torchtune/models/qwen2/__init__.py)
- [torchtune/models/qwen2/_component_builders.py](torchtune/models/qwen2/_component_builders.py)
- [torchtune/models/qwen2/_convert_weights.py](torchtune/models/qwen2/_convert_weights.py)
- [torchtune/models/qwen2/_model_builders.py](torchtune/models/qwen2/_model_builders.py)
- [torchtune/models/qwen2/_tokenizer.py](torchtune/models/qwen2/_tokenizer.py)
- [torchtune/models/qwen2_5/_tokenizer.py](torchtune/models/qwen2_5/_tokenizer.py)
- [torchtune/models/qwen3/_attention.py](torchtune/models/qwen3/_attention.py)
- [torchtune/models/qwen3/_component_builders.py](torchtune/models/qwen3/_component_builders.py)
- [torchtune/models/qwen3/_model_builders.py](torchtune/models/qwen3/_model_builders.py)

</details>



This page documents the supported text-only Large Language Model (LLM) families in torchtune. torchtune provides a modular implementation for each family, leveraging a three-layer architecture of component builders, model builders, and high-level configurations.

## Architecture Overview

Each model family follows a consistent implementation pattern:
1.  **Component Builders**: Functions that stitch together core modules like `MultiHeadAttention`, `FeedForward`, and `TransformerDecoder` with family-specific hyperparameters [torchtune/models/llama2/_component_builders.py:43-54]().
2.  **Model Builders**: High-level functions (e.g., `llama3_8b`) that call component builders with specific architectural constants (layer counts, hidden dimensions) [torchtune/models/llama3/_model_builders.py:26-44]().
3.  **Tokenizers**: Family-specific implementations of `ModelTokenizer` that handle specialized subword algorithms (BPE, SentencePiece, TikToken) and prompt templates [torchtune/models/llama3/_tokenizer.py:47-76]().

### Model Instantiation Data Flow

The following diagram illustrates how a configuration leads to a concrete model instance.

**Title: Model Construction Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["YAML Config (e.g., llama3/8B_lora.yaml)"] --> B["config.instantiate()"]
        B --> C["Model Builder (e.g., llama3_8b)"]
        C --> D["Component Builder (e.g., llama3)"]
        D --> E["TransformerDecoder"]
        
        F["Tokenizer Config"] --> G["Tokenizer Builder (e.g., llama3_tokenizer)"]
        G --> H["Llama3Tokenizer"]
    end

    subgraph "Natural Language Space"
        direction LR
        I["User chooses model family"]
        J["System creates PyTorch Module"]
    end

    I -.-> A
    E -.-> J
    H -.-> J
```
Sources: [torchtune/models/llama3/_model_builders.py:26-44](), [torchtune/models/llama3/_component_builders.py:41-53](), [docs/source/tune_cli.rst:163-174]()

---

## Supported Families

### Llama Family (Llama2, Llama3, Llama3.1, Llama3.2, Llama3.3)

The Llama family uses `RMSNorm` for normalization and Rotary Positional Embeddings (RoPE). Llama3 introduced a larger vocabulary (128k tokens) and TikToken-based tokenization.

*   **Llama2**: Uses standard RoPE and SentencePiece tokenization [torchtune/models/llama2/_component_builders.py:89-91](), [torchtune/models/llama2/_tokenizer.py:12-30]().
*   **Llama3.1/3.2/3.3**: Implements `Llama3ScaledRoPE` to support extended context lengths via frequency scaling [torchtune/models/llama3_1/_component_builders.py:85](), [torchtune/models/llama3_1/_position_embeddings.py:12]().

| Feature | Llama2 | Llama3.x |
| :--- | :--- | :--- |
| **Tokenizer** | `Llama2Tokenizer` | `Llama3Tokenizer` |
| **RoPE Base** | 10,000 | 500,000 |
| **Vocab Size** | 32,000 | 128,256 |
| **Builder** | `llama2_7b` | `llama3_8b`, `llama3_1_8b` |

Sources: [torchtune/models/llama2/_model_builders.py:25-42](), [torchtune/models/llama3/_model_builders.py:26-44](), [torchtune/models/llama3_1/_component_builders.py:41-53]()

### Mistral & Mixtral

Mistral models are characterized by Grouped Query Attention (GQA) and a sliding window attention mechanism (though the core `mistral` builder provides the standard decoder structure) [torchtune/models/mistral/_component_builders.py:36-47]().

*   **Model Builder**: `mistral_7b` [torchtune/models/mistral/_model_builders.py:29-48]().
*   **Tokenizer**: `MistralTokenizer`, which defaults to the `MistralChatTemplate` [torchtune/models/mistral/_model_builders.py:51-69]().

Sources: [torchtune/models/mistral/_component_builders.py:36-118](), [torchtune/models/mistral/_model_builders.py:29-48]()

### Gemma & Gemma2

Gemma models utilize `GemmaRMSNorm` (which adds 1 to the weights) and `GemmaNormEmbeddings` [torchtune/models/gemma/_component_builders.py:18-20](). They also feature tied embeddings where the input embedding weight is shared with the output projection [torchtune/models/gemma/_component_builders.py:105]().

*   **Architecture**: Uses GELU activation with "tanh" approximation [torchtune/models/gemma/_component_builders.py:129]().
*   **Component**: `gemma` [torchtune/models/gemma/_component_builders.py:36-48]().

Sources: [torchtune/models/gemma/_component_builders.py:36-115](), [torchtune/models/gemma/_model_builders.py:1-20]()

### Qwen Family (Qwen2, Qwen2.5, Qwen3)

Qwen models use a GPT-2 style byte-level BPE tokenizer [torchtune/models/qwen2/_tokenizer.py:75-79]().

*   **Tokenizer**: `Qwen2Tokenizer` handles ChatML format by default [torchtune/models/qwen2/_tokenizer.py:121-136]().
*   **Architecture**: Supports both standard dense layers and advanced attention variants in Qwen3 [torchtune/models/qwen3/_attention.py:1-10]().

Sources: [torchtune/models/qwen2/_tokenizer.py:75-136](), [torchtune/models/qwen2/_model_builders.py:1-20]()

### Phi Family (Phi3, Phi4)

Phi models are designed for efficiency. Phi3-Mini uses a SentencePiece tokenizer with specific placeholder tokens for chat formats [torchtune/models/phi3/_tokenizer.py:18-30]().

*   **Phi3-Mini**: Built via `phi3_mini` component builder [torchtune/models/phi3/_component_builders.py:1-20]().
*   **Phi4**: Includes updated model builders and evaluation configs [torchtune/models/phi4/_model_builders.py:1-10](), [recipes/configs/phi4/evaluation.yaml:1-5]().

Sources: [torchtune/models/phi3/_tokenizer.py:33-70](), [torchtune/models/phi4/__init__.py:1-10]()

---

## Tokenizer Implementations

torchtune implements tokenizers as `Transform` objects that map raw text or lists of `Message` objects to token IDs.

**Title: Tokenization Logic**
```mermaid
graph LR
    subgraph "Input Space"
        A["Raw Text"]
        B["List[Message]"]
    end

    subgraph "Tokenizer Classes"
        C["Llama2Tokenizer (SentencePiece)"]
        D["Llama3Tokenizer (TikToken)"]
        E["Qwen2Tokenizer (BPE)"]
    end

    subgraph "Output"
        F["List[int] (Tokens)"]
        G["List[bool] (Masks)"]
    end

    A --> C & D & E
    B --> C & D & E
    C & D & E --> F
    C & D & E --> G
```
Sources: [torchtune/models/llama2/_tokenizer.py:30](), [torchtune/models/llama3/_tokenizer.py:47](), [torchtune/models/qwen2/_tokenizer.py:75]()

### Specialized Tokenizer Features
*   **Prompt Templates**: Tokenizers accept a `prompt_template` argument to wrap messages in model-specific tags (e.g., `[INST]` for Llama2) [torchtune/models/llama2/_model_builders.py:45-62]().
*   **Stop Tokens**: Tokenizers define `stop_tokens` used during inference to halt generation [torchtune/models/llama3/_tokenizer.py:110]().
*   **Truncation**: Support for both "left" and "right" truncation via the `truncation_type` parameter [torchtune/models/qwen2/_tokenizer.py:135]().

---

## Parameter-Efficient Fine-Tuning (PEFT) Support

Every text LLM family in torchtune supports LoRA and QLoRA through dedicated builders. These builders replace standard `nn.Linear` layers with `LoRALinear` or `DoRALinear` [torchtune/models/llama2/_component_builders.py:155-177]().

### Common LoRA Arguments
*   `lora_attn_modules`: List of modules (e.g., `q_proj`, `v_proj`) to apply LoRA to [torchtune/models/llama3/_model_builders.py:113]().
*   `apply_lora_to_mlp`: Boolean to toggle LoRA on feed-forward layers [torchtune/models/llama3/_model_builders.py:114]().
*   `quantize_base`: When True, the base model is loaded in 4-bit (NF4) for QLoRA [torchtune/models/llama2/_model_builders.py:120]().

Sources: [torchtune/models/llama2/_component_builders.py:155-177](), [torchtune/models/llama3/_model_builders.py:112-143]()

---

# Page: Multimodal and Specialized Models

# Multimodal and Specialized Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama4/maverick_17B_128E_full.yaml](recipes/configs/llama4/maverick_17B_128E_full.yaml)
- [recipes/configs/llama4/scout_17B_16E_full.yaml](recipes/configs/llama4/scout_17B_16E_full.yaml)
- [recipes/configs/llama4/scout_17B_16E_generation_distributed.yaml](recipes/configs/llama4/scout_17B_16E_generation_distributed.yaml)
- [tests/torchtune/datasets/test_packed_dataset.py](tests/torchtune/datasets/test_packed_dataset.py)
- [tests/torchtune/models/llama3_2_vision/test_llama_vision_lora.py](tests/torchtune/models/llama3_2_vision/test_llama_vision_lora.py)
- [tests/torchtune/models/t5/test_t5_encoder.py](tests/torchtune/models/t5/test_t5_encoder.py)
- [tests/torchtune/modules/model_fusion/__init__.py](tests/torchtune/modules/model_fusion/__init__.py)
- [tests/torchtune/modules/model_fusion/test_deep_fusion.py](tests/torchtune/modules/model_fusion/test_deep_fusion.py)
- [tests/torchtune/modules/model_fusion/test_early_fusion.py](tests/torchtune/modules/model_fusion/test_early_fusion.py)
- [tests/torchtune/modules/model_fusion/test_fusion_layers.py](tests/torchtune/modules/model_fusion/test_fusion_layers.py)
- [tests/torchtune/modules/model_fusion/test_fusion_utils.py](tests/torchtune/modules/model_fusion/test_fusion_utils.py)
- [tests/torchtune/modules/test_feed_forward.py](tests/torchtune/modules/test_feed_forward.py)
- [tests/torchtune/modules/test_position_embeddings.py](tests/torchtune/modules/test_position_embeddings.py)
- [tests/torchtune/modules/test_rms_norm.py](tests/torchtune/modules/test_rms_norm.py)
- [torchtune/datasets/_packed.py](torchtune/datasets/_packed.py)
- [torchtune/models/clip/_component_builders.py](torchtune/models/clip/_component_builders.py)
- [torchtune/models/gemma2/_component_builders.py](torchtune/models/gemma2/_component_builders.py)
- [torchtune/models/llama3_2/_component_builders.py](torchtune/models/llama3_2/_component_builders.py)
- [torchtune/models/llama3_2/_model_builders.py](torchtune/models/llama3_2/_model_builders.py)
- [torchtune/models/llama3_2_vision/_component_builders.py](torchtune/models/llama3_2_vision/_component_builders.py)
- [torchtune/models/llama3_2_vision/_model_builders.py](torchtune/models/llama3_2_vision/_model_builders.py)
- [torchtune/models/llama4/_convert_weights.py](torchtune/models/llama4/_convert_weights.py)
- [torchtune/models/llama4/_encoder.py](torchtune/models/llama4/_encoder.py)
- [torchtune/models/llama4/_model_builders.py](torchtune/models/llama4/_model_builders.py)
- [torchtune/models/phi3/_position_embeddings.py](torchtune/models/phi3/_position_embeddings.py)
- [torchtune/models/t5/_component_builders.py](torchtune/models/t5/_component_builders.py)
- [torchtune/models/t5/_encoder.py](torchtune/models/t5/_encoder.py)
- [torchtune/modules/attention_utils.py](torchtune/modules/attention_utils.py)
- [torchtune/modules/feed_forward.py](torchtune/modules/feed_forward.py)
- [torchtune/modules/model_fusion/__init__.py](torchtune/modules/model_fusion/__init__.py)
- [torchtune/modules/model_fusion/_deep_fusion.py](torchtune/modules/model_fusion/_deep_fusion.py)
- [torchtune/modules/model_fusion/_early_fusion.py](torchtune/modules/model_fusion/_early_fusion.py)
- [torchtune/modules/model_fusion/_fusion_layers.py](torchtune/modules/model_fusion/_fusion_layers.py)
- [torchtune/modules/model_fusion/_fusion_utils.py](torchtune/modules/model_fusion/_fusion_utils.py)
- [torchtune/modules/moe/experts.py](torchtune/modules/moe/experts.py)
- [torchtune/modules/moe/indices.py](torchtune/modules/moe/indices.py)
- [torchtune/modules/moe/moe.py](torchtune/modules/moe/moe.py)
- [torchtune/modules/moe/utils.py](torchtune/modules/moe/utils.py)
- [torchtune/modules/position_embeddings.py](torchtune/modules/position_embeddings.py)
- [torchtune/modules/rms_norm.py](torchtune/modules/rms_norm.py)
- [torchtune/modules/tanh_gate.py](torchtune/modules/tanh_gate.py)
- [torchtune/training/_grad_scaler.py](torchtune/training/_grad_scaler.py)

</details>



This page documents the implementation and architectural details of multimodal model families and specialized architectures in torchtune, including Llama 3.2 Vision, Llama 4 (MoE), and foundational components like CLIP and T5.

## Multimodal Fusion Architectures

torchtune implements two primary patterns for multimodal fusion: Early Fusion and Deep Fusion.

### Early Fusion
`EarlyFusionModel` combines pretrained encoders with a decoder at the input level. Encoder outputs are mapped to the decoder's embedding space and injected into the token sequence at positions marked by specific `encoder_tokens`.

- **Key Logic**: The decoder's `tok_embeddings` are moved to the parent `EarlyFusionModel` to unify the embedding space [torchtune/modules/model_fusion/_early_fusion.py:32-35]().
- **Trainability**: Supports granular control over whether the `decoder`, `encoders`, or specific `fusion_params` (like projection heads) are trainable [torchtune/modules/model_fusion/_early_fusion.py:101-117]().

### Deep Fusion (Llama 3.2 Vision)
`DeepFusionModel` implements a more complex integration where encoder information is fused into the decoder's internal layers, typically via cross-attention.

- **Architecture**: In Llama 3.2 Vision, a `Llama3VisionEncoder` (CLIP backbone + Projection Head) feeds into a `TransformerDecoder` that contains `FusionLayer` modules [torchtune/models/llama3_2_vision/_model_builders.py:85-116]().
- **Fusion Layers**: These layers appear at specific intervals (e.g., every 4 layers) and use `TransformerCrossAttentionLayer` to attend to visual features [torchtune/models/llama3_2_vision/_component_builders.py:138-155]().

### Vision-Language Data Flow
The following diagram illustrates how raw images and text are processed into a unified representation for `DeepFusionModel`.

**Diagram: Llama 3.2 Vision Entity Mapping**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw Image"] --> B["Llama3VisionTransform"]
        C["Raw Text"] --> B
        B --> D["Tiled Images & Tokens"]
    end

    subgraph "Encoder Space (Llama3VisionEncoder)"
        D --> E["clip_vision_encoder"]
        E --> F["Llama3VisionProjectionHead"]
        F --> G["Visual Tokens"]
    end

    subgraph "Decoder Space (TransformerDecoder)"
        D --> H["FusionEmbedding"]
        G --> I["FusionLayer (Cross-Attention)"]
        H --> J["Self-Attention Layer"]
        J --> I
    end
    
    style E stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
Sources: [torchtune/models/llama3_2_vision/_model_builders.py:24-64](), [torchtune/models/llama3_2_vision/_component_builders.py:59-131](), [torchtune/modules/model_fusion/_deep_fusion.py:17-40]()

---

## Vision Encoders and CLIP

The `clip_vision_encoder` is the backbone for most multimodal models in torchtune. It is a `VisionTransformer` capable of processing tiled images.

- **Tiling Support**: To handle high-resolution images, torchtune supports tiling where an image is split into multiple tiles, each processed by the encoder. Positional embeddings like `TiledTokenPositionalEmbedding` and `TilePositionalEmbedding` ensure the model maintains spatial awareness across tiles [torchtune/models/clip/_component_builders.py:145-163]().
- **Vision RoPE**: `VisionRotaryPositionalEmbeddings` implements 2D axial RoPE, applying rotation to x and y axes of patches separately [torchtune/modules/position_embeddings.py:127-148]().

Sources: [torchtune/models/clip/_component_builders.py:31-47](), [torchtune/modules/position_embeddings.py:150-170]()

---

## Mixture of Experts (MoE)

Llama 4 models (Scout and Maverick) utilize a Mixture of Experts architecture to scale parameter counts while maintaining constant compute per token.

### Routing and Experts
- **TokenChoiceTopKRouter**: Determines which experts a token should be sent to.
- **GroupedExperts**: A highly optimized module that manages multiple experts. It uses `torch._grouped_mm` (Grouped Matrix Multiplication) for efficient execution on GPUs when experts receive varying numbers of tokens [torchtune/modules/moe/experts.py:18-44]().
- **LoRAGroupedExperts**: An adapter-enabled version of the experts layer for PEFT [torchtune/modules/moe/experts.py:125-170]().

**Diagram: MoE Layer Execution Flow**
```mermaid
graph LR
    subgraph "MoE Module"
        In["Input Tensor"] --> Router["TokenChoiceTopKRouter"]
        Router --> Indices["Expert Indices & Weights"]
        In --> Experts["GroupedExperts"]
        Indices --> Experts
        Experts --> GMM["torch._grouped_mm"]
        GMM --> Out["Combined Output"]
    end
```
Sources: [torchtune/modules/moe/experts.py:80-122](), [torchtune/modules/moe/moe.py:15-30]()

---

## Specialized Components

### T5 Encoder
Used in models requiring cross-attention (like Flamingo-style architectures), the `T5Encoder` provides a robust text representation. It uses relative positional bias and standard `TransformerLayer` blocks [torchtune/models/t5/_encoder.py:16-45]().

### Sample Packing and Masking
For multimodal training, efficiency is gained through sample packing.
- **PackedDataset**: Greedily packs multiple sequences into a single `max_seq_len` [torchtune/datasets/_packed.py:17-81]().
- **packed_block_causal_mask**: A specialized utility that generates a block-diagonal mask. It uses `flex_attention` if available to optimize memory and speed by preventing cross-contamination between packed samples [torchtune/modules/attention_utils.py:133-182]().

### Normalization
Multimodal models often require stable normalization across different modalities.
- **RMSNorm**: Root Mean Square Normalization is implemented in FP32 for numerical stability [torchtune/modules/rms_norm.py:11-41]().
- **TanhGate**: Used in fusion layers to control the flow of information from the encoder into the decoder sequence [torchtune/modules/tanh_gate.py:10-25]().

| Component | Role | Implementation |
| :--- | :--- | :--- |
| `Llama3VisionProjectionHead` | Maps CLIP features to Decoder dim | [torchtune/models/llama3_2_vision/_encoder.py:28]() |
| `FusionEmbedding` | Merges text and vision embeddings | [torchtune/modules/model_fusion/_fusion_layers.py:42]() |
| `VisionRotaryPositionalEmbeddings` | 2D Spatial Positional Encoding | [torchtune/modules/position_embeddings.py:125]() |
| `GroupedExperts` | MoE MLP implementation | [torchtune/modules/moe/experts.py:18]() |

Sources: [torchtune/modules/attention_utils.py:95-130](), [torchtune/modules/rms_norm.py:11-26](), [torchtune/models/llama3_2_vision/_component_builders.py:134-177]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/api_ref_modules.rst](docs/source/api_ref_modules.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [tests/torchtune/modules/test_common_utils.py](tests/torchtune/modules/test_common_utils.py)
- [tests/torchtune/modules/test_early_exit_loss.py](tests/torchtune/modules/test_early_exit_loss.py)
- [tests/torchtune/modules/test_embedding_utils.py](tests/torchtune/modules/test_embedding_utils.py)
- [tests/torchtune/modules/test_layer_dropout.py](tests/torchtune/modules/test_layer_dropout.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)
- [torchtune/modules/__init__.py](torchtune/modules/__init__.py)
- [torchtune/modules/early_exit_loss.py](torchtune/modules/early_exit_loss.py)
- [torchtune/modules/embedding_utils.py](torchtune/modules/embedding_utils.py)
- [torchtune/modules/layer_dropout.py](torchtune/modules/layer_dropout.py)

</details>



## Purpose and Scope

This page provides comprehensive API documentation for all public classes, functions, and modules in torchtune. The API is organized by functional area to facilitate discovering the components you need for fine-tuning workflows.

For conceptual explanations of how these components work together, see [Core Concepts](#3). For practical usage examples, see [Getting Started](#2) and individual recipe documentation in [Training Recipes](#4).

## API Organization

The torchtune API is organized into five main categories:

| Category | Description | Page |
|----------|-------------|------|
| **Recipe APIs** | Training and evaluation recipe classes that orchestrate the fine-tuning workflow | [Recipe APIs](#12.1) |
| **Model APIs** | Model architectures, transformer components, and model builders | [Model APIs](#12.2) |
| **PEFT APIs** | Parameter-efficient fine-tuning modules (LoRA, QLoRA, DoRA) | [PEFT APIs](#12.3) |
| **Checkpointing APIs** | State management, checkpoint loading/saving, and format conversion | [Checkpointing APIs](#12.4) |
| **Distributed Training APIs** | Parallelism utilities, FSDP integration, and metric logging | [Distributed Training APIs](#12.5) |

Sources: [torchtune/_recipe_registry.py:11-23](), [docs/source/api_ref_models.rst:1-10]()

## API Component Relationships

### High-Level Module Structure

The diagram below illustrates the relationship between the high-level package structure and the core modeling components.

```mermaid
graph TB
    subgraph "torchtune Package Structure"
        recipes["recipes/<br/>Recipe Scripts"]
        models["torchtune.models<br/>Model Builders & Components"]
        modules["torchtune.modules<br/>Core Building Blocks"]
        training["torchtune.training<br/>Training Infrastructure"]
        datasets["torchtune.datasets<br/>Dataset Handlers"]
        config["torchtune.config<br/>Configuration System"]
    end
    
    subgraph "Core Modules (torchtune.modules)"
        transformer["TransformerDecoder"]
        attention["MultiHeadAttention"]
        kvcache["KVCache"]
        peft["LoRALinear<br/>QATLoRALinear<br/>AdapterModule"]
        layers["TransformerSelfAttentionLayer<br/>TransformerCrossAttentionLayer"]
        fusion["DeepFusionModel<br/>EarlyFusionModel"]
    end
    
    subgraph "Training Infrastructure (torchtune.training)"
        checkpointers["FullModelHFCheckpointer<br/>FullModelMetaCheckpointer<br/>DistributedCheckpointer"]
        loggers["MetricLoggerInterface<br/>WandBLogger<br/>TensorBoardLogger"]
        distributed["ParallelDims<br/>shard_model<br/>prepare_mha_for_tp"]
    end
    
    subgraph "Model Builders (torchtune.models.*)"
        llama_builders["llama3_8b<br/>lora_llama3_8b<br/>qlora_llama3_8b"]
        llama4_builders["llama4_scout_17b_16e<br/>llama4_maverick_17b_128e"]
        other_builders["gemma2_9b<br/>mistral_7b<br/>phi4_14b<br/>qwen3_8b"]
    end
    
    recipes --> config
    recipes --> models
    recipes --> training
    recipes --> datasets
    
    models --> modules
    llama_builders --> transformer
    llama_builders --> peft
    llama4_builders --> fusion
    other_builders --> transformer
    
    transformer --> layers
    layers --> attention
    attention --> kvcache
    
    training --> checkpointers
    training --> loggers
    training --> distributed
```

Sources: [torchtune/modules/__init__.py:7-66](), [docs/source/api_ref_models.rst:32-41](), [docs/source/api_ref_modules.rst:10-29]()

### Recipe to API Component Flow

Recipes act as the glue code, orchestrating the interaction between models, datasets, and distributed infrastructure.

```mermaid
graph LR
    subgraph "Recipe Initialization"
        recipe_class["Recipe Class<br/>(e.g. LoRAFinetuneRecipeDistributed)"]
        config_parse["@config.parse decorator"]
        setup_method["setup() method"]
    end
    
    subgraph "Component Instantiation"
        model_builder["Model Builder<br/>(e.g. lora_llama3_8b)"]
        checkpointer["Checkpointer<br/>(e.g. FullModelHFCheckpointer)"]
        optimizer["Optimizer<br/>(e.g. AdamW)"]
        dataset["Dataset<br/>(e.g. chat_dataset)"]
    end
    
    subgraph "Core Components"
        transformer["TransformerDecoder"]
        lora_modules["LoRALinear modules"]
        parallel["ParallelDims<br/>shard_model"]
    end
    
    subgraph "Training Loop"
        forward["model.forward()"]
        backward["loss.backward()"]
        checkpoint_save["checkpointer.save_checkpoint()"]
        log_metrics["metric_logger.log()"]
    end
    
    config_parse --> recipe_class
    recipe_class --> setup_method
    setup_method --> model_builder
    setup_method --> checkpointer
    setup_method --> optimizer
    setup_method --> dataset
    
    model_builder --> transformer
    model_builder --> lora_modules
    setup_method --> parallel
    
    recipe_class --> forward
    forward --> backward
    backward --> checkpoint_save
    backward --> log_metrics
```

Sources: [torchtune/_recipe_registry.py:24-43](), [torchtune/modules/embedding_utils.py:25-54]()

## API Categories Overview

### Recipe APIs (Page 12.1)

Recipe APIs define the training workflow orchestration. Each recipe class implements the complete training lifecycle including setup, training loop, checkpointing, and cleanup. Recent additions include support for **Llama4** and **Qwen3** architectures.

**Key Classes:**
- `FullFinetuneRecipeDistributed` - Full parameter fine-tuning with FSDP.
- `LoRAFinetuneRecipeDistributed` - LoRA fine-tuning with FSDP.
- `GRPOFullFinetuneRecipeDistributed` - Group Relative Policy Optimization for RL.
- `QATRecipeDistributed` - Quantization-aware training.
- `KDRecipeSingleDevice` - Knowledge distillation on a single GPU.

See [Recipe APIs](#12.1) for detailed documentation.

Sources: [torchtune/_recipe_registry.py:132-178](), [README.md:13-20]()

### Model APIs (Page 12.2)

Model APIs provide pre-built model architectures and their constituent components. This includes transformer decoders, attention mechanisms, and model builders for popular LLM families including Llama 3.3, Llama 4 (Scout/Maverick), and Qwen 2.5/3.

**Key Components:**
- `TransformerDecoder`: Main decoder architecture with token embeddings, layer stack, and output projection [torchtune/modules/transformer.py:32]().
- `MultiHeadAttention`: Multi-head attention with support for MHA, GQA, and MQA [torchtune/modules/attention.py:14]().
- `KVCache`: Key-value cache for efficient autoregressive inference [torchtune/modules/kv_cache.py:19]().
- `EarlyFusionModel`: Base class for multimodal fusion [torchtune/modules/model_fusion.py]().
- `VisionTransformer`: Encoder for vision-language tasks [torchtune/modules/vision_transformer.py:35]().

See [Model APIs](#12.2) for detailed documentation.

Sources: [docs/source/api_ref_models.rst:42-62](), [torchtune/modules/__init__.py:39-66]()

### PEFT APIs (Page 12.3)

PEFT (Parameter-Efficient Fine-Tuning) APIs implement memory-efficient fine-tuning techniques that freeze base model weights and train small adapter modules.

**Key Classes:**
- `LoRALinear`: LoRA-augmented linear layer with low-rank adapters [torchtune/modules/peft.py]().
- `DoRALinear`: Weight-decomposed LoRA variant [torchtune/modules/peft.py]().
- `FrozenNF4Linear`: Linear layer using 4-bit NormalFloat for QLoRA [torchtune/modules/low_precision.py:22]().
- `AdapterModule`: Base class for all adapter-based modules.

See [PEFT APIs](#12.3) for detailed documentation.

Sources: [docs/source/api_ref_modules.rst:81-96](), [torchtune/modules/__init__.py:22-22]()

### Checkpointing APIs (Page 12.4)

Checkpointing APIs handle model state persistence, format conversion, and checkpoint loading/saving across different formats (HuggingFace, Meta, TorchTune).

**Key Classes:**
- `FullModelHFCheckpointer`: Load/save HuggingFace safetensors format.
- `FullModelMetaCheckpointer`: Load/save Meta .pth format.
- `DistributedCheckpointer`: Distributed checkpointing using PyTorch DCP.
- `CheckpointClient`: Orchestrates checkpoint operations.

See [Checkpointing APIs](#12.4) for detailed documentation.

Sources: [README.md:142-152](), [torchtune/training/]()

### Distributed Training APIs (Page 12.5)

Distributed Training APIs enable multi-GPU and multi-node training through parallelism strategies, model sharding, and distributed logging.

**Key Components:**
- `ParallelDims`: Configure data parallel, tensor parallel, and context parallel dimensions.
- `shard_model()`: Apply FSDP sharding to model layers.
- `MetricLoggerInterface`: Base interface for metric loggers (WandB, TensorBoard, MLFlow).
- `gather_cpu_state_dict()`: Collect sharded state dicts to rank 0 [tests/torchtune/modules/test_embedding_utils.py:24]().

See [Distributed Training APIs](#12.5) for detailed documentation.

Sources: [README.md:15-17](), [torchtune/training/]()

## API Usage Patterns

### Typical Import Patterns

```python
# Model builders
from torchtune.models.llama3_2 import llama3_2, lora_llama3_2

# Core modules
from torchtune.modules import TransformerDecoder, MultiHeadAttention, KVCache
from torchtune.modules.embedding_utils import resize_token_embeddings

# Training infrastructure
from torchtune.training import FullModelHFCheckpointer
from torchtune.training.distributed import ParallelDims
```

### Component Instantiation via Config

All components can be instantiated via the configuration system using the `_component_` field. The `config.instantiate()` function converts these configurations into Python objects at runtime.

Sources: [torchtune/modules/embedding_utils.py:25-48](), [torchtune/modules/early_exit_loss.py:67-95]()

## Cross-Reference to Detailed API Documentation

For detailed class signatures, method documentation, and parameter descriptions, see the sub-pages:

- **[Recipe APIs](#12.1)** — All recipe class documentation.
- **[Model APIs](#12.2)** — TransformerDecoder, MultiHeadAttention, KVCache, and model builders.
- **[PEFT APIs](#12.3)** — LoRALinear, QATLoRALinear, adapter utilities.
- **[Checkpointing APIs](#12.4)** — All checkpointer classes and checkpoint utilities.
- **[Distributed Training APIs](#12.5)** — ParallelDims, FSDP utilities, metric loggers.

Sources: [docs/source/api_ref_models.rst:1-10](), [docs/source/api_ref_modules.rst:1-10]()

---

# Page: Recipe APIs

# Recipe APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/dev/3B_full_grpo.yaml](recipes/configs/dev/3B_full_grpo.yaml)
- [recipes/dev/async_grpo_full_finetune_distributed.py](recipes/dev/async_grpo_full_finetune_distributed.py)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/grpo_full_finetune_distributed.py](recipes/dev/grpo_full_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [torchtune/dev/grpo/data.py](torchtune/dev/grpo/data.py)
- [torchtune/dev/grpo/loss.py](torchtune/dev/grpo/loss.py)
- [torchtune/dev/grpo/rewards.py](torchtune/dev/grpo/rewards.py)
- [torchtune/dev/grpo/types.py](torchtune/dev/grpo/types.py)
- [torchtune/dev/rl/types.py](torchtune/dev/rl/types.py)

</details>



## Purpose and Scope

This document provides a comprehensive API reference for all recipe classes in TorchTune. Recipes are the core execution units that orchestrate training workflows, implementing the complete training loop including model initialization, data loading, optimization, checkpointing, and logging. For conceptual information about the recipe system architecture, see [Recipe System](#3.2). For guides on using specific training techniques, see [Training Recipes](#4).

All recipe classes implement the `FTRecipeInterface` and follow a consistent lifecycle pattern with `__init__()`, `setup()`, and `train()` methods. This page documents the public API surface, common attributes, and specific features of each recipe class, including distributed and single-device variants for full fine-tuning, LoRA, DPO, PPO, QAT, Knowledge Distillation, and GRPO.

---

## Recipe Interface Contract

All training recipes implement `FTRecipeInterface`, which defines the standard recipe lifecycle.

### FTRecipeInterface

**Source:** [torchtune/recipe_interfaces.py:15-40]()

The base interface that all recipes must implement.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(cfg: DictConfig) -> None` | Initialize recipe attributes from configuration |
| `setup` | `(cfg: DictConfig) -> None` | Load checkpoints, initialize model/optimizer/data |
| `train` | `() -> None` | Execute the training loop |
| `cleanup` | `() -> None` | Optional cleanup method (default: no-op) |

**Key Attributes Set in `__init__`:**
- `seed`: Random seed for reproducibility [recipes/full_finetune_distributed.py:276-278]()
- `epochs_run`: Number of epochs completed (for checkpointing) [recipes/full_finetune_distributed.py:279-279]()
- `total_epochs`: Total epochs to train [recipes/full_finetune_distributed.py:280-280]()
- `max_steps_per_epoch`: Optional cap on steps per epoch [recipes/full_finetune_distributed.py:281-281]()
- `global_step`: Total training steps completed [recipes/full_finetune_distributed.py:282-282]()

---

## Recipe Lifecycle

### Recipe Execution Flow
"Natural Language Space" (User Intent) to "Code Entity Space" (Implementation).

```mermaid
sequenceDiagram
    participant User
    participant Config as "omegaconf.DictConfig"
    participant Recipe as "torchtune.recipe_interfaces.FTRecipeInterface"
    participant Components as "nn.Module / Optimizer / DataLoader"
    
    User->>Config: Parse YAML + CLI overrides
    User->>Recipe: __init__(cfg)
    Note over Recipe: Set device, dtype, seed<br/>Initialize logging attributes<br/>Set training flags
    
    User->>Recipe: setup(cfg)
    Recipe->>Recipe: _setup_model()
    Recipe->>Recipe: _setup_optimizer()
    Recipe->>Recipe: _setup_data()
    Recipe->>Recipe: _setup_lr_scheduler()
    Recipe->>Components: Load checkpoint state via CheckpointClient
    Recipe->>Components: Instantiate from config
    Note over Recipe: Update recipe state<br/>Compute steps_per_epoch
    
    User->>Recipe: train()
    loop For each epoch
        loop For each batch
            Recipe->>Recipe: Forward pass
            Recipe->>Recipe: Backward pass
            Recipe->>Recipe: Optimizer step
            Recipe->>Recipe: Log metrics via MetricLoggerInterface
        end
        Recipe->>Recipe: Save checkpoint
    end
    Recipe->>Recipe: Save final checkpoint
```

**Sources:** [recipes/full_finetune_distributed.py:133-500](), [recipes/lora_finetune_single_device.py:137-367]()

---

## Common Recipe Components

All recipes share common setup methods and patterns. These methods are prefixed with `_setup_` and are called during the `setup()` phase.

### Common Setup Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `_setup_model()` | Initialize model, apply PEFT, sharding, activation checkpointing | `nn.Module` |
| `_setup_optimizer()` | Instantiate optimizer, load state dict | `Optimizer` |
| `_setup_data()` | Create dataset, sampler, dataloader | `DataLoader` |
| `_setup_lr_scheduler()` | Instantiate learning rate scheduler | `LRScheduler` |
| `_setup_profiler()` | Setup PyTorch profiler | `Profiler` or `DummyProfiler` |

### Common Configuration Parameters

All recipes accept these configuration parameters:

```yaml
# Device and precision
device: cuda                    # Device type (cuda, cpu, xpu, npu)
dtype: bf16                     # Training precision (fp32, bf16)
compile: false                  # torch.compile model/loss

# Training loop
epochs: 3                       # Total epochs
max_steps_per_epoch: null       # Cap steps per epoch
batch_size: 2                   # Per-device batch size
gradient_accumulation_steps: 1  # Accumulate gradients

# Checkpointing
resume_from_checkpoint: false   # Resume from checkpoint
output_dir: /tmp/output        # Output directory
save_every_n_steps: null       # Save frequency (null = epoch boundaries)
enable_async_checkpointing: false  # Async checkpoint saves

# Memory optimization
enable_activation_checkpointing: false  # Recompute activations
enable_activation_offloading: false     # Offload activations to CPU

# Logging
log_every_n_steps: 1           # Logging frequency
log_peak_memory_stats: false   # Log memory statistics
log_level: INFO                # Logging level

# Misc
seed: 123                      # Random seed
clip_grad_norm: null           # Gradient clipping (null = disabled)
```

**Sources:** [recipes/full_finetune_distributed.py:133-283](), [recipes/lora_finetune_single_device.py:137-203]()

---

## Full Fine-tuning Recipes

### FullFinetuneRecipeDistributed

**Source:** [recipes/full_finetune_distributed.py:53-1528]()

Full fine-tuning with FSDP for distributed training across 1-8 GPUs.

**Key Features:**
- FSDP with CPU offload (`fsdp_cpu_offload`) [recipes/full_finetune_distributed.py:59-63]()
- Tensor Parallelism (`tensor_parallel_dim`) [recipes/full_finetune_distributed.py:186-186]()
- Context Parallelism (`context_parallel_dim`) [recipes/full_finetune_distributed.py:187-187]()
- Float8 training (`enable_fp8_training`) [recipes/full_finetune_distributed.py:223-223]()
- Optimizer in backward (`optimizer_in_bwd`) [recipes/full_finetune_distributed.py:207-207]()
- Selective activation checkpointing (`ac_mode`) [recipes/full_finetune_distributed.py:231-231]()

### FullFinetuneRecipeSingleDevice

**Source:** [recipes/full_finetune_single_device.py:39-825]()

Full fine-tuning optimized for single GPU training.

**Key Features:**
- Optimizer in backward (`optimizer_in_bwd`) [recipes/full_finetune_single_device.py:82-87]()
- Lower-precision optimizers via `bitsandbytes` [recipes/full_finetune_single_device.py:88-91]()
- Token embeddings resizing [recipes/full_finetune_single_device.py:150-150]()

---

## LoRA Fine-tuning Recipes

### LoRAFinetuneRecipeDistributed

**Source:** [recipes/lora_finetune_distributed.py:49-1011]()

**Key Features:**
- LoRA adapters with rank/alpha configuration [recipes/lora_finetune_distributed.py:137-137]()
- DoRA support (Weight-Decomposed Low-Rank Adaptation) [recipes/lora_finetune_distributed.py:31-31]()
- Save adapter weights only or merged weights [recipes/lora_finetune_distributed.py:100-103]()

### LoRAFinetuneRecipeSingleDevice

**Source:** [recipes/lora_finetune_single_device.py:55-844]()

**Key Features:**
- Single-device optimization for LoRA [recipes/lora_finetune_single_device.py:57-58]()
- Support for `bitsandbytes` 8-bit AdamW and Paged AdamW [recipes/lora_finetune_single_device.py:98-101]()

---

## Preference Optimization Recipes

### LoRADPORecipeDistributed

**Source:** [recipes/lora_dpo_distributed.py:45-790]()

Implements Direct Preference Optimization (DPO) and Rejection Sampling Optimization (RSO) [recipes/lora_dpo_distributed.py:112-115]().

**Key Methods:**
- `concatenated_forward`: Single forward pass for chosen + rejected samples [recipes/lora_dpo_distributed.py:575-603]().
- `_compute_loss`: Calculates DPO loss between policy and reference model logprobs [recipes/lora_dpo_distributed.py:605-627]().

### PPOFullFinetuneRecipeSingleDevice

**Source:** [recipes/ppo_full_finetune_single_device.py:37-939]()

Full model PPO implementation involving Policy, Reference, Value, and Reward models [recipes/ppo_full_finetune_single_device.py:64-65]().

**Key Batch Size Parameters:**
- `batch_size`: Total samples for a single trajectory [recipes/ppo_full_finetune_single_device.py:61-61]().
- `forward_batch_size`: Mini-batch size for trajectory generation [recipes/ppo_full_finetune_single_device.py:62-63]().
- `ppo_batch_size`: Samples used for a single PPO optimization step [recipes/ppo_full_finetune_single_device.py:64-65]().

### GRPOFullFinetuneRecipeDistributed

**Source:** [recipes/dev/grpo_full_finetune_distributed.py]()

Implements Group Relative Policy Optimization (GRPO), a variant of PPO that removes the need for a separate Value model by using group-based reward normalization.

---

## Quantization-Aware Training (QAT) Recipes

### QATRecipeDistributed

**Source:** [recipes/qat_distributed.py:48-1447]()

Performs fake quantization on weights and/or activations during full fine-tuning [recipes/qat_distributed.py:54-57]().

**Key Features:**
- `fake_quant_after_n_steps`: Delayed fake quantization to allow values to stabilize [recipes/qat_distributed.py:59-62]().
- Distributed training support with FSDP [recipes/qat_distributed.py:63-67]().

### QATLoRAFinetuneRecipeDistributed

**Source:** [recipes/qat_lora_finetune_distributed.py:51-1166]()

Combines LoRA adapters with QAT, swapping standard LoRA layers for QAT-aware variants [recipes/qat_lora_finetune_distributed.py:47-47]().

---

## Knowledge Distillation Recipes

### KDRecipeSingleDevice

**Source:** [recipes/knowledge_distillation_single_device.py:40-666]()

Trains a student model to match the output distributions of a larger teacher model [recipes/knowledge_distillation_single_device.py:42-43]().

**Key Features:**
- `kd_ratio`: Controls the balance between cross-entropy loss and distillation loss [recipes/knowledge_distillation_single_device.py:143-143]().
- Student can be a LoRA-enabled model [recipes/knowledge_distillation_single_device.py:77-79]().

---

## System Architecture Diagram

### Training Logic to Code Entity Mapping
This diagram bridges "Natural Language Space" (Training Loop Concepts) to "Code Entity Space" (Recipe Implementation).

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Data["Data Loading"]
        Optim["Optimization"]
        Check["Checkpointing"]
        Dist["Distributed Scaling"]
    end

    subgraph "Code Entities (torchtune.recipes)"
        Data --> Loader["torchdata.stateful_dataloader.StatefulDataLoader"]
        Optim --> GradAcc["gradient_accumulation_steps"]
        Optim --> OptBwd["torchtune.modules.optim.OptimizerInBackward"]
        Check --> Client["torchtune.training.checkpointing.CheckpointClient"]
        Dist --> FSDP["torch.distributed.fsdp.FullyShardedDataParallel"]
        Dist --> TP["torch.distributed.tensor.parallel.parallelize_module"]
    end

    subgraph "Recipe Lifecycle (FTRecipeInterface)"
        Loader -.-> SetupData["_setup_data()"]
        OptBwd -.-> SetupOpt["_setup_optimizer()"]
        Client -.-> SetupModel["_setup_model()"]
        FSDP -.-> SetupModel
        TP -.-> SetupModel
    end
```

**Sources:** [recipes/full_finetune_distributed.py:24-34](), [recipes/full_finetune_single_device.py:19-28](), [recipes/lora_finetune_distributed.py:22-36]()

---

## Recipe Selection Guide

| Use Case | Recommended Recipe | Key Config |
|----------|-------------------|------------|
| Full fine-tune, single GPU | `FullFinetuneRecipeSingleDevice` | `device: cuda` |
| Full fine-tune, multi-GPU | `FullFinetuneRecipeDistributed` | `fsdp_cpu_offload: false` |
| LoRA fine-tune, single GPU | `LoRAFinetuneRecipeSingleDevice` | `lora_rank: 8` |
| LoRA fine-tune, multi-GPU | `LoRAFinetuneRecipeDistributed` | `lora_rank: 8` |
| Preference alignment (DPO) | `LoRADPORecipeDistributed` | `loss: DPOLoss` |
| RLHF (PPO) | `PPOFullFinetuneRecipeSingleDevice` | `ppo_epochs: 4` |
| RLHF (GRPO) | `GRPOFullFinetuneRecipeDistributed` | `num_generations: 8` |
| QAT full model | `QATRecipeDistributed` | `quantizer: Int8DynActInt4WeightQATQuantizer` |
| Knowledge distillation | `KDRecipeSingleDevice` | `kd_ratio: 0.5` |

**Sources:** [recipes/full_finetune_distributed.py:53-131](), [recipes/lora_finetune_distributed.py:49-132](), [recipes/lora_dpo_distributed.py:45-128](), [recipes/ppo_full_finetune_single_device.py:37-110]()

---

# Page: Model APIs

# Model APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_generation.rst](docs/source/api_ref_generation.rst)
- [docs/source/api_ref_modules.rst](docs/source/api_ref_modules.rst)
- [tests/torchtune/generation/test_generation.py](tests/torchtune/generation/test_generation.py)
- [tests/torchtune/modules/model_fusion/__init__.py](tests/torchtune/modules/model_fusion/__init__.py)
- [tests/torchtune/modules/model_fusion/test_deep_fusion.py](tests/torchtune/modules/model_fusion/test_deep_fusion.py)
- [tests/torchtune/modules/model_fusion/test_early_fusion.py](tests/torchtune/modules/model_fusion/test_early_fusion.py)
- [tests/torchtune/modules/model_fusion/test_fusion_layers.py](tests/torchtune/modules/model_fusion/test_fusion_layers.py)
- [tests/torchtune/modules/model_fusion/test_fusion_utils.py](tests/torchtune/modules/model_fusion/test_fusion_utils.py)
- [tests/torchtune/modules/test_attention.py](tests/torchtune/modules/test_attention.py)
- [tests/torchtune/modules/test_common_utils.py](tests/torchtune/modules/test_common_utils.py)
- [tests/torchtune/modules/test_early_exit_loss.py](tests/torchtune/modules/test_early_exit_loss.py)
- [tests/torchtune/modules/test_embedding_utils.py](tests/torchtune/modules/test_embedding_utils.py)
- [tests/torchtune/modules/test_kv_cache.py](tests/torchtune/modules/test_kv_cache.py)
- [tests/torchtune/modules/test_layer_dropout.py](tests/torchtune/modules/test_layer_dropout.py)
- [tests/torchtune/modules/test_transformer_decoder.py](tests/torchtune/modules/test_transformer_decoder.py)
- [torchtune/generation/__init__.py](torchtune/generation/__init__.py)
- [torchtune/generation/_generation.py](torchtune/generation/_generation.py)
- [torchtune/models/gemma2/_attention.py](torchtune/models/gemma2/_attention.py)
- [torchtune/modules/__init__.py](torchtune/modules/__init__.py)
- [torchtune/modules/attention.py](torchtune/modules/attention.py)
- [torchtune/modules/early_exit_loss.py](torchtune/modules/early_exit_loss.py)
- [torchtune/modules/embedding_utils.py](torchtune/modules/embedding_utils.py)
- [torchtune/modules/kv_cache.py](torchtune/modules/kv_cache.py)
- [torchtune/modules/layer_dropout.py](torchtune/modules/layer_dropout.py)
- [torchtune/modules/model_fusion/__init__.py](torchtune/modules/model_fusion/__init__.py)
- [torchtune/modules/model_fusion/_deep_fusion.py](torchtune/modules/model_fusion/_deep_fusion.py)
- [torchtune/modules/model_fusion/_early_fusion.py](torchtune/modules/model_fusion/_early_fusion.py)
- [torchtune/modules/model_fusion/_fusion_layers.py](torchtune/modules/model_fusion/_fusion_layers.py)
- [torchtune/modules/model_fusion/_fusion_utils.py](torchtune/modules/model_fusion/_fusion_utils.py)
- [torchtune/modules/transformer.py](torchtune/modules/transformer.py)

</details>



## Purpose and Scope

This page documents the core model architecture APIs in torchtune, including `TransformerDecoder`, `MultiHeadAttention`, `KVCache`, `EarlyFusionModel`, and model builder functions across supported families. These components form the foundation of all LLM and multimodal implementations in torchtune.

For parameter-efficient fine-tuning APIs (LoRA, QLoRA), see [PEFT APIs](#12.3). For recipe-level APIs, see [Recipe APIs](#12.1). For architectural concepts, see [Model Architecture](#3.3).

---

## Core Architecture Components

The model architecture in torchtune is built from composable PyTorch modules. The core components follow a hierarchical structure:

Title: Model Component Hierarchy
```mermaid
graph TB
    subgraph "Top Level"
        TD["TransformerDecoder"]
        EFM["EarlyFusionModel"]
    end
    
    subgraph "Layer Level"
        TSAL["TransformerSelfAttentionLayer"]
        TCAL["TransformerCrossAttentionLayer"]
    end
    
    subgraph "Attention Components"
        MHA["MultiHeadAttention"]
        KVC["KVCache"]
        ROPE["RotaryPositionalEmbeddings"]
    end
    
    subgraph "Projections"
        QPROJ["q_proj: nn.Linear"]
        KPROJ["k_proj: nn.Linear"]
        VPROJ["v_proj: nn.Linear"]
        OPROJ["output_proj: nn.Linear"]
    end
    
    subgraph "Feed Forward"
        MLP["FeedForward / MLP"]
    end
    
    TD --> TSAL
    EFM --> TD
    TSAL --> MHA
    TSAL --> MLP
    TCAL --> MHA
    TCAL --> MLP
    MHA --> QPROJ
    MHA --> KPROJ
    MHA --> VPROJ
    MHA --> OPROJ
    MHA --> KVC
    MHA --> ROPE
```

**Sources:** [torchtune/modules/transformer.py:17-402](), [torchtune/modules/attention.py:18-101](), [torchtune/modules/kv_cache.py:11-30](), [torchtune/modules/model_fusion/_early_fusion.py:17-82]()

---

## TransformerDecoder

The `TransformerDecoder` class is the primary model container that orchestrates token embeddings, transformer layers, normalization, and output projection.

### Class Definition

Title: TransformerDecoder Structure
```mermaid
classDiagram
    class TransformerDecoder {
        +tok_embeddings: nn.Embedding
        +layers: nn.ModuleList
        +norm: nn.Module
        +output: nn.Linear
        +max_seq_len: int
        +num_heads: int
        +head_dim: int
        +setup_caches(batch_size, dtype, encoder_max_seq_len, decoder_max_seq_len)
        +caches_are_setup() bool
        +caches_are_enabled() bool
        +reset_caches()
        +forward(tokens, mask, encoder_input, encoder_mask, input_pos, input_embeds)
    }
```

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `tok_embeddings` | `nn.Embedding` | Token embedding layer mapping token IDs to embedding space [torchtune/modules/transformer.py:331-402]() |
| `layers` | `nn.ModuleList` | List of transformer layers (self-attention or cross-attention) [torchtune/modules/transformer.py:331-402]() |
| `max_seq_len` | `int` | Maximum sequence length supported (used for RoPE cache) [torchtune/modules/transformer.py:331-402]() |
| `num_heads` | `int` | Number of query heads (for KV cache setup) [torchtune/modules/transformer.py:331-402]() |
| `head_dim` | `int` | Dimension per attention head (for KV cache setup) [torchtune/modules/transformer.py:331-402]() |
| `norm` | `nn.Module` | Final normalization layer before output projection [torchtune/modules/transformer.py:331-402]() |
| `output` | `nn.Linear` | Output projection to vocabulary size [torchtune/modules/transformer.py:331-402]() |

### Forward Pass

The forward method accepts either `tokens` (token IDs) or `input_embeds` (pre-computed embeddings):

Title: TransformerDecoder Forward Flow
```mermaid
sequenceDiagram
    participant User
    participant TD as TransformerDecoder
    participant Embed as tok_embeddings
    participant Layers as transformer layers
    participant Norm as norm
    participant Output as output projection
    
    User->>TD: forward(tokens, mask, input_pos)
    TD->>Embed: tokens → embeddings
    
    loop For each layer
        TD->>Layers: layer.forward(h, mask, input_pos)
        Layers-->>TD: h (updated)
    end
    
    TD->>Norm: norm(h)
    TD->>Output: output(normed_h)
    Output-->>User: logits [b, s, vocab_size]
```

**Input Shapes:**
- `tokens`: `[batch_size, seq_len]` - token IDs [torchtune/modules/transformer.py:413-491]()
- `mask`: `[batch_size, seq_len, seq_len]` or `BlockMask` - attention mask [torchtune/modules/transformer.py:413-491]()
- `input_pos`: `[batch_size, seq_len]` - position IDs for packed sequences or inference [torchtune/modules/transformer.py:413-491]()

**Sources:** [torchtune/modules/transformer.py:331-402](), [torchtune/modules/transformer.py:413-491](), [torchtune/modules/transformer.py:574-699]()

---

## Transformer Layers

torchtune provides two types of transformer layers: self-attention and cross-attention. Both follow a pre-norm architecture with residual connections.

### TransformerSelfAttentionLayer

This layer is the standard block for causal LLMs like Llama2 and Llama3.

Title: Self-Attention Layer Logic
```mermaid
graph LR
    X["Input x"] --> SAN["sa_norm"]
    SAN --> ATTN["self.attn (MultiHeadAttention)"]
    ATTN --> SCALE1["sa_scale"]
    SCALE1 --> ADD1["+"]
    X --> ADD1
    ADD1 --> MLPN["mlp_norm"]
    MLPN --> MLP["self.mlp"]
    MLP --> SCALE2["mlp_scale"]
    SCALE2 --> ADD2["+"]
    ADD1 --> ADD2
    ADD2 --> OUT["Output"]
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `attn` | `MultiHeadAttention` | Self-attention module [torchtune/modules/transformer.py:17-30]() |
| `mlp` | `nn.Module` | Feed-forward module [torchtune/modules/transformer.py:17-30]() |
| `sa_norm` | `nn.Module` | Normalization before self-attention [torchtune/modules/transformer.py:17-30]() |
| `mlp_norm` | `nn.Module` | Normalization before MLP [torchtune/modules/transformer.py:17-30]() |
| `mask_mod` | `Callable` | Optional mask modification for chunked attention [torchtune/modules/transformer.py:17-30]() |

### TransformerCrossAttentionLayer

Cross-attention layers enable interaction between decoder tokens and encoder embeddings (e.g., in Llama 3.2 Vision).

**Key Difference:** Cross-attention requires `encoder_input` (key/value source) separate from `x` (query source). The layer includes logic to handle tokens that don't attend to any encoder inputs [torchtune/modules/transformer.py:144-314]().

**Sources:** [torchtune/modules/transformer.py:17-142](), [torchtune/modules/transformer.py:144-314]()

---

## MultiHeadAttention

The `MultiHeadAttention` module implements multi-head, grouped-query (GQA), and multi-query (MQA) attention variants.

### Attention Variants

Title: Attention Head Configurations
```mermaid
graph TB
    subgraph "Multi-Head Attention (MHA)"
        Q1["q"] --> K1["k"]
        Q2["q"] --> K2["k"]
        Q3["q"] --> K3["k"]
        Q4["q"] --> K4["k"]
    end
    
    subgraph "Grouped-Query Attention (GQA)"
        Q5["q"] --> K5["k"]
        Q6["q"] -.-> K5
        Q7["q"] --> K6["k"]
        Q8["q"] -.-> K6
    end
    
    subgraph "Multi-Query Attention (MQA)"
        Q9["q"] --> K7["k"]
        Q10["q"] -.-> K7
        Q11["q"] -.-> K7
        Q12["q"] -.-> K7
    end
```

**Variants:**
- **MHA**: `num_kv_heads == num_heads` [torchtune/modules/attention.py:18-81]()
- **GQA**: `num_kv_heads < num_heads` [torchtune/modules/attention.py:18-81]()
- **MQA**: `num_kv_heads == 1` [torchtune/modules/attention.py:18-81]()

### Key Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `embed_dim` | `int` | Model embedding dimension [torchtune/modules/attention.py:83-101]() |
| `num_heads` | `int` | Number of query heads [torchtune/modules/attention.py:83-101]() |
| `num_kv_heads` | `int` | Number of key/value heads [torchtune/modules/attention.py:83-101]() |
| `head_dim` | `int` | Dimension per head [torchtune/modules/attention.py:83-101]() |
| `q_proj` | `nn.Module` | Query projection layer [torchtune/modules/attention.py:83-101]() |
| `kv_cache` | `KVCache` | Optional key-value cache for inference [torchtune/modules/attention.py:83-101]() |

**Sources:** [torchtune/modules/attention.py:18-304]()

---

## KVCache

The `KVCache` module stores past key and value tensors during autoregressive inference to avoid recomputation.

### Class Structure

Title: KVCache Implementation
```mermaid
classDiagram
    class KVCache {
        +k_cache: Tensor [b, n_kv, max_seq, h_d]
        +v_cache: Tensor [b, n_kv, max_seq, h_d]
        +cache_pos: Tensor [max_seq]
        +batch_size: int
        +reset()
        +update(k_val, v_val) tuple[Tensor, Tensor]
        +size: int
    }
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `update(k_val, v_val)` | Append new key/value tensors to cache and return full buffers [torchtune/modules/kv_cache.py:54-116]() |
| `reset()` | Zero out cache buffers and reset position tracker [torchtune/modules/kv_cache.py:44-49]() |
| `size` | Property returning current cache size (number of tokens cached) [torchtune/modules/kv_cache.py:50-52]() |

**Sources:** [torchtune/modules/kv_cache.py:11-117]()

---

## EarlyFusionModel

`EarlyFusionModel` is a fused architecture where pretrained encoders (e.g., CLIP) are combined with a decoder at the input level.

### Key Features
- **Shared Embeddings**: The decoder's `tok_embeddings` are moved to the parent `EarlyFusionModel` [torchtune/modules/model_fusion/_early_fusion.py:32-35]().
- **Trainable Logic**: Supports freezing/unfreezing encoders, decoder, and fusion parameters independently [torchtune/modules/model_fusion/_early_fusion.py:74-82]().
- **Interchangeable API**: Has the same methods and forward signature as `TransformerDecoder` [torchtune/modules/model_fusion/_early_fusion.py:24-29]().

**Sources:** [torchtune/modules/model_fusion/_early_fusion.py:17-117]()

---

## Generation APIs

torchtune provides high-level utilities for text generation using the model APIs.

### generate_next_token
This function handles a single step of autoregressive generation, including model invocation and sampling.

Title: Single Token Generation Step
```mermaid
sequenceDiagram
    participant Recipe
    participant GNT as generate_next_token
    participant Model as TransformerDecoder
    participant Sample as sample
    
    Recipe->>GNT: (model, input_pos, x)
    GNT->>Model: forward(x, input_pos, mask)
    Model-->>GNT: logits [bsz, seq, vocab]
    GNT->>GNT: Take last token logits
    GNT->>Sample: sample(logits, temp, top_k)
    Sample-->>GNT: next_token_id
    GNT-->>Recipe: (next_token_id, logits)
```

**Key Functions:**
- `sample()`: Supports temperature and top-k sampling [torchtune/generation/_generation.py:19-69]().
- `get_causal_mask_from_padding_mask()`: Converts padding masks to causal masks for static KV caches [torchtune/generation/_generation.py:127-158]().

**Sources:** [torchtune/generation/_generation.py:19-112](), [torchtune/generation/_generation.py:127-172]()

---

## Model Builders

torchtune provides builder functions for instantiating specific model architectures. These functions encapsulate model-specific hyperparameters.

### Llama Family Builders
- `llama2()`: Standard Llama2 builder [torchtune/models/llama2/llama2.py]().
- `llama3_8b()`: Configures Llama3 with 128k vocab and GQA [torchtune/models/llama3/llama3_8b.py]().
- `llama3_2_vision_11b()`: Multimodal builder using `EarlyFusionModel` [torchtune/models/llama3_2_vision/llama3_2_vision_11b.py]().

### Specialized Builders
- `gemma2()`: Supports sliding window attention and logit soft-capping [torchtune/models/gemma2/_model_builders.py:1-298]().
- `classifier_model()`: Wraps a decoder with a classification head for reward modeling or sequence classification [torchtune/modules/classifier.py:10-10]().

**Sources:** [torchtune/models/gemma2/_model_builders.py:1-298](), [torchtune/modules/__init__.py:1-66](), [docs/source/api_ref_modules.rst:1-138]()

---

# Page: PEFT APIs

# PEFT APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/modules/peft/test_lora.py](tests/torchtune/modules/peft/test_lora.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/modules/peft/__init__.py](torchtune/modules/peft/__init__.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/modules/peft/lora.py](torchtune/modules/peft/lora.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



This page provides detailed API reference documentation for Parameter-Efficient Fine-Tuning (PEFT) components in TorchTune. These APIs enable memory-efficient fine-tuning of large language models by training only a small subset of adapter parameters while keeping the base model frozen.

For conceptual information about PEFT and LoRA techniques, see [PEFT and LoRA](#3.4). For usage in training recipes, see [LoRA Fine-tuning](#4.2).

## Overview

The PEFT module provides:
- **Adapter Layers**: `LoRALinear`, `QATLoRALinear`, and `DoRALinear` for parameter-efficient fine-tuning.
- **Base Interface**: `AdapterModule` protocol that all adapters implement.
- **Utilities**: Functions for managing adapter parameters, state dicts, and trainability.
- **Enums**: `TrainableParams` for controlling which parameters to train.

All PEFT components are exported from `torchtune.modules.peft`.

**Sources**: [torchtune/modules/peft/__init__.py:1-35]()

## PEFT Component Architecture

The following diagram illustrates how the PEFT components relate to the base model and quantization utilities.

### System Entity Mapping
```mermaid
graph TB
    subgraph "Adapter Interface [torchtune/modules/peft/_utils.py]"
        AdapterModule["AdapterModule Protocol<br/>adapter_params() method"]
    end
    
    subgraph "LoRA Implementations [torchtune/modules/peft/lora.py]"
        LoRALinear["LoRALinear<br/>Base LoRA layer<br/>Low-rank decomposition"]
        QATLoRALinear["QATLoRALinear<br/>LoRA + Fake Quantization<br/>Inherits from LoRALinear"]
        DoRALinear["DoRALinear<br/>Weight-decomposed LoRA<br/>(from dora.py)"]
    end
    
    subgraph "Base Components [torch.nn]"
        Linear["nn.Linear<br/>Base frozen weights"]
        LoRA_A["lora_a: nn.Linear<br/>in_dim → rank<br/>Kaiming init"]
        LoRA_B["lora_b: nn.Linear<br/>rank → out_dim<br/>Zero init"]
    end
    
    subgraph "Quantization Support [torchao]"
        NF4["NF4Tensor<br/>4-bit quantized weights<br/>quantize_base option"]
        FakeQuant["FakeQuantizer<br/>Activation/weight quantizers<br/>QAT training"]
    end
    
    subgraph "Utilities [torchtune/modules/peft/_utils.py]"
        GetParams["get_adapter_params()<br/>Extract adapter parameters"]
        SetTrainable["set_trainable_params()<br/>Control trainability"]
        GetStateDict["get_adapter_state_dict()<br/>Extract adapter state"]
        MergeLora["get_merged_lora_ckpt()<br/>Fold adapters into base"]
    end
    
    AdapterModule -.implements.-> LoRALinear
    AdapterModule -.implements.-> DoRALinear
    
    LoRALinear -->|inherits| QATLoRALinear
    
    LoRALinear --> Linear
    LoRALinear --> LoRA_A
    LoRALinear --> LoRA_B
    
    LoRALinear -->|optional| NF4
    QATLoRALinear --> FakeQuant
    
    GetParams -.operates on.-> LoRALinear
    SetTrainable -.operates on.-> LoRALinear
    GetStateDict -.operates on.-> LoRALinear
    MergeLora -.operates on.-> LoRALinear
```
**Sources**: [torchtune/modules/peft/lora.py:26-147](), [torchtune/modules/peft/_utils.py:19-65](), [torchtune/modules/peft/__init__.py:1-35]()

---

## Core Classes

### LoRALinear

`LoRALinear` implements Low-Rank Adaptation as introduced in "LoRA: Low-Rank Adaptation of Large Language Models". It perturbs a linear layer via a low-rank approximation where only rank decomposition matrices are trainable.

**Class Definition**: [torchtune/modules/peft/lora.py:26-147]()

#### Mathematical Formulation
Instead of $x \mapsto W_0x$, a LoRALinear layer computes:
$x \mapsto W_0x + (\alpha / r)BAx$

Where:
- $W_0$ is the frozen base weight.
- $A$ (`lora_a`) is a $r \times in\_dim$ trainable matrix.
- $B$ (`lora_b`) is a $out\_dim \times r$ trainable matrix.
- $r$ is the rank.
- $\alpha$ is a scaling factor.

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `in_dim` | `int` | Required | Input dimension. |
| `out_dim` | `int` | Required | Output dimension. |
| `rank` | `int` | Required | Rank of the low-rank approximation. |
| `alpha` | `float` | Required | Scaling factor for the low-rank approximation. |
| `dropout` | `float` | `0.0` | Dropout probability before multiplication by low-rank matrices. |
| `use_bias` | `bool` | `False` | Whether to include bias in the original linear layer. |
| `quantize_base` | `bool` | `False` | Whether to quantize base linear weight to NF4. |
| `**quantization_kwargs` | `dict` | `None` | Arguments for `to_nf4` (e.g., `block_size`). |

**Sources**: [torchtune/modules/peft/lora.py:56-79]()

#### Key Methods

##### `forward(x: torch.Tensor) -> torch.Tensor`
Computes the forward pass. If `quantize_base` is True, it uses `linear_nf4` for the base weights. If `self.disabled` is True, LoRA adapters are bypassed.

**Sources**: [torchtune/modules/peft/lora.py:127-147]()

##### `adapter_params() -> list[str]`
Returns the names of the `nn.Parameter`s belonging to the adapter: `["lora_a.weight", "lora_b.weight"]`.

**Sources**: [torchtune/modules/peft/lora.py:115-125]()

##### `initialize_parameters()`
Initializes `lora_a` with Kaiming uniform and `lora_b` with zeros, ensuring the adapter starts as an identity mapping (zero perturbation).

**Sources**: [torchtune/modules/peft/lora.py:109-113]()

---

### QATLoRALinear

`QATLoRALinear` extends `LoRALinear` with Quantization-Aware Training (QAT). It leverages fake quantization to simulate quantization numerics during training.

**Class Definition**: [torchtune/modules/peft/lora.py:149-305]()

#### Key Features
- **Fake Quantization**: Applies `activation_fake_quantizer` and `weight_fake_quantizer` during the forward pass.
- **Conversion Utility**: Provides `from_lora_linear` to convert a standard LoRA layer to a QAT-enabled one.

**Sources**: [torchtune/modules/peft/lora.py:248-305]()

---

### AdapterModule Protocol

A runtime-checkable protocol that defines the interface for any module containing adapter weights. Any adapter in TorchTune must implement `adapter_params()`.

**Sources**: [torchtune/modules/peft/_utils.py:19-37]()

---

## Utility Functions

### get_adapter_params
Returns a dictionary mapping fully qualified names to `nn.Parameter` objects for all adapter parameters in a model.

```python
def get_adapter_params(model: nn.Module) -> dict[str, nn.Parameter]:
```
**Sources**: [torchtune/modules/peft/_utils.py:39-65]()

### set_trainable_params
Sets `requires_grad` for model parameters. Only parameters whose names are in the provided `adapter_params` set/dict will be trainable.

```python
def set_trainable_params(model: nn.Module, adapter_params: Union[dict[str, Any], set]) -> None:
```
**Sources**: [torchtune/modules/peft/_utils.py:68-84]()

### get_merged_lora_ckpt
Merges LoRA adapter weights into the base model weights. This is used to produce a "clean" checkpoint that no longer requires LoRA modules for inference.

```python
def get_merged_lora_ckpt(
    state_dict: dict[str, Any],
    rank: int,
    alpha: float,
    use_distributed_barriers: bool = False,
) -> dict[str, Any]:
```
**Sources**: [torchtune/modules/peft/_utils.py:194-250]()

### get_adapter_state_dict
Filters a full state dict to return only keys containing `"lora"` or `"magnitude"`, moving them to the specified device (default CPU).

**Sources**: [torchtune/modules/peft/_utils.py:115-133]()

---

## Data Flow: Checkpointing LoRA

The following diagram shows how `CheckpointClient` and `DistributedCheckpointer` handle adapter weights during saving.

### Checkpoint Logic Flow
```mermaid
sequenceDiagram
    participant Recipe
    participant Client as CheckpointClient
    participant Utils as PEFT Utilities
    participant DCP as DistributedCheckpointer
    
    Recipe->>Client: save_checkpoint(model, adapter_only=True)
    Client->>Model: model.state_dict()
    Client->>Utils: get_adapter_state_dict(full_sd)
    Utils-->>Client: adapter_state_dict
    
    Note over Client: If enable_async_checkpointing=True
    Client->>DCP: save_checkpoint(adapter_state_dict, adapter_only=True)
    DCP->>Storage: Write to adapter_model/
```
**Sources**: [torchtune/training/checkpointing/_checkpoint_client.py:130-190](), [torchtune/training/checkpointing/_checkpointer.py:61-112]()

---

## Summary of PEFT Utilities

| Function | Role | File Reference |
|----------|------|----------------|
| `get_lora_module_names` | Returns list of local module names (e.g., "q_proj") with LoRA. | [_utils.py:86-112]() |
| `validate_missing_and_unexpected_for_lora` | Validates that state dict mismatches are strictly LoRA-related. | [_checkpoint_client.py:26]() |
| `disable_adapter` | Sets `disabled=True` on all `AdapterModule` instances in a model. | [_utils.py:253-268]() |
| `TrainableParams` | Enum for training modes: `FULL`, `LORA`, `FROZEN`. | [lora.py:20-23]() |

**Sources**: [torchtune/modules/peft/_utils.py:1-268](), [torchtune/modules/peft/lora.py:20-23]()

---

# Page: Checkpointing APIs

# Checkpointing APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)

</details>



This page documents the checkpointing system APIs in TorchTune. These classes and utilities handle saving and loading model checkpoints across different formats (HuggingFace, Meta, TorchTune native) and distributed training scenarios. For information about how recipes orchestrate checkpointing during training, see [Recipe System](#3.2). For distributed training state management, see [Distributed Training APIs](#12.5).

## Overview

The checkpointing system provides:

- **Format-agnostic checkpoint I/O**: Load from HuggingFace/Meta formats, train, and save back in the original format.
- **Adapter weight management**: Save/load LoRA and other PEFT adapter weights separately.
- **Distributed checkpointing**: Support for FSDP-sharded models with async checkpointing.
- **State dict conversion**: Automatic weight key mapping between formats.
- **Recipe state persistence**: Save optimizer, dataloader, and training progress for resumption.

All checkpointers implement the `_CheckpointerInterface` protocol and are designed to be "state-dict invariant" - output checkpoints maintain the same format and structure as input checkpoints.

Sources: [torchtune/training/checkpointing/_checkpointer.py:54-120](), [torchtune/training/checkpointing/__init__.py:1-63]()

## Checkpointer Architecture

```mermaid
graph TB
    subgraph "Checkpointer Interface"
        CI["_CheckpointerInterface<br/>(Protocol)"]
        CI_LOAD["load_checkpoint()<br/>returns dict[str, Any]"]
        CI_SAVE["save_checkpoint()<br/>(state_dict, epoch, ...)"]
        CI --> CI_LOAD
        CI --> CI_SAVE
    end
    
    subgraph "Full Model Checkpointers"
        TUNE["FullModelTorchTuneCheckpointer"]
        HF["FullModelHFCheckpointer"]
        META["FullModelMetaCheckpointer"]
    end
    
    subgraph "Distributed Checkpointer"
        DCP["DistributedCheckpointer"]
        DCP_ASYNC["save_checkpoint(save_async=True)"]
        DCP_LOAD["load_checkpoint()"]
        DCP --> DCP_ASYNC
        DCP --> DCP_LOAD
    end
    
    subgraph "Weight Converters"
        CONV["torchtune.models.convert_weights"]
        HF_TO_TUNE["hf_to_tune()"]
        TUNE_TO_HF["tune_to_hf()"]
        CONV --> HF_TO_TUNE
        CONV --> TUNE_TO_HF
    end
    
    subgraph "Orchestration Layer"
        CLIENT["CheckpointClient"]
        CLIENT_LOAD["load_base_checkpoint()"]
        CLIENT_SAVE["save_checkpoint()"]
        CLIENT_DIST_LOAD["load_distributed_checkpoint()"]
        CLIENT --> CLIENT_LOAD
        CLIENT --> CLIENT_SAVE
        CLIENT --> CLIENT_DIST_LOAD
    end
    
    CI -.implements.-> TUNE
    CI -.implements.-> HF
    CI -.implements.-> META
    CI -.implements.-> DCP
    
    CLIENT --> TUNE
    CLIENT --> HF
    CLIENT --> META
    CLIENT --> DCP
    
    HF --> CONV
    META --> CONV
```

**Checkpointer class hierarchy and relationships**

Sources: [torchtune/training/checkpointing/_checkpointer.py:54-120](), [torchtune/training/checkpointing/_checkpoint_client.py:63-129]()

## Checkpointer Interface

The `_CheckpointerInterface` protocol defines the contract all checkpointers must implement:

| Method | Arguments | Returns | Description |
|--------|-----------|---------|-------------|
| `load_checkpoint()` | `**kwargs` | `dict[str, Any]` | Load checkpoint from storage and return state dict. |
| `save_checkpoint()` | `state_dict: dict[str, Any], **kwargs` | `None` | Save state dict to storage. |

The interface supports two checkpointing scenarios:

1. **End-of-training checkpointing**: Model weights only, maintaining original checkpoint format.
2. **Mid-training checkpointing**: Model weights plus recipe state (optimizer, epoch count, dataloader state) for resumption.

State dict structure for end-of-training:
```python
{
    "model": {
        "key_1": weight_tensor,
        ...
    }
}
```

State dict structure for mid-training:
```python
{
    "model": { ... },
    "optimizer": { ... },
    "seed": int,
    "epochs_run": int,
    "total_epochs": int,
    "max_steps_per_epoch": int,
    "dataloader": { ... }
}
```

Sources: [torchtune/training/checkpointing/_checkpointer.py:54-120]()

## FullModelTorchTuneCheckpointer

Handles checkpoints in TorchTune's native format (`.bin` or `.pt` files). No weight conversion is required.

**Constructor Arguments:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpoint_dir` | `str` | Directory containing checkpoint files. |
| `checkpoint_files` | `list[str]` | List of checkpoint file names (currently supports single file only). |
| `model_type` | `str` | Model type enum value (e.g., "LLAMA3"). |
| `output_dir` | `str` | Directory for saving checkpoints. |
| `adapter_checkpoint` | `Optional[str]` | Path to adapter weights file. |
| `recipe_checkpoint` | `Optional[str]` | Path to recipe state file. |
| `should_load_recipe_state` | `bool` | Whether to load recipe state for resumption. |

**Key Methods:**

```python
def load_checkpoint(self, weights_only: bool = True) -> dict[str, Any]:
    """Load TorchTune checkpoint. Supports quantized models via weights_only=False."""
    
def save_checkpoint(
    self, 
    state_dict: dict[str, Any],
    epoch: int,
    intermediate_checkpoint: bool = False,
    adapter_only: bool = False
) -> None:
    """Save checkpoint to output_dir/epoch_{epoch}/ directory."""
```

**Output structure:**
```
output_dir/
  epoch_0/
    model-00001-of-00001.bin
    adapter_model.pt  # if adapter weights present
    recipe_state.pt   # if intermediate_checkpoint=True
    config.json       # copied from checkpoint_dir
    tokenizer.json    # copied from checkpoint_dir
```

Sources: [torchtune/training/checkpointing/_checkpointer.py:122-367]()

## FullModelHFCheckpointer

Handles checkpoints in HuggingFace format (`.safetensors` or `.bin` files). Automatically converts weights between HF and TorchTune formats.

**Constructor Arguments:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpoint_dir` | `str` | Directory containing HF checkpoint files. |
| `checkpoint_files` | `Union[list[str], dict[str, str]]` | List of files or dict with `filename_format` and `max_filename`. |
| `model_type` | `str` | Model type for weight conversion (e.g., "LLAMA3"). |
| `output_dir` | `Optional[str]` | Directory for saving checkpoints. |
| `safe_serialization` | `bool` | Use `.safetensors` format (default: True). |
| `should_load_recipe_state` | `bool` | Load recipe state for resumption. |
| `keep_last_n_checkpoints` | `Optional[int]` | Prune old checkpoints, keeping last N. |
| `enable_dcp` | `bool` | Use distributed checkpoint APIs (experimental). |

**Formatted checkpoint files:**

For models with many shards, use dictionary format:
```yaml
checkpoint_files:
  filename_format: "model-{}-of-{}.safetensors"
  max_filename: "00191"
# Expands to: model-00001-of-00191.safetensors, model-00002-of-00191.safetensors, ...
```

**Key Methods:**

```python
def load_checkpoint(self) -> dict[str, Any]:
    """
    Load HF checkpoint, merge shards, convert to TorchTune format.
    Uses config.json for conversion parameters.
    """
    
def save_checkpoint(
    self,
    state_dict: dict[str, Any],
    epoch: int,
    intermediate_checkpoint: bool = False,
    adapter_only: bool = False,
    step: Optional[int] = None,
    max_shard_size: str = "5GB",
    dir_prefix: str = "epoch"
) -> None:
    """
    Convert to HF format and save, preserving original file structure.
    Supports sharding large checkpoints via max_shard_size.
    """
```

**Weight conversion flow:**

```mermaid
graph LR
    subgraph "Load Path"
        HF_FILES["HF checkpoint files<br/>.safetensors/.bin"]
        MERGE["Merge shards<br/>into single state_dict"]
        CONVERT_LOAD["hf_to_tune()<br/>Key remapping"]
        TUNE_SD["TorchTune state_dict<br/>training.MODEL_KEY"]
        
        HF_FILES --> MERGE
        MERGE --> CONVERT_LOAD
        CONVERT_LOAD --> TUNE_SD
    end
    
    subgraph "Save Path"
        TUNE_SD_SAVE["TorchTune state_dict"]
        CONVERT_SAVE["tune_to_hf()<br/>Key remapping"]
        PARTITION["Partition by<br/>original weight_map"]
        HF_OUT["HF checkpoint files<br/>Same structure as input"]
        
        TUNE_SD_SAVE --> CONVERT_SAVE
        CONVERT_SAVE --> PARTITION
        PARTITION --> HF_OUT
    end
    
    CONFIG["config.json<br/>num_heads, num_kv_heads<br/>hidden_size, etc."]
    CONFIG -.-> CONVERT_LOAD
    CONFIG -.-> CONVERT_SAVE
```

**Weight conversion with config.json parameters**

Sources: [torchtune/training/checkpointing/_checkpointer.py:369-1018](), [torchtune/training/checkpointing/_utils.py:131-198]()

## FullModelMetaCheckpointer

Similar to `FullModelHFCheckpointer` but handles Meta's checkpoint format (used by original Llama releases). Differences include:

- Uses `params.json` instead of `config.json` for model configuration.
- May have different weight key naming conventions.
- Supports Meta's consolidated checkpoint format.

The API is identical to `FullModelHFCheckpointer`. Weight conversion uses the same `convert_weights` module with Meta-specific key mappings.

Sources: [torchtune/training/checkpointing/_checkpointer.py:1021-1396]()

## DistributedCheckpointer

Specialized checkpointer for distributed training with FSDP. Uses PyTorch's Distributed Checkpoint (DCP) format and supports asynchronous saving.

**Key Features:**

- Saves/loads sharded model state across multiple ranks.
- Async checkpointing to minimize training interruption.
- Handles FSDP-sharded state dicts natively.
- Stores checkpoints in DCP directory format.

**Constructor Arguments:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `checkpoint_dir` | `str` | Directory containing DCP checkpoint. |
| `output_dir` | `Path` | Directory for saving checkpoints. |

**Key Methods:**

```python
def save_checkpoint(
    self,
    state_dict: dict[str, Any],
    epoch: int,
    save_async: bool = False,
    adapter_only: bool = False,
    step: Optional[int] = None,
    dir_prefix: str = "epoch"
) -> None:
    """
    Save distributed checkpoint. If save_async=True, returns immediately
    and checkpoint save continues in background thread.
    """
    
def load_checkpoint(
    self,
    state_dict: dict[str, Any],
    adapter_only: bool = False
) -> dict[str, Any]:
    """
    Load distributed checkpoint into provided state_dict.
    Supports loading from most recent checkpoint automatically.
    """
```

**Asynchronous checkpointing:**

```mermaid
sequenceDiagram
    participant Recipe
    participant DCP as DistributedCheckpointer
    participant Future as checkpoint_future
    participant Storage as Filesystem
    
    Recipe->>DCP: save_checkpoint(sd, save_async=True)
    DCP->>Future: async_save(sd, writer)
    DCP-->>Recipe: Return immediately
    
    Note over Recipe: Training continues
    
    par Background thread
        Future->>Storage: Write checkpoint files
        Future->>Storage: Write metadata
    end
    
    Note over Recipe: Next checkpoint or training end
    
    Recipe->>DCP: save_checkpoint() or wait()
    DCP->>Future: result()
    Note over Future: Block until complete
    Future-->>DCP: Checkpoint saved
```

**Async checkpoint flow minimizes training interruption**

Sources: [torchtune/training/checkpointing/_checkpointer.py:1399-1671](), [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py:123-187]()

## CheckpointClient

High-level orchestration class that manages checkpointer instantiation, training state, and coordinates synchronous/asynchronous saving. Used by recipes to abstract checkpoint operations.

**Constructor Arguments:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `cfg` | `DictConfig` | Recipe configuration with checkpointer settings. |
| `checkpointer` | `Optional[Any]` | Override default checkpointer (e.g., for teacher model). |

**Configuration Keys:**

```python
# In recipe config
resume_from_checkpoint: bool  # Load recipe state for resumption
enable_async_checkpointing: bool  # Use DistributedCheckpointer with async save
optimizer_in_bwd: bool  # Whether using optimizer-in-backward
device: str  # Training device
```

**Key Classes:**

### TrainingProgress

Encapsulates training metadata for checkpoint resumption:

```python
@dataclass
class TrainingProgress:
    seed: int
    epochs_run: int
    total_epochs: int
    max_steps_per_epoch: int
    steps_run: Optional[int] = None
    total_training_steps: Optional[int] = None
    dataloader_state_dict: Optional[dict[str, Any]] = None
    val_dataloader_state_dict: Optional[dict[str, Any]] = None
    
    def state_dict(self) -> dict[str, object]:
        """Returns dict with training.SEED_KEY, training.EPOCHS_KEY, etc."""
```

### CheckpointClient Methods

```python
def load_base_checkpoint(self) -> dict[str, Any]:
    """Load base model checkpoint using configured checkpointer."""
    
def load_distributed_checkpoint(
    self,
    model: torch.nn.Module,
    optimizer: Union[torch.optim.Optimizer, OptimizerInBackwardWrapper],
    adapter_config: Optional[dict[str, Any]] = None,
    dataloader: Optional[Any] = None,
    single_device: bool = False
) -> dict[str, Any]:
    """
    Load distributed checkpoint and restore model, optimizer, and dataloader state.
    Used when enable_async_checkpointing=True and resume_from_checkpoint=True.
    """
    
def save_checkpoint(
    self,
    model: torch.nn.Module,
    optimizer: Union[torch.optim.Optimizer, OptimizerInBackwardWrapper],
    training_progress: TrainingProgress,
    epoch: int,
    adapter_config: Optional[dict[str, Any]] = None,
    adapter_only: bool = False,
    single_device: bool = False,
    full_tensors: bool = True,
    dir_prefix: str = "epoch"
) -> None:
    """
    Save checkpoint synchronously or asynchronously based on configuration.
    """
```

**Checkpoint save decision flow:**

```mermaid
graph TB
    START["CheckpointClient.save_checkpoint()"]
    CHECK_ASYNC{"enable_async_checkpointing<br/>AND not full_tensors?"}
    ASYNC_PATH["_save_checkpoint_async()"]
    SYNC_PATH["_save_checkpoint_sync()"]
    
    ASYNC_DCP["DistributedCheckpointer"]
    ASYNC_ADAPTER{"adapter_config<br/>present?"}
    ASYNC_ADAPTER_SAVE["Save adapter weights async"]
    ASYNC_FULL{"adapter_only?"}
    ASYNC_FULL_SAVE["Save full model async"]
    ASYNC_RECIPE["Save recipe_state.pt"]
    
    SYNC_CHECK_DCP{"checkpointer is<br/>DistributedCheckpointer?"}
    SYNC_CHECK_DIST{"single_device?"}
    SYNC_GATHER["Gather FSDP state dict to CPU"]
    SYNC_LOCAL["Get local state dict"]
    SYNC_SAVE["checkpointer.save_checkpoint()"]
    
    START --> CHECK_ASYNC
    CHECK_ASYNC -->|Yes| ASYNC_PATH
    CHECK_ASYNC -->|No| SYNC_PATH
    
    ASYNC_PATH --> ASYNC_DCP
    ASYNC_DCP --> ASYNC_ADAPTER
    ASYNC_ADAPTER -->|Yes| ASYNC_ADAPTER_SAVE
    ASYNC_ADAPTER_SAVE --> ASYNC_FULL
    ASYNC_ADAPTER -->|No| ASYNC_FULL
    ASYNC_FULL -->|No| ASYNC_FULL_SAVE
    ASYNC_FULL -->|Yes| ASYNC_RECIPE
    ASYNC_FULL_SAVE --> ASYNC_RECIPE
    
    SYNC_PATH --> SYNC_CHECK_DCP
    SYNC_CHECK_DCP -->|Yes| SYNC_SAVE
    SYNC_CHECK_DCP -->|No| SYNC_CHECK_DIST
    SYNC_CHECK_DIST -->|Yes| SYNC_LOCAL
    SYNC_CHECK_DIST -->|No| SYNC_GATHER
    SYNC_LOCAL --> SYNC_SAVE
    SYNC_GATHER --> SYNC_SAVE
```

**CheckpointClient save decision tree**

Sources: [torchtune/training/checkpointing/_checkpoint_client.py:63-638]()

## State Dict Keys and Constants

The checkpointing system uses standardized keys to organize checkpoint state dictionaries:

### Top-Level State Dict Keys

| Constant | Value | Description |
|----------|-------|-------------|
| `MODEL_KEY` | `"model"` | Model weights. |
| `ADAPTER_KEY` | `"adapter"` | Adapter weights (LoRA, etc.). |
| `ADAPTER_CONFIG` | `"adapter_config"` | Adapter configuration (rank, alpha, target modules). |
| `OPT_KEY` | `"optimizer"` | Optimizer state. |
| `SEED_KEY` | `"seed"` | Random seed. |
| `EPOCHS_KEY` | `"epochs_run"` | Number of epochs completed. |
| `TOTAL_EPOCHS_KEY` | `"total_epochs"` | Total epochs for training. |
| `MAX_STEPS_KEY` | `"max_steps_per_epoch"` | Max steps per epoch. |
| `STEPS_KEY` | `"steps_run"` | Number of steps completed (for PPO). |
| `RNG_KEY` | `"rng_state"` | RNG state for reproducibility. |
| `DATALOADER_KEY` | `"dataloader"` | Dataloader state for resumption. |
| `VAL_DATALOADER_KEY` | `"val_dataloader"` | Validation dataloader state. |

### File Name Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `ADAPTER_MODEL_FNAME` | `"adapter_model"` | Adapter weights file name. |
| `ADAPTER_CONFIG_FNAME` | `"adapter_config"` | Adapter config file name. |
| `SHARD_FNAME` | `"model-{cpt_idx}-of-{num_shards}"` | Format string for checkpoint shards. |
| `RECIPE_STATE_DIRNAME` | `"recipe_state"` | Directory for recipe state. |
| `REPO_ID_FNAME` | `"original_repo_id"` | File storing HuggingFace repo ID. |

Sources: [torchtune/training/checkpointing/_utils.py:25-79](), [torchtune/training/checkpointing/__init__.py:14-31]()

## ModelType Enum

The `ModelType` enum distinguishes model architectures for weight conversion. Each model family may have different weight key naming conventions.

```python
class ModelType(Enum):
    GEMMA: str = "gemma"
    GEMMA2: str = "gemma2"
    LLAMA2: str = "llama2"
    LLAMA3: str = "llama3"
    LLAMA3_2: str = "llama3_2"
    LLAMA3_VISION: str = "llama3_vision"
    LLAMA4: str = "llama4"
    MISTRAL: str = "mistral"
    PHI3_MINI: str = "phi3_mini"
    PHI4: str = "phi4"
    REWARD: str = "reward"
    QWEN2: str = "qwen2"
    CLIP_TEXT: str = "clip_text"
    T5_ENCODER: str = "t5_encoder"
    QWEN3: str = "qwen3"
```

Sources: [torchtune/training/checkpointing/_utils.py:81-129]()

## Checkpoint Utility Functions

### FormattedCheckpointFiles

Helper class to expand checkpoint file patterns into lists of filenames.

```python
class FormattedCheckpointFiles:
    def __init__(self, filename_format: str, max_filename: str):
        """
        filename_format: Format string with two placeholders, e.g. "model-{}-of-{}.safetensors"
        max_filename: Maximum file number as string, e.g. "00191"
        """
        
    @classmethod
    def from_dict(cls, d: dict) -> "FormattedCheckpointFiles":
        """Create from dict with 'filename_format' and 'max_filename' keys."""
        
    def build_checkpoint_filenames(self) -> list[str]:
        """Expand pattern into list of filenames."""
```

### Checkpoint Management Utilities

```python
def prune_surplus_checkpoints(
    checkpoints: list[Path],
    keep_last_n_checkpoints: int = 1
) -> None:
    """Delete old checkpoints, keeping only the N most recent."""

def update_state_dict_for_classifier(
    state_dict: dict[str, torch.Tensor],
    model_named_parameters: Iterable[tuple[str, torch.nn.Parameter]],
    force_override: bool = False
):
    """
    Validate state dict for classifier model checkpoint loading.
    Overwrites output.weight if shapes don't match (e.g., loading
    base model into classifier with different num_classes).
    """
```

Sources: [torchtune/training/checkpointing/_utils.py:131-198](), [torchtune/training/checkpointing/_utils.py:441-470](), [torchtune/training/checkpointing/_utils.py:473-535]()

## Weight Conversion System

Weight conversion translates state dict keys between checkpoint formats. The conversion flow reads model configuration parameters to correctly map and transform weights.

### Conversion Architecture

```mermaid
graph TB
    subgraph "HF to TorchTune"
        HF_SD["HF state_dict"]
        CONFIG["config.json"]
        
        GQA_CHECK{"GQA model?"}
        STANDARD_CONV["hf_to_tune()<br/>Standard key remapping"]
        GQA_CONV["hf_to_tune()<br/>+ head dimension permutation"]
        
        TUNE_SD["TorchTune state_dict"]
        
        HF_SD --> GQA_CHECK
        CONFIG --> GQA_CHECK
        GQA_CHECK -->|No| STANDARD_CONV
        GQA_CHECK -->|Yes| GQA_CONV
        STANDARD_CONV --> TUNE_SD
        GQA_CONV --> TUNE_SD
    end
    
    subgraph "TorchTune to HF"
        TUNE_SD_SAVE["TorchTune state_dict"]
        CONFIG_SAVE["config.json"]
        
        GQA_CHECK_SAVE{"GQA model?"}
        STANDARD_CONV_SAVE["tune_to_hf()<br/>Reverse key remapping"]
        GQA_CONV_SAVE["tune_to_hf()<br/>+ inverse permutation"]
        
        HF_SD_SAVE["HF state_dict"]
        
        TUNE_SD_SAVE --> GQA_CHECK_SAVE
        CONFIG_SAVE --> GQA_CHECK_SAVE
        GQA_CHECK_SAVE -->|No| STANDARD_CONV_SAVE
        GQA_CHECK_SAVE -->|Yes| GQA_CONV_SAVE
        STANDARD_CONV_SAVE --> HF_SD_SAVE
        GQA_CONV_SAVE --> HF_SD_SAVE
    end
```

Sources: [torchtune/training/checkpointing/_checkpointer.py:609-718](), [torchtune/training/checkpointing/_checkpointer.py:794-908]()

## Adapter Weight Handling

Special handling for PEFT adapter weights (LoRA, DoRA, QLoRA) to enable flexible training and inference.

### Adapter State Dict Functions

```python
def get_adapter_state_dict(
    state_dict: dict[str, Any],
    device: Optional[str] = "cpu"
) -> dict[str, Any]:
    """
    Extract adapter weights from full state dict.
    Filters keys containing 'lora' or 'magnitude'.
    """

def get_merged_lora_ckpt(
    state_dict: dict[str, Any],
    rank: int,
    alpha: float,
    use_distributed_barriers: bool = False
) -> dict[str, Any]:
    """
    Merge LoRA weights into base model for inference.
    Modifies state_dict in-place, removing lora_a, lora_b, magnitude keys.
    """
```

Sources: [torchtune/modules/peft/_utils.py:115-133](), [torchtune/modules/peft/_utils.py:194-272]()

## Complete Checkpoint Workflow

```mermaid
sequenceDiagram
    participant Recipe
    participant Client as CheckpointClient
    participant Ckptr as Checkpointer
    participant Conv as torchtune.models.convert_weights
    participant FS as Filesystem
    
    Note over Recipe: Training Setup
    Recipe->>Client: CheckpointClient(cfg)
    
    Note over Recipe: Load Base Model
    Recipe->>Client: load_base_checkpoint()
    Client->>Ckptr: load_checkpoint()
    Ckptr->>FS: Read checkpoint files
    Ckptr->>Conv: hf_to_tune(state_dict, config)
    Ckptr-->>Client: {MODEL_KEY: {...}}
    Client-->>Recipe: state_dict
    
    Note over Recipe: Training Loop
    loop Each epoch
        Recipe->>Client: save_checkpoint(intermediate_checkpoint=True)
        
        alt enable_async_checkpointing
            Client->>Ckptr: save_checkpoint(save_async=True)
            Ckptr->>FS: Async write
        else sync checkpointing
            Client->>Conv: tune_to_hf(state_dict)
            Client->>Ckptr: save_checkpoint()
            Ckptr->>FS: Write checkpoint + recipe_state.pt
        end
    end
```

Sources: [torchtune/training/checkpointing/_checkpoint_client.py:63-638](), [torchtune/training/checkpointing/_checkpointer.py:548-1018]()

---

# Page: Distributed Training APIs

# Distributed Training APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [docs/source/api_ref_utilities.rst](docs/source/api_ref_utilities.rst)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/modules/low_precision/_register_nf4_dispatch_ops.py](torchtune/modules/low_precision/_register_nf4_dispatch_ops.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)
- [torchtune/utils/__init__.py](torchtune/utils/__init__.py)

</details>



This page provides comprehensive API reference documentation for TorchTune's distributed training infrastructure. These APIs enable multi-GPU and multi-node training through various parallelism strategies (FSDP, Tensor Parallelism, Context Parallelism), state management for distributed checkpointing, and metric logging utilities.

For higher-level concepts about distributed training strategies, see [Parallelism Strategies](5.1.md). For memory optimizations that work alongside distributed training, see [Memory Optimizations](5.2.md). For checkpoint format conversion, see [Checkpointing APIs](12.4.md).

## Parallelism Configuration

### ParallelDims

The `ParallelDims` dataclass configures multi-dimensional parallelism across GPUs. It defines how the model and data are partitioned across different parallel dimensions [torchtune/training/_distributed.py:61-67]().

**Class Definition:**

```python
@dataclass
class ParallelDims:
    dp_replicate: int  # Data parallel replication degree
    dp_shard: int      # Data parallel sharding degree (FSDP)
    tp: int            # Tensor parallel degree
    cp: int            # Context parallel degree
    world_size: int    # Total number of GPUs
```

**Key Methods and Properties:**

- `build_mesh(device_type: str) -> DeviceMesh`: Creates a PyTorch `DeviceMesh` with submeshes for each parallelism dimension [torchtune/training/_distributed.py:92-134]().
- `dp_enabled`: Returns `True` if data parallelism is enabled (either replicate or shard > 1) [torchtune/training/_distributed.py:141-142]().
- `tp_enabled`: Returns `True` if tensor parallelism is enabled (tp > 1) [torchtune/training/_distributed.py:153-154]().
- `cp_enabled`: Returns `True` if context parallelism is enabled (cp > 1) [torchtune/training/_distributed.py:137-138]().
- `min_seq_len_divisor`: Returns the minimum sequence length divisor required for the given parallelism configuration (e.g., `2 * tp * cp` if CP is enabled) [torchtune/training/_distributed.py:162-177]().

**Usage Pattern:**

```python
# Configure 2D parallelism: 2x DP sharding + 2x TP
parallel_dims = ParallelDims(
    dp_replicate=1,
    dp_shard=2,
    tp=2,
    cp=1,
    world_size=4
)

# Create device mesh
mesh = parallel_dims.build_mesh("cuda")

# Access submeshes
dp_mesh = mesh["dp_shard"]
tp_mesh = mesh["tp"]
```

**Parallelism Dimensions Diagram:**

```mermaid
graph TB
    subgraph "ParallelDims Configuration"
        PD["ParallelDims<br/>dp_replicate=1<br/>dp_shard=2<br/>tp=2<br/>cp=1<br/>world_size=4"]
    end
    
    subgraph "build_mesh()"
        BM["build_mesh('cuda')"]
    end
    
    subgraph "DeviceMesh Structure"
        DM["DeviceMesh<br/>mesh_dim_names=['dp_shard', 'tp']"]
        DPSHARD["dp_shard submesh<br/>Size: 2"]
        TP["tp submesh<br/>Size: 2"]
        DP["dp submesh (flattened)<br/>Size: 2"]
        DPCP["dp_cp submesh (flattened)<br/>Size: 2"]
    end
    
    subgraph "Model Sharding"
        FSDP["FSDP sharding<br/>Uses dp_shard mesh"]
        TPMODEL["TP layer splitting<br/>Uses tp mesh"]
        CPSEQ["CP sequence sharding<br/>Uses cp mesh"]
    end
    
    PD --> BM
    BM --> DM
    DM --> DPSHARD
    DM --> TP
    DM --> DP
    DM --> DPCP
    
    DPSHARD --> FSDP
    TP --> TPMODEL
```

Sources: [torchtune/training/_distributed.py:61-177]()

---

## Model Sharding with FSDP

TorchTune uses PyTorch's Fully Sharded Data Parallel (FSDP2) via the `fully_shard` API to shard model parameters across GPUs.

### shard_model

```python
def shard_model(
    model: TransformerDecoder,
    shard_conditions: list[Callable[[str, nn.Module], bool]],
    *,
    cpu_offload: bool,
    reshard_after_forward: bool = True,
    dp_mesh: Optional[DeviceMesh] = None,
) -> None
```

Applies FSDP sharding to a model by iterating over named modules and applying `fully_shard` to modules matching the shard conditions [torchtune/training/_distributed.py:612-668]().

**Parameters:**
- `model`: The `TransformerDecoder` model to shard.
- `shard_conditions`: List of functions that return `True` for modules to shard. If any condition returns `True`, the module is sharded [torchtune/training/_distributed.py:614-615]().
- `cpu_offload`: If `True`, offloads parameters, gradients, and optimizer states to CPU [torchtune/training/_distributed.py:617]().
- `reshard_after_forward`: If `True`, corresponds to `FULL_SHARD` strategy. If `False`, corresponds to `SHARD_GRAD_OP` [torchtune/training/_distributed.py:618-619]().
- `dp_mesh`: Optional `DeviceMesh` for data parallel dimension [torchtune/training/_distributed.py:620]().

**Behavior:**
- Iterates over model modules in reverse (bottom-up) to shard lowest-level modules first [torchtune/training/_distributed.py:649-650]().
- Applies `fully_shard` to any module where a shard_condition returns `True` [torchtune/training/_distributed.py:652-661]().
- Finally shards the root model to handle any remaining parameters [torchtune/training/_distributed.py:663-668]().

### get_shard_conditions

```python
def get_shard_conditions(
    name: str,
    module: nn.Module,
    names_to_match: Optional[list[str]] = None,
    *args,
    **kwargs,
) -> bool
```

Helper function to determine which modules should be sharded with FSDP. Returns `True` for modules whose name ends with `.layers.{i}` (transformer layers) or matches entries in `names_to_match` [torchtune/training/_distributed.py:671-715]().

**Model Sharding Flow Diagram:**

```mermaid
graph LR
    subgraph "Input"
        MODEL["TransformerDecoder<br/>layers[0..N]<br/>tok_embeddings<br/>output"]
        CONDITIONS["shard_conditions<br/>List[Callable]"]
    end
    
    subgraph "shard_model() Execution"
        ITERATE["Iterate named_modules()<br/>in reverse order"]
        CHECK["Check each shard_condition"]
        APPLY["Apply fully_shard()"]
        ROOT["Shard root model"]
    end
    
    subgraph "Output"
        FSDPMODEL["FSDP Sharded Model<br/>FSDPModule"]
        WRAPPED["layers[i] wrapped<br/>with fully_shard"]
    end
    
    MODEL --> ITERATE
    CONDITIONS --> CHECK
    ITERATE --> CHECK
    CHECK -->|"Condition True"| APPLY
    APPLY --> ROOT
    ROOT --> FSDPMODEL
    FSDPMODEL --> WRAPPED
```

Sources: [torchtune/training/_distributed.py:612-715]()

---

## Tensor Parallelism

### prepare_mha_for_tp

```python
def prepare_mha_for_tp(
    model: nn.Module,
    tp_mesh: DeviceMesh,
) -> nn.Module
```

Scales `MultiHeadAttention` parameters (`num_heads`, `num_kv_heads`, `embed_dim`) across tensor parallel devices [torchtune/training/_distributed.py:717-778]().

**Behavior:**
- Finds all `MultiHeadAttention` modules in the model [torchtune/training/_distributed.py:743]().
- Divides `num_heads`, `num_kv_heads`, and `embed_dim` by TP size [torchtune/training/_distributed.py:750-752]().
- Validates that all dimensions are divisible by TP size [torchtune/training/_distributed.py:745-748]().

**Tensor Parallelism Flow:**

```mermaid
graph TB
    subgraph "Before TP"
        MHA1["MultiHeadAttention<br/>num_heads=32<br/>num_kv_heads=8<br/>embed_dim=4096"]
    end
    
    subgraph "prepare_mha_for_tp()"
        TPMESH["tp_mesh<br/>Size: 2"]
        SCALE["Scale parameters<br/>÷ tp_size"]
    end
    
    subgraph "After TP - GPU 0"
        MHA_GPU0["MultiHeadAttention<br/>num_heads=16<br/>num_kv_heads=4<br/>embed_dim=2048"]
    end
    
    subgraph "After TP - GPU 1"
        MHA_GPU1["MultiHeadAttention<br/>num_heads=16<br/>num_kv_heads=4<br/>embed_dim=2048"]
    end
    
    MHA1 --> SCALE
    TPMESH --> SCALE
    SCALE --> MHA_GPU0
    SCALE --> MHA_GPU1
```

Sources: [torchtune/training/_distributed.py:717-778]()

---

## Context Parallelism

### get_context_parallel_manager

```python
def get_context_parallel_manager(
    *,
    enabled: bool = False,
    rotate_method: str = "allgather",
    world_mesh: DeviceMesh,
    model: TransformerDecoder,
) -> Callable[[list[torch.Tensor]], Generator[None, None, None]]
```

Returns a context manager for applying context parallelism to a model. Context parallelism shards the sequence dimension across GPUs [torchtune/training/_distributed.py:811-857]().

**Behavior:**
- Patches SDPA to use compatible backends [torchtune/training/_distributed.py:843-845]().
- Shards model inputs along the sequence dimension using `context_parallel` [torchtune/training/_distributed.py:850-854]().

### get_train_context

```python
def get_train_context(
    enable_loss_parallel: bool
) -> Generator[None, None, None]
```

Returns a context manager that enables loss parallelization when used with context or tensor parallelism [torchtune/training/_distributed.py:860-903]().

Sources: [torchtune/training/_distributed.py:811-903]()

---

## State Management

These APIs handle conversion between full (unsharded) and sharded state dictionaries for FSDP models.

### gather_cpu_state_dict

```python
def gather_cpu_state_dict(
    model: FSDPModule,
    is_rank_zero: bool,
    device: Optional[torch.device] = None,
    adapter_weights_only: bool = False,
) -> dict[str, Any]
```

Converts a sharded FSDP model's state dict to a full state dict on CPU. Only returns non-empty results on rank 0 [torchtune/training/_distributed.py:336-398]().

### get_full_optimizer_state_dict

```python
def get_full_optimizer_state_dict(
    model: FSDPModule,
    opt: Optimizer,
    is_rank_zero: bool,
    device: Optional[torch.device] = None,
) -> dict[str, Any]
```

Converts optimizer state from sharded to full format [torchtune/training/_distributed.py:401-443]().

### load_from_full_model_state_dict

```python
def load_from_full_model_state_dict(
    model: FSDPModule,
    full_sd: dict[str, Any],
    device: torch.device,
    strict: bool = False,
    cpu_offload: bool = False,
    use_distributed_state_dict: bool = False,
    release_sd: bool = True,
) -> _IncompatibleKeys
```

Converts a full state dict to sharded format and loads it into an FSDP model [torchtune/training/_distributed.py:488-571]().

**State Dictionary Flow Diagram:**

```mermaid
graph TB
    subgraph "Saving State"
        FSDP_SAVE["FSDP Model<br/>Sharded parameters<br/>DTensor, NF4Tensor"]
        GATHER["gather_cpu_state_dict()"]
        FULL_SD["Full State Dict<br/>Unsharded on CPU<br/>Rank 0 only"]
        
        FSDP_SAVE --> GATHER
        GATHER --> FULL_SD
    end
    
    subgraph "Loading State"
        FULL_SD_LOAD["Full State Dict<br/>Loaded from checkpoint<br/>All ranks see it"]
        LOAD["load_from_full_model_state_dict()"]
        DISTRIBUTE["distribute_tensor()<br/>or manual NF4 sharding"]
        FSDP_LOAD["FSDP Model<br/>Sharded parameters<br/>DTensor"]
        
        FULL_SD_LOAD --> LOAD
        LOAD --> DISTRIBUTE
        DISTRIBUTE --> FSDP_LOAD
    end
```

Sources: [torchtune/training/_distributed.py:336-610]()

---

## Distributed Utilities

### is_distributed

```python
def is_distributed() -> bool
```

Checks if all environment variables required for distributed training are set and `torch.distributed` is available [torchtune/training/_distributed.py:184-205]().

### get_distributed_backend

```python
def get_distributed_backend(
    device_type: str,
    offload_ops_to_cpu: bool = False
) -> str
```

Returns the PyTorch distributed backend (e.g., "nccl" for cuda, "gloo" for cpu) [torchtune/training/_distributed.py:214-231]().

### validate_no_params_on_meta_device

```python
def validate_no_params_on_meta_device(model: nn.Module) -> None
```

Validates that a model has no parameters or buffers on meta device [torchtune/training/_distributed.py:318-334]().

Sources: [torchtune/training/_distributed.py:184-334]()

---

## Metric Logging

TorchTune provides a unified interface for logging training metrics to various backends through the `MetricLoggerInterface` protocol [torchtune/training/metric_logging.py:80-121]().

### MetricLoggerInterface

The base protocol that all metric loggers implement:

```python
class MetricLoggerInterface(Protocol):
    def log(self, name: str, data: Scalar, step: int) -> None
    def log_config(self, config: DictConfig) -> None
    def log_dict(self, payload: Mapping[str, Scalar], step: int) -> None
    def close(self) -> None
```

### Implementations

- **DiskLogger**: Logs metrics to disk in text or JSON Lines format [torchtune/training/metric_logging.py:123-207]().
- **StdoutLogger**: Logs metrics to standard output [torchtune/training/metric_logging.py:209-229]().
- **WandBLogger**: Logs metrics to Weights & Biases [torchtune/training/metric_logging.py:232-311]().
- **TensorBoardLogger**: Logs metrics to TensorBoard [torchtune/training/metric_logging.py:314-369]().
- **CometLogger**: Logs metrics to Comet.ml [torchtune/training/metric_logging.py:372-491]().
- **MLFlowLogger**: Logs metrics to MLflow [torchtune/training/metric_logging.py:494-573]().

**Metric Logger Class Hierarchy:**

```mermaid
graph TB
    subgraph "Protocol"
        INTERFACE["MetricLoggerInterface<br/>log(), log_dict()<br/>log_config(), close()"]
    end
    
    subgraph "Implementations"
        DISK["DiskLogger<br/>log_dir, output_fmt<br/>txt or jsonl format"]
        STDOUT["StdoutLogger<br/>Console output<br/>No dependencies"]
        WANDB["WandBLogger<br/>project, entity, group<br/>Requires wandb package"]
        TB["TensorBoardLogger<br/>log_dir, organize_logs<br/>Requires tensorboard"]
        COMET["CometLogger<br/>api_key, workspace, project<br/>Requires comet_ml"]
        MLFLOW["MLFlowLogger<br/>experiment_name, tracking_uri<br/>Requires mlflow"]
    end
    
    INTERFACE -.->|"implements"| DISK
    INTERFACE -.->|"implements"| STDOUT
    INTERFACE -.->|"implements"| WANDB
    INTERFACE -.->|"implements"| TB
    INTERFACE -.->|"implements"| COMET
    INTERFACE -.->|"implements"| MLFLOW
```

Sources: [torchtune/training/metric_logging.py:80-648](), [torchtune/training/__init__.py:1-154]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/api_ref_generation.rst](docs/source/api_ref_generation.rst)
- [docs/source/api_ref_models.rst](docs/source/api_ref_models.rst)
- [docs/source/api_ref_training.rst](docs/source/api_ref_training.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [recipes/configs/llama3_1/8B_full_dpo.yaml](recipes/configs/llama3_1/8B_full_dpo.yaml)
- [recipes/configs/llama3_2/evaluation.yaml](recipes/configs/llama3_2/evaluation.yaml)
- [recipes/configs/llama4/scout_17B_16E_lora.yaml](recipes/configs/llama4/scout_17B_16E_lora.yaml)
- [recipes/dev/early_exit_finetune_distributed.py](recipes/dev/early_exit_finetune_distributed.py)
- [recipes/dev/lora_finetune_distributed_multi_dataset.py](recipes/dev/lora_finetune_distributed_multi_dataset.py)
- [recipes/full_dpo_distributed.py](recipes/full_dpo_distributed.py)
- [recipes/full_finetune_distributed.py](recipes/full_finetune_distributed.py)
- [recipes/full_finetune_single_device.py](recipes/full_finetune_single_device.py)
- [recipes/knowledge_distillation_distributed.py](recipes/knowledge_distillation_distributed.py)
- [recipes/knowledge_distillation_single_device.py](recipes/knowledge_distillation_single_device.py)
- [recipes/lora_dpo_distributed.py](recipes/lora_dpo_distributed.py)
- [recipes/lora_dpo_single_device.py](recipes/lora_dpo_single_device.py)
- [recipes/lora_finetune_distributed.py](recipes/lora_finetune_distributed.py)
- [recipes/lora_finetune_single_device.py](recipes/lora_finetune_single_device.py)
- [recipes/ppo_full_finetune_single_device.py](recipes/ppo_full_finetune_single_device.py)
- [recipes/qat_distributed.py](recipes/qat_distributed.py)
- [recipes/qat_lora_finetune_distributed.py](recipes/qat_lora_finetune_distributed.py)
- [recipes/quantization.md](recipes/quantization.md)
- [tests/recipes/test_configs.py](tests/recipes/test_configs.py)
- [tests/recipes/test_full_dpo_distributed.py](tests/recipes/test_full_dpo_distributed.py)
- [tests/recipes/test_qat_lora_finetune_distributed.py](tests/recipes/test_qat_lora_finetune_distributed.py)
- [tests/torchtune/generation/test_generation.py](tests/torchtune/generation/test_generation.py)
- [tests/torchtune/modules/peft/test_lora.py](tests/torchtune/modules/peft/test_lora.py)
- [tests/torchtune/modules/peft/test_utils.py](tests/torchtune/modules/peft/test_utils.py)
- [tests/torchtune/modules/test_attention.py](tests/torchtune/modules/test_attention.py)
- [tests/torchtune/modules/test_kv_cache.py](tests/torchtune/modules/test_kv_cache.py)
- [tests/torchtune/modules/test_transformer_decoder.py](tests/torchtune/modules/test_transformer_decoder.py)
- [tests/torchtune/training/checkpointing/test_checkpointer.py](tests/torchtune/training/checkpointing/test_checkpointer.py)
- [tests/torchtune/training/checkpointing/test_checkpointer_utils.py](tests/torchtune/training/checkpointing/test_checkpointer_utils.py)
- [tests/torchtune/training/checkpointing/test_distributed_checkpointer.py](tests/torchtune/training/checkpointing/test_distributed_checkpointer.py)
- [tests/torchtune/training/test_distributed.py](tests/torchtune/training/test_distributed.py)
- [tests/torchtune/training/test_metric_logging.py](tests/torchtune/training/test_metric_logging.py)
- [torchtune/_recipe_registry.py](torchtune/_recipe_registry.py)
- [torchtune/data/_torchdata.py](torchtune/data/_torchdata.py)
- [torchtune/generation/__init__.py](torchtune/generation/__init__.py)
- [torchtune/generation/_generation.py](torchtune/generation/_generation.py)
- [torchtune/models/gemma2/_attention.py](torchtune/models/gemma2/_attention.py)
- [torchtune/modules/attention.py](torchtune/modules/attention.py)
- [torchtune/modules/kv_cache.py](torchtune/modules/kv_cache.py)
- [torchtune/modules/peft/__init__.py](torchtune/modules/peft/__init__.py)
- [torchtune/modules/peft/_utils.py](torchtune/modules/peft/_utils.py)
- [torchtune/modules/peft/lora.py](torchtune/modules/peft/lora.py)
- [torchtune/modules/transformer.py](torchtune/modules/transformer.py)
- [torchtune/training/__init__.py](torchtune/training/__init__.py)
- [torchtune/training/_distributed.py](torchtune/training/_distributed.py)
- [torchtune/training/checkpointing/__init__.py](torchtune/training/checkpointing/__init__.py)
- [torchtune/training/checkpointing/_checkpoint_client.py](torchtune/training/checkpointing/_checkpoint_client.py)
- [torchtune/training/checkpointing/_checkpointer.py](torchtune/training/checkpointing/_checkpointer.py)
- [torchtune/training/checkpointing/_utils.py](torchtune/training/checkpointing/_utils.py)
- [torchtune/training/metric_logging.py](torchtune/training/metric_logging.py)
- [torchtune/training/quantization.py](torchtune/training/quantization.py)
- [torchtune/utils/_import_guard.py](torchtune/utils/_import_guard.py)
- [torchtune/utils/_version.py](torchtune/utils/_version.py)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout torchtune. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the library.

## Training Methods & Recipes

Recipes are the top-level orchestration scripts in torchtune that define a complete training or post-training lifecycle.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Recipe** | A hackable, standalone Python script that implements a specific training logic (e.g., SFT, DPO). | [recipes/full_finetune_distributed.py:53-131]() |
| **SFT** | Supervised Fine-Tuning. The process of training a model on a dataset of instruction-response pairs. | [torchtune/modules/loss.py:31-31]() |
| **LoRA** | Low-Rank Adaptation. A PEFT method that injects trainable low-rank matrices into transformer layers. | [torchtune/modules/peft/lora.py:36-36]() |
| **QLoRA** | Quantized LoRA. LoRA applied to a base model quantized to 4-bit (NF4). | [torchtune/modules/peft/lora.py:12-12]() |
| **DPO** | Direct Preference Optimization. A method to align LLMs with human preferences without a separate reward model. | [recipes/lora_dpo_distributed.py:45-128]() |
| **GRPO** | Group Relative Policy Optimization. An RL algorithm that uses group-relative rewards to eliminate the need for a critic model. | [torchtune/_recipe_registry.py:24-33]() |
| **QAT** | Quantization-Aware Training. Simulating quantization effects during training to improve post-training quantization accuracy. | [recipes/qat_distributed.py:48-128]() |
| **KD** | Knowledge Distillation. Training a smaller "student" model to mimic the behavior of a larger "teacher" model. | [README.md:51-59]() |

**Sources:** [README.md:25-85](), [recipes/full_finetune_distributed.py:53-131](), [recipes/lora_dpo_distributed.py:45-128](), [torchtune/_recipe_registry.py:24-33]()

---

## Architecture & Model Components

Torchtune decomposes LLMs into modular building blocks to ensure hackability and consistency across model families.

### Component Mapping: Natural Language to Code
The following diagram maps high-level transformer concepts to their specific implementations in `torchtune.modules`.

**Concept to Class Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Transformer Model"]
        B["Self-Attention"]
        C["Key-Value Cache"]
        D["Adapter Layer"]
    end

    subgraph "Code Entity Space"
        A1["TransformerDecoder"]
        B1["MultiHeadAttention"]
        C1["KVCache"]
        D1["LoRALinear"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
    style D1 stroke-width:2px
```

*   **`TransformerDecoder`**: The primary container for the stack of transformer layers. [torchtune/modules/transformer.py:40-40]()
*   **`MultiHeadAttention`**: Implements standard, GQA, or MQA attention mechanisms. [torchtune/modules/attention.py:41-41]()
*   **`KVCache`**: A specialized module for storing keys and values during inference to avoid recomputation. [torchtune/modules/kv_cache.py:12-12]()
*   **`NF4Tensor`**: A 4-bit NormalFloat tensor type used in QLoRA for memory-efficient training. [torchtune/training/_distributed.py:39-39]()

**Sources:** [torchtune/training/_distributed.py:39-43](), [torchtune/modules/attention.py:41-41](), [torchtune/modules/transformer.py:40-40]()

---

## Distributed Training Concepts

Torchtune leverages PyTorch's distributed primitives to scale training across multiple GPUs and nodes.

*   **FSDP (Fully Sharded Data Parallel)**: Shards model parameters, gradients, and optimizer states across ranks to reduce memory usage. [recipes/full_finetune_distributed.py:59-62]()
*   **Device Mesh**: A multi-dimensional grid of GPUs used to manage complex parallelism strategies like 2D parallelism (TP + FSDP). [torchtune/training/_distributed.py:92-134]()
*   **ParallelDims**: A dataclass that defines the degrees of parallelism across different dimensions (DP, TP, CP). [torchtune/training/_distributed.py:61-90]()
*   **Activation Checkpointing**: Saves memory by dropping activations during the forward pass and recomputing them during the backward pass. [recipes/full_finetune_distributed.py:65-70]()
*   **Activation Offloading**: Moves activations to CPU memory during the forward pass and brings them back for the backward pass. [recipes/full_finetune_distributed.py:72-82]()

**Sources:** [torchtune/training/_distributed.py:61-134](), [recipes/full_finetune_distributed.py:59-82]()

---

## Checkpointing & State Management

The checkpointing system is designed to be "state-dict invariant," ensuring compatibility with the broader LLM ecosystem.

### Checkpoint Data Flow
This diagram illustrates how `CheckpointClient` interacts with specific checkpointer implementations to handle model weights and recipe states.

**Checkpoint Lifecycle**
```mermaid
flowchart LR
    subgraph "Storage"
        Disk[".pt / .safetensors files"]
    end

    subgraph "Checkpoint Infrastructure"
        CC["CheckpointClient"]
        FMC["FullModelHFCheckpointer"]
        FTC["FullModelTorchTuneCheckpointer"]
    end

    subgraph "Training Logic"
        R["Recipe (e.g. FullFinetuneRecipeDistributed)"]
    end

    Disk <--> FMC
    Disk <--> FTC
    FMC <--> CC
    FTC <--> CC
    CC <--> R
```

*   **`CheckpointClient`**: The high-level entry point for recipes to load and save state. [torchtune/training/checkpointing/_checkpoint_client.py:40-40]()
*   **`FullModelHFCheckpointer`**: Handles weights in the Hugging Face format, including metadata like `config.json`. [torchtune/training/checkpointing/_checkpointer.py:122-122]()
*   **`StateDictOptions`**: Configures how state dicts are gathered or sharded during distributed saving. [torchtune/training/_distributed.py:29-29]()
*   **Recipe State**: Metadata saved alongside model weights (e.g., `epochs_run`, `optimizer_state`) to enable resuming training. [torchtune/training/checkpointing/_checkpointer.py:90-111]()

**Sources:** [torchtune/training/checkpointing/_checkpoint_client.py:40-43](), [torchtune/training/checkpointing/_checkpointer.py:54-113](), [torchtune/training/_distributed.py:24-30]()

---

## Data Pipeline Jargon

Terms related to how data is transformed from raw text/images into tensors for the model.

*   **Instruct Template**: A class that formats raw user/assistant messages into a specific prompt format (e.g., Llama3 prompt format). [torchtune/data/__init__.py]()
*   **Message**: The fundamental unit of data in torchtune, containing a `Role` and content (text or multimodal). [torchtune/data/__init__.py]()
*   **Collate Function**: A function that pads and batches individual samples into a single tensor for the model.
    *   `padded_collate_packed`: Used for efficient SFT. [torchtune/data/__init__.py:28-28]()
    *   `padded_collate_dpo`: Specifically for preference pairs. [torchtune/data/__init__.py:25-25]()
*   **Model Transform**: A combination of tokenization and image transformations (for multimodal models) that prepares raw inputs for a specific architecture. [torchtune/models/llama3_2_vision/_model_builders.py:119-119]()

**Sources:** [recipes/full_finetune_distributed.py:28-28](), [recipes/lora_dpo_distributed.py:25-25](), [torchtune/training/checkpointing/_checkpointer.py:41-48]()