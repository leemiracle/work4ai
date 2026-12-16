<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · extra page Ground Truth Gradient Computation · fetched 2026-11-22 -->

# Ground Truth Gradient Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page details the ground truth gradient computation phase in the Deep Leakage from Gradients attack implementation. This phase computes the original gradients from real training data, which represent the "leaked information" that an attacker would observe in a distributed learning scenario. These gradients become the fixed target that the optimization loop attempts to match.

For information about how ground truth data is loaded and preprocessed, see [Data Loading and Preprocessing](#4.1.1). For details on how these gradients are used in the optimization process, see [The Optimization Loop](#4.1.3). For the theoretical foundation of why gradients leak private information, see [The Gradient Matching Algorithm](#3.2).

**Sources:** [main.py:59-64]()

---

## Overview

The ground truth gradient computation occurs at [main.py:59-64]() and produces a tuple of gradient tensors representing the derivative of the loss with respect to each parameter in the neural network. This computation simulates what happens during normal training on a client node in federated learning—the key difference is that in a distributed setting, these gradients would be shared with a central server, creating the privacy vulnerability this research demonstrates.

```mermaid
graph TB
    subgraph "Input (from 4.1.1)"
        GT_DATA["gt_data<br/>(1, 3, 32, 32)"]
        GT_LABEL["gt_label<br/>torch.Tensor([class_idx])"]
    end
    
    subgraph "Preprocessing"
        ONEHOT["label_to_onehot()<br/>from utils.py"]
        GT_ONEHOT["gt_onehot_label<br/>(1, 100) tensor"]
    end
    
    subgraph "Model Architecture"
        NET["net = LeNet()<br/>from models.vision"]
        PARAMS["net.parameters()<br/>All trainable weights"]
    end
    
    subgraph "Forward Pass (line 60)"
        FORWARD["pred = net(gt_data)"]
        PRED["pred<br/>(1, 100) logits"]
    end
    
    subgraph "Loss Computation (line 61)"
        CRITERION["criterion = cross_entropy_for_onehot<br/>from utils.py"]
        LOSS["y<br/>scalar loss value"]
    end
    
    subgraph "Gradient Computation (line 62)"
        AUTOGRAD["torch.autograd.grad(y, net.parameters())"]
        DY_DX["dy_dx<br/>tuple of gradient tensors"]
    end
    
    subgraph "Storage (line 64)"
        CLONE["_.detach().clone() for each gradient"]
        ORIGINAL["original_dy_dx<br/>list of detached gradient tensors"]
    end
    
    GT_DATA --> FORWARD
    GT_LABEL --> ONEHOT
    ONEHOT --> GT_ONEHOT
    GT_ONEHOT --> CRITERION
    NET --> FORWARD
    NET --> PARAMS
    FORWARD --> PRED
    PRED --> CRITERION
    CRITERION --> LOSS
    LOSS --> AUTOGRAD
    PARAMS --> AUTOGRAD
    AUTOGRAD --> DY_DX
    DY_DX --> CLONE
    CLONE --> ORIGINAL
    
    style ORIGINAL fill:#ffcccc
    style AUTOGRAD fill:#ffeecc
    style LOSS fill:#eeffee
```

**Diagram: Ground Truth Gradient Computation Data Flow**

**Sources:** [main.py:46-64](), [utils.py:5-12]()

---

## Step-by-Step Computation Process

### Label Conversion to One-Hot Encoding

Before computing gradients, the integer ground truth label is converted to a one-hot encoded vector at [main.py:46]():

```python
gt_onehot_label = label_to_onehot(gt_label)
```

The `label_to_onehot` function from [utils.py:5-9]() creates a 100-dimensional vector (for CIFAR-100's 100 classes) with a 1.0 at the class index and 0.0 elsewhere. This representation is required by the custom loss function used in the attack.

| Variable | Shape | Type | Description |
|----------|-------|------|-------------|
| `gt_label` | `(1,)` | `torch.Tensor` | Integer class index |
| `gt_onehot_label` | `(1, 100)` | `torch.Tensor` | One-hot encoded label vector |

**Sources:** [main.py:46](), [utils.py:5-9]()

---

### Forward Pass Through the Network

At [main.py:60](), the ground truth data is passed through the initialized LeNet model:

```python
pred = net(gt_data)
```

This forward pass computes the model's predictions (logits) for the input image. The `net` object is a `LeNet` instance initialized at [main.py:51]() and configured with random weights via `weights_init` at [main.py:56]().

| Variable | Shape | Type | Description |
|----------|-------|------|-------------|
| `gt_data` | `(1, 3, 32, 32)` | `torch.Tensor` | Input image batch |
| `pred` | `(1, 100)` | `torch.Tensor` | Raw prediction logits |
| `net` | N/A | `LeNet` | Neural network model |

**Sources:** [main.py:51](), [main.py:56](), [main.py:60]()

---

### Loss Calculation

The loss is computed at [main.py:61]() using a custom cross-entropy function designed for one-hot encoded labels:

```python
y = criterion(pred, gt_onehot_label)
```

The `criterion` variable references `cross_entropy_for_onehot` from [utils.py:11-12](), which computes:

$$\text{loss} = \text{mean}\left(\sum_{i} -\text{target}_i \cdot \log(\text{softmax}(\text{pred}_i))\right)$$

This produces a scalar loss value representing the model's error on the ground truth data.

**Sources:** [main.py:57](), [main.py:61](), [utils.py:11-12]()

---

### Gradient Computation via Autograd

The critical gradient computation occurs at [main.py:62]():

```python
dy_dx = torch.autograd.grad(y, net.parameters())
```

This line invokes PyTorch's automatic differentiation system to compute $\frac{\partial y}{\partial \theta}$ where $\theta$ represents all trainable parameters in the network. The result is a tuple of tensors, one for each parameter in `net.parameters()`.

```mermaid
graph TB
    subgraph "Loss Value"
        Y["y (scalar)<br/>cross-entropy loss"]
    end
    
    subgraph "LeNet Parameters"
        CONV1_W["conv1.weight<br/>(12, 3, 5, 5)"]
        CONV1_B["conv1.bias<br/>(12,)"]
        CONV2_W["conv2.weight<br/>(12, 12, 5, 5)"]
        CONV2_B["conv2.bias<br/>(12,)"]
        FC1_W["fc1.weight<br/>(192, 100)"]
        FC1_B["fc1.bias<br/>(192,)"]
        FC2_W["fc2.weight<br/>(100, 192)"]
        FC2_B["fc2.bias<br/>(100,)"]
    end
    
    subgraph "torch.autograd.grad()"
        AUTOGRAD["torch.autograd.grad(y, net.parameters())"]
    end
    
    subgraph "Gradient Tuple"
        GRAD_TUPLE["dy_dx = tuple of 8 tensors"]
        G1["grad[0]: ∂y/∂conv1.weight"]
        G2["grad[1]: ∂y/∂conv1.bias"]
        G3["grad[2]: ∂y/∂conv2.weight"]
        G4["grad[3]: ∂y/∂conv2.bias"]
        G5["grad[4]: ∂y/∂fc1.weight"]
        G6["grad[5]: ∂y/∂fc1.bias"]
        G7["grad[6]: ∂y/∂fc2.weight"]
        G8["grad[7]: ∂y/∂fc2.bias"]
    end
    
    Y --> AUTOGRAD
    CONV1_W --> AUTOGRAD
    CONV1_B --> AUTOGRAD
    CONV2_W --> AUTOGRAD
    CONV2_B --> AUTOGRAD
    FC1_W --> AUTOGRAD
    FC1_B --> AUTOGRAD
    FC2_W --> AUTOGRAD
    FC2_B --> AUTOGRAD
    
    AUTOGRAD --> GRAD_TUPLE
    GRAD_TUPLE --> G1
    GRAD_TUPLE --> G2
    GRAD_TUPLE --> G3
    GRAD_TUPLE --> G4
    GRAD_TUPLE --> G5
    GRAD_TUPLE --> G6
    GRAD_TUPLE --> G7
    GRAD_TUPLE --> G8
```

**Diagram: Gradient Computation Structure for LeNet**

**Sources:** [main.py:62]()

---

### Gradient Detachment and Storage

At [main.py:64](), the computed gradients are detached from the computation graph and cloned for storage:

```python
original_dy_dx = list((_.detach().clone() for _ in dy_dx))
```

This line performs two critical operations:

1. **`.detach()`**: Removes the gradient tensors from the computation graph, preventing further backpropagation through them
2. **`.clone()`**: Creates independent copies of the gradient tensors to avoid mutations

The result `original_dy_dx` is a Python list of 8 gradient tensors (for LeNet's 8 parameter groups) that will serve as the fixed target in the optimization loop.

| Operation | Purpose | Effect |
|-----------|---------|--------|
| `.detach()` | Break computation graph | Gradient tensors no longer track operations |
| `.clone()` | Create independent copies | Changes to `dummy_dy_dx` won't affect `original_dy_dx` |
| `list(...)` | Convert to list | Easier indexing and iteration in optimization loop |

**Sources:** [main.py:64]()

---

## Why These Gradients Represent Leaked Information

The gradients stored in `original_dy_dx` represent a privacy vulnerability because they encode information about the input data `gt_data`. In a federated learning scenario, these gradients would be the only information shared with a central server, under the assumption that sharing derivatives preserves privacy.

However, this assumption is violated because:

1. **Uniqueness**: For a fixed model architecture and weights, different inputs produce different gradient patterns
2. **Invertibility**: The gradient space contains sufficient information to reconstruct the original input through optimization
3. **High Dimensionality**: The gradient tuple contains tens of thousands of values, providing many constraints for reconstruction

```mermaid
graph LR
    subgraph "Private Client Data"
        CLIENT_DATA["gt_data<br/>Private training image"]
    end
    
    subgraph "Shared Information"
        SHARED_GRAD["original_dy_dx<br/>Gradients shared with server"]
    end
    
    subgraph "Attacker Knowledge"
        MODEL_ARCH["Model architecture<br/>(LeNet structure)"]
        MODEL_WEIGHTS["Model weights<br/>(from net.parameters())"]
        OBSERVED_GRAD["Observed gradients<br/>(same as original_dy_dx)"]
    end
    
    subgraph "Attack Result"
        RECONSTRUCTED["Reconstructed data<br/>Pixel-wise accurate"]
    end
    
    CLIENT_DATA -->|"Forward + Backward"| SHARED_GRAD
    SHARED_GRAD -->|"Transmitted in federated learning"| OBSERVED_GRAD
    MODEL_ARCH --> RECONSTRUCTED
    MODEL_WEIGHTS --> RECONSTRUCTED
    OBSERVED_GRAD -->|"Gradient matching (4.1.3)"| RECONSTRUCTED
    
    RECONSTRUCTED -.->|"Approximates"| CLIENT_DATA
```

**Diagram: Privacy Leakage Through Gradient Sharing**

The attack exploits this by treating `original_dy_dx` as a target and optimizing dummy inputs to produce matching gradients. This is detailed in [The Optimization Loop](#4.1.3).

**Sources:** [main.py:59-64]()

---

## Gradient Structure and Dimensions

The `original_dy_dx` list contains one gradient tensor for each parameter in the LeNet model. For the default LeNet architecture used in this implementation, the structure is:

| Index | Parameter | Shape | Total Elements | Description |
|-------|-----------|-------|----------------|-------------|
| 0 | `conv1.weight` | `(12, 3, 5, 5)` | 900 | First convolutional layer weights |
| 1 | `conv1.bias` | `(12,)` | 12 | First convolutional layer biases |
| 2 | `conv2.weight` | `(12, 12, 5, 5)` | 3,600 | Second convolutional layer weights |
| 3 | `conv2.bias` | `(12,)` | 12 | Second convolutional layer biases |
| 4 | `fc1.weight` | `(192, 100)` | 19,200 | First fully connected layer weights |
| 5 | `fc1.bias` | `(192,)` | 192 | First fully connected layer biases |
| 6 | `fc2.weight` | `(100, 192)` | 19,200 | Second fully connected layer weights |
| 7 | `fc2.bias` | `(100,)` | 100 | Second fully connected layer biases |
| **Total** | | | **43,216** | **Total gradient elements** |

Each element in these gradient tensors represents $\frac{\partial y}{\partial \theta_i}$, the rate of change of the loss with respect to that specific parameter. The attack works by ensuring that dummy data produces the same 43,216 gradient values as the ground truth data.

**Sources:** [main.py:62-64](), [models/vision.py:7-36]()

---

## Mathematical Foundation

The ground truth gradient computation implements the following mathematical operation:

$$\text{original\_dy\_dx} = \nabla_\theta \mathcal{L}(f_\theta(\text{gt\_data}), \text{gt\_label})$$

Where:
- $f_\theta$ is the neural network (LeNet) with parameters $\theta$
- $\mathcal{L}$ is the cross-entropy loss function
- $\nabla_\theta$ denotes the gradient with respect to all parameters

This can be expanded as:

$$\text{original\_dy\_dx} = \left[\frac{\partial \mathcal{L}}{\partial \theta_1}, \frac{\partial \mathcal{L}}{\partial \theta_2}, ..., \frac{\partial \mathcal{L}}{\partial \theta_n}\right]$$

For $n = 43,216$ parameters in LeNet. The optimization loop (see [4.1.3](#4.1.3)) will attempt to find dummy inputs $x'$ such that:

$$\nabla_\theta \mathcal{L}(f_\theta(x'), y') \approx \nabla_\theta \mathcal{L}(f_\theta(\text{gt\_data}), \text{gt\_label})$$

When this gradient matching succeeds, $x' \approx \text{gt\_data}$ with high fidelity.

**Sources:** [main.py:59-64](), [utils.py:11-12]()

---

## Code Entity Summary

This table bridges the conceptual components to specific code entities:

| Concept | Code Entity | Location | Type |
|---------|-------------|----------|------|
| Ground truth image | `gt_data` | [main.py:36-43]() | `torch.Tensor` |
| Ground truth label | `gt_label` | [main.py:44-45]() | `torch.Tensor` |
| One-hot label | `gt_onehot_label` | [main.py:46]() | `torch.Tensor` |
| Neural network | `net` | [main.py:51]() | `LeNet` instance |
| Model predictions | `pred` | [main.py:60]() | `torch.Tensor` |
| Loss value | `y` | [main.py:61]() | `torch.Tensor` (scalar) |
| Loss function | `criterion` | [main.py:57]() | Function reference |
| Raw gradient tuple | `dy_dx` | [main.py:62]() | Tuple of tensors |
| Stored gradients | `original_dy_dx` | [main.py:64]() | List of tensors |
| Gradient computation | `torch.autograd.grad()` | [main.py:62]() | PyTorch function |
| Label encoder | `label_to_onehot()` | [utils.py:5-9]() | Function |
| Custom loss | `cross_entropy_for_onehot()` | [utils.py:11-12]() | Function |

**Sources:** [main.py:36-64](), [utils.py:5-12]()

---

## Usage in the Attack Pipeline

The ground truth gradients computed in this phase serve as the optimization target throughout the entire attack:

1. **Initialization**: Computed once at [main.py:59-64]()
2. **Storage**: Fixed in `original_dy_dx` via detach and clone
3. **Comparison**: Referenced in every optimization iteration at [main.py:86]()
4. **Target**: The optimization minimizes the distance to these gradients

The next phase, covered in [The Optimization Loop](#4.1.3), uses `original_dy_dx` as the constant target while optimizing `dummy_data` and `dummy_label` to produce matching gradients.

**Sources:** [main.py:59-64](), [main.py:76-96]()

---

