<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 3 User Guide · fetched 2026-11-24 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/brownian.py](benchmarks/brownian.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)
- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)

</details>



This document provides a comprehensive guide for using torchsde's main features and functions. It covers the essential workflows for defining SDEs, performing numerical integration, and configuring Brownian motion processes. For mathematical foundations and theoretical background, see [Core Concepts](#2). For detailed API specifications, see [API Reference](#6). For advanced features like custom solvers, see [Advanced Features](#4).

## Overview and Main Components

The torchsde library provides a PyTorch-native interface for solving stochastic differential equations with automatic differentiation support. The main workflow involves three key components: defining an SDE problem, configuring Brownian motion, and calling integration functions.

### Core Integration Workflow

```mermaid
graph TD
    subgraph "SDE Definition"
        USER_SDE["MyCustomSDE(SDEIto)"]
        USER_SDE --> F_METHOD["f(t, y): drift function"]
        USER_SDE --> G_METHOD["g(t, y): diffusion function"]
        USER_SDE --> NOISE_TYPE["noise_type: 'diagonal'|'additive'|'scalar'|'general'"]
    end
    
    subgraph "Initial Conditions"
        Y0["y0: torch.Tensor<br/>shape (batch_size, state_dim)"]
        TS["ts: torch.Tensor<br/>evaluation times"]
    end
    
    subgraph "Brownian Motion"
        BM_DEFAULT["BrownianInterval (default)"]
        BM_PATH["BrownianPath"]
        BM_TREE["BrownianTree"]
    end
    
    subgraph "Integration Functions"
        SDEINT["sdeint(sde, y0, ts, bm, method)"]
        SDEINT_ADJ["sdeint_adjoint(sde, y0, ts, bm, method)"]
    end
    
    subgraph "Output"
        YS["ys: torch.Tensor<br/>shape (len(ts), batch_size, state_dim)"]
        EXTRAS["Optional: logqp, extra_solver_state"]
    end
    
    USER_SDE --> SDEINT
    USER_SDE --> SDEINT_ADJ
    Y0 --> SDEINT
    Y0 --> SDEINT_ADJ
    TS --> SDEINT
    TS --> SDEINT_ADJ
    BM_DEFAULT --> SDEINT
    BM_PATH --> SDEINT_ADJ
    
    SDEINT --> YS
    SDEINT_ADJ --> YS
    SDEINT --> EXTRAS
    SDEINT_ADJ --> EXTRAS
    
    style USER_SDE fill:#f9f,stroke:#333,stroke-width:2px
    style SDEINT fill:#bbf,stroke:#333,stroke-width:2px
    style SDEINT_ADJ fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: [torchsde/__init__.py:15-19](), [torchsde/_core/sdeint.py:27-42](), [torchsde/_core/adjoint.py:130-151]()

### Class Hierarchy and API Structure

```mermaid
graph TB
    subgraph "Public API (torchsde.__init__)"
        SDEINT_FUNC["sdeint()"]
        SDEINT_ADJ_FUNC["sdeint_adjoint()"]
        BASE_SDE["BaseSDE"]
        SDE_ITO["SDEIto"]
        SDE_STRAT["SDEStratonovich"]
        BASE_BROWNIAN["BaseBrownian"]
        BROWNIAN_INTERVAL["BrownianInterval"]
        BROWNIAN_PATH["BrownianPath"]
        BROWNIAN_TREE["BrownianTree"]
    end
    
    subgraph "Core Implementation"
        SDEINT_CORE["_core.sdeint.sdeint"]
        ADJOINT_CORE["_core.adjoint.sdeint_adjoint"]
        BASE_SDE_CORE["_core.base_sde.BaseSDE"]
        BROWNIAN_CORE["_brownian.brownian_interval.BrownianInterval"]
    end
    
    subgraph "Internal Wrappers"
        FORWARD_SDE["_core.base_sde.ForwardSDE"]
        LOGQP_SDE["_core.base_sde.SDELogqp"]
        RENAME_SDE["_core.base_sde.RenameMethodsSDE"]
    end
    
    BASE_SDE --> BASE_SDE_CORE
    SDE_ITO --> BASE_SDE_CORE
    SDE_STRAT --> BASE_SDE_CORE
    SDEINT_FUNC --> SDEINT_CORE
    SDEINT_ADJ_FUNC --> ADJOINT_CORE
    BROWNIAN_INTERVAL --> BROWNIAN_CORE
    
    SDEINT_CORE --> FORWARD_SDE
    ADJOINT_CORE --> FORWARD_SDE
    SDEINT_CORE --> LOGQP_SDE
    BASE_SDE_CORE --> RENAME_SDE
    
    style SDEINT_FUNC fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style SDEINT_ADJ_FUNC fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    style SDE_ITO fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style SDE_STRAT fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
