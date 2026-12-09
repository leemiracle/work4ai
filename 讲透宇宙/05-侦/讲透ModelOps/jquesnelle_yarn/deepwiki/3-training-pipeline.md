<!-- source: DeepWiki mcp.deepwiki.com · repo jquesnelle/yarn · page 3 Training Pipeline · fetched 2026-11-28 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune.py](finetune.py)
- [paper/yarn.pdf](paper/yarn.pdf)
- [scaled_rope/modeling_llama_together_yarn.py](scaled_rope/modeling_llama_together_yarn.py)
- [train.sh](train.sh)
- [truncate.py](truncate.py)

</details>



## Purpose and Scope

The Training Pipeline describes the process of fine-tuning large language models (LLMs) with YaRN (Yet another RoPE extension) to extend their context windows. This document covers the workflow, components, and configurations used to train context-extended models like Llama-2, Mistral, and SOLAR with YaRN.

This page focuses on the training process itself. For information about the core YaRN implementation details, see [YaRN RoPE Implementation](#2.1).

## Training Pipeline Overview

```mermaid
flowchart TD
    A["Base Model"] --> B["Prepare Training Environment"]
    B --> C["Dataset Loading & Processing"]
    C --> D["Apply YaRN Configuration"]
    D --> E["Training Loop"]
    E --> F["Save Context-Extended Model"]

    subgraph "Training Configuration"
        G["Accelerate/DeepSpeed Setup"]
        H["Set Scaling Parameters"]
        I["LoRA (optional)"]
        J["Optimizer & Scheduler"]
    end

    B -.-> G
    B -.-> H
    B -.-> I
    B -.-> J
```

Sources: [finetune.py:1-294](), [train.sh:1-85]()

## Key Components

### Fine-tuning Script

The training pipeline is primarily implemented in the `finetune.py` script, which provides command-line arguments for configuring all aspects of the training process. The script has the following main phases:

1. **Environment setup**: Initializing Accelerate for distributed training
2. **Model loading**: Loading the base model with YaRN-modified architecture 
3. **Dataset processing**: Loading and preparing training data
4. **Training setup**: Configuring optimizers, schedulers, and optional LoRA
5. **Training loop**: Running the fine-tuning process
6. **Model saving**: Saving the final model with extended context abilities

Sources: [finetune.py:28-258]()

### Supported Architectures

The training pipeline supports multiple model architectures:

```mermaid
flowchart LR
    A["Model Architecture"] --> B["LLaMA"]
    A --> C["Mistral"]
    
    B --> B1["LlamaForCausalLM"]
    B --> B2["LlamaConfig"]
    B --> B3["Default Context: 4096"]
    
    C --> C1["MistralForCausalLM"]
    C --> C2["MistralConfig"]
    C --> C3["Default Context: 8192"]
```

The architecture selection determines which model implementation and configuration classes are used, as well as the original maximum position embeddings value used for RoPE scaling.

Sources: [finetune.py:51-62]()

### RoPE Scaling Configuration

The core of the YaRN training pipeline is the configuration of RoPE scaling, which enables context length extension:

```mermaid
flowchart TD
    A["RoPE Scaling Configuration"] --> B["Type Selection"]
    A --> C["Scaling Factor"]
    A --> D["Original Max Position Embeddings"]
    A --> E["New Max Position Embeddings"]
    
    B --> B1["yarn"]
    B --> B2["linear"]
    B --> B3["ntk"]
    
    C --> C1["Typically 8x to 32x"]
    
    E --> E1["target_length = original_length * scaling_factor"]
```

The model's `rope_scaling` configuration controls how rotary positional embeddings are scaled to enable longer context windows. The example below shows how this is implemented in the `finetune.py` script:

Sources: [finetune.py:64-72]()

### Accelerate and DeepSpeed Integration

The training pipeline uses Accelerate for distributed training and DeepSpeed for memory optimization:

```mermaid
flowchart TD
    A["Training Acceleration"] --> B["Accelerate"]
    A --> C["DeepSpeed"]
    
    B --> B1["Multi-GPU Training"]
    B --> B2["Mixed Precision (bf16)"]
    B --> B3["Gradient Accumulation"]
    
    C --> C1["ZeRO Optimization"]
    C --> C2["Memory Efficiency"]
    C --> C3["Large Model Training"]
```

This setup allows training of large models like Llama-2-70b with extended context on limited hardware resources.

Sources: [finetune.py:37-48](), [finetune.py:136-153]()

### Parameter-Efficient Fine-tuning

The pipeline supports LoRA (Low-Rank Adaptation) for parameter-efficient fine-tuning:

```mermaid
flowchart TD
    A["LoRA Setup"] --> B["Target Modules"]
    A --> C["Configuration"]
    
    B --> B1["find_all_linear_names()"]
    
    C --> C1["LoraConfig"]
    C1 --> C2["r=16"]
    C1 --> C3["lora_alpha=64"]
    C1 --> C4["lora_dropout=0.05"]
```

When LoRA is enabled, only a small number of parameters are trained, making the fine-tuning process more efficient for large models.

Sources: [finetune.py:15-25](), [finetune.py:127-134]()

## Dataset Processing

The pipeline consumes datasets in a specific format that contains tokenized text data:

```mermaid
flowchart TD
    A["Dataset Loading"] --> B["HuggingFace Datasets"]
    B --> C["Tokenized Text Data"]
    C --> D["Process Dataset"]
    
    D --> E["Verify Required Fields"]
    E --> F["Add Labels if Missing"]
    F --> G["Add Attention Mask if Missing"]
    G --> H["Truncate if Requested"]
    
    I["Training Dataset"] --> I1["input_ids"]
    I --> I2["attention_mask"]
    I --> I3["labels"]
```

The dataset used for training contains pre-tokenized text, with each sample needing:
- `input_ids`: Tokenized input text
- `labels`: Typically identical to input_ids for language modeling
- `attention_mask`: Indicates which tokens to attend to

If any of these fields are missing, the pipeline adds them automatically.

Sources: [finetune.py:89-119](), [finetune.py:120-125]()

## Training Process

The training loop proceeds as follows:

```mermaid
flowchart TD
    A["Training Loop"] --> B["Batch Loading"]
    B --> C["Forward Pass"]
    C --> D["Loss Calculation"]
    D --> E["Backward Pass"]
    E --> F["Optimizer Step"]
    
    subgraph "Optional Features"
        G["Gradient Clipping"]
        H["Sliding Window Attention"]
        I["Checkpointing"]
        J["Loss Logging"]
    end
    
    E -.-> G
    B -.-> H
    F -.-> I
    F -.-> J
```

The training loop has several notable features:
1. **Sliding window attention scheduling**: Optionally changes the sliding window size during training
2. **Gradient accumulation**: Specified via `gradient_accumulate_every` parameter
3. **Checkpointing**: Saves model at specified intervals
4. **Loss logging**: Tracks training progress, optionally to a file or Weights & Biases

Sources: [finetune.py:192-232]()

### Model Saving

After training is complete, the model is saved with its extended context capabilities:

```mermaid
flowchart TD
    A["Model Saving"] --> B["Wait for All Processes"]
    B --> C["Get State Dict"]
    C --> D["Save with Hugging Face Methods"]
    
    C --> C1["DeepSpeed State Dict"]
    C --> C2["FSDP State Dict"]
```

The saving process handles different distributed training strategies, ensuring that the model is properly consolidated before saving.

Sources: [finetune.py:237-257]()

## Training Commands

The `train.sh` script demonstrates common training commands for various model sizes and context lengths. Here's a table of the key training scenarios:

| Model | Target Context | Command Parameters | Notes |
|-------|---------------|-------------------|-------|
| Llama-2-7b | 64K | `--model NousResearch/Llama-2-7b-hf --scaling-factor 16` | Base training |
| Llama-2-7b | 128K | `--model output/yarn-7b-64k --scaling-factor 32` | Continue from 64K model |
| Llama-2-13b | 64K | `--model NousResearch/Llama-2-13b-hf --scaling-factor 16` | Base training |
| Llama-2-70b | 32K | `--model NousResearch/Llama-2-70b-hf --scaling-factor 8 --learning-rate 0.00001 --lr-schedule constant` | Lower learning rate for larger model |
| Mistral-7b | 64K | `--model mistralai/Mistral-7B-v0.1 --architecture mistral --scaling-factor 8 --max-position-embeddings 16384 --sliding-window-attention-schedule 65536` | Using sliding window attention |

This training approach follows a progressive extension strategy, where models can be trained first to an intermediate context length (e.g., 64K) and then further extended (e.g., to 128K).

Sources: [train.sh:5-85]()

## Truncation Utility

The training pipeline includes a utility script for truncating datasets to a specified length:

```mermaid
flowchart LR
    A["truncate.py"] --> B["Load Dataset"]
    B --> C["Truncate Samples"]
    C --> D["Save Truncated Dataset"]
    
    C --> C1["Truncate input_ids"]
    C --> C2["Truncate labels"]
    C --> C3["Truncate attention_mask"]
```

This utility is used in the ablation studies to create datasets of specific lengths for comparing different scaling methods.

Sources: [truncate.py:1-22](), [train.sh:37-38]()

## Training Datasets

The training pipeline primarily uses two datasets:

1. **Books dataset** (`emozilla/pg_books-tokenized-bos-eos-chunked-65536`): Used for Llama models
2. **Long-Data-Collections** (`emozilla/yarn-train-tokenized-16k-mistral`): Used for Mistral models

These datasets contain long-context documents that are suitable for training the models to handle extended context lengths.

Sources: [train.sh:32-33](), [train.sh:68-70](), [finetune.py:280-281]()

---

