<!-- source: DeepWiki mcp.deepwiki.com · repo google/brax · page 2 Core Physics System · fetched 2026-11-13 -->

# Core Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/base.py](brax/base.py)
- [brax/envs/base.py](brax/envs/base.py)
- [brax/io/json.py](brax/io/json.py)
- [brax/io/mjcf.py](brax/io/mjcf.py)
- [brax/kinematics.py](brax/kinematics.py)
- [brax/kinematics_test.py](brax/kinematics_test.py)
- [brax/math.py](brax/math.py)
- [brax/mjx/perf_test.py](brax/mjx/perf_test.py)
- [brax/mjx/pipeline.py](brax/mjx/pipeline.py)
- [brax/mjx/pipeline_test.py](brax/mjx/pipeline_test.py)
- [brax/positional/collisions.py](brax/positional/collisions.py)

</details>



The Core Physics System in Brax provides the fundamental architecture and data structures for physics simulation. It defines how physical objects and their interactions are represented, how state is tracked through time, and how different simulation methods (pipelines) access and modify this state. This page describes the core components that enable Brax's differentiable physics capabilities.

For information about specific physics simulation methods, see [Physics Pipelines](#2.2). For environments built on top of this core system, see [Environments](#3).

## System Architecture

Brax's physics system is designed around a set of core data structures that represent the state of the physical world and how it evolves over time. These structures are highly optimized for JAX-based computation, enabling efficient vectorization, automatic differentiation, and hardware acceleration.

```mermaid
classDiagram
    class System {
        +opt: Options
        +timestep: float
        +link_names: List[str]
        +link_idx: Array
        +ngeom: int
        +geom_type: Array
        +geom_pos: Array
        +geom_quat: Array
        +geom_size: Array
        +geom_bodyid: Array
        +geom_dataid: Array
        +mj_model: MjModel
        +init_q: Array
        +init_qd: Array
    }
    
    class State {
        +q: Vector
        +qd: Vector
        +x: Transform
        +xd: Motion
        +contact: Contact
    }
    
    class Motion {
        +vel: Vector3
        +ang: Vector3
    }
    
    class Transform {
        +pos: Vector3
        +rot: Quaternion
    }
    
    System -- State: "initializes and updates"
    System -- Transform: "tracks positions"
    System -- Motion: "tracks velocities"
    State *-- Transform: "contains"
    State *-- Motion: "contains"
```

Sources: [brax/__init__.py:19-22]()

### Key Components

The Core Physics System consists of four primary classes:

1. **System**: Represents the complete physics system, including all physical properties, objects, and simulation parameters. It's the central object that orchestrates the physics simulation.

2. **State**: Encapsulates the current state of the simulation, including joint positions and velocities, world positions and orientations, and auxiliary information like contact points.

3. **Motion**: Represents the velocity components of physical objects, including linear and angular velocity vectors.

4. **Transform**: Represents the position and orientation of physical objects in 3D space, using position vectors and quaternion rotations.

## Simulation Flow

The Core Physics System provides a consistent interface for simulation regardless of which underlying physics pipeline is used. This allows users to easily switch between different simulation methods without changing their code.

```mermaid
flowchart TD
    subgraph "Simulation Flow"
        Init["System initialization
        - Load MJCF
        - Create System object"]
        State0["Initial State
        - q: joint positions
        - qd: joint velocities"]
        Step["Step function
        - Apply forces
        - Resolve constraints
        - Integrate motion"]
        State1["Updated State
        - New positions
        - New velocities"]
        Viz["Visualization
        - HTML/JSON output
        - Rendering"]
    
        Init --> State0
        State0 --> Step
        Step --> State1
        State1 --> Step
        State1 --> Viz
    end
    
    subgraph "Physics Pipelines"
        MJX["MJX Pipeline
        MuJoCo XLA"]
        GEN["Generalized Pipeline
        (Generalized coordinates)"]
        POS["Positional Pipeline
        (Position-based dynamics)"]
        SPR["Spring Pipeline
        (Impulse-based)"]
    end
    
    Step --- MJX
    Step --- GEN
    Step --- POS
    Step --- SPR
```

Sources: [brax/generalized/pipeline.py:32-61](), [brax/positional/pipeline.py:33-60](), [brax/spring/pipeline.py:33-75]()

### Pipeline Interface

All physics pipelines in Brax follow a common interface pattern with two key functions:

1. **init**: Initializes the physics state from joint positions and velocities
   ```python
   def init(sys: System, q: jax.Array, qd: jax.Array, ...) -> State:
       # Initialize the physics state
   ```

2. **step**: Advances the simulation by one timestep
   ```python
   def step(sys: System, state: State, act: jax.Array, ...) -> State:
       # Update the physics state based on actions
   ```

These consistent interfaces enable Brax to seamlessly switch between different physics simulation methods while maintaining the same high-level API.

Sources: [brax/generalized/pipeline.py:64-94](), [brax/positional/pipeline.py:63-124](), [brax/spring/pipeline.py:78-131]()

## Core Data Structures

### System

The `System` class represents the entire physics system, containing all the information needed to simulate physics, including:

- Physical properties (gravity, timestep)
- Link and joint definitions
- Actuator configurations
- Collision geometry
- Simulation parameters

The System object is typically created by loading an MJCF (MuJoCo XML configuration) file and remains constant throughout the simulation.

### State

The `State` class represents the complete state of the physical system at a point in time. While the exact fields may vary between physics pipelines, all State implementations include:

| Field | Type | Description |
|-------|------|-------------|
| `q` | jax.Array | Joint positions/angles |
| `qd` | jax.Array | Joint velocities |
| `x` | Transform | World-space positions and orientations |
| `xd` | Motion | World-space linear and angular velocities |
| `contact` | Optional | Contact information for debugging |

Different pipelines may extend the State with additional fields specific to their simulation method:

- **Generalized pipeline**: Adds constraint and mass matrix information
- **Positional pipeline**: Adds center-of-mass coordinates and joint space transforms
- **Spring pipeline**: Adds inverse inertia tensors and mass information

Sources: [brax/generalized/pipeline.py:52-61](), [brax/positional/pipeline.py:54-60](), [brax/spring/pipeline.py:61-75]()

### Motion

The `Motion` class encapsulates velocity information with two primary components:

```python
class Motion:
    vel: jax.Array  # Linear velocity (3D vector)
    ang: jax.Array  # Angular velocity (3D vector)
```

This class provides a unified way to represent and manipulate the movement of physical objects, including operations like addition, scaling, and conversion between different coordinate systems.

### Transform

The `Transform` class represents the position and orientation of physical bodies:

```python
class Transform:
    pos: jax.Array  # Position (3D vector)
    rot: jax.Array  # Rotation (quaternion [w,x,y,z])
```

Transforms can be composed, inverted, and applied to points or vectors. The quaternion representation for rotation enables stable and efficient orientation calculations.

## Visualization and I/O

The Core Physics System integrates with Brax's I/O capabilities to enable visualization and serialization of physics states.

```mermaid
flowchart TD
    subgraph "Core Physics"
        System["System"]
        State["State"]
    end
    
    subgraph "I/O System"
        JSON["JSON Serialization
        brax.io.json"]
        HTML["HTML Renderer
        brax.io.html"]
    end
    
    System --> JSON
    State --> JSON
    JSON --> HTML
    HTML --> Browser["Browser Visualization"]
```

Sources: [brax/io/json.py:96-156](), [brax/io/json.py:159-162](), [brax/io/html.py:29-34](), [brax/io/html.py:56-76]()

### JSON Serialization

The `brax.io.json` module provides functionality to serialize System and State objects into JSON format, which can be used for:

- Saving simulation states
- Loading states for continued simulation
- Sharing simulation results
- Visualization through the HTML renderer

### HTML Rendering

The `brax.io.html` module enables rendering simulation states in a web browser:

```python
# Example of rendering a simulation
brax.io.html.save('simulation.html', sys, states)
# or
html_string = brax.io.html.render(sys, states)
```

This generates an interactive 3D visualization of the physics simulation that can be viewed in any modern web browser.

## Integration with Physics Pipelines

The Core Physics System provides the foundation upon which the four physics pipelines in Brax are built. Each pipeline implements its own versions of the `init` and `step` functions, but they all operate on the same core data structures.

```mermaid
flowchart TD
    subgraph "Core Physics System"
        System["System"]
        State["State"]
        Motion["Motion"]
        Transform["Transform"]
    end
    
    subgraph "Physics Pipelines"
        MJX["MJX Pipeline (init/step)
        MuJoCo-compatible simulation"]
        
        GEN["Generalized Pipeline (init/step)
        Generalized coordinates"]
        
        POS["Positional Pipeline (init/step)
        Position-based dynamics"]
        
        SPR["Spring Pipeline (init/step)
        Impulse-based simulation"]
    end
    
    System --> MJX & GEN & POS & SPR
    MJX & GEN & POS & SPR --> State
    State --> Transform
    State --> Motion
```

Sources: [README.md:24-42]()

Each pipeline has different trade-offs in terms of speed, accuracy, and numerical stability:

| Pipeline | Method | Strengths | Use Cases |
|----------|--------|-----------|-----------|
| MJX | MuJoCo XLA | Accuracy, MuJoCo compatibility | Physics research, robotics |
| Generalized | Generalized coordinates | Accuracy, joint constraints | Complex articulated bodies |
| Positional | Position Based Dynamics | Stability, contact handling | Environments with many contacts |
| Spring | Impulse-based methods | Speed, simplicity | Rapid experimentation |

The Core Physics System's unified interface allows users to easily switch between these pipelines to find the best approach for their specific application.

Sources: [README.md:28-38]()

---

