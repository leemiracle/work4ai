<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 6 Data Pipeline and Preprocessing · fetched 2026-11-24 -->

# Data Pipeline and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_hyperrule.py](bit_hyperrule.py)
- [input_pipeline_tf2_or_jax.py](input_pipeline_tf2_or_jax.py)

</details>



This document covers the data loading and preprocessing pipeline used by the TensorFlow 2 and JAX implementations in the Big Transfer repository. The data pipeline handles dataset loading via TensorFlow Datasets (TFDS), image preprocessing, data augmentation, and multi-device distribution.

For information about framework-specific training implementations, see [Framework Implementations](#3). For PyTorch-specific data handling, see [PyTorch Implementation](#3.2).

## Overview

The Big Transfer data pipeline is implemented as a shared component between TensorFlow 2 and JAX frameworks, providing consistent data processing across these implementations. The pipeline consists of two main components:

1. **Hyperparameter Rules** (`bit_hyperrule.py`) - Determines dataset-specific parameters like resolution, mixup settings, and learning rate schedules
2. **Input Pipeline** (`input_pipeline_tf2_or_jax.py`) - Handles data loading, preprocessing, and batching via TensorFlow Datasets

## Data Pipeline Architecture

```mermaid
graph TD
    tfds["TFDS Builder"] --> dataset_info["get_dataset_info()"]
    dataset_info --> resolution_rules["bit_hyperrule.py"]
    resolution_rules --> get_resolution["get_resolution_from_dataset()"]
    resolution_rules --> get_mixup["get_mixup()"]
    
    tfds --> raw_data["Raw Dataset Split"]
    raw_data --> sample_subset["sample_subset()"]
    sample_subset --> preprocessing["_pp() Preprocessing"]
    raw_data --> preprocessing
    
    preprocessing --> cache["data.cache()"]
    cache --> repeat["data.repeat()"]
    repeat --> shuffle["data.shuffle()"]
    shuffle --> batch["data.batch()"]
    
    batch --> mixup_check{"mixup_alpha > 0?"}
    mixup_check -->|Yes| mixup["_mixup()"]
    mixup_check -->|No| shard_check
    mixup --> shard_check{"num_devices specified?"}
    
    shard_check -->|Yes| shard["_shard()"]
    shard_check -->|No| prefetch["data.prefetch()"]
    shard --> prefetch
    
    prefetch --> final_data["Final tf.data.Dataset"]
```

Sources: [input_pipeline_tf2_or_jax.py:73-141](), [bit_hyperrule.py:15-64]()

## Dataset Resolution and Hyperparameter Rules

The `bit_hyperrule.py` module provides dataset-aware hyperparameter selection based on dataset characteristics:

| Function | Purpose | Logic |
|----------|---------|-------|
| `get_resolution()` | Determines precrop/crop sizes | Returns (160,128) for small images (<96×96), (512,480) otherwise |
| `get_mixup()` | Sets mixup alpha parameter | Returns 0.1 for datasets >20k samples, 0.0 otherwise |
| `get_schedule()` | Defines learning rate schedule | Different step schedules based on dataset size thresholds |
| `get_lr()` | Computes learning rate for step | Linear warmup + staircase decay by factor of 10 |

### Known Dataset Configurations

```mermaid
graph LR
    known_dataset_sizes["known_dataset_sizes"] --> cifar10["'cifar10': (32, 32)"]
    known_dataset_sizes --> cifar100["'cifar100': (32, 32)"]
    known_dataset_sizes --> oxford_pet["'oxford_iiit_pet': (224, 224)"]
    known_dataset_sizes --> oxford_flowers["'oxford_flowers102': (224, 224)"]
    known_dataset_sizes --> imagenet["'imagenet2012': (224, 224)"]
```

Sources: [bit_hyperrule.py:21-33]()

## Data Loading and TFDS Integration

The pipeline uses TensorFlow Datasets (TFDS) as the primary data source, with predefined dataset splits:

| Dataset | Train Split | Test Split |
|---------|-------------|------------|
| `cifar10` | `train[:98%]` | `test` |
| `cifar100` | `train[:98%]` | `test` |
| `imagenet2012` | `train[:99%]` | `validation` |

The `get_dataset_info()` function extracts metadata including number of examples and classes from the TFDS builder:

```mermaid
graph TD
    tfds_builder["tfds.builder(dataset)"] --> data_builder_info["data_builder.info"]
    data_builder_info --> splits_info["splits[split].num_examples"]
    data_builder_info --> features_info["features['label'].num_classes"]
    
    splits_info --> dataset_info_dict["Dataset Info Dictionary"]
    features_info --> dataset_info_dict
    examples_per_class --> dataset_info_dict
    
    dataset_info_dict --> original_num_examples["'original_num_examples'"]
    dataset_info_dict --> num_examples["'num_examples'"]
    dataset_info_dict --> num_classes["'num_classes'"]
```

Sources: [input_pipeline_tf2_or_jax.py:37-47](), [input_pipeline_tf2_or_jax.py:30-34]()

## Preprocessing Operations

The `_pp()` preprocessing function applies the following transformations:

### Training Mode Preprocessing
1. **Resize**: `tf.image.resize(im, [resize_size, resize_size])`
2. **Random Crop**: `tf.image.random_crop(im, [crop_size, crop_size, 3])`
3. **Horizontal Flip**: `tf.image.flip_left_right(im)`
4. **Normalization**: `(im - 127.5) / 127.5` (scales to [-1, 1])
5. **Label Encoding**: `tf.one_hot(data['label'], num_classes)`

### Evaluation Mode Preprocessing
1. **Direct Resize**: `tf.image.resize(im, [crop_size, crop_size])`
2. **Normalization**: `(im - 127.5) / 127.5`
3. **Label Encoding**: `tf.one_hot(data['label'], num_classes)`

Sources: [input_pipeline_tf2_or_jax.py:98-109]()

## Data Augmentation - Mixup

The pipeline implements mixup data augmentation when `mixup_alpha > 0.0` and `mode == 'train'`:

```mermaid
graph TD
    beta_dist["tfp.distributions.Beta(mixup_alpha, mixup_alpha)"] --> beta_sample["beta.sample()"]
    
    original_image["data['image']"] --> mixup_image["beta * image + (1-beta) * reversed_image"]
    original_label["data['label']"] --> mixup_label["beta * label + (1-beta) * reversed_label"]
    
    beta_sample --> mixup_image
    beta_sample --> mixup_label
    
    tf_reverse_image["tf.reverse(data['image'], axis=[0])"] --> mixup_image
    tf_reverse_label["tf.reverse(data['label'], axis=[0])"] --> mixup_label
```

The mixup implementation uses TensorFlow Probability's Beta distribution and reverses the batch order to create mixed samples.

Sources: [input_pipeline_tf2_or_jax.py:118-128]()

## Few-shot Sampling

The `sample_subset()` function enables few-shot learning by sampling a fixed number of examples per class:

1. **Batch Loading**: Loads up to `MAX_IN_MEMORY` (200,000) examples into memory
2. **Class-wise Sampling**: Uses `np.random.choice()` with fixed seed for reproducibility
3. **Index Selection**: Selects `examples_per_class` indices for each class
4. **Dataset Recreation**: Converts back to `tf.data.Dataset` format

Sources: [input_pipeline_tf2_or_jax.py:50-71](), [input_pipeline_tf2_or_jax.py:27]()

## Multi-device Sharding

The `_shard()` function reshapes batches for multi-device training:

```mermaid
graph TD
    batch_data["Batched Data"] --> reshape_image["tf.reshape(image, [num_devices, -1, crop_size, crop_size, 3])"]
    batch_data --> reshape_label["tf.reshape(label, [num_devices, -1, num_classes])"]
    
    reshape_image --> sharded_data["Sharded Data Dictionary"]
    reshape_label --> sharded_data
```

This reshaping enables the data to be distributed across multiple devices during training.

Sources: [input_pipeline_tf2_or_jax.py:131-138]()

## Complete Pipeline Flow

```mermaid
sequenceDiagram
    participant get_data as "get_data()"
    participant tfds as "TFDS Builder"
    participant hyperrule as "bit_hyperrule"
    participant preprocessing as "Preprocessing Pipeline"
    
    get_data->>hyperrule: get_resolution_from_dataset()
    hyperrule-->>get_data: (resize_size, crop_size)
    
    get_data->>tfds: builder.download_and_prepare()
    get_data->>tfds: as_dataset(split, decoders)
    tfds-->>get_data: raw tf.data.Dataset
    
    alt Few-shot Learning
        get_data->>get_data: sample_subset()
    end
    
    get_data->>preprocessing: data.map(_pp)
    preprocessing->>preprocessing: decode, resize, crop, normalize
    preprocessing-->>get_data: preprocessed data
    
    get_data->>get_data: cache(), repeat(), shuffle()
    get_data->>get_data: batch(batch_size)
    
    alt Mixup Enabled
        get_data->>get_data: data.map(_mixup)
    end
    
    alt Multi-device
        get_data->>get_data: data.map(_shard)
    end
    
    get_data->>get_data: prefetch(1)
    get_data-->>get_data: Final Dataset
```

Sources: [input_pipeline_tf2_or_jax.py:73-141](), [bit_hyperrule.py:30-33]()

## Pipeline Configuration Parameters

The `get_data()` function accepts the following key parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `dataset` | str | Dataset name (must be in `DATASET_SPLITS`) |
| `mode` | str | 'train' or 'test' - affects preprocessing and shuffling |
| `resize_size` | int | Size for initial resize operation |
| `crop_size` | int | Final crop size for model input |
| `mixup_alpha` | float | Mixup parameter (0.0 disables mixup) |
| `examples_per_class` | int | Number of examples per class for few-shot |
| `num_devices` | int | Number of devices for sharding |
| `batch_size` | int | Batch size before device sharding |

Sources: [input_pipeline_tf2_or_jax.py:73-79]()

---

