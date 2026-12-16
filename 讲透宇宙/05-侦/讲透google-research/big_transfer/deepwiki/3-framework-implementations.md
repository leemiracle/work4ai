<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 3 Framework Implementations · fetched 2026-11-24 -->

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

