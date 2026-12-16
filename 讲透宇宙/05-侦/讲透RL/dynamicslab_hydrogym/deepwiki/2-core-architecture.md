<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 2 Core Architecture · fetched 2026-11-13 -->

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

