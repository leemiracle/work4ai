<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · extra page LeNet Architecture · fetched 2026-11-22 -->

# LeNet Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



## Purpose and Scope

This document provides a detailed technical specification of the `LeNet` class implementation used as the primary neural network model in the Deep Leakage from Gradients attack. The LeNet architecture is a simplified convolutional neural network designed for image classification on CIFAR-100 data (32×32×3 RGB images). This page covers the layer structure, activation functions, dimensionality transformations, and the rationale for using this architecture in the gradient leakage demonstration.

For information about ResNet architectures also available in the codebase, see [4.2.2](#4.2.2). For details on weight initialization, see [4.2.3](#4.2.3). For understanding how LeNet is used in the attack implementation, see [4.1](#4.1).

**Sources:** [models/vision.py:15-36]()

---

## Architecture Overview

The `LeNet` class is implemented as a PyTorch `nn.Module` in [models/vision.py:15-36](). It consists of two main components:

| Component | Type | Description |
|-----------|------|-------------|
| `self.body` | `nn.Sequential` | Three convolutional layers with Sigmoid activations |
| `self.fc` | `nn.Sequential` | Single linear layer mapping to 100 output classes |

The architecture is specifically designed for the gradient leakage attack demonstration because its simplicity makes the gradient matching optimization converge more reliably while still producing meaningful gradients that contain recoverable information about the input data.

### LeNet Module Structure

```mermaid
graph TB
    subgraph "LeNet Class [models/vision.py:15-36]"
        INIT["__init__()<br/>Constructor"]
        FWD["forward(x)<br/>Forward pass method"]
        
        subgraph "self.body [nn.Sequential]"
            CONV1["Conv2d(3→12)<br/>kernel=5, stride=2, padding=2"]
            ACT1["Sigmoid()"]
            CONV2["Conv2d(12→12)<br/>kernel=5, stride=2, padding=2"]
            ACT2["Sigmoid()"]
            CONV3["Conv2d(12→12)<br/>kernel=5, stride=1, padding=2"]
            ACT3["Sigmoid()"]
        end
        
        subgraph "self.fc [nn.Sequential]"
            FC["Linear(768→100)"]
        end
        
        INIT --> CONV1
        INIT --> FC
        
        FWD --> CONV1
        CONV1 --> ACT1
        ACT1 --> CONV2
        CONV2 --> ACT2
        ACT2 --> CONV3
        CONV3 --> ACT3
        ACT3 --> |"view(-1, 768)"| FC
    end
```

**Sources:** [models/vision.py:15-36]()

---

## Layer-by-Layer Breakdown

### Convolutional Layers (self.body)

The `self.body` component is defined as an `nn.Sequential` module containing three convolutional layers interleaved with Sigmoid activation functions [models/vision.py:19-26]().

#### Layer 1: First Convolutional Layer

```python
nn.Conv2d(3, 12, kernel_size=5, padding=5//2, stride=2)
```

| Parameter | Value | Effect |
|-----------|-------|--------|
| Input channels | 3 | RGB color channels |
| Output channels | 12 | Feature maps produced |
| Kernel size | 5×5 | Receptive field size |
| Padding | 2 | Maintains spatial dimensions |
| Stride | 2 | Reduces spatial dimensions by half |

**Dimensionality transformation:** `(batch, 3, 32, 32)` → `(batch, 12, 16, 16)`

#### Layer 2: Second Convolutional Layer

```python
nn.Conv2d(12, 12, kernel_size=5, padding=5//2, stride=2)
```

| Parameter | Value | Effect |
|-----------|-------|--------|
| Input channels | 12 | From previous layer |
| Output channels | 12 | Maintains feature count |
| Kernel size | 5×5 | Same receptive field |
| Padding | 2 | Maintains spatial dimensions |
| Stride | 2 | Reduces spatial dimensions by half |

**Dimensionality transformation:** `(batch, 12, 16, 16)` → `(batch, 12, 8, 8)`

#### Layer 3: Third Convolutional Layer

```python
nn.Conv2d(12, 12, kernel_size=5, padding=5//2, stride=1)
```

| Parameter | Value | Effect |
|-----------|-------|--------|
| Input channels | 12 | From previous layer |
| Output channels | 12 | Maintains feature count |
| Kernel size | 5×5 | Same receptive field |
| Padding | 2 | Maintains spatial dimensions |
| Stride | 1 | Preserves spatial dimensions |

**Dimensionality transformation:** `(batch, 12, 8, 8)` → `(batch, 12, 8, 8)`

**Sources:** [models/vision.py:19-26]()

### Fully Connected Layer (self.fc)

The `self.fc` component is defined as an `nn.Sequential` module containing a single linear layer [models/vision.py:27-29]():

```python
nn.Linear(768, 100)
```

| Parameter | Value | Calculation |
|-----------|-------|-------------|
| Input features | 768 | `12 channels × 8 × 8 spatial dimensions` |
| Output features | 100 | Number of classes in CIFAR-100 |

The flattening operation occurs in the forward pass at [models/vision.py:33]() using `out.view(out.size(0), -1)`, which reshapes `(batch, 12, 8, 8)` to `(batch, 768)`.

**Sources:** [models/vision.py:27-29](), [models/vision.py:33]()

---

## Forward Pass Flow

The `forward` method implements the data flow through the network [models/vision.py:31-36]().

### Data Flow Diagram

```mermaid
graph LR
    INPUT["Input x<br/>(batch, 3, 32, 32)"]
    
    BODY["self.body(x)<br/>Sequential CNN"]
    
    BODY_OUT["out<br/>(batch, 12, 8, 8)"]
    
    VIEW["out.view(out.size(0), -1)<br/>Flatten operation"]
    
    VIEW_OUT["out<br/>(batch, 768)"]
    
    FC["self.fc(out)<br/>Linear layer"]
    
    OUTPUT["out<br/>(batch, 100)"]
    
    INPUT --> BODY
    BODY --> BODY_OUT
    BODY_OUT --> VIEW
    VIEW --> VIEW_OUT
    VIEW_OUT --> FC
    FC --> OUTPUT
```

### Step-by-Step Forward Pass

1. **Input:** `x` with shape `(batch_size, 3, 32, 32)` representing RGB images
2. **Convolutional processing:** `out = self.body(x)` applies three conv layers with Sigmoid activations [models/vision.py:32]()
3. **Flattening:** `out = out.view(out.size(0), -1)` reshapes to `(batch_size, 768)` [models/vision.py:33]()
4. **Classification:** `out = self.fc(out)` produces logits with shape `(batch_size, 100)` [models/vision.py:35]()
5. **Output:** Returns logits (not probabilities) for 100 classes

The commented-out print statement at [models/vision.py:34]() was likely used during development to verify the flattened dimension is 768.

**Sources:** [models/vision.py:31-36]()

---

## Design Choices

### Activation Function: Sigmoid

The LeNet implementation uses `nn.Sigmoid` as the activation function [models/vision.py:18](), rather than the more common ReLU. This is stored in the `act` variable and applied after each convolutional layer.

**Rationale for Sigmoid:**
- **Gradient characteristics:** Sigmoid produces smooth, bounded gradients that may contain more recoverable information about inputs compared to the sparse gradients from ReLU
- **Optimization landscape:** The continuous, non-zero gradients from Sigmoid may facilitate gradient matching in the LBFGS optimization used by the attack
- **Historical context:** Original LeNet architectures used sigmoid-like activations before ReLU became standard

**Trade-offs:**
- Sigmoid can suffer from vanishing gradients in deep networks, but with only 3 convolutional layers, this is not a significant issue
- Computational cost is slightly higher than ReLU, but negligible for this small network

**Sources:** [models/vision.py:18-26]()

### Input/Output Specifications

#### Input Requirements

The network expects input tensors with the following specifications:

| Property | Value | Notes |
|----------|-------|-------|
| Shape | `(batch, 3, 32, 32)` | Standard CIFAR image format |
| Channels | 3 | RGB color channels |
| Spatial dimensions | 32×32 pixels | CIFAR-100 image size |
| Value range | Typically [0, 1] or normalized | Depends on preprocessing |

#### Output Specifications

| Property | Value | Notes |
|----------|-------|-------|
| Shape | `(batch, 100)` | One logit per CIFAR-100 class |
| Type | Logits | Not probability distributions |
| Post-processing | Apply softmax or cross-entropy loss | Handled externally |

**Sources:** [models/vision.py:20](), [models/vision.py:28]()

### Architecture Dimensions

The following diagram illustrates the spatial dimension transformations through the network:

```mermaid
graph TB
    subgraph "Spatial Dimension Progression"
        D1["Input<br/>32×32×3<br/>(H×W×C)"]
        D2["After Conv1+Sigmoid<br/>16×16×12<br/>(stride=2)"]
        D3["After Conv2+Sigmoid<br/>8×8×12<br/>(stride=2)"]
        D4["After Conv3+Sigmoid<br/>8×8×12<br/>(stride=1)"]
        D5["After Flatten<br/>768×1<br/>(12*8*8)"]
        D6["After FC<br/>100×1<br/>(classes)"]
    end
    
    D1 --> |"Conv2d: k=5, s=2, p=2"| D2
    D2 --> |"Conv2d: k=5, s=2, p=2"| D3
    D3 --> |"Conv2d: k=5, s=1, p=2"| D4
    D4 --> |"view(batch, -1)"| D5
    D5 --> |"Linear(768, 100)"| D6
```

**Sources:** [models/vision.py:19-29]()

---

## Usage in the Attack

### Role in Gradient Leakage

The LeNet architecture serves as the shared model in the gradient leakage attack (see [4.1.3](#4.1.3) for the optimization loop details). Its specific characteristics make it suitable for demonstrating the vulnerability:

1. **Gradient Richness:** The 768-dimensional feature representation before the final layer provides a rich gradient signal
2. **Parameter Count:** With approximately 7,812 trainable parameters (calculated from layer dimensions), the gradient vector is substantial enough to contain recoverable information
3. **Convergence Properties:** The simple architecture allows the LBFGS optimizer to converge reliably in 300 iterations

### Instantiation and Initialization

In the attack implementation, LeNet is instantiated and initialized as follows:

```python
net = LeNet()
net.apply(weights_init)
```

The `weights_init` function [models/vision.py:9-13]() initializes all weights and biases uniformly in the range [-0.5, 0.5]. This consistent initialization is important for reproducibility of the attack results. See [4.2.3](#4.2.3) for details on the initialization function.

### Gradient Computation

The LeNet model is used in two contexts during the attack:

1. **Ground Truth Gradient Computation:** Forward pass with real data to compute target gradients [4.1.2](#4.1.2)
2. **Dummy Gradient Computation:** Repeated forward passes with dummy data during optimization [4.1.3](#4.1.3)

Both contexts use the same LeNet instance with the same weights, ensuring that gradient differences reflect only data differences, not model differences.

**Sources:** [models/vision.py:15-36](), [models/vision.py:9-13]()

---

## Parameter Count Analysis

Understanding the total number of parameters helps explain the dimensionality of the gradient space used in the attack.

### Layer-wise Parameter Breakdown

| Layer | Parameters | Calculation |
|-------|-----------|-------------|
| Conv1 weights | 900 | `(5×5×3)×12 = 900` |
| Conv1 bias | 12 | `12` |
| Conv2 weights | 3,600 | `(5×5×12)×12 = 3,600` |
| Conv2 bias | 12 | `12` |
| Conv3 weights | 3,600 | `(5×5×12)×12 = 3,600` |
| Conv3 bias | 12 | `12` |
| FC weights | 76,800 | `768×100 = 76,800` |
| FC bias | 100 | `100` |
| **Total** | **85,036** | Sum of all parameters |

### Gradient Vector Dimensionality

The gradient vector produced by LeNet has 85,036 elements, one for each trainable parameter. This high-dimensional gradient space contains sufficient information to reconstruct the original input data through the gradient matching algorithm. The vulnerability exists because the mapping from input space (32×32×3 = 3,072 dimensions) to gradient space (85,036 dimensions) is information-preserving for small batch sizes.

**Sources:** [models/vision.py:20-28]()

---

## Comparison with Standard LeNet

The implementation in this codebase differs from the classical LeNet-5 architecture:

| Aspect | Classical LeNet-5 | This Implementation |
|--------|-------------------|---------------------|
| Input size | 32×32 grayscale | 32×32 RGB |
| Input channels | 1 | 3 |
| Activation | Tanh | Sigmoid |
| Pooling | Average pooling | Strided convolutions |
| Output classes | 10 (MNIST) | 100 (CIFAR-100) |
| Architecture style | 1990s design | Modern PyTorch style |

The adaptation to RGB input and 100-class output makes this LeNet variant specifically tailored for CIFAR-100, which is the primary dataset used in the gradient leakage demonstrations.

**Sources:** [models/vision.py:15-36]()

---

## Code Entity Reference

For quick navigation to specific components:

- **Class definition:** [models/vision.py:15]()
- **Constructor:** [models/vision.py:16-29]()
- **Body sequential:** [models/vision.py:19-26]()
- **FC sequential:** [models/vision.py:27-29]()
- **Forward method:** [models/vision.py:31-36]()
- **Activation variable:** [models/vision.py:18]()

**Sources:** [models/vision.py:15-36]()

---

