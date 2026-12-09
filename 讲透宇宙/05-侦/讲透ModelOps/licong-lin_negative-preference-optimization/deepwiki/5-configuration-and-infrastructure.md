<!-- source: DeepWiki mcp.deepwiki.com · repo licong-lin/negative-preference-optimization · page 5 Configuration and Infrastructure · fetched 2026-11-28 -->

# Configuration and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TOFU/config/ds_config.json](TOFU/config/ds_config.json)
- [TOFU/config/model_config.yaml](TOFU/config/model_config.yaml)

</details>



The Negative Preference Optimization (NPO) repository utilizes a robust infrastructure designed for reproducible LLM unlearning experiments. The system centers around **Hydra** for hierarchical configuration management and **DeepSpeed** for distributed training and memory optimization. This setup allows researchers to switch between model families, unlearning algorithms, and hardware constraints with minimal code changes.

### Configuration System Architecture

The project uses [Hydra](https://hydra.cc/) to manage complex parameter sets across different experiment stages. Configurations are modularized into YAML files, allowing for dynamic composition and command-line overrides. The infrastructure distinguishes between general training hyperparameters and model-specific metadata.

#### Model Registry and Metadata
Model-specific configurations are centralized in `TOFU/config/model_config.yaml` [TOFU/config/model_config.yaml:1-31](). This file acts as a registry that maps internal identifiers (e.g., `llama2-7b`, `phi`, `stablelm`) to:
*   **HuggingFace Hub Keys**: The base model paths (e.g., `microsoft/phi-1_5`) [TOFU/config/model_config.yaml:10]().
*   **Prompt Templates**: Specific tags for questions and answers used during tokenization (e.g., `[INST]` for Llama-2) [TOFU/config/model_config.yaml:3-5]().
*   **Hardware Optimizations**: Flags for `flash_attention2` and `gradient_checkpointing` tailored to the model's architecture [TOFU/config/model_config.yaml:6-7]().
*   **Default Checkpoints**: Pre-defined paths for fine-tuned models used as the starting point for unlearning [TOFU/config/model_config.yaml:8]().

#### Configuration Hierarchy
The system uses primary YAML files for each major script (`finetune.yaml`, `forget.yaml`, `retrain.yaml`, `eval.yaml`). These files define:
*   **Algorithm Parameters**: Coefficients for NPO, KL divergence, and Gradient Difference.
*   **Dataset Splits**: Selection of forget sets (e.g., `forget01`, `forget10`).
*   **LoRA Settings**: Rank (`r`) and alpha values for Parameter-Efficient Fine-Tuning (PEFT).

For a detailed catalog of parameters and YAML structure, see **[Hydra Configuration Files](#5.1)**.

### Infrastructure and Distributed Training

To handle large-scale models like Llama-2-7b, the repository integrates **DeepSpeed ZeRO-3**, which enables training by partitioning model states across multiple GPUs.

#### DeepSpeed Integration
The core configuration is defined in `TOFU/config/ds_config.json` [TOFU/config/ds_config.json:1-28](). Key features include:
*   **ZeRO Stage 3**: Full parameter partitioning to minimize VRAM usage [TOFU/config/ds_config.json:3]().
*   **Auto-Configuration**: DeepSpeed automatically calculates `train_batch_size` and `gradient_accumulation_steps` based on the trainer's arguments [TOFU/config/ds_config.json:22-24]().
*   **Mixed Precision**: Native support for `bf16` to improve throughput on compatible hardware [TOFU/config/ds_config.json:25-27]().

#### Distributed Execution
The training scripts (`finetune.py`, `forget.py`, `retrain.py`) are designed to run in distributed environments using `torchrun`. The infrastructure manages `LOCAL_RANK` and `WORLD_SIZE` to ensure data is correctly sharded and that evaluation results are aggregated across processes.

For details on the DeepSpeed setup and multi-GPU logic, see **[DeepSpeed and Distributed Training](#5.2)**.

### Infrastructure Component Map

The following diagram illustrates how the configuration files interact with the execution scripts and the underlying distributed infrastructure.

**Configuration Flow Diagram**
```mermaid
graph TD
    subgraph "Config Space"
        MODEL_CFG["model_config.yaml"]
        DS_CFG["ds_config.json"]
        HYDRA_MAIN["forget.yaml / finetune.yaml"]
    end

    subgraph "Execution Layer"
        TRAINER["CustomTrainerForgetting / CustomTrainerRetraining"]
        D_SPEED["DeepSpeed Engine (ZeRO-3)"]
    end

    subgraph "Code Entities"
        F_PY["forget.py"]
        FT_PY["finetune.py"]
    end

    HYDRA_MAIN --> F_PY
    HYDRA_MAIN --> FT_PY
    MODEL_CFG --> F_PY
    MODEL_CFG --> FT_PY
    
    F_PY --> TRAINER
    FT_PY --> TRAINER
    
    DS_CFG --> D_SPEED
    TRAINER --> D_SPEED
```
Sources: [TOFU/config/model_config.yaml:1-31](), [TOFU/config/ds_config.json:1-28]()

### Model and Training Abstraction

The infrastructure bridges high-level research configurations with low-level implementation details through the `CustomTrainer` classes.

**Infrastructure to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language / Config"
        "Model Family"
        "Unlearning Loss"
        "Distributed Strategy"
    end

    subgraph "Code Entity Space"
        MF["model_config.yaml"]
        UL["forget.py: forget_loss logic"]
        DS["ds_config.json: zero_optimization"]
    end

    "Model Family" --- MF
    "Unlearning Loss" --- UL
    "Distributed Strategy" --- DS

    MF -->|"loads"| HF_KEY["HuggingFace AutoModel"]
    UL -->|"dispatches"| COMPUTE_LOSS["get_batch_loss()"]
    DS -->|"initializes"| ACCELERATOR["DeepSpeed ZeRO-3"]
```
Sources: [TOFU/config/model_config.yaml:2-10](), [TOFU/config/ds_config.json:2-3](), [TOFU/data_module.py:400-450]()

---
## Child Pages
*   **[Hydra Configuration Files](#5.1)**: Deep dive into the YAML parameters, LoRA configurations, and directory interpolation logic.
*   **[DeepSpeed and Distributed Training](#5.2)**: Detailed explanation of ZeRO-3 settings, multi-GPU synchronization, and the oracle model's stage-0 override.

---

