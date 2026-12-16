<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · extra page ResNet Architectures · fetched 2026-11-22 -->

# ResNet Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



## Purpose and Scope

This document describes the ResNet (Residual Network) family of architectures provided in [models/vision.py:39-158](). The implementation includes five ResNet variants (ResNet18, ResNet34, ResNet50, ResNet101, ResNet152) built from two types of residual blocks: `BasicBlock` and `Bottleneck`. While the gradient leakage attack demonstration primarily uses LeNet (see [4.2.1](#4.2.1)), these deeper architectures are available for testing the attack on more complex models.

For the weight initialization used with these models, see [4.2.3](#4.2.3). For the main model class used in the attack demonstration, see [4.2.1](#4.2.1).

**Sources:** [models/vision.py:39-158]()

## Architecture Overview

The ResNet implementation follows the Deep Residual Learning architecture introduced by He et al., enabling training of very deep networks through residual connections (skip connections) that allow gradients to flow directly through the network.

### ResNet Architecture Hierarchy

```mermaid
graph TB
    subgraph "Factory Functions"
        F18["ResNet18()<br/>[models/vision.py:144-145]"]
        F34["ResNet34()<br/>[models/vision.py:147-148]"]
        F50["ResNet50()<br/>[models/vision.py:150-151]"]
        F101["ResNet101()<br/>[models/vision.py:153-154]"]
        F152["ResNet152()<br/>[models/vision.py:156-157]"]
    end
    
    subgraph "Main Architecture Class"
        RESNET["ResNet<br/>[models/vision.py:111-141]"]
    end
    
    subgraph "Building Block Classes"
        BASIC["BasicBlock<br/>expansion=1<br/>[models/vision.py:58-80]"]
        BOTTLENECK["Bottleneck<br/>expansion=4<br/>[models/vision.py:83-108]"]
    end
    
    subgraph "Core Components"
        CONV["nn.Conv2d<br/>Convolutional layers"]
        BN["nn.BatchNorm2d<br/>Batch normalization"]
        SIGMOID["F.Sigmoid<br/>Activation function"]
        SHORTCUT["Shortcut Connection<br/>Identity or projection"]
    end
    
    F18 -->|"block=BasicBlock<br/>num_blocks=[2,2,2,2]"| RESNET
    F34 -->|"block=BasicBlock<br/>num_blocks=[3,4,6,3]"| RESNET
    F50 -->|"block=Bottleneck<br/>num_blocks=[3,4,6,3]"| RESNET
    F101 -->|"block=Bottleneck<br/>num_blocks=[3,4,23,3]"| RESNET
    F152 -->|"block=Bottleneck<br/>num_blocks=[3,8,36,3]"| RESNET
    
    RESNET -->|"shallow networks"| BASIC
    RESNET -->|"deep networks"| BOTTLENECK
    
    BASIC --> CONV
    BASIC --> BN
    BASIC --> SIGMOID
    BASIC --> SHORTCUT
    
    BOTTLENECK --> CONV
    BOTTLENECK --> BN
    BOTTLENECK --> SIGMOID
    BOTTLENECK --> SHORTCUT
```

**Sources:** [models/vision.py:58-157]()

## Building Block Components

### BasicBlock

The `BasicBlock` class [models/vision.py:58-80]() implements a two-layer residual block used in ResNet18 and ResNet34.

**Architecture:**
- **First path (main):** Conv3x3 → BatchNorm → Sigmoid → Conv3x3 → BatchNorm
- **Second path (shortcut):** Identity mapping or 1x1 Conv projection
- **Combination:** Add paths, then apply Sigmoid

**Key characteristics:**
- `expansion = 1`: Output channels equal the `planes` parameter
- Two 3x3 convolutional layers with batch normalization
- Shortcut connection uses 1x1 convolution when dimensions change

```mermaid
graph LR
    subgraph "BasicBlock Forward Pass"
        INPUT["Input<br/>in_planes channels"]
        
        subgraph "Main Path"
            CONV1["conv1<br/>Conv2d 3x3<br/>stride=stride"]
            BN1["bn1<br/>BatchNorm2d"]
            SIG1["Sigmoid"]
            CONV2["conv2<br/>Conv2d 3x3<br/>stride=1"]
            BN2["bn2<br/>BatchNorm2d"]
        end
        
        subgraph "Shortcut Path"
            SHORT["shortcut<br/>Identity or<br/>Conv2d 1x1"]
        end
        
        ADD["Add"]
        SIG_OUT["Sigmoid"]
        OUTPUT["Output<br/>planes channels"]
        
        INPUT --> CONV1
        CONV1 --> BN1
        BN1 --> SIG1
        SIG1 --> CONV2
        CONV2 --> BN2
        BN2 --> ADD
        
        INPUT --> SHORT
        SHORT --> ADD
        
        ADD --> SIG_OUT
        SIG_OUT --> OUTPUT
    end
```

**Source code structure:**
```
BasicBlock.__init__(self, in_planes, planes, stride=1)
├── self.conv1: Conv2d(in_planes → planes, kernel=3, stride, padding=1)
├── self.bn1: BatchNorm2d(planes)
├── self.conv2: Conv2d(planes → planes, kernel=3, stride=1, padding=1)
├── self.bn2: BatchNorm2d(planes)
└── self.shortcut: Sequential (identity or projection)
```

**Sources:** [models/vision.py:58-80]()

### Bottleneck

The `Bottleneck` class [models/vision.py:83-108]() implements a three-layer residual block used in ResNet50, ResNet101, and ResNet152.

**Architecture:**
- **First path (main):** Conv1x1 → BatchNorm → Sigmoid → Conv3x3 → BatchNorm → Sigmoid → Conv1x1 → BatchNorm
- **Second path (shortcut):** Identity mapping or 1x1 Conv projection
- **Combination:** Add paths, then apply Sigmoid

**Key characteristics:**
- `expansion = 4`: Output channels are `4 * planes`
- Three convolutions: 1x1 (reduce) → 3x3 (process) → 1x1 (expand)
- More parameter-efficient than BasicBlock for deep networks

```mermaid
graph LR
    subgraph "Bottleneck Forward Pass"
        INPUT["Input<br/>in_planes channels"]
        
        subgraph "Main Path"
            CONV1["conv1<br/>Conv2d 1x1<br/>reduce dims"]
            BN1["bn1<br/>BatchNorm2d"]
            SIG1["Sigmoid"]
            CONV2["conv2<br/>Conv2d 3x3<br/>stride=stride"]
            BN2["bn2<br/>BatchNorm2d"]
            SIG2["Sigmoid"]
            CONV3["conv3<br/>Conv2d 1x1<br/>expand dims"]
            BN3["bn3<br/>BatchNorm2d"]
        end
        
        subgraph "Shortcut Path"
            SHORT["shortcut<br/>Identity or<br/>Conv2d 1x1"]
        end
        
        ADD["Add"]
        SIG_OUT["Sigmoid"]
        OUTPUT["Output<br/>expansion*planes<br/>channels"]
        
        INPUT --> CONV1
        CONV1 --> BN1
        BN1 --> SIG1
        SIG1 --> CONV2
        CONV2 --> BN2
        BN2 --> SIG2
        SIG2 --> CONV3
        CONV3 --> BN3
        BN3 --> ADD
        
        INPUT --> SHORT
        SHORT --> ADD
        
        ADD --> SIG_OUT
        SIG_OUT --> OUTPUT
    end
```

**Source code structure:**
```
Bottleneck.__init__(self, in_planes, planes, stride=1)
├── self.conv1: Conv2d(in_planes → planes, kernel=1)
├── self.bn1: BatchNorm2d(planes)
├── self.conv2: Conv2d(planes → planes, kernel=3, stride, padding=1)
├── self.bn2: BatchNorm2d(planes)
├── self.conv3: Conv2d(planes → expansion*planes, kernel=1)
├── self.bn3: BatchNorm2d(expansion*planes)
└── self.shortcut: Sequential (identity or projection)
```

**Sources:** [models/vision.py:83-108]()

## ResNet Main Class

The `ResNet` class [models/vision.py:111-141]() orchestrates building blocks into a complete deep residual network.

### Network Structure

```mermaid
graph TB
    INPUT["Input Image<br/>3 x 32 x 32"]
    
    CONV1["conv1<br/>Conv2d(3→64, kernel=3)"]
    BN1["bn1<br/>BatchNorm2d(64)"]
    SIG1["Sigmoid"]
    
    LAYER1["layer1<br/>num_blocks[0] blocks<br/>64 channels"]
    LAYER2["layer2<br/>num_blocks[1] blocks<br/>128 channels"]
    LAYER3["layer3<br/>num_blocks[2] blocks<br/>256 channels"]
    LAYER4["layer4<br/>num_blocks[3] blocks<br/>512 channels"]
    
    POOL["avg_pool2d<br/>kernel=4"]
    FLATTEN["view(batch, -1)<br/>Flatten"]
    LINEAR["linear<br/>Linear(512*expansion → num_classes)"]
    
    OUTPUT["Output<br/>Class logits"]
    
    INPUT --> CONV1
    CONV1 --> BN1
    BN1 --> SIG1
    SIG1 --> LAYER1
    LAYER1 --> LAYER2
    LAYER2 --> LAYER3
    LAYER3 --> LAYER4
    LAYER4 --> POOL
    POOL --> FLATTEN
    FLATTEN --> LINEAR
    LINEAR --> OUTPUT
```

**Key methods:**

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `__init__` | `block`, `num_blocks`, `num_classes=10` | Constructs the full ResNet architecture |
| `_make_layer` | `block`, `planes`, `num_blocks`, `stride` | Creates a layer with multiple residual blocks |
| `forward` | `x` | Forward propagation through the network |

**Sources:** [models/vision.py:111-141]()

### Layer Construction

The `_make_layer` method [models/vision.py:124-130]() builds a layer by stacking multiple blocks:

1. First block uses the specified stride (for potential downsampling)
2. Remaining blocks use stride=1
3. Updates `self.in_planes` to track channel progression

**Example for ResNet18 layer1:**
```
_make_layer(BasicBlock, planes=64, num_blocks=2, stride=1)
  → [BasicBlock(64→64, stride=1), BasicBlock(64→64, stride=1)]
```

**Sources:** [models/vision.py:124-130]()

## ResNet Variants

The codebase provides five ResNet variants through factory functions [models/vision.py:144-157]():

| Variant | Factory Function | Block Type | Block Configuration | Total Layers | Parameters |
|---------|-----------------|------------|-------------------|--------------|------------|
| ResNet18 | `ResNet18()` | `BasicBlock` | [2, 2, 2, 2] | 18 | ~11M |
| ResNet34 | `ResNet34()` | `BasicBlock` | [3, 4, 6, 3] | 34 | ~21M |
| ResNet50 | `ResNet50()` | `Bottleneck` | [3, 4, 6, 3] | 50 | ~23M |
| ResNet101 | `ResNet101()` | `Bottleneck` | [3, 4, 23, 3] | 101 | ~42M |
| ResNet152 | `ResNet152()` | `Bottleneck` | [3, 8, 36, 3] | 152 | ~58M |

### Variant Instantiation

```mermaid
graph TB
    subgraph "ResNet18/34 - Shallow Networks"
        R18["ResNet18()<br/>[2,2,2,2]"]
        R34["ResNet34()<br/>[3,4,6,3]"]
        
        R18 -->|"uses"| BB["BasicBlock<br/>2 convolutions<br/>expansion=1"]
        R34 -->|"uses"| BB
    end
    
    subgraph "ResNet50/101/152 - Deep Networks"
        R50["ResNet50()<br/>[3,4,6,3]"]
        R101["ResNet101()<br/>[3,4,23,3]"]
        R152["ResNet152()<br/>[3,8,36,3]"]
        
        R50 -->|"uses"| BN["Bottleneck<br/>3 convolutions<br/>expansion=4"]
        R101 -->|"uses"| BN
        R152 -->|"uses"| BN
    end
    
    BB -->|"layer1: 64 channels<br/>layer2: 128 channels<br/>layer3: 256 channels<br/>layer4: 512 channels"| CHANNELS["Channel Progression"]
    BN -->|"layer1: 64→256<br/>layer2: 128→512<br/>layer3: 256→1024<br/>layer4: 512→2048"| CHANNELS
```

**Usage example:**
```python
# Instantiate ResNet50
model = ResNet50()
model.apply(weights_init)  # Initialize weights
output = model(input_tensor)  # Forward pass
```

**Sources:** [models/vision.py:144-157]()

## Implementation-Specific Characteristics

### Activation Function

This implementation uses `F.Sigmoid` activation [models/vision.py:76,79,103-107]() instead of the standard ReLU. This is an unusual choice that affects:
- Gradient flow characteristics
- Training dynamics
- Potential for gradient vanishing in very deep networks

**Locations:**
- `BasicBlock.forward`: Lines 76, 79
- `Bottleneck.forward`: Lines 103, 104, 107
- `ResNet.forward`: Line 133

### Stride Configuration

All layers are constructed with `stride=1` [models/vision.py:118-121](), unlike standard ResNet implementations that use stride=2 for downsampling. This means:
- Spatial dimensions are preserved across layers
- Downsampling only occurs in the initial conv1 layer (implicitly) and pooling layer
- May result in higher memory usage and computation

### Default Number of Classes

The `ResNet.__init__` method defaults to `num_classes=10` [models/vision.py:112](), suitable for CIFAR-10. For CIFAR-100 (used in the gradient leakage attack), this would need to be specified as `num_classes=100`.

**Sources:** [models/vision.py:76-107,112,118-121,133]()

## Residual Learning Mechanism

Both building blocks implement the core residual learning principle:

**Mathematical formulation:**
```
output = F.Sigmoid(F(x) + shortcut(x))
```

Where:
- `F(x)` is the main path transformation (2 layers for BasicBlock, 3 for Bottleneck)
- `shortcut(x)` is either identity mapping or 1x1 convolution projection
- The addition enables gradient flow directly through the network

### Shortcut Connection Logic

```mermaid
graph TB
    INPUT["Input<br/>in_planes channels"]
    
    COND{"Dimension<br/>Change?<br/>(stride != 1<br/>OR<br/>in_planes != expansion*planes)"}
    
    IDENTITY["Identity Shortcut<br/>shortcut = Sequential()"]
    PROJECTION["Projection Shortcut<br/>Conv2d 1x1<br/>+ BatchNorm2d"]
    
    MAIN["Main Path<br/>Convolutions<br/>+ BatchNorm<br/>+ Activations"]
    
    ADD["Element-wise<br/>Addition"]
    FINAL["Final Activation<br/>Sigmoid"]
    OUTPUT["Output"]
    
    INPUT --> COND
    COND -->|"No"| IDENTITY
    COND -->|"Yes"| PROJECTION
    
    INPUT --> MAIN
    MAIN --> ADD
    IDENTITY --> ADD
    PROJECTION --> ADD
    
    ADD --> FINAL
    FINAL --> OUTPUT
```

**Implementation details:**
- **BasicBlock:** [models/vision.py:68-73]()
- **Bottleneck:** [models/vision.py:95-100]()

**Sources:** [models/vision.py:68-73,95-100]()

## Usage in Gradient Leakage Context

While the gradient leakage attack demonstration primarily uses LeNet (see [4.2.1](#4.2.1)), the ResNet architectures can be used to:

1. **Test attack scalability:** Evaluate whether gradient leakage works on deeper networks
2. **Analyze gradient information:** Compare gradient patterns between shallow and deep architectures
3. **Benchmark reconstruction quality:** Assess if network depth affects reconstruction fidelity

**Potential integration with attack:**
```python
# Replace LeNet with ResNet in main.py
from models.vision import ResNet18

net = ResNet18()
net.apply(weights_init)
# Continue with gradient leakage attack as normal
```

The deeper architectures provide more gradients (more parameters), which could theoretically:
- Provide more information for reconstruction
- Make optimization more complex due to higher-dimensional gradient space
- Change convergence characteristics of the LBFGS optimizer

**Note:** The main attack demonstration uses LeNet for simplicity and computational efficiency. ResNet variants are provided for extensibility and research exploration.

**Sources:** [models/vision.py:144-157](), implicit from overall system architecture

## Summary Table

| Component | File Location | Purpose | Key Attributes |
|-----------|--------------|---------|----------------|
| `BasicBlock` | [models/vision.py:58-80]() | 2-layer residual block | expansion=1, Sigmoid activation |
| `Bottleneck` | [models/vision.py:83-108]() | 3-layer residual block | expansion=4, 1x1→3x3→1x1 pattern |
| `ResNet` | [models/vision.py:111-141]() | Main architecture class | Orchestrates blocks into full network |
| `ResNet18()` | [models/vision.py:144-145]() | 18-layer variant | BasicBlock, [2,2,2,2] |
| `ResNet34()` | [models/vision.py:147-148]() | 34-layer variant | BasicBlock, [3,4,6,3] |
| `ResNet50()` | [models/vision.py:150-151]() | 50-layer variant | Bottleneck, [3,4,6,3] |
| `ResNet101()` | [models/vision.py:153-154]() | 101-layer variant | Bottleneck, [3,4,23,3] |
| `ResNet152()` | [models/vision.py:156-157]() | 152-layer variant | Bottleneck, [3,8,36,3] |

**Sources:** [models/vision.py:58-157]()

---

