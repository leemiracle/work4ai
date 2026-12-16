<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 6 Control and Analysis · fetched 2026-11-13 -->

# Control and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/lti_system.py](examples/cylinder/lti_system.py)
- [examples/cylinder/pd-control.py](examples/cylinder/pd-control.py)
- [examples/cylinder/pd-phase-sweep.py](examples/cylinder/pd-phase-sweep.py)
- [examples/cylinder/run-transient.py](examples/cylinder/run-transient.py)
- [examples/cylinder/stability.py](examples/cylinder/stability.py)

</details>



This document covers HydroGym's capabilities for designing control systems and performing stability analysis of fluid flows. The framework provides tools for implementing feedback controllers, computing linear stability properties, and analyzing the dynamics of flow systems around base states.

For basic simulation workflows without control or analysis, see [Core Architecture](#2). For reinforcement learning applications that use control as part of the learning process, see [Reinforcement Learning Integration](#5).

## Overview

HydroGym provides a comprehensive suite of tools for control system design and linear stability analysis of fluid flows. The framework integrates classical control theory with modern computational fluid dynamics, enabling users to:

- Design and implement feedback controllers for flow control applications
- Perform linear stability analysis using Arnoldi/Krylov methods
- Linearize the Navier-Stokes equations around base flows
- Construct linear time-invariant (LTI) system representations
- Analyze the controllability and observability of flow systems

The control and analysis capabilities are built on top of the core simulation framework and integrate seamlessly with the transient solvers and flow environments.

## Control System Architecture

The control system implementation in HydroGym follows a modular design that separates controller logic from the underlying fluid dynamics simulation. Controllers are integrated into the simulation loop through the callback mechanism and can access flow observations to compute control inputs.

### Control System Components

```mermaid
graph TB
    subgraph "Flow Environment"
        FlowConfig["FlowConfig<br/>(Cylinder, Pinball, etc.)"]
        Observations["get_observations()<br/>Forces, Pressures"]
        Control["set_control()<br/>Actuator Commands"]
    end
    
    subgraph "Control Logic"
        PDController["PDController<br/>Proportional-Derivative"]
        CustomController["controller(t, obs)<br/>User-defined Function"]
        FilterTypes["Filter Types<br/>bilinear, backward_euler"]
    end
    
    subgraph "Integration Framework"
        IntegrateFunc["integrate()<br/>Main Simulation Loop"]
        Callbacks["CallbackBase<br/>Monitoring System"]
        TimeStep["dt<br/>Control Update Rate"]
    end
    
    subgraph "Actuator Dynamics"
        DampedActuator["DampedActuator<br/>Physical Actuator Model"]
        ActuatorFiltering["N Parameter<br/>Filter Coefficient"]
    end
    
    FlowConfig --> Observations
    Observations --> PDController
    Observations --> CustomController
    
    PDController --> Control
    CustomController --> Control
    Control --> FlowConfig
    
    PDController --> FilterTypes
    PDController --> DampedActuator
    DampedActuator --> ActuatorFiltering
    
    IntegrateFunc --> CustomController
    IntegrateFunc --> Callbacks
    TimeStep --> PDController
    
    style PDController fill:#f9f9f9
    style IntegrateFunc fill:#f9f9f9
    style FlowConfig fill:#f9f9f9
```

The control system operates through several key interfaces:

- **Observation Interface**: Flow environments provide observations through `get_observations()` methods that return force coefficients, pressure measurements, or other sensor data
- **Control Interface**: Controllers send commands through `set_control()` methods that apply boundary conditions or body forces
- **Integration Framework**: The `integrate()` function accepts a `controller` parameter that defines the control law as a function of time and observations

Sources: [examples/cylinder/pd-control.py:1-112](), [examples/cylinder/pd-phase-sweep.py:1-96]()

### Controller Implementation

The `PDController` class implements proportional-derivative control with configurable filtering for physical realism. The controller maintains internal state for derivative estimation and applies digital filters to prevent high-frequency noise amplification.

| Parameter | Description | Default |
|-----------|-------------|---------|
| `kp` | Proportional gain | - |
| `kd` | Derivative gain | - |
| `dt` | Control timestep | - |
| `filter_type` | Digital filter type | `"bilinear"` |
| `N` | Filter coefficient | 20 |

The controller integrates with the simulation through a user-defined controller function that receives time and observations and returns control commands:

```python
def controller(t, obs):
    if t < activation_time:
        return 0.0
    return pd_controller(t, obs)
```

Sources: [examples/cylinder/pd-control.py:69-83](), [examples/cylinder/pd-phase-sweep.py:75-85]()

## Stability Analysis Framework

HydroGym provides comprehensive linear stability analysis capabilities built on the SLEPc eigenvalue solver library. The stability analysis tools can compute both direct and adjoint eigenmodes of the linearized Navier-Stokes operator around steady or time-periodic base flows.

### Stability Analysis Workflow

```mermaid
graph TD
    subgraph "Base Flow Computation"
        FlowInit["Flow Configuration<br/>Cylinder, Pinball, etc."]
        NewtonSolver["NewtonSolver<br/>Steady-state Solution"]
        BaseFlow["Base Flow qB<br/>Steady Solution"]
    end
    
    subgraph "Linearization"
        Jacobian["Jacobian Matrix J<br/>∂F/∂q around qB"]
        LinearOperator["Linear Operator<br/>Eigenvalue Problem"]
        ShiftInvert["Shift-Invert<br/>σ-shift Parameter"]
    end
    
    subgraph "Eigenvalue Computation"
        ArnoldiMethod["Arnoldi/Krylov<br/>Iterative Method"]
        KrylovDim["Krylov Dimension<br/>m Parameter"]
        Tolerance["Convergence Tolerance<br/>tol Parameter"]
        SchurRestart["Krylov-Schur<br/>Restart Option"]
    end
    
    subgraph "Results"
        Eigenvalues["Eigenvalues λ<br/>Growth Rates + Frequencies"]
        DirectModes["Direct Eigenmodes<br/>Velocity/Pressure Fields"]
        AdjointModes["Adjoint Eigenmodes<br/>Sensitivity Fields"]
        Residuals["Residual Norms<br/>Convergence Quality"]
    end
    
    FlowInit --> NewtonSolver
    NewtonSolver --> BaseFlow
    BaseFlow --> Jacobian
    Jacobian --> LinearOperator
    ShiftInvert --> LinearOperator
    
    LinearOperator --> ArnoldiMethod
    KrylovDim --> ArnoldiMethod
    Tolerance --> ArnoldiMethod
    SchurRestart --> ArnoldiMethod
    
    ArnoldiMethod --> Eigenvalues
    ArnoldiMethod --> DirectModes
    ArnoldiMethod --> AdjointModes
    ArnoldiMethod --> Residuals
    
    style NewtonSolver fill:#f9f9f9
    style ArnoldiMethod fill:#f9f9f9
    style Eigenvalues fill:#f9f9f9
```

The stability analysis is performed through the `stability_analysis()` utility function, which encapsulates the complex eigenvalue computation process. The function supports both direct and adjoint mode computation with configurable numerical parameters.

Sources: [examples/cylinder/stability.py:121-145]()

### Stability Analysis Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|---------------|
| `sigma` | Spectral shift for shift-invert | `0.0 + 0.0j` |
| `m` | Krylov subspace dimension | 50-200 |
| `tol` | Eigenvalue convergence tolerance | `1e-10` |
| `schur_restart` | Enable Krylov-Schur restart | `False` |
| `adjoint` | Compute adjoint modes | `True` |

The shift-invert method with parameter `sigma` allows targeting specific regions of the spectrum. For stability analysis, `sigma=0` focuses on eigenvalues near the imaginary axis, which determine linear stability.

Sources: [examples/cylinder/stability.py:49-53](), [examples/cylinder/stability.py:122-123]()

## Linearization and LTI System Construction

HydroGym provides tools for constructing linear time-invariant (LTI) system representations from nonlinear flow configurations. This capability enables the application of classical linear control theory to fluid systems.

### Linearization Process

```mermaid
graph TB
    subgraph "Nonlinear System"
        NSEquations["Navier-Stokes Equations<br/>F(q, u, t) = 0"]
        BaseFlow["Base Flow qB<br/>F(qB, 0, ∞) = 0"]
        Perturbations["Perturbations q'<br/>q = qB + q'"]
    end
    
    subgraph "Automatic Differentiation"
        VariationalForm["Variational Form F<br/>Weak Form of NS"]
        Jacobian["Jacobian J = ∂F/∂q<br/>Automatic Differentiation"]
        ControlDerivative["Control Matrix ∂F/∂u<br/>Actuation Influence"]
    end
    
    subgraph "LTI Construction"
        LinearSystem["Linear System<br/>J·q' = B·u"]
        StateMatrix["State Matrix A<br/>A = -J⁻¹"]
        ControlMatrix["Control Matrix B<br/>B = -J⁻¹·∂F/∂u"]
        OutputMatrix["Output Matrix C<br/>y = C·q'"]
    end
    
    subgraph "Control Applications"
        ControllabilityAnalysis["Controllability<br/>rank([B AB A²B ...])"]
        ObservabilityAnalysis["Observability<br/>rank([C; CA; CA²; ...])"]
        ControllerDesign["Controller Design<br/>LQR, H∞, etc."]
    end
    
    NSEquations --> BaseFlow
    BaseFlow --> Perturbations
    NSEquations --> VariationalForm
    VariationalForm --> Jacobian
    VariationalForm --> ControlDerivative
    
    Jacobian --> LinearSystem
    ControlDerivative --> LinearSystem
    LinearSystem --> StateMatrix
    LinearSystem --> ControlMatrix
    LinearSystem --> OutputMatrix
    
    StateMatrix --> ControllabilityAnalysis
    ControlMatrix --> ControllabilityAnalysis
    OutputMatrix --> ObservabilityAnalysis
    StateMatrix --> ObservabilityAnalysis
    
    ControllabilityAnalysis --> ControllerDesign
    ObservabilityAnalysis --> ControllerDesign
    
    style Jacobian fill:#f9f9f9
    style LinearSystem fill:#f9f9f9
    style ControllerDesign fill:#f9f9f9
```

The linearization process uses Firedrake's automatic differentiation capabilities to compute exact Jacobians of the nonlinear system. The `fd.derivative()` function computes symbolic derivatives of the variational form, enabling precise linearization around arbitrary base flows.

Sources: [examples/cylinder/lti_system.py:44-45]()

### Control Vector Construction

The control influence on the linearized system is computed through the "lifting" procedure, which solves an inhomogeneous linear system to determine how control inputs affect the flow field:

```python
# Linearize boundary conditions for control
flow.linearize_bcs(mixed=True)
flow.set_control([1.0])
bcs = flow.collect_bcs()

# Solve for control influence field
qC = fd.Function(flow.mixed_space, name="qC")
fd.solve(J == zero, qC, bcs=bcs)
```

This approach follows the methodology of Barbagallo et al. (2009) for constructing LTI representations of fluid systems with boundary control.

Sources: [examples/cylinder/lti_system.py:47-55]()

## Integration with Simulation Framework

The control and analysis tools integrate seamlessly with HydroGym's core simulation framework through several key interfaces:

### Control Integration

Controllers are integrated into the simulation loop through the `controller` parameter of the `integrate()` function. The controller function receives the current time and flow observations and returns control commands that are applied as boundary conditions or body forces.

### Analysis Integration

Stability analysis tools work with any flow configuration that implements the `PDEBase` interface. The analysis functions automatically extract the necessary linear operators and boundary conditions from the flow configuration, enabling analysis of arbitrary flow problems.

### Callback System Integration

Both control and analysis workflows make extensive use of the callback system for monitoring, logging, and checkpointing. Custom callbacks can be implemented to track control performance, eigenvalue convergence, or other analysis metrics.

Sources: [examples/cylinder/pd-control.py:86-93](), [examples/cylinder/stability.py:121-145]()

---