```

Sources: [torchsde/__init__.py:15-19](), [torchsde/_core/sdeint.py:27](), [torchsde/_core/adjoint.py:130](), [torchsde/_core/base_sde.py]()

## Basic Usage Pattern

### Minimal Example

The most common usage pattern involves defining an SDE class and calling `sdeint`:

```python
import torch
import torchsde

class MySDE(torchsde.SDEIto):
    def __init__(self):
        super().__init__(noise_type="diagonal")
    
    def f(self, t, y):
        # Drift function
        return -0.5 * y
    
    def g(self, t, y):
        # Diffusion function  
        return 0.3 * torch.ones_like(y)

sde = MySDE()
y0 = torch.randn(100, 2)  # batch_size=100, state_dim=2
ts = torch.linspace(0, 1, 11)  # 11 time points from 0 to 1
ys = torchsde.sdeint(sde, y0, ts)
```

Sources: [benchmarks/brownian.py:131-140](), [torchsde/_core/sdeint.py:43-89]()

### Integration Function Signatures

The two main integration functions have similar signatures but different computational properties:

| Function | Purpose | Memory Usage | Gradient Computation |
|----------|---------|--------------|----------------------|
| `sdeint` | Standard integration | High (stores trajectory) | Backpropagation through solver |
| `sdeint_adjoint` | Memory-efficient integration | Low (checkpointing) | Adjoint sensitivity method |

Key parameters for both functions:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `sde` | `nn.Module` | SDE object with `f`, `g` methods | Required |
| `y0` | `Tensor` | Initial state, shape `(batch, state_dim)` | Required |
| `ts` | `Tensor` | Evaluation times, strictly increasing | Required |
| `bm` | `BaseBrownian` | Brownian motion object | `BrownianInterval` |
| `method` | `str` | Numerical solver method | Auto-selected |
| `dt` | `float` | Step size | `1e-3` |
| `adaptive` | `bool` | Use adaptive time-stepping | `False` |

Sources: [torchsde/_core/sdeint.py:27-89](), [torchsde/_core/adjoint.py:130-224]()

## Method Selection and Solver Compatibility

The library automatically selects appropriate numerical methods based on SDE type and noise type:

### Default Method Selection

```mermaid
graph TD
    subgraph "SDE Types"
        ITO["SDEIto"]
        STRAT["SDEStratonovich"]
    end
    
    subgraph "Noise Types"
        DIAGONAL["diagonal"]
        ADDITIVE["additive"]
        SCALAR["scalar"]
        GENERAL["general"]
    end
    
    subgraph "Default Methods"
        SRK["srk (Stochastic Runge-Kutta)"]
        EULER["euler (Euler-Maruyama)"]
        MIDPOINT["midpoint"]
    end
    
    ITO --> DIAGONAL
    ITO --> ADDITIVE
    ITO --> SCALAR
    ITO --> GENERAL
    
    DIAGONAL --> SRK
    ADDITIVE --> SRK
    SCALAR --> SRK
    GENERAL --> EULER
    
    STRAT --> MIDPOINT
    
    style ITO fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style STRAT fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style SRK fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style EULER fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style MIDPOINT fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:147-156](), [torchsde/settings.py]()

### Available Methods

The following numerical methods are available:

| Method | SDE Type | Noise Type | Strong Order | Description |
|--------|----------|------------|--------------|-------------|
| `euler` | Ito | All | 0.5 | Euler-Maruyama method |
| `milstein` | Ito | diagonal | 1.0 | Milstein method |
| `srk` | Ito | diagonal/additive/scalar | 1.0 | Stochastic Runge-Kutta |
| `midpoint` | Stratonovich | All | 1.0 | Stratonovich midpoint |
| `heun` | Ito | All | 0.5 | Heun method |
| `reversible_heun` | Ito | All | 0.5 | Reversible Heun (special) |

Sources: [torchsde/_core/methods/__init__.py](), [torchsde/settings.py]()

## Brownian Motion Configuration

### Brownian Motion Classes

Three main classes provide different trade-offs between memory usage and query flexibility:

```mermaid
graph LR
    subgraph "Brownian Motion Classes"
        BI["BrownianInterval"]
        BP["BrownianPath"]
        BT["BrownianTree"]
    end
    
    subgraph "Characteristics"
        BI_PROPS["Memory: O(log T)<br/>Query: O(log T)<br/>Use: Default, efficient"]
        BP_PROPS["Memory: O(T)<br/>Query: O(1)<br/>Use: Pre-generated paths"]
        BT_PROPS["Memory: O(queries)<br/>Query: O(log T)<br/>Use: Irregular queries"]
    end
    
    BI --> BI_PROPS
    BP --> BP_PROPS
    BT --> BT_PROPS
    
    style BI fill:#e3f2fd,stroke:#1976d2,stroke-width:2px
    style BP fill:#f1f8e9,stroke:#689f38,stroke-width:2px
    style BT fill:#fff8e1,stroke:#f57c00,stroke-width:2px
```

