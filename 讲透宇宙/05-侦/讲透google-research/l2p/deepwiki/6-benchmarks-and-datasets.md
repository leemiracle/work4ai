<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 6 Benchmarks and Datasets · fetched 2026-11-24 -->

# Benchmarks and Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [libml/input_pipeline.py](libml/input_pipeline.py)

</details>



This document provides a comprehensive reference for all continual learning benchmarks and datasets supported by the L2P/DualPrompt repository. It describes the benchmark creation functions in [libml/input_pipeline.py](), the task construction mechanisms, and the data preprocessing pipeline.

For detailed configuration parameters for specific benchmarks, see the Configuration Guide ([#7](#7)). For information about data preprocessing and augmentation operations, see Data Augmentation ([#5.7](#5.7)). For the complete data pipeline architecture, see Data Pipeline ([#4.3](#4.3)).

## Overview of Supported Benchmarks

The repository supports five primary continual learning benchmarks, each designed to evaluate different aspects of continual learning performance. All benchmarks are task-incremental or class-incremental scenarios where a model learns tasks sequentially.

| Benchmark | Tasks | Classes per Task | Total Classes | Dataset Source | Key Function |
|-----------|-------|------------------|---------------|----------------|--------------|
| Split CIFAR-100 | 10 | 10 | 100 | CIFAR-100 | `create_continual_datasets` |
| Gaussian CIFAR-100 | 200 | Variable (overlapping) | 100 | CIFAR-100 | `create_gaussian_cifar100` |
| Split ImageNet-R | 10 | 20 | 200 | ImageNet-R | `create_split_imagenet_r` |
| CORe50 | 8 | 50 (all) | 50 | CORe50 | `create_core50` |
| 5-Datasets | 5 | 10 | 50 | 5 different datasets | `create_5datasets` |

**Sources:** [README.md:23-28](), [libml/input_pipeline.py:615-985]()

## Benchmark Creation Architecture

The following diagram shows how different benchmark creation functions in `input_pipeline.py` construct continual learning scenarios:

```mermaid
graph TB
    subgraph "Core Dataset Functions"
        GDF["get_dataset_fns()<br/>[input_pipeline.py:78-513]"]
        CD["create_datasets()<br/>[input_pipeline.py:516-596]"]
        CF["class_filter()<br/>[input_pipeline.py:599-612]"]
    end
    
    subgraph "Benchmark Creation Functions"
        CCD["create_continual_datasets()<br/>Split CIFAR-100<br/>[input_pipeline.py:615-654]"]
        CSIR["create_split_imagenet_r()<br/>Split ImageNet-R<br/>[input_pipeline.py:657-691]"]
        C5D["create_5datasets()<br/>5-Datasets<br/>[input_pipeline.py:786-840]"]
        CC50["create_core50()<br/>CORe50<br/>[input_pipeline.py:844-891]"]
        CGC["create_gaussian_cifar100()<br/>Gaussian CIFAR-100<br/>[input_pipeline.py:942-984]"]
    end
    
    subgraph "Outputs"
        TDS["train_ds_list<br/>List of training datasets"]
        EDS["eval_ds_list<br/>List of evaluation datasets"]
        CS["class_stats_list<br/>Number of examples per task"]
        CM["class_mask_list<br/>Class indices per task"]
    end
    
    CCD --> CF
    CSIR --> CF
    C5D --> CD
    CC50 --> CD
    CGC --> CF
    
    CF --> CD
    CD --> GDF
    
    CCD --> TDS
    CCD --> EDS
    CCD --> CS
    CCD --> CM
    
    CSIR --> TDS
    CSIR --> EDS
    CSIR --> CS
    CSIR --> CM
    
    C5D --> TDS
    C5D --> EDS
    C5D --> CS
    C5D --> CM
    
    CC50 --> TDS
    CC50 --> EDS
    CC50 --> CS
    CC50 --> CM
    
    CGC --> TDS
    CGC --> EDS
    CGC --> CS
    CGC --> CM
```

**Sources:** [libml/input_pipeline.py:78-985]()

## Dataset Creation Functions

### Core Dataset Functions

#### get_dataset_fns()

Located at [libml/input_pipeline.py:78-513](), this function returns dataset-specific preprocessing functions and builders. It handles:

- Dataset builder initialization (`tfds.builder`)
- Train/test split definition
- Preprocessing function selection based on dataset type
- Optional data augmentation configuration
- Batch-level augmentation (Mixup, CutMix) setup

Supported dataset types include:
- ImageNet and ImageNet-R
- CIFAR-10/100 and SVHN
- MNIST variants (MNIST, Fashion-MNIST, K-MNIST, not-MNIST)
- CORe50
- DomainNet variants

**Key parameters:**
- `label_offset`: Offsets labels for multi-dataset scenarios (e.g., 5-datasets)
- `subsample_rate`: Subsamples dataset by percentage

#### create_datasets()

Located at [libml/input_pipeline.py:516-596](), this function creates TensorFlow datasets for training and evaluation using the CLU `deterministic_data` API.

**Key features:**
- Deterministic data loading with per-example RNG
- Optional class filtering via `filter_fn`
- Configurable batching and shuffling
- Optional batch-level preprocessing (Mixup/CutMix)
- Device sharding for distributed training

#### class_filter()

Located at [libml/input_pipeline.py:599-612](), this function filters dataset examples to include only specified classes. It returns a boolean tensor indicating which samples to keep.

```python
def class_filter(x, allowed_labels):
  """Filter function to keep only specific classes in a dataset."""
  label = x["label"]
  isallowed = tf.equal(allowed_labels, tf.cast(label, allowed_labels.dtype))
  reduced = tf.reduce_sum(tf.cast(isallowed, tf.float32))
  return tf.greater(reduced, tf.constant(0.))
```

**Sources:** [libml/input_pipeline.py:599-612]()

### Benchmark-Specific Creation Functions

#### create_continual_datasets()

Creates split-style continual learning tasks (e.g., Split CIFAR-100). Located at [libml/input_pipeline.py:615-654]().

**Process:**
1. Determines class order (sequential or random based on `config.continual.rand_seed`)
2. Selects classes for the specified `task_id`
3. Creates a filter function for the selected classes
4. Returns training/evaluation datasets and metadata

**Key configuration:**
- `config.continual.num_tasks`: Number of tasks
- `config.continual.num_classes_per_task`: Classes per task
- `config.continual.rand_seed`: Random seed for class ordering (-1 for sequential)
- `config.reverse_task`: Reverses task order if True

#### create_split_imagenet_r()

Creates the Split ImageNet-R benchmark. Located at [libml/input_pipeline.py:657-691]().

**Key features:**
- Divides 200 ImageNet-R classes into 10 tasks with 20 classes each
- Uses `IR_LABEL_LIST_NP` from [helper/imagenet_r.py]() for label mapping
- Returns lists of datasets, one per task
- Supports reverse task ordering

The function iterates through all tasks and creates filtered datasets for each, returning complete lists rather than a single task.

#### create_5datasets()

Creates the 5-datasets continual learning benchmark. Located at [libml/input_pipeline.py:786-840]().

**Default dataset sequence:**
1. CIFAR-10 (classes 0-9)
2. MNIST (classes 10-19)
3. SVHN (classes 20-29)
4. not-MNIST (classes 30-39)
5. Fashion-MNIST (classes 40-49)

**Key features:**
- Uses `label_offset` to shift labels for each dataset (multiples of 10)
- Supports custom dataset lists via `config.dataset_list`
- Supports subsampling via `config.subsample_rate`
- Handles not-MNIST special split (80/20 train/test from single split)

#### create_core50()

Creates the CORe50 continual learning benchmark. Located at [libml/input_pipeline.py:844-891]().

**Structure:**
- 8 training sessions (s1, s2, s4, s5, s6, s8, s9, s11)
- Single shared test set
- All 50 classes present in each task

**Key features:**
- Each task uses a different session of the same 50 objects
- Evaluates domain-incremental learning rather than class-incremental
- Uses `core50_test` as the common evaluation set

#### create_gaussian_cifar100()

Creates CIFAR-100 with Gaussian task scheduling. Located at [libml/input_pipeline.py:942-984]().

**Key features:**
- Classes appear according to Gaussian probability distributions
- Smooth transitions between tasks (overlapping class distributions)
- Uses `gaussian_schedule()` function at [libml/input_pipeline.py:902-939]()
- Creates variable-length tasks based on schedule

**Gaussian schedule parameters:**
- `num_classes`: 100 (CIFAR-100)
- `num_tasks`: Number of tasks (typically 200)
- `step_per_task`: Training steps per task
- `width`: Gaussian width (default 50)

**Sources:** [libml/input_pipeline.py:615-984]()

## Class Filtering and Task Construction

The following diagram illustrates how class filtering constructs continual learning tasks:

```mermaid
graph LR
    subgraph "Input"
        DS["Dataset<br/>(all classes)"]
        CFG["Config<br/>num_tasks<br/>num_classes_per_task<br/>rand_seed"]
    end
    
    subgraph "Class Selection"
        CO["class_order = np.arange(total_classes)<br/>Optional: np.random.permutation"]
        AC["allowed_classes = class_order[<br/>task_id * num_classes_per_task:<br/>(task_id+1) * num_classes_per_task]"]
        CM2["class_mask = allowed_classes"]
    end
    
    subgraph "Filtering"
        AL["allowed_labels = tf.constant(allowed_classes)"]
        FF["filter_fn = functools.partial(<br/>class_filter,<br/>allowed_labels=allowed_labels)"]
        CF2["class_filter()<br/>Compares each example label<br/>with allowed_labels"]
    end
    
    subgraph "Output"
        FDS["Filtered Dataset<br/>(only selected classes)"]
    end
    
    DS --> CF2
    CFG --> CO
    CO --> AC
    AC --> CM2
    AC --> AL
    AL --> FF
    FF --> CF2
    CF2 --> FDS
```

**Sources:** [libml/input_pipeline.py:599-654]()

## Data Preprocessing Pipeline

Each benchmark uses dataset-specific preprocessing defined in `get_dataset_fns()`. The preprocessing varies by dataset type:

### ImageNet/ImageNet-R Preprocessing

- **Input size:** Configurable via `config.resize_size` (default 224)
- **Crop size:** Configurable via `config.input_size`
- **Normalization:** Mean/std normalization using `IMAGENET_DEFAULT_MEAN` and `IMAGENET_DEFAULT_STD`
- **Training:** Random crop, horizontal flip
- **Evaluation:** Resize and center crop

**ImageNet-R specific:** Label mapping from original ImageNet labels to 0-199 range using `IR_LABEL_MAP_TF` from [helper/imagenet_r.py]().

**Sources:** [libml/input_pipeline.py:95-159]()

### CIFAR/SVHN Preprocessing

- **Input size:** 32 (native) or configurable for ViT models
- **Normalization:** CIFAR-10/CIFAR-100 specific mean/std
- **Training:** Random crop with padding, horizontal flip
- **Evaluation:** No augmentation, just normalization
- **ViT mode:** Resizes to `config.resize_size` (e.g., 224) for pretrained ViT

**Sources:** [libml/input_pipeline.py:239-321]()

### MNIST Variants Preprocessing

- **Input size:** 28 (native) or configurable for ViT models
- **Color conversion:** Grayscale to RGB conversion for ViT compatibility
- **Normalization:** Uses CIFAR-10 mean/std after conversion
- **ViT mode:** Resizes and converts to RGB

**Sources:** [libml/input_pipeline.py:322-407]()

### CORe50 Preprocessing

- **Input size:** 128 (native) or configurable for ViT models
- **Normalization:** CIFAR-10 mean/std
- **Split:** 80/20 train/test split when `config.split_core50=True`
- **ViT mode:** Resizes to match ViT input requirements

**Sources:** [libml/input_pipeline.py:160-237]()

## Dataset Statistics and Metadata

Each benchmark creation function returns four key outputs:

```mermaid
graph TD
    subgraph "Benchmark Creation Function"
        BCF["create_continual_datasets()<br/>create_split_imagenet_r()<br/>create_5datasets()<br/>create_core50()<br/>create_gaussian_cifar100()"]
    end
    
    subgraph "Outputs"
        TDL["train_ds_list: List[tf.data.Dataset]<br/>Training dataset for each task"]
        EDL["eval_ds_list: List[tf.data.Dataset]<br/>Evaluation dataset for each task"]
        CSL["class_stats_list: List[Tuple[int, int]]<br/>Format: (num_train_examples, num_test_examples)<br/>per task"]
        CML["class_mask_list: List[np.ndarray]<br/>Class indices present in each task"]
    end
    
    BCF --> TDL
    BCF --> EDL
    BCF --> CSL
    BCF --> CML
```

### class_stats_list Format

The `class_stats_list` contains tuples of `(train_examples, test_examples)` for each task:

- **Split CIFAR-100:** Computed via `get_number_filtered_examples()` from [helper/class_stats.py]()
- **Split ImageNet-R:** Computed via `get_imagenet_r_class_stats()` at [libml/input_pipeline.py:694-717]()
- **5-Datasets:** Extracted from dataset info splits
- **CORe50:** Training examples per session, shared test set size
- **Gaussian CIFAR-100:** Computed from `num_train_steps_per_task * batch_size * device_count`

### class_mask_list Format

The `class_mask_list` contains numpy arrays of class indices for each task:

- **Split CIFAR-100:** Indices from class ordering (e.g., `[0,1,2,...,9]` for task 0)
- **Split ImageNet-R:** Indices 0-199 distributed across 10 tasks
- **5-Datasets:** Sequential ranges `[0-9]`, `[10-19]`, ..., `[40-49]`
- **CORe50:** All 50 classes `[0-49]` for each task
- **Gaussian CIFAR-100:** Variable class sets based on Gaussian schedule

**Sources:** [libml/input_pipeline.py:615-984]()

## Special Dataset Handling

### not-MNIST Dataset

The not-MNIST dataset requires special handling as it's not in the standard TFDS catalog:

1. Manual download from http://yaroslavvb.com/upload/notMNIST/
2. Conversion to TFDS format following https://www.tensorflow.org/datasets/add_dataset
3. Path configuration at `PATH_TO_NOT_MNIST` in [libml/input_pipeline.py:326]()
4. 80/20 train/test split from single "train" split

**Sources:** [README.md:43-47](), [libml/input_pipeline.py:323-342]()

### CORe50 Dataset

CORe50 also requires manual setup:

1. Download from https://vlomonaco.github.io/core50/
2. Conversion to TFDS format
3. Path configuration at `PATH_TO_CORE50` in [libml/input_pipeline.py:161]()
4. Multiple dataset splits: `core50_s1`, `core50_s2`, ..., `core50_test`

**Sources:** [README.md:43-47](), [libml/input_pipeline.py:160-237]()

### ImageNet-R Label Mapping

ImageNet-R uses a subset of 200 classes from ImageNet-21k. The repository provides:

- `IR_LABEL_LIST_NP`: Numpy array mapping sequential indices (0-199) to original ImageNet class IDs
- `IR_LABEL_MAP_TF`: TensorFlow constant for efficient label conversion during preprocessing

Label conversion occurs in `train_preprocess()` and `eval_preprocess()` at [libml/input_pipeline.py:441-448]() and [libml/input_pipeline.py:457-464]().

**Sources:** [libml/input_pipeline.py:29-30](), [libml/input_pipeline.py:437-468]()

## Augmentation and Batch Processing

The data pipeline supports optional augmentation and batch-level processing:

### Per-Example Augmentation

Configured via `config.augment`, `config.colorjitter`, and `config.random_erasing`:

- Applied in `get_augment_preprocess()` from [libml/preprocess.py]()
- Includes: AutoAugment, RandAugment, Color jittering, Random erasing
- See Data Augmentation ([#5.7](#5.7)) for details

### Batch-Level Augmentation

Configured via `config.mix`:

- Applied via `preprocess_with_per_batch_rng()` at [libml/input_pipeline.py:43-75]()
- Includes: Mixup, CutMix
- Uses deterministic RNG per batch for reproducibility
- Created by `create_mix_augment()` from [libml/preprocess.py]()

**Sources:** [libml/input_pipeline.py:43-75](), [libml/input_pipeline.py:88-91](), [libml/input_pipeline.py:502-509]()

## Usage in Training

The benchmark creation functions are called from `main.py` and used in `train_continual.py`:

1. **Configuration:** Benchmark parameters specified in config files (see Configuration Guide [#7](#7))
2. **Creation:** Appropriate function called based on `config.dataset`
3. **Iteration:** `train_continual.py` iterates through `train_ds_list` and `eval_ds_list`
4. **Evaluation:** `class_mask_list` used to mask logits during task-specific evaluation

For complete training pipeline details, see Training Pipeline ([#4.2](#4.2)).

**Sources:** [libml/input_pipeline.py:1-985](), [README.md:1-114]()

---

