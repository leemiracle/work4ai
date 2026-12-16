<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · extra page Weight Initialization · fetched 2026-11-22 -->

# Weight Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [models/vision.py](models/vision.py)

</details>



This document describes the `weights_init` function and its role in initializing neural network parameters for the Deep Leakage from Gradients attack. This function provides consistent parameter initialization across the LeNet and ResNet model architectures.

For details on the model architectures that use this initialization, see [LeNet Architecture](#4.2.1) and [ResNet Architectures](#4.2.2). For information on how initialized models are used to compute ground truth gradients, see [Ground Truth Gradient Computation](#4.1.2).

## Function Overview

The `weights_init` function is defined in [models/vision.py:9-13]() and duplicated at [models/vision.py:52-56](). It implements a uniform initialization strategy for both weights and biases of PyTorch neural network modules.

**Function Signature:**
```python
def weights_init(m):
```

**Parameters:**
- `m`: A PyTorch module (layer) to be initialized

**Behavior:**
- Initializes weight tensors uniformly in the range `[-0.5, 0.5]`
- Initializes bias tensors uniformly in the range `[-0.5, 0.5]`
- Only affects modules that have `weight` or `bias` attributes

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56]()

## Implementation Details

### Core Logic

```mermaid
flowchart TD
    Start["weights_init(m) called"]
    CheckWeight{"hasattr(m, 'weight')"}
    InitWeight["m.weight.data.uniform_(-0.5, 0.5)"]
    CheckBias{"hasattr(m, 'bias')"}
    InitBias["m.bias.data.uniform_(-0.5, 0.5)"]
    End["Initialization complete"]
    
    Start --> CheckWeight
    CheckWeight -->|"True"| InitWeight
    CheckWeight -->|"False"| CheckBias
    InitWeight --> CheckBias
    CheckBias -->|"True"| InitBias
    CheckBias -->|"False"| End
    InitBias --> End
```

**Initialization Process Flow**

The function uses conditional attribute checking to safely initialize different layer types:

| Check | Purpose | Action |
|-------|---------|--------|
| `hasattr(m, "weight")` | Determine if module has learnable weights | Initialize `m.weight.data` uniformly |
| `hasattr(m, "bias")` | Determine if module has learnable biases | Initialize `m.bias.data` uniformly |

This approach ensures compatibility with various PyTorch layer types (Conv2d, Linear, BatchNorm2d, etc.) without requiring explicit type checking.

**Sources:** [models/vision.py:9-13]()

## Usage Pattern

### Application to Model Hierarchies

The `weights_init` function is designed to be applied recursively to all modules in a neural network using PyTorch's `apply()` method:

```mermaid
graph TB
    subgraph "Model Initialization Pattern"
        Model["net = LeNet()"]
        Apply["net.apply(weights_init)"]
        
        subgraph "Recursive Application"
            Conv1["Conv2d layers<br/>weights: uniform(-0.5, 0.5)<br/>bias: uniform(-0.5, 0.5)"]
            Linear["Linear layers<br/>weights: uniform(-0.5, 0.5)<br/>bias: uniform(-0.5, 0.5)"]
            BN["BatchNorm2d layers<br/>weight: uniform(-0.5, 0.5)<br/>bias: uniform(-0.5, 0.5)"]
        end
    end
    
    Model --> Apply
    Apply --> Conv1
    Apply --> Linear
    Apply --> BN
```

**Usage in Model Initialization**

**Sources:** [models/vision.py:9-13]()

### Supported Layer Types

The function works with any PyTorch module that has `weight` and/or `bias` attributes:

| Layer Type | Has Weight | Has Bias | Initialization Behavior |
|------------|------------|----------|-------------------------|
| `nn.Conv2d` | ✓ | ✓ (if `bias=True`) | Both initialized uniformly |
| `nn.Linear` | ✓ | ✓ (if `bias=True`) | Both initialized uniformly |
| `nn.BatchNorm2d` | ✓ | ✓ | Both initialized uniformly |
| `nn.Sequential` | ✗ | ✗ | No direct initialization (container) |
| `nn.Sigmoid` | ✗ | ✗ | No initialization needed (activation) |

