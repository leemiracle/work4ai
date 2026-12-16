<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 3 Flow Environments · fetched 2026-11-13 -->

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

