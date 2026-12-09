<!-- source: DeepWiki mcp.deepwiki.com · repo meta-pytorch/torchtune · page 13 Glossary · fetched 2026-11-28 -->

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