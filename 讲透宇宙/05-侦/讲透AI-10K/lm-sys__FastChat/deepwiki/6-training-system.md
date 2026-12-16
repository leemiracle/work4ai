<!-- source: DeepWiki mcp.deepwiki.com · repo lm-sys/FastChat · page 6 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/dummy_conversation.json](data/dummy_conversation.json)
- [fastchat/data/clean_sharegpt.py](fastchat/data/clean_sharegpt.py)
- [fastchat/data/hardcoded_questions.py](fastchat/data/hardcoded_questions.py)
- [fastchat/data/optional_clean.py](fastchat/data/optional_clean.py)
- [fastchat/data/split_long_conversation.py](fastchat/data/split_long_conversation.py)
- [fastchat/model/apply_lora.py](fastchat/model/apply_lora.py)
- [fastchat/serve/monitor/inspect_conv.py](fastchat/serve/monitor/inspect_conv.py)
- [fastchat/train/train.py](fastchat/train/train.py)
- [fastchat/train/train_flant5.py](fastchat/train/train_flant5.py)
- [fastchat/train/train_lora.py](fastchat/train/train_lora.py)
- [format.sh](format.sh)
- [playground/deepspeed_config_s2.json](playground/deepspeed_config_s2.json)
- [playground/deepspeed_config_s3.json](playground/deepspeed_config_s3.json)
- [scripts/test_readme_train.sh](scripts/test_readme_train.sh)
- [scripts/train_lora.sh](scripts/train_lora.sh)

</details>



The Training System in FastChat provides the infrastructure for fine-tuning large language models (LLMs). It supports multiple training methodologies including full supervised fine-tuning (SFT) and parameter-efficient techniques like LoRA/QLoRA. The system is designed to handle various architectures, including decoder-only models (LLaMA, Vicuna) and encoder-decoder models (FLAN-T5).

This page provides a high-level overview of the training components. For detailed technical information, please refer to the child pages listed below.

## Architecture Overview

The training infrastructure bridges raw conversation data with optimized model weights through a pipeline of data cleaning, template application, and distributed training execution.

```mermaid
graph TD
    subgraph "Data Preparation"
        A["Raw Data (ShareGPT)"] --> B["Data Processing Pipeline"]
        B --> C["Cleaned JSON"]
    end

    subgraph "Training Infrastructure"
        C --> D["make_supervised_data_module"]
        D --> E["SupervisedDataset / LazySupervisedDataset"]
        
        E --> F["Trainer (HuggingFace)"]
        
        subgraph "Optimization Engines"
            F --> G["DeepSpeed (ZeRO 2/3)"]
            F --> H["PyTorch FSDP"]
            F --> I["Flash Attention Patches"]
        end
    end

    subgraph "Training Methods"
        F --> J["Full SFT (train.py)"]
        F --> K["LoRA/QLoRA (train_lora.py)"]
        F --> L["Seq2Seq (train_flant5.py)"]
    end

    J --> M["Full Model Weights"]
    K --> N["LoRA Adapters"]
    N --> O["apply_lora.py"]
    O --> M
```
Sources: [fastchat/train/train.py:180-232](), [fastchat/train/train_lora.py:104-165](), [fastchat/model/apply_lora.py:17-38]()

## Core Components

### Supervised Fine-tuning (SFT)
FastChat's SFT implementation is based on the Stanford Alpaca pipeline but extended for multi-turn conversations. It utilizes `transformers.Trainer` and supports standard decoder-only models.
- **Entry points**: `train.py` for standard training and `train_mem.py` for memory-optimized training using FSDP.
- **Templates**: Uses `get_conversation_template` to ensure training data matches inference formatting.
- **For details, see [Supervised Fine-tuning](#6.1)**.

Sources: [fastchat/train/train.py:92-111](), [fastchat/train/train.py:256-318]()

### LoRA & QLoRA Training
For parameter-efficient fine-tuning, FastChat integrates the PEFT library to support LoRA. This allows training on consumer-grade hardware by updating only a small subset of weights.
- **Quantization**: Supports 4-bit and 8-bit training via `BitsAndBytesConfig`.
- **Merging**: Includes `apply_lora.py` to merge adapter weights back into the base model for deployment.
- **For details, see [LoRA Training](#6.2)**.

Sources: [fastchat/train/train_lora.py:56-66](), [fastchat/train/train_lora.py:138-145](), [fastchat/model/apply_lora.py:33-33]()

### Data Processing Pipeline
The system includes a robust pipeline for converting raw conversation data (like ShareGPT) into the tokenized format required for training.
- **Cleaning**: Scripts like `clean_sharegpt.py` handle HTML-to-markdown conversion and deduplication.
- **Formatting**: `preprocess()` masks user instructions so the model only learns to predict assistant responses (`IGNORE_TOKEN_ID`).
- **For details, see [Data Processing](#6.3)**.

Sources: [fastchat/data/clean_sharegpt.py:41-63](), [fastchat/train/train.py:125-157]()

## Training Configuration Space

The system maps high-level training requirements to specific code entities and configurations.

```mermaid
graph LR
    subgraph "Natural Language Requirements"
        Req1["'I need to train on 80GB A100s'"]
        Req2["'I need to train on 24GB RTX 3090s'"]
        Req3["'I have 100k multi-turn dialogues'"]
    end

    subgraph "Code Entity Space"
        Req1 --> FSDP["train_mem.py + --fsdp"]
        Req2 --> QLORA["train_lora.py + --q_lora True"]
        Req3 --> LAZY["LazySupervisedDataset"]
    end

    subgraph "Implementation"
        FSDP --> LlamaLayer["'LlamaDecoderLayer' wrapping"]
        QLORA --> BNB["BitsAndBytesConfig"]
        LAZY --> Preprocess["preprocess() on __getitem__"]
    end
```
Sources: [scripts/test_readme_train.sh:1-24](), [fastchat/train/train_lora.py:121-145](), [fastchat/train/train.py:205-232]()

## Optimization & Memory Efficiency

FastChat implements several state-of-the-art techniques to enable training of large models:

| Technique | Implementation | Benefit |
| :--- | :--- | :--- |
| **FSDP** | `FullyShardedDataParallel` in `train_mem.py` | Shards model states across GPUs to fit 7B+ models. |
| **DeepSpeed** | `deepspeed_config_s2/3.json` | ZeRO-2/3 optimizations for parameter/optimizer sharding. |
| **Flash Attention** | `llama_flash_attn_monkey_patch.py` | Replaces standard attention with memory-efficient kernels. |
| **Gradient Checkpointing** | `model.gradient_checkpointing_enable()` | Reduces activation memory at the cost of compute. |
| **Lazy Loading** | `LazySupervisedDataset` | Avoids loading the entire tokenized dataset into RAM. |

Sources: [fastchat/train/train.py:81-90](), [playground/deepspeed_config_s3.json:10-28](), [fastchat/train/llama_flash_attn_monkey_patch.py:13-107](), [fastchat/train/train.py:205-232]()

---

