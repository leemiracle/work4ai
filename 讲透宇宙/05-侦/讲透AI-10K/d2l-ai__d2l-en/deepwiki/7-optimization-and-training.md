<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 7 Optimization and Training · fetched 2026-11-19 -->

# Optimization and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_optimization/adadelta.md](chapter_optimization/adadelta.md)
- [chapter_optimization/adagrad.md](chapter_optimization/adagrad.md)
- [chapter_optimization/adam.md](chapter_optimization/adam.md)
- [chapter_optimization/convexity.md](chapter_optimization/convexity.md)
- [chapter_optimization/gd.md](chapter_optimization/gd.md)
- [chapter_optimization/lr-scheduler.md](chapter_optimization/lr-scheduler.md)
- [chapter_optimization/minibatch-sgd.md](chapter_optimization/minibatch-sgd.md)
- [chapter_optimization/momentum.md](chapter_optimization/momentum.md)
- [chapter_optimization/optimization-intro.md](chapter_optimization/optimization-intro.md)
- [chapter_optimization/rmsprop.md](chapter_optimization/rmsprop.md)
- [chapter_optimization/sgd.md](chapter_optimization/sgd.md)
- [img/sh.png](img/sh.png)
- [img/successive-halving.svg](img/successive-halving.svg)
- [index.md](index.md)

</details>



