# Page: Overview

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

# Page: Package Structure and Lazy Loading

# Package Structure and Lazy Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trl/__init__.py](trl/__init__.py)
- [trl/models/__init__.py](trl/models/__init__.py)
- [trl/models/utils.py](trl/models/utils.py)
- [trl/trainer/__init__.py](trl/trainer/__init__.py)
- [trl/trainer/base_config.py](trl/trainer/base_config.py)

</details>



## Purpose and Scope

This document explains the package structure and lazy loading architecture of the TRL library. It covers the two-tier `_LazyModule` implementation that optimizes import performance, the organization of modules under the `trl/` namespace, the trainer subpackage structure, and the experimental namespace pattern. TRL is designed to facilitate post-training foundation models through various algorithms like SFT, DPO, and GRPO, while maintaining a lightweight footprint at import time.

## Two-Tier Lazy Loading Architecture

TRL implements a two-tier lazy loading system to minimize import time and reduce memory footprint. The architecture defers module imports until they are actually accessed by user code.

### Architecture Overview

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Tier 1: Top-Level Package"
        TopInit["trl/__init__.py<br/>_LazyModule"]
        TopStruct["_import_structure<br/>dict"]
    end
    
    subgraph "Tier 2: Trainer Subpackage"
        TrainerInit["trl/trainer/__init__.py<br/>_LazyModule"]
        TrainerStruct["_import_structure<br/>dict"]
    end
    
    subgraph "Actual Implementation Modules"
        SFTTrainer["sft_trainer.py<br/>SFTTrainer"]
        DPOTrainer["dpo_trainer.py<br/>DPOTrainer"]
        GRPOTrainer["grpo_trainer.py<br/>GRPOTrainer"]
        RLOOTrainer["rloo_trainer.py<br/>RLOOTrainer"]
        Callbacks["callbacks.py<br/>Callback classes"]
        Utils["utils.py<br/>Utility functions"]
        ChatTemplate["chat_template_utils.py"]
        DataUtils["data_utils.py"]
        Models["models/"]
        Scripts["scripts.py"]
    end
    
    User -->|"import trl"| TopInit
    User -->|"from trl import SFTTrainer"| TopInit
    TopInit -->|"uses"| TopStruct
    
    TopStruct -->|"lazy load trainer.*"| TrainerInit
    TopStruct -->|"lazy load"| ChatTemplate
    TopStruct -->|"lazy load"| DataUtils
    TopStruct -->|"lazy load"| Models
    TopStruct -->|"lazy load"| Scripts
    
    TrainerInit -->|"uses"| TrainerStruct
    TrainerStruct -->|"lazy load"| SFTTrainer
    TrainerStruct -->|"lazy load"| DPOTrainer
    TrainerStruct -->|"lazy load"| GRPOTrainer
    TrainerStruct -->|"lazy load"| RLOOTrainer
    TrainerStruct -->|"lazy load"| Callbacks
    TrainerStruct -->|"lazy load"| Utils
```

**Diagram: Two-tier lazy loading architecture showing deferred imports**

Sources: [trl/__init__.py:28-74](), [trl/trainer/__init__.py:20-50]()

### Import Structure Pattern

Each lazy module level defines an `_import_structure` dictionary that maps module names to their exported symbols:

**Top-Level Import Structure (`trl/__init__.py`)**

| Module | Exported Symbols | Purpose |
|--------|------------------|---------|
| `chat_template_utils` | `add_response_schema`, `clone_chat_template`, `get_training_chat_template`, `supports_tool_calling` | Chat template manipulation [trl/__init__.py:29-34]() |
| `data_utils` | `apply_chat_template`, `extract_prompt`, `is_conversational`, `pack_dataset`, `prepare_multimodal_messages`, etc. | Dataset processing utilities [trl/__init__.py:35-47]() |
| `models` | `create_reference_model` | Model management and reference model creation [trl/__init__.py:48]() |
| `scripts` | `DatasetMixtureConfig`, `ScriptArguments`, `TrlParser`, `get_dataset`, `init_zero_verbose` | CLI and script utilities [trl/__init__.py:49]() |
| `trainer` | All trainer classes, configs, and callbacks | Training algorithms (re-exports from trainer subpackage) [trl/__init__.py:50-73]() |

**Trainer Subpackage Import Structure (`trl/trainer/__init__.py`)**

| Module | Exported Symbols | Purpose |
|--------|------------------|---------|
| `callbacks` | `BEMACallback`, `LogCompletionsCallback`, `RichProgressCallback`, `SyncRefModelCallback`, `WeaveCallback` | Training callbacks [trl/trainer/__init__.py:21-27]() |
| `distillation_config` | `DistillationConfig` | Distillation configuration [trl/trainer/__init__.py:28]() |
| `distillation_trainer` | `DistillationTrainer` | Distillation trainer implementation [trl/trainer/__init__.py:29]() |
| `dpo_config` | `DPOConfig` | DPO configuration [trl/trainer/__init__.py:30]() |
| `dpo_trainer` | `DPOTrainer` | DPO trainer implementation [trl/trainer/__init__.py:31]() |
| `grpo_config` | `GRPOConfig` | GRPO configuration [trl/trainer/__init__.py:32]() |
| `grpo_trainer` | `GRPOTrainer` | GRPO trainer implementation [trl/trainer/__init__.py:33]() |
| `kto_config` | `KTOConfig` | KTO configuration [trl/trainer/__init__.py:34]() |
| `kto_trainer` | `KTOTrainer` | KTO trainer implementation [trl/trainer/__init__.py:35]() |
| `model_config` | `ModelConfig` | Model initialization configuration [trl/trainer/__init__.py:36]() |
| `reward_config` | `RewardConfig` | Reward model configuration [trl/trainer/__init__.py:37]() |
| `reward_trainer` | `RewardTrainer` | Reward model trainer [trl/trainer/__init__.py:38]() |
| `rloo_config` | `RLOOConfig` | RLOO configuration [trl/trainer/__init__.py:39]() |
| `rloo_trainer` | `RLOOTrainer` | RLOO trainer implementation [trl/trainer/__init__.py:40]() |
| `sft_config` | `SFTConfig` | SFT configuration [trl/trainer/__init__.py:41]() |
| `sft_trainer` | `SFTTrainer` | SFT trainer implementation [trl/trainer/__init__.py:42]() |
| `utils` | `add_fused_lm_head`, `disable_dropout_in_model`, `ensure_master_addr_port`, `get_peft_config`, `get_quantization_config` | Trainer utilities [trl/trainer/__init__.py:43-49]() |

Sources: [trl/__init__.py:28-74](), [trl/trainer/__init__.py:20-50]()

## Lazy Module Implementation

### TYPE_CHECKING Pattern

The lazy loading implementation uses the `TYPE_CHECKING` constant from Python's `typing` module to provide IDE support without triggering actual imports at runtime:

```mermaid
flowchart TB
    Import["from trl import SFTTrainer"]
    
    TypeCheck{"TYPE_CHECKING<br/>== True?"}
    
    IDE["IDE / Type Checker<br/>Static Analysis"]
    Runtime["Python Runtime<br/>Execution"]
    
    StaticImport["Direct import<br/>from .trainer import SFTTrainer<br/>(Types available)"]
    LazyImport["Replace sys.modules[__name__]<br/>with _LazyModule instance"]
    
    LazyAccess["_LazyModule.__getattr__<br/>('SFTTrainer')"]
    ActualImport["Import trainer/__init__.py<br/>then sft_trainer.py<br/>(on first access)"]
    
    Import --> TypeCheck
    TypeCheck -->|"Yes"| IDE
    TypeCheck -->|"No"| Runtime
    
    IDE --> StaticImport
    Runtime --> LazyImport
    LazyImport --> LazyAccess
    LazyAccess --> ActualImport
```

**Diagram: TYPE_CHECKING pattern flow for IDE support and lazy loading**

When `TYPE_CHECKING` is `True` (during static analysis), the actual imports are executed:
[trl/__init__.py:76-121]()

When `TYPE_CHECKING` is `False` (at runtime), the module replaces itself with a `_LazyModule` instance:
[trl/__init__.py:123-132]()

The same pattern is used in the trainer subpackage:
[trl/trainer/__init__.py:52-85]()

Sources: [trl/__init__.py:76-132](), [trl/trainer/__init__.py:52-85]()

### _LazyModule Behavior

The `_LazyModule` class (defined in `trl/_lazy_module.py`) intercepts attribute access and performs just-in-time imports. When a user accesses an attribute like `trl.SFTTrainer`:

1. `_LazyModule.__getattr__("SFTTrainer")` is called.
2. The module checks `_import_structure` to find that `SFTTrainer` comes from the `"trainer"` module [trl/__init__.py:68]().
3. The trainer subpackage is imported (which itself is a `_LazyModule` [trl/trainer/__init__.py:85]()).
4. The trainer's `_LazyModule` then imports `sft_trainer.py` [trl/trainer/__init__.py:42]().
5. The `SFTTrainer` class is returned to the caller.
6. Subsequent accesses use the cached import.

Sources: [trl/__init__.py:126-132](), [trl/trainer/__init__.py:85]()

## Top-Level Package Organization

### Module Categories

The top-level `trl` package exposes five categories of functionality:

```mermaid
graph LR
    subgraph "trl Package Exports"
        direction TB
        
        subgraph "Data Processing"
            ChatUtils["chat_template_utils<br/>Template manipulation"]
            DataUtils["data_utils<br/>Dataset formatting"]
        end
        
        subgraph "Model Management"
            Models["models<br/>Reference model creation"]
        end
        
        subgraph "CLI Infrastructure"
            Scripts["scripts<br/>Argument parsing<br/>Dataset loading"]
        end
        
        subgraph "Training (via trainer subpackage)"
            Trainers["All Trainer classes"]
            Configs["All Config classes"]
            Callbacks["All Callback classes"]
            TrainerUtils["Trainer utilities"]
        end
    end
```

**Diagram: Top-level package organization by functional category**

Sources: [trl/__init__.py:28-74]()

### Namespace Design

All symbols exposed at the top level can be imported directly:

```python
from trl import SFTTrainer, SFTConfig
from trl import apply_chat_template
from trl import create_reference_model
```

This flat namespace design simplifies the user API while maintaining internal organization through the subpackage structure. The `trainer` subpackage is not directly visible to users; its contents are re-exported at the top level [trl/__init__.py:50-73]().

## Trainer Subpackage Structure

### File Organization

The trainer subpackage follows a consistent pattern where each trainer has paired files:

```mermaid
graph TB
    subgraph "trl/trainer/"
        Init["__init__.py<br/>Lazy loading"]
        
        subgraph "Trainer Implementations"
            SFT["sft_trainer.py<br/>SFTTrainer"]
            SFTC["sft_config.py<br/>SFTConfig"]
            
            DPO["dpo_trainer.py<br/>DPOTrainer"]
            DPOC["dpo_config.py<br/>DPOConfig"]
            
            GRPO["grpo_trainer.py<br/>GRPOTrainer"]
            GRPOC["grpo_config.py<br/>GRPOConfig"]
            
            RLOO["rloo_trainer.py<br/>RLOOTrainer"]
            RLOOC["rloo_config.py<br/>RLOOConfig"]
            
            Reward["reward_trainer.py<br/>RewardTrainer"]
            RewardC["reward_config.py<br/>RewardConfig"]
        end
        
        subgraph "Shared Components"
            Callbacks["callbacks.py<br/>Training callbacks"]
            ModelConfig["model_config.py<br/>ModelConfig"]
            Utils["utils.py<br/>Shared utilities"]
        end
    end
    
    Init -->|"exposes"| SFT
    Init -->|"exposes"| SFTC
    Init -->|"exposes"| DPO
    Init -->|"exposes"| DPOC
    Init -->|"exposes"| GRPO
    Init -->|"exposes"| GRPOC
    Init -->|"exposes"| RLOO
    Init -->|"exposes"| RLOOC
    Init -->|"exposes"| Callbacks
    Init -->|"exposes"| ModelConfig
    Init -->|"exposes"| Utils
```

**Diagram: Trainer subpackage structure showing paired trainer/config files and shared components**

### Naming Convention

Each training algorithm follows this naming pattern:
- **Trainer file**: `{algorithm}_trainer.py` containing the `{Algorithm}Trainer` class.
- **Config file**: `{algorithm}_config.py` containing the `{Algorithm}Config` class.

The only exception is `model_config.py`, which contains `ModelConfig` used across all trainers for model initialization parameters [trl/trainer/__init__.py:36]().

Sources: [trl/trainer/__init__.py:20-50]()

### Callback System

The `callbacks.py` module contains all training callbacks, such as `BEMACallback`, `LogCompletionsCallback`, and `SyncRefModelCallback` [trl/trainer/__init__.py:21-26](). These are exposed at the top level [trl/__init__.py:51-70]().

### Utility Functions

The `utils.py` module provides shared utilities for trainers, including `add_fused_lm_head`, `get_peft_config`, and `get_quantization_config` [trl/trainer/__init__.py:44-48]().

## Experimental Namespace

The TRL library maintains an `experimental/` namespace for unstable or research-stage features. These features are excluded from stable CI testing but available for advanced users.

Experimental features include:
- **Algorithms**: BCO, CPO, GKD, GOLD, Nash-MD, Online DPO, ORPO, PPO, etc. [docs/source/_toctree.yml:96-133]()
- **Specialized Trainers**: `MiniLLMTrainer` (distillation), `PRMTrainer` (step-level reward modeling) [docs/source/_toctree.yml:117, 131]()
- **Research Implementations**: BEMA for reference models, GRPO with replay buffer, and self-distillation methods (SDFT, SDPO, SSD) [docs/source/_toctree.yml:94,108,132-133]()

These features are intentionally kept separate to allow rapid iteration. Using them may trigger a `TRLExperimentalWarning` [trl/import_utils.py:127-130]().

Sources: [docs/source/_toctree.yml:90-133](), [trl/import_utils.py:127-136]()

## Compatibility and Dependencies

TRL manages version incompatibilities through `trl/_compat.py`. This module applies temporary patches for:
- **vLLM**: Setting logging levels to reduce noise [_patch_vllm_logging] [trl/_compat.py:78-84]().
- **Transformers/PEFT**: Fixing `HybridCache` imports for transformers v5 compatibility [_patch_transformers_hybrid_cache] [trl/_compat.py:86-128]().
- **Accelerate**: Ensuring `ParallelismConfig` is defined for `typing.get_type_hints` compatibility [_patch_transformers_parallelism_config] [trl/_compat.py:130-138]().

Optional dependencies like `vllm`, `deepspeed`, and `peft` are managed through feature flags in `trl/import_utils.py` [trl/import_utils.py:60-125]().

Sources: [trl/_compat.py:15-138](), [trl/import_utils.py:60-125](), [pyproject.toml:46-96]()

---

# Page: Built-in Reward Functions

# Built-In Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/quickstart.md](docs/source/quickstart.md)
- [docs/source/rewards.md](docs/source/rewards.md)
- [tests/test_rewards.py](tests/test_rewards.py)
- [trl/rewards/__init__.py](trl/rewards/__init__.py)
- [trl/rewards/accuracy_rewards.py](trl/rewards/accuracy_rewards.py)
- [trl/rewards/other_rewards.py](trl/rewards/other_rewards.py)

</details>



The `trl/rewards/` module provides a suite of built-in reward callables designed for use with reinforcement learning trainers, specifically `GRPOTrainer` and `RLOOTrainer`. These functions allow for verifiable reasoning, format enforcement, length control, and penalty shaping without requiring a separate reward model.

## Overview

In TRL, a `RewardFunc` can be a string (model ID), a `PreTrainedModel` (sequence classifier), or a custom `Callable` [quickstart.md:27-35](). The built-in functions in this module are specialized callables that process completions and return a list of floating-point rewards or `None` values for skipped examples [trl/rewards/accuracy_rewards.py:27-37](), [trl/rewards/other_rewards.py:71-80]().

### Reward Function Data Flow

The following diagram illustrates how reward functions interact with the trainer's generation output and evaluation pipeline.

**Reward Processing Pipeline**
```mermaid
graph TD
    subgraph Trainer ["Trainer (GRPOTrainer / RLOOTrainer)"]
        A["Generation Loop"] --> B["Completions (List of Messages)"]
        A --> C["Completion IDs (Token IDs)"]
    end

    subgraph Rewards ["trl/rewards/"]
        B --> D["accuracy_reward"]
        B --> E["think_format_reward"]
        C --> F["get_soft_overlong_punishment"]
        C --> G["get_repetition_penalty_reward"]
    end

    D --> H["math_verify (External)"]
    H --> I["Float Rewards / None"]
    E --> J["Regex/String Matching"]
    J --> I
    F --> K["Length Penalty Math"]
    K --> I
    G --> L["N-gram Statistics"]
    L --> I

    I --> M["Advantage Calculation"]
```
Sources: [trl/rewards/__init__.py:21-25](), [trl/rewards/accuracy_rewards.py:27-117](), [trl/rewards/other_rewards.py:18-138]()

---

## Accuracy and Reasoning Rewards

These functions are designed for mathematical and logical tasks where a ground-truth solution is available. They utilize the `math_verify` library for robust verification of mathematical expressions, including LaTeX [trl/rewards/accuracy_rewards.py:20-27]().

### `accuracy_reward`
This function compares the model's generated content against a provided solution [trl/rewards/accuracy_rewards.py:27-33](). 

- **Mechanism**: It extracts the answer from the completion (prioritizing `\boxed{}` tags via `LatexExtractionConfig`) and uses `math_verify.verify` to check equivalence with the parsed gold solution [trl/rewards/accuracy_rewards.py:85-102]().
- **Thread Safety**: It detects if it is running in a non-main thread (common in distributed training) and disables `signal.alarm()` timeouts to prevent `ValueError` [trl/rewards/accuracy_rewards.py:74-84]().
- **Handling Failures**: If the gold solution cannot be parsed, it returns `None`, signaling the trainer to skip that specific example [trl/rewards/accuracy_rewards.py:105-110]().

### `get_cosine_scaled_reward`
A factory function that returns a reward callable scaling correctness by completion length following a cosine schedule, favoring concise reasoning [trl/rewards/accuracy_rewards.py:120-131](). Correctness is evaluated via math verification, and bounds interpolate smoothly between short and long completion thresholds [trl/rewards/accuracy_rewards.py:133-146]().

Sources: [trl/rewards/accuracy_rewards.py:20-153](), [tests/test_rewards.py:20-27]()

---

## Format Enforcement

### `think_format_reward`
Used primarily for models trained to perform internal reasoning. It validates that the model output follows a strict structure for thinking blocks [tests/test_rewards.py:32-44]().

- **Validation Criteria**:
    - Must correctly open and close with `` tags [tests/test_rewards.py:33-40]().
    - Disallows malformed, unclosed, or nested tags [tests/test_rewards.py:46-57]().
- **Reward**: Returns `1.0` for valid format and `0.0` otherwise [tests/test_rewards.py:42-60]().

Sources: [trl/rewards/__init__.py:21-25](), [tests/test_rewards.py:32-74]()

---

## Length Control and Penalties

### `get_soft_overlong_punishment`
A factory function returning a reward callable based on Eq. (13) from the DAPO paper [trl/rewards/other_rewards.py:83-95](). It implements a "soft" penalty that applies linearly when completion length exceeds $L_{\max} - L_{\text{cache}}$, capping at $-1.0$ for lengths greater than $L_{\max}$ [trl/rewards/other_rewards.py:126-138]().

**Reward Calculation Logic**
| Condition | Reward Formula | Description |
| :--- | :--- | :--- |
| $|y| \le L_{\max} - L_{\text{cache}}$ | `0.0` | No penalty |
| $L_{\max} - L_{\text{cache}} < \|y\| \le L_{\max}$ | $\frac{(L_{\max} - L_{\text{cache}}) - \|y\|}{L_{\text{cache}}}$ | Linear soft penalty |
| $|y| > L_{\max}$ | `-1.0` | Maximum penalty |

### `get_repetition_penalty_reward`
A factory function that penalizes repeated n-grams in a completion to discourage repetitive text hacking [trl/rewards/other_rewards.py:18-35](). It evaluates the ratio of unique n-grams over total n-grams from `completion_ids` and scales by `max_penalty` [trl/rewards/other_rewards.py:62-80]().

Sources: [trl/rewards/other_rewards.py:18-138](), [tests/test_rewards.py:76-143]()

---

## Integration with Trainers

Built-in rewards are passed to the `reward_funcs` argument of `GRPOTrainer` or `RLOOTrainer`. 

**Entity Association: Reward Callables to Trainers**
```mermaid
classDiagram
    class GRPOTrainer {
        +list reward_funcs
        +compute_rewards()
    }
    class RLOOTrainer {
        +list reward_funcs
        +compute_rewards()
    }
    class AccuracyRewards {
        <<module>>
        +accuracy_reward()
        +get_cosine_scaled_reward()
    }
    class FormatRewards {
        <<module>>
        +think_format_reward()
    }
    class OtherRewards {
        <<module>>
        +get_soft_overlong_punishment()
        +get_repetition_penalty_reward()
    }

    GRPOTrainer --> AccuracyRewards : calls
    GRPOTrainer --> FormatRewards : calls
    GRPOTrainer --> OtherRewards : calls
    RLOOTrainer --> AccuracyRewards : calls
    RLOOTrainer --> FormatRewards : calls
    RLOOTrainer --> OtherRewards : calls
```

### Multi-Task Reward Handling
If a reward function returns `None` for a specific sample (e.g. `accuracy_reward` on an unparseable gold solution), the trainer excludes that function's contribution for that sample, permitting mixed-task batching [trl/rewards/accuracy_rewards.py:105-107]().

Sources: [trl/rewards/__init__.py:21-35](), [trl/rewards/accuracy_rewards.py:27-117](), [trl/rewards/other_rewards.py:18-138]()

---

# Page: Core Infrastructure

# Core Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_utils.py](tests/test_utils.py)
- [trl/__init__.py](trl/__init__.py)
- [trl/models/__init__.py](trl/models/__init__.py)
- [trl/models/utils.py](trl/models/utils.py)
- [trl/trainer/__init__.py](trl/trainer/__init__.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page provides an overview of the shared infrastructure components used across all trainers in TRL. These components enable consistent model management, data processing, configuration, training callbacks, chat template handling, and base trainer lifecycles across different training paradigms including supervised fine-tuning, preference optimization, and reinforcement learning.

The core infrastructure is organized into six main subsystems:
- **Model Loading and Management** (see [Model Loading and Management](#2.1)): Functions for loading models, creating reference models, managing distributed training wrappers, and handling gradient checkpointing.
- **Data Processing Pipeline** (see [Data Processing Pipeline](#2.2)): Data collators, dataset format detection, tokenization, packing/truncation, and multimodal data handling.
- **Configuration System** (see [Configuration System](#2.3)): Configuration class hierarchy extending `TrainingArguments`, and the `ModelConfig` dataclass for PEFT/quantization settings.
- **Training Callbacks** (see [Training Callbacks](#2.4)): Callback implementations for BEMA, reference model synchronization, completion logging, progress tracking, and model merging.
- **Chat Templates and Dataset Formatting** (see [Chat Templates and Dataset Formatting](#2.5)): Utilities for conversational data, chat template application, prefix-preserving templates, and dataset format detection.
- **Base Trainer and Telemetry** (see [Base Trainer and Telemetry](#2.6)): Documenting `_BaseTrainer`: telemetry dispatch, model card generation, and common trainer lifecycles.

## Architecture Overview

The core infrastructure provides a layered architecture that separates concerns into functional domains. Each layer provides abstractions used by multiple trainers to avoid code duplication.

Diagram: Core Infrastructure Layering and Code Entities
```mermaid
graph TB
    subgraph "Trainer_Layer"
        SFTTrainer["SFTTrainer"]
        DPOTrainer["DPOTrainer"]
        GRPOTrainer["GRPOTrainer"]
        RLOOTrainer["RLOOTrainer"]
        RewardTrainer["RewardTrainer"]
    end

    subgraph "Configuration_Layer"
        SFTConfig["SFTConfig"]
        DPOConfig["DPOConfig"]
        GRPOConfig["GRPOConfig"]
        RLOOConfig["RLOOConfig"]
        RewardConfig["RewardConfig"]
        ModelConfig["ModelConfig"]
    end

    subgraph "Model_Management_Layer"
        UnwrapGen["_unwrap_model_for_generation()"]
        CreateRef["create_reference_model()"]
        PrepareDS["prepare_deepspeed()"]
        PrepareFSDP["prepare_fsdp()"]
    end

    subgraph "Data_Processing_Layer"
        IsConv["is_conversational()"]
        ApplyChat["apply_chat_template()"]
        PackData["pack_dataset()"]
        LMCollator["DataCollatorForLanguageModeling"]
        VLMCollator["DataCollatorForVisionLanguageModeling"]
        PrefCollator["DataCollatorForPreference"]
    end

    subgraph "Training_Utilities_Layer"
        Pad["pad()"]
        GetPeft["get_peft_config()"]
        GetQuant["get_quantization_config()"]
        RepeatSampler["RepeatSampler"]
    end

    subgraph "Callbacks_Layer"
        BEMACallback["BEMACallback"]
        SyncRefCallback["SyncRefModelCallback"]
        LogCompletions["LogCompletionsCallback"]
        RichProgress["RichProgressCallback"]
    end

    SFTTrainer --> SFTConfig
    DPOTrainer --> DPOConfig
    GRPOTrainer --> GRPOConfig
    RLOOTrainer --> RLOOConfig
    RewardTrainer --> RewardConfig
    
    SFTTrainer --> ModelConfig
    DPOTrainer --> ModelConfig
    GRPOTrainer --> ModelConfig
    
    SFTTrainer --> CreateRef
    DPOTrainer --> CreateRef
    GRPOTrainer --> UnwrapGen
    RLOOTrainer --> UnwrapGen
    RewardTrainer --> PrepareDS
    
    SFTTrainer --> IsConv
    SFTTrainer --> ApplyChat
    SFTTrainer --> PackData
    SFTTrainer --> LMCollator
    SFTTrainer --> VLMCollator
    DPOTrainer --> PrefCollator
    RewardTrainer --> PrefCollator
    
    SFTTrainer --> Pad
    SFTTrainer --> GetPeft
    RLOOTrainer --> RepeatSampler
    
    GRPOTrainer --> BEMACallback
    DPOTrainer --> SyncRefCallback
    GRPOTrainer --> LogCompletions
    SFTTrainer --> RichProgress
```
Sources: [trl/trainer/__init__.py:20-50](), [trl/trainer/utils.py:112-195](), [trl/models/utils.py:97-148](), [trl/__init__.py:28-74](), [trl/trainer/model_config.py:1-183]()

## Model Loading and Management (Page 2.1)

The model management layer provides utilities for loading models with various configurations, creating reference models for preference optimization, and managing distributed training wrappers. Functions like `_unwrap_model_for_generation` [trl/models/utils.py:97-148](), `prepare_deepspeed` [trl/models/__init__.py:23](), `prepare_fsdp` [trl/models/__init__.py:23](), and `create_reference_model` [trl/models/__init__.py:23]() handle complex distributed states, gradient checkpointing toggling, and frozen reference parameters across algorithms.

For details, see [Model Loading and Management](#2.1).

Sources: [trl/models/utils.py:97-148](), [trl/models/__init__.py:1-34]()

## Data Processing Pipeline (Page 2.2)

The data processing pipeline handles conversational data detection, chat template application, dataset packing and truncation, multimodal message preparation, and custom batch collation (`DataCollatorForLanguageModeling`, `DataCollatorForPreference`, `DataCollatorForVisionLanguageModeling`). All text and vision utilities reside under `trl/data_utils.py` and integrate closely with tokenizers and processors.

For details, see [Data Processing Pipeline](#2.2).

Sources: [trl/__init__.py:35-47](), [trl/data_utils.py:1-316]()

## Configuration System (Page 2.3)

The configuration system standardizes hyperparameters across training scripts via a hierarchy extending `transformers.TrainingArguments`. It includes trainer-specific configuration classes (`SFTConfig`, `DPOConfig`, `GRPOConfig`, `RLOOConfig`, `RewardConfig`, `DistillationConfig`, `KTOConfig`) and the `ModelConfig` dataclass pattern for PEFT and quantization options.

For details, see [Configuration System](#2.3).

Sources: [trl/trainer/__init__.py:28-42](), [trl/trainer/model_config.py:1-183]()

## Training Callbacks (Page 2.4)

TRL defines specialized callbacks to augment the standard Hugging Face Trainer lifecycle. Available callbacks include `BEMACallback`, `SyncRefModelCallback`, `LogCompletionsCallback`, `RichProgressCallback`, `WeaveCallback`, and `MergeModelCallback`. These handle asynchronous logging, reference synchronization, progress rendering, and model merging.

For details, see [Training Callbacks](#2.4).

Sources: [trl/trainer/__init__.py:21-27]()

## Chat Templates and Dataset Formatting (Page 2.5)

Chat template utilities manage conversational templates, `clone_chat_template`, `get_training_chat_template`, prefix-preserving template application, dataset format detection, and the built-in `trl/chat_templates/` asset library.

For details, see [Chat Templates and Dataset Formatting](#2.5).

Sources: [trl/__init__.py:29-34](), [trl/chat_template_utils.py:1-200]()

## Base Trainer and Telemetry (Page 2.6)

The `_BaseTrainer` class provides shared functionality across algorithms, including telemetry dispatch, automated model card generation using templates from `trl/templates/`, and standardizing the training loop hooks utilized by SFT, DPO, GRPO, RLOO, and other trainers.

Diagram: Natural Language Space to Code Entity Space for Base Trainer and Infrastructure
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Telemetry["Telemetry Dispatch"]
        ModelCardGen["Model Card Generation"]
        UnwrapModel["Model Unwrapping for Generation"]
        DataCollation["Dataset Collation"]
    end

    subgraph "Code_Entity_Space"
        BaseTrainerClass["_BaseTrainer"]
        GenerateModelCard["generate_model_card()"]
        UnwrapFunc["_unwrap_model_for_generation()"]
        DataCollators["DataCollatorForLanguageModeling"]
    end

    Telemetry --> BaseTrainerClass
    ModelCardGen --> GenerateModelCard
    UnwrapModel --> UnwrapFunc
    DataCollation --> DataCollators
```
Sources: [trl/trainer/utils.py:35-60](), [trl/models/utils.py:97-148]()

For details, see [Base Trainer and Telemetry](#2.6).

Sources: [trl/trainer/utils.py:1-60](), [trl/models/utils.py:97-148]()

---

# Page: Model Loading and Management

# Model Loading and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trl/__init__.py](trl/__init__.py)
- [trl/models/__init__.py](trl/models/__init__.py)
- [trl/models/utils.py](trl/models/utils.py)
- [trl/trainer/__init__.py](trl/trainer/__init__.py)
- [trl/trainer/model_config.py](trl/trainer/model_config.py)

</details>



This page documents TRL's model infrastructure layer, which provides wrapper classes, state managers, and utilities for managing transformer models across training and inference stages. The scope includes distributed training preparation (DeepSpeed and FSDP), generation context management (`_unwrap_model_for_generation`), reference model creation (`create_reference_model`), gradient checkpointing controls, and memory optimization utilities.

## Overview

TRL integrates closely with the Hugging Face `transformers` and `accelerate` libraries to support reinforcement learning and advanced alignment paradigms. The underlying utilities handle distributed parameter gathering, state transitions between training and generation, and activation offloading.

```mermaid
graph TB
    subgraph "trl.models"
        utils["utils.py<br/>prepare_deepspeed<br/>prepare_fsdp<br/>_unwrap_model_for_generation<br/>create_reference_model"]
        
        activation_offloading["activation_offloading.py<br/>OffloadActivations<br/>get_act_offloading_ctx_manager"]
        
        selective_checkpointing["selective_activation_checkpointing.py<br/>enable_selective_activation_checkpointing"]
        
        init["__init__.py<br/>Lazy module loading"]
    end
    
    init --> utils
    init --> activation_offloading
    init --> selective_checkpointing
```

**Sources:** [trl/models/__init__.py:20-23](), [trl/models/utils.py:1-150](), [trl/models/activation_offloading.py:79-118]()

## Model Generation Utilities

During reinforcement learning training loops (such as GRPOTrainer or DPOTrainer), the policy model must frequently switch between a training state (with gradients and gradient checkpointing enabled) and an inference/generation state. TRL provides specialized context managers in [trl/models/utils.py]() to handle these transitions safely.

### unwrap_model_for_generation

The `_unwrap_model_for_generation` context manager temporarily unwraps distributed model containers (like `DistributedDataParallel` or `DeepSpeedEngine`) and manages gradient checkpointing and parameter gathering [trl/models/utils.py:98-148]().

```python
with _unwrap_model_for_generation(model, accelerator) as unwrapped_model:
    generated_outputs = unwrapped_model.generate(input_ids)
```

**Key Execution Steps:**
1. **Unwrapping:** Retrieves the underlying `PreTrainedModel` using `accelerator.unwrap_model(model)` [trl/models/utils.py:128]().
2. **Gradient Checkpointing Control:** Checks if gradient checkpointing is active; if so, disables it temporarily to prevent conflicts during generation [trl/models/utils.py:129-131]().
3. **DeepSpeed ZeRO-3 Handling:** If a DeepSpeed ZeRO Stage 3 backend is detected, it utilizes `deepspeed.zero.GatheredParameters` to gather sharded weights across ranks while temporarily removing optimizer hooks via `remove_hooks()` and restoring them via `add_hooks()` [trl/models/utils.py:132-143]().
4. **Re-enabling Checkpointing:** Restores gradient checkpointing status upon exiting the context [trl/models/utils.py:146-147]().

**Sources:** [trl/models/utils.py:98-148]()

### override_model_generation_config

The `_override_model_generation_config` context manager temporarily overrides a model's `generation_config` with training-specific generation parameters [trl/models/utils.py:151-184](). This bypasses legacy configuration merging issues in `transformers` where model-specific defaults would otherwise overwrite global training arguments [trl/models/utils.py:155-159]().

**Sources:** [trl/models/utils.py:151-184]()

## Distributed Training Preparation

TRL provides utility functions to configure models for distributed training environments, ensuring proper sharding and bucket sizing.

### DeepSpeed Preparation

The `prepare_deepspeed` function configures a model engine for DeepSpeed integration, optimizing reduce buckets and parameter persistence thresholds based on the model's hidden dimension [trl/models/utils.py:355-392]().

| Optimization Parameter | Derivation / Logic |
|-----------------------|--------------------|
| `reduce_bucket_size` | Scaled to `hidden_size * hidden_size` [trl/models/utils.py:377]() |
| `stage3_param_persistence_threshold` | Scaled to `10 * hidden_size` [trl/models/utils.py:378]() |
| `stage3_prefetch_bucket_size` | Scaled to `0.9 * hidden_size * hidden_size` [trl/models/utils.py:379]() |

If the runtime DeepSpeed configuration is not using Stage 3, ZeRO optimizations are adjusted or disabled for the instance [trl/models/utils.py:383-384]().

**Sources:** [trl/models/utils.py:355-392]()

### FSDP Preparation

The `prepare_fsdp` utility wraps models in PyTorch's `FullyShardedDataParallel` (FSDP). It supports both FSDP v1 and v2, using `get_parameters_from_modules` from `accelerate` to correctly identify and shard parameter modules [trl/models/utils.py:395-410]().

**Sources:** [trl/models/utils.py:395-410]()

## Reference Model Management

Alignment algorithms such as DPO require a frozen reference model to calculate KL-divergence or implicit rewards against the active policy.

### create_reference_model

`create_reference_model` instantiates or deepcopies a reference model instance, ensuring all parameters have `requires_grad = False` [trl/models/utils.py:35](). If the input model is a PEFT (Parameter-Efficient Fine-Tuning) adapter model, it isolates or wraps the base model accordingly.

```mermaid
graph TB
    input["Input: model"]
    ispeft{"Is PEFT model?"}
    getbase["Extract base model"]
    copymodel["Deepcopy model instance"]
    freeze["Set requires_grad = False"]
    returnref["Return reference model"]

    input --> ispeft
    ispeft -- Yes --> getbase
    ispeft -- No --> copymodel
    getbase --> copymodel
    copymodel --> freeze
    freeze --> returnref
```

**Sources:** [trl/models/utils.py:35](), [trl/__init__.py:48]()

## Memory Optimization and Gradient Checkpointing

TRL includes advanced memory-saving features including activation offloading and selective activation checkpointing.

### Activation Offloading

The `OffloadActivations` context manager [trl/models/activation_offloading.py:79-118]() offloads forward-pass activation tensors from GPU memory to CPU memory, fetching them back during the backward pass to reduce peak VRAM consumption.

- **Deduplication:** Tracks tensor storage pointers to avoid duplicate offloading operations [trl/models/activation_offloading.py:49-76]().
- **CUDA Streams:** Employs asynchronous streams to overlap host-device memory transfers with active computations [trl/models/activation_offloading.py:158-166]().
- **Threshold Filtering:** Bypasses tensors smaller than `min_offload_size` to prevent CPU-GPU synchronization overhead on minor activations [trl/models/activation_offloading.py:98-100]().

**Sources:** [trl/models/activation_offloading.py:49-166]()

## Infrastructure Entity Mapping

The following diagrams map conceptual model management operations to their corresponding code implementations across TRL modules.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ref["ReferenceModelCreation"]
        unwrap["DistributedModelUnwrapping"]
        ds["DeepSpeedConfiguration"]
        fsdp["FSDPWrapping"]
    end

    subgraph "CodeEntitySpace"
        create_ref["trl.models.utils.create_reference_model"]
        unwrap_func["trl.models.utils._unwrap_model_for_generation"]
        prep_ds["trl.models.utils.prepare_deepspeed"]
        prep_fsdp["trl.models.utils.prepare_fsdp"]
    end

    ref --> create_ref
    unwrap --> unwrap_func
    ds --> prep_ds
    fsdp --> prep_fsdp
```

**Sources:** [trl/models/__init__.py:20-23](), [trl/models/utils.py:35-410]()

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        offload["ActivationOffloading"]
        hooks["DeepSpeedHookManagement"]
        checkpoint["GradientCheckpointingControl"]
    end

    subgraph "CodeEntitySpace"
        offload_ctx["trl.models.activation_offloading.OffloadActivations"]
        hook_mgr["trl.models.utils.remove_hooks / add_hooks"]
        gc_ctrl["trl.models.utils._unwrap_model_for_generation"]
    end

    offload --> offload_ctx
    hooks --> hook_mgr
    checkpoint --> gc_ctrl
```

**Sources:** [trl/models/activation_offloading.py:79](), [trl/models/utils.py:47-148]()

## Summary of Model Management Utilities

| Function / Class | Role / Purpose | File Location |
|------------------|----------------|---------------|
| `_unwrap_model_for_generation` | Unwraps DDP/DeepSpeed containers, disables gradient checkpointing, and gathers ZeRO-3 parameters for generation. | [trl/models/utils.py:98-148]() |
| `_override_model_generation_config` | Temporarily applies training generation configuration defaults to avoid version collision bugs. | [trl/models/utils.py:151-184]() |
| `prepare_deepspeed` | Configures ZeRO-3 bucket sizes and thresholds proportional to model dimensions. | [trl/models/utils.py:355-392]() |
| `prepare_fsdp` | Wraps models with PyTorch FSDP v1 or v2 using accelerate parameter parsing. | [trl/models/utils.py:395-410]() |
| `create_reference_model` | Generates a frozen copy of the target model with gradients disabled for KL calculations. | [trl/models/utils.py:35]() |
| `OffloadActivations` | Context manager for staging intermediate activation tensors in CPU memory. | [trl/models/activation_offloading.py:79-118]() |
| `remove_hooks` / `add_hooks` | Manages DeepSpeed ZeRO-3 parameter coordination hooks during generation state switches. | [trl/models/utils.py:47-95]() |

**Sources:** [trl/models/utils.py:1-410](), [trl/models/activation_offloading.py:1-118]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_data_utils.py](tests/test_data_utils.py)
- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [trl/data_utils.py](trl/data_utils.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)

</details>



TRL's data processing system transforms raw datasets into trainer-ready batched inputs through data collators and preprocessing utilities. The system consists of three main components:

1. **Data Collators**: Batch preparation classes that handle padding, masking, and tensor creation across various training paradigms.
2. **Dataset Preprocessing**: Utilities for chat template application, conversational data format detection, and text transformations.
3. **Advanced Processing**: Sequence packing (Best Fit Decreasing), dataset truncation, and multimodal message preparation.

The core collators are implemented in trainer modules (`[trl/trainer/sft_trainer.py:89-171]()`, `[trl/trainer/dpo_trainer.py:88-147]`, `[trl/trainer/kto_trainer.py:88-162]()`, `[trl/trainer/reward_trainer.py:142-162]()`), while preprocessing utilities reside in `[trl/data_utils.py:1-1018]()`.

---

## Dataset Formats and Types

TRL supports multiple dataset formats that feed into trainer-specific data collators. Understanding these formats is essential for proper dataset preparation.

### Dataset Type Taxonomy

Title: "Dataset Format to Collator Mapping Pipeline"
```mermaid
flowchart TD
    DATASET["Raw Dataset"] --> FORMAT_CHECK["is_conversational() trl/data_utils.py"]
    
    FORMAT_CHECK --> STANDARD["Standard Format (Plain Text)"]
    FORMAT_CHECK --> CONVERSATIONAL["Conversational Format (Role/Content)"]
    
    STANDARD --> LANG_MODEL_STD["Language Modeling trl/trainer/sft_trainer.py"]
    STANDARD --> PROMPT_COMP_STD["Prompt-Completion trl/trainer/sft_trainer.py"]
    STANDARD --> PREFERENCE_STD["Preference trl/trainer/dpo_trainer.py"]
    
    CONVERSATIONAL --> LANG_MODEL_CONV["Language Modeling trl/trainer/sft_trainer.py"]
    CONVERSATIONAL --> PROMPT_COMP_CONV["Prompt-Completion trl/trainer/sft_trainer.py"]
    CONVERSATIONAL --> PREFERENCE_CONV["Preference trl/trainer/dpo_trainer.py"]
    
    LANG_MODEL_STD --> COLLATOR_LM["DataCollatorForLanguageModeling trl/trainer/sft_trainer.py"]
    LANG_MODEL_CONV --> COLLATOR_LM
    PROMPT_COMP_STD --> COLLATOR_LM
    PROMPT_COMP_CONV --> COLLATOR_LM
    
    PREFERENCE_STD --> COLLATOR_PREF["DataCollatorForPreference trl/trainer/dpo_trainer.py"]
    PREFERENCE_CONV --> COLLATOR_PREF
```
Sources: [trl/trainer/sft_trainer.py:89-171](), [trl/trainer/dpo_trainer.py:88-147](), [trl/data_utils.py:126-155]()

### Format Detection

The `is_conversational` function at `[trl/data_utils.py:126-155]()` detects conversational format by checking for lists of dictionaries with `role` and `content` keys in supported fields: `messages`, `prompt`, `chosen`, `rejected`, `completion`.

| Dataset Type | Standard Format | Conversational Format | Trainer Usage |
|--------------|-----------------|----------------------|---------------|
| Language modeling | `{"text": "The sky is blue."}` | `{"messages": [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello"}]}` | `SFTTrainer` |
| Prompt-completion | `{"prompt": "The sky is", "completion": " blue."}` | `{"prompt": [{"role": "user", "content": "What color?"}], "completion": [{"role": "assistant", "content": "Blue"}]}` | `SFTTrainer` |
| Preference | `{"prompt": "The sky is", "chosen": " blue.", "rejected": " green."}` | `{"prompt": [{"role": "user", "content": "What color?"}], "chosen": [{"role": "assistant", "content": "Blue"}], "rejected": [{"role": "assistant", "content": "Green"}]}` | `DPOTrainer`, `RewardTrainer` |

Sources: [trl/data_utils.py:126-155](), [tests/test_data_utils.py:1-40]()

---

## Data Collators

Data collators are the final step in data processing, transforming tokenized examples into batched tensors ready for model input.

### DataCollatorForLanguageModeling

The `DataCollatorForLanguageModeling` class at `[trl/trainer/sft_trainer.py:89-171]()` handles SFT training data batching with support for completion-only loss, padding-free training, and sequence packing.

Title: "DataCollatorForLanguageModeling Execution Flow"
```mermaid
flowchart TD
    EXAMPLES["List[dict[str, Any]] input_ids"] --> COLLATOR["DataCollatorForLanguageModeling.torch_call()"]
    
    COLLATOR --> PADDING_FREE_CHECK["padding_free parameter check"]
    
    PADDING_FREE_CHECK --> PADDING_FREE_TRUE["Flatten sequences into single sequence"]
    PADDING_FREE_CHECK --> PADDING_FREE_FALSE["Pad to max length using pad()"]
    
    PADDING_FREE_TRUE --> POSITION_IDS["Generate position_ids from seq_lengths"]
    PADDING_FREE_FALSE --> ATTENTION_MASK["Generate attention_mask"]
    
    POSITION_IDS --> LABELS_CHECK["labels present?"]
    ATTENTION_MASK --> LABELS_CHECK
    
    LABELS_CHECK -->|No| DEFAULT_LABELS["Set labels = input_ids (masked)"]
    LABELS_CHECK -->|Yes| PREBUILT_LABELS["Use prebuilt labels"]
    
    DEFAULT_LABELS --> OUTPUT_RES["Return dict[str, Tensor]"]
    PREBUILT_LABELS --> OUTPUT_RES
```
Sources: [trl/trainer/sft_trainer.py:89-171](), [tests/test_sft_trainer.py:60-152]()

#### Padding-Free Mode
When `padding_free=True`, the collator flattens sequences into a single continuous sequence and generates `position_ids` that reset at document boundaries (`[trl/trainer/sft_trainer.py:118-120]()`). This eliminates padding overhead for FlashAttention backends.

#### Completion-Only Loss
When `completion_only_loss=True` and examples contain a `completion_mask`, labels are set to `-100` for prompt tokens (`[trl/trainer/sft_trainer.py:94-95]()`).

### DataCollatorForPreference

The `DataCollatorForPreference` classes across `[trl/trainer/dpo_trainer.py:88-147]()`, `[trl/trainer/reward_trainer.py:142-162]()`, and `[trl/trainer/kto_trainer.py:88-162]()` batch preference data by interleaving chosen and rejected sequences.

Title: "DataCollatorForPreference Batching Architecture"
```mermaid
flowchart TD
    INPUTS["List[dict] prompt_ids chosen_ids rejected_ids"] --> COLLATOR["DataCollatorForPreference.torch_call()"]
    
    COLLATOR --> CONCAT["Concatenate prompt + chosen and prompt + rejected"]
    CONCAT --> MASK["Construct chosen_mask / completion_mask"]
    
    MASK --> MAX_LEN_CHECK["max_length provided?"]
    MAX_LEN_CHECK -->|Yes| TRUNCATE["Apply truncation_mode keep_start or keep_end"]
    MAX_LEN_CHECK -->|No| PADDING["Pad batches using pad() utility"]
    TRUNCATE --> PADDING
    
    PADDING --> STACK["Stack chosen and rejected tensors into single batch"]
    STACK --> OUTPUT["Return dict[str, Tensor] input_ids, attention_mask, completion_mask"]
```
Sources: [trl/trainer/dpo_trainer.py:88-147](), [trl/trainer/reward_trainer.py:142-162](), [trl/trainer/kto_trainer.py:88-162]()

---

## Dataset Preprocessing

### Chat Template Application

The `apply_chat_template` and `maybe_apply_chat_template` functions (`[trl/data_utils.py:120-279]()`) convert conversational datasets into standard text sequences using the tokenizer's chat template configuration.

Title: "Chat Template Application Workflow"
```mermaid
flowchart TD
    RAW["Raw dataset example dict"] --> MAYBE["maybe_apply_chat_template()"]
    MAYBE --> CHECK["is_conversational() check"]
    
    CHECK -->|True| APPLY["apply_chat_template()"]
    CHECK -->|False| RETURN_RAW["Return example unchanged"]
    
    APPLY --> KEY_TYPE["Identify keys: messages or prompt/completion"]
    KEY_TYPE --> TOKENIZER_CALL["tokenizer.apply_chat_template()"]
    TOKENIZER_CALL --> FORMATTED["Return text representation"]
```
Sources: [trl/data_utils.py:120-279](), [tests/test_data_utils.py:400-430]()

### Multimodal Message Preparation

The `prepare_multimodal_messages` function (`[trl/data_utils.py:32-123]()`) transforms string contents into structured lists of text and image dictionary blocks.

Title: "Multimodal Message Structure Preparation"
```mermaid
flowchart TD
    MSGS["messages: list[dict]"] --> PREP["prepare_multimodal_messages()"]
    
    PREP --> ITER["Iterate through message list"]
    ITER --> ROLE_CHECK["Check message role user, assistant, system, tool"]
    
    ROLE_CHECK -->|user| USER_TRANS["Wrap string in content blocks, insert image placeholders"]
    ROLE_CHECK -->|assistant/system/tool| OTHER_TRANS["Wrap string in text blocks"]
    
    USER_TRANS --> PLACEHOLDER_CHECK["Verify image placeholder count matches len(images)"]
    OTHER_TRANS --> PLACEHOLDER_CHECK
    
    PLACEHOLDER_CHECK --> INJECT["Inject PIL Image objects into image type dicts"]
    INJECT --> OUTPUT_MSGS["Return structured multimodal messages"]
```
Sources: [trl/data_utils.py:32-123](), [tests/test_data_utils.py:46-148]()

---

## Advanced Processing Features

### Sequence Packing and _SegmentTree

The `pack_dataset` function (`[trl/data_utils.py:629-682]`) groups multiple discrete sequences into fixed-length blocks using packing strategies like Best Fit Decreasing (`bfd`) or `wrapped`.

- **Best Fit Decreasing (`bfd`)**: Uses `_SegmentTree` (`[trl/data_utils.py:498-541]()`) for $O(\log n)$ bin tracking, ensuring high bin packing efficiency without sequence fragmentation.
- **`wrapped`**: Concatenates sequences sequentially and splits them into exact chunk sizes.

Sources: [trl/data_utils.py:498-541](), [trl/data_utils.py:629-682]()

### Dataset Truncation

The `truncate_dataset` function (`[trl/data_utils.py:685-747]()`) limits sequence lengths across dataset types using PyArrow compute functions (`pc.list_slice`) or Python list slicing.

Sources: [trl/data_utils.py:685-747]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trl/trainer/base_config.py](trl/trainer/base_config.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/model_config.py](trl/trainer/model_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)

</details>



The TRL configuration system provides a declarative interface for customizing training behavior across all trainer classes. All trainer configurations extend `_BaseConfig`, which inherits from `transformers.TrainingArguments`, ensuring full compatibility with the Hugging Face training ecosystem. `ModelConfig` is a separate dataclass that encapsulates model loading and PEFT configuration, allowing clean separation between training hyperparameters and model initialization parameters.

---

## Configuration Class Hierarchy

All TRL trainer configurations extend `_BaseConfig` from `trl/trainer/base_config.py`, which itself extends `transformers.TrainingArguments`. This inheritance ensures that all transformers training arguments (learning rate, batch size, gradient accumulation, etc.) are available in TRL configs. `ModelConfig` is independent and does not inherit from `TrainingArguments`.

**Configuration class inheritance hierarchy bridging natural language concepts to code entities**

```mermaid
classDiagram
    class TrainingArguments {
        <<transformers>>
        +learning_rate: 5e-5
        +per_device_train_batch_size: 8
        +gradient_accumulation_steps: 1
        +logging_steps: 500
        +gradient_checkpointing: False
        +bf16: False
    }
    class "_BaseConfig" {
        <<trl/trainer/base_config.py>>
        +logging_steps: 10
        +gradient_checkpointing: True
        +bf16: True if not fp16
        +use_liger_kernel: False
        +__post_init__()
    }
    class "SFTConfig" {
        <<trl/trainer/sft_config.py>>
        +model_init_kwargs: dict
        +max_length: 1024
        +packing: False
        +completion_only_loss: None
        +assistant_only_loss: False
        +loss_type: "nll"
    }
    class "DPOConfig" {
        <<trl/trainer/dpo_config.py>>
        +model_init_kwargs: dict
        +beta: 0.1
        +loss_type: "sigmoid"
        +precompute_ref_log_probs: False
    }
    class "RewardConfig" {
        <<trl/trainer/reward_config.py>>
        +learning_rate: 1e-4
        +model_init_kwargs: dict
        +center_rewards_coefficient: None
        +disable_dropout: True
    }
    class "GRPOConfig" {
        <<trl/trainer/grpo_config.py>>
        +num_generations: 8
        +max_completion_length: 512
        +temperature: 1.0
    }
    class "RLOOConfig" {
        <<trl/trainer/rloo_config.py>>
        +num_generations: 2
        +max_completion_length: 512
    }
    class "KTOConfig" {
        <<trl/trainer/kto_config.py>>
        +beta: 0.1
        +desirable_weight: 1.0
        +undesirable_weight: 1.0
    }
    class "ModelConfig" {
        <<trl/trainer/model_config.py>>
        +model_name_or_path: str
        +dtype: "float32"
        +use_peft: False
        +lora_r: 16
        +lora_alpha: 32
        +load_in_4bit: False
        +load_in_8bit: False
    }

    TrainingArguments <|-- "_BaseConfig"
    "_BaseConfig" <|-- "SFTConfig"
    "_BaseConfig" <|-- "DPOConfig"
    "_BaseConfig" <|-- "RewardConfig"
    "_BaseConfig" <|-- "GRPOConfig"
    "_BaseConfig" <|-- "RLOOConfig"
    "_BaseConfig" <|-- "KTOConfig"
```

Sources: [trl/trainer/base_config.py:21](), [trl/trainer/sft_config.py:23](), [trl/trainer/dpo_config.py:23](), [trl/trainer/reward_config.py:23](), [trl/trainer/grpo_config.py:23](), [trl/trainer/rloo_config.py:23](), [trl/trainer/kto_config.py:22](), [trl/trainer/model_config.py:19]()

---

## `_BaseConfig` Class

`_BaseConfig` is a subclass of `transformers.TrainingArguments` defined in `trl/trainer/base_config.py` that serves as the parent class for all TRL trainer configurations [trl/trainer/base_config.py:21-23](). It provides three primary functions:

1. **Default Override Mechanism**: Changes default values of `TrainingArguments` parameters to TRL-preferred defaults, such as setting `logging_steps=10` [trl/trainer/base_config.py:55-60](), `gradient_checkpointing=True` [trl/trainer/base_config.py:61-66](), and `bf16=True` if `fp16` is not explicitly set [trl/trainer/base_config.py:67-74]().
2. **Compatibility Patching**: Overrides fields like `use_liger_kernel` [trl/trainer/base_config.py:91-98]() and `torch_empty_cache_steps` [trl/trainer/base_config.py:100-105]() to escape `%` characters in help strings, which would otherwise trigger `TypeError` exceptions during `argparse` rendering in older `transformers` versions [trl/trainer/base_config.py:87-89]().
3. **Initialization Logic**: Its `__post_init__` method resolves the `bf16` default based on `fp16` status before delegating to `super().__post_init__()` [trl/trainer/base_config.py:107-110]().

Sources: [trl/trainer/base_config.py:21-110]()

---

## `ModelConfig` Dataclass

`ModelConfig` is an independent `@dataclass` defined in `trl/trainer/model_config.py` that encapsulates all model loading and PEFT configuration parameters [trl/trainer/model_config.py:20-81](). It provides a clean separation between model initialization and training hyperparameters.

**ModelConfig parameter organization**

| Parameter Group | Parameters | Default Values | Purpose |
|---|---|---|---|
| **Model Identity** | `model_name_or_path`<br>`model_revision` | `None`<br>`"main"` | Hub model ID or local directory path [trl/trainer/model_config.py:83-90]() |
| **Dtype & Attention** | `dtype`<br>`attn_implementation` | `"float32"`<br>`None` | Precision override [trl/trainer/model_config.py:91-97]() and Attention implementation (e.g., `flash_attention_2`) [trl/trainer/model_config.py:98-104]() |
| **LoRA / PEFT** | `use_peft`<br>`lora_r`<br>`lora_alpha`<br>`lora_target_modules` | `False`<br>`16`<br>`32`<br>`None` | Enable PEFT and configure rank, alpha, and target modules [trl/trainer/model_config.py:105-124]() |
| **Quantization** | `load_in_8bit`<br>`load_in_4bit`<br>`bnb_4bit_quant_type` | `False`<br>`False`<br>`"nf4"` | BitsAndBytes quantization settings [trl/trainer/model_config.py:71-76]() |

Sources: [trl/trainer/model_config.py:19-183]()

### Usage Pattern with HfArgumentParser

Training scripts typically parse `ModelConfig` alongside a trainer config using `transformers.HfArgumentParser`:

```python
from transformers import HfArgumentParser
from trl import SFTConfig, ModelConfig

parser = HfArgumentParser((SFTConfig, ModelConfig))
sft_config, model_config = parser.parse_args_into_dataclasses()
```

Sources: [trl/trainer/model_config.py:24-27]()

---

## Trainer Configuration Pattern

All trainer configs follow a consistent structural pattern, organizing parameters into logical groups and defining `_VALID_DICT_FIELDS` to support dictionary-typed arguments parsed via `HfArgumentParser`.

**Data flow and parsing structure for trainer configuration classes**

```mermaid
flowchart TD
    A["HfArgumentParser.parse_args_into_dataclasses()"] --> B["ModelConfig (trl/trainer/model_config.py)"]
    A --> C["TrainerConfig subclass (e.g., SFTConfig, DPOConfig, GRPOConfig)"]
    C --> D["_BaseConfig (trl/trainer/base_config.py)"]
    D --> E["TrainingArguments (transformers)"]
    C --> F["_VALID_DICT_FIELDS checking (e.g., model_init_kwargs)"]
    C --> G["__post_init__() validation logic"]

    subgraph "Code Entity Space"
        B
        C
        D
        E
        F
        G
    end
```

Sources: [trl/trainer/base_config.py:21-110](), [trl/trainer/sft_config.py:23](), [trl/trainer/dpo_config.py:23](), [trl/trainer/grpo_config.py:23](), [trl/trainer/model_config.py:20]()

### `_VALID_DICT_FIELDS` Class Variable

Trainer configs use the `_VALID_DICT_FIELDS` class variable to identify which parameters are dictionary-typed. This enables `HfArgumentParser` to correctly parse JSON strings from the CLI into Python dictionaries.

- **`SFTConfig`**: Includes `model_init_kwargs`, `dataset_kwargs` [trl/trainer/sft_config.py:115]().
- **`DPOConfig`**: Includes `model_init_kwargs`, `ref_model_init_kwargs` [trl/trainer/dpo_config.py:126]().
- **`RewardConfig`**: Includes `model_init_kwargs` [trl/trainer/reward_config.py:95]().
- **`GRPOConfig`**: Includes `model_init_kwargs` [trl/trainer/grpo_config.py:18]().

Sources: [trl/trainer/sft_config.py:115](), [trl/trainer/dpo_config.py:126](), [trl/trainer/reward_config.py:95](), [trl/trainer/grpo_config.py:18-23]()

### Default Value Overrides

Each trainer config overrides specific `TrainingArguments` or `_BaseConfig` defaults to better match the requirements of its specific training algorithm.

| Trainer Config | Parameter | Override Value | Original Default |
|---|---|---|---|
| `SFTConfig` | `learning_rate` | `2e-5` [trl/trainer/sft_config.py:118-121]() | `5e-5` |
| `RewardConfig` | `learning_rate` | `1e-4` [trl/trainer/reward_config.py:98-101]() | `5e-5` |
| `DPOConfig` | `learning_rate` | `1e-6` [trl/trainer/dpo_config.py:129-132]() | `5e-5` |
| `KTOConfig` | `learning_rate` | `1e-6` [trl/trainer/kto_config.py:117-120]() | `5e-5` |

Sources: [trl/trainer/sft_config.py:118-121](), [trl/trainer/reward_config.py:98-101](), [trl/trainer/dpo_config.py:129-132](), [trl/trainer/kto_config.py:117-120]()

---

## Configuration Validation in `__post_init__`

Trainer configs implement `__post_init__()` to perform cross-parameter validation and state setup. For instance, `_BaseConfig` ensures that `bf16` defaults correctly based on `fp16` settings before delegating to `super().__post_init__()` [trl/trainer/base_config.py:107-110](). Similarly, individual trainer configs validate algorithm-specific constraints such as matching batch divisors for `num_generations` in `GRPOConfig` and `RLOOConfig`, or ensuring mutually exclusive generation batch parameters [trl/trainer/grpo_config.py:64-66](), [trl/trainer/rloo_config.py:60-62]().

Sources: [trl/trainer/base_config.py:107-110](), [trl/trainer/grpo_config.py:64-66](), [trl/trainer/rloo_config.py:60-62]()

---

# Page: Training Callbacks

# Training Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/bema_for_reference_model.md](docs/source/bema_for_reference_model.md)
- [docs/source/callbacks.md](docs/source/callbacks.md)
- [docs/source/data_utils.md](docs/source/data_utils.md)
- [docs/source/experimental_overview.md](docs/source/experimental_overview.md)
- [docs/source/merge_model_callback.md](docs/source/merge_model_callback.md)
- [tests/test_callbacks.py](tests/test_callbacks.py)
- [tests/test_rich_progress_callback.py](tests/test_rich_progress_callback.py)
- [trl/experimental/merge_model_callback.py](trl/experimental/merge_model_callback.py)
- [trl/trainer/callbacks.py](trl/trainer/callbacks.py)

</details>



Training callbacks in TRL provide hooks into the training loop to enable custom behavior at specific points during training. TRL includes several built-in callbacks for common tasks like reference model synchronization, logging completions, progress visualization, W&B Weave tracing, and model merging. All TRL callbacks extend `transformers.TrainerCallback` and are fully compatible with the Hugging Face Transformers training infrastructure.

## Overview

The callback system allows developers to inject logic into the training lifecycle without modifying core trainer classes.

```mermaid
graph TB
    subgraph "TrainerInitialization"
        User["UserCode"]
        TrainerInit["Trainer / DPOTrainer / GRPOTrainer"]
    end
    
    subgraph "CallbackSystem"
        BaseCallback["transformers.TrainerCallback"]
        TRLCallbacks["TRL Callbacks"]
        BEMACallback["BEMACallback"]
        SyncRefModelCallback["SyncRefModelCallback"]
        LogCompletionsCallback["LogCompletionsCallback"]
        RichProgressCallback["RichProgressCallback"]
        WeaveCallback["WeaveCallback"]
        MergeModelCallback["MergeModelCallback"]
    end
    
    subgraph "TrainingLoopHooks"
        OnInit["on_init_end"]
        OnStep["on_step_end"]
        OnLog["on_log"]
        OnEval["on_evaluate"]
        OnSave["on_save"]
        OnTrain["on_train_begin / on_train_end"]
    end
    
    User -->|"passes callbacks"| TrainerInit
    TrainerInit -->|"registers"| TRLCallbacks
    BaseCallback -->|"extends"| TRLCallbacks
    
    TRLCallbacks --> BEMACallback
    TRLCallbacks --> SyncRefModelCallback
    TRLCallbacks --> LogCompletionsCallback
    TRLCallbacks --> RichProgressCallback
    TRLCallbacks --> WeaveCallback
    TRLCallbacks --> MergeModelCallback
    
    TRLCallbacks -.->|"called at"| OnInit
    TRLCallbacks -.->|"called at"| OnStep
    TRLCallbacks -.->|"called at"| OnLog
    TRLCallbacks -.->|"called at"| OnEval
    TRLCallbacks -.->|"called at"| OnSave
    TRLCallbacks -.->|"called at"| OnTrain
```

Sources: [trl/trainer/callbacks.py:116-156](), [trl/experimental/merge_model_callback.py:20-30]()

## Available Callbacks

TRL provides several built-in callbacks, each serving a specific purpose in the training workflow.

| Callback | Primary Use Case | Key Configuration |
|----------|------------------|-------------------|
| `SyncRefModelCallback` | Reference model synchronization (TR-DPO) | `ref_model_sync_steps`, `ref_model_mixup_alpha` |
| `BEMACallback` | Bootstrapped Exponential Moving Average for reference models | `update_freq`, `ema_alpha` |
| `LogCompletionsCallback` | Log generated completions during training/evaluation | `num_prompts`, `generation_config` |
| `RichProgressCallback` | Enhanced progress bars with rich formatting | None |
| `WeaveCallback` | Weights & Biases Weave integration for tracing | W&B configuration |
| `MergeModelCallback` | Merge base and policy/target models using `mergekit` | `MergeConfig`, merge methods (`linear`, `ties`, etc.) |

Sources: [trl/trainer/callbacks.py:116-182](), [trl/experimental/merge_model_callback.py:48-112]()

### SyncRefModelCallback

The `SyncRefModelCallback` implements the TR-DPO (Trust Region DPO) reference model synchronization strategy, which periodically updates the reference model to be a linear mixture of the current policy model and the existing reference model [trl/trainer/callbacks.py:116-156]().

```mermaid
graph LR
    subgraph "TrainingLoop"
        Step1["TrainingStep_t"]
        Step2["TrainingStep_t+1"]
        Step3["TrainingStep_t+tau"]
    end
    
    subgraph "ModelStates"
        Policy["PolicyModel_theta"]
        RefModel["ReferenceModel_ref"]
    end
    
    subgraph "SyncRefModelCallback"
        CheckStep["Check global_step % ref_model_sync_steps == 0"]
        Mixup["ref_param = (1 - alpha) * ref_param + alpha * policy_param"]
    end
    
    Step1 --> Policy
    Step2 --> Policy
    Step3 --> CheckStep
    CheckStep -->|"Yes"| Mixup
    Mixup --> RefModel
    RefModel -.->|"Provides reference logits"| Policy
```

**Implementation Details**:
- Uses `SyncRefModelCallback.sync_target_model` to perform parameter updates [trl/trainer/callbacks.py:135-147]().
- Fully supports DeepSpeed ZeRO-3 by leveraging `deepspeed.zero.GatheredParameters` to securely gather parameters across ranks before updating [trl/trainer/callbacks.py:136-146]().
- Intercepts `on_step_end` to verify step intervals and execute synchronization [trl/trainer/callbacks.py:148-155]().

Sources: [trl/trainer/callbacks.py:116-156]()

### BEMACallback

`BEMACallback` implements Bootstrapped Exponential Moving Average for reference models, maintaining a running EMA copy of the training model weights [tests/test_callbacks.py:121-161]().

**Key Features**:
- **Weight Updates**: Parameters are updated using exponential smoothing weights.
- **Frequency Control**: Configured via update frequency parameters.
- **Persistence**: Automatically serializes and saves the resulting model checkpoint upon training completion [tests/test_callbacks.py:138-155]().

Sources: [trl/trainer/callbacks.py:284-353](), [tests/test_callbacks.py:121-161]()

### LogCompletionsCallback

`LogCompletionsCallback` generates and logs model completions during evaluation, facilitating qualitative inspection of model outputs [trl/trainer/callbacks.py:64-113]().

**Data Flow**:
1. During `on_evaluate`, a designated subset of prompts is retrieved [trl/trainer/callbacks.py:64-72]().
2. The internal helper function `_generate_completions` wraps the model generation process, unwrapping distributed containers safely via `unwrap_model_for_generation` [trl/trainer/callbacks.py:98-113]().
3. Prompts are stripped from generated sequences to isolate completions [trl/trainer/callbacks.py:108-112]().
4. Results are logged to supported telemetry and experiment trackers (such as Weights & Biases or Comet) [trl/trainer/callbacks.py:38-51]().

Sources: [trl/trainer/callbacks.py:64-113](), [tests/test_callbacks.py:27-120]()

### RichProgressCallback

`RichProgressCallback` replaces standard progress bars with `rich`-based visual dashboards [trl/trainer/callbacks.py:157-182]().

**Features**:
- Provides dual progress bars for training and evaluation tasks [trl/trainer/callbacks.py:179-180]().
- Includes a live status console for active metrics and state updates [trl/trainer/callbacks.py:181-182]().

Sources: [trl/trainer/callbacks.py:157-182](), [tests/test_rich_progress_callback.py:35-64]()

### WeaveCallback

`WeaveCallback` integrates Weights & Biases Weave into the trainer, capturing input/output traces and evaluation metrics during training steps [trl/trainer/callbacks.py:54-58]().

Sources: [trl/trainer/callbacks.py:54-58]()

### MergeModelCallback

Available under the experimental namespace (`trl.experimental`), `MergeModelCallback` integrates `mergekit` to merge model weights (using methods such as `linear`, `ties`, `dare_ties`, or `slerp`) upon completion of training [trl/experimental/merge_model_callback.py:26-112]().

**Key Components**:
- `MergeConfig`: Configures merging parameters, weights, densities, and target data types [trl/experimental/merge_model_callback.py:48-112]().
- `MergeModelCallback`: Executes the merge operation during the training callback lifecycle hooks.

Sources: [trl/experimental/merge_model_callback.py:26-112]()

## Implementing Custom Callbacks

Custom callbacks extend `transformers.TrainerCallback` and hook into standard training lifecycle methods.

```mermaid
graph TB
    subgraph "CallbackLifecycle"
        Init["on_init_end"]
        TrainBegin["on_train_begin"]
        EpochBegin["on_epoch_begin"]
        StepBegin["on_step_begin"]
        StepEnd["on_step_end"]
        Log["on_log"]
        Evaluate["on_evaluate"]
        Save["on_save"]
        EpochEnd["on_epoch_end"]
        TrainEnd["on_train_end"]
    end
    
    Init --> TrainBegin
    TrainBegin --> EpochBegin
    EpochBegin --> StepBegin
    StepBegin --> StepEnd
    StepEnd -->|"should_log"| Log
    StepEnd -->|"should_evaluate"| Evaluate
    StepEnd -->|"should_save"| Save
    StepEnd -->|"next step"| StepBegin
    StepEnd -->|"epoch complete"| EpochEnd
    EpochEnd -->|"more epochs"| EpochBegin
    EpochEnd -->|"complete"| TrainEnd
```

### Custom Callback Pattern Example

```python
from transformers import TrainerCallback, TrainerState, TrainerControl

class MyCustomCallback(TrainerCallback):
    def on_step_end(self, args, state, control, **kwargs):
        if state.global_step % 100 == 0:
            model = kwargs.get("model")
            # Custom step-end logic here
        return control
```

Sources: [trl/trainer/callbacks.py:148-155]()

---

# Page: Chat Templates and Dataset Formatting

# Chat Templates and Dataset Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/chat_templates_check.yml](.github/workflows/chat_templates_check.yml)
- [.github/workflows/quality.yml](.github/workflows/quality.yml)
- [docs/source/chat_templates.md](docs/source/chat_templates.md)
- [scripts/check_chat_templates.py](scripts/check_chat_templates.py)
- [tests/test_chat_template_utils.py](tests/test_chat_template_utils.py)
- [trl/chat_template_utils.py](trl/chat_template_utils.py)
- [trl/chat_templates/README.md](trl/chat_templates/README.md)
- [trl/chat_templates/mistral_large_4.jinja](trl/chat_templates/mistral_large_4.jinja)
- [trl/chat_templates/mistral_large_4_training.jinja](trl/chat_templates/mistral_large_4_training.jinja)
- [trl/chat_templates/qwen3_5_nothink.jinja](trl/chat_templates/qwen3_5_nothink.jinja)
- [trl/chat_templates/qwen3_5_nothink_training.jinja](trl/chat_templates/qwen3_5_nothink_training.jinja)
- [trl/chat_templates/qwen3_5_think.jinja](trl/chat_templates/qwen3_5_think.jinja)
- [trl/chat_templates/qwen3_5_think_training.jinja](trl/chat_templates/qwen3_5_think_training.jinja)
- [trl/chat_templates/qwen3_6_training.jinja](trl/chat_templates/qwen3_6_training.jinja)
- [trl/chat_templates/qwen3_training.jinja](trl/chat_templates/qwen3_training.jinja)

</details>



This page covers TRL's infrastructure for managing chat templates, asset libraries under `trl/chat_templates/`, template cloning utilities, prefix preservation checks, training chat templates, structured response parsing, and dataset format detection.

## Overview of Chat Templates in TRL

A chat template is a Jinja2 snippet that formats a list of message dictionaries into the specific string format a model was trained on [docs/source/chat_templates.md:3](). While most models ship with a template, TRL provides utilities to adapt these templates for specialized post-training tasks.

### Key Training Requirements
1.  **Assistant-Only Loss (SFT):** Requires `{% generation %}` and `{% endgeneration %}` markers around assistant outputs so that the trainer can compute loss only on the model's responses [trl/chat_templates/README.md:10-11]().
2.  **Prefix Preservation (GRPO):** Essential for the tool-call loop. Appending a new message (like a tool response) must not change the rendering of earlier messages in the sequence [trl/chat_templates/README.md:8-9]().

Sources: [trl/chat_templates/README.md:1-15](), [docs/source/chat_templates.md:1-20]()

---

## Chat Template Utilities

**File:** `trl/chat_template_utils.py`

### `clone_chat_template`
This function allows transferring a chat template from a source tokenizer (e.g., a well-configured instruct model) to a target model/tokenizer pair (e.g., a base model being fine-tuned) [trl/chat_template_utils.py:54-98]().

**Implementation Details:**
- **Token Synchronization:** Copies the template and ensures all special tokens are added to the target tokenizer [trl/chat_template_utils.py:103-116]().
- **Embedding Resizing:** Resizes the model's token embeddings to match the new vocabulary size, optionally rounding up to a multiple of a specified value (`resize_to_multiple_of`, default 64) [trl/chat_template_utils.py:118-125]().
- **Dummy Tokens:** If the embedding matrix size exceeds the vocabulary after padding, dummy tokens (`<extra_id_N>`) are added to the tokenizer to ensure vocabulary size matches embedding dimensions [trl/chat_template_utils.py:127-136]().

### Template Analysis and Patching
- **`has_generation_markers`**: Checks whether the chat template defines `{% generation %}` or whitespace-trim variants [trl/chat_template_utils.py:43-51]().
- **`is_chat_template_prefix_preserving`**: Tests if a template is safe for multi-turn RL.
- **`get_training_chat_template`**: Automatically selects a patched version of a known template that includes training markers and fixes prefix-preservation issues [trl/chat_templates/README.md:5-7]().

Template Logic Flow:

```mermaid
graph TD
    InputTokenizer["InputTokenizer"] --> IsPrefixPreserving["is_chat_template_prefix_preserving"]
    IsPrefixPreserving -- "False" --> GetTrainingTemplate["get_training_chat_template"]
    GetTrainingTemplate --> MatchTemplates["MatchAgainstTrlChatTemplates"]
    MatchTemplates --> ReturnPatched["ReturnPatchedTemplate"]
    ReturnPatched --> ApplyGeneration["ApplyGenerationMarkers"]
    ReturnPatched --> RemoveConditional["RemoveConditionalThinkingBlocks"]
```
Sources: [trl/chat_template_utils.py:43-142](), [trl/chat_templates/README.md:1-15]()

---

## The `trl/chat_templates/` Asset Library and Drift Detection

TRL stores reference copies of original model templates under `trl/chat_templates/` to enable identity comparison and training template swapping [trl/chat_templates/README.md:3-7](). 

### Asset Organization
- **Original Templates:** Stored for exact identity comparison (e.g., `cohere.jinja`, `deepseekv3.jinja`, `gemma3.jinja`, `qwen3.jinja`, `mistral_large_4.jinja`) [trl/chat_templates/README.md:16-110]().
- **Training Patches:** Stored with a `_training.jinja` suffix or version suffixes (e.g., `_v2`, `_v3`) to handle assistant-only loss masking and prefix preservation [trl/chat_templates/README.md:12-27]().

### Drift Detection (`check_chat_templates.py`)
A weekly CI job (`.github/workflows/chat_templates_check.yml`) runs `scripts/check_chat_templates.py`, which validates that the reference Hub repositories in `REPOS` ship chat templates matching those stored locally in `trl/chat_templates/` [scripts/check_chat_templates.py:16-108](), [.github/workflows/chat_templates_check.yml:4-5]().

Sources: [trl/chat_templates/README.md:1-110](), [scripts/check_chat_templates.py:1-112](), [.github/workflows/chat_templates_check.yml:1-51]()

---

## Dataset Format Detection and Mapping

TRL uses internal logic to determine if a dataset is in a conversational format (list of messages) or a standard format (prompt/completion strings).

### Conversational vs. Standard
- **Conversational:** Data contains a column (such as `messages`) where each entry is a list of dictionaries with `role` and `content` keys.
- **Standard:** Data contains explicit string columns like `prompt` and `completion` (or preference columns like `chosen` and `rejected`).

Natural Language to Code Mapping (Dataset Formats):

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserConversationMessages["UserConversationMessages"]
        AssistantResponseText["AssistantResponseText"]
        PreferredHumanPreference["PreferredHumanPreference"]
        RejectedHumanPreference["RejectedHumanPreference"]
    end

    subgraph "Code Entity Space (trl/trainer/utils.py)"
        FormatMapping["FORMAT_MAPPING"]
        MessagesColumn["messagesColumn"]
        PromptCompletionColumns["promptCompletionColumns"]
        ChosenRejectedColumns["chosenRejectedColumns"]
    end

    UserConversationMessages --> MessagesColumn
    AssistantResponseText --> MessagesColumn
    PreferredHumanPreference --> ChosenRejectedColumns
    RejectedHumanPreference --> ChosenRejectedColumns
    MessagesColumn --> FormatMapping
    PromptCompletionColumns --> FormatMapping
    ChosenRejectedColumns --> FormatMapping
```
Sources: [trl/chat_template_utils.py:1-1455](), [tests/test_chat_template_utils.py:1-167]()

---

## Structured Response Parsing and Tool Calling

For models that support tool calling or reasoning blocks (`<think>`), TRL provides utilities to parse generated tokens into structured data.

### Response Schema and Parsing Helpers
- **`add_response_schema`**: Attaches schema specifications to tokenizers [tests/test_chat_template_utils.py:30]() to parse structured tool calls and reasoning segments.
- **`parse_response`**: Parses generated response strings or token sequences into structured outputs containing reasoning content, content text, and tool calls [trl/chat_template_utils.py:47]() (gated on transformers release requirements such as `_SUPPORTS_RESPONSE_TEMPLATE` and `_SUPPORTS_PARSE_RESPONSE_TOOLS`) [trl/chat_template_utils.py:32-40]().

Natural Language to Code Mapping (Response Parsing):

```mermaid
graph LR
    subgraph "Natural Language Space"
        ModelReasoningThought["ModelReasoningThought"]
        ModelFinalResponse["ModelFinalResponse"]
        ModelToolFunctionCall["ModelToolFunctionCall"]
    end

    subgraph "Code Entity Space (trl/chat_template_utils.py)"
        ParseResponse["parse_response"]
        ReasoningContent["reasoning_content"]
        Content["content"]
        ToolCalls["tool_calls"]
        AddResponseSchema["add_response_schema"]
    end

    ModelReasoningThought --> ReasoningContent
    ModelFinalResponse --> Content
    ModelToolFunctionCall --> ToolCalls
    ReasoningContent --> ParseResponse
    Content --> ParseResponse
    ToolCalls --> ParseResponse
    AddResponseSchema --> ParseResponse
```
Sources: [trl/chat_template_utils.py:32-50](), [tests/test_chat_template_utils.py:26-50]()

---

# Page: Base Trainer and Telemetry

# Base Trainer and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [trl/extras/profiling.py](trl/extras/profiling.py)
- [trl/templates/lm_model_card.md](trl/templates/lm_model_card.md)
- [trl/templates/rm_model_card.md](trl/templates/rm_model_card.md)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)

</details>



This page documents `_BaseTrainer`, the foundational base class shared by all training algorithms within the TRL library. It details the common initialization lifecycle, the privacy-preserving telemetry dispatch mechanism, and the automated model card generation system driven by templates in `trl/templates/`.

---

## 1. Core Architecture and Trainer Lifecycle

All concrete algorithm trainers in TRL (`SFTTrainer`, `DPOTrainer`, `GRPOTrainer`, `RLOOTrainer`, `RewardTrainer`, etc.) inherit from `_BaseTrainer`, which itself extends `transformers.Trainer` [trl/trainer/base_trainer.py:63](). 

The class defines shared class attributes that dictate algorithm metadata, tagging, and template selection [trl/trainer/base_trainer.py:67-70]:
- `_tag_names`: List of model card tags associated with the trainer.
- `_name`: Human-readable name of the trainer algorithm (e.g., `"Base"`).
- `_paper`: Metadata dictionary pointing to the core research paper.
- `_template_file`: Path to the default model card template.

During instantiation (`__init__`), `_BaseTrainer` delegates to `super().__init__`, performs transformers version validation for gradient accumulation loss-scaling compatibility, and triggers telemetry dispatch [trl/trainer/base_trainer.py:72-80].

```mermaid
graph TD
    UserScript["User Script / CLI Entrypoint"] -->|Instantiates| ConcreteTrainer["Concrete Trainer (e.g. GRPOTrainer)"]
    ConcreteTrainer -->|Inherits from| BaseTrainer["_BaseTrainer (trl/trainer/base_trainer.py:63)"]
    BaseTrainer -->|Extends| TransformersTrainer["transformers.Trainer"]
    BaseTrainer -->|Executes| InitLifecycle["__init__ (trl/trainer/base_trainer.py:72-80)"]
    InitLifecycle -->|Checks Version| VersionCheck["Version(transformers.__version__) < 5.19.0"]
    InitLifecycle -->|Dispatches| Telemetry["_send_telemetry() (trl/trainer/base_trainer.py:81-143)"]
```
*Figure 1: Trainer Lifecycle Initialization and Version Compatibility bridging runtime execution to `_BaseTrainer` code entities.*

Sources: `trl/trainer/base_trainer.py:63-80`

---

## 2. Telemetry Dispatch System

To understand library usage patterns while preserving user privacy, `_BaseTrainer` implements a secure telemetry dispatch mechanism via `_send_telemetry()` [trl/trainer/base_trainer.py:81-143]. 

### Privacy Guarantees and Filtering Rules
1. **Process Isolation**: Telemetry is dispatched exclusively from the main process (`self.accelerator.is_main_process`) and is disabled during automated continuous integration (`CI` environment variable check) [trl/trainer/base_trainer.py:84-85]. Environment variables such as `HF_HUB_DISABLE_TELEMETRY=1` and `HF_HUB_OFFLINE=1` are natively respected by `huggingface_hub.utils.send_telemetry` [trl/trainer/base_trainer.py:22, 83].
2. **Allowlist Validation for Class Names**: To prevent leaking internal, unreleased, or private subclass names, trainer class names are strictly checked against an explicit allowlist `_TELEMETRY_TRAINERS` [trl/trainer/base_trainer.py:34-60]. Any unregistered class is reported generically as `"other"` [trl/trainer/base_trainer.py:114-116].
3. **Model Architecture Scrubbing**: Model architectures are validated against transformers' `CONFIG_MAPPING` [trl/trainer/base_trainer.py:128-129]. Unrecognized custom architectures fall back to `"other"`.
4. **World Size Bucketing**: Cluster sizes are bucketed (`"1"`, `"2-8"`, `"9-64"`, `"65+"`) to prevent exact cluster fingerprinting [trl/trainer/base_trainer.py:107-109].
5. **Dataset Source Abstraction**: The dataset origin is categorized strictly by inspection of backing cache files into `"memory"`, `"hub"`, or `"files"`, without exposing dataset contents or private names [trl/trainer/base_trainer.py:118-127].

```mermaid
graph TD
    TelemetryTrigger["_send_telemetry() (trl/trainer/base_trainer.py:81)"] -->|Checks| MainProcess["self.accelerator.is_main_process & not CI (trl/trainer/base_trainer.py:84)"]
    MainProcess -->|Gathers Environment| EnvInspect["Detect Distributed Backend, GPU, World Size Buckets (trl/trainer/base_trainer.py:86-109)"]
    EnvInspect -->|Validates Class Name| ClassCheck["cls.__name__ in _TELEMETRY_TRAINERS (trl/trainer/base_trainer.py:113-116)"]
    EnvInspect -->|Validates Model Architecture| ArchCheck["model_type in CONFIG_MAPPING (trl/trainer/base_trainer.py:128-129)"]
    EnvInspect -->|Classifies Dataset Source| DataCheck["Inspect train_dataset.cache_files (trl/trainer/base_trainer.py:120-127)"]
    ClassCheck -->|Dispatches Payload| HuggingFaceHub["huggingface_hub.utils.send_telemetry (trl/trainer/base_trainer.py:130-143)"]
    ArchCheck --> HuggingFaceHub
    DataCheck --> HuggingFaceHub
```
*Figure 2: Telemetry Data Collection and Dispatch Pipeline mapping environment inspection and allowlist validation logic.*

Sources: `trl/trainer/base_trainer.py:22-143`

---

## 3. Automated Model Card Generation

`_BaseTrainer` provides `create_model_card()` to generate structured model documentation upon training completion [trl/trainer/base_trainer.py:145-172]. Operating exclusively on the main process [trl/trainer/base_trainer.py:162-163], it extracts configuration metadata [trl/trainer/base_trainer.py:165-170], normalizes model tags, and compiles Jinja2-based markdown templates located in `trl/templates/`.

Available built-in templates include:
- `trl/templates/lm_model_card.md`: Standard language model and generative model documentation template [trl/templates/lm_model_card.md:1-56].
- `trl/templates/rm_model_card.md`: Reward model documentation template featuring scoring pipeline quickstarts [trl/templates/rm_model_card.md:1-56].

The generated model card incorporates:
- Quickstart inference snippets using `transformers.pipeline` [trl/templates/lm_model_card.md:10-19, trl/templates/rm_model_card.md:10-20].
- Experiment tracking badges (Weights & Biases, Trackio, Comet) [trl/templates/lm_model_card.md:23-25, trl/templates/rm_model_card.md:23-25].
- Framework version blocks (`trl`, `transformers`, `torch`, `datasets`, `tokenizers`) [trl/templates/lm_model_card.md:29-35, trl/templates/rm_model_card.md:29-35].
- Algorithm-specific citations and standard TRL software citations [trl/templates/lm_model_card.md:37-55, trl/templates/rm_model_card.md:37-55].

Sources: `trl/trainer/base_trainer.py:145-172`, `trl/templates/lm_model_card.md:1-56`, `trl/templates/rm_model_card.md:1-56`

---

# Page: Supervised Fine-Tuning (SFT)

# Supervised Fine-Tuning (SFT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)

</details>



This page provides a high-level overview of the Supervised Fine-Tuning (SFT) system in TRL, centered around the [`SFTTrainer`][trl/trainer/sft_trainer.py:511-791]() class and [`SFTConfig`][trl/trainer/sft_config.py:23-246]() for training language models and vision-language models on supervised instruction datasets. 

As a parent page, this document summarizes initialization, dataset expectations, core loss functions, and advanced optimization features, while directing you to child pages for granular technical details:
- For comprehensive parameter lists, packing strategies (`bfd`, `bfd_split`, `wrapped`), padding-free mode, loss masks, and dataset format handling, see [SFT Configuration and Dataset Formats](#3.1).
- For CLI commands, example scripts (`sft.py`, `sft_qlora`, etc.), YAML configurations, and notebooks, see [SFT Examples and Scripts](#3.2).

## Architecture and Code Entity Mapping

The SFT training workflow bridges user-facing configuration and datasets with core execution entities inside the codebase, orchestrating model wrapping, dataset tokenization, and customized loss computation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        NC1["Trainer Initialization"]
        NC2["Dataset Processing & Collation"]
        NC3["Loss Functions"]
    end

    subgraph "Code Entity Space"
        CE1["SFTTrainer.__init__<br/>(trl/trainer/sft_trainer.py:609)"]
        CE2["_prepare_dataset<br/>(trl/trainer/sft_trainer.py:872)"]
        CE3["DataCollatorForLanguageModeling<br/>(trl/trainer/sft_trainer.py:89)"]
        CE4["DataCollatorForVisionLanguageModeling<br/>(trl/trainer/sft_trainer.py:259)"]
        CE5["dft_loss<br/>(trl/trainer/sft_trainer.py:494)"]
        CE6["SFTConfig<br/>(trl/trainer/sft_config.py:23)"]
    end

    NC1 --> CE1
    NC1 --> CE6
    NC2 --> CE2
    NC2 --> CE3
    NC2 --> CE4
    NC3 --> CE5
```

Sources: [trl/trainer/sft_trainer.py:89-791](), [trl/trainer/sft_config.py:23-246]()

## Trainer Initialization and Model Setup

The [`SFTTrainer`][trl/trainer/sft_trainer.py:511-791]() initializes by validating training arguments via [`SFTConfig`][trl/trainer/sft_config.py:23-246](), loading pretrained weights or instantiated models using `create_model_from_path` [trl/trainer/utils.py:1052-1089](), and configuring processing classes.

Depending on whether a tokenizer or a multimodal processor is supplied, the trainer sets internal flags like `_is_vlm` [trl/trainer/sft_trainer.py:672-675]() to branch between text-only data collators and vision-language model collators. PEFT configurations are also applied during initialization if specified [trl/trainer/sft_trainer.py:722-737]().

For detailed configuration parameters and initialization edge cases, see [SFT Configuration and Dataset Formats](#3.1).

Sources: [trl/trainer/sft_trainer.py:609-791](), [trl/trainer/sft_config.py:23-246](), [trl/trainer/utils.py:1052-1089]()

## Dataset Formats and Processing Pipeline

TRL supports flexible dataset structures, including standard text, conversational message lists, and explicit prompt-completion pairs [docs/source/sft_trainer.md:28-47](). Conversational datasets are automatically parsed and formatted using chat template utilities like `apply_chat_template` [trl/trainer/sft_trainer.py:907-910]().

During the pipeline stage executed by `_prepare_dataset` [trl/trainer/sft_trainer.py:872](), datasets undergo tokenization, length filtering, and optional packing or sequence alignment before being dispatched to data collators.

```mermaid
graph TB
    subgraph "Data Processing Flow"
        RawData["Raw Dataset<br/>(Dataset / IterableDataset)"]
        CheckConv["is_conversational check<br/>(trl/data_utils.py)"]
        ApplyTemplate["apply_chat_template<br/>(trl/trainer/sft_trainer.py:907)"]
        Tokenization["Tokenization & Packing<br/>(trl/trainer/sft_trainer.py:872)"]
        Collator["DataCollatorForLanguageModeling<br/>(trl/trainer/sft_trainer.py:89)"]
    end

    RawData --> CheckConv
    CheckConv -->|Conversational| ApplyTemplate
    CheckConv -->|Standard| Tokenization
    ApplyTemplate --> Tokenization
    Tokenization --> Collator
```

Sources: [trl/trainer/sft_trainer.py:89-256](), [trl/trainer/sft_trainer.py:872-962](), [trl/data_utils.py:1-100]()

## Loss Types: NLL and Dynamic Fine-Tuning (DFT)

By default, the trainer computes the standard negative log-likelihood (NLL) token-level cross-entropy loss with one-token label shifting [docs/source/sft_trainer.md:100-117](). 

Alternatively, TRL supports **Dynamic Fine-Tuning (DFT)**, which scales the cross-entropy loss using reward-rectified probabilities to improve out-of-distribution generalization [docs/source/sft_trainer.md:111-112](). DFT is implemented via `dft_loss` [trl/trainer/sft_trainer.py:494-508]() and can be activated by configuring `loss_type="dft"` in [`SFTConfig`][trl/trainer/sft_config.py:101-103]().

Sources: [trl/trainer/sft_trainer.py:494-508](), [trl/trainer/sft_config.py:101-103](), [docs/source/sft_trainer.md:100-117]()

## Advanced Features and Optimizations

The SFT module provides several powerful mechanisms to optimize memory efficiency and training stability:
- **Packing Strategies**: Best-Fit Decreasing (`bfd`), `bfd_split`, and `wrapped` modes pack multiple samples into fixed-length blocks up to `max_length` [docs/source/reducing_memory_usage.md:73-86]().
- **Padding-Free Mode**: Flattens sequence batches without padding, requiring sequence length metadata and cumulative sequence length tracking [trl/trainer/sft_trainer.py:89-161]().
- **Loss Masking**: `completion_only_loss` and `assistant_only_loss` restrict loss calculation to model generation turns, ignoring prompt or user tokens [trl/trainer/sft_config.py:91-100]().
- **VLM Support**: Multimodal input handling via specialized vision collators [trl/trainer/sft_trainer.py:259-492]().

For detailed breakdowns of these features and code examples, consult the child pages:
- [SFT Configuration and Dataset Formats](#3.1)
- [SFT Examples and Scripts](#3.2)

Sources: [trl/trainer/sft_trainer.py:89-492](), [trl/trainer/sft_config.py:23-246](), [docs/source/reducing_memory_usage.md:73-132]()

---

# Page: SFT Configuration and Dataset Formats

# SFT Configuration and Dataset Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_data_utils.py](tests/test_data_utils.py)
- [trl/data_utils.py](trl/data_utils.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)

</details>



Supervised Fine-Tuning (SFT) is the primary post-training phase where foundation models are adapted to instruction following, reasoning, or specific domains using labeled datasets. The `SFTTrainer` class in TRL manages this process through `SFTConfig`, supporting diverse data structures, advanced packing heuristics, loss masking strategies, and vision-language model integration.

---

## Purpose and Scope

This document details the configuration parameters of `SFTConfig`, dataset format detection and processing pipelines in `trl/data_utils.py`, sequence packing algorithms (`bfd`, `bfd_split`, `wrapped`), padding-free execution modes, and conditional loss calculation flags (`completion_only_loss`, `assistant_only_loss`).

Sources: [trl/trainer/sft_config.py:23-110](), [trl/data_utils.py:26-155]()

---

## SFT Configuration (`SFTConfig`)

The `SFTConfig` dataclass extends Hugging Face's `TrainingArguments` to incorporate SFT-specific hyperparameters governing dataset formatting, packing, padding-free execution, and loss formulation.

### Key Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `dataset_text_field` | `str` | `"text"` | Column name containing raw text for language modeling datasets. |
| `packing` | `bool` | `False` | Enables grouping multiple sequences into fixed-length blocks of `max_length`. |
| `packing_strategy` | `str` | `"bfd"` | Strategy for packing sequences: `"bfd"`, `"bfd_split"`, or `"wrapped"`. |
| `padding_free` | `bool` | `False` | Flattens batch sequences into a single continuous tensor to remove padding overhead (requires FlashAttention). |
| `completion_only_loss` | `bool` | `None` | Computes loss exclusively on completion tokens for prompt-completion datasets. |
| `assistant_only_loss` | `bool` | `False` | Computes loss exclusively on assistant turns in conversational datasets. |
| `loss_type` | `str` | `"nll"` | Loss objective formulation, supporting standard negative log-likelihood (`"nll"`) or dynamic fine-tuning (`"dft"`). |

Sources: [trl/trainer/sft_config.py:57-110]()

---

## Dataset Formats and Processing

`SFTTrainer` inspects input datasets to determine their structural format, routing them through specific preprocessing routines in `trl/data_utils.py`.

### 1. Language Modeling
Standard text corpora where the model predicts subsequent tokens across the entire sequence. The field specified by `dataset_text_field` is extracted directly.

### 2. Prompt-Completion
Entries containing explicit `prompt` and `completion` keys. When `completion_only_loss=True`, token masks are applied to exempt the prompt portion from loss backpropagation.

### 3. Conversational
Multi-turn conversation dictionaries containing a `"messages"` list with roles (`"system"`, `"user"`, `"assistant"`, `"tool"`). TRL formats these via template application functions [trl/data_utils.py:26-28]().
*   **Assistant Only Loss:** When `assistant_only_loss=True`, loss accumulation targets exclusively tokens emitted by the `"assistant"` role.

### Data Flow Diagram: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW_TEXT["Raw Text Dataset"]
        PROMPT_COMP["Prompt/Completion Pairs"]
        CONV_LIST["Conversational Messages List"]
    end

    subgraph "Code Entity Space"
        IS_CONV["trl/data_utils.py:is_conversational()"]
        APPLY_TEMPLATE["trl/data_utils.py:apply_chat_template()"]
        EXTRACT_PROMPT["trl/data_utils.py:extract_prompt()"]
        PACK_DS["trl/data_utils.py:pack_dataset()"]
    end

    RAW_TEXT --> IS_CONV
    PROMPT_COMP --> EXTRACT_PROMPT
    CONV_LIST --> IS_CONV
    IS_CONV -- "True" --> APPLY_TEMPLATE
    APPLY_TEMPLATE --> PACK_DS
    EXTRACT_PROMPT --> PACK_DS
    RAW_TEXT --> PACK_DS
```
Sources: [trl/data_utils.py:26-155](), [trl/trainer/sft_config.py:57-110]()

---

## Packing Strategies and Padding-Free Mode

Sequence packing concatenates multiple discrete text samples into fixed blocks of length `max_length`, maximizing GPU compute utilization and minimizing padding waste.

### Supported Packing Strategies
1.  **BFD (Best-Fit Decreasing):** Packs sequences into bins using a best-fit decreasing heuristic. Overflow segments exceeding `max_length` are truncated.
2.  **`bfd_split`:** Applies BFD bin-packing but splits sequence overflows across subsequent blocks instead of truncating them.
3.  **`wrapped`:** Aggressively concatenates sequences up to `max_length`, cutting sequences mid-token stream across block boundaries.

### Padding-Free Mode
When `padding_free=True`, the trainer flattens all token sequences in a batch into a contiguous 1D array of length `(total_tokens,)`, bypassing pad tokens entirely. This optimization requires FlashAttention 2 or 3. If `packing="bfd"` is selected, `padding_free` is automatically activated.

Sources: [trl/trainer/sft_config.py:77-88]()

---

## Loss Masking and Objectives

`SFTTrainer` supports fine-grained control over which tokens contribute to the loss gradient.

*   `completion_only_loss`: Limits loss computation to generated completions in prompt-completion tasks.
*   `assistant_only_loss`: Masks out system, user, and tool turns in conversational formatting, training only on assistant generations.
*   `loss_type`: Configures the underlying loss calculation mechanism, supporting `"nll"` (negative log-likelihood) and `"dft"` (dynamic fine-tuning).

Sources: [trl/trainer/sft_config.py:97-110]()

---

## Multimodal Message Preparation

For Vision-Language Models (VLMs), TRL uses `prepare_multimodal_messages` to align raw image inputs with conversational text turns.

```mermaid
graph LR
    subgraph "Natural Language Space"
        MESSAGES["messages: list[dict]"]
        IMAGES["images: list[PIL.Image]"]
    end

    subgraph "Code Entity Space"
        PREP_MM["trl/data_utils.py:prepare_multimodal_messages()"]
        VLLM_CONV["trl/data_utils.py:prepare_multimodal_messages_vllm()"]
        SFT_TRAINER["SFTTrainer VLM Engine"]
    end

    MESSAGES --> PREP_MM
    IMAGES --> PREP_MM
    PREP_MM -- "Structured Blocks" --> SFT_TRAINER
    PREP_MM --> VLLM_CONV
    VLLM_CONV -- "image_pil Payload" --> VLLM_ENGINE["vLLM Generation Pipeline"]
```

### Implementation Details:
*   **Placeholder Injection:** String contents are parsed into structured dictionary lists containing `{"type": "text"}` blocks, and `{"type": "image"}` placeholders are inserted prior to the first user message.
*   **vLLM Compatibility:** `prepare_multimodal_messages_vllm` normalizes image payloads for consumption by the vLLM execution engine.

Sources: [trl/data_utils.py:32-124](), [tests/test_data_utils.py:46-175]()

---

# Page: SFT Examples and Scripts

# SFT Examples and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/sft_mistral_large_4/sft_mistral_large_4.py](examples/sft_mistral_large_4/sft_mistral_large_4.py)
- [examples/sft_mistral_large_4/sft_mistral_large_4.slurm](examples/sft_mistral_large_4/sft_mistral_large_4.slurm)
- [examples/sft_nemotron_3/sft_nemotron_3.ipynb](examples/sft_nemotron_3/sft_nemotron_3.ipynb)
- [examples/sft_nemotron_3/sft_nemotron_3.py](examples/sft_nemotron_3/sft_nemotron_3.py)
- [scripts/generate_tiny_models/for_conditional_generation/mistral_large4_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/mistral_large4_for_conditional_generation.py)
- [trl/scripts/distillation.py](trl/scripts/distillation.py)
- [trl/scripts/dpo.py](trl/scripts/dpo.py)
- [trl/scripts/grpo.py](trl/scripts/grpo.py)
- [trl/scripts/kto.py](trl/scripts/kto.py)
- [trl/scripts/reward.py](trl/scripts/reward.py)
- [trl/scripts/rloo.py](trl/scripts/rloo.py)
- [trl/scripts/sft.py](trl/scripts/sft.py)

</details>



Supervised Fine-Tuning (SFT) is a foundational step in post-training foundation models. TRL provides a robust suite of entry points for SFT, ranging from a unified Command Line Interface (CLI) and canonical reference scripts (`trl/scripts/sft.py`) to specialized scripts for advanced architectures like NVIDIA Nemotron 3 and Mistral Large 4.

---

## TRL SFT CLI and Canonical Script

The primary entry point for training via command-line is the `trl sft` command, which invokes `trl/scripts/sft.py`. This script is powered by `TrlParser`, which automatically coordinates argument parsing across multiple configuration dataclasses.

### Implementation Logic and Configuration Hierarchy
The CLI script parses arguments into four core configuration classes:
*   **`ScriptArguments`**: Handles base metadata such as `dataset_name`, `dataset_config`, and dataset splits [trl/scripts/sft.py:132]().
*   **`SFTConfig`**: Manages trainer-specific parameters like sequence packing, learning rate schedulers, and output directories [trl/scripts/sft.py:132]().
*   **`ModelConfig`**: Controls model initialization properties including `model_name_or_path`, `attn_implementation`, `dtype`, and quantization flags [trl/scripts/sft.py:132]().
*   **`DatasetMixtureConfig`**: Enables complex multi-dataset loading and mixtures [trl/scripts/sft.py:132]().

The `main` function initializes model loading kwargs, loads datasets dynamically via `get_dataset` or `load_dataset`, configures the `SFTTrainer`, and executes training and Hub synchronization [trl/scripts/sft.py:66-130]().

### Data Flow Diagram: SFT CLI and Execution

**SFT Execution Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Arguments / YAML Config"]
        DS_HUB["Hugging Face Hub Dataset"]
    end

    subgraph "Code Entity Space: trl.scripts.sft"
        PARSER["make_parser() / TrlParser"]
        ARGS["ScriptArguments, SFTConfig, ModelConfig"]
        LOAD_DS["load_dataset() / get_dataset()"]
        INIT_TRAINER["SFTTrainer(...)"]
        TRAIN["trainer.train()"]
    end

    subgraph "Output Space"
        SAVE["trainer.save_model()"]
        PUSH["trainer.push_to_hub()"]
    end

    CLI --> PARSER
    PARSER --> ARGS
    DS_HUB --> LOAD_DS
    ARGS --> INIT_TRAINER
    LOAD_DS --> INIT_TRAINER
    INIT_TRAINER --> TRAIN
    TRAIN --> SAVE
    TRAIN --> PUSH
```
Sources: [trl/scripts/sft.py:66-145]()

---

## Specialized SFT Scripts and Architectures

In addition to standard causal language models, TRL provides specialized scripts under `examples/` that demonstrate advanced training techniques, custom data pre-processing, and integration with bleeding-edge architectures.

### NVIDIA Nemotron 3 (`sft_nemotron_3.py`)
The Nemotron 3 script demonstrates fine-tuning hybrid Mamba2/Transformer models [examples/sft_nemotron_3/sft_nemotron_3.py:25-56](). It implements custom dataset mapping to merge thinking steps into message contents using structured `<think>` tags before passing data into the `SFTTrainer` [examples/sft_nemotron_3/sft_nemotron_3.py:74-85]().

### Mistral Large 4 (`sft_mistral_large_4.py`)
The Mistral Large 4 example showcases LoRA fine-tuning on top of native FP8 model weights across distributed nodes [examples/sft_mistral_large_4/sft_mistral_large_4.py:26-32](). It uses expert parallelism (`DistributedConfig(fsdp_size=8, ep_size=8)`), `packing=True` with padding-free (bfd) packing, and restricts optimization loss strictly to assistant turns via `assistant_only_loss=True` [examples/sft_mistral_large_4/sft_mistral_large_4.py:48-72]().

### Architectural Mapping: Natural Language to Code Entities

**Specialized SFT Architecture Mapping**
```mermaid
graph TD
    subgraph "Task / Architecture Concept"
        NEMOTRON["Nemotron Hybrid Mamba2/Transformer"]
        MISTRAL["Mistral Large 4 FP8 + Expert Parallelism"]
        PACKING["Padding-Free Sequence Packing (bfd)"]
    end

    subgraph "Code Entity Space"
        THINK_MAP["merge_thinking_and_remove_key()"]
        DIST_CFG["DistributedConfig(fsdp_size=8, ep_size=8)"]
        SFT_CFG["SFTConfig(packing=True, assistant_only_loss=True)"]
        TRAINER["SFTTrainer(...)"]
    end

    NEMOTRON --> THINK_MAP
    THINK_MAP --> TRAINER
    MISTRAL --> DIST_CFG
    MISTRAL --> SFT_CFG
    PACKING --> SFT_CFG
    DIST_CFG --> TRAINER
    SFT_CFG --> TRAINER
```
Sources: [examples/sft_nemotron_3/sft_nemotron_3.py:74-85](), [examples/sft_mistral_large_4/sft_mistral_large_4.py:48-72]()

---

## Interactive Notebooks and Script Guidelines

TRL provides interactive notebooks (e.g., `sft_nemotron_3.ipynb`) that mirror the logic found in canonical scripts. According to repository guidelines (`examples/README.md`):
*   Scripts must declare dependencies using PEP 723 script inline metadata (`# /// script` blocks) [examples/README.md:9]().
*   Run commands and hardware requirements (such as multi-GPU or high VRAM configurations) must be documented directly in module docstrings.
*   Folder-local assets must be loaded using relative paths (`Path(__file__).parent / ...`) rather than working-directory-dependent paths [examples/README.md:7]().

Sources: [examples/README.md:1-10](), [examples/sft_nemotron_3/sft_nemotron_3.ipynb:1-46]()

---

# Page: Direct Preference Optimization (DPO)

# Direct Preference Optimization (DPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)

</details>



This page documents the Direct Preference Optimization (DPO) training method in TRL, including the `DPOTrainer`, `DPOConfig`, loss types, reference model handling, and advanced features like PEFT integration, Liger kernel optimization, and padding-free training.

For supervised fine-tuning without preference data, see [Supervised Fine-Tuning (SFT)](#3). For outcome-supervised reward modeling, see [Reward Modeling](#4.2).

---

## Overview

Direct Preference Optimization (DPO) is an offline preference learning method that directly optimizes a language model based on human preference data, without requiring a separate reward model or reinforcement learning loop. Unlike RLHF approaches that train a reward model then optimize a policy with RL (e.g., PPO), DPO reparameterizes the reward model as a function of the policy itself, enabling direct optimization from preference pairs.

**Key characteristics:**
- **Offline training**: Uses precomputed preference pairs (`chosen` vs. `rejected` completions).
- **No reward model**: Implicitly defines rewards through the policy and reference model log-probabilities.
- **Stable training**: Avoids instabilities common in RL-based methods by using a classification loss.
- **Multiple loss variants**: Supports numerous loss formulations including sigmoid, IPO, robust variants, and f-divergence regularizers.

**Original paper**: [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://huggingface.co/papers/2305.18290)

Sources: [trl/trainer/dpo_trainer.py:189-269](), [docs/source/dpo_trainer.md:7-13]()

---

## Architecture and Training Flow

The following diagram maps natural language preference alignment concepts to the specific code entities within `trl/trainer/dpo_trainer.py` and `trl/trainer/dpo_config.py`.

Title: "DPO Training Flow and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        InputData["Preference Dataset<br/>{prompt, chosen, rejected}"]
        PolicyModel["Policy Model<br/>(Trainable weights)"]
        RefModel["Reference Model<br/>(Frozen / Adapter-disabled)"]
        LossComputation["Preference Loss<br/>(Sigmoid, IPO, Robust)"]
    end

    subgraph "Code Entity Space"
        DatasetSpace["datasets.Dataset / IterableDataset"]
        Collator["DataCollatorForPreference<br/>trl/trainer/dpo_trainer.py:88-147"]
        PolicyForward["DPOTrainer.concatenated_forward()<br/>trl/trainer/dpo_trainer.py:1422-1511"]
        LogProbs["DPOTrainer.get_batch_logps()<br/>trl/trainer/dpo_trainer.py:1513-1637"]
        LossFn["DPOTrainer.dpo_loss()<br/>trl/trainer/dpo_trainer.py:1639-1934"]
        Config["DPOConfig<br/>trl/trainer/dpo_config.py:23-236"]
    end

    InputData --> DatasetSpace
    DatasetSpace --> Collator
    PolicyModel --> PolicyForward
    RefModel --> LogProbs
    PolicyForward --> LogProbs
    LogProbs --> LossFn
    Config --> LossFn
```

Sources: [trl/trainer/dpo_trainer.py:88-147](), [trl/trainer/dpo_trainer.py:1422-1782](), [trl/trainer/dpo_config.py:23-236]()

---

## Core Components

### DPOTrainer Class

The `DPOTrainer` manages preference data processing, reference model synchronization, loss calculations, and optimizer steps. It acts as a specialized subclass of `_BaseTrainer` designed for offline preference optimization.

**Key methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `__init__` | Initialize trainer with policy model, reference model, and `DPOConfig` | [trl/trainer/dpo_trainer.py:271-560]() |
| `get_batch_loss_metrics` | Compute DPO loss and logging metrics for a batch | [trl/trainer/dpo_trainer.py:1215-1420]() |
| `concatenated_forward` | Forward pass evaluating both chosen and rejected sequences in one batch | [trl/trainer/dpo_trainer.py:1422-1511]() |
| `get_batch_logps` | Compute token-level log probabilities for completion tokens | [trl/trainer/dpo_trainer.py:1513-1637]() |
| `dpo_loss` | Central implementation of loss variants and f-divergence regularizers | [trl/trainer/dpo_trainer.py:1639-1782]() |

Sources: [trl/trainer/dpo_trainer.py:189-252]()

### DPOConfig Class

`DPOConfig` extends `TrainingArguments` with parameters specific to preference tuning.

**Key Parameters:**
- `loss_type`: Formulations such as `"sigmoid"`, `"ipo"`, `"robust"`, `"sppo_hard"`, etc. [trl/trainer/dpo_config.py:72-76]().
- `beta`: Controls the KL divergence penalty weighting relative to the reference model (default `0.1`) [trl/trainer/dpo_config.py:95-98]().
- `precompute_ref_log_probs`: Caches reference log probabilities ahead of time to conserve VRAM [trl/trainer/dpo_config.py:61-64]().
- `sync_ref_model`: Enables TR-DPO style reference model weight synchronization [trl/trainer/dpo_config.py:107-111]().
- `padding_free`: Enables padding-free batching with FlashAttention [trl/trainer/dpo_config.py:55-58]().

Sources: [trl/trainer/dpo_config.py:23-236]()

---

## Loss Variants and Reference Models

DPO in TRL supports diverse loss functions, reference model caching, and regularization strategies.

### Loss Variants and Regularization
- **Sigmoid DPO**: Standard binary cross-entropy over implicit rewards.
- **IPO (Identity Policy Optimization)**: Regularized variant preventing policy overfitting.
- **Robust DPO & Label Smoothing**: Accounts for noisy annotations via label smoothing.
- **f-Divergence Regularizers**: Generalizes the KL divergence constraint [trl/trainer/dpo_config.py:80-90]().
- **TR-DPO Synchronization (`sync_ref_model`)**: Periodically updates the reference model weights from the active policy [trl/trainer/dpo_config.py:107-111]().

For a deep dive into these loss variants, adapter switching, caching, and TR-DPO synchronization, see **[DPO Loss Variants and Reference Model](#4.1)**.

Sources: [trl/trainer/dpo_config.py:72-111](), [trl/trainer/dpo_trainer.py:1639-1782]()

---

## Data Processing and Preprocessing

### DataCollatorForPreference
`DataCollatorForPreference` handles dynamic padding and formatting for preference pairs. It expects dictionaries containing `"prompt_ids"`, `"chosen_ids"`, and `"rejected_ids"` [trl/trainer/dpo_trainer.py:90-106](). It produces concatenated inputs where the first half represents chosen completions and the second half represents rejected completions.

```python
from trl.trainer.dpo_trainer import DataCollatorForPreference

collator = DataCollatorForPreference(pad_token_id=0)
```

For multimodal inputs, `DPOTrainer` supports vision preference data through `DataCollatorForVisionPreference` [trl/trainer/dpo_trainer.py:906-918]().

Sources: [trl/trainer/dpo_trainer.py:88-140](), [trl/trainer/dpo_trainer.py:906-918]()

---

## Memory and Performance Optimization

TRL includes built-in mechanisms to reduce memory consumption during DPO training:

- **Precomputed Reference Log Probs**: Setting `precompute_ref_log_probs=True` evaluates the reference model once before training starts, caching log probabilities and unloading the reference model from memory [trl/trainer/dpo_config.py:61-64]().
- **Liger Kernel Integration**: Supports `LigerFusedLinearDPOLoss` to fuse linear layers and loss calculation [trl/trainer/dpo_trainer.py:71-72]().
- **Padding-Free Training**: Flattens token sequences to bypass padding overhead when paired with FlashAttention [trl/trainer/dpo_config.py:55-58]().
- **Activation Offloading**: Offloads intermediate activations to CPU RAM to support larger batch sizes or sequence lengths [trl/trainer/dpo_config.py:105-106]().

Sources: [trl/trainer/dpo_trainer.py:71-72](), [trl/trainer/dpo_config.py:55-64](), [trl/trainer/dpo_config.py:105-106]()

---

## Child Pages

- **[DPO Loss Variants and Reference Model](#4.1)** — Deep dive into DPO loss types, f-divergence regularizers, WPO weighting, LD-DPO alpha, precompute_ref_log_probs caching, PEFT adapter switching, and BEMA reference model.
- **[Reward Modeling](#4.2)** — Guide to RewardTrainer for outcome-supervised reward models, dataset formats, center_rewards_coefficient, DataCollatorForPreference, and integration with RL trainers.

Sources: [trl/trainer/dpo_trainer.py:1-50](), [trl/trainer/reward_trainer.py:1-50]()

---

# Page: DPO Loss Variants and Reference Model

# DPO Loss Variants and Reference Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trl/experimental/bema_for_ref_model/__init__.py](trl/experimental/bema_for_ref_model/__init__.py)
- [trl/experimental/bema_for_ref_model/callback.py](trl/experimental/bema_for_ref_model/callback.py)
- [trl/experimental/bema_for_ref_model/dpo_trainer.py](trl/experimental/bema_for_ref_model/dpo_trainer.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)

</details>



This page provides a deep dive into Direct Preference Optimization (DPO) loss variants, f-divergence regularizers, weighting strategies (WPO, LD-DPO), and advanced reference model management techniques including log-probability precomputation, PEFT adapter switching, TR-DPO synchronization, and BEMA reference modeling.

## DPO Loss Variants

The `DPOTrainer` supports multiple loss functions configured via the `loss_type` parameter in `DPOConfig` [trl/trainer/dpo_config.py:82-86](). While standard DPO uses a sigmoid-based Bradley-Terry model, TRL implements a wide variety of research-backed variants.

### Core Loss Types

| Loss Type | Description | Reference / Config |
| :--- | :--- | :--- |
| `sigmoid` | The standard DPO loss using a sigmoid cross-entropy. | [trl/trainer/dpo_config.py:83]() |
| `ipo` | Identity Preference Optimization; adds a regularizer to prevent overfitting. | [trl/trainer/dpo_config.py:83]() |
| `hinge` | Uses a hinge loss on the log-probability differences. | [trl/trainer/dpo_config.py:83]() |
| `exo_pair` | Essential Cross-Entropy Optimization for paired data. | [trl/trainer/dpo_config.py:83]() |
| `discopop` | Modulates the loss shape using a temperature parameter. | [trl/trainer/dpo_config.py:85]() |
| `sppo_hard` | Soft Preference Optimization variant. | [trl/trainer/dpo_config.py:84]() |
| `aot` / `aot_unpaired` | All-Odds-Teaming loss variants. | [trl/trainer/dpo_config.py:84]() |
| `apo_zero` / `apo_down` | Adversarial Preference Optimization variants. | [trl/trainer/dpo_config.py:84-85]() |

### Multi-Loss Combinations
TRL allows combining multiple loss types by passing a list to `loss_type` and corresponding weights to `loss_weights` [trl/trainer/dpo_config.py:82-89]().

### Regularization and Weighting
*   **f-divergence:** Users can select different f-divergence regularizers (e.g., `reverse_kl`, `forward_kl`, `js_divergence`, `alpha_divergence`) via `f_divergence_type` [trl/trainer/dpo_config.py:95-100](). The `f_alpha_divergence_coef` parameter controls the $\alpha$ coefficient when using $\alpha$-divergence [trl/trainer/dpo_config.py:101-102]().
*   **LD-DPO:** The `ld_alpha` parameter controls the weighting of verbose token log-probabilities in responses [trl/trainer/dpo_config.py:90-94](). Setting `ld_alpha=0.0` masks tokens beyond shared lengths, whereas `ld_alpha=1.0` applies no weighting [trl/trainer/dpo_config.py:93-94]().

Sources: [trl/trainer/dpo_config.py:82-106]()

---

## Reference Model Management

DPO requires a reference model (typically the initial SFT model) to compute baseline log-probability ratios. TRL offers multiple strategies to manage this model efficiently.

### Precomputing Log Probabilities
To save GPU memory during training, `DPOTrainer` can precompute reference model log-probabilities for the entire dataset beforehand [trl/trainer/dpo_config.py:71-74]().
*   **Mechanism:** When `precompute_ref_log_probs=True`, the trainer iterates through the dataset using `precompute_ref_batch_size`, caches the log-probs, and unloads the reference model from memory [trl/trainer/dpo_config.py:71-78]().
*   **Data Flow:** The data collator includes cached values (`ref_chosen_logps`, `ref_rejected_logps`) directly in training batches.

### PEFT and Adapter Switching
When training with Parameter-Efficient Fine-Tuning (PEFT/LoRA), TRL avoids maintaining two full models in memory. It utilizes a single base model where reference log-probabilities are computed by disabling the active adapter or switching to a designated reference adapter using internal utilities [trl/trainer/utils.py]() [trl/trainer/dpo_trainer.py]().

### TR-DPO: Synchronized Reference Model
TRL supports TR-DPO (Trust Region DPO), where the reference model is periodically synchronized with the active policy model [trl/trainer/kto_config.py:88-96]() (also shared across preference trainers).
*   **Parameters:** Controlled via `sync_ref_model=True`, `ref_model_sync_steps` ($\tau$), and `ref_model_mixup_alpha` ($\alpha$) [trl/trainer/kto_config.py:88-100]().
*   **Mixing Equation:** $\pi_{\text{ref}} = \alpha \cdot \pi_\theta + (1 - \alpha) \cdot \pi_{\text{ref\_prev}}$ [trl/trainer/kto_config.py:94-96]().
*   **Callback:** Executed via `SyncRefModelCallback` [trl/trainer/callbacks.py]() or managed through experimental extensions.

### BEMA Reference Model Integration
Under experimental extensions (`trl/experimental/bema_for_ref_model/`), TRL implements Bias-Corrected Exponential Moving Average (BEMA) for reference models [trl/experimental/bema_for_ref_model/callback.py:59-120]().
*   **Mechanism:** `BEMACallback` computes smoothed exponential moving averages of model weights combined with bias correction and scaling factors $\alpha_t = (\rho + \gamma \cdot t)^{-\eta}$ [trl/experimental/bema_for_ref_model/callback.py:66-78]().
*   **Reference Updates:** With `update_ref_model=True`, the trainer can feed BEMA-smoothed weights directly into the reference model at configured frequencies (`ref_model_update_freq`) [trl/experimental/bema_for_ref_model/callback.py:113-119]().

Sources: [trl/trainer/dpo_config.py:71-78](), [trl/trainer/kto_config.py:88-100](), [trl/experimental/bema_for_ref_model/callback.py:59-120]()

---

## Data Flow and Logic

### DPO Training Logic Flow
```mermaid
graph TD
    A["Batch(Prompt,Chosen,Rejected)"] --> B{"precompute_ref_log_probs?"}
    B -- "Yes" --> C["LoadCachedRefLogps"]
    B -- "No" --> D["ForwardPassRefModel"]
    D --> E["CalculateRefLogps"]
    C --> F["ForwardPassPolicyModel"]
    E --> F
    F --> G["CalculatePolicyLogps"]
    G --> H{"LossType"}
    H -- "sigmoid" --> I["SigmoidLoss"]
    H -- "ipo" --> J["IPOLoss"]
    H -- "discopop" --> K["DiscoPOPLoss"]
    I & J & K --> L["BackwardPassAndOptimizerStep"]
```
Sources: [trl/trainer/dpo_config.py:71-86](), [trl/trainer/dpo_trainer.py]()

### Code Entity Relationship: Reference Model Handling
```mermaid
graph LR
    subgraph "Configuration Space"
        DC["DPOConfig"]
        KC["KTOConfig"]
    end

    subgraph "Trainer & Callback Entities"
        DT["DPOTrainer"]
        SRMC["SyncRefModelCallback"]
        BEMAC["BEMACallback"]
    end

    subgraph "Execution Mechanics"
        PRP["precompute_ref_log_probs"]
        SRM["sync_ref_model"]
        BEMA_MOD["update_ref_model"]
    end

    DC --> PRP
    KC --> SRM
    DT --> SRMC
    SRMC --> SRM
    BEMAC --> BEMA_MOD
```
Sources: [trl/trainer/dpo_config.py:71-78](), [trl/trainer/kto_config.py:88-96](), [trl/experimental/bema_for_ref_model/callback.py:113-120]()

### Code Entity Relationship: Loss & Regularization Architecture
```mermaid
graph TD
    subgraph "Configuration Parameters"
        LT["loss_type"]
        LW["loss_weights"]
        FDT["f_divergence_type"]
        LDA["ld_alpha"]
    end

    subgraph "Execution Modules"
        DPOT["DPOTrainer"]
        LK["liger_kernel"]
    end

    LT --> DPOT
    LW --> DPOT
    FDT --> DPOT
    LDA --> DPOT
    DPOT --> LK
```
Sources: [trl/trainer/dpo_config.py:82-102]()

---

## Technical Implementation Details

### Data Collator and Padding
Preference data collators concatenate prompt and response tokens for chosen and rejected branches, supplying `input_ids`, `attention_mask`, and completion masks to the training step.

### Memory Optimization: Liger Kernels
TRL integrates `liger_kernel` where available to provide memory-efficient fused linear implementations of preference optimization losses, bypassing materialization of large intermediate activation tensors during the backward pass.

### LD-DPO Alpha Computation
When `ld_alpha` is active, sequence lengths are analyzed to identify shared prefix tokens between paired responses. Tokens within the shared prefix receive standard weight scaling, while divergent response tokens are scaled proportional to `ld_alpha` [trl/trainer/dpo_config.py:90-94]().

Sources: [trl/trainer/dpo_config.py:82-102]()

---

# Page: Reward Modeling

# Reward Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)

</details>



The `RewardTrainer` class trains outcome-supervised reward models (ORM) that score text outputs based on human preference data. These models output a single scalar reward score per sequence and serve as the foundation for reinforcement learning-based training methods like GRPO and RLOO.

## Overview

The reward trainer implements the Bradley-Terry preference model, training a sequence classification model to predict which of two responses is preferred. The model architecture typically uses `AutoModelForSequenceClassification` with `num_labels=1`, outputting a scalar reward score for each input sequence [trl/trainer/reward_trainer.py:36-40]().

### Core Components

**RewardTrainer Architecture**

```mermaid
graph TB
    subgraph "Input_Layer"
        PrefData["Preference Dataset"]
        ImplicitPrompt["Implicit Prompt Format<br/>chosen + rejected"]
        ExplicitPrompt["Explicit Prompt Format<br/>prompt + chosen + rejected"]
    end
    
    subgraph "Data_Processing"
        ApplyChatTemplate["apply_chat_template<br/>trl/chat_template_utils.py"]
        Tokenize["Tokenization<br/>Batch processing"]
        DataCollatorForPreference["DataCollatorForPreference<br/>trl/trainer/reward_trainer.py:142"]
    end
    
    subgraph "RewardTrainer_Core"
        RewardTrainer["RewardTrainer<br/>trl/trainer/reward_trainer.py"]
        RewardConfig["RewardConfig<br/>trl/trainer/reward_config.py"]
        SeqClassModel["AutoModelForSequenceClassification<br/>num_labels=1"]
    end
    
    subgraph "Loss_Computation"
        ForwardPass["Forward pass<br/>r_chosen and r_rejected"]
        BradleyTerry["Bradley-Terry Loss<br/>-log(sigmoid(r_chosen - r_rejected))"]
        CenterRewards["center_rewards_coefficient<br/>Optional regularization"]
    end
    
    PrefData --> ImplicitPrompt
    PrefData --> ExplicitPrompt
    ImplicitPrompt --> ApplyChatTemplate
    ExplicitPrompt --> ApplyChatTemplate
    ApplyChatTemplate --> Tokenize
    Tokenize --> DataCollatorForPreference
    DataCollatorForPreference --> RewardTrainer
    RewardConfig --> RewardTrainer
    SeqClassModel --> RewardTrainer
    RewardTrainer --> ForwardPass
    ForwardPass --> BradleyTerry
    BradleyTerry --> CenterRewards
```

Sources: [trl/trainer/reward_trainer.py:36-48](), [trl/trainer/reward_trainer.py:142-170]()

## Dataset Formats

The `RewardTrainer` supports preference datasets in two formats: implicit prompt and explicit prompt. Both formats work with standard (string-based) and conversational (message-based) data [docs/source/reward_trainer.md]().

### Implicit Prompt Format
The prompt is embedded within both `chosen` and `rejected` responses. The trainer automatically extracts the common prompt prefix.

### Explicit Prompt Format
The prompt is provided separately from the chosen and rejected completions. This is the recommended format to avoid extraction errors.

| Format | Detection Method | Processing Function |
|--------|-----------------|---------------------|
| Conversational | Checks if values are lists of dicts | `is_conversational` [trl/trainer/reward_trainer.py:51-51]() |
| Preference Pair | Checks for "chosen" and "rejected" keys | `DataCollatorForPreference` [trl/trainer/reward_trainer.py:142-142]() |

Sources: [trl/trainer/reward_trainer.py:51-51](), [trl/trainer/reward_trainer.py:142-170]()

## DataCollatorForPreference

The `DataCollatorForPreference` class handles batching and padding of preference data. It expects dictionaries containing `"chosen_ids"` and `"rejected_ids"` [trl/trainer/reward_trainer.py:142-147]().

**Natural Language to Code Entity Space**

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Pref["Preference Pairs"]
        Chosen["Preferred Response"]
        Rejected["Dispreferred Response"]
    end

    subgraph "Code_Entity_Space"
        Collator["DataCollatorForPreference<br/>trl/trainer/reward_trainer.py:142"]
        PadFunc["pad()<br/>trl/trainer/utils.py:60"]
        OutputBatch["Batch Dict<br/>input_ids, attention_mask"]
    end

    Pref --> Collator
    Chosen --> Collator
    Rejected --> Collator
    Collator --> PadFunc
    PadFunc --> OutputBatch
```

### Collator Implementation
The collator performs:
1. **Concatenation**: Combines chosen and rejected sequences into a single list.
2. **Padding**: Uses `pad` to create uniform-length sequences [trl/trainer/reward_trainer.py:60-60]().
3. **Margin Handling**: Includes an optional `"margin"` key if present in the dataset [tests/test_reward_trainer.py:99-113]().

Sources: [trl/trainer/reward_trainer.py:142-170](), [trl/trainer/reward_trainer.py:60-60](), [tests/test_reward_trainer.py:99-113]()

## Loss Computation

The `RewardTrainer` computes the loss based on the Bradley-Terry model.

### Bradley-Terry Loss
The model processes chosen and rejected responses. The loss is defined as:
`loss = -log(sigmoid(rewards_chosen - rewards_rejected - margin))`

### center_rewards_coefficient
This adds an auxiliary loss to keep rewards mean-zero [trl/trainer/reward_config.py]().
- **Parameter**: `center_rewards_coefficient` in `RewardConfig`.
- **Recommended Value**: `0.01`.

Sources: [trl/trainer/reward_trainer.py:36-48](), [trl/trainer/reward_config.py]()

## Integration with RL Trainers

Trained reward models serve as external reward functions for trainers like `GRPOTrainer` and `RLOOTrainer`.

**RL Trainer Integration**

```mermaid
graph TB
    subgraph "Reward_Entity_Space"
        RM["RewardTrainer<br/>trl/trainer/reward_trainer.py"]
        Model["PreTrainedModel<br/>num_labels=1"]
    end

    subgraph "RL_Trainer_Space"
        GRPO["GRPOTrainer<br/>trl/trainer/grpo_trainer.py"]
        RLOO["RLOOTrainer<br/>trl/trainer/rloo_trainer.py"]
        RewardFuncs["reward_funcs<br/>Parameter"]
    end

    RM --> Model
    Model --> RewardFuncs
    RewardFuncs --> GRPO
    RewardFuncs --> RLOO
```

### Usage in GRPO/RLOO
RL trainers accept reward models in the `reward_funcs` list. The trainers handle the forward pass of these models to calculate advantages for policy updates.

Sources: [trl/trainer/reward_trainer.py:36-48]()

## Configuration

`RewardConfig` inherits from `_BaseConfig` and includes parameters for sequence classification [trl/trainer/reward_config.py]().

### Key Parameters
- `max_length`: Maximum sequence length; samples exceeding this are filtered.
- `model_init_kwargs`: Arguments for `from_pretrained` when loading from a string.
- `center_rewards_coefficient`: Scaling factor for reward centering.

Sources: [trl/trainer/reward_config.py]()

---

# Page: Group Relative Policy Optimization (GRPO)

# Group Relative Policy Optimization (GRPO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/grpo_trainer.md](docs/source/grpo_trainer.md)
- [docs/source/rloo_trainer.md](docs/source/rloo_trainer.md)
- [tests/test_distillation_trainer.py](tests/test_distillation_trainer.py)
- [tests/test_grpo_trainer.py](tests/test_grpo_trainer.py)
- [tests/test_rloo_trainer.py](tests/test_rloo_trainer.py)
- [trl/trainer/distillation_trainer.py](trl/trainer/distillation_trainer.py)
- [trl/trainer/grpo_trainer.py](trl/trainer/grpo_trainer.py)
- [trl/trainer/rloo_trainer.py](trl/trainer/rloo_trainer.py)

</details>



This page covers the `GRPOTrainer` and `GRPOConfig` classes: how the GRPO algorithm works, the high-level reward function system, group-normalized advantages, loss variants, vLLM integration, tool calling, and off-policy training.

For in-depth details on reward configuration, callables, and multi-task metrics, see [GRPO Reward Functions](#5.1). For comprehensive coverage of loss types, clipping, and normalization variants, see [GRPO Loss Variants and Clipping](#5.2). For information about the REINFORCE Leave-One-Out trainer, see [REINFORCE Leave-One-Out (RLOO)](#6).

---

## Overview

GRPO (Group Relative Policy Optimization) is an online RL fine-tuning algorithm introduced in [DeepSeekMath](https://huggingface.co/papers/2402.03300). At each step the model generates multiple completions per prompt, scores them with one or more reward functions, computes a group-relative advantage, and optimizes the policy with a clipped surrogate objective — optionally with a KL penalty against a reference model.

The core implementation lives in two files:

| File | Purpose |
|---|---|
| `trl/trainer/grpo_trainer.py` | `GRPOTrainer` class — training loop, generation, reward, loss |
| `trl/trainer/grpo_config.py` | `GRPOConfig` dataclass — all hyperparameters |

The trainer extends `_BaseTrainer` from [trl/trainer/base_trainer.py]() and is launched with `accelerate launch`.

Sources: [trl/trainer/grpo_trainer.py:129-155](), [trl/trainer/grpo_config.py:22-314]()

---

## Training Loop Architecture

**Diagram: GRPOTrainer training loop**

```mermaid
flowchart TD
    A["SamplePrompts\n(batch from DataLoader)"] --> B["GenerateCompletions\n(transformers or vLLM)"]
    B --> C["ScoreCompletions\nwith reward_funcs"]
    C --> D["ComputeAdvantage\n(group-relative)"]
    D --> E["ComputeOldLogProbs\n(reference for IS ratio)"]
    E --> F["NumIterations\nforward pass on policy model"]
    F --> G["ComputeLoss\n(grpo / dapo / dr_grpo / etc.)"]
    G --> H["BackwardAndOptimizerStep"]
    H --> I["SyncRefModelCallback\n(optional)"]
    I --> A
```

Sources: [trl/trainer/grpo_trainer.py:129-155]()

---

## Key Classes

**Diagram: Class relationships**

```mermaid
classDiagram
    class GRPOTrainer {
        +model: PreTrainedModel
        +ref_model: PreTrainedModel
        +reward_funcs: list[RewardFunc]
        +reward_weights: Tensor
        +vllm_generation: VLLMGeneration
        +tools: list[Callable]
        +environments: list[_SupportsReset]
        +train()
        +_generate_completions()
        +_compute_rewards()
        +compute_loss()
        +get_high_entropy_mask()
    }
    class GRPOConfig {
        +num_generations: int
        +max_completion_length: int
        +loss_type: str
        +beta: float
        +epsilon: float
        +epsilon_high: float
        +scale_rewards: str
        +importance_sampling_level: str
        +use_vllm: bool
        +vllm_mode: str
    }
    class _BaseTrainer
    class VLLMGeneration {
        +generate()
    }
    GRPOTrainer --|> _BaseTrainer
    GRPOTrainer --> GRPOConfig
    GRPOTrainer --> VLLMGeneration
```

Sources: [trl/trainer/grpo_trainer.py:129-246](), [trl/trainer/grpo_config.py:22-314]()

---

## Dataset Format

The training dataset must contain a `"prompt"` column. Each sample can be in either:

- **Standard format**: plain text string in the `"prompt"` field
- **Conversational format**: a list of chat messages (role/content dicts)

Additional dataset columns are forwarded as keyword arguments to custom reward functions. The `remove_unused_columns` parameter defaults to `False` in `GRPOConfig` specifically to preserve these extra columns.

```python
# Standard
{"prompt": "What is 2+2?"}

# Conversational
{"prompt": [{"role": "user", "content": "What is 2+2?"}]}
```

`IterableDataset` is not supported by `GRPOTrainer`.

Sources: [trl/trainer/grpo_trainer.py:555-568](), [trl/trainer/grpo_config.py:349-388]()

---

## Reward Functions

GRPO supports flexible reward functions including model IDs, pretrained sequence classification models, and custom synchronous or asynchronous callables. 

For deep dives into model registration, weight configuration, multi-task `None` returns, and per-function metrics, see [GRPO Reward Functions](#5.1).

**Multi-reward aggregation** is controlled by `multi_objective_aggregation` in `GRPOConfig`:
- `"sum_then_normalize"` (default): rewards are summed, then normalized as a group.
- `"normalize_then_sum"`: each reward source is normalized within its group first, then summed.

Sources: [trl/trainer/grpo_trainer.py:366-419](), [trl/trainer/grpo_config.py:193-205]()

---

## Advantage Calculation with Group Normalization

The advantage for each completion is computed relative to the group of `G` completions generated for the same prompt.

$$\hat{A}_{i,t} = \frac{r_i - \text{mean}(\mathbf{r})}{\text{std}(\mathbf{r})}$$

The `scale_rewards` parameter in `GRPOConfig` controls the denominator:

| `scale_rewards` value | Behavior |
|---|---|
| `True` or `"group"` (default) | std computed within each group of G completions |
| `"batch"` | std computed across the entire batch (PPO Lite approach) |
| `False` or `"none"` | no std scaling (Dr. GRPO recommendation to avoid difficulty bias) |

`importance_sampling_level` determines how the policy ratio is computed:
- `"token"` (default): per-token log-prob ratios.
- `"sequence"`: geometric-mean ratio across all tokens in a sequence (GSPO approach).

Sources: [trl/trainer/grpo_config.py:186-215](), [docs/source/grpo_trainer.md:60-77]()

---

## KL Penalty

When `beta > 0.0`, a KL divergence term is added to the loss to penalize deviation from the reference policy. The estimator is from [Schulman et al. (2020)](http://joschu.net/blog/kl-approx.html):

$$\mathbb{D}_{\text{KL}}\left[\pi_\theta \|\pi_{\text{ref}}\right] = \frac{\pi_{\text{ref}}(o_{i,t})}{\pi_\theta(o_{i,t})} - \log \frac{\pi_{\text{ref}}(o_{i,t})}{\pi_\theta(o_{i,t})} - 1$$

**`beta = 0.0` (default)**: The reference model is not loaded at all, saving memory. This follows current practice from DeepSeek-R1 and DAPO.

**Reference model setup** depends on the model type:
- **PEFT / LoRA model**: `ref_model = None`; reference computed by disabling the adapter.
- **Full model, `beta > 0.0`**: `ref_model` loaded from the same checkpoint.

Sources: [trl/trainer/grpo_trainer.py:611-660](), [trl/trainer/grpo_config.py:164-296]()

---

## Loss Variants and Clipping

GRPO supports multiple loss variants that differ in how they normalize the surrogate objective and handle sequence lengths (e.g., `grpo`, `dr_grpo`, `dapo`, `bnpo`, `cispo`, `sapo`, `luspo`, `vespo`).

For detailed mathematical formulations, normalization strategies, epsilon clipping configurations, and entropy control, see [GRPO Loss Variants and Clipping](#5.2).

Sources: [trl/trainer/grpo_config.py:216-243](), [docs/source/grpo_trainer.md:111-166]()

---

## vLLM Integration Modes

Generation is typically the bottleneck in online RL. `use_vllm=True` enables vLLM-accelerated generation. Two modes are supported via `vllm_mode`:

**Diagram: vLLM mode architectures**

```mermaid
flowchart LR
    subgraph "serverMode [vllm_mode=server]"
        T1["GRPOTrainer\n(training GPUs)"] -- "HTTP request\n(prompts)" --> V1["vLLM server\n(separate GPUs)\ntrl vllm-serve"]
        V1 -- "completions + logprobs" --> T1
        T1 -- "NCCL weight sync\n(WeightSyncWorkerExtension)" --> V1
    end
    subgraph "colocateMode [vllm_mode=colocate]"
        T2["GRPOTrainer\n(training)"] -- "shared GPU memory" --> V2["VLLMGeneration\n(same process)"]
        V2 -- "completions + logprobs" --> T2
    end
```

### Importance Sampling Correction
Because vLLM and the training engine can produce different token probabilities for the same weights, `vllm_importance_sampling_correction=True` applies correction based on `vllm_importance_sampling_mode` capped by `vllm_importance_sampling_cap`.

Sources: [trl/trainer/grpo_config.py:110-161](), [trl/trainer/grpo_trainer.py:702-711](), [docs/source/grpo_trainer.md:266-294]()

---

## Memory Optimization Techniques

1. **`beta=0.0`**: Disables reference model loading, halving VRAM usage for full fine-tuning.
2. **PEFT Integration**: Use LoRA to train only a small fraction of parameters.
3. **vLLM Sleep Mode**: `vllm_enable_sleep_mode=True` offloads vLLM weights during the optimizer step to free VRAM.
4. **Liger Kernel**: `use_liger_kernel=True` uses `LigerFusedLinearGRPOLoss` for memory-efficient fused operations.
5. **Entropy-Based Masking**: `top_entropy_quantile` focuses updates on high-uncertainty tokens.

Sources: [trl/trainer/grpo_trainer.py:535-553](), [trl/trainer/grpo_config.py:261-266]()

---

## Off-Policy Training and num_iterations

By default, GRPO is on-policy. Two parameters enable off-policy training:
- **`num_iterations`**: Number of gradient updates to apply to each generated batch. When > 1, the clipped surrogate objective prevents policy drift.
- **`steps_per_generation`**: Number of optimizer steps per generation round. Defaults to `gradient_accumulation_steps`.

Sources: [trl/trainer/grpo_trainer.py:577-584](), [trl/trainer/grpo_config.py:392-408]()

---

## Minimal Usage Example

```python
from datasets import load_dataset
from trl import GRPOConfig, GRPOTrainer
from trl.rewards import accuracy_reward

dataset = load_dataset("trl-lib/DeepMath-103K", split="train")

training_args = GRPOConfig(
    output_dir="my-model-grpo",
    num_generations=8,
    max_completion_length=512,
    loss_type="dapo",
    beta=0.0,
)

trainer = GRPOTrainer(
    model="Qwen/Qwen2.5-0.5B-Instruct",
    reward_funcs=accuracy_reward,
    args=training_args,
    train_dataset=dataset,
)
trainer.train()
```

Sources: [trl/trainer/grpo_trainer.py:129-155](), [docs/source/grpo_trainer.md:28-42]()

---

# Page: GRPO Reward Functions

# GRPO Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/quickstart.md](docs/source/quickstart.md)
- [docs/source/rewards.md](docs/source/rewards.md)
- [tests/test_distillation_trainer.py](tests/test_distillation_trainer.py)
- [tests/test_grpo_trainer.py](tests/test_grpo_trainer.py)
- [tests/test_rewards.py](tests/test_rewards.py)
- [tests/test_rloo_trainer.py](tests/test_rloo_trainer.py)
- [trl/rewards/__init__.py](trl/rewards/__init__.py)
- [trl/rewards/accuracy_rewards.py](trl/rewards/accuracy_rewards.py)
- [trl/rewards/other_rewards.py](trl/rewards/other_rewards.py)
- [trl/trainer/distillation_trainer.py](trl/trainer/distillation_trainer.py)
- [trl/trainer/grpo_trainer.py](trl/trainer/grpo_trainer.py)
- [trl/trainer/rloo_trainer.py](trl/trainer/rloo_trainer.py)

</details>



## Purpose and Scope

This page details the reward function system used by `GRPOTrainer` in `trl/trainer/grpo_trainer.py:142-180`. Reward functions score generated model completions to provide scalar reinforcement learning signals during group relative policy optimization. The system supports three distinct input types: pretrained model IDs (`str`), instantiated sequence classification models (`PreTrainedModel`), and custom synchronous or asynchronous callable functions. For details on GRPO loss variants and policy updates, see [GRPO Loss Variants and Clipping](#5.2).

Sources: `trl/trainer/grpo_trainer.py:127-128`, `trl/trainer/grpo_trainer.py:142-180`

---

## Reward Function Input Types

The GRPO reward function system is typed via the `RewardFunc` alias defined in `trl/trainer/grpo_trainer.py:127-128`:

```python
RewardFunc = str | PreTrainedModel | Callable[..., list[float | None]]
```

### Type 1: Model ID Strings

When a `str` is passed as a reward function, it is interpreted as a Hugging Face model repository ID or local directory path. During initialization in `GRPOTrainer.__init__`, it is loaded as an outcome-supervised reward model using `AutoModelForSequenceClassification.from_pretrained()` with `num_labels=1`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputID["Model ID String<br/>'trl-internal-testing/tiny-Qwen2ForSequenceClassification-2.5'"]
    end
    subgraph "Code Entity Space"
        LoadFunc["AutoModelForSequenceClassification.from_pretrained()"]
        ModelObj["PreTrainedModel<br/>num_labels=1"]
        TokenizerObj["AutoTokenizer.from_pretrained()"]
        ForwardExec["model(input_ids) -> logits"]
    end
    InputID --> LoadFunc
    LoadFunc --> ModelObj
    InputID --> TokenizerObj
    ModelObj --> ForwardExec
    TokenizerObj --> ForwardExec
```

Sources: `trl/trainer/grpo_trainer.py:367-384`, `trl/trainer/grpo_trainer.py:407-421`

### Type 2: PreTrainedModel Instances

Users can pass an already instantiated `PreTrainedModel` object (specifically a sequence classification model). The trainer inspects and configures its padding token ID at `trl/trainer/grpo_trainer.py:418`:

```python
reward_func.config.pad_token_id = reward_processing_class.pad_token_id
```

This ensures correct logit extraction from the last valid non-padded token position in each completion sequence.

Sources: `trl/trainer/grpo_trainer.py:408-419`

### Type 3: Custom Callable Functions

Custom functions provide maximum flexibility. They receive prompts, completions, and token IDs via `**kwargs` and return a list of rewards. 

Signature requirements:
- Must accept `**kwargs` for forward compatibility (`trl/trainer/grpo_trainer.py:126`).
- Must return a `list[float | None]` where each element corresponds to a completion in the group (`trl/trainer/grpo_trainer.py:127`). Returning `None` skips the sample in multi-task setups.

Sources: `trl/trainer/grpo_trainer.py:125-128`, `trl/trainer/grpo_trainer.py:179-185`

---

## Reward Function Architecture

The architecture bridges user-supplied reward descriptors with execution pipelines inside `GRPOTrainer`.

```mermaid
graph TB
    subgraph "Conceptual Input"
        CF["reward_funcs: list[RewardFunc]"]
    end
    subgraph "Initialization [trl/trainer/grpo_trainer.py]"
        InitBlock["GRPOTrainer.__init__()"]
        CheckStr["isinstance(func, str)"]
        LoadSC["AutoModelForSequenceClassification.from_pretrained()"]
        CheckAsync["inspect.iscoroutinefunction()"]
        DaemonLoop["start_event_loop_in_daemon()"]
    end
    subgraph "Execution [trl/trainer/grpo_trainer.py]"
        ComputeRewards["_compute_rewards()"]
        SyncCall["Sync callable execution"]
        AsyncCall["asyncio.gather() in async_loop"]
        ModelInf["PreTrainedModel forward pass"]
    end
    CF --> InitBlock
    InitBlock --> CheckStr
    CheckStr -->|"True"| LoadSC
    InitBlock --> CheckAsync
    CheckAsync -->|"Has async"| DaemonLoop
    CF --> ComputeRewards
    ComputeRewards --> SyncCall
    ComputeRewards --> AsyncCall
    ComputeRewards --> ModelInf
```

Sources: `trl/trainer/grpo_trainer.py:367-421`, `trl/trainer/grpo_trainer.py:494-503`, `trl/trainer/grpo_trainer.py:1293-1463`

---

## Async Reward Functions and Concurrent Execution

GRPO supports asynchronous custom reward functions (e.g., API calls to external evaluators or databases). When any reward function is identified as a coroutine function (`inspect.iscoroutinefunction()`), an event loop thread is spawned (`trl/trainer/grpo_trainer.py:497`):

```python
if self._has_async_funcs:
    self.async_loop_thread, self.async_loop, self.async_loop_ready_event = start_event_loop_in_daemon(
        name="GRPOTrainer-AsyncLoop"
    )
    self.async_loop_ready_event.wait()
    atexit.register(shutdown_event_loop_in_daemon, self.async_loop_thread, self.async_loop)
```

Async reward functions execute concurrently via `asyncio.gather()` inside `_compute_rewards()` to minimize latency.

Sources: `trl/trainer/grpo_trainer.py:494-503`, `trl/trainer/grpo_trainer.py:1398-1429`, `trl/trainer/utils.py:92-108`

---

## Multi-Task Training with Conditional `None` Returns

Reward functions can return `None` for specific samples where the reward criterion does not apply (`trl/trainer/grpo_trainer.py:180-185`). 

### Filtering and Masking Logic
During aggregation (`trl/trainer/grpo_trainer.py:1449-1463`), the trainer masks out `None` values per reward function and computes the weighted average over only the applicable functions:

```python
applicable_reward_mask = [[r is not None for r in rewards_per_func] for rewards_per_func in all_rewards]
for i, (rewards_per_func, applicable_mask) in enumerate(zip(all_rewards, applicable_reward_mask)):
    valid_rewards = [r for r, is_valid in zip(rewards_per_func, applicable_mask) if is_valid]
    valid_weights = self.reward_weights[[j for j, is_valid in enumerate(applicable_mask) if is_valid]]
    if len(valid_rewards) > 0:
        final_rewards[i] = sum(r * w for r, w in zip(valid_rewards, valid_weights)) / valid_weights.sum()
```

Sources: `trl/trainer/grpo_trainer.py:1449-1463`, `tests/test_grpo_trainer.py:691-731`

---

## Reward Weights

When multiple reward functions are provided, their contributions are scaled by `reward_weights` defined in `GRPOConfig` (`trl/trainer/grpo_config.py`).

- If `reward_weights` is provided, its length must match `reward_funcs` (`trl/trainer/grpo_trainer.py:386-396`).
- If omitted, a tensor of ones `torch.ones(len(reward_funcs))` is assigned.
- Aggregation divides by `valid_weights.sum()` to keep the scale invariant to the number of applicable reward functions.

Sources: `trl/trainer/grpo_trainer.py:386-396`, `trl/trainer/grpo_config.py:196-198`

---

## Built-in Reward Functions

TRL provides pre-packaged reward callables in the `trl/rewards/` package (`trl/rewards/__init__.py:21-25`):

| Function | Module Path | Description |
| :--- | :--- | :--- |
| `accuracy_reward` | `trl/rewards/accuracy_rewards.py:28` | Verifies mathematical equality against ground truth using `math_verify`. |
| `reasoning_accuracy_reward` | `trl/rewards/accuracy_rewards.py:117` | Extracts final answer following reasoning block delimiters (e.g., `</think>`) and verifies accuracy. |
| `think_format_reward` | `trl/rewards/format_rewards.py:19` | Rewards completions that properly enclose reasoning inside `` tags. |
| `get_repetition_penalty_reward` | `trl/rewards/other_rewards.py:18` | Penalizes repetitive n-grams in completion token IDs to prevent degenerate loops. |
| `get_soft_overlong_punishment` | `trl/rewards/other_rewards.py:83` | Applies a soft length penalty past a configured cache threshold without rewarding short completions. |

Sources: `trl/rewards/__init__.py:21-35`, `trl/rewards/accuracy_rewards.py:28-178`, `trl/rewards/format_rewards.py`, `trl/rewards/other_rewards.py:18-139`

---

## Per-Function Metrics Logging

To diagnose multi-reward training dynamics, `GRPOTrainer` logs individual metrics per reward function (`trl/trainer/grpo_trainer.py:1433-1448`):

- `reward/{func_name}/mean`: Mean score returned by the specific function (ignoring `None` values).
- `reward/{func_name}/std`: Standard deviation of scores from the function.
- `reward`: Overall mean score after weighted aggregation across functions.
- `reward_std`: Standard deviation of final aggregated rewards across the batch.

Sources: `trl/trainer/grpo_trainer.py:1433-1448`, `trl/trainer/grpo_trainer.py:699`

---

## Input Format Handling and Processing Classes

Reward functions process prompts and completions formatted as either plain text strings or conversational message lists (`trl/trainer/grpo_trainer.py:66-67`). Conversational datasets are automatically detected via `is_conversational()` (`trl/trainer/grpo_trainer.py:1294`).

Each reward model can also be paired with a dedicated processing class or tokenizer via `reward_processing_classes` (`trl/trainer/grpo_trainer.py:407-421`), ensuring correct tokenization and padding for sequence classification models when they differ from the policy model.

Sources: `trl/trainer/grpo_trainer.py:66-69`, `trl/trainer/grpo_trainer.py:407-421`, `trl/trainer/grpo_trainer.py:1293-1295`

---

# Page: GRPO Loss Variants and Clipping

# GRPO Loss Variants and Clipping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/gmpo.md](docs/source/gmpo.md)
- [docs/source/iw_opd_trainer.md](docs/source/iw_opd_trainer.md)
- [tests/experimental/test_gmpo_trainer.py](tests/experimental/test_gmpo_trainer.py)
- [trl/experimental/gmpo/__init__.py](trl/experimental/gmpo/__init__.py)
- [trl/experimental/gmpo/gmpo_config.py](trl/experimental/gmpo/gmpo_config.py)
- [trl/experimental/gmpo/gmpo_trainer.py](trl/experimental/gmpo/gmpo_trainer.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)

</details>



This page documents the loss formulations available in GRPO and its experimental variants (such as GMPO), their clipping mechanisms, normalization strategies, entropy control, and guidance on when to use each variant. For information about GRPO's reward function system, see [GRPO Reward Functions](#5.1). For a comprehensive overview of the GRPO algorithm itself, see [Group Relative Policy Optimization (GRPO)](#5).

## Purpose and Scope

GRPO offers multiple loss variants that differ in how they aggregate token-level losses and apply clipping to policy updates. This flexibility allows practitioners to choose formulations that best suit their training objectives:

- **Length bias mitigation**: Different normalization strategies affect how sequence length impacts the loss.
- **Stability control**: Clipping mechanisms constrain policy updates to prevent excessive deviations.
- **Entropy-based filtering**: Optional masking of low-entropy tokens to focus learning on uncertain regions.
- **Off-policy correction**: Mechanisms to handle distribution shift during training iterations.

Each loss variant is controlled via the `loss_type` parameter in `GRPOConfig` [trl/trainer/grpo_config.py:23-108](), with additional configuration options for clipping bounds (`epsilon`, `epsilon_high`), entropy masking (`top_entropy_quantile`), and off-policy handling.

Sources: [trl/trainer/grpo_config.py:23-108](), [docs/source/grpo_trainer.md:111-167]()

## Loss Variant Overview

The following diagram illustrates the relationship between the available loss types and their key characteristics:

Diagram: Loss Variants and Normalization Strategies
```mermaid
graph TB
    subgraph "Loss Variants"
        GRPO["grpo<br/>Sequence-level normalization"]
        DR_GRPO["dr_grpo<br/>Global constant normalization"]
        DAPO["dapo<br/>Token-level normalization"]
        BNPO["bnpo<br/>Local batch normalization"]
        CISPO["cispo<br/>Clips IS weights, not advantages"]
        SAPO["sapo<br/>Soft adaptive gating"]
        LUSPO["luspo<br/>Length-unbiased sequence loss"]
        GMPO["gmpo<br/>Geometric mean policy optimization"]
    end
    
    subgraph "Normalization Strategy"
        SEQ["Sequence-level:<br/>Divide by |o_i|"]
        CONST["Constant:<br/>Divide by L*G"]
        TOKEN["Token-level:<br/>Divide by Σ|o_i|"]
        LOCAL["Local batch:<br/>Divide by local Σ|o_i|"]
        GEOM["Geometric mean:<br/>exp(mean of log-ratios)"]
    end
    
    GRPO --> SEQ
    DR_GRPO --> CONST
    DAPO --> TOKEN
    BNPO --> LOCAL
    LUSPO --> SEQ
    GMPO --> GEOM
```

Sources: [trl/trainer/grpo_config.py:23-108](), [trl/experimental/gmpo/gmpo_trainer.py:22-124]()

### Loss Type Details

| Loss Type | Normalization | Clipping Target / Method | Paper / Origin | When to Use |
|-----------|--------------|--------------------------|----------------|-------------|
| `grpo` | Sequence-level (`1/|o_i|`) | Advantage-scaled IS | [DeepSeekMath](https://huggingface.co/papers/2402.03300) | Original formulation; susceptible to length bias |
| `dr_grpo` | Global constant (`1/(L*G)`) | Advantage-scaled IS | [Dr. GRPO](https://huggingface.co/papers/2503.20783) | Eliminates length bias with constant normalization |
| `dapo` | Token-level (`1/Σ|o_i|`) | Advantage-scaled IS | [DAPO](https://huggingface.co/papers/2503.14476) | **Default**; mitigates length bias in long CoT scenarios |
| `bnpo` | Local batch (`1/local Σ|o_i|`) | Advantage-scaled IS | TRL implementation | When `per_device_train_batch_size==1`, equivalent to GRPO |
| `cispo` | Token-level (`1/Σ|o_i|`) | IS weight only | [MiniMax-M1](https://huggingface.co/papers/2506.13585) | Alternative clipping strategy; use with higher `epsilon_high` |
| `sapo` | Sequence-level (`1/|o_i|`) | Soft gate function | [SAPO](https://huggingface.co/papers/2511.20347) | Smooth trust region; preserves off-policy learning signals |
| `luspo` | Sequence-level with length scaling | Advantage-scaled IS | [LUSPO](https://huggingface.co/papers/2602.05261) | Requires `importance_sampling_level="sequence"` |
| `gmpo` | Geometric mean over tokens | Log-space ratio clipping | [GMPO](https://huggingface.co/papers/2507.20673) | Maximizes geometric mean of token ratios; wide clipping range (`±0.4`) |

Sources: [trl/trainer/grpo_config.py:23-108](), [trl/experimental/gmpo/gmpo_trainer.py:22-124]()

## Clipping Mechanisms

### Standard Clipping (`epsilon`)

The core clipping mechanism in GRPO constrains the importance sampling ratio to prevent excessive policy updates. The ratio between the current policy and the old policy is defined as:

$$
r_{i,t}(\theta) = \frac{\pi_\theta(o_{i,t} \mid q, o_{i,<t})}{\pi_{\theta_{\text{old}}}(o_{i,t} \mid q, o_{i,<t})}
$$

The clipped ratio is applied to the advantage:

$$
\text{clip}(r_{i,t}(\theta), 1 - \epsilon, 1 + \epsilon) \hat{A}_{i,t}
$$

The `epsilon` parameter controls the clipping bounds [trl/trainer/grpo_config.py:23-108](). When `num_iterations > 1`, this prevents the policy from changing too quickly relative to the data-generating policy.

Sources: [trl/trainer/grpo_config.py:23-108]()

### Two-Sided Clipping (`epsilon_high`)

The `epsilon_high` parameter enables asymmetric clipping bounds, providing independent control over the upper clipping threshold:

$$
\text{clip}(r_{i,t}(\theta), 1 - \epsilon, 1 + \epsilon_{\text{high}})
$$

This is particularly useful for loss types like `cispo` which recommend higher upper bounds. If `epsilon_high` is not specified, it defaults to the same value as `epsilon`.

Sources: [trl/trainer/grpo_config.py:23-108]()

## Normalization Strategies

### Sequence-Level Normalization (`grpo`, `sapo`, `luspo`)

Original GRPO normalization averages losses over sequences, then over the group:

$$
\mathcal{L}_{\text{GRPO}}(\theta) = - \frac{1}{G} \sum_{i=1}^G \frac{1}{|o_i|} \sum_{t=1}^{|o_i|} l_{i,t}
$$

This can introduce length bias, where shorter completions receive stronger gradients per token.

### Global Constant Normalization (`dr_grpo`)

Dr. GRPO eliminates length bias by dividing by a constant rather than sequence length:

$$
\mathcal{L}_{\text{Dr. GRPO}}(\theta) = - \frac{1}{LG} \sum_{i=1}^G \sum_{t=1}^{|o_i|} l_{i,t}
$$

where $L$ is `max_completion_length` and $G$ is `num_generations`.

### Token-Level Normalization (`dapo`, `cispo`)

DAPO normalizes over the total number of active tokens in the global accumulated batch:

$$
\mathcal{L}_{\text{DAPO}}(\theta) = - \frac{1}{\sum_{i=1}^G |o_i|} \sum_{i=1}^G \sum_{t=1}^{|o_i|} l_{i,t}
$$

Sources: [trl/trainer/grpo_config.py:23-108](), [docs/source/grpo_trainer.md:111-139]()

## Advanced Masking and Filtering

### Entropy-Based Token Masking

The `top_entropy_quantile` parameter enables filtering tokens based on their entropy. Setting this below 1.0 keeps only the highest-entropy (most uncertain) tokens in the loss computation [trl/experimental/gmpo/gmpo_trainer.py:70-74]().

### Truncated Completion Masking

Excluding completions that reach `max_completion_length` without an EOS token prevents penalizing incomplete reasoning chains.

Sources: [trl/experimental/gmpo/gmpo_trainer.py:70-74]()

## GSPO and GMPO Variants

### Geometric-Mean Policy Optimization (`GMPOConfig`, `GMPOTrainer`)

Geometric-Mean Policy Optimization (GMPO) maximizes the *geometric* mean of token-level importance ratios instead of the arithmetic mean [trl/experimental/gmpo/gmpo_trainer.py:22-32](). Because the geometric mean is less sensitive to outlier ratios, policy updates are more stable and tolerate a wider clipping range.

In `GMPOTrainer`, clipping is performed in *log space* before the geometric mean is computed [trl/experimental/gmpo/gmpo_trainer.py:85-104]():

```python
log_ratio = per_token_logps - old_per_token_logps
clamped_log_ratio = torch.clamp(log_ratio, min=-self.epsilon_low, max=self.epsilon_high)
clipped_log_ratio = torch.where(
    advantages_col > 0,
    torch.minimum(log_ratio, clamped_log_ratio),
    torch.maximum(log_ratio, clamped_log_ratio),
)
log_importance_weights = (clipped_log_ratio * seq_mask).sum(-1) / seq_mask.sum(-1).clamp(min=1.0)
coef = torch.exp(log_importance_weights)
per_sequence_loss = -coef * advantages
```

`GMPOConfig` inherits all parameters from `GRPOConfig` but defaults `epsilon` to `0.4` in log space [trl/experimental/gmpo/gmpo_config.py:21-47]().

Sources: [trl/experimental/gmpo/gmpo_trainer.py:22-124](), [trl/experimental/gmpo/gmpo_config.py:21-47]()

## Code Entity Mapping

Diagram: Code Entity Mapping for GRPO and GMPO Loss Variants
```mermaid
classDiagram
    class GRPOConfig {
        +str loss_type
        +float epsilon
        +float epsilon_high
        +float top_entropy_quantile
    }
    class GMPOConfig {
        +float epsilon
    }
    class GRPOTrainer {
        +compute_loss(model, inputs)
        +_get_per_token_logps_and_entropies(...)
    }
    class GMPOTrainer {
        +_compute_loss(model, inputs)
    }

    GRPOConfig <|-- GMPOConfig : inherits
    GRPOTrainer <|-- GMPOTrainer : inherits
    GMPOTrainer --> GMPOConfig : uses
    GRPOTrainer --> GRPOConfig : uses
```

Sources: [trl/trainer/grpo_config.py:23-108](), [trl/experimental/gmpo/gmpo_trainer.py:22-43](), [trl/experimental/gmpo/gmpo_config.py:21-47]()

## Choosing a Loss Variant

| Use Case | Recommended Loss | Additional Config |
|----------|------------------|-------------------|
| **General training** | `dapo` | Default settings |
| **Long chain-of-thought** | `dapo` or `dr_grpo` | `mask_truncated_completions=True` |
| **Eliminate length bias** | `dr_grpo` | Set `max_completion_length` |
| **High stability / exploration** | `gmpo` | Use `GMPOConfig` with `epsilon=0.4` |
| **Smooth trust region** | `sapo` | `sapo_temperature_pos/neg` |
| **Alternative clipping** | `cispo` | `epsilon_high=5.0` |

Sources: [trl/trainer/grpo_config.py:23-108](), [trl/experimental/gmpo/gmpo_trainer.py:22-32]()

---

# Page: REINFORCE Leave-One-Out (RLOO)

# REINFORCE Leave-One-Out (RLOO)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/grpo_trainer.md](docs/source/grpo_trainer.md)
- [docs/source/rloo_trainer.md](docs/source/rloo_trainer.md)
- [tests/test_distillation_trainer.py](tests/test_distillation_trainer.py)
- [tests/test_grpo_trainer.py](tests/test_grpo_trainer.py)
- [tests/test_rloo_trainer.py](tests/test_rloo_trainer.py)
- [trl/trainer/distillation_trainer.py](trl/trainer/distillation_trainer.py)
- [trl/trainer/grpo_trainer.py](trl/trainer/grpo_trainer.py)
- [trl/trainer/rloo_trainer.py](trl/trainer/rloo_trainer.py)

</details>



## Purpose and Scope

This page documents the REINFORCE Leave-One-Out (RLOO) training method in TRL, an online reinforcement learning algorithm for language model post-training. RLOO uses a leave-one-out baseline for variance reduction in the REINFORCE algorithm, as described in the foundational paper [Back to Basics: Revisiting REINFORCE Style Optimization for Learning from Human Feedback in LLMs](https://huggingface.co/papers/2402.14740) [trl/trainer/rloo_trainer.py:114-116]().

**Scope**: This page provides a high-level parent overview of the `RLOOTrainer` architecture, reward function integration, and optimization strategy. Detailed parameter documentation, example launcher scripts, and comparative analysis are covered in [RLOO Configuration and Examples](#6.1). Low-level sampling primitives, generation buffering, and training utilities located in `trl/trainer/utils.py` are detailed in [Sampling, Buffering and Training Utilities](#6.2).

---

## Core Architecture and Code Mapping

The RLOO infrastructure centers on `RLOOTrainer`, which inherits from `_BaseTrainer` and integrates configuration via `RLOOConfig` [trl/trainer/rloo_trainer.py:59-61,112](). It coordinates model weight management, distributed training setup, and policy optimization.

### Diagram 1: RLOO Training Infrastructure and Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space"
        BaseInfrastructure["Base Trainer Infrastructure"]
        ConfigLayer["Algorithm Configuration"]
        BatchingStrategy["Prompt Repeat Batching"]
    end

    subgraph "Code Entity Space"
        BaseTrainer["_BaseTrainer<br/>trl/trainer/base_trainer.py"]
        RLOOTrainer["RLOOTrainer<br/>trl/trainer/rloo_trainer.py"]
        RLOOConfig["RLOOConfig<br/>trl/trainer/rloo_config.py"]
        RepeatSampler["RepeatSampler<br/>trl/trainer/utils.py"]
    end

    BaseInfrastructure --> BaseTrainer
    BaseTrainer --> RLOOTrainer
    ConfigLayer --> RLOOConfig
    RLOOConfig --> RLOOTrainer
    BatchingStrategy --> RepeatSampler
    RepeatSampler --> RLOOTrainer
```
Sources: [trl/trainer/base_trainer.py](), [trl/trainer/rloo_trainer.py:59-112](), [trl/trainer/rloo_config.py:23-25](), [trl/trainer/utils.py:80]()

The trainer handles model initialization across string identifiers, pre-trained instances, or PEFT adapters [trl/trainer/rloo_trainer.py:136-148](). For deep details on configuration arguments, validation checks, and specific launcher scripts (such as `rloo_math`), see [RLOO Configuration and Examples](#6.1).

Sources: [trl/trainer/rloo_trainer.py:135-148]()

---

## Reward Integration and Training Loop

RLOO processes prompts by generating multiple completions per prompt using `RepeatSampler` [trl/trainer/rloo_trainer.py:62-63](). Rewards are computed via string model IDs, `PreTrainedModel` instances, or custom callables [trl/trainer/rloo_trainer.py:109]().

### Diagram 2: RLOO Workflow and Shared Utilities
```mermaid
graph TB
    subgraph "Natural Language Space"
        DatasetIteration["Iterable Dataset Replication"]
        RewardScoring["Reward and KL Computation"]
        LogitsComputation["Per-Token Log Probabilities"]
    end

    subgraph "Code Entity Space"
        RepeatDataset["repeat_iterable_dataset<br/>trl/trainer/utils.py"]
        ComputeRewards["_compute_rewards<br/>trl/trainer/rloo_trainer.py"]
        GetLogps["_get_per_token_logps_and_entropies<br/>trl/trainer/rloo_trainer.py"]
        FusedHead["add_fused_lm_head<br/>trl/trainer/utils.py"]
    end

    DatasetIteration --> RepeatDataset
    RepeatDataset --> ComputeRewards
    RewardScoring --> ComputeRewards
    LogitsComputation --> GetLogps
    GetLogps --> FusedHead
```
Sources: [trl/trainer/rloo_trainer.py:77-81](), [trl/trainer/utils.py]()

The core innovation of RLOO is the leave-one-out baseline calculation, which takes a group of $G$ completions and defines each completion's baseline as the average reward of all *other* completions in that group [trl/trainer/rloo_trainer.md:94-103](). For deep technical details on sampling primitives, buffering mechanics, selective log-softmax, and MFU computations, refer to [Sampling, Buffering and Training Utilities](#6.2).

Sources: [trl/trainer/rloo_trainer.md:94-103]()

---

## Algorithm Comparison: RLOO vs. GRPO

While both RLOO and Group Relative Policy Optimization (GRPO) operate as group-based on-policy RL algorithms without a learned critic network, they differ in advantage normalization and baseline computation:

- **GRPO**: Normalizes rewards across the group using mean and standard deviation, or global batch statistics [docs/source/grpo_trainer.md:68-79]().
- **RLOO**: Utilizes a leave-one-out mean baseline where each generated completion is evaluated relative to the average of the remaining $G-1$ completions in its prompt group [trl/trainer/rloo_trainer.md:94-103]().

For guidance on when to select RLOO over GRPO, along with benchmark results and example configurations, see [RLOO Configuration and Examples](#6.1).

Sources: [docs/source/grpo_trainer.md:68-79](), [trl/trainer/rloo_trainer.md:94-103]()

---

# Page: RLOO Configuration and Examples

# RLOO Configuration and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [trl/scripts/distillation.py](trl/scripts/distillation.py)
- [trl/scripts/dpo.py](trl/scripts/dpo.py)
- [trl/scripts/grpo.py](trl/scripts/grpo.py)
- [trl/scripts/kto.py](trl/scripts/kto.py)
- [trl/scripts/reward.py](trl/scripts/reward.py)
- [trl/scripts/rloo.py](trl/scripts/rloo.py)
- [trl/scripts/sft.py](trl/scripts/sft.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)

</details>



REINFORCE Leave-One-Out (RLOO) is an on-policy reinforcement learning algorithm implemented via the `RLOOTrainer` class in TRL. It optimizes foundation models using a REINFORCE-style objective where the baseline for each completion is computed by averaging the rewards of all other completions within the same group (leave-one-out baseline). This page details the configuration parameters in `RLOOConfig`, advantage calculation and normalization options, constraints on `num_generations`, example scripts (`trl/scripts/rloo.py`), and guidance on when to choose RLOO over GRPO.

Sources: [trl/trainer/rloo_config.py:23-116](), [trl/scripts/rloo.py:1-66]()

---

## RLOO Configuration Parameters

The `RLOOConfig` dataclass manages parameters specific to the RLOOTrainer, inheriting from `_BaseConfig` and extending transformers `TrainingArguments`.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `num_generations` | `int` | `2` | Number of completions to sample per prompt. Effective batch size must be evenly divisible by this value. [trl/trainer/rloo_config.py:59-61]() |
| `num_generations_eval` | `int` | `None` | Number of completions sampled during evaluation. Defaults to `num_generations` if `None`. [trl/trainer/rloo_config.py:62-64]() |
| `max_completion_length` | `int` | `512` | Maximum token length for generated completions. [trl/trainer/rloo_config.py:65-66]() |
| `ds3_gather_for_generation` | `bool` | `True` | Gathers policy model weights for DeepSpeed ZeRO-3 generation speedups. [trl/trainer/rloo_config.py:67-71]() |
| `shuffle_dataset` | `bool` | `True` | Whether to shuffle the training dataset. [trl/trainer/rloo_config.py:72-73]() |
| `pad_to_multiple_of` | `int` or `str` | `"auto"` | Pads prompt and completion IDs to multiples of this value. [trl/trainer/rloo_config.py:74-76]() |
| `temperature` | `float` | `1.0` | Sampling temperature for rollouts. [trl/trainer/rloo_config.py:87-88]() |

Sources: [trl/trainer/rloo_config.py:23-116]()

---

## Algorithm and Advantage Calculation

RLOO eliminates the need for a separate value network (critic) by leveraging a group-based variance reduction technique.

### Leave-One-Out Baseline Logic
For a group of $G$ completions per prompt, the reward for completion $i$ is evaluated. The leave-one-out baseline $b_i$ is defined as:
$$b_i = \frac{1}{G-1} \sum_{j \neq i} r_j$$
$$A_i = r_i - b_i$$

When `normalize_advantages` is enabled, the advantages within the group can be further normalized (scaled by standard deviation or zero-meaned depending on configuration flags) to stabilize policy updates.

### Natural Language to Code Entity Mapping: Training Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        NLPrompt["User Prompts & Evaluation Tasks"]
        NLScore["Model or Programmatic Rewards"]
    end

    subgraph "Code Entity Space"
        NLPrompt --> DS["train_dataset"]
        DS --> RS["RepeatSampler"]
        RS --> CB["Prompt Batch"]
        CB --> Model["Policy Model (π_θ)"]
        Model --> Gen["G Completions"]
        Gen --> RF["reward_funcs Registry"]
        RF --> Acc["accuracy_reward"]
        RF --> Think["think_format_reward"]
        Acc & Think --> Rew["Raw Rewards (r_i)"]
        Rew --> Baseline["Leave-One-Out Baseline (b_i)"]
        Baseline --> Adv["Advantages (A_i = r_i - b_i)"]
        Adv --> Loss["Clipped RLOO Loss Objective"]
        Loss --> Opt["Backpropagation & Updates"]
    end

    style Model stroke-width:2px
    style RS stroke-width:2px
    style Loss stroke-width:2px
```

Sources: [trl/trainer/rloo_config.py:23-116](), [trl/scripts/rloo.py:68-147]()

---

## The `num_generations` Constraint and Batching

1. **Minimum Group Size**: `num_generations` must be strictly $\ge 2$ because calculating a leave-one-out baseline requires at least one "other" completion to average against.
2. **Batch Divisibility**: The effective training batch size—calculated as `num_processes * per_device_batch_size * gradient_accumulation_steps`—must be evenly divisible by `num_generations`. Failure to meet this requirement raises a configuration error during initialization.

Sources: [trl/trainer/rloo_config.py:59-61]()

---

## Example Scripts: `rloo_math` and Custom Reward Integration

The CLI and script wrapper `trl/scripts/rloo.py` provides a standardized entry point for executing RLOO training with built-in or custom reward functions.

### Script Execution and Reward Registry
The script parses `RLOOScriptArguments`, mapping reward names like `accuracy_reward`, `reasoning_accuracy_reward`, `think_format_reward`, and `get_soft_overlong_punishment` to executable callables before initializing `RLOOTrainer`.

### Natural Language to Code Entity Mapping: VLM and Script Execution

```mermaid
graph LR
    subgraph "Natural Language / Task Space"
        Task["Math / Visual Reasoning Datasets"]
        RewardDef["Format & Accuracy Criteria"]
    end

    subgraph "Code Entity Space"
        Task --> Script["trl/scripts/rloo.py"]
        Script --> Parser["TrlParser / RLOOScriptArguments"]
        Parser --> Trainer["RLOOTrainer"]
        Trainer --> Config["RLOOConfig"]
        RewardDef --> Registry["accuracy_reward / think_format_reward"]
        Registry --> Trainer
    end

    style Trainer stroke-width:2px
    style Script stroke-width:2px
```

Sources: [trl/scripts/rloo.py:34-111]()

---

## When to Choose RLOO over GRPO

| Feature / Dimension | RLOO (REINFORCE Leave-One-Out) | GRPO (Group Relative Policy Optimization) |
| :--- | :--- | :--- |
| **Advantage Estimation** | Leave-one-out mean baseline ($r_i - b_i$) | Group Z-score normalization (Mean & Std) |
| **Core Objective** | Sequence-level REINFORCE formulation | PPO-style token-level clipping objective |
| **Computational Overhead** | Lower (no token-level probability ratio clipping across all sequence tokens) | Slightly higher (token-level ratio tracking and clipping) |
| **Variance Control** | Relies entirely on group size ($G$) baseline subtraction | Uses both mean subtraction and standard deviation scaling |
| **Use Case Recommendation** | Lightweight online RL experiments where sequence-level credit assignment is sufficient | Standard frontier alignment tasks requiring robust token-level updates and clipping |

Sources: [trl/trainer/rloo_config.py:23-116](), [trl/trainer/grpo_config.py:23-108]()

---

# Page: Sampling, Buffering and Training Utilities

# Sampling, Buffering and Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_utils.py](tests/test_utils.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



The module `trl/trainer/utils.py` [trl/trainer/utils.py:1-1951]() houses core helper functions, classes, and performance metrics shared across reinforcement learning (RL) trainers in TRL, such as `GRPOTrainer` and `RLOOTrainer`. These utilities handle specialized batch sampling, dataset repetition for multi-generation groups, memory-efficient log probability and entropy calculations, fused linear head injections, and hardware efficiency tracking via Model FLOPs Utilization (MFU).

---

## 1. Sampling and Dataset Iteration

Group-based policy optimization algorithms (like GRPO and RLOO) require generating multiple rollouts per input prompt. To achieve this efficiently without modifying the underlying Hugging Face `DataLoader` architecture, TRL implements custom samplers and iterable dataset wrappers.

### `RepeatSampler`

`RepeatSampler` is a custom PyTorch `Sampler` designed to repeat each index in a dataset a specified number of times [trl/trainer/utils.py:1-1951](). This is essential when a trainer needs to generate $G$ completions for every individual prompt in a batch before computing group-normalized advantages.

- **Implementation Flow**: It takes an underlying sampler or dataset length and multiplies the yielded indices or repeats them sequentially/interleaved depending on the configuration.
- **Role in RL**: Ensures that prompt-level metadata aligns cleanly across multiple generation passes during rollout collection.

```mermaid
graph TD
    sub5["DatasetIndices"] -->|Input| sub6["RepeatSampler"]
    sub6 -->|RepeatEachIndex_G_Times| sub7["ExtendedBatchIndices"]
    sub7 -->|DataLoader| sub8["GroupedRolloutBatch"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
    style sub8 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: `RepeatSampler` index duplication workflow for group rollout generation.*

Sources: `[trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

### `repeat_iterable_dataset`

When training on streaming datasets (`IterableDataset`), standard PyTorch repetition samplers cannot be applied because lengths are undefined and items are streamed on-the-fly. The `repeat_iterable_dataset` utility wraps an `IterableDataset` to dynamically repeat each yielded sample $N$ times [trl/trainer/utils.py:1-1951]().

- **Data Flow**: Intercepts the iterator stream, caches or yields consecutive duplicates of each data record, and maintains synchronization across distributed processes.

Sources: `[trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

---

## 2. Log Probabilities and Entropy Computation

RL policy optimization relies heavily on calculating exact token-level log probabilities and entropy under the current policy model. Doing this naively over large vocabulary dimensions can lead to memory bottlenecks.

### `selective_log_softmax`

`selective_log_softmax` computes the log probabilities specifically for a set of target token IDs rather than materializing the full vocabulary-sized log-softmax matrix [trl/trainer/utils.py:1-1951]().

- **Memory Optimization**: Avoids allocating large intermediate tensors of shape `(batch_size, seq_len, vocab_size)`, significantly reducing VRAM consumption during policy updates.
- **Triton Integration**: When Triton is available, it leverages optimized fused kernels (`_fused_logprob_entropy`) to compute selective log probabilities and entropy in a single GPU pass [trl/trainer/utils.py:69-71]().

Sources: `[trl/trainer/utils.py:69-71](), [trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

### `entropy_from_logits`

`entropy_from_logits` computes the Shannon entropy of the predictive distribution directly from raw model logits [trl/trainer/utils.py:1-1951]().

- **Role in Training**: Used to calculate policy entropy bonuses or entropy regularization losses, discouraging premature convergence to deterministic token choices during on-policy exploration.

Sources: `[trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

### `add_fused_lm_head`

`add_fused_lm_head` injects or wraps language model head operations to support fused loss implementations (such as Liger kernels) [trl/trainer/utils.py:1-1951]().

- **Integration**: Works alongside context managers like `maybe_gather_lm_head_ctx` to gather sharded ZeRO-3 parameters for the `lm_head` before passing them directly into custom fused loss functions [trl/trainer/utils.py:200-205]().

Sources: `[trl/trainer/utils.py:200-205](), [trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

---

## 3. Performance Tracking and MFU Computation

To monitor hardware utilization during intensive post-training jobs, TRL includes utilities for computing Model FLOPs Utilization (MFU) and theoretical FLOP counts.

### MFU Utilities

The module provides functions such as `compute_flops_per_token`, `compute_mfu`, `adjusted_mfu`, and `get_peak_flops` [trl/trainer/utils.py:1-1951]().

- **Calculation Logic**: 
  - `compute_flops_per_token` estimates the number of floating-point operations required per token based on transformer architecture dimensions (hidden size, number of layers, attention heads, vocabulary size).
  - `compute_mfu` compares the achieved FLOPs per second against the hardware's theoretical peak performance (e.g., A100/H100 Tensor Core peak TFLOPS).

```mermaid
graph TD
    sub0[ModelArchitectureConfig] -->|ExtractDimensions| sub1["compute_flops_per_token"]
    sub1 -->|TokenThroughput| sub2["compute_mfu"]
    sub3[HardwarePeakSpecs] -->|PeakTFLOPS| sub2
    sub2 -->|ModelFLOPsUtilization| sub4[TrainingMetricsLogger]

    style sub0 fill:none,stroke:#000,stroke-width:2px
    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: MFU computation and hardware efficiency tracking data flow.*

Sources: `[trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

---

## Code-to-Concept Mapping

The following mapping connects high-level RL training concepts to their concrete implementations in `trl/trainer/utils.py`:

```mermaid
graph LR
    sub9["GroupRolloutSampling"] -->|ImplementedBy| RepeatSampler["RepeatSampler"]
    sub10["StreamingDatasetRepeat"] -->|ImplementedBy| repeat_iterable_dataset["repeat_iterable_dataset"]
    sub11["MemoryEfficientLogProbs"] -->|ImplementedBy| selective_log_softmax["selective_log_softmax"]
    sub12["ExplorationRegularization"] -->|ImplementedBy| entropy_from_logits["entropy_from_logits"]
    sub13["HardwareEfficiency"] -->|ImplementedBy| compute_mfu["compute_mfu"]

    style sub9 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
    style sub11 fill:none,stroke:#000,stroke-width:2px
    style sub12 fill:none,stroke:#000,stroke-width:2px
    style sub13 fill:none,stroke:#000,stroke-width:2px
    style RepeatSampler fill:none,stroke:#000,stroke-width:2px
    style repeat_iterable_dataset fill:none,stroke:#000,stroke-width:2px
    style selective_log_softmax fill:none,stroke:#000,stroke-width:2px
    style entropy_from_logits fill:none,stroke:#000,stroke-width:2px
    style compute_mfu fill:none,stroke:#000,stroke-width:2px
```
*Figure 3: Mapping natural language training requirements to codebase primitives.*

Sources: `[trl/trainer/utils.py:1-1951]()`, `[tests/test_utils.py:31-60]()`

---

# Page: Additional Training Methods

# Additional Training Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [tests/experimental/test_gkd_trainer.py](tests/experimental/test_gkd_trainer.py)
- [tests/experimental/test_gold_trainer.py](tests/experimental/test_gold_trainer.py)
- [tests/experimental/test_utils.py](tests/experimental/test_utils.py)
- [tests/test_model_utils.py](tests/test_model_utils.py)
- [trl/experimental/gkd/gkd_config.py](trl/experimental/gkd/gkd_config.py)
- [trl/experimental/gkd/gkd_trainer.py](trl/experimental/gkd/gkd_trainer.py)
- [trl/experimental/gold/gold_config.py](trl/experimental/gold/gold_config.py)
- [trl/experimental/gold/gold_trainer.py](trl/experimental/gold/gold_trainer.py)
- [trl/experimental/utils.py](trl/experimental/utils.py)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)

</details>



This page provides a high-level overview of additional training algorithms and experimental trainers available in TRL beyond the core methods (SFT, DPO, GRPO, and RLOO). TRL organizes these supplementary methods into stable modules under `trl.trainer` and research-stage implementations under `trl.experimental`.

For details on core training methods, see pages [3](), [4](), [5](), and [6]().

---

## Architecture and Trainer Landscape

TRL maintains a clear separation between production-ready stable trainers and experimental research-stage algorithms. The base trainer infrastructure (`_BaseTrainer`) in [trl/trainer/base_trainer.py:63-143]() governs telemetry dispatch, model card generation, and common lifecycle hooks for all algorithms.

**Diagram: Natural Language Space to Code Entity Space for Supplementary Trainers**

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        KTO["Kahneman-Tversky Optimization"]
        ORPO["Odds Ratio Preference Optimization"]
        OnlineDPO["Online Direct Preference Optimization"]
        Distill["On-Policy Knowledge Distillation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        KTOTrainer["trl.trainer.kto_trainer.KTOTrainer\n(or trl.experimental.kto)"]
        ORPOTrainer["trl.experimental.orpo.orpo_trainer.ORPOTrainer"]
        OnlineDPOTrainer["trl.experimental.online_dpo.online_dpo_trainer.OnlineDPOTrainer"]
        DistillationTrainer["trl.trainer.distillation_trainer.DistillationTrainer"]
    end

    KTO --> KTOTrainer
    ORPO --> ORPOTrainer
    OnlineDPO --> OnlineDPOTrainer
    Distill --> DistillationTrainer
```

Sources: [trl/trainer/base_trainer.py:37-60](), [trl/trainer/kto_trainer.py:21-36](), [trl/experimental/orpo/orpo_trainer.py:1-40](), [trl/trainer/distillation_trainer.py:1-50]()

---

## 7.1 KTO and Preference Optimization Variants

Preference optimization variants extend alignment beyond standard paired DPO data by leveraging unpaired binary feedback (Kahneman-Tversky Optimization) or integrating preference penalties directly into supervised fine-tuning objectives (ORPO, CPO, A2PO). These methods address limitations in data collection and training stability.

For detailed documentation, configuration parameters, and code examples, see [KTO and Preference Optimization Variants](#7.1).

Sources: [docs/source/_toctree.yml:110-128](), [trl/trainer/kto_trainer.py:21-36]()

---

## 7.2 Online and Multi-Agent Methods

Online and on-policy methods generate completions dynamically during training rather than relying entirely on static datasets. This category includes `OnlineDPOTrainer`, `GKDTrainer`, `IWOPDTrainer`, and related multi-agent or environment-interacting algorithms under `trl.experimental`. These trainers allow models to explore state spaces and learn from self-generated outputs or live reward judges.

For detailed documentation and architectural patterns, see [Online and Multi-Agent Methods](#7.2).

Sources: [docs/source/_toctree.yml:104-128](), [trl/experimental/gkd/gkd_trainer.py:54-110]()

---

## 7.3 Self-Distillation and Experimental Trainers

The research-stage namespace under `trl.experimental/` hosts advanced distillation and self-improvement algorithms, including `SDFTTrainer`, `SDPOTrainer`, `GOLDTrainer`, `GKDTrainer`, and server-based distillation utilities. These implementations explore novel objectives like Generalized Jensen-Shannon Divergence, token-level logit distillation, and cross-tokenizer alignment.

For comprehensive coverage of experimental trainers, see [Self-Distillation and Experimental Trainers](#7.3).

Sources: [docs/source/_toctree.yml:114-132](), [trl/experimental/gold/gold_trainer.py:45-55]()

---

## 7.4 On-Policy Distillation (`DistillationTrainer`)

`DistillationTrainer` is the stable production-grade implementation for knowledge distillation in TRL [trl/trainer/distillation_trainer.py:1-50](). It supports generalized Jensen-Shannon Divergence (JSD) loss, chunked divergence kernels, teacher/student `lm_head` projection, tool suffix handling, and asynchronous distillation variants to compress large foundation models efficiently.

For complete technical specifications, see [On-Policy Distillation (DistillationTrainer)](#7.4).

Sources: [docs/source/_toctree.yml:20-22](), [trl/trainer/distillation_trainer.py:1-50]()

---

**Diagram: Code Hierarchy for Distillation and Preference Methods**

```mermaid
flowchart LR
    subgraph Stable["Stable Namespace"]
        DT["DistillationTrainer\n[trl/trainer/distillation_trainer.py]"]
        KT["KTOTrainer\n[trl/trainer/kto_trainer.py]"]
    end

    subgraph Experimental["Experimental Namespace"]
        GT["GKDTrainer\n[trl/experimental/gkd/gkd_trainer.py]"]
        GOT["GOLDTrainer\n[trl/experimental/gold/gold_trainer.py]"]
        ODT["OnlineDPOTrainer\n[trl/experimental/online_dpo/]"]
    end

    Base["_BaseTrainer\n[trl/trainer/base_trainer.py]"] --> DT
    Base --> KT
    Base --> GT
    Base --> GOT
    Base --> ODT
```

Sources: [trl/trainer/base_trainer.py:63-80](), [trl/experimental/gkd/gkd_trainer.py:54-60](), [trl/experimental/gold/gold_trainer.py:45-55]()

---

# Page: KTO and Preference Optimization Variants

# KTO and Preference Optimization Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/a2po_trainer.md](docs/source/a2po_trainer.md)
- [docs/source/cpo_trainer.md](docs/source/cpo_trainer.md)
- [tests/experimental/test_a2po_trainer.py](tests/experimental/test_a2po_trainer.py)
- [tests/experimental/test_cpo_trainer.py](tests/experimental/test_cpo_trainer.py)
- [tests/experimental/test_orpo_trainer.py](tests/experimental/test_orpo_trainer.py)
- [trl/experimental/a2po/__init__.py](trl/experimental/a2po/__init__.py)
- [trl/experimental/a2po/a2po_config.py](trl/experimental/a2po/a2po_config.py)
- [trl/experimental/a2po/a2po_trainer.py](trl/experimental/a2po/a2po_trainer.py)
- [trl/experimental/cpo/cpo_trainer.py](trl/experimental/cpo/cpo_trainer.py)
- [trl/experimental/orpo/orpo_trainer.py](trl/experimental/orpo/orpo_trainer.py)

</details>



This page documents preference optimization methods beyond DPO that are available in TRL: KTO (Kahneman-Tversky Optimization), ORPO (Odds Ratio Preference Optimization), CPO (Contrastive Preference Optimization), and A2PO (Optimal Advantage Regression). These methods provide alternative approaches to aligning language models with human preferences using different loss formulations, theoretical foundations, and experimental namespaces.

## Overview

Preference optimization methods train models to align with human preferences without requiring an explicit reward model or standard online RL loop. While DPO is the most established approach in TRL, several variants offer different theoretical foundations and practical tradeoffs:

```mermaid
graph TB
    subgraph "Preference and Offline Methods"
        DPO["DPOTrainer<br/>7+ loss variants<br/>Stable API"]
        KTO["KTOTrainer<br/>Prospect Theory<br/>Experimental"]
        ORPO["ORPOTrainer<br/>Odds Ratio<br/>Experimental"]
        CPO["CPOTrainer<br/>Contrastive<br/>Experimental"]
        A2PO["A2POTrainer<br/>Optimal Advantage Regression<br/>Experimental"]
    end
    
    subgraph "Theoretical Foundations"
        Bradley["Bradley-Terry Model"]
        Prospect["Prospect Theory"]
        OddsRatio["Odds Ratio"]
        Contrastive["Contrastive Learning"]
        AdvantageReg["Least-Squares Regression"]
    end
    
    subgraph "Dataset Requirements"
        Pairs["Paired Preferences<br/>(chosen, rejected)"]
        Binary["Binary Feedback<br/>(desirable, undesirable)"]
        Prompts["Prompt-Only with Verifier<br/>(offline value estimation)"]
    end
    
    DPO --> Bradley
    KTO --> Prospect
    ORPO --> OddsRatio
    CPO --> Contrastive
    A2PO --> AdvantageReg
    
    DPO --> Pairs
    CPO --> Pairs
    ORPO --> Pairs
    KTO --> Binary
    A2PO --> Prompts
```

**Sources:** [trl/experimental/kto/kto_trainer.py:158-180](), [trl/experimental/orpo/orpo_trainer.py:85-137](), [trl/experimental/cpo/cpo_trainer.py:74-127](), [trl/experimental/a2po/a2po_trainer.py:48-98]()

## KTO (Kahneman-Tversky Optimization)

KTO is based on Kahneman and Tversky's prospect theory from behavioral economics, which models how humans make decisions under uncertainty. Unlike DPO, which requires paired preference data (chosen vs rejected), KTO works with binary feedback indicating whether individual outputs are desirable or undesirable.

### Implementation and Data Flow

The `KTOTrainer` handles data processing through a specialized collator and a KL-divergence dataset generation step.

```mermaid
graph TD
    RawData["Raw Dataset<br/>(prompt, completion, label)"] --> Tokenize["KTOTrainer._tokenize_dict"]
    Tokenize --> KLGen["_get_kl_dataset<br/>(Rotates completions)"]
    KLGen --> Collator["DataCollatorForUnpairedPreference"]
    
    subgraph "Loss Computation"
        Model["model(completion_input_ids)"]
        RefModel["ref_model(completion_input_ids)"]
        KLModel["model(KL_completion_input_ids)"]
        KLRef["ref_model(KL_completion_input_ids)"]
        
        KTO_Loss["KTOTrainer.kto_loss"]
    end
    
    Collator --> Model
    Collator --> RefModel
    Collator --> KLModel
    Collator --> KLRef
    
    Model & RefModel & KLModel & KLRef --> KTO_Loss
```

**Key Code Entities:**
- `KTOTrainer`: The main training class `[trl/experimental/kto/kto_trainer.py:158]()`.
- `KTOConfig`: Configuration for hyperparameters like `beta`, `desirable_weight`, and `undesirable_weight` `[trl/experimental/kto/kto_config.py:22]()`.
- `DataCollatorForUnpairedPreference`: Assembles prompts and completions, handling padding and label masking `[trl/experimental/kto/kto_trainer.py:97]()`.
- `_get_kl_dataset`: Creates mismatched pairs of prompts and completions to estimate the KL term `[trl/experimental/kto/kto_trainer.py:86]()`.

**Sources:** [trl/experimental/kto/kto_trainer.py:86-155](), [trl/experimental/kto/kto_config.py:135-160]()

### Loss Variants
The `KTOTrainer` supports two loss types defined in `KTOConfig`:
1. `"kto"`: The standard KTO loss from the original paper `[trl/experimental/kto/kto_config.py:65]()`.
2. `"apo_zero_unpaired"`: An unpaired variant of the APO-zero loss `[trl/experimental/kto/kto_config.py:66]()`.

## ORPO (Odds Ratio Preference Optimization)

ORPO combines supervised fine-tuning (SFT) and preference alignment into a single stage. It appends a log odds ratio term to the standard NLL loss.

### Architecture

```mermaid
graph TB
    subgraph "ORPOTrainer Logic"
        Input["Batch<br/>(chosen, rejected)"]
        Policy["model (Policy)"]
        
        SFT_Loss["NLL Loss<br/>(on chosen)"]
        OR_Loss["Odds Ratio Loss<br/>(chosen vs rejected)"]
        
        TotalLoss["Combined Loss<br/>SFT + lambda * OR"]
    end
    
    Input --> Policy
    Policy --> SFT_Loss
    Policy --> OR_Loss
    SFT_Loss --> TotalLoss
    OR_Loss --> TotalLoss
```

**Key Code Entities:**
- `ORPOTrainer`: Implements the monolithic preference optimization `[trl/experimental/orpo/orpo_trainer.py:85]()`.
- `ORPOConfig`: Controls the `lambda` (weight of OR loss) and other SFT parameters `[trl/experimental/orpo/orpo_config.py:22]()`.
- `log1mexp`: A numerically stable utility for computing `log(1-exp(x))` used in the odds ratio calculation `[trl/experimental/orpo/orpo_trainer.py:78]()`.

**Sources:** [trl/experimental/orpo/orpo_trainer.py:78-137](), [trl/experimental/orpo/orpo_config.py:22-61]()

## CPO (Contrastive Preference Optimization)

CPO applies contrastive learning to preference optimization, specifically targeting machine translation and tasks where maximizing the margin between positive (chosen) and negative (rejected) samples is critical.

### Implementation Detail
- `CPOTrainer`: Inherits from `_BaseTrainer` and uses `DPODataCollatorWithPadding` by default `[trl/experimental/cpo/cpo_trainer.py:74-85]()`.
- It supports PEFT integration and can wrap models in `PeftModel` if a config is provided `[trl/experimental/cpo/cpo_trainer.py:102-106]()`.
- Integrates support for SimPO (Simple Preference Optimization) via `loss_type="simpo"` and alternative margin adjustments.

**Sources:** [trl/experimental/cpo/cpo_trainer.py:74-147]()

## A2PO (Optimal Advantage Regression)

A2PO (Optimal Advantage Regression) is a two-stage training paradigm designed to accelerate RL for LLM reasoning tasks `[trl/experimental/a2po/a2po_trainer.py:48-60]()`. It assumes a binary, verifiable reward ($r \in \{0, 1\}$) and separates optimization into offline value estimation and on-policy regression.

### Two-Stage Data Flow and Architecture

```mermaid
graph TD
    subgraph "Stage 1: Offline Value Estimation"
        Prompt["Prompt Dataset (prompt)"] --> RefGen["Reference Policy Sampling<br/>(num_value_samples completions)"]
        RefGen --> RewardEval["Reward Functions<br/>(reward_funcs)"]
        RewardEval --> VStar["Optimal Value Estimation<br/>V*(x) = beta1 * log(mean exp(r/beta1))"]
    end

    subgraph "Stage 2: On-Policy Regression"
        Prompt2["Prompt"] --> PolicyGen["Current Policy Generation<br/>(single completion y)"]
        PolicyGen --> ImplicitReward["Implicit Reward<br/>beta2 * log(pi(y|x) / pi_ref(y|x))"]
        VStar -. Cached Value .- RegressionLoss
        ImplicitReward --> RegressionLoss["Least Squares Loss<br/>(Implicit Reward - Advantage)^2"]
    end
```

**Key Code Entities:**
- `A2POTrainer`: Implements the two-stage A*-PO algorithm `[trl/experimental/a2po/a2po_trainer.py:48]()`.
- `A2POConfig`: Configuration containing `beta1`, `beta2`, `num_value_samples`, and generation parameters `[trl/experimental/a2po/a2po_config.py:21]()`.

**Sources:** [trl/experimental/a2po/a2po_trainer.py:48-150](), [trl/experimental/a2po/a2po_config.py:21-76]()

## Implementation Status Summary

| Trainer | Module Location | API Status | Import Recommendation |
|---------|----------------|------------|----------------------|
| `KTOTrainer` | `trl.experimental.kto` | Experimental | `from trl.experimental.kto import KTOTrainer` |
| `ORPOTrainer` | `trl.experimental.orpo` | Experimental | `from trl.experimental.orpo import ORPOTrainer` |
| `CPOTrainer` | `trl.experimental.cpo` | Experimental | `from trl.experimental.cpo import CPOTrainer` |
| `A2POTrainer` | `trl.experimental.a2po` | Experimental | `from trl.experimental.a2po import A2POTrainer` |
| `BCOTrainer` | `trl.experimental.bco` | Experimental | `from trl.experimental.bco import BCOTrainer` |

### Experimental Status
These trainers are located in the `trl/experimental/` directory. While they are functional and include full test suites (e.g., `tests/experimental/test_kto_trainer.py`, `tests/experimental/test_a2po_trainer.py`), the APIs are subject to change as they are promoted to the stable namespace.

**Sources:** [trl/experimental/kto/kto_trainer.py:1-40](), [trl/experimental/a2po/a2po_trainer.py:48-98](), [tests/experimental/test_kto_trainer.py:21-23]()

## When to Use Each Method

| Use Case | Recommended Method | Rationale |
|----------|-------------------|-----------|
| Binary feedback only (thumbs up/down) | KTO | Designed for unpaired desirable/undesirable labels `[trl/experimental/kto/kto_config.py:72-75]()`. |
| Memory constraints (no reference model) | ORPO | Reference-free monolithic objective `[trl/experimental/orpo/orpo_trainer.py:126-127]()`. |
| Machine Translation / Contrastive focus | CPO | Optimized for contrastive margins `[trl/experimental/cpo/cpo_trainer.py:115-116]()`. |
| LLM Reasoning with Verifiable Binary Rewards | A2PO | Two-stage value estimation and on-policy regression reducing overhead `[trl/experimental/a2po/a2po_trainer.py:48-60]()`. |
| Binary Classifier Optimization | BCO | Uses running statistics and a logistic classifier to anchor rewards `[trl/experimental/bco/bco_trainer.py:85-117]()`. |

**Sources:** [trl/experimental/kto/kto_config.py:62-75](), [trl/experimental/orpo/orpo_trainer.py:126-135](), [trl/experimental/a2po/a2po_trainer.py:48-60]()

---

# Page: Online and Multi-Agent Methods

# Online and Multi-Agent Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/gkd_trainer.md](docs/source/gkd_trainer.md)
- [docs/source/online_dpo_trainer.md](docs/source/online_dpo_trainer.md)
- [docs/source/orpo_trainer.md](docs/source/orpo_trainer.md)
- [tests/experimental/test_iw_opd_trainer.py](tests/experimental/test_iw_opd_trainer.py)
- [tests/experimental/test_online_dpo_trainer.py](tests/experimental/test_online_dpo_trainer.py)
- [tests/experimental/test_server_distillation_trainer.py](tests/experimental/test_server_distillation_trainer.py)
- [trl/experimental/cpo/cpo_config.py](trl/experimental/cpo/cpo_config.py)
- [trl/experimental/iw_opd/__init__.py](trl/experimental/iw_opd/__init__.py)
- [trl/experimental/iw_opd/iw_opd_config.py](trl/experimental/iw_opd/iw_opd_config.py)
- [trl/experimental/online_dpo/online_dpo_config.py](trl/experimental/online_dpo/online_dpo_config.py)
- [trl/experimental/online_dpo/online_dpo_trainer.py](trl/experimental/online_dpo/online_dpo_trainer.py)
- [trl/experimental/orpo/orpo_config.py](trl/experimental/orpo/orpo_config.py)
- [trl/experimental/server_distillation/server_distillation_config.py](trl/experimental/server_distillation/server_distillation_config.py)
- [trl/experimental/server_distillation/server_distillation_trainer.py](trl/experimental/server_distillation/server_distillation_trainer.py)

</details>



This page covers online, on-policy, and distillation methods located in the experimental namespace of the TRL library (`trl.experimental`). These methods dynamically generate completions during training—either via self-generation or through interactions with external teacher models and servers—and evaluate them using real-time reward functions, judges, or divergence losses.

The primary trainers and utilities covered in this section include:
- [`OnlineDPOTrainer`] and [`OnlineDPOConfig`] for online Direct Language Model Alignment from AI Feedback [trl/experimental/online_dpo/online_dpo_trainer.py:103-107](), [trl/experimental/online_dpo/online_dpo_config.py:23-23]().
- [`GKDTrainer`] and [`GKDConfig`] for Generalized Knowledge Distillation (GKD) from teacher models [docs/source/gkd_trainer.md:22-22]().
- [`ServerDistillationTrainer`] and [`ServerDistillationConfig`] for decoupled distillation using external vLLM teacher servers [trl/experimental/server_distillation/server_distillation_trainer.py:130-137](), [trl/experimental/server_distillation/server_distillation_config.py:21-28]().
- Importance-Weighted On-Policy Distillation (`IWOPDTrainer`) and its associated divergence kernels (`_jsd_divergence`, `_add_tail_bucket`, `build_teacher_request_inputs`) [trl/experimental/server_distillation/server_distillation_trainer.py:28-82](), [tests/test_iw_opd_trainer.py:25-31]().

---

## 1. Architecture and Experimental Namespace Design

Experimental online trainers in TRL reside under `trl.experimental` and are designed to decouple heavy rollout generation and teacher scoring from the core training loop. They leverage high-throughput generation frameworks like `vLLM` (either in `colocate` or `server` modes) to sample on-policy completions dynamically.

```mermaid
graph TB
    subgraph "Dataset Layer"
        PromptDataset["Dataset (Prompt-Only)<br/>trl/experimental/online_dpo/online_dpo_trainer.py"]
    end

    subgraph "Generation & Rollout Layer"
        GenMethod{"Generation Backend"}
        VLLMClient["VLLMClient<br/>trl/generation/vllm_client.py"]
        ServerMode["vllm_mode='server'"]
        ColocateMode["vllm_mode='colocate'"]
    end

    subgraph "Evaluation & Scoring Layer"
        EvalRouter{"Evaluation Strategy"}
        RewardModel["RewardFunc / Reward Model<br/>trl/experimental/online_dpo/online_dpo_trainer.py:100"]
        TeacherServer["ServerDistillationTrainer / VLLM Server<br/>trl/experimental/server_distillation/server_distillation_trainer.py:130"]
    end

    subgraph "Optimization Layer"
        PolicyLoss["DPO / JSD Divergence Loss<br/>trl/experimental/online_dpo/online_dpo_trainer.py"]
        RefModel["Reference Model / KL Regularization<br/>trl/experimental/online_dpo/online_dpo_trainer.py:117"]
    end

    PromptDataset --> GenMethod
    GenMethod -->|True, server| ServerMode
    GenMethod -->|True, colocate| ColocateMode
    ServerMode --> VLLMClient
    ColocateMode --> VLLMClient

    VLLMClient --> EvalRouter
    EvalRouter -->|Online AI Feedback| RewardModel
    EvalRouter -->|Per-Token Logprobs| TeacherServer

    RewardModel --> PolicyLoss
    TeacherServer --> PolicyLoss
    RefModel --> PolicyLoss
```

Sources: [trl/experimental/online_dpo/online_dpo_trainer.py:58-63](), [trl/experimental/online_dpo/online_dpo_config.py:88-102](), [trl/experimental/server_distillation/server_distillation_trainer.py:130-137]()

---

## 2. OnlineDPOTrainer and OnlineDPOConfig

The [`OnlineDPOTrainer`] implements online Direct Preference Optimization (Online DPO / OAIF) as proposed by Guo et al. (2024). Unlike offline DPO, which relies on static preference datasets collected prior to training, `OnlineDPOTrainer` samples completions from the current policy during training and evaluates them using online reward functions or judges [docs/source/online_dpo_trainer.md:7-11]().

### Initialization and Data Flow

The trainer expects a prompt-only dataset (conversational or standard), automatically applies chat templates when needed, and samples two completions per prompt during the training step [docs/source/online_dpo_trainer.md:66-68]().

```mermaid
graph LR
    subgraph "Input"
        Prompt["Prompt-Only Dataset"]
    end

    subgraph "Sampling & Generation"
        Gen["Generate 2 Completions<br/>OnlineDPOTrainer"]
    end

    subgraph "Scoring"
        Rew["Reward Functions / Reward Model<br/>reward_funcs"]
    end

    subgraph "Preference Optimization"
        Pref["Label Chosen vs Rejected"]
        Loss["DPO Sigmoid / IPO Loss"]
    end

    Prompt --> Gen
    Gen --> Rew
    Rew --> Pref
    Pref --> Loss
```

Sources: [trl/experimental/online_dpo/online_dpo_trainer.py:103-125](), [docs/source/online_dpo_trainer.md:66-68]()

### Key Configuration Parameters (`OnlineDPOConfig`)

The [`OnlineDPOConfig`] class defines hyperparameters specific to online preference optimization [trl/experimental/online_dpo/online_dpo_config.py:23-23]():

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `beta` | `float` or `list[float]` | `0.1` | Parameter controlling deviation from the reference model (or tau for IPO loss) [trl/experimental/online_dpo/online_dpo_config.py:50-54]() |
| `loss_type` | `str` | `"sigmoid"` | Loss function variant: `"sigmoid"` (DPO) or `"ipo"` (Identity Preference Optimization) [trl/experimental/online_dpo/online_dpo_config.py:55-59]() |
| `max_new_tokens` | `int` | `64` | Maximum number of tokens to generate per completion [trl/experimental/online_dpo/online_dpo_config.py:38-39]() |
| `missing_eos_penalty` | `float` | `None` | Penalty applied to scores when the model fails to generate an EOS token before `max_new_tokens` [trl/experimental/online_dpo/online_dpo_config.py:46-49]() |
| `use_vllm` | `bool` | `False` | Whether to accelerate generation using `vllm` [trl/experimental/online_dpo/online_dpo_config.py:88-90]() |
| `vllm_mode` | `str` | `"colocate"` | Integration mode for vLLM: `"server"` or `"colocate"` [trl/experimental/online_dpo/online_dpo_config.py:95-97]() |

Sources: [trl/experimental/online_dpo/online_dpo_config.py:35-102]()

---

## 3. Generalized Knowledge Distillation (`GKDTrainer`)

The [`GKDTrainer`] wraps SFT training to perform Generalized Knowledge Distillation (GKD) from a teacher model [docs/source/gkd_trainer.md:22-22](). It addresses train-inference distribution mismatch by training the student model on its own self-generated (on-policy) sequences, backed by per-token teacher feedback [docs/source/gkd_trainer.md:11-17]().

### Key GKD Parameters (`GKDConfig`)

- `lmbda` (`float`): Controls the student data fraction (proportion of on-policy student-generated outputs). When `lmbda=0.0`, training uses supervised teacher-generated outputs; when `lmbda=1.0`, training is fully on-policy [docs/source/gkd_trainer.md:24-24]().
- `seq_kd` (`bool`): Determines whether to perform sequence-level knowledge distillation [docs/source/gkd_trainer.md:25-25]().
- `beta` (`float`): Controls interpolation in the generalized Jensen-Shannon Divergence (JSD). `beta=0.0` approximates forward KL divergence, while `beta=1.0` approximates reverse KL divergence [docs/source/gkd_trainer.md:26-26]().

Sources: [docs/source/gkd_trainer.md:22-28]()

---

## 4. Server-Based Distillation and Divergence Kernels

The [`ServerDistillationTrainer`] and its configuration [`ServerDistillationConfig`] enable training where the teacher model resides entirely on an external vLLM server [trl/experimental/server_distillation/server_distillation_trainer.py:130-137](), [trl/experimental/server_distillation/server_distillation_config.py:21-28]().

### Request Trimming and Wire Format (`build_teacher_request_inputs`)

To interact with the external vLLM teacher server, padded batch tensors are trimmed into per-sample ragged sequences via `build_teacher_request_inputs` [trl/experimental/server_distillation/server_distillation_trainer.py:85-127]():

```mermaid
graph TB
    subgraph "Padded Batch Inputs"
        InputTensors["input_ids, attention_mask, labels"]
    end

    subgraph "Trimming Logic (build_teacher_request_inputs)"
        MaskCheck["Compute prompt_lengths & completion_lengths"]
        RowTrim["Extract non-padded rows via attention_mask"]
    end

    subgraph "Teacher Server Payload"
        Payload["sequences: list[list[int]]<br/>prompt_lengths: list[int]"]
    end

    InputTensors --> MaskCheck
    MaskCheck --> RowTrim
    RowTrim --> Payload
```

Sources: [trl/experimental/server_distillation/server_distillation_trainer.py:85-127]()

### Generalized JSD Kernels and Tail Buckets

Because external servers only return top-$k$ logprobs, TRL implements robust divergence calculation utilities (`_jsd_divergence` and `_add_tail_bucket`) to compute stable JSD and KL losses over sparse supports [trl/experimental/server_distillation/server_distillation_trainer.py:28-82]():

- **`_jsd_divergence`**: Computes generalized Jensen-Shannon Divergence, forward KL, or reverse KL between student and teacher log-probability tensors with support masking [trl/experimental/server_distillation/server_distillation_trainer.py:28-70]().
- **`_add_tail_bucket`**: Appends a $(K+1)$-th tail element ($\log(1 - \sum \exp(\text{top}_k))$) to account for probability mass outside the top-$k$ support, preventing trivial zero-loss degeneration [trl/experimental/server_distillation/server_distillation_trainer.py:72-82]().

Sources: [trl/experimental/server_distillation/server_distillation_trainer.py:28-82]()

---

## 5. Logged Metrics and Monitoring

During online and distillation training, TRL records telemetry and performance metrics to track model convergence:

- `objective/kl`: Mean Kullback-Leibler divergence between the current policy and reference model [docs/source/online_dpo_trainer.md:98-98]().
- `objective/entropy`: Mean policy entropy indicating action randomness [docs/source/online_dpo_trainer.md:99-99]().
- `objective/rlhf_reward`: Ultimate optimization objective combining scores and KL penalties [docs/source/online_dpo_trainer.md:101-101]().
- `objective/scores`: Mean raw scores returned by reward models or external evaluators [docs/source/online_dpo_trainer.md:102-102]().

Sources: [docs/source/online_dpo_trainer.md:94-102]()

---

# Page: Self-Distillation and Experimental Trainers

# Self-Distillation and Experimental Trainers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/distillation_trainer.md](docs/source/distillation_trainer.md)
- [docs/source/gold_trainer.md](docs/source/gold_trainer.md)
- [docs/source/sdft_trainer.md](docs/source/sdft_trainer.md)
- [docs/source/sdpo_trainer.md](docs/source/sdpo_trainer.md)
- [tests/experimental/test_gkd_trainer.py](tests/experimental/test_gkd_trainer.py)
- [tests/experimental/test_gold_trainer.py](tests/experimental/test_gold_trainer.py)
- [tests/experimental/test_sdft_trainer.py](tests/experimental/test_sdft_trainer.py)
- [tests/experimental/test_sdpo_trainer.py](tests/experimental/test_sdpo_trainer.py)
- [tests/experimental/test_self_distillation_trainer_behavior.py](tests/experimental/test_self_distillation_trainer_behavior.py)
- [tests/experimental/test_utils.py](tests/experimental/test_utils.py)
- [tests/test_model_utils.py](tests/test_model_utils.py)
- [trl/experimental/gkd/gkd_config.py](trl/experimental/gkd/gkd_config.py)
- [trl/experimental/gkd/gkd_trainer.py](trl/experimental/gkd/gkd_trainer.py)
- [trl/experimental/gold/gold_config.py](trl/experimental/gold/gold_config.py)
- [trl/experimental/gold/gold_trainer.py](trl/experimental/gold/gold_trainer.py)
- [trl/experimental/iw_opd/iw_opd_trainer.py](trl/experimental/iw_opd/iw_opd_trainer.py)
- [trl/experimental/sdft/loss_utils.py](trl/experimental/sdft/loss_utils.py)
- [trl/experimental/sdft/sdft_config.py](trl/experimental/sdft/sdft_config.py)
- [trl/experimental/sdft/sdft_trainer.py](trl/experimental/sdft/sdft_trainer.py)
- [trl/experimental/sdpo/loss_utils.py](trl/experimental/sdpo/loss_utils.py)
- [trl/experimental/sdpo/sdpo_config.py](trl/experimental/sdpo/sdpo_config.py)
- [trl/experimental/sdpo/sdpo_trainer.py](trl/experimental/sdpo/sdpo_trainer.py)
- [trl/experimental/utils.py](trl/experimental/utils.py)

</details>



The `trl.experimental` namespace serves as an incubation and staging ground for research-stage algorithms, advanced knowledge distillation, self-distillation architectures, and experimental reinforcement learning trainers. This page documents the implementation, data flows, and configuration mechanics for trainers located under `trl/experimental/`, including `SDFTTrainer`, `SDPOTrainer`, `GOLDTrainer`, `GKDTrainer`, and related experimental components.

---

## 1. Knowledge Distillation & Cross-Tokenizer Trainers

TRL provides specialized distillation trainers to transfer knowledge from a teacher model to a student model, supporting both on-policy generation and cross-tokenizer vocabulary alignment.

### GKDTrainer and GOLDTrainer
`GKDTrainer` implements Generalized Knowledge Distillation (GKD) on student-generated on-policy completions [trl/experimental/gkd/gkd_trainer.py:54-58](). It uses Generalized Jensen-Shannon Divergence (JSD) interpolated by `beta` [trl/experimental/gkd/gkd_config.py:36-38]() and controls the on-policy student data fraction via `lmbda` [trl/experimental/gkd/gkd_config.py:32-35]().

`GOLDTrainer` (General Online Logit Distillation) extends ULD (Universal Logit Distillation) to support student-teacher pairs with different tokenizers [docs/source/gold_trainer.md:7-8](). It aligns textual spans produced by different tokenizers and merges multi-token probabilities so that a student model (e.g., LLaMA) can distill knowledge from a teacher with an incompatible vocabulary (e.g., Qwen) [docs/source/gold_trainer.md:7-12]().

#### GOLD Token Merging and ULD Loss
When token boundaries differ between student and teacher tokenizers, GOLD incrementally decodes text chunks, groups matching byte offsets, and computes merged teacher probabilities using the chain rule [docs/source/gold_trainer.md:11-12, 117-128](). When `uld_use_hybrid_loss` is enabled, GOLD evaluates exact vocabulary matches directly and falls back to sorted-probability ULD loss for unmatched tokens [docs/source/gold_trainer.md:15-16]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["User Prompt Text"] --> StudentGen["Student Model Generation"]
        StudentGen --> CompText["Completion Text Span"]
    end

    subgraph "Code Entity Space: GOLD & ULD Pipeline"
        CompText --> Collator["DataCollatorForChatML"]
        Collator --> BuildInputs["build_teacher_inputs_from_texts"]
        BuildInputs --> TokenAlign["ULDLoss._align_by_byte_offsets"]
        TokenAlign --> LossComp["ULDLoss.__call__"]
        LossComp --> GradOpt["Optimizer Step"]
    end
```

**Sources**: [trl/experimental/gkd/gkd_trainer.py:54-110](), [trl/experimental/gkd/gkd_config.py:23-45](), [trl/experimental/gold/gold_trainer.py:176-188](), [docs/source/gold_trainer.md:7-134](), [tests/experimental/test_gold_trainer.py:110-127]().

---

## 2. Self-Distillation Trainers

Self-distillation architectures enable a model to learn from its own generated outputs or from "privileged" prompts containing ground-truth annotations or feedback hints.

### SDFTTrainer (Self-Distillation Fine-Tuning)
`SDFTTrainer` uses a `DemonstrationTeacherContextBuilder` to construct teacher prompts incorporating privileged context (such as ground-truth solutions or auxiliary hints) that remain hidden from the student model during student generation [trl/experimental/sdft/sdft_trainer.py:135-136, 161-172](). 

*   **Teacher Prompt Composition**: Combines the original user prompt with `privileged_context` via `teacher_prompt_template` [trl/experimental/sdft/sdft_trainer.py:161-172]().
*   **Loss Computation**: Computes self-distillation objectives across sampled tokens or full logits using helper functions in `trl/experimental/sdft/loss_utils.py` [trl/experimental/sdft/sdft_trainer.py:57-64]().

### SDPOTrainer (Self-Distillation Preference Optimization)
`SDPOTrainer` applies self-distillation principles to preference optimization and rollout feedback loops, utilizing a `SuccessfulRolloutTeacherContextBuilder` to re-prompt or condition the teacher model on successful completion rollouts [trl/experimental/sdpo/sdpo_trainer.py:141-154]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        RawPrompt["Input Prompt"] --> PrivContext["Privileged Context / Hint"]
    end

    subgraph "Code Entity Space: Self-Distillation Architecture"
        RawPrompt --> SDFT["SDFTTrainer"]
        PrivContext --> Builder["DemonstrationTeacherContextBuilder"]
        Builder --> Comp["_compose_teacher_prompt"]
        Comp --> TeacherModel["Teacher Model Forward Pass"]
        StudentModel["Student Model Forward Pass"] --> LossFn["compute_full_logit_self_distillation_loss"]
        TeacherModel --> LossFn
    end
```

**Sources**: [trl/experimental/sdft/sdft_trainer.py:1-174](), [trl/experimental/sdft/loss_utils.py:1-68](), [trl/experimental/sdpo/sdpo_trainer.py:1-154]().

---

## 3. Experimental Reinforcement Learning & Optimization Variants

In addition to distillation, `trl/experimental/` houses research-stage reinforcement learning algorithms designed to test alternative divergence bounds and advantage estimation strategies.

### MiniLLMTrainer (Reverse KLD Distillation)
`MiniLLMTrainer` implements the MiniLLM algorithm focused on **Reverse Kullback-Leibler Divergence (KLD)** [trl/experimental/minillm/minillm_config.py:23-39](). Unlike standard forward KLD, Reverse KLD penalizes the student for missing modes of the teacher distribution, encouraging broader coverage.
*   **Mechanism**: Leverages an advantage calculation where the reward is derived from the log-probability difference between student and teacher sequence outputs [trl/experimental/minillm/minillm_config.py:36-39]().

### PPOTrainer and DPPOTrainer
TRL maintains experimental versions of Proximal Policy Optimization (`PPOTrainer`) and Divergence PPO (`DPPOTrainer`) [trl/experimental/ppo/ppo_trainer.py]().
*   **DPPO**: Replaces standard heuristic ratio clipping with a trust region governed by direct policy divergence thresholds (`binary_tv`, `binary_kl`, `topk_tv`, `topk_kl`) [trl/experimental/dppo/dppo_config.py:24-35](). It applies an `epsilon` mask to constrain updates when the policy strays from the reference model [trl/experimental/dppo/dppo_config.py:43-51]().

**Sources**: [trl/experimental/minillm/minillm_config.py:23-45](), [trl/experimental/ppo/ppo_trainer.py:1-152](), [trl/experimental/dppo/dppo_config.py:24-52]().

---

## 4. Experimental Namespace Summary

| Trainer | Algorithm / Purpose | Primary Code Module |
| :--- | :--- | :--- |
| `GKDTrainer` | Generalized Knowledge Distillation (On-Policy JSD) | `trl/experimental/gkd/gkd_trainer.py` [trl/experimental/gkd/gkd_trainer.py:54]() |
| `GOLDTrainer` | Cross-Tokenizer Logit Distillation & ULD Loss | `trl/experimental/gold/gold_trainer.py` [trl/experimental/gold/gold_trainer.py:48]() |
| `SDFTTrainer` | Self-Distillation with Privileged Context | `trl/experimental/sdft/sdft_trainer.py` [trl/experimental/sdft/sdft_trainer.py:1]() |
| `SDPOTrainer` | Self-Distillation Preference Optimization | `trl/experimental/sdpo/sdpo_trainer.py` [trl/experimental/sdpo/sdpo_trainer.py:1]() |
| `MiniLLMTrainer` | Reverse KLD Distillation via RL Advantage | `trl/experimental/minillm/minillm_trainer.py` |
| `DPPOTrainer` | Divergence-Bounded PPO | `trl/experimental/dppo/dppo_config.py` [trl/experimental/dppo/dppo_config.py:24]() |

**Sources**: [trl/experimental/gkd/gkd_trainer.py](), [trl/experimental/gold/gold_trainer.py](), [trl/experimental/sdft/sdft_trainer.py](), [trl/experimental/sdpo/sdpo_trainer.py](), [trl/experimental/dppo/dppo_config.py]().

---

# Page: On-Policy Distillation (DistillationTrainer)

# On-Policy Distillation (DistillationTrainer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/async_distillation_trainer.md](docs/source/async_distillation_trainer.md)
- [docs/source/distillation_trainer.md](docs/source/distillation_trainer.md)
- [docs/source/gold_trainer.md](docs/source/gold_trainer.md)
- [docs/source/sdft_trainer.md](docs/source/sdft_trainer.md)
- [docs/source/sdpo_trainer.md](docs/source/sdpo_trainer.md)
- [tests/experimental/test_async_distillation_trainer.py](tests/experimental/test_async_distillation_trainer.py)
- [tests/test_distillation_trainer.py](tests/test_distillation_trainer.py)
- [tests/test_grpo_trainer.py](tests/test_grpo_trainer.py)
- [tests/test_rloo_trainer.py](tests/test_rloo_trainer.py)
- [trl/experimental/async_distillation/async_distillation_config.py](trl/experimental/async_distillation/async_distillation_config.py)
- [trl/experimental/async_distillation/async_distillation_trainer.py](trl/experimental/async_distillation/async_distillation_trainer.py)
- [trl/experimental/async_distillation/async_rollout_worker.py](trl/experimental/async_distillation/async_rollout_worker.py)
- [trl/trainer/distillation_trainer.py](trl/trainer/distillation_trainer.py)
- [trl/trainer/grpo_trainer.py](trl/trainer/grpo_trainer.py)
- [trl/trainer/rloo_trainer.py](trl/trainer/rloo_trainer.py)

</details>



## Purpose and Scope

This page documents the stable `DistillationTrainer` and its experimental asynchronous variant (`AsyncDistillationTrainer`) within the Hugging Face TRL library. It covers the mathematical formulation of generalized Jensen-Shannon Divergence (JSD) loss, memory-efficient chunked divergence kernels, student and teacher `lm_head` projections without full vocabulary materialization, tool suffix handling, and async rollout architectures.

---

## 1. Core Concepts and Architecture

On-policy knowledge distillation trains a smaller student model to reproduce a larger teacher model's next-token distribution on the student's own generated completions, rather than on a fixed static dataset [docs/source/distillation_trainer.md:55-56](). This mitigates the exposure bias inherent in off-policy distillation.

The training objective is the generalized Jensen-Shannon divergence (JSD) between the student distribution $p_S$ and the teacher distribution $p_T$ over completion tokens:

$$\mathcal{L}_\beta = \beta \, \mathbb{D}_{\mathrm{KL}}\!\left[ p_T \| p_M \right] + (1 - \beta) \, \mathbb{D}_{\mathrm{KL}}\!\left[ p_S \| p_M \right], \qquad p_M = (1 - \beta) \, p_S + \beta \, p_T$$

Where:
- $\beta = 0.0$ yields forward KL ($\mathbb{D}_{\mathrm{KL}}[p_T \| p_S]$).
- $\beta = 1.0$ yields reverse KL ($\mathbb{D}_{\mathrm{KL}}[p_S \| p_T]$).
- Intermediate values interpolate via the mixture distribution $p_M$ [docs/source/distillation_trainer.md:63-69]().

### Natural Language to Code Entity Space: Distillation Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt: 'What is the capital of France?'"] --> B["Student On-Policy Generation"]
        B --> C["Completion: 'The capital of France is Paris.'"]
    end

    subgraph "Code Entity Space (DistillationTrainer)"
        C --> D["trl/trainer/distillation_trainer.py"]
        D --> E["Student & Teacher Forward Backbone"]
        E --> F["_chunked_divergence_loss()"]
        F --> G["ChunkedDivergenceFunction (trl/kernels/chunked_divergence.py)"]
        G --> H["Compute JSD Loss across Tile Blocks"]
    end
```

Sources: [docs/source/distillation_trainer.md:55-69](), [trl/trainer/distillation_trainer.py:104-162]()

---

## 2. Chunked Divergence Kernels and `lm_head` Projection

Materializing the full vocabulary $\times$ sequence-length logits tensor for both student and teacher creates a major memory bottleneck. `DistillationTrainer` circumvents this via memory-efficient chunked divergence computation [docs/source/distillation_trainer.md:71]().

The function `_chunked_divergence_loss` projects only the valid unmasked completion positions on tiles using `ChunkedDivergenceFunction` [trl/trainer/distillation_trainer.py:104-125]().

```python
def _chunked_divergence_loss(
    student_hidden_states: torch.Tensor,
    teacher_hidden_states: torch.Tensor,
    student_lm_head_weight: torch.Tensor,
    teacher_lm_head_weight: torch.Tensor,
    completion_mask: torch.Tensor,
    beta: float,
    num_items_in_batch: torch.Tensor | int | None = None,
    ...
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    ...
```

### Key Features of the Chunked Loss
- **No Full Logit Materialization**: Hidden states of shape $(B, K, H)$ are projected against `lm_head` weights $(V, H)$ in discrete vocabulary and token chunks.
- **Scaling and Softcapping**: Supports model-specific adjustments such as Cohere-style `logit_scale` and Gemma-style final logit softcapping ($\text{softcap} \cdot \tanh(\text{logits} / \text{softcap})$) [trl/trainer/distillation_trainer.py:112-117]().
- **FSDP Compatibility**: Avoids re-gathering DTensors on every chunk by unwrapping weights prior to tile loops [trl/trainer/distillation_trainer.py:163-165]().

Sources: [trl/trainer/distillation_trainer.py:104-165](), [docs/source/distillation_trainer.md:71]()

---

## 3. Configuration (`DistillationConfig`)

`DistillationConfig` controls hyperparameters specific to on-policy distillation, inheriting from standard training arguments.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `beta` | `float` | `0.0` | JSD interpolation factor ($0.0$ = forward KL, $1.0$ = reverse KL). |
| `temperature` | `float` | `1.0` | Softmax temperature applied to logits prior to divergence. |
| `max_completion_length` | `int` | `128` | Maximum length of generated student completions. |
| `teacher_model_path` | `str` | `None` | Path or Hugging Face hub ID for the teacher model. |

Sources: [trl/trainer/distillation_config.py](), [docs/source/distillation_trainer.md:63-71]()

---

## 4. Async Distillation (`AsyncDistillationTrainer`)

For large models or distributed training setups where the teacher cannot fit alongside the student on the same hardware, `AsyncDistillationTrainer` decouples rollout generation from weight updates [docs/source/async_distillation_trainer.md:13-15]().

### Architecture of Async Distillation

```mermaid
graph TD
    subgraph "Background Rollout Worker"
        A["Student vLLM Server"] --> B["Generate On-Policy Completions"]
        B --> C["Query Teacher Server (/v1/completions)"]
        C --> D["Parse Sparse Top-K Logprobs"]
        D --> E["Push RolloutSample into Queue"]
    end

    subgraph "Main Training Process"
        E --> F["AsyncDistillationTrainer.compute_loss()"]
        F --> G["Compute Generalized JSD Loss"]
        G --> H["Optimizer Step"]
        H --> I["NCCL Weight Sync to vLLM Server"]
    end
```

### Multi-Teacher On-Policy Distillation (MOPD)
`AsyncDistillationTrainer` supports multiple teacher server endpoints via `teacher_server_urls` [docs/source/async_distillation_trainer.md:23](). Each incoming training sample routes to a domain-expert teacher based on its `teacher_id` column (e.g., routing math prompts to a math teacher and code prompts to a code teacher).

Sources: [trl/experimental/async_distillation/async_distillation_trainer.py:1-68](), [docs/source/async_distillation_trainer.md:13-40]()

---

## 5. Tool Suffix Handling and Logged Metrics

### Tool Suffix Handling
When tool calling is enabled, completions may append tool execution blocks. The trainer parses tool tokens, masking out tool-call overhead from the loss computation while recording execution metrics.

### Logged Metrics
During training, `DistillationTrainer` records:
- `num_tokens`: Total tokens processed (excluding tool formatting tokens).
- `completions/mean_length`: Average length of student-generated completions [docs/source/distillation_trainer.md:85-87]().
- `entropy`: Average token prediction entropy across generated completions in nats [docs/source/distillation_trainer.md:96]().
- `tools/call_frequency`: Average tool calls per completion (logged when tools are present) [docs/source/distillation_trainer.md:94]().

Sources: [trl/trainer/distillation_trainer.py](), [docs/source/distillation_trainer.md:83-97]()

---

# Page: vLLM Integration

# vLLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vllm_integration.md](docs/source/vllm_integration.md)
- [pyproject.toml](pyproject.toml)
- [tests/test_vllm_client_server.py](tests/test_vllm_client_server.py)
- [tests/testing_utils.py](tests/testing_utils.py)
- [trl/_compat.py](trl/_compat.py)
- [trl/generation/vllm_client.py](trl/generation/vllm_client.py)
- [trl/generation/vllm_generation.py](trl/generation/vllm_generation.py)
- [trl/import_utils.py](trl/import_utils.py)
- [trl/scripts/vllm_serve.py](trl/scripts/vllm_serve.py)

</details>



## Purpose and Scope

The vLLM integration provides accelerated generation for online reinforcement learning methods in TRL. By leveraging vLLM's PagedAttention and optimized inference kernels, it enables significant speedups over standard transformers generation during training. This integration is critical for making online methods like GRPO and RLOO practical at scale.

**Supported vLLM Versions**: `0.22.0` to `0.32.x` [pyproject.toml:90-91](), [trl/import_utils.py:101-115]()

**Supported Trainers**:
- `GRPOTrainer` [docs/source/vllm_integration.md:9-14]()
- `RLOOTrainer` [docs/source/vllm_integration.md:9-14]()
- `OnlineDPOTrainer` (`trl.experimental.online_dpo`) [docs/source/vllm_integration.md:9-14]()

Sources: [docs/source/vllm_integration.md:1-16](), [pyproject.toml:90-94](), [trl/import_utils.py:101-115]()

## Architecture Overview

vLLM can operate in two distinct modes during training, each with different resource allocation strategies: server mode and colocate mode. The core orchestration is handled by `VLLMGeneration` [trl/generation/vllm_generation.py:111](), which delegates to `VLLMClient` [trl/generation/vllm_client.py:27]() when running in server mode or manages the in-process vLLM engine directly in colocate mode.

Diagram: vLLM Integration Architecture & Code Entities
```mermaid
graph TB
    subgraph "Natural Language Space"
        ServerMode[""Server Mode (Separate Process)""`
        ColocateMode[""Colocate Mode (Shared GPU Memory)""`
        Trainer[""RL Training Loop""]
    end

    subgraph "Code Entity Space"
        VLLMGen["VLLMGeneration<br/>trl/generation/vllm_generation.py:111"]
        VLLMClient["VLLMClient<br/>trl/generation/vllm_client.py:27"]
        ServerScript["vllm_serve.py<br/>trl/scripts/vllm_serve.py:27"]
        WeightSync["WeightSyncWorkerExtension<br/>(vLLM Worker)"]
    end

    Trainer -->|"use_vllm=True"| VLLMGen
    VLLMGen -->|"mode='server'"| VLLMClient
    VLLMGen -->|"mode='colocate'"| ServerScript
    VLLMClient -->|"HTTP + NCCL"| ServerScript
    ServerScript --> WeightSync
```
Sources: [docs/source/vllm_integration.md:16-158](), [trl/generation/vllm_generation.py:111-161](), [trl/generation/vllm_client.py:27-64]()

### Mode Comparison

| Aspect | Server Mode | Colocate Mode |
|--------|-------------|---------------|
| **Process** | Separate vLLM process [docs/source/vllm_integration.md:19-22]() | Same process as trainer [trl/generation/vllm_generation.py:127-131]() |
| **GPUs** | Dedicated GPUs (separate from training) [docs/source/vllm_integration.md:19-22]() | Shared GPUs with training [trl/generation/vllm_generation.py:127-131]() |
| **Communication** | HTTP + NCCL [docs/source/vllm_integration.md:131-135]() | Direct in-process calls [trl/generation/vllm_generation.py:127-131]() |
| **Memory** | Independent allocation | Shared allocation (via `gpu_memory_utilization`) [trl/scripts/vllm_serve.py:111-118]() |
| **Setup** | Requires `trl vllm-serve` or `vllm serve` [docs/source/vllm_integration.md:29-36]() | Automatic initialization |
| **Use Case** | Multi-node, dedicated inference GPUs [docs/source/vllm_integration.md:19-22]() | Single node, resource-constrained |
| **Sleep Mode** | Not applicable | Optional weight offloading |

Sources: [docs/source/vllm_integration.md:17-155](), [trl/generation/vllm_generation.py:121-128](), [trl/scripts/vllm_serve.py:111-118]()

## vLLM Server Mode and Weight Synchronization

In server mode, vLLM runs as an independent FastAPI service. The trainer communicates with it over HTTP for generation requests (such as `/v1/completions` or `/inference/v1/generate`) and streams updated model weights into it using NCCL weight synchronization after each optimizer step. 

For comprehensive details on FastAPI endpoints, the `WeightSyncWorkerExtension` worker extension, dual-channel communication, and data parallelism restrictions, see [vLLM Server Mode and Weight Synchronization](#8.1).

Sources: [docs/source/vllm_integration.md:117-122](), [trl/generation/vllm_client.py:45-54](), [trl/scripts/vllm_serve.py:27-150]()

## vLLM Colocate Mode and Memory Management

Colocate mode embeds the vLLM engine inside the training process, sharing the same physical GPUs. This avoids network overhead and separate process management but requires careful balancing of GPU memory between training activations and vLLM's KV cache. It also supports sleep mode offloading to free VRAM during backward passes.

For detailed explanations of shared memory configuration, `vllm_gpu_memory_utilization` tuning, tensor parallelism, and trade-offs, see [vLLM Colocate Mode and Memory Management](#8.2).

Sources: [trl/generation/vllm_generation.py:127-161](), [docs/source/vllm_integration.md:202-230]()

## Async GRPO and Decoupled Generation

To maximize hardware utilization, TRL provides asynchronous rollout and training workflows via `AsyncGRPOTrainer` and `AsyncRolloutWorker`. This decouples generation from backpropagation, allowing vLLM inference to run continuously while the trainer processes optimizer steps.

For full documentation on rollout queues, token-budget dynamic batching, tree packing, staleness filtering, and asynchronous NCCL weight transfer, see [Async GRPO and Decoupled Generation](#8.3).

Sources: [docs/source/vllm_integration.md:3-15](), [trl/generation/vllm_generation.py:111-161]()

## Importance Sampling Correction

When generating completions using vLLM during online reinforcement learning, discrepancies can arise between the logits computed by vLLM and those computed by the training model due to kernel optimizations or quantization. TRL incorporates Importance Sampling (IS) correction to adjust for this divergence and ensure numerical stability. Logprobs returned by vLLM are parsed and aligned with policy logprobs using helpers like `parse_logprobs` and `parse_generate_logprobs`.

Sources: [trl/generation/vllm_client.py:99-159](), [trl/generation/vllm_generation.py:70-100]()

## Troubleshooting

### NCCL Errors: "Same Device Used for Multiple Ranks"
**Error**: `RuntimeError: Attempting to use the same CUDA device (UUID: ...) for multiple distinct roles/ranks`
**Cause**: Server and trainer processes are sharing the same GPU ID.
**Solution**: Ensure separate GPUs are assigned via `CUDA_VISIBLE_DEVICES` for the server and trainer [docs/source/vllm_integration.md:29-36]().

Sources: [docs/source/vllm_integration.md:19-24](), [trl/scripts/vllm_serve.py:82-92]()

### OOM in Colocate Mode
**Error**: `torch.cuda.OutOfMemoryError` during generation.
**Cause**: `gpu_memory_utilization` is set too high, leaving insufficient memory for training activations [trl/scripts/vllm_serve.py:111-118]().
**Solution**: Lower the utilization ratio or enable sleep mode [trl/generation/vllm_generation.py:154-161]().

Sources: [trl/generation/vllm_generation.py:154-161](), [trl/scripts/vllm_serve.py:111-118]()

### Compatibility Patches
TRL applies internal compatibility shims, such as `_patch_vllm_logging` [trl/_compat.py:82-88](), to configure vLLM logging levels and manage version constraints.

Sources: [trl/_compat.py:82-88]()

---

# Page: vLLM Server Mode and Weight Synchronization

# vLLM Server Mode and Weight Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_vllm_client_server.py](tests/test_vllm_client_server.py)
- [trl/experimental/async_distillation/vllm_client.py](trl/experimental/async_distillation/vllm_client.py)
- [trl/experimental/async_distillation/weight_transfer.py](trl/experimental/async_distillation/weight_transfer.py)
- [trl/experimental/async_grpo/vllm_client.py](trl/experimental/async_grpo/vllm_client.py)
- [trl/experimental/async_grpo/weight_transfer.py](trl/experimental/async_grpo/weight_transfer.py)
- [trl/generation/vllm_client.py](trl/generation/vllm_client.py)
- [trl/generation/vllm_generation.py](trl/generation/vllm_generation.py)
- [trl/scripts/vllm_serve.py](trl/scripts/vllm_serve.py)

</details>



## Purpose and Scope

This document details the vLLM server mode architecture in TRL, which enables efficient online reinforcement learning by running generation on separate GPUs from training. Server mode provides a dual-channel communication system: HTTP for generation requests and NCCL for weight synchronization, allowing the training process to dynamically update the inference server's model weights without restarting.

For general vLLM integration concepts and comparison with colocate mode, see [vLLM Integration](#8). For colocate mode specifics, see [vLLM Colocate Mode and Memory Management](#8.2).

Sources: `[trl/generation/vllm_generation.py:111-161]()`, `[trl/scripts/vllm_serve.py:1-132]()`

---

## Architecture Overview

The server mode architecture separates training and inference across distinct processes and devices. The training process acts as a client that sends generation requests and weight updates to the server.

```mermaid
graph TB
    subgraph "Training Process (GPU 0)"
        Trainer["Trainer (GRPOTrainer/RLOOTrainer)"]
        VLLMGen["VLLMGeneration mode='server'"]
        Client["VLLMClient"]
        TrainModel["Training Model"]
    end
    
    subgraph "Server Process (GPU 1+)"
        FastAPI["FastAPI Server uvicorn"]
        
        subgraph "DP Worker 0"
            LLM0["LLM Instance vLLM Engine"]
            WSE0["WeightSyncWorkerExtension"]
        end
        
        subgraph "DP Worker 1"
            LLM1["LLM Instance vLLM Engine"]
            WSE1["WeightSyncWorkerExtension"]
        end
    end
    
    Trainer -->|"1. generate(prompts)"| VLLMGen
    VLLMGen -->|uses| Client
    Client -->|"2. HTTP POST"| FastAPI
    FastAPI -->|"3. distribute prompts"| LLM0
    FastAPI -->|"3. distribute prompts"| LLM1
    LLM0 -->|"4. completions"| FastAPI
    LLM1 -->|"4. completions"| FastAPI
    FastAPI -->|"5. HTTP response"| Client
    Client -->|"6. return results"| VLLMGen
    VLLMGen -->|"7. return to trainer"| Trainer
    
    Trainer -->|"After optimization"| TrainModel
    TrainModel -->|"sync_weights()"| VLLMGen
    VLLMGen -->|"HTTP POST update"| FastAPI
    Client -.->|"NCCL broadcast"| WSE0
    Client -.->|"NCCL broadcast"| WSE1
    WSE0 -->|"load_weights()"| LLM0
    WSE1 -->|"load_weights()"| LLM1
```

**Figure 1:** Dual-channel communication architecture between the TRL trainer and the vLLM server.

Sources: `[trl/scripts/vllm_serve.py:1-309]()`, `[trl/generation/vllm_client.py:1-164]()`, `[trl/generation/vllm_generation.py:111-161]()`

---

## Starting the Server

### Command Line Interface

The server is started using the `trl vllm-serve` command with model and configuration parameters. This CLI entry point is defined in `pyproject.toml` and mapped to `trl.cli:main`.

```bash
trl vllm-serve \
  --model Qwen/Qwen2.5-7B \
  --tensor_parallel_size 2 \
  --data_parallel_size 2 \
  --gpu_memory_utilization 0.9 \
  --port 8000
```

**Key Parameters defined in `ScriptArguments` (`[trl/scripts/vllm_serve.py:27-132]()`):**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--model` | Required | Model name or path to load from `[trl/scripts/vllm_serve.py:85-87]()` |
| `--tensor_parallel_size` | `1` | Number of tensor parallel workers `[trl/scripts/vllm_serve.py:92-95]()` |
| `--data_parallel_size` | `1` | Number of data parallel workers `[trl/scripts/vllm_serve.py:96-102]()` |
| `--host` | `"0.0.0.0"` | Host address to run the server on `[trl/scripts/vllm_serve.py:103-106]()` |
| `--port` | `8000` | Port to run the server on `[trl/scripts/vllm_serve.py:107-110]()` |
| `--gpu_memory_utilization` | `0.9` | Ratio of GPU memory reserved for weights/KV cache `[trl/scripts/vllm_serve.py:111-119]()` |
| `--max_model_len` | `None` | Maximum context length for vLLM `[trl/scripts/vllm_serve.py:127-132]()` |

Sources: `[trl/scripts/vllm_serve.py:27-132]()`

---

## Weight Synchronization and Client Protocols

The vLLM client interacts with the server via both HTTP endpoints and stateful weight transfer engines. In newer vLLM versions (`>= 0.28.0`), stateful trainer engines and packed NCCL broadcast producers are utilized (`[trl/experimental/async_grpo/weight_transfer.py:30-38]()`).

```mermaid
graph TB
    subgraph "WeightTransferClient"
        Init["init_weight_transfer()"]
        Send["send_weights()"]
    end
    
    subgraph "VLLMClient HTTP API"
        Wait["wait_for_server_ready()"]
        Info["get_server_info() / get_dtype()"]
        Pause["pause()"]
        Resume["resume()"]
        InitEngine["init_weight_transfer_engine()"]
    end
    
    subgraph "vLLM Server Worker"
        NCCL["NCCL Broadcast Group"]
        Load["load_weights()"]
    end
    
    Init --> Wait
    Wait --> Info
    Send --> Pause
    Pause --> InitEngine
    InitEngine --> NCCL
    NCCL --> Load
    Load --> Resume
```

**Figure 2:** Weight synchronization workflow combining HTTP control commands and NCCL data transfer.

Sources: `[trl/experimental/async_grpo/weight_transfer.py:44-152]()`, `[trl/experimental/async_grpo/vllm_client.py:29-138]()`

---

## Dual-Channel Communication Summary

| Channel | Protocol | Role & Implementation |
| :--- | :--- | :--- |
| **Control Channel** | HTTP (REST) | FastAPI + `requests`: Metadata, health checks, prompt submission, pause/resume, and initialization commands `[trl/experimental/async_grpo/vllm_client.py:29-138]()`. |
| **Data Channel** | NCCL / XCCL | `StatelessProcessGroup` / `packed_nccl_broadcast_producer`: High-speed weight tensor broadcasting directly between trainer GPUs and vLLM worker GPUs `[trl/experimental/async_grpo/weight_transfer.py:30-152]()`. |

Sources: `[trl/experimental/async_grpo/weight_transfer.py:30-152]`, `[trl/experimental/async_grpo/vllm_client.py:29-138]()`

---

# Page: vLLM Colocate Mode and Memory Management

# vLLM Colocate Mode and Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_vllm_client_server.py](tests/test_vllm_client_server.py)
- [trl/generation/vllm_client.py](trl/generation/vllm_client.py)
- [trl/generation/vllm_generation.py](trl/generation/vllm_generation.py)
- [trl/scripts/vllm_serve.py](trl/scripts/vllm_serve.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)

</details>



## Purpose and Scope

This page documents vLLM's **colocate mode**, where vLLM runs in the same process as the training code and shares GPU memory with the training model. This mode eliminates the need for a separate vLLM server process but requires careful memory management to avoid resource contention between training and generation phases.

**Key Topics Covered:**
- In-process vLLM initialization and configuration
- Shared GPU memory allocation between training and generation
- Sleep mode for weight offloading during optimization
- Memory tuning via `vllm_gpu_memory_utilization`
- Trade-offs between colocate and server modes

Sources: [trl/generation/vllm_generation.py:111-168]()

## Colocate Mode Architecture

In colocate mode, the `VLLMGeneration` class manages an in-process instance of `vllm.LLM`. This setup is designed for environments where extra GPUs for a dedicated server are unavailable.

```mermaid
graph TB
    subgraph "TrainingProcess[Training Process (Single Process)]"
        Trainer["Trainer<br/>(GRPO/RLOO/etc)"]
        PolicyModel["Policy Model<br/>on Training GPUs"]
        
        subgraph "VLLMGenerationInstance[VLLMGeneration Instance]"
            VLLMGen["VLLMGeneration<br/>mode='colocate'"]
            LLMEngine["vllm.LLM Instance<br/>self.llm"]
            Workers["vLLM Worker Processes<br/>tensor_parallel_size"]
        end
        
        subgraph "SharedGPUMemory[Shared GPU Memory]"
            TrainMem["Training Memory<br/>Model + Optimizer + Gradients"]
            VLLMMem["vLLM Memory<br/>Weights + KV Cache<br/>gpu_memory_utilization"]
        end
        
        SleepMode["Sleep Mode<br/>Offload weights/cache<br/>during optimizer step"]
    end
    
    Trainer --> PolicyModel
    Trainer --> VLLMGen
    VLLMGen --> LLMEngine
    LLMEngine --> Workers
    
    PolicyModel -.shares GPU.-> TrainMem
    LLMEngine -.shares GPU.-> VLLMMem
    
    VLLMGen -.activates.-> SleepMode
    SleepMode -.offloads.-> VLLMMem
```

**Colocate Mode Characteristics:**
- vLLM runs **in-process** via the `vllm.LLM` class [trl/generation/vllm_generation.py:111-131]().
- Training and generation share the **same GPU devices** [trl/generation/vllm_generation.py:127-134]().
- No HTTP communication overhead (unlike server mode) [trl/generation/vllm_generation.py:127-134]().
- Requires careful memory tuning via `gpu_memory_utilization` to avoid OOM errors [trl/generation/vllm_generation.py:160-168]().

Sources: [trl/generation/vllm_generation.py:111-168]()

## Initialization Process

### Environment Setup and Distributed Configuration

When colocate mode is selected, `VLLMGeneration` initializes vLLM within the training process by setting up the distributed environment and instantiating the engine.

```mermaid
sequenceDiagram
    participant Trainer
    participant VLLMGen as VLLMGeneration
    participant Env as Environment Variables
    participant LLM as vllm.LLM
    participant Workers as vLLM Workers
    
    Trainer->>VLLMGen: __init__(mode="colocate")
    VLLMGen->>VLLMGen: Validate tensor_parallel_size<br/>divides world_size
    
    alt tensor_parallel_size > 1
        VLLMGen->>VLLMGen: Create TP subgroups<br/>torch.distributed.new_subgroups_by_enumeration
    end
    
    VLLMGen->>Env: Set RANK, LOCAL_RANK, WORLD_SIZE
    VLLMGen->>Env: ensure_master_addr_port()
    
    VLLMGen->>LLM: Initialize LLM(<br/>  model=model_id,<br/>  tensor_parallel_size=...,<br/>  gpu_memory_utilization=...,<br/>  distributed_executor_backend="external_launcher"<br/>)
    
    LLM->>Workers: Spawn worker processes
    
    alt enable_sleep_mode
        VLLMGen->>LLM: llm.sleep(level=2)
    end
    
    VLLMGen->>Trainer: Initialization complete
```

**Key Steps:**

1. **Tensor Parallelism Validation**: Ensures `tensor_parallel_size` evenly divides the total number of processes.
2. **Subgroup Creation**: For TP > 1, creates rank subgroups using `new_subgroups_by_enumeration` to ensure vLLM workers communicate correctly within their TP groups.
3. **Environment Variables**: Sets `RANK`, `LOCAL_RANK`, and `WORLD_SIZE` to allow vLLM to identify its position in the distributed cluster.
4. **LLM Instantiation**: Creates the `vllm.LLM` instance using the `external_launcher` backend, which prevents vLLM from trying to manage the entire distributed setup itself.
5. **Initial Sleep**: If `enable_sleep_mode` is True, vLLM is immediately put to sleep to free memory for the initial training steps.

Sources: [trl/generation/vllm_generation.py:35-38](), [trl/trainer/utils.py:101-112]()

## Memory Management: Shared GPU Resources

### GPU Memory Allocation

In colocate mode, the GPU memory is a shared resource between the training framework (PyTorch/DeepSpeed/FSDP) and the inference engine (vLLM).

| Component | Role | Control Mechanism |
|-----------|------|-------------------|
| **Training Model** | Policy weights, gradients, and activations | `gradient_checkpointing`, `per_device_train_batch_size` |
| **Optimizer States** | Adam moments (2x model size) | DeepSpeed/FSDP offloading |
| **vLLM Weights** | Read-only copy of weights for inference | `model_impl` (vLLM vs Transformers) |
| **vLLM KV Cache** | Memory for generation tokens | `vllm_gpu_memory_utilization` |

**The `vllm_gpu_memory_utilization` Parameter:**
This parameter (default `0.9`) controls the fraction of **available** GPU memory that vLLM reserves. In colocate mode, "available" means memory not already held by the training process [trl/generation/vllm_generation.py:160-168](). 

- **Calculation**: vLLM checks the free memory on the device and takes the specified fraction [trl/generation/vllm_generation.py:160-168]().
- **Tuning**: If set too high (e.g., 0.9), training may OOM when it tries to allocate activations during the forward pass. For colocate mode, values between `0.4` and `0.6` are typically safer.

Sources: [trl/generation/vllm_generation.py:160-168](), [trl/scripts/vllm_serve.py:45-49]()

## Sleep Mode: Weight Offloading

Sleep mode is a critical feature for colocate mode that allows vLLM to release GPU memory during the training phase.

### Sleep Mode Mechanism

When `enable_sleep_mode=True`, `VLLMGeneration` coordinates the state of the vLLM engine with the training loop phases.

```mermaid
sequenceDiagram
    participant Trainer
    participant VLLMGen as VLLMGeneration
    participant LLM as vllm.LLM
    participant GPU as GPU Memory
    
    Note over Trainer,GPU: Phase 1: Generation (Rollout)
    VLLMGen->>GPU: empty_cache()
    VLLMGen->>LLM: wake_up(tags=["weights"])
    LLM->>GPU: Load weights from Host
    VLLMGen->>LLM: generate()
    LLM->>GPU: Use KV Cache
    
    Note over Trainer,GPU: Phase 2: Training (Optimization)
    VLLMGen->>LLM: sleep(level=2)
    LLM->>GPU: Free weights + KV Cache
    Trainer->>Trainer: Backward Pass + Optimizer Step
```

**Implementation Details:**
- **Wake Up**: Before generation, `empty_cache()` is called to ensure PyTorch releases any fragmented memory, followed by `llm.wake_up()`.
- **Sleep**: After generation is complete, `llm.sleep(level=2)` is called. Level 2 offloads both the model weights and the KV cache to host memory [trl/generation/vllm_generation.py:166-168]().
- **Cache Management**: `trl.generation.vllm_generation.empty_cache` handles multi-backend support (CUDA, XPU, MLU, NPU) to ensure the device is ready for vLLM [trl/generation/vllm_generation.py:50-67]().

Sources: [trl/generation/vllm_generation.py:50-67](), [trl/generation/vllm_generation.py:166-168]()

## Weight Synchronization in Colocate Mode

In colocate mode, the training model and the vLLM model reside in the same process, but vLLM maintains its own optimized internal representation of the weights.

```mermaid
graph LR
    subgraph "TrainingWeights[Training Weights]"
        TrainModel["nn.Module / FSDP"]
    end
    
    subgraph "InProcessSync[In-Process Sync]"
        SyncLogic["VLLMGeneration.sync_weights"]
    end
    
    subgraph "vLLMInternal[vLLM Internal]"
        VLLMModel["vllm.LLM Engine"]
    end
    
    TrainModel --> SyncLogic
    SyncLogic --> VLLMModel
```

**Synchronization Workflow:**
1. **Parameter Gathering**: The trainer extracts parameters from the model. If using FSDP, it handles gathering shards.
2. **Name Mapping**: Parameter names are cleaned to remove framework-specific prefixes like `_fsdp_wrapped_module` or `_checkpoint_wrapped_module`.
3. **Direct Loading**: The weights are passed directly to the vLLM model runner using `load_weights`. Unlike server mode, no NCCL communication is required because the data is already in the process memory.

Sources: [trl/generation/vllm_generation.py:111-168]()

## Trade-offs: Server Mode vs Colocate Mode

| Feature | Colocate Mode | Server Mode |
|---------|---------------|-------------|
| **GPU Isolation** | Shared: Risk of OOM during training | Isolated: Training and Inference on different GPUs |
| **Communication** | In-process: Fast, no network latency | HTTP/NCCL: Network overhead [trl/generation/vllm_client.py:141-153]() |
| **Complexity** | Low: Single command to launch | High: Requires `trl vllm-serve` [trl/scripts/vllm_serve.py:15-28]() |
| **Memory Efficiency**| High: Uses `sleep` to offload [trl/generation/vllm_generation.py:166-168]() | Low: Weights reside on server GPUs permanently |
| **Scalability** | Limited by single node resources | High: Can scale inference to separate nodes |

Sources: [trl/generation/vllm_generation.py:111-168](), [trl/generation/vllm_client.py:141-153](), [trl/scripts/vllm_serve.py:15-28]()

---

# Page: Async GRPO and Decoupled Generation

# Async GRPO and Decoupled Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/async_grpo_trainer.md](docs/source/async_grpo_trainer.md)
- [tests/experimental/test_async_grpo_trainer.py](tests/experimental/test_async_grpo_trainer.py)
- [tests/experimental/test_openenv_tito.py](tests/experimental/test_openenv_tito.py)
- [trl/experimental/async_distillation/vllm_client.py](trl/experimental/async_distillation/vllm_client.py)
- [trl/experimental/async_distillation/weight_transfer.py](trl/experimental/async_distillation/weight_transfer.py)
- [trl/experimental/async_grpo/async_grpo_config.py](trl/experimental/async_grpo/async_grpo_config.py)
- [trl/experimental/async_grpo/async_grpo_trainer.py](trl/experimental/async_grpo/async_grpo_trainer.py)
- [trl/experimental/async_grpo/async_rollout_worker.py](trl/experimental/async_grpo/async_rollout_worker.py)
- [trl/experimental/async_grpo/openenv_harness.py](trl/experimental/async_grpo/openenv_harness.py)
- [trl/experimental/async_grpo/packing.py](trl/experimental/async_grpo/packing.py)
- [trl/experimental/async_grpo/tree_gated_delta_rule.py](trl/experimental/async_grpo/tree_gated_delta_rule.py)
- [trl/experimental/async_grpo/vllm_client.py](trl/experimental/async_grpo/vllm_client.py)
- [trl/experimental/async_grpo/weight_transfer.py](trl/experimental/async_grpo/weight_transfer.py)

</details>



## Purpose and Scope

This document details the architecture and implementation of asynchronous Group Relative Policy Optimization (`AsyncGRPOTrainer`) and decoupled generation within the TRL library [docs/source/async_grpo_trainer.md:1-16](). Async GRPO separates rollout generation and reward scoring from gradient optimization, allowing generation on external `vllm serve` instances to run concurrently with training updates [docs/source/async_grpo_trainer.md:13-28](). This page covers the background rollout worker, rollout queues, token-budget dynamic batching, prefix tries and tree packing, staleness filtering, and NCCL weight transfer mechanisms.

Sources: [docs/source/async_grpo_trainer.md:1-28]()

---

## Decoupled Architecture and Core Components

Standard `GRPOTrainer` alternates between generation and training phases sequentially [docs/source/async_grpo_trainer.md:19-21](). `AsyncGRPOTrainer` separates these responsibilities into two concurrent pipelines:
1. **The Rollout Pipeline**: Managed by `AsyncRolloutWorker`, which communicates via an `asyncio` event loop with an external `vLLM` server, scores completions using reward callables, computes group-normalized advantages, and pushes samples to a queue [docs/source/async_grpo_trainer.md:23-28]().
2. **The Training Pipeline**: Managed by `AsyncGRPOTrainer`, which consumes rollouts from the queue, executes forward-backward passes, computes the clipped surrogate loss, and synchronizes updated weights back to the server [docs/source/async_grpo_trainer.md:23-28]().

The following diagram maps the logical subsystem roles to their concrete code entities across processes:

**Async GRPO Subsystem and Code Entity Mapping**
```mermaid
graph TD
    subgraph "TrainerProcess"
        AsyncGRPOTrainer["AsyncGRPOTrainer"]
        WeightTransferClient["WeightTransferClient"]
    end

    subgraph "BackgroundChildProcess"
        AsyncRolloutWorker["AsyncRolloutWorker"]
        _AsyncRolloutLoop["_AsyncRolloutLoop"]
    end

    subgraph "ExternalInferenceServer"
        VLLMClient["VLLMClient"]
        vllmServer["vllm serve"]
    end

    AsyncGRPOTrainer -->|"spawns and manages"| AsyncRolloutWorker
    AsyncRolloutWorker -->|"executes loop"| _AsyncRolloutLoop
    AsyncGRPOTrainer -->|"instantiates"| WeightTransferClient
    WeightTransferClient -->|"invokes API"| VLLMClient
    VLLMClient -->|"HTTP requests"| vllmServer
```
Sources: [trl/experimental/async_grpo/async_grpo_trainer.py:47-65](), [trl/experimental/async_grpo/async_rollout_worker.py:40-65](), [trl/experimental/async_grpo/vllm_client.py:29-50]()

### Rollout Worker Protocol

The rollout worker adheres to `RolloutWorkerProtocol`, exposing queues for rollout samples and worker-measured metrics, alongside lifecycle methods (`start`, `stop`, `update_model_version`, and `check_health`) [trl/experimental/async_grpo/async_grpo_trainer.py:118-159]().

Sources: [trl/experimental/async_grpo/async_grpo_trainer.py:47-159](), [trl/experimental/async_grpo/async_rollout_worker.py:40-65]()

---

## Rollout Queues and Dynamic Batching

The trainer and worker exchange items through thread-safe or multiprocessing queues (`queue.Queue` or `multiprocessing.queues.Queue`) [trl/experimental/async_grpo/async_grpo_trainer.py:118-141](). The worker populates `rollout_buffer` with scored `RolloutSample` structures [trl/experimental/async_grpo/async_rollout_worker.py:69-98](). 

Batching strategies such as `TokenBudgetBatcher` and `FixedCountBatcher` group variable-length sequences dynamically based on available token budgets per training step, ensuring optimal hardware utilization without excessive padding [tests/experimental/test_async_grpo_trainer.py:48-50]().

Sources: [trl/experimental/async_grpo/async_grpo_trainer.py:118-141](), [trl/experimental/async_grpo/async_rollout_worker.py:69-98](), [tests/experimental/test_async_grpo_trainer.py:48-50]()

---

## Tree Packing and Multi-Turn Rollouts

To handle multi-turn conversations and agentic rollout traces efficiently, `TreeRow` in `trl/experimental/async_grpo/packing.py` constructs a prefix trie over samples [trl/experimental/async_grpo/packing.py:28-48]().

### Trie Construction and Packing
- **Prefix Sharing**: Shared prompt or conversational turn prefixes are forwarded only once in the decoder, reducing compute by the packing ratio (raw tokens divided by unique trie tokens) [trl/experimental/async_grpo/packing.py:28-36]().
- **Tree Attention**: `TreeRow` keys nodes on token pairs `(token, next_token)` so that branching occurs precisely one token before trajectories diverge [trl/experimental/async_grpo/packing.py:36-47]().
- **DFS Pre-order Layout**: The `pack()` method flattens the trie into contiguous segments and produces index tensors (`tree_kv_index`, `tree_cu_seqlens_q`, `tree_cu_seqlens_k`, and `tree_segment_parents`) required by tree-attention and recurrent delta-rule kernels [trl/experimental/async_grpo/packing.py:99-125]().

Sources: [trl/experimental/async_grpo/packing.py:28-125]()

---

## Staleness Filtering and Version Control

Because rollout generation runs concurrently in the background, generated samples originate from past model checkpoints. `AsyncGRPOTrainer` tracks policy versions to manage staleness [trl/experimental/async_grpo/async_grpo_trainer.py:151-154]().

- **Staleness Metric**: Computed as `staleness = current_version - sample.model_version` [trl/experimental/async_grpo/async_grpo_trainer.py:102]().
- **Filtering Threshold**: If `staleness` exceeds `max_staleness` specified in `AsyncGRPOConfig`, the sample is dropped to prevent training destabilization from severely off-policy data [trl/experimental/async_grpo/async_grpo_trainer.py:103-105]().
- **Version Updates**: The trainer periodically invokes `worker.update_model_version(model_version)` to notify background workers of the active model checkpoint version [trl/experimental/async_grpo/async_grpo_trainer.py:151-154]().

Sources: [trl/experimental/async_grpo/async_grpo_trainer.py:102-105](), [trl/experimental/async_grpo/async_grpo_trainer.py:151-154](), [docs/source/async_grpo_trainer.md:40-42]()

---

## NCCL Weight Transfer and Synchronization

To update the vLLM generation engine without incurring disk I/O overhead, `WeightTransferClient` streams trainer model weights directly over NCCL [trl/experimental/async_grpo/weight_transfer.py:44-83]().

### Weight Sync Flow
1. **Handshake & Initialization**: `init_weight_transfer()` establishes a distributed rendezvous via `VLLMClient` and sets up the NCCL communication group (`model_update_group`) [trl/experimental/async_grpo/weight_transfer.py:84-135]().
2. **Stateful Trainer Engine Support**: Depending on the vLLM version, `_HAS_STATEFUL_TRAINER_ENGINE` switches between legacy `NCCLWeightTransferEngine` and stateful packed broadcast producers (`packed_nccl_broadcast_producer`) [trl/experimental/async_grpo/weight_transfer.py:33-40]().
3. **Execution**: `send_weights()` pauses server inference, invokes `start_weight_update()`, and transmits parameters across the NCCL communicator [trl/experimental/async_grpo/weight_transfer.py:136-152]().

**NCCL Weight Transfer Sequence and Code Entities**
```mermaid
sequenceDiagram
    participant AsyncGRPOTrainer as AsyncGRPOTrainer
    participant WeightTransferClient as WeightTransferClient
    participant VLLMClient as VLLMClient
    participant model_update_group as model_update_group
    participant vllmServer as vllm_serve

    AsyncGRPOTrainer->>WeightTransferClient: init_weight_transfer()
    WeightTransferClient->>VLLMClient: wait_for_server_ready()
    WeightTransferClient->>vllmServer: init_weight_transfer_engine(init_info)
    WeightTransferClient->>model_update_group: open_trainer_endpoint() / trainer_init()
    Note over AsyncGRPOTrainer,vllmServer: Training optimization steps execute
    AsyncGRPOTrainer->>WeightTransferClient: send_weights(iterator)
    WeightTransferClient->>VLLMClient: start_weight_update()
    WeightTransferClient->>model_update_group: packed_nccl_broadcast_producer() / trainer_send_weights()
    model_update_group->>vllmServer: Broadcast tensors over NCCL
```
Sources: [trl/experimental/async_grpo/weight_transfer.py:33-152](), [trl/experimental/async_grpo/vllm_client.py:133-145]()

---

## Configuration and Setup

`AsyncGRPOConfig` defines configuration options specific to asynchronous GRPO training [trl/experimental/async_grpo/async_grpo_config.py:21-25](). Key parameters include:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `max_staleness` | `4` | Maximum version lag permitted before discarding a rollout sample. |
| `max_inflight_tasks` | `-1` | Maximum concurrent vLLM generation tasks (auto-calculated if unset). |
| `weight_sync_steps` | `1` | Number of training steps between NCCL weight synchronization calls. |
| `vllm_server_base_url` | `"http://localhost:8000"` | HTTP base URL pointing to the external vLLM server instance. |
| `fork_threshold_tokens` | `1024` | Token drift threshold for re-tokenized multi-turn conversations. |

Sources: [trl/experimental/async_grpo/async_grpo_config.py:21-105]()

---

# Page: Memory Optimization and Distributed Training

# Memory Optimization and Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.md](docs/source/customization.md)
- [docs/source/deepspeed_integration.md](docs/source/deepspeed_integration.md)
- [docs/source/distributing_training.md](docs/source/distributing_training.md)
- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kernels_hub.md](docs/source/kernels_hub.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [examples/accelerate_configs/alst_ulysses_4gpu.yaml](examples/accelerate_configs/alst_ulysses_4gpu.yaml)
- [examples/accelerate_configs/context_parallel_2gpu.yaml](examples/accelerate_configs/context_parallel_2gpu.yaml)

</details>



This page serves as a high-level overview of memory optimization techniques and distributed training infrastructure across TRL. When scaling post-training workflows to large foundation models or long context lengths, balancing VRAM consumption and training throughput is critical. 

**Scope**: This page provides high-level summaries. For comprehensive implementation details, parameter guides, and advanced configurations, refer to the child pages:
- [PEFT and Quantization](#9.1) — Document PEFT integration (`LoraConfig`, DoRA, RSLoRA, QLoRA), quantization (`BitsAndBytesConfig`), adapter management, `use_adapter` context manager, and Unsloth integration.
- [Distributed Training Strategies](#9.2) — Explain DeepSpeed ZeRO integration, FSDP v1/v2, context parallelism, `accelerate` configs, `prepare_deepspeed` / `prepare_fsdp`, and distributed test coverage.
- [Memory Optimization Techniques](#9.3) — Cover gradient checkpointing, activation offloading, padding-free mode, dataset packing (`packing=True`, `packing_strategy="bfd"`), fused LM head, and vLLM sleep mode.
- [Custom Triton Kernels](#9.4) — Document `trl/kernels/` (`chunked_logprob`, `chunked_divergence`, `logprob_entropy` Triton kernels), dispatcher logic, and Kernels-Hub integration.

---

## 9.1 PEFT and Quantization

Parameter-Efficient Fine-Tuning (PEFT) and quantization significantly reduce memory requirements by training only a small subset of adapter parameters or lowering weight precision [docs/source/reducing_memory_usage.md:101-126](). TRL natively supports injecting adapters via `peft_config` across all trainers [docs/source/reducing_memory_usage.md:111-123](). 

Quantization configurations (such as 4-bit or 8-bit loading via `BitsAndBytesConfig`) can be passed directly during model initialization or when instantiating reference models [docs/source/customization.md:43-56](). For full details on adapter management, context managers, and hardware optimizations, see [PEFT and Quantization](#9.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["PEFT & Quantization Concepts"]
        NL_LoRA["Parameter Efficient Fine-Tuning"]
        NL_Quant["4-bit / 8-bit Quantization"]
        NL_Adapter["Adapter Management"]
    end

    subgraph CodeEntitySpace ["TRL Code Entities"]
        LC["peft.LoraConfig<br/>(docs/source/reducing_memory_usage.md)"]
        BBC["transformers.BitsAndBytesConfig<br/>(docs/source/customization.md)"]
        Trainer["trl.SFTTrainer / trl.DPOTrainer<br/>(peft_config parameter)"]
    end

    NL_LoRA --> LC
    NL_Quant --> BBC
    LC --> Trainer
    BBC --> Trainer
```
Sources: [docs/source/reducing_memory_usage.md:101-126](), [docs/source/customization.md:43-56]()

---

## 9.2 Distributed Training Strategies

To scale training beyond a single GPU, TRL relies on 🤗 Accelerate to coordinate distributed data parallelism (DDP), DeepSpeed ZeRO stages, and Fully Sharded Data Parallel (FSDP v1/v2) [docs/source/distributing_training.md:1-39](). Trainers utilize internal utility functions like `prepare_deepspeed` and `prepare_fsdp` to wrap models and optimizers according to the active `accelerate` configuration [examples/accelerate_configs/alst_ulysses_4gpu.yaml:1-45]().

Context parallelism and sequence parallelism (such as Ring Attention and ALST/Ulysses) are supported via `ParallelismConfig` for ultra-long context training [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30](). For setup guides and configuration files, see [Distributed Training Strategies](#9.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Distributed Infrastructure"]
        NL_DS["DeepSpeed ZeRO Optimization"]
        NL_FSDP["Fully Sharded Data Parallel"]
        NL_CP["Context / Sequence Parallelism"]
    end

    subgraph CodeEntitySpace ["Distributed Code Entities"]
        DSC["deepspeed_config.yaml<br/>(examples/accelerate_configs/alst_ulysses_4gpu.yaml)"]
        FSDPC["fsdp_config.yaml<br/>(examples/accelerate_configs/context_parallel_2gpu.yaml)"]
        PConf["ParallelismConfig<br/>(sp_size, cp_size)"]
    end

    NL_DS --> DSC
    NL_FSDP --> FSDPC
    NL_CP --> PConf
```
Sources: [docs/source/distributing_training.md:1-117](), [examples/accelerate_configs/alst_ulysses_4gpu.yaml:1-45](), [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30]()

---

## 9.3 Memory Optimization Techniques

Memory efficiency can be improved via data-level and model-level mechanisms. Truncation and dataset packing (using Best-Fit Decreasing bin packing via `packing=True` and `packing_strategy="bfd"`) minimize padding overhead in `SFTTrainer` [docs/source/reducing_memory_usage.md:11-100](). 

Padding-free batching flattens variable-length sequences, while gradient checkpointing and activation offloading reduce peak VRAM during backward passes [docs/source/reducing_memory_usage.md:1-10](), [docs/source/reducing_memory_usage.md:127-134](). For online methods using vLLM, sleep mode offloads weights during the training step [docs/source/speeding_up_training.md:1-16](). For details, see [Memory Optimization Techniques](#9.3).

Sources: [docs/source/reducing_memory_usage.md:1-134](), [docs/source/speeding_up_training.md:1-16]()

---

## 9.4 Custom Triton Kernels

TRL integrates optimized Triton kernels under `trl/kernels/` to compute specialized operations like `chunked_logprob`, `chunked_divergence`, and `logprob_entropy` efficiently without materializing large intermediate tensors [docs/source/kernels_hub.md:1-45](). 

Additionally, TRL supports pulling pre-compiled attention backends and kernels directly from the Hugging Face Kernels Hub using string specifiers (e.g., `attn_implementation="kernels-community/flash-attn2"`) [docs/source/kernels_hub.md:18-45](). For kernel implementation specifics and dispatch logic, see [Custom Triton Kernels](#9.4).

Sources: [docs/source/kernels_hub.md:1-68]()

---

# Page: PEFT and Quantization

# PEFT and Quantization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/peft_integration.md](docs/source/peft_integration.md)
- [docs/source/unsloth_integration.md](docs/source/unsloth_integration.md)
- [trl/trainer/model_config.py](trl/trainer/model_config.py)

</details>



This page documents parameter-efficient fine-tuning (PEFT) methods and quantization techniques supported in TRL. PEFT methods like LoRA train only a small subset of model parameters, significantly reducing memory requirements and enabling fine-tuning of larger models on limited hardware. Quantization further reduces memory by loading model weights in lower precision (4-bit or 8-bit). This document covers core PEFT configurations (LoRA, QLoRA, DoRA, RSLoRA), adapter management via the `use_adapter` context manager, model preparation workflows, and integration with optimization frameworks like Unsloth.

## Overview

TRL provides two primary mechanisms for configuring PEFT and quantization:

1.  **Direct PEFT configuration**: Pass a `peft_config` object directly to trainers [docs/source/peft_integration.md:89-112]().
2.  **ModelConfig integration**: Use the `ModelConfig` class for unified configuration via CLI or Python API [trl/trainer/model_config.py:18-81]().

Both approaches support LoRA and its variants (RSLoRA, DoRA), as well as 4-bit and 8-bit quantization through the `bitsandbytes` library [trl/trainer/model_config.py:71-80](). When combined, these techniques enable QLoRA (Quantized LoRA), allowing efficient fine-tuning of very large models.

Sources: [trl/trainer/model_config.py:18-81](), [docs/source/peft_integration.md:1-112]()

## Configuration Architecture

The following diagram illustrates how PEFT and quantization parameters flow through the TRL configuration system, bridging natural language inputs to internal code entities.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLI["CLIArguments<br/>--use_peft --load_in_4bit --lora_r 32"]
        PyArgs["PythonArgs<br/>ModelConfig(use_peft=True, load_in_4bit=True)"]
    end
    
    subgraph "CodeEntitySpace"
        ModelConfig["ModelConfig<br/>trl/trainer/model_config.py"]
        GetQuant["get_quantization_config()<br/>trl/trainer/utils.py"]
        GetPEFT["get_peft_config()<br/>trl/trainer/utils.py"]
        BNBConfig["BitsAndBytesConfig<br/>transformers"]
        PEFTConfig["LoraConfig<br/>peft"]
    end
    
    subgraph "TrainerExecution"
        SFTTrainer["SFTTrainer<br/>trl/trainer/sft_trainer.py"]
        DPOTrainer["DPOTrainer<br/>trl/trainer/dpo_trainer.py"]
        GRPOTrainer["GRPOTrainer<br/>trl/trainer/grpo_trainer.py"]
    end
    
    CLI --> ModelConfig
    PyArgs --> ModelConfig
    
    ModelConfig --> GetQuant
    ModelConfig --> GetPEFT
    
    GetQuant --> BNBConfig
    GetPEFT --> PEFTConfig
    
    BNBConfig --> SFTTrainer
    PEFTConfig --> SFTTrainer
    PEFTConfig --> DPOTrainer
    PEFTConfig --> GRPOTrainer
```

Sources: [trl/trainer/model_config.py:18-183](), [docs/source/peft_integration.md:23-112]()

## ModelConfig: Central Configuration Class

The `ModelConfig` class centralizes all model loading, PEFT, and quantization parameters [trl/trainer/model_config.py:18-183](). It is used by the `TrlParser` to merge CLI arguments and YAML configs into a unified model setup.

### Core PEFT and Quantization Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `use_peft` | `bool` | `False` | Whether to use PEFT for training [trl/trainer/model_config.py:105-108]() |
| `lora_r` | `int` | `16` | LoRA rank [trl/trainer/model_config.py:109-112]() |
| `lora_alpha` | `int` | `32` | LoRA alpha scaling [trl/trainer/model_config.py:113-116]() |
| `lora_target_modules` | `list[str]` | `None` | Modules to apply LoRA to [trl/trainer/model_config.py:121-124]() |
| `load_in_4bit` | `bool` | `False` | Use 4-bit quantization [trl/trainer/model_config.py:73-76]() |
| `load_in_8bit` | `bool` | `False` | Use 8-bit quantization [trl/trainer/model_config.py:71-72]() |
| `use_rslora` | `bool` | `False` | Use Rank-Stabilized LoRA [trl/trainer/model_config.py:137-143]() |
| `use_dora` | `bool` | `False` | Use Weight-Decomposed LoRA [trl/trainer/model_config.py:144-152]() |

Sources: [trl/trainer/model_config.py:18-183]()

## LoRA, QLoRA, DoRA, and RSLoRA Implementation

TRL integrates tightly with `peft` and `bitsandbytes` to handle model transformation and low-rank adaptation [docs/source/peft_integration.md:1-222]().

- **LoRA**: Injects trainable rank decomposition matrices into transformer layers while freezing the base weights [docs/source/peft_integration.md:3-5]().
- **QLoRA**: Combines 4-bit NormalFloat (`nf4`) quantization via `bitsandbytes` with LoRA adapters, drastically reducing memory footprints [trl/trainer/model_config.py:75-78]().
- **RSLoRA (Rank-Stabilized LoRA)**: Sets the adapter scaling factor to $\frac{\alpha}{\sqrt{r}}$ instead of $\frac{\alpha}{r}$, improving stability at higher ranks [trl/trainer/model_config.py:61-63]().
- **DoRA (Weight-Decomposed Low-Rank Adaptation)**: Decomposes weight updates into magnitude and direction components, where direction is handled via LoRA and magnitude via a learnable vector [trl/trainer/model_config.py:64-70]().

Sources: [trl/trainer/model_config.py:44-80](), [docs/source/peft_integration.md:1-222]()

## Adapter Management and the `use_adapter` Context Manager

During preference optimization (such as DPO or KTO) and multi-task evaluations, it is frequently necessary to toggle between active adapters or temporarily disable PEFT layers to compute reference log probabilities [docs/source/peft_integration.md:1-222](). TRL provides utilities and context managers to handle adapter switching cleanly within trainer execution loops.

When using models where reference logits are derived from the base model or an alternate adapter, TRL's internal methods switch adapter contexts or execute forward passes under disabled adapter states [docs/source/peft_integration.md:1-222]().

Sources: [docs/source/peft_integration.md:1-222]()

## Gradient Checkpointing and Model Preparation Workflow

To optimize memory utilization during PEFT and QLoRA training, TRL integrates model loading, k-bit preparation, adapter injection, and gradient checkpointing into a unified sequence.

### Model Preparation Workflow Diagram

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserConfig["User Configuration<br/>--load_in_4bit --use_peft"]
    end
    
    subgraph "CodeEntitySpace"
        Load["AutoModelForCausalLM.from_pretrained()<br/>transformers"]
        KBit["prepare_model_for_kbit_training()<br/>peft"]
        Wrap["get_peft_model()<br/>peft"]
        GradCheck["model.gradient_checkpointing_enable()<br/>torch"]
    end
    
    UserConfig --> Load
    Load --> KBit
    KBit --> Wrap
    Wrap --> GradCheck
```

Sources: [trl/trainer/model_config.py:18-183](), [docs/source/peft_integration.md:118-152]()

## Unsloth Integration

TRL natively integrates with [Unsloth](https://github.com/unslothai/unsloth) to accelerate training and reduce VRAM consumption up to 80% using hand-written Triton kernels and manual backward engines [docs/source/unsloth_integration.md:1-14]().

Instead of loading standard transformers models, Unsloth workflows utilize `FastLanguageModel` for model loading and adapter patching [docs/source/unsloth_integration.md:25-60]().

### Unsloth Initialization Example

```python
from unsloth import FastLanguageModel
from trl import SFTConfig, SFTTrainer

model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/mistral-7b",
    max_seq_length=2048,
    dtype="auto",
    load_in_4bit=True,
)

model = FastLanguageModel.get_peft_model(
    model,
    r=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_alpha=16,
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing=True,
)

trainer = SFTTrainer(
    model=model,
    args=SFTConfig(output_dir="./output"),
    train_dataset=dataset,
)
```

Sources: [docs/source/unsloth_integration.md:1-72]()

## CLI Examples

### QLoRA with SFT
```bash
trl sft \
    --model_name_or_path Qwen/Qwen2-0.5B \
    --use_peft \
    --load_in_4bit \
    --lora_r 32 \
    --lora_alpha 16 \
    --output_dir Qwen2-0.5B-QLoRA
```

Sources: [docs/source/peft_integration.md:25-35]()

### LoRA with GRPO (High Rank)
```bash
trl grpo \
    --model_name_or_path Qwen/Qwen3-0.6B \
    --use_peft \
    --lora_r 256 \
    --lora_alpha 16 \
    --lora_target_modules all-linear \
    --output_dir Qwen-GRPO-LoRA
```

Sources: [docs/source/peft_integration.md:1-222]()

## Key Classes and Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `ModelConfig` | [trl/trainer/model_config.py:18]() | Dataclass defining PEFT, quantization, and model loading CLI/Python arguments [trl/trainer/model_config.py:18-81](). |
| `FastLanguageModel` | Unsloth package | Optimized model loading and patching provider for accelerated training [docs/source/unsloth_integration.md:25-60](). |
| `LoraConfig` | PEFT package | Configuration object specifying LoRA rank, alpha, target modules, and task types [docs/source/peft_integration.md:40-50](). |

Sources: [trl/trainer/model_config.py:18-81](), [docs/source/peft_integration.md:40-50](), [docs/source/unsloth_integration.md:25-60]()

---

# Page: Distributed Training Strategies

# Distributed Training Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.md](docs/source/customization.md)
- [docs/source/deepspeed_integration.md](docs/source/deepspeed_integration.md)
- [docs/source/distributing_training.md](docs/source/distributing_training.md)
- [docs/source/kernels_hub.md](docs/source/kernels_hub.md)
- [docs/source/long_context_training.md](docs/source/long_context_training.md)
- [examples/accelerate_configs/alst_ulysses_4gpu.yaml](examples/accelerate_configs/alst_ulysses_4gpu.yaml)
- [examples/accelerate_configs/context_parallel_2gpu.yaml](examples/accelerate_configs/context_parallel_2gpu.yaml)
- [examples/accelerate_configs/deepspeed_zero1.yaml](examples/accelerate_configs/deepspeed_zero1.yaml)
- [examples/accelerate_configs/deepspeed_zero2.yaml](examples/accelerate_configs/deepspeed_zero2.yaml)
- [examples/accelerate_configs/deepspeed_zero3.yaml](examples/accelerate_configs/deepspeed_zero3.yaml)
- [examples/accelerate_configs/multi_gpu.yaml](examples/accelerate_configs/multi_gpu.yaml)
- [examples/sft_qwen3_8b_1m_context/context_parallel_8gpu.yaml](examples/sft_qwen3_8b_1m_context/context_parallel_8gpu.yaml)
- [examples/sft_qwen3_8b_1m_context/sft_qwen3_8b_1m_context.py](examples/sft_qwen3_8b_1m_context/sft_qwen3_8b_1m_context.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/distributed/test_distributed.py](tests/distributed/test_distributed.py)

</details>



The purpose and scope of this page is to detail TRL's architecture and integration mechanisms for distributed training across multiple GPUs and nodes. This includes DeepSpeed ZeRO integration (`prepare_deepspeed`), PyTorch Fully Sharded Data Parallel (FSDP v1 and v2 via `prepare_fsdp`), context and sequence parallelism (Ring Attention and ALST/Ulysses), Hugging Face Accelerate configurations, model unwrapping for generation (`unwrap_model_for_generation`), and the automated distributed test suite.

Sources: [docs/source/distributing_training.md:1-25](), [tests/distributed/test_distributed.py:1-134]()

---

## 1. Supported Distributed Backends and Accelerate Configs

TRL leverages [🤗 Accelerate](https://github.com/huggingface/accelerate) to orchestrate multi-GPU and multi-node workloads [docs/source/distributing_training.md:1-15](). The distributed backend is configured via YAML configuration files or environment arguments passed to `accelerate launch` [docs/source/distributing_training.md:15-23]().

| Distributed Type | Configuration File / Plugin | Sharding Target | Primary Use Case |
|---|---|---|---|
| `DDP` (`DistributedDataParallel`) | `examples/accelerate_configs/ddp.yaml` (or default) | None (full model replica per device) | Standard multi-GPU training, fast prototyping |
| `DEEPSPEED` (ZeRO-1/2) | `examples/accelerate_configs/deepspeed_zero2.yaml` | Optimizer states & gradients | Medium-to-large models fitting across devices |
| `DEEPSPEED` (ZeRO-3) | `examples/accelerate_configs/deepspeed_zero3.yaml` | Parameters, gradients, and optimizer states | Massive models requiring layer-wise parameter sharding |
| `FSDP` (FSDP v2) | `examples/accelerate_configs/context_parallel_2gpu.yaml` | Fully sharded parameters with PyTorch native FSDP2 | Long-context training, FSDP-native environments |

Sources: [docs/source/distributing_training.md:1-51](), [examples/accelerate_configs/deepspeed_zero2.yaml:1-21](), [examples/accelerate_configs/deepspeed_zero3.yaml:1-22](), [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30]()

---

## 2. Core Model Preparation and Unwrapping Utilities

TRL exposes utility functions in `trl.models` to manage secondary models (such as reference models in DPO or GRPO) and to prepare policy models for generation under sharded backends.

### `prepare_deepspeed` and ZeRO Stage Handling

When initializing secondary models under DeepSpeed, `prepare_deepspeed` inspects the active plugin from `accelerator.state.deepspeed_plugin` [trl/models/utils.py:225-262](). 

- If ZeRO Stage 3 is active, it computes bucket sizes based on the model's `hidden_size` (`reduce_bucket_size`, `stage3_param_persistence_threshold`, and `stage3_prefetch_bucket_size`).
- If ZeRO Stage 1 or 2 is active, it overrides the stage to `0` so that reference models maintain an unsharded replica per device, accelerating inference and log-probability evaluation.

```mermaid
graph TD
    A["prepare_deepspeed(model, accelerator)"] --> B["Read deepspeed_plugin from accelerator.state"]
    B --> C{"zero_stage == 3?"}
    C -- "Yes" --> D["Configure Stage 3 bucket sizes\nreduce_bucket_size\nstage3_param_persistence_threshold\nstage3_prefetch_bucket_size"]
    C -- "No" --> E["Override: zero_stage = 0\n(Full unsharded replica per device)"]
    D --> F["deepspeed.initialize(model=model, config=config_kwargs)"]
    E --> F
    F --> G["model.eval()"]
    G --> H["Return DeepSpeedEngine"]
```

Sources: [trl/models/utils.py:225-262]()

### `unwrap_model_for_generation` and ZeRO-3 Hook Management

Algorithms like `GRPOTrainer` and `RLOOTrainer` invoke `.generate()` on policy models during the rollout phase. Because distributed wrappers (especially DeepSpeed ZeRO-3 and FSDP) shard parameters across devices, generation requires gathering parameters into contiguous memory blocks.

`unwrap_model_for_generation` handles this via a context manager:
1. Calls `accelerator.unwrap_model(model)` to retrieve the underlying `PreTrainedModel` [trl/models/utils.py:97-141]().
2. Temporarily disables gradient checkpointing via `unwrapped_model.gradient_checkpointing_disable()` [trl/models/utils.py:97-141]().
3. If ZeRO-3 is active and `gather_deepspeed3_params=True`, enters `deepspeed.zero.GatheredParameters`, executing `remove_hooks(model)` on entry and `add_hooks(model)` on exit [trl/models/utils.py:47-94]().

```mermaid
sequenceDiagram
    participant T as "Trainer"
    participant U as "unwrap_model_for_generation"
    participant DS as "deepspeed.zero.GatheredParameters"
    participant M as "PreTrainedModel"

    T->>U: "Enter context manager"
    U->>M: "accelerator.unwrap_model(model)"
    U->>M: "gradient_checkpointing_disable()"
    alt "ZeRO-3 and gather_deepspeed3_params=True"
        U->>DS: "Enter GatheredParameters context"
        U->>M: "remove_hooks(model)"
        U-->>T: "Yield unwrapped_model"
        T->>M: "unwrapped_model.generate(...)"
        U->>M: "add_hooks(model)"
        U->>DS: "Exit GatheredParameters"
    else "Other Backends (DDP / FSDP / ZeRO-2)"
        U-->>T: "Yield unwrapped_model"
        T->>M: "unwrapped_model.generate(...)"
    end
    U->>M: "gradient_checkpointing_enable()"
```

Sources: [trl/models/utils.py:47-222]()

### `prepare_fsdp`

`prepare_fsdp` inspects `fsdp_plugin.fsdp_version` to wrap reference models or policy models with PyTorch FSDP [trl/models/utils.py:265-310]().

- **FSDP v1 (`fsdp_version == 1`)**: Sets auto-wrap policy and wraps with `torch.distributed.fsdp.FullyShardedDataParallel` using sharding strategy, CPU offload, and mixed precision policies [trl/models/utils.py:265-310]().
- **FSDP v2 (`fsdp_version == 2`)**: Invokes `torch.distributed.fsdp.fully_shard` in place, incorporating device meshes from the accelerator and handling ignored modules via `get_parameters_from_modules` [trl/models/utils.py:38-39]().

```mermaid
graph TD
    A["prepare_fsdp(model, accelerator)"] --> B{"Model already FSDP / FSDPModule?"}
    B -- "Yes" --> C["model.eval() -> Return"]
    B -- "No" --> D["Read fsdp_plugin from accelerator.state"]
    D --> E{"fsdp_plugin.fsdp_version"}
    E -- "1" --> F["set_auto_wrap_policy(model)\nFullyShardedDataParallel(model, ...)"]
    E -- "2" --> G["Get device_mesh from accelerator\nGet ignored parameters\nfully_shard(model, ...)"]
    F --> H["model.eval() -> Return"]
    G --> H
```

Sources: [trl/models/utils.py:38-39](), [trl/models/utils.py:265-310]()

---

## 3. Context and Sequence Parallelism

For extremely long context training (e.g., sequences exceeding 1M tokens), standard data parallelism causes memory overflow in attention blocks and loss calculations [docs/source/long_context_training.md:1-35](). TRL supports two primary sequence-sharding strategies:

### Ring Attention / Context Parallelism (FSDP2)
- **Configuration**: `cp_size` specified in `parallelism_config` alongside FSDP v2 [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30]().
- **Mechanism**: Splits individual sequence tokens across `cp_size` GPUs. Activations are passed ring-wise between devices during attention computation.
- **Example Script**: `examples/sft_qwen3_8b_1m_context/sft_qwen3_8b_1m_context.py` utilizes FSDP2 with gradient checkpointing `offload=True` to train Qwen3-8B on 1M-token sequences [examples/sft_qwen3_8b_1m_context/sft_qwen3_8b_1m_context.py:1-119]().

### ALST / Ulysses Sequence Parallelism (DeepSpeed)
- **Configuration**: `sp_size` and `dp_shard_size` configured under `parallelism_config` with `deepspeed_config` (ZeRO-3) [examples/accelerate_configs/alst_ulysses_4gpu.yaml:1-45]().
- **Mechanism**: Attention head parallelism (Ulysses) splits sequence dimensions across devices by transposing tensors before and after attention projection layers.

Sources: [docs/source/long_context_training.md:1-95](), [examples/accelerate_configs/context_parallel_2gpu.yaml:1-30](), [examples/accelerate_configs/alst_ulysses_4gpu.yaml:1-45](), [examples/sft_qwen3_8b_1m_context/sft_qwen3_8b_1m_context.py:1-119]()

---

## 4. Distributed Test Coverage

TRL maintains comprehensive integration tests for distributed environments under `tests/distributed/test_distributed.py` [tests/distributed/test_distributed.py:1-189]().

### Test Suite Execution
- **Decorator**: `@require_torch_multi_accelerator` ensures tests only execute when multiple GPUs are available [tests/distributed/test_distributed.py:46-65]().
- **Launcher**: Tests spawn subprocesses via `accelerate launch` using configuration files stored in shared test data (`fsdp2`, `zero2`, `zero3`, `ddp`) [tests/distributed/test_distributed.py:57-134]().
- **Parameterized Coverage**: `test_sft`, `test_sft_nll_loss`, and asynchronous trainer checkpoints are validated across backends in CI pipelines [tests/distributed/test_distributed.py:67-189]().

```mermaid
graph TD
    A["pytest tests/distributed/test_distributed.py"] --> B["TestDistributed.test_sft(config)"]
    B --> C["accelerate launch --config_file fsdp_config.yaml trl/scripts/sft.py"]
    C --> D["Initialize Distributed Environment (FSDP2 / ZeRO-2 / ZeRO-3 / DDP)"]
    D --> E["Execute SFTTrainer Training Loop on Tiny Model"]
    E --> F["Assert Successful Return Code & Checkpoint Validity"]
```

Sources: [tests/distributed/test_distributed.py:46-189](), [tests/conftest.py:1-45]()

---

# Page: Memory Optimization Techniques

# Memory Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/dpo_trainer.md](docs/source/dpo_trainer.md)
- [docs/source/kto_trainer.md](docs/source/kto_trainer.md)
- [docs/source/reducing_memory_usage.md](docs/source/reducing_memory_usage.md)
- [docs/source/reward_trainer.md](docs/source/reward_trainer.md)
- [docs/source/sft_trainer.md](docs/source/sft_trainer.md)
- [docs/source/speeding_up_training.md](docs/source/speeding_up_training.md)
- [tests/test_activation_offloading.py](tests/test_activation_offloading.py)
- [tests/test_utils.py](tests/test_utils.py)
- [trl/kernels/logprob_entropy.py](trl/kernels/logprob_entropy.py)
- [trl/models/activation_offloading.py](trl/models/activation_offloading.py)
- [trl/scripts/env.py](trl/scripts/env.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page documents memory optimization techniques available in TRL to reduce GPU memory consumption during training. These techniques can be combined to enable training larger models on limited hardware.

For information about distributed training strategies (DeepSpeed, FSDP, DDP), see [Distributed Training Strategies](#9.2). For PEFT and quantization setup details, see [PEFT and Quantization](#9.1).

## Overview of Memory Optimization Stack

```mermaid
graph TB
    subgraph "TrainingProcess"
        Model["Model Forward/Backward"]
        Optim["Optimizer Step"]
        Gen["Generation (Online Methods)"]
    end
    
    subgraph "DataLevelOptimizations"
        Trunc["Truncation: max_length"]
        Pack["Dataset Packing: pack_dataset()"]
        PadFree["Padding-Free Mode: padding_free=True"]
    end
    
    subgraph "ModelLevelOptimizations"
        GradCheck["Gradient Checkpointing: gradient_checkpointing=True"]
        PEFT["PEFT (LoRA/QLoRA): peft_config"]
        Quant["Quantization (4-bit/8-bit): load_in_4bit/8bit"]
        CastFP32["Cast LM Head to FP32: cast_lm_head_to_fp32"]
    end
    
    subgraph "ComputationOptimizations"
        Liger["Liger Kernel: use_liger_kernel=True"]
        ActOff["Activation Offloading: OffloadActivations"]
    end
    
    subgraph "GenerationOptimizations"
        VLLMSleep["vLLM Sleep Mode: vllm_enable_sleep_mode"]
        VLLMMemUtil["vLLM GPU Memory: vllm_gpu_memory_utilization"]
    end
    
    Model --> GradCheck
    Model --> PEFT
    Model --> Quant
    Model --> CastFP32
    Model --> Liger
    Model --> ActOff
    
    Model --> Trunc
    Model --> Pack
    Model --> PadFree
    
    Gen --> VLLMSleep
    Gen --> VLLMMemUtil
```

Sources: [docs/source/reducing_memory_usage.md:1-120](), [trl/models/activation_offloading.py:84-161]()

## Gradient Checkpointing

Gradient checkpointing trades computation for memory by recomputing activations during the backward pass instead of storing them. This significantly reduces memory usage at the cost of ~20-30% slower training.

### Configuration

Gradient checkpointing is controlled via `TrainingArguments`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `gradient_checkpointing` | `bool` | `False` | Enable gradient checkpointing |
| `gradient_checkpointing_kwargs` | `dict` | `None` | Additional kwargs for checkpointing |

```python
from trl import SFTConfig

training_args = SFTConfig(
    gradient_checkpointing=True,
    gradient_checkpointing_kwargs={"use_reentrant": False},
)
```

### Implementation Details

TRL sets `use_reentrant=False` by default for GRPO and other trainers when using transformers < 5.0.0, as this is the PyTorch-recommended setting. For PEFT models, gradient checkpointing requires enabling input gradients to properly track parameter updates.

Sources: [docs/source/reducing_memory_usage.md:1-10](), [docs/source/speeding_up_training.md:1-165]()

## Activation Offloading

Activation offloading moves activations to CPU during the forward pass and brings them back for the backward pass. TRL provides the `OffloadActivations` context manager for this purpose.

### Implementation: OffloadActivations

The `OffloadActivations` class [trl/models/activation_offloading.py:84-161]() is a context manager that inherits from `saved_tensors_hooks` to intercept activations.

- **Storage Deduplication**: It uses `_get_unique_tensor_key` [trl/models/activation_offloading.py:48-76]() to identify tensors sharing the same underlying storage (e.g., views) to avoid redundant offloading.
- **Streaming**: It can use an additional CUDA/NPU/XPU stream (`self.s1`) to overlap communication between device and host with computation on the default stream (`self.s0`) [trl/models/activation_offloading.py:157-161]().
- **Filtering**: Tensors smaller than `min_offload_size` bytes are not offloaded to avoid bandwidth waste [trl/models/activation_offloading.py:129]().

```python
from trl.models.activation_offloading import OffloadActivations

with OffloadActivations(min_offload_size=1024):
    outputs = model(inputs)
    loss = outputs.loss
loss.backward()
```

Sources: [trl/models/activation_offloading.py:48-161](), [tests/test_activation_offloading.py:36-179]()

## Liger Kernel Fused Operations

[Liger Kernel](https://github.com/linkedin/Liger-Kernel) is a collection of Triton kernels that increase throughput and reduce memory by up to 60% by fusing operations like `RMSNorm`, `RoPE`, and `CrossEntropy`.

### Integration in TRL

Liger Kernel is supported across SFT, DPO, GRPO, KTO, and GKD trainers. It is enabled by setting `use_liger_kernel=True` in the trainer config.

Sources: [docs/source/speeding_up_training.md:119-153](), [trl/scripts/env.py:74-74]()

## Padding-Free Mode and FlashAttention

Padding-free mode eliminates padding tokens by concatenating sequences, which significantly reduces memory and compute waste.

```mermaid
graph LR
    subgraph "StandardPadding"
        S1["Seq1: [1,2,3,PAD,PAD]<br/>Seq2: [4,5,PAD,PAD,PAD]"]
        S1Mem["Memory: 10 tokens"]
    end
    
    subgraph "PaddingFree"
        P1["Concatenated: [1,2,3,4,5]<br/>Position IDs: [0,1,2,0,1]"]
        P1Mem["Memory: 5 tokens"]
    end
    
    S1 --> S1Mem
    P1 --> P1Mem
```

### Data Handling

When `padding_free=True`, the data collator flattens batch inputs and constructs custom `position_ids` and block-diagonal attention masks compatible with FlashAttention.

Sources: [docs/source/reducing_memory_usage.md:127-138]()

## Dataset Packing

Packing groups multiple short sequences into a single row up to `max_length`. TRL supports three strategies via `SFTConfig`:

- **`"bfd"`**: Best-Fit Decreasing. Efficiently packs sequences; overflows are truncated [docs/source/reducing_memory_usage.md:81]().
- **`"bfd_split"`**: Best-Fit Decreasing but splits long sequences into chunks instead of truncating [docs/source/reducing_memory_usage.md:83-84]().
- **`"wrapped"`**: Concatenates all tokens into a stream and splits into fixed blocks [docs/source/reducing_memory_usage.md:85]().

```python
from trl import SFTConfig

training_args = SFTConfig(
    packing=True,
    packing_strategy="bfd",
    max_length=2048,
)
```

Sources: [docs/source/reducing_memory_usage.md:63-100]()

## vLLM Memory Management

For online RL methods (GRPO, RLOO, Online DPO), vLLM generation can be optimized to coexist with training memory requirements.

### vLLM Sleep Mode

Sleep mode allows offloading vLLM weights during the optimization step. This is critical in "colocate" mode where training and generation share the same GPU.

1. **Generation Phase**: vLLM weights are loaded on GPU VRAM.
2. **Training Phase**: Enabling sleep mode triggers offloading vLLM weights to CPU, freeing VRAM for gradients and optimizer states.

### Memory Utilization

`vllm_gpu_memory_utilization` defines the fraction of GPU memory reserved for vLLM. Setting this to a lower value (e.g., `0.3`) reserves the majority of VRAM for the training process.

Sources: [docs/source/speeding_up_training.md:1-118]()

## Truncation

Truncation is the simplest way to limit memory usage by discarding tokens beyond a specified threshold.

- **DPO**: Controlled via `max_length` [docs/source/reducing_memory_usage.md:22-32]().
- **SFT**: Controlled via `max_length` [docs/source/reducing_memory_usage.md:40-50]().

Sources: [docs/source/reducing_memory_usage.md:11-62]()

---

# Page: Custom Triton Kernels

# Custom Triton Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/customization.md](docs/source/customization.md)
- [docs/source/deepspeed_integration.md](docs/source/deepspeed_integration.md)
- [docs/source/distributing_training.md](docs/source/distributing_training.md)
- [docs/source/kernels_hub.md](docs/source/kernels_hub.md)
- [examples/accelerate_configs/alst_ulysses_4gpu.yaml](examples/accelerate_configs/alst_ulysses_4gpu.yaml)
- [examples/accelerate_configs/context_parallel_2gpu.yaml](examples/accelerate_configs/context_parallel_2gpu.yaml)
- [tests/test_kernels.py](tests/test_kernels.py)
- [trl/kernels/__init__.py](trl/kernels/__init__.py)
- [trl/kernels/chunked_divergence.py](trl/kernels/chunked_divergence.py)
- [trl/kernels/chunked_logprob.py](trl/kernels/chunked_logprob.py)

</details>



## Purpose and Scope

This page documents the implementation, dispatch mechanisms, and ecosystem integration of custom Triton kernels within the `trl/kernels/` subpackage. TRL uses custom Triton kernels to optimize memory footprint and execution latency during on-policy generation, reinforcement learning updates, and distillation steps. By processing projections in chunks across the vocabulary dimension (`TOKEN_CHUNK_SIZE` and `VOCAB_CHUNK_SIZE`), these kernels avoid materializing full activation-by-vocabulary logits tensors (`[batch * seq_len, vocab_size]`), mitigating out-of-memory errors on large models and large vocabularies.

---

## 1. Module Architecture and Package Layout

The kernels subpackage is organized around modular compute primitives that integrate with PyTorch's autograd engine and `torch.compile`. 

```
trl/kernels/
├── __init__.py                # Package exports and availability flags
├── chunked_logprob.py         # Chunked log-probability projections & accumulator
├── chunked_divergence.py      # Chunked divergence (JSD, KL) between student/teacher
└── logprob_entropy.py         # Fused selective log-softmax and entropy kernel
```

Exported symbols are conditionally loaded depending on whether Triton is available on the accelerator device (`cuda` or `xpu`) [trl/kernels/__init__.py:15-27] [trl/kernels/chunked_logprob.py:45-51].

```mermaid
graph TD
    subcode["Code Entity Space"]
    Init["trl/kernels/__init__.py"]:::file
    LogProb["trl/kernels/chunked_logprob.py"]:::file
    Div["trl/kernels/chunked_divergence.py"]:::file
    Ent["trl/kernels/logprob_entropy.py"]:::file
    
    Init -->|imports| LogProb
    Init -->|imports conditionally| Ent
    Div -->|depends on| LogProb
    
    classDef file fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Architecture of `trl/kernels/` module relationships.*

Sources: [trl/kernels/__init__.py:1-26](), [trl/kernels/chunked_logprob.py:45-51](), [trl/kernels/chunked_divergence.py:1-31]()

---

## 2. Fused Selective Log-Softmax and Entropy Kernel

The `logprob_entropy.py` module defines `selective_log_softmax_and_entropy`, a fused Triton kernel that computes both target log-probabilities and token entropy in a single forward and backward pass without materializing full-vocabulary intermediate allocations [tests/test_kernels.py:32-75].

### Implementation Details

The kernel handles online maximum subtraction to maintain numerical stability in fp16, bfloat16, and fp32 across vocabulary chunks. It accepts non-contiguous tensor slices (commonly produced when TRL slices sequence logits and token IDs) [tests/test_kernels.py:64-75].

- **Inputs**: `logits` (`[batch, seq_len, vocab_size]`), `index` (target token ids), `temperature`, `row_mask` [tests/test_kernels.py:37-45].
- **Forward Pass**: Computes scaled logits, applies optional soft-capping, performs online log-sum-exp reduction, gathers target log-probabilities, and calculates entropy [tests/test_kernels.py:37-45].
- **Backward Pass**: Computes analytical gradients with respect to the input logits, correctly honoring `row_mask` restrictions [tests/test_kernels.py:130-138].

```mermaid
sequenceDiagram
    participant PyTorch as "PyTorch Frontend"
    participant Kernel as "selective_log_softmax_and_entropy"
    participant Triton as "Triton Compiler / Inductor"

    PyTorch->>Kernel: "logits, index, temperature, row_mask"
    Kernel->>Triton: "Launch _forward_kernel (online logsumexp)"
    Triton-->>Kernel: "Returns logprobs, entropy"
    Kernel-->>PyTorch: "Saved tensors for autograd context"
    Note over PyTorch,Triton: "Backward pass computes gradient without full logits materialization"
```
*Figure 2: Execution flow for `selective_log_softmax_and_entropy`.*

Sources: [tests/test_kernels.py:32-139](), [trl/kernels/__init__.py:15-26]()

---

## 3. Chunked Log-Probability Projections

The `chunked_logprob.py` module implements `ChunkedLogProbFunction`, allowing model hidden states to be projected against vocabulary weight slices without expanding the full activation matrix [trl/kernels/chunked_logprob.py:32-38].

### Key Components

- **`TOKEN_CHUNK_SIZE`**: Defaults to `4096` tokens per projection tile [trl/kernels/chunked_logprob.py:32].
- **`_addmm_fp32(acc, a, b)`**: Performs `acc += a @ b` in `fp32` accumulator precision, even when inputs `a` and `b` are `bf16` or `fp16` [trl/kernels/chunked_logprob.py:53-64]. This prevents precision drift and entropy degradation during long training runs [trl/kernels/chunked_logprob.py:53-64].
- **`_transform`**: Applies scaling, soft-capping (via stable implementations of `tanh`), and inverse temperature [trl/kernels/chunked_logprob.py:91-102].

```table
| Function / Constant | Entity Type | Role & Description |
| :--- | :--- | :--- |
| `TOKEN_CHUNK_SIZE = 4096` | Constant | Number of tokens processed per projection tile. |
| `_addmm_fp32()` | Utility | Accumulates matrix multiplication results in `fp32` to prevent quantization drift. |
| `_transform()` | JIT Function | Applies logit scaling, soft-capping, and temperature scaling inside Triton blocks. |
| `ChunkedLogProbFunction` | Autograd Function | Custom autograd function orchestrating forward/backward chunked log-prob calculations. |
```

Sources: [trl/kernels/chunked_logprob.py:32-102]()

---

## 4. Chunked Divergence Kernels

The `chunked_divergence.py` module provides primitives for calculating generalized Jensen-Shannon Divergence (JSD) and Kullback-Leibler (KL) divergence between a student model and a teacher/reference model when neither model's full vocabulary logits can fit in memory simultaneously [trl/kernels/chunked_divergence.py:33-36].

### Key Functions

- **`_logit_gap(zs, zt, s_ref, t_ref)`**: Compensated subtraction using Kahan-like error tracking to preserve small student-teacher differences and independent logit shifts [trl/kernels/chunked_divergence.py:39-45].
- **`_log_student_mixture(ratio, log_beta, log1m_beta)`**: Computes $\log(p_s / m)$ without catastrophic cancellation from subtracting nearly equal log-probabilities [trl/kernels/chunked_divergence.py:58-67].
- **`_stats_kernel` & `_ratio_kernel`**: Triton JIT programs that iterate over vocabulary chunks of size `VOCAB_CHUNK_SIZE = 32768` to accumulate online normalization statistics for student and teacher models [trl/kernels/chunked_divergence.py:35-177].

Sources: [trl/kernels/chunked_divergence.py:33-177]()

---

## 5. Kernels Hub Integration

TRL integrates with the Hugging Face `kernels` library, enabling optimized compute kernels to be pulled directly from the Hub (`kernels-community`) at runtime without local compilation [docs/source/kernels_hub.md:1-16].

### Usage in TRL Training Scripts and CLI

Users can substitute attention and operational backends by specifying Hub repository identifiers in model loading configurations or training arguments [docs/source/kernels_hub.md:18-44]:

```python
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained(
    "your-model-name",
    attn_implementation="kernels-community/flash-attn2"
)
```

Or via the TRL CLI:

```bash
trl sft --model_name_or_path Qwen/Qwen2.5-0.5B --attn_implementation kernels-community/flash-attn2
```

### Version Pinning

Because kernel repositories on the Hub are versioned as branches (`v1`, `v2`, `v3`), users can pin specific builds using the `@` revision syntax to ensure reproducibility across runs [docs/source/kernels_hub.md:49-62]:

```python
model = AutoModelForCausalLM.from_pretrained(
    "your-model-name",
    attn_implementation="kernels-community/flash-attn2@v2",
)
```

Sources: [docs/source/kernels_hub.md:1-90]()

---

## Sources

- [tests/test_kernels.py]()
- [trl/kernels/__init__.py]()
- [trl/kernels/chunked_logprob.py]()
- [trl/kernels/chunked_divergence.py]()
- [docs/source/kernels_hub.md]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/clis.md](docs/source/clis.md)
- [trl/cli/__init__.py](trl/cli/__init__.py)
- [trl/cli/accelerate_config.py](trl/cli/accelerate_config.py)
- [trl/cli/accelerate_launcher.py](trl/cli/accelerate_launcher.py)
- [trl/cli/commands/__init__.py](trl/cli/commands/__init__.py)
- [trl/cli/commands/base.py](trl/cli/commands/base.py)
- [trl/cli/commands/env.py](trl/cli/commands/env.py)
- [trl/cli/commands/training.py](trl/cli/commands/training.py)
- [trl/cli/commands/vllm_serve.py](trl/cli/commands/vllm_serve.py)
- [trl/cli/main.py](trl/cli/main.py)

</details>



The TRL Command Line Interface (CLI) provides a streamlined entry point for fine-tuning large language models using supervised learning, preference optimization, and reinforcement learning techniques without requiring custom python driver scripts [docs/source/clis.md:1-3](). The CLI abstracts model loading, data collation, distributed infrastructure configuration via Hugging Face Accelerate, and hyperparameter parsing through YAML configuration files [docs/source/clis.md:1-3, 91-92, 190-192]().

For detailed breakdowns of per-algorithm arguments, configuration merging, and script internals, see [CLI Training Commands](#10.1). For details on agent integration and discoverable training capabilities, see [Agent Skills System](#10.2).

## CLI Command Registry and Architecture

The CLI entrypoint is managed by `trl/cli/main.py`, which initializes the root parser and delegates execution to individual `Command` implementations defined in `trl/cli/commands/` [trl/cli/main.py:22-47](). Subcommands include training routines (`sft`, `dpo`, `grpo`, `kto`, `rloo`, `reward`, `distillation`), utility wrappers (`env`, `vllm-serve`), and accelerate-backed launchers [docs/source/clis.md:5-22](), [trl/cli/commands/__init__.py:21-33]().

```mermaid
graph TB
    subgraph "CLI Entrypoint"
        Main["trl/cli/main.py::main()"]
    end

    subgraph "Command Registry trl/cli/commands/"
        BaseCmd["Command (trl/cli/commands/base.py)"]
        TrainCmd["TrainingCommand\n(trl/cli/commands/training.py)"]
        EnvCmd["EnvCommand\n(trl/cli/commands/env.py)"]
        VllmCmd["VllmServeCommand\n(trl/cli/commands/vllm_serve.py)"]
    end

    subgraph "Execution Layer"
        Launcher["trl/cli/accelerate_launcher.py\nlaunch_training_script()"]
        Scripts["trl/scripts/*.py"]
    end

    Main --> BaseCmd
    BaseCmd --> TrainCmd
    BaseCmd --> EnvCmd
    BaseCmd --> VllmCmd
    TrainCmd --> Launcher
    Launcher --> Scripts
```

| Command | Backing Script / Module | Associated Trainer / Action | Purpose |
|---------|-------------------------|-----------------------------|---------|
| `trl sft` | `trl/scripts/sft.py` | `SFTTrainer` | Supervised fine-tuning on text or conversational data [docs/source/clis.md:17]() |
| `trl dpo` | `trl/scripts/dpo.py` | `DPOTrainer` | Direct Preference Optimization with preference pairs [docs/source/clis.md:12]() |
| `trl grpo` | `trl/scripts/grpo.py` | `GRPOTrainer` | Group Relative Policy Optimization for online RL [docs/source/clis.md:13]() |
| `trl kto` | `trl/scripts/kto.py` | `KTOTrainer` | Kahneman-Tversky Optimization with unpaired preferences [docs/source/clis.md:14]() |
| `trl rloo` | `trl/scripts/rloo.py` | `RLOOTrainer` | REINFORCE Leave-One-Out online RL [docs/source/clis.md:16]() |
| `trl reward` | `trl/scripts/reward.py` | `RewardTrainer` | Train outcome-supervised reward models [docs/source/clis.md:15]() |
| `trl distillation` | `trl/scripts/distillation.py` | `DistillationTrainer` | On-policy knowledge distillation [docs/source/clis.md:11]() |
| `trl vllm-serve` | `trl/scripts/vllm_serve.py` | — | Start a vLLM server for generation acceleration [docs/source/clis.md:22]() |
| `trl env` | `trl/scripts/env.py` | — | Print environment and dependency info for bug reports [docs/source/clis.md:21]() |

Sources: [trl/cli/main.py:22-47](), [trl/cli/commands/__init__.py:21-33](), [docs/source/clis.md:5-22]()

## Accelerate and Launch Configuration

Training commands automatically wrap execution inside Hugging Face Accelerate using `TrainingCommand.run()` and `launch_training_script()` [trl/cli/commands/training.py:51-72](), [trl/cli/accelerate_launcher.py:22-47](). This allows users to pass standard Accelerate arguments (such as `--num_processes`, `--mixed_precision`, or multi-node parameters) directly to the `trl` invocation [docs/source/clis.md:190-194]().

Additionally, TRL supports resolving pre-defined accelerate configurations or custom YAML paths via the `--accelerate_config` flag [trl/accelerate_config.py:19-47]().

```bash
trl sft \
  --model_name_or_path Qwen/Qwen2.5-0.5B \
  --dataset_name stanfordnlp/imdb \
  --num_processes 4 \
  --accelerate_config multi_gpu
```

Sources: [trl/cli/commands/training.py:51-72](), [trl/cli/accelerate_launcher.py:22-47](), [trl/accelerate_config.py:19-47](), [docs/source/clis.md:190-204]()

## Argument Parsing and Configuration System

TRL training scripts rely on `TrlParser` to parse arguments across multiple sources: command-line flags, YAML configuration files passed via `--config`, and environment variables [docs/source/clis.md:89-106](). Arguments are structured into typed dataclass bundles representing script options, model configurations, and trainer hyperparameters [docs/source/clis.md:89-106]().

```mermaid
graph LR
    subgraph "Input Sources"
        CLI["Command Line Arguments"]
        YAML["YAML Config (--config)"]
    end

    subgraph "Parsing Engine"
        Parser["TrlParser\nparse_args_and_config()"]
    end

    subgraph "Dataclass Bundles"
        ScriptArgs["ScriptArguments\n(dataset, formatting)"]
        TrainerConfig["TrainingArguments / *Config\n(learning_rate, batch_size)"]
        ModelConfig["ModelConfig\n(model_name_or_path, dtype)"]
        DatasetMix["DatasetMixtureConfig\n(mixture lists, streaming)"]
    end

    CLI --> Parser
    YAML --> Parser
    Parser --> ScriptArgs
    Parser --> TrainerConfig
    Parser --> ModelConfig
    Parser --> DatasetMix
```

Sources: [trl/cli/commands/training.py:51-64](), [docs/source/clis.md:89-106]()

## Related Child Documentation

- For deep dives into specific subcommand parameters, script implementation under `trl/scripts/`, dataset mixture configs, and YAML schemas, see [CLI Training Commands](#10.1).
- For details on how AI agents discover and invoke CLI tools via `.agents/` and `SKILL.md`, see [Agent Skills System](#10.2).

Sources: [docs/source/clis.md:1-22]()

---

# Page: CLI Training Commands

# CLI Training Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/script_utils.md](docs/source/script_utils.md)
- [examples/sdft_privileged_context/sdft_privileged_context.py](examples/sdft_privileged_context/sdft_privileged_context.py)
- [scripts/generate_tiny_models/_common.py](scripts/generate_tiny_models/_common.py)
- [tests/invariant/README.md](tests/invariant/README.md)
- [tests/invariant/__init__.py](tests/invariant/__init__.py)
- [tests/invariant/references/dpo.json](tests/invariant/references/dpo.json)
- [tests/invariant/references/sft.json](tests/invariant/references/sft.json)
- [tests/invariant/references/sft_fa2.json](tests/invariant/references/sft_fa2.json)
- [tests/invariant/test_invariant.py](tests/invariant/test_invariant.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [trl/experimental/harbor/_env.py](trl/experimental/harbor/_env.py)
- [trl/experimental/harbor/_spec.py](trl/experimental/harbor/_spec.py)
- [trl/scripts/_hf_argparser.py](trl/scripts/_hf_argparser.py)
- [trl/scripts/distillation.py](trl/scripts/distillation.py)
- [trl/scripts/dpo.py](trl/scripts/dpo.py)
- [trl/scripts/grpo.py](trl/scripts/grpo.py)
- [trl/scripts/kto.py](trl/scripts/kto.py)
- [trl/scripts/reward.py](trl/scripts/reward.py)
- [trl/scripts/rloo.py](trl/scripts/rloo.py)
- [trl/scripts/sft.py](trl/scripts/sft.py)
- [trl/scripts/utils.py](trl/scripts/utils.py)
- [trl/trainer/distillation_config.py](trl/trainer/distillation_config.py)

</details>



The TRL library provides a robust Command Line Interface (CLI) and a collection of per-algorithm execution scripts located in `trl/scripts/` [trl/cli/commands/training.py:55-55](). These components streamline fine-tuning and alignment of foundation models (SFT, DPO, GRPO, KTO, RLOO, Reward Modeling, and Distillation) by abstracting boilerplate infrastructure code, dataset loading, and argument parsing.

---

## Per-Algorithm CLI Entrypoints in `trl/scripts/`

Each training algorithm in TRL exposes a standalone executable script within the `trl/scripts/` directory [trl/cli/commands/training.py:55-55](). Every script defines two primary functions:
1. `make_parser(subparsers, prog)`: Constructs and configures a `TrlParser` instance with the algorithm-specific dataclass types [trl/scripts/sft.py:131-139]().
2. `main(script_args, training_args, model_args, dataset_args)`: Coordinates dataset loading, trainer initialization, model training, and artifact publishing [trl/scripts/sft.py:66-130]().

The table below outlines the core per-algorithm scripts and their corresponding training configurations:

| Algorithm | Script Path | Trainer Class | Key Config Dataclass |
| :--- | :--- | :--- | :--- |
| **SFT** | `trl/scripts/sft.py` [trl/scripts/sft.py:1-145]() | `SFTTrainer` [trl/scripts/sft.py:72-72]() | `SFTConfig` [trl/scripts/sft.py:132-132]() |
| **DPO** | `trl/scripts/dpo.py` [trl/scripts/dpo.py:1-151]() | `DPOTrainer` [trl/scripts/dpo.py:70-70]() | `DPOConfig` [trl/scripts/dpo.py:138-138]() |
| **GRPO** | `trl/scripts/grpo.py` [trl/scripts/grpo.py:1-182]() | `GRPOTrainer` [trl/scripts/grpo.py:74-74]() | `GRPOConfig` [trl/scripts/grpo.py:169-169]() |
| **KTO** | `trl/scripts/kto.py` [trl/scripts/kto.py:1-148]() | `KTOTrainer` [trl/scripts/kto.py:75-75]() | `KTOConfig` [trl/scripts/kto.py:135-135]() |
| **RLOO** | `trl/scripts/rloo.py` [trl/scripts/rloo.py:1-182]() | `RLOOTrainer` [trl/scripts/rloo.py:74-74]() | `RLOOConfig` [trl/scripts/rloo.py:169-169]() |
| **Reward** | `trl/scripts/reward.py` [trl/scripts/reward.py:1-108]() | `RewardTrainer` [trl/scripts/reward.py:33-33]() | `RewardConfig` [trl/scripts/reward.py:93-93]() |
| **Distillation** | `trl/scripts/distillation.py` [trl/scripts/distillation.py:1-157]() | `DistillationTrainer` [trl/scripts/distillation.py:60-60]() | `DistillationConfig` [trl/scripts/distillation.py:142-142]() |

### Natural Language to Code Entity Mapping: CLI Execution Flow

The following diagram bridges the natural language command space with the underlying TRL code entities during execution:

**Diagram: CLI Execution and Parsing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["trl sft --model_name_or_path Qwen/Qwen2-0.5B --config config.yaml"]
    end

    subgraph "Code Entity Space"
        B["trl.cli.main.main"]
        C["trl.cli.commands.training.TrainingCommand"]
        D["trl.scripts.sft.make_parser"]
        E["trl.scripts.utils.TrlParser"]
        F["trl.scripts.sft.main"]
        G["trl.trainer.sft_trainer.SFTTrainer"]
    end

    A --> B
    B --> C
    C -- "calls" --> D
    D -- "instantiates" --> E
    E -- "parses YAML + CLI" --> F
    F -- "initializes & trains" --> G
```
**Sources:** [trl/cli/commands/training.py:51-72](), [trl/scripts/sft.py:131-145]()

---

## `TrlParser` and Argument Merging

The `TrlParser` class (implemented in `trl/scripts/_hf_argparser.py` and exposed via `trl/scripts/utils.py`) extends Hugging Face's `HfArgumentParser` to merge configuration sources [trl/scripts/utils.py:29-29](). 

### Configuration Priority Layers
`TrlParser` resolves arguments across three hierarchical tiers, where higher tiers override lower ones:
1. **Hardcoded Dataclass Defaults**: Initialized in dataclasses like `ScriptArguments`, `ModelConfig`, and algorithm-specific configs [trl/scripts/utils.py:81-163]().
2. **YAML Configuration File**: Loaded via the `--config <path>` argument [tests/test_cli_utils.py:100-104](). The parser extracts key-value pairs from the YAML mapping and populates matching dataclass fields.
3. **Command Line Overrides**: Explicit arguments supplied directly in the terminal invocation [tests/test_cli_utils.py:120-125]().

### Environment Variable Injection (`env` block)
When parsing a YAML file via `parse_args_and_config()`, `TrlParser` inspects the top-level `env` mapping [tests/test_cli_utils.py:95-111](). If present, it sets corresponding environment variables (e.g., configuring `WANDB_PROJECT` or distributed flags) before returning the parsed dataclasses [tests/test_cli_utils.py:108-110](). If `env` is not a valid dictionary, a `ValueError` is raised [tests/test_cli_utils.py:134-143]().

**Sources:** [trl/scripts/utils.py:29-30](), [tests/test_cli_utils.py:50-165]()

---

## `ScriptArguments` and `DatasetMixtureConfig`

All TRL training scripts rely on shared configuration dataclasses defined in `trl/scripts/utils.py` [trl/scripts/utils.py:39-163]().

### `ScriptArguments`
`ScriptArguments` defines parameters common across alignment and fine-tuning scripts [trl/scripts/utils.py:146-163](). Key attributes include:
- `dataset_name` (`str | None`): Path or Hub name of the dataset [trl/scripts/utils.py:151-152]().
- `dataset_config` (`str | None`): Configuration name corresponding to the `name` argument in `datasets.load_dataset` [trl/scripts/utils.py:153-155]().
- `dataset_train_split` (`str`, default `"train"`): Split used for training [trl/scripts/utils.py:156-157]().
- `dataset_test_split` (`str`, default `"test"`): Split used for evaluation [trl/scripts/utils.py:158-159]().
- `dataset_streaming` (`bool`, default `False`): Enables streaming mode for large datasets [trl/scripts/utils.py:160-162]().
- `ignore_bias_buffers` (`bool`, default `False`): Handles distributed training hacks for boolean bias buffers [trl/scripts/dpo.py:110-116]().

### `DatasetMixtureConfig` and `DatasetConfig`
For multi-source data integration, `DatasetMixtureConfig` allows defining complex dataset mixtures via YAML or CLI [trl/scripts/utils.py:81-120](). 
- `datasets` (`list[DatasetConfig]`): A list of individual `DatasetConfig` specifications [trl/scripts/utils.py:121-124](). Each `DatasetConfig` accepts `path`, `name`, `data_dir`, `data_files`, `split`, `columns`, and `fraction` (for normalized proportional sampling) [trl/scripts/utils.py:40-78]().
- `streaming` (`bool`, default `False`): Global streaming toggle [trl/scripts/utils.py:125-128]().
- `test_split_size` (`float | None`): Automatically splits loaded datasets using `datasets.train_test_split` [trl/scripts/utils.py:129-135]().

During post-initialization (`__post_init__`), any dictionary representations of datasets passed via CLI or config are automatically coerced into `DatasetConfig` instances [trl/scripts/utils.py:137-143]().

**Sources:** [trl/scripts/utils.py:39-163]()

---

## YAML Configuration File Support

YAML configuration files allow complex training jobs to be defined declaratively without lengthy terminal strings. 

### Example YAML Configuration (`config.yaml`)
```yaml
model_name_or_path: "Qwen/Qwen2.5-0.5B-Instruct"
dataset_name: "trl-lib/Capybara"
learning_rate: 2.0e-5
per_device_train_batch_size: 2
gradient_accumulation_steps: 8
packing: true
output_dir: "Qwen2.5-0.5B-SFT"
env:
  WANDB_PROJECT: "trl-sft-runs"
```

### Execution with Overrides
To execute a script using a YAML configuration while overriding specific hyperparameters (such as learning rate), invoke the CLI as follows:
```bash
trl sft --config config.yaml --learning_rate 3.0e-5
```
In this execution flow, `TrlParser` loads `config.yaml`, injects `WANDB_PROJECT` into the environment, populates the dataclasses, and then applies the explicit `--learning_rate 3.0e-5` terminal override [tests/test_cli_utils.py:120-125]().

### Natural Language to Code Entity Mapping: Dataset Loading Pipeline

The following diagram illustrates how dataset inputs (either via `dataset_name` or `DatasetMixtureConfig`) are parsed and loaded into trainer-ready datasets:

**Diagram: Dataset Loading Data Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        A["ScriptArguments.dataset_name"]
        B["DatasetMixtureConfig.datasets"]
    end

    subgraph "TRL Script Space"
        C["trl.scripts.utils.get_dataset"]
        D["datasets.load_dataset"]
    end

    subgraph "Trainer Space"
        E["SFTTrainer / GRPOTrainer / DPOTrainer"]
    end

    A -- "single dataset" --> D
    B -- "mixture definition" --> C
    C --> D
    D -- "Dataset / DatasetDict" --> E
```
**Sources:** [trl/scripts/sft.py:86-110](), [trl/scripts/utils.py:81-144]()

**Sources:** [trl/scripts/utils.py:81-144](), [tests/test_cli_utils.py:95-125]()

---

# Page: Agent Skills System

# Agent Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/update-paper-index/SKILL.md](.agents/skills/update-paper-index/SKILL.md)
- [.ai/AGENTS.md](.ai/AGENTS.md)
- [.cursor/BUGBOT.md](.cursor/BUGBOT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/pr_template_check.yml](.github/workflows/pr_template_check.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docker/trl-dev/Dockerfile](docker/trl-dev/Dockerfile)
- [docker/trl/Dockerfile](docker/trl/Dockerfile)
- [examples/grpo_qlora/grpo_qlora.ipynb](examples/grpo_qlora/grpo_qlora.ipynb)
- [examples/sft_tool_calling/sft_tool_calling.ipynb](examples/sft_tool_calling/sft_tool_calling.ipynb)
- [skills/trl-training/SKILL.md](skills/trl-training/SKILL.md)

</details>



The Agent Skills system in TRL provides a mechanism for AI coding agents (such as Claude or other LLM assistants) to discover, sync, and utilize specialized instructions and configuration patterns (`SKILL.md`) that enable them to interact with the TRL library and execute the `trl` CLI effectively [skills/trl-training/SKILL.md:1-8](). This page documents the layout of the `skills/` and `.agents/` directories, `SKILL.md` discovery, workspace syncing via the `Makefile`, and how agents leverage these resources for training tasks.

---

## Architecture and Directory Layout (`skills/` and `.agents/`)

TRL organizes agent-specific capabilities into tracked source directories and transient local environment symlinks:

*   **`skills/`**: Contains core maintained skill packages (such as `trl-training`) with their respective `SKILL.md` definitions [skills/trl-training/SKILL.md:1-8]().
*   **`.agents/`**: Serves as the repository's internal repository for agent assets and community skill templates.
*   **`.claude/`**: Local configuration directory created during developer workflows to bridge Claude Code environments with TRL's skill repository [Makefile:19-23]().

The relationship between natural language agent workflows and underlying code entities is illustrated below.

### Diagram 1: Skill Repository & Environment Syncing Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentEnvironment" / "ClaudeCode"]
        B["DeveloperWorkspace" / "LocalSetup"]
    end

    subgraph "CodeEntitySpace"
        C["skills/trl-training/SKILL.md"]
        D["Makefile:claude"]
        E[".agents/skills/"]
        F[".claude/skills/"]
    end

    A -->|"Reads Instructions"| C
    B -->|"Executes Target"| D
    D -->|"Creates Symlink"| F
    E -.->|"Source Directory"| F
```
**Sources:** [Makefile:19-23](), [skills/trl-training/SKILL.md:1-8]()

---

## `SKILL.md` Discovery and Structure

Every skill package in TRL is anchored by a `SKILL.md` file [skills/trl-training/SKILL.md:1-8](). These files use YAML frontmatter for metadata discovery followed by Markdown instructions tailored for AI agents [skills/trl-training/SKILL.md:1-8]().

### Frontmatter Specification
The primary built-in skill (`trl-training`) defines its capability profile as follows:
*   **`name`**: `trl-training` [skills/trl-training/SKILL.md:2]()
*   **`description`**: Post-train LLMs with TRL (SFT, DPO, GRPO, KTO, and reward-model training) [skills/trl-training/SKILL.md:3]()
*   **`license`**: `Apache-2.0` [skills/trl-training/SKILL.md:4]()
*   **`metadata`**: Author (`huggingface`) and documentation URL (`https://huggingface.co/docs/trl`) [skills/trl-training/SKILL.md:5-8]()

### Content Guidelines for Agents
The body of `SKILL.md` instructs agents on core architectural pairings, mapping each training algorithm to its corresponding `*Trainer` and `*Config` classes (e.g., `SFTTrainer` with `SFTConfig`, `DPOTrainer` with `DPOConfig`, and `GRPOTrainer` with `GRPOConfig`) [skills/trl-training/SKILL.md:12-24](). It also outlines conversational dataset formats (`{"messages": [...]}` or `{"prompt": [...], "completion": [...]}`) and parameter best practices (such as `model_init_kwargs`, `packing=True`, and `padding_free=True`) [skills/trl-training/SKILL.md:37-53]().

**Sources:** [skills/trl-training/SKILL.md:1-77]()

---

## Syncing and Workspace Management

To make skills available to local coding agents without manual file copying, TRL provides automation targets in the root `Makefile` [Makefile:19-28]().

*   **`make claude`**: Prepares the `.claude` directory, clears any existing `.claude/skills` symlinks, and establishes a symbolic link pointing to `.agents/skills` [Makefile:19-23]().
*   **`make clean-ai`**: Safely removes local AI agent symlinks and transient directories (`.claude/skills`, `.agents/skills/local-*`) [Makefile:26-28]().
*   **`.gitignore`**: Automatically excludes generated artifacts like `/.claude/skills` and `/.agents/skills/local-*/` from version control [.gitignore:146-147]().

**Sources:** [Makefile:19-28](), [.gitignore:146-147]()

---

## Agent Usage of the TRL CLI

Agents utilize the instructions provided in `SKILL.md` to construct and execute commands via the TRL Command Line Interface [skills/trl-training/SKILL.md:75-77](). Because CLI flags directly mirror configuration dataclass fields, agents can translate Python trainer arguments into shell commands or YAML configuration files [skills/trl-training/SKILL.md:75-77]().

The bridge between agent command invocation and TRL's execution entrypoints is modeled below.

### Diagram 2: CLI Command Execution & Agent Guidance Space
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["AgentPrompt" / "TrainLLMCommand"]
    end

    subgraph "CodeEntitySpace"
        B["skills/trl-training/SKILL.md"]
        C["trl/cli/commands/"]
        D["SFTConfig" / "GRPOConfig"]
        E["trl sft" / "trl grpo"]
    end

    A -->|"Consults"| B
    B -->|"Instructs Usage"| E
    E -->|"Parses Arguments"| D
    D -->|"Configures"| C
```
**Sources:** [skills/trl-training/SKILL.md:75-77]()

### Supported CLI Workflows
Agents rely on the skill documentation to correctly invoke workflows such as:
1.  **Supervised Fine-Tuning**:
    ```bash
    trl sft --model_name_or_path Qwen/Qwen2.5-0.5B --dataset_name trl-lib/Capybara
    ```
    [skills/trl-training/SKILL.md:75-77]()
2.  **Configuration File Integration**: Passing complex nested parameters via YAML files using `--config` flags [skills/trl-training/SKILL.md:75-77]().
3.  **Distributed Launching**: Integrating with Hugging Face `accelerate` presets (e.g., `--accelerate_config zero3`) [skills/trl-training/SKILL.md:75-77]().

**Sources:** [skills/trl-training/SKILL.md:75-77]()

---

# Page: Dependencies and Compatibility

# Dependencies and Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/vllm_integration.md](docs/source/vllm_integration.md)
- [pyproject.toml](pyproject.toml)
- [tests/testing_utils.py](tests/testing_utils.py)
- [trl/_compat.py](trl/_compat.py)
- [trl/import_utils.py](trl/import_utils.py)

</details>



This document describes TRL's dependency management system, including mandatory core requirements, Python version specifications, optional dependency groups, and the runtime compatibility patching system. 

For detailed information on optional feature flags, import guards, and `pyproject.toml` extras, see [Optional Dependencies and Feature Flags](#11.1). For details on version compatibility shims, module lazy loading, and ecosystem integrations, see [Compatibility Patches and Ecosystem Integration](#11.2).

## Dependency Architecture Overview

TRL employs a tiered dependency architecture consisting of a lightweight set of mandatory core packages, a collection of runtime feature availability checkers, and a set of compatibility patches applied at import time to resolve third-party version discrepancies.

```mermaid
graph TB
    subgraph "TRL Library"
        Core["Core TRL Trainers<br/>SFT, DPO, GRPO, RLOO"]
        ImportUtils["trl/import_utils.py<br/>Package Detection"]
        Compat["trl/_compat.py<br/>Compatibility Patches"]
    end
    
    subgraph "Mandatory Dependencies"
        Transformers["transformers>=4.56.2"]
        Torch["torch>=2.6.0"]
        Accelerate["accelerate>=1.11.0"]
        Datasets["datasets>=4.7.0"]
    end
    
    subgraph "Optional Ecosystem Extensions"
        VLLM["vllm>=0.22.0,<0.33.0"]
        DeepSpeed["deepspeed>=0.18.6"]
        PEFT["peft>=0.17.0"]
        Liger["liger-kernel>=0.8.2"]
    end
    
    Core --> Transformers
    Core --> Torch
    Core --> Accelerate
    Core --> Datasets
    
    Core --> ImportUtils
    ImportUtils -.checks.-> VLLM
    ImportUtils -.checks.-> DeepSpeed
    ImportUtils -.checks.-> PEFT
    ImportUtils -.checks.-> Liger
    
    Core --> Compat
    Compat -.patches.-> Transformers
    Compat -.patches.-> PEFT
    Compat -.patches.-> VLLM
```

**Sources:** [pyproject.toml:29-43](), [trl/import_utils.py:1-136](), [trl/_compat.py:1-138]()

## Core Dependencies and Python Requirements

TRL requires Python `&gt;=3.11` as defined in [pyproject.toml:29](). The core package dependencies required for basic functionality are specified in [pyproject.toml:30-43]():

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `torch` | `>=2.6.0` | PyTorch accelerator support and FSDP2 APIs |
| `transformers` | `>=4.56.2` | Model architectures, tokenizers, and configuration base classes |
| `accelerate` | `>=1.11.0` | Distributed training management |
| `datasets` | `>=4.7.0` | Data loading and on-mixed-types JSON processing |
| `huggingface_hub` | `>=0.34.0` | Model and dataset repository utilities |
| `packaging` | `>20.0` | Version constraint parsing |
| `pandas` | `>=2.1.1` | DataFrame data manipulation |
| `pyarrow` | `>=21.0.0` | Efficient table storage |
| `pyyaml` | `>=6.0.1` | Configuration parsing |
| `psutil` | `>=5.9.4` | System resource monitoring |

**Sources:** [pyproject.toml:29-43]()

## Optional Dependencies and Feature Flags

TRL provides modular optional dependency groups via `pyproject.toml` extras, which can be installed according to the specific features required (e.g., `pip install trl[vllm,peft,deepspeed]`). 

Runtime import guards and availability checkers in `trl/import_utils.py` detect these dependencies dynamically, allowing graceful feature degradation when optional libraries are missing.

For a comprehensive catalog of optional dependency groups (`vllm`, `peft`, `deepspeed`, `liger`, `quantization`, `vlm`, `math_verify`, `harbor`, `openreward`), package version thresholds, and implementation details of import guards like `is_vllm_available()` and `is_deepspeed_available()`, see [Optional Dependencies and Feature Flags](#11.1).

**Sources:** [pyproject.toml:52-130](), [trl/import_utils.py:60-120]()

## Compatibility Patching System

Due to rapid iteration cycles across the Hugging Face ecosystem (such as `transformers`, `peft`, and `vllm`), version mismatches can occasionally occur. TRL includes an automatic compatibility patching module (`trl/_compat.py`) that executes upon import to bridge these gaps.

Key tasks handled by the compatibility layer include:
- Normalizing vLLM logging verbosity (`_patch_vllm_logging()`) [trl/_compat.py:82-88]().
- Resolving `HybridCache` import structure issues between `transformers` v5 and earlier versions of `peft` (`_patch_transformers_hybrid_cache()`) [trl/_compat.py:90-132]().

For detailed mechanics on proxy patching, `_LazyModule` structure manipulation, and third-party integrations, see [Compatibility Patches and Ecosystem Integration](#11.2).

**Sources:** [trl/_compat.py:1-138]()

---

# Page: Optional Dependencies and Feature Flags

# Optional Dependencies and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [docs/source/vllm_integration.md](docs/source/vllm_integration.md)
- [pyproject.toml](pyproject.toml)
- [tests/testing_utils.py](tests/testing_utils.py)
- [trl/_compat.py](trl/_compat.py)
- [trl/import_utils.py](trl/import_utils.py)

</details>



TRL is designed with a modular architecture that relies on a variety of optional dependencies to enable specialized features such as fast generation via vLLM, memory-efficient kernels, distributed training with DeepSpeed, and parameter-efficient fine-tuning (PEFT). This page documents the core infrastructure used to manage these dependencies, the available import guards, `pyproject.toml` installation extras, and compatibility patching mechanisms.

## Dependency Management Infrastructure

TRL utilizes a centralized utility module located at `trl/import_utils.py` for checking the availability and versions of optional packages. This allows trainers and utilities to fail gracefully or emit informative warnings when a requested feature or hardware backend is unavailable.

### Import Guards and Availability Checks

The core mechanism for checking package availability is `_is_package_available`, which inspects module specs and package metadata via `importlib.util` and `importlib.metadata` [trl/import_utils.py:29-58](). Building upon this, TRL provides specific guard functions for each optional dependency:

| Function | Target Package | Purpose |
| :--- | :--- | :--- |
| `is_vllm_available` | `vllm` | Enables high-throughput generation for online RL trainers (`GRPOTrainer`, `RLOOTrainer`, `OnlineDPOTrainer`) [trl/import_utils.py:101-115](), [docs/source/vllm_integration.md:9-14]() |
| `is_deepspeed_available` | `deepspeed` | Enables ZeRO optimization and distributed training infrastructure [trl/import_utils.py:64-65]() |
| `is_liger_kernel_available` | `liger_kernel` | Enables fused Triton kernels for memory reduction (`LIGER_KERNEL_MIN_VERSION = "0.8.2"`) [trl/import_utils.py:24](), [trl/import_utils.py:76-79]() |
| `is_peft_available` | `peft` | (Via `transformers` / test utilities) Enables LoRA and adapter management [tests/testing_utils.py:27]() |
| `is_harbor_available` | `harbor` | Enables sandbox and environment harnesses for agentic training [trl/import_utils.py:68-69]() |
| `is_math_verify_available` | `math_verify` | Required for mathematical reward verification (`accuracy_reward`) [trl/import_utils.py:81-82]() |
| `is_openreward_available` | `openreward` | Enables external reward model integrations [trl/import_utils.py:89-90]() |
| `is_unsloth_available` | `unsloth` | Enables optimized model backends [trl/import_utils.py:97-98]() |

### Version Bounds and Validation Logic

The availability checkers enforce strict version compatibility ranges where necessary. For instance, `is_vllm_available` validates that the installed `vllm` base version falls within `[0.22.0, 0.33.0)` [trl/import_utils.py:101-115](). If an unsupported version is detected, a warning is emitted recommending a compatible release [trl/import_utils.py:108-112](). Similarly, `is_liger_kernel_available` checks against `LIGER_KERNEL_MIN_VERSION` [trl/import_utils.py:76-79]().

Sources: [trl/import_utils.py:24-126](), [tests/testing_utils.py:23-45]()

---

## Installation Extras (`pyproject.toml`)

TRL defines modular installation groups in `pyproject.toml` so that users can install only the dependencies needed for their target workload [pyproject.toml:52-99]().

### Feature Set Mapping

| Extra Name | Installation Command | Key Dependencies |
| :--- | :--- | :--- |
| `deepspeed` | `pip install "trl[deepspeed]"` | `deepspeed>=0.18.6`, `transformers!=5.1.0` [pyproject.toml:53-56]() |
| `harbor` | `pip install "trl[harbor]"` | `harbor>=0.13.0` (Python >= 3.12) [pyproject.toml:57-59]() |
| `kernels` | `pip install "trl[kernels]"` | `transformers[kernels]` / `transformers[hub-kernels]` [pyproject.toml:60-63]() |
| `liger` | `pip install "trl[liger]"` | `liger-kernel>=0.8.2` [pyproject.toml:64-66]() |
| `math_verify` | `pip install "trl[math_verify]"` | `math-verify>=0.8.0` [pyproject.toml:67-69]() |
| `openreward` | `pip install "trl[openreward]"` | `openreward>=0.1.109` [pyproject.toml:70-72]() |
| `peft` | `pip install "trl[peft]"` | `peft>=0.17.0` [pyproject.toml:73-75]() |
| `quantization`| `pip install "trl[quantization]"`| `bitsandbytes>=0.45.2` [pyproject.toml:80-82]() |
| `vllm` | `pip install "trl[vllm]"` | `vllm>=0.22.0,<0.33.0`, `aiohttp>=3.13.3`, `requests` [pyproject.toml:90-94]() |
| `vlm` | `pip install "trl[vlm]"` | `Pillow`, `torchvision`, `num2words==0.5.14` [pyproject.toml:95-99]() |

### Natural Language Space to Code Entity Space: Installation and Availability Flow

The diagram below maps user installation intent to `pyproject.toml` extras and internal validation functions in `trl/import_utils.py`.

Title: "Dependency Installation and Verification Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'I want to run GRPO with vLLM generation'"]
    end

    subgraph "Configuration Space"
        PyProject["pyproject.toml:[project.optional-dependencies] vllm"]
    end

    subgraph "Code Entity Space"
        ImportUtils["trl/import_utils.py:is_vllm_available()"]
        PkgCheck["trl/import_utils.py:_is_package_available('vllm')"]
        VersionCheck["packaging.version.Version check [0.22.0, 0.33.0)"]
    end

    UserIntent -->|"pip install trl[vllm]"| PyProject
    PyProject --> PkgCheck
    PkgCheck --> ImportUtils
    ImportUtils --> VersionCheck
```
Sources: [pyproject.toml:52-99](), [trl/import_utils.py:29-115]()

---

## Compatibility Patches and Ecosystem Integration

Because TRL integrates rapidly evolving third-party libraries (such as `transformers`, `peft`, and `vllm`), version skew can introduce breaking changes. The `trl/_compat.py` module applies runtime compatibility shims [trl/_compat.py:15-21]().

### Key Compatibility Shims

1. **vLLM Logging Level (`_patch_vllm_logging`)**: Automatically sets `VLLM_LOGGING_LEVEL` environment variable to `"ERROR"` by default if `vllm` is available, minimizing log spam during initialization [trl/_compat.py:82-88]().
2. **Transformers HybridCache (`_patch_transformers_hybrid_cache`)**: Resolves class import discrepancies between `transformers>=5.0.0` and older `peft` versions (< 0.18.0) where `HybridCache` was relocated or modified. It monkey-patches `transformers.cache_utils` and the `_LazyModule` structure to inject compatibility aliases [trl/_compat.py:90-132]().

### Component Interaction: Compatibility Patching

Title: "Compatibility Patching Architecture"
```mermaid
graph LR
    subgraph "External Packages"
        Trans["transformers"]
        Peft["peft"]
        vLLM["vllm"]
    end

    subgraph "trl/_compat.py"
        PatchLog["_patch_vllm_logging()"]
        PatchCache["_patch_transformers_hybrid_cache()"]
    end

    subgraph "trl/import_utils.py"
        IsAvail["_is_package_available()"]
    end

    PatchLog -->|Checks| IsAvail
    PatchLog -->|Sets env| vLLM
    PatchCache -->|Monitors version| Peft
    PatchCache -->|Patches cache_utils| Trans
```
Sources: [trl/_compat.py:30-138]()

---

## Usage in Testing and Test Skips

Test suites leverage `tests/testing_utils.py` to conditionally skip tests when optional dependencies are missing, using pytest decorators built on top of `import_utils` [tests/testing_utils.py:37-78]().

Common decorators include `require_peft`, `require_vllm`, `require_bitsandbytes`, `require_math_latex`, and `require_harbor` [tests/testing_utils.py:48-72](). This ensures that contributor CI runs execute successfully even without full optional toolchains installed.

Sources: [tests/testing_utils.py:37-78]()

---

# Page: Compatibility Patches and Ecosystem Integration

# Compatibility Patches and Ecosystem Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/rapidfire_integration.md](docs/source/rapidfire_integration.md)
- [docs/source/unsloth_integration.md](docs/source/unsloth_integration.md)
- [docs/source/vllm_integration.md](docs/source/vllm_integration.md)
- [pyproject.toml](pyproject.toml)
- [tests/testing_utils.py](tests/testing_utils.py)
- [trl/_compat.py](trl/_compat.py)
- [trl/import_utils.py](trl/import_utils.py)
- [trl/templates/completions_dataset_card.md](trl/templates/completions_dataset_card.md)

</details>



The purpose of this page is to explain the compatibility shims, ecosystem integrations, and dependency management strategies implemented in `trl/_compat.py` and `trl/import_utils.py` [trl/_compat.py:15-21](), [trl/import_utils.py:1-136](). These mechanisms allow TRL to gracefully interact with evolving external dependencies such as `transformers`, `peft`, `vLLM`, RapidFire AI, and Unsloth without strict or brittle version pinning.

---

## 1. Patching Strategy and Version Checking

TRL centralizes runtime version inspections in `trl/_compat.py` using helper functions that evaluate whether specific packages meet required version thresholds [trl/_compat.py:30-79](). These checks wrap `importlib.metadata` via `trl/import_utils.py` to inspect packages safely without causing premature imports or side effects [trl/import_utils.py:29-57]().

### Version Comparison Functions
*   `_is_package_version_below(package_name, version_threshold)`: Returns `True` if the target package is available and its version is strictly lower than `version_threshold` [trl/_compat.py:30-53]().
*   `_is_package_version_at_least(package_name, version_threshold)`: Returns `True` if the target package is available and its version meets or exceeds `version_threshold` [trl/_compat.py:56-79]().

**Title: TRL Compatibility Decision Flow**
```mermaid
graph TD
    "INIT"["trl/_compat.py Initialization"] --> "CHECK_VLLM"["_patch_vllm_logging()"]
    "CHECK_VLLM" --> "VLLM_AVAIL"{"_is_package_available('vllm')"}
    "VLLM_AVAIL" -- "Yes" --> "SET_LOG"["os.environ['VLLM_LOGGING_LEVEL'] = 'ERROR'"]
    "VLLM_AVAIL" -- "No" --> "CHECK_PEFT"["_patch_transformers_hybrid_cache()"]
    "SET_LOG" --> "CHECK_PEFT"
    
    "CHECK_PEFT" --> "PEFT_COND"{"_is_package_version_at_least('transformers', '5.0.0') AND _is_package_version_below('peft', '0.18.0')"}
    "PEFT_COND" -- "Yes" --> "PATCH_LAZY"["Patch _LazyModule.__init__ & cache_utils.HybridCache"]
    "PEFT_COND" -- "No" --> "DONE"["Compatibility Layer Ready"]
    "PATCH_LAZY" --> "DONE"
```

**Sources:** [trl/_compat.py:30-88](), [trl/import_utils.py:29-57]()

---

## 2. Ecosystem Compatibility Patches

### vLLM Logging Management
To minimize training logs pollution in distributed environments, TRL automatically sets the `VLLM_LOGGING_LEVEL` environment variable to `ERROR` during module initialization if it has not been defined explicitly by the user [trl/_compat.py:82-88]().

### Transformers HybridCache for PEFT < 0.18.0
A breaking API change in `transformers>=5.0.0` removed `HybridCache` from `transformers.cache_utils`. Older releases of `peft` (< 0.18.0) still attempt to import this symbol, triggering an `ImportError` [trl/_compat.py:90-98](). 

TRL resolves this by applying a monkey-patch via `_patch_transformers_hybrid_cache()`:
1.  **Cache Aliasing**: Aliases `transformers.cache_utils.HybridCache = Cache` [trl/_compat.py:100-107]().
2.  **Lazy Module Injection**: Overrides `transformers.utils.import_utils._LazyModule.__init__` to inject `HybridCache` into the underlying module's `_import_structure`, `_class_to_module`, and `__all__` collections [trl/_compat.py:109-128]().

**Title: Transformers _LazyModule Patching Mechanism**
```mermaid
graph LR
    subgraph "TRL Patch Context trl/_compat.py"
        "PATCH_FN"["_patched_lazy_module_init"]
        "ORIG_INIT"["_original_lazy_module_init"]
    end

    subgraph "Transformers Entity Space transformers"
        "LAZY_MOD"["transformers.utils.import_utils._LazyModule"]
        "CACHE_UTILS"["transformers.cache_utils"]
    end

    "PATCH_FN" -- "wraps" --> "ORIG_INIT"
    "LAZY_MOD" -- "replaces __init__ with" --> "PATCH_FN"
    "PATCH_FN" -- "injects HybridCache into" --> "CACHE_UTILS"
    "PATCH_FN" -- "updates _import_structure of" --> "LAZY_MOD"
    "PATCH_FN" -- "updates _class_to_module of" --> "LAZY_MOD"
```

**Sources:** [trl/_compat.py:82-132]()

---

## 3. Third-Party Ecosystem Integrations

TRL integrates natively with several high-performance training and experimentation frameworks across the Hugging Face ecosystem.

### RapidFire AI Integration
RapidFire AI provides adaptive chunk-based scheduling that allows multiple TRL training configurations (such as distinct `SFTConfig`, `DPOConfig`, or `GRPOConfig` setups) to run concurrently on shared GPU resources [docs/source/rapidfire_integration.md:23-45](). It wraps around standard TRL trainers and PEFT configurations using helper classes like `RFSFTConfig`, `RFModelConfig`, and `RFGridSearch` to deliver 16–24× higher experimentation throughput [docs/source/rapidfire_integration.md:41-167]().

### Unsloth Integration
Unsloth provides hand-written Triton kernels and optimized backward pass logic for LLMs and vision models [docs/source/unsloth_integration.md:1-14](). By loading models through `FastLanguageModel.from_pretrained()` and `FastLanguageModel.get_peft_model()`, users can directly pass the patched model instance into TRL trainers like `SFTTrainer` [docs/source/unsloth_integration.md:25-70]().

### Kernels Hub and Triton Kernels
TRL supports optional integration with optimized custom kernels (`transformers[kernels]`) and Triton acceleration via import guards and feature flags [pyproject.toml:60-63]().

**Sources:** [docs/source/rapidfire_integration.md:1-177](), [docs/source/unsloth_integration.md:1-72](), [pyproject.toml:52-82]()

---

## 4. Optional Dependencies and Feature Flags

TRL relies on modular optional dependency extras defined in `pyproject.toml` and verified programmatically via `trl/import_utils.py` [pyproject.toml:52-100](), [trl/import_utils.py:60-120]().

| Feature Extra | Required Packages | Import Check Function | Purpose |
| :--- | :--- | :--- | :--- |
| `vllm` | `vllm>=0.22.0,<0.33.0`, `aiohttp`, `requests` | `is_vllm_available()` | Fast generation and weight synchronization for online RL [pyproject.toml:90-94](), [trl/import_utils.py:101-115]() |
| `peft` | `peft>=0.17.0` | `is_peft_available()` | LoRA, QLoRA, and parameter-efficient adapters [pyproject.toml:73-75](), [tests/testing_utils.py:27]() |
| `deepspeed` | `deepspeed>=0.18.6` | `is_deepspeed_available()` | Distributed ZeRO training [pyproject.toml:53-56](), [trl/import_utils.py:64-65]() |
| `liger` | `liger-kernel>=0.8.2` | `is_liger_kernel_available()` | Triton-accelerated fused layer operations [pyproject.toml:64-66](), [trl/import_utils.py:76-78]() |
| `harbor` | `harbor>=0.13.0` | `is_harbor_available()` | Agentic environment sandbox harnesses [pyproject.toml:57-59](), [trl/import_utils.py:68-69]() |

**Sources:** [pyproject.toml:52-100](), [trl/import_utils.py:60-120]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/post-slack/action.yml](.github/actions/post-slack/action.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sync-huggingface-skills.yml](.github/workflows/sync-huggingface-skills.yml)
- [.github/workflows/tests-experimental.yml](.github/workflows/tests-experimental.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_python_versions.yml](.github/workflows/tests_python_versions.yml)
- [.github/workflows/tests_transformers_branch.yml](.github/workflows/tests_transformers_branch.yml)

</details>



This page documents the testing framework, developer tooling, and continuous integration pipeline for the TRL library. The testing system ensures TRL maintains compatibility across Python versions (3.11-3.14), dependency configurations, and distributed training environments.

Detailed reference is split into three child pages:
- [Test Suite Organization](#12.1) — Explain test structure, conftest fixtures, testing_utils skip decorators, invariant reference tests, distributed tests, and tiny model generation scripts under `scripts/generate_tiny_models/`.
- [CI/CD Pipeline](#12.2) — Detail the GitHub Actions workflows (`tests.yml`, `tests-experimental.yml`, `tests_python_versions.yml`, `publish.yml`, etc.), Docker images, Slack notifications (`post-slack`), and release publishing.
- [Contributing and Developer Workflow](#12.3) — Document `CONTRIBUTING.md`, Makefile targets, pre-commit hooks, issue/PR templates, `AGENTS.md` conventions, and documentation authoring in `docs/source`.

---

## Testing Infrastructure Overview

The TRL test suite uses `pytest` and executes on GPU-enabled AWS instances within Docker containers. Tests validate trainer implementations, data processing pipelines, model loading utilities, and distributed training capabilities.

**Test Execution Environment**

| Component | Specification |
|---|---|
| Standard runner | `aws-g6e-4xlarge` (1 GPU) |
| Container image | `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel` |
| CUDA version | 12.8 with cuDNN 9 |
| Python versions | 3.11, 3.12, 3.13, 3.14 |
| Package manager | `uv` (fast Python package installer) |
| Test command | `make test` → `pytest` |

Tests are organized under the `tests/` directory and executed via GitHub Actions and local Makefile targets [.github/workflows/tests.yml:87-90]().

Title: Test Execution Pipeline
```mermaid
graph TD
    MakeCmd[""Makefile target: make test""] --> PytestExec[""pytest runner in .github/workflows/tests.yml""]
    PytestExec --> UVEnv[""uv virtual environment [.venv/]""]
    UVEnv --> GpuRun[""AWS G6e GPU Container""]
```
Sources: [.github/workflows/tests.yml:52-91]()

---

## CI/CD Pipeline Summary

The continuous integration pipeline automates test execution, dependency matrix validation, experimental tests, and PyPI publishing. Workflows are triggered on push, pull request, or scheduled cron jobs.

Title: CI Workflow Architecture
```mermaid
graph TB
    subgraph "Workflows [.github/workflows]"
        TestsYml[""tests.yml [tests, tests_dev, tests_min_versions]""]
        ExpYml[""tests-experimental.yml [tests_experimental]""]
        PyVerYml[""tests_python_versions.yml [python matrix]""]
        PubYml[""publish.yml [PyPI release]""]
        SyncYml[""sync-huggingface-skills.yml [skills sync]""]
    end
    
    subgraph "Actions [.github/actions]"
        SlackAction[""post-slack/action.yml""]
    end
    
    TestsYml --> SlackAction
    ExpYml --> SlackAction
    PyVerYml --> SlackAction
    PubYml --> PyPI[""PyPI Registry""]
    SyncYml --> HFSkills[""huggingface/skills""]
```
Sources: [.github/workflows/tests.yml:1-220](), [.github/workflows/tests-experimental.yml:1-92](), [.github/workflows/publish.yml:1-53](), [.github/actions/post-slack/action.yml:1-72]()

For detailed documentation on GitHub Actions workflows, concurrency limits, and Slack notifications, see [CI/CD Pipeline](#12.2).

---

## Developer Workflow and Contributing

Contributing to TRL involves setting up local development environments using `uv`, running formatting hooks via `pre-commit`, executing test suites through `make` targets, and following guidelines specified in `CONTRIBUTING.md` and `AGENTS.md`.

For full details on developer tooling, Makefile targets, and documentation authoring, see [Contributing and Developer Workflow](#12.3).

---

For more detailed information, please refer to the child pages:
- [Test Suite Organization](#12.1)
- [CI/CD Pipeline](#12.2)
- [Contributing and Developer Workflow](#12.3)

---

# Page: Test Suite Organization

# Test Suite Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_tiny_models/for_causal_lm/cohere2_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/cohere2_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/cohere_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/cohere_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/deepseek_v3_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/deepseek_v3_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/deepseek_v3_for_causal_lm_0528.py](scripts/generate_tiny_models/for_causal_lm/deepseek_v3_for_causal_lm_0528.py)
- [scripts/generate_tiny_models/for_causal_lm/falcon_mamba_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/falcon_mamba_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/gemma2_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/gemma2_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/gemma_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/gemma_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/glm4_moe_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/glm4_moe_for_causal_lm.py)
- [scripts/generate_tiny_models/for_causal_lm/gpt2_lm_head_model.py](scripts/generate_tiny_models/for_causal_lm/gpt2_lm_head_model.py)
- [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py)
- [scripts/generate_tiny_models/for_conditional_generation/qwen2_vl_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/qwen2_vl_for_conditional_generation.py)
- [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/distributed/test_distributed.py](tests/distributed/test_distributed.py)
- [tests/invariant/README.md](tests/invariant/README.md)
- [tests/invariant/__init__.py](tests/invariant/__init__.py)
- [tests/invariant/references/dpo.json](tests/invariant/references/dpo.json)
- [tests/invariant/references/sft.json](tests/invariant/references/sft.json)
- [tests/invariant/references/sft_fa2.json](tests/invariant/references/sft_fa2.json)
- [tests/invariant/test_invariant.py](tests/invariant/test_invariant.py)
- [tests/test_cli.py](tests/test_cli.py)
- [tests/testing_constants.py](tests/testing_constants.py)

</details>



The purpose of this page is to detail the structure and organization of the TRL test suite, including test directory layout, global fixtures in `tests/conftest.py`, skip decorators and hardware requirements in `tests/testing_utils.py`, invariant reference tests under `tests/invariant/`, distributed training tests under `tests/distributed/`, and tiny model generation scripts under `scripts/generate_tiny_models/`.

## Test Directory Structure

The TRL test suite mirrors the library's package layout to systematically validate trainer implementations, utility functions, data collators, and CLI commands.

```mermaid
graph TB
    subgraph "TestsRoot[\"tests/\"]"
        Conftest["conftest.py<br/>Global fixtures & load report filter"]
        TestingUtils["testing_utils.py<br/>Skip decorators & TrlTestCase"]
        TrainerTests["Trainer Tests<br/>test_sft_trainer.py<br/>test_dpo_trainer.py<br/>test_grpo_trainer.py"]
        InvariantTests["invariant/<br/>test_invariant.py<br/>references/"]
        DistributedTests["distributed/<br/>test_distributed.py"]
        CLITests["test_cli.py"]
    end

    Conftest --> TrainerTests
    TestingUtils --> TrainerTests
    TrainerTests --> InvariantTests
    TrainerTests --> DistributedTests

    style Conftest stroke-dasharray: 5 5
    style TestingUtils stroke-dasharray: 5 5
```

**Sources:** [tests/conftest.py:1-44](), [tests/distributed/test_distributed.py:1-66](), [tests/invariant/README.md:1-57]()

- **Trainer Tests**: Validate individual training algorithms (`SFTTrainer`, `DPOTrainer`, `GRPOTrainer`, `RewardTrainer`, etc.).
- **CLI Tests**: Execute command-line invocations like `trl sft` and `trl dpo` inside `TestCLI` [tests/test_cli.py:38-157]() to catch argument parsing and dispatch bugs.
- **Invariant Tests**: Run end-to-end training trajectories against committed reference snapshots to catch subtle numerical or training dynamics shifts [tests/invariant/README.md:1-40]().
- **Distributed Tests**: Launch multi-GPU, DeepSpeed, and FSDP jobs using Accelerate configs [tests/distributed/test_distributed.py:65-189]().

Sources: [tests/conftest.py:1-44](), [tests/distributed/test_distributed.py:65-189](), [tests/test_cli.py:38-157](), [tests/invariant/README.md:1-40]()

---

## Conftest Fixtures and Memory Management

Global pytest hooks and fixtures are defined in `tests/conftest.py`. They control test logging filters, traceback frame cleanup, and model revision overrides.

### Load Report Suppression
Transformers >= 5 prints a `"LOAD REPORT"` warning table when checkpoints lack tied weights such as `lm_head.weight`. Since TRL's tiny test models omit these serialized keys, `_DropLoadReport` filters out matching records from `transformers.modeling_utils`, `transformers.modeling_layers`, and `transformers.integrations.peft` [tests/conftest.py:33-44]().

### Traceback Locals Cleanup for CUDA OOM
To prevent CUDA Out-of-Memory errors during test failures and reruns, `pytest_runtest_makereport` clears exception traceback frame locals [tests/conftest.py:46-75](). When a test crashes with an OOM, local variables (including model weights and intermediate activations) remain pinned in the exception stack, blocking `gc.collect()` from releasing GPU memory [tests/conftest.py:48-55]().

```mermaid
graph TD
    TestFail["Test Fails / OOM Exception"] --> Hook["pytest_runtest_makereport()"]
    Hook --> ClearFrames["traceback.clear_frames(excinfo.tb)"]
    ClearFrames --> ClearChained["Recursively clear __context__ & __cause__"]
    ClearChained --> GC["gc.collect() + backend_empty_cache()"]
    GC --> Freed["CUDA Memory Released"]
```

**Sources:** [tests/conftest.py:46-75]()

### Model Revision Override System
The `apply_model_revisions` fixture enables pinning or testing pull request revisions of tiny models hosted on the Hugging Face Hub [tests/conftest.py:98-156](). It dynamically patches `from_pretrained` methods across `AutoConfig`, `AutoModelForCausalLM`, `AutoTokenizer`, and `PreTrainedModel` classes when a model ID is registered in `MODEL_REVISIONS` [tests/conftest.py:93-156]().

Sources: [tests/conftest.py:33-156]()

---

## Testing Utilities and Skip Decorators

Testing helpers and hardware/dependency guard decorators reside in `tests/testing_utils.py`. They ensure tests gracefully skip when optional dependencies or multi-accelerator environments are unavailable.

- **`TrlTestCase`**: Base test class providing temporary directory management [tests/distributed/test_distributed.py:66]() and cleanup utilities [tests/test_cli.py:38]().
- **`require_torch_multi_accelerator`**: Decorator that skips distributed tests unless multiple GPUs or XPU devices are detected [tests/distributed/test_distributed.py:65]().
- **Skip Decorators**: Specialized decorators such as `require_peft`, `require_liger_kernel`, and `require_vision` check feature flags before test execution.

```mermaid
graph LR
    TestFunc["Test Function"] --> Decorator["@require_torch_multi_accelerator"]
    Decorator --> CheckEnv["Check torch.cuda.device_count() >= 2"]
    CheckEnv -- "Pass" --> Execute["Run Test"]
    CheckEnv -- "Fail" --> Skip["pytest.skip()"]
```

**Sources:** [tests/distributed/test_distributed.py:65-66]()

Sources: [tests/distributed/test_distributed.py:65-66]()

---

## Invariant Reference Tests

Invariant reference tests under `tests/invariant/test_invariant.py` catch silent training bugs that do not trigger assertion failures in unit tests but alter training trajectories [tests/invariant/README.md:1-5]().

### Equivalence Classes and Trajectories
Configs are grouped into equivalence classes where alternative setups (such as gradient accumulation configurations or flash-attention implementations) must produce identical training trajectories [tests/invariant/README.md:5-8](). Each class maintains a canonical reference snapshot in JSON format under `tests/invariant/references/` [tests/invariant/README.md:26-36]().

```mermaid
graph TB
    CLI["trl sft / trl dpo CLI"] --> Output["trainer_state.json"]
    Output --> Harness["test_invariant.py Trajectory Parser"]
    Harness --> Compare["compare_scalars() with abs tolerance & zero-mean residual"]
    Compare --> Match{"Matches Reference?"}
    Match -- "Yes" --> Pass["Test Passes"]
    Match -- "No" --> Fail["AssertionError: Trajectory Drift Detected"]
```

**Sources:** [tests/invariant/test_invariant.py:106-174](), [tests/invariant/README.md:11-41]()

- **`CorrectnessConfig`**: Defines hyperparameters, model revisions, and CLI arguments [tests/invariant/test_invariant.py:93-104]().
- **`run()`**: Shells out via `subprocess.run` to invoke the `trl` CLI, parses `trainer_state.json`, and extracts step-wise losses and gradient norms [tests/invariant/test_invariant.py:106-135]().
- **`compare_scalars()`**: Evaluates absolute point-wise tolerance alongside zero-mean residual checks to detect systematic multi-step drifts [tests/invariant/test_invariant.py:151-174]().

Sources: [tests/invariant/test_invariant.py:93-174](), [tests/invariant/README.md:1-57]()

---

## Distributed Tests

Multi-GPU and sharded training configurations are validated in `tests/distributed/test_distributed.py` [tests/distributed/test_distributed.py:65-189]().

- **Test Execution Pattern**: Tests invoke `accelerate launch` with specific configuration yaml files (such as `ddp`, `zero2`, `zero3`, or `fsdp2`) [tests/distributed/test_distributed.py:67-189]().
- **Async Checkpoint Validation**: `test_async_checkpoint_saved_in_compute_dtype` verifies that FSDP model checkpoints correctly serialize state dictionaries in the target compute dtype (`bf16`) while maintaining master weights [tests/distributed/test_distributed.py:67-100]().
- **SFT Distributed Runs**: Parametrized tests like `test_sft` and `test_sft_nll_loss` execute `trl/scripts/sft.py` across different distributed backends [tests/distributed/test_distributed.py:122-189]().

```mermaid
graph TD
    TestDist["TestDistributed methods"] --> AccLaunch["accelerate launch --config_file fsdp2.yaml"]
    AccLaunch --> Script["trl/scripts/sft.py or experimental test"]
    Script --> Train["Distributed Training Loop"]
    Train --> Checkpoint["Save Checkpoint & SafeTensors"]
    Checkpoint --> Assert["Verify bf16 dtypes and model loadability"]
```

**Sources:** [tests/distributed/test_distributed.py:67-189]()

Sources: [tests/distributed/test_distributed.py:65-189]()

---

## Tiny Model Generation Scripts

To support fast unit testing without downloading multi-gigabyte models, TRL provides automated tiny model generation scripts located under `scripts/generate_tiny_models/` [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py:15-69]().

- **Structure**: Scripts are divided by model architecture family under `scripts/generate_tiny_models/for_causal_lm/` and `scripts/generate_tiny_models/for_conditional_generation/` [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py:1-69]().
- **Shared Utilities**: Common helpers in `_common.py` handle weight initialization (`init_weights_tiny_model`), dtype verification (`check_dtype_pattern`), configuration diff printing (`print_config_diff`), smoke testing (`smoke_test`), and pushing generated models to the Hub (`push_to_hub`) [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py:21-28]().
- **VLM Adaptations**: Vision-language generation scripts explicitly configure nested architectures such as `text_config` and `vision_config` (e.g., for `Qwen2_5_VLForConditionalGeneration` and `Qwen2VLForConditionalGeneration`) [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py:40-64]().

```mermaid
graph LR
    FullModel["Full Model ID (e.g., Qwen/Qwen2.5-VL-3B-Instruct)"] --> TinyScript["Generation Script"]
    TinyScript --> Configs["Override hidden_size=16, num_hidden_layers=2"]
    Configs --> Init["init_weights_tiny_model() / smoke_test()"]
    Init --> Hub["push_to_hub(model, processor, generation_config, 'tiny')"]
```

**Sources:** [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py:1-69](), [scripts/generate_tiny_models/for_causal_lm/gemma2_for_causal_lm.py:1-55]()

Sources: [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py:1-69](), [scripts/generate_tiny_models/for_causal_lm/gemma2_for_causal_lm.py:1-55]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/post-slack/action.yml](.github/actions/post-slack/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/build_pr_documentation.yml](.github/workflows/build_pr_documentation.yml)
- [.github/workflows/codeQL.yml](.github/workflows/codeQL.yml)
- [.github/workflows/docker-build-dev.yml](.github/workflows/docker-build-dev.yml)
- [.github/workflows/docker-build.yml](.github/workflows/docker-build.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/sync-huggingface-skills.yml](.github/workflows/sync-huggingface-skills.yml)
- [.github/workflows/tests-experimental.yml](.github/workflows/tests-experimental.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.github/workflows/tests_latest.yml](.github/workflows/tests_latest.yml)
- [.github/workflows/tests_python_versions.yml](.github/workflows/tests_python_versions.yml)
- [.github/workflows/tests_transformers_branch.yml](.github/workflows/tests_transformers_branch.yml)
- [.github/workflows/trufflehog.yml](.github/workflows/trufflehog.yml)
- [.github/workflows/upload_pr_documentation.yml](.github/workflows/upload_pr_documentation.yml)
- [.github/workflows/version_check.yml](.github/workflows/version_check.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.cff](CITATION.cff)
- [RELEASE.md](RELEASE.md)
- [VERSION](VERSION)
- [docker/trl-dev/Dockerfile](docker/trl-dev/Dockerfile)
- [docker/trl/Dockerfile](docker/trl/Dockerfile)
- [examples/grpo_qlora/grpo_qlora.ipynb](examples/grpo_qlora/grpo_qlora.ipynb)
- [examples/sft_tool_calling/sft_tool_calling.ipynb](examples/sft_tool_calling/sft_tool_calling.ipynb)
- [skills/trl-training/SKILL.md](skills/trl-training/SKILL.md)

</details>



This document details TRL's continuous integration and deployment infrastructure. The pipeline automates dependency validation, test suites across multiple environments, security scanning via Trufflehog, Docker image compilation, and documentation generation using GitHub Actions.

## Overview and Primary Testing Workflow (`tests.yml`)

The primary CI workflow [.github/workflows/tests.yml:1-220]() is triggered on pushes to `main` and pull requests (when not in draft mode), running conditional checks when relevant files (`trl/**`, `tests/**`, `pyproject.toml`, `Makefile`, `.github/workflows/tests.yml`) are modified (excluding experimental paths) [.github/workflows/tests.yml:3-32](). 

It sets concurrency groups to cancel in-progress runs for the same PR or workflow run [.github/workflows/tests.yml:41-44](). The runner environment executes inside a CUDA-enabled Docker container (`pytorch/pytorch:2.8.0-cuda12.8-cudnn9-devel`) on dedicated AWS GPU nodes (`aws-g6e-4xlarge`) [.github/workflows/tests.yml:52-56]().

### Workflow Architecture and Job Topology

```mermaid
graph TB
    subgraph "Natural Language Space"
        Trigger[""Trigger on Main Push or PR""]
        JobSuite[""Run Test Matrix & Dev Checks""]
        Reporting[""Dispatch Slack Notification""]
    end
    
    subgraph "Code Entity Space"
        WFile["".github/workflows/tests.yml""]
        TJob[""job: tests, tests_dev, tests_wo_optional_deps, tests_min_versions""]
        Action[""./.github/actions/post-slack""]
    end
    
    Trigger --> WFile
    JobSuite --> TJob
    Reporting --> Action
```
*Figure 1: Bridging CI triggers and jobs to workflow files.*

Sources: [.github/workflows/tests.yml:1-220]()

### Parallel Job Execution Details

- **`tests`**: Installs `.[dev]` extras using `uv` inside a virtual environment and executes `make test` [.github/workflows/tests.yml:47-91]().
- **`tests_dev`**: Installs development dependencies alongside main branch packages of `accelerate`, `datasets`, `transformers`, and `peft` [.github/workflows/tests.yml:100-156]().
- **`tests_wo_optional_deps`**: Installs only base testing requirements (`.[test]`) to ensure optional integrations like `vllm` or `deepspeed` are strictly optional [.github/workflows/tests.yml:157-208]().
- **`tests_min_versions`**: Validates lower-bound compatibility with minimal pinned versions of core dependencies [.github/workflows/tests.yml:209-220]().

Sources: [.github/workflows/tests.yml:47-220]()

## Specialized and Supplemental Workflows

TRL utilizes additional scheduled and manual GitHub Actions workflows to test experimental features, upstream library changes, latest releases, and perform security audits.

### Experimental Tests (`tests-experimental.yml`)
The experimental test workflow [.github/workflows/tests-experimental.yml:1-92]() handles features under `trl/experimental/` and `tests/experimental/` [.github/workflows/tests-experimental.yml:12-13](). It triggers on pushes, pull requests modifying experimental paths, and via daily cron schedules at 2 AM UTC [.github/workflows/tests-experimental.yml:4-26](). It runs `make test_experimental` [.github/workflows/tests-experimental.yml:84]().

### Latest Release Testing (`tests_latest.yml`)
Runs daily at midnight UTC [.github/workflows/tests_latest.yml:5](), checking the stability of the latest stable TRL release tag against current development dependencies (`accelerate`, `datasets`, `transformers`) [.github/workflows/tests_latest.yml:1-72]().

### Upstream Transformers Testing (`tests_transformers_branch.yml`)
Allows manual dispatch (`workflow_dispatch`) to test TRL against any user-specified git ref, tag, or commit SHA of the `transformers` library [.github/workflows/tests_transformers_branch.yml:1-131](). It runs both standard unit tests and distributed multi-GPU tests (`tests/distributed/test_distributed.py`) on AWS G5 instances [.github/workflows/tests_transformers_branch.yml:76-131]().

### Secret Scanning (`trufflehog.yml`)
Performs automated secret detection using Trufflehog [.github/workflows/trufflehog.yml:1-38](). It inspects push commits and pull requests, and executes a weekly full-history sweep via cron schedule on Mondays at 3 AM UTC [.github/workflows/trufflehog.yml:1-11](). It runs with `--results=verified,unknown --fail-on-scan-errors` [.github/workflows/trufflehog.yml:38]().

### Workflow to Code Mapping

```mermaid
graph LR
    subgraph "Workflow Configuration Space"
        WEXP["".github/workflows/tests-experimental.yml""]
        WTRAN["".github/workflows/tests_transformers_branch.yml""]
        WDOCK["".github/workflows/docker-build.yml""]
    end
    
    subgraph "Execution Target Space"
        MEXP[""make test_experimental""]
        TDIST[""tests/distributed/test_distributed.py""]
        DOCKBUILD[""docker/trl/Dockerfile""]
    end
    
    WEXP --> MEXP
    WTRAN --> TDIST
    WDOCK --> DOCKBUILD
```
*Figure 2: Mapping workflow files to execution targets and Dockerfiles.*

Sources: [.github/workflows/tests-experimental.yml:1-92](), [.github/workflows/tests_latest.yml:1-72](), [.github/workflows/tests_transformers_branch.yml:1-131](), [.github/workflows/trufflehog.yml:1-38]()

## Docker Containerization and Image Builds

TRL provides official production and development Docker configurations using NVIDIA CUDA base images and `uv` for package management.

### Dockerfile Architecture
- **Production (`docker/trl/Dockerfile`)**: Uses `nvidia/cuda:13.0.3-devel-ubuntu24.04`, installs `uv`, creates a virtual environment, and installs `trl[kernels,peft,vlm,vllm]` pinned to `${VERSION}` with a minimum `vllm>=0.31.0` requirement [docker/trl/Dockerfile:1-8]().
- **Development (`docker/trl-dev/Dockerfile`)**: Similar base configuration, but installs `trl` directly from the GitHub repository (`git+https://github.com/huggingface/trl.git#egg=trl[kernels,peft,vlm,vllm]`) [docker/trl-dev/Dockerfile:1-7]().

### Automated Docker Builds (`docker-build.yml`)
Triggered upon publishing a GitHub release or manually via `workflow_dispatch` [.github/workflows/docker-build.yml:1-11](). It builds the image from `docker/trl` context using Docker Buildx and pushes tagged images (`huggingface/trl:{VERSION}` and `huggingface/trl:latest`) to DockerHub [.github/workflows/docker-build.yml:37-56]().

Sources: [docker/trl/Dockerfile:1-8](), [docker/trl-dev/Dockerfile:1-7](), [.github/workflows/docker-build.yml:1-63]()

## Documentation and Release Automation

Documentation is managed via Hugging Face's `doc-builder` infrastructure.

- **Production Documentation (`build_documentation.yml`)**: Triggered on pushes to `main`, release branches (`v*-release`), or doc-builder prefixes [.github/workflows/build_documentation.yml:1-9](). It utilizes `huggingface/doc-builder/.github/workflows/build_main_documentation.yml` and pushes to Hugging Face doc spaces using `secrets.HF_DOC_BUILD_PUSH` [.github/workflows/build_documentation.yml:13-22]().
- **PR Documentation Previews (`build_pr_documentation.yml`)**: Automatically triggered on non-draft pull requests to build preview documentation [.github/workflows/build_pr_documentation.yml:1-22]().

Sources: [.github/workflows/build_documentation.yml:1-22](), [.github/workflows/build_pr_documentation.yml:1-22]()

## Notifications and Reporting

All core and testing workflows running on the `main` branch integrate with Slack notifications [.github/workflows/tests.yml:92-98](). Upon completion (or failure), workflows invoke the local action `./.github/actions/post-slack` using `secrets.SLACK_CIFEEDBACK_BOT_TOKEN` to report status messages to `CI_SLACK_CHANNEL` [.github/workflows/tests.yml:92-98]().

Sources: [.github/workflows/tests.yml:92-98]()

---

# Page: Contributing and Developer Workflow

# Contributing and Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/update-paper-index/SKILL.md](.agents/skills/update-paper-index/SKILL.md)
- [.ai/AGENTS.md](.ai/AGENTS.md)
- [.cursor/BUGBOT.md](.cursor/BUGBOT.md)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/ISSUE_TEMPLATE/new-trainer-addition.yml](.github/ISSUE_TEMPLATE/new-trainer-addition.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/pr_template_check.yml](.github/workflows/pr_template_check.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)

</details>



This page documents the development, contribution, and maintenance workflow for the TRL codebase. It covers the core policies in `CONTRIBUTING.md`, local automation via `Makefile`, git hooks, issue and pull request templates, automated PR checks, repository-specific conventions under `AGENTS.md`, and documentation authoring standards.

---

## 1. Contribution Guidelines and Policies (`CONTRIBUTING.md`)

The TRL library relies on community contributions, ranging from documentation fixes and bug reports to new post-training trainers and optimization algorithms. Contributions must adhere to the community code of conduct and specific guidelines outlined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-10]().

### AI Usage Policy
TRL encourages using AI tools to assist with development, writing code, catching issues, and navigating the codebase [CONTRIBUTING.md:11-13]. However, **fully AI-generated PRs from first-time contributors are not reviewed** due to limited review bandwidth and the high cost of verifying agent-generated code when a contributor cannot engage meaningfully in technical discussions [CONTRIBUTING.md:14-16]. Similarly, automated bug reports lacking real-world reproduction details are closed to prevent tracking overhead [CONTRIBUTING.md:17-18].

### Development Installation
Before starting development, contributors must install the package in editable mode with development dependencies:
```bash
pip install -e .[dev]
```
*(Source: [CONTRIBUTING.md:34-38]())*

### New Trainer Acceptance Criteria
New post-training algorithms must satisfy strict criteria to be considered for inclusion:
* **Simplicity:** The method achieves competitive performance with significantly less complexity (e.g., DPO [[Rafailov et al, 2023]](https://huggingface.co/papers/2305.18290)) [CONTRIBUTING.md:85-87].
* **Efficiency:** The method provides major training efficiency improvements (e.g., ORPO [[Hong et al, 2023]](https://huggingface.co/papers/2403.07691)) [CONTRIBUTING.md:88-89].

Incremental improvements that introduce heavy computational or structural complexity are generally rejected [CONTRIBUTING.md:90-91].

```mermaid
graph TD
    A["New Method Proposal"] --> B{"Is it simpler or more efficient?"}
    B -->|Yes| C["Open GitHub Issue with Paper Link & Code"]
    B -->|No| D["Reject / Keep as External Extension"]
    C --> E["Implement Trainer & Config Classes"]
    E --> F["Add tests and update paper_index.md"]
    F --> G["Submit Pull Request"]

    classDef default stroke:#000,fill:none;
```
*Sources: [CONTRIBUTING.md:1-101]()*

---

## 2. Developer Tooling and Makefile Targets (`Makefile`)

The repository root includes a `Makefile` that orchestrates test execution, static analysis, pre-commit formatting, and local agent environment setups [Makefile:1-29].

### Makefile Target Reference

| Target | Command / Action | Description |
| :--- | :--- | :--- |
| `make test` | `pytest -n auto --dist loadgroup -s -v --reruns 5 --reruns-delay 1 --only-rerun '$(rerun_errors)' tests` | Runs the full test suite in parallel with automatic retries for transient infrastructure/Hub errors [Makefile:9-10]. |
| `make precommit` | `python scripts/add_copyrights.py` <br> `pre-commit run --all-files` | Adds missing copyright headers and runs all pre-commit hooks across the codebase [Makefile:12-15]. |
| `make test_experimental` | `pytest -n auto -s -v tests/experimental` | Runs experimental test modules under `tests/experimental/` [Makefile:16-17]. |
| `make claude` | Sets up `.claude/skills` symlink to `.agents/skills` | Configures local AI assistant skill mappings [Makefile:19-22]. |
| `make clean-ai` | Removes transient AI symlinks and directories | Cleans up local agent artifacts [Makefile:26-28]. |

```mermaid
graph TD
    subgraph MakefileTargets ["Makefile Execution Flow"]
        T1["make test"] -->|Executes| P1["pytest tests/ with --reruns"]
        T2["make precommit"] -->|Executes| P2["python scripts/add_copyrights.py"]
        P2 --> P3["pre-commit run --all-files"]
        T3["make test_experimental"] -->|Executes| P4["pytest tests/experimental"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: [Makefile:1-29]*

---

## 3. Issues, Pull Requests, and Automation Templates

To streamline issue triaging and PR reviews, TRL uses structured YAML templates and GitHub Actions automation.

### Issue Templates
* **Bug Report (`bug-report.yml`):** Requires a minimal reproducible example, system information via `trl env`, and context on how the bug was encountered [`.github/ISSUE_TEMPLATE/bug-report.yml:1-77`].
* **Feature Request (`feature-request.yml`):** Gathers a description of the proposal, user motivation, and potential contribution scope [`.github/ISSUE_TEMPLATE/feature-request.yml:1-33`].
* **New Trainer Addition (`new-trainer-addition.yml`):** Collects implementation references, model weights availability, and training dataset links [`.github/ISSUE_TEMPLATE/new-trainer-addition.yml:1-33`].

### Pull Request Validation Pipeline (`pr_template_check.yml`)
When a first-time contributor opens a pull request, GitHub Actions executes `.github/workflows/pr_template_check.yml` to enforce strict submission standards [`.github/workflows/pr_template_check.yml:1-29`]:
1. **Description Check:** The PR description (excluding HTML comments and placeholders) must contain at least 20 characters [`.github/workflows/pr_template_check.yml:42-50`].
2. **Checklist Verification:** The `## Before submitting` section header must be present in the body [`.github/workflows/pr_template_check.yml:52-55`].
3. **Checkbox Validation:** At least one markdown checkbox (`- [x]`) must be checked [`.github/workflows/pr_template_check.yml:57-61`].
4. **Issue Linkage:** The PR must reference a GitHub issue that is explicitly assigned to the PR author [`.github/workflows/pr_template_check.yml:63-95`].

If any check fails, the workflow posts an explanatory comment, automatically closes the pull request, and exits with a failure code [`.github/workflows/pr_template_check.yml:97-120`].

```mermaid
graph TD
    PR["First-Time Contributor Opens PR"] --> GH["GitHub Actions: pr_template_check.yml"]
    GH --> C1{"Description length >= 20 chars?"}
    C1 -->|No| Fail["Post Warning & Close PR"]
    C1 -->|Yes| C2{"'## Before submitting' present?"}
    C2 -->|No| Fail
    C2 -->|Yes| C3{"At least one box checked?"}
    C3 -->|No| Fail
    C3 -->|Yes| C4{"Linked issue assigned to author?"}
    C4 -->|No| Fail
    C4 -->|Yes| Pass["PR Validation Passes"]

    classDef default stroke:#000,fill:none;
```
*Sources: [.github/workflows/pr_template_check.yml:1-123](), [.github/ISSUE_TEMPLATE/bug-report.yml:1-76]()*

---

## 4. Repository Conventions and Agent Guidelines (`AGENTS.md`)

The repository guidelines defined in `AGENTS.md` (also symlinked under `.ai/AGENTS.md` and `.cursor/BUGBOT.md`) dictate strict coding, documentation, and architectural patterns [AGENTS.md:1-121].

### Main Code vs. Experimental Code
* **Main Code (`trl/`):** Stable, consistent, and fully tested [AGENTS.md:5-9].
* **Experimental Code (`trl/experimental/`):** Subject to faster iteration cycles and potential API changes. Non-invasive improvements aligning experimental code with main code patterns are encouraged [AGENTS.md:10-12].

### Paper Implementations and Paper Index
Any PR implementing a research paper must update `docs/source/paper_index.md` with a subsection detailing the paper, its HF paper link (`https://huggingface.co/papers/<id>`), a brief summary, and a reproducible TRL config snippet [`.agents/skills/update-paper-index/SKILL.md:1-37`].

### Code Duplication and Consistency
Trainers in TRL are **self-contained by design**. Shared logic (vLLM generation, logprob extraction, reward calculation, metric logging) is deliberately duplicated across trainers rather than abstracted into a sprawling base class [AGENTS.md:20-24].
* **Consistency over correctness:** When duplicating code, maintain exact structural parity across trainers (same variable names, control flow, and comments). If a pattern exists in multiple files (e.g., `grpo_trainer.py` and `rloo_trainer.py`), updates must be propagated to all copies synchronously [AGENTS.md:26-35].

### Simplicity and Anti-Patterns
* Avoid layers of indirection (registries, factory plugins). A trainer should be readable top-to-bottom [AGENTS.md:54-60].
* Do not add defensive code or fallback paths for edge cases that do not exist today [AGENTS.md:61-62].
* Avoid `hasattr` and `getattr` checks disguised as version compatibility handling; use explicit version checks or drop conditionals [AGENTS.md:63-64].

### Testing Conventions
* Tests must exercise real objects (tiny models from `trl-internal-testing`, real tokenizers, datasets). Do not use `MagicMock` or `SimpleNamespace` as stand-ins for core objects [AGENTS.md:66-68].
* Test behavior through the public API (trainer instance, public methods) rather than private internals [AGENTS.md:69-71].
* There are no `slow` tests; use tiny models, and place multi-GPU tests under `tests/distributed` [AGENTS.md:72-73].

---

## 5. Documentation and Docstring Standards

Docstrings across the codebase must adhere strictly to the repository format. Do not convert docstrings to Google or NumPy styles [AGENTS.md:76-78].

### Docstring Formatting Rules
* Parameter types appear in backticks inside parentheses: (`str`) [AGENTS.md:80-82].
* Optional parameters are marked with `*optional*` [AGENTS.md:83].
* Default values are designated as `defaults to <value>` [AGENTS.md:84].
* Union types use `or` (e.g., `str` or `None`) [AGENTS.md:85-86].
* Class cross-references use `[` and `]` brackets with tilde formatting (e.g., [`~transformers.PreTrainedModel`]) [AGENTS.md:87].

```python
def method(self, param1: str, param2: int = 1, param3: float | None = None):
    """
    Brief one-line description of what this does.

    Args:
        param1 (`str`):
            Description of required param.
        param2 (`int`, *optional*, defaults to `1`):
            Description of optional param with default.
        param3 (`float`, *optional*):
            Description of optional param without explicit default.

    Returns:
        `dict` with keys:
            - `key1` (`list[int]`):
                Description of this key.

    Examples:

    ```python
    >>> my_func("hello")
    ```
    """
```
*(Source: [AGENTS.md:92-116]())*

---

## Sources
- `CONTRIBUTING.md` [CONTRIBUTING.md:1-101]()
- `Makefile` [Makefile:1-28]()
- `.github/workflows/pr_template_check.yml` [.github/workflows/pr_template_check.yml:1-123]()
- `AGENTS.md` [AGENTS.md:1-120]()
- `.github/ISSUE_TEMPLATE/bug-report.yml` [.github/ISSUE_TEMPLATE/bug-report.yml:1-76]()
- `.github/PULL_REQUEST_TEMPLATE.md` [.github/PULL_REQUEST_TEMPLATE.md:1-41]()
- `.agents/skills/update-paper-index/SKILL.md` [.agents/skills/update-paper-index/SKILL.md:1-36]()

---

# Page: Vision-Language Model Training

# Vision-Language Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [tests/test_utils.py](tests/test_utils.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page documents the vision-language model (VLM) training infrastructure in TRL, supporting supervised fine-tuning (SFT), direct preference optimization (DPO), and other alignment algorithms for multimodal models. 

## SCOPING: This page has child pages

This is a PARENT page. For deep technical details, please refer to the following child pages:
- **[VLM Data Processing](#13.1)** — Detail `DataCollatorForVisionLanguageModeling` and `DataCollatorForVisionPreference`, on-the-fly image processing, `split_pixel_values_by_grid`, `image_grid_thw` handling, and `skip_prepare_dataset`.
- **[VLM Training Examples](#13.2)** — Cover VLM example directories (`sft_qwen3_vl`, `sft_gemma3_vision`, `sft_ministral3_vl`, `grpo_qwen3_vl`, `grpo_visual_math`, `gspo_visual_math`, `mpo_visual_preferences`, `online_dpo_visual_math`, `sft_visual_chat`).

---

## Overview of the VLM Training Pipeline

Training vision-language models diverges from text-only model training due to the need for on-the-fly image processing and structured multimodal message formatting. Rather than pre-tokenizing large image datasets, TRL handles image loading and tensor conversion dynamically during batch collation.

For detailed data collator implementations, grid partitioning, and tensor reshaping logic, see [VLM Data Processing](#13.1).

```mermaid
flowchart TD
    RawDataset[""Dataset\n(trl/data_utils.py)""] -->|"prepare_multimodal_messages"| StructuredMsgs[""Structured Messages\n(role/content blocks)""]
    StructuredMsgs --> Collator[""DataCollatorForVisionLanguageModeling\n(trl/trainer/sft_trainer.py)""]
    Collator -->|"processor.apply_chat_template"| TokenizedBatch[""Tokenized Batch\n(input_ids, pixel_values, labels)""]
    TokenizedBatch --> Trainer[""SFTTrainer / DPOTrainer\n(Forward Pass)""]
```
Sources: [trl/data_utils.py:32-109](), [trl/trainer/sft_trainer.py:258-473]()

---

## Multimodal Message Preparation

Multimodal inputs require structuring conversation history into interleaved text and image blocks before passing them to Hugging Face processor chat templates. TRL provides utilities in `trl/data_utils.py` to standardize message formatting across different model families.

### `prepare_multimodal_messages`

The `prepare_multimodal_messages` function transforms standard string content fields into typed block structures containing image placeholders and text fragments [trl/data_utils.py:32-109]().

```mermaid
flowchart LR
    InputMessages[""Raw Messages\n(trl/data_utils.py)""] --> Transform[""prepare_multimodal_messages\n(trl/data_utils.py)""]
    Transform --> OutputBlocks[""Typed Content Blocks\n(type:image, type:text)""]
```
Sources: [trl/data_utils.py:32-109]()

---

## Data Collators for Vision Models

TRL provides specialized collators that accept a Hugging Face `ProcessorMixin` instance to process text and images concurrently at batch construction time:
- `DataCollatorForVisionLanguageModeling` in [trl/trainer/sft_trainer.py:258-473]() handles SFT batches for VLMs.
- `DataCollatorForVisionPreference` in [trl/trainer/dpo_trainer.py:37-42]() handles preference pairs containing images for DPO and KTO training.

For complete coverage of grid handling, image tensor splitting, and token-type ID alignment, see [VLM Data Processing](#13.1).

---

## Model Loading and Trainer Integration

Vision-language models use Transformers' `AutoModelForImageTextToText` architecture class instead of standard causal language models [trl/trainer/utils.py:50](). Both `SFTTrainer` and `DPOTrainer` automatically detect VLM mode when the `processing_class` parameter is an instance of `ProcessorMixin` [trl/trainer/sft_trainer.py:645-661]().

### VLM Training Restrictions

Due to architectural constraints in multimodal batching and position ID generation, certain features are restricted when training VLMs:
- **Packing (`packing=True`)**: Not supported for VLMs due to non-homogeneous sequence structures [trl/trainer/sft_trainer.py:682-684]().
- **Padding-Free Mode (`padding_free=True`)**: Not yet implemented for multimodal sequence flattening [trl/trainer/sft_trainer.py:686-688]().
- **Assistant-Only Loss**: Not yet supported for multimodal prompt formatting [trl/trainer/sft_trainer.py:690-692]().
- **Completion-Only Loss**: Supported under prompt-completion dataset formats, but restricted in standard language modeling data configurations [trl/trainer/sft_trainer.py:694-696]().

---

## VLM Training Examples

TRL provides reference scripts and configurations covering major open-source VLM families such as Qwen2.5-VL, Gemma 3, and Ministral-VL across SFT, DPO, and GRPO algorithms.

For a comprehensive catalog of example scripts, directory layouts, and execution commands, see [VLM Training Examples](#13.2).

---

## Component Architecture

The following diagram maps high-level VLM training concepts to their corresponding TRL code entities:

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Dir1["VLM SFT & DPO Training"]
        Dir2["Multimodal Preprocessing"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Fn1["prepare_multimodal_messages\n(trl/data_utils.py)"]
        Cl1["DataCollatorForVisionLanguageModeling\n(trl/trainer/sft_trainer.py)"]
        Cl2["DataCollatorForVisionPreference\n(trl/trainer/dpo_trainer.py)"]
        Tr1["SFTTrainer\n(trl/trainer/sft_trainer.py)"]
        Tr2["DPOTrainer\n(trl/trainer/dpo_trainer.py)"]
    end

    Dir2 --> Fn1
    Dir1 --> Cl1
    Dir1 --> Cl2
    Cl1 --> Tr1
    Cl2 --> Tr2
```
Sources: [trl/data_utils.py:32-109](), [trl/trainer/sft_trainer.py:258-473](), [trl/trainer/dpo_trainer.py:37-42]()

---

# Page: VLM Data Processing

# VLM Data Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/generate_zen_image_dataset.py](scripts/generate_zen_image_dataset.py)
- [scripts/generate_zen_multi_image_dataset.py](scripts/generate_zen_multi_image_dataset.py)
- [tests/test_dpo_trainer.py](tests/test_dpo_trainer.py)
- [tests/test_kto_trainer.py](tests/test_kto_trainer.py)
- [tests/test_reward_trainer.py](tests/test_reward_trainer.py)
- [tests/test_sft_trainer.py](tests/test_sft_trainer.py)
- [tests/test_utils.py](tests/test_utils.py)
- [trl/trainer/dpo_trainer.py](trl/trainer/dpo_trainer.py)
- [trl/trainer/kto_trainer.py](trl/trainer/kto_trainer.py)
- [trl/trainer/reward_trainer.py](trl/trainer/reward_trainer.py)
- [trl/trainer/sft_trainer.py](trl/trainer/sft_trainer.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page details Vision-Language Model (VLM) data processing within the TRL library. It covers specialized collators (`DataCollatorForVisionLanguageModeling` and `DataCollatorForVisionPreference`), on-the-fly multimodal image processing, grid-based tensor splitting (`split_pixel_values_by_grid`), `image_grid_thw` tensor management, and the rationale for skipping dataset pre-preparation (`skip_prepare_dataset`).

---

## 1. Vision-Language Data Collators

Unlike pure text models that operate solely on token IDs, VLMs process multimodal streams combining text, images, and spatial positional descriptors. TRL provides dedicated collators to handle these heterogeneous structures dynamically at batch creation time.

### DataCollatorForVisionLanguageModeling

Used within `SFTTrainer` for supervised fine-tuning of VLMs, `DataCollatorForVisionLanguageModeling` takes raw or tokenized multimodal examples, invokes the underlying `processor` (such as `AutoProcessor` or model-specific processors like `Qwen2VLProcessor`), and pads text/image tensors appropriately [trl/trainer/sft_trainer.py:218-244]().

- **Dynamic Collation**: Extracts image objects and message structures, forwarding them to the processor for token-image embedding alignment.
- **Label Masking**: Automatically masks non-completion tokens (such as system prompts and user queries) by setting corresponding label entries to `-100` when `completion_only_loss` is enabled [trl/trainer/sft_trainer.py:236-240]().

### DataCollatorForVisionPreference & Vision Unpaired Preferences

For preference alignment paradigms (such as DPO or KTO), TRL provides collators like `DataCollatorForVisionPreference` [tests/test_dpo_trainer.py:25-33]() and `DataCollatorForVisionUnpairedPreference` [tests/test_kto_trainer.py:25-28]() to manage pairs or unpaired samples containing images. These collators align the batch dimensions across chosen and rejected sequences (or main and KL-divergence sequences) alongside their respective `pixel_values`, `image_grid_thw`, and multimodal token type IDs (e.g., `mm_token_type_ids` introduced in transformers v5.3.0 for models like Qwen2.5-VL) [tests/test_dpo_trainer.py:140-168]().

Sources: [trl/trainer/sft_trainer.py:218-244](), [tests/test_dpo_trainer.py:25-168](), [tests/test_kto_trainer.py:25-88]()

---

## 2. On-the-Fly Processing and Dataset Skipping

### Why VLMs Skip Pre-processing (`skip_prepare_dataset=True`)

In standard text-based SFT training, datasets are tokenized and pre-processed exhaustively before training commences. For VLM training, TRL defaults to setting `skip_prepare_dataset=True` in `SFTConfig` for several architectural reasons:

1. **Memory & Disk Footprint**: Uncompressed images occupy significant memory. Storing processed pixel tensors for an entire dataset statically on disk or in RAM causes memory exhaustion.
2. **Dynamic Resolutions & Aspect Ratios**: Modern VLMs support varying image dimensions. Deferring processing to collation time allows dynamic resizing, patching, and grid construction based strictly on the active batch composition.
3. **Complex Processor Interleaving**: Processors insert specialized placeholder tokens (e.g., `<|image_pad|>`) whose exact token counts depend on the runtime visual grid size, making pre-tokenization prior to batch formation impractical.

### Multimodal Message Preparation

Prior to collation, helper utilities such as `prepare_multimodal_messages` normalize conversational structures containing image references [trl/data_utils.py:53]().

**VLM Data Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset (Messages with Images)"] --> B["prepare_multimodal_messages"]
    end

    subgraph "Code Entity Space"
        B --> C["DataCollatorForVisionLanguageModeling"]
        C --> D["AutoProcessor (e.g. Qwen2VLProcessor)"]
        D --> E["split_pixel_values_by_grid"]
        E --> F["Torch Tensors (input_ids, pixel_values, image_grid_thw)"]
    end

    F --> G["VLM Forward Pass (SFTTrainer/DPOTrainer)"]
```
Sources: [trl/trainer/sft_trainer.py:218-244](), [trl/data_utils.py:53](), [trl/trainer/utils.py:45-47]()

Sources: [trl/trainer/sft_trainer.py:218-244](), [trl/data_utils.py:53]()

---

## 3. Specialized Image Handling: Grid Splitting and THW Tensors

Modern architectures (e.g., Qwen2-VL, Gemma 3) encode images into flattened patch sequences accompanied by spatial metadata. TRL includes specialized tensor manipulation utilities in `trl/trainer/utils.py` to support these requirements [tests/test_utils.py:56-58]().

### Grid-Based Splitting Functions

- **`split_pixel_values_by_grid`**: Splits a concatenated batch pixel tensor into individual image tensors according to the temporal, height, and width dimensions specified in `image_grid_thw` [tests/test_utils.py:56]() [trl/trainer/utils.py:45-47]().
- **`unsplit_pixel_values_by_grid`**: Reverses the operation, stitching individual image feature tensors back into a unified batch tensor when required by distributed communication or activation checkpointing workflows [tests/test_utils.py:58]() [trl/trainer/utils.py:47]().

### Image Grid THW Handling

The `image_grid_thw` tensor stores the `[temporal, height, width]` patch dimensions for each image in a batch. Because batch elements can feature disparate aspect ratios and resolutions, collators ensure these descriptors are correctly stacked and passed to the vision encoder alongside `pixel_values`.

**VLM Training Entity Mapping**
```mermaid
classDiagram
    class SFTTrainer {
        +data_collator: DataCollatorForVisionLanguageModeling
        +processor: ProcessorMixin
        +compute_loss()
    }
    class DataCollatorForVisionLanguageModeling {
        +processor: AutoProcessor
        +torch_call(examples)
    }
    class Utils {
        +split_pixel_values_by_grid()
        +pad()
    }
    SFTTrainer --> DataCollatorForVisionLanguageModeling : uses
    DataCollatorForVisionLanguageModeling --> Utils : calls
```
Sources: [trl/trainer/sft_trainer.py:89-170](), [trl/trainer/utils.py:112-175](), [trl/trainer/utils.py:45-47]()

Sources: [tests/test_utils.py:56-58](), [trl/trainer/utils.py:45-47]()

---

## 4. Restrictions and Limitations

When configuring training runs for VLMs in TRL, several text-centric optimizations are constrained:

- **No Dataset Packing**: Dataset packing is unsupported for multimodal inputs because image tokens and spatial patch references must remain aligned with their respective image features without cross-example contamination.
- **No `padding_free` Mode**: Flash-Attention-2 `padding_free` mode is disabled for VLMs due to the complexity of managing 2D/3D position IDs and image grid boundaries simultaneously.
- **Completion-Only Loss Focus**: Loss calculation prioritizes `completion_only_loss` via explicit `-100` masking over prompt and image placeholder tokens [trl/trainer/sft_trainer.py:98-102]().

Sources: [trl/trainer/sft_trainer.py:89-170](), [trl/trainer/utils.py:45-47]()

---

# Page: VLM Training Examples

# VLM Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/grpo_carla/carla_vlm.py](examples/grpo_carla/carla_vlm.py)
- [examples/grpo_carla/carla_vlm_gemma.py](examples/grpo_carla/carla_vlm_gemma.py)
- [scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/qwen2_5_vl_for_conditional_generation.py)
- [scripts/generate_tiny_models/for_conditional_generation/qwen2_vl_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/qwen2_vl_for_conditional_generation.py)
- [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py](scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py)

</details>



This page provides full technical documentation for Vision-Language Model (VLM) training examples within the TRL codebase. It covers concrete implementations, dataset structures, architectural adaptations, and training scripts across supervised fine-tuning (SFT), reinforcement learning (GRPO, GSPO), and preference optimization (MPO, Online DPO) for specific architectures including Qwen3-VL, Gemma 3 Vision, Ministral 3 VL, and specialized visual math/chat domains.

Sources: [examples/README.md](), [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py]()

---

## 1. Overview of VLM Example Architecture

TRL provides self-contained example directories for multimodal models. These examples address unique tokenization schemas (e.g., M-ROPE in Qwen models), deepstack visual indices, memory-efficient LoRA targeting (excluding vision encoders), and specialized reward/preference losses.

### Data Flow from Natural Language and Multimodal Inputs to TRL Code Entities

The following diagram bridges natural language configuration and dataset entities with core TRL code infrastructure for VLM training pipelines.

**Diagram: VLM Training Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_DS["Multimodal Dataset (Image/Video + Instruction Prompt)"]
        NL_SYS["System Prompt & Reasoning Formatting (<think>)"]
    end

    subgraph "Code Entity Space"
        LOAD["datasets.load_dataset"]
        PROC["transformers.AutoProcessor"]
        COLL["trl.DataCollatorForVisionLanguageModeling"]
        CFG["trl.SFTConfig / trl.GRPOConfig"]
        TRAIN["trl.SFTTrainer / trl.GRPOTrainer"]
        MODEL["transformers.AutoModelForImageTextToText"]
    end

    NL_DS --> LOAD
    LOAD --> PROC
    NL_SYS --> CFG
    PROC --> COLL
    COLL --> TRAIN
    CFG --> TRAIN
    TRAIN --> MODEL
```
Sources: [examples/README.md](), [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py]()

---

## 2. Supervised Fine-Tuning (SFT) VLM Examples

SFT examples in TRL establish the foundational alignment for multimodal chat, reasoning, and domain-specific instruction following.

### SFT Directory Breakdown
*   **`sft_qwen3_vl`**: Focuses on Qwen3-VL architectures, utilizing M-ROPE scaling configuration (`mrope_interleaved`, `mrope_section`) and deepstack visual feature extraction indexes [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py:49-55]().
*   **`sft_gemma3_vision`**: Implements multi-image and high-resolution visual fine-tuning for Gemma 3 vision models, leveraging parameter-efficient LoRA targeting where linear layers in the LLM backbone are adapted while freezing or selectively updating vision towers.
*   **`sft_ministral3_vl`**: Fine-tunes Ministral vision-language architectures, integrating custom chat templates with image placeholder tokens.
*   **`sft_visual_chat`**: Implements multi-turn conversational visual instruction tuning using `DataCollatorForVisionLanguageModeling`, ensuring assistant-only response loss masking (`completion_only_loss`).

### Key Implementation Patterns in SFT VLM Scripts

```mermaid
graph LR
    subgraph "Natural Language Space"
        MSG["Conversation Turns (user/assistant) + PIL Images"]
    end

    subgraph "Code Entity Space"
        AP["AutoProcessor.from_pretrained"]
        DC["DataCollatorForVisionLanguageModeling"]
        SFT["SFTTrainer"]
        MOD["AutoModelForImageTextToText"]
    end

    MSG --> AP
    AP --> DC
    DC --> SFT
    SFT --> MOD
```
Sources: [examples/README.md](), [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py]()

---

## 3. Reinforcement Learning & Reasoning Examples (`grpo_*`, `gspo_*`)

Reasoning tasks for VLMs require robust generation loops, verifiable reward functions, and policy optimization algorithms such as Group Relative Policy Optimization (GRPO) and Group-Shifted Preference Optimization (GSPO).

### Core VLM GRPO and GSPO Directories
*   **`grpo_qwen3_vl`**: Demonstrates reinforcement learning with Qwen3-VL. It configures `GRPOTrainer` with custom reward callables that inspect generated completion strings for specific reasoning formats (e.g., `<think>` tags) and exact-match visual math accuracy.
*   **`grpo_visual_math`**: Applies GRPO to geometry, charts, and math word problems containing embedded diagrams. Generates multiple rollouts per prompt, normalizes advantages within the group, and penalizes formatting drift.
*   **`gspo_visual_math`**: Utilizes GSPO (Group-Shifted Preference Optimization) variants for visual math tasks, applying adjusted clipping and distribution shifts to stabilize policy updates on multimodal reasoning chains.

### CARLA Autonomous Driving VLM Integration
Examples like `grpo_carla/carla_vlm.py` and `grpo_carla/carla_vlm_gemma.py` showcase interactive environment-based VLM training where each tool call (e.g., `observe`, `emergency_stop`, `lane_change`) returns a camera image alongside text telemetry.

```python
# Conceptual flow in carla_vlm.py
from trl import GRPOConfig, GRPOTrainer
# Each step captures camera frames, decodes base64 JPEGs, and formats multimodal content blocks
```
Sources: [examples/grpo_carla/carla_vlm.py:44-165](), [examples/grpo_carla/carla_vlm_gemma.py:44-143]()

---

## 4. Preference Optimization Examples (`mpo_*`, `online_dpo_*`)

Preference tuning for VLMs aligns generation outputs with human or programmatic preferences over multimodal pairs.

### Preference Optimization Directories
*   **`mpo_visual_preferences`**: Implements Multi-Objective Preference Optimization (MPO) for visual tasks. It balances multiple loss functions (sigmoid preference loss, BCO pair loss, and SFT auxiliary loss) with configurable `loss_weights` to optimize visual groundedness and helpfulness simultaneously.
*   **`online_dpo_visual_math`**: Integrates `OnlineDPOTrainer` with visual math environments, dynamically sampling completions from the current policy model, scoring them via programmatic verifiers, and performing online direct preference optimization updates.

---

## 5. Summary Table of VLM Training Examples

| Directory / Example Name | Algorithm | Primary Model Family | Key Features & Configurations |
| :--- | :--- | :--- | :--- |
| `sft_qwen3_vl` | SFT | Qwen3-VL | M-ROPE scaling, deepstack visual indexes [scripts/generate_tiny_models/for_conditional_generation/qwen3_vl_for_conditional_generation.py:49-55]() |
| `sft_gemma3_vision` | SFT | Gemma 3 Vision | Multi-image support, selective LoRA targeting |
| `sft_ministral3_vl` | SFT | Ministral 3 VL | Custom chat templates, prompt masking |
| `sft_visual_chat` | SFT | Generic VLT / LLaVA | Assistant-only loss masking, conversational data collator |
| `grpo_qwen3_vl` | GRPO | Qwen3-VL | Reasoning rewards, `<think>` tag formatting |
| `grpo_visual_math` | GRPO | Qwen2.5-VL / Qwen3-VL | Verifiable math accuracy rewards, group advantage normalization |
| `gspo_visual_math` | GSPO | Multimodal LLMs | Shifted policy optimization, entropy control |
| `mpo_visual_preferences` | MPO | LLaVA / Gemma | Multi-loss weighting (sigmoid + BCO + SFT) |
| `online_dpo_visual_math` | Online DPO | Multimodal LLMs | Dynamic online sampling, programmatic verifier scoring |

Sources: [examples/README.md](), [examples/grpo_carla/carla_vlm.py](), [examples/grpo_carla/carla_vlm_gemma.py]()

---

# Page: Agentic Training: OpenEnv, Harbor and OpenReward

# Agentic Training: OpenEnv, Harbor and OpenReward

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/harbor.md](docs/source/harbor.md)
- [docs/source/openenv.md](docs/source/openenv.md)
- [docs/source/openreward.md](docs/source/openreward.md)
- [examples/async_grpo_harbor/README.md](examples/async_grpo_harbor/README.md)
- [examples/async_grpo_harbor/async_grpo_harbor.py](examples/async_grpo_harbor/async_grpo_harbor.py)
- [examples/async_grpo_harbor/launcher.py](examples/async_grpo_harbor/launcher.py)
- [tests/experimental/_openreward_echo_env.py](tests/experimental/_openreward_echo_env.py)
- [tests/experimental/test_openreward.py](tests/experimental/test_openreward.py)
- [trl/experimental/openreward/__init__.py](trl/experimental/openreward/__init__.py)
- [trl/experimental/openreward/_spec.py](trl/experimental/openreward/_spec.py)
- [trl/experimental/openreward/environment.py](trl/experimental/openreward/environment.py)

</details>



This page documents environment-based agentic training in TRL. TRL supports interactive, stateful training loops where LLMs and VLMs act as agents inside external environments—ranging from custom text environments to full sandboxed task suites and standard-compliant web services.

## Purpose and Scope

Unlike stateless tool calling where each function invocation is independent, environment-based training maintains state across turns, allowing an agent's actions to shape future observations and long-horizon outcomes. TRL integrates multiple environment frameworks under a unified specification contract, wiring directly into `GRPOTrainer` and its asynchronous variants.

This parent page provides a high-level architectural overview of OpenEnv, Harbor, and OpenReward integrations, tool-calling loops in GRPO, and available example environments. For deep technical details, see the child pages:
- For OpenEnv APIs, tool masking, and specific environments (echo, catch, wordle, sudoku, 2048, browsergym, sql_agent, CARLA), see [OpenEnv Interface and Examples](#14.1).
- For Harbor task harnesses, async rollouts, `AsyncGRPOTrainer`, and `HarnessRolloutWorker`, see [Harbor Harnesses and Async Rollouts](#14.2).

Sources: [docs/source/openenv.md:1-17](), [docs/source/openreward.md:1-12](), [docs/source/harbor.md:1-12]()

---

## Architectural Overview: Bridging Natural Language to Code

TRL's agentic training architecture bridges natural language instructions and completions with executable code entities and external environment backends. The following diagram maps the logical spaces to specific codebase components across OpenEnv, Harbor, and OpenReward.

**Title: Agentic Training Architecture and Code Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Prompt["Prompt & Task Instructions"]
        NL_Thought["Model Reasoning & Thought"]
        NL_Tool["Tool Call & Arguments"]
        NL_Obs["Environment Observation"]
    end

    subgraph "Code Entity Space (trl/)"
        GT["GRPOTrainer / AsyncGRPOTrainer"]
        Spec["OpenRewardSpec / HarborSpec"]
        EnvFac["environment_factory"]
        TCL["_tool_call_loop"]
        VLLM["VLLMClient / VLLMGeneration"]
    end

    subgraph "External Environment Space"
        OE["OpenEnv Server (WebSocket / HTTP)"]
        HB["Harbor Sandbox (Docker / E2B)"]
        ORS["OpenReward Server (ORS Protocol)"]
    end

    NL_Prompt --> GT
    GT --> Spec
    Spec --> EnvFac
    EnvFac -- "instantiates" --> RolloutEnv["_RolloutEnvironment / HarborEnv"]
    GT --> TCL
    TCL --> VLLM
    VLLM -- "generates" --> NL_Thought
    NL_Thought --> NL_Tool
    NL_Tool -- "executes method" --> RolloutEnv
    RolloutEnv --> OE
    RolloutEnv --> HB
    RolloutEnv --> ORS
    OE --> NL_Obs
    HB --> NL_Obs
    ORS --> NL_Obs
    NL_Obs --> TCL
```
Sources: [docs/source/openenv.md:110-121](), [docs/source/openreward.md:24-52](), [docs/source/harbor.md:38-65]()

---

## Environment Frameworks: OpenEnv, OpenReward, and Harbor

TRL provides native and protocol-based adapters for three major environment ecosystems, all conforming to a compatible `environment_factory` contract:

1. **OpenEnv**: Standardized framework for defining and interacting with environments via WebSocket or HTTP backends. Ideal for games, simulations, and web navigation ([docs/source/openenv.md:1-5]()).
2. **OpenReward**: An open ecosystem built on the Open Reward Standard (ORS), offering a language-agnostic HTTP/SSE protocol for tasks, tools, and sessions ([docs/source/openreward.md:1-5]()).
3. **Harbor**: A framework for running containerized agentic coding and data-analysis tasks in isolated sandboxes (`docker`, `e2b`) with held-out verifiers ([docs/source/harbor.md:1-4]()).

Sources: [docs/source/openenv.md:1-17](), [docs/source/openreward.md:1-12](), [docs/source/harbor.md:1-10]()

---

## Tool-Calling Loops in GRPO

When training agents with `GRPOTrainer`, the trainer executes an internal multi-turn tool-calling loop. When a model generates tool calls alongside or instead of final completions, the trainer intercepts these calls, executes the corresponding methods on the instantiated environment object, collects the text or visual observations, and appends them to the conversation history before prompting the model for the next turn.

**Title: GRPO Tool-Calling Execution Sequence**
```mermaid
graph LR
    subgraph "GRPOTrainer Execution"
        A["Model Generation"] --> B["Parse Tool Calls"]
        B --> C["Execute on Environment Method"]
        C --> D["Append Observation to History"]
        D --> E{Finished or Max Iterations?}
        E -- "No" --> A
        E -- "Yes" --> F["Collect Final Reward"]
    end
```
Sources: [docs/source/openenv.md:114-121](), [trl/experimental/openreward/environment.py:104-143]()

---

## Example Environments and Child Page Navigation

TRL ships with numerous examples spanning text games, math puzzles, web navigation, and coding agents.

| Integration | Example Environments | Description & Key Features |
| :--- | :--- | :--- |
| **OpenEnv** | Echo, Catch, Wordle, Sudoku, 2048, BrowserGym, SQL Agent, CARLA | Multi-turn text games, coordinate puzzles, VLM-based web browsing, and driving simulators ([docs/source/openenv.md:8]()). |
| **OpenReward** | SETA, EndlessTerminals, SWE-rebench-V2 | Protocol-compliant servers exposing shared and task-specific tools ([docs/source/openreward.md:12-105]()). |
| **Harbor** | Bash, Jupyter, Mini-SWE-Agent | Sandboxed container coding tasks with verifiers and external agent loops ([docs/source/harbor.md:40-107](), [examples/async_grpo_harbor/async_grpo_harbor.py:25-50]()). |

### Detailed Child Documentation

- **[OpenEnv Interface and Examples](#14.1)**: Detailed documentation on the `reset`, `step`, and `get_reward` environment interface, tool execution and `tool_mask` handling during GRPO loss calculation, and walkthroughs of text/VLM environments like Wordle, Sudoku, BrowserGym, and CARLA.
- **[Harbor Harnesses and Async Rollouts](#14.2)**: Comprehensive guide to `trl/experimental/harbor` (`_spec`, `_env`), `openenv_harness` integration within `async_grpo`, the lifecycle of `HarnessRolloutWorker`, and setup for `examples/grpo_harbor` and `async_grpo_harbor` launchers.

Sources: [docs/source/openenv.md:1-135](), [docs/source/openreward.md:1-165](), [docs/source/harbor.md:1-171]()

---

# Page: OpenEnv Interface and Examples

# OpenEnv Interface and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/openenv.md](docs/source/openenv.md)
- [examples/async_grpo_harbor/README.md](examples/async_grpo_harbor/README.md)
- [examples/async_grpo_harbor/async_grpo_harbor.py](examples/async_grpo_harbor/async_grpo_harbor.py)
- [examples/async_grpo_harbor/launcher.py](examples/async_grpo_harbor/launcher.py)
- [examples/grpo_browsergym/browsergym_llm.py](examples/grpo_browsergym/browsergym_llm.py)
- [examples/grpo_carla/grpo_carla.py](examples/grpo_carla/grpo_carla.py)
- [examples/grpo_catch/grpo_catch.py](examples/grpo_catch/grpo_catch.py)
- [examples/grpo_echo/grpo_echo.py](examples/grpo_echo/grpo_echo.py)
- [examples/grpo_sql_agent/grpo_sql_agent.ipynb](examples/grpo_sql_agent/grpo_sql_agent.ipynb)
- [examples/grpo_sudoku/grpo_sudoku.ipynb](examples/grpo_sudoku/grpo_sudoku.ipynb)
- [examples/grpo_sudoku/grpo_sudoku.py](examples/grpo_sudoku/grpo_sudoku.py)
- [tests/test_distillation_trainer.py](tests/test_distillation_trainer.py)
- [tests/test_grpo_trainer.py](tests/test_grpo_trainer.py)
- [tests/test_rloo_trainer.py](tests/test_rloo_trainer.py)
- [trl/trainer/distillation_trainer.py](trl/trainer/distillation_trainer.py)
- [trl/trainer/grpo_trainer.py](trl/trainer/grpo_trainer.py)
- [trl/trainer/rloo_trainer.py](trl/trainer/rloo_trainer.py)

</details>



This page explains the integration between TRL and [OpenEnv](https://github.com/openenv/OpenEnv) for training language and vision-language agents using Group Relative Policy Optimization (`GRPOTrainer`). It covers the core environment interface (`reset`, `step`, `get_reward`), tool execution and loss masking (`tool_mask`), and concrete built-in environment implementations.

Sources: [docs/source/openenv.md:1-17](), [trl/trainer/grpo_trainer.py:135-141]()

---

## OpenEnv Environment Interface

TRL integrates with stateful environments via the `environment_factory` parameter in `GRPOTrainer` [docs/source/openenv.md:13-16](). Instead of passing a pre-instantiated environment object, users provide a factory callable (typically a class or `partial`) that instantiates a fresh environment instance per rollout [docs/source/openenv.md:114-116]().

### Core Interface Protocol

The environment interface relies on standard Python protocols and method discovery:

| Component / Method | Role | Technical Implementation Details |
| :--- | :--- | :--- |
| `_SupportsReset` | Protocol Definition | Protocol defining the expected environment lifecycle methods [trl/trainer/grpo_trainer.py:135-137](). |
| `__init__` | Initialization | Must take no arguments (`EnvironmentFactory = Callable[[], _SupportsReset]`), initializing the underlying client or connection [trl/trainer/grpo_trainer.py:139-141](). |
| `reset(**kwargs)` | Episode Start | Called at the start of each rollout. Receives dataset row attributes as `**kwargs` and returns an initial text observation or `None` [docs/source/openenv.md:76-78](). |
| **Tool Methods** | Multi-Turn Interaction | Any public method (not prefixed with `_`) on the environment instance is automatically inspected, converted into a tool schema using its docstring and type hints, and exposed to the model [docs/source/openenv.md:117-118](). |

Sources: [docs/source/openenv.md:58-143](), [trl/trainer/grpo_trainer.py:135-141]()

---

## Tool Execution and `tool_mask` in GRPO

When training agents with `GRPOTrainer`, the trainer manages a multi-turn conversation loop where the policy model alternates between generating text/tool calls and receiving environment observations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt: 'Solve task in environment'"]
        B["Model Generation: Tool Call"]
    end

    subgraph "Code Entity Space (TRL + OpenEnv)"
        C["GRPOTrainer._tool_call_loop"]
        D["EnvironmentFactory.reset()"]
        E["Environment.tool_method()"]
        F["OpenEnv Server/Client"]
    end

    A --> C
    C --> D
    D --> C
    C -- "Tokenizes Prompt" --> B
    B -- "Parses Tool Arguments" --> E
    E -- "HTTP/WebSocket Call" --> F
    F -- "Returns Observation" --> E
    E -- "Appends Role: tool" --> C
```
*Figure 1: Natural Language Space to Code Entity Space mapping for multi-turn OpenEnv execution.*

### Tool Execution Flow
1. **Discovery**: `GRPOTrainer` inspects the object returned by the `EnvironmentFactory` and extracts public methods [docs/source/openenv.md:117-118]().
2. **Generation**: The policy generates text completions containing tool invocations [docs/source/openenv.md:119-120]().
3. **Execution**: The trainer executes the matched tool method on the environment instance, updating internal environment state and fetching observations [docs/source/openenv.md:119-120]().
4. **Masking (`tool_mask`)**: To prevent the trainer from computing loss on environment-generated observations or system-injected tool output tokens, TRL constructs a strict `tool_mask` (or `output_mask`). The loss is restricted exclusively to tokens generated by the policy model, ensuring correct credit assignment for agent decisions [docs/source/openenv.md:52-55]().

Sources: [docs/source/openenv.md:48-61](), [trl/trainer/grpo_trainer.py:135-141]()

---

## Example Environments

TRL includes numerous example launchers demonstrating environment integration across diverse domains.

### 1. Echo (`grpo_echo`)
* **Purpose**: Minimal testing environment where the agent sends a string and the environment echoes it back [docs/source/openenv.md:60-61]().
* **Tool**: `echo(message: str)` [docs/source/openenv.md:80-92]()
* **Reward**: Scaled based on the length or exact match of the echoed string [docs/source/openenv.md:90-95]()

### 2. Catch (`grpo_catch`)
* **Purpose**: OpenSpiel grid-world game where an agent controls a paddle to catch a falling ball [docs/source/openenv.md:29-30]()
* **Tools**: `move(direction)` ("left" or "right"), `stay()`
* **Reward**: +1 for catching the ball, -1 for missing.

### 3. Wordle (`grpo_wordle`)
* **Purpose**: TextArena word-guessing game where the agent must discover a 5-letter secret word in 6 attempts [docs/source/openenv.md:26-28]()
* **Tool**: `guess(word: str)`
* **Feedback**: Color-coded feedback strings (Green/Yellow/Gray) returned as environment observations.

### 4. Sudoku (`grpo_sudoku`)
* **Purpose**: TextArena puzzle game requiring the agent to fill a 9x9 grid adhering to Sudoku constraints [examples/grpo_sudoku/grpo_sudoku.py:25-26]()
* **Tool**: `place(row, col, number)` [examples/grpo_sudoku/grpo_sudoku.py:102-105]()
* **Config**: Supports difficulty tiers (`easy`, `medium`, `hard`) and Docker or Hugging Face Space runtimes [examples/grpo_sudoku/grpo_sudoku.py:121-139]()

### 5. 2048
* **Purpose**: Tile-sliding puzzle environment where the agent merges matching numbers to reach 2048.
* **Tools**: `slide(direction)` ("up", "down", "left", "right").
* **Reward**: Incremental score delta upon successful tile merges.

### 6. BrowserGym (`grpo_browsergym`)
* **Purpose**: Web navigation and task execution environment.
* **Modes**: Supports VLM mode (returning `PIL.Image` screenshots and accessibility trees) and LLM-only mode (text accessibility tree) [docs/source/openenv.md:21-28]()
* **Tools**: `click(bid)`, `fill(bid, text)`, `scroll(direction)` [docs/source/openenv.md:29-30]()

### 7. SQL Agent (`grpo_sql_agent`)
* **Purpose**: Database interaction environment where the agent writes and executes SQL queries to answer natural language questions.
* **Tool**: `execute_sql(query: str)`
* **Reward**: Verification score based on query result correctness against a held-out reference database.

### 8. CARLA (`grpo_carla`)
* **Purpose**: Autonomous driving emergency scenario simulation [examples/grpo_carla/grpo_carla.py:24-26]()
* **Tools**: `observe()`, `emergency_stop()`, `lane_change(direction)` [examples/grpo_carla/grpo_carla.py:131-165]()
* **Multimodal Features**: Returns camera frames (`PIL.Image`) alongside structured scene telemetry [examples/grpo_carla/grpo_carla.py:113-124]()

Sources: [docs/source/openenv.md:1-134](), [examples/grpo_carla/grpo_carla.py:24-165](), [examples/grpo_sudoku/grpo_sudoku.py:25-139]()

---

## Architecture and Data Flow

```mermaid
graph LR
    subgraph "TRL Infrastructure"
        T["GRPOTrainer"]
        C["GRPOConfig"]
        EF["EnvironmentFactory"]
    end

    subgraph "Execution Runtime"
        GEN["Model Generation"]
        PARSE["Tool Call Parser"]
        EXEC["Environment Instance"]
    end

    subgraph "OpenEnv Remote Server"
        RS["env.reset()"]
        ST["env.step()"]
        RW["env.reward"]
    end

    EF -- "Instantiates" --> EXEC
    T -- "Triggers" --> RS
    RS -- "Initial Observation" --> GEN
    GEN -- "Completion Output" --> PARSE
    PARSE -- "Tool Arguments" --> ST
    ST -- "RPC Request" --> EXEC
    EXEC -- "Step Result" --> GEN
    RW -- "Final Score" --> T
```
*Figure 2: Data flow between `GRPOTrainer`, local tool parsing, and remote OpenEnv backends.*

Sources: [docs/source/openenv.md:110-143](), [trl/trainer/grpo_trainer.py:135-141]()

---

# Page: Harbor Harnesses and Async Rollouts

# Harbor Harnesses and Async Rollouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/async_grpo_trainer.md](docs/source/async_grpo_trainer.md)
- [docs/source/harbor.md](docs/source/harbor.md)
- [tests/experimental/test_async_grpo_trainer.py](tests/experimental/test_async_grpo_trainer.py)
- [tests/experimental/test_harbor.py](tests/experimental/test_harbor.py)
- [tests/experimental/test_openenv_tito.py](tests/experimental/test_openenv_tito.py)
- [tests/test_examples_index.py](tests/test_examples_index.py)
- [trl/experimental/async_grpo/async_grpo_config.py](trl/experimental/async_grpo/async_grpo_config.py)
- [trl/experimental/async_grpo/async_grpo_trainer.py](trl/experimental/async_grpo/async_grpo_trainer.py)
- [trl/experimental/async_grpo/async_rollout_worker.py](trl/experimental/async_grpo/async_rollout_worker.py)
- [trl/experimental/async_grpo/openenv_harness.py](trl/experimental/async_grpo/openenv_harness.py)
- [trl/experimental/async_grpo/packing.py](trl/experimental/async_grpo/packing.py)

</details>



This page covers the integration of environment-based training pipelines in TRL via `trl/experimental/harbor` and asynchronous rollout generation via `trl/experimental/async_grpo`. It details the `HarborSpec` and `HarborEnv` components, the `openenv_harness` integration in asynchronous GRPO, the `AsyncRolloutWorker` lifecycle, and example launcher scripts under `examples/grpo_harbor` and `examples/async_grpo_harbor`.

Sources: [docs/source/harbor.md:1-10](), [docs/source/async_grpo_trainer.md:1-20]()

---

## 1. Async Rollout Infrastructure and Architecture

The experimental asynchronous GRPO pipeline (`trl/experimental/async_grpo`) decouples rollout generation from gradient updates [docs/source/async_grpo_trainer.md:13-16](). While standard GRPO executes generation and training sequentially, `AsyncGRPOTrainer` utilizes a background producer-consumer model where an `AsyncRolloutWorker` continuously streams completions from a vLLM server, computes rewards, and pushes finished samples into a queue consumed by the main training loop [docs/source/async_grpo_trainer.md:19-27]().

### Component Interaction Diagram

The following diagram bridges the natural language concepts to the underlying code entities governing async rollouts and weight synchronization:

**Async GRPO Component Interaction**
```mermaid
graph TD
    subgraph "TrainingProcess"
        A["AsyncGRPOTrainer"] -- "manages" --> B["AsyncRolloutWorker"]
        A -- "pulls samples" --> C["RolloutQueueDataset"]
        C -- "wraps" --> D["rollout_buffer"]
    end

    subgraph "RolloutLoop"
        B -- "HTTP POST" --> E["VLLMClient"]
        E -- "Logprobs+Text" --> B
        B -- "executes" --> F["_SupportsReset"]
        F -- "Observation" --> B
        B -- "scores" --> G["RewardFunc"]
        G -- "RolloutSample" --> D
    end

    subgraph "WeightSynchronization"
        A -- "send_weights" --> H["WeightTransferClient"]
        H -- "NCCL P2P" --> E
    end
```
Sources: [trl/experimental/async_grpo/async_grpo_trainer.py:169-176](), [trl/experimental/async_grpo/async_rollout_worker.py:80-86]()

---

## 2. Harbor Harnesses (`trl/experimental/harbor`)

[Harbor](https://www.harborframework.com) is a sandbox-based evaluation and agentic training framework that decouples tasks, harnesses (agent loops), and sandbox backends [docs/source/harbor.md:1-4](). TRL's integration under `trl.experimental.harbor` exposes `HarborSpec` to wire Harbor task suites directly into TRL trainer slots [docs/source/harbor.md:7-38]().

### HarborSpec and Dataset Mapping

`HarborSpec` lazily resolves a task dataset and bridges it to three trainer arguments:
1. **`train_dataset`**: Resolves local or Hugging Face task directories into a `datasets.Dataset` containing `prompt`, `task_dir`, `task_index`, and metadata extracted from `task.toml` [docs/source/harbor.md:67-77]().
2. **`environment_factory`**: Returns a zero-argument callable generating a fresh `HarborEnv` instance per rollout [docs/source/harbor.md:61-64]().
3. **`reward_funcs`**: Outcome-based reward functions (`_outcome_reward_func`) that query the Harbor verifier's scalar output [docs/source/harbor.md:65-66]() [tests/experimental/test_harbor.py:117-129]().

### External vs. Installed Agents

Harbor supports *external* agents (running outside the container and driving interactions via `exec`) and *installed* agents (headless binaries running inside container images) [docs/source/harbor.md:86-93](). TRL exclusively supports the **external-agent pattern** because policy models under RL training must generate turns step-by-step so the trainer can capture token IDs, log-probabilities, and apply loss masks [docs/source/harbor.md:93-94]().

Sources: [trl/experimental/harbor/_spec.py:1](), [docs/source/harbor.md:36-94]()

---

## 3. OpenEnv Harness and Rollout Loops (`openenv_harness.py`)

The `openenv_harness` module (`trl/experimental/async_grpo/openenv_harness.py`) provides `_HarnessRolloutLoop`, an extension of `_AsyncRolloutLoop` that delegates generation turns to OpenEnv sessions rather than standard TRL completion loops [trl/experimental/async_grpo/openenv_harness.py:98-102]().

### Harness Rollout Data Flow

The following diagram maps the OpenEnv harness execution path from session initialization to trace capture and dataset ingestion:

**Harness Rollout Loop Code Entities**
```mermaid
graph LR
    subgraph "SessionManagement"
        A["ResourceSessionFactory"] -- "creates" --> B["TrainableSession"]
        B -- "runs step" --> C["HarnessAdapter"]
    end

    subgraph "TraceIngestion"
        C -- "TrainingTrace" --> D["_turns_from_training_trace"]
        D -- "TurnRecord" --> E["_SampleBuilder"]
        E -- "TrainingSequence" --> F["_chain_to_sequences"]
    end

    subgraph "OutcomeScoring"
        B -- "verify()" --> G["VerifyResult"]
        G -- "env_reward" --> H["HarnessRolloutOutcome"]
    end
```
Sources: [trl/experimental/async_grpo/openenv_harness.py:98-154](), [tests/experimental/test_openenv_tito.py:50-63]()

### Key Classes and Functions
- `_HarnessRolloutLoop`: Executes OpenEnv sessions across a `ThreadPoolExecutor` pool, intercepting trace logs, tool failure metrics, and environment correctness scores [trl/experimental/async_grpo/openenv_harness.py:106-171]().
- `HarnessRolloutOutcome`: Data structure holding `env_reward`, `completion` messages, execution `trace`, and tool usage statistics [trl/experimental/async_grpo/openenv_harness.py:60-68]().
- `_tools_to_schema`: Converts OpenEnv tool definitions (MCP specifications) into OpenAI function schemas expected by `apply_chat_template` [trl/experimental/async_grpo/openenv_harness.py:70-80]().

Sources: [trl/experimental/async_grpo/openenv_harness.py:55-171](), [tests/experimental/test_openenv_tito.py:15-60]()

---

## 4. Rollout Worker Lifecycle and Tree Packing

The `AsyncRolloutWorker` runs in a separate child process, executing generation calls and managing token buffers [docs/source/async_grpo/async_grpo_trainer.py:118-138]() [docs/source/async_grpo_trainer.md:25-31]().

### Tree Attention and Trie Packing
To maximize training throughput during multi-turn agentic rollouts that share common system prompts or prefix conversation turns, TRL utilizes tree-structured packing (`trl/experimental/async_grpo/packing.py`) [trl/experimental/async_grpo/packing.py:28-47]().
- `TreeRow`: Folds multiple samples into a prefix trie so tokens shared across rollouts are forwarded only once in the decoder [trl/experimental/async_grpo/packing.py:28-36]().
- `TreeRow.fits`: Validates whether adding a sample keeps unique token consumption and trained token volume within budget [trl/experimental/async_grpo/packing.py:59-69]().
- `TreeRow.pack`: Lays out the trie in DFS pre-order, generating segment boundaries and token indices for attention masks [trl/experimental/async_grpo/packing.py:99-125]().

### Staleness and Weight Transfer
- **Staleness Filtering**: Samples generated by older policy snapshots are evaluated against `max_staleness`; if the lag exceeds the threshold, the sample is discarded to maintain importance sampling validity [docs/source/async_grpo_trainer.md:41-49]().
- **NCCL Weight Transfer**: Weights are synchronized between the trainer and the vLLM server at intervals defined by `weight_sync_steps` using direct GPU-to-GPU transfer [docs/source/async_grpo_trainer.md:39]().

Sources: [trl/experimental/async_grpo/async_rollout_worker.py:80-180](), [trl/experimental/async_grpo/packing.py:28-125]()

---

## 5. Launchers and Examples (`examples/grpo_harbor` and `examples/async_grpo_harbor`)

Reference launcher scripts for training with Harbor suites and asynchronous rollouts are located under `examples/grpo_harbor` and `examples/async_grpo_harbor`.

### Example Configurations
- **Harness Subclasses**: Custom tool surfaces like `JupyterEnv` (stateful Python kernel + shell tool) reside under `examples/grpo_harbor/harnesses/` [docs/source/harbor.md:106-107]().
- **Launcher Execution**: Training scripts initialize a `HarborSpec` pointing to a task suite dataset, configure `GRPOConfig` or `AsyncGRPOConfig` parameters (such as `max_tool_calling_iterations` and `num_generations`), and invoke `trainer.train()` [docs/source/harbor.md:40-59]().

Sources: [docs/source/harbor.md:100-108](), [tests/test_examples_index.py:23-30]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/community_tutorials.md](docs/source/community_tutorials.md)
- [docs/source/jobs_training.md](docs/source/jobs_training.md)
- [docs/source/lora_without_regret.md](docs/source/lora_without_regret.md)
- [examples/README.md](examples/README.md)

</details>



The purpose of this page is to provide a high-level overview of the example scripts, notebooks, dataset preparation utilities, and community tutorials available in the `examples/` and `scripts/` directories of the TRL codebase. These resources guide users through standard fine-tuning, preference optimization, reinforcement learning, and advanced agentic training flows.

For detailed documentation, refer to the child pages:
- Training Script Examples: [Training Script Examples](#15.1)
- Dataset Preparation Utilities: [Dataset Preparation Utilities](#15.2)
- Community Tutorials and Guides: [Community Tutorials and Guides](#15.3)

---

## Overview of Resources

TRL provides a multi-tier resource architecture spanning local Python scripts, Hugging Face Jobs, Jupyter notebooks, and dataset utilities [docs/source/jobs_training.md:47-61](), [docs/source/lora_without_regret.md:70-88](). These resources map high-level user intentions to concrete TRL code entities and execution runtimes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_JOBS["HuggingFaceJobs"]
        NL_TUTORIALS["CommunityTutorials"]
    end

    subgraph "CodeEntitySpace"
        CE_RUN["huggingface_hub.run_uv_job"]
        CE_SFT["trl.SFTTrainer"]
        CE_GRPO["trl.GRPOTrainer"]
        CE_PEFT["peft.LoraConfig"]
    end

    NL_JOBS --> CE_RUN
    CE_RUN --> CE_SFT
    NL_TUTORIALS --> CE_SFT
    NL_TUTORIALS --> CE_GRPO
    CE_GRPO --> CE_PEFT
```
Sources: [docs/source/jobs_training.md:47-61](), [docs/source/lora_without_regret.md:39-44]()

### Resource Categories

| Resource Category | Path / Location | Target Environment & Purpose |
| :--- | :--- | :--- |
| **Training Scripts** | `examples/scripts/` | Multi-GPU, SLURM, and Hugging Face Jobs execution [docs/source/jobs_training.md:30-41]() |
| **Notebooks** | `examples/notebooks/` | Interactive Google Colab and single-GPU experimentation [docs/source/community_tutorials.md:11-20]() |
| **Dataset Utils** | `examples/datasets/` | Preprocessing pipelines for raw data formatting [examples/README.md:10-10]() |
| **Guides & Tutorials** | `docs/source/` | Conceptual deep dives, migration guides, and user manuals [docs/source/community_tutorials.md:1-5]() |

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_GUIDES["DocumentationGuides"]
        NL_DATA["DatasetPipelines"]
    end

    subgraph "CodeEntitySpace"
        CE_CFG["trl.SFTConfig"]
        CE_DATA["datasets.load_dataset"]
        CE_TRAIN["trl.GRPOTrainer"]
    end

    NL_GUIDES --> CE_CFG
    NL_GUIDES --> CE_TRAIN
    NL_DATA --> CE_DATA
```
Sources: [docs/source/community_tutorials.md:11-20](), [docs/source/lora_without_regret.md:38-40]()

Sources: [docs/source/community_tutorials.md:11-20](), [docs/source/lora_without_regret.md:38-40](), [docs/source/jobs_training.md:30-41]()

---

## Training Script Examples Overview

Canonical training scripts for algorithms such as SFT, DPO, and GRPO are maintained to support robust distributed execution via `accelerate` and `deepspeed` [examples/README.md:1-10](). These scripts adhere to strict conventions, declaring dependencies directly via script headers and integrating configuration parsers [examples/README.md:5-10]().

For detailed documentation on canonical directories like `gspo_math`, `rloo_math`, `sdpo_math`, `xtoken`, and launch mechanisms, see [Training Script Examples](#15.1).

Sources: [examples/README.md:1-10]()

---

## Dataset Preparation Utilities Overview

TRL supplies a robust suite of dataset preparation scripts under `examples/datasets/` and `scripts/` to transform raw inputs (such as preference pairs, tool-calling datasets, or conversational logs) into structures consumable by `_BaseTrainer` subclasses [examples/README.md:1-10](). 

For full details on data generation utilities, chat template formatters, and preference collators, see [Dataset Preparation Utilities](#15.2).

Sources: [examples/README.md:1-10]()

---

## Community Tutorials and Guides Overview

The documentation features numerous community-contributed tutorials and integration guides detailing specialized training tasks [docs/source/community_tutorials.md:1-5]()—ranging from LoRA configuration strategies [docs/source/lora_without_regret.md:1-5]() to managed cloud execution via Hugging Face Jobs [docs/source/jobs_training.md:1-5]().

For pointers to community cookbooks, model usage guides, and migration documents, see [Community Tutorials and Guides](#15.3).

Sources: [docs/source/community_tutorials.md:1-5](), [docs/source/jobs_training.md:1-5](), [docs/source/lora_without_regret.md:1-5]()

---

# Page: Training Script Examples

# Training Script Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/accelerate_configs/deepspeed_zero1.yaml](examples/accelerate_configs/deepspeed_zero1.yaml)
- [examples/accelerate_configs/deepspeed_zero2.yaml](examples/accelerate_configs/deepspeed_zero2.yaml)
- [examples/accelerate_configs/deepspeed_zero3.yaml](examples/accelerate_configs/deepspeed_zero3.yaml)
- [examples/accelerate_configs/multi_gpu.yaml](examples/accelerate_configs/multi_gpu.yaml)
- [examples/async_distillation_math/async_distillation_math.py](examples/async_distillation_math/async_distillation_math.py)
- [examples/async_distillation_math/async_distillation_mopd.py](examples/async_distillation_math/async_distillation_mopd.py)
- [examples/async_grpo_math/async_grpo_lora_math.py](examples/async_grpo_math/async_grpo_lora_math.py)
- [examples/async_grpo_math/async_grpo_math.py](examples/async_grpo_math/async_grpo_math.py)
- [examples/dpo_reduce_hallucinations/dpo_reduce_hallucinations.py](examples/dpo_reduce_hallucinations/dpo_reduce_hallucinations.py)
- [examples/gold_chatbot_arena/gold_chatbot_arena.py](examples/gold_chatbot_arena/gold_chatbot_arena.py)
- [examples/gold_qwen3_vl/gold_qwen3_vl.py](examples/gold_qwen3_vl/gold_qwen3_vl.py)
- [examples/grpo_2048/grpo_2048.py](examples/grpo_2048/grpo_2048.py)
- [examples/sft_beam/sft_beam.py](examples/sft_beam/sft_beam.py)
- [examples/sft_beam/sft_beam.slurm](examples/sft_beam/sft_beam.slurm)
- [examples/xtoken/build_projection_matrix.py](examples/xtoken/build_projection_matrix.py)
- [examples/xtoken/reapply_exact_map.py](examples/xtoken/reapply_exact_map.py)
- [examples/xtoken/sort_and_cut_projection_matrix.py](examples/xtoken/sort_and_cut_projection_matrix.py)
- [examples/xtoken/xtoken.py](examples/xtoken/xtoken.py)
- [scripts/generate_tiny_models/for_causal_lm/beam_for_causal_lm.py](scripts/generate_tiny_models/for_causal_lm/beam_for_causal_lm.py)

</details>



## Purpose and Scope

This page documents canonical training script examples and directory layouts provided under the `examples/` directory in TRL. These examples serve as self-contained reference implementations for advanced post-training pipelines—including cross-tokenizer distillation (`xtoken`), knowledge distillation variants (`gold_chatbot_arena`), memory-efficient large-scale supervised fine-tuning (`sft_beam`), mathematical reasoning alignment (`rloo_math`, `gspo_math`, `sdpo_math`), and production-grade distributed infrastructure configurations via Accelerate and SLURM. Each folder is structured with script headers, inline configurations, and dedicated launchers designed to run either standalone or via cluster job schedulers.

Sources: `examples/README.md:1-11()`, `examples/xtoken/xtoken.py:1-46()`, `examples/gold_chatbot_arena/gold_chatbot_arena.py:1-60()`

---

## X-Token and GOLD Pipelines (`xtoken`, `gold_chatbot_arena`)

The `xtoken` and `gold_chatbot_arena` directories implement cross-tokenizer distillation and Generalized On-Policy Distillation (GOLD) pipelines where student models with distinct tokenizers are aligned against teacher models.

### Cross-Tokenizer Pipeline (`xtoken`)
The `xtoken` pipeline bridges differing tokenizers between student and teacher models by constructing a dense top-$k$ projection matrix $W \in \mathbb{R}^{V_s \times V_t}$ [examples/xtoken/build_projection_matrix.py:15-34()]. The pipeline executes in three stages:
1. **Projection Matrix Construction**: `build_projection_matrix.py` re-tokenizes student vocabulary items using the teacher tokenizer, applying exponential-decay weight distributions across multi-token alignments and filtering out special tokens [examples/xtoken/build_projection_matrix.py:89-180()].
2. **Exact Map Reapplication**: `reapply_exact_map.py` overwrites exact-match rows with one-hot assignments (likelihood $1.0$ at matching teacher IDs, sentinel `-1` and weight `0.0` elsewhere) to prevent loss during normalization [examples/xtoken/reapply_exact_map.py:15-34()].
3. **Sorting, Cutting, and Sinkhorn Normalization**: `sort_and_cut_projection_matrix.py` sorts rows by descending weight, trims to `new_top_k`, applies `_sinkhorn_one_dim` row normalization, and serializes the result [examples/xtoken/sort_and_cut_projection_matrix.py:15-64()].

The training script `examples/xtoken/xtoken.py` loads this matrix via `GOLDConfig.xtoken_projection_matrix_path` and initializes `GOLDTrainer` [examples/xtoken/xtoken.py:35-52()].

### Chatbot Arena GOLD Fine-Tuning (`gold_chatbot_arena`)
`gold_chatbot_arena.py` implements raw text splitting and distillation using `GOLDTrainer` [examples/gold_chatbot_arena/gold_chatbot_arena.py:82-100()]. It parses arguments via `TrlParser` supporting `ScriptArguments`, `GOLDConfig`, and `ModelConfig` [examples/gold_chatbot_arena/gold_chatbot_arena.py:104-105()]. Raw dataset text is partitioned into a 75% prompt and 25% completion split via `split_text_for_gold` before feeding into the student-teacher distillation loop [examples/gold_chatbot_arena/gold_chatbot_arena.py:82-100()].

**Natural Language to Code Entity: X-Token and GOLD Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cross-Tokenizer Projection"]
        B["Exact Match Reapplication"]
        C["Sinkhorn Normalization"]
        D["Student-Teacher Distillation"]
    end

    subgraph "Code Entity Space"
        A1["examples/xtoken/build_projection_matrix.py"]
        B1["examples/xtoken/reapply_exact_map.py"]
        C1["examples/xtoken/sort_and_cut_projection_matrix.py::_sinkhorn_one_dim"]
        D1["trl.experimental.gold.GOLDTrainer"]
        D2["examples/gold_chatbot_arena/gold_chatbot_arena.py::split_text_for_gold"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- D2
```
Sources: `examples/xtoken/xtoken.py:35-108()`, `examples/xtoken/build_projection_matrix.py:15-74()`, `examples/xtoken/reapply_exact_map.py:53-92()`, `examples/xtoken/sort_and_cut_projection_matrix.py:48-64()`, `examples/gold_chatbot_arena/gold_chatbot_arena.py:82-100()`

---

## Advanced Supervised Fine-Tuning (`sft_beam`, `tail_sft_gsm8k`, `sft_muse_spark_open`)

Advanced SFT examples focus on training large mixture-of-experts (MoE) architectures and specialized reasoning traces with padding-free sequence packing.

### Beam Supervised Fine-Tuning (`sft_beam`)
`examples/sft_beam/sft_beam.py` demonstrates parameter-efficient fine-tuning (LoRA) of the `reflection/Beam-1.0-501B-A23B` MoE model on an 8-GPU node [examples/sft_beam/sft_beam.py:27-42()]. 
- **Distributed Configuration**: Utilizes `DistributedConfig(fsdp_size=8, ep_size=8)` to split expert parameters across 8 GPUs while sharding remaining weights [examples/sft_beam/sft_beam.py:56()].
- **Padding-Free Packing**: Enables `packing=True` with `SFTConfig` which invokes `bfd` packing to flatten batches and pass explicit `position_ids` [examples/sft_beam/sft_beam.py:48-65()].
- **Assistant-Only Loss**: Sets `assistant_only_loss=True` to compute gradients exclusively over model reasoning traces and response tokens [examples/sft_beam/sft_beam.py:66-67()].

Sources: `examples/sft_beam/sft_beam.py:27-81()`, `examples/sft_beam/sft_beam.slurm:1-10()`

---

## Math and Reinforcement Learning Examples (`rloo_math`, `gspo_math`, `sdpo_math`)

Mathematical reasoning examples (`rloo_math`, `gspo_math`, `sdpo_math`, and async math variants) apply on-policy reinforcement learning and self-distillation algorithms to verify step-by-step reasoning chains.

### RLOO Math and Policy Optimization
The `rloo_math` and async math pipelines utilize `RLOOTrainer` and `AsyncGRPOTrainer` to perform leave-one-out baseline estimation and decoupled generation rollout queuing.
- **RepeatSampler & Batching**: RL trainers rely on `RepeatSampler` to buffer generation outputs across multiple rollouts.
- **Advantage Normalization**: Configuration parameters such as `normalize_advantages` stabilize gradient updates across prompt groups.

**Natural Language to Code Entity: RL and Distillation Training Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Leave-One-Out Baseline"]
        B["Group Relative Advantage"]
        C["Self-Distillation Objective"]
        D["Asynchronous Rollout Queuing"]
    end

    subgraph "Code Entity Space"
        A1["trl.trainer.rloo_trainer.RLOOTrainer"]
        B1["trl.trainer.grpo_trainer.GRPOTrainer"]
        C1["trl.experimental.sdpo.SDPOTrainer"]
        D1["trl.experimental.async_grpo.AsyncGRPOTrainer"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
```
Sources: `examples/async_grpo_math/async_grpo_math.py:1-40()`, `examples/async_distillation_math/async_distillation_math.py:1-35()`

---

## Distributed Infrastructure: Accelerate Configs and SLURM Launchers

TRL provides pre-configured infrastructure templates for single-node and multi-node training clusters.

### Accelerate Configurations
Located in `examples/accelerate_configs/`, these YAML files define distributed training parameters for DeepSpeed ZeRO stages and multi-GPU setups:
- `deepspeed_zero1.yaml`: ZeRO Stage 1 optimizer state partitioning [examples/accelerate_configs/deepspeed_zero1.yaml:1-21()].
- `deepspeed_zero2.yaml`: ZeRO Stage 2 gradient and optimizer state partitioning [examples/accelerate_configs/deepspeed_zero2.yaml:1-22()].
- `deepspeed_zero3.yaml`: ZeRO Stage 3 parameter, gradient, and optimizer state partitioning with `zero3_init_flag: true` and `zero3_save_16bit_model: true` [examples/accelerate_configs/deepspeed_zero3.yaml:1-23()].

### SLURM Launchers
Job scripts such as `examples/sft_beam/sft_beam.slurm` configure resource allocation for cluster schedulers:
```bash
#!/bin/bash
# Submit from this directory: sbatch sft_beam.slurm
#SBATCH --nodes=1
#SBATCH --gres=gpu:8
#SBATCH --ntasks-per-node=1
#SBATCH --mem=0
#SBATCH --time=02:00:00

torchrun --nproc_per_node 8 "$SLURM_SUBMIT_DIR/sft_beam.py"
```
Sources: `examples/accelerate_configs/deepspeed_zero1.yaml:1-21()`, `examples/accelerate_configs/deepspeed_zero2.yaml:1-22()`, `examples/accelerate_configs/deepspeed_zero3.yaml:1-23()`, `examples/sft_beam/sft_beam.slurm:1-10()`

---

# Page: Dataset Preparation Utilities

# Dataset Preparation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MIGRATION.md](MIGRATION.md)
- [examples/datasets/hh-rlhf-helpful-base.py](examples/datasets/hh-rlhf-helpful-base.py)
- [examples/datasets/lm-human-preferences-descriptiveness.py](examples/datasets/lm-human-preferences-descriptiveness.py)
- [examples/datasets/lm-human-preferences-sentiment.py](examples/datasets/lm-human-preferences-sentiment.py)
- [examples/datasets/rlaif-v.py](examples/datasets/rlaif-v.py)
- [examples/datasets/tldr.py](examples/datasets/tldr.py)
- [examples/datasets/tldr_preference.py](examples/datasets/tldr_preference.py)
- [examples/datasets/ultrafeedback-prompt.py](examples/datasets/ultrafeedback-prompt.py)
- [examples/datasets/ultrafeedback.py](examples/datasets/ultrafeedback.py)
- [scripts/generate_harmony_dataset.py](scripts/generate_harmony_dataset.py)
- [scripts/generate_toolcall_dataset.py](scripts/generate_toolcall_dataset.py)
- [scripts/generate_zen_dataset.py](scripts/generate_zen_dataset.py)
- [tests/test_data_utils.py](tests/test_data_utils.py)
- [trl/data_utils.py](trl/data_utils.py)

</details>



TRL provides a comprehensive suite of utilities for preparing datasets across various post-training paradigms, including Supervised Fine-Tuning (SFT), Direct Preference Optimization (DPO), Vision-Language Modeling (VLM), and tool-calling. These utilities bridge the gap between raw data sources and the structured formats required by `_BaseTrainer` and algorithm-specific trainers.

Sources: [`trl/data_utils.py:1-25]()

## Core Data Utilities (`trl/data_utils.py`)

The `trl/data_utils.py` module contains high-level functions for transforming, inspecting, and validating datasets. These functions handle conversational detection, chat template application, and multimodal message structuring.

### Key Functions and Implementation

*   `prepare_multimodal_messages`: Converts messages into a structured multimodal format and injects provided PIL images into message content blocks [trl/data_utils.py:32-73]().
*   `is_conversational`: Inspects a data entry to determine if it uses a conversational schema (e.g., containing `"prompt"`, `"chosen"`, `"rejected"`, `"completion"`, or `"messages"`) [trl/data_utils.py:126-155]().

### Data Flow: Raw to Trainer-Ready

The following diagram illustrates how raw input data traverses `trl/data_utils.py` primitives to produce trainer-compatible formats.

**Data Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RawDataset(JSON/CSV)"]
    end

    subgraph "trl/data_utils.py"
        B["is_conversational(example)"]
        C["prepare_multimodal_messages(messages, images)"]
    end

    subgraph "Code Entity Space"
        D["SFTTrainer"]
        E["DPOTrainer"]
        F["DataCollatorForVisionLanguageModeling"]
    end

    A --> B
    B -- "Conversational" --> D
    A --> C
    C -- "StructuredBlocks" --> F
    A -- "Preferences" --> E
```
Sources: [`trl/data_utils.py:32-155](), [`tests/test_data_utils.py:24-38]()

---

## Example Dataset Scripts (`examples/datasets/`)

TRL includes specialized conversion scripts under `examples/datasets/` that ingest public benchmarks and export standardized TRL-compatible formats.

### Preference and Prompt Datasets

*   **`tldr_preference.py`**: Ingests the OpenAI `summarize_from_feedback` dataset, parsing Reddit and CNN/DailyMail batches in `to_preference(example)` to emit standard preference dictionaries (`prompt`, `chosen`, `rejected`) [examples/datasets/tldr_preference.py:50-65]().
*   **`ultrafeedback.py`**: Filters `openbmb/UltraFeedback` by target model names and aspects (e.g., `helpfulness`), converting numeric ratings into binary labels via `to_unpaired_preference(example, model_name, aspect)` [examples/datasets/ultrafeedback.py:87-94]().
*   **`ultrafeedback-prompt.py`**: Extracts prompt-only conversational structures from `openbmb/UltraFeedback` while filtering out excessively long prompts (`drop_long_prompt`) [examples/datasets/ultrafeedback-prompt.py:50-59]().
*   **`hh-rlhf-helpful-base.py`**: Cleans Anthropic's `hh-rlhf` dataset via `extract_dialogue(example)`, using `common_start` to isolate prompts from chosen/rejected completions [examples/datasets/hh-rlhf-helpful-base.py:49-92]().
*   **`rlaif-v.py`**: Prepares visual preference datasets (`openbmb/RLAIF-V-Dataset`) by mapping questions and images into structured multimodal conversational messages (`to_conversational`) [examples/datasets/rlaif-v.py:50-60]().
*   **`tldr.py`**: Formats OpenAI's filtered Reddit TL;DR dataset into prompt-completion pairs [examples/datasets/tldr.py:50-54]().
*   **`lm-human-preferences-sentiment.py` & `lm-human-preferences-descriptiveness.py`**: Process offline JSON dumps from OpenAI's `lm-human-preferences` to build sentiment and descriptiveness preference datasets using `AutoTokenizer` [examples/datasets/lm-human-preferences-sentiment.py:50-59](), [examples/datasets/lm-human-preferences-descriptiveness.py:51-64]().

**Dataset Preparation Logic**
```mermaid
graph LR
    subgraph "External Sources"
        R1["OpenAI/summarize_from_feedback"]
        R2["openbmb/UltraFeedback"]
        R3["Anthropic/hh-rlhf"]
        R4["openbmb/RLAIF-V-Dataset"]
    end

    subgraph "Dataset Scripts"
        S1["examples/datasets/tldr_preference.py"]
        S2["examples/datasets/ultrafeedback.py"]
        S3["examples/datasets/hh-rlhf-helpful-base.py"]
        S4["examples/datasets/rlaif-v.py"]
    end

    subgraph "TRL Internal Format"
        F1["Preference (prompt/chosen/rejected)"]
        F2["Conversational Multimodal"]
    end

    R1 --> S1 --> F1
    R2 --> S2 --> F1
    R3 --> S3 --> F1
    R4 --> S4 --> F2
```
Sources: [`examples/datasets/tldr_preference.py:50-65](), [`examples/datasets/ultrafeedback.py:87-94](), [`examples/datasets/hh-rlhf-helpful-base.py:49-92](), [`examples/datasets/rlaif-v.py:50-60]()

---

## Synthetic Dataset Generation Scripts (`scripts/`)

TRL provides builder scripts under `scripts/` to generate controlled test datasets.

### Zen Datasets (`scripts/generate_zen_dataset.py`)
`scripts/generate_zen_dataset.py` constructs deterministic test datasets based on the Zen of Python. It defines several configurations (`standard_language_modeling`, `standard_prompt_only`, `standard_prompt_completion`, `standard_preference`) via `Dataset.from_dict` and splits them using `train_test_split` [scripts/generate_zen_dataset.py:49-152]().

### Tool-Calling Datasets (`scripts/generate_toolcall_dataset.py`)
`scripts/generate_toolcall_dataset.py` creates conversational datasets containing synthetic tool interactions [scripts/generate_toolcall_dataset.py:50-184]().
*   Defines mock functions like `start_timer`, `get_current_time`, and `control_light` [scripts/generate_toolcall_dataset.py:51-125]().
*   Extracts JSON schemas using `transformers.utils.get_json_schema` [scripts/generate_toolcall_dataset.py:153-160]().
*   Builds multi-turn conversational records where assistant turns specify `tool_calls` and tool turns return raw execution results [scripts/generate_toolcall_dataset.py:163-182]().

Sources: [`scripts/generate_zen_dataset.py:49-152](), [`scripts/generate_toolcall_dataset.py:50-184]()

---

## Multimodal Message Preparation Details

For Vision-Language Models, `prepare_multimodal_messages` strictly manages image placement and role constraints:

1.  **Role Verification**: Asserts that each message role belongs to `{"system", "user", "assistant", "tool"}` [trl/data_utils.py:81-94]().
2.  **Placeholder Insertion**: Automatically injects `{"type": "image"}` dictionaries into the first user message when given raw string content and an accompanying `images` list [trl/data_utils.py:82-85]().
3.  **Count Validation**: Verifies that the number of unfilled image placeholders matches the length of the provided `images` list before assignment [trl/data_utils.py:97-106]().

Sources: [`trl/data_utils.py:74-123](), [`tests/test_data_utils.py:46-123]()

---

# Page: Community Tutorials and Guides

# Community Tutorials and Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/community_tutorials.md](docs/source/community_tutorials.md)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/jobs_training.md](docs/source/jobs_training.md)
- [docs/source/lora_without_regret.md](docs/source/lora_without_regret.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [docs/source/use_model.md](docs/source/use_model.md)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)

</details>



This page serves as a technical hub and navigational guide for TRL's auxiliary documentation guides, community-contributed tutorials, cloud execution patterns, optimization guidelines (such as "LoRA Without Regret"), post-training inference workflows, and migration paths. It bridges high-level conceptual guides with concrete implementation entrypoints across the codebase.

---

## 1. Community Tutorials and External Resources

Community tutorials created by active contributors and Hugging Face engineers provide practical, end-to-end recipes for specialized tasks, reinforcement learning pipelines, vision-language model alignment, and structured generation. These materials complement the core API documentation by demonstrating how trainers like `GRPOTrainer` [trl/trainer/base_trainer.py:41-41]() and `SFTTrainer` [trl/trainer/base_trainer.py:45-45]() are applied in real-world scenarios.

The community tutorials are cataloged across language modeling and vision-language model tasks, providing direct integration with Google Colab and the Hugging Face Cookbook [docs/source/community_tutorials.md:1-49]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""Efficient Online GRPO with vLLM""] --> B[""Fine-tuning Llama for Reasoning""]
        C[""Vision-Language Model Visual QA""] --> D[""Multimodal ChartQA & SEO Descriptions""]
    end
    subgraph "CodeEntitySpace"
        E["trl.GRPOTrainer"]
        F["trl.SFTTrainer"]
        G["trl.rewards.reasoning_accuracy_reward"]
    end
    A --> E
    B --> E
    C --> F
    D --> F
    B --> G

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Mapping community tutorial tasks to core TRL code entities.*

**Sources:** `docs/source/community_tutorials.md:1-49`

---

## 2. Training with Hugging Face Jobs

Hugging Face Jobs enables on-demand cloud execution of TRL training scripts on managed GPU instances with pay-as-you-go billing [docs/source/jobs_training.md:1-16](). Jobs integrates with `uv` for inline script dependency declaration and remote execution [docs/source/jobs_training.md:30-41]().

### Script Headers and Dependency Management

TRL training scripts use `uv` script headers to declare required packages directly within the file, allowing Hugging Face Jobs to automatically provision dependencies before launching the trainer [docs/source/jobs_training.md:86-96]().

```python
# /// script
# dependencies = [
#     "trl",
#     "peft",
# ]
#
# [tool.hf-jobs]
# flavor = "a10g-small"
# timeout = "30m"
# secrets = ["HF_TOKEN"]
# ///
```
*Code Snippet 1: Job specification header format [docs/source/jobs_training.md:148-160]().*

### Launch Options and Tracking

Jobs can be executed from the CLI or via the Python SDK (`huggingface_hub.run_uv_job`), passing hardware flavors, timeout limits, and telemetry/logging environment variables such as Trackio or Weights & Biases [docs/source/jobs_training.md:47-62, 84]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H[""Launch Job with UV Runner""] --> I[""Stream Logs & Monitor Loss Curves""]
    end
    subgraph "CodeEntitySpace"
        J["huggingface_hub.run_uv_job"]
        K["trl.scripts.sft.py"]
        L["trl.SFTTrainer"]
    end
    H --> J
    J --> K
    K --> L

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Execution flow for Hugging Face Jobs.*

**Sources:** `docs/source/jobs_training.md:1-161`

---

## 3. LoRA Without Regret

Recent findings by Schulman et al. (2025) demonstrate that LoRA can match full fine-tuning performance when hyper-parameters are configured aggressively, while consuming significantly less compute [docs/source/lora_without_regret.md:1-4](). TRL provides first-class support for these configurations across both Supervised Fine-Tuning and Reinforcement Learning (`GRPOTrainer`) [docs/source/lora_without_regret.md:20-177]().

### Recommended LoRA Hyperparameters

To achieve full fine-tuning parity without performance degradation, higher rank dimensions and target module expansions are recommended:

* **Rank (`r`)**: `256` (or higher depending on capacity) [docs/source/lora_without_regret.md:44]()
* **Alpha (`lora_alpha`)**: `16` [docs/source/lora_without_regret.md:44]()
* **Target Modules (`target_modules`)**: `"all-linear"` [docs/source/lora_without_regret.md:44]()
* **Learning Rate**: Scaled appropriately for adapter stability (e.g., `2e-4` for SFT, `5e-5` for GRPO) [docs/source/lora_without_regret.md:47, 158]()

```python
from peft import LoraConfig
from trl import SFTTrainer, SFTConfig

peft_config = LoraConfig(
    r=256,
    lora_alpha=16,
    target_modules="all-linear"
)

training_args = SFTConfig(
    learning_rate=2e-4,
    per_device_train_batch_size=1,
    gradient_accumulation_steps=4,
    num_train_epochs=1,
)
```
*Code Snippet 2: LoRA Without Regret configuration pattern [docs/source/lora_without_regret.md:39-52]().*

**Sources:** `docs/source/lora_without_regret.md:1-190`

---

## 4. Post-Training Model Usage and Inference

Once training concludes via `SFTTrainer`, `DPOTrainer`, or other TRL estimators, the resulting artifacts can be loaded directly for standard generation pipelines or merged back into base architectures [docs/source/use_model.md:1-3]().

### Loading Base Models vs. PEFT Adapters

For full fine-tuning runs, models load natively through Hugging Face `transformers` [docs/source/use_model.md:7-16]() `AutoModelForCausalLM`. For PEFT/LoRA runs, adapters are loaded separately or merged via `merge_and_unload()` [docs/source/use_model.md:34-57]().

```python
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

base_model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen3-0.6B")
model = PeftModel.from_pretrained(base_model, "path/to/my/adapter")

# Optional: Merge adapters for standard deployment
merged_model = model.merge_and_unload()
merged_model.save_pretrained("merged_adapters")
```
*Code Snippet 3: Adapter loading and merging workflow [docs/source/use_model.md:43-57]().*

**Sources:** `docs/source/use_model.md:1-60`

---

## 5. Customization and Academic Paper Index

TRL maintains comprehensive mapping indices linking trainer implementations directly to foundational academic research papers, as well as guides for customizing training loops [docs/source/paper_index.md:1-10]().

### Key Paper Implementations

* **Group Relative Policy Optimization (GRPO)**: Introduced in *DeepSeekMath* [docs/source/paper_index.md:12-16]() and scaled in *DeepSeek-R1* [docs/source/paper_index.md:39-47](). Configured via `GRPOConfig` [docs/source/paper_index.md:22-32]().
* **Group Sequence Policy Optimization (GSPO)**: Sequence-level importance sampling variant [docs/source/paper_index.md:79-83]() using geometric-mean probability ratios [docs/source/paper_index.md:115-119]().

**Sources:** `docs/source/paper_index.md:1-132`, `docs/source/_toctree.yml:35-56`

---

## 6. Migration Notes and Deprecations

When upgrading across TRL releases, breaking changes or deprecations are documented to facilitate smooth transitions:

* **Tokenizer Argument Renaming**: Older usages of `SFTTrainer(..., tokenizer=tokenizer)` are deprecated in favor of `processing_class=tokenizer` or automatic inference [docs/source/community_tutorials.md:36]().
* **Chat Template Utility**: Manual helper setups like `setup_chat_format(model, tokenizer)` are superseded by declarative configuration parameters such as `chat_template_path` within trainer config dataclasses [docs/source/community_tutorials.md:37]().

**Sources:** `docs/source/community_tutorials.md:30-40`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/dataset_formats.md](docs/source/dataset_formats.md)
- [docs/source/example_overview.md](docs/source/example_overview.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/paper_index.md](docs/source/paper_index.md)
- [tests/test_utils.py](tests/test_utils.py)
- [trl/trainer/base_trainer.py](trl/trainer/base_trainer.py)
- [trl/trainer/dpo_config.py](trl/trainer/dpo_config.py)
- [trl/trainer/grpo_config.py](trl/trainer/grpo_config.py)
- [trl/trainer/kto_config.py](trl/trainer/kto_config.py)
- [trl/trainer/reward_config.py](trl/trainer/reward_config.py)
- [trl/trainer/rloo_config.py](trl/trainer/rloo_config.py)
- [trl/trainer/sft_config.py](trl/trainer/sft_config.py)
- [trl/trainer/utils.py](trl/trainer/utils.py)

</details>



This page provides definitions, technical implementation details, and code pointers for core concepts, domain-specific jargon, abbreviations, and architectural components across the TRL codebase.

---

## 1. Core Training Paradigms

### SFT (Supervised Fine-Tuning)
Supervised Fine-Tuning is the process of training a foundation model on a target dataset of instructions and responses using standard token-level negative log-likelihood (cross-entropy) loss. In TRL, this is managed via `SFTTrainer`, which supports text formatting, dataset packing, and vision-language model inputs [trl/trainer/sft_config.py:23-110]().

### DPO (Direct Preference Optimization)
Direct Preference Optimization aligns language models directly to human preferences without requiring a separate reward model or reinforcement learning loop. It optimizes the policy model using a dataset of paired chosen and rejected completions [trl/trainer/dpo_config.py:23-106]().
*   **Loss Variants**: Supports `sigmoid`, `hinge`, `ipo`, `exo_pair`, `nca_pair`, `robust`, and multi-loss combinations like MPO [trl/trainer/dpo_config.py:82-89]().
*   **Reference Model**: Requires a frozen reference model (or dynamic PEFT adapter toggling) to compute the implicit reward difference via log-probability ratios.

### GRPO (Group Relative Policy Optimization)
Group Relative Policy Optimization is an on-policy reinforcement learning algorithm introduced in DeepSeekMath that eliminates the need for a separate critic (value) model. For each prompt, the policy generates a group of $G$ completions, scores them via reward functions, and normalizes the rewards relative to the group mean and standard deviation to compute policy gradient advantages [trl/trainer/grpo_config.py:64-66]().

### RLOO (REINFORCE Leave-One-Out)
REINFORCE Leave-One-Out is an online reinforcement learning algorithm where the baseline for each sample in a group of generations is computed as the average of all *other* generated rewards in the same group (leave-one-out baseline), reducing variance without a value network [trl/trainer/rloo_config.py:23-61]().

### KTO (Kahneman-Tversky Optimization)
Kahneman-Tversky Optimization aligns language models using simple binary feedback (desirable vs. undesirable) rather than paired preferences, framing utility around human psychological loss aversion [README.md:136-138]().

### JSD (Jensen-Shannon Divergence)
Jensen-Shannon Divergence is a symmetric and smoothed measure of the difference between two probability distributions. In TRL's distillation trainers (such as `DistillationTrainer`), generalized JSD loss functions balance forward and reverse KL divergence between teacher and student log-logits.

### TIS/MIS (Truncated Importance Sampling / Marginal Importance Sampling)
Techniques used in asynchronous and off-policy reinforcement learning to correct for distribution shifts between the policy that generated the rollouts ($\theta_{\text{old}}$) and the current optimizing policy ($\theta$).

Sources: [trl/trainer/sft_config.py:23-110](), [trl/trainer/dpo_config.py:23-106](), [trl/trainer/grpo_config.py:64-66](), [trl/trainer/rloo_config.py:23-61]()

---

## 2. Data Processing & Architectural Optimizations

### Dataset Packing
The process of concatenating multiple tokenized text sequences into fixed-length blocks (separated by EOS tokens) up to `max_length`. This maximizes GPU compute efficiency by avoiding padding overhead during training [trl/trainer/sft_config.py:77-79]().

### BFD Packing (Best-Fit Decreasing)
A deterministic packing strategy (`packing_strategy="bfd"` or `"bfd_split"`) that sorts sequences by length in descending order and packs them into bins using a best-fit heuristic to minimize wasted padding space and truncation overflow [trl/trainer/sft_config.py:80-82]().

### Padding-Free Mode
An optimization mode (`padding_free=True`) that eliminates padding tokens by flattening all variable-length sequences in a training batch into a single continuous 1D token tensor. It relies on FlashAttention 2 or 3 sequence-parallel block indices and `position_ids` to maintain correct attention boundaries [trl/trainer/sft_config.py:83-88]().

### Fused LM Head
An optimization technique where language modeling head projections and loss computations (e.g., Liger kernels or selective cross-entropy) are fused into a single CUDA/Triton kernel. This avoids materializing massive activation tensors for the full vocabulary [trl/trainer/utils.py:200-205]().

### Prefix-Preserving Template
A chat template configuration where prompt and system instructions are strictly isolated from completion tokens, ensuring that chat formatting tokens (like turn headers) remain unaltered during tokenization and loss masking.

Sources: [trl/trainer/sft_config.py:77-88](), [trl/trainer/utils.py:200-205]()

---

## 3. Infrastructure & Distributed Training Jargon

### Colocate Mode
A deployment strategy for online RL training (such as with vLLM) where both the generation engine and the training policy model share the same GPU physical memory pool, relying on weight synchronization handles rather than network RPCs.

### vLLM Server vs. Colocate Modes
*   **Server Mode**: vLLM runs as an independent HTTP/FastAPI microservice process. TRL communicates with it via HTTP requests for generation and receives prompt-completion rollouts.
*   **Colocate Mode**: vLLM runs inside the trainer process space, sharing PyTorch CUDA allocators and synchronizing weights in-memory via PyTorch/NCCL tensors.

### Reference Model Management
Mechanisms used by preference and RL trainers to maintain a frozen copy of the base policy for KL divergence penalties. TRL supports full weight duplication, PEFT adapter freezing, and dynamic weight synchronization callbacks (`SyncRefModelCallback`) [trl/trainer/base_trainer.py:37-60]().

### Model Unwrapping
The process of extracting the core PyTorch `PreTrainedModel` instance from distributed framework wrappers (such as DeepSpeed ZeRO-3 `DeepSpeedEngine` or PyTorch FSDP `FullyShardedDataParallel`) to perform clean inference, generation, or weight exports [trl/trainer/utils.py:200-205]().

### MFU (Model Flops Utilization)
A metric computed during training (`compute_mfu` [tests/test_utils.py:36-38]()) representing the ratio of sustained floating-point operations per second (FLOP/s) relative to the theoretical peak hardware capability of the GPU accelerator.

Sources: [trl/trainer/base_trainer.py:37-60](), [tests/test_utils.py:36-38](), [trl/trainer/utils.py:200-205]()

---

## 4. Data Flow & System Diagrams

### Natural Language to Code Entity Space: SFT & Preference Pipelines
The following diagram maps natural language datasets and templates to their corresponding TRL code execution entities.

**Natural Language to Code Entity Space (SFT/Preference)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["RawDatasetJson"]
        NL2["Jinja2ChatTemplate"]
    end

    subgraph "CodeEntitySpace"
        CE1["Dataset.map"]
        CE2["apply_chat_template"]
        CE3["DataCollatorForLanguageModeling"]
        CE4["SFTTrainer.compute_loss"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 --> CE2
    CE2 --> CE3
    CE3 --> CE4
```
Sources: [trl/trainer/sft_config.py:23-110](), [trl/trainer/dpo_config.py:23-106]()

### Natural Language to Code Entity Space: Online RL Generation Loop
The following diagram illustrates how prompts are turned into rollouts and evaluated in online RL algorithms like GRPO.

**Natural Language to Code Entity Space (GRPO Loop)**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R1["PromptQueryText"]
        R2["RewardFunctionCallable"]
    end

    subgraph "CodeEntitySpace"
        E1["VLLMClient.generate"]
        E2["GRPOTrainer._prepare_generations"]
        E3["accuracy_reward"]
        E4["GRPOTrainer.compute_loss"]
    end

    R1 --> E1
    E1 --> E2
    E2 --> E3
    R2 --> E3
    E3 --> E4
```
Sources: [trl/trainer/grpo_config.py:64-108](), [docs/source/paper_index.md:39-76]()

Sources: [trl/trainer/sft_config.py:23-110](), [trl/trainer/dpo_config.py:23-106](), [trl/trainer/grpo_config.py:64-108](), [docs/source/paper_index.md:39-76]()

---

## 5. Domain Jargon & Specific Mechanisms

### Completion-Only Loss
A masking strategy used in SFT and RL verification where loss gradients are computed exclusively over assistant completion tokens, setting prompt token labels to `-100` so they are ignored by the cross-entropy loss function [trl/trainer/sft_config.py:97-102]().

### Assistant-Only Loss
A specialized conversational masking strategy (`assistant_only_loss=True`) that restricts loss calculation strictly to the assistant dialogue turns within multi-turn conversation datasets [trl/trainer/sft_config.py:103-106]().

### Reference Logprobs Caching
An optimization in `DPOTrainer` (`precompute_ref_log_probs=True`) that precomputes and caches reference model log-probabilities for the entire dataset prior to the training loop, saving GPU memory by unloading the reference model entirely during optimization [trl/trainer/dpo_config.py:71-78]().

### Harness
An external evaluation or agent environment wrapper (such as OpenEnv or Harbor task suites) that interfaces with TRL trainers to execute multi-step interactive rollouts, shell commands, or tool-calling loops [docs/source/example_overview.md:26-38]().

Sources: [trl/trainer/sft_config.py:97-106](), [trl/trainer/dpo_config.py:71-78](), [docs/source/example_overview.md:26-38]()