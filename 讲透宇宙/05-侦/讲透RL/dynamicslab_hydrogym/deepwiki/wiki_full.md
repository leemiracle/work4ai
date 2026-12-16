# Page: HydroGym Overview

# HydroGym Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [README.md](README.md)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [hydrogym/__init__.py](hydrogym/__init__.py)
- [hydrogym/firedrake/envs/cavity/fine.msh](hydrogym/firedrake/envs/cavity/fine.msh)
- [hydrogym/firedrake/envs/cavity/medium.msh](hydrogym/firedrake/envs/cavity/medium.msh)
- [hydrogym/firedrake/envs/cylinder/fine.msh](hydrogym/firedrake/envs/cylinder/fine.msh)
- [hydrogym/firedrake/envs/cylinder/medium.msh](hydrogym/firedrake/envs/cylinder/medium.msh)
- [hydrogym/firedrake/envs/pinball/fine.msh](hydrogym/firedrake/envs/pinball/fine.msh)
- [hydrogym/firedrake/envs/pinball/medium.msh](hydrogym/firedrake/envs/pinball/medium.msh)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides a comprehensive overview of HydroGym, an open-source reinforcement learning benchmarking environment for fluid dynamics. It covers the framework's architecture, core components, and integration patterns that enable researchers to apply machine learning techniques to computational fluid dynamics problems. 

