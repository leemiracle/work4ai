<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 1 Overview · fetched 2026-11-24 -->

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

