<!-- source: DeepWiki mcp.deepwiki.com · repo unitaryai/detoxify · page 4 Training System · fetched 2026-11-28 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



This document covers the complete training infrastructure for developing custom toxicity classification models in Detoxify. The training system is built around PyTorch Lightning and provides a configurable framework for training transformer-based models on toxicity datasets.

For information about using pre-trained models, see [Core Library](#2). For details about data loading and preprocessing, see [Data Loading System](#4.2). For configuration file formats, see [Configuration System](#4.3).

## Core Training Architecture

The training system is centered around the `ToxicClassifier` class, which extends PyTorch Lightning's `LightningModule` to provide a complete training framework for toxicity classification models.

### ToxicClassifier Implementation

```mermaid
graph TD
    subgraph "ToxicClassifier Class"
        TC["ToxicClassifier"]
        INIT["__init__(config)"]
        FWD["forward(x)"]
        TRAIN["training_step()"]
        VAL["validation_step()"]
        TEST["test_step()"]
        OPT["configure_optimizers()"]
        BCE["binary_cross_entropy()"]
        BACC["binary_accuracy()"]
    end
    
    subgraph "External Dependencies"
        CONFIG["JSON Config"]
        TOKENIZER["get_model_and_tokenizer()"]
        PLT["pl.LightningModule"]
        TORCH["torch.nn.functional"]
    end
    
    subgraph "Training Components"
        MODEL["self.model"]
        TOK["self.tokenizer"]
        LOSS_W["self.loss_weight"]
        BIAS["self.bias_loss"]
    end
    
    CONFIG --> INIT
    TOKENIZER --> INIT
    PLT --> TC
    
    INIT --> MODEL
    INIT --> TOK
    INIT --> LOSS_W
    INIT --> BIAS
    
    TC --> FWD
    TC --> TRAIN
    TC --> VAL
    TC --> TEST
    TC --> OPT
    TC --> BCE
    TC --> BACC
    
    TORCH --> BCE
    TORCH --> BACC
```

The `ToxicClassifier` serves as the central training module, handling model initialization, forward passes, and custom loss calculations. It supports both standard toxicity classification and bias-aware training through configurable loss functions.

**Sources:** [train.py:18-140]()

### Training Pipeline Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        CLI["cli_main()"]
        ARGS["argparse.ArgumentParser"]
        SEED["pl.seed_everything(1234)"]
    end
    
    subgraph "Configuration Loading"
        JSON_CONFIG["json.load(config_file)"]
        DEVICE_CONFIG["Device Configuration"]
    end
    
    subgraph "Data Pipeline"
        GET_INST["get_instance()"]
        MODULE_DATA["module_data"]
        DATASET["dataset"]
        VAL_DATASET["val_dataset"]
        DATA_LOADER["DataLoader"]
        VALID_LOADER["valid_data_loader"]
    end
    
    subgraph "Model Setup"
        TOXIC_CLASSIFIER["ToxicClassifier(config)"]
        CHECKPOINT_CB["ModelCheckpoint"]
    end
    
    subgraph "Training Execution"
        PL_TRAINER["pl.Trainer"]
        TRAINER_FIT["trainer.fit()"]
    end
    
    CLI --> ARGS
    CLI --> SEED
    ARGS --> JSON_CONFIG
    JSON_CONFIG --> DEVICE_CONFIG
    
    JSON_CONFIG --> GET_INST
    GET_INST --> MODULE_DATA
    MODULE_DATA --> DATASET
    MODULE_DATA --> VAL_DATASET
    
    DATASET --> DATA_LOADER
    VAL_DATASET --> VALID_LOADER
    
    JSON_CONFIG --> TOXIC_CLASSIFIER
    CHECKPOINT_CB --> PL_TRAINER
    
    TOXIC_CLASSIFIER --> PL_TRAINER
    DATA_LOADER --> TRAINER_FIT
    VALID_LOADER --> TRAINER_FIT
    PL_TRAINER --> TRAINER_FIT
```

The training pipeline follows a structured workflow from configuration loading through data preparation to model training execution using PyTorch Lightning.

**Sources:** [train.py:142-238]()

## Training Execution Workflow

### Command Line Interface

The training system is executed through the `train.py` script with several command-line options:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-c, --config` | Path to JSON configuration file | None (required) |
| `-r, --resume` | Path to checkpoint for resuming training | None |
| `-d, --device` | Comma-separated GPU indices | None (auto) |
| `--num_workers` | Data loader worker processes | 10 |
| `-e, --n_epochs` | Override number of training epochs | 100 |

**Sources:** [train.py:146-175]()

### Model and Data Initialization

The training system uses a factory pattern through the `get_instance()` function to instantiate datasets and models based on configuration:

```mermaid
graph LR
    subgraph "Factory Function"
        GET_INST["get_instance(module, name, config)"]
    end
    
    subgraph "Dataset Creation"
        DATASET_CONFIG["config['dataset']"]
        TRAIN_DS["dataset = get_instance(module_data, 'dataset', config)"]
        VAL_DS["val_dataset = get_instance(..., train=False)"]
    end
    
    subgraph "DataLoader Setup"
        TRAIN_DL["DataLoader(dataset, batch_size, num_workers, shuffle=True)"]
        VAL_DL["DataLoader(val_dataset, batch_size, shuffle=False)"]
    end
    
    GET_INST --> DATASET_CONFIG
    DATASET_CONFIG --> TRAIN_DS
    DATASET_CONFIG --> VAL_DS
    
    TRAIN_DS --> TRAIN_DL
    VAL_DS --> VAL_DL
```

**Sources:** [train.py:183-203]()

### PyTorch Lightning Integration

The training leverages PyTorch Lightning's `Trainer` class with specific configurations:

- **Checkpointing**: `ModelCheckpoint` callback saves top 100 models based on validation loss
- **Device Management**: Automatic or manual GPU selection
- **Gradient Accumulation**: Configurable batch accumulation via `accumulate_grad_batches`
- **Deterministic Training**: Ensures reproducible results

**Sources:** [train.py:209-234]()

## Loss Functions and Metrics

### Custom Binary Cross-Entropy Loss

The `ToxicClassifier` implements a sophisticated loss function that handles multiple training scenarios:

```mermaid
graph TD
    subgraph "binary_cross_entropy() Logic"
        INPUT["binary_cross_entropy(input, meta)"]
        
        WEIGHT_CHECK{"'weight' in meta?"}
        MULTI_CHECK{"'multi_target' in meta?"}
        
        WEIGHTED_LOSS["F.binary_cross_entropy_with_logits(input, target, weight=weight)"]
        
        MULTI_LOSS["Multi-target Loss Calculation"]
        MASK["mask = target != -1"]
        CLASS_WEIGHTS["Apply class_weights or weights1"]
        MASKED_LOSS["Compute masked weighted loss"]
        
        STANDARD_LOSS["F.binary_cross_entropy_with_logits(input, target.float())"]
    end
    
    INPUT --> WEIGHT_CHECK
    WEIGHT_CHECK -->|Yes| WEIGHTED_LOSS
    WEIGHT_CHECK -->|No| MULTI_CHECK
    
    MULTI_CHECK -->|Yes| MULTI_LOSS
    MULTI_LOSS --> MASK
    MASK --> CLASS_WEIGHTS
    CLASS_WEIGHTS --> MASKED_LOSS
    
    MULTI_CHECK -->|No| STANDARD_LOSS
```

The loss function supports three distinct modes:
1. **Weighted Loss**: Uses sample weights for handling class imbalance
2. **Multi-target Loss**: Handles multiple classification targets with masking for missing labels
3. **Standard Loss**: Basic binary cross-entropy for simple classification tasks

**Sources:** [train.py:76-114]()

### Accuracy Calculation

The `binary_accuracy()` method provides custom accuracy computation that handles masked targets and missing labels, ensuring accurate performance measurement across different dataset configurations.

**Sources:** [train.py:116-139]()

## Configuration Integration

The training system is fully configurable through JSON files that specify:

- **Model Architecture**: `config["arch"]["args"]` defines model type and parameters
- **Optimization**: `config["optimizer"]["args"]` sets learning rate and optimizer settings  
- **Training Parameters**: Batch size, gradient accumulation, and training epochs
- **Loss Configuration**: Bias loss settings, class weights, and loss function parameters

The `ToxicClassifier` constructor extracts key configuration elements:

| Configuration Key | Purpose |
|-------------------|---------|
| `num_classes` | Total number of classification targets |
| `num_main_classes` | Main toxicity classes (for bias-aware training) |
| `loss_weight` | Custom loss weighting parameters |
| `model_args` | Arguments passed to model initialization |

**Sources:** [train.py:25-41]()

---

