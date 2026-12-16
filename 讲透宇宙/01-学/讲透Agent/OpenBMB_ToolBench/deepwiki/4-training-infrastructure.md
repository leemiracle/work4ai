<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/ToolBench · page 4 Training Infrastructure · fetched 2026-11-13 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds_configs/stage2.json](ds_configs/stage2.json)
- [ds_configs/stage3.json](ds_configs/stage3.json)
- [scripts/train_toolllama.sh](scripts/train_toolllama.sh)
- [scripts/train_toolllama_lora.sh](scripts/train_toolllama_lora.sh)
- [toolbench/train/train.py](toolbench/train/train.py)
- [toolbench/train/train_lora.py](toolbench/train/train_lora.py)

</details>



This page documents the training infrastructure for ToolLLaMA models in the ToolBench project. It covers the architecture, data processing pipeline, and training methods employed to develop tool-augmented language models.

For details on model architecture, see [ToolLLaMA Models](#2) and [Model Architecture](#2.1). For information about data preparation, see [Data Collection and Preparation](#3).

## System Overview

The training infrastructure in ToolBench provides a flexible framework for fine-tuning large language models with tool-use capabilities. It supports both full parameter fine-tuning and parameter-efficient approaches like LoRA (Low-Rank Adaptation).

```mermaid
flowchart TD
    subgraph "Training Infrastructure"
        direction TB
        Input["Input Data JSON"] --> DataLoading["Data Loading & Processing"]
        DataLoading --> TokenizedData["Tokenized Conversations"]
        TokenizedData --> |"Format for Training"| TrainingLoop["Training Loop"]
        
        subgraph "Model Initialization"
            BaseModel["Base LLaMA Model"] --> |"Optional: Context Extension"| ExtendedModel["Extended Context Model"]
            ExtendedModel --> |"Full Fine-tuning"| FullFT["Full Parameter Training"]
            ExtendedModel --> |"LoRA"| LoRAFT["Parameter-Efficient Training"]
        end
        
        ModelInit["Model Initialization"] --> TrainingLoop
        
        TrainingLoop --> |"DeepSpeed/FSDP"| DistTraining["Distributed Training"]
        DistTraining --> SavedModel["Trained ToolLLaMA Model"]
    end
```

Sources: [toolbench/train/train.py](), [toolbench/train/train_lora.py]()

## Data Processing Pipeline

The training infrastructure uses a sophisticated data processing pipeline that handles conversation-based training data, applying appropriate templates and tokenization for model consumption.

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        direction LR
        RawData["JSON Training Data"] --> |"make_supervised_data_module()"| DataModule["Supervised Data Module"]
        
        DataModule --> |"Eager Loading"| SupervisedDS["SupervisedDataset"]
        DataModule --> |"Lazy Loading"| LazyDS["LazySupervisedDataset"]
        
        SupervisedDS --> |"preprocess()"| TokenizedBatch["Tokenized Batches"]
        LazyDS --> |"preprocess() on-demand"| TokenizedBatch
        
        subgraph "Preprocessing Details"
            direction TB
            Conv["Conversation Template"] --> |"Apply Template"| Formatted["Formatted Dialogues"]
            Formatted --> |"Tokenize"| InputIDs["input_ids"]
            InputIDs --> |"Mask for LLM Output"| Labels["labels"]
            InputIDs --> |"Non-padding Tokens"| AttentionMask["attention_mask"]
        end
    end
```

Sources: [toolbench/train/train.py:90-222](), [toolbench/train/train.py:225-248]()

## Training Methods

The infrastructure supports two primary training methods, each with its own advantages.

### Full Fine-tuning

Full fine-tuning updates all parameters of the language model. This approach offers maximum performance but requires significant computational resources.

```mermaid
flowchart TD
    subgraph "Full Fine-tuning Process"
        direction TB
        Data["Training Data"] --> Trainer["Trainer"]
        BaseModel["Base LLaMA Model"] --> |"Load & Initialize"| FullModel["Full Parameter Model"]
        FullModel --> Trainer
        Trainer --> |"Update All Parameters"| TrainedModel["Trained ToolLLaMA"]
        
        subgraph "Training Configuration"
            direction LR
            FSDP["FSDP Sharding"] --- GradCheck["Gradient Checkpointing"]
            GradCheck --- SeqExpand["Sequence Length Expansion"]
        end
    end
```

Sources: [toolbench/train/train.py:251-295](), [scripts/train_toolllama.sh]()

### LoRA Fine-tuning

LoRA (Low-Rank Adaptation) is a parameter-efficient fine-tuning method that updates only a small subset of adapter parameters while keeping the base model frozen.

```mermaid
flowchart TD
    subgraph "LoRA Fine-tuning Process"
        direction TB
        Data["Training Data"] --> Trainer["Trainer"]
        BaseModel["Base LLaMA Model"] --> |"Load & Initialize"| FrozenModel["Frozen Base Parameters"]
        
        subgraph "LoRA Configuration"
            direction LR
            LoRAR["LoRA Rank (r=8)"] --- LoRAAlpha["LoRA Alpha (16)"]
            LoRAAlpha --- TargetModules["Target Modules (q_proj, v_proj)"]
            TargetModules --- LoRADropout["LoRA Dropout (0.05)"]
        end
        
        FrozenModel --> |"Add LoRA Adapters"| AdapterModel["Model with LoRA Adapters"]
        AdapterModel --> Trainer
        Trainer --> |"Update Only LoRA Parameters"| TrainedModel["ToolLLaMA-LoRA"]
    end
```

Sources: [toolbench/train/train_lora.py:43-51](), [toolbench/train/train_lora.py:115-123](), [scripts/train_toolllama_lora.sh]()

## Distributed Training Architecture

The training infrastructure leverages advanced distributed training techniques to handle large language models efficiently.

```mermaid
flowchart TD
    subgraph "Distributed Training Architecture"
        direction TB
        DataParallel["Data Parallelism"] --> FSDP["Fully Sharded Data Parallel"]
        DataParallel --> DeepSpeed["DeepSpeed"]
        
        DeepSpeed --> ZeRO2["ZeRO Stage 2"]
        DeepSpeed --> ZeRO3["ZeRO Stage 3"]
        
        subgraph "ZeRO Optimization"
            direction LR
            ShardOptim["Optimizer State Sharding"] --- GradientSharding["Gradient Sharding"]
            GradientSharding --- ParamSharding["Parameter Sharding (Stage 3)"]
            ParamSharding --- CPUOffload["CPU Offloading"]
        end
        
        FSDP --> |"Used for Full FT"| FullFT["Full Fine-tuning"]
        ZeRO2 --> |"Used for LoRA"| LoRAFT["LoRA Fine-tuning"]
        ZeRO3 --> |"Alternative for Large Models"| LargeScale["Large-scale Training"]
    end
```

Sources: [scripts/train_toolllama.sh:24-25](), [scripts/train_toolllama_lora.sh:26](), [ds_configs/stage2.json:30-42](), [ds_configs/stage3.json:30-48]()

## Training Configurations

### Common Parameters

The training infrastructure uses dataclasses to define configurations for model, data, and training.

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Model Arguments | `model_name_or_path` | Path to pretrained model |
| Data Arguments | `data_path`, `eval_data_path`, `conv_template`, `lazy_preprocess` | Data loading configuration |
| Training Arguments | `source_model_max_length`, `model_max_length`, `output_dir`, `learning_rate` | Training process configuration |
| LoRA Arguments | `lora_r`, `lora_alpha`, `lora_target_modules`, `lora_dropout` | LoRA-specific configuration |

Sources: [toolbench/train/train.py:36-70](), [toolbench/train/train_lora.py:43-52]()

### Context Length Extension

The infrastructure includes a special feature for extending the context length of the base model, allowing ToolLLaMA to handle longer sequences.

```mermaid
flowchart LR
    subgraph "Context Length Extension"
        direction TB
        BaseModel["Base LLaMA (2048 tokens)"] --> |"replace_llama_with_condense()"| ExtendedModel["Extended LLaMA (8192 tokens)"]
        
        subgraph "Implementation Details"
            direction LR
            CondenseRatio["Condense Ratio (4x)"] --- PositionalEmbedding["Modified Positional Embedding"]
            PositionalEmbedding --- AttentionMechanism["Adapted Attention Mechanism"]
        end
    end
```

Sources: [toolbench/train/train.py:258-261](), [toolbench/train/train_lora.py:102-105](), [scripts/train_toolllama.sh:27-28](), [scripts/train_toolllama_lora.sh:22-23]()

## Training Scripts

The repository provides convenient scripts for launching training jobs with pre-configured settings.

### Full Fine-tuning Script

```bash
# Using FSDP (Fully Sharded Data Parallel)
torchrun --nproc_per_node=2 --master_port=20001 toolbench/train/train.py \
    --model_name_or_path huggyllama/llama-7b \
    --data_path data/toolllama_G123_dfs_train.json \
    --conv_template tool-llama-single-round \
    --fsdp "full_shard auto_wrap" \
    --fsdp_transformer_layer_cls_to_wrap 'LlamaDecoderLayer' \
    --source_model_max_length 2048 \
    --model_max_length 8192
```

Sources: [scripts/train_toolllama.sh]()

### LoRA Fine-tuning Script

```bash
# Using DeepSpeed ZeRO Stage 2
deepspeed --master_port=20001 toolbench/train/train_lora.py \
    --model_name_or_path huggyllama/llama-7b \
    --data_path data/toolllama_G123_dfs_train.json \
    --conv_template tool-llama-single-round \
    --deepspeed ds_configs/stage2.json \
    --source_model_max_length 2048 \
    --model_max_length 8192
```

Sources: [scripts/train_toolllama_lora.sh]()

## Training Workflow Integration

The training infrastructure integrates with the broader ToolBench ecosystem, connecting with data collection and evaluation components.

```mermaid
flowchart TD
    subgraph "Training Workflow Integration"
        direction TB
        DataCollection["Data Collection"] --> |"Processed Training Data"| TrainingInfra["Training Infrastructure"]
        TrainingInfra --> |"Fine-tuned Models"| ModelVariants["ToolLLaMA Variants"]
        ModelVariants --> |"Performance Assessment"| ToolEval["ToolEval System"]
        
        subgraph "Training Infrastructure Components"
            direction LR
            DataProcessing["Data Processing"] --- ModelTraining["Model Training"]
            ModelTraining --- DistributedExecution["Distributed Execution"]
            DistributedExecution --- CheckpointManagement["Checkpoint Management"]
        end
        
        subgraph "Model Variants Output"
            direction LR
            ToolLLaMA7B["ToolLLaMA-7B"] --- ToolLLaMALoRA["ToolLLaMA-LoRA"]
        end
    end
```

Sources: [toolbench/train/train.py](), [toolbench/train/train_lora.py]()

## Technical Implementation Details

### Dataset Classes

The training infrastructure uses two main dataset classes:

1. **SupervisedDataset**: Processes all data at initialization
2. **LazySupervisedDataset**: Processes data on-demand during training

Both implement the PyTorch Dataset interface and are responsible for:
- Applying conversation templates to structure the dialogues
- Tokenizing the conversations
- Generating appropriate labels for training
- Masking the input so the model is only trained on assistant outputs

Sources: [toolbench/train/train.py:169-222]()

### Token Masking Strategy

A key aspect of the training process is the masking strategy that ensures the model is only trained to predict the assistant's responses, not the user inputs or system prompts.

```mermaid
flowchart LR
    subgraph "Token Masking Strategy"
        direction TB
        Input["Full Conversation"] --> |"Tokenize"| TokenizedInput["Tokenized Sequence"]
        TokenizedInput --> |"Create Target Copy"| TargetSeq["Target Sequence"]
        TargetSeq --> |"Mask Non-Assistant Tokens"| MaskedTarget["Masked Target"]
        
        subgraph "Masking Logic"
            direction LR
            FindSep["Find Separator Tokens"] --> SplitTurns["Split Into Turns"]
            SplitTurns --> IdentifyPrefix["Identify Instruction Prefix"] 
            IdentifyPrefix --> ApplyMask["Apply IGNORE_TOKEN_ID"]
        end
    end
```

Sources: [toolbench/train/train.py:119-161]()

## Hardware Requirements

The training infrastructure is designed to work with varying hardware setups:

| Training Method | Minimum GPU Memory | Optimal Configuration | Training Time (Approximate) |
|-----------------|-------------------|----------------------|----------------------------|
| Full Fine-tuning | 2× A100 80GB | 8× A100 80GB | 1-2 days (2 epochs) |
| LoRA Fine-tuning | 1× A100 40GB | 4× A100 40GB | 12-24 hours (5 epochs) |

Sources: [scripts/train_toolllama.sh:2](), [scripts/train_toolllama_lora.sh]()

---

