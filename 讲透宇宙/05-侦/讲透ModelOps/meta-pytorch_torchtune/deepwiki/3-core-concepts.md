<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 3 Core Concepts · fetched 2026-11-28 -->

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

