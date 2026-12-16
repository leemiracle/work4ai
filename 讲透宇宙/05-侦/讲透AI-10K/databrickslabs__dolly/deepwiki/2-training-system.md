<!-- source: DeepWiki mcp.deepwiki.com · repo databrickslabs/dolly · page 2 Training System · fetched 2026-11-19 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_dolly.py](train_dolly.py)
- [training/trainer.py](training/trainer.py)

</details>



## Purpose and Scope

The Training System in the Dolly repository provides a complete pipeline for fine-tuning large language models (specifically EleutherAI's Pythia models) on instruction-following data. This system handles the entire process from data preparation through model training to evaluation and saving of the fine-tuned model.

For information about using the trained models for inference, see the [Inference System](#4) page. For details about hardware-specific configurations, see the [Hardware Configurations](#3) page.

## System Architecture Overview

The training system consists of a main script (`train_dolly.py`) that orchestrates the training process, and a core training module (`training/trainer.py`) that implements the training logic. The system is designed to work with different GPU types (A100, A10, V100) and uses DeepSpeed for distributed training.

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["Configuration Setup"]
    B --> C["Hardware Configuration"]
    C --> D["DeepSpeed Config Files"]
    B --> E["Training Parameters"]
    D & E --> F["training.trainer.train()"]
    F --> G["load_model()"]
    F --> H["load_training_dataset()"]
    G & H --> I["Trainer.train()"]
    I --> J["trainer.save_model()"]
    J --> K["generate_response()"]
```

Sources: [train_dolly.py:57-202](), [training/trainer.py:182-288]()

## Data Flow

The following diagram illustrates how data flows through the training system:

```mermaid
flowchart LR
    A["databricks-dolly-15k Dataset"] --> B["load_training_dataset()"]
    B --> C["PROMPT_WITH_INPUT_FORMAT/PROMPT_NO_INPUT_FORMAT"]
    C --> D["preprocess_dataset()"]
    D --> E["preprocess_batch()"]
    E --> F["tokenizer()"]
    F --> G["Dataset.train_test_split()"]
    G --> H["DataCollatorForCompletionOnlyLM"]
    H --> I["Trainer"]
    I --> J["train()"]
```

Sources: [training/trainer.py:88-117](), [training/trainer.py:148-179](), [training/trainer.py:224-230]()

## Core Components

### 1. Train Script

The `train_dolly.py` script is the entry point for the training system. It handles:
- Configuration setup and parameter processing
- GPU hardware selection and configuration
- DeepSpeed configuration selection
- Training launch
- Model loading and testing after training

```mermaid
flowchart TD
    A["train_dolly.py"] --> B["Parse Parameters"]
    B --> C["Set Output Directories"]
    C --> D["Select GPU Configuration"]
    D --> E["Configure Batch Size"]
    E --> F["Launch DeepSpeed"]
    F --> G["training.trainer Module"]
    G --> H["Generate Test Responses"]
```

Sources: [train_dolly.py:57-77](), [train_dolly.py:121-132](), [train_dolly.py:155-171]()

### 2. Trainer Module

The `training/trainer.py` module contains the core training logic:
- Dataset loading and preprocessing
- Model and tokenizer loading and configuration
- Training execution with DeepSpeed integration
- Model evaluation and saving

```mermaid
flowchart TD
    A["training.trainer"] --> B["load_training_dataset()"]
    A --> C["load_tokenizer()"]
    A --> D["load_model()"]
    A --> E["preprocess_dataset()"]
    A --> F["train()"]
    B & C & D & E --> F
    F --> G["Trainer.train()"]
    G --> H["Trainer.save_model()"]
```

Sources: [training/trainer.py:88-117](), [training/trainer.py:120-145](), [training/trainer.py:182-288]()

### 3. Data Preparation

The system processes the training data in several steps:

```mermaid
flowchart LR
    A["databricks-dolly-15k"] --> B["load_training_dataset()"]
    B --> C["Format with Templates"]
    C --> D["Add Text Field"]
    D --> E["preprocess_dataset()"]
    E --> F["Tokenization"]
    F --> G["Filter Truncated Records"]
    G --> H["Dataset Shuffle"]
    H --> I["Train/Test Split"]
```

Sources: [training/trainer.py:88-117](), [training/trainer.py:148-179]()

The system uses different prompt formats for instructions with and without input context:

| Format Type | Template | Usage |
|-------------|----------|-------|
| No Input    | `PROMPT_NO_INPUT_FORMAT` | For instructions without additional context |
| With Input  | `PROMPT_WITH_INPUT_FORMAT` | For instructions with additional context |

Sources: [training/trainer.py:98-116]()

### 4. Custom Data Collator

The system uses a custom data collator that ensures the model is only trained to predict the response part of the prompt:

```mermaid
flowchart TD
    A["DataCollatorForCompletionOnlyLM"] --> B["Inherit from DataCollatorForLanguageModeling"]
    B --> C["Override torch_call()"]
    C --> D["Find response_token_ids"]
    D --> E["Mask tokens before response"]
    E --> F["Return modified batch"]
```

Sources: [training/trainer.py:48-77]()

The data collator works by:
1. Finding the starting position of the response token in each input sequence
2. Setting the loss mask (`labels`) to `-100` for all tokens before the response
3. This ensures the model is only trained to predict the tokens in the response, not the instruction or input

### 5. DeepSpeed Integration

The system uses DeepSpeed for distributed training:

```mermaid
flowchart LR
    A["GPU Selection"] --> B{"gpu_family"}
    B -->|"a100"| C["a100_config.json"]
    B -->|"a10"| D["a10_config.json"]
    B -->|"v100"| E["v100_config.json"]
    C & D & E --> F["deepspeed Command"]
    F --> G["training.trainer Module"]
    G --> H["TrainingArguments.deepspeed"]
```

Sources: [train_dolly.py:121-132](), [train_dolly.py:155-171](), [training/trainer.py:242-265]()

The DeepSpeed configuration includes:
- ZeRO optimization for memory efficiency
- Precision format (BF16, FP16) based on GPU family
- Gradient accumulation settings
- Optimizer settings

## Training Parameters and Configuration

The system supports numerous training parameters and configuration options:

| Parameter | Description | Default | Source |
|-----------|-------------|---------|--------|
| `input_model` | Pretrained model to fine-tune | `EleutherAI/pythia-12b` | [train_dolly.py:70-73]() |
| `num_gpus` | Number of GPUs to use | Auto-detected | [train_dolly.py:74]() |
| `local_training_root` | Local directory for training outputs | `/local_disk0/dolly_training` | [train_dolly.py:96-104]() |
| `dbfs_output_root` | DBFS directory for outputs | `/dbfs/dolly_training` | [train_dolly.py:106-108]() |
| `gpu_family` | GPU type (a100, a10, v100) | `a100` | [train_dolly.py:78]() |
| `epochs` | Number of training epochs | 2 | [train_dolly.py:159]() |
| `batch_size` | Per-device batch size | GPU-dependent | [train_dolly.py:127-132]() |
| `lr` | Learning rate | 5e-6 | [train_dolly.py:170]() |
| `bf16` | Whether to use BF16 precision | GPU-dependent | [train_dolly.py:141-144]() |

Sources: [train_dolly.py:57-77](), [training/trainer.py:291-323]()

## Hardware-Specific Configurations

The system has specialized configurations for different GPU types:

| GPU Type | Configuration File | Batch Size | Precision | Other Settings |
|----------|-------------------|------------|-----------|----------------|
| A100 | `a100_config.json` | 6 | BF16 | ZeRO Stage 3 |
| A10 | `a10_config.json` | 4 | BF16 | ZeRO Stage 3, 8-bit quantization |
| V100 | `v100_config.json` | 3 | FP16 | ZeRO Stage 3, CPU offloading |

Sources: [train_dolly.py:121-144]()

## Training Process Flow

The end-to-end training process follows these steps:

```mermaid
flowchart TD
    A["train_dolly.py (Main Script)"] --> B["Parse Parameters"]
    B --> C["Select GPU Config"]
    C --> D["Configure Batch Size"]
    D --> E["Launch DeepSpeed"]
    E --> F["training.trainer.train()"]
    F --> G["Set Seed"]
    G --> H["Load Model & Tokenizer"]
    H --> I["Preprocess Dataset"]
    I --> J["Create Train/Test Split"]
    J --> K["Create DataCollator"]
    K --> L["Set TrainingArguments"]
    L --> M["Initialize Trainer"]
    M --> N["Execute Trainer.train()"]
    N --> O["Save Model"]
    O --> P["Load Model for Testing"]
    P --> Q["Generate Sample Responses"]
```

Sources: [train_dolly.py:155-202](), [training/trainer.py:182-288]()

## Key Algorithm: Completion-Only Language Modeling

One of the most important technical aspects of the training system is the implementation of completion-only language modeling through the custom `DataCollatorForCompletionOnlyLM` class. This approach ensures the model is only trained to predict the response part of the prompt, not the instruction itself.

When processing each batch, the collator:

1. Takes a batch of tokenized examples
2. Identifies where the response starts in each sequence by finding the `RESPONSE_KEY_NL` token
3. Sets all label values before this token to `-100`, which tells PyTorch to ignore these tokens in the loss calculation
4. This forces the model to learn only to predict the response tokens, not the instruction tokens

This technique is crucial for instruction tuning as it allows the model to focus exclusively on generating appropriate responses to instructions rather than learning to repeat the instructions themselves.

Sources: [training/trainer.py:48-77]()

## Using the Training System

To use the training system, you can run the `train_dolly.py` script in a Databricks notebook or as a standalone script with DeepSpeed:

```bash
deepspeed --num_gpus=8 \
    --module training.trainer \
    --input-model EleutherAI/pythia-12b \
    --deepspeed config/a100_config.json \
    --epochs 2 \
    --local-output-dir /path/to/output \
    --dbfs-output-dir /dbfs/path/to/output \
    --per-device-train-batch-size 6 \
    --per-device-eval-batch-size 6 \
    --logging-steps 10 \
    --save-steps 200 \
    --eval-steps 50 \
    --warmup-steps 50 \
    --lr 5e-6 \
    --bf16 true
```

Source: [train_dolly.py:155-171]()

The training system will:
1. Load the specified pretrained model
2. Fine-tune it on the databricks-dolly-15k dataset
3. Save checkpoints during training
4. Save the final model to the specified output directories
5. Load the model for testing and generate sample responses

For more information on the specific training script parameters, see the [Training Script](#2.1) page. For details about the training dataset, see the [Training Data](#2.3) page.

---

