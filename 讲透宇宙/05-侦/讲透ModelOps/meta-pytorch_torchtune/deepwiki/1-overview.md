<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 1 Overview · fetched 2026-11-28 -->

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

