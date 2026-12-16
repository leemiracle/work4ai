<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 4 Entities · fetched 2026-11-19 -->

# Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/base_entity.py](genesis/engine/entities/base_entity.py)
- [genesis/engine/entities/emitter.py](genesis/engine/entities/emitter.py)
- [genesis/engine/entities/mpm_entity.py](genesis/engine/entities/mpm_entity.py)
- [genesis/engine/entities/particle_entity.py](genesis/engine/entities/particle_entity.py)
- [genesis/engine/entities/pbd_entity.py](genesis/engine/entities/pbd_entity.py)
- [genesis/engine/entities/rigid_entity/rigid_entity.py](genesis/engine/entities/rigid_entity/rigid_entity.py)
- [genesis/engine/entities/rigid_entity/rigid_geom.py](genesis/engine/entities/rigid_entity/rigid_geom.py)
- [genesis/engine/entities/rigid_entity/rigid_link.py](genesis/engine/entities/rigid_entity/rigid_link.py)
- [genesis/engine/entities/sph_entity.py](genesis/engine/entities/sph_entity.py)
- [genesis/engine/mesh.py](genesis/engine/mesh.py)
- [genesis/options/morphs.py](genesis/options/morphs.py)
- [genesis/styles.py](genesis/styles.py)
- [genesis/utils/mesh.py](genesis/utils/mesh.py)

</details>



In Genesis, an **Entity** is the primary abstraction for any physical object within a `gs.Scene`. Entities serve as the bridge between high-level user definitions (like URDF files or mesh geometries) and the low-level physics solvers (Rigid, MPM, SPH, PBD, etc.) that simulate them.

## Entity Architecture Overview

The simulation lifecycle begins when a user calls `scene.add_entity()`. This method takes a `Morph` (defining geometry/structure) and a `Material` (defining physical properties) to instantiate a specific subclass of `Entity`. Each entity is assigned a unique `uid` and an index `idx` within the scene [genesis/engine/entities/base_entity.py:32-55]().

### Mapping Entities to Solvers
The choice of `Material` and `Morph` typically determines which solver will manage the entity's physics. The `Entity` base class maintains a reference to its assigned `solver` [genesis/engine/entities/base_entity.py:51-51]().

| Entity Category | Base Class | Primary Solvers | Typical Use Cases |
| :--- | :--- | :--- | :--- |
| **Rigid/Kinematic** | `KinematicEntity` | `RigidSolver`, `KinematicSolver` | Robots, props, static terrain, kinematic tools. |
| **Particle-based** | `ParticleEntity` | `MPMSolver`, `SPHSolver`, `PBDSolver` | Deformable objects, liquids, cloth, sand, snow. |
| **Specialized** | `FEMEntity`, `ToolEntity` | `FEMSolver`, `ToolSolver` | Volumetric elastic bodies, differentiable tools. |

### System Data Flow
The following diagram illustrates how user-defined assets are transformed into code entities and distributed to the appropriate simulation backends.

**Asset to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Asset Space"
        A[""robot.urdf""]
        B[""water.obj""]
        C[""cloth.mesh""]
    end

    subgraph "Code Entity Space (genesis/engine/entities/)"
        RE["RigidEntity (rigid_entity.py)"]
        PE["MPMEntity (mpm_entity.py)"]
        PBD["PBD2DEntity (pbd_entity.py)"]
    end

    subgraph "Solver Space (genesis/engine/solvers/)"
        RS["RigidSolver (rigid_solver.py)"]
        MS["MPMSolver (mpm_solver.py)"]
        PS["PBDSolver (pbd_solver.py)"]
    end

    A -- "gs.morphs.URDF" --> RE
    B -- "gs.materials.Liquid" --> PE
    C -- "gs.materials.PBD.Cloth" --> PBD

    RE -- "add_entity()" --> RS
    PE -- "add_entity()" --> MS
    PBD -- "add_entity()" --> PS
