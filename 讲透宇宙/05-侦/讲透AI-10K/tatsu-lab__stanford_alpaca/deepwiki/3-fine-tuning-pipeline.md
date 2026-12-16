<!-- source: DeepWiki mcp.deepwiki.com · repo tatsu-lab/stanford_alpaca · page 3 Fine-tuning Pipeline · fetched 2026-11-19 -->

# Fine-tuning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This document describes the fine-tuning pipeline used in the Stanford Alpaca project to adapt pre-trained language models (primarily LLaMA) to follow instructions. The fine-tuning process takes the base LLaMA model and the instruction dataset to produce the Alpaca model capable of instruction-following behavior. For information about the instruction dataset itself, see [Instruction Dataset](#2), and for details on recovering model weights, see [Weight Recovery](#4).

## Pipeline Overview

The fine-tuning pipeline transforms a foundation model (LLaMA or OPT) into an instruction-following assistant (Alpaca) by using supervised learning on the instruction dataset. The pipeline consists of several key components:

```mermaid
flowchart TB
    subgraph "Inputs"
        A["Base Model (LLaMA/OPT)"]
        B["Instruction Dataset (alpaca_data.json)"]
    end
    
    subgraph "Fine-tuning Pipeline"
        C["train.py"]
        D["Model Arguments"]
        E["Data Arguments"]
        F["Training Arguments"]
        G["SupervisedDataset"]
        H["Data Preprocessing"]
        I["Token Embedding Resize"]
        J["Trainer"]
    end
    
    subgraph "Outputs"
        K["Fine-tuned Alpaca Model"]
    end
    
    A --> C
    B --> G
    G --> H
    H --> J
    D --> C
    E --> C
    F --> C
    C --> I
    I --> J
    J --> K
```

Sources: [README.md:108-154](), [train.py:182-218]()

## Pipeline Components and Data Flow

The following diagram shows the detailed data flow and transformations during the fine-tuning process:

```mermaid
flowchart LR
    A["alpaca_data.json"] --> B["SupervisedDataset"]
    B --> |"Format Instructions"| C["Prompt Templates"]
    C --> |"Tokenize"| D["Tokenized Data"]
    
    E["Pre-trained Model"] --> F["AutoModelForCausalLM"]
    G["Tokenizer"] --> H["smart_tokenizer_and_embedding_resize"]
    
    D --> I["DataCollator"]
    F --> J["Trainer"]
    H --> J
    I --> J
    
    J --> |"Train"| K["Fine-tuned Model"]
    
    subgraph "Data Processing"
        B
        C
        D
        I
    end
    
    subgraph "Model Processing"
        F
        G
        H
    end
    
    subgraph "Training Loop"
        J
    end
```

Sources: [train.py:126-179](), [train.py:182-218]()

## Hyperparameters and Configuration

The Stanford Alpaca project used the following hyperparameters for fine-tuning different model sizes:

| Hyperparameter | LLaMA-7B | LLaMA-13B |
|----------------|----------|-----------|
| Batch size     | 128      | 128       |
| Learning rate  | 2e-5     | 1e-5      |
| Epochs         | 3        | 5         |
| Max length     | 512      | 512       |
| Weight decay   | 0        | 0         |

These configurations are implemented through three main classes in the code:

1. `ModelArguments` - Defines the pre-trained model to use
2. `DataArguments` - Specifies the path to the training data
3. `TrainingArguments` - Controls training hyperparameters (batch size, learning rate, etc.)

Sources: [README.md:111-119](), [train.py:44-62]()

## Data Processing Subsystem

The data processing subsystem prepares the instruction dataset for training:

```mermaid
classDiagram
    class SupervisedDataset {
        +__init__(data_path, tokenizer)
        +__len__()
        +__getitem__(i)
        -input_ids
        -labels
    }
    
    class DataCollatorForSupervisedDataset {
        +tokenizer
        +__call__(instances)
    }
    
    class preprocess {
        +sources
        +targets
        +tokenizer
        +return Dict
    }
    
    class PROMPT_DICT {
        +prompt_input
        +prompt_no_input
    }
    
    SupervisedDataset --> preprocess: uses
    SupervisedDataset --> PROMPT_DICT: uses
    preprocess --> "_tokenize_fn": calls
    DataCollatorForSupervisedDataset --> "torch.nn.utils.rnn.pad_sequence": uses
```

The data processing works as follows:

1. `SupervisedDataset` loads and formats the instruction data.
2. It applies prompt templates based on whether the examples have input fields.
3. `preprocess` and `_tokenize_fn` convert text to token IDs and prepare labels for the loss function.
4. The `DataCollatorForSupervisedDataset` handles batching and padding.

Sources: [train.py:31-42](), [train.py:88-179]()

## Model Preparation

The model preparation phase adapts the pre-trained model for fine-tuning:

```mermaid
flowchart TB
    A["AutoModelForCausalLM.from_pretrained()"] --> B["Pre-trained Model"]
    C["AutoTokenizer.from_pretrained()"] --> D["Tokenizer"]
    
    B --> E["smart_tokenizer_and_embedding_resize()"]
    D --> E
    
    E --> F["Resized Model"]
    
    subgraph "Special Token Handling"
        G["Add PAD Token"]
        H["Add EOS Token"]
        I["Add BOS Token"]
        J["Add UNK Token"]
    end
    
    G --> E
    H --> E
    I --> E
    J --> E
```

Key steps in model preparation:

1. Load the pre-trained model and tokenizer from HuggingFace
2. Add special tokens if they're missing (PAD, EOS, BOS, UNK)
3. Resize token embeddings to accommodate the new special tokens

