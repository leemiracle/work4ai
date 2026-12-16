<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-Coder · page 5 Fine-tuning and Training · fetched 2026-11-18 -->

# Fine-tuning and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [finetuning/dpo/README.md](finetuning/dpo/README.md)
- [finetuning/dpo/configs/ds_config_zero1.json](finetuning/dpo/configs/ds_config_zero1.json)
- [finetuning/dpo/configs/ds_config_zero2.json](finetuning/dpo/configs/ds_config_zero2.json)
- [finetuning/dpo/configs/ds_config_zero3.json](finetuning/dpo/configs/ds_config_zero3.json)
- [finetuning/dpo/requirements.txt](finetuning/dpo/requirements.txt)
- [finetuning/dpo/scripts/dpo_qwencoder.sh](finetuning/dpo/scripts/dpo_qwencoder.sh)
- [finetuning/dpo/train.py](finetuning/dpo/train.py)
- [finetuning/dpo/utils.py](finetuning/dpo/utils.py)
- [finetuning/sft/binarize_data.py](finetuning/sft/binarize_data.py)
- [finetuning/sft/configs/default_offload_opt_param.json](finetuning/sft/configs/default_offload_opt_param.json)
- [finetuning/sft/configs/lora/adapter_config.json](finetuning/sft/configs/lora/adapter_config.json)
- [finetuning/sft/requirements.txt](finetuning/sft/requirements.txt)
- [finetuning/sft/scripts/merge_adapter.sh](finetuning/sft/scripts/merge_adapter.sh)
- [finetuning/sft/scripts/sft_qwencoder.sh](finetuning/sft/scripts/sft_qwencoder.sh)
- [finetuning/sft/scripts/sft_qwencoder_with_lora.sh](finetuning/sft/scripts/sft_qwencoder_with_lora.sh)
- [finetuning/sft/train.py](finetuning/sft/train.py)
- [finetuning/sft/utils/training_datasets.py](finetuning/sft/utils/training_datasets.py)
- [finetuning/sft/utils/utils.py](finetuning/sft/utils/utils.py)

</details>



This document covers the comprehensive fine-tuning and training framework for Qwen3-Coder models. The system supports multiple training methodologies including supervised fine-tuning (SFT), parameter-efficient fine-tuning with LoRA adapters, direct preference optimization (DPO), and distributed training with DeepSpeed integration.