For detailed implementation of specific flow environments, see [Flow Environments](#3). For solver configuration and numerical methods, see [Solvers and Time Integration](#4). For reinforcement learning training workflows, see [Reinforcement Learning Integration](#5).

## What is HydroGym

HydroGym is a Python framework designed to bridge computational fluid dynamics (CFD) with reinforcement learning and control theory. It provides a standardized interface for fluid control problems while maintaining compatibility with popular machine learning libraries and distributed computing frameworks.

### Key Features

HydroGym offers a **hierarchical design** that accommodates users at different levels of abstraction:

- **High-level**: `FlowEnv` classes implementing the OpenAI `gym.Env` interface for reinforcement learning
- **Intermediate**: Traditional CFD interface through `FlowConfig` and `TransientSolver` classes  
- **Low-level**: Direct access to linearized operators and sparse matrices for advanced analysis

The framework emphasizes **scalability** through Ray-based distributed computing and **modularity** through abstract base classes that separate interface definitions from solver implementations.

**Sources:** [README.md:19-31](), [pyproject.toml:12]()

## Overall System Architecture

The following diagram illustrates HydroGym's layered architecture, showing how different user types interact with the system through various abstraction levels:

### System Architecture Overview

```mermaid
graph TB
    subgraph "User Interfaces"
        RLUser["RL Researcher"]
        CFDUser["CFD Researcher"]
        DevUser["Developer"]
    end
    
    subgraph "High-Level APIs"
        FlowEnv["FlowEnv<br/>(OpenAI Gym Interface)"]
        IntegrateFunc["integrate()<br/>(High-level Integration)"]
    end
    
    subgraph "Core Framework (hydrogym.core)"
        PDEBase["PDEBase<br/>(Abstract PDE Interface)"]
        TransientSolver["TransientSolver<br/>(Time-stepping Base)"]
        CallbackBase["CallbackBase<br/>(Monitoring/Logging)"]
    end
    
    subgraph "Firedrake Implementation (hydrogym.firedrake)"
        FlowConfig["FlowConfig<br/>(Navier-Stokes Implementation)"]
        BDFSolvers["BDF Solvers<br/>(SemiImplicitBDF, LinearizedBDF)"]
        FlowEnvironments["Flow Environments<br/>(Cylinder, Pinball, Cavity, Step)"]
    end
    
    subgraph "External Dependencies"
        Ray["Ray<br/>(Distributed Computing)"]
        Firedrake["Firedrake<br/>(Finite Element Library)"]
        OpenAIGym["OpenAI Gym<br/>(RL Interface Standard)"]
    end
    
    RLUser --> FlowEnv
    CFDUser --> IntegrateFunc
    DevUser --> PDEBase
    
    FlowEnv --> PDEBase
    IntegrateFunc --> TransientSolver
    
    PDEBase <--> FlowConfig
    TransientSolver <--> BDFSolvers
    CallbackBase --> FlowConfig
    
    FlowConfig --> FlowEnvironments
    FlowConfig --> Firedrake
    BDFSolvers --> Firedrake
    
    FlowEnv --> Ray
    FlowEnv --> OpenAIGym
```

**Sources:** [hydrogym/__init__.py:1-2](), [README.md:25-31]()

## Code Entity Mapping

The following diagram maps the conceptual architecture to specific Python classes and modules in the codebase:

### Core Class Hierarchy

```mermaid
graph TD
    subgraph "hydrogym.core"
        PDEBase_class["PDEBase<br/>(Abstract Base Class)"]
        TransientSolver_class["TransientSolver<br/>(Abstract Time Integration)"]
        CallbackBase_class["CallbackBase<br/>(Abstract Callback Interface)"]
        FlowEnv_class["FlowEnv<br/>(Gym Environment Wrapper)"]
    end
    
    subgraph "hydrogym.firedrake"
        FlowConfig_class["FlowConfig<br/>(Firedrake PDE Implementation)"]
        SemiImplicitBDF_class["SemiImplicitBDF<br/>(BDF Time Integration)"]
        LinearizedBDF_class["LinearizedBDF<br/>(Linearized BDF Solver)"]
    end
    
    subgraph "hydrogym.firedrake.envs"
        Cylinder_class["Cylinder<br/>(Flow Around Cylinder)"]
        Pinball_class["Pinball<br/>(Three-Cylinder Configuration)"]
        Cavity_class["Cavity<br/>(Lid-Driven Cavity)"]
        Step_class["Step<br/>(Backwards-Facing Step)"]
    end
    
    subgraph "hydrogym.distributed"
        DistributedEnv["Distributed Training<br/>(Ray Integration)"]
    end
    
    PDEBase_class <|-- FlowConfig_class
    TransientSolver_class <|-- SemiImplicitBDF_class
    SemiImplicitBDF_class <|-- LinearizedBDF_class
    
    FlowConfig_class <|-- Cylinder_class
    FlowConfig_class <|-- Pinball_class
    FlowConfig_class <|-- Cavity_class
    FlowConfig_class <|-- Step_class
    
    FlowEnv_class --> PDEBase_class
    FlowEnv_class --> DistributedEnv
    
    CallbackBase_class --> FlowConfig_class
```

**Sources:** [hydrogym/__init__.py:2]()

## Flow Environment Ecosystem

HydroGym provides several canonical fluid dynamics problems as standardized environments. Each environment represents a different class of flow physics and control challenges:

### Available Flow Configurations

| Environment | Reynolds Number | Physics | Control Mechanism | Key Applications |
|-------------|----------------|---------|-------------------|------------------|
| `Cylinder` | Re=100 | Periodic vortex shedding | Cylinder rotation | Wake stabilization, drag reduction |
| `Pinball` | Re=130 | Chaotic dynamics | Multi-cylinder rotation | Complex flow control, chaos suppression |
| `Cavity` | Re=7500 | Boundary layer separation | Wall actuation | Noise amplification, stability analysis |
| `Step` | Re=600 | Flow separation/reattachment | Wall suction/blowing | Separation control, turbulence |

### Flow Environment Architecture

```mermaid
graph LR
    subgraph "Environment Types"
        Cylinder_env["Cylinder<br/>(Periodic Wake)"]
        Pinball_env["Pinball<br/>(Chaotic Flow)"] 
        Cavity_env["Cavity<br/>(High-Re Separation)"]
        Step_env["Step<br/>(Reattachment Flow)"]
    end
    
    subgraph "Control Mechanisms"
        RotaryControl["Cylinder Rotation<br/>(Angular Velocity)"]
        WallActuation["Wall Actuation<br/>(Suction/Blowing)"]
        MultiActuator["Multi-Point Control<br/>(Multiple Inputs)"]
    end
    
    subgraph "Observations"
        ForceCoeffs["Force Coefficients<br/>(CL, CD)"]
        WallStress["Wall Stress<br/>(Pressure, Shear)"]
        Probes["Field Probes<br/>(Pressure, Velocity)"]
    end
    
    subgraph "Computational Meshes"
        CoarseMesh["coarse.msh"]
        MediumMesh["medium.msh"] 
        FineMesh["fine.msh"]
    end
    
    Cylinder_env --> RotaryControl
    Pinball_env --> MultiActuator
    Cavity_env --> WallActuation
    Step_env --> WallActuation
    
    Cylinder_env --> ForceCoeffs
    Pinball_env --> ForceCoeffs
    Cavity_env --> WallStress
    Step_env --> WallStress
    
    Cylinder_env --> MediumMesh
    Pinball_env --> MediumMesh
    Cavity_env --> MediumMesh
    Step_env --> CoarseMesh
```

**Sources:** [README.md:100-107](), [hydrogym/firedrake/envs/cylinder/medium.msh:1](), [hydrogym/firedrake/envs/pinball/medium.msh:1](), [hydrogym/firedrake/envs/cavity/medium.msh:1]()

## Reinforcement Learning Integration

HydroGym integrates with the reinforcement learning ecosystem through standardized interfaces and distributed computing capabilities:

### RL Integration Pattern

```mermaid
graph TB
    subgraph "RL Framework Stack"
        RLAgent["RL Agent<br/>(PPO, SAC, etc.)"]
        RayRLLib["Ray RLLib<br/>(Distributed Training)"]
        OpenAIGym["OpenAI Gym<br/>(Environment API)"]
    end
    
    subgraph "HydroGym RL Bridge"
        FlowEnv_rl["FlowEnv<br/>(gym.Env Implementation)"]
        EnvConfig["env_config<br/>(Configuration Dictionary)"]
    end
    
    subgraph "Fluid Simulation Backend"
        FlowType["Flow Configuration<br/>(Cylinder, Pinball, etc.)"]
        SolverConfig["Solver Configuration<br/>(BDF Methods, Stabilization)"]
        CallbackSystem["Callback System<br/>(Logging, Checkpointing)"]
    end
    
    subgraph "Distributed Infrastructure"
        RayCluster["Ray Cluster<br/>(Head + Worker Nodes)"]
        CPUResources["CPU Resources<br/>(Parallel Environment Instances)"]
    end
    
    RLAgent <--> RayRLLib
    RayRLLib <--> OpenAIGym
    OpenAIGym <--> FlowEnv_rl
    
    FlowEnv_rl --> EnvConfig
    EnvConfig --> FlowType
    EnvConfig --> SolverConfig
    EnvConfig --> CallbackSystem
    
    RayRLLib <--> RayCluster
    RayCluster --> CPUResources
    
    FlowEnv_rl -.->|"Observations<br/>(Forces, Pressures)"| RLAgent
    RLAgent -.->|"Actions<br/>(Control Inputs)"| FlowEnv_rl
```

**Sources:** [README.md:30](), [docs/user_docs/ray.rst:1-45]()

## Installation and Dependencies

HydroGym is designed with a modular dependency structure that separates core functionality from solver backends:

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core Dependencies (PyPI)"
        CorePkg["hydrogym<br/>(pip install hydrogym)"]
        Control["control ^0.9.2<br/>(Control Systems)"]
        Gym["gym ^0.26.2<br/>(RL Interface)"]
        Torch["torch ^2.0<br/>(Neural Networks)"]
        Gmsh["gmsh ^4.11.1<br/>(Mesh Generation)"]
    end
    
    subgraph "Solver Backend (Separate Install)"
        Firedrake["Firedrake<br/>(Finite Element Library)"]
        PETSc["PETSc<br/>(Linear Solvers)"]
        SLEPc["SLEPc<br/>(Eigenvalue Problems)"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff ^0.1.6<br/>(Linting)"]
        Yapf["yapf ^0.40.2<br/>(Code Formatting)"]
        Pytest["pytest ^8.1.1<br/>(Testing)"]
        Codespell["codespell ^2.2.6<br/>(Spell Checking)"]
    end
    
    subgraph "Data Management"
        GitLFS["Git LFS<br/>(Mesh File Storage)"]
        MeshFiles["*.msh files<br/>(Computational Meshes)"]
    end
    
    CorePkg --> Control
    CorePkg --> Gym
    CorePkg --> Torch
    CorePkg --> Gmsh
    
    CorePkg -.->|"runtime dependency"| Firedrake
    Firedrake --> PETSc
    Firedrake --> SLEPc
    
    GitLFS --> MeshFiles
```

**Sources:** [pyproject.toml:43-49](), [pyproject.toml:51-57](), [README.md:32-65](), [.gitattributes:1]()

## Usage Patterns

HydroGym supports multiple usage patterns depending on the user's needs and level of abstraction:

### Basic Usage Example

The simplest way to use HydroGym for reinforcement learning:

```python
import hydrogym.firedrake as hgym
env = hgym.FlowEnv({"flow": hgym.Cylinder})
for i in range(num_steps):
    action = 0.0   # Control law
    (lift, drag), reward, done, info = env.step(action)
```

### Development and Testing

For development work, the framework includes automated testing and code quality tools:

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        Ruff_check["ruff check .<br/>(Linting)"]
        Yapf_format["yapf --diff --recursive .<br/>(Format Check)"]
        Codespell_check["codespell --toml pyproject.toml<br/>(Spelling)"]
        Pytest_run["pytest<br/>(Unit Tests)"]
    end
    
    subgraph "CI/CD Automation"
        GitHubActions["GitHub Actions<br/>(Automated Checks)"]
        PythonMatrix["Python 3.10<br/>(Version Matrix)"]
    end
    
    Ruff_check --> GitHubActions
    Yapf_format --> GitHubActions
    Codespell_check --> GitHubActions
    
    GitHubActions --> PythonMatrix
```

**Sources:** [README.md:77-83](), [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

## Summary

HydroGym provides a comprehensive framework for applying reinforcement learning to fluid dynamics problems. Its hierarchical architecture enables users to work at their preferred level of abstraction while maintaining access to lower-level components when needed. The framework's modular design separates interface definitions from solver implementations, making it extensible and maintainable.

The core value proposition lies in bridging the gap between computational fluid dynamics and machine learning communities by providing standardized interfaces, canonical benchmark problems, and scalable distributed computing capabilities. This enables researchers to focus on algorithm development rather than infrastructure concerns.

**Sources:** [README.md:15-31](), [hydrogym/__init__.py:1-2]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/core.py](hydrogym/core.py)
- [hydrogym/firedrake/actuator.py](hydrogym/firedrake/actuator.py)
- [hydrogym/firedrake/flow.py](hydrogym/firedrake/flow.py)
- [test/test_io.py](test/test_io.py)

</details>



This document covers the fundamental architectural components and design patterns that form the foundation of HydroGym. The core architecture defines abstract interfaces and base classes that enable modular fluid dynamics simulations integrated with reinforcement learning frameworks.

For details on specific flow environments, see [Flow Environments](#3). For solver implementations and time integration, see [Solvers and Time Integration](#4). For reinforcement learning integration patterns, see [Reinforcement Learning Integration](#5).

## Abstract Base Classes

The core architecture is built around three primary abstract base classes that define the framework's interfaces and establish clear separation of concerns.

### PDEBase Interface

The `PDEBase` class serves as the abstract foundation for all fluid dynamics configurations. It defines the essential interface that any PDE implementation must provide, including state management, boundary conditions, actuation, and observations.

```mermaid
classDiagram
    class PDEBase {
        <<abstract>>
        +StateType: TypeVar
        +MeshType: TypeVar
        +BCType: TypeVar
        +MAX_CONTROL: float
        +DEFAULT_MESH: str
        +DEFAULT_DT: float
        +TAU: float
        +num_inputs: int*
        +num_outputs: int*
        +mesh: MeshType
        +actuators: list[ActuatorBase]
        +t: float
        +initialize_state()*
        +load_mesh(name: str)*
        +init_bcs()*
        +get_observations()*
        +evaluate_objective()*
        +copy_state()*
        +save_checkpoint()*
        +load_checkpoint()*
        +render()*
    }
    
    class ActuatorBase {
        <<abstract>>
        +x: float
        +state: float
        +step(u: float, dt: float)*
    }
    
    class FlowConfig {
        +Re: Constant
        +velocity_order: int
        +obs_fun: ObservationFunction
        +mixed_space: MixedFunctionSpace
        +velocity_space: VectorFunctionSpace
        +pressure_space: FunctionSpace
        +configure_observations()*
        +collect_bcu(): list[DirichletBC]
        +collect_bcp(): list[DirichletBC]
        +residual(q, q_test)
        +linearize()
    }
    
    class DampedActuator {
        +alpha: float
        +x: Constant
        +step(u: float, dt: float)
    }
    
    PDEBase <|-- FlowConfig
    ActuatorBase <|-- DampedActuator
    PDEBase *-- ActuatorBase : "actuators"
```

Key responsibilities of `PDEBase` include:
- **State Management**: Defining state types and providing methods for state copying, setting, and resetting
- **Mesh Operations**: Loading computational meshes and initializing function spaces  
- **Boundary Conditions**: Establishing and managing boundary condition interfaces
- **Actuation Interface**: Managing control inputs through the actuator system
- **Observation Interface**: Providing standardized observation extraction for RL agents
- **Checkpointing**: Supporting simulation state persistence and restoration

Sources: [hydrogym/core.py:27-209](), [hydrogym/firedrake/flow.py:38-549]()

### TransientSolver Interface

The `TransientSolver` class provides the abstract interface for time-stepping methods, establishing a clean separation between PDE configuration and numerical solution methods.

```mermaid
classDiagram
    class TransientSolver {
        +flow: PDEBase
        +dt: float
        +solve(t_span, callbacks, controller): PDEBase
        +step(iter: int, control)*
        +reset()
    }
    
    class CallbackBase {
        +interval: int
        +__call__(iter: int, t: float, flow: PDEBase): bool
        +close()
    }
    
    TransientSolver --> PDEBase : "flow"
    TransientSolver --> CallbackBase : "uses"
```

The solver interface supports:
- **Time Integration**: Abstract stepping interface that concrete solvers implement
- **Callback System**: Integration with monitoring, logging, and visualization callbacks
- **Controller Integration**: Support for feedback and feedforward control during time-stepping
- **Flexible Time Spans**: Configurable start/end times with automatic time-stepping

Sources: [hydrogym/core.py:267-321]()

### CallbackBase System

The `CallbackBase` class enables extensible monitoring and intervention during simulations through a standardized callback interface.

```mermaid
graph LR
    TransientSolver["TransientSolver.solve()"] --> CheckInterval["Check callback.interval"]
    CheckInterval --> ExecuteCallback["callback(iter, t, flow)"]
    ExecuteCallback --> LogData["Log data"]
    ExecuteCallback --> SaveCheckpoint["Save checkpoint"]  
    ExecuteCallback --> Visualize["Generate visualization"]
    ExecuteCallback --> CustomAction["Custom user action"]
```

The callback system supports:
- **Interval-based Execution**: Configurable execution frequency based on iteration count
- **Simulation State Access**: Full access to current time, iteration, and flow state
- **Resource Management**: Standardized cleanup through the `close()` method
- **Extensibility**: Easy implementation of custom monitoring and intervention logic

Sources: [hydrogym/core.py:235-265]()

## FlowEnv Gym Interface

The `FlowEnv` class bridges fluid dynamics simulations with reinforcement learning by implementing the OpenAI Gym interface. This component is crucial for enabling RL agents to interact with fluid systems.

```mermaid
graph TB
    subgraph "RL Agent"
        Agent["RL Agent<br/>(PPO, SAC, etc.)"]
    end
    
    subgraph "FlowEnv Gym Interface"
        FlowEnv["FlowEnv"]
        ActionSpace["action_space<br/>Box(-MAX_CONTROL, MAX_CONTROL)"]
        ObsSpace["observation_space<br/>Box(-inf, inf)"]
    end
    
    subgraph "Simulation Backend"
        Flow["flow: PDEBase"]
        Solver["solver: TransientSolver"] 
        Callbacks["callbacks: list[CallbackBase]"]
    end
    
    Agent -->|"action"| FlowEnv
    FlowEnv -->|"obs, reward, done, info"| Agent
    
    FlowEnv --> ActionSpace
    FlowEnv --> ObsSpace
    FlowEnv --> Flow
    FlowEnv --> Solver
    FlowEnv --> Callbacks
    
    Flow -->|"get_observations()"| FlowEnv
    Flow -->|"evaluate_objective()"| FlowEnv
    Solver -->|"step(control)"| Flow
```

### Environment Lifecycle

The `FlowEnv` implements the standard Gym environment lifecycle with fluid-specific adaptations:

1. **Initialization**: Constructs flow configuration, solver, and callback systems from `env_config`
2. **Reset**: Restores initial flow state and resets all simulation components  
3. **Step**: Advances simulation by one time step, processes control inputs, and returns RL tuple
4. **Observation Processing**: Converts fluid-specific measurements to standardized RL observations
5. **Reward Computation**: Transforms objective function evaluations into RL rewards

Key implementation details:
- **Action Scaling**: Control inputs are clipped to `[-MAX_CONTROL, MAX_CONTROL]` bounds
- **Reward Integration**: Rewards computed as `-dt * objective`, integrating cost over time
- **State Preservation**: Initial state `q0` saved for consistent environment resets
- **Callback Integration**: Simulation callbacks executed during each step

Sources: [hydrogym/core.py:323-402]()

## Firedrake Implementation Architecture

The `FlowConfig` class provides the concrete implementation of the `PDEBase` interface using the Firedrake finite element library. This implementation handles the mathematical and computational aspects of fluid dynamics simulation.

```mermaid
graph TB
    subgraph "Abstract Interface"
        PDEBase["PDEBase<br/>Abstract PDE Interface"]
    end
    
    subgraph "Firedrake Implementation"
        FlowConfig["FlowConfig<br/>Navier-Stokes Implementation"]
        Spaces["Function Spaces<br/>mixed_space, velocity_space, pressure_space"]
        StateManagement["State Management<br/>q, u, p Functions"]
        BCs["Boundary Conditions<br/>collect_bcu(), collect_bcp()"]
        Residual["Navier-Stokes Residual<br/>residual(q, q_test)"]
        Linearization["Linearization<br/>Jacobian operators"]
        Observations["Observation Functions<br/>forces, probes, sensors"]
    end
    
    subgraph "Firedrake Core"
        FD_Function["fd.Function"]
        FD_FunctionSpace["fd.FunctionSpace"]
        FD_DirichletBC["fd.DirichletBC"]
        FD_Mesh["fd.Mesh"]
    end
    
    PDEBase <|-- FlowConfig
    FlowConfig --> Spaces
    FlowConfig --> StateManagement
    FlowConfig --> BCs
    FlowConfig --> Residual
    FlowConfig --> Linearization
    FlowConfig --> Observations
    
    Spaces --> FD_FunctionSpace
    StateManagement --> FD_Function
    BCs --> FD_DirichletBC
    FlowConfig --> FD_Mesh
```

### Function Space Architecture

The Firedrake implementation uses Taylor-Hood finite elements with mixed function spaces for velocity and pressure:

- **Mixed Space**: Combined velocity-pressure function space using `fd.MixedFunctionSpace`
- **Velocity Space**: Vector function space with configurable polynomial order (default order 2)
- **Pressure Space**: Scalar function space with order 1 for pressure
- **State Splitting**: Automatic splitting of mixed function `q` into velocity `u` and pressure `p` components

### Mathematical Framework

The implementation provides the complete Navier-Stokes mathematical framework:

- **Residual Forms**: UFL-based residual formulation for incompressible Navier-Stokes equations
- **Linearization**: Jacobian computation for steady-state and stability analysis
- **Boundary Conditions**: Flexible boundary condition system with actuation support
- **Inner Products**: Energy-based inner products for stability and modal analysis

Sources: [hydrogym/firedrake/flow.py:38-549]()

## Key Design Patterns

### Separation of Concerns

The architecture enforces clear separation between different aspects of the simulation:

```mermaid
graph LR
    subgraph "Physics Layer"
        PDE["PDE Configuration<br/>PDEBase"]
        BoundaryConditions["Boundary Conditions"]
        MaterialProperties["Material Properties"]
    end
    
    subgraph "Numerical Layer"  
        Solver["Time Integration<br/>TransientSolver"]
        Discretization["Spatial Discretization"]
        LinearSolvers["Linear Solvers"]
    end
    
    subgraph "Interface Layer"
        GymInterface["RL Interface<br/>FlowEnv"]
        Observations["Observations"]
        Actions["Actions/Control"]
    end
    
    subgraph "Infrastructure Layer"
        Callbacks["Monitoring<br/>CallbackBase"]
        IO["I/O & Checkpointing"]
        Visualization["Visualization"]
    end
    
    PDE --> Solver
    Solver --> GymInterface
    GymInterface --> Callbacks
    Callbacks --> IO
    Callbacks --> Visualization
```

### Type Safety and Generics

The architecture uses Python generics to maintain type safety across different implementations:

- **StateType**: Generic type variable for flow state representation
- **MeshType**: Generic type for computational mesh objects  
- **BCType**: Generic type for boundary condition objects

This enables the same abstract interfaces to work with different finite element libraries or mesh formats.

### Plugin Architecture

The system supports extensible functionality through standardized interfaces:

- **Actuator Plugins**: Custom actuator dynamics through `ActuatorBase`
- **Observation Plugins**: Flexible observation extraction through `ObservationFunction`
- **Callback Plugins**: Custom monitoring and intervention through `CallbackBase`
- **Solver Plugins**: Alternative time integration schemes through `TransientSolver`

Sources: [hydrogym/core.py:1-402](), [hydrogym/firedrake/flow.py:38-549](), [hydrogym/firedrake/actuator.py:9-49]()

---

# Page: Abstract Base Classes

# Abstract Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/__init__.py](hydrogym/__init__.py)
- [hydrogym/core.py](hydrogym/core.py)
- [hydrogym/firedrake/actuator.py](hydrogym/firedrake/actuator.py)
- [hydrogym/firedrake/flow.py](hydrogym/firedrake/flow.py)
- [test/test_io.py](test/test_io.py)

</details>



This document describes the core abstract base classes that define the fundamental interfaces in HydroGym. These classes establish contracts that concrete implementations must fulfill, providing a consistent architecture across different numerical backends and flow configurations.

For information about the concrete Firedrake implementation of these interfaces, see [Firedrake Implementation](#2.3). For details about the OpenAI Gym integration, see [FlowEnv Gym Interface](#2.2).

## Overview

HydroGym's architecture is built on four primary abstract base classes that define the core interfaces for fluid dynamics simulation and control:

```mermaid
classDiagram
    class PDEBase {
        <<abstract>>
        +num_inputs int
        +num_outputs int
        +load_mesh(name) MeshType
        +initialize_state()
        +get_observations() ArrayLike
        +evaluate_objective() ArrayLike
        +save_checkpoint(filename)
        +load_checkpoint(filename)
        +render()
    }
    
    class TransientSolver {
        <<abstract>>
        +solve(t_span, callbacks, controller) PDEBase
        +step(iter, control) 
        +reset()
    }
    
    class CallbackBase {
        <<abstract>>
        +__call__(iter, t, flow) bool
        +close()
    }
    
    class ActuatorBase {
        <<abstract>>
        +step(u, dt)
        +state float
    }
    
    PDEBase --> ActuatorBase : "contains actuators[]"
    TransientSolver --> PDEBase : "operates on"
    TransientSolver --> CallbackBase : "uses callbacks[]"
```

**Sources:** [hydrogym/core.py:27-321]()

## PDEBase: Core PDE Interface

`PDEBase` is the primary abstract base class that defines the interface for partial differential equation models in HydroGym. It encapsulates the state of a fluid dynamics system including flow fields, boundary conditions, and actuation models.

### Key Responsibilities

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `num_inputs` | Number of control actuators | `int` |
| `num_outputs` | Number of observation variables | `int` |
| `load_mesh(name)` | Load computational mesh | `MeshType` |
| `initialize_state()` | Set up function spaces and state variables | `None` |
| `get_observations()` | Extract measurement data | `ArrayLike` |
| `evaluate_objective()` | Compute objective function for optimization | `ArrayLike` |

### State Management

The `PDEBase` class manages the current state of the PDE system through several key methods:

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Initialized : initialize_state()
    Initialized --> Ready : reset(q0, t)
    Ready --> Running : advance_time(dt, act)
    Running --> Running : advance_time(dt, act)
    Running --> Checkpoint : save_checkpoint()
    Checkpoint --> Running
    Ready --> Saved : save_checkpoint()
    Saved --> Ready : load_checkpoint()
```

The class provides generic implementations for control state management through the `actuators` list and time advancement through `advance_time()`, while leaving PDE-specific operations as abstract methods.

**Sources:** [hydrogym/core.py:27-209]()

## TransientSolver: Time Integration Interface

`TransientSolver` defines the interface for time-stepping algorithms that advance PDE solutions forward in time. It operates on `PDEBase` instances and coordinates with callback systems for monitoring.

### Core Methods

The solver interface consists of two primary methods:

- `solve(t_span, callbacks, controller)` - High-level interface for time integration over an interval
- `step(iter, control)` - Single time step advancement (abstract method)

### Integration Flow

```mermaid
flowchart TD
    A["solve(t_span, callbacks, controller)"] --> B["Initialize time loop"]
    B --> C["Get observations from flow"]
    C --> D{"Controller provided?"}
    D -->|Yes| E["u = controller(t, y)"]
    D -->|No| F["u = None"]
    E --> G["step(iter, control=u)"]
    F --> G
    G --> H["Execute callbacks"]
    H --> I{"More time steps?"}
    I -->|Yes| C
    I -->|No| J["Close callbacks"]
    J --> K["Return final flow state"]
```

The `TransientSolver` base class provides the orchestration logic while concrete implementations define the specific numerical time-stepping scheme in the `step()` method.

**Sources:** [hydrogym/core.py:267-321]()

## CallbackBase: Monitoring and Logging Interface

`CallbackBase` provides a framework for actions that occur periodically during simulation, such as data logging, visualization output, or checkpoint saving.

### Callback Mechanism

The callback system operates on an interval-based trigger mechanism:

```mermaid
sequenceDiagram
    participant Solver as TransientSolver
    participant CB as CallbackBase
    participant Flow as PDEBase
    
    loop Every time step
        Solver->>CB: __call__(iter, t, flow)
        CB->>CB: Check if iter % interval == 0
        alt Action required
            CB->>Flow: Access flow state/observations
            CB->>CB: Perform action (log, save, etc.)
            CB-->>Solver: return True
        else Skip this iteration
            CB-->>Solver: return False
        end
    end
    
    Solver->>CB: close()
    CB->>CB: Cleanup resources
```

### Implementation Pattern

Concrete callback implementations override the `__call__` method to define specific actions while inheriting the interval-checking logic from the base class.

**Sources:** [hydrogym/core.py:235-265]()

## ActuatorBase: Control Input Interface

`ActuatorBase` defines the interface for control actuators that can have internal dynamics rather than instantaneous response to control inputs.

### Actuator Dynamics

The base actuator model provides:
- `state` property for current actuator output
- `step(u, dt)` method for advancing actuator dynamics

```mermaid
graph LR
    A["Control Input u"] --> B["ActuatorBase.step(u, dt)"]
    B --> C["Internal Dynamics"]
    C --> D["Actuator State x"]
    D --> E["Boundary Conditions"]
```

This abstraction allows for realistic actuator models with time constants, saturation limits, or other physical constraints while maintaining a consistent interface for the PDE solver.

**Sources:** [hydrogym/core.py:9-25]()

## Implementation Hierarchy

The abstract base classes are implemented by concrete classes in the Firedrake backend:

```mermaid
classDiagram
    class PDEBase {
        <<abstract>>
    }
    
    class FlowConfig {
        +configure_observations()
        +residual()
        +collect_bcs()
        +linearize()
    }
    
    class TransientSolver {
        <<abstract>>
    }
    
    class NavierStokesTransientSolver {
        +initialize()
        +step()
    }
    
    class ActuatorBase {
        <<abstract>>
    }
    
    class DampedActuator {
        +step(u, dt)
        +alpha float
    }
    
    PDEBase <|-- FlowConfig
    TransientSolver <|-- NavierStokesTransientSolver
    ActuatorBase <|-- DampedActuator
    
    FlowConfig --> DampedActuator : "creates"
```

This hierarchy allows the framework to support multiple numerical backends while maintaining consistent interfaces. The `FlowEnv` class in `hydrogym.core` bridges these abstractions to the OpenAI Gym interface for reinforcement learning applications.

**Sources:** [hydrogym/core.py:1-402](), [hydrogym/firedrake/flow.py:38-549](), [hydrogym/firedrake/actuator.py:9-49]()

---

# Page: FlowEnv Gym Interface

# FlowEnv Gym Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/core.py](hydrogym/core.py)
- [hydrogym/firedrake/actuator.py](hydrogym/firedrake/actuator.py)
- [hydrogym/firedrake/flow.py](hydrogym/firedrake/flow.py)
- [test/test_cyl.py](test/test_cyl.py)
- [test/test_io.py](test/test_io.py)

</details>



This document explains how `FlowEnv` bridges fluid dynamics simulations with reinforcement learning through the OpenAI Gym interface. The `FlowEnv` class serves as the primary integration point that wraps PDE-based flow simulations into a standardized RL environment.

For information about the underlying flow physics and simulation environments, see [Flow Environments](#3). For details about solver implementations and time integration, see [Solvers and Time Integration](#4). For RL training workflows and distributed computing, see [Reinforcement Learning Integration](#5).

## Architecture Overview

The `FlowEnv` class acts as an adapter that translates between the fluid dynamics domain and the RL domain by implementing the standard OpenAI Gym interface.

### FlowEnv Core Components

```mermaid
graph TB
    subgraph "RL Framework"
        Agent["RL Agent"]
        GymEnv["gym.Env Interface"]
    end
    
    subgraph "FlowEnv Implementation"
        FlowEnv["FlowEnv"]
        EnvConfig["env_config Dictionary"]
    end
    
    subgraph "Fluid Dynamics Backend"
        Flow["PDEBase (Flow)"]
        Solver["TransientSolver"]
        Callbacks["CallbackBase[]"]
    end
    
    subgraph "Gym Interface Methods"
        Step["step()"]
        Reset["reset()"]
        Render["render()"]
        Close["close()"]
    end
    
    Agent --> GymEnv
    GymEnv <|-- FlowEnv
    FlowEnv --> EnvConfig
    EnvConfig --> Flow
    EnvConfig --> Solver
    EnvConfig --> Callbacks
    
    FlowEnv --> Step
    FlowEnv --> Reset
    FlowEnv --> Render
    FlowEnv --> Close
    
    Step --> Solver
    Reset --> Flow
    Render --> Flow
```

**Sources:** [hydrogym/core.py:323-402]()

### Configuration-Based Instantiation

```mermaid
graph LR
    subgraph "Configuration Dictionary"
        FlowClass["flow: Class"]
        FlowConfig["flow_config: dict"]
        SolverClass["solver: Class"]
        SolverConfig["solver_config: dict"]
        CallbacksList["callbacks: list"]
        MaxSteps["max_steps: int"]
    end
    
    subgraph "Runtime Objects"
        FlowInstance["flow: PDEBase"]
        SolverInstance["solver: TransientSolver"]
        CallbackInstances["callbacks: CallbackBase[]"]
    end
    
    FlowClass --> FlowInstance
    FlowConfig --> FlowInstance
    SolverClass --> SolverInstance
    SolverConfig --> SolverInstance
    CallbacksList --> CallbackInstances
    
    FlowInstance --> FlowEnv
    SolverInstance --> FlowEnv
    CallbackInstances --> FlowEnv
    MaxSteps --> FlowEnv
```

**Sources:** [hydrogym/core.py:325-333](), [test/test_cyl.py:86-96]()

## Environment Configuration

The `FlowEnv` constructor takes an `env_config` dictionary that specifies all components needed for the simulation environment.

### Configuration Structure

| Key | Type | Description |
|-----|------|-------------|
| `flow` | Class | Flow configuration class (e.g., `Cylinder`, `Pinball`) |
| `flow_config` | dict | Parameters passed to flow constructor |
| `solver` | Class | Solver class (e.g., `SemiImplicitBDF`, `IPCS`) |
| `solver_config` | dict | Parameters passed to solver constructor |
| `callbacks` | list | Optional callback instances for logging/monitoring |
| `max_steps` | int | Maximum simulation steps before termination |

### Example Configuration

```python
env_config = {
    "flow": hgym.Cylinder,
    "flow_config": {
        "mesh": "medium",
        "Re": 100,
    },
    "solver": hgym.SemiImplicitBDF,
    "solver_config": {
        "dt": 1e-2,
    },
    "max_steps": 1000,
}
```

**Sources:** [test/test_cyl.py:86-95](), [test/test_io.py:11-17]()

## Gym Interface Implementation

### State Spaces

The `FlowEnv` automatically constructs observation and action spaces based on the underlying flow configuration:

```mermaid
graph TB
    subgraph "Flow Properties"
        NumInputs["flow.num_inputs"]
        NumOutputs["flow.num_outputs"]
        MaxControl["flow.MAX_CONTROL"]
    end
    
    subgraph "Gym Spaces"
        ActionSpace["action_space: Box"]
        ObservationSpace["observation_space: Box"]
    end
    
    NumInputs --> ActionSpace
    MaxControl --> ActionSpace
    NumOutputs --> ObservationSpace
    
    ActionSpace --> |"shape=(num_inputs,)"| GymAction["Action Vector"]
    ObservationSpace --> |"shape=(num_outputs,)"| GymObs["Observation Vector"]
```

**Sources:** [hydrogym/core.py:335-346]()

### Core Methods

#### step() Method

The `step()` method advances the simulation by one time step and returns the standard Gym tuple:

```mermaid
graph TD
    StepCall["step(action)"]
    SolverStep["solver.step(iter, control=action)"]
    UpdateIter["iter += 1"]
    RunCallbacks["Execute callbacks"]
    GetObs["flow.get_observations()"]
    GetReward["get_reward()"]
    CheckDone["check_complete()"]
    StackObs["stack_observations(obs)"]
    Return["return (obs, reward, done, info)"]
    
    StepCall --> SolverStep
    SolverStep --> UpdateIter
    UpdateIter --> RunCallbacks
    RunCallbacks --> GetObs
    GetObs --> GetReward
    GetReward --> CheckDone
    CheckDone --> StackObs
    StackObs --> Return
```

**Sources:** [hydrogym/core.py:351-376]()

#### reset() Method

The `reset()` method reinitializes the environment to its starting state:

```mermaid
graph LR
    ResetCall["reset(t=0.0)"]
    ResetIter["iter = 0"]
    FlowReset["flow.reset(q0=q0, t=t)"]
    SolverReset["solver.reset()"]
    ReturnObs["return flow.get_observations()"]
    
    ResetCall --> ResetIter
    ResetIter --> FlowReset
    FlowReset --> SolverReset
    SolverReset --> ReturnObs
```

**Sources:** [hydrogym/core.py:389-394]()

### Reward Computation

The default reward is computed as the negative time-integrated objective function:

```python
def get_reward(self):
    return -self.solver.dt * self.flow.evaluate_objective()
```

This formulation treats the flow's objective function as a cost to be minimized, converting it to a reward to be maximized in the RL framework.

**Sources:** [hydrogym/core.py:383-384]()

## Integration with Backend Components

### Flow Integration

The `FlowEnv` maintains a reference to a `PDEBase` instance that handles:
- State management and physics simulation
- Observation collection from sensors/probes
- Objective function evaluation for rewards
- Control actuation through boundary conditions

### Solver Integration

The `TransientSolver` instance manages:
- Time-stepping integration schemes
- Control input processing
- Numerical stability and convergence

### Callback Integration

Callbacks execute during each simulation step for:
- Data logging and checkpointing
- Visualization output
- Custom monitoring and analysis

```mermaid
graph TB
    subgraph "FlowEnv Execution Loop"
        StepStart["step() called"]
        SolverStep["solver.step()"]
        CallbackExec["Execute callbacks"]
        ObsReward["Compute obs/reward"]
        StepEnd["Return gym tuple"]
    end
    
    subgraph "Backend Operations"
        FlowAdvance["flow.advance_time()"]
        PDESolve["PDE time step"]
        StateUpdate["Update flow state"]
        ActuatorUpdate["Update actuators"]
    end
    
    subgraph "Callback Operations"
        Logging["Log data"]
        Checkpoint["Save state"]
        Visualize["Generate plots"]
    end
    
    StepStart --> SolverStep
    SolverStep --> FlowAdvance
    FlowAdvance --> PDESolve
    PDESolve --> StateUpdate
    StateUpdate --> ActuatorUpdate
    
    SolverStep --> CallbackExec
    CallbackExec --> Logging
    CallbackExec --> Checkpoint
    CallbackExec --> Visualize
    
    CallbackExec --> ObsReward
    ObsReward --> StepEnd
```

**Sources:** [hydrogym/core.py:363-367](), [hydrogym/core.py:399-401]()

## Usage Patterns

### Basic Environment Usage

```python
# Create environment
env = hgym.FlowEnv(env_config)

# Standard RL loop
obs = env.reset()
for i in range(num_steps):
    action = policy(obs)
    obs, reward, done, info = env.step(action)
    if done:
        break

env.close()
```

### With Checkpointing

Environment state can be saved and restored using the flow's checkpoint system:

```python
# Save state
env.flow.save_checkpoint("checkpoint.h5")

# Restore in new environment
env_config["flow_config"]["restart"] = "checkpoint.h5"
env_restored = hgym.FlowEnv(env_config)
```

**Sources:** [test/test_cyl.py:98-103](), [test/test_io.py:24-40]()

### Integration with Ray/RLLib

For distributed RL training, `FlowEnv` integrates seamlessly with Ray's remote execution:

```python
# Ray configuration for distributed training
config = {
    "env": FlowEnv,
    "env_config": env_config,
    "num_workers": 4,
    "framework": "torch",
}
```

**Sources:** [hydrogym/core.py:323-346]()

---

# Page: Firedrake Implementation

# Firedrake Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/pressure-probes.py](examples/cylinder/pressure-probes.py)
- [hydrogym/core.py](hydrogym/core.py)
- [hydrogym/firedrake/__init__.py](hydrogym/firedrake/__init__.py)
- [hydrogym/firedrake/actuator.py](hydrogym/firedrake/actuator.py)
- [hydrogym/firedrake/envs/cavity/flow.py](hydrogym/firedrake/envs/cavity/flow.py)
- [hydrogym/firedrake/envs/cylinder/flow.py](hydrogym/firedrake/envs/cylinder/flow.py)
- [hydrogym/firedrake/envs/pinball/flow.py](hydrogym/firedrake/envs/pinball/flow.py)
- [hydrogym/firedrake/envs/step/flow.py](hydrogym/firedrake/envs/step/flow.py)
- [hydrogym/firedrake/flow.py](hydrogym/firedrake/flow.py)
- [test/test_io.py](test/test_io.py)

</details>



## Purpose and Scope

This document covers the `FlowConfig` class and its ecosystem, which provides the concrete implementation of the abstract `PDEBase` interface using the Firedrake finite element library. The `FlowConfig` class serves as the foundation for all fluid dynamics environments in HydroGym, implementing the incompressible Navier-Stokes equations with finite element methods.

For information about the abstract interfaces that `FlowConfig` implements, see [Abstract Base Classes](#2.1). For details about specific flow environments that inherit from `FlowConfig`, see [Flow Environments](#3).

## Architecture Overview

The Firedrake implementation centers around the `FlowConfig` class, which bridges the abstract framework with concrete finite element implementations:

```mermaid
graph TB
    subgraph "Abstract Framework"
        PDEBase["PDEBase<br/>Abstract Interface"]
        ActuatorBase["ActuatorBase<br/>Abstract Actuator"]
        TransientSolver["TransientSolver<br/>Time Integration"]
    end
    
    subgraph "Firedrake Implementation"
        FlowConfig["FlowConfig<br/>Navier-Stokes Base"]
        DampedActuator["DampedActuator<br/>Damped Dynamics"]
        ObservationFunction["ObservationFunction<br/>Observation Wrapper"]
        ScaledDirichletBC["ScaledDirichletBC<br/>Scaled Boundary Conditions"]
    end
    
    subgraph "Flow Environments"
        Cylinder["Cylinder<br/>Stationary Cylinder"]
        RotaryCylinder["RotaryCylinder<br/>Rotating Cylinder"]
        Pinball["Pinball<br/>Three Cylinder"]
        Cavity["Cavity<br/>Lid-Driven Cavity"]
        Step["Step<br/>Backwards-Facing Step"]
    end
    
    subgraph "Firedrake Backend"
        FunctionSpace["fd.FunctionSpace<br/>Finite Element Spaces"]
        Function["fd.Function<br/>Solution Fields"]
        DirichletBC["fd.DirichletBC<br/>Boundary Conditions"]
        Mesh["fd.Mesh<br/>Computational Mesh"]
    end
    
    PDEBase <|-- FlowConfig
    ActuatorBase <|-- DampedActuator
    
    FlowConfig <|-- Cylinder
    FlowConfig <|-- RotaryCylinder
    FlowConfig <|-- Pinball
    FlowConfig <|-- Cavity
    FlowConfig <|-- Step
    
    FlowConfig --> DampedActuator
    FlowConfig --> ObservationFunction
    FlowConfig --> ScaledDirichletBC
    
    FlowConfig --> FunctionSpace
    FlowConfig --> Function
    FlowConfig --> DirichletBC
    FlowConfig --> Mesh
    
    style FlowConfig fill:#e8f5e8
    style DampedActuator fill:#fff3e0
```

**Sources:** [hydrogym/firedrake/flow.py:38-549](), [hydrogym/core.py:27-210](), [hydrogym/firedrake/actuator.py:9-49]()

## Finite Element Foundation

The `FlowConfig` class establishes the finite element framework for solving the incompressible Navier-Stokes equations:

### Function Spaces and Elements

```mermaid
graph TB
    subgraph "Mixed Function Space Structure"
        MixedSpace["mixed_space<br/>MixedFunctionSpace"]
        VelocitySpace["velocity_space<br/>VectorFunctionSpace CG-n"]
        PressureSpace["pressure_space<br/>FunctionSpace CG-1"]
    end
    
    subgraph "Solution Fields"
        MainSolution["q<br/>Mixed Function"]
        VelocityField["u<br/>Velocity Subfunction"]
        PressureField["p<br/>Pressure Subfunction"]
        VorticityField["_vorticity<br/>Vorticity Function"]
    end
    
    subgraph "Default Configuration"
        TaylorHood["Taylor-Hood Elements<br/>CG-2/CG-1"]
        DefaultOrder["velocity_order = 2"]
    end
    
    MixedSpace --> VelocitySpace
    MixedSpace --> PressureSpace
    MixedSpace --> MainSolution
    
    MainSolution --> VelocityField
    MainSolution --> PressureField
    
    PressureSpace --> VorticityField
    
    VelocitySpace --> TaylorHood
    PressureSpace --> TaylorHood
    DefaultOrder --> TaylorHood
```

The finite element setup uses Taylor-Hood elements by default, providing stable velocity-pressure pairs for incompressible flow.

**Sources:** [hydrogym/firedrake/flow.py:40-41](), [hydrogym/firedrake/flow.py:143-155](), [hydrogym/firedrake/flow.py:194-197]()

### Mesh Management

The framework handles computational meshes through a standardized interface:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `load_mesh()` | Load mesh from file | [hydrogym/firedrake/flow.py:77-78]() |
| `MESH_DIR` | Mesh directory path | Environment-specific |
| `DEFAULT_MESH` | Default mesh resolution | Environment-specific |

**Sources:** [hydrogym/firedrake/flow.py:77-78](), [hydrogym/firedrake/envs/cylinder/flow.py:43]()

## State and Solution Management

The `FlowConfig` class manages solution fields and state through a structured approach:

### Solution Field Structure

```mermaid
graph LR
    subgraph "State Management"
        CopyState["copy_state()<br/>Deep/Shallow Copy"]
        SetState["set_state()<br/>Assign Solution"]
        SplitSolution["split_solution()<br/>Extract Components"]
    end
    
    subgraph "Solution Fields"
        MixedFunction["q: fd.Function<br/>Mixed Solution"]
        Velocity["u: fd.Function<br/>Velocity Component"]
        Pressure["p: fd.Function<br/>Pressure Component"]
    end
    
    subgraph "Checkpoint System"
        SaveCheckpoint["save_checkpoint()<br/>HDF5 Export"]
        LoadCheckpoint["load_checkpoint()<br/>HDF5 Import"]
        Functions["FUNCTIONS tuple<br/>Fields to Save"]
    end
    
    MixedFunction --> SplitSolution
    SplitSolution --> Velocity
    SplitSolution --> Pressure
    
    MixedFunction --> CopyState
    MixedFunction --> SetState
    
    MixedFunction --> SaveCheckpoint
    SaveCheckpoint --> Functions
    LoadCheckpoint --> MixedFunction
```

**Sources:** [hydrogym/firedrake/flow.py:156-171](), [hydrogym/firedrake/flow.py:194-197](), [hydrogym/firedrake/flow.py:80-124]()

### Checkpointing System

The checkpointing system enables saving and restoring complete simulation state:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| HDF5 Format | `fd.CheckpointFile` | Portable state storage |
| Mesh Compatibility | Function space projection | Handle mesh changes |
| Actuator State | `act_state` attribute | Preserve control state |
| Multiple Functions | `FUNCTIONS` tuple | Extensible field storage |

**Sources:** [hydrogym/firedrake/flow.py:80-124](), [hydrogym/firedrake/flow.py:44]()

## Boundary Condition System

The boundary condition framework provides flexible control over flow boundaries:

### Boundary Condition Architecture

```mermaid
graph TB
    subgraph "Boundary Condition Types"
        DirichletBC["fd.DirichletBC<br/>Standard Dirichlet"]
        ScaledDirichletBC["ScaledDirichletBC<br/>Scaled Dirichlet"]
    end
    
    subgraph "Boundary Categories"
        VelocityBCs["collect_bcu()<br/>Velocity BCs"]
        PressureBCs["collect_bcp()<br/>Pressure BCs"]
        AllBCs["collect_bcs()<br/>All BCs"]
    end
    
    subgraph "Actuation System"
        ActuationBCs["bcu_actuation<br/>Control BCs"]
        SetControl["set_control()<br/>Scale BCs"]
        ActuatorState["actuator.state<br/>Control Values"]
    end
    
    subgraph "Linearization Support"
        LinearizeBCs["linearize_bcs()<br/>Zero BCs"]
        LinearAnalysis["Linear Analysis<br/>Stability/Control"]
    end
    
    ScaledDirichletBC --> ActuationBCs
    ActuatorState --> SetControl
    SetControl --> ActuationBCs
    
    VelocityBCs --> AllBCs
    PressureBCs --> AllBCs
    ActuationBCs --> VelocityBCs
    
    AllBCs --> LinearizeBCs
    LinearizeBCs --> LinearAnalysis
```

**Sources:** [hydrogym/firedrake/flow.py:19-28](), [hydrogym/firedrake/flow.py:234-244](), [hydrogym/firedrake/flow.py:294-311]()

### Scaled Boundary Conditions

The `ScaledDirichletBC` class enables time-varying boundary conditions for actuation:

```python
# Scaled Dirichlet BC implementation
class ScaledDirichletBC(fd.DirichletBC):
    def __init__(self, V, g, sub_domain, method=None):
        self.unscaled_function_arg = g
        self._scale = fd.Constant(1.0)
        super().__init__(V, self._scale * g, sub_domain, method)
    
    def set_scale(self, c):
        self._scale.assign(c)
```

**Sources:** [hydrogym/firedrake/flow.py:19-28]()

## Observation Framework

The observation system provides flexible measurement capabilities:

### Observation Types and Implementation

```mermaid
graph TB
    subgraph "Observation Framework"
        ObservationFunction["ObservationFunction<br/>NamedTuple Wrapper"]
        ConfigureObs["configure_observations()<br/>Setup Method"]
        GetObs["get_observations()<br/>Evaluation"]
    end
    
    subgraph "Probe-Based Observations"
        VelocityProbes["velocity_probes<br/>Wake Velocity"]
        PressureProbes["pressure_probes<br/>Surface Pressure"]
        VorticityProbes["vorticity_probes<br/>Wake Vorticity"]
    end
    
    subgraph "Integrated Observations"
        LiftDrag["lift_drag<br/>Force Coefficients"]
        StressSensor["stress_sensor<br/>Wall Stress"]
        ShearForce["shear_force<br/>Tangential Stress"]
    end
    
    subgraph "Implementation Methods"
        VelocityProbe["velocity_probe()<br/>Point Evaluation"]
        PressureProbe["pressure_probe()<br/>Point Evaluation"]
        VorticityProbe["vorticity_probe()<br/>Point Evaluation"]
        ComputeForces["compute_forces()<br/>Surface Integration"]
    end
    
    ConfigureObs --> ObservationFunction
    ObservationFunction --> GetObs
    
    VelocityProbes --> VelocityProbe
    PressureProbes --> PressureProbe
    VorticityProbes --> VorticityProbe
    LiftDrag --> ComputeForces
    
    GetObs --> VelocityProbe
    GetObs --> PressureProbe
    GetObs --> VorticityProbe
    GetObs --> ComputeForces
```

**Sources:** [hydrogym/firedrake/flow.py:30-36](), [hydrogym/firedrake/flow.py:125-136](), [hydrogym/firedrake/flow.py:339-364]()

### Probe Configuration

The probe system enables point-wise measurements throughout the domain:

| Probe Type | Method | Return Format | Use Case |
|------------|--------|---------------|----------|
| Velocity | `velocity_probe()` | `[u1, u2, ..., v1, v2, ...]` | Wake analysis |
| Pressure | `pressure_probe()` | `[p1, p2, ...]` | Surface monitoring |
| Vorticity | `vorticity_probe()` | `[ω1, ω2, ...]` | Vortex tracking |

**Sources:** [hydrogym/firedrake/flow.py:339-364](), [hydrogym/firedrake/envs/cylinder/flow.py:14-24]()

## Linearization Capabilities

The `FlowConfig` class provides comprehensive linearization support for stability analysis and control design:

### Linearization Architecture

```mermaid
graph TB
    subgraph "Linearization Interface"
        LinearizeMethod["linearize()<br/>Main Interface"]
        Parameters["sigma, adjoint, inverse<br/>Configuration"]
    end
    
    subgraph "Operator Types"
        JacobianOp["_jacobian_operator()<br/>Direct Jacobian"]
        RealShiftInv["_real_shift_inv_operator()<br/>Real Shift-Inverse"]
        ComplexShiftInv["_complex_shift_inv_operator()<br/>Complex Shift-Inverse"]
    end
    
    subgraph "Mathematical Components"
        Residual["residual()<br/>NS Residual Form"]
        Derivative["fd.derivative()<br/>UFL Differentiation"]
        MassMatrix["inner_product()<br/>Mass Matrix"]
    end
    
    subgraph "Operator Implementations"
        DirectOperator["DirectOperator<br/>Matrix-Vector Product"]
        InverseOperator["InverseOperator<br/>Shift-Inverse Solve"]
        TransposeOp["Adjoint Operators<br/>A.T"]
    end
    
    LinearizeMethod --> JacobianOp
    LinearizeMethod --> RealShiftInv
    LinearizeMethod --> ComplexShiftInv
    
    JacobianOp --> Residual
    RealShiftInv --> Residual
    ComplexShiftInv --> Residual
    
    Residual --> Derivative
    
    JacobianOp --> DirectOperator
    RealShiftInv --> InverseOperator
    ComplexShiftInv --> InverseOperator
    
    DirectOperator --> TransposeOp
    InverseOperator --> TransposeOp
```

**Sources:** [hydrogym/firedrake/flow.py:366-548](), [hydrogym/firedrake/flow.py:254-276]()

### Shift-Inverse Operations

The framework supports spectral analysis through shift-inverse operations:

| Operation Type | Shift Value | Use Case | Implementation |
|----------------|-------------|----------|----------------|
| Direct Jacobian | `sigma=0, inverse=False` | Linear dynamics | `_jacobian_operator()` |
| Real Shift-Inverse | `sigma ∈ ℝ, inverse=True` | Real eigenvalues | `_real_shift_inv_operator()` |
| Complex Shift-Inverse | `sigma ∈ ℂ, inverse=True` | Complex eigenvalues | `_complex_shift_inv_operator()` |

**Sources:** [hydrogym/firedrake/flow.py:422-462](), [hydrogym/firedrake/flow.py:464-548]()

## Actuator Implementation

The actuator system provides realistic control dynamics through the `DampedActuator` class:

### Actuator Dynamics

```mermaid
graph LR
    subgraph "Actuator Model"
        InputSignal["u(t)<br/>Control Input"]
        ActuatorDynamics["dx/dt = α(u - x)<br/>First-Order Dynamics"]
        ActuatorState["x(t)<br/>Actuator Output"]
    end
    
    subgraph "Implementation"
        DampedActuator["DampedActuator<br/>Concrete Implementation"]
        StepMethod["step(u, dt)<br/>Time Integration"]
        ExactSolution["x += (u - x)(1 - exp(-α·dt))<br/>Analytical Update"]
    end
    
    subgraph "Integration"
        FiredrakeConstant["fd.Constant<br/>Firedrake Integration"]
        PyAdjoint["pyadjoint.AdjFloat<br/>Automatic Differentiation"]
        BoundaryCondition["ScaledDirichletBC<br/>Boundary Application"]
    end
    
    InputSignal --> ActuatorDynamics
    ActuatorDynamics --> ActuatorState
    
    ActuatorState --> DampedActuator
    DampedActuator --> StepMethod
    StepMethod --> ExactSolution
    
    DampedActuator --> FiredrakeConstant
    DampedActuator --> PyAdjoint
    ActuatorState --> BoundaryCondition
```

The `DampedActuator` implements first-order dynamics with time constant `τ = 1/α`:

```
x(t + dt) = u + (x(t) - u) * exp(-α * dt)
```

**Sources:** [hydrogym/firedrake/actuator.py:9-49](), [hydrogym/firedrake/flow.py:172-176]()

### Actuator Configuration

Different flow environments configure actuators according to their physical timescales:

| Environment | Time Constant | Purpose | Physical Basis |
|-------------|---------------|---------|----------------|
| Cylinder | `TAU = 0.0556` | Vortex shedding control | 0.01 × shedding period |
| Pinball | `TAU = 0.05` | Chaos control | Lyapunov timescale |
| Cavity | `TAU = 0.075` | Instability suppression | 0.01 × instability period |
| Step | `TAU = 0.005` | Separation control | 0.01 × instability frequency |

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:34](), [hydrogym/firedrake/envs/pinball/flow.py:31](), [hydrogym/firedrake/envs/cavity/flow.py:23](), [hydrogym/firedrake/envs/step/flow.py:36]()

---

# Page: Flow Environments

# Flow Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/pressure-probes.py](examples/cylinder/pressure-probes.py)
- [hydrogym/firedrake/__init__.py](hydrogym/firedrake/__init__.py)
- [hydrogym/firedrake/envs/__init__.py](hydrogym/firedrake/envs/__init__.py)
- [hydrogym/firedrake/envs/cavity/flow.py](hydrogym/firedrake/envs/cavity/flow.py)
- [hydrogym/firedrake/envs/cylinder/flow.py](hydrogym/firedrake/envs/cylinder/flow.py)
- [hydrogym/firedrake/envs/pinball/flow.py](hydrogym/firedrake/envs/pinball/flow.py)
- [hydrogym/firedrake/envs/step/flow.py](hydrogym/firedrake/envs/step/flow.py)
- [test/test_cavity.py](test/test_cavity.py)
- [test/test_pinball.py](test/test_pinball.py)
- [test/test_step.py](test/test_step.py)

</details>



## Purpose and Scope

Flow Environments are concrete implementations of fluid dynamics problems available in HydroGym. These environments provide standardized interfaces for simulating canonical fluid flows including cylinders, cavity flows, backward-facing steps, and multi-body configurations. Each environment implements specific physics, boundary conditions, control mechanisms, and observation capabilities suitable for reinforcement learning and control applications.

For information about the abstract base classes and framework interfaces, see [Core Architecture](#2). For details on solver implementations and time integration, see [Solvers and Time Integration](#4). For reinforcement learning integration patterns, see [Reinforcement Learning Integration](#5).

## Environment Architecture

The flow environments follow a hierarchical design pattern where all concrete environments inherit from `FlowConfig`, which itself inherits from the abstract `PDEBase` interface.

### Environment Hierarchy

```mermaid
graph TB
    PDEBase["PDEBase<br/>(Abstract Interface)"]
    FlowConfig["FlowConfig<br/>(Firedrake Implementation)"]
    
    CylinderBase["CylinderBase<br/>(Shared Cylinder Logic)"]
    Cylinder["Cylinder<br/>(Blowing/Suction)"]
    RotaryCylinder["RotaryCylinder<br/>(Rotation Control)"]
    
    Pinball["Pinball<br/>(Three Cylinders)"]
    Cavity["Cavity<br/>(Lid-Driven Cavity)"]
    Step["Step<br/>(Backward-Facing Step)"]
    
    PDEBase --> FlowConfig
    FlowConfig --> CylinderBase
    FlowConfig --> Pinball
    FlowConfig --> Cavity  
    FlowConfig --> Step
    
    CylinderBase --> Cylinder
    CylinderBase --> RotaryCylinder
```

Sources: [hydrogym/firedrake/envs/__init__.py:1-6](), [hydrogym/firedrake/envs/cylinder/flow.py:27](), [hydrogym/firedrake/envs/cylinder/flow.py:202](), [hydrogym/firedrake/envs/cylinder/flow.py:215]()

## Available Environments

### Cylinder Environments

The cylinder environments simulate flow around circular cylinders with different control mechanisms. Both environments share common infrastructure through the `CylinderBase` class.

#### Common Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Reynolds Number | 100 | Flow Reynolds number |
| Mesh Resolution | "medium" | Computational mesh density |
| Time Step | 1e-2 | Default integration time step |
| Control Damping | 0.0556 | Time constant for actuator damping |

#### Cylinder (Blowing/Suction Control)

The `Cylinder` class implements boundary layer control through blowing and suction at the cylinder surface.

**Control Mechanism**: Two narrow jets (10° width) positioned at the top and bottom of the cylinder provide normal velocity boundary conditions. The actuation follows the formulation from Rabault et al. (2018).

**Observation Types**:
- `lift_drag`: Lift and drag coefficients (CL, CD)
- Pressure probes around cylinder surface
- Velocity probes in wake region

**Typical Applications**: Drag reduction, vortex shedding suppression, wake control

#### RotaryCylinder (Rotation Control)

The `RotaryCylinder` class implements Magnus effect control through cylinder rotation.

**Control Mechanism**: Tangential velocity boundary condition creates cylinder rotation up to ±0.5π rad/s maximum.

**Physical Effect**: Rotation generates circulation, creating lift forces perpendicular to the flow direction (Magnus effect).

Sources: [hydrogym/firedrake/envs/cylinder/flow.py:27-34](), [hydrogym/firedrake/envs/cylinder/flow.py:202-213](), [hydrogym/firedrake/envs/cylinder/flow.py:215-251]()

### Pinball Environment

The `Pinball` class simulates flow around three cylinders arranged in a triangular configuration, creating complex wake interactions and chaotic dynamics.

#### Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| Reynolds Number | 30 | Default Re for chaotic behavior |
| Cylinder Radius | 0.5 | Individual cylinder radius |
| Cylinder Positions | (0,0), (1.5,0.75), (1.5,-0.75) | Triangular arrangement |
| Control Inputs | 3 | Independent rotation for each cylinder |

#### Control and Dynamics

**Multi-Input Control**: Each cylinder can be independently rotated, providing 3-dimensional control authority over the complex wake dynamics.

**Observation**: Six-dimensional output consisting of lift and drag coefficients for each cylinder: `[CL1, CL2, CL3, CD1, CD2, CD3]`.

**Physical Significance**: The pinball configuration exhibits rich dynamical behavior including periodic, quasi-periodic, and chaotic regimes depending on Reynolds number and control inputs.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:15-33](), [hydrogym/firedrake/envs/pinball/flow.py:66-67](), [hydrogym/firedrake/envs/pinball/flow.py:96-104]()

### Cavity Environment

The `Cavity` class implements lid-driven cavity flow with leading-edge actuation for shear layer control.

#### Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Reynolds Number | 7500 | High Re for unstable shear layer |
| Mesh Resolution | "fine" | High resolution for accuracy |
| Time Step | 1e-4 | Small time step for stability |

#### Control and Observation

**Control Mechanism**: Blowing/suction actuation at the cavity leading edge following Barbagallo et al. (2009) formulation.

**Observation**: Wall shear stress sensor at the trailing edge measuring flow reattachment characteristics.

**Objective Function**: Fluctuation kinetic energy relative to base flow, quantifying shear layer stability.

Sources: [hydrogym/firedrake/envs/cavity/flow.py:13-23](), [hydrogym/firedrake/envs/cavity/flow.py:75-78](), [hydrogym/firedrake/envs/cavity/flow.py:99-105]()

### Step Environment

The `Step` class simulates backward-facing step flow with separation and reattachment dynamics.

#### Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Reynolds Number | 600 | Typical for separation studies |
| Mesh Resolution | "fine" | High resolution near separation |
| Noise Amplitude | 1.0 | Stochastic forcing strength |

#### Unique Features

**Stochastic Forcing**: Implements filtered white noise body forcing to study noise amplification in separated flows.

**Control Mechanism**: Localized blowing/suction at the step corner for separation control.

**Observation**: Wall stress sensor on downstream wall measuring reattachment point dynamics.

**Mesh Variants**: Multiple mesh densities available with different downstream lengths for validation studies.

Sources: [hydrogym/firedrake/envs/step/flow.py:14-36](), [hydrogym/firedrake/envs/step/flow.py:47-57](), [hydrogym/firedrake/envs/step/flow.py:68-75]()

## Common Interface Patterns

### Control Interface

All environments implement standardized control interfaces through the `FlowConfig` base class:

```mermaid
graph LR
    Control["Control Input<br/>(Scalar or Vector)"] --> DampedActuator["DampedActuator<br/>(Low-pass Filter)"]
    DampedActuator --> ScaledDirichletBC["ScaledDirichletBC<br/>(Boundary Condition)"]
    ScaledDirichletBC --> FlowSolver["Flow Solver<br/>(Navier-Stokes)"]
    
    FlowSolver --> Observations["Observations<br/>(Forces, Pressures, etc.)"]
```

**Control Damping**: All environments use `TAU` parameter for first-order actuator dynamics, preventing numerical instabilities from rapid control changes.

**Control Limits**: `MAX_CONTROL` parameter defines physical limits for each environment's actuation authority.

### Observation Interface

Environments provide flexible observation configuration through the `ObservationFunction` class:

| Environment | Default Observation | Alternative Options |
|-------------|-------------------|-------------------|
| Cylinder | `lift_drag` | Pressure probes, velocity probes |
| RotaryCylinder | `lift_drag` | Same as Cylinder |
| Pinball | `lift_drag` | Custom probe configurations |
| Cavity | `stress_sensor` | Pressure/velocity probes |
| Step | `stress_sensor` | Custom probe configurations |

### Mesh Management

All environments support multiple mesh resolutions:

- **"coarse"**: Fast execution, lower accuracy
- **"medium"**: Balanced performance/accuracy  
- **"fine"**: High accuracy, slower execution

Mesh files are managed through Git LFS and loaded from environment-specific directories.

Sources: [hydrogym/firedrake/flow.py](), [hydrogym/firedrake/envs/cylinder/flow.py:32-34](), [hydrogym/firedrake/envs/pinball/flow.py:30-31](), [hydrogym/firedrake/envs/cavity/flow.py:22-23](), [hydrogym/firedrake/envs/step/flow.py:35-36]()

## Integration with Framework

### FlowEnv Integration

Flow environments integrate with the reinforcement learning framework through the `FlowEnv` wrapper:

```mermaid
graph TB
    RLAgent["RL Agent"] --> FlowEnv["FlowEnv<br/>(Gym Interface)"]
    FlowEnv --> FlowClass["Flow Environment<br/>(Cylinder, Pinball, etc.)"]
    FlowClass --> Solver["Transient Solver<br/>(SemiImplicitBDF, etc.)"]
    
    FlowEnv --> Actions["Actions<br/>(Control Inputs)"]
    FlowEnv --> Observations["Observations<br/>(Sensor Outputs)"]
    FlowEnv --> Rewards["Rewards<br/>(Objective Functions)"]
```

### Configuration Examples

Typical environment configuration for reinforcement learning:

```python
env_config = {
    "flow": hgym.Cylinder,
    "flow_config": {
        "Re": 100,
        "mesh": "medium",
        "observation_type": "lift_drag"
    },
    "solver": hgym.SemiImplicitBDF,
    "solver_config": {
        "dt": 1e-2
    }
}
```

Sources: [test/test_cavity.py:52-64](), [test/test_pinball.py:64-73](), [test/test_step.py:59-68]()

---

# Page: Cylinder Flow

# Cylinder Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/pressure-probes.py](examples/cylinder/pressure-probes.py)
- [hydrogym/firedrake/__init__.py](hydrogym/firedrake/__init__.py)
- [hydrogym/firedrake/envs/cavity/flow.py](hydrogym/firedrake/envs/cavity/flow.py)
- [hydrogym/firedrake/envs/cylinder/flow.py](hydrogym/firedrake/envs/cylinder/flow.py)
- [hydrogym/firedrake/envs/pinball/flow.py](hydrogym/firedrake/envs/pinball/flow.py)
- [hydrogym/firedrake/envs/step/flow.py](hydrogym/firedrake/envs/step/flow.py)
- [test/test_cyl.py](test/test_cyl.py)

</details>



This document covers the cylinder flow environments in HydroGym, which simulate fluid flow around circular cylinders with various actuation mechanisms. These environments serve as fundamental benchmarks for flow control and reinforcement learning applications in fluid dynamics.

For information about other flow environments like three-cylinder configurations, see [Pinball Flow](#3.2). For solver configuration and time integration methods, see [Transient Solvers](#4.1).

## Flow Configurations

HydroGym provides two distinct cylinder flow configurations implemented as separate classes that inherit from a common base:

### Class Hierarchy

```mermaid
classDiagram
    class CylinderBase {
        +DEFAULT_REYNOLDS: 100
        +DEFAULT_MESH: "medium"
        +MAX_CONTROL: varies
        +TAU: 0.0556
        +compute_forces() tuple[float]
        +shear_force() float
        +cyl_velocity_field*
    }
    
    class RotaryCylinder {
        +MAX_CONTROL: 0.5π
        +cyl_velocity_field: tangential_velocity
        +num_inputs: 1
    }
    
    class Cylinder {
        +MAX_CONTROL: 0.1
        +cyl_velocity_field: blowing_suction
        +num_inputs: 1
    }
    
    CylinderBase <|-- RotaryCylinder
    CylinderBase <|-- Cylinder
```

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:27-89](), [hydrogym/firedrake/envs/cylinder/flow.py:202-213](), [hydrogym/firedrake/envs/cylinder/flow.py:215-252]()

### Rotating Cylinder

The `RotaryCylinder` class implements flow around a cylinder that can rotate about its axis. The control input directly corresponds to the angular velocity of the cylinder surface.

**Key characteristics:**
- **Control mechanism**: Tangential velocity at cylinder surface
- **Control range**: ±0.5π rad/s 
- **Boundary condition**: `u_cylinder = ω × r × tangent_vector`
- **Physical interpretation**: Direct rotation of the cylinder

### Stationary Cylinder with Blowing/Suction

The `Cylinder` class implements flow around a stationary cylinder with localized blowing/suction actuation following the approach of Rabault et al. (2019).

**Key characteristics:**
- **Control mechanism**: Normal velocity jets at specific angular positions
- **Control range**: ±0.1 (dimensionless velocity)
- **Jet configuration**: Two 10-degree jets at top (θ=π/2) and bottom (θ=-π/2)
- **Boundary condition**: Normal velocity proportional to cosine profile

## Control Mechanisms

### Rotation Control Implementation

```mermaid
flowchart TD
    control_input["Control Input ω"] --> theta_calc["θ = atan2(y,x)"]
    theta_calc --> tangent_vel["u_tangent = ω × R × (-sin(θ), cos(θ))"]
    tangent_vel --> boundary_condition["DirichletBC on CYLINDER"]
    
    boundary_condition --> navier_stokes["Navier-Stokes Solver"]
    navier_stokes --> flow_field["Updated Flow Field"]
```

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:207-213]()

### Blowing/Suction Control Implementation

```mermaid
flowchart TD
    control_input["Control Input u_ctrl"] --> jet_profile["Cosine Profile Generation"]
    jet_profile --> theta_up["Upper Jet: θ = π/2 ± π/18"]
    jet_profile --> theta_lo["Lower Jet: θ = -π/2 ± π/18"]
    
    theta_up --> amplitude_up["A_up = π/(2ωR²) × cos(π(θ-π/2)/ω)"]
    theta_lo --> amplitude_lo["A_lo = π/(2ωR²) × cos(π(θ+π/2)/ω)"]
    
    amplitude_up --> normal_vel["u_normal = (A_up + A_lo) × normal_vector"]
    amplitude_lo --> normal_vel
    
    normal_vel --> boundary_condition["DirichletBC on CYLINDER"]
    boundary_condition --> navier_stokes["Navier-Stokes Solver"]
```

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:227-252]()

## Observations and Force Computation

### Force Calculation

Both cylinder configurations provide lift and drag force coefficients as primary observations:

```mermaid
flowchart LR
    flow_state["Flow State q = (u,p)"] --> stress_tensor["σ = -pI + (1/Re)∇u"]
    stress_tensor --> surface_force["F = -∫ σ·n ds"]
    surface_force --> lift_drag["CL = 2F_y, CD = 2F_x"]
    
    lift_drag --> observations["Observation Vector [CL, CD]"]
```

The force computation integrates the stress tensor over the cylinder surface using the boundary integral:

**Lift coefficient**: `CL = 2 ∫ (-σ·n)_y ds(CYLINDER)`
**Drag coefficient**: `CD = 2 ∫ (-σ·n)_x ds(CYLINDER)`

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:97-115]()

### Observation Configuration

| Observation Type | Function | Outputs | Description |
|------------------|----------|---------|-------------|
| `lift_drag` | `compute_forces()` | 2 | Lift and drag coefficients |
| `vorticity_probes` | Custom probes | Variable | Vorticity at specified points |
| `pressure_probes` | Custom probes | Variable | Pressure at specified points |

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:49-64](), [examples/cylinder/pressure-probes.py:23-35]()

## Physical Parameters and Configuration

### Default Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `DEFAULT_REYNOLDS` | 100 | Reynolds number Re = UL/ν |
| `DEFAULT_MESH` | "medium" | Computational mesh resolution |
| `DEFAULT_DT` | 0.01 | Default time step |
| `TAU` | 0.0556 | Actuator time constant (0.01 × shedding period) |

### Mesh Options

The cylinder flow environments support three mesh resolutions:
- **coarse**: Fast computation, suitable for testing
- **medium**: Standard resolution for most applications  
- **fine**: High accuracy for detailed studies

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:28-34](), [test/test_cyl.py:9-15]()

### Domain Geometry

```mermaid
graph TD
    subgraph domain["Computational Domain"]
        cylinder["Cylinder (R=0.5)"]
        inlet["Inlet (left)"]
        outlet["Outlet (right)"] 
        freestream["Freestream (top/bottom)"]
    end
    
    subgraph boundary_ids["Boundary IDs"]
        fluid["FLUID = 1"]
        inlet_id["INLET = 2"]
        free_id["FREESTREAM = 3"]
        outlet_id["OUTLET = 4"]
        cyl_id["CYLINDER = 5"]
    end
```

**Sources:** [hydrogym/firedrake/envs/cylinder/flow.py:36-42]()

## Integration with HydroGym Framework

### Solver Compatibility

```mermaid
flowchart TD
    cylinder_flow["Cylinder/RotaryCylinder"] --> flow_config["FlowConfig Interface"]
    flow_config --> steady_solver["NewtonSolver"]
    flow_config --> transient_solver["SemiImplicitBDF"]
    flow_config --> linearized_solver["LinearizedBDF"]
    
    steady_solver --> steady_state["Steady-State Solutions"]
    transient_solver --> time_integration["Time Integration"]
    linearized_solver --> stability_analysis["Linear Stability Analysis"]
```

**Sources:** [test/test_cyl.py:17-25](), [test/test_cyl.py:27-43](), [test/test_cyl.py:106-114]()

### Reinforcement Learning Integration

The cylinder flows integrate seamlessly with the `FlowEnv` interface for RL applications:

```python
env_config = {
    "flow": hgym.Cylinder,
    "flow_config": {"mesh": "medium"},
    "solver": hgym.SemiImplicitBDF,
    "solver_config": {"dt": 1e-2}
}
env = hgym.FlowEnv(env_config)
```

**Sources:** [test/test_cyl.py:85-104]()

### Control System Integration

Both cylinder configurations support feedback control through the `integrate()` function:

```mermaid
flowchart LR
    observations["Observations [CL, CD]"] --> controller["Controller Function"]
    controller --> control_input["Control Input"]
    control_input --> actuator["DampedActuator (τ=0.0556)"]
    actuator --> boundary_conditions["Cylinder Boundary Conditions"]
    boundary_conditions --> flow_solver["Flow Solver"]
    flow_solver --> observations
```

**Sources:** [test/test_cyl.py:58-83](), [hydrogym/firedrake/envs/cylinder/flow.py:33-34]()

## Validation and Testing

The cylinder flow implementations include comprehensive validation tests:

- **Steady-state validation**: Drag coefficient verification at Re=100
- **Rotation effects**: Lift generation under cylinder rotation
- **Control integration**: Feedback control loop functionality
- **Linearization**: Matrix assembly for stability analysis

Expected drag coefficient for stationary cylinder at Re=100: `CD ≈ 1.284`

**Sources:** [test/test_cyl.py:17-25](), [test/test_cyl.py:27-43]()

---

# Page: Pinball Flow

# Pinball Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/pressure-probes.py](examples/cylinder/pressure-probes.py)
- [examples/demo/checkpoint-coarse.h5](examples/demo/checkpoint-coarse.h5)
- [examples/demo/checkpoint.h5](examples/demo/checkpoint.h5)
- [examples/pinball/run-transient.py](examples/pinball/run-transient.py)
- [hydrogym/firedrake/__init__.py](hydrogym/firedrake/__init__.py)
- [hydrogym/firedrake/envs/cavity/flow.py](hydrogym/firedrake/envs/cavity/flow.py)
- [hydrogym/firedrake/envs/cylinder/flow.py](hydrogym/firedrake/envs/cylinder/flow.py)
- [hydrogym/firedrake/envs/pinball/flow.py](hydrogym/firedrake/envs/pinball/flow.py)
- [hydrogym/firedrake/envs/step/flow.py](hydrogym/firedrake/envs/step/flow.py)

</details>



## Purpose and Scope

This page documents the Pinball flow environment in HydroGym, which simulates fluid flow around three cylinders arranged in a triangular configuration. The Pinball flow represents a canonical example of chaotic fluid dynamics with multiple control inputs, making it particularly valuable for testing multi-input control strategies and reinforcement learning algorithms in complex flow scenarios.

For single-cylinder flow control, see [Cylinder Flow](#3.1). For other flow environments with different control characteristics, see [Flow Environments](#3).

## Physical Configuration

The Pinball flow environment consists of three cylinders arranged in an equilateral triangular pattern within a fluid domain. Each cylinder can be independently rotated to provide control actuation, creating a complex multi-input flow control problem.

### Geometry and Parameters

```mermaid
graph TB
    subgraph "Pinball Domain"
        Cyl1[Cylinder1<br/>x0=0, y0=0]
        Cyl2[Cylinder2<br/>x0=1.3, y0=0.75]
        Cyl3[Cylinder3<br/>x0=1.3, y0=-0.75]
        
        Inlet["Inlet<br/>Uniform Flow"]
        Outlet["Outlet<br/>Zero Pressure"]
        Freestream["Freestream<br/>Symmetry BC"]
    end
    
    subgraph "Control Inputs"
        Omega1["ω₁<br/>Rotation Rate"]
        Omega2["ω₂<br/>Rotation Rate"]
        Omega3["ω₃<br/>Rotation Rate"]
    end
    
    subgraph "Observations"
        Forces["Lift/Drag Forces<br/>CL[3], CD[3]"]
        TotalDrag["Total Drag<br/>Objective Function"]
    end
    
    Inlet --> Cyl1
    Inlet --> Cyl2
    Inlet --> Cyl3
    
    Omega1 --> Cyl1
    Omega2 --> Cyl2
    Omega3 --> Cyl3
    
    Cyl1 --> Forces
    Cyl2 --> Forces
    Cyl3 --> Forces
    
    Forces --> TotalDrag
```

The `Pinball` class defines the geometric configuration with three cylinders of radius 0.5, positioned at specific coordinates to form an equilateral triangle pattern. The domain includes standard fluid flow boundaries with inlet, outlet, and freestream conditions.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:15-33]()

### Domain Labels and Boundary Conditions

| Boundary | Label | Condition Type | Value |
|----------|-------|----------------|-------|
| Fluid Domain | `FLUID = 1` | Interior | Navier-Stokes equations |
| Inlet | `INLET = 2` | Dirichlet | `(1.0, 0.0)` uniform flow |
| Freestream | `FREESTREAM = 3` | Symmetry | Zero normal velocity |
| Outlet | `OUTLET = 4` | Dirichlet | Zero pressure |
| Cylinders | `CYLINDER = (5, 6, 7)` | Dirichlet | Tangential velocity |

Sources: [hydrogym/firedrake/envs/pinball/flow.py:20-24]()

## Control and Actuation

The Pinball environment provides three independent rotational control inputs, one for each cylinder. This multi-input configuration enables complex control strategies and provides a challenging benchmark for reinforcement learning algorithms.

### Control Implementation

```mermaid
graph TD
    subgraph "Control Interface"
        ControlState["control_state<br/>Array[3]"]
        NumInputs["num_inputs<br/>Property = 3"]
        MaxControl["MAX_CONTROL<br/>= 10.0"]
    end
    
    subgraph "Actuation Implementation"
        ScaledDirichletBC1["ScaledDirichletBC<br/>Cylinder 1"]
        ScaledDirichletBC2["ScaledDirichletBC<br/>Cylinder 2"]
        ScaledDirichletBC3["ScaledDirichletBC<br/>Cylinder 3"]
    end
    
    subgraph "Velocity Field Generation"
        TangentialVel["Tangential Velocity<br/>u_bc = (-r*sin(θ), r*cos(θ))"]
        AngleCalc["Angle Calculation<br/>θ = atan2(y-y0, x-x0)"]
    end
    
    ControlState --> ScaledDirichletBC1
    ControlState --> ScaledDirichletBC2
    ControlState --> ScaledDirichletBC3
    
    ScaledDirichletBC1 --> TangentialVel
    ScaledDirichletBC2 --> TangentialVel
    ScaledDirichletBC3 --> TangentialVel
    
    TangentialVel --> AngleCalc
```

The control mechanism uses `ScaledDirichletBC` objects to apply time-varying boundary conditions on each cylinder surface. Each cylinder's rotation rate is controlled independently through tangential velocity boundary conditions.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:49-63](), [hydrogym/firedrake/envs/pinball/flow.py:65-67]()

### Actuator Dynamics

The control inputs are filtered through a `DampedActuator` system with time constant `TAU = 0.05`, providing smooth actuation dynamics and preventing numerical instabilities from sudden control changes.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:31]()

## Observations and Measurements

The Pinball environment provides comprehensive force measurements from all three cylinders, making it suitable for multi-objective control and analysis of complex flow interactions.

### Force Computation

```mermaid
graph LR
    subgraph "Flow State"
        FlowFunction["q<br/>Mixed Function"]
        VelocityField["u<br/>Velocity"]
        PressureField["p<br/>Pressure"]
    end
    
    subgraph "Force Calculation"
        StressTensor["σ(u,p)<br/>Stress Tensor"]
        SurfaceForce["force = -σ·n<br/>Surface Traction"]
        Integration["∫ force·ds<br/>Surface Integration"]
    end
    
    subgraph "Output"
        LiftCoeffs["CL[3]<br/>Lift Coefficients"]
        DragCoeffs["CD[3]<br/>Drag Coefficients"]
        ObsVector["[CL₁, CL₂, CL₃, CD₁, CD₂, CD₃]"]
    end
    
    FlowFunction --> VelocityField
    FlowFunction --> PressureField
    
    VelocityField --> StressTensor
    PressureField --> StressTensor
    
    StressTensor --> SurfaceForce
    SurfaceForce --> Integration
    
    Integration --> LiftCoeffs
    Integration --> DragCoeffs
    
    LiftCoeffs --> ObsVector
    DragCoeffs --> ObsVector
```

The `compute_forces` method calculates dimensionless lift and drag coefficients for each cylinder using surface integration of the stress tensor. The observation vector contains six elements: three lift coefficients followed by three drag coefficients.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:96-104](), [hydrogym/firedrake/envs/pinball/flow.py:75-83]()

### Objective Function

The default objective function is the sum of drag coefficients from all three cylinders, providing a single scalar metric for optimization:

```python
def evaluate_objective(self, q=None):
    CL, CD = self.compute_forces(q=q)
    return sum(CD)
```

Sources: [hydrogym/firedrake/envs/pinball/flow.py:116-118]()

## Implementation Details

### Class Hierarchy

```mermaid
graph TD
    PDEBase["PDEBase<br/>Abstract Interface"]
    FlowConfig["FlowConfig<br/>Firedrake Implementation"]
    Pinball["Pinball<br/>Three-Cylinder Flow"]
    
    PDEBase --> FlowConfig
    FlowConfig --> Pinball
    
    subgraph "Key Methods"
        InitBCs["init_bcs()<br/>Boundary Conditions"]
        ComputeForces["compute_forces()<br/>Force Integration"]
        ConfigureObs["configure_observations()<br/>Observation Setup"]
        Render["render()<br/>Visualization"]
    end
    
    Pinball --> InitBCs
    Pinball --> ComputeForces
    Pinball --> ConfigureObs
    Pinball --> Render
```

The `Pinball` class extends `FlowConfig` and implements the abstract interface defined by `PDEBase`. It provides specialized implementations for multi-cylinder flow physics and control.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:15]()

### Default Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `DEFAULT_REYNOLDS` | 30 | Reynolds number for low-Re chaotic flow |
| `DEFAULT_MESH` | "medium" | Computational mesh resolution |
| `DEFAULT_DT` | 1e-2 | Time step size |
| `MAX_CONTROL` | 10.0 | Maximum rotation rate |
| `TAU` | 0.05 | Actuator time constant |

The low Reynolds number (30) is chosen to ensure chaotic flow behavior while maintaining computational efficiency.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:16-31]()

## Usage Examples

### Basic Transient Simulation

```python
import hydrogym.firedrake as hgym

# Create Pinball environment
flow = hgym.Pinball(Re=30, mesh="fine")

# Define controller
def controller(t, obs):
    return [0.0, 1.0, 1.0]  # Rotate cylinders 2 and 3

# Run simulation
hgym.integrate(
    flow,
    t_span=(0, 10.0),
    dt=0.1,
    method="BDF",
    controller=controller
)
```

Sources: [examples/pinball/run-transient.py:11-60]()

### Observation Logging

The environment supports comprehensive logging of lift and drag coefficients for all cylinders:

```python
def log_postprocess(flow):
    obs = flow.get_observations()
    CL = obs[:3]  # Lift coefficients
    CD = obs[3:]  # Drag coefficients
    return *CL, *CD

log = hgym.utils.io.LogCallback(
    postprocess=log_postprocess,
    filename="pinball_forces.dat"
)
```

Sources: [examples/pinball/run-transient.py:18-32]()

## Comparison with Other Flow Environments

### Control Characteristics

| Environment | Inputs | Outputs | Control Type | Complexity |
|-------------|--------|---------|--------------|------------|
| Cylinder | 1 | 2 | Rotation/Blowing | Low |
| **Pinball** | **3** | **6** | **Multi-rotation** | **High** |
| Cavity | 1 | 1 | Blowing/suction | Medium |
| Step | 1 | 1 | Blowing/suction | Medium |

The Pinball environment provides the highest control complexity with three independent inputs and six observation outputs, making it ideal for testing multi-input control strategies and reinforcement learning algorithms.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:65-67](), [hydrogym/firedrake/envs/cylinder/flow.py:46-47]()

### Reynolds Number Regimes

The Pinball environment operates in the low Reynolds number regime (Re ≈ 30) where chaotic flow behavior emerges naturally, contrasting with the cylinder environment's higher Reynolds numbers (Re ≈ 100-200) that focus on vortex shedding control.

Sources: [hydrogym/firedrake/envs/pinball/flow.py:16](), [hydrogym/firedrake/envs/cylinder/flow.py:28]()

---

# Page: Cavity Flow

# Cavity Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cavity/stability.py](examples/cavity/stability.py)
- [examples/cavity/unsteady.py](examples/cavity/unsteady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/envs/__init__.py](hydrogym/firedrake/envs/__init__.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)
- [test/test_cavity.py](test/test_cavity.py)
- [test/test_pinball.py](test/test_pinball.py)
- [test/test_step.py](test/test_step.py)

</details>



This document covers the lid-driven cavity flow environment implementation in HydroGym, including its physical characteristics, configuration options, control mechanisms, and integration with solvers and reinforcement learning systems. The cavity flow serves as a fundamental benchmark problem in computational fluid dynamics and provides a controlled environment for studying flow transitions, stability, and control.

For information about other flow environments, see [Cylinder Flow](#3.1), [Pinball Flow](#3.2), and [Step Flow](#3.4). For details on solver implementation, see [Transient Solvers](#4.1) and [Steady-State Solvers](#4.2).

## Physical Description

The lid-driven cavity flow represents fluid motion within a square cavity where the top boundary (lid) moves with constant velocity while the other three walls remain stationary. This configuration creates a primary recirculating vortex and, at higher Reynolds numbers, additional secondary vortices in the corners.

```mermaid
graph TB
    subgraph cavity["Cavity Geometry"]
        lid["Moving Lid (u = U_lid)"]
        left["Stationary Wall<br/>(u = 0)"]
        right["Stationary Wall<br/>(u = 0)"]
        bottom["Stationary Wall<br/>(u = 0)"]
        
        lid --- left
        lid --- right
        left --- bottom
        right --- bottom
    end
    
    subgraph physics["Flow Characteristics"]
        primary["Primary Recirculating Vortex"]
        corner1["Corner Vortex 1"]
        corner2["Corner Vortex 2"]
        transition["Flow Transition<br/>Re_critical ≈ 8000"]
    end
    
    subgraph control["Control Mechanism"]
        actuation["Boundary Actuation<br/>on Lid Velocity"]
        response["Flow Response<br/>TKE, Vorticity"]
    end
    
    cavity --> physics
    physics --> control
```

The cavity flow exhibits well-documented flow transitions as Reynolds number increases, making it valuable for studying flow stability and control effectiveness.

Sources: [examples/cavity/unsteady.py:1-64](), [examples/cavity/stability.py:1-180]()

## Implementation Architecture

The `Cavity` class implements the lid-driven cavity flow environment, inheriting from the base `FlowConfig` class and providing specialized boundary conditions and control mechanisms.

```mermaid
graph TB
    subgraph base["Base Framework"]
        FlowConfig["FlowConfig<br/>(Firedrake Implementation)"]
        PDEBase["PDEBase<br/>(Abstract Interface)"]
    end
    
    subgraph cavity_impl["Cavity Implementation"]
        Cavity["Cavity<br/>Lid-driven cavity flow"]
        mesh_options["Mesh Options<br/>coarse, medium, fine"]
        boundary_conditions["Boundary Conditions<br/>Moving lid, stationary walls"]
        control_interface["Control Interface<br/>set_control(), get_observations()"]
    end
    
    subgraph solvers["Compatible Solvers"]
        NewtonSolver["NewtonSolver<br/>Steady-state solutions"]
        SemiBDF["SemiImplicitBDF<br/>Transient integration"]
        LinearizedBDF["LinearizedBDF<br/>Linearized dynamics"]
    end
    
    subgraph analysis["Analysis Capabilities"]
        stability["Stability Analysis<br/>Eigenvalue computation"]
        tke_objective["TKE Objective<br/>Turbulent kinetic energy"]
        observations["Observations<br/>Flow measurements"]
    end
    
    PDEBase <|-- FlowConfig
    FlowConfig <|-- Cavity
    
    Cavity --> mesh_options
    Cavity --> boundary_conditions
    Cavity --> control_interface
    
    Cavity --> NewtonSolver
    Cavity --> SemiBDF
    Cavity --> LinearizedBDF
    
    Cavity --> stability
    Cavity --> tke_objective
    Cavity --> observations
```

Sources: [test/test_cavity.py:1-68](), [hydrogym/firedrake/envs/__init__.py:1-7]()

## Configuration Parameters

The `Cavity` class supports multiple configuration options for different simulation requirements and computational resources.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `Re` | float | 100 | Reynolds number |
| `mesh` | str | "medium" | Mesh resolution: "coarse", "medium", "fine" |
| `velocity_order` | int | 2 | Finite element order for velocity |
| `restart` | str | None | Path to checkpoint file for restart |

### Mesh Resolutions

Different mesh resolutions provide trade-offs between computational cost and accuracy:

```mermaid
graph LR
    subgraph mesh_types["Mesh Resolution Options"]
        coarse["coarse<br/>Low DOF<br/>Fast computation"]
        medium["medium<br/>Moderate DOF<br/>Balanced accuracy"]
        fine["fine<br/>High DOF<br/>High accuracy"]
    end
    
    subgraph applications["Typical Applications"]
        testing["Testing & Development<br/>→ coarse"]
        validation["Validation Studies<br/>→ medium"]
        production["Production Runs<br/>→ fine"]
        stability_analysis["Stability Analysis<br/>→ fine"]
    end
    
    coarse --> testing
    medium --> validation
    fine --> production
    fine --> stability_analysis
```

Sources: [test/test_cavity.py:7-12](), [examples/cavity/solve-steady.py:6](), [examples/cavity/stability.py:23-27]()

## Control and Actuation

The cavity flow supports boundary actuation through modification of the lid velocity, enabling active flow control studies.

### Control Interface

```mermaid
graph TB
    subgraph control_system["Control System Interface"]
        set_control["flow.set_control(control_value)"]
        get_observations["flow.get_observations()"]
        evaluate_objective["flow.evaluate_objective()"]
    end
    
    subgraph actuation["Actuation Mechanism"]
        lid_velocity["Lid Velocity Modification<br/>U_lid = U_base + control"]
        boundary_update["Boundary Condition Update"]
    end
    
    subgraph feedback["Feedback Measurements"]
        tke_measurement["TKE (Turbulent Kinetic Energy)"]
        flow_field["Velocity/Pressure Fields"]
        vorticity["Vorticity Magnitude"]
    end
    
    set_control --> lid_velocity
    lid_velocity --> boundary_update
    
    get_observations --> tke_measurement
    get_observations --> flow_field
    evaluate_objective --> tke_measurement
```

The control system allows for both open-loop and closed-loop control strategies, with the primary objective being turbulent kinetic energy minimization.

Sources: [test/test_cavity.py:21-25](), [test/test_cavity.py:40-50]()

## Simulation Types

The cavity flow environment supports multiple simulation approaches depending on research objectives.

### Steady-State Solutions

For computing base flows and equilibrium states:

```mermaid
graph TB
    subgraph steady_workflow["Steady-State Workflow"]
        init_flow["flow = hgym.Cavity(Re=Re, mesh=mesh)"]
        create_solver["solver = hgym.NewtonSolver(flow)"]
        solve["qB = solver.solve()"]
        save_result["flow.save_checkpoint()"]
    end
    
    subgraph ramp_strategy["Reynolds Number Ramping"]
        re_init["Re_init = [500, 1000, 2000, 4000, 7500]"]
        ramp_loop["for Re in Re_init:<br/>  flow.Re.assign(Re)<br/>  solver.solve()"]
        final_state["Final steady state at target Re"]
    end
    
    init_flow --> create_solver
    create_solver --> solve
    solve --> save_result
    
    re_init --> ramp_loop
    ramp_loop --> final_state
```

High Reynolds number flows require continuation strategies to ensure convergence.

Sources: [examples/cavity/solve-steady.py:1-34](), [examples/cavity/unsteady.py:14-26]()

### Transient Simulations

For studying temporal dynamics and unsteady behavior:

```mermaid
graph TB
    subgraph transient_setup["Transient Setup"]
        base_flow["Load/Compute Base Flow"]
        perturbation["Add Initial Perturbation<br/>rng.normal(space, 0.0, 1e-2)"]
        time_params["Set dt, t_span, callbacks"]
    end
    
    subgraph integration["Time Integration"]
        integrate_call["hgym.integrate(flow, t_span, dt, callbacks)"]
        monitor["Monitor: CFL, KE, TKE, Memory"]
        output["Output: Statistics, Checkpoints"]
    end
    
    subgraph analysis["Analysis Outputs"]
        kinetic_energy["Kinetic Energy Evolution"]
        tke_evolution["TKE Evolution"]
        cfl_monitoring["CFL Number Monitoring"]
    end
    
    base_flow --> perturbation
    perturbation --> time_params
    time_params --> integrate_call
    integrate_call --> monitor
    monitor --> output
    
    output --> kinetic_energy
    output --> tke_evolution
    output --> cfl_monitoring
```

Sources: [examples/cavity/unsteady.py:27-63](), [examples/cavity/run-transient.py:1-65]()

### Stability Analysis

For linear stability analysis and eigenvalue computation:

```mermaid
graph TB
    subgraph stability_setup["Stability Analysis Setup"]
        base_computation["Compute/Load Base Flow"]
        analysis_params["Set Krylov dimension, shift σ"]
        solver_config["Configure eigenvalue solver"]
    end
    
    subgraph computation["Eigenvalue Computation"]
        direct_modes["hgym.utils.stability_analysis()<br/>Direct modes"]
        adjoint_modes["Adjoint modes (optional)"]
        convergence["Check eigenvalue convergence"]
    end
    
    subgraph results["Results Storage"]
        eigenvalues["Save eigenvalues (λ_real, λ_imag)"]
        eigenvectors["Save eigenvectors (real, imag)"]
        residuals["Save convergence residuals"]
    end
    
    base_computation --> analysis_params
    analysis_params --> solver_config
    solver_config --> direct_modes
    direct_modes --> adjoint_modes
    adjoint_modes --> convergence
    
    convergence --> eigenvalues
    convergence --> eigenvectors
    convergence --> residuals
```

Sources: [examples/cavity/stability.py:76-180]()

## FlowEnv Integration

The cavity flow integrates seamlessly with the reinforcement learning framework through the `FlowEnv` interface.

### RL Environment Configuration

```mermaid
graph TB
    subgraph env_config["Environment Configuration"]
        flow_spec["'flow': hgym.Cavity"]
        flow_config["'flow_config': {<br/>  'mesh': 'medium',<br/>  'Re': 10<br/>}"]
        solver_spec["'solver': hgym.SemiImplicitBDF"]
        solver_config["'solver_config': {<br/>  'dt': 1e-4<br/>}"]
    end
    
    subgraph rl_interface["RL Interface"]
        flowenv["env = hgym.FlowEnv(env_config)"]
        step_method["obs, reward, done, info = env.step(action)"]
        observation_space["Observation: TKE, flow measurements"]
        action_space["Action: lid velocity control"]
    end
    
    subgraph training_loop["Training Loop"]
        agent_action["action = agent.get_action(obs)"]
        env_step["obs, reward = env.step(action)"]
        agent_update["agent.update(obs, reward)"]
    end
    
    flow_spec --> flowenv
    flow_config --> flowenv
    solver_spec --> flowenv
    solver_config --> flowenv
    
    flowenv --> step_method
    step_method --> observation_space
    step_method --> action_space
    
    agent_action --> env_step
    env_step --> agent_update
    agent_update --> agent_action
```

Sources: [test/test_cavity.py:52-68]()

## Computational Considerations

### Reynolds Number Ranges

The cavity flow implementation supports a wide range of Reynolds numbers with appropriate computational strategies:

| Re Range | Flow Regime | Computational Strategy | Typical Applications |
|----------|-------------|----------------------|---------------------|
| 10-100 | Steady laminar | Direct Newton solve | Testing, validation |
| 100-1000 | Steady/weakly unsteady | Newton with ramping | Control development |
| 1000-8000 | Transitional | Transient from steady | Stability studies |
| 8000+ | Turbulent/chaotic | Long transient runs | Complex control, RL |

### Time Step Considerations

Time step selection depends on Reynolds number and simulation objectives:

```mermaid
graph TB
    subgraph timestep_selection["Time Step Selection"]
        cfl_constraint["CFL < 1.0<br/>dt < h/|u|_max"]
        accuracy_requirement["Accuracy requirement<br/>Δt ~ O(10^-3 - 10^-5)"]
        computational_cost["Computational cost<br/>Balance accuracy vs. speed"]
    end
    
    subgraph typical_values["Typical dt Values"]
        low_re["Re < 1000: dt = 1e-3"]
        medium_re["Re ~ 1000-5000: dt = 1e-4"]
        high_re["Re > 5000: dt = 2.5e-4"]
    end
    
    cfl_constraint --> typical_values
    accuracy_requirement --> typical_values
    computational_cost --> typical_values
```

Sources: [examples/cavity/unsteady.py:29](), [test/test_cavity.py:30](), [examples/cavity/run-transient.py:49]()

## Usage Examples

### Basic Transient Simulation

The simplest usage involves creating a cavity flow and running a transient simulation:

```python
flow = hgym.Cavity(Re=500, mesh="medium")
hgym.integrate(flow, t_span=(0, 1.0), dt=1e-4)
```

### Controlled Simulation

For active control applications:

```python
flow = hgym.Cavity(Re=50, mesh="medium")
solver = hgym.SemiImplicitBDF(flow, dt=1e-4)

for iter in range(num_steps):
    observations = flow.get_observations()
    control = controller_function(observations)
    flow = solver.step(iter, control=control)
```

### High Reynolds Number Workflow

For challenging high-Re simulations requiring steady-state ramping and long transient runs:

```python
# 1. Ramp to steady state
Re_targets = [500, 1000, 2000, 4000, 7500]
flow = hgym.Cavity(Re=7500, mesh="fine")
solver = hgym.NewtonSolver(flow)

for Re in Re_targets:
    flow.Re.assign(Re)
    flow.qB.assign(solver.solve())

# 2. Run transient with perturbation
rng = fd.RandomGenerator(fd.PCG64(seed=1234))
flow.q += rng.normal(flow.mixed_space, 0.0, 1e-2)
hgym.integrate(flow, t_span=(0, 500), dt=2.5e-4, callbacks=callbacks)
```

Sources: [test/test_cavity.py:28-37](), [test/test_cavity.py:40-50](), [examples/cavity/unsteady.py:19-63]()

---

# Page: Step Flow

# Step Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/pressure-probes.py](examples/cylinder/pressure-probes.py)
- [hydrogym/firedrake/__init__.py](hydrogym/firedrake/__init__.py)
- [hydrogym/firedrake/envs/__init__.py](hydrogym/firedrake/envs/__init__.py)
- [hydrogym/firedrake/envs/cavity/flow.py](hydrogym/firedrake/envs/cavity/flow.py)
- [hydrogym/firedrake/envs/cylinder/flow.py](hydrogym/firedrake/envs/cylinder/flow.py)
- [hydrogym/firedrake/envs/pinball/flow.py](hydrogym/firedrake/envs/pinball/flow.py)
- [hydrogym/firedrake/envs/step/flow.py](hydrogym/firedrake/envs/step/flow.py)
- [test/test_cavity.py](test/test_cavity.py)
- [test/test_pinball.py](test/test_pinball.py)
- [test/test_step.py](test/test_step.py)

</details>



This document describes the backwards-facing step flow environment implementation in HydroGym, focusing on the `Step` class and its associated computational fluid dynamics modeling capabilities. The step flow represents a canonical separated flow configuration commonly used for studying flow control, stability analysis, and turbulent noise amplification.

For information about other flow environments, see [Cylinder Flow](#3.1), [Pinball Flow](#3.2), and [Cavity Flow](#3.3). For details on the underlying solver implementations, see [Transient Solvers](#4.1).

## Physical System

The backwards-facing step flow consists of a channel with a sudden expansion, creating a separated flow region downstream of the step. This geometry generates complex flow phenomena including separation, reattachment, and potential instabilities that make it valuable for control system validation and noise studies.

The `Step` class implements this configuration with specific geometric parameters, boundary conditions, and physical modeling approaches tailored for control applications.

```mermaid
graph TD
    subgraph "Physical Domain"
        Inlet["Inlet Boundary<br/>Parabolic Profile"]
        Step["Backwards Step<br/>Sudden Expansion"]
        Separation["Separation Zone<br/>Recirculation"]
        Reattachment["Reattachment Point<br/>Flow Recovery"]
        Outlet["Outlet Boundary<br/>Zero Pressure"]
    end
    
    subgraph "Control Elements"
        ControlBC["Control Boundary<br/>Blowing/Suction"]
        NoiseForcing["Body Force Noise<br/>Gaussian Distribution"]
    end
    
    subgraph "Sensing Elements"
        StressSensor["Wall Stress Sensor<br/>Downstream Wall"]
        WallBoundary["No-Slip Walls<br/>Viscous Effects"]
    end
    
    Inlet --> Step
    Step --> Separation
    Separation --> Reattachment
    Reattachment --> Outlet
    
    ControlBC --> Separation
    NoiseForcing --> Separation
    StressSensor --> WallBoundary
```

Sources: [hydrogym/firedrake/envs/step/flow.py:14-26]()

## Implementation Architecture

The `Step` class inherits from `FlowConfig` and implements the backwards-facing step flow through specialized boundary conditions, forcing terms, and observation functions.

```mermaid
graph TB
    subgraph "HydroGym Framework"
        FlowConfig["FlowConfig<br/>Abstract Base Class"]
        PDEBase["PDEBase<br/>Core Interface"]
    end
    
    subgraph "Step Implementation"
        StepClass["Step<br/>Backwards-Facing Step"]
        StepInit["__init__()<br/>Noise Configuration"]
        StepBCs["init_bcs()<br/>Boundary Conditions"]
        StepObs["configure_observations()<br/>Stress Sensors"]
    end
    
    subgraph "Boundary Conditions"
        InletBC["bcu_inflow<br/>Parabolic Profile"]
        WallBC["bcu_noslip<br/>No-Slip Walls"]
        ControlBC["bcu_actuation<br/>ScaledDirichletBC"]
        OutletBC["bcp_outflow<br/>Zero Pressure"]
    end
    
    subgraph "Forcing and Noise"
        BodyForce["body_force<br/>Gaussian Spatial Profile"]
        NoiseState["noise_state<br/>Filtered White Noise"]
        RNG["rng<br/>PCG64 Generator"]
    end
    
    subgraph "Observations"
        WallStress["wall_stress_sensor()<br/>Shear Integration"]
        Objective["evaluate_objective()<br/>Fluctuation Energy"]
    end
    
    FlowConfig <|-- StepClass
    PDEBase <|-- FlowConfig
    
    StepClass --> StepInit
    StepClass --> StepBCs
    StepClass --> StepObs
    
    StepBCs --> InletBC
    StepBCs --> WallBC
    StepBCs --> ControlBC
    StepBCs --> OutletBC
    
    StepInit --> BodyForce
    StepInit --> NoiseState
    StepInit --> RNG
    
    StepObs --> WallStress
    StepObs --> Objective
```

Sources: [hydrogym/firedrake/envs/step/flow.py:14-57](), [hydrogym/firedrake/envs/step/flow.py:94-143]()

## Configuration Parameters

The `Step` class defines several key configuration parameters that control the physical and numerical aspects of the simulation:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `DEFAULT_REYNOLDS` | 600 | Reynolds number for the flow |
| `DEFAULT_MESH` | "fine" | Computational mesh resolution |
| `DEFAULT_DT` | 1e-2 | Time step size |
| `MAX_CONTROL` | 0.1 | Maximum control input magnitude |
| `TAU` | 0.005 | Controller damping time constant |

The class also defines domain boundary labels used for applying boundary conditions:

| Label | Value | Description |
|-------|-------|-------------|
| `FLUID` | 1 | Fluid domain interior |
| `INLET` | 2 | Inlet boundary |
| `OUTLET` | 3 | Outlet boundary |
| `WALL` | 4 | No-slip wall boundaries |
| `CONTROL` | 5 | Control actuation boundary |
| `SENSOR` | 6 | Stress sensor boundary |

Sources: [hydrogym/firedrake/envs/step/flow.py:28-44]()

## Boundary Conditions

The step flow implements a comprehensive set of boundary conditions that capture the physical behavior of the separated flow system.

### Static Boundary Conditions

The `init_bcs` method establishes the fundamental flow boundary conditions:

- **Inlet**: Parabolic velocity profile representing fully developed channel flow
- **Walls**: No-slip conditions on solid boundaries
- **Outlet**: Zero pressure reference condition

### Control Actuation

The control boundary implements blowing/suction actuation through a `ScaledDirichletBC` that applies a velocity profile designed for flow separation control.

```mermaid
graph LR
    subgraph "Boundary Condition Setup"
        InitBCs["init_bcs()<br/>Function Spaces"]
        StaticBCs["Static BCs<br/>Flow Physics"]
        ControlBCs["Control BCs<br/>Actuation"]
    end
    
    subgraph "Static Conditions"
        InletProfile["U_inf<br/>Parabolic Profile"]
        NoSlipWalls["bcu_noslip<br/>Zero Velocity"]
        ZeroPressure["bcp_outflow<br/>Reference"]
    end
    
    subgraph "Control System"
        ActuationProfile["u_bc<br/>Velocity Profile"]
        ScaledBC["ScaledDirichletBC<br/>Control Scaling"]
        ControlState["control_state<br/>Input Values"]
    end
    
    InitBCs --> StaticBCs
    InitBCs --> ControlBCs
    
    StaticBCs --> InletProfile
    StaticBCs --> NoSlipWalls
    StaticBCs --> ZeroPressure
    
    ControlBCs --> ActuationProfile
    ControlBCs --> ScaledBC
    ControlBCs --> ControlState
```

Sources: [hydrogym/firedrake/envs/step/flow.py:94-111](), [hydrogym/firedrake/envs/step/flow.py:135-143]()

## Noise Modeling

The `Step` class includes sophisticated noise modeling capabilities for studying flow response to random perturbations and noise amplification characteristics.

### Noise Implementation

The noise system consists of:
- **White noise generation**: Using Firedrake's `PCG64` random number generator
- **Low-pass filtering**: Through a first-order filter with time constant `noise_tau`
- **Spatial distribution**: Gaussian profile centered at a specific location
- **Body force coupling**: Integration into the Navier-Stokes equations

### Noise Configuration

The noise parameters are configurable through the constructor:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `noise_amplitude` | 1.0 | Amplitude scaling factor |
| `noise_time_constant` | 10 * TAU | Filter time constant |
| `noise_seed` | None | Random seed for reproducibility |

The `advance_time` method implements the noise generation and filtering process, ensuring consistent random values across MPI processes.

```mermaid
graph TD
    subgraph "Noise Generation Pipeline"
        MPIRank0["MPI Rank 0<br/>Generate Sample"]
        MPIBcast["MPI Broadcast<br/>Synchronize"]
        NoiseFilter["First-Order Filter<br/>Low-Pass"]
        SpatialProfile["Gaussian Profile<br/>Localized Forcing"]
        BodyForce["body_force<br/>UFL Expression"]
    end
    
    subgraph "Random Number Generation"
        PCG64["PCG64 Generator<br/>Firedrake RNG"]
        StandardNormal["standard_normal()<br/>White Noise"]
        NoiseSeed["noise_seed<br/>Reproducibility"]
    end
    
    subgraph "Filtering Process"
        NoiseState["noise_state<br/>Filtered Value"]
        TimeDynamics["dx/dt = (w-x)/tau<br/>Filter Equation"]
        NoiseAmplitude["noise_amplitude<br/>Scaling Factor"]
    end
    
    PCG64 --> StandardNormal
    NoiseSeed --> PCG64
    StandardNormal --> MPIRank0
    MPIRank0 --> MPIBcast
    MPIBcast --> NoiseFilter
    NoiseFilter --> NoiseState
    NoiseState --> TimeDynamics
    NoiseAmplitude --> TimeDynamics
    TimeDynamics --> SpatialProfile
    SpatialProfile --> BodyForce
```

Sources: [hydrogym/firedrake/envs/step/flow.py:47-57](), [hydrogym/firedrake/envs/step/flow.py:113-128](), [hydrogym/firedrake/envs/step/flow.py:67-75]()

## Observation Functions

The step flow provides specialized observation functions for monitoring flow behavior and implementing feedback control systems.

### Wall Stress Sensor

The primary observation function is the `wall_stress_sensor`, which computes the integral of wall-normal shear stress on the downstream sensor boundary. This measurement is particularly relevant for detecting flow separation and reattachment dynamics.

The sensor implements the mathematical expression:
```
m = -∫ (∇u₀ · n) ds
```

where `u₀` is the streamwise velocity component and `n` is the wall-normal vector.

### Objective Function

The `evaluate_objective` method computes the fluctuation kinetic energy relative to a base flow state, providing a measure of flow unsteadiness:

```
KE = 0.5 ∫ |u - uB|² dx
```

This objective function requires both the current flow state `q` and a base flow state `qB`, necessitating the inclusion of `"qB"` in the `FUNCTIONS` tuple.

Sources: [hydrogym/firedrake/envs/step/flow.py:145-151](), [hydrogym/firedrake/envs/step/flow.py:153-161](), [hydrogym/firedrake/envs/step/flow.py:32-33]()

## Usage Examples

### Basic Integration

The step flow can be integrated using the high-level `integrate` function:

```python
flow = hgym.Step(Re=600, mesh="fine")
hgym.integrate(flow, t_span=(0, 1.0), dt=1e-3)
```

### Control System Implementation

For feedback control applications, the solver can be used directly with custom control logic:

```python
flow = hgym.Step(Re=600, mesh="fine")
solver = hgym.SemiImplicitBDF(flow, dt=1e-3)

for iter in range(num_steps):
    observation = flow.get_observations()
    control_input = controller_function(observation)
    flow = solver.step(iter, control=control_input)
```

### Reinforcement Learning Environment

The step flow integrates with the RL framework through the `FlowEnv` interface:

```python
env_config = {
    "flow": hgym.Step,
    "flow_config": {"mesh": "fine", "Re": 600},
    "solver": hgym.SemiImplicitBDF,
}
env = hgym.FlowEnv(env_config)
```

Sources: [test/test_step.py:29-37](), [test/test_step.py:47-56](), [test/test_step.py:59-71]()

## Mesh Configurations

The step flow provides three mesh configurations with different computational requirements and accuracy characteristics:

| Mesh | Outlet Length | Elements | Computational Cost | Validation Status |
|------|--------------|----------|-------------------|-------------------|
| `"coarse"` | L=15 | 81k | Low | Testing only (~5% error) |
| `"medium"` | L=25 | 110k | Medium | General use |
| `"fine"` | L=25 | 223k | High | Validated reference |

The "fine" mesh closely matches the configuration used in the reference literature (Boujo & Gallaire 2015) and should be used for production simulations requiring high accuracy.

Sources: [hydrogym/firedrake/envs/step/flow.py:17-26]()

---

# Page: Solvers and Time Integration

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

# Page: Transient Solvers

# Transient Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/demo/run-transient.py](examples/demo/run-transient.py)
- [hydrogym/firedrake/solvers/__init__.py](hydrogym/firedrake/solvers/__init__.py)
- [hydrogym/firedrake/solvers/base.py](hydrogym/firedrake/solvers/base.py)
- [hydrogym/firedrake/solvers/bdf_ext.py](hydrogym/firedrake/solvers/bdf_ext.py)
- [hydrogym/firedrake/solvers/integrate.py](hydrogym/firedrake/solvers/integrate.py)

</details>



This document covers the BDF-based time integration methods for solving transient Navier-Stokes equations in HydroGym. The focus is on the `SemiImplicitBDF` and `LinearizedBDF` solver classes, their mathematical foundations, and configuration options.

For steady-state solution methods, see [Steady-State Solvers](#4.2). For the high-level integration interface and callback systems, see [Integration Interface](#4.3).

## Overview

HydroGym implements Backward Difference Formula (BDF) methods for time integration of fluid dynamics problems. These methods are implicit, high-order accurate, and well-suited for stiff systems like the Navier-Stokes equations.

The transient solver architecture consists of:

```mermaid
graph TD
    TransientSolver["TransientSolver<br/>(hydrogym.core)"]
    NSTransientSolver["NavierStokesTransientSolver<br/>(base.py)"]
    SemiImplicitBDF["SemiImplicitBDF<br/>(bdf_ext.py)"]
    LinearizedBDF["LinearizedBDF<br/>(bdf_ext.py)"]
    
    TransientSolver --> NSTransientSolver
    NSTransientSolver --> SemiImplicitBDF
    SemiImplicitBDF --> LinearizedBDF
    
    Integration["integrate()<br/>(integrate.py)"]
    Integration --> SemiImplicitBDF
    Integration --> LinearizedBDF
```

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:1-232](), [hydrogym/firedrake/solvers/base.py:67-94](), [hydrogym/firedrake/solvers/integrate.py:1-23]()

## BDF Method Foundation

The BDF methods use backward difference formulas to approximate time derivatives. The implementation supports orders 1, 2, and 3 with corresponding coefficients:

| Order | α (BDF coefficient) | β (BDF history) | β (EXT extrapolation) |
|-------|-------|-------|-------|
| 1 | 1.0 | [1.0] | [1.0] |
| 2 | 3/2 | [2.0, -1/2] | [2.0, -1.0] |
| 3 | 11/6 | [3.0, -3/2, 1/3] | [3.0, -3.0, 1.0] |

The time derivative approximation is: `u_t = (α * u[n+1] - Σ(β_i * u[n+1-i])) / dt`

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:13-23]()

## SemiImplicitBDF Class

### Class Structure

```mermaid
graph TD
    SemiImplicitBDF["SemiImplicitBDF"]
    
    Methods["Key Methods"]
    Methods --> initialize_functions["initialize_functions()"]
    Methods --> initialize_operators["initialize_operators()"]
    Methods --> step["step()"]
    Methods --> make_order_k_solver["_make_order_k_solver()"]
    
    Attributes["Key Attributes"]
    Attributes --> k["k (BDF order)"]
    Attributes --> dt["dt (time step)"]
    Attributes --> u_prev["u_prev (solution history)"]
    Attributes --> petsc_solver["petsc_solver"]
    Attributes --> startup_solvers["startup_solvers"]
    
    Stabilization["Stabilization"]
    Stabilization --> StabilizationType["StabilizationType"]
    Stabilization --> stabilize_weak_form["_stabilize_weak_form()"]
```

### Constructor Parameters

The `SemiImplicitBDF` constructor accepts:

- `flow`: `FlowConfig` instance defining the problem
- `dt`: Time step size
- `order`: BDF order (1, 2, or 3, default: 3)
- `stabilization`: Stabilization method ("default", "none", "gls", "supg")
- `rtol`: Krylov solver relative tolerance (default: 1e-6)

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:26-50]()

### Time Stepping Algorithm

The semi-implicit BDF scheme uses:

1. **Extrapolation**: Wind velocity `w` is extrapolated from previous solutions
2. **BDF time derivative**: `u_t = (α * u[n+1] - u_BDF) / dt`
3. **Semi-implicit treatment**: Convection uses extrapolated velocity, diffusion is implicit

The weak form implemented is:
```
∫ u_t·v dx + ∫ (w·∇u)·v dx + ∫ σ(u,p):ε(v) dx + ∫ (∇·u)s dx = ∫ f·v dx
```

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:117-140]()

### Schur Complement Preconditioning

The solver uses a Schur complement preconditioner for the mixed velocity-pressure system:

```mermaid
graph TD
    LinearSystem["Mixed Linear System<br/>[A B; C 0][u; p] = [f; g]"]
    
    Preconditioner["Schur Complement<br/>Preconditioner"]
    
    VelocityBlock["Velocity Block<br/>fieldsplit_0"]
    VelocityBlock --> ILU["ILU (serial)<br/>Block Jacobi (parallel)"]
    
    SchurBlock["Schur Complement<br/>fieldsplit_1"]
    SchurBlock --> Hypre["Hypre AMG<br/>Multigrid"]
    
    KrylovSolver["FGMRES<br/>Outer Solver"]
    
    LinearSystem --> Preconditioner
    Preconditioner --> VelocityBlock
    Preconditioner --> SchurBlock
    Preconditioner --> KrylovSolver
```

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:73-102]()

## LinearizedBDF Class

### Purpose and Formulation

`LinearizedBDF` extends `SemiImplicitBDF` for problems linearized around a base flow `qB`. This is useful for:

- Linear stability analysis
- Perturbation dynamics
- Reduced-order modeling

The linearized weak form becomes:
```
∫ u_t·v dx + ∫ (uB·∇u)·v dx + ∫ (u·∇uB)·v dx + ∫ σ(u,p):ε(v) dx + ∫ (∇·u)s dx = ∫ f·v dx
```

### Key Differences from SemiImplicitBDF

```mermaid
graph TD
    SemiImplicitBDF["SemiImplicitBDF<br/>Nonlinear convection<br/>(w·∇u)"]
    LinearizedBDF["LinearizedBDF<br/>Linearized convection<br/>(uB·∇u + u·∇uB)"]
    
    BaseFlow["Base Flow qB<br/>Steady solution"]
    LinearizedBDF --> BaseFlow
    
    Stabilization["Stabilization<br/>Forced to 'linearized_*'"]
    LinearizedBDF --> Stabilization
    
    BoundaryConditions["Linearized BCs<br/>flow.linearize_bcs()"]
    LinearizedBDF --> BoundaryConditions
```

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:173-218]()

## Configuration Options

### Stabilization Methods

The solvers support various stabilization schemes through the `stabilization` parameter:

| Method | Description | Use Case |
|--------|-------------|----------|
| `"none"` | No stabilization | Well-resolved meshes |
| `"gls"` | Galerkin Least Squares | General purpose |
| `"supg"` | Streamline Upwind Petrov-Galerkin | Convection-dominated |
| `"default"` | Flow-specific default | Recommended |

For `LinearizedBDF`, stabilization is automatically prefixed with `"linearized_"`.

### Solver Parameters

The PETSc solver parameters can be customized:

```python
solver_parameters = {
    "ksp_type": "fgmres",
    "ksp_rtol": 1e-6,
    "pc_type": "fieldsplit",
    "pc_fieldsplit_type": "schur",
    # ... additional parameters
}
```

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:83-98](), [hydrogym/firedrake/solvers/bdf_ext.py:177-181]()

## Startup Procedure

BDF methods of order > 1 require multiple previous solutions. The implementation handles this through:

1. **Order 1 startup**: First time step uses BDF1
2. **Order 2 startup**: Second time step uses BDF2  
3. **Full order**: Subsequent steps use the requested order

This ensures stability and accuracy from the beginning of the simulation.

```mermaid
graph TD
    Start["t = 0<br/>Initial Condition"]
    
    Step1["t = dt<br/>BDF1 (Order 1)"]
    Step2["t = 2*dt<br/>BDF2 (Order 2)"]
    Step3["t = 3*dt<br/>BDF3 (Order 3)"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> StepN["t = n*dt<br/>BDF3 (Order 3)"]
    
    StartupSolvers["startup_solvers[]<br/>Lower-order solvers"]
    MainSolver["petsc_solver<br/>Full-order solver"]
    
    Step1 --> StartupSolvers
    Step2 --> StartupSolvers
    Step3 --> MainSolver
    StepN --> MainSolver
```

Sources: [hydrogym/firedrake/solvers/bdf_ext.py:146-162]()

## Usage Example

A typical transient simulation workflow:

```python
# Create flow configuration
flow = hgym.Cylinder(Re=100, mesh="medium")

# Direct solver usage
solver = hgym.SemiImplicitBDF(
    flow=flow,
    dt=0.01,
    order=3,
    stabilization="default"
)

# Or through integrate() function
hgym.integrate(
    flow,
    t_span=(0, 10.0),
    dt=0.01,
    method="BDF",
    order=3,
    callbacks=[log_callback]
)
```

Sources: [examples/demo/run-transient.py:47-54](), [hydrogym/firedrake/solvers/integrate.py:11-22]()

---

# Page: Steady-State Solvers

# Steady-State Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)
- [test/test_cyl.py](test/test_cyl.py)

</details>



This document explains the steady-state solution methods available in HydroGym for computing time-independent solutions to the Navier-Stokes equations. These solvers use Newton-Raphson iteration to find equilibrium states that serve as base flows for stability analysis, control design, and initialization of transient simulations.

For time-dependent integration methods, see [Transient Solvers](#4.1). For the high-level integration interface that orchestrates both steady and transient solving, see [Integration Interface](#4.3).

## Newton-Raphson Solver

The `NewtonSolver` class implements Newton-Raphson iteration for finding steady-state solutions to the nonlinear Navier-Stokes equations. This solver is essential for computing base flows at specific Reynolds numbers, which serve as reference states for linearization, stability analysis, and flow control applications.

```mermaid
graph TB
    subgraph "Abstract Framework"
        PDEBase["PDEBase<br/>Abstract PDE Interface"]
        FlowConfig["FlowConfig<br/>Firedrake Implementation"]
    end
    
    subgraph "Steady-State Solving"
        NewtonSolver["NewtonSolver<br/>Newton-Raphson Iteration"]
        StabilizationMethods["Stabilization Methods<br/>GLS, SUPG, None"]
        SolverParams["solver_parameters<br/>SNES Configuration"]
    end
    
    subgraph "Flow Configurations"
        Cylinder["Cylinder Flow"]
        Cavity["Cavity Flow"] 
        Step["Step Flow"]
        Pinball["Pinball Flow"]
    end
    
    subgraph "Applications"
        BaseFlow["Base Flow Computation"]
        Linearization["Linearization<br/>for Stability Analysis"]
        Initialization["Transient Initialization"]
    end
    
    PDEBase --> FlowConfig
    FlowConfig --> NewtonSolver
    
    NewtonSolver --> StabilizationMethods
    NewtonSolver --> SolverParams
    
    Cylinder --> NewtonSolver
    Cavity --> NewtonSolver
    Step --> NewtonSolver
    Pinball --> NewtonSolver
    
    NewtonSolver --> BaseFlow
    BaseFlow --> Linearization
    BaseFlow --> Initialization
```

The `NewtonSolver` accepts a flow configuration and applies Newton's method to solve the discretized steady Navier-Stokes equations. The solver supports various stabilization techniques and can be configured with PETSc SNES solver parameters for fine-tuned convergence control.

**Sources:** [test/test_cyl.py:17-25](), [examples/cavity/solve-steady.py:19-28](), [examples/step/solve-steady.py:25-34]()

## Reynolds Number Continuation

For flows at high Reynolds numbers, direct Newton iteration from an initial guess often fails to converge due to the strong nonlinearity of the Navier-Stokes equations. HydroGym implements Reynolds number continuation (parameter ramping) to overcome this challenge by gradually increasing the Reynolds number from a low value where convergence is easily achieved.

```mermaid
graph LR
    subgraph "Continuation Process"
        Re1["Re = 500<br/>Initial Low Re"]
        Re2["Re = 1000<br/>Intermediate"]
        Re3["Re = 2000<br/>Intermediate"]
        Re4["Re = 4000<br/>Intermediate"]
        Re5["Re = 7500<br/>Target High Re"]
    end
    
    subgraph "Newton Solves"
        Solve1["Newton Solve<br/>Converges Easily"]
        Solve2["Newton Solve<br/>Previous as Initial Guess"]
        Solve3["Newton Solve<br/>Previous as Initial Guess"]
        Solve4["Newton Solve<br/>Previous as Initial Guess"]
        Solve5["Newton Solve<br/>Final Solution"]
    end
    
    Re1 --> Solve1
    Solve1 --> Re2
    Re2 --> Solve2
    Solve2 --> Re3
    Re3 --> Solve3
    Solve3 --> Re4
    Re4 --> Solve4
    Solve4 --> Re5
    Re5 --> Solve5
```

The continuation process involves creating a sequence of Reynolds numbers and solving at each step, using the previous solution as the initial guess for the next iteration. This approach provides a robust path to high Reynolds number steady states that would otherwise be difficult to compute directly.

**Sources:** [examples/cavity/solve-steady.py:13-28](), [examples/step/solve-steady.py:15-34](), [examples/step/unsteady.py:33-40]()

## Stabilization Methods

Steady-state solvers in HydroGym support multiple stabilization techniques to improve convergence and solution quality, particularly for high Reynolds number flows and convection-dominated problems.

| Stabilization | Description | Use Case |
|---------------|-------------|----------|
| `"none"` | No stabilization | Low Reynolds number, well-resolved meshes |
| `"gls"` | Galerkin Least Squares | General purpose, robust for various flows |
| `"supg"` | Streamline Upwind Petrov-Galerkin | Convection-dominated flows |

The stabilization methods are implemented through the stabilization parameter passed to the `NewtonSolver` constructor and modify the weak form of the equations to improve numerical stability.

```mermaid
graph TB
    subgraph "Stabilization Implementation"
        NavierStokesStabilization["NavierStokesStabilization<br/>Base Class"]
        SUPG["SUPG<br/>Streamline Upwind"]
        GLS["GLS<br/>Galerkin Least Squares"]
    end
    
    subgraph "Stabilization Parameters"
        TauM["tau_M<br/>Momentum Residual Scaling"]
        TauC["tau_C<br/>Continuity Residual Scaling"]
        CellSize["h<br/>Element Size"]
    end
    
    subgraph "Application"
        WeakForm["Weak Form<br/>Navier-Stokes Equations"]
        StabilizedForm["Stabilized Weak Form<br/>Additional Terms"]
    end
    
    NavierStokesStabilization --> SUPG
    NavierStokesStabilization --> GLS
    
    SUPG --> TauM
    GLS --> TauM
    SUPG --> TauC
    GLS --> TauC
    
    TauM --> CellSize
    TauC --> CellSize
    
    WeakForm --> StabilizedForm
    SUPG --> StabilizedForm
    GLS --> StabilizedForm
```

**Sources:** [hydrogym/firedrake/solvers/stabilization.py:157-164](), [examples/cavity/solve-steady.py:21](), [examples/step/solve-steady.py:27]()

## Configuration and Usage Patterns

The `NewtonSolver` provides flexible configuration through solver parameters and supports integration with HydroGym's checkpoint and visualization systems.

### Basic Usage Pattern

```python
# Create flow configuration
flow = hgym.Cavity(Re=7500, mesh="fine")

# Configure Newton solver
solver = hgym.NewtonSolver(
    flow,
    stabilization="gls",
    solver_parameters={"snes_monitor": None}
)

# Solve for steady state
steady_solution = solver.solve()
```

### Reynolds Number Continuation Pattern

```python
# Define continuation sequence
Re_sequence = [500, 1000, 2000, 4000, 7500]
flow = hgym.Cavity(Re=Re_sequence[0], mesh="fine")

solver = hgym.NewtonSolver(flow, stabilization="gls")

# Solve at each Reynolds number
for Re in Re_sequence:
    flow.Re.assign(Re)
    steady_solution = solver.solve()

# Save final result
flow.save_checkpoint("steady_solution.h5")
```

### Solver Parameters Configuration

The solver accepts PETSc SNES parameters for controlling Newton iteration behavior:

| Parameter | Purpose | Common Values |
|-----------|---------|---------------|
| `"snes_monitor"` | Print convergence information | `None` (enable) |
| `"snes_max_it"` | Maximum Newton iterations | `50` |
| `"snes_rtol"` | Relative tolerance | `1e-8` |
| `"snes_atol"` | Absolute tolerance | `1e-10` |

**Sources:** [examples/cavity/solve-steady.py:9-28](), [examples/step/solve-steady.py:11-34](), [examples/cylinder/step_input.py:18-22]()

## Integration with Flow Analysis

Steady-state solutions computed by `NewtonSolver` serve as the foundation for various flow analysis and control applications within the HydroGym ecosystem.

```mermaid
graph TB
    subgraph "Steady-State Solution"
        NewtonSolver["NewtonSolver.solve()"]
        BaseFlow["Base Flow qB"]
    end
    
    subgraph "Analysis Applications"
        Linearization["Linearization<br/>A, M = linearize(flow, qB)"]
        StabilityAnalysis["Stability Analysis<br/>Eigenvalue Problems"]
        ControlDesign["Control Design<br/>LQR, H-infinity"]
    end
    
    subgraph "Simulation Applications"
        TransientInit["Transient Initialization<br/>flow.q.assign(qB)"]
        BaseFlowStorage["Base Flow Reference<br/>flow.qB.assign(qB)"]
        TKEComputation["Turbulent Kinetic Energy<br/>Fluctuation Measurement"]
    end
    
    subgraph "Data Management"
        Checkpointing["Checkpoint Storage<br/>.h5 Files"]
        Visualization["Visualization<br/>.pvd Files"]
    end
    
    NewtonSolver --> BaseFlow
    
    BaseFlow --> Linearization
    BaseFlow --> StabilityAnalysis
    BaseFlow --> ControlDesign
    
    BaseFlow --> TransientInit
    BaseFlow --> BaseFlowStorage
    BaseFlow --> TKEComputation
    
    BaseFlow --> Checkpointing
    BaseFlow --> Visualization
    
    Linearization --> StabilityAnalysis
    StabilityAnalysis --> ControlDesign
```

The computed steady-state solutions are automatically compatible with HydroGym's linearization capabilities, enabling seamless transition from steady-state computation to linear stability analysis and model-based control design.

**Sources:** [test/test_cyl.py:106-113](), [examples/step/unsteady.py:28-42](), [examples/cavity/run-transient.py:15-16]()

---

# Page: Integration Interface

# Integration Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/demo/run-transient.py](examples/demo/run-transient.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/solvers/__init__.py](hydrogym/firedrake/solvers/__init__.py)
- [hydrogym/firedrake/solvers/base.py](hydrogym/firedrake/solvers/base.py)
- [hydrogym/firedrake/solvers/bdf_ext.py](hydrogym/firedrake/solvers/bdf_ext.py)
- [hydrogym/firedrake/solvers/integrate.py](hydrogym/firedrake/solvers/integrate.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)

</details>



This document covers the high-level `integrate()` function, which provides a unified interface for orchestrating time-stepping simulations with monitoring and control capabilities. The integration interface abstracts away solver details while providing flexible configuration options for callbacks, controllers, and numerical methods.

For detailed information about the underlying BDF solvers, see [Transient Solvers](#4.1). For steady-state solution methods, see [Steady-State Solvers](#4.2).

## Function Signature and Core Interface

The `integrate()` function serves as the primary entry point for time-stepping simulations, providing a clean interface that hides the complexity of solver instantiation and configuration.

```mermaid
graph TB
    subgraph "Integration Interface"
        integrate["integrate()"]
        METHODS["METHODS dict"]
        
        subgraph "Method Selection"
            BDF["'BDF' -> SemiImplicitBDF"]
            LinearizedBDF["'LinearizedBDF' -> LinearizedBDF"]
        end
        
        subgraph "Parameters"
            flow["flow: FlowConfig"]
            t_span["t_span: tuple"]
            dt["dt: float"]
            method["method: str"]
            callbacks["callbacks: list"]
            controller["controller: callable"]
            options["**options"]
        end
    end
    
    integrate --> METHODS
    METHODS --> BDF
    METHODS --> LinearizedBDF
    
    flow --> integrate
    t_span --> integrate
    dt --> integrate
    method --> integrate
    callbacks --> integrate
    controller --> integrate
    options --> integrate
```

**Interface Design**

The function signature provides both required and optional parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `flow` | `FlowConfig` | The flow configuration object |
| `t_span` | `tuple` | Time interval as `(t_start, t_end)` |
| `dt` | `float` | Time step size |
| `method` | `str` | Solver method selection |
| `callbacks` | `list` | Monitoring and logging callbacks |
| `controller` | `callable` | Control function `f(t, y) -> control` |
| `**options` | `dict` | Solver-specific configuration |

**Sources:** [hydrogym/firedrake/solvers/integrate.py:11-22]()

## Method Selection and Solver Instantiation

The integration interface uses a registry pattern to map method names to solver classes, allowing for clean extensibility and consistent configuration.

```mermaid
graph LR
    subgraph "Method Registry"
        METHODS_dict[METHODS]
        BDF_key["'BDF'"]
        LinBDF_key["'LinearizedBDF'"]
    end
    
    subgraph "Solver Classes"
        SemiImplicitBDF["SemiImplicitBDF"]
        LinearizedBDF["LinearizedBDF"]
    end
    
    subgraph "Instantiation Process"
        method_lookup["Method Lookup"]
        solver_create["Solver Creation"]
        solve_call["solver.solve()"]
    end
    
    METHODS_dict --> BDF_key
    METHODS_dict --> LinBDF_key
    BDF_key --> SemiImplicitBDF
    LinBDF_key --> LinearizedBDF
    
    method_lookup --> solver_create
    solver_create --> solve_call
    
    SemiImplicitBDF --> solver_create
    LinearizedBDF --> solver_create
```

**Method Registration**

The available methods are defined in a simple dictionary mapping:

- `'BDF'`: Maps to `SemiImplicitBDF` for general-purpose time integration
- `'LinearizedBDF'`: Maps to `LinearizedBDF` for linearized flow analysis

**Error Handling**

The function validates method selection and raises informative errors for unsupported methods.

**Sources:** [hydrogym/firedrake/solvers/integrate.py:5-22]()

## Callback System Integration

The integration interface seamlessly integrates with HydroGym's callback system to provide monitoring, logging, and checkpointing capabilities during simulations.

```mermaid
graph TB
    subgraph "Callback Architecture"
        integrate_func["integrate()"]
        solver_solve["solver.solve()"]
        
        subgraph "Callback Types"
            LogCallback["LogCallback"]
            CheckpointCallback["CheckpointCallback"]
            ParaviewCallback["ParaviewCallback"]
        end
        
        subgraph "Callback Operations"
            postprocess["postprocess()"]
            logging["File/Console Output"]
            checkpointing["HDF5 Checkpoints"]
            visualization["ParaView Output"]
        end
    end
    
    integrate_func --> solver_solve
    solver_solve --> LogCallback
    solver_solve --> CheckpointCallback
    solver_solve --> ParaviewCallback
    
    LogCallback --> postprocess
    LogCallback --> logging
    CheckpointCallback --> checkpointing
    ParaviewCallback --> visualization
```

**Common Callback Patterns**

Most simulations use a combination of callbacks for comprehensive monitoring:

| Callback Type | Purpose | Typical Configuration |
|---------------|---------|----------------------|
| `LogCallback` | Runtime monitoring | Custom `postprocess` function, console/file output |
| `CheckpointCallback` | State persistence | Periodic HDF5 saves for restart capability |
| `ParaviewCallback` | Visualization | Flow field output for post-processing |

**Postprocessing Functions**

Callbacks often use custom postprocessing functions to extract relevant quantities during simulation:

```python
def log_postprocess(flow):
    CL, CD = flow.get_observations()
    mem_usage = psutil.virtual_memory().percent
    return CL, CD, mem_usage
```

**Sources:** [examples/demo/run-transient.py:21-40](), [examples/cavity/run-transient.py:22-43]()

## Controller Integration

The integration interface supports control functions that can modify flow behavior during time-stepping, enabling feedback control and prescribed actuation scenarios.

```mermaid
graph TB
    subgraph "Control Flow"
        integrate_call["integrate() call"]
        solver_step["solver.step()"]
        flow_advance["flow.advance_time()"]
        
        subgraph "Controller Function"
            controller_func["controller(t, y)"]
            control_logic["Control Logic"]
            control_output["Control Values"]
        end
        
        subgraph "Flow Actuation"
            flow_setcontrol["flow.set_control()"]
            boundary_conditions["Boundary Conditions"]
            actuator_dynamics["Actuator Dynamics"]
        end
    end
    
    integrate_call --> solver_step
    solver_step --> flow_advance
    flow_advance --> controller_func
    controller_func --> control_logic
    control_logic --> control_output
    control_output --> flow_setcontrol
    flow_setcontrol --> boundary_conditions
    flow_setcontrol --> actuator_dynamics
```

**Controller Function Interface**

Controllers must implement a specific signature: `controller(t, y) -> control_values`

- `t`: Current simulation time
- `y`: Current flow state (typically not used directly)
- Returns: Control values for actuators

**Control Examples**

Simple step input controller:
```python
def controller(t, y):
    return flow.MAX_CONTROL if t > 5.0 else 0.0
```

Maximum control throughout simulation:
```python
def controller(t, y):
    return [flow.MAX_CONTROL]
```

**Sources:** [examples/cylinder/step_input.py:26-28](), [examples/demo/run-transient.py:43-44]()

## Configuration Options and Solver Parameters

The integration interface forwards additional options to the underlying solver constructors, allowing fine-grained control over numerical parameters.

```mermaid
graph LR
    subgraph "Integration Options"
        integrate_options["**options"]
        
        subgraph "Solver Parameters"
            order["order: int"]
            stabilization["stabilization: str"]
            rtol["rtol: float"]
            qB["qB: Function"]
        end
        
        subgraph "Method-Specific"
            BDF_params["SemiImplicitBDF params"]
            LinBDF_params["LinearizedBDF params"]
        end
    end
    
    integrate_options --> order
    integrate_options --> stabilization
    integrate_options --> rtol
    integrate_options --> qB
    
    order --> BDF_params
    stabilization --> BDF_params
    rtol --> BDF_params
    
    order --> LinBDF_params
    stabilization --> LinBDF_params
    rtol --> LinBDF_params
    qB --> LinBDF_params
```

**Common Configuration Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `order` | `int` | `3` | BDF scheme order (1-3) |
| `stabilization` | `str` | `"default"` | Stabilization method |
| `rtol` | `float` | `1e-6` | Krylov solver tolerance |
| `qB` | `Function` | Required for `LinearizedBDF` | Base flow for linearization |

**Stabilization Options**

Available stabilization methods include:
- `"none"`: No stabilization
- `"supg"`: SUPG stabilization
- `"gls"`: Galerkin least-squares
- `"default"`: Flow-specific default

**Sources:** [examples/cavity/run-transient.py:47-58](), [examples/step/run-transient.py:28-64]()

## Usage Patterns and Examples

The integration interface supports various simulation workflows, from basic transient runs to complex controlled simulations with comprehensive monitoring.

### Basic Transient Simulation

**Simple Integration Pattern**

```mermaid
graph TB
    subgraph "Basic Workflow"
        flow_create["Flow Creation"]
        callback_setup["Callback Setup"]
        integrate_call["integrate() Call"]
        
        subgraph "Minimal Configuration"
            flow_param["FlowConfig"]
            time_param["t_span, dt"]
            basic_callbacks["LogCallback"]
        end
    end
    
    flow_create --> callback_setup
    callback_setup --> integrate_call
    
    flow_param --> integrate_call
    time_param --> integrate_call
    basic_callbacks --> integrate_call
```

**Sources:** [examples/demo/run-transient.py:47-54]()

### Advanced Simulation with Control

**Controlled Simulation Pattern**

```mermaid
graph TB
    subgraph "Advanced Workflow"
        steady_solve["Steady State Solution"]
        controller_setup["Controller Definition"]
        callback_config["Comprehensive Callbacks"]
        integrate_advanced["integrate() with Control"]
        
        subgraph "Advanced Configuration"
            method_select["Method Selection"]
            stab_config["Stabilization Config"]
            control_func["Controller Function"]
            multi_callbacks["Multiple Callback Types"]
        end
    end
    
    steady_solve --> controller_setup
    controller_setup --> callback_config
    callback_config --> integrate_advanced
    
    method_select --> integrate_advanced
    stab_config --> integrate_advanced
    control_func --> integrate_advanced
    multi_callbacks --> integrate_advanced
```

**Sources:** [examples/cylinder/step_input.py:17-62](), [examples/cavity/run-transient.py:51-59]()

### High-Performance Simulation

**Production Simulation Pattern**

For long-running or high-fidelity simulations, the integration interface supports comprehensive monitoring and checkpointing:

- Periodic state checkpointing for restart capability
- Multi-level logging (console and file output)
- Memory usage monitoring
- CFL condition tracking
- Visualization output management

**Sources:** [examples/step/unsteady.py:76-83](), [examples/step/run-transient.py:57-64]()

---

# Page: Reinforcement Learning Integration

# Reinforcement Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [examples/cavity/rllib/common.py](examples/cavity/rllib/common.py)
- [examples/cavity/rllib/ppo_train.py](examples/cavity/rllib/ppo_train.py)
- [examples/cavity/sine-forcing.py](examples/cavity/sine-forcing.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers how HydroGym integrates with reinforcement learning frameworks to enable training of RL agents on fluid dynamics control problems. It focuses on the OpenAI Gym interface implementation, Ray distributed training capabilities, and practical training workflows using algorithms like PPO.

For information about the core flow environments that RL agents interact with, see [Flow Environments](#3). For details about the underlying solver and simulation mechanics, see [Core Architecture](#2).

## Overview

HydroGym provides a standardized interface for reinforcement learning through the `FlowEnv` class, which wraps fluid dynamics simulations as OpenAI Gym environments. The system integrates with Ray RLLib for distributed training and supports custom neural network models for policy and value function approximation.

### RL Integration Architecture

```mermaid
graph TB
    subgraph "RL Framework Layer"
        Agent["RL Agent"]
        RLLib["Ray RLLib"]
        PPO["PPO Algorithm"]
    end
    
    subgraph "HydroGym RL Interface"
        FlowEnv["FlowEnv<br/>(Gym Interface)"]
        EnvConfig["env_config<br/>(Configuration Dict)"]
        CustomModel["TorchCustomModel<br/>(Neural Network)"]
    end
    
    subgraph "Simulation Backend"
        FlowConfig["Flow Configuration<br/>(e.g., CavityEnv)"]
        Solver["Numerical Solver<br/>(IPCS, BDF)"]
        Callbacks["Callback System<br/>(Logging, Monitoring)"]
    end
    
    subgraph "Distributed Computing"
        RayCluster["Ray Cluster<br/>(Head + Workers)"]
        CPUResources["CPU Resources<br/>(Parallel Agents)"]
    end
    
    Agent --> PPO
    PPO --> RLLib
    RLLib --> FlowEnv
    FlowEnv --> EnvConfig
    
    EnvConfig --> FlowConfig
    EnvConfig --> Solver
    EnvConfig --> Callbacks
    
    RLLib --> CustomModel
    CustomModel --> Agent
    
    RLLib <--> RayCluster
    RayCluster --> CPUResources
    
    FlowEnv --> "Observations<br/>(Forces, Pressures)"
    "Actions<br/>(Control Inputs)" --> FlowEnv
    FlowEnv --> "Rewards<br/>(Objective Functions)"
```

**RL Training Data Flow**

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant FlowEnv as "FlowEnv"
    participant Flow as "Flow Simulation"
    participant Solver as "Numerical Solver"
    
    Agent->>FlowEnv: reset()
    FlowEnv->>Flow: Initialize simulation
    Flow->>FlowEnv: Initial observations
    FlowEnv->>Agent: obs, info
    
    loop Training Episode
        Agent->>FlowEnv: step(action)
        FlowEnv->>Flow: Apply control action
        Flow->>Solver: Advance timestep
        Solver->>Flow: Updated state
        Flow->>FlowEnv: Compute observations & reward
        FlowEnv->>Agent: obs, reward, done, info
        Agent->>Agent: Update policy
    end
```

Sources: [examples/cavity/rllib/ppo_train.py:1-92](), [docs/user_docs/ray.rst:1-45]()

## FlowEnv Gym Interface

The `FlowEnv` class serves as the primary interface between HydroGym's fluid dynamics simulations and reinforcement learning frameworks. It implements the OpenAI Gym environment protocol, providing standardized `reset()`, `step()`, and observation/action space definitions.

### Environment Configuration

Environment configuration is handled through the `env_config` dictionary, which specifies the flow type, solver parameters, callbacks, and RL-specific settings:

```python
env_config = {
    "Re": 5000,                                    # Reynolds number
    "checkpoint": "./output/checkpoint.h5",        # Initial condition
    "mesh": "coarse",                              # Mesh resolution
    "callbacks": [log],                            # Monitoring callbacks
    "max_steps": 1000,                             # Episode length
}
```

The configuration system allows flexible specification of:
- **Flow physics**: Reynolds number, boundary conditions, geometry
- **Numerical methods**: Solver type, time step, stabilization
- **RL parameters**: Episode length, observation/action spaces, reward functions
- **Monitoring**: Logging, visualization, checkpointing

Sources: [examples/cavity/rllib/ppo_train.py:38-55]()

## Ray Distributed Training Setup

HydroGym leverages Ray for distributed reinforcement learning training, enabling parallel execution of multiple environment instances across CPU cores or cluster nodes.

### Ray Cluster Configuration

```mermaid
graph TB
    subgraph "Ray Cluster Architecture"
        HeadNode["Head Node<br/>(ray start --head)"]
        Worker1["Worker Node 1<br/>(ray start --address=HEAD_IP)"]
        Worker2["Worker Node 2<br/>(ray start --address=HEAD_IP)"]
        WorkerN["Worker Node N<br/>(ray start --address=HEAD_IP)"]
    end
    
    subgraph "Resource Allocation"
        CPUCores["CPU Cores<br/>(Primary Resource)"]
        Memory["Memory<br/>(Environment State)"]
        Storage["Storage<br/>(Checkpoints, Logs)"]
    end
    
    subgraph "Training Coordination"
        RLLibTrainer["RLLib Trainer<br/>(PPO, SAC, etc.)"]
        EnvInstances["Multiple FlowEnv<br/>Instances"]
        ParameterServer["Parameter Server<br/>(Model Updates)"]
    end
    
    HeadNode --> Worker1
    HeadNode --> Worker2
    HeadNode --> WorkerN
    
    HeadNode --> CPUCores
    Worker1 --> CPUCores
    Worker2 --> CPUCores
    
    RLLibTrainer --> EnvInstances
    EnvInstances --> ParameterServer
    ParameterServer --> RLLibTrainer
```

### Cluster Initialization Sequence

The Ray cluster setup follows a specific initialization pattern:

1. **Head Node Setup**: Initialize the Ray head node with `ray start --head`
2. **Worker Connection**: Connect worker nodes using `ray start --address=HEAD_IP`
3. **Python Integration**: Connect training script with `ray.init(address=HEAD_IP)`
4. **Resource Discovery**: Ray automatically discovers available CPU cores and memory

Key configuration considerations:
- **CPU-Intensive**: HydroGym simulations are CPU-bound, requiring many cores
- **Memory Requirements**: Each environment instance maintains simulation state
- **Network Configuration**: Ensure proper connectivity between cluster nodes

Sources: [docs/user_docs/ray.rst:24-44](), [examples/cavity/rllib/ppo_train.py:23]()

## PPO Training Implementation

The Proximal Policy Optimization (PPO) training implementation demonstrates a complete RL workflow with HydroGym environments.

### Training Configuration Structure

```mermaid
graph TB
    subgraph "PPO Configuration Components"
        EnvSetup["Environment Setup<br/>(CavityEnv, config)"]
        ModelConfig["Model Configuration<br/>(custom_model, layers)"]
        TrainingParams["Training Parameters<br/>(lr, num_workers)"]
        StopCriteria["Stop Criteria<br/>(iterations, reward)"]
    end
    
    subgraph "Execution Modes"
        ManualMode["Manual Training<br/>(Fixed hyperparameters)"]
        TuneMode["Ray Tune<br/>(Hyperparameter search)"]
    end
    
    subgraph "Output Management"
        Checkpoints["Model Checkpoints<br/>(./rllib_checkpoint)"]
        Logging["Training Logs<br/>(TensorBoard, console)"]
        Metrics["Performance Metrics<br/>(reward, timesteps)"]
    end
    
    EnvSetup --> ManualMode
    ModelConfig --> ManualMode
    TrainingParams --> ManualMode
    
    EnvSetup --> TuneMode
    ModelConfig --> TuneMode
    TrainingParams --> TuneMode
    
    ManualMode --> Checkpoints
    TuneMode --> Checkpoints
    ManualMode --> Logging
    TuneMode --> Logging
    
    StopCriteria --> Metrics
```

### PPO Training Loop Implementation

The training implementation supports both manual training loops and automated hyperparameter tuning:

**Manual Training Mode**:
- Fixed learning rate and hyperparameters
- Direct PPO trainer instantiation
- Explicit training iteration control
- Regular checkpoint saving

**Ray Tune Mode**:
- Automated hyperparameter search
- Grid search over learning rates
- TensorBoard integration
- Distributed execution management

Key training parameters:
- `num_workers`: Number of parallel environment instances
- `num_gpus`: GPU allocation (typically 0 for CPU-based simulations)
- `lr`: Learning rate for policy/value function updates
- `stop_iters`: Maximum training iterations
- `stop_reward`: Target performance threshold

Sources: [examples/cavity/rllib/ppo_train.py:63-91]()

## Custom Neural Network Models

HydroGym provides custom PyTorch model implementations optimized for fluid dynamics control tasks.

### TorchCustomModel Architecture

```mermaid
graph TB
    subgraph "Model Inheritance Hierarchy"
        TorchModelV2["TorchModelV2<br/>(RLLib Base)"]
        NNModule["nn.Module<br/>(PyTorch Base)"]
        TorchCustomModel["TorchCustomModel<br/>(Custom Implementation)"]
    end
    
    subgraph "Internal Components"
        TorchFC["TorchFC<br/>(FullyConnectedNetwork)"]
        PolicyHead["Policy Output<br/>(Action Distribution)"]
        ValueHead["Value Function<br/>(State Value)"]
    end
    
    subgraph "Input Processing"
        ObsInput["Observation Input<br/>(Forces, Pressures)"]
        ObsProcessing["Input Processing<br/>(Stacking, Normalization)"]
        FeatureExtraction["Feature Extraction<br/>(Hidden Layers)"]
    end
    
    TorchModelV2 --> TorchCustomModel
    NNModule --> TorchCustomModel
    
    TorchCustomModel --> TorchFC
    TorchFC --> PolicyHead
    TorchFC --> ValueHead
    
    ObsInput --> ObsProcessing
    ObsProcessing --> FeatureExtraction
    FeatureExtraction --> TorchFC
```

### Model Implementation Details

The `TorchCustomModel` class handles several key aspects of neural network integration:

**Observation Processing**: 
- Handles tuple-based observations from fluid dynamics simulations
- Performs tensor stacking and reshaping for neural network compatibility
- Manages observation flattening for fully connected layers

**Architecture Configuration**:
- Delegates to `FullyConnectedNetwork` for standard layer operations
- Supports shared layers between policy and value function (`vf_share_layers`)
- Configurable through RLLib model configuration dictionary

**Forward Pass Implementation**:
- Processes observation dictionaries from FlowEnv
- Handles sequence length management for recurrent models
- Returns policy logits and state representations

The model registration system integrates with RLLib through `ModelCatalog.register_custom_model()`, enabling specification in training configuration.

Sources: [examples/cavity/rllib/common.py:49-69]()

## Environment Integration Patterns

HydroGym environments follow specific patterns for RL integration that ensure compatibility with various algorithms and frameworks.

### Configuration Pattern

| Component | Purpose | Example Values |
|-----------|---------|---------------|
| `flow` | Specifies flow environment class | `hgym.Cavity`, `hgym.Cylinder` |
| `flow_config` | Flow-specific parameters | `{"Re": 5000, "mesh": "coarse"}` |
| `solver` | Numerical solver selection | `hgym.IPCS`, `hgym.SemiImplicitBDF` |
| `solver_config` | Solver parameters | `{"dt": 1e-4, "stabilization": "GLS"}` |
| `callbacks` | Monitoring and logging | `[LogCallback, ParaviewCallback]` |

### Callback Integration

The callback system enables comprehensive monitoring during RL training:

- **LogCallback**: Records simulation metrics (forces, kinetic energy, CFL)
- **ParaviewCallback**: Generates visualization files for post-processing
- **Custom Callbacks**: User-defined monitoring for specific objectives

Callbacks execute at specified intervals and can post-process simulation state to compute derived quantities like vorticity, energy dissipation, or control effectiveness metrics.

Sources: [examples/cavity/sine-forcing.py:29-51](), [examples/cavity/rllib/ppo_train.py:30-36]()

---

# Page: Ray Distributed Training

# Ray Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [examples/cavity/rllib/common.py](examples/cavity/rllib/common.py)
- [examples/cavity/rllib/ppo_train.py](examples/cavity/rllib/ppo_train.py)
- [examples/cavity/sine-forcing.py](examples/cavity/sine-forcing.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the setup and usage of Ray clusters for distributed reinforcement learning training in HydroGym. Ray provides the distributed computing backend that enables parallel training of multiple RL agents across CPU cores and machines.

The focus is on CPU-based distributed training using Ray RLLib with PPO algorithms. For information about specific RL algorithms and training examples, see [PPO Training Examples](#5.2). For details about the core FlowEnv interface that Ray training utilizes, see [FlowEnv Gym Interface](#2.2).

## Ray Cluster Architecture

HydroGym leverages Ray's distributed computing framework to parallelize reinforcement learning training across multiple CPU cores and machines. The system uses a head node/worker node architecture where the head node coordinates training and worker nodes execute environment simulations.

```mermaid
graph TB
    subgraph "Ray Cluster"
        Head["ray start --head<br/>Head Node<br/>Coordinates Training"]
        Worker1["ray start --address=HEAD_IP<br/>Worker Node 1<br/>Runs Environments"]
        Worker2["ray start --address=HEAD_IP<br/>Worker Node 2<br/>Runs Environments"]
        WorkerN["ray start --address=HEAD_IP<br/>Worker Node N<br/>Runs Environments"]
    end
    
    subgraph "Python Training Script"
        RayInit["ray.init(address=HEAD_IP)<br/>Connect to Cluster"]
        PPOTrainer["ppo.PPOTrainer<br/>Training Algorithm"]
        TuneRun["tune.run()<br/>Hyperparameter Search"]
    end
    
    subgraph "HydroGym Integration"
        FlowEnv["hydrogym.env.CavityEnv<br/>Environment Instance"]
        EnvConfig["env_config<br/>Flow Configuration"]
        CustomModel["TorchCustomModel<br/>Neural Network"]
    end
    
    Head --> Worker1
    Head --> Worker2
    Head --> WorkerN
    
    RayInit --> Head
    PPOTrainer --> RayInit
    TuneRun --> RayInit
    
    PPOTrainer --> FlowEnv
    FlowEnv --> EnvConfig
    PPOTrainer --> CustomModel
```

The cluster requires identical Python environments across all nodes, with the same HydroGym installation and dependencies. CPU resources are prioritized over GPU resources due to the computational nature of fluid dynamics simulations.

Sources: [docs/user_docs/ray.rst:1-45](), [examples/cavity/rllib/ppo_train.py:1-92]()

## Training Configuration and Initialization

Ray training in HydroGym is configured through a structured approach that integrates Ray RLLib with HydroGym environments. The configuration system allows for both local debugging and distributed cluster execution.

```mermaid
graph LR
    subgraph "Initialization"
        Args["parser.parse_args()<br/>CLI Arguments"]
        RayInit["ray.init(local_mode=args.local_mode)<br/>Ray Initialization"]
        ModelReg["ModelCatalog.register_custom_model()<br/>Model Registration"]
    end
    
    subgraph "Configuration Dictionary"
        Config["config = {<br/>log_level: DEBUG<br/>env: CavityEnv<br/>env_config: {...}<br/>num_workers: 1<br/>model: {...}<br/>}"]
        EnvConfig["env_config = {<br/>Re: 5000<br/>checkpoint: ./output/checkpoint.h5<br/>mesh: coarse<br/>callbacks: [log]<br/>max_steps: 1000<br/>}"]
        ModelConfig["model = {<br/>custom_model: cav_actor<br/>vf_share_layers: True<br/>}"]
    end
    
    subgraph "Training Mode Selection"
        LocalTrain["PPOTrainer(config=ppo_config)<br/>Manual Training Loop"]
        TuneSearch["tune.run(args.run, config=config)<br/>Automated Grid Search"]
    end
    
    Args --> RayInit
    RayInit --> ModelReg
    ModelReg --> Config
    
    Config --> EnvConfig
    Config --> ModelConfig
    
    Config --> LocalTrain
    Config --> TuneSearch
```

The key configuration parameters include:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `env` | HydroGym environment class | `hydrogym.env.CavityEnv` |
| `env_config` | Flow simulation parameters | `{"Re": 5000, "mesh": "coarse"}` |
| `num_workers` | Parallel environment instances | `1` (CPU cores) |
| `model.custom_model` | Neural network architecture | `"cav_actor"` |
| `num_gpus` | GPU allocation per worker | `0` (CPU-focused) |

Sources: [examples/cavity/rllib/ppo_train.py:38-55](), [examples/cavity/rllib/common.py:9-46]()

## Custom Model Integration

HydroGym integrates custom PyTorch models with Ray RLLib through the `ModelCatalog` registration system. The custom models handle the specific observation and action spaces of fluid dynamics environments.

```mermaid
graph TB
    subgraph "Model Registration"
        ModelCatalog["ModelCatalog.register_custom_model()<br/>cav_actor -> TorchCustomModel"]
    end
    
    subgraph "TorchCustomModel Implementation"
        TorchModel["TorchCustomModel<br/>Inherits TorchModelV2, nn.Module"]
        SubModel["self.torch_sub_model<br/>TorchFC (Fully Connected)"]
        Forward["forward(input_dict, state, seq_lens)<br/>Handles Tuple Observations"]
        ValueFunc["value_function()<br/>Returns Reshaped Values"]
    end
    
    subgraph "Input Processing"
        ObsCheck["isinstance(input_dict[obs], tuple)<br/>Check Observation Type"]
        ObsStack["torch.stack(input_dict[obs], dim=1)<br/>Stack Tuple Observations"]
        ObsFlat["input_dict[obs_flat] = input_dict[obs]<br/>Flatten for Network"]
    end
    
    ModelCatalog --> TorchModel
    TorchModel --> SubModel
    TorchModel --> Forward
    TorchModel --> ValueFunc
    
    Forward --> ObsCheck
    ObsCheck --> ObsStack
    ObsStack --> ObsFlat
```

The `TorchCustomModel` class handles the specific requirements of HydroGym observations, which may come as tuples requiring special processing before being fed to the neural network.

Sources: [examples/cavity/rllib/common.py:49-69](), [examples/cavity/rllib/ppo_train.py:27-28]()

## Training Execution Modes

Ray training supports two primary execution modes: manual training loops for debugging and automated training with hyperparameter search for production runs.

### Manual Training Loop

```mermaid
graph LR
    subgraph "Manual Mode (--no-tune)"
        PPOConfig["ppo.DEFAULT_CONFIG.copy()<br/>Base Configuration"]
        ConfigUpdate["ppo_config.update(config)<br/>Apply Custom Settings"]
        FixedLR["ppo_config[lr] = 1e-3<br/>Fixed Learning Rate"]
        PPOTrainer["ppo.PPOTrainer(config, env)<br/>Create Trainer"]
        TrainLoop["for _ in range(stop_iters):<br/>trainer.train()<br/>trainer.save()"]
    end
    
    PPOConfig --> ConfigUpdate
    ConfigUpdate --> FixedLR
    FixedLR --> PPOTrainer
    PPOTrainer --> TrainLoop
```

### Automated Training with Tune

```mermaid
graph LR
    subgraph "Automated Mode (--tune)"
        TuneRun["tune.run(args.run, config=config, stop=stop)<br/>Grid Search Execution"]
        StopCriteria["stop = {<br/>training_iteration: stop_iters<br/>timesteps_total: stop_timesteps<br/>episode_reward_mean: stop_reward<br/>}"]
        Results["results<br/>Training Results"]
        TestCheck["check_learning_achieved(results)<br/>Validation (if --as-test)"]
    end
    
    StopCriteria --> TuneRun
    TuneRun --> Results
    Results --> TestCheck
```

The choice between modes depends on the use case:
- Manual mode (`--no-tune`): Direct control, easier debugging, fixed hyperparameters
- Automated mode (`--tune`): Grid search, TensorBoard integration, optimal hyperparameter discovery

Sources: [examples/cavity/rllib/ppo_train.py:63-85]()

## Resource Management and Scaling

Ray's resource management in HydroGym prioritizes CPU utilization over GPU resources due to the computational nature of finite element fluid simulations running on Firedrake.

```mermaid
graph TB
    subgraph "Resource Allocation"
        NumWorkers["num_workers: 1<br/>Parallel Environment Instances"]
        NumGPUs["num_gpus: int(os.environ.get(RLLIB_NUM_GPUS, 0))<br/>GPU Allocation"]
        CPUFocus["CPU-Heavy Workloads<br/>Firedrake Simulations"]
    end
    
    subgraph "Environment Configuration"
        MaxSteps["max_steps: 1000<br/>Episode Length Limit"]
        Callbacks["callbacks: [LogCallback]<br/>Monitoring and Logging"]
        Checkpoint["checkpoint: ./output/checkpoint.h5<br/>Simulation State"]
    end
    
    subgraph "Cluster Considerations"
        SameEnv["Identical Python environments<br/>across all nodes"]
        NetworkReq["Network connectivity<br/>between head and workers"]
        Storage["Shared checkpoint storage<br/>for consistency"]
    end
    
    NumWorkers --> CPUFocus
    NumGPUs --> CPUFocus
    CPUFocus --> MaxSteps
    
    MaxSteps --> Callbacks
    Callbacks --> Checkpoint
    
    SameEnv --> NetworkReq
    NetworkReq --> Storage
```

Key scaling considerations:

| Aspect | Requirement | Implementation |
|--------|-------------|----------------|
| CPU Cores | High priority | `num_workers` parameter |
| GPU Usage | Optional/minimal | Environment variable control |
| Memory | Per-worker allocation | Checkpoint management |
| Network | Inter-node communication | Ray cluster networking |
| Storage | Shared state access | HDF5 checkpoints |

Sources: [examples/cavity/rllib/ppo_train.py:49-55](), [docs/user_docs/ray.rst:10-13]()

## Local Development and Debugging

Ray provides a local mode for development and debugging that runs distributed training algorithms on a single machine without cluster setup.

```mermaid
graph LR
    subgraph "Local Mode Setup"
        LocalFlag["--local-mode<br/>CLI Argument"]
        RayInitLocal["ray.init(local_mode=True)<br/>Single Machine Mode"]
        DebugLog["log_level: DEBUG<br/>Detailed Logging"]
    end
    
    subgraph "Development Benefits"
        EasyDebug["Easier debugging<br/>Single process"]
        NoCluster["No cluster setup<br/>required"]
        FastTest["Quick testing<br/>of configurations"]
    end
    
    LocalFlag --> RayInitLocal
    RayInitLocal --> DebugLog
    
    RayInitLocal --> EasyDebug
    RayInitLocal --> NoCluster
    RayInitLocal --> FastTest
```

Local mode maintains the same API and configuration structure as distributed mode while simplifying the development workflow. This allows developers to test training configurations before deploying to distributed clusters.

Sources: [examples/cavity/rllib/common.py:42-46](), [examples/cavity/rllib/ppo_train.py:23]()

---

# Page: PPO Training Examples

# PPO Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/rllib/common.py](examples/cavity/rllib/common.py)
- [examples/cavity/rllib/ppo_train.py](examples/cavity/rllib/ppo_train.py)
- [examples/cavity/sine-forcing.py](examples/cavity/sine-forcing.py)
- [examples/ppo/README.md](examples/ppo/README.md)
- [examples/ppo/cyl.py](examples/ppo/cyl.py)
- [examples/ppo/pendulum.py](examples/ppo/pendulum.py)
- [examples/ppo/ppo.py](examples/ppo/ppo.py)

</details>



This document provides practical examples of using Proximal Policy Optimization (PPO) for training reinforcement learning agents on HydroGym fluid dynamics environments. It covers both Ray RLLib-based distributed training and standalone PPO implementations, demonstrating environment configurations, custom models, and training workflows for fluid control applications.

For information about setting up Ray clusters and distributed computing infrastructure, see [Ray Distributed Training](#5.1). For general reinforcement learning integration concepts, see [Reinforcement Learning Integration](#5).

## PPO Implementation Approaches

HydroGym provides two main approaches for PPO training: Ray RLLib integration for distributed training and standalone custom implementations for research flexibility.

### Training Architecture Overview

```mermaid
graph TB
    subgraph "Ray RLLib Approach"
        RayPPO["ray.rllib.agents.ppo.PPOTrainer"]
        TorchCustomModel["TorchCustomModel"]
        ModelCatalog["ModelCatalog.register_custom_model()"]
        CavityEnv["hydrogym.env.CavityEnv"]
    end
    
    subgraph "Standalone Approach"
        CustomPPO["ppo.ppo()"]
        MLPActorCritic["MLPActorCritic"]
        CylEnv["CylEnv(hydrogym.FlowEnv)"]
        IPCSSolver["hydrogym.firedrake.IPCS"]
    end
    
    subgraph "Common Components" 
        FlowEnv["hydrogym.FlowEnv"]
        LogCallback["hydrogym.io.LogCallback"]
        FlowConfigs["Flow Configurations"]
    end
    
    RayPPO --> TorchCustomModel
    TorchCustomModel --> ModelCatalog
    RayPPO --> CavityEnv
    
    CustomPPO --> MLPActorCritic
    CustomPPO --> CylEnv
    CylEnv --> IPCSSolver
    
    CavityEnv --> FlowEnv
    CylEnv --> FlowEnv
    FlowEnv --> LogCallback
    FlowEnv --> FlowConfigs
```

Sources: [examples/cavity/rllib/ppo_train.py:1-92](), [examples/ppo/cyl.py:1-62](), [examples/ppo/ppo.py:1-529]()

## Ray RLLib PPO Training

The Ray RLLib approach provides production-ready distributed training with built-in monitoring, checkpointing, and hyperparameter tuning capabilities.

### Cavity Flow Training Example

The primary RLLib example trains a PPO agent on the cavity flow environment:

| Component | Implementation | Configuration |
|-----------|----------------|---------------|
| Environment | `hydrogym.env.CavityEnv` | Re=5000, coarse mesh |
| Algorithm | `ray.rllib.agents.ppo` | Default PPO config |
| Model | `TorchCustomModel` | Custom PyTorch architecture |
| Parallelism | `num_workers=1` | Single worker setup |

### Training Configuration Structure

```mermaid
graph LR
    subgraph "ppo_train.py Configuration"
        MainConfig["config dict"]
        EnvConfig["env_config"]
        ModelConfig["model config"]
        StopConfig["stop criteria"]
    end
    
    subgraph "Environment Setup"
        CavityEnv["hydrogym.env.CavityEnv"]
        LogCallback["LogCallback"]
        Checkpoint["checkpoint.h5"]
    end
    
    subgraph "Model Registration"
        ModelCatalog["ModelCatalog.register_custom_model()"]
        TorchCustomModel["TorchCustomModel"]
        FCNet["TorchFC network"]
    end
    
    MainConfig --> EnvConfig
    MainConfig --> ModelConfig
    EnvConfig --> CavityEnv
    EnvConfig --> LogCallback
    EnvConfig --> Checkpoint
    ModelConfig --> ModelCatalog
    ModelCatalog --> TorchCustomModel
    TorchCustomModel --> FCNet
```

Sources: [examples/cavity/rllib/ppo_train.py:38-55](), [examples/cavity/rllib/common.py:49-69]()

The training script supports both manual training loops and automated tuning via Ray Tune:

**Manual Training Mode** (`--no-tune`):
- Uses `ppo.PPOTrainer` directly with fixed learning rate
- Provides step-by-step control over training iterations
- Saves checkpoints after each iteration

**Automated Training Mode** (default):
- Uses `tune.run()` for hyperparameter optimization
- Integrates with TensorBoard for monitoring
- Supports grid search and advanced scheduling

### Custom Model Architecture

The `TorchCustomModel` class demonstrates custom neural network integration:

```python
# From examples/cavity/rllib/common.py:49-69
class TorchCustomModel(TorchModelV2, nn.Module):
    def __init__(self, obs_space, action_space, num_outputs, model_config, name):
        # Delegates to FullyConnectedNetwork
        self.torch_sub_model = TorchFC(obs_space, action_space, num_outputs, model_config, name)
    
    def forward(self, input_dict, state, seq_lens):
        # Handles tuple observations by stacking
        if isinstance(input_dict["obs"], tuple):
            input_dict["obs"] = torch.stack(input_dict["obs"], dim=1)
```

Sources: [examples/cavity/rllib/common.py:49-69]()

## Standalone PPO Implementation

The standalone approach provides a complete PPO implementation optimized for research and educational purposes, offering full control over the training process.

### Custom PPO Architecture

```mermaid
graph TB
    subgraph "ppo.py Core Components"
        PPOMain["ppo()"]
        ActorCritic["MLPActorCritic"]
        PPOBuffer["PPOBuffer"]
        Actor["MLPGaussianActor / MLPCategoricalActor"]
        Critic["MLPCritic"]
    end
    
    subgraph "Training Loop"
        CollectExp["Experience Collection"]
        ComputeLoss["compute_loss_pi() / compute_loss_v()"]
        UpdatePolicy["Policy/Value Updates"]
        GAE["GAE-Lambda Advantages"]
    end
    
    subgraph "Environment Interface"
        EnvFn["env_fn()"]
        GymAPI["OpenAI Gym API"]
        FlowEnv["hydrogym.FlowEnv"]
    end
    
    PPOMain --> ActorCritic
    PPOMain --> PPOBuffer
    ActorCritic --> Actor
    ActorCritic --> Critic
    
    PPOMain --> CollectExp
    CollectExp --> ComputeLoss
    ComputeLoss --> UpdatePolicy
    PPOBuffer --> GAE
    
    PPOMain --> EnvFn
    EnvFn --> GymAPI
    GymAPI --> FlowEnv
```

Sources: [examples/ppo/ppo.py:226-498](), [examples/ppo/ppo.py:111-144](), [examples/ppo/ppo.py:146-224]()

### Cylinder Flow Training Setup

The cylinder flow example demonstrates environment-specific configuration:

```python
# From examples/ppo/cyl.py:11-24
class CylEnv(hydrogym.FlowEnv):
    def __init__(self, env_config):
        config = {
            "flow": hydrogym.firedrake.Cylinder,
            "flow_config": env_config["flow"],
            "solver": hydrogym.firedrake.IPCS,
            "solver_config": env_config["solver"],
        }
        super().__init__(config)
```

### Training Parameters and Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `steps_per_epoch` | 4000 | Experience collection per epoch |
| `epochs` | 50 | Total training epochs |
| `gamma` | 0.99 | Discount factor |
| `clip_ratio` | 0.2 | PPO clipping parameter |
| `pi_lr` | 3e-4 | Policy learning rate |
| `vf_lr` | 1e-3 | Value function learning rate |
| `lam` | 0.97 | GAE-Lambda parameter |

Sources: [examples/ppo/ppo.py:226-244](), [examples/ppo/cyl.py:46-61]()

## Environment Configuration Patterns

### Callback Integration

Both approaches integrate HydroGym's callback system for monitoring and logging:

```mermaid
graph LR
    subgraph "Callback Configuration"
        LogCallback["hydrogym.io.LogCallback"]
        Postprocess["postprocess function"]
        PrintFmt["print format string"]
        Filename["output filename"]
    end
    
    subgraph "Flow Monitoring"
        Observations["flow.collect_observations()"]
        Forces["CL/CD coefficients"]
        Timestep["time step info"]
    end
    
    LogCallback --> Postprocess
    LogCallback --> PrintFmt
    LogCallback --> Filename
    Postprocess --> Observations
    Observations --> Forces
    Observations --> Timestep
```

**Cavity Flow Monitoring**:
```python
# From examples/cavity/rllib/ppo_train.py:30-36
log = hydrogym.io.LogCallback(
    postprocess=lambda flow: flow.collect_observations(),
    nvals=1,
    interval=1,
    print_fmt="t: {0:0.2f},\t\t m: {1:0.3f}",
    filename=None,
)
```

**Cylinder Flow Monitoring**:
```python
# From examples/ppo/cyl.py:26-32
log = hydrogym.firedrake.utils.io.LogCallback(
    postprocess=lambda flow: flow.get_observations(),
    nvals=2,
    interval=10,
    print_fmt="t: {0:0.2f},\t\t CL: {1:0.3f},\t\t CD: {2:0.03f}",
    filename=None,
)
```

Sources: [examples/cavity/rllib/ppo_train.py:30-36](), [examples/ppo/cyl.py:26-32]()

### Flow Environment Parameters

Common configuration patterns across PPO examples:

| Environment | Reynolds Number | Mesh Resolution | Solver | Time Step |
|-------------|-----------------|-----------------|---------|-----------|
| `CavityEnv` | 5000 | coarse | Default | Default |
| `CylEnv` | 100 | coarse | `IPCS` | 1e-3 |

### Checkpoint and Restart Configuration

Both examples demonstrate checkpoint handling:

- **Cavity**: Uses `"checkpoint": "./output/checkpoint.h5"` for state persistence
- **Cylinder**: Uses `"restart": "../demo/checkpoint-coarse.h5"` for initialization from pre-computed base flow

Sources: [examples/cavity/rllib/ppo_train.py:43](), [examples/ppo/cyl.py:38]()

## Training Execution Patterns

### Command Line Interface

The RLLib example provides comprehensive CLI options:

```python
# From examples/cavity/rllib/common.py:9-46
parser.add_argument("--run", type=str, default="PPO")
parser.add_argument("--stop-iters", type=int, default=10000)
parser.add_argument("--stop-timesteps", type=int, default=1000000)
parser.add_argument("--stop-reward", type=float, default=1e8)
parser.add_argument("--tune", action="store_true")
parser.add_argument("--local-mode", action="store_true")
```

### Training Loop Structure

The standalone PPO implementation follows a standard structure:

1. **Setup Phase**: Environment creation, actor-critic initialization, buffer allocation
2. **Experience Collection**: Agent-environment interaction for `steps_per_epoch` steps  
3. **Policy Update**: PPO loss computation and gradient-based optimization
4. **Logging and Checkpointing**: Performance monitoring and model persistence

Sources: [examples/cavity/rllib/common.py:9-46](), [examples/ppo/ppo.py:454-498]()

---

# Page: Control and Analysis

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

# Page: Control Systems

# Control Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/pd-control.py](examples/cylinder/pd-control.py)
- [examples/cylinder/pd-phase-sweep.py](examples/cylinder/pd-phase-sweep.py)
- [examples/cylinder/run-transient.py](examples/cylinder/run-transient.py)
- [test/test_cyl.py](test/test_cyl.py)

</details>



## Purpose and Scope

This document covers the control system components and feedback control strategies available in HydroGym. It focuses on the implementation of classical control algorithms, actuator dynamics, and their integration with fluid flow environments for closed-loop control applications. For reinforcement learning-based control approaches, see [Reinforcement Learning Integration](#5). For stability analysis and linear control design, see [Stability Analysis](#6.2).

## Control System Architecture

The control system framework in HydroGym provides classical feedback control capabilities through the `PDController` class and actuator dynamics integration. The system enables real-time control of flow environments during simulation.

```mermaid
graph TD
    subgraph "Control Framework"
        PDController["PDController<br/>Classical PD Control"]
        CustomController["Custom Controller Functions<br/>User-defined feedback"]
    end
    
    subgraph "Flow Environment Integration"
        FlowEnv["Flow Environment<br/>(Cylinder, Pinball, etc.)"]
        Actuators["Actuator System<br/>DampedActuator"]
        Observations["Observation System<br/>Forces, Sensors"]
    end
    
    subgraph "Numerical Integration"
        IntegrateFunc["integrate()<br/>Main simulation loop"]
        ControllerCallback["Controller Callback<br/>Applied at each timestep"]
    end
    
    subgraph "Control Strategies"
        OppositionControl["Opposition Control<br/>Proportional to lift"]
        PIDControl["PID Control<br/>Proportional-Integral-Derivative"]
        PhaseControl["Phase-based Control<br/>Frequency domain design"]
    end
    
    PDController --> ControllerCallback
    CustomController --> ControllerCallback
    
    ControllerCallback --> IntegrateFunc
    IntegrateFunc --> FlowEnv
    FlowEnv --> Actuators
    FlowEnv --> Observations
    
    Observations --> PDController
    Observations --> CustomController
    
    OppositionControl -.-> CustomController
    PIDControl -.-> PDController
    PhaseControl -.-> PDController
```

Sources: [test/test_cyl.py:6](), [test/test_cyl.py:67-75](), [examples/cylinder/pd-control.py:69-76]()

## PDController Implementation

The `PDController` class provides a classical proportional-derivative controller with built-in filtering and numerical differentiation capabilities.

### Core Components

| Component | Description | Configuration |
|-----------|-------------|---------------|
| Proportional Gain (`kp`) | Direct feedback on current error | Scalar value |
| Derivative Gain (`kd`) | Feedback on rate of change | Scalar value |
| Digital Filter | Anti-aliasing and noise reduction | `filter_type`, `N` parameter |
| Numerical Differentiation | Discrete-time derivative approximation | Based on `dt` timestep |

### Controller Architecture

```mermaid
graph LR
    subgraph "PDController Structure"
        Input["obs<br/>Observation Signal"]
        ProportionalPath["Proportional Path<br/>kp * obs"]
        DerivativePath["Derivative Path<br/>kd * d(obs)/dt"]
        Filter["Digital Filter<br/>bilinear/backward_diff"]
        Output["Control Output<br/>u = kp*obs + kd*d(obs)/dt"]
    end
    
    Input --> ProportionalPath
    Input --> DerivativePath
    DerivativePath --> Filter
    ProportionalPath --> Output
    Filter --> Output
```

### Usage Pattern

The typical PDController initialization follows this pattern:

```python
pd_controller = PDController(
    kp,              # Proportional gain
    kd,              # Derivative gain  
    dt,              # Timestep
    n_steps,         # Total simulation steps
    filter_type="bilinear",  # Filter type
    N=20            # Filter parameter
)
```

Sources: [test/test_cyl.py:67-75](), [examples/cylinder/pd-control.py:69-76](), [examples/cylinder/pd-phase-sweep.py:65-72]()

## Control Integration with Flow Environments

Control systems integrate with flow environments through the `controller` parameter in the `integrate()` function, enabling closed-loop feedback control during simulation.

### Integration Workflow

```mermaid
sequenceDiagram
    participant integrate as "integrate()"
    participant solver as "Solver (BDF)"
    participant flow as "Flow Environment"
    participant controller as "Controller Function"
    participant actuator as "Actuator System"
    
    loop "Each Timestep"
        integrate->>flow: "Get observations"
        flow-->>integrate: "obs (CL, CD, etc.)"
        integrate->>controller: "controller(t, obs)"
        controller-->>integrate: "control_input"
        integrate->>flow: "set_control(control_input)"
        flow->>actuator: "Update actuator state"
        integrate->>solver: "step(control_input)"
        solver->>flow: "Advance flow state"
    end
```

### Controller Function Interface

Controller functions must follow this signature:
```python
def controller(t, obs):
    """
    Args:
        t: Current simulation time
        obs: Observation vector (e.g., [CL, CD])
    Returns:
        control_input: Scalar or array control signal
    """
    return control_input
```

### Example Implementations

**Simple Opposition Control:**
```python
def feedback_ctrl(y, K=0.1):
    CL, CD = y
    return K * CL  # Proportional to lift coefficient
```

**Conditional PD Control:**
```python
def controller(t, obs):
    if t < tf / 2:
        return 0.0  # No control initially
    return pd_controller(t, obs)
```

Sources: [test/test_cyl.py:53-55](), [test/test_cyl.py:77-82](), [examples/cylinder/pd-control.py:79-83]()

## Actuator Dynamics

Flow environments incorporate actuator dynamics to model realistic control input characteristics, including time delays, filtering, and saturation effects.

### Actuator Integration Modes

| Mode | Description | Usage |
|------|-------------|-------|
| `explicit` | Standard explicit integration | Default for most applications |
| `implicit` | Implicit actuator integration | Experimental, for stiff actuator dynamics |

### DampedActuator Properties

The actuator system includes damping characteristics:

- **Damping Coefficient (`k`)**: Controls actuator response time
- **Time Constant (`TAU`)**: Natural response timescale  
- **Integration Method**: Implicit or explicit time stepping

### Actuator Configuration

```python
# Implicit actuator integration (experimental)
flow = hgym.Cylinder(mesh="medium", actuator_integration="implicit")
flow.actuators[0].k = 0  # Modify damping after initialization
```

Sources: [test/test_cyl.py:117-123](), [test/test_cyl.py:126-145]()

## Control Examples and Applications

### PD Control of Cylinder Wake

The canonical example demonstrates PD control applied to suppress vortex shedding behind a rotating cylinder:

**Control Design:**
- **Objective**: Minimize lift fluctuations (CL)
- **Actuator**: Cylinder rotation rate
- **Sensor**: Lift and drag coefficients
- **Controller**: PD with phase compensation

**Parameter Selection:**
```python
k = 2.0          # Base gain magnitude
theta = 4.0      # Phase angle for optimal performance
kp = k * np.cos(theta)  # Proportional gain
kd = k * np.sin(theta)  # Derivative gain
```

### Phase Sweep Control

Advanced control strategies can dynamically adjust controller parameters:

```python
def controller(t, obs):
    # Dynamic phase adjustment
    for j in range(n_phase):
        if t > (j + 1) * ctrl_time:
            pd_controller.kp = k * np.cos(phasors[j])
            pd_controller.kd = k * np.sin(phasors[j])
    return pd_controller(t, obs)
```

### Multi-Environment Support

Control systems work across different flow environments:

- **Cylinder/RotaryCylinder**: Rotation-based actuation
- **Pinball**: Multi-cylinder actuation
- **Cavity**: Boundary velocity control
- **Step**: Wall-based actuation

Sources: [examples/cylinder/pd-control.py:60-83](), [examples/cylinder/pd-phase-sweep.py:75-85](), [test/test_cyl.py:58-83]()

---

# Page: Stability Analysis

# Stability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/stability.py](examples/cavity/stability.py)
- [examples/cavity/unsteady.py](examples/cavity/unsteady.py)
- [examples/cylinder/lti_system.py](examples/cylinder/lti_system.py)
- [examples/cylinder/stability.py](examples/cylinder/stability.py)

</details>



## Purpose and Scope

The stability analysis module in HydroGym provides tools for computing linear stability properties of fluid flows. This includes eigenvalue decomposition of the linearized Navier-Stokes operator around steady-state base flows, supporting both direct and adjoint mode calculations. The system uses Arnoldi/Krylov subspace methods with shift-invert spectral transformations to efficiently compute dominant eigenvalues and eigenmodes.

For control system design using these stability results, see [Control Systems](#6.1). For linearization techniques and matrix operations, see [Linearization and Matrix Operations](#6.3).

## Mathematical Foundation

Linear stability analysis examines the behavior of small perturbations around a steady base flow. Given a base flow $\mathbf{q}_B$, the linearized Navier-Stokes equations for perturbations $\mathbf{q}'$ take the form:

$$\frac{\partial \mathbf{q}'}{\partial t} = \mathbf{A} \mathbf{q}'$$

where $\mathbf{A}$ is the Jacobian of the nonlinear operator. Eigenvalue analysis of $\mathbf{A}$ reveals stability properties:
- Eigenvalues with positive real parts indicate unstable modes
- The imaginary parts determine oscillation frequencies
- Eigenvectors represent spatial structures of instability modes

## Core Components

### Stability Analysis Function

The primary interface is `hgym.utils.stability_analysis()`, which performs eigenvalue decomposition using iterative methods suitable for large sparse systems typical in CFD applications.

```mermaid
graph TB
    subgraph "Main API"
        StabilityFunc["hgym.utils.stability_analysis()"]
        FlowConfig["Flow Configuration<br/>(Cylinder, Cavity, etc.)"]
        BaseFlow["Steady Base Flow<br/>(from NewtonSolver)"]
    end
    
    subgraph "Eigenvalue Methods"
        Arnoldi["Arnoldi Iteration"]
        ShiftInvert["Shift-Invert Transform"]
        KrylovSchur["Krylov-Schur Restart"]
    end
    
    subgraph "Output Components"
        EigenValues["Eigenvalues<br/>(evals)"]
        EigenVectors["Eigenvectors<br/>(evecs_real, evecs_imag)"]
        Residuals["Convergence Residuals"]
        RawEvals["Raw Eigenvalue Data"]
    end
    
    FlowConfig --> StabilityFunc
    BaseFlow --> StabilityFunc
    
    StabilityFunc --> Arnoldi
    StabilityFunc --> ShiftInvert
    StabilityFunc --> KrylovSchur
    
    StabilityFunc --> EigenValues
    StabilityFunc --> EigenVectors
    StabilityFunc --> Residuals
    StabilityFunc --> RawEvals
```

Sources: [examples/cavity/stability.py:135-136](), [examples/cylinder/stability.py:122-123]()

### Analysis Workflow

The typical stability analysis follows a structured workflow that ensures accurate base flow computation before eigenvalue analysis.

```mermaid
flowchart TD
    Setup["Flow Setup<br/>hgym.Cylinder(Re=100)"]
    
    subgraph "Base Flow Computation"
        Newton["NewtonSolver<br/>steady_solver.solve()"]
        Ramp["Reynolds Ramping<br/>(if needed)"]
        Save["Save Base Flow<br/>flow.save_checkpoint()"]
    end
    
    subgraph "Stability Analysis Configuration"
        Params["Analysis Parameters<br/>sigma, krylov_dim, tol"]
        Direct["Direct Modes<br/>adjoint=False"]
        Adjoint["Adjoint Modes<br/>adjoint=True"]
    end
    
    subgraph "Eigenvalue Computation"
        DirectAnalysis["hgym.utils.stability_analysis()<br/>(direct)"]
        AdjointAnalysis["hgym.utils.stability_analysis()<br/>(adjoint)"]
    end
    
    subgraph "Output Management"
        SaveEvals["Save Eigenvalues<br/>np.save('evals')"]
        SaveEvecs["Save Eigenvectors<br/>CheckpointFile('evecs.h5')"]
    end
    
    Setup --> Newton
    Newton --> Ramp
    Ramp --> Save
    
    Save --> Params
    Params --> Direct
    Params --> Adjoint
    
    Direct --> DirectAnalysis
    Adjoint --> AdjointAnalysis
    
    DirectAnalysis --> SaveEvals
    DirectAnalysis --> SaveEvecs
    AdjointAnalysis --> SaveEvals
    AdjointAnalysis --> SaveEvecs
```

Sources: [examples/cavity/stability.py:115-136](), [examples/cylinder/stability.py:102-123]()

## Configuration Parameters

### Core Parameters

| Parameter | Type | Purpose | Typical Values |
|-----------|------|---------|----------------|
| `sigma` | `complex` | Shift for shift-invert method | `0.0`, `1.0+11j` |
| `krylov_dim` | `int` | Krylov subspace dimension | `50-200` |
| `tol` | `float` | Eigenvalue convergence tolerance | `1e-10` |
| `adjoint` | `bool` | Compute adjoint modes | `True`/`False` |
| `schur_restart` | `bool` | Use Krylov-Schur restarting | `False` |

### Flow-Specific Considerations

Different flow configurations require tailored approaches:

- **Cylinder Flow**: Typically stable at Re < 47, unstable above
- **Cavity Flow**: May require Reynolds number ramping for high Re
- **Pinball Flow**: Complex multi-frequency dynamics

Sources: [examples/cavity/stability.py:20-64](), [examples/cylinder/stability.py:9-54]()

## Implementation Details

### Shift-Invert Spectral Transformation

The shift-invert method transforms the eigenvalue problem $\mathbf{A}\mathbf{v} = \lambda\mathbf{v}$ to $(\mathbf{A} - \sigma\mathbf{I})^{-1}\mathbf{v} = \mu\mathbf{v}$ where $\mu = 1/(\lambda - \sigma)$. This allows targeting specific regions of the spectrum.

### Base Flow Computation

Steady-state base flows are computed using `NewtonSolver` with optional Reynolds number continuation for challenging cases:

```python
# Reynolds ramping for high-Re flows
Re_init = [500, 1000, 2000, 4000, Re]
for Re_step in Re_init:
    flow.Re.assign(Re_step)
    steady_solver.solve()
```

Sources: [examples/cavity/stability.py:125-131](), [examples/cylinder/stability.py:108-116]()

### Eigenvalue Storage Format

Results are stored in structured formats:

- **Eigenvalues**: `(n_evals, 3)` array with `[real, imag, residual]`
- **Eigenvectors**: HDF5 checkpoint files with real and imaginary parts
- **Raw Data**: Full eigenvalue arrays from iterative solver

Sources: [examples/cavity/stability.py:140-154](), [examples/cylinder/stability.py:127-141]()

## Data Management and Output

### File Organization

Stability analysis generates several output files in a structured directory:

```
output_dir/
├── base.h5              # Base flow checkpoint
├── evals.npy            # Converged eigenvalues
├── raw_evals.npy        # Raw eigenvalue data
├── evecs.h5             # Direct eigenvectors
├── adj_evals.npy        # Adjoint eigenvalues
└── adj_evecs.h5         # Adjoint eigenvectors
```

### Eigenvalue Results Structure

The `stability_analysis()` function returns a structured result containing:

- `evals`: Converged eigenvalues (complex array)
- `evecs_real`: Real parts of eigenvectors (list of Functions)
- `evecs_imag`: Imaginary parts of eigenvectors (list of Functions)  
- `residuals`: Convergence residuals for each eigenvalue
- `raw_evals`: Full eigenvalue history from iterative process

Sources: [examples/cavity/stability.py:135-145](), [examples/cylinder/stability.py:122-132]()

## Integration with External Tools

### SLEPc Backend

The eigenvalue computations leverage SLEPc (Scalable Library for Eigenvalue Problem computations) through PETSc, providing:

- Efficient sparse matrix operations
- Parallel Arnoldi implementations
- Advanced spectral transformations
- Robust convergence criteria

### Firedrake Integration

Stability analysis integrates seamlessly with Firedrake's finite element framework:

- Automatic differentiation for Jacobian computation
- Function space compatibility for eigenvectors
- Checkpoint system for data persistence
- Mesh distribution for parallel computations

Sources: [examples/cavity/stability.py:147-154](), [examples/cylinder/stability.py:134-141]()

## Example Usage Patterns

### Basic Stability Analysis

```python
# Set up flow and compute base state
flow = hgym.Cylinder(Re=100, mesh="medium")
steady_solver = hgym.NewtonSolver(flow)
base_flow = steady_solver.solve()

# Perform stability analysis
results = hgym.utils.stability_analysis(
    flow, sigma=0.0, m=100, tol=1e-10, adjoint=False
)
```

### Targeted Eigenvalue Search

```python
# Target eigenvalues near the imaginary axis
sigma = 1.0 + 11j  # Shift for unstable modes
results = hgym.utils.stability_analysis(
    flow, sigma=sigma, m=150, tol=1e-12
)
```

### Command-Line Interface

Both cavity and cylinder examples provide command-line interfaces for batch processing and parameter studies:

```bash
mpiexec -np 20 python stability.py \
    --output-dir eig_output \
    --sigma "1.0+11j" \
    --krylov-dim 150 \
    --reynolds 100
```

Sources: [examples/cavity/stability.py:1-7](), [examples/cylinder/stability.py:65-76]()

---

# Page: Linearization and Matrix Operations

# Linearization and Matrix Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/firedrake/utils/__init__.py](hydrogym/firedrake/utils/__init__.py)
- [hydrogym/firedrake/utils/io.py](hydrogym/firedrake/utils/io.py)
- [hydrogym/firedrake/utils/linalg.py](hydrogym/firedrake/utils/linalg.py)
- [hydrogym/firedrake/utils/modeling.py](hydrogym/firedrake/utils/modeling.py)
- [hydrogym/firedrake/utils/utils.py](hydrogym/firedrake/utils/utils.py)

</details>



This document covers HydroGym's capabilities for linearizing fluid dynamics equations around base flows and performing matrix operations for stability analysis and model reduction. The linearization framework enables linear stability analysis, control system design, and integration with external tools like SLEPc and modred for advanced modal analysis.

For control system design using these linearized models, see [Control Systems](#6.1). For stability analysis applications, see [Stability Analysis](#6.2).

## Linearization Framework

HydroGym provides a systematic approach to linearizing the nonlinear Navier-Stokes equations around steady or time-periodic base flows. This linearization is essential for stability analysis, control design, and model reduction applications.

### Linearization Process

The linearization process transforms the nonlinear Navier-Stokes system into a generalized eigenvalue problem of the form:

```
A * q̃ = λ * M * q̃
```

where `A` is the linearized dynamics matrix, `M` is the mass matrix, `q̃` represents perturbations around the base flow, and `λ` are the eigenvalues.

```mermaid
graph TD
    BaseFlow["qB: Base Flow<br/>(Steady or Periodic)"] 
    NonlinearSystem["F(q, t) = 0<br/>Nonlinear Navier-Stokes"]
    LinearizedSystem["A * q̃ = λ * M * q̃<br/>Linearized System"]
    
    NewtonSolver["NewtonSolver<br/>steady_form()"]
    LinearizeFunc["linearize_dynamics()<br/>fd.derivative()"]
    MassMatrix["mass_matrix()<br/>Inner Product Form"]
    
    BaseFlow --> NewtonSolver
    NonlinearSystem --> NewtonSolver
    NewtonSolver --> LinearizeFunc
    LinearizeFunc --> LinearizedSystem
    MassMatrix --> LinearizedSystem
    
    LinearizedSystem --> StabilityAnalysis["Stability Analysis<br/>Eigenvalues"]
    LinearizedSystem --> ControlDesign["Control Design<br/>LQR, H∞"]
    LinearizedSystem --> ModelReduction["Model Reduction<br/>POD, DMD"]
```

The core linearization functions are implemented in `linearize_dynamics()` and `linearize()`:

Sources: [hydrogym/firedrake/utils/modeling.py:90-121]()

### Matrix Format Conversions

HydroGym supports conversion between PETSc matrices (used internally by Firedrake) and scipy sparse matrices (used by external analysis tools). This enables seamless integration with Python's scientific computing ecosystem.

```mermaid
graph LR
    subgraph "Firedrake/PETSc Domain"
        PETScMatrix["PETSc Matrix<br/>petscmat"]
        FiredrakeForm["UFL Forms<br/>fd.assemble()"]
    end
    
    subgraph "SciPy Domain"  
        ScipyMatrix["scipy.sparse.csr_matrix<br/>Compressed Sparse Row"]
        NumpyArray["numpy.ndarray<br/>Dense Arrays"]
    end
    
    subgraph "External Tools"
        SLEPc["SLEPc<br/>Eigenvalue Solvers"]
        ModRed["modred<br/>Model Reduction"]
        ControlLib["control<br/>Linear Systems"]
    end
    
    FiredrakeForm --> PETScMatrix
    PETScMatrix --> ScipyMatrix
    ScipyMatrix --> SLEPc
    ScipyMatrix --> ModRed
    ScipyMatrix --> ControlLib
    
    PETScMatrix -.->|"petsc_to_scipy()"| ScipyMatrix
    ScipyMatrix -.->|"save_npz()"| NumpyArray
```

The conversion functions handle the transformation between matrix formats:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `petsc_to_scipy()` | Convert PETSc to scipy | `petsc_mat` | `scipy.sparse.csr_matrix` |
| `system_to_scipy()` | Convert system matrices | `(A, M, B)` tuple | numpy/scipy arrays |
| `save_mass_matrix()` | Save mass matrix | `flow` object | `.npz` file |

Sources: [hydrogym/firedrake/utils/modeling.py:28-44](), [hydrogym/firedrake/utils/modeling.py:56-66]()

## Linear Operators

HydroGym implements a hierarchy of linear operators for matrix-vector products and solving linear systems. These operators abstract the underlying matrix operations and provide efficient implementations for iterative algorithms.

### Operator Hierarchy

```mermaid
classDiagram
    class LinearOperator {
        <<abstract>>
        +__matmul__(v: Function) Function
    }
    
    class DirectOperator {
        +J: ufl.Form
        +bcs: list[DirichletBC]  
        +function_space: FunctionSpace
        +__matmul__(v: Function) Function
        +T: InverseOperator
    }
    
    class InverseOperator {
        +J: ufl.Form
        +M: Callable
        +bcs: list[DirichletBC]
        +solver_parameters: dict
        +__matmul__(v: Function) Function  
        +T: InverseOperator
    }
    
    LinearOperator <|-- DirectOperator
    LinearOperator <|-- InverseOperator
    
    DirectOperator --> InverseOperator : "returns via .T"
    InverseOperator --> InverseOperator : "adjoint via .T"
```

### Matrix-Vector Operations

The `DirectOperator` performs direct matrix-vector products `A @ v`, while the `InverseOperator` solves linear systems `A @ f = M @ v` for `f`. Both operators support adjoint operations via the `.T` property.

```mermaid
graph TD
    InputVector["v: fd.Function<br/>Input Vector"]
    
    subgraph "DirectOperator"
        DirectMatVec["A @ v<br/>fd.assemble(J @ v)"]
    end
    
    subgraph "InverseOperator"  
        LinearProblem["LinearVariationalProblem<br/>A @ f = M @ v"]
        LinearSolver["LinearVariationalSolver<br/>MUMPS Direct Solver"]
        LinearProblem --> LinearSolver
    end
    
    InputVector --> DirectMatVec
    InputVector --> LinearProblem
    
    DirectMatVec --> OutputDirect["f: fd.Function<br/>Direct Product"]
    LinearSolver --> OutputInverse["f: fd.Function<br/>Solution"]
    
    Adjoint["Adjoint Operations<br/>ufl.adjoint()"]
    DirectMatVec -.-> Adjoint
    LinearSolver -.-> Adjoint
```

The operators use efficient solver configurations, with MUMPS as the default direct solver:

Sources: [hydrogym/firedrake/utils/linalg.py:16-21](), [hydrogym/firedrake/utils/linalg.py:24-103]()

## Mass Matrix and Inner Products

The mass matrix `M` defines the inner product for the function space and is crucial for proper normalization in eigenvalue computations and modal analysis.

### Mass Matrix Construction

The mass matrix is constructed from the `L²` inner product of velocity functions:

```
M = ∫_Ω u · v dΩ
```

where `u` and `v` are trial and test functions in the velocity space.

```mermaid
graph TD
    TrialFunctions["(u, _) = fd.TrialFunctions<br/>Mixed Space"]
    TestFunctions["(v, _) = fd.TestFunctions<br/>Mixed Space"] 
    InnerProductForm["M = inner(u, v) * dx<br/>UFL Form"]
    
    TrialFunctions --> InnerProductForm
    TestFunctions --> InnerProductForm
    
    InnerProductForm --> AssembledMatrix["fd.assemble(M)<br/>PETSc Matrix"]
    AssembledMatrix --> ScipyMatrix["petsc_to_scipy()<br/>CSR Matrix"]
    
    ScipyMatrix --> InnerProductFunc["define_inner_product()<br/>Function"]
    InnerProductFunc --> ModalAnalysis["Modal Analysis<br/>Proper Orthogonalization"]
```

The `define_inner_product()` function creates a callable that computes weighted inner products:

```python
def inner_product(u, v):
    return np.dot(u.conj(), M @ v)
```

Sources: [hydrogym/firedrake/utils/modeling.py:46-66](), [hydrogym/firedrake/utils/linalg.py:111-123]()

## Snapshot Management and Modal Analysis

For time-dependent flows and model reduction applications, HydroGym provides utilities to manage solution snapshots and convert them to formats suitable for modal analysis.

### Snapshot Workflow

```mermaid
graph TD
    TransientSim["Transient Simulation<br/>Time Integration"]
    SnapshotCallback["SnapshotCallback<br/>Save at Intervals"]
    CheckpointFile["CheckpointFile<br/>HDF5 Storage"]
    
    TransientSim --> SnapshotCallback
    SnapshotCallback --> CheckpointFile
    
    CheckpointFile --> LoadSnapshots["snapshots_to_numpy()<br/>Load and Project"]
    LoadSnapshots --> NumpyArrays["Snapshot Matrix<br/>numpy arrays"]
    
    NumpyArrays --> POD["Proper Orthogonal<br/>Decomposition"]
    NumpyArrays --> DMD["Dynamic Mode<br/>Decomposition"]
    
    MassMatrix["Mass Matrix M<br/>Inner Product"] --> POD
    MassMatrix --> DMD
```

The snapshot conversion process handles mesh projection and format conversion:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `SnapshotCallback` | Save snapshots during simulation |
| 2 | `snapshots_to_numpy()` | Convert to numpy arrays |
| 3 | `save_mass_matrix()` | Export mass matrix |
| 4 | External tools | Perform modal analysis |

Sources: [hydrogym/firedrake/utils/io.py:85-111](), [hydrogym/firedrake/utils/modeling.py:68-88]()

## Integration with External Tools

The matrix format conversions and standardized interfaces enable integration with specialized analysis libraries:

### External Library Interface

```mermaid
graph TB
    subgraph "HydroGym Core"
        LinearizedSystem["Linearized System<br/>(A, M) matrices"]
        SnapshotData["Snapshot Data<br/>numpy arrays"]
        MassMatrix["Mass Matrix<br/>scipy.sparse"]
    end
    
    subgraph "SLEPc Integration"
        EigSolver["Eigenvalue Solvers<br/>Arnoldi, Krylov"]
        StabilityModes["Stability Modes<br/>Eigenvectors"]
    end
    
    subgraph "modred Integration"  
        PODModes["POD Modes<br/>Optimal Basis"]
        ReducedModel["Reduced Model<br/>Low-order System"]
    end
    
    subgraph "control Integration"
        LTISystem["LTI System<br/>(A, B, C, D)"]
        ControlDesign["Controller Design<br/>LQR, H∞"]
    end
    
    LinearizedSystem --> EigSolver
    EigSolver --> StabilityModes
    
    SnapshotData --> PODModes
    MassMatrix --> PODModes
    PODModes --> ReducedModel
    
    LinearizedSystem --> LTISystem
    LTISystem --> ControlDesign
```

The standardized matrix formats ensure compatibility with:
- **SLEPc**: Large-scale eigenvalue problems for stability analysis
- **modred**: Model reduction via POD, balanced truncation, DMD  
- **control**: Linear control system design and analysis
- **scipy.sparse**: Sparse matrix algorithms and solvers

Sources: [hydrogym/firedrake/utils/modeling.py:28-44](), [hydrogym/firedrake/utils/linalg.py:111-131]()

---

# Page: Utilities and I/O

# Utilities and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/firedrake/utils/io.py](hydrogym/firedrake/utils/io.py)
- [hydrogym/firedrake/utils/modeling.py](hydrogym/firedrake/utils/modeling.py)
- [hydrogym/firedrake/utils/utils.py](hydrogym/firedrake/utils/utils.py)
- [notebooks/flow-config.ipynb](notebooks/flow-config.ipynb)
- [notebooks/overview.ipynb](notebooks/overview.ipynb)

</details>



This page documents the utility functions, callback systems, and I/O capabilities that support simulation workflows in HydroGym. These tools provide essential functionality for monitoring simulations, saving results, visualizing data, and managing computational resources during fluid dynamics computations.

For information about the core simulation framework and solver interfaces, see [Core Architecture](#2). For details about specific flow environments and their configurations, see [Flow Environments](#3).

## Callback System Architecture

HydroGym implements a flexible callback system that enables monitoring, logging, and data export during simulation execution. The system is built around the `CallbackBase` class and provides specialized implementations for different I/O tasks.

```mermaid
graph TB
    subgraph "Callback System"
        CallbackBase["CallbackBase"]
        ParaviewCallback["ParaviewCallback"]
        CheckpointCallback["CheckpointCallback"] 
        LogCallback["LogCallback"]
        SnapshotCallback["SnapshotCallback"]
        GenericCallback["GenericCallback"]
    end
    
    subgraph "Core Integration"
        PDEBase["PDEBase"]
        TransientSolver["TransientSolver"]
    end
    
    subgraph "Output Destinations"
        PVD["Paraview (.pvd)"]
        H5["HDF5 Checkpoints"]
        TXT["Text Logs"]
        NPY["NumPy Arrays"]
    end
    
    CallbackBase --> ParaviewCallback
    CallbackBase --> CheckpointCallback
    CallbackBase --> LogCallback
    CallbackBase --> SnapshotCallback
    CallbackBase --> GenericCallback
    
    PDEBase --> CallbackBase
    TransientSolver --> CallbackBase
    
    ParaviewCallback --> PVD
    CheckpointCallback --> H5
    LogCallback --> TXT
    SnapshotCallback --> NPY
```

**Core Callback Framework**

The `CallbackBase` class provides the fundamental interface for all callback implementations. Each callback can be configured with an execution interval and is called during simulation time steps.

Sources: [hydrogym/core:CallbackBase](), [hydrogym/firedrake/utils/io.py:12-33]()

## Visualization and Post-processing

HydroGym provides multiple pathways for visualizing simulation results, from real-time monitoring during execution to comprehensive post-processing workflows.

```mermaid
graph LR
    subgraph "Simulation Data"
        FlowState["Flow State (u, p)"]
        Vorticity["Computed Vorticity"]
        Forces["Lift/Drag Forces"]
    end
    
    subgraph "Visualization Tools"
        ParaviewCallback["ParaviewCallback"]
        FD_Plot["firedrake.plot"]
        Matplotlib["matplotlib"]
    end
    
    subgraph "Output Formats"
        PVD_Files["Paraview (.pvd)"]
        PNG_Plots["Static Plots (.png)"]
        Interactive["Interactive Plots"]
    end
    
    FlowState --> ParaviewCallback
    Vorticity --> ParaviewCallback
    Forces --> LogCallback
    
    ParaviewCallback --> PVD_Files
    FD_Plot --> PNG_Plots
    Matplotlib --> Interactive
    
    FlowState --> FD_Plot
    Vorticity --> Matplotlib
```

**Paraview Integration**

The `ParaviewCallback` class enables real-time export of simulation data to Paraview format, allowing for sophisticated 3D visualization and analysis of flow fields.

**Real-time Visualization**

HydroGym integrates with Firedrake's built-in plotting capabilities and matplotlib for generating plots during simulation execution, as demonstrated in the overview notebook.

Sources: [hydrogym/firedrake/utils/io.py:12-33](), [notebooks/overview.ipynb:108-111](), [notebooks/flow-config.ipynb:52-67]()

## Data Management and Checkpointing

The framework provides robust data management capabilities for saving simulation state, enabling restart functionality, and supporting analysis workflows.

```mermaid
graph TB
    subgraph "Checkpoint Types"
        CheckpointCallback["CheckpointCallback"]
        SnapshotCallback["SnapshotCallback"]
    end
    
    subgraph "Storage Formats"
        HDF5["HDF5 Files (.h5)"]
        NumPy["NumPy Arrays (.npy)"]
    end
    
    subgraph "Use Cases"
        Restart["Simulation Restart"]
        Analysis["Modal Analysis"]
        Postprocess["Post-processing"]
    end
    
    CheckpointCallback --> HDF5
    SnapshotCallback --> NumPy
    
    HDF5 --> Restart
    NumPy --> Analysis
    HDF5 --> Postprocess
```

**Checkpoint Management**

The `CheckpointCallback` provides comprehensive state saving with configurable intervals. Checkpoints can include mesh data and support both single-state and time-series storage modes.

**Snapshot Collection**

The `SnapshotCallback` specializes in collecting flow field snapshots for modal analysis and reduced-order modeling workflows. It efficiently stores velocity and pressure fields in formats suitable for analysis tools.

Sources: [hydrogym/firedrake/utils/io.py:35-53](), [hydrogym/firedrake/utils/io.py:85-111]()

## Parallel Computing Utilities

HydroGym includes utilities for managing parallel simulations and ensuring consistent behavior across distributed computing environments.

| Function | Purpose | Location |
|----------|---------|----------|
| `print()` | MPI-aware printing from rank 0 only | [hydrogym/firedrake/utils/utils.py:6-8]() |
| `is_rank_zero()` | Check if current process is rank 0 | [hydrogym/firedrake/utils/utils.py:11-13]() |
| `set_from_array()` | Set function values from array | [hydrogym/firedrake/utils/utils.py:16-18]() |
| `get_array()` | Extract array from function | [hydrogym/firedrake/utils/utils.py:21-24]() |
| `white_noise()` | Generate synchronized noise | [hydrogym/firedrake/utils/utils.py:27-48]() |

**MPI Communication**

The utility functions handle MPI communication patterns common in parallel simulations, ensuring consistent output and synchronized random number generation across processes.

**Array Conversion**

Helper functions facilitate conversion between Firedrake function objects and NumPy arrays, essential for interfacing with external analysis tools and machine learning frameworks.

Sources: [hydrogym/firedrake/utils/utils.py:1-49]()

## Matrix Conversion and Analysis Tools

The framework provides tools for converting between different matrix formats and extracting linearized system representations for stability analysis.

```mermaid
graph LR
    subgraph "Source Formats"
        PETSc["PETSc Matrices"]
        Firedrake["Firedrake Forms"]
    end
    
    subgraph "Conversion Tools"
        petsc_to_scipy["petsc_to_scipy()"]
        system_to_scipy["system_to_scipy()"]
        linearize["linearize()"]
    end
    
    subgraph "Target Formats"
        SciPy["SciPy Sparse"]
        NumPy["NumPy Arrays"]
        CSR["CSR Format"]
    end
    
    PETSc --> petsc_to_scipy
    Firedrake --> linearize
    
    petsc_to_scipy --> SciPy
    system_to_scipy --> NumPy
    linearize --> CSR
```

**Matrix Format Conversion**

The `petsc_to_scipy()` function converts PETSc matrices to SciPy sparse format, enabling integration with Python scientific computing ecosystems.

**System Linearization**

The `linearize()` function extracts linearized dynamics from flow configurations, producing system matrices suitable for stability analysis and control design.

**Snapshot Processing**

Tools for converting checkpoint files to NumPy arrays support modal analysis workflows and data export for external analysis tools.

Sources: [hydrogym/firedrake/utils/modeling.py:28-43](), [hydrogym/firedrake/utils/modeling.py:90-121](), [hydrogym/firedrake/utils/modeling.py:68-88]()

## Logging and Monitoring

The logging system provides configurable data collection and real-time monitoring capabilities for simulation diagnostics.

```mermaid
graph TB
    subgraph "Data Sources"
        Forces["Force Computation"]
        Residuals["Solver Residuals"]
        Custom["Custom Metrics"]
    end
    
    subgraph "LogCallback"
        Postprocess["postprocess()"]
        Format["print_fmt"]
        Storage["Data Array"]
    end
    
    subgraph "Output Options"
        Console["Console Output"]
        Files["Text Files"]
        Arrays["In-Memory Arrays"]
    end
    
    Forces --> Postprocess
    Residuals --> Postprocess
    Custom --> Postprocess
    
    Postprocess --> Storage
    Format --> Console
    Storage --> Files
    Storage --> Arrays
```

**Flexible Data Collection**

The `LogCallback` class accepts user-defined postprocessing functions to extract arbitrary quantities from simulation state, supporting custom monitoring and diagnostics workflows.

**Output Formatting**

Configurable formatting options support both human-readable console output and structured file formats for downstream analysis.

Sources: [hydrogym/firedrake/utils/io.py:55-83]()

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)
- [hydrogym/firedrake/utils/io.py](hydrogym/firedrake/utils/io.py)
- [hydrogym/firedrake/utils/modeling.py](hydrogym/firedrake/utils/modeling.py)
- [hydrogym/firedrake/utils/utils.py](hydrogym/firedrake/utils/utils.py)

</details>



The callback system in HydroGym provides a flexible framework for monitoring, logging, and post-processing simulation data during time integration. This system allows users to inject custom functionality at regular intervals during simulations without modifying the core solver logic.

The callback system is built around the `CallbackBase` abstract class and provides several built-in implementations for common tasks such as visualization output, checkpointing, and data logging. For information about visualization and post-processing tools, see [Visualization and Post-processing](#7.2).

## Architecture Overview

The callback system follows a observer pattern where callback objects are registered with the integration process and invoked at specified intervals during simulation execution.

```mermaid
graph TB
    subgraph "Integration Process"
        integrate["integrate()"]
        TimeLoop["Time Integration Loop"]
        SolverStep["Solver Step"]
    end
    
    subgraph "Callback System"
        CallbackBase["CallbackBase"]
        ParaviewCallback["ParaviewCallback"]  
        CheckpointCallback["CheckpointCallback"]
        LogCallback["LogCallback"] 
        SnapshotCallback["SnapshotCallback"]
        GenericCallback["GenericCallback"]
    end
    
    subgraph "Flow State"
        FlowConfig["FlowConfig"]
        Functions["Flow Functions (u, p, q)"]
    end
    
    subgraph "Output Destinations"
        PVD["ParaView Files (.pvd)"]
        HDF5["Checkpoint Files (.h5)"]
        LogFiles["Data Files (.dat)"]
        CustomOutput["Custom Output"]
    end
    
    integrate --> TimeLoop
    TimeLoop --> SolverStep
    SolverStep --> FlowConfig
    
    CallbackBase --> ParaviewCallback
    CallbackBase --> CheckpointCallback  
    CallbackBase --> LogCallback
    CallbackBase --> SnapshotCallback
    CallbackBase --> GenericCallback
    
    TimeLoop --> ParaviewCallback
    TimeLoop --> CheckpointCallback
    TimeLoop --> LogCallback
    TimeLoop --> SnapshotCallback
    TimeLoop --> GenericCallback
    
    ParaviewCallback --> PVD
    CheckpointCallback --> HDF5
    LogCallback --> LogFiles
    GenericCallback --> CustomOutput
    
    FlowConfig --> Functions
    Functions --> ParaviewCallback
    Functions --> CheckpointCallback
    Functions --> LogCallback
    Functions --> SnapshotCallback
    Functions --> GenericCallback
```

Sources: [hydrogym/firedrake/utils/io.py:1-122](), [examples/cavity/run-transient.py:33-43](), [examples/step/unsteady.py:64-74]()

## Base Callback Interface

The `CallbackBase` class defines the core interface for all callbacks in the system. Each callback must implement the `__call__` method and can specify an execution interval.

```mermaid
classDiagram
    class CallbackBase {
        +int interval
        +__init__(interval)
        +__call__(iter, t, flow) bool
    }
    
    class ParaviewCallback {
        +File file
        +Callable postprocess
        +__init__(interval, filename, postprocess)
        +__call__(iter, t, flow)
    }
    
    class CheckpointCallback {
        +str filename
        +bool write_mesh
        +bool write_timeseries
        +__init__(interval, filename, write_mesh, write_timeseries)
        +__call__(iter, t, flow)
    }
    
    class LogCallback {
        +Callable postprocess
        +str filename
        +str print_fmt
        +ndarray data
        +__init__(postprocess, nvals, interval, filename, print_fmt)
        +__call__(iter, t, flow)
    }
    
    CallbackBase <|-- ParaviewCallback
    CallbackBase <|-- CheckpointCallback
    CallbackBase <|-- LogCallback
```

The base class handles interval checking and returns `True` when the callback should execute based on the current iteration number and specified interval.

Sources: [hydrogym/firedrake/utils/io.py:7-9](), [hydrogym/firedrake/utils/io.py:12-33]()

## Built-in Callback Types

### ParaviewCallback

The `ParaviewCallback` saves visualization data to ParaView-compatible files for post-processing and visualization.

| Parameter | Type | Description |
|-----------|------|-------------|
| `interval` | `int` | Frequency of output (every N iterations) |
| `filename` | `str` | Output filename (typically `.pvd`) |
| `postprocess` | `Callable` | Function to compute derived quantities |

The postprocess function receives the flow object and should return a tuple of Firedrake functions to be saved. Common examples include computing vorticity or other derived fields.

Sources: [hydrogym/firedrake/utils/io.py:12-33](), [examples/step/unsteady.py:57-59]()

### CheckpointCallback

The `CheckpointCallback` saves complete simulation state to HDF5 files for restart capabilities and data persistence.

| Parameter | Type | Description |
|-----------|------|-------------|
| `interval` | `int` | Frequency of checkpoint saves |
| `filename` | `str` | Checkpoint filename (typically `.h5`) |
| `write_mesh` | `bool` | Whether to save mesh data |
| `write_timeseries` | `bool` | Whether to save multiple time points |

Checkpoints contain the complete flow state and can be used to restart simulations or for offline analysis.

Sources: [hydrogym/firedrake/utils/io.py:35-53](), [examples/step/run-transient.py:47]()

### LogCallback

The `LogCallback` provides flexible data logging capabilities with both file output and console printing.

| Parameter | Type | Description |
|-----------|------|-------------|
| `postprocess` | `Callable` | Function to compute logged quantities |
| `nvals` | `int` | Number of values returned by postprocess |
| `interval` | `int` | Logging frequency |
| `filename` | `str` | Output data file |
| `print_fmt` | `str` | Console output format string |

The postprocess function computes scalar quantities from the flow state, commonly including forces, energy, CFL numbers, and memory usage.

Sources: [hydrogym/firedrake/utils/io.py:55-83](), [examples/cavity/run-transient.py:22-27]()

### SnapshotCallback

The `SnapshotCallback` saves flow snapshots for modal analysis and reduced-order modeling applications.

| Parameter | Type | Description |
|-----------|------|-------------|
| `interval` | `int` | Snapshot frequency |
| `filename` | `str` | Base filename for snapshots |

This callback is specifically designed for collecting data for proper orthogonal decomposition (POD) and other modal analysis techniques.

Sources: [hydrogym/firedrake/utils/io.py:85-111]()

### GenericCallback

The `GenericCallback` provides a wrapper for arbitrary user-defined callback functions.

| Parameter | Type | Description |
|-----------|------|-------------|
| `callback` | `Callable` | User-defined callback function |
| `interval` | `int` | Execution frequency |

The user function receives `(iter, t, flow)` parameters and can perform any custom operations.

Sources: [hydrogym/firedrake/utils/io.py:113-122]()

## Usage Patterns

Callbacks are typically created and passed to the `integrate()` function as a list. The integration process calls each callback at the appropriate intervals during the simulation.

```mermaid
sequenceDiagram
    participant User
    participant integrate
    participant TimeLoop
    participant Callback1
    participant Callback2
    
    User->>integrate: callbacks=[callback1, callback2]
    integrate->>TimeLoop: start integration
    
    loop Each Time Step
        TimeLoop->>TimeLoop: advance solution
        TimeLoop->>Callback1: __call__(iter, t, flow)
        Callback1-->>TimeLoop: executed if iter % interval == 0
        TimeLoop->>Callback2: __call__(iter, t, flow)
        Callback2-->>TimeLoop: executed if iter % interval == 0
    end
    
    TimeLoop-->>integrate: simulation complete
    integrate-->>User: results
```

Common usage patterns include:

1. **Monitoring**: Track simulation progress with `LogCallback`
2. **Checkpointing**: Save restart files with `CheckpointCallback`  
3. **Visualization**: Generate ParaView files with `ParaviewCallback`
4. **Data Collection**: Collect snapshots with `SnapshotCallback`

Sources: [examples/cavity/run-transient.py:33-43](), [examples/step/unsteady.py:64-74](), [examples/cylinder/step_input.py:47-50]()

## Custom Callbacks

Users can create custom callbacks by either:

1. **Inheriting from CallbackBase**: For complex callbacks with state
2. **Using GenericCallback**: For simple function-based callbacks

Custom callbacks must handle the `(iter, t, flow)` calling signature and can access the complete flow state including velocity, pressure, and mesh information.

Sources: [hydrogym/firedrake/utils/io.py:113-122]()

## Integration with Solvers

The callback system is integrated with the time integration infrastructure through the `integrate()` function. Callbacks are invoked after each successful time step, allowing them to access the updated flow state.

```mermaid
graph LR
    subgraph "Solver Integration"
        BDF["BDF Solvers"]
        LinearizedBDF["LinearizedBDF"]
        SemiImplicitBDF["SemiImplicitBDF"]
    end
    
    subgraph "Integration Interface"
        integrate_func["integrate()"]
        TimeLoop["Time Integration Loop"]
    end
    
    subgraph "Callback Execution"
        CallbackList["callbacks=[]"]
        ParaviewCallback["ParaviewCallback"]
        LogCallback["LogCallback"]
        CheckpointCallback["CheckpointCallback"]
    end
    
    BDF --> integrate_func
    LinearizedBDF --> integrate_func
    SemiImplicitBDF --> integrate_func
    
    integrate_func --> TimeLoop
    integrate_func --> CallbackList
    
    TimeLoop --> ParaviewCallback
    TimeLoop --> LogCallback  
    TimeLoop --> CheckpointCallback
    
    CallbackList --> ParaviewCallback
    CallbackList --> LogCallback
    CallbackList --> CheckpointCallback
```

The callback system is designed to have minimal performance impact while providing maximum flexibility for simulation monitoring and data collection.

Sources: [examples/cavity/run-transient.py:52-59](), [examples/step/run-transient.py:57-64]()

---

# Page: Visualization and Post-processing

# Visualization and Post-processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/validation.ipynb](examples/cavity/validation.ipynb)
- [notebooks/flow-config.ipynb](notebooks/flow-config.ipynb)
- [notebooks/overview.ipynb](notebooks/overview.ipynb)

</details>



## Purpose and Scope

This document covers the visualization tools and post-processing capabilities available in HydroGym for analyzing and displaying simulation results. The system provides multiple levels of visualization support, from quick in-notebook rendering to professional-grade ParaView exports for detailed analysis.

For information about callback systems used during simulation monitoring, see [7.1](#7.1). For examples of visualization in practice, see [8.1](#8.1) and [8.2](#8.2).

## Quick Visualization with FlowEnv

The `FlowEnv` class provides a convenient `render()` method for immediate visualization of flow fields during development and experimentation.

### FlowEnv.render() Method

The primary interface for quick visualization is through the `FlowEnv.render()` method, which provides matplotlib-based plotting with minimal setup:

```mermaid
graph TD
    FlowEnv["FlowEnv"] --> render["render()"]
    render --> matplotlib["matplotlib"]
    render --> firedrake_plot["firedrake.plot"]
    matplotlib --> contourf["contourf()"]
    firedrake_plot --> field_data["Field Data"]
    field_data --> vorticity["Vorticity Plots"]
    field_data --> velocity["Velocity Fields"]
    field_data --> pressure["Pressure Fields"]
```

**FlowEnv Visualization Pipeline**

The `render()` method accepts keyword arguments that are passed through to Firedrake's plotting functions and subsequently to matplotlib, allowing for customization similar to `matplotlib.contourf()`.

Sources: [notebooks/overview.ipynb:72-74](), [notebooks/overview.ipynb:108-110](), [notebooks/overview.ipynb:118]()

## Firedrake Integration

HydroGym leverages Firedrake's comprehensive plotting capabilities, which are built on matplotlib and provide specialized finite element visualization features.

### Firedrake Plotting Architecture

```mermaid
graph LR
    firedrake["firedrake.plot"] --> functions["Function Objects"]
    functions --> mesh_viz["Mesh Visualization"]
    functions --> field_viz["Field Visualization"]
    mesh_viz --> wireframe["Wireframe Plots"]
    field_viz --> contour["Contour Plots"]
    field_viz --> surface["Surface Plots"]
    field_viz --> vector["Vector Fields"]
    
    matplotlib_backend["matplotlib Backend"] --> contour
    matplotlib_backend --> surface
    matplotlib_backend --> vector
```

**Firedrake Visualization Components**

Firedrake provides a full set of plotting tools that handle finite element function visualization, mesh display, and field rendering with proper interpolation and scaling.

Sources: [notebooks/overview.ipynb:72-74]()

## ParaView Export Capabilities

For advanced post-processing and publication-quality visualization, HydroGym supports exporting simulation data to ParaView format.

### ParaView Integration Workflow

```mermaid
flowchart TD
    simulation["Simulation Results"] --> export_data["Export Data"]
    export_data --> paraview_files["ParaView Files (.pvd/.vtu)"]
    paraview_files --> paraview["ParaView Application"]
    
    paraview --> advanced_viz["Advanced Visualization"]
    advanced_viz --> animations["Animations"]
    advanced_viz --> volume_render["Volume Rendering"]
    advanced_viz --> streamlines["Streamlines"]
    advanced_viz --> iso_surfaces["Iso-surfaces"]
    
    paraview --> publication["Publication Quality"]
    publication --> high_res["High Resolution"]
    publication --> custom_colormaps["Custom Colormaps"]
    publication --> multi_view["Multi-view Layouts"]
```

**ParaView Export and Visualization Pipeline**

ParaView export enables sophisticated 3D visualization, animation capabilities, and advanced post-processing features that go beyond matplotlib's capabilities.

Sources: [notebooks/overview.ipynb:74]()

## Post-processing Data Flow

The visualization and post-processing system integrates with HydroGym's core simulation components to provide seamless data access and visualization.

### System Integration

```mermaid
graph TB
    subgraph "Simulation Layer"
        flow_config["FlowConfig"]
        solvers["Transient/Steady Solvers"]
        callbacks["Callback System"]
    end
    
    subgraph "Data Layer"
        field_data["Field Data"]
        checkpoints["Checkpoint Files"]
        time_series["Time Series Data"]
    end
    
    subgraph "Visualization Layer"
        flow_env_render["FlowEnv.render()"]
        firedrake_plot["firedrake.plot"]
        paraview_export["ParaView Export"]
        matplotlib_direct["Direct matplotlib"]
    end
    
    flow_config --> field_data
    solvers --> field_data
    callbacks --> checkpoints
    callbacks --> time_series
    
    field_data --> flow_env_render
    field_data --> firedrake_plot
    field_data --> paraview_export
    checkpoints --> paraview_export
    time_series --> matplotlib_direct
```

**Visualization System Architecture**

### Data Processing Pipeline

| Component | Input | Output | Purpose |
|-----------|--------|---------|----------|
| `FlowEnv.render()` | Current flow state | matplotlib figure | Quick visualization |
| `firedrake.plot` | Function objects | matplotlib plots | Finite element visualization |
| ParaView export | Simulation fields | `.pvd/.vtu` files | Advanced post-processing |
| Callback system | Runtime data | Time series plots | Monitoring and analysis |

Sources: [notebooks/overview.ipynb:108-110]()

## matplotlib Integration

HydroGym's visualization system provides deep integration with matplotlib, allowing for customized plotting and publication-ready figures.

### Customization and Styling

The system supports comprehensive matplotlib customization through keyword argument passing and direct matplotlib API access:

```mermaid
graph LR
    user_code["User Code"] --> render_call["env.render(axes=ax, **kwargs)"]
    render_call --> firedrake["Firedrake Plotting"]
    firedrake --> matplotlib["matplotlib.contourf()"]
    
    matplotlib_config["matplotlib Configuration"] --> render_call
    matplotlib_config --> rcParams["rcParams Settings"]
    matplotlib_config --> custom_axes["Custom Axes"]
    matplotlib_config --> colormaps["Color Maps"]
```

**matplotlib Integration Flow**

The visualization system maintains compatibility with standard matplotlib workflows while providing specialized finite element visualization capabilities.

Sources: [notebooks/overview.ipynb:118](), [notebooks/overview.ipynb:20-37]()

## Visualization Configuration

HydroGym supports comprehensive visualization configuration through matplotlib settings and Firedrake parameters.

### Configuration Examples

From the overview notebook, standard matplotlib configuration is supported:

- Font settings: `mpl.rc("font", family="serif")`
- Tick label sizing: `mpl.rc("xtick", labelsize=14)`
- Figure sizing: `mpl.rc("figure", figsize=(6, 4))`
- High-resolution output: `%config InlineBackend.figure_format = 'retina'`

This configuration system ensures consistent, publication-quality output across all visualization components.

Sources: [notebooks/overview.ipynb:28-35]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/demo/checkpoint-coarse.h5](examples/demo/checkpoint-coarse.h5)
- [examples/demo/checkpoint.h5](examples/demo/checkpoint.h5)
- [examples/pinball/run-transient.py](examples/pinball/run-transient.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)

</details>



This section provides practical examples and tutorials demonstrating various HydroGym capabilities, from basic fluid dynamics simulations to advanced applications involving control systems and reinforcement learning. The examples are organized to guide users from fundamental concepts to sophisticated workflows.

For detailed documentation of the underlying solver implementations, see [Solvers and Time Integration](#4). For reinforcement learning applications, see [Reinforcement Learning Integration](#5). For control system design principles, see [Control and Analysis](#6).

## Example Organization and Workflow

The examples in HydroGym follow a consistent structure that demonstrates the framework's modular design. Each example typically involves flow configuration, solver setup, callback configuration, and simulation execution.

```mermaid
graph TD
    subgraph "Example Structure"
        E1["examples/cavity/"]
        E2["examples/cylinder/"]
        E3["examples/pinball/"]
        E4["examples/step/"]
    end
    
    subgraph "Common Workflow"
        FC["Flow Configuration"]
        SS["Solver Setup"]
        CC["Callback Configuration"]
        SE["Simulation Execution"]
    end
    
    subgraph "Core Components"
        FlowTypes["Flow Types<br/>Cylinder, Pinball<br/>Cavity, Step"]
        Solvers["Solvers<br/>NewtonSolver<br/>integrate()"]
        Callbacks["Callbacks<br/>LogCallback<br/>CheckpointCallback<br/>ParaviewCallback"]
    end
    
    E1 --> FC
    E2 --> FC
    E3 --> FC
    E4 --> FC
    
    FC --> SS
    SS --> CC
    CC --> SE
    
    FC -.-> FlowTypes
    SS -.-> Solvers
    CC -.-> Callbacks
```

**Sources:** [examples/cavity/run-transient.py:1-60](), [examples/pinball/run-transient.py:1-61](), [examples/step/run-transient.py:1-65](), [examples/cylinder/step_input.py:1-63]()

## Basic Simulation Examples

### Steady-State Solutions

Steady-state examples demonstrate how to compute equilibrium solutions using Newton-Raphson methods with Reynolds number continuation.

```mermaid
graph LR
    subgraph "Steady-State Workflow"
        Config["Flow Configuration<br/>hgym.Cavity(Re=7500)"]
        Newton["Newton Solver<br/>hgym.NewtonSolver()"]
        Ramp["Reynolds Ramping<br/>Re_init = [500, 1000, ...]"]
        Solve["solver.solve()"]
        Save["flow.save_checkpoint()"]
    end
    
    Config --> Newton
    Newton --> Ramp
    Ramp --> Solve
    Solve --> Save
    
    subgraph "Key Parameters"
        Stab["stabilization='gls'"]
        Mesh["mesh='fine'"]
        VelOrder["velocity_order=1"]
    end
    
    Config -.-> Stab
    Config -.-> Mesh
    Config -.-> VelOrder
```

The cavity steady-state example demonstrates Reynolds number continuation for high-Reynolds flows:

**Sources:** [examples/cavity/solve-steady.py:1-34](), [examples/step/solve-steady.py:1-40]()

### Basic Transient Simulations

Transient examples show time-dependent simulations using BDF time integration methods with comprehensive logging and monitoring.

```mermaid
graph TD
    subgraph "Transient Simulation Components"
        FlowInit["Flow Initialization<br/>flow = hgym.Pinball(Re=30)"]
        BaseFlow["Base Flow Setup<br/>flow.qB.assign(flow.q)"]
        Callbacks["Callback Setup<br/>LogCallback, CheckpointCallback"]
        Integration["Time Integration<br/>hgym.integrate()"]
    end
    
    subgraph "Integration Parameters"
        Method["method='BDF'"]
        Stab["stabilization='gls'"]
        TimeSpan["t_span=(0, Tf)"]
        TimeStep["dt=0.1"]
    end
    
    subgraph "Monitoring"
        LogPost["log_postprocess()<br/>Extract CL, CD, KE, TKE"]
        PrintFmt["print_fmt string<br/>Formatted output"]
        DataFile["filename='coeffs.dat'<br/>Data logging"]
    end
    
    FlowInit --> BaseFlow
    BaseFlow --> Callbacks
    Callbacks --> Integration
    
    Integration -.-> Method
    Integration -.-> Stab
    Integration -.-> TimeSpan
    Integration -.-> TimeStep
    
    Callbacks -.-> LogPost
    Callbacks -.-> PrintFmt
    Callbacks -.-> DataFile
```

**Sources:** [examples/pinball/run-transient.py:11-60](), [examples/cavity/run-transient.py:12-59](), [examples/step/run-transient.py:13-64]()

## Advanced Applications

### Control System Integration

The cylinder step input example demonstrates control system integration with feedback mechanisms and real-time actuation.

```mermaid
graph TD
    subgraph "Control System Workflow"
        SteadyBase["Steady Base Computation<br/>steady_solver = hgym.NewtonSolver()"]
        ControlDef["Controller Definition<br/>def controller(t, u)"]
        StepFunc["Step Input Logic<br/>flow.MAX_CONTROL if t > 5.0"]
        Integration["Controlled Integration<br/>hgym.integrate(controller=controller)"]
    end
    
    subgraph "Monitoring & Analysis"
        ObsExtract["Observation Extraction<br/>CL, CD = flow.get_observations()"]
        RealTimeLog["Real-time Logging<br/>LogCallback with custom postprocess"]
        Response["Step Response Analysis<br/>Control system characterization"]
    end
    
    SteadyBase --> ControlDef
    ControlDef --> StepFunc
    StepFunc --> Integration
    
    Integration --> ObsExtract
    ObsExtract --> RealTimeLog
    RealTimeLog --> Response
```

**Sources:** [examples/cylinder/step_input.py:18-62]()

### Multi-Phase Simulation Workflows

Advanced examples demonstrate multi-phase workflows combining steady-state computation, perturbation introduction, and transient analysis.

```mermaid
graph TD
    subgraph "Phase 1: Steady Computation"
        ReRamp["Reynolds Ramping<br/>Re_init = np.arange(100, Re+100, 100)"]
        SteadySolve["Newton Iteration<br/>solver.solve()"]
        BaseStore["Base Flow Storage<br/>flow.qB.assign(solver.solve())"]
    end
    
    subgraph "Phase 2: Perturbation"
        RandomGen["Random Perturbation<br/>rng = fd.RandomGenerator(fd.PCG64)"]
        PertAdd["Perturbation Addition<br/>flow.q += rng.normal(...)"]
        NoiseAmp["Noise Amplitude<br/>noise_amplitude=1.0"]
    end
    
    subgraph "Phase 3: Transient Analysis"
        TKEComp["TKE Computation<br/>flow.evaluate_objective()"]
        CFLMonitor["CFL Monitoring<br/>flow.max_cfl(dt)"]
        LongTime["Long-time Integration<br/>tf = 500"]
    end
    
    ReRamp --> SteadySolve
    SteadySolve --> BaseStore
    BaseStore --> RandomGen
    RandomGen --> PertAdd
    PertAdd --> NoiseAmp
    NoiseAmp --> TKEComp
    TKEComp --> CFLMonitor
    CFLMonitor --> LongTime
```

**Sources:** [examples/step/unsteady.py:28-83]()

## Callback System Architecture

The callback system provides a flexible framework for monitoring, logging, and post-processing during simulations.

```mermaid
graph LR
    subgraph "Callback Types"
        LogCB["LogCallback<br/>Real-time data logging"]
        CheckCB["CheckpointCallback<br/>Simulation state saving"]
        ParaCB["ParaviewCallback<br/>Visualization output"]
    end
    
    subgraph "LogCallback Configuration"
        PostProc["postprocess function<br/>Custom data extraction"]
        NVals["nvals parameter<br/>Number of output values"]
        Interval["interval parameter<br/>Logging frequency"]
        PrintFmt["print_fmt string<br/>Console output format"]
        Filename["filename parameter<br/>Output file path"]
    end
    
    subgraph "Common Postprocessing"
        Forces["Force Coefficients<br/>CL, CD extraction"]
        Energy["Energy Metrics<br/>KE, TKE computation"]
        CFL["CFL Number<br/>Stability monitoring"]
        Memory["Memory Usage<br/>psutil.virtual_memory()"]
    end
    
    LogCB --> PostProc
    PostProc --> NVals
    NVals --> Interval
    Interval --> PrintFmt
    PrintFmt --> Filename
    
    PostProc -.-> Forces
    PostProc -.-> Energy
    PostProc -.-> CFL
    PostProc -.-> Memory
```

**Sources:** [examples/pinball/run-transient.py:18-38](), [examples/cavity/run-transient.py:22-43](), [examples/step/run-transient.py:33-55]()

## Parameter Configuration Patterns

Examples demonstrate consistent patterns for configuring simulation parameters across different flow types and solver methods.

| Parameter Category | Common Values | Purpose |
|-------------------|---------------|---------|
| **Reynolds Numbers** | `Re=30` (Pinball), `Re=7500` (Cavity), `Re=600` (Step) | Flow regime control |
| **Mesh Resolution** | `"coarse"`, `"medium"`, `"fine"` | Computational accuracy |
| **Velocity Order** | `velocity_order=1` | Finite element discretization |
| **Stabilization** | `"gls"`, `"supg"`, `"none"` | Numerical stability |
| **Time Integration** | `method="BDF"`, `method="LinearizedBDF"` | Temporal discretization |
| **Time Step** | `dt=0.1` (coarse), `dt=0.01` (fine) | Temporal resolution |

**Sources:** [examples/pinball/run-transient.py:11-49](), [examples/cavity/solve-steady.py:7-14](), [examples/step/run-transient.py:7-30]()

The examples provide a comprehensive foundation for understanding HydroGym workflows, from basic simulations to advanced multi-physics applications with control systems and detailed monitoring capabilities.

---

# Page: Basic Simulation Examples

# Basic Simulation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cavity/run-transient.py](examples/cavity/run-transient.py)
- [examples/cavity/solve-steady.py](examples/cavity/solve-steady.py)
- [examples/cavity/stability.py](examples/cavity/stability.py)
- [examples/cavity/unsteady.py](examples/cavity/unsteady.py)
- [examples/cylinder/step_input.py](examples/cylinder/step_input.py)
- [examples/step/run-transient.py](examples/step/run-transient.py)
- [examples/step/solve-steady.py](examples/step/solve-steady.py)
- [examples/step/unsteady.py](examples/step/unsteady.py)
- [hydrogym/firedrake/solvers/stabilization.py](hydrogym/firedrake/solvers/stabilization.py)

</details>



This page provides step-by-step tutorials for running fundamental simulations in HydroGym, covering basic transient and steady-state flows across different flow configurations. These examples demonstrate the core simulation workflows without advanced features like reinforcement learning training or complex control design.

For reinforcement learning applications, see [PPO Training Examples](#5.2). For advanced control system design and stability analysis, see [Advanced Applications](#8.2).

## Simulation Workflow Patterns

HydroGym simulations follow consistent patterns regardless of the specific flow configuration. The basic workflow involves flow initialization, solver configuration, and time integration with monitoring callbacks.

```mermaid
flowchart TD
    FlowInit["Flow Initialization<br/>hgym.Cavity(), hgym.Step()"]
    SolverChoice{"Simulation Type"}
    SteadySolver["Steady-State Solver<br/>hgym.NewtonSolver()"]
    TransientSolver["Transient Integration<br/>hgym.integrate()"]
    Callbacks["Monitoring Setup<br/>LogCallback, CheckpointCallback"]
    Results["Output Files<br/>.h5, .pvd, .dat"]
    
    FlowInit --> SolverChoice
    SolverChoice -->|"Steady"| SteadySolver
    SolverChoice -->|"Transient"| TransientSolver
    SteadySolver --> Results
    TransientSolver --> Callbacks
    Callbacks --> Results
```

**Sources:** [examples/cavity/unsteady.py:1-64](), [examples/step/unsteady.py:1-84](), [examples/cylinder/step_input.py:1-63]()

## Flow Configuration Examples

The examples demonstrate three primary flow configurations, each with specific physical characteristics and typical simulation parameters.

| Flow Type | Class | Typical Reynolds Numbers | Mesh Resolutions | Primary Applications |
|-----------|-------|-------------------------|------------------|---------------------|
| Cavity | `hgym.Cavity` | 500-7500 | coarse, medium, fine | Benchmark validation, TKE analysis |
| Step | `hgym.Step` | 100-600 | coarse, medium, fine | Separation dynamics, wall stress |
| Cylinder | `hgym.Cylinder` | 30-200 | coarse, medium, fine | Vortex shedding, drag/lift forces |

```mermaid
graph LR
    FlowConfig["FlowConfig Base Class"]
    CavityFlow["hgym.Cavity<br/>Lid-driven cavity"]
    StepFlow["hgym.Step<br/>Backwards-facing step"]
    CylinderFlow["hgym.Cylinder<br/>Flow around cylinder"]
    
    FlowConfig -.-> CavityFlow
    FlowConfig -.-> StepFlow
    FlowConfig -.-> CylinderFlow
    
    CavityFlow --> CavityParams["Re=7500<br/>mesh='coarse'"]
    StepFlow --> StepParams["Re=600<br/>noise_amplitude=1.0"]
    CylinderFlow --> CylParams["Re=40<br/>velocity_order=1"]
```

**Sources:** [examples/cavity/unsteady.py:12](), [examples/step/unsteady.py:21-26](), [examples/cylinder/step_input.py:11-15]()

## Steady-State Simulation Workflow

Steady-state simulations use the `NewtonSolver` class to find equilibrium solutions, often requiring Reynolds number ramping for high-Re flows to achieve convergence.

### Basic Steady-State Example

The typical steady-state workflow involves creating a flow configuration, setting up the Newton solver with appropriate parameters, and performing Reynolds number continuation:

```mermaid
flowchart TD
    FlowSetup["flow = hgym.Cavity(Re=Re_init[0])"]
    NewtonSolver["solver = hgym.NewtonSolver(flow)"]
    ReLoop["Reynolds Number Loop<br/>Re_init = [500, 1000, 2000, 4000, 7500]"]
    Solve["qB = solver.solve()"]
    SaveCheckpoint["flow.save_checkpoint()"]
    Visualize["ParaView output<br/>.pvd files"]
    
    FlowSetup --> NewtonSolver
    NewtonSolver --> ReLoop
    ReLoop --> Solve
    Solve --> SaveCheckpoint
    SaveCheckpoint --> Visualize
```

**Sources:** [examples/cavity/solve-steady.py:14-33](), [examples/step/solve-steady.py:15-39]()

### Reynolds Number Ramping Strategy

High Reynolds number flows require gradual ramping to achieve convergence. The examples demonstrate systematic approaches:

- **Cavity Flow**: `Re_init = [500, 1000, 2000, 4000, Re]` [examples/cavity/solve-steady.py:13]()
- **Step Flow**: `Re_init = np.arange(100, Re + 100, 100)` [examples/step/solve-steady.py:15]()

The solver parameters typically include monitoring options: `solver_parameters = {"snes_monitor": None}` [examples/cavity/solve-steady.py:9]()

## Transient Simulation Workflow

Transient simulations use the `hgym.integrate()` function with callback systems for monitoring and data output. These simulations can start from steady states or include perturbations.

### Basic Transient Integration

```mermaid
flowchart TD
    BaseFlow["Compute/Load Base Flow<br/>flow.qB.assign()"]
    Perturbation["Add Perturbation<br/>RandomGenerator.normal()"]
    CallbackSetup["Configure Callbacks<br/>LogCallback, CheckpointCallback"]
    Integration["hgym.integrate()<br/>t_span, dt, method"]
    Output["Data Files<br/>stats.dat, checkpoint.h5"]
    
    BaseFlow --> Perturbation
    Perturbation --> CallbackSetup
    CallbackSetup --> Integration
    Integration --> Output
```

**Sources:** [examples/cavity/unsteady.py:27-63](), [examples/step/unsteady.py:44-83]()

### Time Integration Parameters

Common integration parameters across examples:

| Parameter | Cavity Example | Step Example | Purpose |
|-----------|----------------|--------------|---------|
| `method` | "BDF" | "BDF" | Time integration scheme |
| `stabilization` | "gls" | "gls" | Galerkin least-squares stabilization |
| `dt` | 2.5e-4 to 1e-2 | 1e-2 | Time step size |
| `t_span` | (0, 500) | (0, 1000) | Simulation time range |

**Sources:** [examples/cavity/run-transient.py:47-49](), [examples/step/run-transient.py:28-30]()

## Callback System for Monitoring

The callback system provides real-time monitoring and data logging during simulations. Multiple callback types can be combined for comprehensive simulation tracking.

```mermaid
graph TD
    CallbackBase["CallbackBase Interface"]
    LogCallback["LogCallback<br/>Real-time logging"]
    CheckpointCallback["CheckpointCallback<br/>Periodic state saves"]
    ParaviewCallback["ParaviewCallback<br/>Visualization output"]
    
    CallbackBase -.-> LogCallback
    CallbackBase -.-> CheckpointCallback  
    CallbackBase -.-> ParaviewCallback
    
    LogCallback --> LogFunction["log_postprocess(flow)<br/>CFL, KE, TKE calculations"]
    CheckpointCallback --> H5Files["checkpoint.h5<br/>Simulation state"]
    ParaviewCallback --> ParaView["solution.pvd<br/>Flow fields"]
```

**Sources:** [examples/cavity/unsteady.py:47-57](), [examples/step/unsteady.py:64-74]()

### Log Callback Configuration

The `LogCallback` requires a postprocessing function that extracts quantities of interest:

```python
def log_postprocess(flow):
    KE = 0.5 * fd.assemble(fd.inner(flow.u, flow.u) * fd.dx)
    TKE = flow.evaluate_objective()
    CFL = flow.max_cfl(dt)
    mem_usage = psutil.virtual_memory().percent
    return [CFL, KE, TKE, mem_usage]
```

**Sources:** [examples/cavity/unsteady.py:32-37](), [examples/step/unsteady.py:49-54]()

## Control Input Examples

Simulations can include control inputs through controller functions passed to `hgym.integrate()`. The cylinder example demonstrates step input control:

```mermaid
flowchart LR
    Controller["controller(t, u)<br/>Step function logic"]
    MaxControl["flow.MAX_CONTROL<br/>Maximum actuation"]
    StepLogic["t > 5.0 condition<br/>Step activation"]
    Integration["hgym.integrate()<br/>controller parameter"]
    
    Controller --> StepLogic
    StepLogic --> MaxControl
    Controller --> Integration
```

**Sources:** [examples/cylinder/step_input.py:25-28](), [examples/cylinder/step_input.py:55-62]()

## File Organization and Output Management

Examples demonstrate consistent patterns for organizing simulation output files and managing computational resources.

### Directory Structure Pattern

```mermaid
graph TD
    OutputDir["output_dir<br/>Simulation-specific directory"]
    PVD["solution.pvd<br/>Visualization files"]
    Checkpoint["checkpoint.h5<br/>Simulation state"]
    Stats["stats.dat<br/>Time series data"]
    Steady["Re_steady.h5<br/>Base flow checkpoints"]
    
    OutputDir --> PVD
    OutputDir --> Checkpoint
    OutputDir --> Stats
    OutputDir --> Steady
```

**Sources:** [examples/cavity/unsteady.py:8-10](), [examples/step/unsteady.py:11-16]()

### Resource Monitoring

Examples include memory and computational performance monitoring:

- **DOF reporting**: `flow.mixed_space.dim()` for degrees of freedom [examples/step/solve-steady.py:22-23]()
- **Memory usage**: `psutil.virtual_memory().percent` in log callbacks [examples/cavity/unsteady.py:36]()
- **CFL monitoring**: `flow.max_cfl(dt)` for numerical stability [examples/cavity/unsteady.py:35]()

**Sources:** [examples/cavity/run-transient.py:22-27](), [examples/step/run-transient.py:24-25]()

---

# Page: Advanced Applications

# Advanced Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cylinder/lti_system.py](examples/cylinder/lti_system.py)
- [examples/cylinder/pd-control.py](examples/cylinder/pd-control.py)
- [examples/cylinder/pd-phase-sweep.py](examples/cylinder/pd-phase-sweep.py)
- [examples/cylinder/run-transient.py](examples/cylinder/run-transient.py)
- [examples/cylinder/stability.py](examples/cylinder/stability.py)

</details>



This document covers complex examples and advanced applications of HydroGym that demonstrate sophisticated fluid control, stability analysis, and parameter optimization workflows. These examples build upon the basic simulation capabilities to show how HydroGym can be used for research-level applications in flow control and computational fluid dynamics.

For basic simulation examples and introductory tutorials, see [Basic Simulation Examples](#8.1). For reinforcement learning integration, see [Reinforcement Learning Integration](#5). For fundamental control system concepts, see [Control Systems](#6.1).

## Control System Design Applications

The cylinder flow environment serves as the primary testbed for advanced control applications. These examples demonstrate closed-loop feedback control using PD controllers with filtered actuation and parameter optimization.

### PD Controller Implementation

The `PDController` class provides filtered feedback control for cylinder rotation actuation. The implementation includes configurable filter types and derivative filtering to handle measurement noise.

```mermaid
graph TD
    subgraph "Control Loop Architecture"
        Obs["`CL, CD Observations`"]
        Controller["`PDController`"]
        Actuator["`RotaryCylinder.set_control()`"]
        Flow["`RotaryCylinder Flow`"]
        Integration["`hgym.integrate()`"]
    end
    
    subgraph "Controller Configuration"
        Gains["`kp, kd gains`"]
        Filter["`Bilinear Filter N=20`"]
        TimeStep["`dt timestep`"]
    end
    
    subgraph "Monitoring System"
        LogCallback["`LogCallback`"]
        CheckpointCallback["`CheckpointCallback`"]
        ParaviewCallback["`ParaviewCallback`"]
    end
    
    Obs --> Controller
    Controller --> Actuator
    Actuator --> Flow
    Flow --> Integration
    Integration --> Obs
    
    Gains --> Controller
    Filter --> Controller  
    TimeStep --> Controller
    
    Integration --> LogCallback
    Integration --> CheckpointCallback
    Integration --> ParaviewCallback
```

**Sources:** [examples/cylinder/pd-control.py:1-112]()

The PD control implementation demonstrates several advanced features:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `PDController` | [examples/cylinder/pd-control.py:69-76]() | Filtered PD feedback with configurable derivatives |
| Controller function | [examples/cylinder/pd-control.py:79-83]() | Time-dependent control activation |
| Gain scheduling | [examples/cylinder/pd-control.py:60-63]() | Polar coordinate gain parameterization |
| Callback system | [examples/cylinder/pd-control.py:38-50]() | Real-time monitoring and logging |

**Sources:** [examples/cylinder/pd-control.py:60-94]()

### Parameter Sweep Studies

Advanced parameter optimization uses systematic sweeps through controller parameter space. The phase sweep example demonstrates phasor-based gain scheduling over multiple vortex shedding periods.

```mermaid
graph LR
    subgraph "Phase Sweep Workflow"
        InitialConditions["`Restart from checkpoint`"]
        PhasorLoop["`20 phase angles`"]
        ControllerUpdate["`Update kp, kd gains`"]
        TimeIntegration["`10 shedding periods per phase`"]
        DataCollection["`Log CL, CD, RAM usage`"]
    end
    
    subgraph "Gain Calculation"
        BaseGain["`k = 0.1`"]
        PhaseAngle["`θ ∈ [0, 2π]`"]
        PolarGains["`kp = k*cos(θ), kd = k*sin(θ)`"]
    end
    
    InitialConditions --> PhasorLoop
    PhasorLoop --> ControllerUpdate
    ControllerUpdate --> TimeIntegration
    TimeIntegration --> DataCollection
    DataCollection --> PhasorLoop
    
    BaseGain --> PolarGains
    PhaseAngle --> PolarGains
    PolarGains --> ControllerUpdate
```

**Sources:** [examples/cylinder/pd-phase-sweep.py:55-95]()

The parameter sweep demonstrates optimization-oriented control design:

- **Systematic exploration**: 20 uniformly distributed phase angles covering full parameter space
- **Temporal scheduling**: Each parameter set tested over 10 vortex shedding periods  
- **Performance metrics**: Continuous monitoring of lift coefficient, drag coefficient, and computational resources
- **Restart capability**: Integration from pre-computed transient checkpoints

**Sources:** [examples/cylinder/pd-phase-sweep.py:55-86]()

## Stability Analysis Applications

Linear stability analysis provides insight into flow transition mechanisms and control system design. The stability analysis workflow integrates Arnoldi iteration methods with Firedrake finite element discretizations.

### Eigenvalue Analysis Workflow

```mermaid
graph TD
    subgraph "Base Flow Computation"
        FlowSetup["`hgym.Cylinder(Re, mesh)`"]
        NewtonSolver["`hgym.NewtonSolver`"]
        SteadyState["`steady_solver.solve()`"]
        BaseFlow["`Base flow qB`"]
    end
    
    subgraph "Stability Analysis"
        Linearization["`Jacobian computation`"]
        ArnoldiMethod["`hgym.utils.stability_analysis()`"]
        EigenSolver["`SLEPc eigenvalue solver`"]
        Results["`Eigenvalues and eigenvectors`"]
    end
    
    subgraph "Output Processing"
        DirectModes["`Direct eigenmodes`"]
        AdjointModes["`Adjoint eigenmodes`"]
        Checkpoints["`HDF5 storage`"]
        Visualization["`ParaView output`"]
    end
    
    FlowSetup --> NewtonSolver
    NewtonSolver --> SteadyState
    SteadyState --> BaseFlow
    
    BaseFlow --> Linearization
    Linearization --> ArnoldiMethod
    ArnoldiMethod --> EigenSolver
    EigenSolver --> Results
    
    Results --> DirectModes
    Results --> AdjointModes
    DirectModes --> Checkpoints
    AdjointModes --> Checkpoints
    Checkpoints --> Visualization
```

**Sources:** [examples/cylinder/stability.py:1-167]()

### Stability Analysis Configuration

The stability analysis supports extensive configuration for research applications:

| Parameter | Configuration | Purpose |
|-----------|---------------|---------|
| Krylov dimension | `--krylov-dim 100` | Arnoldi subspace size |
| Spectral shift | `--sigma 0.0+0.0j` | Shift-invert transformation |
| Tolerance | `--tol 1e-10` | Eigenvalue convergence criteria |
| Restart method | `--schur` | Krylov-Schur restarting |
| Adjoint modes | `--no-adjoint` | Skip adjoint computation |

**Sources:** [examples/cylinder/stability.py:9-64]()

The implementation demonstrates several advanced numerical techniques:

- **Reynolds number continuation**: Gradual increase from Re=50 to target Reynolds number for convergence robustness
- **Shift-invert Arnoldi**: Spectral transformation for interior eigenvalue computation
- **Krylov-Schur restarting**: Memory-efficient iteration for large Krylov subspaces
- **Adjoint mode computation**: Dual eigenmodes for controllability and observability analysis

**Sources:** [examples/cylinder/stability.py:104-146]()

## Linear System Construction

Advanced applications require linear time-invariant (LTI) system representations for control design and model reduction. The LTI construction workflow demonstrates the "lifting" procedure for incorporating actuation boundary conditions.

### LTI System Derivation

```mermaid
graph TD
    subgraph "Base Flow Computation"
        FlowConfig["`hgym.RotaryCylinder(Re=100)`"]
        NewtonSolver["`hgym.NewtonSolver(flow)`"]
        BaseFlow["`qB = steady_solver.solve()`"]
    end
    
    subgraph "Linearization Process"
        NonlinearForm["`F = steady_solver.steady_form(qB)`"]
        Jacobian["`J = fd.derivative(F, qB)`"]
        LinearizedBCs["`flow.linearize_bcs(mixed=True)`"]
        ControlForcing["`flow.set_control([1.0])`"]
    end
    
    subgraph "Control Field Construction"
        InhomogeneousProblem["`J*qC = 0 with control BCs`"]
        ControlField["`qC control field solution`"]
        CheckpointSave["`HDF5 storage lin_fields.h5`"]
    end
    
    subgraph "LTI Form"
        StateSpace["`x' = A*x + B*u`"]
        Output["`y = C*x + D*u`"]
        LinearOperators["`A, B, C, D matrices`"]
    end
    
    FlowConfig --> NewtonSolver
    NewtonSolver --> BaseFlow
    
    BaseFlow --> NonlinearForm
    NonlinearForm --> Jacobian
    Jacobian --> LinearizedBCs
    LinearizedBCs --> ControlForcing
    
    ControlForcing --> InhomogeneousProblem
    InhomogeneousProblem --> ControlField
    ControlField --> CheckpointSave
    
    Jacobian --> StateSpace
    ControlField --> StateSpace
    StateSpace --> Output
    Output --> LinearOperators
```

**Sources:** [examples/cylinder/lti_system.py:1-66]()

The LTI construction follows the procedure from Barbagallo et al. (2009):

1. **Base flow computation**: Steady-state solution `qB` using Newton iteration
2. **Jacobian derivation**: Automatic differentiation of nonlinear residual form
3. **Control field construction**: Solution of inhomogeneous linearized problem with unit actuation
4. **System matrices**: Assembly of `A`, `B`, `C`, `D` operators from flow linearization

**Sources:** [examples/cylinder/lti_system.py:29-65]()

## Advanced Simulation Workflows

Complex applications require sophisticated workflow management combining multiple simulation phases, checkpoint management, and resource monitoring.

### Transient Simulation Pipeline

```mermaid
graph TD
    subgraph "Simulation Setup"
        FlowConfig["`hgym.RotaryCylinder(Re=100)`"]
        MeshResolution["`mesh='medium'`"]
        ElementType["`velocity_order=1, p1p1`"]
        Stabilization["`stabilization='gls'`"]
    end
    
    subgraph "Callback Configuration"
        LogCallback["`LogCallback: CL, CD, RAM`"]
        CheckpointCallback["`CheckpointCallback: interval=100`"]
        ParaviewCallback["`ParaviewCallback: visualization`"]
    end
    
    subgraph "Integration Parameters"
        TimeSpan["`t_span=(0, 300.0)`"]
        TimeStep["`dt=0.01`"]
        Controller["`controller=None`"]
    end
    
    subgraph "Output Management"
        DataLogging["`output/checkpoint_medium_p1p1.h5`"]
        PostProcessing["`Real-time monitoring`"]
        Visualization["`ParaView files`"]
    end
    
    FlowConfig --> LogCallback
    MeshResolution --> LogCallback
    ElementType --> LogCallback
    Stabilization --> LogCallback
    
    LogCallback --> CheckpointCallback
    CheckpointCallback --> ParaviewCallback
    
    ParaviewCallback --> TimeSpan
    TimeSpan --> TimeStep
    TimeStep --> Controller
    
    Controller --> DataLogging
    DataLogging --> PostProcessing
    PostProcessing --> Visualization
```

**Sources:** [examples/cylinder/run-transient.py:1-61]()

The transient simulation workflow demonstrates:

- **Memory monitoring**: Real-time RAM usage tracking with `psutil`
- **Adaptive checkpointing**: Periodic state saves for restart capability  
- **Performance logging**: Continuous monitoring of aerodynamic coefficients
- **Resource management**: Integration with system resource monitoring

**Sources:** [examples/cylinder/run-transient.py:31-51]()

## Integration with Analysis Tools

Advanced applications leverage external tools for specialized analysis capabilities. The framework provides interfaces to SLEPc eigenvalue solvers, ParaView visualization, and control system libraries.

### External Tool Integration

| Tool | Interface | Application |
|------|-----------|-------------|
| SLEPc | `hgym.utils.stability_analysis()` | Eigenvalue computation |
| ParaView | `hgym.io.ParaviewCallback()` | Flow visualization |
| Control library | `hydrogym.firedrake.utils.pd.PDController` | Feedback control |
| HDF5 | `hgym.io.CheckpointCallback()` | Data persistence |

The integration architecture supports:

- **Scalable eigenvalue computation**: SLEPc parallel eigensolvers for large-scale stability analysis
- **High-fidelity visualization**: ParaView export with custom post-processing functions
- **Control system design**: Integration with classical and modern control methods
- **Data persistence**: HDF5-based checkpointing for simulation restart and analysis workflows

**Sources:** [examples/cylinder/stability.py:122-161](), [examples/cylinder/pd-control.py:38-50](), [examples/cylinder/lti_system.py:62-65]()

---

# Page: Development and Configuration

# Development and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the development infrastructure, configuration systems, and tooling that support the HydroGym project. It covers the project structure, dependency management, code quality tools, and development workflows for contributors and advanced users.

For specific installation instructions and dependency details, see [Installation and Dependencies](#9.1). For testing procedures, see [Testing Framework](#9.2). For documentation generation, see [Documentation System](#9.4).

## Project Structure and Configuration

HydroGym uses a modern Python development stack centered around Poetry for dependency management and various automated tools for code quality and continuous integration.

### Dependency Management Architecture

```mermaid
graph TD
    subgraph "Primary Configuration"
        pyproject["pyproject.toml<br/>Poetry Configuration"]
        requirements["requirements.txt<br/>Minimal Dependencies"]
    end
    
    subgraph "Dependency Groups"
        core["Core Dependencies<br/>control, gmsh, gym, torch"]
        dev["Development Tools<br/>ruff, yapf, codespell, pytest"]
        interactive["Interactive Environment<br/>jupyterlab, notebook, seaborn"]
    end
    
    subgraph "External Systems"
        firedrake["Firedrake<br/>Finite Element Library"]
        ray["Ray<br/>Distributed Computing"]
        torch["PyTorch<br/>Machine Learning"]
    end
    
    pyproject --> core
    pyproject --> dev
    pyproject --> interactive
    requirements --> core
    
    core --> firedrake
    core --> ray
    core --> torch
    
    style pyproject fill:#e8f5e8
    style dev fill:#fff3e0
```

The project uses Poetry as the primary dependency manager, with [pyproject.toml:43-49]() defining core dependencies including `control`, `gmsh`, `gym`, and `torch`. Development dependencies are organized into separate groups for development tools [pyproject.toml:51-57]() and interactive environments [pyproject.toml:59-68]().

Sources: [pyproject.toml:1-86](), [requirements.txt:1-7]()

## Code Quality and Development Tools

### Automated Code Quality Pipeline

```mermaid
graph LR
    subgraph "Development Tools"
        ruff["Ruff<br/>Linting & Import Sorting"]
        yapf["YAPF<br/>Code Formatting"]
        codespell["Codespell<br/>Spell Checking"]
        pytest["Pytest<br/>Testing Framework"]
    end
    
    subgraph "Configuration"
        ruff_config["[tool.ruff]<br/>Line length: 120"]
        yapf_config["[tool.yapf]<br/>Based on yapf style"]
        codespell_config["[tool.codespell]<br/>Skip: svg, ipynb"]
    end
    
    subgraph "CI/CD Triggers"
        push["Push Events"]
        pr["Pull Requests"]
    end
    
    ruff --> ruff_config
    yapf --> yapf_config
    codespell --> codespell_config
    
    push --> ruff
    push --> yapf
    pr --> ruff
    pr --> yapf
    
    style ruff fill:#e1f5fe
    style yapf fill:#f3e5f5
```

The project enforces code quality through automated tools configured in [pyproject.toml:70-82](). Ruff handles linting with a 120-character line length [pyproject.toml:74](), while YAPF provides consistent code formatting [pyproject.toml:70-71](). Codespell checks for spelling errors while skipping binary files [pyproject.toml:80-81]().

Sources: [pyproject.toml:70-82](), [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

## Continuous Integration Infrastructure

### GitHub Actions Workflow

```mermaid
graph TD
    subgraph "CI Triggers"
        push_event["Push to Repository"]
        pr_event["Pull Request"]
    end
    
    subgraph "Ruff Workflow"
        ruff_setup["Setup Python 3.10<br/>Install ruff, codespell, tomli"]
        ruff_check["ruff check ."]
        spell_check["codespell --toml pyproject.toml"]
    end
    
    subgraph "YAPF Workflow"
        yapf_setup["Setup Python 3.10<br/>Install yapf, toml"]
        yapf_format["yapf --diff --recursive ."]
    end
    
    push_event --> ruff_setup
    pr_event --> ruff_setup
    push_event --> yapf_setup
    pr_event --> yapf_setup
    
    ruff_setup --> ruff_check
    ruff_check --> spell_check
    
    yapf_setup --> yapf_format
    
    style ruff_check fill:#e1f5fe
    style yapf_format fill:#f3e5f5
```

The CI system uses GitHub Actions with workflows for both linting [.github/workflows/ruff.yml:1-26]() and formatting [.github/workflows/yapf.yml:1-23](). Both workflows target Python 3.10 [.github/workflows/ruff.yml:10]() and trigger on push events and pull requests [.github/workflows/ruff.yml:3]().

Sources: [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

## Distributed Computing Configuration

### Ray Cluster Setup

```mermaid
graph TB
    subgraph "Ray Cluster Architecture"
        head_node["Head Node<br/>ray start --head"]
        worker_nodes["Worker Nodes<br/>ray start --address=HEAD_IP"]
    end
    
    subgraph "Python Integration"
        ray_init["ray.init(address=HEAD_IP)"]
        hydrogym_env["HydroGym Environment"]
    end
    
    subgraph "Resource Requirements"
        cpu_intensive["CPU-Intensive Workloads"]
        parallel_agents["Parallel RL Agents"]
    end
    
    subgraph "Environment Consistency"
        same_python["Same Python Environment"]
        same_deps["Same Dependencies"]
        same_libs["Same Libraries"]
    end
    
    head_node --> worker_nodes
    worker_nodes --> ray_init
    ray_init --> hydrogym_env
    
    hydrogym_env --> cpu_intensive
    cpu_intensive --> parallel_agents
    
    same_python --> head_node
    same_deps --> head_node
    same_libs --> head_node
    same_python --> worker_nodes
    same_deps --> worker_nodes
    same_libs --> worker_nodes
    
    style head_node fill:#e8f5e8
    style cpu_intensive fill:#fff3e0
```

HydroGym's distributed computing relies on Ray clusters configured for CPU-intensive workloads [docs/user_docs/ray.rst:11-12](). The setup requires environment consistency across all nodes [docs/user_docs/ray.rst:22-23]() and proper network configuration for head-worker communication [docs/user_docs/ray.rst:24-35]().

Sources: [docs/user_docs/ray.rst:1-45]()

## Project Metadata and Distribution

### Package Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Name** | `hydrogym` | Package identifier [pyproject.toml:2]() |
| **Version** | `0.1.2.3` | Development version [pyproject.toml:3]() |
| **Python Version** | `^3.10` | Minimum Python requirement [pyproject.toml:48]() |
| **License** | `MIT` | Open source license [pyproject.toml:13]() |
| **Status** | `Pre-Alpha` | Development maturity [pyproject.toml:16]() |

The project is configured as a scientific computing package targeting reinforcement learning and computational fluid dynamics [pyproject.toml:23-26](). The package includes comprehensive metadata for PyPI distribution [pyproject.toml:28-35]() and uses Poetry's modern build system [pyproject.toml:83-85]().

## Development Workflow

### Tool Configuration Summary

```mermaid
graph LR
    subgraph "Code Quality Tools"
        ruff_tool["Ruff<br/>E, F rules<br/>Ignore: F401, E731"]
        yapf_tool["YAPF<br/>yapf base style"]
        codespell_tool["Codespell<br/>Skip: svg, ipynb"]
    end
    
    subgraph "Development Process"
        local_dev["Local Development"]
        commit["Commit Changes"]
        ci_check["CI Validation"]
    end
    
    subgraph "Quality Gates"
        lint_pass["Linting Pass"]
        format_pass["Format Check"]
        spell_pass["Spell Check"]
    end
    
    local_dev --> commit
    commit --> ci_check
    
    ci_check --> lint_pass
    ci_check --> format_pass
    ci_check --> spell_pass
    
    ruff_tool --> lint_pass
    yapf_tool --> format_pass
    codespell_tool --> spell_pass
    
    style ci_check fill:#e1f5fe
    style lint_pass fill:#e8f5e8
```

The development workflow enforces quality through automated tooling configured in [pyproject.toml:73-81](). Ruff linting allows specific error types while ignoring unused imports and lambda assignments [pyproject.toml:76-78](). The CI system validates all changes through comprehensive checks before integration.

Sources: [pyproject.toml:73-81](), [.github/workflows/ruff.yml:22-26](), [.github/workflows/yapf.yml:22-23]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive guidance for installing HydroGym and managing its dependencies. It covers core system requirements, dependency management with Poetry, development environment setup, and distributed computing configuration with Ray clusters.

For information about the testing framework and validation procedures, see [Testing Framework](#9.2). For details on computational mesh files and data management, see [Mesh Files and Data Management](#9.3).

## Overview and System Requirements

HydroGym requires Python 3.10 and is designed to run on Unix-like systems including Linux and macOS. The framework depends on several computational libraries for finite element methods, machine learning, and distributed computing.

### Dependency Categories

```mermaid
graph TB
    subgraph "Core Dependencies"
        Python["python ^3.10"]
        Firedrake["Firedrake (external)"]
        Torch["torch ^2.0"]
        Gym["gym ^0.26.2"]
    end
    
    subgraph "Scientific Computing"
        Control["control ^0.9.2"]
        DMSuite["dmsuite ^0.1.1"]
        Gmsh["gmsh ^4.11.1"]
        ModRed["modred >= 2.1.0"]
    end
    
    subgraph "Development Tools"
        Ruff["ruff ^0.1.6"]
        Yapf["yapf ^0.40.2"]
        Pytest["pytest ^8.1.1"]
        Codespell["codespell ^2.2.6"]
    end
    
    subgraph "Interactive Environment"
        JupyterLab["jupyterlab ^3.5.2"]
        IPython["ipykernel ^6.19.4"]
        Matplotlib["mpltools ^0.2.0"]
        Seaborn["seaborn ^0.12.1"]
    end
    
    subgraph "Distributed Computing"
        Ray["Ray (external)"]
        RayCluster["Ray Cluster Setup"]
    end
    
    Python --> Torch
    Python --> Gym
    Control --> Python
    DMSuite --> Python
    Gmsh --> Python
    
    Firedrake -.-> "Finite Element Backend"
    Ray -.-> "Distributed RL Training"
    
    Ruff --> "Code Quality"
    Yapf --> "Code Quality"
    Pytest --> "Testing"
```

Sources: [pyproject.toml:43-49](), [requirements.txt:1-6]()

## Installation Methods

HydroGym supports two primary installation approaches: Poetry (recommended for development) and pip (for production deployment).

### Poetry Installation (Recommended)

Poetry provides comprehensive dependency management with lock files and virtual environment handling:

```bash
# Install Poetry if not already installed
curl -sSL https://install.python-poetry.org | python3 -

# Clone the repository
git clone https://github.com/dynamicslab/hydrogym.git
cd hydrogym

# Install dependencies and create virtual environment
poetry install

# Activate the virtual environment
poetry shell
```

The Poetry configuration includes three dependency groups defined in the `pyproject.toml`:

| Group | Purpose | Key Dependencies |
|-------|---------|------------------|
| **Main** | Core runtime dependencies | `control`, `gmsh`, `gym`, `torch` |
| **Dev** | Development and testing tools | `ruff`, `yapf`, `pytest`, `codespell` |
| **Interactive** | Jupyter notebook environment | `jupyterlab`, `ipykernel`, `seaborn` |

Sources: [pyproject.toml:43-68]()

### Pip Installation

For production environments or when Poetry is not available:

```bash
pip install -r requirements.txt
```

Note that this method provides only the core runtime dependencies and does not include development or interactive tools.

Sources: [requirements.txt:1-7]()

## Core Dependencies

### Computational Libraries

The core computational stack consists of several specialized libraries:

- **`firedrake`** (external): Finite element library for PDE solving - must be installed separately
- **`gmsh ^4.11.1`**: Mesh generation and preprocessing
- **`torch ^2.0`**: Neural network framework for reinforcement learning
- **`gym ^0.26.2`**: OpenAI Gym interface for RL environments

### Scientific Computing Dependencies  

- **`control ^0.9.2`**: Control systems analysis and design
- **`dmsuite ^0.1.1`**: Differential matrices for spectral methods
- **`modred >= 2.1.0`**: Model reduction algorithms and linear algebra

Sources: [pyproject.toml:43-49](), [requirements.txt:1-6]()

## Development Environment Setup

### Code Quality Tools

The development environment includes automated code quality enforcement:

```mermaid
graph LR
    subgraph "Git Workflow"
        Commit["git commit"]
        Push["git push"]
        PR["Pull Request"]
    end
    
    subgraph "GitHub Actions"
        RuffCheck["Ruff Linting"]
        YapfCheck["Yapf Formatting"]
        SpellCheck["Codespell"]
    end
    
    subgraph "Local Development"
        LocalRuff["ruff check ."]
        LocalYapf["yapf --diff --recursive ."]
        LocalSpell["codespell --toml pyproject.toml"]
    end
    
    Push --> RuffCheck
    Push --> YapfCheck  
    Push --> SpellCheck
    
    Commit -.-> LocalRuff
    Commit -.-> LocalYapf
    Commit -.-> LocalSpell
```

### Tool Configuration

Development tools are configured via `pyproject.toml`:

- **Ruff**: Line length 120, enables error (E) and undefined name (F) checks
- **Yapf**: Uses yapf base style for consistent formatting  
- **Codespell**: Skips SVG and Jupyter notebook files during spell checking

Sources: [pyproject.toml:70-81](), [.github/workflows/ruff.yml:1-26](), [.github/workflows/yapf.yml:1-23]()

### Development Workflow

```bash
# Install development dependencies
poetry install --with dev

# Run code quality checks locally
ruff check .
yapf --diff --recursive .
codespell --toml pyproject.toml

# Run tests
pytest
```

## Interactive Environment

For research and experimentation, install the interactive dependency group:

```bash
poetry install --with interactive
```

This provides:
- **JupyterLab**: Modern notebook interface
- **IPykernel**: Python kernel for Jupyter
- **Visualization tools**: `mpltools`, `seaborn` for plotting
- **Profiling**: `memory-profiler` for performance analysis

Sources: [pyproject.toml:59-68]()

## Distributed Computing with Ray

### Ray Cluster Architecture

For distributed reinforcement learning training, HydroGym integrates with Ray clusters:

```mermaid
graph TB
    subgraph "Ray Cluster Setup"
        HeadNode["Head Node<br/>ray start --head"]
        WorkerNode1["Worker Node 1<br/>ray start --address=HEAD_IP"]
        WorkerNode2["Worker Node 2<br/>ray start --address=HEAD_IP"]
        WorkerNodeN["Worker Node N<br/>ray start --address=HEAD_IP"]
    end
    
    subgraph "Python Application"
        RayInit["ray.init(address=HEAD_IP)"]
        HydroGym["FlowEnv Instances"]
        RLLib["Ray RLLib Training"]
    end
    
    subgraph "Requirements"
        SameEnv["Identical Python Environment<br/>on all nodes"]
        NetworkAccess["Network connectivity<br/>between nodes"]  
        CPUResources["High CPU core count<br/>preferred"]
    end
    
    HeadNode --> WorkerNode1
    HeadNode --> WorkerNode2
    HeadNode --> WorkerNodeN
    
    RayInit --> HeadNode
    RayInit --> HydroGym
    HydroGym --> RLLib
    
    SameEnv -.-> HeadNode
    SameEnv -.-> WorkerNode1
    NetworkAccess -.-> HeadNode
    CPUResources -.-> HeadNode
```

### Cluster Setup Process

1. **Environment Synchronization**: Ensure all cluster nodes have identical Python environments and HydroGym installations

2. **Head Node Initialization**:
   ```bash
   ray start --head
   ```

3. **Worker Node Connection**:
   ```bash
   ray start --address=IP_ADDRESS_OF_HEAD_NODE
   ```

4. **Application Configuration**:
   ```python
   import ray
   ray.init(address=IP_ADDRESS_OF_HEAD_NODE)
   ```

### Resource Requirements

HydroGym's distributed training is CPU-intensive, favoring clusters with high core counts over GPU resources. Network connectivity between nodes must allow Ray's communication protocols.

Sources: [docs/user_docs/ray.rst:1-45]()

## External Dependencies

### Firedrake Installation

Firedrake must be installed separately as it requires specific system-level dependencies:

```bash
curl -O https://raw.githubusercontent.com/firedrakeproject/firedrake/master/scripts/firedrake-install
python3 firedrake-install
```

### System-Level Requirements

- **Operating System**: macOS or Unix-like systems (Linux)
- **Python**: Version 3.10 or compatible
- **Build Tools**: C/C++ compiler for native extensions
- **MPI**: Message Passing Interface for parallel computing (required by Firedrake)

## Installation Verification

After installation, verify the setup by importing core components:

```python
# Test core framework
import hydrogym
from hydrogym.core import FlowConfig, TransientSolver

# Test specific environments  
from hydrogym import Cylinder, Pinball

# Test distributed computing (if Ray cluster is configured)
import ray
ray.init()
```

For comprehensive validation, run the test suite:

```bash
pytest tests/
```

Sources: [pyproject.toml:1-85](), [requirements.txt:1-7](), [docs/user_docs/ray.rst:1-45]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hydrogym/firedrake/envs/__init__.py](hydrogym/firedrake/envs/__init__.py)
- [test/test_cavity.py](test/test_cavity.py)
- [test/test_cyl.py](test/test_cyl.py)
- [test/test_pinball.py](test/test_pinball.py)
- [test/test_step.py](test/test_step.py)

</details>



This document covers HydroGym's testing infrastructure, validation procedures, and test suite organization. The testing framework ensures numerical accuracy, validates flow environment implementations, and verifies integration with reinforcement learning interfaces. For information about documentation testing and generation, see [Documentation System](#9.4).

## Test Organization and Structure

HydroGym's test suite is organized around individual flow environments, with each environment having comprehensive test coverage for different aspects of the simulation framework.

### Test File Structure

```mermaid
graph TB
    subgraph "Test Suite Organization"
        TestDir["test/"]
        CylTest["test_cyl.py<br/>Cylinder Flow Tests"]
        CavityTest["test_cavity.py<br/>Cavity Flow Tests"] 
        PinballTest["test_pinball.py<br/>Pinball Flow Tests"]
        StepTest["test_step.py<br/>Step Flow Tests"]
    end
    
    subgraph "Test Categories"
        ImportTests["Import Tests<br/>Mesh Loading"]
        SteadyTests["Steady-State Tests<br/>Newton Solver Validation"]
        TransientTests["Transient Tests<br/>Time Integration"]
        ControlTests["Control Tests<br/>Feedback Systems"]
        EnvTests["Environment Tests<br/>Gym Interface"]
        LinearTests["Linearization Tests<br/>Matrix Operations"]
    end
    
    TestDir --> CylTest
    TestDir --> CavityTest
    TestDir --> PinballTest
    TestDir --> StepTest
    
    CylTest --> ImportTests
    CylTest --> SteadyTests
    CylTest --> TransientTests
    CylTest --> ControlTests
    CylTest --> EnvTests
    CylTest --> LinearTests
    
    CavityTest --> ImportTests
    CavityTest --> SteadyTests
    CavityTest --> TransientTests
    CavityTest --> ControlTests
    CavityTest --> EnvTests
    
    PinballTest --> ImportTests
    PinballTest --> SteadyTests
    PinballTest --> TransientTests
    PinballTest --> ControlTests
    PinballTest --> EnvTests
    
    StepTest --> ImportTests
    StepTest --> SteadyTests
    StepTest --> TransientTests
    StepTest --> ControlTests
    StepTest --> EnvTests
```

Sources: [test/test_cyl.py:1-146](), [test/test_cavity.py:1-68](), [test/test_pinball.py:1-85](), [test/test_step.py:1-72]()

## Core Test Categories

### Import and Initialization Tests

Each flow environment includes basic import tests that verify mesh loading and environment initialization:

| Test Function | Purpose | Meshes Tested |
|---------------|---------|---------------|
| `test_import_medium()` | Verify medium mesh loading | medium |
| `test_import_fine()` | Verify fine mesh loading | fine |

These tests instantiate flow objects with different mesh resolutions to ensure proper mesh file access and geometric setup.

Sources: [test/test_cyl.py:9-15](), [test/test_cavity.py:7-13](), [test/test_pinball.py:5-7](), [test/test_step.py:6-12]()

### Steady-State Validation Tests

Steady-state tests use the `NewtonSolver` class to compute equilibrium solutions and validate against known benchmark results:

```mermaid
graph LR
    subgraph "Steady-State Test Flow"
        FlowInit["Flow Initialization<br/>hgym.Cylinder(Re=100)"]
        SolverInit["Newton Solver<br/>hgym.NewtonSolver(flow)"]
        Solve["Solve Steady State<br/>solver.solve()"]
        Forces["Compute Forces<br/>flow.compute_forces()"]
        Validate["Validate Against<br/>Reference Values"]
    end
    
    FlowInit --> SolverInit
    SolverInit --> Solve
    Solve --> Forces
    Forces --> Validate
```

Example validation targets include:
- Cylinder flow at Re=100: CD ≈ 1.2840, |CL| < 1e-3
- Pinball flow at Re=30: Specific force coefficients for each cylinder
- Rotary cylinder with rotation: Modified lift and drag coefficients

Sources: [test/test_cyl.py:17-25](), [test/test_pinball.py:9-21](), [test/test_cavity.py:15-19](), [test/test_step.py:14-19]()

### Transient Integration Tests

Transient tests verify time-stepping solvers and the high-level `integrate()` function:

```mermaid
graph TB
    subgraph "Transient Test Types"
        IntegrateTest["integrate() Function<br/>High-level Interface"]
        SolverTest["Direct Solver Usage<br/>SemiImplicitBDF.step()"]
        ParametrizedTest["Parametrized Tests<br/>Different BDF Orders"]
    end
    
    subgraph "Test Components"
        FlowSetup["Flow Configuration<br/>Mesh, Reynolds Number"]
        TimeParams["Time Parameters<br/>dt, t_span, order"]
        Execution["Simulation Execution<br/>Loop or integrate()"]
        Validation["Result Validation<br/>Convergence, Stability"]
    end
    
    IntegrateTest --> FlowSetup
    SolverTest --> FlowSetup
    ParametrizedTest --> FlowSetup
    
    FlowSetup --> TimeParams
    TimeParams --> Execution
    Execution --> Validation
```

The parametrized test `test_integrate()` validates different BDF orders (k=1,3) for robustness across integration schemes.

Sources: [test/test_cyl.py:45-50](), [test/test_cavity.py:28-38](), [test/test_pinball.py:39-43](), [test/test_step.py:29-38]()

### Control System Tests

Control tests validate feedback control implementations, actuator dynamics, and closed-loop behavior:

Key control test components:
- **PD Controller Testing**: Uses `PDController` class with specific gains and filtering
- **Feedback Control**: Simple opposition control strategies (e.g., `K * CL` for lift suppression)
- **Actuator Integration**: Tests for implicit actuator integration modes
- **Time-varying Control**: Controllers with time-dependent activation

Sources: [test/test_cyl.py:58-83](), [test/test_cavity.py:40-50](), [test/test_pinball.py:45-62](), [test/test_step.py:47-57]()

### Environment Interface Tests

Environment tests validate the `FlowEnv` Gym interface for reinforcement learning integration:

```mermaid
graph LR
    subgraph "Environment Test Flow"
        EnvConfig["env_config Dictionary<br/>flow, flow_config, solver"]
        EnvInit["FlowEnv Initialization<br/>hgym.FlowEnv(env_config)"]
        StepLoop["Step Loop<br/>env.step(action)"]
        Reset["Environment Reset<br/>env.reset()"]
    end
    
    subgraph "Validation Points"
        ObsValidation["Observation Validation<br/>Shape, Values"]
        RewardValidation["Reward Computation<br/>Feedback Response"]
        InfoValidation["Info Dictionary<br/>Additional Data"]
    end
    
    EnvConfig --> EnvInit
    EnvInit --> StepLoop
    StepLoop --> Reset
    
    StepLoop --> ObsValidation
    StepLoop --> RewardValidation
    StepLoop --> InfoValidation
```

Sources: [test/test_cyl.py:85-104](), [test/test_cavity.py:52-68](), [test/test_pinball.py:64-85](), [test/test_step.py:59-72]()

### Specialized Tests

#### Linearization Tests
The cylinder test suite includes linearization validation for stability analysis capabilities:

- Tests `hgym.modeling.linearize()` function with both standard and adjoint modes
- Validates matrix extraction for different backend options (scipy)
- Verifies linearization around steady-state base flows

#### Actuator Integration Tests
Advanced actuator tests validate implicit integration schemes:

- **No Damping Test**: Tests actuator with zero damping coefficient (`k=0`)
- **Fixed Torque Test**: Validates convergence to steady-state angular velocity under constant torque

Sources: [test/test_cyl.py:106-114](), [test/test_cyl.py:116-146]()

## Validation Procedures

### Numerical Accuracy Validation

Test functions include tolerance-based assertions to ensure numerical accuracy:

| Test Type | Typical Tolerance | Purpose |
|-----------|------------------|---------|
| Force Coefficients | 1e-3 | Validate lift/drag computation |
| Steady-State Convergence | 1e-2 | Ensure solver convergence |
| Control Response | Problem-specific | Verify control effectiveness |

### Reference Value Validation

Tests compare computed results against established benchmark values:
- Literature reference values for standard flow configurations
- Previously validated simulation results for complex geometries
- Known analytical solutions where available

### Regression Testing

The test suite serves as regression testing to ensure:
- Consistent behavior across code changes
- Numerical stability of solver implementations
- Proper interface behavior for RL integration

Sources: [test/test_cyl.py:22-25](), [test/test_pinball.py:14-20](), [test/test_cyl.py:40-42]()

## Running and Extending Tests

### Test Execution

Tests are designed to run with pytest framework:
- Individual test files can be run separately
- Parametrized tests automatically run multiple configurations
- Integration with continuous integration systems

### Adding New Tests

When extending the test suite:
1. Follow the established naming convention (`test_<functionality>`)
2. Include appropriate tolerance-based validations
3. Add both positive and edge case testing
4. Validate against known reference solutions where possible
5. Test both direct solver usage and high-level interface functions

### Test Dependencies

Tests require:
- `pytest` framework for test execution
- `firedrake` for finite element computations
- `numpy` for numerical operations
- Access to mesh files through proper data management

The test framework provides comprehensive validation of HydroGym's simulation capabilities while maintaining computational efficiency for regular development workflows.

Sources: [test/test_cyl.py:1-7](), [test/test_cavity.py:1-4](), [test/test_pinball.py:1-3](), [test/test_step.py:1-3]()

---

# Page: Mesh Files and Data Management

# Mesh Files and Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [hydrogym/firedrake/envs/cavity/fine.msh](hydrogym/firedrake/envs/cavity/fine.msh)
- [hydrogym/firedrake/envs/cavity/medium.msh](hydrogym/firedrake/envs/cavity/medium.msh)
- [hydrogym/firedrake/envs/cylinder/fine.msh](hydrogym/firedrake/envs/cylinder/fine.msh)
- [hydrogym/firedrake/envs/cylinder/medium.msh](hydrogym/firedrake/envs/cylinder/medium.msh)
- [hydrogym/firedrake/envs/pinball/fine.msh](hydrogym/firedrake/envs/pinball/fine.msh)
- [hydrogym/firedrake/envs/pinball/medium.msh](hydrogym/firedrake/envs/pinball/medium.msh)
- [hydrogym/firedrake/envs/step/coarse.geo](hydrogym/firedrake/envs/step/coarse.geo)
- [hydrogym/firedrake/envs/step/coarse.msh](hydrogym/firedrake/envs/step/coarse.msh)
- [hydrogym/firedrake/envs/step/fine.msh](hydrogym/firedrake/envs/step/fine.msh)
- [hydrogym/firedrake/envs/step/medium.msh](hydrogym/firedrake/envs/step/medium.msh)

</details>



This document covers the computational mesh organization, file storage systems, and data management practices in HydroGym. It explains how mesh files are stored using Git Large File Storage (LFS), organized by flow environment and resolution, and integrated into the simulation workflow.

For information about the flow environments that use these meshes, see [Flow Environments](#3). For details about the Firedrake implementation that loads and processes these meshes, see [Firedrake Implementation](#2.3).

## Purpose and Scope

HydroGym manages computational meshes for fluid dynamics simulations across multiple flow configurations. The mesh files define the spatial discretization for finite element computations and are organized by flow environment type and resolution level. The system uses Git LFS for efficient storage and version control of large binary mesh files while maintaining a clean repository structure.

## Git LFS Integration

HydroGym uses Git Large File Storage to manage mesh files efficiently. The `.gitattributes` configuration specifies that all `.msh` files are stored in LFS:

```
*.msh filter=lfs diff=lfs merge=lfs -text
```

**Git LFS Setup Workflow:**

```mermaid
graph TB
    CloneRepo["git clone hydrogym"]
    InstallLFS["git lfs install"]
    FetchFiles["git lfs fetch --all"]
    Ready["Mesh files available"]
    
    CloneRepo --> InstallLFS
    InstallLFS --> FetchFiles
    FetchFiles --> Ready
    
    subgraph "File Storage"
        LFSPointer["LFS pointer files<br/>in repository"]
        LFSObjects["Actual mesh files<br/>in LFS storage"]
    end
    
    FetchFiles --> LFSObjects
    LFSPointer -.-> LFSObjects
```

Sources: [.gitattributes:1](), [README.md:58-63]()

## Mesh File Organization

Mesh files are organized hierarchically by flow environment and resolution level. Each flow environment maintains its own mesh directory within the Firedrake implementation:

```mermaid
graph TB
    subgraph "hydrogym/firedrake/envs/"
        subgraph "cylinder/"
            CylMed["medium.msh"]
            CylFine["fine.msh"]
        end
        
        subgraph "pinball/"
            PinMed["medium.msh"]
            PinFine["fine.msh"]
        end
        
        subgraph "cavity/"
            CavMed["medium.msh"]
            CavFine["fine.msh"]
        end
        
        subgraph "step/"
            StepCoarse["coarse.msh"]
            StepMed["medium.msh"]
            StepFine["fine.msh"]
            StepGeo["coarse.geo"]
        end
    end
    
    subgraph "Git LFS Storage"
        LFSBackend["Binary mesh files<br/>stored in LFS"]
    end
    
    CylMed --> LFSBackend
    CylFine --> LFSBackend
    PinMed --> LFSBackend
    PinFine --> LFSBackend
    CavMed --> LFSBackend
    CavFine --> LFSBackend
    StepCoarse --> LFSBackend
    StepMed --> LFSBackend
    StepFine --> LFSBackend
```

Sources: [hydrogym/firedrake/envs/cylinder/medium.msh:1](), [hydrogym/firedrake/envs/pinball/fine.msh:1](), [hydrogym/firedrake/envs/cavity/medium.msh:1](), [hydrogym/firedrake/envs/step/coarse.msh:1]()

## Mesh Resolution Hierarchy

The mesh system provides multiple resolution levels to balance computational accuracy and performance:

| Resolution | Typical Use Case | File Size Range |
|------------|------------------|-----------------|
| `coarse.msh` | Rapid prototyping, debugging | ~3-4 MB |
| `medium.msh` | Standard simulations | ~2-6 MB |
| `fine.msh` | High-accuracy studies | ~5-12 MB |

**Mesh Resolution Selection:**

```mermaid
graph LR
    FlowConfig["FlowConfig class"]
    MeshParam["mesh parameter"]
    
    subgraph "Resolution Options"
        Coarse["'coarse'"]
        Medium["'medium'"]
        Fine["'fine'"]
    end
    
    subgraph "File Loading"
        LoadMesh["Firedrake mesh loading"]
        FEMSetup["Finite element setup"]
    end
    
    FlowConfig --> MeshParam
    MeshParam --> Coarse
    MeshParam --> Medium
    MeshParam --> Fine
    
    Coarse --> LoadMesh
    Medium --> LoadMesh
    Fine --> LoadMesh
    
    LoadMesh --> FEMSetup
```

Sources: [hydrogym/firedrake/envs/step/coarse.msh:1-3](), [hydrogym/firedrake/envs/step/medium.msh:1-3](), [hydrogym/firedrake/envs/step/fine.msh:1-3]()

## Geometry Definition

Some environments include geometry definition files (`.geo`) that specify the mesh generation parameters. The backwards-facing step environment provides an example:

**Geometry Parameters (Step Flow):**

```mermaid
graph TB
    subgraph "Geometry Definition"
        GeoFile["coarse.geo"]
        
        subgraph "Mesh Density"
            NearCorner["n = 150 (near corner)"]
            NearWalls["n1 = 100 (near walls)"]
            BulkFlow["n2 = 20 (bulk flow)"]
        end
        
        subgraph "Domain Dimensions"
            Inlet["L_in = 2.5"]
            Outlet["L_out = 15"]
            Height["h_in = 0.5"]
            Step["h_s = 0.5"]
        end
        
        subgraph "Control Features"
            ControlLoc["Control location"]
            SensorLoc["Sensor location"]
            ReattachPt["x_lr = 5.9 (reattachment)"]
        end
    end
    
    GeoFile --> NearCorner
    GeoFile --> NearWalls
    GeoFile --> BulkFlow
    GeoFile --> Inlet
    GeoFile --> Outlet
    GeoFile --> Height
    GeoFile --> Step
    GeoFile --> ControlLoc
    GeoFile --> SensorLoc
    GeoFile --> ReattachPt
```

Sources: [hydrogym/firedrake/envs/step/coarse.geo:1-10](), [hydrogym/firedrake/envs/step/coarse.geo:39-46]()

## Data Management Workflow

The mesh data management system integrates with the broader HydroGym workflow:

```mermaid
graph TB
    subgraph "Development Workflow"
        GeoDef["Geometry definition<br/>(.geo files)"]
        MeshGen["Mesh generation<br/>(Gmsh)"]
        LFSCommit["Git LFS commit"]
    end
    
    subgraph "Runtime Workflow"
        EnvSetup["Environment setup"]
        MeshLoad["Mesh loading"]
        FEMCompute["FEM computation"]
    end
    
    subgraph "Storage System"
        GitRepo["Git repository<br/>(pointers only)"]
        LFSStore["LFS storage<br/>(binary files)"]
    end
    
    GeoDef --> MeshGen
    MeshGen --> LFSCommit
    LFSCommit --> GitRepo
    LFSCommit --> LFSStore
    
    EnvSetup --> MeshLoad
    MeshLoad --> LFSStore
    MeshLoad --> FEMCompute
    
    GitRepo -.-> LFSStore
```

Sources: [hydrogym/firedrake/envs/step/coarse.geo:1](), [.gitattributes:1](), [README.md:58-63]()

## Integration with Flow Environments

Mesh files are automatically loaded by the FlowConfig implementations based on the specified resolution parameter:

**Flow Environment Mesh Integration:**

```mermaid
graph LR
    subgraph "Flow Environment Classes"
        CylinderFlow["Cylinder"]
        PinballFlow["Pinball"]
        CavityFlow["Cavity"]
        StepFlow["Step"]
    end
    
    subgraph "FlowConfig Base"
        FlowConfig["FlowConfig class"]
        MeshLoader["mesh loading logic"]
    end
    
    subgraph "Mesh Files"
        CylMeshes["cylinder/*.msh"]
        PinMeshes["pinball/*.msh"]
        CavMeshes["cavity/*.msh"]
        StepMeshes["step/*.msh"]
    end
    
    CylinderFlow --> FlowConfig
    PinballFlow --> FlowConfig
    CavityFlow --> FlowConfig
    StepFlow --> FlowConfig
    
    FlowConfig --> MeshLoader
    
    MeshLoader --> CylMeshes
    MeshLoader --> PinMeshes
    MeshLoader --> CavMeshes
    MeshLoader --> StepMeshes
```

Sources: [hydrogym/firedrake/envs/cylinder/medium.msh:1](), [hydrogym/firedrake/envs/pinball/medium.msh:1](), [hydrogym/firedrake/envs/cavity/medium.msh:1](), [hydrogym/firedrake/envs/step/coarse.msh:1]()

## File Format and Storage Details

All mesh files follow the Git LFS pointer format with SHA256 checksums for integrity verification:

| Environment | File | Size | SHA256 Hash |
|-------------|------|------|-------------|
| Step | coarse.msh | 3.6 MB | ab84d9910329b58d... |
| Pinball | fine.msh | 5.1 MB | 64cad7143e7469d2... |
| Pinball | medium.msh | 2.3 MB | b56f4d420cd91fca... |
| Step | fine.msh | 12.1 MB | 23355234e8fd330b... |
| Cylinder | fine.msh | 9.6 MB | 8c96c3e7f0665f3e... |

The LFS pointer files contain version information, object identifiers, and file sizes for efficient retrieval and verification.

Sources: [hydrogym/firedrake/envs/step/coarse.msh:1-3](), [hydrogym/firedrake/envs/pinball/fine.msh:1-3](), [hydrogym/firedrake/envs/cylinder/fine.msh:1-3]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_templates/custom-class-template.rst](docs/_templates/custom-class-template.rst)
- [docs/_templates/custom-module-template.rst](docs/_templates/custom-module-template.rst)
- [docs/api.rst](docs/api.rst)
- [docs/conf.py](docs/conf.py)
- [docs/html/.buildinfo](docs/html/.buildinfo)
- [docs/index.rst](docs/index.rst)
- [docs/quickstart.rst](docs/quickstart.rst)
- [docs/requirements.txt](docs/requirements.txt)

</details>



## Purpose and Scope

This document covers HydroGym's Sphinx-based documentation system, including configuration, theme customization, API reference generation, and content organization. The documentation system automatically generates API references from docstrings and provides structured user guides and tutorials.

For information about installation and development setup, see [Installation and Dependencies](#9.1). For details about the testing framework that validates documentation examples, see [Testing Framework](#9.2).

## Documentation Architecture

The documentation system is built on Sphinx with a hierarchical structure that separates user guides, API references, and development documentation.

**Documentation System Architecture**

```mermaid
graph TD
    ConfPy["docs/conf.py<br/>Sphinx Configuration"]
    IndexRst["docs/index.rst<br/>Main Landing Page"]
    
    subgraph "Content Sources"
        UserGuides["User Guides<br/>quickstart.rst, basics.rst"]
        APISource["API Sources<br/>api.rst, autosummary"]
        DevDocs["Developer Docs<br/>dev_notes/"]
        Templates["Custom Templates<br/>_templates/"]
    end
    
    subgraph "Sphinx Extensions"
        Autodoc["sphinx.ext.autodoc<br/>API Generation"]
        Autosummary["sphinx.ext.autosummary<br/>Module Summaries"]
        Napoleon["sphinx.ext.napoleon<br/>Google/NumPy Docstrings"]
        SphinxDesign["sphinx_design<br/>UI Components"]
    end
    
    subgraph "Theme System"
        BookTheme["sphinx_book_theme<br/>Base Theme"]
        StaticAssets["_static/<br/>Images, CSS, Logo"]
        ThemeConfig["html_theme_options<br/>GitHub Integration"]
    end
    
    subgraph "Output"
        HTMLBuild["HTML Documentation<br/>Built Site"]
        APIDocs["API Reference<br/>_autosummary/"]
    end
    
    ConfPy --> Autodoc
    ConfPy --> Autosummary
    ConfPy --> Napoleon
    ConfPy --> SphinxDesign
    ConfPy --> BookTheme
    ConfPy --> ThemeConfig
    
    IndexRst --> UserGuides
    IndexRst --> APIDocs
    IndexRst --> DevDocs
    
    APISource --> Autosummary
    Templates --> Autosummary
    BookTheme --> StaticAssets
    
    Autodoc --> HTMLBuild
    Autosummary --> APIDocs
    UserGuides --> HTMLBuild
    APIDocs --> HTMLBuild
    StaticAssets --> HTMLBuild
```

Sources: [docs/conf.py:1-74](), [docs/index.rst:1-85](), [docs/_templates/custom-module-template.rst:1-66]()

## Sphinx Configuration

The main configuration is centralized in `docs/conf.py` which defines project metadata, extensions, and build settings.

### Core Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Project Name | "Hydrogym" | Display name in documentation |
| Version | "0.1.0" | Current version number |
| Theme | "sphinx_book_theme" | Modern book-style layout |
| Logo | "_static/imgs/logo.svg" | Brand identity |

The configuration enables comprehensive API documentation through multiple extensions:

**Sphinx Extensions Pipeline**

```mermaid
graph LR
    SourceCode["Python Source<br/>hydrogym/"]
    
    subgraph "Extension Processing"
        MockImports["autodoc_mock_imports<br/>firedrake, pyadjoint, ufl"]
        Autodoc["sphinx.ext.autodoc<br/>Extract docstrings"]
        Napoleon["sphinx.ext.napoleon<br/>Parse Google/NumPy format"]
        Autosummary["sphinx.ext.autosummary<br/>Generate module pages"]
        ViewCode["sphinx.ext.viewcode<br/>Add source links"]
    end
    
    subgraph "Templates"
        ModuleTemplate["custom-module-template.rst<br/>Module page layout"]
        ClassTemplate["custom-class-template.rst<br/>Class page layout"]
    end
    
    subgraph "Output"
        AutosummaryDir["_autosummary/<br/>Generated API docs"]
        HTMLPages["HTML Pages<br/>Final documentation"]
    end
    
    SourceCode --> MockImports
    MockImports --> Autodoc
    Autodoc --> Napoleon
    Napoleon --> Autosummary
    Autosummary --> ViewCode
    
    ModuleTemplate --> Autosummary
    ClassTemplate --> Autosummary
    
    Autosummary --> AutosummaryDir
    ViewCode --> HTMLPages
    AutosummaryDir --> HTMLPages
```

Sources: [docs/conf.py:18-30](), [docs/conf.py:44-49](), [docs/conf.py:31-35]()

### Mock Imports

Since HydroGym depends on Firedrake and other complex scientific computing libraries, the documentation system uses mock imports to build documentation without requiring these dependencies on the documentation server:

```python
autodoc_mock_imports = [
    "firedrake",
    "pyadjoint", 
    "ufl",
    "mpi4py",
]
```

This allows the documentation to build in environments where these heavy dependencies are not available.

Sources: [docs/conf.py:44-49]()

## Theme and Styling

The documentation uses the `sphinx-book-theme` which provides a modern, responsive layout with integrated navigation and GitHub integration.

### Theme Configuration

The theme is configured with GitHub repository integration and navigation controls:

| Option | Value | Purpose |
|--------|-------|---------|
| `repository_url` | "https://github.com/dynamicslab/hydrogym" | Links to source repository |
| `use_repository_button` | True | Adds "View on GitHub" button |
| `use_issues_button` | True | Adds "Open Issue" button |
| `show_navbar_depth` | 1 | Controls navigation depth |
| `prev_next_buttons_location` | None | Disables navigation buttons |

### Static Assets

The documentation includes custom static assets in the `_static/` directory:
- Logo files (SVG format for scalability)
- Custom CSS overrides
- Image assets for examples and diagrams

Sources: [docs/conf.py:62-70](), [docs/conf.py:56-60]()

## API Reference Generation

The API documentation is automatically generated using Sphinx's `autosummary` extension with custom templates for consistent formatting.

### Autosummary Configuration

The system uses recursive autosummary generation starting from the root `hydrogym` module:

```rst
.. autosummary::
   :toctree: _autosummary
   :template: custom-module-template.rst
   :recursive:

   hydrogym
```

This generates a complete API reference tree in the `_autosummary/` directory.

### Custom Templates

Two custom templates control the layout of generated API documentation:

**Template Structure**

```mermaid
graph TD
    APIRst["docs/api.rst<br/>Autosummary Entry Point"]
    
    subgraph "Template Processing"
        ModuleTemplate["custom-module-template.rst<br/>Module Page Layout"]
        ClassTemplate["custom-class-template.rst<br/>Class Page Layout"]
    end
    
    subgraph "Template Sections"
        ModuleAttrs["Module Attributes<br/>autosummary list"]
        ModuleFuncs["Functions<br/>autosummary with nosignatures"]
        ModuleClasses["Classes<br/>uses custom-class-template"]
        ModuleExceptions["Exceptions<br/>autosummary list"]
    end
    
    subgraph "Class Template Sections"
        ClassMembers["Members<br/>show-inheritance"]
        ClassMethods["Methods<br/>filtered non-private"]
        ClassAttributes["Attributes<br/>autosummary list"]
    end
    
    APIRst --> ModuleTemplate
    ModuleTemplate --> ClassTemplate
    
    ModuleTemplate --> ModuleAttrs
    ModuleTemplate --> ModuleFuncs
    ModuleTemplate --> ModuleClasses
    ModuleTemplate --> ModuleExceptions
    
    ClassTemplate --> ClassMembers
    ClassTemplate --> ClassMethods
    ClassTemplate --> ClassAttributes
```

Sources: [docs/api.rst:1-6](), [docs/_templates/custom-module-template.rst:1-66](), [docs/_templates/custom-class-template.rst:1-34]()

### Autodoc Settings

Key autodoc configurations ensure comprehensive documentation:

| Setting | Value | Effect |
|---------|-------|--------|
| `autosummary_generate` | True | Auto-generates summary pages |
| `autoclass_content` | "both" | Includes class and `__init__` docstrings |
| `autodoc_inherit_docstrings` | True | Inherits parent class docstrings |
| `html_show_sourcelink` | False | Hides source links in HTML |

Sources: [docs/conf.py:31-35]()

## Content Organization

The documentation follows a hierarchical structure defined in the main `index.rst` toctree:

### Documentation Structure

```mermaid
graph TD
    IndexRst["index.rst<br/>Main Landing Page"]
    
    subgraph "User Documentation"
        Installation["installation.rst<br/>Setup Instructions"]
        Quickstart["quickstart.rst<br/>Getting Started"]
        Basics["basics.rst<br/>Core Concepts"]
        UserDocs["user_docs/index.rst<br/>Detailed Guides"]
    end
    
    subgraph "Integration Guides"
        Integrations["integrations/index.rst<br/>RL Frameworks"]
    end
    
    subgraph "Reference Materials"
        Glossary["glossary.rst<br/>Term Definitions"]
        DevNotes["dev_notes/index.rst<br/>Developer Info"]
        APIRef["_autosummary/hydrogym.rst<br/>Auto-generated API"]
    end
    
    IndexRst --> Installation
    IndexRst --> Quickstart
    IndexRst --> Basics
    IndexRst --> UserDocs
    IndexRst --> Integrations
    IndexRst --> Glossary
    IndexRst --> DevNotes
    IndexRst --> APIRef
    
    style APIRef fill:#f9f9f9
    style UserDocs fill:#e8f4f8
```

Sources: [docs/index.rst:73-84]()

### Grid Layout System

The main page uses `sphinx-design` grid components to create a responsive feature overview:

```rst
.. grid::
   .. grid-item-card::
      :columns: 12 12 12 6
      
      .. card:: Hierarchical Design
```

This creates a 2x2 grid layout highlighting key features with responsive column sizing.

Sources: [docs/index.rst:13-66]()

## Build Process

The documentation build process transforms reStructuredText sources into HTML output through Sphinx's processing pipeline.

### Dependencies

Core documentation dependencies are specified in `docs/requirements.txt`:

| Package | Version | Purpose |
|---------|---------|---------|
| `sphinx` | 5.0.2 | Core documentation framework |
| `sphinx-book-theme` | - | Modern responsive theme |
| `sphinx-design` | 0.5.0 | UI components and grids |
| `sphinx-rtd-theme` | 1.0.0 | Alternative theme option |

Additional dependencies provide extended functionality for math rendering, code highlighting, and cross-referencing.

Sources: [docs/requirements.txt:1-29]()

### Intersphinx Mapping

The configuration includes intersphinx mappings for cross-referencing external documentation:

```python
intersphinx_mapping = {
    "rtd": ("https://docs.readthedocs.io/en/stable/", None),
    "python": ("https://docs.python.org/3/", None),
    "sphinx": ("https://www.sphinx-doc.org/en/master/", None),
}
```

This enables linking to Python standard library and Sphinx documentation.

Sources: [docs/conf.py:36-41]()

## Contributing to Documentation

### Adding New Content

1. **User Guides**: Add new `.rst` files in the `docs/` directory and include them in the `index.rst` toctree
2. **API Documentation**: Add docstrings to Python modules - they will be automatically included
3. **Examples**: Add code examples to the quickstart guide or create new example files

### Template Customization

The custom templates can be modified to change the layout of generated API documentation:
- `custom-module-template.rst` controls module page structure
- `custom-class-template.rst` controls class documentation layout

### Building Locally

To build the documentation locally:
1. Install dependencies: `pip install -r docs/requirements.txt`
2. Run Sphinx build: `sphinx-build docs/ docs/_build/html`
3. View results in `docs/_build/html/index.html`

Sources: [docs/_templates/custom-module-template.rst:1-66](), [docs/_templates/custom-class-template.rst:1-34]()