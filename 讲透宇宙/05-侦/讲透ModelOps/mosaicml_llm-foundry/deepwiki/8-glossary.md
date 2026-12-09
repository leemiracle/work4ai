<!-- source: DeepWiki mcp.deepwiki.com · repo mosaicml/llm-foundry · page 8 Glossary · fetched 2026-11-28 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [llmfoundry/callbacks/hf_checkpointer.py](llmfoundry/callbacks/hf_checkpointer.py)
- [llmfoundry/command_utils/train.py](llmfoundry/command_utils/train.py)
- [llmfoundry/data/finetuning/dataloader.py](llmfoundry/data/finetuning/dataloader.py)
- [llmfoundry/data/finetuning/tasks.py](llmfoundry/data/finetuning/tasks.py)
- [llmfoundry/layers_registry.py](llmfoundry/layers_registry.py)
- [llmfoundry/models/hf/hf_causal_lm.py](llmfoundry/models/hf/hf_causal_lm.py)
- [llmfoundry/models/layers/attention.py](llmfoundry/models/layers/attention.py)
- [llmfoundry/models/layers/blocks.py](llmfoundry/models/layers/blocks.py)
- [llmfoundry/models/layers/layer_builders.py](llmfoundry/models/layers/layer_builders.py)
- [llmfoundry/models/mpt/configuration_mpt.py](llmfoundry/models/mpt/configuration_mpt.py)
- [llmfoundry/models/mpt/modeling_mpt.py](llmfoundry/models/mpt/modeling_mpt.py)
- [llmfoundry/models/utils/act_ckpt.py](llmfoundry/models/utils/act_ckpt.py)
- [llmfoundry/optim/scheduler.py](llmfoundry/optim/scheduler.py)
- [llmfoundry/registry.py](llmfoundry/registry.py)
- [llmfoundry/utils/builders.py](llmfoundry/utils/builders.py)
- [llmfoundry/utils/config_utils.py](llmfoundry/utils/config_utils.py)
- [llmfoundry/utils/registry_utils.py](llmfoundry/utils/registry_utils.py)
- [mcli/mcli-1b-eval.yaml](mcli/mcli-1b-eval.yaml)
- [mcli/mcli-benchmark-mpt.yaml](mcli/mcli-benchmark-mpt.yaml)
- [mcli/mcli-convert-composer-to-hf.yaml](mcli/mcli-convert-composer-to-hf.yaml)
- [mcli/mcli-hf-eval.yaml](mcli/mcli-hf-eval.yaml)
- [mcli/mcli-hf-generate.yaml](mcli/mcli-hf-generate.yaml)
- [mcli/mcli-llama3-70b-instruct-finetune.yaml](mcli/mcli-llama3-70b-instruct-finetune.yaml)
- [mcli/mcli-openai-eval.yaml](mcli/mcli-openai-eval.yaml)
- [scripts/data_prep/convert_finetuning_dataset.py](scripts/data_prep/convert_finetuning_dataset.py)
- [scripts/eval/eval.py](scripts/eval/eval.py)
- [scripts/train/train.py](scripts/train/train.py)
- [setup.py](setup.py)
- [tests/a_scripts/inference/test_convert_composer_to_hf.py](tests/a_scripts/inference/test_convert_composer_to_hf.py)
- [tests/data/test_dataloader.py](tests/data/test_dataloader.py)
- [tests/data/test_template_tokenization.py](tests/data/test_template_tokenization.py)
- [tests/models/test_model.py](tests/models/test_model.py)
- [tests/optim/test_scheduler.py](tests/optim/test_scheduler.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/utils/test_builders.py](tests/utils/test_builders.py)
- [tests/utils/test_mlflow_logging.py](tests/utils/test_mlflow_logging.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout LLM Foundry. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow within the repository.

## Core Concepts & Terms

### ALiBi (Attention with Linear Biases)
A positional embedding method that allows for context length extrapolation. Instead of adding positional embeddings to word embeddings, it adds a static, non-learned bias to the attention scores based on the distance between keys and queries.
*   **Implementation**: `build_alibi_bias` in [llmfoundry/models/layers/attention.py:31-31]().
*   **Usage**: Enabled via `attn_config` in `MPTConfig` [llmfoundry/models/mpt/configuration_mpt.py:108-112]().

### Composer Model
A wrapper class that integrates PyTorch models into the Composer training loop. It handles the forward pass, loss calculation, and metric updates.
*   **Base Class**: `ComposerModel` from the `composer` library.
*   **Foundry Implementation**: `BaseHuggingFaceModel` [llmfoundry/models/hf/hf_base.py:23-23]() and `MPTForCausalLM` [llmfoundry/models/mpt/modeling_mpt.py:45-45]().

### Eval Gauntlet
A suite of evaluation tasks designed to measure a model's performance across various categories (e.g., world knowledge, language understanding, reasoning).
*   **Implementation**: `EvalGauntlet` callback [llmfoundry/callbacks/eval_gauntlet.py:29-29]().
*   **Builder**: `build_icl_data_and_gauntlet` [llmfoundry/utils/builders.py:150-150]().

### MDS (MosaicML Data Storage)
The format used by the `streaming` library to store and efficiently load large datasets from cloud storage (S3, GCS, etc.) or local disk.
*   **Validation**: Supported encoding types are defined in `SUPPORTED_MDS_ENCODING_TYPES` [llmfoundry/data/finetuning/tasks.py:59-59]().

### MPT (Mosaic Pretrained Transformer)
A GPT-style causal language model architecture optimized for efficiency and stability. It includes features like Flash Attention, ALiBi, and specific weight initialization schemes.
*   **Config**: `MPTConfig` [llmfoundry/models/mpt/configuration_mpt.py:61-61]().
*   **Model**: `MPTForCausalLM` [llmfoundry/models/mpt/modeling_mpt.py:45-45]().

### Packing (Bin Packing)
An optimization technique where multiple short sequences are concatenated into a single fixed-length sequence (up to `max_seq_len`) to minimize padding and increase training throughput.
*   **Collator**: `BinPackCollator` [llmfoundry/data/packing.py:26-26]().
*   **Ratio Calculation**: `auto_packing_ratio` [llmfoundry/data/packing.py:26-26]().

---

## Technical Component Architecture

The following diagram illustrates how natural language configuration (YAML) maps to specific code entities and builders during the initialization of a training run.

### From Configuration to Code Entities
```mermaid
graph TD
    subgraph "YAML Configuration Space"
        A["train_loader"]
        B["model"]
        C["optimizer"]
        D["icl_tasks"]
    end

    subgraph "Builder Layer (llmfoundry/utils/builders.py)"
        E["build_dataloader()"]
        F["build_composer_model()"]
        G["build_optimizer()"]
        H["build_icl_data_and_gauntlet()"]
    end

    subgraph "Code Entity Space"
        I["StreamingFinetuningDataset"]
        J["MPTForCausalLM / ComposerHFCausalLM"]
        K["DecoupledAdamW"]
        L["EvalGauntlet (Callback)"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    E --> I
    F --> J
    G --> K
    H --> L
```
**Sources**: [llmfoundry/utils/builders.py:40-53](), [llmfoundry/data/finetuning/dataloader.py:56-66](), [llmfoundry/models/hf/hf_causal_lm.py:30-30]()

---

## Data Flow & Processing

### Finetuning Data Pipeline
The data flow for instruction finetuning (IFT) involves converting raw text or chat formats into tokenized tensors.

```mermaid
graph LR
    subgraph "Raw Data"
        R1["Prompt/Response Pair"]
        R2["Chat (Messages List)"]
    end

    subgraph "Processing (tasks.py)"
        P1["_get_example_type()"]
        P2["_validate_chat_formatted_example()"]
    end

    subgraph "Tokenization & Collation"
        T1["tokenize_formatted_example()"]
        C1["Seq2SeqFinetuningCollator"]
    end

    R1 --> P1
    R2 --> P1
    P1 --> P2
    P2 --> T1
    T1 --> C1
    C1 --> OUT["Batch (input_ids, labels)"]
```
**Sources**: [llmfoundry/data/finetuning/tasks.py:131-160](), [llmfoundry/data/finetuning/tasks.py:184-212](), [llmfoundry/data/finetuning/collator.py:17-18]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Active Parameters** | In MoE models (like DBRX), the number of parameters used per token forward pass. | [llmfoundry/models/utils/mpt_param_count.py:69-69]() |
| **Attention Bias** | A tensor added to the attention matrix before softmax, used for masking or ALiBi. | [llmfoundry/models/layers/attention.py:29-30]() |
| **Cross Entropy Ignore Index** | The value (usually -100) used in labels to indicate tokens that should not contribute to the loss. | [llmfoundry/models/mpt/modeling_mpt.py:83-83]() |
| **FSDP** | Fully Sharded Data Parallel; a technique to shard model parameters, gradients, and optimizer states across GPUs. | [llmfoundry/callbacks/hf_checkpointer.py:38-38]() |
| **ICL** | In-Context Learning; evaluating a model's ability to learn from examples provided in the prompt. | [llmfoundry/eval/datasets/in_context_learning_evaluation.py:31-33]() |
| **PEFT** | Parameter-Efficient Fine-Tuning (e.g., LoRA); training only a small subset of parameters. | [llmfoundry/models/hf/hf_causal_lm.py:103-103]() |
| **Registry** | A central system used to map string names in config files to Python classes/functions. | [llmfoundry/registry.py:1-38]() |
| **StreamingDataset** | An iterable dataset that streams data from remote storage to local nodes on-the-fly. | [llmfoundry/data/finetuning/tasks.py:103-103]() |

---

## Implementation Details

### Registry System
The registry system allows users to extend LLM Foundry without modifying the core library. It uses `catalogue` to manage entry points for models, optimizers, and datasets.
*   **Location**: `llmfoundry/registry.py` [llmfoundry/registry.py:1-38]()
*   **Usage**: Builders call `construct_from_registry` to instantiate objects based on YAML strings [llmfoundry/utils/registry_utils.py:35-35]().

### Attention Implementations
Foundry supports multiple attention backends:
1.  **Flash Attention**: Highly optimized kernels for NVIDIA/AMD GPUs. [llmfoundry/models/layers/attention.py:25-25]()
2.  **Torch Attention**: Standard PyTorch `scaled_dot_product_attention`. [llmfoundry/models/layers/attention.py:117-134]()
3.  **Triton Attention**: Custom Triton-based implementations for specific hardware.

**Sources**: [llmfoundry/models/layers/attention.py:36-50](), [llmfoundry/layers_registry.py:16-19]()