For specific training methodologies, see [Supervised Fine-tuning (SFT)](#51), [Direct Preference Optimization (DPO)](#52), [Parameter-Efficient Fine-tuning (LoRA)](#53), and [Training Data and Datasets](#54). For model inference and deployment, see [Core Model Interface](#3).

## Training System Architecture

The fine-tuning system is built around a modular architecture that supports multiple training approaches and scales from single-GPU to multi-node distributed training.

### Training Pipeline Overview

```mermaid
graph TD
    subgraph "Data_Preparation"
        A["Raw JSONL Data"] --> B["binarize_data.py"]
        B --> C["SupervisedDataset"]
        B --> D["MMAPSupervisedDataset"] 
    end
    
    subgraph "Configuration"
        E["ModelArguments"] --> I["train.py"]
        F["DataArguments"] --> I
        G["TrainingArguments"] --> I
        H["PeftConfig"] --> I["train.py"]
    end
    
    subgraph "Training_Execution"
        I --> J["Trainer/CustomTrainer"]
        J --> K["DataCollatorForSupervisedDataset"]
        J --> L["LoggingCallback"]
        J --> M["SaveModelCallback"]
    end
    
    subgraph "Model_Output"
        J --> N["Model Checkpoints"]
        N --> O["Adapter Merging"]
        O --> P["Merged Models"]
    end
    
    C --> K
    D --> K
```

**Training Pipeline Architecture**

Sources: [finetuning/sft/train.py:203-244](), [finetuning/sft/train.py:215-219](), [finetuning/sft/binarize_data.py:169-187]()

### Core Training Components

The training system consists of several key components that handle different aspects of the fine-tuning process:

```mermaid
graph LR
    subgraph "Data_Processing"
        A["SupervisedDataset"] --> D["DataCollatorForSupervisedDataset"]
        B["MMAPSupervisedDataset"] --> D
        C["_tokenize_fn"] --> D
    end
    
    subgraph "Training_Infrastructure"
        D --> E["Trainer"]
        F["smart_tokenizer_and_embedding_resize"] --> E
        G["LoggingCallback"] --> E
        H["SaveModelCallback"] --> E
    end
    
    subgraph "Model_Management"
        E --> I["find_latest_checkpoint"]
        E --> J["get_peft_model"]
        K["PeftConfig"] --> J
        J --> L["Model with LoRA"]
    end
```

**Core Component Relationships**

Sources: [finetuning/sft/train.py:42-63](), [finetuning/sft/train.py:90-117](), [finetuning/sft/train.py:182-201](), [finetuning/sft/train.py:215-219]()

## Configuration Management

The training system uses three main configuration classes that define different aspects of the training process:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `ModelArguments` | Model loading and architecture settings | `model_name_or_path`, `use_flash_attention` |
| `DataArguments` | Training data configuration | `data_path` |
| `TrainingArguments` | Training hyperparameters and execution settings | `model_max_length`, `use_peft`, `peft_config_path`, `truncate_source` |

### Configuration Data Classes

The system defines configuration through dataclasses that extend the base transformers configuration:

```python
@dataclass
class ModelArguments:
    model_name_or_path: Optional[str] = field(default="facebook/opt-125m")
    use_flash_attention: bool = field(default=False, metadata={"help": "Whether to use Flash Attention."})

@dataclass
class DataArguments:
    data_path: str = field(default=None, metadata={"help": "Path to the training data."})

@dataclass
class TrainingArguments(transformers.TrainingArguments):
    cache_dir: Optional[str] = field(default=None)
    optim: str = field(default="adamw_torch")
    model_max_length: int = field(default=512)
    truncate_source: bool = field(default=False)
    use_peft: bool = field(default=False)
    peft_config_path: str = field(default=None)
```

Sources: [finetuning/sft/train.py:20-41]()

## Data Processing Pipeline

The training system supports multiple data formats and implements efficient data loading mechanisms for large-scale training.

### Data Format Requirements

Training data must follow the ChatML format structure:

```json
{
    "messages": [
        {"role": "system", "content": "You are Qwen, created by Alibaba Cloud."},
        {"role": "user", "content": "Write a regex expression"},
        {"role": "assistant", "content": "The regex expression is: [a-zA-Z]"}
    ]
}
```

### Data Preprocessing

The `binarize_data.py` script converts raw JSON data into tokenized formats for efficient training:

```mermaid
graph TD
    subgraph "Data_Preprocessing"
        A["Raw JSONL Data"] --> B["chatml_format_preprocess"]
        B --> C["Tokenized Data"]
        C --> D1["JSONL Format"]
        C --> D2["NPY Format"]
        C --> D3["Memory-mapped Format"]
    end
    
    subgraph "Memory_Mapping"
        D3 --> E1["input_ids.mmap"]
        D3 --> E2["labels.mmap"]
        D3 --> E3["lengths.mmap"]
    end
```

**Data Preprocessing Flow**

Sources: [finetuning/sft/binarize_data.py:24-102](), [finetuning/sft/binarize_data.py:169-187]()

### Dataset Classes

```mermaid
graph TD
    subgraph "Dataset_Types"
        A["SupervisedDataset"] --> D["DataCollatorForSupervisedDataset"]
        B["MMAPSupervisedDataset"] --> D
    end
    
    subgraph "Tokenization"
        C["_tokenize_fn"] --> D
        E["smart_tokenizer_and_embedding_resize"] --> F["Model"]
    end
    
    subgraph "Data_Collation"
        D --> G["input_ids"]
        D --> H["labels"] 
        D --> I["attention_mask"]
    end
    
    G --> J["Trainer"]
    H --> J
    I --> J
```

**Data Processing Flow**

The `DataCollatorForSupervisedDataset` handles batching and padding:

- Pads sequences using `tokenizer.pad_token_id`
- Sets labels padding to `IGNORE_INDEX = -100`
- Generates attention masks based on non-padding tokens

Sources: [finetuning/sft/train.py:65-86](), [finetuning/sft/train.py:90-117](), [finetuning/sft/utils/training_datasets.py:12-94]()

## Training Execution

### Trainer Implementation

The system uses a standard `Trainer` from Hugging Face Transformers with custom callbacks for enhanced logging and checkpoint management. For specific use cases, a `CustomTrainer` extends the base `Trainer` class to provide enhanced logging capabilities:

```python
class CustomTrainer(Trainer):
    def log(self, logs: Dict[str, float]) -> None:
        """
        Log `logs` on the various objects watching training.

        Subclass and override this method to inject custom behavior.

        Args:
            logs (`Dict[str, float]`):
                The values to log.
        """
        if self.state.epoch is not None:
            logs["epoch"] = self.state.epoch
        if self.args.include_num_input_tokens_seen:
            logs["num_input_tokens_seen"] = self.state.num_input_tokens_seen

        output = {**logs, **{"step": self.state.global_step}}
        self.state.log_history.append(output)
        self.control = self.callback_handler.on_log(self.args, self.state, self.control, logs)
```

### Training Callbacks

The system implements two primary callbacks for monitoring and checkpoint management:

| Callback | Function | Key Metrics |
|----------|----------|-------------|
| `LoggingCallback` | Performance monitoring | `tokens_per_second`, `loss`, `learning_rate`, `grad_norm` |
| `SaveModelCallback` | Checkpoint management | Saves model at specified intervals |

```mermaid
graph TD
    subgraph "Training_Loop"
        A["train.py"] --> B["Trainer.train()"]
        B --> C["Model Update"]
        C --> D["LoggingCallback"]
        C --> E["SaveModelCallback"]
    end
    
    subgraph "Metrics_Tracking"
        D --> F["tokens_per_second"]
        D --> G["loss"]
        D --> H["learning_rate"]
        D --> I["grad_norm"]
    end
    
    subgraph "Checkpoint_Management"
        E --> J["Save State"]
        E --> K["Save Model"]
    end
```

**Training Execution Flow**

Sources: [finetuning/sft/train.py:123-169](), [finetuning/sft/train.py:182-201](), [finetuning/sft/train.py:232-242]()

## Model Management and Deployment

### Checkpoint Handling

The system provides automatic checkpoint discovery and resumption:

```python
def find_latest_checkpoint(output_dir):
    if not os.path.exists(output_dir):
        return None
    checkpoints = [d for d in os.listdir(output_dir) if d.startswith("checkpoint-")]
    if not checkpoints:
        return None
    latest_checkpoint = max(checkpoints, key=lambda x: int(x.split("-")[-1]))
    return os.path.join(output_dir, latest_checkpoint)
```

### Adapter Merging

For LoRA-based fine-tuning, the system provides adapter merging capabilities:

```mermaid
graph LR
    A["Base Model"] --> D["merge_adapter.py"]
    B["LoRA Adapters"] --> D
    C["PeftConfig"] --> D
    D --> E["AutoPeftModelForCausalLM"]
    E --> F["merge_and_unload"]
    F --> G["Merged Model"]
    G --> H["save_pretrained"]
```

**Adapter Merging Process**

The merging process combines the base model with trained adapters:

1. Load `PeftConfig` from adapter directory
2. Initialize `AutoPeftModelForCausalLM` with adapter weights
3. Execute `merge_and_unload()` to combine parameters
4. Save the merged model with `save_pretrained()`

Sources: [finetuning/sft/train.py:171-179](), [finetuning/sft/merge_adapter.py:14-24]()

## Dependencies and Environment

The training system requires specific dependencies for optimal performance:

### Core Dependencies

| Component | Version | Purpose |
|-----------|---------|---------|
| `torch` | 2.4.0 | Core PyTorch framework |
| `transformers` | 4.47.1 | Model loading and training |
| `peft` | 0.14.0 | Parameter-efficient fine-tuning |
| `deepspeed` | 0.14.5 | Distributed training optimization |
| `flash_attn` | 2.7.3 | Memory-efficient attention |

### Hardware Optimizations

The system supports several performance optimizations:

- **Flash Attention**: Enabled via `use_flash_attention` parameter
- **DeepSpeed Integration**: Automatic memory optimization and distributed training
- **Mixed Precision**: Supported through transformers training arguments
- **Gradient Checkpointing**: Available for memory-constrained environments

Sources: [finetuning/sft/requirements.txt:1-98](), [finetuning/sft/train.py:209-218]()

---