**Sources:** [models/vision.py:9-56]()

## Initialization Strategy

### Uniform Distribution Range

The function uses a symmetric uniform distribution over `[-0.5, 0.5]`:

```mermaid
graph LR
    subgraph "Initialization Distribution"
        Range["-0.5 to +0.5"]
        Mean["Mean: 0.0"]
        Std["Std Dev: ~0.289"]
        
        Range --> Mean
        Range --> Std
    end
    
    subgraph "Applied To"
        Weights["Weight tensors<br/>m.weight.data"]
        Biases["Bias tensors<br/>m.bias.data"]
    end
    
    Range --> Weights
    Range --> Biases
```

**Uniform Distribution Characteristics**

### Mathematical Properties

For a uniform distribution U(-0.5, 0.5):

| Property | Value | Formula |
|----------|-------|---------|
| Lower bound | -0.5 | `a` |
| Upper bound | 0.5 | `b` |
| Mean (μ) | 0.0 | `(a + b) / 2` |
| Variance (σ²) | 0.0833 | `(b - a)² / 12` |
| Standard deviation (σ) | 0.289 | `√(σ²)` |

This range provides small initial values that:
- Avoid saturation in sigmoid activation functions (used in LeNet, BasicBlock, and Bottleneck)
- Maintain gradient flow during early training iterations
- Provide symmetric distribution around zero

**Sources:** [models/vision.py:11, 13]()

## Role in the Gradient Leakage Attack

### Consistent Starting Point

In the context of the gradient leakage attack, consistent weight initialization is critical:

```mermaid
sequenceDiagram
    participant Script as "main.py"
    participant Init as "weights_init"
    participant Model as "LeNet"
    participant Forward as "Forward Pass"
    participant Grad as "Gradient Computation"
    
    Script->>Model: "net = LeNet()"
    Script->>Init: "net.apply(weights_init)"
    Init->>Model: "Initialize all weights & biases"
    Note over Model: "All parameters in [-0.5, 0.5]"
    
    Script->>Forward: "Forward with gt_data"
    Forward->>Grad: "original_grad = grad(loss)"
    Note over Grad: "Ground truth gradients<br/>computed from initialized model"
    
    Script->>Forward: "Forward with dummy_data"
    Forward->>Grad: "dummy_grad = grad(loss)"
    Note over Grad: "Dummy gradients use<br/>SAME initialized weights"
```

**Weight Initialization in Attack Flow**

The attack requires:
1. **Deterministic initialization**: Same starting weights ensure reproducible gradients
2. **Known state**: Attacker must know the initial model state to replicate gradient computation
3. **Consistent comparisons**: Both ground truth and dummy data pass through identically initialized networks

**Sources:** [models/vision.py:9-13]()

### Comparison with Standard Initialization

The `weights_init` function differs from common PyTorch initialization schemes:

| Initialization Method | Range | Distribution | Typical Use Case |
|----------------------|-------|--------------|------------------|
| `weights_init` | `[-0.5, 0.5]` | Uniform | This attack demonstration |
| Xavier/Glorot uniform | `[-√(6/(fan_in+fan_out)), √(6/(fan_in+fan_out))]` | Uniform | Standard CNNs |
| Kaiming uniform | `[-√(6/fan_in), √(6/fan_in)]` | Uniform | Networks with ReLU |
| PyTorch default Conv2d | `[-√(1/k*k*c_in), √(1/k*k*c_in)]` | Uniform | General purpose |

The simpler uniform range used by `weights_init` is sufficient for the attack demonstration and ensures consistent behavior across different layer types.

**Sources:** [models/vision.py:9-13]()

## Integration with Model Architectures

