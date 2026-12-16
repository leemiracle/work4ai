<!-- source: DeepWiki mcp.deepwiki.com · repo axolotl-ai-cloud/axolotl · page 1 Overview · fetched 2026-11-19 -->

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