This document provides an overview of the optimization algorithms and training methodologies implemented in the D2L.ai deep learning framework. It covers the theoretical foundations of various optimization techniques, their implementations, and practical considerations for effective model training. For information about computational performance and hardware acceleration, see [Computational Performance](#7.3).

## Purpose and Scope

The optimization module in D2L.ai implements a comprehensive set of optimization algorithms for minimizing loss functions in deep learning models. This includes basic methods like gradient descent and stochastic gradient descent (SGD), as well as more advanced techniques such as momentum-based methods and adaptive learning rate approaches (Adagrad, RMSProp, Adam). Additionally, the module provides utilities for learning rate scheduling and analyzing algorithm behavior.

## Core Concepts

Optimization in deep learning involves finding model parameters that minimize a loss function. This process faces several challenges:

1. **Non-convexity**: Unlike in convex optimization, deep learning loss landscapes contain multiple local minima and saddle points
2. **High dimensionality**: Models may have millions of parameters
3. **Stochasticity**: Training typically uses random minibatches of data
4. **Efficiency concerns**: Both computational and statistical efficiency matter

### Optimization Process Flow

```mermaid
flowchart LR
    Data["Training Data"] --> Batching["Minibatch Creation"]
    Batching --> Forward["Forward Pass"]
    Forward --> Loss["Loss Calculation"]
    Loss --> Backward["Backward Pass (Gradients)"]
    Backward --> Update["Parameter Update"]
    Update --> Forward
    
    LRScheduler["Learning Rate\nScheduler"] --> Update
    Optimizer["Optimizer Algorithm"] --> Update
```

Sources: [chapter_optimization/minibatch-sgd.md:219-231](), [chapter_optimization/optimization-intro.md:1-27]()

## Optimization Algorithms

The D2L.ai framework implements a progression of optimization algorithms, each building on previous ones to address specific limitations.

### Algorithm Hierarchy

```mermaid
flowchart TD
    GD["Gradient Descent"] --> SGD["Stochastic Gradient Descent"]
    SGD --> MBSGD["Minibatch SGD"]
    SGD --> MOM["Momentum"]
    
    subgraph "Adaptive Methods"
        Adagrad["Adagrad\nAdaptive per-coordinate LR"]
        RMSProp["RMSProp\nLeaky average of gradients"]
        Adam["Adam\nCombines momentum and RMSProp"]
        Adadelta["Adadelta\nNo explicit learning rate"]
    end
    
    SGD --> Adagrad
    Adagrad --> RMSProp
    RMSProp --> Adam
    Adagrad --> Adadelta
    MOM --> Adam
    
    LRS["Learning Rate Scheduling"] -.-> SGD
    LRS -.-> MOM
    LRS -.-> Adam
```

Sources: [chapter_optimization/gd.md:1-43](), [chapter_optimization/sgd.md:1-53](), [chapter_optimization/momentum.md:1-36](), [chapter_optimization/adagrad.md:1-47](), [chapter_optimization/rmsprop.md:1-35](), [chapter_optimization/adam.md:1-37]()

### Gradient Descent

The most basic approach uses the complete dataset to compute gradients and update parameters:

```
x ← x - η ∇f(x)
```

Where:
- x: parameters
- η: learning rate
- ∇f(x): gradient of objective function

Implementation details for gradient descent can be found in [chapter_optimization/gd.md:66-95]()

Sources: [chapter_optimization/gd.md:10-33](), [chapter_optimization/gd.md:131-164]()

### Stochastic Gradient Descent (SGD)

Instead of using the full dataset, SGD computes gradients using a single randomly selected data example:

```
x ← x - η ∇fi(x)
```

Where ∇fi(x) is the gradient computed on a single example i.

Implementation details at [chapter_optimization/sgd.md:63-105]()

Sources: [chapter_optimization/sgd.md:36-62]()

### Minibatch Stochastic Gradient Descent

Minibatch SGD strikes a balance between computational and statistical efficiency by computing gradients on small batches of data:

```
g_t = (1/|B_t|) ∑_{i∈B_t} ∇fi(x_{t-1})
x_t = x_{t-1} - η g_t
```

Where:
- B_t: minibatch at iteration t
- |B_t|: size of minibatch

Implementation details at [chapter_optimization/minibatch-sgd.md:313-344]()

Sources: [chapter_optimization/minibatch-sgd.md:11-35](), [chapter_optimization/minibatch-sgd.md:217-231]()

### Momentum

Momentum accelerates learning by accumulating a velocity vector from past gradients:

```
v_t = β v_{t-1} + g_t
x_t = x_{t-1} - η v_t
```

Where:
- v_t: velocity at time t
- β: momentum parameter (typically 0.9)

Implementation at [chapter_optimization/momentum.md:157-197]()

Sources: [chapter_optimization/momentum.md:98-110](), [chapter_optimization/momentum.md:114-147]()

### Adaptive Methods

The following table summarizes key adaptive optimization methods:

| Algorithm | Key Features | Update Rule | Implementation |
|-----------|-------------|-------------|----------------|
| **Adagrad** | Adapts learning rate per-coordinate based on historical gradients | s_t = s_{t-1} + g_t^2<br>x_t = x_{t-1} - η g_t / √(s_t + ε) | [chapter_optimization/adagrad.md:123-165]() |
| **RMSProp** | Uses leaky average of squared gradients | s_t = ρ s_{t-1} + (1-ρ) g_t^2<br>x_t = x_{t-1} - η g_t / √(s_t + ε) | [chapter_optimization/rmsprop.md:87-131]() |
| **Adam** | Combines momentum and adaptive learning rates | v_t = β₁ v_{t-1} + (1-β₁) g_t<br>s_t = β₂ s_{t-1} + (1-β₂) g_t^2<br>(with bias correction)<br>x_t = x_{t-1} - η v̂_t / (√ŝ_t + ε) | [chapter_optimization/adam.md:42-113]() |
| **Adadelta** | Accumulates changes to parameters | s_t = ρ s_{t-1} + (1-ρ) g_t^2<br>g'_t = √(Δx_{t-1} + ε)/√(s_t + ε) ⊙ g_t<br>x_t = x_{t-1} - g'_t<br>Δx_t = ρ Δx_{t-1} + (1-ρ) g'^2_t | [chapter_optimization/adadelta.md:39-106]() |

Sources: [chapter_optimization/adagrad.md:48-62](), [chapter_optimization/rmsprop.md:12-29](), [chapter_optimization/adam.md:14-37](), [chapter_optimization/adadelta.md:10-35]()

## Implementation Details

### Timer and Training Utilities

The framework provides a Timer class for benchmarking algorithm performance:

```python
class Timer:  #@save
    """Record multiple running times."""
    def __init__(self):
        self.times = []
        self.start()

    def start(self):
        """Start the timer."""
        self.tik = time.time()

    def stop(self):
        """Stop the timer and record the time in a list."""
        self.times.append(time.time() - self.tik)
        return self.times[-1]
```

Implementation at [chapter_optimization/minibatch-sgd.md:82-107]()

### Training Functions

Standard training functions are implemented to facilitate benchmarking and comparison:

1. **From Scratch**: [chapter_optimization/minibatch-sgd.md:346-374]()
2. **Concise Implementation**: [chapter_optimization/minibatch-sgd.md:487-548]()

These implementations follow a consistent interface to ensure fair comparisons across optimization algorithms.

Sources: [chapter_optimization/minibatch-sgd.md:346-374](), [chapter_optimization/minibatch-sgd.md:487-548]()

## Practical Considerations

### Vectorization and Efficiency

Vectorization significantly improves computational efficiency by leveraging parallelism in modern hardware:

```mermaid
graph TD
    subgraph "Non-Vectorized"
        A1["Loop over rows"] --> B1["Loop over columns"]
        B1 --> C1["Single Element Calculation"]
    end
    
    subgraph "Vectorized"
        A2["Matrix Operations"] --> B2["Batch Processing"]
        B2 --> C2["Parallel Execution"]
    end
    
    style Non-Vectorized fill:white
    style Vectorized fill:white
```

Tests show that matrix multiplication is much faster when properly vectorized and batched, with performance improvements scaling with matrix size. See benchmarks at [chapter_optimization/minibatch-sgd.md:113-175]().

Sources: [chapter_optimization/minibatch-sgd.md:11-35](), [chapter_optimization/minibatch-sgd.md:113-175]()

### Learning Rate Scheduling

Learning rate scheduling improves convergence by adapting the step size during training:

```mermaid
graph TD
    subgraph "Scheduling Methods"
        PC["Piecewise Constant"] 
        ED["Exponential Decay"]
        PD["Polynomial Decay"]
        WU["Warmup + Decay"]
    end
    
    LR["Learning Rate"] --> PC
    LR --> ED
    LR --> PD
    LR --> WU
    
    PC --> Updates["Parameter Updates"]
    ED --> Updates
    PD --> Updates
    WU --> Updates
    
    style Scheduling fill:white
```

Common strategies include:
- **Piecewise constant**: Decrease rate at predetermined steps
- **Exponential decay**: η(t) = η₀·e^(-λt)
- **Polynomial decay**: η(t) = η₀·(βt + 1)^(-α)
- **Warmup**: Start with small learning rate and increase before decreasing

Implementation details at [chapter_optimization/lr-scheduler.md]()

Sources: [chapter_optimization/sgd.md:121-133](), [chapter_optimization/lr-scheduler.md:209-610]()

### Algorithm Selection

The choice of optimization algorithm depends on various factors:

```mermaid
flowchart TD
    Start["Problem Characteristics"] --> Q1{"Dataset Properties"}
    Q1 -->|"Sparse Features"| Adagrad["Adagrad"]
    Q1 -->|"Dense Features"| Q2{"Need for Momentum?"}
    
    Q2 -->|"No"| SGD["SGD"]
    Q2 -->|"Yes"| Q3{"Need Adaptive LR?"}
    
    Q3 -->|"No"| Momentum["Momentum"]
    Q3 -->|"Yes"| Q4{"Prioritize?"}
    
    Q4 -->|"Convergence Speed"| Adam["Adam"]
    Q4 -->|"Memory Efficiency"| RMSProp["RMSProp"]
    Q4 -->|"No Explicit LR"| Adadelta["Adadelta"]
```

Sources: [chapter_optimization/adam.md:4-12]()

## Performance Benchmarking

The D2L.ai framework provides tools for rigorous comparison of optimization algorithms. The following table summarizes empirical results on a standard regression problem:

| Algorithm | Convergence Speed | Final Loss | Memory Usage | Suitable For |
|-----------|------------------|------------|--------------|--------------|
| GD | Slow | Good | Low | Small datasets |
| SGD | Medium | Variable | Very Low | Online learning |
| Minibatch SGD | Medium-Fast | Good | Low | General use |
| Momentum | Fast | Good | Medium | Most problems |
| Adagrad | Fast initially | Variable | Medium | Sparse features |
| RMSProp | Fast | Good | Medium | Non-convex problems |
| Adam | Very Fast | Very Good | High | Most problems |

Sources: [chapter_optimization/minibatch-sgd.md:440-483](), [chapter_optimization/adam.md:4-12]()

## Theoretical Foundations

### Convergence Analysis

For convex problems, SGD with appropriate learning rate scheduling has guaranteed convergence. For a learning rate of η = O(1/√t), the convergence rate is O(1/√T) for T iterations.

Full analysis available at [chapter_optimization/sgd.md:169-248]()

Sources: [chapter_optimization/sgd.md:169-248](), [chapter_optimization/convexity.md:38-110]()

## Conclusion

The D2L.ai optimization and training system provides a comprehensive set of algorithms ranging from basic gradient descent to advanced adaptive methods like Adam. Each implementation follows consistent interfaces to facilitate experimentation and comparison. The framework emphasizes both theoretical understanding and practical implementation considerations, making it suitable for both educational and research purposes.

---