### LeNet Initialization

The LeNet model uses `weights_init` for all its layers:

```mermaid
graph TD
    subgraph "LeNet Initialization"
        LeNetInit["LeNet().__init__()"]
        Conv2d_1["Conv2d(3, 12, 5)<br/>weight: (12,3,5,5)<br/>bias: (12,)"]
        Conv2d_2["Conv2d(12, 12, 5)<br/>weight: (12,12,5,5)<br/>bias: (12,)"]
        Conv2d_3["Conv2d(12, 12, 5)<br/>weight: (12,12,5,5)<br/>bias: (12,)"]
        Linear_1["Linear(768, 100)<br/>weight: (100,768)<br/>bias: (100,)"]
        Apply["net.apply(weights_init)"]
    end
    
    LeNetInit --> Conv2d_1
    LeNetInit --> Conv2d_2
    LeNetInit --> Conv2d_3
    LeNetInit --> Linear_1
    Apply --> Conv2d_1
    Apply --> Conv2d_2
    Apply --> Conv2d_3
    Apply --> Linear_1
```

**LeNet Parameter Initialization**

All convolutional and linear layer parameters are initialized to uniform `[-0.5, 0.5]`.

**Sources:** [models/vision.py:15-36]()

### ResNet Initialization

ResNet architectures (BasicBlock, Bottleneck, ResNet) also use `weights_init`:

```mermaid
graph TD
    subgraph "ResNet Initialization"
        ResNetInit["ResNet.__init__()"]
        Conv1["conv1: Conv2d(3,64,3)"]
        BN1["bn1: BatchNorm2d(64)"]
        Layers["layer1-4: Sequential[BasicBlock/Bottleneck]"]
        LinearOut["linear: Linear(512*expansion, num_classes)"]
        Apply["net.apply(weights_init)"]
    end
    
    ResNetInit --> Conv1
    ResNetInit --> BN1
    ResNetInit --> Layers
    ResNetInit --> LinearOut
    Apply --> Conv1
    Apply --> BN1
    Apply --> Layers
    Apply --> LinearOut
    
    subgraph "BasicBlock/Bottleneck"
        BlockConv["Conv2d layers<br/>BatchNorm2d layers"]
        BlockShortcut["Shortcut connections"]
    end
    
    Layers --> BlockConv
    Layers --> BlockShortcut
    Apply --> BlockConv
    Apply --> BlockShortcut
```

**ResNet Family Parameter Initialization**

BatchNorm layers' scale (weight) and shift (bias) parameters are also initialized uniformly, though in practice BatchNorm often uses different initialization schemes.

**Sources:** [models/vision.py:52-157]()

## Code Duplication Note

The `weights_init` function appears twice in the codebase:
- First definition: [models/vision.py:9-13]()
- Duplicate definition: [models/vision.py:52-56]()

Both definitions are identical. This duplication likely occurred during code organization, where the LeNet and ResNet implementations were developed or copied separately. In practice, only one definition is needed, as Python will use the second definition (at line 52) which overwrites the first.

**Sources:** [models/vision.py:9-13](), [models/vision.py:52-56]()

## Summary

The `weights_init` function provides a simple, consistent initialization strategy for the Deep Leakage from Gradients attack:

| Aspect | Details |
|--------|---------|
| **Location** | `models/vision.py`, lines 9-13 and 52-56 |
| **Purpose** | Initialize model parameters uniformly |
| **Range** | `[-0.5, 0.5]` for both weights and biases |
| **Application** | Used via `model.apply(weights_init)` |
| **Target Layers** | Conv2d, Linear, BatchNorm2d, and any layer with `weight`/`bias` attributes |
| **Importance** | Ensures consistent, reproducible gradients for the attack |

This initialization is a foundational component that enables the gradient matching algorithm to operate on a known model state, which is critical for the attack's success.

**Sources:** [models/vision.py:9-56]()

---

