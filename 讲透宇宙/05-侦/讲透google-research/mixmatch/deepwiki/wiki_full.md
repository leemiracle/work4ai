# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation, configuration, and basic setup required to run MixMatch experiments. It provides step-by-step instructions for preparing the environment, downloading datasets, and executing your first semi-supervised learning experiment.

For detailed information about the core framework components, see [Core Framework](#3). For specific algorithm implementations, see [Semi-Supervised Learning Algorithms](#4). For advanced experiment configuration and reproducing published results, see [Experiment Management](#8).

## Prerequisites and Dependencies

The MixMatch framework requires specific system dependencies and Python packages to function correctly. The system is built on TensorFlow 1.14.0 and requires GPU support for practical training times.

### System Requirements

| Component | Requirement |
|-----------|------------|
| Python | 3.6+ |
| CUDA | Compatible with TensorFlow 1.14.0 |
| GPU Memory | Minimum 4GB recommended |
| Storage | 5-10GB for datasets |

### Python Dependencies

The core dependencies are specified in [requirements.txt:1-7]() and include:

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow-gpu` | 1.14.0 | Core ML framework |
| `numpy` | Latest | Numerical computations |
| `absl-py` | Latest | Command-line flag parsing |
| `easydict` | Latest | Configuration management |
| `tqdm` | Latest | Progress bars |
| `cython` | Latest | Performance optimizations |

**Setup Workflow**

```mermaid
flowchart TD
    A["System Dependencies"] --> B["create_datasets.py"]
    A --> C["Python Virtual Environment"]
    C --> D["pip install requirements.txt"]
    D --> E["Export ML_DATA Environment Variable"]
    E --> B
    B --> F["create_split.py Scripts"]
    F --> G["Semi-supervised Dataset Splits"]
    G --> H["Ready for Training"]
    H --> I["mixmatch.py Execution"]
    
    B --> J["TFRecord Files"]
    J --> K["cifar10-train.tfrecord"]
    J --> L["svhn-train.tfrecord"] 
    J --> M["stl10-train.tfrecord"]
    
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:11-18](), [requirements.txt:1-7]()

## Installation Process

### Step 1: Install System Dependencies

Install the required system packages using the package manager:

```bash
sudo apt install python3-dev python3-virtualenv python3-tk imagemagick
```

The `python3-tk` package is required for matplotlib plotting, while `imagemagick` handles image processing operations used in data augmentation.

### Step 2: Create Python Environment

Set up an isolated Python environment to avoid dependency conflicts:

```bash
virtualenv -p python3 --system-site-packages env3
. env3/bin/activate
```

The `--system-site-packages` flag allows access to system-wide Python packages while maintaining isolation for project-specific dependencies.

### Step 3: Install Python Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

This installs TensorFlow GPU 1.14.0 and all supporting libraries as specified in [requirements.txt:1-7]().

Sources: [README.md:11-18]()

## Dataset Preparation

The MixMatch framework requires datasets to be converted to TensorFlow's TFRecord format and split into semi-supervised configurations. The `ML_DATA` environment variable must point to the dataset storage location.

### Environment Configuration

```bash
export ML_DATA="path to where you want the datasets saved"
export PYTHONPATH=$PYTHONPATH:.
```

The `PYTHONPATH` modification ensures Python can import the `libml` modules from the project root.

### Dataset Download and Conversion

**Dataset Creation Process**

```mermaid
flowchart LR
    A["create_datasets.py"] --> B["Download Raw Data"]
    B --> C["CIFAR-10 Dataset"]
    B --> D["SVHN Dataset"] 
    B --> E["STL-10 Dataset"]
    C --> F["cifar10-train.tfrecord"]
    D --> G["svhn-train.tfrecord"]
    D --> H["svhn-extra.tfrecord"]
    E --> I["stl10-train.tfrecord"]
    E --> J["stl10-unlabeled.tfrecord"]
    
    F --> K["create_split.py"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["SSL Directory Structure"]
    L --> M["$ML_DATA/SSL/cifar10"]
    L --> N["$ML_DATA/SSL/svhn"]
    L --> O["$ML_DATA/SSL/stl10"]
```

Sources: [README.md:20-26](), [README.md:29-40]()

Execute the dataset creation script:

```bash
CUDA_VISIBLE_DEVICES= ./scripts/create_datasets.py
cp $ML_DATA/svhn-test.tfrecord $ML_DATA/svhn_noextra-test.tfrecord
```

The `CUDA_VISIBLE_DEVICES=` prefix disables GPU usage for dataset creation, which runs faster on CPU.

### Semi-supervised Dataset Splits

Create semi-supervised splits with different labeled sample sizes:

```bash
for seed in 1 2 3 4 5; do
    for size in 250 500 1000 2000 4000; do
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL/svhn $ML_DATA/svhn-train.tfrecord $ML_DATA/svhn-extra.tfrecord &
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL/svhn_noextra $ML_DATA/svhn-train.tfrecord &
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL/cifar10 $ML_DATA/cifar10-train.tfrecord &
    done
    CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=10000 $ML_DATA/SSL/cifar100 $ML_DATA/cifar100-train.tfrecord &
    CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=1000 $ML_DATA/SSL/stl10 $ML_DATA/stl10-train.tfrecord $ML_DATA/stl10-unlabeled.tfrecord &
    wait
done
```

This creates multiple random splits for statistical evaluation, using the `create_split.py` script with different seed values and labeled sample sizes.

Sources: [README.md:29-40]()

## Basic Usage and Verification

### First Training Run

Execute a basic MixMatch training run to verify the setup:

```bash
CUDA_VISIBLE_DEVICES=0 python mixmatch.py --filters=32 --dataset=cifar10.3@250-5000 --w_match=75 --beta=0.75
```

**Basic Training Flow**

```mermaid
flowchart TD
    A["mixmatch.py"] --> B["ArgumentParser Configuration"]
    B --> C["Dataset Loading"]
    C --> D["libml.data_pair.DATASETS"]
    D --> E["Model Architecture Selection"]
    E --> F["libml.models MultiModel"]
    F --> G["Training Loop"]
    G --> H["libml.train ClassifySemi"]
    H --> I["TensorBoard Logging"]
    H --> J["Checkpoint Saving"]
    I --> K["experiments/ Directory"]
    J --> K
    
    C --> L["cifar10.3@250-5000"]
    L --> M["250 Labeled Samples"]
    L --> N["5000 Validation Samples"] 
    L --> O["Seed 3 Shuffle"]
```

Sources: [README.md:75-81](), [README.md:88-107]()

### Dataset Naming Convention

The dataset names follow the pattern `{dataset}.{seed}@{labeled_size}-{validation_size}`:

| Component | Example | Description |
|-----------|---------|-------------|
| `dataset` | `cifar10` | Dataset name |
| `seed` | `3` | Random seed for shuffling |
| `labeled_size` | `250` | Number of labeled samples |
| `validation_size` | `5000` | Number of validation samples |

Valid configurations are defined in [README.md:88-107]() for `cifar10`, `svhn`, `svhn_noextra`, `cifar100`, and `stl10` datasets.

### Training Progress Monitoring

Monitor training progress using TensorBoard:

```bash
tensorboard.sh --port 6007 --logdir experiments/
```

The training creates logs in the `experiments/` directory by default, organized by dataset and hyperparameter configuration.

### Accuracy Extraction

Extract final model accuracy using the provided script:

```bash
./scripts/extract_accuracy.py experiments/compare/cifar10.3@250-5000/MixMatch_archresnet_batch64_beta0.75_ema0.999_filters32_lr0.002_nclass10_repeat4_scales3_w_match75.0_wd0.02
```

This creates a `stats/accuracy.json` file containing the median accuracy of the last 20 checkpoints, which is the evaluation method used in the published paper.

Sources: [README.md:110-128]()

## Verification and Next Steps

### Successful Setup Indicators

- The `mixmatch.py` script starts without import errors
- Dataset files are created in `$ML_DATA` directory
- TensorBoard shows loss curves decreasing
- GPU utilization is visible during training

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Import errors | Verify `PYTHONPATH=$PYTHONPATH:.` is set |
| CUDA errors | Check TensorFlow-GPU and CUDA compatibility |
| Dataset not found | Verify `ML_DATA` environment variable |
| Out of memory | Reduce batch size or model filters |

### Next Steps

After successful setup:

1. **Explore Algorithms**: Try different semi-supervised methods like `mean_teacher.py`, `ict.py`, or `pi_model.py`
2. **Experiment Configuration**: Review `runs/*.sh` scripts for reproducing paper results
3. **Model Architectures**: Experiment with different architectures using the `--arch` flag
4. **Hyperparameter Tuning**: Adjust learning rates, regularization weights, and augmentation parameters

For detailed algorithm documentation, see [Semi-Supervised Learning Algorithms](#4). For reproducing published results, see [Experiment Management](#8).

Sources: [README.md:130-133]()

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PDF/MixMatch NeurIPS 2019 poster.pdf](PDF/MixMatch NeurIPS 2019 poster.pdf)
- [libml/data.py](libml/data.py)
- [libml/models.py](libml/models.py)
- [libml/train.py](libml/train.py)

</details>



The Core Framework provides the foundational infrastructure for all semi-supervised learning algorithms in the MixMatch repository. This framework, implemented in the `libml` library, consists of four main subsystems: data pipeline management, model architectures, training infrastructure, and utility components. The framework is designed to support multiple semi-supervised learning algorithms through a unified interface built around the `ClassifySemi` base class.

For specific implementation details of semi-supervised algorithms that build on this framework, see [Semi-Supervised Learning Algorithms](#4). For fully supervised baseline implementations, see [Fully Supervised Baselines](#5).

## Framework Architecture

The Core Framework follows a layered architecture where semi-supervised algorithms inherit from base classes that provide data handling, model dispatch, and training infrastructure.

### Core Class Hierarchy

```mermaid
classDiagram
    class Model {
        +train_dir: str
        +dataset: DataSet
        +session: tf.Session
        +step: tf.Variable
        +ops: EasyDict
        +experiment_name() str
        +eval_mode() Model
        +model() dict
        +add_summaries()
    }
    
    class ClassifySemi {
        +nclass: int
        +train_step()
        +train()
        +tune()
        +eval_checkpoint()
        +cache_eval()
        +eval_stats()
    }
    
    class MultiModel {
        +MODEL_CNN13: str
        +MODEL_CONVNET: str
        +MODEL_RESNET: str
        +MODEL_SHAKE: str
        +classifier()
        +augment()
    }
    
    class CNN13 {
        +classifier()
    }
    
    class ConvNet {
        +classifier()
    }
    
    class ResNet {
        +classifier()
    }
    
    class ShakeNet {
        +classifier()
    }
    
    class DataSet {
        +name: str
        +train_labeled: tf.data.Dataset
        +train_unlabeled: tf.data.Dataset
        +test: tf.data.Dataset
        +valid: tf.data.Dataset
        +mean: float
        +std: float
        +nclass: int
        +creator()
    }
    
    Model <|-- ClassifySemi
    ClassifySemi <|-- CNN13
    ClassifySemi <|-- ConvNet  
    ClassifySemi <|-- ResNet
    ClassifySemi <|-- ShakeNet
    CNN13 <|-- MultiModel
    ConvNet <|-- MultiModel
    ResNet <|-- MultiModel
    ShakeNet <|-- MultiModel
    Model --> DataSet : uses
```

Sources: [libml/train.py:40-259](), [libml/models.py:26-181](), [libml/data.py:124-142]()

### Data Processing Pipeline

The framework processes data through a structured pipeline that handles TFRecord parsing, augmentation, and semi-supervised data splitting.

```mermaid
flowchart TD
    tfrecords["TFRecord Files<br/>cifar10-train.tfrecord"] --> record_parse["record_parse()"]
    record_parse --> default_parse["default_parse()"]
    default_parse --> dataset_fn["dataset()"]
    dataset_fn --> memoize_fn["memoize()"]
    memoize_fn --> DataSet_creator["DataSet.creator()"]
    
    subgraph "DataSet Components"
        train_labeled["train_labeled<br/>tf.data.Dataset"]
        train_unlabeled["train_unlabeled<br/>tf.data.Dataset"] 
        test["test<br/>tf.data.Dataset"]
        valid["valid<br/>tf.data.Dataset"]
    end
    
    DataSet_creator --> train_labeled
    DataSet_creator --> train_unlabeled
    DataSet_creator --> test
    DataSet_creator --> valid
    
    subgraph "Augmentation Functions"
        augment_cifar10["augment_cifar10()"]
        augment_svhn["augment_svhn()"]
        augment_stl10["augment_stl10()"]
    end
    
    train_labeled --> augment_cifar10
    train_unlabeled --> augment_cifar10
    
    subgraph "Global Registry"
        DATASETS["DATASETS<br/>Global Registry"]
    end
    
    DataSet_creator --> DATASETS
```

Sources: [libml/data.py:39-47](), [libml/data.py:50-52](), [libml/data.py:55-59](), [libml/data.py:62-84](), [libml/data.py:143-178](), [libml/data.py:181-200]()

## Core Components

### Base Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Model` | Base class for all models with experiment management | `experiment_name()`, `eval_mode()`, `model()` |
| `ClassifySemi` | Semi-supervised classification framework | `train_step()`, `train()`, `eval_stats()` |
| `DataSet` | Dataset management and pipeline configuration | `creator()` (classmethod) |

Sources: [libml/train.py:40-124](), [libml/train.py:126-259](), [libml/data.py:124-178]()

### Model Architecture Dispatch

The `MultiModel` class provides a unified interface for selecting between different neural network architectures:

```mermaid
graph LR
    MultiModel --> arch_flag["FLAGS.arch"]
    arch_flag --> MODEL_CNN13["MODEL_CNN13<br/>'cnn13'"]
    arch_flag --> MODEL_CONVNET["MODEL_CONVNET<br/>'convnet'"]
    arch_flag --> MODEL_RESNET["MODEL_RESNET<br/>'resnet'"]
    arch_flag --> MODEL_SHAKE["MODEL_SHAKE<br/>'shake'"]
    
    MODEL_CNN13 --> CNN13_classifier["CNN13.classifier()"]
    MODEL_CONVNET --> ConvNet_classifier["ConvNet.classifier()"]
    MODEL_RESNET --> ResNet_classifier["ResNet.classifier()"]
    MODEL_SHAKE --> ShakeNet_classifier["ShakeNet.classifier()"]
```

Sources: [libml/models.py:160-181]()

### Training Infrastructure

The training system is built around the `ClassifySemi` class which manages:

| Component | Responsibility | Key Implementation |
|-----------|---------------|-------------------|
| Training Loop | Coordinate labeled/unlabeled data batching | `train()` method with `MonitoredTrainingSession` |
| Evaluation | Cache datasets and compute accuracy metrics | `cache_eval()`, `eval_stats()` |
| Checkpointing | Save and restore model state | `tf.train.Scaffold` with configurable retention |
| Experiment Management | Directory structure and parameter logging | `train_dir`, `save_args()` |

Sources: [libml/train.py:140-174](), [libml/train.py:188-201](), [libml/train.py:202-225](), [libml/train.py:226-248]()

### Data Pipeline Configuration

The framework supports multiple datasets through a registry system:

```mermaid
graph TD
    DATASETS_registry["DATASETS Registry"] --> cifar10_configs["CIFAR-10 Configurations<br/>seeds: 0-5<br/>labels: 250,500,1000,2000,4000,8000<br/>valid: 1,5000"]
    DATASETS_registry --> cifar100_configs["CIFAR-100 Configurations<br/>seeds: 0-5<br/>labels: 10000<br/>valid: 1,5000"]
    DATASETS_registry --> stl10_configs["STL-10 Configurations<br/>seeds: 0-5<br/>labels: 1000,5000<br/>valid: 1,500"]
    DATASETS_registry --> svhn_configs["SVHN Configurations<br/>seeds: 0-5<br/>labels: 250,500,1000,2000,4000,8000<br/>valid: 1,5000"]
    
    cifar10_configs --> DataSet_creator1["DataSet.creator()<br/>augment_cifar10"]
    cifar100_configs --> DataSet_creator2["DataSet.creator()<br/>augment_cifar10"]
    stl10_configs --> DataSet_creator3["DataSet.creator()<br/>augment_stl10"]
    svhn_configs --> DataSet_creator4["DataSet.creator()<br/>augment_svhn"]
```

Sources: [libml/data.py:185-200](), [libml/data.py:181-183]()

## Framework Integration

Semi-supervised learning algorithms integrate with the Core Framework by:

1. **Inheriting from `ClassifySemi`** - Provides training loop, evaluation, and experiment management
2. **Using `MultiModel`** - Enables architecture selection via command-line flags  
3. **Accessing `DataSet`** - Gets preprocessed labeled/unlabeled data splits through the registry
4. **Implementing `model()`** - Defines algorithm-specific loss functions and operations

The framework automatically handles:
- TensorFlow session management through `utils.get_config()`
- GPU detection and parallel processing configuration
- Checkpoint saving with configurable retention policies
- TensorBoard summary generation for training metrics
- Experiment directory creation and parameter serialization

Sources: [libml/train.py:126-131](), [libml/models.py:160-177](), [libml/data.py:185-200](), [libml/train.py:40-68]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/data.py](libml/data.py)
- [libml/data_pair.py](libml/data_pair.py)

</details>



This document covers the data loading, preprocessing, augmentation, and semi-supervised data splitting systems that form the foundation of the MixMatch framework. The data pipeline handles TFRecord parsing, memory caching, augmentation stacking, and manages the complex requirements of semi-supervised learning datasets.

