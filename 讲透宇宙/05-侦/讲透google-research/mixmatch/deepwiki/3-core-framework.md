<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/mixmatch · page 3 Core Framework · fetched 2026-11-24 -->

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

