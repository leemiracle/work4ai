# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/io/html.py](brax/io/html.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)
- [docs/release-notes/v0.12.4.md](docs/release-notes/v0.12.4.md)
- [docs/release-notes/v0.12.5.md](docs/release-notes/v0.12.5.md)
- [docs/release-notes/v0.13.0.md](docs/release-notes/v0.13.0.md)
- [docs/release-notes/v0.14.0.md](docs/release-notes/v0.14.0.md)
- [docs/release-notes/v0.14.1.md](docs/release-notes/v0.14.1.md)
- [pyproject.toml](pyproject.toml)

</details>



This page introduces the Brax repository, its purpose, and its major subsystems. It is intended as the entry point for understanding how the codebase is organized. For detailed treatment of any subsystem, follow the links to the relevant child pages.

> **Maintenance notice (as of v0.12.4):** Only `brax/training` is actively maintained. For physics simulation, users are directed to [MuJoCo MJX](https://github.com/google-deepmind/mujoco) or [MuJoCo Warp](https://github.com/google-deepmind/mujoco_warp). For environments, users are directed to [MuJoCo Playground](https://github.com/google-deepmind/mujoco_playground). See [README.md:3-4]().

---

## What Brax Is

Brax is a differentiable physics engine and reinforcement learning toolkit written in [JAX](https://github.com/google/jax). Its primary design goals are:

- **Speed** — millions of physics steps per second on TPU/GPU via XLA compilation.
- **Scalability** — single-device and massively parallel multi-device simulation without distributed infrastructure.
- **Differentiability** — the physics simulation is end-to-end differentiable, enabling gradient-based policy optimization directly through the simulator.
- **Interoperability** — compatible with standard RL frameworks (Gym, DM-Env, PyTorch).

The package is available as `brax` on PyPI and requires Python ≥ 3.10 and JAX ≥ 0.4.6. See [pyproject.toml:6-54]().

The four top-level symbols exported from `brax.__init__` are `System`, `State`, `Transform`, and `Motion` — the core data model types. See [brax/__init__.py:19-23]().

Sources: [README.md:1-18](), [pyproject.toml:6-54](), [brax/__init__.py]()

---

## Repository Structure

**Top-level package layout:**

| Package / Module | Role |
|---|---|
| `brax/base.py` | Core data model: `System`, `State`, `Transform`, `Motion` |
| `brax/mjx/` | MuJoCo XLA physics backend (highest fidelity) |
| `brax/generalized/` | Generalized-coordinates physics backend |
| `brax/positional/` | Position-Based Dynamics backend |
| `brax/spring/` | Impulse-based fast backend |
| `brax/envs/` | Environment definitions, registry, and wrappers |
| `brax/training/` | RL agents and shared training infrastructure |
| `brax/io/` | MJCF loading, JSON serialization, HTML/image rendering, PyTorch bridge |
| `brax/math.py` | Math utilities (quaternion ops, rotations) |
| `brax/kinematics.py` | Forward/inverse kinematic transforms |
| `brax/geometry/` | Collision geometry utilities |

**Subsystem relationship diagram:**

```mermaid
graph TD
    subgraph "Core Data Model"
        System["System"]
        State["State"]
        Transform["Transform"]
        Motion["Motion"]
    end

    subgraph "Physics Backends"
        MJX["brax/mjx"]
        GEN["brax/generalized"]
        POS["brax/positional"]
        SPR["brax/spring"]
    end

    subgraph "Environments (brax/envs)"
        BaseEnv["Env (abstract)"]
        PipelineEnv["PipelineEnv"]
        ConcreteEnvs["Ant, Humanoid, Hopper, ..."]
        Wrappers["VmapWrapper, EpisodeWrapper,\nAutoResetWrapper, EvalWrapper"]
        ExtWrappers["GymWrapper, VectorGymWrapper,\nDmEnvWrapper"]
    end

    subgraph "Training (brax/training)"
        Agents["PPO, SAC, ES, ARS, APG, BC"]
        Infra["acting, running_statistics,\nreplay_buffers, gradients"]
        Networks["MLP, FeedForwardNetwork,\nPPONetworks, SACNetworks"]
    end

    subgraph "I/O (brax/io)"
        MJCF["mjcf.py"]
        JSON["json.py"]
        HTML["html.py"]
        ImageIO["image.py"]
        Torch["torch.py"]
    end

    System --> MJX
    System --> GEN
    System --> POS
    System --> SPR
    MJX --> PipelineEnv
    GEN --> PipelineEnv
    POS --> PipelineEnv
    SPR --> PipelineEnv
    PipelineEnv --> ConcreteEnvs
    ConcreteEnvs --> Wrappers
    Wrappers --> ExtWrappers
    Wrappers --> Agents
    Agents --> Infra
    Agents --> Networks
    MJCF --> System
    State --> JSON
    JSON --> HTML
    State --> ImageIO
```

Sources: [README.md:27-45](), [brax/__init__.py]()

---

## Physics Pipelines

Brax provides four interchangeable physics backends. All share the same `pipeline_init` / `pipeline_step` API, allowing environments to switch backends at construction time. See pages [2](#2) and [2.2](#2.2) for full detail.

| Backend | Module | Method | Notes |
|---|---|---|---|
| MuJoCo XLA | `brax/mjx` | Full MuJoCo reimplementation in JAX | Highest fidelity |
| Generalized | `brax/generalized` | Generalized coordinates, Featherstone-style | High fidelity, differentiable |
| Positional | `brax/positional` | Position-Based Dynamics | Fast and stable |
| Spring | `brax/spring` | Impulse-based | Fastest, lowest fidelity |

Sources: [README.md:27-45]()

---

## Environments

The environment system is built around the abstract `Env` class in `brax/envs/base.py`, with `PipelineEnv` as the concrete base for physics-backed environments. Bundled environments include `Ant`, `Humanoid`, `HalfCheetah`, `Walker2d`, `Hopper`, `Swimmer`, `Reacher`, `Pusher`, `InvertedPendulum`, `InvertedDoublePendulum`, `HumanoidStandup`, `Acrobot`, and `Fast`.

Environments are created via the `create()` factory or `get_environment()` registry lookup. A standard wrapper composition chain is applied: `EpisodeWrapper` → `VmapWrapper` → `AutoResetWrapper`.

External API wrappers (`GymWrapper`, `VectorGymWrapper`, `DmEnvWrapper`) adapt Brax environments for use with standard RL libraries.

See pages [3](#3) through [3.4](#3.4) for full documentation.

---

## Training Algorithms

The `brax/training` package provides six RL algorithms, all sharing common infrastructure for acting, normalization, checkpointing, and device parallelism.

**Supported algorithms:**

| Algorithm | Module | Type | Key Characteristic |
|---|---|---|---|
| PPO | `brax/training/agents/ppo` | On-policy, actor-critic | `jax.pmap` multi-device, GAE |
| SAC | `brax/training/agents/sac` | Off-policy, actor-critic | Replay buffer, multi-host pmap |
| ES | `brax/training/agents/es` | Evolution strategy | Population perturbation |
| ARS | `brax/training/agents/ars` | Augmented random search | Top-k direction selection |
| APG | `brax/training/agents/apg` | Analytic policy gradients | Differentiable simulation |
| BC | `brax/training/agents/bc` | Behavior cloning / DAgger | Imitation from teacher policy |

All `train()` functions return `(make_policy, params, metrics)`. The `training/learner.py` CLI dispatches to each agent via the `--learner` flag.

**Agent dependency diagram (code entity view):**

```mermaid
graph TD
    learner["training/learner.py\nmain()"]

    learner --> PPOtrain["ppo/train.py\ntrain()"]
    learner --> SACtrain["sac/train.py\ntrain()"]
    learner --> EStrain["es/train.py\ntrain()"]
    learner --> ARStrain["ars/train.py\ntrain()"]
    learner --> APGtrain["apg/train.py\ntrain()"]

    PPOtrain --> PPOnets["ppo/networks.py\nPPONetworks"]
    PPOtrain --> PPOloss["ppo/losses.py\ncompute_ppo_loss()"]
    SACtrain --> SACnets["sac/networks.py\nSACNetworks"]
    SACtrain --> SACbuf["training/replay_buffers.py\nUniformSamplingQueue"]

    subgraph "Shared Infrastructure"
        acting["training/acting.py\nactor_step()\ngenerate_unroll()\nEvaluator"]
        stats["training/acme/running_statistics.py\ninit_state() / update() / normalize()"]
        grads["training/gradients.py\nloss_and_pgrad()"]
        basenet["training/networks.py\nMLP\nmake_policy_network()\nmake_value_network()"]
        dist["training/distribution.py\nNormalTanhDistribution"]
        ckpt["training/checkpoint.py\nsave() / load()"]
    end

    PPOtrain --> acting
    SACtrain --> acting
    EStrain --> acting
    ARStrain --> acting
    APGtrain --> acting

    PPOtrain --> stats
    SACtrain --> stats
    EStrain --> stats

    PPOnets --> basenet
    SACnets --> basenet
    PPOnets --> dist
    SACnets --> dist
    PPOtrain --> grads
    SACtrain --> grads

    PPOtrain --> ckpt
    SACtrain --> ckpt
```

See pages [4](#4) through [4.7](#4.7) for full documentation.

Sources: [README.md:20-26]()

---

## I/O and Visualization

The `brax/io` package handles:

- **MJCF loading** — `mjcf.py` parses MuJoCo XML files into `System` objects via `mjcf.load()` and `mjcf.loads()`. (Deprecated; users are directed to MJX directly.)
- **JSON serialization** — `json.py` serializes `System` and `State` lists for use by the visualizer.
- **HTML rendering** — `html.py` embeds zlib/base64-compressed JSON into an HTML page backed by a CDN-versioned `viewer.js`.
- **Image rendering** — `image.py` renders frames to PNG or GIF using the MuJoCo renderer and PIL.
- **PyTorch bridge** — `torch.py` provides zero-copy JAX ↔ PyTorch tensor conversion via DLPack.

See pages [5](#5) and [6](#6) for full documentation.

Sources: [brax/io/html.py:29-76]()

---

## Hardware Scalability

Brax achieves hardware scalability through two JAX mechanisms:

- **`jax.vmap`** — vectorizes environment steps across a batch of independent simulations on a single device. Applied by `VmapWrapper`.
- **`jax.pmap`** — distributes training across multiple devices (GPUs/TPUs). Used by PPO, SAC, APG, and the `pmap` training utilities in `brax/training/pmap.py`.

Training agents such as PPO use nested `jax.lax.scan` / `jax.pmap` loops to amortize JIT compilation overhead across many rollout steps. This design enables training runs that complete in seconds to minutes on modern accelerators.

Sources: [README.md:10-18]()

---

## Dependencies

Core runtime dependencies (from [pyproject.toml:32-54]()):

| Dependency | Role |
|---|---|
| `jax`, `jaxlib` | Array computation, XLA compilation |
| `flax` | Neural network parameter containers |
| `optax` | Gradient-based optimizers |
| `orbax-checkpoint` | Checkpoint save/load (≥ 0.11.22) |
| `mujoco`, `mujoco-mjx` | MuJoCo physics and MJX backend |
| `numpy`, `scipy` | Numerical utilities |
| `Pillow` | Image rendering output |
| `trimesh` | Mesh geometry processing |
| `etils` | Path abstraction (`epath`) |
| `flask`, `flask_cors` | Optional local HTTP visualizer server |
| `tensorboardX` | Training metrics logging |

---

## Citing Brax

```
@software{brax2021github,
  author = {C. Daniel Freeman and Erik Frey and Anton Raichuk and Sertan Girgin
            and Igor Mordatch and Olivier Bachem},
  title  = {Brax - A Differentiable Physics Engine for Large Scale Rigid Body Simulation},
  url    = {http://github.com/google/brax},
  version = {0.14.1},
  year   = {2021},
}
```

Sources: [README.md:98-109]()

---

# Page: Core Physics System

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

# Page: System, State, and Motion

# System, State, and Motion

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



This page documents the fundamental data types defined in `brax/base.py`, the math utilities in `brax/math.py`, and the kinematic functions in `brax/kinematics.py`. These types form the shared vocabulary across all physics backends, environments, and training agents.

For how a `System` is constructed from a MuJoCo XML file, see [2.3](#2.3). For how physics backends consume `System` and produce `State` at each step, see [2.2](#2.2).

---

## Overview

The Brax data model separates two concerns:

- **Static configuration** — the `System` object, which describes the physical model (links, joints, actuators, geometry). It does not change during simulation.
- **Dynamic state** — the `State` object, which holds position, velocity, and contact information at a single simulation timestep. It is produced and consumed by every physics pipeline step.

All data types in `brax/base.py` extend a common `Base` class that makes them compatible with JAX's functional transforms (`jit`, `vmap`, `grad`).

```mermaid
graph TD
    B["Base (brax.base.Base)"]
    B --> T["Transform"]
    B --> M["Motion"]
    B --> F["Force"]
    B --> I["Inertia"]
    B --> L["Link"]
    B --> D["DoF"]
    B --> A["Actuator"]
    B --> St["State"]
    S["System (mjx.Model)"]
    S --> L
    S --> D
    S --> A
    St --> T
    St --> M
```

Sources: [brax/base.py:37-614]()

---

## The `Base` Class

[brax/base.py:37-113]()

Every type in `brax/base.py` is a `flax.struct.dataclass` that inherits from `Base`. `Base` provides:

| Method | Description |
|--------|-------------|
| `__add__`, `__sub__`, `__mul__`, `__neg__`, `__truediv__` | Element-wise arithmetic via `jax.tree_util.tree_map` |
| `reshape(shape)` | Reshapes all leaves |
| `select(o, cond)` | Conditional select between two instances |
| `slice(beg, end)` | Index-slice all leaves |
| `take(i, axis)` | `jp.take` across all leaves |
| `concatenate(*others, axis)` | Concatenates along `axis` |
| `index_set(idx, o)` | `.at[idx].set(...)` on all leaves |
| `index_sum(idx, o)` | `.at[idx].add(...)` on all leaves |
| `vmap(in_axes, out_axes)` | Returns a proxy that vmaps subsequent method calls |
| `tree_replace(params)` | Returns a new instance with specific nested fields replaced by dot-path key |
| `.T` | Transposes all leaves |

Because all concrete types use `@struct.dataclass`, they are registered as JAX pytrees and can be passed through `jax.jit`, `jax.vmap`, and `jax.grad` without special handling.

The `tree_replace` method is particularly useful for domain randomization: for example, `sys.tree_replace({'link.inertia.mass': new_masses})` produces a new `System` with replaced link masses.

Sources: [brax/base.py:37-167]()

---

## Coordinate and Motion Types

### `Transform`

[brax/base.py:170-214]()

`Transform` represents a rigid-body pose: a position in 3D space and a unit quaternion orientation.

| Field | Shape | Description |
|-------|-------|-------------|
| `pos` | `(3,)` | Position vector |
| `rot` | `(4,)` | Unit quaternion `[w, x, y, z]` |

Key methods:

- `do(o)` — applies the transform to another object. Dispatches on type:
  - `Transform.do(Transform)` → composes two transforms
  - `Transform.do(Motion)` → moves a motion vector into the transform's frame
  - `Transform.do(Force)` → moves a force vector into the transform's frame
  - `Transform.do(Inertia)` → moves an inertia into the transform's frame
- `inv_do(o)` — applies the inverse transform
- `to_local(t)` — expresses `self` relative to frame `t`
- `Transform.create(pos=None, rot=None)` — factory; fills in identity values for missing fields
- `Transform.zero(shape=())` — creates a zero transform with given batch shape

The quaternion convention throughout Brax is `[w, x, y, z]`.

Sources: [brax/base.py:170-214](), [brax/base.py:558-594]()

### `Motion`

[brax/base.py:217-255]()

`Motion` is a spatial velocity vector (following Roy Featherstone's spatial vector algebra). It holds angular and linear components.

| Field | Shape | Description |
|-------|-------|-------------|
| `ang` | `(3,)` | Angular velocity |
| `vel` | `(3,)` | Linear velocity |

Key methods:

- `cross(other)` — spatial cross product; dispatches on `Motion` or `Force`
- `dot(m)` — inner product with a `Motion` or `Force`
- `matrix()` — concatenates `[ang, vel]` into a `(6,)` vector
- `Motion.create(ang=None, vel=None)` — factory
- `Motion.zero(shape=())` — zero motion with batch shape

In `State`, the field `xd` is a batched `Motion` of shape `(num_links,)` giving each link's world-frame velocity.

Sources: [brax/base.py:217-255]()

### `Force`

[brax/base.py:258-279]()

`Force` is the dual of `Motion`: a spatial force (torque + linear force).

| Field | Shape | Description |
|-------|-------|-------------|
| `ang` | `(3,)` | Torque |
| `vel` | `(3,)` | Linear force |

Sources: [brax/base.py:258-279]()

### `Inertia`

[brax/base.py:282-302]()

`Inertia` packages the mass properties of a rigid body.

| Field | Shape | Description |
|-------|-------|-------------|
| `transform` | `Transform` | COM position and orientation relative to link frame |
| `i` | `(3, 3)` | Inertia matrix |
| `mass` | `()` | Scalar mass |

The `mul(m: Motion) -> Force` method computes the wrench produced by inertia acting on a spatial velocity.

Sources: [brax/base.py:282-302]()

---

## Articulated Body Types

The following diagram shows how the articulated-body types relate to each other and to the top-level `System`.

**Type relationship diagram for `System` components**

```mermaid
graph LR
    SYS["System"]
    LNK["Link (num_links)"]
    DOF["DoF (qd_size)"]
    ACT["Actuator (nu)"]
    INER["Inertia"]
    TR1["Transform (link frame)"]
    TR2["Transform (joint frame)"]
    MTN["Motion"]

    SYS --> LNK
    SYS --> DOF
    SYS --> ACT
    LNK --> TR1
    LNK --> TR2
    LNK --> INER
    INER --> TR1
    DOF --> MTN
```

Sources: [brax/base.py:305-393](), [brax/base.py:415-541]()

### `Link`

[brax/base.py:305-333]()

`Link` represents one rigid segment of an articulated body (a "body" in MuJoCo terminology).

| Field | Shape | Description |
|-------|-------|-------------|
| `transform` | `Transform` | Link frame relative to parent frame |
| `joint` | `Transform` | Joint frame relative to link frame |
| `inertia` | `Inertia` | Mass properties |
| `invweight` | `(num_link,)` | Mean inverse inertia at `init_q` |
| `constraint_stiffness` | `(num_link,)` | Spring stiffness for joint constraint (spring pipeline) |
| `constraint_vel_damping` | `(num_link,)` | Linear damping for constraint spring (spring pipeline) |
| `constraint_limit_stiffness` | `(num_link,)` | Stiffness for angle limits (spring pipeline) |
| `constraint_ang_damping` | `(num_link,)` | Angular damping for constraint spring (spring + positional) |

Sources: [brax/base.py:305-333]()

### `DoF`

[brax/base.py:335-357]()

`DoF` describes a single degree of freedom (or a stacked group of DOFs) in the system. The total number of `DoF` entries equals `qd_size`.

| Field | Shape | Description |
|-------|-------|-------------|
| `motion` | `Motion` | Spatial direction of this DOF (angular axis for revolute, linear axis for prismatic) |
| `armature` | scalar | Rotor inertia |
| `stiffness` | scalar | Restorative force to zero position |
| `damping` | scalar | Restorative force to zero velocity |
| `limit` | `Tuple[Array, Array]` | Min and max joint limits |
| `invweight` | scalar | Diagonal inverse inertia at `init_q` (generalized pipeline) |
| `solver_params` | `(7,)` | Limit constraint solver parameters |

The `motion` field encodes the DOF axis: for a revolute joint, `motion.ang` is the rotation axis and `motion.vel` is zeros; for a prismatic joint, the opposite holds.

Sources: [brax/base.py:335-357]()

### `Actuator`

[brax/base.py:371-393]()

`Actuator` maps control inputs to joint forces.

| Field | Shape | Description |
|-------|-------|-------------|
| `q_id` | `(nu,)` | q-vector index for each actuator |
| `qd_id` | `(nu,)` | qd-vector index for each actuator |
| `ctrl_range` | `(nu, 2)` | Control input clipping range |
| `force_range` | `(nu, 2)` | Output force clipping range |
| `gain` | `(nu,)` | Scales the control input |
| `gear` | `(nu,)` | Scales the force output |
| `bias_q` | `(nu,)` | Position-dependent bias (e.g. position actuators) |
| `bias_qd` | `(nu,)` | Velocity-dependent bias (e.g. velocity actuators) |

Sources: [brax/base.py:371-393]()

### `Contact`

[brax/base.py:359-368]()

`Contact` extends `mjx.Contact` and records a detected collision between two geometry objects.

| Field | Description |
|-------|-------------|
| `link_idx` | Tuple of two link indices involved in the contact (`-1` for world) |
| `elasticity` | Restitution coefficient for bounce |

Sources: [brax/base.py:359-368]()

---

## `State` — Dynamic Simulation State

[brax/base.py:396-412]()

`State` holds the complete dynamic state of a simulated system at one timestep. It is produced by every pipeline's `init` and `step` functions.

| Field | Shape | Description |
|-------|-------|-------------|
| `q` | `(q_size,)` | Joint position vector |
| `qd` | `(qd_size,)` | Joint velocity vector |
| `x` | `Transform (num_links,)` | Link positions and orientations in world frame |
| `xd` | `Motion (num_links,)` | Link velocities in world frame |
| `contact` | `Contact` or `None` | Contact data from the most recent step |

`q` and `qd` use different widths per joint type:

| Link type | `q_width` | `qd_width` | Description |
|-----------|-----------|------------|-------------|
| `'f'` | 7 | 6 | Free joint (position 3 + quaternion 4; vel 3 + ang 3) |
| `'1'` | 1 | 1 | Revolute or prismatic (hinge, slide) |
| `'2'` | 2 | 2 | Universal (2 DOF) |
| `'3'` | 3 | 3 | Spherical (ball joint) |

These widths are defined as `Q_WIDTHS` and `QD_WIDTHS` dictionaries in `brax/base.py`.

> **Note**: `brax.base.State` is the physics state. `brax.envs.base.State` is a separate type used by the environment layer that *wraps* this physics state in a `pipeline_state` field alongside `obs`, `reward`, `done`, and `metrics`. See [3.1](#3.1).

Sources: [brax/base.py:33-34](), [brax/base.py:396-412]()

---

## `System` — Static Model Configuration

[brax/base.py:415-541]()

`System` extends `mjx.Model` and holds all static properties of a physical model. It is created once (typically via `brax.io.mjcf.load`) and does not change during simulation.

**Non-differentiable / non-pytree fields** (marked `pytree_node=False`):

| Field | Type | Description |
|-------|------|-------------|
| `link_names` | `List[str]` | Names of each link |
| `link_types` | `str` | Joint type string, one char per link (`'f'`, `'1'`, `'2'`, `'3'`) |
| `link_parents` | `Tuple[int, ...]` | Parent link index per link; `-1` for root |
| `enable_fluid` | `bool` | Whether fluid forces are active |
| `matrix_inv_iterations` | `int` | Newton-Schulz iterations for matrix inverse (generalized) |
| `solver_iterations` | `int` | Constraint solver iteration limit |
| `solver_maxls` | `int` | Max line searches for constraint solver |
| `mj_model` | `mujoco.MjModel` | Original MuJoCo model (used for rendering) |

**Differentiable pytree fields** (a selection):

| Field | Description |
|-------|-------------|
| `gravity` | `(3,)` gravitational acceleration |
| `viscosity` | Medium viscosity |
| `density` | Medium density |
| `link` | `Link` for all bodies |
| `dof` | `DoF` for all DOFs |
| `actuator` | `Actuator` for all actuators |
| `init_q` | `(q_size,)` default initial joint positions |
| `elasticity` | Per-geom restitution coefficient |
| `vel_damping`, `ang_damping` | Linear and angular velocity damping |
| `baumgarte_erp` | Error reduction parameter for constraint stabilization |
| `spring_mass_scale`, `spring_inertia_scale` | Mass/inertia scaling for spring pipeline |
| `joint_scale_ang`, `joint_scale_pos` | PBD joint update scales |
| `collide_scale` | Fraction of PBD collision update to apply |

Because `System` inherits from `mjx.Model`, it also exposes all standard MuJoCo model fields like `opt`, `nq`, `nv`, `nu`, `ngeom`, `geom_type`, `geom_pos`, etc.

**`System` utility methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `num_links()` | `int` | Number of links |
| `q_size()` | `int` | Total `q` vector dimension (= `nq`) |
| `qd_size()` | `int` | Total `qd` vector dimension (= `nv`) |
| `act_size()` | `int` | Number of actuators (= `nu`) |
| `dof_link(depth)` | `jax.Array` | Link index for each DOF |
| `dof_ranges()` | `List[List[int]]` | DOF index ranges per link |
| `q_idx(link_type)` | `jax.Array` | `q` indices for a given link type character |
| `qd_idx(link_type)` | `jax.Array` | `qd` indices for a given link type character |

Sources: [brax/base.py:415-541]()

---

## Data Flow: From `System` + Action to Next `State`

The following diagram shows how a single physics step uses these types together, using the MJX pipeline as an example.

**Single physics step data flow**

```mermaid
graph LR
    SYS["sys: System"]
    ST0["state: brax.base.State\n(q, qd, x, xd, contact)"]
    ACT["act: jax.Array\n(nu,)"]
    STEP["mjx.pipeline.step()"]
    MJX["mjx.step()"]
    TR["Transform\n(xpos, xquat)"]
    MOT["Motion\n(cvel)"]
    ST1["next state: brax.base.State\n(q, qd, x, xd, contact)"]

    SYS --> STEP
    ST0 --> STEP
    ACT --> STEP
    STEP --> MJX
    MJX --> TR
    MJX --> MOT
    TR --> ST1
    MOT --> ST1
```

Sources: [brax/mjx/pipeline.py:84-116]()

---

## Math Utilities — `brax/math.py`

[brax/math.py:1-417]()

`brax/math.py` provides low-level quaternion and vector math used throughout the physics system. Most functions come in two flavors: a JAX version operating on `jax.Array` and a NumPy version (suffix `_np`) for use at model-load time.

### Quaternion Convention

All quaternions use the `[w, x, y, z]` convention.

### Key Functions

| Function | Signature | Description |
|----------|-----------|-------------|
| `rotate` | `(vec: (3,), quat: (4,)) → (3,)` | Rotates a vector by a unit quaternion |
| `inv_rotate` | `(vec, quat) → (3,)` | Rotates by the inverse quaternion |
| `rotate_np` | NumPy version of `rotate` | Used at model load time |
| `quat_mul` | `(u: (4,), v: (4,)) → (4,)` | Quaternion multiplication |
| `quat_mul_np` | NumPy version of `quat_mul` | Used at model load time |
| `quat_inv` | `(q: (4,)) → (4,)` | Quaternion conjugate (= inverse for unit quaternions) |
| `quat_rot_axis` | `(axis: (3,), angle: ()) → (4,)` | Quaternion from axis-angle |
| `quat_to_3x3` | `(q: (4,)) → (3,3)` | Quaternion to rotation matrix |
| `quat_mul_ang` | `(q, ang) → (3,)` | Quaternion times angular velocity |
| `ang_to_quat` | `(ang: (3,)) → (4,)` | Angular velocity to `[0, x, y, z]` quaternion |
| `euler_to_quat` | `(v: (3,)) → (4,)` | Euler angles (degrees) to quaternion (x-y'-z'') |
| `quat_to_euler` | `(q: (4,)) → (3,)` | Quaternion to Euler angles (radians, x-y'-z'') |
| `normalize` | `(x, axis) → (x_norm, norm)` | Safe normalize (avoids divide-by-zero grad) |
| `safe_norm` | `(x, axis) → norm` | L2 norm safe for zero-gradient |
| `safe_arccos` | `(x) → angle` | `arccos` with gradient clipping at ±1 |
| `safe_arcsin` | `(x) → angle` | `arcsin` with gradient clipping at ±1 |
| `signed_angle` | `(axis, ref_p, ref_c) → float` | Signed angle between two vectors along an axis |
| `from_to` | `(v1, v2) → (4,)` | Quaternion rotating unit vector `v1` to `v2` |
| `orthogonals` | `(a: (3,)) → ((3,), (3,))` | Two orthogonal vectors to `a` |
| `inv_3x3` | `(m: (3,3)) → (3,3)` | Closed-form 3×3 matrix inverse |
| `inv_approximate` | `(a, a_inv, num_iter)` | Newton-Schulz iterative matrix inverse |
| `relative_quat` | `(q1, q2) → (4,)` | `q2 * inv(q1)` |
| `vec_quat_mul` | `(u: (3,), v: (4,)) → (4,)` | Multiply a pure-vector quaternion `[0,u]` by `v` |
| `solve_pgs` | `(a, b, num_iters) → x` | Projected Gauss-Seidel MLCP solver |

Sources: [brax/math.py:25-417]()

---

## Kinematics — `brax/kinematics.py`

[brax/kinematics.py:1-380]()

`brax/kinematics.py` provides forward and inverse kinematics for Brax's articulated-body representation. These functions convert between joint space (`q`, `qd`) and world-frame Cartesian space (`x: Transform`, `xd: Motion`).

### `forward(sys, q, qd) → (Transform, Motion)`

[brax/kinematics.py:31-108]()

Converts a joint position vector `q` and velocity vector `qd` into world-frame link transforms and motions.

**Algorithm:**

1. For each link type, compute the local joint transform `j` and joint velocity `jd` from `q` and `qd` using `jcalc`.
2. Apply the link's `transform` and `joint` offset fields.
3. Walk the kinematic tree from root to leaves, composing parent and child transforms to produce `x` (world-frame `Transform`) and `xd` (world-frame `Motion`).
4. Renormalize quaternions.

This function is called by all physics backends to produce `State.x` and `State.xd`.

### `world_to_joint(sys, x, xd) → (j, jd, a_p, a_c)`

[brax/kinematics.py:111-133]()

Transforms world-frame link poses and velocities into joint-frame quantities. Returns:

- `j` — local joint transform
- `jd` — local joint velocity in joint frame
- `a_p` — parent anchor transform in world frame
- `a_c` — child anchor transform in world frame

Used by inverse kinematics and constraint solvers.

### `inverse(sys, j, jd) → (q, qd)`

[brax/kinematics.py:332-379]()

Converts joint-frame transforms and motions back into the joint position and velocity vectors `q` and `qd`. This is the inverse of `forward`. Handles free, revolute, prismatic, universal, and spherical joints.

### `link_to_joint_frame(motion) → (Motion, parity)`

[brax/kinematics.py:136-262]()

Computes a 3-DOF orthogonal frame for a given joint's motion axes. Returns the frame as a `Motion` and its handedness (`parity`). Handles 1-DOF, 2-DOF, and 3-DOF configurations, as well as mixed rotational/prismatic joints.

### `axis_angle_ang(j, joint_motion, parity) → (axis, angle, aux_axes)`

[brax/kinematics.py:265-309]()

Returns intrinsic Euler angles (x-y'-z'' convention) between parent and child link frames, using the line-of-nodes construction. Used for computing joint position and velocity from maximal coordinates.

**Kinematics data flow diagram**

```mermaid
graph TD
    Q["q: jax.Array\n(q_size)"]
    QD["qd: jax.Array\n(qd_size)"]
    SYS["sys: System\n(link_types, link.transform,\nlink.joint, dof.motion)"]
    FWD["kinematics.forward()"]
    X["x: Transform\n(num_links,)\nworld-frame poses"]
    XD["xd: Motion\n(num_links,)\nworld-frame velocities"]
    W2J["kinematics.world_to_joint()"]
    J["j: Transform\njoint-frame poses"]
    JD["jd: Motion\njoint-frame velocities"]
    INV["kinematics.inverse()"]
    Q2["q: jax.Array"]
    QD2["qd: jax.Array"]

    Q --> FWD
    QD --> FWD
    SYS --> FWD
    FWD --> X
    FWD --> XD
    X --> W2J
    XD --> W2J
    SYS --> W2J
    W2J --> J
    W2J --> JD
    J --> INV
    JD --> INV
    SYS --> INV
    INV --> Q2
    INV --> QD2
```

Sources: [brax/kinematics.py:31-379]()

---

## Spatial Transform Dispatch

`Transform.do()` and `Transform.inv_do()` use Python's `functools.singledispatch` to apply the correct transformation depending on the operand type. The registered dispatches are:

[brax/base.py:546-594]()

| Call | Result type | Operation |
|------|-------------|-----------|
| `t1.do(t2: Transform)` | `Transform` | Compose: `pos = t1.pos + rotate(t2.pos, t1.rot)`, `rot = quat_mul(t1.rot, t2.rot)` |
| `t.do(m: Motion)` | `Motion` | Move motion from world frame to local frame of `t` |
| `t.inv_do(m: Motion)` | `Motion` | Move motion from local frame of `t` to world frame |
| `t.do(f: Force)` | `Force` | Move force from local frame to world frame |
| `t.do(it: Inertia)` | `Inertia` | Transform an inertia tensor to a new frame |

The `Motion.cross()` method similarly dispatches on `Motion` (spatial cross of two motions) and `Force` (cross product for momentum).

Sources: [brax/base.py:546-614]()

---

## Summary: Type Reference Card

```mermaid
graph LR
    subgraph "brax/base.py — Static Config"
        SYS["System\n.link, .dof, .actuator\n.init_q, .gravity\n.link_types, .link_parents"]
        LNK["Link\n.transform, .joint\n.inertia, .invweight"]
        DOF["DoF\n.motion, .damping\n.stiffness, .limit"]
        ACT["Actuator\n.q_id, .qd_id\n.gain, .gear"]
    end

    subgraph "brax/base.py — Dynamic State"
        ST["State\n.q, .qd\n.x (Transform)\n.xd (Motion)\n.contact"]
    end

    subgraph "brax/base.py — Primitives"
        TR["Transform\n.pos (3,)\n.rot (4,)"]
        MOT["Motion\n.ang (3,)\n.vel (3,)"]
        FRC["Force\n.ang (3,)\n.vel (3,)"]
        INR["Inertia\n.transform, .i, .mass"]
    end

    SYS --> LNK
    SYS --> DOF
    SYS --> ACT
    LNK --> TR
    LNK --> INR
    DOF --> MOT
    ST --> TR
    ST --> MOT
```

Sources: [brax/base.py:170-412](), [brax/base.py:415-541]()

---

# Page: Physics Pipelines

# Physics Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/envs/base.py](brax/envs/base.py)
- [brax/io/html.py](brax/io/html.py)
- [brax/mjx/perf_test.py](brax/mjx/perf_test.py)
- [brax/mjx/pipeline.py](brax/mjx/pipeline.py)
- [brax/mjx/pipeline_test.py](brax/mjx/pipeline_test.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)

</details>



This page describes the four physics simulation backends that Brax provides, their shared API contract, their internal architecture, and how environments select and delegate to them at construction time. For documentation on the data types (`System`, `State`, `Transform`, `Motion`) that are passed into and returned from these pipelines, see [System, State, and Motion](#2.1). For documentation on how environments wrap pipelines for RL training, see [Environment Base Classes](#3.1).

---

## Overview

Brax exposes four distinct physics backends, each implementing the same two-function API: `init` and `step`. Because the interface is identical across all four backends, environments and training code can swap backends by changing a single string argument with no other code changes.

| Backend string | Module | Simulation method | Relative fidelity | Relative speed |
|---|---|---|---|---|
| `"mjx"` | `brax/mjx/pipeline.py` | MuJoCo XLA reimplementation | Highest | Moderate |
| `"generalized"` | `brax/generalized/pipeline.py` | Generalized coordinates, Featherstone-style | High | Moderate |
| `"positional"` | `brax/positional/pipeline.py` | Position-Based Dynamics (PBD) | Medium | Fast |
| `"spring"` | `brax/spring/pipeline.py` | Impulse-based spring constraints | Low | Fastest |

> **Deprecation notice:** As of Brax 0.13.0, only `brax/training` is actively maintained. Users requiring physics simulation are directed to [MuJoCo MJX](https://github.com/google-deepmind/mujoco) (`pip install mujoco_mjx`) or MuJoCo Warp directly, rather than using Brax as a wrapper. The four in-repo pipelines remain functional but are no longer the primary development focus.

Sources: [README.md:27-45](), [brax/envs/base.py:103-114]()

---

## Shared Pipeline API

Every pipeline module exposes exactly two public functions with a consistent signature:

### `init`

```
init(sys, q, qd, act=None, ctrl=None, debug=False) -> State
```

Initializes a physics state from joint positions `q` and velocities `qd`.

| Parameter | Type | Description |
|---|---|---|
| `sys` | `brax.base.System` | Static model config (kinematic tree, geometry, actuators) |
| `q` | `jax.Array` shape `(q_size,)` | Initial joint angle / position vector |
| `qd` | `jax.Array` shape `(qd_size,)` | Initial joint velocity vector |
| `act` | `jax.Array`, optional | Actuator activations (stateful actuators only) |
| `ctrl` | `jax.Array`, optional | Initial actuator control values |
| `debug` | `bool` | Whether to emit debug info (ignored by MJX) |

Returns a `State` object containing `q`, `qd`, `x` (link world-frame transforms), `xd` (link world-frame velocities), and contact information.

### `step`

```
step(sys, state, act, debug=False) -> State
```

Advances physics by one timestep.

| Parameter | Type | Description |
|---|---|---|
| `sys` | `brax.base.System` | Static model config |
| `state` | pipeline `State` | Current physics state |
| `act` | `jax.Array` shape `(act_size,)` | Actuator input vector |
| `debug` | `bool` | Whether to emit debug info (ignored by MJX) |

Returns an updated `State`.

Sources: [brax/mjx/pipeline.py:39-116](), [brax/envs/base.py:118-137]()

---

## Pipeline Internals

### Pipeline architecture overview

**Diagram: Pipeline Module Structure**

```mermaid
graph TD
    API["Shared API\ninit / step"]

    subgraph mjx_mod["brax/mjx/"]
        MJX_P["pipeline.py\ninit, step"]
        MJX_B["base.py\nState (extends MJXData)"]
    end

    subgraph gen_mod["brax/generalized/"]
        GEN_P["pipeline.py\ninit, step"]
        GEN_B["base.py\nState"]
        GEN_D["dynamics.py"]
        GEN_K["kinematics.py"]
    end

    subgraph pos_mod["brax/positional/"]
        POS_P["pipeline.py\ninit, step"]
        POS_B["base.py\nState"]
        POS_D["joints.py, collisions.py"]
    end

    subgraph spr_mod["brax/spring/"]
        SPR_P["pipeline.py\ninit, step"]
        SPR_B["base.py\nState"]
        SPR_D["joints.py, collisions.py"]
    end

    API --> MJX_P
    API --> GEN_P
    API --> POS_P
    API --> SPR_P

    MJX_P --> MJX_B
    GEN_P --> GEN_B
    GEN_P --> GEN_D
    GEN_P --> GEN_K
    POS_P --> POS_B
    POS_P --> POS_D
    SPR_P --> SPR_B
    SPR_P --> SPR_D
```

Sources: [brax/mjx/pipeline.py:1-117](), [brax/envs/base.py:22-26]()

---

### MJX Pipeline (`brax/mjx/pipeline.py`)

The MJX pipeline delegates directly to `mujoco.mjx`, the official JAX reimplementation of MuJoCo.

- **`init`**: Calls `mjx.make_data(sys)`, sets `qpos`/`qvel`, calls `mjx.forward(sys, data)` to compute forward kinematics. Extracts Brax-compatible `x` (world-frame transforms) and `xd` (world-frame velocities) from `data.xpos`, `data.xquat`, and `data.cvel`. Reformats `MJXContact` into `brax.base.Contact` via the internal `_reformat_contact` helper [brax/mjx/pipeline.py:27-36]().
- **`step`**: Sets `ctrl=act` on the current state, calls `mjx.step(sys, data)`, then re-extracts `q`, `qd`, `x`, `xd`, and contact information [brax/mjx/pipeline.py:84-116]().

The `State` class for MJX is defined in `brax/mjx/base.py` and extends the MJX data structure, carrying the full MuJoCo internal state alongside Brax-standard `q`, `qd`, `x`, `xd` fields.

The MJX pipeline is the highest-fidelity option and is validated against native MuJoCo output to within four decimal places for positions and three for velocities [brax/mjx/pipeline_test.py:47-49]().

Sources: [brax/mjx/pipeline.py:39-116]()

---

### Generalized Pipeline (`brax/generalized/pipeline.py`)

Implements forward dynamics in **generalized coordinates** using dynamics algorithms similar to MuJoCo and the [Tiny Differentiable Simulator](https://github.com/erwincoumans/tiny-differentiable-simulator). The formulation supports fully articulated rigid body chains and uses a Featherstone-style recursive Newton-Euler algorithm. This pipeline is suitable when physical accuracy matters and MJX is unavailable.

Sources: [README.md:33-36]()

---

### Positional Pipeline (`brax/positional/pipeline.py`)

Implements **Position-Based Dynamics (PBD)**, which resolves joint and collision constraints by directly correcting positions rather than forces. PBD is numerically stable and fast, making it a good choice when speed is preferred over physical accuracy. Joint and collision resolution modules are in `brax/positional/joints.py` and `brax/positional/collisions.py`.

Sources: [README.md:37-40]()

---

### Spring Pipeline (`brax/spring/pipeline.py`)

Uses **impulse-based spring constraints**, common in game physics engines. This is the fastest and least accurate backend. It is suitable for rapid prototyping or experiments where simulation fidelity is less critical than training throughput.

Sources: [README.md:40-42]()

---

## Backend Selection in `PipelineEnv`

`PipelineEnv` (in `brax/envs/base.py`) accepts a `backend` string at construction time and stores the corresponding pipeline module in the `_pipeline` attribute. All subsequent physics calls go through this module.

**Diagram: Backend Selection Flow in `PipelineEnv.__init__`**

```mermaid
flowchart TD
    CTOR["PipelineEnv.__init__\nbackend: str"]
    DICT["pipeline dict\ngeneralized -> g_pipeline\nspring -> s_pipeline\npositional -> p_pipeline\nmjx -> m_pipeline"]
    STORE["self._pipeline = pipeline[backend]"]
    INIT_CALL["pipeline_init\ncalls self._pipeline.init(sys, q, qd, act, ctrl, debug)"]
    STEP_CALL["pipeline_step\ncalls self._pipeline.step(sys, state, action, debug)\nvia jax.lax.scan for n_frames iterations"]

    CTOR --> DICT
    DICT --> STORE
    STORE --> INIT_CALL
    STORE --> STEP_CALL
```

The relevant code section [brax/envs/base.py:86-137]() shows:

- The `backend` argument to `PipelineEnv.__init__` is validated against the four known keys.
- `self._pipeline` is set to the matching module object.
- `pipeline_init` delegates to `self._pipeline.init(...)`.
- `pipeline_step` calls `self._pipeline.step(...)` inside a `jax.lax.scan` over `n_frames` substeps, so the environment timestep `dt` equals `sys.opt.timestep * n_frames`.
- Both `_backend` and `_pipeline` are listed in `__pytree_ignore__` so they are excluded from JAX tracing as leaves.

The `backend` property on `PipelineEnv` returns the backend string, which is also surfaced through the `Wrapper` chain via `self.unwrapped.backend` [brax/envs/base.py:158-159](), [brax/envs/base.py:197-198]().

Sources: [brax/envs/base.py:78-170]()

---

## Tradeoff Summary

**Diagram: Fidelity vs. Speed Tradeoff**

```mermaid
graph LR
    subgraph "Higher Fidelity"
        MJX["mjx\nmujoco.mjx delegate"]
        GEN["generalized\ngeneralized coordinates"]
    end
    subgraph "Higher Speed"
        POS["positional\nPosition-Based Dynamics"]
        SPR["spring\nimpulse-based"]
    end
    MJX -->|"less accurate"| GEN
    GEN -->|"less accurate"| POS
    POS -->|"less accurate"| SPR
```

| Property | `mjx` | `generalized` | `positional` | `spring` |
|---|---|---|---|---|
| Underlying method | MuJoCo XLA | Featherstone / generalized coords | Position-Based Dynamics | Impulse-based springs |
| MuJoCo compatibility | Highest (official reimplementation) | High | Medium | Low |
| Differentiable | Yes (via JAX) | Yes | Yes | Yes |
| Recommended use | Maximum fidelity / sim-to-real | Accurate articulated bodies | Stable fast training | Rapid prototyping |
| State type | `brax.mjx.base.State` | `brax.generalized.base.State` | `brax.positional.base.State` | `brax.spring.base.State` |
| Module | `brax/mjx/pipeline.py` | `brax/generalized/pipeline.py` | `brax/positional/pipeline.py` | `brax/spring/pipeline.py` |

All four backends are fully JIT-compilable with `jax.jit` and vectorizable with `jax.vmap`, enabling massively parallel simulation across TPU/GPU devices.

Sources: [README.md:27-45](), [brax/envs/base.py:103-114]()

---

# Page: MJCF Loading and System Creation

# MJCF Loading and System Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/base.py](brax/base.py)
- [brax/io/json.py](brax/io/json.py)
- [brax/io/mjcf.py](brax/io/mjcf.py)
- [brax/kinematics.py](brax/kinematics.py)
- [brax/kinematics_test.py](brax/kinematics_test.py)
- [brax/math.py](brax/math.py)
- [brax/positional/collisions.py](brax/positional/collisions.py)

</details>



This page covers how MuJoCo XML (MJCF) model files are parsed and converted into Brax `System` objects. All relevant logic lives in [brax/io/mjcf.py](). The `System` data structure itself is documented in [2.1](#2.1); the physics backends that consume `System` objects are documented in [2.2](#2.2).

> **Deprecation notice.** As of the current codebase, `load_model` emits a `UserWarning` directing users to [MJX](https://github.com/google-deepmind/mujoco/tree/main/mjx) for a maintained JAX-based physics engine and to [MuJoCo Playground](https://github.com/google-deepmind/mujoco_playground) for environments. The Brax pipelines and environments remain functional but are not actively maintained.

---

## Public API

Three functions form the primary public interface.

| Function | Input | Output | Defined at |
|---|---|---|---|
| `load(path)` | file path to `.xml` | `System` | [brax/io/mjcf.py:525-528]() |
| `loads(xml, asset_path)` | XML string + optional asset dir | `System` | [brax/io/mjcf.py:499-511]() |
| `load_model(mj)` | `mujoco.MjModel` | `System` | [brax/io/mjcf.py:317-489]() |
| `load_mjmodel(path)` | file path to `.xml` | `mujoco.MjModel` | [brax/io/mjcf.py:514-522]() |
| `fuse_bodies(xml)` | XML string | preprocessed XML string | [brax/io/mjcf.py:492-496]() |

`load` and `loads` are convenience wrappers around the lower-level `load_model`. `load_mjmodel` is exposed separately so callers can obtain the raw `mujoco.MjModel` before the Brax conversion step, which is useful for inspection or passing to MJX directly.

Sources: [brax/io/mjcf.py:499-529]()

---

## Loading Pipeline

The diagram below maps every public entry point to the internal call chain.

**Diagram: MJCF Loading Call Chain**

```mermaid
flowchart TD
    A["load(path)"] --> B["load_mjmodel(path)"]
    B --> B1["ElementTree.fromstring()"]
    B1 --> B2["_fuse_bodies(elem)"]
    B2 --> B3["_get_meshdir(elem)"]
    B3 --> B4["_find_assets(elem, path, meshdir)"]
    B4 --> B5["mujoco.MjModel.from_xml_string(xml, assets)"]
    B5 --> C["load_model(mj: MjModel)"]

    D["loads(xml, asset_path)"] --> D1["ElementTree.fromstring()"]
    D1 --> D2["_fuse_bodies(elem)"]
    D2 --> D3["_find_assets(elem, asset_path, meshdir)"]
    D3 --> D4["mujoco.MjModel.from_xml_string(xml, assets)"]
    D4 --> C

    E["load_model(mj: MjModel)"] --> C

    C --> F1["_get_custom(mj)"]
    C --> F2["validate_model(mj) (not called internally, caller responsibility)"]
    C --> F3["mjx.put_model(mj)"]
    C --> G["System(...)"]
    G --> H["jax.tree.map(jp.array, sys)"]
```

Sources: [brax/io/mjcf.py:499-529]()

---

## XML Preprocessing

Before passing the XML to MuJoCo, two preprocessing steps are applied.

### Body Fusion (`_fuse_bodies`)

[brax/io/mjcf.py:76-98]()

MuJoCo allows parent-child body pairs with no joint between them. Brax requires every body to correspond to a `Link`, and every `Link` must have a joint. `_fuse_bodies` merges such bodies upward: child elements (`body`, `geom`, `site`, `camera`) are re-parented into the grandparent body and their positions/quaternions are re-expressed in the grandparent frame using `_offset`.

`_offset` applies the coordinate transform:

```
new_pos, new_rot = parent_pos + rotate(child_pos, parent_quat),
                   quat_mul(parent_quat, child_quat)
```

`fromto` attributes (used on capsules and cylinders) are handled separately: both endpoints are transformed into the grandparent frame independently. [brax/io/mjcf.py:51-73]()

### Asset Discovery (`_find_assets`)

[brax/io/mjcf.py:107-132]()

When meshes, textures, or referenced sub-XMLs are needed, `_find_assets` recursively walks the element tree. It resolves file paths relative to the base path and the optional `meshdir` from the `<compiler>` tag. Sub-XMLs are themselves parsed and body-fused before being returned. The resulting `assets` dict maps filename strings to raw bytes and is passed to `mujoco.MjModel.from_xml_string`.

Sources: [brax/io/mjcf.py:40-132]()

---

## Model Validation (`validate_model`)

[brax/io/mjcf.py:236-314]()

`validate_model` must be called by the user before `load_model` if validation is desired — it is not called automatically inside the loading pipeline. It raises `NotImplementedError` or `RuntimeError` for any unsupported feature.

| Category | Constraint |
|---|---|
| Integration | Only `opt.integrator == 0` (Euler) |
| Friction cone | Only `opt.cone == 0` (pyramidal) |
| Fluid | `geom_fluid` must be all zeros; `opt.wind` must be zero |
| Solver | `opt.impratio` must be 1 |
| Actuators | `actuator_biastype` ∈ {0, 1}; `actuator_gaintype` = 0; `actuator_trntype` = joint only |
| Geom mixing | `geom_solmix` and `geom_priority` must be uniform across all geoms |
| Free joints | `stiffness` must be 0 for free joints |
| Ball joints | Joint ranges not supported; cannot be stacked |
| Joint stacking | All joints in a body must share the same position |
| Joint `ref` attribute | `qpos0` on non-free joints must be zero |
| Cylinders | Half-length > 0.001 with active collision mask is unsupported |

Sources: [brax/io/mjcf.py:236-314]()

---

## Custom MJCF Parameters (`_get_custom`)

[brax/io/mjcf.py:154-233]()

Brax-specific parameters are embedded in MuJoCo XML using the `<numeric>` and `<tuple>` custom elements. `_get_custom` reads these from `mj.name_numericadr` / `mj.numeric_data` / `mj.name_tupleadr` and merges them with the defaults shown below.

### Scalar parameters (global)

| Name | Default | Used by |
|---|---|---|
| `ang_damping` | 0.0 | spring, positional |
| `vel_damping` | 0.0 | spring, positional |
| `baumgarte_erp` | 0.1 | spring, positional |
| `spring_mass_scale` | 0.0 | spring, positional |
| `spring_inertia_scale` | 0.0 | spring, positional |
| `joint_scale_pos` | 0.5 | positional |
| `joint_scale_ang` | 0.2 | positional |
| `collide_scale` | 1.0 | positional |
| `matrix_inv_iterations` | 10 | generalized |
| `solver_maxls` | 20 | generalized |

### Per-entity parameters

| Name | Default | Scope | Used by |
|---|---|---|---|
| `elasticity` | 0.0 | per geom | spring, positional |
| `constraint_stiffness` | 2000.0 | per body | spring |
| `constraint_limit_stiffness` | 1000.0 | per body | spring |
| `constraint_ang_damping` | 0.0 | per body | spring, positional |
| `constraint_vel_damping` | 0.0 | per body | spring |

Scalar parameters broadcast to the required shape. Per-body parameters include a padding value for the world body (index 0), which is dropped when the `Link` array is sliced. Validation of `spring_mass_scale` and `spring_inertia_scale` (must be in [0, 1]) and `init_qpos` length is performed in `_check_custom`. [brax/io/mjcf.py:140-152]()

Sources: [brax/io/mjcf.py:140-233]()

---

## Mapping MuJoCo Fields to Brax Structures (`load_model`)

[brax/io/mjcf.py:317-489]()

`load_model` converts a `mujoco.MjModel` into a `System`. The mapping below covers every major sub-structure.

**Diagram: MuJoCo Fields → Brax System Fields**

```mermaid
flowchart LR
    subgraph MJ["mujoco.MjModel fields"]
        MJB["body_pos, body_quat\nbody_ipos, body_iquat\nbody_inertia, body_mass\nbody_invweight0"]
        MJJ["jnt_type, jnt_axis\njnt_range, jnt_stiffness\ndof_armature, dof_damping\ndof_invweight0\njnt_solref, jnt_solimp"]
        MJA["actuator_gainprm\nactuator_gear\nactuator_ctrlrange\nactuator_forcerange\nactuator_biasprm\nactuator_trntype\nactuator_trnid\njnt_qposadr, jnt_dofadr"]
        MJO["opt.gravity\nopt.viscosity\nopt.density\nopt.iterations\nqpos0\nnbody, nq, nv"]
        MJMX["mjx.put_model(mj)"]
    end

    subgraph BRAX["brax.base System"]
        LNK["Link\n  transform: Transform(body_pos, body_quat)\n  inertia: Inertia(body_ipos, body_iquat,\n           body_inertia, body_mass)\n  invweight: body_invweight0\n  joint: Transform(joint_position, identity)\n  constraint_*: from custom"]
        DOF["DoF\n  motion: Motion(ang_axes, vel_axes)\n  armature: dof_armature\n  stiffness: from jnt_stiffness\n  damping: dof_damping\n  limit: jnt_range\n  invweight: dof_invweight0\n  solver_params: jnt_solref+jnt_solimp"]
        ACT["Actuator\n  q_id, qd_id\n  gain, gear\n  ctrl_range, force_range\n  bias_q, bias_qd"]
        SYS["System scalars\n  gravity, viscosity, density\n  init_q (qpos0 or custom)\n  vel/ang_damping\n  baumgarte_erp\n  spring_mass/inertia_scale\n  joint_scale_*\n  collide_scale\n  solver_iterations\n  link_names, link_types\n  link_parents\n  mj_model (retained)"]
        MXF["mjx.Model fields\n  (merged via mjx_model.__dict__)"]
    end

    MJB --> LNK
    MJJ --> DOF
    MJA --> ACT
    MJO --> SYS
    MJMX --> MXF
```

Sources: [brax/io/mjcf.py:317-489]()

### Link creation

[brax/io/mjcf.py:322-346]()

All `nbody` bodies are initially constructed, then body 0 (the MuJoCo world body) is discarded with `jax.tree.map(lambda x: x[1:].copy(), link)`.

Joint positions per body are computed by grouping `(jnt_bodyid, jnt_pos)` pairs. Because Brax requires all joints on a body to share the same position (enforced by `validate_model`), only the first position in each group is used. For free-body links (`link_types == 'f'`), the link transform is zeroed out because MuJoCo stores free-joint q in the world frame directly.

### DoF creation

[brax/io/mjcf.py:349-393]()

Each MuJoCo joint type maps to a `Motion` as follows:

| `jnt_type` | MuJoCo type | `Motion.ang` shape | `Motion.vel` shape | DoF count |
|---|---|---|---|---|
| 0 | free | `(6, 3)` — lower 3×3 of `eye(6,3,-3)` | `(6, 3)` — upper `eye(6,3)` | 6 |
| 1 | ball | `eye(3)` | `zeros(3,3)` | 3 |
| 2 | slide (prismatic) | `zeros(1,3)` | `axis.reshape(1,3)` | 1 |
| 3 | hinge (revolute) | `axis.reshape(1,3)` | `zeros(1,3)` | 1 |

`solver_params` is formed by concatenating `jnt_solref` (2 columns) and `jnt_solimp` (5 columns) per joint, then indexing by `dof_jntid` to expand to per-DoF rows. `limit` is `None` if no joints are limited.

### Actuator creation

[brax/io/mjcf.py:395-420]()

Only actuators with `actuator_trntype == mjTRN_JOINT` are included (`act_mask`). `q_id` and `qd_id` are the position and velocity array indices for the actuated joint derived from `jnt_qposadr` and `jnt_dofadr`. `bias_q` and `bias_qd` are zeroed when `actuator_biastype == 0` (no bias).

### `link_types` string encoding

[brax/io/mjcf.py:424-446]()

`link_types` is a compact string where each character encodes the joint type of the corresponding link:

| Character | Meaning |
|---|---|
| `'f'` | free (6-DoF) |
| `'1'` | 1-DoF hinge or slide |
| `'2'` | 2-DoF stacked joints |
| `'3'` | 3-DoF stacked joints |

Bodies with ball joints or invalid stacks are skipped.

### MJX integration

[brax/io/mjcf.py:448-476]()

`mjx.put_model(mj)` is called to produce an MJX model, and its `__dict__` is merged into the `System` constructor via `**mjx_model.__dict__`. This means `System` inherits all `mjx.Model` fields (geometry arrays, contact parameters, etc.) in addition to Brax-specific fields. The original `mujoco.MjModel` is stored as `sys.mj_model` for downstream use (e.g., by the visualizer in [brax/io/json.py]()).

After construction, the entire `System` pytree is converted to JAX arrays with `jax.tree.map(jp.array, sys)`.

Sources: [brax/io/mjcf.py:317-489](), [brax/base.py:415-481]()

---

## Data Flow Summary

**Diagram: End-to-end data flow from XML file to System**

```mermaid
flowchart TD
    F["XML file on disk\n(.xml + mesh assets)"] --> LM["load_mjmodel(path)\n  reads text, fuses bodies,\n  discovers assets"]
    LM --> MJM["mujoco.MjModel\n  (parsed by MuJoCo C library)"]
    MJM --> VAL["validate_model(mj)\n  optional caller step\n  raises on unsupported features"]
    MJM --> GC["_get_custom(mj)\n  reads numeric/tuple custom fields\n  applies per-scope defaults"]
    GC --> CUST["custom: Dict[str, np.ndarray]"]
    MJM --> MJXM["mjx.put_model(mj)\n  → mjx.Model"]
    MJM --> LNK["Link construction\n  body_pos/quat → Transform\n  body_ipos/iquat/inertia/mass → Inertia\n  body_invweight0 → invweight\n  custom constraint_* → Link fields"]
    MJM --> DOF["DoF construction\n  jnt_type/axis → Motion\n  jnt_range → limit\n  dof_armature/damping → scalars\n  jnt_solref/solimp → solver_params"]
    MJM --> ACT["Actuator construction\n  masked to mjTRN_JOINT only\n  gainprm/gear/ctrlrange/etc"]
    CUST --> LNK
    CUST --> SYS
    LNK --> SYS["System(...)\n  + link_names, link_types, link_parents\n  + gravity/viscosity/density/init_q\n  + custom scalar fields\n  + mj_model retained\n  + **mjx_model.__dict__"]
    DOF --> SYS
    ACT --> SYS
    MJXM --> SYS
    SYS --> JAX["jax.tree.map(jp.array, sys)\n  → all arrays on JAX device"]
    JAX --> FINAL["brax.base.System\n  ready for pipeline.init()"]
```

Sources: [brax/io/mjcf.py:317-489](), [brax/base.py:415-481]()

---

## Practical Notes

- **`init_q`**: If a `<numeric name="init_qpos">` element is present in the XML, it overrides MuJoCo's default `qpos0`. Its length must equal `mj.nq`. [brax/io/mjcf.py:147-151]()
- **Body fusion is irreversible**: The preprocessed XML (with bodies fused) is what MuJoCo parses, so the resulting `mj_model` reflects the fused topology.
- **Asset paths**: For `loads`, the caller must supply `asset_path` whenever the XML references external mesh or texture files. For `load`, the directory containing the XML file is used automatically.
- **`fuse_bodies(xml)` as a utility**: This function is public and can be used standalone to canonicalize an XML string before other processing. [brax/io/mjcf.py:492-496]()
- **`System.mj_model`**: The raw `mujoco.MjModel` is stored as a non-pytree field (`struct.field(pytree_node=False)`) and is used by the JSON serializer ([brax/io/json.py]()) to extract geometry mesh data for visualization.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/__init__.py](brax/envs/__init__.py)
- [brax/envs/base.py](brax/envs/base.py)
- [brax/io/model.py](brax/io/model.py)
- [brax/mjx/perf_test.py](brax/mjx/perf_test.py)
- [brax/mjx/pipeline.py](brax/mjx/pipeline.py)
- [brax/mjx/pipeline_test.py](brax/mjx/pipeline_test.py)

</details>



The Brax environments system provides a standardized interface for creating and managing reinforcement learning environments built on top of the physics simulation engine. This system handles environment registration, creation, configuration, and lifecycle management through a factory pattern with configurable wrappers.

For information about the underlying physics system that environments are built upon, see [Core Physics System](#2). For details about training algorithms that use these environments, see [Reinforcement Learning](#4).

## Environment System Architecture

The environments system follows a layered architecture with base classes, specific implementations, a registry system, and configurable wrappers:

```mermaid
graph TD
    subgraph "Environment Creation Pipeline"
        CREATE["create()"]
        GET_ENV["get_environment()"]
        REGISTRY["_envs registry"]
    end
    
    subgraph "Base Classes"
        ENV["Env"]
        PIPELINE_ENV["PipelineEnv"]
        STATE["State"]
        WRAPPER["Wrapper"]
    end
    
    subgraph "Specific Environments"
        ANT["ant.Ant"]
        HUMANOID["humanoid.Humanoid"]
        HOPPER["hopper.Hopper"]
        WALKER2D["walker2d.Walker2d"]
        HALF_CHEETAH["half_cheetah.Halfcheetah"]
        REACHER["reacher.Reacher"]
        SWIMMER["swimmer.Swimmer"]
        PUSHER["pusher.Pusher"]
        PENDULUMS["inverted_*pendulum"]
        FAST["fast.Fast"]
        HUMANOID_STANDUP["humanoidstandup.HumanoidStandup"]
    end
    
    subgraph "Training Wrappers"
        EPISODE["training.EpisodeWrapper"]
        VMAP["training.VmapWrapper"]
        AUTORESET["training.AutoResetWrapper"]
    end

    CREATE --> GET_ENV
    GET_ENV --> REGISTRY
    REGISTRY --> ANT
    REGISTRY --> HUMANOID
    REGISTRY --> HOPPER
    REGISTRY --> WALKER2D
    REGISTRY --> HALF_CHEETAH
    REGISTRY --> REACHER
    REGISTRY --> SWIMMER
    REGISTRY --> PUSHER
    REGISTRY --> PENDULUMS
    REGISTRY --> FAST
    REGISTRY --> HUMANOID_STANDUP
    
    ENV --> PIPELINE_ENV
    PIPELINE_ENV --> ANT
    PIPELINE_ENV --> HUMANOID
    PIPELINE_ENV --> HOPPER
    PIPELINE_ENV --> WALKER2D
    PIPELINE_ENV --> HALF_CHEETAH
    PIPELINE_ENV --> REACHER
    PIPELINE_ENV --> SWIMMER
    PIPELINE_ENV --> PUSHER
    PIPELINE_ENV --> PENDULUMS
    PIPELINE_ENV --> FAST
    PIPELINE_ENV --> HUMANOID_STANDUP
    
    CREATE --> EPISODE
    EPISODE --> VMAP
    VMAP --> AUTORESET
    
    WRAPPER --> EPISODE
    WRAPPER --> VMAP
    WRAPPER --> AUTORESET
```

Sources: [brax/envs/__init__.py:1-107]()

## Environment Registry and Factory System

The environment system uses a registry pattern to manage available environments and provide factory functions for creation:

### Registry Structure

The `_envs` dictionary maps environment names to their implementation classes:

| Environment Name | Class | Description |
|------------------|-------|-------------|
| `ant` | `ant.Ant` | Quadrupedal robot locomotion |
| `humanoid` | `humanoid.Humanoid` | Bipedal humanoid locomotion |
| `walker2d` | `walker2d.Walker2d` | 2D bipedal walking |
| `hopper` | `hopper.Hopper` | Single-leg hopping |
| `halfcheetah` | `half_cheetah.Halfcheetah` | Fast quadrupedal running |
| `reacher` | `reacher.Reacher` | Arm reaching task |
| `swimmer` | `swimmer.Swimmer` | Swimming locomotion |
| `pusher` | `pusher.Pusher` | Object manipulation |
| `inverted_pendulum` | `inverted_pendulum.InvertedPendulum` | Single pendulum balancing |
| `inverted_double_pendulum` | `inverted_double_pendulum.InvertedDoublePendulum` | Double pendulum balancing |
| `fast` | `fast.Fast` | Fast simulation environment |
| `humanoidstandup` | `humanoidstandup.HumanoidStandup` | Humanoid standing task |

### Factory Functions

The system provides two main factory functions:

- `get_environment(env_name, **kwargs)` - Creates an environment instance directly from the registry
- `create(env_name, episode_length, action_repeat, auto_reset, batch_size, **kwargs)` - Creates an environment with automatic wrapper application

Sources: [brax/envs/__init__.py:36-49](), [brax/envs/__init__.py:53-63](), [brax/envs/__init__.py:76-106]()

## Environment Creation Pipeline

The `create()` function implements a configurable pipeline that applies wrappers based on parameters:

```mermaid
graph LR
    subgraph "Input Parameters"
        ENV_NAME["env_name"]
        EPISODE_LEN["episode_length"]
        ACTION_REP["action_repeat"]
        AUTO_RES["auto_reset"]
        BATCH["batch_size"]
        KWARGS["**kwargs"]
    end
    
    subgraph "Creation Steps"
        LOOKUP["Registry Lookup"]
        INSTANTIATE["Environment Creation"]
        WRAP_EPISODE["EpisodeWrapper Application"]
        WRAP_VMAP["VmapWrapper Application"]
        WRAP_AUTORESET["AutoResetWrapper Application"]
    end
    
    subgraph "Conditional Logic"
        CHECK_EPISODE["episode_length != None"]
        CHECK_BATCH["batch_size > 0"]
        CHECK_AUTORESET["auto_reset == True"]
    end
    
    subgraph "Output"
        FINAL_ENV["Configured Environment"]
    end

    ENV_NAME --> LOOKUP
    KWARGS --> INSTANTIATE
    LOOKUP --> INSTANTIATE
    
    INSTANTIATE --> CHECK_EPISODE
    CHECK_EPISODE -->|True| WRAP_EPISODE
    CHECK_EPISODE -->|False| CHECK_BATCH
    EPISODE_LEN --> WRAP_EPISODE
    ACTION_REP --> WRAP_EPISODE
    
    WRAP_EPISODE --> CHECK_BATCH
    CHECK_BATCH -->|True| WRAP_VMAP
    CHECK_BATCH -->|False| CHECK_AUTORESET
    BATCH --> WRAP_VMAP
    
    WRAP_VMAP --> CHECK_AUTORESET
    CHECK_AUTORESET -->|True| WRAP_AUTORESET
    CHECK_AUTORESET -->|False| FINAL_ENV
    AUTO_RES --> WRAP_AUTORESET
    
    WRAP_AUTORESET --> FINAL_ENV
```

### Wrapper Application Order

The `create()` function applies wrappers in a specific order:

1. **EpisodeWrapper** - Applied if `episode_length` is not None, manages episode termination and action repetition
2. **VmapWrapper** - Applied if `batch_size` is specified, enables vectorized environment execution  
3. **AutoResetWrapper** - Applied if `auto_reset` is True, automatically resets environments when episodes end

Sources: [brax/envs/__init__.py:97-105]()

## Base Environment Interface

The environment system is built on base classes that define the standard interface:

- `Env` - Abstract base class defining the environment interface
- `PipelineEnv` - Physics-based environment implementation that integrates with Brax physics pipelines
- `State` - Represents the current state of an environment
- `Wrapper` - Base class for environment wrappers that modify behavior

These base classes provide the foundation for all specific environment implementations and ensure compatibility with the training system.

### Registration System

The system supports dynamic environment registration through `register_environment(env_name, env_class)`, allowing users to add custom environments to the registry at runtime.

Sources: [brax/envs/__init__.py:33](), [brax/envs/__init__.py:66-73]()

---

# Page: Environment Base Classes

# Environment Base Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/base.py](brax/envs/base.py)
- [brax/mjx/perf_test.py](brax/mjx/perf_test.py)
- [brax/mjx/pipeline.py](brax/mjx/pipeline.py)
- [brax/mjx/pipeline_test.py](brax/mjx/pipeline_test.py)

</details>



This document covers the foundational base classes that define the environment interface in Brax. These classes establish the contract for creating simulation environments, managing state, and integrating with the physics system. For information about specific environment implementations, see [Standard Environments](#3.2). For details about environment creation and registration, see [Environment Registry and Creation](#3.3). For wrapper implementations that modify environment behavior, see [Environment Wrappers](#3.4).

## Type Aliases

Two type aliases defined at the top of `brax/envs/base.py` are used throughout the environment API:

| Alias | Definition | Usage |
|-------|-----------|-------|
| `Observation` | `Union[jax.Array, Mapping[str, jax.Array]]` | Return type of `obs` — either a flat array or a named dict of arrays |
| `ObservationSize` | `Union[int, Mapping[str, Union[Tuple[int, ...], int]]]` | Return type of `observation_size` — mirrors the structure of `Observation` |

Sources: [brax/envs/base.py:31-32]()

## Environment State Representation

The `State` dataclass is the primary container exchanged between the caller and the environment in every `reset` and `step` call. It is decorated with `@struct.dataclass` (from Flax) and inherits from `base.Base`, making it a JAX-compatible pytree.

### `State` dataclass fields

**Diagram: `State` dataclass and its relationship to `base.State`**

```mermaid
classDiagram
    class State {
        "+pipeline_state: Optional[base.State]"
        "+obs: Observation"
        "+reward: jax.Array"
        "+done: jax.Array"
        "+metrics: Dict[str, jax.Array]"
        "+info: Dict[str, Any]"
    }

    class baseState["base.State"] {
        "+q: jax.Array"
        "+qd: jax.Array"
        "+x: Transform"
        "+xd: Motion"
    }

    class baseBase["base.Base"] {
        "JAX pytree base"
    }

    State --|> baseBase : "inherits"
    State --> baseState : "pipeline_state contains"
```

The `pipeline_state` field holds the raw physics state produced by whichever backend is active. All other fields form the standard RL interface:

| Field | Type | Purpose |
|-------|------|---------|
| `pipeline_state` | `Optional[base.State]` | Underlying physics simulation state from the active backend |
| `obs` | `Observation` | Observations exposed to the agent (flat array or named dict) |
| `reward` | `jax.Array` | Scalar reward signal for the timestep |
| `done` | `jax.Array` | Episode termination flag |
| `metrics` | `Dict[str, jax.Array]` | Auxiliary scalar metrics for logging (e.g. reward breakdowns) |
| `info` | `Dict[str, Any]` | Arbitrary auxiliary data (e.g. per-step counters) |

Sources: [brax/envs/base.py:35-45]()

## Abstract Environment Interface — `Env`

The `Env` abstract base class defines the full contract all Brax environments must satisfy. It uses `abc.ABC` and marks every member as `@abc.abstractmethod` or `@property @abc.abstractmethod`.

**Diagram: `Env` abstract interface**

```mermaid
classDiagram
    class Env {
        "<<abstract>>"
        "+reset(rng: jax.Array) : State"
        "+step(state: State, action: jax.Array) : State"
        "+observation_size : ObservationSize"
        "+action_size : int"
        "+backend : str"
        "+unwrapped : Env"
    }
```

| Member | Kind | Contract |
|--------|------|---------|
| `reset(rng)` | abstract method | Returns an initial `State` seeded by `rng` |
| `step(state, action)` | abstract method | Advances dynamics one env step; returns updated `State` |
| `observation_size` | abstract property | Returns `ObservationSize` matching the structure of `State.obs` |
| `action_size` | abstract property | Returns the integer dimensionality of the action vector |
| `backend` | abstract property | Returns a string identifying the active physics backend |
| `unwrapped` | concrete property | Returns `self` by default; wrappers override this to peel layers |

Sources: [brax/envs/base.py:47-76]()

## Physics-Based Environment Implementation — `PipelineEnv`

`PipelineEnv` is the concrete subclass of `Env` that all bundled environments extend. It owns a `base.System` and delegates physics stepping to one of the four backend pipeline modules selected at construction time.

`_backend` and `_pipeline` are listed in `__pytree_ignore__`, so they are excluded from JAX pytree traversal.

### Constructor parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sys` | `base.System` | — | Static kinematic/dynamic configuration |
| `backend` | `str` | `'mjx'` | One of `'mjx'`, `'generalized'`, `'spring'`, `'positional'` |
| `n_frames` | `int` | `1` | Physics steps per environment step |
| `debug` | `bool` | `False` | Passed to pipeline `init`/`step` for debug info |

Sources: [brax/envs/base.py:86-116]()

### Backend dispatch

**Diagram: `PipelineEnv` backend selection and public API**

```mermaid
graph TD
    PipelineEnv["PipelineEnv"] --> sys["sys: base.System"]
    PipelineEnv --> _backend["_backend: str"]
    PipelineEnv --> _pipeline["_pipeline: module"]
    PipelineEnv --> _n_frames["_n_frames: int"]

    _backend --> mjxKey["'mjx'"]
    _backend --> genKey["'generalized'"]
    _backend --> sprKey["'spring'"]
    _backend --> posKey["'positional'"]

    mjxKey --> m_pipeline["brax.mjx.pipeline"]
    genKey --> g_pipeline["brax.generalized.pipeline"]
    sprKey --> s_pipeline["brax.spring.pipeline"]
    posKey --> p_pipeline["brax.positional.pipeline"]

    PipelineEnv --> pipeline_init["pipeline_init(q, qd, act, ctrl)"]
    PipelineEnv --> pipeline_step["pipeline_step(pipeline_state, action)"]
    PipelineEnv --> dt["dt: jax.Array"]
    PipelineEnv --> observation_size["observation_size: ObservationSize"]
    PipelineEnv --> action_size["action_size: int"]
    PipelineEnv --> render["render(trajectory, height, width, camera)"]
```

Sources: [brax/envs/base.py:78-169]()

### Public methods and properties

**`pipeline_init(q, qd, act=None, ctrl=None) -> base.State`**
Calls `_pipeline.init(sys, q, qd, act, ctrl, debug)` and returns the initial physics state. Arguments `act` and `ctrl` are optional actuator activations and controls. See [brax/envs/base.py:118-126]().

**`pipeline_step(pipeline_state, action) -> base.State`**
Steps the physics pipeline `_n_frames` times using `jax.lax.scan`, advancing the state by `n_frames` physics timesteps for each environment step. See [brax/envs/base.py:128-137]().

**`dt -> jax.Array`**
Computed as `sys.opt.timestep * _n_frames`. Represents the total wall-clock time elapsed per `step()` call. See [brax/envs/base.py:139-142]().

**`observation_size -> ObservationSize`**
Calls `self.unwrapped.reset(PRNGKey(0))` once to introspect the observation shape. Returns `obs.shape[-1]` for flat array observations or a `tree_map` of shapes for dict observations. See [brax/envs/base.py:144-151]().

**`action_size -> int`**
Delegates to `sys.act_size()`. See [brax/envs/base.py:153-155]().

**`render(trajectory, height=240, width=320, camera=None) -> Sequence[np.ndarray]`**
Delegates to `image.render_array(sys, trajectory, height, width, camera)`, returning a sequence of NumPy arrays (one per state in the trajectory) suitable for producing images or video. See [brax/envs/base.py:161-169]().

### Backend selection table

| `backend` string | Pipeline module | Physics approach |
|-----------------|----------------|-----------------|
| `'mjx'` | `brax.mjx.pipeline` | MuJoCo XLA (highest fidelity) |
| `'generalized'` | `brax.generalized.pipeline` | Generalized coordinates |
| `'positional'` | `brax.positional.pipeline` | Position-based dynamics |
| `'spring'` | `brax.spring.pipeline` | Impulse/spring-based (fastest) |

Sources: [brax/envs/base.py:103-114]()

## Environment Wrapper Base Class — `Wrapper`

`Wrapper` subclasses `Env` and implements every method by forwarding to a wrapped `env: Env` instance. Concrete wrappers (e.g. `VmapWrapper`, `EpisodeWrapper`) override only the methods they need to intercept.

**Diagram: `Wrapper` delegation chain**

```mermaid
classDiagram
    class Env {
        "<<abstract>>"
        "+reset()"
        "+step()"
        "+observation_size"
        "+action_size"
        "+backend"
        "+unwrapped"
    }

    class Wrapper {
        "+env: Env"
        "+reset(rng) → self.env.reset(rng)"
        "+step(state, action) → self.env.step(state, action)"
        "+observation_size → self.env.observation_size"
        "+action_size → self.env.action_size"
        "+unwrapped → self.env.unwrapped"
        "+backend → self.unwrapped.backend"
        "+__getattr__(name) → getattr(self.env, name)"
    }

    class PipelineEnv {
        "+sys: base.System"
        "+pipeline_init()"
        "+pipeline_step()"
        "+dt"
        "+render()"
    }

    Env <|-- Wrapper : "implements"
    Env <|-- PipelineEnv : "implements"
    Wrapper --> Env : "wraps (self.env)"
```

Key delegation behaviors:

| Member | Delegation |
|--------|-----------|
| `reset(rng)` | `self.env.reset(rng)` |
| `step(state, action)` | `self.env.step(state, action)` |
| `observation_size` | `self.env.observation_size` |
| `action_size` | `self.env.action_size` |
| `unwrapped` | `self.env.unwrapped` (recursively peels wrappers) |
| `backend` | `self.unwrapped.backend` |
| any other attribute | `getattr(self.env, name)` via `__getattr__` |

`__getattr__` raises `AttributeError` for `__setstate__` to avoid breaking Python pickling. For all other missing attributes it falls through to the wrapped environment. This allows code that expects, for example, `env.sys` (a `PipelineEnv` attribute) to work transparently through any number of wrapper layers.

Sources: [brax/envs/base.py:172-204]()

## Environment Lifecycle and Data Flow

The following diagram illustrates how the base classes interact during a typical environment usage pattern:

```mermaid
sequenceDiagram
    participant Client
    participant Env as "PipelineEnv"
    participant Pipeline as "Physics Pipeline"
    participant System as "base.System"
    
    Client->>Env: reset(rng)
    Env->>Pipeline: init(sys, q, qd)
    Pipeline->>System: get initial state
    System-->>Pipeline: base.State
    Pipeline-->>Env: base.State
    Env-->>Client: env.State
    
    loop Training/Inference
        Client->>Env: step(state, action)
        Env->>Pipeline: step(sys, pipeline_state, action)
        Note over Env,Pipeline: May repeat n_frames times
        Pipeline->>System: physics simulation
        System-->>Pipeline: updated base.State
        Pipeline-->>Env: updated base.State
        Env-->>Client: updated env.State
    end
```

The environment lifecycle follows this pattern:
1. **Initialization**: The environment is reset with a random seed, initializing the physics pipeline state
2. **Stepping**: Actions are repeatedly applied, with the physics pipeline potentially stepped multiple times per environment step
3. **State Management**: Each step returns a new `State` object containing both physics state and RL-specific information

Sources: [brax/envs/base.py:47-204](), [brax/mjx/pipeline.py:39-116]()

---

# Page: Standard Environments

# Standard Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/ant.py](brax/envs/ant.py)
- [brax/envs/half_cheetah.py](brax/envs/half_cheetah.py)
- [brax/envs/hopper.py](brax/envs/hopper.py)
- [brax/envs/humanoid.py](brax/envs/humanoid.py)
- [brax/envs/humanoidstandup.py](brax/envs/humanoidstandup.py)
- [brax/envs/inverted_double_pendulum.py](brax/envs/inverted_double_pendulum.py)
- [brax/envs/inverted_pendulum.py](brax/envs/inverted_pendulum.py)
- [brax/envs/pusher.py](brax/envs/pusher.py)
- [brax/envs/reacher.py](brax/envs/reacher.py)
- [brax/envs/swimmer.py](brax/envs/swimmer.py)
- [brax/envs/walker2d.py](brax/envs/walker2d.py)

</details>



This document covers the built-in simulation environments provided by Brax for reinforcement learning and control tasks. These environments implement common benchmarks from robotics and control theory, including locomotion, manipulation, and balance tasks.

For information about creating custom environments or using the environment factory system, see [Environment Registry and Creation](#3.3). For details about environment wrappers and modifications, see [Environment Wrappers](#3.4).

## Environment Categories

Brax provides environments across several categories, each designed for specific types of learning and control challenges:

```mermaid
graph TD
    subgraph "Locomotion Environments"
        HUMANOID[Humanoid<br/>Bipedal locomotion]
        ANT[Ant<br/>Quadrupedal locomotion]
        WALKER2D[Walker2d<br/>2D bipedal walking]
        HOPPER[Hopper<br/>Single-leg hopping]
        HALFCHEETAH[Halfcheetah<br/>Quadrupedal running]
        SWIMMER[Swimmer<br/>Fluid locomotion]
    end
    
    subgraph "Control Tasks"
        INVPEND[InvertedPendulum<br/>Balance control]
        INVDOUBPEND[InvertedDoublePendulum<br/>Multi-link balance]
    end
    
    subgraph "Manipulation Tasks"
        REACHER[Reacher<br/>Target reaching]
        PUSHER[Pusher<br/>Object manipulation]
    end
    
    subgraph "Specialized Tasks"
        HUMANOIDSTANDUP[HumanoidStandup<br/>Standing up task]
    end
    
    PipelineEnv --> HUMANOID
    PipelineEnv --> ANT
    PipelineEnv --> WALKER2D
    PipelineEnv --> HOPPER
    PipelineEnv --> HALFCHEETAH
    PipelineEnv --> SWIMMER
    PipelineEnv --> INVPEND
    PipelineEnv --> INVDOUBPEND
    PipelineEnv --> REACHER
    PipelineEnv --> PUSHER
    PipelineEnv --> HUMANOIDSTANDUP
```

Sources: [brax/envs/humanoid.py:28](), [brax/envs/ant.py:28](), [brax/envs/walker2d.py:28](), [brax/envs/hopper.py:28](), [brax/envs/half_cheetah.py:26](), [brax/envs/swimmer.py:26](), [brax/envs/inverted_pendulum.py:26](), [brax/envs/inverted_double_pendulum.py:26](), [brax/envs/reacher.py:32](), [brax/envs/pusher.py:27](), [brax/envs/humanoidstandup.py:27]()

## Environment Implementation Pattern

All standard environments follow a common implementation pattern, inheriting from `PipelineEnv` and implementing core methods:

```mermaid
graph TD
    subgraph "Environment Lifecycle"
        INIT["__init__()<br/>Load MJCF, configure parameters"]
        RESET["reset(rng)<br/>Initialize state with noise"]
        STEP["step(state, action)<br/>Execute physics step"]
        OBS["_get_obs(pipeline_state)<br/>Extract observations"]
    end
    
    subgraph "Core Components"
        MJCF_LOAD["mjcf.load(path)<br/>Load XML definition"]
        BACKEND_CONFIG["Backend Configuration<br/>generalized/spring/positional/mjx"]
        REWARD_CALC["Reward Calculation<br/>Environment-specific logic"]
        METRICS["Metrics Tracking<br/>Performance monitoring"]
    end
    
    INIT --> MJCF_LOAD
    INIT --> BACKEND_CONFIG
    RESET --> STEP
    STEP --> OBS
    STEP --> REWARD_CALC
    STEP --> METRICS
```

Sources: [brax/envs/base.py](), [brax/envs/humanoid.py:180-215](), [brax/envs/ant.py:147-188]()

## Locomotion Environments

### Humanoid
The `Humanoid` class implements a 3D bipedal robot with 17 actuated joints. The robot consists of a torso, two arms, and two legs, designed to walk forward while maintaining balance.

| Attribute | Value |
|-----------|-------|
| Action Space | 17-dimensional continuous [-1, 1] |
| Observation Space | 376-dimensional |
| Asset File | `brax/envs/assets/humanoid.xml` |
| Default n_frames | 5 (generalized), 10 (spring/positional) |

Key configuration parameters:
- `forward_reward_weight`: Weight for forward velocity reward (default: 1.25)
- `ctrl_cost_weight`: Weight for control cost penalty (default: 0.1)
- `healthy_reward`: Reward for staying upright (default: 5.0)
- `healthy_z_range`: Valid height range (default: (1.0, 2.0))

Sources: [brax/envs/humanoid.py:28-355]()

### Ant
The `Ant` class implements a 3D quadrupedal robot with 8 actuated joints, consisting of a torso and four legs with two links each.

| Attribute | Value |
|-----------|-------|
| Action Space | 8-dimensional continuous [-1, 1] |
| Observation Space | 27-dimensional |
| Asset File | `brax/envs/assets/ant.xml` |
| Default n_frames | 5 (generalized), 10 (spring/positional) |

Key configuration parameters:
- `ctrl_cost_weight`: Control cost weight (default: 0.5)
- `healthy_reward`: Reward for staying upright (default: 1.0)
- `healthy_z_range`: Valid height range (default: (0.2, 1.0))

Sources: [brax/envs/ant.py:28-280]()

### Walker2d
The `Walker2d` class implements a 2D bipedal robot with 6 actuated joints, designed for planar walking tasks.

| Attribute | Value |
|-----------|-------|
| Action Space | 6-dimensional continuous [-1, 1] |
| Observation Space | 17-dimensional |
| Asset File | `brax/envs/assets/walker2d.xml` |
| Default n_frames | 4 |

Sources: [brax/envs/walker2d.py:28-252]()

### Hopper
The `Hopper` class implements a 2D single-leg robot with 3 actuated joints, designed for hopping locomotion.

| Attribute | Value |
|-----------|-------|
| Action Space | 3-dimensional continuous [-1, 1] |
| Observation Space | 11-dimensional |
| Asset File | `brax/envs/assets/hopper.xml` |
| Default n_frames | 4 |

Sources: [brax/envs/hopper.py:28-276]()

## Control Tasks

### InvertedPendulum
The `InvertedPendulum` class implements the classic cart-pole control problem with continuous actions.

| Attribute | Value |
|-----------|-------|
| Action Space | 1-dimensional continuous [-1, 1] |
| Observation Space | 4-dimensional |
| Asset File | `brax/envs/assets/inverted_pendulum.xml` |
| Termination | Pole angle > 0.2 radians |

Sources: [brax/envs/inverted_pendulum.py:26-153]()

### InvertedDoublePendulum
The `InvertedDoublePendulum` class extends the cart-pole to include two linked pendulums, creating a more challenging balance task.

| Attribute | Value |
|-----------|-------|
| Action Space | 1-dimensional continuous [-1, 1] |
| Observation Space | 8-dimensional |
| Asset File | `brax/envs/assets/inverted_double_pendulum.xml` |
| Termination | Tip height ≤ 1 |

Sources: [brax/envs/inverted_double_pendulum.py:26-196]()

## Manipulation Tasks

### Reacher
The `Reacher` class implements a 2-joint robot arm task where the goal is to reach a randomly positioned target.

| Attribute | Value |
|-----------|-------|
| Action Space | 2-dimensional continuous [-1, 1] |
| Observation Space | 11-dimensional |
| Asset File | `brax/envs/assets/reacher.xml` |
| Target | Random position in 0.2m radius |

The observation includes joint angles (sine/cosine), target position, joint velocities, and fingertip-to-target vector.

Sources: [brax/envs/reacher.py:32-249]()

### Pusher
The `Pusher` class implements a 7-joint robot arm task where the goal is to push an object to a target location.

| Attribute | Value |
|-----------|-------|
| Action Space | 7-dimensional continuous [-1, 1] |
| Observation Space | 23-dimensional |
| Asset File | `brax/envs/assets/pusher.xml` |
| Object | Cylinder with random initial position |

Sources: [brax/envs/pusher.py:27-236]()

## Backend Configuration

All environments support multiple physics backends with automatic configuration adjustments:

```mermaid
graph LR
    subgraph "Backend Types"
        GEN["generalized<br/>Default backend"]
        SPRING["spring<br/>Soft constraints"]
        POS["positional<br/>Position-based"]
        MJX["mjx<br/>MuJoCo integration"]
    end
    
    subgraph "Auto Configuration"
        TIMESTEP["opt.timestep<br/>Adjusted per backend"]
        FRAMES["n_frames<br/>Adjusted per backend"]
        GEAR["actuator.gear<br/>Strength scaling"]
        SOLVER["opt.solver<br/>MJX-specific settings"]
    end
    
    GEN --> TIMESTEP
    SPRING --> TIMESTEP
    SPRING --> FRAMES
    SPRING --> GEAR
    POS --> TIMESTEP
    POS --> FRAMES
    POS --> GEAR
    MJX --> SOLVER
```

Backend-specific adjustments are implemented in each environment's `__init__` method:

- **Spring/Positional**: Reduced timestep, increased n_frames, scaled actuator gear
- **MJX**: Newton solver configuration, disabled Euler damping
- **Generalized**: Default settings

Sources: [brax/envs/humanoid.py:197-214](), [brax/envs/ant.py:166-185](), [brax/envs/reacher.py:163-169]()

## Common Implementation Patterns

### Observation Exclusion
Most environments exclude current position from observations by default via `exclude_current_positions_from_observation=True`, removing global position coordinates that could lead to overfitting.

### Reward Structure
Environments typically combine multiple reward components:
- **Forward reward**: Velocity in desired direction
- **Healthy reward**: Bonus for maintaining valid pose
- **Control cost**: Penalty for large actions
- **Task-specific**: Environment-dependent objectives

### Reset Noise
Environments add uniform noise during reset for training robustness:
```python
qpos = self.sys.init_q + jax.random.uniform(rng, shape, minval=low, maxval=hi)
```

### Action Scaling
Many environments scale actions from [-1, 1] to actuator limits:
```python
action = (action + 1) * (action_max - action_min) * 0.5 + action_min
```

Sources: [brax/envs/humanoid.py:258-262](), [brax/envs/ant.py:209-213](), [brax/envs/inverted_pendulum.py:133-136]()

---

# Page: Environment Registry and Creation

# Environment Registry and Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/__init__.py](brax/envs/__init__.py)
- [brax/io/model.py](brax/io/model.py)

</details>



This page documents the environment registry system in `brax/envs/__init__.py`: the `_envs` dictionary, `get_environment()`, `register_environment()`, and the `create()` factory function with its wrapper composition chain. It also covers the `save_params`/`load_params` utilities in `brax/io/model.py` for persisting trained policy parameters.

For documentation on the individual environment classes themselves (observation spaces, reward shaping, termination conditions), see [Standard Environments](#3.2). For documentation on the wrapper classes that `create()` applies, see [Environment Wrappers](#3.4). For the full checkpoint/orbax lifecycle used by training agents, see [Checkpointing and Model Management](#4.7).

---

## The `_envs` Registry

The registry is a plain module-level dictionary defined at [brax/envs/__init__.py:36-49]() that maps string keys to environment classes.

| Registry Key | Environment Class |
|---|---|
| `"ant"` | `ant.Ant` |
| `"fast"` | `fast.Fast` |
| `"halfcheetah"` | `half_cheetah.Halfcheetah` |
| `"hopper"` | `hopper.Hopper` |
| `"humanoid"` | `humanoid.Humanoid` |
| `"humanoidstandup"` | `humanoidstandup.HumanoidStandup` |
| `"inverted_pendulum"` | `inverted_pendulum.InvertedPendulum` |
| `"inverted_double_pendulum"` | `inverted_double_pendulum.InvertedDoublePendulum` |
| `"pusher"` | `pusher.Pusher` |
| `"reacher"` | `reacher.Reacher` |
| `"swimmer"` | `swimmer.Swimmer` |
| `"walker2d"` | `walker2d.Walker2d` |

The dictionary is populated at import time. The `acrobot` environment module exists in the package but is **not** registered in the default `_envs` dictionary.

Sources: [brax/envs/__init__.py:36-49]()

---

## Registry API

**Registry and environment lookup diagram**

```mermaid
graph TD
    DICT["_envs\n(module-level dict)"]
    GE["get_environment(env_name, **kwargs)"]
    RE["register_environment(env_name, env_class)"]
    CR["create(env_name, ...)"]
    INST["Env instance\n(unwrapped)"]
    WRAP["Env instance\n(wrapped)"]

    GE -->|"lookup + instantiate"| DICT
    GE --> INST
    RE -->|"write"| DICT
    CR -->|"lookup + instantiate"| DICT
    CR -->|"applies wrappers"| WRAP
```

Sources: [brax/envs/__init__.py:53-106]()

### `get_environment(env_name, **kwargs) -> Env`

[brax/envs/__init__.py:53-63]()

Looks up `env_name` in `_envs` and calls the class constructor with any supplied `**kwargs`. Returns a **bare, unwrapped** `Env` instance. No episode tracking, vectorization, or auto-reset is applied.

Use this when you need direct access to a single, undecorated environment — for example, to inspect observation or action sizes before building a wrapper stack manually.

### `register_environment(env_name, env_class)`

[brax/envs/__init__.py:66-73]()

Writes a new key–class pair into `_envs`. The class must be a subclass of `Env`. After registration, the new key is usable in both `get_environment()` and `create()`.

```
# Example usage pattern (no new code — just illustrating the call)
register_environment("my_env", MyCustomEnv)
env = create("my_env", episode_length=500, batch_size=32)
```

---

## `create()` — The Wrapper Factory

[brax/envs/__init__.py:76-106]()

`create()` is the primary entry point for constructing training-ready environments. It instantiates the base environment and then conditionally applies a fixed sequence of wrappers.

### Signature

```
create(
    env_name: str,
    episode_length: int = 1000,
    action_repeat: int = 1,
    auto_reset: bool = True,
    batch_size: Optional[int] = None,
    **kwargs,
) -> Env
```

`**kwargs` are forwarded directly to the environment class constructor (e.g., `backend="mjx"` to select a physics backend).

### Wrapper Composition Order

**`create()` wrapper application sequence**

```mermaid
flowchart LR
    BASE["base Env\n_envs[env_name](**kwargs)"]
    EW["EpisodeWrapper\n(episode_length, action_repeat)"]
    VW["VmapWrapper\n(batch_size)"]
    ARW["AutoResetWrapper"]

    BASE -->|"if episode_length is not None"| EW
    EW -->|"if batch_size truthy"| VW
    VW -->|"if auto_reset"| ARW
    BASE -->|"if batch_size truthy\n(no EpisodeWrapper)"| VW2["VmapWrapper"]
    VW2 -->|"if auto_reset"| ARW2["AutoResetWrapper"]
```

The conditions are evaluated in order; each wrapper wraps the result of the previous step:

| Step | Condition | Wrapper Applied | Effect |
|---|---|---|---|
| 1 | `episode_length is not None` | `EpisodeWrapper` | Counts steps, accumulates reward, enforces episode length limit with `action_repeat` |
| 2 | `batch_size` is truthy | `VmapWrapper` | Vectorizes the env over `batch_size` parallel instances via `jax.vmap` |
| 3 | `auto_reset` is `True` | `AutoResetWrapper` | Automatically resets individual environments when `done` is `True` |

By default (`episode_length=1000`, `auto_reset=True`, `batch_size=None`), the result is:

```
AutoResetWrapper(EpisodeWrapper(BaseEnv(...)))
```

When `batch_size` is also supplied:

```
AutoResetWrapper(VmapWrapper(EpisodeWrapper(BaseEnv(...))))
```

Sources: [brax/envs/__init__.py:76-106]()

---

## Parameter Persistence: `save_params` / `load_params`

[brax/io/model.py:22-31]()

`brax/io/model.py` provides a lightweight pickle-based utility for saving and loading trained policy parameters (or any Python object). It uses `etils.epath.Path` for path handling, which supports both local file paths and GCS URIs transparently.

| Function | Signature | Behavior |
|---|---|---|
| `save_params` | `save_params(path: str, params: Any)` | Serializes `params` with `pickle.dumps` and writes bytes to `path` |
| `load_params` | `load_params(path: str) -> Any` | Reads bytes from `path` and deserializes with `pickle.loads` |

These functions operate on arbitrary Python objects — in practice, the `params` argument is typically a nested structure of JAX arrays (e.g., a `FrozenDict` of Flax network parameters, or a tuple of `(normalizer_params, policy_params)`).

> **Note:** These utilities are intentionally simple. For the full training checkpoint lifecycle — which includes orbax-managed step directories, JSON config sidecars, and `RunningStatisticsState` — see [Checkpointing and Model Management](#4.7).

Sources: [brax/io/model.py:1-32]()

---

## Data Flow Summary

**End-to-end environment creation and usage**

```mermaid
sequenceDiagram
    participant C as "caller"
    participant R as "_envs (registry)"
    participant F as "create()"
    participant B as "BaseEnv"
    participant E as "EpisodeWrapper"
    participant V as "VmapWrapper"
    participant A as "AutoResetWrapper"
    participant M as "save_params / load_params"

    C->>F: "create('ant', episode_length=1000, batch_size=256)"
    F->>R: "lookup 'ant'"
    R-->>F: "ant.Ant class"
    F->>B: "ant.Ant(**kwargs)"
    B-->>F: "base env"
    F->>E: "EpisodeWrapper(base, 1000, 1)"
    E-->>F: "wrapped env"
    F->>V: "VmapWrapper(wrapped, 256)"
    V-->>F: "vectorized env"
    F->>A: "AutoResetWrapper(vectorized)"
    A-->>F: "final env"
    F-->>C: "ready-to-train Env"

    C->>M: "save_params(path, trained_params)"
    M-->>C: "params persisted to disk"
    C->>M: "load_params(path)"
    M-->>C: "params restored"
```

Sources: [brax/envs/__init__.py:76-106](), [brax/io/model.py:22-31]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/fast.py](brax/envs/fast.py)
- [brax/envs/wrappers/dm_env.py](brax/envs/wrappers/dm_env.py)
- [brax/envs/wrappers/dm_env_test.py](brax/envs/wrappers/dm_env_test.py)
- [brax/envs/wrappers/gym.py](brax/envs/wrappers/gym.py)
- [brax/envs/wrappers/gym_test.py](brax/envs/wrappers/gym_test.py)
- [brax/envs/wrappers/training.py](brax/envs/wrappers/training.py)
- [brax/generalized/base.py](brax/generalized/base.py)
- [brax/generalized/constraint_test.py](brax/generalized/constraint_test.py)
- [brax/generalized/pipeline_test.py](brax/generalized/pipeline_test.py)
- [brax/io/mjcf_test.py](brax/io/mjcf_test.py)
- [brax/test_data/world_self_collision.xml](brax/test_data/world_self_collision.xml)
- [brax/training/agents/ppo/networks_vision.py](brax/training/agents/ppo/networks_vision.py)
- [brax/training/agents/ppo/optimizer.py](brax/training/agents/ppo/optimizer.py)
- [brax/training/agents/sac/train_test.py](brax/training/agents/sac/train_test.py)
- [brax/training/logger.py](brax/training/logger.py)
- [docs/release-notes/v0.9.4.md](docs/release-notes/v0.9.4.md)

</details>



Environment wrappers in Brax provide a clean, composable way to modify and extend the behavior of simulation environments. Wrappers encapsulate common patterns like episode management, environment vectorization, automatic resetting, domain randomization, and compatibility with external reinforcement learning frameworks. This page details the available wrappers, their functionality, and how to use them effectively in your training pipelines.

For information about the base environment classes that wrappers modify, see [Environment Base Classes](#3.1).

## Wrapper Architecture

At a high level, environment wrappers in Brax follow the decorator pattern, where each wrapper class inherits from a common `Wrapper` base class and modifies the behavior of an underlying environment by intercepting and transforming method calls.

```mermaid
graph TD
    subgraph "Wrapper Base Structure"
        Env["brax.envs.base.Env<br/>(Abstract Environment Interface)"]
        Wrapper["brax.envs.base.Wrapper<br/>(Base Wrapper Class)"]
        
        Env --> Wrapper
        
        Wrapper --"wraps"--> Env
        Wrapper --"delegates to"--> Env
    end
    
    subgraph "Wrapper Types"
        Training["Training Wrappers<br/>(Episode management, vectorization, etc.)"] --> Wrapper
        API["API Compatibility Wrappers<br/>(Gym, DM-Env)"] --> Wrapper
    end
    
    subgraph "Usage Pattern"
        EnvInstance["Environment Instance"] 
        WrappedEnv["Wrapped Environment"]
        
        EnvInstance --> Wrapper1["Wrapper 1"]
        Wrapper1 --> Wrapper2["Wrapper 2"]
        Wrapper2 --> Wrapper3["Wrapper 3"]
        Wrapper3 --> WrappedEnv
    end
```

Sources:
- [brax/envs/wrappers/training.py:21]() - `Wrapper` base class import
- [brax/envs/base.py:21]() - Base environment and wrapper interfaces

## Training Wrappers

Brax provides several wrappers designed to support reinforcement learning training workflows. These are primarily found in the `brax.envs.wrappers.training` module.

### Episode Management with EpisodeWrapper

The `EpisodeWrapper` maintains episode state information, tracks metrics across episodes, and ensures episodes terminate after a specified number of steps.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant EpisodeW as "EpisodeWrapper"
    participant BaseEnv as "Base Environment"
    
    Agent->>EpisodeW: reset(rng)
    EpisodeW->>BaseEnv: reset(rng)
    BaseEnv-->>EpisodeW: state
    EpisodeW->>EpisodeW: "Initialize episode metrics"
    EpisodeW-->>Agent: state with episode info
    
    loop For each action
        Agent->>EpisodeW: step(state, action)
        
        loop action_repeat times
            EpisodeW->>BaseEnv: step(state, action)
            BaseEnv-->>EpisodeW: next_state, reward
        end
        
        EpisodeW->>EpisodeW: "Update episode metrics"
        EpisodeW->>EpisodeW: "Check if episode length exceeded"
        EpisodeW-->>Agent: next_state with updated metrics
    end
```

Key features:
- Maintains episode step count in `state.info['steps']`
- Sets `done` flag when episode length is reached
- Tracks episode-level metrics in `state.info['episode_metrics']`
- Supports action repeat (executing the same action multiple times)

Sources:
- [brax/envs/wrappers/training.py:74-126]() - `EpisodeWrapper` implementation
- [brax/envs/wrappers/training.py:97-103]() - Action repeat loop using `jax.lax.scan`
- [brax/envs/wrappers/training.py:104-125]() - Episode metrics aggregation

### Parallel Environments with VmapWrapper

The `VmapWrapper` vectorizes environments to execute multiple environments in parallel using JAX's `vmap`.

```mermaid
graph TD
    subgraph "Before VmapWrapper"
        Env1["Environment 1"]
        Env2["Environment 2"]
        Env3["Environment 3"]
        
        Agent1["Agent"] --> Env1
        Agent2["Agent"] --> Env2
        Agent3["Agent"] --> Env3
    end
    
    subgraph "With VmapWrapper"
        VEnvs["Vectorized Environments<br/>(batch_size environments)"]
        VAgent["Agent<br/>(processes batched observations)"]
        
        VAgent --> VEnvs
        VEnvs --> VAgent
    end
```

Key features:
- Vectorizes environment operations over a batch of environments
- Significantly improves training throughput through parallelization
- Optional `batch_size` parameter to control number of parallel environments

Sources:
- [brax/envs/wrappers/training.py:58-72]() - `VmapWrapper` implementation
- [brax/envs/wrappers/training.py:65-68]() - Vectorized reset using `jax.vmap`
- [brax/envs/wrappers/training.py:70-71]() - Vectorized step using `jax.vmap`

### Automatic Reset with AutoResetWrapper

The `AutoResetWrapper` automatically resets environments when they are done, allowing for continuous training without manual reset calls.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant AutoResetW as "AutoResetWrapper"
    participant BaseEnv as "Base Environment"
    
    Agent->>AutoResetW: reset(rng)
    AutoResetW->>BaseEnv: reset(rng)
    BaseEnv-->>AutoResetW: state
    AutoResetW->>AutoResetW: "Save initial state"
    AutoResetW-->>Agent: state
    
    loop For each action
        Agent->>AutoResetW: step(state, action)
        AutoResetW->>AutoResetW: "Reset done flag"
        AutoResetW->>BaseEnv: step(state, action)
        BaseEnv-->>AutoResetW: next_state
        
        AutoResetW->>AutoResetW: "For done environments,<br/>restore initial state components"
        AutoResetW-->>Agent: next_state (with auto-resets)
    end
```

Key features:
- Automatically resets environments that are marked as done
- Preserves initial observations and state for resets
- Enables continuous training without explicit reset handling

Sources:
- [brax/envs/wrappers/training.py:128-156]() - `AutoResetWrapper` implementation
- [brax/envs/wrappers/training.py:145-149]() - `where_done` function for conditional reset
- [brax/envs/wrappers/training.py:151-155]() - State restoration for done environments

### Evaluation Metrics with EvalWrapper

The `EvalWrapper` adds comprehensive evaluation metrics tracking to environments.

Key features:
- Tracks cumulative metrics across complete episodes
- Maintains active episode tracking
- Used primarily for evaluation rather than training

Sources:
- [brax/envs/wrappers/training.py:174-218]() - `EvalWrapper` implementation
- [brax/envs/wrappers/training.py:158-172]() - `EvalMetrics` dataclass definition
- [brax/envs/wrappers/training.py:199-209]() - Episode metrics aggregation logic

### Domain Randomization with DomainRandomizationVmapWrapper

The `DomainRandomizationVmapWrapper` supports domain randomization techniques for robust policy learning.

```mermaid
graph TD
    subgraph "Domain Randomization Process"
        Sys["Original System"]
        RandFn["Randomization Function"]
        
        Sys --> RandFn
        RandFn --> SysVec["Vectorized Randomized Systems"]
        RandFn --> InAxes["In Axes for vmap"]
        
        SysVec --> VectorizedEnv["Vectorized Environments<br/>(with different physics parameters)"]
        InAxes --> VectorizedEnv
    end
```

Key features:
- Randomizes physical properties of the environment
- Useful for learning robust policies that transfer to real-world systems
- Leverages JAX's vectorization for efficient parallel simulation

Sources:
- [brax/envs/wrappers/training.py:220-253]() - `DomainRandomizationVmapWrapper` implementation
- [brax/envs/wrappers/training.py:229]() - System vectorization with randomization function
- [brax/envs/wrappers/training.py:236-242]() - Vectorized reset with randomized systems

## API Compatibility Wrappers

Brax provides wrappers that make environments compatible with popular reinforcement learning frameworks.

### OpenAI Gym Compatibility with GymWrapper

The `GymWrapper` converts Brax environments to follow the OpenAI Gym API, allowing compatibility with Gym-based RL libraries.

```mermaid
graph TD
    subgraph "GymWrapper Components"
        BraxEnv["Brax Environment"]
        GymW["GymWrapper"]
        GymAPI["Gym API<br/>(reset, step, render)"]
        
        BraxEnv --> GymW
        GymW --> GymAPI
        
        SpaceConversion["Convert Brax spaces to Gym spaces:<br/>- observation_space<br/>- action_space"]
        StateConversion["Convert Brax state to Gym format:<br/>- observations<br/>- rewards<br/>- done flags<br/>- info dict"]
        
        GymW --> SpaceConversion
        GymW --> StateConversion
    end
```

Key features:
- Implements the Gym interface (`reset`, `step`, `render` methods)
- Converts Brax observation and action spaces to Gym `spaces.Box` objects
- Supports rendering through `brax.io.image.render_array`
- JIT-compiles reset and step functions for performance
- Also available as `VectorGymWrapper` for batched environments

Sources:
- [brax/envs/wrappers/gym.py:28-90]() - `GymWrapper` implementation
- [brax/envs/wrappers/gym.py:92-159]() - `VectorGymWrapper` implementation
- [brax/envs/wrappers/gym.py:47-51]() - Observation and action space conversion
- [brax/envs/wrappers/gym.py:80-89]() - Rendering implementation

### DeepMind Environment API with DmEnvWrapper

The `DmEnvWrapper` converts Brax environments to follow the DeepMind Environment API (dm_env).

Key features:
- Implements the `dm_env.Environment` interface
- Converts Brax states to `dm_env.TimeStep` objects with proper step types
- Provides `specs.BoundedArray` specifications for observations and actions
- JIT-compiles reset and step functions for performance
- Includes rendering support through `brax.io.image.render_array`

Sources:
- [brax/envs/wrappers/dm_env.py:28-125]() - `DmEnvWrapper` implementation
- [brax/envs/wrappers/dm_env.py:86-103]() - TimeStep conversion with step types
- [brax/envs/wrappers/dm_env.py:39-61]() - Specification creation for observations and actions
- [brax/envs/wrappers/dm_env.py:120-125]() - Rendering implementation

## Using Environment Wrappers

There are two main approaches to using wrappers in Brax:

### 1. Using the Environment Creation Function

The simplest way to apply common wrappers is through the `envs.create()` function:

```mermaid
graph TD
    subgraph "envs.create() Function"
        Create["create(env_name, ...)"]
        GetEnv["Get environment from registry"]
        ApplyEpisode["Apply EpisodeWrapper<br/>(if episode_length provided)"]
        ApplyVmap["Apply VmapWrapper<br/>(if batch_size provided)"]
        ApplyAutoReset["Apply AutoResetWrapper<br/>(if auto_reset=True)"]
        
        Create --> GetEnv
        GetEnv --> ApplyEpisode
        ApplyEpisode --> ApplyVmap
        ApplyVmap --> ApplyAutoReset
        ApplyAutoReset --> FinalEnv["Return wrapped environment"]
    end
```

Example parameters:
- `env_name`: Name of the registered environment
- `episode_length`: Maximum number of steps per episode
- `action_repeat`: Number of times to repeat each action
- `auto_reset`: Whether to auto-reset environments when done
- `batch_size`: Number of environments to batch together

Sources:
- Environment creation patterns referenced throughout wrapper implementations
- [brax/envs/wrappers/training.py:27-56]() - Common wrapper application pattern in `wrap` function

### 2. Manually Applying Wrappers

You can also manually apply wrappers to environments for more customization:

```python
# Create base environment
env = envs.get_environment('ant')

# Apply wrappers (order matters)
env = training.EpisodeWrapper(env, episode_length=1000, action_repeat=1)
env = training.VmapWrapper(env, batch_size=256)
env = training.AutoResetWrapper(env)

# For external API compatibility
gym_env = gym.GymWrapper(env)
dm_env = dm_env.DmEnvWrapper(env)
```

### Convenience Function for Common Patterns

The `training.wrap()` function applies a common set of wrappers for training:

```mermaid
graph TD
    subgraph "training.wrap() Function"
        Wrap["wrap(env, ...)"]
        
        Wrap --> DR{"Domain randomization<br/>provided?"}
        
        DR -->|"No"| Vmap["Apply VmapWrapper"]
        DR -->|"Yes"| DRVmap["Apply DomainRandomizationVmapWrapper"]
        
        Vmap --> Episode["Apply EpisodeWrapper"]
        DRVmap --> Episode
        
        Episode --> AutoReset["Apply AutoResetWrapper"]
        
        AutoReset --> FinalEnv["Return wrapped environment"]
    end
```

Sources:
- [brax/envs/wrappers/training.py:27-56]() - `wrap` function implementation
- [brax/envs/wrappers/training.py:49-55]() - Wrapper application order and logic
- [brax/envs/wrappers/training.py:31-43]() - Function parameters and documentation

## Normalization and Observation Processing

While not implemented as environment wrappers, Brax provides utilities for observation normalization that are commonly used with wrappers:

```mermaid
graph TD
    subgraph "Observation Normalization Flow"
        Env["Environment"] --> RawObs["Raw Observations"]
        RawObs --> RunningStats["RunningStatisticsState<br/>(tracks mean and std)"]
        RunningStats --> Normalize["normalize()<br/>(standardizes observations)"]
        Normalize --> NormalizedObs["Normalized Observations<br/>(zero mean, unit variance)"]
        NormalizedObs --> Agent["RL Agent"]
    end
```

The `running_statistics` module provides:
- Tracking of running mean and standard deviation of observations
- Normalization and denormalization functions
- Efficient batch updates using Welford's algorithm

Sources:
- [brax/training/acme/running_statistics.py:46-62]() - `RunningStatisticsState` and `NestedMeanStd` dataclasses
- [brax/training/acme/running_statistics.py:90-199]() - `update` function with Welford's algorithm
- [brax/training/acme/running_statistics.py:201-218]() - `normalize` function implementation
- [brax/training/acme/running_statistics.py:220-244]() - `denormalize` function implementation

## Common Wrapper Combinations

Different types of RL algorithms typically use different wrapper combinations:

1. **For on-policy algorithms** (PPO, A2C):
   ```
   EpisodeWrapper → VmapWrapper → AutoResetWrapper
   ```

2. **For evaluation**:
   ```
   EpisodeWrapper → VmapWrapper → EvalWrapper
   ```

3. **For domain randomization**:
   ```
   DomainRandomizationVmapWrapper → EpisodeWrapper → AutoResetWrapper
   ```

4. **For external framework compatibility**:
   ```
   EpisodeWrapper → GymWrapper or DmEnvWrapper
   ```

Sources:
- [brax/envs/__init__.py:97-105]()
- [brax/envs/wrappers/training.py:27-55]()

---

# Page: Reinforcement Learning

# Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/agents/ppo/losses.py](brax/training/agents/ppo/losses.py)
- [brax/training/agents/ppo/networks.py](brax/training/agents/ppo/networks.py)
- [brax/training/agents/ppo/train.py](brax/training/agents/ppo/train.py)
- [brax/training/agents/ppo/train_test.py](brax/training/agents/ppo/train_test.py)
- [brax/training/learner.py](brax/training/learner.py)
- [brax/training/networks.py](brax/training/networks.py)
- [docs/release-notes/next-release.md](docs/release-notes/next-release.md)

</details>



This page is a section introduction to the Brax training system located under `brax/training/`. It describes the RL agents provided, the infrastructure they share, and the `learner.py` CLI used to launch training runs. For details on individual algorithms, see [PPO](#4.2), [SAC, ES, ARS, and APG](#4.3), and [Behavior Cloning](#4.5). For the neural network primitives and distributions shared across agents, see [Neural Network Architecture](#4.4). For checkpointing, see [Checkpointing and Model Management](#4.7). For the environment system that training agents consume, see [Environments](#3).

---

## Overview

Brax's training system is a JAX-native, hardware-scalable collection of RL algorithms. All agents are built to run on accelerators via `jax.pmap` or `jax.jit`, and they share a common infrastructure for acting, running statistics, gradient computation, and evaluation. Training runs are launched either programmatically by calling a `train()` function directly, or from the command line using `brax/training/learner.py`.

All `train()` functions share the same return signature:

```
(make_policy, params, metrics)
```

| Return value | Type | Description |
|---|---|---|
| `make_policy` | `Callable` | A factory that creates an inference-time policy function from `params` |
| `params` | tuple | `(normalizer_params, policy_params, ...)` — agent-specific |
| `metrics` | dict | Final evaluation metrics from the last eval run |

---

## Agents

The following table lists all supported algorithms, their location, and their primary training paradigm.

| Agent | Module | Paradigm |
|---|---|---|
| PPO | `brax/training/agents/ppo/train.py` | On-policy actor-critic with clipped surrogate loss |
| SAC | `brax/training/agents/sac/train.py` | Off-policy actor-critic with replay buffer |
| ES | `brax/training/agents/es/train.py` | Population-based evolution strategy |
| ARS | `brax/training/agents/ars/train.py` | Augmented random search |
| APG | `brax/training/agents/apg/train.py` | Analytic policy gradients through differentiable sim |
| BC | `brax/training/agents/bc/train.py` | Behavior cloning / DAgger imitation learning |

PPO is the most commonly used agent and the primary reference implementation. It is marked as the highest-importance module in the codebase.

Sources: [brax/training/learner.py:29-56](), [brax/training/agents/ppo/train.py:1-50]()

---

## Package Layout

**Training system layout** showing the relationship between agents, shared infrastructure, and the CLI entry point:

```mermaid
graph TD
    CLI["learner.py\nmain()"]

    subgraph agents["brax/training/agents/"]
        PPO["ppo/train.py\ntrain()"]
        SAC["sac/train.py\ntrain()"]
        ES["es/train.py\ntrain()"]
        ARS["ars/train.py\ntrain()"]
        APG["apg/train.py\ntrain()"]
        BC["bc/train.py\ntrain()"]
    end

    subgraph per_agent["Per-Agent Components"]
        PPO_N["ppo/networks.py\nPPONetworks\nmake_ppo_networks\nmake_inference_fn"]
        PPO_L["ppo/losses.py\ncompute_ppo_loss\ncompute_gae\nPPONetworkParams"]
        PPO_C["ppo/checkpoint.py"]
        SAC_N["sac/networks.py\nSACNetworks"]
        SAC_L["sac/losses.py"]
        BC_N["bc/networks.py\nBCNetworks"]
        BC_L["bc/losses.py"]
    end

    subgraph shared["Shared Infrastructure (brax/training/)"]
        NETS["networks.py\nMLP, CNN, FeedForwardNetwork\nmake_policy_network\nmake_value_network\nmake_q_network"]
        DIST["distribution.py\nNormalTanhDistribution\nNormalDistribution"]
        ACTING["acting.py\nactor_step\ngenerate_unroll\nEvaluator"]
        STATS["acme/running_statistics.py\ninit_state, update, normalize"]
        REPLAY["replay_buffers.py\nUniformSamplingQueue\nPmapWrapper"]
        GRADS["gradients.py\nloss_and_pgrad"]
        PMAP["pmap.py\nbcast_local_devices\nassert_is_replicated"]
        CKPT["checkpoint.py\nsave, load"]
        LOGGER["logger.py\nEpisodeMetricsLogger"]
    end

    CLI --> PPO
    CLI --> SAC
    CLI --> ES
    CLI --> ARS
    CLI --> APG

    PPO --> PPO_N --> NETS
    PPO --> PPO_L --> PPO_N
    PPO --> PPO_C --> CKPT

    SAC --> SAC_N --> NETS
    SAC --> SAC_L
    SAC --> REPLAY

    BC --> BC_N --> NETS
    BC --> BC_L

    PPO_N --> DIST
    SAC_N --> DIST
    BC_N --> DIST

    PPO --> ACTING
    SAC --> ACTING
    ES --> ACTING
    ARS --> ACTING
    APG --> ACTING

    PPO --> STATS
    SAC --> STATS
    ES --> STATS
    ARS --> STATS
    APG --> STATS
    BC --> STATS

    PPO --> GRADS
    SAC --> GRADS
    APG --> GRADS
    BC --> GRADS

    PPO --> LOGGER
    SAC --> LOGGER
```

Sources: [brax/training/learner.py:29-50](), [brax/training/agents/ppo/train.py:20-45](), [brax/training/agents/ppo/networks.py:1-30](), [brax/training/agents/ppo/losses.py:1-30]()

---

## The `learner.py` CLI

`brax/training/learner.py` is the command-line dispatcher for all training algorithms. It is invoked with `--learner` to select an algorithm and `--env` to choose an environment.

**CLI flag dispatch flow:**

```mermaid
flowchart TD
    A["python learner.py\n--learner ppo\n--env ant\n--backend mjx"]
    B{"_LEARNER.value"}
    PPO_B["ppo.train(...)"]
    SAC_B["sac.train(...)"]
    ES_B["es.train(...)"]
    ARS_B["ars.train(...)"]
    APG_B["apg.train(...)"]
    SAVE["model.save_params(path, params)"]
    VIDEO["env.render(trajectories)\nmedia.write_video(...)"]

    A --> B
    B -- "ppo" --> PPO_B
    B -- "sac" --> SAC_B
    B -- "es" --> ES_B
    B -- "ars" --> ARS_B
    B -- "apg" --> APG_B
    PPO_B --> SAVE
    SAC_B --> SAVE
    ES_B --> SAVE
    ARS_B --> SAVE
    APG_B --> SAVE
    SAVE --> VIDEO
```

Key flags defined in `learner.py`:

| Flag | Default | Description |
|---|---|---|
| `--learner` | `ppo` | Algorithm: `ppo`, `apg`, `es`, `sac`, `ars` |
| `--env` | `ant` | Environment name passed to `get_environment()` or MuJoCo Playground |
| `--backend` | `mjx` | Physics backend: `mjx`, `spring`, `generalized`, `positional` |
| `--total_env_steps` | `50000000` | Total environment steps for training |
| `--num_evals` | `10` | How many times to run evaluation |
| `--num_envs` | `4` | Number of parallel environments |
| `--episode_length` | `1000` | Steps per episode |
| `--logdir` | `""` | Directory for checkpoints and logs |
| `--restoredir` | `None` | Directory from which to restore a checkpoint |

When MuJoCo Playground is installed, `get_env_factory()` can route environment creation through `mjp.dm_control_suite.load`, `mjp.locomotion.load`, or `mjp.manipulation.load` depending on which suite flag is set.

After training, `learner.py` always saves parameters to a `.pkl` file via `model.save_params` and optionally records video rollouts using `env.render` and `media.write_video`.

Sources: [brax/training/learner.py:51-276](), [brax/training/learner.py:279-524]()

---

## Shared Infrastructure

All agents depend on a core set of shared modules. The following table maps each shared component to its role and the module that provides it.

| Component | Module | Key Symbols |
|---|---|---|
| Trajectory collection | `brax/training/acting.py` | `actor_step`, `generate_unroll`, `Evaluator` |
| Observation normalization | `brax/training/acme/running_statistics.py` | `init_state`, `update`, `normalize` |
| Gradient computation | `brax/training/gradients.py` | `loss_and_pgrad` |
| Replay buffers (SAC) | `brax/training/replay_buffers.py` | `UniformSamplingQueue`, `PmapWrapper` |
| Multi-device utilities | `brax/training/pmap.py` | `bcast_local_devices`, `assert_is_replicated`, `synchronize_hosts` |
| Checkpoint I/O | `brax/training/checkpoint.py` | `save`, `load` |
| Metric logging | `brax/training/logger.py` | `EpisodeMetricsLogger` |
| Network primitives | `brax/training/networks.py` | `MLP`, `CNN`, `FeedForwardNetwork`, `make_policy_network`, `make_value_network`, `make_q_network` |
| Action distributions | `brax/training/distribution.py` | `NormalTanhDistribution`, `NormalDistribution`, `ParametricDistribution` |

### Training State Pattern

Each agent defines its own `TrainingState` dataclass (using `@flax.struct.dataclass`) that is replicated across devices. For PPO, this is defined in [brax/training/agents/ppo/train.py:52-59]():

```
TrainingState
  ├── optimizer_state   (optax.OptState)
  ├── params            (PPONetworkParams: policy + value)
  ├── normalizer_params (running_statistics.RunningStatisticsState)
  └── env_steps         (types.UInt64)
```

The training state is placed on all devices with `jax.device_put_replicated` and kept synchronized across the `jax.pmap` training loop.

Sources: [brax/training/agents/ppo/train.py:52-59](), [brax/training/agents/ppo/train.py:664-671]()

---

## Common Training Loop Structure

**Data flow within a single PPO training epoch**, showing how the nested `jax.lax.scan` loops relate to each other:

```mermaid
flowchart TD
    A["training_epoch_with_timing()\nNon-JIT Python host loop"]
    B["training_epoch()\njax.pmap over devices\njax.lax.scan x num_training_steps_per_epoch"]
    C["training_step()\nRollout + SGD update"]
    D["generate_unroll()\nacting.py\njax.lax.scan x unroll_length"]
    E["sgd_step()\njax.lax.scan x num_updates_per_batch"]
    F["minibatch_step()\njax.lax.scan x num_minibatches\ncompute_ppo_loss + optimizer.update"]
    G["running_statistics.update()\nNormalize observations"]
    H["Evaluator.run_evaluation()\nacting.py"]

    A --> B
    B --> C
    C --> D
    D -- "Transition data" --> E
    C --> G
    G --> E
    E --> F
    F -- "metrics" --> B
    B -- "loss_metrics" --> A
    A -- "progress_fn callback" --> H
```

The outer Python loop (in `train()`) iterates `num_evals_after_init` times. Each iteration calls `training_epoch_with_timing`, which compiles `training_epoch` under `jax.pmap`. Within the pmap'd function, `jax.lax.scan` iterates `num_training_steps_per_epoch` times, and each training step itself runs two nested scans: one for collecting rollouts and one for the SGD passes.

Sources: [brax/training/agents/ppo/train.py:555-662](), [brax/training/agents/ppo/train.py:664-698](), [brax/training/agents/ppo/train.py:801-851]()

---

## Network Factory Pattern

Each agent's `train()` function accepts a `network_factory` parameter. This pattern allows the user to swap in custom network architectures without modifying agent code. The factory is called once at the start of training with `(observation_size, action_size, preprocess_observations_fn)` and returns an agent-specific network dataclass.

For PPO, the default factory is `ppo_networks.make_ppo_networks`, which returns a `PPONetworks` dataclass containing:

| Field | Type | Description |
|---|---|---|
| `policy_network` | `FeedForwardNetwork` | MLP policy — maps observations to action distribution logits |
| `value_network` | `FeedForwardNetwork` | MLP value function — maps observations to scalar value |
| `parametric_action_distribution` | `ParametricDistribution` | Wraps sampling, log-prob, and entropy computation |

In `learner.py`, network factories are customized using `functools.partial` before being passed to `train()`. For example, the PPO branch builds a partial factory with `distribution_type`, `noise_std_type`, `activation`, and optional hidden layer sizes before calling `ppo.train`.

Sources: [brax/training/agents/ppo/networks.py:28-150](), [brax/training/agents/ppo/train.py:198-260](), [brax/training/learner.py:341-407]()

---

## Child Pages

The following pages provide full reference documentation for each sub-system:

| Page | Covers |
|---|---|
| [Training Algorithms (4.1)](#4.1) | Learner CLI details, algorithm comparison, common return signature |
| [PPO (4.2)](#4.2) | Full PPO hyperparameter reference, GAE, loss function, training loop |
| [SAC, ES, ARS, and APG (4.3)](#4.3) | Off-policy SAC, evolution strategies, differentiable sim |
| [Neural Network Architecture (4.4)](#4.4) | `MLP`, `CNN`, `FeedForwardNetwork`, distributions, per-agent network dataclasses |
| [Behavior Cloning (4.5)](#4.5) | `BCNetworks`, DAgger loop, imitation loss |
| [Training Utilities (4.6)](#4.6) | `acting.py`, `running_statistics`, `replay_buffers`, `gradients.py`, `pmap.py` |
| [Checkpointing and Model Management (4.7)](#4.7) | orbax save/load, `load_policy`, config serialization |

---

# Page: Training Algorithms

# Training Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/experimental/barkour/tutorial.ipynb](brax/experimental/barkour/tutorial.ipynb)
- [brax/io/html.py](brax/io/html.py)
- [brax/training/learner.py](brax/training/learner.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)
- [notebooks/basics.ipynb](notebooks/basics.ipynb)
- [notebooks/training.ipynb](notebooks/training.ipynb)
- [notebooks/training_torch.ipynb](notebooks/training_torch.ipynb)

</details>



Brax provides five reinforcement learning training algorithms — **PPO**, **SAC**, **ES**, **ARS**, and **APG** — all accessible through a shared CLI entry point in `brax/training/learner.py`. Each algorithm exposes a `train()` function with a common return signature of `(make_policy, params, metrics)`. The `learner.py` module dispatches between algorithms based on the `--learner` flag, configures per-algorithm network factories using `functools.partial`, and resolves environment factories that support both native Brax environments and the external MuJoCo Playground library.

For detailed algorithm internals, see page 4.2 (PPO) and page 4.3 (SAC, ES, ARS, APG). For neural network primitives, see page 4.4. For shared training utilities, see page 4.6.

## Algorithm Overview

The five algorithms span three families of optimization: policy gradient, off-policy actor-critic, and population-based search.

| Algorithm | Flag value | Module | Method family |
|-----------|-----------|--------|---------------|
| PPO | `ppo` | `brax.training.agents.ppo.train` | On-policy policy gradient |
| SAC | `sac` | `brax.training.agents.sac.train` | Off-policy actor-critic |
| ES  | `es`  | `brax.training.agents.es.train`  | Evolution strategy |
| ARS | `ars` | `brax.training.agents.ars.train` | Augmented random search |
| APG | `apg` | `brax.training.agents.apg.train` | Analytic (differentiable sim) gradient |

**Diagram: Algorithm dispatch from `learner.py`**

```mermaid
graph TD
    LEARNER["brax/training/learner.py\nmain()"] --> FLAG{"--learner flag"}
    FLAG -->|"ppo"| PPO["agents/ppo/train.py\nppo.train()"]
    FLAG -->|"sac"| SAC["agents/sac/train.py\nsac.train()"]
    FLAG -->|"es"| ES["agents/es/train.py\nes.train()"]
    FLAG -->|"ars"| ARS["agents/ars/train.py\nars.train()"]
    FLAG -->|"apg"| APG["agents/apg/train.py\napg.train()"]
    PPO --> RET["(make_policy, params, metrics)"]
    SAC --> RET
    ES --> RET
    ARS --> RET
    APG --> RET
```

Sources: [brax/training/learner.py:52-57](), [brax/training/learner.py:279-447]()

## The `learner.py` CLI Dispatcher

`brax/training/learner.py` is the primary command-line entry point for launching training runs. It is installed as the `learn` console script. The `main()` function performs three tasks in sequence: resolve the environment factory, configure the network factory, and invoke the selected algorithm's `train()` function.

### `--learner` Flag and Algorithm Dispatch

The `_LEARNER` flag is an `absl.flags` enum restricted to `['ppo', 'apg', 'es', 'sac', 'ars']`. Inside `main()`, a series of `if/elif` branches dispatches to the corresponding `train()` function.

Sources: [brax/training/learner.py:52-57](), [brax/training/learner.py:291-447]()

### Environment Factory Resolution via `get_env_factory`

`get_env_factory(env_name)` returns a tuple `(get_environment, wrap_fn, randomizer_fn)`. The resolution logic is:

1. If `mujoco_playground` is importable, check which Playground suite flag is active (`--playground_dm_control_suite`, `--playground_locomotion_suite`, or `--playground_manipulation_suite`) and delegate to `mjp.dm_control_suite.load`, `mjp.locomotion.load`, or `mjp.manipulation.load` respectively. `wrap_fn` is set to `mjp.wrapper.wrap_for_brax_training`.
2. If no Playground flag is active but `mujoco_playground` is available, a `ValueError` is raised.
3. If `mujoco_playground` is not installed, `get_environment` falls back to `functools.partial(envs.get_environment, backend=_BACKEND.value)` and both `wrap_fn` and `randomizer_fn` are `None`.

Optional JSON-encoded config overrides for Playground environments are passed via `--playground_config_overrides`.

**Diagram: `get_env_factory` resolution**

```mermaid
flowchart TD
    START["get_env_factory(env_name)"] --> MJP_AVAIL{"mujoco_playground\nimportable?"}
    MJP_AVAIL -->|"No"| BRAX_ENV["get_environment =\nfunctools.partial(\n  envs.get_environment,\n  backend=_BACKEND.value\n)\nwrap_fn = None\nrandomizer_fn = None"]
    MJP_AVAIL -->|"Yes"| SUITE{"Which suite flag?"}
    SUITE -->|"dm_control_suite"| DM["mjp.dm_control_suite.load()\nwrap_fn = mjp.wrapper.wrap_for_brax_training\nrandomizer_fn = None"]
    SUITE -->|"locomotion_suite"| LOCO["mjp.locomotion.load()\nwrap_fn = mjp.wrapper.wrap_for_brax_training\nrandomizer_fn = mjp.locomotion.get_domain_randomizer(env_name)"]
    SUITE -->|"manipulation_suite"| MANIP["mjp.manipulation.load()\nwrap_fn = mjp.wrapper.wrap_for_brax_training\nrandomizer_fn = mjp.manipulation.get_domain_randomizer(env_name)"]
    SUITE -->|"none"| ERR["ValueError"]
    BRAX_ENV --> RETURN["return (get_environment, wrap_fn, randomizer_fn)"]
    DM --> RETURN
    LOCO --> RETURN
    MANIP --> RETURN
```

Sources: [brax/training/learner.py:246-276](), [brax/training/learner.py:41-49]()

### Network Factory Configuration via `functools.partial`

Each algorithm that uses neural networks accepts a `network_factory` callable. The `learner.py` dispatcher builds these factories by layering `functools.partial` calls onto a base factory function, accumulating configuration from CLI flags.

**PPO network factory construction:**

The base factory `ppo_networks.make_ppo_networks` is wrapped with successive `functools.partial` calls:

| Flag | Applied as `partial` kwarg |
|------|--------------------------|
| `--ppo_distribution_type` | `distribution_type` |
| `--ppo_noise_std_type` | `noise_std_type` |
| `--ppo_init_noise_std` | `init_noise_std` |
| `--ppo_activation_fn` | `activation` (looked up in `brax_networks.ACTIVATION` registry) |
| `--ppo_policy_hidden_layer_sizes` | `policy_hidden_layer_sizes` (comma-separated ints) |
| `--ppo_value_hidden_layer_sizes` | `value_hidden_layer_sizes` (comma-separated ints) |
| `--ppo_policy_obs_key` | `policy_obs_key` |
| `--ppo_value_obs_key` | `value_obs_key` |

**SAC network factory construction:**

The base factory `sac_networks.make_sac_networks` is optionally wrapped with `functools.partial(sac_networks.make_sac_networks, q_network_layer_norm=True)` when `--q_network_layer_norm` is set.

Sources: [brax/training/learner.py:342-375](), [brax/training/learner.py:292-295]()

### Common `train()` Return Signature

Every `train()` function returns a 3-tuple:

```
(make_policy, params, metrics)
```

| Return value | Type / role |
|-------------|-------------|
| `make_policy` | Callable: given `params`, returns an inference function `fn(obs, rng) -> (action, extras)` |
| `params` | Nested structure of trained network parameters (e.g. `PPONetworkParams`, `SACNetworkParams`) |
| `metrics` | Dict of final evaluation metrics (episode reward, episode length, etc.) |

After training completes, `learner.py` saves `params` to disk using `model.save_params` and runs a rollout loop using `make_policy(params)` to produce video trajectories.

Sources: [brax/training/learner.py:297-298](), [brax/training/learner.py:376-407](), [brax/training/learner.py:449-452]()

## Common Training Infrastructure

All training algorithms share the same supporting infrastructure:

| Component | Key symbols | Purpose |
|-----------|-------------|---------|
| Experience collection | `acting.actor_step`, `acting.generate_unroll` | Steps environments and gathers transitions |
| Evaluation | `acting.Evaluator` | Runs deterministic policy rollouts during training |
| Gradient computation | `gradients.loss_and_pgrad` | Computes loss and per-device gradients |
| Observation normalization | `running_statistics.init_state`, `running_statistics.update`, `running_statistics.normalize` | Welford / EMA running statistics |
| Replay buffer (SAC) | `replay_buffers.UniformSamplingQueue` | Off-policy experience storage |
| Multi-device | `pmap.bcast_local_devices`, `pmap.assert_is_replicated` | Replicates state across devices |

Sources: [brax/training/acting.py:33-157](), [brax/training/gradients.py](), [brax/training/acme/running_statistics.py](), [brax/training/pmap.py](), [brax/training/replay_buffers.py]()

## Training Process Flow

All five `train()` functions follow the same outer loop structure, differing only in the policy update step.

**Diagram: Common `train()` control flow**

```mermaid
graph TD
    INIT["init TrainingState\n(network params + optimizer state)"] --> EVAL0["Evaluator.run_evaluation()\ninitial eval"]
    EVAL0 --> LOOP["training loop\n(jax.lax.scan or while_loop)"]
    LOOP --> COLLECT["collect transitions\nactor_step() / generate_unroll()"]
    COLLECT --> NORM["running_statistics.update()\nobservation normalization"]
    NORM --> UPDATE["algorithm-specific update\n(see table below)"]
    UPDATE --> EVAL["Evaluator.run_evaluation()\nprogress_fn callback"]
    EVAL --> CKPT["checkpoint.save()\n(PPO, SAC only)"]
    CKPT --> DONE{"training\ncomplete?"}
    DONE -->|"No"| LOOP
    DONE -->|"Yes"| RETURN["return\n(make_policy, params, metrics)"]
```

| Algorithm | Policy update function | Data source |
|-----------|----------------------|-------------|
| PPO | `compute_ppo_loss` (clipped surrogate + GAE) | On-policy unrolls |
| SAC | `alpha_loss`, `critic_loss`, `actor_loss` | Off-policy replay buffer |
| ES  | `compute_delta` (fitness-weighted perturbation sum) | Parallel perturbed rollouts |
| ARS | Top-`k` direction ranking + std normalization | Antithetic direction pairs |
| APG | Direct gradient of `jnp.mean(reward)` through sim | Differentiable rollouts |

Sources: [brax/training/agents/ppo/train.py:485-552](), [brax/training/agents/sac/train.py:349-385](), [brax/training/agents/es/train.py:272-353](), [brax/training/agents/ars/train.py:209-294](), [brax/training/agents/apg/train.py:207-269]()

## Algorithm-Specific Implementation Details

### PPO (Proximal Policy Optimization)

PPO implements the clipped surrogate objective with separate policy and value networks:

**Key Components:**
- `PPONetworkParams`: Container for policy and value network parameters
- `compute_ppo_loss`: Implements clipped surrogate objective with GAE
- `compute_gae`: Generalized Advantage Estimation calculation
- `minibatch_step` and `sgd_step`: Gradient update procedures

**Training Process:**
1. Collect trajectories using `generate_unroll` for `unroll_length` steps
2. Compute advantages using GAE with `gae_lambda` parameter
3. Update policy using clipped surrogate objective over `num_minibatches`
4. Repeat updates `num_updates_per_batch` times per batch

Sources: [brax/training/agents/ppo/train.py:52-61](), [brax/training/agents/ppo/losses.py:30-194]()

### SAC (Soft Actor-Critic)

SAC implements an off-policy actor-critic method with automatic entropy tuning:

**Key Components:**
- `TrainingState`: Stores separate optimizers for policy, Q-networks, and temperature
- `make_losses`: Creates alpha, critic, and actor loss functions
- `replay_buffers.UniformSamplingQueue`: Experience replay buffer
- Target network soft updates with `tau` parameter

**Training Process:**
1. Collect experience using `actor_step` and store in replay buffer
2. Sample minibatches from replay buffer for off-policy updates
3. Update Q-networks, policy, and temperature parameter separately
4. Soft update target Q-networks

Sources: [brax/training/agents/sac/train.py:53-67](), [brax/training/agents/sac/losses.py](), [brax/training/replay_buffers.py]()

### ES (Evolution Strategies)

ES optimizes policies through parameter perturbation and fitness-based selection:

**Key Components:**
- `FitnessShaping`: Enum for different fitness transformation methods
- `add_noise`: Adds Gaussian noise to parameters for exploration
- `compute_delta`: Computes parameter updates based on fitness weights
- Antithetic sampling for variance reduction

**Training Process:**
1. Generate parameter perturbations using `perturbation_std`
2. Evaluate perturbed policies in parallel environments
3. Rank episodes by fitness and compute weighted parameter updates
4. Apply fitness shaping (original, centered rank, or Wierstra)

Sources: [brax/training/agents/es/train.py:44-73](), [brax/training/agents/es/train.py:226-270]()

### ARS (Augmented Random Search)

ARS implements a simplified evolution strategy with direction-based updates:

**Key Components:**
- Direction-based parameter exploration
- Top-k direction selection using `top_directions`
- Reward ranking and standard deviation normalization

**Training Process:**
1. Generate random directions for parameter exploration
2. Evaluate positive and negative perturbations
3. Select top directions based on maximum reward
4. Update parameters using weighted direction sum

Sources: [brax/training/agents/ars/train.py:190-274]()

### APG (Analytic Policy Gradients)

APG implements direct policy optimization through analytical gradients:

**Key Components:**
- `env_step`: Single environment step with policy evaluation
- `loss`: Computes negative expected reward over horizon
- `loss_grad`: Gradient computation for policy parameters
- Direct trajectory optimization

**Training Process:**
1. Roll out policy for `horizon_length` steps
2. Compute analytical gradients of expected return
3. Apply gradient clipping and parameter updates
4. Update observation normalization

Sources: [brax/training/agents/apg/train.py:175-235]()

## Training Orchestration

The `brax.training.learner` module provides a unified command-line interface for running all training algorithms:

**Main Training Entry Point:**
```python
def main(unused_argv):
    # Environment setup
    get_environment, wrap_fn, randomizer_fn = get_env_factory(_ENV.value)
    
    # Algorithm selection
    if _LEARNER.value == 'ppo':
        make_policy, params, _ = ppo.train(...)
    elif _LEARNER.value == 'sac':
        make_policy, params, _ = sac.train(...)
    # ... other algorithms
```

**Common Parameters:**
- `num_timesteps`: Total training environment steps
- `num_evals`: Number of evaluation runs during training
- `episode_length`: Maximum episode length
- `num_envs`: Number of parallel environments
- `learning_rate`: Optimizer learning rate
- `seed`: Random seed for reproducibility

Sources: [brax/training/learner.py:203-412]()

---

# Page: PPO

# PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/agents/ppo/losses.py](brax/training/agents/ppo/losses.py)
- [brax/training/agents/ppo/networks.py](brax/training/agents/ppo/networks.py)
- [brax/training/agents/ppo/train.py](brax/training/agents/ppo/train.py)
- [brax/training/agents/ppo/train_test.py](brax/training/agents/ppo/train_test.py)
- [brax/training/networks.py](brax/training/networks.py)
- [docs/release-notes/next-release.md](docs/release-notes/next-release.md)

</details>



This page documents the Proximal Policy Optimization (PPO) implementation in Brax, covering the `train()` entry point and all hyperparameters, the `TrainingState` dataclass, the nested scan/pmap training loop, GAE advantage estimation, the loss function, and the PPO-specific network components. For shared infrastructure (`acting`, `running_statistics`, `gradients`, `EpisodeMetricsLogger`) that PPO uses but does not own, see [Training Utilities](#4.6). For general information on all training algorithms and how `train()` fits into the CLI dispatcher, see [Training Algorithms](#4.1). For network primitives such as `MLP` and `FeedForwardNetwork`, see [Neural Network Architecture](#4.4). For checkpoint save/load lifecycle, see [Checkpointing and Model Management](#4.7).

---

## Module Layout

The PPO agent lives entirely under `brax/training/agents/ppo/`.

| File | Contents |
|---|---|
| `train.py` | `train()` entry point, `TrainingState`, inner training loop functions |
| `losses.py` | `PPONetworkParams`, `compute_gae`, `compute_ppo_loss` |
| `networks.py` | `PPONetworks`, `make_ppo_networks`, `make_inference_fn` |
| `checkpoint.py` | PPO-specific checkpoint save/load, `network_config` |
| `optimizer.py` | `LRSchedule`, `adaptive_kl_learning_rate` |

Sources: [brax/training/agents/ppo/train.py:1-50](), [brax/training/agents/ppo/losses.py:1-30](), [brax/training/agents/ppo/networks.py:1-30]()

---

## Key Data Structures

### `TrainingState`

Defined as a Flax struct dataclass in `train.py`:

[brax/training/agents/ppo/train.py:52-59]()

| Field | Type | Description |
|---|---|---|
| `optimizer_state` | `optax.OptState` | State for the Adam (or wrapped) optimizer |
| `params` | `PPONetworkParams` | Holds `policy` and `value` parameter trees |
| `normalizer_params` | `RunningStatisticsState` | Running mean/std for observation normalization |
| `env_steps` | `UInt64` | Total environment steps taken so far |

### `PPONetworkParams`

Defined in `losses.py`:

[brax/training/agents/ppo/losses.py:30-36]()

A thin Flax struct dataclass holding `policy: Params` and `value: Params` as separate parameter trees. Passed to both the optimizer and the loss function.

### `PPONetworks`

Defined in `networks.py`:

[brax/training/agents/ppo/networks.py:28-32]()

| Field | Type | Description |
|---|---|---|
| `policy_network` | `FeedForwardNetwork` | Maps observations → distribution logits |
| `value_network` | `FeedForwardNetwork` | Maps observations → scalar value estimate |
| `parametric_action_distribution` | `ParametricDistribution` | `NormalTanhDistribution` or `NormalDistribution` |

---

## Training Loop Architecture

**Diagram: PPO Training Loop Structure**

```mermaid
graph TD
    A["train()"] --> B["jax.pmap(training_epoch)"]
    B --> C["jax.lax.scan(training_step, length=num_training_steps_per_epoch)"]
    C --> D["jax.lax.scan(generate_unroll, length=batch_size*num_minibatches//num_envs)"]
    D --> E["acting.generate_unroll()"]
    E --> F["env.step() x unroll_length"]
    C --> G["jax.lax.scan(sgd_step, length=num_updates_per_batch)"]
    G --> H["jax.lax.scan(minibatch_step, length=num_minibatches)"]
    H --> I["ppo_losses.compute_ppo_loss()"]
    H --> J["optimizer.update()"]
```

Sources: [brax/training/agents/ppo/train.py:555-662]()

The four levels of nesting serve distinct purposes:

| Level | JAX Construct | Controlled by | Purpose |
|---|---|---|---|
| Outer | `jax.pmap` | `local_devices_to_use` | Data parallelism across chips |
| Epoch | `jax.lax.scan` | `num_training_steps_per_epoch` | Loop over training steps without Python overhead |
| Rollout | `jax.lax.scan` | `batch_size * num_minibatches // num_envs` | Collect enough transitions to fill one batch |
| SGD | `jax.lax.scan` | `num_updates_per_batch` × `num_minibatches` | Multiple gradient updates per collected batch |

### Data Shape Flow

After rollout collection, data tensors are reshaped before being fed into SGD:

1. Rollout produces shape `(batch_size*num_minibatches//num_envs, num_envs, unroll_length, ...)`.
2. Axes 1 and 2 are swapped and then merged, yielding `(batch_size*num_minibatches, unroll_length, ...)`.
3. Inside `sgd_step`, `convert_data` randomly permutes and reshapes to `(num_minibatches, batch_size, unroll_length, ...)`.

[brax/training/agents/ppo/train.py:583-594]()

---

## `train()` Function Signature and Hyperparameters

[brax/training/agents/ppo/train.py:198-260]()

### Environment and Parallelism

| Parameter | Default | Description |
|---|---|---|
| `environment` | — | The `Env` to train on |
| `num_timesteps` | — | Total environment steps budget |
| `num_envs` | `1` | Parallel environments; must be divisible by `device_count` |
| `episode_length` | `None` | Length of each episode; required if `wrap_env=True` |
| `action_repeat` | `1` | Steps to repeat each action |
| `max_devices_per_host` | `None` | Cap on chips per process |
| `wrap_env` | `True` | If True, applies `EpisodeWrapper`, `VmapWrapper`, `AutoResetWrapper` |
| `wrap_env_fn` | `None` | Custom env-wrapping function, overrides default |
| `randomization_fn` | `None` | Callback to produce domain-randomized System variants |
| `madrona_backend` | `False` | Enable Madrona-MJX backend constraints |

### PPO Algorithm Hyperparameters

| Parameter | Default | Description |
|---|---|---|
| `learning_rate` | `1e-4` | Adam optimizer learning rate |
| `discounting` | `0.9` | TD discount factor γ |
| `gae_lambda` | `0.95` | GAE λ; 0 → 1-step TD, 1 → full Monte Carlo |
| `clipping_epsilon` | `0.3` | PPO policy ratio clip range |
| `clipping_epsilon_value` | `None` | If set, clips value function updates by this amount |
| `entropy_cost` | `1e-4` | Entropy bonus coefficient |
| `vf_loss_coefficient` | `0.5` | Multiplier on the value loss term |
| `normalize_advantage` | `True` | Normalize advantages to zero mean, unit variance |
| `reward_scaling` | `1.0` | Scalar multiplier applied to raw rewards |
| `max_grad_norm` | `None` | Global gradient norm clipping; uses `optax.clip_by_global_norm` |
| `bootstrap_on_timeout` | `False` | Adds `γ * V(s) * time_out` to reward on timeout steps |
| `desired_kl` | `0.01` | Target KL for `ADAPTIVE_KL` schedule |
| `learning_rate_schedule` | `None` | One of `None`/`"NONE"`, `"ADAPTIVE_KL"` |

### Batch and Update Geometry

| Parameter | Default | Description |
|---|---|---|
| `unroll_length` | `10` | Steps per environment per unroll |
| `batch_size` | `32` | Samples per minibatch SGD step |
| `num_minibatches` | `16` | Number of minibatches per SGD pass |
| `num_updates_per_batch` | `2` | SGD passes per collected rollout |

Constraint: `batch_size * num_minibatches % num_envs == 0`

Environment steps per training step: `batch_size * unroll_length * num_minibatches * action_repeat`

### Observation Normalization

| Parameter | Default | Description |
|---|---|---|
| `normalize_observations` | `False` | Enable running-statistics normalization |
| `normalize_observations_mode` | `"welford"` | `"welford"` or `"ema"`; controls `running_statistics.update` |
| `normalize_observations_std_eps` | `0.0` | Epsilon added to std for numerical stability |

### Evaluation and Callbacks

| Parameter | Default | Description |
|---|---|---|
| `num_evals` | `1` | Total evaluations; includes one at step 0 if `> 1` |
| `num_eval_envs` | `128` | Environments used for evaluation (host only) |
| `deterministic_eval` | `False` | Use policy mode (argmax) during eval |
| `progress_fn` | `lambda *a: None` | Called with `(step, metrics)` after each eval |
| `policy_params_fn` | `lambda *a: None` | Called with `(step, make_policy, params)` after each epoch |

### Checkpointing

| Parameter | Default | Description |
|---|---|---|
| `save_checkpoint_path` | `None` | If set, writes orbax checkpoint each epoch |
| `restore_checkpoint_path` | `None` | Load normalizer + policy + value params from path |
| `restore_params` | `None` | Raw params tuple `(normalizer, policy, value)`; overrides path |
| `restore_value_fn` | `True` | If False, reinitializes value network even when restoring |

### Return Value

```
(make_policy, (normalizer_params, policy_params, value_params), metrics)
```

- `make_policy`: a callable `(params, deterministic=False) → policy_fn`
- `params`: tuple of three parameter trees, ready for `make_inference_fn`
- `metrics`: dict of the last eval metrics

Sources: [brax/training/agents/ppo/train.py:198-350]()

---

## GAE Advantage Estimation

`compute_gae` in `losses.py` implements Generalized Advantage Estimation via a reverse-direction `jax.lax.scan`:

[brax/training/agents/ppo/losses.py:38-100]()

**Diagram: compute_gae Data Flow**

```mermaid
flowchart LR
    R["rewards [T,B]"] --> D["delta_t = r_t + gamma*(1-term_t)*V(s_{t+1}) - V(s_t)"]
    V["values [T,B]"] --> D
    BV["bootstrap_value [B]"] --> VTP1["values_t_plus_1 [T,B]"]
    VTP1 --> D
    D --> SCAN["jax.lax.scan (reverse)\nacc = delta + gamma*(1-term)*trunc_mask*lambda*acc"]
    SCAN --> VS["vs = vs_minus_v_xs + values"]
    VS --> ADV["advantages = r_t + gamma*(1-term)*vs_{t+1} - V(s_t)"]
    ADV --> SG["stop_gradient(vs, advantages)"]
```

Sources: [brax/training/agents/ppo/losses.py:38-100]()

Key behaviors:
- `truncation_mask = 1 - truncation` zeroes the advantage accumulation at episode boundaries.
- `termination = (1 - discount) * (1 - truncation)` distinguishes true termination from timeout truncation.
- Both `vs` and `advantages` are wrapped in `jax.lax.stop_gradient` before return.

---

## PPO Loss Function

`compute_ppo_loss` in `losses.py` computes three sub-losses and sums them:

[brax/training/agents/ppo/losses.py:103-218]()

**Diagram: compute_ppo_loss**

```mermaid
flowchart TD
    INPUT["params, normalizer_params, data, rng"] --> PA["policy_apply → policy_logits"]
    INPUT --> VA["value_apply → baseline"]
    INPUT --> BV["value_apply(terminal_obs) → bootstrap_value"]
    PA --> GAE["compute_gae → vs, advantages"]
    VA --> GAE
    BV --> GAE
    GAE --> ADV2["normalize_advantage (optional)"]
    PA --> LP["target log_prob from policy_logits + raw_action"]
    LP --> RHO["rho_s = exp(target_log_prob - behaviour_log_prob)"]
    RHO --> SURR["min(rho_s * A, clip(rho_s, 1±eps) * A)"]
    SURR --> PLOSS["policy_loss = -mean(surrogate)"]
    GAE --> VLOSS["v_loss = 0.5 * vf_coef * mean((vs - baseline)^2)"]
    PA --> ENT["entropy_loss = -entropy_cost * mean(H(pi))"]
    PLOSS --> TOTAL["total_loss = policy_loss + v_loss + entropy_loss"]
    VLOSS --> TOTAL
    ENT --> TOTAL
```

Sources: [brax/training/agents/ppo/losses.py:103-218]()

### Value Function Clipping

When `clipping_epsilon_value` is not `None`, the value loss is additionally clipped:

```
v_clipped = old_values + clip(baseline - old_values, ±clipping_epsilon_value)
v_loss = max((vs - baseline)², (vs - v_clipped)²)
```

This requires `compute_value=True` in the inference function so that `value` is stored in `policy_extras`.

[brax/training/agents/ppo/losses.py:187-194]()

### Metrics Returned

`compute_ppo_loss` returns a dict alongside the total loss:

| Key | Description |
|---|---|
| `total_loss` | Sum of all three losses |
| `policy_loss` | Clipped surrogate policy loss |
| `v_loss` | Value function MSE loss (× 0.5 × vf_coefficient) |
| `entropy_loss` | Negative entropy bonus |
| `kl_mean` | Mean KL between old and new distributions (if `NormalDistribution`) |
| `policy_dist_mean_std` | Mean scale of new distribution |

Sources: [brax/training/agents/ppo/losses.py:211-218]()

---

## Networks

### `make_ppo_networks`

[brax/training/agents/ppo/networks.py:79-150]()

Creates a `PPONetworks` instance. Key parameters:

| Parameter | Default | Description |
|---|---|---|
| `policy_hidden_layer_sizes` | `(32,)*4` | Hidden layer sizes for the policy MLP |
| `value_hidden_layer_sizes` | `(256,)*5` | Hidden layer sizes for the value MLP |
| `activation` | `linen.swish` | Activation function for both networks |
| `distribution_type` | `'tanh_normal'` | `'tanh_normal'` → `NormalTanhDistribution`; `'normal'` → `NormalDistribution` |
| `noise_std_type` | `'scalar'` | `'scalar'` → learnable additive std; `'log'` → exp(log_std) |
| `init_noise_std` | `1.0` | Initial value of the std parameter |
| `policy_obs_key` | `'state'` | Key into observation dict for the policy network |
| `value_obs_key` | `'state'` | Key into observation dict for the value network |
| `mean_clip_scale` | `None` | If set, clips mean via soft-sign: `scale * x / (1 + |x|)` |

The policy and value networks can observe different keys, enabling asymmetric actor-critic where the value network sees a `'privileged_state'` key unavailable to the policy.

Sources: [brax/training/agents/ppo/networks.py:79-150]()

### `make_inference_fn`

[brax/training/agents/ppo/networks.py:35-76]()

Returns a `make_policy` callable with signature:

```
make_policy(params: (normalizer_params, policy_params, value_params),
            deterministic: bool = False) → policy_fn
```

Where `policy_fn(observations, key_sample) → (action, extras)`.

`extras` always contains `log_prob`, `raw_action`, and `distribution_params`. When `compute_value=True` (set automatically when `bootstrap_on_timeout=True` or `clipping_epsilon_value is not None`), `extras` also contains `value`.

**Diagram: make_inference_fn Call Chain**

```mermaid
flowchart LR
    MIF["make_inference_fn(ppo_networks, compute_value)"] --> MP["make_policy(params, deterministic)"]
    MP --> PFN["policy(observations, key_sample)"]
    PFN --> PN["policy_network.apply(normalizer_params, policy_params, obs) → logits"]
    PN --> DIST["parametric_action_distribution"]
    DIST --> SMP["sample_no_postprocessing(logits, key)"]
    DIST --> LP2["log_prob(logits, raw_action)"]
    DIST --> PP["postprocess(raw_action) → action"]
    PFN --> VN["value_network.apply (if compute_value) → extras[value]"]
```

Sources: [brax/training/agents/ppo/networks.py:35-76]()

---

## Adaptive KL Learning Rate Schedule

When `learning_rate_schedule='ADAPTIVE_KL'`, the optimizer is wrapped with `optax.inject_hyperparams` and `adaptive_kl_learning_rate` (in `optimizer.py`) adjusts the learning rate each minibatch step based on the observed mean KL divergence against `desired_kl`.

When using adaptive KL, the observation normalizer is updated **after** the SGD steps rather than before, so that the old distribution logits remain valid for KL computation throughout the SGD pass.

[brax/training/agents/ppo/train.py:452-459](), [brax/training/agents/ppo/train.py:503-511](), [brax/training/agents/ppo/train.py:626-633]()

---

## Bootstrap on Timeout

When `bootstrap_on_timeout=True`, environments must set `state.info['time_out'] = 1.0` when truncating an episode due to a time limit. After rollout collection, the training step augments rewards:

```
reward += discounting * time_out * V(s)
```

This corrects the value estimate for episodes that are cut short artificially rather than reaching a natural terminal state.

[brax/training/agents/ppo/train.py:596-606]()

---

## Soft-Sign Mean Clipping

When `mean_clip_scale` is provided to `make_ppo_networks`, the final layer mean outputs are passed through a soft-sign operation rather than being used raw:

```
mean = mean_clip_scale * mean / (1 + |mean|)
```

This bounds the output mean within `(-mean_clip_scale, +mean_clip_scale)` while remaining differentiable everywhere. Implemented in `PolicyModuleWithStd` in `brax/training/networks.py`.

[brax/training/networks.py:349-351]()

---

## Pixel Observations and Augmentation

PPO supports dictionary observations containing `pixels/...` keys. When `augment_pixels=True`, random pixel translations are applied in `sgd_step` via `_random_translate_pixels` before each SGD pass. This is applied to both `observation` and `next_observation` in the batch, with the same spatial shift across the unroll dimension.

Pixel keys are excluded from observation normalization via `_remove_pixels`.

[brax/training/agents/ppo/train.py:140-195](), [brax/training/agents/ppo/train.py:528-538]()

---

## Multi-Process / Multi-Device Support

`training_epoch` is wrapped with `jax.pmap` over `_PMAP_AXIS_NAME = 'i'`. The `TrainingState` is replicated across all local devices via `jax.device_put_replicated`. Gradient aggregation across devices happens inside `gradients.loss_and_pgrad` (which calls `jax.lax.pmean`).

The number of environments per device is `num_envs // device_count`. Replication constraints:

- `num_envs % device_count == 0`
- `batch_size * num_minibatches % num_envs == 0`

At the end of each epoch, `_unpmap` extracts parameters from one shard for evaluation and checkpointing. `pmap.assert_is_replicated` verifies all devices are still in sync after training.

[brax/training/agents/ppo/train.py:357-372](), [brax/training/agents/ppo/train.py:862-870]()

---

## Complete Component Map

**Diagram: PPO Component Relationships**

```mermaid
graph TD
    subgraph "train.py"
        TS["TrainingState"]
        TR["train()"]
        MS["minibatch_step()"]
        SS["sgd_step()"]
        TST["training_step()"]
        TE["training_epoch()"]
        TR --> TE
        TE --> TST
        TST --> SS
        SS --> MS
    end

    subgraph "losses.py"
        NP["PPONetworkParams"]
        GAE["compute_gae()"]
        CPL["compute_ppo_loss()"]
        CPL --> GAE
    end

    subgraph "networks.py"
        PPON["PPONetworks"]
        MPN["make_ppo_networks()"]
        MIF["make_inference_fn()"]
        MPN --> PPON
        MIF --> PPON
    end

    subgraph "optimizer.py"
        LRS["LRSchedule"]
        AKL["adaptive_kl_learning_rate()"]
    end

    subgraph "checkpoint.py"
        SAVE["save()"]
        LOAD["load()"]
        NC["network_config()"]
    end

    subgraph "brax/training"
        ACT["acting.generate_unroll()"]
        GRD["gradients.loss_and_pgrad()"]
        RS["running_statistics.update()"]
        EML["EpisodeMetricsLogger"]
    end

    TR --> MPN
    TR --> MIF
    TS --> NP
    MS --> CPL
    CPL --> PPON
    GRD --> CPL
    MS --> GRD
    TST --> ACT
    TST --> RS
    TR --> LRS
    MS --> AKL
    TR --> SAVE
    TR --> LOAD
    TR --> EML
```

Sources: [brax/training/agents/ppo/train.py:1-871](), [brax/training/agents/ppo/losses.py:1-219](), [brax/training/agents/ppo/networks.py:1-151]()

---

# Page: SAC, ES, ARS, and APG

# SAC, ES, ARS, and APG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/acting.py](brax/training/acting.py)
- [brax/training/agents/apg/networks.py](brax/training/agents/apg/networks.py)
- [brax/training/agents/apg/train.py](brax/training/agents/apg/train.py)
- [brax/training/agents/apg/train_test.py](brax/training/agents/apg/train_test.py)
- [brax/training/agents/ars/networks.py](brax/training/agents/ars/networks.py)
- [brax/training/agents/ars/train.py](brax/training/agents/ars/train.py)
- [brax/training/agents/es/networks.py](brax/training/agents/es/networks.py)
- [brax/training/agents/es/train.py](brax/training/agents/es/train.py)
- [brax/training/agents/sac/networks.py](brax/training/agents/sac/networks.py)
- [brax/training/agents/sac/train.py](brax/training/agents/sac/train.py)
- [brax/training/distribution.py](brax/training/distribution.py)

</details>



This page documents the four additional training algorithms provided by Brax: Soft Actor-Critic (SAC), Evolution Strategies (ES), Augmented Random Search (ARS), and Analytic Policy Gradients (APG). It covers each algorithm's `train()` function signature, `TrainingState` layout, inner training loop structure, and algorithm-specific design choices. For the PPO algorithm, see page [4.2](#4.2). For shared network primitives (`FeedForwardNetwork`, `make_policy_network`, `make_q_network`), see page [4.4](#4.4). For shared infrastructure (`acting.py`, `replay_buffers`, `running_statistics`), see page [4.6](#4.6).

---

## Algorithm Overview

The four algorithms split into two broad categories by their gradient source:

**Perturbation-based (gradient-free):** ES and ARS evaluate a population of perturbed policies and estimate an update direction from fitness scores. Neither requires differentiable simulation.

**Gradient-based:** SAC uses off-policy gradients through sampled transitions stored in a replay buffer. APG differentiates directly through the physics simulation rollout.

**Algorithm-to-File Map**

```mermaid
graph TD
    subgraph "Gradient-Free"
        ES["ES\nbrax/training/agents/es/train.py\nbrax/training/agents/es/networks.py"]
        ARS["ARS\nbrax/training/agents/ars/train.py\nbrax/training/agents/ars/networks.py"]
    end
    subgraph "Gradient-Based"
        SAC["SAC\nbrax/training/agents/sac/train.py\nbrax/training/agents/sac/networks.py"]
        APG["APG\nbrax/training/agents/apg/train.py\nbrax/training/agents/apg/networks.py"]
    end

    ES --> ESNets["ESNetworks\npolicy_network + parametric_action_distribution"]
    ARS --> ARSNets["ARSNetwork\nlinear policy (matrix multiply)"]
    SAC --> SACNets["SACNetworks\npolicy_network + q_network + parametric_action_distribution"]
    APG --> APGNets["APGNetworks\npolicy_network + parametric_action_distribution"]
```

Sources: [brax/training/agents/sac/train.py:1-50](), [brax/training/agents/es/train.py:1-50](), [brax/training/agents/ars/train.py:1-50](), [brax/training/agents/apg/train.py:1-50]()

---

**Comparative Summary**

| Feature | SAC | ES | ARS | APG |
|---|---|---|---|---|
| Gradient source | Off-policy Q-learning | Fitness shaping (no grad) | Fitness ranking (no grad) | Direct `jax.grad` through sim |
| Multi-host (`pmap`) | ✓ | ✗ (single host only) | ✗ (single host only) | ✓ |
| Replay buffer | `UniformSamplingQueue` | None | None | None |
| Optimizer | 3× Adam (`alpha`, `policy`, `q`) | Adam on `policy_params` | No optimizer (direct update) | Adam + `optax.clip` |
| Policy type | `NormalTanhDistribution` | `NormalTanhDistribution` | Linear (matrix multiply) | `NormalTanhDistribution` |
| Key hyperparameter | `tau`, `grad_updates_per_step` | `fitness_shaping`, `l2coeff` | `top_directions`, `step_size` | `horizon_length`, `use_float64` |
| `TrainingState` fields | 10 | 4 | 3 | 3 |

Sources: [brax/training/agents/sac/train.py:53-66](), [brax/training/agents/es/train.py:50-58](), [brax/training/agents/ars/train.py:43-49](), [brax/training/agents/apg/train.py:44-51]()

---

## SAC (Soft Actor-Critic)

SAC is an off-policy actor-critic algorithm based on [Haarnoja et al. 2018](https://arxiv.org/pdf/1812.05905.pdf). It maintains a policy network, twin Q-networks (via a single `q_network` evaluated twice in the loss), a target Q-network, and an adaptive temperature parameter `alpha`.

### TrainingState

`TrainingState` is a Flax struct dataclass defined in [brax/training/agents/sac/train.py:53-66]().

| Field | Type | Purpose |
|---|---|---|
| `policy_optimizer_state` | `optax.OptState` | Adam state for policy network |
| `policy_params` | `Params` | Policy network parameters |
| `q_optimizer_state` | `optax.OptState` | Adam state for Q-network |
| `q_params` | `Params` | Q-network parameters |
| `target_q_params` | `Params` | EMA copy of Q-network for Bellman targets |
| `gradient_steps` | `UInt64` | Count of gradient update steps |
| `env_steps` | `UInt64` | Count of environment steps |
| `alpha_optimizer_state` | `optax.OptState` | Adam state for log-alpha |
| `alpha_params` | `Params` | Log-temperature `log_alpha` (scalar) |
| `normalizer_params` | `RunningStatisticsState` | Running mean/std for observation normalization |

Sources: [brax/training/agents/sac/train.py:53-66]()

### Training Loop Structure

**SAC Training Flow**

```mermaid
flowchart TD
    A["train()"] --> B["_init_training_state()\njax.device_put_replicated to all devices"]
    B --> C["prefill_replay_buffer()\njax.pmap — fills UniformSamplingQueue to min_replay_size"]
    C --> D["training_epoch_with_timing()\nfor num_evals_after_init iterations"]
    D --> E["training_epoch()\njax.pmap axis_name=i"]
    E --> F["jax.lax.scan over num_training_steps_per_epoch"]
    F --> G["training_step()"]
    G --> H["get_experience()\nacting.actor_step → replay_buffer.insert"]
    G --> I["replay_buffer.sample()\nreshape to grad_updates_per_step"]
    I --> J["jax.lax.scan over sgd_step()"]
    J --> K["alpha_update() — alpha_loss"]
    J --> L["critic_update() — critic_loss"]
    J --> M["actor_update() — actor_loss"]
    J --> N["EMA target Q update\nx*(1-tau) + y*tau"]
```

Sources: [brax/training/agents/sac/train.py:266-452]()

### Key Functions

- **`_init_training_state`** [brax/training/agents/sac/train.py:78-115](): Initializes all network parameters and optimizer states, then replicates the entire `TrainingState` across local devices with `jax.device_put_replicated`.
- **`sgd_step`** [brax/training/agents/sac/train.py:266-327](): Executes one full gradient step: updates `alpha`, then `q_params`, then `policy_params`, then soft-updates `target_q_params`.
- **`get_experience`** [brax/training/agents/sac/train.py:329-352](): Calls `acting.actor_step`, updates the running normalizer with `pmap_axis_name`, and inserts the `Transition` into the replay buffer.
- **`prefill_replay_buffer`** [brax/training/agents/sac/train.py:392-421](): Scans over `num_prefill_actor_steps` using a random policy before any gradient updates.
- **`_unpmap`** [brax/training/agents/sac/train.py:69-75](): Extracts the first device's copy of a pmapped value; handles the `jax_pmap_shmap_merge` compatibility path.

### SAC `train()` Parameters

| Parameter | Default | Description |
|---|---|---|
| `num_timesteps` | (required) | Total environment steps budget |
| `episode_length` | (required) | Max steps per episode |
| `num_envs` | `1` | Parallel environments |
| `learning_rate` | `1e-4` | Learning rate for policy and Q networks |
| `discounting` | `0.9` | Discount factor γ |
| `batch_size` | `256` | Transitions per gradient update |
| `tau` | `0.005` | Soft target update coefficient |
| `min_replay_size` | `0` | Steps to prefill before training |
| `max_replay_size` | `num_timesteps` | Replay buffer capacity |
| `grad_updates_per_step` | `1` | Gradient steps per actor step |
| `reward_scaling` | `1.0` | Reward scaling factor |
| `normalize_observations` | `False` | Enable running stats normalization |
| `network_factory` | `make_sac_networks` | Factory for `SACNetworks` |
| `checkpoint_logdir` | `None` | Directory to save checkpoints |
| `restore_checkpoint_path` | `None` | Path to restore from |

Sources: [brax/training/agents/sac/train.py:118-150]()

### SACNetworks

Defined in [brax/training/agents/sac/networks.py:28-121]().

```
SACNetworks
├── policy_network: FeedForwardNetwork   (outputs distribution logits)
├── q_network: FeedForwardNetwork        (obs + action → scalar Q-value)
└── parametric_action_distribution       (NormalTanhDistribution or NormalDistribution)
```

The `make_sac_networks` factory accepts `hidden_layer_sizes` (default `(256, 256)`), `distribution_type` (`'tanh_normal'` or `'normal'`), and optional layer norm flags for both networks. The inference function `make_inference_fn` builds a `make_policy` closure supporting deterministic mode (uses distribution `.mode()`) or stochastic mode (uses `.sample()`).

Sources: [brax/training/agents/sac/networks.py:28-121]()

---

## ES (Evolution Strategies)

ES is a gradient-free algorithm based on [Salimans et al. 2017](https://arxiv.org/pdf/1703.03864.pdf). It evaluates a population of `population_size * 2` policy perturbations (noise + antithetic anti-noise) and estimates a pseudo-gradient from their fitness scores.

### Constraints

ES runs on a **single host only**. If `jax.process_count() > 1`, `train()` raises a `ValueError` immediately [brax/training/agents/es/train.py:113-117]().

### TrainingState

Defined in [brax/training/agents/es/train.py:50-57]().

| Field | Type | Purpose |
|---|---|---|
| `normalizer_params` | `RunningStatisticsState` | Running stats for observation normalization |
| `optimizer_state` | `optax.OptState` | Adam optimizer state |
| `policy_params` | `Params` | Single base policy parameters |
| `num_env_steps` | `UInt64` | Count of environment steps |

### Fitness Shaping

The `FitnessShaping` enum [brax/training/agents/es/train.py:75-78]() selects how raw episode scores are transformed before computing the weight vector:

| Member | Function | Reference |
|---|---|---|
| `ORIGINAL` | Identity (no transformation) | — |
| `CENTERED_RANK` | `centered_rank(x)` — argsort-based normalization to `[-0.5, 0.5]` | Salimans et al. 2017 |
| `WIERSTRA` | `wierstra(x)` — log-rank utility shaping, sums to zero | Wierstra et al. 2014 |

Sources: [brax/training/agents/es/train.py:60-78]()

### Training Loop Structure

**ES Training Flow**

```mermaid
flowchart TD
    A["training_epoch()"] --> B["add_noise(policy_params, key)\nreturns params_with_noise, params_with_anti_noise, noise"]
    B --> C["Concatenate noise+anti-noise\nreshape to (local_devices_to_use, ...)"]
    C --> D["prun_episode(normalizer_params, pparams, keys)\njax.pmap or jax.shard_map"]
    D --> E["run_episode() → jax.lax.scan over run_step()"]
    E --> F["eval_scores: shape (population_size*2,)"]
    F --> G["fitness_shaping.value(weights)"]
    G --> H["Optional center_fitness normalization"]
    H --> I["weights1 - weights2 (antithetic reduction)"]
    I --> J["compute_delta(params, noise, weights)\ndelta = sum(noise*weights)/N - l2coeff*params"]
    J --> K["optimizer.update(delta, optimizer_state)\noptax.apply_updates → new policy_params"]
    K --> L["running_statistics.update(obs, obs_weights)"]
```

Sources: [brax/training/agents/es/train.py:291-380]()

### Key Functions

- **`add_noise`** [brax/training/agents/es/train.py:232-247](): Generates Gaussian noise per parameter tensor using `jax.random.normal`, returns `(params + noise*std, params - noise*std, noise)`.
- **`run_step`** [brax/training/agents/es/train.py:180-205](): Single environment step using a vmapped policy. Accumulates `cumulative_reward` masked by `active_episode` (tracks done flags).
- **`compute_delta`** [brax/training/agents/es/train.py:264-289](): Computes the pseudo-gradient: `sum(noise * weights, axis=0) / population_size - l2coeff * params`, then negated for optimizer convention.
- **`prun_episode`** [brax/training/agents/es/train.py:249-262](): `jax.pmap` or `jax.shard_map` (when `jax_pmap_shmap_merge` is set) of `run_episode`, distributing the population across local devices.

### ES `train()` Parameters

| Parameter | Default | Description |
|---|---|---|
| `population_size` | `128` | Half the number of environments (`num_envs = 2 * population_size`) |
| `perturbation_std` | `0.1` | Standard deviation of Gaussian noise |
| `fitness_shaping` | `FitnessShaping.ORIGINAL` | Fitness transformation method |
| `center_fitness` | `False` | Normalize weights to zero mean, unit std |
| `l2coeff` | `0` | Weight decay coefficient |
| `learning_rate` | `1e-3` | Adam learning rate |
| `normalize_observations` | `False` | Enable running stats normalization |
| `network_factory` | `make_es_networks` | Factory for `ESNetworks` |

Sources: [brax/training/agents/es/train.py:82-109]()

### ESNetworks

Defined in [brax/training/agents/es/networks.py:27-77]().

```
ESNetworks
├── policy_network: FeedForwardNetwork   (4 hidden layers of 32 units, relu)
└── parametric_action_distribution       (NormalTanhDistribution)
```

During training, the policy is evaluated using `jax.vmap(es_network.policy_network.apply, in_axes=(None, 0, 0))` — a single normalizer is shared while separate policy parameter copies are evaluated in parallel [brax/training/agents/es/train.py:176-178]().

Sources: [brax/training/agents/es/networks.py:27-77]()

---

## ARS (Augmented Random Search)

ARS is a derivative-free algorithm based on [Mania et al. 2018](https://arxiv.org/pdf/1803.07055.pdf). It uses a top-k selection step to filter directions before computing the parameter update, distinguishing it from ES.

### Constraints

Like ES, ARS runs on a **single host only** [brax/training/agents/ars/train.py:83-88]().

### TrainingState

Defined in [brax/training/agents/ars/train.py:43-49]().

| Field | Type | Purpose |
|---|---|---|
| `normalizer_params` | `RunningStatisticsState` | Running stats for observation normalization |
| `policy_params` | `Params` | Policy parameters (weight matrix for linear policy) |
| `num_env_steps` | `UInt64` | Count of environment steps |

Note: ARS has **no optimizer state**. Parameter updates are applied directly via arithmetic [brax/training/agents/ars/train.py:270-274]().

### Training Loop Structure

**ARS Training Flow**

```mermaid
flowchart TD
    A["training_epoch()"] --> B["add_noise(policy_params, key)\nreturns params_with_noise, params_with_anti_noise, noise"]
    B --> C["Concatenate + reshape across devices"]
    C --> D["prun_episode (jax.pmap)\nreturns eval_scores, obs, obs_weights"]
    D --> E["reward_plus, reward_minus = jnp.split(eval_scores, 2)"]
    E --> F["reward_max = max(reward_plus, reward_minus)"]
    F --> G["reward_rank = argsort(argsort(-reward_max))"]
    G --> H["reward_weight = reward_rank < top_directions\nbinary mask selecting top-k directions"]
    H --> I["reward_std = std(eval_scores, where=reward_weight_double)"]
    I --> J["noise = sum(noise * weight * (reward_plus - reward_minus), axis=0)"]
    J --> K["policy_params += step_size * noise / (top_directions * reward_std)"]
```

Sources: [brax/training/agents/ars/train.py:209-294]()

### ARS vs ES: Key Differences

| Aspect | ES | ARS |
|---|---|---|
| Optimizer | `optax.adam` | No optimizer; direct `policy_params += ...` |
| Direction selection | All `population_size` directions | Only top `top_directions` by max(r+, r-) |
| Fitness transformation | Pluggable `FitnessShaping` enum | Implicit: `(reward_plus - reward_minus)` scaled by `reward_std` |
| Policy architecture | MLP (4 × 32, relu) | Linear: `jnp.matmul(obs, policy_params)` |
| Reward shift | No | Yes: `reward_shift` subtracted per step |

Sources: [brax/training/agents/ars/train.py:79-294](), [brax/training/agents/ars/networks.py:23-40]()

### ARSNetwork

Defined in [brax/training/agents/ars/networks.py:23-40]().

`ARSNetwork` is a type alias for `FeedForwardNetwork`. The `make_policy_network` factory builds a linear policy:
- `init`: returns `jnp.zeros((observation_size, action_size))`
- `apply`: computes `jnp.matmul(preprocessed_obs, policy_params)`

This is intentionally a **linear policy** — ARS was originally evaluated on linear models.

### ARS `train()` Parameters

| Parameter | Default | Description |
|---|---|---|
| `number_of_directions` | `60` | Total perturbation directions (half `num_envs`) |
| `top_directions` | `20` | Directions used in update (capped at `number_of_directions`) |
| `step_size` | `0.015` | Step size (replaces learning rate) |
| `exploration_noise_std` | `0.025` | Gaussian noise standard deviation |
| `reward_shift` | `0.0` | Constant subtracted from each step reward |
| `normalize_observations` | `False` | Enable running stats normalization |
| `network_factory` | `make_policy_network` | Factory for `ARSNetwork` |

Sources: [brax/training/agents/ars/train.py:52-78]()

---

## APG (Analytic Policy Gradients)

APG computes policy gradients by differentiating directly through the physics simulation — it requires a differentiable backend (e.g., MJX or the generalized pipeline). The simulation must support `jax.grad` through its `step` function.

### TrainingState

Defined in [brax/training/agents/apg/train.py:44-51]().

| Field | Type | Purpose |
|---|---|---|
| `optimizer_state` | `optax.OptState` | Adam + clip optimizer state |
| `normalizer_params` | `RunningStatisticsState` | Running stats for observation normalization |
| `policy_params` | `Params` | Policy network parameters |

### Training Loop Structure

**APG Gradient Flow**

```mermaid
flowchart TD
    A["training_epoch()\njax.pmap axis_name=i"] --> B["jax.lax.scan over minibatch_step()\nupdates_per_epoch steps"]
    B --> C["loss_grad(policy_params, normalizer_params, env_state, key)\njax.grad of loss()"]
    C --> D["loss()\njax.lax.scan over env_step()\nhorizon_length // action_repeat steps"]
    D --> E["env_step()\npolicy(obs) → env.step(state, action)"]
    E --> F["returns -mean(rewards) + aux (obs, state_h)"]
    F --> G["clip_by_global_norm(grad)\nmax_gradient_norm clipping"]
    G --> H["jax.lax.pmean(grad, axis_name=i)\nsynchronize across devices"]
    H --> I["optimizer.update → optax.apply_updates"]
    I --> J["running_statistics.update(obs)"]
    J --> K["carry state_h → next minibatch_step (continuing rollout)"]
```

Sources: [brax/training/agents/apg/train.py:175-270]()

### Key Design Choices

**Truncated Backpropagation Through Time (TBPTT):** The `loss` function scans over `horizon_length // action_repeat` steps. The terminal state `state_h` is passed as carry into the next `minibatch_step`, so consecutive gradient windows chain together as one long trajectory [brax/training/agents/apg/train.py:187-195]().

**`scramble_times`** [brax/training/agents/apg/train.py:162-173](): Before training begins, episode step counters are randomized uniformly over `[0, episode_length]`. This ensures environments are at diverse points in their episode, avoiding synchronous resets that could bias gradient estimates.

**Optimizer:** `optax.chain(optax.clip(1.0), optax.adam(...))` — gradient clipping is applied before Adam, not after [brax/training/agents/apg/train.py:157-160]().

**`use_float64`** [brax/training/agents/apg/train.py:305-306](): When `True`, the running statistics state is initialized with `float64` dtype. This is useful when gradient precision through long rollouts matters.

**`use_schedule`** [brax/training/agents/apg/train.py:152-155](): When `True`, wraps `learning_rate` in `optax.exponential_decay` with `decay_rate=schedule_decay` (default 0.997), decaying every gradient step.

### APG `train()` Parameters

| Parameter | Default | Description |
|---|---|---|
| `episode_length` | (required) | Episode length for rollouts and eval |
| `policy_updates` | (required) | Total number of gradient update steps |
| `horizon_length` | `32` | Steps per TBPTT window |
| `num_envs` | `1` | Parallel environments |
| `learning_rate` | `1e-4` | Initial Adam learning rate |
| `adam_b` | `(0.7, 0.95)` | Adam β₁ and β₂ |
| `use_schedule` | `True` | Exponential LR decay |
| `schedule_decay` | `0.997` | Decay rate per update step |
| `max_gradient_norm` | `1e9` | Gradient norm clipping threshold |
| `use_float64` | `False` | Use float64 for normalizer |
| `normalize_observations` | `False` | Enable running stats normalization |
| `network_factory` | `make_apg_networks` | Factory for `APGNetworks` |

Sources: [brax/training/agents/apg/train.py:57-86]()

### APGNetworks

Defined in [brax/training/agents/apg/networks.py:27-82]().

```
APGNetworks
├── policy_network: FeedForwardNetwork   (4 hidden layers of 32 units, elu, layer_norm=True)
└── parametric_action_distribution       (NormalTanhDistribution, var_scale=0.1)
```

The reduced `var_scale=0.1` (vs ES's default 1.0) produces tighter initial action distributions, which aids gradient signal in differentiable rollouts.

Sources: [brax/training/agents/apg/networks.py:58-82]()

---

## Multi-Host and Device Distribution

The table below summarizes how each algorithm distributes work across devices:

| Algorithm | Multi-host | Mechanism | State replication |
|---|---|---|---|
| SAC | ✓ | `jax.pmap` with `axis_name='i'` | `jax.device_put_replicated` in `_init_training_state` |
| ES | ✗ | `jax.pmap` or `jax.shard_map` (single process) | Parameters reshaped per device inline |
| ARS | ✗ | `jax.pmap` (single process) | Parameters reshaped per device inline |
| APG | ✓ | `jax.pmap` with `axis_name='i'` | `jax.device_put_replicated` before training |

SAC and APG both call `pmap.assert_is_replicated(training_state)` and `pmap.synchronize_hosts()` before returning [brax/training/agents/sac/train.py:617-620](), [brax/training/agents/apg/train.py:390-394]().

Sources: [brax/training/agents/sac/train.py:450-452](), [brax/training/agents/apg/train.py:272](), [brax/training/agents/es/train.py:249-262](), [brax/training/agents/ars/train.py:207]()

---

## Common Return Signature

All four `train()` functions return the same three-tuple:

```python
(make_policy, params, metrics)
```

- `make_policy`: Callable from `InferenceParams → Policy`, constructed by the agent's `make_inference_fn`.
- `params`: `(normalizer_params, policy_params)` tuple. For SAC, both are extracted from the first device via `_unpmap`.
- `metrics`: Dictionary of the last evaluation metrics.

This is consistent with the PPO interface and allows the `learner.py` CLI to dispatch uniformly to all agents. See page [4.1](#4.1) for how `learner.py` uses this return value.

Sources: [brax/training/agents/sac/train.py:611-621](), [brax/training/agents/es/train.py:472-474](), [brax/training/agents/ars/train.py:376-378](), [brax/training/agents/apg/train.py:391-395]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/agents/apg/networks.py](brax/training/agents/apg/networks.py)
- [brax/training/agents/apg/train_test.py](brax/training/agents/apg/train_test.py)
- [brax/training/agents/ars/networks.py](brax/training/agents/ars/networks.py)
- [brax/training/agents/es/networks.py](brax/training/agents/es/networks.py)
- [brax/training/agents/ppo/losses.py](brax/training/agents/ppo/losses.py)
- [brax/training/agents/ppo/networks.py](brax/training/agents/ppo/networks.py)
- [brax/training/agents/ppo/train.py](brax/training/agents/ppo/train.py)
- [brax/training/agents/ppo/train_test.py](brax/training/agents/ppo/train_test.py)
- [brax/training/agents/sac/networks.py](brax/training/agents/sac/networks.py)
- [brax/training/distribution.py](brax/training/distribution.py)
- [brax/training/networks.py](brax/training/networks.py)
- [brax/training/spectral_norm.py](brax/training/spectral_norm.py)
- [docs/release-notes/next-release.md](docs/release-notes/next-release.md)

</details>



## Purpose and Scope

This document covers the neural network architectures and factory systems used in Brax's reinforcement learning training framework. The network system provides modular, configurable neural network components that can handle different observation types (state vectors, images, latents) and integrate with various RL algorithms (PPO, SAC, ES, ARS). 

For information about the training algorithms that use these networks, see [Training Algorithms](#4.1). For behavior cloning networks, see [Behavior Cloning](#4.3).

## Core Network Components

Brax provides several fundamental network modules built on Flax/Linen that serve as building blocks for RL policies and value functions.

```mermaid
graph TB
    FFN["FeedForwardNetwork<br/>dataclass"]
    MLP["MLP<br/>Multi-Layer Perceptron"]
    SNMLP["SNMLP<br/>Spectral Normalized MLP"]
    CNN["CNN<br/>Convolutional Network"]
    VisionMLP["VisionMLP<br/>CNN + MLP Pipeline"]
    MLPHead["MLPHead<br/>Latent Processing"]
    
    FFN --> MLP
    FFN --> SNMLP
    FFN --> CNN
    FFN --> VisionMLP
    FFN --> MLPHead
    
    VisionMLP --> CNN
    VisionMLP --> MLP
    MLPHead --> MLP
```

### FeedForwardNetwork Wrapper

The `FeedForwardNetwork` dataclass provides a consistent interface for all network types:

| Field | Type | Description |
|-------|------|-------------|
| `init` | `Callable` | Parameter initialization function |
| `apply` | `Callable` | Forward pass function |

This wrapper abstracts the differences between various network architectures and provides a uniform API for training algorithms.

### Basic Network Modules

**MLP (Multi-Layer Perceptron)**
- Configurable layer sizes, activation functions, and normalization
- Supports optional layer normalization and bias terms
- Used as the foundation for most policy and value networks

**SNMLP (Spectral Normalized MLP)**  
- MLP with spectral normalization for improved training stability
- Uses power iteration to approximate singular values
- Primarily used in advanced training scenarios

**CNN (Convolutional Neural Network)**
- Configurable filters, kernel sizes, and strides
- Processes image observations in HWC format
- Foundation for vision-based RL tasks

Sources: [brax/training/networks.py:33-131](), [brax/training/spectral_norm.py:57-142]()

## Network Factory System

Brax uses factory functions to create standardized networks for different RL components. The factory system handles observation preprocessing, parameter sizing, and network configuration.

```mermaid
graph TD
    ObsInput["Observation Input"]
    PolicyFactory["make_policy_network()"]
    ValueFactory["make_value_network()"]
    QFactory["make_q_network()"]
    
    StateObs["State Observations<br/>(flat arrays)"]
    VisionObs["Vision Observations<br/>(pixel dictionaries)"]
    LatentObs["Latent Observations<br/>(processed features)"]
    
    PolicyNet["Policy Network<br/>(action parameters)"]
    ValueNet["Value Network<br/>(state values)"]
    QNet["Q-Network<br/>(action values)"]
    
    ObsInput --> StateObs
    ObsInput --> VisionObs
    ObsInput --> LatentObs
    
    StateObs --> PolicyFactory
    StateObs --> ValueFactory
    StateObs --> QFactory
    
    VisionObs --> "make_policy_network_vision()"
    VisionObs --> "make_value_network_vision()"
    
    LatentObs --> "make_policy_network_latents()"
    
    PolicyFactory --> PolicyNet
    ValueFactory --> ValueNet
    QFactory --> QNet
```

### State-Based Networks

For standard state vector observations, the factory functions create MLP-based networks:

- `make_policy_network()` - Creates policy networks that output action distribution parameters
- `make_value_network()` - Creates value networks that estimate state values  
- `make_q_network()` - Creates Q-networks with multiple critics for action-value estimation

### Vision-Based Networks

For pixel observations, specialized factories create CNN+MLP architectures:

- `make_policy_network_vision()` - Policy networks with CNN backbone
- `make_value_network_vision()` - Value networks with CNN backbone
- Uses Nature CNN architecture (32→64→64 filters, 8×8→4×4→3×3 kernels)

### Latent-Based Networks

For pre-processed latent features:

- `make_policy_network_latents()` - Uses `MLPHead` to process multiple latent streams
- Handles dictionary observations with `latent_*` keys
- Combines latent features with proprioceptive state information

Sources: [brax/training/networks.py:228-521]()

## Observation Type Support

Brax networks support multiple observation formats to handle different sensory modalities and data structures.

```mermaid
graph LR
    subgraph "Observation Types"
        FlatObs["Flat Array<br/>jnp.ndarray"]
        DictObs["Dictionary<br/>Mapping[str, Array]"]
    end
    
    subgraph "Dictionary Keys"
        StateKey["'state'<br/>Proprioceptive data"]
        PixelKey["'pixels/*'<br/>Image observations"]
        LatentKey["'latent_*'<br/>Processed features"]
        PrivilegedKey["'privileged_state'<br/>Additional info"]
    end
    
    subgraph "Network Architectures"
        StandardMLP["Standard MLP"]
        VisionCNN["CNN + MLP"]
        LatentMLP["Latent MLP Head"]
    end
    
    FlatObs --> StandardMLP
    DictObs --> StateKey
    DictObs --> PixelKey
    DictObs --> LatentKey
    DictObs --> PrivilegedKey
    
    StateKey --> StandardMLP
    PixelKey --> VisionCNN
    LatentKey --> LatentMLP
```

### Observation Processing

The network factories integrate with observation preprocessing:

| Component | Function | Purpose |
|-----------|----------|---------|
| `preprocess_observations_fn` | Normalizes observations | Running statistics normalization |
| `normalizer_select()` | Selects observation subset | Multi-modal observation handling |
| `obs_key` parameter | Specifies observation field | Dictionary observation routing |

### Multi-Modal Support

Networks can process multiple observation modalities simultaneously:
- State + pixels for visuomotor control
- Multiple camera views via `pixels/view_*` keys
- Latent features from different encoders via `latent_*` keys
- Privileged information for asymmetric actor-critic

Sources: [brax/training/networks.py:223-226](), [brax/envs/fast.py:26-42]()

## Algorithm-Specific Networks

Different RL algorithms require specialized network configurations and interfaces.

```mermaid
graph TB
    subgraph "Algorithm Networks"
        SACNets["SACNetworks"]
        ESNets["ESNetworks"] 
        ARSNets["ARSNetwork"]
        PPONets["PPO Networks"]
    end
    
    subgraph "Network Components"
        PolicyNet["policy_network"]
        QNet["q_network"]
        ActionDist["parametric_action_distribution"]
    end
    
    subgraph "Core Networks"
        CorePolicy["make_policy_network()"]
        CoreValue["make_value_network()"] 
        CoreQ["make_q_network()"]
    end
    
    SACNets --> PolicyNet
    SACNets --> QNet
    SACNets --> ActionDist
    
    ESNets --> PolicyNet
    ESNets --> ActionDist
    
    ARSNets --> PolicyNet
    
    PolicyNet --> CorePolicy
    QNet --> CoreQ
    PPONets --> CorePolicy
    PPONets --> CoreValue
```

### SAC Networks

SAC uses both policy and Q-networks with specific distribution handling:

```python
@flax.struct.dataclass
class SACNetworks:
  policy_network: networks.FeedForwardNetwork
  q_network: networks.FeedForwardNetwork  
  parametric_action_distribution: distribution.ParametricDistribution
```

- Q-network supports multiple critics (default: 2)
- Uses `NormalTanhDistribution` for continuous action spaces
- Includes observation preprocessing integration

### ES Networks

Evolution Strategies uses policy-only networks:

```python
@flax.struct.dataclass  
class ESNetworks:
  policy_network: networks.FeedForwardNetwork
  parametric_action_distribution: distribution.ParametricDistribution
```

- Simpler architecture with 4×32 hidden layers by default
- No value function required for ES algorithm

### ARS Networks

Augmented Random Search uses linear policy networks:

- Direct matrix multiplication: `jnp.matmul(obs, policy_params)`
- No hidden layers or activation functions
- Minimal parameter count for efficient perturbation

Sources: [brax/training/agents/sac/networks.py:27-92](), [brax/training/agents/es/networks.py:27-77](), [brax/training/agents/ars/networks.py:24-55]()

## Integration with Training System

The network architecture integrates with Brax's training infrastructure through standardized interfaces and parameter management.

```mermaid
graph TD
    subgraph "Training Loop"
        TrainStep["Training Step"]
        PolicyUpdate["Policy Update"]
        ValueUpdate["Value Update"]
    end
    
    subgraph "Network Interface"
        MakeInference["make_inference_fn()"]
        PolicyFn["Policy Function"]
        NetworkParams["Network Parameters"]
    end
    
    subgraph "Parameter Management"
        ParamInit["Parameter Initialization"]
        ParamUpdate["Parameter Updates"]
        Checkpoint["Checkpointing"]
    end
    
    TrainStep --> PolicyUpdate
    TrainStep --> ValueUpdate
    
    PolicyUpdate --> MakeInference
    ValueUpdate --> MakeInference
    
    MakeInference --> PolicyFn
    PolicyFn --> NetworkParams
    
    NetworkParams --> ParamInit
    NetworkParams --> ParamUpdate
    NetworkParams --> Checkpoint
```

### Inference Functions

Each algorithm provides inference functions that convert trained parameters into executable policies:

- `make_inference_fn()` creates policy functions from network parameters
- Handles deterministic vs stochastic action selection
- Integrates observation preprocessing and action distribution sampling

### Parameter Structure

Network parameters follow Flax conventions:
- Nested dictionaries with layer names as keys
- Separate parameter trees for different network components
- Compatible with JAX transformations (jit, vmap, pmap)

### Running Statistics

Networks integrate with running statistics for observation normalization:
- `running_statistics.RunningStatisticsState` maintains mean/variance
- `normalizer_select()` handles multi-modal observations
- Statistics updated during training for stable learning

Sources: [brax/training/networks.py:392-401](), [brax/training/agents/ppo/train_test.py:122-149]()

---

# Page: Behavior Cloning

# Behavior Cloning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/agents/bc/__init__.py](brax/training/agents/bc/__init__.py)
- [brax/training/agents/bc/checkpoint.py](brax/training/agents/bc/checkpoint.py)
- [brax/training/agents/bc/losses.py](brax/training/agents/bc/losses.py)
- [brax/training/agents/bc/networks.py](brax/training/agents/bc/networks.py)
- [brax/training/agents/bc/train.py](brax/training/agents/bc/train.py)
- [brax/training/agents/bc/train_test.py](brax/training/agents/bc/train_test.py)

</details>



## Purpose and Scope

The Behavior Cloning system in Brax implements imitation learning through the DAgger (Dataset Aggregation) algorithm. This system allows training policies to mimic expert demonstrations by iteratively collecting data and performing supervised learning. The implementation supports both standard state observations and pixel-based observations with augmentation.

For information about other reinforcement learning algorithms in Brax, see [Training Algorithms](#4.1). For neural network architectures used across different RL methods, see [Neural Network Architecture](#4.2).

## System Architecture

The BC system is organized around several key components that work together to implement the DAgger training pipeline:

```mermaid
graph TD
    subgraph "Core BC Components"
        TRAIN["`train`<br/>brax.training.agents.bc.train"]
        NETWORKS["`BCNetworks`<br/>brax.training.agents.bc.networks"]
        LOSSES["`bc_loss`<br/>brax.training.agents.bc.losses"]
        CHECKPOINT["`checkpoint`<br/>brax.training.agents.bc.checkpoint"]
    end
    
    subgraph "Training Infrastructure"
        TEACHER["`teacher_inference_fn`<br/>Expert Policy"]
        OPTIMIZER["`optax.adam`<br/>Parameter Optimization"]
        NORMALIZER["`running_statistics`<br/>Observation Normalization"]
    end
    
    subgraph "Data Collection"
        COLLECT["`collect_data`<br/>DAgger Data Collection"]
        UNROLL["`collect_unroll`<br/>Trajectory Generation"]
        AUGMENT["`_random_crop`<br/>Image Augmentation"]
    end
    
    subgraph "Network Components"
        POLICY_NET["`policy_network`<br/>FeedForwardNetwork"]
        ACTION_DIST["`parametric_action_distribution`<br/>NormalTanhDistribution"]
        INFERENCE["`make_inference_fn`<br/>Policy Inference"]
    end
    
    TRAIN --> NETWORKS
    TRAIN --> LOSSES
    TRAIN --> COLLECT
    TRAIN --> TEACHER
    TRAIN --> OPTIMIZER
    TRAIN --> NORMALIZER
    
    NETWORKS --> POLICY_NET
    NETWORKS --> ACTION_DIST
    NETWORKS --> INFERENCE
    
    COLLECT --> UNROLL
    COLLECT --> AUGMENT
    
    LOSSES --> INFERENCE
    CHECKPOINT --> NETWORKS
```

**BC Training State Management**

The system maintains training state through the `TrainingState` dataclass:

```mermaid
graph LR
    subgraph "TrainingState Components"
        PARAMS["`params`<br/>Network Parameters"]
        OPTIMIZER_STATE["`optimizer_state`<br/>optax.OptState"]
        NORMALIZER_PARAMS["`normalizer_params`<br/>RunningStatisticsState"]
        DAGGER_STEP["`dagger_step`<br/>Current Iteration"]
    end
    
    PARAMS --> UPDATE["`gradient_update_fn`<br/>Parameter Updates"]
    OPTIMIZER_STATE --> UPDATE
    NORMALIZER_PARAMS --> NORMALIZE["`normalize`<br/>Observation Processing"]
    DAGGER_STEP --> BETA["`dagger_beta_fn`<br/>Teacher/Student Mix"]
```

Sources: [brax/training/agents/bc/train.py:59-70](), [brax/training/agents/bc/networks.py:28-32]()

## DAgger Training Process

The core training algorithm implements DAgger (Dataset Aggregation) which iteratively collects data and trains the student policy:

```mermaid
sequenceDiagram
    participant T as "teacher_inference_fn"
    participant S as "Student Policy"
    participant E as "Environment"
    participant L as "bc_loss"
    
    loop "dagger_steps iterations"
        Note over T,S: "Data Collection Phase"
        T->>E: "Generate expert actions"
        S->>E: "Generate student actions"
        Note over E: "Mix actions based on dagger_beta_fn"
        E-->>S: "Collect trajectory data"
        
        Note over S,L: "Supervised Learning Phase"
        loop "epochs"
            S->>T: "Query teacher on collected observations"
            T-->>S: "Return expert actions"
            S->>L: "Compute BC loss against expert"
            L-->>S: "Update parameters via gradient"
        end
    end
```

**Key Training Functions:**

- `dagger_step`: Executes one complete DAgger iteration including data collection and policy training
- `collect_data`: Gathers trajectories using teacher/student action mixing controlled by `beta` parameter  
- `fit_student`: Performs supervised learning epochs on collected data
- `dagger_beta_fn`: Controls probability of using teacher actions (defaults to teacher-only on first iteration)

Sources: [brax/training/agents/bc/train.py:363-393](), [brax/training/agents/bc/train.py:270-295](), [brax/training/agents/bc/train.py:307-362]()

## Network Architecture

The BC system uses a policy-only architecture focused on action prediction:

```mermaid
graph TD
    subgraph "BCNetworks Structure"
        POLICY_NET["`policy_network`<br/>FeedForwardNetwork"]
        PARAM_DIST["`parametric_action_distribution`<br/>NormalTanhDistribution"]
    end
    
    subgraph "Network Creation"
        FACTORY["`make_bc_networks`<br/>Network Factory"]
        VISION_CHECK{"`vision/latent_vision`<br/>Observation Type"}
    end
    
    subgraph "Network Types"
        STANDARD["`make_policy_network`<br/>Standard Observations"]
        VISION_NET["`make_policy_network_vision`<br/>Pixel Observations"]
        LATENT_NET["`make_policy_network_latents`<br/>Latent Observations"]
    end
    
    FACTORY --> VISION_CHECK
    VISION_CHECK -->|"vision=True"| VISION_NET
    VISION_CHECK -->|"latent_vision=True"| LATENT_NET
    VISION_CHECK -->|"else"| STANDARD
    
    STANDARD --> POLICY_NET
    VISION_NET --> POLICY_NET
    LATENT_NET --> POLICY_NET
    
    POLICY_NET --> PARAM_DIST
```

**Inference Function Creation:**

The `make_inference_fn` creates deterministic policy inference functions that return actions and metadata:

```mermaid
graph LR
    MAKE_INFERENCE["`make_inference_fn`"] --> POLICY_FUNC["`policy function`"]
    POLICY_FUNC --> LOGITS["`policy_network.apply`<br/>Raw Action Logits"]
    LOGITS --> ACTION_DIST["`create_dist`<br/>Action Distribution"]
    ACTION_DIST --> ACTION["`action (mode or loc)`"]
    ACTION_DIST --> METADATA["`{'loc', 'scale'}`<br/>Distribution Parameters"]
```

Sources: [brax/training/agents/bc/networks.py:74-112](), [brax/training/agents/bc/networks.py:39-71]()

## Data Collection and Processing

The system implements sophisticated data collection with support for pixel augmentation and observation normalization:

**Trajectory Collection Flow:**

```mermaid
graph TD
    COLLECT_DATA["`collect_data`<br/>Main Collection Function"] --> COLLECT_UNROLL["`collect_unroll`<br/>Generate Trajectories"]
    
    subgraph "Action Selection"
        BETA_SAMPLE["`jax.random.bernoulli`<br/>Teacher/Student Choice"]
        TEACHER_ACTION["`teacher_inference_fn`"]
        STUDENT_ACTION["`student_inference_fn`"]
        WHERE_SELECT["`jp.where`<br/>Action Selection"]
    end
    
    subgraph "Environment Interaction"
        ENV_STEP["`env.step`<br/>Environment Update"]
        OBS_REWARD["`(obs, reward)`<br/>Collect Data"]
    end
    
    COLLECT_UNROLL --> BETA_SAMPLE
    BETA_SAMPLE --> TEACHER_ACTION
    BETA_SAMPLE --> STUDENT_ACTION
    TEACHER_ACTION --> WHERE_SELECT
    STUDENT_ACTION --> WHERE_SELECT
    WHERE_SELECT --> ENV_STEP
    ENV_STEP --> OBS_REWARD
```

**Data Processing Pipeline:**

```mermaid
graph LR
    RAW_DATA["`raw_data`<br/>E x T x obs_dim"] --> COMBINE["`combine_batch_axes`<br/>Flatten to (E*T) x obs_dim"]
    COMBINE --> AUGMENT{"`augment_pixels`<br/>Image Augmentation?"}
    AUGMENT -->|"Yes"| CROP["`_random_crop`<br/>Random Crop Augmentation"]
    AUGMENT -->|"No"| SHUFFLE["`jax.random.permutation`<br/>Data Shuffling"]
    CROP --> SHUFFLE
    SHUFFLE --> MINIBATCH["`Minibatch Creation`<br/>Split into batch_size chunks"]
```

Sources: [brax/training/agents/bc/train.py:240-295](), [brax/training/agents/bc/train.py:40-56](), [brax/training/agents/bc/train.py:297-305]()

## Loss Function and Optimization

The BC system uses a simple L2 loss with tanh squashing for stable training:

**Loss Computation:**

```mermaid
graph TD
    BC_LOSS["`bc_loss`<br/>Main Loss Function"] --> POLICY_CALL["`policy(observations)`"]
    POLICY_CALL --> ACTION_EXTRAS["`action_extras['loc']`<br/>Student Action Logits"]
    
    TEACHER_CALL["`teacher_inference_fn`"] --> TEACHER_EXTRAS["`teacher_action_extras['loc']`<br/>Expert Action Logits"]
    
    ACTION_EXTRAS --> TANH_STUDENT["`jp.tanh`<br/>Squash Student Actions"]
    TEACHER_EXTRAS --> TANH_TEACHER["`jp.tanh`<br/>Squash Teacher Actions"]
    
    TANH_STUDENT --> MSE["`(student - teacher)^2`<br/>Mean Squared Error"]
    TANH_TEACHER --> MSE
    
    MSE --> MEAN_LOSS["`mean()`<br/>Final Loss Value"]
```

**Gradient Update Process:**

The system uses JAX's optimization framework with Adam optimizer:

```mermaid
graph LR
    GRADIENT_FN["`gradient_update_fn`<br/>JAX Gradient Function"] --> LOSS_GRAD["`loss_fn + grad`"]
    LOSS_GRAD --> ADAM["`optax.adam`<br/>Parameter Updates"]
    ADAM --> NEW_PARAMS["`Updated Parameters`"]
    NEW_PARAMS --> METRICS["`Loss Metrics`<br/>{'actor_loss', 'mse_loss'}"]
```

Sources: [brax/training/agents/bc/losses.py:25-45](), [brax/training/agents/bc/train.py:227-231]()

## Checkpointing and Evaluation

The BC system provides comprehensive model persistence and evaluation capabilities:

**Checkpoint Management:**

```mermaid
graph TD
    subgraph "Checkpoint Operations"
        SAVE["`checkpoint.save`<br/>Save Model State"]
        LOAD["`checkpoint.load`<br/>Load Model State"]
        LOAD_POLICY["`checkpoint.load_policy`<br/>Load Inference Function"]
    end
    
    subgraph "Configuration"
        NETWORK_CONFIG["`network_config`<br/>Network Metadata"]
        CONFIG_FNAME["`bc_network_config.json`<br/>Config File Name"]
    end
    
    subgraph "Saved Components"
        PARAMS["`params`<br/>Network Parameters"]
        NORMALIZER["`normalizer_params`<br/>Statistics State"]
        STEP_COUNT["`dagger_step`<br/>Training Progress"]
    end
    
    SAVE --> PARAMS
    SAVE --> NORMALIZER
    SAVE --> STEP_COUNT
    SAVE --> NETWORK_CONFIG
    NETWORK_CONFIG --> CONFIG_FNAME
    
    LOAD_POLICY --> LOAD
    LOAD_POLICY --> NETWORK_CONFIG
```

**Evaluation Pipeline:**

The system integrates with Brax's evaluation infrastructure for policy assessment:

```mermaid
graph LR
    EVALUATOR["`acting.Evaluator`<br/>Policy Evaluation"] --> EVAL_ENV["`eval_env`<br/>Evaluation Environment"]
    EVALUATOR --> MAKE_POLICY["`make_policy`<br/>Inference Function"]
    EVALUATOR --> RUN_EVAL["`run_evaluation`<br/>Execute Episodes"]
    RUN_EVAL --> METRICS["`eval_metrics`<br/>Performance Results"]
    METRICS --> PROGRESS_FN["`progress_fn`<br/>User Callback"]
```

Sources: [brax/training/agents/bc/checkpoint.py:28-89](), [brax/training/agents/bc/train.py:413-425](), [brax/training/agents/bc/train.py:394-412]()

# Behavior Cloning

The Behavior Cloning (BC) system in Brax implements imitation learning through the DAgger (Dataset Aggregation) algorithm. This system trains policies to mimic expert demonstrations by iteratively collecting data from environment interactions and performing supervised learning on the collected trajectories.

For information about other reinforcement learning algorithms, see [Training Algorithms](#4.1). For neural network architectures used across different methods, see [Neural Network Architecture](#4.2).

## System Overview

The BC implementation consists of several interconnected modules that handle network creation, training orchestration, data collection, and model persistence:

```mermaid
graph TB
    subgraph "Core Components"
        TRAIN["`train`<br/>Main Training Loop"]
        NETWORKS["`BCNetworks`<br/>Policy Network Container"]
        LOSSES["`bc_loss`<br/>L2 Loss Function"]
        CHECKPOINT["`checkpoint`<br/>Model Persistence"]
    end
    
    subgraph "Data Pipeline"
        COLLECT["`collect_data`<br/>DAgger Data Collection"]
        TEACHER["`teacher_inference_fn`<br/>Expert Policy"]
        AUGMENT["`_random_crop`<br/>Image Augmentation"]
    end
    
    subgraph "Optimization"
        GRADIENT["`gradient_update_fn`<br/>Parameter Updates"]
        NORMALIZER["`running_statistics`<br/>Observation Normalization"]
        OPTIMIZER["`optax.adam`<br/>Adam Optimizer"]
    end
    
    TRAIN --> NETWORKS
    TRAIN --> LOSSES
    TRAIN --> COLLECT
    TRAIN --> GRADIENT
    
    COLLECT --> TEACHER
    COLLECT --> AUGMENT
    
    GRADIENT --> NORMALIZER
    GRADIENT --> OPTIMIZER
    
    NETWORKS --> CHECKPOINT
    LOSSES --> NETWORKS
```

Sources: [brax/training/agents/bc/train.py:75-454](), [brax/training/agents/bc/networks.py:28-112]()

## DAgger Training Algorithm

The core training process implements the DAgger algorithm, which alternates between data collection using a mixture of teacher and student actions, followed by supervised learning epochs:

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant TEACHER as "teacher_inference_fn"
    participant STUDENT as "Student Policy"
    participant LOSS as "bc_loss"
    
    loop "dagger_steps"
        Note over ENV,STUDENT: "Data Collection Phase"
        ENV->>TEACHER: "Current observations"
        ENV->>STUDENT: "Current observations"
        Note over TEACHER,STUDENT: "Mix actions based on dagger_beta_fn"
        ENV-->>STUDENT: "Trajectory data (obs, rewards)"
        
        Note over STUDENT,LOSS: "Supervised Learning Phase"
        loop "epochs"
            STUDENT->>TEACHER: "Query expert on observations"
            TEACHER-->>STUDENT: "Expert action distributions"
            STUDENT->>LOSS: "Compute L2 loss vs expert"
            LOSS-->>STUDENT: "Gradient updates"
        end
        
        Note over STUDENT: "Update dagger_step counter"
    end
```

The `dagger_step` function orchestrates each iteration:

- Calls `collect_data` to gather trajectories using `dagger_beta_fn` to mix teacher/student actions
- Updates observation normalizer with collected data
- Calls `fit_student` to perform supervised learning epochs
- Returns updated training state and metrics

Sources: [brax/training/agents/bc/train.py:363-393](), [brax/training/agents/bc/train.py:270-295]()

## Network Architecture

The BC system uses a policy-only architecture encapsulated in the `BCNetworks` dataclass:

```mermaid
graph TD
    subgraph "BCNetworks Components"
        POLICY["`policy_network`<br/>FeedForwardNetwork"]
        DISTRIBUTION["`parametric_action_distribution`<br/>NormalTanhDistribution"]
    end
    
    subgraph "Network Factory"
        FACTORY["`make_bc_networks`"]
        OBS_TYPE{"`Observation Type`"}
    end
    
    subgraph "Network Variants"
        STANDARD["`make_policy_network`<br/>State Observations"]
        VISION["`make_policy_network_vision`<br/>Pixel Observations"]
        LATENT["`make_policy_network_latents`<br/>Latent Observations"]
    end
    
    FACTORY --> OBS_TYPE
    OBS_TYPE -->|"vision=False, latent_vision=False"| STANDARD
    OBS_TYPE -->|"vision=True"| VISION
    OBS_TYPE -->|"latent_vision=True"| LATENT
    
    STANDARD --> POLICY
    VISION --> POLICY
    LATENT --> POLICY
    
    POLICY --> DISTRIBUTION
```

The `make_inference_fn` creates deterministic policy functions that return actions and distribution parameters:

```mermaid
graph LR
    INFERENCE["`make_inference_fn`"] --> POLICY_FUNC["`policy function`"]
    POLICY_FUNC --> APPLY["`policy_network.apply`"]
    APPLY --> LOGITS["`action logits`"]
    LOGITS --> DIST["`create_dist`"]
    DIST --> ACTION["`action (mode/loc)`"]
    DIST --> META["`{'loc', 'scale'}`"]
```

Sources: [brax/training/agents/bc/networks.py:74-112](), [brax/training/agents/bc/networks.py:39-71]()

## Data Collection Process

The system implements sophisticated trajectory collection with support for teacher/student action mixing and pixel augmentation:

```mermaid
graph TD
    subgraph "Collection Pipeline"
        COLLECT_DATA["`collect_data`<br/>Main Collection Function"]
        COLLECT_UNROLL["`collect_unroll`<br/>Fixed-Length Trajectories"]
        ENV_STEP["`env_step`<br/>Single Environment Step"]
    end
    
    subgraph "Action Selection"
        BETA["`dagger_beta_fn(step)`<br/>Teacher Probability"]
        BERNOULLI["`jax.random.bernoulli`<br/>Teacher/Student Choice"]
        WHERE["`jp.where`<br/>Action Selection"]
    end
    
    subgraph "Data Processing"
        SWAP_AXES["`jp.swapaxes`<br/>T x E -> E x T"]
        COMBINE["`combine_batch_axes`<br/>Flatten to Batch Dimension"]
        AUGMENT["`_random_crop`<br/>Pixel Augmentation"]
    end
    
    COLLECT_DATA --> COLLECT_UNROLL
    COLLECT_UNROLL --> ENV_STEP
    
    ENV_STEP --> BETA
    BETA --> BERNOULLI
    BERNOULLI --> WHERE
    
    COLLECT_DATA --> SWAP_AXES
    SWAP_AXES --> COMBINE
    COMBINE --> AUGMENT
```

**Key Data Collection Features:**

- `demo_length`: Fixed trajectory length for consistent batching
- `beta` parameter: Controls teacher vs student action probability (from `dagger_beta_fn`)
- `scramble_time`: Staggers environment initial states for better distribution coverage
- Pixel augmentation: Random cropping for vision-based tasks via `_random_crop`

Sources: [brax/training/agents/bc/train.py:240-295](), [brax/training/agents/bc/train.py:40-56](), [brax/training/agents/bc/train.py:297-305]()

## Loss Function and Optimization

The BC system uses L2 loss with tanh squashing for training stability:

```mermaid
graph TB
    subgraph "Loss Computation"
        BC_LOSS["`bc_loss`<br/>L2 Loss Function"]
        POLICY_APPLY["`policy(observations)`"]
        TEACHER_QUERY["`teacher_inference_fn`"]
    end
    
    subgraph "Action Processing"
        STUDENT_LOC["`student_extras['loc']`"]
        TEACHER_LOC["`teacher_extras['loc']`"]
        TANH_STUDENT["`jp.tanh(student_loc)`"]
        TANH_TEACHER["`jp.tanh(teacher_loc)`"]
    end
    
    subgraph "Loss Calculation"
        DIFF["`(student - teacher)^2`"]
        SUM["`sum(-1)`"]
        MEAN["`mean()`"]
    end
    
    BC_LOSS --> POLICY_APPLY
    BC_LOSS --> TEACHER_QUERY
    
    POLICY_APPLY --> STUDENT_LOC
    TEACHER_QUERY --> TEACHER_LOC
    
    STUDENT_LOC --> TANH_STUDENT
    TEACHER_LOC --> TANH_TEACHER
    
    TANH_STUDENT --> DIFF
    TANH_TEACHER --> DIFF
    DIFF --> SUM
    SUM --> MEAN
```

The optimization pipeline uses JAX's gradient computation with Adam optimizer:

- `gradient_update_fn`: Wraps loss function with automatic differentiation
- `optax.adam`: Adaptive learning rate optimization
- Batch processing: Data is shuffled and split into minibatches for stable training

Sources: [brax/training/agents/bc/losses.py:25-45](), [brax/training/agents/bc/train.py:227-231](), [brax/training/agents/bc/train.py:307-362]()

## Training State Management

The system maintains comprehensive training state through the `TrainingState` dataclass:

```mermaid
graph LR
    subgraph "TrainingState Fields"
        PARAMS["`params`<br/>Network Parameters"]
        OPT_STATE["`optimizer_state`<br/>optax.OptState"]
        NORMALIZER["`normalizer_params`<br/>RunningStatisticsState"]
        DAGGER_STEP["`dagger_step`<br/>Iteration Counter"]
    end
    
    subgraph "State Updates"
        GRADIENT_UPDATE["`gradient_update_fn`"]
        STATS_UPDATE["`running_statistics.update`"]
        STEP_INCREMENT["`dagger_step + 1`"]
    end
    
    PARAMS --> GRADIENT_UPDATE
    OPT_STATE --> GRADIENT_UPDATE
    NORMALIZER --> STATS_UPDATE
    DAGGER_STEP --> STEP_INCREMENT
```

**Checkpoint Integration:**

The system supports model persistence through the checkpoint module:

- `checkpoint.save`: Saves parameters, normalizer state, and configuration
- `checkpoint.load`: Restores complete training state
- `checkpoint.load_policy`: Creates inference function from saved model
- Configuration includes network factory parameters for reproducible model creation

Sources: [brax/training/agents/bc/train.py:59-70](), [brax/training/agents/bc/checkpoint.py:28-89]()

## Evaluation and Metrics

The BC system integrates with Brax's evaluation infrastructure for policy assessment:

```mermaid
graph TB
    subgraph "Evaluation Components"
        EVALUATOR["`acting.Evaluator`<br/>Policy Assessment"]
        EVAL_ENV["`eval_env`<br/>Evaluation Environment"]
        MAKE_POLICY["`make_policy`<br/>Inference Function"]
    end
    
    subgraph "Metrics Collection"
        EPISODE_REWARDS["`episode_reward`<br/>Performance Metric"]
        TRAINING_METRICS["`SPS, walltime`<br/>Training Statistics"]
        PROGRESS_FN["`progress_fn`<br/>User Callback"]
    end
    
    EVALUATOR --> EVAL_ENV
    EVALUATOR --> MAKE_POLICY
    EVALUATOR --> EPISODE_REWARDS
    
    EPISODE_REWARDS --> TRAINING_METRICS
    TRAINING_METRICS --> PROGRESS_FN
```

**Key Metrics Tracked:**

- `eval/episode_reward`: Average episode return during evaluation
- `SPS`: Steps per second training throughput
- `walltime`: Total training time elapsed
- `actor_loss`/`mse_loss`: Training loss values
- `reward_mean`/`reward_std`: Statistics from data collection

Sources: [brax/training/agents/bc/train.py:413-425](), [brax/training/agents/bc/train.py:394-412]()

---

# Page: Training Utilities

# Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/fast.py](brax/envs/fast.py)
- [brax/envs/wrappers/training.py](brax/envs/wrappers/training.py)
- [brax/generalized/constraint_test.py](brax/generalized/constraint_test.py)
- [brax/generalized/pipeline_test.py](brax/generalized/pipeline_test.py)
- [brax/io/json_test.py](brax/io/json_test.py)
- [brax/test_data/nonzero_joint_ref.xml](brax/test_data/nonzero_joint_ref.xml)
- [brax/training/acme/running_statistics.py](brax/training/acme/running_statistics.py)
- [brax/training/agents/ppo/checkpoint.py](brax/training/agents/ppo/checkpoint.py)
- [brax/training/agents/ppo/checkpoint_test.py](brax/training/agents/ppo/checkpoint_test.py)
- [brax/training/agents/ppo/networks_vision.py](brax/training/agents/ppo/networks_vision.py)
- [brax/training/agents/ppo/optimizer.py](brax/training/agents/ppo/optimizer.py)
- [brax/training/agents/sac/checkpoint.py](brax/training/agents/sac/checkpoint.py)
- [brax/training/agents/sac/checkpoint_test.py](brax/training/agents/sac/checkpoint_test.py)
- [brax/training/agents/sac/train_test.py](brax/training/agents/sac/train_test.py)
- [brax/training/checkpoint.py](brax/training/checkpoint.py)
- [brax/training/logger.py](brax/training/logger.py)
- [brax/training/pmap.py](brax/training/pmap.py)
- [brax/training/replay_buffers.py](brax/training/replay_buffers.py)
- [brax/training/replay_buffers_test.py](brax/training/replay_buffers_test.py)
- [brax/training/types.py](brax/training/types.py)
- [docs/release-notes/v0.9.4.md](docs/release-notes/v0.9.4.md)

</details>



This document covers the utility modules that support Brax's reinforcement learning training framework. These utilities provide mathematical operations, observation normalization, parallel training coordination, and metrics logging. For information about the core training algorithms, see [Training Algorithms](#4.1). For neural network architectures, see [Neural Network Architecture](#4.2).

## Overview

The training utilities in Brax provide foundational support for efficient distributed training:

- **Mathematical Operations**: Core mathematical functions for 3D transformations and numerical stability
- **Running Statistics**: Online computation of mean and standard deviation for observation normalization  
- **Parallel Training**: Multi-device coordination and synchronization utilities
- **Metrics Logging**: Training progress tracking and episode metrics aggregation

## Mathematical Utilities

The `brax.math` module provides numerically stable mathematical operations essential for physics simulation and training.

### Core Mathematical Functions

```mermaid
graph TD
    MATH[brax.math] --> QUAT_OPS["Quaternion Operations"]
    MATH --> MATRIX_OPS["Matrix Operations"] 
    MATH --> VECTOR_OPS["Vector Operations"]
    MATH --> SAFE_OPS["Safe Operations"]
    
    QUAT_OPS --> rotate["rotate()"]
    QUAT_OPS --> quat_mul["quat_mul()"]
    QUAT_OPS --> quat_inv["quat_inv()"]
    QUAT_OPS --> quat_to_3x3["quat_to_3x3()"]
    
    MATRIX_OPS --> inv_3x3["inv_3x3()"]
    MATRIX_OPS --> inv_approximate["inv_approximate()"]
    MATRIX_OPS --> solve_pgs["solve_pgs()"]
    
    VECTOR_OPS --> normalize["normalize()"]
    VECTOR_OPS --> orthogonals["orthogonals()"]
    VECTOR_OPS --> signed_angle["signed_angle()"]
    
    SAFE_OPS --> safe_norm["safe_norm()"]
    SAFE_OPS --> safe_arccos["safe_arccos()"]
    SAFE_OPS --> safe_arcsin["safe_arcsin()"]
```

**Sources:** [brax/math.py:1-417]()

### Key Mathematical Operations

The mathematical utilities provide several categories of operations:

| Category | Functions | Purpose |
|----------|-----------|---------|
| Quaternion | `rotate`, `quat_mul`, `quat_inv` | 3D rotation operations |
| Matrix | `inv_3x3`, `inv_approximate`, `solve_pgs` | Linear algebra with numerical stability |
| Vector | `normalize`, `orthogonals`, `safe_norm` | Vector operations with gradient safety |
| Trigonometric | `safe_arccos`, `safe_arcsin` | Inverse trig functions with stable gradients |

The `safe_norm` function is particularly important as it avoids poorly defined gradients at zero:

[brax/math.py:308-329]()

**Sources:** [brax/math.py:25-417]()

## Running Statistics

The `brax.training.acme.running_statistics` module implements Welford's algorithm for online computation of running mean and standard deviation, used for observation normalization during training.

### Running Statistics Architecture

```mermaid
graph TD
    STATS[running_statistics] --> STATE["RunningStatisticsState"]
    STATS --> OPERATIONS["Statistics Operations"]
    
    STATE --> count["count: jnp.ndarray"]
    STATE --> mean["mean: types.Nest"] 
    STATE --> std["std: types.Nest"]
    STATE --> summed_variance["summed_variance: types.Nest"]
    
    OPERATIONS --> init_state["init_state()"]
    OPERATIONS --> update["update()"]
    OPERATIONS --> normalize["normalize()"]
    OPERATIONS --> denormalize["denormalize()"]
    
    update --> WELFORD["Welford's Algorithm<br/>Batch Updates"]
    normalize --> NORM_LEAF["normalize_leaf()<br/>Per-element normalization"]
```

**Sources:** [brax/training/acme/running_statistics.py:38-244]()

### Statistics State Management

The `RunningStatisticsState` maintains statistics across training:

[brax/training/acme/running_statistics.py:45-63]()

The `update` function implements batched Welford's algorithm with support for:
- Weighted samples
- Multi-device synchronization via `pmap_axis_name`
- Gradient-stable standard deviation computation

[brax/training/acme/running_statistics.py:90-199]()

**Sources:** [brax/training/acme/running_statistics.py:45-199]()

## Parallel Training Utilities

The `brax.training.pmap` module provides utilities for coordinating training across multiple devices using JAX's `pmap` functionality.

### Parallel Training Components

```mermaid
graph TD
    PMAP[training.pmap] --> DEVICE_MGMT["Device Management"]
    PMAP --> SYNC["Synchronization"]
    PMAP --> REPLICATION["Replication Checking"]
    
    DEVICE_MGMT --> bcast_local_devices["bcast_local_devices()"]
    DEVICE_MGMT --> LOCAL_DEVICES["jax.local_devices()"]
    
    SYNC --> synchronize_hosts["synchronize_hosts()"]
    SYNC --> PSUM["jax.lax.psum()"]
    
    REPLICATION --> is_replicated["is_replicated()"]
    REPLICATION --> assert_is_replicated["assert_is_replicated()"]
    REPLICATION --> _fingerprint["_fingerprint()"]
```

**Sources:** [brax/training/pmap.py:1-71]()

### Device Broadcasting and Synchronization

The `bcast_local_devices` function replicates training state across devices:

[brax/training/pmap.py:24-28]()

The `synchronize_hosts` function ensures all processes remain synchronized in multi-host training:

[brax/training/pmap.py:30-37]()

The replication checking functions help debug distributed training by verifying that parameters are properly replicated across devices:

[brax/training/pmap.py:44-71]()

**Sources:** [brax/training/pmap.py:24-71]()

## Training Metrics Logging

The `brax.training.logger` module provides utilities for tracking and logging training progress through episode metrics.

### Logger Architecture

```mermaid
graph TD
    LOGGER[EpisodeMetricsLogger] --> BUFFER["Episode Metrics Buffer"]
    LOGGER --> CONFIG["Configuration"]
    LOGGER --> METHODS["Logging Methods"]
    
    BUFFER --> _metrics_buffer["_metrics_buffer<br/>collections.defaultdict"]
    BUFFER --> _buffer_size["_buffer_size: int"]
    
    CONFIG --> _steps_between_logging["_steps_between_logging"]
    CONFIG --> _progress_fn["_progress_fn: Optional"]
    
    METHODS --> update_episode_metrics["update_episode_metrics()"]
    METHODS --> log_metrics["log_metrics()"]
    
    update_episode_metrics --> EPISODE_DONE["Filter by episode done"]
    log_metrics --> CONSOLE_LOG["Console logging"]
    log_metrics --> PROGRESS_CALLBACK["Progress callback"]
```

**Sources:** [brax/training/logger.py:23-68]()

### Episode Metrics Tracking

The `EpisodeMetricsLogger` maintains a rolling buffer of episode metrics:

[brax/training/logger.py:26-38]()

The `update_episode_metrics` method processes completed episodes and accumulates metrics:

[brax/training/logger.py:39-48]()

The `log_metrics` method formats and outputs training progress:

[brax/training/logger.py:49-68]()

**Sources:** [brax/training/logger.py:26-68]()

## Integration with Training Algorithms

These utilities are integrated throughout the training framework:

```mermaid
graph LR
    AGENTS["Training Agents<br/>PPO, SAC, ES"] --> RUNNING_STATS["running_statistics<br/>normalize()"]
    AGENTS --> PMAP_UTILS["pmap utilities<br/>bcast_local_devices()"]
    AGENTS --> LOGGER["EpisodeMetricsLogger<br/>update_episode_metrics()"]
    
    PHYSICS["Physics Pipeline"] --> MATH_UTILS["math utilities<br/>safe_norm(), rotate()"]
    
    RUNNING_STATS --> OBS_NORM["Observation<br/>Normalization"]
    PMAP_UTILS --> MULTI_DEVICE["Multi-device<br/>Training"]
    LOGGER --> METRICS["Training<br/>Metrics"]
    MATH_UTILS --> STABLE_GRAD["Gradient<br/>Stability"]
```

**Sources:** [brax/training/agents/apg/train_test.py:22-24](), [brax/training/agents/sac/train_test.py:22-24](), [brax/training/acme/running_statistics.py:1-244](), [brax/training/pmap.py:1-71]()

---

# Page: Checkpointing and Model Management

# Checkpointing and Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/training/acme/running_statistics.py](brax/training/acme/running_statistics.py)
- [brax/training/agents/ppo/checkpoint.py](brax/training/agents/ppo/checkpoint.py)
- [brax/training/agents/ppo/checkpoint_test.py](brax/training/agents/ppo/checkpoint_test.py)
- [brax/training/agents/ppo/losses.py](brax/training/agents/ppo/losses.py)
- [brax/training/agents/ppo/networks.py](brax/training/agents/ppo/networks.py)
- [brax/training/agents/ppo/train.py](brax/training/agents/ppo/train.py)
- [brax/training/agents/ppo/train_test.py](brax/training/agents/ppo/train_test.py)
- [brax/training/agents/sac/checkpoint.py](brax/training/agents/sac/checkpoint.py)
- [brax/training/agents/sac/checkpoint_test.py](brax/training/agents/sac/checkpoint_test.py)
- [brax/training/checkpoint.py](brax/training/checkpoint.py)
- [brax/training/networks.py](brax/training/networks.py)
- [brax/training/types.py](brax/training/types.py)
- [docs/release-notes/next-release.md](docs/release-notes/next-release.md)

</details>



This section covers the checkpointing and model persistence system in Brax, which enables saving and loading trained reinforcement learning models along with their training configurations. The system provides both general-purpose checkpointing utilities and algorithm-specific interfaces for easy model deployment and inference.

For information about the training algorithms themselves, see page 4.1. For details about neural network architectures, see page 4.4.

## System Architecture

The Brax checkpointing system is built around a hierarchical design with general-purpose checkpoint utilities at the core and algorithm-specific wrappers that provide convenient interfaces for different RL algorithms.

### Checkpoint System Overview

```mermaid
graph TD
    subgraph "Algorithm-Specific Interfaces"
        PPO_CKPT["brax.training.agents.ppo.checkpoint"]
        SAC_CKPT["brax.training.agents.sac.checkpoint"]
        BC_CKPT["brax.training.agents.bc.checkpoint"]
    end
    
    subgraph "Core Checkpoint System"
        CKPT_CORE["brax.training.checkpoint"]
        NETWORK_CONFIG["network_config()"]
        SAVE_LOAD["save() / load()"]
        GET_NETWORK["get_network()"]
    end
    
    subgraph "External Dependencies"
        ORBAX["Orbax PyTreeCheckpointer"]
        ETILS["etils.epath"]
        JSON_CONFIG["JSON Configuration"]
        FLAX["Flax/JAX Parameters"]
    end
    
    subgraph "Data Components"
        MODEL_PARAMS["Neural Network Parameters"]
        NORM_STATS["Running Statistics State"]
        NETWORK_META["Network Metadata"]
    end

    PPO_CKPT --> CKPT_CORE
    SAC_CKPT --> CKPT_CORE
    BC_CKPT --> CKPT_CORE
    
    CKPT_CORE --> NETWORK_CONFIG
    CKPT_CORE --> SAVE_LOAD
    CKPT_CORE --> GET_NETWORK
    
    SAVE_LOAD --> ORBAX
    SAVE_LOAD --> ETILS
    NETWORK_CONFIG --> JSON_CONFIG
    GET_NETWORK --> FLAX
    
    MODEL_PARAMS --> SAVE_LOAD
    NORM_STATS --> SAVE_LOAD
    NETWORK_META --> NETWORK_CONFIG
```

Sources: [brax/training/checkpoint.py:1-170](), [brax/training/agents/ppo/checkpoint.py:1-89](), [brax/training/agents/sac/checkpoint.py:1-89]()

## Core Checkpoint Functionality

The core checkpointing system in `brax.training.checkpoint` provides the fundamental save/load operations and network reconstruction capabilities used by all RL algorithms in Brax.

### Network Configuration Management

The `network_config()` function creates a serializable configuration that captures all information needed to reconstruct a neural network from a checkpoint.

| Configuration Field | Description |
|---------------------|-------------|
| `network_factory_kwargs` | Custom parameters extracted from the network factory's function signature |
| `normalize_observations` | Whether observation normalization is enabled |
| `observation_size` | Input observation dimensions |
| `action_size` | Output action dimensions |

The function uses Python's `inspect` module to extract default keyword arguments from the `network_factory` callable (and any `functools.partial` wrappers it wraps). The `preprocess_observations_fn` kwarg is stripped from the config, since only the identity preprocessor is supported for checkpointing.

Sources: [brax/training/checkpoint.py:44-103]()

### ACTIVATION and KERNEL_INITIALIZER Registries

Activation functions and kernel initializer callables cannot be directly serialized to JSON. The system uses two global string-keyed registries defined in `brax/training/networks.py` to solve this:

- `ACTIVATION` — maps names like `'relu'`, `'swish'`, `'tanh'` to the corresponding Flax/JAX callable [brax/training/networks.py:35-64]()
- `KERNEL_INITIALIZER` — maps names like `'orthogonal'`, `'glorot_uniform'`, `'lecun_normal'` to the corresponding `jax.nn.initializers` factory [brax/training/networks.py:65-85]()

**On save**, the `save()` function converts any callable found under the `'activation'` key or under the kernel init keyword names (`_KERNEL_INIT_FN_KEYWORDS`) into its string name by looking up `callable.__name__` in the registry. If the name is not registered, a `ValueError` is raised.

The kernel init keyword names searched are [brax/training/checkpoint.py:36-41]():

```
policy_network_kernel_init_fn
value_network_kernel_init_fn
q_network_kernel_init_fn
mean_kernel_init_fn
```

**On load**, `load_config()` reverses this by looking up the string name in `ACTIVATION` and `KERNEL_INITIALIZER` to restore the original callable, making the round-trip transparent to callers.

**Save serialization path** (abbreviated):

```mermaid
flowchart LR
    NF["network_factory\n(functools.partial)"]
    INSP["inspect.signature\n_get_function_defaults()"]
    CONF["ConfigDict\nnetwork_factory_kwargs"]
    ACT["activation callable\n→ __name__ string"]
    KREG["networks.ACTIVATION\ndict lookup"]
    JSON["config.json\n(human-readable)"]

    NF --> INSP --> CONF
    CONF --> ACT --> KREG --> JSON
```

Sources: [brax/training/checkpoint.py:131-178](), [brax/training/checkpoint.py:209-232](), [brax/training/networks.py:35-85]()

### Save and Load Operations

```mermaid
graph LR
    subgraph "Save Operation"
        PARAMS["Model Parameters"]
        CONFIG["Network Config"]
        STEP["Training Step"]
        
        PARAMS --> ORBAX_SAVE["Orbax PyTreeCheckpointer.save()"]
        CONFIG --> JSON_SAVE["JSON Serialization"]
        STEP --> PATH_GEN["Path Generation: step_number/"]
    end
    
    subgraph "Load Operation"
        CKPT_PATH["Checkpoint Path"]
        
        CKPT_PATH --> ORBAX_LOAD["Orbax PyTreeCheckpointer.restore()"]
        CKPT_PATH --> JSON_LOAD["JSON Config Loading"]
        
        ORBAX_LOAD --> RESTORED_PARAMS["Restored Parameters"]
        JSON_LOAD --> RESTORED_CONFIG["Restored Config"]
    end
    
    subgraph "Special Handling"
        RESTORED_PARAMS --> STATS_CONV["RunningStatisticsState Conversion"]
    end
```

**`save(path, step, params, config, config_fname)`** [brax/training/checkpoint.py:131-178]()

1. Computes the checkpoint subdirectory as `Path(path) / f'{step:012d}'` — a zero-padded 12-digit integer, e.g., `000000010000` for step 10,000.
2. Writes network parameters (a Python tuple/pytree) via `ocp.PyTreeCheckpointer().save()`.
3. Converts callable values (activation functions, kernel initializers) in the config to their registry string names.
4. Writes the network config as JSON using `config.to_json_best_effort()`.

**`load(path)`** [brax/training/checkpoint.py:181-206]()

1. Restores parameter arrays from the Orbax checkpoint as `np.ndarray` leaves.
2. Reconstructs `RunningStatisticsState` from the first element of the restored tuple. If the `count` field was saved as a dict with `hi`/`lo` keys (from a `UInt64`), it is re-wrapped into a `types.UInt64` named tuple before reconstruction.

Sources: [brax/training/checkpoint.py:131-206]()

## Algorithm-Specific Checkpointing

Each RL algorithm provides its own thin wrapper module over the shared core. The only meaningful difference between them is the config filename used to store the network architecture metadata.

### Agent Checkpoint Module Overview

**Diagram: Agent checkpoint wrappers and their config filenames**

```mermaid
graph TD
    subgraph "Agent Checkpoint Modules"
        PPO_CKPT["brax/training/agents/ppo/checkpoint.py\n_CONFIG_FNAME = 'ppo_network_config.json'"]
        SAC_CKPT["brax/training/agents/sac/checkpoint.py\n_CONFIG_FNAME = 'sac_network_config.json'"]
    end

    subgraph "brax/training/checkpoint.py"
        SAVE["save(path, step, params, config, config_fname)"]
        LOAD["load(path)"]
        LOAD_CONFIG["load_config(config_path)"]
        GET_NETWORK["get_network(config, network_factory)"]
        NETWORK_CONFIG["network_config(obs_size, action_size,\nnormalize_observations, network_factory)"]
    end

    PPO_CKPT --> SAVE
    PPO_CKPT --> LOAD
    PPO_CKPT --> LOAD_CONFIG
    PPO_CKPT --> GET_NETWORK
    PPO_CKPT --> NETWORK_CONFIG

    SAC_CKPT --> SAVE
    SAC_CKPT --> LOAD
    SAC_CKPT --> LOAD_CONFIG
    SAC_CKPT --> GET_NETWORK
    SAC_CKPT --> NETWORK_CONFIG
```

Sources: [brax/training/agents/ppo/checkpoint.py:1-89](), [brax/training/agents/sac/checkpoint.py:1-89]()

### Per-Agent Public API

| Function | PPO config file | SAC config file |
|---|---|---|
| `save(path, step, params, config)` | `ppo_network_config.json` | `sac_network_config.json` |
| `load(path)` | — | — |
| `load_config(path)` | reads `ppo_network_config.json` | reads `sac_network_config.json` |
| `network_config(...)` | delegates to core | delegates to core |
| `load_policy(path, network_factory, deterministic)` | uses `PPONetworks` | uses `SACNetworks` |

### `load_policy()` Pattern

`load_policy()` is the primary entry point for deploying a trained model without writing boilerplate reconstruction code. The steps it performs internally:

**Diagram: `load_policy()` call sequence**

```mermaid
sequenceDiagram
    participant caller as "Caller"
    participant ckpt as "ppo/sac checkpoint.py"
    participant core as "training/checkpoint.py"
    participant nets as "ppo/sac networks.py"

    caller->>ckpt: "load_policy(path, network_factory, deterministic)"
    ckpt->>ckpt: "load_config(path) → ConfigDict"
    ckpt->>core: "load_config(config_path)"
    core-->>ckpt: "ConfigDict (callables restored from registries)"
    ckpt->>core: "load(path) → params tuple"
    core-->>ckpt: "(RunningStatisticsState, policy_params, ...)"
    ckpt->>core: "get_network(config, network_factory)"
    core-->>ckpt: "PPONetworks / SACNetworks"
    ckpt->>nets: "make_inference_fn(network)"
    nets-->>ckpt: "make_policy callable"
    ckpt->>nets: "make_policy(params, deterministic=deterministic)"
    nets-->>caller: "policy function: (obs, key) → (action, extras)"
```

Sources: [brax/training/agents/ppo/checkpoint.py:74-88](), [brax/training/agents/sac/checkpoint.py:74-88](), [brax/training/checkpoint.py:106-128]()

## Checkpoint File Structure

Brax checkpoints follow a standardized directory structure that enables version control and easy identification:

```mermaid
graph TD
    subgraph "Checkpoint Directory Structure"
        ROOT["checkpoint_root/"]
        
        ROOT --> STEP1["000000000001/"]
        ROOT --> STEP2["000000001000/"]
        ROOT --> STEPN["000000010000/"]
        
        STEP1 --> ORBAX1["Orbax parameter files"]
        STEP1 --> CONFIG1["algorithm_config.json"]
        
        STEP2 --> ORBAX2["Orbax parameter files"]
        STEP2 --> CONFIG2["algorithm_config.json"]
        
        STEPN --> ORBAXN["Orbax parameter files"]
        STEPN --> CONFIGN["algorithm_config.json"]
    end
    
    subgraph "Parameter Structure"
        ORBAX1 --> NORM_PARAMS["RunningStatisticsState"]
        ORBAX1 --> POLICY_PARAMS["Policy Network Parameters"]
        ORBAX1 --> VALUE_PARAMS["Value Network Parameters (PPO)"]
    end
```

Each checkpoint step creates a zero-padded 12-digit directory under the root path (format string `f'{step:012d}'`) [brax/training/checkpoint.py:139]() containing:

1. **Orbax parameter files** — binary sharded arrays from `ocp.PyTreeCheckpointer`, one per array leaf
2. **Algorithm configuration JSON** — human-readable file (e.g. `ppo_network_config.json`) containing observation/action sizes, `normalize_observations`, and `network_factory_kwargs` with callables encoded as registry names
3. **`RunningStatisticsState`** — stored as the first element of the `params` tuple; carries `mean`, `std`, `summed_variance`, `count` (as `UInt64`), and `std_eps`

Sources: [brax/training/checkpoint.py:131-178]()

## Usage Patterns

### Save During Training

PPO's `train()` function accepts `save_checkpoint_path` and `restore_checkpoint_path` arguments [brax/training/agents/ppo/train.py:254-258](). When `save_checkpoint_path` is set, a checkpoint is written after every eval epoch:

```
checkpoint.save(save_checkpoint_path, current_step, params, ckpt_config)
```

where `params` is the tuple `(normalizer_params, policy_params, value_params)` and `ckpt_config` is produced by `checkpoint.network_config(...)` [brax/training/agents/ppo/train.py:832-841]().

Restoring is also supported at training start via `restore_checkpoint_path` (loads from disk) or `restore_params` (raw tuple passed directly). The `restore_value_fn` flag controls whether the value network weights are restored or re-initialized [brax/training/agents/ppo/train.py:720-738]().

### Deployment: `load_policy()` Pattern

The simplest way to deploy a saved policy for inference:

```
# Point to a specific step directory, e.g.:
#   /my_run/000000010000/
policy_fn = ppo_checkpoint.load_policy(step_path, deterministic=True)
action, extras = policy_fn(observation, rng_key)
```

For manual reconstruction (e.g. to inspect params):

```
config = ppo_checkpoint.load_config(step_path)
params = ppo_checkpoint.load(step_path)  # (RunningStatisticsState, policy_params, value_params)
network = checkpoint.get_network(config, ppo_networks.make_ppo_networks)
make_inference = ppo_networks.make_inference_fn(network)
policy_fn = make_inference(params, deterministic=True)
```

Sources: [brax/training/agents/ppo/checkpoint_test.py:55-112](), [brax/training/agents/sac/checkpoint_test.py:55-100](), [brax/training/agents/ppo/train.py:720-841]()

## Integration with Training System

The checkpoint system integrates seamlessly with Brax's training infrastructure through the observation normalization system and network factories. The `RunningStatisticsState` [brax/training/checkpoint.py:157]() preservation ensures that observation preprocessing remains consistent between training and inference, which is critical for policy performance.

The system's design allows for easy extension to new algorithms by following the same pattern of wrapping the core checkpoint functionality with algorithm-specific interfaces and configuration files.

Sources: [brax/training/checkpoint.py:104-114](), [brax/training/acme/running_statistics.py]()

---

# Page: I/O and Visualization

# I/O and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/base.py](brax/base.py)
- [brax/io/html.py](brax/io/html.py)
- [brax/io/json.py](brax/io/json.py)
- [brax/io/mjcf.py](brax/io/mjcf.py)
- [brax/kinematics.py](brax/kinematics.py)
- [brax/kinematics_test.py](brax/kinematics_test.py)
- [brax/math.py](brax/math.py)
- [brax/positional/collisions.py](brax/positional/collisions.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)

</details>



The I/O and Visualization system in Brax provides capabilities for serializing simulation data and creating interactive visual representations of physics simulations. This page documents the key components that enable data export and visualization functionality.

The system consists of two primary modules: JSON serialization for data export and HTML rendering for interactive 3D visualization. These tools allow you to save simulation trajectories, share results, and create web-based visualizations of robot behaviors.

## System Overview

```mermaid
graph TD
    subgraph "Core Data Structures"
        System["brax.base.System<br/>Physics System Definition"]
        State["brax.base.State<br/>Simulation State"]
    end
    
    subgraph "I/O Module (brax.io)" 
        json_mod["json.py<br/>JSON Serialization"]
        html_mod["html.py<br/>HTML Visualization"]
    end
    
    subgraph "Output Formats"
        JSON["JSON Files<br/>Structured Data"]
        HTML["HTML Files<br/>Interactive 3D Viewer"]
    end
    
    System --> json_mod
    State --> json_mod
    json_mod --> JSON
    
    System --> html_mod
    State --> html_mod
    html_mod --> HTML
    
    json_mod --> html_mod
```

The I/O and Visualization system provides the following key functionalities:

1. **JSON serialization** of system configurations and simulation trajectories
2. **HTML visualization** through interactive 3D renderers
3. **Data export** for analysis and sharing
4. **Web-based simulation playback** with embedded viewers

Sources: [brax/io/json.py](), [brax/io/html.py]()

## JSON Serialization

The `brax.io.json` module provides functionality to serialize Brax systems and simulation states to JSON format for data export, storage, and interchange.

### JSON Serialization Process

```mermaid
flowchart TD
    subgraph "Input Data"
        sys["brax.base.System"]
        states["List[brax.base.State]"]
    end
    
    subgraph "json.py Processing"
        to_dict["_to_dict()<br/>Convert Objects"]
        encode_fields["_ENCODE_FIELDS<br/>Filter Fields"]
        process_geoms["Process Geometries"]
        extract_mesh["_get_mesh()<br/>Extract Mesh Data"]
    end
    
    subgraph "Output"
        json_str["JSON String"]
        json_file["JSON File"]
    end
    
    sys --> to_dict
    states --> to_dict
    to_dict --> encode_fields
    encode_fields --> process_geoms
    process_geoms --> extract_mesh
    extract_mesh --> json_str
    json_str --> json_file
```

### Core Functions

The module provides two main functions:

| Function | Description | Parameters |
|----------|-------------|------------|
| `dumps(sys, states)` | Creates JSON string representation | `sys`: System object, `states`: List of State objects |
| `save(path, sys, states)` | Saves JSON to file | `path`: Output file path, `sys`: System, `states`: States |

### Data Processing Pipeline

The serialization process involves several key steps:

1. **Object Conversion**: The `_to_dict()` function converts Python objects to JSON-encodeable format [brax/io/json.py:59-79]()
2. **Field Filtering**: Only fields listed in `_ENCODE_FIELDS` are included in the output [brax/io/json.py:28-46]()
3. **Geometry Processing**: Geometries are organized by link and include mesh data [brax/io/json.py:126-151]()
4. **State Extraction**: Only position and rotation data (`x`) from states is preserved [brax/io/json.py:154]()

### Geometry Handling

The system handles different geometry types through `_GEOM_TYPE_NAMES` mapping:

```python
# Supported geometry types
_GEOM_TYPE_NAMES = {
    0: 'Plane',
    2: 'Sphere', 
    3: 'Capsule',
    5: 'Cylinder',
    6: 'Box',
    7: 'Mesh',
}
```

For mesh geometries, the `_get_mesh()` function extracts vertex and face data from the MuJoCo model [brax/io/json.py:82-93]().

Sources: [brax/io/json.py:96-162](), [brax/io/json.py:28-79]()

## HTML Visualization

The `brax.io.html` module creates interactive 3D visualizations of Brax simulations using web-based rendering technology.

### HTML Visualization Architecture

```mermaid
flowchart TD
    subgraph "Input Data"
        sys["brax.base.System"]
        states["List[brax.base.State]"]
        json_data["JSON String"]
    end
    
    subgraph "html.py Processing"
        render_func["render()<br/>Main Render Function"]
        render_json["render_from_json()<br/>JSON Renderer"]
        template["jinja2.Template<br/>HTML Template"]
        compress["zlib.compress()<br/>Data Compression"]
        encode["base64.b64encode()<br/>Data Encoding"]
    end
    
    subgraph "Output"
        html_str["HTML String"]
        html_file["HTML File"]
        viewer["Interactive 3D Viewer"]
    end
    
    sys --> render_func
    states --> render_func
    render_func --> json_data
    json_data --> render_json
    render_json --> template
    template --> compress
    compress --> encode
    encode --> html_str
    html_str --> html_file
    html_file --> viewer
```

### Core Functions

The module provides the following key functions:

| Function | Description | Parameters |
|----------|-------------|------------|
| `render(sys, states, height, colab, base_url)` | Main rendering function | System, states list, display options |
| `render_from_json(sys_json, height, colab, base_url)` | Render from JSON string | JSON data, display options |
| `save(path, sys, states)` | Save HTML to file | File path, system, states |

### Rendering Process

The HTML generation process follows these steps:

1. **Data Conversion**: System and states are converted to JSON using `brax.io.json.dumps()` [brax/io/html.py:76]()
2. **Data Compression**: JSON data is compressed using `zlib.compress()` [brax/io/html.py:49]()
3. **Base64 Encoding**: Compressed data is encoded for embedding [brax/io/html.py:49]()
4. **Template Rendering**: HTML template is populated using Jinja2 [brax/io/html.py:42-52]()

### Customization Options

The renderer accepts several configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `height` | `Union[int, str]` | `480` | Viewer height in pixels |
| `colab` | `bool` | `True` | Use Colab-compatible CSS styles |
| `base_url` | `Optional[str]` | `None` | CDN URL for viewer assets |

### Viewer Assets

The HTML viewer loads JavaScript assets from a CDN. The default URL pattern is:
```
https://cdn.jsdelivr.net/gh/google/brax@v{version}/brax/visualizer/js/viewer.js
```

The `base_url` parameter allows customization of asset loading for offline use or custom deployments [brax/io/html.py:44-47]().

Sources: [brax/io/html.py:29-76](), [brax/io/html.py:37-53]()

## Usage Examples

### Basic JSON Export

Export simulation data to JSON format:

```python
import brax
from brax import envs
from brax.io import json

# Create environment and collect states
env = envs.get_environment('ant')
state = env.reset(rng_key)
states = [state.pipeline_state]

for _ in range(100):
    action = policy(state.obs)  # Your policy function
    state = env.step(state, action)
    states.append(state.pipeline_state)

# Export to JSON
json_data = json.dumps(env.sys, states)
json.save("simulation_data.json", env.sys, states)
```

### HTML Visualization Creation

Create interactive HTML visualizations:

```python
from brax.io import html

# Create HTML visualization
html_content = html.render(
    sys=env.sys,
    states=states,
    height=600,
    colab=False,  # For standalone HTML
    base_url=None  # Use default CDN
)

# Save to file
html.save("ant_simulation.html", env.sys, states)
```

### Custom Visualization Settings

Configure visualization parameters:

```python
# Custom height and Colab compatibility
html_content = html.render(
    sys=env.sys,
    states=states,
    height="100vh",  # Full viewport height
    colab=True,      # Colab-compatible styles
    base_url="https://custom-cdn.com/brax"  # Custom asset URL
)
```

Sources: [brax/io/html.py:56-76](), [brax/io/json.py:96-162]()

## Data Format Specifications

### JSON Output Structure

The JSON serialization produces a structured format containing:

```json
{
  "geoms": {
    "link_name": [
      {
        "name": "Box|Sphere|Capsule|Mesh|etc",
        "link_idx": 0,
        "pos": [x, y, z],
        "rot": [qx, qy, qz, qw],
        "rgba": [r, g, b, a],
        "size": [sx, sy, sz],
        "vert": [...],  // For mesh geometries
        "face": [...]   // For mesh geometries
      }
    ]
  },
  "states": {
    "x": [
      {
        "pos": [[x, y, z], ...],  // Per-link positions
        "rot": [[qx, qy, qz, qw], ...]  // Per-link rotations
      }
    ]
  }
}
```

### Field Encoding Rules

Only specific fields are included in JSON output, defined by `_ENCODE_FIELDS`:

| Field | Description |
|-------|-------------|
| `opt` | Optimization settings |
| `timestep` | Simulation timestep |
| `face`, `vert` | Mesh geometry data |
| `pos`, `rot` | Position and rotation data |
| `rgba`, `size` | Visual properties |
| `states`, `transform` | State and transform data |

### Data Type Handling

The serialization handles various data types:
- JAX arrays → Python lists [brax/io/json.py:65-66]()
- NumPy arrays → Python lists [brax/io/json.py:71-72]()
- NaN/Inf floats → String representations [brax/io/json.py:77-78]()
- Custom objects → Dictionary representations [brax/io/json.py:67-70]()

Sources: [brax/io/json.py:28-79](), [brax/io/json.py:117-156]()

## Integration with Brax Ecosystem

### Environment Integration

The I/O system works seamlessly with Brax environments:

```python
import brax
from brax import envs
from brax.io import html, json

# Any Brax environment can be visualized
env = envs.create('humanoid')
state = env.reset(jax.random.PRNGKey(0))

# Collect trajectory
trajectory = []
for _ in range(200):
    action = env.action_space.sample(jax.random.PRNGKey(0))
    state = env.step(state, action)
    trajectory.append(state.pipeline_state)

# Export and visualize
json.save('humanoid_trajectory.json', env.sys, trajectory)
html.save('humanoid_visualization.html', env.sys, trajectory)
```

### Notebook Integration

The HTML visualization is designed for Jupyter notebooks and Colab:

```python
from IPython.display import HTML
from brax.io import html

# Display directly in notebook
html_viz = html.render(env.sys, states, colab=True)
HTML(html_viz)
```

The `colab=True` parameter optimizes CSS styling for notebook environments [brax/io/html.py:60]().

Sources: [brax/io/html.py:56-76](), [README.md:46-51]()

## API Reference

### MJCF Module

- `mjcf.load(path)`: Load a Brax system from a file path
- `mjcf.loads(xml)`: Load a Brax system from an XML string
- `mjcf.load_model(mj)`: Create a Brax system from a MuJoCo model
- `mjcf.validate_model(mj)`: Check if a MuJoCo model is compatible with Brax

### JSON Module

- `json.dumps(sys, states)`: Create a JSON string of the system config and states
- `json.save(path, sys, states)`: Save the system config and trajectory to a file

### HTML Module

- `html.render(sys, states, height, colab, base_url)`: Return an HTML string for visualization
- `html.render_from_json(sys_json, height, colab, base_url)`: Render from a JSON string
- `html.save(path, sys, states)`: Save the visualization as an HTML file

Sources: [brax/io/mjcf.py](), [brax/io/json.py](), [brax/io/html.py]()

---

# Page: Serialization

# Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/base.py](brax/base.py)
- [brax/envs/__init__.py](brax/envs/__init__.py)
- [brax/io/__init__.py](brax/io/__init__.py)
- [brax/io/json.py](brax/io/json.py)
- [brax/io/mjcf.py](brax/io/mjcf.py)
- [brax/io/model.py](brax/io/model.py)
- [brax/kinematics.py](brax/kinematics.py)
- [brax/kinematics_test.py](brax/kinematics_test.py)
- [brax/math.py](brax/math.py)
- [brax/positional/collisions.py](brax/positional/collisions.py)
- [brax/training/__init__.py](brax/training/__init__.py)

</details>



This page documents how Brax serializes simulation data: the JSON format used for `System` and `State` objects (primarily consumed by the visualization layer), the file-path abstraction used throughout I/O, and the pickle-based parameter persistence utilities. For information about how the HTML viewer consumes the JSON output, see [Visualization](#5.2). For training-system checkpointing using orbax, see [Checkpointing and Model Management](#4.7).

---

## Overview

Brax provides three serialization mechanisms, each with a distinct purpose:

| Mechanism | Module | Format | Primary consumer |
|---|---|---|---|
| `dumps` / `save` | `brax/io/json.py` | JSON | HTML viewer (`html.py`) |
| `save_params` / `load_params` | `brax/io/model.py` | pickle | Inference-function persistence |
| `epath.Path` | `etils.epath` (third-party) | path abstraction | Both of the above |

---

## JSON Serialization of System and States

### Purpose

`brax/io/json.py` converts a `System` object and a list of `State` objects into a single JSON string. The JSON payload is consumed by the JavaScript viewer embedded in the HTML output (see [Visualization](#5.2)).

### Public API

| Function | Signature | Description |
|---|---|---|
| `dumps` | `(sys: System, states: List[State]) -> str` | Returns a JSON string. |
| `save` | `(path: str, sys: System, states: List[State])` | Writes the JSON string to `path`. |

[brax/io/json.py:96-162]()

#### `dumps`

`dumps` validates that every `State` in the input list has position and rotation arrays with exactly two shape dimensions (i.e., no batch dimension). It raises a `RuntimeError` otherwise. [brax/io/json.py:109-115]()

After validation, it:

1. Calls `_to_dict(sys)` to recursively convert the `System` into a JSON-serializable dict.
2. Unpacks per-geom data from `sys.mj_model` into a `geoms` dict keyed by link name.
3. Appends state data as `{"states": {"x": [...]}}` — only `x` (positions and rotations of all links) is included.
4. Calls `json.dumps(d)` and returns the result.

[brax/io/json.py:117-156]()

#### `save`

`save` delegates to `dumps` and writes the result to `epath.Path(path)` opened in write mode. [brax/io/json.py:159-162]()

---

### Field Allowlist (`_ENCODE_FIELDS`)

Not all fields of `System` or `State` are written to JSON. `_to_dict` only passes through keys that appear in the `_ENCODE_FIELDS` allowlist when it encounters a `dict`. This limits the JSON payload to fields relevant to the viewer:

```
opt, timestep, face, size, link_idx, link_names, name,
dist, pos, rgba, rot, states, transform, vert, x, xd
```

[brax/io/json.py:29-46]()

---

### `_to_dict` — Recursive Converter

`_to_dict` normalizes every Python/JAX/NumPy type encountered during recursive traversal:

**`_to_dict` dispatch table**

| Input type | Action |
|---|---|
| `list` or `tuple` | Recurse element-wise. |
| `dict` | Recurse values; **filter keys against `_ENCODE_FIELDS`**. |
| `jax.Array` | Convert via `.tolist()`, then recurse. |
| Object with `__dict__` | Convert to dict, inject `"name"` key with `__class__.__name__`, then recurse. |
| `np.ndarray` | Convert via `.tolist()`, then recurse. |
| `np.floating` | Cast to Python `float`. |
| `np.integer` | Cast to Python `int`. |
| `float` (NaN or Inf) | Convert to `str` (`"nan"`, `"inf"`). |
| All other types | Return as-is. |

[brax/io/json.py:59-79]()

The `name` injection for objects with `__dict__` is what allows the JavaScript viewer to dispatch on object type (e.g., `"Transform"`, `"Motion"`).

---

### Geometry Encoding

The `mj_model` field on `System` (a `mujoco.MjModel`) is not directly serializable. `dumps` extracts geometry data from it manually and builds a `geoms` dict:

- Per-geom data: type name (from `_GEOM_TYPE_NAMES`), `link_idx`, `pos`, `rot`, `rgba`, `size`.
- Mesh geoms: additionally extract `vert` and `face` arrays via `_get_mesh`.

**Geometry type mapping (`_GEOM_TYPE_NAMES`)**

| MuJoCo type ID | Name string |
|---|---|
| 0 | `"Plane"` |
| 1 | `"HeightMap"` |
| 2 | `"Sphere"` |
| 3 | `"Capsule"` |
| 5 | `"Cylinder"` |
| 6 | `"Box"` |
| 7 | `"Mesh"` |

[brax/io/json.py:48-56]()

The default MuJoCo grey color `[0.5, 0.5, 0.5, 1.0]` is remapped to the Brax default `[0.4, 0.33, 0.26, 1.0]` during this step. [brax/io/json.py:130-133]()

---

### Data Flow: `dumps`

**Diagram: `dumps` internal data flow**

```mermaid
flowchart TD
    A["dumps(sys, states)"]
    B["validate state shapes\n(pos.shape, rot.shape must be rank 2)"]
    C["_to_dict(sys)\n→ filtered System dict"]
    D["build geoms dict\nfrom sys.mj_model\n(geom_type, geom_pos, geom_quat, etc.)"]
    E["_get_mesh(mj, i)\n→ vert, face arrays\n(Mesh geoms only)"]
    F["build states dict\n→ {'x': [_to_dict(s.x) for s in states]}"]
    G["json.dumps(d)\n→ JSON string"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> D
    D --> F
    F --> G
    C --> G
```

Sources: [brax/io/json.py:96-156]()

---

### JSON Document Structure

The JSON object produced by `dumps` has this top-level shape:

```
{
  // Fields from System (filtered by _ENCODE_FIELDS):
  "opt":        { "timestep": ... },
  "link_names": [...],
  "name":       "System",
  ...

  // Geometry, injected by dumps:
  "geoms": {
    "<link_name>": [
      { "name": "Sphere", "link_idx": 0, "pos": [...], "rot": [...], "rgba": [...], "size": [...] },
      { "name": "Mesh",   "link_idx": 1, "vert": [...], "face": [...], ... },
      ...
    ],
    ...
  },

  // State trajectory (only x is included):
  "states": {
    "x": [
      { "name": "Transform", "pos": [...], "rot": [...] },
      ...
    ]
  }
}
```

---

## File Path Abstraction (`etils.epath`)

Both `json.py` and `model.py` use `etils.epath.Path` (from the `etils` package) as their path type instead of Python's built-in `pathlib.Path`.

`epath.Path` is a drop-in replacement for `pathlib.Path` that transparently supports:

- Local file paths
- Google Cloud Storage (`gs://...`) paths
- Other storage backends

In practice this means:
- `epath.Path(path).open('w')` / `.open('rb')` work identically for local and remote paths.
- Callers pass an ordinary string and the library handles routing.

[brax/io/json.py:161](), [brax/io/model.py:23-31]()

---

## Parameter Persistence (`brax/io/model.py`)

`brax/io/model.py` provides a minimal pickle-based persistence layer for arbitrary Python objects — in practice, trained policy parameters (JAX PyTree leaves, Flax parameter dicts, etc.).

### API

| Function | Description |
|---|---|
| `save_params(path, params)` | Pickle-serializes `params` and writes bytes to `path`. |
| `load_params(path)` | Reads bytes from `path` and deserializes with `pickle.loads`. |

[brax/io/model.py:22-31]()

### Implementation Notes

- Both functions use `epath.Path(path)` so remote paths work transparently.
- `save_params` opens in `'wb'` (binary write) mode; `load_params` opens in `'rb'` (binary read) mode.
- No compression is applied.
- The format is standard Python pickle: **not cross-version stable** and not human-readable.
- These utilities are lower-level than the orbax-based checkpoint system used by the training agents (see [Checkpointing and Model Management](#4.7)).

---

### Diagram: Serialization Modules and Their Relationships

**Diagram: I/O serialization module map**

```mermaid
graph TD
    subgraph "brax/io/"
        JSON["json.py\ndumps(sys, states)\nsave(path, sys, states)\n_to_dict(obj)\n_get_mesh(mj, i)"]
        MODEL["model.py\nsave_params(path, params)\nload_params(path)"]
    end

    subgraph "brax/base.py"
        SYS["System\n(mjx.Model subclass)"]
        STATE["State\n(q, qd, x, xd, contact)"]
        TRANSFORM["Transform\n(pos, rot)"]
    end

    subgraph "External"
        EPATH["etils.epath.Path\n(local + GCS paths)"]
        PICKLE["pickle\n(stdlib)"]
        STDJSON["json\n(stdlib json.dumps)"]
        MJMODEL["mujoco.MjModel\n(sys.mj_model)"]
    end

    subgraph "Consumers"
        HTML["html.py\n(embeds JSON in viewer)"]
        TRAINING["Training agents\n(orbax checkpoints)"]
    end

    SYS -->|"passed to"| JSON
    STATE -->|"passed to"| JSON
    TRANSFORM -->|"serialized as x field"| JSON
    MJMODEL -->|"geom data extraction"| JSON

    JSON -->|"epath.Path"| EPATH
    JSON -->|"json.dumps"| STDJSON
    JSON -->|"output consumed by"| HTML

    MODEL -->|"epath.Path"| EPATH
    MODEL -->|"pickle.dumps / loads"| PICKLE
    MODEL -->|"lower-level than"| TRAINING
```

Sources: [brax/io/json.py:1-163](), [brax/io/model.py:1-31](), [brax/base.py:396-413]()

---

## Comparison of Serialization Formats

| Property | JSON (`json.py`) | Pickle (`model.py`) |
|---|---|---|
| Format | Human-readable JSON | Binary pickle |
| Primary data | `System` config + `State` trajectory | Policy parameters (JAX PyTree) |
| Field filtering | Yes — `_ENCODE_FIELDS` allowlist | No — full object graph |
| Cross-version stability | Stable (plain JSON) | Not stable (Python/JAX version-dependent) |
| Remote path support | Yes (via `epath.Path`) | Yes (via `epath.Path`) |
| Compression | None | None |
| Downstream consumer | HTML/JS viewer | Inference function reconstruction |

---

## Relationship to Other Systems

**Diagram: Serialization in context of the I/O layer**

```mermaid
flowchart LR
    MJCF["mjcf.load / mjcf.loads\n(brax/io/mjcf.py)"]
    SYS["System\n(brax.base)"]
    STATE["State\n(brax.base)"]
    PIPELINE["Physics pipeline\n(init / step)"]
    DUMPS["json.dumps\n(brax/io/json.py)"]
    SAVE["json.save\n(brax/io/json.py)"]
    HTML["html.render / html.save\n(brax/io/html.py)"]
    PARAMS["policy params\n(JAX PyTree)"]
    SAVEPARAMS["save_params\n(brax/io/model.py)"]
    LOADPARAMS["load_params\n(brax/io/model.py)"]

    MJCF -->|"produces"| SYS
    SYS -->|"pipeline_init"| PIPELINE
    PIPELINE -->|"produces"| STATE
    STATE -->|"list of states"| DUMPS
    SYS -->|"system config"| DUMPS
    DUMPS -->|"JSON string"| HTML
    DUMPS -->|"via epath"| SAVE
    PARAMS --> SAVEPARAMS
    LOADPARAMS -->|"reconstruct"| PARAMS
```

Sources: [brax/io/json.py:1-163](), [brax/io/model.py:1-31](), [brax/io/mjcf.py:525-528]()

---

# Page: Visualization

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/io/html.py](brax/io/html.py)
- [brax/io/image.py](brax/io/image.py)
- [brax/io/torch.py](brax/io/torch.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)

</details>



This page covers Brax's two output rendering paths: the **interactive HTML-based web viewer** (`brax/io/html.py`) and the **static image renderer** (`brax/io/image.py`). These tools consume a `System` and a sequence of `State` objects (produced by any physics pipeline) and produce browser-viewable or file-storable output.

For the serialization layer that the HTML renderer depends on, see [Serialization](#5.1). For the `System` and `State` data types themselves, see [System, State, and Motion](#2.1).

---

## HTML Viewer

The HTML viewer produces a self-contained HTML page containing an animated, interactive 3D view of a Brax trajectory. It is the primary way to inspect simulation results in a Jupyter/Colab notebook or save a replay to disk.

### Public API

| Function | Signature | Description |
|---|---|---|
| `render` | `(sys, states, height, colab, base_url) → str` | Returns an HTML string for inline display |
| `save` | `(path, sys, states) → None` | Writes the HTML string to a file |
| `render_from_json` | `(sys_json, height, colab, base_url) → str` | Lower-level entry point when JSON is already available |

Sources: [brax/io/html.py:29-76]()

### Data Embedding Pipeline

The `render` function does not embed raw JSON in the HTML page directly. Instead, it compresses and base64-encodes the payload to keep the page size manageable.

**Step-by-step pipeline for `render(sys, states)`:**

**Diagram: HTML Rendering Data Flow**

```mermaid
flowchart LR
    SYS["sys: System"] --> JDUMPS["json.dumps(sys, states)"]
    STATES["states: List[State]"] --> JDUMPS
    JDUMPS --> ZLIBCOMPRESS["zlib.compress()"]
    ZLIBCOMPRESS --> B64ENC["base64.b64encode()"]
    B64ENC --> TEMPLATE["jinja2.Template(index.html)\nsystem_json_b64, height, js_url, colab"]
    CDNURL["CDN URL\njsdelivr.net/.../viewer.js"] --> TEMPLATE
    TEMPLATE --> HTMLOUT["HTML string output"]
```

Sources: [brax/io/html.py:37-76]()

1. `json.dumps(sys, states)` serializes the system config and all states to a JSON string (see [Serialization](#5.1)).
2. The JSON string is compressed with `zlib.compress()` and encoded with `base64.b64encode()`.
3. The resulting ASCII string is passed to a Jinja2 template (`brax/visualizer/index.html`) as the `system_json_b64` variable.

### CDN Versioning

The JavaScript viewer is loaded from [jsDelivr](https://www.jsdelivr.com) using a version-pinned URL constructed at render time [brax/io/html.py:46-47]():

```
https://cdn.jsdelivr.net/gh/google/brax@v{brax.__version__}/brax/visualizer/js/viewer.js
```

This means the viewer version is always tied to the installed Brax package version. A custom URL can be provided via the `base_url` parameter to override this behavior — useful for local development or air-gapped environments.

### The `colab` Flag

`render()` accepts a `colab: bool` parameter (default `True`) [brax/io/html.py:56-76](). When `True`, the Jinja2 template applies CSS styles adapted for Google Colab's iframe rendering environment. When `False`, styles are set for standalone browser use.

---

## JavaScript Viewer Components

The static assets for the viewer live in `brax/visualizer/`. The JavaScript files are:

| File | Role |
|---|---|
| `brax/visualizer/index.html` | Jinja2 template; entry point rendered server-side |
| `brax/visualizer/js/viewer.js` | Main viewer entrypoint; loaded from CDN |
| `brax/visualizer/js/system.js` | Parses and represents the Brax system definition |
| `brax/visualizer/js/animator.js` | Handles playback, stepping through the state trajectory |
| `brax/visualizer/js/selector.js` | UI component for selecting bodies or links |

The client-side code decodes the `system_json_b64` value embedded in the page (reversing the zlib+base64 encoding done in Python), then reconstructs the 3D scene from the system geometry and animates it frame-by-frame through the states.

Sources: [brax/io/html.py:41-52]()

---

## Image Rendering

`brax/io/image.py` provides raster image output using the **MuJoCo renderer** and **PIL** (Pillow). This path is suitable for generating PNG screenshots or animated GIFs for logging, papers, or offline inspection.

### Public API

| Function | Signature | Output |
|---|---|---|
| `render_array` | `(sys, trajectory, height, width, camera) → ndarray or List[ndarray]` | Raw pixel arrays (H×W×3 uint8) |
| `render` | `(sys, trajectory, height, width, camera, fmt) → bytes` | Encoded image bytes (PNG or GIF) |

Sources: [brax/io/image.py:27-81]()

### How `render_array` Works

**Diagram: Image Rendering Data Flow**

```mermaid
flowchart TD
    SYS2["sys: brax.System"] --> MJR["mujoco.Renderer(sys.mj_model, height, width)"]
    STATE["state: base.State"] --> MJDATA["mujoco.MjData(sys.mj_model)"]
    MJDATA --> SETQ["d.qpos = state.q\nd.qvel = state.qd"]
    SETQ --> MOCAP["(optional)\nd.mocap_pos = state.mocap_pos\nd.mocap_quat = state.mocap_quat"]
    MOCAP --> MJFWD["mujoco.mj_forward(sys.mj_model, d)"]
    MJR --> UPDSCENE["renderer.update_scene(d, camera)"]
    MJFWD --> UPDSCENE
    UPDSCENE --> RENDOUT["renderer.render() → np.ndarray"]
```

Sources: [brax/io/image.py:27-50]()

For each state in the trajectory, the function:
1. Creates a fresh `mujoco.MjData` object from `sys.mj_model`.
2. Copies `state.q` → `d.qpos` and `state.qd` → `d.qvel`.
3. If the state carries `mocap_pos` and `mocap_quat` (motion capture bodies), those are also copied.
4. Calls `mujoco.mj_forward` to propagate kinematics.
5. Updates the scene in the renderer and calls `renderer.render()` to get a `numpy` array.

The `camera` parameter accepts a camera name string or `None`, which defaults to `-1` (the MuJoCo free/default camera).

### How `render` Produces PNG or GIF

`render` wraps `render_array` and encodes the output using PIL [brax/io/image.py:53-81]():

| Condition | Output |
|---|---|
| Single frame (`len(trajectory) == 1`) | PNG (or `fmt`-specified format) |
| Multiple frames | Animated GIF; frame duration = `sys.opt.timestep * 1000` milliseconds; `loop=0` (infinite loop) |

The function raises `RuntimeError` if `trajectory` is empty [brax/io/image.py:63]().

---

## Comparing the Two Rendering Paths

| Aspect | HTML Viewer (`html.py`) | Image Renderer (`image.py`) |
|---|---|---|
| Output format | Self-contained HTML | PNG bytes or animated GIF bytes |
| Interactivity | Interactive 3D (orbit, pan, play/pause) | Static / pre-rendered |
| Primary use case | Colab notebooks, browser inspection | Logging, paper figures, offline review |
| Renderer | JavaScript / WebGL (client-side) | MuJoCo C renderer + PIL (server-side) |
| Camera control | Interactive in browser | Fixed; pass `camera` string |
| Dependencies | `jinja2`, `zlib`, `base64`, CDN | `mujoco`, `PIL` (Pillow), `numpy` |
| Multi-state support | Full trajectory via JSON embed | Animated GIF or list of arrays |

Sources: [brax/io/html.py:1-76](), [brax/io/image.py:1-81]()

---

## Typical Usage Patterns

**Inline display in Colab:**

```python
from brax.io import html
from IPython.display import HTML

HTML(html.render(sys, states))
```

**Save trajectory to file:**

```python
from brax.io import html

html.save('/tmp/trajectory.html', sys, states)
```

**Export animated GIF:**

```python
from brax.io import image

gif_bytes = image.render(sys, states, height=240, width=320, fmt='gif')
with open('/tmp/trajectory.gif', 'wb') as f:
    f.write(gif_bytes)
```

**Get raw numpy frames:**

```python
from brax.io import image

frames = image.render_array(sys, states, height=240, width=320)
# frames is a List[np.ndarray], each of shape (240, 320, 3)
```

Sources: [brax/io/html.py:29-76](), [brax/io/image.py:27-81]()

---

# Page: Integration with External Libraries

# Integration with External Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/wrappers/dm_env.py](brax/envs/wrappers/dm_env.py)
- [brax/envs/wrappers/dm_env_test.py](brax/envs/wrappers/dm_env_test.py)
- [brax/envs/wrappers/gym.py](brax/envs/wrappers/gym.py)
- [brax/envs/wrappers/gym_test.py](brax/envs/wrappers/gym_test.py)
- [brax/generalized/base.py](brax/generalized/base.py)
- [brax/io/mjcf_test.py](brax/io/mjcf_test.py)
- [brax/io/torch.py](brax/io/torch.py)
- [brax/test_data/world_self_collision.xml](brax/test_data/world_self_collision.xml)

</details>



This page covers Brax's compatibility layers that allow it to interoperate with three external frameworks: **PyTorch** (via a JAX tensor bridge), **OpenAI Gym** (via single-env and vectorized wrappers), and **DeepMind dm_env** (via a TimeStep-based wrapper).

These components sit at the boundary of Brax's internal JAX-based system and external consumer code. For documentation on Brax's internal environment abstractions, see [Environment Base Classes](#3.1) and [Environment Wrappers](#3.4). For information on serialization and visualization I/O, see [I/O and Visualization](#5).

---

## Overview

The three integration points map onto two locations in the codebase:

| External Library | Location | Key Symbols |
|---|---|---|
| PyTorch | `brax/io/torch.py` | `torch_to_jax`, `jax_to_torch` |
| OpenAI Gym | `brax/envs/wrappers/gym.py` | `GymWrapper`, `VectorGymWrapper` |
| DeepMind dm_env | `brax/envs/wrappers/dm_env.py` | `DmEnvWrapper` |

**Integration architecture diagram:**

```mermaid
graph TD
    subgraph "brax internals"
        PipelineEnv["PipelineEnv\n(brax/envs/base.py)"]
        JaxArray["jax.Array"]
    end

    subgraph "brax/envs/wrappers/gym.py"
        GymWrapper["GymWrapper\n(gym.Env)"]
        VectorGymWrapper["VectorGymWrapper\n(gym.vector.VectorEnv)"]
    end

    subgraph "brax/envs/wrappers/dm_env.py"
        DmEnvWrapper["DmEnvWrapper\n(dm_env.Environment)"]
    end

    subgraph "brax/io/torch.py"
        torch_to_jax["torch_to_jax()"]
        jax_to_torch["jax_to_torch()"]
    end

    subgraph "external consumers"
        GymConsumer["gym.Env consumer\n(e.g. Stable-Baselines3)"]
        VecGymConsumer["gym.vector.VectorEnv consumer"]
        DmConsumer["dm_env consumer\n(e.g. Acme)"]
        TorchConsumer["PyTorch agent\nor training loop"]
    end

    PipelineEnv --> GymWrapper --> GymConsumer
    PipelineEnv --> VectorGymWrapper --> VecGymConsumer
    PipelineEnv --> DmEnvWrapper --> DmConsumer
    JaxArray --> jax_to_torch --> TorchConsumer
    TorchConsumer --> torch_to_jax --> JaxArray
```

Sources: [brax/io/torch.py:1-102](), [brax/envs/wrappers/gym.py:1-159](), [brax/envs/wrappers/dm_env.py:1-125]()

---

## PyTorch Integration

`brax/io/torch.py` provides two functions for zero-copy conversion between JAX arrays and PyTorch tensors. Both functions use the **DLPack protocol**, which allows shared memory access between frameworks without copying data when the arrays live on the same device.

### Import behavior

The module performs an **eager import** of `torch` at module load time. If PyTorch is not installed, `import brax.io.torch` raises an `ImportError` with a descriptive warning message [brax/io/torch.py:25-34](). There is no optional import or lazy loading.

### `torch_to_jax`

Defined in [brax/io/torch.py:39-63]().

`torch_to_jax` is a `functools.singledispatch` function with two registered implementations:

| Input type | Handler | Behavior |
|---|---|---|
| `torch.Tensor` | `_tensor_to_jax` | Calls `jax_dlpack.from_dlpack(value)` |
| `collections.abc.Mapping` | `_torch_dict_to_jax` | Recursively applies `torch_to_jax` to each value, preserving the mapping type |

The base dispatch (any unregistered type) returns `None` silently.

### `jax_to_torch`

Defined in [brax/io/torch.py:66-101]().

`jax_to_torch` is also a `functools.singledispatch` function:

| Input type | Handler | Behavior |
|---|---|---|
| `jax.Array` | `_jaxarray_to_tensor` | Casts to `float32`, then calls `torch_dlpack.from_dlpack(value)` |
| `collections.abc.Mapping` | `_jax_dict_to_torch` | Recursively applies `jax_to_torch` to each value |

**Important:** `_jaxarray_to_tensor` unconditionally casts the input array to `float32` before conversion [brax/io/torch.py:88](). This means integer or double-precision JAX arrays will be silently truncated to single precision.

The `device` parameter (type `Union[str, torch.device, None]`) is accepted by `jax_to_torch` and propagated through mapping recursion. If provided, `.to(device=device)` is called on the resulting tensor [brax/io/torch.py:89-91]().

**Dispatch and conversion flow diagram:**

```mermaid
flowchart LR
    TorchTensor["torch.Tensor"]
    TorchDict["Mapping\n(e.g. dict of tensors)"]
    JaxArray["jax.Array"]
    JaxDict["Mapping\n(e.g. dict of jax.Array)"]

    torch_to_jax["torch_to_jax()\n@singledispatch"]
    jax_to_torch["jax_to_torch()\n@singledispatch"]

    _tensor_to_jax["_tensor_to_jax()\njax_dlpack.from_dlpack(value)"]
    _torch_dict_to_jax["_torch_dict_to_jax()\nrecurse over values"]
    _jaxarray_to_tensor["_jaxarray_to_tensor()\nvalue.astype('float32')\ntorch_dlpack.from_dlpack()"]
    _jax_dict_to_torch["_jax_dict_to_torch()\nrecurse over values"]

    TorchTensor --> torch_to_jax --> _tensor_to_jax --> JaxArray
    TorchDict --> torch_to_jax --> _torch_dict_to_jax --> JaxDict
    JaxArray --> jax_to_torch --> _jaxarray_to_tensor --> TorchTensor
    JaxDict --> jax_to_torch --> _jax_dict_to_torch --> TorchDict
```

Sources: [brax/io/torch.py:39-101]()

### Using PyTorch agents with Brax environments

A typical pattern for a PyTorch-based agent interacting with a Brax environment:

1. Wrap the Brax environment with `GymWrapper` (see [Gym and DM-Env Compatibility](#6.2) below).
2. Call `env.reset()` / `env.step()` — these return JAX device arrays directly (noted in comments at [brax/envs/wrappers/gym.py:69-70]()).
3. Convert observations to PyTorch tensors with `jax_to_torch(obs)`.
4. Compute actions in PyTorch and convert back with `torch_to_jax(action)` before passing to the environment.

The gym wrappers deliberately return JAX device arrays rather than NumPy arrays to facilitate this pattern.

---

## Gym and DM-Env Compatibility

### GymWrapper

`GymWrapper` [brax/envs/wrappers/gym.py:28-89]() wraps a single `PipelineEnv` instance and implements the `gym.Env` interface.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `PipelineEnv` | — | The Brax environment to wrap |
| `seed` | `int` | `0` | Initial RNG seed |
| `backend` | `Optional[str]` | `None` | JAX backend string passed to `jax.jit` |

**Key behaviors:**

- `observation_space`: A `gym.spaces.Box` with bounds `[-inf, inf]` and shape `(env.observation_size,)`, dtype `float32`.
- `action_space`: A `gym.spaces.Box` constructed from `env.sys.actuator.ctrl_range`, with per-actuator lower and upper bounds.
- `_reset` and `_step` are JIT-compiled at construction time via `jax.jit(..., backend=self.backend)`. This incurs a one-time compilation cost on first call.
- `reset()` returns a JAX device array (not a NumPy array), enabling zero-copy handoff to PyTorch.
- `step(action)` returns `(obs, reward, done, info)` where `info` is `{**state.metrics, **state.info}`.
- `render(mode='rgb_array')` delegates to `image.render_array` from `brax/io/image.py`.
- The class variable `_gym_disable_underscore_compat = True` [brax/envs/wrappers/gym.py:33]() prevents `gym.register` from treating the internal `_reset` and `_step` attributes as deprecated API markers.

### VectorGymWrapper

`VectorGymWrapper` [brax/envs/wrappers/gym.py:92-159]() wraps a **batched** `PipelineEnv` (i.e., one already wrapped with `VmapWrapper`) and implements `gym.vector.VectorEnv`.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `PipelineEnv` | — | Must have a `batch_size` attribute |
| `seed` | `int` | `0` | Initial RNG seed |
| `backend` | `Optional[str]` | `None` | JAX backend string |

**Key behaviors:**

- Raises `ValueError` if the wrapped environment does not have a `batch_size` attribute [brax/envs/wrappers/gym.py:107-108]().
- `self.num_envs` is set to `env.batch_size`.
- `observation_space` and `action_space` are batched using `gym.vector.utils.batch_space`.
- `render(mode='rgb_array')` renders each environment in the batch individually and stacks them with `np.stack` [brax/envs/wrappers/gym.py:153-156]().

**Constructing a VectorGymWrapper:**

```
# Pseudocode — do not copy as-is
base_env = envs.create('ant')
batched_env = training.VmapWrapper(base_env, batch_size=256)
vec_env = VectorGymWrapper(batched_env, seed=42)
```

This pattern is validated in [brax/envs/wrappers/gym_test.py:38-49]().

### DmEnvWrapper

`DmEnvWrapper` [brax/envs/wrappers/dm_env.py:28-125]() wraps a `PipelineEnv` and implements `dm_env.Environment`.

**Constructor parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| `env` | `PipelineEnv` | — | The Brax environment to wrap |
| `seed` | `int` | `0` | Initial RNG seed |
| `backend` | `Optional[str]` | `None` | JAX backend string |

**Specs constructed at initialization:**

| Spec | Type | Source |
|---|---|---|
| `observation_spec` | `specs.BoundedArray` | From `env.observation_spec()` if available, else `[-inf, inf]` box of shape `(observation_size,)` |
| `action_spec` | `specs.BoundedArray` | From `env.action_spec()` if available, else derived from `env.sys.actuator.ctrl_range` |
| `reward_spec` | `specs.Array` | Scalar `float32` |
| `discount_spec` | `specs.BoundedArray` | From `env.discount_spec()` if available, else `[0.0, 1.0]` scalar |

**TimeStep construction:**

- `reset()` returns a `dm_env.TimeStep` with `step_type=dm_env.StepType.FIRST`, `reward=None`, `discount=1.0`.
- `step(action)` returns a `dm_env.TimeStep` with `step_type=dm_env.StepType.MID` when `done` is falsy, or `dm_env.StepType.LAST` when `done` is truthy [brax/envs/wrappers/dm_env.py:95-103]().
- The `info` dict from `state` is not exposed through the TimeStep interface — it is discarded [brax/envs/wrappers/dm_env.py:97]().
- `render()` calls `image.render_array` at fixed 256×256 resolution [brax/envs/wrappers/dm_env.py:124]().

### Wrapper class hierarchy diagram

```mermaid
classDiagram
    class "gym.Env" {
        +reset()
        +step(action)
        +render()
        +seed(seed)
    }
    class "gym.vector.VectorEnv" {
        +reset()
        +step(action)
        +render()
        +seed(seed)
        +num_envs
    }
    class "dm_env.Environment" {
        +reset() TimeStep
        +step(action) TimeStep
        +observation_spec()
        +action_spec()
        +reward_spec()
        +discount_spec()
    }
    class "GymWrapper" {
        +_env: PipelineEnv
        +observation_space: Box
        +action_space: Box
        +_reset: jit-compiled fn
        +_step: jit-compiled fn
        +_gym_disable_underscore_compat: bool
    }
    class "VectorGymWrapper" {
        +_env: PipelineEnv (batched)
        +num_envs: int
        +observation_space: batched Box
        +action_space: batched Box
        +_gym_disable_underscore_compat: bool
    }
    class "DmEnvWrapper" {
        +_env: PipelineEnv
        +_observation_spec: BoundedArray
        +_action_spec: BoundedArray
        +_reward_spec: Array
        +_discount_spec: BoundedArray
        +_reset: jit-compiled fn
        +_step: jit-compiled fn
    }

    "gym.Env" <|-- "GymWrapper"
    "gym.vector.VectorEnv" <|-- "VectorGymWrapper"
    "dm_env.Environment" <|-- "DmEnvWrapper"
```

Sources: [brax/envs/wrappers/gym.py:28-159](), [brax/envs/wrappers/dm_env.py:28-125]()

### Shared design patterns across all three wrappers

All three wrappers share a common internal pattern:

1. **JIT compilation at construction time.** Both `_reset` and `_step` closures are compiled with `jax.jit(..., backend=self.backend)` in `__init__`. First call triggers actual compilation.
2. **Key management.** A `jax.random.PRNGKey` is stored as `self._key` and advanced on each reset by splitting.
3. **Backend forwarding.** The `backend` parameter is passed directly to `jax.jit`, allowing the user to target a specific hardware backend (e.g., `'gpu'`, `'tpu'`, `'cpu'`).
4. **State caching.** The most recent `State` is stored as `self._state` for use in `render()`.

The internal step closure in all wrappers has the same signature and return shape:

```
# From gym.py and dm_env.py — internal JIT closure pattern
def step(state, action):
    state = self._env.step(state, action)
    info = {**state.metrics, **state.info}
    return state, state.obs, state.reward, state.done, info
```

[brax/envs/wrappers/gym.py:60-64](), [brax/envs/wrappers/dm_env.py:79-83]()

---

## Choosing a Wrapper

| Scenario | Recommended wrapper |
|---|---|
| Single Brax env, PyTorch or Gym-based agent | `GymWrapper` |
| Batched Brax env (already vmapped), vectorized Gym consumer | `VectorGymWrapper` |
| DeepMind Acme or other dm_env consumer | `DmEnvWrapper` |
| PyTorch model computing actions from Brax observations | `jax_to_torch` / `torch_to_jax` |

For configuring and composing the training wrappers (`VmapWrapper`, `EpisodeWrapper`, `AutoResetWrapper`) that typically precede the external wrappers in a full training setup, see [Environment Wrappers](#3.4).

---

# Page: PyTorch Integration

# PyTorch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/experimental/barkour/tutorial.ipynb](brax/experimental/barkour/tutorial.ipynb)
- [brax/io/torch.py](brax/io/torch.py)
- [notebooks/basics.ipynb](notebooks/basics.ipynb)
- [notebooks/training.ipynb](notebooks/training.ipynb)
- [notebooks/training_torch.ipynb](notebooks/training_torch.ipynb)

</details>



This document describes how to use Brax environments with PyTorch for reinforcement learning. Brax is primarily built with JAX, but it provides integration with PyTorch through wrappers that allow seamless conversion between JAX arrays and PyTorch tensors. This enables users to leverage Brax's efficient physics simulations while using PyTorch for model definition, training, and inference.

## Integration Architecture

Brax provides PyTorch integration through a wrapper chain that converts JAX-based Brax environments to PyTorch-compatible interfaces. The integration uses OpenAI Gym as an intermediate protocol.

### PyTorch Integration Data Flow
```mermaid
flowchart TB
    subgraph "brax.envs"
        create["envs.create()"]
        PipelineEnv["PipelineEnv"]
    end

    subgraph "brax.envs.wrappers.gym"
        VectorGymWrapper["VectorGymWrapper"]
        GymWrapper["GymWrapper"]
    end

    subgraph "brax.envs.wrappers.torch"
        TorchWrapper["TorchWrapper"]
    end

    subgraph "PyTorch Training"
        Agent["Agent(nn.Module)"]
        optimizer["optim.Adam"]
        tensors["torch.Tensor"]
    end

    create --> PipelineEnv
    PipelineEnv --> VectorGymWrapper
    VectorGymWrapper --> TorchWrapper
    TorchWrapper --> tensors
    tensors --> Agent
    Agent --> optimizer
```

Sources: [notebooks/training_torch.ipynb:65-67](), [notebooks/training_torch.ipynb:342-347]()
</thinking>

The wrapper chain automatically converts between JAX arrays (used internally by Brax) and PyTorch tensors, enabling seamless integration with PyTorch-based RL algorithms.

## Key Components

### Environment Wrappers

The PyTorch integration relies on three key wrapper classes from the `brax.envs.wrappers` module:

| Wrapper | Purpose | Key Features |
|---------|---------|--------------|
| `gym.GymWrapper` | Single environment Gym interface | Converts Brax env to OpenAI Gym API |
| `gym.VectorGymWrapper` | Vectorized environment Gym interface | Batched environments with `num_envs` property |
| `torch.TorchWrapper` | JAX ↔ PyTorch conversion | Automatic tensor conversion, device placement |

### Wrapper Class Structure
```mermaid
classDiagram
    class PipelineEnv {
        +reset(rng)
        +step(state, action)
        +sys: System
    }
    class VectorGymWrapper {
        +reset()
        +step(action)
        +observation_space
        +action_space
        +num_envs: int
    }
    class TorchWrapper {
        +device: str
        +reset()
        +step(action)
        +_convert_jax_to_torch()
        +_convert_torch_to_jax()
    }
    
    PipelineEnv --> VectorGymWrapper
    VectorGymWrapper --> TorchWrapper
```

The `TorchWrapper` performs automatic conversion between JAX arrays and PyTorch tensors, handling device placement and ensuring compatibility with PyTorch training pipelines.

Sources: [notebooks/training_torch.ipynb:65-67](), [notebooks/training_torch.ipynb:346-347]()

## Setting Up Brax with PyTorch

### Environment Wrapper Chain

The standard setup follows a three-step wrapper chain:

```python
# 1. Create Brax environment
env = envs.create(env_name, batch_size=num_envs, episode_length=episode_length, backend='spring')

# 2. Add Gym interface
env = gym_wrapper.VectorGymWrapper(env)

# 3. Add PyTorch conversion
env = torch_wrapper.TorchWrapper(env, device=device)
```

### Environment Initialization Pattern

After wrapping, the environment requires a warmup step to initialize the conversion layer:

```python
# Environment warmup for tensor conversion
env.reset()
action = torch.zeros(env.action_space.shape).to(device)
env.step(action)
```

This initialization ensures the `TorchWrapper` properly handles tensor shapes and device placement for subsequent interactions.

Sources: [notebooks/training_torch.ipynb:342-352]()

## Implementing Reinforcement Learning with PyTorch

Brax provides an example implementation of Proximal Policy Optimization (PPO) using PyTorch. This implementation shows how to:

1. Define policy and value networks using PyTorch's `nn.Module`
2. Implement PPO-specific functionality (action distribution, advantage calculation, etc.)
3. Train and evaluate the agent on Brax environments

### Agent Structure

The example `Agent` class in the notebook implements:

1. **Neural Networks**: Policy and value function networks using PyTorch
2. **Normalization**: Running statistics for observation normalization
3. **Action Distribution**: Normal distribution followed by tanh transformation
4. **PPO Components**: GAE (Generalized Advantage Estimation), PPO loss calculation

```mermaid
flowchart TB
    subgraph "Agent"
        direction TB
        policy["Policy Network"]
        value["Value Network"]
        norm["Observation Normalization"]
        dist["Action Distribution"]
        
        policy --> dist
        norm --> policy
        norm --> value
    end
    
    subgraph "Training Loop"
        direction TB
        collect["Collect Data"]
        update["Update Networks"]
        eval["Evaluate Agent"]
    end
    
    Agent --> collect
    collect --> update
    update --> eval
    eval --> collect
```

Sources: [notebooks/training_torch.ipynb:94-257]()

### Data Collection and Training

The example notebook includes utilities for:

1. **Data Collection**: Functions to collect trajectories from the environment
2. **Training**: The main training loop that updates the agent's parameters
3. **Evaluation**: Functions to evaluate the agent's performance

Key components:

- `StepData`: A named tuple for storing environment interaction data
- `train_unroll`: Collects batches of environment interactions
- `train`: The main training function that handles the full training loop

Sources: [notebooks/training_torch.ipynb:277-322](), [notebooks/training_torch.ipynb:324-430]()

## Complete Training Example

### Training Workflow Implementation

The `train()` function at [notebooks/training_torch.ipynb:324-430]() demonstrates a complete PPO training implementation:

### Training Loop Architecture
```mermaid
flowchart TB
    subgraph "Setup Phase"
        env_create["envs.create()"]
        wrapper_chain["gym_wrapper + torch_wrapper"]
        agent_init["Agent + torch.jit.script()"]
        optimizer_init["optim.Adam()"]
    end
    
    subgraph "Training Phase"
        data_collection["train_unroll()"]
        normalization["agent.update_normalization()"]
        minibatch_processing["shuffle + batch"]
        loss_computation["agent.loss()"]
        optimizer_update["optimizer.step()"]
    end
    
    subgraph "Evaluation Phase"
        eval_unroll_fn["eval_unroll()"]
        progress_callback["progress_fn()"]
        metrics_collection["episode_reward, sps"]
    end
    
    env_create --> wrapper_chain
    wrapper_chain --> agent_init
    agent_init --> optimizer_init
    optimizer_init --> data_collection
    data_collection --> normalization
    normalization --> minibatch_processing
    minibatch_processing --> loss_computation
    loss_computation --> optimizer_update
    optimizer_update --> eval_unroll_fn
    eval_unroll_fn --> progress_callback
    progress_callback --> data_collection
```

### Key Training Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `num_envs` | 2048 | Parallel environment count |
| `unroll_length` | 5 | Trajectory length per unroll |
| `num_minibatches` | 32 | Training batch subdivision |
| `num_update_epochs` | 4 | PPO update iterations per data batch |
| `learning_rate` | 3e-4 | Adam optimizer learning rate |

The implementation uses `torch.jit.script()` for performance optimization and supports both CPU and GPU training via device specification.

Sources: [notebooks/training_torch.ipynb:324-430](), [notebooks/training_torch.ipynb:354-361]()

## Performance Considerations

### Training Performance

The example notebook demonstrates training the agent on a GPU to accelerate training. Key performance aspects:

- **Vectorized Environments**: Using `VectorGymWrapper` allows running multiple environments in parallel
- **Batch Processing**: Training data is processed in batches for efficiency
- **JIT Compilation**: Using `torch.jit.script` to optimize the agent's computation graph
- **Device Placement**: Explicitly placing tensors on the appropriate device (CPU/GPU)

### Memory Management and Performance

The PyTorch integration includes several performance optimizations:

### Memory Optimization Techniques

| Technique | Implementation | Location |
|-----------|---------------|----------|
| XLA Memory Allocator | `os.environ['XLA_PYTHON_CLIENT_ALLOCATOR'] = 'platform'` | [notebooks/training_torch.ipynb:456]() |
| JIT Compilation | `agent = torch.jit.script(agent.to(device))` | [notebooks/training_torch.ipynb:361]() |
| Gradient Management | `optimizer.zero_grad()` before each update | [notebooks/training_torch.ipynb:422]() |
| Device Placement | Explicit `.to(device)` for tensors | [notebooks/training_torch.ipynb:351]() |

### Performance Metrics

The training example tracks several performance indicators:

- **Training SPS** (Steps Per Second): Environment step throughput during training
- **Evaluation SPS**: Environment step throughput during evaluation  
- **Episode Rewards**: Agent performance metrics
- **Training Loss**: PPO loss components (policy + value + entropy)

These metrics are collected via the `progress_fn` callback and can be used to monitor training efficiency and convergence.

Sources: [notebooks/training_torch.ipynb:454-483](), [notebooks/training_torch.ipynb:376-383]()

## Conclusion

The PyTorch integration in Brax enables users to combine the efficient physics simulation of Brax with the flexibility and ecosystem of PyTorch for reinforcement learning. This integration is particularly useful for researchers who are already familiar with PyTorch or who want to use PyTorch-specific features while taking advantage of Brax's parallelized physics simulation.

The key components that enable this integration are the Gym wrappers and the TorchWrapper, which handle the conversion between JAX arrays and PyTorch tensors. With these components, users can implement a wide range of reinforcement learning algorithms using PyTorch while using Brax environments for simulation.

---

# Page: Gym and DM-Env Compatibility

# Gym and DM-Env Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brax/envs/wrappers/dm_env.py](brax/envs/wrappers/dm_env.py)
- [brax/envs/wrappers/dm_env_test.py](brax/envs/wrappers/dm_env_test.py)
- [brax/envs/wrappers/gym.py](brax/envs/wrappers/gym.py)
- [brax/envs/wrappers/gym_test.py](brax/envs/wrappers/gym_test.py)
- [brax/generalized/base.py](brax/generalized/base.py)
- [brax/io/mjcf_test.py](brax/io/mjcf_test.py)
- [brax/test_data/world_self_collision.xml](brax/test_data/world_self_collision.xml)

</details>



This page documents the external API wrappers that allow Brax environments to be used with the OpenAI Gym and DeepMind DM-Env interfaces. These wrappers are located in `brax/envs/wrappers/` and translate Brax's JAX-native environment API into the conventions expected by each framework.

For documentation on the underlying Brax environment base classes and the training-oriented wrappers (`VmapWrapper`, `EpisodeWrapper`, `AutoResetWrapper`), see the environment wrappers page [3.4](#3.4). For the PyTorch tensor bridge, see [6.1](#6.1).

---

## Overview

Brax environments expose a functional, JAX-native API. The wrappers on this page adapt that API to two popular RL framework conventions:

| Wrapper | Base Class | Target Framework | Location |
|---|---|---|---|
| `GymWrapper` | `gym.Env` | OpenAI Gym (single env) | `brax/envs/wrappers/gym.py` |
| `VectorGymWrapper` | `gym.vector.VectorEnv` | OpenAI Gym (batched env) | `brax/envs/wrappers/gym.py` |
| `DmEnvWrapper` | `dm_env.Environment` | DeepMind DM-Env | `brax/envs/wrappers/dm_env.py` |

All three wrappers accept a `PipelineEnv` instance and an optional `seed` and `backend` argument. Internally, they JIT-compile `reset` and `step` using `jax.jit` with the specified backend.

---

## Wrapper Hierarchy

**Diagram: Class hierarchy of external API wrappers**

```mermaid
graph TD
    PipelineEnv["PipelineEnv\n(brax/envs/base.py)"]

    subgraph gym_wrappers["brax/envs/wrappers/gym.py"]
        GymWrapper["GymWrapper\n(gym.Env)"]
        VectorGymWrapper["VectorGymWrapper\n(gym.vector.VectorEnv)"]
    end

    subgraph dmenv_wrappers["brax/envs/wrappers/dm_env.py"]
        DmEnvWrapper["DmEnvWrapper\n(dm_env.Environment)"]
    end

    PipelineEnv -->|"wrapped by"| GymWrapper
    PipelineEnv -->|"wrapped by"| DmEnvWrapper
    VmapWrapper["VmapWrapper\n(training.py)"] -->|"wrapped by"| VectorGymWrapper
    PipelineEnv -->|"wrapped by"| VmapWrapper
```

Sources: [brax/envs/wrappers/gym.py:28-89](), [brax/envs/wrappers/gym.py:92-158](), [brax/envs/wrappers/dm_env.py:28-124]()

---

## `GymWrapper`

`GymWrapper` wraps a single (unbatched) `PipelineEnv` to comply with the `gym.Env` interface.

### Construction

[brax/envs/wrappers/gym.py:35-65]()

The constructor takes:
- `env: PipelineEnv` — the Brax environment to wrap
- `seed: int = 0` — initial RNG seed
- `backend: Optional[str] = None` — JAX backend passed to `jax.jit`

During construction it:
1. Builds `observation_space` as a `spaces.Box` with bounds `[-inf, inf]` of shape `(observation_size,)`.
2. Builds `action_space` as a `spaces.Box` using `sys.actuator.ctrl_range` for lower/upper bounds.
3. JIT-compiles two inner closures, `_reset` and `_step`, using `jax.jit(..., backend=self.backend)`.

### `_gym_disable_underscore_compat`

[brax/envs/wrappers/gym.py:33]()

Both `GymWrapper` and `VectorGymWrapper` define this class variable as `True`. This tells `gym.register` not to treat the `_reset` and `_step` attributes as signs of a deprecated Gym API, since those names are used internally by the JIT-compiled closures.

### Methods

| Method | Signature | Notes |
|---|---|---|
| `reset()` | `→ obs` | Calls JIT-compiled `_reset`, updates `_state` and `_key` |
| `step(action)` | `→ (obs, reward, done, info)` | `info` is `{**state.metrics, **state.info}` |
| `seed(seed)` | `→ None` | Sets `_key = jax.random.PRNGKey(seed)` |
| `render(mode, width, height)` | `→ np.ndarray \| None` | `'rgb_array'` calls `image.render_array`; other modes delegate to `super()` |

The `reset` and `step` methods return JAX device arrays directly (not NumPy arrays), which is intentional to support PyTorch users who can consume them via the DLPack bridge (see [6.1](#6.1)).

### Render Pipeline

[brax/envs/wrappers/gym.py:80-89]()

`render(mode='rgb_array')` calls `image.render_array(sys, state.pipeline_state, width=width, height=height)`. A `RuntimeError` is raised if `_state` is `None` (i.e., `reset` or `step` has not been called yet).

---

## `VectorGymWrapper`

`VectorGymWrapper` wraps a **batched** Brax environment (one that has a `batch_size` attribute, typically a `VmapWrapper`) to comply with the `gym.vector.VectorEnv` interface.

### Construction

[brax/envs/wrappers/gym.py:99-135]()

The constructor:
1. Validates that the wrapped env has `batch_size`; raises `ValueError` otherwise.
2. Sets `self.num_envs = self._env.batch_size`.
3. Builds batched observation and action spaces using `gym.vector.utils.batch_space`.
4. JIT-compiles `_reset` and `_step` identically to `GymWrapper`.

### Methods

| Method | Signature | Notes |
|---|---|---|
| `reset()` | `→ obs` | Returns batched observations of shape `(num_envs, obs_size)` |
| `step(action)` | `→ (obs, reward, done, info)` | All outputs are batched |
| `seed(seed)` | `→ None` | Same as `GymWrapper` |
| `render(mode, width, height)` | `→ np.ndarray` | Renders all envs, stacks into `(num_envs, H, W, C)` |

### Batched Render

[brax/envs/wrappers/gym.py:148-158]()

For `'rgb_array'` mode, the wrapper extracts each environment's pipeline state via `state.take(i)` and renders them individually, then `np.stack`s the results into a single array.

---

## `DmEnvWrapper`

`DmEnvWrapper` wraps a `PipelineEnv` to comply with the `dm_env.Environment` interface.

### Construction

[brax/envs/wrappers/dm_env.py:31-84]()

The constructor initializes four specs:

| Spec | Source | Fallback |
|---|---|---|
| `_observation_spec` | `env.observation_spec()` if available | `specs.BoundedArray` with `[-inf, inf]` bounds |
| `_action_spec` | `env.action_spec()` if available | `specs.BoundedArray` from `sys.actuator.ctrl_range` |
| `_reward_spec` | Always constructed | `specs.Array(shape=(), dtype=float32)` |
| `_discount_spec` | `env.discount_spec()` if available | `specs.BoundedArray(minimum=0.0, maximum=1.0)` |

This pattern of checking for the spec method before falling back allows wrapped environments that define custom specs to propagate them correctly.

Like the Gym wrappers, it JIT-compiles `_reset` and `_step` via `jax.jit(..., backend=self.backend)`.

### Methods

| Method | Signature | Return Type | Notes |
|---|---|---|---|
| `reset()` | `→ TimeStep` | `dm_env.TimeStep` | `step_type=StepType.FIRST`, `reward=None`, `discount=1.0` |
| `step(action)` | `→ TimeStep` | `dm_env.TimeStep` | `step_type=StepType.MID` or `StepType.LAST` depending on `done` |
| `seed(seed)` | `→ None` | — | Sets `_key` |
| `observation_spec()` | `→ specs.BoundedArray` | — | Returns `_observation_spec` |
| `action_spec()` | `→ specs.BoundedArray` | — | Returns `_action_spec` |
| `reward_spec()` | `→ specs.Array` | — | Returns `_reward_spec` |
| `discount_spec()` | `→ specs.BoundedArray` | — | Returns `_discount_spec` |
| `render()` | `→ np.ndarray` | — | Always renders at 256×256 |

### `TimeStep` Mapping

[brax/envs/wrappers/dm_env.py:86-103]()

```
reset()  → TimeStep(FIRST, reward=None,   discount=1.0, observation=obs)
step()   → TimeStep(MID,   reward=reward, discount=1.0, observation=obs)  # if not done
step()   → TimeStep(LAST,  reward=reward, discount=1.0, observation=obs)  # if done
```

The discount is always `1.0`; Brax environments do not expose a variable discount through this wrapper. The `info` dict from `state.metrics` and `state.info` is computed internally but discarded in `step` ([brax/envs/wrappers/dm_env.py:97]()).

---

## Internal JIT Compilation Pattern

All three wrappers follow the same internal pattern for JIT compilation:

**Diagram: JIT-compiled closure flow**

```mermaid
sequenceDiagram
    participant Caller as "Caller (e.g. RL agent)"
    participant Wrapper as "GymWrapper / VectorGymWrapper / DmEnvWrapper"
    participant JIT as "jax.jit(_reset / _step)"
    participant Env as "PipelineEnv.reset / PipelineEnv.step"

    Caller->>Wrapper: "reset()"
    Wrapper->>JIT: "_reset(self._key)"
    JIT->>Env: "env.reset(key2)"
    Env-->>JIT: "state"
    JIT-->>Wrapper: "(state, obs, key1)"
    Wrapper-->>Caller: "obs"

    Caller->>Wrapper: "step(action)"
    Wrapper->>JIT: "_step(self._state, action)"
    JIT->>Env: "env.step(state, action)"
    Env-->>JIT: "state"
    JIT-->>Wrapper: "(state, obs, reward, done, info)"
    Wrapper-->>Caller: "obs, reward, done, info"
```

Sources: [brax/envs/wrappers/gym.py:53-65](), [brax/envs/wrappers/dm_env.py:72-84]()

The PRNG key is managed statelessly: each call to `_reset` splits the key and returns a new one, which the wrapper stores in `self._key`.

---

## Space and Spec Definitions

**Diagram: Observation and action space/spec construction**

```mermaid
graph LR
    subgraph "GymWrapper / VectorGymWrapper"
        obs_size["env.observation_size"] -->|"np.inf * np.ones(...)"| obs_space["spaces.Box\nobservation_space"]
        ctrl_range["sys.actuator.ctrl_range"] -->|"[:,0] / [:,1]"| act_space["spaces.Box\naction_space"]
    end

    subgraph "DmEnvWrapper"
        obs_spec_check{"env has\nobservation_spec()?"}
        obs_spec_check -->|"yes"| custom_obs["env.observation_spec()"]
        obs_spec_check -->|"no"| fallback_obs["specs.BoundedArray\n(-inf, inf)"]
        act_spec_check{"env has\naction_spec()?"}
        act_spec_check -->|"yes"| custom_act["env.action_spec()"]
        act_spec_check -->|"no"| fallback_act["specs.BoundedArray\nfrom ctrl_range"]
        disc_spec_check{"env has\ndiscount_spec()?"}
        disc_spec_check -->|"yes"| custom_disc["env.discount_spec()"]
        disc_spec_check -->|"no"| fallback_disc["specs.BoundedArray\n(0.0, 1.0)"]
    end
```

Sources: [brax/envs/wrappers/gym.py:47-51](), [brax/envs/wrappers/dm_env.py:39-70]()

---

## Usage Patterns

### Single Environment (Gym)

```
env = envs.create('ant', backend='generalized')
gym_env = GymWrapper(env, seed=42)
obs = gym_env.reset()
obs, reward, done, info = gym_env.step(gym_env.action_space.sample())
```

### Batched Environment (VectorGym)

```
base_env = envs.create('ant')
vmap_env = training.VmapWrapper(base_env, batch_size=256)
vec_env = VectorGymWrapper(vmap_env, seed=0)
obs = vec_env.reset()   # shape: (256, obs_size)
```

Note: `VectorGymWrapper` **requires** the wrapped environment to have a `batch_size` attribute. A plain `PipelineEnv` will cause a `ValueError` at construction. See [3.4](#3.4) for `VmapWrapper` documentation.

### DM-Env

```
env = envs.create('humanoid')
dm_env_instance = DmEnvWrapper(env, seed=0)
timestep = dm_env_instance.reset()       # timestep.step_type == StepType.FIRST
timestep = dm_env_instance.step(action)  # timestep.step_type == StepType.MID or LAST
```

---

## Render Support

| Wrapper | Mode | Output | Source |
|---|---|---|---|
| `GymWrapper` | `'rgb_array'` | `np.ndarray` shape `(H, W, 3)` | `image.render_array(sys, state.pipeline_state, W, H)` |
| `GymWrapper` | other | raises via `super().render()` | — |
| `VectorGymWrapper` | `'rgb_array'` | `np.ndarray` shape `(N, H, W, 3)` | stacked from `state.take(i)` per env |
| `VectorGymWrapper` | other | raises via `super().render()` | — |
| `DmEnvWrapper` | (always rgb) | `np.ndarray` shape `(256, 256, 3)` | `image.render_array(sys, state.pipeline_state, 256, 256)` |

All wrappers raise `RuntimeError` if `render` is called before `reset` or `step`. See [5.2](#5.2) for documentation on the `image.render_array` function itself.

Sources: [brax/envs/wrappers/gym.py:80-89](), [brax/envs/wrappers/gym.py:148-158](), [brax/envs/wrappers/dm_env.py:120-124]()

---

# Page: Development and Deployment

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [docs/release-notes/v0.12.4.md](docs/release-notes/v0.12.4.md)
- [docs/release-notes/v0.12.5.md](docs/release-notes/v0.12.5.md)
- [docs/release-notes/v0.13.0.md](docs/release-notes/v0.13.0.md)
- [docs/release-notes/v0.14.0.md](docs/release-notes/v0.14.0.md)
- [docs/release-notes/v0.14.1.md](docs/release-notes/v0.14.1.md)
- [pyproject.toml](pyproject.toml)

</details>



This page is the section introduction for the tooling that supports Brax's development lifecycle: the package build configuration, dependency declarations, automated test execution, and the release publishing pipeline. For detailed reference, see:

- [Package Structure and Configuration (7.1)](#7.1) — `pyproject.toml`, `MANIFEST.in`, and release history
- [Continuous Integration and Deployment (7.2)](#7.2) — GitHub Actions CI and PyPI workflows

This section does **not** cover runtime physics, environments, or training logic. For those topics, see [Core Physics System (2)](#2), [Environments (3)](#3), and [Reinforcement Learning (4)](#4).

---

## Overview

Brax is distributed as the `brax` PyPI package, built with the [hatchling](https://hatch.pypa.io/) backend. Two GitHub Actions workflows handle automated quality assurance and release publishing. The diagram below shows how these systems connect.

**Brax Development and Deployment Pipeline**

```mermaid
flowchart TD
    src["brax/ source tree"]
    pyproject["pyproject.toml\n(hatchling build config)"]
    ci_workflow[".github/workflows/ci.yml\n(CI workflow)"]
    pypi_workflow[".github/workflows/pypi.yml\n(PyPI release workflow)"]
    pytest["pytest\n(--ignore=brax/v1)"]
    build["python -m build\n(sdist + wheel)"]
    twine["twine upload\n(PyPI)"]
    gh_release["GitHub Release\n(from release-notes file)"]
    vtag["v* git tag"]

    src --> pyproject
    pyproject --> ci_workflow
    pyproject --> pypi_workflow
    ci_workflow --> pytest
    vtag --> pypi_workflow
    pypi_workflow --> gh_release
    pypi_workflow --> build
    build --> twine
```

Sources: [pyproject.toml:1-107](), [.github/workflows/ci.yml:1-29]()

---

## Current Package Identity

| Field | Value |
|---|---|
| Package name | `brax` |
| Current version | `0.14.1` |
| Build backend | `hatchling` |
| Python requirement | `>=3.10` |
| License | Apache 2.0 |
| Development status | Beta (classifier `4 - Beta`) |
| Homepage | `http://github.com/google/brax` |

Sources: [pyproject.toml:5-31]()

---

## Dependency Groups

Brax declares two distinct dependency groups in `pyproject.toml`.

### Runtime Dependencies

These are required for any use of the package.

| Dependency | Notes |
|---|---|
| `jax>=0.4.6`, `jaxlib>=0.4.6` | Core computation backend |
| `mujoco`, `mujoco-mjx` | Physics simulation |
| `flax` | Neural network parameter handling |
| `optax` | Gradient-based optimization |
| `orbax-checkpoint>=0.11.22` | Checkpoint save/load |
| `numpy`, `scipy` | Numerical utilities |
| `Pillow` | Image rendering output |
| `trimesh` | 3D mesh handling |
| `flask`, `flask_cors`, `jinja2` | Web-based HTML viewer serving |
| `tensorboardX` | Training metric logging |
| `absl-py`, `etils`, `jaxopt`, `ml_collections`, `typing-extensions` | Utilities |

Sources: [pyproject.toml:32-54]()

### Development (Optional) Dependencies

Installed via `pip install -e .[develop]`.

| Dependency | Purpose |
|---|---|
| `pytest` | Test runner |
| `transforms3d` | Rotation math testing utilities |
| `gym` | `GymWrapper` / `VectorGymWrapper` tests |
| `dm_env` | `DmEnvWrapper` tests |

Sources: [pyproject.toml:56-62]()

---

## CI Workflow at a Glance

**CI Trigger and Test Matrix**

```mermaid
flowchart LR
    push_main["push to main"]
    pr_main["pull_request to main"]
    ci[".github/workflows/ci.yml"]
    py310["Python 3.10\nubuntu-latest"]
    py311["Python 3.11\nubuntu-latest"]
    install["pip install -e .[develop]"]
    test["pytest --ignore=brax/v1"]

    push_main --> ci
    pr_main --> ci
    ci --> py310
    ci --> py311
    py310 --> install --> test
    py311 --> install --> test
```

The `--ignore=brax/v1` flag excludes the legacy v1 directory, which was removed in `v0.12.4` but the path may still exist in some checkouts.

Sources: [.github/workflows/ci.yml:1-29]()

---

## Release History Summary

The table below summarizes notable changes across recent releases. Full notes are under `docs/release-notes/`.

| Version | File | Key Changes |
|---|---|---|
| `0.14.1` | [docs/release-notes/v0.14.1.md]() | Fix issue #653; add soft-sign clipping in policy network |
| `0.14.0` | [docs/release-notes/v0.14.0.md]() | Custom activation checkpointing; value function coefficient in PPO; adaptive LR; `bootstrap_on_timeout`; `clipping_epsilon_value`; `normalize_observations_mode`; `donate_argnums` for MJX-Warp |
| `0.13.0` | [docs/release-notes/v0.13.0.md]() | Pin `orbax-checkpoint>=0.11.22` to fix breaking change |
| `0.12.5` | [docs/release-notes/v0.12.5.md]() | Fix JSON serialization in checkpointing; fix domain randomization wrapper tracer bug; parametrized normal distribution for PPO; optional pmap disable for PPO reset |
| `0.12.4` | [docs/release-notes/v0.12.4.md]() | MJX API compatibility fix; remove `brax/v1`; deprecation warning in `brax.io.mjcf` pointing users to MJX and MuJoCo Playground |

Sources: [docs/release-notes/v0.14.1.md:1-4](), [docs/release-notes/v0.14.0.md:1-14](), [docs/release-notes/v0.13.0.md:1-3](), [docs/release-notes/v0.12.5.md:1-5](), [docs/release-notes/v0.12.4.md:1-12]()

---

## Subsection Map

```mermaid
graph TD
    dev["7 - Development and Deployment\n(this page)"]
    pkg["7.1 - Package Structure and Configuration\npyproject.toml · MANIFEST.in · release history"]
    cicd["7.2 - Continuous Integration and Deployment\nci.yml (pytest) · pypi.yml (twine)"]

    dev --> pkg
    dev --> cicd
```

- **[7.1 Package Structure and Configuration](#7.1)** covers the full `pyproject.toml` build configuration (hatchling targets, excluded directories, `isort`/`pyink` formatter config), `MANIFEST.in` directives for non-Python assets (XML environment models, STL/OBJ/URDF meshes, CSV data, visualizer JS files), and the release history.

- **[7.2 Continuous Integration and Deployment](#7.2)** covers the `ci.yml` test workflow and the `pypi.yml` release workflow in full detail, including how GitHub Releases are created from `docs/release-notes/` files and how the wheel is built and uploaded with `twine`.

---

# Page: Package Structure and Configuration

# Package Structure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [brax/__init__.py](brax/__init__.py)
- [brax/io/html.py](brax/io/html.py)
- [docs/release-notes/v0.12.1.md](docs/release-notes/v0.12.1.md)
- [docs/release-notes/v0.12.4.md](docs/release-notes/v0.12.4.md)
- [docs/release-notes/v0.12.5.md](docs/release-notes/v0.12.5.md)
- [docs/release-notes/v0.13.0.md](docs/release-notes/v0.13.0.md)
- [docs/release-notes/v0.14.0.md](docs/release-notes/v0.14.0.md)
- [docs/release-notes/v0.14.1.md](docs/release-notes/v0.14.1.md)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the organization of the Brax codebase, its package structure, build configuration, and distribution setup. It covers how the various modules are organized within the repository and how the package is configured for installation and distribution.

For information about the development workflow and CI/CD processes, see [Continuous Integration and Deployment](#7.2). For details about specific functionality within each module, refer to the relevant sections on [Core Physics System](#2), [Environments](#3), and [Reinforcement Learning](#4).

## Package Organization

The Brax repository is organized as a Python package with several main modules that provide different aspects of the physics simulation and reinforcement learning functionality.

### Main Package Structure

```mermaid
graph TD
    subgraph "brax/"
        BASE["base/<br/>Core Physics System"]
        ENVS["envs/<br/>Environment Definitions"]
        TRAINING["training/<br/>RL Algorithms"]
        IO["io/<br/>Serialization & I/O"]
        EXPERIMENTAL["experimental/<br/>Experimental Features"]
        VISUALIZER["visualizer/<br/>Web Visualization"]
        TEST_DATA["test_data/<br/>Test Assets"]
    end
    
    subgraph "Asset Files"
        ENV_ASSETS["envs/assets/*.xml<br/>Environment MJCF Files"]
        BARKOUR_ASSETS["experimental/barkour/<br/>*.csv *.stl *.xml"]
        TEST_ASSETS["test_data/<br/>*.xml *.stl *.obj *.urdf"]
        VIZ_ASSETS["visualizer/*<br/>Web Interface Files"]
    end
    
    subgraph "Configuration"
        MANIFEST["MANIFEST.in<br/>Package Distribution Config"]
        BUILD_CONFIG["Build Configuration<br/>Dependencies & Metadata"]
    end
    
    BASE --> ENV_ASSETS
    ENVS --> ENV_ASSETS
    EXPERIMENTAL --> BARKOUR_ASSETS
    TEST_DATA --> TEST_ASSETS
    VISUALIZER --> VIZ_ASSETS
    
    MANIFEST --> ENV_ASSETS
    MANIFEST --> BARKOUR_ASSETS
    MANIFEST --> TEST_ASSETS
    MANIFEST --> VIZ_ASSETS
```

*Sources: MANIFEST.in, brax/io/__init__.py, brax/training/__init__.py*

### Module Responsibilities

| Module | Purpose | Key Components |
|--------|---------|----------------|
| `brax.base` | Core physics engine data structures and simulation primitives | `System`, `State`, `Motion`, `Transform` |
| `brax.envs` | Environment definitions and factory system | Environment implementations, wrappers, registry |
| `brax.training` | Reinforcement learning algorithms and utilities | PPO, SAC, ES, ARS, APG agents, neural networks |
| `brax.io` | Data serialization and export functionality | JSON/HTML export, model persistence |
| `brax.experimental` | Experimental features and research code | Advanced environments like Barkour |
| `brax.visualizer` | Web-based visualization system | HTML viewer, interactive simulation display |
| `brax.test_data` | Test assets and reference data | MJCF files, meshes, test environments |

*Sources: Based on package structure analysis and MANIFEST.in*

## Distribution Configuration

The package distribution is configured through manifest files that specify which assets and files should be included when the package is built and distributed.

### Asset Inclusion Strategy

```mermaid
graph LR
    subgraph "Source Files"
        PYTHON_CODE["Python Modules<br/>*.py files"]
        MJCF_FILES["MJCF Assets<br/>*.xml files"]
        MESH_FILES["Mesh Assets<br/>*.stl *.obj files"]
        DATA_FILES["Data Files<br/>*.csv *.urdf files"]
        WEB_FILES["Web Interface<br/>visualizer/*"]
    end
    
    subgraph "Distribution Rules"
        MANIFEST_CONFIG["MANIFEST.in<br/>Include/Exclude Rules"]
    end
    
    subgraph "Built Package"
        DIST_PACKAGE["Distributed Package<br/>Ready for Installation"]
    end
    
    subgraph "Excluded Content"
        DOCS_DIR["docs/<br/>Documentation"]
        NOTEBOOKS_DIR["notebooks/<br/>Examples"]
        DATASETS_DIR["datasets/<br/>Training Data"]
    end
    
    PYTHON_CODE --> MANIFEST_CONFIG
    MJCF_FILES --> MANIFEST_CONFIG
    MESH_FILES --> MANIFEST_CONFIG
    DATA_FILES --> MANIFEST_CONFIG
    WEB_FILES --> MANIFEST_CONFIG
    
    MANIFEST_CONFIG --> DIST_PACKAGE
    
    DOCS_DIR -.-> |"Excluded"| MANIFEST_CONFIG
    NOTEBOOKS_DIR -.-> |"Excluded"| MANIFEST_CONFIG
    DATASETS_DIR -.-> |"Excluded"| MANIFEST_CONFIG
```

*Sources: MANIFEST.in*

### Manifest Configuration Details

The distribution configuration excludes development and documentation content while including essential runtime assets:

**Excluded Directories:**
- `docs/` - Documentation files not needed at runtime
- `notebooks/` - Example notebooks kept separate from package
- `datasets/` - Large training datasets not included in distribution

**Included Asset Categories:**
- Environment assets: `brax/envs/assets/*.xml` [MANIFEST.in:5]()
- Experimental assets: `brax/experimental/barkour/*.csv *.stl *.xml` [MANIFEST.in:6]()
- Test data: `brax/test_data/*.xml *.stl *.obj *.urdf` [MANIFEST.in:7]()
- Visualization files: `brax/visualizer/*` [MANIFEST.in:8]()

*Sources: MANIFEST.in:1-9*

## Module Initialization

Each major module uses a standard Python package initialization structure with consistent licensing headers and minimal initialization code.

### Standard Module Pattern

The modules follow a consistent pattern for initialization:

```mermaid
graph TD
    subgraph "Module Structure"
        INIT_FILE["__init__.py<br/>Module Initialization"]
        LICENSE_HEADER["Apache License Header<br/>Copyright Notice"]
        MODULE_IMPORTS["Module Imports<br/>Public API Exports"]
    end
    
    subgraph "Examples"
        IO_INIT["brax/io/__init__.py<br/>I/O Module Init"]
        TRAINING_INIT["brax/training/__init__.py<br/>Training Module Init"]
    end
    
    LICENSE_HEADER --> INIT_FILE
    MODULE_IMPORTS --> INIT_FILE
    
    INIT_FILE --> IO_INIT
    INIT_FILE --> TRAINING_INIT
```

*Sources: brax/io/__init__.py:1-15, brax/training/__init__.py:1-15*

Each module initialization file contains:
1. Apache License 2.0 header with copyright notice
2. Standard license boilerplate text
3. Minimal initialization code (most modules have empty init files beyond licensing)

This pattern ensures consistent licensing across all modules while keeping initialization overhead minimal.

*Sources: brax/io/__init__.py, brax/training/__init__.py*

## Asset Management

The package includes various types of assets that are essential for runtime operation, organized by their purpose and usage patterns.

### Asset Categories and Locations

| Asset Type | Location | File Types | Purpose |
|------------|----------|------------|---------|
| Environment Definitions | `brax/envs/assets/` | `*.xml` | MJCF environment definitions |
| Experimental Assets | `brax/experimental/barkour/` | `*.csv *.stl *.xml` | Research environment data |
| Test Assets | `brax/test_data/` | `*.xml *.stl *.obj *.urdf` | Testing and validation |
| Visualization | `brax/visualizer/` | Various web files | Browser-based simulation viewer |

The asset inclusion strategy ensures that all runtime dependencies are available when the package is installed, while excluding development-only content to keep the distribution size manageable.

*Sources: MANIFEST.in:5-8*

---

# Page: Continuous Integration and Deployment

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)

</details>



This page documents the two GitHub Actions workflows that govern automated testing and package distribution for the Brax repository: the CI workflow (`ci.yml`) and the PyPI release workflow (`pypi.yml`). For information about the package's build configuration, dependency groups, and version history, see [Package Structure and Configuration](#7.1).

---

## Workflows at a Glance

| Workflow file | Name | Trigger | Purpose |
|---|---|---|---|
| `.github/workflows/ci.yml` | `CI` | Push or PR to `main` | Run the test suite across multiple Python versions |
| `.github/workflows/pypi.yml` | `pypi` | Push of `v*` tag, or manual dispatch | Build and publish the package to PyPI; create a GitHub release |

---

## CI Workflow

**File:** [.github/workflows/ci.yml:1-29]()

The CI workflow runs on every push to `main` and on every pull request targeting `main`. It uses a matrix strategy across two Python versions to catch compatibility regressions.

### Trigger Conditions

[.github/workflows/ci.yml:6-8]()

```
push:
  branches: [ main ]
pull_request:
  branches: [ main ]
```

### Matrix Strategy

[.github/workflows/ci.yml:14-16]()

| Dimension | Values |
|---|---|
| `python-version` | `3.10`, `3.11` |
| `fail-fast` | `false` (all matrix entries run regardless of individual failures) |

### Steps

[.github/workflows/ci.yml:17-28]()

| Step | Action / Command |
|---|---|
| Checkout | `actions/checkout@v2` |
| Set up Python | `actions/setup-python@v1` with the matrix Python version |
| Install dependencies | `pip install -e .[develop]` (editable install with dev extras) |
| Run tests | `pytest --ignore=brax/v1` |

The `--ignore=brax/v1` flag explicitly excludes the legacy `brax/v1` directory from the test run.

**CI Workflow Diagram**

```mermaid
flowchart TD
    T1["push to main"] --> TRIGGER
    T2["pull_request to main"] --> TRIGGER
    TRIGGER["workflow: CI"] --> MATRIX["matrix strategy\nfail-fast: false"]
    MATRIX --> PY310["python-version: '3.10'"]
    MATRIX --> PY311["python-version: '3.11'"]
    PY310 --> STEPS_A
    PY311 --> STEPS_B

    subgraph STEPS_A["Job: build (3.10)"]
        A1["actions/checkout@v2"]
        A2["actions/setup-python@v1"]
        A3["pip install -e .[develop]"]
        A4["pytest --ignore=brax/v1"]
        A1 --> A2 --> A3 --> A4
    end

    subgraph STEPS_B["Job: build (3.11)"]
        B1["actions/checkout@v2"]
        B2["actions/setup-python@v1"]
        B3["pip install -e .[develop]"]
        B4["pytest --ignore=brax/v1"]
        B1 --> B2 --> B3 --> B4
    end
```

Sources: [.github/workflows/ci.yml:1-29]()

---

## PyPI Release Workflow

**File:** [.github/workflows/pypi.yml:1-46]()

The release workflow publishes a new version of Brax to PyPI and creates a corresponding GitHub release. It is triggered either by pushing a tag matching `v*` (e.g., `v0.11.0`) or via manual `workflow_dispatch`.

### Trigger Conditions

[.github/workflows/pypi.yml:6-9]()

```
push:
  tags: "v*"
workflow_dispatch:
```

### Permissions

[.github/workflows/pypi.yml:14-15]()

The `deploy` job requires `contents: write` permission in order to create GitHub releases.

### Steps

[.github/workflows/pypi.yml:17-46]()

| Step | Action / Command | Notes |
|---|---|---|
| Checkout | `actions/checkout@v2` | Full repo checkout |
| Set up Python | `actions/setup-python@v1` with `python-version: "3.13"` | Fixed at 3.13 for publishing |
| Create Release | `actions/create-release@latest` | Uses `GITHUB_TOKEN`; reads release notes from `docs/release-notes/<tag>.md` |
| Install dependencies | `pip install uv` then `uv pip install --system -e ".[dev]"` and `uv pip install --system build twine` | Uses `uv` for fast installation |
| Build | `python -m build` | Produces sdist and wheel in `dist/` |
| Publish | `twine upload dist/*` | Uses `PYPI_USERNAME` and `PYPI_API_TOKEN` secrets |

### Secrets and Tokens

| Secret | Purpose |
|---|---|
| `GITHUB_TOKEN` | Automatically provided by Actions; used to create the GitHub release |
| `PYPI_USERNAME` | PyPI account username (stored as a repository secret) |
| `PYPI_API_TOKEN` | PyPI API token for authentication (stored as a repository secret) |

### Release Notes Convention

The `Create Release` step reads its `body_path` from:

```
docs/release-notes/${{ github.ref_name }}.md
```

This means a file matching the exact tag name (e.g., `docs/release-notes/v0.11.0.md`) must exist in the repository before the tag is pushed for the release body to populate correctly.

**PyPI Release Workflow Diagram**

```mermaid
flowchart TD
    TAG["push tag: v*"] --> WORKFLOW
    DISPATCH["workflow_dispatch"] --> WORKFLOW
    WORKFLOW["workflow: pypi\njob: deploy\nruns-on: ubuntu-latest\npermissions: contents write"]

    WORKFLOW --> STEP1["actions/checkout@v2"]
    STEP1 --> STEP2["actions/setup-python@v1\npython-version: 3.13"]
    STEP2 --> STEP3["actions/create-release@latest\nbody_path: docs/release-notes/TAG.md\ntoken: GITHUB_TOKEN"]
    STEP3 --> STEP4["pip install uv\nuv pip install -e .[dev]\nuv pip install build twine"]
    STEP4 --> STEP5["python -m build\n→ dist/"]
    STEP5 --> STEP6["twine upload dist/*\nPYPI_USERNAME + PYPI_API_TOKEN"]
```

Sources: [.github/workflows/pypi.yml:1-46]()

---

## End-to-End Release Process

The following diagram shows the full lifecycle from a developer tagging a release to the package appearing on PyPI.

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant ACTIONS as "GitHub Actions"
    participant PYPI as "PyPI"

    DEV->>GH: "git push tag v*"
    GH->>ACTIONS: "trigger: pypi.yml"
    ACTIONS->>GH: "Create GitHub Release\n(body from docs/release-notes/vX.Y.Z.md)"
    ACTIONS->>ACTIONS: "python -m build → dist/"
    ACTIONS->>PYPI: "twine upload dist/*"
    PYPI-->>DEV: "package available"
```

Sources: [.github/workflows/pypi.yml:1-46]()

---

## Key Differences Between the Two Workflows

| Property | `ci.yml` | `pypi.yml` |
|---|---|---|
| Trigger | Push/PR to `main` | `v*` tag push or manual dispatch |
| Python versions | `3.10`, `3.11` (matrix) | `3.13` (fixed) |
| Dependency install tool | `pip` | `uv` + `pip` |
| Dependency group | `.[develop]` | `.[dev]` + `build` + `twine` |
| Artifacts produced | Test results | sdist + wheel + GitHub release |
| External publish | None | PyPI via `twine` |
| Required permissions | Default (read) | `contents: write` |
| Tests run | `pytest --ignore=brax/v1` | None |

Sources: [.github/workflows/ci.yml:1-29](), [.github/workflows/pypi.yml:1-46]()