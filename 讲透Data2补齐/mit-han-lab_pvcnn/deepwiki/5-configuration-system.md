<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/pvcnn · page 5 Configuration System · fetched 2026-11-22 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/__init__.py](configs/__init__.py)

</details>



This document describes the configuration system used in PVCNN to manage model, dataset, training, and evaluation parameters. The configuration system provides a flexible and modular approach to experiment with different model architectures and hyperparameters across various 3D point cloud datasets. For information about specific configurations for individual datasets, see [S3DIS Configurations](#5.1) or [KITTI Configurations](#5.2).

## Overview

PVCNN's configuration system is built around a hierarchical structure that allows for inheritance and overriding of settings. This design enables researchers to easily experiment with different model variants and hyperparameters while maintaining a clean organization of configuration files.

The system is primarily used for:

- Defining model architectures and hyperparameters
- Configuring dataset processing parameters
- Setting up training parameters (learning rate, batch size, etc.)
- Specifying evaluation metrics and protocols

Sources: [configs/__init__.py](), [README.md:159-163]()

## Configuration System Architecture

The configuration system is implemented as a hierarchical structure of Python objects that can be accessed and modified at runtime.

```mermaid
classDiagram
    class Config {
        +update(cfg)
        +merge_from_list(list)
    }
    
    class configs {
        +seed
        +deterministic
        +data: Config
        +dataset: Config
        +train: Config
        +evaluate: Config
    }
    
    Config -- configs : "creates"
    configs -- "configs.data" : "contains"
    configs -- "configs.dataset" : "contains"
    configs -- "configs.train" : "contains"
    configs -- "configs.evaluate" : "contains"
```

The `Config` class provides the foundation for the configuration system, allowing configurations to be updated and merged. The global `configs` object contains various configuration sections for different aspects of the system.

Sources: [configs/__init__.py:1-8]()

## Configuration Hierarchy

Configuration files are organized in a hierarchical directory structure, following the datasets and model architectures supported in PVCNN.

```mermaid
flowchart TD
    subgraph "Root Configuration"
        config["configs/"]
    end
    
    subgraph "Dataset Configurations" 
        s3dis["configs/s3dis/"]
        kitti["configs/kitti/"]
        shapenet["configs/shapenet/"]
    end
    
    subgraph "Model-specific Configurations"
        pvcnn["configs/s3dis/pvcnn/"]
        pointnet["configs/s3dis/pointnet/"]
        pvcnn2["configs/s3dis/pvcnn2/"]
        frustum["configs/kitti/frustum/"]
    end
    
    subgraph "Model Variants"
        area5["area5.py"]
        area5_c1["area5/c1.py"]
        area5_c0p5["area5/c0p5.py"]
        area5_c0p25["area5/c0p25.py"]
        pvcnne["pvcnne.py"]
    end
    
    config --> s3dis
    config --> kitti
    config --> shapenet
    
    s3dis --> pvcnn
    s3dis --> pointnet
    s3dis --> pvcnn2
    
    kitti --> frustum
    
    pvcnn --> area5
    pvcnn --> area5_c1
    pvcnn --> area5_c0p5
    pvcnn --> area5_c0p25
    
    frustum --> pvcnne
```

Each configuration file inherits settings from its parent directory and can override specific parameters. This structure allows for organized experimentation with model variants.

Sources: [README.md:153-157]()

## Configuration Usage Flow

The following diagram illustrates how the configuration system integrates with the training pipeline:

```mermaid
sequenceDiagram
    participant User
    participant train_py as "train.py"
    participant ConfigSystem as "Configuration System"
    participant Model as "Model Initialization"
    participant Dataset as "Dataset Loader"
    participant Training as "Training Loop"
    
    User->>train_py: python train.py [config-file] --devices [gpu-ids]
    train_py->>ConfigSystem: Load configuration file
    ConfigSystem->>train_py: Return merged configuration
    
    train_py->>ConfigSystem: Apply command-line overrides
    
    train_py->>Model: Initialize with configs.model
    train_py->>Dataset: Setup with configs.data/configs.dataset
    
    Model->>Training: Pass initialized model
    Dataset->>Training: Pass dataset loaders
    
    Training->>ConfigSystem: Access training parameters from configs.train
    
    Note over Training: Training with configuration-specified parameters
```

The configuration file specified on the command line is loaded and merged with the default configurations. Command-line arguments can override specific configuration values using the `--configs.[section].[parameter]` syntax.

Sources: [README.md:159-173]()

## Configuration Components

The configuration system is organized into several main sections:

| Section | Purpose | Examples |
|---------|---------|----------|
| `configs.data` | Data processing parameters | Number of workers, batch size |
| `configs.dataset` | Dataset-specific settings | Dataset path, preprocessing parameters |
| `configs.model` | Model architecture | Model type, number of layers, feature channels |
| `configs.train` | Training parameters | Learning rate, optimizer, scheduler |
| `configs.evaluate` | Evaluation settings | Metrics, checkpoints paths, test parameters |

Sources: [configs/__init__.py:6-8](), [README.md:134-141]()

## Configuration Example

Below is an example of how configurations are used for different model variants. PVCNN has several variations with different channel capacities, represented by different configuration files:

```mermaid
graph LR
    subgraph "PVCNN Channel Capacity Variants"
        c0p125["PVCNN (0.125×C)"]
        c0p25["PVCNN (0.25×C)"]
        c0p5["PVCNN (0.5×C)"]
        c1["PVCNN (1×C)"]
    end
    
    subgraph "Configuration Files"
        cfg_c0p125["configs/s3dis/pvcnn/area5/c0p125.py"]
        cfg_c0p25["configs/s3dis/pvcnn/area5/c0p25.py"]
        cfg_c0p5["configs/s3dis/pvcnn/area5/c0p5.py"]
        cfg_c1["configs/s3dis/pvcnn/area5/c1.py"]
    end
    
    c0p125 --> cfg_c0p125
    c0p25 --> cfg_c0p25
    c0p5 --> cfg_c0p5
    c1 --> cfg_c1
```

Each variant has its own configuration file that specifies different channel capacities while inheriting other parameters from the parent configurations.

Sources: [README.md:80-88]()

## Using Configurations for Training and Evaluation

### Training with Configurations

To train a model using a specific configuration:

```bash
python train.py [config-file] --devices [gpu-ids]
```

For example, to train PVCNN on S3DIS holding out Area 5:

```bash
python train.py configs/s3dis/pvcnn/area5/c1.py --devices 0,1
```

Sources: [README.md:153-163]()

### Evaluation with Configurations

To evaluate a trained model:

```bash
python train.py [config-file] --devices [gpu-ids] --evaluate
```

To evaluate using a specific checkpoint:

```bash
python train.py [config-file] --devices [gpu-ids] --evaluate --configs.evaluate.best_checkpoint_path [path]
```

For example, to evaluate PVCNN on S3DIS Area 5:

```bash
python train.py configs/s3dis/pvcnn/area5.py --devices 0,1 --evaluate --configs.evaluate.best_checkpoint_path s3dis.pvcnn.area5.c1.pth.tar
```

For KITTI evaluation with multiple measurements:

```bash
python train.py configs/kitti/frustum/pvcnne.py --devices 0 --evaluate --configs.evaluate.best_checkpoint_path kitti.frustum.pvcnne.pth.tar --configs.evaluate.num_tests [#measurements]
```

Sources: [README.md:129-147]()

## Customizing Configurations

The configuration system allows customizing parameters in two ways:

1. **Creating new configuration files**: Inherit from existing configurations and override specific parameters
2. **Command-line overrides**: Modify configuration parameters at runtime using the `--configs.[section].[parameter]` syntax

This flexibility enables quick experimentation with different hyperparameters without modifying the codebase.

Sources: [README.md:134-147]()

---

