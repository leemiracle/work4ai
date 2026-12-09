<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 5 Dataset Management · fetched 2026-11-28 -->

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/datasets/registry.py](src/datasets/registry.py)

</details>



This document provides an overview of the dataset management subsystem in the task_vectors repository. The dataset management system provides a standardized interface for loading, preprocessing, and accessing multiple computer vision datasets used for task vector creation and evaluation.

**Scope**: This page covers the high-level architecture and interaction patterns of the dataset subsystem. For detailed information on specific components, see:
- [Dataset Registry](#5.1) - The central registration and instantiation system
- [Common Dataset Utilities](#5.2) - Shared utilities including feature caching and custom dataset classes
- [Supported Datasets](#5.3) - Complete list of available datasets with their characteristics
- [Text Templates for Zero-Shot Classification](#5.4) - Dataset-specific text prompts for building classification heads

**Sources:** [src/datasets/registry.py:1-101](), [src/datasets/common.py:1-139]()

## System Overview

The dataset management subsystem implements a **registry pattern** that decouples dataset selection from dataset implementation. This enables the training and evaluation pipelines to work with any dataset through a uniform interface without requiring code changes when adding new datasets.

The system serves three primary functions:

1. **Dataset Registration and Discovery**: A central registry maps dataset names to implementation classes
2. **Standardized Data Access**: All datasets expose consistent interfaces (`train_loader`, `test_loader`, `classnames`)
3. **Performance Optimization**: Feature caching and pre-extraction mechanisms accelerate repeated experiments

**Sources:** [src/datasets/registry.py:22-24](), [src/datasets/registry.py:83-100]()

## Architecture and Components

The following diagram illustrates the core components of the dataset management system and how they relate to each other:

```mermaid
graph TB
    subgraph "Registry Layer"
        registry["registry dict<br/>(dataset_name → class)"]
        get_dataset["get_dataset()<br/>function"]
        GenericDataset["GenericDataset<br/>base class"]
    end
    
    subgraph "Dataset Implementations"
        CIFAR10["CIFAR10 class"]
        CIFAR100["CIFAR100 class"]
        MNIST["MNIST class"]
        ImageNet["ImageNet class"]
        Cars["Cars class"]
        DTD["DTD class"]
        EuroSAT["EuroSAT class"]
        GTSRB["GTSRB class"]
        RESISC45["RESISC45 class"]
        STL10["STL10 class"]
        SVHN["SVHN class"]
        SUN397["SUN397 class"]
    end
    
    subgraph "Common Utilities"
        ImageFolderWithPaths["ImageFolderWithPaths<br/>extends ImageFolder"]
        FeatureDataset["FeatureDataset<br/>cached features"]
        SubsetSampler["SubsetSampler<br/>index sampling"]
        get_features["get_features()<br/>feature extraction + caching"]
        get_dataloader["get_dataloader()<br/>loader factory"]
    end
    
    subgraph "Standard Interface"
        train_loader["train_loader<br/>DataLoader"]
        test_loader["test_loader<br/>DataLoader"]
        classnames["classnames<br/>list[str]"]
    end
    
    registry --> get_dataset
    get_dataset --> GenericDataset
    
    GenericDataset --> CIFAR10
    GenericDataset --> CIFAR100
    GenericDataset --> MNIST
    GenericDataset --> ImageNet
    GenericDataset --> Cars
    GenericDataset --> DTD
    GenericDataset --> EuroSAT
    GenericDataset --> GTSRB
    GenericDataset --> RESISC45
    GenericDataset --> STL10
    GenericDataset --> SVHN
    GenericDataset --> SUN397
    
    CIFAR10 --> train_loader
    CIFAR10 --> test_loader
    CIFAR10 --> classnames
    
    ImageFolderWithPaths -.used by.-> Cars
    ImageFolderWithPaths -.used by.-> DTD
    ImageFolderWithPaths -.used by.-> SUN397
    
    get_features --> FeatureDataset
    FeatureDataset --> get_dataloader
    get_dataloader --> train_loader
    get_dataloader --> test_loader
```

**Sources:** [src/datasets/registry.py:9-24](), [src/datasets/registry.py:27-34](), [src/datasets/common.py:16-24](), [src/datasets/common.py:26-48](), [src/datasets/common.py:120-131]()

## Dataset Registry Pattern

The registry pattern implementation consists of three key components:

### Registry Dictionary

The `registry` dictionary maps string names to dataset classes using Python's introspection capabilities:

```python
registry = {
    name: obj for name, obj in inspect.getmembers(sys.modules[__name__], inspect.isclass)
}
```

This automatically registers all classes imported into the registry module, eliminating manual registration code.

**Sources:** [src/datasets/registry.py:22-24]()

### GenericDataset Base Class

All dataset implementations inherit from or conform to the `GenericDataset` interface, which defines the contract:

| Attribute | Type | Description |
|-----------|------|-------------|
| `train_dataset` | `torch.utils.data.Dataset` | Raw training dataset |
| `train_loader` | `torch.utils.data.DataLoader` | Training data loader with batching |
| `test_dataset` | `torch.utils.data.Dataset` | Raw test/validation dataset |
| `test_loader` | `torch.utils.data.DataLoader` | Test data loader with batching |
| `classnames` | `list[str]` | Human-readable class names for zero-shot classification |

**Sources:** [src/datasets/registry.py:27-34]()

### get_dataset() Factory Function

The `get_dataset()` function serves as the primary entry point for dataset instantiation:

```python
get_dataset(dataset_name, preprocess, location, batch_size=128, 
            num_workers=16, val_fraction=0.1, max_val_samples=5000)
```

This function:
1. Resolves dataset names (including `Val` suffix for validation splits)
2. Retrieves the corresponding class from the registry
3. Instantiates the dataset with provided parameters
4. Optionally creates train/val splits for datasets with `Val` suffix

**Sources:** [src/datasets/registry.py:83-100]()

## Common Utilities

The `src/datasets/common.py` module provides shared functionality used across multiple dataset implementations. The following diagram maps the utility functions to their specific roles:

```mermaid
graph LR
    subgraph "Data Loading"
        ImageFolder["torchvision.datasets.ImageFolder"]
        ImageFolderWithPaths["ImageFolderWithPaths<br/>__getitem__ returns dict"]
        SubsetSampler["SubsetSampler<br/>samples by index"]
    end
    
    subgraph "Feature Extraction"
        get_features_helper["get_features_helper()<br/>extract features from loader"]
        get_features["get_features()<br/>with caching logic"]
        cache_dir["cache_dir/{dataset}/{split}/<br/>*.pt files"]
    end
    
    subgraph "Feature Dataset"
        FeatureDataset["FeatureDataset<br/>pre-computed features"]
        get_dataloader["get_dataloader()<br/>returns FeatureDataset loader<br/>or original loader"]
    end
    
    subgraph "Batch Processing"
        maybe_dictionarize["maybe_dictionarize()<br/>normalizes batch format"]
    end
    
    ImageFolder --> ImageFolderWithPaths
    
    ImageFolderWithPaths -.provides.-> get_features_helper
    get_features_helper --> get_features
    get_features -.reads/writes.-> cache_dir
    get_features --> FeatureDataset
    
    FeatureDataset --> get_dataloader
    SubsetSampler -.used with.-> get_dataloader
    
    get_features_helper --> maybe_dictionarize
```

**Sources:** [src/datasets/common.py:16-48](), [src/datasets/common.py:64-117](), [src/datasets/common.py:120-139]()

### Key Utility Classes and Functions

**ImageFolderWithPaths** [src/datasets/common.py:26-48]()  
Extends `torchvision.datasets.ImageFolder` to return dictionaries instead of tuples:
- Returns `{'images': tensor, 'labels': int, 'image_paths': str}`
- Supports label noise injection via `flip_label_prob` parameter
- Used by datasets stored in directory hierarchies (Cars, DTD, SUN397)

**SubsetSampler** [src/datasets/common.py:16-24]()  
Custom sampler that yields specific indices, used for creating train/validation splits without copying data.

**maybe_dictionarize()** [src/datasets/common.py:50-61]()  
Normalizes batch format by converting tuples to dictionaries with standard keys (`images`, `labels`, `metadata`).

**get_features()** [src/datasets/common.py:94-117]()  
Core feature extraction function with intelligent caching:
- Checks for cached features at `{cache_dir}/{dataset_name}/{split}/`
- If cache miss, extracts features using `get_features_helper()`
- Saves extracted features as `.pt` files for future use
- Returns dictionary with keys: `features`, `labels`, and other dataset-specific metadata

**FeatureDataset** [src/datasets/common.py:120-131]()  
PyTorch Dataset wrapper for pre-computed features, eliminating repeated feature extraction during fine-tuning experiments.

**get_dataloader()** [src/datasets/common.py:133-139]()  
Factory function that returns either:
- A `FeatureDataset` loader if an `image_encoder` is provided (for cached features)
- The original dataset's loader if no encoder is provided (for end-to-end training)

**Sources:** [src/datasets/common.py:1-139]()

## Feature Caching System

The feature caching system significantly accelerates experimentation by eliminating redundant forward passes through frozen image encoders. The following sequence diagram shows the caching logic:

```mermaid
sequenceDiagram
    participant Caller
    participant get_features
    participant FileSystem as "cache_dir/<br/>dataset/split/"
    participant get_features_helper
    participant ImageEncoder
    
    Caller->>get_features: get_features(is_train, encoder, dataset, device)
    
    alt cache_dir exists
        get_features->>FileSystem: glob(cache_dir/*)
        
        alt cached files found
            FileSystem-->>get_features: [features.pt, labels.pt, ...]
            loop for each cached file
                get_features->>FileSystem: torch.load(file)
                FileSystem-->>get_features: tensor data
            end
            get_features-->>Caller: cached data dict
        else no cached files
            get_features->>get_features_helper: extract features
            get_features_helper->>ImageEncoder: forward pass on batches
            ImageEncoder-->>get_features_helper: feature tensors
            get_features_helper-->>get_features: all_data dict
            
            loop for each data key
                get_features->>FileSystem: torch.save(data[key], cache_dir/key.pt)
            end
            
            get_features-->>Caller: fresh data dict
        end
    else no cache_dir
        get_features->>get_features_helper: extract features (no caching)
        get_features_helper->>ImageEncoder: forward pass on batches
        ImageEncoder-->>get_features_helper: feature tensors
        get_features_helper-->>get_features: all_data dict
        get_features-->>Caller: fresh data dict
    end
```

**Cache Directory Structure:**
```
{cache_dir}/
├── CIFAR10/
│   ├── train/
│   │   ├── features.pt
│   │   └── labels.pt
│   └── val/
│       ├── features.pt
│       └── labels.pt
├── ImageNet/
│   └── train/
│       ├── features.pt
│       ├── labels.pt
│       └── image_paths.pt
└── ...
```

**Sources:** [src/datasets/common.py:94-117](), [src/datasets/common.py:64-91]()

## Integration with Training and Evaluation Pipelines

The dataset management system integrates with the broader task vector workflow through well-defined interfaces:

```mermaid
flowchart TD
    subgraph "Pipeline Entry Points"
        finetune["finetune()<br/>src/finetune.py"]
        evaluate["evaluate()<br/>src/eval.py"]
    end
    
    subgraph "Dataset Resolution"
        args["args.train_dataset<br/>args.eval_datasets"]
        get_dataset_call["get_dataset(dataset_name, ...)"]
    end
    
    subgraph "Dataset System"
        registry_lookup["registry[dataset_name]"]
        dataset_instance["Dataset instance<br/>with loaders"]
    end
    
    subgraph "Usage Patterns"
        direct_loader["Use dataset.train_loader<br/>dataset.test_loader directly"]
        feature_loader["Use get_dataloader()<br/>with encoder for caching"]
    end
    
    subgraph "Model Training/Eval"
        training_loop["Training loop<br/>iterates over batches"]
        eval_loop["Evaluation loop<br/>iterates over batches"]
    end
    
    finetune --> args
    evaluate --> args
    
    args --> get_dataset_call
    get_dataset_call --> registry_lookup
    registry_lookup --> dataset_instance
    
    dataset_instance --> direct_loader
    dataset_instance --> feature_loader
    
    direct_loader --> training_loop
    feature_loader --> training_loop
    
    dataset_instance --> eval_loop
```

**Sources:** [src/datasets/registry.py:83-100](), [src/datasets/common.py:133-139]()

### Usage in Fine-tuning

During fine-tuning, the pipeline:
1. Calls `get_dataset(args.train_dataset, ...)` to obtain the training dataset
2. Optionally uses `get_dataloader()` with an `image_encoder` for feature caching
3. Iterates over `train_loader` for gradient updates
4. Evaluates on `test_loader` periodically

### Usage in Evaluation

During evaluation, the pipeline:
1. Iterates over `args.eval_datasets` (can be multiple datasets)
2. For each dataset, calls `get_dataset(dataset_name, ...)`
3. Runs inference on `test_loader`
4. Collects accuracy metrics

This separation allows task vectors to be evaluated on datasets different from those used for fine-tuning, enabling cross-task generalization analysis.

**Sources:** [src/datasets/registry.py:83-100](), [src/datasets/common.py:133-139]()

## Validation Split Creation

The system supports automatic train/validation splitting for datasets that don't provide separate validation sets. This is accomplished through the `Val` suffix convention:

```python
# Requesting 'MNISTVal' automatically creates train/val split from MNIST
dataset = get_dataset('MNISTVal', preprocess, location, 
                      val_fraction=0.1, max_val_samples=5000)
```

The `split_train_into_train_val()` function [src/datasets/registry.py:36-80]():
1. Computes validation size as `min(train_size * val_fraction, max_val_samples)`
2. Uses `torch.utils.data.random_split()` with a seeded generator for reproducibility
3. Creates a new dataset class dynamically with split train/val loaders
4. Preserves the original `classnames` attribute

**Split Logic:**
- `val_size = min(int(total_size * val_fraction), max_val_samples)`
- Default: 10% of training data, capped at 5000 samples
- Deterministic splitting using `seed=0` for reproducibility

**Sources:** [src/datasets/registry.py:36-80](), [src/datasets/registry.py:83-93]()

## Dataset Attributes and Batch Format

All datasets in the system expose a consistent interface, but batch formats may vary depending on the underlying implementation:

### Standard Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `train_dataset` | `Dataset` | Underlying PyTorch dataset for training data |
| `train_loader` | `DataLoader` | Batched training data with shuffling |
| `test_dataset` | `Dataset` | Underlying PyTorch dataset for test data |
| `test_loader` | `DataLoader` | Batched test data without shuffling |
| `classnames` | `list[str]` | Human-readable class labels for zero-shot classification |

### Batch Formats

After normalization by `maybe_dictionarize()` [src/datasets/common.py:50-61](), all batches are dictionaries with standard keys:

| Key | Type | Always Present | Description |
|-----|------|----------------|-------------|
| `images` | `Tensor[B, C, H, W]` | Yes | Batch of preprocessed images |
| `labels` | `Tensor[B]` or `LongTensor[B]` | Yes | Integer class labels |
| `metadata` | varies | No | Optional metadata (e.g., domain labels) |
| `image_paths` | `list[str]` | No | File paths (from `ImageFolderWithPaths`) |

When using `FeatureDataset` [src/datasets/common.py:120-131](), batches contain pre-computed features:

| Key | Type | Description |
|-----|------|-------------|
| `features` | `Tensor[B, D]` | Pre-computed feature vectors from image encoder |
| `labels` | `Tensor[B]` | Integer class labels |
| Other keys | varies | Dataset-specific metadata preserved from original |

**Sources:** [src/datasets/registry.py:27-34](), [src/datasets/common.py:50-61](), [src/datasets/common.py:120-131]()

## Summary

The dataset management system provides a flexible, performant infrastructure for working with multiple computer vision datasets. Key design principles include:

1. **Uniformity**: All datasets expose consistent interfaces (`train_loader`, `test_loader`, `classnames`)
2. **Extensibility**: The registry pattern enables easy addition of new datasets without modifying core code
3. **Performance**: Feature caching eliminates redundant computation in fine-tuning experiments
4. **Flexibility**: Support for validation splits, custom samplers, and multiple batch formats

For implementation details on specific components, refer to the sub-pages:
- [Dataset Registry](#5.1) - Registry implementation and dataset instantiation
- [Common Dataset Utilities](#5.2) - Shared utilities and helper functions
- [Supported Datasets](#5.3) - Individual dataset implementations and characteristics
- [Text Templates for Zero-Shot Classification](#5.4) - Template definitions for classification heads

**Sources:** [src/datasets/registry.py:1-101](), [src/datasets/common.py:1-139]()

---