```
Sources: [genesis/engine/entities/base_entity.py:27-56](), [genesis/engine/entities/rigid_entity/rigid_entity.py:70-92](), [genesis/engine/entities/mpm_entity.py:24-83](), [genesis/engine/entities/particle_entity.py:34-79]()

---

## Rigid & Kinematic Entities

`KinematicEntity` is the base class for articulated rigid-body systems, handling morphology, Forward Kinematics (FK), and Jacobians [genesis/engine/entities/rigid_entity/rigid_entity.py:70-92](). `RigidEntity` subclasses it to enable full dynamics.

- **Loading**: Supports URDF, MJCF, and other articulated formats through description parsing.
- **Data Model**: Managed through a hierarchy of `KinematicLink`/`RigidLink`, `RigidJoint`, and `RigidGeom` [genesis/engine/entities/rigid_entity/rigid_link.py:23-44](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-52]().
- **Inertia**: Computes mass properties from geometry or parses them from asset files [genesis/engine/entities/rigid_entity/rigid_link.py:23-45]().
- **Actuation**: Provides methods for PD control and force/velocity commands [genesis/engine/entities/rigid_entity/rigid_entity.py:112-125]().

For details, see [Rigid & Kinematic Entities](#4.1).

**Rigid Data Hierarchy**
```mermaid
graph BT
    subgraph "Entity Components (genesis/engine/entities/rigid_entity/)"
        RJ["RigidJoint"]
        RG["RigidGeom"]
        RL["RigidLink"]
    end

    subgraph "Top Level"
        RE["RigidEntity"]
    end

    RG --> RL
    RJ --> RL
    RL --> RE
```
Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-92](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-44](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-52]()

---

## Particle-Based Entities

Genesis uses a `ParticleEntity` base class for entities simulated by MPM, SPH, and PBD solvers [genesis/engine/entities/particle_entity.py:34-79]().

- **Sampling**: Supports multiple strategies including `regular`, `random`, and `pbs` (Poisson Disk Sampling) [genesis/engine/entities/particle_entity.py:149-175]().
- **MPMEntity**: Tracks deformation gradients and supports muscle actuation modes [genesis/engine/entities/mpm_entity.py:24-95]().
- **SPHEntity**: Optimized for fluids, tracking density and pressure [genesis/engine/entities/sph_entity.py:10-40]().
- **PBD Entities**: Specialized classes like `PBDBaseEntity` for cloth and elastic bodies [genesis/engine/entities/pbd_entity.py:11-15]().
- **Rendering**: Implements mesh skinning to visualize particle deformations on a surface mesh [genesis/engine/entities/particle_entity.py:84-91]().

For details, see [Particle-Based Entities (MPM, SPH, PBD)](#4.2).

Sources: [genesis/engine/entities/particle_entity.py:34-116](), [genesis/engine/entities/mpm_entity.py:24-95](), [genesis/engine/entities/sph_entity.py:10-40](), [genesis/engine/entities/pbd_entity.py:11-47]()

---

## Specialized Entities

Genesis supports several specialized entity types for specific simulation requirements:

- **FEMEntity**: Used for high-fidelity volumetric elastic simulation.
- **ToolEntity**: A specialized entity for differentiable manipulation, allowing gradients to flow through mesh kinematics.
- **DroneEntity**: A rigid entity extension with propeller thrust and torque models.
- **HybridEntity**: Designed for rigid-soft coupling, such as a rigid skeleton driving a soft MPM body.
- **Emitter**: A specialized object for dynamic particle generation during simulation [genesis/engine/entities/emitter.py:10-28]().

For details, see [Specialized Entities (FEM, Hybrid, Drone, Tool, Avatar)](#4.3).

Sources: [genesis/engine/entities/emitter.py:10-28](), [genesis/options/morphs.py:50-68]()

---

## Entity State & Lifecycle

The `Entity` lifecycle is tightly coupled with the `Scene` and `Solver` build process.

1.  **Morphing**: Geometries are defined using `gs.options.morphs`, which handle scale, initial pose, and coordinate transforms [genesis/options/morphs.py:70-128]().
2.  **Building**: During `scene.build()`, entities are added to their respective solvers where their fields (particles, links, geoms) are allocated [genesis/engine/entities/base_entity.py:119-121](), [genesis/engine/entities/particle_entity.py:182-187]().
3.  **State Querying**: Entities provide high-level APIs to query their current state (position, velocity, etc.) from the underlying solver's data-oriented fields [genesis/engine/entities/rigid_entity/rigid_link.py:104-160](), [genesis/engine/entities/sph_entity.py:122-138]().

Sources: [genesis/engine/entities/base_entity.py:32-72](), [genesis/engine/entities/particle_entity.py:34-116](), [genesis/options/morphs.py:70-128]()

---

