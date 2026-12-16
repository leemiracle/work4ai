<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/LongWriter · page 3 Training Pipeline · fetched 2026-11-19 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train/README.md](train/README.md)
- [train/main.py](train/main.py)
- [train/patch/tokenization_chatglm.py](train/patch/tokenization_chatglm.py)
- [train/scripts/llama3_longwriter_lora.sh](train/scripts/llama3_longwriter_lora.sh)

</details>



## Overview

The LongWriter Training Pipeline is a system for fine-tuning Large Language Models to enable the generation of extremely long texts (10,000+ words). This pipeline utilizes efficient training techniques including data packing, LoRA (Low-Rank Adaptation), and optimized batching methods to enhance model capabilities for producing coherent and high-quality long-form content.

This document covers the technical aspects of the training pipeline, including data preparation, model configuration, and the training process. For information about data construction, see [AgentWrite Pipeline](#4), and for evaluation details, see [Evaluation](#6).

```mermaid
flowchart TD
    subgraph "Training Pipeline Components"
        A["Data Preparation"] --> B["Model Configuration"]
        B --> C["Training Process"]
        C --> D["Model Output"]
    end

    subgraph "Data Preparation"
        A1["Tokenization\npre_tokenize_glm4.py/pre_tokenize_llama3.py"] --> A2["Data Organization\nsort_and_group.py"]
    end

    subgraph "Model Configuration"
        B1["Model Arguments"] --> B2["Training Arguments"]
        B2 --> B3["LoRA Configuration"]
    end

    subgraph "Training Process"
        C1["Dataset Loading"] --> C2["DeepSpeed Training"]
        C2 --> C3["Checkpointing"]
    end

    D --> E["LongWriter Models\nLongWriter-glm4-9b/LongWriter-llama3.1-8b"]
```

Sources: [train/main.py:1-155](), [train/README.md:1-32]()

## Architecture Overview

The training pipeline is built upon the LongAlign codebase with modifications for handling long-form content generation. It consists of several core components that work together to enable efficient training of LLMs for extended text generation.

```mermaid
classDiagram
    class ModelArguments {
        +model_name_or_path: str
        +pack_loss: bool
    }
    
    class DataArguments {
        +train_file: str
        +batch_method: str
        +preprocessing_num_workers: int
    }
    
    class TrainingArguments {
        +lora_enable: bool
        +lora_rank: int
        +lora_alpha: int
        +lora_dropout: float
    }
    
    class TrainerNoShuffle {
        +train()
        +save_model()
    }
    
    class LMDataset {
        +load()
        +preprocess()
    }
    
    class LMPackDataset {
        +load()
        +preprocess()
        +pack_sequences()
    }
    
    class LMSortDataset {
        +load()
        +preprocess()
        +sort_sequences()
    }
    
    ModelArguments --> TrainerNoShuffle
    DataArguments --> LMDataset
    DataArguments --> LMPackDataset
    DataArguments --> LMSortDataset
    LMDataset --> TrainerNoShuffle
    LMPackDataset --> TrainerNoShuffle
    LMSortDataset --> TrainerNoShuffle
    TrainingArguments --> TrainerNoShuffle
```

Sources: [train/main.py:5-153]()

## Data Preparation

Before training, raw data must be preprocessed and tokenized appropriately for the target model. The training pipeline supports two base models: GLM-4-9B and Meta-Llama-3.1-8B, each requiring specific tokenization approaches.

### Tokenization Process

The tokenization process converts raw text data into tokenized format using the tokenizer of the corresponding model:

1. For GLM-4-9B models: Use `pre_tokenize_glm4.py`
2. For Llama-3.1-8B models: Use `pre_tokenize_llama3.py`

The input data should be formatted as follows:

```json
{
    "messages": [{"role": "user", "content": "..."}, 
                 {"role": "assistant", "content": "..."}, ...]
}
```

### Data Organization

After tokenization, the data is organized for efficient training using a packing strategy, which helps optimize memory usage and computational efficiency during training:

```bash
python sort_and_group.py --train_file ./data/glm4/longwriter
```

This step arranges the tokenized data for packed training, which allows multiple shorter sequences to be combined into a single training sample, maximizing computational efficiency.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["Tokenization Step\npre_tokenize_glm4.py/pre_tokenize_llama3.py"]
    B --> C["Tokenized Data"]
    C --> D["Data Organization\nsort_and_group.py"]
    D --> E["Packed Training Data"]
    E --> F["LMPackDataset/LMSortDataset"]
```

Sources: [train/README.md:3-16]()

## Model Configuration

The training pipeline supports multiple configuration options to customize the training process according to specific requirements.

### Model Arguments

The `ModelArguments` class defines parameters related to the base model:

| Parameter | Description | Default |
|-----------|-------------|---------|
| model_name_or_path | Path to the pretrained model | "THUDM/glm-4-9b" |
| pack_loss | Whether to use packing loss | False |

### Training Arguments

The `TrainingArguments` class extends `transformers.Seq2SeqTrainingArguments` and adds parameters specific to the LongWriter training process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| lora_enable | Enable LoRA training | False |
| lora_rank | LoRA rank | 64 |
| lora_alpha | LoRA alpha | 32 |
| lora_dropout | LoRA dropout | 0.05 |

### LoRA Configuration

Low-Rank Adaptation (LoRA) is a parameter-efficient fine-tuning method that significantly reduces the number of trainable parameters while maintaining performance. The LongWriter training pipeline configures LoRA as follows:

```python
lora_config = LoraConfig(
    r=training_args.lora_rank,
    lora_alpha=training_args.lora_alpha,
    target_modules='all-linear',
    lora_dropout=training_args.lora_dropout,
    bias='none',
    task_type="CAUSAL_LM",
)
```

LoRA parameters can be adjusted in the training script, as shown in the example script for Llama-3.1:

```bash
--lora_enable True
--lora_alpha 64
--lora_rank 32
```

Sources: [train/main.py:13-46](), [train/scripts/llama3_longwriter_lora.sh:1-33]()

## Dataset Handling

The training pipeline implements three dataset classes to handle different batching methods:

### Dataset Types

1. **LMDataset** - Basic dataset implementation for naive batching
2. **LMPackDataset** - Implementation for packed-sequence training
3. **LMSortDataset** - Implementation for length-sorted training

Each dataset type has a corresponding data collator that prepares batches for training:

```mermaid
flowchart TD
    A["make_supervised_data_module()"] --> B{"batch_method?"}
    B -->|"naive"| C["LMDataset"]
    B -->|"pack"| D["LMPackDataset"]
    B -->|"sort"| E["LMSortDataset"]
    
    C --> F["DataCollatorForLMDataset"]
    D --> G["DataCollatorForLMPackDataset"]
    E --> F
    
    F --> H["TrainerNoShuffle"]
    G --> H
```

The batch method can be specified in the training script:

```bash
--batch_method "pack"
```

Sources: [train/main.py:47-100](), [train/scripts/llama3_longwriter_lora.sh:32]()

## Training Process

The training process is managed by the `train()` function in `main.py`, which:

1. Parses command-line arguments
2. Loads the pretrained model and tokenizer
3. Applies LoRA configuration if enabled
4. Prepares the dataset
5. Creates a trainer instance
6. Runs the training and saves the model

### DeepSpeed Integration

The training pipeline integrates with DeepSpeed for distributed training and memory optimization. The configuration is specified in a DeepSpeed configuration file (e.g., `ds_config/stage3.json`):

```bash
--deepspeed ds_config/stage3.json
```

Training is launched using the DeepSpeed CLI:

```bash
deepspeed --include localhost:0,1,2,3,4,5,6,7 main.py [arguments]
```

### Custom Tokenizer for GLM-4

When training with GLM-4-9B, a custom tokenizer implementation is required. The training pipeline includes a patched tokenizer (`tokenization_chatglm.py`) that adds special handling for the GLM-4 model.

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Main as main.py
    participant ModelLoader as Model Loading
    participant Tokenizer as Tokenizer
    participant Dataset as Dataset Loading
    participant Trainer as TrainerNoShuffle
    
    CLI->>Main: Parse arguments
    Main->>ModelLoader: Load model
    Main->>Tokenizer: Load tokenizer
    
    alt lora_enable == True
        Main->>ModelLoader: Apply LoRA config
    end
    
    Main->>Dataset: Load dataset
    Main->>Trainer: Create trainer
    Trainer->>Trainer: Train model
    Trainer->>Main: Save model
```

Sources: [train/main.py:102-155](), [train/scripts/llama3_longwriter_lora.sh:3-33](), [train/patch/tokenization_chatglm.py:1-264]()

## Environment and Requirements

The training pipeline has specific environment requirements for different models:

| Model | Transformers Version | Other Requirements |
|-------|---------------------|-------------------|
| GLM-4-9B | 4.33.0 | flash-attn>=2.0.0 |
| Llama-3.1-8B | 4.43.0 | - |
| DeepSpeed | 0.14.4 | (Recommended) |

## Common Issues and Solutions

The training pipeline documentation includes solutions for common issues:

1. **DeepSpeedZeroConfig Error**
   - Issue: `stage3_prefetch_bucket_size Input should be a valid integer, got a number with a fractional part`
   - Solution: Downgrade to `deepspeed==0.14.4`

2. **GLM-4-9B Tokenizer Error**
   - Issue: `return self.mergeable_ranks[token] KeyError: '<|endoftext|>'`
   - Solution: Replace tokenization and modeling files with provided patches

3. **GLM-4-9B Shape Error**
   - Issue: `RuntimeError: shape '[32768, -1, 1, 32, 2]' is invalid for...`
   - Solution: Modify the `"seq_length"` in `config.json` from 8192 to 131072

Sources: [train/README.md:27-32]()

## Training Command Example

Below is an example command for training the LongWriter-llama3.1-8b model using LoRA:

```bash
deepspeed --include localhost:0,1,2,3,4,5,6,7 main.py \
--model_name_or_path meta-llama/Meta-Llama-3.1-8B \
--train_file ./data/llama3/longwriter \
--output_dir ./output/llama3/longwriter \
--num_train_epochs 4 \
--lora_enable True \
--lora_alpha 64 \
--lora_rank 32 \
--per_device_train_batch_size 1 \
--gradient_accumulation_steps 1 \
--learning_rate 1e-5 \
--weight_decay 0.1 \
--warmup_ratio 0.03 \
--lr_scheduler_type cosine \
--deepspeed ds_config/stage3.json \
--bf16 \
--batch_method "pack" \
--pack_loss
```

Sources: [train/scripts/llama3_longwriter_lora.sh:3-33]()

## Relationship to Other Components

The Training Pipeline is a central component in the LongWriter system, connecting to several other key elements:

```mermaid
flowchart TB
    subgraph "Data Generation"
        A["AgentWrite Pipeline"] --> B["LongWriter-6k Dataset"]
    end
    
    subgraph "Training Pipeline"
        C["Data Preparation"] --> D["Model Configuration"]
        D --> E["Training Process"]
    end
    
    subgraph "Deployment & Evaluation"
        F["Transformers Deployment"]
        G["vLLM Deployment"]
        H["Evaluation System"]
    end
    
    B --> C
    E --> I["LongWriter Models"]
    I --> F
    I --> G
    I --> H
```

The Training Pipeline uses the LongWriter-6k dataset (generated by the AgentWrite pipeline) for training, and produces the LongWriter models that are then deployed and evaluated using separate components.

Sources: [README.md:5-77]()

---

