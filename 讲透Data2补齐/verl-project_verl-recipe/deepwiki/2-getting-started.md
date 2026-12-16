<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)
- [dynamo/REQUIRED_VERL.txt](dynamo/REQUIRED_VERL.txt)
- [dynamo/assets/kv_aware_router_interval100.png](dynamo/assets/kv_aware_router_interval100.png)
- [dynamo/assets/thunderagent_full_step_throughput.png](dynamo/assets/thunderagent_full_step_throughput.png)
- [dynamo/assets/thunderagent_rollout_throughput.png](dynamo/assets/thunderagent_rollout_throughput.png)
- [dynamo/assets/thunderagent_speedup.png](dynamo/assets/thunderagent_speedup.png)
- [dynamo/dynamo_thunderagent.py](dynamo/dynamo_thunderagent.py)

</details>



This page guides you through initial setup of `verl-recipe` and introduces the core concepts needed to understand and run training recipes. The repository provides community-contributed reinforcement learning training recipes built as extensions to the [verl](https://github.com/verl-project/verl) framework.

For detailed dependency installation steps, see [Installation and Dependencies](#2.1). For hardware-specific configuration, see [Hardware Requirements](#2.2). For recipe structure details, see [Recipe Anatomy](#2.3).

---

## Repository Architecture

The `verl-recipe` repository is designed as a **Git submodule** that extends the base `verl` framework. It maintains backward compatibility by being integrated as `verl/recipe` when used with the main `verl` repository [README.md:7-13]().

### Git Submodule Integration

The following diagram illustrates how the recipe repository bridges into the core framework entities.

**verl-recipe to verl Framework Mapping**
```mermaid
graph TB
    subgraph "verl Main Repository (Core Space)"
        VerlCore["verl/<br/>Base Framework"]
        MainPPO["verl.trainer.main_ppo"]
        SFTTrainer["verl.trainer.sft_trainer"]
        ModelMerger["verl.model_merger"]
    end
    
    subgraph "verl-recipe (Extension Space)"
        RecipeSubmodule["recipe/ (submodule)"]
        
        subgraph "Recipe Entities"
            CharCount["char_count/<br/>create_dataset.py<br/>train_sft.sh<br/>train_grpo.sh"]
            Retool["retool/<br/>Strategic Tool Use"]
            Dynamo["dynamo/<br/>dynamo_thunderagent.py"]
        end
    end
    
    RecipeSubmodule --> CharCount
    RecipeSubmodule --> Retool
    RecipeSubmodule --> Dynamo
    
    CharCount -- "calls" --> SFTTrainer
    CharCount -- "calls" --> MainPPO
    CharCount -- "uses" --> ModelMerger
    Dynamo -- "extends" --> VerlCore
```

**Sources:** [README.md:1-13](), [char_count/train_sft.sh:4](), [char_count/train_grpo.sh:4](), [dynamo/dynamo_thunderagent.py:14-42]()

---

## Core System Architecture

The `verl-recipe` system facilitates various RL training paradigms and high-performance rollout backends.

### Rollout and Training Interaction

This diagram associates system components with specific code classes and configuration parameters.

**System Component to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Training Entrypoints"
        PPO_Entry["verl.trainer.main_ppo"]
        SFT_Entry["verl.trainer.sft_trainer"]
    end

    subgraph "Rollout Backends (Infrastructure)"
        VLLM["vLLM Rollout<br/>rollout.name=vllm"]
        DynamoBE["Dynamo Backend<br/>DynamoHttpServer"]
        Thunder["ThunderAgent<br/>DynamoThunderAgentHttpServer"]
    end

    subgraph "Parallelism Engines"
        FSDP["FSDP Engine<br/>engine=fsdp"]
        Megatron["Megatron Engine<br/>engine=megatron"]
    end

    PPO_Entry --> VLLM
    PPO_Entry --> DynamoBE
    DynamoBE --> Thunder
    
    SFT_Entry --> FSDP
    SFT_Entry --> Megatron
```

**Sources:** [char_count/train_grpo.sh:5-27](), [char_count/train_sft.sh:30-45](), [dynamo/dynamo_thunderagent.py:42-46]()

---

## Prerequisites and Versioning

All recipes in `verl-recipe` depend on a specific version of the `verl` framework. This is managed via the `REQUIRED_VERL.txt` system.

### REQUIRED_VERL.txt Specification
Every recipe directory contains a `REQUIRED_VERL.txt` file which serves as the canonical source for [README.md:17-22]():
*   **Upstream URL**: The git repository for the core framework.
*   **Mode**: Whether the recipe tracks `main` (rolling) or a pinned commit/tag.
*   **Pins**: Exact `VERL_COMMIT` and `RECIPE_SUBMODULE_COMMIT` identifiers [README.md:23-29]().

### One-shot Installer
The repository provides a utility script, `install_verl.sh`, to automate environment setup based on these requirement files [README.md:33-36]().

```bash
# Example: Install pinned verl for the retool recipe
./install_verl.sh --recipe retool
```

**Sources:** [README.md:15-60](), [dynamo/REQUIRED_VERL.txt:1-5]()

---

## Basic Installation

### Standalone vs. Submodule Setup

| Setup Method | Command | Use Case |
|--------------|---------|----------|
| **Standalone Clone** | `git clone https://github.com/verl-project/verl-recipe.git` | Direct recipe development or research. |
| **Submodule Integration** | `git submodule update --init --recursive recipe` | Integration within an existing `verl` project [README.md:12](). |

**Sources:** [README.md:7-13]()

---

## Quick Start: The char_count Tutorial

The `char_count` recipe is the recommended starting point for beginners. It demonstrates a complete RLHF pipeline (Data -> SFT -> RL) using a small model (SmolLM2-135M) that can run on a single 8GB GPU [char_count/README.md:7-9]().

### Tutorial Workflow

1.  **Data Generation**: Run `python3 create_dataset.py` to generate random words and character counts in Chain-of-Thought (CoT) format [char_count/README.md:37-41]().
2.  **SFT Training**: Execute `train_sft.sh` to perform Supervised Fine-Tuning [char_count/README.md:43-47]().
3.  **Model Merging**: Use `verl.model_merger` to convert distributed checkpoints back to HuggingFace format [char_count/README.md:50-58]().
4.  **RL Training**: Run `train_grpo.sh` using the `grpo` advantage estimator and a custom reward function [char_count/README.md:60-64]().

**Sources:** [char_count/README.md:1-64](), [char_count/train_grpo.sh:4-45](), [char_count/train_sft.sh:74-97]()

---

## Next Steps

Explore the detailed child pages to dive deeper into specific setup and structure topics:

*   **[Installation and Dependencies](#2.1)**: Detailed steps for `install_verl.sh`, `pip` vs `git` methods, and mandatory dependencies like `Ray` and `vLLM`.
*   **[Hardware Requirements](#2.2)**: GPU/NPU specifications and memory optimization strategies for different model scales.
*   **[Recipe Anatomy](#2.3)**: Deep dive into the structure of shell scripts, Hydra YAML configurations, and Python reward modules.

**Sources:** [README.md:64-96](), [char_count/README.md:1-64]()

---

