<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM3 · page 4 Fine-tuning and Model Customization · fetched 2026-11-19 -->

# Fine-tuning and Model Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetune_demo/README.md](finetune_demo/README.md)
- [finetune_demo/README_en.md](finetune_demo/README_en.md)
- [finetune_demo/finetune_hf.py](finetune_demo/finetune_hf.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the fine-tuning system for ChatGLM3-6B, providing comprehensive guidance on customizing the model for specific tasks and domains. The fine-tuning framework supports multiple methodologies including Supervised Fine-tuning (SFT), LoRA (Low-Rank Adaptation), and P-Tuning v2, enabling efficient model adaptation while preserving the base model's capabilities.

For information about the base model architecture and tokenization, see [Model and Tokenizer System](#2.1). For deployment of fine-tuned models, see [Hardware-Specific Deployment Strategies](#7.2).

## Fine-tuning Architecture Overview

The ChatGLM3 fine-tuning system is built around a modular architecture that separates data processing, configuration management, and training execution:

**Fine-tuning System Architecture**
```mermaid
graph TB
    subgraph "Data Layer"
        RawData["Raw Training Data<br/>(JSON/JSONL files)"]
        DataManager["DataManager<br/>finetune_hf.py:232"]
        ProcessedData["Processed Datasets<br/>(train/val/test splits)"]
    end
    
    subgraph "Configuration Layer"
        DataConfig["DataConfig<br/>finetune_hf.py:134"]
        FinetuningConfig["FinetuningConfig<br/>finetune_hf.py:158"]
        PeftConfig["PeftConfig<br/>(LoRA/P-Tuning configs)"]
        TrainingArgs["Seq2SeqTrainingArguments<br/>HuggingFace Transformers"]
    end
    
    subgraph "Processing Layer"
        ProcessBatch["process_batch()<br/>finetune_hf.py:275"]
        ProcessBatchEval["process_batch_eval()<br/>finetune_hf.py:329"]
        DataCollator["DataCollatorForSeq2Seq<br/>finetune_hf.py:42"]
    end
    
    subgraph "Training Layer"
        LoadModel["load_tokenizer_and_model()<br/>finetune_hf.py:384"]
        Seq2SeqTrainer["Seq2SeqTrainer<br/>finetune_hf.py:70"]
        ComputeMetrics["compute_metrics()<br/>finetune_hf.py:419"]
    end
    
    subgraph "Output Layer"
        FullModel["Full Fine-tuned Model<br/>(SFT output)"]
        AdapterModel["Adapter Weights<br/>(LoRA/P-Tuning output)"]
        Checkpoints["Training Checkpoints<br/>(resume capability)"]
    end
    
    RawData --> DataManager
    DataManager --> ProcessedData
    DataConfig --> FinetuningConfig
    PeftConfig --> FinetuningConfig
    TrainingArgs --> FinetuningConfig
    
    ProcessedData --> ProcessBatch
    ProcessedData --> ProcessBatchEval
    ProcessBatch --> DataCollator
    ProcessBatchEval --> DataCollator
    
    FinetuningConfig --> LoadModel
    LoadModel --> Seq2SeqTrainer
    DataCollator --> Seq2SeqTrainer
    ComputeMetrics --> Seq2SeqTrainer
    
    Seq2SeqTrainer --> FullModel
    Seq2SeqTrainer --> AdapterModel
    Seq2SeqTrainer --> Checkpoints
```

Sources: [finetune_demo/finetune_hf.py:1-576]()

## Supported Fine-tuning Methods

The system supports three primary fine-tuning approaches, each with distinct characteristics and resource requirements:

| Method | Description | Memory Usage | Parameters Updated | Use Case |
|--------|-------------|--------------|-------------------|----------|
| **SFT (Supervised Fine-tuning)** | Full parameter fine-tuning | ~48GB (4 GPUs) | All model parameters | Complete task adaptation |
| **LoRA (Low-Rank Adaptation)** | Low-rank matrix decomposition | ~14GB (1 GPU) | Adapter matrices only | Efficient task-specific adaptation |
| **P-Tuning v2** | Prefix tuning with virtual tokens | ~18GB (1 GPU) | Prefix encoder only | Prompt-based adaptation |

### Method Selection Logic

The fine-tuning method is determined by the `peft_config` parameter in [finetune_hf.py:384-416]():

```python
if peft_config is not None:
    if peft_config.peft_type.name == "PREFIX_TUNING":
        # P-Tuning v2 configuration
        config.pre_seq_len = peft_config.num_virtual_tokens
        model = AutoModelForCausalLM.from_pretrained(...)
    if peft_config.peft_type.name == "LORA":
        # LoRA configuration  
        model = get_peft_model(model, peft_config)
else:
    # Full SFT configuration
    model = AutoModelForCausalLM.from_pretrained(...)
```

Sources: [finetune_demo/finetune_hf.py:384-416](), [finetune_demo/README.md:19-29]()

## Data Processing Pipeline

The data processing system converts raw conversation data into tokenized training examples suitable for ChatGLM3's conversation format:

**Data Processing Flow**
```mermaid
graph LR
    subgraph "Input Formats"
        ConvOnly["Conversation Only<br/>{conversations: [...]}"]  
        ConvTools["Conversation + Tools<br/>{tools: [...], conversations: [...]}"]
    end
    
    subgraph "DataManager Pipeline"
        LoadDatasets["_load_datasets()<br/>finetune_hf.py:212"]
        GetDataset["get_dataset()<br/>finetune_hf.py:246"]
        ProcessFn["process_fn<br/>(process_batch/process_batch_eval)"]
    end
    
    subgraph "Processing Functions"
        ProcessBatch["process_batch()<br/>Training data processor"]
        ProcessBatchEval["process_batch_eval()<br/>Evaluation data processor"]
    end
    
    subgraph "Tokenization Steps"
        BuildMessage["tokenizer.build_single_message()<br/>finetune_hf.py:307"]
        ApplyMasks["Apply loss_masks<br/>finetune_hf.py:300-322"]
        CreateLabels["Create labels (-100 for masked)<br/>finetune_hf.py:317-322"]
    end
    
    subgraph "Output Format"
        InputIds["input_ids: tokenized input"]
        Labels["labels: masked targets"]
        OutputIds["output_ids: evaluation targets"]
    end
    
    ConvOnly --> LoadDatasets
    ConvTools --> LoadDatasets
    LoadDatasets --> GetDataset
    GetDataset --> ProcessFn
    
    ProcessFn --> ProcessBatch
    ProcessFn --> ProcessBatchEval
    
    ProcessBatch --> BuildMessage
    ProcessBatchEval --> BuildMessage
    BuildMessage --> ApplyMasks
    ApplyMasks --> CreateLabels
    
    CreateLabels --> InputIds
    CreateLabels --> Labels
    ProcessBatchEval --> OutputIds
```

### Conversation Format Processing

The system processes conversations using role-based tokenization in [finetune_hf.py:298-314]():

- **System/User roles**: `loss_mask_val = False` (no gradient computation)
- **Assistant role**: `loss_mask_val = True` (gradient computation enabled)
- **Tool role**: Currently raises `NotImplementedError` (planned feature)

The tokenization process adds special tokens including `[gMASK]`, `sop`, and role-specific markers to maintain ChatGLM3's conversation format specification.

Sources: [finetune_demo/finetune_hf.py:232-267](), [finetune_demo/finetune_hf.py:275-326](), [finetune_demo/README.md:31-133]()

## Configuration System

The configuration system uses YAML files to specify training parameters, data sources, and fine-tuning methods. The `FinetuningConfig` class centralizes all configuration management:

### Core Configuration Classes

| Class | Purpose | Key Attributes |
|-------|---------|----------------|
| `DataConfig` | Data source specification | `train_file`, `val_file`, `test_file`, `num_proc` |
| `FinetuningConfig` | Complete training configuration | `data_config`, `peft_config`, `training_args` |
| `Seq2SeqTrainingArguments` | HuggingFace training parameters | `output_dir`, `max_steps`, `per_device_train_batch_size` |

### Configuration Loading Process

Configuration loading follows this hierarchy in [finetune_hf.py:182-209]():

1. **YAML parsing**: `_get_yaml_parser().load(path)`
2. **Dictionary conversion**: `from_dict(**kwargs)`  
3. **Component instantiation**: Creates `DataConfig`, `PeftConfig`, and `TrainingArguments`
4. **Validation**: `__post_init__()` performs configuration validation

The system automatically handles evaluation configuration, disabling evaluation when `do_eval=False` or `val_file=None`.

Sources: [finetune_demo/finetune_hf.py:134-209](), [finetune_demo/README.md:148-187]()

## Training Process

The training process is orchestrated by the custom `Seq2SeqTrainer` class, which extends HuggingFace's trainer with ChatGLM3-specific functionality:

### Training Pipeline Execution

The main training loop in [finetune_hf.py:442-572]() follows this sequence:

1. **Model and tokenizer loading**: `load_tokenizer_and_model()`
2. **Dataset preparation**: `DataManager.get_dataset()` with processing functions
3. **Model preparation**: `_prepare_model_for_training()` ensures FP32 parameters
4. **Trainer initialization**: `Seq2SeqTrainer` with custom data collator
5. **Training execution**: `trainer.train()` with optional checkpoint resumption

### Checkpoint Management

The system supports flexible checkpoint resumption through the `auto_resume_from_checkpoint` parameter:

- **`"yes"`**: Automatically resumes from the latest checkpoint
- **Numeric value**: Resumes from specific checkpoint number
- **Empty/`"no"`**: Starts training from scratch

### Custom Training Components

The `Seq2SeqTrainer` class overrides key methods:

- **`prediction_step()`** [finetune_hf.py:71-88](): Handles generation during evaluation
- **`DataCollatorForSeq2Seq`** [finetune_hf.py:42-67](): Custom batching with output ID handling

Sources: [finetune_demo/finetune_hf.py:442-572](), [finetune_demo/finetune_hf.py:70-104](), [finetune_demo/README.md:188-216]()

## Model Loading and Inference Integration

Fine-tuned models can be loaded for inference using different approaches depending on the fine-tuning method used:

### Loading Strategy Selection

Model loading logic automatically detects the fine-tuning type:

- **PEFT models**: Detected by presence of `adapter_config.json`
- **Full fine-tuned models**: Standard model loading without adapters
- **Tokenizer resolution**: Adapters reference base model for tokenizer

### Integration with Inference Systems

Fine-tuned models integrate with the broader ChatGLM3 ecosystem:

- **API Server**: Compatible with [OpenAI-Compatible API Server](#3.1)
- **Demo Applications**: Can be used in [Web-based Demos](#5.1) and [Command Line Interfaces](#5.2)
- **Custom Applications**: Support for [Client Libraries and Usage Examples](#3.2)

The training system outputs models in formats compatible with the entire ChatGLM3 inference ecosystem, ensuring seamless deployment of customized models.

Sources: [finetune_demo/README.md:218-263](), [finetune_demo/README_en.md:237-297]()

---

