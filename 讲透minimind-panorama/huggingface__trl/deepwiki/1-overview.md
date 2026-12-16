<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [docs/source/quickstart.md](docs/source/quickstart.md)
- [docs/source/rewards.md](docs/source/rewards.md)
- [tests/test_rewards.py](tests/test_rewards.py)
- [trl/__init__.py](trl/__init__.py)
- [trl/models/__init__.py](trl/models/__init__.py)
- [trl/models/utils.py](trl/models/utils.py)
- [trl/rewards/__init__.py](trl/rewards/__init__.py)
- [trl/rewards/accuracy_rewards.py](trl/rewards/accuracy_rewards.py)
- [trl/rewards/other_rewards.py](trl/rewards/other_rewards.py)
- [trl/trainer/__init__.py](trl/trainer/__init__.py)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)

</details>



TRL (Transformer Reinforcement Learning) is a comprehensive library for post-training foundation models using methods such as Supervised Fine-Tuning (SFT), Group Relative Policy Optimization (GRPO), Direct Preference Optimization (DPO), and Reward Modeling [README.md:35-38](). Built on top of the [Hugging Face Transformers](https://github.com/huggingface/transformers) ecosystem, TRL supports various model architectures and modalities while scaling across diverse hardware setups via [Accelerate](https://github.com/huggingface/accelerate) [README.md:35-46]().

The library is organized as a Python package at [trl/__init__.py:1-132]() with a primary subpackage [trl/trainer/__init__.py:1-85]() containing the core training algorithms. All trainers extend `transformers.Trainer` and inherit its integration with the Hugging Face ecosystem [README.md:76-78]().

This page provides a high-level introduction to TRL's architecture, major components, and their relationships. For detailed information about specific components:
- [Package Structure and Lazy Loading](#1.1)
- [Built-in Reward Functions](#1.2)
- Shared Infrastructure: see page **2**
- Individual training methods: SFT (page **3**), DPO (page **4**), GRPO (page **5**), RLOO (page **6**), Additional Methods (page **7**)
- vLLM Integration: see page **8**
- Memory Optimization: see page **9**
- Command-Line Interface: see page **10**

**Sources:** [trl/__init__.py:1-132](), [trl/trainer/__init__.py:1-85](), [README.md:35-46]()

## Core System Architecture

TRL's architecture bridges the gap between high-level training algorithms and low-level infrastructure components. The library values simplicity and leanness, preferring straightforward inline code over deep abstractions.

### Component Relationship Diagram
This diagram shows how user-facing Trainers interact with infrastructure components and external libraries.

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["trl/scripts/__init__.py<br/>'TrlParser'"]
        API["Python API<br/>'trl.trainer'"]
    end
    
    subgraph "Core Trainers"
        SFT["SFTTrainer<br/>sft_trainer.py"]
        DPO["DPOTrainer<br/>dpo_trainer.py"]
        GRPO["GRPOTrainer<br/>grpo_trainer.py"]
        RLOO["RLOOTrainer<br/>rloo_trainer.py"]
        Reward["RewardTrainer<br/>reward_trainer.py"]
    end
    
    subgraph "Infrastructure Layer"
        Config["Configuration<br/>'ModelConfig'<br/>'SFTConfig'"]
        Data["Data Pipeline<br/>'DataCollatorForPreference'<br/>'apply_chat_template'"]
        Model["Model Mgmt<br/>'create_reference_model'<br/>'unwrap_model_for_generation'"]
    end
    
    subgraph "Hugging Face Ecosystem"
        Trans["transformers<br/>'PreTrainedModel'<br/>'Trainer'"]
        Acc["accelerate<br/>'Accelerator'"]
        PEFT["peft<br/>'LoraConfig'"]
        DS["deepspeed<br/>ZeRO-3"]
    end

    CLI --> API
    API --> SFT & DPO & GRPO & RLOO & Reward
    
    SFT & DPO & GRPO & RLOO --> Config
    SFT & DPO & GRPO & RLOO --> Data
    SFT & DPO & GRPO & RLOO --> Model
    
    Config --> PEFT
    Model --> Trans & Acc & DS
    SFT & DPO & GRPO & RLOO --"Extends"--> Trans
```

**Sources:** [trl/__init__.py:28-74](), [trl/trainer/__init__.py:20-50](), [trl/models/utils.py:98-145](), [README.md:35-46]()

## Post-Training Methods

TRL categorizes its trainers into three primary post-training paradigms. Each trainer is designed to be self-contained, often duplicating logic for generation or reward computation to ensure individual trainers are readable and modifiable in isolation.

### Method Taxonomy

| Paradigm | Trainer | Description |
| :--- | :--- | :--- |
| **Supervised** | `SFTTrainer` | Fine-tunes models on instruction-response pairs using standard NLL or DFT loss. Supports dataset packing and vision-language models [README.md:41](). |
| **Preference** | `DPOTrainer` | Directly optimizes a policy to prefer "chosen" over "rejected" completions without a separate reward model [README.md:41](). |
| **Online RL** | `GRPOTrainer` | Implements Group Relative Policy Optimization, normalizing rewards across a group of completions to calculate advantages [README.md:41](). |
| **Online RL** | `RLOOTrainer` | Implements REINFORCE Leave-One-Out, using a baseline derived from other samples in the same batch [README.md:41](). |
| **Scoring** | `RewardTrainer` | Trains reward models (ORMs) on preference data to score completions for RL trainers [README.md:41](). |

**Sources:** [README.md:35-44](), [docs/source/index.md:17-56](), [docs/source/dataset_formats.md:1-80]()

## Infrastructure and Ecosystem

TRL acts as a glue layer for the post-training ecosystem, integrating specialized kernels and inference engines.

### Infrastructure Mapping
This diagram maps system-level requirements to specific code entities and external integrations.

```mermaid
graph LR
    subgraph "Memory & Speed"
        Liger["'use_liger_kernel'<br/>trl/trainer/utils.py"]
        PEFT_Int["'get_peft_config'<br/>trl/trainer/utils.py"]
        Quant["'get_quantization_config'<br/>trl/trainer/utils.py"]
    end

    subgraph "Inference Integration"
        VLLM_C["'VLLMClient'<br/>trl/generation/vllm_client.py"]
        VLLM_G["'VLLMGeneration'<br/>trl/generation/vllm_generation.py"]
    end

    subgraph "Distributed Backend"
        DS_Int["'prepare_deepspeed'<br/>trl/models/utils.py"]
        FSDP_Int["'prepare_fsdp'<br/>trl/models/utils.py"]
    end

    GRPO --"Uses"--> VLLM_G
    RLOO --"Uses"--> VLLM_G
    VLLM_G --"Calls"--> VLLM_C
    
    SFT & DPO & GRPO --"Optimized by"--> Liger
    SFT & DPO & GRPO --"Configures"--> PEFT_Int & Quant
    
    SFT & DPO --"Wraps"--> DS_Int & FSDP_Int
```

**Sources:** [trl/trainer/__init__.py:43-50](), [trl/models/utils.py:1-38](), [README.md:35-48]()

## Child Pages

For deep technical details on specific TRL subsystems, refer to the following pages:

### 1.1 Package Structure and Lazy Loading
TRL uses a specialized two-tier lazy loading architecture to keep import times low while maintaining a clean public API. This page covers module organization under `trl/`, the trainer subpackage structure, and the experimental namespace design pattern.
For details, see [Package Structure and Lazy Loading](#1.1).

### 1.2 Built-in Reward Functions
The `trl/rewards/` module provides a suite of pre-defined reward functions used primarily with `GRPOTrainer` and `RLOOTrainer`. This includes `accuracy_reward` for math verification, `think_format_reward` for reasoning models, and various punishment functions for length control.
For details, see [Built-in Reward Functions](#1.2).

**Sources:** [trl/__init__.py:15-132](), [trl/trainer/__init__.py:15-85](), [README.md:1-100]()

---