Sources: [train.py:65-86](), [train.py:186-212]()

## Training Process

The training process is orchestrated by the HuggingFace `Trainer` class:

```mermaid
sequenceDiagram
    participant Args as "ArgumentParser"
    participant Model as "AutoModelForCausalLM"
    participant Tokenizer as "AutoTokenizer"
    participant DataModule as "make_supervised_data_module"
    participant Trainer as "Trainer"
    
    Args->>Args: Parse command line arguments
    Args->>Model: model_args.model_name_or_path
    Args->>Tokenizer: model_args.model_name_or_path
    
    Model-->>Model: Load pre-trained model
    Tokenizer-->>Tokenizer: Load tokenizer
    Tokenizer-->>Tokenizer: Add special tokens
    
    Model-->>Model: Resize token embeddings
    
    Args->>DataModule: data_args
    Tokenizer->>DataModule: tokenizer
    DataModule-->>DataModule: Create SupervisedDataset
    DataModule-->>DataModule: Create DataCollator
    
    Model->>Trainer: model
    Tokenizer->>Trainer: tokenizer
    Args->>Trainer: training_args
    DataModule->>Trainer: data_module
    
    Trainer-->>Trainer: Train
    Trainer-->>Trainer: Save state
    Trainer-->>Trainer: Save model
```

The training function handles the entire process from argument parsing to model saving:

1. Parse command line arguments into dataclasses
2. Load pre-trained model and tokenizer
3. Configure special tokens and resize embeddings
4. Create supervised data module with dataset and collator
5. Initialize and run the trainer
6. Save trained model and training state

Sources: [train.py:182-218]()

## Memory Optimization Techniques

The fine-tuning pipeline includes several memory optimization techniques to enable training large models with limited hardware:

```mermaid
flowchart LR
    A["Memory Optimization Techniques"]
    
    A --> B["FSDP (Fully Sharded Data Parallel)"]
    A --> C["DeepSpeed Stage-3"]
    A --> D["LoRA (Low-Rank Adaptation)"]
    
    B --> B1["Parameter Sharding"]
    B --> B2["Gradient Sharding"]
    
    C --> C1["Parameter Offload"]
    C --> C2["Optimizer Offload"]
    
    D --> D1["Low-rank updates to attention layers"]
    D --> D2["Reduced parameter count"]
    
    subgraph "Command Line Parameters"
        E["--fsdp 'full_shard auto_wrap'"]
        F["--fsdp_transformer_layer_cls_to_wrap"]
        G["--deepspeed ./configs/default_offload_opt_param.json"]
    end
    
    B -.-> E
    B -.-> F
    C -.-> G
```

Three main approaches are discussed in the documentation:

1. **FSDP (Fully Sharded Data Parallel)** - Distributes model parameters across GPUs to reduce per-GPU memory usage
2. **DeepSpeed** - Provides various optimization strategies, including offloading to CPU
3. **LoRA (Low-Rank Adaptation)** - Fine-tunes only low-rank slices of the query, key, and value embedding heads

Sources: [README.md:185-215]()

## Usage Examples

### Fine-tuning LLaMA-7B

The following command runs the fine-tuning process on a machine with 4 A100 80G GPUs:

```bash
torchrun --nproc_per_node=4 --master_port=<your_random_port> train.py \
    --model_name_or_path <your_path_to_hf_converted_llama_ckpt_and_tokenizer> \
    --data_path ./alpaca_data.json \
    --bf16 True \
    --output_dir <your_output_dir> \
    --num_train_epochs 3 \
    --per_device_train_batch_size 4 \
    --per_device_eval_batch_size 4 \
    --gradient_accumulation_steps 8 \
    --evaluation_strategy "no" \
    --save_strategy "steps" \
    --save_steps 2000 \
    --save_total_limit 1 \
    --learning_rate 2e-5 \
    --weight_decay 0. \
    --warmup_ratio 0.03 \
    --lr_scheduler_type "cosine" \
    --logging_steps 1 \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --tf32 True
```

This configuration uses FSDP for memory optimization and achieves a global batch size of 128 (4 GPUs × 4 examples per batch × 8 gradient accumulation steps).

Sources: [README.md:127-154]()

### Fine-tuning with Memory Constraints

For users with limited GPU memory, the documentation recommends several approaches:

1. **Enable CPU offload with FSDP**:
   ```bash
   --fsdp "full_shard auto_wrap offload"
   ```

2. **Use DeepSpeed Stage-3 with offload**:
   ```bash
   --deepspeed "./configs/default_offload_opt_param.json"
   ```

3. **Consider LoRA** for reducing memory requirements from around 112GB to approximately 28GB (referenced but not directly implemented in the codebase).

Sources: [README.md:185-215]()

## Integration with the Broader System

The fine-tuning pipeline serves as the central transformation component in the Stanford Alpaca system:

```mermaid
flowchart LR
    subgraph "Input Systems"
        A["Data Generation System"] --> B["alpaca_data.json"]
        C["LLaMA/OPT Base Model"]
    end
    
    subgraph "Fine-tuning Pipeline"
        D["train.py"]
    end
    
    subgraph "Output Systems"
        E["Alpaca Model"]
        F["Weight Differential"] --> G["Weight Recovery"]
    end
    
    B --> D
    C --> D
    
    D --> E
    D --> F
```

The fine-tuning pipeline connects:
- Upstream to the data generation system that produces the instruction dataset
- Downstream to either direct model usage or the weight differential process for distribution

Sources: [README.md:14-19]()

---

