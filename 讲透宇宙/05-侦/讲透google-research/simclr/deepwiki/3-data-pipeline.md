<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/simclr · page 3 Data Pipeline · fetched 2026-11-24 -->

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.py](data.py)
- [data_util.py](data_util.py)
- [tf2/data.py](tf2/data.py)
- [tf2/data_util.py](tf2/data_util.py)

</details>



The SimCLR data pipeline is responsible for loading, preprocessing, and augmenting images for both pretraining (self-supervised learning) and fine-tuning (supervised learning) phases. This document provides a technical overview of how data flows through the system, from raw images to batched training samples.

For information about specific augmentations used in SimCLR, see [Image Augmentations](#3.1).

## 1. Data Pipeline Overview

The SimCLR data pipeline is designed with flexibility to support both self-supervised pretraining and supervised fine-tuning workflows. The pipeline consists of several key components:

1. **Data Loading**: Loading datasets from TensorFlow Datasets (TFDS)
2. **Data Preprocessing**: Applying transformations and augmentations to images
3. **Batch Creation**: Batching examples and preparing them for training
4. **Training Mode Logic**: Handling different training modes (pretrain vs. finetune)

```mermaid
flowchart TD
    subgraph "Data Pipeline Flow"
        TFDS[["TensorFlow Datasets"]]
        BuildInputFn["build_input_fn"]
        Preprocess["preprocess_image"]
        MapFn["map_fn: Create Image View(s)"]
        Batch["Batch Processing"]
        
        TFDS --> BuildInputFn
        BuildInputFn --> MapFn
        MapFn --> Preprocess
        Preprocess --> Batch
    end
    
    subgraph "Training Mode Logic"
        MapFn --> TrainModeCheck{"Training Mode?"}
        TrainModeCheck -->|"Pretrain"| TwoViews["Generate Two Views\nper Image"]
        TrainModeCheck -->|"Finetune"| SingleView["Use Single View\nper Image"]
    end
    
    subgraph "Distribution Strategy"
        Batch --> Strategy["Distribution Strategy"]
        Strategy --> TPU["TPU"]
        Strategy --> GPU["GPU"]
    end
```

Sources: [tf2/data.py:29-99](), [data.py:103-149]()

## 2. Data Loading

SimCLR uses TensorFlow Datasets (TFDS) as the primary data source. The system supports ImageNet and CIFAR-10 datasets, as well as custom ImageNet subsets for semi-supervised learning experiments.

### 2.1 Input Function Building

The primary entry point for data loading is the `build_input_fn` function, which creates a function that configures dataset loading, preprocessing, and batching:

```mermaid
flowchart LR
    subgraph "Input Function Building"
        Build["build_input_fn()"]
        Input["_input_fn()"]
        MapFn["map_fn()"]
        Dataset["builder.as_dataset()"]
        Preprocess["get_preprocess_fn()"]
        
        Build --> Input
        Input --> Preprocess
        Input --> MapFn
        Input --> Dataset
    end
    
    subgraph "Dataset Configuration"
        Dataset --> Split["Dataset Split:\ntrain_split or eval_split"]
        Dataset --> Shuffle["Shuffle if training"]
        Dataset --> Cache["Optional caching"]
    end
    
    subgraph "Distribution Setup"
        Input --> DistStrategy["Distribution Strategy"]
        DistStrategy --> PerReplica["Per-replica batch size"]
    end
```

Sources: [tf2/data.py:29-99](), [data.py:103-149]()

The TensorFlow 2 implementation also provides a `build_distributed_dataset` function that integrates with TensorFlow's distribution strategies for multi-device training:

```python
def build_distributed_dataset(builder, batch_size, is_training, strategy, topology):
  input_fn = build_input_fn(builder, batch_size, topology, is_training)
  return strategy.distribute_datasets_from_function(input_fn)
```

Sources: [tf2/data.py:95-98]()

## 3. Image Preprocessing

At the core of SimCLR's success is its image preprocessing pipeline, which applies various augmentations to create multiple views of the same image for contrastive learning.

### 3.1 Preprocessing Pipeline

The preprocessing is different for training and evaluation phases:

```mermaid
flowchart TD
    Image["Input Image"] --> ConvertType["Convert to float32"]
    ConvertType --> ModeCheck{"is_training?"}
    
    ModeCheck -->|"Yes"| Train["preprocess_for_train()"]
    ModeCheck -->|"No"| Eval["preprocess_for_eval()"]
    
    Train --> RandomCrop["random_crop_with_resize()"]
    Train --> RandomFlip["Random horizontal flip"]
    Train --> ColorJitter["random_color_jitter()"]
    
    Eval --> CenterCrop["center_crop()"]
    
    RandomCrop & RandomFlip & ColorJitter --> ClipValues1["Clip values to [0,1]"]
    CenterCrop --> ClipValues2["Clip values to [0,1]"]
```

Sources: [tf2/data_util.py:443-518](), [data_util.py:447-519]()

### 3.2 Key Augmentation Functions

SimCLR uses several key augmentation functions to create diverse views of images:

1. **Random Crop and Resize**
   - Randomly crops an image and resizes it to the target dimensions
   - Implementation: `random_crop_with_resize()` → `crop_and_resize()` → `distorted_bounding_box_crop()`
   
2. **Color Jittering**
   - Randomly adjusts brightness, contrast, saturation, and hue
   - Implementation: `random_color_jitter()` → `color_jitter()` → (`color_jitter_rand()` or `color_jitter_nonrand()`)
   
3. **Random Grayscale**
   - Randomly converts images to grayscale with a probability of 0.2
   - Implementation: `to_grayscale()`
   
4. **Gaussian Blur**
   - Applies a Gaussian blur with random sigma
   - Implementation: `random_blur()` → `gaussian_blur()`

Sources: [tf2/data_util.py:25-410](), [data_util.py:32-414]()

### 3.3 SimCLRv1 vs SimCLRv2 Augmentations

The codebase contains implementation differences between SimCLRv1 and SimCLRv2, particularly in the color augmentation:

```python
def random_brightness(image, max_delta, impl='simclrv2'):
  """A multiplicative vs additive change of brightness."""
  if impl == 'simclrv2':
    factor = tf.random.uniform([], tf.maximum(1.0 - max_delta, 0), 1.0 + max_delta)
    image = image * factor
  elif impl == 'simclrv1':
    image = tf.image.random_brightness(image, max_delta=max_delta)
  else:
    raise ValueError('Unknown impl {} for random brightness.'.format(impl))
  return image
```

SimCLRv2 uses a multiplicative brightness adjustment, while SimCLRv1 uses an additive adjustment.

Sources: [tf2/data_util.py:33-43](), [data_util.py:41-51]()

## 4. Batch Processing and Training Modes

SimCLR has two distinct training modes that affect how data is processed:

### 4.1 Pretraining vs. Fine-tuning

```mermaid
flowchart TD
    subgraph "Pretraining Mode"
        PretrainInput["Input Image"] --> TwoViews["Generate Two Views"]
        TwoViews --> View1["Apply Augmentations (View 1)"]
        TwoViews --> View2["Apply Augmentations (View 2)"]
        View1 & View2 --> Concat["Concatenate Views"]
        Concat --> ZeroLabels["Set Zero Labels"]
    end
    
    subgraph "Fine-tuning Mode"
        FinetuneInput["Input Image"] --> SingleView["Single View"]
        SingleView --> LessAugment["Apply Fewer Augmentations"]
        LessAugment --> OneHot["One-Hot Encode Labels"]
    end
```

Sources: [tf2/data.py:52-62](), [data.py:120-131]()

### 4.2 Key Differences Between Modes

| Aspect | Pretraining Mode | Fine-tuning Mode |
|--------|-----------------|-----------------|
| Number of views | Two per image | One per image |
| Augmentation strength | Stronger (with color jitter) | Weaker (no color jitter) |
| Label handling | Zero labels (unsupervised) | One-hot encoded class labels |
| Loss function | Contrastive loss | Cross-entropy loss |

The pretraining mode generates two differently augmented views of the same image for contrastive learning:

```python
def map_fn(image, label):
  """Produces multiple transformations of the same batch."""
  if is_training and FLAGS.train_mode == 'pretrain':
    xs = []
    for _ in range(2):  # Two transformations
      xs.append(preprocess_fn_pretrain(image))
    image = tf.concat(xs, -1)
  else:
    image = preprocess_fn_finetune(image)
  label = tf.one_hot(label, num_classes)
  return image, label
```

Sources: [tf2/data.py:52-62](), [data.py:120-131]()

## 5. Implementation Details

### 5.1 TensorFlow 1.x vs. TensorFlow 2.x Implementation

The repository contains both TensorFlow 1.x and TensorFlow 2.x implementations of the data pipeline. Key differences include:

| Feature | TensorFlow 1.x (data.py) | TensorFlow 2.x (tf2/data.py) |
|---------|--------------------------|------------------------------|
| TF API | tf.compat.v1 | tf.compat.v2 |
| Distribution | TPUEstimator-based | tf.distribute.Strategy |
| Dataset iteration | One-shot iterator | Direct iteration |
| Padding | Custom padding function | Simplified with drop_remainder |
| Performance options | Limited | Enhanced (slack, deterministic) |

### 5.2 Performance Optimizations

The TensorFlow 2.x implementation includes several performance optimizations:

```python
if is_training:
  options = tf.data.Options()
  options.experimental_deterministic = False
  options.experimental_slack = True
  dataset = dataset.with_options(options)
```

These optimizations allow for:
- Non-deterministic ordering for better parallelism
- Slack in the pipeline for improved throughput
- Automatic tuning of parallelism with AUTOTUNE

Sources: [tf2/data.py:78-82](), [tf2/data.py:86-89]()

## 6. Diagram: Complete Data Pipeline Flow

Below is a comprehensive view of the data processing pipeline from raw data to training:

```mermaid
flowchart TD
    subgraph "Data Sources"
        TFDS[["TensorFlow Datasets"]]
        ImageNet["ImageNet"]
        CIFAR["CIFAR-10"]
        Subsets["ImageNet Subsets"]
    end
    
    subgraph "Data Loading"
        BuildInput["build_input_fn()"]
        InputFn["_input_fn()"]
    end
    
    subgraph "Preprocessing"
        MapFn["map_fn()"]
        PreprocessImg["preprocess_image()"]
        PreprocessTrain["preprocess_for_train()"]
        PreprocessEval["preprocess_for_eval()"]
    end
    
    subgraph "Augmentations"
        RandomCrop["random_crop_with_resize()"]
        ColorJitter["random_color_jitter()"]
        Grayscale["to_grayscale()"]
        Blur["random_blur()"]
        CenterCrop["center_crop()"]
    end
    
    subgraph "Batch Processing"
        BatchDS["dataset.batch()"]
        Prefetch["dataset.prefetch()"]
    end
    
    TFDS --> ImageNet & CIFAR
    ImageNet --> Subsets
    TFDS & ImageNet & CIFAR & Subsets --> BuildInput
    BuildInput --> InputFn
    InputFn --> MapFn
    
    MapFn --> TrainMode{"train_mode?"}
    TrainMode -->|"pretrain"| TwoViews["Generate Two Views"]
    TrainMode -->|"finetune"| SingleView["Single View"]
    
    TwoViews & SingleView --> PreprocessImg
    PreprocessImg --> IsTraining{"is_training?"}
    IsTraining -->|"Yes"| PreprocessTrain
    IsTraining -->|"No"| PreprocessEval
    
    PreprocessTrain --> RandomCrop --> ColorJitter --> Grayscale --> Blur
    PreprocessEval --> CenterCrop
    
    RandomCrop & ColorJitter & Grayscale & Blur & CenterCrop --> BatchDS
    BatchDS --> Prefetch
```

Sources: [tf2/data.py:16-115](), [tf2/data_util.py:16-518](), [data.py:16-165](), [data_util.py:16-519]()

## 7. Source Code Structure

The data pipeline is distributed across several key files in the codebase:

| File | Purpose |
|------|---------|
| `data.py` | TensorFlow 1.x implementation of the data pipeline |
| `tf2/data.py` | TensorFlow 2.x implementation of the data pipeline |
| `data_util.py` | TensorFlow 1.x implementation of image preprocessing functions |
| `tf2/data_util.py` | TensorFlow 2.x implementation of image preprocessing functions |

Each implementation provides the same functionality but is adapted to the respective TensorFlow version's API.

Sources: [tf2/data.py](), [tf2/data_util.py](), [data.py](), [data_util.py]()

---

