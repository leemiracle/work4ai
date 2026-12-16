<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ARCHITECTURE.md
- CHANGELOG.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- Cargo.toml
- README.md
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml

</details>



Rapier is a real-time physics engine designed for games, robotics, and interactive simulations. It provides deterministic rigid-body dynamics, collision detection, and constraint solving for both 2D and 3D environments. Written in Rust, Rapier emphasizes performance, cross-platform compatibility, and type safety.

This overview introduces Rapier’s purpose, architecture, and organization at a high level. For more detailed information on setup and crate structure, see [Installation and Crate Structure](#1.1), and for the internal data flow and pipeline architecture, see [Core Architecture and Data Flow](#1.2).

---

## Purpose and Scope

Rapier simulates the physics of rigid bodies—solid objects that maintain their shape during motion and collisions. Key features include:

- **Rigid-body dynamics**: Handling position, velocity, mass, forces, and torques.
- **Collision detection**: Including broad-phase spatial partitioning and narrow-phase contact generation.
- **Constraint solving**: Contacts, joints, and motors resolved via iterative solvers.
- **Continuous Collision Detection (CCD)**: Preventing fast-moving objects from tunneling through geometry.
- **Scene queries**: Raycasting, shape casting, and other spatial queries.

As of version 0.36.0, Rapier also supports **soft bodies** such as ropes, cloth, and deformable volumes simulated alongside rigid bodies, with collision and joint interaction support. Soft bodies include features like plasticity, tearing, cutting, and experimental FEM-based solvers.

Rapier focuses on stable, predictable simulations suitable for character controllers, vehicle physics, robotic simulation, and game physics. It does **not** currently handle fluid simulation or advanced cloth-only simulations.

---

## Crate Structure and Variants

Rapier is split into multiple crates to support both 2D and 3D simulations and different floating-point precisions (`f32` and `f64`). All crates share the same source tree (`src/`) with Cargo features controlling dimensionality and precision selection.

```mermaid
graph TB
    subgraph "Core Crates"
        A[rapier2d (2D, f32)]
        B[rapier3d (3D, f32)]
        C[rapier2d-f64 (2D, f64)]
        D[rapier3d-f64 (3D, f64)]
    end
    subgraph "Extension Crates"
        E[rapier3d-urdf (Robot URDF loader)]
        F[rapier3d-mjcf (MuJoCo MJCF loader)]
        G[rapier3d-meshloader (3D mesh importer)]
    end
    subgraph "Shared Source"
        H[src/ (shared dimension-agnostic code)]
    end
    subgraph "Dependencies"
        I[parry2d/parry3d (collision geometry)]
        J[glam/glamx (linear algebra)]
        K[nalgebra (SIMD math internals)]
    end

    A -.-> H
    B -.-> H
    C -.-> H
    D -.-> H

    A --> I
    B --> I
    H --> J
    H --> K

    E --> B
    F --> B
    G --> B
```

**Crate Variants:**

| Crate          | Dimension | Precision | Use Case                              |
|----------------|-----------|-----------|-------------------------------------|
| `rapier2d`     | 2D        | `f32`     | Standard 2D games and simulations   |
| `rapier3d`     | 3D        | `f32`     | Standard 3D games and simulations   |
| `rapier2d-f64` | 2D        | `f64`     | Large-scale or precision 2D needs   |
| `rapier3d-f64` | 3D        | `f64`     | Robotics, astronomy, precision-based|

**Extension Crates:**

- `rapier3d-urdf`: Loads robots described in URDF format into Rapier structures.
- `rapier3d-mjcf`: Loads MuJoCo MJCF XML robot descriptions.
- `rapier3d-meshloader`: Imports common 3D mesh formats (STL, Collada, OBJ) as collision shapes.

For detailed setup instructions, dependency information, and examples, see [Installation and Crate Structure](#1.1).

**Sources**: [CHANGELOG.md:5-14](), [src/lib.rs:1-60](), [README.md:36-42]()

---

## Core Physics Components and Data Flow

Rapier organizes physics simulation data into several primary container types managing entities and collision state:

```mermaid
graph TB
    subgraph "PhysicsWorld (Convenience Wrapper)"
        RigidBodies["RigidBodySet<br/>Container for RigidBody entities"]
        Colliders["ColliderSet<br/>Container for Collider entities"]
        ImpulseJoints["ImpulseJointSet<br/>Impulse joint constraints"]
        MultibodyJoints["MultibodyJointSet<br/>Multibody joint constraints"]
        BroadPhase["BroadPhaseBvh<br/>Spatial broad-phase collision"]
        NarrowPhase["NarrowPhase<br/>Narrow-phase contact generation"]
        Islands["IslandManager<br/>Sleeping and island grouping"]
        CCDSol["CCDSolver<br/>Continuous collision detection"]
    end
    subgraph "Simulation Core"
        PhysicsStep["PhysicsPipeline::step()"]
        Queries["QueryPipeline<br/>Scene queries: raycast, shape cast"]
    end

    PhysicsStep --> RigidBodies
    PhysicsStep --> Colliders
    PhysicsStep --> ImpulseJoints
    PhysicsStep --> MultibodyJoints
    PhysicsStep --> BroadPhase
    PhysicsStep --> NarrowPhase
    PhysicsStep --> Islands
    PhysicsStep --> CCDSol

    RigidBodies -.-> Queries
    Colliders -.-> Queries
```

- `RigidBodySet`: Stores all rigid bodies and their dynamics properties.
- `ColliderSet`: Holds the collision shapes tied to rigid bodies or soft bodies.
- `ImpulseJointSet` & `MultibodyJointSet`: Manage different types of joints and constraints.
- `BroadPhaseBvh`: Accelerates collision detection by pruning pairs.
- `NarrowPhase`: Computes detailed contact information.
- `IslandManager`: Groups bodies into islands for sleeping and solver optimization.
- `CCDSolver`: Handles continuous collision detection to avoid tunneling.
- `PhysicsPipeline::step()`: Advances the physics state by one simulation step, coordinating all subsystems.
- `QueryPipeline`: Provides spatial queries such as ray casts and shape casts for gameplay or robotics logic.

The `PhysicsWorld` struct bundles these systems and containers for convenience, simplifying setup and usage.

For architectural details on the simulation flow and data transformations, see [Core Architecture and Data Flow](#1.2).

**Sources**: [CHANGELOG.md:13-18](), [src/lib.rs:185-191]()

---

## Soft Bodies

Starting in v0.36.0, Rapier includes soft body simulation integrated alongside rigid body dynamics:

- Supported soft bodies include deformable ropes, cloth, volumetric meshes, and triangular meshes.
- Soft bodies coexist in the simulation with rigid bodies; they generate collisions and joints.
- Soft-body materials support plastic deformation, tearing, and cutting.
- Soft bodies use clusters of rigid proxies (`SoftFrame` bodies) for efficient collision and joint attachment.
- Experimental Finite Element Method (FEM) soft-body solver backend behind a feature flag.

The soft body subsystem exposes APIs such as `SoftBodySet`, `SoftBody`, `SoftBodyBuilder`, and collision bindings between deformable colliders and soft bodies.

For a complete explanation of soft body modeling, solving, contacts, clusters, and tearing, see the Soft Body Simulation section covered in separate child pages.

**Sources**: [CHANGELOG.md:5-15]()

---

## Language Bindings and Integration

Rapier supports multiple language bindings to broaden its usability beyond Rust:

- **Python bindings** provide access to the 3D engine with 32-bit floats, exposing a high-level `PhysicsWorld` API. These bindings use PyO3 and ship on PyPI.
- **C/C++ bindings** cover all crate variants (2D/3D, f32/f64) with generated C11 headers and support native integration in engines like Unity or Unreal.
- **TypeScript bindings** enable Rapier usage in web environments via WebAssembly, including testbed demos.
- **Bevy plugins** (`bevy_rapier2d` and `bevy_rapier3d`) provide ECS components and systems to integrate Rapier smoothly into the Bevy game engine.

The bindings are located in the `bindings/` directory alongside the core Rust crates.

For details on building, API usage, and examples for each language or engine integration, see the [Language Bindings](#9) section.

**Sources**: [CHANGELOG.md:27-29](), [README.md:52-59]()

---

## High-Level Summary of Major Subsystems

| Subsystem                 | Description                                                   | Core Types / Functions                |
|---------------------------|---------------------------------------------------------------|-------------------------------------|
| Rigid-Body Dynamics       | Bodies with mass, inertia, velocity, and forces               | `RigidBody`, `RigidBodySet`         |
| Collision Detection       | Broad phase spatial hashing and narrow phase contact manifold | `BroadPhaseBvh`, `NarrowPhase`      |
| Constraints and Joints    | Impulse joints, multibody joints, motors, and limits          | `ImpulseJointSet`, `MultibodyJointSet` |
| Continuous Collision Detection | Prevent tunneling of fast bodies                              | `CCDSolver`                         |
| Physics Pipeline          | Main driver coordinating subsystems each timestep             | `PhysicsPipeline::step()`            |
| Island Management         | Grouping active bodies for efficient multithreaded solving    | `IslandManager`                     |
| Scene Queries             | Raycast, shape casts, and intersection tests for gameplay     | `QueryPipeline`                     |
| Soft Body Simulation      | Deformable objects simulated with shape matching and FEM      | `SoftBodySet`, `SoftBody`           |

Together, these subsystems form a robust and modular physics solution. The `PhysicsWorld` convenience struct bundles many of these components to simplify application development.

For an in-depth architecture and data flow walk-through, consult [Core Architecture and Data Flow](#1.2).

---

# Summary

Rapier is a high-performance, extensible real-time physics engine implemented in Rust, covering rigid and soft-body dynamics in both 2D and 3D. It supports multiple precisions (`f32`/`f64`), features modular subsystems for collision, constraints, and CCD, and offers bindings for other languages and engines.

This overview introduced the family of Rapier crates, core data structures, soft body capabilities, and major subsystems, linking to detailed child pages for further exploration.

---

**Sources**:  
[CHANGELOG.md:1-50](), [src/lib.rs:1-191](), [README.md:36-64](), [Cargo.toml:1-181](), [ARCHITECTURE.md:1-17]()

---

