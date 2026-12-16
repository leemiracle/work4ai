<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · page 3 Understanding the Attack · fetched 2026-11-22 -->

# Understanding the Attack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This document explains the theoretical foundation of the Deep Leakage from Gradients (DLG) attack, including the privacy vulnerability it exploits, the core gradient matching algorithm, and why the attack succeeds in reconstructing private training data. This page provides the conceptual overview of the attack mechanism. For implementation details, see [Implementation Architecture](#4). For detailed treatment of specific attack components, see [Threat Model and Assumptions](#3.1), [The Gradient Matching Algorithm](#3.2), and [Reconstruction Quality](#3.3).

---

## The Privacy Vulnerability in Gradient Sharing

Modern distributed learning systems, including federated learning and multi-node training, rely on sharing numerical gradients between training nodes and a central aggregation server. The conventional assumption is that sharing gradients preserves privacy because the raw training data remains local to each node. This research demonstrates that this assumption is fundamentally broken.

### The Broken Assumption

The attack exploits a critical vulnerability: **gradients contain sufficient information to reconstruct the original training data with high fidelity**. As stated in [README.md:14](), the leakage is:
- **Pixel-wise accurate** for images
- **Token-wise matching** for text data

This means an attacker with access to shared gradients can recover the exact training samples, not just approximate representations or statistical properties.

### Real-World Threat Context

```mermaid
graph TB
    subgraph "Distributed Learning System"
        Node1["Training Node 1<br/>(Private Dataset)"]
        Node2["Training Node 2<br/>(Private Dataset)"]
        Node3["Training Node 3<br/>(Private Dataset)"]
        Central["Central Server<br/>(Aggregates Gradients)"]
    end
    
    subgraph "Attacker Position"
        Attacker["Attacker with<br/>Gradient Access"]
        DLG["deep_leakage_from_gradients<br/>Algorithm"]
    end
    
    subgraph "Attack Result"
        Leaked["Reconstructed<br/>Private Data"]
    end
    
    Node1 -->|"shares ∇θ"| Central
    Node2 -->|"shares ∇θ"| Central
    Node3 -->|"shares ∇θ"| Central
    
    Central -.->|"intercepts or observes"| Attacker
    Attacker --> DLG
    DLG --> Leaked
    
    Node1 -.->|"data exposed via gradients"| Leaked
```

**Threat Context Diagram**: The attacker observes gradients shared in distributed learning systems and reconstructs the private training data.

The attacker requires only:
1. Access to the shared gradients (numerical tensors)
2. Knowledge of the model architecture
3. No access to the actual training data

**Sources**: [README.md:14](), [README.md:26]()

---

## The Core Insight: Gradient Matching

The fundamental insight of the DLG attack is stated in [README.md:26](): **"The core algorithm is to *match the gradients* between *dummy data* and *real data*"**.

### Conceptual Overview

The attack operates by solving an optimization problem in the input data space, guided by measurements in the gradient space:

```mermaid
graph LR
    subgraph "Input Space"
        Real["Real Data<br/>gt_data, gt_label<br/>(Unknown to Attacker)"]
        Dummy["Dummy Data<br/>dummy_data, dummy_label<br/>(Random Initialization)"]
    end
    
    subgraph "Model"
        Net["Neural Network<br/>LeNet<br/>(Known Architecture)"]
    end
    
    subgraph "Gradient Space"
        RealGrad["Original Gradients<br/>original_dy_dx<br/>(Observable by Attacker)"]
        DummyGrad["Dummy Gradients<br/>dummy_dy_dx<br/>(Computed Each Iteration)"]
    end
    
    subgraph "Optimization"
        GradDiff["Gradient Difference<br/>grad_diff = Σ(dummy_grad - original_grad)²"]
        Optimizer["LBFGS Optimizer<br/>Updates dummy_data & dummy_label"]
    end
    
    Real -->|"Forward pass"| Net
    Net -->|"Backprop"| RealGrad
    
    Dummy -->|"Forward pass"| Net
    Net -->|"Backprop"| DummyGrad
    
    RealGrad -->|"Compare"| GradDiff
    DummyGrad -->|"Compare"| GradDiff
    
    GradDiff -->|"Minimize"| Optimizer
    Optimizer -->|"Updates"| Dummy
    
    Dummy -.->|"Converges to"| Real
```

