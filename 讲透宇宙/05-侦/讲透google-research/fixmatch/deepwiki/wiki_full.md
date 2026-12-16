# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fixmatch.py](fixmatch.py)
- [media/FixMatch diagram.png](media/FixMatch diagram.png)

</details>



This document describes the high-level architecture of the FixMatch semi-supervised learning system. It covers the core components, their relationships, and the data flow through the system. For specific details about the FixMatch algorithm implementation, see [FixMatch Algorithm](#2.1). For installation and usage instructions, see [Installation and Usage](#1.2).

## Overview

FixMatch is a semi-supervised learning framework that uses consistency regularization and pseudo-labeling. The codebase is organized around a core implementation that adapts the CTAReMixMatch model with a simplified approach focused on confidence-thresholded pseudo-labeling between weak and strong augmented views of unlabeled data.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core Components"
        CTAReMixMatch["CTAReMixMatch (Base Class)"]
        FixMatch["FixMatch Class"]
        UDA["UDA Class"]
        AugPool["AugmentPoolCTACutOut"]
    end

    subgraph "Data Flow"
        data["Dataset Creation/Management"]
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
        model["FixMatch Model"]
        evaluation["Evaluation"]
    end

    subgraph "Training Process"
        train["train() Method"]
        model_fn["model() Method"]
        supervised["Supervised Loss"]
        unsupervised["Unsupervised Loss"]
        total["Total Loss"]
    end

    CTAReMixMatch --> FixMatch
    FixMatch --> AugPool
    data --> labeled
    data --> unlabeled
    labeled --> model
    unlabeled --> model
    model --> train
    model --> model_fn
    model_fn --> supervised
    model_fn --> unsupervised
    supervised --> total
    unsupervised --> total
    total --> model
    model --> evaluation
```

Sources: [fixmatch.py:44-160](fixmatch.py:44-160), [README.md:1-180](README.md:1-180)

## Class Hierarchy

FixMatch inherits from CTAReMixMatch, which provides the foundation for the semi-supervised learning approach. The inheritance structure allows for common functionality to be shared while enabling FixMatch to implement its specific algorithm.

```mermaid
classDiagram
    CTAReMixMatch <|-- FixMatch
    CTAReMixMatch <|-- UDA
    augment.AugmentPoolCTA <|-- AugmentPoolCTACutOut

    class CTAReMixMatch {
        +classifier()
        +train()
        +model()
        +eval_checkpoint()
    }

    class FixMatch {
        +AUGMENT_POOL_CLASS: AugmentPoolCTACutOut
        +train()
        +model()
    }

    class UDA {
        +train()
        +model()
    }

    class AugmentPoolCTACutOut {
        +numpy_apply_policies(arglist)
    }
```

Sources: [fixmatch.py:29-43](fixmatch.py:29-43), [fixmatch.py:44-47](fixmatch.py:44-47)

## FixMatch Algorithm Flow

The central algorithm of FixMatch involves processing labeled and unlabeled data through different augmentation paths and combining supervised and unsupervised losses.

```mermaid
flowchart TD
    subgraph "Data Input"
        xt["xt_in (Labeled Data)"]
        x["x_in (Eval Images)"]
        y["y_in (Unlabeled Data: Weak, Strong)"]
        l["l_in (Labels)"]
    end

    subgraph "Data Processing"
        interleave["utils.interleave() - Merge batches"]
        logits["classifier() - Get logits"]
        deinterleave["utils.de_interleave() - Split logits"]
        split["Split logits"]
    end

    subgraph "Loss Calculation"
        logits_x["logits_x (Labeled)"]
        logits_weak["logits_weak (Unlabeled Weak)"]
        logits_strong["logits_strong (Unlabeled Strong)"]
        loss_xe["loss_xe (Supervised Loss)"]
        pseudoLabels["pseudo_labels (from Weak Aug)"]
        confidence["confidence thresholding"]
        loss_xeu["loss_xeu (Unsupervised Loss)"]
        totalLoss["Total Loss"]
    end

    subgraph "Optimization"
        optimizer["MomentumOptimizer"]
        ema["ExponentialMovingAverage"]
        update["Update Model"]
    end

    xt --> interleave
    y --> interleave
    interleave --> logits
    logits --> deinterleave
    deinterleave --> split
    split --> logits_x
    split --> logits_weak
    split --> logits_strong
    
    logits_x --> loss_xe
    l --> loss_xe
    
    logits_weak --> pseudoLabels
    pseudoLabels --> confidence
    logits_strong --> loss_xeu
    confidence --> loss_xeu
    
    loss_xe --> totalLoss
    loss_xeu --> totalLoss
    
    totalLoss --> optimizer
    optimizer --> update
    update --> ema
```

Sources: [fixmatch.py:85-138](fixmatch.py:85-138), [README.md:8](README.md:8)

## Key Methods

The two primary methods driving the FixMatch implementation are `train()` and `model()`:

### Train Method

The `train()` method orchestrates the training process by:

1. Setting up the data iterators for labeled and unlabeled data
2. Managing the training session and checkpoint saving
3. Running training steps until the desired number of training images is reached

```mermaid
sequenceDiagram
    participant main as main()
    participant FixMatch as FixMatch
    participant Session as tf.train.MonitoredTrainingSession
    participant Iterator as Data Iterators
    
    main->>FixMatch: train(train_nimg, report_nimg)
    FixMatch->>FixMatch: cache_eval()
    FixMatch->>Session: Create monitored training session
    loop Until train_nimg reached
        FixMatch->>Iterator: Get labeled batch
        FixMatch->>Iterator: Get unlabeled batch
        FixMatch->>Session: train_step(session, gen_labeled, gen_unlabeled)
        Session-->>FixMatch: Updated model
    end
    FixMatch-->>main: Training complete
```

Sources: [fixmatch.py:47-83](fixmatch.py:47-83)

### Model Method

The `model()` method defines the computational graph for the FixMatch algorithm:

1. Creates input placeholders for labeled and unlabeled data
2. Applies the classifier to generate logits
3. Computes supervised and unsupervised losses
4. Sets up the optimization operation
5. Returns an EasyDict with operations for training and evaluation

Sources: [fixmatch.py:85-138](fixmatch.py:85-138)

## Data Management

The data pipeline consists of several key components:

```mermaid
flowchart TD
    subgraph "Dataset Creation"
        create_datasets["create_datasets.py"]
        create_unlabeled["create_unlabeled.py"]
        create_split["create_split.py"]
    end

    subgraph "Data Processing"
        data_py["libml/data.py"]
        augment_py["libml/augment.py"]
        ctaugment_py["libml/ctaugment.py"]
    end

    subgraph "Augmentation"
        AugmentPoolCTA["AugmentPoolCTA"]
        AugmentPoolCTACutOut["AugmentPoolCTACutOut"]
        ctaugment["CTAugment"]
    end

    create_datasets --> create_unlabeled
    create_unlabeled --> create_split
    data_py --> FixMatch
    augment_py --> AugmentPoolCTA
    AugmentPoolCTA --> AugmentPoolCTACutOut
    ctaugment_py --> ctaugment
    ctaugment --> AugmentPoolCTACutOut
    AugmentPoolCTACutOut --> FixMatch
```

Sources: [README.md:21-54](README.md:21-54), [fixmatch.py:29-43](fixmatch.py:29-43)

### Dataset Processing Flow

The system uses a multi-step process to prepare datasets for semi-supervised learning:

1. Creating TFRecord datasets from raw image data
2. Generating unlabeled datasets by removing labels from a portion of data
3. Creating splits with different amounts of labeled/unlabeled data
4. Processing datasets during training with various augmentation strategies

Sources: [README.md:24-54](README.md:24-54)

## Augmentation Strategies

Augmentation is a critical component of FixMatch. The system implements different augmentation strategies for labeled and unlabeled data:

```mermaid
graph TD
    subgraph "Augmentation Options"
        d["d: Default Augmentation"]
        x["x: Identity (No Augmentation)"]
        ra["ra: RandAugment"]
        rac["rac: RandAugment + Cutout"]
        cta["CTAugment: Learned Policy"]
    end

    subgraph "Augmentation Paths"
        labeled["Labeled Data"] --> labeledAug["Weak Augmentation"]
        unlabeled["Unlabeled Data"] --> weakAug["Weak Augmentation"]
        unlabeled --> strongAug["Strong Augmentation"]
    end

    subgraph "Implementation"
        AugmentPoolCTA["AugmentPoolCTA"]
        AugmentPoolCTACutOut["AugmentPoolCTACutOut"] 
        numpy_apply_policies["numpy_apply_policies()"]
    end

    d --> labeledAug
    d --> weakAug
    rac --> strongAug
    cta --> strongAug
    
    AugmentPoolCTA --> AugmentPoolCTACutOut
    AugmentPoolCTACutOut --> numpy_apply_policies
    numpy_apply_policies --> strongAug
```

Sources: [README.md:101-107](README.md:101-107), [fixmatch.py:29-43](fixmatch.py:29-43)

## Training Configuration

FixMatch supports a variety of configuration options defined as flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--confidence` | Confidence threshold for pseudo-labels | 0.95 |
| `--wd` | Weight decay parameter | 0.0005 |
| `--wu` | Pseudo-label loss weight | 1 |
| `--filters` | Filter size of convolutions | 32 |
| `--repeat` | Number of residual layers per stage | 4 |
| `--scales` | Number of 2x2 downscalings in classifier | 0 |
| `--uratio` | Unlabeled batch size ratio | 7 |
| `--augment` | Augmentation strategy (format: d.d.d) | 'd.d.d' |

Sources: [fixmatch.py:163-176](fixmatch.py:163-176), [README.md:91-107](README.md:91-107)

## Integration with Ablation Studies

The repository includes various ablation studies that modify aspects of the base FixMatch algorithm:

```mermaid
graph TD
    subgraph "Base Implementation"
        fixmatch["fixmatch.py - FixMatch"]
    end
    
    subgraph "Ablation Studies"
        ab_adam["ab_fixmatch_adam.py"]
        ab_anchoring["ab_fixmatch_anchoring.py"]
        ab_linearlr["ab_fixmatch_linearlr.py"]
        ab_meanteacher["ab_fixmatch_meanteacher.py"]
        ab_momentum["ab_fixmatch_momentum.py"]
        ab_ra["ab_fixmatch_ra.py"]
        ab_sharpen["ab_fixmatch_sharpen.py"]
    end
    
    fixmatch --> ab_adam
    fixmatch --> ab_anchoring
    fixmatch --> ab_linearlr
    fixmatch --> ab_meanteacher
    fixmatch --> ab_momentum
    fixmatch --> ab_ra
    fixmatch --> ab_sharpen
```

Each ablation study modifies a specific aspect of the algorithm to evaluate its contribution to the overall performance:

- Optimizer variations: Adam, Momentum
- Augmentation variations: Anchoring, Random Augment
- Regularization techniques: Sharpening, Mean Teacher
- Learning rate schedules: Linear learning rate

Sources: [README.md:59-61](README.md:59-61)

## ImageNet Implementation

The repository includes a separate implementation specifically for ImageNet-scale experiments:

```mermaid
graph TD
    subgraph "Common Components"
        base["Base FixMatch Implementation"]
    end

    subgraph "ImageNet Implementation"
        imagenet_fixmatch["imagenet/fixmatch.py"]
        imagenet_supervised["imagenet/supervised.py"]
        imagenet_training["imagenet/training.py"]
    end

    subgraph "Data Processing"
        prep_imagenet["prep_imagenet_data"]
        datasets["datasets/datasets.py"]
        imagenet_ds["datasets/imagenet.py"]
    end

    subgraph "Augmentation"
        augment["augment/augment.py"]
        randaugment["augment/rand_augment.py"]
        ctaugment["augment/ct_augment.py"]
        weakaugment["augment/weak_augment.py"]
    end

    base --> imagenet_fixmatch
    datasets --> imagenet_ds
    imagenet_ds --> imagenet_fixmatch
    imagenet_ds --> imagenet_supervised
    
    prep_imagenet --> imagenet_ds
    
    imagenet_training --> imagenet_fixmatch
    imagenet_training --> imagenet_supervised
    
    augment --> randaugment
    augment --> ctaugment
    augment --> weakaugment
    
    randaugment --> imagenet_fixmatch
    ctaugment --> imagenet_fixmatch
    weakaugment --> imagenet_fixmatch
```

The ImageNet implementation maintains the same core algorithm but adapts it to handle the scale and complexity of the ImageNet dataset.

Sources: [README.md:57-59](README.md:57-59)

## Execution Flow

When running the FixMatch algorithm, the execution follows this flow:

```mermaid
sequenceDiagram
    participant Script as Python Script
    participant Main as main()
    participant FixMatch as FixMatch Class
    participant Model as Model Creation
    participant Train as Training Loop
    participant Eval as Evaluation
    
    Script->>Main: app.run(main)
    Main->>FixMatch: Create FixMatch instance
    Main->>FixMatch: train(train_kimg, report_kimg)
    FixMatch->>Model: model()
    Model-->>FixMatch: model ops dictionary
    FixMatch->>Train: Setup training loop
    loop For train_nimg iterations
        Train->>Train: Get labeled & unlabeled batches
        Train->>Train: train_step()
        Train->>Eval: Periodic evaluation
    end
    FixMatch-->>Main: Training complete
```

Sources: [fixmatch.py:141-160](fixmatch.py:141-160), [fixmatch.py:47-83](fixmatch.py:47-83)

## Summary

The FixMatch system architecture is designed around a core semi-supervised learning algorithm that leverages weak and strong augmentations with confidence-thresholded pseudo-labeling. The modular design allows for:

1. Easy extension and modification for ablation studies
2. Adaptation to different datasets including ImageNet
3. Flexible configuration through command-line flags
4. Standardized training and evaluation workflow

The implementation focuses on simplicity and effectiveness, combining supervised learning on labeled data with consistency regularization on unlabeled data.

Sources: [fixmatch.py:1-176](fixmatch.py:1-176), [README.md:1-180](README.md:1-180)

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/FixMatch diagram.png](media/FixMatch diagram.png)

</details>



