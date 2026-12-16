<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · extra page The Optimization Loop · fetched 2026-11-22 -->

# The Optimization Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This document provides a detailed analysis of the optimization loop that forms the core of the Deep Leakage from Gradients attack implementation. The optimization loop iteratively refines dummy data and dummy labels to produce gradients that match the original gradients computed from real data. This is the central mechanism by which private training data is reconstructed from shared gradients.

This page focuses specifically on the optimization loop implementation in [main.py:72-96](). For information about how the original gradients are computed, see [Ground Truth Gradient Computation](#4.1.2). For information about how dummy data is initialized, see [Data Loading and Preprocessing](#4.1.1). For the theoretical foundation of why gradient matching works, see [The Gradient Matching Algorithm](#3.2).

**Sources:** [main.py:72-96]()

---

## Overview

The optimization loop implements the gradient matching algorithm by iteratively updating `dummy_data` and `dummy_label` to minimize the difference between their gradients and the original gradients. The loop runs for 300 iterations using the LBFGS optimizer, with progress logged every 10 iterations.

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `optimizer` | [main.py:72]() | LBFGS optimizer that updates `dummy_data` and `dummy_label` |
| `closure` function | [main.py:77-90]() | Computes gradient difference and returns loss for LBFGS |
| Optimization loop | [main.py:76-96]() | 300-iteration loop that drives convergence |
| `history` list | [main.py:75,96]() | Stores intermediate reconstructions for visualization |

**Sources:** [main.py:72-96]()

---

## Optimization Loop Architecture

The following diagram shows how the optimization loop components interact to achieve gradient matching:

```mermaid
graph TB
    subgraph "Initialization (Before Loop)"
        DUMMY["dummy_data, dummy_label<br/>(random noise, requires_grad=True)"]
        OPT["LBFGS Optimizer<br/>torch.optim.LBFGS"]
        ORIG["original_dy_dx<br/>(fixed target gradients)"]
    end
    
    subgraph "Iteration Loop (300 times)"
        CLOSURE["closure() function"]
        FORWARD["Forward pass:<br/>dummy_pred = net(dummy_data)"]
        LOSS["Compute dummy_loss:<br/>criterion(dummy_pred, softmax(dummy_label))"]
        GRAD["Compute dummy_dy_dx:<br/>autograd.grad(dummy_loss, net.parameters())"]
        DIFF["Calculate grad_diff:<br/>sum((dummy_dy_dx - original_dy_dx)²)"]
        BACK["Backpropagate:<br/>grad_diff.backward()"]
        STEP["optimizer.step(closure)"]
        LOG["Log and save to history<br/>(every 10 iterations)"]
    end
    
    DUMMY --> OPT
    OPT --> STEP
    ORIG --> DIFF
    
    STEP --> CLOSURE
    CLOSURE --> FORWARD
    FORWARD --> LOSS
    LOSS --> GRAD
    GRAD --> DIFF
    DIFF --> BACK
    BACK --> CLOSURE
    
    STEP -.->|"updates"| DUMMY
    STEP --> LOG
    LOG -.->|"next iteration"| STEP
```

**Diagram: Optimization Loop Data Flow**

This diagram illustrates the cyclical nature of the optimization: the `closure` function computes the gradient difference, LBFGS uses this to update the dummy data, and the process repeats until convergence.

**Sources:** [main.py:72-96]()

---

## LBFGS Optimizer Initialization

The optimization uses the Limited-memory BFGS (LBFGS) algorithm, a quasi-Newton method well-suited for problems with expensive function evaluations.

```python
optimizer = torch.optim.LBFGS([dummy_data, dummy_label])
```

### Why LBFGS?

| Characteristic | Relevance to DLG Attack |
|----------------|-------------------------|
| Second-order method | Achieves faster convergence than SGD for gradient matching |
| Requires closure function | Allows multiple function evaluations per step |
| Memory efficient | L-BFGS variant suitable for high-dimensional image data |
| No learning rate tuning | Automatically adapts step size |

The optimizer takes `dummy_data` and `dummy_label` as parameters to optimize. Both tensors have `requires_grad=True` set during initialization [main.py:67-68](), enabling PyTorch to compute gradients with respect to the input data itself rather than model parameters.

**Sources:** [main.py:72](), [README.md:39]()

---

## The 300-Iteration Loop

The main optimization loop runs for exactly 300 iterations:

```python
history = []
for iters in range(300):
    def closure():
        # ... closure implementation ...
    
    optimizer.step(closure)
    if iters % 10 == 0: 
        current_loss = closure()
        print(iters, "%.4f" % current_loss.item())
        history.append(tt(dummy_data[0].cpu()))
```

### Loop Structure

```mermaid
graph LR
    START["iters = 0"] --> CHECK{"iters < 300?"}
    CHECK -->|Yes| CLOSURE["Define closure()"]
    CLOSURE --> STEP["optimizer.step(closure)"]
    STEP --> LOG_CHECK{"iters % 10 == 0?"}
    LOG_CHECK -->|Yes| LOG["Print loss<br/>Save to history"]
    LOG_CHECK -->|No| INC["iters += 1"]
    LOG --> INC
    INC --> CHECK
    CHECK -->|No| END["Return reconstructed data"]
```

**Diagram: Iteration Loop Control Flow**

The loop structure is straightforward: each iteration calls `optimizer.step(closure)`, which internally may call `closure` multiple times (typical for LBFGS). Every 10 iterations, the current loss is logged and the intermediate reconstruction is saved to `history`.

**Sources:** [main.py:75-96]()

---

## The Closure Function

The closure function is the heart of the optimization loop. LBFGS requires a closure that re-evaluates the model and returns the loss, as the optimizer may call it multiple times per step during line search.

### Closure Function Implementation

```mermaid
graph TB
    CLOSURE_START["closure() called"]
    
    ZERO["optimizer.zero_grad()"]
    
    FWD["dummy_pred = net(dummy_data)"]
    SOFT["dummy_onehot_label = F.softmax(dummy_label, dim=-1)"]
    LOSS["dummy_loss = criterion(dummy_pred, dummy_onehot_label)"]
    
    GRAD["dummy_dy_dx = torch.autograd.grad(<br/>dummy_loss, net.parameters(),<br/>create_graph=True)"]
    
    DIFF_INIT["grad_diff = 0"]
    LOOP["for gx, gy in zip(dummy_dy_dx, original_dy_dx):<br/>grad_diff += ((gx - gy) ** 2).sum()"]
    
    BACK["grad_diff.backward()"]
    RET["return grad_diff"]
    
    CLOSURE_START --> ZERO
    ZERO --> FWD
    FWD --> SOFT
    SOFT --> LOSS
    LOSS --> GRAD
    GRAD --> DIFF_INIT
    DIFF_INIT --> LOOP
    LOOP --> BACK
    BACK --> RET
```

**Diagram: Closure Function Execution Flow**

### Step-by-Step Breakdown

| Step | Code | Purpose |
|------|------|---------|
| 1. Zero gradients | `optimizer.zero_grad()` | Clear previous gradients from `dummy_data` and `dummy_label` |
| 2. Forward pass | `dummy_pred = net(dummy_data)` | Compute predictions from current dummy data |
| 3. Softmax label | `dummy_onehot_label = F.softmax(dummy_label, dim=-1)` | Convert dummy label to probability distribution |
| 4. Compute loss | `dummy_loss = criterion(dummy_pred, dummy_onehot_label)` | Calculate cross-entropy loss |
| 5. Compute gradients | `dummy_dy_dx = torch.autograd.grad(...)` | Get gradients of loss w.r.t. model parameters |
| 6. Calculate difference | `grad_diff = sum(((gx - gy) ** 2).sum())` | L2 distance between dummy and original gradients |
| 7. Backpropagate | `grad_diff.backward()` | Compute gradients of `grad_diff` w.r.t. `dummy_data` and `dummy_label` |
| 8. Return loss | `return grad_diff` | Return scalar loss for optimizer |

**Sources:** [main.py:77-90]()

### The create_graph Parameter

Note the critical parameter `create_graph=True` in [main.py:83]():

```python
dummy_dy_dx = torch.autograd.grad(dummy_loss, net.parameters(), create_graph=True)
```

This parameter tells PyTorch to maintain the computation graph for the gradient calculation itself. This is necessary because we later call `.backward()` on `grad_diff`, which contains these gradients. Without `create_graph=True`, we couldn't compute gradients of gradients (second-order derivatives).

**Sources:** [main.py:83](), [README.md:46]()

---

## Gradient Difference Calculation

The core of the attack is the gradient difference calculation [main.py:85-87]():

```python
grad_diff = 0
for gx, gy in zip(dummy_dy_dx, original_dy_dx): 
    grad_diff += ((gx - gy) ** 2).sum()
```

### Mathematical Formulation

The gradient difference is computed as:

$$\text{grad\_diff} = \sum_{i=1}^{N} \sum_{j} (g_i^{\text{dummy}}[j] - g_i^{\text{original}}[j])^2$$

Where:
- $N$ is the number of parameter tensors in the model (e.g., weights and biases of each layer)
- $g_i^{\text{dummy}}$ is the gradient tensor for parameter $i$ from dummy data
- $g_i^{\text{original}}$ is the gradient tensor for parameter $i$ from original data
- $j$ indexes individual gradient values within each tensor

### Gradient Tensor Comparison

```mermaid
graph LR
    subgraph "Model Parameters"
        P1["Layer 1 weights"]
        P2["Layer 1 biases"]
        P3["Layer 2 weights"]
        P4["..."]
        PN["Output layer biases"]
    end
    
    subgraph "original_dy_dx"
        O1["gradient tensor 1"]
        O2["gradient tensor 2"]
        O3["gradient tensor 3"]
        O4["..."]
        ON["gradient tensor N"]
    end
    
    subgraph "dummy_dy_dx"
        D1["gradient tensor 1"]
        D2["gradient tensor 2"]
        D3["gradient tensor 3"]
        D4["..."]
        DN["gradient tensor N"]
    end
    
    P1 --> O1
    P1 --> D1
    P2 --> O2
    P2 --> D2
    P3 --> O3
    P3 --> D3
    P4 --> O4
    P4 --> D4
    PN --> ON
    PN --> DN
    
    O1 -.->|"L2 distance"| DIFF1["(D1-O1)².sum()"]
    O2 -.->|"L2 distance"| DIFF2["(D2-O2)².sum()"]
    O3 -.->|"L2 distance"| DIFF3["(D3-O3)².sum()"]
    ON -.->|"L2 distance"| DIFFN["(DN-ON)².sum()"]
    
    DIFF1 --> TOTAL["grad_diff = sum of all"]
    DIFF2 --> TOTAL
    DIFF3 --> TOTAL
    DIFFN --> TOTAL
```

**Diagram: Gradient Difference Computation Across Model Layers**

The iteration through `zip(dummy_dy_dx, original_dy_dx)` pairs up corresponding gradient tensors from both forward passes and accumulates their squared differences. This gives a single scalar measure of how different the two gradient sets are.

**Sources:** [main.py:85-87](), [README.md:48-49]()

---

## Convergence Tracking and History

The optimization loop tracks convergence through periodic logging and history saving [main.py:93-96]():

```python
if iters % 10 == 0: 
    current_loss = closure()
    print(iters, "%.4f" % current_loss.item())
    history.append(tt(dummy_data[0].cpu()))
```

### Logging Mechanism

| Component | Purpose | Frequency |
|-----------|---------|-----------|
| `current_loss = closure()` | Re-evaluate loss for logging | Every 10 iterations |
| `print(iters, "%.4f" % current_loss.item())` | Display iteration number and loss value | Every 10 iterations |
| `history.append(tt(dummy_data[0].cpu()))` | Save current reconstruction as PIL image | Every 10 iterations |

### Typical Convergence Pattern

During a successful attack, the loss (gradient difference) decreases over iterations:

| Iteration Range | Typical Behavior |
|-----------------|------------------|
| 0-50 | Rapid initial decrease in `grad_diff` as major features emerge |
| 50-150 | Continued decrease as finer details are refined |
| 150-250 | Slower convergence as reconstruction approaches original |
| 250-300 | Minimal changes, potential oscillation around local minimum |

The `history` list contains 30 snapshots (one every 10 iterations) that are later visualized [main.py:98-105]() to show the reconstruction process.

**Sources:** [main.py:93-96]()

---

## Optimization Parameters and Configuration

### Fixed Hyperparameters

The implementation uses fixed hyperparameters that work well for image reconstruction:

| Parameter | Value | Location | Rationale |
|-----------|-------|----------|-----------|
| Iterations | 300 | [main.py:76]() | Sufficient for convergence on single images |
| Logging frequency | 10 | [main.py:93]() | Balances detail and computational overhead |
| Optimizer | LBFGS | [main.py:72]() | Second-order method for faster convergence |
| Random seed | 1234 | [main.py:54]() | Ensures reproducible results |

### No Tunable Parameters

Notably, the code does not expose any hyperparameters for adjustment:

- No learning rate (LBFGS adapts automatically)
- No stopping criterion (fixed 300 iterations)
- No gradient clipping or regularization
- No momentum or weight decay

This simplicity demonstrates the robustness of the gradient matching approach—it works with default LBFGS settings across different images.

**Sources:** [main.py:54](), [main.py:72](), [main.py:76]()

---

## Relationship to Algorithm Description

The optimization loop implements the core algorithm described in [README.md:36-56](). The mapping between the conceptual algorithm and implementation is:

```mermaid
graph LR
    subgraph "Conceptual Algorithm (README)"
        ALGO_INIT["dummy_data = randn(...)<br/>dummy_label = randn(...)<br/>optimizer = LBFGS(...)"]
        ALGO_LOOP["for iters in range(300)"]
        ALGO_CLOSURE["def closure():<br/>compute dummy_pred<br/>compute dummy_loss<br/>compute dummy_grad<br/>compute grad_diff<br/>backward & return"]
        ALGO_STEP["optimizer.step(closure)"]
    end
    
    subgraph "Implementation (main.py)"
        IMPL_INIT["Lines 67-72:<br/>dummy_data initialization<br/>dummy_label initialization<br/>LBFGS optimizer"]
        IMPL_LOOP["Line 76:<br/>for iters in range(300)"]
        IMPL_CLOSURE["Lines 77-90:<br/>closure() definition<br/>with all sub-steps"]
        IMPL_STEP["Line 92:<br/>optimizer.step(closure)"]
        IMPL_LOG["Lines 93-96:<br/>logging & history"]
    end
    
    ALGO_INIT -.->|"implements"| IMPL_INIT
    ALGO_LOOP -.->|"implements"| IMPL_LOOP
    ALGO_CLOSURE -.->|"implements"| IMPL_CLOSURE
    ALGO_STEP -.->|"implements"| IMPL_STEP
    
    IMPL_LOG -.->|"additional feature"| IMPL_LOOP
```

**Diagram: Conceptual Algorithm to Implementation Mapping**

The implementation in `main.py` follows the algorithm description closely, with the addition of logging and history tracking for visualization purposes.

**Sources:** [README.md:36-56](), [main.py:67-96]()

---

## Summary

The optimization loop is the execution engine of the Deep Leakage from Gradients attack. It iteratively refines randomly initialized dummy data to match the gradient signature of real data through the following mechanism:

1. **Initialization**: LBFGS optimizer configured with `dummy_data` and `dummy_label` as optimization targets
2. **Iteration**: 300 fixed iterations ensure sufficient convergence
3. **Closure Function**: Computes gradient difference as loss, enabling second-order optimization
4. **Gradient Matching**: Minimizes L2 distance between dummy and original gradients across all model parameters
5. **Convergence Tracking**: Logs every 10 iterations and saves intermediate reconstructions

The implementation demonstrates that gradient matching can be achieved with minimal code and default hyperparameters, highlighting the fundamental privacy vulnerability in gradient-sharing protocols.

**Sources:** [main.py:72-96](), [README.md:36-56]()

---