Sources: [torchsde/_brownian/__init__.py:15-17](), [benchmarks/brownian.py:44-57]()

### BrownianInterval Usage

The default and most commonly used Brownian motion class:

```python
# Automatic creation (recommended)
bm = None  # sdeint will create BrownianInterval automatically

# Manual creation with options
bm = torchsde.BrownianInterval(
    t0=0.0, t1=1.0, 
    size=(batch_size, noise_dim),
    dtype=torch.float32,
    device='cuda',
    levy_area_approximation='space-time'  # for SRK methods
)
```

Sources: [torchsde/_core/sdeint.py:262-270](), [torchsde/_brownian/brownian_interval.py]()

## Error Handling and Validation

The integration functions perform extensive validation of inputs:

### Common Error Conditions

| Error Type | Cause | Solution |
|------------|-------|----------|
| `ValueError: sde does not have attribute noise_type` | Missing `noise_type` in SDE class | Add `noise_type` parameter to `__init__` |
| `ValueError: y0 must be 2-dimensional` | Wrong `y0` shape | Ensure `y0.shape = (batch_size, state_dim)` |
| `ValueError: ts must be strictly increasing` | Non-monotonic time points | Sort `ts` or check for duplicates |
| `ValueError: Batch sizes not consistent` | Mismatched dimensions | Check `y0`, `bm`, and SDE output shapes |

Sources: [torchsde/_core/sdeint.py:115-281]()

### Shape Requirements

The library enforces strict shape consistency:

```mermaid
graph TD
    subgraph "Input Shapes"
        Y0_SHAPE["y0: (batch_size, state_dim)"]
        TS_SHAPE["ts: (num_times,)"]
        BM_SHAPE["bm: (batch_size, noise_dim)"]
    end
    
    subgraph "SDE Method Outputs"
        F_SHAPE["f(t, y): (batch_size, state_dim)"]
        G_DIAG["g(t, y) diagonal: (batch_size, state_dim)"]
        G_GENERAL["g(t, y) general: (batch_size, state_dim, noise_dim)"]
    end
    
    subgraph "Output Shape"
        YS_SHAPE["ys: (num_times, batch_size, state_dim)"]
    end
    
    Y0_SHAPE --> F_SHAPE
    Y0_SHAPE --> G_DIAG
    Y0_SHAPE --> G_GENERAL
    BM_SHAPE --> G_GENERAL
    
    F_SHAPE --> YS_SHAPE
    G_DIAG --> YS_SHAPE
    G_GENERAL --> YS_SHAPE
    
    style Y0_SHAPE fill:#ffebee,stroke:#c62828,stroke-width:2px
    style YS_SHAPE fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
```

Sources: [torchsde/_core/sdeint.py:168-253]()

## Advanced Options

### Adaptive Time-Stepping

Enable adaptive stepping for automatic error control:

```python
ys = torchsde.sdeint(
    sde, y0, ts,
    adaptive=True,
    rtol=1e-5,  # relative tolerance
    atol=1e-4,  # absolute tolerance
    dt_min=1e-6  # minimum step size
)
```

The adaptive stepping algorithm uses embedded Runge-Kutta methods to estimate local errors and adjust step sizes automatically.

Sources: [torchsde/_core/adaptive_stepping.py:21-39](), [torchsde/_core/sdeint.py:33-36]()

### Method-Specific Options

Some solvers accept additional configuration through the `options` parameter:

```python
options = {
    'trapezoidal_rule': True,  # for SRK methods
    'levy_area_approximation': 'space-time'  # for higher-order methods
}
ys = torchsde.sdeint(sde, y0, ts, options=options)
```

Sources: [torchsde/_core/sdeint.py:37](), [torchsde/settings.py]()

### Memory-Efficient Gradients

For training neural SDEs, use `sdeint_adjoint` to reduce memory usage:

```python
# Standard backpropagation (high memory)
ys = torchsde.sdeint(sde, y0, ts)
loss = loss_fn(ys)
loss.backward()

# Adjoint method (low memory)
ys = torchsde.sdeint_adjoint(sde, y0, ts)
loss = loss_fn(ys)
loss.backward()  # Uses adjoint sensitivity method
```

The adjoint method is particularly beneficial for long time series or large batch sizes, as it uses constant memory regardless of the number of time steps.

Sources: [torchsde/_core/adjoint.py:152-224](), [benchmarks/brownian.py:158-164]()

---

