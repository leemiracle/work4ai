<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 2 Data Pipeline · fetched 2026-11-19 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/data/__init__.py](detectron2/data/__init__.py)
- [detectron2/data/build.py](detectron2/data/build.py)
- [detectron2/data/common.py](detectron2/data/common.py)
- [detectron2/data/dataset_mapper.py](detectron2/data/dataset_mapper.py)
- [detectron2/data/detection_utils.py](detectron2/data/detection_utils.py)
- [detectron2/data/samplers/__init__.py](detectron2/data/samplers/__init__.py)
- [detectron2/data/samplers/distributed_sampler.py](detectron2/data/samplers/distributed_sampler.py)
- [detectron2/data/transforms/augmentation.py](detectron2/data/transforms/augmentation.py)
- [detectron2/data/transforms/augmentation_impl.py](detectron2/data/transforms/augmentation_impl.py)
- [detectron2/utils/env.py](detectron2/utils/env.py)
- [detectron2/utils/serialize.py](detectron2/utils/serialize.py)
- [tests/data/test_dataset.py](tests/data/test_dataset.py)
- [tests/data/test_detection_utils.py](tests/data/test_detection_utils.py)
- [tests/data/test_sampler.py](tests/data/test_sampler.py)
- [tests/data/test_transforms.py](tests/data/test_transforms.py)
- [tools/benchmark.py](tools/benchmark.py)

</details>



The Data Pipeline system in Detectron2 manages the complete flow of data from raw datasets to model inputs during training and inference. This includes dataset registration, data loading, preprocessing, augmentation, batching, and sampling strategies. The pipeline is designed to be flexible, efficient, and extensible to support various computer vision tasks including object detection, instance segmentation, and keypoint detection.

