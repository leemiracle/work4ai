<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 4 Model Architecture and Variants · fetched 2026-11-24 -->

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

