<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 3 Training and Fine-tuning · fetched 2026-11-26 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune/dataset.py](finetune/dataset.py)
- [finetune/finetune.py](finetune/finetune.py)
- [finetune/finetune_lora.sh](finetune/finetune_lora.sh)
- [finetune/readme.md](finetune/readme.md)

</details>



This document covers the training and fine-tuning infrastructure for MiniCPM models, including data preparation, configuration options, training methods, and distributed optimization. The system supports both full-parameter and Low-Rank Adaptation (LoRA) approaches for adapting pretrained MiniCPM-V and MiniCPM-o models to downstream tasks.

For detailed guides on specific components, see the following child pages:
- [Dataset Preparation](#3.1) — Data formats, `SupervisedDataset` class, and image slicing.
- [Training with CPMTrainer](#3.2) — Training scripts, loss computation, and the `CPMTrainer` class.
- [LoRA Fine-tuning](#3.3) — Parameter-efficient fine-tuning and adapter management.
- [Distributed Training with DeepSpeed](#3.4) — ZeRO optimization and multi-GPU scaling.
- [Third-party Training Frameworks](#3.5) — Integration with SWIFT, LLaMA-Factory, and more.

## Training Architecture Overview

The MiniCPM training system is built around a modular architecture that separates concerns between data processing, model configuration, and training execution:

```mermaid
graph TB
    subgraph "Data Pipeline"
        A["SupervisedDataset"] --> B["data_collator"]
        C["JSON Training Data"] --> A
        D["Image Files"] --> A
        E["Conversation Format"] --> A
    end
    
    subgraph "Configuration System"
        F["ModelArguments"] --> G["AutoModel.from_pretrained"]
        H["DataArguments"] --> I["make_supervised_data_module"]
        J["TrainingArguments"] --> K["CPMTrainer"]
        L["LoraArguments"] --> M["LoraConfig"]
    end
    
    subgraph "Training Execution"
        G --> N["Model Setup"]
        M --> O["get_peft_model"]
        O --> N
        N --> K
        I --> K
        K --> P["trainer.train()"]
        P --> Q["safe_save_model_for_hf_trainer"]
    end
    
    subgraph "Model Components"
        R["model.llm"] --> N
        S["model.vpm"] --> N
        T["model.resampler"] --> N
    end
    
    B --> I
    Q --> Y["Checkpoint Output"]
```

**Training Architecture Diagram**

Sources: [finetune/finetune.py:21-24](), [finetune/finetune.py:84-134](), [finetune/finetune.py:167-302]()

## Supported Models and Components

The training system supports multiple MiniCPM model variants. The `llm_type` parameter in training scripts ensures compatibility with different base architectures:

| Model | LLM Type | Key Features |
|-------|----------|--------------|
| MiniCPM-o 2.6 | `qwen` | Omni-modal (Vision/Audio) |
| MiniCPM-V 2.6 | `qwen` | High-res vision-language |
| MiniCPM-Llama3-V 2.5 | `llama3` | Llama3-based architecture |
| MiniCPM-V 2.0 | `minicpm` | Original MiniCPM base |

Each model contains trainable components that can be selectively fine-tuned using flags like `tune_vision` and `tune_llm`:

```mermaid
graph LR
    subgraph "Model Components"
        A["model.llm"] --> B["Language Model Layers"]
        C["model.vpm"] --> D["Vision Processing Module"]
        E["model.resampler"] --> F["Cross-modal Alignment"]
    end
    
    subgraph "Training Control"
        I["tune_llm"] --> A
        J["tune_vision"] --> C
        K["LoRA modules_to_save"] --> E
        K --> G["embed_tokens"]
    end
    
    subgraph "LLM Type Logic"
        L["minicpm"] --> M["MiniCPM-V 2.0"]
        N["llama3"] --> O["MiniCPM-Llama3-V 2.5"]
        P["qwen"] --> Q["MiniCPM-V/o 2.6"]
    end
```

**Model Component Architecture**

Sources: [finetune/finetune.py:51-54](), [finetune/finetune.py:214-217](), [finetune/readme.md:99-103]()

## Data Format and Preparation

Training data must be structured as JSON files where each sample is a dictionary containing an `id`, an image path (or dictionary for multiple images), and a list of `conversations`. 

For vision-language tasks, the system relies on placeholders like `<image>` or `<image_XX>` to determine where image embeddings are inserted into the text sequence. If placeholders are omitted, images are prepended to the conversation by default.

For more details on formatting, image slicing (`max_slice_nums`), and the `SupervisedDataset` class, see [Dataset Preparation](#3.1).

Sources: [finetune/readme.md:6-92](), [finetune/dataset.py:23-85]()

## Training Configuration

The training system uses four primary configuration classes to manage hyperparameters and model settings:

- **ModelArguments**: Handles model paths and identifiers. [finetune/finetune.py:27-29]()
- **DataArguments**: Defines paths for training and evaluation datasets. [finetune/finetune.py:32-39]()
- **TrainingArguments**: Extends `transformers.TrainingArguments` to include MiniCPM-specific flags like `model_max_length`, `tune_vision`, and `max_slice_nums`. [finetune/finetune.py:42-56]()
- **LoraArguments**: Contains rank (`lora_r`), alpha, and target module patterns for LoRA fine-tuning. [finetune/finetune.py:59-71]()

## Training Methods

### Full-Parameter Fine-tuning
Full-parameter training updates all model weights, including the LLM and Vision Tower. This method is triggered by setting `tune_llm=True` and `tune_vision=True` in the training script. It requires significant GPU memory, typically necessitating DeepSpeed ZeRO-3 for larger models.

For implementation details, see [Training with CPMTrainer](#3.2).

### LoRA Fine-tuning
LoRA (Low-Rank Adaptation) allows for lightweight tuning by freezing the base model and training small adapter matrices. In the MiniCPM-V repository, LoRA is implemented via the `peft` library. 

**Note**: The system prevents simultaneous full-parameter LLM tuning and LoRA application. [finetune/finetune.py:220-221]()

For configuration and adapter merging, see [LoRA Fine-tuning](#3.3).

Sources: [finetune/readme.md:94-140](), [finetune/finetune.py:219-249]()

## Distributed Training and Performance

### DeepSpeed Integration
MiniCPM-V supports DeepSpeed ZeRO-2 and ZeRO-3 to optimize memory usage across multiple GPUs. Training scripts like `finetune_ds.sh` and `finetune_lora.sh` reference configuration files such as `ds_config_zero2.json`.

| Method | 2 GPUs (A100 80G) | 8 GPUs (A100 80G) |
|--------|-------------------|-------------------|
| LoRA | 14.4 GiB | 13.1 GiB |
| Full-Parameter | 16.0 GiB | 15.63 GiB |

For setup and optimization tips, see [Distributed Training with DeepSpeed](#3.4).

Sources: [finetune/readme.md:142-155](), [finetune/finetune_lora.sh:67]()

### Third-party Frameworks
Beyond the official scripts, MiniCPM models are supported by several community frameworks including:
- **SWIFT**: Scalable lightWeight Infrastructure for Fine-Tuning.
- **LLaMA-Factory**: A unified efficient fine-tuning framework.

For usage examples with these tools, see [Third-party Training Frameworks](#3.5).

Sources: [finetune/readme.md:214-277]()

---

