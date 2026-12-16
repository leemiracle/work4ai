<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · page 5 API Reference · fetched 2026-11-22 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [models/vision.py](models/vision.py)
- [utils.py](utils.py)

</details>



This page provides comprehensive technical documentation for all public functions, classes, and their parameters in the Deep Leakage from Gradients codebase. The API is organized into three main categories: core algorithm functions, neural network model classes, and utility functions for data processing.

For implementation details and usage examples, see [Implementation Architecture](#4). For understanding the theoretical foundation, see [Understanding the Attack](#3).

---

## Overview of API Structure

The codebase provides three primary API surfaces:

| Module | Primary Components | Purpose |
|--------|-------------------|---------|
| `main.py` | Gradient matching implementation | Orchestrates the attack algorithm |
| `models/vision.py` | `LeNet`, `ResNet`, `BasicBlock`, `Bottleneck`, `weights_init` | Neural network architectures |
| `utils.py` | `label_to_onehot`, `cross_entropy_for_onehot` | Data transformation and loss computation |

```mermaid
graph TB
    subgraph "main.py API Surface"
        MAIN["main.py"]
        GRAD["Gradient Computation<br/>Lines 59-64"]
        OPT["Optimization Loop<br/>Lines 76-96"]
    end
    
    subgraph "models/vision.py API Surface"
        LENET["LeNet Class<br/>Lines 15-36"]
        RESNET["ResNet Class<br/>Lines 111-141"]
        BASIC["BasicBlock Class<br/>Lines 58-80"]
        BOTTLE["Bottleneck Class<br/>Lines 83-108"]
        WINIT["weights_init Function<br/>Lines 9-13"]
        FACTORY["Factory Functions<br/>Lines 144-157"]
    end
    
    subgraph "utils.py API Surface"
        L2O["label_to_onehot<br/>Lines 5-9"]
        CE["cross_entropy_for_onehot<br/>Lines 11-12"]
    end
    
    MAIN --> LENET
    MAIN --> L2O
    MAIN --> CE
    GRAD --> LENET
    OPT --> LENET
    OPT --> CE
    
    LENET --> WINIT
    RESNET --> BASIC
    RESNET --> BOTTLE
    RESNET --> WINIT
    
    FACTORY --> RESNET
```

**Diagram: API Module Relationships and Code Locations**

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

---

## Core Algorithm Functions

The gradient matching algorithm is implemented inline in [main.py:59-96](). While the README shows a conceptual `deep_leakage_from_gradients` function, the actual implementation is procedural rather than encapsulated in a standalone function.

### Gradient Matching Implementation

The core algorithm consists of two phases executed in [main.py]():

```mermaid
graph LR
    subgraph "Phase 1: Ground Truth Gradient Computation"
        GT_DATA["gt_data<br/>torch.Tensor"]
        GT_LABEL["gt_onehot_label<br/>torch.Tensor"]
        FORWARD1["net forward<br/>Line 60"]
        LOSS1["criterion<br/>Line 61"]
        GRAD1["torch.autograd.grad<br/>Line 62"]
        ORIGINAL["original_dy_dx<br/>List[torch.Tensor]<br/>Line 64"]
    end
    
    subgraph "Phase 2: Dummy Data Optimization"
        DUMMY_DATA["dummy_data<br/>torch.Tensor<br/>Line 67"]
        DUMMY_LABEL["dummy_label<br/>torch.Tensor<br/>Line 68"]
        OPTIMIZER["torch.optim.LBFGS<br/>Line 72"]
        CLOSURE["closure function<br/>Lines 77-90"]
        STEP["optimizer.step<br/>Line 92"]
    end
    
    GT_DATA --> FORWARD1
    GT_LABEL --> FORWARD1
    FORWARD1 --> LOSS1
    LOSS1 --> GRAD1
    GRAD1 --> ORIGINAL
    
    DUMMY_DATA --> CLOSURE
    DUMMY_LABEL --> CLOSURE
    ORIGINAL --> CLOSURE
    CLOSURE --> STEP
    STEP --> OPTIMIZER
    OPTIMIZER --> DUMMY_DATA
    OPTIMIZER --> DUMMY_LABEL
```

**Diagram: Gradient Matching Algorithm Data Flow with Code References**

#### Ground Truth Gradient Computation

**Location:** [main.py:59-64]()

**Description:** Computes the gradients of the loss with respect to model parameters using the real training data. These gradients represent the "leaked" information that would be shared in distributed learning.

**Key Variables:**

| Variable | Type | Description | Line |
|----------|------|-------------|------|
| `gt_data` | `torch.Tensor` | Ground truth input data, shape `(1, C, H, W)` | 43 |
| `gt_onehot_label` | `torch.Tensor` | One-hot encoded ground truth label, shape `(1, num_classes)` | 46 |
| `pred` | `torch.Tensor` | Model predictions | 60 |
| `y` | `torch.Tensor` | Scalar loss value | 61 |
| `dy_dx` | `Tuple[torch.Tensor, ...]` | Raw gradient tuple from autograd | 62 |
| `original_dy_dx` | `List[torch.Tensor]` | Detached and cloned gradients, the attack target | 64 |

**Implementation Pattern:**
```python
# From main.py:59-64
pred = net(gt_data)
y = criterion(pred, gt_onehot_label)
dy_dx = torch.autograd.grad(y, net.parameters())
original_dy_dx = list((_.detach().clone() for _ in dy_dx))
```

#### Dummy Data Initialization

**Location:** [main.py:67-68]()

**Description:** Initializes dummy data and dummy labels with random noise. These are the optimization variables that will be refined to match the ground truth.

**Key Variables:**

| Variable | Type | Description | Line |
|----------|------|-------------|------|
| `dummy_data` | `torch.Tensor` | Random noise with `requires_grad=True`, same shape as `gt_data` | 67 |
| `dummy_label` | `torch.Tensor` | Random noise with `requires_grad=True`, same shape as `gt_onehot_label` | 68 |

#### Optimization Loop and Closure Function

**Location:** [main.py:72-96]()

**Description:** Iteratively optimizes `dummy_data` and `dummy_label` to minimize the gradient difference using LBFGS optimizer. The closure function computes the gradient difference and is called repeatedly by the optimizer.

**Optimizer Configuration:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| Optimizer Type | `torch.optim.LBFGS` | Second-order optimizer for smooth optimization |
| Optimized Variables | `[dummy_data, dummy_label]` | Both data and label are optimized jointly |
| Iterations | 300 | Total number of optimization steps |

**Closure Function Signature:**
```python
def closure() -> torch.Tensor:
    """
    Computes gradient difference between dummy and original gradients.
    
    Returns:
        torch.Tensor: Scalar gradient difference loss
    """
```

**Closure Function Components:**

| Step | Line | Operation | Description |
|------|------|-----------|-------------|
| Zero gradients | 78 | `optimizer.zero_grad()` | Clear accumulated gradients |
| Forward pass | 80 | `net(dummy_data)` | Compute predictions from dummy data |
| Softmax label | 81 | `F.softmax(dummy_label, dim=-1)` | Convert dummy label logits to probabilities |
| Compute loss | 82 | `criterion(dummy_pred, dummy_onehot_label)` | Calculate cross-entropy loss |
| Compute gradients | 83 | `torch.autograd.grad(..., create_graph=True)` | Compute gradients with computational graph |
| Calculate difference | 85-87 | Sum of squared differences | Compute L2 distance between gradient sets |
| Backward pass | 88 | `grad_diff.backward()` | Compute gradients of the gradient difference |
| Return | 90 | `return grad_diff` | Return scalar loss for optimizer |

**Gradient Difference Calculation:**
```python
# From main.py:85-87
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

This computes: $\sum_{i} \|\text{dummy\_grad}_i - \text{original\_grad}_i\|^2$

**Sources:** [main.py:59-96](), [README.md:36-57]()

---

## Model Classes and Functions

The `models/vision.py` module provides neural network architectures used for demonstrating the gradient leakage attack. The primary model is LeNet, with ResNet variants also available for experimentation.

### LeNet Class

**Location:** [models/vision.py:15-36]()

**Description:** A lightweight convolutional neural network with three convolutional layers and one fully connected layer. This is the primary model used in the gradient leakage demonstrations.

```mermaid
graph TB
    subgraph "LeNet Architecture"
        INPUT["Input<br/>3x32x32<br/>RGB Image"]
        CONV1["Conv2d<br/>in=3 out=12<br/>kernel=5 stride=2<br/>Line 20"]
        ACT1["Sigmoid<br/>Line 18"]
        CONV2["Conv2d<br/>in=12 out=12<br/>kernel=5 stride=2<br/>Line 22"]
        ACT2["Sigmoid<br/>Line 18"]
        CONV3["Conv2d<br/>in=12 out=12<br/>kernel=5 stride=1<br/>Line 24"]
        ACT3["Sigmoid<br/>Line 18"]
        FLATTEN["Flatten<br/>Line 33"]
        FC["Linear<br/>768 to 100<br/>Line 28"]
        OUTPUT["Output<br/>100 classes"]
    end
    
    INPUT --> CONV1
    CONV1 --> ACT1
    ACT1 --> CONV2
    CONV2 --> ACT2
    ACT2 --> CONV3
    CONV3 --> ACT3
    ACT3 --> FLATTEN
    FLATTEN --> FC
    FC --> OUTPUT
```

**Diagram: LeNet Architecture with Code References**

#### Constructor

**Signature:**
```python
def __init__(self):
    """Initialize LeNet with 3 convolutional layers and 1 fully connected layer."""
```

**Architecture Components:**

| Layer | Type | Parameters | Output Shape | Line |
|-------|------|------------|--------------|------|
| `body[0]` | `nn.Conv2d` | `in_channels=3, out_channels=12, kernel_size=5, padding=2, stride=2` | `(B, 12, 16, 16)` | 20 |
| `body[1]` | `nn.Sigmoid` | - | `(B, 12, 16, 16)` | 21 |
| `body[2]` | `nn.Conv2d` | `in_channels=12, out_channels=12, kernel_size=5, padding=2, stride=2` | `(B, 12, 8, 8)` | 22 |
| `body[3]` | `nn.Sigmoid` | - | `(B, 12, 8, 8)` | 23 |
| `body[4]` | `nn.Conv2d` | `in_channels=12, out_channels=12, kernel_size=5, padding=2, stride=1` | `(B, 12, 8, 8)` | 24 |
| `body[5]` | `nn.Sigmoid` | - | `(B, 12, 8, 8)` | 25 |
| `fc[0]` | `nn.Linear` | `in_features=768, out_features=100` | `(B, 100)` | 28 |

#### Forward Method

**Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass through LeNet.
    
    Args:
        x: Input tensor of shape (batch_size, 3, height, width)
        
    Returns:
        torch.Tensor: Logits of shape (batch_size, 100)
    """
```

**Location:** [models/vision.py:31-36]()

**Sources:** [models/vision.py:15-36]()

### ResNet Architecture Components

**Location:** [models/vision.py:111-159]()

**Description:** Residual network family supporting ResNet18, ResNet34, ResNet50, ResNet101, and ResNet152 variants.

#### BasicBlock Class

**Location:** [models/vision.py:58-80]()

**Description:** Residual block with two 3×3 convolutional layers, used in ResNet18 and ResNet34.

**Attributes:**

| Attribute | Type | Description | Line |
|-----------|------|-------------|------|
| `expansion` | `int` | Channel expansion factor (always 1 for BasicBlock) | 59 |
| `conv1` | `nn.Conv2d` | First 3×3 convolution | 63 |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 | 64 |
| `conv2` | `nn.Conv2d` | Second 3×3 convolution | 65 |
| `bn2` | `nn.BatchNorm2d` | Batch normalization after conv2 | 66 |
| `shortcut` | `nn.Sequential` | Identity or projection shortcut | 68-73 |

**Constructor Signature:**
```python
def __init__(self, in_planes: int, planes: int, stride: int = 1):
    """
    Initialize BasicBlock.
    
    Args:
        in_planes: Number of input channels
        planes: Number of output channels for the block
        stride: Stride for first convolution (1 or 2)
    """
```

**Forward Method Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass with residual connection.
    
    Args:
        x: Input tensor of shape (batch_size, in_planes, H, W)
        
    Returns:
        torch.Tensor: Output of shape (batch_size, planes, H/stride, W/stride)
    """
```

**Sources:** [models/vision.py:58-80]()

#### Bottleneck Class

**Location:** [models/vision.py:83-108]()

**Description:** Residual block with three convolutional layers (1×1, 3×3, 1×1), used in ResNet50, ResNet101, and ResNet152.

**Attributes:**

| Attribute | Type | Description | Line |
|-----------|------|-------------|------|
| `expansion` | `int` | Channel expansion factor (always 4 for Bottleneck) | 84 |
| `conv1` | `nn.Conv2d` | 1×1 convolution for dimension reduction | 88 |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 | 89 |
| `conv2` | `nn.Conv2d` | 3×3 convolution | 90 |
| `bn2` | `nn.BatchNorm2d` | Batch normalization after conv2 | 91 |
| `conv3` | `nn.Conv2d` | 1×1 convolution for dimension expansion | 92 |
| `bn3` | `nn.BatchNorm2d` | Batch normalization after conv3 | 93 |
| `shortcut` | `nn.Sequential` | Identity or projection shortcut | 95-100 |

**Constructor Signature:**
```python
def __init__(self, in_planes: int, planes: int, stride: int = 1):
    """
    Initialize Bottleneck block.
    
    Args:
        in_planes: Number of input channels
        planes: Number of intermediate channels
        stride: Stride for middle convolution (1 or 2)
    """
```

**Forward Method Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass with residual connection.
    
    Args:
        x: Input tensor of shape (batch_size, in_planes, H, W)
        
    Returns:
        torch.Tensor: Output of shape (batch_size, planes*expansion, H/stride, W/stride)
    """
```

**Sources:** [models/vision.py:83-108]()

#### ResNet Class

**Location:** [models/vision.py:111-141]()

**Description:** Base ResNet class that constructs networks using BasicBlock or Bottleneck components.

**Constructor Signature:**
```python
def __init__(self, block: Type[Union[BasicBlock, Bottleneck]], 
             num_blocks: List[int], 
             num_classes: int = 10):
    """
    Initialize ResNet.
    
    Args:
        block: Block type (BasicBlock or Bottleneck)
        num_blocks: List of 4 integers specifying blocks per layer
        num_classes: Number of output classes
    """
```

**Architecture Parameters:**

| Attribute | Type | Description | Line |
|-----------|------|-------------|------|
| `in_planes` | `int` | Current number of channels, starts at 64 | 114 |
| `conv1` | `nn.Conv2d` | Initial 3×3 convolution | 116 |
| `bn1` | `nn.BatchNorm2d` | Batch normalization after conv1 | 117 |
| `layer1` | `nn.Sequential` | First residual layer (64 channels) | 118 |
| `layer2` | `nn.Sequential` | Second residual layer (128 channels) | 119 |
| `layer3` | `nn.Sequential` | Third residual layer (256 channels) | 120 |
| `layer4` | `nn.Sequential` | Fourth residual layer (512 channels) | 121 |
| `linear` | `nn.Linear` | Classification head | 122 |

**Forward Method Signature:**
```python
def forward(self, x: torch.Tensor) -> torch.Tensor:
    """
    Forward pass through ResNet.
    
    Args:
        x: Input tensor of shape (batch_size, 3, H, W)
        
    Returns:
        torch.Tensor: Logits of shape (batch_size, num_classes)
    """
```

**Sources:** [models/vision.py:111-141]()

#### ResNet Factory Functions

**Location:** [models/vision.py:144-157]()

**Description:** Convenience functions for instantiating standard ResNet architectures.

| Function | Block Type | Architecture | Line | Returns |
|----------|-----------|--------------|------|---------|
| `ResNet18()` | `BasicBlock` | `[2, 2, 2, 2]` | 144-145 | ResNet with 18 layers |
| `ResNet34()` | `BasicBlock` | `[3, 4, 6, 3]` | 147-148 | ResNet with 34 layers |
| `ResNet50()` | `Bottleneck` | `[3, 4, 6, 3]` | 150-151 | ResNet with 50 layers |
| `ResNet101()` | `Bottleneck` | `[3, 4, 23, 3]` | 153-154 | ResNet with 101 layers |
| `ResNet152()` | `Bottleneck` | `[3, 8, 36, 3]` | 156-157 | ResNet with 152 layers |

**Example Signature:**
```python
def ResNet18() -> ResNet:
    """
    Construct ResNet-18 model.
    
    Returns:
        ResNet: ResNet-18 with BasicBlock architecture
    """
    return ResNet(BasicBlock, [2,2,2,2])
```

**Sources:** [models/vision.py:144-157]()

### weights_init Function

**Location:** [models/vision.py:9-13]() (duplicated at lines 52-56)

**Description:** Initialization function for model parameters, applying uniform distribution to weights and biases.

**Signature:**
```python
def weights_init(m: nn.Module) -> None:
    """
    Initialize module parameters with uniform distribution.
    
    Args:
        m: PyTorch module (typically a layer)
        
    Side Effects:
        Modifies m.weight.data and m.bias.data in-place if they exist
    """
```

**Initialization Strategy:**

| Parameter Type | Distribution | Range | Line |
|----------------|--------------|-------|------|
| `weight` | Uniform | `[-0.5, 0.5]` | 10-11 |
| `bias` | Uniform | `[-0.5, 0.5]` | 12-13 |

**Usage Pattern:**
```python
# From main.py:56
net.apply(weights_init)
```

The `apply` method recursively applies `weights_init` to every module in the network.

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56](), [main.py:56]()

---

## Utility Functions Reference

The `utils.py` module provides data transformation and loss computation utilities required for the gradient leakage attack.

```mermaid
graph LR
    subgraph "utils.py API"
        INPUT_LABEL["Integer Labels<br/>torch.Tensor<br/>shape: N"]
        L2O_FUNC["label_to_onehot<br/>Function<br/>Lines 5-9"]
        ONEHOT["One-Hot Vectors<br/>torch.Tensor<br/>shape: N x C"]
        
        PRED["Model Predictions<br/>torch.Tensor<br/>shape: N x C"]
        TARGET["One-Hot Target<br/>torch.Tensor<br/>shape: N x C"]
        CE_FUNC["cross_entropy_for_onehot<br/>Function<br/>Lines 11-12"]
        LOSS["Scalar Loss<br/>torch.Tensor<br/>shape: scalar"]
    end
    
    INPUT_LABEL --> L2O_FUNC
    L2O_FUNC --> ONEHOT
    
    PRED --> CE_FUNC
    TARGET --> CE_FUNC
    CE_FUNC --> LOSS
```

**Diagram: Utility Function Data Flow with Code Locations**

### label_to_onehot Function

**Location:** [utils.py:5-9]()

**Description:** Converts integer class labels to one-hot encoded vectors for use with the custom cross-entropy loss function.

**Signature:**
```python
def label_to_onehot(target: torch.Tensor, num_classes: int = 100) -> torch.Tensor:
    """
    Convert integer labels to one-hot encoding.
    
    Args:
        target: Integer tensor of shape (batch_size,) with values in [0, num_classes)
        num_classes: Total number of classes (default: 100 for CIFAR-100)
        
    Returns:
        torch.Tensor: One-hot encoded tensor of shape (batch_size, num_classes)
                     Each row is a binary vector with a single 1 at the class index
    """
```

**Parameters:**

| Parameter | Type | Default | Description | Constraints |
|-----------|------|---------|-------------|-------------|
| `target` | `torch.Tensor` | Required | Integer labels | Shape: `(N,)`, values in `[0, num_classes)` |
| `num_classes` | `int` | `100` | Number of classes | Positive integer |

**Returns:**

| Type | Shape | Description |
|------|-------|-------------|
| `torch.Tensor` | `(N, num_classes)` | One-hot encoded matrix, each row sums to 1.0 |

**Implementation Details:**

1. **Line 6:** Unsqueeze to shape `(N, 1)` for scatter operation
2. **Line 7:** Create zero tensor on same device as input
3. **Line 8:** Use `scatter_` to place 1s at correct indices
4. **Line 9:** Return one-hot tensor

**Usage Example:**
```python
# From main.py:46
gt_onehot_label = label_to_onehot(gt_label)
# Input: tensor([25]) -> Output: tensor([[0., 0., ..., 1., ..., 0.]])
```

**Sources:** [utils.py:5-9](), [main.py:46]()

### cross_entropy_for_onehot Function

**Location:** [utils.py:11-12]()

**Description:** Computes cross-entropy loss for one-hot encoded targets, compatible with soft labels and the gradient matching optimization.

**Signature:**
```python
def cross_entropy_for_onehot(pred: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    """
    Compute cross-entropy loss for one-hot encoded targets.
    
    Args:
        pred: Model predictions (logits) of shape (batch_size, num_classes)
        target: One-hot encoded targets of shape (batch_size, num_classes)
                Can be soft (probabilities) or hard (0/1 values)
        
    Returns:
        torch.Tensor: Scalar loss value
    """
```

**Parameters:**

| Parameter | Type | Description | Shape |
|-----------|------|-------------|-------|
| `pred` | `torch.Tensor` | Model logits (unnormalized scores) | `(N, C)` |
| `target` | `torch.Tensor` | One-hot or soft target probabilities | `(N, C)` |

**Returns:**

| Type | Shape | Description |
|------|-------|-------------|
| `torch.Tensor` | `()` (scalar) | Mean cross-entropy loss across batch |

**Mathematical Formula:**

$$\text{loss} = -\frac{1}{N}\sum_{i=1}^{N}\sum_{j=1}^{C} \text{target}_{ij} \cdot \log(\text{softmax}(\text{pred}_{ij}))$$

Where:
- $N$ is the batch size
- $C$ is the number of classes
- `softmax` is applied to predictions along the class dimension

**Implementation:**
```python
# From utils.py:12
return torch.mean(torch.sum(- target * F.log_softmax(pred, dim=-1), 1))
```

**Key Differences from Standard Cross-Entropy:**

| Aspect | `cross_entropy_for_onehot` | `torch.nn.CrossEntropyLoss` |
|--------|---------------------------|----------------------------|
| Target Format | One-hot encoded vectors | Integer class indices |
| Soft Labels | Supported | Not supported (standard version) |
| Gradient Behavior | Compatible with optimizing target as variable | Target not differentiable |

**Usage in Attack:**

This function is critical for the gradient leakage attack because:
1. It accepts one-hot targets that can be optimized as variables
2. It supports soft targets (via `F.softmax(dummy_label)` in [main.py:81]())
3. It allows gradients to flow through both predictions and targets

**Usage Examples:**
```python
# From main.py:57, 61
criterion = cross_entropy_for_onehot
y = criterion(pred, gt_onehot_label)

# From main.py:82
dummy_onehot_label = F.softmax(dummy_label, dim=-1)
dummy_loss = criterion(dummy_pred, dummy_onehot_label)
```

**Sources:** [utils.py:11-12](), [main.py:57](), [main.py:61](), [main.py:82]()

---

## Complete API Reference Summary

The following table provides a quick reference for locating API components:

| Component | Type | Module | Lines | Primary Use |
|-----------|------|--------|-------|-------------|
| Ground truth gradient computation | Code block | `main.py` | 59-64 | Generate target gradients |
| Dummy data initialization | Code block | `main.py` | 67-68 | Initialize optimization variables |
| Optimization loop | Code block | `main.py` | 76-96 | Execute gradient matching |
| `LeNet` | Class | `models/vision.py` | 15-36 | Primary attack model |
| `ResNet` | Class | `models/vision.py` | 111-141 | Alternative architecture |
| `BasicBlock` | Class | `models/vision.py` | 58-80 | ResNet building block |
| `Bottleneck` | Class | `models/vision.py` | 83-108 | ResNet building block |
| `ResNet18()` | Function | `models/vision.py` | 144-145 | Factory for ResNet-18 |
| `ResNet34()` | Function | `models/vision.py` | 147-148 | Factory for ResNet-34 |
| `ResNet50()` | Function | `models/vision.py` | 150-151 | Factory for ResNet-50 |
| `ResNet101()` | Function | `models/vision.py` | 153-154 | Factory for ResNet-101 |
| `ResNet152()` | Function | `models/vision.py` | 156-157 | Factory for ResNet-152 |
| `weights_init()` | Function | `models/vision.py` | 9-13, 52-56 | Parameter initialization |
| `label_to_onehot()` | Function | `utils.py` | 5-9 | Label encoding |
| `cross_entropy_for_onehot()` | Function | `utils.py` | 11-12 | Loss computation |

**Sources:** [main.py:1-106](), [models/vision.py:1-159](), [utils.py:1-13]()

---

