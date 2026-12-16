<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vision_transformer · page 4 Data Pipeline · fetched 2026-11-24 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vit_jax/input_pipeline.py](vit_jax/input_pipeline.py)
- [vit_jax/preprocess.py](vit_jax/preprocess.py)
- [vit_jax/preprocess_test.py](vit_jax/preprocess_test.py)

</details>



This document describes the data pipeline system in the Vision Transformer (ViT) JAX repository. The data pipeline is responsible for loading, preprocessing, and optimizing data for training and evaluation of Vision Transformer, MLP-Mixer, and LiT models. For information about training these models, see [Training System](#5).

## Overview

The data pipeline provides a unified interface for working with different data sources while offering consistent preprocessing, batching, and device distribution capabilities. It supports both TensorFlow Datasets (TFDS) and custom directory-based datasets.

```mermaid
flowchart TD
    subgraph "Data Sources"
        tfds["TensorFlow Datasets"]
        dir["Custom Directories"]
    end
    
    subgraph "Data Loading"
        get_datasets["get_datasets()"]
        get_tfds["get_data_from_tfds()"]
        get_dir["get_data_from_directory()"]
    end
    
    subgraph "Preprocessing"
        preprocessing["Image Preprocessing"]
        augmentation["Data Augmentation"]
    end
    
    subgraph "Optimization"
        batching["Batching"]
        sharding["Device Sharding"]
        prefetching["Prefetching"]
    end
    
    tfds --> get_datasets
    dir --> get_datasets
    
    get_datasets --> |"train data"| get_tfds
    get_datasets --> |"test data"| get_tfds
    get_datasets --> |"train data"| get_dir
    get_datasets --> |"test data"| get_dir
    
    get_tfds --> preprocessing
    get_dir --> preprocessing
    preprocessing --> augmentation
    augmentation --> batching
    batching --> sharding
    sharding --> prefetching
```

Sources: [vit_jax/input_pipeline.py:82-104]()

## Data Sources

The pipeline supports two types of data sources:

1. **TensorFlow Datasets (TFDS)** - Standard datasets accessed through the TFDS API
2. **Custom Directory-based Datasets** - Image datasets organized in directories by class

### TFDS Datasets

TFDS datasets are accessed by name (e.g., "imagenet2012") and are automatically downloaded and prepared if needed.

### Directory-based Datasets

For custom datasets, the pipeline expects a specific directory structure:

```
dataset_root/
├── train/
│   ├── class1/
│   │   ├── image1.jpg
│   │   ├── image2.jpg
│   │   └── ...
│   ├── class2/
│   │   └── ...
│   └── ...
└── test/
    ├── class1/
    │   └── ...
    └── ...
```

Sources: [vit_jax/input_pipeline.py:85-102]()

## Dataset Information Retrieval

The pipeline includes functions to retrieve metadata about datasets:

```mermaid
flowchart TD
    subgraph "Dataset Info API"
        get_dataset_info["get_dataset_info()"]
        get_tfds_info["get_tfds_info()"]
        get_directory_info["get_directory_info()"]
    end
    
    config["Configuration"] --> get_dataset_info
    get_dataset_info --> |"TFDS dataset"| get_tfds_info
    get_dataset_info --> |"Directory dataset"| get_directory_info
    
    get_tfds_info --> info["Dataset Information"]
    get_directory_info --> info
    
    info --> |"Contains"| num_examples["num_examples"]
    info --> |"Contains"| num_classes["num_classes"]
    info --> |"Contains"| int2str["int2str function"]
    info --> |"Contains"| examples_glob["examples_glob"]
```

Sources: [vit_jax/input_pipeline.py:36-79]()

## Data Loading Process

The main entry point for the data pipeline is the `get_datasets()` function, which returns preprocessed training and test datasets based on the provided configuration.

### Loading From TFDS

When loading from TFDS:

1. The function builds the TFDS dataset
2. Downloads and prepares the data if necessary
3. Creates dataset splits based on configuration
4. Processes the data through preprocessing and optimization steps

### Loading From Directories

When loading from directories:

1. The function lists all image files in the specified directories
2. Maps class names to labels
3. Processes the data through preprocessing and optimization steps

Sources: [vit_jax/input_pipeline.py:106-162]()

## Data Preprocessing

The data pipeline includes comprehensive preprocessing for both images and text (for LiT models).

### Image Preprocessing

During training, images undergo the following preprocessing:

1. Random cropping using `sample_distorted_bounding_box`
2. Resize to the specified image size
3. Random horizontal flipping (50% probability)
4. Normalization to the range [-1, 1]

During evaluation:
1. Simple resize to the specified image size
2. Normalization to the range [-1, 1]

```mermaid
flowchart LR
    subgraph "Training Preprocessing"
        train_img["Input Image"]
        random_crop["Random Crop"]
        train_resize["Resize"]
        flip["Random Flip"]
        train_norm["Normalize"]
    end
    
    subgraph "Evaluation Preprocessing"
        eval_img["Input Image"]
        eval_resize["Resize"]
        eval_norm["Normalize"]
    end
    
    train_img --> random_crop
    random_crop --> train_resize
    train_resize --> flip
    flip --> train_norm
    
    eval_img --> eval_resize
    eval_resize --> eval_norm
```

Sources: [vit_jax/input_pipeline.py:164-216]()

### Text Preprocessing (LiT Models)

For LiT models, the pipeline includes text tokenization:

1. **BertTokenizer**: For BERT-based tokenization with CLS token prepending
2. **SentencepieceTokenizer**: For SentencePiece tokenization with EOS token handling

The text preprocessing converts raw text to token IDs suitable for model input.

Sources: [vit_jax/preprocess.py:16-222]()

## Pipeline Optimization

The data pipeline includes several optimizations for efficient training:

### Batching

Data is batched according to the specified batch size in the configuration, with different batch sizes for training and evaluation.

### Device Sharding

The pipeline automatically shards data across available devices:

1. Detects the number of local devices
2. Reshapes the data to match the device configuration
3. Each device receives a portion of the batch

```mermaid
flowchart LR
    batch["Batch (batch_size)"] --> reshape["Reshape for Devices"]
    reshape --> shard1["Device 1\nbatch_size/num_devices"]
    reshape --> shard2["Device 2\nbatch_size/num_devices"]
    reshape --> shardN["Device N\nbatch_size/num_devices"]
```

Sources: [vit_jax/input_pipeline.py:225-238]()

### Prefetching

Data is prefetched to the device to overlap computation with data transfer:

1. `prefetch(1)` at the dataset level keeps one batch ready
2. `prefetch_to_device()` function transfers data to device memory ahead of computation

Sources: [vit_jax/input_pipeline.py:243-250]()

## Configuration Options

The data pipeline is configured through a config object with the following key parameters:

| Parameter | Description |
|-----------|-------------|
| `dataset` | Name of TFDS dataset or path to directory dataset |
| `batch` | Batch size for training |
| `batch_eval` | Batch size for evaluation |
| `pp['crop']` | Target image size after cropping/resizing |
| `pp['train']` | Dataset split for training |
| `pp['test']` | Dataset split for testing |
| `shuffle_buffer` | Size of shuffle buffer |
| `tfds_data_dir` | Directory for TFDS dataset storage |
| `tfds_manual_dir` | Directory for manual TFDS downloads |

Sources: [vit_jax/input_pipeline.py:82-104]()

## Common Use Patterns

### Basic Usage

The typical usage pattern involves:

1. Create a configuration object with dataset and preprocessing parameters
2. Call `get_datasets()` to get training and test datasets
3. Use the datasets for model training and evaluation

```
# Pseudo-code example
config = get_config()
config.dataset = "imagenet2012"
config.batch = 512
config.batch_eval = 512
config.pp = {
    'train': 'train',
    'test': 'validation',
    'crop': 384
}

ds_train, ds_test = get_datasets(config)
```

### Handling Memory Constraints

For large datasets, the pipeline includes memory optimization:

1. TFDS datasets use `SkipDecoding` to defer image decoding until after shuffling
2. A `MAX_IN_MEMORY` constant (default: 200,000) helps manage memory usage
3. Resource limits are adjusted on non-macOS platforms to handle many open files

Sources: [vit_jax/input_pipeline.py:25-33]()

## Complete Data Flow

The complete data flow from source to model input is shown below:

```mermaid
flowchart TD
    subgraph "Configuration"
        config["Configuration Object"]
    end
    
    subgraph "Data Sources"
        tfds["TensorFlow Datasets"]
        dir["Directory Structure"]
    end
    
    subgraph "get_datasets()"
        check["Check Source Type"]
        get_tfds["get_data_from_tfds()"]
        get_dir["get_data_from_directory()"]
    end
    
    subgraph "get_data()"
        decode["Image Decoding"]
        preprocess["Preprocessing"]
        augment["Augmentation"]
        batch["Batching"]
        shard["Device Sharding"]
        prefetch["Prefetching"]
    end
    
    config --> check
    tfds --> check
    dir --> check
    
    check --> |"TFDS dataset"| get_tfds
    check --> |"Directory dataset"| get_dir
    
    get_tfds --> decode
    get_dir --> decode
    
    decode --> preprocess
    preprocess --> augment
    augment --> batch
    batch --> shard
    shard --> prefetch
    
    prefetch --> output["Model Input"]
```

Sources: [vit_jax/input_pipeline.py:164-250]()

## Summary

The data pipeline in the Vision Transformer repository provides a flexible and efficient system for loading and preprocessing image data. It supports both standard TensorFlow Datasets and custom directory-based datasets, with optimizations for training efficiency across multiple devices. The pipeline handles all necessary preprocessing steps, including resizing, cropping, normalization, and device sharding.

Sources: [vit_jax/input_pipeline.py:15-250](), [vit_jax/preprocess.py:16-222]()

---

