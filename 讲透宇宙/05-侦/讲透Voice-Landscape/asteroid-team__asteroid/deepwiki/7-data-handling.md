<!-- source: DeepWiki mcp.deepwiki.com · repo asteroid-team/asteroid · page 7 Data Handling · fetched 2026-12-09 -->

# Data Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [asteroid/data/dns_dataset.py](asteroid/data/dns_dataset.py)
- [asteroid/data/kinect_wsj.py](asteroid/data/kinect_wsj.py)
- [asteroid/data/librimix_dataset.py](asteroid/data/librimix_dataset.py)
- [asteroid/data/musdb18_dataset.py](asteroid/data/musdb18_dataset.py)
- [asteroid/data/wham_dataset.py](asteroid/data/wham_dataset.py)
- [asteroid/data/whamr_dataset.py](asteroid/data/whamr_dataset.py)
- [asteroid/models/publisher.py](asteroid/models/publisher.py)
- [asteroid/models/zenodo.py](asteroid/models/zenodo.py)

</details>



## Purpose and Scope

This document describes the data handling component in Asteroid, which provides a standardized interface for loading, processing, and managing audio datasets for source separation tasks. The data handling system is responsible for:

- Loading audio files for training and evaluation
- Segmenting long audio files into fixed-length chunks for training
- Converting raw audio into appropriate tensor representations
- Providing consistent interfaces for all supported datasets
- Retrieving dataset metadata for model publishing

