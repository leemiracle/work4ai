<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 3 Configuration System · fetched 2026-11-26 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [model/trainer.py](model/trainer.py)

</details>



The Configuration System in ChatLM-mini-Chinese provides a structured way to control all aspects of model training, fine-tuning, evaluation, and inference. This document details the different configuration classes, their parameters, and how they interact with various components of the system.

## Overview

The configuration system is built using Python's `dataclass` feature and consists of five main configuration classes, each responsible for controlling a specific aspect of the project:

```mermaid
classDiagram
    class T5ModelConfig {
        +d_ff: int
        +d_model: int
        +num_heads: int
        +d_kv: int
        +num_decoder_layers: int
        +num_layers: int
    }
    
    class TrainConfig {
        +epochs: int
        +batch_size_per_gpu: int
        +learn_rate: float
        +mixed_precision: str
        +gradient_accumulation_steps: int
        +tokenizer_dir: str
        +model_file: str
        +train_file: str
        +...other params
    }
    
    class SFTconfig {
        +max_seq_len: int
        +finetune_from_ckp_file: str
        +tokenizer_dir: str
        +sft_train_file: str
        +batch_size: int
        +num_train_epochs: int
        +...other params
    }
    
    class DpoConfig {
        +max_seq_len: int
        +sft_model_file: str
        +dpo_train_file: str
        +beta: float
        +...other params
    }
    
    class InferConfig {
        +max_seq_len: int
        +mixed_precision: str
        +model_dir: str
        +api_key: str
        +host: str
        +port: int
        +...other params
    }
```

Sources: [config.py:1-139]()

## Configuration Classes and Their Purposes

Here's how each configuration class maps to different components in the system:

```mermaid
flowchart TB
    subgraph "Configuration Classes"
        T5ModelConfig["T5ModelConfig
        (Model Architecture)"]
        TrainConfig["TrainConfig
        (Pre-training)"]
        SFTconfig["SFTconfig
        (Supervised Fine-Tuning)"]
        DpoConfig["DpoConfig
        (Direct Preference Optimization)"]
        InferConfig["InferConfig
        (Inference & API)"]
    end
    
    subgraph "System Components"
        ModelArch["TextToTextModel"]
        Trainer["ChatTrainer"]
        SFT["Seq2SeqTrainer"]
        DPO["DPOTrainer"]
        ChatBot["ChatBot"]
        API["api_demo.py"]
        CLI["cli_demo.py"]
    end
    
    T5ModelConfig --> ModelArch
    TrainConfig --> Trainer
    SFTconfig --> SFT
    DpoConfig --> DPO
    InferConfig --> ChatBot
    ChatBot --> API
    ChatBot --> CLI
```

Sources: [config.py:1-139](), [model/trainer.py:34-39]()

## T5ModelConfig

This class defines the architecture parameters for the T5 model used in the project. It controls the size and capabilities of the model.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `d_ff` | int | Feed-forward dimension | 3072 |
| `d_model` | int | Embedding dimension | 768 |
| `num_heads` | int | Number of attention heads | 12 |
| `d_kv` | int | Key-value dimension | 64 |
| `num_decoder_layers` | int | Number of decoder layers | 10 |
| `num_layers` | int | Number of encoder layers | 10 |

Sources: [config.py:129-139]()

## TrainConfig

Controls the pre-training process of the base model. This class contains parameters related to training loop, optimization, model saving, and data files.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `epochs` | int | Number of training epochs | 8 |
| `batch_size_per_gpu` | int | Batch size per GPU | 16 |
| `learn_rate` | float | Learning rate | 0.0001 |
| `div_factor` | int | Learning rate division factor for OneCycleLR | 50 |
| `mixed_precision` | str | Mixed precision type ('no', 'fp16', 'bf16', 'fp8') | "bf16" |
| `gradient_accumulation_steps` | int | Steps for gradient accumulation | 8 |
| `tokenizer_dir` | str | Directory containing the tokenizer | PROJECT_ROOT + '/model_save/' |
| `model_file` | str | Path template for saving model | PROJECT_ROOT + '/model_save/chat_small_t5.{}.bin' |
| `train_file` | str | Path to training dataset | PROJECT_ROOT + '/data/my_train_dataset.parquet' |
| `validation_file` | str | Path to validation dataset | PROJECT_ROOT + '/data/my_valid_dataset.parquet' |
| `test_file` | str | Path to test dataset | PROJECT_ROOT + '/data/my_test_dataset.parquet' |
| `finetune_from_ckp_file` | str | Model file to start fine-tuning from | PROJECT_ROOT + '/model_save/chat_small_t5.best.bin' |
| `logging_steps` | int | Steps between logging updates | 50 |
| `save_steps` | int | Steps between model saves | 10000 |
| `seed` | int | Random seed for reproducibility | 23333 |
| `max_seq_len` | int | Maximum sequence length | 256 |

Sources: [config.py:84-125](), [model/trainer.py:126-404]()

## SFTconfig

