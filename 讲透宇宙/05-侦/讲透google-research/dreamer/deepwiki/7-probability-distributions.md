<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 7 Probability Distributions · fetched 2026-11-24 -->

# Probability Distributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/distributions/__init__.py](dreamer/distributions/__init__.py)

</details>



The `dreamer.distributions` module provides custom probability distributions designed specifically for reinforcement learning applications in the Dreamer system. These distributions handle action sampling and gradient computation for both discrete and continuous action spaces, with specialized implementations that support the unique requirements of model-based learning.

For information about the neural networks that output these distributions, see [Neural Networks](#6). For details about how these distributions are used in the core models, see [Models](#5).

## Overview

The distributions module contains two primary components that handle different types of action spaces:

| Distribution | Purpose | Action Type | Key Features |
|--------------|---------|-------------|--------------|
| `OneHot` | Categorical sampling with gradient control | Discrete | Custom straight-through gradients |
| `TanhNormal` | Bounded continuous sampling | Continuous | Tanh-transformed normal distribution |

These distributions are specifically designed to work within the Dreamer architecture, where actions are sampled from learned policies and gradients must flow back through the sampling process during imagination-based learning.

Sources: [dreamer/distributions/__init__.py:19-20]()

## Distribution Architecture

```mermaid
graph TB
    subgraph "Neural Networks"
        FFN["Feed-Forward Networks<br/>dreamer.networks"]
        CN["Convolutional Networks<br/>dreamer.networks"]
    end
    
    subgraph "Distribution Layer"
        DIST_BASE["Distribution Interface<br/>tf.distributions"]
        ONEHOT["OneHot Distribution<br/>dreamer.distributions.OneHot"]
        TANHNORMAL["TanhNormal Distribution<br/>dreamer.distributions.TanhNormal"]
    end
    
    subgraph "Action Sampling"
        DISCRETE["Discrete Actions<br/>Categorical Sampling"]
        CONTINUOUS["Continuous Actions<br/>Bounded Sampling"]
    end
    
    subgraph "Gradient Flow"
        ST_GRAD["Straight-Through Gradients<br/>OneHot._sample()"]
        TANH_GRAD["Tanh Jacobian<br/>TanhNormal.log_prob()"]
    end
    
    FFN --> ONEHOT
    FFN --> TANHNORMAL
    CN --> TANHNORMAL
    
    DIST_BASE --> ONEHOT
    DIST_BASE --> TANHNORMAL
    
    ONEHOT --> DISCRETE
    TANHNORMAL --> CONTINUOUS
    
    ONEHOT --> ST_GRAD
    TANHNORMAL --> TANH_GRAD
    
    DISCRETE --> ST_GRAD
    CONTINUOUS --> TANH_GRAD
```

Distribution Integration in Dreamer System

Sources: [dreamer/distributions/__init__.py:19-20]()

## System Integration

```mermaid
graph LR
    subgraph "Model Components"
        AM["Action Model<br/>dreamer.models"]
        WM["World Model<br/>dreamer.models.RSSM"]
    end
    
    subgraph "Distribution Selection"
        ONEHOT_DIST["OneHot<br/>dreamer.distributions.OneHot"]
        TANH_DIST["TanhNormal<br/>dreamer.distributions.TanhNormal"]
    end
    
    subgraph "Environment Interface"
        DISCRETE_ENV["Discrete Action Space<br/>gym.spaces.Discrete"]
        CONTINUOUS_ENV["Continuous Action Space<br/>gym.spaces.Box"]
    end
    
    subgraph "Planning System"
        CEM["Cross-Entropy Method<br/>dreamer.control"]
        POLICY["Policy Planning<br/>dreamer.control"]
    end
    
    AM --> ONEHOT_DIST
    AM --> TANH_DIST
    WM --> AM
    
    ONEHOT_DIST --> DISCRETE_ENV
    TANH_DIST --> CONTINUOUS_ENV
    
    ONEHOT_DIST --> CEM
    TANH_DIST --> POLICY
    
    CEM --> DISCRETE_ENV
    POLICY --> CONTINUOUS_ENV
```

Distribution Usage in Dreamer Control Flow

The distributions serve as the interface between learned neural network outputs and environment action spaces. The `OneHot` distribution handles environments with discrete action spaces (like Atari games), while `TanhNormal` handles continuous control tasks (like robotics simulations).

Sources: [dreamer/distributions/__init__.py:19-20]()

## Distribution Features

### Gradient Handling

Both distributions implement specialized gradient computation to support learning through imagination:

- **OneHot**: Uses straight-through estimators to allow gradients to flow through discrete sampling operations
- **TanhNormal**: Properly accounts for the Tanh transformation in log-probability calculations for gradient-based optimization

### Sampling Methods

Each distribution provides multiple sampling modes:

- **Deterministic sampling**: For evaluation and planning
- **Stochastic sampling**: For exploration during training
- **Reparameterized sampling**: For gradient-based learning

### Integration Points

The distributions integrate with several system components:

1. **Action Models**: Neural networks output distribution parameters
2. **Planning Algorithms**: Sample actions during trajectory optimization
3. **Environment Interaction**: Convert samples to environment-compatible actions
4. **Value Learning**: Support gradient flow during imagination-based updates

Sources: [dreamer/distributions/__init__.py:19-20]()

## Module Structure

The distributions module follows a clean organizational pattern:

```mermaid
graph TD
    INIT["dreamer/distributions/__init__.py<br/>Module Entry Point"]
    
    subgraph "Implementation Files"
        ONEHOT_FILE["dreamer/distributions/one_hot.py<br/>OneHot Class Implementation"]
        TANH_FILE["dreamer/distributions/tanh_normal.py<br/>TanhNormal Class Implementation"]
    end
    
    subgraph "Exported Classes"
        ONEHOT_CLASS["OneHot<br/>Discrete Action Distribution"]
        TANH_CLASS["TanhNormal<br/>Continuous Action Distribution"]
    end
    
    INIT --> ONEHOT_CLASS
    INIT --> TANH_CLASS
    
    ONEHOT_FILE --> ONEHOT_CLASS
    TANH_FILE --> TANH_CLASS
```

Module Organization and Exports

The module exposes a clean interface through its `__init__.py` file, importing the two main distribution classes that implement the core functionality for discrete and continuous action spaces respectively.

Sources: [dreamer/distributions/__init__.py:19-20]()

---