For information about models, see [Core Architecture](#2), and for training functionality, see [Training Framework](#5).

## Dataset Architecture

The data handling architecture in Asteroid follows a consistent pattern where all dataset classes extend PyTorch's `torch.utils.data.Dataset` class. This enables seamless integration with PyTorch's data loading utilities and training pipelines.

```mermaid
classDiagram
    class Dataset {
        +__init__()
        +__len__()
        +__getitem__(index)
    }
    
    class AsteroidDataset {
        +dataset_name: str
        +__init__()
        +__len__()
        +__getitem__(index)
        +get_infos()
    }
    
    Dataset <|-- AsteroidDataset
    AsteroidDataset <|-- WhamDataset
    AsteroidDataset <|-- LibriMix
    AsteroidDataset <|-- WhamRDataset
    AsteroidDataset <|-- MUSDB18Dataset
    AsteroidDataset <|-- Wsj0mixDataset
    Wsj0mixDataset <|-- KinectWsjMixDataset
    AsteroidDataset <|-- DNSDataset
```

Sources:
- [asteroid/data/wham_dataset.py:35-196]()
- [asteroid/data/librimix_dataset.py:17-233]()
- [asteroid/data/whamr_dataset.py:50-195]()
- [asteroid/data/musdb18_dataset.py:9-220]()
- [asteroid/data/kinect_wsj.py:33-118]()
- [asteroid/data/dns_dataset.py:8-68]()

## Dataset Workflow

When working with datasets in Asteroid, the typical workflow involves loading audio files, segmenting them as needed, and converting them to PyTorch tensors for model training or evaluation.

```mermaid
flowchart TD
    A["Audio Files"] --> B["Dataset __getitem__"]
    B --> C{"Training or Evaluation?"}
    C -->|"Training"| D["Fixed-length segment"]
    C -->|"Evaluation"| E["Full-length audio"]
    D --> F["Random offset selection"]
    E --> G["Process full audio"]
    F --> H["Load audio segments"]
    G --> H
    H --> I["Convert to PyTorch tensors"]
    I --> J["Return mixture and sources"]
    J --> K["DataLoader batching"]
    K --> L["Model"]
```

Sources:
- [asteroid/data/wham_dataset.py:146-179]()
- [asteroid/data/librimix_dataset.py:83-121]()
- [asteroid/data/whamr_dataset.py:152-179]()

## Available Datasets

Asteroid provides implementations for several common source separation datasets, each supporting different tasks and scenarios.

| Dataset Class | Source Dataset | Tasks | Features |
|---------------|----------------|-------|----------|
| `LibriMix` | LibriMix | Speech separation (clean/noisy), Speech enhancement | Includes mini-version for fast experimentation |
| `WhamDataset` | WHAM | Speech separation, Speech enhancement | Enhanced with ambient noise, variable sources |
| `WhamRDataset` | WHAMR | Speech separation | Adds reverberation to WHAM, multiple conditions |
| `MUSDB18Dataset` | MUSDB18 | Music source separation | Separates drums, bass, vocals, and other instruments |
| `KinectWsjMixDataset` | KinectWSJ | Speech separation | Includes noise channels, speaker localization |
| `DNSDataset` | DNS Challenge | Speech enhancement | Focused on noise suppression |

### Dataset Instantiation and Configuration

All dataset classes follow a similar initialization pattern that accepts parameters for dataset location, task specification, audio sample rate, and segmentation settings:

```python
# Example using WhamDataset
dataset = WhamDataset(
    json_dir="path/to/wham/json",
    task="sep_clean",  # Task specification
    sample_rate=8000,  # Sample rate in Hz
    segment=4.0,       # Segment length in seconds
    nondefault_nsrc=None,  # Number of sources
    normalize_audio=False  # Whether to normalize audio
)
```

Sources:
- [asteroid/data/wham_dataset.py:65-94]()
- [asteroid/data/librimix_dataset.py:41-78]()
- [asteroid/data/whamr_dataset.py:81-131]()
- [asteroid/data/musdb18_dataset.py:94-124]()

## Common Interface

All Asteroid dataset classes implement a common interface to ensure consistent behavior across different datasets.

### Core Methods

- `__len__()`: Returns the number of examples in the dataset
- `__getitem__(idx)`: Retrieves the mixture and sources for a specific example
- `get_infos()`: Returns dataset metadata used for model publishing

### The `__getitem__` Method

The `__getitem__` method is the core of each dataset implementation, responsible for loading audio data and preparing it for the model:

```mermaid
flowchart LR
    A["__getitem__(idx)"] --> B{"Random segment?"}
    B -->|"Yes"| C["Calculate random offset"]
    B -->|"No"| D["Use full audio"]
    C --> E["Load mixture at offset"]
    D --> E
    E --> F["Load source files"]
    F --> G["Convert to tensors"]
    G --> H["Apply normalization?"] 
    H -->|"Yes"| I["Normalize audio"]
    H -->|"No"| J["Return as is"]
    I --> K["Return mixture, sources"]
    J --> K
```

Sources:
- [asteroid/data/wham_dataset.py:146-179]()
- [asteroid/data/librimix_dataset.py:83-121]()
- [asteroid/data/whamr_dataset.py:152-179]()
- [asteroid/data/musdb18_dataset.py:126-175]()

## Dataset Metadata and Licensing

Each dataset implementation includes a `get_infos()` method that returns metadata about the dataset, including the dataset name, task, and licensing information. This information is used when publishing trained models.

```mermaid
flowchart TD
    A["get_infos()"] --> B["Return dataset metadata"]
    B --> C["dataset_name"]
    B --> D["task"]
    B --> E["licenses"]
    E --> F["Multiple license dicts"]
    F --> G["title"]
    F --> H["author"]
    F --> I["license type"]
    F --> J["commercial usage?"]
    K["Model Publishing"] --> L["save_publishable()"]
    L --> M["Include dataset metadata"]
    M --> N["Upload to model repositories"]
```

Sources:
- [asteroid/data/wham_dataset.py:181-195]()
- [asteroid/models/publisher.py:20-60]()
- [asteroid/models/publisher.py:197-225]()

## Data Loading Utilities

The dataset classes are designed to work with PyTorch's `DataLoader` for batch processing. Some datasets also provide convenience methods for creating ready-to-use data loaders:

```python
# Example using LibriMix's convenience method
train_loader, val_loader = LibriMix.loaders_from_mini(
    batch_size=4, 
    task='sep_clean'
)
```

This is particularly useful for quickly setting up experiments with smaller datasets like MiniLibriMix.

Sources:
- [asteroid/data/librimix_dataset.py:124-148]()
- [asteroid/data/kinect_wsj.py:9-30]()

## Custom Dataset Creation

When working with a new dataset, you can create a custom dataset class by extending the appropriate base class and implementing the required methods:

1. Extend `torch.utils.data.Dataset`
2. Implement `__init__`, `__len__`, and `__getitem__`
3. Add a `get_infos()` method for model publishing compatibility

The most important aspect is implementing `__getitem__` to properly load and process the audio data according to your dataset's format and requirements.

## Practical Usage Example

Here's a typical workflow for using a dataset in Asteroid:

1. Instantiate the dataset for training and validation sets
2. Create `DataLoader` instances for batch processing
3. Pass these loaders to your training loop or the `System` class

```python
# Create datasets
train_set = WhamDataset(
    json_dir="path/to/train/json",
    task="sep_clean",
    sample_rate=8000,
    segment=4.0
)

val_set = WhamDataset(
    json_dir="path/to/val/json",
    task="sep_clean",
    sample_rate=8000,
    segment=4.0
)

# Create data loaders
train_loader = DataLoader(
    train_set, 
    batch_size=8, 
    shuffle=True, 
    num_workers=4, 
    drop_last=True
)

val_loader = DataLoader(
    val_set, 
    batch_size=8, 
    shuffle=False, 
    num_workers=4, 
    drop_last=True
)

# Use with System class
system = YourSystem(
    model, 
    optimizer, 
    loss_func, 
    train_loader, 
    val_loader
)
```

Sources:
- [asteroid/data/kinect_wsj.py:9-30]()
- [asteroid/data/librimix_dataset.py:124-148]()

## Conclusion

The data handling system in Asteroid provides a flexible and consistent way to work with audio datasets for source separation tasks. By extending PyTorch's Dataset class and implementing a common interface, Asteroid ensures compatibility with standard PyTorch workflows while adding domain-specific functionality for audio separation tasks.

---