Controls the Supervised Fine-Tuning (SFT) process, which adapts the base model for instruction following.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_seq_len` | int | Maximum sequence length | 384 + 8 |
| `finetune_from_ckp_file` | str | Model file to start fine-tuning from | PROJECT_ROOT + '/model_save/' |
| `tokenizer_dir` | str | Directory containing the tokenizer | PROJECT_ROOT + '/model_save/' |
| `sft_train_file` | str | Path to SFT training data | PROJECT_ROOT + '/data/sft_train.json' |
| `batch_size` | int | Batch size | 12 |
| `num_train_epochs` | int | Number of training epochs | 4 |
| `gradient_accumulation_steps` | int | Steps for gradient accumulation | 4 |
| `learning_rate` | float | Learning rate | 1e-5 |
| `warmup_steps` | int | Steps for learning rate warmup | 100 |
| `fp16` | bool | Whether to use FP16 precision | True |

Sources: [config.py:60-80]()

## DpoConfig

Controls the Direct Preference Optimization (DPO) process, which aligns the model with human preferences using chosen/rejected response pairs.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_seq_len` | int | Maximum sequence length | 512 + 8 |
| `sft_model_file` | str | Path to SFT model checkpoint | PROJECT_ROOT + '/model_save/' |
| `tokenizer_dir` | str | Directory containing the tokenizer | PROJECT_ROOT + '/model_save/' |
| `dpo_train_file` | str | Path to DPO training data | PROJECT_ROOT + '/data/my_dpo_data.json' |
| `dpo_eval_file` | str | Path to DPO evaluation data | PROJECT_ROOT + '/data/my_dpo_eval.json' |
| `per_device_train_batch_size` | int | Batch size per device | 4 |
| `num_train_epochs` | int | Number of training epochs | 4 |
| `gradient_accumulation_steps` | int | Steps for gradient accumulation | 8 |
| `learning_rate` | float | Learning rate | 1e-5 |
| `beta` | float | DPO beta parameter | 0.1 |

Sources: [config.py:30-56]()

## InferConfig

Controls the inference process and API settings for using the trained model.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_seq_len` | int | Maximum sequence length for generated responses | 320 |
| `mixed_precision` | str | Mixed precision type | "bf16" |
| `model_dir` | str | Directory containing model and tokenizer | PROJECT_ROOT + '/model_save/' |
| `api_key` | str | API key for authentication | "" |
| `host` | str | Host for API server | '127.0.0.1' |
| `port` | int | Port for API server | 8812 |
| `workers` | int | Number of workers for API server | 1 |
| `log_level` | str | Logging level | 'info' |

Sources: [config.py:8-26]()

## Configuration Usage in Code

Each configuration class is used by different components in the system. Here's how configurations are passed to and used by key components:

### ChatTrainer Initialization

```python
class ChatTrainer:
    def __init__(self, train_config: TrainConfig, model_config: T5ModelConfig, ) -> None:
        self.train_config = train_config
        self.model_config = model_config
        # ... other initialization code
```

The `ChatTrainer` receives both `TrainConfig` and `T5ModelConfig` during initialization, which control training hyperparameters and model architecture respectively.

Sources: [model/trainer.py:34-51]()

### Training Process

```mermaid
flowchart TB
    subgraph "Configuration Flow"
        TrainConfig --> InitTrainer["Initialize ChatTrainer"]
        T5ModelConfig --> InitTrainer
        
        InitTrainer --> CreateDataset["Create MyDataset
        with train_config.train_file
        and train_config.tokenizer_dir"]
        
        CreateDataset --> ConfigureModel["Configure T5Model 
        with model_config"]
        
        ConfigureModel --> SetupTraining["Setup Training Loop
        with train_config.epochs,
        train_config.batch_size_per_gpu,
        train_config.learn_rate"]
        
        SetupTraining --> ConfigureMixedPrecision["Configure Accelerator
        with train_config.mixed_precision"]
        
        ConfigureMixedPrecision --> SaveModel["Save Model
        with train_config.model_file"]
    end
```

Sources: [model/trainer.py:126-404]()

## Customizing Configurations

To use custom configurations, instantiate the appropriate configuration class and modify its attributes:

```python
from config import TrainConfig, T5ModelConfig
from model.trainer import ChatTrainer

# Create configuration objects with default values
train_config = TrainConfig()
model_config = T5ModelConfig()

# Modify configuration parameters as needed
train_config.epochs = 10
train_config.batch_size_per_gpu = 8
train_config.mixed_precision = "fp16"
model_config.num_heads = 8

# Create trainer with custom configurations
trainer = ChatTrainer(train_config=train_config, model_config=model_config)

# Start training with custom configurations
trainer.train()
```

This pattern is used throughout the codebase, making it easy to customize the behavior of the system without modifying the core code.

Sources: [model/trainer.py:600-608]()

## Configuration System File Organization

The entire configuration system is defined in a single file, making it easy to locate and modify all settings in one place:

```mermaid
flowchart LR
    config.py --> T5ModelConfig
    config.py --> TrainConfig
    config.py --> SFTconfig
    config.py --> DpoConfig
    config.py --> InferConfig
    
    T5ModelConfig -.-> model/chat_model.py
    TrainConfig -.-> model/trainer.py
    SFTconfig -.-> sft_train.py
    DpoConfig -.-> dpo_train.py
    InferConfig -.-> api_demo.py
    InferConfig -.-> cli_demo.py
```

Sources: [config.py:1-139]()

## Project Root Path Handling

The configuration system uses a platform-independent way to handle file paths by normalizing backslashes in Windows paths:

```python
PROJECT_ROOT: str = '/'.join(abspath(dirname(__file__)).split('\\')) if '\\' in abspath(dirname(__file__)) else abspath(dirname(__file__))
```

This ensures that configuration paths work correctly across different operating systems.

Sources: [config.py:4-5]()

---