For information about model architectures that consume this data, see [Model Architecture](#3). For details about the training system that orchestrates the data pipeline, see [Training System](#4).

## Data Flow Overview

The following diagram illustrates the complete data flow from raw datasets to model consumption:

```mermaid
graph TD
    subgraph "Dataset Registration"
        A[Raw Dataset Files] --> B["DatasetCatalog.register()"]
        B --> C["MetadataCatalog.get()"]
    end
    
    subgraph "Data Loading"
        D["get_detection_dataset_dicts()"] --> E["DatasetFromList"]
        E --> F["MapDataset with DatasetMapper"]
        F --> G["ToIterableDataset with Sampler"]
    end
    
    subgraph "Augmentation & Preprocessing"
        H["DatasetMapper.__call__()"] --> I["read_image()"]
        I --> J["AugmentationList"]
        J --> K["annotations_to_instances()"]
        K --> L["Tensor Conversion"]
    end
    
    subgraph "Batching & Sampling"
        M["TrainingSampler / InferenceSampler"] --> N["build_batch_data_loader()"]
        N --> O["AspectRatioGroupedDataset"]
        O --> P["DataLoader"]
    end
    
    subgraph "Model Consumption"
        Q["Batched Data"] --> R["Model Forward Pass"]
    end
    
    C --> D
    D --> H
    G --> M
    L --> Q
    P --> Q
    
    style B fill:#e1f5fe
    style F fill:#f3e5f5
    style N fill:#e8f5e8
```

Sources: [detectron2/data/build.py:217-291](), [detectron2/data/dataset_mapper.py:144-191](), [detectron2/data/common.py:84-340]()

## Core Components

### Dataset Management

The pipeline begins with dataset registration through `DatasetCatalog` and `MetadataCatalog`. These components provide a unified interface for accessing different datasets regardless of their underlying format:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DatasetCatalog` | Maps dataset names to functions that load dataset dictionaries | `register()`, `get()`, `keys()` |
| `MetadataCatalog` | Stores dataset metadata (class names, colors, etc.) | `get()`, `set()` |

### Data Loading Functions

The core data loading is handled by several key functions:

- `get_detection_dataset_dicts()`: Loads and merges multiple datasets, applies filtering
- `build_detection_train_loader()`: Creates training data loaders with augmentation
- `build_detection_test_loader()`: Creates inference data loaders
- `build_batch_data_loader()`: Low-level batching with support for aspect ratio grouping

### Data Transformation Pipeline

```mermaid
graph LR
    subgraph "DatasetMapper Processing"
        A["Dataset Dict"] --> B["read_image()"]
        B --> C["AugmentationList.__call__()"]
        C --> D["transform_instance_annotations()"]
        D --> E["annotations_to_instances()"]
        E --> F["Tensor Conversion"]
        F --> G["Model-Ready Dict"]
    end
    
    subgraph "Augmentation Chain"
        H["ResizeShortestEdge"] --> I["RandomFlip"]
        I --> J["RandomCrop (optional)"]
        J --> K["Custom Augmentations"]
    end
    
    C --> H
    
    style C fill:#fff3e0
    style E fill:#e1f5fe
```

Sources: [detectron2/data/dataset_mapper.py:115-191](), [detectron2/data/detection_utils.py:273-334](), [detectron2/data/transforms/augmentation.py:80-174]()

## Training vs Inference Pipelines

### Training Pipeline

The training pipeline emphasizes data augmentation, infinite sampling, and efficient batching:

```mermaid
graph TD
    A["get_detection_dataset_dicts()"] --> B["DatasetFromList"]
    B --> C["MapDataset + DatasetMapper(is_train=True)"]
    C --> D["TrainingSampler (infinite)"]
    D --> E["AspectRatioGroupedDataset"]
    E --> F["Multi-worker DataLoader"]
    
    subgraph "Training Features"
        G["Heavy Augmentation"]
        H["Infinite Sampling"]
        I["Aspect Ratio Grouping"]
        J["Repeat Factor Sampling"]
    end
    
    C --> G
    D --> H
    E --> I
    D -.-> J
    
    style D fill:#f3e5f5
    style E fill:#e8f5e8
```

### Inference Pipeline

The inference pipeline prioritizes deterministic processing and complete dataset coverage:

```mermaid
graph TD
    A["get_detection_dataset_dicts()"] --> B["DatasetFromList"]
    B --> C["MapDataset + DatasetMapper(is_train=False)"]
    C --> D["InferenceSampler (deterministic)"]
    D --> E["Standard DataLoader"]
    
    subgraph "Inference Features"
        F["Minimal Augmentation"]
        G["Deterministic Order"]
        H["Complete Coverage"]
        I["Single Pass"]
    end
    
    C --> F
    D --> G
    D --> H
    E --> I
    
    style D fill:#e1f5fe
    style E fill:#e8f5e8
```

Sources: [detectron2/data/build.py:469-517](), [detectron2/data/build.py:586-617](), [detectron2/data/samplers/distributed_sampler.py:15-71](), [detectron2/data/samplers/distributed_sampler.py:254-287]()

## Key Data Structures

### Dataset Wrappers

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `DatasetFromList` | Wraps Python lists as PyTorch datasets | Serialization support, memory optimization |
| `MapDataset` | Applies transformation functions to datasets | Error handling, retry logic for failed transformations |
| `ToIterableDataset` | Converts map-style to iterable datasets | Worker-aware sharding, sampler integration |
| `AspectRatioGroupedDataset` | Groups images by aspect ratio for efficient batching | Reduces padding, improves GPU utilization |

### Sampling Strategies

The pipeline supports multiple sampling strategies for different training scenarios:

- `TrainingSampler`: Infinite random sampling for training
- `InferenceSampler`: Deterministic sampling ensuring complete coverage
- `RepeatFactorTrainingSampler`: Class-balanced sampling for imbalanced datasets
- `RandomSubsetTrainingSampler`: Subset sampling for data scaling experiments

Sources: [detectron2/data/common.py:84-340](), [detectron2/data/samplers/distributed_sampler.py:15-287]()

## Configuration and Integration

The data pipeline is configured through the main config system and integrates with the training framework:

```mermaid
graph LR
    subgraph "Configuration"
        A["cfg.DATASETS.TRAIN"] --> B["_train_loader_from_config()"]
        C["cfg.DATALOADER.*"] --> B
        D["cfg.INPUT.*"] --> B
    end
    
    subgraph "Integration Points"
        E["DefaultTrainer"] --> F["build_detection_train_loader()"]
        G["DatasetMapper.from_config()"] --> F
        H["build_augmentation()"] --> G
    end
    
    B --> F
    
    style B fill:#fff3e0
    style F fill:#e1f5fe
```

The pipeline supports extensive customization through:
- Custom dataset registration functions
- Pluggable augmentation strategies
- Configurable sampling strategies
- Custom dataset mappers
- Flexible batch collation

Sources: [detectron2/data/build.py:469-517](), [detectron2/data/dataset_mapper.py:85-113](), [detectron2/data/detection_utils.py:632-656]()

The data pipeline serves as the foundation for all training and inference workflows in Detectron2, providing a robust and flexible system for handling diverse computer vision datasets and requirements.

---

