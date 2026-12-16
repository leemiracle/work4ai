<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/torchsde · page 4 Advanced Features · fetched 2026-11-24 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [torchsde/_core/adjoint.py](torchsde/_core/adjoint.py)
- [torchsde/_core/adjoint_sde.py](torchsde/_core/adjoint_sde.py)
- [torchsde/_core/sdeint.py](torchsde/_core/sdeint.py)
- [torchsde/types.py](torchsde/types.py)

</details>



This document covers sophisticated features of torchsde designed for research and production use cases requiring memory efficiency, numerical accuracy, and extensibility. These features include adjoint sensitivity analysis for memory-efficient gradient computation, adaptive time-stepping for automatic error control, and custom solver implementation.

For basic SDE integration, see [User Guide](#3). For specific examples of these features in action, see [Examples and Applications](#5).

## Adjoint Methods

Adjoint methods provide memory-efficient gradient computation for training neural SDEs by avoiding the storage of intermediate states during the forward pass. This is particularly important for long time series or large batch sizes where storing the entire trajectory would exceed memory limits.

### Implementation Architecture

The adjoint method implementation centers around the `sdeint_adjoint` function and supporting infrastructure:

```mermaid
graph TB
    subgraph "User Interface"
        SDEINT_ADJ["sdeint_adjoint()"]
    end
    
    subgraph "Autograd Integration"
        ADJ_METHOD["_SdeintAdjointMethod"]
        ADJ_METHOD --> FORWARD["forward()"]  
        ADJ_METHOD --> BACKWARD["backward()"]
    end
    
    subgraph "Adjoint SDE System"
        ADJ_SDE["AdjointSDE"]
        ADJ_SDE --> F_METHODS["f_uncorrected()<br/>f_corrected_default()<br/>f_corrected_diagonal()"]
        ADJ_SDE --> G_METHODS["g_prod()<br/>f_and_g_prod_*()"]
    end
    
    subgraph "Reverse Integration"
        REV_BM["ReverseBrownian"]
        SOLVER_SELECT["methods.select()"]
    end
    
    SDEINT_ADJ --> ADJ_METHOD
    FORWARD --> SOLVER_SELECT
    BACKWARD --> ADJ_SDE
    BACKWARD --> REV_BM
    ADJ_SDE --> VJP["misc.vjp()<br/>misc.jvp()"]
    
    FORWARD -.-> |"Stores: ys, ts, params"| CTX["Context"]
    CTX -.-> BACKWARD
```

Sources: [torchsde/_core/adjoint.py:29-128](), [torchsde/_core/adjoint_sde.py:23-44]()

### Forward Pass Operation

The forward pass executes the SDE integration normally while storing minimal information for the backward pass:

| Component | Purpose | Stored Information |
|-----------|---------|-------------------|
| `y0.detach()` | Break gradient history | Initial state without gradients |
| `extra_solver_state` | Solver-specific state | Method-dependent state variables |
| `adjoint_params` | Parameters requiring gradients | SDE model parameters |

The forward pass returns the integrated solution while preparing for efficient backward computation.

Sources: [torchsde/_core/adjoint.py:32-62]()

### Backward Pass Dynamics

The backward pass constructs and solves an augmented adjoint SDE in reverse time:

```mermaid
graph LR
    subgraph "Augmented State"
        Y["y(t)"]
        ADJ_Y["adj_y(t)"] 
        GRAD_PARAMS["grad_params"]
    end
    
    subgraph "Adjoint SDE Components"
        F_ADJ["f_adjoint = -f + corrections"]
        G_ADJ["g_adjoint computed via VJP"]
    end
    
    subgraph "Correction Terms"
        ITO_CORR["Ito correction:<br/>dg/dy @ g terms"]
        STRAT_CORR["Stratonovich correction:<br/>0.5 * div(g) terms"]
    end
    
    Y --> F_ADJ
    ADJ_Y --> F_ADJ
    ADJ_Y --> G_ADJ
    
    F_ADJ --> ITO_CORR
    F_ADJ --> STRAT_CORR
    
    G_ADJ --> VJP_COMP["Vector-Jacobian Products<br/>via torch.autograd"]
```

Sources: [torchsde/_core/adjoint_sde.py:111-231](), [torchsde/_core/adjoint.py:74-127]()

### Noise Type Specific Implementations

The `AdjointSDE` class provides specialized implementations based on the forward SDE's noise structure:

| Noise Type | Forward Method | Adjoint Method | Correction Required |
|------------|---------------|----------------|-------------------|
| `additive` | `f_uncorrected` | `f_and_g_prod_uncorrected` | No |
| `diagonal` | `f_corrected_diagonal` | `f_and_g_prod_corrected_diagonal` | Yes - simplified |
| `scalar` | `f_corrected_default` | `f_and_g_prod_corrected_default` | Yes - full |
| `general` | `f_corrected_default` | `f_and_g_prod_corrected_default` | Yes - full |

The correction terms handle the difference between Ito and Stratonovich calculus during backward integration.

Sources: [torchsde/_core/adjoint_sde.py:48-68](), [torchsde/_core/adjoint_sde.py:176-217]()

### Usage Patterns

```python
# Basic adjoint usage
ys = sdeint_adjoint(sde, y0, ts, method='euler', adjoint_method='euler')

# Different tolerances for forward/backward passes  
ys = sdeint_adjoint(sde, y0, ts, 
                   rtol=1e-4, atol=1e-5,           # Forward pass
                   adjoint_rtol=1e-3, adjoint_atol=1e-4)  # Backward pass

# Specify parameters for gradient computation
ys = sdeint_adjoint(sde, y0, ts, adjoint_params=tuple(sde.parameters()))
```

Sources: [torchsde/_core/adjoint.py:130-224]()

## Adaptive Stepping

Adaptive stepping automatically adjusts time step sizes during integration to maintain specified error tolerances while maximizing computational efficiency. This feature is available in both `sdeint` and `sdeint_adjoint`.

### Error Control Mechanism

```mermaid
graph TB
    subgraph "Step Size Control"
        CURRENT_DT["Current dt"]
        ERROR_EST["Error Estimate"]
        TOL_CHECK{"Error < Tolerance?"}
        
        CURRENT_DT --> INTEGRATION["Integration Step"]
        INTEGRATION --> ERROR_EST
        ERROR_EST --> TOL_CHECK
    end
    
    subgraph "Accept/Reject Logic"  
        TOL_CHECK -->|"Yes"| ACCEPT["Accept Step"]
        TOL_CHECK -->|"No"| REJECT["Reject Step"]
        
        ACCEPT --> INCREASE_DT["Increase dt<br/>(within limits)"]
        REJECT --> DECREASE_DT["Decrease dt<br/>(above dt_min)"]
    end
    
    subgraph "Tolerance Parameters"
        RTOL["rtol: Relative tolerance"]
        ATOL["atol: Absolute tolerance"]  
        DT_MIN["dt_min: Minimum step size"]
    end
    
    INCREASE_DT --> CURRENT_DT
    DECREASE_DT --> CURRENT_DT
    RTOL --> TOL_CHECK
    ATOL --> TOL_CHECK
    DT_MIN --> DECREASE_DT
```

Sources: [torchsde/_core/sdeint.py:32-42](), [torchsde/_core/adjoint.py:136-143]()

### Configuration Parameters

| Parameter | Purpose | Default | Usage |
|-----------|---------|---------|-------|
| `adaptive` | Enable adaptive stepping | `False` | Forward pass control |
| `rtol` | Relative error tolerance | `1e-5` | Forward pass tolerance |
| `atol` | Absolute error tolerance | `1e-4` | Forward pass tolerance |
| `dt_min` | Minimum allowed step size | `1e-5` | Stability limit |
| `adjoint_adaptive` | Adaptive for backward pass | `False` | Adjoint-specific |
| `adjoint_rtol` | Adjoint relative tolerance | `1e-5` | Backward pass control |
| `adjoint_atol` | Adjoint absolute tolerance | `1e-4` | Backward pass control |

### Method Compatibility

Adaptive stepping support varies by numerical method:

```mermaid
graph LR
    subgraph "Fully Supported"
        EULER["euler"]
        MILSTEIN["milstein"] 
        HEUN["heun"]
    end
    
    subgraph "Limited Support"
        SRK["srk<br/>(Stochastic Runge-Kutta)"]
        MIDPOINT["midpoint"]
    end
    
    subgraph "Warnings Generated"
        EULER_NON_ADD["euler + non-additive noise"]
        REV_HEUN["reversible_heun + adaptive"]
    end
    
    EULER_NON_ADD -.-> WARNING1["Convergence not guaranteed"]
    REV_HEUN -.-> WARNING2["Time step recording limitation"]
```

Sources: [torchsde/_core/sdeint.py:277-279](), [torchsde/_core/adjoint.py:246-257]()

### Practical Considerations

For Euler-Maruyama with non-additive noise, adaptive stepping may not converge to the correct solution. The library issues warnings in such cases:

Sources: [torchsde/_core/sdeint.py:277-279]()

The `reversible_heun` method has limitations with adaptive stepping due to time step recording requirements:

Sources: [torchsde/_core/adjoint.py:243-257]()

## Custom Solvers

The torchsde library provides a framework for implementing custom numerical methods by extending the base solver infrastructure. This allows researchers to implement specialized algorithms for specific SDE types or research applications.

### Solver Architecture

```mermaid
graph TB
    subgraph "Base Infrastructure"
        BASE_SOLVER["BaseSDESolver"]
        BASE_SOLVER --> INIT_STATE["init_extra_solver_state()"]
        BASE_SOLVER --> INTEGRATE["integrate()"]
        BASE_SOLVER --> STEP["step()"]
    end
    
    subgraph "Method Selection"
        METHODS_SELECT["methods.select()"]
        METHODS_SELECT --> SDE_TYPE{"sde_type"}
        METHODS_SELECT --> NOISE_TYPE{"noise_type"}
    end
    
    subgraph "Concrete Solvers"
        EULER_SOLVER["EulerSolver"]
        MILSTEIN_SOLVER["MilsteinSolver"] 
        SRK_SOLVER["SRKSolver"]
        CUSTOM_SOLVER["CustomSolver"]
    end
    
    SDE_TYPE --> EULER_SOLVER
    SDE_TYPE --> MILSTEIN_SOLVER
    SDE_TYPE --> SRK_SOLVER
    SDE_TYPE --> CUSTOM_SOLVER
    
    BASE_SOLVER --> EULER_SOLVER
    BASE_SOLVER --> MILSTEIN_SOLVER
    BASE_SOLVER --> SRK_SOLVER
    BASE_SOLVER --> CUSTOM_SOLVER
```

Sources: [torchsde/_core/sdeint.py:97-107](), [torchsde/_core/adjoint.py:259-269]()

### Solver Registration Process

Custom solvers must be registered with the method selection system to be available through `sdeint` and `sdeint_adjoint`:

| Component | Responsibility | Implementation Required |
|-----------|---------------|------------------------|
| Method constant | Unique identifier | Add to `METHODS` enum |
| Solver class | Numerical implementation | Extend `BaseSDESolver` |
| Registration | Method selection | Add to `methods.select()` dispatch |
| SDE compatibility | Type constraints | Specify supported SDE/noise types |

### Implementation Requirements

Custom solvers must implement the base solver interface for integration with the torchsde framework:

```mermaid
graph LR
    subgraph "Required Methods"
        INIT["init_extra_solver_state()"]
        INTEGRATE["integrate()"]
        STEP["step()"]
    end
    
    subgraph "Optional Enhancements"
        ADAPTIVE["Adaptive stepping support"]
        ADJOINT["Adjoint compatibility"]
        PROD_OPS["Product operations"]
    end
    
    subgraph "Framework Integration"
        ERROR_CONTROL["Error estimation"]
        STATE_MGMT["State management"]
        TYPE_CHECKS["Type validation"]
    end
    
    INIT --> STATE_MGMT
    INTEGRATE --> ERROR_CONTROL
    STEP --> ADAPTIVE
    
    ADAPTIVE --> ADJOINT
    PROD_OPS --> ADJOINT
```

### Extension Points

The framework provides several extension points for custom solver development:

| Extension Point | Use Case | Implementation Notes |
|----------------|----------|---------------------|
| Error estimation | Adaptive stepping | Must return error estimates |
| Product operations | Memory efficiency | Support `g_prod` interface |
| Extra solver state | Stateful methods | Handle auxiliary variables |
| Adjoint support | Gradient computation | Ensure reversibility |

Sources: [torchsde/_core/sdeint.py:108-111](), [torchsde/_core/adjoint.py:94-96]()

Custom solvers integrate with the existing tolerance and adaptive stepping infrastructure automatically once the base interface is properly implemented.

Sources: [torchsde/_core/sdeint.py:98-107](), [torchsde/_core/adjoint.py:83-93]()

---