For information about model architectures that consume this data, see [Model Architectures](#3.2). For details about the training framework that orchestrates data consumption, see [Training Framework](#3.3).

## System Overview

The data pipeline consists of two primary components: the core data management system in `libml/data.py` and the semi-supervised learning extensions in `libml/data_pair.py`. The system processes TFRecord files, applies augmentations, manages memory caching, and provides labeled/unlabeled data splits for semi-supervised learning algorithms.

```mermaid
graph TD
    subgraph "Raw Data Sources"
        A["TFRecord Files"]
        B["cifar10-train.tfrecord"]
        C["svhn-train.tfrecord"]
        D["stl10-train.tfrecord"]
    end
    
    subgraph "Core Data Pipeline"
        E["record_parse()"]
        F["default_parse()"]
        G["dataset()"]
        H["memoize()"]
    end
    
    subgraph "Augmentation System"
        I["augment_mirror()"]
        J["augment_shift()"]
        K["augment_noise()"]
        L["Dataset-specific augmenters"]
    end
    
    subgraph "DataSet Management"
        M["DataSet class"]
        N["DATASETS registry"]
        O["Semi-supervised splits"]
    end
    
    subgraph "SSL Extensions"
        P["stack_augment()"]
        Q["Class consistency"]
        R["libml/data_pair.py"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    G --> E
    E --> F
    F --> H
    H --> M
    
    I --> L
    J --> L
    K --> L
    L --> M
    
    M --> N
    N --> O
    O --> P
    P --> Q
    Q --> R
    
    style M fill:#f9f9f9
    style N fill:#f9f9f9
    style P fill:#f9f9f9
```

Sources: [libml/data.py:1-201](), [libml/data_pair.py:1-55]()

## TFRecord Parsing and Loading

The pipeline begins with TFRecord file parsing through the `record_parse` function, which extracts images and labels from serialized TensorFlow records. The system normalizes images to the range [-1, 1] and handles parallel parsing for performance.

### Core Parsing Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `record_parse` | Parse single TFRecord | Image decoding, normalization to [-1, 1] |
| `default_parse` | Parallel parsing wrapper | GPU-aware parallelization |
| `dataset` | TFRecord dataset creation | File globbing, validation |

The `record_parse` function [libml/data.py:39-47]() performs the fundamental parsing operation:

```mermaid
graph LR
    A["Serialized TFRecord"] --> B["tf.parse_single_example"]
    B --> C["Extract image bytes"]
    B --> D["Extract label"]
    C --> E["tf.image.decode_image"]
    E --> F["Cast to float32"]
    F --> G["Normalize to [-1, 1]"]
    G --> H["Return dict"]
    D --> H
```

The `default_parse` function [libml/data.py:50-52]() provides GPU-aware parallel processing, scaling the number of parallel calls based on available GPUs and the `FLAGS.para_parse` setting.

Sources: [libml/data.py:39-59]()

## Data Augmentation System

The augmentation system provides both basic augmentation primitives and dataset-specific augmentation pipelines. Augmentations are applied through TensorFlow operations for efficient GPU processing.

### Basic Augmentation Primitives

| Function | Operation | Parameters |
|----------|-----------|------------|
| `augment_mirror` | Random horizontal flip | None |
| `augment_shift` | Random translation with padding | Width parameter |
| `augment_noise` | Gaussian noise addition | Standard deviation |

### Dataset-Specific Augmentation Pipelines

The system defines specialized augmentation functions for each supported dataset:

- `augment_cifar10`: Mirror + 4-pixel shift [libml/data.py:182]()
- `augment_svhn`: 4-pixel shift only [libml/data.py:183]()
- `augment_stl10`: Mirror + 12-pixel shift [libml/data.py:181]()

```mermaid
graph TD
    subgraph "Basic Augmentations"
        A["augment_mirror()"]
        B["augment_shift()"]
        C["augment_noise()"]
    end
    
    subgraph "Dataset Pipelines"
        D["augment_cifar10"]
        E["augment_svhn"]
        F["augment_stl10"]
    end
    
    subgraph "SSL Extensions"
        G["stack_augment()"]
        H["Multiple augmentations"]
        I["Class consistency"]
    end
    
    A --> D
    B --> D
    B --> E
    A --> F
    B --> F
    
    D --> G
    E --> G
    F --> G
    
    G --> H
    H --> I
```

Sources: [libml/data.py:87-98](), [libml/data.py:181-183]()

## Memory Caching System

The `memoize` function [libml/data.py:62-84]() provides an in-memory caching mechanism that loads entire datasets into RAM for faster access during training. This is particularly important for smaller datasets where I/O overhead would otherwise dominate training time.

### Memoization Process

```mermaid
graph TD
    A["TensorFlow Dataset"] --> B["Prefetch 16 samples"]
    B --> C["Create TF Session"]
    C --> D["Iterate through dataset"]
    D --> E["Collect all samples"]
    E --> F["Stack images and labels"]
    F --> G["Create numpy arrays"]
    G --> H["tf.py_func wrapper"]
    H --> I["New dataset from indices"]
    I --> J["Shuffled cached dataset"]
```

The system automatically decides whether to use memoization based on the `do_memoize` parameter, with larger datasets like STL-10 and SVHN bypassing memoization due to memory constraints.

Sources: [libml/data.py:62-84]()

## Semi-Supervised Data Management

The `DataSet` class [libml/data.py:124-142]() serves as the central data container, managing both labeled and unlabeled data splits required for semi-supervised learning. The class maintains separate datasets for training, evaluation, and testing phases.

### DataSet Class Structure

| Attribute | Purpose | Type |
|-----------|---------|------|
| `train_labeled` | Labeled training data | tf.data.Dataset |
| `train_unlabeled` | Unlabeled training data | tf.data.Dataset |
| `eval_labeled` | Labeled evaluation data | tf.data.Dataset |
| `eval_unlabeled` | Unlabeled evaluation data | tf.data.Dataset |
| `test` | Test dataset | tf.data.Dataset |
| `valid` | Validation dataset | tf.data.Dataset |

### Dataset Creation Process

The `DataSet.creator` class method [libml/data.py:143-178]() implements a factory pattern for creating configured dataset instances:

```mermaid
graph TD
    A["Dataset Name & Config"] --> B["Locate TFRecord files"]
    B --> C["Parse train_labeled"]
    B --> D["Parse train_unlabeled"]
    B --> E["Parse test data"]
    C --> F["Apply augmentation"]
    D --> G["Apply augmentation"]
    F --> H["Optional memoization"]
    G --> I["Optional memoization"]
    H --> J["DataSet instance"]
    I --> J
    E --> J
    
    subgraph "Configuration"
        K["Seed"]
        L["Label count"]
        M["Validation size"]
        N["Augmentation functions"]
    end
    
    K --> A
    L --> A
    M --> A
    N --> F
    N --> G
```

Sources: [libml/data.py:124-178]()

## Class Consistency and Stacked Augmentation

The `libml/data_pair.py` module extends the base data pipeline with class consistency features required by semi-supervised learning algorithms. The `stack_augment` function [libml/data_pair.py:25-32]() creates multiple augmented versions of unlabeled samples for consistency regularization.

### Stack Augmentation Process

```mermaid
graph LR
    A["Input sample"] --> B["Apply augmentation"]
    B --> C["Repeat nu times"]
    C --> D["Stack augmented samples"]
    D --> E["Return stacked tensor"]
    
    subgraph "Configuration"
        F["FLAGS.nu"]
        G["Number of augmentations"]
    end
    
    F --> C
    G --> C
```

The `FLAGS.nu` parameter controls how many augmented versions are created for each unlabeled sample, with a default value of 2 for class consistency training.

Sources: [libml/data_pair.py:21-32]()

## Dataset Registry System

Both modules maintain `DATASETS` dictionaries that serve as registries of available dataset configurations. The registries use a naming convention that includes the dataset name, random seed, label count, and validation size.

### Registry Structure

The datasets are generated through itertools.product to create all combinations of:
- Seeds: 0-5 (for reproducibility)
- Label counts: [250, 500, 1000, 2000, 4000, 8000] (semi-supervised scenarios)
- Validation sizes: [1, 5000] (different validation strategies)

```mermaid
graph TD
    subgraph "Base Registry (libml/data.py)"
        A["CIFAR-10 variants"]
        B["CIFAR-100 variants"]
        C["STL-10 variants"]
        D["SVHN variants"]
    end
    
    subgraph "SSL Registry (libml/data_pair.py)"
        E["CIFAR-10 + stack_augment"]
        F["CIFAR-100 + stack_augment"]
        G["STL-10 + stack_augment"]
        H["SVHN + stack_augment"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> H
    
    subgraph "Configuration Space"
        I["6 seeds × label_counts × validation_sizes"]
        J["Cartesian product expansion"]
    end
    
    I --> A
    I --> B
    I --> C
    I --> D
    J --> E
    J --> F
    J --> G
    J --> H
```

Sources: [libml/data.py:185-201](), [libml/data_pair.py:35-55]()

## Performance Optimization

The data pipeline implements several performance optimizations:

### Parallel Processing
- `FLAGS.para_parse`: Controls TFRecord parsing parallelism [libml/data.py:31]()
- `FLAGS.para_augment`: Controls augmentation parallelism [libml/data.py:32]()
- GPU-aware scaling: Parallel calls scale with available GPUs [libml/data.py:51]()

### Memory Management
- `FLAGS.shuffle`: Buffer size for dataset shuffling [libml/data.py:33]()
- Selective memoization: Large datasets bypass memory caching [libml/data.py:150]()
- Prefetching: 16-sample prefetch buffer in memoization [libml/data.py:65]()

### Dataset-Specific Optimizations
- STL-10 and SVHN: `do_memoize=False` due to size constraints
- CIFAR-10/100: Full memoization for faster iteration
- Validation split management: Configurable validation sizes

Sources: [libml/data.py:31-36](), [libml/data.py:192-200]()

---

# Page: Model Architectures

# Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PDF/MixMatch NeurIPS 2019 poster.pdf](PDF/MixMatch NeurIPS 2019 poster.pdf)
- [libml/models.py](libml/models.py)

</details>



This document covers the neural network architectures available in the MixMatch framework. These architectures serve as the backbone models for all semi-supervised learning algorithms implemented in the repository, including MixMatch, Mean Teacher, ICT, and Pi Model. The architectures are designed to work with common computer vision datasets like CIFAR-10, SVHN, and STL-10.

For information about how these architectures integrate with the training framework, see [Training Framework](#3.3). For details about data preprocessing that feeds into these models, see [Data Pipeline](#3.1).

## Architecture Overview

The model architecture system in MixMatch provides four distinct neural network architectures, all accessible through a unified interface. Each architecture inherits from the `ClassifySemi` base class and implements a `classifier` method that defines the forward pass.

### Architecture Dispatcher System

```mermaid
graph TD
    MultiModel["MultiModel<br/>Dispatcher Class"] --> CNN13["CNN13<br/>Mean Teacher Style"]
    MultiModel --> ConvNet["ConvNet<br/>Basic CNN"]
    MultiModel --> ResNet["ResNet<br/>Residual Network"]
    MultiModel --> ShakeNet["ShakeNet<br/>Shake-Shake Regularization"]
    
    subgraph "Training Algorithms"
        MixMatch["mixmatch.py"]
        MeanTeacher["mean_teacher.py"] 
        ICT["ict.py"]
        PiModel["pi_model.py"]
    end
    
    MixMatch --> MultiModel
    MeanTeacher --> MultiModel
    ICT --> MultiModel
    PiModel --> MultiModel
    
    subgraph "Base Framework"
        ClassifySemi["ClassifySemi<br/>Base Training Class"]
    end
    
    CNN13 --> ClassifySemi
    ConvNet --> ClassifySemi
    ResNet --> ClassifySemi
    ShakeNet --> ClassifySemi
```

**Sources:** [libml/models.py:160-181]()

### Architecture Selection

Architecture selection is controlled through the `arch` command-line flag, which accepts one of four values: `cnn13`, `convnet`, `resnet`, or `shake`. The `MultiModel` class serves as a dispatcher that routes to the appropriate architecture implementation.

```mermaid
graph LR
    Flag["--arch FLAG<br/>cnn13|convnet|resnet|shake"] --> MultiModel["MultiModel.classifier()"]
    MultiModel --> CNN13_Method["CNN13.classifier()"]
    MultiModel --> ConvNet_Method["ConvNet.classifier()"]
    MultiModel --> ResNet_Method["ResNet.classifier()"]
    MultiModel --> ShakeNet_Method["ShakeNet.classifier()"]
```

**Sources:** [libml/models.py:168-177](), [libml/models.py:180-181]()

## CNN13 Architecture

The `CNN13` class implements a simplified version of the network used in the Mean Teacher paper. This architecture removes several non-standard components from the original implementation, including dropout layers, Gaussian noise, and forked dense layers.

### CNN13 Network Structure

| Layer Type | Configuration | Output Shape |
|------------|---------------|--------------|
| Conv2D (×3) | 3×3, filters, LeakyReLU, BatchNorm | 32×32×filters |
| MaxPool2D | 2×2 stride | 16×16×filters |
| Conv2D (×3) | 3×3, 2×filters, LeakyReLU, BatchNorm | 16×16×(2×filters) |
| MaxPool2D | 2×2 stride | 8×8×(2×filters) |
| Conv2D | 3×3, 4×filters, LeakyReLU, valid padding | 6×6×(4×filters) |
| Conv2D | 1×1, 2×filters, LeakyReLU | 6×6×(2×filters) |
| Conv2D | 1×1, filters, LeakyReLU | 6×6×filters |
| GlobalAvgPool | Reduce mean over spatial dims | filters |
| Dense | Linear classifier | nclass |

The architecture uses batch normalization with momentum 0.999 and LeakyReLU activations throughout. It is specifically designed for 32×32 input images (scales=3).

**Sources:** [libml/models.py:26-59]()

## ConvNet Architecture  

The `ConvNet` class provides a basic convolutional architecture with a simple scaling pattern. It uses a straightforward design where filter counts double at each scale level.

### ConvNet Network Structure

```mermaid
graph TD
    Input["Input Image<br/>32×32×3"] --> InitConv["Conv2D<br/>3×3, filters"]
    InitConv --> Scale0["Scale 0<br/>Conv×2 + AvgPool"]
    Scale0 --> Scale1["Scale 1<br/>Conv×2 + AvgPool"] 
    Scale1 --> ScaleN["Scale N<br/>Conv×2 + AvgPool"]
    ScaleN --> FinalConv["Conv2D<br/>3×3, nclass"]
    FinalConv --> GlobalAvg["Global Average Pool"]
    GlobalAvg --> Output["Logits<br/>nclass"]
```

The network progressively increases filter counts using bit-shift operations (`filters << scale`) and applies average pooling with stride 2 at each scale. The final layer is a convolutional classifier followed by global average pooling.

**Sources:** [libml/models.py:62-75]()

## ResNet Architecture

The `ResNet` class implements a residual network with leaky ReLU activations and batch normalization. It includes proper residual connections and handles dimension mismatches through 1×1 convolutions.

### ResNet Residual Block

```mermaid
graph TD
    Input["Input x0"] --> BN1["BatchNorm + LeakyReLU"]
    BN1 --> Conv1["Conv2D 3×3<br/>stride=1 or 2"] 
    Conv1 --> BN2["BatchNorm + LeakyReLU"]
    BN2 --> Conv2["Conv2D 3×3<br/>stride=1"]
    
    Input --> Shortcut{"Dimension<br/>Match?"}
    Shortcut -->|Yes| Add["x0 + x"]
    Shortcut -->|No| Projection["Conv2D 1×1<br/>stride=1 or 2"]
    Projection --> Add
    Conv2 --> Add
    Add --> Output["Residual Output"]
```

The ResNet implementation includes:
- Input normalization using dataset mean and standard deviation
- Custom weight initialization with `tf.random_normal_initializer(stddev=tf.rsqrt(0.5 * k * k * f))`
- Residual blocks with pre-activation (BatchNorm + ReLU before convolution)
- Dimension matching through 1×1 convolutions when needed

**Sources:** [libml/models.py:78-112]()

## ShakeNet Architecture

The `ShakeNet` class implements Shake-Shake regularization, a technique that randomly combines two residual branches during training. This provides regularization by introducing stochasticity in the forward pass.

### ShakeNet Shake-Shake Block

```mermaid
graph TD
    Input["Input x0"] --> Branch1["Branch 1<br/>ReLU + Conv + BN + ReLU + Conv + BN"]
    Input --> Branch2["Branch 2<br/>ReLU + Conv + BN + ReLU + Conv + BN"]
    
    Branch1 --> ShakeShake["layers.shakeshake()<br/>Random Linear Combination"]
    Branch2 --> ShakeShake
    
    Input --> SkipConnection{"Skip Connection<br/>Processing"}
    SkipConnection -->|stride=2| Downsample["Interleaved Downsampling<br/>+ Conv1×1 + BN"]
    SkipConnection -->|filters mismatch| Project["Conv1×1 + BN"]
    SkipConnection -->|no change| Direct["Direct Connection"]
    
    Downsample --> Add["x0 + shake_output"]
    Project --> Add
    Direct --> Add
    ShakeShake --> Add
    Add --> Output["Block Output"]
```

Key features of the ShakeNet implementation:
- Two identical branches per residual block
- `layers.shakeshake()` function combines branches with random weights during training
- Specialized downsampling that interleaves pixels for stride-2 operations
- No bias in convolutional layers (`use_bias=False`)

**Sources:** [libml/models.py:115-157]()

## MultiModel Dispatcher

The `MultiModel` class serves as the central dispatcher that provides access to all four architectures through a unified interface. It inherits from all architecture classes and routes method calls based on the `arch` parameter.

### MultiModel Class Structure

```mermaid
graph TD
    MultiModel["MultiModel<br/>Unified Interface"] --> Constants["Model Constants<br/>MODEL_CNN13, MODEL_CONVNET<br/>MODEL_RESNET, MODEL_SHAKE"]
    
    MultiModel --> AugmentMethod["augment()<br/>Label Smoothing"]
    MultiModel --> ClassifierMethod["classifier()<br/>Architecture Routing"]
    
    ClassifierMethod --> RouteCheck{"arch parameter"}
    RouteCheck -->|"cnn13"| CNN13Call["CNN13.classifier()"]
    RouteCheck -->|"convnet"| ConvNetCall["ConvNet.classifier()"]  
    RouteCheck -->|"resnet"| ResNetCall["ResNet.classifier()"]
    RouteCheck -->|"shake"| ShakeCall["ShakeNet.classifier()"]
    RouteCheck -->|"invalid"| ValueError["ValueError Exception"]
```

The `MultiModel` class provides:
- Model constants for architecture selection (`MODEL_CNN13`, `MODEL_CONVNET`, etc.)
- An `augment()` method that applies label smoothing
- A `classifier()` method that dispatches to the appropriate architecture implementation
- Input validation with descriptive error messages

**Sources:** [libml/models.py:160-178]()

## Integration with Training Framework

All architectures inherit from `ClassifySemi` and implement the required `classifier()` method signature. This ensures compatibility with the semi-supervised learning algorithms in the framework.

### Common Interface Contract

```mermaid
graph TD
    ClassifySemi["ClassifySemi<br/>Base Training Class"] --> RequiredMethods["Required Methods<br/>classifier(x, **kwargs)"]
    
    subgraph "Architecture Implementations"
        CNN13Impl["CNN13.classifier()"]
        ConvNetImpl["ConvNet.classifier()"]
        ResNetImpl["ResNet.classifier()"]
        ShakeNetImpl["ShakeNet.classifier()"]
    end
    
    RequiredMethods --> CNN13Impl
    RequiredMethods --> ConvNetImpl  
    RequiredMethods --> ResNetImpl
    RequiredMethods --> ShakeNetImpl
    
    subgraph "Common Parameters"
        Params["x: input tensor<br/>scales: network depth<br/>filters: base filter count<br/>training: training mode<br/>getter: variable getter<br/>**kwargs: additional args"]
    end
    
    CNN13Impl --> Params
    ConvNetImpl --> Params
    ResNetImpl --> Params
    ShakeNetImpl --> Params
```

Each architecture implementation:
- Accepts standardized parameters (`x`, `scales`, `filters`, `training`, `getter`)
- Returns logits tensor with shape `[batch_size, nclass]`
- Uses `tf.variable_scope('classify', reuse=tf.AUTO_REUSE)` for variable management
- Supports custom variable getters for techniques like exponential moving averages

**Sources:** [libml/models.py:30](), [libml/models.py:63](), [libml/models.py:79](), [libml/models.py:116]()

---

# Page: Training Framework

# Training Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/train.py](libml/train.py)

</details>



The Training Framework provides the core infrastructure for training and evaluating machine learning models in the MixMatch repository. This system handles training loop management, checkpoint saving and loading, model evaluation, and experiment configuration. The framework is built around two primary base classes: `Model` and `ClassifySemi`, which provide reusable training infrastructure for all semi-supervised learning algorithms.

For information about the specific semi-supervised algorithms that build upon this framework, see [Semi-Supervised Learning Algorithms](#4). For details about the model architectures used with this training framework, see [Model Architectures](#3.2).

## Base Model Class

The `Model` class serves as the foundational base class for all training implementations in the repository. It provides essential functionality for experiment management, directory structure, parameter handling, and model lifecycle management.

### Core Model Infrastructure

```mermaid
classDiagram
    class Model {
        +str train_dir
        +EasyDict params
        +DataSet dataset
        +Session session
        +EasyDict tmp
        +Tensor step
        +EasyDict ops
        +__init__(train_dir, dataset, **kwargs)
        +experiment_name(**kwargs) str
        +eval_mode(ckpt) Model
        +save_args(**extra_params)
        +load(train_dir) Model
        +model(**kwargs) EasyDict*
        +add_summaries(**kwargs)*
    }
    
    class ClassifySemi {
        +int nclass
        +__init__(train_dir, dataset, nclass, **kwargs)
        +train_step(train_session, data_labeled, data_unlabeled)
        +train(train_nimg, report_nimg)
        +tune(train_nimg)
        +eval_checkpoint(ckpt)
        +cache_eval()
        +eval_stats(batch, feed_extra, classify_op) ndarray
        +add_summaries(feed_extra, **kwargs)
    }
    
    Model <|-- ClassifySemi
    Model --> "uses" EasyDict
    Model --> "manages" tf_Session
    Model --> "contains" DataSet
```

The `Model` class establishes the directory structure and manages core training state through several key properties:

- **train_dir**: Main experiment directory containing all outputs
- **checkpoint_dir**: TensorFlow checkpoint storage location  
- **arg_dir**: JSON parameter file storage location
- **params**: EasyDict containing all model hyperparameters
- **session**: TensorFlow session for model execution
- **step**: Global training step counter
- **ops**: EasyDict containing all TensorFlow operations

Sources: [libml/train.py:40-124]()

### Directory Structure and Persistence

The training framework automatically creates and manages a structured directory layout for each experiment:

```mermaid
graph TD
    A["train_dir"] --> B["tf/"]
    A --> C["args/"]
    B --> D["checkpoint files"]
    B --> E["summaries"]
    C --> F["args.json"]
    
    G["Model.experiment_name()"] --> A
    H["save_args()"] --> F
    I["save_checkpoint_steps"] --> D
    J["add_summaries()"] --> E
```

The experiment name is automatically generated from the class name and all hyperparameters, ensuring reproducible experiment identification. The `save_args` method persists all model parameters to JSON for later reconstruction via the `load` class method.

Sources: [libml/train.py:71-101]()

## ClassifySemi Specialization

The `ClassifySemi` class extends `Model` specifically for semi-supervised classification tasks. It implements the training loop, evaluation pipeline, and specialized handling of labeled and unlabeled data.

### Training Loop Architecture

```mermaid
flowchart TD
    A["ClassifySemi.train()"] --> B["Setup Data Iterators"]
    B --> C["train_labeled.batch(batch)"]
    B --> D["train_unlabeled.batch(batch)"]
    
    C --> E["MonitoredTrainingSession"]
    D --> E
    E --> F["Training Loop"]
    
    F --> G["train_step()"]
    G --> H["session.run([train_op, update_step])"]
    H --> I["Feed labeled + unlabeled batches"]
    
    I --> J["Update global step"]
    J --> K["Progress reporting"]
    K --> L["Checkpoint saving"]
    
    L --> M{"step < train_nimg?"}
    M -->|Yes| G
    M -->|No| N["Training Complete"]
    
    O["FLAGS.save_kimg"] --> L
    P["FLAGS.report_kimg"] --> K
```

The training loop operates on paired labeled and unlabeled data streams, feeding both to the model's training operations. The `train_step` method handles the core training logic by running the model's `train_op` and `update_step` operations with the current batch data.

Sources: [libml/train.py:133-174]()

### Data Pipeline Integration

The training framework integrates closely with the data pipeline system to handle semi-supervised data streams:

```mermaid
graph LR
    A["dataset.train_labeled"] --> B["batch(FLAGS.batch)"]
    C["dataset.train_unlabeled"] --> D["batch(FLAGS.batch)"]
    
    B --> E["prefetch(16)"]
    D --> F["prefetch(16)"]
    
    E --> G["one_shot_iterator"]
    F --> H["one_shot_iterator"]
    
    G --> I["train_step()"]
    H --> I
    
    I --> J["ops.x = labeled_images"]
    I --> K["ops.y = unlabeled_images"]  
    I --> L["ops.label = labels"]
    
    J --> M["session.run([train_op, update_step])"]
    K --> M
    L --> M
```

The framework uses TensorFlow's dataset API with prefetching for efficient data loading and automatically handles the feed dictionary construction for labeled and unlabeled data.

Sources: [libml/train.py:145-148]()

## Checkpoint and Model Management

The training framework provides comprehensive checkpoint management through TensorFlow's `MonitoredTrainingSession` and custom persistence utilities.

### Checkpoint Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `FLAGS.save_kimg` | 64 | Save checkpoint every 64K samples |
| `FLAGS.keep_ckpt` | 50 | Maximum checkpoints to retain |
| `FLAGS.eval_ckpt` | '' | Specific checkpoint for evaluation |

The checkpoint system uses `tf.train.Saver` with step number padding and automatic cleanup of old checkpoints. The `eval_mode` method enables loading specific checkpoints for evaluation or inference.

```mermaid
sequenceDiagram
    participant T as "Training Loop"
    participant S as "tf.train.Saver"
    participant F as "File System"
    participant E as "Evaluator"
    
    T->>S: save_checkpoint_steps
    S->>F: Write checkpoint files
    Note over F: checkpoint_dir/model.ckpt-{step}
    
    E->>+S: restore(session, ckpt_path)
    S->>F: Read checkpoint files
    S->>-E: Model weights restored
    
    T->>S: max_to_keep=FLAGS.keep_ckpt
    S->>F: Cleanup old checkpoints
```

Sources: [libml/train.py:149-151](), [libml/train.py:107-117]()

## Evaluation System

The evaluation system provides comprehensive model assessment through caching, multiple evaluation modes, and detailed accuracy reporting.

### Evaluation Pipeline

```mermaid
flowchart TD
    A["eval_checkpoint()"] --> B["eval_mode()"]
    B --> C["cache_eval()"]
    C --> D["collect_samples()"]
    
    D --> E["dataset.test"]
    D --> F["dataset.valid"] 
    D --> G["dataset.eval_labeled"]
    
    E --> H["Cache test data"]
    F --> I["Cache valid data"]
    G --> J["Cache labeled data"]
    
    H --> K["eval_stats(classify_raw)"]
    I --> K
    J --> K
    
    K --> L["eval_stats(classify_op)"]
    L --> M["tune(16384)"]
    M --> N["eval_stats(classify_raw) - tuned"]
    N --> O["eval_stats(classify_op) - tuned"]
    
    O --> P["Print Results Table"]
```

The evaluation system provides four different assessment modes:
- **raw**: Direct model predictions without EMA
- **ema**: Exponential moving average predictions  
- **tuned_raw**: Raw predictions after tuning step
- **tuned_ema**: EMA predictions after tuning step

Sources: [libml/train.py:188-201]()

### Evaluation Caching and Statistics

The `cache_eval` method pre-computes and stores all evaluation datasets in memory for efficient repeated evaluation. The `eval_stats` method computes accuracy across train/validation/test splits:

```mermaid
graph LR
    A["cache_eval()"] --> B["collect_samples()"]
    B --> C["batch(1).prefetch(16)"]
    C --> D["make_one_shot_iterator()"]
    
    D --> E["session.run() loop"]
    E --> F["Accumulate images"]
    E --> G["Accumulate labels"]
    
    F --> H["np.concatenate()"]
    G --> I["np.concatenate()"]
    
    H --> J["tmp.cache.test"]
    H --> K["tmp.cache.valid"] 
    H --> L["tmp.cache.train_labeled"]
    
    I --> J
    I --> K
    I --> L
    
    J --> M["eval_stats()"]
    K --> M
    L --> M
    
    M --> N["Batch prediction loop"]
    N --> O["predicted.argmax(1) == labels"]
    O --> P["Accuracy percentage"]
```

Sources: [libml/train.py:202-247]()

## Configuration Management

The training framework uses `absl.flags` for command-line configuration management with comprehensive hyperparameter control.

### Training Configuration Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `train_dir` | string | './experiments' | Root directory for training outputs |
| `lr` | float | 0.0001 | Learning rate |
| `batch` | integer | 64 | Batch size |
| `train_kimg` | integer | 16384 | Training duration in kibi-samples |
| `report_kimg` | integer | 64 | Reporting interval in kibi-samples |
| `save_kimg` | integer | 64 | Checkpoint save interval |
| `keep_ckpt` | integer | 50 | Number of checkpoints to retain |
| `eval_ckpt` | string | '' | Specific checkpoint for evaluation |

The configuration system automatically generates experiment names from all parameters and saves complete parameter sets to JSON files for reproducibility.

Sources: [libml/train.py:28-37](), [libml/train.py:91-105]()

### Summary and Monitoring Integration

The framework integrates with TensorFlow's summary system for training monitoring:

```mermaid
graph TD
    A["add_summaries()"] --> B["tf.py_func(gen_stats)"]
    B --> C["eval_stats()"]
    C --> D["tf.summary.scalar('accuracy/train_labeled')"]
    C --> E["tf.summary.scalar('accuracy/valid')"]
    C --> F["tf.summary.scalar('accuracy')"]
    
    G["MonitoredTrainingSession"] --> H["save_summaries_steps"]
    H --> I["TensorBoard logs"]
    
    D --> I
    E --> I
    F --> I
```

The summary system automatically logs training accuracy across all evaluation splits and integrates with TensorBoard for visualization.

Sources: [libml/train.py:249-259]()

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libml/layers.py](libml/layers.py)
- [libml/utils.py](libml/utils.py)

</details>



This document covers the supporting utility components that provide low-level infrastructure for the MixMatch framework. These utilities handle TensorFlow session management, GPU coordination, custom loss functions, data processing operations, and multi-GPU training support.

For information about the core training framework that uses these utilities, see [Training Framework](#3.3). For details about the neural network architectures, see [Model Architectures](#3.2).

## TensorFlow Session Management & GPU Utilities

The framework provides comprehensive utilities for managing TensorFlow sessions and GPU resources through the `libml/utils.py` module. These utilities automatically detect available GPUs, configure session settings, and provide device placement strategies.

### GPU Detection and Configuration

The `get_available_gpus()` function automatically detects available GPU devices and caches the results for efficient reuse. The `get_config()` function creates TensorFlow session configurations optimized for multi-GPU training:

```mermaid
graph TD
    A["setup_tf()"] --> B["Configure TF Logging"]
    C["get_available_gpus()"] --> D["Device Detection"]
    D --> E["Cache GPU List"]
    F["get_config()"] --> G["ConfigProto Setup"]
    G --> H["Multi-GPU Settings"]
    G --> I["Memory Growth"]
    G --> J["Device Placement"]
    K["gpu(x)"] --> L["Device Selection"]
    L --> M["Round-Robin Assignment"]
```

The `gpu()` function provides round-robin GPU assignment using the formula `'/gpu:%d' % (x % max(1, len(get_available_gpus())))`, enabling automatic load balancing across available devices.

**Sources:** [libml/utils.py:30-37](), [libml/utils.py:40-43](), [libml/utils.py:124-135]()

## Custom Loss Functions & Regularization

The `libml/layers.py` module implements specialized loss functions and regularization techniques used throughout the semi-supervised learning algorithms.

### Entropy-Based Regularization

The framework provides entropy calculation and penalty functions for consistency regularization:

- `entropy_from_logits()` - Computes per-sample entropy from classifier logits
- `entropy_penalty()` - Applies entropy penalty with optional masking
- `kl_divergence_from_logits()` - Calculates KL divergence between probability distributions

### Consistency Loss Functions

Several loss functions support consistency regularization between model predictions:

```mermaid
graph LR
    A["Classifier Logits"] --> B["entropy_from_logits()"]
    A --> C["kl_divergence_from_logits()"]
    A --> D["mse_from_logits()"]
    B --> E["Entropy Penalty"]
    C --> F["KL Consistency Loss"]
    D --> G["MSE Consistency Loss"]
    H["Categorical Distribution"] --> C
    I["Softmax Predictions"] --> D
```

The `mse_from_logits()` function computes mean squared error between softmax predictions, while `kl_divergence_from_logits()` calculates KL divergence between categorical distributions parameterized by logits.

**Sources:** [libml/layers.py:26-38](), [libml/layers.py:41-56](), [libml/layers.py:59-71](), [libml/layers.py:74-86]()

## Data Processing & Augmentation Utilities

### Interleaving Operations

The framework provides specialized interleaving operations for batch processing:

```mermaid
graph TD
    A["Batch Data"] --> B["interleave_offsets(batch, nu)"]
    B --> C["Calculate Group Sizes"]
    C --> D["Generate Offsets"]
    D --> E["interleave(xy, batch)"]
    E --> F["Reorder Data Groups"]
    F --> G["Concatenate Results"]
```

The `interleave_offsets()` function calculates optimal group sizes for distributing batch elements, while `interleave()` performs the actual data reordering operation.

### MixUp Data Augmentation

The `MixMode` class implements sophisticated mixing strategies for data augmentation:

| Mode | Description | Labeled Mixing | Unlabeled Mixing |
|------|-------------|----------------|------------------|
| `xx.yy` | Independent mixing | ✓ | ✓ |
| `xxy.yxy` | Cross-domain mixing | ✓ with unlabeled | ✓ with labeled |
| `xx.yxy` | Partial cross-mixing | ✓ independent | ✓ with labeled |
| `xx.yx` | Asymmetric mixing | ✓ independent | ✓ with labeled only |

The `augment_pair()` method implements the core MixUp operation using Beta distribution sampling and index shuffling for combining examples.

**Sources:** [libml/layers.py:89-106](), [libml/layers.py:154-229]()

## Multi-GPU Training Support

The framework provides comprehensive multi-GPU training utilities that automatically parallelize operations across available devices.

### Parallel Execution Patterns

Three core patterns support different parallelization needs:

```mermaid
graph TD
    A["Multi-GPU Input"] --> B["Split Tensors"]
    B --> C["para_list()"]
    B --> D["para_mean()"]
    B --> E["para_cat()"]
    
    C --> F["List of Results"]
    D --> G["Averaged Results"]
    E --> H["Concatenated Results"]
    
    I["Tower Gradients"] --> J["average_gradients()"]
    J --> K["Synchronized Gradients"]
    
    subgraph "GPU Towers"
        L["GPU 0"]
        M["GPU 1"]
        N["GPU N"]
    end
    
    B --> L
    B --> M
    B --> N
```

- `para_list()` - Returns separate results from each GPU
- `para_mean()` - Averages results across GPUs
- `para_cat()` - Concatenates results along batch dimension

### Gradient Synchronization

The `average_gradients()` function implements gradient averaging for data-parallel training, ensuring consistent parameter updates across all GPU towers.

**Sources:** [libml/utils.py:138-189](), [libml/utils.py:191-205]()

## Checkpoint & Variable Management

### Checkpoint Discovery

The framework provides robust checkpoint management that doesn't rely on TensorFlow's checkpoint files:

```mermaid
graph LR
    A["Checkpoint Directory"] --> B["find_latest_checkpoint()"]
    B --> C["Glob Pattern Matching"]
    C --> D["Extract Step Numbers"]
    D --> E["Select Latest Step"]
    E --> F["Return Checkpoint Path"]
    
    G["get_latest_global_step()"] --> H["NewCheckpointReader"]
    H --> I["Extract Global Step"]
    
    J["get_latest_global_step_in_subdir()"] --> K["Scan Subdirectories"]
    K --> L["Max Step Across Dirs"]
```

The `find_latest_checkpoint()` function uses regex pattern matching to identify the most recent checkpoint by step number, making it more reliable than TensorFlow's built-in checkpoint discovery.

### Exponential Moving Average Support

The `getter_ema()` function provides custom variable getter support for exponential moving averages, enabling the retrieval of EMA variables during inference.

**Sources:** [libml/utils.py:56-83](), [libml/utils.py:86-99](), [libml/utils.py:102-117](), [libml/utils.py:120-121]()

## Distribution Tracking Components

### Moving Average Distribution Tracking

The framework includes specialized classes for tracking label distributions:

```mermaid
graph TD
    A["PMovingAverage"] --> B["Buffer Management"]
    B --> C["Fixed-Size History"]
    C --> D["Average Calculation"]
    
    E["PData"] --> F["Dataset Distribution"]
    F --> G["Exponential Decay Update"]
    F --> H["Constant Distribution"]
    
    I["DataSet"] --> J["p_unlabeled / p_labeled"]
    J --> E
    
    K["renorm()"] --> L["Probability Normalization"]
```

- `PMovingAverage` - Maintains a fixed-size buffer of label distributions with moving average computation
- `PData` - Tracks dataset label distributions with optional exponential decay updates
- `shakeshake()` - Implements ShakeNet's stochastic mixing during training vs. deterministic averaging during inference

**Sources:** [libml/layers.py:109-110](), [libml/layers.py:113-119](), [libml/layers.py:122-152]()

---

# Page: Semi-Supervised Learning Algorithms

# Semi-Supervised Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ict.py](ict.py)
- [mean_teacher.py](mean_teacher.py)
- [mixmatch.py](mixmatch.py)

</details>



This document provides an overview of the semi-supervised learning algorithms implemented in the MixMatch repository. These algorithms leverage both labeled and unlabeled data to improve classification performance when labeled data is scarce.

The repository implements four main semi-supervised learning approaches: MixMatch, Mean Teacher, Interpolation Consistency Training (ICT), and Pi Model. Each algorithm extends the base `MultiModel` class from the core framework and follows similar architectural patterns while implementing different consistency regularization strategies.

For information about the core training framework shared by these algorithms, see [Core Framework](#3). For details about the data pipeline used by these algorithms, see [Data Pipeline](#3.1). For baseline supervised learning implementations, see [Fully Supervised Baselines](#5).

## Algorithm Architecture Overview

All semi-supervised learning algorithms in this repository follow a common architectural pattern based on consistency regularization and teacher-student models.

```mermaid
graph TD
    subgraph "Semi-Supervised Algorithm Pattern"
        A["`Input Data
        (x_in, y_in, l_in)`"] --> B["`Data Processing
        & Augmentation`"]
        B --> C["`Label Guessing/
        Teacher Predictions`"]
        C --> D["`Student Model
        Training`"]
        D --> E["`Consistency Loss
        Calculation`"]
        E --> F["`Combined Loss
        (Supervised + Consistency)`"]
        F --> G["`EMA Updates
        & Optimization`"]
    end
    
    subgraph "Shared Components"
        H["`models.MultiModel
        Base Class`"]
        I["`libml.data_pair.DATASETS
        Data Loading`"]
        J["`utils.model_vars()
        Parameter Management`"]
        K["`tf.train.ExponentialMovingAverage
        EMA Implementation`"]
    end
    
    A --> I
    D --> H
    G --> J
    G --> K
    
    subgraph "Algorithm Implementations"
        L["MixMatch"]
        M["MeanTeacher"] 
        N["ICT"]
        O["Pi Model"]
    end
    
    H --> L
    H --> M
    H --> N
    H --> O
```

**Sources:** [mixmatch.py:35-107](), [mean_teacher.py:33-80](), [ict.py:32-85]()

## Common Implementation Patterns

All algorithms share several key implementation patterns that provide consistency across the framework:

### Input Structure
Each algorithm uses standardized input placeholders:
- `x_in`: Labeled training data of shape `[batch_size] + [height, width, channels]`
- `y_in`: Unlabeled data with multiple augmentations of shape `[batch_size, nu] + [height, width, channels]`
- `l_in`: Integer labels for the labeled data of shape `[batch_size]`

### Training Components
All algorithms implement these standard components:

| Component | Purpose | Implementation Pattern |
|-----------|---------|------------------------|
| **EMA Teacher** | Maintains exponential moving average of model parameters | `tf.train.ExponentialMovingAverage(decay=ema)` |
| **Consistency Loss** | Enforces agreement between teacher and student predictions | MSE or L2 distance between softmax outputs |
| **Warmup Schedule** | Gradually increases consistency loss weight during training | `tf.clip_by_value(step / warmup_pos, 0, 1)` |
| **Weight Decay** | L2 regularization on model parameters | Applied to kernel weights in post-ops |
| **Batch Norm Updates** | Separate tuning operation for batch normalization | `tune_op` for fine-tuning scenarios |

**Sources:** [mixmatch.py:88-96](), [mean_teacher.py:49-69](), [ict.py:53-74]()

## Algorithm Comparison

The following table summarizes the key differences between the implemented algorithms:

| Algorithm | Consistency Method | Data Augmentation | Teacher Model | Key Innovation |
|-----------|-------------------|-------------------|---------------|----------------|
| **MixMatch** | Label guessing + MixUp | MixUp interpolation | Current model | Combines multiple techniques |
| **Mean Teacher** | Teacher-student consistency | Standard augmentation | EMA of student | Exponential moving average teacher |
| **ICT** | Interpolation consistency | MixUp + standard | EMA of student | Interpolation in hidden space |
| **Pi Model** | Temporal ensembling | Stochastic augmentation | Previous predictions | Prediction consistency over time |

**Sources:** [mixmatch.py:40-50](), [mean_teacher.py:52-56](), [ict.py:56-61]()

## Core Algorithm Components

### Label Guessing and Pseudo-Labeling

```mermaid
graph LR
    subgraph "Label Guessing Process"
        A["`Unlabeled Data
        y_in`"] --> B["`Multiple Augmentations
        tf.split(y, nu)`"]
        B --> C["`Model Predictions
        classifier(yi)`"]
        C --> D["`Average Predictions
        tf.reduce_mean(p_model_y)`"]
        D --> E["`Temperature Sharpening
        tf.pow(p_model_y, 1/T)`"]
        E --> F["`Pseudo Labels
        p_target`"]
    end
    
    subgraph "Implementation Details"
        G["`guess_label() method
        (MixMatch only)`"]
        H["`EMA teacher predictions
        (Mean Teacher, ICT)`"]
        I["`Direct model predictions
        (Pi Model)`"]
    end
    
    F --> G
    F --> H  
    F --> I
```

**Sources:** [mixmatch.py:40-50](), [mean_teacher.py:52-57](), [ict.py:56-58]()

### Consistency Regularization Framework

The consistency regularization mechanism varies across algorithms but follows a common pattern:

1. **Teacher Prediction Generation**: Each algorithm generates teacher predictions through different methods
2. **Student Prediction**: Student model processes augmented versions of the same data
3. **Consistency Loss**: Measures disagreement between teacher and student predictions
4. **Loss Combination**: Supervised loss (cross-entropy) combined with consistency loss

```mermaid
graph TD
    subgraph "Consistency Loss Calculation"
        A["`Teacher Predictions
        (Various Methods)`"] --> C["`MSE/L2 Distance
        tf.reduce_mean((teacher - student)²)`"]
        B["`Student Predictions
        classifier(augmented_data)`"] --> C
        C --> D["`Weighted Consistency Loss
        consistency_weight * loss_consistency`"]
        D --> E["`Combined Loss
        loss_xe + warmup * loss_consistency`"]
    end
    
    subgraph "Teacher Methods"
        F["`EMA Parameters
        (Mean Teacher, ICT)`"]
        G["`Label Guessing
        (MixMatch)`"] 
        H["`Temporal Averaging
        (Pi Model)`"]
    end
    
    F --> A
    G --> A
    H --> A
```

**Sources:** [mixmatch.py:81-94](), [mean_teacher.py:55-66](), [ict.py:58-71]()

## Training Loop Integration

All algorithms integrate with the core training framework through the `MultiModel` base class and implement the standard training interface:

### Model Instantiation Pattern
```python
# Common pattern across all algorithms
model = AlgorithmClass(
    train_dir_path,
    dataset,
    lr=learning_rate,
    wd=weight_decay,
    arch=architecture,
    batch=batch_size,
    nclass=num_classes,
    ema=ema_decay,
    # Algorithm-specific parameters
    **algorithm_kwargs
)
model.train(train_steps, report_interval)
```

### Return Interface
Each algorithm's `model()` method returns an `EasyDict` with standardized operations:
- `train_op`: Main training operation
- `tune_op`: Batch normalization tuning operation  
- `classify_op`: Classification with EMA parameters
- `classify_raw`: Classification without EMA (for debugging)
- Input placeholders: `x`, `y`, `label`

**Sources:** [mixmatch.py:104-107](), [mean_teacher.py:77-80](), [ict.py:82-85]()

---

# Page: MixMatch

# MixMatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mixmatch.py](mixmatch.py)

</details>



This document covers the MixMatch semi-supervised learning algorithm implementation, which is the flagship algorithm of this repository. MixMatch combines consistency regularization, entropy minimization, and traditional regularization techniques using MixUp augmentation to achieve state-of-the-art performance on semi-supervised learning benchmarks.

For information about the underlying training framework, see [Training Framework](#3.3). For details about data pipeline and augmentation systems, see [Data Pipeline](#3.1). For other semi-supervised algorithms implemented in this repository, see [Semi-Supervised Learning Algorithms](#4).

## Algorithm Overview

MixMatch implements a semi-supervised learning approach that leverages both labeled and unlabeled data through three key mechanisms:

1. **Label Guessing**: Generates pseudo-labels for unlabeled data using multiple augmentations and model predictions
2. **Consistency Regularization**: Enforces consistent predictions across different augmentations of the same unlabeled sample  
3. **MixUp Integration**: Applies MixUp augmentation to both labeled and pseudo-labeled data simultaneously

The algorithm processes batches containing both labeled samples `(x, labels)` and unlabeled samples `y`, producing mixed training examples that combine both data types.

**MixMatch Algorithm Flow**
```mermaid
flowchart TD
    A["Labeled Data (x, labels)"] --> E["MixMode.augment()"]
    B["Unlabeled Data (y)"] --> C["guess_label()"]
    C --> D["Pseudo-labels (ly)"]
    D --> E
    E --> F["Mixed Examples (xy, labels_xy)"]
    F --> G["classifier()"]
    G --> H["Loss Computation"]
    H --> I["Cross-entropy Loss (loss_xe)"]
    H --> J["L2 Consistency Loss (loss_l2u)"]
    I --> K["Combined Loss"]
    J --> K
    K --> L["AdamOptimizer"]
    L --> M["Parameter Updates + EMA"]
    
    style C fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [mixmatch.py:14-19](), [mixmatch.py:52-108]()

## Core Components

### MixMatch Class

The `MixMatch` class inherits from `models.MultiModel` and implements the core algorithm logic. The class overrides key methods to implement the MixMatch-specific behavior:

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `guess_label()` | Generate pseudo-labels for unlabeled data | `T=0.5` (temperature for sharpening) |
| `model()` | Main training model setup | `beta`, `w_match`, `nu=2`, `mixmode='xxy.yxy'` |
| `augment()` | Intentionally disabled (raises assertion) | Not used in MixMatch |

Sources: [mixmatch.py:35-108]()

### Label Guessing Process

The `guess_label()` method implements pseudo-label generation through model prediction averaging and temperature sharpening:

**Label Guessing Data Flow**
```mermaid
flowchart LR
    A["Unlabeled Samples y"] --> B["tf.split(y, nu)"]
    B --> C["Multiple Augmentations [y1, y2, ...]"]
    C --> D["classifier(yi, training=True)"]
    D --> E["logits_y"]
    E --> F["tf.nn.softmax(logits_y)"]
    F --> G["tf.reduce_mean() - Average Predictions"]
    G --> H["tf.pow(p_model_y, 1/T) - Temperature Sharpening"]
    H --> I["Normalized p_target"]
    
    style D fill:#f9f9f9
    style H fill:#f9f9f9
```

The process involves:
1. **Multiple Predictions**: Generate `nu` augmentations and get predictions for each [mixmatch.py:42-43]()
2. **Averaging**: Compute mean prediction across augmentations [mixmatch.py:45-46]()
3. **Sharpening**: Apply temperature sharpening with `T=0.5` [mixmatch.py:48-49]()
4. **Normalization**: Normalize to create valid probability distribution [mixmatch.py:49]()

Sources: [mixmatch.py:40-50]()

### MixUp Integration

MixMatch uses the `MixMode` class from `libml.layers` to perform augmentation on both labeled and unlabeled data simultaneously:

**MixUp Process Architecture**
```mermaid
flowchart TB
    subgraph "Input Preparation"
        A["x_in (labeled)"] --> D["lx = tf.one_hot(l_in, nclass)"]
        B["y_in (unlabeled)"] --> C["guess_label()"]
        C --> E["ly = tf.stop_gradient(p_target)"]
    end
    
    subgraph "MixMode Augmentation"
        D --> F["MixMode(mixmode='xxy.yxy')"]
        E --> F
        F --> G["augment([x_in] + y_splits, [lx] + [ly]*nu, [beta, beta])"]
    end
    
    subgraph "Output Processing"
        G --> H["xy (mixed samples)"]
        G --> I["labels_xy (mixed labels)"]
        H --> J["x, y = xy[0], xy[1:]"]
        I --> K["labels_x, labels_y"]
    end
    
    style F fill:#f9f9f9
    style G fill:#f9f9f9
```

Key aspects:
- **Mix Mode**: Uses `'xxy.yxy'` pattern for mixing labeled and unlabeled data [mixmatch.py:59](), [mixmatch.py:66]()
- **Beta Distribution**: Controlled by `beta` parameter for mix ratio [mixmatch.py:66]()
- **Gradient Stopping**: Pseudo-labels are detached from gradients using `tf.stop_gradient()` [mixmatch.py:64]()

Sources: [mixmatch.py:52-69]()

## Training Process

### Loss Computation

MixMatch combines two loss components with different weighting:

| Loss Component | Formula | Purpose |
|----------------|---------|---------|
| Cross-entropy (`loss_xe`) | `tf.nn.softmax_cross_entropy_with_logits_v2(labels_x, logits_x)` | Supervised learning on labeled data |
| L2 Consistency (`loss_l2u`) | `tf.square(labels_y - tf.nn.softmax(logits_y))` | Consistency regularization on unlabeled data |

The total loss is: `loss_xe + w_match * loss_l2u` where `w_match` includes warmup scheduling [mixmatch.py:94]().

**Loss Computation Flow**
```mermaid
flowchart LR
    A["Mixed Batches"] --> B["layers.interleave()"]
    B --> C["classifier() calls"]
    C --> D["logits_x, logits_y"]
    D --> E["Cross-entropy Loss"]
    D --> F["L2 Consistency Loss"]
    E --> G["Total Loss"]
    F --> H["w_match * loss_l2u"]
    H --> G
    G --> I["AdamOptimizer.minimize()"]
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
```

Sources: [mixmatch.py:71-84](), [mixmatch.py:94]()

### Training Configuration

The training process includes several key mechanisms:

**Warmup Scheduling**: The consistency loss weight ramps up over training:
```
w_match *= tf.clip_by_value(tf.cast(self.step, tf.float32) / (warmup_kimg << 10), 0, 1)
```

**Exponential Moving Average (EMA)**: Model parameters are tracked with EMA for inference:
- Decay rate controlled by `ema` parameter (default 0.999) [mixmatch.py:88-90]()
- Applied to all model variables via `utils.model_vars()` [mixmatch.py:89]()

**Weight Decay**: L2 regularization applied to kernel parameters [mixmatch.py:92]()

Sources: [mixmatch.py:58](), [mixmatch.py:88-92]()

## Configuration and Parameters

### Key Hyperparameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `beta` | 0.5 | Beta distribution parameter for MixUp |
| `w_match` | 100 | Weight for consistency loss |
| `ema` | 0.999 | EMA decay rate |
| `nu` | 2 | Number of augmentations for unlabeled data |
| `mixmode` | 'xxy.yxy' | Pattern for MixUp augmentation |
| `warmup_kimg` | 1024 | Warmup period in thousands of images |

Sources: [mixmatch.py:136-139](), [mixmatch.py:52]()

### Model Instantiation

The main function creates a `MixMatch` instance with dataset-specific configuration:

```python
model = MixMatch(
    os.path.join(FLAGS.train_dir, dataset.name),
    dataset,
    lr=FLAGS.lr, wd=FLAGS.wd, arch=FLAGS.arch,
    batch=FLAGS.batch, nclass=dataset.nclass,
    ema=FLAGS.ema, beta=FLAGS.beta, w_match=FLAGS.w_match,
    scales=FLAGS.scales or (log_width - 2),
    filters=FLAGS.filters, repeat=FLAGS.repeat)
```

Default dataset configuration uses CIFAR-10 with 250 labeled samples: `'cifar10.3@250-5000'` [mixmatch.py:143]().

Sources: [mixmatch.py:115-131](), [mixmatch.py:143-146]()

## Implementation Notes

### Design Constraints

- **Nu Parameter**: Currently hardcoded to `nu == 2` with assertion check [mixmatch.py:112]()
- **Augment Method**: The `augment()` method is intentionally disabled and raises an assertion [mixmatch.py:37-38]()
- **Batch Operations**: Uses `layers.interleave()` for efficient batch processing [mixmatch.py:71](), [mixmatch.py:77]()

### Integration Points

The MixMatch implementation integrates with:
- **Data Pipeline**: Uses `DATASETS` registry from `libml.data_pair` [mixmatch.py:28](), [mixmatch.py:113]()
- **Model Architectures**: Inherits from `models.MultiModel` [mixmatch.py:35]()
- **Training Framework**: Uses standard TensorFlow training operations and utilities

Sources: [mixmatch.py:27-29](), [mixmatch.py:35](), [mixmatch.py:110-132]()

---

# Page: Mean Teacher

# Mean Teacher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mean_teacher.py](mean_teacher.py)

</details>



## Purpose and Scope

This document covers the Mean Teacher semi-supervised learning algorithm implementation in the MixMatch repository. Mean Teacher uses exponential moving averages of model parameters to create a "teacher" network that provides consistent targets for training a "student" network. The algorithm combines supervised learning on labeled data with consistency regularization on unlabeled data.

For the core MixMatch algorithm, see [MixMatch](#4.1). For other semi-supervised approaches, see [Interpolation Consistency Training](#4.3) and [Pi Model](#4.4).

## Algorithm Overview

Mean Teacher implements the approach described in "Weight-averaged consistency targets improve semi-supervised deep learning results" (Tarvainen & Valpola, 2017). The key insight is that using exponential moving averages (EMA) of model parameters as a teacher network provides more stable and consistent targets than using the current model parameters directly.

### Core Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Student Network | Current model being trained | Standard classifier with current parameters |
| Teacher Network | EMA-based consistent target provider | Same architecture using EMA parameters |
| Consistency Loss | Measures agreement between teacher and student | Mean squared error between softmax outputs |
| Warmup Scheduling | Gradually introduces consistency loss | Linear warmup from 0 to full weight |

## Implementation Architecture

### Mean Teacher Algorithm Flow

```mermaid
flowchart TD
    A["Labeled Data (x_in, l_in)"] --> B["Student Network"]
    C["Unlabeled Data (y_in)"] --> D["y_1, y_2 Split"]
    D --> E["Teacher Network (EMA params)"]
    D --> F["Student Network"]
    
    B --> G["Supervised Loss (Cross-entropy)"]
    E --> H["Teacher Predictions (stop_gradient)"]
    F --> I["Student Predictions"]
    H --> J["Consistency Loss (MSE)"]
    I --> J
    
    G --> K["Combined Loss"]
    J --> L["Warmup Weight"]
    L --> K
    K --> M["Adam Optimizer"]
    M --> N["Parameter Updates"]
    N --> O["EMA Update"]
    O --> P["Updated Teacher Parameters"]
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style F fill:#f9f9f9
    style G fill:#e8f4fd
    style J fill:#e8f4fd
```

Sources: [mean_teacher.py:35-81]()

### MeanTeacher Class Structure

```mermaid
classDiagram
    class MultiModel {
        +dataset
        +nclass
        +classifier()
        +train()
    }
    
    class MeanTeacher {
        +model(lr, wd, ema, warmup_pos, consistency_weight)
        -x_in: tf.placeholder
        -y_in: tf.placeholder  
        -l_in: tf.placeholder
        -ema: ExponentialMovingAverage
        -loss_mt: consistency_loss
        -train_op: tf.Operation
        -classify_op: tf.Operation
    }
    
    class ExponentialMovingAverage {
        +decay: float
        +apply(variables)
        +average(variable)
    }
    
    MultiModel <|-- MeanTeacher
    MeanTeacher --> ExponentialMovingAverage : uses
    
    note for MeanTeacher "Implements teacher-student consistency\nwith EMA parameter averaging"
```

Sources: [mean_teacher.py:33-81]()

## Key Implementation Details

### Exponential Moving Average Management

The teacher network uses exponential moving averages of the student network parameters:

```python
ema = tf.train.ExponentialMovingAverage(decay=ema)
ema_op = ema.apply(utils.model_vars())
ema_getter = functools.partial(utils.getter_ema, ema)
```

The EMA decay rate is controlled by the `ema` parameter (default 0.999), creating stable teacher parameters that change slowly compared to the student parameters.

Sources: [mean_teacher.py:49-51]()

### Consistency Loss Computation

The consistency loss measures the disagreement between teacher and student predictions on unlabeled data:

```python
logits_teacher = tf.stop_gradient(logits_y)
logits_student = classifier(y_2, training=True)
loss_mt = tf.reduce_mean((tf.nn.softmax(logits_teacher) - tf.nn.softmax(logits_student)) ** 2, -1)
```

The teacher predictions are stopped from gradient flow using `tf.stop_gradient`, ensuring only the student network is updated based on the consistency loss.

Sources: [mean_teacher.py:53-56]()

### Warmup Scheduling

The consistency loss is gradually introduced using a warmup schedule:

```python
warmup = tf.clip_by_value(tf.to_float(self.step) / (warmup_pos * (FLAGS.train_kimg << 10)), 0, 1)
```

This prevents the consistency loss from overwhelming the supervised loss early in training when the teacher predictions are unreliable.

Sources: [mean_teacher.py:42](), [mean_teacher.py:66]()

## Training Process

### Data Flow and Processing

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["x_in: Labeled Images"] --> B["logits_x"]
        C["y_in: Paired Unlabeled Images"] --> D["y_1, y_2 Split"]
        E["l_in: Labels"] --> F["One-hot Encoding"]
    end
    
    subgraph "Network Evaluation"
        D --> G["Teacher (y_1, EMA params)"]
        D --> H["Student (y_2, current params)"]
        B --> I["Student (x_in, current params)"]
    end
    
    subgraph "Loss Computation"
        F --> J["Supervised Loss"]
        I --> J
        G --> K["Consistency Loss"]
        H --> K
    end
    
    subgraph "Training Updates"
        J --> L["Combined Loss"]
        K --> M["Warmup Weight"]
        M --> L
        L --> N["Adam Optimizer"]
        N --> O["EMA Update"]
    end
```

Sources: [mean_teacher.py:35-69]()

### Hyperparameter Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `consistency_weight` | 50.0 | Weight for consistency loss term |
| `warmup_pos` | 0.4 | Fraction of training for warmup |
| `wd` | 0.02 | Weight decay coefficient |
| `ema` | 0.999 | EMA decay rate for teacher |
| `lr` | 0.002 | Learning rate for Adam optimizer |
| `batch` | 64 | Batch size |

Sources: [mean_teacher.py:108-118]()

## Model Outputs

The `MeanTeacher.model()` method returns an `EasyDict` containing:

- `x`, `y`, `label`: Input placeholders for labeled data, unlabeled pairs, and labels
- `train_op`: Main training operation including both losses
- `tune_op`: Batch normalization tuning operation
- `classify_raw`: Raw student network predictions (for debugging)
- `classify_op`: Teacher network predictions using EMA parameters (for inference)

The teacher network predictions (`classify_op`) are used for final model evaluation, providing more stable and consistent results than the student network.

Sources: [mean_teacher.py:77-80]()

## Integration with Framework

Mean Teacher inherits from `models.MultiModel` and integrates with the standard training framework through:

- Dataset loading via `DATASETS` registry from `libml.data_pair`
- Model architecture configuration through `FLAGS.arch`
- Training loop management via the inherited `train()` method
- TensorFlow session setup through `utils.setup_tf()`

The implementation follows the same pattern as other semi-supervised algorithms in the repository, making it easy to compare and benchmark against MixMatch, ICT, and Pi Model approaches.

Sources: [mean_teacher.py:83-103]()

---

# Page: Interpolation Consistency Training (ICT)

# Interpolation Consistency Training (ICT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ict.py](ict.py)

</details>



This document covers the Interpolation Consistency Training (ICT) algorithm implementation, a semi-supervised learning method that applies consistency regularization through interpolation between unlabeled examples. ICT uses a teacher-student framework with exponential moving averages and MixUp-style interpolation to enforce prediction consistency.

For information about the core MixMatch algorithm, see [4.1](#4.1). For details about the Mean Teacher approach, see [4.2](#4.2).

## Algorithm Overview

ICT implements the semi-supervised learning approach described in "Interpolation Consistency Training for Semi-Supervised Learning" (arXiv:1903.03825). The algorithm combines supervised learning on labeled data with consistency regularization on interpolated unlabeled examples using a teacher-student model architecture.

### Core Concept

The ICT algorithm enforces consistency between teacher and student model predictions on interpolated unlabeled data. The teacher model uses exponentially moving averaged parameters, while the student model predicts on MixUp-interpolated inputs. The consistency loss encourages similar predictions between teacher and student models.

```mermaid
graph TD
    A["Labeled Data x_in"] --> B["Supervised Loss"]
    C["Unlabeled Pairs y_in"] --> D["Beta Distribution Mixing"]
    D --> E["Teacher Model (EMA)"]
    D --> F["Student Model (Current)"]
    E --> G["Teacher Labels (Softmax)"]
    F --> H["Student Predictions"]
    G --> I["Interpolated Teacher Labels"]
    H --> J["Consistency Loss (MSE)"]
    I --> J
    B --> K["Combined Loss"]
    J --> K
    K --> L["Adam Optimizer"]
    L --> M["Parameter Updates + EMA"]
```

**Sources:** [ict.py:32-86]()

## Implementation Architecture

The `ICT` class inherits from `models.MultiModel` and implements the core algorithm logic in its `model` method. The implementation follows the framework's standard pattern for semi-supervised learning algorithms.

### Class Structure

| Component | Description | Location |
|-----------|-------------|----------|
| `ICT` | Main algorithm class | [ict.py:32]() |
| `model` | Core algorithm implementation | [ict.py:34-85]() |
| `main` | Training entry point | [ict.py:88-108]() |

```mermaid
graph TB
    subgraph "ICT Class Structure"
        ICT["ICT(models.MultiModel)"] --> MODEL["model() method"]
        MODEL --> PLACEHOLDERS["Input Placeholders"]
        MODEL --> TEACHER["Teacher Model (EMA)"]
        MODEL --> STUDENT["Student Model"]
        MODEL --> LOSSES["Loss Computation"]
        MODEL --> OPTIMIZER["Training Operations"]
    end
    
    subgraph "Input Processing"
        PLACEHOLDERS --> XIN["x_in: Labeled data"]
        PLACEHOLDERS --> YIN["y_in: Unlabeled pairs"]
        PLACEHOLDERS --> LIN["l_in: Labels"]
    end
    
    subgraph "Model Components"
        TEACHER --> CLASSIFIER1["classifier(y_1, EMA params)"]
        STUDENT --> CLASSIFIER2["classifier(mixed_input)"]
        LOSSES --> XELOSS["Cross-entropy loss"]
        LOSSES --> MTLOSS["Consistency loss"]
    end
```

**Sources:** [ict.py:32-86]()

## Algorithm Components

### Input Processing

The algorithm processes three types of inputs through TensorFlow placeholders:

- **Labeled data** (`x_in`): Standard labeled examples for supervised learning
- **Unlabeled pairs** (`y_in`): Pairs of augmented unlabeled examples 
- **Labels** (`l_in`): One-hot encoded labels for supervised examples

```mermaid
graph LR
    subgraph "Input Placeholders"
        A["x_in: [None, H, W, C]"] --> B["Labeled Examples"]
        C["y_in: [None, 2, H, W, C]"] --> D["Unlabeled Pairs"]
        E["l_in: [None]"] --> F["Label Indices"]
    end
    
    subgraph "Preprocessing"
        D --> G["tf.reshape + tf.split"]
        G --> H["y_1, y_2 pairs"]
        F --> I["tf.one_hot"]
        I --> J["One-hot labels"]
    end
```

**Sources:** [ict.py:35-44]()

### MixUp Interpolation

ICT uses Beta distribution sampling to create interpolated examples. The mixing coefficient is sampled from `Beta(β, β)` and constrained to be at least 0.5 to ensure the mixed example is closer to one of the original inputs.

Key implementation details:
- **Beta parameter**: Controlled by `FLAGS.beta` (default 0.5)
- **Mix constraint**: `tf.maximum(mix, 1 - mix)` ensures mix ≥ 0.5
- **Shape broadcasting**: Mix tensor shaped for element-wise operations

**Sources:** [ict.py:46-47]()

### Teacher-Student Architecture

The algorithm implements a teacher-student framework where:

#### Teacher Model
- Uses exponentially moving averaged parameters via `tf.train.ExponentialMovingAverage`
- Predicts on original unlabeled examples (`y_1`)
- Provides target labels through softmax predictions
- EMA decay rate controlled by `FLAGS.ema` (default 0.999)

#### Student Model  
- Uses current model parameters
- Predicts on MixUp-interpolated examples
- Training target is interpolated teacher predictions

```mermaid
graph TB
    subgraph "Teacher Model"
        A["EMA Parameters"] --> B["classifier(y_1, EMA getter)"]
        B --> C["Teacher Logits"]
        C --> D["tf.nn.softmax"]
        D --> E["Teacher Labels"]
    end
    
    subgraph "Student Model"
        F["Current Parameters"] --> G["classifier(mixed_input)"]
        G --> H["Student Logits"]
        H --> I["tf.nn.softmax"]
        I --> J["Student Predictions"]
    end
    
    subgraph "Interpolation"
        E --> K["Interpolated Teacher Labels"]
        L["Beta Mix Coefficients"] --> K
        J --> M["Consistency Loss (MSE)"]
        K --> M
    end
```

**Sources:** [ict.py:53-61]()

## Loss Functions

ICT combines two loss components with a warmup mechanism for the consistency loss:

### Supervised Loss
Standard cross-entropy loss on labeled examples:
```
loss = tf.nn.softmax_cross_entropy_with_logits_v2(labels=l, logits=logits_x)
```

### Consistency Loss
Mean squared error between interpolated teacher labels and student predictions:
```
loss_mt = tf.reduce_mean((labels_teacher - tf.nn.softmax(logits_student)) ** 2, -1)
```

### Warmup Mechanism
The consistency loss weight is gradually increased during training:
- **Warmup position**: Controlled by `FLAGS.warmup_pos` (default 0.4)
- **Weight schedule**: Linear warmup from 0 to `consistency_weight`
- **Total weight**: `consistency_weight * warmup * FLAGS.consistency_weight`

| Parameter | Default | Description |
|-----------|---------|-------------|
| `consistency_weight` | 50.0 | Maximum consistency loss weight |
| `warmup_pos` | 0.4 | Fraction of training for warmup |
| `ema` | 0.999 | EMA decay rate |
| `beta` | 0.5 | Beta distribution parameter |

**Sources:** [ict.py:41, 63-66, 71-72, 113-117]()

## Training Configuration

### Default Hyperparameters

The ICT implementation provides sensible defaults for key hyperparameters:

```mermaid
graph LR
    subgraph "Learning Parameters"
        A["lr: 0.002"] --> B["Learning Rate"]
        C["wd: 0.02"] --> D["Weight Decay"]
        E["batch: 64"] --> F["Batch Size"]
    end
    
    subgraph "Algorithm Parameters"
        G["consistency_weight: 50.0"] --> H["Consistency Loss Weight"]
        I["warmup_pos: 0.4"] --> J["Warmup Schedule"]
        K["ema: 0.999"] --> L["EMA Decay"]
        M["beta: 0.5"] --> N["Beta Distribution"]
    end
    
    subgraph "Architecture Parameters"
        O["filters: 32"] --> P["Conv Filters"]
        Q["repeat: 4"] --> R["Residual Layers"]
        S["scales: log_width-2"] --> T["Downsampling Stages"]
    end
```

**Sources:** [ict.py:113-125]()

### Training Operations

The implementation includes several training operations:

1. **Main training op**: Adam optimizer with combined loss
2. **EMA updates**: Exponential moving average maintenance  
3. **Weight decay**: L2 regularization on kernel parameters
4. **Batch norm tuning**: Separate operation for batch normalization updates

**Sources:** [ict.py:68-80]()

## Integration with Framework

ICT integrates with the broader MixMatch framework through several key interfaces:

### Dataset Integration
- Uses `DATASETS` registry from `libml.data_pair`
- Supports standard semi-supervised datasets (CIFAR-10, SVHN, STL-10)
- Default configuration: `cifar10.3@250-5000` (250 labeled, 5000 unlabeled)

### Model Architecture
- Inherits from `models.MultiModel` base class
- Uses `functools.partial` for classifier configuration
- Supports configurable architectures via `FLAGS.arch`

### Utilities Integration  
- Uses `utils.setup_tf()` for TensorFlow configuration
- Leverages `utils.model_vars()` for variable collection
- Integrates with `utils.getter_ema()` for EMA parameter access

**Sources:** [ict.py:25-27, 88-108, 112]()

---

# Page: Pi Model

# Pi Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pi_model.py](pi_model.py)

</details>



This document covers the Pi Model semi-supervised learning algorithm implementation in the MixMatch repository. The Pi Model uses temporal ensembling and consistency regularization to learn from both labeled and unlabeled data by enforcing consistent predictions across different augmentations of the same input.

For information about other semi-supervised learning algorithms in this repository, see [MixMatch](#4.1), [Mean Teacher](#4.2), and [ICT](#4.3). For the core training framework components, see [Training Framework](#3.3).

## Algorithm Overview

The Pi Model implements the temporal ensembling approach described in "Temporal Ensembling for Semi-Supervised Learning". The core principle is to enforce consistency between predictions made on different stochastically augmented versions of the same unlabeled input. This consistency constraint serves as a regularization mechanism that helps the model learn meaningful representations from unlabeled data.

The algorithm combines two loss components:
- **Supervised loss**: Standard cross-entropy loss on labeled examples
- **Consistency loss**: L2 distance between predictions on two augmented versions of unlabeled examples

```mermaid
graph TD
    A["Unlabeled Input"] --> B["Augmentation 1"]
    A --> C["Augmentation 2"]
    B --> D["Teacher Network"]
    C --> E["Student Network"]
    D --> F["Teacher Predictions"]
    E --> G["Student Predictions"]
    F --> H["Consistency Loss (L2)"]
    G --> H
    
    I["Labeled Input"] --> J["Network"]
    J --> K["Supervised Loss (CrossEntropy)"]
    
    H --> L["Total Loss"]
    K --> L
    L --> M["Gradient Update"]
    
    subgraph "Model Parameters"
        N["EMA Parameters"]
        O["Current Parameters"]
    end
    
    M --> O
    O --> N
```

**Sources**: [pi_model.py:14-17](), [pi_model.py:47-52]()

## Implementation Architecture

The Pi Model is implemented through the `PiModel` class which inherits from `models.MultiModel`, integrating with the broader MixMatch framework's training infrastructure.

```mermaid
graph TD
    A["PiModel"] --> B["models.MultiModel"]
    B --> C["libml.train.ClassifySemi"]
    
    A --> D["model() method"]
    D --> E["Input Placeholders"]
    E --> F["x_in: labeled data"]
    E --> G["y_in: unlabeled pairs"]
    E --> H["l_in: labels"]
    
    D --> I["Classifier Network"]
    I --> J["logits_x: labeled predictions"]
    I --> K["logits_teacher: unlabeled aug1"]
    I --> L["logits_student: unlabeled aug2"]
    
    J --> M["Supervised Loss"]
    K --> N["Consistency Loss"]
    L --> N
    
    M --> O["Combined Loss"]
    N --> O
    
    D --> P["EMA Operations"]
    P --> Q["Parameter Updates"]
    
    subgraph "Training Components"
        R["Warmup Schedule"]
        S["Weight Decay"]
        T["Adam Optimizer"]
    end
    
    O --> R
    O --> S
    O --> T
```

**Sources**: [pi_model.py:32-33](), [pi_model.py:34-80]()

## Key Components

### Input Processing

The Pi Model expects three types of input data:
- `x_in`: Labeled examples for supervised learning
- `y_in`: Pairs of augmented unlabeled examples with shape `[None, 2] + hwc`
- `l_in`: Integer labels for the labeled examples

The unlabeled pairs are reshaped and split to create teacher and student inputs:

**Sources**: [pi_model.py:35-50]()

### Consistency Loss Mechanism

The consistency loss enforces agreement between predictions on two augmented versions of the same unlabeled input:

```mermaid
graph LR
    A["y_in[batch, 2, H, W, C]"] --> B["reshape & transpose"]
    B --> C["y[2*batch, H, W, C]"]
    C --> D["tf.split"]
    D --> E["y_1: teacher input"]
    D --> F["y_2: student input"]
    
    E --> G["classifier(y_1)"]
    F --> H["classifier(y_2)"]
    G --> I["logits_teacher"]
    H --> J["logits_student"]
    
    I --> K["tf.nn.softmax"]
    J --> L["tf.nn.softmax"]
    K --> M["L2 Distance"]
    L --> M
    M --> N["loss_pm"]
```

The consistency loss is computed as the mean squared difference between softmax outputs:

**Sources**: [pi_model.py:46-52]()

### Exponential Moving Average (EMA)

The Pi Model maintains exponential moving averages of model parameters to stabilize training and improve final performance:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| EMA Decay | Smoothing parameter | Configurable via `ema` flag (default: 0.999) |
| EMA Operations | Parameter updates | Applied after each training step |
| EMA Getter | Access EMA parameters | Used for final predictions |

**Sources**: [pi_model.py:59-62](), [pi_model.py:79]()

### Warmup Schedule

The consistency loss is gradually introduced using a warmup schedule to prevent the unlabeled loss from overwhelming the supervised signal early in training:

```mermaid
graph LR
    A["Training Step"] --> B["Warmup Calculation"]
    B --> C["tf.clip_by_value(step / warmup_pos, 0, 1)"]
    C --> D["Consistency Weight Scaling"]
    D --> E["Final Loss = supervised + consistency * warmup * weight"]
```

The warmup position is controlled by the `warmup_pos` parameter (default: 0.4), representing the fraction of training where warmup completes.

**Sources**: [pi_model.py:41](), [pi_model.py:65-66]()

## Training Process

### Loss Computation

The Pi Model combines supervised and consistency losses:

```python
# Supervised loss on labeled data
loss = tf.nn.softmax_cross_entropy_with_logits_v2(labels=l, logits=logits_x)

# Consistency loss on unlabeled data  
loss_pm = tf.reduce_mean((tf.nn.softmax(logits_teacher) - tf.nn.softmax(logits_student)) ** 2, -1)

# Combined loss with warmup
total_loss = loss + loss_pm * warmup * consistency_weight
```

**Sources**: [pi_model.py:54-56](), [pi_model.py:65-66]()

### Optimization and Regularization

The training process includes several regularization mechanisms:

| Mechanism | Implementation | Purpose |
|-----------|----------------|---------|
| Weight Decay | L2 penalty on kernel weights | Prevent overfitting |
| EMA Updates | Exponential moving averages | Stabilize training |
| Batch Norm Updates | UPDATE_OPS collection | Maintain batch statistics |

**Sources**: [pi_model.py:63](), [pi_model.py:65-68]()

### Model Outputs

The `model()` method returns an `EasyDict` containing all necessary operations:

```mermaid
graph TD
    A["PiModel.model()"] --> B["EasyDict Return"]
    B --> C["x: input placeholder"]
    B --> D["y: unlabeled pairs placeholder"] 
    B --> E["label: label placeholder"]
    B --> F["train_op: training operation"]
    B --> G["tune_op: batch norm tuning"]
    B --> H["classify_raw: predictions without EMA"]
    B --> I["classify_op: predictions with EMA"]
    
    subgraph "Training Operations"
        F --> J["Adam optimizer"]
        F --> K["EMA updates"]
        F --> L["Weight decay"]
    end
    
    subgraph "Inference Operations"
        H --> M["Raw softmax outputs"]
        I --> N["EMA-smoothed outputs"]
    end
```

**Sources**: [pi_model.py:76-79]()

## Configuration and Usage

### Command Line Flags

The Pi Model defines several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `consistency_weight` | 10.0 | Weight for consistency loss |
| `warmup_pos` | 0.4 | Warmup end position (fraction of training) |
| `wd` | 0.02 | Weight decay coefficient |
| `ema` | 0.999 | EMA decay rate |
| `smoothing` | 0.1 | Label smoothing |

**Sources**: [pi_model.py:107-111]()

### Integration with Framework

The Pi Model integrates with the MixMatch framework through standard interfaces:

```mermaid
graph TD
    A["main()"] --> B["DATASETS[FLAGS.dataset]()"]
    B --> C["PiModel() initialization"]
    C --> D["model.train()"]
    
    C --> E["Configuration"]
    E --> F["Architecture parameters"]
    E --> G["Training hyperparameters"]
    E --> H["Dataset-specific settings"]
    
    subgraph "Framework Integration"
        I["libml.models.MultiModel"]
        J["libml.utils"]
        K["libml.data_pair.DATASETS"]
    end
    
    C --> I
    D --> J
    B --> K
```

The model enforces `nu=2` (two augmentations per unlabeled example) as required by the Pi Model algorithm.

**Sources**: [pi_model.py:82-103](), [pi_model.py:119]()

---

# Page: Mixup

# Mixup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mixup.py](mixup.py)

</details>



This document covers the Mixup implementation for semi-supervised learning in the MixMatch repository. This page documents the standalone Mixup algorithm adaptation for semi-supervised learning, which serves as both a baseline method and a core technique used within other algorithms. For the main MixMatch algorithm that incorporates Mixup as one of its components, see [MixMatch](#4.1). For fully supervised Mixup baselines, see [Baseline Models](#5.2).

## Purpose and Algorithm Overview

The Mixup implementation adapts the original MixUp data augmentation technique from "mixup: Beyond Empirical Risk Minimization" for semi-supervised learning scenarios. Unlike traditional data augmentation that operates on individual samples, Mixup creates virtual training examples by linearly interpolating between pairs of samples and their corresponding labels.

The semi-supervised adaptation uses Mixup on both labeled and unlabeled data, where unlabeled samples are assigned pseudo-labels through model predictions before mixing.

## Core Implementation Architecture

The Mixup algorithm is implemented as the `Mixup` class that extends the `MultiModel` framework, providing a complete semi-supervised learning system.

### Class Structure

```mermaid
classDiagram
    class MultiModel {
        +dataset
        +nclass
        +classifier()
        +train()
    }
    
    class Mixup {
        +augment(x, l, beta)
        +model(lr, wd, ema)
    }
    
    MultiModel <|-- Mixup
    
    class BetaDistribution {
        +sample()
    }
    
    class ExponentialMovingAverage {
        +apply()
        +getter_ema()
    }
    
    Mixup --> BetaDistribution : "uses for mixing"
    Mixup --> ExponentialMovingAverage : "uses for stability"
```

**Sources:** [mixup.py:30-86]()

## Data Augmentation Process

The core of the Mixup algorithm lies in the `augment` method, which performs linear interpolation between sample pairs.

### Mixup Augmentation Flow

```mermaid
flowchart TD
    A["Input Batch x"] --> B["Sample Beta Distribution"]
    C["Input Labels l"] --> D["Convert to One-Hot"]
    
    B --> E["Generate Mix Coefficients"]
    E --> F["mix = max(lambda, 1-lambda)"]
    
    A --> G["Create Mixed Samples"]
    D --> H["Create Mixed Labels"]
    
    F --> G
    F --> H
    
    G --> I["xmix = x * mix + x[::-1] * (1-mix)"]
    H --> J["lmix = l * mix + l[::-1] * (1-mix)"]
    
    I --> K["Augmented Samples"]
    J --> K
```

**Sources:** [mixup.py:32-38]()

### Implementation Details

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| **Beta Sampling** | Uses `tf.distributions.Beta(beta, beta)` to generate mixing coefficients | [mixup.py:34]() |
| **Symmetry Enforcement** | `tf.maximum(mix, 1 - mix)` ensures dominant class preservation | [mixup.py:35]() |
| **Sample Mixing** | Linear interpolation between `x` and its reverse `x[::-1]` | [mixup.py:36]() |
| **Label Mixing** | Linear interpolation between corresponding labels | [mixup.py:37]() |

## Training Graph Construction

The `model` method constructs the complete training computational graph with separate paths for labeled and unlabeled data.

### Training Architecture

```mermaid
graph TB
    subgraph "Input Placeholders"
        A["x_in: tf.placeholder"]
        B["y_in: tf.placeholder"] 
        C["l_in: tf.placeholder"]
    end
    
    subgraph "Augmentation Stage"
        D["augment(x_in, one_hot(l_in))"]
        E["augment(y_in, softmax(logits))"]
    end
    
    subgraph "Forward Pass"
        F["classifier(x, training=True)"]
        G["classifier(y, training=True)"]
    end
    
    subgraph "Loss Computation"
        H["loss_xe: CrossEntropy(labels_x, logits_x)"]
        I["loss_xeu: CrossEntropy(labels_y, logits_y)"]
        J["Total Loss = loss_xe + loss_xeu"]
    end
    
    subgraph "Optimization"
        K["AdamOptimizer.minimize()"]
        L["ExponentialMovingAverage.apply()"]
        M["Weight Decay Application"]
    end
    
    A --> D
    C --> D
    B --> E
    
    D --> F
    E --> G
    
    F --> H
    G --> I
    H --> J
    I --> J
    
    J --> K
    K --> L
    L --> M
```

**Sources:** [mixup.py:40-85]()

## Loss Function Design

The training uses two cross-entropy loss components that are combined for the final optimization objective.

### Loss Components

| Loss Type | Purpose | Implementation | Code Reference |
|-----------|---------|----------------|----------------|
| **Labeled Loss (`loss_xe`)** | Supervised learning on mixed labeled data | `softmax_cross_entropy_with_logits_v2(labels_x, logits_x)` | [mixup.py:59-60]() |
| **Unlabeled Loss (`loss_xeu`)** | Consistency training on mixed unlabeled data | `softmax_cross_entropy_with_logits_v2(labels_y, logits_y)` | [mixup.py:61-62]() |
| **Total Objective** | Combined supervised and semi-supervised loss | `loss_xe + loss_xeu` | [mixup.py:72]() |

The unlabeled data loss uses `tf.stop_gradient(labels_y)` to prevent gradients from flowing through the pseudo-label generation process.

**Sources:** [mixup.py:59-64]()

## Configuration Parameters

The Mixup implementation provides several configurable hyperparameters for optimization and architecture control.

### Key Parameters

| Parameter | Default | Purpose | Code Reference |
|-----------|---------|---------|----------------|
| **`beta`** | 0.5 | Controls Beta distribution for mixing strength | [mixup.py:113]() |
| **`ema`** | 0.999 | Exponential moving average decay rate | [mixup.py:112]() |
| **`wd`** | 0.02 | Weight decay regularization strength | [mixup.py:111]() |
| **`lr`** | 0.002 | Learning rate for Adam optimizer | [mixup.py:119]() |
| **`batch`** | 64 | Training batch size | [mixup.py:118]() |

### Architecture Parameters

| Parameter | Default | Purpose | Code Reference |
|-----------|---------|---------|----------------|
| **`scales`** | `log_width - 2` | Number of 2x2 downscaling layers | [mixup.py:114]() |
| **`filters`** | 32 | Base filter count for convolutions | [mixup.py:115]() |
| **`repeat`** | 4 | Residual layers per architectural stage | [mixup.py:116]() |

**Sources:** [mixup.py:111-120]()

## Integration with Training Framework

The Mixup class integrates with the broader training infrastructure through the `MultiModel` base class and returns an `EasyDict` containing all necessary training operations.

### Training Interface

```mermaid
graph LR
    A["main()"] --> B["data.DATASETS[FLAGS.dataset]()"]
    B --> C["Mixup(train_dir, dataset, **params)"]
    C --> D["model.train(train_kimg, report_kimg)"]
    
    subgraph "Returned Operations"
        E["train_op: Combined training step"]
        F["tune_op: Batch norm retraining"]
        G["classify_raw: Raw predictions"]
        H["classify_op: EMA predictions"]
    end
    
    C --> E
    C --> F  
    C --> G
    C --> H
```

**Sources:** [mixup.py:82-85](), [mixup.py:88-107]()

---

# Page: Fully Supervised Baselines

# Fully Supervised Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fully_supervised/fs_baseline.py](fully_supervised/fs_baseline.py)
- [fully_supervised/fs_mixup.py](fully_supervised/fs_mixup.py)
- [fully_supervised/lib/train.py](fully_supervised/lib/train.py)

</details>



This document covers the fully supervised learning implementations that serve as baseline comparisons for the semi-supervised learning algorithms in the MixMatch repository. These baselines provide supervised-only training using only labeled data, allowing for direct performance comparison with semi-supervised methods.

For information about the semi-supervised learning algorithms, see [Semi-Supervised Learning Algorithms](#4). For details about the core training framework that these baselines extend, see [Training Framework](#3.3).

## Architecture Overview

The fully supervised baseline system consists of three main components that work together to provide supervised learning capabilities:

```mermaid
graph TB
    subgraph "Fully Supervised System"
        CFS["ClassifyFullySupervised<br/>fully_supervised/lib/train.py"]
        FSB["FSBaseline<br/>fs_baseline.py"]
        FSM["FSMixup<br/>fs_mixup.py"]
    end
    
    subgraph "Core Framework"
        CS["ClassifySemi<br/>libml/train.py"]
        MM["MultiModel<br/>libml/models.py"]
        DATASETS["DATASETS<br/>fully_supervised/lib/data.py"]
    end
    
    subgraph "TensorFlow Components"
        ADAM["tf.train.AdamOptimizer"]
        CE["tf.nn.softmax_cross_entropy_with_logits_v2"]
        EMA["tf.train.ExponentialMovingAverage"]
    end
    
    CFS --> CS
    FSB --> CFS
    FSB --> MM
    FSM --> CFS
    FSM --> MM
    
    FSB --> DATASETS
    FSM --> DATASETS
    
    FSB --> ADAM
    FSB --> CE
    FSB --> EMA
    
    FSM --> ADAM
    FSM --> CE
    FSM --> EMA
```

**Training Framework Hierarchy**
- `ClassifyFullySupervised` extends the semi-supervised `ClassifySemi` framework
- `FSBaseline` implements standard supervised training with cross-entropy loss
- `FSMixup` adds Mixup data augmentation to supervised training

Sources: [fully_supervised/lib/train.py:25-77](), [fully_supervised/fs_baseline.py:33-70](), [fully_supervised/fs_mixup.py:33-81]()

## Training Framework

The `ClassifyFullySupervised` class provides the core training infrastructure for supervised learning by adapting the semi-supervised framework to use only labeled data.

### Training Process

```mermaid
flowchart TD
    START["Training Start"] --> BATCH["Load Labeled Batch<br/>dataset.train_labeled.batch()"]
    BATCH --> FEED["Feed Forward<br/>feed_dict={ops.x: image, ops.label: label}"]
    FEED --> STEP["Training Step<br/>train_session.run([train_op, update_step])"]
    STEP --> CHECK{"More Steps?<br/>step < train_nimg"}
    CHECK -->|Yes| BATCH
    CHECK -->|No| END["Training Complete"]
    
    subgraph "Monitoring"
        PROGRESS["Progress Tracking<br/>trange() with step counts"]
        CHECKPOINT["Checkpoint Saving<br/>MonitoredTrainingSession"]
        EVAL["Evaluation Cache<br/>cache_eval()"]
    end
    
    STEP --> PROGRESS
    START --> CHECKPOINT
    START --> EVAL
```

**Key Methods:**
- `train_step()` - Executes single training iteration with labeled data only
- `train()` - Main training loop with progress tracking and checkpointing
- `tune()` - Fine-tuning operation for batch normalization parameters

Sources: [fully_supervised/lib/train.py:29-77]()

### Session Management

The training framework uses TensorFlow's `MonitoredTrainingSession` for robust session management:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `tf.train.Scaffold` | Checkpoint management | `max_to_keep=FLAGS.keep_ckpt` |
| `MonitoredTrainingSession` | Training session | `save_checkpoint_steps`, `save_summaries_steps` |
| `utils.get_config()` | GPU configuration | Memory growth and device placement |

Sources: [fully_supervised/lib/train.py:42-66]()

## Baseline Implementation

The `FSBaseline` class implements standard fully supervised training with cross-entropy loss and exponential moving averages.

### Model Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        XIN["x_in<br/>tf.placeholder"]
        LIN["l_in<br/>tf.placeholder"] 
        ONEHOT["tf.one_hot<br/>Label Encoding"]
    end
    
    subgraph "Model Pipeline" 
        AUG["augment()<br/>Data Augmentation"]
        CLASS["classifier()<br/>Neural Network"]
        LOGITS["logits<br/>Raw Predictions"]
    end
    
    subgraph "Loss & Optimization"
        CE["Cross-Entropy Loss<br/>tf.nn.softmax_cross_entropy_with_logits_v2"]
        ADAM["Adam Optimizer<br/>tf.train.AdamOptimizer"]
        EMA["Exponential Moving Average<br/>tf.train.ExponentialMovingAverage"]
    end
    
    XIN --> AUG
    LIN --> ONEHOT
    ONEHOT --> AUG
    AUG --> CLASS
    CLASS --> LOGITS
    LOGITS --> CE
    CE --> ADAM
    ADAM --> EMA
```

**Training Components:**
- **Input**: Image placeholders with shape `[None, height, width, channels]`
- **Augmentation**: Applied via `self.augment()` method from `MultiModel`
- **Loss**: Standard cross-entropy with one-hot encoded labels
- **Optimization**: Adam optimizer with weight decay applied to kernel parameters
- **Regularization**: EMA for model parameters and batch normalization updates

Sources: [fully_supervised/fs_baseline.py:35-69]()

### Configuration Parameters

The baseline model accepts these key hyperparameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `wd` | 0.02 | Weight decay coefficient |
| `ema` | 0.999 | EMA decay rate for parameters |
| `smoothing` | 0.001 | Label smoothing factor |
| `lr` | 0.002 | Learning rate |
| `batch` | 64 | Batch size |
| `train_kimg` | 65536 | Training iterations (in thousands of images) |

Sources: [fully_supervised/fs_baseline.py:95-104]()

## Mixup Implementation  

The `FSMixup` class extends fully supervised training with Mixup data augmentation, which creates virtual training examples by linearly interpolating between pairs of examples and their labels.

### Mixup Augmentation

```mermaid
graph TB
    subgraph "Mixup Process"
        BETA["Beta Distribution<br/>tf.distributions.Beta(beta, beta)"]
        SAMPLE["Sample Mixing Coefficient<br/>mix = sample([batch_size, 1, 1, 1])"]
        MAXMIX["Ensure mix >= 0.5<br/>tf.maximum(mix, 1 - mix)"]
        
        subgraph "Data Mixing"
            XMIX["Image Mixing<br/>x * mix + x[::-1] * (1 - mix)"]
            LMIX["Label Mixing<br/>l * mix + l[::-1] * (1 - mix)"]
        end
    end
    
    BETA --> SAMPLE
    SAMPLE --> MAXMIX
    MAXMIX --> XMIX
    MAXMIX --> LMIX
```

**Mixup Algorithm:**
1. Sample mixing coefficient λ from `Beta(β, β)` distribution
2. Ensure λ ≥ 0.5 to maintain label consistency  
3. Create mixed images: `x_mixed = λ * x_i + (1-λ) * x_j`
4. Create mixed labels: `y_mixed = λ * y_i + (1-λ) * y_j`

Sources: [fully_supervised/fs_mixup.py:35-41]()

### Training Differences

The `FSMixup` implementation differs from `FSBaseline` in several ways:

| Aspect | FSBaseline | FSMixup |
|--------|------------|---------|
| Data Augmentation | Standard augmentation | Mixup + standard augmentation |
| Labels | One-hot encoded | Soft mixed labels |
| Loss Computation | Hard targets | Soft targets with mixed labels |
| Default Weight Decay | 0.02 | 0.002 |
| Beta Parameter | N/A | 0.5 (controls mixing strength) |

Sources: [fully_supervised/fs_mixup.py:43-81](), [fully_supervised/fs_baseline.py:35-69]()

## Integration with Framework

The fully supervised baselines integrate seamlessly with the broader MixMatch framework by inheriting from the same base classes and using the same data pipeline:

```mermaid
graph TB
    subgraph "Shared Infrastructure"
        DATA["Data Pipeline<br/>fully_supervised/lib/data.DATASETS"]
        MODELS["Model Architectures<br/>libml/models.MultiModel"] 
        UTILS["TensorFlow Utils<br/>libml/utils"]
        TRAIN["Training Base<br/>libml/train.ClassifySemi"]
    end
    
    subgraph "Fully Supervised Implementations"
        FS_TRAIN["ClassifyFullySupervised<br/>fully_supervised/lib/train.py"]
        FS_BASE["FSBaseline<br/>fs_baseline.py"]
        FS_MIX["FSMixup<br/>fs_mixup.py"]
    end
    
    subgraph "Semi-Supervised Algorithms"
        MIXMATCH["MixMatch<br/>mixmatch.py"]
        MEAN_TEACHER["Mean Teacher<br/>mean_teacher.py"]
    end
    
    TRAIN --> FS_TRAIN
    FS_TRAIN --> FS_BASE
    FS_TRAIN --> FS_MIX
    
    MODELS --> FS_BASE
    MODELS --> FS_MIX
    MODELS --> MIXMATCH
    MODELS --> MEAN_TEACHER
    
    DATA --> FS_BASE
    DATA --> FS_MIX
    
    UTILS --> FS_BASE
    UTILS --> FS_MIX
    UTILS --> MIXMATCH
    UTILS --> MEAN_TEACHER
```

This shared architecture allows for direct performance comparisons between supervised and semi-supervised methods using identical model architectures, data preprocessing, and evaluation procedures.

Sources: [fully_supervised/fs_baseline.py:24-28](), [fully_supervised/fs_mixup.py:23-28](), [fully_supervised/lib/train.py:19-20]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fully_supervised/lib/train.py](fully_supervised/lib/train.py)

</details>



This document covers the fully supervised training infrastructure implemented in the `ClassifyFullySupervised` class. This infrastructure provides the foundational training loop, session management, and checkpointing systems specifically for supervised learning baselines. For information about semi-supervised training infrastructure, see [Core Framework](#3.3).

## Overview

The fully supervised training infrastructure is built around the `ClassifyFullySupervised` class, which extends the semi-supervised framework to handle supervised-only training scenarios. This class serves as the foundation for baseline models used to compare against semi-supervised approaches.

## Class Architecture

```mermaid
classDiagram
    class ClassifySemi {
        <<from libml.train>>
        +session
        +dataset
        +ops
        +checkpoint_dir
        +cache_eval()
        +eval_checkpoint()
    }
    
    class ClassifyFullySupervised {
        +train_step(train_session, data_labeled)
        +train(train_nimg, report_nimg)
        +tune(train_nimg)
    }
    
    ClassifySemi <|-- ClassifyFullySupervised
```

**Sources:** [fully_supervised/lib/train.py:25-27]()

The `ClassifyFullySupervised` class inherits from `ClassifySemi`, reusing the core infrastructure while implementing supervised-specific training logic. This inheritance allows the fully supervised models to leverage the same model architectures, evaluation systems, and utility functions as the semi-supervised algorithms.

## Training Loop Architecture

The training infrastructure implements a multi-level training loop with progress tracking and checkpoint management:

```mermaid
flowchart TD
    A["train()"] --> B["Setup train_labeled batch"]
    B --> C["Create tf.train.Scaffold"]
    C --> D["Initialize tf.train.MonitoredTrainingSession"]
    D --> E["Cache evaluation data"]
    E --> F["Training Loop: while step < train_nimg"]
    F --> G["Progress Loop: trange with batch intervals"]
    G --> H["train_step()"]
    H --> I["Run train_op and update_step"]
    I --> J["Feed image and label tensors"]
    J --> K["Update step counter"]
    K --> L{"More batches?"}
    L -->|Yes| H
    L -->|No| M["Report progress"]
    M --> N{"Training complete?"}
    N -->|No| F
    N -->|Yes| O["Cleanup and exit"]
```

**Sources:** [fully_supervised/lib/train.py:35-66]()

### Training Step Implementation

The core training step processes labeled data batches:

```mermaid
sequenceDiagram
    participant TL as "train_labeled iterator"
    participant TS as "train_session"
    participant M as "Model ops"
    
    TL->>TS: Get batch data
    TS->>M: Run [train_op, update_step]
    Note over TS,M: feed_dict: {x: image, label: label}
    M->>TS: Return updated step
    TS->>ClassifyFullySupervised: Update tmp.step
```

**Sources:** [fully_supervised/lib/train.py:29-33]()

The `train_step` method executes one training iteration by:
1. Fetching a batch from the `data_labeled` iterator using `self.session.run(data_labeled)`
2. Running the training operation and step update with `train_session.run([self.ops.train_op, self.ops.update_step])`
3. Feeding the image and label tensors through the `feed_dict` parameter

## Session Management

The training infrastructure uses TensorFlow's session management with specific configurations:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `tf.train.Scaffold` | Checkpoint management | `max_to_keep=FLAGS.keep_ckpt`, `pad_step_number=10` |
| `tf.train.MonitoredTrainingSession` | Training session wrapper | Automatic checkpoint saving, summary writing |
| `utils.get_config()` | TensorFlow session config | GPU memory management, threading |

**Sources:** [fully_supervised/lib/train.py:42-55]()

The session management follows this pattern:
1. **Evaluation Session**: A separate `tf.Session` is created first to cache evaluation data [fully_supervised/lib/train.py:45-47]()
2. **Training Session**: A `MonitoredTrainingSession` handles the main training loop with automatic checkpointing [fully_supervised/lib/train.py:49-54]()

## Data Pipeline Integration

The training infrastructure integrates with the dataset pipeline:

```mermaid
graph LR
    A["self.dataset.train_labeled"] --> B["batch(FLAGS.batch)"]
    B --> C["prefetch(16)"]
    C --> D["make_one_shot_iterator()"]
    D --> E["get_next()"]
    E --> F["train_step() consumption"]
    
    G["Batch Configuration"] --> H["batch = FLAGS.batch"]
    H --> I["Progress tracking with trange"]
    I --> J["unit_scale=batch for progress display"]
```

**Sources:** [fully_supervised/lib/train.py:40-41](), [fully_supervised/lib/train.py:69-70]()

The data pipeline configuration includes:
- **Batch Size**: Controlled by `FLAGS.batch` parameter
- **Prefetching**: 16 batches prefetched for performance
- **Iterator**: One-shot iterator for streaming data consumption

## Checkpoint and Progress Management

The infrastructure provides comprehensive checkpoint and progress tracking:

### Checkpoint Configuration
- **Save Frequency**: Every `FLAGS.save_kimg << 10` steps (bit-shifted for efficiency)
- **Summary Frequency**: Every `report_nimg - batch` steps
- **Checkpoint Directory**: Managed through `self.checkpoint_dir`

### Progress Tracking
The training loop uses `tqdm.trange` for progress visualization:
- **Unit**: Images processed (`unit='img'`)
- **Scale**: Batch size for accurate throughput (`unit_scale=batch`)
- **Description**: Epoch progress with format `'Epoch %d/%d'`

**Sources:** [fully_supervised/lib/train.py:53-61]()

## Tuning Mode

The infrastructure includes a separate tuning mode for hyperparameter optimization:

```mermaid
flowchart LR
    A["tune()"] --> B["Setup batch iterator"]
    B --> C["trange loop over train_nimg"]
    C --> D["session.run(train_labeled)"]
    D --> E["session.run(tune_op)"]
    E --> F["Feed image and label data"]
    F --> G{"More tuning steps?"}
    G -->|Yes| D
    G -->|No| H["Complete tuning"]
```

**Sources:** [fully_supervised/lib/train.py:68-76]()

The `tune` method provides a simplified training loop specifically for hyperparameter tuning, using `self.ops.tune_op` instead of the standard training operations.

## Integration Points

The training infrastructure integrates with several other system components:

- **Model Operations**: Uses `self.ops.train_op`, `self.ops.update_step`, and `self.ops.tune_op`
- **Data Tensors**: Feeds data through `self.ops.x` and `self.ops.label` placeholders
- **Utils Integration**: Leverages `utils.get_config()` for TensorFlow session configuration
- **Progress Queue**: Handles asynchronous progress messages through `self.tmp.print_queue`

**Sources:** [fully_supervised/lib/train.py:19](), [fully_supervised/lib/train.py:31-33](), [fully_supervised/lib/train.py:63-66]()

---

# Page: Baseline Models

# Baseline Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fully_supervised/fs_baseline.py](fully_supervised/fs_baseline.py)
- [fully_supervised/fs_mixup.py](fully_supervised/fs_mixup.py)

</details>



This document covers the fully supervised baseline models used for comparison with semi-supervised learning algorithms in the MixMatch framework. These models provide performance benchmarks and establish the upper bound for fully supervised learning on the same datasets and architectures used by the semi-supervised methods.

For information about the training infrastructure shared by these baselines, see [Training Infrastructure](#5.1). For details about the data pipeline used by fully supervised models, see [Data Handling](#5.3).

## Overview

The baseline models consist of two primary implementations that serve as fully supervised benchmarks:

- **FSBaseline**: Standard fully supervised training with cross-entropy loss
- **FSMixup**: Mixup-enhanced fully supervised training with interpolated samples

Both models inherit from the same base classes and share the core training infrastructure while implementing different augmentation strategies.

## Architecture and Class Hierarchy

```mermaid
classDiagram
    class ClassifyFullySupervised {
        +train()
        +cache_eval()
        +eval_stats()
    }
    
    class MultiModel {
        +classifier()
        +augment()
        +model()
    }
    
    class FSBaseline {
        +model(lr, wd, ema, **kwargs)
        +augment(x, l, **kwargs)
        -main()
    }
    
    class FSMixup {
        +model(lr, wd, ema, **kwargs)
        +augment(x, l, beta, **kwargs)
        -main()
    }
    
    ClassifyFullySupervised <|-- FSBaseline
    MultiModel <|-- FSBaseline
    ClassifyFullySupervised <|-- FSMixup
    MultiModel <|-- FSMixup
    
    FSBaseline --> "tf.nn.softmax_cross_entropy_with_logits_v2" : uses
    FSMixup --> "tf.distributions.Beta" : uses
    FSMixup --> "tf.nn.softmax_cross_entropy_with_logits_v2" : uses
```

Sources: [fully_supervised/fs_baseline.py:33-70](), [fully_supervised/fs_mixup.py:33-81]()

## FSBaseline Implementation

The `FSBaseline` class implements standard fully supervised training without additional augmentation techniques beyond basic data preprocessing.

### Core Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Loss Function | Cross-entropy loss with one-hot labels | `tf.nn.softmax_cross_entropy_with_logits_v2` |
| Optimizer | Adam optimizer with learning rate scheduling | `tf.train.AdamOptimizer` |
| Regularization | Weight decay and exponential moving average | EMA decay + L2 weight decay |
| Augmentation | Standard augmentation from `MultiModel.augment` | Inherited augmentation |

### Training Flow

```mermaid
flowchart TD
    A["x_in: tf.placeholder"] --> B["l_in: tf.placeholder"]
    B --> C["tf.one_hot(l_in, nclass)"]
    C --> D["self.augment(x_in, l, **kwargs)"]
    D --> E["classifier(x, training=True)"]
    E --> F["tf.nn.softmax_cross_entropy_with_logits_v2"]
    F --> G["tf.reduce_mean(loss)"]
    G --> H["tf.train.AdamOptimizer(lr).minimize"]
    H --> I["tf.train.ExponentialMovingAverage"]
    I --> J["Weight decay post-ops"]
    J --> K["train_op: tf.group(*post_ops)"]
    
    L["EMA getter"] --> M["classify_op: softmax(classifier)"]
    E --> N["classify_raw: softmax(classifier)"]
```

Sources: [fully_supervised/fs_baseline.py:35-69]()

### Key Parameters

The `FSBaseline` model accepts the following configuration parameters:

```python
# Default hyperparameters
FLAGS.set_default('wd', 0.02)        # Weight decay
FLAGS.set_default('ema', 0.999)      # EMA decay rate  
FLAGS.set_default('smoothing', 0.001) # Label smoothing
FLAGS.set_default('batch', 64)       # Batch size
FLAGS.set_default('lr', 0.002)       # Learning rate
```

Sources: [fully_supervised/fs_baseline.py:95-104]()

## FSMixup Implementation

The `FSMixup` class extends fully supervised training with Mixup augmentation, which creates interpolated training examples between pairs of samples.

### Mixup Augmentation

The core innovation is in the `augment` method that implements Mixup:

```mermaid
flowchart TD
    A["x: input batch"] --> B["l: one-hot labels"]
    B --> C["mix = Beta(beta, beta).sample()"]
    C --> D["mix = tf.maximum(mix, 1-mix)"]
    D --> E["xmix = x * mix + x[::-1] * (1-mix)"]
    E --> F["lmix = l * mix + l[::-1] * (1-mix)"]
    F --> G["return xmix, lmix"]
    
    H["Beta Distribution"] --> C
    I["Symmetric mixing"] --> D
    J["Reversed batch indexing"] --> E
    J --> F
```

Sources: [fully_supervised/fs_mixup.py:35-41]()

### Implementation Details

| Aspect | FSBaseline | FSMixup |
|--------|------------|---------|
| Input mixing | None | `x * mix + x[::-1] * (1-mix)` |
| Label mixing | One-hot encoding | `l * mix + l[::-1] * (1-mix)` |
| Beta parameter | N/A | Configurable β (default 0.5) |
| Loss computation | Standard cross-entropy | Cross-entropy with soft labels |

### Training Configuration

```python
# FSMixup specific parameters
FLAGS.set_default('beta', 0.5)       # Mixup beta parameter
FLAGS.set_default('wd', 0.002)       # Lower weight decay
FLAGS.set_default('dataset', 'cifar10-1') # Different dataset split
```

Sources: [fully_supervised/fs_mixup.py:106-115]()

## Training Infrastructure Integration

Both baseline models integrate with the shared training infrastructure through common interfaces:

```mermaid
graph TD
    A["DATASETS registry"] --> B["dataset = DATASETS[FLAGS.dataset]()"]
    B --> C["FSBaseline/FSMixup constructor"]
    C --> D["model.train(train_kimg, report_kimg)"]
    
    E["FLAGS configuration"] --> F["Hyperparameter parsing"]
    F --> C
    
    G["utils.setup_tf()"] --> H["TensorFlow initialization"]
    H --> C
    
    I["ClassifyFullySupervised.train()"] --> D
    J["MultiModel architecture"] --> C
    
    C --> K["EasyDict return object"]
    K --> L["train_op: training operation"]
    K --> M["classify_op: inference with EMA"]
    K --> N["classify_raw: inference without EMA"]
    K --> O["tune_op: batch norm retraining"]
```

Sources: [fully_supervised/fs_baseline.py:72-91](), [fully_supervised/fs_mixup.py:83-101]()

## Model Outputs and Operations

Both models return an `EasyDict` containing the following operations:

| Operation | Purpose | EMA Applied |
|-----------|---------|-------------|
| `train_op` | Main training step with optimizer and regularization | N/A |
| `tune_op` | Batch normalization parameter updates only | N/A |
| `classify_op` | Inference operation for evaluation | Yes |
| `classify_raw` | Debug inference without EMA | No |

The dual inference operations allow for both stable evaluation (with EMA) and debugging capabilities (without EMA).

Sources: [fully_supervised/fs_baseline.py:66-69](), [fully_supervised/fs_mixup.py:77-80]()

## Usage and Execution

Both models can be executed directly as Python scripts with command-line flag configuration:

```bash
# FSBaseline example
python fully_supervised/fs_baseline.py --dataset=cifar10 --batch=64 --lr=0.002

# FSMixup example  
python fully_supervised/fs_mixup.py --dataset=cifar10-1 --beta=0.5 --batch=64
```

The models automatically handle dataset loading, model construction, and training loop execution through the inherited `ClassifyFullySupervised.train()` method.

Sources: [fully_supervised/fs_baseline.py:93-105](), [fully_supervised/fs_mixup.py:104-116]()

---

# Page: Data Handling

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fully_supervised/lib/data.py](fully_supervised/lib/data.py)
- [fully_supervised/runs/all.sh](fully_supervised/runs/all.sh)

</details>



This document covers the data pipeline and dataset management system for fully supervised baselines in the MixMatch repository. The fully supervised data handling builds upon the core `libml.data` infrastructure but adapts it specifically for supervised learning scenarios without unlabeled data.

For information about the core data pipeline infrastructure shared across all algorithms, see [3.1](#3.1). For semi-supervised data handling that includes labeled/unlabeled data pairing, see [3.1](#3.1).

## System Overview

The fully supervised data handling system provides a streamlined interface for loading and processing standard computer vision datasets in a fully supervised setting. The system removes the complexity of unlabeled data management while maintaining compatibility with the core training framework.

### Fully Supervised Data Pipeline Architecture

```mermaid
graph TB
    subgraph "Raw Dataset Files"
        A["cifar10-train.tfrecord"]
        B["cifar100-train.tfrecord"] 
        C["svhn-train.tfrecord"]
        D["svhn-extra.tfrecord"]
        E["stl10 files"]
    end
    
    subgraph "DataSetFS Class System"
        F["DataSetFS.creator()"]
        G["DataSetFS.__init__()"]
        H["DATASETS registry"]
    end
    
    subgraph "Data Processing Pipeline"
        I["data.dataset()"]
        J["parse_fn()"]
        K["augment functions"]
        L["data.memoize()"]
        M["compute_mean_std()"]
    end
    
    subgraph "Training Data Splits"
        N["train_labeled"]
        O["eval_labeled"] 
        P["valid"]
        Q["test"]
        R["train_unlabeled = None"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    F --> H
    
    G --> I
    I --> J
    J --> K
    K --> L
    L --> M
    
    G --> N
    G --> O
    G --> P
    G --> Q
    G --> R
    
    H --> S["fs_baseline.py"]
    H --> T["fs_mixup.py"]
```

Sources: [fully_supervised/lib/data.py:1-62]()

## DataSetFS Class

The `DataSetFS` class extends the base `data.DataSet` class to provide fully supervised dataset creation. Unlike the semi-supervised variants, it explicitly sets unlabeled data components to `None` and handles validation splitting differently.

### Class Structure and Creator Method

```mermaid
graph LR
    subgraph "DataSetFS.creator() Parameters"
        A["name"]
        B["train_files"]
        C["test_files"] 
        D["valid"]
        E["augment"]
        F["parse_fn"]
        G["do_memoize"]
        H["colors, nclass, height, width"]
    end
    
    subgraph "Processing Steps"
        I["File path resolution"]
        J["Memoization decision"]
        K["Parallel augmentation setup"]
        L["Mean/std computation"]
        M["Dataset creation"]
    end
    
    subgraph "Output DataSet"
        N["train_labeled"]
        O["train_unlabeled = None"]
        P["eval_labeled"]
        Q["eval_unlabeled = None"] 
        R["valid"]
        S["test"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> J
    E --> K
    F --> L
    G --> J
    H --> M
    
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N
    M --> O
    M --> P
    M --> Q
    M --> R
    M --> S
```

The creator method [fully_supervised/lib/data.py:24-48]() performs several key operations:

| Operation | Code Location | Purpose |
|-----------|---------------|---------|
| File path resolution | [fully_supervised/lib/data.py:27-28]() | Convert relative paths to absolute paths using `data.DATA_DIR` |
| Memoization setup | [fully_supervised/lib/data.py:29]() | Choose between memoized and non-memoized data loading |
| Parallel augmentation | [fully_supervised/lib/data.py:32]() | Calculate parallel augmentation based on available GPUs |
| Whitening computation | [fully_supervised/lib/data.py:34-37]() | Compute dataset mean and standard deviation for normalization |
| Validation splitting | [fully_supervised/lib/data.py:44]() | Take first `valid` samples for validation set |

Sources: [fully_supervised/lib/data.py:23-48]()

## Dataset Registry

The `DATASETS` dictionary provides pre-configured dataset definitions for common computer vision benchmarks. Each dataset is created with multiple validation split configurations.

### Dataset Configuration Table

| Dataset | Training Files | Test Files | Validation Splits | Augmentation Function | Special Parameters |
|---------|----------------|------------|-------------------|----------------------|-------------------|
| cifar10 | `cifar10-train.tfrecord` | `cifar10-test.tfrecord` | 1, 5000 | `augment_cifar10` | `nclass=10` |
| cifar100 | `cifar100-train.tfrecord` | `cifar100-test.tfrecord` | 1, 5000 | `augment_cifar10` | `nclass=100` |
| stl10 | [] | [] | 1, 5000 | `augment_stl10` | `height=96, width=96, do_memoize=False` |
| svhn | `svhn-train.tfrecord, svhn-extra.tfrecord` | `svhn-test.tfrecord` | 1, 5000 | `augment_svhn` | `do_memoize=False` |
| svhn_noextra | `svhn-train.tfrecord` | `svhn-test.tfrecord` | 1, 5000 | `augment_svhn` | `do_memoize=False` |

### Dataset Registry Structure

```mermaid
graph TB
    subgraph "DATASETS Registry"
        A["DATASETS = {}"]
    end
    
    subgraph "CIFAR Datasets"
        B["cifar10-1"]
        C["cifar10-5000"]
        D["cifar100-1"] 
        E["cifar100-5000"]
    end
    
    subgraph "SVHN Datasets"
        F["svhn-1"]
        G["svhn-5000"]
        H["svhn_noextra-1"]
        I["svhn_noextra-5000"]
    end
    
    subgraph "STL-10 Datasets"
        J["stl10-1"]
        K["stl10-5000"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> L["DataSetFS.creator()"]
    C --> L
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [fully_supervised/lib/data.py:51-61]()

## Data Processing Pipeline

The fully supervised data processing follows a simplified version of the core `libml.data` pipeline, removing unlabeled data handling while maintaining compatibility with the training framework.

### Processing Flow

```mermaid
flowchart TD
    A["TFRecord Files"] --> B["data.dataset()"]
    B --> C["parse_fn()"]
    C --> D["Dataset Splitting"]
    
    subgraph "Split Operations"
        E["dataset.skip(valid)"]
        F["dataset.take(valid)"]
        G["train_labeled.take(5000)"]
    end
    
    D --> E
    D --> F
    D --> G
    
    subgraph "Data Augmentation"
        H["augment function"]
        I["Parallel mapping"]
        J["para_augment calculation"]
    end
    
    E --> H
    H --> I
    J --> I
    
    subgraph "Normalization"
        K["compute_mean_std()"]
        L["Whitening application"]
    end
    
    I --> K
    K --> L
    
    subgraph "Final Dataset Components"
        M["train_labeled"]
        N["eval_labeled"]
        O["valid"]
        P["test"]
        Q["train_unlabeled = None"]
        R["eval_unlabeled = None"]
    end
    
    L --> M
    G --> N
    F --> O
    C --> P
    Q
    R
```

Key differences from semi-supervised data handling:

- **No unlabeled data**: `train_unlabeled` and `eval_unlabeled` are explicitly set to `None` [fully_supervised/lib/data.py:41,43]()
- **Simplified evaluation**: Uses `train_labeled.take(5000)` for evaluation instead of complex unlabeled evaluation [fully_supervised/lib/data.py:42]()
- **Direct validation splitting**: Uses `dataset.take(valid)` and `dataset.skip(valid)` for clean train/validation splits [fully_supervised/lib/data.py:33,44]()

Sources: [fully_supervised/lib/data.py:31-46]()

## Integration with Training

The fully supervised data handling integrates seamlessly with the training scripts through the `DATASETS` registry. Training scripts reference datasets by name and validation split size.

### Usage Examples

The data handling system is used in training scripts as shown in the experiment configurations:

```mermaid
graph LR
    subgraph "Training Scripts"
        A["fs_baseline.py"]
        B["fs_mixup.py"]
    end
    
    subgraph "Dataset Selection"
        C["--dataset=cifar10-1"]
        D["--dataset=cifar100-1"]
        E["--dataset=svhn-1"]
        F["--dataset=svhn_noextra-1"]
    end
    
    subgraph "DATASETS Registry Lookup"
        G["DATASETS['cifar10-1']"]
        H["DATASETS['cifar100-1']"]
        I["DATASETS['svhn-1']"]
        J["DATASETS['svhn_noextra-1']"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> C
    B --> E
    B --> F
    
    C --> G
    D --> H
    E --> I
    F --> J
```

The dataset names follow the pattern `{dataset_name}-{validation_size}`, where:
- Dataset names include `cifar10`, `cifar100`, `svhn`, `svhn_noextra`, `stl10`
- Validation sizes are typically `1` (minimal validation) or `5000` (standard validation)

Sources: [fully_supervised/runs/all.sh:18-33]()

## Configuration Parameters

The fully supervised data system supports several configuration parameters that control data processing behavior:

| Parameter | Type | Purpose | Default/Usage |
|-----------|------|---------|---------------|
| `FLAGS.shuffle` | int | Buffer size for dataset shuffling | Used in memoization [fully_supervised/lib/data.py:29]() |
| `FLAGS.para_augment` | int | Parallel augmentation multiplier | Multiplied by GPU count [fully_supervised/lib/data.py:32]() |
| `FLAGS.whiten` | bool | Enable dataset whitening | Controls mean/std computation [fully_supervised/lib/data.py:34]() |
| `do_memoize` | bool | Enable dataset memoization | Controls caching behavior [fully_supervised/lib/data.py:25,29]() |

The system automatically adapts to hardware configuration by computing parallel augmentation based on available GPUs using `utils.get_available_gpus()` [fully_supervised/lib/data.py:32]().

Sources: [fully_supervised/lib/data.py:25-37]()

---

# Page: Privacy Extensions

# Privacy Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json](data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json)
- [data/privacy/svhn_noisy_labels_gnmax_t200_ts_200_n_40_david_convention.json](data/privacy/svhn_noisy_labels_gnmax_t200_ts_200_n_40_david_convention.json)
- [privacy/runs/mixmatch.sh](privacy/runs/mixmatch.sh)

</details>



## Purpose and Scope

This document covers the privacy-preserving extensions to the MixMatch semi-supervised learning framework. These extensions implement differential privacy mechanisms and noisy label experiments to enable privacy-preserving machine learning while maintaining model performance. 

For information about the core MixMatch algorithm, see [MixMatch](#4.1). For baseline supervised learning approaches, see [Fully Supervised Baselines](#5).

## Privacy-Preserving MixMatch Implementation

The privacy extensions center around the `pr_mixmatch.py` module, which adapts the standard MixMatch algorithm to incorporate differential privacy guarantees. The implementation leverages noisy labels and specialized training procedures to protect individual data privacy while maintaining semi-supervised learning effectiveness.

### Experimental Configuration

The privacy experiments are configured through standardized shell scripts that ensure reproducible results across multiple runs. Each experiment configuration specifies dataset parameters, privacy budgets, and model hyperparameters.

```mermaid
graph TB
    subgraph "Privacy Experiment Pipeline"
        A["privacy/runs/mixmatch.sh"] --> B["pr_mixmatch.py"]
        B --> C["SVHN Dataset"]
        B --> D["Noisy Labels"]
        B --> E["Privacy Budget"]
        
        C --> F["Training Loop"]
        D --> F
        E --> F
        
        F --> G["experiments/privacy/"]
        G --> H["Model Checkpoints"]
        G --> I["Privacy Metrics"]
        G --> J["Accuracy Results"]
    end
    
    K["svhn_noisy_labels_gnmax_*.json"] --> D
```

**Experiment Configuration Pipeline**

Sources: [privacy/runs/mixmatch.sh:17-19]()

### Hyperparameter Configuration

The privacy experiments use specific hyperparameters optimized for privacy-utility tradeoffs:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `dataset` | `svhn200.0@138-1` | SVHN with 200 labeled samples |
| `beta` | `0.75` | MixUp interpolation parameter |
| `w_match` | `75` | Consistency loss weight |
| `runs` | `0-9` | Multiple experimental runs |

Sources: [privacy/runs/mixmatch.sh:18]()

## Noisy Labels System

The privacy framework incorporates a sophisticated noisy labels mechanism that provides differential privacy guarantees while preserving training signal. The system uses Gaussian Noise Max (GNMAX) techniques to add calibrated noise to label assignments.

### Noisy Label Data Structure

The noisy labels are stored in JSON format with specific naming conventions that encode the privacy parameters:

```mermaid
graph LR
    subgraph "Noisy Label File Structure"
        A["svhn_noisy_labels_gnmax"] --> B["_t200"]
        B --> C["_ts_150"] 
        C --> D["_n_40"]
        D --> E["_david_convention.json"]
    end
    
    subgraph "Parameters"
        F["Temperature: 200"]
        G["Training Steps: 150"]
        H["Noise Parameter: 40"]
        I["Labeling Convention"]
    end
    
    B --> F
    C --> G
    D --> H
    E --> I
```

**Noisy Labels Parameter Encoding**

### Label Assignment Strategy

The noisy labels follow a specific assignment strategy where:
- Valid labels are integers 0-9 representing SVHN digit classes
- Unlabeled samples are marked with `-1`
- Label noise is applied according to differential privacy constraints

| Label Type | Value Range | Count | Purpose |
|------------|-------------|-------|---------|
| Digit Labels | `0-9` | ~2,400 | Noisy supervised signals |
| Unlabeled | `-1` | ~4,800 | Semi-supervised learning |

Sources: [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json:1-7500]()

## Privacy Mechanisms

The privacy extensions implement multiple privacy-preserving techniques that work together to provide formal differential privacy guarantees.

### GNMAX Privacy Mechanism

The Gaussian Noise Max mechanism adds calibrated Gaussian noise to the model outputs before selecting the maximum response. This provides differential privacy while maintaining utility for semi-supervised learning.

```mermaid
flowchart TD
    subgraph "GNMAX Privacy Flow"
        A["Model Predictions"] --> B["Add Gaussian Noise"]
        B --> C["Apply Temperature Scaling"]
        C --> D["Select Maximum Response"]
        D --> E["Generate Noisy Labels"]
        
        F["Privacy Budget ε"] --> B
        G["Temperature t=200"] --> C
        H["Noise Parameter n=40"] --> B
    end
    
    E --> I["Training with Noisy Labels"]
    I --> J["Updated Model"]
    J --> A
```

**GNMAX Privacy Mechanism Flow**

### Privacy Budget Management

The system manages privacy budgets across multiple training iterations to ensure cumulative privacy guarantees. The privacy accounting tracks:

- Per-iteration privacy expenditure
- Cumulative privacy loss
- Composition bounds for multiple mechanisms

Sources: [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json:1]()

## Integration with Core Framework

The privacy extensions integrate seamlessly with the core MixMatch framework while adding privacy-specific components.

```mermaid
graph TB
    subgraph "Core MixMatch"
        A["mixmatch.py"]
        B["libml/data.py"]
        C["libml/train.py"]
    end
    
    subgraph "Privacy Extensions"  
        D["privacy/pr_mixmatch.py"]
        E["privacy/runs/mixmatch.sh"]
        F["data/privacy/*.json"]
    end
    
    subgraph "Shared Components"
        G["libml/models.py"]
        H["libml/layers.py"] 
        I["libml/utils.py"]
    end
    
    D --> A
    D --> G
    D --> H
    D --> I
    E --> D
    F --> D
    
    A --> B
    A --> C
    B --> G
    C --> H
```

**Privacy Extensions Architecture Integration**

### Training Pipeline Modifications

The privacy-aware training pipeline modifies the standard MixMatch training loop to incorporate:

- Noisy label handling
- Privacy budget tracking  
- Differential privacy mechanisms
- Privacy metric computation

The training outputs include both standard accuracy metrics and privacy-specific measurements to evaluate the privacy-utility tradeoff.

Sources: [privacy/runs/mixmatch.sh:17-19](), [data/privacy/svhn_noisy_labels_gnmax_t200_ts_150_n_40_david_convention.json:1-50]()

---

# Page: Ablation Studies

# Ablation Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ablation/ab_mixmatch.py](ablation/ab_mixmatch.py)

</details>



This document covers the ablation study framework implemented in the MixMatch repository, which enables systematic analysis of individual components within the MixMatch algorithm. The ablation system allows researchers to isolate and evaluate the contribution of specific techniques such as label guessing, mixup modes, exponential moving averages, and temperature sharpening.

For information about the core MixMatch algorithm implementation, see [MixMatch](#4.1). For details about the training framework that ablation studies build upon, see [Training Framework](#3.3).

## Purpose and Architecture

The ablation study system is implemented through the `AblationMixMatch` class, which extends the standard `MultiModel` framework to provide fine-grained control over algorithm components. This enables researchers to systematically evaluate which parts of MixMatch contribute most to its performance.

```mermaid
graph TD
    subgraph "Ablation Study System"
        AM["AblationMixMatch<br/>ab_mixmatch.py:33"]
        GL["guess_label()<br/>ab_mixmatch.py:38"]
        MODEL["model()<br/>ab_mixmatch.py:50"]
    end
    
    subgraph "Configurable Components"
        EMA["EMA Parameters<br/>use_ema_guess flag"]
        TEMP["Temperature Sharpening<br/>T parameter"]
        MIXMODE["Mixup Modes<br/>mixmode parameter"]
        WARMUP["Loss Warmup<br/>warmup_kimg parameter"]
    end
    
    subgraph "Core Framework Integration"
        MULTI["MultiModel<br/>libml/models.py"]
        MIXLAYER["MixMode<br/>libml/layers.py"]
        UTILS["Training Utils<br/>libml/utils.py"]
    end
    
    subgraph "Experiment Control"
        FLAGS["Command Line Flags<br/>ab_mixmatch.py:140-156"]
        DATASET["Dataset Loading<br/>DATASETS registry"]
        TRAIN["Training Loop<br/>model.train()"]
    end
    
    AM --> GL
    AM --> MODEL
    AM --> MULTI
    
    GL --> EMA
    GL --> TEMP
    MODEL --> MIXMODE
    MODEL --> WARMUP
    MODEL --> MIXLAYER
    
    FLAGS --> EMA
    FLAGS --> TEMP
    FLAGS --> MIXMODE
    FLAGS --> WARMUP
    
    FLAGS --> DATASET
    DATASET --> TRAIN
    AM --> TRAIN
    
    MODEL --> UTILS
```

**Sources:** [ablation/ab_mixmatch.py:1-157]()

## Key Ablation Parameters

The ablation framework provides several configurable parameters that allow researchers to isolate different aspects of the MixMatch algorithm:

| Parameter | Type | Purpose | Default | Code Reference |
|-----------|------|---------|---------|----------------|
| `use_ema_guess` | bool | Controls whether EMA parameters are used in label guessing | False | [ab_mixmatch.py:144]() |
| `T` | float | Temperature for softmax sharpening in label distribution | 0.5 | [ab_mixmatch.py:145]() |
| `mixmode` | enum | Specifies the mixup pattern (e.g., 'xxy.yxy') | 'xxy.yxy' | [ab_mixmatch.py:146]() |
| `w_match` | float | Weight for distribution matching loss | 100 | [ab_mixmatch.py:147]() |
| `warmup_kimg` | int | Warmup period for matching loss in kimg | 128 | [ab_mixmatch.py:148]() |
| `beta` | float | Beta distribution parameter for mixup | 0.5 | [ab_mixmatch.py:142]() |
| `ema` | float | Exponential moving average decay rate | 0.999 | [ab_mixmatch.py:141]() |

**Sources:** [ablation/ab_mixmatch.py:140-156]()

## Label Guessing Implementation

The `guess_label` method implements the core label guessing mechanism with configurable temperature sharpening:

```mermaid
flowchart TD
    START["Input: y (unlabeled data)<br/>classifier, T (temperature)"] --> FORWARD["Forward Pass<br/>logits_y = classifier(yi)"]
    FORWARD --> CONCAT["Concatenate Logits<br/>tf.concat(logits_y, 0)"]
    CONCAT --> SOFTMAX["Apply Softmax<br/>tf.nn.softmax(logits_y)"]
    SOFTMAX --> RESHAPE["Reshape & Average<br/>p_model_y mean"]
    RESHAPE --> SHARPEN["Temperature Sharpening<br/>tf.pow(p_model_y, 1/T)"]
    SHARPEN --> NORMALIZE["Normalize Distribution<br/>p_target /= sum"]
    NORMALIZE --> RETURN["Return EasyDict<br/>p_target, p_model"]
    
    subgraph "Configurable Aspects"
        TEMP_PARAM["T parameter<br/>ab_mixmatch.py:145"]
        EMA_CHOICE["EMA getter option<br/>use_ema_guess flag"]
    end
    
    SHARPEN -.-> TEMP_PARAM
    FORWARD -.-> EMA_CHOICE
```

The implementation differs from standard MixMatch by exposing the temperature parameter `T` and allowing choice between regular and EMA parameters for label guessing through the `use_ema_guess` flag.

**Sources:** [ablation/ab_mixmatch.py:38-48]()

## Training Loop Modifications

The `model` method implements the core training loop with ablation-specific modifications:

```mermaid
graph TD
    subgraph "Input Placeholders"
        X_IN["x_in: labeled data<br/>ab_mixmatch.py:52"]
        Y_IN["y_in: unlabeled data<br/>ab_mixmatch.py:53"] 
        L_IN["l_in: labels<br/>ab_mixmatch.py:54"]
    end
    
    subgraph "Configurable Processing"
        WARMUP_CALC["Warmup Calculation<br/>w_match scaling<br/>ab_mixmatch.py:56"]
        MIXMODE_SETUP["MixMode Setup<br/>configurable patterns<br/>ab_mixmatch.py:57"]
        EMA_SETUP["EMA Configuration<br/>exponential moving avg<br/>ab_mixmatch.py:61-63"]
    end
    
    subgraph "Label Processing"
        GUESS_CALL["Label Guessing<br/>self.guess_label()<br/>ab_mixmatch.py:66-67"]
        LABEL_PREP["Label Preparation<br/>one-hot encoding<br/>ab_mixmatch.py:69"]
    end
    
    subgraph "Mixup & Training"
        AUGMENT_CALL["Mixup Augmentation<br/>augment() call<br/>ab_mixmatch.py:70"]
        BATCH_PROCESS["Batch Processing<br/>interleave operations<br/>ab_mixmatch.py:75-83"]
        LOSS_CALC["Loss Calculation<br/>xe + l2u losses<br/>ab_mixmatch.py:85-88"]
    end
    
    X_IN --> MIXMODE_SETUP
    Y_IN --> MIXMODE_SETUP
    L_IN --> LABEL_PREP
    
    MIXMODE_SETUP --> WARMUP_CALC
    EMA_SETUP --> GUESS_CALL
    GUESS_CALL --> LABEL_PREP
    LABEL_PREP --> AUGMENT_CALL
    AUGMENT_CALL --> BATCH_PROCESS
    BATCH_PROCESS --> LOSS_CALC
```

**Sources:** [ablation/ab_mixmatch.py:50-108]()

## Integration with Core Framework

The `AblationMixMatch` class integrates with the core MixMatch framework while providing additional configurability:

```mermaid
classDiagram
    class MultiModel {
        +classifier()
        +dataset
        +step
        +train()
    }
    
    class AblationMixMatch {
        +augment() "disabled"
        +guess_label()
        +model()
        -use_ema_guess: bool
        -T: float
        -mixmode: str
        -w_match: float
        -warmup_kimg: int
    }
    
    class MixMode {
        +MODES: list
        +__call__()
    }
    
    class EasyDict {
        +p_target
        +p_model
    }
    
    MultiModel <|-- AblationMixMatch
    AblationMixMatch ..> MixMode : "uses"
    AblationMixMatch ..> EasyDict : "returns"
    
    note for AblationMixMatch "Extends MultiModel with\nconfigurable parameters\nfor ablation studies"
```

The `augment` method is explicitly disabled in the ablation version ([ab_mixmatch.py:35-36]()), as mixup augmentation is handled directly in the `model` method with configurable `MixMode` patterns.

**Sources:** [ablation/ab_mixmatch.py:33-48](), [ablation/ab_mixmatch.py:50-108]()

## Experiment Execution

The ablation system provides a complete experiment execution framework:

1. **Flag Definition**: Command-line flags control all ablation parameters ([ab_mixmatch.py:140-156]())
2. **Dataset Integration**: Uses the standard `DATASETS` registry for data loading ([ab_mixmatch.py:113]())  
3. **Model Instantiation**: Creates `AblationMixMatch` with specified parameters ([ab_mixmatch.py:115-134]())
4. **Training Execution**: Runs training with standard timing parameters ([ab_mixmatch.py:135]())

The system maintains compatibility with the standard MixMatch training infrastructure while providing the flexibility needed for systematic component analysis.

**Sources:** [ablation/ab_mixmatch.py:111-156]()

---

# Page: Experiment Management

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fully_supervised/runs/all.sh](fully_supervised/runs/all.sh)

</details>



This document covers the experiment management system for the MixMatch repository, including environment setup, dataset preparation, running experiments, monitoring training progress, and reproducing published results. For information about the core semi-supervised learning algorithms themselves, see [Semi-Supervised Learning Algorithms](#4). For details about the training framework infrastructure, see [Training Framework](#3.3).

## Purpose and Scope

The experiment management system provides a comprehensive framework for:
- Setting up the required environment and datasets
- Running reproducible experiments with standardized configurations
- Monitoring training progress and extracting results
- Reproducing the exact results published in research papers
- Managing semi-supervised data splits and privacy-aware experiments

## Environment Configuration

### Required Environment Variables

The experiment system relies on two critical environment variables that must be set before running any experiments:

| Variable | Purpose | Example |
|----------|---------|---------|
| `ML_DATA` | Root directory for all datasets | `/path/to/datasets` |
| `PYTHONPATH` | Include project root in Python path | `$PYTHONPATH:.` |

Sources: [README.md:9](), [README.md:69-73]()

### Dependency Management

The system uses a `requirements.txt` file to manage Python dependencies and requires specific system packages for image processing and GPU support.

```bash
# System dependencies
sudo apt install python3-dev python3-virtualenv python3-tk imagemagick

# Python environment setup
virtualenv -p python3 --system-site-packages env3
. env3/bin/activate
pip install -r requirements.txt
```

Sources: [README.md:11-18]()

## Dataset Preparation System

### Dataset Creation Workflow

```mermaid
flowchart TD
    A["ML_DATA Environment Variable"] --> B["scripts/create_datasets.py"]
    B --> C["Raw TFRecord Download"]
    C --> D["scripts/create_split.py"]
    D --> E["Semi-supervised Splits"]
    
    subgraph "Dataset Types"
        F["Standard Datasets<br/>(CIFAR-10, SVHN, STL-10)"]
        G["Privacy Datasets<br/>(SVHN variants)"]
    end
    
    E --> F
    E --> G
    
    subgraph "Split Configurations"
        H["Label Sizes<br/>(250, 500, 1000, 2000, 4000)"]
        I["Validation Sizes<br/>(1, 5000, 500 for STL-10)"]
        J["Random Seeds<br/>(1, 2, 3, 4, 5)"]
    end
    
    F --> H
    F --> I  
    F --> J
    
    K["$ML_DATA/SSL/ Directory Structure"]
    H --> K
    I --> K
    J --> K
```

Sources: [README.md:20-40](), [README.md:42-62]()

### Dataset Naming Convention

The system uses a standardized dataset naming convention: `{dataset}.{seed}@{labeled_size}-{validation_size}`

**Examples:**
- `cifar10.3@250-5000` - CIFAR-10 with seed 3, 250 labeled samples, 5000 validation samples
- `svhn.1@1000-1` - SVHN with seed 1, 1000 labeled samples, 1 validation sample
- `stl10.2@1000-500` - STL-10 with seed 2, 1000 labeled samples, 500 validation samples

Sources: [README.md:77-81](), [README.md:88-107]()

## Experiment Execution System

### Command Structure and Flags

```mermaid
flowchart LR
    A["CUDA_VISIBLE_DEVICES"] --> B["python mixmatch.py"]
    B --> C["Core Flags"]
    B --> D["Architecture Flags"] 
    B --> E["Training Flags"]
    B --> F["Dataset Flags"]
    
    subgraph "Core Configuration"
        C --> G["--train_dir<br/>experiments/"]
        C --> H["--dataset<br/>cifar10.3@250-5000"]
    end
    
    subgraph "Model Architecture"
        D --> I["--filters<br/>32, 135"]
        D --> J["--arch<br/>resnet (default)"]
    end
    
    subgraph "Training Parameters"
        E --> K["--w_match<br/>75"]
        E --> L["--beta<br/>0.75"]
        E --> M["--lr<br/>0.002"]
        E --> N["--wd<br/>0.02"]
    end
    
    subgraph "Output Management"
        F --> O["experiments/ Directory"]
        F --> P["TensorBoard Logs"]
        F --> Q["Model Checkpoints"]
    end
```

Sources: [README.md:77-81]()

### Example Experiment Commands

**Basic MixMatch Training:**
```bash
CUDA_VISIBLE_DEVICES=0 python mixmatch.py --filters=32 --dataset=cifar10.3@250-5000 --w_match=75 --beta=0.75
```

**Fully Supervised Baselines:**
```bash
python fully_supervised/fs_baseline.py --train_dir experiments/fs --dataset=cifar10-1 --wd=0.02 --smoothing=0.001
python fully_supervised/fs_mixup.py --train_dir experiments/fs --dataset=cifar10-1 --filters=135
```

Sources: [README.md:77-81](), [fully_supervised/runs/all.sh:18-33]()

## Monitoring and Evaluation

### Training Progress Monitoring

The system integrates with TensorBoard for real-time monitoring of training metrics:

```bash
tensorboard.sh --port 6007 --logdir experiments/
```

The default training directory `experiments/` contains structured subdirectories for each experiment configuration.

Sources: [README.md:110-117]()

### Accuracy Extraction System

```mermaid
flowchart TD
    A["Training Completion"] --> B["scripts/extract_accuracy.py"]
    B --> C["Last 20 Checkpoints"]
    C --> D["Median Accuracy Calculation"]
    D --> E["stats/accuracy.json"]
    
    subgraph "Accuracy Extraction Process"
        F["Model Directory Path"]
        G["Experiment Configuration<br/>(archresnet_batch64_beta0.75...)"]
        H["JSON Output Format"]
    end
    
    B --> F
    F --> G
    G --> H
    H --> E
```

**Example Usage:**
```bash
./scripts/extract_accuracy.py experiments/compare/cifar10.3@250-5000/MixMatch_archresnet_batch64_beta0.75_ema0.999_filters32_lr0.002_nclass10_repeat4_scales3_w_match75.0_wd0.02
```

This creates a `stats/accuracy.json` file containing the median accuracy of the last 20 checkpoints, following the evaluation methodology used in the paper.

Sources: [README.md:119-128]()

## Reproducible Research System

### Run Scripts Architecture  

The repository includes a comprehensive set of shell scripts in the `runs/` directory that contain the exact hyperparameters and commands needed to reproduce published results:

| Script Category | Purpose | Location |
|----------------|---------|----------|
| Main SSL Algorithms | MixMatch, Mean Teacher, ICT, Pi Model | `runs/*.sh` |
| Fully Supervised Baselines | Standard and Mixup baselines | `fully_supervised/runs/*.sh` |
| Privacy Extensions | Privacy-preserving experiments | `privacy/runs/*.sh` |
| Ablation Studies | Component analysis experiments | Various `runs/` subdirectories |

**Example Run Script Structure:**
```bash
# Fully supervised baselines (from fully_supervised/runs/all.sh)
python fully_supervised/fs_baseline.py --train_dir experiments/fs --dataset=cifar10-1 --wd=0.02 --smoothing=0.001
python fully_supervised/fs_mixup.py --train_dir experiments/fs --dataset=cifar10-1 --filters=135
```

Sources: [README.md:130-132](), [fully_supervised/runs/all.sh:17-33]()

### Paper Results Reproduction

The system provides exact reproducibility through:

1. **Standardized Hyperparameters**: All run scripts contain the precise parameter values used in published experiments
2. **Deterministic Data Splits**: Fixed random seeds (1-5) ensure consistent train/validation splits
3. **Consistent Evaluation**: The `extract_accuracy.py` script implements the same median-of-last-20-checkpoints evaluation used in papers
4. **Environment Reproducibility**: Locked dependency versions and environment setup instructions

Sources: [README.md:130-132]()

## Privacy-Aware Experiment Extensions

### Privacy Dataset Management

The system includes specialized dataset creation for privacy experiments with custom labeled set sizes:

```bash
# Privacy dataset creation
CUDA_VISIBLE_DEVICES= ./privacy/scripts/create_datasets.py

# Specialized split sizes for privacy analysis
for size in 27 38 77 156 355 671 867; do
    CUDA_VISIBLE_DEVICES= ./privacy/scripts/create_split.py --size=$size $ML_DATA/SSL/svhn500 $ML_DATA/svhn500-train.tfrecord &
done
```

**Privacy Dataset Variants:**
- `svhn500` - Limited to 500 total samples
- `svhn300` - Limited to 300 total samples  
- `svhn200` - Limited to 200 total samples
- `svhn200s150` - 200 samples with 150 seed configuration

Sources: [README.md:42-62]()

### Integration with Main Framework

Privacy experiments utilize the same core infrastructure (training framework, model architectures, evaluation system) while providing specialized data splits and run configurations optimized for privacy-preserving scenarios.

Sources: [README.md:42-62]()

---

# Page: Project Infrastructure

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [libml/__init__.py](libml/__init__.py)

</details>



This document covers the organizational and structural aspects of the MixMatch repository, including project layout, licensing, contribution guidelines, and development environment setup. For information about running experiments and reproducing results, see [Experiment Management](#8). For installation and basic setup instructions, see [Getting Started](#2).

## Project Structure

The MixMatch repository follows a modular organization that separates core library code, algorithm implementations, experiment scripts, and supporting infrastructure.

### Directory Layout

```mermaid
graph TD
    ROOT["mixmatch/"] --> LIBML["libml/"]
    ROOT --> RUNS["runs/"]
    ROOT --> PRIVACY["privacy/"]
    ROOT --> FS["fully_supervised/"]
    ROOT --> EXPERIMENTS["experiments/"]
    ROOT --> CONFIGS[".gitignore, LICENSE, CONTRIBUTING.md"]
    
    LIBML --> LIBCORE["Core Framework Files"]
    LIBCORE --> DATA["data.py"]
    LIBCORE --> MODELS["models.py"] 
    LIBCORE --> TRAIN["train.py"]
    LIBCORE --> UTILS["utils.py"]
    LIBCORE --> LAYERS["layers.py"]
    LIBCORE --> DATAPAIR["data_pair.py"]
    
    RUNS --> SHELLSCRIPTS["Experiment Shell Scripts"]
    SHELLSCRIPTS --> CIFAR["cifar10.sh"]
    SHELLSCRIPTS --> SVHN["svhn.sh"]
    SHELLSCRIPTS --> STL["stl10.sh"]
    
    PRIVACY --> PRIVACYRUNS["privacy/runs/"]
    PRIVACYRUNS --> PRIVACYSCRIPTS["Privacy Experiment Scripts"]
    
    FS --> FSLIB["fully_supervised/lib/"]
    FSLIB --> FSTRAIN["train.py"]
    
    EXPERIMENTS --> EXPDATA["Generated Experiment Data"]
    EXPDATA --> CHECKPOINTS["Model Checkpoints"]
    EXPDATA --> LOGS["TensorBoard Logs"]
    EXPDATA --> RESULTS["Result Statistics"]
```

**Sources:** [.gitignore:1-7]()

### Core Infrastructure Files

The repository includes several key infrastructure files that define project governance and development workflow:

| File | Purpose | Key Contents |
|------|---------|-------------|
| `LICENSE` | Legal framework | Apache License 2.0 terms |
| `CONTRIBUTING.md` | Contribution process | CLA requirements, code review process |
| `.gitignore` | Version control | Excludes `*.pyc`, `.idea`, `experiments/`, `3rdparty/`, `gpumux/` |
| `libml/__init__.py` | Package initialization | Copyright header template |

**Sources:** [LICENSE:1-203](), [CONTRIBUTING.md:1-29](), [.gitignore:1-7](), [libml/__init__.py:1-14]()

## Licensing Framework

The project operates under the Apache License 2.0, which provides broad permissions for use, modification, and distribution while maintaining copyright protection.

### Copyright Structure

```mermaid
graph LR
    APACHE["Apache License 2.0"] --> PERMISSIONS["Permissions"]
    APACHE --> CONDITIONS["Conditions"]
    APACHE --> LIMITATIONS["Limitations"]
    
    PERMISSIONS --> USE["Commercial Use"]
    PERMISSIONS --> MODIFY["Modification"]
    PERMISSIONS --> DISTRIBUTE["Distribution"]
    PERMISSIONS --> SUBLICENSE["Sublicensing"]
    
    CONDITIONS --> INCLUDE_LICENSE["Include License"]
    CONDITIONS --> INCLUDE_COPYRIGHT["Include Copyright"]
    CONDITIONS --> DOCUMENT_CHANGES["Document Changes"]
    
    LIMITATIONS --> LIABILITY["No Liability"]
    LIMITATIONS --> WARRANTY["No Warranty"]
    LIMITATIONS --> TRADEMARK["No Trademark Rights"]
```

Each source file in the `libml/` package includes a standardized copyright header:

```python
# Copyright 2019 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
```

**Sources:** [LICENSE:1-203](), [libml/__init__.py:1-14]()

## Contributing Process

The project follows Google's standard open source contribution workflow with specific requirements for code review and legal compliance.

### Contribution Workflow

```mermaid
flowchart TD
    START["Contributor"] --> CLA_CHECK{"CLA Signed?"}
    CLA_CHECK -->|No| SIGN_CLA["Sign CLA at cla.developers.google.com"]
    CLA_CHECK -->|Yes| FORK["Fork Repository"]
    SIGN_CLA --> FORK
    
    FORK --> BRANCH["Create Feature Branch"]
    BRANCH --> DEVELOP["Implement Changes"]
    DEVELOP --> TEST["Run Tests"]
    TEST --> COMMIT["Commit Changes"]
    COMMIT --> PUSH["Push to Fork"]
    PUSH --> PR["Create Pull Request"]
    
    PR --> REVIEW["Code Review Process"]
    REVIEW --> APPROVED{"Approved?"}
    APPROVED -->|No| REVISE["Address Feedback"]
    REVISE --> REVIEW
    APPROVED -->|Yes| MERGE["Merge to Main"]
    
    MERGE --> GUIDELINES["Follow Community Guidelines"]
    GUIDELINES --> END["Contribution Complete"]
```

### Key Requirements

1. **Contributor License Agreement (CLA)**: All contributors must sign Google's CLA before any contributions can be accepted
2. **Code Review**: All submissions require review via GitHub pull requests
3. **Community Guidelines**: Must follow [Google's Open Source Community Guidelines](https://opensource.google.com/conduct/)

The CLA system handles copyright retention while granting Google permission to use and redistribute contributions as part of the project.

**Sources:** [CONTRIBUTING.md:1-29]()

## Development Environment

### Version Control Configuration

The `.gitignore` file excludes several categories of files to maintain a clean repository:

- **Build Artifacts**: `*.pyc` (compiled Python bytecode), `*.iml` (IntelliJ module files)
- **IDE Configuration**: `.idea` (IntelliJ IDEA configuration directory)
- **Generated Content**: `experiments/` (experiment outputs), `3rdparty/` (third-party dependencies)
- **External Tools**: `gpumux/` (GPU multiplexing utilities)

This configuration ensures that only source code and essential configuration files are tracked in version control, while generated data and local development artifacts remain excluded.

**Sources:** [.gitignore:1-7]()

### Package Structure

The `libml` package serves as the core library with a minimal `__init__.py` that establishes the copyright framework:

```python
# Copyright 2019 Google LLC
# Licensed under the Apache License, Version 2.0
```

This pattern is replicated across all source files in the library, ensuring consistent licensing attribution throughout the codebase.

**Sources:** [libml/__init__.py:1-14]()

## Project Governance

### Open Source Model

The MixMatch project operates as a Google Research open source release, following established patterns for academic research code:

- **Research Focus**: Designed primarily for reproducing and extending published research results
- **Community Contributions**: Welcomes external contributions through the standard GitHub workflow
- **Maintenance Model**: Maintained primarily by Google Research team with community input

### Quality Assurance

The project employs several mechanisms to maintain code quality:

- **Mandatory Code Review**: All changes require review before merging
- **Legal Compliance**: CLA requirement ensures proper copyright handling
- **Community Standards**: Adherence to Google's open source community guidelines

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:1-203]()