This page provides detailed instructions for setting up the FixMatch environment, preparing datasets, and running experiments. It covers the complete workflow from initial installation to monitoring and evaluating your training. For implementation details of the FixMatch algorithm itself, see [FixMatch Algorithm](#2.1).

## 1. Environment Setup

### System Requirements

Before installing FixMatch, ensure your system has:
- Python 3
- CUDA-capable GPU (for training, though dataset preparation can run on CPU)
- Sufficient disk space for datasets (10+ GB depending on which datasets you use)

### Installing Dependencies

```bash
sudo apt install python3-dev python3-virtualenv python3-tk imagemagick
virtualenv -p python3 --system-site-packages env3
. env3/bin/activate
pip install -r requirements.txt
```

### Environment Variables

Two essential environment variables must be set:

```bash
export ML_DATA="path to where you want the datasets saved"
export PYTHONPATH=$PYTHONPATH:"path to the FixMatch repository"
```

The `ML_DATA` variable is referenced throughout the codebase to locate datasets. All commands should be run from the project root with these variables defined.

Sources: [README.md:15-21](), [README.md:63-69]()

## 2. Dataset Preparation

### Dataset Installation Workflow

**Dataset Preparation Workflow**
```mermaid
flowchart TD
    raw["Raw Datasets"] --> |"create_datasets.py"| tfrecords["TFRecord Format"]
    tfrecords --> |"create_unlabeled.py"| unlabeled["Unlabeled Datasets"]
    tfrecords --> |"create_split.py"| splits["Labeled/Validation Splits"]
    unlabeled --> fixmatch["FixMatch Training"]
    splits --> fixmatch
```

### Downloading and Preparing Datasets

First, download the required datasets:

```bash
CUDA_VISIBLE_DEVICES= ./scripts/create_datasets.py
cp $ML_DATA/svhn-test.tfrecord $ML_DATA/svhn_noextra-test.tfrecord
```

The `create_datasets.py` script downloads CIFAR-10, CIFAR-100, SVHN, and STL10 datasets and converts them to TFRecord format for efficient loading.

### Creating Unlabeled Datasets

Next, prepare the unlabeled portions of each dataset:

```bash
CUDA_VISIBLE_DEVICES= scripts/create_unlabeled.py $ML_DATA/SSL2/svhn $ML_DATA/svhn-train.tfrecord $ML_DATA/svhn-extra.tfrecord &
CUDA_VISIBLE_DEVICES= scripts/create_unlabeled.py $ML_DATA/SSL2/svhn_noextra $ML_DATA/svhn-train.tfrecord &
CUDA_VISIBLE_DEVICES= scripts/create_unlabeled.py $ML_DATA/SSL2/cifar10 $ML_DATA/cifar10-train.tfrecord &
CUDA_VISIBLE_DEVICES= scripts/create_unlabeled.py $ML_DATA/SSL2/cifar100 $ML_DATA/cifar100-train.tfrecord &
CUDA_VISIBLE_DEVICES= scripts/create_unlabeled.py $ML_DATA/SSL2/stl10 $ML_DATA/stl10-train.tfrecord $ML_DATA/stl10-unlabeled.tfrecord &
wait
```

### Creating Semi-Supervised Subsets

Finally, create different splits with varying amounts of labeled data:

```bash
for seed in 0 1 2 3 4 5; do
    for size in 10 20 30 40 100 250 1000 4000; do
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL2/svhn $ML_DATA/svhn-train.tfrecord $ML_DATA/svhn-extra.tfrecord &
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL2/svhn_noextra $ML_DATA/svhn-train.tfrecord &
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL2/cifar10 $ML_DATA/cifar10-train.tfrecord &
    done
    for size in 400 1000 2500 10000; do
        CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=$size $ML_DATA/SSL2/cifar100 $ML_DATA/cifar100-train.tfrecord &
    done
    CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=$seed --size=1000 $ML_DATA/SSL2/stl10 $ML_DATA/stl10-train.tfrecord $ML_DATA/stl10-unlabeled.tfrecord &
    wait
done
CUDA_VISIBLE_DEVICES= scripts/create_split.py --seed=1 --size=5000 $ML_DATA/SSL2/stl10 $ML_DATA/stl10-train.tfrecord $ML_DATA/stl10-unlabeled.tfrecord
```

Sources: [README.md:25-54](), [scripts/create_datasets.py](), [scripts/create_unlabeled.py](), [scripts/create_split.py]()

## 3. Running Experiments

### Basic Usage

To run a FixMatch experiment, use the following command structure:

```bash
CUDA_VISIBLE_DEVICES=0 python fixmatch.py --filters=32 --dataset=cifar10.3@40-1 --train_dir ./experiments/fixmatch
```

**Example Command Structure**
```mermaid
flowchart LR
    start["python fixmatch.py"] --> filters["--filters=32"]
    filters --> dataset["--dataset=cifar10.3@40-1"]
    dataset --> train_dir["--train_dir ./experiments/fixmatch"]
    
    dataset --> |"Format"| format["dataset.seed@labeled-validation"]
```

### Dataset Format Explanation

The `--dataset` flag follows a specific format: `dataset.seed@labeled-validation`:

- **dataset**: The base dataset name (e.g., `cifar10`, `svhn`)
- **seed**: A data shuffle seed (1-5, or 0 for no shuffling)
- **labeled**: Number of labeled examples to use
- **validation**: Number of validation examples (typically 1 or 5000)

Examples of valid dataset specifications:
- `cifar10.3@40-1`: CIFAR-10 with seed 3, 40 labeled and 1 validation examples
- `svhn.2@250-5000`: SVHN with seed 2, 250 labeled and 5000 validation examples

### Multi-GPU Training

FixMatch automatically scales to multiple GPUs:

```bash
CUDA_VISIBLE_DEVICES=4,5,6,7 python fixmatch.py --filters=32 --dataset=cifar10.3@40-1 --train_dir ./experiments/fixmatch
```

### Command-Line Options

To see all available options:

```bash
python fixmatch.py --help
```

For a more comprehensive list:

```bash
fgrep -R flags.DEFINE libml fixmatch.py
```

Sources: [README.md:71-89](), [README.md:93-99](), [fixmatch.py]()

## 4. Augmentation Configuration

The `--augment` flag consists of three components in the format `X.Y.Z`, where each letter represents an augmentation strategy:

**Augmentation Options Explanation**
```mermaid
flowchart TD
    augment["--augment=X.Y.Z"] --> comp1["X: Augmentation for\nlabeled examples"]
    augment --> comp2["Y: Augmentation for\nweakly augmented\nunlabeled examples"]
    augment --> comp3["Z: Augmentation for\nstrongly augmented\nunlabeled examples"]
    
    subgraph "Available augmentation values"
        d["d: default\n(shift/mirror)"]
        x["x: identity\n(no augmentation)"]
        ra["ra: RandAugment"]
        rac["rac: RandAugment\n+ cutout"]
    end
```

| Option | Description |
|--------|-------------|
| d | Default augmentation (e.g., shift/mirror) |
| x | Identity (no augmentation) |
| ra | RandAugment |
| rac | RandAugment + cutout |

For the strong augmentation (third component), the default `d` is followed by `CTAugment` in `fixmatch.py`.

Examples:
- `--augment=d.d.d`: Default augmentation for all components
- `--augment=x.d.rac`: No augmentation for labeled, default for weak unlabeled, RandAugment+cutout for strong unlabeled

Sources: [README.md:101-108](), [libml/augment.py]()

## 5. Valid Dataset Configurations

The repository supports specific dataset configurations as shown below:

### CIFAR-10, SVHN, SVHN_NOEXTRA
Available for all seeds (0-5), labeled sizes of 10, 20, 30, 40, 100, 250, 1000, 4000, and validation sizes of 1 or 5000.

### CIFAR-100
Available for seeds 1-5, labeled size of 10000, and validation sizes of 1 or 5000.

### STL-10
Available for seeds 1-5, labeled size of 1000, and validation sizes of 1 or 5000. Additionally, available with seed 1, labeled size of 5000, and validation size of 1.

Sources: [README.md:112-130]()

## 6. Monitoring Training Progress

### Using TensorBoard

Monitor the training process using TensorBoard:

```bash
tensorboard.sh --port 6007 --logdir ./experiments
```

This command visualizes metrics such as accuracy, loss values, and other statistics during training.

### Evaluating Checkpoint Accuracy

The paper reports the median accuracy of the last 20 checkpoints. You can compute this with:

```bash
./scripts/extract_accuracy.py ./experiments/fixmatch/cifar10.d.d.d.3@40-1/CTAugment_depth2_th0.80_decay0.990/FixMatch_archresnet_batch64_confidence0.95_filters32_lr0.03_nclass10_repeat4_scales3_uratio7_wd0.0005_wu1.0/
```

This creates a `stats/accuracy.json` file in the model folder with accuracy statistics.

**FixMatch Experiment Directory Structure**
```mermaid
flowchart TD
    base["./experiments/fixmatch"] --> dataset["cifar10.d.d.d.3@40-1"]
    dataset --> augment["CTAugment_depth2_th0.80_decay0.990"]
    augment --> config["FixMatch_archresnet_batch64_confidence0.95_filters32_lr0.03..."]
    config --> stats["stats/accuracy.json"]
```

Sources: [README.md:136-152](), [scripts/extract_accuracy.py]()

## 7. Command-Line Parameters and System Components

This diagram illustrates how command-line parameters relate to system components:

**Parameters to System Components Mapping**
```mermaid
flowchart LR
    subgraph "Command Line Parameters"
        filters["--filters"]
        dataset["--dataset"]
        augment["--augment"]
        confidence["--confidence"]
        lr["--lr"]
        wd["--wd"]
        arch["--arch"]
        uratio["--uratio"]
    end
    
    subgraph "System Components"
        model["Network Architecture\nResNet Model"]
        dataloader["DataLoader\nlibml/data.py"]
        augmenter["Augmentation Pipeline\nlibml/augment.py"]
        lossfunction["Loss Function\nFixMatch Algorithm"]
        optimizer["Optimizer\nSGD with Momentum"]
        training["Training Loop\nfixmatch.py:main()"]
    end
    
    filters --> model
    arch --> model
    dataset --> dataloader
    augment --> augmenter
    confidence --> lossfunction
    lr --> optimizer
    wd --> optimizer
    uratio --> training
```

Sources: [fixmatch.py](), [libml/data.py](), [libml/augment.py]()

## 8. ImageNet Implementation

For ImageNet experiments, refer to the files in the `imagenet` subdirectory:

```bash
cd imagenet
```

The ImageNet implementation follows a similar structure but is adapted for the scale and requirements of ImageNet. For more details on the ImageNet implementation, see [ImageNet Implementation](#4).

Sources: [README.md:57-59](), [imagenet/fixmatch.py](), [imagenet/supervised.py](), [imagenet/training.py]()

---

# Page: Core Implementations

# Core Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fixmatch.py](fixmatch.py)
- [uda.py](uda.py)

</details>



This document provides an overview of the main semi-supervised learning implementations in the FixMatch repository. It describes the key algorithms, their implementation details, and how they interact with each other. For specific details about individual algorithms, see [FixMatch Algorithm](#2.1) and [UDA Algorithm](#2.2). For information about how data is managed, see [Data Management](#2.3).

## Overview of Core Implementations

The FixMatch repository contains implementations of two primary semi-supervised learning algorithms:

1. **FixMatch** - A consistency regularization method that combines weak and strong augmentations with pseudo-labeling
2. **UDA (Unsupervised Data Augmentation)** - A method that uses KL divergence and temperature sharpening with confidence-based masking

Both implementations share a common framework built on TensorFlow and follow similar patterns for training, model definition, and evaluation.

```mermaid
graph TD
    subgraph "Core Implementations"
        direction LR
        fixmatch["FixMatch Class<br>(fixmatch.py)"]
        uda["UDA Class<br>(uda.py)"]
        ctaremixmatch["CTAReMixMatch<br>(Base Class)"]
        multimodel["MultiModel<br>(Base Class)"]
    end

    subgraph "Key Features"
        direction TB
        pslabels["Pseudo-Labeling"]
        consistency["Consistency Regularization"]
        augmentation["Augmentation Strategies"]
        kld["KL Divergence"]
        tsa["Training Signal Annealing"]
        conf["Confidence Thresholding"]
    end

    multimodel --> ctaremixmatch
    ctaremixmatch --> fixmatch
    multimodel --> uda

    fixmatch --> pslabels
    fixmatch --> consistency
    fixmatch --> augmentation
    fixmatch --> conf

    uda --> kld
    uda --> tsa
    uda --> augmentation
    uda --> conf
```

Sources: [fixmatch.py:44-47](). [uda.py:33-34]()

## Implementation Relationships

Both FixMatch and UDA extend base classes that provide common functionality. FixMatch extends `CTAReMixMatch`, which itself extends the `MultiModel` class. UDA extends `MultiModel` directly. This inheritance structure provides a common framework while allowing for algorithm-specific implementations.

```mermaid
classDiagram
    class MultiModel {
        +train()
        +model()
        +gen_labeled_fn()
        +gen_unlabeled_fn()
        +classifier()
    }
    class CTAReMixMatch {
        +AUGMENT_POOL_CLASS
        +train()
        +model()
    }
    class FixMatch {
        +AUGMENT_POOL_CLASS: AugmentPoolCTACutOut
        +train()
        +model()
    }
    class UDA {
        +TSA_MODES
        +tsa_threshold()
        +tsa_loss_mask()
        +confidence_based_masking()
        +softmax_temperature_controlling()
        +kl_divergence_from_logits()
        +entropy_from_logits()
        +train()
        +model()
    }
    
    MultiModel <|-- CTAReMixMatch
    CTAReMixMatch <|-- FixMatch
    MultiModel <|-- UDA
```

Sources: [fixmatch.py:44-46](). [uda.py:33-34]()

## FixMatch Core Implementation

The FixMatch algorithm uses the following key components:

1. **Augmentation Strategy**: Uses weak and strong augmentations for unlabeled data
2. **Pseudo-Labeling**: Generates pseudo-labels from weakly augmented unlabeled examples
3. **Confidence Thresholding**: Applies a confidence mask to filter unreliable pseudo-labels
4. **Consistency Loss**: Forces model predictions to be consistent between weak and strong augmentations

### FixMatch Algorithm Flow

```mermaid
flowchart TD
    subgraph "FixMatch Data Processing"
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
        weak["Weak Augmentation"]
        strong["Strong Augmentation"]
        
        unlabeled --> weak --> weakAug["Weakly Augmented<br>Unlabeled Data"]
        unlabeled --> strong --> strongAug["Strongly Augmented<br>Unlabeled Data"]
    end
    
    subgraph "FixMatch Loss Computation"
        logits_x["Logits (Labeled)"]
        logits_weak["Logits (Weak Aug)"]
        logits_strong["Logits (Strong Aug)"]
        
        weakAug --> logits_weak
        strongAug --> logits_strong
        labeled --> logits_x
        
        logits_weak --> pseudoLabel["Pseudo-Labels<br>(from Weak Aug)"]
        pseudoLabel --> confMask["Confidence Mask<br>(threshold ≥ 0.95)"]
        
        logits_x --> loss_xe["Supervised Loss<br>(Cross-Entropy)"]
        
        logits_strong --> loss_xeu["Unsupervised Loss<br>(Cross-Entropy)"]
        confMask --> loss_xeu
        
        loss_xe --> totalLoss["Total Loss"]
        loss_xeu --> totalLoss
    end
    
    totalLoss --> optimizer["MomentumOptimizer<br>(Nesterov)"]
    optimizer --> train["Model Update"]
```

Sources: [fixmatch.py:47-83](), [fixmatch.py:85-138]()

### Key FixMatch Components

1. **AugmentPoolCTACutOut**: Custom augmentation class that applies CTAugment with CutOut for strong augmentation
   ```python
   class AugmentPoolCTACutOut(augment.AugmentPoolCTA):
       # Custom augmentation implementation
   ```

2. **Model Function**: Defines the computational graph for training and evaluation
   - Takes labeled and unlabeled data as input
   - Computes logits for both weak and strong augmentations
   - Applies confidence thresholding for pseudo-labels
   - Combines supervised and unsupervised losses

3. **Train Method**: Implements the training loop
   - Creates data iterators for labeled and unlabeled data
   - Uses MonitoredTrainingSession for checkpointing
   - Calls training steps within a progress loop

Sources: [fixmatch.py:29-41](), [fixmatch.py:85-138](), [fixmatch.py:47-83]()

## UDA Core Implementation

UDA (Unsupervised Data Augmentation) implementation provides an alternative approach to semi-supervised learning with several unique features:

1. **Training Signal Annealing (TSA)**: Gradually releases the supervised signal during training
2. **Temperature Controlling**: Sharpens probability distributions for pseudo-labels
3. **KL Divergence**: Uses KL divergence instead of cross-entropy for consistency loss
4. **Entropy Minimization**: Optional entropy minimization term in the loss function

### UDA Algorithm Flow

```mermaid
flowchart TD
    subgraph "UDA Data Processing"
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
        weak["Weak Augmentation"]
        strong["Strong Augmentation"]
        
        unlabeled --> weak --> weakAug["Weakly Augmented<br>Unlabeled Data"]
        unlabeled --> strong --> strongAug["Strongly Augmented<br>Unlabeled Data"]
    end
    
    subgraph "UDA Loss Computation"
        logits_x["Logits (Labeled)"]
        logits_weak["Logits (Weak Aug)"]
        logits_strong["Logits (Strong Aug)"]
        
        weakAug --> logits_weak
        strongAug --> logits_strong
        labeled --> logits_x
        
        logits_weak --> tempControl["Temperature<br>Controlling"]
        tempControl --> pseudoLabel["Pseudo-Labels"]
        pseudoLabel --> confMask["Confidence Mask<br>(threshold ≥ 0.95)"]
        
        logits_x --> tsa["TSA Mask"]
        tsa --> loss_xe["Supervised Loss<br>(masked)"]
        
        logits_weak --> entropy["Entropy Loss"]
        
        logits_strong --> kld["KL Divergence"]
        confMask --> kld
        
        loss_xe --> totalLoss["Total Loss"]
        kld --> totalLoss
        entropy --> totalLoss
    end
    
    totalLoss --> optimizer["MomentumOptimizer<br>(Nesterov)"]
    optimizer --> train["Model Update"]
```

Sources: [uda.py:90-126](), [uda.py:128-192]()

### Key UDA Components

1. **TSA Methods**: Implements different TSA (Training Signal Annealing) strategies
   ```python
   TSA_MODES = 'no exp linear log'.split()
   
   def tsa_threshold(self, tsa, scale=5, tsa_pos=10, **kwargs):
       # Computes threshold based on training progress
   ```

2. **Loss Functions**: Implements specialized loss functions
   ```python
   def kl_divergence_from_logits(p_logits, q_logits):
       # KL divergence between two distributions
   
   def entropy_from_logits(logits):
       # Entropy of a distribution
   ```

3. **Confidence Masking**: Filters predictions based on confidence
   ```python
   def confidence_based_masking(logits, p_class=None, thresh=0.9):
       # Creates mask for high-confidence predictions
   ```

4. **Temperature Control**: Sharpens probability distributions
   ```python
   def softmax_temperature_controlling(logits, T):
       # Controls the "peakiness" of distributions
   ```

Sources: [uda.py:34-89](), [uda.py:128-192]()

## Common Implementation Patterns

Both FixMatch and UDA share several implementation patterns:

### Shared Training Loop Structure

Both implementations use a similar training loop structure:
1. Create data iterators for labeled and unlabeled data
2. Set up a MonitoredTrainingSession for checkpointing
3. Run training steps within a progress loop with tqdm
4. Report evaluation metrics periodically

```mermaid
flowchart LR
    subgraph "Common Training Loop"
        setupData["Setup Data Iterators"]
        setupSession["Setup Training Session"]
        loop["Training Loop"]
        eval["Periodic Evaluation"]
        
        setupData --> setupSession --> loop
        loop --> eval
        eval --> loop
    end
```

Sources: [fixmatch.py:47-83](), [uda.py:90-126]()

### Model Structure

Both implementations define a model function that:
1. Takes placeholders for labeled and unlabeled data
2. Computes logits using a shared classifier
3. Interleaves data processing to improve batch normalization
4. Computes losses for supervised and unsupervised components
5. Sets up an optimizer with exponential moving average (EMA)

### Config Parameters

The implementations share similar configuration parameters with some algorithm-specific additions:

| Parameter | Description | FixMatch | UDA |
|-----------|-------------|----------|-----|
| `wu` | Weight for unsupervised loss | ✓ | ✓ |
| `wd` | Weight decay | ✓ | ✓ |
| `confidence` | Threshold for pseudo-label confidence | ✓ | ✓ |
| `uratio` | Ratio of unlabeled to labeled batch size | ✓ | ✓ |
| `temperature` | Softmax sharpening temperature | ✗ | ✓ |
| `tsa` | Training signal annealing mode | ✗ | ✓ |
| `we` | Entropy minimization weight | ✗ | ✓ |

Sources: [fixmatch.py:163-176](), [uda.py:223-239]()

## Usage and Extension

Both core implementations can be used directly or extended for custom semi-supervised learning approaches. The repository contains several ablation studies ([Ablation Studies](#3)) that extend these core implementations to analyze the impact of different components.

To customize these implementations, users can:
1. Extend the `FixMatch` or `UDA` classes
2. Override the `model` method to modify the loss computation
3. Override the `train` method to change the training loop
4. Modify the augmentation strategies by providing custom augmentation classes

Sources: [fixmatch.py:141-160](), [uda.py:195-218]()

---

# Page: FixMatch Algorithm

# FixMatch Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fixmatch.py](fixmatch.py)
- [media/FixMatch diagram.png](media/FixMatch diagram.png)

</details>



This document provides a detailed explanation of the FixMatch algorithm implementation in the repository. FixMatch is a semi-supervised learning method that leverages consistency regularization and pseudo-labeling with a simple yet effective approach. For details on the data management and augmentation strategies used with FixMatch, see [Data Management](#2.3).

Sources: [README.md:1-9]()

## Algorithm Concept

FixMatch is a semi-supervised learning algorithm that combines consistency regularization and pseudo-labeling. It works by generating pseudo-labels using the model's predictions on weakly-augmented unlabeled images, and then using these pseudo-labels to supervise the model's predictions on strongly-augmented versions of the same images.

The key insight of FixMatch is that a model should output similar predictions when fed differently augmented versions of the same image. By leveraging strong data augmentation for unlabeled data, FixMatch achieves state-of-the-art results with remarkably simple implementation.

![FixMatch diagram](media/FixMatch%20diagram.png)

### Key Components

1. **Weak Augmentation**: Simple transformations (e.g., flip and shift) applied to both labeled data and unlabeled data
2. **Strong Augmentation**: More aggressive transformations (e.g., RandAugment or CTAugment + Cutout) applied to unlabeled data
3. **Pseudo-labeling**: Generating labels from weakly augmented unlabeled data
4. **Confidence Thresholding**: Filtering out low-confidence predictions
5. **Consistency Regularization**: Enforcing consistency between predictions on differently augmented versions of the same image

Sources: [README.md:3-8](), [fixmatch.py:113-119]()

## Algorithm Flow

```mermaid
flowchart TD
    subgraph "Input Data"
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
    end

    subgraph "Augmentation"
        labeled --> |"Weak Augmentation"| weakAugLabeled["Weakly Augmented Labeled"]
        unlabeled --> |"Weak Augmentation"| weakAugUnlabeled["Weakly Augmented Unlabeled"]
        unlabeled --> |"Strong Augmentation"| strongAugUnlabeled["Strongly Augmented Unlabeled"]
    end

    subgraph "Forward Pass"
        weakAugLabeled --> classifier1["Classifier Network"]
        weakAugUnlabeled --> classifier2["Classifier Network"]
        strongAugUnlabeled --> classifier3["Classifier Network"]
        
        classifier1 --> logitsLabeled["Logits (Labeled)"]
        classifier2 --> logitsWeakUnlabeled["Logits (Weak Unlabeled)"]
        classifier3 --> logitsStrongUnlabeled["Logits (Strong Unlabeled)"]
    end

    subgraph "Loss Computation"
        logitsLabeled --> |"Cross-Entropy with True Labels"| supervisedLoss["Supervised Loss"]
        
        logitsWeakUnlabeled --> |"Softmax"| pseudoLabels["Pseudo-Labels"]
        pseudoLabels --> |"Confidence Threshold"| filteredPseudoLabels["Filtered Pseudo-Labels"]
        
        logitsStrongUnlabeled --> unsupervisedLoss["Unsupervised Loss"]
        filteredPseudoLabels --> unsupervisedLoss
        
        supervisedLoss --> totalLoss["Total Loss"]
        unsupervisedLoss --> |"Weighted by wu"| totalLoss
    end

    totalLoss --> |"Optimizer"| updated["Updated Model Parameters"]
```

Sources: [fixmatch.py:85-138](), [README.md:101-107]()

## Implementation Architecture

The FixMatch implementation in this repository inherits from the CTAReMixMatch class and uses a specialized augmentation pool for handling cutout augmentation.

```mermaid
classDiagram
    class CTAReMixMatch {
        +gen_labeled_fn()
        +gen_unlabeled_fn()
        +train_step()
        +classifier()
        +cta_name()
    }
    
    class AugmentPoolCTA {
        +numpy_apply_policies()
    }
    
    class AugmentPoolCTACutOut {
        +numpy_apply_policies()
    }
    
    class FixMatch {
        +AUGMENT_POOL_CLASS: AugmentPoolCTACutOut
        +train(train_nimg, report_nimg)
        +model(batch, lr, wd, wu, confidence, uratio, ema)
    }
    
    CTAReMixMatch <|-- FixMatch
    AugmentPoolCTA <|-- AugmentPoolCTACutOut
    FixMatch *-- AugmentPoolCTACutOut
```

### Key Classes

1. **FixMatch**: The main class implementing the FixMatch algorithm, extending CTAReMixMatch.
2. **AugmentPoolCTACutOut**: Specialized augmentation pool class that applies CTAugment policies followed by cutout.

Sources: [fixmatch.py:29-45]()

## Core Algorithm Implementation

The core of the FixMatch algorithm is implemented in the `model` method of the `FixMatch` class. This method defines the model architecture, loss functions, and optimization process.

### Data Flow and Loss Computation

```mermaid
flowchart TD
    subgraph "Inputs"
        xt_in["xt_in: Training labeled data"]
        y_in["y_in: Training unlabeled data (weak, strong)"]
        l_in["l_in: Labels"]
    end
    
    subgraph "Processing Steps"
        interleave["utils.interleave: Combine data for batch processing"]
        classifier["classifier: Compute logits"]
        de_interleave["utils.de_interleave: Separate results"]
        split["Split unlabeled logits"]
    end
    
    subgraph "Loss Computation"
        loss_xe["loss_xe: Supervised cross-entropy loss"]
        pseudo_labels["pseudo_labels: Generate from weak augmentation"]
        pseudo_mask["pseudo_mask: Apply confidence threshold"]
        loss_xeu["loss_xeu: Unsupervised loss with pseudo-labels"]
        loss_wd["loss_wd: L2 regularization loss"]
        combined_loss["Combined loss = loss_xe + wu * loss_xeu + wd * loss_wd"]
    end
    
    xt_in --> interleave
    y_in --> interleave
    interleave --> classifier
    classifier --> de_interleave
    de_interleave --> |"First batch"| logits_x["logits_x"]
    de_interleave --> |"Remaining batches"| split
    split --> logits_weak["logits_weak"]
    split --> logits_strong["logits_strong"]
    
    logits_x --> loss_xe
    l_in --> loss_xe
    
    logits_weak --> pseudo_labels
    pseudo_labels --> pseudo_mask
    
    logits_strong --> loss_xeu
    pseudo_mask --> loss_xeu
    
    loss_xe --> combined_loss
    loss_xeu --> combined_loss
    loss_wd --> combined_loss
    
    combined_loss --> train_op["Momentum Optimizer"]
```

Sources: [fixmatch.py:85-138]()

### Key Components

#### 1. Pseudo-labeling Mechanism

The pseudo-labeling mechanism is implemented as follows:

```python
# Generate pseudo-labels from weakly augmented unlabeled data
pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak))

# Apply confidence threshold to filter out low-confidence predictions
pseudo_mask = tf.to_float(tf.reduce_max(pseudo_labels, axis=1) >= confidence)
```

Sources: [fixmatch.py:113-116]()

#### 2. Loss Computation

The losses are computed as:

```python
# Supervised loss for labeled data
loss_xe = tf.nn.sparse_softmax_cross_entropy_with_logits(labels=l_in, logits=logits_x)
loss_xe = tf.reduce_mean(loss_xe)

# Unsupervised loss for unlabeled data with pseudo-labels
loss_xeu = tf.nn.sparse_softmax_cross_entropy_with_logits(
    labels=tf.argmax(pseudo_labels, axis=1),
    logits=logits_strong)
loss_xeu = tf.reduce_mean(loss_xeu * pseudo_mask)

# L2 regularization loss
loss_wd = sum(tf.nn.l2_loss(v) for v in utils.model_vars('classify') if 'kernel' in v.name)
```

Sources: [fixmatch.py:108-123]()

#### 3. Training Operation

The model uses Momentum optimization with Nesterov momentum and includes an Exponential Moving Average (EMA) of the model parameters:

```python
# Setup EMA for model parameters
ema = tf.train.ExponentialMovingAverage(decay=ema)
ema_op = ema.apply(utils.model_vars())

# Define optimizer and training operation
train_op = tf.train.MomentumOptimizer(lr, 0.9, use_nesterov=True).minimize(
    loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
```

Sources: [fixmatch.py:125-133]()

## Configuration Options

FixMatch supports various configuration options through command-line flags:

| Flag | Default | Description |
|------|---------|-------------|
| `confidence` | 0.95 | Threshold for filtering pseudo-labels by confidence |
| `wd` | 0.0005 | Weight decay for L2 regularization |
| `wu` | 1 | Weight for the unsupervised loss term |
| `filters` | 32 | Filter size of convolutions in the network |
| `repeat` | 4 | Number of residual layers per stage in the network |
| `scales` | 0 | Number of 2x2 downscalings in the classifier (defaults to log_width - 2) |
| `uratio` | 7 | Ratio of unlabeled to labeled batch size |
| `augment` | 'd.d.d' | Augmentation settings (see below) |
| `dataset` | 'cifar10.3@250-1' | Dataset specification (format: name.seed@nlabeled-nvalidation) |
| `batch` | 64 | Batch size for labeled data |
| `lr` | 0.03 | Base learning rate |
| `train_kimg` | 1 << 16 | Training duration in thousands of images |

Sources: [fixmatch.py:164-177](), [README.md:92-106]()

### Augmentation Configuration

The `--augment` flag specifies the augmentation strategy and uses a notation like `d.d.d`:
- First `d`: Augmentation for labeled examples
- Second `d`: Augmentation for weakly augmented unlabeled examples
- Third `d`: Augmentation for strongly augmented unlabeled examples

Available augmentation options:
- `d`: Default augmentations (shift/mirror)
- `x`: No augmentation
- `ra`: RandAugment
- `rac`: RandAugment + Cutout

Sources: [README.md:101-107]()

## Training Process

The training process is implemented in the `train` method of the `FixMatch` class:

```mermaid
flowchart TD
    setup["Setup data iterators and scaffold"]
    train_session["Start MonitoredTrainingSession"]
    loop["Loop until train_nimg steps"]
    train_step["train_step: Process one batch"]
    report["Generate report and save checkpoint"]
    
    setup --> train_session
    train_session --> loop
    loop --> train_step
    train_step --> |"Repeat"| loop
    loop --> |"Every report_nimg steps"| report
    report --> loop
    loop --> |"Completed"| end["End training"]
```

Sources: [fixmatch.py:47-83]()

## Usage Examples

To train a FixMatch model with 32 filters on CIFAR-10 with 40 labeled samples:

```bash
CUDA_VISIBLE_DEVICES=0 python fixmatch.py --filters=32 --dataset=cifar10.3@40-1 --train_dir ./experiments/fixmatch
```

For multi-GPU training:

```bash
CUDA_VISIBLE_DEVICES=4,5,6,7 python fixmatch.py --filters=32 --dataset=cifar10.3@40-1 --train_dir ./experiments/fixmatch
```

Sources: [README.md:73-89]()

### Monitoring Training

You can use TensorBoard to monitor the training progress:

```bash
tensorboard.sh --port 6007 --logdir ./experiments
```

Sources: [README.md:138-140]()

### Extracting Accuracy

After training, compute the median accuracy of the last 20 checkpoints:

```bash
./scripts/extract_accuracy.py ./experiments/fixmatch/cifar10.d.d.d.3@40-1/CTAugment_depth2_th0.80_decay0.990/FixMatch_archresnet_batch64_confidence0.95_filters32_lr0.03_nclass10_repeat4_scales3_uratio7_wd0.0005_wu1.0/
```

Sources: [README.md:146-152]()

## Performance Considerations

FixMatch is designed for simplicity and effectiveness in semi-supervised learning scenarios. Key performance factors:

1. **Confidence threshold**: Higher values (e.g., 0.95) result in higher quality pseudo-labels but fewer unlabeled examples being used.
2. **Unlabeled batch size ratio**: Higher values (e.g., 7) provide more unlabeled examples per batch, increasing the diversity of pseudo-labels.
3. **Strong augmentation strategy**: CTAugment with Cutout provides significant improvements over weak augmentation alone.

Sources: [fixmatch.py:86-119](), [README.md:101-107]()

---

# Page: UDA Algorithm

# UDA Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [uda.py](uda.py)

</details>



This document provides a detailed explanation of the Unsupervised Data Augmentation (UDA) algorithm implementation in the FixMatch repository. UDA is a semi-supervised learning technique that leverages unlabeled data through consistency regularization based on data augmentation. For information about the FixMatch algorithm itself, see [FixMatch Algorithm](#2.1).

## 1. Algorithm Overview

UDA employs a consistency-based approach to semi-supervised learning where the model is trained to produce consistent predictions for both weakly and strongly augmented versions of unlabeled data. It also incorporates Training Signal Annealing (TSA) to gradually release the training signals from labeled data.

```mermaid
flowchart TD
    subgraph "Input Data"
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
    end
    
    subgraph "Data Processing"
        labeled --> labeledAug["Augmented Labeled Data"]
        unlabeled --> weakAug["Weakly Augmented Unlabeled"]
        unlabeled --> strongAug["Strongly Augmented Unlabeled"]
    end
    
    subgraph "Model Forward Pass"
        labeledAug --> supPred["Supervised Predictions"]
        weakAug --> weakPred["Weak Predictions"]
        strongAug --> strongPred["Strong Predictions"]
    end
    
    subgraph "Loss Computation"
        supPred --> |"With TSA"| supLoss["Supervised Loss"]
        weakPred --> |"Temperature\nControl"| pseudoLabels["Pseudo-Labels"]
        pseudoLabels --> |"Confidence\nThresholding"| filteredLabels["Filtered Pseudo-Labels"]
        filteredLabels --> |"KL Divergence"| unsupLoss["Unsupervised Loss"]
        strongPred --> unsupLoss
        weakPred --> |"Optional"| entropyLoss["Entropy Loss"]
    end
    
    supLoss --> totalLoss["Total Loss"]
    unsupLoss --> totalLoss
    entropyLoss --> totalLoss
    
    totalLoss --> optimizer["Optimizer"]
    optimizer --> updatedModel["Updated Model"]
```

Sources: [uda.py:33-240]()

## 2. UDA Class Structure

The UDA algorithm is implemented as a Python class that extends the `MultiModel` base class. It contains methods for implementing the key components of the algorithm:

```mermaid
classDiagram
    class UDA {
        +TSA_MODES: list
        +tsa_threshold(tsa, scale, tsa_pos): float
        +tsa_loss_mask(tsa, logits, labels, tsa_pos): tensor
        +confidence_based_masking(logits, p_class, thresh): tensor
        +softmax_temperature_controlling(logits, T): tensor
        +kl_divergence_from_logits(p_logits, q_logits): tensor
        +entropy_from_logits(logits): tensor
        +train(train_nimg, report_nimg): void
        +model(batch, lr, wd, wu, we, confidence, uratio, temperature, tsa, tsa_pos, ema): dict
    }
    
    UDA --|> MultiModel: extends
```

Sources: [uda.py:33-89]()

## 3. Key Components

### 3.1 Training Signal Annealing (TSA)

TSA gradually releases the training signals from labeled data during training. It prevents the model from overfitting on labeled examples early in training by masking out examples where the model is already confident.

#### TSA Modes

UDA supports four TSA modes:
- **No**: No annealing (uses all training signals)
- **Linear**: Linear increase of threshold
- **Exp**: Exponential increase of threshold 
- **Log**: Logarithmic increase of threshold

```mermaid
graph LR
    step["Training Step"] --> tsa["TSA Threshold Function"]
    tsa --> |"Linear"| linear["thresh = step_ratio"]
    tsa --> |"Exp"| exp["thresh = exp((step_ratio-1)*scale)"]
    tsa --> |"Log"| log["thresh = 1-exp(-step_ratio*scale)"]
    tsa --> |"No"| no["thresh = 1.0"]
    
    subgraph "Loss Masking"
        thresh["Threshold"] --> compare{{"p_correct <= thresh?"}}
        compare --> |"Yes"| keep["Keep in Loss"]
        compare --> |"No"| ignore["Ignore in Loss"]
    end
```

Sources: [uda.py:36-52](), [uda.py:54-59]()

### 3.2 Confidence-Based Masking

For the unsupervised component, UDA applies a confidence threshold to filter pseudo-labels. Only unlabeled examples with high-confidence predictions from the weak augmentation contribute to the consistency loss.

```mermaid
flowchart LR
    weakPred["Weakly Augmented Predictions"] --> maxConf["Max Class Probability"]
    maxConf --> compare{{"p_max >= threshold?"}}
    compare --> |"Yes"| include["Include in Consistency Loss (mask=1)"]
    compare --> |"No"| exclude["Exclude from Consistency Loss (mask=0)"]
```

Sources: [uda.py:62-67](), [uda.py:156]()

### 3.3 Softmax Temperature Control

Temperature controlling (also known as sharpening) adjusts the confidence distribution of pseudo-labels by dividing logits by a temperature parameter before applying softmax:

```mermaid
flowchart LR
    logits["Weak Augmentation Logits"] --> divide["Divide by Temperature T"]
    divide --> sharpenedLogits["Sharpened Logits"]
    sharpenedLogits --> softmax["Softmax"]
    softmax --> pseudoLabels["Sharpened Pseudo-Labels"]
```

Sources: [uda.py:69-73](), [uda.py:153]()

## 4. Loss Functions

UDA combines multiple loss terms:

### 4.1 Supervised Loss with TSA

The supervised loss is calculated from labeled examples with TSA masking:
- Cross-entropy loss between predicted logits and true labels
- Examples where model confidence exceeds the TSA threshold are masked out

Sources: [uda.py:168-173]()

### 4.2 Unsupervised Loss (Consistency Loss)

The KL divergence between:
- Temperature-controlled predictions from weakly augmented unlabeled data
- Predictions from strongly augmented unlabeled data
- Weighted by the confidence mask to focus on high-confidence predictions

Sources: [uda.py:161-164]()

### 4.3 Entropy Minimization Loss (Optional)

Minimizes the entropy of predictions on weakly augmented unlabeled examples, encouraging more confident predictions.

Sources: [uda.py:162-165]()

### 4.4 Weight Decay

L2 regularization on model weights to prevent overfitting.

Sources: [uda.py:176-177]()

## 5. Model and Training Process

The model function in UDA sets up the computation graph for training:

```mermaid
flowchart TD
    inputs["Input Placeholders:\nxt_in, x_in, y_in, l_in"] --> interleave["Interleave Input Batches"]
    interleave --> classifier["Classifier Forward Pass"]
    classifier --> deInterleave["De-interleave Outputs"]
    deInterleave --> splitOutputs["Split into Labeled/Weak/Strong Outputs"]
    
    splitOutputs --> supervisedBranch["Supervised Branch"]
    splitOutputs --> unsupervisedBranch["Unsupervised Branch"]
    
    supervisedBranch --> tsaMask["Apply TSA Mask"]
    tsaMask --> crossEntropy["Cross Entropy Loss"]
    
    unsupervisedBranch --> tempControl["Temperature Control"]
    tempControl --> confMask["Confidence Masking"]
    confMask --> klDiv["KL Divergence Loss"]
    
    unsupervisedBranch --> entropyCalc["Entropy Calculation"]
    
    crossEntropy --> totalLoss["Total Loss"]
    klDiv --> totalLoss
    entropyCalc --> totalLoss
    weightDecay["Weight Decay"] --> totalLoss
    
    totalLoss --> optimizer["Momentum Optimizer"]
    optimizer --> ema["Exponential Moving Average"]
    ema --> trainOp["Final Train Op"]
```

Sources: [uda.py:128-192]()

## 6. Configuration Parameters

The UDA implementation exposes several important parameters that control its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `wu` | Consistency weight (unsupervised loss weight) | 1.0 |
| `we` | Entropy minimization weight | 0.0 |
| `wd` | Weight decay | 0.0005 |
| `confidence` | Threshold for confidence-based masking | 0.95 |
| `temperature` | Softmax sharpening temperature | 1.0 |
| `tsa` | TSA mode (no/exp/linear/log) | "no" |
| `tsa_pos` | TSA change rate | 8 |
| `uratio` | Unlabeled batch size ratio | 7 |
| `ema` | Exponential moving average decay rate | 0.999 |

Sources: [uda.py:222-240]()

## 7. UDA vs. FixMatch

While both UDA and FixMatch use consistency regularization with weak and strong augmentations, there are key differences:

| Feature | UDA | FixMatch |
|---------|-----|----------|
| Consistency Loss | KL divergence | Cross-entropy |
| Confidence Threshold | Applied to weak augmentation predictions | Applied to weak augmentation predictions |
| Temperature Control | Explicit parameter | Not used |
| Loss Masking | TSA for supervised loss | Simple thresholding |
| Entropy Minimization | Optional component | Not included |

Sources: [uda.py:161-165]()

## 8. Data Flow During Training

During training, UDA processes both labeled and unlabeled data:

```mermaid
flowchart TD
    labeledDataset["train_labeled Dataset"] --> repeatedLabeled["Repeat"]
    repeatedLabeled --> shuffledLabeled["Shuffle"]
    shuffledLabeled --> parsedLabeled["Parse"]
    parsedLabeled --> augmentedLabeled["Augment"]
    augmentedLabeled --> batchedLabeled["Batch(batch_size)"]
    batchedLabeled --> prefetchedLabeled["Prefetch"]
    prefetchedLabeled --> iterLabeled["Iterator.get_next()"]
    
    unlabeledDataset["train_unlabeled Dataset"] --> repeatedUnlabeled["Repeat"]
    repeatedUnlabeled --> shuffledUnlabeled["Shuffle"]
    shuffledUnlabeled --> parsedUnlabeled["Parse"]
    parsedUnlabeled --> augmentedUnlabeled["Augment"]
    augmentedUnlabeled --> batchedUnlabeled["Batch(batch_size * uratio)"]
    batchedUnlabeled --> prefetchedUnlabeled["Prefetch"]
    prefetchedUnlabeled --> iterUnlabeled["Iterator.get_next()"]
    
    iterLabeled --> genLabeled["gen_labeled_fn"]
    iterUnlabeled --> genUnlabeled["gen_unlabeled_fn"]
    
    genLabeled --> trainStep["train_step"]
    genUnlabeled --> trainStep
    
    trainStep --> updated["Updated Model"]
```

Sources: [uda.py:95-126]()

## 9. Usage Example

The UDA implementation can be used by creating an instance of the `UDA` class with appropriate parameters and calling its `train` method:

```python
model = UDA(
    train_dir=os.path.join(FLAGS.train_dir, dataset.name),
    dataset=dataset,
    lr=FLAGS.lr,
    wd=FLAGS.wd,
    wu=FLAGS.wu,
    we=FLAGS.we,
    confidence=FLAGS.confidence,
    temperature=FLAGS.temperature,
    tsa=FLAGS.tsa,
    tsa_pos=FLAGS.tsa_pos,
    uratio=FLAGS.uratio,
    # other parameters...
)
model.train(train_kimg << 10, report_kimg << 10)
```

Sources: [uda.py:195-218]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fixmatch.py](fixmatch.py)
- [media/FixMatch diagram.png](media/FixMatch diagram.png)

</details>



The FixMatch repository implements a comprehensive data management system for semi-supervised learning experiments. This page documents the dataset creation, processing, augmentation, and loading pipelines used throughout the codebase. For information about specific algorithm implementations that use this data, see [FixMatch Algorithm](#2.1) and [UDA Algorithm](#2.2).

## Dataset Creation and Preparation

FixMatch uses a set of scripts to download, prepare, and create dataset splits for semi-supervised learning experiments.

### Dataset Processing Architecture

```mermaid
flowchart TD
    subgraph "Dataset Creation Flow"
        createDatasets["create_datasets.py"]
        createUnlabeled["create_unlabeled.py"]
        createSplit["create_split.py"]

        rawData[(Raw Datasets)]
        tfrecordBase[(Base TFRecords)]
        tfrecordUnlabeled[(Unlabeled TFRecords)]
        tfrecordSplits[(SS Split TFRecords)]

        rawData --> |"Download & Convert"| createDatasets
        createDatasets --> tfrecordBase
        tfrecordBase --> |"Create unlabeled pools"| createUnlabeled 
        createUnlabeled --> tfrecordUnlabeled
        tfrecordBase --> |"Create labeled/unlabeled splits"| createSplit
        tfrecordUnlabeled --> createSplit
        createSplit --> tfrecordSplits
    end

    subgraph "Dataset Loading"
        libmlData["libml/data.py"]
        tfrecordSplits --> libmlData
        libmlData --> trainingPipeline["Training Pipeline"]
    end
```

Sources: [README.md:24-55](), [scripts/create_datasets.py](), [scripts/create_unlabeled.py](), [scripts/create_split.py](), [libml/data.py]()

### Dataset Formats and Naming Conventions

The datasets used in FixMatch follow a specific naming convention that encodes information about the data split:

- **Base format**: `dataset.seed@labeled-validation`
  - `dataset`: Base dataset name (cifar10, svhn, etc.)
  - `seed`: Randomization seed (0-5)
  - `labeled`: Number of labeled examples
  - `validation`: Number of validation examples (usually 1 or 5000)

For example, `cifar10.3@40-1` represents CIFAR-10 with seed 3, 40 labeled examples, and 1 validation example.

```mermaid
graph TD
    subgraph "Supported Datasets"
        cifar10["CIFAR-10"]
        cifar100["CIFAR-100"]
        svhn["SVHN"]
        svhn_noextra["SVHN no-extra"]
        stl10["STL-10"]
    end

    subgraph "Available Labeled Sizes"
        directionLR
        labeled10["10"]
        labeled20["20"]
        labeled30["30"]
        labeled40["40"]
        labeled100["100"]
        labeled250["250"]
        labeled1000["1000"]
        labeled4000["4000"]
        labeledCifar100["400, 1000, 2500, 10000 (CIFAR-100)"]
        labeledSTL["1000, 5000 (STL-10)"]
    end

    subgraph "Validation Sizes"
        valid1["1"]
        valid5000["5000"]
    end

    dataset --> |"Format: dataset.seed@labeled-validation"| datasetName
    datasetName["Example: cifar10.3@40-1"]
```

Sources: [README.md:111-130]()

## Dataset Loading Pipeline

The dataset loading pipeline provides efficient access to labeled and unlabeled data during training.

### Data Loading Components

```mermaid
flowchart TD
    subgraph "Data Loading Architecture"
        dataPy["libml/data.py"]
        tfRecords[(TFRecord Datasets)]
        
        dataPy --> |"PAIR_DATASETS()"| datasetDict["Dataset Dictionary"]
        datasetDict --> |"dataset = data.PAIR_DATASETS()[FLAGS.dataset]()"| selectedDataset["Selected Dataset Object"]
        
        tfRecords --> |"train_labeled.parse().augment()"| parsedLabeled["Parsed Labeled Data"]
        tfRecords --> |"train_unlabeled.parse().augment()"| parsedUnlabeled["Parsed Unlabeled Data"]
        
        parsedLabeled --> |"batch(batch).prefetch(16)"| labeledBatch["Labeled Batch Iterator"]
        parsedUnlabeled --> |"batch(batch * uratio).prefetch(16)"| unlabeledBatch["Unlabeled Batch Iterator"]
        
        labeledBatch --> |"gen_labeled_fn()"| modelInput["Model Training Input"]
        unlabeledBatch --> |"gen_unlabeled_fn()"| modelInput
    end
```

Sources: [fixmatch.py:45-84](), [libml/data.py]()

### TFRecord Data Structure

Each TFRecord dataset contains encoded images and corresponding labels. The structure is created during the dataset preparation phase and includes:

- **Images**: PNG-encoded image data
- **Labels**: Integer class labels (one-hot encoded during processing)
- **Dataset metadata**: Height, width, colors, number of classes

During loading, these datasets are parsed into TensorFlow dataset objects for efficient training pipeline integration.

## Data Augmentation System

The augmentation system is a critical component of FixMatch, applying different transformations to labeled and unlabeled data.

### Augmentation Architecture

```mermaid
flowchart TD
    subgraph "Augmentation Components"
        augmentPy["libml/augment.py"]
        ctaugmentPy["libml/ctaugment.py"]
        
        augmentPy --> |"Contains"| augmentPool["AugmentPool"]
        augmentPy --> |"Contains"| augmentPoolCTA["AugmentPoolCTA"]
        
        augmentPoolCTACutOut["AugmentPoolCTACutOut"] --> |"Extends"| augmentPoolCTA
        
        ctaugmentPy --> |"Implements"| ctaugment["CTAugment"]
        ctaugment --> |"Adaptive policy generation"| augmentPoolCTA
    end
    
    subgraph "Augmentation Types"
        weakAug["Weak Augmentation (mirror/shift)"]
        strongAug["Strong Augmentation (CTAugment + Cutout)"]
        defaultAugment["DEFAULT_AUGMENT dictionary"]
        
        weakAug --> labeledData["Labeled Data"]
        weakAug --> weakUnlabeled["Weak Unlabeled"]
        strongAug --> strongUnlabeled["Strong Unlabeled"]
        
        defaultAugment --> |"Configured per dataset"| datasetSpecificAug["Dataset-specific augmentation"]
    end
```

Sources: [fixmatch.py:29-45](), [libml/augment.py](), [libml/ctaugment.py]()

### Augmentation Flag Configuration

The `--augment` flag in FixMatch controls data augmentation with three values in the format `x.y.z`:

- **First value (x)**: Augmentation for labeled examples
- **Second value (y)**: Augmentation for weakly augmented unlabeled examples
- **Third value (z)**: Augmentation for strongly augmented unlabeled examples

Possible values include:
- `d`: Default augmentation (e.g., shift/mirror)
- `x`: No augmentation
- `ra`: RandAugment
- `rac`: RandAugment + cutout

The default configuration is `d.d.d`, which applies default augmentation to all data sources.

## Data Flow in Training

The following diagram illustrates how data flows through the FixMatch training process:

```mermaid
flowchart TD
    subgraph "Data Flow in Training"
        labeled[(Labeled TFRecord)]
        unlabeled[(Unlabeled TFRecord)]
        
        labeled --> |"parse().augment()"| processedLabeled["Processed Labeled"]
        unlabeled --> |"parse().augment()"| processedUnlabeled["Processed Unlabeled"]
        
        processedLabeled --> |"batch(batch)"| batchedLabeled["Labeled Batch"]
        processedUnlabeled --> |"batch(batch*uratio)"| batchedUnlabeled["Unlabeled Batch"]
        
        batchedLabeled --> |"train_step"| model["FixMatch Model"]
        batchedUnlabeled --> |"Weak Augmentation"| weakAugmented["Weak Augmented Unlabeled"]
        batchedUnlabeled --> |"Strong Augmentation"| strongAugmented["Strong Augmented Unlabeled"]
        
        weakAugmented --> model
        strongAugmented --> model
        
        model --> |"Supervised Loss"| supervisedLoss["Compute Supervised Loss"]
        model --> |"Generate Pseudo-Labels"| pseudoLabels["Generate Pseudo-Labels"]
        pseudoLabels --> |"Confidence Threshold"| filteredLabels["Filtered Pseudo-Labels"]
        
        supervisedLoss --> totalLoss["Total Loss"]
        filteredLabels --> |"Unsupervised Loss"| unsupervisedLoss["Compute Unsupervised Loss"]
        unsupervisedLoss --> totalLoss
        
        totalLoss --> |"Backward Pass"| modelUpdate["Model Update"]
    end
```

Sources: [fixmatch.py:45-84](), [fixmatch.py:85-138]()

### Core Data Processing in FixMatch

The FixMatch algorithm interleaves labeled and unlabeled data during training:

```python
classifier = lambda x, **kw: self.classifier(x, **kw, **kwargs).logits
skip_ops = tf.get_collection(tf.GraphKeys.UPDATE_OPS)
x = utils.interleave(tf.concat([xt_in, y_in[:, 0], y_in[:, 1]], 0), 2 * uratio + 1)
logits = utils.para_cat(lambda x: classifier(x, training=True), x)
logits = utils.de_interleave(logits, 2 * uratio+1)
```

This interleaved approach allows efficient processing of both labeled and unlabeled data in a single forward pass through the neural network. The data is then de-interleaved to compute the supervised and unsupervised losses separately.

Sources: [fixmatch.py:96-105]()

## Adding Custom Datasets

The codebase supports adding custom datasets through a well-defined process:

1. Add a function to acquire the dataset in `scripts/create_datasets.py`
2. Add the dataset to the `CONFIGS` variable in `create_datasets.py`
3. Run scripts to create unlabeled and split TFRecords
4. Add dataset configuration in `libml/data.py`
5. Configure default augmentation in `libml/augment.py`

The function for acquiring a custom dataset must return a dictionary in the format:
```
{
  'train': {'images': <encoded 4D NHWC>, 'labels': <1D int array>},
  'test': {'images': <encoded 4D NHWC>, 'labels': <1D int array>}
}
```

Sources: [README.md:154-168]()

## Implementation Details

### Data Iterator Construction

The FixMatch training function constructs data iterators for labeled and unlabeled data:

```python
train_labeled = self.dataset.train_labeled.repeat().shuffle(FLAGS.shuffle).parse().augment()
train_labeled = train_labeled.batch(batch).prefetch(16).make_one_shot_iterator().get_next()
train_unlabeled = self.dataset.train_unlabeled.repeat().shuffle(FLAGS.shuffle).parse().augment()
train_unlabeled = train_unlabeled.batch(batch * self.params['uratio']).prefetch(16)
train_unlabeled = train_unlabeled.make_one_shot_iterator().get_next()
```

Key features:
- Data is shuffled for each epoch
- The unlabeled batch size is scaled by `uratio` (default: 7)
- Datasets are prefetched to optimize GPU utilization

Sources: [fixmatch.py:52-56]()

### Data Input Placeholders

The model function creates placeholders for different data types:

```python
hwc = [self.dataset.height, self.dataset.width, self.dataset.colors]
xt_in = tf.placeholder(tf.float32, [batch] + hwc, 'xt')  # Training labeled
x_in = tf.placeholder(tf.float32, [None] + hwc, 'x')  # Eval images
y_in = tf.placeholder(tf.float32, [batch * uratio, 2] + hwc, 'y')  # Training unlabeled (weak, strong)
l_in = tf.placeholder(tf.int32, [batch], 'labels')  # Labels
```

These placeholders define the input structure for the neural network, with separate paths for labeled training data, evaluation data, and unlabeled data (which includes both weak and strong augmentations).

Sources: [fixmatch.py:86-90]()

---

# Page: Ablation Studies

# Ablation Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ablation/ab_fixmatch_adam.py](ablation/ab_fixmatch_adam.py)
- [ablation/ab_fixmatch_anchoring.py](ablation/ab_fixmatch_anchoring.py)
- [ablation/ab_fixmatch_sharpen.py](ablation/ab_fixmatch_sharpen.py)

</details>



This page provides an overview of the ablation studies implemented in the FixMatch repository. Ablation studies are systematic experiments where components of the FixMatch algorithm are modified or removed to understand their impact on performance. For information about the core FixMatch implementation, see [FixMatch Algorithm](#2.1).

## Purpose of Ablation Studies

The ablation studies in this repository analyze how different design choices in the FixMatch algorithm affect performance on semi-supervised learning tasks. Each ablation variant modifies a specific aspect of the algorithm while keeping other components consistent, allowing researchers to isolate the impact of individual components.

Key areas explored through ablation studies include:
- Optimizer choices
- Augmentation strategies
- Regularization techniques
- Learning rate schedules

Sources: [ablation/ab_fixmatch_adam.py](), [ablation/ab_fixmatch_sharpen.py](). [ablation/ab_fixmatch_anchoring.py]()

## Ablation Study Architecture

The ablation variants are implemented as subclasses of the base `FixMatch` class, overriding specific methods to change algorithm behavior while inheriting the core functionality. Each ablation class follows a consistent naming pattern of `AB_FixMatch_[Variation]`.

### Ablation Inheritance Structure

```mermaid
classDiagram
    class FixMatch {
        +model(batch, lr, wd, wu, confidence, uratio, ...)
        +train(train_kimg, report_kimg)
        +eval_checkpoint(...)
    }
    
    class AB_FixMatch_Adam {
        +model(batch, lr, wd, wu, confidence, uratio, beta1, beta2, ...)
    }
    
    class AB_FixMatch_Sharpen {
        +model(batch, lr, wd, wu, uratio, T, ...)
    }
    
    class AB_FixMatch_Anchoring {
        +model(batch, lr, wd, wu, confidence, uratio, ...)
        +gen_labeled_fn(data_iterator)
        +gen_unlabeled_fn(data_iterator)
    }
    
    FixMatch <|-- AB_FixMatch_Adam
    FixMatch <|-- AB_FixMatch_Sharpen
    FixMatch <|-- AB_FixMatch_Anchoring
```

Sources: [ablation/ab_fixmatch_adam.py:28-86](), [ablation/ab_fixmatch_sharpen.py:28-78](), [ablation/ab_fixmatch_anchoring.py:50-129]()

## Categories of Ablation Studies

The ablation studies are organized into four main categories, each exploring different aspects of the FixMatch algorithm:

```mermaid
flowchart TD
    subgraph "FixMatch Ablation Studies"
        direction LR
        opt["Optimizer Variations"]
        aug["Augmentation Variations"]
        reg["Regularization Techniques"]
        lr["Learning Rate Schedules"]
    end
    
    opt --> adam["AB_FixMatch_Adam"]
    opt --> momentum["AB_FixMatch_Momentum"]
    
    aug --> anchoring["AB_FixMatch_Anchoring"]
    aug --> ra["AB_FixMatch_RA"]
    
    reg --> sharpen["AB_FixMatch_Sharpen"]
    reg --> meanteacher["AB_FixMatch_MeanTeacher"]
    
    lr --> linearlr["AB_FixMatch_LinearLR"]
```

Sources: [ablation/ab_fixmatch_adam.py](), [ablation/ab_fixmatch_sharpen.py](), [ablation/ab_fixmatch_anchoring.py]()

### 1. Optimizer Variations

This category explores how different optimization algorithms affect FixMatch performance. The main variants include:

#### AB_FixMatch_Adam

This ablation replaces the default Momentum optimizer with Adam optimizer. Key modifications include:

- Uses `tf.train.AdamOptimizer` instead of `tf.train.MomentumOptimizer`
- Adds customizable `beta1` and `beta2` parameters for Adam
- Adjusts default learning rate (0.002 vs 0.03 in baseline)

```python
# Adam optimizer implementation
if beta2 == 0:
    train_op = tf.train.AdamOptimizer(lr, beta1, beta2, 1e-4).minimize(
        loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
else:
    train_op = tf.train.AdamOptimizer(lr, beta1, beta2).minimize(
        loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
```

Sources: [ablation/ab_fixmatch_adam.py:74-79]()

### 2. Augmentation Variations

This category examines different data augmentation strategies and their impact on FixMatch performance.

#### AB_FixMatch_Anchoring

This ablation modifies the augmentation strategy by implementing different "anchoring" approaches:

- Defines a custom `AugmentPoolCTACutOutStyle` class for custom augmentations
- Allows configuring different augmentation strategies for weak and strong branches
- Introduces the `anchoring` parameter to control augmentation application
- Supports options like `weak.weak`, `weak.strong`, `strong.weak`, and `strong.strong`

The custom augmentation pool implementation handles the application of different augmentation policies:

```python
def numpy_apply_policies(arglist):
    x, cta, probe, anchoring = arglist
    if x.ndim == 3:
        assert probe
        policy = cta.policy(probe=True)
        return dict(policy=policy,
                    probe=ctaugment.apply(x, policy),
                    image=x)
    assert not probe
    cutout_policy = lambda: cta.policy(probe=False) + [ctaugment.OP('cutout', (1,))]
    aug0 = [x[0]] if anchoring[0] == 'weak' else [ctaugment.apply(x[0], cutout_policy())]
    aug1 = [y for y in x[1:]] if anchoring[1] == 'weak' else [ctaugment.apply(y, cutout_policy()) for y in x[1:]]
    return dict(image=np.stack(aug0 + aug1).astype('f'))
```

Sources: [ablation/ab_fixmatch_anchoring.py:28-42](), [ablation/ab_fixmatch_anchoring.py:51-71]()

### 3. Regularization Techniques

This category explores different regularization approaches to improve FixMatch performance.

#### AB_FixMatch_Sharpen

This ablation adds temperature-based sharpening to the pseudo-labeling process:

- Introduces a temperature parameter `T` for controlling sharpening
- Applies temperature scaling in the softmax function for pseudo-labels
- Keeps the same confidence threshold mechanism

```python
# Original FixMatch:
# pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak))

# AB_FixMatch_Sharpen:
pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak / T))
```

This variation helps understand how prediction sharpening affects the quality of pseudo-labels and consequently the model's performance.

Sources: [ablation/ab_fixmatch_sharpen.py:54]()

### 4. Learning Rate Schedules

This category examines how different learning rate schedules affect training stability and performance.

While the complete implementation file is not provided, all ablation studies share a similar structure where a specific aspect of the algorithm is modified while maintaining the overall FixMatch framework.

## Implementation Details

All ablation studies follow similar implementation patterns:

1. Inherit from the `FixMatch` base class
2. Override the `model` method to modify specific components
3. Maintain the same interface for training and evaluation
4. Add new parameters specific to the ablation study

### Common Code Structure

```mermaid
flowchart TD
    base["Base FixMatch Class"] --> override["Override specific methods"]
    override --> add["Add new parameters"]
    add --> modify["Modify algorithm behavior"]
    modify --> train["Use original training loop"]
    
    subgraph "Common Override Points"
        model["model() Method"]
        gen_labeled["gen_labeled_fn() Method"]
        gen_unlabeled["gen_unlabeled_fn() Method"]
    end
```

Sources: [ablation/ab_fixmatch_adam.py:28-86](), [ablation/ab_fixmatch_sharpen.py:28-78](), [ablation/ab_fixmatch_anchoring.py:50-129]()

## Running Ablation Experiments

Each ablation study includes a `main()` function with appropriate command-line arguments. The experiments can be run directly using the standard TensorFlow configuration.

### Common Parameters

All ablation studies share these common parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `confidence` | Confidence threshold for pseudo-labeling | 0.95 |
| `wd` | Weight decay | 0.0005 |
| `wu` | Unsupervised loss weight | 1 |
| `batch` | Batch size | 64 |
| `uratio` | Unlabeled batch size ratio | 7 |
| `train_kimg` | Training duration (thousands of images) | 65536 |

### Specific Parameters

Each ablation study also introduces specific parameters:

- **AB_FixMatch_Adam**:
  - `beta1`: Beta1 parameter for Adam (default: 0.9)
  - `beta2`: Beta2 parameter for Adam (default: 0.999)
  - Default learning rate: 0.002

- **AB_FixMatch_Sharpen**:
  - `T`: Temperature for sharpening (default: 1)
  - Default learning rate: 0.03

- **AB_FixMatch_Anchoring**:
  - `anchoring`: Augmentation anchoring strategy (default: 'weak.strong')
  - Default learning rate: 0.03

Sources: [ablation/ab_fixmatch_adam.py:113-128](), [ablation/ab_fixmatch_sharpen.py:103-117](), [ablation/ab_fixmatch_anchoring.py:154-168]()

## Results and Findings

The ablation studies in this repository provide insights into the following aspects of FixMatch:

1. The impact of optimizer choice on convergence speed and final accuracy
2. The importance of different augmentation strengths for weak and strong branches
3. The effect of pseudo-label sharpening on the quality of unsupervised learning
4. The influence of learning rate schedules on training stability

These findings help researchers understand which components are most critical to FixMatch's performance and guide future improvements to semi-supervised learning algorithms.

---

# Page: Optimizer Variations

# Optimizer Variations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ablation/ab_fixmatch_adam.py](ablation/ab_fixmatch_adam.py)
- [ablation/ab_fixmatch_momentum.py](ablation/ab_fixmatch_momentum.py)

</details>



## Purpose and Scope

This document details the optimizer variations implemented in the FixMatch repository as part of its ablation studies framework. It covers how different optimization algorithms are integrated with the FixMatch semi-supervised learning approach, focusing on the Adam and Momentum optimizer implementations. For information about other variations such as augmentation techniques, see [Augmentation Variations](#3.2); for regularization approaches, see [Regularization Techniques](#3.3).

## Overview of Optimizer Variations

The FixMatch repository implements different optimizer variations to evaluate their impact on the semi-supervised learning performance. These variations maintain the core FixMatch algorithm while substituting different optimization strategies for model training.

```mermaid
flowchart TD
    base["FixMatch Base Implementation"]
    adam["AB_FixMatch_Adam"]
    momentum["AB_FixMatch_Momentum"]
    
    base --> adam
    base --> momentum
    
    subgraph "Optimization Parameters"
        adam_params["Adam Parameters:
        - Learning rate
        - Beta1 (momentum term)
        - Beta2 (variance term)"]
        
        momentum_params["Momentum Parameters:
        - Learning rate 
        - Momentum value
        - Nesterov acceleration"]
    end
    
    adam --> adam_params
    momentum --> momentum_params
```

Sources: [ablation/ab_fixmatch_adam.py](), [ablation/ab_fixmatch_momentum.py]()

## Implementation Architecture

Both optimizer variations follow a similar architecture but differ in their optimization approach. They inherit from base implementations and modify the optimization process while maintaining the core FixMatch algorithm's structure.

```mermaid
classDiagram
    class FixMatch {
        +model()
        +train()
    }
    
    class CTAReMixMatch {
        +model()
        +train()
    }
    
    class AB_FixMatch_Adam {
        +model(batch, lr, wd, wu, confidence, uratio, beta1, beta2, ema)
    }
    
    class AB_FixMatch_Momentum {
        +model(batch, lr, wd, wu, confidence, uratio, use_nesterov, momentum, ema)
    }
    
    FixMatch <|-- AB_FixMatch_Adam
    CTAReMixMatch <|-- AB_FixMatch_Momentum
```

Sources: [ablation/ab_fixmatch_adam.py:28-87](), [ablation/ab_fixmatch_momentum.py:28-82]()

## Adam Optimizer Implementation

The `AB_FixMatch_Adam` class implements the FixMatch algorithm using the Adam optimizer, which adapts learning rates based on first and second moments of gradients.

### Key Components

- **Class Definition**: `AB_FixMatch_Adam` inherits from the base `FixMatch` class
- **Optimizer Creation**: Uses `tf.train.AdamOptimizer` with configurable beta parameters
- **Learning Rate Schedule**: Implements cosine decay for the learning rate
- **Beta Parameters**: Configurable beta1 (momentum term) and beta2 (variance term)

### Implementation Details

The Adam implementation is defined in the `model` method, which configures the training process:

1. Takes inputs for labeled and unlabeled data
2. Computes logits for all inputs
3. Calculates supervised loss for labeled data
4. Generates pseudo-labels for unlabeled data using confidence thresholding
5. Calculates unsupervised loss using pseudo-labels
6. Applies L2 regularization
7. Creates optimizer with specified parameters
8. Returns dictionary with operations for training and evaluation

The optimizer initialization occurs at:

```
if beta2 == 0:
    train_op = tf.train.AdamOptimizer(lr, beta1, beta2, 1e-4).minimize(
        loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
else:
    train_op = tf.train.AdamOptimizer(lr, beta1, beta2).minimize(
        loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
```

Sources: [ablation/ab_fixmatch_adam.py:29-86](), [ablation/ab_fixmatch_adam.py:74-81]()

## Momentum Optimizer Implementation

The `AB_FixMatch_Momentum` class implements the FixMatch algorithm using the Momentum optimizer, which adds a fraction of the previous update to the current one.

### Key Components

- **Class Definition**: `AB_FixMatch_Momentum` inherits from `CTAReMixMatch`
- **Optimizer Creation**: Uses `tf.train.MomentumOptimizer` with configurable momentum value
- **Nesterov Acceleration**: Optional Nesterov momentum for faster convergence
- **Learning Rate Schedule**: Implements the same cosine decay as the Adam variant

### Implementation Details

The Momentum implementation follows a similar structure to the Adam variant but uses different optimization parameters:

1. Takes inputs for labeled and unlabeled data
2. Processes data through the same semi-supervised learning pipeline
3. Creates a momentum optimizer with specified parameters
4. Applies optimization to the combined loss (supervised + unsupervised + weight decay)

The optimizer initialization occurs at:

```
train_op = tf.train.MomentumOptimizer(lr, momentum, use_nesterov=use_nesterov).minimize(
    loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
```

Sources: [ablation/ab_fixmatch_momentum.py:29-82](), [ablation/ab_fixmatch_momentum.py:74-77]()

## Configuration Parameters

Both optimizer implementations provide configurable parameters that can be set via command-line flags:

### Common Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--confidence` | Threshold for pseudo-label confidence | 0.95 |
| `--wd` | Weight decay for L2 regularization | 0.0005 |
| `--wu` | Weight for unsupervised loss | 1.0 |
| `--uratio` | Ratio of unlabeled to labeled batch size | 7 |
| `--batch` | Batch size for labeled data | 64 |
| `--train_kimg` | Training duration in thousands of images | 65536 |

### Adam-Specific Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--beta1` | Exponential decay rate for first moment | 0.9 |
| `--beta2` | Exponential decay rate for second moment | 0.999 |
| `--lr` | Base learning rate | 0.002 |

### Momentum-Specific Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--momentum` | Momentum value | 0.9 |
| `--nesterov` | Whether to use Nesterov acceleration | True |
| `--lr` | Base learning rate | 0.03 |

Sources: [ablation/ab_fixmatch_adam.py:115-128](), [ablation/ab_fixmatch_momentum.py:111-124]()

## Data Flow and Training Process

The diagram below illustrates the data flow through the optimizer variations, highlighting where the optimizers are applied in the training process:

```mermaid
flowchart TD
    input["Input Data"] --> split["Split Data"]
    split --> labeled["Labeled Data"]
    split --> unlabeled["Unlabeled Data"]
    
    labeled --> weak_aug_l["Weak Augmentation"]
    unlabeled --> weak_aug_u["Weak Augmentation"]
    unlabeled --> strong_aug_u["Strong Augmentation"]
    
    weak_aug_l --> model["Model Forward Pass"]
    weak_aug_u --> model
    strong_aug_u --> model
    
    model --> supervised["Supervised Loss"]
    model --> pseudo["Generate Pseudo-Labels"]
    
    pseudo --> threshold["Apply Confidence Threshold"]
    threshold --> unsupervised["Unsupervised Loss"]
    strong_aug_u --> unsupervised
    
    supervised --> total["Total Loss"]
    unsupervised --> total
    
    subgraph "Optimizer Variations"
        adam["Adam Optimizer:
        - beta1=0.9
        - beta2=0.999
        - lr=0.002"]
        
        momentum["Momentum Optimizer:
        - momentum=0.9
        - nesterov=True
        - lr=0.03"]
    end
    
    total --> optimizer{"Select Optimizer"}
    optimizer --> adam
    optimizer --> momentum
    
    adam --> update["Update Model Parameters"]
    momentum --> update
    
    update --> ema["Apply EMA"]
    ema --> output["Updated Model"]
```

Sources: [ablation/ab_fixmatch_adam.py:29-86](), [ablation/ab_fixmatch_momentum.py:29-82]()

## Usage Examples

To run FixMatch with the Adam optimizer:

```bash
python -m ablation.ab_fixmatch_adam \
  --dataset=cifar10.3@250-1 \
  --train_dir=./experiments \
  --lr=0.002 \
  --beta1=0.9 \
  --beta2=0.999
```

To run FixMatch with the Momentum optimizer:

```bash
python -m ablation.ab_fixmatch_momentum \
  --dataset=cifar10.3@250-1 \
  --train_dir=./experiments \
  --lr=0.03 \
  --momentum=0.9 \
  --nesterov=True
```

Sources: [ablation/ab_fixmatch_adam.py:89-111](), [ablation/ab_fixmatch_momentum.py:85-106]()

## Key Differences Between Optimizers

The main differences between the two optimizer implementations are:

1. **Parent Class**: 
   - Adam variant inherits from `FixMatch`
   - Momentum variant inherits from `CTAReMixMatch`

2. **Default Learning Rate**:
   - Adam: 0.002
   - Momentum: 0.03

3. **Optimization Parameters**:
   - Adam: Controlled by beta1 and beta2
   - Momentum: Controlled by momentum value and Nesterov flag

4. **Implementation Details**:
   - Adam has conditional creation based on beta2 value
   - Momentum directly creates the optimizer with specified parameters

These variations allow researchers to evaluate the impact of different optimization strategies on the FixMatch algorithm's performance in semi-supervised learning tasks.

Sources: [ablation/ab_fixmatch_adam.py](), [ablation/ab_fixmatch_momentum.py]()

---

# Page: Augmentation Variations

# Augmentation Variations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [ablation/ab_fixmatch_anchoring.py](ablation/ab_fixmatch_anchoring.py)
- [ablation/ab_fixmatch_nocutout.py](ablation/ab_fixmatch_nocutout.py)
- [ablation/ab_fixmatch_onlycutout.py](ablation/ab_fixmatch_onlycutout.py)
- [ablation/ab_fixmatch_ra.py](ablation/ab_fixmatch_ra.py)

</details>



## Purpose and Scope

This document details the various augmentation strategies implemented within the FixMatch ablation studies. It covers the different approaches to data augmentation explored in the repository, including anchoring strategies, Random Augment (RA), and CutOut variations. For information about optimizer variations, see [Optimizer Variations](#3.1), and for regularization techniques, see [Regularization Techniques](#3.3).

## Overview of Augmentation in FixMatch

In the FixMatch algorithm, data augmentation plays a crucial role in the semi-supervised learning process. The core concept relies on applying weak augmentation to generate pseudo-labels and strong augmentation for consistency regularization.

### Weak vs. Strong Augmentation

FixMatch uses two tiers of augmentation:

1. **Weak Augmentation**: Simple transformations (typically only flip-and-shift) applied to both labeled data and to unlabeled data for generating pseudo-labels.
2. **Strong Augmentation**: More aggressive transformations applied to unlabeled data to enforce consistency after pseudo-labeling.

```mermaid
flowchart LR
    subgraph "Augmentation Pipeline"
        direction TB
        labeled["Labeled Data"]
        unlabeled["Unlabeled Data"]
        
        labeled --> weakAug["Weak Augmentation"]
        unlabeled --> |"For pseudo-labeling"| weakAug2["Weak Augmentation"]
        unlabeled --> |"For consistency"| strongAug["Strong Augmentation"]
        
        weakAug --> model["Model Training"]
        weakAug2 --> pseudoLabels["Pseudo-Labels"]
        pseudoLabels --> |"Apply to"| strongAug
        strongAug --> model
    end
```

Sources: [ablation/ab_fixmatch_ra.py:67-104]()

## Augmentation Variations in Ablation Studies

The repository includes several ablation studies to analyze the impact of different augmentation strategies on the performance of FixMatch.

### Anchoring Strategies

The anchoring strategy determines how weak and strong augmentations are applied to labeled and unlabeled data pairs. This is implemented in the `AB_FixMatch_Anchoring` class.

```mermaid
flowchart TD
    subgraph "Anchoring Strategy Variations"
        direction LR
        config["FLAGS.anchoring (e.g., 'weak.strong')"]
        
        config --> anchoringLogic["Anchoring Logic in AugmentPoolCTACutOutStyle"]
        
        anchoringLogic --> |"anchoring[0] == 'weak'"| weakFirst["Apply Weak Aug to First Image"]
        anchoringLogic --> |"anchoring[0] != 'weak'"| strongFirst["Apply Strong Aug to First Image"]
        
        anchoringLogic --> |"anchoring[1] == 'weak'"| weakRest["Apply Weak Aug to Rest Images"]
        anchoringLogic --> |"anchoring[1] != 'weak'"| strongRest["Apply Strong Aug to Rest Images"]
    end
```

The anchoring strategy is controlled via the command-line flag `--anchoring` which accepts values like `weak.strong` (default), `weak.weak`, `strong.strong`, etc. This determines whether to apply weak or strong augmentations to different components of the input batch.

Key implementation details:
- Custom augmentation pool class `AugmentPoolCTACutOutStyle` extends `augment.AugmentPoolCTA`
- The anchoring strategy is applied in the `numpy_apply_policies` method
- Strong augmentation includes CutOut as part of the augmentation pipeline

Sources: [ablation/ab_fixmatch_anchoring.py:28-42](), [ablation/ab_fixmatch_anchoring.py:50-71]()

### RandomAugment (RA) Variation

The `FixMatch_RA` class implements a variation of FixMatch that uses RandomAugment for strong augmentation instead of CTAugment (which is the default in the original FixMatch implementation).

```mermaid
flowchart TD
    subgraph "RandomAugment Pipeline"
        direction TB
        inputBatch["Input Batch"]
        
        inputBatch --> |"FLAGS.augment='d.d.rac'"| augPipeline["Augmentation Pipeline"]
        
        augPipeline --> weakRA["'d' - Default/Weak Augmentation"]
        augPipeline --> strongRA["'rac' - RandomAugment + CutOut"]
        
        weakRA --> |"For labeled data and\npseudo-label generation"| model["Model Training"]
        strongRA --> |"For consistency\nregularization"| model
    end
```

Key implementation details:
- Uses the same overall model architecture as standard FixMatch
- Replaces CTAugment with RandomAugment through the flag `FLAGS.set_default('augment', 'd.d.rac')`
- Maintains the same weak/strong augmentation paradigm but with a different strong augmentation strategy

Sources: [ablation/ab_fixmatch_ra.py:28-123](), [ablation/ab_fixmatch_ra.py:157]()

### CutOut Variations

Two specific ablation studies examine the impact of CutOut in the augmentation pipeline:

#### 1. OnlyCutOut Variation

The `AB_FixMatch_OnlyCutOut` class implements a variation where strong augmentation consists solely of CutOut without other transformations.

```mermaid
flowchart TD
    subgraph "OnlyCutOut Implementation"
        direction TB
        inputImages["Input Images"]
        
        inputImages --> |"First image (x[0])"| noAug["No Augmentation\n(Weak)"]
        inputImages --> |"Other images (x[1:])"| onlyCutOut["Only CutOut\n(Strong)"]
        
        noAug --> batchOutput["Augmented Batch"]
        onlyCutOut --> batchOutput
    end
```

Key implementation details:
- Custom augmentation pool class `AugmentPoolCTAOnlyCutOut`
- The strong augmentation applies only CutOut: `cutout_policy = lambda: [ctaugment.OP('cutout', (1,))]`
- No other transformations are applied for strong augmentation

Sources: [ablation/ab_fixmatch_onlycutout.py:26-36](), [ablation/ab_fixmatch_onlycutout.py:39-40]()

#### 2. NoCutOut Variation

The `AB_FixMatch_NoCutOut` class implements a variation where CutOut is completely removed from the strong augmentation pipeline.

```mermaid
flowchart TD
    subgraph "NoCutOut Implementation"
        direction TB
        inputImages["Input Images"]
        
        inputImages --> |"First image (x[0])"| noAug["No Augmentation\n(Weak)"]
        inputImages --> |"Other images (x[1:])"| noCutOut["CTAugment without CutOut\n(Strong)"]
        
        noAug --> batchOutput["Augmented Batch"]
        noCutOut --> batchOutput
    end
```

Key implementation details:
- Custom augmentation pool class `AugmentPoolCTANoCutOut`
- Uses standard CTAugment policy but deliberately excludes CutOut operation
- Augmentation policy is created with `policy = lambda: cta.policy(probe=False)` without adding CutOut

Sources: [ablation/ab_fixmatch_nocutout.py:27-39](), [ablation/ab_fixmatch_nocutout.py:42-43]()

## Comparative Analysis

The table below summarizes the key differences between the augmentation variations implemented in the ablation studies:

| Variation | Description | Implementation | Key Differences |
|-----------|-------------|----------------|-----------------|
| Default FixMatch | CTAugment + CutOut for strong augmentation | Base implementation | Balanced approach with CTAugment and CutOut |
| Anchoring | Configurable weak/strong strategy | `AB_FixMatch_Anchoring` | Flexible control over augmentation strategy for different parts of the batch |
| RandomAugment | RA + CutOut for strong augmentation | `FixMatch_RA` | Different augmentation algorithm that may provide better diversity |
| OnlyCutOut | Only CutOut for strong augmentation | `AB_FixMatch_OnlyCutOut` | Isolates impact of CutOut without other transformations |
| NoCutOut | CTAugment without CutOut | `AB_FixMatch_NoCutOut` | Tests performance without the regularization effect of CutOut |

These variations allow researchers to isolate and understand the impact of different augmentation strategies on the performance of the FixMatch algorithm, particularly for semi-supervised learning scenarios with limited labeled data.

```mermaid
flowchart TD
    subgraph "Augmentation Variation Relationships"
        direction TB
        fixmatch["FixMatch Base\n(CTAugment + CutOut)"]
        
        fixmatch --> anchoring["AB_FixMatch_Anchoring\n(Configurable weak/strong)"]
        fixmatch --> ra["FixMatch_RA\n(RandomAugment)"]
        fixmatch --> onlyCutOut["AB_FixMatch_OnlyCutOut\n(Only CutOut)"]
        fixmatch --> noCutOut["AB_FixMatch_NoCutOut\n(No CutOut)"]
    end
```

Sources: [ablation/ab_fixmatch_anchoring.py](), [ablation/ab_fixmatch_ra.py](), [ablation/ab_fixmatch_onlycutout.py](), [ablation/ab_fixmatch_nocutout.py]()

---

# Page: Regularization Techniques

# Regularization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ablation/ab_fixmatch_meanteacher.py](ablation/ab_fixmatch_meanteacher.py)
- [ablation/ab_fixmatch_meanteacher_train.py](ablation/ab_fixmatch_meanteacher_train.py)
- [ablation/ab_fixmatch_sharpen.py](ablation/ab_fixmatch_sharpen.py)
- [ablation/ab_fixmatch_sharpen_conditional_consistency.py](ablation/ab_fixmatch_sharpen_conditional_consistency.py)

</details>



This document details the regularization techniques implemented in the FixMatch codebase as ablation studies. These techniques aim to improve semi-supervised learning performance by modifying how pseudo-labels are generated and used for unlabeled data. For information about other performance enhancement approaches like augmentation methods, see [Augmentation Variations](#3.2).

## Overview of Regularization in FixMatch

In semi-supervised learning, regularization techniques help constrain model training to prevent overfitting on limited labeled data and improve generalization. FixMatch implements several regularization approaches to enhance the quality of pseudo-labels used in the unsupervised learning component.

```mermaid
flowchart TD
    subgraph "Regularization Techniques in FixMatch"
        base["Standard FixMatch"]
        sharpen["Temperature Sharpening"]
        meanteacher["Mean Teacher"]
        conditional["Conditional Consistency"]
    end
    
    base --> |"Hard pseudo-labels with\nconfidence thresholding"| unsupervised["Unsupervised Loss"]
    sharpen --> |"Sharpened distributions\nwith temperature T"| unsupervised
    meanteacher --> |"EMA model-generated\npseudo-labels"| unsupervised
    conditional --> |"Soft pseudo-labels with\nconfidence filtering"| unsupervised
    
    unsupervised --> totalLoss["Total Loss"]
    supervised["Supervised Loss"] --> totalLoss
    
    totalLoss --> optimizer["Optimizer"]
    optimizer --> |"Update"| model["Model Parameters"]
    model --> |"EMA update"| emaModel["EMA Model Parameters"]
```

Sources: [ablation/ab_fixmatch_sharpen.py](), [ablation/ab_fixmatch_meanteacher.py]()), [ablation/ab_fixmatch_sharpen_conditional_consistency.py]()

## Core Regularization Techniques

### Temperature-Based Sharpening

Temperature sharpening adjusts the "peakedness" of probability distributions for pseudo-labels by applying a temperature parameter to the softmax outputs. Lower temperature values (T < 1) make confident predictions more confident while reducing the confidence of uncertain predictions.

```mermaid
flowchart LR
    logits["Raw Logits"] --> |"softmax(logits/T)\nT < 1"| sharpened["Sharpened Distribution"]
    sharpened --> |"argmax"| pseudo["Pseudo-Labels"]
    sharpened --> |"max value ≥ threshold"| mask["Confidence Mask"]
    
    subgraph "Example (T=0.5)"
        raw["[2.0, 1.0, 0.5]"] --> |"T=1.0"| normal["[0.59, 0.24, 0.17]"]
        raw --> |"T=0.5"| sharp["[0.71, 0.21, 0.08]"]
    end
    
    pseudo --> |"AND"| filtered["Filtered Pseudo-Labels"]
    mask --> filtered
```

Implementation details:
- Defined in `AB_FixMatch_Sharpen` class
- Temperature parameter `T` controls sharpening intensity
- Lower T values produce more confident (peaked) distributions
- Key implementation: [ablation/ab_fixmatch_sharpen.py:54-55]()
```
pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak / T))
```

Sources: [ablation/ab_fixmatch_sharpen.py:28-62]()

### Mean Teacher Approach

The Mean Teacher approach maintains an exponential moving average (EMA) of model parameters to create a more stable "teacher" model. This teacher model generates potentially more reliable pseudo-labels for unlabeled data.

```mermaid
flowchart TD
    weakAug["Weakly Augmented\nUnlabeled Data"] --> studentModel["Student Model\n(Current Parameters)"]
    weakAug --> teacherModel["Teacher Model\n(EMA Parameters)"]
    strongAug["Strongly Augmented\nUnlabeled Data"] --> studentModel
    
    teacherModel --> |"Generate"| pseudoLabels["Pseudo-Labels"]
    pseudoLabels --> |"Confidence\nFiltering"| filteredLabels["Filtered Pseudo-Labels"]
    
    studentModel --> |"Predictions on\nStrong Augmentation"| predictions["Student Predictions"]
    
    filteredLabels --> loss["Unsupervised Loss"]
    predictions --> loss
    
    studentModel --> |"EMA Update\nθ_t = α·θ_t-1 + (1-α)·θ_s"| teacherModel
```

Implementation details:
- Defined in `AB_FixMatch_MeanTeacher` class
- Uses an EMA of model parameters with decay rate (typically 0.999)
- The teacher model (EMA model) generates pseudo-labels from weakly augmented data
- The student model (current model) is trained on strongly augmented data
- Key implementation: [ablation/ab_fixmatch_meanteacher.py:59-61]()
```
logits_weak_mt = utils.para_cat(lambda x: classifier(x, getter=ema_getter, training=False), y_in[:, 0])
pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak_mt))
```

Sources: [ablation/ab_fixmatch_meanteacher.py:28-67](), [ablation/ab_fixmatch_meanteacher_train.py:28-67]()

### Conditional Consistency Regularization

Conditional consistency combines confidence thresholding with soft pseudo-labels. Instead of converting high-confidence predictions to hard labels (one-hot vectors), this approach preserves the probability distribution of confident predictions and uses them as soft targets.

```mermaid
flowchart TD
    weakAug["Weakly Augmented Data"] --> model["Model"]
    model --> softPredictions["Soft Predictions"]
    
    softPredictions --> |"max(p) ≥ confidence"| confidenceFilter["Confidence Filter"]
    softPredictions --> |"Optional\nSharpening"| sharpened["Sharpened Predictions"]
    
    confidenceFilter --> |"High Confidence\nMask"| highConfidence["High Confidence Mask"]
    sharpened --> |"AND"| filteredSoft["Filtered Soft Pseudo-Labels"]
    highConfidence --> filteredSoft
    
    strongAug["Strongly Augmented Data"] --> |"Forward Pass"| strongPredictions["Strong Predictions"]
    
    filteredSoft --> |"Soft Cross-Entropy\nLoss"| softLoss["Soft Cross-Entropy Loss"]
    strongPredictions --> softLoss
```

Implementation details:
- Defined in `AB_FixMatch_SharpenConditionalConsistency` class
- Uses soft cross-entropy instead of sparse categorical cross-entropy
- Can optionally apply temperature sharpening before using as targets
- Key implementation: [ablation/ab_fixmatch_sharpen_conditional_consistency.py:54-58]()
```
pseudo_labels = tf.stop_gradient(tf.nn.softmax(logits_weak))
pseudo_mask = tf.to_float(tf.reduce_max(pseudo_labels, axis=1) >= confidence)
sharp_labels = tf.stop_gradient(tf.nn.softmax(logits_weak / T))
loss_xeu = tf.nn.softmax_cross_entropy_with_logits_v2(labels=sharp_labels, logits=logits_strong)
```

Sources: [ablation/ab_fixmatch_sharpen_conditional_consistency.py:28-61]()

## Comparison of Regularization Techniques

Each regularization technique modifies how pseudo-labels are generated and used, with different trade-offs:

| Technique | Pseudo-Label Type | Key Parameters | Loss Function | Implementation Class |
|-----------|-------------------|----------------|---------------|---------------------|
| Standard FixMatch | Hard (argmax) | confidence=0.95 | Sparse categorical cross-entropy | `FixMatch` |
| Temperature Sharpening | Hard (argmax of sharpened) | T (temperature)<br>confidence=0.95 | Sparse categorical cross-entropy | `AB_FixMatch_Sharpen` |
| Mean Teacher | Hard (argmax from EMA model) | ema=0.999<br>confidence=0.95 | Sparse categorical cross-entropy | `AB_FixMatch_MeanTeacher` |
| Mean Teacher (Train) | Hard (argmax from EMA model in training mode) | ema=0.999<br>confidence=0.95 | Sparse categorical cross-entropy | `AB_FixMatch_MeanTeacher_Train` |
| Conditional Consistency | Soft (optionally sharpened) | confidence=0.95<br>T (optional) | Soft cross-entropy | `AB_FixMatch_SharpenConditionalConsistency` |

Sources: [ablation/ab_fixmatch_sharpen.py](), [ablation/ab_fixmatch_meanteacher.py](), [ablation/ab_fixmatch_meanteacher_train.py](), [ablation/ab_fixmatch_sharpen_conditional_consistency.py]()

## Configuration Parameters

All regularization techniques include configurable parameters that can be set when running the models:

```mermaid
flowchart LR
    subgraph "Common Parameters"
        confidence["confidence: Threshold for\nfiltering pseudo-labels"]
        wu["wu: Weight for\nunsupervised loss"]
        wd["wd: Weight decay\nregularization"]
    end
    
    subgraph "Technique-Specific Parameters"
        T["T: Temperature for\nsharpening (T < 1)"]
        ema["ema: Decay rate for\nExponential Moving Average"]
    end
    
    confidence --> regularization["Regularization Technique"]
    wu --> regularization
    wd --> regularization
    T --> regularization
    ema --> regularization
```

Key parameters and their default values:
- `confidence`: Threshold for confidence filtering (default: 0.95)
- `wu`: Weight for unsupervised loss component (default: 1.0)
- `wd`: Weight decay regularization parameter (default: 0.0005)
- `T`: Temperature parameter for sharpening (temperature implementations only)
- `ema`: Exponential moving average decay rate (default: 0.999, for Mean Teacher implementations)

Sources: [ablation/ab_fixmatch_sharpen.py:105-116](), [ablation/ab_fixmatch_meanteacher.py:106-117](), [ablation/ab_fixmatch_sharpen_conditional_consistency.py:106-118]()

## Implementation Details 

Each regularization technique extends the base `FixMatch` class, overriding the `model` method to implement its specific approach. The implementations share common elements:

1. All techniques implement confidence thresholding with a configurable threshold
2. All use weakly and strongly augmented versions of unlabeled data
3. All maintain an EMA of model parameters for evaluation
4. All use momentum optimization with the same learning rate schedule
5. The unsupervised loss is weighted by the `wu` parameter

The key differences are in how pseudo-labels are generated and what loss function is used for the unsupervised component.

Sources: [ablation/ab_fixmatch_sharpen.py:28-78](), [ablation/ab_fixmatch_meanteacher.py:28-79](), [ablation/ab_fixmatch_sharpen_conditional_consistency.py:28-78]()

---

# Page: Learning Rate Schedules

# Learning Rate Schedules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ablation/ab_fixmatch_linearlr.py](ablation/ab_fixmatch_linearlr.py)

</details>



This document provides a detailed explanation of the learning rate scheduling mechanisms implemented in the FixMatch codebase, focusing specifically on the linear learning rate schedule used in the ablation studies. For information about other ablation studies including optimizer variations, see [Optimizer Variations](#3.1), and for augmentation strategies, see [Augmentation Variations](#3.2).

## Overview

Learning rate schedules determine how the learning rate changes during training. In semi-supervised learning frameworks like FixMatch, the choice of learning rate schedule can significantly impact model convergence and final performance. This page documents the implementation and usage of the linear learning rate schedule in the FixMatch ablation studies.

Sources: [ablation/ab_fixmatch_linearlr.py:1-121]()

## Default Learning Rate Approach

In the standard FixMatch implementation, a constant learning rate is typically used, with potential cosine decay. The ablation study with linear learning rate allows for investigating whether a gradual transition from initial to final learning rate values benefits training dynamics.

## Linear Learning Rate Implementation

The linear learning rate schedule is implemented in the `AB_FixMatch_LinearLR` class, which extends the base `FixMatch` class. The key implementation is found in the `model` method where the learning rate transitions linearly from an initial value to a final value over the course of training.

```mermaid
graph TD
    subgraph "Learning Rate Calculation"
        A["Initial LR (lr)"] --> C["Linear Interpolation Formula"]
        B["Final LR (lr_end)"] --> C
        D["Current Step / Total Steps"] --> C
        C --> E["Current Learning Rate"]
    end
```

Sources: [ablation/ab_fixmatch_linearlr.py:34-36]()

The core implementation of the linear learning rate schedule is:

```
lr += (lr_end - lr) * tf.clip_by_value(tf.to_float(self.step) / (FLAGS.train_kimg << 10), 0, 1)
```

This formula:
1. Calculates the training progress as the ratio of current step to total steps
2. Clips this value between 0 and 1
3. Uses this ratio to linearly interpolate between the initial learning rate (`lr`) and final learning rate (`lr_end`)

The learning rate is then logged to TensorBoard for monitoring:

```
tf.summary.scalar('monitors/lr', lr)
```

Sources: [ablation/ab_fixmatch_linearlr.py:35-36]()

## Class Hierarchy and Integration

The linear learning rate schedule is implemented as an ablation study class that inherits from the main FixMatch implementation.

```mermaid
classDiagram
    class FixMatch {
        +model(batch, lr, wd, wu, confidence, uratio, ...)
        +train(nkimg, report_nimg)
        +classifier(x, ...)
    }
    
    class AB_FixMatch_LinearLR {
        +model(batch, lr, lr_end, wd, wu, confidence, uratio, ...)
    }
    
    FixMatch <|-- AB_FixMatch_LinearLR
```

The `AB_FixMatch_LinearLR` class overrides the `model` method to implement the linear learning rate schedule while maintaining the rest of the FixMatch algorithm's functionality.

Sources: [ablation/ab_fixmatch_linearlr.py:27-81]()

## Learning Rate Schedule Comparison

Different learning rate schedules have different characteristics that affect training dynamics. Here's a comparison of learning rate profiles over time:

```mermaid
graph LR
    subgraph "Learning Rate Schedules"
        direction TB
        C["Constant LR"] --- |"Standard FixMatch"| F["No change over time"]
        L["Linear LR"] --- |"AB_FixMatch_LinearLR"| G["Gradual transition from initial to final LR"]
        CS["Cosine Schedule"] --- |"Not in ablation but common"| H["Smooth decay with slower final reduction"]
    end
```

Sources: [ablation/ab_fixmatch_linearlr.py:34-36]()

## Training Process Integration

The learning rate schedule is integrated into the overall training process of FixMatch. Here's how the linear learning rate fits into the training workflow:

```mermaid
flowchart TD
    subgraph "FixMatch Training with Linear LR"
        A["Initialize Parameters"]
        B["Set initial LR and final LR"]
        C["Begin Training Loop"]
        D["Calculate current LR based on progress"]
        E["Forward Pass with Labeled Data"]
        F["Forward Pass with Unlabeled Data"]
        G["Calculate Loss"] 
        H["Update Model with Momentum Optimizer"]
        I["Repeat until convergence"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H --> C
        C --> I
    end
```

Sources: [ablation/ab_fixmatch_linearlr.py:72-75](), [ablation/ab_fixmatch_linearlr.py:102-103]()

## Configuration and Parameters

The linear learning rate schedule implementation adds several configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `lr` | 0.03 | Initial learning rate |
| `lr_end` | 0.02 | Final learning rate |
| `wd` | 0.0005 | Weight decay for L2 regularization |
| `wu` | 1 | Pseudo-label loss weight |
| `train_kimg` | 2^16 | Training duration in thousands of images |

These parameters can be configured via command-line flags when running the ablation study.

Sources: [ablation/ab_fixmatch_linearlr.py:106-120]()

## Optimizer Context

The linear learning rate schedule is used with a momentum optimizer with Nesterov acceleration (momentum value of 0.9). The optimizer is responsible for updating the model weights based on:
1. Cross-entropy loss from labeled data
2. Pseudo-label cross-entropy from unlabeled data (weighted by `wu`)
3. Weight decay regularization (weighted by `wd`)

```python
train_op = tf.train.MomentumOptimizer(lr, 0.9, use_nesterov=True).minimize(
    loss_xe + wu * loss_xeu + wd * loss_wd, colocate_gradients_with_ops=True)
```

Sources: [ablation/ab_fixmatch_linearlr.py:72-75]()

## Running Experiments

To run experiments with the linear learning rate schedule, use the main entry point with appropriate flags:

```
python -m ablation.ab_fixmatch_linearlr --confidence=0.95 --lr=0.03 --lr_end=0.02 --wd=0.0005 --dataset=cifar10.3@250-1
```

The implementation allows for direct comparison with the standard FixMatch approach to evaluate whether linear learning rate schedules provide any performance benefits for semi-supervised learning.

Sources: [ablation/ab_fixmatch_linearlr.py:83-103](), [ablation/ab_fixmatch_linearlr.py:106-121]()

## Summary

The linear learning rate schedule in FixMatch provides a way to gradually transition from a higher initial learning rate to a lower final learning rate, which may help with balancing exploration and exploitation during training. This ablation study allows researchers to evaluate the impact of such schedules on the performance of semi-supervised learning algorithms.

---

# Page: ImageNet Implementation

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

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imagenet/datasets/datasets.py](imagenet/datasets/datasets.py)
- [imagenet/datasets/imagenet.py](imagenet/datasets/imagenet.py)
- [imagenet/prep_imagenet_data/save_sharded_data.py](imagenet/prep_imagenet_data/save_sharded_data.py)

</details>



This document describes the ImageNet data pipeline used in the FixMatch implementation. It covers the process of data preparation, sharding, loading, and preprocessing for semi-supervised learning with ImageNet. For general information about the overall FixMatch algorithm, see [FixMatch Algorithm](#2.1).

## Overview

The ImageNet data pipeline in FixMatch is designed to efficiently process the large-scale ImageNet dataset for semi-supervised learning tasks. It handles data preparation, sharding, loading, and preprocessing to provide batches of labeled and unlabeled data to the training process.

```mermaid
flowchart TB
    subgraph "Data Preparation"
        raw["Raw ImageNet Data"] --> sharding["Sharding Process (save_sharded_data.py)"]
        sharding --> tfrecords["TFRecord Shards"]
    end
    
    subgraph "Data Loading"
        tfrecords --> dataset_creation["Dataset Creation"]
        dataset_creation --> supervised["Supervised Dataset"]
        dataset_creation --> unsupervised["Unsupervised Dataset"]
    end
    
    subgraph "Data Processing"
        supervised --> sup_aug["Supervised Data Augmentation"]
        unsupervised --> weak_aug["Weak Augmentation"]
        unsupervised --> strong_aug["Strong Augmentation"]
        sup_aug --> batch_combination["Batch Combination"]
        weak_aug --> batch_combination
        strong_aug --> batch_combination
    end
    
    batch_combination --> training["Training Process"]
```

Sources: [imagenet/prep_imagenet_data/save_sharded_data.py](), [imagenet/datasets/datasets.py](), [imagenet/datasets/imagenet.py]()

## Data Preparation and Sharding

Before training can begin, raw ImageNet data must be converted to TFRecord format and sharded appropriately. The `save_sharded_data.py` script handles this process using Apache Beam for parallel processing.

### Sharding Process

The sharding process involves:
1. Reading input TFRecord files containing ImageNet data
2. Redistributing the data according to a specified sharding file
3. Writing the resharded data to new TFRecord files

```mermaid
flowchart LR
    subgraph "save_sharded_data.py"
        input["Input TFRecords"] --> read["ReadFromTFRecord"]
        read --> sample["Optional Sampling"]
        sample --> regroup["Regroup by Shard ID"]
        regroup --> save["Save to TFRecord Shards"]
    end
```

The sharding file specifies how each example should be distributed across shards, mapping filenames to shard IDs and positions within those shards:

```
filename1.jpg,0,0
filename2.jpg,0,1
filename3.jpg,1,0
...
```

This allows deterministic control over how data is split for training and validation.

Sources: [imagenet/prep_imagenet_data/save_sharded_data.py:14-108]()

## Input Pipeline Components

The input pipeline consists of two main classes:

1. `ImageNetInput`: Handles loading and preprocessing regular ImageNet data for either supervised training or evaluation
2. `ImageNetSslTrainInput`: Extends the functionality to handle both supervised and unsupervised data for semi-supervised learning

### ImageNetInput Class

The `ImageNetInput` class provides the core functionality for loading and preprocessing ImageNet data. It handles:

- Loading TFRecord files containing ImageNet examples
- Parsing and preprocessing images
- Applying augmentations
- Batching examples for training or evaluation

```mermaid
classDiagram
    class "ImageNetInput" {
        +is_training: bool
        +batch_size: int
        +augmentation: callable
        +file_pattern: str
        +num_images: int
        +num_classes: int
        +dataset_parser(value): dict
        +make_parsed_dataset(ctx): Dataset
        +input_fn(ctx): Dataset
    }
```

Sources: [imagenet/datasets/imagenet.py:235-381]()

### ImageNetSslTrainInput Class

For semi-supervised learning, the `ImageNetSslTrainInput` class manages both supervised and unsupervised data streams:

```mermaid
classDiagram
    class "ImageNetSslTrainInput" {
        +supervised_input: ImageNetInput
        +unsupervised_input: ImageNetInput
        +batch_size: int
        +num_images: int
        +num_classes: int
        +input_fn(ctx): Dataset
    }
```

This class creates two separate `ImageNetInput` instances – one for supervised data and one for unsupervised data – and combines their outputs into a single dataset.

Sources: [imagenet/datasets/imagenet.py:407-464]()

## Dataset Creation Flow

Creating datasets for semi-supervised learning involves several steps managed by helper functions in `datasets.py`. The key functions are:

- `make_train_eval_datasets`: Creates standard supervised datasets for training and evaluation
- `make_ssl_train_eval_datasets`: Creates specialized datasets for semi-supervised learning

```mermaid
flowchart TB
    subgraph "make_ssl_train_eval_datasets"
        sup_split["Supervised Split"] --> sup_input["ImageNetInput (supervised)"]
        unsup_split["Unsupervised Split (train)"] --> unsup_input["ImageNetInput (unsupervised)"]
        sup_input --> ssl_train["ImageNetSslTrainInput"]
        unsup_input --> ssl_train
        ssl_train --> train_dataset["Training Dataset"]
        
        test_split["Test Split"] --> eval_input["ImageNetInput (eval)"]
        eval_input --> eval_dataset["Evaluation Dataset"]
    end
```

These functions handle the distribution of input pipelines across multiple workers when using TPUs or other distributed training systems.

Sources: [imagenet/datasets/datasets.py:144-213]()

## Data Reading and Preprocessing

### TFRecord Format

The ImageNet data is stored in TFRecord format with the following features:

| Feature Key | Feature Type | Description |
|-------------|--------------|-------------|
| `image/encoded` | `FixedLenFeature((), tf.string)` | JPEG-encoded image data |
| `image/format` | `FixedLenFeature((), tf.string)` | Image format (typically 'jpeg') |
| `image/class/label` | `FixedLenFeature([], tf.int64)` | Class label (1-1000) |
| `image/class/text` | `FixedLenFeature([], tf.string)` | Text description of class |
| `image/object/bbox/*` | `VarLenFeature(tf.float32)` | Bounding box coordinates (if available) |

### Preprocessing Steps

Image preprocessing includes:

1. Decoding JPEG data
2. Random or center cropping depending on whether it's for training or evaluation
3. Resizing to 224x224 pixels
4. Optional saturation to uint8
5. Application of weak or strong augmentations
6. Rescaling pixel values (optional)

```mermaid
flowchart TB
    subgraph "preprocess_image"
        image_bytes["Image Bytes"] --> is_training{"Is Training?"}
        is_training -->|Yes| random_crop["Random Crop"]
        is_training -->|No| center_crop["Center Crop"]
        random_crop --> resize["Resize to 224x224"]
        center_crop --> resize
        resize --> default_aug{"Default Augment?"}
        default_aug -->|Yes| flip["Random Flip"]
        default_aug -->|No| custom_aug{"Custom Augment?"}
        flip --> custom_aug
        custom_aug -->|Yes| augment["Apply Augmentation"]
        custom_aug -->|No| cast["Cast to Float"]
        augment --> cast
        cast --> scale{"Scale and Center?"}
        scale -->|Yes| normalize["Normalize to [-1,1]"]
        scale -->|No| output["Output Tensor Dict"]
        normalize --> output
    end
```

Sources: [imagenet/datasets/imagenet.py:185-232]()

## Semi-Supervised Data Handling

For semi-supervised learning with FixMatch, the data pipeline needs to provide:

1. Supervised examples with labels
2. Unsupervised examples with both weak and strong augmentations

The `ImageNetSslTrainInput` class handles this by combining outputs from two separate `ImageNetInput` instances:

```mermaid
flowchart LR
    subgraph "Semi-Supervised Data Flow"
        sup_dataset["Supervised Dataset"] --> zip["Dataset.zip()"]
        unsup_dataset["Unsupervised Dataset"] --> zip
        zip --> combine["combine_sup_unsup_datasets()"]
        combine --> prefetch["Prefetch"]
        prefetch --> output["Final Dataset"]
    end
```

The `_combine_sup_unsup_datasets` function merges the supervised and unsupervised examples into a single dictionary, renaming unsupervised images to `unsup_image` and `unsup_aug_image` to distinguish them.

Sources: [imagenet/datasets/imagenet.py:384-404](), [imagenet/datasets/imagenet.py:443-464]()

## Dataset Splits

The codebase supports several predefined dataset splits for ImageNet:

| Split Name | Description | Number of Images |
|------------|-------------|------------------|
| `train` | Full training set | 1,281,167 |
| `test` | Validation set | 50,000 |
| `train128116.1-5` | 10% subsets (5 folds) | 128,116 each |
| `train64058.1-5` | 5% subsets (5 folds) | 64,058 each |
| `train12811.1-5` | 1% subsets (5 folds) | 12,811 each |

These splits allow for experiments with different amounts of labeled data, which is crucial for semi-supervised learning evaluation.

Sources: [imagenet/datasets/imagenet.py:35-74]()

## Performance Optimizations

The data pipeline includes several optimizations for performance:

1. Prefetching using `tf.data.experimental.AUTOTUNE`
2. Parallel interleaving of file reading with `cycle_length=16`
3. Parallel preprocessing with `num_parallel_batches=2`
4. Non-deterministic ordering for training data
5. Appropriate buffer sizes for shuffling and reading

These optimizations ensure that data loading doesn't become a bottleneck during training, especially when working with the large ImageNet dataset.

Sources: [imagenet/datasets/imagenet.py:342-381]()

## Integration with Training

The data pipeline integrates with the training process through the `make_ssl_train_eval_datasets` function, which creates a `Datasets` named tuple containing:

- `train_dataset`: Combined supervised and unsupervised training data
- `eval_dataset`: Evaluation data
- `num_classes`: Number of classes (1000 for ImageNet)
- `steps_per_epoch`: Number of steps per training epoch
- `steps_per_eval`: Number of steps per evaluation

This structure provides all the necessary information for the training loop to consume the data efficiently.

Sources: [imagenet/datasets/datasets.py:23-29](), [imagenet/datasets/datasets.py:80-84]()

---

# Page: Augmentation Strategies

# Augmentation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imagenet/augment/augment.py](imagenet/augment/augment.py)
- [imagenet/augment/augment_ops.py](imagenet/augment/augment_ops.py)
- [imagenet/augment/ct_augment.py](imagenet/augment/ct_augment.py)
- [imagenet/augment/rand_augment.py](imagenet/augment/rand_augment.py)
- [imagenet/augment/weak_augment.py](imagenet/augment/weak_augment.py)

</details>



This document provides a detailed overview of the augmentation strategies used in the ImageNet implementation of FixMatch. These augmentation techniques are critical components of the semi-supervised learning approach, providing the necessary transformations to generate multiple views of images for consistency training. For information about the overall FixMatch algorithm, see [FixMatch Algorithm](#2.1).

## 1. Augmentation Framework Overview

The ImageNet implementation of FixMatch employs a flexible augmentation framework that supports multiple augmentation strategies. This framework is designed to create both weak and strong augmentations, which are essential for the FixMatch algorithm's consistency regularization approach.

```mermaid
flowchart TD
    subgraph "Augmentation Framework"
        augment["augment.py\nFramework Entry Point"]
        createAug["create_augmenter()"]
        createSSLAug["create_ssl_augmenter()"]
    end
    
    subgraph "Augmentation Strategies"
        ctAugment["CTAugment\n(Control Theory Augment)"]
        randAugment["RandAugment\n(Random Augmentation)"]
        weakAugment["Weak Augmentation\n(Flip or No-op)"]
    end
    
    subgraph "Augmentation Operations"
        augOps["augment_ops.py\nIndividual Operations"]
        colorOps["Color Operations\n(Contrast, Brightness, etc.)"]
        geometricOps["Geometric Operations\n(Rotate, Shear, etc.)"]
        filterOps["Filter Operations\n(Blur, Solarize, etc.)"]
    end
    
    augment --> createAug
    augment --> createSSLAug
    
    createAug --> ctAugment
    createAug --> randAugment
    createAug --> weakAugment
    
    createSSLAug --> ctAugment
    createSSLAug --> randAugment
    createSSLAug --> weakAugment
    
    ctAugment --> augOps
    randAugment --> augOps
    
    augOps --> colorOps
    augOps --> geometricOps
    augOps --> filterOps
```

Sources: [imagenet/augment/augment.py:36-60](), [imagenet/augment/augment.py:61-90]()

The augmentation framework consists of several key components:

1. **Augmentation Factory Functions** - Functions that create specific augmenters based on configuration parameters
2. **Augmentation Strategies** - Different approaches to selecting and applying transformations
3. **Operation Library** - A comprehensive set of image transformation operations

## 2. Core Augmentation Strategies

The codebase implements three main augmentation strategies, each with different characteristics and use cases:

| Strategy | Description | Strength | State | Use in FixMatch |
|----------|-------------|----------|-------|----------------|
| Weak Augmentation | Simple transformations (flip or no-op) | Weak | Stateless | Used for labeled data and weak view of unlabeled data |
| RandAugment | Random selection of operations with fixed or random magnitude | Strong | Stateless | Used for strong view of unlabeled data |
| CTAugment | Adaptive augmentation that learns operation effectiveness | Strong | Stateful | Used for strong view of unlabeled data |

Sources: [imagenet/augment/weak_augment.py:19-27](), [imagenet/augment/rand_augment.py:114-188](), [imagenet/augment/ct_augment.py:135-309]()

### 2.1. Weak Augmentation

Weak augmentation provides minimal transformations to preserve semantic content while introducing some variation. In the FixMatch implementation, weak augmentation consists of either horizontal flipping or no transformation at all.

```mermaid
flowchart LR
    input["Input Image"] --> weakAug["Weak Augmentation"]
    weakAug --> |"flip_augmentation()"| flip["Random Horizontal Flip"]
    weakAug --> |"noop_augmentation()"| noop["No Operation (Identity)"]
    flip --> output["Output Image"]
    noop --> output
```

Sources: [imagenet/augment/weak_augment.py:19-27](), [imagenet/augment/augment.py:47-51]()

### 2.2. RandAugment

RandAugment is a strong augmentation strategy that randomly applies a sequence of transformations from a predefined set, with configurable magnitude. This approach provides diverse and substantial image transformations.

```mermaid
flowchart TD
    input["Input Image"] --> randAug["RandAugment"]
    
    subgraph "RandAugment Process"
        layers["Apply num_layers Transformations"]
        selectOp["Randomly Select Operation"]
        setLevel["Determine Magnitude Level"]
        applyOp["Apply Operation with Level"]
    end
    
    randAug --> layers
    layers --> selectOp
    selectOp --> setLevel
    setLevel --> applyOp
    applyOp --> |"Loop for num_layers"| selectOp
    
    applyOp --> output["Augmented Image"]
    
    subgraph "Available Operations"
        direction LR
        autocontrast["AutoContrast"]
        equalize["Equalize"]
        rotate["Rotate"]
        color["Color"]
        contrast["Contrast"]
        translate["TranslateX/Y"]
        shear["ShearX/Y"]
        solarize["Solarize"]
        invert["Invert"]
        posterize["Posterize"]
    end
```

Sources: [imagenet/augment/rand_augment.py:114-188](), [imagenet/augment/rand_augment.py:23-27]()

Key features of RandAugment:
- Applies `num_layers` transformations sequentially (default=2)
- Randomly selects augmentation operations from a predefined list
- Uses a fixed or randomly sampled magnitude level
- Optional probability to apply each transformation

### 2.3. CTAugment (Control Theory Augment)

CTAugment is an adaptive augmentation strategy that learns the effectiveness of different augmentation operations and their magnitude levels. It uses a feedback mechanism to update the probability distribution of operations based on their impact on model predictions.

```mermaid
flowchart TD
    input["Input Image"] --> cta["CTAugment"]
    
    subgraph "CTAugment Process"
        direction TB
        probe["Probe Mode (Exploration)"]
        augment["Augment Mode (Exploitation)"]
        
        probeSelect["Sample Operations Uniformly"]
        probeApply["Apply Operations to Create Probe Image"]
        
        augSelect["Sample Operations from Distribution"]
        augApply["Apply Operations to Create Augmented Image"]
        
        update["Update Operation Effectiveness"]
    end
    
    cta --> probe
    cta --> augment
    
    probe --> probeSelect
    probeSelect --> probeApply
    probeApply --> probeImage["Probe Image"]
    
    augment --> augSelect
    augSelect --> augApply
    augApply --> augImage["Augmented Image"]
    
    probeImage --> modelFwd["Model Forward Pass"]
    modelFwd --> proximity["Compute Confidence on Correct Class"]
    proximity --> update
    update --> rates["Update Operation Rates/Probabilities"]
    
    rates --> augSelect
```

Sources: [imagenet/augment/ct_augment.py:135-309]()

Key features of CTAugment:
- Maintains a state of operation effectiveness (rates and probabilities)
- Uses uniform sampling for probe images (exploration)
- Uses learned distribution for augmented images (exploitation)
- Updates effectiveness based on model predictions
- Supports multiple augmentation layers

## 3. Augmentation Operations

The augmentation framework provides a rich library of image transformation operations that serve as building blocks for the augmentation strategies.

```mermaid
flowchart LR
    subgraph "Augmentation Operations"
        direction TB
        
        subgraph "Color Operations"
            autoContrast["AutoContrast"]
            brightness["Brightness"]
            color["Color"]
            contrast["Contrast"]
            equalize["Equalize"]
            invert["Invert"]
            posterize["Posterize"]
            solarize["Solarize"]
            solarizeAdd["SolarizeAdd"]
        end
        
        subgraph "Geometric Operations"
            rotate["Rotate"]
            shearX["ShearX"]
            shearY["ShearY"]
            translateX["TranslateX"]
            translateY["TranslateY"]
            rescale["Rescale"]
        end
        
        subgraph "Filter Operations"
            blur["Blur"]
            smooth["Smooth"]
            sharpness["Sharpness"]
        end
        
        subgraph "Identity Operations"
            identity["Identity"]
        end
    end
```

Sources: [imagenet/augment/augment_ops.py:26-420](), [imagenet/augment/ct_augment.py:21-41](), [imagenet/augment/rand_augment.py:23-27]()

### 3.1. Operation Types and Implementations

The available operations can be categorized into several types:

1. **Color Transformations**:
   - `AutoContrast` - Maximizes image contrast
   - `Brightness` - Adjusts image brightness
   - `Color` - Adjusts color saturation
   - `Contrast` - Adjusts image contrast
   - `Equalize` - Equalizes the image histogram
   - `Invert` - Inverts pixel values
   - `Posterize` - Reduces color bits
   - `Solarize` - Inverts pixels above threshold
   - `SolarizeAdd` - Adds value to pixels below threshold

2. **Geometric Transformations**:
   - `Rotate` - Rotates the image
   - `ShearX/Y` - Applies shear transformation
   - `TranslateX/Y` - Translates the image
   - `Rescale` - Rescales and crops the image

3. **Filter Operations**:
   - `Blur` - Applies blur filter
   - `Smooth` - Applies smoothing filter
   - `Sharpness` - Adjusts image sharpness

4. **Identity Operations**:
   - `Identity` - No transformation (identity)

Sources: [imagenet/augment/augment_ops.py:397-420]()

### 3.2. Level Mapping Functions

Each operation maps the normalized magnitude level (0-1) to operation-specific parameters:

| Operation Type | Level Mapping Function | Parameter Range |
|----------------|------------------------|-----------------|
| Color Enhancers | `_enhance_level_to_arg` | 0.1 to 2.0 |
| Rotation | `_rotate_level_to_arg` | -45° to 45° |
| Shear | `_shear_level_to_arg` | -0.3 to 0.3 |
| Translation | `_translate_level_to_arg` | -100px to 100px |
| Posterize | `_posterize_level_to_arg` | 1 to 8 bits |
| Solarize | `_solarize_level_to_arg` | 0 to 256 threshold |

Sources: [imagenet/augment/ct_augment.py:44-106](), [imagenet/augment/rand_augment.py:39-111]()

## 4. Usage in FixMatch Algorithm

The augmentation strategies play a crucial role in the FixMatch algorithm's semi-supervised learning approach:

```mermaid
flowchart TD
    input["Input Data"] --> labeled["Labeled Data"]
    input --> unlabeled["Unlabeled Data"]
    
    labeled --> weakAug1["Weak Augmentation"]
    unlabeled --> weakAug2["Weak Augmentation"]
    unlabeled --> strongAug["Strong Augmentation\n(RandAugment or CTAugment)"]
    
    weakAug1 --> labeledWeak["Weakly Augmented Labeled Data"]
    weakAug2 --> unlabeledWeak["Weakly Augmented Unlabeled Data"]
    strongAug --> unlabeledStrong["Strongly Augmented Unlabeled Data"]
    
    labeledWeak --> model["FixMatch Model"]
    unlabeledWeak --> pseudoLabels["Generate Pseudo-Labels"]
    pseudoLabels --> thresholding["Confidence Thresholding"]
    
    thresholding --> consistencyLoss["Consistency Regularization Loss"]
    unlabeledStrong --> consistencyLoss
    
    model --> supervisedLoss["Supervised Loss"]
    consistencyLoss --> totalLoss["Total Loss"]
    supervisedLoss --> totalLoss
```

Sources: [imagenet/augment/augment.py:61-90]()

Key aspects of augmentation in FixMatch:

1. **Weak Augmentation:**
   - Applied to labeled data for supervised loss computation
   - Applied to unlabeled data for pseudo-label generation
   - Implemented using simple horizontal flip augmentation

2. **Strong Augmentation:**
   - Applied to unlabeled data for consistency regularization
   - Uses either RandAugment or CTAugment for significant transformations
   - Helps the model learn invariances to various transformations

3. **SSL Augmenter Creation:**
   - The `create_ssl_augmenter()` function in [imagenet/augment/augment.py:61-90]() creates augmenters specifically for semi-supervised learning
   - Returns three components: augmenter state, supervised augmenter, and unsupervised augmenter

## 5. Configuration and Implementation Details

The augmentation strategies can be configured through parameters when creating the augmenters:

### 5.1. RandAugment Configuration

RandAugment can be configured with the following parameters:
- `num_layers` - Number of sequential operations to apply (default: 2)
- `prob_to_apply` - Probability of applying each operation
- `magnitude` - Strength of the augmentation (if None, chosen randomly)
- `num_levels` - Number of discretization levels for magnitude

Sources: [imagenet/augment/rand_augment.py:117-138]()

### 5.2. CTAugment Configuration

CTAugment supports more parameters due to its adaptive nature:
- `num_layers` - Number of sequential operations to apply
- `confidence_threshold` - Threshold for filtering operations
- `decay` - Rate of forgetting for operation effectiveness
- `epsilon` - Small value for numerical stability
- `prob_to_apply` - Probability of applying each operation
- `num_levels` - Number of discretization levels for magnitude

Sources: [imagenet/augment/ct_augment.py:138-166]()

### 5.3 Integration with FixMatch

The augmentation framework integrates with FixMatch through the functions in `augment.py`:

```python
# For supervised learning
augmenter_state, sup_augmenter = create_augmenter(**kwargs)

# For semi-supervised learning
augmenter_state, sup_augmenter, unsup_augmenter = create_ssl_augmenter(**kwargs)
```

These functions create the appropriate augmenters based on the specified type and parameters. For semi-supervised learning, separate augmenters are created for supervised and unsupervised data.

Sources: [imagenet/augment/augment.py:36-60](), [imagenet/augment/augment.py:61-90]()

## 6. Summary

The ImageNet implementation of FixMatch employs a flexible augmentation framework that supports multiple augmentation strategies. These strategies play a critical role in the semi-supervised learning approach:

1. **Weak Augmentation** provides minimal transformations that preserve semantic content.
2. **RandAugment** applies random transformations with configurable strength.
3. **CTAugment** adaptively learns the most effective augmentations based on model feedback.

These augmentation strategies, combined with the rich library of image transformation operations, enable FixMatch to effectively leverage unlabeled data through consistency regularization.

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imagenet/fixmatch.py](imagenet/fixmatch.py)
- [imagenet/supervised.py](imagenet/supervised.py)
- [imagenet/training.py](imagenet/training.py)

</details>



This document explains the training and evaluation process for the ImageNet implementation of FixMatch. It covers how models are trained using both supervised and semi-supervised learning approaches, the training loop mechanics, evaluation metrics, and checkpoint management. For information about data preparation, see [Data Pipeline](#4.1), and for augmentation techniques, see [Augmentation Strategies](#4.2).

## Overview of the Training Framework

The ImageNet implementation uses a flexible training framework that supports both supervised and semi-supervised learning through a common abstract base class. This allows for consistent handling of training loops, evaluation, checkpointing, and metric reporting while allowing specific implementations to define their own training objectives.

```mermaid
flowchart TD
    subgraph "Base Framework"
        exp["Experiment (ABC)"]
        ds["Distribution Strategy"]
        train["train_and_eval()"]
    end
    
    subgraph "Implementations"
        supexp["SupervisedExperiment"]
        fixexp["FixmatchExperiment"]
    end
    
    subgraph "Pipeline Stages"
        createds["create_dataset()"]
        createmodel["create_model()"]
        trainstep["train_step()"]
        teststep["test_step()"]
        checkpoint["Checkpointing"]
        metrics["Metrics Logging"]
    end
    
    exp --> |"inherits"| supexp
    exp --> |"inherits"| fixexp
    
    exp --> createds
    exp --> createmodel
    exp --> trainstep
    exp --> teststep
    
    train --> createds
    train --> createmodel
    train --> trainstep
    train --> teststep
    train --> checkpoint
    train --> metrics
```

Sources: [imagenet/training.py:155-344](), [imagenet/supervised.py:33-162](), [imagenet/fixmatch.py:43-203]()

## Training Pipeline

The training pipeline is managed by the `train_and_eval` method in the `Experiment` base class. This method orchestrates the entire training process, including dataset creation, model initialization, training loops, evaluation, and checkpoint saving.

### Training Loop Mechanics

The training loop iterates through the dataset for a specified number of epochs, running training steps and periodically evaluating the model. Each training iteration processes a batch of data through the model, calculates losses, applies gradients, and updates metrics.

```mermaid
sequenceDiagram
    participant ME as "Main Experiment"
    participant DS as "Dataset"
    participant M as "Model"
    participant Opt as "Optimizer"
    participant Ckpt as "Checkpoint"
    participant Summ as "Summaries"
    
    ME->>DS: Create datasets (train/eval)
    ME->>M: Create model
    ME->>Ckpt: Initialize/load checkpoint
    
    loop For each training step
        ME->>DS: Get next batch
        ME->>M: Forward pass
        ME->>M: Calculate loss
        ME->>Opt: Apply gradients
        ME->>ME: Update metrics
        
        alt Evaluation step
            ME->>DS: Get eval batch
            ME->>M: Evaluate model
            ME->>ME: Calculate eval metrics
            ME->>Summ: Log evaluation metrics
        end
        
        ME->>Ckpt: Save checkpoint
    end
```

Sources: [imagenet/training.py:256-344](), [imagenet/supervised.py:104-144](), [imagenet/fixmatch.py:122-182]()

### Supervised vs. Semi-Supervised Training

The framework supports both supervised learning (`SupervisedExperiment`) and semi-supervised learning (`FixmatchExperiment`), with different training objectives and data handling:

| Aspect | Supervised | FixMatch (Semi-Supervised) |
|--------|------------|----------------------------|
| Data Handling | Uses labeled data only | Uses both labeled and unlabeled data |
| Augmentation | Single augmentation strategy | Weak and strong augmentation strategies |
| Loss Calculation | Cross-entropy loss | Supervised loss + unsupervised consistency loss |
| Batch Composition | Single batch of labeled data | Batch of labeled data + batch of unlabeled data |

Sources: [imagenet/supervised.py:107-126](), [imagenet/fixmatch.py:126-159]()

## Training Implementation Details

### Supervised Training

The supervised training implementation is straightforward, processing batches of labeled data through the model and calculating cross-entropy loss:

```mermaid
flowchart TD
    input["Labeled Data"] --> augment["Augmentation"]
    augment --> model["Model Forward Pass"]
    model --> loss["Cross-Entropy Loss"]
    loss --> grad["Gradient Calculation"]
    grad --> update["Parameter Updates"]
    update --> ema["EMA Update (Optional)"]
```

Sources: [imagenet/supervised.py:104-142]()

### FixMatch Training

The FixMatch training process is more complex, involving both labeled and unlabeled data with different augmentation strategies:

```mermaid
flowchart TD
    label["Labeled Data"] --> weakaug["Weak Augmentation"]
    unlabel["Unlabeled Data"] --> weakunlab["Weak Augmentation"]
    unlabel --> strongunlab["Strong Augmentation"]
    
    weakaug --> concat["Concatenated Images"]
    weakunlab --> concat
    strongunlab --> concat
    
    concat --> model["Model Forward Pass"]
    
    model --> split["Split Predictions"]
    
    split --> suploss["Supervised Loss (XE)"]
    split --> pseudo["Generate Pseudo-Labels"]
    
    pseudo --> thresh["Confidence Thresholding"]
    thresh --> unsuploss["Unsupervised Loss"]
    
    suploss --> totalloss["Total Loss"]
    unsuploss --> totalloss
    
    totalloss --> update["Parameter Updates"]
    update --> ema["EMA Update (Optional)"]
```

The key aspects of FixMatch training include:
1. Processing labeled data with weak augmentation
2. Processing unlabeled data with both weak and strong augmentation
3. Generating pseudo-labels from weakly augmented unlabeled data
4. Applying a confidence threshold to filter pseudo-labels
5. Calculating unsupervised loss between pseudo-labels and strongly augmented predictions
6. Combining supervised and unsupervised losses with a weighting factor

Sources: [imagenet/fixmatch.py:122-182]()

## Model Creation and Configuration

Both training implementations use the same model creation process, instantiating a ResNet50 model and optionally creating an EMA version:

```mermaid
flowchart LR
    config["Hyperparameters"] --> model["ResNet50 Model"]
    config --> |"if use_ema=True"| emamodel["EMA Model"]
    config --> optimizer["SGD Optimizer"]
    config --> lr["Learning Rate Schedule"]
```

Key configuration options include:
- BFloat16 precision for faster training
- Weight decay for regularization
- Learning rate scheduling with warmup and decay
- EMA model tracking for improved evaluation performance

Sources: [imagenet/supervised.py:59-101](), [imagenet/fixmatch.py:71-118]()

## Evaluation Process

Evaluation is performed periodically during training using the `test_step` method. The evaluation process:

1. Runs the model on the evaluation dataset
2. Calculates loss, top-1 accuracy, and top-5 accuracy
3. If EMA is enabled, also calculates EMA model metrics
4. Logs metrics for visualization

```mermaid
flowchart TD
    evaldata["Evaluation Dataset"] --> model["Forward Pass"]
    model --> metrics["Calculate Metrics"]
    
    metrics --> loss["Loss"]
    metrics --> top1["Top-1 Accuracy"]
    metrics --> top5["Top-5 Accuracy"]
    
    evaldata --> |"if use_ema=True"| emamodel["EMA Model Forward Pass"]
    emamodel --> emametrics["Calculate EMA Metrics"]
    
    emametrics --> ematop1["EMA Top-1 Accuracy"]
    emametrics --> ematop5["EMA Top-5 Accuracy"]
    
    loss --> log["Log Metrics"]
    top1 --> log
    top5 --> log
    ematop1 --> log
    ematop5 --> log
```

Sources: [imagenet/training.py:214-236]()

## Checkpointing and Metric Tracking

The framework includes robust checkpointing and metric tracking:

1. Checkpoints are saved periodically during training
2. Training can be resumed from the latest checkpoint
3. Metrics are logged using TensorFlow summary writers
4. Both training and evaluation metrics are tracked

```mermaid
flowchart LR
    subgraph "Checkpointed Data"
        model["Model Weights"]
        optimizer["Optimizer State"]
        ema["EMA Model (Optional)"]
        augmenter["Augmenter State (Optional)"]
    end
    
    subgraph "Tracked Metrics"
        trainloss["Training Loss"]
        trainacc["Training Accuracy"]
        evaloss["Evaluation Loss"]
        evalacc["Evaluation Accuracy"]
        evaltop5["Top-5 Accuracy"]
        emaacc["EMA Accuracy"]
        ematop5["EMA Top-5 Accuracy"]
    end
    
    checkpoint["Checkpoint Manager"] --> model
    checkpoint --> optimizer
    checkpoint --> ema
    checkpoint --> augmenter
    
    metrics["Summary Writer"] --> trainloss
    metrics --> trainacc
    metrics --> evaloss
    metrics --> evalacc
    metrics --> evaltop5
    metrics --> emaacc
    metrics --> ematop5
```

Sources: [imagenet/training.py:191-255](), [imagenet/supervised.py:146-158](), [imagenet/fixmatch.py:184-199]()

## Hyperparameter Configuration

Training and evaluation have numerous configurable hyperparameters that can be specified via command-line flags. Key hyperparameters include:

| Category | Parameter | Description | Default |
|----------|-----------|-------------|---------|
| Training | num_epochs | Number of training epochs | 300 |
| Training | per_worker_batch_size | Batch size per worker | 128 |
| Optimization | learning_rate.base_lr | Base learning rate | 0.1 |
| Optimization | learning_rate.warmup_epochs | Epochs for learning rate warmup | 5 |
| Optimization | learning_rate.decay_rate | Rate for learning rate decay | 0.1 |
| Optimization | learning_rate.decay_epochs | Epochs between learning rate decay | 50 |
| Optimization | weight_decay | Weight decay coefficient | 0.0003 |
| FixMatch | fixmatch.wu | Weight for unsupervised loss | 10.0 |
| FixMatch | fixmatch.confidence | Confidence threshold for pseudo-labels | 0.7 |
| FixMatch | uratio | Ratio of unsupervised to supervised batch size | 5 |
| Model | use_ema | Whether to use EMA model | True |
| Model | ema_decay | Decay rate for EMA model | 0.999 |

Sources: [imagenet/training.py:58-89](), [imagenet/fixmatch.py:34-40]()

## Running Training and Evaluation

Training and evaluation are initiated by creating an experiment object and calling the `train_and_eval` method. The entry point for supervised and FixMatch training are in their respective main functions:

```
supervised.py main() → SupervisedExperiment → train_and_eval()
fixmatch.py main() → FixmatchExperiment → train_and_eval()
```

Command-line flags control key aspects of training:
- `--tpu`: Name of TPU to use (if any)
- `--model_dir`: Directory for checkpoints and summaries
- `--per_worker_batch_size`: Batch size per worker
- `--dataset`: Name of the dataset
- `--hparams`: JSON string with hyperparameter overrides

Sources: [imagenet/training.py:30-50](), [imagenet/supervised.py:165-169](), [imagenet/fixmatch.py:206-210]()