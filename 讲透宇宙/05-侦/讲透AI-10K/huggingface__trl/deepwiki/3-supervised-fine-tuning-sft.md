<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/trl · page 3 Supervised Fine-Tuning (SFT) · fetched 2026-11-19 -->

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

