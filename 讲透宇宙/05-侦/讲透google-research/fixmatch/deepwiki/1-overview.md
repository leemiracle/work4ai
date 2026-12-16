<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/fixmatch · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fixmatch.py](fixmatch.py)
- [media/FixMatch diagram.png](media/FixMatch diagram.png)
- [uda.py](uda.py)

</details>



This document provides an overview of the FixMatch repository, a semi-supervised learning framework for image classification that achieves state-of-the-art performance using a simple yet effective approach. FixMatch combines consistency regularization and pseudo-labeling to leverage unlabeled data during model training.

For information about installation and running experiments, see [Installation and Usage](#1.2).

## FixMatch Algorithm

FixMatch uses a simple principle: weak augmentations of unlabeled images create pseudo-labels that supervise strongly augmented versions of the same images. The key innovation is filtering these pseudo-labels based on confidence before using them for training.

### FixMatch Algorithm Diagram

```mermaid
flowchart TD
    datasets[(TFRecord Datasets)] --> |"create_datasets.py"| preprocess["Data Preprocessing"]
    preprocess --> labeledData["Labeled Data"]
    preprocess --> unlabeledData["Unlabeled Data"]
    
    labeledData --> |"Weak Augmentation"| augLabeledData["Augmented Labeled Data"]
    unlabeledData --> |"Weak Augmentation"| weakAugUnlabeled["Weakly Augmented Unlabeled"]
    unlabeledData --> |"Strong Augmentation"| strongAugUnlabeled["Strongly Augmented Unlabeled"]
    
    augLabeledData --> model["FixMatch Model"]
    weakAugUnlabeled --> model
    strongAugUnlabeled --> model
    
    model --> |"Forward Pass"| supervisedLoss["Supervised Loss"]
    model --> |"Forward Pass"| pseudoLabels["Generate Pseudo-Labels"]
    pseudoLabels --> |"Confidence Thresholding"| filteredPseudoLabels["Filtered Pseudo-Labels"]
    strongAugUnlabeled --> unsupervisedLoss["Unsupervised Loss"]
    filteredPseudoLabels --> unsupervisedLoss
    
    supervisedLoss --> totalLoss["Total Loss"]
    unsupervisedLoss --> totalLoss
    totalLoss --> optimizer["Optimizer"]
    optimizer --> updatedModel["Updated Model Parameters"]
```

Sources:
- [fixmatch.py:86-119]() - Loss computation implementation
- [fixmatch.py:47-83]() - Training loop implementation
- [README.md:8]() - Original algorithm diagram

### Key Components

1. **Data Augmentation**:
   - **Weak Augmentation**: Simple transformations (flips, shifts) for labeled data and generating pseudo-labels
   - **Strong Augmentation**: More aggressive transformations (CTAugment plus Cutout) for consistency regularization

2. **Pseudo-Labeling**:
   - Generate predictions from weakly-augmented unlabeled data
   - Filter predictions based on confidence threshold (default: 0.95)
   - Use filtered predictions as targets for strongly-augmented versions

3. **Loss Computation**:
   - **Supervised Loss**: Standard cross-entropy on labeled data
   - **Unsupervised Loss**: Cross-entropy between predictions on strongly-augmented unlabeled data and pseudo-labels
   - **Total Loss**: Weighted sum of supervised and unsupervised losses: `Loss = L_supervised + wu * L_unsupervised`

Sources:
- [fixmatch.py:107-119]() - Loss computation
- [fixmatch.py:130-131]() - Loss weighting and optimization

## System Architecture

The FixMatch codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Core Components"
        fixmatch["fixmatch.py"]
        uda["uda.py"]
        dataset_creation["scripts/create_datasets.py"]
    end

    subgraph "Ablation Studies"
        ab_sharpen["ab_fixmatch_sharpen.py"]
        ab_adam["ab_fixmatch_adam.py"]
        ab_anchoring["ab_fixmatch_anchoring.py"]
        ab_linearlr["ab_fixmatch_linearlr.py"]
        ab_meanteacher["ab_fixmatch_meanteacher.py"]
        ab_momentum["ab_fixmatch_momentum.py"]
        ab_ra["ab_fixmatch_ra.py"]
    end

    subgraph "Support Libraries"
        libml["libml/ (data, models, utils)"]
        cta["cta/ (CTAugment)"]
    end

    subgraph "ImageNet Implementation"
        imagenet_fixmatch["imagenet/fixmatch.py"]
        imagenet_supervised["imagenet/supervised.py"]
        imagenet_training["imagenet/training.py"]
        imagenet_prep["imagenet/prep_imagenet_data"]
    end
    
    dataset_creation --> fixmatch
    dataset_creation --> uda
    
    fixmatch --> ab_sharpen
    fixmatch --> ab_adam
    fixmatch --> ab_anchoring
    fixmatch --> ab_linearlr
    fixmatch --> ab_meanteacher
    fixmatch --> ab_momentum
    fixmatch --> ab_ra
    
    fixmatch --> libml
    uda --> libml
    fixmatch --> cta
    
    fixmatch --> imagenet_fixmatch
    imagenet_training --> imagenet_fixmatch
    imagenet_training --> imagenet_supervised
    imagenet_prep --> imagenet_fixmatch
```

Sources:
- Repository file structure
- [README.md:10-59]() - Repository organization and components

### Core Classes

The main implementation is in the `FixMatch` class which extends `CTAReMixMatch`:

```mermaid
classDiagram
    CTAReMixMatch <|-- FixMatch
    
    class FixMatch {
        +AUGMENT_POOL_CLASS: AugmentPoolCTACutOut
        +train(train_nimg, report_nimg): void
        +model(batch, lr, wd, wu, confidence, uratio, ema): EasyDict
    }
    
    class CTAReMixMatch {
        +train_step(session, gen_labeled, gen_unlabeled): void
        +gen_labeled_fn(data): function
        +gen_unlabeled_fn(data): function
        +classifier(x, training, getter): object
    }
    
    AugmentPool <|-- AugmentPoolCTA
    AugmentPoolCTA <|-- AugmentPoolCTACutOut
    
    class AugmentPoolCTACutOut {
        +numpy_apply_policies(arglist): dict
    }
```

Sources:
- [fixmatch.py:29-46]() - `AugmentPoolCTACutOut` and `FixMatch` class definitions
- [fixmatch.py:44-138]() - FixMatch implementation methods

### Key Configuration Parameters

The FixMatch implementation exposes several configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `confidence` | 0.95 | Threshold for pseudo-label filtering |
| `wd` | 0.0005 | Weight decay regularization |
| `wu` | 1.0 | Weight for unsupervised loss |
| `filters` | 32 | Filter size for convolutions |
| `repeat` | 4 | Number of residual layers per stage |
| `scales` | varies | Number of downscalings in classifier |
| `uratio` | 7 | Unlabeled batch size ratio |
| `augment` | 'd.d.d' | Augmentation configuration |

Sources:
- [fixmatch.py:163-176]() - Default parameter settings

## Training Process

The FixMatch training process involves several key steps:

```mermaid
flowchart TD
    prep["Dataset Preparation"] --> train["Training Loop"]
    
    subgraph "Dataset Preparation"
        createDatasets["scripts/create_datasets.py"] --> createUnlabeled["scripts/create_unlabeled.py"]
        createDatasets --> createSplit["scripts/create_split.py"]
        createUnlabeled --> tfrecords["TFRecord Files"]
        createSplit --> tfrecords
    end
    
    subgraph "Training Loop"
        loadData["Load Dataset"] --> parseData["Parse Data"]
        parseData --> augmentData["Augment Data"]
        augmentData --> batchData["Batch Data"]
        batchData --> trainStep["Training Step"]
        trainStep --> forwardPass["Forward Pass"]
        forwardPass --> computeLoss["Compute Losses"]
        computeLoss --> updateModel["Update Model"]
        updateModel --> saveCheckpoint["Save Checkpoint"]
    end
    
    tfrecords --> loadData
```

Sources:
- [README.md:22-53]() - Dataset preparation instructions
- [fixmatch.py:47-83]() - Training function implementation

### Data Processing Pipeline

1. **Dataset Creation**:
   - Datasets are downloaded and converted to TFRecord format
   - Data is split into labeled and unlabeled portions with various labeled set sizes
   - Scripts manage creation of different dataset splits (e.g., 10, 20, 40, 250 labeled examples)

2. **Data Loading and Augmentation**:
   - Labeled data is repeated, shuffled, parsed, and augmented
   - Unlabeled data undergoes the same process but with both weak and strong augmentation paths
   - Batching uses size `batch` for labeled data and `batch * uratio` for unlabeled data

3. **Augmentation Configuration**:
   - Controlled via `--augment` flag using format like `d.d.d` (three augmentation policies)
   - First position: augmentation for labeled examples
   - Second position: augmentation for weakly augmented unlabeled examples
   - Third position: augmentation for strongly augmented unlabeled examples

Sources:
- [README.md:101-107]() - Augmentation configuration explanation
- [fixmatch.py:52-56]() - Data loading and preparation

### Training Loop

1. **Session Setup**:
   - Configure TensorFlow session with checkpointing
   - Initialize data generators for labeled and unlabeled data

2. **Batch Processing**:
   - Generate labeled and unlabeled batches
   - Process through model to compute supervised and unsupervised losses
   - Update model parameters

3. **Monitoring and Checkpointing**:
   - Save checkpoints at regular intervals
   - Report training progress
   - Support for TensorBoard monitoring

Sources:
- [fixmatch.py:64-83]() - Training session setup and loop
- [README.md:134-140]() - Monitoring with TensorBoard

## Ablation Studies

The repository includes multiple ablation studies to analyze different aspects of FixMatch:

```mermaid
graph TD
    subgraph "Ablation Categories"
        direction TB
        augmentation["Augmentation Strategies"]
        optimization["Optimization Methods"]
        regularization["Regularization Techniques"]
        schedules["Learning Rate Schedules"]
    end
    
    augmentation --> ra["ab_fixmatch_ra.py (Random Augment)"]
    augmentation --> anchoring["ab_fixmatch_anchoring.py (Anchoring)"]
    
    optimization --> adam["ab_fixmatch_adam.py (Adam Optimizer)"]
    optimization --> momentum["ab_fixmatch_momentum.py (Momentum)"]
    
    regularization --> sharpen["ab_fixmatch_sharpen.py (Confidence Sharpening)"]
    regularization --> meanteacher["ab_fixmatch_meanteacher.py (Mean Teacher)"]
    
    schedules --> linearlr["ab_fixmatch_linearlr.py (Linear Learning Rate)"]
```

Sources:
- Repository file structure with ablation study files

### Key Ablation Variants

| Ablation | Description | Key Modification |
|----------|-------------|------------------|
| Adam | Tests Adam optimizer | Replaces SGD with momentum |
| Anchoring | Tests anchoring strategy | Modifies consistency targets |
| Linear LR | Tests linear learning rate | Replaces cosine decay |
| Mean Teacher | Tests mean teacher approach | Adds EMA of model predictions |
| Momentum | Tests momentum variations | Adjusts momentum parameter |
| RA | Tests Random Augment | Replaces CTAugment |
| Sharpen | Tests confidence sharpening | Adjusts pseudo-label distribution |

Sources:
- Ablation study file names and contents

## ImageNet Implementation

The repository includes a specialized implementation for ImageNet-scale datasets:

```mermaid
graph TD
    subgraph "ImageNet Directory Structure"
        prepData["prep_imagenet_data"]
        training["training.py"]
        fixmatch["fixmatch.py"]
        supervised["supervised.py"]
        
        subgraph "Support Directories"
            augment["augment/"]
            datasets["datasets/"]
            models["models/"]
        end
        
        prepData --> datasets
        datasets --> training
        augment --> training
        models --> training
        
        training --> fixmatch
        training --> supervised
    end
```

Sources:
- [README.md:57-59]() - Reference to ImageNet implementation
- Repository structure with ImageNet implementation files

The ImageNet implementation includes:

1. **Data Pipeline**: Specialized data preparation and sharding for large-scale datasets
2. **Augmentation Strategies**: Optimized augmentation policies for ImageNet 
3. **Model Architecture**: Larger network architectures (e.g., ResNet-50)
4. **Training Framework**: Framework for both supervised and semi-supervised training

Sources:
- Repository structure of ImageNet implementation
- [README.md:57-59]() - ImageNet implementation description

---

