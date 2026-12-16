<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 6 API Reference · fetched 2026-11-24 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DOCUMENTATION.md](DOCUMENTATION.md)
- [benchmarks/brownian.py](benchmarks/brownian.py)
- [torchsde/__init__.py](torchsde/__init__.py)
- [torchsde/_brownian/__init__.py](torchsde/_brownian/__init__.py)
- [torchsde/_core/adaptive_stepping.py](torchsde/_core/adaptive_stepping.py)

</details>



This page provides complete reference documentation for all public classes, functions, and methods in the torchsde library. It covers the core integration functions, SDE base classes, Brownian motion implementations, and available numerical solvers.

For usage examples and tutorials, see [User Guide](#3). For mathematical background on the concepts, see [Core Concepts](#2). For advanced features like adjoint methods, see [Advanced Features](#4).

## Public API Overview

The torchsde library exposes its functionality through a clean public interface defined in [torchsde/__init__.py:15-19](). The API is organized into four main categories:

```mermaid
graph TB
    subgraph "Core Integration Functions"
        SDEINT["sdeint()"]
        SDEINT_ADJ["sdeint_adjoint()"]
    end
    
    subgraph "SDE Base Classes"
        BASESDE["BaseSDE"]
        SDEITO["SDEIto"] 
        SDESTRAT["SDEStratonovich"]
    end
    
    subgraph "Brownian Motion Classes"
        BASEBROWNIAN["BaseBrownian"]
        BROWNIANINTERVAL["BrownianInterval"]
        BROWNIANPATH["BrownianPath"]
        BROWNIANTREE["BrownianTree"]
        REVERSEBROWNIAN["ReverseBrownian"]
    end
    
    subgraph "Utility Functions"
        BROWNIAN_LIKE["brownian_interval_like()"]
    end
    
    SDEINT --> BASESDE
    SDEINT --> BROWNIANINTERVAL
    SDEINT_ADJ --> BASESDE  
    SDEINT_ADJ --> BROWNIANINTERVAL
    
    SDEITO --> BASESDE
    SDESTRAT --> BASESDE
    
    BROWNIANPATH --> BASEBROWNIAN
    BROWNIANTREE --> BASEBROWNIAN
    BROWNIANINTERVAL --> BASEBROWNIAN
    REVERSEBROWNIAN --> BASEBROWNIAN
    
    style SDEINT fill:#e1f5fe,stroke:#0277bd,stroke-width:3px
    style SDEINT_ADJ fill:#e1f5fe,stroke:#0277bd,stroke-width:3px
```

**Core Integration Functions**
The primary entry points for solving SDEs, providing both standard and memory-efficient adjoint integration.

**SDE Base Classes** 
Abstract base classes that users extend to define their stochastic differential equations.

**Brownian Motion Classes**
Different implementations for generating and querying Brownian motion, optimized for various use cases.

Sources: [torchsde/__init__.py:15-19]()

## Function Signatures and Parameters

The following diagram shows the key parameters and relationships between the main API functions:

```mermaid
graph TD
    subgraph "sdeint Parameters"
        SDE_PARAM["sde: BaseSDE"]
        Y0_PARAM["y0: Tensor"]
        TS_PARAM["ts: Tensor"] 
        BM_PARAM["bm: Optional[BaseBrownian]"]
        METHOD_PARAM["method: Optional[str]"]
        DT_PARAM["dt: float = 1e-3"]
        ADAPTIVE_PARAM["adaptive: bool = False"]
        RTOL_PARAM["rtol: float = 1e-5"]
        ATOL_PARAM["atol: float = 1e-4"]
    end
    
    subgraph "sdeint_adjoint Additional Parameters"
        ADJ_METHOD["adjoint_method: Optional[str]"]
        ADJ_ADAPTIVE["adjoint_adaptive: Optional[bool]"]
        ADJ_RTOL["adjoint_rtol: Optional[float]"]
        ADJ_ATOL["adjoint_atol: Optional[float]"]
        ADJ_PARAMS["adjoint_params: Optional[Sequence]"]
    end
    
    subgraph "BrownianInterval Parameters"
        T0_PARAM["t0: Union[float, Tensor]"]
        T1_PARAM["t1: Union[float, Tensor]"]
        SIZE_PARAM["size: Tuple[int, ...]"]
        DTYPE_PARAM["dtype: Optional[torch.dtype]"]
        DEVICE_PARAM["device: Optional[Device]"]
        ENTROPY_PARAM["entropy: Optional[int]"]
        LEVY_AREA["levy_area_approximation: str"]
    end
    
    subgraph "BaseSDE Required Methods"
        F_METHOD["f(t, y) -> Tensor"]
        G_METHOD["g(t, y) -> Tensor"] 
        SDE_TYPE["sde_type: str"]
        NOISE_TYPE["noise_type: str"]
    end
    
    SDE_PARAM --> F_METHOD
    SDE_PARAM --> G_METHOD
    SDE_PARAM --> SDE_TYPE
    SDE_PARAM --> NOISE_TYPE
    
    BM_PARAM --> T0_PARAM
    BM_PARAM --> T1_PARAM
    BM_PARAM --> SIZE_PARAM
```

Sources: [DOCUMENTATION.md:43-55](), [DOCUMENTATION.md:183-203]()

## Parameter Reference Tables

### Core Integration Functions

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sde` | `BaseSDE` | Required | SDE object with `f`, `g`, `sde_type`, `noise_type` |
| `y0` | `Tensor` | Required | Initial state of shape `(batch_size, state_size)` |
| `ts` | `Tensor` | Required | Time points of shape `(t_size,)` |
| `bm` | `BaseBrownian` | `None` | Brownian motion object for controlling randomness |
| `method` | `str` | Auto-selected | Numerical solver method name |
| `dt` | `float` | `1e-3` | Step size (constant or initial for adaptive) |
| `adaptive` | `bool` | `False` | Enable adaptive time-stepping |
| `rtol` | `float` | `1e-5` | Relative tolerance for adaptive stepping |
| `atol` | `float` | `1e-4` | Absolute tolerance for adaptive stepping |
| `dt_min` | `float` | `1e-5` | Minimum step size for adaptive stepping |
| `names` | `dict` | `{}` | Alternate method names (e.g., `{"drift": "foo"}`) |
| `logqp` | `bool` | `False` | Calculate KL divergence estimate |
| `extra` | `bool` | `False` | Return additional solver state variables |

### Adjoint-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `adjoint_method` | `str` | Same as `method` | Solver for backward pass |
| `adjoint_adaptive` | `bool` | Same as `adaptive` | Adaptive stepping for backward pass |
| `adjoint_rtol` | `float` | Same as `rtol` | Relative tolerance for backward pass |
| `adjoint_atol` | `float` | Same as `atol` | Absolute tolerance for backward pass |
| `adjoint_params` | `Sequence` | `sde.parameters()` | Parameters to compute gradients for |

Sources: [DOCUMENTATION.md:43-55](), [DOCUMENTATION.md:105-109]()

### BrownianInterval Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `t0` | `float` or `Tensor` | Required | Initial time |
| `t1` | `float` or `Tensor` | Required | Terminal time |
| `size` | `Tuple[int, ...]` | Required | Shape of Brownian samples |
| `dtype` | `torch.dtype` | PyTorch default | Data type of samples |
| `device` | `str` or `torch.device` | CPU | Device for computation |
| `entropy` | `int` | `None` | Random seed for reproducibility |
| `levy_area_approximation` | `str` | `"none"` | Type of Lévy area approximation |
| `dt` | `float` or `Tensor` | Estimated | Expected average solver step size |
| `tol` | `float` or `Tensor` | `0.0` | Brownian motion resolution tolerance |
| `pool_size` | `int` | Default | Size of entropy pool |
| `cache_size` | `int` | Default | Cache size (`None` for unlimited) |
| `halfway_tree` | `bool` | `False` | Use dyadic tree structure |
| `W` | `Tensor` | Generated | Brownian increment over `[t0, t1]` |
| `H` | `Tensor` | Generated | Space-time Lévy area over `[t0, t1]` |

Sources: [DOCUMENTATION.md:183-203]()

## SDE Types and Noise Types

The library supports different SDE interpretations and noise structures through enumerated types:

### SDE Types

| Type | Description | Solver Compatibility |
|------|-------------|---------------------|
| `"ito"` | Itô interpretation | `euler`, `milstein`, `srk` |
| `"stratonovich"` | Stratonovich interpretation | `euler_heun`, `heun`, `midpoint`, `milstein`, `reversible_heun` |

### Noise Types

| Type | Diffusion Shape | Brownian Dimension | Use Case |
|------|----------------|-------------------|----------|
| `"scalar"` | `(batch_size, state_size, 1)` | 1D | Single noise source |
| `"diagonal"` | `(batch_size, state_size)` | `state_size`-D | Independent noise per state |
| `"additive"` | `(batch_size, state_size, brownian_size)` | `brownian_size`-D | State-independent noise |
| `"general"` | `(batch_size, state_size, brownian_size)` | `brownian_size`-D | Full generality |

Sources: [DOCUMENTATION.md:35-41](), [DOCUMENTATION.md:69-85]()

## Available Numerical Methods

```mermaid
graph TB
    subgraph "Itô Solvers"
        EULER["euler"]
        MILSTEIN["milstein"] 
        SRK["srk"]
    end
    
    subgraph "Stratonovich Solvers"
        EULER_HEUN["euler_heun"]
        HEUN["heun"]
        MIDPOINT["midpoint"]
        MILSTEIN_STRAT["milstein"]
        REV_HEUN["reversible_heun"]
        ADJ_REV_HEUN["adjoint_reversible_heun"]
    end
    
    subgraph "Noise Type Restrictions"
        GENERAL_OK["scalar, diagonal, additive, general"]
        NO_GENERAL["scalar, diagonal, additive only"]
    end
    
    EULER --> GENERAL_OK
    EULER_HEUN --> GENERAL_OK
    HEUN --> GENERAL_OK
    MIDPOINT --> GENERAL_OK
    REV_HEUN --> GENERAL_OK
    ADJ_REV_HEUN --> GENERAL_OK
    
    MILSTEIN --> NO_GENERAL
    SRK --> NO_GENERAL
    MILSTEIN_STRAT --> NO_GENERAL
    
    style EULER fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style REV_HEUN fill:#e8f5e8,stroke:#388e3c,stroke-width:2px
    style SRK fill:#fff3e0,stroke:#f57c00,stroke-width:2px
```

### Method Selection Guidelines

| Scenario | Recommended Method | Rationale |
|----------|-------------------|-----------|
| Itô SDE, accuracy priority | `srk` | Highest order method |
| Itô SDE, speed priority | `euler` | Minimal computational cost |
| Stratonovich SDE, training without adjoint | `reversible_heun` | Good speed/accuracy balance |
| Stratonovich SDE, training with adjoint | `reversible_heun` + `adjoint_reversible_heun` | Minimal numerical error |
| General noise, high accuracy needed | `heun` or `midpoint` | Only high-order methods supporting general noise |

Sources: [DOCUMENTATION.md:69-97]()

## Return Value Specifications  

### Standard Integration Returns

```python
# sdeint returns
ys: Tensor  # Shape: (t_size, batch_size, state_size)

# With logqp=True
ys: Tensor, logqp: Tensor  # logqp shape: (t_size-1, batch_size)

# With extra=True  
ys: Tensor, extra_state: Tensor  # extra_state shape depends on solver
```

### Adjoint Integration Returns

```python
# sdeint_adjoint returns (same as sdeint)
ys: Tensor  # Shape: (t_size, batch_size, state_size)
# Gradients computed via backward pass through adjoint SDE
```

Sources: [DOCUMENTATION.md:33](), [DOCUMENTATION.md:123-143]()

---

