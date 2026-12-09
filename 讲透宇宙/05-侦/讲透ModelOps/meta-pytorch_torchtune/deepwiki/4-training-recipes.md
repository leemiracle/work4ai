<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 4 Training Recipes · fetched 2026-11-28 -->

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

