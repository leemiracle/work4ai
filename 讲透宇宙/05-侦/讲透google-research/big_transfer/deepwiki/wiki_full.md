# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the Big Transfer (BiT) repository, a comprehensive system for general visual representation learning and transfer learning. BiT enables researchers and practitioners to leverage powerful pre-trained models across multiple deep learning frameworks for computer vision tasks.

The system provides pre-trained ResNet models trained on ILSVRC-2012 (BiT-S family) and ImageNet-21k (BiT-M family) datasets, with implementations available in TensorFlow 2, PyTorch, and JAX/Flax. For specific implementation details of each framework, see [TensorFlow 2 Implementation](#3.1), [PyTorch Implementation](#3.2), and [JAX/Flax Implementation](#3.3). For installation and setup instructions, see [Installation and Dependencies](#8).

## System Architecture Overview

The BiT ecosystem consists of pre-trained model families, framework-specific implementations, a unified command-line interface, and supporting utilities for transfer learning workflows.

### High-Level Architecture

```mermaid
graph TB
    subgraph ModelFamilies["Pre-trained Model Families"]
        BiTS["BiT-S Models<br/>ILSVRC-2012 pre-training"]
        BiTM["BiT-M Models<br/>ImageNet-21k pre-training"]
    end
    
    subgraph ModelVariants["ResNet Architecture Variants"]
        R50x1["R50x1<br/>ResNet-50 × 1"]
        R101x1["R101x1<br/>ResNet-101 × 1"]
        R50x3["R50x3<br/>ResNet-50 × 3"]
        R101x3["R101x3<br/>ResNet-101 × 3"]
        R152x4["R152x4<br/>ResNet-152 × 4"]
        R152x2["R152x2<br/>ResNet-152 × 2"]
    end
    
    subgraph Storage["Model Distribution"]
        GCS["Google Cloud Storage<br/>bit_models bucket"]
        NPZFormat[".npz files<br/>PyTorch/JAX weights"]
        H5Format[".h5 files<br/>TensorFlow weights"]
    end
    
    subgraph Frameworks["Framework Implementations"]
        TF2["bit_tf2/<br/>TensorFlow 2"]
        PyTorch["bit_pytorch/<br/>PyTorch"]
        JAX["bit_jax/<br/>JAX/Flax"]
    end
    
    subgraph CommonInfra["Shared Infrastructure"]
        BitCommon["bit_common.py<br/>Argument parsing & logging"]
        BitHyperRule["bit_hyperrule.py<br/>Hyperparameter rules"]
        InputPipeline["input_pipeline.py<br/>Data preprocessing"]
    end
    
    subgraph UserInterface["User Interfaces"]
        CLI["Command Line Interface<br/>python3 -m bit_*.train"]
        Colabs["Interactive Notebooks<br/>colabs/*.ipynb"]
    end
    
    BiTS --> ModelVariants
    BiTM --> ModelVariants
    ModelVariants --> GCS
    GCS --> NPZFormat
    GCS --> H5Format
    NPZFormat --> PyTorch
    NPZFormat --> JAX
    H5Format --> TF2
    CommonInfra --> Frameworks
    Frameworks --> CLI
    Frameworks --> Colabs
```

Sources: [README.md:11-49]()

## Model Families and Variants

BiT provides two main model families with multiple ResNet architecture variants, offering different trade-offs between computational cost and accuracy.

### Available Model Configurations

| Model Family | Pre-training Dataset | Architecture Variants | Use Case |
|--------------|---------------------|----------------------|----------|
| BiT-S | ILSVRC-2012 | R50x1, R101x1, R50x3, R101x3, R152x4 | Conventional ImageNet pre-training |
| BiT-M | ImageNet-21k | R50x1, R101x1, R50x3, R101x3, R152x4, R152x2 | Large-scale pre-training |
| BiT-M-ILSVRC2012 | ImageNet-21k → ILSVRC-2012 | All variants | Fine-tuned on ILSVRC-2012 |
| BiT-M-VTAB | ImageNet-21k → VTAB tasks | All variants (285 models) | Fine-tuned on 19 VTAB-1k tasks |
| BiT-R (Distilled) | Distilled from BiT-M-R152x2 | R50x1 variants | Compressed high-performance models |

The architecture naming convention follows the pattern `R{depth}x{width}`, where depth indicates ResNet depth (50, 101, 152) and width indicates the width multiplier (1, 2, 3, 4).

Sources: [README.md:33-40](), [README.md:65-68](), [README.md:72-79](), [README.md:204-214]()

## Framework Implementation Architecture

The system maintains parallel implementations across three frameworks while sharing common infrastructure components.

### Framework-Specific Components

```mermaid
graph TD
    subgraph SharedComponents["Shared Components"]
        BitCommonPy["bit_common.py<br/>parse_bit_general_args()"]
        BitHyperRulePy["bit_hyperrule.py<br/>get_resolution()<br/>get_mixup()"]
        InputPipelinePy["input_pipeline.py<br/>get_data_from_tfds()"]
    end
    
    subgraph TF2Implementation["TensorFlow 2 Implementation"]
        TF2Train["bit_tf2/train.py<br/>main()<br/>train_and_eval()"]
        TF2Models["bit_tf2/models.py<br/>ResNetV2()<br/>KNOWN_MODELS"]
        TF2Norm["bit_tf2/normalization.py<br/>GroupNormalization"]
    end
    
    subgraph PyTorchImplementation["PyTorch Implementation"]
        PyTorchTrain["bit_pytorch/train.py<br/>main()<br/>run_eval()"]
        PyTorchModels["bit_pytorch/models.py<br/>ResNetV2()<br/>KNOWN_MODELS"]
        PyTorchUtils["bit_pytorch/lbtoolbox.py<br/>Chrono<br/>Summary"]
        PyTorchFewshot["bit_pytorch/fewshot.py<br/>fewshot_sample()"]
    end
    
    subgraph JAXImplementation["JAX/Flax Implementation"]
        JAXTrain["bit_jax/train.py<br/>main()<br/>create_train_state()"]
        JAXModels["bit_jax/models.py<br/>ResNet()<br/>CONFIGS"]
        JAXTF2JAX["bit_jax/tf2jax.py<br/>convert_tf_param_name()"]
    end
    
    SharedComponents --> TF2Implementation
    SharedComponents --> PyTorchImplementation
    SharedComponents --> JAXImplementation
    
    TF2Models --> TF2Train
    TF2Norm --> TF2Models
    
    PyTorchModels --> PyTorchTrain
    PyTorchUtils --> PyTorchTrain
    PyTorchFewshot --> PyTorchTrain
    
    JAXModels --> JAXTrain
    JAXTF2JAX --> JAXTrain
```

Sources: [README.md:42-46](), [README.md:27-30]()

## Key Components and Data Flow

### Training Workflow

The unified command-line interface provides consistent access across frameworks with shared hyperparameter rules and data preprocessing.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "bit_*.train CLI"
    participant BitCommon as "bit_common.py"
    participant BitHyperRule as "bit_hyperrule.py"
    participant GCS as "Google Cloud Storage"
    participant Framework as "Framework Implementation"
    participant Dataset as "TFDS/Torchvision"
    
    User->>CLI: "python3 -m bit_pytorch.train --model BiT-M-R50x1"
    CLI->>BitCommon: "parse_bit_general_args()"
    CLI->>BitHyperRule: "get_resolution(), get_mixup()"
    CLI->>GCS: "Download model weights (.npz/.h5)"
    GCS-->>CLI: "Pre-trained weights"
    CLI->>Framework: "Initialize ResNetV2 architecture"
    CLI->>Framework: "Load pre-trained weights"
    CLI->>Dataset: "Load target dataset (CIFAR-10, ImageNet, etc.)"
    Dataset-->>CLI: "Training/validation data"
    CLI->>Framework: "Start fine-tuning with BiT-HyperRule"
    
    loop Training Loop
        Framework->>Framework: "Forward pass"
        Framework->>Framework: "Compute loss & gradients"
        Framework->>Framework: "Update parameters"
        Framework->>CLI: "Log metrics"
    end
    
    Framework->>CLI: "Final evaluation results"
```

Sources: [README.md:42-52](), [README.md:90-98]()

### Model Loading and Weight Formats

The system supports multiple weight formats optimized for each framework:

| Framework | Weight Format | File Extension | Loading Function |
|-----------|---------------|----------------|------------------|
| TensorFlow 2 | HDF5 | `.h5` | `tf.keras.models.load_model()` |
| PyTorch | NumPy Archive | `.npz` | `numpy.load()` → `torch.load_state_dict()` |
| JAX/Flax | NumPy Archive | `.npz` | `numpy.load()` → `flax.core.freeze()` |

Sources: [README.md:37-41]()

## Specialized Features and Extensions

### Few-Shot Learning Support

The system includes built-in support for few-shot learning scenarios through the `--examples_per_class` parameter, with specialized sampling functions in the PyTorch implementation.

### Knowledge Distillation Models

High-performance distilled models are available that compress larger teacher models (BiT-M-R152x2) into efficient student models (BiT-R50x1) while maintaining competitive accuracy.

| Distilled Model | Resolution | ImageNet Top-1 Accuracy | Download Path |
|-----------------|------------|-------------------------|---------------|
| BiT-R50x1 | 224×224 | 82.8% | `bit_models/distill/R50x1_224.npz` |
| BiT-R50x1 | 160×160 | 80.5% | `bit_models/distill/R50x1_160.npz` |

### VTAB Benchmark Integration

The repository includes 285 pre-fine-tuned models covering all 19 VTAB-1k tasks across 5 architectures with 3 random seeds each, enabling comprehensive transfer learning analysis.

Sources: [README.md:50-51](), [README.md:204-214](), [README.md:72-79]()

## Interactive Development Environment

The system provides Colaboratory notebooks for exploratory use across all three frameworks:

- [colabs/big_transfer_tf2.ipynb]() - TensorFlow 2 interactive examples
- [colabs/big_transfer_pytorch.ipynb]() - PyTorch interactive examples  
- [colabs/big_transfer_jax.ipynb]() - JAX/Flax interactive examples

These notebooks demonstrate model loading, fine-tuning workflows, and evaluation procedures in an interactive environment.

Sources: [README.md:16-19]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [colabs/big_transfer_tf2.ipynb](colabs/big_transfer_tf2.ipynb)

</details>



This page provides quick start instructions for using Big Transfer (BiT) models, including model downloads, basic usage patterns, and interactive examples. This covers the essential steps to begin fine-tuning BiT models on your datasets using any of the three supported frameworks.

For detailed information about specific framework implementations, see [Framework Implementations](#3). For comprehensive installation and dependency management, see [Installation and Dependencies](#8). For advanced training configuration and hyperparameter tuning, see [Command Line Interface and Training](#5).

## Prerequisites

BiT requires Python 3.6 or higher and supports three deep learning frameworks. Choose one framework and install its dependencies:

```bash
# For TensorFlow 2
pip install -r bit_tf2/requirements.txt

# For PyTorch  
pip install -r bit_pytorch/requirements.txt

# For JAX/Flax
pip install -r bit_jax/requirements.txt
```

The system automatically utilizes all available GPUs for training and supports both single-GPU and multi-GPU setups.

**Sources:** [README.md:21-30]()

## Model Selection and Download

BiT provides two pre-trained model families with multiple architecture variants:

| Model Family | Training Dataset | Use Case |
|--------------|------------------|----------|
| BiT-S | ILSVRC-2012 | Standard transfer learning |
| BiT-M | ImageNet-21k | Enhanced performance with larger pre-training |

### Available Architecture Variants

**Quick Start Architecture Selection**

```mermaid
graph TD
    Start["Select BiT Architecture"]
    
    Speed["Prioritize Speed?"]
    Accuracy["Prioritize Accuracy?"]
    Balanced["Balanced Performance?"]
    
    R50x1["R50x1<br/>ResNet-50 × 1<br/>Fastest"]
    R101x1["R101x1<br/>ResNet-101 × 1<br/>Fast"]
    R152x2["R152x2<br/>ResNet-152 × 2<br/>Balanced"]
    R50x3["R50x3<br/>ResNet-50 × 3<br/>High Accuracy"]
    R152x4["R152x4<br/>ResNet-152 × 4<br/>Highest Accuracy"]
    
    Start --> Speed
    Start --> Balanced  
    Start --> Accuracy
    
    Speed --> R50x1
    Speed --> R101x1
    Balanced --> R152x2
    Accuracy --> R50x3
    Accuracy --> R152x4
```

### Model Download Commands

Download models using `wget` with the following pattern:

```bash
# BiT-M (ImageNet-21k pre-trained) - Recommended
wget https://storage.googleapis.com/bit_models/BiT-M-R50x1.npz     # PyTorch/JAX
wget https://storage.googleapis.com/bit_models/BiT-M-R50x1.h5      # TensorFlow 2

# BiT-S (ILSVRC-2012 pre-trained)  
wget https://storage.googleapis.com/bit_models/BiT-S-R50x1.npz     # PyTorch/JAX
wget https://storage.googleapis.com/bit_models/BiT-S-R50x1.h5      # TensorFlow 2
```

Replace `R50x1` with your chosen architecture: `R101x1`, `R152x2`, `R50x3`, or `R152x4`.

**Sources:** [README.md:33-41](), [README.md:63-69]()

## Basic Training Workflow

The following diagram shows the relationship between model files, CLI commands, and framework implementations:

**BiT Training Pipeline Components**

```mermaid
graph LR
    subgraph "Model Storage"
        NPZ["*.npz files<br/>(PyTorch/JAX)"]
        H5["*.h5 files<br/>(TensorFlow 2)"]
    end
    
    subgraph "CLI Entry Points" 
        PyTorchCLI["bit_pytorch.train"]
        JAXCLI["bit_jax.train"] 
        TF2CLI["bit_tf2.train"]
    end
    
    subgraph "Training Modules"
        PyTorchTrain["bit_pytorch/train.py"]
        JAXTrain["bit_jax/train.py"]
        TF2Train["bit_tf2/train.py"]
    end
    
    subgraph "Shared Components"
        BitHyperRule["bit_hyperrule.py<br/>Hyperparameter rules"]
        BitCommon["bit_common.py<br/>Argument parsing"]
    end
    
    NPZ --> PyTorchCLI
    NPZ --> JAXCLI
    H5 --> TF2CLI
    
    PyTorchCLI --> PyTorchTrain
    JAXCLI --> JAXTrain  
    TF2CLI --> TF2Train
    
    BitHyperRule --> PyTorchTrain
    BitHyperRule --> JAXTrain
    BitHyperRule --> TF2Train
    
    BitCommon --> PyTorchTrain
    BitCommon --> JAXTrain
    BitCommon --> TF2Train
```

## Quick Start Training Commands

All frameworks share a unified command-line interface. The basic training command pattern is:

```bash
python3 -m bit_{pytorch|jax|tf2}.train \
    --name experiment_name \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

### Framework-Specific Examples

**PyTorch:**
```bash
python3 -m bit_pytorch.train \
    --name cifar10_pytorch_$(date +%F_%H%M%S) \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

**JAX/Flax:**
```bash
python3 -m bit_jax.train \
    --name cifar10_jax_$(date +%F_%H%M%S) \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

**TensorFlow 2:**
```bash
python3 -m bit_tf2.train \
    --name cifar10_tf2_$(date +%F_%H%M%S) \
    --model BiT-M-R50x1 \
    --logdir /tmp/bit_logs \
    --dataset cifar10
```

### Few-Shot Learning

For low-data scenarios, use the `--examples_per_class` flag:

```bash
python3 -m bit_pytorch.train \
    --name cifar10_fewshot \
    --model BiT-M-R50x1 \
    --dataset cifar10 \
    --examples_per_class 5
```

**Sources:** [README.md:42-52]()

## Interactive Notebooks

BiT provides Colaboratory notebooks for exploratory use without local setup requirements:

| Framework | Notebook Link |
|-----------|---------------|
| TensorFlow 2 | [big_transfer_tf2.ipynb](https://colab.research.google.com/github/google-research/big_transfer/blob/master/colabs/big_transfer_tf2.ipynb) |
| PyTorch | [big_transfer_pytorch.ipynb](https://colab.research.google.com/github/google-research/big_transfer/blob/master/colabs/big_transfer_pytorch.ipynb) |
| JAX/Flax | [big_transfer_jax.ipynb](https://colab.research.google.com/github/google-research/big_transfer/blob/master/colabs/big_transfer_jax.ipynb) |

These notebooks demonstrate model loading, fine-tuning, and evaluation workflows with pre-configured environments.

For detailed information about using these notebooks, see [Interactive Notebooks](#2.1).

**Sources:** [README.md:16-19]()

## Memory and Performance Optimization

For GPU setups with limited memory, use these optimization strategies:

### Batch Splitting (PyTorch)
```bash
python3 -m bit_pytorch.train \
    --model BiT-M-R50x1 \
    --dataset imagenet2012 \
    --batch_split 4  # Reduces memory by factor of 4
```

### Reduced Batch Size and Learning Rate
```bash
python3 -m bit_pytorch.train \
    --model BiT-M-R50x1 \
    --dataset cifar10 \
    --batch 128 \      # Reduced from default 512
    --base_lr 0.001    # Reduced from default 0.003
```

### Resolution Adjustment
Modify input resolution in `bit_hyperrule.py` to reduce memory consumption and computational requirements.

**Sources:** [README.md:102-114](), [README.md:120-122]()

## Pre-Fine-Tuned Models

For immediate use, BiT provides models already fine-tuned on ILSVRC-2012:

```bash
wget https://storage.googleapis.com/bit_models/BiT-M-R50x1-ILSVRC2012.npz
```

These models achieve competitive ImageNet performance without additional fine-tuning.

**Sources:** [README.md:54-61]()

## Expected Performance

When following the quick start instructions, expect these approximate results on CIFAR datasets using BiT-M-R50x1:

| Dataset | Examples/Class | Expected Accuracy |
|---------|----------------|-------------------|
| CIFAR-10 | 1 (few-shot) | ~54% |
| CIFAR-10 | 5 (few-shot) | ~83% |
| CIFAR-10 | Full dataset | ~97% |
| CIFAR-100 | 1 (few-shot) | ~35-37% |
| CIFAR-100 | 5 (few-shot) | ~65% |
| CIFAR-100 | Full dataset | ~86% |

**Sources:** [README.md:149-158]()

## Next Steps

After completing the quick start:

1. **Explore Advanced Training:** See [Command Line Interface and Training](#5) for comprehensive training options
2. **Framework Deep Dive:** Review [Framework Implementations](#3) for architecture-specific details  
3. **Custom Datasets:** Learn about data pipeline integration in [Data Pipeline and Preprocessing](#6)
4. **Model Architecture:** Understand BiT variants in [Model Architecture and Variants](#4)

---

# Page: Interactive Notebooks

# Interactive Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_pytorch/models.py](bit_pytorch/models.py)
- [colabs/big_transfer_jax.ipynb](colabs/big_transfer_jax.ipynb)
- [colabs/big_transfer_pytorch.ipynb](colabs/big_transfer_pytorch.ipynb)
- [colabs/big_transfer_tf2.ipynb](colabs/big_transfer_tf2.ipynb)

</details>



This document covers the Colaboratory notebooks provided for hands-on experimentation with Big Transfer (BiT) models across different deep learning frameworks. These notebooks serve as interactive tutorials that allow users to quickly experiment with BiT models without setting up the full command-line training environment.

For information about the underlying framework implementations that these notebooks demonstrate, see [Framework Implementations](#3). For command-line training workflows, see [Command Line Interface and Training](#5).

## Overview

The BiT repository provides three interactive Colaboratory notebooks, each demonstrating BiT model usage in a different deep learning framework:

| Notebook | Framework | Primary Use Cases |
|----------|-----------|-------------------|
| `big_transfer_tf2.ipynb` | TensorFlow 2 + TensorFlow Hub | Out-of-box inference, fine-tuning on tf_flowers |
| `big_transfer_jax.ipynb` | JAX/Flax | CIFAR-10 inference, 5-shot CIFAR-100 fine-tuning |
| `big_transfer_pytorch.ipynb` | PyTorch | Model loading, transfer learning workflows |

The notebooks provide a bridge between the research paper concepts and practical implementation, allowing users to experiment with pre-trained BiT models interactively in a web browser environment.

## Notebook Architecture and Workflow

```mermaid
graph TD
    subgraph "Interactive Notebook Ecosystem"
        subgraph "TensorFlow 2 Notebook"
            TF2Colab["big_transfer_tf2.ipynb"]
            TFHub["TensorFlow Hub Models"]
            TF2Models["hub.KerasLayer"]
        end
        
        subgraph "JAX/Flax Notebook"
            JAXColab["big_transfer_jax.ipynb"]
            JAXArch["Custom ResNet Implementation"]
            JAXWeights["transform_params function"]
        end
        
        subgraph "PyTorch Notebook"
            PyTorchColab["big_transfer_pytorch.ipynb"]
            PyTorchModels["PyTorch ResNetV2"]
        end
        
        subgraph "Model Storage"
            GCS["Google Cloud Storage"]
            TFHubRepo["TensorFlow Hub Repository"]
        end
        
        subgraph "Framework Implementations"
            BitTF2["bit_tf2/"]
            BitJAX["bit_jax/"]
            BitPyTorch["bit_pytorch/"]
        end
    end
    
    TF2Colab --> TFHub
    TFHub --> TF2Models
    TFHubRepo --> TF2Models
    
    JAXColab --> JAXArch
    JAXColab --> JAXWeights
    GCS --> JAXWeights
    
    PyTorchColab --> PyTorchModels
    GCS --> PyTorchModels
    
    TF2Colab -.-> BitTF2
    JAXColab -.-> BitJAX
    PyTorchColab -.-> BitPyTorch
```

Sources: [colabs/big_transfer_tf2.ipynb:1-703](), [colabs/big_transfer_jax.ipynb:1-703]()

## TensorFlow 2 Notebook Implementation

The TensorFlow 2 notebook demonstrates the most straightforward approach to using BiT models through TensorFlow Hub integration. The notebook loads pre-trained models directly from TensorFlow Hub URLs without requiring local weight management.

### Model Loading Pattern

```mermaid
graph LR
    subgraph "TensorFlow Hub Integration"
        ModelURL["model_url = 'https://tfhub.dev/google/bit/m-r50x1/1'"]
        HubLayer["hub.KerasLayer(model_url)"]
        KerasModel["module = hub.KerasLayer"]
    end
    
    subgraph "Usage Patterns"
        OutOfBox["Out-of-box Inference"]
        FineTune["Fine-tuning on tf_flowers"]
        ImageNet["ImageNet Classification"]
    end
    
    ModelURL --> HubLayer
    HubLayer --> KerasModel
    KerasModel --> OutOfBox
    KerasModel --> FineTune
    KerasModel --> ImageNet
```

The notebook provides two main model access patterns:
- **Feature extraction models**: `https://tfhub.dev/google/bit/m-{architecture}/1` for custom downstream tasks
- **Classification models**: `https://tfhub.dev/google/bit/m-{architecture}/ilsvrc2012_classification/1` for ImageNet labels

### Key Preprocessing Functions

The notebook includes helper functions for image preprocessing and visualization:

- `preprocess_image()`: Converts images to the expected format `[batch_size, height, width, num_channels]` with values in `[0,1]`
- `load_image_from_url()`: Downloads and preprocesses images from URLs
- `show_preds()`: Visualizes predictions with confidence scores

Sources: [colabs/big_transfer_tf2.ipynb:534-547](), [colabs/big_transfer_tf2.ipynb:569-605]()

## JAX/Flax Notebook Implementation

The JAX notebook provides a more detailed implementation that recreates the BiT architecture natively in JAX/Flax, demonstrating both model architecture and weight transformation processes.

### Custom Architecture Implementation

```mermaid
graph TD
    subgraph "JAX Architecture Components"
        ResNet["ResNet Module"]
        RootBlock["RootBlock"]
        ResidualBlock["ResidualBlock"]
        ResidualUnit["ResidualUnit"]
        GroupNorm["GroupNorm"]
        StdConv["StdConv"]
    end
    
    subgraph "Weight Management"
        TransformParams["transform_params function"]
        TFWeights["params_tf from .npz"]
        JAXParams["JAX parameter format"]
    end
    
    subgraph "Training Components"
        LossFn["cross_entropy_loss"]
        UpdateFn["update_fn with jax.jit"]
        OptimMomentum["optim.Momentum"]
    end
    
    ResNet --> RootBlock
    ResNet --> ResidualBlock
    ResidualBlock --> ResidualUnit
    ResidualUnit --> GroupNorm
    ResidualUnit --> StdConv
    
    TransformParams --> TFWeights
    TransformParams --> JAXParams
    JAXParams --> ResNet
    
    ResNet --> LossFn
    LossFn --> UpdateFn
    UpdateFn --> OptimMomentum
```

### Weight Transformation Process

The notebook implements a comprehensive weight transformation system to convert TensorFlow-format weights to JAX format. The `transform_params` function handles the mapping between different naming conventions:

- **Root block**: Maps `resnet/root_block/standardized_conv2d/kernel` to JAX format
- **Residual units**: Transforms block/unit/group structure with proper GroupNorm parameter handling
- **Head layer**: Handles both pre-trained and zero-initialized classification heads

The transformation accounts for different parameter shapes and naming conventions between TensorFlow and JAX implementations.

Sources: [colabs/big_transfer_jax.ipynb:322-360](), [colabs/big_transfer_jax.ipynb:285-320]()

## Training Workflows in Notebooks

### Inference Workflow

```mermaid
graph LR
    subgraph "Data Preparation"
        DataBuilder["tfds.builder('cifar10')"]
        Preprocessing["Image resize and normalization"]
        BatchData["data.batch(batch_size)"]
    end
    
    subgraph "Model Execution"
        LoadWeights["Load pre-trained weights"]
        ModelCall["model(batch['image'])"]
        Predictions["np.argmax(predictions)"]
    end
    
    subgraph "Evaluation"
        AccuracyCalc["Calculate accuracy"]
        Results["Print results"]
    end
    
    DataBuilder --> Preprocessing
    Preprocessing --> BatchData
    BatchData --> ModelCall
    LoadWeights --> ModelCall
    ModelCall --> Predictions
    Predictions --> AccuracyCalc
    AccuracyCalc --> Results
```

### Fine-tuning Workflow

The JAX notebook demonstrates few-shot learning on CIFAR-100 with only 5 examples per class:

1. **Data sampling**: Uses `np.random.choice` to select 5 samples per class from training data
2. **Learning rate scheduling**: Implements warmup and decay schedule via `get_lr(step)` function
3. **Optimization**: Uses momentum optimizer with `optim.Momentum(beta=0.9)`
4. **Evaluation**: Periodic accuracy computation on test set

The notebook achieves 63.7% accuracy on CIFAR-100 with only 500 training examples total (5 per class), demonstrating the effectiveness of transfer learning with BiT models.

Sources: [colabs/big_transfer_jax.ipynb:521-566](), [colabs/big_transfer_jax.ipynb:636-687]()

## Integration with Framework Implementations

The notebooks serve as accessible entry points to the more comprehensive framework implementations in the repository:

| Notebook Component | Framework Implementation |
|-------------------|-------------------------|
| JAX ResNet architecture | [bit_jax/models.py]() |
| TensorFlow Hub integration | [bit_tf2/models.py]() |
| Weight transformation | [bit_jax/tf2jax.py]() |
| Training loops | [bit_jax/train.py](), [bit_tf2/train.py]() |

The notebooks demonstrate core concepts that are fully implemented in the command-line training scripts, providing a stepping stone for users who want to transition from interactive experimentation to production training workflows.

Sources: [colabs/big_transfer_tf2.ipynb:1-703](), [colabs/big_transfer_jax.ipynb:1-703](), [bit_pytorch/models.py:1-191]()

---

# Page: Framework Implementations

# Framework Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bit_jax/models.py](bit_jax/models.py)
- [bit_pytorch/models.py](bit_pytorch/models.py)
- [colabs/big_transfer_pytorch.ipynb](colabs/big_transfer_pytorch.ipynb)

</details>



This document provides an overview of the three framework implementations in the Big Transfer repository: TensorFlow 2, PyTorch, and JAX/Flax. It covers their shared architecture, common interfaces, and model distribution mechanisms. For detailed implementation specifics, see [TensorFlow 2 Implementation](#3.1), [PyTorch Implementation](#3.2), and [JAX/Flax Implementation](#3.3).

## Multi-Framework Architecture

The Big Transfer repository provides equivalent implementations across three major deep learning frameworks, each maintaining consistent model architectures and training interfaces while leveraging framework-specific optimizations.

### Framework Implementation Structure

```mermaid
graph TB
    subgraph "Shared Components"
        BitCommon["bit_common.py<br/>CLI argument parsing"]
        BitHyperRule["bit_hyperrule.py<br/>Hyperparameter rules"]
        InputPipeline["input_pipeline.py<br/>Data preprocessing"]
    end
    
    subgraph "TensorFlow 2"
        TF2Train["bit_tf2/train.py"]
        TF2Models["bit_tf2/models.py"]
        TF2Norm["bit_tf2/normalization.py"]
    end
    
    subgraph "PyTorch"
        PyTorchTrain["bit_pytorch/train.py"]
        PyTorchModels["bit_pytorch/models.py<br/>ResNetV2 class"]
        PyTorchUtils["bit_pytorch/lbtoolbox.py"]
    end
    
    subgraph "JAX/Flax"
        JAXTrain["bit_jax/train.py"]
        JAXModels["bit_jax/models.py<br/>ResNet class"]
        JAXTF2JAX["bit_jax/tf2jax.py"]
    end
    
    BitCommon --> TF2Train
    BitCommon --> PyTorchTrain
    BitCommon --> JAXTrain
    
    BitHyperRule --> TF2Train
    BitHyperRule --> PyTorchTrain
    BitHyperRule --> JAXTrain
    
    InputPipeline --> TF2Train
    InputPipeline --> JAXTrain
```

Sources: [README.md:42-52](), [bit_jax/models.py:1-166](), [bit_pytorch/models.py:1-191]()

## Model Architecture Consistency

Each framework implements the same ResNet v2 architecture with identical components, ensuring reproducible results across platforms.

### Core Architecture Components

```mermaid
graph TD
    subgraph "PyTorch Implementation"
        PyTorchResNetV2["ResNetV2 class"]
        PyTorchBottleneck["PreActBottleneck class"]
        PyTorchStdConv["StdConv2d class"]
        PyTorchKnownModels["KNOWN_MODELS OrderedDict"]
    end
    
    subgraph "JAX/Flax Implementation"
        JAXResNet["ResNet class"]
        JAXResidualUnit["ResidualUnit class"]
        JAXStdConv["StdConv class"]
        JAXKnownModels["KNOWN_MODELS dict"]
    end
    
    subgraph "Shared Architecture"
        GroupNorm["Group Normalization<br/>32 groups"]
        WeightStd["Weight Standardization"]
        PreActivation["Pre-activation Structure"]
        BottleneckBlocks["Bottleneck Residual Blocks"]
    end
    
    PyTorchResNetV2 --> GroupNorm
    PyTorchBottleneck --> PreActivation
    PyTorchStdConv --> WeightStd
    
    JAXResNet --> GroupNorm
    JAXResidualUnit --> PreActivation
    JAXStdConv --> WeightStd
    
    GroupNorm --> BottleneckBlocks
    PreActivation --> BottleneckBlocks
```

Sources: [bit_pytorch/models.py:110-176](), [bit_jax/models.py:124-166]()

## Model Distribution and Format Compatibility

Pre-trained models are distributed in framework-specific formats from Google Cloud Storage, with automatic format handling through the unified command-line interface.

### Model Format and Loading Flow

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant GCS as "Google Cloud Storage"
    participant PyTorchLoader as "PyTorch Model Loader"
    participant JAXLoader as "JAX Model Loader"
    participant TF2Loader as "TF2 Model Loader"
    
    CLI->>GCS: "Request BiT-M-R50x1"
    
    alt PyTorch/JAX Format
        GCS-->>CLI: "BiT-M-R50x1.npz"
        CLI->>PyTorchLoader: "load_from() method"
        CLI->>JAXLoader: "Parameter transformation"
    else TensorFlow Format
        GCS-->>CLI: "BiT-M-R50x1.h5"
        CLI->>TF2Loader: "load_weights() method"
    end
    
    Note over CLI,TF2Loader: "Unified python3 -m bit_{framework}.train interface"
```

Sources: [README.md:35-44](), [bit_pytorch/models.py:160-175]()

## Command-Line Interface Unification

All three frameworks share an identical command-line interface pattern, providing consistent user experience across implementations.

### CLI Command Structure

| Framework | Command Pattern | Model Format |
|-----------|----------------|--------------|
| TensorFlow 2 | `python3 -m bit_tf2.train` | `.h5` |
| PyTorch | `python3 -m bit_pytorch.train` | `.npz` |
| JAX/Flax | `python3 -m bit_jax.train` | `.npz` |

### Common CLI Arguments

```mermaid
graph LR
    subgraph "Shared Arguments"
        ModelArg["--model<br/>BiT-M-R50x1, BiT-S-R101x1, etc."]
        DatasetArg["--dataset<br/>cifar10, cifar100, imagenet2012"]
        LogdirArg["--logdir<br/>Training log directory"]
        NameArg["--name<br/>Experiment identifier"]
        ExamplesArg["--examples_per_class<br/>Few-shot learning"]
    end
    
    subgraph "Framework-Specific Arguments"
        BatchSplit["--batch_split<br/>(PyTorch only)"]
        TPUArg["--tpu<br/>(JAX/TF2 only)"]
    end
    
    ModelArg --> BatchSplit
    DatasetArg --> TPUArg
```

Sources: [README.md:44-52](), [README.md:112-113]()

## Model Variant Definitions

Each framework maintains a `KNOWN_MODELS` collection that maps model names to architecture configurations, ensuring consistent model instantiation across frameworks.

### Model Architecture Mapping

| Model Name | Architecture | Width Factor | Layers | Block Configuration |
|------------|-------------|--------------|--------|-------------------|
| `BiT-M-R50x1` | ResNet-50 | 1 | 50 | `[3, 4, 6, 3]` |
| `BiT-M-R101x1` | ResNet-101 | 1 | 101 | `[3, 4, 23, 3]` |
| `BiT-M-R50x3` | ResNet-50 | 3 | 50 | `[3, 4, 6, 3]` |
| `BiT-M-R152x2` | ResNet-152 | 2 | 152 | `[3, 8, 36, 3]` |
| `BiT-M-R152x4` | ResNet-152 | 4 | 152 | `[3, 8, 36, 3]` |

### Framework-Specific Model Definitions

```mermaid
graph TB
    subgraph "PyTorch KNOWN_MODELS"
        PyTorchR50x1["'BiT-M-R50x1'<br/>ResNetV2([3,4,6,3], 1)"]
        PyTorchR101x1["'BiT-M-R101x1'<br/>ResNetV2([3,4,23,3], 1)"]
        PyTorchR152x2["'BiT-M-R152x2'<br/>ResNetV2([3,8,36,3], 2)"]
    end
    
    subgraph "JAX KNOWN_MODELS"
        JAXR50x1["'BiT-M-R50x1'<br/>ResNet.partial(num_layers=50, width_factor=1)"]
        JAXR101x1["'BiT-M-R101x1'<br/>ResNet.partial(num_layers=101, width_factor=1)"]
        JAXR152x2["'BiT-M-R152x2'<br/>ResNet.partial(num_layers=152, width_factor=2)"]
    end
    
    subgraph "Shared Architecture"
        ResNetV2["ResNet v2 with<br/>Pre-activation"]
        GroupNorm32["GroupNorm (32 groups)"]
        StdConv["Standardized Convolution"]
    end
    
    PyTorchR50x1 --> ResNetV2
    PyTorchR101x1 --> ResNetV2
    PyTorchR152x2 --> ResNetV2
    
    JAXR50x1 --> ResNetV2
    JAXR101x1 --> ResNetV2
    JAXR152x2 --> ResNetV2
    
    ResNetV2 --> GroupNorm32
    ResNetV2 --> StdConv
```

Sources: [bit_pytorch/models.py:177-190](), [bit_jax/models.py:161-165]()

## Implementation Differences

While maintaining architectural consistency, each framework leverages specific optimizations and features:

### Framework-Specific Features

| Feature | PyTorch | JAX/Flax | TensorFlow 2 |
|---------|---------|----------|--------------|
| Batch Splitting | `--batch_split` flag | Not available | Not available |
| Weight Loading | `load_from()` method | Parameter transformation | `load_weights()` |
| Memory Optimization | Micro-batching support | JIT compilation | Graph optimization |
| Data Pipeline | torchvision | tensorflow_datasets | tensorflow_datasets |

### Weight Conversion Utilities

```mermaid
graph LR
    subgraph "Weight Format Conversion"
        TFWeights["TensorFlow Weights<br/>HWIO format"]
        PyTorchWeights["PyTorch Weights<br/>OIHW format"]
        JAXWeights["JAX Weights<br/>Parameter trees"]
    end
    
    subgraph "Conversion Functions"
        TF2TH["tf2th() function<br/>bit_pytorch/models.py"]
        TF2JAX["tf2jax.py<br/>bit_jax/tf2jax.py"]
    end
    
    TFWeights --> TF2TH
    TF2TH --> PyTorchWeights
    
    TFWeights --> TF2JAX
    TF2JAX --> JAXWeights
```

Sources: [bit_pytorch/models.py:45-49](), [bit_jax/tf2jax.py:1]()

The framework implementations provide equivalent functionality with consistent interfaces, enabling researchers to use their preferred framework while maintaining reproducibility across the Big Transfer ecosystem.

---

# Page: TensorFlow 2 Implementation

# TensorFlow 2 Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_tf2/models.py](bit_tf2/models.py)
- [bit_tf2/normalization.py](bit_tf2/normalization.py)
- [bit_tf2/train.py](bit_tf2/train.py)
- [colabs/big_transfer_tf2.ipynb](colabs/big_transfer_tf2.ipynb)

</details>



This document covers the TensorFlow 2 implementation of Big Transfer (BiT) models, including the ResNet architecture, custom layers, training pipeline, and model loading mechanisms. For information about PyTorch implementation, see [PyTorch Implementation](#3.2). For JAX/Flax implementation, see [JAX/Flax Implementation](#3.3).

## Architecture Overview

The TensorFlow 2 implementation provides a complete ResNet-based architecture with custom normalization and convolution layers optimized for transfer learning. The implementation is structured around three main components: model definition, normalization layers, and training orchestration.

```mermaid
graph TD
    subgraph "bit_tf2 Package"
        Models["models.py<br/>ResnetV2, BottleneckV2Unit<br/>StandardizedConv2D"]
        Norm["normalization.py<br/>GroupNormalization<br/>group_normalize"]
        Train["train.py<br/>main, BiTLRSched<br/>reshape_for_keras"]
    end
    
    subgraph "External Dependencies"
        Common["bit_common<br/>setup_logger, argparser"]
        HyperRule["bit_hyperrule<br/>get_lr, get_schedule"]
        Pipeline["input_pipeline_tf2_or_jax<br/>get_data, get_dataset_info"]
    end
    
    subgraph "TensorFlow Components"
        TF["tensorflow.compat.v2"]
        Keras["tf.keras.layers<br/>tf.keras.Model"]
        Strategy["tf.distribute.MirroredStrategy"]
    end
    
    Models --> Norm
    Train --> Models
    Train --> Common
    Train --> HyperRule
    Train --> Pipeline
    
    Models --> TF
    Norm --> TF
    Train --> Keras
    Train --> Strategy
```

**Sources:** [bit_tf2/models.py:15-279](), [bit_tf2/normalization.py:15-140](), [bit_tf2/train.py:15-154]()

## Core Model Architecture

The `ResnetV2` class implements the main model architecture following the ResNet v2 design with pre-activation and skip connections. The model is built using custom layers optimized for transfer learning scenarios.

```mermaid
graph TB
    subgraph "ResnetV2 Model Structure"
        Input["Input<br/>(batch, height, width, 3)"]
        Root["_root<br/>root_block"]
        Block1["_blocks[0]<br/>block1"]
        Block2["_blocks[1]<br/>block2"]
        Block3["_blocks[2]<br/>block3"]
        Block4["_blocks[3]<br/>block4"]
        PreHead["_pre_head<br/>GroupNormalization + ReLU + GlobalAveragePooling2D"]
        Head["_head<br/>tf.keras.layers.Dense"]
        Output["Output<br/>(batch, num_outputs)"]
    end
    
    subgraph "Root Block Components"
        RootPad["PaddingFromKernelSize(7)"]
        RootConv["StandardizedConv2D"]
        RootPool["MaxPool2D"]
    end
    
    subgraph "Block Components"
        Unit1["BottleneckV2Unit"]
        Unit2["BottleneckV2Unit"]
        UnitN["..."]
    end
    
    Input --> Root
    Root --> Block1
    Block1 --> Block2
    Block2 --> Block3
    Block3 --> Block4
    Block4 --> PreHead
    PreHead --> Head
    Head --> Output
    
    Root -.-> RootPad
    RootPad -.-> RootConv
    RootConv -.-> RootPool
    
    Block1 -.-> Unit1
    Unit1 -.-> Unit2
    Unit2 -.-> UnitN
```

**Sources:** [bit_tf2/models.py:178-265](), [bit_tf2/models.py:212-231](), [bit_tf2/models.py:233-241]()

## Custom Layers and Components

### StandardizedConv2D

The `StandardizedConv2D` layer implements kernel standardization as described in the Weight Standardization paper. This technique normalizes convolution kernels before applying the convolution operation.

Key implementation details:
- Inherits from `tf.keras.layers.Conv2D`
- Standardizes kernels by subtracting mean and dividing by standard deviation
- Uses epsilon value of `1e-10` for numerical stability

**Sources:** [bit_tf2/models.py:57-84]()

### GroupNormalization

The `GroupNormalization` layer provides an alternative to batch normalization that works well across different batch sizes and is particularly effective for transfer learning.

Key features:
- Supports both fixed `num_groups` (default 32) and `group_size` parameters
- Creates learnable `gamma` and `beta` parameters
- Normalizes over spatial and group dimensions while preserving batch and cross-group independence

**Sources:** [bit_tf2/normalization.py:84-140](), [bit_tf2/normalization.py:20-82]()

### BottleneckV2Unit

The `BottleneckV2Unit` implements the ResNet v2 bottleneck block with pre-activation design:

```mermaid
graph TD
    Input["x (input)"]
    
    subgraph "Unit A"
        UnitA_GN["GroupNormalization"]
        UnitA_ReLU["ReLU"]
        UnitA_Conv["StandardizedConv2D<br/>(1x1, filters)"]
    end
    
    subgraph "Unit B"
        UnitB_GN["GroupNormalization"]
        UnitB_ReLU["ReLU"]
        UnitB_Pad["PaddingFromKernelSize(3)"]
        UnitB_Conv["StandardizedConv2D<br/>(3x3, stride)"]
    end
    
    subgraph "Unit C"
        UnitC_GN["GroupNormalization"]
        UnitC_ReLU["ReLU"]
        UnitC_Conv["StandardizedConv2D<br/>(1x1, 4*filters)"]
    end
    
    Projection["Projection<br/>(if needed)"]
    Add["Add (residual)"]
    Output["Output"]
    
    Input --> UnitA_GN
    UnitA_GN --> UnitA_ReLU
    UnitA_ReLU --> UnitA_Conv
    UnitA_Conv --> UnitB_GN
    UnitB_GN --> UnitB_ReLU
    UnitB_ReLU --> UnitB_Pad
    UnitB_Pad --> UnitB_Conv
    UnitB_Conv --> UnitC_GN
    UnitC_GN --> UnitC_ReLU
    UnitC_ReLU --> UnitC_Conv
    UnitC_Conv --> Add
    
    Input --> Projection
    Projection --> Add
    Add --> Output
```

**Sources:** [bit_tf2/models.py:86-176]()

## Model Configuration and Loading

The implementation supports multiple pre-trained model variants defined in `KNOWN_MODELS` and `NUM_UNITS` dictionaries:

| Model | Architecture | Units | GCS Path |
|-------|-------------|-------|----------|
| BiT-S-R50x1 | ResNet-50 × 1 | (3, 4, 6, 3) | gs://bit_models/BiT-S-R50x1.h5 |
| BiT-S-R101x1 | ResNet-101 × 1 | (3, 4, 23, 3) | gs://bit_models/BiT-S-R101x1.h5 |
| BiT-M-R50x3 | ResNet-50 × 3 | (3, 4, 6, 3) | gs://bit_models/BiT-M-R50x3.h5 |
| BiT-M-R152x4 | ResNet-152 × 4 | (3, 8, 36, 3) | gs://bit_models/BiT-M-R152x4.h5 |

The model loading process involves:
1. Downloading pre-trained weights from Google Cloud Storage
2. Creating model with original output dimension (21843 classes)
3. Loading pre-trained weights
4. Replacing final classification head for target dataset

**Sources:** [bit_tf2/models.py:267-278](), [bit_tf2/train.py:56-62](), [bit_tf2/train.py:96-116]()

## Training Pipeline

### Learning Rate Scheduling

The `BiTLRSched` callback implements the BiT learning rate schedule using the hyperrule module:

```python
class BiTLRSched(tf.keras.callbacks.Callback):
  def on_train_batch_begin(self, batch, logs=None):
    lr = bit_hyperrule.get_lr(self.step, self.num_samples, self.base_lr)
    tf.keras.backend.set_value(self.model.optimizer.lr, lr)
```

**Sources:** [bit_tf2/train.py:37-47]()

### Distributed Training Setup

The training script supports multi-GPU training through `tf.distribute.MirroredStrategy`:

```mermaid
graph LR
    subgraph "Training Pipeline Flow"
        DatasetInfo["input_pipeline.get_dataset_info()"]
        Strategy["tf.distribute.MirroredStrategy()"]
        DataPipeline["input_pipeline.get_data()"]
        ModelCreation["models.ResnetV2()"]
        WeightLoading["model.load_weights()"]
        HeadReplacement["Replace classification head"]
        Training["model.fit()"]
    end
    
    DatasetInfo --> DataPipeline
    Strategy --> ModelCreation
    DataPipeline --> Training
    ModelCreation --> WeightLoading
    WeightLoading --> HeadReplacement
    HeadReplacement --> Training
```

**Sources:** [bit_tf2/train.py:67-70](), [bit_tf2/train.py:96-139]()

### Data Preprocessing

The `reshape_for_keras` function adapts the input pipeline format for Keras compatibility:

- Reshapes images to `(batch_size, crop_size, crop_size, 3)`
- Reshapes labels to `(batch_size, -1)`
- Returns tuple format expected by Keras `(features, labels)`

**Sources:** [bit_tf2/train.py:31-35](), [bit_tf2/train.py:91-94]()

## Usage Patterns

### Interactive Notebook Usage

The TensorFlow Hub integration allows for easy model loading in notebooks:

```python
model_url = "https://tfhub.dev/google/bit/m-r50x1/1"
module = hub.KerasLayer(model_url)
```

**Sources:** [colabs/big_transfer_tf2.ipynb:475-476]()

### Command Line Training

The training script can be executed with various configuration options:

```bash
python3 -m bit_tf2.train --model BiT-M-R50x1 --dataset cifar10 --batch 128
```

**Sources:** [bit_tf2/train.py:147-153]()

The implementation integrates with shared infrastructure including `bit_common` for argument parsing and logging, `bit_hyperrule` for hyperparameter configuration, and `input_pipeline_tf2_or_jax` for data loading, ensuring consistency across the BiT ecosystem while providing TensorFlow 2-specific optimizations.

---

# Page: PyTorch Implementation

# PyTorch Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_pytorch/fewshot.py](bit_pytorch/fewshot.py)
- [bit_pytorch/lbtoolbox.py](bit_pytorch/lbtoolbox.py)
- [bit_pytorch/models.py](bit_pytorch/models.py)
- [bit_pytorch/train.py](bit_pytorch/train.py)
- [colabs/big_transfer_pytorch.ipynb](colabs/big_transfer_pytorch.ipynb)

</details>



This document covers the PyTorch implementation of Big Transfer (BiT) models, including the ResNetV2 architecture, training pipeline, weight loading mechanisms, and few-shot learning utilities. For information about the TensorFlow 2 implementation, see [TensorFlow 2 Implementation](#3.1). For details about the JAX/Flax implementation, see [JAX/Flax Implementation](#3.3).

## Model Architecture

The PyTorch implementation centers around the `ResNetV2` class, which implements a pre-activation ResNet architecture with Weight Standardization and GroupNorm. The model uses bottleneck blocks and supports various width factors to create different model variants.

### Core Architecture Components

```mermaid
graph TD
    ResNetV2["ResNetV2<br/>(Main Model Class)"] --> root["root<br/>(Initial Conv + Pool)"]
    ResNetV2 --> body["body<br/>(4 Block Groups)"]
    ResNetV2 --> head["head<br/>(Classification Head)"]
    
    root --> StdConv2d_root["StdConv2d<br/>(7x7, stride=2)"]
    root --> ConstantPad2d["ConstantPad2d<br/>(padding=1)"]
    root --> MaxPool2d["MaxPool2d<br/>(3x3, stride=2)"]
    
    body --> block1["block1<br/>(256*wf channels)"]
    body --> block2["block2<br/>(512*wf channels)"]
    body --> block3["block3<br/>(1024*wf channels)"]
    body --> block4["block4<br/>(2048*wf channels)"]
    
    block1 --> PreActBottleneck1["PreActBottleneck<br/>(units 1-N)"]
    block2 --> PreActBottleneck2["PreActBottleneck<br/>(units 1-N)"]
    block3 --> PreActBottleneck3["PreActBottleneck<br/>(units 1-N)"]
    block4 --> PreActBottleneck4["PreActBottleneck<br/>(units 1-N)"]
    
    head --> GroupNorm["GroupNorm<br/>(32 groups)"]
    head --> ReLU["ReLU<br/>(inplace=True)"]
    head --> AdaptiveAvgPool2d["AdaptiveAvgPool2d<br/>(output_size=1)"]
    head --> Conv2d_head["Conv2d<br/>(1x1, bias=True)"]
```

Sources: [bit_pytorch/models.py:110-154]()

### Bottleneck Block Structure

The `PreActBottleneck` class implements the core building block with pre-activation and Weight Standardization:

```mermaid
graph TD
    input["Input Tensor"] --> gn1["GroupNorm<br/>(32 groups)"]
    gn1 --> relu1["ReLU<br/>(inplace=True)"]
    relu1 --> split{"Split Path"}
    
    split --> residual["Residual Branch"]
    split --> conv_branch["Convolution Branch"]
    
    residual --> downsample["downsample<br/>(if stride != 1 or cin != cout)"]
    downsample --> add["Addition"]
    
    conv_branch --> conv1["StdConv2d<br/>(1x1 conv)"]
    conv1 --> gn2["GroupNorm<br/>(32 groups)"] 
    gn2 --> relu2["ReLU<br/>(inplace=True)"]
    relu2 --> conv2["StdConv2d<br/>(3x3 conv, stride)"]
    conv2 --> gn3["GroupNorm<br/>(32 groups)"]
    gn3 --> relu3["ReLU<br/>(inplace=True)"]
    relu3 --> conv3["StdConv2d<br/>(1x1 conv)"]
    conv3 --> add
    
    add --> output["Output Tensor"]
```

Sources: [bit_pytorch/models.py:52-91]()

### Weight Standardization

The `StdConv2d` class extends `nn.Conv2d` to implement Weight Standardization, which normalizes convolutional weights:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `StdConv2d` | Extends `nn.Conv2d` | Applies weight standardization during forward pass |
| Weight Normalization | `(w - m) / torch.sqrt(v + 1e-10)` | Normalizes weights by mean and variance |
| Variance Calculation | `torch.var_mean(w, dim=[1, 2, 3])` | Computes statistics across spatial and input dimensions |

Sources: [bit_pytorch/models.py:25-32]()

## Weight Loading and Conversion

The PyTorch implementation includes utilities to load pre-trained weights from TensorFlow format (`.npz` files) and convert them to PyTorch format.

### Weight Conversion Process

```mermaid
graph LR
    tf_weights["TensorFlow Weights<br/>(.npz format)"] --> tf2th["tf2th()<br/>(Conversion Function)"]
    tf2th --> check_dims{"Check Dimensions"}
    check_dims -->|"ndim == 4"| transpose["Transpose<br/>[3,2,0,1]<br/>(HWIO → OIHW)"]
    check_dims -->|"ndim != 4"| direct["Direct Conversion"]
    transpose --> torch_tensor["PyTorch Tensor"]
    direct --> torch_tensor
    torch_tensor --> model_load["Model.load_from()"]
```

Sources: [bit_pytorch/models.py:45-49]()

### Model Loading Interface

The `ResNetV2` class provides a `load_from()` method that handles loading weights from TensorFlow checkpoints:

| Method | Parameters | Functionality |
|--------|------------|---------------|
| `load_from()` | `weights`, `prefix='resnet/'` | Loads all model weights from numpy dictionary |
| `PreActBottleneck.load_from()` | `weights`, `prefix=''` | Loads individual block weights |
| Weight Mapping | TensorFlow names → PyTorch parameters | Maps between framework-specific naming conventions |

Sources: [bit_pytorch/models.py:160-174](), [bit_pytorch/models.py:93-107]()

## Training Pipeline

The training pipeline in `train.py` provides a complete fine-tuning workflow with support for various datasets, mixup augmentation, and evaluation.

### Training Flow

```mermaid
graph TD
    start["Start Training"] --> setup["Setup<br/>(Logger, Device, Model)"]
    setup --> load_model["Load Pre-trained Model<br/>(models.KNOWN_MODELS)"]
    load_model --> data_prep["Prepare Data<br/>(mktrainval)"]
    data_prep --> optimizer["Setup Optimizer<br/>(SGD, lr=0.003, momentum=0.9)"]
    optimizer --> train_loop["Training Loop<br/>(recycle iterator)"]
    
    train_loop --> lr_schedule["Learning Rate Schedule<br/>(bit_hyperrule.get_lr)"]
    lr_schedule --> mixup_check{"Mixup Enabled?"}
    mixup_check -->|"Yes"| mixup_data["mixup_data()<br/>(Data Augmentation)"]
    mixup_check -->|"No"| forward["Forward Pass"]
    mixup_data --> forward
    
    forward --> loss_calc["Loss Calculation<br/>(CrossEntropyLoss)"]
    loss_calc --> backward["Backward Pass<br/>(Gradient Accumulation)"]
    backward --> update_check{"Accumulation Complete?"}
    update_check -->|"Yes"| optimizer_step["Optimizer Step"]
    update_check -->|"No"| train_loop
    optimizer_step --> eval_check{"Evaluation Step?"}
    eval_check -->|"Yes"| run_eval["run_eval()<br/>(Validation)"]
    eval_check -->|"No"| train_loop
    run_eval --> train_loop
```

Sources: [bit_pytorch/train.py:158-278]()

### Key Training Functions

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `mktrainval()` | Dataset preparation | CIFAR-10/100, ImageNet support, few-shot sampling |
| `run_eval()` | Model evaluation | Top-1/Top-5 accuracy, loss computation |
| `mixup_data()` | Data augmentation | Mixup implementation for improved generalization |
| `topk()` | Accuracy calculation | Top-k accuracy metrics |

Sources: [bit_pytorch/train.py:49-106](), [bit_pytorch/train.py:108-142](), [bit_pytorch/train.py:145-156](), [bit_pytorch/train.py:34-39]()

## Few-shot Learning Support

The `fewshot.py` module provides utilities for creating few-shot datasets by sampling specific numbers of examples per class.

### Few-shot Sampling Process

```mermaid
graph TD
    dataset["Input Dataset"] --> find_indices["find_fewshot_indices()<br/>(Main Function)"]
    find_indices --> transform["Minimal Transform<br/>(CenterCrop(1), ToTensor)"]
    transform --> dataloader["DataLoader<br/>(batch_size=1024, shuffle=True)"]
    dataloader --> iter_data["AddIndexIter<br/>(Custom Iterator)"]
    
    iter_data --> collect["Collect Indices<br/>(per_label_indices)"]
    collect --> deque["Deque<br/>(maxlen=n_shots)"]
    deque --> check_complete{"All Classes<br/>Complete?"}
    check_complete -->|"No"| iter_data
    check_complete -->|"Yes"| shuffle["Shuffle Indices"]
    shuffle --> return["Return Indices"]
```

Sources: [bit_pytorch/fewshot.py:51-69](), [bit_pytorch/fewshot.py:38-48]()

### Few-shot Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `AddIndexIter` | Custom DataLoader iterator | Returns both data and indices |
| `find_indices_loader()` | Index collection logic | Finds n_shots examples per class |
| `defaultdict(partial(deque, maxlen=n_shots))` | Storage structure | Efficiently limits examples per class |

Sources: [bit_pytorch/fewshot.py:29-35](), [bit_pytorch/fewshot.py:38-48]()

## Available Model Variants

The `KNOWN_MODELS` dictionary defines all available pre-trained model variants:

### Model Configurations

| Model Name | Architecture | Width Factor | Block Units | Parameters |
|------------|-------------|--------------|-------------|------------|
| `BiT-M-R50x1` | ResNet-50 | 1 | `[3, 4, 6, 3]` | ~25M |
| `BiT-M-R50x3` | ResNet-50 | 3 | `[3, 4, 6, 3]` | ~212M |
| `BiT-M-R101x1` | ResNet-101 | 1 | `[3, 4, 23, 3]` | ~44M |
| `BiT-M-R101x3` | ResNet-101 | 3 | `[3, 4, 23, 3]` | ~387M |
| `BiT-M-R152x2` | ResNet-152 | 2 | `[3, 8, 36, 3]` | ~236M |
| `BiT-M-R152x4` | ResNet-152 | 4 | `[3, 8, 36, 3]` | ~928M |
| `BiT-S-R50x1` | ResNet-50 | 1 | `[3, 4, 6, 3]` | ~25M |
| `BiT-S-R50x3` | ResNet-50 | 3 | `[3, 4, 6, 3]` | ~212M |
| `BiT-S-R101x1` | ResNet-101 | 1 | `[3, 4, 23, 3]` | ~44M |
| `BiT-S-R101x3` | ResNet-101 | 3 | `[3, 4, 23, 3]` | ~387M |
| `BiT-S-R152x2` | ResNet-152 | 2 | `[3, 8, 36, 3]` | ~236M |
| `BiT-S-R152x4` | ResNet-152 | 4 | `[3, 8, 36, 3]` | ~928M |

Sources: [bit_pytorch/models.py:177-190]()

## Utility Components

The `lbtoolbox.py` module provides training utilities for profiling, signal handling, and data management.

### Training Utilities

```mermaid
graph TD
    utilities["Training Utilities"] --> Uninterrupt["Uninterrupt<br/>(Graceful Interruption)"]
    utilities --> Chrono["Chrono<br/>(Performance Profiling)"]
    utilities --> Timer["Timer<br/>(Context Timing)"]
    utilities --> data_utils["Data Utilities<br/>(create_dat, load_dat)"]
    
    Uninterrupt --> signal_handling["Signal Handling<br/>(SIGINT, SIGTERM)"]
    Chrono --> timing_collection["Timing Collection<br/>(OrderedDict)"]
    Chrono --> performance_report["Performance Report<br/>(__str__ method)"]
    
    Timer --> context_manager["Context Manager<br/>(__enter__, __exit__)"]
    data_utils --> memmap["Memory Mapping<br/>(numpy.memmap)"]
    data_utils --> metadata["JSON Metadata<br/>(shape, dtype)"]
```

Sources: [bit_pytorch/lbtoolbox.py:26-69](), [bit_pytorch/lbtoolbox.py:85-112](), [bit_pytorch/lbtoolbox.py:71-82](), [bit_pytorch/lbtoolbox.py:115-149]()

### Key Utility Classes

| Class | Purpose | Usage in Training |
|-------|---------|-------------------|
| `Uninterrupt` | Graceful interrupt handling | Allows clean training termination |
| `Chrono` | Performance profiling | Measures training phase timings |
| `Timer` | Context-based timing | Individual operation timing |

Sources: [bit_pytorch/lbtoolbox.py:26-69](), [bit_pytorch/lbtoolbox.py:85-112](), [bit_pytorch/lbtoolbox.py:71-82]()

## Integration with Common Components

The PyTorch implementation integrates with shared components from the repository:

### Shared Component Integration

| Component | Module | Integration Point |
|-----------|--------|-------------------|
| Argument Parsing | `bit_common` | `bit_common.argparser()` |
| Hyperparameter Rules | `bit_hyperrule` | `get_lr()`, `get_mixup()`, `get_resolution_from_dataset()` |
| Logging Setup | `bit_common` | `bit_common.setup_logger()` |

Sources: [bit_pytorch/train.py:30-31](), [bit_pytorch/train.py:159](), [bit_pytorch/train.py:203](), [bit_pytorch/train.py:225]()

The PyTorch implementation provides a complete, self-contained system for fine-tuning BiT models while leveraging the shared infrastructure for consistency across framework implementations.

---

# Page: JAX/Flax Implementation

# JAX/Flax Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_jax/models.py](bit_jax/models.py)
- [bit_jax/tf2jax.py](bit_jax/tf2jax.py)
- [bit_jax/train.py](bit_jax/train.py)
- [colabs/big_transfer_jax.ipynb](colabs/big_transfer_jax.ipynb)

</details>



This document covers the JAX/Flax implementation of Big Transfer (BiT) models, including the neural network architecture, parameter transformation utilities, and training pipeline. The JAX implementation provides functional programming paradigms and automatic differentiation capabilities for BiT model training and inference.

For TensorFlow 2 implementation details, see [TensorFlow 2 Implementation](#3.1). For PyTorch implementation, see [PyTorch Implementation](#3.2). For command-line interface usage across all frameworks, see [Command Line Interface and Training](#5).

## Architecture Overview

The JAX/Flax implementation mirrors the ResNetV2 architecture used in other BiT implementations while leveraging JAX's functional programming model and Flax's neural network abstractions.

**JAX/Flax Implementation Architecture**

```mermaid
graph TD
    subgraph "JAX/Flax Components"
        ResNet["ResNet<br/>Main model class"]
        RootBlock["RootBlock<br/>Initial conv + pooling"]
        ResidualBlock["ResidualBlock<br/>Multiple ResidualUnits"]
        ResidualUnit["ResidualUnit<br/>Bottleneck block"]
        GroupNorm["GroupNorm<br/>Normalization layer"]
        StdConv["StdConv<br/>Standardized convolution"]
    end
    
    subgraph "Parameter Transformation"
        tf2jax["tf2jax.transform_params<br/>TF → JAX weight mapping"]
        KNOWN_MODELS["KNOWN_MODELS<br/>Model configurations"]
    end
    
    subgraph "Training Pipeline"
        TrainMain["train.main<br/>Training orchestration"]
        UpdateFn["update_fn<br/>pmap training step"]
        LossFn["loss_fn<br/>Cross-entropy loss"]
        CrossEntropyLoss["cross_entropy_loss<br/>Loss computation"]
    end
    
    ResNet --> RootBlock
    ResNet --> ResidualBlock
    ResidualBlock --> ResidualUnit
    ResidualUnit --> GroupNorm
    ResidualUnit --> StdConv
    RootBlock --> StdConv
    
    KNOWN_MODELS --> ResNet
    tf2jax --> TrainMain
    ResNet --> TrainMain
    TrainMain --> UpdateFn
    UpdateFn --> LossFn
    LossFn --> CrossEntropyLoss
```

Sources: [bit_jax/models.py:124-152](), [bit_jax/train.py:35-146](), [bit_jax/tf2jax.py:19-54]()

## Model Architecture Components

### Core Neural Network Modules

The JAX implementation defines several key neural network components using Flax's module system:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `ResNet` | Main model class | Configurable layers, width factor support |
| `ResidualUnit` | Bottleneck block | Pre-activation, group normalization |
| `ResidualBlock` | Block container | Multiple units with stride control |
| `RootBlock` | Initial processing | 7×7 conv + max pooling |
| `GroupNorm` | Normalization | Group-based normalization |
| `StdConv` | Standardized convolution | Weight standardization |

**Model Component Relationships**

```mermaid
graph TD
    Input["Input Image<br/>[batch, height, width, 3]"]
    
    subgraph "RootBlock Processing"
        FixedPadding1["fixed_padding<br/>7x7 kernel padding"]
        StdConvRoot["StdConv<br/>conv_root 7x7/2"]
        FixedPadding2["fixed_padding<br/>3x3 kernel padding"]
        MaxPool["nn.max_pool<br/>3x3/2"]
    end
    
    subgraph "Residual Blocks"
        Block1["ResidualBlock<br/>block1"]
        Block2["ResidualBlock<br/>block2 stride=2"]
        Block3["ResidualBlock<br/>block3 stride=2"]
        Block4["ResidualBlock<br/>block4 stride=2"]
    end
    
    subgraph "Pre-head Processing"
        GroupNormPre["GroupNorm<br/>norm-pre-head"]
        ReLU["nn.relu"]
        GlobalAvgPool["jnp.mean<br/>axis=(1,2)"]
    end
    
    subgraph "Classification Head"
        DenseHead["nn.Dense<br/>conv_head"]
        Output["Output Logits<br/>[batch, num_classes]"]
    end
    
    Input --> FixedPadding1
    FixedPadding1 --> StdConvRoot
    StdConvRoot --> FixedPadding2
    FixedPadding2 --> MaxPool
    MaxPool --> Block1
    Block1 --> Block2
    Block2 --> Block3
    Block3 --> Block4
    Block4 --> GroupNormPre
    GroupNormPre --> ReLU
    ReLU --> GlobalAvgPool
    GlobalAvgPool --> DenseHead
    DenseHead --> Output
```

Sources: [bit_jax/models.py:124-152](), [bit_jax/models.py:68-81](), [bit_jax/models.py:111-122]()

### Residual Unit Architecture

The `ResidualUnit` implements the bottleneck design with pre-activation and group normalization:

**Residual Unit Flow**

```mermaid
graph TD
    InputX["Input x<br/>[batch, h, w, channels]"]
    Shortcut["x_shortcut = x"]
    
    subgraph "Main Branch"
        GN1["GroupNorm<br/>gn1"]
        ReLU1["nn.relu"]
        Conv1["StdConv 1x1<br/>conv1 → nout"]
        GN2["GroupNorm<br/>gn2"]
        ReLU2["nn.relu"]
        Padding["fixed_padding<br/>3x3"]
        Conv2["StdConv 3x3<br/>conv2 stride"]
        GN3["GroupNorm<br/>gn3"]
        ReLU3["nn.relu"]
        Conv3["StdConv 1x1<br/>conv3 → nout*4"]
    end
    
    subgraph "Projection Branch"
        ConvProj["StdConv 1x1<br/>conv_proj → nout*4<br/>(if needed)"]
    end
    
    Add["Addition<br/>x + x_shortcut"]
    OutputX["Output<br/>[batch, h', w', nout*4]"]
    
    InputX --> Shortcut
    InputX --> GN1
    GN1 --> ReLU1
    ReLU1 --> Conv1
    ReLU1 --> ConvProj
    Conv1 --> GN2
    GN2 --> ReLU2
    ReLU2 --> Padding
    Padding --> Conv2
    Conv2 --> GN3
    GN3 --> ReLU3
    ReLU3 --> Conv3
    Conv3 --> Add
    Shortcut --> Add
    ConvProj --> Add
    Add --> OutputX
```

Sources: [bit_jax/models.py:83-108]()

## Parameter Transformation System

The JAX implementation requires transformation of pre-trained TensorFlow weights to JAX parameter format due to different naming conventions and tensor layouts.

### Weight Mapping Process

The `tf2jax.transform_params` function handles the conversion:

| TensorFlow Path | JAX Path | Transformation |
|-----------------|----------|----------------|
| `resnet/root_block/standardized_conv2d/kernel` | `root_block/conv_root/kernel` | Direct copy |
| `resnet/block{N}/unit{M}/{group}/standardized_conv2d/kernel` | `block{N}/unit{M}/conv{i}/kernel` | Block/unit mapping |
| `resnet/block{N}/unit{M}/{group}/group_norm/beta` | `block{N}/unit{M}/gn{i}/bias` | Reshape with `[None, None, None]` |
| `resnet/block{N}/unit{M}/{group}/group_norm/gamma` | `block{N}/unit{M}/gn{i}/scale` | Reshape with `[None, None, None]` |
| `resnet/group_norm/beta` | `norm-pre-head/bias` | Pre-head normalization |
| `resnet/head/conv2d/*` | `conv_head/*` | Classification head |

**Parameter Transformation Flow**

```mermaid
graph LR
    subgraph "TensorFlow Format"
        TFParams["params_tf<br/>.npz file"]
        TFNaming["TF naming convention<br/>resnet/block1/unit01/a/..."]
    end
    
    subgraph "Transformation Process"
        LoadNPZ["np.load<br/>Load .npz weights"]
        TransformParams["tf2jax.transform_params<br/>Map TF → JAX names"]
        RegexParse["re.findall<br/>Parse unit names"]
    end
    
    subgraph "JAX Format"
        JAXParams["params<br/>JAX parameter dict"]
        JAXNaming["JAX naming convention<br/>block1/unit01/conv1/..."]
    end
    
    TFParams --> LoadNPZ
    TFNaming --> RegexParse
    LoadNPZ --> TransformParams
    RegexParse --> TransformParams
    TransformParams --> JAXParams
    TransformParams --> JAXNaming
```

Sources: [bit_jax/tf2jax.py:19-54](), [bit_jax/train.py:42-50]()

## Training Pipeline

### Multi-GPU Training with pmap

The JAX training pipeline uses `jax.pmap` for efficient multi-GPU parallelization:

**Training Pipeline Architecture**

```mermaid
graph TD
    subgraph "Initialization"
        LoadBiT["Load BiT weights<br/>.npz file"]
        InitModel["ResNet.init_by_shape<br/>Initialize parameters"]
        TransformWeights["tf2jax.transform_params<br/>TF → JAX conversion"]
        CreateOpt["optim.Momentum.create<br/>Create optimizer"]
        ReplicateOpt["flax_utils.replicate<br/>Replicate across GPUs"]
    end
    
    subgraph "Training Loop"
        DataIter["data_train.as_numpy_iterator<br/>Batch iterator"]
        GetLR["bit_hyperrule.get_lr<br/>Learning rate schedule"]
        UpdateFnPmap["update_fn (pmap)<br/>Parallel gradient update"]
        EvalStep["Evaluation step<br/>Test accuracy"]
    end
    
    subgraph "pmap Functions"
        LossFn["loss_fn<br/>Cross-entropy loss"]
        ValueAndGrad["jax.value_and_grad<br/>Loss + gradients"]
        PMean["jax.lax.pmean<br/>Average gradients"]
        ApplyGrad["opt.apply_gradient<br/>Update parameters"]
    end
    
    LoadBiT --> InitModel
    InitModel --> TransformWeights
    TransformWeights --> CreateOpt
    CreateOpt --> ReplicateOpt
    ReplicateOpt --> DataIter
    
    DataIter --> GetLR
    GetLR --> UpdateFnPmap
    UpdateFnPmap --> LossFn
    LossFn --> ValueAndGrad
    ValueAndGrad --> PMean
    PMean --> ApplyGrad
    ApplyGrad --> EvalStep
    EvalStep --> DataIter
```

Sources: [bit_jax/train.py:80-146]()

### Loss Function and Optimization

The training uses cross-entropy loss with momentum optimization:

```python
# Core loss computation
@partial(jax.pmap, axis_name='batch')
def update_fn(opt, lr, batch):
    l, g = jax.value_and_grad(loss_fn)(opt.target, batch['image'], batch['label'])
    g = jax.tree_map(lambda x: jax.lax.pmean(x, axis_name='batch'), g)
    opt = opt.apply_gradient(g, learning_rate=lr)
    return opt
```

| Component | Function | Implementation |
|-----------|----------|----------------|
| Loss computation | `cross_entropy_loss` | `jax.nn.log_softmax` + mean reduction |
| Gradient computation | `jax.value_and_grad(loss_fn)` | Automatic differentiation |
| Gradient averaging | `jax.lax.pmean` | Cross-device gradient synchronization |
| Parameter update | `opt.apply_gradient` | Momentum-based optimization |

Sources: [bit_jax/train.py:90-106]()

## Model Variants and Configuration

### Supported Model Configurations

The JAX implementation supports the same model variants as other frameworks through the `KNOWN_MODELS` dictionary:

| Model Name | Architecture | Width Factor | Layers |
|------------|--------------|--------------|--------|
| BiT-S/M-R50x1 | ResNet-50 | 1× | 50 |
| BiT-S/M-R50x3 | ResNet-50 | 3× | 50 |
| BiT-S/M-R101x1 | ResNet-101 | 1× | 101 |
| BiT-S/M-R101x3 | ResNet-101 | 3× | 101 |
| BiT-S/M-R152x2 | ResNet-152 | 2× | 152 |
| BiT-S/M-R152x4 | ResNet-152 | 4× | 152 |

**Model Configuration System**

```mermaid
graph TD
    subgraph "Configuration Definition"
        BlockSizes["_block_sizes<br/>{50: [3,4,6,3], 101: [3,4,23,3], 152: [3,8,36,3]}"]
        KnownModels["KNOWN_MODELS<br/>Dict of model variants"]
        ResNetPartial["ResNet.partial<br/>Configured model class"]
    end
    
    subgraph "Runtime Selection"
        ArgsModel["args.model<br/>Command line argument"]
        ModelLookup["models.KNOWN_MODELS[args.model]<br/>Get configuration"]
        ModelInit["model.partial(num_classes=N)<br/>Set output classes"]
    end
    
    BlockSizes --> KnownModels
    ResNetPartial --> KnownModels
    ArgsModel --> ModelLookup
    KnownModels --> ModelLookup
    ModelLookup --> ModelInit
```

Sources: [bit_jax/models.py:154-165](), [bit_jax/train.py:40-41]()

## Integration with Common Infrastructure

The JAX implementation integrates with shared BiT infrastructure:

| Component | Module | Purpose |
|-----------|--------|---------|
| Argument parsing | `bit_common.argparser` | Unified CLI interface |
| Logging | `bit_common.setup_logger` | Consistent logging format |
| Hyperparameters | `bit_hyperrule` | Learning rate, resolution, mixup |
| Data pipeline | `input_pipeline_tf2_or_jax` | Shared with TensorFlow 2 |

**Infrastructure Integration**

```mermaid
graph TD
    subgraph "Shared Components"
        BitCommon["bit_common<br/>CLI + logging"]
        BitHyperrule["bit_hyperrule<br/>Training parameters"]
        InputPipeline["input_pipeline_tf2_or_jax<br/>Data loading"]
    end
    
    subgraph "JAX-Specific"
        JAXTrain["bit_jax/train.py<br/>Training orchestration"]
        JAXModels["bit_jax/models.py<br/>Model architecture"]
        JAXTf2jax["bit_jax/tf2jax.py<br/>Parameter transformation"]
    end
    
    BitCommon --> JAXTrain
    BitHyperrule --> JAXTrain
    InputPipeline --> JAXTrain
    JAXModels --> JAXTrain
    JAXTf2jax --> JAXTrain
```

Sources: [bit_jax/train.py:31-32](), [bit_jax/train.py:51-67](), [bit_jax/train.py:109-110]()

---

# Page: Model Architecture and Variants

# Model Architecture and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bit_jax/models.py](bit_jax/models.py)
- [bit_pytorch/models.py](bit_pytorch/models.py)
- [colabs/big_transfer_pytorch.ipynb](colabs/big_transfer_pytorch.ipynb)

</details>



This document provides comprehensive technical documentation of the Big Transfer (BiT) model architectures and their variants. It covers the ResNet v2 backbone, architectural components, model scaling strategies, and framework-specific implementations. For training configuration and hyperparameters, see [Command Line Interface and Training](#5). For framework-specific implementation details, see [Framework Implementations](#3).

## Architecture Overview

BiT models are built on the ResNet v2 architecture with several key modifications for improved transfer learning performance. The core architecture implements pre-activation residual blocks with Group Normalization and Weight Standardization.

### Core Architecture Components

```mermaid
graph TB
    subgraph "BiT ResNet v2 Architecture"
        Input["Input Image<br/>(224x224 or 480x480)"]
        
        RootBlock["RootBlock<br/>conv_root: 7x7 conv, stride=2<br/>max_pool: 3x3, stride=2"]
        
        Block1["ResidualBlock 1<br/>64 → 256 channels<br/>stride=1"]
        Block2["ResidualBlock 2<br/>256 → 512 channels<br/>stride=2"]
        Block3["ResidualBlock 3<br/>512 → 1024 channels<br/>stride=2"]
        Block4["ResidualBlock 4<br/>1024 → 2048 channels<br/>stride=2"]
        
        PreHead["Pre-head<br/>GroupNorm + ReLU<br/>GlobalAvgPool"]
        Head["Classification Head<br/>Dense/Conv2d"]
        
        Output["Output<br/>(num_classes)"]
    end
    
    subgraph "ResidualUnit (Bottleneck)"
        GN1["GroupNorm"] --> ReLU1["ReLU"]
        ReLU1 --> Conv1["1x1 conv"]
        Conv1 --> GN2["GroupNorm"]
        GN2 --> ReLU2["ReLU"]
        ReLU2 --> Conv2["3x3 conv"]
        Conv2 --> GN3["GroupNorm"]
        GN3 --> ReLU3["ReLU"]
        ReLU3 --> Conv3["1x1 conv"]
        Conv3 --> Add["Add"]
        
        Shortcut["Shortcut<br/>(projection if needed)"] --> Add
    end
    
    Input --> RootBlock
    RootBlock --> Block1
    Block1 --> Block2
    Block2 --> Block3
    Block3 --> Block4
    Block4 --> PreHead
    PreHead --> Head
    Head --> Output
```

**Sources:** [bit_jax/models.py:124-151](), [bit_pytorch/models.py:110-154]()

## Model Variants and Specifications

BiT models are available in two main families with different architectural configurations:

### Model Family Specifications

| Model Family | Training Dataset | Purpose | Available Variants |
|--------------|------------------|---------|-------------------|
| BiT-S | ILSVRC-2012 | Standard ImageNet pretraining | R50x1, R101x1, R50x3, R101x3, R152x2, R152x4 |
| BiT-M | ImageNet-21k | Large-scale pretraining | R50x1, R101x1, R50x3, R101x3, R152x2, R152x4 |

### Architecture Variant Specifications

```mermaid
graph TB
    subgraph "ResNet Architecture Variants"
        subgraph "Depth Variants"
            R50["ResNet-50<br/>[3, 4, 6, 3]<br/>50 layers"]
            R101["ResNet-101<br/>[3, 4, 23, 3]<br/>101 layers"]
            R152["ResNet-152<br/>[3, 8, 36, 3]<br/>152 layers"]
        end
        
        subgraph "Width Variants"
            W1["Width Factor 1<br/>Base channels: 64"]
            W2["Width Factor 2<br/>Base channels: 128"]
            W3["Width Factor 3<br/>Base channels: 192"]
            W4["Width Factor 4<br/>Base channels: 256"]
        end
        
        subgraph "Model Combinations"
            R50x1["BiT-R50x1<br/>25.6M params"]
            R50x3["BiT-R50x3<br/>212.3M params"]
            R101x1["BiT-R101x1<br/>44.5M params"]
            R101x3["BiT-R101x3<br/>387.3M params"]
            R152x2["BiT-R152x2<br/>236.3M params"]
            R152x4["BiT-R152x4<br/>936.5M params"]
        end
    end
    
    R50 --> R50x1
    R50 --> R50x3
    R101 --> R101x1
    R101 --> R101x3
    R152 --> R152x2
    R152 --> R152x4
    
    W1 --> R50x1
    W1 --> R101x1
    W2 --> R152x2
    W3 --> R50x3
    W3 --> R101x3
    W4 --> R152x4
```

**Sources:** [bit_pytorch/models.py:177-190](), [bit_jax/models.py:154-165](), [README.md:63-69]()

## Key Architectural Components

### Weight Standardization

Weight Standardization is applied to all convolutional layers to improve training stability and transfer learning performance.

#### PyTorch Implementation
```python
# StdConv2d in PyTorch
class StdConv2d(nn.Conv2d):
    def forward(self, x):
        w = self.weight
        v, m = torch.var_mean(w, dim=[1, 2, 3], keepdim=True, unbiased=False)
        w = (w - m) / torch.sqrt(v + 1e-10)
        return F.conv2d(x, w, self.bias, self.stride, self.padding,
                        self.dilation, self.groups)
```

#### JAX Implementation
```python
# StdConv in JAX
class StdConv(nn.Conv):
    def param(self, name, shape, initializer):
        param = super().param(name, shape, initializer)
        if name == 'kernel':
            param = standardize(param, axis=[0, 1, 2], eps=1e-10)
        return param
```

**Sources:** [bit_pytorch/models.py:25-32](), [bit_jax/models.py:59-66]()

### Group Normalization

Group Normalization replaces Batch Normalization in all BiT models, using 32 groups by default.

```mermaid
graph LR
    subgraph "Group Normalization Process"
        Input["Input Tensor<br/>(B, H, W, C)"]
        Reshape["Reshape to Groups<br/>(B, H, W, G, C/G)"]
        Normalize["Normalize<br/>per group"]
        Scale["Scale & Bias<br/>learnable params"]
        Output["Output Tensor<br/>(B, H, W, C)"]
    end
    
    Input --> Reshape
    Reshape --> Normalize
    Normalize --> Scale
    Scale --> Output
```

**Sources:** [bit_jax/models.py:39-56](), [bit_pytorch/models.py:66-71]()

### Residual Block Structure

BiT uses pre-activation residual blocks (ResNet v2) with the following structure:

```mermaid
graph TB
    subgraph "PreActBottleneck Block"
        X["Input x"]
        
        subgraph "Main Path"
            GN1["GroupNorm"] --> ReLU1["ReLU"]
            ReLU1 --> Conv1x1_1["1x1 conv<br/>(expansion)"]
            Conv1x1_1 --> GN2["GroupNorm"]
            GN2 --> ReLU2["ReLU"]
            ReLU2 --> Conv3x3["3x3 conv<br/>(stride if needed)"]
            Conv3x3 --> GN3["GroupNorm"]
            GN3 --> ReLU3["ReLU"]
            ReLU3 --> Conv1x1_2["1x1 conv<br/>(compression)"]
        end
        
        subgraph "Shortcut Path"
            Shortcut["Identity or<br/>1x1 conv projection"]
        end
        
        Add["Add"]
        Output["Output"]
    end
    
    X --> GN1
    X --> Shortcut
    Conv1x1_2 --> Add
    Shortcut --> Add
    Add --> Output
```

**Sources:** [bit_pytorch/models.py:52-91](), [bit_jax/models.py:83-108]()

## Framework-Specific Implementation Details

### Model Definition Comparison

```mermaid
graph TB
    subgraph "Framework Implementations"
        subgraph "PyTorch"
            PyTorchModel["ResNetV2<br/>class"]
            PyTorchBottleneck["PreActBottleneck<br/>nn.Module"]
            PyTorchKnown["KNOWN_MODELS<br/>OrderedDict"]
        end
        
        subgraph "JAX/Flax"
            JAXModel["ResNet<br/>nn.Module"]
            JAXUnit["ResidualUnit<br/>nn.Module"]
            JAXKnown["KNOWN_MODELS<br/>dict"]
        end
        
        subgraph "TensorFlow 2"
            TF2Model["ResNetV2<br/>tf.keras.Model"]
            TF2Block["ResidualBlock<br/>tf.keras.layers.Layer"]
            TF2Known["KNOWN_MODELS<br/>dict"]
        end
    end
    
    PyTorchModel --> PyTorchBottleneck
    PyTorchBottleneck --> PyTorchKnown
    
    JAXModel --> JAXUnit
    JAXUnit --> JAXKnown
    
    TF2Model --> TF2Block
    TF2Block --> TF2Known
```

### Model Instantiation Patterns

#### PyTorch
```python
KNOWN_MODELS = OrderedDict([
    ('BiT-M-R50x1', lambda *a, **kw: ResNetV2([3, 4, 6, 3], 1, *a, **kw)),
    ('BiT-M-R101x3', lambda *a, **kw: ResNetV2([3, 4, 23, 3], 3, *a, **kw)),
    ('BiT-M-R152x4', lambda *a, **kw: ResNetV2([3, 8, 36, 3], 4, *a, **kw)),
])
```

#### JAX/Flax
```python
KNOWN_MODELS = dict(
    [(bit + f'-R{l}x{w}', ResNet.partial(num_layers=l, width_factor=w))
     for bit in ['BiT-S', 'BiT-M']
     for l, w in [(50, 1), (50, 3), (101, 1), (152, 2), (101, 3), (152, 4)]]
)
```

**Sources:** [bit_pytorch/models.py:177-190](), [bit_jax/models.py:161-165]()

## Model Naming Convention

BiT models follow a systematic naming convention:

```mermaid
graph LR
    subgraph "Model Name Structure"
        Prefix["BiT-S or BiT-M"]
        Depth["R50, R101, R152"]
        Width["x1, x2, x3, x4"]
        Suffix["Optional suffixes<br/>-ILSVRC2012<br/>-run0, -run1, -run2"]
    end
    
    Prefix --> Depth
    Depth --> Width  
    Width --> Suffix
    
    subgraph "Examples"
        Ex1["BiT-M-R50x1<br/>ImageNet-21k pretraining<br/>ResNet-50, width factor 1"]
        Ex2["BiT-S-R152x4<br/>ILSVRC-2012 pretraining<br/>ResNet-152, width factor 4"]
        Ex3["BiT-M-R101x3-ILSVRC2012<br/>Fine-tuned on ILSVRC-2012"]
    end
```

### Model Size and Performance Characteristics

| Model | Parameters | ImageNet Top-1 | CIFAR-10 | CIFAR-100 | Training Time |
|-------|------------|----------------|----------|-----------|---------------|
| BiT-M-R50x1 | 25.6M | 80.68% | 97.3% | 86.4% | Fast |
| BiT-M-R101x3 | 387.3M | ~84% | 98.6% | 91.2% | Medium |
| BiT-M-R152x4 | 936.5M | ~85% | 99.0% | 92.0% | Slow |

**Sources:** [README.md:149-188]()

## Distilled Model Variants

BiT also provides knowledge-distilled versions for efficient deployment:

### Distilled Model Specifications

| Model | Teacher | Resolution | ImageNet Top-1 | Parameters |
|-------|---------|------------|----------------|------------|
| BiT-R50x1_224 | BiT-M-R152x2 | 224×224 | 82.8% | 25.6M |
| BiT-R50x1_160 | BiT-M-R152x2 | 160×160 | 80.5% | 25.6M |

These models offer improved efficiency while maintaining competitive performance through knowledge distillation from larger teacher models.

**Sources:** [README.md:203-215]()

## Block Configuration Details

### ResNet Block Configurations

```mermaid
graph TB
    subgraph "Block Size Configurations"
        subgraph "ResNet-50"
            R50_B1["Block 1: 3 units<br/>64 → 256 channels"]
            R50_B2["Block 2: 4 units<br/>256 → 512 channels"]
            R50_B3["Block 3: 6 units<br/>512 → 1024 channels"]
            R50_B4["Block 4: 3 units<br/>1024 → 2048 channels"]
        end
        
        subgraph "ResNet-101"
            R101_B1["Block 1: 3 units<br/>64 → 256 channels"]
            R101_B2["Block 2: 4 units<br/>256 → 512 channels"]
            R101_B3["Block 3: 23 units<br/>512 → 1024 channels"]
            R101_B4["Block 4: 3 units<br/>1024 → 2048 channels"]
        end
        
        subgraph "ResNet-152"
            R152_B1["Block 1: 3 units<br/>64 → 256 channels"]
            R152_B2["Block 2: 8 units<br/>256 → 512 channels"]
            R152_B3["Block 3: 36 units<br/>512 → 1024 channels"]
            R152_B4["Block 4: 3 units<br/>1024 → 2048 channels"]
        end
    end
```

The block configurations are defined in `_block_sizes` dictionaries across implementations:

- ResNet-50: `[3, 4, 6, 3]`
- ResNet-101: `[3, 4, 23, 3]`
- ResNet-152: `[3, 8, 36, 3]`

**Sources:** [bit_jax/models.py:154-158](), [bit_pytorch/models.py:128-143]()

---

# Page: Command Line Interface and Training

# Command Line Interface and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bit_common.py](bit_common.py)
- [bit_hyperrule.py](bit_hyperrule.py)

</details>



This document covers the unified command-line interface for training BiT models across all three framework implementations (TensorFlow 2, PyTorch, and JAX/Flax). It explains the common argument structure, hyperparameter configuration system, and training workflow orchestration.

For information about the specific framework implementations that power this CLI, see [Framework Implementations](#3). For details about the shared utilities and argument parsing, see [Utilities and Common Components](#7).

## Unified Command Structure

The Big Transfer repository provides a consistent command-line interface across all three supported frameworks through the module execution pattern `python3 -m bit_{framework}.train`. Each framework implementation shares the same argument parser and core training orchestration logic while maintaining framework-specific model loading and training loops.

### Command Line Interface Architecture

```mermaid
graph TD
    User["User Command"]
    CLI_Parser["argparser() in bit_common.py"]
    HyperRule["bit_hyperrule.py"]
    Logger["setup_logger() in bit_common.py"]
    
    subgraph "Framework Modules"
        TF2_Train["bit_tf2.train"]
        PyTorch_Train["bit_pytorch.train"] 
        JAX_Train["bit_jax.train"]
    end
    
    subgraph "Common Arguments"
        Name["--name"]
        Model["--model"]
        LogDir["--logdir"]
        Dataset["--dataset"]
        Batch["--batch"]
        BaseLR["--base_lr"]
        EvalEvery["--eval_every"]
        ExamplesPerClass["--examples_per_class"]
    end
    
    User --> CLI_Parser
    CLI_Parser --> Name
    CLI_Parser --> Model
    CLI_Parser --> LogDir
    CLI_Parser --> Dataset
    CLI_Parser --> Batch
    CLI_Parser --> BaseLR
    CLI_Parser --> EvalEvery
    CLI_Parser --> ExamplesPerClass
    
    CLI_Parser --> HyperRule
    CLI_Parser --> Logger
    
    HyperRule --> TF2_Train
    HyperRule --> PyTorch_Train
    HyperRule --> JAX_Train
    
    Logger --> TF2_Train
    Logger --> PyTorch_Train
    Logger --> JAX_Train
```

Sources: [bit_common.py:26-55](), [README.md:42-52]()

## Core Command Arguments

The shared argument parser in `bit_common.py` defines the standard interface used across all framework implementations:

| Argument | Type | Required | Description |
|----------|------|----------|-------------|
| `--name` | string | Yes | Run identifier for monitoring and checkpointing |
| `--model` | choice | Yes | Model variant (e.g., BiT-M-R50x1, BiT-M-R101x3) |
| `--logdir` | string | Yes | Directory for training logs and checkpoints |
| `--dataset` | choice | Yes | Dataset name from supported options |
| `--batch` | int | No | Batch size (default: 512) |
| `--base_lr` | float | No | Base learning rate (default: 0.003) |
| `--examples_per_class` | int | No | Few-shot learning sample limit |
| `--batch_split` | int | No | Micro-batching split factor |
| `--eval_every` | int | No | Validation evaluation frequency |

### Training Command Pattern

```mermaid
sequenceDiagram
    participant User
    participant argparser as "argparser()"
    participant setup_logger as "setup_logger()"
    participant get_resolution_from_dataset as "get_resolution_from_dataset()"
    participant get_schedule as "get_schedule()"
    participant Framework as "Framework Train Module"
    
    User->>+argparser: "python3 -m bit_pytorch.train --name run1 --model BiT-M-R50x1"
    argparser->>argparser: "Parse known_models choices"
    argparser->>argparser: "Parse known_dataset_sizes keys"
    argparser-->>-User: "Parsed args object"
    
    User->>setup_logger: "args"
    setup_logger->>setup_logger: "Create logdir/name directory"
    setup_logger->>setup_logger: "Configure stderr and file handlers"
    setup_logger-->>User: "Configured logger"
    
    User->>get_resolution_from_dataset: "dataset name"
    get_resolution_from_dataset->>get_resolution_from_dataset: "Lookup in known_dataset_sizes"
    get_resolution_from_dataset-->>User: "(precrop, crop) tuple"
    
    User->>get_schedule: "dataset_size"
    get_schedule->>get_schedule: "Calculate learning rate schedule"
    get_schedule-->>User: "Step schedule array"
    
    User->>Framework: "Begin training with configured parameters"
```

Sources: [bit_common.py:26-55](), [bit_common.py:58-97](), [bit_hyperrule.py:30-46]()

## BiT-HyperRule System

The hyperparameter configuration system is centralized in `bit_hyperrule.py` and provides dataset-aware parameter selection that generalizes across different datasets and scales.

### Hyperparameter Resolution Logic

```mermaid
flowchart TD
    Dataset["Dataset Selection"]
    KnownSizes["known_dataset_sizes dict"]
    GetResolution["get_resolution()"]
    GetMixup["get_mixup()"]
    GetSchedule["get_schedule()"]
    GetLR["get_lr()"]
    
    Dataset --> KnownSizes
    KnownSizes --> GetResolution
    KnownSizes --> GetMixup
    KnownSizes --> GetSchedule
    GetSchedule --> GetLR
    
    subgraph "Resolution Rules"
        SmallDataset["area < 96×96<br/>(160, 128)"]
        LargeDataset["area >= 96×96<br/>(512, 480)"]
    end
    
    subgraph "Mixup Rules"
        NoMixup["size < 20K<br/>mixup = 0.0"]
        WithMixup["size >= 20K<br/>mixup = 0.1"]
    end
    
    subgraph "Schedule Rules"
        SmallSchedule["< 20K: [100,200,300,400,500]"]
        MediumSchedule["< 500K: [500,3K,6K,9K,10K]"]
        LargeSchedule[">= 500K: [500,6K,12K,18K,20K]"]
    end
    
    GetResolution --> SmallDataset
    GetResolution --> LargeDataset
    GetMixup --> NoMixup
    GetMixup --> WithMixup
    GetSchedule --> SmallSchedule
    GetSchedule --> MediumSchedule
    GetSchedule --> LargeSchedule
```

Sources: [bit_hyperrule.py:15-64]()

### Supported Datasets

The `known_dataset_sizes` dictionary defines the base resolution for each supported dataset:

| Dataset | Resolution | Usage Context |
|---------|------------|---------------|
| `cifar10` | (32, 32) | Small-scale classification |
| `cifar100` | (32, 32) | Small-scale classification |
| `oxford_iiit_pet` | (224, 224) | Medium-scale transfer learning |
| `oxford_flowers102` | (224, 224) | Medium-scale transfer learning |
| `imagenet2012` | (224, 224) | Large-scale classification |

Sources: [bit_hyperrule.py:21-27]()

## Training Workflow Orchestration

The training process follows a consistent pattern across all framework implementations, coordinated through the shared command-line interface and hyperparameter system.

### Complete Training Pipeline

```mermaid
graph TD
    Start["Training Start"]
    ParseArgs["Parse CLI Arguments"]
    SetupLogging["setup_logger()"]
    LoadHyperparams["Load BiT-HyperRule Parameters"]
    InitModel["Initialize Model Architecture"]
    LoadWeights["Load Pre-trained Weights"]
    PrepareData["Prepare Dataset Pipeline"]
    TrainingLoop["Training Loop"]
    Evaluation["Periodic Evaluation"]
    Checkpointing["Save Checkpoints"]
    Complete["Training Complete"]
    
    Start --> ParseArgs
    ParseArgs --> SetupLogging
    SetupLogging --> LoadHyperparams
    LoadHyperparams --> InitModel
    InitModel --> LoadWeights
    LoadWeights --> PrepareData
    PrepareData --> TrainingLoop
    TrainingLoop --> Evaluation
    Evaluation --> Checkpointing
    Checkpointing --> TrainingLoop
    TrainingLoop --> Complete
    
    subgraph "Hyperparameter Components"
        Resolution["get_resolution_from_dataset()"]
        Schedule["get_schedule()"]
        LearningRate["get_lr()"]
        Mixup["get_mixup()"]
    end
    
    LoadHyperparams --> Resolution
    LoadHyperparams --> Schedule
    LoadHyperparams --> LearningRate
    LoadHyperparams --> Mixup
    
    subgraph "Logging Components"
        FileHandler["logdir/name/train.log"]
        StderrHandler["Console Output"]
    end
    
    SetupLogging --> FileHandler
    SetupLogging --> StderrHandler
```

Sources: [bit_common.py:58-97](), [bit_hyperrule.py:40-64](), [README.md:42-52]()

## Memory and Performance Optimization

The command-line interface provides several options for optimizing memory usage and training performance, particularly important when running on GPU hardware instead of the original Cloud TPU setup.

### Batch Splitting and Memory Management

| Parameter | Purpose | Framework Support | Example Usage |
|-----------|---------|-------------------|---------------|
| `--batch_split` | Micro-batching for memory reduction | PyTorch, JAX | `--batch_split 8` |
| `--batch` | Total batch size | All frameworks | `--batch 128` |
| `--base_lr` | Adjusted learning rate | All frameworks | `--base_lr 0.001` |

The PyTorch implementation specifically supports the `--batch_split` option for gradient accumulation across smaller micro-batches, enabling training with larger effective batch sizes on memory-constrained hardware.

Sources: [bit_common.py:46-51](), [README.md:112-114](), [README.md:164-172]()

## Few-Shot Learning Configuration

The CLI supports few-shot learning scenarios through the `--examples_per_class` parameter, which limits the number of training samples per class:

```bash
# Few-shot learning with 5 examples per class
python3 -m bit_pytorch.train \
  --name few_shot_run \
  --model BiT-M-R50x1 \
  --dataset cifar10 \
  --examples_per_class 5 \
  --examples_per_class_seed 0
```

The `--examples_per_class_seed` parameter ensures reproducible few-shot sample selection across runs.

Sources: [bit_common.py:40-44](), [README.md:50]()

## Framework-Specific Considerations

While the command-line interface is unified, each framework implementation handles certain aspects differently:

### Model Weight Formats
- **TensorFlow 2**: Uses `.h5` format files
- **PyTorch**: Uses `.npz` format files  
- **JAX/Flax**: Uses `.npz` format files

### Memory Optimization Support
- **PyTorch**: Full `--batch_split` support for gradient accumulation
- **JAX**: Limited batch splitting capabilities
- **TensorFlow 2**: Relies on framework-level memory optimization

### Data Pipeline Integration
- **TensorFlow 2**: Uses TensorFlow Datasets (TFDS)
- **JAX**: Uses TensorFlow Datasets (TFDS) via `input_pipeline_tf2_or_jax.py`
- **PyTorch**: Uses torchvision data loaders

Sources: [README.md:40-46](), [README.md:112-114]()

---

# Page: Data Pipeline and Preprocessing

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

# Page: Utilities and Common Components

# Utilities and Common Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_common.py](bit_common.py)
- [bit_hyperrule.py](bit_hyperrule.py)
- [bit_pytorch/lbtoolbox.py](bit_pytorch/lbtoolbox.py)

</details>



This document covers the shared utilities and common components used across all framework implementations in the Big Transfer repository. These components provide consistent argument parsing, logging, hyperparameter management, and specialized utilities for training and data handling.

For framework-specific implementations, see [Framework Implementations](#3). For training workflows and command-line interfaces, see [Command Line Interface and Training](#5).

## Common Infrastructure

The BiT repository implements a shared infrastructure layer that provides consistent functionality across all three framework implementations (TensorFlow 2, PyTorch, and JAX/Flax).

### Argument Parsing and Configuration

The `bit_common.py` module provides the primary argument parsing interface through the `argparser` function. This creates a standardized command-line interface that accepts model selection, dataset configuration, training parameters, and logging options.

```mermaid
graph TD
    CLI["Command Line Interface"] --> argparser["argparser()"]
    argparser --> parser["ArgumentParser"]
    
    parser --> model_args["Model Arguments"]
    parser --> dataset_args["Dataset Arguments"] 
    parser --> training_args["Training Arguments"]
    parser --> logging_args["Logging Arguments"]
    
    model_args --> known_models["known_models list"]
    dataset_args --> bit_hyperrule["bit_hyperrule module"]
    training_args --> batch["--batch, --base_lr"]
    logging_args --> logdir["--logdir, --name"]
    
    argparser --> setup_logger["setup_logger()"]
    setup_logger --> file_handler["File Handler"]
    setup_logger --> stderr_handler["Stderr Handler"]
```

*Argument parsing and logging infrastructure*

The argument parser accepts the following key parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `--name` | Run identifier for monitoring and checkpointing | Required |
| `--model` | BiT model variant selection | Required |
| `--dataset` | Target dataset selection | Required |
| `--logdir` | Training log output directory | Required |
| `--batch` | Training batch size | 512 |
| `--base_lr` | Base learning rate for fine-tuning | 0.003 |
| `--examples_per_class` | Few-shot learning examples per class | None |

Sources: [bit_common.py:26-55]()

### Logging System

The logging system provides dual output streams with different verbosity levels. The `setup_logger` function configures structured logging that outputs INFO-level messages to stderr and DEBUG-level messages to both stderr and a log file.

```mermaid
graph LR
    setup_logger["setup_logger(args)"] --> config["Logging Configuration"]
    
    config --> formatters["Formatters"]
    config --> handlers["Handlers"]
    config --> loggers["Loggers"]
    
    formatters --> standard_format["Standard Format<br/>%(asctime)s [%(levelname)s] %(name)s: %(message)s"]
    
    handlers --> stderr_handler["Stderr Handler<br/>Level: INFO"]
    handlers --> file_handler["File Handler<br/>Level: DEBUG<br/>train.log"]
    
    loggers --> root_logger["Root Logger<br/>Level: DEBUG"]
    
    file_handler --> log_file["logdir/name/train.log"]
```

*Logging system architecture*

The logging configuration creates structured output with timestamps, log levels, and hierarchical logger names. The file handler persists all debug information while the stderr handler provides real-time feedback during training.

Sources: [bit_common.py:58-98]()

## Hyperparameter Rules and Dataset Configuration

The `bit_hyperrule.py` module implements automatic hyperparameter selection based on dataset characteristics. This system eliminates manual hyperparameter tuning by providing empirically-validated rules based on dataset size and image resolution.

### Dataset Resolution Management

The resolution system determines appropriate image preprocessing parameters based on the native resolution of target datasets.

```mermaid
graph TD
    dataset["Dataset Name"] --> known_dataset_sizes["known_dataset_sizes dict"]
    known_dataset_sizes --> original_res["Original Resolution (H, W)"]
    
    original_res --> get_resolution["get_resolution()"]
    get_resolution --> area_check["Area < 96×96?"]
    
    area_check -->|Yes| small_res["(160, 128)<br/>precrop, crop"]
    area_check -->|No| large_res["(512, 480)<br/>precrop, crop"]
    
    small_res --> preprocessing["Image Preprocessing"]
    large_res --> preprocessing
```

*Resolution determination logic*

The system supports the following datasets with their native resolutions:

| Dataset | Native Resolution | Preprocessing Resolution |
|---------|------------------|-------------------------|
| `cifar10` | (32, 32) | (160, 128) |
| `cifar100` | (32, 32) | (160, 128) |
| `oxford_iiit_pet` | (224, 224) | (512, 480) |
| `oxford_flowers102` | (224, 224) | (512, 480) |
| `imagenet2012` | (224, 224) | (512, 480) |

Sources: [bit_hyperrule.py:15-34]()

### Learning Rate Scheduling

The hyperparameter system implements dataset-size-based learning rate scheduling with automatic warmup and decay phases.

```mermaid
graph TD
    dataset_size["Dataset Size"] --> schedule_type["Schedule Type"]
    
    schedule_type -->|"< 20,000"| small_schedule["Small Dataset<br/>[100, 200, 300, 400, 500]"]
    schedule_type -->|"< 500,000"| medium_schedule["Medium Dataset<br/>[500, 3000, 6000, 9000, 10000]"]
    schedule_type -->|">= 500,000"| large_schedule["Large Dataset<br/>[500, 6000, 12000, 18000, 20000]"]
    
    small_schedule --> get_lr["get_lr(step, dataset_size, base_lr)"]
    medium_schedule --> get_lr
    large_schedule --> get_lr
    
    get_lr --> warmup_check["step < supports[0]?"]
    get_lr --> end_check["step >= supports[-1]?"]
    get_lr --> decay_check["Between supports?"]
    
    warmup_check -->|Yes| linear_warmup["Linear Warmup<br/>base_lr * step / supports[0]"]
    end_check -->|Yes| training_end["Return None<br/>(End Training)"]
    decay_check -->|Yes| staircase_decay["Staircase Decay<br/>base_lr / 10"]
```

*Learning rate scheduling system*

The scheduling system also determines mixup augmentation parameters: 0.0 for datasets smaller than 20,000 samples and 0.1 for larger datasets.

Sources: [bit_hyperrule.py:36-64]()

## PyTorch Utilities

The PyTorch implementation includes specialized utilities in `lbtoolbox.py` for profiling, interrupt handling, and memory-mapped data operations.

### Profiling and Timing Infrastructure

The profiling system provides nested timing capabilities with the `Chrono` class and context managers for performance analysis.

```mermaid
graph TD
    Chrono["Chrono()"] --> measure["measure(what)"]
    measure --> Timer["Timer(donecb)"]
    
    Timer --> enter["__enter__()<br/>t0 = time.time()"]
    Timer --> exit["__exit__()<br/>t = time.time() - t0"]
    
    exit --> done_callback["_done(what, t)"]
    done_callback --> timings["timings[what].append(t)"]
    
    timings --> avgtime["avgtime(what, dropfirst)"]
    timings --> times["times(what)"]
    timings --> str_output["__str__() formatting"]
    
    str_output --> sorted_report["Sorted Performance Report"]
```

*Profiling system architecture*

The `Chrono` class accumulates multiple timing measurements for the same operation and provides statistical analysis with average times and formatted reporting.

Sources: [bit_pytorch/lbtoolbox.py:85-113]()

### Interrupt Handling

The `Uninterrupt` context manager provides graceful handling of system interrupts (SIGINT, SIGTERM) during training operations.

```mermaid
graph LR
    training_loop["Training Loop"] --> Uninterrupt["with Uninterrupt() as u:"]
    
    Uninterrupt --> setup["Signal Handler Setup"]
    setup --> original_handlers["Store Original Handlers"]
    setup --> custom_handler["Install Custom Handler"]
    
    custom_handler --> signal_received["Signal Received"]
    signal_received --> set_flag["u.interrupted = True"]
    signal_received --> restore_handlers["Restore Original Handlers"]
    
    set_flag --> loop_check["while not u.interrupted:"]
    loop_check --> graceful_exit["Graceful Training Exit"]
```

*Interrupt handling system*

This system allows training loops to complete current iterations and save checkpoints before terminating, preventing data loss during manual interruptions.

Sources: [bit_pytorch/lbtoolbox.py:26-69]()

### Memory-Mapped Data Handling

The module provides utilities for creating and loading memory-mapped numpy arrays with metadata persistence.

```mermaid
graph TD
    create_dat["create_dat(basename, dtype, shape, fillvalue, **meta)"] --> memmap["np.memmap(basename, mode='w+')"]
    create_dat --> metadata["JSON Metadata"]
    
    memmap --> ndarray["np.ndarray wrapper"]
    metadata --> json_file["basename.json"]
    
    json_file --> meta_content["dtype, shape, custom metadata"]
    
    load_dat["load_dat(basename, mode='r')"] --> read_json["json.load(basename.json)"]
    read_json --> read_memmap["np.memmap(basename, mode=mode)"]
    read_memmap --> loaded_array["Memory-mapped Array"]
```

*Memory-mapped data system*

The system supports large dataset handling with minimal memory footprint by creating persistent, memory-mapped arrays with associated metadata files for type and shape information.

Sources: [bit_pytorch/lbtoolbox.py:115-150]()

## Integration Patterns

The common components integrate across framework implementations through standardized interfaces and shared configuration systems.

```mermaid
graph TB subgraph "Framework Implementations"
        TF2["TensorFlow 2<br/>bit_tf2/train.py"]
        PyTorch["PyTorch<br/>bit_pytorch/train.py"] 
        JAX["JAX/Flax<br/>bit_jax/train.py"]
    end
    
    subgraph "Common Infrastructure"
        bit_common["bit_common.py<br/>argparser(), setup_logger()"]
        bit_hyperrule["bit_hyperrule.py<br/>get_lr(), get_schedule(), get_mixup()"]
    end
    
    subgraph "Framework-Specific Utilities"
        lbtoolbox["bit_pytorch/lbtoolbox.py<br/>Chrono, Uninterrupt, create_dat()"]
    end
    
    TF2 --> bit_common
    TF2 --> bit_hyperrule
    
    PyTorch --> bit_common
    PyTorch --> bit_hyperrule
    PyTorch --> lbtoolbox
    
    JAX --> bit_common
    JAX --> bit_hyperrule
    
    bit_common --> "Consistent CLI"
    bit_common --> "Structured Logging"
    bit_hyperrule --> "Automatic Hyperparameters"
    lbtoolbox --> "PyTorch Profiling"
```

*Cross-framework utility integration*

This integration pattern ensures consistent behavior across framework implementations while allowing framework-specific optimizations and utilities where needed.

Sources: [bit_common.py:23](), [bit_pytorch/lbtoolbox.py:1-150]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bit_jax/requirements.txt](bit_jax/requirements.txt)
- [bit_pytorch/requirements.txt](bit_pytorch/requirements.txt)
- [bit_tf2/requirements.txt](bit_tf2/requirements.txt)

</details>



## Purpose and Scope

This document provides comprehensive installation instructions and dependency requirements for the Big Transfer (BiT) repository. It covers the framework-specific dependencies and installation procedures for all three supported implementations: TensorFlow 2, PyTorch, and JAX/Flax.

Each framework implementation has its own isolated dependency requirements, allowing users to install only the dependencies needed for their chosen framework. For detailed information about using the installed frameworks, see [Framework Implementations](#3). For quick start instructions after installation, see [Getting Started](#2).

## Dependency Architecture

The BiT repository maintains separate dependency specifications for each framework implementation, ensuring minimal installation overhead and avoiding version conflicts between frameworks.

### Framework Dependency Overview

```mermaid
graph TD
    subgraph "BiT Repository"
        TF2Req["bit_tf2/requirements.txt"]
        PyTorchReq["bit_pytorch/requirements.txt"] 
        JAXReq["bit_jax/requirements.txt"]
    end
    
    subgraph "TensorFlow 2 Dependencies"
        TF2["tensorflow==2.2.0"]
        TFDS1["tensorflow-datasets==3.1.0"]
        TFP1["tensorflow-probability==0.10.0"]
    end
    
    subgraph "PyTorch Dependencies"
        Torch["torch>=1.1.0"]
        TorchVision["torchvision"]
        NumPy1["numpy"]
    end
    
    subgraph "JAX/Flax Dependencies"
        Flax["flax==0.1.0"]
        NumPy2["numpy==1.18.4"]
        TFCPU["tensorflow-cpu==2.2.0"]
        TFDS2["tensorflow-datasets==3.1.0"]
        TFP2["tensorflow-probability==0.9.0"]
    end
    
    TF2Req --> TF2
    TF2Req --> TFDS1
    TF2Req --> TFP1
    
    PyTorchReq --> Torch
    PyTorchReq --> TorchVision
    PyTorchReq --> NumPy1
    
    JAXReq --> Flax
    JAXReq --> NumPy2
    JAXReq --> TFCPU
    JAXReq --> TFDS2
    JAXReq --> TFP2
```

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_pytorch/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

## Framework-Specific Requirements

### TensorFlow 2 Implementation

The TensorFlow 2 implementation requires the core TensorFlow ecosystem components for model training and data processing.

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow` | `2.2.0` | Core deep learning framework |
| `tensorflow-datasets` | `3.1.0` | Dataset loading and preprocessing |
| `tensorflow-probability` | `0.10.0` | Probabilistic computations |

**Installation:**
```bash
cd bit_tf2
pip install -r requirements.txt
```

**Sources:** [bit_tf2/requirements.txt:1-3]()

### PyTorch Implementation

The PyTorch implementation has minimal dependencies, requiring only the core PyTorch ecosystem.

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | `>=1.1.0` | Core deep learning framework |
| `torchvision` | Latest | Computer vision utilities and datasets |
| `numpy` | Latest | Numerical computing support |

**Installation:**
```bash
cd bit_pytorch
pip install -r requirements.txt
```

**Sources:** [bit_pytorch/requirements.txt:1-3]()

### JAX/Flax Implementation

The JAX/Flax implementation includes TensorFlow dependencies for data pipeline compatibility, as it shares the input preprocessing pipeline with the TensorFlow implementation.

| Package | Version | Purpose |
|---------|---------|---------|
| `flax` | `0.1.0` | Neural network library for JAX |
| `numpy` | `1.18.4` | Numerical computing (pinned version) |
| `tensorflow-cpu` | `2.2.0` | Data pipeline and preprocessing |
| `tensorflow-datasets` | `3.1.0` | Dataset loading utilities |
| `tensorflow-probability` | `0.9.0` | Probabilistic operations |

**Installation:**
```bash
cd bit_jax
pip install -r requirements.txt
```

**Sources:** [bit_jax/requirements.txt:1-5]()

## Installation Workflow

### Installation Process Flow

```mermaid
flowchart TD
    Start["Repository Clone"]
    Choice{"Choose Framework"}
    
    TFPath["TensorFlow 2 Path"]
    TFInstall["pip install -r bit_tf2/requirements.txt"]
    TFVerify["Verify TensorFlow installation"]
    
    PyTorchPath["PyTorch Path"]
    PyTorchInstall["pip install -r bit_pytorch/requirements.txt"]
    PyTorchVerify["Verify PyTorch installation"]
    
    JAXPath["JAX/Flax Path"]
    JAXInstall["pip install -r bit_jax/requirements.txt"]
    JAXCuda{"CUDA Support Needed?"}
    JAXCudaInstall["Install jaxlib[cuda]"]
    JAXVerify["Verify JAX installation"]
    
    Complete["Installation Complete"]
    
    Start --> Choice
    Choice -->|"TensorFlow 2"| TFPath
    Choice -->|"PyTorch"| PyTorchPath
    Choice -->|"JAX/Flax"| JAXPath
    
    TFPath --> TFInstall
    TFInstall --> TFVerify
    TFVerify --> Complete
    
    PyTorchPath --> PyTorchInstall
    PyTorchInstall --> PyTorchVerify
    PyTorchVerify --> Complete
    
    JAXPath --> JAXInstall
    JAXInstall --> JAXCuda
    JAXCuda -->|"Yes"| JAXCudaInstall
    JAXCuda -->|"No"| JAXVerify
    JAXCudaInstall --> JAXVerify
    JAXVerify --> Complete
```

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_pytorch/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

## Prerequisites and System Requirements

### Python Version Compatibility

All framework implementations are compatible with Python 3.6 or higher. The specific framework versions have the following compatibility:

- **TensorFlow 2.2.0**: Python 3.5-3.8
- **PyTorch >=1.1.0**: Python 3.6+
- **JAX/Flax 0.1.0**: Python 3.6+

### Hardware Considerations

#### GPU Support

Each framework has different GPU requirements:

- **TensorFlow 2**: GPU support included by default with `tensorflow==2.2.0`
- **PyTorch**: GPU support depends on the installed PyTorch version
- **JAX**: CPU-only by default; requires separate `jaxlib` installation for GPU support

#### Memory Requirements

BiT models vary significantly in memory requirements:

| Model Variant | Approximate GPU Memory |
|---------------|----------------------|
| `BiT-S-R50x1` | 4-6 GB |
| `BiT-M-R50x1` | 4-6 GB |
| `BiT-M-R50x3` | 12-16 GB |
| `BiT-M-R152x2` | 16-24 GB |

## Version Pinning Strategy

### Framework-Specific Pinning

The dependency specifications use different version pinning strategies:

1. **TensorFlow 2**: Exact version pinning (`==2.2.0`) for reproducibility
2. **PyTorch**: Minimum version specification (`>=1.1.0`) for flexibility
3. **JAX/Flax**: Mixed approach with exact pinning for critical dependencies

### Shared Dependencies

The JAX implementation shares data pipeline dependencies with TensorFlow:

- `tensorflow-datasets==3.1.0` (consistent across TF2 and JAX)
- `tensorflow-probability` (different versions: 0.10.0 for TF2, 0.9.0 for JAX)

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

## Installation Verification

After installing dependencies for your chosen framework, verify the installation by importing the core modules:

### TensorFlow 2 Verification
```python
import tensorflow as tf
import tensorflow_datasets as tfds
import tensorflow_probability as tfp
print(f"TensorFlow version: {tf.__version__}")
```

### PyTorch Verification
```python
import torch
import torchvision
import numpy as np
print(f"PyTorch version: {torch.__version__}")
```

### JAX/Flax Verification
```python
import jax
import flax
import numpy as np
print(f"JAX version: {jax.__version__}")
print(f"Flax version: {flax.__version__}")
```

**Sources:** [bit_tf2/requirements.txt:1-3](), [bit_pytorch/requirements.txt:1-3](), [bit_jax/requirements.txt:1-5]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides guidelines for contributing to the Big Transfer (BiT) repository, including development workflows, project structure orientation, and legal requirements. It covers the contribution process across the multi-framework codebase and community standards.

For installation and dependency setup instructions, see [Installation and Dependencies](#8). For specific framework implementation details, see [Framework Implementations](#3).

## Legal Requirements

### Contributor License Agreement

All contributions to this project must be accompanied by a Contributor License Agreement (CLA). The CLA retains copyright with the contributor while granting Google permission to use and redistribute contributions as part of the project.

Contributors need to submit a CLA at https://cla.developers.google.com/. Generally, you only need to submit a CLA once across Google open source projects - if you've previously submitted one for another Google project, you likely don't need to submit another.

**Sources: [CONTRIBUTING.md:6-17]()**

### License

The project is licensed under Apache License 2.0, which governs the terms for use, reproduction, and distribution of the work and any derivative contributions.

**Sources: [LICENSE:1-203]()**

## Development Workflow

### Code Review Process

All submissions, including those by project members, require code review through GitHub pull requests. No direct commits to the main branch are permitted.

The standard workflow follows these steps:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Fork as Forked Repository  
    participant PR as Pull Request
    participant Review as Code Review
    participant Main as Main Repository

    Dev->>Fork: "Clone and create feature branch"
    Dev->>Fork: "Implement changes"
    Dev->>Fork: "Commit and push changes"
    Dev->>PR: "Create pull request"
    PR->>Review: "Trigger review process"
    Review->>Dev: "Request changes (if needed)"
    Dev->>Fork: "Address review feedback"
    Review->>Main: "Approve and merge"
```

**Sources: [CONTRIBUTING.md:19-24]()**

### Git Configuration

The repository uses specific Git attributes for file handling:

| File Type | Configuration | Purpose |
|-----------|---------------|---------|
| `*.ipynb` | `linguist-documentation` | Jupyter notebooks treated as documentation |

**Sources: [.gitattributes:1-2]()**

### Ignored Files

The following files and directories are excluded from version control:

| Pattern | Description |
|---------|-------------|
| `*.npz` | NumPy archive files (model weights) |
| `__pycache__/` | Python bytecode cache directories |

**Sources: [.gitignore:1-3]()**

## Project Structure for Contributors

### Multi-Framework Architecture

The BiT repository implements three parallel framework implementations with shared infrastructure:

```mermaid
graph TD
    subgraph "Shared Infrastructure"
        BitCommon["bit_common.py<br/>Argument parsing & logging"]
        BitHyperRule["bit_hyperrule.py<br/>Hyperparameter rules"]
        InputPipeline["input_pipeline_tf2_or_jax.py<br/>Data preprocessing"]
    end
    
    subgraph "Framework Implementations"
        TF2Dir["bit_tf2/<br/>TensorFlow 2 implementation"]
        PyTorchDir["bit_pytorch/<br/>PyTorch implementation"] 
        JAXDir["bit_jax/<br/>JAX/Flax implementation"]
    end
    
    subgraph "Interactive Examples"
        ColabDir["colabs/<br/>Jupyter notebooks"]
    end
    
    subgraph "Core Components Per Framework"
        TrainPy["train.py<br/>Training orchestration"]
        ModelsPy["models.py<br/>Architecture definitions"]
        UtilsPy["Framework-specific utilities"]
    end
    
    BitCommon --> TF2Dir
    BitCommon --> PyTorchDir
    BitCommon --> JAXDir
    
    BitHyperRule --> TF2Dir
    BitHyperRule --> PyTorchDir
    BitHyperRule --> JAXDir
    
    InputPipeline --> TF2Dir
    InputPipeline --> JAXDir
    
    TrainPy --> TF2Dir
    TrainPy --> PyTorchDir
    TrainPy --> JAXDir
    
    ModelsPy --> TF2Dir
    ModelsPy --> PyTorchDir
    ModelsPy --> JAXDir
    
    UtilsPy --> TF2Dir
    UtilsPy --> PyTorchDir
    UtilsPy --> JAXDir
```

**Sources: [CONTRIBUTING.md:1-30](), [.gitattributes:1-2](), [.gitignore:1-3]()**

### Contribution Areas

Contributors can focus on different areas of the codebase:

| Component | Location | Description |
|-----------|----------|-------------|
| **Shared Infrastructure** | `bit_common.py`, `bit_hyperrule.py` | Cross-framework utilities and hyperparameter rules |
| **TensorFlow 2** | `bit_tf2/` | TF2-specific model implementations and training |
| **PyTorch** | `bit_pytorch/` | PyTorch-specific model implementations and utilities |
| **JAX/Flax** | `bit_jax/` | JAX/Flax-specific implementations with functional programming |
| **Data Pipeline** | `input_pipeline_tf2_or_jax.py` | Data loading and preprocessing (TF2/JAX) |
| **Interactive Examples** | `colabs/` | Jupyter notebooks for demonstration and tutorials |

### Framework-Specific Considerations

When contributing to framework-specific implementations:

```mermaid
graph LR
    subgraph "TensorFlow 2 Stack"
        TF2Train["bit_tf2/train.py"]
        TF2Models["bit_tf2/models.py<br/>ResNetV2 implementation"]
        TF2Norm["bit_tf2/normalization.py<br/>GroupNormalization layer"]
    end
    
    subgraph "PyTorch Stack"
        PyTorchTrain["bit_pytorch/train.py"]
        PyTorchModels["bit_pytorch/models.py<br/>ResNetV2 implementation"]
        PyTorchLB["bit_pytorch/lbtoolbox.py<br/>Utilities & profiling"]
        PyTorchFew["bit_pytorch/fewshot.py<br/>Few-shot sampling"]
    end
    
    subgraph "JAX/Flax Stack"
        JAXTrain["bit_jax/train.py"]
        JAXModels["bit_jax/models.py<br/>Functional ResNet"]
        JAXTF2JAX["bit_jax/tf2jax.py<br/>Weight conversion utilities"]
    end
    
    TF2Train --> TF2Models
    TF2Models --> TF2Norm
    
    PyTorchTrain --> PyTorchModels
    PyTorchTrain --> PyTorchLB
    PyTorchTrain --> PyTorchFew
    
    JAXTrain --> JAXModels
    JAXTrain --> JAXTF2JAX
```

**Sources: [CONTRIBUTING.md:1-30](), [.gitignore:1-3]()**

## Community Guidelines

### Code of Conduct

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for:

- **Respectful Communication**: Professional and constructive interactions
- **Inclusive Environment**: Welcoming to contributors from diverse backgrounds  
- **Collaborative Development**: Focus on technical merit and project improvement
- **Constructive Feedback**: Helpful and actionable code review comments

### Best Practices

When contributing to the multi-framework codebase:

1. **Consistency Across Frameworks**: Maintain similar APIs and behavior patterns across `bit_tf2/`, `bit_pytorch/`, and `bit_jax/` implementations
2. **Shared Infrastructure**: Leverage common utilities in `bit_common.py` and `bit_hyperrule.py` rather than duplicating logic
3. **Documentation**: Update relevant Jupyter notebooks in `colabs/` when adding new features
4. **Testing**: Ensure changes work across all supported frameworks where applicable

**Sources: [CONTRIBUTING.md:26-30]()**

## Development Environment Setup

### Repository Structure Understanding

Before contributing, familiarize yourself with the key directories and their purposes:

```mermaid
graph TD
    Root["big_transfer repository"]
    
    subgraph "Implementation Directories"
        BitTF2["bit_tf2/<br/>TensorFlow 2 implementation"]
        BitPyTorch["bit_pytorch/<br/>PyTorch implementation"]
        BitJAX["bit_jax/<br/>JAX/Flax implementation"]
    end
    
    subgraph "Shared Modules"
        SharedUtils["bit_common.py<br/>bit_hyperrule.py<br/>input_pipeline_tf2_or_jax.py"]
    end
    
    subgraph "Documentation & Examples"  
        Colabs["colabs/<br/>Interactive notebooks"]
        Contributing["CONTRIBUTING.md<br/>LICENSE"]
    end
    
    subgraph "Configuration"
        GitFiles[".gitignore<br/>.gitattributes"]
    end
    
    Root --> BitTF2
    Root --> BitPyTorch  
    Root --> BitJAX
    Root --> SharedUtils
    Root --> Colabs
    Root --> Contributing
    Root --> GitFiles
```

### File Exclusions

Be aware that model weight files (`*.npz`) and Python cache directories (`__pycache__/`) are excluded from version control. Contributors should not attempt to commit these files.

**Sources: [.gitignore:1-3](), [.gitattributes:1-2](), [CONTRIBUTING.md:1-30]()**