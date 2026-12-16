# Page: SimCLR Overview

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

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This document provides detailed instructions for setting up the SimCLR environment, including installing dependencies and configuring hardware for both TensorFlow 1.x and TensorFlow 2.x implementations. For information about using pre-trained models, see [Pre-trained Models](#1.2).

## Overview

SimCLR has two implementations:
1. The original TensorFlow 1.x implementation
2. A TensorFlow 2.x implementation using `tf.keras` and `tf.data`

Both implementations have specific requirements and setup processes, which are detailed in this document.

## Hardware Requirements

SimCLR was designed and optimized for training with TPUs. However, it can also run on GPU and CPU hardware with some limitations.

```mermaid
flowchart TD
    subgraph "Hardware Options"
        TPU["TPUs (Recommended)"]
        GPU["Single GPU"]
        CPU["CPU (Limited Performance)"]
    end
    
    subgraph "Hardware Compatibility"
        TPU --> TPUStrategy["tf.distribute.TPUStrategy"]
        GPU --> SingleGPU["Single GPU Mode"]
        GPU -.- MultiGPU["Multi-GPU (Not Supported)"]
        CPU --> CPUTraining["CPU Training (Slow)"]
        
        TPUStrategy --> CloudTPU["Google Cloud TPU"]
        SingleGPU --> LocalGPU["Local GPU Training"]
    end
    
    class MultiGPU secondaryOption;
    
    %% Connectivity indicators
    TPUTraining["TPU Training:\n- Fast pretraining\n- Distributed training"]
    GPUTraining["GPU Training:\n- Single GPU only\n- Good for fine-tuning"]
    
    TPUStrategy --> TPUTraining
    SingleGPU --> GPUTraining
```

Sources: [README.md:62-68](), [tf2/README.md:45-49]()

### Hardware Limitations

- **TPUs**: Recommended for pretraining due to computational requirements
- **GPUs**: 
  - Only supports single GPU mode
  - Multi-GPU training is not supported due to:
    - Global BatchNorm implementation
    - Contrastive loss computation across cores
- **CPU**: Supported but not recommended for training due to performance limitations

Sources: [README.md:66-67]()

## Software Dependencies

### TensorFlow 1.x Implementation

```mermaid
flowchart TD
    subgraph "TF1 Dependencies"
        TF1Core["tensorflow==1.15.4"]
        TFDS["tensorflow-datasets==3.1.0"]
        TFHub["tensorflow-hub==0.8.0"]
        AbslPy["absl-py"]
    end
    
    subgraph "TF1 File Structure"
        RunPy["run.py"]
        ModelPy["model.py"]
        DataPy["data.py"]
        ResnetPy["resnet.py"]
        LarsOpt["lars_optimizer.py"]
    end
    
    TF1Core --> RunPy
    TF1Core --> ModelPy
    TFDS --> DataPy
    TF1Core --> ResnetPy
    TF1Core --> LarsOpt
```

Sources: [requirements.txt:1-4]()

### TensorFlow 2.x Implementation

```mermaid
flowchart TD
    subgraph "TF2 Dependencies"
        TF2Core["tensorflow (2.x)"]
        TFDS2["tensorflow-datasets"]
    end
    
    subgraph "TF2 File Structure"
        TF2RunPy["tf2/run.py"]
        TF2ModelPy["tf2/model.py"]
        TF2DataPy["tf2/data.py"]
        TF2LarsOpt["tf2/lars_optimizer.py"]
        TF2Metrics["tf2/metrics.py"]
    end
    
    TF2Core --> TF2RunPy
    TF2Core --> TF2ModelPy
    TFDS2 --> TF2DataPy
    TF2Core --> TF2LarsOpt
    TF2Core --> TF2Metrics
```

Sources: [tf2/requirements.txt:1-2]()

## Installation Steps

### 1. Clone the repository

```bash
git clone https://github.com/google-research/simclr.git
cd simclr
```

### 2. Install dependencies

For TensorFlow 1.x implementation:

```bash
pip install -r requirements.txt
```

For TensorFlow 2.x implementation:

```bash
pip install -r tf2/requirements.txt
```

Sources: [README.md:71-72](), [tf2/requirements.txt:1-2]()

### 3. Cloud TPU Setup (Optional but Recommended)

For training on Cloud TPUs, you'll need to:

1. Follow the [Google Cloud TPU tutorial](https://cloud.google.com/tpu/docs/tutorials/mnist) for basic setup.
2. Create a virtual machine with Cloud TPUs.
3. Pre-download the ImageNet data for [tensorflow_datasets](https://www.tensorflow.org/datasets/catalog/imagenet2012).
4. Set up environment variables:

```bash
TPU_NAME=<tpu-name>
STORAGE_BUCKET=gs://<storage-bucket>
DATA_DIR=$STORAGE_BUCKET/<path-to-tensorflow-dataset>
MODEL_DIR=$STORAGE_BUCKET/<path-to-store-checkpoints>
```

Sources: [README.md:88-96](), [tf2/README.md:70-78]()

## Training Environment Comparison

| Feature | TensorFlow 1.x | TensorFlow 2.x |
|---------|---------------|---------------|
| Training API | tf.Estimator | Custom training loop with tf.GradientTape |
| Distribution Strategy | TPUEstimator | tf.distribute.Strategy |
| Model Definition | model.py | tf2/model.py using tf.keras |
| Data Pipeline | data.py | tf2/data.py using tf.data |
| Hardware Support | TPU, Single GPU, CPU | TPU, Multiple GPUs, CPU |
| Multi-GPU Support | No | Yes (via tf.distribute.MirroredStrategy) |

Sources: [README.md:62-68](), [tf2/README.md:2-3](), [tf2/README.md:45-49]()

## Verifying Installation

You can verify your installation by running a simple training job on CIFAR-10 using a single GPU:

For TensorFlow 1.x:
```bash
python run.py --train_mode=pretrain \
  --train_batch_size=512 --train_epochs=1 \
  --learning_rate=1.0 --weight_decay=1e-4 --temperature=0.5 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --use_blur=False --color_jitter_strength=0.5 \
  --model_dir=/tmp/simclr_test --use_tpu=False
```

For TensorFlow 2.x:
```bash
python tf2/run.py --train_mode=pretrain \
  --train_batch_size=512 --train_epochs=1 \
  --learning_rate=1.0 --weight_decay=1e-4 --temperature=0.5 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --use_blur=False --color_jitter_strength=0.5 \
  --model_dir=/tmp/simclr_test --use_tpu=False
```

Sources: [README.md:76-85](), [tf2/README.md:58-67]()

## Common Issues and Troubleshooting

### Batch Size Considerations

SimCLR was originally tuned for large batch sizes (4096), which requires TPUs or multiple GPUs. Using smaller batch sizes may lead to suboptimal results unless hyperparameters are adjusted. Key hyperparameters to tune when using smaller batch sizes:

- Learning rate
- Temperature
- Projection head depth

Sources: [README.md:195-196]()

### Weight Scale Differences Between Versions

SimCLRv1 and SimCLRv2 use different weight decay values during pretraining, resulting in significantly different weight norm scales:

- SimCLRv1 ResNet-50 convolutional weights are approximately 16.8 times larger than SimCLRv2
- When fine-tuning, this requires different hyperparameters (especially learning rate and weight decay) depending on which version you use

Source: [README.md:198-199]()

## System Compatibility Diagram

```mermaid
flowchart TD
    subgraph "SimCLR Codebase"
        TF1["TensorFlow 1.x Implementation"]
        TF2["TensorFlow 2.x Implementation"]
    end
    
    subgraph "Hardware Configurations"
        TPU["Cloud TPUs"]
        SingleGPU["Single GPU"]
        CPU["CPU Only"]
        MultiGPU["Multiple GPUs"]
    end
    
    subgraph "Training Modes"
        Pretrain["Pretraining Mode"]
        Finetune["Fine-tuning Mode"]
    end
    
    TF1 --> TPU
    TF1 --> SingleGPU
    TF1 --> CPU
    
    TF2 --> TPU
    TF2 --> SingleGPU
    TF2 --> CPU
    TF2 --> MultiGPU
    
    TPU --> Pretrain
    TPU --> Finetune
    SingleGPU --> Finetune
    SingleGPU -.-> Pretrain
    MultiGPU --> Finetune
    MultiGPU -.-> Pretrain
    CPU -.-> Finetune
    
    classDef recommended fill:#fff,stroke:#333,stroke-width:2px;
    classDef notRecommended fill:#fff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5;
    
    class TPU,TF2 recommended;
    class CPU notRecommended;
```

Sources: [README.md:62-68](), [tf2/README.md:45-49]()

## Next Steps

After installation, you can:

1. Start pretraining a model (see [Training Pipeline](#4))
2. Fine-tune a pretrained model (see [Fine-tuning](#4.2))
3. Use the provided pretrained models (see [Pre-trained Models](#1.2))

For working with pretrained models, you may want to examine the colab notebooks in the `colabs/` directory, which provide examples of how to use the pretrained models for inference and fine-tuning.

Sources: [README.md:14-58](), [tf2/README.md:14-42]()

---

# Page: Pre-trained Models

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This page documents the available pre-trained models in the SimCLR repository, including both SimCLRv1 and SimCLRv2 models. It provides details on model architectures, configurations, performance metrics, and instructions for using these models. For information about training your own SimCLR models, see [Training Pipeline](#4).

## Model Architecture Overview

SimCLR provides models with different architectures based on ResNet backbones with varying depths, widths, and optional Selective Kernel (SK) enhancements. Understanding this architecture is essential for selecting the appropriate pre-trained model.

```mermaid
flowchart TD
    subgraph "SimCLR Model Architecture"
        Input["Input Images"]
        ResNetBackbone["ResNet Backbone"]
        ProjHead["Projection Head"]
        SupHead["Supervised Head\n(Linear Classifier)"]
        
        Input --> ResNetBackbone
        ResNetBackbone --> ProjHead
        ResNetBackbone --> SupHead
    end
    
    subgraph "Backbone Configurations"
        ResNet50["ResNet-50"]
        ResNet101["ResNet-101"]
        ResNet152["ResNet-152"]
        WidthMult["Width Multiplier\n1x, 2x, 3x, 4x"]
        SK["Selective Kernel (SK)\nYes/No"]
        
        ResNetBackbone --- ResNet50 & ResNet101 & ResNet152
        ResNet50 & ResNet101 & ResNet152 --- WidthMult
        ResNet50 & ResNet101 & ResNet152 --- SK
    end
    
    subgraph "Model Types"
        Pretrained["Pretrained Models\n(with projection head)"]
        LinearEval["Linear Evaluation Models"]
        FineTuned["Fine-tuned Models\n(1%, 10%, 100% labels)"]
        Supervised["Fully Supervised Models"]
        Distilled["Distilled Models"]
    end
```

Sources: [README.md:14-58](), [tf2/README.md:14-42](), [resnet.py]()

## SimCLRv2 Pre-trained Models

SimCLRv2 provides a comprehensive set of models covering different architecture configurations and training approaches. These models demonstrate the scaling properties of self-supervised learning.

### Available Model Configurations

The table below lists all 13 model configurations for SimCLRv2 with their performance metrics on ImageNet:

| Depth | Width | SK    | Param (M) | F-T (1%) | F-T(10%) | F-T(100%) | Linear eval | Supervised |
|-------|-------|-------|-----------|----------|----------|-----------|-------------|------------|
| 50    | 1X    | False | 24        | 57.9     | 68.4     | 76.3      | 71.7        | 76.6       |
| 50    | 1X    | True  | 35        | 64.5     | 72.1     | 78.7      | 74.6        | 78.5       |
| 50    | 2X    | False | 94        | 66.3     | 73.9     | 79.1      | 75.6        | 77.8       |
| 50    | 2X    | True  | 140       | 70.6     | 77.0     | 81.3      | 77.7        | 79.3       |
| 101   | 1X    | False | 43        | 62.1     | 71.4     | 78.2      | 73.6        | 78.0       |
| 101   | 1X    | True  | 65        | 68.3     | 75.1     | 80.6      | 76.3        | 79.6       |
| 101   | 2X    | False | 170       | 69.1     | 75.8     | 80.7      | 77.0        | 78.9       |
| 101   | 2X    | True  | 257       | 73.2     | 78.8     | 82.4      | 79.0        | 80.1       |
| 152   | 1X    | False | 58        | 64.0     | 73.0     | 79.3      | 74.5        | 78.3       |
| 152   | 1X    | True  | 89        | 70.0     | 76.5     | 81.3      | 77.2        | 79.9       |
| 152   | 2X    | False | 233       | 70.2     | 76.6     | 81.1      | 77.4        | 79.1       |
| 152   | 2X    | True  | 354       | 74.2     | 79.4     | 82.9      | 79.4        | 80.4       |
| 152   | 3X    | True  | 795       | 74.9     | 80.1     | 83.1      | 79.8        | 80.5       |

Sources: [README.md:17-33]()

### SimCLRv2 Checkpoint Storage Locations

SimCLRv2 checkpoints are stored in Google Cloud Storage buckets, organized by training method:

```mermaid
flowchart LR
    subgraph "SimCLRv2 Checkpoint Types"
        direction TB
        
        SimCLRv2["SimCLRv2 Checkpoints"]
        
        SimCLRv2 --> Pretrained["Pretrained Models\n(with linear eval head)"]
        SimCLRv2 --> FT1["Fine-tuned 1% Labels"]
        SimCLRv2 --> FT10["Fine-tuned 10% Labels"]
        SimCLRv2 --> FT100["Fine-tuned 100% Labels"]
        SimCLRv2 --> Sup["Supervised Models"]
        SimCLRv2 --> Dist1["Distilled 1% Labels"]
        SimCLRv2 --> Dist10["Distilled 10% Labels"]
        
        Pretrained -.- PretrainedPath["gs://simclr-checkpoints/simclrv2/pretrained"]
        FT1 -.- FT1Path["gs://simclr-checkpoints/simclrv2/finetuned_1pct"]
        FT10 -.- FT10Path["gs://simclr-checkpoints/simclrv2/finetuned_10pct"]
        FT100 -.- FT100Path["gs://simclr-checkpoints/simclrv2/finetuned_100pct"]
        Sup -.- SupPath["gs://simclr-checkpoints/simclrv2/supervised"]
        Dist1 -.- Dist1Path["gs://simclr-checkpoints/simclrv2/distill_1pct"]
        Dist10 -.- Dist10Path["gs://simclr-checkpoints/simclrv2/distill_10pct"]
    end
```

Sources: [README.md:35-44]()

## SimCLRv1 Pre-trained Models

SimCLRv1 provides pre-trained ResNet-50 models with different width multipliers:

| Model | ImageNet Top-1 Accuracy |
|-------|-------------------------|
| ResNet50 (1x) | 69.1 |
| ResNet50 (2x) | 74.2 |
| ResNet50 (4x) | 76.6 |

These models are available at:
- `gs://simclr-gcs/checkpoints/ResNet50_1x.zip`
- `gs://simclr-gcs/checkpoints/ResNet50_2x.zip`
- `gs://simclr-gcs/checkpoints/ResNet50_4x.zip`

Additional SimCLRv1 checkpoints are available at: `gs://simclr-checkpoints/simclrv1`

**Note:** SimCLRv1 checkpoints do not include the projection head, only the base network with a linear classifier.

Sources: [README.md:48-58]()

## TensorFlow 2 Compatible Models

The repository provides TensorFlow 2.x compatible versions of all SimCLR models in the SavedModel format.

```mermaid
flowchart TD
    subgraph "TensorFlow 1 vs TensorFlow 2 Models"
        TF1Models["TensorFlow 1.x Models"]
        TF2Models["TensorFlow 2.x SavedModels"]
        
        TF1Models --> Conversion["Format Conversion"]
        Conversion --> TF2Models
        
        TF1Models --- TF1Format["TF Hub Module Format\nEstimator-based APIs"]
        TF2Models --- TF2Format["SavedModel Format\nKeras-compatible"]
        
        TF1Format --- TF1Signatures["Signatures:\n- default\n- logits_sup\n- intermediate layers"]
        TF2Format --- TF2Signatures["Signatures:\n- __call__\n- final_avg_pool\n- serving_default"]
    end
```

Sources: [tf2/README.md:14-42]()

### TensorFlow 2 Checkpoint Storage Locations

TF2 SavedModel versions are stored in dedicated Google Cloud Storage buckets:

- SimCLRv2:
  - Pretrained: `gs://simclr-checkpoints-tf2/simclrv2/pretrained`
  - Fine-tuned (1%): `gs://simclr-checkpoints-tf2/simclrv2/finetuned_1pct`
  - Fine-tuned (10%): `gs://simclr-checkpoints-tf2/simclrv2/finetuned_10pct`
  - Fine-tuned (100%): `gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct`
  - Supervised: `gs://simclr-checkpoints-tf2/simclrv2/supervised`
  - Distilled (1%): `gs://simclr-checkpoints-tf2/simclrv2/distill_1pct`
  - Distilled (10%): `gs://simclr-checkpoints-tf2/simclrv2/distill_10pct`

- SimCLRv1:
  - ResNet50 (1x): `gs://simclr-checkpoints-tf2/simclrv1/pretrain/1x`
  - ResNet50 (2x): `gs://simclr-checkpoints-tf2/simclrv1/pretrain/2x`
  - ResNet50 (4x): `gs://simclr-checkpoints-tf2/simclrv1/pretrain/4x`

Sources: [tf2/README.md:19-40]()

## Using Pre-trained Models

This section demonstrates how to load and use the SimCLR pre-trained models for inference and fine-tuning.

### TensorFlow 1.x Models

The TF1 models can be accessed via TensorFlow Hub:

```python
import tensorflow as tf
import tensorflow_hub as hub

# Load a pre-trained SimCLR model
hub_path = "<hub-path>"  # Path to TF Hub module
model = hub.Module(hub_path)

# Use the model for inference (extract features)
features = model(images, signature="default")

# For classification with the linear head
logits = model(images, signature="logits_sup")
```

**Note on model signatures:** The TF Hub modules have several signatures:
- `default`: Feature representation from the base network
- `logits_sup`: Supervised classification logits for ImageNet
- Other signatures for accessing intermediate layers (e.g., `initial_max_pool`, `block_group1`)

Sources: [README.md:60-60]()

### TensorFlow 2.x Models

TF2 models can be loaded using `tf.saved_model.load`:

```python
import tensorflow as tf

# Load a pre-trained SimCLR model
model_path = "gs://simclr-checkpoints-tf2/simclrv2/pretrained/r50_1x_sk0/saved_model/"
saved_model = tf.saved_model.load(model_path)

# Extract features (with the backbone frozen)
outputs = saved_model(images, trainable=False)
features = outputs['final_avg_pool']
```

Sources: [tf2/README.md:94-139]()

### Fine-tuning Example

Here's an example of fine-tuning a linear classifier on top of a pre-trained SimCLR model:

```mermaid
flowchart TD
    subgraph "Fine-tuning Pipeline"
        LoadModel["Load Pre-trained Model\nsaved_model = tf.saved_model.load(path)"]
        FreezeBackbone["Freeze Backbone\n(trainable=False)"]
        AddLinearHead["Add Linear Head\ndense_layer = tf.keras.layers.Dense(num_classes)"]
        TrainLinearHead["Train Linear Head\nwith GradientTape"]
        
        LoadModel --> FreezeBackbone --> AddLinearHead --> TrainLinearHead
    end
```

```python
class Model(tf.keras.Model):
  def __init__(self, path):
    super(Model, self).__init__()
    # Load a pretrained SimCLR model
    self.saved_model = tf.saved_model.load(path)
    # Linear head
    self.dense_layer = tf.keras.layers.Dense(units=num_classes,
        name="head_supervised_new")
    self.optimizer = tf.keras.optimizers.SGD(learning_rate=0.1)

  def call(self, x):
    with tf.GradientTape() as tape:
      # Use `trainable=False` to freeze backbone
      outputs = self.saved_model(x['image'], trainable=False)
      logits_t = self.dense_layer(outputs['final_avg_pool'])
      loss_t = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits(
        labels=tf.one_hot(x['label'], num_classes), logits=logits_t))
      dense_layer_weights = self.dense_layer.trainable_weights
      grads = tape.gradient(loss_t, dense_layer_weights)
      self.optimizer.apply_gradients(zip(grads, dense_layer_weights))
    return loss_t, logits_t
```

Sources: [tf2/README.md:99-125]()

## Model Naming Convention

Pre-trained model checkpoints follow a consistent naming convention based on their architecture:

```
r{depth}_{width}x_sk{0|1}
```

Where:
- `{depth}`: ResNet depth (50, 101, or 152)
- `{width}x`: Width multiplier (1x, 2x, 3x, or 4x)
- `sk{0|1}`: Selective Kernel - 0 for disabled, 1 for enabled

For example:
- `r50_1x_sk0`: ResNet-50 with 1x width and no Selective Kernel
- `r152_3x_sk1`: ResNet-152 with 3x width and Selective Kernel enabled

## Model Selection Guide

When selecting a SimCLR model for your application, consider:

1. **Computational resources**: Larger models (deeper, wider, with SK) perform better but require more computation
2. **Performance requirements**: 
   - For maximum accuracy: Use the largest models (e.g., ResNet-152 with 3x width)
   - For balanced performance: ResNet-50 with SK offers good accuracy with moderate size
3. **Training labels available**:
   - Limited labels: Use fine-tuned models on 1% or 10% labels
   - Full labels: Use models fine-tuned on 100% labels
4. **Feature extraction vs. full fine-tuning**:
   - Feature extraction: Use pretrained models with linear evaluation heads
   - Full fine-tuning: Start with a pretrained model

## Version Differences

Note that SimCLRv1 and SimCLRv2 models have important differences:

1. SimCLRv1:
   - Does not include projection head in checkpoints
   - Only available in ResNet-50 with varying widths

2. SimCLRv2:
   - Includes projection head in checkpoints
   - Available in various ResNet depths, widths, and with/without SK
   - Better performance, especially in semi-supervised settings
   - Introduces distillation/self-training techniques

Sources: [README.md:196-199]()

## Related Resources

For practical examples of using these pre-trained models, see:
- Colab notebook for fine-tuning: `colabs/finetuning.ipynb`
- Colab notebook for inference: `colabs/load_and_inference.ipynb`
- Colab notebooks for intriguing properties: `colabs/intriguing_properties/`

Sources: [README.md:5-5](), [README.md:15-15](), [README.md:46-46]()

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [model_util.py](model_util.py)
- [requirements.txt](requirements.txt)
- [tf2/model.py](tf2/model.py)

</details>



This page details the core architecture of SimCLR models. SimCLR is a self-supervised learning framework that uses contrastive learning to learn visual representations without requiring labeled data. This document focuses on the model architecture components, their configurations, and how they interact during different training phases.

For information about data preprocessing and augmentations, see [Data Pipeline](#3). For details about training procedures, see [Training Pipeline](#4).

## Overview

SimCLR's model architecture consists of three main components:

1. **ResNet Backbone**: The base encoder network that extracts representations from images
2. **Projection Head**: A network that maps representations to the space where contrastive loss is applied 
3. **Supervised Head**: A classification layer used during fine-tuning or evaluation

```mermaid
flowchart TD
    subgraph "SimCLR Model Architecture"
        Input["Input Images"]
        BaseEncoder["Base Encoder (ResNet)"]
        ProjHead["Projection Head"]
        SupHead["Supervised Head"]
        
        Input --> BaseEncoder
        BaseEncoder --> Representations["Image Representations"]
        Representations --> ProjHead --> ProjectedRep["Projected Representations"]
        Representations --> SupHead --> Logits["Classification Logits"]
        
        ProjectedRep --> ContrastiveLoss["Contrastive Loss"]
        Logits --> SupervisedLoss["Supervised Loss"]
    end
```

Sources: [model.py:61-86](), [tf2/model.py:227-280]()

## ResNet Backbone

The base encoder network is a ResNet architecture that converts input images into feature representations. SimCLR supports multiple ResNet variants:

- ResNet-50 (default)
- ResNet-101
- ResNet-152
- ResNet with Selective Kernels (SK)

Additionally, the width multiplier can be adjusted (1x, 2x, 3x, 4x) to control the network capacity.

The backbone is implemented in the `resnet.py` file and used in both TensorFlow 1 and 2 implementations of SimCLR.

```mermaid
flowchart TD
    subgraph "ResNet Backbone Configuration"
        Input["Input Images"]
        ResNet["ResNet Model"]
        Output["Feature Representations"]
        
        Input --> ResNet --> Output
        
        Config["Configuration Options:
                - Depth: 50, 101, 152
                - Width Multiplier: 1x, 2x, 3x, 4x
                - SK: True/False
                - fine_tune_after_block: -1 to 4"]
        
        ResNet --- Config
    end
```

Sources: [tf2/model.py:233-236](), [README.md:19-33]()

## Projection Head

The projection head transforms the representations from the base encoder into a space where contrastive loss is applied. SimCLR offers three modes for the projection head:

| Mode | Description | Implementation |
|------|-------------|----------------|
| `none` | No projection, directly uses the encoder output | Identity function |
| `linear` | Single linear layer with batch normalization | FC → BN |
| `nonlinear` | Multi-layer projection with ReLUs | FC → BN → ReLU → FC → BN |

For the `nonlinear` mode, the number of projection layers can be configured via the `num_proj_layers` parameter.

```mermaid
flowchart LR
    subgraph "Projection Head Variants"
        direction TB
        
        Representations["Base Encoder Representations"]
        
        subgraph "No Projection (none)"
            IdFunc["Identity Function"]
        end
        
        subgraph "Linear Projection"
            FC1["Linear Layer"]
            BN1["Batch Norm"]
            FC1 --> BN1
        end
        
        subgraph "Nonlinear Projection"
            FC2["Linear Layer (1)"]
            BN2["Batch Norm (1)"]
            RELU["ReLU"]
            FC3["Linear Layer (2)"]
            BN3["Batch Norm (2)"]
            
            FC2 --> BN2 --> RELU --> FC3 --> BN3
        end
        
        Representations --> IdFunc
        Representations --> FC1
        Representations --> FC2
        
        IdFunc --> ProjOutput1["Projected Representation"]
        BN1 --> ProjOutput2["Projected Representation"]
        BN3 --> ProjOutput3["Projected Representation"]
    end
```

Sources: [model_util.py:141-177](), [tf2/model.py:157-213]()

### Implementation Details

In the TensorFlow 1 implementation, the projection head is implemented in the `projection_head` function in `model_util.py`:

```python
def projection_head(hiddens, is_training, name='head_contrastive'):
  # Creates projection head based on mode (none, linear, or nonlinear)
```

In the TensorFlow 2 implementation, it's implemented as the `ProjectionHead` class in `tf2/model.py`:

```python
class ProjectionHead(tf.keras.layers.Layer):
  # Implements projection head with different modes
```

The projection head output is used during pretraining, while during fine-tuning, the selection of which representation to use can be controlled by the `ft_proj_selector` flag.

Sources: [model_util.py:141-177](), [tf2/model.py:157-213]()

## Supervised Head

The supervised head is a simple linear classifier that maps representations to class logits for supervised classification tasks. It's used during:

1. Fine-tuning with labeled data
2. Linear evaluation of pretrained representations
3. Simultaneous pretraining and linear evaluation (when `lineareval_while_pretraining=True`)

The supervised head consists of a single linear layer that outputs logits for the number of classes in the dataset.

```mermaid
flowchart LR
    subgraph "Supervised Head"
        Representations["Image Representations"] 
        Linear["Linear Layer"] 
        Logits["Classification Logits"]
        
        Representations --> Linear --> Logits
    end
```

Sources: [model_util.py:180-187](), [tf2/model.py:216-225]()

## Training Modes

SimCLR operates in two main training modes, which affect how the model architecture is used:

### Pretraining Mode

In pretraining mode:
- Two augmented views are generated from each input image
- The base encoder and projection head are used to extract representations
- Contrastive loss is applied between different views of the same image and views of different images
- No labels are required

```mermaid
flowchart TD
    subgraph "Pretraining Mode"
        OriginalImg["Original Image"]
        Aug1["Augmented View 1"]
        Aug2["Augmented View 2"]
        Encoder1["Base Encoder"]
        Encoder2["Base Encoder (shared weights)"]
        ProjHead1["Projection Head"]
        ProjHead2["Projection Head (shared weights)"]
        ContrastLoss["Contrastive Loss"]
        
        OriginalImg --> Aug1 & Aug2
        Aug1 --> Encoder1 --> Rep1["Representation 1"]
        Aug2 --> Encoder2 --> Rep2["Representation 2"]
        Rep1 --> ProjHead1 --> Proj1["Projected Rep 1"]
        Rep2 --> ProjHead2 --> Proj2["Projected Rep 2"]
        Proj1 & Proj2 --> ContrastLoss
    end
```

### Fine-tuning Mode

In fine-tuning mode:
- Single view of each input image is used
- Early layers of the base encoder can be frozen (controlled by `fine_tune_after_block`)
- The supervised head is trained on labeled data
- The projection head can be optionally used through the `ft_proj_selector` parameter

```mermaid
flowchart TD
    subgraph "Fine-tuning Mode"
        InputImg["Input Image (with label)"]
        Encoder["Base Encoder"]
        FrozenLayers["Frozen Layers (optional)"]
        TrainableLayers["Trainable Layers"]
        ProjHead["Projection Head (optional)"]
        SupHead["Supervised Head"]
        SupLoss["Supervised Loss"]
        
        InputImg --> Encoder
        Encoder --> FrozenLayers --> TrainableLayers --> Rep["Representation"]
        Rep --> ProjHead --> ProjRep["Projected Rep (optional)"]
        Rep --> SupHead --> Logits["Classification Logits"]
        Logits --> SupLoss
    end
```

Sources: [model.py:42-50](), [tf2/model.py:241-280]()

## Model Configuration Options

The SimCLR model architecture is highly configurable through various flags:

| Parameter | Description | Default | Options |
|-----------|-------------|---------|---------|
| `resnet_depth` | Depth of ResNet model | 50 | 18, 50, 101, 152 |
| `width_multiplier` | Width multiplier for ResNet | 1 | 1, 2, 3, 4 |
| `proj_head_mode` | Type of projection head | nonlinear | none, linear, nonlinear |
| `proj_out_dim` | Dimension of projection head output | 128 | any integer |
| `num_proj_layers` | Number of layers in projection head | 3 | any integer |
| `ft_proj_selector` | Which projection head layer to use for fine-tuning | 1 | 0, 1, 2, ... |
| `fine_tune_after_block` | ResNet block after which to fine-tune | -1 | -1, 0, 1, 2, 3, 4 |

### Performance Considerations

Based on the pre-trained models table in the README, larger models generally perform better:

- Increasing ResNet depth improves performance (50 → 101 → 152)
- Wider networks (2x, 3x) achieve better results
- Using Selective Kernels (SK) consistently improves performance
- The best performance comes from the deepest and widest models (ResNet-152 with 3X width and SK)

Sources: [README.md:19-33](), [tf2/model.py:227-280]()

## Implementation Differences Between TF1 and TF2

While the overall architecture is the same, there are some implementation differences between the TensorFlow 1 and TensorFlow 2 versions:

1. TF1 uses functions for the projection and supervised heads, while TF2 implements them as classes
2. TF1 uses tf.Estimator while TF2 uses Keras model subclassing
3. TF2 implementation has better support for eager execution and distributed training

Both implementations maintain the same architectural concepts and configuration options.

Sources: [model.py:61-86](), [tf2/model.py:227-280](), [model_util.py:141-177]()

---

# Page: ResNet Backbone

# ResNet Backbone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [resnet.py](resnet.py)
- [tf2/model.py](tf2/model.py)

</details>



## Purpose and Scope
This document details the ResNet backbone implementation used in SimCLR as the primary feature extractor. The ResNet architecture processes input images to produce meaningful representations before they are passed to the projection head. For information about the projection head component, see [Projection Head](#2.2).

## Architecture Overview

The SimCLR codebase implements a variant of the ResNet architecture originally proposed by Kaiming He et al. for image recognition. The implementation includes various enhancements such as Selective Kernel convolutions, Squeeze-and-Excitation layers, and structured regularization methods.

```mermaid
graph TD
    subgraph "ResNet Backbone in SimCLR"
        Input["Input Images"] --> Stem["ResNet Stem"]
        Stem --> BG1["Block Group 1 (64×width_multiplier filters)"]
        BG1 --> BG2["Block Group 2 (128×width_multiplier filters)"]
        BG2 --> BG3["Block Group 3 (256×width_multiplier filters)"]
        BG3 --> BG4["Block Group 4 (512×width_multiplier filters)"]
        BG4 --> GAP["Global Average Pooling"]
        GAP --> Features["Feature Representation"]
    end
    
    Features --> ProjHead["Projection Head"]
    Features --> SupHead["Supervised Head (optional)"]
```

Sources: [resnet.py:565-681](), [tf2/model.py:228-280]()

## ResNet Variants

SimCLR supports multiple ResNet depths, each with different layer configurations:

```mermaid
graph TD
    subgraph "ResNet Variant Configuration"
        ResNetDepth["resnet_depth parameter"] --> RConfig{"Configuration"}
        RConfig --> R18["ResNet-18\nLayers: [2,2,2,2]\nBlock: residual_block"]
        RConfig --> R34["ResNet-34\nLayers: [3,4,6,3]\nBlock: residual_block"]
        RConfig --> R50["ResNet-50\nLayers: [3,4,6,3]\nBlock: bottleneck_block"]
        RConfig --> R101["ResNet-101\nLayers: [3,4,23,3]\nBlock: bottleneck_block"]
        RConfig --> R152["ResNet-152\nLayers: [3,8,36,3]\nBlock: bottleneck_block"]
        RConfig --> R200["ResNet-200\nLayers: [3,24,36,3]\nBlock: bottleneck_block"]
        
        WidthMult["width_multiplier parameter"] --> NetworkWidth["Controls channel width in all layers"]
    end
```

Sources: [resnet.py:684-706]()

### Configuration Parameters

The ResNet backbone can be configured using the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `resnet_depth` | Depth of ResNet (18/34/50/101/152/200) | 50 |
| `width_multiplier` | Scales the number of filters in each layer | 1 |
| `cifar_stem` | Use simpler stem for smaller images (≤32px) | False |
| `data_format` | Channel ordering | 'channels_last' |
| `dropblock_keep_probs` | Keep probabilities for DropBlock regularization | None |
| `dropblock_size` | Size parameter for DropBlock | None |
| `sk_ratio` | Selective Kernel ratio (0 to disable) | 0 |
| `se_ratio` | Squeeze-and-Excitation ratio (0 to disable) | 0 |

Sources: [resnet.py:531-563](), [resnet.py:684-706]()

## Block Types

The ResNet backbone uses two primary block types depending on network depth:

```mermaid
graph TD
    subgraph "residual_block (ResNet-18/34)"
        RBIn["Input"] --> RConv1["3×3 Conv"]
        RConv1 --> RBN1["BatchNorm + ReLU"]
        RBN1 --> RConv2["3×3 Conv"]
        RConv2 --> RBN2["BatchNorm"]
        
        RBIn --> RSkip["Identity or\n1×1 Conv + BatchNorm"]
        RBN2 --> RAdd(["Add"])
        RSkip --> RAdd
        RAdd --> ROut["ReLU"]
    end
    
    subgraph "bottleneck_block (ResNet-50+)"
        BBIn["Input"] --> BConv1["1×1 Conv"]
        BConv1 --> BBN1["BatchNorm + ReLU"]
        BBN1 --> BConv2["3×3 Conv"]
        BConv2 --> BBN2["BatchNorm + ReLU"]
        BBN2 --> BConv3["1×1 Conv (4× filters)"]
        BConv3 --> BBN3["BatchNorm"]
        
        BBIn --> BSkip["Identity or\n1×1 Conv + BatchNorm"]
        BBN3 --> BAdd(["Add"])
        BSkip --> BAdd
        BAdd --> BOut["ReLU"]
    end
```

Sources: [resnet.py:341-401](), [resnet.py:404-489]()

### Residual Block

The standard residual block used in ResNet-18 and ResNet-34 consists of two 3×3 convolutional layers with batch normalization, with a direct residual connection from input to output.

Implementation: [resnet.py:341-401]()

### Bottleneck Block

Used in deeper ResNets (50+), the bottleneck block uses:
1. A 1×1 convolution to reduce dimensionality
2. A 3×3 convolution for feature extraction 
3. Another 1×1 convolution to restore and expand dimensionality

The final output has 4 times the number of channels as specified by the `filters` parameter.

Implementation: [resnet.py:404-489]()

## Block Groups

ResNet organizes blocks into 4 sequential groups, each operating at different spatial resolutions:

```mermaid
graph TD
    subgraph "ResNet Block Group Structure"
        Input["Input"] --> BG1["Block Group 1\n64×width_multiplier filters\nOriginal resolution"]
        BG1 --> BG2["Block Group 2\n128×width_multiplier filters\n1/2 resolution"]
        BG2 --> BG3["Block Group 3\n256×width_multiplier filters\n1/4 resolution"]
        BG3 --> BG4["Block Group 4\n512×width_multiplier filters\n1/8 resolution"]
        BG4 --> GAP["Global Average Pooling"]
        GAP --> Output["Feature Vector"]
    end
    
    subgraph "Fine-tuning Control"
        FTParam["fine_tune_after_block parameter"] --> FT0["0: Train all blocks"]
        FTParam --> FT1["1: Freeze block group 1"]
        FTParam --> FT2["2: Freeze block groups 1-2"]
        FTParam --> FT3["3: Freeze block groups 1-3"]
        FTParam --> FT4["4: Freeze all block groups"]
    end
```

Sources: [resnet.py:492-528](), [resnet.py:626-674]()

Each block group consists of:
1. **First block**: Uses projection shortcut and stride>1 (except in block group 1)
2. **Subsequent blocks**: Use identity shortcuts and stride=1

The `block_group` function handles the construction of each group with the appropriate number of blocks.

## Enhanced Features

### ResNet-D Modifications

When `sk_ratio > 0`, the model applies ResNet-D modifications, which improve downsampling:

```mermaid
graph LR
    subgraph "Standard Shortcut Downsampling"
        SDIn["Input"] --> SDConv["1×1 Conv (stride 2)"]
        SDConv --> SDOut["Output"]
    end
    
    subgraph "ResNet-D Shortcut Downsampling"
        RDIn["Input"] --> RDPool["2×2 AvgPool (stride 2)"]
        RDPool --> RDConv["1×1 Conv (stride 1)"]
        RDConv --> RDOut["Output"]
    end
```

Sources: [resnet.py:371-383](), [resnet.py:435-445]()

### Selective Kernel (SK) Convolutions

When `sk_ratio > 0`, the network uses adaptive receptive fields via the Selective Kernel mechanism:

```mermaid
graph TD
    SKIn["Input"] --> SKConv["Two-stream 3×3 Conv"]
    SKConv --> SKSplit["Split Features"]
    SKSplit --> SKF1["Feature Stream 1"]
    SKSplit --> SKF2["Feature Stream 2"]
    
    SKSplit --> SKGlobal["Global Pooling"]
    SKGlobal --> SKFc["FC Layer (reduced dim)"]
    SKFc --> SKFc2["FC Layer (2× channels)"]
    SKFc2 --> SKSoftmax["Softmax (Attention)"]
    
    SKSoftmax --> SKAttn["Apply Attention Weights"]
    SKF1 --> SKAttn
    SKF2 --> SKAttn
    SKAttn --> SKOut["Output"]
```

Sources: [resnet.py:281-310]()

### Squeeze-and-Excitation (SE) Layers

When `se_ratio > 0`, SE layers add channel-wise attention to each block:

1. Global average pooling to capture channel dependencies
2. Two fully-connected layers to model non-linear interactions
3. Sigmoid activation to generate channel-wise attention weights
4. Rescaling feature maps with attention weights

Implementation: [resnet.py:313-338]()

### DropBlock Regularization

DropBlock is a structured form of dropout that drops contiguous regions of activations rather than individual neurons, making it more effective for convolutional layers.

Implementation: [resnet.py:143-221]()

## Custom Batch Normalization

SimCLR includes a specialized implementation of batch normalization for distributed training:

```mermaid
graph TD
    subgraph "BatchNormalization Class"
        BNIn["Input Activations"] --> ShardMean["Per-Replica Mean/Variance"]
        ShardMean --> CrossReplica["Cross-Replica Aggregation"]
        CrossReplica --> VarAdjust["Adjust Variance with Mean Differences"]
        VarAdjust --> ApplyNorm["Apply Normalization"]
        ApplyNorm --> BNOut["Output"]
    end
```

Key features:
- Computes statistics across all TPU replicas
- Adjusts variance calculation to account for mean differences between replicas
- Works with both training and inference modes

Sources: [resnet.py:37-85]()

## Integration with SimCLR

The ResNet backbone is integrated into SimCLR through the model classes:

```mermaid
graph TD
    Input["Input Images"] --> Split["Split for Multiple Views"]
    Split --> Augment["Augmentations"]
    Augment --> ResNetBackbone["resnet_model\n(from resnet.py)"]
    ResNetBackbone --> Hiddens["Feature Representations"]
    
    Hiddens --> ProjHead["Projection Head\n(model_util.py/ProjectionHead)"]
    Hiddens --> SupHead["Supervised Head\n(when fine-tuning)"]
    
    ProjHead --> ContrastLoss["Contrastive Loss"]
    SupHead --> SupLoss["Supervised Loss"]
```

Sources: [model.py:61-68](), [tf2/model.py:262-262]()

### TF1 vs TF2 Implementation

Both implementations use the same ResNet backbone architecture with slight differences in instantiation:

- **TF1**: Uses `resnet_v1_generator` directly in the model function
- **TF2**: Creates a Keras-friendly model in the `Model` class

## Usage Example

The ResNet backbone is instantiated in the TF2 Model class:

```python
# TF2 implementation
self.resnet_model = resnet.resnet(
    resnet_depth=FLAGS.resnet_depth,
    width_multiplier=FLAGS.width_multiplier,
    cifar_stem=FLAGS.image_size <= 32)
```

Sources: [tf2/model.py:233-236]()

## Performance Considerations

Different ResNet configurations offer various tradeoffs:

| Configuration | Compute | Parameters | Characteristics |
|---------------|---------|------------|-----------------|
| ResNet-18/34  | Lower   | Fewer      | Faster training, lower capacity |
| ResNet-50     | Medium  | Medium     | Good balance for most tasks |
| ResNet-101/152| Higher  | More       | Higher capacity, slower training |
| Width Multiplier >1 | Higher | More | Increased capacity at all depths |
| SK/SE enabled | Higher  | More       | Better feature representations |

The original SimCLR paper primarily used ResNet-50 with varying width multipliers.

Sources: [resnet.py:684-706](), [tf2/model.py:233-236]()

---

# Page: Projection Head

# Projection Head

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [model_util.py](model_util.py)
- [tf2/model.py](tf2/model.py)

</details>



The projection head is a critical component in the SimCLR framework that transforms the representations from the ResNet backbone before applying the contrastive loss function. This document describes the design, implementation, and configuration options of the projection head in SimCLR.

For information about the ResNet backbone, see [ResNet Backbone](#2.1). For details about the contrastive loss function, see [Contrastive Loss Function](#2.3).

## Purpose and Role

The projection head maps the representation from the ResNet backbone to a space where contrastive loss is applied. Research has shown that using a projection head to separate the representation space (used for downstream tasks) from the contrastive loss space significantly improves the quality of the learned representations.

```mermaid
flowchart LR
    subgraph "SimCLR Representation Pipeline"
        input["Input Image"]
        backbone["ResNet Backbone"]
        projhead["Projection Head"]
        contrloss["Contrastive Loss"]
        
        input --> backbone
        backbone --> projhead
        projhead --> contrloss
    end
    
    subgraph "Representation Spaces"
        h["h: Backbone Output\n(Used for downstream tasks)"]
        z["z: Projection Output\n(Used for contrastive loss)"]
    end
    
    backbone -.-> h
    projhead -.-> z
```

Sources: [model.py:73-74](), [model_util.py:141-177](), [tf2/model.py:157-213]()

## Projection Head Modes

The projection head in SimCLR can be configured in three different modes, offering flexibility in how representations are transformed:

```mermaid
flowchart TD
    subgraph "Projection Head Modes"
        input["Backbone Output (h)"]
        
        subgraph "1. None Mode"
            none["Identity Mapping"]
        end
        
        subgraph "2. Linear Mode"
            linear["Single Linear Layer\n+ Batch Norm"]
        end
        
        subgraph "3. NonLinear Mode"
            nl_layers["Multiple Layers\nwith ReLU Activations"]
            nl_final["Final Linear Layer\nwithout ReLU"]
            
            nl_layers --> nl_final
        end
        
        input --> none
        input --> linear
        input --> nl_layers
        
        none --> output1["z = h"]
        linear --> output2["z = W·h"]
        nl_final --> output3["z = W₂·ReLU(W₁·h)"]
    end
```

Sources: [model_util.py:147-169](), [tf2/model.py:162-209]()

### Mode Details

1. **None Mode**: Identity mapping that directly uses the backbone output
   - Used when `proj_head_mode='none'`
   - No transformation applied: z = h

2. **Linear Mode**: Single linear layer with batch normalization
   - Used when `proj_head_mode='linear'`
   - Applies a linear transformation without bias, followed by batch normalization
   - No activation function is applied

3. **NonLinear Mode**: Multi-layer projection with ReLU activations
   - Used when `proj_head_mode='nonlinear'`
   - Consists of multiple layers where:
     - Middle layers: Linear → Batch Norm → ReLU
     - Final layer: Linear → Batch Norm (no ReLU)
   - Number of layers controlled by `num_proj_layers` flag

Sources: [model_util.py:147-169](), [tf2/model.py:162-209]()

## Implementation Details

The projection head is implemented differently in the TensorFlow 1.x and TensorFlow 2.x versions of the codebase, though with the same underlying functionality:

### TensorFlow 1.x Implementation

In the TensorFlow 1.x implementation, the projection head is implemented as a function that builds the appropriate layers:

```mermaid
flowchart LR
    subgraph "TF1 ProjectionHead Implementation"
        input["hiddens"]
        mode{"proj_head_mode?"}
        
        none["Identity\nNo changes"]
        linear["linear_layer\nwith batch norm"]
        nonlinear["Multiple linear_layer\ncalls with batch norm\nand conditional ReLU"]
        
        input --> mode
        mode -->|"none"| none
        mode -->|"linear"| linear
        mode -->|"nonlinear"| nonlinear
        
        output["Selected representation\nbased on training mode"]
        
        none --> output
        linear --> output
        nonlinear --> output
    end
```

The implementation uses the `linear_layer` helper function to create layers with support for batch normalization and selective bias usage.

Sources: [model_util.py:141-177](), [model_util.py:109-138]()

### TensorFlow 2.x Implementation

In the TensorFlow 2.x implementation, the projection head is implemented as a Keras layer:

```mermaid
flowchart LR
    subgraph "TF2 ProjectionHead Implementation"
        input["inputs"]
        mode{"proj_head_mode?"}
        
        none["Identity\nReturn inputs directly"]
        linear["Single LinearLayer\nwith batch norm"]
        nonlinear["Multiple LinearLayers\nwith batch norm\nand conditional ReLU"]
        
        input --> mode
        mode -->|"none"| none
        mode -->|"linear"| linear
        mode -->|"nonlinear"| nonlinear
        
        output["proj_head_output,\nft_proj_selected_output"]
        
        none --> output
        linear --> output
        nonlinear --> output
    end
```

The implementation uses a custom `LinearLayer` class that encapsulates a dense layer with optional batch normalization.

Sources: [tf2/model.py:157-213](), [tf2/model.py:119-154]()

## Configuration Options

The projection head behavior is controlled by several configuration flags:

| Flag | Description | Default | Notes |
|------|-------------|---------|-------|
| `proj_head_mode` | Mode of projection head | `'nonlinear'` | Options: `'none'`, `'linear'`, `'nonlinear'` |
| `num_proj_layers` | Number of layers in nonlinear projection | `2` | Only used when `proj_head_mode='nonlinear'` |
| `proj_out_dim` | Output dimension of projection | `128` | Dimension of the space where contrastive loss is applied |
| `ft_proj_selector` | Which layer output to use for fine-tuning | `0` | 0 = use backbone output, higher values select from projection layers |

Sources: [model_util.py:141-177](), [tf2/model.py:157-213]()

## Usage in Model Architecture

The projection head is integrated into the overall model architecture in both pretraining and fine-tuning workflows:

```mermaid
flowchart TD
    subgraph "SimCLR Model Architecture"
        input["Input Images"]
        backbone["ResNet Backbone"]
        hiddens["Representation h"]
        
        input --> backbone --> hiddens
        
        subgraph "Pretraining Path"
            proj_head["Projection Head"]
            contrastive_loss["Contrastive Loss"]
            
            hiddens --> proj_head --> contrastive_loss
        end
        
        subgraph "Fine-tuning Path"
            ft_selector["Fine-tune Proj Selector"]
            supervised_head["Supervised Head"]
            
            hiddens --> ft_selector --> supervised_head
        end
    end
```

In pretraining mode, the projection head output is used to compute the contrastive loss. In fine-tuning mode, either the backbone output or an intermediate representation from the projection head can be used as input to the supervised head, controlled by the `ft_proj_selector` flag.

Sources: [model.py:72-86](), [tf2/model.py:264-280]()

## Research Insights

The projection head is one of the key architectural innovations in SimCLR. According to the SimCLR paper, the nonlinear projection head significantly improves the quality of the learned representations. This is because:

1. It allows the model to discard information that is useful for the contrastive task but not for downstream tasks.
2. It creates a separation between the representation space used for downstream tasks and the space where contrastive loss is applied.

The default configuration (nonlinear projection with 2 layers) reflects these research findings, though the framework provides flexibility to experiment with different configurations.

Sources: [model_util.py:141-177](), [tf2/model.py:157-213]()

## Integration with Training Pipeline

During training, the projection head is used differently depending on the training mode:

1. **Pretrain Mode**: The full projection head is used, and contrastive loss is applied to its output.
2. **Finetune Mode**: The projection head can be partially used (controlled by `ft_proj_selector`), with a supervised head placed on top for specific downstream tasks.

This design allows for flexible use of the representations learned during pretraining, a key advantage of the SimCLR approach.

Sources: [model.py:71-86](), [tf2/model.py:264-280]()

---

# Page: Contrastive Loss Function

# Contrastive Loss Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [colabs/intriguing_properties/README.md](colabs/intriguing_properties/README.md)
- [objective.py](objective.py)
- [tf2/colabs/imagenet_results.ipynb](tf2/colabs/imagenet_results.ipynb)
- [tf2/metrics.py](tf2/metrics.py)
- [tf2/objective.py](tf2/objective.py)

</details>



This page describes the contrastive loss function implemented in the SimCLR repository. The contrastive loss is a core component of SimCLR's self-supervised learning approach, enabling the model to learn useful representations by contrasting similar and dissimilar image views. For information about the projection head that feeds into this loss function, see [Projection Head](#2.2).

## Purpose and Role in SimCLR

The contrastive loss function in SimCLR is designed to:

1. Maximize agreement between differently augmented views of the same image (positive pairs)
2. Minimize agreement between augmented views of different images (negative pairs)
3. Effectively handle batch processing and distributed training scenarios

```mermaid
flowchart TD
    subgraph "SimCLR Training Pipeline"
        Images["Input Images"] --> Augment["Apply Augmentations"]
        Augment --> TwoViews["Two Views per Image"]
        TwoViews --> Encoder["Encoder Network"]
        Encoder --> ProjHead["Projection Head"]
        ProjHead --> HiddenVectors["Hidden Vectors"]
        HiddenVectors --> ContrastiveLoss["Contrastive Loss Function"]
        ContrastiveLoss --> Backprop["Backpropagation"]
        Backprop --> Update["Update Weights"]
    end
```

Sources: [objective.py](), [tf2/objective.py]()

## Mathematical Formulation

SimCLR implements the NT-Xent (Normalized Temperature-scaled Cross Entropy) loss, which can be formulated as follows:

For a batch of N images, we create 2N augmented views. For each view, we identify one positive pair (the other augmented view of the same image) and 2(N-1) negative pairs (all other views in the batch).

```mermaid
flowchart LR
    subgraph "NT-Xent Loss Computation"
        direction LR
        hidden["Hidden Vectors\n(2N × d)"] --> split["Split into Views"]
        split --> hidden1["Hidden1\n(N × d)"]
        split --> hidden2["Hidden2\n(N × d)"]
        
        hidden1 --> sim_matrix["Similarity Matrix\n(N × N)"]
        hidden2 --> sim_matrix
        
        sim_matrix --> pos_pairs["Positive Pairs\n(Diagonal)"]
        sim_matrix --> neg_pairs["Negative Pairs\n(Off-diagonal)"]
        
        pos_pairs --> loss["NT-Xent Loss"]
        neg_pairs --> loss
        
        temperature["Temperature\nScaling τ"] --> loss
    end
```

Sources: [objective.py:34-88](), [tf2/objective.py:35-89]()

The loss for a positive pair (i,j) is calculated as:

$$\ell(i, j) = -\log\frac{\exp(\text{sim}(z_i, z_j) / \tau)}{\sum_{k=1}^{2N} \mathbf{1}_{[k \neq i]} \exp(\text{sim}(z_i, z_k) / \tau)}$$

Where:
- $z_i$ and $z_j$ are normalized embeddings of two augmented views of the same image
- $\text{sim}(u, v) = u^T v / (\|u\| \cdot \|v\|)$ is the cosine similarity (though normalization is usually applied before, so this becomes a dot product)
- $\tau$ is the temperature parameter
- $\mathbf{1}_{[k \neq i]}$ is an indicator function that equals 1 when $k \neq i$

The final loss is the average of $\ell(i, j)$ for all positive pairs in the batch.

## Implementation Details

The contrastive loss is implemented in two versions:
- TensorFlow 1.x version in [objective.py]()
- TensorFlow 2.x version in [tf2/objective.py]()

Both implement the same core algorithm with different API styles.

### Key Implementation Components

```mermaid
flowchart TD
    subgraph "add_contrastive_loss Function"
        input["Input: hidden vectors"] --> normalize["L2 Normalize (if hidden_norm=True)"]
        normalize --> split["Split hidden into hidden1 and hidden2"]
        split --> distributed{"Distributed Training?"}
        distributed -->|Yes| gather["Gather hidden across replicas"]
        distributed -->|No| use_local["Use local hidden vectors"]
        
        gather --> compute_logits["Compute Logits"]
        use_local --> compute_logits
        
        compute_logits --> mask["Mask self-similarity with LARGE_NUM"]
        mask --> cross_entropy["Compute cross entropy loss"]
        cross_entropy --> output["Return loss, logits, labels"]
    end
```

Sources: [objective.py:34-88](), [tf2/objective.py:35-89]()

#### Main Function Parameters

The `add_contrastive_loss` function takes the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `hidden` | Hidden vector of shape (2 * batch_size, dim) | Required |
| `hidden_norm` | Whether to apply L2 normalization to hidden vectors | True |
| `temperature` | Scaling factor for the similarity scores | 1.0 |
| `tpu_context` / `strategy` | Context for distributed training (TPU) | None |
| `weights` | Weighting factor for the loss (TF1 only) | 1.0 |

#### Key Steps in the Implementation

1. **Normalization (optional)**: Normalize the hidden vectors if `hidden_norm` is True
   ```python
   if hidden_norm:
     hidden = tf.math.l2_normalize(hidden, -1)
   ```

2. **Split Views**: Divide the hidden vectors into two parts (corresponding to the two augmented views)
   ```python
   hidden1, hidden2 = tf.split(hidden, 2, 0)
   batch_size = tf.shape(hidden1)[0]
   ```

3. **Handle Distributed Training**: For TPU training, gather hidden vectors across replicas
   ```python
   # TF2 version
   if strategy is not None:
     hidden1_large = tpu_cross_replica_concat(hidden1, strategy)
     hidden2_large = tpu_cross_replica_concat(hidden2, strategy)
     # ...
   ```

4. **Compute Similarity Matrices**: Calculate dot products between different combinations of views
   ```python
   logits_aa = tf.matmul(hidden1, hidden1_large, transpose_b=True) / temperature
   logits_bb = tf.matmul(hidden2, hidden2_large, transpose_b=True) / temperature
   logits_ab = tf.matmul(hidden1, hidden2_large, transpose_b=True) / temperature
   logits_ba = tf.matmul(hidden2, hidden1_large, transpose_b=True) / temperature
   ```

5. **Mask Self-Similarity**: Set the similarity of each sample with itself to a large negative value
   ```python
   logits_aa = logits_aa - masks * LARGE_NUM
   logits_bb = logits_bb - masks * LARGE_NUM
   ```

6. **Compute Loss**: Calculate the cross-entropy loss
   ```python
   # TF2 version
   loss_a = tf.nn.softmax_cross_entropy_with_logits(
       labels, tf.concat([logits_ab, logits_aa], 1))
   loss_b = tf.nn.softmax_cross_entropy_with_logits(
       labels, tf.concat([logits_ba, logits_bb], 1))
   loss = tf.reduce_mean(loss_a + loss_b)
   ```

7. **Return Values**: Return the loss, logits, and labels for further processing
   ```python
   return loss, logits_ab, labels
   ```

Sources: [objective.py:34-88](), [tf2/objective.py:35-89]()

## Distributed Training Support

Both TF1 and TF2 implementations include a `tpu_cross_replica_concat` function that enables distributed training by:

1. Concatenating tensors across TPU replicas
2. Handling the replica dimensions appropriately
3. Ensuring the correct similarity computation in multi-device scenarios

```mermaid
flowchart TD
    subgraph "Distributed Contrastive Loss Calculation"
        direction TD
        replica1["Replica 1\nHidden Vectors"] --> gather["Cross-Replica\nConcatenation"]
        replica2["Replica 2\nHidden Vectors"] --> gather
        replicaN["Replica N\nHidden Vectors"] --> gather
        
        gather --> enlarged["Enlarged Batch\nAcross Replicas"]
        enlarged --> indices["Compute\nCorrect Indices"]
        indices --> masks["Create Masks\nfor Self-Similarity"]
        
        enlarged --> similarity["Calculate\nSimilarity Matrix"]
        masks --> masked["Mask Out\nSelf-Similarity"]
        similarity --> masked
        
        masked --> loss["Compute Loss\nwith Correct Labels"]
    end
```

Sources: [objective.py:91-124](), [tf2/objective.py:92-127]()

## Usage in Training Metrics

The contrastive loss function returns not only the loss value but also the logits and labels used for contrastive prediction. These are used to calculate additional metrics during training:

1. **Contrastive Accuracy**: Measures how well the model identifies the positive pairs
2. **Contrastive Entropy**: Tracks the entropy of the softmax distribution over similarities

These metrics are implemented in the `update_pretrain_metrics_train` and `update_pretrain_metrics_eval` functions in [tf2/metrics.py]().

```python
def update_pretrain_metrics_train(contrast_loss, contrast_acc, contrast_entropy,
                                  loss, logits_con, labels_con):
  """Updated pretraining metrics."""
  contrast_loss.update_state(loss)

  contrast_acc_val = tf.equal(
      tf.argmax(labels_con, 1), tf.argmax(logits_con, axis=1))
  contrast_acc_val = tf.reduce_mean(tf.cast(contrast_acc_val, tf.float32))
  contrast_acc.update_state(contrast_acc_val)

  prob_con = tf.nn.softmax(logits_con)
  entropy_con = -tf.reduce_mean(
      tf.reduce_sum(prob_con * tf.math.log(prob_con + 1e-8), -1))
  contrast_entropy.update_state(entropy_con)
```

Sources: [tf2/metrics.py:23-36]()

## Performance and Characteristics

The effectiveness of the contrastive loss in SimCLR depends on several factors:

1. **Batch Size**: Larger batches provide more negative examples, improving representation quality
2. **Temperature**: Controls the sensitivity to negative samples; lower values make the model more sensitive to hard negatives
3. **Normalization**: L2 normalization is typically used to ensure equal contribution from all dimensions

The paper "Intriguing Properties of Contrastive Losses" (referenced in [colabs/intriguing_properties/README.md]()) further explores the behavior and characteristics of these losses.

## Relation to Other Components

The contrastive loss function receives input from the projection head and relies on the data pipeline to provide differently augmented views of the same images.

| Component | Interaction with Contrastive Loss |
|-----------|-----------------------------------|
| [Data Pipeline](#3) | Provides two augmented views of each image |
| [Projection Head](#2.2) | Transforms encoder outputs into vectors used by the loss |
| [Training Pipeline](#4) | Uses the loss to update model weights |
| [LARS Optimizer](#4.3) | Often used with contrastive loss for stable large-batch training |

Sources: [objective.py](), [tf2/objective.py](), System Architecture Diagrams

## Summary

The contrastive loss function is a crucial component of SimCLR that enables self-supervised learning by:

1. Encouraging similarity between different views of the same image
2. Discouraging similarity between views of different images
3. Handling distributed training scenarios efficiently
4. Providing signals for representation learning without labels

The implementation in both TF1 and TF2 versions follows the same core algorithm with appropriate API adaptations for each TensorFlow version.

---

# Page: Data Pipeline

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

# Page: Image Augmentations

# Image Augmentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data_util.py](data_util.py)
- [tf2/data_util.py](tf2/data_util.py)

</details>



## Overview

This document details the image augmentation techniques used in SimCLR for contrastive learning of visual representations. Image augmentations play a crucial role in SimCLR's self-supervised learning approach by generating diverse views of the same image, enabling the model to learn representations that are invariant to specific transformations.

For information about the overall data pipeline, see [Data Pipeline](#3).

Sources: [tf2/data_util.py:16-16](), [data_util.py:16-16]()

## Key Augmentation Components

SimCLR uses a specific combination of image augmentations in its training pipeline. These augmentations are applied stochastically to create different views of the same image, which are then used for contrastive learning.

```mermaid
flowchart TD
    Original["Original Image"]
    
    subgraph "Core Augmentation Pipeline"
        RandomCrop["random_crop_with_resize"]
        ColorJitter["random_color_jitter"]
        RandomFlip["random_flip_left_right"]
        RandomBlur["random_blur"]
    end
    
    Original --> RandomCrop
    RandomCrop --> RandomFlip
    RandomFlip --> ColorJitter
    
    subgraph "Color Jitter Components (p=0.8)"
        ColorDistortion["color_jitter"]
        Grayscale["to_grayscale (p=0.2)"]
        
        subgraph "Color Distortion Options"
            Brightness["random_brightness"]
            Contrast["random_contrast"]
            Saturation["random_saturation"]
            Hue["random_hue"]
        end
        
        ColorDistortion --> Brightness & Contrast & Saturation & Hue
    end
    
    ColorJitter --> ColorDistortion
    ColorJitter --> Grayscale
    
    RandomCrop --> RandomBlur
    
    FinalImage["Augmented Image"]
    
    ColorJitter --> FinalImage
    RandomBlur --> FinalImage
```

Sources: [tf2/data_util.py:443-476](), [data_util.py:447-477]()

## Random Crop with Resize

This augmentation randomly crops a portion of the image and resizes it to the specified dimensions.

### Implementation Details

- Crop size selection uses a distorted bounding box approach
- Area range: 8% to 100% of original image
- Aspect ratio range: 3/4 to 4/3 times the target aspect ratio
- Uses bicubic interpolation for resizing

```mermaid
flowchart TD
    Start["Input Image"]
    BBox["Create Full Image Bounding Box\n[0.0, 0.0, 1.0, 1.0]"]
    Sample["sample_distorted_bounding_box\nmin_object_covered=0.1\narea_range=(0.08, 1.0)"]
    Crop["crop_to_bounding_box"]
    Resize["resize to target dimensions\nusing bicubic interpolation"]
    End["Cropped and Resized Image"]
    
    Start --> BBox
    BBox --> Sample
    Sample --> Crop
    Crop --> Resize
    Resize --> End
```

Sources: [tf2/data_util.py:246-325](), [data_util.py:252-325]()

## Color Jitter

Color jitter applies random perturbations to the image's color properties. In SimCLR, this includes:

1. **Random brightness adjustment**: Can be applied using either an additive (SimCLRv1) or multiplicative (SimCLRv2) approach
2. **Random contrast adjustment**
3. **Random saturation adjustment**
4. **Random hue adjustment**

### Implementation Parameters

- **Brightness variation**: ±0.8 × strength
- **Contrast variation**: ±0.8 × strength
- **Saturation variation**: ±0.8 × strength
- **Hue variation**: ±0.2 × strength
- **Applied with 80% probability** (p=0.8) in the training pipeline

The order of these operations can be either fixed or randomized based on the `random_order` parameter.

Sources: [tf2/data_util.py:53-173](), [data_util.py:61-181]()

## Random Grayscale

This transformation converts RGB images to grayscale with a 20% probability. When applied, it either:
- Maintains the 3-channel format by duplicating the grayscale channel 3 times (default)
- Returns a single-channel grayscale image when `keep_channels=False`

Sources: [tf2/data_util.py:46-50](), [data_util.py:54-58]()

## Random Blur

Gaussian blur is applied to images with a configurable probability. This helps the model learn representations that are robust to variations in image sharpness.

### Implementation Details:

- Uses a separable Gaussian convolution for efficiency
- Kernel size is set relative to image height (height/10)
- Sigma value randomly sampled from range [0.1, 2.0]
- Implemented using two sequential 1D convolutions rather than a 2D convolution

```mermaid
flowchart TD
    Image["Input Image"]
    RandomSigma["Generate Random Sigma\n(0.1 to 2.0)"]
    KernelSize["Determine Kernel Size\n(height/10)"]
    GaussianKernel["Create Gaussian Kernel"]
    HorizontalBlur["Apply Horizontal Blur\n(depthwise_conv2d)"]
    VerticalBlur["Apply Vertical Blur\n(depthwise_conv2d)"]
    BlurredImage["Blurred Image"]
    
    Image --> RandomSigma
    RandomSigma & Image --> KernelSize
    KernelSize --> GaussianKernel
    GaussianKernel & Image --> HorizontalBlur
    HorizontalBlur --> VerticalBlur
    VerticalBlur --> BlurredImage
```

Sources: [tf2/data_util.py:323-366](), [data_util.py:328-366]()

## Batch Processing Considerations

SimCLR applies augmentations efficiently with batch-level operations where possible. The `batch_random_blur` function demonstrates how blur is applied to a batch of images while maintaining efficient tensor operations.

Sources: [tf2/data_util.py:413-440](), [data_util.py:417-444]()

## Complete Preprocessing Pipeline

The complete preprocessing pipeline combines multiple augmentations in a specific sequence to create different views of the same image.

### Training Pipeline

```mermaid
flowchart LR
    Input["Input Image"] --> Convert["Convert to float32"]
    Convert --> Crop["Random Crop with Resize"]
    Crop --> Flip["Random Flip Left-Right"]
    Flip --> ColorJitter["Color Jitter\n(if strength > 0)"]
    ColorJitter --> Reshape["Reshape to [height, width, 3]"]
    Reshape --> Clip["Clip Values to [0,1]"]
    Clip --> Output["Augmented Output"]
```

### Evaluation Pipeline

```mermaid
flowchart LR
    Input["Input Image"] --> Convert["Convert to float32"]
    Convert --> CenterCrop["Center Crop\n(CROP_PROPORTION = 0.875)"]
    CenterCrop --> Reshape["Reshape to [height, width, 3]"]
    Reshape --> Clip["Clip Values to [0,1]"]
    Clip --> Output["Processed Output"]
```

Sources: [tf2/data_util.py:443-518](), [data_util.py:447-519]()

## Implementation Variations

SimCLR has two implementation variants that primarily differ in how they handle random brightness augmentation:

1. **SimCLRv1**: Uses additive brightness changes with `tf.image.random_brightness`
2. **SimCLRv2**: Uses multiplicative brightness changes (multiplies pixel values by a random factor)

Both implementations are available in the codebase and can be selected using the `impl` parameter.

Sources: [tf2/data_util.py:33-43](), [data_util.py:41-51]()

## Usage in the SimCLR Training Process

In SimCLR's contrastive learning approach, each training image undergoes two separate augmentation sequences to create two different views. These views are then used to compute the contrastive loss, encouraging the network to learn representations that are similar for different augmented views of the same image but different for views of different images.

```mermaid
flowchart TD
    Image["Original Image"]
    View1["Augmented View 1"]
    View2["Augmented View 2"]
    Encoder["Encoder Network\n(ResNet Backbone)"]
    Projection["Projection Head"]
    ContrastiveLoss["Contrastive Loss"]
    
    Image --> |"Augmentation Pipeline 1"| View1
    Image --> |"Augmentation Pipeline 2"| View2
    View1 --> |"Forward Pass"| Encoder
    View2 --> |"Forward Pass"| Encoder
    Encoder --> Projection
    Projection --> ContrastiveLoss
    
    subgraph "Augmentation Components"
        AugCrop["random_crop_with_resize"]
        AugFlip["random_flip_left_right"]
        AugColor["random_color_jitter"]
        AugBlur["random_blur"]
    end
```

Sources: [tf2/data_util.py:443-475](), [data_util.py:447-477]()

---

# Page: ImageNet Subsets

# ImageNet Subsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [imagenet_subsets/10percent.txt](imagenet_subsets/10percent.txt)
- [imagenet_subsets/1percent.txt](imagenet_subsets/1percent.txt)
- [requirements.txt](requirements.txt)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This document details the ImageNet subset configurations used for semi-supervised learning experiments in the SimCLR framework. These subsets enable training and evaluation with limited labeled data, which is an important aspect of the semi-supervised approach presented in the SimCLR papers. For information about the full data pipeline, see [Data Pipeline](#3).

## 1. Purpose and Overview

ImageNet subsets in SimCLR provide standardized, reduced portions of the ImageNet dataset (1% and 10% of the full dataset) for semi-supervised learning experiments. These subsets are particularly valuable for:

1. Evaluating model performance when fine-tuned with limited labeled data
2. Benchmarking against other semi-supervised learning approaches
3. Demonstrating the effectiveness of self-supervised pre-training when labeled data is scarce

The subsets are carefully curated to maintain class balance and representation across all 1,000 ImageNet categories.

Sources: [README.md:149-152](), [tf2/README.md:145-148]()

## 2. Subset Specifications

SimCLR provides two fixed ImageNet subsets:

| Subset | Percentage | Approximate Size | Description |
|--------|------------|------------------|-------------|
| 1% subset | 1% | ~12,800 images | Contains ~13 images per class |
| 10% subset | 10% | ~128,000 images | Contains ~130 images per class |

Both subsets maintain the 1,000-class structure of the original ImageNet dataset, ensuring that each class has proportional representation.

### 2.1 Subset File Structure

The subsets are defined by text files listing the specific image IDs included in each subset:

```
imagenet_subsets/
├── 1percent.txt
└── 10percent.txt
```

Each line in these files represents an image ID in the format `n[class_id]_[image_id].JPEG`. For example:

```
n03794056_10253.JPEG
n04389033_9260.JPEG
n01641577_20505.JPEG
...
```

Sources: [imagenet_subsets/10percent.txt:1-3](), [README.md:152]()

## 3. Accessing the Subsets

There are two primary ways to access these subsets in the SimCLR codebase:

### 3.1 Via TensorFlow Datasets

The recommended approach is using TensorFlow Datasets (TFDS), which provides direct access to the pre-defined splits:

```mermaid
flowchart LR
    subgraph "TensorFlow Datasets Access"
        DatasetArg["dataset=imagenet2012_subset/1pct\nor\ndataset=imagenet2012_subset/10pct"]
        TFDS["TensorFlow Datasets API"]
        SimCLR["SimCLR Data Pipeline"]
        
        DatasetArg --> TFDS
        TFDS --> SimCLR
    end
```

When running SimCLR, specify the dataset parameter as shown in the following examples:

For 1% subset:
```
--dataset=imagenet2012_subset/1pct
```

For 10% subset:
```
--dataset=imagenet2012_subset/10pct
```

Sources: [README.md:150-151](), [tf2/README.md:145-146]()

### 3.2 Via Image ID Files

The subset image IDs are also directly available in the repository:

```mermaid
flowchart TD
    subgraph "Repository File Structure"
        RepoRoot["SimCLR Repository"]
        SubsetDir["imagenet_subsets/"]
        File1pct["1percent.txt"]
        File10pct["10percent.txt"]
        
        RepoRoot --> SubsetDir
        SubsetDir --> File1pct
        SubsetDir --> File10pct
    end

    subgraph "Image ID Format"
        ImageID["Image ID Format:\nn[class_id]_[image_id].JPEG"]
        Examples["Examples:\nn03794056_10253.JPEG\nn04389033_9260.JPEG"]
    end

    File1pct --> ImageID
    File10pct --> ImageID
    ImageID --> Examples
```

These files can be used to create custom data loaders or verify the specific images included in each subset.

Sources: [README.md:152](), [imagenet_subsets/10percent.txt]()

## 4. Integration with SimCLR

The ImageNet subsets are integrated into the SimCLR data pipeline, making them easy to use for fine-tuning experiments:

```mermaid
flowchart TD
    subgraph "Data Sources"
        ImageNet["Full ImageNet (1.2M images)"]
        Subset1["1% Subset (12.8K images)"]
        Subset10["10% Subset (128K images)"]
        
        ImageNet -- "Subset Selection" --> Subset1
        ImageNet -- "Subset Selection" --> Subset10
    end
    
    subgraph "Data Pipeline Components"
        TFDS["TensorFlow Datasets"]
        DataUtil["data_util.py"]
        DataPy["data.py"]
        
        TFDS -- "dataset builder" --> DataUtil
        DataUtil -- "preprocessing" --> DataPy
    end
    
    subgraph "Training Workflow"
        Pretraining["Self-supervised Pretraining\n(Full ImageNet, No Labels)"]
        Finetuning["Semi-supervised Fine-tuning\n(1% or 10% Subsets, With Labels)"]
    end
    
    ImageNet -- "access via TFDS" --> TFDS
    Subset1 -- "access via TFDS" --> TFDS
    Subset10 -- "access via TFDS" --> TFDS
    
    DataPy -- "data for pretraining" --> Pretraining
    DataPy -- "data for fine-tuning" --> Finetuning
```

Sources: [README.md:149-165](), [tf2/README.md:145-147]()

## 5. Usage for Semi-Supervised Learning

These subsets are primarily used for fine-tuning a pre-trained model in a semi-supervised learning context:

### 5.1 Fine-tuning Command Example

To fine-tune a pre-trained SimCLR model on the 1% ImageNet subset, use a command similar to:

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=-1 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head_supervised)' \
  --global_bn=True --optimizer=lars --learning_rate=0.005 \
  --learning_rate_scaling=sqrt --weight_decay=0 \
  --train_epochs=60 --train_batch_size=1024 --warmup_epochs=0 \
  --dataset=imagenet2012_subset/1pct --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR --checkpoint=$CHKPT_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0 \
  --num_proj_layers=3 --ft_proj_selector=1
```

For the 10% subset, simply change `--dataset=imagenet2012_subset/1pct` to `--dataset=imagenet2012_subset/10pct`.

Sources: [README.md:157-166](), [tf2/README.md:145-147]()

### 5.2 Semi-Supervised Learning Flow

The overall semi-supervised learning flow in SimCLR follows this pattern:

```mermaid
flowchart LR
    subgraph "Two-Stage Training Process"
        direction TB
        Stage1["Stage 1: Self-supervised Pretraining"]
        Stage2["Stage 2: Supervised Fine-tuning"]
        
        Stage1 --> Stage2
    end
    
    subgraph "Data Used"
        FullImageNet["Full ImageNet\n(No Labels)"]
        SubsetImageNet["ImageNet Subset\n(1% or 10% Labeled)"]
        
        FullImageNet --> Stage1
        SubsetImageNet --> Stage2
    end
    
    subgraph "Model Components"
        Base["Base Network\n(ResNet Backbone)"]
        Proj["Projection Head"]
        Sup["Supervised Head"]
        
        Base --> Proj
        Base --> Sup
    end
    
    Stage1 -- "Updates" --> Base
    Stage1 -- "Updates" --> Proj
    Stage2 -- "Updates" --> Base
    Stage2 -- "Updates" --> Sup
```

The two-stage approach allows the model to learn good representations from unlabeled data first (via contrastive learning), and then fine-tune those representations using a small amount of labeled data.

Sources: [README.md:157-169](), [tf2/README.md:143-147]()

## 6. Performance and Results

The ImageNet subsets are used to demonstrate the effectiveness of SimCLR in semi-supervised settings. The original papers report significant improvements over supervised learning baselines:

| Model | 1% Labels (Top-1) | 10% Labels (Top-1) |
|-------|-------------------|---------------------|
| SimCLRv1 | 48.3% | 65.6% |
| SimCLRv2 | 57.9% | 68.4% |
| SimCLRv2 (largest) | 73.9% | 77.5% |

For full details on model performance across different architectures and configurations, refer to the pre-trained models section of the README.

Sources: [README.md:21-33](), [tf2/README.md:15-22]()

## 7. Additional Notes

- The ImageNet subsets remain consistent across experiments, allowing for fair comparisons between different approaches
- The subsets are balanced across all 1,000 ImageNet classes to avoid bias
- When using these subsets, it's important to use the same data splits and protocols for accurate comparison with published results

Sources: [README.md:149-169](), [tf2/README.md:145-147]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [tf2/run.py](tf2/run.py)

</details>



The SimCLR Training Pipeline manages the end-to-end process of model training, including data loading, model building, optimization, and evaluation. This document details the implementation and workflow of this critical system that supports both pretraining (self-supervised learning) and fine-tuning (supervised learning) modes. For information about the model architecture, see [Model Architecture](#2), and for details on the data pipeline, see [Data Pipeline](#3).

## Overview

The SimCLR training pipeline is implemented in both TensorFlow 1.x (`run.py`) and TensorFlow 2.x (`tf2/run.py`). Both implementations share the same high-level workflow but differ in their specific implementation details due to the differences between TensorFlow versions.

```mermaid
flowchart TD
    subgraph "SimCLR Training Pipeline"
        Config["build_input_fn\n(Data Configuration)"]
        ModelBuild["build_model_fn/Model\n(Model Creation)"]
        OptSetup["build_optimizer\n(Optimizer Setup)"]
        TrainLoop["train/train_multiple_steps\n(Training Loop)"]
        Eval["perform_evaluation\n(Evaluation)"]
        CkptSave["CheckpointManager\n(Model Saving)"]
    end
    
    Config --> TrainLoop
    ModelBuild --> TrainLoop
    OptSetup --> TrainLoop
    TrainLoop --> Eval
    TrainLoop --> CkptSave
    CkptSave --> ModelExport["build_hub_module/save\n(Model Export)"]
```

Sources: [run.py:363-447](), [tf2/run.py:466-664]()

## Training Modes

SimCLR supports two primary training modes, controlled by the `train_mode` flag:

### Pretraining Mode

In pretraining mode (`train_mode=pretrain`), the model learns representations through contrastive learning without using image labels:

1. The data pipeline generates two augmented views of each input image
2. Both views are processed through the model and projection head
3. The contrastive loss is calculated between positive pairs (different views of the same image) and negative pairs (views from different images)
4. The model is optimized to maximize agreement between positive pairs

### Fine-tuning Mode

In fine-tuning mode (`train_mode=finetune`), the model is adapted to a specific task using labeled data:

1. A pretrained model is loaded from a checkpoint
2. The model is modified to include a supervised head for classification
3. Specific layers can be frozen based on the `fine_tune_after_block` parameter
4. The model is trained using a standard supervised loss (cross-entropy)

```mermaid
flowchart LR
    subgraph "train_mode=pretrain"
        PretrainData["data.build_input_fn\n(Two Views)"]
        PretrainModel["model.build_model_fn\n(With Projection Head)"]
        PretrainLoss["objective.add_contrastive_loss\n(NT-Xent Loss)"]
        
        PretrainData --> PretrainModel
        PretrainModel --> PretrainLoss
    end
    
    subgraph "train_mode=finetune"
        FinetuneData["data.build_input_fn\n(Single View)"]
        FinetuneModel["model.build_model_fn\n(With Supervised Head)"]
        FinetuneLoss["objective.add_supervised_loss\n(Cross-Entropy Loss)"]
        
        FinetuneData --> FinetuneModel
        FinetuneModel --> FinetuneLoss
    end
    
    Checkpoint["checkpoint\n(Pretrained Weights)"] -.-> FinetuneModel
```

Sources: [run.py:113-115](), [tf2/run.py:106-108]()

## Training Loop Implementation

The training loop implementation differs between TensorFlow 1.x and 2.x versions:

### TensorFlow 1.x Implementation

The TF1 implementation uses the `TPUEstimator` API:

1. The dataset is created using `data_lib.build_input_fn()`
2. The model function is defined using `model_lib.build_model_fn()`
3. A `TPUEstimator` is initialized with the model function
4. Training is executed with `estimator.train()`
5. Evaluation is performed with `estimator.evaluate()`

### TensorFlow 2.x Implementation

The TF2 implementation uses a custom training loop with `tf.GradientTape()`:

1. A distribution strategy is created for TPU or GPU training
2. The dataset is created using `data_lib.build_distributed_dataset()`
3. The model and optimizer are defined within the strategy's scope
4. The training step function (`single_step()`) processes one batch at a time
5. The `train_multiple_steps()` function executes multiple training steps
6. Results are periodically checkpointed and evaluated

```mermaid
flowchart TD
    subgraph "TF1 Implementation (run.py)"
        TF1Data["data_lib.build_input_fn\n(Create Dataset)"]
        TF1Model["model_lib.build_model_fn\n(Define Model)"]
        TF1Estimator["tf_estimator.tpu.TPUEstimator\n(Initialize Estimator)"]
        TF1Train["estimator.train()\n(Execute Training)"]
        TF1Eval["perform_evaluation()\n(Evaluate Model)"]
        
        TF1Data --> TF1Train
        TF1Model --> TF1Estimator
        TF1Estimator --> TF1Train
        TF1Train --> TF1Eval
    end
    
    subgraph "TF2 Implementation (tf2/run.py)"
        TF2Strategy["tf.distribute.Strategy\n(Setup Distribution)"]
        TF2Data["data_lib.build_distributed_dataset()\n(Create Dataset)"]
        TF2Model["model_lib.Model\n(Create Model)"]
        TF2Optimizer["model_lib.build_optimizer()\n(Setup Optimizer)"]
        TF2Step["single_step()\n(Process Batch)"]
        TF2Multi["train_multiple_steps()\n(Execute Steps)"]
        TF2Checkpoint["checkpoint_manager.save()\n(Save Checkpoint)"]
        
        TF2Strategy --> TF2Model
        TF2Strategy --> TF2Data
        TF2Strategy --> TF2Optimizer
        TF2Data & TF2Model & TF2Optimizer --> TF2Step
        TF2Step --> TF2Multi
        TF2Multi --> TF2Checkpoint
    end
```

Sources: [run.py:414-445](), [tf2/run.py:557-662]()

## Optimization and Learning Rate Management

The SimCLR training pipeline offers several optimization strategies:

### Optimizer Selection

Three optimizer types are supported, controlled by the `optimizer` flag:

1. **LARS** (`optimizer=lars`): Default optimizer especially effective for large batch sizes
2. **Momentum** (`optimizer=momentum`): Traditional SGD with momentum
3. **Adam** (`optimizer=adam`): Adam optimizer

### Learning Rate Configuration

Learning rate is controlled by several parameters:

1. **Base Learning Rate** (`learning_rate`): Initial learning rate for batch size 256
2. **Learning Rate Scaling** (`learning_rate_scaling`): Method to scale learning rate with batch size
   - `linear`: LR = base_lr * (batch_size/256)
   - `sqrt`: LR = base_lr * sqrt(batch_size/256)
3. **Warmup** (`warmup_epochs`): Number of epochs to gradually increase learning rate
4. **Decay Schedule**: Cosine decay is applied after the warmup period

```mermaid
flowchart TD
    subgraph "Optimization System"
        OptType["FLAGS.optimizer\n(Optimizer Selection)"]
        LRBase["FLAGS.learning_rate\n(Base Learning Rate)"]
        LRScale["FLAGS.learning_rate_scaling\n(Scaling Method)"]
        Warmup["FLAGS.warmup_epochs\n(Warmup Period)"]
        
        OptType --> |"lars"| LARS["lars_optimizer.LARSOptimizer\n(LARS Implementation)"]
        OptType --> |"momentum"| SGD["tf.train.MomentumOptimizer\n(SGD Implementation)"]
        OptType --> |"adam"| Adam["tf.train.AdamOptimizer\n(Adam Implementation)"]
        
        LRBase & LRScale --> LRSchedule["model_lib.WarmUpAndCosineDecay\n(LR Schedule)"]
        Warmup --> LRSchedule
    end
```

Sources: [run.py:171-172](), [tf2/run.py:163-165](), [tf2/run.py:529-531]()

## Checkpoint Management and Model Export

The training pipeline includes robust mechanisms for saving and loading model states:

### Checkpoint Saving

Models are saved at regular intervals defined by `checkpoint_steps` or `checkpoint_epochs`:

- TF1: Using `tf_estimator.tpu.RunConfig` to configure checkpoint saving
- TF2: Using `tf.train.CheckpointManager` to manage checkpoints

### Model Export

Trained models can be exported in different formats for later use:

- TF1: Exports models as TF-Hub modules using `build_hub_module()`
- TF2: Exports models as SavedModel using `save()`

### Checkpoint Restoration

When resuming training or fine-tuning:

- TF1: Uses checkpoint provided via the `checkpoint` flag
- TF2: Uses `try_restore_from_checkpoint()` to restore from the latest checkpoint or a specified one

```mermaid
flowchart LR
    subgraph "Model Persistence"
        Training["Training Loop"]
        
        Training --> |"save_checkpoints_steps"| CkptSave["Checkpoint Saving"]
        Training --> |"train completion"| Export["Model Export"]
        
        CkptSave --> |"TF1"| TF1Hub["build_hub_module()\n(TF-Hub Module)"]
        CkptSave --> |"TF2"| TF2Saved["save()\n(SavedModel Format)"]
        
        Export --> |"TF1"| TF1Hub
        Export --> |"TF2"| TF2Saved
        
        Ckpt["Checkpoint File"] --> |"restore"| Resume["Resume Training"]
        Ckpt --> |"fine-tune"| Finetune["Fine-tune Model"]
    end
```

Sources: [run.py:248-306](), [run.py:308-360](), [tf2/run.py:287-306](), [tf2/run.py:308-337]()

## Evaluation System

The evaluation system measures model performance during and after training:

### Evaluation Methods

- **Regular Evaluation**: Evaluating the model at checkpoint intervals
- **Linear Evaluation During Pretraining** (TF2 only): Evaluating a linear classifier on top of the frozen model during pretraining
- **Final Evaluation**: Comprehensive evaluation after training completion

### Metrics Tracked

- **Pretraining**: Contrastive loss, contrastive accuracy, contrast entropy
- **Fine-tuning**: Supervised loss, top-1 and top-5 accuracy
- **General**: Total loss, weight decay/regularization loss

```mermaid
flowchart TD
    subgraph "Evaluation System"
        EvalData["data_lib.build_input_fn/build_distributed_dataset\n(Evaluation Dataset)"]
        EvalModel["Model with Frozen/Unfrozen Components"]
        
        EvalTF1["perform_evaluation()\n(TF1 Evaluation Function)"]
        EvalTF2["perform_evaluation()\n(TF2 Evaluation Function)"]
        
        MetricsTF1["Result Dictionary\n(TF1 Metrics)"]
        MetricsTF2["metrics.update_finetune_metrics_eval()\n(TF2 Metrics)"]
        
        EvalData --> EvalTF1
        EvalData --> EvalTF2
        EvalModel --> EvalTF1
        EvalModel --> EvalTF2
        
        EvalTF1 --> MetricsTF1
        EvalTF2 --> MetricsTF2
        
        MetricsTF1 --> ResultJSON["result.json\n(Results Storage)"]
        MetricsTF2 --> ResultJSON
    end
```

Sources: [run.py:308-360](), [tf2/run.py:348-432]()

## Usage Examples

Here are some examples of how to use the training pipeline:

### Pretraining on CIFAR-10

```
python run.py --train_mode=pretrain \
  --train_batch_size=512 --train_epochs=1000 \
  --learning_rate=1.0 --weight_decay=1e-4 --temperature=0.5 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --use_blur=False --color_jitter_strength=0.5 \
  --model_dir=/tmp/simclr_test --use_tpu=False
```

### Pretraining on ImageNet with TPUs

```
python run.py --train_mode=pretrain \
  --train_batch_size=4096 --train_epochs=100 --temperature=0.1 \
  --learning_rate=0.075 --learning_rate_scaling=sqrt --weight_decay=1e-4 \
  --dataset=imagenet2012 --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0
```

### Fine-tuning on CIFAR-10

```
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=0.0 \
  --train_epochs=100 --train_batch_size=512 --warmup_epochs=0 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --checkpoint=/tmp/simclr_test --model_dir=/tmp/simclr_test_ft --use_tpu=False
```

Sources: [README.md:76-123](), [README.md:135-144](), [README.md:156-167]()

## Configuration Parameters

The training pipeline offers numerous configuration options controlled through command-line flags. The table below summarizes the most important parameters:

| Parameter | Description | Default | Example Values |
|-----------|-------------|---------|---------------|
| `train_mode` | Training mode: pretraining or fine-tuning | `pretrain` | `pretrain`, `finetune` |
| `train_batch_size` | Batch size for training | 512 | 256, 512, 4096 |
| `train_epochs` | Number of training epochs | 100 | 100, 1000 |
| `learning_rate` | Base learning rate | 0.3 | 0.1, 0.3, 1.0 |
| `learning_rate_scaling` | Method to scale learning rate | `linear` | `linear`, `sqrt` |
| `warmup_epochs` | Number of warmup epochs | 10 | 0, 10 |
| `weight_decay` | Weight decay coefficient | 1e-4 | 0, 1e-6, 1e-4 |
| `optimizer` | Optimizer type | `lars` | `lars`, `momentum`, `adam` |
| `temperature` | Temperature for contrastive loss | 0.1 | 0.1, 0.5 |
| `fine_tune_after_block` | Block after which to fine-tune | -1 | -1, 0, 4 |

Sources: [run.py:39-245](), [tf2/run.py:34-238]()

---

# Page: Pretraining

# Pretraining

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [tf2/run.py](tf2/run.py)

</details>



This document describes the pretraining process in SimCLR (Simple Framework for Contrastive Learning of Visual Representations). Pretraining is the self-supervised phase where the model learns visual representations without using labels. This page covers the pretraining architecture, process, configuration parameters, and implementation details. For information about fine-tuning the pretrained models, see [Fine-tuning](#4.2).

## Overview of Pretraining in SimCLR

SimCLR pretraining uses contrastive learning to train visual representations by maximizing agreement between differently augmented views of the same data example. The model learns to create representations that are invariant to data augmentations while capturing meaningful visual features.

```mermaid
flowchart TD
    subgraph "SimCLR Pretraining Pipeline"
        Input["Input Images"]
        Aug["Data Augmentation"]
        TwoViews["Two Views per Image"]
        Encoder["ResNet Backbone"]
        Projection["Projection Head"]
        ConLoss["Contrastive Loss"]
        Optim["Optimizer (LARS/SGD/Adam)"]
    end
    
    Input --> Aug
    Aug --> TwoViews
    TwoViews --> Encoder
    Encoder --> Projection
    Projection --> ConLoss
    ConLoss --> Optim
    Optim -->|"Gradient Updates"| Encoder
    Optim -->|"Gradient Updates"| Projection
```

Sources: [README.md:74-107](), [run.py:113-115](), [tf2/run.py:106-108]()

## Pretraining Architecture Components

### Data Pipeline

During pretraining, the data pipeline processes images through the following steps:

1. Input images are loaded from the dataset (CIFAR-10 or ImageNet)
2. Each image undergoes two separate sequences of random augmentations
3. Both augmented views are fed into the model

```mermaid
flowchart LR
    subgraph "Data Processing for Pretraining"
        Image["Original Image"]
        
        subgraph "View Generation"
            AugView1["View 1: Random Augmentations"]
            AugView2["View 2: Random Augmentations"]
        end
        
        subgraph "Augmentations"
            Crop["Random Crop with Resize"]
            Color["Color Jittering"]
            Blur["Random Blur (optional)"]
            Flip["Random Horizontal Flip"]
        end
    end
    
    Image --> AugView1 & AugView2
    
    AugView1 & AugView2 -.-> Crop
    AugView1 & AugView2 -.-> Color
    AugView1 & AugView2 -.-> Blur
    AugView1 & AugView2 -.-> Flip
```

Sources: [data_util.py](), [tf2/data_util.py](), [run.py:239-245](), [tf2/run.py:232-238]()

The key augmentations include:

| Augmentation | Purpose | Configuration Flag |
|--------------|---------|-------------------|
| Random Cropping | Creates different viewpoints | Built-in |
| Color Jittering | Varies brightness, contrast, saturation, hue | `color_jitter_strength` |
| Random Gaussian Blur | Adds blur to some images | `use_blur` |
| Random Horizontal Flip | Flips images horizontally | Built-in |

### Model Components

The model architecture used in pretraining consists of:

1. **ResNet Backbone**: Feature extractor that processes augmented images
2. **Projection Head**: MLP that maps representations to space where contrastive loss is applied

```mermaid
flowchart LR
    subgraph "Model Architecture for Pretraining"
        Input["Augmented Images"]
        
        subgraph "ResNet Backbone"
            Conv1["Initial Conv"]
            BG1["Block Group 1"]
            BG2["Block Group 2"]
            BG3["Block Group 3"]
            BG4["Block Group 4"]
            AvgPool["Final Avg Pool"]
        end
        
        subgraph "Projection Head"
            Dense1["Dense Layer"]
            ReLU1["ReLU"]
            Dense2["Dense Layer (if num_proj_layers>2)"]
            ReLU2["ReLU (if num_proj_layers>2)"]
            DenseOut["Output Dense Layer"]
        end
        
        Output["Projected Representations"]
    end
    
    Input --> Conv1 --> BG1 --> BG2 --> BG3 --> BG4 --> AvgPool
    AvgPool --> Dense1 --> ReLU1 --> Dense2 --> ReLU2 --> DenseOut --> Output
```

Sources: [model.py](), [tf2/model.py](), [model_util.py](), [run.py:198-208](), [tf2/run.py:191-201]()

The projection head configurations are controlled by:

- `proj_head_mode`: Type of projection head ('nonlinear', 'linear', 'none')
- `proj_out_dim`: Output dimension (default: 128)
- `num_proj_layers`: Number of layers in nonlinear projection head (default: 3)

## Contrastive Learning Objective

### NT-Xent Loss

The core of SimCLR is the NT-Xent (Normalized Temperature-scaled Cross Entropy) loss, which:

1. Pulls together representations of different views of the same image
2. Pushes apart representations of different images

```mermaid
flowchart TD
    subgraph "Contrastive Loss Computation"
        batch["Batch of N Images"]
        views["2N Views (2 per Image)"]
        reps["2N Representations"]
        proj["2N Projected Vectors"]
        
        subgraph "Loss Computation"
            sim["Pairwise Similarities (2N×2N)"]
            pos["Positive Pairs (Views of Same Image)"]
            neg["Negative Pairs (Views of Different Images)"]
            ntxent["NT-Xent Loss"]
        end
    end
    
    batch --> views
    views --> reps
    reps --> proj
    proj --> sim
    sim --> pos & neg
    pos & neg --> ntxent
```

Sources: [objective.py](), [tf2/objective.py](), [run.py:190-192](), [tf2/run.py:183-185]()

The NT-Xent loss relies on the `temperature` parameter (default: 0.1) which scales the similarity distribution. Lower values make the model focus more on hard negatives.

## Pretraining Configuration

### Key Parameters

The important parameters for pretraining include:

| Parameter | Purpose | Flag | Default |
|-----------|---------|------|---------|
| Batch Size | Number of images per batch | `train_batch_size` | 512 |
| Learning Rate | Base learning rate | `learning_rate` | 0.3 |
| Learning Rate Scaling | How to scale LR with batch size | `learning_rate_scaling` | 'linear' |
| Weight Decay | L2 regularization strength | `weight_decay` | 1e-4 |
| Temperature | Controls NT-Xent loss | `temperature` | 0.1 |
| Training Epochs | Number of epochs to train | `train_epochs` | 100 |
| Optimizer | Optimization algorithm | `optimizer` | 'lars' |

Sources: [run.py:42-172](), [tf2/run.py:37-165]()

### Pretraining Command Examples

#### For CIFAR-10 (Single GPU):

```
python run.py --train_mode=pretrain \
  --train_batch_size=512 --train_epochs=1000 \
  --learning_rate=1.0 --weight_decay=1e-4 --temperature=0.5 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --use_blur=False --color_jitter_strength=0.5 \
  --model_dir=/tmp/simclr_test --use_tpu=False
```

#### For ImageNet (TPU):

```
python run.py --train_mode=pretrain \
  --train_batch_size=4096 --train_epochs=100 --temperature=0.1 \
  --learning_rate=0.075 --learning_rate_scaling=sqrt --weight_decay=1e-4 \
  --dataset=imagenet2012 --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0
```

Sources: [README.md:74-107]()

## Implementation Details

### TensorFlow 1.x Implementation

In the original TF1 implementation, pretraining uses the `tf.Estimator` API:

```mermaid
flowchart TD
    subgraph "TF1 Pretraining Flow"
        RunPy["run.py (Main Entry)"]
        ModelFn["model_lib.build_model_fn()"]
        InputFn["data_lib.build_input_fn()"]
        Estimator["TPUEstimator"]
        TPUConfig["TPUConfig"]
        RunConfig["RunConfig"]
        Train["estimator.train()"]
    end
    
    RunPy -->|"Creates"| TPUConfig & RunConfig
    TPUConfig & RunConfig --> RunConfig
    RunPy -->|"Calls"| ModelFn & InputFn
    RunConfig & ModelFn --> Estimator
    Estimator & InputFn --> Train
```

Sources: [run.py:413-438]()

The TF1 implementation recognizes pretraining mode in the model function, where it uses the contrastive loss when `FLAGS.train_mode == 'pretrain'`.

### TensorFlow 2.x Implementation

The TF2 implementation uses eager execution with `tf.GradientTape`:

```mermaid
flowchart TD
    subgraph "TF2 Pretraining Flow"
        RunPy["tf2/run.py (Main Entry)"]
        Dataset["data_lib.build_distributed_dataset()"]
        Model["model_lib.Model Class"]
        Strategy["tf.distribute.Strategy"]
        Tape["tf.GradientTape()"]
        ConLoss["obj_lib.add_contrastive_loss()"]
        Optimizer["optimizer.apply_gradients()"]
    end
    
    RunPy -->|"Creates"| Model & Dataset & Strategy
    Strategy -->"Distributes" --> Model & Dataset
    Model & Dataset --> Tape
    Tape -->|"Watches"| Model
    Tape -->|"Computes Gradients from"| ConLoss
    ConLoss --> Optimizer
    Optimizer -->|"Updates"| Model
```

Sources: [tf2/run.py:557-638]()

In TF2, the pretraining mode is identified by checking if `projection_head_outputs is not None`, which triggers the contrastive loss computation.

## Hardware Considerations

SimCLR pretraining, especially for large datasets like ImageNet, benefits from TPU acceleration:

| Hardware | Recommended Batch Size | Notes |
|----------|------------------------|-------|
| Single GPU | 512 or less | Works for smaller datasets like CIFAR-10 |
| TPU v3 (8 cores) | 1024 | Entry-level TPU configuration |
| TPU v3 (32+ cores) | 4096 | Recommended for ImageNet pretraining |

Sources: [README.md:62-71](), [README.md:109]()

For ImageNet, pretraining with a batch size of 4096 requires at least 32 TPU v3 cores and takes approximately 6 hours for 100 epochs.

## After Pretraining

Once pretraining is complete, the model checkpoint can be used for:

1. Linear evaluation by adding a classifier on top of frozen features
2. Fine-tuning on downstream tasks with limited labeled data
3. Exporting as a TensorFlow Hub module for transfer learning

Sources: [README.md:111-146](), [run.py:248-306](), [tf2/run.py:241-305]()

---

# Page: Fine-tuning

# Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/finetuning.ipynb](colabs/finetuning.ipynb)
- [colabs/load_and_inference.ipynb](colabs/load_and_inference.ipynb)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [tf2/run.py](tf2/run.py)

</details>



This page details the fine-tuning process in SimCLR, explaining how to adapt pre-trained self-supervised models for downstream tasks with labeled data. For information about the pre-training process, see [Pretraining](#4.1).

## Overview of Fine-tuning in SimCLR

Fine-tuning allows you to leverage representations learned through self-supervised contrastive learning and adapt them to specific supervised tasks. SimCLR supports several fine-tuning approaches:

1. **Linear evaluation**: Fine-tuning only the linear classifier (head) on top of frozen representations
2. **Semi-supervised learning**: Fine-tuning on limited labeled data (1%, 10%, or 100% of labels)
3. **Full network fine-tuning**: Adjusting all weights in the network for a downstream task

SimCLR's fine-tuning capabilities make it particularly useful for scenarios where labeled data is scarce, as the self-supervised pre-training enables the model to learn robust representations that transfer well to downstream tasks.

Sources: [README.md:111-145](). [run.py:116-133]().

## Fine-tuning Architecture

The following diagram shows how SimCLR's architecture is adapted during fine-tuning:

```mermaid
flowchart TD
    subgraph "SimCLR Fine-tuning Architecture"
        Input["Input Images"] --> ResNet["ResNet Backbone"]
        ResNet --> RepresentationLayer["Representation Layer\n(final_avg_pool)"]
        
        RepresentationLayer --> SupervisedHead["Supervised Head\n(head_supervised)"]
        SupervisedHead --> LinearClassifier["Linear Classifier"]
        LinearClassifier --> Output["Classification Output"]
        
        RepresentationLayer -.-> ProjectionHead["Projection Head\n(Used in pretraining)"]
        ProjectionHead -.-> ProjectionOutput["Used for contrastive loss\nin pretraining only"]
        
        style ProjectionHead stroke-dasharray: 5 5
        style ProjectionOutput stroke-dasharray: 5 5
    end
```

During fine-tuning, the supervised head replaces or works alongside the projection head used during pre-training. The extent to which the backbone weights are updated depends on the fine-tuning configuration.

Sources: [run.py:251-283](). [tf2/run.py:241-284]().

## Fine-tuning Modes

SimCLR supports different fine-tuning modes controlled by the `fine_tune_after_block` parameter:

```mermaid
flowchart LR
    subgraph "Fine-tuning Modes"
        direction LR
        subgraph "Linear Evaluation Only"
            FT4["fine_tune_after_block=4"]
            FB4["Frozen Backbone"]
            SH4["Trainable\nSupervised Head"]
            FT4 --> FB4
            FT4 --> SH4
        end
        
        subgraph "Partial Fine-tuning"
            FT2["fine_tune_after_block=2"]
            FB2["Frozen Early Blocks"]
            TB2["Trainable Later Blocks"]
            SH2["Trainable\nSupervised Head"]
            FT2 --> FB2
            FT2 --> TB2
            FT2 --> SH2
        end
        
        subgraph "Full Fine-tuning"
            FTN1["fine_tune_after_block=-1"]
            TB["Trainable Full Backbone"]
            SH["Trainable\nSupervised Head"]
            FTN1 --> TB
            FTN1 --> SH
        end
    end
```

- `fine_tune_after_block=4`: Only the head is trainable (linear evaluation) 
- `fine_tune_after_block=2`: Only blocks after block 2 and the head are trainable
- `fine_tune_after_block=-1`: The entire network is trainable (full fine-tuning)

Sources: [README.md:112-145](). [run.py:127-133]().

## Fine-tuning Process

The following diagram illustrates the complete fine-tuning workflow:

```mermaid
flowchart TD
    subgraph "SimCLR Fine-tuning Process"
        Start["Start Fine-tuning"] 
        --> LoadPretrained["Load Pretrained Checkpoint\n--checkpoint flag"]
        
        LoadPretrained --> ChooseMode["Select Fine-tuning Mode\n--fine_tune_after_block flag"]
        
        ChooseMode --> InitHead["Initialize Supervised Head\n--zero_init_logits_layer flag"]
        
        InitHead --> SelectOptimizer["Select Optimizer\n--optimizer flag\n(LARS recommended for\nfull fine-tuning)"]
        
        SelectOptimizer --> TrainLoop["Training Loop\n--train_mode=finetune"]
        
        TrainLoop --> Eval["Evaluate Model"]
        
        Eval --> SaveModel["Save Finetuned Model"]
    end
```

Sources: [README.md:147-166](). [run.py:416-445](). [tf2/run.py:522-664]().

## Fine-tuning Configuration Parameters

Here are the key parameters for configuring fine-tuning in the SimCLR codebase:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `--train_mode` | Training mode | `finetune` |
| `--fine_tune_after_block` | Controls which blocks to fine-tune | `-1` (full network), `0-4` (after specific block) |
| `--zero_init_logits_layer` | Initialize logits layer to zero | `True`, `False` |
| `--variable_schema` | Regex pattern for variables to restore | Varies based on fine-tuning approach |
| `--global_bn` | Whether to aggregate batch norm stats | `True`, `False` |
| `--optimizer` | Optimizer to use | `momentum`, `lars`, `adam` |
| `--checkpoint` | Path to pre-trained model | Path to checkpoint directory |
| `--dataset` | Dataset for fine-tuning | `imagenet2012`, `imagenet2012_subset/1pct`, etc. |
| `--num_proj_layers` | Number of projection head layers | Typically `3` for SimCLRv2 |
| `--ft_proj_selector` | Which layer to use from projection head | `0-2` |

Sources: [run.py:108-246](). [tf2/run.py:102-238]().

## Fine-tuning the Linear Head

To fine-tune only the linear classifier head while keeping the rest of the network frozen (linear evaluation):

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=1e-6 \
  --train_epochs=90 --train_batch_size=4096 --warmup_epochs=0 \
  --dataset=imagenet2012 --image_size=224 --eval_split=validation \
  --checkpoint=/path/to/pretrained/checkpoint
```

This approach achieves ~64.5% accuracy on ImageNet when using SimCLRv1 pre-trained weights.

Sources: [README.md:112-145](). [run.py:127-133]().

## Semi-supervised Learning and Full Network Fine-tuning

For semi-supervised learning using only 1% of labeled data and fine-tuning the entire network:

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=-1 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head_supervised)' \
  --global_bn=True --optimizer=lars --learning_rate=0.005 \
  --learning_rate_scaling=sqrt --weight_decay=0 \
  --train_epochs=60 --train_batch_size=1024 --warmup_epochs=0 \
  --dataset=imagenet2012_subset/1pct --image_size=224 --eval_split=validation \
  --checkpoint=/path/to/pretrained/checkpoint \
  --num_proj_layers=3 --ft_proj_selector=1
```

For SimCLRv2, adjust `num_proj_layers` and `ft_proj_selector` as needed based on the model size.

Sources: [README.md:147-169](). [run.py:416-445]().

## Fine-tuning Workflow Implementation

The following code paths implement the fine-tuning process:

1. **TensorFlow 1.x implementation**:
   - Main function: `main()` in [run.py:363-447]()
   - Model builder: `build_model_fn()` in [model.py]()
   - Training function: Lines [437-445] in run.py

2. **TensorFlow 2.x implementation**:
   - Main function: `main()` in [tf2/run.py:466-664]()
   - Model definition: `Model` class in [tf2/model.py]()
   - Fine-tuning logic: [tf2/run.py:450-465]() and [tf2/run.py:522-664]()

In both implementations, the fine-tuning process involves:
1. Loading a pre-trained checkpoint
2. Creating a model with the appropriate configuration
3. Training the model with labeled data
4. Evaluating performance on a validation set

Sources: [run.py:363-447](). [tf2/run.py:466-664]().

## Fine-tuning with Pre-trained SimCLR Models

SimCLR provides pre-trained models for both SimCLRv1 and SimCLRv2. For fine-tuning, you can use these models as starting points:

### Pre-trained SimCLRv2 Models

Available in Google Cloud Storage:

- Pretrained models with linear eval head: `gs://simclr-checkpoints/simclrv2/pretrained`
- Fine-tuned models on 1% of labels: `gs://simclr-checkpoints/simclrv2/finetuned_1pct`
- Fine-tuned models on 10% of labels: `gs://simclr-checkpoints/simclrv2/finetuned_10pct`
- Fine-tuned models on 100% of labels: `gs://simclr-checkpoints/simclrv2/finetuned_100pct`

### Model Variants

The naming convention for model variants follows this pattern: `r[depth]_[width]x_sk[has_sk]`

- `depth`: ResNet depth (50, 101, 152)
- `width`: Width multiplier (1x, 2x, 3x)
- `has_sk`: Whether the model uses Selective Kernel (0 or 1)

Example: `r50_1x_sk0` is ResNet-50 with 1x width and no Selective Kernel.

Sources: [README.md:14-44](). [colabs/finetuning.ipynb:14-81]().

## Example: Fine-tuning via Colabs

The SimCLR repository provides a Colab notebook demonstrating fine-tuning. Here's a summary of the process:

1. Load a pre-trained model using TensorFlow Hub
2. Create a new linear head for classification
3. Fine-tune the model on a target dataset

```python
# Load pre-trained model
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)

# Create new supervised head
with tf.variable_scope('head_supervised_new', reuse=tf.AUTO_REUSE):
  logits_t = tf.layers.dense(inputs=features, units=num_classes)

# Setup optimizer for fine-tuning
optimizer = LARSOptimizer(
    learning_rate,
    momentum=momentum,
    weight_decay=weight_decay)
variables_to_train = tf.trainable_variables()
train_op = optimizer.minimize(loss, var_list=variables_to_train)
```

The notebook demonstrates fine-tuning on the TensorFlow Flowers dataset, but the same approach works for custom datasets.

Sources: [colabs/finetuning.ipynb:82-143]().

## Fine-tuning Best Practices

For best results when fine-tuning SimCLR models:

1. **Choose appropriate hyperparameters** based on the amount of labeled data:
   - For small datasets (1-10% labels): Use lower learning rate (~0.005) and LARS optimizer
   - For full datasets: Higher learning rates (~0.1) with momentum optimizer can work well

2. **Select the right fine-tuning mode** for your application:
   - Limited data: Full fine-tuning (`fine_tune_after_block=-1`) often works best
   - Large datasets: Linear evaluation (`fine_tune_after_block=4`) may be sufficient

3. **Be aware of version differences**:
   - SimCLRv1 and SimCLRv2 use different weight decay values in pre-training
   - For fine-tuning with momentum optimizer, you may need different hyperparameters depending on which version you start with

4. **Batch size considerations**:
   - Original results were tuned with large batch sizes (4096)
   - For smaller batch sizes, adjust learning rate, temperature, and projection head depth

Sources: [README.md:195-198](). [colabs/finetuning.ipynb:786-962]().

## Troubleshooting Fine-tuning

Common issues during fine-tuning include:

1. **Weight scale differences**: SimCLRv1 and SimCLRv2 have very different weight scales due to weight decay differences.
   - Solution: Rescale weights or use LARS optimizer, which is robust to weight scale differences

2. **Small batch size performance**: Original SimCLR was tuned with large batches (4096).
   - Solution: Adjust learning rate, temperature, and projection head depth for small batches

3. **Checkpoint compatibility issues**: Some versions may lack the projection head.
   - Solution: Adjust the `variable_schema` to exclude components that don't exist in your checkpoint

Sources: [README.md:194-198]().

## Fine-tuning Performance

The table below shows expected performance for different fine-tuning approaches using a ResNet-50 (1x) backbone:

| Model | Linear eval | Fine-tune (1%) | Fine-tune (10%) | Fine-tune (100%) |
|-------|-------------|---------------|----------------|-----------------|
| SimCLRv1 | 69.1% | - | - | - |
| SimCLRv2 | 71.7% | 57.9% | 68.4% | 76.3% |
| SimCLRv2+SK | 74.6% | 64.5% | 72.1% | 78.7% |
| Supervised | - | - | - | 76.6% |

Performance improves with larger models and wider networks. For example, ResNet-152 (3x) with SK achieves 79.8% on linear evaluation and 83.1% on fine-tuning with 100% of labels.

Sources: [README.md:14-44]().

---

# Page: LARS Optimizer

# LARS Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lars_optimizer.py](lars_optimizer.py)
- [model_util.py](model_util.py)
- [tf2/lars_optimizer.py](tf2/lars_optimizer.py)

</details>



This document provides a detailed explanation of the Layer-wise Adaptive Rate Scaling (LARS) optimizer implemented in the SimCLR codebase. LARS is a specialized optimization algorithm designed for training deep neural networks with large batch sizes. For information about the overall training pipeline in SimCLR, see [Training Pipeline](#4).

## Introduction to LARS

The Layer-wise Adaptive Rate Scaling (LARS) optimizer was introduced in the paper "Large Batch Training of Convolutional Networks" by You, Gitman, and Ginsburg. It addresses the challenge of maintaining training stability and convergence when using very large batch sizes in deep neural networks.

Unlike traditional optimizers such as SGD or Adam that apply the same learning rate to all layers, LARS adapts the learning rate on a layer-by-layer basis. This adaptation is based on the ratio between the weight norm and gradient norm of each layer, allowing different layers to be updated at different rates.

Sources: [lars_optimizer.py:29-34](). [tf2/lars_optimizer.py:25-30]().

## Key Characteristics and Implementation

### Implementation Details

SimCLR provides two implementations of LARS:
- TensorFlow 1.x implementation: `lars_optimizer.py`
- TensorFlow 2.x implementation: `tf2/lars_optimizer.py`

Both implementations maintain the same core functionality but are adapted to their respective TensorFlow versions. The TF1 version inherits from `tf.train.Optimizer`, while the TF2 version inherits from `tf.keras.optimizers.legacy.Optimizer`.

```mermaid
graph TD
    subgraph "TensorFlow 1.x"
        LARS1["LARSOptimizer"]
        TF1Opt["tf.train.Optimizer"]
        LARS1 -->|inherits from| TF1Opt
    end
    
    subgraph "TensorFlow 2.x"
        LARS2["LARSOptimizer"]
        TF2Opt["tf.keras.optimizers.legacy.Optimizer"]
        LARS2 -->|inherits from| TF2Opt
    end
    
    subgraph "Common Components"
        TrustRatio["Trust Ratio Calculation"]
        WeightDecay["Weight Decay"]
        Momentum["Momentum Update"]
        Nesterov["Nesterov Acceleration"]
    end
    
    LARS1 -->|implements| TrustRatio & WeightDecay & Momentum & Nesterov
    LARS2 -->|implements| TrustRatio & WeightDecay & Momentum & Nesterov
```

Sources: [lars_optimizer.py:29-67](). [tf2/lars_optimizer.py:25-77]().

### Key Parameters

The LARS optimizer accepts the following parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | Required | Base learning rate for all layers |
| `momentum` | 0.9 | Momentum coefficient |
| `use_nesterov` | False | Whether to use Nesterov momentum |
| `weight_decay` | 0.0 | L2 regularization coefficient |
| `exclude_from_weight_decay` | None | Variables to exclude from weight decay (e.g., batch normalization, bias) |
| `exclude_from_layer_adaptation` | Same as `exclude_from_weight_decay` | Variables to exclude from layer adaptation |
| `classic_momentum` | True | Type of momentum update (classic vs. "popular") |
| `eeta` | 0.001 | Scaling factor when computing trust ratio |

Sources: [lars_optimizer.py:36-66](). [tf2/lars_optimizer.py:32-62]().

## How LARS Works

LARS adapts the learning rate for each layer based on the ratio of the layer's weight norm to its gradient norm. This "trust ratio" helps stabilize training with large batch sizes.

### Trust Ratio Calculation

```mermaid
flowchart TD
    Start["Start update for\na parameter"] --> WeightCheck{"Apply weight\ndecay?"}
    WeightCheck -->|"Yes"| AddDecay["Add weight decay\nto gradient"]
    WeightCheck -->|"No"| LayerCheck
    AddDecay --> LayerCheck{"Apply layer\nadaptation?"}
    
    LayerCheck -->|"Yes"| CalcNorms["Calculate weight norm (w_norm)\nand gradient/update norm (g_norm)"]
    LayerCheck -->|"No"| UseBase["Use base learning rate\n(trust_ratio = 1.0)"]
    
    CalcNorms --> CalcTrust["Calculate trust ratio:\ntrust_ratio = eeta * w_norm / g_norm"]
    CalcTrust --> Scale["Scale learning rate:\nscaled_lr = base_lr * trust_ratio"]
    UseBase --> Update
    Scale --> Update["Apply momentum and\nupdate parameters"]
    Update --> End["End update"]
```

The trust ratio calculation is implemented differently depending on the momentum type:
- For classic momentum: The trust ratio is calculated using the weight norm and gradient norm
- For non-classic momentum: The trust ratio is calculated using the weight norm and update norm (after momentum)

Sources: [lars_optimizer.py:101-136](). [tf2/lars_optimizer.py:99-132]().

### Momentum Update Types

The LARS optimizer supports two types of momentum updates:

```mermaid
flowchart TD
    subgraph "Classic Momentum (Default)"
        C1["Calculate trust ratio first"]
        C2["Apply scaled learning rate\nto current gradient"]
        C3["Apply momentum to generate update"]
        C1 --> C2 --> C3
    end
    
    subgraph "Non-Classic ('Popular') Momentum"
        N1["Apply momentum to gradient first"]
        N2["Calculate trust ratio on momentum update"]
        N3["Apply scaled learning rate\nto momentum update"]
        N1 --> N2 --> N3
    end
```

Sources: [lars_optimizer.py:101-136](). [tf2/lars_optimizer.py:99-132]().

## Usage in SimCLR

In SimCLR, LARS is one of three optimizer options, alongside SGD with momentum and Adam. It's particularly useful for the large batch sizes typically used in contrastive learning.

### How LARS is Instantiated in SimCLR

The `get_optimizer` function in `model_util.py` creates the LARS optimizer with specific configurations:

```mermaid
flowchart TD
    Start["get_optimizer()"] --> Check{"Optimizer type?"}
    Check -->|"'lars'"| CreateLARS["Create LARSOptimizer"]
    Check -->|"'momentum'"| CreateMomentum["Create MomentumOptimizer"]
    Check -->|"'adam'"| CreateAdam["Create AdamOptimizer"]
    
    CreateLARS --> ConfigLARS["Configure with:\n- learning_rate\n- momentum\n- weight_decay\n- exclude BN, bias, head_supervised"]
    
    ConfigLARS --> TPUCheck{"Use TPU?"}
    CreateMomentum --> TPUCheck
    CreateAdam --> TPUCheck
    
    TPUCheck -->|"Yes"| WrapTPU["Wrap with CrossShardOptimizer"]
    TPUCheck -->|"No"| Return["Return optimizer"]
    
    WrapTPU --> Return
```

When LARS is used, weight decay is handled differently in SimCLR:
- For other optimizers, weight decay is applied as a separate loss term for all non-batch normalization variables
- For LARS, weight decay is handled by the optimizer itself for most parameters, with only supervised head parameters getting additional weight decay through loss terms

Sources: [model_util.py:86-106](). [model_util.py:33-50]().

## Benefits of LARS in SimCLR

LARS offers several benefits for SimCLR's training process:

1. **Enables large batch training**: SimCLR benefits from very large batch sizes (up to 4096 or more), which would be difficult to train effectively with standard optimizers.

2. **Adapts to different layer behaviors**: By using layer-wise learning rates, LARS can handle the different dynamics of early vs. late layers in deep networks.

3. **Selective regularization**: The ability to exclude certain parameter types (like batch normalization and biases) from weight decay and layer adaptation makes training more stable.

4. **Learning rate scaling**: LARS naturally handles learning rate scaling across different batch sizes, helping maintain model performance when changing batch size.

## Implementation Details

### Weight Decay and Layer Adaptation Control

The LARS optimizer provides fine-grained control over which parameters receive weight decay and layer-specific learning rates through name-based filtering:

```python
def _use_weight_decay(self, param_name):
    """Whether to use L2 weight decay for `param_name`."""
    if not self.weight_decay:
        return False
    if self.exclude_from_weight_decay:
        for r in self.exclude_from_weight_decay:
            if re.search(r, param_name) is not None:
                return False
    return True
```

The same pattern is used to control which parameters receive layer adaptation.

Sources: [lars_optimizer.py:145-161](). [tf2/lars_optimizer.py:139-157]().

### Parameter Update Logic

At the core of LARS is its parameter update logic, which computes layer-specific learning rates and applies the momentum-based update:

1. Retrieve the momentum variable for the parameter
2. Apply weight decay if needed
3. Compute the trust ratio based on weight and gradient/update norms
4. Scale the learning rate by the trust ratio
5. Apply momentum and update the parameter

The exact update equations depend on whether classic momentum is used, as shown in the diagrams above.

Sources: [lars_optimizer.py:83-143](). [tf2/lars_optimizer.py:83-137]().

## Conclusion

The LARS optimizer is a critical component in SimCLR that enables efficient training with large batch sizes. Its ability to adapt learning rates on a per-layer basis helps maintain convergence even with very large batches, which is essential for effective contrastive learning. The implementation in both TensorFlow 1.x and 2.x provides a flexible and robust optimizer that can be configured to handle various types of neural network architectures.

---

# Page: TensorFlow 1 vs TensorFlow 2 Implementation

# TensorFlow 1 vs TensorFlow 2 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model.py](model.py)
- [requirements.txt](requirements.txt)
- [run.py](run.py)
- [tf2/README.md](tf2/README.md)
- [tf2/model.py](tf2/model.py)
- [tf2/requirements.txt](tf2/requirements.txt)
- [tf2/run.py](tf2/run.py)

</details>



## Purpose and Scope

This document provides a comprehensive comparison between the TensorFlow 1 (TF1) and TensorFlow 2 (TF2) implementations within the SimCLR codebase. It outlines the architectural differences, training paradigms, and practical considerations when working with either implementation. This guide is intended for researchers and developers who need to understand the technical distinctions between the two implementations or who are migrating from the TF1 codebase to the TF2 version.

## Overview

The SimCLR repository contains two separate implementations:

1. **TensorFlow 1 Implementation**: Located in the root directory, built using TF1's Estimator API and graph-based execution
2. **TensorFlow 2 Implementation**: Located in the `tf2/` directory, built using TF2's Keras API and eager execution

These implementations share the same underlying SimCLR algorithm but differ significantly in their programming paradigms, execution models, and API usage.

```mermaid
flowchart LR
    subgraph "Repository Structure"
        root["SimCLR Repository"]
        tf1["TensorFlow 1 Implementation\n(root directory)"]
        tf2["TensorFlow 2 Implementation\n(/tf2 directory)"]
        root --> tf1
        root --> tf2
    end
```

Sources: [README.md:1-5](), [tf2/README.md:1-3]()

## Key Differences at a Glance

The following table summarizes the main technical differences between the implementations:

| Feature | TensorFlow 1 Implementation | TensorFlow 2 Implementation |
|---------|---------------------------|---------------------------|
| **Core API** | Estimator API | Keras API |
| **Execution Model** | Graph Mode | Eager Execution |
| **Training Loop** | Estimator-based | Custom training loop with GradientTape |
| **Distribution Strategy** | TPUEstimator | tf.distribute.Strategy |
| **GPU Support** | Limited to single GPU | Multi-GPU support via MirroredStrategy |
| **Model Definition** | Custom model function | Subclassing tf.keras.Model |
| **Input Pipeline** | tf.data with input_fn | tf.data with tf.distribute integration |
| **Primary Files** | run.py, model.py | tf2/run.py, tf2/model.py |
| **TensorFlow Version** | 1.15.4 | 2.x |

Sources: [README.md:61-69](), [tf2/README.md:43-54](), [requirements.txt:1-4](), [tf2/requirements.txt:1-2]()

## Architecture Comparison

```mermaid
flowchart TB
    subgraph "TF1 Implementation"
        direction LR
        tf1_run["run.py\n(Main Entry)"]
        tf1_model["model.py\n(model_fn)"]
        tf1_estimator["TPUEstimator"]
        tf1_input["data_lib.build_input_fn"]
        tf1_dist["TPUEstimator Distribution"]
        
        tf1_run --> tf1_model
        tf1_model --> tf1_estimator
        tf1_run --> tf1_input
        tf1_input --> tf1_estimator
        tf1_estimator --> tf1_dist
    end
    
    subgraph "TF2 Implementation"
        direction LR
        tf2_run["tf2/run.py\n(Main Entry)"]
        tf2_model["tf2/model.py\n(tf.keras.Model)"]
        tf2_tape["GradientTape\nTraining Loop"]
        tf2_input["data_lib.build_distributed_dataset"]
        tf2_dist["tf.distribute.Strategy"]
        
        tf2_run --> tf2_model
        tf2_run --> tf2_tape
        tf2_run --> tf2_input
        tf2_input --> tf2_dist
        tf2_model --> tf2_tape
        tf2_tape --> tf2_dist
    end
```

Sources: [run.py:363-450](), [tf2/run.py:466-671](), [model.py:35-225](), [tf2/model.py:228-280]()

## Training Pipeline Comparison

### TensorFlow 1 Training Pipeline

```mermaid
flowchart TB
    subgraph "TF1 Training Pipeline"
        direction TB
        tf1_start["Entry Point: run.py main()"]
        tf1_model_fn["Build model_fn"]
        tf1_estimator["Create TPUEstimator"]
        tf1_input["Build input_fn"]
        tf1_train["estimator.train()"]
        tf1_eval["estimator.evaluate()"]
        tf1_hubmodule["Export TF-Hub Module"]
        
        tf1_start --> tf1_model_fn
        tf1_model_fn --> tf1_estimator
        tf1_start --> tf1_input
        tf1_estimator --> tf1_train
        tf1_train --> tf1_eval
        tf1_eval --> tf1_hubmodule
    end
```

In the TensorFlow 1 implementation:

1. The training pipeline is built using `TPUEstimator` and follows a graph-based execution model
2. Model construction happens through `model_lib.build_model_fn` which returns a function used by the estimator
3. Input pipeline is defined with `data_lib.build_input_fn` 
4. Execution is handled internally by the Estimator API
5. After training, models are exported as TensorFlow Hub modules

Key code paths:
- Main entry point: [run.py:363-450]()
- Model function builder: [model.py:35-225]()
- Training execution: [run.py:437-439]()
- Evaluation function: [run.py:308-360]()

Sources: [run.py:363-450](), [model.py:35-225](), [run.py:248-306]()

### TensorFlow 2 Training Pipeline

```mermaid
flowchart TB
    subgraph "TF2 Training Pipeline"
        direction TB
        tf2_start["Entry Point: tf2/run.py main()"]
        tf2_strategy["Create Distribution Strategy"]
        tf2_model["Create Model(num_classes)"]
        tf2_dataset["Build distributed_dataset"]
        tf2_optimizer["Create optimizer"]
        tf2_loop["Custom training loop with GradientTape"]
        tf2_metrics["Log metrics with tf.summary"]
        tf2_savedmodel["Export SavedModel"]
        
        tf2_start --> tf2_strategy
        tf2_strategy --> tf2_model
        tf2_start --> tf2_dataset
        tf2_start --> tf2_optimizer
        tf2_model & tf2_dataset & tf2_optimizer --> tf2_loop
        tf2_loop --> tf2_metrics
        tf2_metrics --> tf2_savedmodel
    end
```

In the TensorFlow 2 implementation:

1. The training pipeline uses eager execution with a custom training loop
2. Model is built by subclassing `tf.keras.Model`
3. Distribution strategy is created explicitly via `tf.distribute.Strategy`
4. Training loop is implemented explicitly using `tf.GradientTape`
5. After training, models are exported as SavedModel format

Key code paths:
- Main entry point: [tf2/run.py:466-671]()
- Model class: [tf2/model.py:228-280]()
- Custom training loop: [tf2/run.py:557-623]()
- SavedModel export: [tf2/run.py:287-306]()

Sources: [tf2/run.py:466-671](), [tf2/model.py:228-280](), [tf2/run.py:557-623](), [tf2/run.py:287-306]()

## Model Implementation Differences

### TensorFlow 1 Model Structure

In TF1, the model is defined through a model function that is passed to the Estimator:

```mermaid
flowchart LR
    subgraph "TF1 Model Structure"
        direction TB
        tf1_model_fn["model_fn()"]
        tf1_base["base_model (ResNet)"]
        tf1_proj["projection_head"]
        tf1_sup["supervised_head"]
        tf1_loss["contrastive_loss + supervised_loss"]
        tf1_opt["optimizer"]
        
        tf1_model_fn --> tf1_base
        tf1_base --> tf1_proj
        tf1_base --> tf1_sup
        tf1_proj & tf1_sup --> tf1_loss
        tf1_loss --> tf1_opt
    end
```

The TF1 implementation uses:
- A model function builder that returns a function compatible with `TPUEstimator`
- Model components are constructed imperatively inside the model function
- Different code paths for pretraining and fine-tuning based on `FLAGS.train_mode`
- Graph-based variable collections for controlling which variables to train

Sources: [model.py:35-225](), [run.py:415-419]()

### TensorFlow 2 Model Structure

In TF2, the model is defined using Keras subclassing:

```mermaid
flowchart LR
    subgraph "TF2 Model Structure"
        direction TB
        tf2_model["Model class (tf.keras.Model)"]
        tf2_resnet["ResNet (self.resnet_model)"]
        tf2_projhead["ProjectionHead class"]
        tf2_suphead["SupervisedHead class"]
        tf2_call["__call__ method"]
        
        tf2_model --> tf2_resnet
        tf2_model --> tf2_projhead
        tf2_model --> tf2_suphead
        tf2_resnet & tf2_projhead & tf2_suphead --> tf2_call
    end
```

The TF2 implementation uses:
- Object-oriented design with Keras model subclassing
- Separate classes for model components (ProjectionHead, SupervisedHead)
- Model components are composed within the Model class
- Clean separation of pretraining and fine-tuning logic in the `__call__` method

Sources: [tf2/model.py:157-280](), [tf2/model.py:119-155](), [tf2/model.py:216-226]()

## Distribution Strategy Differences

```mermaid
flowchart TB
    subgraph "TF1 Distribution (TPUEstimator)"
        tf1_dist_start["TPUClusterResolver"]
        tf1_runconfig["TPURunConfig"]
        tf1_estimator["TPUEstimator"]
        tf1_train["estimator.train()"]
        
        tf1_dist_start --> tf1_runconfig
        tf1_runconfig --> tf1_estimator
        tf1_estimator --> tf1_train
    end
    
    subgraph "TF2 Distribution (Strategy API)"
        tf2_dist_start["TPUClusterResolver\nor MirroredStrategy"]
        tf2_scope["strategy.scope()"]
        tf2_dataset["build_distributed_dataset"]
        tf2_run["strategy.run(single_step, args)"]
        
        tf2_dist_start --> tf2_scope
        tf2_scope --> tf2_dataset
        tf2_scope --> tf2_run
    end
```

### TensorFlow 1 Distribution

- Uses TPUEstimator for distribution
- Cannot easily support multi-GPU training (limited to single GPU)
- Distribution logic is handled internally by the Estimator
- TPU-specific configuration through TPUConfig and TPURunConfig

Sources: [run.py:391-419](), [README.md:66-67]()

### TensorFlow 2 Distribution

- Uses tf.distribute.Strategy API
- Supports both TPUs (TPUStrategy) and multiple GPUs (MirroredStrategy)
- Explicit distribution logic using strategy.scope() and strategy.run()
- More flexible and transparent distribution mechanisms

Sources: [tf2/run.py:490-508](), [tf2/README.md:47-49](), [tf2/run.py:626-638]()

## Input Pipeline Differences

Although both implementations use TensorFlow Datasets (TFDS) for data loading, there are significant differences in how the input pipelines are constructed:

### TensorFlow 1 Input Pipeline

- Uses `data_lib.build_input_fn` which returns a function for the Estimator
- Input pipeline operates in graph mode
- Preprocessing is defined within the input function
- Data augmentation is applied during graph execution

### TensorFlow 2 Input Pipeline

- Uses `data_lib.build_distributed_dataset` which returns a distributed dataset
- Input pipeline operates in eager mode
- Integration with tf.distribute for sharding and distribution
- Data augmentation can leverage eager execution benefits

Sources: [run.py:427-428](), [tf2/run.py:525-526]()

## Checkpoint and Model Saving

```mermaid
flowchart LR
    subgraph "TF1 Model Export"
        tf1_ckpt["Estimator Checkpoints"]
        tf1_hub["TF-Hub Module"]
        tf1_signature["Hub Signatures"]
        
        tf1_ckpt --> tf1_hub
        tf1_hub --> tf1_signature
    end
    
    subgraph "TF2 Model Export"
        tf2_ckpt["tf.train.Checkpoint"]
        tf2_manager["CheckpointManager"]
        tf2_saved["SavedModel"]
        
        tf2_ckpt --> tf2_manager
        tf2_manager --> tf2_saved
    end
```

### TensorFlow 1 Export

- Saves models using the estimator's checkpoint mechanism
- Exports models as TensorFlow Hub modules
- Exports signatures for different use cases (training/inference)

Sources: [run.py:248-306]()

### TensorFlow 2 Export

- Uses tf.train.Checkpoint and CheckpointManager
- Exports models in the SavedModel format
- Simpler signature mechanism through the @tf.function decorator

Sources: [tf2/run.py:287-306](), [tf2/run.py:263-281]()

## Practical Considerations

### Code Migration Considerations

When migrating from TF1 to TF2 implementation, consider:

1. **Execution Model**: Transition from graph-based to eager execution
2. **API Changes**: Move from Estimator to Keras Model + custom training loops
3. **Distribution Strategy**: TPUEstimator to tf.distribute.Strategy
4. **Model Definition**: Function-based to class-based model definitions

### Running on Different Hardware

- **TF1 Implementation**:
  - TPUs: Fully supported through TPUEstimator
  - Single GPU: Supported but requires `--use_tpu=False`
  - Multiple GPUs: Not directly supported

- **TF2 Implementation**:
  - TPUs: Fully supported through TPUStrategy
  - Single GPU: Fully supported
  - Multiple GPUs: Supported through MirroredStrategy

Sources: [README.md:64-67](), [tf2/README.md:45-49]()

### Converting Checkpoints

The TF2 implementation includes converted checkpoints from the TF1 models:

- TF1 checkpoints are exported as TF-Hub modules
- TF2 converted models are saved in the SavedModel format

Sources: [tf2/README.md:14-28]()

## Feature Differences

Some features are implemented differently or have additional capabilities in the TF2 version:

- **Linear evaluation while pretraining**: In TF2, there's an option to perform linear evaluation alongside pretraining using `--lineareval_while_pretraining=True`
- **Model visualization**: TF2 provides better integration with TensorBoard for model visualization
- **Metrics tracking**: TF2 uses Keras metrics for more standardized metrics tracking

Sources: [tf2/run.py:110-111](), [tf2/model.py:272-278](), [tf2/run.py:647-658]()

## Conclusion

The SimCLR repository provides two complete implementations of the same algorithm, catering to different TensorFlow ecosystems. The TF1 implementation uses the Estimator API with graph-based execution, while the TF2 implementation adopts the modern Keras API with eager execution.

The TF2 implementation offers several advantages including:
- More intuitive, object-oriented coding style
- Better support for multiple GPUs
- More flexible training loop with explicit control
- Better integration with the TensorFlow ecosystem
- Easier debugging through eager execution

However, both implementations achieve the same results and can be used depending on your existing codebase and familiarity with the respective TensorFlow versions.

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/finetuning.ipynb](colabs/finetuning.ipynb)
- [colabs/load_and_inference.ipynb](colabs/load_and_inference.ipynb)
- [requirements.txt](requirements.txt)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This page provides practical examples and workflows for using the SimCLR framework. It covers how to utilize pre-trained models for inference, fine-tuning, and integration with custom datasets. The examples include both TensorFlow 1.x and TensorFlow 2.x implementations.

For details about the model architecture, see [Model Architecture](#2). For information about the training pipeline, see [Training Pipeline](#4).

## Pre-trained Models Overview

SimCLR provides pre-trained models for both SimCLRv1 and SimCLRv2, with various configurations available. These models can be accessed as checkpoints, TF1 Hub modules, or TF2 SavedModels.

### Available Models

#### SimCLRv2 Models

| Depth | Width | SK | Parameters (M) | F-T (1%) | F-T (10%) | F-T (100%) | Linear eval | Supervised |
|------:|------:|---:|---------------:|---------:|----------:|-----------:|------------:|----------:|
| 50    | 1X    | No  | 24            | 57.9     | 68.4      | 76.3       | 71.7        | 76.6      |
| 50    | 1X    | Yes | 35            | 64.5     | 72.1      | 78.7       | 74.6        | 78.5      |
| 50    | 2X    | No  | 94            | 66.3     | 73.9      | 79.1       | 75.6        | 77.8      |
| 152   | 3X    | Yes | 795           | 74.9     | 80.1      | 83.1       | 79.8        | 80.5      |

#### SimCLRv1 Models

| Model          | ImageNet Top-1 |
|----------------|---------------:|
| ResNet50 (1x)  | 69.1           |
| ResNet50 (2x)  | 74.2           |
| ResNet50 (4x)  | 76.6           |

Sources: [README.md:1-62]()/[tf2/README.md:1-42]()

### Model Storage Locations

```
# SimCLRv2 checkpoints
gs://simclr-checkpoints/simclrv2/pretrained           # Pre-trained models with linear eval head
gs://simclr-checkpoints/simclrv2/finetuned_1pct       # Fine-tuned models on 1% of labels
gs://simclr-checkpoints/simclrv2/finetuned_10pct      # Fine-tuned models on 10% of labels
gs://simclr-checkpoints/simclrv2/finetuned_100pct     # Fine-tuned models on 100% of labels
gs://simclr-checkpoints/simclrv2/supervised           # Supervised models with the same architectures

# TF2 SavedModels
gs://simclr-checkpoints-tf2/simclrv2/pretrained       # Pre-trained models with linear eval head
gs://simclr-checkpoints-tf2/simclrv2/finetuned_1pct   # Fine-tuned models on 1% of labels
gs://simclr-checkpoints-tf2/simclrv2/finetuned_10pct  # Fine-tuned models on 10% of labels
gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct # Fine-tuned models on 100% of labels
```

Sources: [README.md:35-44]()/[tf2/README.md:18-26]()

## Loading Pre-trained Models

There are several ways to load and use pre-trained SimCLR models, depending on your TensorFlow version and use case.

### Model Loading Workflows

```mermaid
graph TB
    subgraph "SimCLR Model Sources"
        Checkpoint["Pre-trained Checkpoint"]
        HubModuleTF1["TF1 Hub Module"]
        SavedModelTF2["TF2 SavedModel"]
    end
    
    subgraph "Loading Methods"
        LoadCheckpoint["checkpoint = tf.train.load_checkpoint()"]
        LoadHubModuleTF1["module = hub.Module()"]
        LoadSavedModelTF2["model = tf.saved_model.load()"]
    end
    
    subgraph "Usage Scenarios"
        FeatureExtract["Feature Extraction"]
        LinearEval["Linear Evaluation"]
        FineTune["Fine-tuning"]
    end
    
    Checkpoint --> LoadCheckpoint
    HubModuleTF1 --> LoadHubModuleTF1
    SavedModelTF2 --> LoadSavedModelTF2
    
    LoadCheckpoint --> FeatureExtract & LinearEval & FineTune
    LoadHubModuleTF1 --> FeatureExtract & LinearEval & FineTune
    LoadSavedModelTF2 --> FeatureExtract & LinearEval & FineTune
```

Sources: [colabs/load_and_inference.ipynb:377-399]()/[colabs/finetuning.ipynb:807-809]()

### Loading a Checkpoint

```python
# Load checkpoint and count parameters
checkpoint_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/'
checkpoint = tf.train.load_checkpoint(checkpoint_path)

# Optionally, you can count parameters or inspect variables
def count_params(checkpoint, excluding_vars=[], verbose=True):
    vdict = checkpoint.get_variable_to_shape_map()
    cnt = 0
    for name, shape in vdict.items():
        skip = False
        for evar in excluding_vars:
            if re.search(evar, name):
                skip = True
        if skip:
            continue
        if verbose:
            print(name, shape)
        cnt += np.prod(shape)
    cnt = cnt / 1e6
    print(f"Total number of parameters: {cnt:.2f}M")
    return cnt

# Count parameters, excluding certain variables
_ = count_params(checkpoint, excluding_vars=['global_step', "Momentum", 'ema', 'memory', 'head'], verbose=False)
```

Sources: [colabs/load_and_inference.ipynb:377-399]()

### Loading a TF1 Hub Module

```python
import tensorflow.compat.v1 as tf
tf.disable_eager_execution()
import tensorflow_hub as hub

# Load pre-trained model from hub
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)

# Use the module with input data
features = module(inputs=images, signature="default", as_dict=True)

# Available outputs in the features dictionary
# 'default' or 'final_avg_pool': [batch_size, 2048] representation
# 'logits_sup': [batch_size, 1000] supervised classification logits
# 'initial_max_pool', 'block_group1/2/3/4': intermediate representations
```

Sources: [colabs/load_and_inference.ipynb:1022-1027]()/[colabs/finetuning.ipynb:807-809]()

### Loading a TF2 SavedModel

```python
import tensorflow as tf

# Load the SavedModel
model_path = "gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct/r50_1x_sk0/saved_model/"
saved_model = tf.saved_model.load(model_path)

# Use the model
def get_features(image_batch):
    # The model can be called directly
    outputs = saved_model(image_batch, trainable=False)
    # Access different outputs
    features = outputs['final_avg_pool']  # Representations
    logits = outputs['logits_sup']        # Classification logits
    return features, logits
```

Sources: [tf2/README.md:99-139]()

## Inference with Pre-trained Models

Once you've loaded a pre-trained model, you can use it for inference. This section demonstrates how to preprocess images, extract features, and classify images.

### Inference Pipeline

```mermaid
graph LR
    subgraph "Input Preparation"
        InputImage["Input Image"]
        Preprocess["preprocess_image(image, 224, 224)"]
    end
    
    subgraph "Model Inference"
        ModuleLoad["module = hub.Module(hub_path)"]
        Features["features = module(image)"]
    end
    
    subgraph "Output Processing"
        Representation["representation = features['final_avg_pool']"]
        Logits["logits = features['logits_sup']"]
        Prediction["prediction = tf.argmax(logits)"]
    end
    
    InputImage --> Preprocess
    Preprocess --> ModuleLoad
    ModuleLoad --> Features
    Features --> Representation
    Features --> Logits
    Logits --> Prediction
```

Sources: [colabs/load_and_inference.ipynb:899-918]()/[colabs/load_and_inference.ipynb:1022-1027]()

### Image Preprocessing

```python
def preprocess_image(image, height, width, is_training=False,
                     color_distort=True, test_crop=True):
    """Preprocesses the given image.
    Args:
        image: `Tensor` representing an image of arbitrary size.
        height: Height of output image.
        width: Width of output image.
        is_training: `bool` for whether the preprocessing is for training.
        color_distort: whether to apply the color distortion.
        test_crop: whether or not to extract a central crop of the images
            (as for standard ImageNet evaluation) during the evaluation.
    Returns:
        A preprocessed image `Tensor` of range [0, 1].
    """
    image = tf.image.convert_image_dtype(image, dtype=tf.float32)
    if is_training:
        return preprocess_for_train(image, height, width, color_distort)
    else:
        return preprocess_for_eval(image, height, width, test_crop)
```

Sources: [colabs/load_and_inference.ipynb:899-918]()

### Example: Inference with TensorFlow Flowers Dataset

```python
# Load and preprocess dataset
batch_size = 5
dataset_name = 'tf_flowers'

tfds_dataset, tfds_info = tfds.load(
    dataset_name, split='train', with_info=True)
num_images = tfds_info.splits['train'].num_examples
num_classes = tfds_info.features['label'].num_classes

def _preprocess(x):
    x['image'] = preprocess_image(
        x['image'], 224, 224, is_training=False, color_distort=False)
    return x

dataset = tfds_dataset.map(_preprocess).batch(batch_size)
x = tf.data.make_one_shot_iterator(dataset).get_next()

# Load model and perform inference
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)
key = module(inputs=x['image'], signature="default", as_dict=True)
logits_t = key['logits_sup'][:, :]

# Classification
with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    image, logits, labels = sess.run([x['image'], logits_t, x['label']])
    predictions = np.argmax(logits, axis=1)
    
    # Map predictions to class names
    tf_flowers_labels = ['dandelion', 'daisy', 'tulips', 'sunflowers', 'roses']
    for i in range(batch_size):
        true_label = tf_flowers_labels[labels[i]]
        pred_label = tf_flowers_labels[predictions[i]]
        print(f"Image {i}: True: {true_label}, Predicted: {pred_label}")
```

Sources: [colabs/load_and_inference.ipynb:944-960]()/[colabs/load_and_inference.ipynb:1022-1027]()/[colabs/finetuning.ipynb:998-1006]()

## Fine-tuning Examples

SimCLR models can be fine-tuned on labeled data. You can fine-tune just the linear head or the entire network, depending on your needs.

### Fine-tuning Workflow

```mermaid
graph TB
    subgraph "Pre-trained Models"
        SimCLR["SimCLR Pre-trained Model"]
    end
    
    subgraph "Fine-tuning Options"
        LinearHead["Linear Head Only: --fine_tune_after_block=4"]
        FullNetwork["Full Network: --fine_tune_after_block=-1"]
    end
    
    subgraph "Dataset Options"
        Full["100% Labels: --dataset=imagenet2012"]
        Partial10["10% Labels: --dataset=imagenet2012_subset/10pct"]
        Partial1["1% Labels: --dataset=imagenet2012_subset/1pct"]
    end
    
    subgraph "Training Configuration"
        Optimizer["--optimizer=lars/momentum"]
        LearningRate["--learning_rate=0.005/0.1"]
        BatchSize["--train_batch_size=1024/512"]
    end
    
    SimCLR --> LinearHead & FullNetwork
    LinearHead & FullNetwork --> Full & Partial10 & Partial1
    Full & Partial10 & Partial1 --> Optimizer & LearningRate & BatchSize
```

Sources: [README.md:111-144]()/[README.md:154-166]()

### Linear Head Fine-tuning (Single GPU)

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=0.0 \
  --train_epochs=100 --train_batch_size=512 --warmup_epochs=0 \
  --dataset=cifar10 --image_size=32 --eval_split=test --resnet_depth=18 \
  --checkpoint=/tmp/simclr_test --model_dir=/tmp/simclr_test_ft --use_tpu=False
```

Sources: [README.md:111-144]()

### Linear Head Fine-tuning (Cloud TPU)

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=4 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head)' \
  --global_bn=False --optimizer=momentum --learning_rate=0.1 --weight_decay=1e-6 \
  --train_epochs=90 --train_batch_size=4096 --warmup_epochs=0 \
  --dataset=imagenet2012 --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR --checkpoint=$CHKPT_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0
```

Sources: [README.md:111-144]()

### Full Network Fine-tuning (1% of labels)

```bash
python run.py --mode=train_then_eval --train_mode=finetune \
  --fine_tune_after_block=-1 --zero_init_logits_layer=True \
  --variable_schema='(?!global_step|(?:.*/|^)Momentum|head_supervised)' \
  --global_bn=True --optimizer=lars --learning_rate=0.005 \
  --learning_rate_scaling=sqrt --weight_decay=0 \
  --train_epochs=60 --train_batch_size=1024 --warmup_epochs=0 \
  --dataset=imagenet2012_subset/1pct --image_size=224 --eval_split=validation \
  --data_dir=$DATA_DIR --model_dir=$MODEL_DIR --checkpoint=$CHKPT_DIR \
  --use_tpu=True --tpu_name=$TPU_NAME --train_summary_steps=0 \
  --num_proj_layers=3 --ft_proj_selector=1
```

Sources: [README.md:154-166]()

### Fine-tuning Example with TF2

```python
class Model(tf.keras.Model):
  def __init__(self, path):
    super(Model, self).__init__()
    # Load a pretrained SimCLR model
    self.saved_model = tf.saved_model.load(path)
    # Linear head
    self.dense_layer = tf.keras.layers.Dense(units=num_classes,
        name="head_supervised_new")
    self.optimizer = tf.keras.optimizers.SGD(learning_rate=0.1, momentum=0.9)

  def call(self, x):
    with tf.GradientTape() as tape:
      # Use `trainable=False` since we do not wish to update batch norm
      # statistics of the loaded model. If fine-tuning everything, set this to True.
      outputs = self.saved_model(x['image'], trainable=False)
      logits_t = self.dense_layer(outputs['final_avg_pool'])
      loss_t = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits(
        labels = tf.one_hot(x['label'], num_classes), logits=logits_t))
      dense_layer_weights = self.dense_layer.trainable_weights
      print('Variables to train:', dense_layer_weights)
      # Note: We only compute gradients wrt the linear head. To fine-tune all
      # weights use self.trainable_weights instead.
      grads = tape.gradient(loss_t, dense_layer_weights)
      self.optimizer.apply_gradients(zip(grads, dense_layer_weights))
    return loss_t, x["image"], logits_t, x["label"]

model = Model("gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct/r50_1x_sk0/saved_model/")

# Use tf.function to speed up training
@tf.function
def train_step(x):
  return model(x)
  
ds = build_dataset(...)
iterator = iter(ds)
for _ in range(num_steps):
  train_step(next(iterator))
```

Sources: [tf2/README.md:99-139]()

### Example: Fine-tuning with TensorFlow Flowers Dataset

```python
# Load dataset and preprocess
batch_size = 64
dataset_name = 'tf_flowers'

tfds_dataset, tfds_info = tfds.load(
    dataset_name, split='train', with_info=True)
num_images = tfds_info.splits['train'].num_examples
num_classes = tfds_info.features['label'].num_classes

def _preprocess(x):
  x['image'] = preprocess_image(
      x['image'], 224, 224, is_training=False, color_distort=False)
  return x
x = tfds_dataset.map(_preprocess).batch(batch_size)
x = tf.data.make_one_shot_iterator(x).get_next()

# Load the base network and set it to non-trainable (for speedup fine-tuning)
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)
key = module(inputs=x['image'], signature="default", as_dict=True)

# Attach a trainable linear layer to adapt for the new task
with tf.variable_scope('head_supervised_new', reuse=tf.AUTO_REUSE):
  logits_t = tf.layers.dense(inputs=key['final_avg_pool'], units=num_classes)
loss_t = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits_v2(
    labels=tf.one_hot(x['label'], num_classes), logits=logits_t))

# Setup optimizer and training op
optimizer = LARSOptimizer(
    learning_rate,
    momentum=momentum,
    weight_decay=weight_decay,
    exclude_from_weight_decay=['batch_normalization', 'bias', 'head_supervised'])
variables_to_train = tf.trainable_variables() 
train_op = optimizer.minimize(
    loss_t, global_step=tf.train.get_or_create_global_step(),
    var_list=variables_to_train)
```

Sources: [colabs/finetuning.ipynb:785-828]()/[colabs/finetuning.ipynb:956-974]()

## Using SimCLR with Custom Datasets

SimCLR models can be applied to custom datasets for feature extraction, linear evaluation, or fine-tuning.

### Custom Dataset Workflow

```mermaid
graph TB
    subgraph "Data Pipeline"
        CustomDataset["Custom Dataset"]
        DataLoader["tfds.load() or tf.data.Dataset"]
        Preprocessor["preprocess_image()"]
        BatchProcess["dataset.batch()"]
    end
    
    subgraph "Model Application"
        LoadModel["Load SimCLR Model"]
        FeatureExtraction["Extract Features"]
        LinearClassifier["Linear Classifier"]
    end
    
    subgraph "Training and Evaluation"
        TrainClassifier["Train Classifier"]
        EvaluateModel["Evaluate Model"]
    end
    
    CustomDataset --> DataLoader --> Preprocessor --> BatchProcess
    BatchProcess --> LoadModel --> FeatureExtraction --> LinearClassifier
    LinearClassifier --> TrainClassifier --> EvaluateModel
```

Sources: [colabs/load_and_inference.ipynb:944-960]()/[colabs/finetuning.ipynb:767-782]()

### Example: Creating a Custom Dataset Pipeline

```python
import tensorflow_datasets as tfds

# Option 1: Use an existing dataset from TFDS
dataset_name = 'tf_flowers'  # or your custom dataset
tfds_dataset, tfds_info = tfds.load(
    dataset_name, split='train', with_info=True)
num_classes = tfds_info.features['label'].num_classes

# Option 2: Create a dataset from files
def get_dataset_from_files(file_pattern, batch_size):
    def _parse_function(filename):
        image_string = tf.io.read_file(filename)
        image = tf.image.decode_jpeg(image_string, channels=3)
        # Extract label from filename or other sources
        # ...
        return {'image': image, 'label': label}
    
    filenames = tf.data.Dataset.list_files(file_pattern)
    dataset = filenames.map(_parse_function)
    return dataset

# Preprocessing function for either option
def _preprocess(x):
    x['image'] = preprocess_image(
        x['image'], 224, 224, is_training=False, color_distort=False)
    return x

# Create the final dataset
dataset = tfds_dataset.map(_preprocess).batch(batch_size)
```

Sources: [colabs/load_and_inference.ipynb:944-960]()/[colabs/finetuning.ipynb:767-782]()

### Example: Feature Extraction from Custom Dataset

```python
# Load model
hub_path = 'gs://simclr-checkpoints/simclrv2/pretrained/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)

# Extract features
features_dataset = []
labels_dataset = []

with tf.Session() as sess:
    sess.run(tf.global_variables_initializer())
    iterator = tf.data.make_one_shot_iterator(dataset)
    next_batch = iterator.get_next()
    
    try:
        while True:
            batch = sess.run(next_batch)
            features = sess.run(
                module(batch['image'], signature="default", as_dict=True)['final_avg_pool'])
            features_dataset.append(features)
            labels_dataset.append(batch['label'])
    except tf.errors.OutOfRangeError:
        pass

# Concatenate all batches
features_all = np.concatenate(features_dataset, axis=0)
labels_all = np.concatenate(labels_dataset, axis=0)

# Train a classifier on the extracted features
# For example, using scikit-learn:
from sklearn.linear_model import LogisticRegression
classifier = LogisticRegression(random_state=0, max_iter=1000)
classifier.fit(features_all, labels_all)
```

Sources: [colabs/load_and_inference.ipynb:1022-1027]()/[colabs/finetuning.ipynb:807-809]()

---

# Page: Inference with Pretrained Models

# Inference with Pretrained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This document explains how to load and use pretrained SimCLR models for inference tasks, including image classification and feature extraction. For information about fine-tuning these models on custom datasets, see [Fine-tuning Examples](#6.2).

## Available Pretrained Models

SimCLR provides pretrained models in TensorFlow 2 SavedModel format, converted from the original TensorFlow 1.x checkpoints.

### SimCLRv1 Models

| Model | Width | ImageNet Top-1 | SavedModel Path |
|-------|-------|----------------|-----------------|
| ResNet-50 | 1× | 69.1% | gs://simclr-checkpoints-tf2/simclrv1/pretrain/1x |
| ResNet-50 | 2× | 74.2% | gs://simclr-checkpoints-tf2/simclrv1/pretrain/2x |
| ResNet-50 | 4× | 76.6% | gs://simclr-checkpoints-tf2/simclrv1/pretrain/4x |

**Note**: For SimCLRv1 checkpoints, the projection head is not available.

Sources: [tf2/README.md:31-40]()

### SimCLRv2 Models

Multiple variants of SimCLRv2 models are available:

1. **Pretrained models with linear evaluation head**:
   - `gs://simclr-checkpoints-tf2/simclrv2/pretrained`

2. **Fine-tuned models**:
   - On 1% of labels: `gs://simclr-checkpoints-tf2/simclrv2/finetuned_1pct`
   - On 10% of labels: `gs://simclr-checkpoints-tf2/simclrv2/finetuned_10pct`
   - On 100% of labels: `gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct`

3. **Supervised models** with the same architectures:
   - `gs://simclr-checkpoints-tf2/simclrv2/supervised`

4. **Distilled/self-trained models** (after fine-tuning):
   - `gs://simclr-checkpoints-tf2/simclrv2/distill_1pct`
   - `gs://simclr-checkpoints-tf2/simclrv2/distill_10pct`

Sources: [tf2/README.md:14-26]()

## Model Architecture for Inference

The following diagram shows the components accessible when loading a SimCLR pretrained model for inference:

```mermaid
flowchart TD
    Input["Input Image"] --> Preprocessing["Image Preprocessing"]
    Preprocessing --> ResNetBackbone["ResNet Backbone"]
    ResNetBackbone --> FinalAvgPool["final_avg_pool"]
    FinalAvgPool --> SupervisedHead["Supervised Head"]
    SupervisedHead --> LogitsSup["logits_sup"]
    
    ResNetBackbone -- "Intermediate Layers" --> InitialMaxPool["initial_max_pool"]
    ResNetBackbone -- "Intermediate Layers" --> Block1["block_group1"]
    ResNetBackbone -- "Intermediate Layers" --> Block2["block_group2"]
    ResNetBackbone -- "Intermediate Layers" --> Block3["block_group3"]
    ResNetBackbone -- "Intermediate Layers" --> Block4["block_group4"]
```

Sources: [tf2/README.md:42]()

## Loading Models for Inference

The pretrained models are available as TensorFlow SavedModel format, which can be loaded using `tf.saved_model.load()`:

```mermaid
flowchart LR
    LoadModel["Load SavedModel\ntf.saved_model.load()"] --> ModelObject["SavedModel Object"]
    ModelObject --> LogitsSup["logits_sup\n(Classification Logits)"]
    ModelObject --> FinalAvgPool["final_avg_pool\n(Feature Representation)"]
    ModelObject --> IntermediateLayers["Intermediate Layers\n(block_group1, block_group2, etc.)"]
```

Sources: [tf2/README.md:100-105]()

## Basic Inference Example

Here's how to load a pretrained model and perform inference for image classification:

1. **Load the model**:
```python
import tensorflow as tf

# Load a pretrained SimCLR model
model_path = "gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct/r50_1x_sk0/saved_model/"
saved_model = tf.saved_model.load(model_path)
```

2. **Prepare the input image**:
```python
# Your image preprocessing code
# - Resize to 224x224 (model's expected input size)
# - Apply appropriate normalization
# - Batch dimension may be required
```

3. **Run inference**:
```python
outputs = saved_model(image_tensor)
logits = outputs['logits_sup']  # For classification
features = outputs['final_avg_pool']  # For feature extraction
```

4. **Process the results**:
```python
# For classification
probabilities = tf.nn.softmax(logits, axis=-1)
predicted_class = tf.argmax(probabilities, axis=-1)
```

Sources: [tf2/README.md:100-139]()

## Feature Extraction for Downstream Tasks

One of the primary uses of pretrained SimCLR models is extracting features for downstream tasks:

```python
# Load the model
model_path = "gs://simclr-checkpoints-tf2/simclrv2/pretrained/r50_1x_sk0/saved_model/"
model = tf.saved_model.load(model_path)

# Extract features
outputs = model(preprocessed_images)
features = outputs['final_avg_pool']  # Shape: [batch_size, feature_dimension]

# These features can be used for:
# - Training a linear classifier
# - k-nearest neighbors
# - Clustering
# - Other custom tasks
```

Sources: [tf2/README.md:42](), [tf2/README.md:100-139]()

## Model Output Structure

When performing inference with a SimCLR SavedModel, the outputs include:

| Output Key | Description | Usage |
|------------|-------------|-------|
| `logits_sup` | Supervised classification logits for ImageNet 1000 categories | Direct classification |
| `final_avg_pool` | Final representation before classification head | Feature extraction |
| `initial_max_pool` | Output of initial max pooling layer | Low-level features |
| `block_group1` | Output of first ResNet block | Intermediate features |
| `block_group2` | Output of second ResNet block | Intermediate features |
| `block_group3` | Output of third ResNet block | Intermediate features |
| `block_group4` | Output of fourth ResNet block | High-level features |

Sources: [tf2/README.md:42]()

## Creating a Custom Model Wrapper

You can wrap the SavedModel in a custom model for easier integration with your workflow:

```python
class Model(tf.keras.Model):
  def __init__(self, path):
    super(Model, self).__init__()
    # Load a pretrained SimCLR model
    self.saved_model = tf.saved_model.load(path)
    
  def call(self, x):
    # Use `trainable=False` since we're only doing inference
    outputs = self.saved_model(x, trainable=False)
    # You can return specific outputs based on your needs
    return {
      'features': outputs['final_avg_pool'],
      'logits': outputs['logits_sup']
    }

model = Model("gs://simclr-checkpoints-tf2/simclrv2/finetuned_100pct/r50_1x_sk0/saved_model/")

# Optional: Use tf.function for faster inference
@tf.function
def inference(x):
  return model(x)
```

Sources: [tf2/README.md:100-139]()

## Best Practices for Inference

1. **Model Selection**:
   - For classification: Use SimCLRv2 fine-tuned models
   - For feature extraction: Use pretrained models (with or without fine-tuning)
   - For best performance: Use models with larger width multipliers (2× or 4×)

2. **Image Preprocessing**:
   - Resize images to 224×224 pixels
   - Apply standard ResNet preprocessing (normalization)

3. **Performance Optimization**:
   - Use batching to process multiple images at once
   - Apply `@tf.function` decorator to optimize execution
   - Set `trainable=False` when only performing inference

4. **Additional Resources**:
   - Example notebooks are available in the `colabs/` directory
   - See `colabs/load_and_inference.ipynb` for a complete example

Sources: [tf2/README.md:28](), [tf2/README.md:112-114]()

## Environment Setup

To run inference with pretrained SimCLR models, you need:

1. TensorFlow 2.x 
2. tensorflow-datasets (for loading standard datasets)

You can install requirements with:
```
pip install -r requirements.txt
```

Sources: [tf2/requirements.txt:1-2](), [tf2/README.md:50-54]()

## Hardware Considerations

SimCLR inference can be performed on different hardware:

| Hardware | Best For |
|----------|----------|
| CPU | Development, single-image inference, low-resource environments |
| GPU | Batch processing, production systems with higher throughput |
| TPU | Large-scale, high-performance inference (particularly for larger models) |

The code is compatible with multiple hardware types by replacing the appropriate distribution strategy.

Sources: [tf2/README.md:44-48]()

---

# Page: Fine-tuning Examples

# Fine-tuning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [colabs/finetuning.ipynb](colabs/finetuning.ipynb)
- [colabs/load_and_inference.ipynb](colabs/load_and_inference.ipynb)
- [tf2/README.md](tf2/README.md)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



This page provides detailed guidance on fine-tuning pretrained SimCLR models for downstream tasks. It covers both fine-tuning just the linear head (linear evaluation) and full network fine-tuning, with examples from the repository's colab notebooks and scripts. For information about inference with pretrained models, see [Inference with Pretrained Models](#6.1).

## Overview of Fine-tuning Approaches

SimCLR models can be fine-tuned in different ways depending on your requirements:

1. **Linear evaluation**: Only fine-tune the final classification layer while keeping the base network frozen
2. **Full fine-tuning**: Fine-tune the entire network end-to-end
3. **Semi-supervised learning**: Fine-tune using limited labeled data (1%, 10% subsets)

The following diagram illustrates these different fine-tuning approaches:

```mermaid
flowchart TD
  subgraph "Fine-tuning Approaches"
    A["Pretrained SimCLR Model"] --> B["Linear Evaluation"]
    A --> C["Full Fine-tuning"]
    A --> D["Semi-supervised Learning"]
    
    B --> B1["Freeze base network"]
    B --> B2["Train only linear head"]
    
    C --> C1["Unfreeze all weights"]
    C --> C2["Train entire network"]
    
    D --> D1["1% labeled data"]
    D --> D2["10% labeled data"]
  end
```

Sources: [tf2/README.md:93-146](), [colabs/finetuning.ipynb:59-81]()

## Available Pretrained Models

SimCLR provides several pretrained models that can be fine-tuned:

| Model Type | Description | Cloud Storage Path |
|------------|-------------|-------------------|
| Pretrained with linear classifier | SimCLRv2 models with a linear classifier | gs://simclr-checkpoints/simclrv2/pretrained |
| Fine-tuned on 1% labels | Fine-tuned SimCLRv2 models on 1% of ImageNet labels | gs://simclr-checkpoints/simclrv2/finetuned_1pct |
| Fine-tuned on 10% labels | Fine-tuned SimCLRv2 models on 10% of ImageNet labels | gs://simclr-checkpoints/simclrv2/finetuned_10pct |
| Fine-tuned on 100% labels | Fine-tuned SimCLRv2 models on 100% of ImageNet labels | gs://simclr-checkpoints/simclrv2/finetuned_100pct |
| Supervised baseline | Supervised models with the same architectures | gs://simclr-checkpoints/simclrv2/supervised |

Sources: [tf2/README.md:14-26](). [colabs/finetuning.ipynb:74-81]()

## Fine-tuning the Linear Head (Linear Evaluation)

The simplest form of fine-tuning is to keep the base network frozen and only train a new linear classification head on top. This process evaluates the quality of the learned representations.

### Method 1: Linear Evaluation During Pretraining

You can perform linear evaluation during pretraining by setting the `--lineareval_while_pretraining=True` flag. This will train a linear classifier on top of the frozen representations while the model is being pretrained.

### Method 2: Fine-tuning the Linear Head After Pretraining

The following diagram shows the architecture and flow for fine-tuning just the linear head:

```mermaid
flowchart TD
    subgraph "Linear Head Fine-tuning"
        input["Input Image\n(224x224x3)"]
        basemodel["Base Model\n(frozen)"]
        avgpool["Final Average Pool\n(2048)"]
        linearhead["Linear Head\n(trainable)"]
        output["Output\n(num_classes)"]
        
        input --> basemodel
        basemodel --> avgpool
        avgpool --> linearhead
        linearhead --> output
    end
```

The code pattern for fine-tuning just the linear head on top of a pretrained model is:

```mermaid
flowchart LR
    subgraph "Linear Evaluation Code Flow"
        direction LR
        A["Load saved model"]
        B["Extract features"]
        C["Add linear layer"]
        D["Train linear layer only"]
        E["Evaluate performance"]
        
        A --> B --> C --> D --> E
    end
```

Sources: [tf2/README.md:93-139](). [colabs/finetuning.ipynb:799-816]()

## Full Model Fine-tuning

For better performance, you can fine-tune the entire network end-to-end. This allows the base network to adapt to the specific task.

The following diagram shows the process of full fine-tuning:

```mermaid
flowchart TD
    subgraph "Full Network Fine-tuning"
        input["Input Image\n(224x224x3)"]
        basemodel["Base Model\n(trainable)"]
        avgpool["Final Average Pool\n(2048)"]
        linearhead["Linear Head\n(trainable)"]
        output["Output\n(num_classes)"]
        
        input --> basemodel
        basemodel --> avgpool
        avgpool --> linearhead
        linearhead --> output
    end
```

Sources: [tf2/README.md:143-148]()

## Semi-supervised Learning with Limited Labels

SimCLR excels at semi-supervised learning, where you have access to only a small fraction of labeled data. The repository provides access to 1% and 10% ImageNet subsets for this purpose.

### Using ImageNet Subsets

You can access 1% and 10% ImageNet subsets via tensorflow datasets:

```mermaid
flowchart LR
    subgraph "Semi-supervised Learning"
        A["Set dataset parameter"]
        B["Fine-tune model"]
        C["Evaluate performance"]
        
        A --> |"dataset=imagenet2012_subset/1pct"| B
        A --> |"dataset=imagenet2012_subset/10pct"| B
        B --> C
    end
```

Sources: [tf2/README.md:143-148]()

## Practical Fine-tuning Example

The repository includes a Colab notebook with a complete fine-tuning example. Here's a walkthrough of the essential steps:

### Step 1: Load a Pretrained Model

```mermaid
flowchart TD
    subgraph "Load Model Process"
        direction TB
        A["Select model path"]
        B["Load model using hub.Module"]
        C["Set trainable parameter"]
        
        A --> B
        B --> C
    end
```

The code to load a pretrained model:

Sources: [colabs/finetuning.ipynb:807-809]()

### Step 2: Prepare Your Dataset

Fine-tuning requires a dataset. The Colab example uses TensorFlow Flowers dataset:

```mermaid
flowchart TD
    subgraph "Dataset Preparation"
        A["Load dataset"]
        B["Preprocess images"]
        C["Create batches"]
        
        A --> B --> C
    end
```

Sources: [colabs/finetuning.ipynb:773-783]()

### Step 3: Add a Linear Classification Layer

Attach a trainable linear layer to the pretrained model:

```mermaid
flowchart TD
    subgraph "Add Classification Layer"
        A["Extract features"]
        B["Create linear layer"]
        C["Define loss function"]
        
        A --> B --> C
    end
```

Sources: [colabs/finetuning.ipynb:812-816]()

### Step 4: Set Up Optimizer and Training

Configure an optimizer (LARS in the example) and define the training loop:

```mermaid
flowchart TD
    subgraph "Training Configuration"
        A["Create LARS optimizer"]
        B["Define trainable variables"]
        C["Set up training operation"]
        D["Run training loop"]
        
        A --> B --> C --> D
    end
```

Sources: [colabs/finetuning.ipynb:818-826](), [colabs/finetuning.ipynb:956-965]()

### Step 5: Evaluate Fine-tuned Model

After fine-tuning, evaluate the model's performance:

```mermaid
flowchart LR
    subgraph "Evaluation"
        A["Run inference"]
        B["Calculate metrics"]
        C["Visualize results"]
        
        A --> B --> C
    end
```

Sources: [colabs/finetuning.ipynb:968-1006]()

## Detailed Code Example

Here's a detailed example of how to fine-tune the linear head on top of a pretrained SimCLR model:

1. Load a pretrained SimCLR model:

```python
# Load the base network and set it to non-trainable
hub_path = 'gs://simclr-checkpoints/simclrv2/finetuned_100pct/r50_1x_sk0/hub/'
module = hub.Module(hub_path, trainable=False)
key = module(inputs=x['image'], signature="default", as_dict=True)
```

2. Attach a trainable linear layer:

```python
# Attach a trainable linear layer to adapt for the new task
with tf.variable_scope('head_supervised_new', reuse=tf.AUTO_REUSE):
  logits_t = tf.layers.dense(inputs=key['final_avg_pool'], units=num_classes)
loss_t = tf.reduce_mean(tf.nn.softmax_cross_entropy_with_logits_v2(
    labels=tf.one_hot(x['label'], num_classes), logits=logits_t))
```

3. Set up the optimizer and training operation:

```python
# Setup optimizer and training op
optimizer = LARSOptimizer(
    learning_rate,
    momentum=momentum,
    weight_decay=weight_decay,
    exclude_from_weight_decay=['batch_normalization', 'bias', 'head_supervised'])
variables_to_train = tf.trainable_variables() 
train_op = optimizer.minimize(
    loss_t, global_step=tf.train.get_or_create_global_step(),
    var_list=variables_to_train)
```

4. Run the training loop:

```python
# Fine-tuning loop
for it in range(total_iterations):
  _, loss, image, logits, labels = sess.run(
      (train_op, loss_t, x['image'], logits_t, x['label']))
  pred = logits.argmax(-1)
  correct = np.sum(pred == labels)
  total = labels.size
  print("[Iter {}] Loss: {} Top 1: {}".format(it+1, loss, correct/float(total)))
```

Sources: [colabs/finetuning.ipynb:807-826](), [colabs/finetuning.ipynb:956-965]()

## Using ImageNet Subsets for Fine-tuning

For semi-supervised learning experiments, you can use the 1% and 10% ImageNet subsets:

1. Access via tensorflow datasets:
   ```
   dataset=imagenet2012_subset/1pct
   dataset=imagenet2012_subset/10pct
   ```

2. Alternatively, find the image IDs in the `imagenet_subsets/` directory.

Sources: [tf2/README.md:143-147]()

## Fine-tuning with Different Model Architectures

SimCLR provides various model architectures that can be fine-tuned:

```mermaid
flowchart TD
    subgraph "Available Model Architectures"
        A["ResNet-50 (1x)"]
        B["ResNet-50 (2x)"]
        C["ResNet-50 (4x)"]
        D["ResNet-101"]
        E["ResNet-152"]
        F["ResNet with SK"]
        
        A & B & C & D & E --> G["Model Width Multipliers\n(1x, 2x, 3x, 4x)"]
        F --> G
    end
```

To use a specific architecture, select the corresponding checkpoint path. For example, to use a pre-trained model with ResNet-152 (2x+SK), set the path to `gs://simclr-checkpoints/simclrv2/pretrained/r152_2x_sk1`.

Sources: [tf2/README.md:31-40](), [colabs/finetuning.ipynb:74-81]()

## Best Practices for Fine-tuning

Here are some recommended practices for fine-tuning SimCLR models:

1. **Learning Rate**: Use a smaller learning rate when fine-tuning (typically 0.1 or less)
2. **Optimizer**: Use the LARS optimizer for large-batch training scenarios
3. **Batch Size**: Consider using a larger batch size for more stable training
4. **Weight Decay**: Apply weight decay to prevent overfitting (typical value: 1e-4)
5. **Exclude Parameters**: Exclude batch normalization and bias terms from weight decay

Sources: [colabs/finetuning.ipynb:818-826](), [tf2/README.md:81-89]()

## Full Pipeline for Custom Dataset Fine-tuning

The following diagram shows the complete pipeline for fine-tuning a SimCLR model on a custom dataset:

```mermaid
flowchart TD
    subgraph "Complete Fine-tuning Pipeline"
        A["Prepare Custom Dataset"]
        B["Load Pretrained SimCLR Model"]
        C["Add Classification Layer"]
        D["Configure Optimizer"]
        E["Train Model"]
        F["Evaluate Performance"]
        G["Save Fine-tuned Model"]
        
        A --> B --> C --> D --> E --> F --> G
    end
```

Sources: [colabs/finetuning.ipynb:772-1006]()

## Conclusion

This guide has covered various approaches to fine-tuning SimCLR models, from linear evaluation to full network fine-tuning and semi-supervised learning. The repository provides pre-trained models and code examples that make it easy to adapt SimCLR for your specific tasks. By following the examples and best practices outlined here, you can effectively leverage the powerful representations learned by SimCLR for downstream applications.

---

# Page: Research Extensions

# Research Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [colabs/intriguing_properties/README.md](colabs/intriguing_properties/README.md)
- [colabs/intriguing_properties/digits_on_tf_flowers.ipynb](colabs/intriguing_properties/digits_on_tf_flowers.ipynb)
- [colabs/intriguing_properties/generalized_contrastive_loss.ipynb](colabs/intriguing_properties/generalized_contrastive_loss.ipynb)
- [colabs/intriguing_properties/randbits_mnist.ipynb](colabs/intriguing_properties/randbits_mnist.ipynb)

</details>



This page provides an overview of research extensions built on top of SimCLR, focusing on investigations into the properties of contrastive losses and their applications. For information about the core SimCLR implementation, see [SimCLR Overview](#1).

## Intriguing Properties of Contrastive Losses

The primary research extension to SimCLR explores the fundamental properties of contrastive losses, documented in the paper "Intriguing Properties of Contrastive Losses" (Chen et al., 2021). This research investigates how contrastive learning functions at a deeper level and uncovers several interesting behaviors.

Key findings include:
- Contrastive losses can effectively separate data with different semantic meanings without explicit labels
- They can identify and leverage "shortcuts" or statistical artifacts in data
- A generalized formulation of contrastive losses connects them to other learning paradigms
- Contrastive losses can be decomposed into alignment and distribution matching terms

Sources: [colabs/intriguing_properties/README.md:1-16]()

## Research Implementations

The research extensions include several notebook implementations demonstrating key concepts from the paper:

### RandBits MNIST

This experiment demonstrates how contrastive learning can leverage statistical signals in data. By adding random bit patterns to MNIST images (creating "RandBits MNIST"), researchers showed that contrastive learning can achieve high accuracy by exploiting these artificial patterns.

The implementation trains a contrastive model using varying numbers of random bit channels added to MNIST digits and studies how different temperature settings affect model performance.

```mermaid
flowchart TD
    subgraph "RandBits MNIST Experiment"
        A["MNIST Image"] --> B["Hash Function"]
        B --> C["Random Bits<br>Generation"]
        A --> D["Data Augmentation<br>random_crop_and_resize"]
        C --> E["Extra Channel<br>Injection"]
        D --> E
        E --> F["Contrastive<br>Learning Model"]
        F --> G["Projection Head"]
        G --> H["NT-Xent Loss"]
        F --> I["Classifier"]
        I --> J["Classification<br>Accuracy"]
    end
```

Sources: [colabs/intriguing_properties/randbits_mnist.ipynb:292-302](), [colabs/intriguing_properties/randbits_mnist.ipynb:311-394]()

### DigitOnTFFlowers

This experiment demonstrates how contrastive learning can selectively focus on specific features in complex images. By superimposing MNIST digits onto flower images, researchers showed that models can focus on either the digits or the background images depending on the training approach.

```mermaid
flowchart LR
    subgraph "DigitOnTFFlowers Creation"
        A["MNIST Digit"] --> C["Superimpose"]
        B["TF Flowers Image"] --> C
        C --> D["Combined Image"]
        D --> E["Contrastive<br>Learning"]
    end
```

Sources: [colabs/intriguing_properties/digits_on_tf_flowers.ipynb:43-46](), [colabs/intriguing_properties/digits_on_tf_flowers.ipynb:72-103]()

### Generalized Contrastive Loss

The research introduces a unified contrastive loss formulation that generalizes existing approaches and provides new insights into how these losses function.

```mermaid
flowchart TD
    subgraph "Generalized Contrastive Loss Framework"
        A["Input Embeddings<br>hidden1, hidden2"] --> B["Optional<br>L2 Normalization"]
        B --> C["Alignment Term<br>Loss_align = mean((hidden1 - hidden2)²)/2"]
        B --> D["Distribution Matching"]
        D -->|"logsumexp"| E["NT-Xent Loss<br>variant"]
        D -->|"normal"| F["Sliced Wasserstein<br>Distance (SWD)"]
        D -->|"uniform"| G["Uniform Distribution<br>Matching"]
        E --> H["Combined Loss<br>λ·loss_dist + loss_align"]
        F --> H
        G --> H
    end
```

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96](), [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:110-146]()

## Theoretical Framework

The research extends the theoretical understanding of contrastive losses by decomposing them into two components: alignment and distribution matching. This decomposition explains why contrastive losses work and provides a framework for developing new variants.

```mermaid
flowchart TD
    subgraph "Contrastive Loss Decomposition"
        A["Contrastive Loss"] --> B["Alignment Term<br>Pulls positive pairs together"]
        A --> C["Distribution Matching Term<br>Pushes representations to prior"]
        B --> D["Minimizes distance<br>between augmentations<br>of same sample"]
        C --> E["Prevents collapse by<br>matching distribution<br>to desired prior"]
        D --> F["Generalized<br>Contrastive Loss"]
        E --> F
    end
```

The generalized contrastive loss can be configured to produce different existing loss functions:
- Decoupled NT-Xent loss: `dist='logsumexp', hidden_norm=True`
- SWD with normal distribution: `dist='normal', hidden_norm=False`
- SWD with uniform hypersphere: `dist='normal', hidden_norm=True`
- SWD with uniform hypercube: `dist='uniform', hidden_norm=False`

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:76-81]()

## Implementation Details

### Contrastive Learning Process

The contrastive learning implementations follow a common pattern with architecture components designed for the specific experiments:

```mermaid
flowchart TD
    subgraph "Contrastive Learning Implementation"
        A["Input Data"] --> B["Data Augmentations"]
        B --> C["Encoder<br>ConvN or ResNet"]
        C --> D["Projection Head"]
        D --> E["Contrastive Loss"]
        C -->|"Frozen Gradient"| F["Classification Head"]
        F --> G["Supervised Loss"]
        E --> H["Total Loss"]
        G --> H
    end
```

Notable implementation details include:
- Batch normalization in both encoder and projection heads
- Common optimizer design using Adam with learning rate decay
- Two-tower architecture with weight sharing
- Stop gradient operation for classification head training

Sources: [colabs/intriguing_properties/randbits_mnist.ipynb:440-489](), [colabs/intriguing_properties/randbits_mnist.ipynb:502-627]()

### Random Bits Mechanism

For the RandBits MNIST experiment, the implementation uses a hashing mechanism to generate consistent random bits for each image:

1. The image is hashed to generate a deterministic bit pattern
2. The same bit pattern is injected as additional channels for all augmentations of the same image
3. These artificially added channels create a perfect "shortcut" for contrastive learning

```
hash = tf.strings.to_hash_bucket_fast(
    tf.image.encode_jpeg(image),
    num_buckets=2**extra_channel_bits)
bits = tf.cast(
    tf.math.mod(
        tf.bitwise.right_shift(tf.expand_dims([hash], 1),
        tf.range(extra_channel_bits, dtype=tf.int64)), 2),
    tf.float32)
```

Sources: [colabs/intriguing_properties/randbits_mnist.ipynb:352-361]()

## Experimental Results

The research extensions demonstrate several key results:

| Experiment | Key Finding | Significance |
|------------|-------------|--------------|
| RandBits MNIST | Model accuracy increases with random bit channels | Shows contrastive learning exploits statistical shortcuts |
| Temperature effect | Lower temperature values increase focus on shortcuts | Demonstrates how hyperparameters affect feature selection |
| DigitOnTFFlowers | Models focus on either digits or backgrounds | Shows how contrastive learning selects features to contrast |
| Generalized loss | Various loss formulations yield similar results | Supports theoretical unification of contrastive losses |

The experiments reveal that contrastive learning doesn't just learn semantic features but will leverage any reliable signal that helps distinguish between samples, including artificially added patterns.

## Applications and Implications

These research extensions have important implications for the practical application of contrastive learning:

1. **Data preparation**: Understanding potential shortcuts in data that might be exploited
2. **Model evaluation**: More nuanced assessment beyond simple accuracy metrics
3. **Theoretical understanding**: Deeper insights into why and how contrastive learning works
4. **Design decisions**: Informed choices about data augmentation, projection head design, and loss functions

## Related Work

This research connects SimCLR to broader theoretical frameworks in representation learning:

```mermaid
flowchart LR
    subgraph "Connection to Learning Frameworks"
        A["SimCLR<br>Contrastive Learning"] --- B["Intriguing Properties<br>Research"]
        B --- C["Generalized<br>Contrastive Loss"]
        C --- D["Wasserstein<br>Distance"]
        C --- E["Energy-Based<br>Models"]
        C --- F["InfoNCE/NT-Xent<br>Objective"]
    end
```

The generalized contrastive loss framework provides a theoretical bridge between different self-supervised learning approaches, suggesting potential future directions for research and development.

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96]()

---

# Page: Intriguing Properties of Contrastive Losses

# Intriguing Properties of Contrastive Losses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [colabs/intriguing_properties/README.md](colabs/intriguing_properties/README.md)
- [colabs/intriguing_properties/digits_on_tf_flowers.ipynb](colabs/intriguing_properties/digits_on_tf_flowers.ipynb)
- [colabs/intriguing_properties/generalized_contrastive_loss.ipynb](colabs/intriguing_properties/generalized_contrastive_loss.ipynb)
- [colabs/intriguing_properties/randbits_mnist.ipynb](colabs/intriguing_properties/randbits_mnist.ipynb)
- [tf2/colabs/imagenet_results.ipynb](tf2/colabs/imagenet_results.ipynb)
- [tf2/metrics.py](tf2/metrics.py)
- [tf2/objective.py](tf2/objective.py)

</details>



This document provides an overview of the research findings about contrastive losses described in the paper "Intriguing Properties of Contrastive Losses" and their implementation in the SimCLR repository. Contrastive losses are a fundamental component of self-supervised learning frameworks and exhibit several non-trivial properties that affect performance and generalization.

## Overview of Contrastive Losses

Contrastive losses are a family of objective functions that bring similar samples closer together while pushing dissimilar samples apart in representation space. In the context of SimCLR, contrastive losses are used to train models without explicit labels by leveraging different views of the same image as positive pairs.

### Basic Contrastive Loss Formula

The basic contrastive loss implementation in SimCLR is shown in the NT-Xent (Normalized Temperature-scaled Cross Entropy) loss function:

```mermaid
flowchart TD
    subgraph "Contrastive Loss Computation"
        A["Input Views"]
        B["Feature Extraction"]
        C["Projection Head"]
        D["Similarity Matrix"]
        E["Loss Computation"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Key Components"
        F["Hidden Vectors (L2 Normalized)"]
        G["Similarity Matrix (Cosine Similarity)"]
        H["Temperature Parameter"]
        I["Positive/Negative Pairs"]
        
        F --- G
        G --- H
        G --- I
    end
```

Sources: [tf2/objective.py:35-89](), [colabs/intriguing_properties/generalized_contrastive_loss.ipynb]()

## Key Research Findings

The research investigated several unique properties of contrastive losses that differ from traditional supervised learning approaches.

### 1. Feature Suppression

Contrastive losses can exhibit feature suppression, where certain features are ignored if they're not necessary for the contrastive task, even if they're critical for downstream tasks.

```mermaid
flowchart LR
    subgraph "Feature Suppression"
        A["Input Image"] --> B["Random Bits"]
        B --> C["Feature Extractor"]
        C --> D["Representation"]
        D --> E["Projection Head"]
        
        B -.-> |"May be ignored"| D
        B -.-> |"When high λ or τ,\n becomes important"| D
    end
```

Sources: [colabs/intriguing_properties/randbits_mnist.ipynb]()

### 2. Distribution Matching vs. Alignment

Contrastive losses balance two competing objectives:
1. **Alignment**: Bringing positive pairs close together
2. **Distribution Matching**: Pushing representations to follow a particular distribution

```mermaid
flowchart TD
    subgraph "Contrastive Loss Components"
        A["Generalized Contrastive Loss"]
        B["Alignment Loss"]
        C["Distribution Matching Loss"]
        
        A --> B
        A --> C
        
        B --> D["Minimizes Distance\nBetween Positive Pairs"]
        C --> E["Controls Overall\nFeature Distribution"]
        
        F["Lambda Weight (λ)"] --> A
        G["Temperature (τ)"] --> C
    end
```

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96]()

### 3. Cross-Modal Learning Capabilities

Contrastive learning demonstrates the ability to learn correlations between different modalities placed in the same image.

```mermaid
flowchart TD
    subgraph "Cross-Modal Learning Example (DigitOnFlowers)"
        A["Image with Digit Overlay"] --> B["Feature Extractor"]
        B --> C["Representation Space"]
        C --> D["Projection Head"]
        D --> E["Contrastive Loss"]
        
        F["Flower Features"] --> C
        G["Digit Features"] --> C
        
        H["Different Views\nof Same Image"] --> E
    end
```

Sources: [colabs/intriguing_properties/digits_on_tf_flowers.ipynb]()

## Implementation of Generalized Contrastive Loss

The repository provides an implementation of generalized contrastive loss that can be configured in different ways to achieve various loss behaviors.

```mermaid
flowchart LR
    subgraph "Generalized Contrastive Loss Implementation"
        A["hidden1 (n,d)"] --> C["L2 Normalize\n(optional)"]
        B["hidden2 (n,d)"] --> D["L2 Normalize\n(optional)"]
        
        C --> E["Loss Align\n(MSE)"]
        D --> E
        
        C --> F["Combined\nHidden States"]
        D --> F
        
        F --> G["Distribution\nMatching Loss"]
        
        E --> H["Final Loss"]
        G --> H
        
        I["lambda_weight"] --> H
        J["temperature"] --> G
        K["dist type\n(normal/uniform/logsumexp)"] --> G
    end
```

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96]()

### Configuration Options

The generalized contrastive loss can be configured to behave as different types of losses:

| Configuration | Parameters | Behavior |
|---------------|------------|----------|
| Decoupled NT-Xent | dist='logsumexp', hidden_norm=True | Traditional contrastive loss with explicit alignment |
| SWD with normal distribution | dist='normal', hidden_norm=False | Sliced Wasserstein Distance with normal prior |
| SWD with uniform hypersphere | dist='normal', hidden_norm=True | SWD with normalized embeddings |
| SWD with uniform hypercube | dist='uniform', hidden_norm=False | SWD with uniform prior |

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96]()

## Experimental Setups

The repository includes several experimental setups to demonstrate the properties of contrastive losses.

### RandBits MNIST

This experiment demonstrates how contrastive learning handles features that are randomly associated with each image.

```mermaid
flowchart TD
    subgraph "RandBits MNIST Experiment"
        A["MNIST Image"] --> B["Hash to Random Bits"]
        A --> C["Data Augmentation\n(Random Crop)"]
        B --> D["Embed as Extra Channels"]
        C --> D
        
        D --> E["View 1"]
        D --> F["View 2"]
        
        E --> G["Encoder + Projection"]
        F --> H["Encoder + Projection"]
        
        G --> I["Contrastive Loss"]
        H --> I
        
        I --> J["Downstream\nClassification\nTask"]
    end
```

Sources: [colabs/intriguing_properties/randbits_mnist.ipynb:64-117](), [colabs/intriguing_properties/randbits_mnist.ipynb:312-398]()

### Digits on TF Flowers

This experiment demonstrates cross-modal learning by overlaying MNIST digits on flower images.

```mermaid
flowchart TD
    subgraph "Digits on Flowers Experiment"
        A["TF Flowers Image"] --> C["Resize to 224x224"]
        B["MNIST Digit"] --> D["Place at Random Position"]
        
        C --> E["Combined Image"]
        D --> E
        
        E --> F["Contrastive Learning\nwith Different Views"]
        
        G["10 MNIST Classes"] --> H["Digit Labels"]
        I["5 Flower Classes"] --> J["Flower Labels"]
        
        F --> K["Downstream\nAnalysis"]
    end
```

Sources: [colabs/intriguing_properties/digits_on_tf_flowers.ipynb:54-147]()

## Loss Component Analysis

The generalized contrastive loss function consists of two main components that influence what features are captured:

```mermaid
flowchart LR
    subgraph "Loss Components"
        A["Alignment Loss\n(Positive Pair Similarity)"] --> C["Total Loss"]
        B["Distribution Matching Loss\n(Sliced Wasserstein Distance\nor LogSumExp Term)"] --> C
        
        D["λ Weight Parameter"] --> |"Controls Balance"| C
        E["Temperature τ"] --> |"Controls Sharpness\nof Distribution"| B
    end
```

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96](), [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:107-146]()

## Practical Implications

The research findings have several practical implications for designing effective self-supervised learning systems:

1. **Parameter Selection**: Carefully tuning the temperature and lambda weight parameters is crucial for capturing all relevant features.

2. **Feature Control**: Understanding when and why certain features might be suppressed can help design better augmentation strategies.

3. **Generalized Framework**: The generalized contrastive loss provides a unified view of different contrastive objectives.

4. **Cross-Modal Learning**: Contrastive losses can effectively capture correlations between different modalities in the same input.

## Implementation Details

### Core Loss Functions

The repository contains implementations for both the standard NT-Xent loss and the generalized contrastive loss:

1. **Standard NT-Xent Loss** - Used in the main SimCLR framework:

```python
def add_contrastive_loss(hidden,
                       hidden_norm=True,
                       temperature=1.0,
                       strategy=None):
  # Normalize embeddings
  if hidden_norm:
    hidden = tf.math.l2_normalize(hidden, -1)
  
  # Split batch into two views
  hidden1, hidden2 = tf.split(hidden, 2, 0)
  
  # Compute similarities
  logits_aa = tf.matmul(hidden1, hidden1_large, transpose_b=True) / temperature
  logits_bb = tf.matmul(hidden2, hidden2_large, transpose_b=True) / temperature
  logits_ab = tf.matmul(hidden1, hidden2_large, transpose_b=True) / temperature
  logits_ba = tf.matmul(hidden2, hidden1_large, transpose_b=True) / temperature
  
  # Compute loss
  labels = tf.one_hot(tf.range(batch_size), enlarged_batch_size * 2)
  loss_a = tf.nn.softmax_cross_entropy_with_logits(
      labels, tf.concat([logits_ab, logits_aa], 1))
  loss_b = tf.nn.softmax_cross_entropy_with_logits(
      labels, tf.concat([logits_ba, logits_bb], 1))
  loss = tf.reduce_mean(loss_a + loss_b)
```

Sources: [tf2/objective.py:35-89]()

2. **Generalized Contrastive Loss** - Provides a unified framework for different loss types:

```python
def generalized_contrastive_loss(
    hidden1,
    hidden2,
    lambda_weight=1.0,
    temperature=1.0,
    dist='normal',
    hidden_norm=True,
    loss_scaling=1.0):
  # Optionally normalize embeddings
  if hidden_norm:
    hidden1 = tf.math.l2_normalize(hidden1, -1)
    hidden2 = tf.math.l2_normalize(hidden2, -1)
  
  # Alignment loss
  loss_align = tf.reduce_mean((hidden1 - hidden2)**2) / 2.
  
  # Distribution matching loss
  hiddens = tf.concat([hidden1, hidden2], 0)
  if dist == 'logsumexp':
    loss_dist_match = get_logsumexp_loss(hiddens, temperature)
  else:
    initializer = tf.keras.initializers.Orthogonal()
    rand_w = initializer([hidden_dim, hidden_dim])
    loss_dist_match = get_swd_loss(hiddens, rand_w,
                            prior=dist,
                            hidden_norm=hidden_norm)
  
  # Combine losses
  return loss_scaling * (loss_align + lambda_weight * loss_dist_match)
```

Sources: [colabs/intriguing_properties/generalized_contrastive_loss.ipynb:64-96]()

## Conclusion

Understanding the intriguing properties of contrastive losses provides valuable insights for improving self-supervised learning methods. The balance between alignment and distribution matching, feature suppression mechanisms, and cross-modal learning capabilities are all important considerations when designing and implementing contrastive learning systems.

---

# Page: Distillation and Self-Training

# Distillation and Self-Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf2/README.md](tf2/README.md)
- [tf2/colabs/distillation_self_training.ipynb](tf2/colabs/distillation_self_training.ipynb)
- [tf2/requirements.txt](tf2/requirements.txt)

</details>



## Purpose and Scope

This document describes the distillation and self-training techniques implemented in SimCLRv2. These techniques allow knowledge transfer from larger, more powerful models to smaller models, improving semi-supervised learning performance particularly when labeled data is scarce. For information about the core SimCLR framework and contrastive learning, see [SimCLR Overview](#1). For details about the fine-tuning process, see [Fine-tuning](#4.2).

Sources: [tf2/README.md:24-26]()

## Introduction to Distillation and Self-Training in SimCLRv2

SimCLRv2 extends the original SimCLR framework by incorporating knowledge distillation and self-training methods to enhance semi-supervised learning performance. These techniques are especially valuable when working with limited labeled data (such as 1% or 10% of ImageNet), allowing smaller models to achieve performance closer to that of larger teacher models.

### Key Concepts

1. **Knowledge Distillation**: Transfers knowledge from a larger "teacher" model to a smaller "student" model
2. **Self-Training**: Uses a teacher model to generate pseudo-labels for unlabeled data, which are then used to train a student model
3. **Semi-Supervised Learning**: Leverages both labeled and unlabeled data to improve model performance

Sources: [tf2/README.md:24-26](), [tf2/README.md:162-170]()

## SimCLRv2 Distillation Pipeline

```mermaid
flowchart TD
    subgraph "Pre-trained Models"
        LargeModel["Large Pre-trained Model\n(e.g., ResNet-152, 3x)"]
        SmallModel["Smaller Model\n(e.g., ResNet-50, 1x)"]
    end

    subgraph "Distillation Process"
        FT["Fine-tune Large Model\non 1% or 10% Labels"]
        Distill["Distill Knowledge to\nSmaller Model"]
        PseudoLabels["Generate Pseudo-labels\nfor Unlabeled Data"]
    end

    subgraph "Output Models"
        FT_Model["Fine-tuned Model\n(Teacher)"]
        Distilled["Distilled Model\n(Student)"]
    end

    LargeModel --> FT
    FT --> FT_Model
    FT_Model --> PseudoLabels
    PseudoLabels --> Distill
    SmallModel --> Distill
    Distill --> Distilled
```

SimCLRv2 implements a two-stage distillation approach where a large pre-trained model is first fine-tuned on a small labeled dataset and then used to teach a smaller model through distillation and self-training.

Sources: [tf2/README.md:24-26](), [tf2/README.md:162-170]()

## Available Pre-trained Distilled Models

SimCLRv2 provides access to pre-trained distilled models that have been trained using 1% and 10% of labeled ImageNet data. These models are available as TensorFlow SavedModels and can be directly used for inference or further fine-tuning.

| Dataset Portion | Model Path |
|-----------------|------------|
| 1% ImageNet     | gs://simclr-checkpoints-tf2/simclrv2/distill_1pct |
| 10% ImageNet    | gs://simclr-checkpoints-tf2/simclrv2/distill_10pct |

Sources: [tf2/README.md:24-26]()

## Technical Implementation Details

```mermaid
flowchart TD
    subgraph "Model Architecture"
        PretModel["Pre-trained SimCLR Model"]
        LinearHead["Linear Classification Head"]
    end

    subgraph "Training Phases"
        PreTrain["1. Self-supervised Pre-training"]
        FineTune["2. Fine-tune on Limited Labels"]
        Distill["3. Distillation/Self-training"]
    end

    subgraph "Knowledge Transfer"
        Teacher["Teacher Model\n(Large Fine-tuned)"]
        Student["Student Model\n(Smaller Architecture)"]
        HardLabels["Hard Labels\n(Ground Truth)"]
        SoftLabels["Soft Labels\n(Teacher Predictions)"]
    end

    PretModel --> PreTrain
    PreTrain --> FineTune
    FineTune --> Teacher
    Teacher --> SoftLabels
    SoftLabels --> Distill
    HardLabels --> Distill
    Student --> Distill
    LinearHead --> FineTune
    LinearHead --> Distill
```

The distillation process in SimCLRv2 combines supervised learning from limited labeled data with knowledge transfer from a teacher model. The student model learns from both ground truth labels and soft labels (probability distributions) produced by the teacher model.

Sources: [tf2/README.md:162-170]()

## Using Distilled Models

To use the pre-trained distilled models for inference or further fine-tuning, you can load them using TensorFlow's SavedModel API:

```python
# Load a distilled model
model_path = "gs://simclr-checkpoints-tf2/simclrv2/distill_1pct/r50_1x_sk0/saved_model/"
model = tf.saved_model.load(model_path)

# Perform inference
image_tensor = preprocess_image(image)
outputs = model(image_tensor, trainable=False)
```

The loaded model can be used directly for inference or as a starting point for further fine-tuning on your own datasets.

Sources: [tf2/README.md:99-127]()

## Performance Benefits

The distillation and self-training techniques in SimCLRv2 offer significant performance improvements over standard fine-tuning approaches, especially when working with limited labeled data:

| Method | 1% Labels Top-1 Accuracy | 10% Labels Top-1 Accuracy |
|--------|--------------------------|---------------------------|
| Fine-tuning | Lower | Lower |
| Distillation | Higher | Higher |

The exact performance numbers depend on the specific model architectures used for the teacher and student models, but the distilled models consistently outperform their counterparts that are directly fine-tuned on limited labeled data.

Sources: [tf2/README.md:162-170]()

## Relationship to Other SimCLR Components

```mermaid
flowchart TD
    subgraph "SimCLR Components"
        Pretraining["Self-supervised Pretraining"]
        LinearEval["Linear Evaluation"]
        FineTuning["Fine-tuning"]
        Distillation["Distillation & Self-training"]
    end

    subgraph "Data Requirements"
        Unlabeled["Unlabeled Data\n(Full Dataset)"]
        SmallLabeled["Small Labeled Dataset\n(1% or 10%)"]
    end

    subgraph "Model Progression"
        InitialModel["Initial Model"]
        PretrainedModel["Pretrained Model"]
        FineTunedModel["Fine-tuned Model"]
        DistilledModel["Distilled Model"]
    end

    Unlabeled --> Pretraining
    InitialModel --> Pretraining
    Pretraining --> PretrainedModel
    PretrainedModel --> LinearEval
    PretrainedModel --> FineTuning
    SmallLabeled --> FineTuning
    FineTuning --> FineTunedModel
    FineTunedModel --> Distillation
    PretrainedModel --> Distillation
    SmallLabeled --> Distillation
    Distillation --> DistilledModel
```

Distillation and self-training in SimCLRv2 build upon the base SimCLR framework, utilizing the representations learned through self-supervised pretraining and further refined through fine-tuning. This creates a progression from unsupervised learning to semi-supervised learning with knowledge transfer.

Sources: [tf2/README.md:14-27](), [tf2/README.md:162-170]()

## Conclusion

The distillation and self-training techniques implemented in SimCLRv2 represent an important advancement in semi-supervised learning, enabling more efficient knowledge transfer from larger models to smaller ones. These methods are particularly valuable when working with limited labeled data, allowing smaller models to achieve performance closer to that of larger models while maintaining computational efficiency.

For practical implementation, the SimCLR repository provides pre-trained distilled models that can be directly used for various computer vision tasks, offering a strong foundation for applications where labeled data is scarce.

Sources: [tf2/README.md:24-26](), [tf2/README.md:162-170]()