**Gradient Matching Algorithm Flow**: Dummy data is iteratively refined to produce gradients matching the original gradients.

**Sources**: [README.md:26](), [README.md:36-56]()

---

## Mathematical Foundation

The attack minimizes the L2 distance between two sets of gradients computed through the same neural network model.

### The Optimization Objective

Given:
- **Model**: A neural network `net` with parameters `θ`
- **Original gradients**: `∇θ L(θ; real_data, real_label)` (observable)
- **Dummy data**: `x_dummy` (to be optimized)
- **Dummy label**: `y_dummy` (to be optimized)

The objective is to minimize:

```
grad_diff = Σ ||∇θ L(θ; x_dummy, y_dummy) - ∇θ L(θ; real_data, real_label)||²
```

This is implemented in [main.py:85-87]():

```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

### Code-Level Algorithm Structure

The simplified algorithm from [README.md:36-56]() shows the complete attack:

| **Step** | **Code Entity** | **Purpose** |
|----------|----------------|-------------|
| 1. Compute original gradients | `dy_dx = torch.autograd.grad(y, net.parameters())` | Obtain the target gradients from real data |
| 2. Initialize dummy data | `dummy_data = torch.randn(...)` | Start with random noise |
| 3. Initialize dummy label | `dummy_label = torch.randn(...)` | Start with random label distribution |
| 4. Define closure function | `def closure(): ...` | Compute gradient difference and backpropagate |
| 5. Optimize | `optimizer.step(closure)` | Update dummy data/label to minimize grad_diff |
| 6. Iterate | `for iters in range(300)` | Repeat until convergence |

```mermaid
graph TD
    Start["Start Attack"]
    
    ComputeReal["Compute Original Gradients<br/>main.py:60-62<br/>pred = net(gt_data)<br/>dy_dx = torch.autograd.grad(y, net.parameters())"]
    
    InitDummy["Initialize Dummy Data & Label<br/>main.py:67-68<br/>dummy_data = torch.randn(...)<br/>dummy_label = torch.randn(...)"]
    
    SetupOpt["Setup LBFGS Optimizer<br/>main.py:72<br/>optimizer = torch.optim.LBFGS([dummy_data, dummy_label])"]
    
    LoopStart{"Iteration < 300?"}
    
    Closure["Closure Function<br/>main.py:77-90<br/>1. Forward pass with dummy_data<br/>2. Compute dummy gradients<br/>3. Calculate grad_diff<br/>4. Backpropagate"]
    
    OptStep["Optimizer Step<br/>main.py:92<br/>optimizer.step(closure)"]
    
    SaveHist["Save Intermediate Results<br/>main.py:93-96<br/>Every 10 iterations"]
    
    End["Return Reconstructed<br/>dummy_data, dummy_label"]
    
    Start --> ComputeReal
    ComputeReal --> InitDummy
    InitDummy --> SetupOpt
    SetupOpt --> LoopStart
    LoopStart -->|"Yes"| Closure
    Closure --> OptStep
    OptStep --> SaveHist
    SaveHist --> LoopStart
    LoopStart -->|"No"| End
