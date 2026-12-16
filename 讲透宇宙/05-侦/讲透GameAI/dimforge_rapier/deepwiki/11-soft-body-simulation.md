<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 11 Soft Body Simulation · fetched 2026-11-12 -->

# Soft Body Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Cargo.toml
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml
- src/dynamics/mod.rs

</details>



This section (11) covers the **soft-body subsystem** within the Rapier physics engine, located primarily in the `src/dynamics/soft_body` directory. Soft bodies are deformable physical entities such as ropes, cloth, and volumetric meshes, which coexist and interact seamlessly with rigid bodies, joints, and collision systems in Rapier's simulation environment.

Soft bodies extend Rapier's core dynamics system by introducing new types of bodies and interactions that simulate flexible, deformable materials. They integrate tightly with existing physics pipeline stages including collision detection, constraint solving, and event handling.

This page serves as a **parent overview** of the soft-body module, highlighting its major components and their roles at a high level. For detailed technical explanations and API references, this page links down to three dedicated child pages that explore the model, solving algorithms, contacts, clusters, and tearing features in depth.

---

## Overview of the Soft-Body Subsystem

The soft-body subsystem enables the simulation of deformable objects alongside rigid bodies. This includes:

- **Deformable ropes and cloth** that bend and stretch under forces.
- **Volumetric soft bodies** which maintain volume constraints, allowing realistic elastic behaviors.
- **Soft-body clusters**, which are rigid proxies representing soft bodies in the wider physics system, allowing attachment of joints and colliders.
- **Deformable colliders**, which allow collision shapes to be bound to soft bodies and update dynamically with deformation.
- **Plasticity and tearing**, supporting permanent deformation and cutting of soft bodies during simulation.

All these entities and behaviors are managed primarily through the `SoftBodySet` container. Soft bodies themselves are instances of the `SoftBody` struct, created and configured using the `SoftBodyBuilder`. This design allows flexible definition of soft bodies with custom geometry, materials, and solver options, alongside efficient simulation and interactions.

Soft bodies integrate fully into Rapier's `PhysicsWorld` and `PhysicsPipeline` stepping methods, providing a unified simulation that can mix rigid and deformable dynamic content.

---

## Key Concepts and Relationships

The soft-body subsystem introduces several new core concepts to Rapier, summarized as follows:

```mermaid
flowchart TD
  SBSet["SoftBodySet"]
  SoftBody["SoftBody"]
  Builder["SoftBodyBuilder"]
  Cluster["SoftBody Cluster (SoftFrame bodies)"]
  DeformCol["Deformable Colliders (SoftMeshBinding)"]
  Solver["SoftBody Solvers"]
  TearEvent["SoftBodyTearEvent"]

  Builder --> SoftBody
  SoftBodySet["SoftBodySet"] --> SoftBody
  SoftBodySet --> Cluster
  SoftBodySet --> DeformCol
  SoftBodySet --> Solver
  SoftBodySet --> TearEvent

  SoftBody -. generates .-> TearEvent
  DeformCol -. binds -.-> SoftBody
  Cluster -. proxies rigid bodies -.-> SoftBodySet
  Solver -. computes deformation -.-> SoftBody

  classDef entity fill:#fff, stroke:#333, stroke-width:1px;
  class SBSet,SoftBody,Builder,Cluster,DeformCol,Solver,TearEvent entity;
```

- The **`SoftBody`** struct represents a deformable body instance, holding its geometry, state, constraints, and solver data.
- The **`SoftBodySet`** is a container managing all soft bodies and related structures in the physics world.
- The **`SoftBodyBuilder`** provides a way to construct soft bodies with specific settings, materials, and initial configurations.
- **Soft-body clusters** (also called SoftFrame bodies) act as rigid proxies for attachments, enabling joints and colliders to reference soft bodies indirectly.
- **Deformable colliders** are special colliders bound to soft bodies via `SoftMeshBinding`, allowing collision meshes to deform with the soft body.
- The **soft body solvers** control how shape-matching, volume preservation, plasticity, and FEM-based deformation computations are performed.
- **Tearing events** notify when a soft body undergoes a tear or cut, and torn fragments may become new soft bodies.

This cohesive, modular design allows flexible soft body definition, interaction with rigid components, and extensible solving approaches.

---

## Major Child Topics

The soft-body subsystem's complexity is delegated into three detailed child pages:

| Child Page | Description |
|------------|-------------|
| [Soft Body Model and Construction](#11.1) | Covers the `SoftBody`, `SoftBodySet`, and `SoftBodyBuilder` types; handle management; soft-body creation; geometry, mesh, and material representations; and the stepping lifecycle. |
| [Soft Body Solving: Shape Matching, Volume and FEM](#11.2) | Examines the constraint solvers driving deformation: shape matching, volume constraints, plasticity, solver parallel coloring, integration techniques, and the experimental Finite Element Method (FEM) solver feature. |
| [Soft Body Contacts, Clusters and Tearing](#11.3) | Details contact handling for soft bodies, deformable collision meshes with `SoftMeshBinding`, cluster rigid proxies enabling joints/colliders, and tearing/cutting mechanisms generating `SoftBodyTearEvent`s. |

Each child page dives deeply into the related code entities, data structures, and algorithms.

---

## Integration with the Rapier Ecosystem

Soft bodies operate as a **first-class simulation component** alongside rigid bodies and joints in Rapier. Their state is stored in `SoftBodySet`, similar to `RigidBodySet` for rigid bodies, and the physics stepping pipeline is extended to update soft bodies each frame.

The integration includes:

- Collision detection supporting deformable colliders and interactions between soft and rigid bodies.
- Solver stages handling both rigid and soft constraints, including specialized soft-body constraints.
- Event handling extended to deliver tearing and cutting events.
- Support in `PhysicsWorld` as a top-level container entity.
- Debug rendering extensions to visualize soft bodies and their deformation states.

This tight coupling allows simulation scenarios combining rigid and soft dynamic elements without sacrificing performance or modularity.

---

## Summary

The soft-body subsystem in Rapier adds powerful flexible body simulation with ropes, cloth, volumetric objects, and advanced interaction features. Its core types (`SoftBody`, `SoftBodySet`, `SoftBodyBuilder`), solvers, contact handling, and event systems form an evolving but mature framework to support deformable physics in both 2D and 3D.

Users and developers interested in soft bodies should refer to the dedicated child pages for:

- Model definitions and setup
- Solver algorithms and integrations
- Contact management, clustering, and tearing functionality

Together these provide the necessary API and architecture details to build and customize soft body simulations within Rapier.

---

## References / Sources

- `src/dynamics/mod.rs:33-35,55-55` (soft body module re-export and mod declaration)
- `CHANGELOG.md:1-58` (v0.36.0 soft body features and integration notes)
- `crates/rapier_testbed2d/Cargo.toml:31-34` (soft-body fem feature)
- `crates/rapier_testbed3d/Cargo.toml:31-34` (soft-body fem feature)
- `crates/rapier_testbed2d-f64/Cargo.toml:31-34` (soft-body fem feature)
- `crates/rapier_testbed3d-f64/Cargo.toml:31-34` (soft-body fem feature)

---

# Additional Diagrams Bridging Namespaces

```mermaid
%% Diagram 1: Soft-body core types and their code file origins
flowchart TD
  SoftBody["SoftBody"]
  SoftBodySet["SoftBodySet"]
  SoftBodyBuilder["SoftBodyBuilder"]
  SoftMeshBinding["SoftMeshBinding"]
  SoftBodyTearEvent["SoftBodyTearEvent"]
  SoftFrame["SoftFrame (RigidBodyType variant)"]
  SolverFem["SoftBodySolver::Fem (experimental)"]

  SoftBodySet -. manages .-> SoftBody
  SoftBodyBuilder -. builds .-> SoftBody
  SoftMeshBinding -. deformable collider binding .-> SoftBody
  SoftBody -. emits .-> SoftBodyTearEvent
  SoftFrame -. rigid proxy cluster .-> SoftBodySet
  SoftBody -. solver option .-> SolverFem

  note right of SoftBodySet
    Key container for all soft-body
    related entities and solvers.
  endnote

  style SoftBody fill:#fff,stroke:#333
  style SoftBodySet fill:#fff,stroke:#333
  style SoftBodyBuilder fill:#fff,stroke:#333
  style SoftMeshBinding fill:#fff,stroke:#333
  style SoftBodyTearEvent fill:#fff,stroke:#333
  style SoftFrame fill:#fff,stroke:#333
  style SolverFem fill:#fff,stroke:#333
```

```mermaid
%% Diagram 2: Soft body subsystem lifecycle & interactions within Rapier pipeline

flowchart LR
  PhysicsWorld["PhysicsWorld (top-level wrapper)"]
  SoftBodySet["SoftBodySet"]
  RigidBodySet["RigidBodySet"]
  JointSet["ImpulseJointSet"]
  CollisionPipeline["CollisionPipeline"]
  Solver["PhysicsPipeline::step() solver"]
  EventHandler["EventHandler & soft body tear events"]

  PhysicsWorld --> SoftBodySet
  PhysicsWorld --> RigidBodySet
  PhysicsWorld --> JointSet

  SoftBodySet -- integrated in --> CollisionPipeline
  RigidBodySet -- integrated in --> CollisionPipeline
  CollisionPipeline --> Solver
  Solver -. solves constraints .-> SoftBodySet
  Solver -. solves constraints .-> RigidBodySet

  Solver --> EventHandler
  SoftBodySet --> EventHandler

  note left of SoftBodySet
    Contains all deformable bodies,
    clusters, deformable colliders, and handles.
  endnote

  note right of EventHandler
    Extended with `handle_soft_body_tear_event`.
  endnote
```

---

For detailed exploration, see:

- [Soft Body Model and Construction](#11.1)  
- [Soft Body Solving: Shape Matching, Volume and FEM](#11.2)  
- [Soft Body Contacts, Clusters and Tearing](#11.3)

---

