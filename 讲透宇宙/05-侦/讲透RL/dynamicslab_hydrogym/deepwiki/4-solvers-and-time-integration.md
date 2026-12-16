<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 4 Solvers and Time Integration · fetched 2026-11-13 -->

# Solvers and Time Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo/run-transient.py](examples/demo/run-transient.py)
- [hydrogym/firedrake/solvers/__init__.py](hydrogym/firedrake/solvers/__init__.py)
- [hydrogym/firedrake/solvers/base.py](hydrogym/firedrake/solvers/base.py)
- [hydrogym/firedrake/solvers/bdf_ext.py](hydrogym/firedrake/solvers/bdf_ext.py)
- [hydrogym/firedrake/solvers/integrate.py](hydrogym/firedrake/solvers/integrate.py)
- [test/test_cyl.py](test/test_cyl.py)

</details>



This document provides a comprehensive guide to the numerical methods, time integration schemes, and solver configurations available in HydroGym. It covers the solver architecture, BDF-based time integration methods, steady-state Newton-Raphson solvers, and the high-level integration interface.

For information about specific flow environments and their physics, see [Flow Environments](#3). For details about the abstract solver interfaces, see [Abstract Base Classes](#2.1). For reinforcement learning applications using these solvers, see [Reinforcement Learning Integration](#5).

## Solver Architecture Overview

HydroGym's solver system is built on a hierarchical architecture that separates concerns between abstract interfaces, mathematical methods, and implementation details.

### Solver Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        TransientSolver["TransientSolver<br/>(hydrogym.core)"]
        NavierStokesTransientSolver["NavierStokesTransientSolver<br/>(base.py)"]
    end
    
    subgraph "Concrete Implementations"
        SemiImplicitBDF["SemiImplicitBDF<br/>(bdf_ext.py)"]
        LinearizedBDF["LinearizedBDF<br/>(bdf_ext.py)"]
        NewtonSolver["NewtonSolver<br/>(base.py)"]
    end
    
    subgraph "High-Level Interface"
        IntegrateFunc["integrate()<br/>(integrate.py)"]
        MethodDict["METHODS dictionary<br/>{'BDF': SemiImplicitBDF,<br/> 'LinearizedBDF': LinearizedBDF}"]
    end
    
    subgraph "Supporting Components"
        Stabilization["ns_stabilization<br/>(stabilization.py)"]
        FlowConfig["FlowConfig<br/>(flow.py)"]
    end
    
    TransientSolver <|-- NavierStokesTransientSolver
    NavierStokesTransientSolver <|-- SemiImplicitBDF
    SemiImplicitBDF <|-- LinearizedBDF
    
    IntegrateFunc --> MethodDict
    MethodDict --> SemiImplicitBDF
    MethodDict --> LinearizedBDF
    
    SemiImplicitBDF --> Stabilization
    LinearizedBDF --> Stabilization
    NewtonSolver --> Stabilization
    
    SemiImplicitBDF --> FlowConfig
    LinearizedBDF --> FlowConfig
    NewtonSolver --> FlowConfig
```

**Sources**: [hydrogym/firedrake/solvers/base.py:67-94](), [hydrogym/firedrake/solvers/bdf_ext.py:26-51](), [hydrogym/firedrake/solvers/bdf_ext.py:173-181](), [hydrogym/firedrake/solvers/integrate.py:5-8]()

### Solver Selection and Configuration

The solver system provides multiple entry points depending on the use case:

| Solver Class | Purpose | Key Features |
|--------------|---------|-------------|
| `SemiImplicitBDF` | General transient simulation | BDF1-3 schemes, stabilization, Schur complement preconditioning |
| `LinearizedBDF` | Linearized dynamics around base flow | Inherits from `SemiImplicitBDF`, linearization around steady state |
| `NewtonSolver` | Steady-state computation | Newton-Raphson iteration, stabilization options |
| `integrate()` | High-level interface | Method selection, callback system, controller integration |

**Sources**: [hydrogym/firedrake/solvers/bdf_ext.py:26-51](), [hydrogym/firedrake/solvers/bdf_ext.py:173-181](), [hydrogym/firedrake/solvers/base.py:14-46](), [hydrogym/firedrake/solvers/integrate.py:11-22]()

## Time Integration Methods

HydroGym implements Backward Differentiation Formula (BDF) schemes with extrapolation for efficient time integration of the Navier-Stokes equations.

### BDF/EXT Implementation

```mermaid
graph LR
    subgraph "BDF Coefficients"
        AlphaBDF["_alpha_BDF<br/>[1.0, 3/2, 11/6]"]
        BetaBDF["_beta_BDF<br/>[[1.0], [2.0, -1/2], [3.0, -3/2, 1/3]]"]
        BetaEXT["_beta_EXT<br/>[[1.0], [2.0, -1.0], [3.0, -3.0, 1.0]]"]
    end
    
    subgraph "Time Stepping Process"
        PrevSolutions["u_prev[0:k]<br/>Previous k solutions"]
        Extrapolation["w = Σ β_EXT * u_prev<br/>Wind estimate"]
        BDFDerivative["u_t = (α*u - Σ β_BDF * u_prev) / dt<br/>Time derivative"]
        WeakForm["Semi-implicit weak form<br/>u_t + w·∇u + ∇·σ = f"]
    end
    
    subgraph "Solver Configuration"
        StartupSolvers["startup_solvers[0:k-1]<br/>Lower-order schemes"]
        MainSolver["petsc_solver<br/>Full-order scheme"]
        SchurPC["Schur complement<br/>preconditioner"]
    end
    
    AlphaBDF --> BDFDerivative
    BetaBDF --> BDFDerivative
    BetaEXT --> Extrapolation
    
    PrevSolutions --> Extrapolation
    PrevSolutions --> BDFDerivative
    
    Extrapolation --> WeakForm
    BDFDerivative --> WeakForm
    
    StartupSolvers --> MainSolver
    WeakForm --> SchurPC
```

**Sources**: [hydrogym/firedrake/solvers/bdf_ext.py:13-23](), [hydrogym/firedrake/solvers/bdf_ext.py:117-141](), [hydrogym/firedrake/solvers/bdf_ext.py:152-170]()

### SemiImplicitBDF Configuration

The `SemiImplicitBDF` solver supports orders 1-3 and various stabilization methods:

```python
# Example from test_cyl.py
solver = hgym.SemiImplicitBDF(flow, dt=dt, order=3, stabilization="default")
```

Key parameters:
- `order`: BDF scheme order (1, 2, or 3)
- `dt`: Time step size
- `stabilization`: Stabilization method ("none", "gls", "supg", "default")
- `rtol`: Krylov solver relative tolerance (default 1e-6)

**Sources**: [hydrogym/firedrake/solvers/bdf_ext.py:28-50](), [test/test_cyl.py:34-42]()

### LinearizedBDF for Stability Analysis

`LinearizedBDF` extends `SemiImplicitBDF` for computing linearized dynamics around a base flow:

```python
# Typical usage pattern
flow = hgym.Cylinder(mesh="medium")
solver = hgym.NewtonSolver(flow)
qB = solver.solve()  # Base flow
linear_solver = hgym.LinearizedBDF(flow, dt=dt, qB=qB)
```

The linearized weak form becomes:
```
u_t + uB·∇u + u·∇uB + ∇·σ(u,p) = f
```

**Sources**: [hydrogym/firedrake/solvers/bdf_ext.py:173-218](), [test/test_cyl.py:106-114]()

## Steady-State Solvers

### NewtonSolver Implementation

The `NewtonSolver` class provides Newton-Raphson iteration for computing steady-state solutions:

```mermaid
graph TB
    subgraph "Newton-Raphson Process"
        InitialGuess["Initial guess q₀"]
        ResidualForm["F(q) = steady_form(q)<br/>Nonlinear residual"]
        Jacobian["J = ∂F/∂q<br/>Automatic differentiation"]
        LinearSolve["Solve J·δq = -F"]
        Update["q ← q + δq"]
        Converged{"Converged?"}
    end
    
    subgraph "Stabilization"
        StabType["stabilization_type<br/>(from ns_stabilization)"]
        StabForm["stab.stabilize(F)<br/>Modified residual"]
    end
    
    InitialGuess --> ResidualForm
    ResidualForm --> StabType
    StabType --> StabForm
    StabForm --> Jacobian
    Jacobian --> LinearSolve
    LinearSolve --> Update
    Update --> Converged
    Converged -->|No| ResidualForm
    Converged -->|Yes| InitialGuess
```

**Sources**: [hydrogym/firedrake/solvers/base.py:30-46](), [hydrogym/firedrake/solvers/base.py:48-64]()

### Solver Parameters

The `NewtonSolver` accepts custom PETSc solver parameters:

```python
solver_params = {
    "snes_type": "newtonls",
    "snes_linesearch_type": "bt",
    "snes_rtol": 1e-8,
    "ksp_type": "fgmres",
    "pc_type": "lu"
}
solver = hgym.NewtonSolver(flow, solver_parameters=solver_params)
```

**Sources**: [hydrogym/firedrake/solvers/base.py:16-23](), [hydrogym/firedrake/solvers/base.py:42-44]()

## High-Level Integration Interface

### integrate() Function

The `integrate()` function provides a unified interface for time integration with callbacks and control:

```mermaid
graph TB
    subgraph "Function Signature"
        IntegrateFunc["integrate(flow, t_span, dt, method='BDF', callbacks=[], controller=None, **options)"]
    end
    
    subgraph "Method Selection"
        MethodCheck{"method in METHODS?"}
        BDFMethod["method='BDF'<br/>→ SemiImplicitBDF"]
        LinearizedMethod["method='LinearizedBDF'<br/>→ LinearizedBDF"]
        Error["ValueError: Invalid method"]
    end
    
    subgraph "Solver Execution"
        SolverInit["solver = METHODS[method](flow, dt, **options)"]
        SolverRun["solver.solve(t_span, callbacks, controller)"]
        FlowReturn["Return final flow state"]
    end
    
    IntegrateFunc --> MethodCheck
    MethodCheck -->|Valid| BDFMethod
    MethodCheck -->|Valid| LinearizedMethod
    MethodCheck -->|Invalid| Error
    
    BDFMethod --> SolverInit
    LinearizedMethod --> SolverInit
    SolverInit --> SolverRun
    SolverRun --> FlowReturn
```

**Sources**: [hydrogym/firedrake/solvers/integrate.py:11-22](), [hydrogym/firedrake/solvers/integrate.py:5-8]()

### Usage Examples

Basic transient simulation:
```python
# From run-transient.py
hgym.integrate(flow, t_span=(0, Tf), dt=dt, callbacks=callbacks)
```

With controller:
```python
# From test_cyl.py
def controller(t, obs):
    return pd_controller(t, obs) if t > tf/2 else 0.0

hgym.integrate(flow, t_span=(0, tf), dt=dt, controller=controller)
```

**Sources**: [examples/demo/run-transient.py:47-54](), [test/test_cyl.py:77-82]()

## Solver Configuration and Parameters

### Schur Complement Preconditioning

The BDF solvers use a Schur complement preconditioner for the mixed velocity-pressure system:

```python
solver_parameters = {
    "ksp_type": "fgmres",
    "ksp_rtol": self.ksp_rtol,
    "pc_type": "fieldsplit",
    "pc_fieldsplit_type": "schur",
    "pc_fieldsplit_schur_fact_type": "full",
    "pc_fieldsplit_schur_precondition": "selfp",
    "fieldsplit_0_ksp_type": "preonly",  # inv(A)
    "fieldsplit_1_ksp_type": "preonly",  # inv(S)
    "fieldsplit_1_pc_type": "hypre",
}
```

**Sources**: [hydrogym/firedrake/solvers/bdf_ext.py:83-98]()

### Stabilization Options

| Stabilization | Description | Typical Use Cases |
|---------------|-------------|-------------------|
| `"none"` | No stabilization | Well-resolved meshes, low Reynolds numbers |
| `"gls"` | Galerkin Least Squares | General purpose, convection-dominated flows |
| `"supg"` | Streamline-Upwind Petrov-Galerkin | High Reynolds number flows |
| `"default"` | Flow-specific default | Automatically selected based on `flow.DEFAULT_STABILIZATION` |

**Sources**: [hydrogym/firedrake/solvers/bdf_ext.py:40-47](), [hydrogym/firedrake/solvers/base.py:25-28]()

### Time Step Selection

Typical time step guidelines:

| Flow Type | Reynolds Number | Suggested dt | CFL Considerations |
|-----------|-----------------|--------------|-------------------|
| Cylinder | Re < 200 | 0.01 - 0.1 | Based on vortex shedding frequency |
| Cavity | Re < 1000 | 0.001 - 0.01 | Small dt for boundary layer resolution |
| Pinball | Re = 30-200 | 0.01 - 0.05 | Multiple cylinder interactions |

**Sources**: [test/test_cyl.py:29-49](), [examples/demo/run-transient.py:17-18]()

---

