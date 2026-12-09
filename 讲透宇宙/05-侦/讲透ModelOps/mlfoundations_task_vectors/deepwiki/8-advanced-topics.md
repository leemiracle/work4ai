<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/task_vectors · page 8 Advanced Topics · fetched 2026-11-28 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datasets/common.py](src/datasets/common.py)
- [src/modeling.py](src/modeling.py)

</details>



This page covers advanced features and optimization techniques in the task_vectors repository. Topics include feature caching for accelerated training, multi-head classifiers for handling multiple tasks simultaneously, and guidance for extending the system with custom datasets. For basic usage of task vectors and arithmetic operations, see [Core Concepts](#3). For standard dataset management, see [Dataset Management](#5).

---

## Feature Caching and Optimization

The repository implements a feature caching system to avoid redundant feature extraction during training and evaluation. When training classification heads on top of frozen image encoders, extracting features repeatedly is computationally expensive. The caching system extracts features once and persists them to disk for reuse.

### Feature Caching Architecture

```mermaid
flowchart TB
    subgraph "Dataset Loading"
        DS["Dataset<br/>(e.g., CIFAR10)"]
        DL["DataLoader"]
    end
    
    subgraph "Feature Extraction Decision"
        CHECK{"Cache exists<br/>at cache_dir?"}
        ENCODER["ImageEncoder.forward()"]
        HELPER["get_features_helper()"]
    end
    
    subgraph "Cache Storage"
        CACHE_DIR["cache_dir/<br/>DatasetName/<br/>train|val/"]
        FEAT_FILE["features.pt"]
        LABEL_FILE["labels.pt"]
        META_FILE["metadata.pt"]
    end
    
    subgraph "Feature Dataset"
        FD["FeatureDataset"]
        FD_LOADER["Cached DataLoader"]
    end
    
    subgraph "Training"
        HEAD["ClassificationHead"]
        OPT["Optimizer"]
    end
    
    DS --> DL
    DL --> CHECK
    
    CHECK -->|"No cache"| ENCODER
    CHECK -->|"Cache exists"| FD
    
    ENCODER --> HELPER
    HELPER -->|"Extract features<br/>with torch.no_grad()"| CACHE_DIR
    
    CACHE_DIR --> FEAT_FILE
    CACHE_DIR --> LABEL_FILE
    CACHE_DIR --> META_FILE
    
    FEAT_FILE --> FD
    LABEL_FILE --> FD
    META_FILE --> FD
    
    FD --> FD_LOADER
    FD_LOADER --> HEAD
    HEAD --> OPT
```

**Feature Caching Workflow**

**Sources:** [src/datasets/common.py:94-118](), [src/datasets/common.py:120-131](), [src/datasets/common.py:133-139]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `get_features()` | Main caching coordinator; checks for cached features and either loads or extracts them | [src/datasets/common.py:94-118]() |
| `get_features_helper()` | Performs actual feature extraction with DataParallel support | [src/datasets/common.py:64-92]() |
| `FeatureDataset` | Wraps cached features as a PyTorch `Dataset` | [src/datasets/common.py:120-131]() |
| `get_dataloader()` | Factory function that returns either cached or standard dataloader | [src/datasets/common.py:133-139]() |
| `ImageEncoder.cache_dir` | Directory path for storing/loading cached features | [src/modeling.py:21]() |

### Caching Process

The caching mechanism follows this sequence:

```mermaid
sequenceDiagram
    participant Caller
    participant get_features
    participant Filesystem
    participant get_features_helper
    participant ImageEncoder
    participant DataLoader
    
    Caller->>get_features: get_features(is_train, image_encoder, dataset, device)
    
    get_features->>get_features: "Construct cache path:<br/>cache_dir/DatasetName/train|val"
    
    get_features->>Filesystem: "glob(cache_dir/*)"
    
    alt Cache exists
        Filesystem-->>get_features: "List of cached files"
        get_features->>Filesystem: "torch.load(features.pt)"
        get_features->>Filesystem: "torch.load(labels.pt)"
        Filesystem-->>get_features: "Cached data"
    else No cache
        get_features->>get_features_helper: "get_features_helper(image_encoder, dataloader, device)"
        get_features_helper->>ImageEncoder: "DataParallel wrap"
        
        loop For each batch
            get_features_helper->>DataLoader: "Get batch"
            DataLoader-->>get_features_helper: "images, labels, metadata"
            get_features_helper->>ImageEncoder: "encode_image(images)"
            ImageEncoder-->>get_features_helper: "features"
            get_features_helper->>get_features_helper: "Append to lists"
        end
        
        get_features_helper-->>get_features: "all_data dict"
        get_features->>Filesystem: "os.makedirs(cache_dir)"
        get_features->>Filesystem: "torch.save(features, cache_dir/features.pt)"
        get_features->>Filesystem: "torch.save(labels, cache_dir/labels.pt)"
    end
    
    get_features-->>Caller: "Return data dict"
```

**Feature Caching Sequence**

**Sources:** [src/datasets/common.py:94-118](), [src/datasets/common.py:64-92]()

### Usage Example

To enable feature caching, provide a `cache_dir` argument when creating the `ImageEncoder`:

```python
# Example: Enable caching (referenced in code)
args.cache_dir = '/path/to/cache'  # Set cache directory
image_encoder = ImageEncoder(args)  # Encoder with caching enabled

# The caching system automatically:
# 1. Checks /path/to/cache/CIFAR10/train/ for existing features
# 2. If not found, extracts features and saves them
# 3. If found, loads cached features (much faster)
```

The cache directory structure follows this pattern:

```
cache_dir/
├── CIFAR10/
│   ├── train/
│   │   ├── features.pt
│   │   ├── labels.pt
│   │   └── image_paths.pt
│   └── val/
│       ├── features.pt
│       └── labels.pt
├── MNIST/
│   ├── train/
│   └── val/
└── ...
```

### Performance Benefits

| Scenario | Without Caching | With Caching |
|----------|----------------|--------------|
| First training run | Full feature extraction required | Full feature extraction required + save to disk |
| Subsequent runs | Full feature extraction repeated | Load from disk (10-100× faster) |
| Multiple experiments with same encoder | N × extraction time | 1 × extraction time + (N-1) × load time |
| Hyperparameter tuning | Wasteful re-extraction | Efficient cached loading |

The caching system is particularly beneficial when:
- Training multiple classification heads on the same encoder
- Performing hyperparameter searches
- Running repeated evaluations
- Working with large datasets where feature extraction is slow

**Sources:** [src/datasets/common.py:64-139](), [src/modeling.py:8-32]()

---

## Multi-Head Classification

The `MultiHeadImageClassifier` enables a single image encoder to support multiple classification tasks simultaneously. Instead of creating separate models for each task, multiple classification heads share the same encoder backbone.

### Architecture Comparison

```mermaid
graph TB
    subgraph "Standard ImageClassifier"
        IMG1["Input Image"]
        ENC1["ImageEncoder"]
        HEAD1["ClassificationHead<br/>(Task A)"]
        OUT1["Output: Task A"]
        
        IMG1 --> ENC1
        ENC1 --> HEAD1
        HEAD1 --> OUT1
    end
    
    subgraph "MultiHeadImageClassifier"
        IMG2["Input Image"]
        ENC2["Shared ImageEncoder"]
        
        HEAD2A["ClassificationHead[0]<br/>(Task A)"]
        HEAD2B["ClassificationHead[1]<br/>(Task B)"]
        HEAD2C["ClassificationHead[2]<br/>(Task C)"]
        
        OUT2A["Output: Task A"]
        OUT2B["Output: Task B"]
        OUT2C["Output: Task C"]
        
        IMG2 --> ENC2
        ENC2 --> HEAD2A
        ENC2 --> HEAD2B
        ENC2 --> HEAD2C
        HEAD2A --> OUT2A
        HEAD2B --> OUT2B
        HEAD2C --> OUT2C
    end
```

**Single-Head vs Multi-Head Architecture**

**Sources:** [src/modeling.py:82-111](), [src/modeling.py:113-143]()

### MultiHeadImageClassifier Implementation

The `MultiHeadImageClassifier` class extends the standard classifier to support multiple heads:

| Component | Standard `ImageClassifier` | `MultiHeadImageClassifier` |
|-----------|---------------------------|----------------------------|
| Encoder | Single `ImageEncoder` | Single shared `ImageEncoder` |
| Head(s) | Single `ClassificationHead` | `torch.nn.ModuleList` of heads |
| Forward signature | `forward(inputs)` | `forward(inputs, head_idx)` |
| Use case | Single task | Multiple tasks with shared features |

**Key Methods:**

```python
# Constructor (referenced from code)
MultiHeadImageClassifier(image_encoder, classification_heads)
# - image_encoder: Shared ImageEncoder instance
# - classification_heads: List of ClassificationHead instances

# Forward pass (referenced from code)
forward(inputs, head_idx)
# - inputs: Batch of images
# - head_idx: Integer index selecting which head to use
# Returns: Outputs from the selected classification head

# Freeze all heads (referenced from code)
freeze_head()
# Sets requires_grad=False for all classification heads
```

**Sources:** [src/modeling.py:113-143]()

### Multi-Head Workflow

```mermaid
flowchart LR
    subgraph "Setup"
        ENCODER["Create ImageEncoder"]
        HEADS["Create multiple<br/>ClassificationHeads"]
        MULTI["MultiHeadImageClassifier<br/>(encoder, heads)"]
    end
    
    subgraph "Training/Inference"
        INPUT["Input Batch"]
        SELECT["Select head_idx"]
        FORWARD["multi_classifier.forward<br/>(input, head_idx)"]
        ENCODE["encoder.forward(input)"]
        HEAD_SELECT["heads[head_idx].forward<br/>(features)"]
        OUTPUT["Task-specific output"]
    end
    
    ENCODER --> MULTI
    HEADS --> MULTI
    
    INPUT --> SELECT
    SELECT --> FORWARD
    FORWARD --> ENCODE
    ENCODE --> HEAD_SELECT
    HEAD_SELECT --> OUTPUT
```

**Multi-Head Classification Workflow**

**Sources:** [src/modeling.py:113-143]()

### Use Cases

**1. Multi-Task Learning**

Train a single encoder on multiple tasks simultaneously:

```python
# Example workflow (referenced from code structure)
# Create encoder
image_encoder = ImageEncoder(args)

# Create classification heads for different tasks
head_cifar = build_classification_head(args, 'CIFAR10', image_encoder)
head_mnist = build_classification_head(args, 'MNIST', image_encoder)
head_cars = build_classification_head(args, 'Cars', image_encoder)

# Create multi-head classifier
multi_classifier = MultiHeadImageClassifier(
    image_encoder,
    [head_cifar, head_mnist, head_cars]
)

# Training loop (conceptual)
for batch_cifar, batch_mnist, batch_cars in zip(loader_cifar, loader_mnist, loader_cars):
    # Train on CIFAR10
    output = multi_classifier(batch_cifar['images'], head_idx=0)
    loss_cifar = criterion(output, batch_cifar['labels'])
    
    # Train on MNIST
    output = multi_classifier(batch_mnist['images'], head_idx=1)
    loss_mnist = criterion(output, batch_mnist['labels'])
    
    # Train on Cars
    output = multi_classifier(batch_cars['images'], head_idx=2)
    loss_cars = criterion(output, batch_cars['labels'])
    
    total_loss = loss_cifar + loss_mnist + loss_cars
    total_loss.backward()
```

**2. Task Vector Evaluation**

Evaluate a task vector's effect across multiple tasks without creating separate models:

```python
# Apply task vector to shared encoder
task_vector.apply_to(multi_classifier.image_encoder, scaling_coef=0.8)

# Evaluate on all tasks
for idx, dataset_name in enumerate(['CIFAR10', 'MNIST', 'Cars']):
    dataset = get_dataset(dataset_name, ...)
    accuracy = evaluate(multi_classifier, dataset, head_idx=idx)
```

**3. Memory-Efficient Multi-Task Storage**

Store one encoder + multiple small heads instead of multiple full models:

| Approach | Storage Cost |
|----------|--------------|
| N separate `ImageClassifier` models | N × (encoder + head) |
| One `MultiHeadImageClassifier` | 1 × encoder + N × head |
| Space savings | Significant, since encoder >> head typically |

**Sources:** [src/modeling.py:113-143]()

---

## Adding Custom Datasets

The repository uses a registry pattern to manage datasets. To add a custom dataset, implement a dataset class that conforms to the expected interface and register it.

### Dataset Interface Requirements

```mermaid
classDiagram
    class CustomDataset {
        +__init__(preprocess, location, batch_size)
        +train_loader : DataLoader
        +test_loader : DataLoader
        +classnames : List[str]
        +template : List[str] or str
    }
    
    class ImageFolderWithPaths {
        +__init__(path, transform, flip_label_prob)
        +__getitem__(index) : dict
    }
    
    class DatasetRegistry {
        +get_dataset(name, preprocess, location, batch_size)
        <<registry>>
    }
    
    DatasetRegistry --> CustomDataset : instantiates
    CustomDataset --> ImageFolderWithPaths : may use
```

**Custom Dataset Class Structure**

**Sources:** [src/datasets/common.py:26-48](), [src/datasets/registry.py]()

### Required Components

A custom dataset must provide:

| Component | Type | Purpose | Example |
|-----------|------|---------|---------|
| `train_loader` | `torch.utils.data.DataLoader` | DataLoader for training set | Batch size, shuffle, workers |
| `test_loader` | `torch.utils.data.DataLoader` | DataLoader for test/validation set | Batch size, no shuffle |
| `classnames` | `List[str]` | Human-readable class names | `['dog', 'cat', 'bird']` |
| `template` | `List[str]` or `str` | Text templates for zero-shot classification | See [Templates](#5.4) |

### Implementation Pattern

```python
# Conceptual example based on existing dataset implementations
import os
from torch.utils.data import DataLoader
from src.datasets.common import ImageFolderWithPaths

class MyCustomDataset:
    def __init__(self, preprocess, location, batch_size=128):
        """
        Args:
            preprocess: Transform/preprocessing function
            location: Root directory path for dataset
            batch_size: Batch size for dataloaders
        """
        # Define paths
        train_dir = os.path.join(location, 'train')
        test_dir = os.path.join(location, 'test')
        
        # Create datasets using ImageFolderWithPaths
        # This automatically creates dict batches with 'images', 'labels', 'image_paths'
        train_dataset = ImageFolderWithPaths(train_dir, transform=preprocess)
        test_dataset = ImageFolderWithPaths(test_dir, transform=preprocess)
        
        # Create dataloaders
        self.train_loader = DataLoader(
            train_dataset,
            batch_size=batch_size,
            shuffle=True,
            num_workers=4,
            pin_memory=True
        )
        self.test_loader = DataLoader(
            test_dataset,
            batch_size=batch_size,
            shuffle=False,
            num_workers=4,
            pin_memory=True
        )
        
        # Define class names (must match directory names in ImageFolder)
        self.classnames = ['class_a', 'class_b', 'class_c']
        
        # Define template(s) for zero-shot classification
        # Can be a single string or list of strings
        self.template = [
            'a photo of a {}.',
            'an image of a {}.',
        ]
```

**Sources:** [src/datasets/common.py:26-48](), [src/datasets/registry.py]()

### Using ImageFolderWithPaths

The `ImageFolderWithPaths` utility extends `torchvision.datasets.ImageFolder` with additional features:

```mermaid
graph LR
    subgraph "Standard ImageFolder"
        IF["ImageFolder"]
        IF_OUT["Returns:<br/>(image, label)"]
    end
    
    subgraph "ImageFolderWithPaths"
        IFWP["ImageFolderWithPaths"]
        IFWP_OUT["Returns:<br/>{{'images': image,<br/>'labels': label,<br/>'image_paths': path}}"]
    end
    
    subgraph "Additional Features"
        FLIP["Label flipping<br/>for robustness testing"]
    end
    
    IF --> IF_OUT
    IFWP --> IFWP_OUT
    IFWP --> FLIP
```

**ImageFolderWithPaths Features**

Key features:

1. **Dictionary output format**: Returns dict with keys `'images'`, `'labels'`, `'image_paths'` instead of tuple
2. **Image path tracking**: Provides file path for each sample (useful for debugging/visualization)
3. **Label flipping**: Supports `flip_label_prob` parameter for noise injection during training

**Sources:** [src/datasets/common.py:26-48]()

### Dataset Directory Structure

For `ImageFolderWithPaths` to work correctly, organize your dataset as:

```
dataset_root/
├── train/
│   ├── class_a/
│   │   ├── image001.jpg
│   │   ├── image002.jpg
│   │   └── ...
│   ├── class_b/
│   │   ├── image001.jpg
│   │   └── ...
│   └── class_c/
│       └── ...
└── test/
    ├── class_a/
    ├── class_b/
    └── class_c/
```

The class names are automatically inferred from subdirectory names. Ensure your `classnames` attribute matches these directory names.

### Integration with Registry

After implementing your dataset class, integrate it with the dataset registry to make it available throughout the system. This typically involves:

1. **Create the dataset file**: Place implementation in `src/datasets/my_custom_dataset.py`
2. **Import in registry**: Add import statement in `src/datasets/registry.py`
3. **Register the dataset**: Add entry to the registry mapping

The registry pattern allows datasets to be instantiated by name:

```python
# Usage after registration
dataset = get_dataset(
    'MyCustomDataset',
    preprocess=preprocess_fn,
    location='/path/to/dataset',
    batch_size=128
)
```

**Sources:** [src/datasets/common.py:26-48](), [src/datasets/registry.py]()

### Advanced: Custom Data Loading

For datasets that don't fit the `ImageFolder` pattern, implement custom data loading:

```python
# Example: Custom loader for non-standard format
from torch.utils.data import Dataset
import your_data_format_library

class CustomFormatDataset(Dataset):
    def __init__(self, path, transform):
        self.data = your_data_format_library.load(path)
        self.transform = transform
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        image = self.data[idx]['image']
        label = self.data[idx]['label']
        
        if self.transform:
            image = self.transform(image)
        
        # Return dict format to match expected interface
        return {
            'images': image,
            'labels': label,
            'image_paths': self.data[idx]['path']
        }

class MyCustomFormatDataset:
    def __init__(self, preprocess, location, batch_size=128):
        train_dataset = CustomFormatDataset(
            os.path.join(location, 'train.dat'),
            transform=preprocess
        )
        test_dataset = CustomFormatDataset(
            os.path.join(location, 'test.dat'),
            transform=preprocess
        )
        
        self.train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        self.test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        self.classnames = ['class_a', 'class_b']
        self.template = 'a photo of a {}.'
```

### Batch Format Utility

The `maybe_dictionarize()` function normalizes batch formats across different dataset implementations:

```mermaid
flowchart TB
    INPUT["Batch from DataLoader"]
    CHECK{"Is batch<br/>already dict?"}
    
    LEN2["len(batch) == 2"]
    LEN3["len(batch) == 3"]
    ERROR["ValueError"]
    
    DICT2["{{'images': batch[0],<br/>'labels': batch[1]}}"]
    DICT3["{{'images': batch[0],<br/>'labels': batch[1],<br/>'metadata': batch[2]}}"]
    
    OUTPUT["Standardized dict"]
    
    INPUT --> CHECK
    CHECK -->|"Yes"| OUTPUT
    CHECK -->|"No"| LEN2
    LEN2 -->|"Yes"| DICT2
    LEN2 -->|"No"| LEN3
    LEN3 -->|"Yes"| DICT3
    LEN3 -->|"No"| ERROR
    DICT2 --> OUTPUT
    DICT3 --> OUTPUT
```

**Batch Format Normalization**

Use this utility if your custom dataset returns tuples instead of dicts:

```python
from src.datasets.common import maybe_dictionarize

# In training loop
for batch in dataloader:
    batch = maybe_dictionarize(batch)
    # Now batch is guaranteed to be a dict with 'images' and 'labels' keys
    images = batch['images']
    labels = batch['labels']
```

**Sources:** [src/datasets/common.py:50-62]()

---

## Summary

This page covered three advanced topics:

1. **Feature Caching**: Accelerates training by extracting and persisting image features, avoiding redundant computation across multiple training runs
2. **Multi-Head Classification**: Enables efficient multi-task learning and evaluation by sharing a single encoder across multiple classification heads
3. **Custom Datasets**: Provides patterns and utilities for extending the system with new datasets using the registry pattern and `ImageFolderWithPaths`

These features enable efficient experimentation, reduced computational costs, and extensibility of the task vectors framework.

**Sources:** [src/datasets/common.py](), [src/modeling.py]()

---

