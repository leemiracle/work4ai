<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/simclr · page 1 SimCLR Overview · fetched 2026-11-24 -->

# SimCLR Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



## Purpose and Scope

This document introduces the Simple Framework for Contrastive Learning of Visual Representations (SimCLR) implementation in this repository. It covers the high-level architecture, core components, code organization, and key functionality. This page serves as an entry point for understanding how the entire codebase works together. For installation instructions, see [Installation and Requirements](#1.1), and for details about available pre-trained models, see [Pre-trained Models](#1.2).

## What is SimCLR?

SimCLR is a self-supervised learning framework for visual representations that learns by maximizing agreement between differently augmented views of the same image via a contrastive loss function. The repository implements both SimCLRv1 and SimCLRv2, with support for both TensorFlow 1.x and TensorFlow 2.x.

The key components of the framework are:
- A data augmentation pipeline that transforms images to create multiple views
- A base encoder network (ResNet variants) that extracts representations
- A projection head that maps representations to a space where contrastive loss is applied
- A contrastive loss function (NT-Xent) for self-supervised learning

## High-Level Architecture

### SimCLR Framework Diagram

```mermaid
flowchart TD
    subgraph "SimCLR Framework"
        Input["Input Images"] --> Aug["Data Augmentation Module"]
        Aug --> TwoViews["Two Augmented Views\nx_i, x_j"]
        TwoViews --> Encoder["Base Encoder (ResNet)\nf(·)"]
        Encoder --> Repr["Representations\nh_i, h_j"]
        Repr --> Proj["Projection Head\ng(·)"]
        Proj --> Latent["Latent Vectors\nz_i, z_j"]
        Latent --> Loss["Contrastive Loss\nNT-Xent"]
    end
```

Sources: [README.md:1-12](), [README.md:63-107]()

The SimCLR training process works as follows:
1. Each input image undergoes two separate random augmentations (implemented in [data_util.py]())
2. The augmented pairs pass through the base encoder (ResNet) to extract representation vectors
3. The projection head maps these vectors to a latent space for contrastive learning
4. The NT-Xent loss function brings the same image's augmentations closer while pushing different images apart

## Repository Structure

### Core Components Organization

```mermaid
flowchart TD
    subgraph "Core SimCLR Implementation"
        run["run.py\nMain entry point"]
        model["model.py\nSimCLR model definition"]
        data["data.py\nDataset loading"]
        data_util["data_util.py\nAugmentation pipeline"]
        objective["objective.py\nContrastive loss"]
        resnet["resnet.py\nBase encoder network"]
        lars["lars_optimizer.py\nLARS optimizer"]
    end
    
    subgraph "TensorFlow 2 Implementation"
        tf2_run["tf2/run.py\nTF2 entry point"]
        tf2_model["tf2/model.py\nKeras model definition"]
        tf2_data["tf2/data.py\nTF2 dataset API usage"]
        tf2_data_util["tf2/data_util.py\nTF2 augmentations"]
        tf2_objective["tf2/objective.py\nTF2 loss functions"]
        tf2_metrics["tf2/metrics.py\nTraining metrics"]
        tf2_lars["tf2/lars_optimizer.py\nTF2 LARS implementation"]
    end
    
    run --> model
    run --> data
    model --> objective
    model --> resnet
    data --> data_util
    run --> lars
    
    tf2_run --> tf2_model
    tf2_run --> tf2_data
    tf2_model --> tf2_objective
    tf2_model --> tf2_metrics
    tf2_data --> tf2_data_util
    tf2_run --> tf2_lars
```

Sources: [README.md](), [tf2/README.md]()

The repository contains two parallel implementations of SimCLR:
1. **TensorFlow 1.x implementation** (root directory):
   - Uses tf.Estimator for model training
   - Designed for TPU training with TPUEstimator
   - Graph-based execution

2. **TensorFlow 2.x implementation** (tf2/ directory):
   - Uses tf.keras models and custom training loops
   - Leverages eager execution and tf.distribute API
   - More modern interface with the same core functionality

## Data Pipeline

### Data Processing and Augmentation Pipeline

```mermaid
flowchart TD
    subgraph "Data Loading"
        TFDS["TensorFlow Datasets API"]
        ImageNet["ImageNet Dataset"]
        CIFAR["CIFAR-10 Dataset"]
        Subsets["ImageNet Subsets\n1% and 10%"]
        
        TFDS --> ImageNet & CIFAR
        ImageNet --> Subsets
    end
    
    subgraph "Data Processing"
        BuildInputFn["build_input_fn\nData loading function"]
        Preprocess["preprocess_image\nMain augmentation function"]
        RandomCrop["random_crop_with_resize\nSpatial augmentation"]
        ColorJitter["random_color_jitter\nColor distortion"]
        RandomBlur["random_blur\nGaussian blur"]
        
        BuildInputFn --> Preprocess
        Preprocess --> RandomCrop & ColorJitter & RandomBlur
    end
    
    subgraph "Training Modes"
        PretrainMode["Pretrain Mode"]
        FinetuneMode["Finetune Mode"]
        
        PretrainMode --> TwoViews["Two Views per Image"]
        FinetuneMode --> SingleView["Single View per Image"]
        
        TwoViews --> ContrastiveLoss["NT-Xent Loss"]
        SingleView --> SupervisedLoss["Cross Entropy Loss"]
    end
    
    BuildInputFn --> PretrainMode & FinetuneMode
```

Sources: [data.py](), [data_util.py](), [tf2/data.py](), [tf2/data_util.py]()

The data pipeline defined in [data.py]() and [data_util.py]() implements:

1. **Dataset Loading**:
   - Uses TensorFlow Datasets (TFDS) for loading ImageNet, CIFAR-10
   - Supports custom ImageNet subsets (1% and 10% of labels) for semi-supervised experiments

2. **Augmentation Pipeline**:
   - `random_crop_with_resize`: Crops a random portion and resizes to target size
   - `random_color_jitter`: Randomly changes brightness, contrast, saturation, and hue
   - `random_blur`: Applies Gaussian blur with random sigma

3. **Mode-specific Processing**:
   - Pretraining: Generates two augmented views of each image for contrastive learning
   - Fine-tuning: Uses a single view with class labels for supervised learning

## Model Architecture

### SimCLR Model Components

```mermaid
flowchart TD
    subgraph "Model Architecture"
        Input["Input Images"]
        ResNet["ResNet Backbone\nf(·)"]
        ProjHead["Projection Head\ng(·)"]
        SupHead["Supervised Head\n(Fine-tuning)"]
        
        Input --> ResNet
        ResNet --> ProjHead
        ResNet --> SupHead
        
        ProjHead --> ContrastiveLoss["NT-Xent Loss\n(Pretraining)"]
        SupHead --> SupervisedLoss["Cross-Entropy Loss\n(Fine-tuning)"]
    end
    
    subgraph "ResNet Variants"
        ResNet50["ResNet-50"]
        ResNet101["ResNet-101"]
        ResNet152["ResNet-152"]
        WidthMult["Width Multiplier\n(1x, 2x, 3x, 4x)"]
        SK["Selective Kernel\n(True/False)"]
        
        ResNet50 & ResNet101 & ResNet152 --- WidthMult
        ResNet50 & ResNet101 & ResNet152 --- SK
    end
    
    subgraph "Projection Head Options"
        None["None\n(Identity mapping)"]
        Linear["Linear\n(Single layer)"]
        NonLinear["NonLinear\n(Multi-layer MLP)"]
    end
    
    ResNet --- ResNet50 & ResNet101 & ResNet152
    ProjHead --- None & Linear & NonLinear
```

Sources: [model.py](), [resnet.py](), [objective.py](), [tf2/model.py]()

The SimCLR model defined in [model.py]() and [tf2/model.py]() consists of:

1. **Base Encoder**:
   - ResNet variants (50, 101, 152 layers)
   - Configurable width multiplier (1x, 2x, 3x, 4x)
   - Optional Selective Kernel (SK) features

2. **Projection Head**:
   - Maps representations to space where contrastive loss is applied
   - Configurable architecture:
     - `None`: Identity mapping
     - `Linear`: Single linear layer
     - `NonLinear`: Multi-layer perceptron (MLP)

3. **Supervised Head**:
   - Linear classifier used for fine-tuning
   - Connected to the frozen or fine-tuned base encoder

## Training Modes

### Training Pipeline

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        RunPy["run.py/tf2/run.py\nMain training script"]
        
        subgraph "Model Construction"
            BuildModel["build_model_fn\nBuild SimCLR model"]
            BuildData["build_input_fn\nBuild data pipeline"]
            GetOptimizer["get_optimizer\nGet LARS/SGD/Adam"]
        end
        
        subgraph "Training Modes"
            Pretrain["Pretrain Mode\nSelf-supervised learning"]
            Finetune["Finetune Mode\nSupervised learning"]
            
            Pretrain --> ContrastiveLoss["NT-Xent loss\nIn objective.py"]
            Finetune --> SupervisedLoss["Cross-entropy loss"]
        end
        
        RunPy --> BuildModel & BuildData & GetOptimizer
        BuildModel --> Pretrain & Finetune
    end
```

Sources: [run.py](), [tf2/run.py](), [model.py](), [tf2/model.py]()

The repository supports two main training modes:

1. **Pretraining Mode** (`train_mode=pretrain`):
   - Self-supervised learning using contrastive loss
   - Trains the base encoder and projection head
   - Uses augmentation to generate two views of each image
   - NT-Xent loss defined in [objective.py]()
   - LARS optimizer typically used for large batch training

2. **Fine-tuning Mode** (`train_mode=finetune`):
   - Supervised learning using class labels
   - Options for linear evaluation or full fine-tuning:
     - `fine_tune_after_block=4`: Linear evaluation (freezes base network)
     - `fine_tune_after_block=-1`: Full fine-tuning (updates all weights)
   - Cross-entropy loss for classification

## Pre-trained Models

The repository provides a wide range of pre-trained models for both SimCLRv1 and SimCLRv2:

### SimCLRv1 Models

| Model | Parameters | ImageNet Top-1 |
|-------|------------|----------------|
| ResNet50 (1x) | 24M | 69.1% |
| ResNet50 (2x) | 94M | 74.2% |
| ResNet50 (4x) | 375M | 76.6% |

### SimCLRv2 Models

| Depth | Width | SK | Parameters | Linear Eval | Fine-tuned (1%) | Fine-tuned (10%) | Fine-tuned (100%) |
|-------|-------|------|------------|------------|-----------------|------------------|-------------------|
| 50 | 1X | False | 24M | 71.7% | 57.9% | 68.4% | 76.3% |
| 50 | 1X | True | 35M | 74.6% | 64.5% | 72.1% | 78.7% |
| 152 | 3X | True | 795M | 79.8% | 74.9% | 80.1% | 83.1% |

Sources: [README.md:14-44](), [tf2/README.md:14-42]()

## TensorFlow 1.x vs 2.x Implementation

The repository contains parallel implementations for TensorFlow 1.x and 2.x with the same core functionality:

| Feature | TF1 Implementation | TF2 Implementation |
|---------|-------------------|-------------------|
| Directory | Root directory | `tf2/` folder |
| Model API | tf.Estimator-based | tf.keras.Model |
| Training | Custom model_fn | GradientTape-based loop |
| Distribution | TPUEstimator | tf.distribute.Strategy |
| Execution | Graph mode | Eager execution |
| Requirements | tensorflow==1.15.4 | tensorflow>=2.0.0 |

Sources: [requirements.txt](), [tf2/requirements.txt](), [README.md](), [tf2/README.md]()

## Conclusion

SimCLR provides a powerful yet simple framework for self-supervised visual representation learning. The repository offers comprehensive implementations in both TensorFlow 1.x and 2.x, supporting various model architectures, training modes, and datasets. The pre-trained models can be used for a wide range of downstream tasks, from linear evaluation to fine-tuning with limited labeled data.

---

