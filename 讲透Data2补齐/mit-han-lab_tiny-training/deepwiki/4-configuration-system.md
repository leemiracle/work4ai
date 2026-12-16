<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/tiny-training · page 4 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [algorithm/configs/default.yaml](algorithm/configs/default.yaml)
- [algorithm/configs/transfer.yaml](algorithm/configs/transfer.yaml)

</details>



This document describes the configuration system used in tiny-training to customize training and model parameters for on-device machine learning. The configuration system provides a flexible way to define parameters for different aspects of the training pipeline, allowing users to adapt the system to various hardware constraints and use cases.

For information about using these configurations in the training workflow, see [Training Workflow](#5.2). For details on the algorithm optimizations that can be configured, see [Algorithm Optimizations](#2.1).

## Overview

The configuration system in tiny-training uses YAML files to define parameters for data loading, model architecture, training procedures, and memory optimization techniques. The system supports hierarchical configuration files, where a base configuration can be extended or overridden for specific use cases like transfer learning.

```mermaid
graph TD
    subgraph "Configuration System"
        A["default.yaml"] -->|Base Configuration| B["Configuration Parser"]
        C["transfer.yaml"] -->|Override Configuration| B
        B -->|Parsed Config| D["Training Pipeline"]
    end

    D --> E["Data Provider"]
    D --> F["Model Architecture"]
    D --> G["Training Process"]
    D --> H["Memory Optimizations"]
```

Sources: [algorithm/configs/default.yaml](), [algorithm/configs/transfer.yaml]()

## Configuration File Structure

The configuration system organizes parameters into logical sections that correspond to different components of the tiny-training system:

```mermaid
classDiagram
    class TinyTrainingConfig {
        +Basic Settings
        +data_provider
        +run_config
        +net_config
        +backward_config
    }
    
    class BasicSettings {
        +run_dir: str
        +manual_seed: int
        +evaluate: bool
        +ray_tune: int
        +resume: int
    }
    
    class DataProvider {
        +dataset: str
        +root: str
        +resize_scale: float
        +color_aug: float
        +base_batch_size: int
        +n_worker: int
        +image_size: int
        +num_classes: int
    }
    
    class RunConfig {
        +n_epochs: int
        +base_lr: float
        +warmup_epochs: int
        +lr_schedule_name: str
        +weight_decay: float
        +optimizer_name: str
        +eval_per_epochs: int
        +n_block_update: int
    }
    
    class NetConfig {
        +net_name: str
        +pretrained: bool
        +cls_head: str
        +dropout: float
        +mcu_head_type: str
    }
    
    class BackwardConfig {
        +enable_backward_config: int
        +n_bias_update: int
        +n_weight_update: int
        +weight_update_ratio: float
        +weight_select_criteria: str
    }
    
    TinyTrainingConfig --> BasicSettings
    TinyTrainingConfig --> DataProvider
    TinyTrainingConfig --> RunConfig
    TinyTrainingConfig --> NetConfig
    TinyTrainingConfig --> BackwardConfig
```

Sources: [algorithm/configs/default.yaml]()

## Configuration Parameters

### Basic Settings

These parameters control general aspects of the training run:

| Parameter     | Type    | Description                                    | Default Value |
|---------------|---------|------------------------------------------------|---------------|
| `run_dir`     | string  | Directory for saving outputs                   | null          |
| `manual_seed` | integer | Random seed for reproducibility                | 0             |
| `evaluate`    | boolean | Whether to evaluate without training           | false         |
| `ray_tune`    | integer | Enable Ray hyperparameter tuning               | 0             |
| `resume`      | integer | Resume training from checkpoint                | 0             |

Sources: [algorithm/configs/default.yaml:1-5]()

### Data Provider Configuration

Parameters for data loading and preprocessing:

| Parameter         | Type    | Description                              | Default Value |
|-------------------|---------|------------------------------------------|---------------|
| `dataset`         | string  | Dataset type (e.g., image_folder)        | image_folder  |
| `root`            | string  | Path to dataset                          | null          |
| `resize_scale`    | float   | Random resize scale for data augmentation| 0.08          |
| `color_aug`       | float   | Color augmentation strength              | 0.4           |
| `base_batch_size` | integer | Batch size for training                  | 64            |
| `n_worker`        | integer | Number of data loading workers           | 8             |
| `image_size`      | integer | Input image size                         | 128           |
| `num_classes`     | integer | Number of classification classes         | null          |

Sources: [algorithm/configs/default.yaml:7-15]()

### Run Configuration

Parameters controlling the training process:

| Parameter          | Type    | Description                               | Default Value |
|--------------------|---------|-------------------------------------------|---------------|
| `n_epochs`         | integer | Number of training epochs                 | 50            |
| `base_lr`          | float   | Base learning rate                        | 0.025         |
| `bs256_lr`         | float   | Learning rate for batch size 256          | null          |
| `warmup_epochs`    | integer | Epochs for learning rate warmup           | 5             |
| `warmup_lr`        | float   | Starting learning rate for warmup         | 0             |
| `lr_schedule_name` | string  | Learning rate schedule (e.g., cosine)     | cosine        |
| `weight_decay`     | float   | Weight decay coefficient                  | 0             |
| `optimizer_name`   | string  | Optimizer algorithm (e.g., sgd)           | sgd           |
| `eval_per_epochs`  | integer | Frequency of evaluation during training   | 10            |
| `n_block_update`   | integer | Number of blocks to update (-1 for all)   | -1            |

Sources: [algorithm/configs/default.yaml:17-39]()

### Network Configuration

Parameters defining the model architecture:

| Parameter     | Type    | Description                                | Default Value |
|---------------|---------|--------------------------------------------|--------------| 
| `net_name`    | string  | Model architecture name                    | null          |
| `pretrained`  | boolean | Whether to use pretrained weights          | false         |
| `cls_head`    | string  | Type of classification head                | linear        |
| `dropout`     | float   | Dropout rate                               | 0.0           |
| `mcu_head_type`| string | Type of head for MCU deployment            | fp            |

Sources: [algorithm/configs/default.yaml:41-47]()

### Backward Configuration

Parameters for memory optimization through partial backward pass and sparse updates:

| Parameter                 | Type    | Description                                       | Default Value  |
|---------------------------|---------|---------------------------------------------------|----------------|
| `enable_backward_config`  | integer | Enable partial backward configuration             | 0              |
| `n_bias_update`           | integer | Number of convolution layers to update biases     | null           |
| `n_weight_update`         | integer | Number of weights to update                       | null           |
| `weight_update_ratio`     | float   | Ratio of weights to update along input channels   | null           |
| `weight_select_criteria`  | string  | Criteria for selecting weights to update          | magnitude+     |
| `pw1_weight_only`         | integer | Only update weights of first pointwise conv       | 0              |
| `quantize_gradient`       | integer | Enable gradient quantization                      | 0              |
| `train_scale`             | integer | Enable training of quantization scales            | 0              |

Sources: [algorithm/configs/default.yaml:48-59]()

## Hierarchical Configuration

The configuration system supports hierarchical override, where a base configuration can be extended or overridden by another configuration file. This is particularly useful for specific tasks like transfer learning.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        A["default.yaml"] -->|"Base Configuration"| C["Merged Configuration"]
        B["transfer.yaml"] -->|"Override Specific Parameters"| C
    end
    
    C -->|"Applied to"| D["Training Pipeline"]
```

Example of hierarchical configuration in transfer learning:

| Parameter in `transfer.yaml` | Value         | Overrides Default |
|------------------------------|---------------|-------------------|
| `data_provider.root`         | Path to dataset | null            |
| `data_provider.num_classes`  | 102           | null              |
| `run_config.bs256_lr`        | 0.01          | null              |
| `run_config.optimizer_name`  | sgd           | sgd (unchanged)   |
| `net_config.net_name`        | mbv2-w0.35    | null              |

Sources: [algorithm/configs/transfer.yaml]()

## Using the Configuration System

To use the configuration system, you typically:

1. Start with the default configuration (`default.yaml`)
2. Create a task-specific configuration file that overrides specific parameters
3. Load and merge these configurations at runtime
4. Apply the resulting configuration to the training pipeline

```mermaid
sequenceDiagram
    participant User
    participant ConfigSystem as "Configuration System"
    participant TrainingPipeline as "Training Pipeline"
    
    User->>ConfigSystem: Load default.yaml
    User->>ConfigSystem: Load task_specific.yaml
    ConfigSystem->>ConfigSystem: Merge configurations
    User->>ConfigSystem: Apply memory constraints
    ConfigSystem->>TrainingPipeline: Initialize with merged config
    TrainingPipeline->>TrainingPipeline: Setup data provider
    TrainingPipeline->>TrainingPipeline: Build model architecture
    TrainingPipeline->>TrainingPipeline: Configure optimization
    TrainingPipeline->>TrainingPipeline: Run training
```

Sources: [algorithm/configs/default.yaml](), [algorithm/configs/transfer.yaml]()

## Memory Optimization Configuration

One of the key aspects of tiny-training is optimizing the memory footprint. The configuration system provides several parameters to control memory usage through sparse updates and partial backward passes:

| Memory Optimization Technique | Configuration Parameters                                           |
|-------------------------------|--------------------------------------------------------------------|
| Layer Selection               | `n_block_update`, `n_bias_update`, `n_weight_update`               |
| Tensor Sparsity               | `weight_update_ratio`, `weight_select_criteria`                    |
| Component Selection           | `pw1_weight_only`, `freeze_fc`                                     |
| Quantization                  | `quantize_gradient`, `train_scale`                                 |

These parameters allow users to fine-tune the memory usage based on the specific device constraints and accuracy requirements.

Sources: [algorithm/configs/default.yaml:48-59]()

## Configuration Integration with System Architecture

The configuration system integrates with the overall tiny-training architecture, providing parameters for different system components:

```mermaid
graph TD
    subgraph "Configuration System"
        A["default.yaml"] --> B["Merged Configuration"]
        C["task_specific.yaml"] --> B
    end
    
    subgraph "System Components"
        D["Data Loading Pipeline"]
        E["Model Architecture"]
        F["QAS Implementation"]
        G["Sparse Update Implementation"]
        H["Training Loop"]
    end
    
    B -->|"data_provider.*"| D
    B -->|"net_config.*"| E
    B -->|"backward_config.train_scale"| F
    B -->|"backward_config.*"| G
    B -->|"run_config.*"| H
```

Sources: [algorithm/configs/default.yaml]()

## Conclusion

The configuration system in tiny-training provides a flexible mechanism to customize the training process for on-device machine learning under memory constraints. By correctly configuring the parameters, users can achieve an optimal balance between memory usage and model accuracy, adapting the system to different hardware constraints and use cases.

---

