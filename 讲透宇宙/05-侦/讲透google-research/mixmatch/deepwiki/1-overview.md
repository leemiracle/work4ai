<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the MixMatch repository, a comprehensive semi-supervised learning framework implementing the MixMatch algorithm and related techniques. The repository contains implementations of multiple semi-supervised learning algorithms, data pipeline infrastructure, model architectures, and experiment management tools for reproducible research in semi-supervised learning.

The MixMatch framework is designed to train neural networks using both labeled and unlabeled data, with the core MixMatch algorithm combining consistency regularization, entropy minimization, and MixUp data augmentation techniques. For detailed information about specific algorithms, see [Semi-Supervised Learning Algorithms](#4). For setup and installation instructions, see [Getting Started](#2).

## System Architecture

The MixMatch repository follows a layered architecture with clear separation of concerns across data handling, model definitions, training infrastructure, and algorithm implementations.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        mixmatch["mixmatch.py<br/>MixMatch Algorithm"]
        mean_teacher["mean_teacher.py<br/>Mean Teacher"]
        ict_py["ict.py<br/>ICT Algorithm"] 
        pi_model["pi_model.py<br/>Pi Model"]
        fs_baseline["fs_baseline.py<br/>Fully Supervised Baseline"]
    end
    
    subgraph "Core Framework (libml/)"
        train_py["train.py<br/>Model & ClassifySemi"]
        models_py["models.py<br/>MultiModel Architecture Dispatcher"]
        data_py["data.py<br/>DataSet Management"]
        data_pair_py["data_pair.py<br/>SSL Data Pairing"]
        utils_py["utils.py<br/>TensorFlow Utilities"]
        layers_py["layers.py<br/>Custom Layers & Loss Functions"]
    end
    
    subgraph "Model Architectures"
        cnn13["CNN13"]
        resnet["ResNet"] 
        shakenet["ShakeNet"]
        convnet["ConvNet"]
    end
    
    subgraph "Data Pipeline"
        tfrecords["TFRecord Files<br/>cifar10-train.tfrecord<br/>svhn-train.tfrecord<br/>stl10-train.tfrecord"]
        create_datasets["scripts/create_datasets.py<br/>Dataset Download & Conversion"]
        create_split["scripts/create_split.py<br/>Semi-supervised Splits"]
    end
    
    subgraph "Experiment Management"
        readme["README.md<br/>Main Documentation"]
        run_scripts["runs/*.sh<br/>Experiment Scripts"]
        extract_accuracy["scripts/extract_accuracy.py<br/>Results Analysis"]
    end
    
    mixmatch --> train_py
    mean_teacher --> train_py
    ict_py --> train_py
    pi_model --> train_py
    fs_baseline --> train_py
    
    train_py --> models_py
    train_py --> utils_py
    train_py --> layers_py
    
    models_py --> cnn13
    models_py --> resnet
    models_py --> shakenet
    models_py --> convnet
    
    mixmatch --> data_pair_py
    mean_teacher --> data_pair_py
    ict_py --> data_pair_py
    pi_model --> data_pair_py
    
    data_pair_py --> data_py
    
    create_datasets --> tfrecords
    create_split --> tfrecords
    tfrecords --> data_py
    
    readme --> run_scripts
    run_scripts --> mixmatch
    run_scripts --> fs_baseline
    
    train_py --> extract_accuracy
```

Sources: [README.md:1-144]()

### Data Flow Architecture

```mermaid
flowchart TD
    raw_data["Raw Dataset Sources<br/>CIFAR-10, SVHN, STL-10, CIFAR-100"]
    
    subgraph "Data Preparation Pipeline"
        create_datasets_py["create_datasets.py<br/>Download & TFRecord Conversion"]
        create_split_py["create_split.py<br/>SSL Splits Generation"]
        tfrecord_files["TFRecord Files<br/>*-train.tfrecord<br/>*-test.tfrecord"]
    end
    
    subgraph "Data Loading & Processing"
        dataset_class["DataSet Class<br/>libml/data.py"]
        data_pair_registry["DATASETS Registry<br/>libml/data_pair.py"] 
        augmentation["Data augmentation_<br/>augment_cifar10()<br/>augment_svhn()"]
        ssl_splits["Semi-supervised Splits<br/>Labeled/Unlabeled Separation"]
    end
    
    subgraph "Training Data Flow"
        label_guessing["Label Guessing<br/>guess_label()"]
        mixup_augment["MixUp Augmentation<br/>Beta Distribution Mixing"]
        consistency_loss["Consistency Loss<br/>Cross-entropy + L2"]
    end
    
    subgraph "Model Training"
        model_architectures["MultiModel<br/>libml/models.py"]
        training_loop["Training Loop<br/>ClassifySemi.train()"]
        checkpoints["Model Checkpoints<br/>experiments/ Directory"]
    end
    
    raw_data --> create_datasets_py
    create_datasets_py --> create_split_py  
    create_split_py --> tfrecord_files
    tfrecord_files --> dataset_class
    dataset_class --> data_pair_registry
    data_pair_registry --> augmentation
    augmentation --> ssl_splits
    ssl_splits --> label_guessing
    label_guessing --> mixup_augment
    mixup_augment --> consistency_loss
    consistency_loss --> model_architectures
    model_architectures --> training_loop
    training_loop --> checkpoints
```

Sources: [README.md:20-40](), [README.md:65-107]()

## Core Components

### Algorithm Implementations
The repository implements several semi-supervised learning algorithms as standalone Python modules:

| Algorithm | Module | Key Technique |
|-----------|--------|---------------|
| MixMatch | `mixmatch.py` | Consistency regularization + MixUp + entropy minimization |
| Mean Teacher | `mean_teacher.py` | Exponential moving average teacher model |
| ICT | `ict.py` | Interpolation consistency training |
| Pi Model | `pi_model.py` | Temporal ensembling with stochastic augmentation |

### Core Framework (`libml/`)
The `libml` package provides shared infrastructure used by all algorithms:

- **`train.py`**: Contains `Model` and `ClassifySemi` base classes for training
- **`models.py`**: `MultiModel` dispatcher for different neural network architectures  
- **`data.py`**: `DataSet` class for TFRecord parsing and data pipeline management
- **`data_pair.py`**: `DATASETS` registry for semi-supervised data pairing
- **`utils.py`**: TensorFlow session management and GPU utilities
- **`layers.py`**: Custom layers including `MixMode` for MixUp operations

### Dataset Support
The framework supports multiple standard semi-supervised learning benchmarks:

| Dataset | Train Records | Test Records | Classes |
|---------|---------------|--------------|---------|
| CIFAR-10 | `cifar10-train.tfrecord` | `cifar10-test.tfrecord` | 10 |
| SVHN | `svhn-train.tfrecord` | `svhn-test.tfrecord` | 10 |
| STL-10 | `stl10-train.tfrecord` | `stl10-test.tfrecord` | 10 |
| CIFAR-100 | `cifar100-train.tfrecord` | `cifar100-test.tfrecord` | 100 |

### Experiment Configuration
Training experiments are configured through command-line flags and managed via shell scripts:

```bash
# Example MixMatch training command from README
python mixmatch.py --filters=32 --dataset=cifar10.3@250-5000 --w_match=75 --beta=0.75
```

The dataset specification format `cifar10.3@250-5000` indicates:
- `cifar10`: Dataset name
- `3`: Random seed for data shuffling  
- `250`: Number of labeled samples
- `5000`: Number of validation samples

Sources: [README.md:77-81](), [README.md:88-107]()

## Entry Points and Usage

### Primary Training Scripts
- **`mixmatch.py`**: Main MixMatch algorithm implementation
- **`mean_teacher.py`**: Mean Teacher semi-supervised learning
- **`fs_baseline.py`**: Fully supervised baseline for comparison

### Utility Scripts  
- **`scripts/create_datasets.py`**: Downloads and converts datasets to TFRecord format
- **`scripts/create_split.py`**: Creates semi-supervised data splits
- **`scripts/extract_accuracy.py`**: Extracts accuracy statistics from trained models

### Experiment Scripts
The `runs/` directory contains shell scripts with exact hyperparameters needed to reproduce published results. These scripts demonstrate proper usage patterns and serve as templates for new experiments.

Sources: [README.md:130-133]()

## System Integration

The MixMatch framework integrates several key technologies:

- **TensorFlow**: Primary deep learning framework for model training and inference
- **TFRecord**: Efficient binary format for storing and loading training data
- **TensorBoard**: Training monitoring and visualization through `--train_dir` logs
- **Virtual Environment**: Isolated Python environment managed via `requirements.txt`

The system is designed for GPU-accelerated training with `CUDA_VISIBLE_DEVICES` environment variable for device management.

Sources: [README.md:11-18](), [README.md:69-73](), [README.md:110-117]()

---

