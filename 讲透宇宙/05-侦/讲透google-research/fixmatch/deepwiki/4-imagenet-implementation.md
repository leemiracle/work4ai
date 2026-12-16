<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/fixmatch · page 4 ImageNet Implementation · fetched 2026-11-24 -->

# ImageNet Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imagenet/README.md](imagenet/README.md)
- [imagenet/fixmatch.py](imagenet/fixmatch.py)
- [imagenet/supervised.py](imagenet/supervised.py)

</details>



This page documents the implementation of FixMatch for ImageNet scale datasets. The ImageNet-specific implementation provides optimized code for training semi-supervised learning models on large-scale image classification tasks using either standard GPUs or Cloud TPUs. For information about the core FixMatch algorithm, see [FixMatch Algorithm](#2.1).

## Overview

The ImageNet implementation extends the core FixMatch algorithm to handle the computational and data challenges associated with the ImageNet dataset (1.2+ million images across 1,000 classes). This implementation includes specialized components for:

1. Efficient data loading and preprocessing at scale
2. ResNet50 model architecture optimized for ImageNet
3. Support for mixed precision training (bfloat16)
4. Distributed training strategies (multi-GPU and TPU)
5. Configurable augmentation strategies (RandAugment and CTAugment)

Sources: [imagenet/README.md:1-11](), [imagenet/fixmatch.py:14-29]()

## Architecture Diagram

### System Components and Data Flow

```mermaid
flowchart TD
    subgraph "Data Preparation"
        imgData("ImageNet Dataset")
        prepData["prep_imagenet_data"]
        splits["Data Splits (10% labeled)"]
    end

    subgraph "Training Framework"
        trainExp["training.Experiment"]
        fixExp["FixmatchExperiment"]
        supExp["SupervisedExperiment"]
    end

    subgraph "Augmentation"
        augmenter["create_ssl_augmenter"]
        supAug["Supervised Augmenter"]
        unsupAug["Unsupervised Augmenter"]
        randAug["RandAugment"]
        ctAug["CTAugment"]
    end

    subgraph "Model"
        resnet["ResNet50"]
        ema["EMA Model"]
    end

    subgraph "Training Components"
        optimizer["SGD with Momentum"]
        lr["ConfigurableLearningRateSchedule"]
        losses["Supervised + Unsupervised Loss"]
    end

    imgData --> prepData
    prepData --> splits
    splits --> fixExp
    
    trainExp --> fixExp
    trainExp --> supExp
    
    fixExp --> augmenter
    augmenter --> supAug
    augmenter --> unsupAug
    supAug --> randAug
    supAug --> ctAug
    unsupAug --> randAug
    unsupAug --> ctAug
    
    fixExp --> resnet
    fixExp --> ema
    supExp --> resnet
    supExp --> ema
    
    fixExp --> optimizer
    fixExp --> lr
    fixExp --> losses
    supExp --> optimizer
    supExp --> lr
```

Sources: [imagenet/fixmatch.py:42-69](), [imagenet/fixmatch.py:71-119](), [imagenet/supervised.py:33-101]()

## Experiment Classes

The ImageNet implementation is organized around two main experiment classes:

1. **FixmatchExperiment**: Implements semi-supervised learning using the FixMatch algorithm
2. **SupervisedExperiment**: Implements supervised learning baseline

Both classes extend the base `training.Experiment` class and override methods to customize the data pipeline, model creation, and training steps.

### Class Inheritance Diagram

```mermaid
classDiagram
    class Experiment {
        +__init__(distribution_strategy, hparams)
        +create_dataset()
        +create_model()
        +train_step()
        +save_train_metrics()
        +get_current_train_step()
        +train_and_eval()
    }
    
    class FixmatchExperiment {
        +__init__(distribution_strategy, hparams)
        +create_dataset()
        +create_model()
        +train_step()
        +save_train_metrics()
        +get_current_train_step()
    }
    
    class SupervisedExperiment {
        +__init__(distribution_strategy, hparams)
        +create_dataset()
        +create_model()
        +train_step()
        +save_train_metrics()
        +get_current_train_step()
    }
    
    Experiment <|-- FixmatchExperiment
    Experiment <|-- SupervisedExperiment
```

Sources: [imagenet/fixmatch.py:43-203](), [imagenet/supervised.py:33-162]()

## Data Pipeline

The ImageNet implementation has a specialized data pipeline for processing the large-scale dataset efficiently:

1. **Data Preparation**: The `prep_imagenet_data` scripts convert raw ImageNet data into semi-supervised splits with 10% labeled data.
2. **Dataset Creation**: The `create_dataset` method creates separate data streams for labeled and unlabeled data.
3. **Augmentation**: Different augmentation strategies are applied to labeled and unlabeled data:
   - Labeled data receives weak augmentation
   - Unlabeled data receives both weak and strong augmentation (for consistency regularization)

### Data Pipeline Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `datasets.make_ssl_train_eval_datasets` | Creates training and evaluation datasets with both supervised and unsupervised components | [imagenet/fixmatch.py:55-68]() |
| `datasets.make_train_eval_datasets` | Creates training and evaluation datasets for supervised learning | [imagenet/supervised.py:44-57]() |
| `create_ssl_augmenter` | Creates weak and strong augmentation functions for semi-supervised learning | [imagenet/fixmatch.py:53-54]() |
| `create_augmenter` | Creates augmentation function for supervised learning | [imagenet/supervised.py:43-44]() |

Sources: [imagenet/fixmatch.py:51-69](), [imagenet/supervised.py:42-57](), [imagenet/README.md:5-8]()

## Model Creation

The ImageNet implementation uses ResNet50 as the backbone architecture:

1. **Model Initialization**: Creates a ResNet50 model with the appropriate number of output classes
2. **EMA Model** (Optional): Creates an Exponential Moving Average (EMA) version of the model for more stable predictions
3. **Mixed Precision** (Optional): Enables bfloat16 precision for faster training, especially on TPUs

### Model Components

```mermaid
flowchart TD
    subgraph "Model Components"
        resnet["ResNet50 Model Creator"]
        model["Main Model"]
        emaModel["EMA Model (optional)"]
        bfloat["BFloat16 Policy (optional)"]
    end
    
    subgraph "Training Metrics"
        totalLoss["training_loss"]
        xeLoss["training_loss_xe"]
        xeuLoss["training_loss_xeu"]
        wdLoss["training_loss_wd"]
        accuracy["training_accuracy"]
    end
    
    resnet --> model
    resnet --> emaModel
    bfloat --> model
    bfloat --> emaModel
    
    model --> totalLoss
    model --> xeLoss
    model --> xeuLoss
    model --> wdLoss
    model --> accuracy
```

Sources: [imagenet/fixmatch.py:71-119](), [imagenet/supervised.py:59-101]()

## Training Process

The FixMatch training process involves the following steps:

1. **Forward Pass**: Process labeled and unlabeled data through the model
2. **Loss Calculation**:
   - Supervised loss from labeled data
   - Unsupervised loss from pseudo-labeled unlabeled data (with confidence thresholding)
   - Weight decay regularization
3. **Gradient Update**: Update model parameters using SGD with momentum
4. **EMA Update** (Optional): Update the EMA model parameters
5. **Metrics Tracking**: Update training metrics for monitoring progress

### FixMatch Training Loop

```mermaid
sequenceDiagram
    participant Dataset
    participant Model
    participant Optimizer
    
    loop For each batch
        Dataset->>Model: Labeled data (weak augmentation)
        Dataset->>Model: Unlabeled data (weak augmentation)
        Dataset->>Model: Unlabeled data (strong augmentation)
        
        Model->>Model: Generate logits for all inputs
        Model->>Model: Generate pseudo-labels from weakly augmented unlabeled data
        Model->>Model: Apply confidence threshold (>= 0.7)
        
        Model->>Model: Calculate supervised loss (labeled data)
        Model->>Model: Calculate unsupervised loss (pseudo-labeled data)
        Model->>Model: Calculate weight decay loss
        Model->>Model: Combine losses with appropriate weights
        
        Model->>Optimizer: Compute gradients
        Optimizer->>Model: Update model parameters
        
        Model->>Model: Update EMA model (if enabled)
        Model->>Model: Update metrics
    end
```

Sources: [imagenet/fixmatch.py:121-183](), [imagenet/supervised.py:103-145]()

## Semi-Supervised Learning Specifics

The FixMatch implementation for ImageNet incorporates several important components for semi-supervised learning:

1. **Dual-batch Processing**: Processes both labeled and unlabeled data in each training step
2. **Pseudo-labeling**: Generates pseudo-labels for unlabeled data using model predictions
3. **Confidence Thresholding**: Applies a confidence threshold (default: 0.7) to filter unreliable pseudo-labels
4. **Consistency Regularization**: Enforces consistency between weak and strong augmentations of unlabeled data

### FixMatch Loss Calculation

```mermaid
flowchart TD
    subgraph "Input Data"
        sup["Supervised Images"]
        unsup["Unsupervised Images (Weak Aug)"]
        unsupAug["Unsupervised Images (Strong Aug)"]
    end
    
    subgraph "Forward Pass"
        model["ResNet50 Model"]
        logitSup["Supervised Logits"]
        logitUnsup["Unsupervised Logits (Weak)"]
        logitAugUnsup["Unsupervised Logits (Strong)"]
    end
    
    subgraph "Loss Calculation"
        lossSup["Supervised Loss (Cross-Entropy)"]
        pseudoLabels["Pseudo-Labels"]
        confThreshold["Confidence Threshold >= 0.7"]
        lossUnsup["Unsupervised Loss (Masked)"]
        weightDecay["Weight Decay Loss"]
        totalLoss["Total Loss"]
    end
    
    sup --> model
    unsup --> model
    unsupAug --> model
    
    model --> logitSup
    model --> logitUnsup
    model --> logitAugUnsup
    
    logitSup --> lossSup
    logitUnsup --> pseudoLabels
    pseudoLabels --> confThreshold
    confThreshold --> lossUnsup
    logitAugUnsup --> lossUnsup
    
    lossSup --> totalLoss
    lossUnsup --> totalLoss
    weightDecay --> totalLoss
```

Sources: [imagenet/fixmatch.py:131-160]()

## Deployment Options

The ImageNet implementation supports deployment on both GPUs and Cloud TPUs:

### GPU Training

* Runs on standard GPUs with appropriate CUDA and cuDNN support
* Suitable for smaller-scale experiments or when TPUs are not available
* Uses standard TensorFlow execution

### TPU Training

* Leverages Google Cloud TPUs for accelerated training
* Supports bfloat16 precision for optimal TPU performance
* Requires data and models to be stored on Google Cloud Storage
* Uses TPU-specific distribution strategies

```mermaid
flowchart TD
    subgraph "Deployment Options"
        trainStart["Training Entry Point"]
        strategy["Distribution Strategy"]
    end
    
    subgraph "GPU Setup"
        gpuStrat["MirroredStrategy"]
        gpuTraining["Multi-GPU Training"]
    end
    
    subgraph "TPU Setup"
        tpuResolver["TPU Resolver"]
        tpuStrat["TPUStrategy"]
        tpuTraining["TPU Training"]
    end
    
    trainStart --> strategy
    strategy --> gpuStrat
    strategy --> tpuStrat
    
    gpuStrat --> gpuTraining
    tpuStrat --> tpuTraining
```

Sources: [imagenet/README.md:40-89]()

## Configuration Options

The ImageNet implementation provides extensive configuration options to customize training:

### Key Hyperparameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `uratio` | Ratio of unsupervised to supervised batch size | 5 |
| `fixmatch.wu` | Weight for unsupervised loss | 10.0 |
| `fixmatch.confidence` | Confidence threshold for pseudo-labels | 0.7 |
| `num_epochs` | Number of training epochs | Varies |
| `learning_rate.base_lr` | Base learning rate | Scaled by batch size |
| `learning_rate.warmup_epochs` | Number of warmup epochs | 50 |
| `learning_rate.decay_epochs` | Number of decay epochs | 500 |
| `augment.type` | Type of augmentation strategy (`randaugment` or `cta`) | - |
| `use_ema` | Whether to use EMA model | - |
| `bfloat16` | Whether to use bfloat16 precision | `false` for GPU, `true` for TPU |

### Command Line Arguments

| Argument | Description |
|----------|-------------|
| `--imagenet_data` | Path to ImageNet data directory |
| `--model_dir` | Directory to save model checkpoints |
| `--steps_per_run` | Number of steps between evaluations |
| `--per_worker_batch_size` | Batch size per worker (GPU or TPU core) |
| `--dataset` | Dataset name (e.g., `imagenet128116.1` for 10% ImageNet) |
| `--hparams` | JSON string of hyperparameters |
| `--tpu` | TPU address (for TPU training only) |

Sources: [imagenet/README.md:92-110](), [imagenet/fixmatch.py:34-40]()

## Conclusion

The ImageNet implementation in the FixMatch repository provides a scalable and efficient way to train semi-supervised learning models on large-scale image classification tasks. By leveraging advanced augmentation strategies, distributed training, and optimized model architectures, it enables effective semi-supervised learning even on datasets as large as ImageNet.

---

