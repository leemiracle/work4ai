<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+namespace-alias-warning-location-6b2d9e41.fixed.md
- changelog/4516.deprecated.1.md
- docs/concepts/articulations.rst
- docs/migration.rst
- docs/solvers/mujoco.rst
- newton/_src/sim/enums.py
- newton/_src/sim/model.py
- newton/_src/solvers/coupled/model_view.py
- newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py
- newton/_src/solvers/kamino/solver_kamino.py
- newton/_src/solvers/mujoco/joint_springs.py
- newton/_src/solvers/solver.py
- newton/_src/utils/deprecation.py
- newton/tests/test_cable.py
- newton/tests/test_joint_springs.py

</details>



## Purpose and Scope

This page provides a high-level overview of Newton's core architecture, explaining how the major components interact to enable physics simulation. It outlines the data flow from model construction through simulation execution, the separation between static scene definitions and dynamic state, and the common solver interface.

For detailed technical information, see the child pages:
- [Model and ModelBuilder System](#2.1) — Constructing simulation models, the finalization process, and the `Model` structure.
- [State and Control Objects](#2.2) — Managing dynamic simulation state (`State`) and actuation inputs (`Control`).
- [Physics Solver Architecture](#2.3) — The common solver interface and double-buffering simulation pattern.
- [Collision Detection and Contact Handling](#2.4) — The `CollisionPipeline` architecture and contact generation.
- [Articulations and Kinematics](#2.5) — Articulation grouping, forward kinematics (`eval_fk`), and inverse kinematics (`eval_ik`).
- [Multi-World Simulation and Batching](#2.6) — Parallel environment simulation and world replication.
- [Custom Attributes System](#2.7) — Extensibility system for solver-specific or user-defined properties.
- [Sites and Abstract Markers](#2.8) — Attaching abstract reference points to bodies for sensors and targets.

Sources: [newton/_src/sim/model.py:27-46](), [newton/_src/sim/builder.py:58-71]()

## System Overview

Newton uses a pipeline architecture that separates model construction via `ModelBuilder`, static scene definitions managed by `Model`, dynamic state management via `State` and `Control`, and physics computation through `SolverBase` subclasses [CHANGELOG.md:32-34]().

Title: Core Architecture Class Relationship

```mermaid
graph TB
subgraph Construction["Construction Phase"]
    Builder["ModelBuilder<br/>newton.ModelBuilder"]
end

subgraph Static["Static Scene Definition"]
    Model["Model<br/>newton.Model"]
end

subgraph Dynamic["Dynamic Simulation Data"]
    State["State<br/>newton.State"]
    Control["Control<br/>newton.Control"]
    Contacts["Contacts<br/>newton.Contacts"]
end

subgraph Solvers["Physics Computation"]
    SolverBase["SolverBase<br/>newton.solvers.SolverBase"]
end

Builder -->|"finalize(device)"| Model
Model -->|"state()"| State
Model -->|"control()"| Control
Model -->|"contacts()"| Contacts
Model --> SolverBase
State -->|"state_in / out"| SolverBase
Control -->|"control"| SolverBase
Contacts -->|"contacts"| SolverBase
```

Sources: [newton/_src/sim/model.py:134-155](), [newton/_src/sim/builder.py:70-71]()

## Data Flow Pipeline

Newton's execution model transitions through distinct phases from asset loading to runtime stepping using a double-buffering pattern across `State` instances.

Title: Simulation Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Builder as "ModelBuilder"
    participant Model as "Model"
    participant Solver as "SolverBase"
    participant State0 as "State (0)"
    participant State1 as "State (1)"
    
    User->>Builder: add_link() / add_mjcf() / add_usd()
    User->>Builder: finalize(device="cuda")
    Builder->>Model: Create immutable Model
    User->>Model: state_0 = model.state()
    User->>Model: state_1 = model.state()
    loop Simulation Loop
        User->>Model: model.collide(state_0, contacts)
        User->>Solver: solver.step(state_0, state_1, control, contacts, dt)
        User->>User: state_0, state_1 = state_1, state_0
    end
```

Sources: [newton/_src/sim/builder.py:70-71](), [newton/_src/sim/model.py:140-155]()

## Core Architectural Sub-Topics

### 2.1 Model and ModelBuilder System
The `ModelBuilder` class provides a mutable API for incrementally assembling rigid bodies, joints, collision shapes, and deformable elements programmatically or via file importers (MJCF, URDF, USD) [newton/_src/sim/builder.py:4-89](). Calling `finalize()` processes these components, validates inertias, applies graph coloring, and compiles them into an immutable `Model` object stored on the target Warp device [newton/_src/sim/builder.py:49-71](). For details, see [Model and ModelBuilder System](#2.1).

Sources: [newton/_src/sim/builder.py:4-89](), [newton/_src/sim/model.py:134-155]()

### 2.2 State and Control Objects
Dynamic simulation data is managed via separate container objects instantiated from the `Model`. The `State` object holds time-varying vectors such as body poses (`body_q`), body velocities (`body_qd`), joint coordinates (`joint_q`), and particle states [newton/_src/sim/model.py:140-143](). The `Control` object holds external forces, torques, and joint actuation targets [newton/_src/sim/model.py:151-155](). For details, see [State and Control Objects](#2.2).

Sources: [newton/_src/sim/model.py:140-155]()

### 2.3 Physics Solver Architecture
Newton implements a common solver interface (`SolverBase`) shared across specialized backends including MuJoCo (`SolverMuJoCo`), XPBD, VBD, Implicit MPM, and Kamino [CHANGELOG.md:11-49](). Solvers operate using a double-buffering pattern between input and output `State` objects to prevent in-place mutation during step evaluation. For details, see [Physics Solver Architecture](#2.3).

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:41-45](), [newton/_src/solvers/solver.py:197-227]()

### 2.4 Collision Detection and Contact Handling
The collision subsystem (`CollisionPipeline`) coordinates broad phase culling (using spatial hashing or bounding volume hierarchies), narrow phase primitive tests (GJK/MPR), and contact reduction routines to populate the `Contacts` container [CHANGELOG.md:11-16](). For details, see [Collision Detection and Contact Handling](#2.4).

Sources: [newton/_src/sim/contacts.py:1-25](), [CHANGELOG.md:11-16]()

### 2.5 Articulations and Kinematics
Articulated rigid body trees are organized into independent kinematic chains and evaluated using forward kinematics (`eval_fk`) and inverse kinematics routines [docs/concepts/articulations.rst:38-47](). Graph coloring algorithms group independent joints and bodies to enable parallel execution on GPU architectures [newton/_src/sim/builder.py:69-75](). For details, see [Articulations and Kinematics](#2.5).

Sources: [docs/concepts/articulations.rst:38-47](), [newton/_src/sim/builder.py:69-75]()

### 2.6 Multi-World Simulation and Batching
Newton supports parallel simulation of thousands of identical or heterogeneous isolated environments within a single `Model` instance by indexing entities using world IDs [newton/_src/sim/model.py:143-151](). Spatial offsetting utilities replicate and lay out environments efficiently [newton/_src/sim/builder.py:61-61](). For details, see [Multi-World Simulation and Batching](#2.6).

Sources: [newton/_src/sim/model.py:143-151](), [newton/_src/sim/builder.py:61-61]()

### 2.7 Custom Attributes System
The custom attributes framework allows developers and solver backends to attach user-defined or solver-specific properties to model components (such as bodies, shapes, or equality constraints) with defined frequency categories [newton/_src/sim/model.py:157-167](). For details, see [Custom Attributes System](#2.7).

Sources: [newton/_src/sim/model.py:157-167]()

### 2.8 Sites and Abstract Markers
The Sites system enables the attachment of abstract reference frames and markers to rigid bodies. These markers serve as anchor points for sensors, inverse kinematics targets, and runtime debugging visualizations without adding physical mass or collision geometry. For details, see [Sites and Abstract Markers](#2.8).

Sources: [newton/_src/sim/model.py:134-155]()

---