```

**Implementation Flow with Code References**: Maps the attack algorithm to specific code locations.

**Sources**: [README.md:36-56](), [main.py:59-96]()

---

## Why Gradient Matching Works

The success of gradient matching relies on a fundamental property: **gradients encode a unique signature of the input data**.

### The Gradient Signature Principle

For a fixed model architecture and parameters `θ`:
- Different input data produce different gradients
- If two inputs produce identical gradients through the same model, they must be similar
- With sufficient optimization iterations, matching gradients implies matching inputs

### The Role of the Model Architecture

The model acts as a fixed transform that maps from input space to gradient space. In this implementation, [main.py:50-51]() uses `LeNet` as this transform:

```python
from models.vision import LeNet, weights_init
net = LeNet().to(device)
```

The model parameters are initialized consistently using [main.py:54-56]():

```python
torch.manual_seed(1234)
net.apply(weights_init)
```

This ensures the same mapping function is used for both real and dummy data.

### Information Flow Through Layers

```mermaid
graph TB
    subgraph "Input Layer"
        Input["Input Image<br/>3x32x32 pixels"]
    end
    
    subgraph "LeNet Layers"
        Conv1["Conv Layer 1<br/>Feature Extraction"]
        Conv2["Conv Layer 2<br/>Higher-Level Features"]
        FC["Fully Connected<br/>Classification"]
    end
    
    subgraph "Gradient Flow"
        LossGrad["Loss Gradient<br/>∂L/∂prediction"]
        FCGrad["FC Gradients<br/>∂L/∂W_fc"]
        Conv2Grad["Conv2 Gradients<br/>∂L/∂W_conv2"]
        Conv1Grad["Conv1 Gradients<br/>∂L/∂W_conv1"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> FC
    FC -->|"Backpropagation"| LossGrad
    LossGrad --> FCGrad
    FCGrad --> Conv2Grad
    Conv2Grad --> Conv1Grad
    
    Conv1Grad -.->|"Contains information about"| Input
```

**Gradient Backpropagation**: Each layer's gradients contain information about the input, accumulated through backpropagation.

The gradients at each layer retain information about the input data because they represent how the loss would change with respect to small perturbations of the layer parameters, which in turn depend on the input activations.

**Sources**: [main.py:50-56](), [models/vision.py:1-143]()

---

## The Optimization Strategy

The attack uses **LBFGS** (Limited-memory Broyden–Fletcher–Goldfarb–Shanno), a quasi-Newton optimization algorithm well-suited for this problem.

### Why LBFGS?

| **Property** | **Advantage for DLG Attack** |
|-------------|------------------------------|
| Second-order method | Better convergence than first-order methods like SGD |
| Memory efficient | Handles high-dimensional image data efficiently |
| No learning rate tuning | Automatically adapts step sizes |
| Works with closure functions | Supports multiple gradient evaluations per step |

### The Closure Function Pattern

The LBFGS optimizer in PyTorch requires a closure function that computes the loss and returns it. This is implemented in [main.py:77-90]():

```python
def closure():
    optimizer.zero_grad()
    dummy_pred = net(dummy_data) 
    dummy_onehot_label = F.softmax(dummy_label, dim=-1)
    dummy_loss = criterion(dummy_pred, dummy_onehot_label) 
    dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)
    
    grad_diff = 0
    for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
        grad_diff += ((gx - gy) ** 2).sum()
    grad_diff.backward()
    
    return grad_diff
```

The `create_graph=True` parameter is crucial: it allows computing gradients of gradients (second-order derivatives), enabling the optimizer to update `dummy_data` and `dummy_label` based on how they affect the gradient difference.

### Convergence Properties

The attack typically runs for 300 iterations as specified in [main.py:76]():

```python
for iters in range(300):
```

Intermediate results are saved every 10 iterations at [main.py:93-96]() to visualize the reconstruction progress:

```python
if iters % 10 == 0: 
    current_loss = closure()
    print(iters, "%.4f" % current_loss.item())
    history.append(tt(dummy_data[0].cpu()))
```

This allows observation of how the dummy data evolves from random noise to a close approximation of the original image.

**Sources**: [main.py:72](), [main.py:76-96]()

---

## Summary

The Deep Leakage from Gradients attack exploits a fundamental vulnerability in gradient-based distributed learning:

1. **Vulnerability**: Shared gradients contain sufficient information to reconstruct training data
2. **Core Mechanism**: Iteratively optimize dummy data to produce matching gradients
3. **Mathematical Foundation**: Minimize L2 distance in gradient space
4. **Why It Works**: Gradients encode unique signatures of input data
5. **Optimization**: LBFGS efficiently solves the high-dimensional optimization problem

The attack requires only access to gradients and knowledge of the model architecture, making it a practical threat in real-world federated learning deployments. For detailed analysis of the threat model, see [Threat Model and Assumptions](#3.1). For algorithm implementation details, see [The Gradient Matching Algorithm](#3.2). For reconstruction quality analysis, see [Reconstruction Quality](#3.3).

**Sources**: [README.md:14](), [README.md:26](), [README.md:36-56](), [main.py:59-96]()

---

