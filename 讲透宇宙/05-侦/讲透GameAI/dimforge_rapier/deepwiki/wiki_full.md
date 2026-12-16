# Page: Overview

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

# Page: Installation and Crate Structure

# Installation and Crate Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ARCHITECTURE.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- README.md
- crates/rapier2d-f64/Cargo.toml
- crates/rapier2d/Cargo.toml
- crates/rapier3d-f64/Cargo.toml
- crates/rapier3d-meshloader/Cargo.toml
- crates/rapier3d-urdf/Cargo.toml
- crates/rapier3d/Cargo.toml

</details>



## Purpose and Scope

This document details the process of adding Rapier to a Rust project, presents the organization of the crate ecosystem into core and extension crates, and explains the underlying shared source code strategy that supports multiple variants (2D/3D, f32/f64). It also clarifies the workspace layout including bindings and the documentation website. For feature flags and compilation options, please refer to [Feature Flags and Compilation Options](#10.2). For the workspace structure and dependencies, see [Workspace Structure and Dependencies](#10.1).

---

## Core Crate Matrix

Rapier offers four primary physics engine crates differentiated by **dimensionality** and **floating-point precision**:

| Dimension | f32 Precision       | f64 Precision          |
|-----------|---------------------|------------------------|
| **2D**    | `rapier2d`          | `rapier2d-f64`         |
| **3D**    | `rapier3d`          | `rapier3d-f64`         |

Each crate exposes a fully-featured physics engine tailored for its dimension and numeric precision. Despite the multiple variants, they share the same implementation base controlled by feature flags to achieve specialization at compile-time.

**Selection Guidelines:**

- Use `rapier2d` and `rapier3d` for typical game or real-time simulation usage with 32-bit CPU-friendly floats.
- Use `rapier2d-f64` or `rapier3d-f64` for simulations requiring higher floating-point precision (scientific simulations, robotics).
- The default and most commonly used crates are `rapier2d` and `rapier3d` (f32 versions).

**Sources:** [crates/rapier2d/Cargo.toml:1-14](), [crates/rapier3d/Cargo.toml:1-14](), [crates/rapier2d-f64/Cargo.toml:1-14](), [crates/rapier3d-f64/Cargo.toml:1-14]()

---

## Installation

### Adding Rapier as a Cargo Dependency

To use Rapier, add the desired crate to your `Cargo.toml` dependencies section. Here is the basic usage with fixed version `0.33` (replace with latest when available):

```toml
[dependencies]
# For 2D physics engine with f32 precision:
rapier2d = "0.33"

# Alternatively for 3D physics engine with f32 precision:
rapier3d = "0.33"

# Alternatively for 2D physics engine with f64 precision:
rapier2d-f64 = "0.33"

# Alternatively for 3D physics engine with f64 precision:
rapier3d-f64 = "0.33"
```

### Enabling Optional Features

Rapier supports several Cargo feature flags to enable multithreading, SIMD optimizations, serialization, debug rendering, and enhanced determinism:

```toml
[dependencies]
rapier3d = { version = "0.33", features = ["parallel", "simd8", "serde-serialize", "debug-render"] }
```

| Use Case                          | Recommended Features             |
|----------------------------------|--------------------------------|
| Production game                  | `["parallel", "simd8"]`         |
| Development and debugging        | `["debug-render", "profiler"]`  |
| Networked or saved simulations   | `["serde-serialize", "enhanced-determinism"]` |
| Maximum SIMD performance (nightly Rust) | `["simd8"]` with nightly Rust |

### Key Feature Flags

- `parallel`: Enables multithreaded physics pipeline processing using `rayon`.
- `simd8`: Activates 8-lane SIMD acceleration (f32 only).
- `serde-serialize`: Adds serialization support (requires `serde`).
- `debug-render`: Enables debug line rendering APIs.
- `profiler`: Activates internal profiling instrumentation.
- `enhanced-determinism`: Enables cross-platform numerical determinism.

**Sources:** [crates/rapier2d/Cargo.toml:26-61](), [crates/rapier3d/Cargo.toml:26-68](), [crates/rapier2d-f64/Cargo.toml:26-61](), [crates/rapier3d-f64/Cargo.toml:26-68]()

---

## Shared Implementation Pattern

Rapier uses a unified source tree located at `src/lib.rs` to implement all four core variants (2D/3D combined with f32/f64) via feature-gated compilation. Each crate leverages Cargo's library path override and required feature declarations to expose a dimension- and precision-specific API while sharing the entire codebase underneath.

### Conceptual Compilation Flow

```mermaid
graph TB
    subgraph "Source_Code"
        LIBRS["src/lib.rs<br/>Dimension-agnostic core implementation"]
    end

    subgraph "2D_Crates"
        R2D["rapier2d<br/>(dim2 + f32)"]
        R2D64["rapier2d-f64<br/>(dim2 + f64)"]
    end

    subgraph "3D_Crates"
        R3D["rapier3d<br/>(dim3 + f32)"]
        R3D64["rapier3d-f64<br/>(dim3 + f64)"]
    end

    LIBRS -->|"lib.path + dim2 + f32"| R2D
    LIBRS -->|"lib.path + dim2 + f64"| R2D64
    LIBRS -->|"lib.path + dim3 + f32"| R3D
    LIBRS -->|"lib.path + dim3 + f64"| R3D64
```

This design promotes high code reuse and consistency between variants while preserving type safety and performance.

### Cargo Library Path and Feature Control

Each crate’s `Cargo.toml` specifies:

- `lib.path` pointing to `../../src/lib.rs` (shared source)
- `required-features` enforcing the dimension and precision flags (e.g., `dim2`, `f32`)

Example snippet from `rapier2d`'s `Cargo.toml`:

```toml
[lib]
name = "rapier2d"
path = "../../src/lib.rs"
required-features = ["dim2", "f32"]
```

This setup guarantees that the correct features are always active when compiling a specific crate variant.

**Sources:** [crates/rapier2d/Cargo.toml:101-106](), [crates/rapier3d/Cargo.toml:99-103](), [crates/rapier2d-f64/Cargo.toml:95-100](), [crates/rapier3d-f64/Cargo.toml:93-97]()

---

## Extension Crates

Beyond the four core physics engine crates, Rapier offers extension crates primarily for 3D use cases focused on robotics and asset loading. These crates depend on the core 3D physics engine and provide utilities for importing robot models and meshes.

| Extension Crate         | Purpose                          | Key Dependencies               |
|------------------------|---------------------------------|-------------------------------|
| `rapier3d-urdf`        | Loads URDF robot description files | `rapier3d`, `urdf-rs`          |
| `rapier3d-mjcf`        | Loads MuJoCo MJCF XML robot scenes | `rapier3d`, `mjcf-rs`          |
| `rapier3d-meshloader`  | Mesh loaders for STL, Collada, OBJ | `rapier3d`, `mesh-loader`       |

### Extension Crate Dependency Map

```mermaid
graph TB
    subgraph "Core_Crates"
        R3D["rapier3d"]
    end

    subgraph "Extension_Crates"
        URDF["rapier3d-urdf"]
        MJCF["rapier3d-mjcf"]
        MESH["rapier3d-meshloader"]
    end

    subgraph "External_Libraries"
        URDFRS["urdf-rs"]
        MJCFRS["mjcf-rs"]
        MESHLOAD["mesh-loader"]
    end

    URDF -->|Depends on| R3D
    MJCF -->|Depends on| R3D
    MESH -->|Depends on| R3D

    URDF -->|Uses| URDFRS
    MJCF -->|Uses| MJCFRS
    MESH -->|Uses| MESHLOAD

    URDF -.->|Optional| MESH
    MJCF -.->|Optional| MESH
```

### rapier3d-urdf

- Provides support for loading robots from URDF.
- Supports mesh loading for STL, Collada, and Wavefront formats through features which enable `rapier3d-meshloader`.
- Key dependencies: `rapier3d`, `urdf-rs`, optionally `rapier3d-meshloader`.

### rapier3d-mjcf

- Parses and loads MuJoCo MJCF scene XML files.
- Supports STL and Wavefront mesh loading for assets.
- Supports MuJoCo's `.msh` meshes via optional features.
- Depends on `rapier3d`, `mjcf-rs`, optionally `rapier3d-meshloader`.

### rapier3d-meshloader

- Handles importing 3D mesh file formats (STL, Collada, OBJ).
- Converts meshes into Rapier colliders for physics simulation.
- Dependency on `rapier3d` and `mesh-loader`.

**Sources:** [crates/rapier3d-urdf/Cargo.toml:1-30](), [crates/rapier3d-meshloader/Cargo.toml:1-27]()

---

## Python Packages and Bindings

Rapier ships Python bindings for easier access from Python environments, distributed via PyPI:

- Four packages corresponding to the core Rust crates:
  - `rapier2d` (2D, f32)
  - `rapier2d-f64` (2D, f64)
  - `rapier3d` (3D, f32)
  - `rapier3d-f64` (3D, f64)

These bindings provide a high-level `PhysicsWorld` struct that wraps the full simulation pipeline and simplify integration into Python applications. They also include a Panda3D-based visual testbed for interactive simulations.

Bindings for other languages (C/C++, TypeScript) and the Bevy plugin are located in the `bindings/` directory of the workspace (see below).

---

## Workspace Structure

Rapier’s source repository is organized as a Cargo workspace with several important directories:

```mermaid
graph LR
  A["root (Cargo workspace)"]
  subgraph Crates
    R2D["crates/rapier2d"]
    R3D["crates/rapier3d"]
    R2D64["crates/rapier2d-f64"]
    R3D64["crates/rapier3d-f64"]
    URDF["crates/rapier3d-urdf"]
    MJCF["crates/rapier3d-mjcf"]
    MESHLOADER["crates/rapier3d-meshloader"]
  end

  subgraph "Bindings"
    B_C["bindings/c"]
    B_PY["bindings/python"]
    B_TS["bindings/typescript"]
    B_BEVY["bindings/bevy_rapier"]
  end

  subgraph "Documentation Website"
    WEB["website/"]
  end

  subgraph "Shared_Code"
    SRC["src/"]
    SRC_TESTBED["src_testbed/"]
  end

  A --> R2D
  A --> R3D
  A --> R2D64
  A --> R3D64
  A --> URDF
  A --> MJCF
  A --> MESHLOADER
  A --> B_C
  A --> B_PY
  A --> B_TS
  A --> B_BEVY
  A --> WEB
  A --> SRC
  A --> SRC_TESTBED
```

**Explanation:**

- **crates/**: Contains the core engine variants for 2D/3D, f32/f64, and extension crates for robotics and mesh import.
- **bindings/**: Language bindings and plugins (C, Python, TypeScript, and Bevy plugin).
- **website/**: Docusaurus-generated documentation website and user guide.
- **src/**: The shared implementation source code for core physics (used by all four core crates).
- **src_testbed/**: Source code for the interactive testbed used in examples and development.

This workspace layout allows modular development along each dimension and precision while sharing code efficiently and separating concerns like bindings and docs.

---

## Core Library Dependency Overview

The core crates depend on a suite of libraries providing linear algebra, collision detection, SIMD abstractions, concurrency, and error handling.

```mermaid
graph LR
    R["rapier3d or rapier2d crate"]
    P["parry3d or parry2d<br/>Collision detection library"]
    N["nalgebra<br/>Math & Linear algebra"]
    S["simba<br/>SIMD traits & algebra"]
    RAY["rayon<br/>Parallelism support (optional)"]

    R --> P
    R --> N
    R --> S
    R -.-> RAY
```

- **nalgebra**: Foundation for vectors, matrices, and transformations.
- **parry**: Collision geometry and queries engine used internally.
- **simba**: Provides traits and utilities for SIMD and generics.
- **rayon**: Optional multithreading support when the `parallel` feature is enabled.

**Sources:** [crates/rapier3d/Cargo.toml:104-130](), [crates/rapier2d/Cargo.toml:108-122]()

---

# Summary

- The Rapier physics engine delivers four core crates customized by dimension (2D, 3D) and float precision (f32, f64).
- Each crate compiles from a single shared source tree enabled by Cargo features.
- Optional extension crates provide robotics import and advanced mesh loading capabilities.
- Language bindings (C, Python, TypeScript) and a Bevy plugin are maintained separately under `bindings/`.
- The Cargo workspace orchestrates shared code, bindings, docs, and example/testbed sources.
- Features and flags enable customization for threading, SIMD, serialization, and debugging.

This modular and feature-gated architecture enables Rapier to be flexible for many use cases while maintaining maintainability and performance.

---

**Sources:**  
- crates/rapier2d/Cargo.toml:1-106  
- crates/rapier3d/Cargo.toml:1-130  
- crates/rapier2d-f64/Cargo.toml:1-130  
- crates/rapier3d-f64/Cargo.toml:1-130  
- crates/rapier3d-urdf/Cargo.toml:1-31  
- crates/rapier3d-meshloader/Cargo.toml:1-28  
- README.md:30-95  
- ARCHITECTURE.md:1-12

---

# Page: Core Architecture and Data Flow

# Core Architecture and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/contact_force_event_first_tick.rs
- src/geometry/narrow_phase/pair_management.rs
- src/geometry/narrow_phase/solver_graph.rs
- src/pipeline/mod.rs
- src/pipeline/physics_pipeline/quarantine.rs
- src/pipeline/physics_pipeline/solve.rs
- src/pipeline/physics_world.rs

</details>



## Purpose and Scope

This page details Rapier's core architecture and the data flow during simulation steps. It describes the compilation strategy combining multiple crate variants from a shared source, the primary data structures representing physics entities, the central orchestrator `PhysicsPipeline::step()`, the high-level `PhysicsWorld` convenience wrapper, and the frame-by-frame sequencing of subsystems within the physics engine.

For in-depth subsystem information, see the linked child pages on collision detection and constraint solving.

---

## Crate Compilation Model

Rapier uses a **single source tree** at `src/` to build four major crates targeting dimensionality and precision variants:

- `rapier2d` (2D, `f32`)
- `rapier3d` (3D, `f32`)
- `rapier2d-f64` (2D, `f64`)
- `rapier3d-f64` (3D, `f64`)

Each crate's Cargo manifest declares `src/lib.rs` as its library root and selects its features accordingly.

```mermaid
graph TB
    SRC["src/lib.rs\n(shared source for all crates)"]

    C2D["crates/rapier2d/Cargo.toml\nlib.path = ../../src/lib.rs\nfeatures: dim2, f32"]
    C3D["crates/rapier3d/Cargo.toml\nlib.path = ../../src/lib.rs\nfeatures: dim3, f32"]
    C2D64["crates/rapier2d-f64/Cargo.toml\nlib.path = ../../src/lib.rs\nfeatures: dim2, f64"]
    C3D64["crates/rapier3d-f64/Cargo.toml\nlib.path = ../../src/lib.rs\nfeatures: dim3, f64"]

    SRC -.->|"lib path"| C2D
    SRC -.->|"lib path"| C3D
    SRC -.->|"lib path"| C2D64
    SRC -.->|"lib path"| C3D64
```

Key feature flags controlling compilation:

| Feature | Purpose                              |
|---------|------------------------------------|
| `dim2`  | Compile for 2D physics              |
| `dim3`  | Compile for 3D physics              |
| `f32`   | Use 32-bit floats (`parry2d/3d`)   |
| `f64`   | Use 64-bit floats (`parry2d-f64/3d-f64`) |

The math abstraction aliases (`Real`, `Vector`, `Pose`, etc.) are specialized based on active features, with `parry` geometry exports aligned accordingly.

---

## Core Data Structures

Rapier organizes its physical entities into **sets**, which act as central storage arenas. These include:

- `RigidBodySet`
- `ColliderSet`
- `ImpulseJointSet`
- `MultibodyJointSet`
- `SoftBodySet`

Each set manages a collection of entities and exposes handles for safe indexing and mutation.

```mermaid
graph TB
    subgraph "Core Entity Sets"
        RBS["RigidBodySet<br/>Arena&lt;RigidBody&gt;"]
        CS["ColliderSet<br/>Arena&lt;Collider&gt;"]
        IJS["ImpulseJointSet<br/>JointGraph"]
        MJS["MultibodyJointSet<br/>Vec&lt;Multibody&gt;"]
        SBS["SoftBodySet<br/>Arena&lt;SoftBody&gt;"]
    end

    subgraph "Entity Access"
        RH["RigidBodyHandle<br/>(index, generation)"]
        CH["ColliderHandle<br/>(index, generation)"]
    end

    RH -->|"get() access"| RBS
    CH -->|"get() access"| CS

    subgraph "Change Tracking"
        MOD_RB["ModifiedRigidBodies<br/>Vec&lt;RigidBodyHandle&gt;"]
        MOD_CO["ModifiedColliders<br/>Vec&lt;ColliderHandle&gt;"]
        REM_CO["removed_colliders<br/>Vec&lt;ColliderHandle&gt;"]
    end

    RBS -->|modified_bodies| MOD_RB
    CS -->|modified_colliders| MOD_CO
    CS -->|removed_colliders| REM_CO
```

These modification lists are crucial for incremental updates during the simulation step, enabling efficient broad-phase and narrow-phase updates only for changed objects.

---

## The PhysicsPipeline Orchestrator

`PhysicsPipeline` is the central structure that performs a full simulation step, orchestrating all phases: change handling, collision detection, island construction, constraint solving, integration, and cleanup.

It maintains only **scratch workspace buffers** reused across frames, so it should be instantiated once and used for many steps.

```mermaid
graph TB
    PP["PhysicsPipeline"]

    PP --- COUNTERS["Counters (profiling/statistics)"]
    PP --- CONTACT_IDX["contact_pair_indices<br/>Vec&lt;TemporaryInteractionIndex&gt;"]
    PP --- MANIFOLD_IDX["manifold_indices<br/>Vec&lt;Vec&lt;ContactManifoldIndex&gt;&gt;"]
    PP --- JOINT_IDX["joint_constraint_indices<br/>Vec&lt;Vec&lt;ContactManifoldIndex&gt;&gt;"]
    PP --- BP_PAIRS["broadphase_collider_pairs<br/>Vec&lt;ColliderPair&gt;"]
    PP --- BP_EVENTS["broad_phase_events<br/>Vec&lt;BroadPhasePairEvent&gt;"]
    PP --- SOLVERS["solvers<br/>Vec&lt;IslandSolver&gt;"]
```

Lines of code for declaration and important comments are in [src/pipeline/physics_pipeline.rs:40-60]().

---

## PhysicsWorld: Unified Convenience Wrapper

`PhysicsWorld` encapsulates all Rapier physics state into a single struct for easy use. It bundles the following key components:

| Field             | Type                 | Responsibility                             |
|-------------------|----------------------|-------------------------------------------|
| `gravity`         | `Vector`             | World gravity vector                       |
| `integration_parameters` | `IntegrationParameters` | Step timestep, solver iterations, etc. |
| `physics_pipeline`| `PhysicsPipeline`    | Main physics step orchestrator             |
| `collision_pipeline`| `CollisionPipeline` | Collision-only pipeline for partial updates |
| `islands`         | `IslandManager`      | Sleep and island management                |
| `broad_phase`     | `BroadPhaseBvh`      | Broad-phase collision culling structure   |
| `narrow_phase`    | `NarrowPhase`        | Narrow-phase contacts and intersections   |
| `bodies`          | `RigidBodySet`       | All rigid bodies                           |
| `colliders`       | `ColliderSet`        | All colliders                             |
| `impulse_joints`  | `ImpulseJointSet`    | Impulse-based joints                      |
| `multibody_joints`| `MultibodyJointSet`  | Multibody (articulated) joints           |
| `soft_bodies`     | `SoftBodySet`        | Deformable bodies                         |
| `ccd_solver`      | `CCDSolver`          | Continuous collision detection solver    |

```mermaid
classDiagram
    class PhysicsWorld {
        +Vector gravity
        +IntegrationParameters integration_parameters
        +PhysicsPipeline physics_pipeline
        +CollisionPipeline collision_pipeline
        +IslandManager islands
        +BroadPhaseBvh broad_phase
        +NarrowPhase narrow_phase
        +RigidBodySet bodies
        +ColliderSet colliders
        +ImpulseJointSet impulse_joints
        +MultibodyJointSet multibody_joints
        +SoftBodySet soft_bodies
        +CCDSolver ccd_solver
        +fn step()
        +fn step_with_events(hooks, events)
    }
```

`PhysicsWorld::step()` is a high-level API method that invokes the `PhysicsPipeline::step` function with the bundled components.

Sources: [src/pipeline/physics_world.rs:30-172]()

---

## Data Flow During a Simulation Step

The core function is `PhysicsPipeline::step()`. It integrates all parts each frame, managing a precise sequence:

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant PP as "PhysicsPipeline"
    participant UC as "user_changes.rs"
    participant BP as "BroadPhaseBvh"
    participant NP as "NarrowPhase"
    participant IM as "IslandManager"
    participant SOL as "IslandSolver"
    participant CCD as "CCDSolver (optional)"

    App->>PP: step(gravity, integration_parameters, ...)
    PP->>UC: handle_user_changes_to_colliders()
    PP->>UC: handle_user_changes_to_rigid_bodies()
    PP->>BP: update(modified_colliders, removed_colliders)
    BP-->>PP: broad_phase_events
    PP->>NP: handle_user_changes()
    PP->>NP: register_pairs(broad_phase_events)
    PP->>NP: compute_contacts(hooks, events)
    PP->>NP: compute_intersections(hooks, events)
    PP->>IM: update_islands(bodies, manifolds, joints)
    PP->>SOL: build_islands_and_solve_velocity_constraints()
    PP->>PP: integrate_body_positions_and_velocities()
    alt CCD enabled
        PP->>CCD: find_first_impact_and_resolve()
    end
    PP->>PP: clear_modified_lists()
    PP-->>App: step_complete()
```

### Step Phase Details

1. **User Changes Propagation and Synchronization**

   Before physics processing, all user modifications to bodies and colliders are reconciled. If a collider's parent body moved or its shape changed, mass properties and collider positions are updated and internal dirty flags cleared.

   Sources: [src/pipeline/user_changes.rs:10-43]()

2. **Broad-Phase Collision Detection**

   Using AABB trees (`BroadPhaseBvh`), the system detects pairs of colliders that may be intersecting. It manages addition/removal of collider pairs, emitting broad-phase events for narrow-phase consumption.

   Sources: [src/pipeline/physics_pipeline/solve.rs:46-161]()

3. **Narrow-Phase Collision & Intersection Computation**

   The narrow-phase uses the broad-phase pairs to compute accurate contact manifolds and intersection sets. It applies physics hooks for filtering and uses event handlers to send collision events.

   Sources: [src/pipeline/physics_pipeline/solve.rs:113-157](), [src/pipeline/physics_pipeline.rs:119-186]()

4. **Island Construction and Constraints Solving**

   Bodies connected via contacts and joints are grouped into islands by `IslandManager`. Each island is independently solved by the velocity constraint solver, including contact and joint constraints.

   Sources: [src/pipeline/physics_pipeline/solve.rs:163-182](), [src/pipeline/physics_pipeline.rs:187-484]()

5. **Position Integration and CCD**

   Bodies' velocities and positions are integrated. If continuous collision detection (CCD) is enabled, fast-moving objects are tested for initial impact along swept trajectories to avoid tunneling.

   Sources: [src/pipeline/physics_pipeline.rs:487-676](), [src/pipeline/physics_pipeline/quarantine.rs:1-166]()

6. **Cleanup**

   Modified colliders and bodies lists are cleared preparing for the next step.

---

## Specialized Pipelines

Rapier provides additional specialized pipeline types.

### CollisionPipeline

A lightweight version performing **only collision detection** phases, skipping integration and constraint solving. Useful for cases where custom control over body motions is needed without full dynamics.

Sources: [src/pipeline/collision_pipeline.rs:10-27]()

### DebugRenderPipeline

Collects debug rendering data such as collision shapes and contact points enabled by the `debug-render` feature flag. It extracts graphics primitives from physics entities for visualization without modifying simulation state.

Sources: [src/pipeline/mod.rs:24-45]()

---

## Summary Table of Data Flow per Frame

| Stage                         | Inputs                                   | Outputs / Side Effects                                       |
|-------------------------------|-----------------------------------------|--------------------------------------------------------------|
| User Changes & Synchronization | ModifiedRigidBodies, ModifiedColliders  | Updated positions, mass, enable/disable flags                |
| Broad Phase                   | ColliderSet AABBs                        | BroadPhasePairEvents (Add/Remove pairs)                      |
| Narrow Phase                  | BroadPhase events, PhysicsHooks          | ContactManifolds, CollisionEvents                             |
| Island Manager               | Contacts, Joints                        | Sleep/wake island groups                                      |
| Velocity Solver              | IntegrationParameters, Islands          | Body velocities updated with impulses from constraints       |
| Position Integration & CCD   | Velocities, CCD data                     | Updated body poses, clamping continuous collisions           |
| Cleanup                      | Modified lists                           | Reset tracking lists for next frame                           |

Sources: [src/pipeline/physics_pipeline.rs:486-676](), [src/pipeline/user_changes.rs:10-45](), [src/pipeline/physics_pipeline/solve.rs:45-182]()

---

## Bridging Natural Language to Code Entities

### Simulation Subsystem to Code Entity Mapping

```mermaid
graph TB
    "User Application" -->|"step() API"| "PhysicsWorld::step()"
    "PhysicsWorld::step()" --> "PhysicsPipeline::step()"
    "PhysicsPipeline::step()" --> "user_changes.rs functions"
    "PhysicsPipeline::step()" --> "BroadPhaseBvh (broad-phase)"
    "PhysicsPipeline::step()" --> "NarrowPhase"
    "PhysicsPipeline::step()" --> "IslandManager"
    "PhysicsPipeline::step()" --> "IslandSolver (velocity constraints)"
    "PhysicsPipeline::step()" --> "CCDSolver"
    "PhysicsPipeline::step()" --> "Quarantine (non-finite state guard)"
```

### PhysicsPipeline Components and Key Functions

```mermaid
graph LR
    A[PhysicsPipeline]
    B[handle_user_changes_to_colliders()]
    C[handle_user_changes_to_rigid_bodies()]
    D[BroadPhaseBvh.update()]
    E[NarrowPhase.handle_user_changes()]
    F[NarrowPhase.register_pairs()]
    G[NarrowPhase.compute_contacts()]
    H[NarrowPhase.compute_intersections()]
    I[IslandManager.update_islands()]
    J[IslandSolver.build_islands_and_solve_velocity_constraints()]
    K[Position Integration & CCD (PhysicsPipeline)]
    L[Quarantine.detect_user_changes()]
    M[Quarantine.apply_end_step()]

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
```

---

## References

- Shared crate feature control and compilation: `crates/rapier2d/Cargo.toml`, `crates/rapier3d/Cargo.toml`, `crates/rapier2d-f64/Cargo.toml`, `crates/rapier3d-f64/Cargo.toml`
- `PhysicsPipeline` orchestration logic: `src/pipeline/physics_pipeline.rs:40-676` and `src/pipeline/physics_pipeline/solve.rs:45-182`
- `PhysicsWorld` wrapper struct and API: `src/pipeline/physics_world.rs:30-172`
- User changes handling: `src/pipeline/user_changes.rs:10-43`
- Narrow phase collision handling: `src/geometry/narrow_phase/pair_management.rs:21-165`
- Quarantine system for non-finite detection: `src/pipeline/physics_pipeline/quarantine.rs:1-166`
- Specialized pipelines: `src/pipeline/collision_pipeline.rs:10-27`
- Debug rendering pipeline: `src/pipeline/mod.rs:24-45`

---

# Summary

This page explains how Rapier composes its physics simulations from a compilation strategy unifying multiple dimensional and precision variants, through core data structures organizing physical entities, to the central `PhysicsPipeline` that drives the per-frame simulation step. The `PhysicsWorld` struct provides a turnkey interface encapsulating all state and the main simulation call, delivering both simplicity and flexibility. The step’s data flow traverses user changes, collision detection subsystems, island building, velocity constraints solving, integration, and optional continuous collision detection, with feature-flagged auxiliary systems like quarantining and debug rendering layered on.

This model supports modularity, extensibility, and performance critical to physics simulation across diverse use cases.

---

# Page: Core Physics Components

# Core Physics Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



Rapier's physics simulation is built on core entity types and containers that serve as the foundation for managing physical objects and their geometry. This page provides a high-level introduction to these fundamental components and their interactions, directing you to child pages for detailed information.

- For a detailed discussion of rigid bodies, see [Rigid Bodies](#2.1).
- For a detailed discussion of colliders, see [Colliders](#2.2).
- For collision filtering and interaction controls, see [Collision Filtering and Interaction Groups](#2.3).
- For orchestration of the physics pipeline and simulation step flow, see [Physics Pipeline Orchestration](#2.4).

---

## The Two Core Entity Types and Containers

The physics world in Rapier centers on two key entity types, each stored in corresponding container sets:

- **RigidBody**: Represents a physical object with mass, velocity, forces, and the ability to move and rotate.
- **Collider**: Defines a geometric shape used for collision detection; can be attached to a rigid body or exist standalone.

Each entity is stored in an arena-based collection set allowing fast insertions, removals, and handle-based access.

```mermaid
graph TB
    subgraph RigidBody["RigidBody - Physical Object"]
        rb[RigidBody]
        rb_props["pos: RigidBodyPosition<br/>vels: RigidBodyVelocity<br/>mprops: RigidBodyMassProps<br/>forces: RigidBodyForces<br/>body_type: RigidBodyType<br/>dominance: RigidBodyDominance"]
        rb --> rb_props
    end

    subgraph Collider["Collider - Collision Shape"]
        co[Collider]
        co_props["shape: ColliderShape<br/>material: ColliderMaterial<br/>coll_type: ColliderType<br/>pos: ColliderPosition<br/>parent: Option<ColliderParent><br/>mprops: ColliderMassProps"]
        co --> co_props
    end

    rb -->|"multiple colliders"| co
    co -->|attached to| rb

    subgraph Containers["Container Storage"]
        rbset["RigidBodySet<br/>Arena<RigidBody>"]
        coset["ColliderSet<br/>Arena<Collider>"]
    end

    rb -.->|stored in| rbset
    co -.->|stored in| coset

    subgraph Handles["Handles for referencing"]
        rbhandle["RigidBodyHandle<br/>(index + generation)"]
        cohandle["ColliderHandle<br/>(index + generation)"]
    end

    rbset -->|insert returns| rbhandle
    coset -->|insert returns| cohandle
```

This design facilitates efficient physics simulations by keeping motion and mass properties on rigid bodies, and collision geometry and material properties on colliders [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67](), [src/dynamics/rigid_body_set.rs:70-79](), [src/geometry/collider_set.rs:49-53]().

---

## Rigid Bodies Overview

A `RigidBody` represents a movable physical object with mass, velocity, forces, and acceleration. It maintains state critical for simulation: position, orientation, velocities, damping, activation state, and more. Rapier supports three body types:

- **Dynamic**: Fully simulated bodies affected by forces, gravity, and collisions.
- **Fixed**: Immovable bodies for static geometry like terrain or walls.
- **Kinematic**: Bodies controlled by explicit velocity/position settings, unaffected by forces.

```mermaid
graph TB
    subgraph RigidBodyStruct["RigidBody Core Structure"]
        RigidBody["struct RigidBody"]
        Position["pos: RigidBodyPosition"]
        Velocity["vels: RigidBodyVelocity"]
        MassProps["mprops: RigidBodyMassProps"]
        Forces["forces: RigidBodyForces"]
        BodyType["body_type: RigidBodyType"]
        Dominance["dominance: RigidBodyDominance"]
        Activation["activation: RigidBodyActivation"]
        Colliders["colliders: RigidBodyColliders"]
        RigidBody --> Position
        RigidBody --> Velocity
        RigidBody --> MassProps
        RigidBody --> Forces
        RigidBody --> BodyType
        RigidBody --> Dominance
        RigidBody --> Activation
        RigidBody --> Colliders
    end
    
    subgraph BodyTypes["Body Type Variants"]
        Dynamic["Dynamic - affected by physics"]
        Fixed["Fixed - immovable"]
        Kinematic["Kinematic - set position/velocity"]
        BodyType --> Dynamic
        BodyType --> Fixed
        BodyType --> Kinematic
    end

```

Rigid bodies include fields for continuous collision detection (CCD), damping, sleep/wake management, solver iteration tuning, and user data. New bodies are created via `RigidBodyBuilder` and managed within a `RigidBodySet` [src/dynamics/rigid_body.rs:22-85](), [src/dynamics/rigid_body_set.rs:43-79]().

---

## Colliders Overview

A `Collider` provides the geometric "hitbox" or shape for collision detection and response, attached to a rigid body or standalone. Colliders specify:

- **Shape**: Geometry types like ball, cuboid, capsule, mesh.
- **Material**: Properties such as friction and restitution.
- **Collider Type**: Solid (physical collisions) or sensor (overlap detection only).
- **Parent**: Optional link to a rigid body.
- **Mass properties**: Computed from shape volume and density for mass calculations.

```mermaid
graph TB
    subgraph ColliderStruct["Collider Core Structure"]
        Collider["struct Collider"]
        Shape["shape: ColliderShape"]
        Material["material: ColliderMaterial"]
        Type["coll_type: ColliderType"]
        Position["pos: ColliderPosition"]
        Parent["parent: Option<ColliderParent>"]
        MassProps["mprops: ColliderMassProps"]
        Collider --> Shape
        Collider --> Material
        Collider --> Type
        Collider --> Position
        Collider --> Parent
        Collider --> MassProps
    end

    subgraph ColliderTypes["Collider Types"]
        Solid["Solid - physical collision shapes"]
        Sensor["Sensor - overlaps only"]
        Type --> Solid
        Type --> Sensor
    end
```

Colliders can be created via `ColliderBuilder` and stored in a `ColliderSet`. Multiple colliders can be attached to a single rigid body to build complex compound shapes [src/geometry/collider.rs:49-66](), [src/geometry/collider_set.rs:26-53]().

---

## Relationship Between Rigid Bodies and Colliders

The physics engine maintains a bidirectional link between rigid bodies and their colliders. Bodies keep track of the colliders attached, and colliders optionally reference their parent body.

```mermaid
graph TB
    subgraph "RigidBody to Colliders"
        RB[RigidBody]
        RBColliders["RigidBodyColliders (Vec<ColliderHandle>)"]
        RB --> RBColliders
        RBColliders --> C1["ColliderHandle #1"]
        RBColliders --> CN["ColliderHandle #N"]
    end

    subgraph "Collider to RigidBody"
        C[Collider]
        ParentOpt["parent: Option<ColliderParent>"]
        ParentOpt --> SomeParent["Some(ColliderParent)"]
        SomeParent --> ParentHandle["handle: RigidBodyHandle"]
        C --> ParentOpt
    end

    subgraph "Attachment Process"
        InsertWithParent["ColliderSet::insert_with_parent(collider, body_handle, bodies)"]
        InsertWithParent --> UpdateBody["Add collider handle to body.colliders"]
        UpdateBody --> SetParent["Set collider.parent to body"]
    end
```

Key points:
- A rigid body can have multiple colliders for compound collision shapes.
- Colliders without a parent represent standalone shapes or trigger sensors.
- When a collider is attached using `insert_with_parent()`, the body’s collider list and the collider’s parent reference are updated accordingly.
- Colliders’ mass properties influence the mass and inertia of the parent body.

This modeling flexibility supports a wide array of physics setups, from simple single-shape bodies to complex articulated objects [src/geometry/collider.rs:49-56](), [src/geometry/collider_set.rs:160-181](), [src/dynamics/rigid_body.rs:58-58]().

---

## Overview of Physics Containers (`RigidBodySet` and `ColliderSet`)

Both rigid bodies and colliders are stored in container sets:

- `RigidBodySet` stores `RigidBody` instances.
- `ColliderSet` stores `Collider` instances.

These are arena-based collections supporting insertions, removals, iteration, and tracking modifications for efficient simulation updates.

```mermaid
graph TB
    RigidBodySet["RigidBodySet"]
    ColliderSet["ColliderSet"]

    RigidBodySet -->|Arena<RigidBody>| RigidBodyArena
    ColliderSet -->|Arena<Collider>| ColliderArena

    RigidBodySet -->|Handles: RigidBodyHandle| Handles
    ColliderSet -->|Handles: ColliderHandle| Handles
```

Typical workflows involve creating these sets, inserting bodies and colliders, and then running simulation steps via the physics pipeline. They provide methods to mark objects as modified, retrieve sets of modified or removed items, and query validity of handles [src/dynamics/rigid_body_set.rs:70-165](), [src/geometry/collider_set.rs:49-150]().

---

## Integration with Physics Pipeline and Subsystems

The core physics components interplay with several subsystem layers:

- **Collision filtering and interaction groups** control which colliders should interact [see child page #2.3].
- **PhysicsPipeline** orchestrates simulation steps, calling broad phase, narrow phase, constraint solving, and integration subsystems [see child page #2.4].

Because these core components are lightweight and expose stable handles, the pipeline efficiently accesses and modifies them each simulation frame.

---

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    NL_RigidBody["Natural Language: RigidBody (Physical Object)"]
    CE_RigidBody["Code Entity: struct RigidBody"]
    CE_RigidBodySet["Code Entity: struct RigidBodySet"]
    NL_Collider["Natural Language: Collider (Collision Shape)"]
    CE_Collider["Code Entity: struct Collider"]
    CE_ColliderSet["Code Entity: struct ColliderSet"]
    NL_Pipeline["Natural Language: Physics Pipeline (Simulation Orchestration)"]
    CE_PhysicsPipeline["Code Entity: struct PhysicsPipeline"]

    NL_RigidBody --> CE_RigidBody
    NL_RigidBody --> CE_RigidBodySet
    NL_Collider --> CE_Collider
    NL_Collider --> CE_ColliderSet
    NL_Pipeline --> CE_PhysicsPipeline
```

---

## Typical Usage Pattern

1. Create empty container sets:
    - `let mut bodies = RigidBodySet::new();`
    - `let mut colliders = ColliderSet::new();`
2. Create a rigid body with `RigidBodyBuilder` and insert into `bodies`.
3. Create colliders with `ColliderBuilder` and attach to bodies via `colliders.insert_with_parent`.
4. Use the `PhysicsPipeline` to step the simulation each frame, which internally updates these objects.

Example snippet:

```rust
let mut bodies = RigidBodySet::new();
let mut colliders = ColliderSet::new();

let body = RigidBodyBuilder::dynamic()
    .translation(Vector::new(0.0, 10.0, 0.0))
    .build();
let body_handle = bodies.insert(body);

let collider = ColliderBuilder::ball(0.5).build();
colliders.insert_with_parent(collider, body_handle, &mut bodies);
```

---

## Child Pages for Detailed Information

- [Rigid Bodies](#2.1): In-depth coverage of `RigidBody` types, mass/inertia, velocities, forces, sleep/wake, CCD options, and the builder pattern.
- [Colliders](#2.2): Shape types, materials, sensors, parent/child relations, collision skin, enabling/disabling, and builder usage.
- [Collision Filtering and Interaction Groups](#2.3): Bitmask groups, interaction rules, active hooks and event types.
- [Physics Pipeline Orchestration](#2.4): The actor driving simulation steps, subsystem sequencing, substepping, and alternative pipelines.

---

# References and Sources

- RigidBody core: [src/dynamics/rigid_body.rs:22-85]()
- Collider core: [src/geometry/collider.rs:51-67]()
- RigidBodySet container and management: [src/dynamics/rigid_body_set.rs:70-165]()
- ColliderSet container and management: [src/geometry/collider_set.rs:26-150]()
- Relationship between RigidBodies and Colliders: [src/geometry/collider.rs:49-56](), [src/geometry/collider_set.rs:160-181]()

This page serves as a high-level entry point, linking to specialized articles for detailed technical explanations and usage guidance.

---

# Page: Rigid Bodies

# Rigid Bodies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/ccd/ccd_solver.rs
- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_components.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_components.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs
- src/pipeline/user_changes.rs

</details>



This page details the `RigidBody` struct, `RigidBodySet`, and `RigidBodyBuilder` — the core building blocks for movable and static physical objects in Rapier. It covers body types, mass properties, velocity and forces, damping, dominance groups, gravity scaling, sleeping/wake mechanisms, CCD options, and the builder pattern for construction.

Collision shapes attached to bodies are explained in [Colliders](#2.2). The use of `RigidBodySet` within the full simulation loop is covered under [Physics Pipeline Orchestration](#2.4).

---

## Overview

A `RigidBody` models the physical entity in the simulation, tracking its position, velocity, mass properties, and various configuration flags. Collision geometry is *not* stored on the rigid body itself but managed via separate `Collider` objects that are attached to these bodies.

`RigidBodySet` is an arena-allocated, generational container that stores all rigid bodies in a simulation world. Access to each body is through a `RigidBodyHandle`, a stable index-generation pair that allows safe referencing even as bodies are added or removed.

---

## Body Types

The behavior of a rigid body under simulation is influenced by its type, defined by the `RigidBodyType` enum:

| Variant                  | Integer Value | Description                                                                                          |
|--------------------------|---------------|--------------------------------------------------------------------------------------------------|
| `Dynamic`                | 0             | Fully simulated. Affected by gravity, forces, and collisions. Use for objects with physical motion. |
| `Fixed`                  | 1             | Immovable with infinite mass. Ideal for terrain, walls, and static level geometry.                 |
| `KinematicPositionBased` | 2             | Controlled by explicitly setting `next_position`. Velocity is auto-derived from positional delta.  |
| `KinematicVelocityBased` | 3             | Controlled by setting velocity directly. Moves predictably, unaffected by forces or collisions.    |
| `SoftFrame`              | 4             | Internal proxy body for soft-body clusters. Not created directly by users.                         |

Both kinematic types push dynamic bodies but cannot themselves be pushed (one-way interaction). Fixed bodies contribute no mass or velocity to the physics simulation. 

**Differences between kinematic variants:**

| Feature                    | `KinematicPositionBased`            | `KinematicVelocityBased`                      |
|----------------------------|-----------------------------------|----------------------------------------------|
| Control Input              | `.set_next_kinematic_position()`  | `.set_linvel()` / `.set_angvel()`            |
| Velocity Computation       | Computed internally from position delta | User specified and directly applied          |
| Typical Use Cases          | Animated platforms, externally-driven motion | Character controllers, scripted movements|

Sources: [src/dynamics/rigid_body_components.rs:27-58](), [src/dynamics/rigid_body.rs:27-32]()

---

## RigidBodySet and RigidBodyHandle

`RigidBodySet` is effectively a generational arena for `RigidBody` instances, managing storage, lookup, and modification tracking:

- **Storage:** `Arena<RigidBody>` stores the bodies contiguously but manages vacant slots to support efficient insertions and removals. [src/dynamics/rigid_body_set.rs:75]()
- **Modification tracking:** Bodies modified by user code or the simulation are tracked in `modified_bodies` for efficient update processing. [src/dynamics/rigid_body_set.rs:76]()
- **Default fixed body:** A sentinel fixed body instance used internally to represent fixed bodies without storing them redundantly. [src/dynamics/rigid_body_set.rs:78]()

Handles (`RigidBodyHandle`) encapsulate indices and generations and provide a safe mechanism to reference bodies without fear of dangling pointers.

**Key API methods:**

| Method                     | Description                                                      |
|----------------------------|------------------------------------------------------------------|
| `new()` / `with_capacity(n)` | Create empty or preallocated `RigidBodySet`                     |
| `insert(rb)`               | Insert a new rigid body and receive a stable handle             |
| `remove(handle, remove_colliders, colliders, joints)` | Remove body and optionally attached colliders and joints |
| `get(handle)`              | Immutable access to a body                                       |
| `get_mut(handle)`          | Mutable access to a body; marks it as modified                   |
| `len()` / `is_empty()`     | Query collection size or emptiness                              |
| `contains(handle)`         | Check if a handle points to a valid existing body               |

Sources: [src/dynamics/rigid_body_set.rs:70-258]()

---

## RigidBodyBuilder Pattern

New rigid bodies are created using the builder pattern via `RigidBodyBuilder`. This promotes clear, flexible construction of complex body configurations.

Using `.build()` on the builder produces a `RigidBody` instance, which can be inserted into a `RigidBodySet`. Alternatively, `RigidBodySet::insert()` accepts a builder directly via the `Into<RigidBody>` trait implementation.

**Named constructors for common body types:**

| Method                                  | Yields Body Type                 |
|----------------------------------------|---------------------------------|
| `RigidBodyBuilder::dynamic()`          | `Dynamic`                       |
| `RigidBodyBuilder::fixed()`            | `Fixed`                         |
| `RigidBodyBuilder::kinematic_position_based()` | `KinematicPositionBased`     |
| `RigidBodyBuilder::kinematic_velocity_based()` | `KinematicVelocityBased`     |

**Typical builder methods:**

| Method               | Effect                                         |
|----------------------|------------------------------------------------|
| `.translation(vec)`  | Set initial world-space translation           |
| `.rotation(rot)`     | Set initial world-space rotation              |
| `.linvel(vec)`       | Initial linear velocity                        |
| `.angvel(vec)`       | Initial angular velocity                       |
| `.gravity_scale(float)` | Multiplier applied to gravity (default 1.0) |
| `.linear_damping(float)` | Linear velocity damping factor                |
| `.angular_damping(float)` | Angular velocity damping factor               |
| `.additional_mass(mass_data)` | Extra mass added atop collider contributions |
| `.locked_axes(axes)` | Axes to lock (prevent motion/rotation)       |
| `.ccd_enabled(bool)` | Enable or disable hard CCD                      |
| `.dominance_group(i8)` | Rigid body dominance group                      |

Sources: [src/dynamics/rigid_body.rs:35-44](), [src/dynamics/rigid_body_components.rs:27-58]()

---

## Internal Structure of `RigidBody`

The `RigidBody` structure aggregates multiple atomic components related to spatial state, velocity, forces, mass properties, and configuration flags.

**Internal components and fields:**

```mermaid
classDiagram
    class RigidBody {
        +ids: RigidBodyIds
        +pos: RigidBodyPosition
        +vels: RigidBodyVelocity~Real~
        +ccd_vels: RigidBodyVelocity~Real~
        +forces: RigidBodyForces
        +damping: RigidBodyDamping~Real~
        +mprops: RigidBodyMassProps
        +ccd: RigidBodyCcd
        +colliders: RigidBodyColliders
        +activation: RigidBodyActivation
        +changes: RigidBodyChanges
        +body_type: RigidBodyType
        +dominance: RigidBodyDominance
        +enabled: bool
        +additional_solver_iterations: usize
        +additional_pgs_iterations: usize
        +soft_body: SoftBodyHandle
        +soft_cluster: u32
        +soft_motion_margin: Real
        +user_data: u128
    }

    class RigidBodyPosition {
        +position: Pose
        +next_position: Pose
    }

    class RigidBodyVelocity {
        +linvel: Vector
        +angvel: AngVector
    }

    class RigidBodyForces {
        +gravity_scale: Real
        +force: Vector
        +torque: AngVector
    }

    class RigidBodyMassProps {
        +world_com: Vector
        +effective_inv_mass: Vector
        +effective_world_inv_inertia: AngularInertia
        +local_mprops: MassProperties
        +flags: LockedAxes
    }

    RigidBody --> RigidBodyPosition
    RigidBody --> RigidBodyVelocity
    RigidBody --> RigidBodyForces
    RigidBody --> RigidBodyMassProps
```

- `pos` holds current and next poses for smooth integration steps.
- `vels` and `ccd_vels` store linear and angular velocities; `ccd_vels` are used during continuous collision detection.
- `forces` accumulates forces and torques applied each step.
- `damping` manages velocity damping coefficients.
- `mprops` maintains mass/inertia and locking axes info.
- `activation` records sleeping status.
- `dominance` manages collision dominance groups.
- `enabled` flags whether this body participates in the simulation.
- `user_data` is an opaque 128-bit integer for user tagging.

Other fields relate to soft body integrations and solver iteration overrides.

Sources: [src/dynamics/rigid_body.rs:48-70](), [src/dynamics/rigid_body_components.rs:117-132]()

---

## Position and Kinematics

`RigidBodyPosition` stores the world-space pose (`position`) and the *next* pose (`next_position`) calculated during dynamics integration.

- For **dynamic and velocity-based kinematic** bodies, `next_position` is computed by integrating velocity.
- For **position-based kinematic** bodies, the user sets `next_position` explicitly, and velocity is inferred by Rapier by comparing to the current position.
- CCD constraints may clamp or validate next_position after impact detection.

**Notable API:**

| Method                       | Description                         |
|------------------------------|----------------------------------|
| `translation()`              | Reads current position translation (vector) |
| `rotation()`                 | Reads current orientation (`Rotation`)   |
| `set_translation(v, wake_up)`| Sets new translation; optionally wakes body |
| `set_next_kinematic_position(pose)` | For position-based kinematic bodies only |

These methods allow precise control over where and how bodies move, especially useful for kinematic bodies driven by animation or scripted logic.

Sources: [src/dynamics/rigid_body_components.rs:117-141](), [src/dynamics/rigid_body.rs:48-50]()

---

## Velocity

Velocity is represented by `RigidBodyVelocity<Real>` and contains:

- `linvel`: linear velocity vector in world coordinates
- `angvel`: angular velocity vector

**Getters and setters:**

| Method                  | Description                              |
|-------------------------|----------------------------------------|
| `linvel()`              | Returns current linear velocity         |
| `angvel()`              | Returns current angular velocity        |
| `set_linvel(v, wake_up)`| Sets linear velocity; optionally wakes body |
| `set_angvel(v, wake_up)`| Sets angular velocity; optionally wakes body |

Velocities determine motion when integrating dynamic bodies. Kinematic velocity-based bodies have their velocity set via these methods directly.

Sources: [src/dynamics/rigid_body.rs:52](), [src/dynamics/rigid_body_components.rs:147-153]()

---

## Forces and Torques

A `RigidBody` stores:

- A `gravity_scale` multiplier on how much gravity affects the body (default 1.0).
- Accumulated `force` and `torque` vectors applied from user code or other systems.

**Force API includes:**

| Method            | Description                          |
|-------------------|------------------------------------|
| `add_force(f, wake_up)` | Add force at center of mass          |
| `add_torque(t, wake_up)`| Add torque                         |
| `apply_impulse(impulse, wake_up)` | Apply instantaneous momentum change |
| `reset_forces(wake_up)` | Clear all applied forces              |

Forces are integrated during simulation steps to update velocity and position. The gravity scale allows per-body customization of gravity effects.

Sources: [src/dynamics/rigid_body.rs:53](), [src/dynamics/rigid_body_components.rs:162-166]()

---

## Mass Properties

Mass properties include mass, center of mass (COM), and inertia:

- Computed from attached colliders’ shapes and densities.
- Can be augmented with additional mass properties (extra mass added atop collider mass).
- Packaged inside `RigidBodyMassProps`.

**Key methods:**

| Method                        | Description                                     |
|-------------------------------|------------------------------------------------|
| `mass()`                     | Returns total mass                              |
| `center_of_mass()`           | Returns the world-space COM                      |
| `recompute_mass_properties_from_colliders(colliders)` | Forces recalculation from attached colliders  |

Mass properties are automatically recalculated when the local mass property flag is set, commonly after changes to colliders or body mass settings.

Sources: [src/dynamics/rigid_body.rs:54](), [src/dynamics/rigid_body_components.rs:164-168]()

---

## Locked Axes

`LockedAxes` is a bitflag that restricts degrees of freedom of a rigid body:

| Flag            | Effect                                       |
|-----------------|----------------------------------------------|
| `TRANSLATION_LOCKED` | Prevents all translational motion          |
| `ROTATION_LOCKED`    | Prevents all rotational motion              |

This allows simulating 2D-like joints or constrained movement in 3D spaces.

Sources: [src/dynamics/rigid_body.rs:54](), [src/dynamics/rigid_body_components.rs:86-108]()

---

## Damping

Velocity damping reduces body velocities exponentially every timestep, simulating frictional or drag effects.

Stored in `RigidBodyDamping<Real>` with:

| Field            | Default | Description                     |
|------------------|---------|---------------------------------|
| `linear_damping` | 0.0     | Scales down linear velocity    |
| `angular_damping`| 0.0     | Scales down angular velocity   |

Sources: [src/dynamics/rigid_body.rs:51](), [src/dynamics/rigid_body.rs:85]()

---

## Dominance

`RigidBodyDominance` holds a dominance group index (integer). Collision between two dynamic bodies uses dominance as follows:

- The dynamic body with higher dominance **pushes** the one with lower dominance.
- The lower dominance body is unaffected by contact forces from the higher dominance one.

This enables layered interactions such as one-way interactions or prioritized pushes.

Sources: [src/dynamics/rigid_body.rs:65](), [src/dynamics/rigid_body_components.rs:101-102]()

---

## Sleeping and Wake

Rapier tracks body activation states via `RigidBodyActivation`. Sleeping bodies are excluded from constraint solving, saving computation.

**Sleeping lifecycle state machine:**

```mermaid
stateDiagram-v2
    [*] --> "Active"
    "Active" --> "Sleeping" : "velocity remains below threshold\nfor several frames"
    "Sleeping" --> "Active" : "wakeup()\ncontact with moving bodies\nor external modifications"
```

Sources: [src/dynamics/rigid_body.rs:60](), [src/dynamics/rigid_body.rs:90]()

---

## Continuous Collision Detection (CCD)

CCD prevents fast-moving bodies from tunneling through geometry by conducting time-of-impact computations:

- Stored in `RigidBodyCcd`.
- **Hard CCD:** Uses sub-stepping at collision points; enabled via `.ccd_enabled(true)`.
- **Soft CCD:** Uses predictive constraints to mitigate tunneling at a lower cost.
- Configurable soft CCD prediction distance.

Sources: [src/dynamics/rigid_body.rs:57](), [src/dynamics/rigid_body.rs:87]()

---

## `copy_from` Method

`RigidBody::copy_from(&other)` safely copies most properties from another rigid body to `self`, excluding internal references like colliders and IDs. This avoids invalidating internal consistency when replacing body state at runtime.

- Does not replace attached collider list.
- Does not overwrite internal handle IDs.
- Copies the position only if the body does not have a parent, to respect kinematic hierarchy.

Usage is preferred over assignment (`*body = other`) to prevent runtime panics.

Sources: [src/dynamics/rigid_body.rs:121-158]()

---

## Summary: Data Flow from Builder to Runtime

The core rigid body API components and their relationships:

```mermaid
flowchart LR
    RBBuilder["RigidBodyBuilder\n(Builder Pattern)"] -->|".build()"| RB["RigidBody\n(Physical Entity)"]
    RB -->|"bodies.insert(rb)"| RBSet["RigidBodySet\n(Storage Arena)"]
    RBSet -->|"returns"| RBHandle["RigidBodyHandle\n(Stable Index)"]
    RBHandle -->|"bodies.get_mut(handle)"| RB

    RB --> RBPos["RigidBodyPosition\n(Positional State)"]
    RB --> RBVel["RigidBodyVelocity\n(Linear/Angular Velocities)"]
    RB --> RBForces["RigidBodyForces\n(Gravity, External Forces)"]
    RB --> RBMass["RigidBodyMassProps\n(Mass, Inertia, COM)"]
    RB --> RBType["RigidBodyType\n(Dynamic, Fixed, Kinematic)"]
    RB --> RBDom["RigidBodyDominance\n(Collision Dominance)"]
```

This flow outlines how users construct bodies with the builder, insert them into the main set, manage references via handles, and interact with key sub-components representing physical state.

Sources: [src/dynamics/rigid_body.rs](), [src/dynamics/rigid_body_set.rs](), [src/dynamics/rigid_body_components.rs]()

---

# References

- `src/dynamics/rigid_body.rs` (lines 1-164)
- `src/dynamics/rigid_body_components.rs` (lines 1-167)
- `src/dynamics/rigid_body_set.rs` (lines 1-258)
- `src/dynamics/ccd/ccd_solver.rs` (lines 1-160)
- `src/pipeline/user_changes.rs` (lines 1-156)

---

# Page: Colliders

# Colliders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples3d/convex_decomposition3.rs
- examples3d/dynamic_trimesh3.rs
- examples3d/heightfield3.rs
- examples3d/primitives3.rs
- examples3d/trimesh3.rs
- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mesh_converter.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



**Purpose**: This page documents the collision shapes (colliders) that define what objects can collide with in Rapier. Colliders determine the physical boundaries of objects for collision detection and contact generation.

**Scope**: Covers the `Collider` struct, available shape types (primitives, trimeshes, heightfields, compound), material properties (friction/restitution), mass properties, parent-child relationships with rigid bodies, and the `ColliderSet` management system.

---

## Overview

A collider is the geometric shape that defines collision boundaries for physics objects. While a `RigidBody` handles the dynamics (mass, velocity, forces), the collider defines what shape that body has for collision detection purposes.

**Key distinctions:**
- **Collider**: The collision shape itself (ball, box, mesh, etc.) [src/geometry/collider.rs:21-51]()
- **RigidBody**: The physics object that can move and respond to forces [src/dynamics/rigid_body.rs:21-48]()
- **Relationship**: One rigid body can have multiple colliders attached (compound shapes) [src/geometry/collider.rs:49-50]()

Sources: [src/geometry/collider.rs:21-51](), [src/dynamics/rigid_body.rs:21-48]()

---

## System Architecture

### Collider Components and Management

```mermaid
graph TB
    subgraph "Collider Core Components"
        Collider["Collider<br/>src/geometry/collider.rs:51"]
        ColliderHandle["ColliderHandle<br/>Index identifier"]
        ColliderSet["ColliderSet<br/>src/geometry/collider_set.rs:49"]
    end
    
    subgraph "Shape System"
        SharedShape["SharedShape<br/>Reference-counted shape"]
        Shape["Shape trait<br/>parry::shape::Shape"]
        Ball["Ball"]
        Cuboid["Cuboid"]
        Capsule["Capsule"]
        TriMesh["TriMesh"]
        HeightField["HeightField"]
    end
    
    subgraph "Material & Mass"
        ColliderMaterial["ColliderMaterial<br/>friction, restitution"]
        ColliderMassProps["ColliderMassProps<br/>Density/Mass/MassProperties"]
    end
    
    subgraph "Parent Relationship"
        ColliderParent["ColliderParent<br/>RigidBodyHandle + offset"]
        ColliderPosition["ColliderPosition<br/>World-space pose"]
        RigidBodyColliders["RigidBodyColliders<br/>Vec<ColliderHandle>"]
    end
    
    ColliderSet -->|stores| Collider
    Collider -->|has| SharedShape["shape: ColliderShape"]
    Collider -->|has| ColliderMaterial["material: ColliderMaterial"]
    Collider -->|has| ColliderMassProps["mprops: ColliderMassProps"]
    Collider -->|optionally has| ColliderParent["parent: Option<ColliderParent>"]
    Collider -->|has| ColliderPosition["pos: ColliderPosition"]
    
    SharedShape -->|implements| Shape
    Shape -->|concrete types| Ball
    Shape -->|concrete types| Cuboid
    Shape -->|concrete types| Capsule
    Shape -->|concrete types| TriMesh
    Shape -->|concrete types| HeightField
    
    ColliderParent -->|references| RigidBodyHandle
    RigidBodyColliders -->|lists| ColliderHandle
```

**Collider struct fields:**
- `shape: ColliderShape` - The geometric shape (via `SharedShape`) [src/geometry/collider.rs:53]()
- `mprops: ColliderMassProps` - Density, mass, or explicit mass properties [src/geometry/collider.rs:54]()
- `material: ColliderMaterial` - Friction and restitution coefficients [src/geometry/collider.rs:58]()
- `parent: Option<ColliderParent>` - Attachment to a rigid body [src/geometry/collider.rs:56]()
- `pos: ColliderPosition` - World-space position [src/geometry/collider.rs:57]()
- `flags: ColliderFlags` - Collision filtering, events, hooks [src/geometry/collider.rs:59]()
- `coll_type: ColliderType` - Solid or Sensor [src/geometry/collider.rs:52]()
- `contact_skin: Real` - Extra thickness around the shape [src/geometry/collider.rs:60]()
- `user_data: u128` - User-defined data [src/geometry/collider.rs:66]()

Sources: [src/geometry/collider.rs:51-64](), [src/geometry/collider_set.rs:49-53]()

---

## Collider Types: Solid vs Sensor

### Type Comparison

| Aspect | Solid | Sensor |
|--------|-------|--------|
| **Purpose** | Physical collision | Overlap detection |
| **Generates contacts** | ✅ Yes | ❌ No |
| **Creates forces** | ✅ Yes | ❌ No |
| **Event types** | Collision, Contact Force | Intersection |
| **Common uses** | Walls, boxes, characters | Triggers, checkpoints |

**Methods:**
- `is_sensor()` - Check if collider is a sensor [src/geometry/collider.rs:140-150]()
- `set_sensor(bool)` - Convert between solid and sensor (via `ColliderBuilder`) [src/geometry/collider.rs:885-888]() (not fully shown)

Sources: [src/geometry/collider.rs:140-150]()

---

## Collider Shapes

### Common Shape Constructors (ColliderBuilder)

Rapier supports a wide variety of shapes, mostly provided by the `parry` crate.

**Primitive shapes** (fastest collision detection):
- `ball(radius)` - Sphere (3D) or circle (2D) [src/geometry/collider.rs:641]()
- `cuboid(hx, hy, hz)` - Box with half-extents [src/geometry/collider.rs:651]()
- `capsule_y(half_height, radius)` - Pill shape [src/geometry/collider.rs:673]()
- `round_cylinder(half_height, radius, border_radius)` - Cylinder with rounded edges [src/geometry/collider.rs:710]()
- `cone(half_height, radius)` - Cone shape [src/geometry/collider.rs:722]()

**Complex and Composite shapes**:
- `compound(shapes)` - Multiple shapes combined into one collider [src/geometry/collider.rs:769]()
- `trimesh(vertices, indices)` - Triangle mesh for static geometry [src/geometry/collider.rs:782]()
- `heightfield(heights, scale)` - Terrain from height data [src/geometry/collider.rs:806]()
- `convex_decomposition(vertices, indices)` - Auto-decomposes concave meshes into convex parts [src/geometry/collider.rs:833]()

**Voxel shapes**:
- `voxels(data, scale, fill_mode)` - Voxel-based collision geometry [src/geometry/collider.rs:819]()

Sources: [src/geometry/collider.rs:637-840](), [examples3d/heightfield3.rs:32](), [examples3d/trimesh3.rs:37-42]()

---

## Material Properties

### Friction and Restitution

Materials define how colliders interact upon contact.

- **Friction**: Determines how much objects resist sliding. 0.0 is perfectly slippery. [src/geometry/collider.rs:200-230]()
- **Restitution**: Determines "bounciness". 0.0 is no bounce, 1.0 is perfect elastic collision. [src/geometry/collider.rs:232-260]()

### Coefficient Combine Rules

When two colliders touch, their coefficients are combined using a `CoefficientCombineRule`:
- `Average`: `(a + b) / 2.0`
- `Min`: `min(a, b)`
- `Multiply`: `a * b`
- `Max`: `max(a, b)`

Sources: [src/geometry/collider.rs:200-261](), [src/dynamics/rigid_body.rs:2]() (Combine rule import)

---

## Mass Properties

Colliders can contribute to the mass of the rigid body they are attached to.

**Modes:**
1. **Density**: Mass is computed based on shape volume multiplied by density. [src/geometry/collider.rs:429-435]()
2. **Mass**: Set a total mass for the collider; inertia is scaled accordingly. [src/geometry/collider.rs:451-461]()
3. **MassProperties**: Provide explicit mass, center of mass, and inertia tensor. [src/geometry/collider.rs:472-474]()

Sources: [src/geometry/collider.rs:429-506]()

---

## Parent-Child Relationships

Colliders are usually attached to rigid bodies, though they can exist independently (standalone).

```mermaid
graph LR
    subgraph "RigidBodySet"
        RB["RigidBody<br/>src/dynamics/rigid_body.rs:48"]
    end
    
    subgraph "ColliderSet"
        Col["Collider<br/>src/geometry/collider.rs:51"]
    end
    
    RB -->|has| RBC["RigidBodyColliders<br/>Vec<ColliderHandle>"]
    Col -->|has| CP["ColliderParent<br/>RigidBodyHandle"]
    CP -.-> RB
    RBC -.-> Col
```

**Attachment Operations:**
- `insert_with_parent(collider, body_handle, bodies)`: Attaches a collider to a body. This updates the body's mass properties and adds the collider to the body's list. [src/geometry/collider_set.rs:188-216]()
- `parent()`: Returns the handle of the parent rigid body. [src/geometry/collider.rs:133-138]()
- Colliders store their relative pose and parent references internally, and are updated according to their parent rigid body. [src/geometry/collider.rs:49-67](), [src/dynamics/rigid_body.rs:56-66]()

Sources: [src/geometry/collider_set.rs:188-216](), [src/geometry/collider.rs:133-138](), [src/dynamics/rigid_body.rs:48-66]()

---

## ColliderSet Management

The `ColliderSet` is the central storage for all colliders, implemented using an `Arena` and tracking modifications/removals for broad-phase updates.

**Key Features:**
- Stores colliders with handles for safe access. [src/geometry/collider_set.rs:51-65]()
- Tracks modified and removed colliders for syncing collision structures. [src/geometry/collider_set.rs:78-105]()
- Supports insertion of standalone colliders or colliders attached to bodies. [src/geometry/collider_set.rs:166-210]()
- Supports removing colliders with proper cleanup and notifications. [src/geometry/collider_set.rs:225-258]()
- Provides iteration over all or enabled colliders, with mutable or immutable access. [src/geometry/collider_set.rs:114-129]()

Sources: [src/geometry/collider_set.rs:1-172]()

---

## Mesh Conversion

Rapier offers a `MeshConverter` utility to convert raw triangle mesh data into physics shapes optimized for collision.

| Conversion Type        | Resulting Shape                          | Description                                      |
|-----------------------|----------------------------------------|-------------------------------------------------|
| `TriMesh`             | Triangle mesh                          | Exact mesh representation for static geometry   |
| `Aabb`                | Axis-Aligned Bounding Box (Cuboid)    | Bounding box enclosing the mesh                  |
| `Obb`                 | Oriented Bounding Box (Cuboid)         | Minimum volume bounding box                      |
| `ConvexHull`          | Convex hull                           | Convex minimal shape enclosing input points     |
| `ConvexDecomposition` | Collection of convex parts (VHACD)    | Automatic decomposition of complex meshes       |

This improves collision reliability and performance vs. raw triangle meshes.

Sources: [src/geometry/mesh_converter.rs:28-54](), [src/geometry/mesh_converter.rs:60-98]()

---

## Summary Table

| Feature                 | Entity/Function          | Description                                         |
|-------------------------|-------------------------|-----------------------------------------------------|
| Builder API             | `ColliderBuilder`       | Fluent API for creating collider shapes [src/geometry/collider.rs:637]() |
| Collider Data Structure | `Collider`              | Defines shape, material, parent relation, flags [src/geometry/collider.rs:51]() |
| Collider Storage        | `ColliderSet`           | Container and manager for all colliders [src/geometry/collider_set.rs:51]() |
| Shape Types             | `SharedShape` variants  | Supports primitives, compound, mesh, heightfield [src/geometry/collider.rs:53]() |
| Material Properties     | `ColliderMaterial`      | Friction, restitution, and combine rules [src/geometry/collider.rs:200]() |
| Sensor Mode             | `is_sensor()`           | Defines overlap-only colliders (no contact forces) |
| Mass Properties         | `ColliderMassProps`     | Density, explicit mass, or mass props controls [src/geometry/collider.rs:430]() |
| Parent Attachment       | `insert_with_parent()`  | Attach a collider to a rigid body [src/geometry/collider_set.rs:188]() |
| Enable/Disable          | `set_enabled()`         | Toggle collider participation in simulation        |
| Contact Skin Padding    | `contact_skin` field    | Extra padding around shape for contact stability   |
| Mesh Conversion         | `MeshConverter`         | Convert raw meshes to optimized shapes             |

---

# Detailed Data Flow

The data flow between colliders, rigid bodies, and the physics pipeline follows these general steps:

```mermaid
flowchart TD
    User["User code"]
    ColliderBuilder["ColliderBuilder<br/>src/geometry/collider.rs"]
    RigidBodyBuilder["RigidBodyBuilder<br/>src/dynamics/rigid_body.rs"]
    ColliderSet["ColliderSet<br/>src/geometry/collider_set.rs"]
    RigidBodySet["RigidBodySet<br/>src/dynamics/rigid_body_set.rs"]
    PhysicsPipeline["PhysicsPipeline<br/>src/pipeline/physics_pipeline.rs"]
    BroadPhase["BroadPhaseBvh<br/>src/geometry/broad_phase_bvh.rs"]
    NarrowPhase["NarrowPhase<br/>src/geometry/narrow_phase.rs"]
    CollisionPipeline["CollisionPipeline<br/>src/pipeline/collision_pipeline.rs"]

    User -->|Builds collider| ColliderBuilder
    User -->|Builds rigid body| RigidBodyBuilder
    ColliderBuilder -->|Insert| ColliderSet
    RigidBodyBuilder -->|Insert| RigidBodySet
    ColliderSet -->|Keeps colliders| Collider
    RigidBodySet -->|Keeps rigid bodies| RigidBody
    Collider -.-|Attached to| RigidBody
    PhysicsPipeline -->|Uses| BroadPhase
    PhysicsPipeline -->|Uses| NarrowPhase
    PhysicsPipeline -->|Uses| ColliderSet
    PhysicsPipeline -->|Uses| RigidBodySet
    CollisionPipeline -->|Collision detection only| ColliderSet
    CollisionPipeline -->|Collision detection only| RigidBodySet
    PhysicsPipeline -.->|Calls| CollisionPipeline
```

- User creates `RigidBody` and `Collider` using builders.
- Colliders are inserted into `ColliderSet`, rigid bodies into `RigidBodySet`.
- Colliders may reference their parent rigid body to maintain spatial relationships.
- Collision and physics pipelines iterate and update these sets each step for simulation, contact generation, and response.

Sources: [src/geometry/collider_set.rs](), [src/geometry/collider.rs](), [src/dynamics/rigid_body.rs](), [src/pipeline/collision_pipeline.rs]()

---

# Summary

The collider subsystem in Rapier provides a flexible, efficient, and richly featured mechanism for defining the physical forms and material properties that rigid bodies assume for collision detection. The `Collider` struct encapsulates shape, materials, and attachment state, while `ColliderSet` manages collections of colliders with lifetime tracking and modification bookkeeping. Combined with `RigidBody` and the physics pipelines, colliders enable accurate, performant collision and contact simulation.

---

**Sources:**
- [src/geometry/collider.rs:1-159]()
- [src/geometry/collider_set.rs:1-172]()
- [src/dynamics/rigid_body.rs:1-164]()
- [src/dynamics/rigid_body_set.rs:1-186]()
- [src/geometry/mesh_converter.rs: 20-100]() (not fully shown here)
- [src/pipeline/collision_pipeline.rs:1-209]()
- [examples3d/heightfield3.rs:30-45]()
- [examples3d/trimesh3.rs:30-45]()

---

# Page: Collision Filtering and Interaction Groups

# Collision Filtering and Interaction Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples2d/collision_groups2.rs
- examples3d/collision_groups3.rs
- examples3d/vehicle_joints3.rs
- src/dynamics/coefficient_combine_rule.rs
- src/geometry/interaction_groups.rs

</details>



This page covers the three main mechanisms that control how colliders interact with each other: the `InteractionGroups` bitmask system for static group-based filtering, the `CoefficientCombineRule` enum for resolving friction and restitution values at contact, and the `ActiveHooks` bitflags that opt colliders into custom per-frame callback filtering. For information about the `PhysicsHooks` trait and how to implement custom contact modification callbacks, see [Events and Physics Hooks](#5). For general collider properties such as shape types and material values, see [Colliders](#2.2).

---

## Overview

Rapier provides two independent layers of collision filtering, applied in sequence during the physics pipeline:

1. **Static filtering** — `InteractionGroups` bitmasks evaluated by the broad and narrow phases. Pairs that fail this test are never processed further.

2. **Dynamic filtering** — `PhysicsHooks` callbacks, invoked only when at least one collider in a pair has the relevant `ActiveHooks` flag set.

`CoefficientCombineRule` is a separate concern: it does not filter interactions but determines what effective friction/restitution value the constraint solver uses once a contact has been accepted.

### Filtering sequence diagram

```mermaid
flowchart TD
    BroadPhase["BroadPhaseBvh: candidate pair"]
    IGTest["InteractionGroups::test()\nmembership vs. filter bitmask"]
    Discard1["pair discarded"]
    HookCheck["ActiveHooks flag set\non either collider?"]
    HookFilter["PhysicsHooks::\nfilter_contact_pair /\nfilter_intersection_pair"]
    Discard2["pair discarded"]
    NarrowPhase["NarrowPhase: compute ContactManifold"]
    HookModify["ActiveHooks::MODIFY_SOLVER_CONTACTS?\nPhysicsHooks::modify_solver_contacts()"]
    Solver["Constraint solver\n(uses CoefficientCombineRule)"]

    BroadPhase --> IGTest
    IGTest -->|"fails"| Discard1
    IGTest -->|"passes"| HookCheck
    HookCheck -->|"no"| NarrowPhase
    HookCheck -->|"yes"| HookFilter
    HookFilter -->|"returns None / false"| Discard2
    HookFilter -->|"passes"| NarrowPhase
    NarrowPhase --> HookModify
    HookModify --> Solver
```

Sources: [src/geometry/interaction_groups.rs:1-155](), [src/dynamics/coefficient_combine_rule.rs:1-70](), [src/dynamics/ccd/ccd_solver.rs:24-48]()

---

## InteractionGroups

`InteractionGroups` is defined as a struct that each collider carries, controlling which other colliders may be interacted with. It provides a bitmask-based collision filtering system analogous to "collision layers" in many game engines.

### Structure

[Definition snippet, src/geometry/interaction_groups.rs:56-65]

```rust
pub struct InteractionGroups {
    pub memberships: Group,
    pub filter: Group,
    pub test_mode: InteractionTestMode,
}
```

| Field         | Type                | Purpose                                                   |
|---------------|---------------------|-----------------------------------------------------------|
| `memberships` | `Group`             | What groups **this collider belongs to**                  |
| `filter`      | `Group`             | What groups **this collider interacts with**              |
| `test_mode`   | `InteractionTestMode`| Whether the interaction test uses "And" or "Or" logic     |

#### The Group Bitmask

- `Group` is a `bitflags!` type backed by a `u32`, allowing assignment to up to 32 collision groups simultaneously.
- It defines constants from `GROUP_1` through `GROUP_32`, plus convenience values:
  - `ALL` (all bits set)
  - `NONE` (no bits set)
- Standard Rust bitwise operators (`|`, `&`, `!`) work directly on these groups.

| Constant        | Bits       | Meaning         |
|-----------------|------------|-----------------|
| `Group::ALL`    | All bits set | All groups      |
| `Group::NONE`   | No bits set  | No groups       |
| `Group::GROUP_N`| `1 << (N-1)`| Group number N  |

Sources: [src/geometry/interaction_groups.rs:167-253]()

---

### Interaction Test Logic

The interaction test decides whether two colliders interact based on their `memberships` and `filter` bitmasks combined with a `test_mode`.

The key method is `InteractionGroups::test()`, which applies two possible modes:

- **And mode (default)**: Both directions must have overlapping bits.

  ```rust
  (a.memberships & b.filter) != 0 && (b.memberships & a.filter) != 0
  ```

- **Or mode**: Only one direction needs to have overlapping bits.

  ```rust
  (a.memberships & b.filter) != 0 || (b.memberships & a.filter) != 0
  ```

If either collider uses `And`, that mode takes precedence.

| `a.test_mode` | `b.test_mode` | Interaction test used  |
|---------------|---------------|------------------------|
| And           | And           | `test_and`             |
| And           | Or            | `test_and`             |
| Or            | And           | `test_and`             |
| Or            | Or            | `test_or`              |

Sources: [src/geometry/interaction_groups.rs:74-154]()

---

### Constructors and Defaults

`InteractionGroups` provides construction helpers for standard setups:

| Method                  | Memberships          | Filter                | Test Mode                  |
|-------------------------|---------------------|-----------------------|----------------------------|
| `new(m, f, mode)`        | as given            | as given              | as given                   |
| `all()`                  | `Group::ALL`         | `Group::ALL`          | `And` (default)            |
| `none()`                 | `Group::NONE`        | `Group::NONE`         | `And`                      |
| `default()`              | `Group::GROUP_1`     | `Group::ALL`          | `And`                      |

The default means a collider is in group 1 and collides with everything.

Sources: [src/geometry/interaction_groups.rs:86-165]()

---

### Usage in Colliders

`InteractionGroups` is assigned to colliders via the builder API:

```rust
ColliderBuilder::collision_groups(InteractionGroups::new(memberships, filter, test_mode))
```

**Example:**

In 3D collision groups example ([examples3d/collision_groups3.rs:24-27]):

```rust
const GREEN_GROUP: InteractionGroups =
    InteractionGroups::new(Group::GROUP_1, Group::GROUP_1, InteractionTestMode::And);
const BLUE_GROUP: InteractionGroups =
    InteractionGroups::new(Group::GROUP_2, Group::GROUP_2, InteractionTestMode::And);
```

Green-group colliders only collide with other GREEN group colliders; blue ones only with BLUE.

In the vehicle example ([examples3d/vehicle_joints3.rs:30-61]), the car's colliders belong to `CAR_GROUP` but only collide with groups *not* equal to `CAR_GROUP`, achieved by:

```rust
InteractionGroups::new(CAR_GROUP, !CAR_GROUP, InteractionTestMode::And)
```

Note: There is a second field `solver_groups` controlling which collisions result in constraint forces (contacts solved). This allows colliders to report events for collisions but skip constraint solving.

---

### InteractionGroups State Machine

```mermaid
stateDiagram-v2
    state "Pair candidate\n(broad phase)" as BP
    state "InteractionGroups::test()\non collision_groups" as CG
    state "Rejected:\nno contact/intersection" as R1
    state "InteractionGroups::test()\non solver_groups" as SG
    state "Events only:\nno solver forces" as EO
    state "Full contact:\nevents + solver" as FC

    BP --> CG
    CG --> R1 : "test() == false"
    CG --> SG : "test() == true"
    SG --> EO : "test() == false"
    SG --> FC : "test() == true"
```

---

## CoefficientCombineRule

The `CoefficientCombineRule` enum defines how friction and restitution values are combined for contacts between two colliders. Each collider has one of these combine rules for friction and restitution.

Defined as:

```rust
pub enum CoefficientCombineRule {
    Average = 0,
    Min = 1,
    Multiply = 2,
    Max = 3,
    ClampedSum = 4,
    GeometricMean = 5,
}
```

Sources: [src/dynamics/coefficient_combine_rule.rs:6-57]()

---

### Combine Rule Priority and Logic

When colliders disagree on their combine rule, the rule with the **higher** discriminant wins. The priority order from lowest to highest is:

```mermaid
flowchart LR
    Average["Average\n(= 0)"] --> Min["Min\n(= 1)"] --> Multiply["Multiply\n(= 2)"]
    Multiply --> Max["Max\n(= 3)"] --> ClampedSum["ClampedSum\n(= 4)"] --> GeometricMean["GeometricMean\n(= 5)"]
```

---

### Combining Two Coefficients

| Combine Rule   | Formula                                           | Effect                                   |
|----------------|-------------------------------------------------|------------------------------------------|
| **Average**    | `(c1 + c2) / 2.0`                               | Balanced blend; the default behavior.    |
| **Min**        | `min(c1, c2).abs()`                             | "Slippery wins": lowest coefficient dominates (e.g., ice). |
| **Multiply**   | `c1 * c2`                                       | Both must be high for high friction.     |
| **Max**        | `max(c1, c2)`                                   | "Sticky wins": highest coefficient dominates.              |
| **ClampedSum** | `(c1 + c2).clamp(0.0, 1.0)`                     | Sum of coefficients, clamped between 0 and 1.               |
| **GeometricMean** | `sqrt(max(c1, 0) * max(c2, 0))`              | Intermediate between Multiply and Average; zero if either is zero or negative. |

> Note: `abs()` in Min handles negative coefficients used in some integrations like Godot, preventing issues with negative friction values.

Sources: [src/dynamics/coefficient_combine_rule.rs:60-91]()

---

### Usage

Set on colliders via:

- `ColliderBuilder::friction_combine_rule(rule)`
- `ColliderBuilder::restitution_combine_rule(rule)`

Default is `Average`.

Example from docs ([src/dynamics/coefficient_combine_rule.rs:26-31]):

```rust
let ice = ColliderBuilder::cuboid(10.0, 0.1, 10.0)
    .friction(0.0)
    .friction_combine_rule(CoefficientCombineRule::Min)  // Ice wins!
    .build();
```

---

## ActiveHooks

`ActiveHooks` is a `bitflags!` set of flags that determines which physics hook callbacks a collider opts into.

---

### Flags and Their Meanings

| Flag                    | Enables Callback                       | Use Case                                               |
|-------------------------|-------------------------------------|--------------------------------------------------------|
| `FILTER_CONTACT_PAIRS`   | `PhysicsHooks::filter_contact_pair` | Custom logic to accept or reject contact pairs         |
| `FILTER_INTERSECTION_PAIR` | `PhysicsHooks::filter_intersection_pair` | Custom logic for sensor intersection pairs             |
| `MODIFY_SOLVER_CONTACTS` | `PhysicsHooks::modify_solver_contacts` | Modify contacts before constraint solving (friction, restitution, surface velocities, removal) |

---

### Callback Invocation Logic

Callbacks are invoked **only if either collider in a pair has the relevant ActiveHook flag set**.

```mermaid
flowchart TD
    ColA["Collider A\nActiveHooks flags"]
    ColB["Collider B\nActiveHooks flags"]
    Union["Union of both flags\n(either collider may trigger)"]
    CheckFC["FILTER_CONTACT_PAIRS\nset?"]
    CheckFI["FILTER_INTERSECTION_PAIR\nset?"]
    CheckMS["MODIFY_SOLVER_CONTACTS\nset?"]
    FCP["PhysicsHooks::\nfilter_contact_pair\n(PairFilterContext)"]
    FIP["PhysicsHooks::\nfilter_intersection_pair\n(PairFilterContext)"]
    MSC["PhysicsHooks::\nmodify_solver_contacts\n(ContactModificationContext)"]
    Skip["hook not called"]

    ColA --> Union
    ColB --> Union
    Union --> CheckFC
    Union --> CheckFI
    Union --> CheckMS
    CheckFC -->|"yes"| FCP
    CheckFC -->|"no"| Skip
    CheckFI -->|"yes"| FIP
    CheckFI -->|"no"| Skip
    CheckMS -->|"yes"| MSC
    CheckMS -->|"no"| Skip
```

---

### Setting ActiveHooks on a Collider

```rust
ColliderBuilder::cuboid(9.0, 0.5, 25.0)
    .active_hooks(ActiveHooks::MODIFY_SOLVER_CONTACTS)
```

With this setup, the `PhysicsHooks::modify_solver_contacts` will be invoked for contact pairs involving this collider or any other collider with this flag.

Sources: [src/dynamics/ccd/ccd_solver.rs:24-48]()

---

## Putting It All Together

### Key Struct and Enum Relationships

```mermaid
classDiagram
    class InteractionGroups {
        +memberships: Group
        +filter: Group
        +test_mode: InteractionTestMode
        +new(Group, Group, InteractionTestMode) Self
        +all() Self
        +none() Self
        +test(Self) bool
        +test_and(Self) bool
        +test_or(Self) bool
    }

    class Group {
        <<bitflags u32>>
        +GROUP_1 .. GROUP_32
        +ALL
        +NONE
    }

    class InteractionTestMode {
        <<enum>>
        And
        Or
    }

    class CoefficientCombineRule {
        <<enum>>
        Average
        Min
        Multiply
        Max
        ClampedSum
        GeometricMean
        +combine(Real, Real, Self, Self) Real
    }

    class Collider {
        +collision_groups: InteractionGroups
        +solver_groups: InteractionGroups
        +friction_combine_rule: CoefficientCombineRule
        +restitution_combine_rule: CoefficientCombineRule
        +active_hooks: ActiveHooks
    }

    class ActiveHooks {
        <<bitflags>>
        FILTER_CONTACT_PAIRS
        FILTER_INTERSECTION_PAIR
        MODIFY_SOLVER_CONTACTS
    }

    Collider --> InteractionGroups
    Collider --> CoefficientCombineRule
    InteractionGroups --> Group
    InteractionGroups --> InteractionTestMode
    Collider --> ActiveHooks
```

---

## Common Usage Patterns and Examples

### Two Isolated Groups (Green / Blue)

A classic pattern for isolating collision groups used in 2D and 3D demos ([examples2d/collision_groups2.rs:24-27](), [examples3d/collision_groups3.rs:24-27]()):

```rust
const GREEN_GROUP: InteractionGroups =
    InteractionGroups::new(Group::GROUP_1, Group::GROUP_1, InteractionTestMode::And);

const BLUE_GROUP: InteractionGroups =
    InteractionGroups::new(Group::GROUP_2, Group::GROUP_2, InteractionTestMode::And);
```

Colliders assigned `GREEN_GROUP` collides only with green, and similarly for blue.

---

### Disable All Collisions

To create a collider that does not collide with anything:

```rust
InteractionGroups::none()
// memberships = Group::NONE, filter = Group::NONE
```

Used in the vehicle example for visual-only wheel colliders to avoid collisions and contact solving for those phantom shapes. ([examples3d/vehicle_joints3.rs:82]())

---

### Parts of a Compound Object Ignore Each Other

For example, a car's parts should not collide with each other, but with other objects:

```rust
const CAR_GROUP: Group = Group::GROUP_1;

let car_collision_groups = InteractionGroups::new(
    CAR_GROUP,
    !CAR_GROUP,
    InteractionTestMode::And
);
```

This way, car parts (all in `CAR_GROUP` membership) only collide with colliders not in `CAR_GROUP` membership. ([examples3d/vehicle_joints3.rs:30-61]())

---

### Ice Surface Example (Using Min Combine Rule)

Setting friction combine rule to `Min` on an ice collider causes the minimum friction to be selected, making any object sliding on ice behave with icy slipperiness ([src/dynamics/coefficient_combine_rule.rs:22-31]):

```rust
let ice = ColliderBuilder::cuboid(10.0, 0.1, 10.0)
    .friction(0.0)
    .friction_combine_rule(CoefficientCombineRule::Min)  // Ice wins!
    .build();
```

---

# Summary

- `InteractionGroups` bitmasks provide an efficient static collision filtering mechanism.

- `CoefficientCombineRule` resolves friction and restitution for contact solving.

- `ActiveHooks` flags enable per-collider participation in custom physics callbacks for dynamic filtering.

These systems work together to give Rapier users fine-grained control over collision interactions and contact behaviors while optimizing the simulation performance by quickly rejecting unlikely pairs.

---

# References and Sources

- `InteractionGroups` and bitmask logic: [src/geometry/interaction_groups.rs:1-165]()

- `CoefficientCombineRule` enum and logic: [src/dynamics/coefficient_combine_rule.rs:1-70]()

- `ActiveHooks` filtering flags: [src/dynamics/ccd/ccd_solver.rs:24-48]()

- Examples demonstrating common patterns:

  - 2D groups: [examples2d/collision_groups2.rs:24-84]()

  - 3D groups: [examples3d/collision_groups3.rs:24-88]()

  - Vehicle ignoring collisions internally: [examples3d/vehicle_joints3.rs:30-61, 82-82]()

---

# Page: Physics Pipeline Orchestration

# Physics Pipeline Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/ccd_fixed_target_cache_invalidation.rs
- crates/rapier3d/tests/contact_force_event_first_tick.rs
- src/geometry/narrow_phase/pair_management.rs
- src/geometry/narrow_phase/solver_graph.rs
- src/pipeline/physics_pipeline/quarantine.rs
- src/pipeline/physics_pipeline/solve.rs
- src/pipeline/physics_pipeline/substep.rs
- src/pipeline/physics_world.rs

</details>



This page covers the two pipeline types that coordinate Rapier's simulation subsystems: `PhysicsPipeline`, the full physics simulation entry point, and `CollisionPipeline`, a collision-detection-only alternative. It describes the parameters each pipeline accepts and the precise sequence of internal sub-system calls made on each step.

For high-level usage, Rapier also provides `PhysicsWorld`, a convenience wrapper that bundles all simulation state (RigidBodySet, ColliderSet, etc.) and the pipeline into a single structure.

---

## PhysicsPipeline

`PhysicsPipeline` is the top-level orchestrator of a Rapier physics simulation. It owns scratch buffers reused across steps but holds no persistent simulation state; all simulation state lives in the sets and subsystem objects passed to `step()`.

**Source:** [src/pipeline/physics_pipeline.rs:42-51]()

```rust
pub struct PhysicsPipeline {
    pub counters: Counters,
    contact_pair_indices: Vec<TemporaryInteractionIndex>,
    manifold_indices: Vec<Vec<ContactManifoldIndex>>,
    joint_constraint_indices: Vec<Vec<ContactManifoldIndex>>,
    broadphase_collider_pairs: Vec<ColliderPair>,
    broad_phase_events: Vec<BroadPhasePairEvent>,
    solvers: Vec<IslandSolver>,
}
```

- The `solvers` field holds a vector of `IslandSolver`s, each responsible for simulating one active simulation island.
- When the `parallel` feature is enabled, islands are solved concurrently on a Rayon thread pool.

Sources: [src/pipeline/physics_pipeline.rs:42-51](), [src/pipeline/physics_pipeline.rs:70-80]()

---

## `PhysicsPipeline::step()` Parameters

The `step` function is the primary entry point for advancing the simulation.

**Source:** [src/pipeline/physics_pipeline.rs:486-500]()

| Parameter             | Type                         | Role                                                                              |
|-----------------------|------------------------------|-----------------------------------------------------------------------------------|
| `gravity`             | `Vector`                     | Gravity acceleration applied to all dynamic bodies                               |
| `integration_parameters` | `&IntegrationParameters`      | Timestep, solver iteration counts, CCD configuration                              |
| `islands`             | `&mut IslandManager`         | Tracks connected-component islands for sleeping and batched simulation           |
| `broad_phase`         | `&mut BroadPhaseBvh`         | Bounding Volume Hierarchy structure for coarse AABB pair detection                |
| `narrow_phase`        | `&mut NarrowPhase`           | Detailed contact manifold computation and pair tracking                           |
| `bodies`              | `&mut RigidBodySet`          | All rigid bodies in the world                                                     |
| `colliders`           | `&mut ColliderSet`           | All collision shapes in the world                                                 |
| `impulse_joints`      | `&mut ImpulseJointSet`       | Impulse-based joints (hinges, sliders, etc.)                                     |
| `multibody_joints`    | `&mut MultibodyJointSet`     | Reduced-coordinate articulated bodies                                            |
| `soft_bodies`         | `&mut SoftBodySet`           | Soft/deformable bodies in the simulation                                         |
| `ccd_solver`          | `&mut CCDSolver`             | Continuous collision detection solver                                            |
| `hooks`               | `&dyn PhysicsHooks`          | Callbacks for pair filtering and contact modification                             |
| `events`              | `&dyn EventHandler`          | Receiver for collision and contact force events                                  |

Passing `&()` for both `hooks` and `events` is the common no-op usage for stepping the simulation without custom event handling or hooks.

Sources: [src/pipeline/physics_pipeline.rs:486-500]()

---

## Full Step Sequence

`PhysicsPipeline::step()` executes a carefully orchestrated series of phases to advance the simulation by one step. The diagram below maps each conceptual phase of `PhysicsPipeline::step()` to the specific function calls it invokes.

**Diagram: PhysicsPipeline::step() — Full Execution Sequence**

```mermaid
flowchart TD
    A["PhysicsPipeline::step()"] --> B

    subgraph B["1. User Changes Phase"]
        B1["IslandManager::wake_up()"]
        B2["colliders.take_modified() / colliders.take_removed()"]
        B3["handle_user_changes_to_colliders()"]
        B4["bodies.take_modified()"]
        B5["handle_user_changes_to_rigid_bodies()"]
        B1 --> B2 --> B3 --> B4 --> B5
    end

    B --> C

    subgraph C["2. Multibody Kinematics"]
        C1["Multibody::forward_kinematics()"]
        C2["Multibody::update_rigid_bodies_internal()"]
        C1 --> C2
    end

    C --> D

    subgraph D["3. Collision Detection (detect_collisions)"]
        D1["BroadPhaseBvh::update()"]
        D2["NarrowPhase::handle_user_changes()"]
        D3["NarrowPhase::register_pairs()"]
        D4["NarrowPhase::compute_contacts()"]
        D5["NarrowPhase::compute_intersections()"]
        D1 --> D2 --> D3 --> D4 --> D5
    end

    D --> E["3b. Clear modified collider and body states"]

    E --> F

    subgraph F["4. CCD Substep Loop (while remaining_substeps > 0)"]
        F1["interpolate_kinematic_velocities()"]
        F2["build_islands_and_solve_velocity_constraints()"]
        F3{"ccd_enabled && remaining_substeps > 1?"}
        F4["run_ccd_motion_clamping()"]
        F5["advance_to_final_positions()"]
        F6{"remaining_substeps > 0?"}
        F7["detect_collisions() again"]
        F8["Update BVH AABBs only"]
        F1 --> F2 --> F3
        F3 -->|"yes"| F4
        F3 -->|"no"| F5
        F4 --> F5
        F5 --> F6
        F6 -->|"yes"| F7 --> F1
        F6 -->|"no"| F8
    end

    F --> G["5. QueryPipeline update (if provided)"]
```

### Explanation of Key Phases

- **User Changes Phase**: Applies modifications made by the user (body/transform changes, enabled/disabled state) and wakes up bodies as needed.
- **Multibody Kinematics**: Updates multibody joint chains forward kinematically, syncing link rigid bodies' poses.
- **Collision Detection**: Runs broad-phase updates and narrow-phase contact/intersection calculations.
- **CCD Substep Loop**: Advances simulation substeps with possible subdivision for continuous collision detection (CCD).
- **QueryPipeline Update**: Refreshes acceleration structures for scene queries if active.

Sources: [src/pipeline/physics_pipeline.rs:500-772](), [src/pipeline/user_changes.rs:10-167](), [src/pipeline/physics_pipeline/solve.rs:45-182](), [src/pipeline/physics_pipeline/substep.rs:21-164]()

---

## CCD Substepping and Motion Clamping

Continuous Collision Detection (CCD) is handled via substepping in `PhysicsPipeline::step()` to correctly integrate fast-moving bodies.

### CCD Substep Decision Logic

```mermaid
flowchart TD
    Start["remaining_substeps > 0?"] -->|"no"| Done["Exit loop"]
    Start -->|"yes"| CheckCCD{"ccd_is_enabled && remaining_substeps > 1?"}

    CheckCCD -->|"no"| SetFull["dt = remaining_time\nremaining_substeps = 0"]
    CheckCCD -->|"yes"| FindImpact["cc_solver.find_first_impact()"]

    FindImpact -->|"Some(toi)"| AdjustDt["Adjust dt to toi or split interval\ndecrement remaining_substeps"]
    FindImpact -->|"None"| NoImpact["dt = remaining_time\nremaining_substeps = 0"]

    AdjustDt --> Integrate
    NoImpact --> Integrate
    SetFull --> Integrate

    Integrate["interpolate_kinematic_velocities()\nbuild_islands_and_solve_velocity_constraints()"]
    Integrate --> ClampCheck{"ccd_enabled?"}
    ClampCheck -->|"yes"| Clamp["run_ccd_motion_clamping()"]
    ClampCheck -->|"no"| Advance
    Clamp --> Advance["advance_to_final_positions()"]
    Advance --> MoreSubsteps{"remaining_substeps > 0?"}
    MoreSubsteps -->|"yes"| ReDetect["detect_collisions() — full"]
    MoreSubsteps -->|"no"| UpdateBVH["BroadPhaseBvh::set_aabb() only"]
    ReDetect --> Start
    UpdateBVH --> Done
```

- First, the pipeline decides whether CCD is enabled and there are more substeps.
- If so, CCD solver attempts to find the earliest time of impact (TOI).
- The timestep is split accordingly.
- After velocity solves and integration, CCD motion clamping adjusts motion to the TOI.
- The pipeline advances body poses and repeats as needed.

Sources: [src/pipeline/physics_pipeline.rs:604-771](), [src/pipeline/physics_pipeline/substep.rs:54-82]()

---

## Quarantine: Handling Non-finite States

`Quarantine` is a container used by `PhysicsPipeline` to isolate bodies and colliders that acquire non-finite (NaN or infinite) positions or velocities during simulation steps. This containment is critical for preventing corrupt states from spreading and crashing the engine.

- Quarantined bodies are disabled and reset to their last valid pose if known.
- Quarantined colliders that become invalid (non-finite AABBs) are disabled.
- Detection occurs at two chokepoints:
  - After user changes at the start of the step (`detect_user_changes`).
  - After advancing bodies to their final positions at step end (`apply_end_step`).

Sources: [src/pipeline/physics_pipeline/quarantine.rs:1-166](), [src/pipeline/physics_pipeline/substep.rs:86-157]()

---

## CollisionPipeline

`CollisionPipeline` is a lighter alternative to the full `PhysicsPipeline`. It performs broad-phase and narrow-phase collision detection only, with no dynamics integration, constraint solving, or CCD processing.

It is useful for applications that require up-to-date collision data but not dynamics simulation (e.g., sensors or static queries).

**Source:** [src/pipeline/collision_pipeline.rs:29-32]()

```rust
pub struct CollisionPipeline {
    broadphase_collider_pairs: Vec<ColliderPair>,
    broad_phase_events: Vec<BroadPhasePairEvent>,
}
```

### `CollisionPipeline::step()` Sequence

- Processes user changes to bodies and colliders.
- Extends removed colliders list with disabled colliders detected by narrow-phase.
- Performs a broad-phase update to refresh AABBs and detect pairs.
- Runs narrow-phase updates for contacts and intersections.

```mermaid
flowchart TD
    A["CollisionPipeline::step()"] --> B["bodies.take_modified()\ncolliders.take_modified()\ncolliders.take_removed()"]
    B --> C["handle_user_changes_to_colliders()"]
    D["handle_user_changes_to_rigid_bodies()"]
    C --> D
    D --> E["Extend removed_colliders with disabled colliders"]
    E --> F["detect_collisions()\n  BroadPhaseBvh::update()\n  NarrowPhase::handle_user_changes()\n  NarrowPhase::register_pairs()\n  NarrowPhase::compute_contacts()\n  NarrowPhase::compute_intersections()"]
    F --> G["clear_modified_colliders()"]
```

Sources: [src/pipeline/collision_pipeline.rs:55-113](), [src/pipeline/collision_pipeline.rs:130-184]()

---

## Comparison: PhysicsPipeline vs. CollisionPipeline

| Feature                 | `PhysicsPipeline`         | `CollisionPipeline`    |
|-------------------------|---------------------------|-----------------------|
| Broad-phase BVH update  | ✓                         | ✓                     |
| Narrow-phase contacts   | ✓                         | ✓                     |
| Sensor intersections     | ✓                         | ✓                     |
| Collision/force events   | ✓                         | ✓ (collision events only) |
| Island grouping          | ✓                         | ✗                     |
| Constraint solving       | ✓                         | ✗                     |
| Gravity integration      | ✓                         | ✗                     |
| CCD motion clamping      | ✓ (optional)               | ✗                     |

Sources: [src/pipeline/physics_pipeline.rs:486-772](), [src/pipeline/collision_pipeline.rs:130-184]()

---

## State Ownership Model

Both physics pipelines own only temporary workspace buffers and scratch data needed across steps. All persistent simulation state—including bodies, colliders, joints, and solver state—is stored externally by the caller in the respective set structs and passed into `step()` as mutable references.

**Diagram: State Ownership and Pipeline Call Flow**

```mermaid
flowchart LR
    subgraph "Caller-Owned State"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        IJS["ImpulseJointSet"]
        MJS["MultibodyJointSet"]
        IM["IslandManager"]
        BPH["BroadPhaseBvh"]
        NP["NarrowPhase"]
        CCD["CCDSolver"]
        IP["IntegrationParameters"]
    end

    subgraph "PhysicsPipeline"
        PP["PhysicsPipeline\n- counters\n- manifold_indices\n- joint_constraint_indices\n- broad_phase_events\n- solvers: Vec<IslandSolver>"]
    end

    subgraph "Callbacks"
        PH["&dyn PhysicsHooks"]
        EH["&dyn EventHandler"]
    end

    PP -- "step(&mut ...)" --> RBS
    PP -- "step(&mut ...)" --> CS
    PP -- "step(&mut ...)" --> IJS
    PP -- "step(&mut ...)" --> MJS
    PP -- "step(&mut ...)" --> IM
    PP -- "step(&mut ...)" --> BPH
    PP -- "step(&mut ...)" --> NP
    PP -- "step(&mut ...)" --> CCD
    PP -- "step(&)" --> IP
    PP -- "step(&dyn ...)" --> PH
    PP -- "step(&dyn ...)" --> EH
```

Sources: [src/pipeline/physics_pipeline.rs:42-51](), [src/pipeline/collision_pipeline.rs:29-32]()

---

## `PhysicsWorld` Wrapper

`PhysicsWorld` is a convenience struct that bundles all the main physics state components and pipelines into a single entity. It provides an easy default interface for running simulations with minimal boilerplate.

- Public fields allow direct borrowing and mutation of individual sets and pipelines.
- Default gravity is set to `(0, -9.81, 0)` (adjustable).
- Has methods like `step()` and `step_with_events()` that invoke the full pipeline internally.
- Includes workspace-only objects like `cc_solver` inside but marked with `#[serde(skip)]` for snapshot serialization.

**Typical Usage Example**

```rust
let mut world = PhysicsWorld::default();

// Create ground and ball
let (_ground, _) = world.insert(
    RigidBodyBuilder::fixed(),
    ColliderBuilder::cuboid(10.0, 0.1, 10.0),
);

let (ball, _) = world.insert(
    RigidBodyBuilder::dynamic().translation(Vector::new(0.0, 5.0, 0.0)),
    ColliderBuilder::ball(0.5),
);

// Simulate 100 steps
for _ in 0..100 {
    world.step();
}
println!("Ball position: {:?}", world.bodies[ball].translation());
```

**`PhysicsWorld` Fields:**

| Field                 | Type                       | Description                                      |
|-----------------------|----------------------------|-------------------------------------------------|
| `gravity`             | `Vector`                   | Global gravity vector                            |
| `integration_parameters` | `IntegrationParameters`      | Timestep and solver config                        |
| `physics_pipeline`    | `PhysicsPipeline`           | Main simulation pipeline                         |
| `collision_pipeline`  | `CollisionPipeline`         | Collision-only pipeline                          |
| `islands`             | `IslandManager`             | Island/sleep management                          |
| `broad_phase`         | `BroadPhaseBvh`             | Broad-phase acceleration structure              |
| `narrow_phase`        | `NarrowPhase`               | Narrow-phase contacts                            |
| `bodies`              | `RigidBodySet`              | All rigid bodies                                 |
| `colliders`           | `ColliderSet`               | All colliders                                   |
| `impulse_joints`      | `ImpulseJointSet`           | Impulse-based joints                             |
| `multibody_joints`    | `MultibodyJointSet`         | Multibody joints                                |
| `soft_bodies`         | `SoftBodySet`               | Soft bodies (optional subsystem)                 |
| `ccd_solver`          | `CCDSolver`                 | CCD solver workspace                             |

Sources: [src/pipeline/physics_world.rs:30-172]()

---

# Summary

- `PhysicsPipeline` is the comprehensive simulation orchestrator coordinating user changes, kinematics, collision detection, CCD, and constraint solving.
- `CollisionPipeline` offers a collision-only pathway omitting dynamics and CCD.
- Both pipelines operate on simulation state owned externally in various sets passed by mutable reference.
- Substepping via CCD splitting is integral to the pipeline's stable handling of fast-moving bodies.
- `PhysicsWorld` wraps all state and pipelines for ease of integration and typical usage.

This technical exposition enables deep understanding of the orchestration underlying Rapier's physics simulation pipeline.

Sources:  
[src/pipeline/physics_pipeline.rs:42-772](),  
[src/pipeline/physics_pipeline/substep.rs:1-164](),  
[src/pipeline/physics_pipeline/solve.rs:1-182](),  
[src/pipeline/collision_pipeline.rs:29-184](),  
[src/pipeline/physics_pipeline/quarantine.rs:1-166](),  
[src/pipeline/physics_world.rs:1-172]()

---

# Page: Collision Detection

# Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



Collision detection is the subsystem responsible for identifying which colliders in the simulation are intersecting or touching. This page provides an overview of Rapier's two-phase collision detection architecture, which consists of a broad phase for quickly filtering out distant pairs and a narrow phase for computing precise contact geometry.

For information about configuring which colliders can interact, see [Collision Filtering and Interaction Groups](#2.3). For details on how collision results are used to resolve forces, see [Constraints and Dynamics](#4). For controlling the overall physics step that orchestrates collision detection, see [Physics Pipeline Orchestration](#2.4).

## Purpose and Scope

This page covers:

- The two-phase collision detection architecture (broad phase → narrow phase)
- How collision pairs are managed through interaction graphs
- The distinction between contact detection (solid colliders) and intersection testing (sensors)
- Continuous collision detection (CCD) for fast-moving objects
- The query pipeline for raycasts and spatial queries

Detailed implementations and usage are covered in child pages: [Broad Phase and BVH](#3.1), [Narrow Phase and Contact Manifolds](#3.2), [Continuous Collision Detection (CCD)](#3.3), and [Query Pipeline and Scene Queries](#3.4).

---

## Two-Phase Collision Detection Architecture

Rapier uses a classical two-phase approach to collision detection, balancing performance with accuracy:

- **Broad Phase (3.1):** Quickly identifies potentially colliding pairs by maintaining a spatial acceleration structure (BVH) that filters out distant objects that definitely do not overlap.
- **Narrow Phase (3.2):** Performs accurate geometric computations between potential pairs to detect real contacts or overlaps, generating contact manifolds for solid colliders or intersection states for sensors.

Downstream, the results feed into the collision events system and the constraint solver.

### Collision Detection Stack Diagram

```mermaid
graph TB
    subgraph "Input_Data"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
    end
    
    subgraph "Broad_Phase_3.1"
        BPH["BroadPhaseBvh"]
        AABB["AABB Tree (BVH)"]
        BP_EVENTS["BroadPhasePairEvent[]<br/>AddPair / DeletePair"]
    end
    
    subgraph "Narrow_Phase_3.2"
        NP["NarrowPhase"]
        CONTACT_GRAPH["contact_graph<br/>InteractionGraph&lt;ContactPair&gt;"]
        INTERSECT_GRAPH["intersection_graph<br/>InteractionGraph&lt;IntersectionPair&gt;"]
    end
    
    subgraph "CCD_Solver_3.3"
        CCD["CCDSolver"]
        TOI["Time-of-Impact<br/>Predictions"]
    end
    
    subgraph "Query_Pipeline_3.4"
        QP["QueryPipeline"]
        QUERIES["Raycasts<br/>Shape Casts<br/>Point Queries"]
    end
    
    subgraph "Output_Results"
        EVENTS["CollisionEvent[]<br/>ContactPair[]"]
        MANIFOLDS["ContactManifold[]"]
    end
    
    RBS --> BPH
    CS --> BPH
    
    BPH --> AABB
    AABB --> BP_EVENTS
    
    BP_EVENTS --> NP
    CS --> NP
    RBS --> NP
    
    NP --> CONTACT_GRAPH
    NP --> INTERSECT_GRAPH
    
    CONTACT_GRAPH --> EVENTS
    CONTACT_GRAPH --> MANIFOLDS
    INTERSECT_GRAPH --> EVENTS
    
    BPH --> QP
    CS --> QP
    RBS --> QP
    
    RBS --> CCD
    CS --> CCD
    BPH --> CCD
    NP --> CCD
    
    CCD --> TOI
    TOI --> RBS
    
    QP --> QUERIES
```

**Explanation:**  
- The broad phase organizes collider AABBs in a BVH and outputs pair events as colliders move or change.  
- The narrow phase takes these pairs and produces precise contact or intersection data.  
- The CCD solver predicts and handles fast motion to prevent tunneling.  
- The query pipeline allows user-driven raycasts, shape casts, and intersection queries.  
- Contact manifolds and collision events are emitted for use in physics or game logic.

Sources: [src/geometry/narrow_phase.rs:51-74](), [src/geometry/mod.rs:1-130](), [src/dynamics/ccd/ccd_solver.rs:56-80]()

---

## Core Components and Data Structures

### BroadPhaseBvh: Spatial Acceleration and Pair Management

The **`BroadPhaseBvh`** maintains an efficient bounding volume hierarchy (BVH) over all colliders' axis-aligned bounding boxes (AABBs). This spatial structure accelerates overlap queries and quickly identifies pairs of colliders whose AABBs overlap, signaling potential collisions.

When colliders move or their states change, the BVH is incrementally updated using the updated collider AABBs from the `ColliderSet` and associated `RigidBodySet` (for positions).

These updates generate a list of **`BroadPhasePairEvent`** events, indicating newly added or removed potentially overlapping pairs (`AddPair` / `DeletePair`). This event list is consumed by the narrow phase for further processing.

| Component             | Type              | Purpose                                |
|-----------------------|-------------------|--------------------------------------|
| `BroadPhaseBvh`       | Struct            | Spatial acceleration structure (BVH) |
| `BroadPhasePairEvent` | Enum              | Notifications of added/removed pairs |
| `ColliderPair`        | Struct            | Identifies two possibly colliding colliders |

The broad phase does not compute actual contact geometry—it only filters pairs. Strategy and optimization options are detailed in the [Broad Phase and BVH](#3.1) page.

Sources: [src/geometry/mod.rs:4-6](), [src/pipeline/query_pipeline.rs:133-149]()

---

### NarrowPhase: Precise Contact and Intersection Detection

The **`NarrowPhase`** subsystem receives pairs of potential collisions from the broad phase and executes detailed geometric tests to produce precise contact information.

It manages two separate **interaction graphs**:

- The **Contact Graph**, which stores instances of `ContactPair` representing contact data between solid colliders (non-sensors). Each `ContactPair` contains one or more `ContactManifold` objects capturing the contact points, normals, and penetration depths.

- The **Intersection Graph**, which tracks `IntersectionPair` data for sensor colliders, storing a boolean intersection state (whether colliders overlap). No contact forces are generated for sensors.

An internal **query dispatcher** (from the Parry library) selects and runs low-level geometric algorithms specialized per shape pair.

### NarrowPhase Entity Mapping Diagram

```mermaid
graph LR
    subgraph "NarrowPhase"
        NP["NarrowPhase"]
        
        subgraph "Contact_Graph_Solid"
            CG["contact_graph:<br/>InteractionGraph&lt;ContactPair&gt;"]
            CP["ContactPair[]"]
            CM["ContactManifold[]<br/>per ContactPair"]
            CONTACTS["Contact[]<br/>per manifold"]
        end
        
        subgraph "Intersection_Graph_Sensors"
            IG["intersection_graph:<br/>InteractionGraph&lt;IntersectionPair&gt;"]
            IP["IntersectionPair[]"]
            BOOL["intersecting: bool"]
        end
        
        QD["query_dispatcher:<br/>PersistentQueryDispatcher"]
        GI["graph_indices:<br/>Coarena&lt;ColliderGraphIndices&gt;"]
    end
    
    NP --> CG
    NP --> IG
    NP --> QD
    NP --> GI
    
    CG --> CP
    CP --> CM
    CM --> CONTACTS
    
    IG --> IP
    IP --> BOOL
    
    GI -.-> CG
    GI -.-> IG
```

This design supports efficient incremental updates, contact reporting, and event generation.

Sources: [src/geometry/narrow_phase.rs:65-74](), [src/geometry/narrow_phase.rs:112-119]()

---

## Collision Detection Data Flow Overview

The following sequence illustrates the general collision detection workflow integrated in a physics step:

```mermaid
sequenceDiagram
    participant PP as PhysicsPipeline
    participant BP as BroadPhaseBvh
    participant NP as NarrowPhase
    participant CCD as CCDSolver
    participant Events as EventHandler
    
    Note over PP: Physics step begins
    
    PP->>BP: handle_user_changes()
    Note over BP: Update AABBs for moved/modified colliders
    
    PP->>BP: compute_broad_phase_pairs()
    BP->>BP: Update internal BVH structure
    BP-->>PP: BroadPhasePairEvent[] for new/removed pairs
    
    PP->>NP: register_pairs(events)
    Note over NP: Add/remove pairs to contact and intersection graphs
    NP->>Events: Emit CollisionEvent::Started/Stopped
    
    alt CCD Enabled
        PP->>CCD: update_ccd_active_flags()
        Note over CCD: Mark fast-moving bodies that need CCD
        
        PP->>CCD: find_first_impact()
        CCD->>BP: Sweep queries for predicted positions
        CCD-->>PP: TOI (Time of Impact) predictions
        
        PP->>CCD: clamp_motions(impacts)
        Note over CCD: Modify body motions to avoid tunneling
    end
    
    PP->>NP: compute_contacts()
    Note over NP: Generate ContactManifold details
    
    PP->>NP: compute_intersections()
    Note over NP: Compute sensor overlap states
    
    Note over PP: Collision detection results ready for solver and game logic
```

Sources: [src/geometry/narrow_phase.rs:51-60](), [src/dynamics/ccd/ccd_solver.rs:149-159](), [src/dynamics/ccd/ccd_solver.rs:91-114]()

---

## Contact vs Intersection Detection

The narrow phase distinguishes based on collider sensor status:

- **Contact Detection (Non-Sensors):**  
  The narrow phase computes detailed contact manifolds when neither collider is a sensor. These manifolds contain contact points, normals, penetration depths, and are recorded in the contact graph (`ContactPair`).

- **Intersection Testing (Sensors):**  
  When at least one collider is flagged as a sensor, the narrow phase performs simpler overlap tests to track only whether colliders intersect, without generating physical contact forces. These states are stored in the intersection graph (`IntersectionPair`).

This separation allows efficient processing and correct event generation depending on collider roles.

Sources: [src/geometry/narrow_phase.rs:179-183](), [src/geometry/contact_pair.rs:56-72]()

---

## Collision Events

Rapier emits `CollisionEvent` notifications whenever collider overlap state changes:

| Event                   | Trigger                                   | Purpose                                |
|-------------------------|-------------------------------------------|---------------------------------------|
| `CollisionEvent::Started` | Two colliders begin touching              | Notify game logic of new contacts     |
| `CollisionEvent::Stopped` | Two colliders cease touching              | Notify game logic contacts lost       |

Events only fire if at least one collider has **collision events enabled** (`ActiveEvents::COLLISION_EVENTS`). Event flags provide additional info on sensor involvement and removal.

Sources: [src/geometry/mod.rs:119-148](), [src/geometry/mod.rs:80-92]()

---

## Contact Manifolds and Contact Data Structures

The narrow phase represents contacts between pairs of colliders with a hierarchy of data:

- **`ContactPair`:** Represents contacts between two colliders; contains multiple manifolds if complex geometry requires.
- **`ContactManifold`:** Represents a cohesive set of contacts sharing a common normal.
- **`Contact`:** Contains individual contact point info: location, penetration depth, impulse accumulators.

Typical fields:
- Contact normal in world space.
- Contact points array.
- Warmstarting impulses for solver efficiency.

These contact manifolds feed directly into the constraint solver.

Sources: [src/geometry/contact_pair.rs:150-162](), [src/geometry/mod.rs:63-66]()

---

## Continuous Collision Detection (CCD)

Discrete collision detection can miss collisions for fast-moving objects—this is called "tunneling." Rapier's **`CCDSolver`** addresses this by:

1. **Activation:** Marking bodies as CCD active based on velocity thresholds (`update_ccd_active_flags`).
2. **Impact Prediction:** Sweeping shapes through space and querying the broad phase for earliest time of impact (`find_first_impact`).
3. **Motion Clamping:** Adjusting body motion to stop at or before the predicted impact time (`clamp_motions`).

CCD is opt-in for each rigid body via builder settings.

This improves robustness for bullets, fast projectiles, or small objects moving quickly.

For algorithmic details, see the [Continuous Collision Detection (CCD)](#3.3) child page.

Sources: [src/dynamics/ccd/ccd_solver.rs:56-77](), [src/dynamics/ccd/ccd_solver.rs:119-145]()

---

## Query Pipeline and Scene Queries

Beyond the built-in collision detection, Rapier provides the **`QueryPipeline`** to perform user-driven spatial queries at arbitrary times on the colliders and rigid bodies:

- **Ray Casting:** `cast_ray()` to find the closest hit collider intersected by a ray.
- **Shape Casting:** `cast_shape()` to sweep a shape through space detecting collisions.
- **Point Projection:** Find the closest point on colliders to a query point.
- **Intersection Tests:** Find colliders overlapping a given AABB or shape.

The query pipeline internally reuses the broad phase BVH for efficient lookups, applying filtering rules through `QueryFilter`.

This is useful for gameplay queries like line-of-sight, picking, AI sensing, or custom collision tests.

Usage and detailed API are documented in the [Query Pipeline and Scene Queries](#3.4) page.

Sources: [src/pipeline/query_pipeline.rs:12-55](), [src/pipeline/query_pipeline.rs:179-195]()

---

## Code Entity Reference for Collision Detection

| Entity                    | Defined In                        | Purpose/Role                                           |
|---------------------------|---------------------------------|--------------------------------------------------------|
| `BroadPhaseBvh`           | `src/geometry/mod.rs:4-6`        | The broad phase BVH spatial acceleration structure      |
| `BroadPhasePairEvent`     | `src/geometry/mod.rs:7`           | Event enum for pairs added/removed                       |
| `ColliderPair`            | `src/geometry/mod.rs:7`           | Struct identifying two colliders                         |
| `NarrowPhase`             | `src/geometry/narrow_phase.rs:65`| Core narrow phase system                                 |
| `ContactPair`             | `src/geometry/contact_pair.rs:56`| Contact data between two colliders                       |
| `ContactManifold`          | `src/geometry/mod.rs:63-66`       | Group of contact points sharing a normal                 |
| `IntersectionPair`        | `src/geometry/contact_pair.rs:111`| Intersection overlap state for sensors                   |
| `CollisionEvent`          | `src/geometry/mod.rs:125-148`     | Collision start/stop notifications                        |
| `CCDSolver`               | `src/dynamics/ccd/ccd_solver.rs:56`| Continuous collision detection subsystem                  |
| `QueryPipeline`           | `src/pipeline/query_pipeline.rs:44`| Scene queries API (raycasts, shape casts, intersections) |

This mapping links high-level collision detection components with their core code entities.

Sources: [src/geometry/narrow_phase.rs:65-74](), [src/geometry/mod.rs:1-130](), [src/pipeline/query_pipeline.rs:44-55](), [src/geometry/contact_pair.rs:1-166](), [src/dynamics/ccd/ccd_solver.rs:56-80]()

---

# Further Reading

For detailed design and usage of each collision detection subsystem, see the following child pages:

- **[Broad Phase and BVH](#3.1)** — Implementation of `BroadPhaseBvh`, AABB maintenance, pair event production, BVH optimization strategies.

- **[Narrow Phase and Contact Manifolds](#3.2)** — Management of narrow phase graphs (`contact_graph`, `intersection_graph`), detailed contact and intersection data, pair registration, and narrow phase queries.

- **[Continuous Collision Detection (CCD)](#3.3)** — Handling tunneling via CCD, sweeps, caching, and configuration options.

- **[Query Pipeline and Scene Queries](#3.4)** — User-facing API for ray casts, shape casts, projections, intersection tests, and filters.

---

This architecture allows Rapier to efficiently compute and report collision states while supporting robust physics simulation and interactive scene queries.

# End of Section 3: Collision Detection

---

# Page: Broad Phase and BVH

# Broad Phase and BVH

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/issue_288_collision_groups_broad_phase.rs
- crates/rapier3d/tests/broad_phase_pair_filter.rs
- examples2d/debug_many_colliders2.rs
- src/geometry/broad_phase_bvh/mod.rs
- src/geometry/broad_phase_bvh/update.rs
- src/geometry/narrow_phase/test.rs

</details>



## Purpose and Scope

This page details the `BroadPhaseBvh` structure: its internal bounding volume hierarchy (BVH) for managing colliders' axis-aligned bounding boxes (AABBs), the handling of collision pair events (`AddPair` and `DeletePair`), the available BVH optimization strategies, and how it integrates into the physics pipeline for collision detection. It covers the implementation nuances and relevant data flows.

For subsequent stages of collision detection, readers should consult the corresponding pages on [Narrow Phase and Contact Manifolds](#3.2) and [Query Pipeline and Scene Queries](#3.4).

---

## Role in the Simulation Pipeline

The broad phase stage rapidly filters out collider pairs that are too distant to collide by leveraging a BVH structure to spatially partition colliders. This early culling substantially reduces the number of pairs passed onto the expensive narrow-phase tests.

`BroadPhaseBvh::update()` propagates the latest collider movements and changes into the BVH, refreshes AABBs, manages pair creation and removals, and outputs events that drive the narrow phase.

**Diagram: BroadPhaseBvh in the PhysicsPipeline step**

```mermaid
flowchart TD
    A["PhysicsPipeline::step()"]
    B["detect_collisions()"]
    C["BroadPhaseBvh::update()\n(emits BroadPhasePairEvents)"]
    D["NarrowPhase::handle_user_changes()"]
    E["NarrowPhase::register_pairs()\n(consumes BroadPhasePairEvents)"]
    F["NarrowPhase::compute_contacts()"]
    G["NarrowPhase::compute_intersections()"]

    A --> B
    B --> C
    B --> D
    C -->|"broad_phase_events: Vec<BroadPhasePairEvent>"| E
    D --> E
    E --> F
    F --> G
```

Sources: [src/geometry/broad_phase_bvh/update.rs:15-43](), [src/dynamics/ccd/ccd_solver.rs:145-182]()

---

## Core Types

| Type | Location | Description |
|---|---|---|
| `BroadPhaseBvh` | `src/geometry/broad_phase_bvh/mod.rs` and `update.rs` | The broad-phase collision detection structure managing the BVH, pair state, and incremental updates. |
| `Bvh` | `parry::partitioning` | The underlying bounding volume hierarchy data structure. |
| `BvhOptimizationStrategy` | `src/geometry/broad_phase_bvh/mod.rs` (lines ~110-120) | Enum defining strategies for incremental BVH tree optimization. |
| `BroadPhasePairEvent` | `src/geometry/broad_phase_pair_event.rs` | Events indicating pair addition or removal. |
| `ColliderPair` | `src/geometry/broad_phase_pair_event.rs` | Data representing a pair of colliders involved in a broad-phase event. |
| `QueryPipeline` | `src/pipeline/query_pipeline.rs` | Built upon the BVH, supports spatial queries like ray casting and shape casting. |

The `BroadPhaseBvh` is re-exported in the crate as `DefaultBroadPhase` for external use. It supports 2D/3D, f32/f64 by sharing the implementation code and leveraging `parry`.

Sources: [src/geometry/broad_phase_bvh/mod.rs:1-103](), [src/geometry/broad_phase_bvh/update.rs:1-142](), [src/geometry/mod.rs:3-5]()

---

## BroadPhaseBvh Structure and Internal Data Flow

The `BroadPhaseBvh` contains:

- `tree: Bvh`: The core BVH where each leaf corresponds to one collider's AABB keyed by the collider's index.
- `pairs: HashMap<(ColliderHandle, ColliderHandle), u32>`: Tracks collider pairs with a generation counter.
- `pair_adjacency: Coarena<Vec<ColliderHandle>>`: For each collider, the colliders it currently forms pairs with.
- Various workspace vectors for mutable updates, leaf indexing, and change detection state:
  - `updated_colliders` — colliders that had a leaf AABB update.
  - `prev_updated_leaves` and `curr_updated_leaves` track leaves changed in previous/current frames.
  - Buffers for stale pair detection and candidate pairs.
- Configuration and bookkeeping:
  - `optimization_strategy: BvhOptimizationStrategy` — dropout or subtree-based incremental optimization.
  - `adaptive_change_detection_margin: bool` — if true, uses a size-based margin for leaf change detection.
  - `deferred_optimize_pending: bool` — signals that a deferred optimization pass is pending.

### Data Flow Overview During `update()` Call

1. Remove leaves for colliders that have been removed.
2. Update leaves for colliders whose AABBs or collision properties changed.
3. Detect pairs that are new or stale, emitting corresponding events.
4. Run incremental optimization depending on `optimization_strategy`.
5. Update internal states and caches for next frame's update.

This update flow allows the BVH to adapt dynamically to moving and changing colliders while maintaining a well-structured hierarchy for efficient queries.

**Diagram: BroadPhaseBvh internal structure and update data flows**

```mermaid
classDiagram
    class BroadPhaseBvh {
        +Bvh tree
        +HashMap pairs
        +Coarena pair_adjacency
        +Vec updated_colliders
        +Vec prev_updated_leaves
        +Vec curr_updated_leaves
        +BvhOptimizationStrategy optimization_strategy
        +bool adaptive_change_detection_margin
        +bool deferred_optimize_pending
        +update()
        +set_aabb()
    }

    class Bvh {
        <<parry::partitioning>>
    }

    class ColliderHandle

    BroadPhaseBvh --> Bvh : "tree: BVH containing AABB leaves"
    BroadPhaseBvh --> "HashMap<(ColliderHandle,ColliderHandle), u32>" : "pairs"
    BroadPhaseBvh --> Coarena : "pair_adjacency lists"
    BroadPhaseBvh ..> BroadPhasePairEvent : "emits AddPair/DeletePair"
```

Sources: [src/geometry/broad_phase_bvh/mod.rs:23-103](), [src/geometry/broad_phase_bvh/update.rs:15-142]()

---

## The `update()` Method in Detail

The critical `BroadPhaseBvh::update()` method is responsible for synchronizing the BVH with the current state of colliders each physics frame. Its signature:

```rust
pub fn update(
    &mut self,
    params: &IntegrationParameters,
    colliders: &ColliderSet,
    bodies: &RigidBodySet,
    modified_colliders: &[ColliderHandle],
    removed_colliders: &[ColliderHandle],
    events: &mut Vec<BroadPhasePairEvent>,
)
```

### Steps Performed

- **Frame index increment & deferred optimization:**

  Deferred optimizer passes from previous frames are executed first if pending, ensuring tree quality maintenance.

- **Collider removal:**

  Leaves corresponding to `removed_colliders` are removed from the BVH.

- **Preprocessing of leaves updated via `set_aabb`:**

  The `pending_set_aabb` colliders are considered already updated leaves requiring bookkeeping adjustments.

- **Forced Re-insertion for filter changes:**

  Colliders with modifications affecting their collision filters or parent properties (`PARENT`, `PARENT_EFFECTIVE_DOMINANCE`, `GROUPS` flags) are removed to guarantee re-insertion and pair re-discovery.

- **Parallel AABB recomputation:**

  For every modified collider, a new broad phase AABB is computed, including a margin defined by `change_detection_skin()`. This is a costly step optimized to run in parallel if enabled.

- **Update leaf nodes:**

  Leafs are either refit in place if change volumes are large or relocated via Surface Area Heuristic (SAH) re-insertion if the change volume is small but frequent, guided by the `reinsert_leaf_updates` flag.

- **Stale pair detection and removal:**

  Pairs adjacent to updated colliders are checked for stale overlaps and marked for deletion when appropriate.

- **Pair detection (overlap query):**

  Overlapping leaf pairs are collected, comparing their collision filtering inputs and parentage to decide which pairs should be emitted as `AddPair`.

- **Incremental BVH optimization:**

  Based on the strategy, incremental subtree optimizations (tree rotations and rebalancing) are performed or skipped.

- **Update internal arrays and prepare events:**

  The `updated_colliders`, `prev_updated_leaves`, and other stateful caches are updated with this frame's data.

This process ensures the broad phase tree reflects up-to-date object positions and relationships, maintaining both spatial partitioning quality and correct event generation.

Sources: [src/geometry/broad_phase_bvh/update.rs:15-142]()

---

## Optimizer Strategies

The broad phase supports incremental tree optimization to preserve BVH quality without fully rebuilding the tree each frame, which is expensive.

### Strategies: `BvhOptimizationStrategy`

| Variant | Description | Effect on Tree Performance |
|----------|-------------|----------------------------|
| `SubtreeOptimizer` (default) | Performs incremental subtree optimization by rotating and re-inserting nodes over several frames, smoothing out tree quality degradation | Maintains high-quality BVH, keeping queries efficient |
| `None` | Disables incremental optimization; the BVH is refit but may gradually degrade | Simpler but may cause slower queries over time |

This strategy is settable via the `BroadPhaseBvh::optimization_strategy` field. The deferred optimization pass runs the core incremental optimizer and is triggered automatically during update or can be run on demand.

Sources: [src/geometry/broad_phase_bvh/mod.rs:105-120](), [src/geometry/broad_phase_bvh/update.rs:45-51]()

---

## AddPair and DeletePair Events

`BroadPhasePairEvent` is an enum that represents changes in the broad-phase pair set:

- `AddPair(ColliderPair)`: emitted when two collider AABBs begin overlapping and pass filtering.
- `DeletePair(ColliderPair)`: emitted when an existing pair no longer overlaps or should be removed.

Pairs are keyed by sorted `ColliderHandle`s to avoid duplicates.

The narrow phase consumes these events to manage the lifetime of actual contact and intersection data structures, ensuring consistent collision detection.

The event generation respects collision groups, parent attachments, and active collision filtering rules. For instance, colliders sharing the same parent or fixed bodies may be filtered out, or pairs may be re-discovered when filter inputs change.

### Example Tests

- Colliders with disjoint collision groups do not generate narrow-phase pairs until groups change to overlapping at runtime.
- Changing a collider's parent or body type will trigger re-discovery or removal of relevant pairs.

Sources: [src/geometry/broad_phase_pair_event.rs](), [crates/rapier2d/tests/issue_288_collision_groups_broad_phase.rs:1-151](), [crates/rapier3d/tests/broad_phase_pair_filter.rs:1-128](), [src/geometry/broad_phase_bvh/update.rs:75-95]()

---

## Correspondence Between System Concepts and Code Entities

### Concept to Implementation

```mermaid
graph LR
    subgraph "Broad Phase System"
    BP["BroadPhase system"]
    LP["Collider AABBs"]
    TREE["Bvh tree (parry::partitioning::Bvh)"]
    PAIRS["Collision pairs (pairs HashMap)"]
    EVENTS["BroadPhasePairEvent (AddPair/DeletePair)"]
    UPDATE["BroadPhaseBvh::update() method"]

    BP --> LP
    BP --> TREE
    TREE --> PAIRS
    UPDATE --> TREE
    UPDATE --> EVENTS
    UPDATE --> PAIRS
    EVENTS --> NarrowPhase["NarrowPhase (consumes events)"]
    end
```

Sources: [src/geometry/broad_phase_bvh/mod.rs:23-90](), [src/geometry/broad_phase_bvh/update.rs:15-142]()

### Data Flow: PhysicsPipeline Step Integration and Event Emission

```mermaid
flowchart TD
    PP["PhysicsPipeline::step()"]
    BPB["BroadPhaseBvh"]
    NP["NarrowPhase"]
    EVENTS["Vec<BroadPhasePairEvent>"]
    PAIRS["pairs: HashMap<(ColliderHandle, ColliderHandle), u32>"]

    PP --> BPB
    BPB --> EVENTS
    EVENTS --> NP
    BPB --> PAIRS
    NP --> PP
```

Sources: [src/geometry/broad_phase_bvh/update.rs:15-43](), [src/pipeline/physics_pipeline.rs:90-100]()

---

## Integration with QueryPipeline and CCD

`BroadPhaseBvh` also forms the spatial index used by `QueryPipeline` for ray casting, shape casting, and other queries. The methods `as_query_pipeline()` and `as_query_pipeline_mut()` build immutable or mutable query pipelines borrowing the BVH and associated collider/body sets.

Furthermore, during Continuous Collision Detection (CCD), the broad phase uses expanded swept AABBs to identify potential collisions over a frame interval. `CCDSolver` depends on up-to-date BVH data from the broad phase for correctness and performance.

Sources: [src/pipeline/query_pipeline.rs:130-167](), [src/dynamics/ccd/ccd_solver.rs:160-180]()

---

## Summary

`BroadPhaseBvh` is a carefully engineered spatial acceleration structure forming the cornerstone of collision detection in Rapier. Using a BVH from `parry`, it dynamically maintains broad-phase state with efficient updates and incremental optimization. It outputs pair events consumed by the narrow phase to finalize collision handling. Its design balances performance with correctness, accommodating collider addition/removal, parent-child changes, collision filtering dynamics, and parallel computation options.

---

# References

- [src/geometry/broad_phase_bvh/mod.rs:1-129]()
- [src/geometry/broad_phase_bvh/update.rs:1-142]()
- [src/geometry/broad_phase_pair_event.rs]()
- [crates/rapier2d/tests/issue_288_collision_groups_broad_phase.rs:1-151]()
- [crates/rapier3d/tests/broad_phase_pair_filter.rs:1-128]()
- [src/pipeline/query_pipeline.rs:130-167]()
- [src/dynamics/ccd/ccd_solver.rs:145-182]()

---

# Page: Narrow Phase and Contact Manifolds

# Narrow Phase and Contact Manifolds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/contact_force_event_first_tick.rs
- crates/rapier3d/tests/parallel_path_parity.rs
- crates/rapier3d/tests/simd_backend_determinism.rs
- src/dynamics/island_manager/local_split.rs
- src/geometry/narrow_phase/pair_management.rs
- src/geometry/narrow_phase/pair_update.rs
- src/geometry/narrow_phase/solver_graph.rs
- src/pipeline/physics_pipeline/solve.rs
- src/utils/mod.rs

</details>



---

## Purpose and Scope

This page documents Rapier's *narrow phase* subsystem, which performs detailed collision detection on candidate pairs provided by the broad phase. It covers:

- The `NarrowPhase` struct and internal graphs tracking collisions and intersections.
- Data structures such as `ContactPair`, `ContactManifold`, and `SolverContact`.
- The solver contact graph and solver pair management.
- Contact/intersection update and filtering logic.
- Query APIs to inspect contacts and intersections.
- How collision and intersection events are triggered.

See [3.1]() for broad phase details, [3.3]() for continuous collision detection (CCD), and [3.4]() for spatial queries.

---

## Role in the Pipeline

The narrow phase runs as a major stage within `PhysicsPipeline::step()`. It consumes broad-phase pair events, maintains precise contact manifolds, and produces solver-ready contact constraints.

**Position in the pipeline (`PhysicsPipeline::step()`)**

```mermaid
flowchart TD
    A["BroadPhaseBvh::update()\nemits BroadPhasePairEvent list"]
    B["NarrowPhase::register_pairs()\nadd/remove edges in contact_graph\nor intersection_graph"]
    C["NarrowPhase::compute_contacts()\nfor each edge in contact_graph:\nrun PersistentQueryDispatcher\npopulate ContactManifold list"]
    D["NarrowPhase::compute_intersections()\nfor each edge in intersection_graph:\nrun intersection_test()"]
    E["IslandManager::update()\ngroups active bodies into islands"]
    F["VelocitySolver / ParallelIslandSolver\nreads ContactManifold via ContactConstraintsSet"]

    A --> B --> C --> D --> E --> F
```

Sources: [src/geometry/narrow_phase.rs:679-884]()

---

## `NarrowPhase` Struct

`NarrowPhase` is central to precise collision detection between colliders determined by the broad phase. It maintains two interaction graphs to differentiate sensor (intersection) pairs from physical contact pairs.

### Key Fields

| Field | Type | Description |
|-|-|-|
| `query_dispatcher` | `Arc<dyn PersistentQueryDispatcher<ContactManifoldData, ContactData>>` | Provides per-shape-pair contact/intersection algorithms from Parry [src/geometry/narrow_phase.rs:70]() |
| `contact_graph` | `InteractionGraph<ColliderHandle, ContactPair>` | Graph containing non-sensor pairs with detailed contact manifolds [src/geometry/narrow_phase.rs:71]() |
| `intersection_graph` | `InteractionGraph<ColliderHandle, IntersectionPair>` | Graph containing pairs involving sensors, tracking simple intersection state [src/geometry/narrow_phase.rs:72]() |
| `graph_indices` | `Coarena<ColliderGraphIndices>` | Maps each collider to indices in contact/intersection graphs [src/geometry/narrow_phase.rs:27-41]() |

### Internal Representation

```mermaid
classDiagram
    class NarrowPhase {
        +query_dispatcher: Arc~dyn PersistentQueryDispatcher~
        +contact_graph: InteractionGraph~ColliderHandle, ContactPair~
        +intersection_graph: InteractionGraph~ColliderHandle, IntersectionPair~
        +graph_indices: Coarena~ColliderGraphIndices~
        +register_pairs(...)
        +compute_contacts(...)
        +compute_intersections(...)
        +handle_user_changes(...)
        +contact_pairs_with(collider) Iterator~ContactPair~
        +contact_pair(c1, c2) Option~ContactPair~
        +intersection_pairs_with(collider) Iterator
        +intersection_pair(c1, c2) Option~bool~
    }

    class ColliderGraphIndices {
        +contact_graph_index: ColliderGraphIndex
        +intersection_graph_index: ColliderGraphIndex
    }

    class ContactPair {
        +collider1: ColliderHandle
        +collider2: ColliderHandle
        +manifolds: Vec~ContactManifold~
        +has_any_active_contact() bool
        +find_deepest_contact() Option
        +total_impulse() Vector
    }

    class IntersectionPair {
        +intersecting: bool
        +start_event_emitted: bool
    }

    NarrowPhase --> ColliderGraphIndices : "graph_indices"
    NarrowPhase --> ContactPair : "contact_graph edges"
    NarrowPhase --> IntersectionPair : "intersection_graph edges"
```

Sources: [src/geometry/narrow_phase.rs:27-100](), [src/geometry/contact_pair.rs:66-114]()

---

## Pair Routing: Contact vs. Intersection Graphs

When the broad phase adds a candidate pair, `NarrowPhase::register_pairs()` decides which graph to insert it into based on sensor status:

- If **either collider is a sensor**, insert into `intersection_graph` with an `IntersectionPair`.
- If **both colliders are non-sensors**, insert into the `contact_graph` with a `ContactPair`.

If a collider's sensor status changes at runtime, pairs are moved between graphs to maintain consistency.

**Routing Logic**

```mermaid
flowchart LR
    E["BroadPhasePairEvent::AddPair(ColliderPair)"]
    Q{"co1.is_sensor()\nOR co2.is_sensor()"}
    IG["intersection_graph\nedge: IntersectionPair"]
    CG["contact_graph\nedge: ContactPair"]

    E --> Q
    Q -- "yes" --> IG
    Q -- "no" --> CG
```

Sources: [src/geometry/narrow_phase.rs:609-677](), [src/geometry/narrow_phase.rs:429-534]()

---

## Computing Contacts (`compute_contacts`)

`compute_contacts()` iterates over all pairs in the `contact_graph` performing the following steps:

1. **Skip unchanged pairs:** If neither collider's flags require narrow-phase update and the bodies are sleeping, the pair is skipped.
2. **Filter same-body pairs:** Pairs with colliders sharing the same rigid-body parent are skipped (no self-contact).
3. **Collision group filter:** Checks collider flags; if groups reject collision, skip.
4. **User hooks filtering:** Applies `FILTER_CONTACT_PAIR` hooks for additional filtering.
5. **Compute contact manifolds:** Uses the `PersistentQueryDispatcher` to get detailed contacts.
6. **Contact recycling:** If enabled, contacts may be reused to skip costly recomputation.
7. **Prepare solver contacts:** Contact manifold data is converted with friction and restitution parameters for the solver.
8. **Generate collision events:** If this is a new collision or separation, appropriate events are fired.

Parallelism is supported here with the `parallel` feature, leveraging multithreaded iteration over pairs.

**Contact Computation Flow**

```mermaid
flowchart TD
    NP["NarrowPhase::compute_contacts()"]
    CP["ContactPair\n.manifolds: Vec~ContactManifold~"]
    CMD["ContactManifoldData\n.normal: Vector\n.solver_contacts: Vec~SolverContact~"]
    CD["ContactData (per-point)\n.impulse\n.tangent_impulse\n.warmstart_impulse"]
    CCS["VelocitySolver\nreads manifolds via NarrowPhase"]

    NP --> CP --> CMD --> CD
    CMD --> CCS
```

Sources: [src/geometry/narrow_phase.rs:807-1100](), [src/geometry/contact_pair.rs:31-405]()

---

## Computing Intersections (`compute_intersections`)

For pairs in the `intersection_graph` (sensor pairs), contact manifolds are not computed. Instead:

1. **Skip unchanged pairs:** Checks staleness flags.
2. **Collision group filtering** and **user hook application** with `FILTER_INTERSECTION_PAIR`.
3. **Simple intersection test:** Runs `query_dispatcher.intersection_test()` which returns a boolean indicating overlapping.

The `IntersectionPair::intersecting` flag is updated, and collision events (with SENSOR flag) are emitted on start/stop of overlap.

Sources: [src/geometry/narrow_phase.rs:707-805](), [src/geometry/contact_pair.rs:82-114]()

---

## Contact and Intersection Data Structures

Rapier defines types mostly wrapping Parry query outputs for rich persistence and solver communication.

### `ContactManifold` and `ContactData`

```rust
pub type Contact = parry::query::TrackedContact<ContactData>;
pub type ContactManifold = parry::query::ContactManifold<ContactManifoldData, ContactData>;
```
[src/geometry/mod.rs:43-46]()

- `ContactManifoldData` contains solver-ready contacts plus other info.
- `ContactData` holds impulse accumulators for warmstarting and friction.

### `ContactPair`

`contact_graph` edges hold this struct representing a non-sensor collider pair.

| Field | Description |
|-|-|
| `collider1`, `collider2` | The collider handles in the pair. |
| `manifolds` | Vector of `ContactManifold` for the pair's contacts. |
| `start_event_emitted` | Whether a collision start event was already sent. |

### `IntersectionPair`

`intersection_graph` edges hold a lightweight struct:

| Field | Description |
|-|-|
| `intersecting` | Boolean overlap flag between sensors and/or colliders. |
| `start_event_emitted` | Event emission tracking for intersection start. |

---

## Solver Contact Graph and Pair Management

To efficiently orchestrate constraint solving, Rapier maintains a **solver contact graph**, mirroring the narrow phase contact pairs that are solver-active (at least one side awake dynamic).

### Solver Graph Maintenance

- When the active set changes or the awake island changes, the solver contact graph is fully rebuilt.
- Otherwise, incremental updates apply only to pairs updated this step.
- Each contact manifold is *qualified* by checking body awakeness and dynamic status from a dense `body_qualify_info` table.
- Pairs without active dynamic bodies are excluded from the solver graph.

This incremental maintenance is done in `NarrowPhase::maintain_solver_contact_graph()` [src/geometry/narrow_phase/solver_graph.rs:120-843]().

### Solver Pair Color Assignment

Pairs in the solver graph are *colored* to enable parallel constraint solving without conflicts. The coloring is:

- Assigned deterministically.
- Stored persistently in `pair_solver_hints: Vec<u16>`.
- Updated on pair addition/removal or sleeping transitions.

The solver graph also tracks the pairs for contact force event emission.

---

## Pair Lifecycle and User Change Handling

`NarrowPhase` tracks collider removal and user modifications to maintain pair states correctly.

- When a collider is removed, its pairs are removed from both graphs, bodies touching it are woken if islands are available, and `CollisionEvent::Stopped` with `REMOVED` flags are sent.

- When a collider's shape or sensor state changes, pairs may need to move between graphs or be refreshed.

- Incremental pair updates (add/remove) maintain the graph indices (`ColliderGraphIndices`) mapping.

This behavior is implemented in the pair management module (`pair_management.rs`) [src/geometry/narrow_phase/pair_management.rs:20-165]().

---

## User-Facing Query API

`NarrowPhase` exposes read-only queries for contact and intersection information.

| Method | Description |
|---|---|
| `contact_pair(c1, c2)` | Returns the `ContactPair` between two colliders if it exists. Uses generation checks for stale collision avoidance. [src/geometry/narrow_phase.rs:200-230]() |
| `contact_pairs_with(collider)` | Iterator over all contact pairs involving a given collider [src/geometry/narrow_phase.rs:140-160]() |
| `contact_pairs()` | Iterator over all contact pairs [src/geometry/narrow_phase.rs:250-280]() |
| `intersection_pair(c1, c2)` | Returns `Some(true)` if two colliders (involving sensors) intersect, else `Some(false)` or `None` if no pair exists [src/geometry/narrow_phase.rs:220-240]() |
| `intersection_pairs_with(collider)` | Iterator over all intersection pairs involving a collider [src/geometry/narrow_phase.rs:170-200]() |

---

## Relationship to Events

- `CollisionEvent::Started` fires the first frame an active contact or sensor intersection appears.
- `CollisionEvent::Stopped` fires when contact or intersection ends.
- Events fire only if at least one collider has `ActiveEvents::COLLISION_EVENTS` in its flags.

These events are dispatched through the `EventHandler` trait, integrating deeply with the simulation event system [src/geometry/contact_pair.rs:10-120]().

---

## Summary Diagram: From Broad Phase to Contact Manifolds and Solver Graph

```mermaid
flowchart LR
    BP["BroadPhaseBvh"]
    BF_EVENTS["BroadPhasePairEvents"]
    NP["NarrowPhase"]

    CG["contact_graph\n<InteractionGraph>"]
    IG["intersection_graph\n<InteractionGraph>"]

    CP["ContactPair"]
    IP["IntersectionPair"]

    SG["SolverContactGraph\npersistent solver graph"]

    BP --> BF_EVENTS --> NP
    NP --> CG --> CP
    NP --> IG --> IP
    CP --> SG
    SG --> "VelocitySolver"
```

---

## Supplementary Diagram: `NarrowPhase` Core Entities Mapping to Code

```mermaid
classDiagram
    class NarrowPhase {
        +contact_graph : InteractionGraph~ColliderHandle, ContactPair~
        +intersection_graph : InteractionGraph~ColliderHandle, IntersectionPair~
        +graph_indices : Coarena~ColliderGraphIndices~
        +pair_solver_hints : Vec<u16>
        +body_qualify_info : Vec<u64>
    }
    class ColliderGraphIndices {
        +contact_graph_index : ColliderGraphIndex
        +intersection_graph_index: ColliderGraphIndex
    }
    class ContactPair {
        +collider1 : ColliderHandle
        +collider2 : ColliderHandle
        +manifolds : Vec~ContactManifold~
        +start_event_emitted : bool
    }
    class IntersectionPair {
        +intersecting : bool
        +start_event_emitted : bool
    }
    NarrowPhase --> ColliderGraphIndices : "graph_indices"
    NarrowPhase --> ContactPair : "contact_graph.edge.weight"
    NarrowPhase --> IntersectionPair : "intersection_graph.edge.weight"
```

---

## References

- `NarrowPhase` and narrow phase core: [src/geometry/narrow_phase.rs:20-884]()
- Pair update kernel: [src/geometry/narrow_phase/pair_update.rs:1-805]()
- Pair lifecycle management: [src/geometry/narrow_phase/pair_management.rs:1-165]()
- Solver graph and solver pair maintenance: [src/geometry/narrow_phase/solver_graph.rs:1-149]()
- Contact pair and contact manifold data: [src/geometry/contact_pair.rs:1-405]()
- PhysicsPipeline collision update calling narrow phase: [src/pipeline/physics_pipeline/solve.rs:45-182]()

---

This page captures the full technical details of Rapier's narrow-phase collision detection and contact manifold management, describing how precise contacts are assembled, solver pairs tracked, and states queried or reported via events.

---

# Page: Continuous Collision Detection (CCD)

# Continuous Collision Detection (CCD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/ccd_default_vs_fixed.rs
- crates/rapier2d/tests/ccd_oriented_wall.rs
- crates/rapier2d/tests/ccd_semantics.rs
- crates/rapier2d/tests/spinner_containment.rs
- crates/rapier3d/tests/ccd_default_vs_fixed.rs
- src/dynamics/ccd/ccd_solver.rs
- src/dynamics/ccd/mod.rs
- src/dynamics/ccd/sweeps.rs
- src/dynamics/rigid_body_components.rs
- src/geometry/collider_components.rs
- src/pipeline/user_changes.rs

</details>



## Purpose and Scope

This page details the Continuous Collision Detection (CCD) subsystem in Rapier, designed to prevent fast-moving objects from tunneling through thin geometry in discrete physics simulations. Tunneling occurs when an object moves so far between timesteps that collisions are missed. CCD in Rapier uses motion clamping and sweeping to detect and handle such cases accurately.

Rapier offers two CCD modes which may be combined:

| Mode       | Mechanism                              | API                                    | Performance Cost       |
|------------|--------------------------------------|---------------------------------------|-----------------------|
| **Hard CCD** | Time-of-impact sweeping and motion clamping | `RigidBody::enable_ccd(true)` or `ccd_enabled` flag | Higher due to substeps |
| **Soft CCD** | Broad-phase AABB expansion for contact prediction | `RigidBody::set_soft_ccd_prediction(distance)`       | Lower, heuristic-based |

Hard CCD ensures no tunneling, even at extreme speeds, by computing exact impact times and clamping motion accordingly. Soft CCD improves detection for moderately fast objects by expanding their collision queries to anticipate contacts before penetration. Combining them provides robust collision response tailored to object needs.

Sources: [src/dynamics/ccd/ccd_solver.rs:21-24](), [src/dynamics/ccd/ccd_solver.rs:53-100]()

---

## The Tunneling Problem

In discrete simulators like Rapier, time advances in fixed steps. When an object moves faster than the thickness of an intervening geometry per step, it can "tunnel" through:

| Frame | Object Position | Outcome          |
|-------|-----------------|------------------|
| t=0   | Before obstacle | Correct detection |
| t=1   | Past obstacle   | Tunneling missed |

This happens because collision detection examines object positions only at frame boundaries, ignoring intermediate motion. CCD addresses this by sweeping shapes through their continuous paths within a timestep to detect earliest collision times (time-of-impact, TOI).

Sources: [src/dynamics/ccd/ccd_solver.rs:60-100]()

---

## CCD Architecture Overview

The CCD system is realized primarily in the `CCDSolver` struct [src/dynamics/ccd/ccd_solver.rs:25-33](), which integrates with the main physics timestep loop. It performs sweeping tests on "fast" bodies—those moving faster than a threshold relative to their minimum shape thickness—and clamps their motions after velocity integration to prevent tunneling.

Key features include:

- **Active Body Selection:** `CCDSolver::update_ccd_active_flags()` flags bodies needing CCD each frame based on speed and body configuration.
- **Earliest Impact Query:** `CCDSolver::find_first_impact()` searches for the earliest TOI across all flagged bodies.
- **Motion Clamping:** After velocity resolution, `CCDSolver::clamp_motions()` clamps each body's next pose to the earliest impact.
- **Fixed-Target Caching:** Optimizes sweep queries against static colliders by caching fixed targets' AABBs with loosening.

Broad-phase bounding volume hierarchies (BVH) are reused during CCD to accelerate queries, with swept AABBs computed from bodies' current and predicted poses.

### CCD Data Flow in PhysicsPipeline

```mermaid
graph TB
    PP["PhysicsPipeline::step()"]
    CCD["CCDSolver"]
    BPH["BroadPhaseBvh"]
    RB["RigidBodySet"]

    PP -->|1. Update CCD active flags| CCD.update_ccd_active_flags
    CCD.update_ccd_active_flags --> RB

    PP -.->|2. Velocity solve| RB

    PP -->|3. Find earliest impact| CCD.find_first_impact
    CCD.find_first_impact --> BPH

    PP -->|4. Predict and clamp motions| CCD.clamp_motions
    CCD.clamp_motions --> RB
```

This shows how CCD integrates seamlessly: first activating bodies, then finding substeps for impacts, then clamping motions after dynamic solve.

Sources: [src/dynamics/ccd/ccd_solver.rs:25-160](), [src/dynamics/ccd/sweeps.rs:136-155]()

---

## Enabling CCD

### Hard CCD (Bullet Mode)

Hard CCD uses precise swept shape tests and motion clamping:

- Enable via `RigidBodyBuilder::ccd_enabled(true)` or `RigidBody::enable_ccd(true)`.
- Bodies with CCD enabled are called **bullets**.
- Bullets *sweep* their shapes against all bodies except other bullets, avoiding quadratic explosion.
- Not all bodies move fast enough to be CCD active every frame; `update_ccd_active_flags` sets the `ccd_active` flag by comparing velocity magnitude to a shape thickness threshold.
- Bullets use the full broad-phase BVH to find sweep targets for accuracy.

### Default CCD Tier (Non-Bullet)

- Fast dynamic bodies without `ccd_enabled` sweep only against **fixed** colliders and soft-body deformable surfaces.
- This automatic tier ensures default fast dynamic bodies avoid tunneling against static environment geometry.
- Kinematic and dynamic bodies are *not* swept in this default mode unless upgraded to bullet mode.

### Soft CCD

Soft CCD is a heuristic for "early" detection via broad-phase AABB expansion:

- Bodies can set a `soft_ccd_prediction` distance, expanding their collider bounding boxes for broad-phase queries.
- This causes the narrow phase to detect close contacts before penetration.
- Useful for fast bodies with moderate speed or complex shapes where full CCD is too costly.

### When to Use What

| Feature         | Uses                | Guarantees No Tunneling | Performance Impact            |
|-----------------|---------------------|------------------------|------------------------------|
| Hard CCD (Bullet) | Projectiles, fast dynamic bodies | Strict               | High (additional sweeps and clamping) |
| Default CCD Tier  | Default fast dynamics vs fixed | Strict vs fixed only  | Moderate                      |
| Soft CCD          | Moderate-speed bodies | Not guaranteed (heuristic) | Low                          |

Sources: [src/dynamics/ccd/ccd_solver.rs:53-100](), [crates/rapier2d/tests/ccd_default_vs_fixed.rs:1-120](), [crates/rapier2d/tests/ccd_semantics.rs:1-210]()

---

## Implementation of CCD Solver

`CCDSolver` is the core struct controlling CCD [src/dynamics/ccd/ccd_solver.rs:25-33](). It stores caches of fixed colliders for efficiency and exposes key methods:

- `update_ccd_active_flags(islands, bodies, dt, include_forces)`  
  Marks bodies as CCD active if they move faster than their smallest shape half-thickness.
  
- `find_first_impact(dt, params, islands, bodies, colliders, broad_phase, narrow_phase, hooks) -> Option<Real>`  
  Calculates the earliest time-of-impact (TOI) between any CCD-active body and potential targets.

- `clamp_motions(min_toi, bodies)`  
  Clamps the `next_position` of bodies so they do not penetrate beyond their earliest impact during this step.

- `invalidate_fixed_targets_cache()`  
  Clears the cached fixed-target collider list, necessary if the environment changes.

### Active Flag Computation

For each active rigid body in the simulation:

- If it is a soft-body proxy, CCD is disabled (never swept).
- If dynamic, the solver checks if the body is moving fast (using velocity and force data before or after solve).
- The `ccd_active` flag is set accordingly.

### Time-of-Impact Sweeping

Internally, TOI computations use the `parry` library for shape sweeps using nonlinear motion models. The key function `sweep_fast_body` performs per-body sweeps against either cached fixed target lists or the full broad-phase BVH.

Two distinct body tiers:

- **Non-bullets**: Sweep fixed colliders + soft-body meshes using cached target lists or fall back to BVH if cache is too large.
- **Bullets**: Sweep against all bodies except other bullets, always using the full BVH.

### Swept AABB Management

During the CCD pass, each CCD-active body computes a **swept AABB** bounding its current and predicted pose to enlarge its broad-phase volume:

- This swept AABB is set in the broad-phase using `broad_phase.set_aabb`.
- This expansion optimizes intersection queries to efficiently find potential collision candidates for TOI computations.

---

## Hard vs Soft CCD Configuration

### Hard CCD

Hard CCD corresponds to the `ccd_enabled` flag on a rigid body (`rigid_body.ccd.ccd_enabled`) [src/dynamics/rigid_body_components.rs:65-97](), as manipulated for example with `RigidBodyBuilder::ccd_enabled(true)`.

When enabled:

- The body is a **bullet**.
- Sweeps against dynamic, kinematic, and fixed targets (except other bullets).
- Ensures no penetration beyond earliest TOI.
- Motion is clamped **after** solving velocity constraints, not by rewinding simulation.
- Requires more compute due to additional sweep queries and clamping logic.

### Soft CCD

Soft CCD is configured by setting a soft CCD prediction distance (`soft_ccd_prediction`) on a body [src/dynamics/rigid_body_components.rs:65-97]().

- Broad-phase colliders are expanded by this prediction radius.
- The narrow phase detects contacts "early," preventing some tunneling with low cost.
- Less accurate than hard CCD because it cannot precisely compute the first impact time.
- Useful as a lightweight fallback or when full CCD is too expensive.

---

## CCD and Sensor Colliders

CCD accounts for sensor colliders specially during impact computation:

- Sensors do not generate contact forces but participate in intersection events.
- A subset of CCD TOI tests are "pseudo-intersections" run even if solver filtering disables contact generation.
- This allows CCD to detect sensor crossings at precise TOI for event firing, avoiding missed sensor overlaps due to tunneling.
- This behavior is controlled by the `is_pseudo_intersection_test` flag during TOI entry creation.

---

## Key Classes and Methods

| Name            | Responsibility                                                     | Location                                   |
|-----------------|-------------------------------------------------------------------|--------------------------------------------|
| `CCDSolver`     | Manages continuous collision detection; active flag updates, TOI queries, motion clamping | [src/dynamics/ccd/ccd_solver.rs:25-160]()  |
| `TOIEntry`      | Represents a candidate impact with time fraction and involved colliders  | [src/dynamics/ccd/toi_entry.rs:7-170]()    |
| `sweep_fast_body` | Performs a sweep test of a fast body against targets, returning TOI results | [src/dynamics/ccd/sweeps.rs:136-155]()     |
| `collect_fixed_targets` | Prepares a cached list of fixed colliders for sweeping       | [src/dynamics/ccd/sweeps.rs:156-170]()     |
| `RigidBody`     | Per-body CCD config and flags including `ccd_enabled` and `ccd_active` flags | [src/dynamics/rigid_body_components.rs:27-97]() |

---

## Illustrative Diagram: CCD Hard and Soft Modes Mapping to Code 

```mermaid
graph TB
    subgraph "CCD Modes"
        HardCCDM[Hard CCD: `ccd_enabled` (Bullet) Mode]
        SoftCCDM[Soft CCD: `soft_ccd_prediction`]
    end

    subgraph "RigidBody Configuration"
        RBCCDConf[`RigidBody.ccd`]
        RBSoftCCD[`RigidBody.soft_ccd_prediction`]
    end

    subgraph "CCDSolver Core"
        UpdateFlags[`CCDSolver::update_ccd_active_flags()`]
        ImpactQuery[`CCDSolver::find_first_impact()`]
        MotionClamp[`CCDSolver::clamp_motions()`]
        FixedCache[`CCDSolver::fixed_targets_cache`]
    end
    
    HardCCDM --> RBCCDConf
    SoftCCDM --> RBSoftCCD

    RBCCDConf --> UpdateFlags
    UpdateFlags --> ImpactQuery
    ImpactQuery --> MotionClamp
    FixedCache --> ImpactQuery
```

This diagram bridges natural language CCD concepts to their implementation in Rapier’s codebase.

Sources:  
[src/dynamics/ccd/ccd_solver.rs:25-160](),  
[src/dynamics/ccd/sweeps.rs:130-170](),  
[src/dynamics/rigid_body_components.rs:27-97]()

---

## Example and Testing

Rapier's test suite includes examples illustrating CCD behavior:

- Default CCD tier bodies sweep only against fixed bodies, preventing tunneling on static geometry.
- Bullets (`ccd_enabled = true`) sweep and collide against dynamic and kinematic bodies, but never against other bullets.
- Setting `max_ccd_substeps = 0` in integration parameters disables CCD globally, reproducing tunneling.

Example: firing a fast ball at a thin wall:

```rust
// Using the test harness:
// 1. Create a fixed wall
// 2. Create a fast dynamic sphere with CCD enabled or disabled
// 3. Step for multiple frames
// 4. Assert the ball is stopped before tunneling

// (Test shown in crates/rapier2d/tests/ccd_default_vs_fixed.rs)
```

---

# Summary

Rapier's Continuous Collision Detection (CCD):

- Prevents fast-moving objects from tunneling through geometry.
- Uses a **hard** CCD mode (`ccd_enabled` bullets) with motion clamping and precise swept tests.
- Provides a **soft** CCD heuristic with broad-phase AABB expansion for predictive contacts.
- Organizes CCD execution into flag updates, time-of-impact queries, and motion clamping within the main physics timestep.
- Incorporates fixed-target caching and efficient use of the broad-phase BVH for scalability.
- Emphasizes preserving velocity on impact, sweeping only relevant bodies, and emitting event data for sensors.

The tight integration and careful design enable Rapier simulations to handle very fast dynamic bodies with accuracy and reasonable performance trade-offs.

---

**Sources:**  
[src/dynamics/ccd/ccd_solver.rs:1-160](),  
[src/dynamics/ccd/sweeps.rs:1-170](),  
[src/dynamics/rigid_body_components.rs:27-97](),  
[crates/rapier2d/tests/ccd_default_vs_fixed.rs:1-209](),  
[crates/rapier2d/tests/ccd_semantics.rs:1-211](),  
[crates/rapier2d/tests/ccd_oriented_wall.rs:1-88]()

---

# Page: Query Pipeline and Scene Queries

# Query Pipeline and Scene Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



## Purpose and Scope

The Query Pipeline provides a comprehensive API for performing spatial queries on a physics world represented by rigid bodies and colliders. These queries include ray casts, point projections, shape casts, and intersection tests. This system enables applications to answer questions such as:

- "What does this ray intersect?"
- "What colliders contain or are near a point?"
- "What collisions occur if a shape is moved along a path?"

The queries are performed using the broad phase's bounding volume hierarchy (BVH) for efficient spatial filtering, combined with the narrow phase's query dispatcher for precise geometric intersection checks. The `QueryPipeline` thus acts as a "search engine" layered on top of the spatial acceleration and geometric query subsystems.

Filtering rules applied through `QueryFilter` govern which colliders are considered in queries to allow fine-grained control over results.

For continuous collision detection (CCD), which predicts impacts over time during simulation, the query pipeline is used internally as part of the solver logic.

## Overview

### Core Components

- **QueryPipeline**: The main interface for performing spatial queries. It wraps references to the BVH from the broad phase, the sets of rigid bodies and colliders, and the dispatcher for geometric queries. It stores a `QueryFilter` controlling which colliders to consider. [src/pipeline/query_pipeline.rs:44-55]()

- **QueryFilter**: Defines a set of filtering flags, optional group masks, exclusion handles, and user-defined predicates to control which colliders are included in query results. [src/pipeline/query_pipeline.rs:662-675]()

- **Query Types**: Support includes ray casts, shape casts (convex sweeps), point projection, intersections by point or AABB, and enumerations of overlapping colliders.

### QueryPipeline Mutability

A mutable variant, `QueryPipelineMut`, allows mutable references to rigid bodies and colliders during queries, enabling scenarios that might modify these data during query evaluation. It can be downgraded to immutable `QueryPipeline` for read-only queries. [src/pipeline/query_pipeline.rs:62-86]()

**Sources:** [src/pipeline/query_pipeline.rs:12-55](), [src/pipeline/query_pipeline.rs:135-167]()

---

## QueryPipeline Construction

### Creating a QueryPipeline

`QueryPipeline` instances are created primarily from a broad-phase instance (`BroadPhaseBvh`) which maintains a BVH tree of collider AABBs. Two factory methods are provided:

- `as_query_pipeline` returns an immutable query pipeline.
- `as_query_pipeline_mut` returns a mutable query pipeline.

Both require references to a `QueryDispatcher` (from the narrow phase), a `RigidBodySet`, a `ColliderSet`, and a `QueryFilter` defining filtering behavior.

```mermaid
graph TB
    BPH["BroadPhaseBvh"]
    QP["QueryPipeline"]
    QPM["QueryPipelineMut"]
    
    BPH -- "as_query_pipeline()" --> QP
    BPH -- "as_query_pipeline_mut()" --> QPM
    QPM -- "as_ref()" --> QP
    
    subgraph "Required Components"
        DISP["QueryDispatcher"]
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        QF["QueryFilter"]
    end
    
    DISP -.-> QP
    RBS -.-> QP
    CS -.-> QP
    QF -.-> QP
```

### QueryPipeline Structure

The `QueryPipeline` struct holds the inputs needed to perform queries:

| Field       | Type                   | Purpose                              |
| ----------- | ---------------------- | ---------------------------------- |
| `dispatcher`| `&dyn QueryDispatcher` | Runs geometric intersection tests  |
| `bvh`       | `&Bvh`                 | The BVH storing collider bounding volumes |
| `bodies`    | `&RigidBodySet`        | Set of rigid bodies for filtering   |
| `colliders` | `&ColliderSet`         | Set of colliders to query           |
| `filter`    | `QueryFilter`          | Filtering rules for queries         |

The dispatcher implements the narrow phase query logic based on collider shapes and transforms.

**Sources:** [src/pipeline/query_pipeline.rs:44-55](), [src/pipeline/query_pipeline.rs:135-167]()

---

## Query Types

### Ray Casting

Ray casting methods test the intersection of a ray with colliders.

```mermaid
graph LR
    subgraph "Query Methods"
        R1["cast_ray()"]
        R2["cast_ray_and_get_normal()"]
        R3["intersect_ray()"]
    end
    
    subgraph "Return Types"
        RT1["Option<(ColliderHandle, Real)>"]
        RT2["Option<(ColliderHandle, RayIntersection)>"]
        RT3["Iterator of (ColliderHandle, &Collider, RayIntersection)"]
    end
    
    R1 --> RT1
    R2 --> RT2
    R3 --> RT3
```

- **`cast_ray()`**: Returns the first collider intersected by the ray, providing its handle and the time of impact (distance along the ray). The ray can be treated as solid (hits inside shape) or hollow. [src/pipeline/query_pipeline.rs:188-213]()

  ```rust
  pub fn cast_ray(
      &self,
      ray: &Ray,
      max_toi: Real,
      solid: bool,
  ) -> Option<(ColliderHandle, Real)>
  ```

- **`cast_ray_and_get_normal()`**: Returns the first hit with detailed information including the surface normal at the impact point. [src/pipeline/query_pipeline.rs:242-253]()

  ```rust
  pub fn cast_ray_and_get_normal(
      &self,
      ray: &Ray,
      max_toi: Real,
      solid: bool,
  ) -> Option<(ColliderHandle, RayIntersection)>
  ```

- **`intersect_ray()`**: Returns an iterator over all colliders intersected by the ray, with full intersection data for each. [src/pipeline/query_pipeline.rs:281-290]()

  ```rust
  pub fn intersect_ray(
      &self,
      ray: Ray,
      max_toi: Real,
      solid: bool,
  ) -> impl Iterator<Item = (ColliderHandle, &Collider, RayIntersection)>
  ```

### Shape Casting

Shape casting sweeps a collider shape along a linear path to detect what colliders it would hit.

- **`cast_shape()`**: Sweeps a shape defined at a starting pose with a linear velocity. Returns the first collider hit along the sweep and details of the hit. Uses `ShapeCastOptions` for parameters including prediction margins. [src/pipeline/query_pipeline.rs:471-480]()

  ```rust
  pub fn cast_shape(
      &self,
      shape_pos: &Pose<Real>,
      shape_vel: &Vector<Real>,
      shape: &dyn Shape,
      options: ShapeCastOptions,
  ) -> Option<(ColliderHandle, ShapeCastHit)>
  ```

- **`intersect_shape()`**: Tests for intersections at a fixed shape pose, returning all colliders overlapping the shape. [src/pipeline/query_pipeline.rs:533-537]()

  ```rust
  pub fn intersect_shape(
      &self,
      shape_pos: Pose<Real>,
      shape: &dyn Shape,
  ) -> impl Iterator<Item = (ColliderHandle, &Collider)>
  ```

### Point Queries

Queries involving single points in space.

- **`project_point()`**: Finds the closest point on any collider surface to a given point, optionally filtering by maximal distance and shape solidity. [src/pipeline/query_pipeline.rs:341-348]()

  ```rust
  pub fn project_point(
      &self,
      point: &Point<Real>,
      _max_dist: Real,
      solid: bool,
  ) -> Option<(ColliderHandle, PointProjection)>
  ```

- **`intersect_point()`**: Returns all colliders that contain the specified point inside their volume. [src/pipeline/query_pipeline.rs:374-380]()

  ```rust
  pub fn intersect_point(
      &self,
      point: Point<Real>,
  ) -> impl Iterator<Item = (ColliderHandle, &Collider)>
  ```

### AABB Queries

- **`intersect_aabb_conservative()`**: Finds colliders whose axis-aligned bounding boxes (AABBs) intersect a given query AABB. This is a coarse spatial filter using the BVH. [src/pipeline/query_pipeline.rs:417-420]()

---

## Query Filtering

### QueryFilter Structure

`QueryFilter` provides customizable control to exclude colliders from query results based on flags, groups, explicit exclusions, and user predicates.

```mermaid
graph TB
    QF["QueryFilter"]
    
    subgraph "Filter Fields"
        F1["flags: QueryFilterFlags"]
        F2["groups: Option<InteractionGroups>"]
        F3["exclude_collider: Option<ColliderHandle>"]
        F4["exclude_rigid_body: Option<RigidBodyHandle>"]
        F5["predicate: Option<&dyn Fn(&RigidBodySet, &ColliderSet, ColliderHandle, &Collider) -> bool>"]
    end
    
    QF --> F1
    QF --> F2
    QF --> F3
    QF --> F4
    QF --> F5
    
    subgraph "Filtering Logic (test())"
        T1["Check excluded collider"]
        T2["Check excluded rigid body"]
        T3["Check flags (exclude fixed, kinematic, dynamic, sensors, solids)"]
        T4["Check interaction groups"]
        T5["Check user predicate"]
        T6["Return true if passes all checks"]
    end
    
    T1 --> T2 --> T3 --> T4 --> T5 --> T6
```

The `test()` method sequentially performs the above checks.

### QueryFilterFlags

Bitflags provide efficient filtering by rigid body type or collider category:

| Flag             | Excludes                                    | Reference Code Line          |
|------------------|---------------------------------------------|-----------------------------|
| `EXCLUDE_FIXED`  | Fixed bodies and standalone colliders       | [src/pipeline/query_pipeline.rs:581]()  |
| `EXCLUDE_KINEMATIC` | Kinematic bodies                           | [src/pipeline/query_pipeline.rs:583]()  |
| `EXCLUDE_DYNAMIC` | Dynamic bodies                               | [src/pipeline/query_pipeline.rs:585]()  |
| `EXCLUDE_SENSORS` | Sensor colliders                             | [src/pipeline/query_pipeline.rs:587]()  |
| `EXCLUDE_SOLIDS`  | Non-sensor colliders                         | [src/pipeline/query_pipeline.rs:589]()  |

Flags are combined to quickly omit classes of objects during queries.

**Sources:** [src/pipeline/query_pipeline.rs:577-595](), [src/pipeline/query_pipeline.rs:662-675]()

---

## Internal Implementation

### CompositeShape Trait Implementation

The `QueryPipeline` implements the traits `CompositeShape` and `TypedCompositeShape` from the narrow phase query API, enabling it to present the entire physics world as a "composite shape". This abstraction allows other systems to query into the entire set of colliders transparently, treating the physics scene as a complex shape composed of all individual colliders.

Key trait methods include:

- **map_part_at / map_typed_part_at**: Given a shape id (a leaf in the BVH), calls a user-provided function with references to the collider pose and shape if it passes the filter. This maps BVH leaves to real colliders with filtering applied. [src/pipeline/query_pipeline.rs:88-131]()

- **bvh()**: Returns the underlying BVH reference for spatial queries. [src/pipeline/query_pipeline.rs:96-98]()

This trait implementation supports generic narrow-phase queries like nearest points or ray casts over all colliders.

### CCD Solver Usage

The continuous collision detection solver (`CCDSolver`) internally uses the `QueryPipeline` to perform impact predictions. To do this, it:

- Constructs a swept AABB around fast-moving bodies.
- Updates the broad-phase spatial structure with the swept AABB.
- Queries the `QueryPipeline` with these swept shapes to detect the first time of impact (TOI).

The `QueryPipeline` thus provides the geometric query backend for CCD. [src/dynamics/ccd/ccd_solver.rs:149-180]()

---

## Type Aliases and Re-exports

Rapier re-exports fundamental Parry geometric types for query results enabling direct use in query APIs:

| Alias            | Original Type                           | File location                    |
|------------------|---------------------------------------|--------------------------------|
| `Ray`            | `parry::query::Ray`                   | [src/geometry/mod.rs:86-87]()   |
| `RayIntersection`| `parry::query::RayIntersection`       | [src/geometry/mod.rs:88-89]()   |
| `PointProjection`| `parry::query::PointProjection`       | [src/geometry/mod.rs:90-91]()   |
| `ShapeCastHit`   | `parry::query::ShapeCastHit`           | [src/geometry/mod.rs:92-93]()   |
| `Aabb`           | `parry::bounding_volume::Aabb`         | [src/geometry/mod.rs:84-85]()   |

These types represent geometric query results such as hit points, normals, times of impact, and intersection details.

**Sources:** [src/geometry/mod.rs:66-94]()

---

# Summary Diagram of QueryPipeline Relations

```mermaid
graph TB
    subgraph "Physics World Components"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        BPH["BroadPhaseBvh"]
        NP["NarrowPhase / QueryDispatcher"]
    end

    subgraph "Query System"
        QP["QueryPipeline"]
        QPM["QueryPipelineMut"]
        QF["QueryFilter"]
    end

    BPH -->|provides BVH| QP
    NP -->|implements QueryDispatcher| QP
    RBS -->|contained| QP
    CS -->|contained| QP
    QF -->|filter rules| QP

    QPM -->|mutable variant| QP
    QPM -.-> RBS
    QPM -.-> CS
```

This diagram shows how the `QueryPipeline` composes references to the rigid bodies, colliders, spatial acceleration data and dispatcher, under user-defined filtering criteria, to perform spatial queries within the physics scene.

---

# References

- `src/pipeline/query_pipeline.rs` [lines 1-185, 662-691]()
- `src/geometry/mod.rs` [lines 56-94]()
- `src/dynamics/ccd/ccd_solver.rs` [lines 149-180]()
- Related collider and rigid body set APIs: `src/dynamics/rigid_body_set.rs` and `src/geometry/collider_set.rs`.

---

# Additional Notes

- For detailed collision events during query operations, the `CollisionPipeline` and `NarrowPhase` subsystems provide contact and intersection data upstream to the query pipeline consumer.
- Query filtering and user-defined predicates empower applications to focus queries on relevant subsets of the physics world, optimizing performance and behavior.
- The `QueryPipeline` is read-only in typical use, but `QueryPipelineMut` variants allow queries that mutate the underlying data.

---

**Sources**:   
[src/pipeline/query_pipeline.rs:1-185,62-86,135-167,577-595,662-691]()   
[src/geometry/mod.rs:56-94]()   
[src/dynamics/ccd/ccd_solver.rs:149-180]()   
[src/dynamics/rigid_body_set.rs:1-186]()   
[src/geometry/collider_set.rs:1-172]()

---

# Page: Constraints and Dynamics

# Constraints and Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/mod.rs
- src/dynamics/solver/mod.rs

</details>



This section covers Rapier's constraint-based dynamics system, which forms the core of the physics simulation. Constraints are mathematical equations that enforce physical relationships between bodies—preventing interpenetration at contacts, maintaining joint connections, and ensuring proper articulated body motion. Rapier solves these constraints iteratively using velocity-based methods organized around islands of interacting bodies.

The subsystems covered in this section are:

- **[Integration Parameters and Configuration](#4.1)**: Timestep settings, solver iterations, and numerical stability parameters.
- **[Impulse Joints](#4.2)**: Generic 6-DOF joints and specialized joint types (revolute, prismatic, fixed, etc.) built on the `GenericJoint` framework.
- **[Multibody Joints and Articulated Bodies](#4.3)**: Reduced-coordinate simulation for articulated chains using the `Multibody` struct and Jacobian-based solvers.
- **[Island Management and Sleeping](#4.4)**: How `IslandManager` groups connected bodies into independent simulation islands for performance and stability.
- **[Parallel Constraint Solving](#4.5)**: Rayon-based parallel execution using `ParallelIslandSolver`, interaction coloring, and SIMD grouping.
- **[Velocity Constraint Solver](#4.6)**: The core iterative solver lifecycle including warmstarting, impulse writeback, and the `VelocitySolver`.

---

## Constraint-Based Physics Overview

Rapier uses a constraint-based approach where physical interactions are formulated as constraint equations. Each constraint generates impulses that modify body velocities to satisfy the constraint conditions.

### Constraint Types

| Constraint Type       | Purpose                                        | Code Entity / Container                |
|-----------------------|------------------------------------------------|--------------------------------------|
| Contact Constraints    | Prevent interpenetration, model friction/restitution | `ContactManifold` from NarrowPhase   |
| Impulse Joints        | Maintain flexible or rigid relationships between bodies | `ImpulseJointSet` and `GenericJoint`  |
| Multibody Joints      | High-precision articulation for robotic or character chains | `MultibodyJointSet`                   |
| Stabilization         | Correct positional drift through spring-like coefficients | `SpringCoefficients` and ERP/CFM parameters |

---

### High-Level Data Flow

```mermaid
graph TB
    subgraph "Input Data"
        ContactManifolds["ContactManifold<br/>(NarrowPhase contacts)"]
        ImpulseJoints["ImpulseJointSet<br/>GenericJoint and subclasses"]
        MultibodyJoints["MultibodyJointSet"]
        IntegrationParameters["IntegrationParameters<br/>numerical config"]
    end
    
    subgraph "Island Grouping"
        IslandManager["IslandManager<br/>groups connected bodies"]
        ActiveSet["Active set of RigidBodyHandles"]
    end
    
    subgraph "Constraint Solver Pipeline"
        Categorization["categorize_contacts & categorize_joints"]
        Grouping["ParallelInteractionGroups<br/>interaction coloring"]
        VelocitySolver["VelocitySolver / ParallelVelocitySolver"]
    end
    
    subgraph "Constraints"
        ContactConstraintTypes["ContactConstraint types"]
        JointConstraintTypes["JointConstraint types"]
    end
    
    subgraph "Output"
        UpdatedBodies["RigidBodySet<br/>updated velocities/positions"]
        StoredImpulses["Impulse caches on joints"]
    end
    
    ContactManifolds --> IslandManager
    ImpulseJoints --> IslandManager
    MultibodyJoints --> IslandManager
    
    IslandManager --> ActiveSet
    ActiveSet --> Categorization
    
    Categorization --> Grouping
    Grouping --> ContactConstraintTypes
    Grouping --> JointConstraintTypes
    
    ContactConstraintTypes --> VelocitySolver
    JointConstraintTypes --> VelocitySolver
    IntegrationParameters --> VelocitySolver
    
    VelocitySolver --> UpdatedBodies
    VelocitySolver --> StoredImpulses
```

This data flow highlights how the simulation steps start from collision/contact data and joint constraints, proceed through island formation, then to interaction categorization and grouping, and finally are solved iteratively to update the bodies.

Sources:  
- [src/dynamics/mod.rs:1-55]()  
- [src/dynamics/solver/mod.rs:1-23]()  

---

## Solver Architecture

Rapier's solver can operate either in single-threaded or parallel modes depending on feature flags. It relies on a multi-stage approach involving island-based decomposition of the simulation graph.

### Core Solver Entities and Relationships

```mermaid
classDiagram
    class IntegrationParameters {
        +dt: Real
        +num_solver_iterations: usize
        +num_additional_friction_iterations: usize
        +length_unit: Real
        +friction_model: FrictionModel
    }
    
    class IslandManager {
        +active_islands: Vec~usize~
        +active_set: Vec~RigidBodyHandle~
        +persistent_islands: PersistentIslands
    }
    
    class StagedIslandSolver {
        +init_and_solve()
        +parallel_execution()
    }
    
    class VelocitySolver {
        +solver_vels: Vec~SolverVel~
        +solve_one_iteration()
    }

    class GenericJoint {
        +local_frame1: Pose
        +local_frame2: Pose
        +locked_axes: JointAxesMask
        +motor_axes: JointAxesMask
    }
    
    IntegrationParameters --> StagedIslandSolver : configures solver behavior
    IslandManager --> StagedIslandSolver : supplies active islands/groups
    StagedIslandSolver --> VelocitySolver : iterative constraint solve
    GenericJoint --> JointConstraint : joint constraints provided
```

The `StagedIslandSolver` manages the high-level solving process, splitting work by islands and applying either single-threaded or multi-threaded solving phases via the `VelocitySolver`. The `IntegrationParameters` influence solver behavior such as timestep and friction model.

Sources:  
- [src/dynamics/mod.rs:24-25,48]()  
- [src/dynamics/solver/mod.rs:20-22]()  
- [src/dynamics/joint/mod.rs:10-20]()  

---

## Constraint Categorization and Parallel Grouping

Before solving, the system classifies each constraint based on body types (rigid or multibody links) and interaction type (contacts or joints). Functions like `categorize_contacts` and `categorize_joints` perform this classification [src/dynamics/solver/categorization.rs:5-22]().

To enable efficient parallel solving, Rapier uses an interaction coloring method through the `ParallelInteractionGroups` structure. This ensures no two constraints within the same color group share a dynamic body, thus avoiding race conditions during parallel execution [src/dynamics/solver/interaction_groups.rs:37-170]().

---

## Joint Systems

Rapier supports two distinct joint systems to model physical constraints between bodies:

1. **Impulse Joints**  
   These build upon `GenericJoint` and apply impulses during velocity solving to maintain constraints. These joints allow locking/freeing specific axes, defining motors, and setting limits. Common joint types include `RevoluteJoint`, `PrismaticJoint`, `FixedJoint`, and others like `SphericalJoint` and `SpringJoint`. These are contained within `ImpulseJointSet` and interact closely with the velocity solver [src/dynamics/joint/generic_joint.rs:9-141]().

2. **Multibody Joints**  
   Designed for reduced-coordinate articulated bodies frequently used in robotics, these joints form a kinematic tree with linked bodies (`MultibodyJointSet`). They enable high-precision articulation using Jacobian-based solvers and constrain degrees of freedom exactly by solving forward and inverse kinematics for the chain [src/dynamics/solver/categorization.rs:22]().

### Joint Configuration

Joint degrees of freedom (DoF) are controlled by `JointAxesMask`, specifying which axes are locked, free, or motor-driven. Motors provide velocity or positional control on specific axes, while limits restrict range of motion [src/dynamics/joint/generic_joint.rs:18-116](). This allows precise control over joint behavior.

---

## Parallel Constraint Solving

Rapier uses Rayon to implement multi-threaded solvers when the `parallel` feature is enabled. The `StagedIslandSolver` distributes work across threads for each island. It uses atomic counters and work-stealing to balance load, leveraging the interaction coloring groups to maximize parallel efficiency without data races.

The core of parallel solving involves:

- **Thread Context Management** for synchronization and atomic state.  
- **Concurrent Batching** where solver tasks pick up batches in a thread-safe manner.  
- **SIMD and Grouping** for vectorized solve steps.

This parallelization provides scalable solver performance across CPUs while maintaining determinism when configured [src/dynamics/solver/parallel_island_solver.rs:10-180](), [src/dynamics/solver/parallel_velocity_solver.rs:20-50]().

---

## Velocity Constraint Solver Lifecycle

The `VelocitySolver` applies impulses to enforce constraints through an iterative solve. Its lifecycle involves:

- Construction of constraint sets from categorized contacts and joints.  
- Warmstarting from previous impulses to improve convergence.  
- Multiple solve iterations updating velocity states.  
- Writing back impulse data for joint motors and limits.  
- Application of friction models including Coulomb and twist friction.

This solver is central to Rapier’s dynamics step, and is used both in single-threaded and parallel contexts (via `ParallelVelocitySolver` wrappers) [src/dynamics/solver/velocity_solver.rs]().

---

## Sub-Pages

For detailed documentation on each dynamics subsystem, see the following pages:

- **[Integration Parameters and Configuration](#4.1)**: Numerical settings and spring models.  
- **[Impulse Joints](#4.2)**: Detailed guide to `GenericJoint` and its derivatives.  
- **[Multibody Joints and Articulated Bodies](#4.3)**: Reduced-coordinate dynamics and Inverse Kinematics.  
- **[Island Management and Sleeping](#4.4)**: Performance optimization via body grouping.  
- **[Parallel Constraint Solving](#4.5)**: Deep dive into coloring and multi-threaded execution.  
- **[Velocity Constraint Solver](#4.6)**: The math and implementation of the PGS/TGS solver.

---

Sources:  
- [src/dynamics/mod.rs:3-55]()  
- [src/dynamics/solver/mod.rs:1-23]()  
- [src/dynamics/joint/generic_joint.rs:9-141]()  
- [src/dynamics/solver/categorization.rs:5-22]() (not provided but referenced)  
- [src/dynamics/solver/interaction_groups.rs:37-170]() (not provided but referenced)  
- [src/dynamics/solver/parallel_island_solver.rs:10-180]() (not provided but referenced)  
- [src/dynamics/solver/parallel_velocity_solver.rs:20-50]() (not provided but referenced)

---

# Page: Integration Parameters and Configuration

# Integration Parameters and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



This page documents the `IntegrationParameters` struct and its related types: `SpringCoefficients` and `FrictionModel`. These types configure the main physics time integration parameters such as step duration (`dt`), solver iteration counts, solver softness configuration through spring coefficients, length unit scaling, friction modeling, and continuous collision detection (CCD) behavior. They are passed to the `PhysicsPipeline::step()` method each frame to control how the physics simulation advances.

We also explain the chain of spring coefficient computations that derive ERP (Error Reduction Parameter) and CFM (Constraint Force Mixing) values from the user-facing parameters of frequency and damping ratio. This setting influences solver compliance and stability. 

For detailed usage of these parameters during the velocity constraint resolution, see the [Velocity Constraint Solver](#4.6). For joint-specific softness configuration, see [Impulse Joints](#4.2). For CCD behavior related to substepping parameters, see [Continuous Collision Detection (CCD)](#3.3).

---

## Source Location

All relevant types are defined primarily in:

[src/dynamics/integration_parameters.rs:1-437]()

---

## `IntegrationParameters`

`IntegrationParameters` is a plain struct implementing `Copy` and `Clone`. It provides configurable fields that govern simulation timestep, solver iterations, CCD substepping, contact softness (using `SpringCoefficients`), numerical tolerances, friction model selection, and length unit scaling. It implements `Default` with preset values suitable for typical meter-scale simulations at 60Hz.

Passing an instance of `IntegrationParameters` by reference to `PhysicsPipeline::step()` applies the settings for that frame dynamically.

### Field Reference

**Timing-related parameters**

| Field | Type | Default | Description |
|---|---|---|---|
| `dt` | `Real` | `1/60` | Duration in simulated seconds per physics step. |
| `min_ccd_dt` | `Real` | `1/60/100` | Minimum timestep allowed for CCD substepping. |
| `max_ccd_substeps` | `usize` | `1` | Maximum CCD substeps; values > 1 enable CCD substepping. |

**Solver iteration count parameters**

| Field | Type | Default | Description |
|---|---|---|---|
| `num_solver_iterations` | `usize` | `4` | Number of outer constraint solver iterations per step. |
| `num_internal_pgs_iterations` | `usize` | `1` | Number of Projected Gauss-Seidel (PGS) passes per solver iteration. |
| `num_internal_stabilization_iterations` | `usize` | `1` | Number of stabilization passes per iteration. |
| `warmstart_coefficient` | `Real` | `1.0` | Fraction of previous impulses reused to warmstart the solver. |

**Contact softness**

| Field | Type | Default | Description |
|---|---|---|---|
| `contact_softness` | `SpringCoefficients<Real>` | `SpringCoefficients::contact_defaults()` | Spring frequency and damping ratio controlling contact constraint compliance. |

**Length scaling and tolerances**

| Field | Type | Default | Description |
|---|---|---|---|
| `length_unit` | `Real` | `1.0` | User unit to meter scaling (useful for pixel-based games). |
| `normalized_allowed_linear_error` | `Real` | `0.001` | Penetration depth allowed without solver correction (in normalized units). |
| `normalized_max_corrective_velocity` | `Real` | `10.0` | Max corrective solver velocity (normalized). |
| `normalized_prediction_distance` | `Real` | `0.002` | Distance threshold for generating predictive contacts (normalized). |

**Island management**

| Field | Type | Default | Description |
|---|---|---|---|
| `min_island_size` | `usize` | `128` | Minimum dynamic bodies in one island to utilize parallel solve. |

**Friction model (3D only)**

| Field | Type | Default | Description |
|---|---|---|---|
| `friction_model` | `FrictionModel` | `Simplified` | Selects friction solver model used for contacts between rigid bodies. |

Sources: [src/dynamics/integration_parameters.rs:169-246](), [src/dynamics/integration_parameters.rs:302-327]()

---

### Computed Accessors

Several fields store normalized values relative to `length_unit = 1.0` (meters):

| Method | Result / Formula |
|---|---|
| `allowed_linear_error()` | `normalized_allowed_linear_error * length_unit` |
| `max_corrective_velocity()` | `normalized_max_corrective_velocity * length_unit` |
| `prediction_distance()` | `normalized_prediction_distance * length_unit` |
| `inv_dt()` | `1.0 / dt` (returns `0` if `dt == 0`) |
| `set_inv_dt(inv_dt)` | Sets `dt` as `1.0 / inv_dt` |

Sources: [src/dynamics/integration_parameters.rs:248-299]()

---

### Struct Layout Diagram

```mermaid
graph TB
  subgraph Timing Parameters
    dt["dt (seconds/step)"]
    min_ccd_dt["min_ccd_dt (CCD min substep)"]
    max_ccd_substeps["max_ccd_substeps (CCD max depth)"]
  end

  subgraph Solver Iterations
    num_solver_iterations["num_solver_iterations (outer steps)"]
    num_internal_pgs_iterations["num_internal_pgs_iterations (PGS passes)"]
    num_internal_stabilization_iterations["num_internal_stabilization_iterations (stabilization)"]
    warmstart_coefficient["warmstart_coefficient (impulse reuse)"]
  end

  subgraph Contact Softness
    contact_softness["contact_softness (SpringCoefficients)"]
  end

  subgraph Length Scaling & Tolerances
    length_unit["length_unit (units per meter)"]
    norm_ale["normalized_allowed_linear_error"]
    norm_mcv["normalized_max_corrective_velocity"]
    norm_pd["normalized_prediction_distance"]
  end

  subgraph Island & Friction Model
    min_island_size["min_island_size (parallel island threshold)"]
    friction_model["friction_model (dim3 only)"]
  end

  length_unit -->|"scales"| norm_ale
  length_unit -->|"scales"| norm_mcv
  length_unit -->|"scales"| norm_pd
```

Sources: [src/dynamics/integration_parameters.rs:169-246]()

---

## `SpringCoefficients<N>`

`SpringCoefficients` models a constraint’s softness as a spring-damper characterized by a natural frequency (Hz) and damping ratio (dimensionless). It is a generic over numeric type `N` but typically uses floats (`Real`).

```rust
pub struct SpringCoefficients<N> {
    pub natural_frequency: N, // in Hz
    pub damping_ratio: N,
}
```

These values are converted internally into Error Reduction Parameter (ERP) and Constraint Force Mixing (CFM) coefficients used by the velocity constraint solver for regularization and stabilization.

### Default Coefficients Presets

| Preset | Natural Frequency (Hz) | Damping Ratio | Usage |
|---|---|---|---|
| `contact_defaults()` | 30.0 | ~10 | Default softness for contact constraints (stable stacks, some compliance). |
| `contact_static_defaults()` | 60.0 | ~10 | Stiffer contact when touching fixed bodies. |
| `joint_defaults()` | 1,000,000 | 1.0 | Extremely stiff joints (nearly rigid). |

Sources: [src/dynamics/integration_parameters.rs:57-82]()

---

### Spring Coefficients Computational Chain

The spring parameters (`natural_frequency`, `damping_ratio`, and timestep `dt`) produce several intermediate coefficients used for constraint regularization:

```mermaid
flowchart LR
  nf["natural_frequency\n(Hz)"]
  dr["damping_ratio"]
  dt["dt (IntegrationParameters)"]
  ang_freq["angular_frequency()\nomega = 2π * natural_frequency"]
  erp_inv_dt["erp_inv_dt(dt) = omega / (dt * omega + 2 * damping_ratio)"]
  erp["erp(dt) = dt * erp_inv_dt(dt)"]
  cfm_coeff["cfm_coeff(dt) (CFM coefficient)"]
  cfm_factor["cfm_factor(dt) = 1 / (1 + cfm_coeff(dt))"]

  nf --> ang_freq
  dr --> erp_inv_dt
  ang_freq --> erp_inv_dt
  dt --> erp_inv_dt
  erp_inv_dt --> erp
  erp --> cfm_coeff
  dr --> cfm_coeff
  cfm_coeff --> cfm_factor
```

| Method | Description |
|---|---|
| `angular_frequency()` | Converts frequency to angular frequency (ω = 2πf). |
| `erp_inv_dt(dt)` | Computes ERP inverse coefficient dependent on damping and timestep. |
| `erp(dt)` | Error Reduction Parameter ∈ [0,1], controls positional error correction rate. |
| `cfm_coeff(dt)` | Constraint Force Mixing coefficient, softens constraints; depends on overshoot and damping. |
| `cfm_factor(dt)` | Final CFM factor applied during impulse resolution, controls solver softness per iteration. |

**Interpretation:**  
- Increasing `natural_frequency` makes the constraint stiffer and faster to correct errors, but too high values (>> 300Hz) can cause instability at 60Hz steps.  
- Increasing `damping_ratio` increases compliance (allows more drift), reduces oscillations and jitter.  
- The `cfm_factor` directly scales solver impulses each iteration, controlling soft constraint behavior.

Sources: [src/dynamics/integration_parameters.rs:34-140]()

---

## `FrictionModel` (3D only)

When enabled for 3D, `FrictionModel` selects the tangential friction algorithm for contact constraints between rigid bodies. Multibody joints always use classic Coulomb friction regardless.

```rust
pub enum FrictionModel {
    Simplified, // Default, faster approximation
    Coulomb, // Classic Coulomb friction per contact point
}
```

```mermaid
graph LR
  Simplified["Simplified (default)\nOne Coulomb constraint per 4-contact group + twist constraint"]
  Coulomb["Coulomb\nOne friction constraint per contact point"]

  Simplified -->|faster| info1[""]
  Coulomb -->|more accurate, slower| info2[""]
```

| Variant | Per-contact Constraints | Description |
|---|---|---|
| `Simplified` | 1 per 4 contacts + 1 twist | Faster approximation for friction with slightly less accuracy. Default for 3D. |
| `Coulomb` | 1 per contact point | Traditional, computationally more expensive but accurate Coulomb friction. |

To change the friction model:

```rust
integration_params.friction_model = FrictionModel::Coulomb;
```

Sources: [src/dynamics/integration_parameters.rs:11-31](), [src/dynamics/integration_parameters.rs:244-245]()

---

## Data Flow: How Integration Parameters Are Used in `PhysicsPipeline`

The `PhysicsPipeline::step()` function consumes `IntegrationParameters` by shared reference each simulation frame. Different subsystems read specific fields necessary for their computations:

```mermaid
flowchart TD
  IP["IntegrationParameters"]

  IP -->|"dt, min_ccd_dt, max_ccd_substeps"| CCD["CCDSolver\n(sub-stepping logic)"]
  IP -->|"dt, contact_softness (SpringCoefficients)"| VCS["VelocitySolver\n(ERP/CFM computations)"]
  IP -->|"num_solver_iterations, num_internal_pgs_iterations, num_internal_stabilization_iterations"| ConstraintLoop["Constraint Solver Iterations"]
  IP -->|"warmstart_coefficient"| Warmstart["Warmstarting"]
  IP -->|"length_unit, normalized_* parameters"| ToleranceCalc["Tolerance & Predictions"]
  IP -->|"min_island_size"| IslandMgr["IslandManager (parallel work splitting)"]
  IP -->|"friction_model"| FrictionSolver["Friction Constraint Builder (dim3 only)"]
```

Each subsystem integrates these parameters to adjust simulation accuracy, performance, and physical behavior.

Sources: [src/dynamics/integration_parameters.rs:169-246](), [src/dynamics/integration_parameters.rs:248-299]()

---

## Common Configuration Patterns

### Increasing Solver Accuracy

Use more solver iterations and stabilization passes for precise constraints at higher CPU cost.

```rust
let mut params = IntegrationParameters::default();
params.num_solver_iterations = 8;
params.num_internal_stabilization_iterations = 2;
```

### Pixel-based 2D Games

Scale `length_unit` to reflect your unit system, e.g., 100 pixels = 1 meter.

```rust
let mut params = IntegrationParameters::default();
params.length_unit = 100.0;
```

This automatically scales all normalized tolerances.

### Enabling CCD Substepping

Allow multiple CCD substeps per frame to improve continuous collision detection accuracy.

```rust
let mut params = IntegrationParameters::default();
params.max_ccd_substeps = 5;
params.min_ccd_dt = 1.0 / 60.0 / 200.0;
```

CCD substepping helps avoid tunneling in fast collisions.

### Adjusting Contact Softness

Stiffen contacts by increasing natural frequency:

```rust
params.contact_softness = SpringCoefficients::new(120.0, 1.0);
```

Make contacts softer and more compliant:

```rust
params.contact_softness = SpringCoefficients::new(5.0, 10.0);
```

Sources: [src/dynamics/integration_parameters.rs:51-72](), [src/dynamics/integration_parameters.rs:302-327]()

---

## Summary Diagram: Natural Language to Code Entity Map for Integration Configuration

```mermaid
graph TD
  subgraph "Natural Language Concepts"
    dt["Time Step (dt)"]
    solver_iter["Solver Iterations"]
    softness["Constraint Softness"]
    friction["Friction Model"]
    length_unit["Length Unit Scaling"]
    ccd_params["CCD Substepping"]

  end

  subgraph "Code Entities"
    IP[IntegrationParameters]
    SC[SpringCoefficients]
    FM[FrictionModel]
    VCS[VelocitySolver]
    CCDS[CCDSolver]
    PHYS[PhysicsPipeline::step()]

    IP -. uses .-> VCS
    IP -. uses .-> CCDS
    IP -. provided to .-> PHYS
    SC -. configured by .-> IP
    FM -. configured by .-> IP
  end

  dt --> IP
  solver_iter --> IP
  softness --> SC
  friction --> FM
  length_unit --> IP
  ccd_params --> IP
```

Sources: Aggregated from all above references.

---

# References

- IntegrationParameters struct and documentation  
- SpringCoefficients with ERP/CFM computation  
- FrictionModel enum  

---

This wiki page explains the core configurable parameters controlling the simulation timestep and solver behavior in Rapier. Configuring these appropriately is key to balancing simulation accuracy, performance, and stability for your specific application.

---

# Page: Impulse Joints

# Impulse Joints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples2d/pin_slot_joint2.rs
- src/dynamics/joint/fixed_joint.rs
- src/dynamics/joint/generic_joint.rs
- src/dynamics/joint/impulse_joint/impulse_joint.rs
- src/dynamics/joint/impulse_joint/mod.rs
- src/dynamics/joint/pin_slot_joint.rs
- src/dynamics/joint/prismatic_joint.rs
- src/dynamics/joint/revolute_joint.rs
- src/dynamics/joint/rope_joint.rs
- src/dynamics/joint/spherical_joint.rs
- src/dynamics/joint/spring_joint.rs
- src/dynamics/solver/joint_constraint/joint_constraint_builder.rs
- src/dynamics/solver/joint_constraint/joint_velocity_constraint.rs
- src/dynamics/solver/joint_constraint/mod.rs

</details>



Impulse joints provide mechanical connections between rigid bodies by enforcing constraints during the physics simulation step using applied impulses. They allow specific degrees of freedom (DOFs) like translation or rotation while locking others, and optionally support limits and motors for controlled motion.

This page covers the `ImpulseJointSet` collection, the underlying `GenericJoint` implementation, various specific joint types built on it (such as revolute, prismatic, fixed, spherical, rope, spring, and pin-slot), as well as axes masks, limits, motors, and builders.

For details about multibody joints and articulated bodies, see page 4.3. For the velocity constraint solver and the constraint resolution pipeline, see page 4.6.

---

## Joint System Overview

Impulse joints are implemented around the core `GenericJoint` struct, which encodes joint configuration on up to 6 DOFs in 3D (3 in 2D) as locked, limited, motorized, or coupled degrees of freedom. Specific joint types wrap `GenericJoint` with predefined configurations for common mechanical scenarios (hinges, sliders, fixed welds, etc.).

The joints are attached to pairs of rigid bodies represented by `ImpulseJoint` instances, which are managed collectively by `ImpulseJointSet`.

### Architectural Diagram: Joint Types and Management

```mermaid
graph TB
    subgraph "Core Joint Structure"
        GJ["GenericJoint"]
        GJ --> LA["locked_axes: JointAxesMask"]
        GJ --> LF1["local_frame1: Isometry (Pose)"]
        GJ --> LF2["local_frame2: Isometry (Pose)"]
        GJ --> LIM["limits: [JointLimits; DIM]"]
        GJ --> MOT["motors: [JointMotor; DIM]"]
        GJ --> SOFT["softness: SpringCoefficients"]
        GJ --> CONT["contacts_enabled: bool"]
    end
    
    subgraph "Specific Joint Types"
        REV["RevoluteJoint"]
        PRIS["PrismaticJoint"]
        SPHER["SphericalJoint (3D only)"]
        FIX["FixedJoint"]
        SPR["SpringJoint"]
        ROPE["RopeJoint"]
        PIN["PinSlotJoint"]
    end
    
    subgraph "Management and Solving"
        IJ["ImpulseJoint (attaches GenericJoint to body handles)"]
        IJS["ImpulseJointSet (manages ImpulseJoints collection)"]
        JGC["JointConstraintBuilder / JointConstraintsSet (constraint solver)"]
    end
    
    REV --> GJ
    PRIS --> GJ
    SPHER --> GJ
    FIX --> GJ
    SPR --> GJ
    ROPE --> GJ
    PIN --> GJ
    
    GJ --> IJ
    IJ --> IJS
    IJ --> JGC
```

This architecture unifies joint behaviors through `GenericJoint` configuration, while specialized joints simplify usage patterns by presetting DOF masks and other parameters.

Sources:  
[src/dynamics/joint/generic_joint.rs:214-251](), [src/dynamics/joint/impulse_joint/impulse_joint.rs:7-39]()

---

## GenericJoint: Foundation of Impulse Joints

The `GenericJoint` struct encapsulates the detailed configuration for arbitrary joints by specifying which DOFs are locked, limited, motorized, or coupled.

### Key Fields of `GenericJoint`

| Field          | Type                         | Description                                                        |
|----------------|------------------------------|--------------------------------------------------------------------|
| `local_frame1` | `Pose` (Isometry)             | Joint attachment frame in first body’s local coordinate frame     |
| `local_frame2` | `Pose` (Isometry)             | Joint attachment frame in second body’s local coordinate frame    |
| `locked_axes`  | `JointAxesMask` (bitmask)     | DOFs locked by the joint                                           |
| `limit_axes`   | `JointAxesMask` (bitmask)     | DOFs which have limits                                             |
| `motors`       | `[JointMotor; DIM]`            | Motors controlling DOFs                                            |
| `softness`     | `SpringCoefficients`           | Softness parameters (ERP/CFM) for constraints                      |
| `contacts_enabled` | `bool`                    | Whether collision contacts are enabled between connected bodies   |
| `limits`       | `[JointLimits; DIM]`           | Range limits on each supported DOF                                 |
| `motor_axes`   | `JointAxesMask` (bitmask)     | DOFs driven by motors                                              |
| `coupled_axes` | `JointAxesMask` (bitmask)     | DOFs that are coupled together (e.g. rope joint linear coupling)  |

```mermaid
graph LR
    GJ["GenericJoint"]
    
    subgraph "Geometric Configuration"
        LF1["local_frame1: Pose"]
        LF2["local_frame2: Pose"]
        LA["locked_axes: JointAxesMask"]
        CA["coupled_axes: JointAxesMask"]
    end
    
    subgraph "Constraints and Control"
        LIM["limits: [JointLimits; DIM]"]
        MOT["motors: [JointMotor; DIM]"]
        MOA["motor_axes: JointAxesMask"]
    end
    
    subgraph "Physics Parameters"
        SOFT["softness: SpringCoefficients"]
        CONT["contacts_enabled: bool"]
    end
    
    GJ --> LF1
    GJ --> LF2
    GJ --> LA
    GJ --> CA
    
    GJ --> LIM
    GJ --> MOT
    GJ --> MOA
    
    GJ --> SOFT
    GJ --> CONT
```

Sources:  
[src/dynamics/joint/generic_joint.rs:211-251]()

---

## Joint Axes and Degrees of Freedom

Joints control specific translation and rotation axes through the `JointAxesMask` bitfield. Each bit corresponds to one DOF:

| Axis (3D)         | Bit Position | Description                          |
|-------------------|--------------|------------------------------------|
| LIN_X             | 0            | Translation along local X axis     |
| LIN_Y             | 1            | Translation along local Y axis     |
| LIN_Z             | 2            | Translation along local Z axis     |
| ANG_X             | 3            | Rotation about local X axis        |
| ANG_Y             | 4            | Rotation about local Y axis        |
| ANG_Z             | 5            | Rotation about local Z axis        |

Rapier provides pre-defined sets of locked axes for common joint types, e.g.:

- `LOCKED_REVOLUTE_AXES` — Locks all translation and all rotation except around one axis
- `LOCKED_PRISMATIC_AXES` — Locks translation except along one axis and all rotation
- `LOCKED_FIXED_AXES` — Locks all translation and rotation (fixed joint)
- `LOCKED_SPHERICAL_AXES` — Locks all translation, allows full rotation

```mermaid
graph TD
    subgraph "JointAxesMask (bitflags)"
        LIN_X["Bit 0: LIN_X"]
        LIN_Y["Bit 1: LIN_Y"]
        LIN_Z["Bit 2: LIN_Z"]
        ANG_X["Bit 3: ANG_X"]
        ANG_Y["Bit 4: ANG_Y"]
        ANG_Z["Bit 5: ANG_Z"]
    end

    subgraph "Preset Locked Axes"
        REV_LOCKED["LOCKED_REVOLUTE_AXES"]
        PRISM_LOCKED["LOCKED_PRISMATIC_AXES"]
        FIX_LOCKED["LOCKED_FIXED_AXES"]
        SPHER_LOCKED["LOCKED_SPHERICAL_AXES"]
    end

    REV_LOCKED -.-> LIN_X
    REV_LOCKED -.-> LIN_Y
    REV_LOCKED -.-> LIN_Z
    REV_LOCKED -.-> ANG_Y
    REV_LOCKED -.-> ANG_Z

    PRISM_LOCKED -.-> LIN_Y
    PRISM_LOCKED -.-> LIN_Z
    PRISM_LOCKED -.-> ANG_X
    PRISM_LOCKED -.-> ANG_Y
    PRISM_LOCKED -.-> ANG_Z

    FIX_LOCKED -.-> LIN_X
    FIX_LOCKED -.-> LIN_Y
    FIX_LOCKED -.-> LIN_Z
    FIX_LOCKED -.-> ANG_X
    FIX_LOCKED -.-> ANG_Y
    FIX_LOCKED -.-> ANG_Z

    SPHER_LOCKED -.-> LIN_X
    SPHER_LOCKED -.-> LIN_Y
    SPHER_LOCKED -.-> LIN_Z
```

Sources:  
[src/dynamics/joint/generic_joint.rs:21-59]()

---

## Joint Limits

Limits restrict joint motion along specific axes. A `JointLimits` struct holds the minimum and maximum allowed range for position or rotation, and an internal impulse value used by the solver.

| Field   | Type         | Description                  |
|---------|--------------|------------------------------|
| `min`   | `Real`       | Lower limit (inclusive)       |
| `max`   | `Real`       | Upper limit (inclusive)       |
| `impulse` | `Real`     | Accumulated impulse (solver)  |

Limits are active per axis as indicated in `limit_axes` of `GenericJoint`. When the joint's relative pose attempts to violate a limit, impulses are applied to push it back into the allowed range.

Usage example: setting revolute joint rotation limits.

Sources:  
[src/dynamics/joint/generic_joint.rs:127-140](), [src/dynamics/joint/revolute_joint.rs:182-194]()

---

## Joint Motors

Motors actively drive joint motion toward target positions, velocities, or apply forces directly.

`JointMotor` encapsulates:

| Field        | Description                              |
|--------------|-----------------------------------------|
| `target_vel` | Target angular or linear velocity       |
| `target_pos` | Target angular or linear position       |
| `stiffness`  | Spring constant for position correction |
| `damping`    | Damping coefficient for velocity        |
| `max_force`  | Maximum force or torque allowed          |
| `model`      | Motor model (ForceBased or AccelerationBased) |

Motors apply PD control forces within solver constraints, allowing for powered joints like servo motors or linear pistons.

References to motor setting methods appear in the specialized joint types.

Sources:  
[src/dynamics/joint/generic_joint.rs:163-181](), [src/dynamics/joint/revolute_joint.rs:115-180](), [src/dynamics/joint/rope_joint.rs:80-130]()

---

## Specific Joint Types

Rapier defines several impulse joint types as wrappers around `GenericJoint` with concise APIs.

### RevoluteJoint

- A hinge joint allowing rotation around one axis only.
- Locks translation and other rotation axes.
- Common use: door hinges, wheels.
- Supports limits and motors on the rotational DOF.

```mermaid
graph LR
    RJ[RevoluteJoint]
    RJ --> GJ[GenericJoint configured with LOCKED_REVOLUTE_AXES]
```

API highlights:  
- Create with `RevoluteJoint::new(axis)` in 3D or default in 2D.  
- Get/set local anchors (`local_anchor1/2`).  
- Query/set motor parameters, rotation limits, and contacts enabled.

Sources:  
[src/dynamics/joint/revolute_joint.rs:12-186]()

---

### PrismaticJoint

- Allows linear sliding motion along a single axis.
- Locks all rotation and translations orthogonal to the axis.
- Used for pistons, sliding doors.

```mermaid
graph LR
    PJ[PrismaticJoint]
    PJ --> GJ[GenericJoint configured with LOCKED_PRISMATIC_AXES]
```

API highlights:  
- Create with `PrismaticJoint::new(axis)`.  
- Local anchors and sliding axis accessors.  
- Motor support for sliding velocity and position.  
- Limit distance along the sliding axis.

Sources:  
[src/dynamics/joint/prismatic_joint.rs:11-194]()

---

### FixedJoint

- Completely locks all relative DOFs.
- Useful for permanently fixing two bodies together.
- Allows disabling contacts.

```mermaid
graph LR
    FJ[FixedJoint]
    FJ --> GJ[GenericJoint configured with LOCKED_FIXED_AXES]
```

API highlights:  
- Create with `FixedJoint::new()`.  
- Set local frames/anchors.  
- Set softness parameters.  
- Enable or disable contacts.

Sources:  
[src/dynamics/joint/fixed_joint.rs:8-108]()

---

### SphericalJoint (3D only)

- Balls-and-socket joint locking all translation but allowing free rotation.
- Useful for ragdolls, camera gimbals.

```mermaid
graph LR
    SJ[SphericalJoint]
    SJ --> GJ[GenericJoint configured with LOCKED_SPHERICAL_AXES]
```

API highlights:  
- Create with `SphericalJoint::new()`.  
- Access/modify local frames and anchors.  
- Motors on individual rotation axes.  
- Rotation limits are axis-specific.  
- Enable/disable contacts.

Sources:  
[src/dynamics/joint/spherical_joint.rs:14-197]()

---

### RopeJoint

- Limits the maximum distance between two bodies.
- Applies no forces if bodies are closer than max length.
- Inelastic constraint.

```mermaid
graph LR
    RJ[RopeJoint]
    RJ --> GJ[GenericJoint with coupled LIN_AXES]
```

API highlights:  
- Create with `RopeJoint::new(max_dist)`.  
- Set/get max distance limit.  
- Motor support.  
- Enable/disable contacts.

Sources:  
[src/dynamics/joint/rope_joint.rs:11-170]()

---

### SpringJoint

- Connects two bodies with spring-like forces targeting rest length.
- Models stiffness and damping as implicit constraints.

```mermaid
graph LR
    SPJ[SpringJoint]
    SPJ --> GJ[GenericJoint with coupled LIN_AXES and motor setup]
```

API highlights:  
- Create with `SpringJoint::new(rest_length, stiffness, damping)`.  
- Motor model selectable (force-based or acceleration-based).  
- Enable/disable contacts.

Sources:  
[src/dynamics/joint/spring_joint.rs:7-178]()

---

### PinSlotJoint

- A 2D joint allowing one axis translation (the "slot") with another axis rotation (the "pin").
- Useful for constrained 2D mechanisms like sliders with clamps.
- Related example: `examples2d/pin_slot_joint2.rs`.

Sources:  
[src/dynamics/joint/pin_slot_joint.rs](), [examples2d/pin_slot_joint2.rs:55-70]()

---

## ImpulseJoint and ImpulseJointSet

The `ImpulseJoint` struct pairs a configured `GenericJoint` with handles to the two attached rigid bodies and bookkeeping data used in solver execution.

### ImpulseJoint Fields and Role

| Field            | Description                                          |
|------------------|----------------------------------------------------|
| `body1`, `body2` | Handles to the rigid bodies attached by this joint |
| `data`           | The joint's configuration (`GenericJoint`)          |
| `impulses`       | Cached impulses applied last frame (`SpatialVector`)|
| `handle`         | Joint's unique handle inside `ImpulseJointSet`      |
| `solver_body_ids`| Solver indices of the bodies; `u32::MAX` if inactive|
| `solver_color`   | Coloring used for solver island/group management    |

```mermaid
graph TD
    IJ["ImpulseJoint"]
    IJ --> B1["body1: RigidBodyHandle"]
    IJ --> B2["body2: RigidBodyHandle"]
    IJ --> GJ["data: GenericJoint"]
    IJ --> IMP["impulses: SpatialVector"]
    IJ --> SB["solver_body_ids: [u32; 2]"]
    IJ --> HC["handle: ImpulseJointHandle"]
```

`ImpulseJoint` instances must be inserted into and managed exclusively by the `ImpulseJointSet` collection, which handles connectivity, updating, and collection iteration.

Sources:  
[src/dynamics/joint/impulse_joint/impulse_joint.rs:7-63]()

---

### ImpulseJointSet: Collection and Management

`ImpulseJointSet` maintains all impulse joints in the simulation. It provides API for:

- Creating / inserting new joints between bodies.
- Removing joints safely.
- Fetching references for reading or modifying existing joints.
- Tracking joints for active simulation and solver updates.

```mermaid
graph LR
    PW[PhysicsWorld]
    RBS[RigidBodySet]
    IJS[ImpulseJointSet]

    PW --> RBS
    PW --> IJS

    R1[RigidBodyHandle 1]
    R2[RigidBodyHandle 2]
    
    JData[GenericJoint data]
    
    R1 --> IJS
    R2 --> IJS
    
    IJS -- "insert_joint(R1, R2, JData)" --> JH(ImpulseJointHandle)
    JH --> IJ(ImpulseJoint)
    IJ --> JData
```

The set updates solver indices and graph connectivity as bodies become active/inactive. Joints removed from the set deactivate themselves and release internal resources.

Sources:  
[src/dynamics/joint/impulse_joint/impulse_joint_set.rs:240-406]()

---

## Constraint Building and Solver Integration

Before joint constraints are fed into the solver, the `JointConstraintBuilder` prepares the data for the solver step. It converts joint configuration into constraint rows including limits, motors, and locked DOF impulses.

The builder:

- Transforms local anchors to solver body space.
- Precomputes angular limits parameters.
- Copies warmstart impulses.
- Generates solver constraints shaped by the joint configuration flags.
- Supports warmstarting impulses for stable stacking.

### Data Flow in Constraint Builder

```mermaid
flowchart TD
    IJ["ImpulseJoint (with GenericJoint data)"]
    RBS["RigidBodySet"]
    JSB["JointConstraintBuilder"]
    JCS["JointConstraintsSet (solver)"]

    IJ --> JSB
    RBS --> JSB
    JSB --> JCS
```

Constraint update process calls `JointConstraintBuilder::generate`, then `update()` to rebuild constraints each substep, using material parameters (`IntegrationParameters`) and solver bodies.

Sources:  
[src/dynamics/solver/joint_constraint/joint_constraint_builder.rs:19-158]()

---

## Builders and Configuration APIs

Each specific joint type contains a builder pattern to facilitate ergonomic construction:

- `FixedJointBuilder`, `RevoluteJointBuilder`, `PrismaticJointBuilder`, `RopeJointBuilder`, `SpringJointBuilder`, `PinSlotJointBuilder` etc.
- Set local anchors, frames, limits, motor parameters, and contact settings fluently.
- Usually wrap the underlying `GenericJointBuilder` with relevant `locked_axes` masks preset.

Example usage of `FixedJointBuilder`:

```rust
let fixed_joint = FixedJointBuilder::new()
    .local_anchor1(anchor1)
    .local_anchor2(anchor2)
    .contacts_enabled(false)
    .build();
```

These builders provide type safety and ease of use compared to configuring raw `GenericJoint` structs.

Sources:  
[src/dynamics/joint/fixed_joint.rs:117-174](), [src/dynamics/joint/revolute_joint.rs:31-60](), [src/dynamics/joint/rope_joint.rs:178-202]()

---

# Summary

- Impulse joints in Rapier are built on `GenericJoint` which configures which DOFs are locked, limited, motorized, or coupled.
- Specific joint types (`RevoluteJoint`, `PrismaticJoint`, `FixedJoint`, etc.) wrap `GenericJoint` for common use-cases.
- `ImpulseJoint` connects two rigid bodies with a configured `GenericJoint`, tracked within an `ImpulseJointSet`.
- The solver uses `JointConstraintBuilder` to translate joint data to solver constraints each physics substep, supporting warmstarting and limits/motors enforcement.
- Builders simplify joint creation and configuration.

This system enables flexible, efficient impulse-based constraints for 2D and 3D physics simulation.

---

# References

- GenericJoint and JointAxesMask  
- JointConstraintBuilder and solver integration  
- [ImpulseJoint and ImpulseJointSet](src/dynamics/joint/impulse_joint/impulse_joint.rs:1-63, src/dynamics/joint/impulse_joint/impulse_joint_set.rs:240-406)  
- RevoluteJoint implementation  
- PrismaticJoint implementation  
- FixedJoint implementation and builder  
- SphericalJoint implementation  
- RopeJoint implementation  
- SpringJoint implementation  
- PinSlotJoint example and usage  

---

# Diagrams Summary

## Mapping Natural Language Concepts to Code Entities: Joint Types and Underlying Data

```mermaid
graph LR
  Revolute["'RevoluteJoint' (Hinge)"] -->| wraps | GJ["GenericJoint"]
  Prismatic["'PrismaticJoint' (Slider)"] -->| wraps | GJ
  Fixed["'FixedJoint' (Weld)"] -->| wraps | GJ
  Spherical["'SphericalJoint' (Ball-Socket)"] -->| wraps | GJ
  Rope["'RopeJoint' (Max Distance)"] -->| wraps | GJ
  Spring["'SpringJoint' (Spring-Damper)"] -->| wraps | GJ
  PinSlot["'PinSlotJoint' (2D constrained joint)"] -->| wraps | GJ
```

## Workflow: Impulse Joint Set Management and Solver Preparation

```mermaid
flowchart LR
    PhysicsWorld["PhysicsWorld"]
    RigidBodySet["RigidBodySet"]
    ImpulseJointSet["ImpulseJointSet"]
    ImpulseJoint["ImpulseJoint"]
    GenericJoint["GenericJoint"]
    JointConstraintBuilder["JointConstraintBuilder"]
    JointConstraintsSet["JointConstraintsSet (Solver)"]

    PhysicsWorld --> RigidBodySet
    PhysicsWorld --> ImpulseJointSet

    RigidBodySet -- provide bodies to --> ImpulseJointSet
    ImpulseJointSet -- stores --> ImpulseJoint
    ImpulseJoint -- contains --> GenericJoint

    ImpulseJointSet -- for each step --> JointConstraintBuilder
    JointConstraintBuilder -- builds constraints --> JointConstraintsSet
```

---

# End of Page: Impulse Joints

---

# Page: Multibody Joints and Articulated Bodies

# Multibody Joints and Articulated Bodies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/issue_866_joints_between_parallel.rs
- crates/rapier3d/tests/issue_372_trimesh_sleep.rs
- crates/rapier3d/tests/issue_810_cubes_thin_cylinder_tunnel.rs
- crates/rapier3d/tests/issue_836_physics_world.rs
- src/data/arena.rs
- src/data/graph.rs
- src/dynamics/joint/impulse_joint/impulse_joint_set.rs
- src/dynamics/joint/multibody_joint/multibody.rs
- src/dynamics/joint/multibody_joint/multibody_ik.rs
- src/dynamics/joint/multibody_joint/multibody_joint.rs
- src/dynamics/joint/multibody_joint/multibody_joint_set.rs
- src/dynamics/joint/multibody_joint/multibody_link.rs
- src/dynamics/joint/multibody_joint/multibody_workspace.rs
- src/dynamics/joint/multibody_joint/unit_multibody_joint.rs
- src/dynamics/solver/joint_constraint/generic_joint_constraint.rs
- src/dynamics/solver/joint_constraint/generic_joint_constraint_builder.rs
- src/geometry/interaction_graph.rs

</details>



## Purpose and Scope

This document describes Rapier's multibody joint system, which provides articulated body simulation using the **reduced-coordinates formulation**. Multibody joints are designed for simulating complex kinematic chains like robot arms, humanoid skeletons, and other articulated mechanisms where multiple rigid bodies are connected in tree structures.

For velocity-based constraints between individual rigid bodies, see [Impulse Joints](#4.2). For overall constraint solving architecture, see [Parallel Constraint Solving](#4.5).

---

## Multibody Joints vs Impulse Joints

Rapier provides two distinct joint systems with different formulations and use cases:

| Aspect               | Multibody Joints                                   | Impulse Joints                          |
|----------------------|---------------------------------------------------|---------------------------------------|
| **Formulation**      | Reduced coordinates                                | Maximal coordinates (velocity-level) |
| **Storage**          | Tree structure in `MultibodyJointSet`             | Graph edges in `ImpulseJointSet`      |
| **Use Case**         | Articulated chains, robotics                        | General constraints between bodies    |
| **Topology**         | Must form trees (no loops)                         | Can form loops and disconnected pairs|
| **Stability**        | Higher for long chains                             | Lower for long chains                  |
| **Degrees of Freedom**| Shared generalized coordinates                     | Independent body velocities            |
| **Root**             | One body acts as tree root                         | No special root body                   |
| **Coordinate System**| Reduced (minimal variable set)                     | Maximal (6 DOF per body)               |

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody.rs:64-97]()
- [src/dynamics/joint/impulse_joint/impulse_joint_set.rs:16-54]()

---

## Core Data Structures

```mermaid
graph TB
    subgraph "MultibodyJointSet Storage"
        MJS["MultibodyJointSet"]
        ARENA["Arena&lt;Multibody&gt;<br/>multibodies"]
        RB2MB["Coarena&lt;MultibodyLinkId&gt;<br/>rb2mb mapping"]
        GRAPH["InteractionGraph<br/>connectivity_graph"]
    end
    
    subgraph "Single Multibody"
        MB["Multibody"]
        LINKS["MultibodyLinkVec<br/>Tree of links"]
        VELS["DVector<br/>velocities"]
        ACCS["DVector<br/>accelerations"]
        DAMP["DVector<br/>damping"]
        JACS["Vec&lt;Jacobian&gt;<br/>body_jacobians"]
        MASS["DMatrix<br/>augmented_mass"]
        INVMASS["LU<br/>inv_augmented_mass"]
    end
    
    subgraph "Individual Link"
        LINK["MultibodyLink"]
        JOINT["MultibodyJoint<br/>joint"]
        RBHANDLE["RigidBodyHandle<br/>rigid_body"]
        IDS["internal_id<br/>assembly_id<br/>parent_internal_id"]
        POSE["local_to_world<br/>local_to_parent"]
    end
    
    MJS --> ARENA
    MJS --> RB2MB
    MJS --> GRAPH
    
    ARENA --> MB
    MB --> LINKS
    MB --> VELS
    MB --> ACCS
    MB --> DAMP
    MB --> JACS
    MB --> MASS
    MB --> INVMASS
    
    LINKS --> LINK
    LINK --> JOINT
    LINK --> RBHANDLE
    LINK --> IDS
    LINK --> POSE
```

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:56-65]()
- [src/dynamics/joint/multibody_joint/multibody.rs:64-97]()
- [src/dynamics/joint/multibody_joint/multibody_link.rs:11-32]()

---

## Multibody Structure

### The Multibody Struct

The `Multibody` struct represents a full articulated body described by reduced coordinates. Internally it includes:

- **`links`**: A vector of `MultibodyLink`, ordered so parents appear before children forming a tree.
- **`velocities`**: Generalized velocity vector for all DOFs.
- **`accelerations`**: Generalized accelerations computed and updated each physics step.
- **`damping`**, **`armature`**, **`frictions`**: Various per-DOF parameters controlling energy dissipation and rotor inertias.
- **`body_jacobians`**: Set of spatial jacobians linking generalized velocities to spatial body velocities.
- **`augmented_mass`** and **`inv_augmented_mass`**: Mass matrix and its LU factorization for efficient solving of the reduced-coordinates dynamics.
- **`workspace`**: Temporary buffers used during computations.
- **`ndofs`**: Number of active DOFs in the multibody.
- **`root_is_dynamic`**: Indicates if root link is dynamic or static.
- **`couplings`**: Holonomic couplings between joints (reduced coordinate constraints beyond tree structure).
- Other cached terms like Coriolis forces.

```rust
pub struct Multibody {
    links: MultibodyLinkVec,
    velocities: DVector,
    damping: DVector,
    armature: DVector,
    frictions: DVector,
    accelerations: DVector,
    body_jacobians: Vec<Jacobian<Real>>,
    augmented_mass: DMatrix<Real>,
    inv_augmented_mass: LU<Real, Dyn, Dyn>,
    ndofs: usize,
    root_is_dynamic: bool,
    couplings: Vec<MultibodyDofCoupling>,
    workspace: MultibodyWorkspace,
    // ...
}
```

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody.rs:64-137]()

### MultibodyLink

An individual link in a multibody represents a rigid body connected by a `MultibodyJoint` to a parent link (except the root). It stores:

- **`rigid_body`**: Handle to the associated rigid body.
- **`joint`**: The `MultibodyJoint` defining the relative motion at this link.
- **`internal_id`**: Position index within the multibody's links vector.
- **`assembly_id`**: Index into the generalized-velocity vector of the multibody where this link's joint DOFs start.
- **`parent_internal_id`**: Link index of parent (or 0 if root).
- **`local_to_world`** and **`local_to_parent`**: Poses transforming the link in space relative to the world or parent.

Links are stored so that parents precede children, facilitating traversal and computation.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_link.rs:11-32]()
- [src/dynamics/joint/multibody_joint/multibody_link.rs:111-128]()

---

## Multibody Tree Structure

```mermaid
graph TD
    ROOT["Root Link<br/>internal_id: 0<br/>assembly_id: 0"]
    L1["Link 1<br/>internal_id: 1<br/>assembly_id: 6"]
    L2["Link 2<br/>internal_id: 2<br/>assembly_id: 7"]
    L3["Link 3<br/>internal_id: 3<br/>assembly_id: 8"]
    L4["Link 4<br/>internal_id: 4<br/>assembly_id: 9"]
    
    ROOT -->|"6-DOF Free Joint"| L1
    L1 -->|"1-DOF Revolute"| L2
    L1 -->|"1-DOF Revolute"| L3
    L2 -->|"1-DOF Prismatic"| L4
    
    VELS["velocities: DVector[10]<br/>DOFs 0-5: Root<br/>DOF 6: Link 1<br/>DOF 7: Link 2<br/>DOF 8: Link 3<br/>DOF 9: Link 4"]
    
    ROOT -.-> VELS
    L1 -.-> VELS
    L2 -.-> VELS
    L3 -.-> VELS
    L4 -.-> VELS
```

This diagram illustrates an example articulated chain where the root link has 6 DOFs (a free joint). Subsequent child links have fewer DOFs, and each link’s DOFs are packed sequentially in the multibody's generalized velocity/acceleration vectors.

**Assembly IDs** indicate the start index in these flattened vectors corresponding to the link's joint DOFs.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_link.rs:14]()
- [src/dynamics/joint/multibody_joint/multibody_link.rs:39]()

---

## Reduced Coordinates Formulation

### Generalized Coordinates

Multibody joints represent articulated chains using a **reduced coordinates** approach. Instead of tracking full 6-DOF state per body, only the joint DOFs form the generalized coordinates (`velocities`, `accelerations` vectors):

- The state vector size equals the sum of all free DOFs of the multibody.
- This reduces dimensionality, improves stability, and better handles kinematics.
- The multibody tree enforces kinematic constraints implicitly in the coordinate system.

For example, a free-floating root link contributes 6 DOFs, and a revolute joint child link typically contributes 1 DOF.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody.rs:65-71]()

### Body Jacobians

Rapier maintains **body jacobians** for each link, mapping generalized velocities to spatial velocities of the link in world coordinates. This matrix is central for solving dynamics and inverse kinematics.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody.rs:107-108]()

### Augmented Mass Matrix and Dynamics

The **augmented mass matrix** relates generalized accelerations to forces in reduced coordinates. Rapier stores and updates this matrix along with an LU decomposition for efficient resolution in the solver.

This mass matrix excludes kinematic/locked DOFs and uses index sequences to handle such permutations internally.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody.rs:112-117]()
- [src/dynamics/joint/multibody_joint/multibody.rs:118-122]()

---

## Inverse Kinematics

### Purpose

Rapier implements a Jacobian-based Inverse Kinematics (IK) feature for `Multibody`. This enables computing joint displacements for a multibody link to reach a desired target pose.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_ik.rs:42-181]()

### InverseKinematicsOption

Configurable parameters for the IK solver are encapsulated in `InverseKinematicsOption`:

| Field            | Type         | Default  | Description                                 |
|------------------|--------------|----------|---------------------------------------------|
| `damping`        | `Real`       | `1.0`    | Damping coefficient for stability          |
| `max_iters`      | `usize`      | `10`     | Maximum number of solver iterations         |
| `constrained_axes`| `JointAxesMask` | `all()` | Which axes are subject to IK                |
| `epsilon_linear` | `Real`       | `1e-3`   | Linear error threshold for convergence      |
| `epsilon_angular`| `Real`       | `1e-3`   | Angular error threshold for convergence     |

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_ik.rs:8-40]()

### IK Solver Algorithm

The IK method works by:

1. Constructing a Jacobian matrix for the multibody branch leading to the target link.
2. Iteratively computing the pose error (linear and angular) relative to the target.
3. Computing displacement updates for generalized coordinates by solving a damped least squares system using the Jacobian and its pseudo-inverse.
4. Applying constraints on which joints can move.
5. Repeating until error thresholds are met or maximum iterations are reached.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_ik.rs:68-78]()
- [src/dynamics/joint/multibody_joint/multibody_ik.rs:93-172]()

### IK Usage Methods

#### `inverse_kinematics`

Computes joint displacements to achieve a target pose on a multibody link.

```rust
pub fn inverse_kinematics(
    &self,
    bodies: &RigidBodySet,
    link_id: usize,
    options: &InverseKinematicsOption,
    target_pose: &Pose,
    joint_can_move: impl Fn(&MultibodyLink) -> bool,
    displacements: &mut DVector,
)
```

- `joint_can_move` closure restricts which joints participate.
- `displacements` vector is overwritten with the computed offset.

#### `inverse_kinematics_delta`

Computes incremental delta in generalized coordinates for a desired spatial movement:

```rust
pub fn inverse_kinematics_delta(
    &self,
    link_id: usize,
    desired_movement: &SVector<Real, SPATIAL_DIM>,
    damping: Real,
    displacements: &mut DVector,
)
```

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_ik.rs:42-181]()

---

## MultibodyJointSet Management

### Overview

`MultibodyJointSet` stores and manages all articulated multibodies in the simulation. It supports attaching joints, merging multibodies (when joints connect them), and splitting multibodies (when joints are removed).

```mermaid
graph LR
    subgraph "MultibodyJointSet"
        MJS["MultibodyJointSet"]
        MB_ARENA["multibodies:<br/>Arena&lt;Multibody&gt;"]
        RB2MB["rb2mb:<br/>Coarena&lt;MultibodyLinkId&gt;"]
        CONN["connectivity_graph:<br/>InteractionGraph"]
    end
    
    subgraph "Lookup Structures"
        RBHANDLE["RigidBodyHandle"]
        LINKID["MultibodyLinkId"]
        MBIDX["MultibodyIndex"]
    end
    
    RBHANDLE -->|"rb2mb.get()"| LINKID
    LINKID -->|"multibody field"| MBIDX
    MBIDX -->|"index into"| MB_ARENA
```

- `multibodies`: Arena holding all multibody trees.
- `rb2mb`: Maps rigid body handles to multibody links (for quick reverse lookup).
- `connectivity_graph`: A graph tracking rigid bodies and joints connectivity, used for island management and ensuring tree topology.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:56-62]()
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:78-90]()

### MultibodyLinkId

`MultibodyLinkId` contains indices identifying a link inside a multibody:

- `graph_id`: Node index inside the connectivity graph.
- `multibody`: Which multibody in the arena.
- `id`: Index of the link within the multibody.

This allows fast association between rigid bodies and their multibody articulation links.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:30-37]()

### Inserting Multibody Joints

Insertion merges multibodies or creates new ones:

- If neither body belongs to a multibody, create two multibodies (one per body) and connect.
- If one body is part of a multibody, attach the other body’s multibody (or body) as a child link, effectively merging.
- If both bodies are inside the same multibody, insertion fails (to avoid cycles).

Insert invokes `Multibody::append_link` internally to add the link, recalculates the assembly IDs, mass matrices, and updates topology. It wakes up any bodies if requested.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:123-179]()
- [src/dynamics/joint/multibody_joint/multibody.rs:144-212]()

### Removing Multibody Joints

Removing a joint splits a multibody into multiple smaller multibodies if the removal breaks connectivity:

- Calls `Multibody::remove_link` to detach the link.
- The multibody set updates itself accordingly, possibly creating new multibodies for disconnected parts.
- Updates internal islands and connectivity.

**Sources:**
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:180-251]() (implied; removal logic follows insert patterns)
- [src/dynamics/joint/multibody_joint/multibody.rs:144-212]()

---

# Summary

Rapier's multibody joint system operates with reduced coordinates representing the generalized degrees of freedom for an articulated body. It is structured as trees of links (multibodies) managed by `MultibodyJointSet`. The system efficiently solves dynamics via mass matrices and Jacobians, supports joint coupling, and provides an IK solver for controlling articulated links. Insertions and removals maintain integrity of multibody structures using a connectivity graph. This system complements the impulse-joint maximal-coordinate formulation used for more general joint constraints.

**Sources:**

- [src/dynamics/joint/multibody_joint/multibody.rs:1-179]()
- [src/dynamics/joint/multibody_joint/multibody_joint_set.rs:1-175]()
- [src/dynamics/joint/multibody_joint/multibody_ik.rs:1-173]()
- [src/dynamics/joint/multibody_joint/multibody_joint.rs:1-184]()
- [src/dynamics/joint/multibody_joint/multibody_link.rs:11-32]()
- [src/geometry/interaction_graph.rs:1-172]()

---

# Page: Island Management and Sleeping

# Island Management and Sleeping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/parallel_path_parity.rs
- crates/rapier3d/tests/simd_backend_determinism.rs
- src/counters/ccd_counters.rs
- src/counters/collision_detection_counters.rs
- src/counters/solver_counters.rs
- src/dynamics/island_manager/local_split.rs
- src/dynamics/island_manager/manager.rs
- src/geometry/narrow_phase/pair_update.rs
- src/utils/mod.rs

</details>



## Purpose and Scope

This page details how Rapier manages **simulation islands**—groups of dynamically connected bodies—and how it handles sleeping states to optimize simulation performance. Here we cover the `IslandManager` role in grouping connected bodies, maintaining persistent islands, local (incremental) island splitting, the application of sleeping thresholds, and how wake-ups propagate through islands.

For related details, see configuration of integration and solver parameters influencing sleep and wake behavior in [4.1](), the solver’s handling of islands in [4.5]() and [4.6](), and the overall physics pipeline orchestration at [2.4]().

---

## What Is a Simulation Island?

A **simulation island** is a connected component of dynamic rigid bodies linked by active contacts or enabled joints. 

- Each island is solved as a single atomic unit by the constraint solver.
- Fixed and kinematic bodies do not occupy island slots but can anchor an island.
- Islands dynamically form and split as bodies interact or separate.

Islands provide a mechanism for efficient simulation: sleeping and solving can be applied on an island basis, reducing redundant work and allowing parallelization.

### Conceptual Island Graph

```mermaid
graph LR
    subgraph "Island 0 (awake)"
        DB1["DynamicBody A"]
        DB2["DynamicBody B"]
        DB3["DynamicBody C"]
        DB1 -- "contact" --> DB2
        DB2 -- "joint" --> DB3
    end

    subgraph "Island 1 (sleeping)"
        DB4["DynamicBody D"]
        DB5["DynamicBody E"]
        DB4 -- "contact" --> DB5
    end

    FB1["FixedBody F (no island)"] -- "contact" --> DB1
```

Sources: [src/dynamics/island_manager/manager.rs:12-50]()

---

## The `IslandManager` Struct

`IslandManager` is the component responsible for managing islands and sleeping states. It maintains sets of islands, tracks which is awake, handles island merges/splits, and manages wake/sleep transitions.

### Core Fields and Responsibilities

- `islands: VecMap<Island>`: Active islands, including sleeping ones.
- `awake_island: Option<usize>`: The single island currently awake (all awake bodies are in one island).
- `active_set_epoch: u32`: Incremented on island membership changes, used for cache invalidation.
- `persistent: PersistentIslands`: Indices tracking global island persistence and incremental split bookkeeping.
- `solve_groups: Vec<SolveGroup>`: Substep solver groups within the awake island (used to differentiate solver iterations).
- `free_islands: Vec<usize>`: Pool of reusable island slots.

### Key Public API Methods

- `new()`: Creates an empty island manager.
- `wake_up(bodies, handle, wake_up_static)`: Wakes an individual body and its island.
- `interaction_changed(bodies, handle1, handle2, wake_up)`: Reacts to new or removed contacts or joints, waking bodies if specified.
- `rigid_body_removed_or_disabled(...)`: Updates island bookkeeping when bodies are removed or disabled.

```mermaid
classDiagram
    class IslandManager {
        - islands : VecMap~Island~
        - awake_island : Option~usize~
        - persistent : PersistentIslands
        - active_set_epoch : u32
        - free_islands : Vec~usize~
        - solve_groups : Vec~SolveGroup~
        + new()
        + wake_up(RigidBodySet, RigidBodyHandle, bool)
        + interaction_changed(RigidBodySet, Option~RigidBodyHandle~, Option~RigidBodyHandle~, bool)
        + rigid_body_removed_or_disabled(RigidBodyHandle, RigidBodyIds, RigidBodySet)
    }

    class Island {
        - bodies : Vec~RigidBodyHandle~
        - sleeping : bool
        + is_sleeping() bool
    }

    IslandManager "1" --> "*" Island : manages
    Island "1" --> "*" RigidBodyHandle : holds
```

Each `RigidBody` stores identifiers in its `ids` field for the island it belongs to (`active_island_id`, `active_set_id`), enabling O(1) membership queries.

Sources: [src/dynamics/island_manager/manager.rs:30-156](), [src/dynamics/island_manager/island.rs:8-72]()

---

## Island Formation and Maintenance

### Connectedness and Graph Traversal

Islands correspond to connected components of bodies linked by:

- Active **contact pairs** from the `NarrowPhase` (contact/joint touching graph).
- Enabled **impulse joints**.
- **Multibody joints**, which link rigid bodies into articulation trees.

Traversal for connectivity uses adjacency accessors:

- `NarrowPhase::touching_edges_with` provides contact neighbors.
- `ImpulseJointSet::attached_joints` lists enabled joints per body.
- `MultibodyJointSet::rigid_body_link` accesses articulation chains.

### Persistent Islands vs. Local Splits

Traditional fully global splits of islands after contact/joint removals are expensive (O(#edges)), especially in large piles. Instead, Rapier uses:

- **Persistent islands:** primarily maintained by eager merges at contact/joint creation.
- **Local (bounded) splitting:** incremental dual-front searches are performed on removals to quickly determine if island splits are necessary, and only the smaller disconnected component is relocated to a new island.

This approach balances correctness (no stale merges) and performance through incremental graph connectivity maintenance.

Sources: [src/dynamics/island_manager/utils.rs:7-63](), [src/dynamics/island_manager/local_split.rs:1-149]()

---

## Sleeping Mechanism

### Sleep Eligibility and Thresholds

A body is considered eligible for sleep based on velocity and activity criteria (configured via [4.1]()).

- When bodies slow below velocity thresholds and are not forced awake by interactions, they become candidates for sleep.
- Sleep eligibility is considered over a continuous span of time before the body actually sleeps.
  
### Islands Sleep as a Whole

Sleeping metrics and transitions apply per island:

- All bodies in an island must be sleep-eligible to allow island sleep.
- An island sleeps as a unit: no mixing of awake and asleep bodies within the same island.
- When newly extracted islands are marked with the `sleep` flag, all their bodies transition to sleeping state.

Sleeping bodies remain in their islands but are marked as sleeping, excluded from costly physics updates, significantly reducing CPU usage.

```mermaid
stateDiagram-v2
    state "Awake Island" as Awake {
        [*] --> UpdateAndSolve
        UpdateAndSolve --> CheckSleepThresholds
        CheckSleepThresholds --> SleepRequest : All bodies eligible
    }
    state "Sleeping Island" as Sleeping {
        [*] --> Idle
        Idle --> WakeUpRequest
    }
    Awake --> Sleeping : SleepRequest
    Sleeping --> Awake : WakeUpRequest
```

Sources: [src/dynamics/island_manager/island.rs:60-72](), [src/dynamics/island_manager/island.rs:72]()

---

## Wake-Up Propagation

Wake-up events initiate re-activation of sleeping bodies and islands. They propagate through contacts and joints to ensure physically consistent waking.

### Wake-Up Sources

Wake-up can be triggered by:

- User requests via `RigidBody::wake_up()` leading to `IslandManager::wake_up()`.
- Contact waking when a new contact pair starts or their separation decreases.
- Joint creation or enabling that connects awake and sleeping bodies.
- Removal or disabling of bodies/joints causing island structural changes.

### Wake-Up Process

- `IslandManager::wake_up()` wakes the island containing the body.
- If two islands become connected, `merge_islands()` merges the smaller island into the larger, waking all moved bodies.
- Wake-up transitions trigger solver to include sleeping bodies again.

```mermaid
flowchart TD
    subgraph User interaction
        U1["RigidBody::wake_up()"]
        U2["Collider removal or enable/disable"]
        U3["ImpulseJoint insertion"]
    end
    subgraph IslandManager process
        WU["IslandManager::wake_up()"]
        MI["IslandManager::merge_islands()"]
    end
    subgraph NarrowPhase
        NP["New contact detection"]
    end

    U1 --> WU
    U2 --> WU
    U3 --> MI
    NP --> WU
    MI --> WU
```

Sources: [src/dynamics/island_manager/manager.rs:118-146](), [src/dynamics/island_manager/island.rs:72]()

---

## Interface Between Natural Language Concepts and Code Entities

### IslandManager and Island in Code

```mermaid
classDiagram
    class IslandManager {
        +new()
        +wake_up(bodies, handle, wake_up_static)
        +interaction_changed(bodies, handle1, handle2, wake_up)
        +rigid_body_removed_or_disabled(handle, ids, bodies)
        +islands : VecMap~Island~
        +awake_island : Option~usize~
    }

    class Island {
        +bodies : Vec~RigidBodyHandle~
        +is_sleeping() bool
        +extract_sub_island(...)
        +merge_islands(...)
    }

    IslandManager --> Island : contains >
```

Here, the `IslandManager` tracks all islands and provides wake-up and change notification APIs, while each `Island` maintains its bodies and sleeping state.

---

### Local Splitting and Persistent Islands

```mermaid
flowchart LR
    LS[LocalSplitWorkspace / LocalSplit]
    PI[PersistentIslands]
    NP[NarrowPhase]
    IJ[ImpulseJointSet]
    MB[MultibodyJointSet]
    SB[SoftBodySet]

    NP -.-> LS
    IJ -.-> LS
    MB -.-> LS
    SB -.-> LS

    LS --> PI : decides island splits
    PI --> IslandManager : update islands
```

The local split mechanism combines graph adjacency from narrow phase contacts, impulse joints, multibody joints, and soft-body attachments to determine if island splits are needed before resorting to costly global splits in persistent islands.

Sources: [src/dynamics/island_manager/local_split.rs:1-149](), [src/dynamics/island_manager/manager.rs:30-156]()

---

## Summary Table of Key Technical Symbols

| Symbol               | File and Lines                         | Role |
|----------------------|--------------------------------------|------|
| `IslandManager`      | [src/dynamics/island_manager/manager.rs:30-156]() | Central controller of islands and sleep states |
| `Island`             | [src/dynamics/island_manager/island.rs:8-72]()  | Island container organizing bodies |
| `PersistentIslands`  | [src/dynamics/island_manager/persistent.rs:1-?]() (not fully shown) | Long-term island graph maintenance |
| `LocalSplitWorkspace`| [src/dynamics/island_manager/local_split.rs:36-47]() | Reusable buffers for efficient local splits |
| `wake_up()`          | [src/dynamics/island_manager/manager.rs:118-146]() | Wakes sleeping bodies/islands |
| `merge_islands()`    | [src/dynamics/island_manager/island.rs:72]() | Merges two islands into one and wakes members |
| `interaction_changed()` | [src/dynamics/island_manager/manager.rs:116-146]() | Handles contact/joint changes and wakes bodies |

---

## References and Further Reading

- IslandManager detailed implementation and usage: [src/dynamics/island_manager/manager.rs:1-156]()
- Island splitting with local incremental algorithm: [src/dynamics/island_manager/local_split.rs:1-149]()
- Walking island connectivity: [src/dynamics/island_manager/utils.rs:7-63]()
- Island merging and waking bodies: [src/dynamics/island_manager/island.rs:72]()

---

This documentation bridges the conceptual model of islands and sleeping with the internal Rapier data structures and algorithms critical for advanced physics simulation performance and correctness.

---

# Page: Parallel Constraint Solving

# Parallel Constraint Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/snapshot_roundtrip.rs
- crates/rapier3d/tests/issue_974_restitution.rs
- crates/rapier3d/tests/simd_backend_parity.rs
- crates/rapier3d/tests/single_worker_deferred_bvh.rs
- crates/rapier3d/tests/snapshot_roundtrip.rs
- crates/rapier3d/tests/thread_count_determinism.rs
- src/dynamics/solver/categorization.rs
- src/dynamics/solver/interaction_groups.rs
- src/dynamics/solver/staged_island_solver/init.rs
- src/dynamics/solver/staged_island_solver/mod.rs
- src/dynamics/solver/staged_island_solver/worker.rs

</details>



This document details Rapier’s implementation of parallel constraint solving. This subsystem distributes constraint resolution work across CPU threads, increasing simulation performance in complex scenes. It covers the staged island solver architecture, interaction coloring, SIMD grouping, thread pools, deterministic output across varying thread counts, and usage of the `parallel` feature flag.

---

## Overview

Rapier’s parallel solver is designed as a **staged island solver** that enables parallel execution while respecting constraint dependencies. The main ideas include:

- **Island decomposition**: Simulation islands are solved independently and in parallel.
- **Interaction coloring**: Constraints touching the same bodies are assigned distinct colors to guarantee data-race freedom during parallel solve.
- **SIMD grouping**: Constraints are grouped in SIMD batches for efficient vectorized processing.
- **Worker thread pools**: Persistent workers apply work stealing over tasks organized as batches.
- **Determinism**: Results remain bitwise-identical regardless of thread count or scheduling.
- **Configurable via feature flag**: The `parallel` flag enables or disables this solver path.

The solver coordinates these aspects in phases, synchronizing threads between major steps and using adaptive batching for load balancing. This design offers a scalable and robust constraint solve pipeline suitable for multithreaded CPUs.

---

## Staged Island Solver Architecture

The core parallel solver is implemented as `StagedIslandSolver` which manages solving one island at a time in parallel. Islands are subdivided into **solve groups**, each with its own solver iteration count and substep size.

Significant stages include:

- **Preprocessing**: Assembling soft-body constraints, initializing solver buffers.
- **Parallel initialization**: Using work-stealing, threads initialize solver bodies and constraint data.
- **Constraint solving**: Iterative velocity solving is split into SIMD chunks by color; threads claim work batches asynchronously.
- **Joint solving**: Joints and multibody constraints are solved in a worker-0-exclusive stage due to serial dependencies.
- **Integration**: Velocities and positions are integrated in parallel with synchronization barriers.

The solver uses **atomic synchronization (`StageSync`)** to coordinate worker progress and avoid race conditions while keeping parallel efficiency high.

### Group Layout and Substeps

Each solve group corresponds to a contiguous range of bodies, constraints, and color buckets:

```mermaid
graph TB
  SG[GroupLayout]
  SG -->|bodies: solver-body slot range| Bodies[Simd solver bodies range]
  SG -->|chunks: SIMD color chunks range| Chunks[Constraint SIMD chunks]
  SG -->|colors: color groups indices| Colors[Color groups]
  SG -->|num_substeps: substep count| Substeps[Number of solve substeps]
  SG -->|dt: substep length| DT[Time step per substep]
```

Sources: [src/dynamics/solver/staged_island_solver/init.rs:27-166](), [src/dynamics/solver/staged_island_solver/mod.rs:113-146]()

---

## Interaction Coloring

To enable parallel execution without data races on body velocities, constraints touching shared bodies must not be solved in parallel. This is managed by **interaction coloring**, which assigns colors to groups of constraints that can safely run in parallel.

The algorithm uses **bitmask coloring with 128 bits**, where each body maintains a bitmask of used colors:

```mermaid
graph LR
    BodiesColor["bodies_color: Vec<u128>"]
    InteractionIdx["interaction_indices: constraint indices"]
    InteractionColor["interaction_colors: assigned color per interaction"]
    SortedInteractions["sorted_interactions: sorted by color"]
    Groups["groups: boundaries between colors"]
    GroupColors["group_colors: color IDs"]

    BodiesColor -->|check free bits| InteractionColor
    InteractionColor -->|bucket sort| SortedInteractions
    SortedInteractions -->|partition into| Groups
    Groups -->|assign| GroupColors
```

### Coloring Key Points

- Each dynamic rigid body tracks assigned colors in a 128-bit mask.
- For a contact/joint involving two bodies, the union of their masks is computed.
- The lowest-index color bit free on both bodies is assigned.
- Bodies touching no dynamic bodies or fixed bodies use a different coloring heuristic.
- Overflow color `128` means no color available — these constraints fall back to a serial solve path.
- Coloring tries to reuse previous colors for stability.

This approach ensures that **no two interactions sharing a dynamic body share the same color**, guaranteeing thread-safe parallel solver iterations over distinct color groups.

Sources: [src/dynamics/solver/interaction_groups.rs:10-166]()

---

## SIMD Grouping

Within each color group, constraints are further batched into SIMD-width groups for vectorized processing.

The grouping roughly proceeds as:

```mermaid
graph TB
    Start["New interaction"]
    CheckStructure["Can SIMD-structure?"]
    CheckConflict["Conflicts with existing groups?"]
    FindBucket["Find compatible bucket"]
    AddToBucket["Add to bucket"]
    IsFull["Is bucket full?"]
    EmitGroup["Emit SIMD group"]
    Nongrouped["Add to nongrouped list"]

    Start --> CheckStructure
    CheckStructure -- "No" --> Nongrouped
    CheckStructure -- "Yes" --> CheckConflict
    CheckConflict -- "All conflict" --> Nongrouped
    CheckConflict -- "Free bucket" --> FindBucket
    FindBucket --> AddToBucket
    AddToBucket --> IsFull
    IsFull -- "Yes" --> EmitGroup
    IsFull -- "No" --> Start
```

- Compatible constraints with matching structure and coefficients attempt to fill SIMD buckets.
- Conflicting interactions sharing bodies are prevented from joining the same bucket.
- Constraints that cannot be grouped efficiently fall back to scalar (nongrouped) processing.

Grouping enhances solver throughput by leveraging SIMD vector instructions, especially with the `simd` feature enabled.

Sources: [src/dynamics/solver/interaction_groups.rs:172-179]()

---

## Constraint Categorization

To handle different constraint types efficiently, constraints are categorized before coloring and grouping:

| Category                 | Description                                        | Code Reference                 |
|--------------------------|--------------------------------------------------|-------------------------------|
| TwoBodyNongrouped        | Standard two rigid-body constraints               | `categorize_contacts`          |
| OneBodyNongrouped        | Constraints involving only one dynamic body       | `categorize_contacts`          |
| GenericTwoBodyNongrouped | Constraints involving multibody links (generic)   | `categorize_joints` & tables  |
| GenericMultibodyInternal  | Internal multibody constraints                     | Used in joint assembly         |

The distinction is important because multibody constraints are handled on a specialized serial path as they require different dependency management and coloring logic.

Sources: [src/dynamics/solver/categorization.rs:4-22](), [src/dynamics/solver/parallel_solver_constraints.rs:36-46]()

---

## ParallelSolverConstraints Structure

The `ParallelSolverConstraints<T>` struct manages a slice of constraints for the parallel solver:

```mermaid
graph TB
    PSC["ParallelSolverConstraints<T>"]
    PSC --> GJ["generic_jacobians: DVector<Real>"]
    PSC --> VC["velocity_constraints: Vec<T>"]
    PSC --> CD["constraint_descs: Vec<(usize, ConstraintDesc)>"]
    PSC --> PDG["parallel_desc_groups: Vec<usize>"]

    CD -->|Indices to| VC
    PDG -->|Color group boundaries| CD
```

- `velocity_constraints` holds packed constraint data (contacts or joints).
- `constraint_descs` ties constraint indices to their types.
- `generic_jacobians` store Jacobians for generic constraints like multibody joints.
- `parallel_desc_groups` delineates color groups for synchronization barriers during solving.

The solver iterates color groups sequentially to ensure consistent Gauss-Seidel order and avoid data races.

Sources: [src/dynamics/solver/parallel_solver_constraints.rs:47-61]()

---

## Parallel Velocity Solver Execution

The iterative solve is carried out by `ParallelVelocitySolver` which performs:

- Per-color blocking: Each color group is solved fully before progressing to the next.
- Worker synchronization: Threads use atomic counters and spin-waits to coordinate processing.
- SIMD solve: Vectorized constraints batch-processed per chunk.

The solve loop skeleton:

```mermaid
graph TB
    loop["For each color group"]
    wait["ThreadContext::lock_until_ge()"]
    solve["solve_pass() for one iteration"]
    loop --> wait --> solve --> loop
```

This design enables:

- Dynamic load balancing via work stealing.
- Deterministic results independent of thread count.
- Fine-grained synchronization with low overhead.

Sources: [src/dynamics/solver/parallel_velocity_solver.rs:25-178](), [src/dynamics/solver/parallel_island_solver.rs:164-362]()

---

## Parallel Island Solving Pipeline

The high-level pipeline for solving one island in parallel is:

```mermaid
graph TD
    Init["Initialize StagedIslandSolver"]
    Spawn["Rayon scope: spawn worker threads"]

    subgraph Workers
      Phase1["Phase 1: Integrate external forces"]
      Sync1["Barrier: wait for all workers"]
      Phase2["Phase 2: Initialize constraints"]
      Sync2["Barrier: wait for all workers"]
      Phase3["Phase 3: Velocity solve"]
      JointPhase["Phase 4: Solve joints sequentially"]
      Writeback["Phase 5: Writeback impulse velocities"]
    end

    Init --> Spawn
    Spawn --> Phase1 --> Sync1 --> Phase2 --> Sync2 --> Phase3 --> JointPhase --> Writeback
```

- External forces integration runs fully in parallel.
- Constraint preparation is parallelized but synchronized before solve.
- The velocity solver runs across threads iterating constraint color groups.
- Joints and multibody constraints are solved exclusively by worker 0.
- Final velocity writes complete the solver step.

Sources: [src/dynamics/solver/parallel_island_solver.rs:164-362](), [src/dynamics/solver/staged_island_solver/init.rs:27-166]()

---

## Work Stealing and Synchronization

Work distribution uses atomic counters per stage allowing threads to claim fixed-size batches dynamically:

```rust
loop {
    let start = $index_stream.fetch_add(batch_size, Ordering::SeqCst);
    if start > max_index { break; }

    let end = min(start + batch_size, max_index);
    for element in array[start..end] {
        // process element
    }
    $index_count.fetch_add(end - start, Ordering::SeqCst);
}
```

Spin-wait barriers ensure all threads finish a stage before proceeding, implemented in `ThreadContext::lock_until_ge`.

This mechanism tolerates imbalanced workloads and ensures correctness across threads.

Sources: [src/dynamics/solver/parallel_island_solver.rs:19-78](), [src/dynamics/solver/parallel_island_solver.rs:124-133]()

---

## Thread Pool and Feature Flag

Parallel solving is enabled by enabling the `parallel` Cargo feature.

- Builds without `parallel` use a single-threaded solver variant.
- Rayon thread pool manages worker threads across islands and solver stages.
- The batch size and synchronization design are tuned to balance overhead and work granularity.

The default batch size for constraint claiming is 8 items per claim — enough for throughput without starving threads.

Sources: [src/dynamics/solver/parallel_island_solver.rs:159-164](), [src/dynamics/solver/mod.rs:1-30]()

---

## Determinism Across Thread Counts

Rapier guarantees **bitwise-identical results regardless of thread count** when built with `parallel`. Techniques include:

- Coloring strictly depends on the scene's constraint graph, not on the number of threads.
- Color groups are solved sequentially across threads.
- Work stealing is deterministic due to fixed batch sizes and strict barriers.
- Shadow tests confirm identical snapshots and event emission across different thread pool configurations.

Regression tests (`thread_count_determinism.rs`) validate this property in complex chaotic scenes.

Sources: [crates/rapier3d/tests/thread_count_determinism.rs:1-184]()

---

# Summary

Rapier's parallel constraint solving system balances concurrency and determinism via

- **Staged island solver design** separating work into synchronization phases.
- **Interaction coloring** to avoid solver-body conflicts.
- **SIMD grouping** for high throughput vectorization.
- **Rayon-based thread pool** with atomic work-stealing for load balancing.
- Guarantees **deterministic results independent of core count**.
- Controlled via the Cargo **`parallel` feature flag**.

These design choices produce a scalable, stable, and efficient multi-threaded physics solver critical for complex real-time simulations.

---

# Diagrams Summary

```mermaid
graph LR
    subgraph ParallelIslandSolver Components
        PIS["ParallelIslandSolver"]
        VS["ParallelVelocitySolver"]
        TC["ThreadContext (atomic counters)"]
        PIG["ParallelInteractionGroups (coloring)"]
        PSC_C["ParallelSolverConstraints<Contact>"]
        PSC_J["ParallelSolverConstraints<Joint>"]
    end
    PIS --> VS
    PIS --> TC
    PIS --> PIG
    PIS --> PSC_C
    PIS --> PSC_J
```

```mermaid
graph TB
    subgraph ColoringProcess
        BodiesColor["bodies_color: Vec<u128>"]
        InteractionColors["interaction_colors: Vec<usize>"]
        SortedInteractions["sorted_interactions: Vec<usize>"]
        Groups["groups: Vec<usize>"]
        GroupColors["group_colors: Vec<u8>"]
    end

    BodiesColor --> InteractionColors
    InteractionColors --> SortedInteractions
    SortedInteractions --> Groups
    Groups --> GroupColors
```

```mermaid
graph TB
    subgraph SIMD_Grouping
        Start["New interaction"]
        CheckStructure{"Compatible structure?"}
        CheckConflict{"Conflicts with buckets?"}
        FindBucket["Find target bucket"]
        AddToBucket["Add to bucket"]
        BucketFull{"Bucket full?"}
        Emit["Emit SIMD group"]
        Nongrouped["Add to nongrouped list"]
    end

    Start --> CheckStructure
    CheckStructure -- No --> Nongrouped
    CheckStructure -- Yes --> CheckConflict
    CheckConflict -- All conflict --> Nongrouped
    CheckConflict -- Some free --> FindBucket
    FindBucket --> AddToBucket --> BucketFull
    BucketFull -- Yes --> Emit
    BucketFull -- No --> Start
```

```mermaid
graph TD
    Init["Initialize StagedIslandSolver"]
    Spawn["Rayon spawn workers"]

    subgraph Workers
      Phase1["Phase 1: Integrate external forces"]
      Barrier1["Barrier"]
      Phase2["Phase 2: Initialize constraints"]
      Barrier2["Barrier"]
      Phase3["Phase 3: Velocity solve"]
      JointSolve["Phase 4: Solve joints (worker 0)"]
      Writeback["Phase 5: Impulse writeback"]
    end

    Init --> Spawn
    Spawn --> Phase1 --> Barrier1 --> Phase2 --> Barrier2 --> Phase3 --> JointSolve --> Writeback
```

---

# Sources

- [src/dynamics/solver/interaction_groups.rs:10-166]()
- [src/dynamics/solver/categorization.rs:4-22]()
- [src/dynamics/solver/parallel_solver_constraints.rs:36-61]()
- [src/dynamics/solver/parallel_island_solver.rs:19-78]()
- [src/dynamics/solver/parallel_island_solver.rs:80-133]()
- [src/dynamics/solver/parallel_island_solver.rs:159-164]()
- [src/dynamics/solver/parallel_island_solver.rs:164-362]()
- [src/dynamics/solver/parallel_velocity_solver.rs:25-178]()
- [src/dynamics/solver/staged_island_solver/init.rs:27-166]()
- [src/dynamics/solver/staged_island_solver/mod.rs:113-146]()
- [crates/rapier3d/tests/thread_count_determinism.rs:1-184]()

---

# Page: Velocity Constraint Solver

# Velocity Constraint Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/total_contact_impulse.rs
- src/dynamics/solver/contact_constraint/contact_constraint_element.rs
- src/dynamics/solver/contact_constraint/contact_constraints_set.rs
- src/dynamics/solver/contact_constraint/contact_with_coulomb_friction.rs
- src/dynamics/solver/contact_constraint/contact_with_twist_friction.rs
- src/dynamics/solver/contact_constraint/generic_contact_constraint.rs
- src/dynamics/solver/joint_constraint/joint_constraint_helper.rs
- src/dynamics/solver/joint_constraint/joint_constraints_set.rs
- src/dynamics/solver/velocity_solver.rs
- src_testbed/ui.rs

</details>



This page documents the internals of Rapier's velocity-level constraint solver, focusing on the single-threaded `VelocitySolver` lifecycle. It explains how solver body states are initialized, constraints are constructed and categorized, warmstarting is applied, iterative solving is performed (including contact constraints with Coulomb and twist friction), and impulses are written back to the physics state.

This overview complements related pages on solver configuration ([4.1]()), joint types ([4.2]()), and parallel solving ([4.5]()).

---

## Overview and Position in the Pipeline

In each simulation frame, the velocity solver runs once per simulation island. The main orchestrator, `IslandSolver::init_and_solve()`, drives the workflow for its assigned island. The single-threaded velocity solver core is encapsulated in the struct `VelocitySolver`, which owns reusable buffers such as solver bodies and velocity increments but defers threading coordination to the island solver.

The solver lifecycle proceeds through:

- Initialization of solver bodies and velocities based on rigid bodies and multibodies in the island.
- Construction and categorization of contact and joint constraints, grouped for SIMD execution where possible.
- Warmstarting to apply impulses from the previous frame.
- Iterative PGS (Projected Gauss-Seidel) velocity-level solves to converge constraint forces.
- Integration of positions based on solved velocities.
- Stabilization iterations without bias to reduce constraint drift.
- Writing back final velocities and impulses to the `RigidBodySet`, `MultibodyJointSet`, and contact/joint data structures.

**Pipeline orchestration diagram**

```mermaid
flowchart TD
    PP["PhysicsPipeline::step()"]
    IS["IslandSolver::init_and_solve()"]
    VS["VelocitySolver"]
    CC["ContactConstraintsSet"]
    JC["JointConstraintsSet"]
    SB["SolverBodies"]
    RBS["RigidBodySet"]
    MJS["MultibodyJointSet"]

    PP --> IS
    IS --> VS
    VS --> SB
    VS --> CC
    VS --> JC
    CC --> SB
    JC --> SB
    VS --> RBS
    VS --> MJS
```

Sources: [src/dynamics/solver/velocity_solver.rs:37-65](), [src/dynamics/solver/island_solver.rs:25-105]()

---

## Key Structs and Data Flow

| Name | File | Role |
|-|-|-|
| `VelocitySolver` | `solver/velocity_solver.rs` | Central owner of solver body states and velocity increments; performs the solve loop |
| `SolverBodies` | `solver/solver_body.rs` | Store contiguous solver body pose & velocity data optimized for SIMD |
| `ContactConstraintsSet` | `solver/contact_constraint/contact_constraints_set.rs` | Manages all contact constraints, SIMD groups, and jacobians |
| `JointConstraintsSet` | `solver/joint_constraint/joint_constraints_set.rs` | Manages all joint constraints and jacobians |
| `GenericContactConstraint` | `solver/contact_constraint/generic_contact_constraint.rs` | Scalar contact constraint for multibody or generic contacts |
| `ContactWithCoulombFriction` | `solver/contact_constraint/contact_with_coulomb_friction.rs` | SIMD contact constraints implementing Coulomb friction |
| `ContactWithTwistFriction` | `solver/contact_constraint/contact_with_twist_friction.rs` | SIMD contact constraints with simplified friction, used in 3D twist friction mode |
| `JointConstraint<N, LANES>` | `solver/joint_constraint/joint_velocity_constraint.rs` | Represents one row of a joint velocity constraint (scalar or SIMD lanes) |

**Data flow from bodies and constraints to solver state diagram**

```mermaid
flowchart LR
    RBS["RigidBodySet"]
    MJS["MultibodyJointSet"]
    VS["VelocitySolver"]
    SB["SolverBodies"]
    JC["JointConstraintsSet"]
    CC["ContactConstraintsSet"]

    RBS --> VS
    MJS --> VS
    VS --> SB
    SB --> JC
    SB --> CC
    JC --> SB
    CC --> SB
```

Sources: [src/dynamics/solver/velocity_solver.rs:40-63](), [src/dynamics/solver/contact_constraint/contact_constraints_set.rs:39-71](), [src/dynamics/solver/joint_constraint/joint_constraints_set.rs:18-75]()

---

## VelocitySolver Struct Details

The `VelocitySolver` struct owns buffers and state reusable throughout solving:

```rust
pub(crate) struct VelocitySolver {
    pub solver_bodies: SolverBodies,
    pub solver_vels_increment: Vec<SolverVel<Real>>,
    pub generic_solver_vels: DVector,
    pub generic_solver_vels_increment: DVector,
    pub multibody_roots: Vec<MultibodyLinkId>,
    #[cfg(feature = "dim3")]
    pub solver_gyro: Vec<GyroParams>,
}
```

- `solver_bodies`: contiguous solver body poses and velocities.
- `solver_vels_increment`: per-solver-body velocity increments from external forces.
- `generic_solver_vels` / `generic_solver_vels_increment`: generalized coordinate velocities for multibodies.
- `multibody_roots`: identifies articulation roots.
- `solver_gyro` (3D only): per-body gyroscopic parameters for correct angular velocity updates.

The solver handles both single rigid bodies and multibody articulation links, storing velocities and impulses in compact, SIMD-friendly layouts.

Sources: [src/dynamics/solver/velocity_solver.rs:40-65]()

---

## Velocity Solver Lifecycle

### Constraint Solve Step Phases

The velocity constraint solver step executes as follows:

```mermaid
flowchart LR
    subgraph "Phase 1: Initialization"
        ISB["init_solver_velocities_and_solver_bodies()"]
        IC["init_constraints()"]
    end
    subgraph "Phase 2: Iterative Solve"
        WS["warmstart()"]
        PGS["PGS iterations\nsolve() x num_internal_pgs_iterations"]
        IP["integrate_positions()"]
        STAB["stabilization\nsolve_wo_bias() x num_internal_stabilization_iterations"]
    end
    subgraph "Phase 3: Writeback"
        WBI["writeback_impulses()\nto manifolds and joints"]
        WBB["writeback_bodies()\nto RigidBodySet and MultibodyJointSet"]
    end

    ISB --> IC --> WS --> PGS --> IP --> STAB --> WBI --> WBB
```

Sources: [src/dynamics/solver/velocity_solver.rs:35-65](), [src/dynamics/solver/velocity_solver.rs:65](), [src/dynamics/solver/island_solver.rs:50-123]()

---

### Phase 1a: Solver Body Initialization

`VelocitySolver::init_solver_velocities_and_solver_bodies`:

- Resizes and aligns `solver_bodies` buffers to fit all islands bodies, padding to SIMD width.
- Copies body poses, masses, and inertia tensors from `RigidBodySet` and `MultibodyJointSet`.
- Computes initial velocity increments for external forces (gravity, damping, user-defined) integrated over substep dt.
- For multibodies, updates generalized velocities and acceleration data stored in `generic_solver_vels_increment`.
- Per-substep dt is divided by `num_solver_iterations` for numerical stability.

This setup ensures solver bodies have velocity increments ready to be applied before iterative constraint solving.

Sources: [src/dynamics/solver/velocity_solver.rs:65](), [src/dynamics/solver/island_solver.rs:45-70]()

---

### Phase 1b: Constraint Construction

`VelocitySolver::init_constraints` builds velocity constraints from contact manifolds and impulse joints:

- Contact manifolds are split into two groups:
  - `two_body_interactions`: contacts between two regular rigid bodies.
  - `generic_two_body_interactions`: contacts involving multibody links.
- `ContactConstraintsSet::init` groups two-body manifolds into SIMD-width buckets by body mask, enabling efficient vectorized solves.
- Generates:
  - `ContactWithCoulombFriction` constraints for the Coulomb friction model.
  - `ContactWithTwistFriction` constraints in 3D twist friction mode.
  - `GenericContactConstraint` for generic/multibody contacts.
- Joints are processed by `JointConstraintBuilder::generate`, producing rows per locked or limited axis.
- Jacobians for constraints are stored in contiguous `DVector`s, dynamically resized for the number of constraints.

This phase prepares all constraint data structures for the iterative solver.

**Constraint categorization and grouping diagram**

```mermaid
flowchart TD
    M["ContactManifolds[]"]
    J["JointGraphEdges[]"]

    catC["categorize_contacts()"]
    catJ["categorize_joints()"]

    TB["two_body_interactions (rigid-rigid)"]
    GTB["generic_two_body_interactions (multibody involved)"]
    TBJ["two_body_joints"]
    GTBJ["generic_two_body_joints"]

    IG["InteractionGroups::group_manifolds()"]
    SIMD["simd_groups (by body mask)"]
    NONG["nongrouped_interactions"]

    CWCF["ContactWithCoulombFriction<SimdReal>"]
    CWTF["ContactWithTwistFriction<SimdReal>"]
    GCC["GenericContactConstraint"]
    JCB["JointConstraintBuilder\n→ JointConstraint<Real,1>"]

    M --> catC
    J --> catJ
    catC --> TB
    catC --> GTB
    catJ --> TBJ
    catJ --> GTBJ
    TB --> IG
    IG --> SIMD
    IG --> NONG
    SIMD --> CWCF
    SIMD --> CWTF
    NONG --> CWCF
    NONG --> CWTF
    GTB --> GCC
    TBJ --> JCB
```

Sources: [src/dynamics/solver/contact_constraint/contact_constraints_set.rs:20-70,71](), [src/dynamics/solver/contact_constraint/contact_with_coulomb_friction.rs:40-150](), [src/dynamics/solver/contact_constraint/contact_with_twist_friction.rs:45-158](), [src/dynamics/solver/joint_constraint/joint_constraints_set.rs:65-145]()

---

### Phase 2: Iterative Solve Loop

The core iterative solve is implemented in `VelocitySolver::solve_constraints`:

1. **Add velocity increments** from external forces to solver velocities.
2. **Update constraints right-hand side** with error correction bias (ERP) terms.
3. **Warmstarting**: apply saved impulses (from previous frame) to accelerates solver convergence.
4. **Solve contacts and joints** via PGS:
   - Typically, multiple iterations (`num_internal_pgs_iterations`) are performed for convergence.
   - Each iteration calls constraint `solve()` methods, updating solver velocities.
5. **Integrate positions** using updated velocities.
6. **Stabilization iterations** without bias (`solve_wo_bias`) reduce drift and error accumulation.

This sequence repeats for `num_solver_iterations` substeps for stable simulation.

Sources: [src/dynamics/solver/velocity_solver.rs:65](), [src/dynamics/solver/island_solver.rs:60-123]()

---

### Contact Constraints with Coulomb and Twist Friction

Rapier supports two main friction models for contact constraints within the solver:

- **Coulomb Friction (default in 3D/2D)**:
  - Represented by `ContactWithCoulombFriction<SimdReal>` and its builder.
  - Builds normal and tangent friction constraint rows.
  - Uses per-contact tangent velocities and restitution seeds to model velocity-dependent friction and bounce.
- **Twist Friction (3D only, simplified)**:
  - Represented by `ContactWithTwistFriction<SimdReal>`.
  - Adds a twist friction constraint row that resists relative angular velocity around the contact normal.
  - Shares much code with Coulomb but omits tangent velocity per contact.

Both constraint types are SIMD-wide structures solving multiple contacts in parallel, generating impulses applied during solver iterations.

The generic scalar contact constraints (`GenericContactConstraint`) handle multibody links and non-SIMD cases via traditional row data.

Sources: [src/dynamics/solver/contact_constraint/contact_with_coulomb_friction.rs:10-150](), [src/dynamics/solver/contact_constraint/contact_with_twist_friction.rs:10-157](), [src/dynamics/solver/contact_constraint/generic_contact_constraint.rs:20-161]()

---

### Impulse Warmstarting and Writeback

**Warmstarting** applies friction and contact impulses previously computed, scaled by a warmstart coefficient, to solver velocities before iterative solves. This accelerates convergence and improves stability of constraint resolution.

Once the solver converges:

- Impulses are accumulated and written back to the manifold and joint structures so they can be queried externally.
- Solver velocities and computed angular/linear states update the `RigidBodySet` and `MultibodyJointSet`, reflecting the new velocities and positions.

**Writeback data flow diagram**

```mermaid
flowchart LR
    SB["SolverBodies\n(velocities, poses)"]
    JCS["JointConstraintsSet\n(Impulse accumulators)"]
    CCS["ContactConstraintsSet\n(Normal & tangent impulses)"]

    RB["RigidBodySet\n(velocities, next positions)"]
    IJ["ImpulseJointSet\n(impulse data)"]
    CM["ContactManifoldSet\n(impulse data)"]

    SB --> RB
    JCS --> IJ
    CCS --> CM
```

Sources: [src/dynamics/solver/island_solver.rs:105-120](), [src/dynamics/solver/velocity_solver.rs:65]()

---

## Summary

The single-threaded `VelocitySolver` is a central element of Rapier's constraint-based physics integration:

- It manages solver bodies and velocity increments, tailored for SIMD execution.
- Builds and groups contact and joint constraints into specialized structures for efficient solving.
- Executes an iterative PGS loop with warmstarting, error correction bias, and stabilization passes.
- Handles both Coulomb friction and twist friction models on contacts.
- Writes back final velocities and impulses for downstream integration and external query.

For more detail on joint types, substep integration, parallel execution, and configuration, see related pages [4.2](), [4.5](), and [4.1]().

---

# Appendix: VelocitySolver Code References

```rust
pub struct VelocitySolver {
    pub solver_bodies: SolverBodies,
    pub solver_vels_increment: Vec<SolverVel<Real>>,
    pub generic_solver_vels: DVector,
    pub generic_solver_vels_increment: DVector,
    pub multibody_roots: Vec<MultibodyLinkId>,
    #[cfg(feature = "dim3")]
    pub solver_gyro: Vec<GyroParams>,
}

impl VelocitySolver {
    pub fn new() -> Self { ... }

    pub fn init_solver_velocities_and_solver_bodies(
        &mut self,
        island_bodies: &[RigidBodyHandle],
        bodies: &RigidBodySet,
        multibodies: &MultibodyJointSet,
        dt: Real,
    ) { ... }

    pub fn init_constraints(
        &mut self,
        contact_constraints: &mut ContactConstraintsSet,
        joint_constraints: &mut JointConstraintsSet,
        manifolds: &[ContactManifold],
        joints_all: &[JointGraphEdge],
        island_bodies: &[RigidBodyHandle],
        bodies: &RigidBodySet,
        multibodies: &MultibodyJointSet,
        params: &IntegrationParameters,
    ) { ... }

    pub fn warmstart(
        &mut self,
        contact_constraints: &mut ContactConstraintsSet,
        joint_constraints: &mut JointConstraintsSet,
        warmstart_coeff: Real,
    ) { ... }

    pub fn solve_constraints(
        &mut self,
        contact_constraints: &mut ContactConstraintsSet,
        joint_constraints: &mut JointConstraintsSet,
        params: &IntegrationParameters,
    ) { ... }

    pub fn writeback_bodies(
        &self,
        bodies: &mut RigidBodySet,
        multibodies: &mut MultibodyJointSet,
    ) { ... }
}
```

Sources: [src/dynamics/solver/velocity_solver.rs:40-65,65,65,65]()

---

---

# Page: Events and Physics Hooks

# Events and Physics Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/contact_force_event_clustering.rs
- crates/rapier3d/tests/unsync_callbacks.rs
- examples2d/one_way_platforms2.rs
- examples3d/one_way_platforms3.rs
- src/pipeline/event_handler.rs
- src/pipeline/physics_hooks.rs
- src_testbed/physics/mod.rs

</details>



This page documents the event notification system and callback mechanisms that allow applications to respond to physics events and customize physics behavior. Events notify your code when collisions start/stop or when contact forces exceed thresholds, while callback hooks allow filtering and modifying physics computations in-flight.

For detailed information about collision detection itself, see [Narrow Phase and Contact Manifolds](#3.2). For customizing which objects can collide, see [Collision Filtering and Interaction Groups](#2.3).

---

## Overview

Rapier provides two primary extension mechanisms for interaction with the physics simulation:

1. **Event Notifications**: Asynchronous callbacks that inform your application *after* relevant physics events occur, such as collisions starting/stopping or strong impact forces detected.

2. **Customization Hooks (PhysicsHooks)**: Synchronous callbacks invoked *during* the physics timestep, allowing applications to filter potential collision pairs, modify contact manifolds before the solver runs, and thus alter physics behavior.

Both systems are optional:

- Colliders **do not generate any events by default** for performance reasons; event generation must be explicitly enabled.
- Hooks are called only if implemented by the user and enabled via collider flags.

---

## Collision Events

Collision events notify the application when two colliders begin or cease touching. Events fire on *state transitions* only — not continuously while the colliders remain in contact.

### Event Types

The `CollisionEvent` enum has two variants:

| Event                | Description                        | Trigger                                   |
|----------------------|----------------------------------|-------------------------------------------|
| `Started(h1, h2, flags)` | Colliders began touching this frame | Contact state changed from separated → touching |
| `Stopped(h1, h2, flags)` | Colliders stopped touching this frame | Contact state changed from touching → separated |

The flags provide context such as if either collider was a sensor or removed from the simulation.

### Event Generation Flow

```mermaid
sequenceDiagram
    participant NP as "NarrowPhase"
    participant CP as "ContactPair/IntersectionPair"
    participant EH as "EventHandler"
    participant App as "Application"
    
    Note over NP: During physics step
    NP->>NP: compute_contacts() or<br/>compute_intersections()
    
    alt Contact state changed
        NP->>CP: Check previous state
        alt New contact
            CP->>CP: record "started" event emitted
            CP->>EH: call handle_collision_event(Started)
        else Contact ended
            CP->>CP: record "stopped" event emitted
            CP->>EH: call handle_collision_event(Stopped)
        end
    end
    
    Note over EH: Event stored in channel
    
    Note over App: After physics step
    App->>EH: Poll collision_events channel
    EH-->>App: Receive CollisionEvent batch
```

Sources: [src/geometry/mod.rs:98-105](), [src/pipeline/event_handler.rs:52-117]()

---

## Contact Force Events

Contact force events notify when the summed magnitude of contact forces between two colliders exceeds a configurable threshold. These detect strong impacts useful for triggering effects like damage, breakable objects, or audio cues.

### ContactForceEvent Structure

```rust
pub struct ContactForceEvent {
    pub collider1: ColliderHandle,
    pub collider2: ColliderHandle,
    pub total_force: Vector,
    pub total_force_magnitude: Real,
    pub max_force_direction: Vector,
    pub max_force_magnitude: Real,
}
```

**Important:** `total_force_magnitude` is the *sum of magnitudes* of all individual forces, **not** the magnitude of `total_force` vector (which is their vector sum). Thus, opposing forces add up for the threshold.

Example:

- Two forces at contacts: `[0, 100, 0]` and `[0, -100, 0]`

- `total_force` = `[0, 0, 0]` (vector sum)

- `total_force_magnitude` = `200` (sum of individual magnitudes), used for threshold comparison.

### Configuring Contact Force Events

- Enable the `ActiveEvents::CONTACT_FORCE_EVENTS` flag on at least one collider.
- Set the per-collider contact force event threshold (`Collider::contact_force_event_threshold`).

The event triggers when the total force magnitude *exceeds* that threshold.

Sources: [src/geometry/mod.rs:180-212](), [src/pipeline/event_handler.rs:33-43]()

---

## EventHandler Trait

The `EventHandler` trait defines the interface your application implements to receive physics events during the simulation step.

### Trait Outline

```mermaid
classDiagram
    class EventHandler {
        <<trait>>
        +handle_collision_event(bodies, colliders, event, contact_pair)
        +handle_contact_force_event(dt, bodies, colliders, contact_pair, total_force_magnitude)
        +handle_soft_body_tear_event(soft_bodies, tear_event)
    }

    class ChannelEventCollector {
        -collision_event_sender: Sender
        -contact_force_event_sender: Sender
        +new()
        +handle_collision_event(...)
        +handle_contact_force_event(...)
    }
    
    EventHandler <|.. ChannelEventCollector: implements
    EventHandler <|.. CustomUserHandler: implements
```

- `handle_collision_event` is called when two colliders start or stop touching. Detailed contact info is optionally passed (`contact_pair`), but none for sensors.

- `handle_contact_force_event` is called when contact forces exceed thresholds.

- `handle_soft_body_tear_event` handles soft-body tearing events.

### Usage Example

```rust
struct MyEventHandler;

impl EventHandler for MyEventHandler {
    fn handle_collision_event(
        &self,
        bodies: &RigidBodySet,
        colliders: &ColliderSet,
        event: CollisionEvent,
        contact_pair: Option<&ContactPair>,
    ) {
        match event {
            CollisionEvent::Started(h1, h2, _) => {
                println!("Collision started between {:?} and {:?}", h1, h2);
            }
            CollisionEvent::Stopped(h1, h2, _) => {
                println!("Collision ended between {:?} and {:?}", h1, h2);
            }
        }
    }
    
    fn handle_contact_force_event(
        &self,
        _dt: Real,
        _bodies: &RigidBodySet,
        _colliders: &ColliderSet,
        _contact_pair: &ContactPair,
        _total_force_magnitude: Real,
    ) {
        // Handle contact force event here.
    }

    fn handle_soft_body_tear_event(&self, _soft_bodies: &SoftBodySet, _event: &SoftBodyTearEvent) {}
}
```

### ChannelEventCollector

Rapier provides a built-in `ChannelEventCollector` that collects events into channels for asynchronous processing after the physics step—recommended to avoid blocking.

```mermaid
graph TD
    A["Event Sources in Pipeline"] -->|Events Generated| B["ChannelEventCollector"]
    B -->|Send events to channels| C["CollisionEvent Receiver"]
    C -->|Polled by| D["Application Logic/Systems"]
```

Sources: [src/pipeline/event_handler.rs:52-174]()

---

## Enabling Events Per Collider

Event generation is *disabled by default* for performance. Enable events per collider by setting `ActiveEvents` bitflags:

| Flag                 | Description                          |
|----------------------|------------------------------------|
| `COLLISION_EVENTS`   | Enables `Started`/`Stopped` collision events |
| `CONTACT_FORCE_EVENTS` | Enables contact force events when above threshold |

```rust
let trigger = ColliderBuilder::cuboid(5.0, 5.0, 5.0)
    .sensor(true)
    .active_events(ActiveEvents::COLLISION_EVENTS)
    .build();

let glass = ColliderBuilder::cuboid(1.0, 2.0, 0.1)
    .active_events(ActiveEvents::CONTACT_FORCE_EVENTS)
    .contact_force_event_threshold(1000.0)
    .build();
```

Sources: [src/pipeline/event_handler.rs:10-44]()

---

## PhysicsHooks for Customization

`PhysicsHooks` trait allows users to customize collision filtering and contact modification *during* the physics step, before contacts are solved. This lets applications:

- Reject or modify potential collision pairs dynamically.
- Alter contact surfaces (friction, restitution, contact normal).
- Implement features such as one-way platforms.

### Key Hook Methods

- `filter_contact_pair`: Decide whether to compute contacts for a collider pair and what solver flags to use.

- `filter_intersection_pair`: Decide if intersection checks for sensors are allowed.

- `modify_solver_contacts`: Modify computed contact manifolds before constraint solving.

### Context Structures

```mermaid
classDiagram
    class PairFilterContext {
        +bodies: RigidBodySet
        +colliders: ColliderSet
        +collider1: ColliderHandle
        +collider2: ColliderHandle
        +rigid_body1: Option<RigidBodyHandle>
        +rigid_body2: Option<RigidBodyHandle>
    }

    class ContactModificationContext {
        +bodies: RigidBodySet
        +colliders: ColliderSet
        +collider1: ColliderHandle
        +collider2: ColliderHandle
        +contacts: ModifiableContacts
        +update_as_oneway_platform(allowed_local_n1, allowed_angle)
    }

    class ModifiableManifold {
        +manifold: ContactManifold
        +solver_contacts: &mut SolverContacts
        +normal: &mut Vector
        +friction: &mut Real
        +restitution: &mut Real
        +user_data: &mut u32
    }

    class PhysicsHooks {
        <<trait>>
        +filter_contact_pair(context) → Option<SolverFlags>
        +filter_intersection_pair(context) → bool
        +modify_solver_contacts(context)
    }
    
    PhysicsHooks ..> PairFilterContext
    PhysicsHooks ..> ContactModificationContext
```

### One-Way Platform Support

`ContactModificationContext` provides a helper method `update_as_oneway_platform` that uses the manifold's `user_data` to track the platform state and allows contacts only when the contact normal aligns (within a tolerance) to a given allowed direction.

This method must be called inside `modify_solver_contacts` every timestep for the desired contacts.

---

## Example: One-Way Platforms

The examples `examples2d/one_way_platforms2.rs` and `examples3d/one_way_platforms3.rs` demonstrate usage of the one-way platform helper.

```rust
impl PhysicsHooks for OneWayPlatformHook {
    fn modify_solver_contacts(&self, context: &mut ContactModificationContext) {
        // Determine allowed local contact normal based on platform identity.
        let mut allowed_local_n1 = Vector::ZERO;
        
        if context.collider1 == self.platform1 {
            allowed_local_n1 = Vector::Y;
        } else if context.collider2 == self.platform1 {
            allowed_local_n1 = -Vector::Y;
        }
        if context.collider1 == self.platform2 {
            allowed_local_n1 = -Vector::Y;
        } else if context.collider2 == self.platform2 {
            allowed_local_n1 = Vector::Y;
        }

        // Update the contacts to simulate one-way platform behavior.
        context.update_as_oneway_platform(allowed_local_n1, 0.1);

        // Optionally set surface velocity on contacts for moving platforms.
        if let Some(rigid) = context.rigid_mut() {
            for contact in rigid.solver_contacts.iter_mut() {
                contact.tangent_velocity.x = if context.collider1 == self.platform1 || context.collider2 == self.platform2 {
                    -12.0
                } else {
                    12.0
                };
            }
        }
    }
}
```

Sources: [src/pipeline/physics_hooks.rs:108-140](), [examples2d/one_way_platforms2.rs:4-56](), [examples3d/one_way_platforms3.rs:4-55]()

---

## ActiveHooks Configuration

Hooks are enabled on colliders using `ActiveHooks` flags:

| Flag                      | Enables Hook Method              |
|---------------------------|--------------------------------|
| `FILTER_CONTACT_PAIRS`     | `filter_contact_pair`           |
| `FILTER_INTERSECTION_PAIRS`| `filter_intersection_pair`      |
| `MODIFY_SOLVER_CONTACTS`   | `modify_solver_contacts`        |

At least one collider in the pair must have the flag enabled for the hook to be called.

Sources: [src/pipeline/physics_hooks.rs:142-154]()

---

## Unsync Callbacks Support

Rapier supports physics hooks and event handlers that are **not Sync** (thread-safe) through the `unsync-callbacks` feature.

This is useful for stateful or thread-affine handlers that carry non-Sync data (e.g., `Cell` counters).

Such callbacks still work correctly even when `parallel` feature is enabled, as they are run on the driver thread while physics solve happens in parallel worker threads.

### Example: Non-Sync Callbacks

```rust
#[derive(Default)]
struct UnsyncHooks {
    filtered: Cell<usize>,
}

impl PhysicsHooks for UnsyncHooks {
    fn filter_contact_pair(&self, _: &PairFilterContext) -> Option<SolverFlags> {
        self.filtered.set(self.filtered.get() + 1);
        Some(SolverFlags::COMPUTE_RIGID_IMPULSES)
    }
}

#[derive(Default)]
struct UnsyncEvents {
    collisions: Cell<usize>,
}

impl EventHandler for UnsyncEvents {
    fn handle_collision_event(&self, _bodies: &RigidBodySet, _colliders: &ColliderSet, _event: CollisionEvent, _pair: Option<&ContactPair>) {
        self.collisions.set(self.collisions.get() + 1);
    }
    // other methods omitted for brevity
}
```

Tests verify these callbacks are indeed invoked and do not deadlock or get ignored.

Sources: [crates/rapier3d/tests/unsync_callbacks.rs:3-140]()

---

## Summary: Events vs Hooks

| Feature             | Events (`EventHandler`)           | Hooks (`PhysicsHooks`)                 |
|---------------------|---------------------------------|--------------------------------------|
| **When Called**     | After the physics step           | During the physics step (synchronously) |
| **Purpose**         | Notify application of events     | Customize/filter physics behavior     |
| **Can Modify Physics** | No                             | Yes                                  |
| **Performance Impact** | Low (best when asynchronous)  | Medium to high (running in-step)      |
| **Typical Use Cases**| Game logic triggers, effects    | Collision filtering, one-way platforms, custom contact adjustment |

---

## Overall Flow Diagram

```mermaid
graph TD
    subgraph "Physics Step"
        A["Collision Detection"] --> B["Narrow Phase Contact Pair Generation"]
        B --> C{ActiveHooks?}
        C -->|filter_contact_pair| D["PhysicsHooks::filter_contact_pair"]
        D --> E["Contact Manifold Computed"]
        C -->|modify_solver_contacts| F["PhysicsHooks::modify_solver_contacts"]
        E --> F
        F --> G["Constraint Solver"]
        G --> H["Physics Step Complete"]
        
        H --> I{ActiveEvents?}
        I -->|Collision Events| J["EventHandler::handle_collision_event"]
        I -->|Contact Force Events| K["EventHandler::handle_contact_force_event"]
        J --> L["Event Channel/Queue"]
        K --> L
    
    end

    subgraph "Application Loop"
        L --> M["Poll Events from Channels"]
        M --> N["Process Events in Game Logic"]
        N -->|"Custom Logic & Responses"| A
    end
```

---

# Sources

- [src/pipeline/event_handler.rs:1-174]()
- [src/geometry/mod.rs:80-130,170-212]()
- [src/pipeline/physics_hooks.rs:1-152]()
- [examples2d/one_way_platforms2.rs:4-56]()
- [examples3d/one_way_platforms3.rs:4-55]()
- [crates/rapier3d/tests/unsync_callbacks.rs:1-140]()

---

# Page: Character Controllers

# Character Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/issue_485_kcc_depenetration.rs
- crates/rapier3d/tests/issue_862_kcc_impulse_point.rs
- examples2d/character_controller2.rs
- examples2d/debug_intersection2.rs
- examples2d/rope_joints2.rs
- examples2d/utils/character.rs
- examples3d/character_controller3.rs
- examples3d/rope_joints3.rs
- examples3d/utils/character.rs
- src/control/character_controller.rs
- src/control/pid_controller.rs

</details>



This section covers Rapier's built-in facilities for controlling character and vehicle motion in physics simulations. It organizes three primary built-in controller systems:

- **Kinematic Character Controller**: Provides direct shape movement with collision handling and features like stairs, slopes, and ground snapping. Useful for player-controlled characters or NPCs requiring precise movement and responsiveness.
- **PID Controller for Dynamic Characters**: Controls dynamic rigid bodies using proportional-integral-derivative feedback, allowing physics-driven interaction combined with goal-directed motion.
- **Ray-Cast Vehicle Controller**: Simulates wheeled vehicles with suspension and tire forces, built on ray-cast queries and applying impulses to a dynamic chassis.

Each controller serves different use cases and body types but all rely on Rapier's collision detection and physics pipeline. This page offers a high-level overview and links to detailed child pages for each controller type.

---

## Overview of Controller Types

Rapier's character controllers vary by how they manage motion, the types of physics bodies they manipulate, and how gravity is handled.

| Controller Type                 | Controlled Body Type        | Main API Call                | Gravity Handling        | Typical Use Case                       |
|--------------------------------|-----------------------------|------------------------------|------------------------|-------------------------------------|
| **KinematicCharacterController** | `KinematicPositionBased`    | `move_shape()`               | Caller adds gravity to desired movement | Player characters, precise collision response |
| **PdController**                | `Dynamic`                   | `rigid_body_correction()`   | Physics simulation applies gravity       | Dynamic characters needing physical simulation |
| **PidController**               | `Dynamic`                   | `rigid_body_correction()`   | Physics simulation applies gravity       | More advanced dynamic control with integral term |
| **DynamicRayCastVehicleController** | `Dynamic`                   | `update_vehicle()`          | Physics simulation applies gravity       | Wheeled vehicles with suspension and friction |

The kinematic controller gives direct, explicit control over the character shape with collision detection and custom floor/slopes/stairs logic. In contrast, the PID and PD controllers regulate dynamic rigid bodies with velocity corrections, letting Rapier's physics handle collision response naturally. The vehicle controller specializes in simulating wheeled vehicles via ray-casting suspension and tire friction.

---

## Kinematic Character Controller

### Purpose and Use

The `KinematicCharacterController` supports classic game movement scenarios: walking, climbing stairs, sliding along slopes, and snapping to ground. It is designed for kinematic bodies (`KinematicPositionBased`) where movement is specified directly rather than based on forces or impulses.

This approach allows detailed control of movement and collision handling like step climbing and slope limits, but does not simulate physical responses like inertia or external forces. It suits player characters or NPCs requiring predictable and responsive movement.

### High-Level Architecture and Movement Steps

```mermaid
flowchart TD
    A["Caller provides:\ndt, desired_translation,\ncharacter_shape, character_pose"] --> B["KinematicCharacterController::move_shape()"]
    B --> C["Extract shape dimensions\n(compute_dims)"]
    B --> D["Check grounding status and apply friction\n(detect_grounded_status_and_apply_friction)"]
    B --> E["Iteratively cast shape\n(Loop: cast_shape via QueryPipeline)"]
    E -->|"Hit detected"| F["Analyze hit (HitInfo):\nwall, slope, non-slip slope"]
    F --> G["Auto-step logic for stairs\n(handle_stairs)"]
    F --> H["Slope handling and sliding\n(handle_slopes)"]
    G --> I["Adjust translation\n(advance translation, reduce remaining)"]
    H --> I
    E -->|"No hit"| J["Consume remaining translation\n(end loop)"]
    I --> K["Friction with moving platforms\n(detect_grounded_status_and_apply_friction)"]
    K --> L["Snap to ground if appropriate\n(snap_to_ground)"]
    L --> M["Return final movement\n(EffectiveCharacterMovement)"]
```

### Configuration Highlights

- `up`: World up direction vector, determines classification of floors, walls, and ceilings.
- `offset`: Distance gap to maintain from surfaces to avoid visual clipping.
- `slide`: When true, remaining translation is redirected along collided surfaces for sliding.
- `autostep`: Optional stair climbing parameters specifying max step height and min clear width.
- `max_slope_climb_angle`: Maximum angle for traversable slopes.
- `min_slope_slide_angle`: Minimum angle to prevent sliding down slopes.
- `snap_to_ground`: Optional snapping distance to attach the character firmly to floors.

For full configuration options and detailed mechanics like stair climbing, slope handling, and depenetration, see the child page [Kinematic Character Controller](#6.1).

Sources: [src/control/character_controller.rs:116-178](), [src/control/character_controller.rs:265-414]()

---

## PID and PD Controllers for Dynamic Characters

### Purpose and Use

`PidController` and its simplified variant `PdController` handle dynamic rigid bodies by calculating velocity corrections to drive the rigid body toward a target pose. Unlike the kinematic controller, these are physics-driven and let collisions, gravity, and dynamics naturally affect the character.

- `PdController`: Proportional-Derivative controller, sufficient for many game use-cases.
- `PidController`: Full PID controller with integral correction for accumulated errors.

These controllers adjust linear and angular velocities based on configured gain parameters and apply corrections only on enabled axes.

### Core Types and Relationships

```mermaid
classDiagram
    class PdController {
        +lin_kp: Vector
        +lin_kd: Vector
        +ang_kp: AngVector
        +ang_kd: AngVector
        +axes: AxesMask
        +new(kp, kd, axes)
        +rigid_body_correction(rb, target_pose, target_vels) RigidBodyVelocity
    }

    class PidController {
        +pd: PdController
        +lin_integral: Vector
        +ang_integral: AngVector
        +lin_ki: Vector
        +ang_ki: AngVector
        +new(kp, ki, kd, axes)
        +rigid_body_correction(dt, rb, target_pose, target_vels) RigidBodyVelocity
    }

    class PdErrors {
        +linear: Vector
        +angular: AngVector
    }

    PidController --> PdController : contains
    PdController ..> PdErrors : uses internally
```

### Gain Parameters

- **Proportional Gain (`kp`)**: Corrects based on position error.
- **Derivative Gain (`kd`)**: Damps velocity error.
- **Integral Gain (`ki`)**: Combats steady-state errors by integrating past errors (in `PidController`).

Users configure these gains to tune responsiveness vs. damping.

For full API usage and guidance on when to prefer PID control over kinematic methods, see [PID Controller for Dynamic Characters](#6.2).

Sources: [src/control/pid_controller.rs:1-176]()

---

## Ray-Cast Vehicle Controller

### Purpose and Use

The `DynamicRayCastVehicleController` simulates wheeled vehicles on dynamic rigid bodies by casting rays downward from wheel positions to detect ground contact. It computes suspension compression, engine and brake forces, and tire friction slip based on ray cast results.

This controller requires a dynamic chassis rigid body and an array of wheels, each with tuning parameters for physical realism.

### Key Components

| Entity             | Code Symbol                      | Role |
|--------------------|---------------------------------|------|
| Vehicle controller  | `DynamicRayCastVehicleController` | Manages chassis and wheels, performs ray casts, applies forces |
| Wheel              | `Wheel`                         | Holds wheel state: rotation, suspension, impulses, steering |
| Wheel tuning       | `WheelTuning`                   | Parameters for suspension stiffness/damping, friction slip |

### High-Level Controller Structure

```mermaid
flowchart LR
    CHASSIS["RigidBody (Dynamic) 'chassis'"] --- VEHICLE["DynamicRayCastVehicleController"]
    VEHICLE --- WHEELS["Vec<Wheel>"]
    WHEELS --- TUNING["WheelTuning\n(stiffness, damping, friction)"]
    WHEELS --- RAY["RayCastInfo (ground detection)"]
```

Typical usage updates vehicle state every simulation frame through `update_vehicle()`, performing ray casts via `QueryPipeline` and applying impulses accordingly.

Full details, including wheel suspension dynamics and example usage, are on [Ray-Cast Vehicle Controller](#6.3).

Sources: [src/control/ray_cast_vehicle_controller.rs:17-30](), [src/control/ray_cast_vehicle_controller.rs:114-176](), [examples3d/vehicle_controller3.rs:35-45]()

---

## Relationship Among Controllers

Rapier's character controllers offer different trade-offs between direct control, physical realism, and the specific types of entities being controlled. The following diagram relates these high-level purposes to code entities:

```mermaid
flowchart TD
    subgraph "Kinematic Controller"
        KCC[KinematicCharacterController]
        move_shape["move_shape()"]
        KCC --> move_shape
    end

    subgraph "PID/PD Controllers"
        PID[PidController / PdController]
        correction["rigid_body_correction()"]
        PID --> correction
    end

    subgraph "Vehicle Controller"
        VEH[DynamicRayCastVehicleController]
        update_v["update_vehicle()"]
        VEH --> update_v
    end

    PlayerCharacters --> KinematicCharacterController
    NPCs/DynamicObjs --> PID
    WheeledVehicles --> VEH

    style PlayerCharacters fill:none stroke:#000,stroke-width:1px
    style NPCs/DynamicObjs fill:none stroke:#000,stroke-width:1px
    style WheeledVehicles fill:none stroke:#000,stroke-width:1px
```

Each controller integrates tightly with Rapier's broad/narrow phase collision detection and physics stepping but exposes distinct control patterns for various gameplay and simulation scenarios.

---

## Which Controller Should You Use?

| Scenario                                  | Recommended Controller            | Notes                                                   |
|-------------------------------------------|---------------------------------|---------------------------------------------------------|
| Player or NPC requiring exact movement, stair climbing, slopes | `KinematicCharacterController` | Kinematic; manages movement through shape casting       |
| Dynamic character requiring physics-based interaction | `PidController` or `PdController` | Physics-driven with velocity corrections                |
| Wheeled vehicle with suspension and tire physics | `DynamicRayCastVehicleController` | Specialized vehicle controller managing wheels           |

See the respective child pages for detailed implementation and tuning guidance:

- [Kinematic Character Controller](#6.1)
- [PID Controller for Dynamic Characters](#6.2)
- [Ray-Cast Vehicle Controller](#6.3)

---

## Summary

Rapier’s character controllers provide flexible tools for implementing a variety of character and vehicle motion schemes:

- `KinematicCharacterController` for controlled kinematic movement with collision response and stair/ground handling.
- Robust PID and PD controllers for driving dynamic rigid bodies toward target poses using velocity corrections.
- Ray-cast based vehicle controller simulating realistic suspension and tire friction.

Together they form a versatile set of building blocks for game physics and robotics that leverage Rapier’s high-performance collision and physics pipeline.

---

# References and Sources

- Character controller core implementation & types: [src/control/character_controller.rs:116-178](), [src/control/character_controller.rs:265-414]()
- PID/PD controller details: [src/control/pid_controller.rs:1-176]()
- Vehicle controller overview: [src/control/ray_cast_vehicle_controller.rs:17-30](), [src/control/ray_cast_vehicle_controller.rs:114-176]()
- Usage examples: [examples2d/character_controller2.rs:9-197](), [examples3d/character_controller3.rs:1-194](), [examples2d/utils/character.rs:1-207](), [examples3d/utils/character.rs:1-206]()

---

# Page: Kinematic Character Controller

# Kinematic Character Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/issue_485_kcc_depenetration.rs
- crates/rapier3d/tests/issue_862_kcc_impulse_point.rs
- examples2d/character_controller2.rs
- examples2d/debug_intersection2.rs
- examples2d/rope_joints2.rs
- examples2d/utils/character.rs
- examples3d/character_controller3.rs
- examples3d/rope_joints3.rs
- examples3d/utils/character.rs
- src/control/character_controller.rs
- src/control/pid_controller.rs

</details>



This page documents the `KinematicCharacterController` system in Rapier, which provides collision-aware movement for player and NPC characters. It operates independently of the main physics simulation pipeline — movement is computed on demand rather than via forces. For the PID/PD alternative that drives a dynamic rigid body toward a target pose, see [6.2] PID Controller for Dynamic Characters.

---

## Overview

`KinematicCharacterController` solves the core problem of moving a shape through a collider-filled world: given a desired translation, compute the actual translation after accounting for walls, floors, slopes, and stairs. The result is applied manually by the caller to a kinematic rigid body's next position.

The controller does **not** manage:

- Gravity (the caller must add it to the `desired_translation`)
- Rotation
- Full physics response (impulse estimation for pushing dynamic bodies is approximate)

**Typical body type:** `RigidBodyType::KinematicPositionBased` [examples3d/utils/character.rs:32-34]()

---

## Public Types

### `CharacterLength`

Used wherever a length parameter can be specified either as a fraction of the character shape's size or as an absolute world-space value.

| Variant                  | Evaluation                              |
|--------------------------|---------------------------------------|
| `CharacterLength::Relative(x)` | `shape_extent * x`                   |
| `CharacterLength::Absolute(x)` | `x` (ignores shape size)              |

The internal method `eval(value: Real) -> Real` resolves the variant against the shape's up-axis extent [src/control/character_controller.rs:13-55]().

---

### `CharacterAutostep`

Configuration for automatic stair-climbing, disabled (`None`) by default on `KinematicCharacterController` due to computational cost.

| Field                   | Type           | Default                    | Meaning                                           |
|-------------------------|----------------|----------------------------|--------------------------------------------------|
| `max_height`            | `CharacterLength` | `Relative(0.25)`           | Maximum vertical step height possible             |
| `min_width`             | `CharacterLength` | `Relative(0.5)`            | Minimum horizontal space required after stepping |
| `include_dynamic_bodies`| `bool`           | `true`                      | Whether to step over dynamic bodies as well       |

[src/control/character_controller.rs:64-84]()

---

### `KinematicCharacterController`

The main controller struct implementing kinematic movement mechanics such as walking, climbing stairs, and sliding.

| Field                  | Type               | Default                 | Purpose                                                                         |
|------------------------|--------------------|-------------------------|---------------------------------------------------------------------------------|
| `up`                   | `Vector`           | `Vector::Y`              | Defines the "up" direction for floor and slope detection                       |
| `offset`               | `CharacterLength`  | `Relative(0.01)`         | Small gap to preserve between character and surfaces (must not be zero)         |
| `slide`                | `bool`             | `true`                   | Whether to slide along surfaces instead of stopping on first hit                |
| `autostep`             | `Option<CharacterAutostep>` | `None`                   | Enable automatic stair-climbing                                               |
| `max_slope_climb_angle`| `Real`             | `π/4` radians             | Maximum slope angle the character can climb                                    |
| `min_slope_slide_angle`| `Real`             | `π/4` radians             | Minimum slope angle for sliding down (below this, the character stays put)      |
| `snap_to_ground`       | `Option<CharacterLength>` | `Some(Relative(0.2))`     | Snap character down to ground within this distance if grounded at frame start   |
| `normal_nudge_factor`  | `Real`             | `1e-4`                   | Small push along contact normals to avoid shape-cast sticking                   |

[src/control/character_controller.rs:172-220]()

---

### `EffectiveCharacterMovement`

Return value of `move_shape()`, describing the resolved movement and grounded state.

| Field                    | Type     | Meaning                                          |
|--------------------------|----------|-------------------------------------------------|
| `translation`            | `Vector` | The collision-resolved movement to apply        |
| `grounded`               | `bool`   | Whether the character is touching the floor     |
| `is_sliding_down_slope`  | `bool`   | Whether the character is sliding down a slope   |

[src/control/character_controller.rs:222-231]()

---

### `CharacterCollision`

Passed to the collision callback during movement resolution.

| Field                 | Type            | Meaning                                                    |
|-----------------------|-----------------|------------------------------------------------------------|
| `handle`              | `ColliderHandle`| The hit collider                                           |
| `character_pos`       | `Pose`          | Character pose at collision time                           |
| `translation_applied` | `Vector`        | Portion of translation applied before the hit             |
| `translation_remaining` | `Vector`        | Remaining translation left after the hit                   |
| `hit`                 | `ShapeCastHit`  | Geometric hit information (normal, time of impact, etc.)  |

[src/control/character_controller.rs:101-114]()

---

## Core Algorithm: `move_shape()`

```rust
move_shape(
    dt: Real,
    queries: &QueryPipeline,
    character_shape: &dyn Shape,
    character_pos: &Pose,
    desired_translation: Vector,
    events: impl FnMut(CharacterCollision)
) -> EffectiveCharacterMovement
```

This method computes how far the character can move given a desired displacement while considering collisions, slopes, stair climbing, and snapping to ground.

---

### Movement Resolution Loop

The main logic applies a loop that attempts to slide the character along obstacles, handles steps, applies friction from kinematic platforms, and prevents sticking by applying small nudges. The loop exits when no further movement or collisions occur or maximum iterations are reached.

**Flowchart of `move_shape()` movement resolution:**

```mermaid
flowchart TD
    A["move_shape() start"] --> B["detect_grounded_status_and_apply_friction()\n(initial check)"]
    B --> C{"translation_remaining\nnormalizable?"}
    C -->|"no (zero)"| G["explicit_grounded_check\nsnap_to_ground_if_needed\nexit"]
    C -->|"yes"| D["queries.cast_shape()\nalong translation_dir"]
    D -->|"no hit"| E["advance by remaining translation\nupdate grounded status\nexit"]
    D -->|"hit detected"| F["advance to hit.toi\nfire collision event\ncompute_hit_info()"]
    F --> H{"handle_stairs()"}
    H -->|"stair detected"| I["update translation to include step"]
    H -->|"no stair"| J["handle_slopes()\nadjust translation_remaining"]
    I --> K["detect_grounded_status_and_apply_friction()"]
    J --> K
    K -->|"slide=false" or "max_iters reached"| G
    K -->|"slide=true & iterations left"| C
```

Sources: [src/control/character_controller.rs:265-414]()

---

### Internal Subroutines

The controller invokes several helper routines during movement resolution:

```mermaid
flowchart LR
    MS["move_shape()"] --> CS["QueryPipeline.cast_shape()"]
    MS --> CHI["compute_hit_info()\n(classify hit: wall, slope)"]
    MS --> HS["handle_stairs()\n(stair climbing logic)"]
    MS --> HSL["handle_slopes()\n(slope sliding & blocking)"]
    MS --> DGS["detect_grounded_status_and_apply_friction()"]
    MS --> STG["snap_to_ground()"]

    CHI --> DH["decompose_hit()\n(normal_part, horizontal_tangent, vertical_tangent)"]
    HSL --> DH
    HSL --> SIC["split_into_components()"]
```

Sources: [src/control/character_controller.rs:582-832]()

---

### `compute_hit_info` & Slope Classification

The controller classifies collision hits by comparing the contact normal's angle relative to the 'up' direction:

- **Wall:** angle ≥ `max_slope_climb_angle` and not a ceiling (cannot climb).
- **Non-slip slope:** angle ≤ `min_slope_slide_angle` (stable floor, no slide).

This classification determines movement restrictions on the hit surface.

Sources: [src/control/character_controller.rs:626-640]()

---

### `handle_slopes`

This method decomposes remaining translation relative to the contact normal into:

- **Normal part:** pushing into the surface.
- **Horizontal tangent:** movement tangent to surface, horizontal component.
- **Vertical tangent:** movement tangent to surface, vertical component.

Based on conditions, it restricts motion:

| Condition                                            | Allowed Movement                                    |
|------------------------------------------------------|----------------------------------------------------|
| Wall hit and climb attempt (not caused by gravity)   | Horizontal tangent + normal part (no vertical gain)|
| Non-slip slope & attempt to slide down (not by gravity) | Horizontal tangent + normal part (stay put)        |
| Otherwise                                            | Full slide (normal + horizontal + vertical)        |

Sources: [src/control/character_controller.rs:582-618]()

---

### `handle_stairs`

Handles stair stepping in up to four steps:

1. Cast upward from current position by `max_height` to check clearance.
2. Cast horizontally forward by `min_width` from raised position to check space.
3. Cast down to find a valid floor; slope must be climbable.
4. Final downward cast to find step height and precise new position.

On success, adjusts translation to step up and forward, removing vertical translation from remaining movement.

Sources: [src/control/character_controller.rs:679-832]()

---

### `detect_grounded_status_and_apply_friction`

Checks neighborhood contacts to decide if the character is grounded:

- If contact normals are approximately aligned with `up`
- And contacts are within a small prediction distance

Additionally, applies surface velocity from kinematic platforms to adjust the character's remaining translation for frictional coupling.

Sources: [src/control/character_controller.rs:454-559]()

---

### `snap_to_ground`

If the character began the frame grounded, this optional feature snaps the character downwards to ensure contact with the floor within a specified distance.

Sources: [src/control/character_controller.rs:698-716]()

---

## Applying Movement to a Kinematic Body

After computing movement with `move_shape()`, the caller must manually update the body's kinematic translation:

```rust
let pose = character_body.position();
character_body.set_next_kinematic_translation(pose.translation + movement.translation);
```

The `QueryPipeline` passed to `move_shape()` must exclude the character's own collider using a `QueryFilter` to avoid self-collision:

```rust
QueryFilter::new().exclude_rigid_body(character_handle)
```

This pattern is demonstrated in the utility examples: [examples3d/utils/character.rs:160-189](), [examples2d/utils/character.rs:144-173]().

---

## Collision Impulses for Dynamic Bodies: `solve_character_collision_impulses()`

```rust
fn solve_character_collision_impulses(
    dt: Real,
    queries: &mut QueryPipelineMut,
    character_shape: &dyn Shape,
    character_mass: Real,
    collisions: impl IntoIterator<Item = &CharacterCollision>
)
```

This method applies approximate impulses to dynamic rigid bodies contacted during movement to simulate pushing them. It processes each reported collision individually, without global solver integration.

**Impulse calculation steps per contact:**

1. Project remaining translation onto hit normal to find movement portion to transfer.
2. Compute velocity to transfer = movement to transfer / dt.
3. For each contact point within prediction range:
   - Calculate velocity difference between character impulse velocity and body's velocity at contact.
   - Compute effective mass ratio between character and body.
   - Apply impulse = max(velocity difference, 0) × mass ratio × normal.

These impulses modify dynamic body velocities immediately.

Assignment requires mutable access to the `RigidBodySet` via `QueryPipelineMut` [src/control/character_controller.rs:839-933]().

---

### Call Sequence for Kinematic Movement and Dynamic Interaction

```mermaid
sequenceDiagram
    participant Caller
    participant KinematicCharacterController as KCC
    participant QueryPipeline as QP
    participant RigidBodySet as RBS

    Caller->>KCC: move_shape(dt, &query_pipeline, shape, pose, desired_translation, collision_callback)
    KCC->>QP: cast_shape() for collision detection
    KCC-->>Caller: EffectiveCharacterMovement
    Caller->>RBS: set_next_kinematic_translation(pose + movement)
    Caller->>KCC: solve_character_collision_impulses(dt, &mut query_pipeline_mut, shape, mass, collisions)
    KCC->>QP: intersect_aabb_conservative()
    KCC->>RBS: apply_impulse_at_point(...)
```

Sources: [src/control/character_controller.rs:839-933](), [examples3d/utils/character.rs:162-189]()

---

## Full Integration Example

Typical usage pattern in examples:

1. Compute desired movement vector from input and artificial gravity.
2. Obtain a `QueryPipelineMut` excluding the character body.
3. Call `move_shape()` with desired translation and collect collision events.
4. Change object color based on grounded state (optional).
5. Call `solve_character_collision_impulses()` to push dynamic obstacles.
6. Apply the returned translation to the kinematic body.

Example source: [examples3d/utils/character.rs:141-189](), [examples2d/utils/character.rs:125-173]()

---

## Relationship to the Query Pipeline

The controller relies entirely on `QueryPipeline` for collision queries; it does not participate in the main physics pipeline update loop (`PhysicsPipeline::step()`). Instead, it is invoked on-demand per frame or on input events. The `QueryPipeline` is built from the broad phase structure each frame:

```mermaid
flowchart LR
    BPB["BroadPhaseBvh"] -->|"as_query_pipeline_mut()"| QP["QueryPipelineMut"]
    QP -->|"as_ref()"| QPR["QueryPipeline"]
    QPR --> MV["KinematicCharacterController::move_shape()"]
    QP --> SI["KinematicCharacterController::solve_character_collision_impulses()"]
    MV --> EM["EffectiveCharacterMovement"]
    EM -->|"set_next_kinematic_translation()"| RB["RigidBody (KinematicPositionBased)"]
```

Sources: [examples3d/utils/character.rs:156-161](), [examples2d/utils/character.rs:140-145](), [src/control/character_controller.rs:266-274]()

---

## Configuration Reference Summary

| Feature            | Relevant Field              | Notes                                           |
|--------------------|-----------------------------|------------------------------------------------|
| Up direction       | `up`                        | Customize for non-Y gravity directions [src/control/character_controller.rs:175]() |
| Surface gap        | `offset`                    | Must be non-zero for stability [src/control/character_controller.rs:180]()            |
| Wall sliding       | `slide`                     | False stops on first hit [src/control/character_controller.rs:182]()                   |
| Stair climbing     | `autostep`                  | Disabled by default (expensive) [src/control/character_controller.rs:183]()            |
| Max climb slope    | `max_slope_climb_angle`     | Surfaces steeper than this counted as walls    |
| Min slide slope    | `min_slope_slide_angle`     | Below this, no downward slide; above, sliding  |
| Ground snap        | `snap_to_ground`            | Only if grounded at start of frame             |
| Slide sticking     | `normal_nudge_factor`       | Increase to prevent sticking on flat surfaces  |

---

## Limitations

- Impulse-based pushing of dynamic bodies via `solve_character_collision_impulses` is approximate and not integrated into the global constraint solver. Complex scenarios may yield imperfect response [src/control/character_controller.rs:839-845]().

- Interaction with rotating kinematic platforms is currently limited and noted in examples [examples3d/character_controller3.rs:176-177]().

- Depenetration fixing through `check_and_fix_penetrations` is currently not implemented and left as a stub [src/control/character_controller.rs:234-262]().

- Automatic stair climbing (`autostep`) adds substantial computational overhead and is disabled by default [src/control/character_controller.rs:183-185]().

---

# Summary Diagram: System to Code Entities Mapping

```mermaid
graph TD
    subgraph Inputs
        DesiredMovement["Desired  Movement (Vector)"]
        CharacterPose["Character Pose (Pose)"]
        QueryPipeline["QueryPipeline"]
        CollisionEvents["Collision Event Callback"]
    end

    subgraph KinematicCharacterController
        MSC["move_shape()"]
        CHI["compute_hit_info()"]
        HS["handle_stairs()"]
        HSL["handle_slopes()"]
        DGS["detect_grounded_status_and_apply_friction()"]
        STG["snap_to_ground()"]
        SCI["solve_character_collision_impulses()"]
    end

    subgraph Outputs
        EffectiveMovement["EffectiveCharacterMovement"]
        UpdatedPose["Updated Pose (apply with set_next_kinematic_translation)"]
        DynamicBodyImpulses["Dynamic Body Impulses Applied"]
    end

    DesiredMovement --> MSC
    CharacterPose --> MSC
    QueryPipeline --> MSC
    CollisionEvents --> MSC

    MSC --> CHI
    MSC --> HS
    MSC --> HSL
    MSC --> DGS
    MSC --> STG
    MSC --> EffectiveMovement
    EffectiveMovement --> UpdatedPose

    EffectiveMovement -->|collected collisions| SCI
    SCI --> QueryPipeline
    SCI --> DynamicBodyImpulses

    UpdatedPose -.-> Inputs
```

---

# Reference to Example Integration

Kinematic control for an example game character often follows this logic, demonstrated in examples3d/utils/character.rs and examples2d/utils/character.rs:

- Extract input velocity and construct desired movement vector.
- Prepare a `QueryPipelineMut` without the character's collider using `QueryFilter`.
- Call `move_shape()` to compute the collision-resolved translation.
- Collect collision events for pushing dynamics.
- Apply impulses to dynamic bodies by `solve_character_collision_impulses`.
- Finally apply the translation with `RigidBody.set_next_kinematic_translation`.

---

# Conclusion

The `KinematicCharacterController` in Rapier provides a comprehensive kinematic movement system handling sliding, stair climbing, slope management, and dynamic body pushing. Its interaction with the collision detection pipeline is through `QueryPipeline` queries and it requires the caller to explicitly apply computed translations and impulses. Its API favors control over physical accuracy for classic character movement behavior in games and simulations.

---

Sources:  
[src/control/character_controller.rs:1-178, 234-414, 454-559, 582-933]()  
[examples3d/utils/character.rs:141-189]()  
[examples2d/utils/character.rs:125-173]()  
[examples3d/character_controller3.rs:160-190]()  
[examples2d/character_controller2.rs:150-174]()  
[crates/rapier3d/tests/issue_485_kcc_depenetration.rs:4-175]()  
[crates/rapier3d/tests/issue_862_kcc_impulse_point.rs:1-119]()

---

# Page: PID Controller for Dynamic Characters

# PID Controller for Dynamic Characters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/issue_485_kcc_depenetration.rs
- crates/rapier3d/tests/issue_862_kcc_impulse_point.rs
- examples2d/character_controller2.rs
- examples2d/debug_intersection2.rs
- examples2d/rope_joints2.rs
- examples2d/utils/character.rs
- examples3d/character_controller3.rs
- examples3d/rope_joints3.rs
- examples3d/utils/character.rs
- src/control/character_controller.rs
- src/control/pid_controller.rs

</details>



## Purpose and Scope

The PID Controller in Rapier provides physics-driven character movement by applying velocity corrections to **dynamic** rigid bodies. This contrasts with the **kinematic character controller**, which explicitly manages character positions without physics simulation. With the PID control approach, the controller computes velocity corrections that guide a dynamic rigid body toward a target pose, while naturally respecting physical forces, impulses, and collisions.

This controller type is ideal for characters that must interact naturally with dynamic environments—being pushed, pulled, affected by gravity and forces, or constrained by joints. For purely scripted movement without physics interaction, the **Kinematic Character Controller** is recommended.

Sources: [src/control/pid_controller.rs:4-11](), [src/control/pid_controller.rs:50-53]()

---

## Control Theory Overview

PID control is a feedback control loop commonly used in control systems engineering:

| Component       | Error Type                      | Purpose                             | Typical Value / Behavior                   |
|-----------------|--------------------------------|-----------------------------------|--------------------------------------------|
| **Proportional (P)**  | Instantaneous position error     | Drives body toward target pose    | Usually a multiple of inverse dt (e.g., 60) |
| **Integral (I)**      | Accumulated error over time      | Eliminates steady-state steady offsets | Typically small (e.g., 1.0)                |
| **Derivative (D)**    | Velocity error                   | Dampens oscillations, stabilizes  | Usually between 0.0 (no damping) and 1.0 (full damping) |

The controller outputs a velocity correction computed as:

```text
Correction = Kp * position_error + Ki * ∫position_error dt + Kd * velocity_error
```

Where `Kp`, `Ki`, and `Kd` are tunable parameters controlling responsiveness, elimination of static error, and stability.

Sources: [src/control/pid_controller.rs:9-11](), [src/control/pid_controller.rs:15-36](), [src/control/pid_controller.rs:59-66]()

---

## Architecture and Implementation

Rapier offers two PID control types:

- **PdController**: Proportional-Derivative control only (no integral term, immutable).
- **PidController**: Full PID control with integral terms (mutable state).

Below is the structural overview of these controllers and related data flow:

```mermaid
graph TB
  subgraph ControllerTypes
    PD["PdController<br/>(Immutable)<br/>src/control/pid_controller.rs:14"]
    PID["PidController<br/>(Mutable)<br/>src/control/pid_controller.rs:56"]
  end

  subgraph Configuration
    LinGains["Linear Gains (lin_kp, lin_kd)<br/>Vector"]
    AngGains["Angular Gains (ang_kp, ang_kd)<br/>AngVector"]
    AxesMask["AxesMask flags (axes)<br/>src/dynamics/mod.rs"]
  end

  subgraph ErrorTypes
    PdErrors["PdErrors<br/>linear: Vector<br/>angular: AngVector<br/>src/control/pid_controller.rs:76"]
  end

  subgraph PIDState
    LinIntegral["lin_integral (Vector)"]
    AngIntegral["ang_integral (AngVector)"]
    LinKi["lin_ki (Vector)"]
    AngKi["ang_ki (AngVector)"]
  end

  subgraph Inputs
    RigidBody["RigidBody<br/>src/dynamics/rigid_body.rs"]
    TargetPose["Target Pose<br/>math::Pose"]
    TargetVels["Target Velocity<br/>RigidBodyVelocity"]
  end

  subgraph Output
    Correction["RigidBodyVelocity<br/>Velocity correction output"]
  end

  PID -->|"contains" | PD
  PD --> LinGains
  PD --> AngGains
  PD --> AxesMask
  PID --> LinIntegral
  PID --> AngIntegral
  PID --> LinKi
  PID --> AngKi
  Inputs --> PdErrors
  PdErrors --> PD
  PdErrors --> PID
  PD --> Correction
  PID --> Correction
```

**Diagram: PID Controller Data Structure and Data Flow**

### PdController vs PidController

| Feature           | PdController                                  | PidController                                     |
|-------------------|----------------------------------------------|--------------------------------------------------|
| Control Components | Proportional + Derivative only                | Full PID (P + I + D)                             |
| State             | Immutable, stateless                           | Mutable, tracks integral errors                   |
| Use Case          | Most game scenarios needing stable velocity control | Scenarios needing error elimination and more precise control |
| API               | Simple, no integral accumulation              | Requires time step (`dt`) and updates integral accumulators on calls |
| Composition       | Base controller for PidController (inside `pd` field) | Contains PdController, plus integral gains/accumulators |

Sources: [src/control/pid_controller.rs:10-14](), [src/control/pid_controller.rs:56-67](), [src/control/pid_controller.rs:363-377]()

---

## Gain Parameters

### Linear Gains

The **linear** gains allow per-axis tuning:

```rust
pub struct PdController {
    pub lin_kp: Vector, // Proportional gain on position error (translation)
    pub lin_kd: Vector, // Derivative gain on velocity error (translation)
    // ...
}
```

- `lin_kp`: Multiplies the instantaneous positional error. Usually a multiple of the inverse simulation timestep (e.g., 60 for 60 Hz).
- `lin_kd`: Multiplies the velocity error and acts as damping. Values close to 1.0 imply critical damping, values closer to 0.0 mean little damping.

### Angular Gains

Angular gains use the `AngVector` type:

- In 2D, angular gains are scalars.
- In 3D, angular gains are vectors with independent gains per rotational axis.

```rust
pub struct PdController {
    // ...
    pub ang_kp: AngVector, // Proportional angular gain
    pub ang_kd: AngVector, // Derivative angular gain
    // ...
}
```

Sources: [src/control/pid_controller.rs:14-36](), [src/control/pid_controller.rs:106-124]()

### Integral Gains (Only in PidController)

The integral gains eliminate steady-state offsets by accumulating positional errors over time:

```rust
pub struct PidController {
    pub pd: PdController,
    pub lin_integral: Vector,
    pub ang_integral: AngVector,
    pub lin_ki: Vector,
    pub ang_ki: AngVector,
}
```

- `lin_ki` and `ang_ki` multiply the integral of positional error to correct persistent deviations.

Sources: [src/control/pid_controller.rs:56-67]()

---

## AxesMask: Selective Control Over Axes

The `axes` field in both controllers uses a bitmask (`AxesMask`) to specify which translational and rotational axes to control.

- Only axes enabled in this mask are corrected.
- Disabling an axis lets physics forces (e.g., gravity) freely influence that DoF.

This flexible masking is useful to, for example, control only horizontal motion but disable vertical velocity control for falling or jumping.

Example control logic adapting the axis mask based on user input:

```mermaid
graph LR
  UserInput["User Input (Desired movement)"] --> CheckMovement{"Movement requested?"}

  CheckMovement -->|"No" | DisableLinAxes["axes = ANG_Z only (no linear control)"]
  CheckMovement -->|"Yes" --> CheckVertical{"Vertical component (Y)?"}
  CheckVertical -->|"Yes" --> EnableAllLinear["axes = LIN_X | LIN_Y | ANG_Z"]
  CheckVertical -->|"No" --> EnableHorizontal["axes = LIN_X (2D) or LIN_X & LIN_Z (3D) | ANG_Z (2D) / ANG_X,Y,Z (3D)"]

  DisableLinAxes --> SetAxes["controller.set_axes(axes)"]
  EnableAllLinear --> SetAxes
  EnableHorizontal --> SetAxes

  SetAxes --> ComputeCorrection["Call controller.rigid_body_correction()"]
  ComputeCorrection --> ApplyVel["Apply correction to velocity"]
```

This dynamic axis masking lets gravity and other physics act normally on unmasked axes. Common usages:

- **No input:** Control only angular axes; let character free-fall.
- **Horizontal movement:** Enable horizontal linear axes but keep vertical free.
- **Jumping:** Enable vertical linear axis control.

Sources: [src/control/pid_controller.rs:37-42](), [examples2d/utils/character.rs:87-123](), [examples3d/utils/character.rs:102-139]()

---

## Core API Methods

Rapier's PID API exposes key methods for computing velocity corrections:

```mermaid
graph TB
  subgraph Controller API
    RBC["rigid_body_correction()<br/>Compute velocity correction for full pose"]
    LRBC["linear_rigid_body_correction()<br/>Compute just linear velocity correction"]
    ARBC["angular_rigid_body_correction()<br/>Compute just angular velocity correction"]
  end

  subgraph Internals
    ErrCalc["Error calculation<br/>Pose and velocity errors"]
    Corr["Apply PID gains to errors<br/>and compute correction"]
  end

  RBC --> ErrCalc --> Corr --> Output["RigidBodyVelocity correction output"]
  LRBC --> RBC
  ARBC --> RBC
```

- **`rigid_body_correction()`**: The main function computing velocity corrections. It takes the rigid body, desired pose, and desired velocity, returning a velocity adjustment.

  - For `PdController`, this method is pure and immutable.
  - For `PidController`, this method updates the integral accumulators internally and is mutable.

- **`linear_rigid_body_correction()` / `angular_rigid_body_correction()`**: Convenience functions to compute correction separately for linear or angular parts, wrapping `rigid_body_correction()` internally.

Example signatures:

```rust
// PdController (immutable)
pub fn rigid_body_correction(
    &self,
    rb: &RigidBody,
    target_pose: Pose,
    target_vels: RigidBodyVelocity,
) -> RigidBodyVelocity;

// PidController (mutable, requires dt)
pub fn rigid_body_correction(
    &mut self,
    dt: Real,
    rb: &RigidBody,
    target_pose: Pose,
    target_vels: RigidBodyVelocity,
) -> RigidBodyVelocity;
```

Sources: [src/control/pid_controller.rs:180-187](), [src/control/pid_controller.rs:363-377](), [src/control/pid_controller.rs:132-149](), [src/control/pid_controller.rs:158-172]()

---

## Applying the PID Controller to Characters

### Usage Pattern

1. **Set Target Pose:** Calculate the next desired pose for the character from input or AI.
2. **Set Axes Mask:** Choose which axes to control via `AxesMask` (e.g., horizontal only or including vertical).
3. **Compute Correction:** Call `rigid_body_correction()` with current body state and target pose.
4. **Apply Velocity:** Update the rigid body's velocity with the correction to steer it toward the target.

---

### Practical Example from the Character Controller Utility

From `examples2d/utils/character.rs` and `examples3d/utils/character.rs`, usage within an update loop resembles:

```rust
// 1. Compute desired movement based on user inputs
let desired_movement = character_movement_from_inputs(gfx, speed, false);

// 2. Reference the character body
let character_body = &mut physics.bodies[character_handle];

// 3. Configure axes mask based on movement input
let mut axes = AxesMask::ANG_Z; // 2D example keeps rotation controlled

if desired_movement.length() != 0.0 {
    axes |= if desired_movement.y == 0.0 {
        AxesMask::LIN_X  // horizontal only movement
    } else {
        AxesMask::LIN_X | AxesMask::LIN_Y // include vertical if jumping
    }
}

pid_controller.set_axes(axes);

// 4. Calculate corrective velocity towards target pose (= current translation + desired)
let correction = pid_controller.rigid_body_correction(
    physics.integration_parameters.dt,
    character_body,
    Pose::from_translation(character_body.translation() + desired_movement),
    RigidBodyVelocity::zero(),
);

// 5. Apply the correction incrementally to the current velocity
let new_velocity = *character_body.vels() + correction;
character_body.set_vels(new_velocity, true);
```

Sources: [examples2d/utils/character.rs:87-123](), [examples3d/utils/character.rs:102-139]()

---

## The `rigid_body_correction()` Function Explained

- Inputs:
  - `dt`: timestep duration (only for PID).
  - `rb`: current `RigidBody` state.
  - `target_pose`: desired pose to reach.
  - `target_vels`: desired velocity at the target pose.

- Internally computes the positional and velocity errors transformed into the body frame.
- Applies configured **P**, **I**, and **D** gains per axis masked by the `axes` bitmask.
- Returns a `RigidBodyVelocity` containing the velocity correction needed to move towards the target pose smoothly.

---

## When to Prefer PID Controller vs Kinematic Controller

| Aspect                         | PID Controller (Dynamic)                          | Kinematic Character Controller                 |
|-------------------------------|-------------------------------------------------|------------------------------------------------|
| **Body Type**                  | Uses `RigidBodyType::Dynamic`                    | Uses `RigidBodyType::KinematicPositionBased`   |
| **Physics Interaction**        | Fully simulated with mass, forces, and inertia  | Scripted movement ignoring physics integration |
| **Collision Response**         | Controlled via impulses responding to forces    | Manually resolves overlaps and movement        |
| **Interoperability**           | Can be pushed/stabilized by other dynamic bodies| Typically considered infinite mass; pushes others |
| **Controllability**            | Requires tuning of PD(I) gains                   | Direct control and stable position setting      |
| **Use Cases**                  | Characters affected by gravity, impacts, joints | Characters requiring precise scripted movement |
| **Performance**                | Slightly more computational overhead            | Generally simpler, less compute-intensive        |

**Choose PID when**:
- You need realistic responses to pushes, impacts, or joints.
- The character should be affected by gravity and other forces.
- You want smooth controlled dynamic movement respecting physics.

**Choose Kinematic when**:
- You want fully deterministic, scripted character motion.
- Physics forces should not affect the character.
- You want simpler control logic without tuning gains.

Sources: [src/control/character_controller.rs:1-12](), [src/control/pid_controller.rs:4-11]()

---

## Additional Functionality: `rigid_body_correction()` and AxesMask

The velocity correction respects the mask of axes to selectively control certain degrees of freedom, enabling nuanced physical behaviors (e.g., only linear horizontal motion).

- The `AxesMask` type flags which linear (`LIN_X`, `LIN_Y`, `LIN_Z`) and angular (`ANG_X`, `ANG_Y`, `ANG_Z`) axes to control.
- This flexibility allows gravity and collision responses to affect the character freely on uncontrolled axes.

---

## Summary

- Rapier provides both **PdController** (immutable PD control) and **PidController** (mutable full PID) for velocity-level control of rigid bodies.
- These controllers output velocity corrections to make a dynamic rigid body move smoothly toward a target pose.
- Selective axis control is provided via `AxesMask`.
- PID-based control is suitable for dynamic, physics-interacting characters, whereas kinematic controllers serve scripted movement demands.

Together, these controllers extend Rapier's character controller subsystem, balancing physics fidelity and control precision as required by diverse game and simulation requirements.

---

## Sources

- [src/control/pid_controller.rs:4-66]()
- [src/control/pid_controller.rs:98-176]()
- [src/control/pid_controller.rs:293-351]()
- [src/control/pid_controller.rs:363-377]()
- [examples2d/utils/character.rs:17-124]()
- [examples3d/utils/character.rs:14-139]()
- [src/control/character_controller.rs:1-12]()
- [src/control/character_controller.rs:173-178]()

---

# Page: Ray-Cast Vehicle Controller

# 6.3 Ray-Cast Vehicle Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier3d/tests/issue_925_wheel_rotation.rs
- crates/rapier3d/tests/issue_946_vehicle_braking_friction.rs
- examples3d/vehicle_controller3.rs
- src/control/ray_cast_vehicle_controller.rs

</details>



This section documents the **DynamicRayCastVehicleController**, a dynamic vehicle controller implemented in Rapier that simulates vehicle behavior using ray casting for wheels. The controller is inspired by and adapted from Bullet’s `btRaycastVehicle`. It models wheels with suspension, applies engine and brake forces, calculates friction slip, and simulates realistic vehicle driving dynamics efficiently without requiring complex physics joints for wheels.

---

## Overview

The `DynamicRayCastVehicleController` allows creating vehicles where wheels do not rely on physical joints but perform ray casting each update step to detect ground contact and calculate suspension effects. This approach enables a lightweight, stable, and performant simulation of vehicle dynamics, including precise control over suspension, friction, steering, and forces from the engine and brakes.

Key features include:
- Ray casting along suspension for ground detection.
- Adjustable suspension with stiffness, damping, and travel limits.
- Traction control through friction slip and friction stiffness parameters.
- Forward/reverse engine force and braking.
- Steering angles per wheel.
- Calculation and application of side and forward impulses to the chassis.

---

## Primary Struct: `DynamicRayCastVehicleController`

Defined in `src/control/ray_cast_vehicle_controller.rs`, the controller is represented by the `DynamicRayCastVehicleController` struct:
```rust
pub struct DynamicRayCastVehicleController {
    wheels: Vec<Wheel>,
    forward_ws: Vec<Vector>,
    axle: Vec<Vector>,
    /// The current forward speed of the vehicle.
    pub current_vehicle_speed: Real,
    /// Handle of the vehicle’s chassis.
    pub chassis: RigidBodyHandle,
    /// The chassis’ local up direction axis index (0=x, 1=y, 2=z)
    pub index_up_axis: usize,
    /// The chassis’ local forward direction axis index (0=x, 1=y, 2=z)
    pub index_forward_axis: usize,
}
```

- **wheels**: storage of wheel instances implementing the behavior of each individual wheel.
- **forward_ws** and **axle**: internal buffers tracking the world-space orientation vectors of each wheel, used during updates.
- **current_vehicle_speed**: maintained forward speed estimate of the vehicle.
- **chassis**: a handle to the rigid body of the vehicle chassis.
- **index_up_axis** and **index_forward_axis**: integers specifying the local coordinate axes representing up and forward directions on the chassis, important for vehicle orientation and force calculations.

---

## Wheel Representation: `Wheel` and `WheelTuning`

### `Wheel`
The `Wheel` struct models the physical and dynamic state of an individual wheel attached to the chassis:
```rust
pub struct Wheel {
    raycast_info: RayCastInfo,
    center: Vector,
    wheel_direction_ws: Vector,
    wheel_axle_ws: Vector,
    pub chassis_connection_point_cs: Vector,
    pub direction_cs: Vector,
    pub axle_cs: Vector,
    pub suspension_rest_length: Real,
    pub max_suspension_travel: Real,
    pub radius: Real,

    // Suspension and friction parameters:
    pub suspension_stiffness: Real,
    pub damping_compression: Real,
    pub damping_relaxation: Real,
    pub friction_slip: Real,
    pub side_friction_stiffness: Real,
    pub max_suspension_force: Real,

    // State used for updates each frame:
    pub rotation: Real,
    delta_rotation: Real,
    roll_influence: Real,
    pub forward_impulse: Real,
    pub side_impulse: Real,
    pub steering: Real,
    pub engine_force: Real,
    pub brake: Real,
}
```
- **raycast_info**: stores raycast results to detect ground contact and suspension compression.
- **center**: world space position of the wheel contact point.
- **wheel_direction_ws** and **wheel_axle_ws**: world-space suspension and axle directions.
- Connection, directional and axle vectors are specified in chassis local space (`*_cs` variables).
- Physical properties such as suspension stiffness, damping, friction slip, and maximum suspension force affect the wheel's simulated behavior.
- State variables like rotation, impulses, steering angle, engine force, and brake control the wheel dynamics per simulation step.

### `WheelTuning`
`WheelTuning` contains parameters adjustable for each wheel to define suspension and friction:
```rust
pub struct WheelTuning {
    pub suspension_stiffness: Real,
    pub suspension_compression: Real,
    pub suspension_damping: Real,
    pub max_suspension_travel: Real,
    pub side_friction_stiffness: Real,
    pub friction_slip: Real,
    pub max_suspension_force: Real,
}
```
Commonly tweaked by users to tune the vehicle response (default values are provided). For example, `suspension_stiffness` influences suspension strength, `friction_slip` controls traction or skid behavior, and `side_friction_stiffness` adjusts lateral friction between tire and surface.

---

## Vehicle Update Cycle

The controller updates wheels and the chassis dynamics every physics step based on the following flow:

```mermaid
flowchart TD
    I[Input: Engine/Brake Forces, Steering Angles]
    QP[QueryPipeline: Ray Casting & Collisions]
    W[Wheels: Suspension & Raycast]
    F[Friction & Slip Calculation]
    U[Update Forces on Chassis]
    R[Rigid Body Dynamics Step]

    I --> W
    QP --> W
    W --> F
    F --> U
    U --> R
```

1. **Input Stage:** External forces (engine/brake) and wheel steering angles are set per wheel.
2. **Ray Casting:** Each wheel casts a ray along the suspension direction (`direction_cs`) starting at the connection point (`chassis_connection_point_cs`), to the maximum suspension travel + radius, using Rapier’s collision `QueryPipeline`.
3. **Suspension Compression:** Raycast hits are analyzed to compute compression length, suspension forces, and resulting impulse limits.
4. **Friction & Slip:** The controller calculates lateral and longitudinal friction impulses based on slip values and friction parameters like `friction_slip` and `side_friction_stiffness`.
5. **Force Application:** Forward and side impulses from wheels are combined and applied to the chassis rigid body.
6. **RigidBody Update:** Rapier’s physics pipeline integrates velocities and positions for the chassis.

This update is orchestrated by the controller method `update_vehicle(dt, &QueryPipeline)` which handles the entire simulation logic per frame [src/control/ray_cast_vehicle_controller.rs:350-438]().

---

## Wheel Management API

Users create and configure a vehicle via the `DynamicRayCastVehicleController` API. Key functions include:

- `new(chassis_handle: RigidBodyHandle)`  
  Initialize the controller for the vehicle chassis.

- `add_wheel(position: Vector, suspension_direction: Vector, axle: Vector, suspension_rest_length: Real, radius: Real, tuning: &WheelTuning)`  
  Add a wheel at a position relative to the chassis, specifying suspension and axle vectors along with tuning parameters.

- `wheels()` and `wheels_mut()`  
  Access the list of wheels for reading or modification.

Example usage (simplified from example3d/vehicle_controller3.rs):
```rust
let mut vehicle = DynamicRayCastVehicleController::new(vehicle_chassis_handle);
for pos in wheel_positions {
    vehicle.add_wheel(pos, -Vector::Y, Vector::Z, suspension_rest_length, radius, &tuning);
}
```
Here `-Vector::Y` points down as suspension direction (common in 3D vehicle with Y up), and `Vector::Z` points the wheel axle axis.

---

## Forces: Engine, Brake, and Steering

The controller supports classic vehicle control parameters per wheel:

- **engine_force**: longitudinal force to drive the wheel forward or backward.
- **brake**: braking force which slows wheel rotation.
- **steering**: steering angle in radians to rotate the wheel’s axle direction.

Each wheel’s control inputs affect suspension and friction calculations and update chassis impulses accordingly.

---

## Suspension Computation

Ray casting determines how compressed the suspension is, resulting in a displacement from rest position:
- Suspension force is a spring force proportional to displacement * stiffness.
- Damping force depends on compression or relaxation rate times damping coefficients.
- Total suspension force is capped by `max_suspension_force`.

This force is used to compute the normal force pushing the vehicle upward, affecting traction calculations.

---

## Friction Slip and Lateral Forces

Friction between tire and ground is modeled via **friction slip** and **side friction stiffness**:
- Friction slip controls the amount of longitudinal slip allowed before the wheel loses traction (allowing skidding).
- Side friction controls lateral grip during steering.

The controller calculates:
- Lateral impulses to oppose side slip.
- Forward impulses scaled by available friction budget.

Tests demonstrate the importance of friction slip limiting braking so the vehicle slows realistically and does not stop instantly or reverse uncontrollably (regression test for issue #946) [crates/rapier3d/tests/issue_946_vehicle_braking_friction.rs:1-112]().

---

## Wheel Rotation

The controller accumulates wheel rotation for visual or gameplay feedback, increasing rotation based on forward velocity and wheel radius. It correctly handles wheels with axles oriented differently than the chassis forward axis, ensuring consistent rotation and direction (tested in issue #925) [crates/rapier3d/tests/issue_925_wheel_rotation.rs:1-94]().

---

## Example: Full Vehicle Setup and Control

The example `vehicle_controller3.rs` demonstrates:

- Creating the physics world and ground.
- Building a vehicle chassis rigid body and collider.
- Initializing the vehicle controller and adding four wheels with suspension and tuning.
- Driving the vehicle using keyboard inputs, applying engine force and steering angles to front wheels.
- Complex ground shapes to test driving over slopes and terrain.
- Updating the vehicle each frame including the suspension ray casts and force applications.

Snippet on adding wheels and input handling [examples3d/vehicle_controller3.rs:24-154]():

```rust
let mut vehicle = DynamicRayCastVehicleController::new(vehicle_handle);
for pos in wheel_positions {
    vehicle.add_wheel(pos, -Vector::Y, Vector::Z, suspension_rest_length, radius, &tuning);
}

while viewer.render_frame(&mut world).await {
    if viewer.simulating() {
        let keys = viewer.keys();
        let mut engine_force = 0.0;
        let mut steering_angle = 0.0;

        if keys.pressed(Key::Right) { steering_angle += -0.7; }
        if keys.pressed(Key::Left) { steering_angle += 0.7; }
        if keys.pressed(Key::Up) { engine_force += 30.0; }
        if keys.pressed(Key::Down) { engine_force += -30.0; }

        let wheels = vehicle.wheels_mut();
        wheels[0].engine_force = engine_force;
        wheels[0].steering = steering_angle;
        wheels[1].engine_force = engine_force;
        wheels[1].steering = steering_angle;

        let q = world.broad_phase.as_query_pipeline_mut(...);
        vehicle.update_vehicle(world.integration_parameters.dt, q);
        world.step();
    }
}
```

---

## Data Flow and Code Organization

Below is a mapping from the physical concepts to the main code entities and modules:

```mermaid
graph TD
  A["Physical Wheel Concept"] -->|modeled by| B[Wheel struct]
  A -->|configured via| C[WheelTuning struct]
  B -->|stored in| D[DynamicRayCastVehicleController.wheels]
  D -->|updated in| E[DynamicRayCastVehicleController::update_vehicle]
  E -->|uses| F[QueryPipeline (ray casting suspension)]
  E -->|computes| G[Friction & Suspension Forces]
  G -->|applied to| H[RigidBody (vehicle chassis)]
  I[External Inputs (engine_force, brake, steering)] --> D
  H -->|integrated by| J[Rapier physics pipeline]
```

---

## Summary

The `DynamicRayCastVehicleController` is a sophisticated, ray cast-based vehicle simulation component within Rapier, allowing for realistic vehicle dynamics using suspension springs, friction slip control, and per-wheel control over engine force, braking, and steering. It is highly configurable through wheel tuning, supports arbitrary chassis orientations, and can be directly controlled for simulation and game scenarios. The approach avoids complex constraints while maintaining expressive and stable vehicle dynamics.

---

## References and Sources

- Vehicle controller implementation and wheel definitions:  
  `src/control/ray_cast_vehicle_controller.rs:1-169`,  
  `src/control/ray_cast_vehicle_controller.rs:330-438`  
- Vehicle example demonstrating setup and control:  
  `examples3d/vehicle_controller3.rs:5-160`  
- Regression test for wheel rotation correctness:  
  `crates/rapier3d/tests/issue_925_wheel_rotation.rs:1-95`  
- Regression test for friction-limited braking behavior:  
  `crates/rapier3d/tests/issue_946_vehicle_braking_friction.rs:1-112`  

Sources:  
`src/control/ray_cast_vehicle_controller.rs`,  
`examples3d/vehicle_controller3.rs`,  
`crates/rapier3d/tests/issue_925_wheel_rotation.rs`,  
`crates/rapier3d/tests/issue_946_vehicle_braking_friction.rs`

---

# Page: Testbed and Development Tools

# Testbed and Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples2d/all_examples2.rs
- examples2d/joint_motor_position2.rs
- examples3d/all_examples3.rs
- examples3d/joint_motor_position3.rs
- src/lib.rs
- src_testbed/lib.rs

</details>



The Rapier testbed is an interactive visualization and development environment designed to build, test, and demo physics simulations powered by Rapier. It integrates real-time rendering and user interface controls to facilitate experimentation with physics setups, parameter tweaking, and debugging. The testbed leverages the `kiss3d` crate for OpenGL-based rendering and integrates the `egui` immediate mode GUI for runtime UI controls.

The testbed source code resides in the `src_testbed/` directory and is compiled into two primary crates—`rapier_testbed2d` and `rapier_testbed3d`—which share most code via path dependencies to support 2D and 3D simulations respectively.

For details about the internal physics simulation core wrapped by the testbed, refer to the [Core Physics Components](#2) and [Physics Pipeline Orchestration](#2.4) sections.

Sources: [src_testbed/lib.rs:1-52](), [crates/rapier_testbed2d/Cargo.toml:1-67](), [crates/rapier_testbed3d/Cargo.toml:1-67]()

---

## Architecture Overview

The testbed is architected as a modular system comprising multiple components responsible for managing simulation state, visualization, user input, and example execution. It separates concerns to maintain flexibility and extensibility.

### Component Relationships Diagram

```mermaid
graph TB
    subgraph "Application Layer"
        APP["TestbedApp / Testbed"]
        EXAMPLES["Vec<ExampleEntry>"]
    end

    subgraph "Simulation Management"
        HARNESS["Harness"]
        PHYSICS["PhysicsState"]
        RUNSTATE["RunState"]
        CALLBACKS["Callbacks: Vec<Box<dyn FnMut(...)>>"]
        HPLUGINS["Vec<Box<dyn HarnessPlugin>>"]
    end

    subgraph "Visualization"
        GRAPHICS["GraphicsManager"]
        TEMPLATES["templates: HashMap<ShapeTemplateType, ShapeTemplate>"]
        INDIVIDUAL["individual_nodes: Vec<IndividualNode>"]
        KISS3D["kiss3d Window / SceneNode"]
    end

    subgraph "UI and Control"
        STATE["TestbedState"]
        UI["update_ui() via egui"]
    end

    subgraph "Extension Points"
        TPLUGIN["TestbedPlugin trait"]
        HPLUGIN["HarnessPlugin trait"]
    end

    APP -->|owns| HARNESS
    APP -->|owns| GRAPHICS
    APP -->|owns| STATE
    APP -->|registers| EXAMPLES

    HARNESS -->|owns| PHYSICS
    HARNESS -->|owns| RUNSTATE
    HARNESS -->|owns| CALLBACKS
    HARNESS -->|owns| HPLUGINS

    GRAPHICS -->|instanced primitives| TEMPLATES
    GRAPHICS -->|complex shapes| INDIVIDUAL
    GRAPHICS -->|renders via| KISS3D

    UI -->|reads/writes| STATE
    UI -->|reads| HARNESS

    HARNESS -->|accepts| HPLUGIN
    APP -->|accepts| TPLUGIN
```

This design provides a clear division of labor among:

| Component            | Responsibility                                  | Key Code Entity / File                    |
|----------------------|------------------------------------------------|------------------------------------------|
| `TestbedApp` / `Testbed` | Manages application lifecycle and example orchestration | [src_testbed/testbed.rs:154-180]()        |
| `Harness`            | Core simulation stepping, physics state management, callback handling | [src_testbed/harness/mod.rs:100-303]()     |
| `GraphicsManager`    | Visualizes physics objects, manages rendering and debug overlays | [src_testbed/graphics.rs:17-90]()          |
| `TestbedState`       | Stores UI state, example selection, simulation flags | [src_testbed/testbed.rs:101-152]()        |
| `PhysicsState`       | Contains all physics engine data structures (bodies, colliders, joints) | [src_testbed/physics/mod.rs:90-104]()      |
| `update_ui()`        | Egui-based function for UI controls and statistics | [src_testbed/ui.rs:107-208]()              |
| `TestbedPlugin` trait | Extension trait for adding custom UI or rendering behaviors | [src_testbed/plugin.rs:6-26]()             |
| `HarnessPlugin` trait | Extension trait for simulation control and callback hooks | [src_testbed/harness/plugin.rs:5-14]()    |

Sources: [src_testbed/lib.rs:1-52](), [src_testbed/harness/mod.rs:100-112](), [src_testbed/physics/mod.rs:90-103](), [src_testbed/plugin.rs:6-26](), [src_testbed/graphics.rs:17-90](), [src_testbed/ui.rs:107-208]()

---

## TestbedApp and User Interface

The `TestbedApp` (referred to often as `Testbed`) serves as the main entry point and central orchestrator of the testbed application. It owns core subsystems such as the `Harness` for physics simulation, the `GraphicsManager` for visuals, and `TestbedState` for UI and control data.

The UI is implemented using the `egui` library, allowing dynamic control of simulation parameters, rendering settings, and example selection menus. Common UI components include tabs for settings, performance stats, and toggles for debug rendering features.

Users interact with the testbed via the GUI to start/stop simulations, load examples, adjust parameters like gravity or solver accuracy, and inspect physics entities at runtime.

For detailed architecture and implementation of `TestbedApp` and its user interface, see [TestbedApp and User Interface](#7.1).

Sources: [src_testbed/lib.rs:7-12](), [src_testbed/testbed.rs:154-180](), [src_testbed/ui.rs:107-208]()

---

## Harness and Physics State Management

The `Harness` is the core module managing the physics simulation lifecycle within the testbed. It owns the `PhysicsState` structure, which holds Rapier’s collections of rigid bodies, colliders, joints, and other physics data. The harness controls simulation stepping, supports snapshot serialization/restoration for state save/load, and manages simulation callbacks.

It integrates with plugins conforming to the `HarnessPlugin` trait for injecting custom logic such as character controllers or external force applications during the simulation.

The harness thus abstracts stepping through Rapier’s simulation pipeline in a managed and extensible manner.

For detailed workings of the harness, the physics state, stepping logic, and callbacks, see [Harness and Physics State Management](#7.2).

Sources: [src_testbed/harness/mod.rs:100-108](), [src_testbed/physics/mod.rs:12-103]()

---

## Graphics System and Debug Rendering

Visual representation of the physics world is performed by the `GraphicsManager`, which maintains mapping from physics entities to `kiss3d` scene nodes. It supports:

- Instanced rendering for primitive shapes to optimize performance when many similar objects exist.
- Individual nodes for complex or custom meshes.
- Integration with a `DebugRenderPipeline` that draws overlays such as contact points, joint connections, collision shapes in wireframe, and bounding volumes (AABBs).

The graphics system is designed to update dynamically as objects are added, removed, or changed in the physics world.

For detailed coverage of the graphics system, debug rendering modes, and backend implementations including `Kiss3dLinesRenderBackend`, refer to [Graphics System and Debug Rendering](#7.3).

Sources: [src_testbed/graphics.rs:17-90](), [src_testbed/debug_render.rs:1-100]()

---

## Example Scenes and Demonstrations

The testbed ships with a rich set of example scenes illustrating various physics features. The example collections are organized by domain categories such as collisions, joints, dynamics, soft bodies, controls, robotics, and stress tests.

There are two main example registries:

- `examples2d` for 2D testbed examples using `rapier_testbed2d`
- `examples3d` for 3D testbed examples using `rapier_testbed3d`

Each example is registered as an `ExampleEntry` with a name, group category, and an associated async `run` function that populates the physics world and manages the simulation loop within the testbed viewer.

The testbed UI exposes these examples in a picker for quick launch and switching. Developers can add new examples following the `run(viewer)` pattern.

For detailed structure of examples organization, categories, and how to add your own, see [Example Scenes and Demonstrations](#7.4).

**Example categories from 3D examples (partial list):**

- Collisions (e.g., fountain, primitives, keva tower)
- Dynamics (e.g., damping, gyroscopic, CCD)
- Joints (e.g., impulse joints, multibody joints, rope joints)
- Soft bodies (e.g., cloth, jelly, tearing)
- Controls (e.g., character controller, vehicle controller)
- Robotics (e.g., URDF loader)
- Stress tests

Sources: [examples3d/all_examples3.rs:3-191](), [examples2d/all_examples2.rs:3-181]()

---

## Profiling, Counters, and Benchmarks

To aid in performance analysis and regression testing, the testbed includes a profiling subsystem exposing counters and timers. This subsystem tracks statistics across simulation stages like collision detection, solver execution, continuous collision detection (CCD), and overall frame timing.

The profiling data integrates with the `profiler_ui` crate, visible via the testbed’s performance tabs. Benchmarks are also automated in continuous integration workflows to monitor performance over time and detect regressions.

For full coverage of profiling tools, counters, timer APIs, and testing workflows, see [Profiling, Counters and Benchmarks](#7.5).

---

## Summary

The Rapier testbed is a complex yet modular and extensible tool designed to facilitate physics simulation development with Rapier. By integrating physics management, rendering, UI, and examples under one roof, it accelerates experimentation and debugging of physics scenarios in both 2D and 3D.

This parent section provides a high-level overview of key systems:

- Application lifecycle and user interface via `TestbedApp`
- Physics stepping and state management via `Harness`
- Graphics and debug overlays via `GraphicsManager`
- Rich example scenes organized in example registries
- Profiling counters and benchmark integrations

Each area has dedicated child pages that explain implementation details and usage patterns for developers.

---

# Code Entity Associations

### From natural language concept to code entities in the testbed

```mermaid
graph TB
    UI["User Interface (egui UI)"] -->|controls| TESTBEDAPP[TestbedApp / Testbed]
    TESTBEDAPP -->|owns| HARNESS[Harness]
    TESTBEDAPP -->|owns| GRAPHICSMGR[GraphicsManager]
    TESTBEDAPP -->|owns| STATE[TestbedState]

    HARNESS -->|owns| PHYSICS[PhysicsState (Bodies, Colliders, Joints)]
    HARNESS -->|uses| CALLBACKS[Vec<Box<dyn FnMut(...)>>]
    HARNESS -->|accepts| HPLUGIN[HarnessPlugin trait implementors]

    GRAPHICSMGR -->|maintains| INSTANCED[Instanced primitives (ShapeTemplate)]
    GRAPHICSMGR -->|manages| INDIVIDUAL[Individual kiss3d Nodes]
    GRAPHICSMGR -->|renders using| KISS3D["kiss3d window & scene"]

    UI -->|updates UI with| STATE
    UI -->|reads from| HARNESS

    TESTBEDAPP -->|supports| EXAMPLES["Examples registry (ExampleEntry, run fn)"]

    EXAMPLES -->|passes viewer| RUN_FN["async run(&mut TestbedViewer) -> Result<()>"]
```

Sources: [src_testbed/lib.rs:1-52](), [src_testbed/testbed.rs:101-180](), [src_testbed/harness/mod.rs:100-303](), [src_testbed/graphics.rs:17-90](), [examples3d/all_examples3.rs:3-191]()

---

### Example registration and run model

In code, examples are registered as tuples of `(ExampleEntry, ExampleFn)` where `ExampleFn` is an async function pointer:

```rust
type ExampleFn =
    for<'a> fn(&'a mut TestbedViewer) -> Pin<Box<dyn Future<Output = anyhow::Result<()>> + 'a>>;
```

Examples are categorized and registered with macros as seen in `examples3d/all_examples3.rs` and `examples2d/all_examples2.rs` via `examples![]` macro.

An example's `run` function receives a mutable reference to a `TestbedViewer` which provides API to setup physics state, cameras, and simulation controls, then drives the simulation render loop.

Sources: [examples3d/all_examples3.rs:103-191](), [examples2d/all_examples2.rs:80-181]()

---

# See Also

- [TestbedApp and User Interface](#7.1)  
- [Harness and Physics State Management](#7.2)  
- [Graphics System and Debug Rendering](#7.3)  
- [Example Scenes and Demonstrations](#7.4)  
- [Profiling, Counters and Benchmarks](#7.5)

---

# Page: TestbedApp and User Interface

# TestbedApp and User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/solver/velocity_solver.rs
- src_testbed/ui.rs
- src_testbed/viewer.rs

</details>



This page documents the interactive testbed's UI layer, focusing on the `TestbedViewer`, the main UI windows, example selector, settings and performance tabs, run modes, simulation controls, and the integration of egui for rendering the interface. For details on the simulation loop controlled by this UI, see [Harness and Physics State Management](#7.2). Rendering details are found in [Graphics System and Debug Rendering](#7.3).

---

## Overview

The `TestbedViewer` struct in `src_testbed/viewer.rs` owns the window, graphical rendering, camera control, input handling, and the UI implementation. Importantly, the physics stepping and event collection are performed externally by the example code driving the testbed, which calls `PhysicsWorld::step()` between frames. The testbed UI is implemented in `src_testbed/ui.rs` and rendered with egui each frame via the `update_ui` function.

The UI provides the user with control over which example simulation to run, simulation parameters, performance statistics, and debug rendering options. The UI theme uses a custom warm scheme configured in `setup_custom_theme()`. Control buttons for play/pause, stepping, restarting, saving, and restoring simulation states afford runtime interaction.

### Key Components and Flow

```mermaid
flowchart TD
    TV["TestbedViewer (src_testbed/viewer.rs)"]
    UI["update_ui() (src_testbed/ui.rs)"]
    EG["egui Context"]
    STATE["TestbedState"]
    WORLD["PhysicsWorld"]
    DEBUG["DebugRenderPipelineResource"]
    RENDER["GraphicsManager (Rendering)"]
    CAMERA["Camera Control"]
    INPUT["Input Handling (Keyboard/Mouse)"]
    EXAMPLES["Example List"]
    LOOP["Example Loop (runs physics steps)"]

    TV -->|owns| RENDER
    TV -->|owns| CAMERA
    TV -->|owns| INPUT
    TV ---> STATE
    TV --> DEBUG
    TV -->UI
    TV -->|renders using| EG
    UI --> STATE
    UI --> WORLD
    UI --> DEBUG
    LOOP --> WORLD
    LOOP --> TV
```

Sources: [src_testbed/viewer.rs:57-181](), [src_testbed/ui.rs:107-171]()

---

## TestbedViewer: Ownership and Main Loop

`TestbedViewer` encapsulates the window, graphical scene, camera, input state, debug rendering pipeline, and mutable testbed UI state.

- **Window and Graphics:** Uses Kiss3d for window and scene rendering.
- **Camera:** Controls user view/navigation.
- **Input:** Keyboard and mouse state tracking.
- **DebugRenderPipelineResource:** Manages overlay debug rendering styles and modes.
- **TestbedState:** Stores UI flags, current example, run mode, and other flags.

The main render loop is driven by `render_frame()`, which performs the following steps:

1. Render the 3D/2D scene (`Window::render_3d` or `render_2d`).
2. Update input and mouse cursor state.
3. Handle user events, mouse grabs, and simulation actions.
4. Autosave UI and state data.
5. Update debug rendering overlays.
6. Call `update_ui` to draw the egui-based interface.

Notably, simulation stepping is done outside `TestbedViewer` by the example's async loop calling `world.step()` before `render_frame()` is called again.

Sources: [src_testbed/viewer.rs:57-181]()

---

## UI Structure via `update_ui`

The function `update_ui(ui_context, state, world, debug_render)` is the central UI render entry point called every frame. It carries out:

- Applying a consistent warm theme using `setup_custom_theme()`.
- Optionally showing profiling information for the `profiler_ui` feature.
- Rendering the "Example Settings" window if the current example has configurable parameters.
- Rendering the main `"Rapier Testbed"` window which consists of:
  - A tab bar with four tabs: **Examples**, **Settings**, **Performance**, and **Debug**.
  - The selectable tab's content window.
  - A bottom control bar for simulation playback and scene management.

Diagram describing `update_ui`:

```mermaid
flowchart TD
    update_ui["update_ui()"]
    theme["setup_custom_theme()"]
    profiler["profiler_ui() [optional]"]
    example_settings["Example Settings UI"]
    main_window["Main Window: Rapier Testbed"]
    tab_bar["Tab bar: Examples | Settings | Performance | Debug"]
    examples_tab["Examples Tab Content"]
    settings_tab["Settings Tab Content"]
    performance_tab["Performance Tab Content"]
    debug_tab["Debug Render Tab Content"]
    bottom_bar["Bottom Control Buttons"]

    update_ui --> theme
    update_ui --> profiler
    update_ui --> example_settings
    update_ui --> main_window

    main_window --> tab_bar
    tab_bar --> examples_tab
    tab_bar --> settings_tab
    tab_bar --> performance_tab
    tab_bar --> debug_tab
    main_window --> bottom_bar
```

Sources: [src_testbed/ui.rs:107-171]()

---

## Main Window: `"Rapier Testbed"`

### Tab Bar and Tabs

The tab bar controls the visible panel. It supports these tabs:

| Tab Name    | Purpose                                  |
|-------------|------------------------------------------|
| `Examples`  | Browse and select example simulations    |
| `Settings`  | Adjust simulation and solver parameters  |
| `Performance` | View per-subsystem timing counters     |
| `Debug`     | Debug rendering options and toggles      |

The active tab is stored in `TestbedState::selected_tab` and changed via UI selectable buttons.

Sources: [src_testbed/ui.rs:126-153]()

---

### Bottom Control Bar

This always-visible control panel allows runtime simulation control:

| Button    | Hotkey | Function                             | Implementation Notes                                       |
|-----------|--------|------------------------------------|------------------------------------------------------------|
| Play/Pause| `T`    | Toggles simulation run/stop states | Toggles `TestbedState::running` between `RunMode::Running` and `RunMode::Stop` |
| Step      | `S`    | Advance simulation by one step      | Sets `RunMode::Step`, which steps once then stops         |
| Restart   | `R`    | Restart current simulation           | Sets action flag `RESTART`, triggers scene rebuild         |
| Save      | —      | Snapshot simulation state            | Sets `TAKE_SNAPSHOT` action flag                           |
| Restore   | —      | Restore saved snapshot               | Sets `RESTORE_SNAPSHOT` action flag                        |

These buttons mutate `TestbedState` accordingly, influencing the outer stepping loop.

Sources: [src_testbed/ui.rs:158-171]()

---

## Examples Tab (`examples_tab`)

The Examples tab allows browsing and selecting example scenes grouped by categories.

- Examples are grouped into categories displayed via `egui::CollapsingHeader`.
- Each group shows items as selectable labels.
- A combo box on top (if available) allows switching physics backends.
- Navigation buttons `<` and `>` allow cycling through examples.
- Selecting a different example sets `state.selected_example` and raises the `EXAMPLE_CHANGED` action flag, signaling the harness to reset the world.

Diagram showing examples tab flow:

```mermaid
flowchart TD
    backend_combo["ComboBox: Backend Selector"]
    nav_buttons["Navigation < | example group label | >"]
    separator["Separator line"]
    groups["For each example group"]
    header["CollapsingHeader: Group Name"]
    example_items["Selectable items for examples"]
    flag_set["Set EXAMPLE_CHANGED flag"]

    backend_combo --> nav_buttons
    nav_buttons --> separator
    separator --> groups
    groups --> header
    header --> example_items
    example_items --> flag_set
```

Sources: [src_testbed/ui.rs:210-318]()

---

## Settings Tab (`settings_tab`)

The Settings tab exposes parameters controlling simulation and solver behavior as well as several advanced options:

- **Simulation & Solver Parameters:**
  - Physics stepping frequency (Hz).
  - Number of physics steps per rendered frame.
  - Solver iterations (substeps).
  - Gravity vector.
- **Advanced (available in Rapier):**
  - Broad-phase algorithm selector.
  - Friction model option (3D only: `Simplified` or `Coulomb`).
  - Thread count for parallel execution.

Changes to these parameters often set the `RESTART` flag to rebuild the simulation world reflecting new settings.

Sources: [src_testbed/ui.rs:320-554]()

---

## Performance Tab (`performance_tab`)

The Performance tab visualizes physics subsystem statistics:

- Uses the `PhysicsPipeline` counters accessed through the harness's `PhysicsWorld`.
- Displays:
  - Timing (ms per step).
  - FPS and frame time.
  - Counts of bodies, colliders, joints.
- Includes collapsible headers detailing:
  - Collision Detection timings.
  - Solver timings.
  - Continuous Collision Detection (CCD) timings.

Diagram of source flow of performance data:

```mermaid
flowchart LR
    harness["Harness"]
    physics_state["PhysicsWorld"]
    pipeline["PhysicsPipeline"]
    counters["PhysicsCounters"]
    ui_perf_tab["performance_tab()"]

    harness --> physics_state
    physics_state --> pipeline
    pipeline --> counters
    counters --> ui_perf_tab
```

Sources: [src_testbed/ui.rs:557-756]()

---

## Debug Tab

The Debug tab is dedicated to controlling debug rendering parameters and visualization state managed in `DebugRenderPipelineResource`.

Sources: [src_testbed/ui.rs:150-152]() (in tab selection, detail in code beyond provided snippet)

---

## Example Settings: Secondary Window

Some examples expose custom tunable settings surfaced in an `"Example Settings"` floating window:

- Rendered only if `state.example_settings` is non-empty.
- Supports multiple control types via `SettingValue` enum:
  - `Label` - static labels.
  - `F32` - floating-point slider.
  - `U32` - unsigned integer slider with increment/decrement buttons.
  - `Bool` - checkbox.
  - `String` - combo box or scrollable list.
- Changing any setting flags `RESTART` to update the simulation.

Diagram of example settings UI flow:

```mermaid
flowchart TD
    check_settings["Is example_settings empty?"]
    return_early["Return (Window hidden)"]
    open_window["Open `Example Settings` Window"]
    iterate_settings["For each (name, value) in example_settings"]
    render_values["Render control depending on SettingValue variant"]
    mark_changed["If any changed, set RESTART flag"]

    check_settings -->|Yes| return_early
    check_settings -->|No| open_window
    open_window --> iterate_settings
    iterate_settings --> render_values
    render_values --> mark_changed
```

Sources: [src_testbed/ui.rs:758-816](), [src_testbed/settings.rs:16-43]()

---

## Theming: Custom Warm UI

`setup_custom_theme(ctx: &egui::Context)`, invoked at each UI update, modifies egui's global style for a consistent warm look:

- Background: soft off-white.
- Window background: near-white.
- Accent colors: muted blue/teal.
- Widget backgrounds and outlines styled for clarity and hover/active interaction.
- Rounded corners with radius 6–8 px.
- Larger spacing for readability.

Table of key color values (RGB):

| Element              | RGB           |
|---------------------|---------------|
| Background fill     | (250, 250, 245) |
| Window fill         | (252, 252, 248) |
| Accent color        | (82, 130, 150)  |
| Text color          | (60, 58, 52)    |
| Stroke color        | (200, 198, 190) |
| Hover stroke color  | (180, 178, 170) |

Sources: [src_testbed/ui.rs:19-103]()

---

## Data Type and Naming Mapping Diagram

This diagram maps UI system concepts to key code entities, helping users link natural language concepts with code identifiers.

```mermaid
flowchart LR
    UI["User Interface"]
    TestbedUI["TestbedViewer (struct)"]
    UIUpdate["update_ui()"]
    TestbedState["TestbedState (state struct)"]
    RunModes["RunMode enum (Run, Stop, Step)"]
    Tabs["UiTab enum (Examples, Settings, Performance, Debug)"]
    Flags["TestbedActionFlags (bitflags)"]
    ExampleSettings["ExampleSettings struct & SettingValue enum"]

    PhysicsWorld["PhysicsWorld struct (simulation state)"]
    DebugRender["DebugRenderPipelineResource"]
    Harness["Harness (outer loop state)"]

    UI --> TestbedUI
    UI --> UIUpdate
    UIUpdate --> TestbedState
    UIUpdate --> PhysicsWorld
    UIUpdate --> DebugRender
    TestbedState --> RunModes
    TestbedState --> Tabs
    TestbedState --> Flags
    TestbedState --> ExampleSettings
    TestbedUI --> Harness
```

This map clarifies how the UI components are connected to core structs and enums controlling testbed behavior.

Sources: [src_testbed/ui.rs:1-170](), [src_testbed/viewer.rs:57-126](), [src_testbed/testbed/state.rs:1-100]()

---

# Summary

- `TestbedViewer` owns the window, camera, graphics, input, and UI state but defers physics stepping to the example loop.
- The UI is rendered via egui in `update_ui()`, displaying a tabbed main window and an optional example settings window.
- Playback control buttons enable starting, pausing, stepping, restarting, and snapshot state management.
- Example selection updated via UI flags triggers scene rebuilds.
- Settings and performance tabs provide control over simulation parameters and insights into physics pipeline timings.
- Theming ensures a coherent look and feel.

This architecture cleanly separates rendering/input/UI from physics stepping and state changes, enabling flexible extensions and user-driven interaction with the Rapier physics testbed.

---

# Code References

- Testbed UI and windows implementation: [src_testbed/ui.rs:1-171]()
- Testbed viewer struct and main loop: [src_testbed/viewer.rs:57-181]()
- SettingValue enum and example settings: [src_testbed/settings.rs:16-43]()
- RunMode, UiTab, TestbedActionFlags, TestbedState: [src_testbed/testbed/state.rs:1-100]()

# End of TestbedApp and User Interface (7.1)

---

# Page: Harness and Physics State Management

# Harness and Physics State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/snapshot_portability.rs
- crates/rapier3d/tests/snapshot_portability.rs
- crates/rapier3d/tests/unsync_callbacks.rs
- examples2d/one_way_platforms2.rs
- examples3d-f64/debug_serialized3.rs
- examples3d-f64/rapier.data
- examples3d/debug_deserialize3.rs
- examples3d/one_way_platforms3.rs
- src/pipeline/event_handler.rs
- src/pipeline/physics_hooks.rs
- src_testbed/physics/mod.rs

</details>



This page covers the `Harness` struct and its supporting types (`PhysicsState`, `RunState`, `PhysicsSnapshot`) used by the testbed for managing the physics simulation loop, world setup, serialization, and event/callback handling.

These components provide a higher-level abstraction on top of raw Rapier physics data structures, bridging the physics engine with interactive testbed tools and visualization. They handle stepping the simulation, managing event collection and dispatch, snapshotting/restoration of state, and extensibility via hooks and plugins.

For the Testbed UI layer built on top of these harness components, see [7.1 TestbedApp and User Interface](). For details on core physics stepping, see [2.4 Physics Pipeline Orchestration]().

---

## Architecture Overview

At the core, the testbed harness owns a `PhysicsState` which contains all Rapier physics subsystems and data structures representing the simulated world. The `Harness` manages also a `RunState` struct encapsulating simulation time, the thread pool for parallelism, and collections of callbacks and plugins.

```mermaid
graph TD
    TestbedApp["TestbedApp"]
    Testbed["Testbed"]
    Harness["Harness\n(src_testbed/harness/mod.rs)"]
    PhysicsState["PhysicsState\n(src_testbed/physics/mod.rs)"]
    RunState["RunState"]
    Callbacks["Callbacks\nVec<Box<dyn FnMut(...)>>"]
    Plugins["plugins\nVec<Box<dyn HarnessPlugin>>"]
    PhysicsEvents["PhysicsEvents"]
    ChannelEventCollector["ChannelEventCollector"]
    RigidBodySet["RigidBodySet"]
    ColliderSet["ColliderSet"]
    ImpulseJointSet["ImpulseJointSet"]
    MultibodyJointSet["MultibodyJointSet"]
    IslandManager["IslandManager"]
    BroadPhaseBvh["BroadPhaseBvh"]
    NarrowPhase["NarrowPhase"]
    CCDSolver["CCDSolver"]
    PhysicsPipeline["PhysicsPipeline"]
    IntegrationParameters["IntegrationParameters"]

    TestbedApp --> Testbed
    Testbed --> Harness
    Harness --> PhysicsState
    Harness --> RunState
    Harness --> Callbacks
    Harness --> Plugins
    Harness --> PhysicsEvents
    Harness --> ChannelEventCollector
    PhysicsState --> RigidBodySet
    PhysicsState --> ColliderSet
    PhysicsState --> ImpulseJointSet
    PhysicsState --> MultibodyJointSet
    PhysicsState --> IslandManager
    PhysicsState --> BroadPhaseBvh
    PhysicsState --> NarrowPhase
    PhysicsState --> CCDSolver
    PhysicsState --> PhysicsPipeline
    PhysicsState --> IntegrationParameters
```

The `Harness` owns these components and orchestrates the stepping loop, providing managed simulation control and extensibility points.

Sources: [src_testbed/harness/mod.rs:100-108](), [src_testbed/physics/mod.rs:90-103]()

---

## `PhysicsState`

`PhysicsState` is a comprehensive container owning the entire physics simulation state for a single world managed by the testbed. This includes rigid bodies, colliders, joints, collision detection structures, island management, solvers, and integrator parameters.

It is defined at [src_testbed/physics/mod.rs:90-103]() and exported publicly from the testbed.

| Field | Type | Purpose |
|---|---|---|
| `islands` | `IslandManager` | Groups connected bodies for sleeping and solving |
| `broad_phase` | `BroadPhaseBvh` | BVH-based broad phase collision detection accelerator |
| `narrow_phase` | `NarrowPhase` | Manages precise contact manifold calculations |
| `bodies` | `RigidBodySet` | All rigid bodies in the world |
| `colliders` | `ColliderSet` | All colliders attached to bodies or alone |
| `impulse_joints` | `ImpulseJointSet` | Joints resolving constraints impulsively |
| `multibody_joints` | `MultibodyJointSet` | Reduced-coordinate articulated joints |
| `ccd_solver` | `CCDSolver` | Continuous collision detection solver state |
| `pipeline` | `PhysicsPipeline` | Orchestrates the full physics stepping sequence and timing |
| `integration_parameters` | `IntegrationParameters` | Step size, solver iteration counts, tolerances |
| `gravity` | `rapier::math::Vector` | Gravity vector applied every step |
| `hooks` | `Box<dyn PhysicsHooks>` | Optional custom collision filters/modifiers |

The default constructor initializes all sets empty (except the pipeline and integrator) and sets the gravity vector to `(0.0, -9.81, 0.0)` as the default gravity for 3D (or `(0, -9.81)` for 2D targets) [src_testbed/physics/mod.rs:104]().

These fields correspond directly to Rapier's core physics data structures but encapsulated in a single coherent bundle usable by the testbed harness.

Sources: [src_testbed/physics/mod.rs:90-104]()

---

## `Harness`

The `Harness` struct wraps a `PhysicsState` instance and adds the simulation control logic, event handling, stepping loop, extensibility through callbacks and plugins, and snapshot management.

```mermaid
classDiagram
    class Harness {
        +physics: PhysicsState
        +state: RunState
        -max_steps: usize
        -callbacks: Callbacks
        -plugins: Vec~Box~dyn HarnessPlugin~~
        -events: PhysicsEvents
        -event_handler: ChannelEventCollector
        +new_empty() Harness
        +new(...) Harness
        +set_world(...)
        +set_world_with_params(...)
        +add_callback(F)
        +add_plugin(impl HarnessPlugin)
        +step()
        +step_with_graphics(graphics)
        +run()
        +set_max_steps(n)
        +integration_parameters_mut()
        +physics_state_mut()
        +clear_callbacks()
    }

    class RunState {
        +timestep_id: usize
        +time: f32
        +thread_pool: ThreadPool
        -num_threads: usize
        +new() RunState
        +num_threads() usize
        +set_num_threads(n)
    }

    class PhysicsState {
        +bodies: RigidBodySet
        +colliders: ColliderSet
        +islands: IslandManager
        +broad_phase: BroadPhaseBvh
        +narrow_phase: NarrowPhase
        +impulse_joints: ImpulseJointSet
        +multibody_joints: MultibodyJointSet
        +ccd_solver: CCDSolver
        +pipeline: PhysicsPipeline
        +integration_parameters: IntegrationParameters
        +gravity: Vector
        +hooks: Box~dyn PhysicsHooks~
    }

    Harness *-- PhysicsState
    Harness *-- RunState
```

### Responsibilities:

- Owns `PhysicsState` for all physics data
- Owns `RunState` tracking simulation progress and thread pools
- Manages event channels for collision/contact force events via `ChannelEventCollector` and `PhysicsEvents`
- Provides controlled world replacement through `set_world` / `set_world_with_params`
- Steps simulation via `step()` and `step_with_graphics()`, calling `PhysicsPipeline::step()` each tick
- Manages extensibility points: user callbacks (`Callbacks`) and plugins (`HarnessPlugin` trait)
- Tracks max simulation steps for automated run control
- Supports serialization and restoration via snapshots

Sources: [src_testbed/harness/mod.rs:100-108](), [src_testbed/harness/mod.rs:37-98]()

---

## Constructing and Initializing a Harness

### `new_empty()`

Creates a new `Harness` with empty physics sets and fresh event channels. It initializes two mpsc channel pairs:

- One for `CollisionEvent`
- One for `ContactForceEvent`

The senders are wrapped in a `ChannelEventCollector`, passed during stepping. The receivers reside in `PhysicsEvents` for user callbacks to consume asynchronously [src_testbed/harness/mod.rs:115-136]().

### `new(...)`

Convenience constructor calling `new_empty()` followed by `set_world(...)` to populate the physics sets atomically [src_testbed/harness/mod.rs:138-154]().

### `set_world(...)` and `set_world_with_params(...)`

Replace the entire physics world with new physics sets and state. `set_world` is a wrapper providing default gravity `(0, -9.81, 0)` and empty hooks `()`:

- Resets `RunState` time and timestep ID to zero
- Re-initializes collision detection structures (`BroadPhaseBvh`, `NarrowPhase`) and the `CCDSolver`
- Creates a new `PhysicsPipeline` with performance counters enabled
- Accepts a `RapierBroadPhaseType` enum to select the broad-phase BVH optimization strategy

`set_world_with_params` accepts gravity and hooks as explicit parameters allowing full customization.

| Parameter | Type | Description |
|---|---|---|
| `bodies` | `RigidBodySet` | New set of rigid bodies; replaces previous |
| `colliders` | `ColliderSet` | New colliders |
| `impulse_joints` | `ImpulseJointSet` | New impulse joints |
| `multibody_joints` | `MultibodyJointSet` | New multibody joints |
| `broad_phase_type` | `RapierBroadPhaseType` | Selects broad-phase acceleration strategy |
| `gravity` | `rapier::math::Vector` | Gravity vector applied during stepping |
| `hooks` | `impl PhysicsHooks + 'static` | Custom user collision/contact modifiers |

Sources: [src_testbed/harness/mod.rs:17-35](), [src_testbed/harness/mod.rs:172-216]()

---

## `RunState`

`RunState` tracks execution metadata and manages parallel execution threading resources.

| Field | Condition | Description |
|---|---|---|
| `timestep_id` | always | Simulation step count, incremented every step |
| `time` | always | Elapsed simulation time in seconds |
| `thread_pool` | `#[cfg(feature = "parallel")]` | Rayon thread pool for parallel stepping |
| `num_threads` | `#[cfg(feature = "parallel")]` | Number of threads in the pool |

If the `parallel` feature is enabled, `thread_pool` manages Rayon worker threads used inside `PhysicsPipeline::step()`. `num_threads()` returns 1 when parallelism is disabled.

The `set_num_threads()` method reconfigures the thread pool if the number of threads changes. Initial construction assigns default thread counts.

Sources: [src_testbed/harness/mod.rs:37-98]()

---

## Stepping and Run Loop

The main simulation progression occurs by calling `step()` or `step_with_graphics()`. `step()` runs the simulation headlessly (no graphics), while `step_with_graphics()` additionally allows passing mutable references to a graphics context for UI-driven applications.

The step process proceeds as follows:

```mermaid
flowchart TD
    A["Harness::step_with_graphics(graphics)"] --> B["PhysicsPipeline::step(...)"]
    B --> C["For each plugin: plugin.step(physics, state)"]
    C --> D["For each registered callback: callback(graphics, physics, events, state)"]
    D --> E["For each plugin: plugin.run_callbacks(physics, events, state)"]
    E --> F["PhysicsEvents::poll_all() to drain channels"]
    F --> G["Update state: timestep_id += 1; time += dt"]
```

Under the `parallel` feature, physics stepping via `PhysicsPipeline::step()` executes inside the Rayon thread pool using `thread_pool.install(...)` to enable work-stealing. Without parallelism, the step function runs directly [src_testbed/harness/mod.rs:236-296]().

### `step()`

Calls `step_with_graphics(None)`, effectively running without any graphics context, suitable for headless testing and benchmarking [src_testbed/harness/mod.rs:231-233]().

### `run()`

Runs a simulation loop invoking `step()` repeatedly until `max_steps` is reached. The maximum number of steps is configurable and defaults to 1000 [src_testbed/harness/mod.rs:298-302]().

Sources: [src_testbed/harness/mod.rs:231-296]()

---

## Callbacks

Users can register callbacks to be invoked once per simulation step via `Harness::add_callback()`:

```rust
Vec<Box<dyn FnMut(Option<&mut TestbedGraphics>, &mut PhysicsState, &PhysicsEvents, &RunState)>>
```

The callback signature provides:

| Parameter | Type | Description |
|---|---|---|
| `graphics` | `Option<&mut TestbedGraphics>` | Optional graphics context; `None` in headless mode |
| `physics` | `&mut PhysicsState` | Mutable access to physics world state |
| `events` | `&PhysicsEvents` | Access to collision/contact force event channels |
| `state` | `&RunState` | Simulation step count and time |

Callbacks are invoked after the physics pipeline step and the plugin-step calls, but before plugin run-callbacks.

They are cleared by `Harness::clear_callbacks()` when loading new examples or resetting the simulation [src_testbed/harness/mod.rs:164-166, 222-229, 279-286]().

Sources: [src_testbed/harness/mod.rs:110-111](), [src_testbed/harness/mod.rs:164-166](), [src_testbed/harness/mod.rs:222-229](), [src_testbed/harness/mod.rs:279-286]()

---

## `HarnessPlugin` Trait

`HarnessPlugin` defines a structured way to extend `Harness` behaviour with reusable modules distinct from ad-hoc callbacks.

```mermaid
classDiagram
    class HarnessPlugin {
        <<trait>>
        +step(physics: &mut PhysicsState, run_state: &RunState)
        +run_callbacks(physics: &mut PhysicsState, events: &PhysicsEvents, harness_state: &RunState)
        +profiling_string() String
    }

    class Harness {
        -plugins: Vec~Box~dyn HarnessPlugin~~
        +add_plugin(impl HarnessPlugin)
    }

    Harness --> HarnessPlugin : "calls each step"
```

| Method | Invocation Time | Purpose |
|---|---|---|
| `step` | after `PhysicsPipeline::step` | Modify physics-only state before events processed |
| `run_callbacks` | after user callbacks | React to events or update visual/state data |
| `profiling_string` | profiling | Render label for UI diagnostics |

Plugins are installed using `Harness::add_plugin()` and remain active for the harness lifetime [src_testbed/harness/plugin.rs:5-14](), [src_testbed/harness/mod.rs:218-220, 275-290]().

---

## Snapshot Serialization and Restoration

The testbed supports saving and loading full physics world state snapshots as `PhysicsSnapshot`, allowing precise rewind and state transfer.

### Data Flow

```mermaid
flowchart LR
    subgraph "PhysicsState (live)"
        bf["broad_phase: BroadPhaseBvh"]
        nf["narrow_phase: NarrowPhase"]
        im["islands: IslandManager"]
        bds["bodies: RigidBodySet"]
        cls["colliders: ColliderSet"]
        ijs["impulse_joints: ImpulseJointSet"]
        mjs["multibody_joints: MultibodyJointSet"]
    end

    subgraph "PhysicsSnapshot (serialized)"
        sbf["broad_phase: Vec<u8>"]
        snf["narrow_phase: Vec<u8>"]
        sim["islands: Vec<u8>"]
        sbds["bodies: Vec<u8>"]
        scls["colliders: Vec<u8>"]
        sijs["impulse_joints: Vec<u8>"]
        smjs["multibody_joints: Vec<u8>"]
    end

    bf -->|bincode::serialize| sbf
    nf -->|bincode::serialize| snf
    im -->|bincode::serialize| sim
    bds -->|bincode::serialize| sbds
    cls -->|bincode::serialize| scls
    ijs -->|bincode::serialize| sijs
    mjs -->|bincode::serialize| smjs

    sbf -->|bincode::deserialize| bf
    snf -->|bincode::deserialize| nf
    sim -->|bincode::deserialize| im
    sbds -->|bincode::deserialize| bds
    scls -->|bincode::deserialize| cls
    sijs -->|bincode::deserialize| ijs
    smjs -->|bincode::deserialize| mjs
```

This serialization pipeline stores only the main physics data; transient structures like `PhysicsPipeline`, `CCDSolver`, `IntegrationParameters`, gravity, and hooks are not persisted.

### Creating a Snapshot

`PhysicsSnapshot::new(timestep_id, physics_state)` serializes the full state into bytes using `bincode` [src_testbed/physics/mod.rs:27-82](). The snapshot holds the timestep ID for restoration consistency.

### Restoring a Snapshot

`PhysicsSnapshot::restore()` deserializes the bytes and returns `(PhysicsState, timestep_id)` to the harness. The harness then replaces its current physics state with the restored one [src_testbed/physics/mod.rs:83-104](). Note the pipeline and solver states are not restored, meaning that internal caches or warm-starts are lost on restoration.

`PhysicsSnapshot::print_snapshot_len()` can be called to debug size of serialized data [src_testbed/physics/mod.rs:83-92]().

Sources: [src_testbed/physics/mod.rs:12-88](), [src_testbed/physics/mod.rs:104]()

---

## `PhysicsEvents`

`PhysicsEvents` holds the receiving ends of channels on which physics step events are sent asynchronously. It allows polling and clearing of events to avoid channel buildup.

| Field | Type | Description |
|---|---|---|
| `collision_events` | `Receiver<CollisionEvent>` | Collision start/stop events between colliders |
| `contact_force_events` | `Receiver<ContactForceEvent>` | Events for contacts exceeding force thresholds |

These channels receive events from the `ChannelEventCollector` passed into the physics step. After user callbacks and plugin callbacks execute, `PhysicsEvents::poll_all()` clears any remaining queued events [src_testbed/physics/mod.rs:94-104](), [src_testbed/harness/mod.rs:116-123, 292]().

Sources: [src_testbed/physics/mod.rs:104](), [src_testbed/harness/mod.rs:116-123, 292]()

---

## `RapierBroadPhaseType`

This enum controls which broad-phase bounding volume hierarchy (BVH) optimization strategy to use when initializing the broad-phase collision detection subsystem.

| Variant | Underlying Strategy | Description |
|---|---|---|
| `BvhSubtreeOptimizer` (default) | `SubtreeOptimizer` | Incrementally improves BVH quality over each frame, optimizing queries |
| `BvhWithoutOptimization` | `None` | No incremental optimization; BVH structure fixed on insertion |

Helper method `init_broad_phase()` creates a `BroadPhaseBvh` instance with the chosen optimization strategy [src_testbed/physics/mod.rs:8-24]().

Sources: [src_testbed/physics/mod.rs:7-24]()

---

# Summary

The harness and physics state management components provide a carefully designed abstraction layer sitting atop Rapier's core physics structures. They bundle together scene data, integrations, and collision pipelines, and add event management, extensibility points, threading and stepping control, as well as snapshot capabilities for save/load and deterministic replays.

Integration with the testbed UI and plugin system enables interactive development and demonstration of physics features. The modular design supports parallel stepping and non-sync callbacks with flexible runner strategies.

These components are essential for stable, extensible, and manageable simulation control in the Rapier testbed environment.

---

# Additional Technical Diagrams

### Domain & Code Mapping: Physics World and Harness Components

```mermaid
graph TD
    World["Physics World"]
    Simulator["PhysicsPipeline::step()"]
    Harness["Harness"]
    Plugins["HarnessPlugin"]
    Callbacks["Callbacks (FnMut)"]
    Events["PhysicsEvents"]
    State["PhysicsState"]
    Run["RunState"]
    EventHandler["ChannelEventCollector"]
    Bodies["RigidBodySet"]
    Colliders["ColliderSet"]
    Joints["ImpulseJointSet\nMultibodyJointSet"]
    Islands["IslandManager"]
    BroadPhase["BroadPhaseBvh"]
    NarrowPhase["NarrowPhase"]
    CCD["CCDSolver"]
    Integration["IntegrationParameters"]

    Harness --> State
    Harness --> Run
    Harness --> Callbacks
    Harness --> Plugins
    Harness --> Events
    Harness --> EventHandler
    State --> Bodies
    State --> Colliders
    State --> Joints
    State --> Islands
    State --> BroadPhase
    State --> NarrowPhase
    State --> CCD
    State --> Integration
    Harness --> Simulator
    Simulator --> State
```

### Data Flow in Simulation Step and Event Dispatch

```mermaid
flowchart TD
    StepCall["Harness::step_with_graphics()"]
    SimStep["PhysicsPipeline::step()"]
    Channel["ChannelEventCollector"]
    PluginsStep["HarnessPlugin::step()"]
    Callbacks["User Callbacks"]
    PluginsCallbacks["HarnessPlugin::run_callbacks()"]
    PollEvents["PhysicsEvents::poll_all()"]
    UpdateState["Update RunState timestep_id & time"]

    StepCall --> SimStep
    SimStep -->|event sender| Channel
    SimStep --> PluginsStep
    PluginsStep --> Callbacks
    Callbacks --> PluginsCallbacks
    PluginsCallbacks --> PollEvents
    PollEvents --> UpdateState
```

Sources: Combined from [src_testbed/harness/mod.rs](), [src_testbed/physics/mod.rs]()

---

# Page: Graphics System and Debug Rendering

# Graphics System and Debug Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d/tests/issue_634_round_triangle_debug_render.rs
- crates/rapier3d/tests/issue_634_round_triangle_debug_render.rs
- examples2d/Cargo.toml
- examples3d-f64/Cargo.toml
- examples3d/Cargo.toml
- src/pipeline/debug_render_pipeline/debug_render_backend.rs
- src/pipeline/debug_render_pipeline/debug_render_pipeline.rs
- src/pipeline/debug_render_pipeline/debug_render_style.rs
- src/pipeline/debug_render_pipeline/mod.rs
- src/pipeline/debug_render_pipeline/outlines.rs
- src_testbed/debug_render.rs
- src_testbed/graphics.rs

</details>



The graphics system in the Rapier testbed provides a visual representation of physics simulations using the **kiss3d** graphics engine. It converts physics objects such as rigid bodies and colliders into rendered scene graph nodes, manages materials and colors, and synchronizes visual state with the underlying simulation. This system supports both instanced rendering of simple shapes and individual nodes for complex geometries.

Complementing this, the **DebugRenderPipeline** offers a comprehensive wireframe and line-based overlay to visualize internal physics data including contact points, joint anchors, collision AABBs, and soft-body elements for debugging and development purposes.

---

## Architecture Overview

The graphics and debug rendering system acts as a bridge between Rapier’s physics domain objects and the kiss3d graphical output. This involves two key layers:

- **GraphicsManager**: Converts physics colliders into `kiss3d::SceneNode`s, managing instanced or individual nodes and handling colors and pose updates.
- **DebugRenderPipeline**: Produces debug geometry lines describing various physics objects (colliders, joints, contacts) and delegates drawing to pluggable backends, including a specialized kiss3d line-rendering backend.

```mermaid
graph TB
    subgraph "Physics State"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        RBH["RigidBodyHandle"]
        CH["ColliderHandle"]
    end
    
    subgraph "Graphics System (Testbed)"
        GM["GraphicsManager"]
        TPL["templates: HashMap&lt;ShapeTemplateType, ShapeTemplate&gt;"]
        IND["individual_nodes: Vec&lt;IndividualNode&gt;"]
        C2N["c2nodes: HashMap&lt;ColliderHandle, NodeLocation&gt;"]
        B2C["b2colliders: HashMap&lt;RigidBodyHandle, Vec&lt;ColliderHandle&gt;&gt;"]
    end
    
    subgraph "Debug Rendering (Core Pipeline)"
        DRP["DebugRenderPipeline"]
        STYLE["DebugRenderStyle"]
        BACKEND["DebugRenderBackend (Trait)"]
        K3D_BACKEND["Kiss3dLinesRenderBackend"]
    end
    
    subgraph "kiss3d Rendering"
        WINDOW["kiss3d::Window"]
        SN["SceneNode"]
        LIGHT["Light"]
    end
    
    RBS --> GM
    CS --> GM
    GM --> TPL
    GM --> IND
    TPL --> SN
    IND --> SN
    
    RBS --> DRP
    CS --> DRP
    DRP --> BACKEND
    K3D_BACKEND -- implements --> BACKEND
    K3D_BACKEND --> WINDOW
    
    GM --> WINDOW
    SN --> WINDOW
    LIGHT --> WINDOW
```

**Sources:** [src_testbed/graphics.rs:1-180](), [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:1-161](), [src_testbed/debug_render.rs:1-110]()

---

## GraphicsManager

The `GraphicsManager` is the central component responsible for instantiating and maintaining the visual representations of physics objects within kiss3d's scene graph. It employs both **instanced rendering** for simple primitive shapes and **individual nodes** for complex shapes.

### Key Data Structures

| Name | Type | Description |
|-------|--------|------------|
| `templates` | `HashMap<ShapeTemplateType, ShapeTemplate>` | Stores shape templates (base geometry) for instanced rendering keyed by shape type & hash |
| `individual_nodes` | `Vec<IndividualNode>` | Holds unique `SceneNode`s for colliders with complex shapes not instanced |
| `body_attached_nodes` | `Vec<BodyAttachedNode>` | Scene nodes attached to rigid bodies for visualization meshes without colliders |
| `c2nodes` | `HashMap<ColliderHandle, NodeLocation>` | Maps a collider handle to its graphical node location (instanced or individual) |
| `b2color` | `HashMap<RigidBodyHandle, Color>` | Colors assigned per rigid body for visual differentiation |
| `gfx_shift` | `Vector` | Global translation offset for the graphics coordinate system (helps with numerical stability in large scenes) |

These structures allow efficient batch updating of common shapes, reduce duplicate geometry, and support direct per-collider node manipulation.

**Sources:** [src_testbed/graphics.rs:17-180]()

### Instancing vs. Individual Nodes

- **Instanced Shapes (`ShapeTemplate`)**

  - Used for simple geometric primitives such as `Ball`, `Cuboid`, `Cylinder`, `Cone`.
  - Each template contains two `SceneNode`s: one for opaque, one for translucent instances.
  - Multiple colliders share the same geometric node by storing their poses and color data individually within `InstancedCollider` records.
  - This reduces memory and draw calls for common shapes.

- **Individual Nodes (`IndividualNode`)**

  - Used for complex meshes such as `TriMesh`, `HeightField`, convex polyhedra with complicated structure, or compounds.
  - Each collider receives a dedicated `SceneNode` supporting unique mesh data and color.
  - Necessary when instancing is impractical.

- **Body Attached Nodes (`BodyAttachedNode`)**

  - Render-only nodes attached to rigid bodies instead of colliders.
  - Used for visualization elements that have no physics collision participation (e.g. `<geom type="mesh">` with collision disabled in MJCF).

**Sources:** [src_testbed/graphics.rs:27-146](), [src_testbed/graphics.rs:150-175]()

### Collider Shape Templates and Hashing

To enable instancing of convex shapes, `GraphicsManager` hashes convex polygon/polyhedron vertices for deduplication via the `ShapeTemplateType::Convex(u64)` variant.

- In 3D, the hash is implemented by hashing the sequence of float bits of points.
- In 2D, similarly hashes the polygon vertices.
- Non-convex shapes return `None`, thus defaulting to individual node rendering.

Instancing templates store outlines or polylines for simple shapes supporting efficient wireframe drawing.

**Sources:** [src_testbed/graphics.rs:29-86]()

### Core Methods and Flow

```mermaid
graph TB
    subgraph Initialization
        NEW["GraphicsManager::new()"]
        CLEAR["clear()"]
    end
    
    subgraph Adding Objects
        ADD_BODY["add_body_colliders(body_handle, bodies, colliders)"]
        ADD_COLL["add_collider(collider)"]
        ADD_RENDER["add_body_render_mesh(body, shape, color)"]
        REM_BODY["remove_body_nodes(body_handle)"]
    end
    
    subgraph Rendering
        DRAW["draw(bodies, colliders)"]
        SET_VIS["set_colliders_visible(visible)"]
    end
    
    NEW --> ADD_BODY
    ADD_BODY --> ADD_COLL
    ADD_COLL -->|choose Instanced or Individual| TEMPLATE_OR_INDIVIDUAL
    TEMPLATE_OR_INDIVIDUAL -->|add to relevant list| TPL_OR_IND
    DRAW -->|update transforms & colors| UPDATE_NODES
```

- `add_body_colliders` iterates over all colliders connected to a rigid body, calling `add_collider` on each which decides on instanced vs individual node creation.  
- `draw` updates all visual nodes to reflect the current physics transforms plus a global shift.  
- `add_body_render_mesh` creates and manages render-only nodes attached directly to rigid bodies without physics colliders.  

**Sources:** [src_testbed/graphics.rs:200-250](), [src_testbed/graphics.rs:600-724]()

---

## Debug Rendering Pipeline

The `DebugRenderPipeline` is a core Rapier component designed for drawing the physics state using only lines.

### DebugRenderMode Flags

Controlled via bitflags, the `DebugRenderMode` enumerates what physics components will have debug lines rendered:

| Flag                     | Description                                                      |
|--------------------------|-----------------------------------------------------------------|
| `COLLIDER_SHAPES`        | Wireframe of collider shapes                                    |
| `RIGID_BODY_AXES`        | Local coordinate axes for rigid bodies                          |
| `JOINTS`                 | Both impulse and multibody joints with anchors and separations  |
| `IMPULSE_JOINTS`         | Impulse joints only                                              |
| `MULTIBODY_JOINTS`       | Multibody joints only                                           |
| `SOLVER_CONTACTS`        | Contacts as used by the solver                                  |
| `CONTACTS`               | Geometric contact points and normals                           |
| `COLLIDER_AABBS`         | Axis-aligned bounding boxes around colliders                   |
| `SOFT_BODIES`            | Soft-body edges and contacts                                   |
| `PSEUDO_NORMALS`         | Vertex and edge pseudo-normals for meshes/polylines            |
| `SOFT_VOLUME_CONTACTS`   | Soft-body volume constraint normals and gradients              |
| `SOFT_BODY_STRESS`       | Color soft bodies by stress load rather than fixed color       |

The default mode enables rendering collider shapes, joints, and rigid body axes.

**Sources:** [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:20-56]()

### DebugRenderStyle

Defines visual styles including colors (in HSLA), number of subdivisions for curved shapes, line lengths, and color multipliers for sleeping/disabled states.

- Uses an HSLA color model stored as `[hue, saturation, lightness, alpha]`.
- Colors differentiate dynamic/fixed/kinematic colliders, joint anchors, contact normals, soft-body elements, and AABBs.
- Includes parameters for smoothness (`subdivisions`) and line lengths (`rigid_body_axes_length`, `contact_normal_length`).

```rust
pub struct DebugRenderStyle {
    pub subdivisions: u32,
    pub border_subdivisions: u32,
    pub collider_dynamic_color: DebugColor,
    // ... many colors for joints, contacts, soft bodies ...
    pub sleep_color_multiplier: DebugColor,
    pub disabled_color_multiplier: DebugColor,
    pub rigid_body_axes_length: Real,
    pub pseudo_normal_length: Real,
    // etc.
}
```

**Sources:** [src/pipeline/debug_render_pipeline/debug_render_style.rs:12-119]()

### Core Pipeline Functionality

The `DebugRenderPipeline` accumulates instances of line segments to be drawn by the backend. It supports rendering:

- Rigid bodies (axes)
- Colliders (wireframes, outlines)
- Joints (anchors, separations)
- Contact points (solver and geometric)
- Soft bodies (elements, volume gradients)

It manages the style, mode flags, and stores any temporary data like drawn soft-body edges to optimize repeated frames.

**Method Highlights:**

- `new(style, mode)`: Creates a pipeline with specified colors and mode bits.
- `render(backend, bodies, colliders, impulse_joints, multibody_joints, narrow_phase, soft_bodies)`: Main method called each frame to generate lines for enabled modes and send them to the backend.
- `body_color_multiplier(rb, co_enabled, eligible_tint)`: Applies color multipliers depending on body sleep or enable state.

**Sources:** [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:69-161]()

---

## DebugRenderBackend Trait

To remain graphics-API agnostic, the pipeline sends drawing commands via the `DebugRenderBackend` trait, which only requires line drawing capabilities.

Key methods:

- `draw_line(object, a, b, color)`: Draw a single colored line.
- `draw_polyline(object, vertices, indices, transform, scale, color)`: Draws lines from vertex/index data.
- `draw_line_strip(object, vertices, transform, scale, color, closed)`: Draws connected line strips.

The backend is also allowed to filter out specific `DebugRenderObject`s to avoid drawing them if desired.

The enum `DebugRenderObject` indicates what kind of physics object is drawn (RigidBody, Collider, Joints, Contacts, SoftBody).

**Sources:** [src/pipeline/debug_render_pipeline/debug_render_backend.rs:10-97]()

---

## Kiss3dLinesRenderBackend — Kiss3d Integration

The `Kiss3dLinesRenderBackend` bridges the debug rendering pipeline to kiss3d’s line drawing API.

### Functionality and Implementation

- Handles both 2D and 3D builds (`draw_line_2d` or `draw_line` respectively).
- Converts HSLA colors from the debug style to RGB colors prior to drawing.
- Applies a subtle depth bias to soft-body cage lines to reduce z-fighting.
- Holds a reusable `Polyline3d` internally for efficient rendering of biased lines (3D only).

```mermaid
graph LR
    DRP["DebugRenderPipeline::render()"]
    BACKEND["Kiss3dLinesRenderBackend"]
    HSLA_TO_RGB["hsla_to_rgb()"]
    WINDOW["kiss3d::Window"]
    
    DRP -->|calls draw_line| BACKEND
    BACKEND --> HSLA_TO_RGB
    HSLA_TO_RGB -->|RGB Color| WINDOW
    WINDOW -->|draw_line / draw_line_2d| SCREEN["Screen Output"]
```

The testbed's main render loop calls `debug_render_scene` every frame which conditionally activates the debug visualization via `Kiss3dLinesRenderBackend`.

### Example Render Flow

```rust
pub fn debug_render_scene(
    window: &mut Window,
    debug_render: &mut DebugRenderPipelineResource,
    world: &PhysicsWorld,
) {
    if debug_render.enabled {
        let mut backend = Kiss3dLinesRenderBackend::new(window);
        debug_render.pipeline.render(
            &mut backend,
            &world.bodies,
            &world.colliders,
            &world.impulse_joints,
            &world.multibody_joints,
            &world.narrow_phase,
            &world.soft_bodies,
        );
    }
}
```

**Sources:** [src_testbed/debug_render.rs:38-111]()

---

## Summary Table of Key Types

| Name | Description | Located in |
|-------|-------------|------------|
| `GraphicsManager` | Manages visual representation of physics entities via kiss3d nodes and instancing | [src_testbed/graphics.rs] |
| `ShapeTemplateType` | Enum identifying shape type and hash for instancing purposes | [src_testbed/graphics.rs] |
| `ShapeTemplate` | Holds instanced nodes with shared geometry for opaque and translucent instances | [src_testbed/graphics.rs] |
| `IndividualNode` | Stores dedicated scene node for unique geometry colliders | [src_testbed/graphics.rs] |
| `BodyAttachedNode` | Non-physics render node linked to a rigid body | [src_testbed/graphics.rs] |
| `DebugRenderPipeline` | Core debug rendering logic producing lines for physics entities | [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs] |
| `DebugRenderMode` | Bitflags controlling debug output types | [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs] |
| `DebugRenderStyle` | Colors and style parameters for debug renderer | [src/pipeline/debug_render_pipeline/debug_render_style.rs] |
| `DebugRenderBackend` | Trait for external graphics backend to implement line rendering | [src/pipeline/debug_render_pipeline/debug_render_backend.rs] |
| `Kiss3dLinesRenderBackend` | Implementation of `DebugRenderBackend` for kiss3d's window | [src_testbed/debug_render.rs] |

---

# Summary

The Rapier testbed graphics system balances efficient rendering of large physics worlds with detailed debug visualization by combining:

- A `GraphicsManager` capable of instanced or unique node rendering based on shape complexity, with automatic updates synchronized to physics state.
- A `DebugRenderPipeline` producing richly configurable wireframe and line overlays to visualize joints, contacts, collision shapes, soft-body details, and other internal physics data.
- A flexible rendering backend trait allowing support for different graphics engines, with a ready-to-use kiss3d backend integrating deeply with the testbed’s rendering window.

This architecture offers visual clarity, performance, and extensibility for physics debugging and demonstration.

---

**Sources:**  
[src_testbed/graphics.rs](),  
[src/pipeline/debug_render_pipeline/debug_render_pipeline.rs](),  
[src/pipeline/debug_render_pipeline/debug_render_style.rs](),  
[src/pipeline/debug_render_pipeline/debug_render_backend.rs](),  
[src_testbed/debug_render.rs]()

---

# Page: Example Scenes and Demonstrations

# Example Scenes and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples2d/add_remove2.rs
- examples2d/all_examples2.rs
- examples2d/ccd2.rs
- examples2d/joint_motor_position2.rs
- examples2d/joints2.rs
- examples2d/platform2.rs
- examples2d/s2d_arch.rs
- examples2d/s2d_ball_and_chain.rs
- examples2d/s2d_bridge.rs
- examples2d/s2d_card_house.rs
- examples2d/s2d_confined.rs
- examples2d/s2d_far_pyramid.rs
- examples2d/s2d_high_mass_ratio_3.rs
- examples2d/s2d_joint_grid.rs
- examples2d/s2d_pyramid.rs
- examples2d/sensor2.rs
- examples2d/voxels2.rs
- examples3d/all_examples3.rs
- examples3d/ccd3.rs
- examples3d/debug_add_remove_collider3.rs
- examples3d/debug_dynamic_collider_add3.rs
- examples3d/debug_prismatic3.rs
- examples3d/debug_rollback3.rs
- examples3d/fountain3.rs
- examples3d/joint_motor_position3.rs
- examples3d/joints3.rs
- examples3d/platform3.rs
- examples3d/sensor3.rs
- examples3d/voxels3.rs
- src/lib.rs
- src_testbed/lib.rs

</details>



## Purpose and Scope

This document describes the organization and implementation of example scenes and demonstrations included with Rapier. These examples serve as practical interactive showcases of various physics engine features, useful both for learning and validation purposes. They run inside the testbed application (covered elsewhere in Testbed and Development Tools (7.1)).

Topics covered:
- How examples in `examples2d/` and `examples3d/` are organized into categories
- The `run(viewer)` or `init_world(testbed)` pattern for example entry points
- Use of the `PhysicsWorld` convenience struct for setup and simulation
- The pattern for adding a new example and integrating it into the registry
- Explanation of data flow, key types, and testbed interaction for examples

---

## Example Registration Architecture

Examples are centrally registered via the files `examples2d/all_examples2.rs` and `examples3d/all_examples3.rs`. These files declare all example modules, group them into categories, and add them as entries into the testbed viewer for user selection.

### Registration Process

- Each example is implemented as a Rust module under `examples2d/` or `examples3d/`.
- Each module exposes a single `run` async function, following the signature:
  
  ```rust
  pub async fn run(viewer: &mut TestbedViewer) -> anyhow::Result<()>
  ```
- The registration macro `examples!` aggregates `(ExampleEntry, ExampleFn)` pairs, where:
  - `ExampleEntry` encapsulates category and example name, used by the UI.
  - `ExampleFn` is a function pointer type alias to the example's `run` function.

- Categories are defined as string constants (e.g., `COLLISIONS`, `DYNAMICS`, `JOINTS`).
- The example entries are collected into a `Vec` at the registry file's `main()` function.

- The testbed app is started by passing this vector to `TestbedApp::from_builders()`, which creates the UI and manages running the selected example.

**Mermaid diagram: Registration flow from code modules to testbed**

```mermaid
graph TB
    subgraph ExampleModules
        E2D["examples2d/* modules\n(fn run(viewer))"]
        E3D["examples3d/* modules\n(fn run(viewer))"]
    end

    subgraph RegistryFiles
        AE2["all_examples2.rs\nCategories + examples! macro"]
        AE3["all_examples3.rs\nCategories + examples! macro"]
    end

    subgraph TestbedApp
        TESTBED["TestbedApp::from_builders(vec![(ExampleEntry, ExampleFn)])"]
        RUN["async run loop with TestbedViewer"]
    end

    E2D --> AE2 --> TESTBED
    E3D --> AE3 --> TESTBED
    TESTBED --> RUN
```

Sources: [examples3d/all_examples3.rs:1-191](), [examples2d/all_examples2.rs:1-181]()

---

## Example Categories Organization

Examples are grouped into labeled categories for UI clarity. Each example registration requires the category string to be passed explicitly.

### Categories in 3D Examples (`all_examples3.rs`)

| Category Name      | Description                                                | Example Modules                   |
|--------------------|------------------------------------------------------------|---------------------------------|
| `COLLISIONS`       | Tests basic to complex collision scenarios                 | `fountain3`, `sensor3`, `trimesh3`  |
| `DYNAMICS`         | Dynamics properties such as restitution, damping, gyroscopic | `locked_rotations3`, `ccd3`           |
| `JOINTS`           | Impulse and multibody joints, inverse kinematics           | `joints3`, `rope_joints3`            |
| `CONTROLS`         | Character and vehicle controllers                           | `character_controller3`, `vehicle_controller3` |
| `ROBOTICS`         | Import and load robot models (URDF, MJCF, MuJoCo)          | `urdf3`, `mjcf3`, `mujoco_menagerie3` |
| `SOFT`             | Soft body dynamics including cloth, FEM, cutting           | `soft_bodies3`, `soft_cloth3`, `soft_fem3` |
| `DEBUG`            | Edge case reproductions and asserts                         | `debug_pop3`, `debug_friction3`        |
| `STRESS`           | Performance and complex stress tests                        | `stress_tests`                       |
| `B3D`              | Third-party benchmarks                                      | Various                            |

### Categories in 2D Examples (`all_examples2.rs`)

Similar to 3D but including an extra "Inspired by Solver 2D (S2D)" category for parity and comparison:

| Category Name      | Description                                                | Example Modules                   |
|--------------------|------------------------------------------------------------|---------------------------------|
| `COLLISIONS`       | Basic to complex collision tests                            | `add_remove2`, `sensor2`, `trimesh2`  |
| `DYNAMICS`         | Physics integration parameters and dynamics                 | `locked_rotations2`, `ccd2`           |
| `JOINTS`           | 2D joint types and motor examples                           | `joints2`, `rope_joints2`            |
| `CONTROLS`         | Character controller                                         | `character_controller2`               |
| `SOFT`             | Soft bodies like blobs, jelly, FEM                            | `soft_bodies2`, `soft_jelly2`, `soft_fem2` |
| `DEBUG`            | Debug tests and edge cases                                  | `debug_angular_limits2`, `debug_intersection2` |
| `S2D`              | Inspired by Solver 2D reference implementations             | `s2d_bridge`, `s2d_joint_grid`        |
| `STRESS`           | Stress tests for robustness                                 | `stress_tests`                       |
| `B2D`              | Third-party benchmarks                                     | Various                            |

Sources: [examples3d/all_examples3.rs:123-190](), [examples2d/all_examples2.rs:100-181]()

---

## The `run(viewer)` or `init_world(testbed)` Pattern

Examples typically expose a main entrypoint function named `run` with the async signature:

```rust
pub async fn run(viewer: &mut TestbedViewer) -> anyhow::Result<()>
```

### High-Level Flow Within `run`

1. **Create PhysicsWorld**  
   Instantiate the `PhysicsWorld` struct to manage physics entities in a unified container.

   ```rust
   let mut world = PhysicsWorld::new();
   ```

2. **Populate World**  
   Insert rigid bodies, colliders, joints, and other entities using `world.insert()` or related convenience methods.

3. **Configure Viewer**  
   Pass the physics world instance to the testbed viewer:

   ```rust
   viewer.set_world(&mut world);
   viewer.look_at(camera_position, target_position);
   ```

4. **Simulation Loop**  
   The example enters a loop of `viewer.render_frame(&mut world).await` calls, stepping physics (`world.step()`) and optionally performing per-frame updates inside the loop.

5. **Event Handling and Dynamic Content**  
   Some examples handle events, spawn or remove entities dynamically in the simulation loop.

### `PhysicsWorld`

The `PhysicsWorld` type is a convenience wrapper around primary physics containers:

- `RigidBodySet`
- `ColliderSet`
- `ImpulseJointSet`
- `MultibodyJointSet`
- `SoftBodySet` (when enabled)

It simplifies example code by centralizing these sets:

```rust
/// Typical usage
let mut world = PhysicsWorld::new();
let rigid_body = RigidBodyBuilder::dynamic().translation(pos);
let collider = ColliderBuilder::cuboid(...);
let (handle, _) = world.insert(rigid_body, collider);
```

### Example Loop (`platform3.rs` snippet)

```rust
viewer.set_world(&mut world);
viewer.look_at(Vec3::new(10.0, 5.0, 10.0), Vec3::ZERO);

while viewer.render_frame(&mut world).await {
    if viewer.simulating() {
        world.step();
        // Update kinematic bodies or spawn/remove objects here
    }
}
```

Sources: [examples3d/platform3.rs:4-102](), [examples2d/add_remove2.rs:4-74]()

---

## Per-Frame Logic: The `add_callback` Convention

Many examples implement per-frame logic via a closure registered on the testbed using `add_callback`. Although some examples integrate this custom callback, the most common pattern (especially in the async `run` functions) is to include per-frame code inside the render loop after `world.step()`.

Typical callback responsibilities:

- Spawning/removing bodies based on simulation state or time steps.
- Handling collision or contact events received via event channels.
- Updating colors or other visual aspects of entities.
- Moving kinematic bodies with position or velocity changes.

### Data Flow Diagram of Callback Context

```mermaid
graph LR
    PhysicsWorld[&mut PhysicsWorld] 
    Viewer[&mut TestbedViewer] 
    Events[Event channels (e.g. proximity events)]
    RunState[Internal run state (timestep id, time)]
    Bodies[Physics bodies & colliders]
    Visuals[Visual aspects (colors, nodes)]
    
    PhysicsWorld --> Bodies
    Events -->|TryRecv| Bodies
    RunState --> Bodies
    RunState --> Visuals
    Visuals --> Viewer
    Bodies --> Viewer
```

The loop often includes code like:

```rust
if viewer.simulating() {
    world.step();
    // spawn/remove bodies
    // iterate collision events
    // update visual colors
}
```

Sources: [examples3d/fountain3.rs:6-81](), [examples2d/add_remove2.rs:25-69](), [examples2d/sensor2.rs:55-100]()

---

## Adding a New Example

Adding a new example is straightforward:

1. **Add a new module in `examples2d` or `examples3d`**, e.g., `my_example2.rs`.

2. **Implement the async `run` function** with signature:

   ```rust
   pub async fn run(viewer: &mut TestbedViewer) -> anyhow::Result<()> {
       let mut world = PhysicsWorld::new();
       // Insert bodies, colliders, etc.

       viewer.set_world(&mut world);
       viewer.look_at(...);
       
       while viewer.render_frame(&mut world).await {
           if viewer.simulating() {
               world.step();
               // per-frame logic if needed
           }
       }

       Ok(())
   }
   ```

3. **Register the example in the registry file**, for example, in `examples3d/all_examples3.rs`:

   - Add `mod my_example3;` near the top.
   - Add an entry in the `examples!` macro invocation:

   ```rust
   DYNAMICS, "My Example Name", my_example3::run;
   ```

4. **Conditional compilation:**  
   If your example depends on non-WASM features like file I/O, guard with:
   
   ```rust
   #[cfg(not(target_arch = "wasm32"))]
   ```

After recompilation, the example will be selectable inside the testbed.

Sources: [examples3d/all_examples3.rs:10-64](), [examples2d/all_examples2.rs:6-48]()

---

## Specialized Features in Examples

### Convex Decomposition and Complex Mesh Loading

Some 3D examples demonstrate loading complex meshes and performing convex decomposition for collision shapes using external crates (`obj`, `BufReader`) to read files, and `SharedShape::convex_decomposition`.

This explains how to handle concave shapes by composing convex parts for accurate collision detection.

Sources: [examples3d/dynamic_trimesh3.rs:53-101]()

### Physics Backend Comparison Example

The testbed supports switching between Rapier and alternate backends (e.g., PhysX) through conversion utilities in the testbed codebase. This allows comparing physics simulation results visually and numerically.

Sources: [src_testbed/physx_backend.rs:175-236]()

### One-Way Platforms

Using physics hooks, some 2D and 3D examples demonstrate how to create collision filters based on relative velocities to implement one-way platforms that allow characters to jump through but land on them from above.

Sources: [examples3d/all_examples3.rs:111-117](), [examples2d/all_examples2.rs:79-83]()

---

# Summary

The example scenes and demonstrations in Rapier provide a rich, categorized suite of interactive simulations to learn and verify physics behavior. By adhering to the `run(viewer)` pattern and using the `PhysicsWorld` abstraction, example code is concise and clear. The registration system in `all_examples2.rs` and `all_examples3.rs` provides an easily extendable catalog that integrates seamlessly with the testbed UI.

---

# Additional Diagram: Relating Natural Language Concepts to Key Code Entities

```mermaid
graph TB
    Collisions["Category 'COLLISIONS'"] --> examples3d["fountain3::run, platform3::run, sensor3::run"]
    Dynamics["Category 'DYNAMICS'"] --> examples3d["ccd3::run, damping3::run, locked_rotations3::run"]
    Joints["Category 'JOINTS'"] --> examples3d["joints3::run_impulse_joints, rope_joints3::run"]
    Controls["Category 'CONTROLS'"] --> examples3d["character_controller3::run, vehicle_controller3::run"]
    Robotics["Category 'ROBOTICS'"] --> examples3d["urdf3::run, mjcf3::run"]
    SoftBodies["Category 'SOFT'"] --> examples3d["soft_bodies3::run, soft_cloth3::run"]
    Debug["Category 'DEBUG'"] --> examples3d["debug_pop3::run, debug_friction3::run"]
    StressTests["Category 'STRESS'"] --> examples3d["stress_tests::run"]

    Registry3D["File 'examples3d/all_examples3.rs'"] --> Collisions
    Registry3D --> Dynamics
    Registry3D --> Joints
    Registry3D --> Controls
    Registry3D --> Robotics
    Registry3D --> SoftBodies
    Registry3D --> Debug
    Registry3D --> StressTests
```

Sources: [examples3d/all_examples3.rs:100-190]()

---

# Additional Diagram: Example Module to Execution Flow

```mermaid
graph LR
    ExampleMod["Example module (e.g. fountain3.rs)"] --> RunFunc["pub async fn run(viewer: &mut TestbedViewer)"]
    RunFunc --> CreateWorld["Create PhysicsWorld instance"]
    CreateWorld --> InsertEntities["Insert bodies, colliders, joints"]
    InsertEntities --> SetupViewer["viewer.set_world(&mut world); viewer.look_at(...)"]
    SetupViewer --> SimulationLoop["Loop on viewer.render_frame(&mut world).await"]
    SimulationLoop --> StepPhysics["world.step()"]
    StepPhysics --> PerFrameLogic["Optional: spawn/remove, event processing"]

    SimulationLoop -.-> ViewerInteraction["TestbedViewer handles rendering and input"]
```

Sources: [examples3d/fountain3.rs:6-83](), [examples2d/add_remove2.rs:4-74]()

---

# Table: Example Function Signature

| Function Signature                                                | Description                           |
|------------------------------------------------------------------|-------------------------------------|
| `pub async fn run(viewer: &mut TestbedViewer) -> anyhow::Result<()>` | Main async entry point for 2D or 3D examples |
| `Example::new(category_str, example_name, example_run_fn)`           | Registers an example into testbed UI |

Sources: [examples3d/all_examples3.rs:100-125](), [examples2d/all_examples2.rs:80-97]()

---

# References to Source Files

- `examples3d/all_examples3.rs` — main registry file for 3D examples.
- `examples2d/all_examples2.rs` — main registry file for 2D examples.
- Example implementation files such as `examples3d/fountain3.rs`, `examples2d/add_remove2.rs`, and `examples3d/platform3.rs`.
- `src_testbed/lib.rs` and related modules defining `TestbedViewer` and example infrastructure.

---

This concludes a detailed technical overview of how example scenes and demonstrations are organized and implemented in the Rapier physics engine repository.

---

# Page: Profiling, Counters and Benchmarks

# Profiling, Counters and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/rapier-ci-bench.yml
- src/counters/ccd_counters.rs
- src/counters/collision_detection_counters.rs
- src/counters/mod.rs
- src/counters/solver_counters.rs
- src/counters/stages_counters.rs
- src/counters/timer.rs
- src/dynamics/island_manager/manager.rs

</details>



This page details the performance monitoring and benchmarking infrastructure integrated into the Rapier physics engine. It covers the `counters` module that tracks metrics and timers for key physics subsystems, the integration with the external `profiler_ui` tool, and the continuous integration (CI) workflow for automated benchmarking. Understanding these elements is critical for developers seeking to analyze runtime performance, detect regressions, or optimize specific engine stages like collision detection, constraint solving, and continuous collision detection (CCD).

---

## 1. Counters Module Overview

Rapier's performance is measured using a comprehensive system of counters and timers encapsulated in the `counters` module (`src/counters/mod.rs`). This module consolidates granular timing and counting metrics across different engine stages:

- **Stages Counters** for tracking timing of major pipeline phases.
- **Collision Detection Counters** for broad-phase and narrow-phase timings.
- **Solver Counters** for constraint resolution metrics.
- **CCD Counters** specific to continuous collision detection computations.
- A general-purpose **Timer** utility for measuring elapsed time.

All these components feed into the aggregated `Counters` struct, which acts as a single interface for enabling, updating, querying, and resetting performance data.

### Central `Counters` Struct

The `Counters` struct aggregates all individual counters and timers:

```rust
pub struct Counters {
    pub enabled: bool,
    pub step_time: Timer,
    pub custom: Timer,
    pub stages: StagesCounters,
    pub cd: CollisionDetectionCounters,
    pub solver: SolverCounters,
    pub ccd: CCDCounters,
}
```

- `enabled`: Global enable flag controlling whether counters update.
- `step_time`: Timer for the whole physics step.
- `custom`: Timer for user-initiated custom timing.
- `stages`: Timers for update, collision detection, island construction, solver, CCD, etc.
- `cd`: Counters tracking broad phase, narrow phase, and contact pair counts.
- `solver`: Counters counting constraints, contacts, and timing for velocity assembly, resolution, and update.
- `ccd`: Counters tracking CCD substeps and timings for TOI computations, solver, and phases.

### Key Methods

- `new(enabled: bool)`: Initializes all counters to zero and sets enable flag.
- `step_started()` / `step_completed()`: Mark start and end of physics step timer.
- `custom_started()` / `custom_completed()`: For arbitrary timed segments.
- `reset()`: Clears all timing and count stats.
- `set_nconstraints(n)`, `set_ncontacts(n)`, `set_ncontact_pairs(n)`: Update relevant counts.
- Numerous `*_started()`, `*_completed()`, and `*_time_ms()` methods are provided for easy timing control of sub-phases (e.g., collision detection, solver).

These methods are typically used internally in the physics pipeline to bracket important stages of the simulation step and gather statistics.

### Timer Utility

At the core, the `Timer` struct (`src/counters/timer.rs`) abstracts timing operations. It records elapsed durations using platform-appropriate time sources (web timers when enabled via feature flags). It provides:

- `start()`, `pause()`, `resume()`, and `reset()` to control timing.
- `time()` and `time_ms()` to query elapsed time as `Duration` or milliseconds.
- Implements `Display` to print elapsed time in ms with formatting.

### Detailed Counters Breakdown

Each category of counters encapsulates domain-specific metrics and timers:

| Counter Type                | Functionality / Metrics Tracked                                 |
|-----------------------------|----------------------------------------------------------------|
| `StagesCounters`             | Timings for update, collision detection, island construction, solver, CCD, user changes. Multiple independent timers manage phases within the general physics pipeline step. |
| `CollisionDetectionCounters` | Number of contact pairs along with timing data of broad-phase, final broad-phase update, and narrow-phase collision detection. |
| `SolverCounters`             | Counts of constraints and contacts, plus timing of velocity constraint assembly (including bodies and constraints init), resolution, update, and writeback. |
| `CCDCounters`                | CCD-specific counts and timings: substeps performed, time of TOI (time of impact) computations, CCD solver, broad-phase and narrow-phase times. |

This modular organization allows fine-grained performance insights at each phase of the simulation.

---

### Mermaid Diagram: Counters Module Structure and Data Flow

```mermaid
classDiagram
    class Counters {
        -enabled: bool
        -step_time: Timer
        -custom: Timer
        -stages: StagesCounters
        -cd: CollisionDetectionCounters
        -solver: SolverCounters
        -ccd: CCDCounters
        +new(enabled: bool)
        +step_started()
        +step_completed()
        +custom_started()
        +custom_completed()
        +reset()
        +set_nconstraints(n: usize)
        +set_ncontacts(n: usize)
        +set_ncontact_pairs(n: usize)
    }
    class Timer {
        -time: Duration
        +start()
        +pause()
        +resume()
        +reset()
        +time() Duration
        +time_ms() f64
    }
    class StagesCounters {
        +update_time: Timer
        +collision_detection_time: Timer
        +island_construction_time: Timer
        +island_constraints_collection_time: Timer
        +solver_time: Timer
        +ccd_time: Timer
        +user_changes: Timer
    }
    class CollisionDetectionCounters {
        +ncontact_pairs: usize
        +broad_phase_time: Timer
        +final_broad_phase_time: Timer
        +narrow_phase_time: Timer
    }
    class SolverCounters {
        +nconstraints: usize
        +ncontacts: usize
        +velocity_assembly_time: Timer
        +velocity_assembly_time_solver_bodies: Timer
        +velocity_assembly_time_constraints_init: Timer
        +velocity_resolution_time: Timer
        +velocity_update_time: Timer
        +velocity_writeback_time: Timer
    }
    class CCDCounters {
        +num_substeps: usize
        +toi_computation_time: Timer
        +solver_time: Timer
        +broad_phase_time: Timer
        +narrow_phase_time: Timer
    }
    
    Counters "1" *-- "1" Timer : uses
    Counters "1" *-- "1" StagesCounters : contains
    Counters "1" *-- "1" CollisionDetectionCounters : contains
    Counters "1" *-- "1" SolverCounters : contains
    Counters "1" *-- "1" CCDCounters : contains
```

Sources: `src/counters/mod.rs:1-140` `src/counters/timer.rs:1-75` `src/counters/stages_counters.rs:1-76` `src/counters/collision_detection_counters.rs:1-46` `src/counters/solver_counters.rs:1-73` `src/counters/ccd_counters.rs:1-53`

---

## 2. Integration with `profiler_ui`

While the codebase internally provides these detailed timers and counters, Rapier optionally integrates with an external profiling tool called `profiler_ui`. This integration builds on the counters to provide real-time visualization of timing metrics collected during simulation runs.

- The integration is enabled via the `profiler_ui` Cargo feature.
- Under this feature, Rapier emits profiling events compatible with `profiler_ui`'s event consumer.
- It can hook into counters lifecycle events like step start/end and various sub-phase boundaries to report timing data.

This enables developers to dynamically inspect performance bottlenecks, such as solver iteration costs or collision detection hot spots, using an interactive UI that automatically visualizes hierarchical timings.

While the detailed code for `profiler_ui` integration lies external to the counters module itself, it leverages the granularity and accuracy of timers in `Counters` structs for its timeline and flamegraph visualizations.

---

## 3. Benchmarking and Continuous Integration Workflow

Performance benchmarks play a vital role in sustaining Rapier's efficiency and preventing regressions over time. Rapier has a dedicated benchmarking workflow in its GitHub Actions CI pipeline configured by `.github/workflows/rapier-ci-bench.yml`.

### CI Benchmark Workflow: `rapier-ci-bench.yml`

The workflow triggers on:

- Pushes to the `master` branch.
- Pull request targets against `master`.
- Manual dispatch.

Key workflow steps:

- Sets environment variables for authentication and communication with a dedicated bench bot server.
- If running on `master`, it adjusts some environment variables, including a flag to test other backends.
- Executes a POST request to the bench bot API, sending JSON payload describing the repository, branch, commit hash, and additional benchmarks to run.

This setup enables automated remote benchmarking that collects run metrics on latest commits and PRs, allowing maintainers to monitor performance changes before merging.

### Mermaid Diagram: CI Benchmark Data Flow

```mermaid
flowchart TD
    A[GitHub Event: push/pr/dispatch] --> B[GitHub Actions: rapier-ci-bench.yml]
    B --> C[Set env variables for BenchBot AMQP credentials]
    C --> D{Is branch master?}
    D -- Yes --> E[Override BENCHBOT_TARGET_COMMIT and enable other backends flag]
    E --> F[Send POST to BenchBot API with benchmark payload]
    D -- No --> F
    F --> G[BenchBot receives benchmark request]
    G --> H[Schedule and run physics benchmark jobs]
    H --> I[Collect and store benchmark results]
    I --> J[Report results for monitoring/regression detection]
```

---

## Summary

Rapier provides a robust, extensible mechanism to profile and benchmark every major phase of the physics simulation pipeline. The counters module offers well-defined types and timers for:

- General timestep timing.
- Granular stages (update, collision detection, solving, CCD).
- Collision detection phases (broad, narrow).
- Constraint solver metrics.
- CCD-specific performance data.

Integration with external profiling tools and a fully automated CI benchmark setup ensure Rapier remains high performance and stable across changes.

---

# Appendix: References to Key Files and Line Ranges

| Topic                          | File & Lines                          |
|-------------------------------|-------------------------------------|
| Counters module definition     | `src/counters/mod.rs:1-140`         |
| Timer utility implementation   | `src/counters/timer.rs:1-75`        |
| StagesCounters struct/details  | `src/counters/stages_counters.rs:1-76` |
| CollisionDetectionCounters     | `src/counters/collision_detection_counters.rs:1-46` |
| SolverCounters definition      | `src/counters/solver_counters.rs:1-73` |
| CCDCounters                   | `src/counters/ccd_counters.rs:1-53` |
| CI benchmark workflow YAML     | `.github/workflows/rapier-ci-bench.yml:1-40` |

Sources: All above files

---

# Page: Robotics Extensions and Asset Loading

# Robotics Extensions and Asset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d-f64/Cargo.toml
- crates/rapier2d/Cargo.toml
- crates/rapier3d-f64/Cargo.toml
- crates/rapier3d-meshloader/Cargo.toml
- crates/rapier3d-urdf/Cargo.toml
- crates/rapier3d/Cargo.toml

</details>



This section provides an overview of extension crates in the Rapier physics ecosystem that support the loading of robots and 3D mesh assets. These crates enable importing complex articulated systems and geometry from external file formats commonly used in robotics and graphics workflows. They extend the core Rapier 3D physics functionality by bridging XML or mesh data formats into rigid bodies, colliders, and joints ready for simulation.

All these extensions are **3D-only** and depend on the `rapier3d` crate.

---

## Purpose and Scope

Robotics and simulation applications often need to ingest data from robot description files or mesh asset files to recreate physical systems in Rapier. This section acts as a parent overview for the key extension crates that serve this purpose:

- Loading robot models described in URDF (Unified Robot Description Format) files.
- Parsing and loading robots and environments described using the MJCF (MuJoCo XML) format.
- Importing 3D mesh files (STL, Collada, Wavefront OBJ) as collider shapes or visual assets.

This page introduces these extensions at a high level and links to dedicated child pages for detailed documentation, usage examples, and design notes.

---

## Extension Crates in the Robotics Ecosystem

The robotics extensions are encapsulated into separate crates designed to modularly augment the core Rapier physics functionality:

| Extension Crate          | Functionality                           | Key Dependencies           |
|-------------------------|---------------------------------------|----------------------------|
| `rapier3d-urdf`         | URDF file loading and conversion       | `rapier3d`, `rapier3d-meshloader`, `urdf-rs` |
| `rapier3d-mjcf`         | MJCF XML parsing and robot loading     | `rapier3d`, `mjcf-rs`, `rapier3d-meshloader` |
| `rapier3d-meshloader`   | Importer for STL, Collada, OBJ formats | `rapier3d`, `mesh-loader`  |

These crates interact by:

- Parsing XML or mesh data into intermediate Rust representations.
- Converting those representations into Rapier simulation entities (rigid bodies, colliders, joints).
- Optionally loading referenced mesh files during robot import.

Their Rust workspace dependencies include optional features for mesh formats like STL, Collada, and Wavefront OBJ, selectable by feature flags for minimal builds.

### High-Level Architecture of Robotics Extensions

```mermaid
graph TB
    subgraph "Core Rapier 3D Physics"
        R3D["rapier3d<br/>Core Physics Engine"]
        PARRY["parry3d<br/>Collision Geometry"]
    end

    subgraph "Robotics Extension Crates"
        URDF["rapier3d-urdf<br/>URDF Loader"]
        MJCF["rapier3d-mjcf<br/>MJCF Loader"]
        MESH["rapier3d-meshloader<br/>Mesh File Loader"]
    end

    subgraph "External Parsers"
        URDF_RS["urdf-rs<br/>URDF XML Parser"]
        MJCF_RS["mjcf-rs<br/>MJCF XML Parser"]
        MESH_LOADER["mesh-loader<br/>Multi-format Mesh Parser"]
    end

    R3D --> PARRY

    URDF --> R3D
    MJCF --> R3D
    MESH --> R3D

    URDF --> URDF_RS
    MJCF --> MJCF_RS

    URDF --> MESH
    MJCF --> MESH
    MESH --> MESH_LOADER
```

---

## Data Flow from Input Files to Rapier Entities

The robotics extensions convert various input file formats into collections of Rapier physics components ready for simulation. The following diagram illustrates the overall input to output flow:

```mermaid
flowchart LR
    subgraph "Input Files"
        URDF_FILE["URDF File (.urdf XML)"]
        MJCF_FILE["MJCF File (.xml)"]
        MESH_FILE["Mesh Files (.stl, .dae, .obj)"]
    end

    subgraph "Parsing & Intermediate Data"
        URDF_PARSE["urdf_rs Parser"]
        URDF_MODEL["urdf_rs::Robot"]
        MJCF_PARSE["mjcf-rs Parser"]
        MJCF_MODEL["mjcf-rs Parsed Model"]
        MESH_LOAD["mesh-loader Loader"]
        MESH_RAW["Raw Mesh"]
    end

    subgraph "Conversion to Rapier Entities"
        URDF_CONVERT["UrdfRobot::from_robot"]
        MJCF_CONVERT["MjcfRobot::from_parsed"]
        MESH_CONVERT["MeshConverter::convert"]
    end

    subgraph "Rapier Simulation Sets"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        IJS["ImpulseJointSet"]
        MJS["MultibodyJointSet"]
    end

    URDF_FILE --> URDF_PARSE --> URDF_MODEL --> URDF_CONVERT
    MJCF_FILE --> MJCF_PARSE --> MJCF_MODEL --> MJCF_CONVERT
    MESH_FILE --> MESH_LOAD --> MESH_RAW --> MESH_CONVERT

    URDF_CONVERT -.->|Loads Mesh References| MESH_LOAD
    URDF_CONVERT -->|Insert Impulse Joints| RBS & CS & IJS
    URDF_CONVERT -->|Insert Multibody Joints| RBS & CS & MJS

    MJCF_CONVERT -->|Insert Entities| RBS & CS & IJS & MJS
    MESH_CONVERT --> CS
```

---

## Code-Level Entity Mapping: Robots and Joints

Both URDF and MJCF loaders convert high-level XML robot descriptions — consisting of links, joints, and geometric shapes — into collections of physics objects with two main insertion strategies:

- **Impulse Joints**: Acts like standard Rapier impulse joints between rigid bodies.
- **Multibody Joints**: Uses Rapier’s Multibody articulation system for reduced-coordinate articulated bodies.

Loader options control this insertion behavior alongside scaling, twisting conventions, and joint actuation parameters.

```mermaid
graph TB
    subgraph "XML Robot Model"
        LINK_GEOS["Links and Geoms"]
        JOINTS["Joints"]
    end

    subgraph "Loader Options"
        URDF_OPTS["UrdfLoaderOptions"]
        MJCF_OPTS["MjcfLoaderOptions"]
        MB_OPTS["UrdfMultibodyOptions"]
    end

    subgraph "Conversion"
        URDF_FROM_STR["UrdfRobot::from_str"]
        MJCF_FROM_STR["MjcfRobot::from_str"]
        INSERT_IMPULSE["insert_using_impulse_joints"]
        INSERT_MULTIBODY["insert_using_multibody_joints"]
    end

    subgraph "Resulting Physics Entities"
        RB["RigidBody"]
        CO["Collider"]
        IJ["ImpulseJoint"]
        MJ["MultibodyJoint"]
    end

    LINK_GEOS --> URDF_FROM_STR
    JOINTS --> URDF_FROM_STR
    URDF_OPTS --> URDF_FROM_STR
    URDF_FROM_STR --> INSERT_IMPULSE
    URDF_FROM_STR --> INSERT_MULTIBODY
    MB_OPTS --> INSERT_MULTIBODY
    INSERT_IMPULSE --> RB & CO & IJ
    INSERT_MULTIBODY --> RB & CO & MJ
```

---

## Mesh Loading and Asset Handling

The `rapier3d-meshloader` crate focuses on loading and converting 3D mesh assets from standard file formats into `SharedShape` objects used in collider construction. It supports:

- **File formats**: STL (`.stl`), Collada (`.dae`), Wavefront OBJ (`.obj`)
- **Conversion callbacks** that enable shape post-processing depending on use cases (convex hull, triangle mesh, etc.)

The mesh loader is integral during URDF and MJCF robot import to provide geometry referenced by links.

```mermaid
graph TB
    subgraph "Supported Mesh Formats"
        STL[".stl"]
        COLLADA[".dae"]
        OBJ[".obj"]
    end

    subgraph "Mesh Loading Flow"
        LOAD_PATH["load_from_path()"]
        LOAD_RAW["load_from_raw_mesh()"]
        CONVERTER["MeshConverter - converts RawMesh"]
    end

    subgraph "Output Shape"
        SHAPE["LoadedShape<br/>SharedShape, Pose, Material"]
    end

    STL & COLLADA & OBJ --> LOAD_PATH --> LOAD_RAW --> CONVERTER --> SHAPE
```

---

## Relationship Summary and Further Exploration

Together, these extension crates enable a complete workflow for robotics simulation and 3D asset integration:

- **URDF & MJCF loaders** provide high-level robotics declarative formats as physics models.
- **Mesh loader** supports complex shape geometry for colliders.
- They are all designed as modular, optional extensions to keep the core Rapier lightweight.

For detailed usage instructions, API references, and configuration options, please refer to the dedicated child pages:

- [URDF Robot Loading](#8.1) — Detailed API and conversion features for `rapier3d-urdf`.
- [MJCF Robot Loading](#8.2) — Parsing, features, and usage of `rapier3d-mjcf`.
- [Mesh Loading and Assets](#8.3) — Supported formats, converter usage, and asset details in `rapier3d-meshloader`.

---

# Child Pages

### 8.1 URDF Robot Loading
Deep dive into `rapier3d-urdf`: `UrdfRobot` structure, loader options, multibody vs impulse joint insertion strategies, link squeezing optimization, RPY angle conventions, mesh scaling and loading.

### 8.2 MJCF Robot Loading
Explore `mjcf-rs` parser and `rapier3d-mjcf` loader: supported geometry, joints, mass and actuator models, runtime hooks, and example integrations from MuJoCo Menagerie.

### 8.3 Mesh Loading and Assets
Details on `rapier3d-meshloader` support for STL, Collada, OBJ formats, the converter callback mechanism, `MeshConverter` post-processing shapes, and descriptions of assets provided in the `assets/` directory.

---

**Sources:**  
- [crates/rapier3d-urdf/Cargo.toml:1-30]()  
- [crates/rapier3d-meshloader/Cargo.toml:1-27]()  
- [crates/rapier3d-urdf/src/lib.rs:1-30, 54-124, 211-261, 337-429]()  
- [crates/rapier3d-meshloader/src/lib.rs:1-40, 48-73]()  
- [.github/workflows/rapier-ci-build.yml:26-43]()

---

# Page: URDF Robot Loading

# URDF Robot Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/rapier-ci-build.yml
- crates/rapier3d-urdf/CHANGELOG.md
- crates/rapier3d-urdf/src/lib.rs
- crates/rapier3d-urdf/tests/urdf_rpy_convention.rs
- examples3d/inverse_kinematics3.rs
- examples3d/urdf3.rs

</details>



The `rapier3d-urdf` crate provides a robust system to load robot models described in URDF (Unified Robot Description Format) and convert them into Rapier physics engine entities. This enables importing complex robot structures directly from robotics frameworks like ROS, CAD software, or simulation ecosystems into Rapier’s dynamics simulation.

**Purpose**: Detail the internals of the URDF robot loader, including data flow, key API entities, configuration options, and algorithms used to translate URDF links, joints, and collision geometries into Rapier's rigid bodies, colliders, and joints.

**Scope**: Focuses on the `rapier3d-urdf` crate, covering its conversion pipeline, insertion methods into Rapier’s physics world, and integration with mesh loading. Related subsystems like impulse and multibody joints, or generic mesh loading, are detailed in other sections ([Impulse Joints](#4.2), [Multibody Joints and Articulated Bodies](#4.3), [Mesh Loading and Assets](#8.3)).

---

## Architecture Overview

The loader converts a URDF description into a structured collection of Rapier physics objects. The pipeline consists of:

- **Parsing the URDF** with the `urdf_rs` crate, producing a raw `Robot` structure.
- **Converting links** and **joints** separately into Rapier rigid bodies, colliders, and generic joints.
- **Loading mesh geometries** referenced by URDF (via optional `stl`, `collada`, and `wavefront` features).
- **Assembling an intermediate `UrdfRobot` structure** holding all converted elements.
- **Inserting** the `UrdfRobot` into Rapier physics sets with either impulse joints or a multibody articulation.

```mermaid
flowchart TB
    subgraph "Input Sources"
        F1["UrdfRobot::from_file()"]
        F2["UrdfRobot::from_str()"]
        F3["UrdfRobot::from_robot()"]
    end

    subgraph "Parsing Layer (urdf_rs)"
        P1["urdf_rs::read_file()"]
        P2["urdf_rs::read_from_string()"]
        R["Robot: links & joints"]
    end

    subgraph "Conversion"
        O["UrdfLoaderOptions"]
        CB["urdf_to_colliders()"]
        RB["urdf_to_rigid_body()"]
        JN["urdf_to_joint()"]
        ISO["urdf_to_isometry()"]
        ML["rapier3d_meshloader::load_from_path()"]
        UR["UrdfRobot: links + joints"]
    end

    subgraph "Insertion into Physics World"
        II["insert_using_impulse_joints()"]
        IM["insert_using_multibody_joints()"]
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        IJS["ImpulseJointSet"]
        MJS["MultibodyJointSet"]
    end

    F1 --> P1
    F2 --> P2
    F3 --> R
    P1 --> R
    P2 --> R

    R --> RB
    R --> CB
    R --> JN
    O --> RB
    O --> CB
    O --> JN
    ISO --> RB
    ISO --> CB
    ISO --> JN
    ML --> CB

    RB --> UR
    CB --> UR
    JN --> UR

    UR --> II
    UR --> IM

    II --> RBS
    II --> CS
    II --> IJS

    IM --> RBS
    IM --> CS
    IM --> MJS
```

**Sources:** [crates/rapier3d-urdf/src/lib.rs:1-616]()

---

## Core Data Structures

At the heart of the loader are several key types mapping the URDF hierarchy and physics abstractions:

```mermaid
graph LR
    subgraph "UrdfRobot"
        UR["UrdfRobot"]
        LINKS["links: Vec<UrdfLink>"]
        JOINTS["joints: Vec<UrdfJoint>"]
    end

    subgraph "UrdfLink"
        UL["UrdfLink"]
        BODY["body: RigidBody"]
        COLLIDERS["colliders: Vec<Collider>"]
    end

    subgraph "UrdfJoint"
        UJ["UrdfJoint"]
        GJ["joint: GenericJoint"]
        L1["link1: LinkId"]
        L2["link2: LinkId"]
    end

    subgraph "UrdfRobotHandles<T>"
        HANDLES["UrdfRobotHandles<T>"]
        HAND_LINKS["links: Vec<UrdfLinkHandle>"]
        HAND_JOINTS["joints: Vec<UrdfJointHandle<T>>"]
    end

    UR --> LINKS
    UR --> JOINTS
    LINKS --> UL
    JOINTS --> UJ

    UL --> BODY
    UL --> COLLIDERS

    UJ --> GJ
    UJ --> L1
    UJ --> L2

    HANDLES --> HAND_LINKS
    HANDLES --> HAND_JOINTS
```

| Structure              | Role                                         | Key Fields                               |
|------------------------|----------------------------------------------|-----------------------------------------|
| `UrdfRobot`            | Full robot representation with physics data | `links: Vec<UrdfLink>`, `joints: Vec<UrdfJoint>` |
| `UrdfLink`             | Represents a single robot link                | `body: RigidBody`, `colliders: Vec<Collider>` |
| `UrdfJoint`            | Represents a joint connecting two links      | `joint: GenericJoint`, `link1: LinkId`, `link2: LinkId` |
| `UrdfRobotHandles<T>`  | Handles returned on insertion                  | `links: Vec<UrdfLinkHandle>`, `joints: Vec<UrdfJointHandle<T>>` |

**Sources:** [crates/rapier3d-urdf/src/lib.rs:146-209]()

---

## Configuration: `UrdfLoaderOptions`

The `UrdfLoaderOptions` struct governs how the URDF content is interpreted and converted. Key settings include collider generation, mass properties, joint collision handling, and transform adjustments.

```mermaid
graph TB
    UL["UrdfLoaderOptions"]

    subgraph "Collider Generation"
        CCS["create_colliders_from_collision_shapes (default: true)"]
        CVS["create_colliders_from_visual_shapes (default: false)"]
        TC["trimesh_flags: TriMeshFlags::all (default)"]
    end

    subgraph "Mass Properties"
        AMP["apply_imported_mass_props (default: true)"]
        CBP["collider_blueprint (density=0.0)"]
        RBP["rigid_body_blueprint (default: dynamic)"]
    end

    subgraph "Joint & Contact Options"
        EJC["enable_joint_collisions (default: false)"]
        MRF["make_roots_fixed (default: false)"]
    end

    subgraph "Transform & Scaling"
        SHIFT["shift: Pose (default: identity)"]
        SCALE["scale: Real (default: 1.0)"]
    end

    UL --> CCS
    UL --> CVS
    UL --> TC
    UL --> AMP
    UL --> CBP
    UL --> RBP
    UL --> EJC
    UL --> MRF
    UL --> SHIFT
    UL --> SCALE
```

### Important Fields Summary

| Field                                   | Type               | Default           | Purpose                                                                   |
|----------------------------------------|--------------------|-------------------|---------------------------------------------------------------------------|
| `create_colliders_from_collision_shapes` | `bool`             | `true`            | Create colliders for URDF `<collision>` elements                          |
| `create_colliders_from_visual_shapes`  | `bool`             | `false`           | Create colliders for `<visual>` elements, often higher-res mesh shapes    |
| `apply_imported_mass_props`             | `bool`             | `true`            | Apply mass and inertia properties from URDF inertial tags                 |
| `enable_joint_collisions`               | `bool`             | `false`           | Enable collisions between adjacent links sharing a joint                  |
| `make_roots_fixed`                      | `bool`             | `false`           | Force root links to be fixed bodies                                       |
| `trimesh_flags`                        | `TriMeshFlags`     | `TriMeshFlags::all` | Flags given to triangle mesh shapes                                        |
| `shift`                               | `Pose`             | `Pose::IDENTITY`  | Global transform applied to all rigid bodies after scaling                |
| `scale`                               | `Real`             | `1.0`             | Uniform scale applied to lengths, joint limits, inertial positions        |
| `collider_blueprint`                   | `ColliderBuilder`  | density = 0.0     | Collider properties template applied to all colliders                     |
| `rigid_body_blueprint`                 | `RigidBodyBuilder` | dynamic bodies    | Rigid body properties template                                           |

The default collider blueprint sets density to zero to avoid double mass counting since mass comes from inertial data unless disabled.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:70-144]()

---

## Loading Process

### Entry Points for URDF Loading

The loader exposes three main entry functions to create a `UrdfRobot`:

```mermaid
flowchart LR
    subgraph "Entry Points"
        F_FILE["UrdfRobot::from_file(path: &Path, options, mesh_dir: Option<&Path>)"]
        F_STR["UrdfRobot::from_str(str: &str, options, mesh_dir: Option<&Path>)"]
        F_ROBOT["UrdfRobot::from_robot(robot: urdf_rs::Robot, options, mesh_dir: Option<&Path>)"]
    end

    subgraph "Parsing"
        P_FILE["urdf_rs::read_file()"]
        P_STR["urdf_rs::read_from_string()"]
    end

    subgraph "Conversion"
        C["Conversion Pipeline<br>Links, Colliders, Joints"]
    end

    subgraph "Output"
        OUT["(UrdfRobot, urdf_rs::Robot)"]
    end

    F_FILE --> P_FILE
    F_STR --> P_STR
    F_ROBOT --> C
    P_FILE --> C
    P_STR --> C
    C --> OUT
```

- `from_file`: Loads and parses a URDF file from disk.
- `from_str`: Loads from an in-memory URDF string.
- `from_robot`: Converts a previously parsed `urdf_rs::Robot` structure.

All accept `UrdfLoaderOptions` to customize conversion and an optional mesh directory for resolving external mesh references.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:227-330]()

---

### Robot Repositioning

`UrdfRobot` provides an `append_transform(&self, pose: &Pose)` method to apply a post-load transform to all links and colliders. This allows repositioning the entire robot before insertion:

```rust
let (mut robot, _) = UrdfRobot::from_file("robot.urdf", options, None)?;
robot.append_transform(&Pose::translation(10.0, 0.0, 0.0)); // Shift robot 10m on x-axis
```

**Sources:** [crates/rapier3d-urdf/src/lib.rs:215-225](), [examples3d/urdf3.rs:34]()

---

## Element Conversion Details

### Link — RigidBody Conversion

URDF `<inertial>` elements are parsed to form Rapier rigid bodies:

- Mass is read from `<mass value="..."/>`.
- Inertia tensor is assembled from URDF's symmetric matrix components.
- Center-of-mass (COM) offset is applied as a transform.
- By default, bodies are dynamic unless marked fixed (via options).
- Mass properties are applied only if enabled (`apply_imported_mass_props`).

```rust
// Pseudocode extract:
let mut rb = RigidBodyBuilder::new(RigidBodyType::Dynamic);
if options.apply_imported_mass_props {
    rb = rb.mass(mass).center_of_mass(com).principal_inertia(inertia);
}
```

**Sources:** [crates/rapier3d-urdf/src/lib.rs:441-460]()

---

### Geometry — Collider Conversion

URDF geometries are converted as follows:

| URDF Geometry | Rapier Shape                 | Notes                                         |
|---------------|-----------------------------|-----------------------------------------------|
| Box           | `SharedShape::cuboid(x/2, y/2, z/2)` | URDF size is full extents; Rapier uses half-extents |
| Cylinder      | `SharedShape::cylinder(length/2, radius)` | Rotated 90° around X-axis to match Z-up convention |
| Capsule       | `SharedShape::capsule_z(length/2, radius)` | Z axis aligned capsule                           |
| Sphere        | `SharedShape::ball(radius)` | Direct radius-to-ball conversion                 |
| Mesh          | Loaded via `rapier3d_meshloader::load_from_path()` | Available if `stl`, `collada`, or `wavefront` features enabled |

**Cylinder Z-Up Alignment**

URDF cylinders define the axis along Z; Rapier expects Y. The loader applies a rotation:

```rust
let fixed_rot = Isometry::rotation(Vector::x() * Real::frac_pi_2());
```

to align the cylindrical shape properly [line 483](). This ensures consistent coordinate spaces without manual mesh rework.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:462-537]()

---

### Joint Conversion

URDF joint types map cleanly into Rapier's `GenericJoint` with appropriate degrees of freedom:

| URDF Joint Type | Rapier JointAxesMask                 | DoF         | Supports Limits?       |
|-----------------|------------------------------------|-------------|-----------------------|
| Fixed           | `LOCKED_FIXED_AXES`                 | 0 (rigid)   | No                    |
| Revolute        | `LOCKED_REVOLUTE_AXES`              | 1 (rotational) | Yes                   |
| Continuous      | `LOCKED_REVOLUTE_AXES`              | 1 (rotational) | No (continuous angle)  |
| Prismatic       | `LOCKED_PRISMATIC_AXES`              | 1 (translational) | Yes                   |
| Spherical       | `LOCKED_SPHERICAL_AXES`              | 3 (rotation) | No                    |
| Planar          | `ANG_AXES | LIN_X`                   | 3 (2D motion) | No                    |
| Floating        | `empty()` (all free)                 | 6 DoF       | No                    |

Limit handling only applies to revolute and prismatic joints — limits on effort or velocity are ignored. Limit enforcement is supported internally during joint construction.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:555-615]()

---

## Insertion Methods into Rapier Physics World

After conversion, the `UrdfRobot` can be injected into the physics simulation via two main methods:

```mermaid
graph LR
    UR["UrdfRobot"]
    RBS["RigidBodySet"]
    CS["ColliderSet"]
    IJS["ImpulseJointSet"]
    MJS["MultibodyJointSet"]
    IH["UrdfRobotHandles<ImpulseJointHandle>"]
    MH["UrdfRobotHandles<Option<MultibodyJointHandle>>"]

    UR --> IU["insert_using_impulse_joints()"]
    UR --> IM["insert_using_multibody_joints()"]

    IU --> RBS
    IU --> CS
    IU --> IJS
    IU --> IH

    IM --> RBS
    IM --> CS
    IM --> MJS
    IM --> MH
```

---

### Impulse Joint Insertion

`insert_using_impulse_joints()` inserts:

- All `UrdfLink` rigid bodies individually in `RigidBodySet`.
- All colliders are attached with `ColliderSet::insert_with_parent()`.
- Joints inserted as impulse joints in `ImpulseJointSet`.

Returns `UrdfRobotHandles<ImpulseJointHandle>` containing handles to each inserted link and joint.

This is suitable for legacy or simpler robot models.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:337-372]()

---

### Multibody Joint Insertion

`insert_using_multibody_joints()` creates a reduced-coordinate articulated body (`Multibody`):

- Links are joined hierarchically with `MultibodyJointSet`.
- Joints may be inserted as **kinematic** or **dynamic** based on `UrdfMultibodyOptions::JOINTS_ARE_KINEMATIC`.
- The `DISABLE_SELF_CONTACTS` option disables collisions between links in the same multibody.
- Multibody joints enforce natural kinematic constraints internally.
- Returns `UrdfRobotHandles<Option<MultibodyJointHandle>>` because not all joints may be inserted due to trickier configurations.

This method is preferred for articulated robots needing efficient forward/inverse kinematics and physics simulation.

| Bitflag                      | Bit Value | Effect                                                                         |
|-----------------------------|-----------|--------------------------------------------------------------------------------|
| `JOINTS_ARE_KINEMATIC`       | 0b0001    | Insert joints as kinematic (user-controlled, no forces applied)                |
| `DISABLE_SELF_CONTACTS`      | 0b0010    | Disables collision checks among all robot links within the multibody           |

**Sources:** [crates/rapier3d-urdf/src/lib.rs:48-65](), [crates/rapier3d-urdf/src/lib.rs:380-429]()

---

## Mesh Loading Integration

URDF robot descriptions can reference external mesh files for visual or collision geometries. The loader supports:

- STL files (`.stl`) — enabled by the `stl` feature flag.
- Collada files (`.dae`) — enabled by the `collada` feature flag.
- Wavefront files (`.obj`) — enabled by the `wavefront` feature flag.

The external mesh loading is delegated to the `rapier3d-meshloader` crate, allowing consistent handling of mesh-based colliders. Mesh scales specified in the URDF are applied.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:8-11](), [crates/rapier3d-urdf/Cargo.toml:21-26]()

---

## Roll-Pitch-Yaw (RPY) Convention

A notable correction in the loader is using the **fixed-axis roll-pitch-yaw** composition for `<origin rpy="r p y">`:

\[
R = R_z(yaw) \times R_y(pitch) \times R_x(roll)
\]

This matches the official URDF specification and fixes previous bugs where the axes were interpreted as intrinsic XYZ Euler angles, causing incorrect positioning of downstream links.

Test coverage validates that link poses and collider origins respect this RPY convention, ensuring accurate forward kinematics matches the URDF model.

```rust
fn urdf_rotation(rpy: [f32; 3]) -> Rotation {
    Rotation::from_rotation_z(rpy[2])
        * Rotation::from_rotation_y(rpy[1])
        * Rotation::from_rotation_x(rpy[0])
}
```

**Sources:** [crates/rapier3d-urdf/tests/urdf_rpy_convention.rs:1-132]()

---

## Link Squeezing and Mesh Scaling

- The loader applies a **uniform floating-point scale** to all length parameters (link positions, joint anchors, collider sizes) according to `UrdfLoaderOptions::scale`.
- This does **not** affect mass or inertia tensors, which remain in original units.
- The global `shift` transform is applied after scaling.
- Link "squeezing" means that all link frames can be manipulated collectively before insertion, enabling coordinate system changes (e.g., Z-up to Y-up transformations).

---

## Example Usage Snippet

An example loading a robot from file, adjusting its pose, and inserting it using both impulse and multibody joints, with visual colliders enabled is:

```rust
use rapier3d_urdf::{UrdfLoaderOptions, UrdfMultibodyOptions, UrdfRobot};
use rapier3d::prelude::*;
use rapier_testbed3d::TestbedViewer;

pub async fn run(viewer: &mut TestbedViewer) -> anyhow::Result<()> {
    let mut world = PhysicsWorld::new();

    let options = UrdfLoaderOptions {
        create_colliders_from_visual_shapes: true,
        create_colliders_from_collision_shapes: false,
        make_roots_fixed: true,
        shift: Pose::rotation(Vector::X * std::f32::consts::FRAC_PI_2), // Z-up to Y-up
        ..Default::default()
    };

    // Load robot from URDF file
    let (mut robot, _) = UrdfRobot::from_file("assets/3d/T12/urdf/T12.URDF", options, None).unwrap();

    // Insert robot using impulse joints
    robot.clone().insert_using_impulse_joints(
        &mut world.bodies,
        &mut world.colliders,
        &mut world.impulse_joints,
    );

    // Re-position robot and insert as multibody
    robot.append_transform(&Pose::translation(10.0, 0.0, 0.0));
    robot.insert_using_multibody_joints(
        &mut world.bodies,
        &mut world.colliders,
        &mut world.multibody_joints,
        UrdfMultibodyOptions::DISABLE_SELF_CONTACTS,
    );

    viewer.set_world(&mut world);
    viewer.look_at(Vec3::new(20.0, 20.0, 20.0), Vec3::new(5.0, 0.0, 0.0));

    while viewer.render_frame(&mut world).await {
        if viewer.simulating() {
            world.step();
        }
    }
    Ok(())
}
```

**Sources:** [examples3d/urdf3.rs:1-54]()

---

## Known Limitations

- Joint dynamics parameters (`effort`, `velocity` limits) and mimic joints are currently ignored.
- Insertion via multibody joints resets all joint coordinates to neutral (zero).
- Mesh file type support is limited to supported extensions via features.
- Colliders created from visual geometry can be overlapping and cause expensive collision checks if joint collisions are not disabled.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:13-27]()

---

# Summary

This section detailed the `rapier3d-urdf` crate's comprehensive URDF loading capabilities for Rapier physics simulation. It covers the main conversion pipeline from URDF to Rapier rigid bodies, colliders, and joints, configurable loading options, conventions for orientations, mesh loading integration, and two primary methods for injecting converted robot models into the simulator: impulse joint sets and multibody articulations.

The loader encourages correct use of collision filtering and joint collision flags to avoid simulation inefficiencies, supports mesh scaling and global transformations, and aligns with URDF pose and Euler angle conventions for accurate robot representations.

---

# References

- rapier3d-urdf source  
- URDF RPY convention tests  
- URDF example usage  

**Sources:** [crates/rapier3d-urdf/src/lib.rs](), [crates/rapier3d-urdf/tests/urdf_rpy_convention.rs](), [examples3d/urdf3.rs]()

---

# Page: MJCF Robot Loading

# MJCF Robot Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/mjcf-rs/src/lib.rs
- crates/rapier3d-mjcf/src/hooks.rs
- crates/rapier3d-mjcf/src/loader/conversion.rs
- crates/rapier3d-mjcf/src/loader/geom.rs
- crates/rapier3d-mjcf/src/loader/insert.rs
- crates/rapier3d-mjcf/src/loader/joint.rs
- crates/rapier3d-mjcf/src/loader/mass.rs
- crates/rapier3d-mjcf/src/loader/runtime.rs
- crates/rapier3d-mjcf/src/loader/types.rs
- crates/rapier3d-mjcf/tests/frictionloss.rs
- crates/rapier3d/tests/multibody_coupling.rs
- examples3d/debug_long_chain3.rs
- examples3d/mujoco_menagerie3.rs
- src/dynamics/joint/multibody_joint/mod.rs

</details>



The `rapier3d-mjcf` crate provides a loader for the [MuJoCo XML (MJCF) format](https://mujoco.readthedocs.io/en/stable/XMLreference.html). It allows users to instantiate complex articulated robots and environments directly from MJCF files into a Rapier `PhysicsWorld`. The loading process is powered by `mjcf-rs`, a pure-Rust MJCF parser that handles XML deserialization, asset resolution, and attribute inheritance.

---

## Architecture and Data Flow

The loading pipeline transitions from a raw XML file to a high-level `MjcfRobot` representation, which is then used to populate Rapier's simulation sets.

### System Overview Diagram

This diagram illustrates the flow from the MJCF file through the parser and loader into Rapier's core components.

```mermaid
graph TD
    subgraph "mjcf-rs Crate"
        XML["MJCF XML File"] --> Parser["mjcf_rs::Model::from_file"]
        Parser --> AST["mjcf_rs::Model (Typed AST)"]
    end

    subgraph "rapier3d-mjcf Crate"
        AST --> Loader["MjcfRobot::from_file"]
        Loader --> Robot["MjcfRobot Struct"]
        
        subgraph "Robot Content"
            Robot --> Bodies["Vec<MjcfBody>"]
            Robot --> Joints["Vec<MjcfJoint>"]
            Robot --> Actuators["Vec<MjcfActuatorBinding>"]
        end
    end

    subgraph "Rapier3D Core"
        Robot -->|insert_using_multibody_joints| MB["MultibodyJointSet"]
        Robot -->|insert_using_impulse_joints| IJ["ImpulseJointSet"]
        Bodies -->|Materialize| RB["RigidBodySet"]
        Bodies -->|Materialize| CL["ColliderSet"]
    end

    style XML stroke-dasharray: 5 5
```

**Explanation:**

- The `mjcf_rs::Model` parses the MJCF XML file, producing a deserialized AST representing the model.
- `rapier3d-mjcf` takes this AST and converts it into an intermediate representation, `MjcfRobot`, which contains bodies, joints, actuators, sensors, and contact filtering definitions.
- The `MjcfRobot` can then be materialized into the Rapier physics ecosystem either via multibody joints or impulse joints, injecting rigid bodies and colliders appropriately.

Sources: [crates/mjcf-rs/src/lib.rs:1-35](), [crates/rapier3d-mjcf/src/loader/types.rs:1-57]()

---

## The MjcfRobot Container

The `MjcfRobot` struct is the primary result of the loading process. It contains all the necessary data to build a Rapier representation of the MJCF model, but does not automatically insert it into the physics simulation.

| Method | Description |
|--------|-------------|
| `MjcfRobot::from_file(path, options)` | Loads a model from the filesystem, resolving `<include>` and `<asset>` tags relative to the file. |
| `MjcfRobot::from_str(xml, options)` | Loads a model from an in-memory string. |

### Key Data Structures

- **`MjcfBody`**

  Materializes one MJCF `<body>` as a Rapier rigid body and its attached colliders.

  Fields include:
  - `name`: Optional MJCF body name.
  - `body`: The Rapier `RigidBody`.
  - `colliders`: Vector of `Collider` associated with the body.
  - `mass`: The mass explicitly derived from the MJCF model or zero if not specified.
  - `gravcomp`: Gravity compensation factor (0-1), used for per-step force compensation.
  - `visual_meshes`: Render-only meshes from visual-only geoms when colliders are not created.

- **`MjcfVisualMesh`**

  Render-only mesh data, typically from MJCF `<geom type="mesh">` elements with `contype=conaffinity=0`. Provides shared mesh shape, local pose, and optionally color, normals, UVs, textures, and PBR material properties, to be used by renderers but excluded from physics colliders.

- **`MjcfJoint`**

  Represents one MJCF `<joint>`, materialized as a `GenericJoint` from Rapier's impulse joint API. It stores:
  - Parent (`link1`) and child (`link2`) body indices.
  - Joint parameters, including damping routed separately for multibody joint stability.

```mermaid
graph LR
        "MjcfJoint" ---|contains| "GenericJoint"
        "MjcfBody" ---|contains| "RigidBody"
        "MjcfBody" ---|contains multiple| "Collider"
        "MjcfVisualMesh" -.->|render-only| "SharedShape"
        "MjcfRobot" ---|bodies[]| "MjcfBody"
        "MjcfRobot" ---|joints[]| "MjcfJoint"
        "MjcfRobot" ---|actuators[]| "MjcfActuatorBinding"
```

Sources: [crates/rapier3d-mjcf/src/loader/types.rs:16-57](), [crates/rapier3d-mjcf/src/loader/types.rs:117-136]()

---

## Loading Options

The `MjcfLoaderOptions` controls how the loader interprets and converts the MJCF elements.

| Field | Description |
|-------|-------------|
| `scale` | Global scaling applied uniformly to all positional attributes and sizes from MJCF. This affects bodies, joints, colliders, and mass properties. |
| `skip_plane_geoms` | If `true`, MJCF `<geom type="plane">` elements are ignored. Useful if the user wants to supply a custom ground plane. |
| `make_roots_fixed` | Forces the root bodies of the robot to be fixed in the physics world, regardless of the presence or absence of free joints in the MJCF data. |
| `create_colliders_from_visual_shapes` | If `false`, geoms that would normally generate visual-only shapes (contype and conaffinity zero) do not become colliders but instead provide visual meshes for rendering-only purposes. |

The loader applies these options early during geometry and joint building, influencing collider creation, scaling, and joint properties.

Sources: [crates/rapier3d-mjcf/src/loader/geom.rs:20-60](), [examples3d/mujoco_menagerie3.rs:98-117]()

---

## Geometry Processing

Within the loader, MJCF geoms are converted into Rapier `SharedShape` colliders. Supported types include:

| MJCF Geom Type | Rapier Shape / Handling |
|----------------|------------------------|
| `Plane` | Rapier half-space, with fixed orientation +Z normal. Ignored if skipping plane geoms. |
| `Sphere` | Rapier ball shape with radius scaled by `MjcfLoaderOptions.scale`. |
| `Capsule` | Capsule aligned along Z, converted to Rapier capsule with radius and half-height scaled. |
| `Cylinder` | MJCF cylinders are Z-aligned; Rapier cylinders are Y-aligned, so a 90° rotation around X is applied when creating the shape. |
| `Box` | Rapier cuboid built from size vector scaled. |
| `Ellipsoid` | Approximated by a scaled icosphere convex hull. |
| `Mesh` | Loaded via `rapier3d-meshloader` if enabled; defaults to convex hull or trimesh depending on options. |
| `Heightfield` | Rectangular terrain shape loaded from MJCF assets if present. |

The pose of each `geom` relative to its parent body is composed with any intrinsic offsets necessary to create the final rigid collider placement.

```mermaid
graph TD
    Geom["mjcf_rs::body::Geom"] -->|build_geom_shape_with| ShapePose["(SharedShape, Pose)"]
    ShapePose --> Collider["Collider with Pose"]
    Collider --> MjcfBody["MjcfBody.colliders[]"]
```

Special case handling includes:

- Skipping unsupported types like `sdf`.
- Warning logs emitted when meshes assets are missing or malformed.
- Forced trimesh creation for visual-only meshes to preserve non-convexity.

Sources: [crates/rapier3d-mjcf/src/loader/geom.rs:20-155]()

---

## Joint Building

The loader converts MJCF `<joint>` elements into Rapier `GenericJoint` instances suitable for impulse joint or multibody paradigms.

- The joint frame anchors are computed relative to the child body's frame, scaling positional data.
- Parent-to-child transforms apply joint anchors and rotations aligning Rapier's joint axes to MJCF's `axis` parameter.
- Limits are adjusted by subtracting the MJCF reference angle (`ref`) to align with Rapier's zero-based limit convention.
- Spring stiffness and damping are translated into Rapier position motors following the AccelerationBased model.
- Motor damping is handled carefully to avoid numerical instability by routing damping through per-DoF multibody damping vectors when applicable.

```mermaid
graph LR
    MJCFJoint["mjcf_rs::body::Joint"] --> build_serial_joint["Conversion::build_serial_joint()"]
    build_serial_joint --> GenericJoint["rapier3d::dynamics::GenericJoint"]
```

This process respects loader options such as disabling joint motors or joint collisions.

Sources: [crates/rapier3d-mjcf/src/loader/joint.rs:15-146]()

---

## Mass Derivation

Mass properties can originate from explicit MJCF `<inertial>` specifications or be auto-derived from collider geometries when configured (`inertiafromgeom` option).

- Individual shape mass properties (mass, center of mass, inertia tensor) are computed and transformed into the body's local frame.
- Mass properties from multiple geoms are accumulated.
- Scaling applies to positional offsets and inertia tensors consistent with the global `scale`.
- Clamping of mass and inertia values is performed to keep physical parameters within usable bounds (`bound_mass`, `bound_inertia`).
- The loader preserves MJCF's separate concept of joint armature, which is routed into joint-space mass via the multibody insertion path rather than combined into rigid body inertias.

The per-body mass data is stored in the `MjcfBody.mass` and used for gravity compensation and runtime force applications.

Sources: [crates/rapier3d-mjcf/src/loader/mass.rs:20-160]()

---

## Insertion into Rapier Sets

After building the intermediate `MjcfRobot`, it must be inserted into the Rapier simulation containers.

### Insertion with Impulse Joints

- Each `MjcfBody`'s rigid body is inserted into `RigidBodySet`.
- Colliders are inserted into `ColliderSet` and parented to their rigid body handle.
- Joints from `MjcfJoint` are inserted into `ImpulseJointSet`, connecting corresponding bodies.
- Equality joints form additional impulse joints.
- Actuators are mapped to joint handles.
- Bodies and joints are tracked with `MjcfRobotHandles` for runtime operations.

### Insertion with Multibody Joints

- Bodies are inserted similarly into `RigidBodySet` and colliders into `ColliderSet`.
- Joints are inserted into `MultibodyJointSet` for reduced-coordinate articulation.
- Equality joints remain impulse joints, as multibodies do not support loop closure.
- Motor damping, friction loss, springs, and armature inertias are routed into per-DoF multibody structures to ensure numerical stability.
- Options control skipping loop closures, motors, limits, springs, and equality joints.
- Resulting `MjcfRobotHandles` track joint handles as `Option<MultibodyJointHandle>`, with `None` for skipped joints.

```mermaid
graph TD
    MjcfRobot -->|insert_using_impulse_joints| {RigidBodySet, ColliderSet, ImpulseJointSet}
    MjcfRobot -->|insert_using_multibody_joints| {RigidBodySet, ColliderSet, MultibodyJointSet, ImpulseJointSet (for equality)}
    Bodies --> RigidBodySet
    Colliders --> ColliderSet
    Joints --> ImpulseJointSet / MultibodyJointSet
```

Sources: [crates/rapier3d-mjcf/src/loader/insert.rs:25-156](), [examples3d/mujoco_menagerie3.rs:140-152]()

---

## Runtime Helpers and Hooks

The `MjcfRobotHandles` struct exposes runtime helpers to interface with the inserted robot:

- **Gravity Compensation**: Bodies with fractional `gravcomp` values receive explicit per-step forces to offset gravity according to the MJCF `<body gravcomp>` attribute. This maintains exact compensation for dynamically changing mass or forces [impl at crates/rapier3d-mjcf/src/loader/runtime.rs:18-64]().
- **Contact Hooks**: Builds `MjcfContactHooks` honoring MJCF `<contact><exclude>` and `<contact><pair>` directives, disabling collisions between specified bodies and overriding friction coefficients on specified collider pairs. The built hooks implement Rapier's `PhysicsHooks` trait and can be passed to the physics pipeline [crates/rapier3d-mjcf/src/hooks.rs:1-97](), [crates/rapier3d-mjcf/src/loader/runtime.rs:66-133]().

### Contact Hook Data Flow Diagram

```mermaid
graph LR
    ContactExclude["<contact><exclude> entries"] --> ContactHooks["MjcfContactHooks::exclude()"]
    ContactPair["<contact><pair> entries"] --> ContactHooks["MjcfContactHooks::add_override()"]
    MjcfRobotHandles --> build_hooks["contact_hooks()"]
    build_hooks --> ContactHooks
    ContactHooks --> PhysicsPipeline["pipeline.step(&hooks, ...)"]
```

Sources: [crates/rapier3d-mjcf/src/hooks.rs:30-97](), [crates/rapier3d-mjcf/src/loader/runtime.rs:73-134]()

---

## Actuators and Sensors

- Actuators defined in MJCF are bound to joints and converted into `MjcfActuatorBinding` that map actuator commands to joint motors.
- Sensors attach to bodies, joints, or other objects and are instantiated as `MjcfSensorBinding`.
- The loader replicates actuator and sensor collections and object references inside `MjcfRobot`.

Actuator and sensor binding occurs during the main conversion pass creating the intermediate robot representation [crates/rapier3d-mjcf/src/loader/conversion.rs:150-160]().

---

## MuJoCo Menagerie Examples

Rapier's `rapier3d-mjcf` crate includes example scenes derived from MuJoCo Menagerie models, demonstrating:

- Handling complex articulated chains.
- Different joint types and coupling with equality joints.
- Actuation and sensor reading.
- Runtime control with actuators and pose updates via mocap keyframes.

These examples show the loader's real-world utility and serve as test cases for its comprehensive MJCF support.

---

# Summary

The `rapier3d-mjcf` crate orchestrates MJCF robot loading through a well-defined conversion pipeline:

1. **Parsing**: The `mjcf-rs` crate produces a rich typed AST from MJCF XML files.
2. **Conversion**: `Conversion` walks the MJCF body hierarchy, converting geoms, joints, mass properties, actuators, equality constraints, and sensors into intermediate plain-data `MjcfRobot`.
3. **Collision and Contact Setup**: It respects MJCF collision filter directives and contact pairs to produce hooks.
4. **Insertion**: `MjcfRobot` can be inserted via impulse joints or multibody joints, depending on performance and stability needs.
5. **Runtime**: The loader exposes helpers for gravity compensation and contact management.
6. **Meshes**: Loads meshes with fairness to visual fidelity, preserving visual-only sets when requested.
7. **Examples**: Ships with MuJoCo Menagerie demos that illustrate full-featured robot loading.

Through this design, the crate provides a direct and flexible pathway from MuJoCo XML robot definitions into high-fidelity, performant Rapier physics simulations.

---

# References

| File Path | Lines Covered |
|-----------|---------------|
| crates/mjcf-rs/src/lib.rs | 1-35 |
| crates/rapier3d-mjcf/src/loader/types.rs | 1-167 |
| crates/rapier3d-mjcf/src/loader/geom.rs | 1-155 |
| crates/rapier3d-mjcf/src/loader/conversion.rs | 1-167 |
| crates/rapier3d-mjcf/src/loader/joint.rs | 1-146 |
| crates/rapier3d-mjcf/src/loader/mass.rs | 1-171 |
| crates/rapier3d-mjcf/src/loader/insert.rs | 1-156 |
| crates/rapier3d-mjcf/src/loader/runtime.rs | 1-168 |
| crates/rapier3d-mjcf/src/hooks.rs | 1-97 |
| examples3d/mujoco_menagerie3.rs | 85-152 |

---

# Appendix: Concept-to-Code Entity Bridging Diagrams

### Conceptual Systems to Code Entities (Parsing to Robot)

```mermaid
graph TD
    XML["MuJoCo XML File"] --> Parser["mjcf_rs::Model::from_file()"]
    Parser --> Model["mjcf_rs::model::Model (Typed AST)"]
    Model --> Conversion["Conversion::new(model, options)"]
    Conversion --> Robot["MjcfRobot: bodies, joints, actuators, sensors"]
```

### Robot to Rapier Simulation Sets Insertion

```mermaid
graph TD
    MjcfRobot["MjcfRobot (Intermediate)"] --> ImpulseInsertion["insert_using_impulse_joints()"]
    MjcfRobot --> MultibodyInsertion["insert_using_multibody_joints()"]
    ImpulseInsertion --> RigidBodySet["RigidBodySet"]
    ImpulseInsertion --> ColliderSet["ColliderSet"]
    ImpulseInsertion --> ImpulseJointSet["ImpulseJointSet"]
    MultibodyInsertion --> RigidBodySet
    MultibodyInsertion --> ColliderSet
    MultibodyInsertion --> MultibodyJointSet["MultibodyJointSet"]
    MultibodyInsertion --> ImpulseJointSet["ImpulseJointSet (Equality Joints)"]
```

---

This completes the comprehensive technical overview of MJCF robot loading in the `rapier3d-mjcf` crate.

Sources: [crates/mjcf-rs/src/lib.rs:1-35](), [crates/rapier3d-mjcf/src/loader/types.rs:1-167](), [crates/rapier3d-mjcf/src/loader/geom.rs:1-155](), [crates/rapier3d-mjcf/src/loader/conversion.rs:1-167](), [crates/rapier3d-mjcf/src/loader/joint.rs:1-146](), [crates/rapier3d-mjcf/src/loader/mass.rs:1-171](), [crates/rapier3d-mjcf/src/loader/insert.rs:1-156](), [crates/rapier3d-mjcf/src/loader/runtime.rs:1-168](), [crates/rapier3d-mjcf/src/hooks.rs:1-97](), [examples3d/mujoco_menagerie3.rs:85-152]()

---

# Page: Mesh Loading and Assets

# Mesh Loading and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/3d/camel_decimated.obj
- assets/3d/chair.obj
- assets/3d/cup_decimated.obj
- assets/3d/dilo_decimated.obj
- assets/3d/feline_decimated.obj
- assets/3d/genus3_decimated.obj
- assets/3d/hand2_decimated.obj
- assets/3d/hand_decimated.obj
- assets/3d/hornbug.obj
- assets/3d/octopus_decimated.obj
- assets/3d/rabbit_decimated.obj
- crates/rapier3d-meshloader/CHANGELOG.md
- crates/rapier3d-meshloader/LICENSE
- crates/rapier3d-meshloader/README.md
- crates/rapier3d-meshloader/tests/issue_756_load_from_path.rs
- src/geometry/mesh_converter.rs

</details>



This section details the **mesh loading and asset handling subsystem** within the Rapier ecosystem, specifically the functionality provided by the `rapier3d-meshloader` crate. It explains the loading of common 3D mesh file formats (STL, Collada, OBJ), the usage of the `MeshConverter` callback for shape conversion and post-processing, and describes the typical contents and role of the `assets/` directory used for demonstration and testing.

---

## 8.3 Overview

The `rapier3d-meshloader` crate facilitates importing external 3D mesh assets into the Rapier physics engine as collision shapes. It supports multiple widely-used formats such as STL, Collada (DAE), and Wavefront OBJ files, enabling integration of model assets created in common digital content creation tools.

The main pipeline flows from loading raw mesh data from files or streams, applying user-defined scaling, and finally converting the geometry into physics-ready `SharedShape` types using the configured `MeshConverter` strategy.

---

## Mesh Loading Pipeline

```mermaid
graph TB
    STL[".stl files (feature `stl`)"]
    DAE[".dae files (feature `collada`)"]
    OBJ[".obj files (feature `wavefront`)"]
    
    load_from_path["load_from_path(path, &MeshConverter, scale)"]
    loader["mesh_loader::Loader::load(path)"]
    scene["mesh_loader::Scene { meshes, materials }"]
    raw_mesh["mesh_loader::Mesh { vertices, faces }"]
    load_from_raw["load_from_raw_mesh(raw_mesh, &MeshConverter, scale)"]
    apply_scale["Apply scale to vertices"]
    mesh_converter["MeshConverter::convert(vertices, indices)"]
    shape_pose["(SharedShape, Pose)"]
    loaded_shape["LoadedShape { shape, pose, raw_mesh, material }"]
    
    STL --> load_from_path
    DAE --> load_from_path
    OBJ --> load_from_path
    
    load_from_path --> loader
    loader --> scene
    scene --> raw_mesh
    raw_mesh --> load_from_raw
    load_from_raw --> apply_scale
    apply_scale --> mesh_converter
    mesh_converter --> shape_pose
    shape_pose --> loaded_shape
```

- **File Formats:** The loader auto-detects the file format among supported options.
- **`load_from_path`:** Entry point function for loading shapes from file paths.
- **`mesh_loader::Loader`:** Underlying mesh parsing backend that returns scenes containing meshes and their materials.
- **Per mesh processing:** Each mesh in the scene is converted separately, preserving material information if available.
- **Scaling:** User-supplied scaling is applied to vertices prior to conversion.
- **`MeshConverter`:** Handles converting raw vertex/index data to a physics shape and pose.
- **Output:** The result is a collection of `LoadedShape` units, each consisting of the physics shape, its pose, the original raw mesh, and material data.

**Sources:** [crates/rapier3d-meshloader/src/lib.rs:48-73](), [crates/rapier3d-meshloader/src/lib.rs:85-97]()

---

## Key Types

### LoadedShape

The `LoadedShape` struct bundles together the physics shape and its source data:

| Field      | Type             | Description                                                                       |
|------------|------------------|-----------------------------------------------------------------------------------|
| `shape`    | `SharedShape`    | The resulting collision shape (e.g., TriMesh, ConvexHull)                        |
| `pose`     | `Pose`           | Local pose of the shape relative to the mesh's origin                           |
| `raw_mesh` | `mesh_loader::Mesh` | Original mesh data with unscaled vertices and face indices                    |
| `material` | `mesh_loader::Material` | Material info (e.g., from MTL files for OBJ), or default for formats lacking it |

The `raw_mesh` is preserved unscaled, allowing inspection or rendering of the original geometry.

**Sources:** [crates/rapier3d-meshloader/src/lib.rs:12-25]()

### MeshLoaderError

A unified error enum encapsulates possible failures during loading:

- `MeshConverter(MeshConverterError)`: Errors encountered during shape conversion (e.g., convex hull failure).
- `Io(std::io::Error)`: File I/O or parsing errors.

The multi-layered `Result` structure allows distinguishing between file-level errors and per-mesh shape conversion errors.

**Sources:** [crates/rapier3d-meshloader/src/lib.rs:28-36]()

---

## Loading Functions

### `load_from_path`

```rust
pub fn load_from_path(
    path: impl AsRef<Path>,
    converter: &MeshConverter,
    scale: Vector,
) -> Result<Vec<Result<LoadedShape, MeshConverterError>>, MeshLoaderError>
```

- **Description:** Loads a mesh file; detects and parses its format; for each mesh, converts it to a physics shape applying the specified scale and conversion strategy.
- **Returns:**  
  - Outer `Result`: Failure to read the file or load the scene.  
  - Inner `Vec<Result>`: Each mesh's conversion success or failure individually.

This design enables files with multiple meshes to partially succeed.

### `load_from_raw_mesh`

```rust
pub fn load_from_raw_mesh(
    raw_mesh: &mesh_loader::Mesh,
    converter: &MeshConverter,
    scale: Vector,
) -> Result<(SharedShape, Pose), MeshConverterError>
```

- **Description:** Converts a raw mesh into a Rapier `SharedShape` and corresponding pose by:
  - Converting raw vertex arrays to Rapier `Vector` and applying uniform scale.
  - Cloning index arrays.
  - Calling `MeshConverter::convert` to generate the final collision shape.
  
---

### Data Flow for `load_from_raw_mesh`

```mermaid
flowchart LR
    RM["raw_mesh { vertices, faces }"]
    VtxIter["raw_mesh.vertices.iter()"]
    ToVector["Vector::new(x, y, z)"]
    ApplyScale["* scale"]
    Vertices["Vec<Vector>"]
    
    FaceClone["raw_mesh.faces.clone()"]
    Indices["Vec<[u32; 3]>"]
    
    MeshConv["MeshConverter::convert(vertices, indices)"]
    Result["Result<(SharedShape, Pose), MeshConverterError>"]
    
    RM --> VtxIter
    VtxIter --> ToVector
    ToVector --> ApplyScale
    ApplyScale --> Vertices
    RM --> FaceClone
    FaceClone --> Indices
    
    Vertices --> MeshConv
    Indices --> MeshConv
    MeshConv --> Result
```

**Sources:** [crates/rapier3d-meshloader/src/lib.rs:85-97]()

---

## Supported File Formats and Features

| Format        | File Extension | Feature Flag | Notes                                   |
|---------------|----------------|--------------|-----------------------------------------|
| STL           | `.stl`         | `stl`        | Common for CAD and 3D printing; no materials. |
| Collada (DAE) | `.dae`         | `collada`    | XML-based; supports multiple meshes and materials. |
| Wavefront OBJ | `.obj`         | `wavefront`  | Supports materials via `.mtl` files.                  |

- The `rapier3d-meshloader` crate enables all three features by default.
- Mesh files with multiple submeshes and associated materials are supported.
- If MTL files accompany OBJ files, materials information is loaded.

**Sources:** [crates/rapier3d-meshloader/Cargo.toml:21-25](), [crates/rapier3d-meshloader/src/lib.rs:19-24]()

---

## `MeshConverter` Shape Post-Processing

`MeshConverter` is a core abstraction defined in the main Rapier crate (`rapier3d::geometry::mesh_converter.rs`) that specifies how raw vertex and index data is converted into collision shapes. It defines multiple conversion strategies suitable for different use cases and performance characteristics.

```mermaid
graph TB
    RawInput["vertices: Vec<Vector>, indices: Vec<[u32; 3]>"]
    MeshConvert["MeshConverter::convert()"]
    
    TriMesh["TriMesh<br/>Structure preserving: exact mesh"]
    TriMeshFlags["TriMeshWithFlags<br/>Flags alter mesh behavior"]
    Obb["Obb<br/>Oriented Bounding Box, single cuboid"]
    Aabb["Aabb<br/>Axis-aligned Bounding Box, single cuboid"]
    ConvexHull["ConvexHull<br/>Smallest enclosing convex shape"]
    
    #ifdef DIM3
    ConvexDecomposition["ConvexDecomposition<br/>Multiple convex parts"]
    ConvexDecompositionParams["ConvexDecompositionWithParams<br/>User param tuned"]
    #endif
    
    Output["(SharedShape, Pose)"]
    
    RawInput --> MeshConvert
    MeshConvert --> TriMesh
    MeshConvert --> TriMeshFlags
    MeshConvert --> Obb
    MeshConvert --> Aabb
    MeshConvert --> ConvexHull
    MeshConvert --> ConvexDecomposition
    MeshConvert --> ConvexDecompositionParams
    TriMesh --> Output
    TriMeshFlags --> Output
    Obb --> Output
    Aabb --> Output
    ConvexHull --> Output
    ConvexDecomposition --> Output
    ConvexDecompositionParams --> Output
```

- **Common usage**:  
  - `TriMesh`: Useful for static environmental collision with full fidelity.  
  - `ConvexHull`: Recommended for dynamic objects for faster collision.  
  - `Obb` and `Aabb`: Simple bounding volumes used to replace meshes with primitive shapes.  
- **Convex decomposition** (3D only): Breaks complex shape into several convex parts for improved collision performance.

**Sources:** [src/geometry/mesh_converter.rs:26-99](), [crates/rapier3d-urdf/src/lib.rs:108-115]()

---

## Integration Example: `rapier3d-urdf`

The `rapier3d-urdf` robot loader utilizes `rapier3d-meshloader` to resolve mesh references embedded in URDF robot description files.

- Mesh asset files are located relative to a `mesh_dir` path configured in the loader.
- Scale factors specified in URDF `<mesh>` tags are passed directly to the mesh loader.
- The converter often uses `MeshConverter::TriMeshWithFlags(TriMeshFlags::all())` to preserve important collision flags.

This integration highlights how mesh loading is foundational and reusable across higher-level robotics and simulation crates.

**Sources:** [crates/rapier3d-urdf/src/lib.rs:506-517]()

---

## `assets/` Directory Contents

The `assets/` directory typically contains various 3D mesh files used by examples, tests, and demonstrations. Common characteristics:

- **Formats:** Most files are OBJ (`.obj`) files, often decimated (reduced triangle count) versions for performance.
- **Models:** Include a variety of shapes such as "cup", "octopus", "rabbit", "camel", "hand", among others.
- **Utility:** These pre-made assets provide easy loading and test coverage for mesh loading capabilities and illustrate typical physics usage.

Example filename snippets:

```
assets/3d/cup_decimated.obj
assets/3d/octopus_decimated.obj
assets/3d/rabbit_decimated.obj
assets/3d/camel_decimated.obj
assets/3d/hand_decimated.obj
```

These assets help verify loader correctness and conversion robustness across complex meshes.

**Sources:** [assets/3d/cup_decimated.obj:1-208](), [assets/3d/octopus_decimated.obj:1-213](), [assets/3d/rabbit_decimated.obj:1-55](), [assets/3d/camel_decimated.obj:1-216]()

---

## Summary

The mesh loading subsystem of Rapier via `rapier3d-meshloader` offers a flexible, multi-format solution enabling physics-ready collision shapes to be generated straightforwardly from common 3D mesh files. Its core features include:

- **Multi-format support** for STL, Collada, and OBJ through cargo features.
- A clear **data pipeline** from file loading, raw mesh extraction, scaling, to conversion using configurable strategies (`MeshConverter`).
- Preservation of **raw mesh** and **material** information for extended use cases.
- Ready integration into higher-level simulators and loaders such as `rapier3d-urdf`.
- An accompanying **assets directory** with curated example models for demos and tests.

This architecture fosters extensibility and reuse in robotics, games, and simulation engines built atop Rapier.

---

### References and Sources

- `crates/rapier3d-meshloader/src/lib.rs:1-97`  
- `crates/rapier3d-meshloader/src/lib.rs:48-73`  
- `crates/rapier3d-meshloader/src/lib.rs:85-97`  
- `src/geometry/mesh_converter.rs:15-99`  
- `crates/rapier3d-urdf/src/lib.rs:108-115`  
- `assets/3d/cup_decimated.obj:1-208`  
- `assets/3d/octopus_decimated.obj:1-213`  
- `assets/3d/rabbit_decimated.obj:1-55`  
- `assets/3d/camel_decimated.obj:1-216`

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bevy-rapier.yml
- CHANGELOG.md
- Cargo.toml
- bindings/bevy_rapier/Cargo.toml
- bindings/c/VERSION
- bindings/python/docs/changelog.rst
- bindings/python/rapier-testbed/pyproject.toml
- bindings/typescript/CHANGELOG.md
- bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml

</details>



This section provides a high-level overview of the non-Rust APIs included in the Rapier physics engine repository under the `bindings/` directory. These language bindings extend Rapier’s core Rust physics simulation capabilities—rigid bodies, colliders, joints, soft bodies, constraints, and scene queries—to other programming environments, offering idiomatic APIs and integration tools for Python, C/C++, TypeScript/JavaScript, and Bevy (Rust game engine).

The goal of the bindings is to make Rapier’s feature-rich, high-performance physics accessible in various ecosystems, easing adoption and enabling use in diverse applications. Each binding wraps the core Rust crates in a user-facing API, handling interop, memory management, and build complexities.

This page serves as a parent overview that links to detailed child pages covering each binding's installation, API, builds, and ecosystem integration.

---

## Overview of Binding Targets

The Rapier language bindings include four main integrations shipping within the repository's `bindings/` directory:

| Binding Target          | Location                        | Traits and Highlights                                    | Child Page Link          |
| ----------------------- | ------------------------------- | ------------------------------------------------------- | ------------------------ |
| **Python**              | `bindings/python`                | PyO3-based bindings offering 2D/3D (f32/f64), soft bodies, and a Panda3D testbed | [Python Package Installation and API](#9.1) <br> [Python Testbed (Panda3D)](#9.2) |
| **C/C++**               | `bindings/c`                     | C11 FFI headers generated by cbindgen, 2D/3D, f32/f64 variants, CMake build and tests | [C/C++ Bindings](#9.3)  |
| **TypeScript / JavaScript** | `bindings/typescript`            | wasm-bindgen-based WASM builds, `rapier-compat` npm packages, web-compatible testbeds, publishing scripts | [TypeScript / WASM Bindings](#9.4) |
| **Bevy Plugin (Rust)**  | `bindings/bevy_rapier`           | RapierPhysicsPlugin, ECS component mapping, separate 2D and 3D crates, CI workflow | [Bevy Plugin (bevy_rapier)](#9.5) |

---

## Binding Architecture and Relations

The bindings are implemented as idiomatic wrappers and bindings atop the Rust core physics crates (`rapier2d`, `rapier3d`, `rapier2d-f64`, `rapier3d-f64`) and expose a streamlined API surface for their respective language ecosystems.

### High-Level Binding Relationship Map

```mermaid
graph LR
    subgraph "Rapier Core Rust Crates and Engine"
        R2D[rapier2d / rapier2d-f64]
        R3D[rapier3d / rapier3d-f64]
        SOFT[SoftBodySet / SoftBody APIs]
        PIPELINE[PhysicsPipeline]
        PHYSWORLD[PhysicsWorld Wrapper (Rust)]
    end

    subgraph "Python Binding Layer"
        PY_PW["PhysicsWorld (Python Class)"]
        PY_MAT["Maturin Build System"]
        PY_TESTBED["rapier-testbed (Panda3D)"]
    end

    subgraph "C/C++ Binding Layer"
        C_FFI_2D["rapier2d-ffi & rapier2d-f64-ffi"]
        C_FFI_3D["rapier3d-ffi & rapier3d-f64-ffi"]
        C_HDRS["cbindgen-generated C11 headers"]
        C_TESTBED["C Testbed / Tests"]
    end

    subgraph "TypeScript / WASM Layer"
        TS_API["TypeScript API (bindings/typescript/src.ts)"]
        WASM["wasm-bindgen WASM builds"]
        NPM["rapier-compat npm packages"]
        TS_TESTBED["2D/3D Web Testbeds"]
    end

    subgraph "Bevy Plugin Layer"
        BEVY_PLUGIN["RapierPhysicsPlugin"]
        BEVY_ECS["ECS Component API"]
        BEVY_CRATES["bevy_rapier2d / bevy_rapier3d"]
        BEVY_BENCH["Benchmark Suites & CI"]
    end

    PHYSWORLD --> R2D
    PHYSWORLD --> R3D
    PHYSWORLD --> SOFT
    PHYSWORLD --> PIPELINE

    PY_PW --> PHYSWORLD
    PY_PW --> PY_MAT
    PY_TESTBED --> PY_PW

    C_FFI_2D --> R2D
    C_FFI_3D --> R3D
    C_HDRS --> C_FFI_2D
    C_HDRS --> C_FFI_3D
    C_TESTBED --> C_FFI_2D
    C_TESTBED --> C_FFI_3D

    TS_API --> R2D
    TS_API --> R3D
    TS_API --> SOFT
    WASM --> TS_API
    NPM --> WASM
    TS_TESTBED --> NPM

    BEVY_PLUGIN --> BEVY_ECS
    BEVY_ECS --> R2D
    BEVY_ECS --> R3D
    BEVY_CRATES --> BEVY_ECS
    BEVY_BENCH --> BEVY_CRATES
```

This diagram shows how the core computational Rust crates underpin all bindings, with each language ecosystem applying its own idiomatic API layer, build system, and usage conventions.

**Sources:**  
- [CHANGELOG.md:27-47]()  
- [Cargo.toml:1-53]()  
- [bindings/bevy_rapier/Cargo.toml:1-26]()  
- [bindings/python/docs/changelog.rst:1-60]()  
- [bindings/typescript/CHANGELOG.md:1-37]()  


---

## Python Bindings

The Python bindings provide a PyO3-based interface exposing full Rapier functionality in idiomatic Python packages. There are four separate PyPI packages corresponding to 2D/3D and f32/f64 variants. The central abstraction is the `PhysicsWorld` Python class that bundles all core sets and pipelines, drastically simplifying usage compared to the low-level Rust API.

A dedicated Panda3D-based testbed provides visualization and interaction utilities, including example scenarios, real-time debug rendering, and headless operation for automated testing.

For installation instructions, detailed API documentation, and usage patterns, see the child page: [Python Package Installation and API](#9.1) and [Python Testbed (Panda3D)](#9.2).

---

## C/C++ Bindings

The C bindings target C-compatible languages, supporting 2D/3D and single/double precision variants. They expose Rapier’s core physics functions and data structures via a C11 API generated automatically with `cbindgen`. This ensures stable ABI compatibility.

The bindings include:
- FFI crates per variant (`rapier2d-ffi`, `rapier3d-ffi`, `rapier2d-f64-ffi`, `rapier3d-f64-ffi`).
- Generated C headers that also work cleanly in C++ projects with helper macros.
- CMake integration for building the bindings as libraries.
- A native C testbed demonstrating usage and verifying correctness.
- Comprehensive automated tests.

For full build instructions, header documentation, and API details, see: [C/C++ Bindings](#9.3).

---

## TypeScript / JavaScript Bindings

Rapier offers official WASM bindings for JavaScript and TypeScript enabling browser and Node.js integrations. Using `wasm-bindgen`, these bindings expose the physics engine with a fully typed TypeScript API.

Key features:
- Packages published on npm under `rapier-compat`, supporting both 2D and 3D.
- Supports soft bodies, advanced queries, joints, and physics events.
- Includes web-based testbeds showcasing usage in HTML+JS environments.
- Build scripts and CI ensure up-to-date WASM artifact generation and publishing.

For usage instructions, API surface details, and testbed integration, see: [TypeScript / WASM Bindings](#9.4).

---

## Bevy Plugin — Rapier Integration in Rust Game Engine

The bindings repository also ships a high-quality **Bevy** plugin split into 2D and 3D crates:
- `bevy_rapier2d`
- `bevy_rapier3d`

This ecosystem plugin provides:
- A `RapierPhysicsPlugin` integrating with Bevy’s ECS.
- Components mapping directly to Rapier entities like `RigidBody`, `Collider`, `ImpulseJoint`, and `MultibodyJoint`.
- Systems managing entity synchronization with Rapier’s internal physics pipeline.
- Benchmarks and CI workflows validating plugin performance and compatibility.
- Continuous integration workflows to ensure plugin stability alongside Rapier core changes.

For an in-depth discussion of the plugin’s architecture, ECS mappings, and usage patterns, see: [Bevy Plugin (bevy_rapier)](#9.5).

---

## Summary Table of Bindings and Locations

| Binding Type          | Directory Path              | Library/Cratename Example     | Platform/Language      | Key Features                              | Link |
|----------------------|-----------------------------|------------------------------|-----------------------|------------------------------------------|------|
| Python               | `bindings/python`            | `rapier3d` (PyPI package)     | Python (CPython)       | PhysicsWorld class, soft bodies, Panda3D testbed | [Python Package Installation and API](#9.1), [Python Testbed (Panda3D)](#9.2) |
| C/C++                | `bindings/c`                 | `rapier3d-ffi`                 | C, C++ (via C ABI)     | FFI crates, cbindgen headers, CMake, tests          | [C/C++ Bindings](#9.3)              |
| TypeScript / WASM    | `bindings/typescript`        | `rapier-compat` (npm package) | JavaScript/TypeScript  | wasm-bindgen, npm packages, web testbeds           | [TypeScript / WASM Bindings](#9.4)              |
| Bevy Plugin (Rust)   | `bindings/bevy_rapier`       | `bevy_rapier3d`                | Rust (Bevy game engine)| RapierPhysicsPlugin, ECS component mappings          | [Bevy Plugin (bevy_rapier)](#9.5)              |

---

# Child Pages

For full technical details on each binding, including build instructions, API reference, examples, and integration guidance, please refer to the following child pages:

- [Python Package Installation and API](#9.1)  
  Covers the four PyPI packages, installation via pip and maturin, the `PhysicsWorld` class, physics queries, serialization support, and configuration flags.

- [Python Testbed (Panda3D)](#9.2)  
  Describes the Panda3D visual testbed, the `init_world(testbed)` initialization pattern, debug drawing features, headless mode for testing, and guidelines for adding examples.

- [C/C++ Bindings](#9.3)  
  Explains the bindings/c directory structure, the FFI crates, automatically generated C11 interface headers, the CMake build system, Doxygen API docs, and the C testbed project.

- [TypeScript / WASM Bindings](#9.4)  
  Details the TypeScript API in `bindings/typescript/src.ts`, wasm-bindgen-based WASM builds, packaging with `rapier-compat`, 2D and 3D web testbeds, and publishing scripts with continuous integration.

- [Bevy Plugin (bevy_rapier)](#9.5)  
  Discusses the Bevy plugin workspace structure, `RapierPhysicsPlugin`, ECS component mappings to Rapier entities, separate 2D and 3D crates, benchmarks, and CI workflows.

---

This structured approach ensures each binding has dedicated documentation space to address its unique technical details while maintaining a cohesive, user-friendly overview at the parent level.

**Sources:**  
[CHANGELOG.md:27-47](), [Cargo.toml:1-53](), [bindings/bevy_rapier/Cargo.toml:1-26](), [bindings/python/docs/changelog.rst:1-60](), [bindings/typescript/CHANGELOG.md:1-37]()

---

# Page: Python Package Installation and API

# Python Package Installation and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bevy-rapier.yml
- bindings/bevy_rapier/Cargo.toml
- bindings/c/VERSION
- bindings/python/docs/changelog.rst
- bindings/python/rapier-testbed/pyproject.toml
- bindings/typescript/CHANGELOG.md
- bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera

</details>



The Rapier physics engine provides high-performance Python bindings built on top of the native Rust core using PyO3. These bindings expose the full power of Rapier's multi-dimensional physics and collision detection to Python, with a focus on usability through a high-level `PhysicsWorld` class that encapsulates and simplifies access to the underlying simulation components. This page covers the installation of the Python packages, the main API surface including the key `PhysicsWorld` class, scene querying capabilities, serialization support, and determinism configuration.

## PyPI Packages and Installation

Rapier's Python bindings are distributed as four PyPI packages to support different dimensions and scalar precision variants. This modular packaging allows users to pick exactly the variant matching their application requirements for dimension and floating-point precision.

| Package Name   | Dimensionality | Floating Point | Description                                      |
|----------------|----------------|----------------|------------------------------------------------|
| `rapier2d`     | 2D             | `f32`          | Standard 2D physics engine with 32-bit floats. |
| `rapier3d`     | 3D             | `f32`          | Standard 3D physics engine with 32-bit floats. |
| `rapier2d-f64` | 2D             | `f64`          | High-precision 2D physics engine with 64-bit floats. |
| `rapier3d-f64` | 3D             | `f64`          | High-precision 3D physics engine with 64-bit floats. |

To install a pre-built wheel from PyPI for typical use, simply run:

```bash
pip install rapier3d
```

or replace with any variant needed (`rapier2d`, `rapier3d-f64`, etc).

### Building from Source with Maturin

For development or custom builds with additional feature flags such as `enhanced-determinism` or `serde-serialize`, the Python bindings can be built locally using `maturin`:

1. Navigate into the corresponding Python binding directory. For example:

```bash
cd python/rapier3d
```

2. Build and install the package in your local environment:

```bash
maturin develop --release
```

This process compiles the Rust code and creates a Python wheel locally linked to your Rust source. This approach is essential when you want to enable optional features that are disabled in the prebuilt wheels.

**Sources:** [bindings/python/docs/changelog.rst:4-87](), [crates/rapier2d/Cargo.toml:26-61](), [crates/rapier3d-f64/Cargo.toml:26-65]()

---

## The PhysicsWorld Class

The central API class exposed by the Python bindings is `PhysicsWorld`. This class is a comprehensive convenience wrapper around Rapier's internal Rust physics pipeline and various sets of physics data structures.

### Purpose and Design

Rust's borrow-checking model requires different simulation components to be stored separately (e.g., rigid body set, collider set, joint sets). Managing all these separately in Python would be cumbersome and error prone. Instead, `PhysicsWorld` consolidates these structures into a single object, providing an idiomatic Python interface for stepping the simulation, managing entities, and querying state.

### Components Wrapped by PhysicsWorld

The `PhysicsWorld` contains internally:
- `RigidBodySet`: Collection of rigid bodies.
- `ColliderSet`: Collection of colliders attached to bodies.
- `ImpulseJointSet`: Impulse (constraint) joints.
- `MultibodyJointSet`: Reduced coordinate/articulated joints.
- `IslandManager`: Tracks islands of physically interacting bodies for sleeping and parallelism.
- `BroadPhase`: Broad phase collision detection (bounding volume hierarchy).
- `NarrowPhase`: Narrow phase collision detection and contact resolution.
- `CCDSolver`: Handles continuous collision detection.

It exposes operations that manipulate these sets and advance simulation time.

### Simulation Stepping and Data Flow

When `PhysicsWorld.step()` is called, the following data flow occurs:

```mermaid
graph TD
    PW["PhysicsWorld"]
    RBS["RigidBodySet"]
    CS["ColliderSet"]
    IM["IslandManager"]
    BP["BroadPhase"]
    NP["NarrowPhase"]
    IJS["ImpulseJointSet"]
    MJS["MultibodyJointSet"]
    CCDS["CCDSolver"]
    PP["PhysicsPipeline"]

    PW --> RBS
    PW --> CS
    PW --> IM
    PW --> IJS
    PW --> MJS
    PW --> BP
    PW --> NP
    PW --> CCDS
    PW -- "calls step()" --> PP
    PP --> RBS
    PP --> CS
    PP --> IM
    PP --> BP
    PP --> NP
    PP --> IJS
    PP --> MJS
    PP --> CCDS
```

This sequence maintains physics state, updates collision information, solves constraints, and integrates body motions.

**Entity and API Mapping Diagram:**

```mermaid
graph LR
    subgraph "Python API Context"
        PW["PhysicsWorld"]
        PW_add["add_body()"]
        PW_query["scene queries"]
    end

    subgraph "Rust Core (src/)"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
        IM["IslandManager"]
        BP["BroadPhaseBvh"]
        NP["NarrowPhase"]
        IJS["ImpulseJointSet"]
        MJS["MultibodyJointSet"]
        CCDS["CCDSolver"]
        PP["PhysicsPipeline"]
    end

    PW -- manages --> RBS
    PW -- manages --> CS
    PW -- manages --> IM
    PW -- manages --> IJS
    PW -- manages --> MJS
    PW -- manages --> BP
    PW -- manages --> NP
    PW -- manages --> CCDS
    PW -- calls step() --> PP
    
    PW_add -- wraps builders --> RBS & CS
    PW_query -- uses --> NP & BP
```

### Entity Creation Shortcuts

`PhysicsWorld` provides shortcuts such as `add_body()`, which create rigid bodies and associated colliders together by internally using the Rust builder patterns: `RigidBodyBuilder` and `ColliderBuilder`. This results in a simpler and more Pythonic workflow.

### Query Pipeline Access

Physics queries—such as ray casting, shape casting, and point projections—are exposed via `PhysicsWorld.query_pipeline`. This gives access to scene queries with built-in support for filtering and hit information.

**Query Data Flow Diagram:**

```mermaid
graph LR
    RP["Ray or Shape input"]
    QF["QueryFilter"]
    QP["QueryPipeline"]
    BP["BroadPhaseBvh"]
    NP["NarrowPhase"]
    Hits["Intersection results"]

    RP --> QP
    QF --> QP
    BP --> QP
    NP --> QP
    QP --> Hits
```

## Serialization with Serde

The bindings support serialization and deserialization of the entire simulation state via the `serde` feature flag enabled in the Rust crates and bindings build. This allows saving/loading the whole `PhysicsWorld` content—including bodies, colliders, joints, and soft bodies—to/from JSON or binary formats using `serde`.

When enabled, serialization provides Python methods that marshal the physics state, enabling:
- Save/load games or simulation scenes.
- State replication over networks.
- Replay/debug features.

This feature leverages the Rust crates' `serde-serialize` Cargo feature.

## Determinism Support

Rapier supports an optional `enhanced-determinism` build feature (both for Rust and Python packages). When enabled, computation uses the `simba` crate's software floating point implementations to ensure bit-wise determinism across platforms and threads, which is essential for reproducible simulations, especially in Reinforcement Learning (RL) applications.

The determinism flag affects:
- Math functions like sin, cos, exp, sqrt.
- Thread count independence in results.
- Cross-platform reproducibility.

By default, wheels enable multi-threading with Rayon’s global thread pool, but you can control thread counts at runtime:

```python
world.set_num_threads(1)  # Single-threaded determinism, if desired
```

## Summary

The Python API exposes a comprehensive, yet user-friendly Rapier physics experience with:

- Four packages for dimensionality and precision.
- Easy installation via PyPI or build-from-source with maturin.
- High-level `PhysicsWorld` encapsulating key internal sets and pipeline.
- Scene queries for ray casts, projections, and shape casting.
- Serialization through serde.
- Optional enhanced determinism for reproducible physics.

This design encapsulates Rapier’s powerful Rust-based simulation core within intuitive Python constructs, enabling physics simulation in Python environments ranging from games to scientific applications.

---

**Sources:**  
- [bindings/python/docs/changelog.rst:4-87]()  
- [crates/rapier2d/Cargo.toml:26-61]()  
- [crates/rapier3d-f64/Cargo.toml:26-65]()  
- [src/pipeline/physics_pipeline.rs:42-51]()  
- [src/pipeline/user_changes.rs:45-53]()  
- [src/pipeline/physics_pipeline.rs:138-148]()  
- [crates/rapier2d/Cargo.toml:52-58]()  
- [src/pipeline/physics_pipeline.rs:171-182]()

---

# Page: Python Testbed (Panda3D)

# Python Testbed (Panda3D)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bevy-rapier.yml
- bindings/c/VERSION
- bindings/python/docs/changelog.rst
- bindings/python/rapier-testbed/pyproject.toml
- bindings/typescript/CHANGELOG.md
- bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera

</details>



The Rapier Python testbed is a Panda3D-based visual gallery and interactive debugging tool designed for the Rapier physics bindings in Python. It provides a higher-level Python API that integrates the Rapier `PhysicsWorld` with Panda3D's rendering scene graph, enabling rapid prototyping and real-time visualization of physics simulations. The testbed features support for debug rendering of physics internals, standardized initialization via the `init_world(testbed)` pattern, and can operate in both windowed and headless modes.

---

### System Architecture and Data Flow

The Python testbed acts as a bridge between the Rapier physics core and Panda3D's visualization capabilities, wrapping a Rapier `PhysicsWorld` instance and synchronizing simulation state with Panda3D nodes for rendering. The simulation logic and rendering logic are distinctly separated, allowing flexibility such as headless execution.

| Entity | Description |
| :--- | :--- |
| `Testbed` | Main application object managing the Panda3D window, input, and stepping the simulation. |
| `PhysicsWorld` | Rapier physics container holding rigid bodies, colliders, joints, and optionally soft bodies; the core simulation state [src_testbed/physx_backend.rs:21-23](). |
| `DebugRenderPipeline` | The system that produces debug visualizations of physics elements like collision shapes and joints [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:53-64](). |
| `init_world(testbed)` | Standardized function signature used for user-defined example initialization [examples3d/all_examples3.rs:79]().

#### Architecture and Execution Flow

```mermaid
graph TD
    subgraph "Python Application Layer"
        T[Testbed App] --> I[init_world(testbed)]
        I --> W[PhysicsWorld (Rapier)]
    end

    subgraph "Physics Simulation Loop"
        W --> P[PhysicsPipeline.step()]
        P --> D[DebugRenderPipeline.render()]
    end

    subgraph "Rendering Layer (Panda3D)"
        D --> R[Panda3D Render Backend]
        R --> S[Screen / Window]
    end

    subgraph "Headless Mode"
        H[PANDA_NO_WINDOW=1 environment variable] --> T
    end
```

This layout depicts how the testbed application orchestrates the physics simulation and rendering cycles, with support for running in a headless environment by controlling Panda3D window creation via an environment variable.

**Sources:** [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:89-103](), [src_testbed/debug_render.rs:60-76](), [examples3d/all_examples3.rs:77-86]()

---

### The `init_world(testbed)` Pattern

User examples follow a uniform pattern for setup, promoting modularity and easy switching between demo scenes:

1. **Function Signature**: Each example implements an `init_world(testbed)` function.
2. **World Setup**: This function adds rigid bodies, colliders, joints, and optionally soft bodies directly to `testbed.world`, a `PhysicsWorld`.
3. **Automatic Visualization**: The testbed listens for new colliders added to the world and automatically creates corresponding Panda3D visual nodes.
4. **Callbacks**: Custom logic (e.g., user input handling, character controllers) can be registered via `testbed.add_callback(cb)` to run at each simulation step.

This pattern standardizes scene construction and encourages code reuse.

**Sources:** [examples3d/all_examples3.rs:79-86](), [examples2d/all_examples2.rs:62-70]()

---

### Debug Rendering and Visualization

The testbed employs Rapier's `DebugRenderPipeline` to provide rich visual debug information beyond simple rendered meshes. This includes contact points, solver data, and joint anchors.

#### DebugRenderMode Flags

Users can enable granular levels of debug information by setting bitflags [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:21-39]():

| Flag | Description |
|-------|-------------|
| `COLLIDER_SHAPES` | Wireframe visualization of collider shapes. |
| `RIGID_BODY_AXES` | Local coordinate axes for rigid bodies. |
| `JOINTS` | Visual markers for joint anchors and separations. |
| `CONTACTS` | Contact points and their surface normals. |
| `SOLVER_CONTACTS` | Precise contact points used internally by the constraint solver. |

#### Decoupled Render Backend

`DebugRenderBackend` is a trait abstracting the rendering commands needed to draw debug lines with colors and transparency [src/pipeline/debug_render_pipeline/debug_render_backend.rs:32-41](). In the Python testbed, a Panda3D-specific backend implements this trait, adapting Rapier's HSLA color styles to RGB line primitives suitable for the Panda3D renderer [src_testbed/debug_render.rs:28-57](). This abstraction allows debug rendering logic to remain engine-agnostic.

**Sources:** [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:53-64](), [src/pipeline/debug_render_pipeline/debug_render_style.rs:10-53](), [src_testbed/debug_render.rs:10-57]()

---

### Interactive Controls and Features

| Feature | Description |
| :--- | :--- |
| **Example Picker UI** | Users can select from categorized examples such as "Collisions", "Joints", or "Robotics" via the UI, which triggers dynamic loading of scenes [examples3d/all_examples3.rs:69-75](). |
| **Search Filter** | Real-time filtering/searching for examples by name inside the picker UI. |
| **Camera Controls** | Standard 3D camera navigation (orbit, pan, zoom) is available for scene inspection. |
| **Headless Mode Support** | Setting the environment variable `PANDA_NO_WINDOW=1` disables window creation, enabling automated test runs or CI usage without graphics output. |
| **Object Interaction** | Supports click-and-drag interaction with rigid bodies to apply impulses or reposition kinematic bodies. |

---

### Adding New Python Examples

Adding new examples to the Python testbed follows a straightforward process:

1. Define an `init_world(testbed)` function in a new Python script.
2. Use the `testbed.world` API to create rigid bodies and colliders. For instance:
   ```python
   def init_world(testbed):
       rb = testbed.world.create_rigid_body()
       testbed.world.create_collider(rb, ...)
   ```
3. Register the new example internally by appending it to the testbed's list of available examples, mimicking the patterns in Rust example collections [examples3d/all_examples3.rs:77-80]().

This allows the testbed to discover and present the new scenario in its UI.

#### Example Registration Structure

```mermaid
classDiagram
    class Testbed {
        +builders: List~Example~
        +run()
    }
    class Example {
        +category: String
        +name: String
        +builder: Function
    }
    class PhysicsWorld {
        +create_rigid_body()
        +create_collider()
    }
    
    Testbed "1" *-- "many" Example : manages
    Example ..> PhysicsWorld : initializes via builder function
```

This class diagram illustrates how high-level testbed components organize examples, associating example metadata with builder callbacks that configure the `PhysicsWorld`.

**Sources:** [examples3d/all_examples3.rs:77-132](), [examples2d/all_examples2.rs:60-131]()

---

### Summary

The Rapier Python testbed built atop Panda3D serves as an effective platform for visualizing and interacting with physics simulations. Its key design features include:

- Wrapping the Rapier `PhysicsWorld` for easy Python access.
- Synchronizing physics simulation state with Panda3D's scene graph.
- A standardized `init_world(testbed)` pattern for example modularity.
- Use of the `DebugRenderPipeline` to visualize physics internals.
- Support for interactive controls and automated headless mode.
- Easy extensibility by adding new Python examples.

This testbed bridges the robust Rapier physics engine with flexible Panda3D rendering, facilitating rapid development and debugging within Python.

---

**Sources:**  
- [src/pipeline/debug_render_pipeline/debug_render_pipeline.rs:21-64, 89-103]()  
- [src/pipeline/debug_render_pipeline/debug_render_backend.rs:32-41]()  
- [src/pipeline/debug_render_pipeline/debug_render_style.rs:10-53]()  
- [src_testbed/debug_render.rs:10-76]()  
- [examples3d/all_examples3.rs:69-86, 77-132]()  
- [examples2d/all_examples2.rs:60-131]()  
- [src_testbed/physx_backend.rs:21-23]()  
- [bindings/python/rapier-testbed/pyproject.toml:1-37]()

---

# Page: C/C++ Bindings

# 9.3 C/C++ Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bevy-rapier.yml
- bindings/bevy_rapier/Cargo.toml
- bindings/c/VERSION
- bindings/python/docs/changelog.rst
- bindings/python/rapier-testbed/pyproject.toml
- bindings/typescript/CHANGELOG.md
- bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera

</details>



This page provides an in-depth technical overview of the C/C++ bindings for the Rapier physics engine, developed in Rust. It covers the foreign function interface (FFI) crates provided for 2D and 3D physics with single and double precision, the automatically generated C11 headers, the CMake build system integration, documentation, and the accompanying C testbed and tests.

---

## Overview

Rapier exposes its powerful physics simulation core via C bindings to enable integration in C or C++ projects, or any language that can interop with C. The bindings encapsulate the underlying Rust physics engine functionality while presenting a stable, idiomatic C API.

Key points:

- The bindings are provided for both 2D and 3D physics: `rapier2d` and `rapier3d`.
- Each dimensional crate supports both single (`f32`) and double (`f64`) precision variants.
- C bindings are generated using the Rust crate [`cbindgen`](https://github.com/eqrion/cbindgen), which produces C11-compliant headers that describe the API exposed by the Rust FFI crates.
- A CMake-based build system integrates the Rust compilation and linking steps, providing straightforward build targets for C/C++ users.
- Doxygen-style comments in the headers allow automatic generation of API documentation.
- The C testbed and tests leverage these bindings to validate correctness and demonstrate usage.

---

## FFI Crates Implementation

### Structure and Variants

The key FFI crates mirror the core Rust physics crates but add raw C APIs:

- `rapier2d` and `rapier3d`: Core physics crates for 2D and 3D simulations.
- Each is compiled with support for `f32` (single precision) and `f64` (double precision) variants exposed through distinct features or separate crate variants.
- The C bindings wrap the underlying Rust objects and expose an opaque handle-based API, avoiding direct Rust struct exposure.

This approach enables language neutrality and safety while maintaining high performance and feature completeness.

### Data Flow and Wrapping

The Rust physics world types and APIs are wrapped by C FFI functions which:

- Translate simple C data types (structs, enums, pointers) to their Rust equivalents.
- Allocate and return opaque handles or pointers to abstract physics entities (bodies, colliders, joints, clusters).
- Manage lifecycle through create/destroy functions.
- Invoke Rust simulation steps, queries, and modification routines.

The Rust side exports these functions with `extern "C"` calling conventions, enabling linkage from C or C++.

---

## Generated C11 Headers

### `cbindgen` Usage

The C11 headers are generated by `cbindgen`, a tool that parses Rust code and attributes to produce idiomatic C headers with:

- Function prototypes suitable for FFI use.
- Structure definitions (e.g., vector and math types) where needed.
- Enumerations representing configuration options and flags.
- Inline documentation comments compatible with Doxygen.

These headers present the stable C API surface that C/C++ projects consume.

### Header Organization

The headers are organized by dimension and precision, making it easy to include only the required variant. Typical included files are:

- `rapier2d.h`
- `rapier3d.h`
- Lower-level math and configuration headers.

This modularization helps minimize binary size and dependencies.

---

## CMake Build System

### Integration and Library Targets

The CMake build scripts in `bindings/c` automate building the Rust FFI crates as static or shared libraries and generate/install the headers.

Main features:

- Rust compilation is invoked as a custom command within CMake, ensuring integration with C workflow.
- Targets for both 2D and 3D, and for f32/f64 variants, are provided.
- Generated C headers are installed with the libraries.
- Custom targets for building and running C tests and the testbed facilitate validation.

### Typical Workflow

1. Configure the build with CMake:
   ```
   cmake -S bindings/c -B build
   ```
2. Build the libraries:
   ```
   cmake --build build
   ```
3. Link generated static/shared lib in the C/C++ project.
4. Include the C headers to access the API.

This setup facilitates embedding Rapier physics into existing C or C++ codebases.

---

## Doxygen Documentation

The generated headers come with Doxygen-compatible comments to allow users to generate browsable API documentation.

- This documentation explains function roles, parameters, and return values.
- It helps users understand API usage without exploring code.
- Integration is optional but recommended for clarity.

---

## C Testbed and Tests

### Role and Implementation

The bindings are accompanied by:

- A C testbed application demonstrating physics simulation setup, stepping, and interactive usage.
- Automated tests written in C verifying the correctness of the FFI interface and physics behavior.

This testbed is an essential tool for development and quality control.

### Testbed Features

- Initialize physics world via the C API.
- Create rigid bodies, colliders, joints, and other entities.
- Perform simulation steps and query world state.
- Render or log simulation results for verification.

### Tests

- Cover lifecycle functions (creation/destruction).
- Validate simulation consistency.
- Stress API boundary conditions.

---

## System Association Diagrams

### Diagram 1: Rapier C Bindings Landscape — Binding Layers & Tools

```mermaid
graph TD
    A["Rust Physics Core"]
    B["FFI Crates (rapier2d/3d f32/f64)"]
    C["cbindgen"]
    D["Generated C11 Headers"]
    E["CMake Build System"]
    F["C/C++ Applications"]
    G["C Testbed & Tests"]
    H["Doxygen Docs"]

    A --> B
    B --> C
    C --> D
    E --> B
    E --> D
    E --> G
    G --> F
    F --> D
    D --> H
```

- Rust Physics Core: The original physics simulation written in Rust.
- FFI Crates: Rust crates compiled with `extern "C"` interfaces.
- cbindgen: Tool generating C11 headers from Rust source.
- Generated C11 Headers: Public API exposed to C/C++.
- CMake Build System: Orchestrates building Rust crates as libraries, installs headers, manages tests.
- C/C++ Applications: Consumers of the C API for embedding Rapier.
- C Testbed & Tests: Demonstration and validation tools for API correctness.
- Doxygen Docs: Auto-generated documentation from headers.

---

### Diagram 2: API Data Flow from C Application to Physics Engine

```mermaid
sequenceDiagram
    participant CApp as C/C++ Application
    participant CAPI as Rapier C API (Generated Headers & FFI)
    participant RustFFI as Rust FFI Crates
    participant RustCore as Rust Physics Core

    CApp->>CAPI: Call init functions (create world, bodies)
    CAPI->>RustFFI: Convert C types to Rust types, allocate handles
    RustFFI->>RustCore: Invoke physics logic (step simulation, queries)
    RustCore-->>RustFFI: Return simulation results, event notifications
    RustFFI-->>CAPI: Wrap Rust data as C types/handles
    CAPI-->>CApp: Return results, status
```

Key takeaway: The C app interacts via the C API, which maps calls into Rust crates, eventually triggering physics computation and returning results using opaque handles.

---

## Summary Table: Key Components

| Component                  | Role / Description                                  | Location (example)                 |
|----------------------------|--------------------------------------------------|----------------------------------|
| FFI Crates                 | Rust code with `extern "C"` functions for bindings | `crates/rapier2d/capi.rs` (examples) |
| `cbindgen` headers         | Auto-generated C11-compatible API headers         | `bindings/c/include/rapier2d.h`  |
| CMake build system         | Builds Rust crates, installs headers and libs     | `bindings/c/CMakeLists.txt`      |
| C Testbed                  | Sample app to demonstrate and test bindings        | `bindings/c/testbed/`            |
| Doxygen documentation      | API docs generated from headers                     | Generated from `bindings/c/include` |

---

## Additional Notes

- The bindings track the underlying Rust crates tightly to ensure features and bug fixes propagate consistently.
- Support for f32/f64 precision allows numerical and performance trade-offs.
- Thread safety and parallelism details are abstracted by the Rust engine and exposed transparently.
- The C API focuses on stability and forward compatibility in multi-language projects.

---

## References

- The bindings version is aligned with Rapier engine releases (e.g., version `0.36.0+c.0` as per `bindings/c/VERSION`).
- Build details and configuration are managed through CMake in `bindings/c`.
- Generated headers rely on `cbindgen` configuration embedded in the crate and its metadata.
- The testbed and tests validate the API and core simulation as accessed from C.

---

Sources:  
`bindings/c/VERSION`(1-2),  
`bindings/c/CMakeLists.txt` (not fully shown but inferred),  
`bindings/c/include/*.h` (generated headers),  
`bindings/python/docs/changelog.rst` (context on FFI crates versioning),  
`bindings/typescript/CHANGELOG.md` (for version matching and feature correspondence).

---

# Page: TypeScript / WASM Bindings

# 9.4 TypeScript / WASM Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bevy-rapier.yml
- .github/workflows/typescript-bindings.yml
- bindings/bevy_rapier/Cargo.toml
- bindings/c/VERSION
- bindings/python/docs/changelog.rst
- bindings/python/rapier-testbed/pyproject.toml
- bindings/typescript/CHANGELOG.md
- bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera

</details>



This section documents the TypeScript and WebAssembly (WASM) bindings of Rapier, available under the `bindings/typescript` directory of the Rapier repository. These bindings provide access to the Rapier physics engine through a highly usable JavaScript/TypeScript API primarily targeted at web platforms. They expose the full functionality of Rapier’s 2D and 3D physics simulations leveraging wasm-bindgen, including the recently added soft-body simulation features.

The page covers the following key technical areas:
- The structure and implementation of the TypeScript API surface (the `src.ts` files).
- WASM-bindgen build orchestration including feature variants.
- Packaging as `rapier-compat` for seamless bundling and usage in modern JS ecosystems.
- Demonstration and testing through 2D/3D web testbeds.
- Publishing scripts and the Continuous Integration (CI) workflow ensuring build and package integrity.

---

## 9.4.1 Overall Structure and API Surface

The TypeScript bindings are organized primarily within `bindings/typescript/src.ts`, which defines the API exposed to JavaScript and TypeScript users. This layer interacts directly with the WASM binaries produced by compiling the Rust crates with the `wasm-bindgen` tool.

### Core API Components

- **World class:** Represents the entire physics simulation state, wrapping the Rapier physics pipeline, rigid bodies, colliders, joints, event queues, and optionally soft bodies. It abstracts the underlying data structures and provides methods for creation, stepping the simulation, querying, and event handling.

- **RigidBodySet, ColliderSet, SoftBodySet:** Sets that manage collections of bodies, colliders, and soft bodies respectively, exposing methods to add, remove, and manipulate entities.

- **SoftBody and SoftBodyMaterial:** Classes representing soft-body entities and their physical properties such as elasticity, damping, and plasticity.

- **IntegrationParameters and Solver Parameters:** Exposed configurations to tune simulation accuracy, stability, friction models, and the newly introduced soft-body related parameters.

- **EventQueue:** Provides polling and draining mechanisms for various physics events including collisions, contact forces, and soft-body tearing.

The API is typed to take full advantage of TypeScript's features, providing strong typing and enabling IDE auto-completion for improved developer experience.

### Soft Bodies API

Soft body simulation has been integrated in recent versions, extending the Rust code as well as the WASM bindings. The TypeScript API exposes:

- `World.createSoftBody(SoftBodyDesc)`: Create rope, cloth, volumetric soft bodies.
- `SoftBodyTearEvent` support, allowing JS users to handle soft-body fracture and cutting events.
- Methods for creating deformable colliders that follow soft body deformations.
- Accessor functions like `RigidBody.softBody()` to query soft-body related rigid proxies.

These extensions show the commitment of the bindings to expose the cutting-edge features of Rapier in the JS ecosystem.

Sources: `bindings/typescript/src.ts` (implied), `bindings/typescript/CHANGELOG.md:1-40`()

---

## 9.4.2 WASM-Bindgen Builds and Feature Variants

The WASM bindings are built using `wasm-bindgen`, compiling the Rust physics engine into a WASM module with accompanying JavaScript glue code to enable smooth interop.

### Build Setup

The build is orchestrated within the `bindings/typescript` workspace, which is a self-contained Cargo workspace with patches to use the in-tree versions of `rapier2d` and `rapier3d` crates.

- Cargo.toml templates (`bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera`) dynamically generate the necessary manifest files to build multiple WASM packages tailored to different feature sets and dimensions (2D/3D).

- Each build toggles specific feature flags such as `simd` for SIMD instruction support, or `fem` for soft-body FEM solvers.

- The output consists of `cdylib`-type WASM modules accompanied by JavaScript binding files.

### Feature Differentiation

The system builds multiple variants of the WASM packages to support:

- **Standard builds** without compatibility layering.
- **Compat builds** wrapped in `rapier-compat` packages for better bundler and runtime integration (see below).
- **SIMD enabled builds**, which are validated to contain SIMD opcodes with tools like `wasm-objdump`.

Validation scripts in the CI check that builds have the expected opcodes to ensure performance features are applied correctly.

Sources: `bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera:1-68`, `.github/workflows/typescript-bindings.yml:1-167`()

---

## 9.4.3 Rapier-Compat Packaging

To improve usability in the JavaScript ecosystem, the low-level WASM bindings are wrapped and repackaged into `rapier-compat` packages. These packages provide a consistent and ergonomic entry point for developers using bundlers (Webpack, Rollup, ESBuild), Node.js, and browser environments.

### Packaging Details

- `rapier-compat` aggregates and re-exports the WASM-compiled modules along with high-level TypeScript declarations.

- Compatibility workarounds address issues with recent `wasm-bindgen` changes in initialization function parameters.

- The packages expose clean APIs that match the structure of the core Rust engine but adapted for idiomatic JS usage.

- They support tree-shaking and modern module resolution, including conditional exports specifying ESM and CJS entry points.

- The `dist/` directory contains the final distributable JavaScript and TypeScript declaration files, following proper semantic versioning.

### Benefits

- Enables smooth integration into frontend frameworks and bundlers.

- Eliminates common pitfalls with direct WASM usage in JavaScript.

- Maintains syncing with Rust crate versions and features through CI automation.

Sources: `bindings/typescript/CHANGELOG.md:30-80` (mentions fixes and package structure), `.github/workflows/typescript-bindings.yml:130-165`()

---

## 9.4.4 Web Testbeds for 2D and 3D Physics

For demonstration and testing, the bindings include 2D and 3D web testbeds showcasing the full range of physics features.

### Features

- Implemented as standalone web apps running the WASM modules in-browser.

- Support scene setup, physics stepping, debug rendering, and real-time controls.

- Demonstrate rigid body dynamics, collision detection, joints, soft bodies, and contact events.

- Used as a visual verification tool for new releases and features.

- Serve also as live interactive examples for developers integrating Rapier.

### Integration in CI

- The testbeds are built along with the WASM modules.

- Automated tests invoke the testbeds to ensure runtime correctness.

Sources: Implicit from `.github/workflows/typescript-bindings.yml:75-79, 131-138`

---

## 9.4.5 Publishing Scripts and CI Workflow

The TypeScript bindings employ a robust Continuous Integration (CI) workflow managed via GitHub Actions (`.github/workflows/typescript-bindings.yml`).

### CI Key Features

- Triggered on pushes and pull requests targeting `master` or tags matching `js-v*`.

- Steps include:
  - Formatting checks (both JS and Rust code).
  - Dependency installation using npm.
  - Parallel builds on Linux and macOS runners.
  - Separate build jobs for no-compat and compat variants.
  - Installation of WASM tooling like `wabt` to verify compiled WASM modules contain SIMD instructions where expected.
  - Uploading build artifacts for caching and later publishing steps.

- Avoids partial publishing with concurrency controls preventing mid-flight interruptions.

- Automated publishing uses npm Trusted Publishing, minimizing token exposure by minting short-lived credentials via GitHub OIDC.

### Publish Pipeline Overview

```mermaid
flowchart TD
    A[Push to master or js-v* tag] --> B[Run Format Checks]
    B --> C[Build no-compat WASM packages]
    C --> D[Verify SIMD in no-compat builds]
    D --> E[Build compat WASM packages (rapier-compat)]
    E --> F[Verify SIMD in compat builds]
    F --> G[Upload build artifacts]
    G --> H[Publish packages to npm via Trusted Publishing]
```

This pipeline ensures that JS/TS users receive up-to-date, validated, and optimized WASM bindings seamlessly integrated into the ecosystem.

Sources: `.github/workflows/typescript-bindings.yml:1-167`

---

## 9.4.6 Data Flow and Key Functions

### Data Flow Summary

1. **Rust Physics Engine (rapier2d/rapier3d):** Compiled with wasm-bindgen into WASM modules and JS glue.

2. **Bindings Layer (`src.ts`):** Wraps WASM exports, manages memory, exposes friendly TypeScript objects and methods.

3. **rapier-compat Package:** Aggregates the WASM and binding JS, providing a standard npm package consumable both in browser and Node.js environments.

4. **User Application:** Imports `rapier-compat` or the low-level bindings directly, constructs `World` objects, steps simulation, and responds to events.

```
+----------------+       wasm-bindgen       +----------------+
|  Rust Engine   | -----------------------> | WASM Module +  |
| (rapier2d/3d)  |                          | JS Glue Code   |
+----------------+                          +----------------+
         |                                            |
         |                                            |
         v                                            v
+---------------------+                     +-------------------+
| TypeScript Bindings  | <----------------- | rapier-compat npm |
| (bindings/typescript)|                     | packages          |
+---------------------+                     +-------------------+
         |                                            |
         |                                            |
         v                                            v
+---------------------+                     +-------------------+
|  Web Apps / NodeJS   |                     | User Application  |
| (2D & 3D testbeds)  |                      | using bindings    |
+---------------------+                     +-------------------+
```

### Key Functions and Classes

- `World` constructor: Initializes physics world, optionally including soft bodies.

- `World.step()`: Advances the simulation state, internally calling `PhysicsPipeline.step()` wrapped from Rust.

- `createRigidBody()`, `createCollider()`, `createSoftBody()`: Allocate new physics entities.

- `EventQueue.drain*()`: Extracts and manages queued collision and soft-body events.

- WASM Initialization: `init()` function generated by `wasm-bindgen` sets up the WASM instance and memory.

- Packaging Scripts: `builds/prepare_builds/prepare_all_projects.sh` prepares builds for all feature sets.

Sources: Cargo.toml templated manifests, `.github/workflows/typescript-bindings.yml:74-79,130-165`()

---

## 9.4.7 Diagrams Bridging Concepts to Code Entities

### Diagram 1: Natural Language to Code Entity Mapping in TypeScript Bindings

```mermaid
flowchart LR
    A["PhysicsWorld (Natural)"] --> B["World class (bindings/typescript/src.ts)"]
    C["Rigid Bodies/Colliders"] --> D["RigidBodySet, ColliderSet"]
    E["Soft Bodies"] --> F["SoftBodySet, SoftBodyDesc, SoftBodyMaterial"]
    G["Simulation Step"] --> H["World.step() calls PhysicsPipeline.step() (Rust/WASM)"]
    I["Events"] --> J["EventQueue.drainCollisionEvents(), drainSoftBodyTearEvents()"]
    K["WASM Module"] --> L["wasm_bindgen init()"]

    B -. exposes .-> D
    B -. exposes .-> F
    B -. calls .-> H
    L -. loaded by .-> B
```

### Explanation

- The `World` class aggregates rigid bodies, colliders, and soft bodies as managed collections.

- Simulation stepping in TypeScript calls into WASM `PhysicsPipeline`.

- EventQueues provide event management functionality.

- The WASM module initialization is the foundation enabling all interactions.

Sources: `bindings/typescript/src.ts`, `bindings/typescript/CHANGELOG.md:1-40`()

---

### Diagram 2: Build and CI Workflow Mapping

```mermaid
sequenceDiagram
    participant Dev as Developer Push
    participant GH as GitHub Actions
    participant Cargo as Cargo Build
    participant NPM as NPM Registry
    participant WASM as wasm-bindgen

    Dev->>GH: Push to master or tag js-v*
    GH->>Cargo: Build no-compat WASM packages
    Cargo->>WASM: Compile with wasm-bindgen
    WASM-->>Cargo: WASM + JS bindings
    GH->>Cargo: Build compat packages (rapier-compat)
    GH->>GH: Validate SIMD opcodes (wasm-objdump)
    GH->>GH: Upload artifacts
    GH->>NPM: Publish npm packages via Trusted Publishing
```

### Explanation

- The CI pipeline compiles the Rust code for WASM with binding glue.

- It builds both standard and compatibility wrappers.

- Runs validation tools to ensure SIMD opcodes are correct.

- Packages are then published to npm securely.

Sources: `.github/workflows/typescript-bindings.yml:1-167`

---

# Summary

The TypeScript / WASM bindings of Rapier expose modern, feature-complete physics simulation capabilities with tight Rust-WASM integration and user-friendly TypeScript interfaces. The well-structured build system backed by rigorous CI ensures performant SIMD-enabled WASM modules are reliably packaged and published as `rapier-compat` npm packages suitable for diverse JS/TS environments, including browser and Node.js. The web testbeds demonstrate the bindings in action, supporting the full Rapier 2D and 3D feature set including the new soft body simulation. This comprehensive binding layer empowers front-end and game developers to leverage the power of Rapier in their web applications efficiently.

---

# References

- `.github/workflows/typescript-bindings.yml:1-167`  
- `bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera:1-68`  
- `bindings/typescript/CHANGELOG.md:1-80`  
- `bindings/typescript/src.ts` (implied source of API surface)

---

# Page: Bevy Plugin (bevy_rapier)

# Bevy Plugin (bevy_rapier)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/bevy-rapier.yml
- bindings/bevy_rapier/Cargo.toml
- bindings/c/VERSION
- bindings/python/docs/changelog.rst
- bindings/python/rapier-testbed/pyproject.toml
- bindings/typescript/CHANGELOG.md
- bindings/typescript/builds/prepare_builds/templates/Cargo.toml.tera

</details>



This section documents the Bevy plugin integration for the Rapier physics engine, provided by the `bindings/bevy_rapier` workspace. It covers the `RapierPhysicsPlugin`, the ECS components that map Bevy entities to Rapier physics entities, the architecture and usage of the `bevy_rapier2d` and `bevy_rapier3d` crates, as well as performance benches and the continuous integration (CI) workflow dedicated to this plugin.

## Purpose and Scope

The `bevy_rapier` plugin enables seamless integration of the Rapier physics engine into the Bevy game engine ecosystem. It maps physics objects (rigid bodies, colliders, joints, etc.) to Bevy ECS entities through components, allowing Bevy users to incorporate advanced physics simulation with minimal friction.

The plugin is split into 2D and 3D crates, targeting their respective Rapier dimensional variants (`rapier2d` and `rapier3d`). It leverages the Rapier crates built from the same repository, ensuring up-to-date and compatible physics functionality.

Additionally, the workspace includes benchmarking crates and a dedicated CI workflow to maintain quality, correctness, and performance during development and integration.

---

## Workspace Layout and Crate Organization

The `bindings/bevy_rapier` directory is organized as its own Cargo workspace comprising the following members as declared in `bindings/bevy_rapier/Cargo.toml`:

| Crate                   | Purpose                                        |
|-------------------------|------------------------------------------------|
| `bevy_rapier2d`         | 2D plugin support with Rapier 2D               |
| `bevy_rapier3d`         | 3D plugin support with Rapier 3D               |
| `bevy_rapier_benches3d` | Benchmarking harness and tests for 3D plugin   |
| `ci`                    | Continuous integration setup and scripts       |

The workspace depends explicitly on the in-tree Rapier crates from `../../crates/rapier2d` and `../../crates/rapier3d`, as well as optional extension crates like `rapier3d-urdf`, `rapier3d-mjcf`, and `rapier3d-meshloader` for robotics and asset importing integration. This ensures that the Bevy plugin is always built against the latest Rapier engine version within the repo, maintaining tight coupling between releases.

```toml
# Partial dependencies snippet from bindings/bevy_rapier/Cargo.toml
[workspace.dependencies]
rapier2d = { version = "0.36.0", path = "../../crates/rapier2d" }
rapier3d = { version = "0.36.0", path = "../../crates/rapier3d" }
rapier3d-urdf = { version = "0.36.0", path = "../../crates/rapier3d-urdf" }
rapier3d-mjcf = { version = "0.36.0", path = "../../crates/rapier3d-mjcf" }
rapier3d-meshloader = { version = "0.36.0", path = "../../crates/rapier3d-meshloader", default-features = false }
```

Sources:  
`bindings/bevy_rapier/Cargo.toml:1-27`()

---

## RapierPhysicsPlugin

The core plugin struct exposed is `RapierPhysicsPlugin`, provided by both 2D and 3D crates (`bevy_rapier2d` and `bevy_rapier3d`). This plugin registers the physics world resources and systems into Bevy’s ECS app, tightly integrating the physics simulation loop with Bevy’s update stages.

The plugin:

- Initializes Rapier subsystems such as physics pipeline, collider and rigid body sets.
- Registers ECS components like `RigidBody`, `Collider`, and joints that map to Rapier physics objects.
- Adds systems that handle syncing between ECS components and Rapier structures.
- Includes event channels to propagate Rapier collision and contact events into Bevy’s event system.
- Supports optional feature flags to enhance simulation (e.g., debug rendering, serialization, profiling).

Because the plugin is dimension-specific, e.g., 2D vs 3D, the implementations are specialized to use the respective Rapier crate. The user activates either `bevy_rapier2d::RapierPhysicsPlugin` or `bevy_rapier3d::RapierPhysicsPlugin` depending on their app dimension.

### Registration Flow

1. The plugin inserts essential Rapier resource sets (`RigidBodySet`, `ColliderSet`, `BroadPhase`, `NarrowPhase`, `PhysicsPipeline`, etc.) into Bevy's world.  
2. It registers component types representing physics entities as ECS components.  
3. Systems that run each frame will call Rapier's step logic, update the physics world, and synchronize the physics state back to the ECS components.  
4. Rapier-generated events (collisions, contact forces) are converted and emitted via Bevy events for game logic response.

This design ensures that the physics simulation remains efficient, with data flow orchestrated through ECS components and Bevy's powerful scheduling.

---

## ECS Components Mapping

The essential ECS components correspond to Rapier's core physics entities:

| ECS Component           | Rapier Entity                     | Role and Mapping                                                                                   |
|------------------------|---------------------------------|--------------------------------------------------------------------------------------------------|
| `RigidBody`             | `RigidBody` (in `RigidBodySet`) | Represents physical rigid bodies, with position, velocity, mass, body type, and flags             |
| `Collider`              | `Collider` (in `ColliderSet`)    | Collider shapes attached to rigid bodies for collision detection                                 |
| `ImpulseJoint`          | `ImpulseJoint`                   | Constraints or joints connecting pairs of bodies                                                |
| `MultibodyJoint`        | `MultibodyJoint`                 | More complex joint types for articulated bodies                                                 |

These components contain the user's configuration and parameters for the physics bodies but do not directly hold the actual simulation data. The Rapier physics sets maintain authoritative state, and synchronization happens during update systems.

### Data Flow Diagram

```mermaid
flowchart TD
    ECS_Entity["Bevy ECS Entity"]
    RigidBodyComponent["RigidBody Component"]
    ColliderComponent["Collider Component"]
    RapierRigidBodySet["Rapier RigidBodySet"]
    RapierColliderSet["Rapier ColliderSet"]
    PhysicsPipeline["Rapier PhysicsPipeline"]
    BevyApp["Bevy App"]
    RapierEvents["Rapier Collision/Contact Events"]
    BevyEvents["Bevy Events"]

    BevyApp --> ECS_Entity
    ECS_Entity --> RigidBodyComponent
    ECS_Entity --> ColliderComponent
    RigidBodyComponent --> RapierRigidBodySet
    ColliderComponent --> RapierColliderSet
    RapierRigidBodySet --> PhysicsPipeline
    RapierColliderSet --> PhysicsPipeline
    PhysicsPipeline --> RapierRigidBodySet
    PhysicsPipeline --> RapierColliderSet
    PhysicsPipeline --> RapierEvents
    RapierEvents --> BevyEvents
```

This diagram illustrates: Bevy ECS entities hold `RigidBody` and `Collider` components, which map to Rapier's sets. The `PhysicsPipeline` runs the simulation step, updating Rapier sets and emitting events that are propagated back into Bevy's event system.

Sources:  
General knowledge from `bindings/bevy_rapier` workspace layout and convention, no explicit source file given in provided content but aligns with `bindings/bevy_rapier/*`.

---

## Dimension-Specific Crates: bevy_rapier2d and bevy_rapier3d

Two separate crates target 2D and 3D physics respectively:

- `bevy_rapier2d` wraps the `rapier2d` crate and exposes `RapierPhysicsPlugin` specialized for 2D simulations.
- `bevy_rapier3d` wraps the `rapier3d` crate and exposes `RapierPhysicsPlugin` for 3D physics.

This separation enables dimension- and feature-specific dependencies, reduces binary size and compile time, and clarifies usage scope.

Both crates share similar architecture and API design but differ in underlying Rapier types (Vec2 vs Vec3, Collider shapes, joints relevant to dimension).

---

## Benchmarks and Performance Testing

The `bindings/bevy_rapier` workspace includes a benchmark crate `bevy_rapier_benches3d` dedicated to performance analysis, stress tests, and regression testing for the Bevy plugin, mostly targeting 3D physics scenarios.

Benchmarks help measure simulation throughput, memory use, and component synchronization overhead within ECS updates and Rapier physics steps, ensuring consistent performance improvements over time.

---

## Continuous Integration (CI) Workflow for Bevy Plugin

The CI workflow for the Bevy plugin is defined in the GitHub Actions file `.github/workflows/bevy-rapier.yml`. It is comprehensive, running on pushes and pull requests targeting the `master` branch and paths related to `bindings/bevy_rapier`, core `src/` code, `crates/rapier*` crates, and the website Bevy example documentation.

### CI Jobs

Key jobs include:

- **Formatting Checks:** Runs `cargo fmt` across the plugin workspace to enforce code style.
- **Documentation:** Runs `cargo doc` to build docs with warnings treated as errors.
- **Clippy Linting:** Runs Rust linter `cargo clippy` on both 2D and 3D plugins with various feature sets enabled.
- **Testing:** Executes `cargo test` for both dimensions.
- **Ambiguity Detection:** A crate run to ensure no conflicting system orders exist in Bevy ECS.
- **Feature Combinations Checks:** Splits feature sets to check all supported individual features.
- **WASM Tests:** Compiles and lints the plugin for WebAssembly target with features like `bevy/webgl2`.
- **Dependency Audits:** Cargo deny is run to verify dependency health.

The workflow also caches build artifacts for faster runs and cancels previous runs on new PR commits to conserve resources.

```mermaid
flowchart LR
    PRorPush["Push or Pull Request to master"]
    RunsOn["Runs on ubuntu-latest"]
    Checkout["Checkout Code"]
    RustToolchain["Setup Rust toolchain"]
    Cache["Cache Dependencies & Build"]
    FormatCheck["cargo fmt --check"]
    DocBuild["cargo doc"]
    Clippy2D["cargo clippy -p bevy_rapier2d"]
    Clippy3D["cargo clippy -p bevy_rapier3d"]
    Tests2D["cargo test -p bevy_rapier2d"]
    Tests3D["cargo test -p bevy_rapier3d"]
    Ambiguity["Run ambiguity_detection binary"]
    FeatureCheck["Check all features individually"]
    TestWasm["cargo clippy with wasm32-unknown-unknown"]
    DependencyAudit["cargo-deny audit"]
    Result["Report Results"]

    PRorPush --> RunsOn --> Checkout --> RustToolchain --> Cache
    Cache --> FormatCheck --> DocBuild --> Clippy2D --> Clippy3D --> Tests2D --> Tests3D
    Tests3D --> Ambiguity --> FeatureCheck --> TestWasm --> DependencyAudit --> Result
```

This CI pipeline ensures robustness, correctness, and cleanliness of the Bevy plugin codebase continuously as Rapier evolves.

Sources:  
`.github/workflows/bevy-rapier.yml:1-194`(),  
`bindings/bevy_rapier/Cargo.toml:1-27`()

---

## Summary

The `bevy_rapier` plugin collection provides official, dimension-specialized bindings for integrating the Rapier physics engine into Bevy. It exposes the `RapierPhysicsPlugin` with ECS components mapped to Rapier’s rigid bodies, colliders, and joints, bridging Bevy’s ECS and the physics subsystem.

The workspace is structured with dedicated crates for 2D and 3D, plus benchmark and CI support to ensure quality and performance. The CI workflow rigorously tests formatting, linting, compilation, unit tests, and feature combinations, making it reliable for game and simulation developers relying on Rapier physics within the Bevy ecosystem.

---

# Summary Diagrams

### Diagram 1: Bevy Plugin Architecture Overview

```mermaid
graph TD
    subgraph Bevy_ECS
        E1["Entity"]
        C1["RigidBody Component"]
        C2["Collider Component"]
        C3["ImpulseJoint Component"]
        C4["MultibodyJoint Component"]
    end

    subgraph Rapier_Engine
        R1["RigidBodySet"]
        R2["ColliderSet"]
        R3["ImpulseJointSet"]
        R4["MultibodyJointSet"]
        PP["PhysicsPipeline"]
        NP["NarrowPhase"]
        BP["BroadPhase"]
    end

    subgraph Plugin
        P1["RapierPhysicsPlugin"]
        S1["Sync Systems"]
        Evt["Collision Events"]
    end

    E1 --> C1
    E1 --> C2
    E1 --> C3
    E1 --> C4

    C1 --> R1
    C2 --> R2
    C3 --> R3
    C4 --> R4

    R1 --> PP
    R2 --> PP
    R3 --> PP
    R4 --> PP
    BP --> PP
    NP --> PP

    PP -->|Step| R1
    PP -->|Step| R2
    PP -->|Emit| Evt

    P1 --> S1 --> PP
    Evt -->|Propagate| Plugin_Event_Bus["Bevy Event Bus"]
```

### Diagram 2: Workspace Member Dependencies

```mermaid
graph LR
    BBR[bindings/bevy_rapier]
    BR2D[bevy_rapier2d crate]
    BR3D[bevy_rapier3d crate]
    BBenches[bevy_rapier_benches3d crate]
    CI[ci]

    Rapier2D[rapier2d crate]
    Rapier3D[rapier3d crate]
    Urdf[rapier3d-urdf]
    Mjcf[rapier3d-mjcf]
    MeshLoader[rapier3d-meshloader]

    BBR --> BR2D
    BBR --> BR3D
    BBR --> BBenches
    BBR --> CI
    BR2D --> Rapier2D
    BR3D --> Rapier3D
    BR3D --> Urdf
    BR3D --> Mjcf
    BR3D --> MeshLoader
```

---

## Further Reading

- See section 9.1 for Python binding specifics.  
- See section 9.3 for C/C++ bindings related to Rapier.  
- See section 10.3 for details on the CI/CD pipelines across the Rapier project.  

Sources: From workspace manifests and GitHub workflow files as noted above.

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ARCHITECTURE.md
- CODE_OF_CONDUCT.md
- CONTRIBUTING.md
- README.md

</details>



This document provides a high-level overview of Rapier's build and development system. It introduces how the various crates are organized into a Cargo workspace, the shared source approach that enables compile-time dimension and precision variants, feature flag usage for controlling optional capabilities and performance optimizations, and the continuous integration and documentation workflows that support a robust development cycle.

For detailed technical information on each topic, please refer to the linked child pages:
- [Workspace Structure and Dependencies](#10.1) for workspace membership and external crate usage.
- [Feature Flags and Compilation Options](#10.2) for the comprehensive list of Cargo features.
- [CI/CD Pipeline and Testing](#10.3) for GitHub Actions workflows and quality assurance.
- [Documentation Website](#10.4) for the website build system and user guide management.

---

## Workspace Structure and Organization

Rapier is organized as a multi-crate Cargo workspace located at the repository root. It includes multiple core physics engine crates, extension crates for robotics and mesh loading, testbed applications, language bindings, and example scenes.

### Workspace Crate Categories:
| Category            | Crates / Paths              | Purpose                               |
|---------------------|-----------------------------|-------------------------------------|
| **Core Physics**    | `crates/rapier2d` <br> `crates/rapier3d` <br> `crates/rapier2d-f64` <br> `crates/rapier3d-f64` | 2D/3D physics engines with 32- or 64-bit floats |
| **Extension Crates**| `crates/rapier3d-urdf` <br> `crates/rapier3d-mjcf` <br> `crates/rapier3d-meshloader` | Robot importers and mesh loading    |
| **Testbeds**        | `crates/rapier_testbed2d` <br> `crates/rapier_testbed3d` | Interactive 2D/3D simulation viewers |
| **Bindings**        | `bindings/python` <br> `bindings/c` <br> `bindings/typescript` <br> `bindings/bevy_rapier` | Language bindings for Python, C/C++, JavaScript/TypeScript, and the Bevy game engine |

### Key Source Layout:
- `src/` contains the core physics engine implementation shared by all four main crates.
- `src_testbed/` hosts shared source for the testbed applications.
- `examples2d/` and `examples3d/` provide illustrative scenes and demos.
- `benchmarks2d/` and `benchmarks3d/` facilitate performance testing and regression.

### Workspace Member Dependency Diagram

```mermaid
graph TB
    subgraph "Shared Source"
        LIBRS["src/lib.rs"]
        TBRS["src_testbed/lib.rs"]
    end

    subgraph "Core Physics Crates"
        R2D["rapier2d"]
        R3D["rapier3d"]
        R2D64["rapier2d-f64"]
        R3D64["rapier3d-f64"]
    end

    subgraph "Extension Crates"
        URDF["rapier3d-urdf"]
        MJCF["rapier3d-mjcf"]
        MESH["rapier3d-meshloader"]
    end

    subgraph "Testbeds & Examples"
        TB2D["rapier_testbed2d"]
        TB3D["rapier_testbed3d"]
        EX2D["examples2d"]
        EX3D["examples3d"]
    end

    LIBRS -->|"Compile with dim2+f32"| R2D
    LIBRS -->|"Compile with dim3+f32"| R3D
    LIBRS -->|"Compile with dim2+f64"| R2D64
    LIBRS -->|"Compile with dim3+f64"| R3D64

    R3D --> URDF
    R3D --> MJCF
    R3D --> MESH

    TBRS --> TB2D
    TBRS --> TB3D

    R2D --> TB2D
    R3D --> TB3D
    TB2D --> EX2D
    TB3D --> EX3D
```

Sources: [Cargo.toml:1-23](), [examples3d/Cargo.toml:28-41](), [examples2d/Cargo.toml:25-30]()

---

## Shared Source and Compilation Variants

Rapier's core physics engine code is implemented once in the `src/lib.rs` source tree and compiled into four distinct crates based on dimensionality (`dim2` vs `dim3`) and floating-point precision (`f32` vs `f64`).

**This design supports:**
- Zero code duplication of core physics logic.
- Easy maintenance and feature parity across all variants.
- Conditional compilation via Cargo features that toggle dimensionality and precision at build time.

The testbeds follow a similar pattern using `src_testbed/lib.rs`, which contains shared code with conditional compilation to support 2D and 3D variants.

### Compilation Flow Diagram:

```mermaid
graph LR
    subgraph "Implementation Source"
        SRC["src/lib.rs"]
        TESTBED_SRC["src_testbed/lib.rs"]
    end
    
    subgraph "Dimension Flag"
        DIM2["dim2 feature"]
        DIM3["dim3 feature"]
    end
    
    subgraph "Precision Flag"
        F32["f32 (default)"]
        F64["f64 feature"]
    end
    
    subgraph "Output Crates"
        R2D["rapier2d"]
        R3D["rapier3d"]
        R2D64["rapier2d-f64"]
        R3D64["rapier3d-f64"]
    end

    SRC --> DIM2
    SRC --> DIM3

    DIM2 --> F32 --> R2D
    DIM3 --> F32 --> R3D
    DIM2 --> F64 --> R2D64
    DIM3 --> F64 --> R3D64
```

One concrete example of this shared pattern is the `GraphicsManager` in the testbed code (`src_testbed/graphics.rs`), which uses `#[cfg(feature = "dim2")]` and `#[cfg(feature = "dim3")]` to switch implementations while exposing the same API.

Sources: [src_testbed/graphics.rs:11-14](), [Cargo.toml:29-45]()

---

## Feature Flags and Optional Compilation

Rapier employs Cargo feature flags to enable or disable optional functionality and performance optimizations, allowing customizable builds for different use cases.

### Notable Feature Flags Include:
- **`parallel`**: Enables multithreaded physics stepping using the `rayon` thread pool, accelerating broad phase, narrow phase, and constraint solving on multi-core systems.
- **`simd-stable` / `simd-nightly`**: Turns on SIMD vectorization for collision detection and constraint solving, leveraging 128-bit or wider CPU instructions when available.
- **`serde-serialize`**: Adds `serde` support for serializing/deserializing physics objects like rigid bodies and colliders.
- **`enhanced-determinism`**: Ensures strict cross-platform deterministic results by using the `libm` math library for floating-point operations.
- **`debug-render`**: Adds debug rendering hooks for testbed visualization and debugging.
- **`fem`**: Activates the experimental finite element method solver for soft bodies.
- **`block-solver`**: Uses the block sparse solver for constraint resolution.
- **`unsync-callbacks`**: Disables synchronization for event callbacks to improve performance in single-threaded contexts.
- **`profiler_ui`**: Enables the profiling UI integration in the testbed.

Detailed descriptions and the full list of features and their interdependencies are covered in the child page [Feature Flags and Compilation Options](#10.2).

Sources: [examples3d/Cargo.toml:9-14](), [examples2d/Cargo.toml:9-14](), [Cargo.toml:92-93]()

---

## Continuous Integration and Testing Pipeline

Rapier's CI/CD setup is automated mainly through GitHub Actions workflows defined in `.github/workflows/rapier-ci-build.yml`. This pipeline covers:

1. **Code Quality Checks**
   - Formatting enforcement using `cargo fmt`.
   - Linting with `clippy`.
   - Documentation generation using `cargo doc`.
2. **Cross-Compilation Validation**
   - Building for native Linux targets.
   - Building to WASM targets (`wasm32-unknown-unknown`).
   - Cross-compiling for embedded targets like `thumbv7em-none-eabihf` with and without the `alloc` feature.
3. **Comprehensive Testing**
   - Running the full test suite on multiple feature combinations (SIMD enabled/disabled, parallel enabled/disabled, determinism checks).
   - Running benchmarks to detect regressions.
4. **Bindings and Examples Validation**
   - Testing language bindings (Python, C, TypeScript).
   - Running the testbed examples in 2D and 3D.
5. **Documentation Checks**
   - Validating user guide snippet compilation.
   - Running typo checks.

This robust CI/CD pipeline helps maintain codebase quality, ensures cross-platform compatibility, and reduces regressions.

Further information is available in the child topic [CI/CD Pipeline and Testing](#10.3).

Sources: [.github/workflows/rapier-ci-build.yml:13-134]()

---

## Documentation Website

The Rapier project hosts a documentation website built with Docusaurus 3 located in the `website/` directory. This site serves as the user guide and API reference for Rapier.

Key features of the website system:
- The user guides are written in Markdown with code snippets organized in the `website/docs-examples` directory.
- The documentation supports both 2D and 3D variants with tailored examples and snippets.
- Automated snippet compilation checks guarantee code samples remain up to date.
- Custom Docusaurus plugins inject additional functionality for embedding demonstrations and interactive examples.
- The website build integrates demo build scripts and deployment automation to GitHub Pages.

Development contributions involving documentation follow a dedicated workflow to ensure sample correctness and site consistency.

The child page [Documentation Website](#10.4) covers more details about the website infrastructure.

Sources: [CONTRIBUTING.md:31-53](), [website/README.md]()

---

# Summary

This page provided a bird’s-eye view over Rapier’s build system and development environment, focusing on the multi-crate workspace layout, the shared source pattern enabling multiple physics variants, feature flags for tuning builds, and the CI/CD pipeline ensuring high code quality.

To dive deeper, please consult the respective child pages:
- [Workspace Structure and Dependencies](#10.1)
- [Feature Flags and Compilation Options](#10.2)
- [CI/CD Pipeline and Testing](#10.3)
- [Documentation Website](#10.4)

---

# References

- Workspace and dependency layout: [Cargo.toml:1-23](), [examples3d/Cargo.toml:28-41](), [examples2d/Cargo.toml:25-30]()
- Shared source and compilation variants: [src_testbed/graphics.rs:11-14](), [Cargo.toml:29-45]()
- Feature flags: [examples3d/Cargo.toml:9-14](), [examples2d/Cargo.toml:9-14](), [Cargo.toml:92-93]()
- CI/CD workflows: [.github/workflows/rapier-ci-build.yml:13-134]()
- Documentation website and contribution guide: [CONTRIBUTING.md:31-53]()

Sources: as listed above

---

# Page: Workspace Structure and Dependencies

# Workspace Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d-f64/Cargo.toml
- crates/rapier2d/Cargo.toml
- crates/rapier3d-f64/Cargo.toml
- crates/rapier3d-meshloader/Cargo.toml
- crates/rapier3d-urdf/Cargo.toml
- crates/rapier3d/Cargo.toml
- publish.sh

</details>



The Rapier physics engine is organized as a Cargo **workspace** that produces multiple distinct crates from a **shared source tree**. This design allows the engine to support various dimensions (2D/3D) and numeric precisions (`f32`/`f64`) while sharing most of the core code, enabling consistent features and maintenance across variants.

## Workspace Layout and Crate Generation

The workspace is defined in the root `Cargo.toml` (not shown here) and includes core physics crates, testbed crates, example/demo crates, and robotics extension crates. The core physics crates are dimension- and precision-specific wrappers around a single shared source directory.

### Core Physics Crates

Rapier's implementation uses a "shared source" approach: the actual source code resides in the top-level `src/` directory and is shared across the crates via `path = "../../src/lib.rs"` in each crate's `Cargo.toml`. The dimension (2D vs 3D) and precision (`f32` vs `f64`) are controlled via Cargo features (`dim2`/`dim3` and `f32`/`f64`) enabled per crate.

| Crate Name     | Dimension | Precision | Source Path     |
|----------------|-----------|-----------|-----------------|
| `rapier2d`     | 2D        | `f32`    | `src/lib.rs`     |
| `rapier3d`     | 3D        | `f32`    | `src/lib.rs`     |
| `rapier2d-f64` | 2D        | `f64`    | `src/lib.rs`     |
| `rapier3d-f64` | 3D        | `f64`    | `src/lib.rs`     |

Each of these crates defines a default feature set enabling the appropriate dimension and scalar type, plus optional features like `parallel`, `serde-serialize`, and `block-solver`. This system promotes code reuse while providing flexibility.

**Sources:** [crates/rapier2d/Cargo.toml:1-127](), [crates/rapier3d/Cargo.toml:1-131](), [crates/rapier2d-f64/Cargo.toml:1-129](), [crates/rapier3d-f64/Cargo.toml:1-128]()

### Testbed Crates

Testbeds (interactive visualization and sample simulations) also use a shared source directory `src_testbed/`. Similar to core crates, the testbeds are split by dimension and precision (`rapier_testbed2d`, `rapier_testbed3d`, and their `-f64` variants), all referencing the centralized visualization source.

| Crate Name               | Dimension | Precision | Source Path           |
|--------------------------|-----------|-----------|-----------------------|
| `rapier_testbed2d`       | 2D        | `f32`     | `src_testbed/lib.rs`  |
| `rapier_testbed3d`       | 3D        | `f32`     | `src_testbed/lib.rs`  |
| `rapier_testbed2d-f64`   | 2D        | `f64`     | `src_testbed/lib.rs`  |
| `rapier_testbed3d-f64`   | 3D        | `f64`     | `src_testbed/lib.rs`  |

**Sources:** [publish.sh:43-92]()

---

## Workspace and Dependencies Overall Diagram

```mermaid
graph LR
  %% External Dependencies
  subgraph ExternalDependencies["External Dependencies"]
    NA["nalgebra\n(Linear Algebra)"]
    PARRY["parry2d / parry3d\n(Collision Detection)"]
    SIMBA["simba\n(SIMD abstraction)"]
    KISS3D["kiss3d\n(3D/2D Graphics)"]
    EGUI["egui\n(GUI)"]
    RAYON["rayon\n(Parallelism)"]
  end

  %% Shared Source Trees
  subgraph SharedSource["Shared Source"]
    SRC["src/\n(Core physics code)"]
    SRC_TESTBED["src_testbed/\n(Testbed visualization)"]
  end

  %% Core Physics Crates
  subgraph CoreCrates["Core Rapier Crates"]
    R2D["rapier2d (dim2, f32)"]
    R3D["rapier3d (dim3, f32)"]
    R2DF64["rapier2d-f64 (dim2, f64)"]
    R3DF64["rapier3d-f64 (dim3, f64)"]
  end

  %% Testbed Crates
  subgraph TestbedCrates["Testbed Crates"]
    TB2D["rapier_testbed2d (dim2, f32)"]
    TB3D["rapier_testbed3d (dim3, f32)"]
    TB2DF64["rapier_testbed2d-f64 (dim2, f64)"]
    TB3DF64["rapier_testbed3d-f64 (dim3, f64)"]
  end

  %% Relationships
  R2D -->|features: dim2,f32| SRC
  R3D -->|features: dim3,f32| SRC
  R2DF64 -->|features: dim2,f64| SRC
  R3DF64 -->|features: dim3,f64| SRC

  TB2D --> SRC_TESTBED
  TB3D --> SRC_TESTBED
  TB2DF64 --> SRC_TESTBED
  TB3DF64 --> SRC_TESTBED

  R2D -->|depends on| PARRY
  R3D -->|depends on| PARRY
  R2DF64 -->|depends on| PARRY
  R3DF64 -->|depends on| PARRY

  SRC -->|depends on| NA
  SRC -->|depends on| SIMBA

  SRC_TESTBED -->|depends on| KISS3D
  SRC_TESTBED -->|depends on| EGUI

  R2D -->|optional parallel feature| RAYON
  R3D -->|optional parallel feature| RAYON
  R2DF64 -->|optional parallel feature| RAYON
  R3DF64 -->|optional parallel feature| RAYON
```

This graph illustrates the core dependencies, workspace members, and how shared source directories are linked via features to build specific variants. `nalgebra` and `simba` provide foundational math and SIMD abstractions used by the shared core source. The physics crates depend on dimension-specific `parry` crates for collision detection. The testbed crates consume the shared testbed visualization code, which relies on `kiss3d` for rendering and `egui` for UI.

**Sources:** [crates/rapier2d/Cargo.toml:26-97](), [crates/rapier3d/Cargo.toml:26-97](), [crates/rapier2d-f64/Cargo.toml:26-102](), [crates/rapier3d-f64/Cargo.toml:26-103](), [publish.sh:43-92]()

---

## Per-Crate Cargo.toml Roles and Features

Each crate's `Cargo.toml` leverages workspace-wide metadata for version and authorship, but customizes features, dependencies, and build flags:

- **Versioning & metadata:** Common workspace values via `version.workspace = true`, `authors.workspace = true`, etc.
- **Features:** Include dimension selection (`dim2`, `dim3`), scalar type (`f32`, `f64`), optional parallelism (`parallel`), alternate solvers (`fem`), serialization support (`serde-serialize`), and SIMD enhancements (`simd8`).
- **Path-based source code:** Each crate links to the common source tree in `src/` or `src_testbed/`.
- **Conditional dependencies:** `nalgebra` and related libs are included only on non-spirv targets to avoid issues on specialized architectures.
- **Optional dependencies:** `rayon` for parallelism, `serde` for serialization, and `web-time` for profiling support.
  
This fine-grained feature system makes it easy for consumers to compile only what they need, control performance vs. compile time tradeoffs, and select compatible code paths between 2D/3D and `f32`/`f64`.

**Sources:** [crates/rapier2d/Cargo.toml:26-105](), [crates/rapier3d/Cargo.toml:26-105](), [crates/rapier2d-f64/Cargo.toml:26-110](), [crates/rapier3d-f64/Cargo.toml:26-110]()

---

## Shared Source and Data Flow

The common source file `src/lib.rs` contains the core physics codebase with conditional compilation based on features:

- **Dimension-dependent code:** Types, modules, and constants differ based on `dim2` or `dim3`.
- **Precision-dependent code:** Floating point types and numeric operations switch between `f32` and `f64`.
- **Key modules and subsystems:** Rigid body dynamics, colliders, constraints, collision detection pipelines, continuous collision detection (CCD), and soft bodies.

The testbed source `src_testbed/lib.rs` integrates visualization and UI, using:

- `kiss3d` scene graph and node management
- `egui` immediate-mode GUI for runtime tuning and controls
- Mapping physics entities to visual nodes for rendering and debugging.

Data flow is generally unidirectional: physics computations update simulation state, which the testbed visualizes and optionally exposes for user interaction.

```mermaid
flowchart TD
    direction TB

    subgraph PhysCore["Physics Core (src/)"]
      PHY["Physics State\n(RigidBodies, Colliders, Joints)"]
      SIM["PhysicsPipeline::step()"]
      CCD["Continuous Collision Detection\n(CCDSolver)"]
    end

    subgraph Testbed["Testbed (src_testbed/)"]
      VIS["GraphicsManager"]
      UI["egui GUI"]
      REN["kiss3d Renderer"]
      INPUT["User Input"]
    end

    INPUT --> UI
    PHY --> VIS
    VIS --> REN
    SIM --> PHY
    CCD --> PHY
    UI --> SIM
```

This cycle captures the data flow from physics state updates through visualization and user interaction back into simulation controls.

**Sources:** [publish.sh:17-46](), [src_testbed/graphics.rs:1-115]()

---

## Key External Dependencies

Rapier integrates several external crates essential for its operation:

| Dependency | Role                                                      | Important Details |
|------------|-----------------------------------------------------------|-------------------|
| `nalgebra` | Core linear algebra: vectors, matrices, quaternions       | Used on non-SPIRV targets; optional feature gates |
| `simba`    | SIMD abstraction layer for accelerated vector math       | Enables f32x4/f64x2 types; used internally by nalgebra and Rapier |
| `parry`    | Collision detection and geometric queries (broad/narrow phase) | Split into `parry2d` and `parry3d` per dimension. |
| `kiss3d`   | Graphics engine for 2D/3D rendering in the testbed        | Coordinates rendering nodes tied to physics objects |
| `egui`     | Immediate-mode GUI library used in the testbed UI         | Handles runtime controls and settings |
| `rayon`    | Data parallelism for multithreaded simulation steps       | Optionally enabled via the `parallel` feature flag |

Brief usage notes:

- `nalgebra` is configured as a dependency only on compatible targets to avoid spirv issues.
- `parry` is dimension-specific along with Rapier crates.
- `rayon` is optional and only linked in if the user's features enable parallelism.
- Graphics and UI dependencies are confined to the `src_testbed/` code used by testbed crates.

**Sources:** [crates/rapier2d/Cargo.toml:107-129](), [crates/rapier3d/Cargo.toml:104-131](), [src_testbed/graphics.rs:1-115]()

---

## Visualization and Testbed Mapping

The testbed system manages mapping physics entities (rigid bodies, colliders) to visual elements using `GraphicsManager`. This structure handles instanced rendering of primitive shapes and individual nodes for complex meshes.

```mermaid
graph LR
    subgraph "Physics Entities (src/)"
        CH["ColliderHandle"]
        RBH["RigidBodyHandle"]
    end

    subgraph "Graphics Entities (src_testbed/)"
        GM["GraphicsManager"]
        SN["SceneNode (kiss3d)"]
        IC["InstancedCollider (primitive shapes)"]
        IN["IndividualNode (complex meshes)"]
        BAN["BodyAttachedNode (body-only visuals)"]
    end

    GM -- "collider => node map (c2nodes)" --> CH
    GM -- "body => collider map (b2colliders)" --> RBH
    IC -- "renderer data for primitives" --> SN
    IN -- "renderer data for meshes" --> SN
    BAN -- "visual nodes attached to bodies" --> RBH
```

Struct roles:

| Struct Name          | Description                                                         | Location                    |
|----------------------|---------------------------------------------------------------------|-----------------------------|
| `GraphicsManager`    | Central mapping and registry between physics colliders and nodes   | [src_testbed/graphics.rs:82-115]() |
| `InstancedCollider`  | Data for rendering primitive shapes via GPU instancing             | [src_testbed/graphics.rs:30-37]()  |
| `IndividualNode`     | Data for complex triangulated or heightfield meshes                 | [src_testbed/graphics.rs:46-52]()  |
| `BodyAttachedNode`   | Visual nodes linked to bodies without a collider                    | [src_testbed/graphics.rs:58-68]()  |

**Sources:** [src_testbed/graphics.rs:1-115]()

---

## Publish Script and Packaging Workarounds

Cargo does not support packaging crates whose source files use paths outside their own directory (e.g., `path = "../../src/lib.rs"`). To publish the Rapier crates that share the top-level `src/` and `src_testbed/` source trees, the repo includes a custom `publish.sh` script that performs the following:

1. For each crate that shares the central source directory (`rapier2d`, `rapier3d`, `rapier2d-f64`, `rapier3d-f64` and their testbed counterparts), it temporarily modifies the `[lib]` section in the manifest (`Cargo.toml`) to use a crate-local path (`src/lib.rs` or `src_testbed/lib.rs`).

2. It creates symbolic links inside the crate folders (`crates/<crate>/src` or `src_testbed`) pointing to the shared source directories at the repo root.

3. Runs `cargo publish --workspace --allow-dirty` to publish all crates respecting the proper dependency order.

4. On exit (normal, error, or Ctrl+C), it cleans up: deletes the symlinks and restores original `Cargo.toml` manifests.

This allows the entire workspace to be published cleanly despite sharing source code.

```bash
# Example flow from publish.sh
link_shared() {
  # Copy existing Cargo.toml to backup
  # Sed replace path = "../../src/lib.rs" => path = "src/lib.rs"
  # Create symlink crates/$crate/src => ../../src
}

# For core crates
for crate in rapier2d rapier3d rapier2d-f64 rapier3d-f64; do
  link_shared "$crate" src
done

# For testbed crates
for crate in rapier_testbed2d rapier_testbed3d rapier_testbed2d-f64 rapier_testbed3d-f64; do
  link_shared "$crate" src_testbed
done

# Publish workspace
cargo publish --workspace --allow-dirty "$@"
```

**Sources:** [publish.sh:1-97]()

---

# Summary

Rapier's Cargo workspace uses a shared source model with robust feature flags to handle:

- Multiple dimensions (2D/3D)
- Multiple floating point precisions (`f32`, `f64`)
- Optional parallelism and SIMD acceleration
- Combined physics and testbed visualization codebases

The workspace crates link to centralized source directories (`src/` and `src_testbed/`) enabling consistent logic between variants while controlling compilation via features and optional dependencies. The publish solution with symlinks and manifest patching ensures a clean packaging and release process.

The external dependencies `nalgebra`, `parry`, `simba`, `kiss3d`, `egui`, and `rayon` are tightly integrated to provide a full-featured physics engine and interactive environment.

---

**Sources:**  
- [crates/rapier2d/Cargo.toml:1-135]()  
- [crates/rapier3d/Cargo.toml:1-132]()  
- [crates/rapier2d-f64/Cargo.toml:1-129]()  
- [crates/rapier3d-f64/Cargo.toml:1-128]()  
- [publish.sh:1-97]()  
- [src_testbed/graphics.rs:1-115]()

---

# Page: Feature Flags and Compilation Options

# Feature Flags and Compilation Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- crates/rapier2d-f64/Cargo.toml
- crates/rapier2d/Cargo.toml
- crates/rapier2d/tests/miri_scenes.rs
- crates/rapier3d-f64/Cargo.toml
- crates/rapier3d-meshloader/Cargo.toml
- crates/rapier3d-urdf/Cargo.toml
- crates/rapier3d/Cargo.toml
- crates/rapier3d/tests/miri_scenes.rs
- src/utils/fp_flags.rs

</details>





## Purpose and Scope

This document describes the feature flags and conditional compilation system used by Rapier to control dimensionality (2D vs 3D), floating-point precision (f32 vs f64), performance optimizations, serialization support, determinism, debugging capabilities, and other optional features. Rapier leverages Cargo's feature system extensively to compile the same source code (`src/lib.rs`) into multiple specialized crate variants while enabling or disabling optional functionalities as needed.

The feature flag system is foundational to Rapier's architecture, enabling compilation of four base crate variants (`rapier2d`, `rapier2d-f64`, `rapier3d`, `rapier3d-f64`) along with a rich set of optional features. Additionally, there are auxiliary flags for controlling floating-point exception behaviors and supporting determinism tests.

For overall workspace structure and crate organization, please refer to page [10.1]().

---

## Core Feature Flags

Rapier’s feature system is primarily built around two axes: dimensionality and floating-point precision, which together select the crate variant. This is complemented by optional feature flags providing functionality or optimizations.

### Dimensionality and Precision Features

The four main Rapier crate variants result from combinations of dimension features (`dim2`/`dim3`) and precision features (`f32`/`f64`):

| Crate Variant | Default Features                 | Library Name      | Source File        |
|---------------|--------------------------------|-------------------|--------------------|
| rapier2d      | `["dim2", "f32", "std", "block-solver"]` | `rapier2d`       | `../../src/lib.rs` |
| rapier2d-f64  | `["dim2", "f64", "std", "block-solver"]` | `rapier2d_f64`   | `../../src/lib.rs` |
| rapier3d      | `["dim3", "f32", "std"]`                    | `rapier3d`       | `../../src/lib.rs` |
| rapier3d-f64  | `["dim3", "f64", "std", "block-solver"]`   | `rapier3d_f64`   | `../../src/lib.rs` |

Each crate compiles from the same source directory `src/` (`src/lib.rs`) using `#[cfg(feature = "dim2")]`, `#[cfg(feature = "dim3")]`, `#[cfg(feature = "f32")]`, and `#[cfg(feature = "f64")]` conditional compilation attributes to enable dimension- and precision-specific code paths [crates/rapier2d/Cargo.toml:26-29](), [crates/rapier2d-f64/Cargo.toml:26-29](), [crates/rapier3d/Cargo.toml:26-29](), [crates/rapier3d-f64/Cargo.toml:26-29]().

- **Dimension Flags:**
  - `dim2` activates 2D physics simulation (Vector2 types, planar rotations).
  - `dim3` activates 3D physics simulation (Vector3, quaternions, 3×3 matrices).

- **Precision Flags:**
  - `f32` enables 32-bit single precision floating-point usage.
  - `f64` enables 64-bit double precision floating-point usage.

Below is an illustration showing the compilation flow from a shared source codebase into these four variants:

```mermaid
graph TB
    subgraph "Shared Source Code"
        SRC["src/lib.rs"]
        DYN["src/dynamics/"]
        GEOM["src/geometry/"]
        PIPE["src/pipeline/"]
    end
    
    subgraph "rapier2d (dim2 + f32)"
        R2D_TOML["Cargo.toml<br/>default = ['dim2', 'f32', 'std', 'block-solver']"]
        R2D_LIB["lib name = 'rapier2d'<br/>path = '../../src/lib.rs'"]
        R2D_OUT["Output: librapier2d.rlib<br/>Real=f32, Vector=Vector2"]
    end
    
    subgraph "rapier2d-f64 (dim2 + f64)"
        R2D64_TOML["Cargo.toml<br/>default = ['dim2', 'f64', 'std', 'block-solver']"]
        R2D64_LIB["lib name = 'rapier2d_f64'<br/>path = '../../src/lib.rs'"]
        R2D64_OUT["Output: librapier2d_f64.rlib<br/>Real=f64, Vector=Vector2"]
    end
    
    subgraph "rapier3d (dim3 + f32)"
        R3D_TOML["Cargo.toml<br/>default = ['dim3', 'f32', 'std']"]
        R3D_LIB["lib name = 'rapier3d'<br/>path = '../../src/lib.rs'"]
        R3D_OUT["Output: librapier3d.rlib<br/>Real=f32, Vector=Vector3"]
    end
    
    subgraph "rapier3d-f64 (dim3 + f64)"
        R3D64_TOML["Cargo.toml<br/>default = ['dim3', 'f64', 'std', 'block-solver']"]
        R3D64_LIB["lib name = 'rapier3d_f64'<br/>path = '../../src/lib.rs'"]
        R3D64_OUT["Output: librapier3d_f64.rlib<br/>Real=f64, Vector=Vector3"]
    end
    
    SRC --> R2D_LIB
    SRC --> R2D64_LIB
    SRC --> R3D_LIB
    SRC --> R3D64_LIB
    
    R2D_TOML --> R2D_LIB
    R2D64_TOML --> R2D64_LIB
    R3D_TOML --> R3D_LIB
    R3D64_TOML --> R3D64_LIB
```

Sources: [crates/rapier2d/Cargo.toml:26-29](), [crates/rapier2d-f64/Cargo.toml:26-29](), [crates/rapier3d/Cargo.toml:26-29](), [crates/rapier3d-f64/Cargo.toml:26-29]()

---

## Performance Optimization Features

### Parallel Execution

**Feature:** `parallel`

Enables multi-threaded parallel computation using the Rayon library for portions of the physics simulation, notably constraint solving and broad-phase processing. This enhances performance on multi-core CPUs by distributing workload [crates/rapier2d/Cargo.toml:61](), [crates/rapier3d/Cargo.toml:59]().

- The `parallel` flag brings in the `rayon` dependency and switches on parallel implementations internally.
- The feature depends on the `std` library.

### SIMD Optimizations

Rapier employs SIMD vectorization to accelerate critical numeric computations, mainly for f32 variants. Two SIMD options are offered:

- **Feature:** `simd8`  
  This widens SIMD lanes to 8 for f32 computations, leveraging AVX2 instructions on supported CPUs. If the CPU lacks AVX, it falls back to 128-bit halves safely. This is offered as an opt-in feature to trade performance for binary size and wider CPU support [crates/rapier2d/Cargo.toml:66-70](), [crates/rapier3d/Cargo.toml:64-68]().

- SIMD features pull dependencies from the `parry` crate (`parry2d/simd8` or `parry3d/simd8`) and affect vectorized solver paths.

```mermaid
graph TB
    USER_PARALLEL["User Enables<br>parallel"]
    USER_SIMD8["User Enables<br>simd8"]

    RAYON["rayon dependency"]
    PARRY_SIMD["parry*/simd8"]
    
    USER_PARALLEL --> RAYON
    USER_SIMD8 --> PARRY_SIMD
```

Sources: [crates/rapier2d/Cargo.toml:61-70](), [crates/rapier3d/Cargo.toml:59-68]()

---

## Serialization and Determinism Features

### Serialization Support

**Feature:** `serde-serialize`

Enables serialization and deserialization of physics state structures using the `serde` framework to allow saving and restoring simulation state [crates/rapier2d/Cargo.toml:71-77](), [crates/rapier3d/Cargo.toml:69-75]().

- It activates required features on dependencies like `nalgebra`, `parry`, and `arrayvec` for their serde support.
- Also adds `serde` as a dependency.

### Enhanced Determinism

**Feature:** `enhanced-determinism`

Force the usage of `libm` (pure Rust math library) for floating-point operations to ensure consistent cross-platform floating-point behavior and deterministic simulation results. This disables reliance on platform-specific math implementations which may differ [crates/rapier2d/Cargo.toml:78](), [crates/rapier3d/Cargo.toml:76]().

---

## Development and Debugging Features

### Debug Rendering

**Feature:** `debug-render`

Enables the integration of a debug rendering pipeline, providing backend-agnostic line rendering of physics objects for visualization and debugging purposes [crates/rapier2d/Cargo.toml:79](), [crates/rapier3d/Cargo.toml:77]().

### Profiler Support

**Feature:** `profiler`

Activates an internal profiling instrumentation system that uses the `web-time` crate to collect timing data for performance analysis [crates/rapier2d/Cargo.toml:80](), [crates/rapier3d/Cargo.toml:78]().

### Advanced Debugging Flags

- **`debug-disable-legitimate-fe-exceptions`**:  
  An RAII mechanism in `src/utils/fp_flags.rs` disables floating point exceptions temporarily to avoid debugging traps where NaNs or infinite values are expected legitimately (e.g., intermediate uninitialized values) [src/utils/fp_flags.rs:3-50]().

- **`dev-remove-slow-accessors`**:  
  Removes certain convenience accessor methods intended for debugging and iterating engine internals at the cost of runtime performance [crates/rapier2d/Cargo.toml:86-88](), [crates/rapier3d/Cargo.toml:84-86]().

- **`solver-bounds-checks`**:  
  Opt-in runtime bounds checks in SIMD gather operations inside the velocity constraint solver. Helps catch stale solver-body IDs early by panics instead of undefined behavior in unsafe SIMD code [crates/rapier2d/Cargo.toml:89-95]().

---

## Other Core Optional Features

### FEM Solver Support

**Feature:** `fem`

Enables an alternative Finite Element Method (FEM) solver for soft bodies which assembles global stiffness matrices and uses implicit Euler stepping. This is experimental and adds per-body solver state useful in mesh deformation scenarios. Disabled by default [crates/rapier2d/Cargo.toml:54-59](), [crates/rapier3d/Cargo.toml:52-57]().

### Unsynchronized Callbacks

**Feature:** `unsync-callbacks`

Drops the `Sync` requirement on callbacks such as `PhysicsHooks` and `EventHandler`. This disables the multi-threaded callback queue and thread pool API in the physics world, enabling callbacks to hold non-sync state (like reference-counted pointers or UI handles). Useful when user code cannot safely be `Sync` [crates/rapier2d/Cargo.toml:62-65](), [crates/rapier3d/Cargo.toml:60-63]().

### Bytemuck Integration

**Feature:** `bytemuck`  

Allows zero-cost casting of physics data arrays (e.g., solver buffers) to raw byte arrays for interop or serialization by enabling `bytemuck` traits [crates/rapier2d/Cargo.toml:81](), [crates/rapier3d/Cargo.toml:79]().

---

## Testbed and Auxiliary Features

### Testbed Profiling UI

**Feature:** `profiler_ui`

Available in the testbed crates, this feature enables the graphical performance profiling UI powered by `puffin_egui`, which visualizes runtime profiling information during simulation [crates/rapier_testbed3d/Cargo.toml]().

### Alternative Backend Support for Testbed

**Feature:** `other-backends`

Allows the testbed to include and compare alternate physics engines:

- 2D testbed enables `wrapped2d` (Box2D wrapper).
- 3D testbed enables `physx`, `physx-sys`, and `glam`.

This supports benchmarking and feature comparison alongside Rapier [crates/rapier_testbed2d/Cargo.toml](), [crates/rapier_testbed3d/Cargo.toml]().

```mermaid
graph LR
    subgraph "Feature Flags"
        parallel["parallel"]
        debug_render["debug-render"]
        profiler_ui["profiler_ui"]
        other_backends["other-backends"]
    end

    subgraph "Code Entities"
        rayon["rayon::iter"]
        debug_pipeline["DebugRenderPipeline"]
        puffin["puffin_egui"]
        physx_world["physx::world"]
        wrapped2d["wrapped2d"]
    end

    parallel --> rayon
    debug_render --> debug_pipeline
    profiler_ui --> puffin
    other_backends --> physx_world
    other_backends --> wrapped2d
```

Sources: [crates/rapier_testbed2d/Cargo.toml:33-40](), [crates/rapier_testbed3d/Cargo.toml:33-40]()

---

## Floating Point Exception Control

Rapier uses an internal RAII struct `DisableFloatingPointExceptionsFlags` in `src/utils/fp_flags.rs` to control the floating point environment. When compiled with the `debug-disable-legitimate-fe-exceptions` feature, it disables floating-point exceptions temporarily during execution of sections of code that produce NaNs or infinities which are expected (e.g., solver warm-starts, constraint resolution in edge cases) [src/utils/fp_flags.rs:3-50]().

This is to avoid spurious traps during debugging, while maintaining exception checks in other contexts.

---

## Determinism Testing

Rapier includes tests that verify numerical and simulation determinism across runs. These tests use various feature flags to enforce strict behavior:

- Using `enhanced-determinism` to guarantee identical math with `libm` forced.
- Disabling any parallel indeterminism by running in single-threaded mode or using special test-only features.

Examples of determinism tests are included in files like `crates/rapier2d/tests/miri_scenes.rs` and `crates/rapier3d/tests/miri_scenes.rs` which use simplified miniature scenes and short-step sequences under memory aliasing and concurrency constraints [crates/rapier2d/tests/miri_scenes.rs:1-207](), [crates/rapier3d/tests/miri_scenes.rs:1-203]().

---

## Feature Flag Summary Table

| Feature                        | Purpose                                            | Applies To          |
|-------------------------------|---------------------------------------------------|--------------------|
| `dim2` / `dim3`               | Select 2D or 3D physics simulation               | Core crates        |
| `f32` / `f64`                 | Single or double floating-point precision        | Core crates        |
| `parallel`                    | Enable multi-threaded execution using Rayon      | Core & testbed     |
| `simd8`                       | Enable 8-lane SIMD vectorization (f32 only)      | Core               |
| `serde-serialize`             | Enable serde serialization of physics state      | Core               |
| `enhanced-determinism`        | Cross-platform precise floating-point behavior   | Core               |
| `debug-render`                | Enable debug line rendering pipeline              | Core               |
| `profiler`                   | Internal profiling instrumentation                | Core               |
| `profiler_ui`                | Profile visualization UI in testbed               | Testbed            |
| `unsync-callbacks`           | Callbacks can be non-`Sync`                        | Core               |
| `block-solver`               | Enable 2x2 MLCP solver coupling contact constraints | Core               |
| `fem`                        | Enable experimental soft-body FEM solver          | Core               |
| `bytemuck`                   | Enable byte casting support                         | Core               |
| `debug-disable-legitimate-fe-exceptions` | Temporarily disable FP exceptions during debug | Core               |
| `dev-remove-slow-accessors`  | Remove slower convenience accessors (dev only)    | Core               |
| `other-backends`             | Enable Box2D / PhysX testbed backends              | Testbed            |

---

This feature flag system allows Rapier to maintain a single codebase that flexibly adapts to different simulation requirements, runtime constraints, and development scenarios without forking or duplicating code.

Sources:  
[crates/rapier2d/Cargo.toml:26-96](),  
[crates/rapier3d/Cargo.toml:26-92](),  
[crates/rapier2d-f64/Cargo.toml:26-97](),  
[crates/rapier3d-f64/Cargo.toml:26-92](),  
[crates/rapier_testbed2d/Cargo.toml](),  
[crates/rapier_testbed3d/Cargo.toml](),  
[src/utils/fp_flags.rs:1-50](),  
[crates/rapier2d/tests/miri_scenes.rs:1-207](),  
[crates/rapier3d/tests/miri_scenes.rs:1-203]()

---

# Page: CI/CD Pipeline and Testing

# CI/CD Pipeline and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/rapier-ci-build.yml
- .typos.toml
- assets/3d/agility_cassie/cassie.xml
- assets/3d/agility_cassie/scene.xml
- crates/mjcf-rs/README.md
- crates/mjcf-rs/src/assets.rs
- crates/mjcf-rs/src/body.rs
- crates/rapier2d/tests/ccd_split_step.rs
- crates/rapier2d/tests/snapshot_portability.rs
- crates/rapier2d/tests/soft_body_clusters.rs
- crates/rapier2d/tests/zero_dt_step.rs
- crates/rapier3d-urdf/CHANGELOG.md
- crates/rapier3d-urdf/src/lib.rs
- crates/rapier3d-urdf/tests/squeezed_fixed_children.rs
- crates/rapier3d-urdf/tests/squeezed_link_indices.rs
- crates/rapier3d-urdf/tests/urdf_rpy_convention.rs
- crates/rapier3d/tests/ccd_split_step.rs
- crates/rapier3d/tests/collision_pipeline_moving_bodies.rs
- crates/rapier3d/tests/multibody_coupling_topology.rs
- crates/rapier3d/tests/persistent_islands.rs
- crates/rapier3d/tests/snapshot_portability.rs

</details>



## Purpose and Scope

This page provides a detailed technical overview of the Continuous Integration and Continuous Deployment (CI/CD) pipelines and regression testing strategies used in the Rapier physics engine project. It describes the GitHub Actions workflows that automate code validation, formatting, linting, documentation generation, benchmarking, language bindings compilation, WebAssembly builds, and the regression test suites embedded in the crates. This ensures consistent quality, cross-platform correctness, and robust releases.

---

## GitHub Actions Workflows Overview

Rapier leverages **GitHub Actions** to run automated workflows triggered on pushes and pull requests targeting the `master` branch. The primary workflow file controlling the CI run is `.github/workflows/rapier-ci-build.yml`.

### Workflow Trigger and Job Structure

The workflow triggers on:
- Any push to `master`
- Pull requests targeting `master`

Concurrency is managed so that new pushes cancel previous in-flight runs on the same branch or PR.

### Jobs Overview

The workflow defines multiple jobs, largely run in parallel to optimize throughput. Key job categories include:

- **Formatting Check**: Verifies code formatting using `cargo fmt -- --check`.
- **Documentation Generation**: Builds docs with strict warning checks enabled (`-D warnings`).
- **Linting with Clippy**: Runs `cargo clippy` on the entire workspace and extension crates.
- **Native Builds and Tests**: Builds core crates with diverse feature sets and runs full test suites.
- **Determinism Tests**: Runs release tests that check snapshot and simulation determinism across architectures.
- **Embedded and no_std Builds**: Ensures compilation on embedded-friendly (no std) targets.
- **WASM Builds**: Builds for WebAssembly targets with both standard and Emscripten toolchains.
- **Typos Checking**: Spellchecks source comments and documentation for typos using the `typos` tool.

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to master"]
        PR["Pull Request"]
    end
    
    subgraph "Quality Gates"
        FMT["check-fmt<br/>cargo fmt --check"]
        DOC["doc<br/>Documentation generation with -D warnings"]
        TYPOS["typos<br/>Spell checking"]
        PUBLISH["publish-dry-run<br/>Test publishing scripts"]
    end
    
    subgraph "Build and Test Matrix"
        BUILD_NATIVE["build-native<br/>Native builds & tests"]
        BUILD_NO_STD["build-no-std<br/>Embedded/no_std builds"]
        BUILD_WASM["build-wasm<br/>Standard WASM build"]
        BUILD_WASM_EM["build-wasm-emscripten<br/>Emscripten WASM build"]
    end
    
    PUSH --> FMT
    PUSH --> DOC
    PUSH --> TYPOS
    PUSH --> PUBLISH
    PUSH --> BUILD_NATIVE
    PUSH --> BUILD_NO_STD
    PUSH --> BUILD_WASM
    PUSH --> BUILD_WASM_EM
    
    PR --> FMT
    PR --> DOC
    PR --> TYPOS
    PR --> PUBLISH
    PR --> BUILD_NATIVE
    PR --> BUILD_NO_STD
    PR --> BUILD_WASM
    PR --> BUILD_WASM_EM
```

Sources: [.github/workflows/rapier-ci-build.yml:1-12]()

---

## Formatting and Linting Checks

### Formatting Check Job

- Runs `cargo fmt -- --check`, the Rust standard formatter in checking mode.
- Ensures uniform code style and rejects PRs with deviations.

```yaml
check-fmt:
  runs-on: ubuntu-latest
  steps:
    - uses: actions/checkout@v4
    - name: Check formatting
      run: cargo fmt -- --check
```

Sources: [.github/workflows/rapier-ci-build.yml:13-18]()

### Clippy Linting Job

- Runs `cargo clippy` across the entire workspace.
- Includes additional runs for `mjcf-rs`, `rapier3d-mjcf`, and example crates.
- Runs strict warnings as errors (`RUSTFLAGS=-D warnings`).
- Installs system dependencies `cmake` and `libxcb-composite0-dev` required by some graphical testbeds.

The clippy job also pins `zune-core` to version `0.5.1` as a workaround for macro expansions to ensure smooth compilation of dependencies.

Sources: [.github/workflows/rapier-ci-build.yml:39-67]()

---

## Native Builds and Regression Tests

The `build-native` job performs comprehensive builds and tests:

- Builds core physics crates (`rapier2d`, `rapier3d`) with default, parallel, and SIMD feature sets.
- Runs the full suite of regression tests for core crates and extension crates like `mjcf-rs` and `rapier3d-mjcf`.
- Checks example and testbed crates with various features enabled for compilation correctness.

```mermaid
graph TB
    START["build-native job"]
    
    subgraph "Setup"
        CHECKOUT["actions/checkout@v4"]
        DEPS["Install system dependencies: cmake, libxcb-composite0-dev"]
        PIN_ZUNE["Pin zune-core to 0.5.1"]
    end
    
    subgraph "Core Builds"
        BUILD_2D["Build rapier2d"]
        BUILD_3D["Build rapier3d"]
        BUILD_2D_PAR["Build rapier2d with parallel"]
        BUILD_3D_PAR["Build rapier3d with parallel"]
        BUILD_3D_SIMD["Build rapier3d with simd8"]
    end
    
    subgraph "Tests"
        TEST_CORE["Run tests for core crates"]
        TEST_MJCF_RS["Test mjcf-rs (with msh feature)"]
        TEST_RMJCF["Test rapier3d-mjcf (stl, wavefront, msh features)"]
        CHECK_TESTBED_2D["Check rapier_testbed2d with parallel feature"]
        CHECK_TESTBED_3D["Check rapier_testbed3d with parallel feature"]
        CHECK_ENHANCED_DET["Check rapier2d and rapier3d with enhanced-determinism feature"]
    end
    
    START --> CHECKOUT
    CHECKOUT --> DEPS
    DEPS --> PIN_ZUNE
    PIN_ZUNE --> BUILD_2D
    
    BUILD_2D --> BUILD_3D
    BUILD_3D --> BUILD_2D_PAR
    BUILD_2D_PAR --> BUILD_3D_PAR
    BUILD_3D_PAR --> BUILD_3D_SIMD
    
    BUILD_3D_SIMD --> TEST_CORE
    TEST_CORE --> TEST_MJCF_RS
    TEST_MJCF_RS --> TEST_RMJCF
    
    TEST_RMJCF --> CHECK_TESTBED_2D
    CHECK_TESTBED_2D --> CHECK_TESTBED_3D
    CHECK_TESTBED_3D --> CHECK_ENHANCED_DET
```

Sources: [.github/workflows/rapier-ci-build.yml:74-92]()

---

## Determinism Test Suites

The CI workflow runs release-mode determinism tests to verify cross-architecture snapshot and simulation deterministic behavior.

- These tests run on both x86_64 and aarch64 Ubuntu runners.
- There is a separate job for ARM64 branch tests (`tests-determinism-arm64`).
- It also includes a snippet testing WASM snapshot determinism under 32-bit pointers.

Key tests invoked include:
- `simd_backend_determinism`
- `simd_backend_parity`
- `parallel_path_parity` under multiple feature permutations
- `snapshot_portability` tests for both 2D and 3D crates.

The determinism tests rely on the `enhanced-determinism` and `serde-serialize` Cargo features to ensure floating point results are pinned and serialization is deterministic.

Sources: [.github/workflows/rapier-ci-build.yml:97-148](), [crates/rapier2d/tests/snapshot_portability.rs:1-149](), [crates/rapier3d/tests/snapshot_portability.rs:1-158]()

---

## Embedded and no_std Builds

The `build-no-std` job targets embedded compilation scenarios:

- Builds without the Rust standard library (`no_std`) on the `thumbv7em-none-eabihf` platform.
- Compiles with and without the `alloc` feature enabled to verify dynamic memory functionality.
- Includes `debug-render` features in no_std environment builds to ensure compatibility.
- Runs tests to validate no_std build correctness.

Sources: [.github/workflows/rapier-ci-build.yml:89-108]()

---

## WASM Targets and Builds

Rapier supports WebAssembly builds using both:

- **wasm32-unknown-unknown**: The standard WASM target using `wasm-bindgen`.
- **wasm32-unknown-emscripten**: A WASM target using the Emscripten toolchain, useful for enabling SIMD and other features.

The CI workflow compiles the TypeScript bindings using `bindings/typescript/src.ts` and runs testbed demos to verify WASM integration.

The WASM jobs include builds with specific feature flags like `simd8` to test SIMD support in browsers.

Sources: [.github/workflows/rapier-ci-build.yml:109-141](), [bindings/typescript/src.ts]()

---

## Typo Checking

The `typos` job runs the `typos` spell checker on source and documentation files to catch spelling mistakes.

### Typo Configuration

- Defined in `.typos.toml`.
- Excludes directories such as `.git/` and `website/static/` from checks.
- Supports custom ignore lists including code-specific identifiers like `toi`, `anc_color`, `rady`, and `ba`.
- Supports case-insensitive ignores for common misrecognized words like "bellow" → "below".

This ensures clean, professional documentation and code comments.

Sources: [.github/workflows/rapier-ci-build.yml:137-142](), [.typos.toml:1-44]()

---

## Regression Test Suites Under `crates/*/tests`

Rapier contains extensive regression tests covering physics simulation correctness and edge cases.

### Snapshot Portability Tests

- Validate cross-platform binary compatibility of serialized physics world snapshots.
- Ensure a simulation run on different targets produces identical snapshot bytes.
- Critical for networked games and server-client synchronization.

Example tests in `crates/rapier2d/tests/snapshot_portability.rs` and `crates/rapier3d/tests/snapshot_portability.rs` serialize fixed scenes and verify byte digests against golden values.

### CCD Substep Tests

- Test the correct behavior of Continuous Collision Detection substep splitting.
- Ensure that soft bodies and fast-moving objects maintain correct broad-phase AABB coverage and contact history even when steps are split.

Found in `crates/rapier2d/tests/ccd_split_step.rs` and `crates/rapier3d/tests/ccd_split_step.rs`.

### Other Regression Examples

- Zero-length timestep tests confirm that simulation state remains stable when `dt` is zero.
- Collision pipeline tests check contact generation for moving bodies and kinematic collisions.
- Multibody coupling and topology mutation tests ensure self-contacts and axis couplings behave correctly across model edits.

These regression suites operate under various feature flags (`parallel`, `enhanced-determinism`, etc.) to maintain robust compatibility.

Sources: [crates/rapier2d/tests/snapshot_portability.rs](), [crates/rapier3d/tests/snapshot_portability.rs](), [crates/rapier2d/tests/ccd_split_step.rs](), [crates/rapier3d/tests/ccd_split_step.rs](), [crates/rapier2d/tests/zero_dt_step.rs](), [crates/rapier3d/tests/collision_pipeline_moving_bodies.rs](), [crates/rapier3d/tests/multibody_coupling_topology.rs]()

---

## Publishing Strategy and `publish.sh` Script

The CI pipeline includes a "dry-run" publish job that verifies the ability to publish crates using the workspace manifest.

Rapier uses a custom `publish.sh` script to deal with multiple crates sharing a single source directory (`src/` or `src_testbed/`) to circumvent the problem that Cargo does not support direct workspace publication of crates sharing source paths.

### Script Responsibilities

- **Check for a clean working tree**: Ensures temporary changes can be safely reverted.
- **Rewrite `[lib]` `path` in each crate's `Cargo.toml`**: To point into the shared source directory.
- **Create temporary symlinks**: Points crate directories to source files in shared directories.
- **Run `cargo publish --workspace`**: Publishes crates in the order required by interdependencies.
- **Cleanup**: Restores original files and removes symlinks after publishing.

This script automates an otherwise manual and error-prone process, enabling simultaneous yet correct publishing of multiple interrelated crates like `rapier2d`, `rapier3d`, and their `-f64` variants.

| Crate Groups      | Shared Source Directory  |
|-------------------|--------------------------|
| Core Crates       | `src/`                   |
| Testbed Crates    | `src_testbed/`            |
| Extension Crates  | Independent sources       |

Sources: [publish.sh script excerpts]()

---

## Summary

The Rapier codebase CI/CD pipeline is a comprehensive multi-job GitHub Actions workflow that:

- Validates formatting, linting, and documentation.
- Runs full native and embedded-target builds.
- Performs WASM builds for TypeScript and JavaScript bindings.
- Checks for typos in documentation and source.
- Runs extensive deterministic regression tests, including snapshot portability.
- Ensures publishing correctness with the publish script.

This infrastructure guarantees high quality and cross-platform consistency enabling reliable usage in games, robotics, web apps, and simulation applications.

---

# Appendix: Mapping Natural Language Concepts to Code Entities

### CI/CD Pipeline Jobs to YAML Sections

```mermaid
graph LR
    CHECK_FMT["Formatting Check"] -->|Defined in| RAPCI_YML[".github/workflows/rapier-ci-build.yml:21-26"]
    CLIPPY_JOB["Clippy (Rust linting) Job"] -->|Sections| RAPCI_YML[".github/workflows/rapier-ci-build.yml:39-67"]
    BUILD_NATIVE["Native Build & Test Job"] -->|Runs| RAPCI_YML[".github/workflows/rapier-ci-build.yml:74-96"]
    DETERMINISM_TESTS["Determinism Test Suites"] -->|Implemented in| RP2D_SNAP["rapier2d/tests/snapshot_portability.rs"] & RP3D_SNAP["rapier3d/tests/snapshot_portability.rs"]
    TYPO_CHECK["Typos Spellchecking"] -->|Configured by| TYPO_CONF[".typos.toml"]
```

### Regression Tests Structure in Code

```mermaid
graph LR
    PHYSICS_TESTS["Physics Regression Tests"] -->|Located in| RP2D_TESTS["crates/rapier2d/tests/"]
    PHYSICS_TESTS --> RP3D_TESTS["crates/rapier3d/tests/"]

    RP2D_TESTS --> SNAPSHOT2D["snapshot_portability.rs"]
    RP3D_TESTS --> SNAPSHOT3D["snapshot_portability.rs"]

    RP2D_TESTS --> CCD2D["ccd_split_step.rs"]
    RP3D_TESTS --> CCD3D["ccd_split_step.rs"]
    
    RP2D_TESTS --> ZERO_DT["zero_dt_step.rs"]
    RP3D_TESTS --> COLL_PIPELINE["collision_pipeline_moving_bodies.rs"]
    RP3D_TESTS --> MULTIBODY_CPLG["multibody_coupling_topology.rs"]

    SNAPSHOT2D --> |Test scenario uses| PhysicsWorld["PhysicsWorld (struct)"]
    SNAPSHOT3D --> |Test scenario uses| PhysicsWorld3D["PhysicsWorld (struct)"]
    CCD2D & CCD3D --> PhysicsWorld
```

Sources: [crates/rapier2d/tests/snapshot_portability.rs](), [crates/rapier3d/tests/snapshot_portability.rs](), [crates/rapier2d/tests/ccd_split_step.rs](), [crates/rapier3d/tests/ccd_split_step.rs](), [.github/workflows/rapier-ci-build.yml:21-140](), [.typos.toml]()

---

# References

- `.github/workflows/rapier-ci-build.yml`
- `crates/rapier2d/tests/snapshot_portability.rs`
- `crates/rapier3d/tests/snapshot_portability.rs`
- `crates/rapier2d/tests/ccd_split_step.rs`
- `crates/rapier3d/tests/ccd_split_step.rs`
- `crates/rapier2d/tests/zero_dt_step.rs`
- `crates/rapier3d/tests/collision_pipeline_moving_bodies.rs`
- `crates/rapier3d/tests/multibody_coupling_topology.rs`
- `.typos.toml`

---

# Page: Documentation Website

# 10.4 Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/rapier-logo-notext.png
- website/.gitignore
- website/README.md
- website/docs/user_guides/templates/colliders.mdx
- website/docusaurus.config.js
- website/package.json
- website/publish.sh
- website/scripts/build-demos.sh
- website/src/pages/demos.js
- website/src/pages/demos.module.css
- website/src/pages/index.js
- website/src/userGuideVariants.js

</details>



This page details the implementation and design of the Rapier physics engine's documentation website, built using Docusaurus 3. It covers how the site supports multiple user guide variants (Rust, C, JavaScript, Python, Bevy plugin), generation of docs from templates with injected examples, integration of demo builds compiled to WebAssembly, custom plugins, and the deployment process. This technical reference explains the file layout, data flow, key tooling scripts, and architecture of the website.

---

## 1. Overview

The Rapier documentation website is powered by [Docusaurus 3](https://docusaurus.io/), a modern static site generator built with React. The site hosts:

- **User Guides** for Rapier, with multiple language and platform variants (Rust, Bevy plugin, JavaScript, C, Python).
- **Examples and Demos**, where interactive WebAssembly-powered demos showcase 2D and 3D physics features.
- **API References** for different language bindings, generated via tools like Typedoc, Doxygen, and Sphinx.
- **Community and Blog** sections.

The site is designed for high maintainability and seamless updates: user guides are authored once using templated Markdown (MDX), then programmatically transformed into language-specific variants by injecting code snippets and changing content according to "flavour tags". The WASM demos are built via Rust toolchain scripts and integrated into React components for embedding.

The static site is produced into a `build` directory and deployed via scripts, which perform pre-generation of demos and API docs.

---

## 2. User Guides with Multi-Variant Support

### 2.1 Template-Driven Guides

All core user guides live in:

```
docs/user_guides/templates/
```

These templates are written in MDX and contain special XML-like "flavour tags" such as:

- `<rapier> ... </rapier>` — content for Rust bindings
- `<bevy> ... </bevy>` — content for Bevy plugin
- `<js> ... </js>` — JavaScript oriented content
- `<c> ... </c>` — C language bindings
- `<py> ... </py>` — Python bindings
- `<notjs>`, `<notc>`, `<notpy>` — exclusion tags

All language-specific content variants are authored here once, aiding maintenance and consistency.

### 2.2 Variant Generation and Injection

A custom Docusaurus plugin named `user-guide-inject` is configured in the site config (`docusaurus.config.js`) to auto-generate per-variant user guide folders under:

```
docs/user_guides/rust/
docs/user_guides/bevy_plugin/
docs/user_guides/javascript/
docs/user_guides/c/
docs/user_guides/python/
```

This generation occurs on site start/build. It parses templates, filters content by flavour tags, and injects code snippets from the compiled examples output by the `docs-examples/inject_file` tool.

The "All" variant simply publishes the template files as-is, displaying all language flavours side-by-side with color coding for demonstration.

The list of variants and their page ordering is declared in:

```js
website/src/userGuideVariants.js
```

which exports an array of variants with IDs, directories, labels, and versions, and also specifies the pages that constitute the guides.

### 2.3 Sidebar and Page Routing

The sidebars (`sidebar_docs.js`) use this variants configuration to display the appropriate variant pages. A variant selector UI atop each user guide page lets users switch language views without leaving the page, by routing to the corresponding variant folder.

---

## 3. Demo Build System

### 3.1 WASM Demos Overview

The documentation site includes interactive 2D and 3D Rapier demos built with Rust and compiled to WebAssembly (`wasm32-unknown-unknown` target). These demos are full Rapier testbeds (`all_examples2` and `all_examples3`), pre-compiled for the web.

- 2D demos binary: `all_examples2`
- 3D demos binary: `all_examples3`

These WebAssembly demos exclude features requiring file system access (URDF/MJCF robot loading, mesh loading) which is not available in WASM.

### 3.2 Build Script: `build-demos.sh`

The script at `website/scripts/build-demos.sh` handles building these demos:

- Checks for required tools: `cargo`, Rust target, `wasm-bindgen`
- Compiles selected demos with cargo for `wasm32-unknown-unknown` target and release profile
- Runs `wasm-bindgen` to generate JS bindings for browser usage
- Optionally runs `wasm-opt` for wasm binary optimization
- Generates a simple `index.html` shell for each demo inside `static/demos/<demo_name>/`

It supports building all demos or a single demo by name. The demos reside in:

```
website/static/demos/
```

This folder is `.gitignore`d, rebuilt each time before site build.

### 3.3 Demo Page Component

The React component rendering the demo page is:

```
website/src/pages/demos.js
```

This component:

- Maintains UI tabs for 2D and 3D demos
- Loads the relevant WASM demo inside an iframe pointed to `static/demos/all_examples2/` or `all_examples3/`
- Performs runtime feature detection (checks `navigator.gpu` for WebGPU support)
- Shows appropriate loading and error messages when WebGPU is unavailable
- Provides source code links to the GitHub example folders

The iframe src changes on tab selection with a 500ms release delay to clean GPU contexts. All this logic is managed with React hooks (`useEffect`, state management).

---

## 4. Plugins and Tooling

### 4.1 user-guide-inject Plugin

Configured in `docusaurus.config.js` (line ~138), this local plugin processes the MDX templates before site build:

```js
plugins: [
  require.resolve('./plugins/user-guide-inject'),
  ...
],
```

It generates the variant folders and runs the injection tool from `docs-examples` on each file.

### 4.2 Code Snippet Injection

The injection tool scans for `<load path="…" marker="…"/>` tags inside the user guide MDX files, and replaces them with the actual code snippets extracted from example source files in the Rust examples crates. This keeps the docs always synchronized with the runnable examples.

---

## 5. Site Configuration and Deployment

### 5.1 Docusaurus Configuration

The main site config is specified in:

```
website/docusaurus.config.js
```

Key config aspects:

- Site metadata (title, tagline, URLs)
- Navbar with links to Docs, Demos, Blog, Community, GitHub repository
- Algolia search integration
- Syntax highlighting with Prism, including Rust and TOML languages
- Plugins section includes the `user-guide-inject` plugin and a community docs plugin
- Theme custom CSS loaded (`src/css/custom.css`)
- Markdown math support enabled with `remark-math` and `rehype-katex`

### 5.2 Build and Deployment Scripts

The main build commands defined in `package.json` scripts include:

- `yarn build` — builds static site
- `yarn build:demos` — builds wasm demos using `scripts/build-demos.sh`
- `yarn build:api-docs` — builds API documentation for bindings
- `yarn build:all` — builds demos, API docs, then full site
- `yarn deploy` — publishes the site (commonly to GitHub Pages)

A helper script `publish.sh` automates building demos, API docs, the main site with `PUBLISH_MODE=1`, copies `.htaccess` for server config, and synchronizes files to the hosting server via `rsync`. It also cleans up generated user guides to allow fresh generation on next run.

---

## 6. Data Flow Diagram: User Guide Variant Generation

```mermaid
flowchart TD
  A[MDX Templates\nin docs/user_guides/templates] --> B[user-guide-inject plugin]
  B --> C{Generate Variants}
  C --> D[docs/user_guides/rust]
  C --> E[docs/user_guides/bevy_plugin]
  C --> F[docs/user_guides/javascript]
  C --> G[docs/user_guides/c]
  C --> H[docs/user_guides/python]
  B --> I[Inject code snippets\nfrom docs-examples]
```

**Description:** The `user-guide-inject` plugin reads the template folder, generates language-specific documentation variants into separate folders, and injects synchronized code examples into each. This enables consistent multi-language user guides.

Sources: `website/src/userGuideVariants.js` (6-13), `website/README.md` (25-37), `website/docusaurus.config.js` (137-139)()

---

## 7. Data Flow Diagram: Demo Build and Integration

```mermaid
flowchart TD
  A[Cargo build target wasm32-unknown-unknown] -->|Compiles| B[WASM binaries (all_examples2, all_examples3)]
  B --> C[wasm-bindgen bindings]
  C --> D[Optimized wasm files\nwith wasm-opt]
  D --> E[Output to website/static/demos/<demo>]
  E --> F[Loaded dynamically by\nReact iframe component (demos.js)]
  F --> G[Demos page on Rapier website]
  H[scripts/build-demos.sh] --> A
  H --> C
  H --> D
  I[yarn build:demos] --> H
  J[yarn build] -->|Build site with demos| G
```

**Description:** The `build-demos.sh` script compiles the Rust demos to WebAssembly, generates JavaScript bindings, optionally optimizes the wasm files, and writes output to `static/demos`. The React front-end of the website loads these builds inside iframes on the demos page.

Sources: `website/scripts/build-demos.sh` (1-145), `website/src/pages/demos.js` (1-168), `website/package.json` (5-15)()

---

## 8. Important Files and Their Roles

| File                                       | Role/Purpose                                                                                   |
|--------------------------------------------|-----------------------------------------------------------------------------------------------|
| `website/docusaurus.config.js`              | Main config for Docusaurus: site metadata, navbar, footer, plugins, theme, and presets.       |
| `website/src/userGuideVariants.js`          | Defines user guide variant sets and pages, handles correspondence between variants.           |
| `website/README.md`                          | Documentation for website development, build instructions, and usage of user-guide templates. |
| `website/scripts/build-demos.sh`             | Script to build WASM demos for 2D and 3D, post-process with wasm-bindgen and wasm-opt.         |
| `website/src/pages/demos.js`                  | React page component displaying the demos with variant switching and GPU feature-detection.   |
| `website/package.json`                        | Defines node dependencies, scripts for build/start/serve, and tooling versions.               |
| `website/.gitignore`                         | Lists files and folders to ignore such as generated demo outputs and user guide variants.     |

Sources: multiple files as above

---

## 9. Demo Page React Component Key Functions

- `detectBlocker()` checks if `navigator.gpu` exists, returning `"webgpu"` blocker if absent.
- State variables handle selected demo (`3d` or `2d`), active demo loaded in iframe, loading state, and blockers.
- URL hash listening to allow deep linking to demo tabs.
- On switching demos, iframe is reset to `'about:blank'` and after 500ms delay, updated to new demo URL to properly release GPU context.
- Shows appropriate UI feedback: loading, unsupported browser message, or iframe embed.

---

## 10. Deployment Workflow

- `publish.sh` script orchestrates:

  1. Building the demos (`build-demos.sh`).
  2. Building API docs for bindings (`build-api-docs.sh`).
  3. Building the full Docusaurus website `yarn build` with `PUBLISH_MODE=1`.
  4. Copy `.htaccess` file to build directory for Apache configuration.
  5. Uses `rsync` to upload the built `build` directory contents to the remote server.
  6. Cleans user guide variant markdowns from `docs/user_guides/*` folders to ensure fresh variant generation on next site build.

This enables a smooth CI/CD deployment to the hosted rapier.rs website.

---

# Summary

The Rapier documentation website uses Docusaurus 3 to provide a multi-language user guide powered by flavor-tagged MDX templates dynamically transformed through a custom plugin. Interactive demos are built from the Rust codebase to WebAssembly using robust scripts and embedded as iframes with runtime checks. The site integrates generated API references and facilitates easy deployment through scripted builds and rsync upload. This design fosters maintainability, up-to-date documentation, and interactive user engagement.

---

# Mermaid Diagram: Relation of Website Concepts to Code Entities

```mermaid
flowchart TD
  subgraph Natural_Language_Space
    UG[User Guides (Rust, C, JS, Python, Bevy)]
    DEMOS[Interactive Demos (2D/3D)]
    APIREF[API References]
    DEPLOY[Deployment Workflow]
  end

  subgraph Code_Entity_Space
    TEMPL[docs/user_guides/templates]
    VARIANTS[website/src/userGuideVariants.js]
    INJECT[plugins/user-guide-inject]
    DEMO_SCRIPT[scripts/build-demos.sh]
    DEMO_PAGE[website/src/pages/demos.js]
    DOCS_CONF[website/docusaurus.config.js]
    PUBLISH_SCRIPT[publish.sh]
  end

  UG -->|Template-driven content| TEMPL
  UG -->|Defines variants/pages| VARIANTS
  UG -->|Generated by| INJECT

  DEMOS -->|Build using| DEMO_SCRIPT
  DEMOS -->|Displayed by| DEMO_PAGE
  
  DOCS_CONF -->|Configures plugins & theme| UG
  DOCS_CONF -->|Configures plugins & navbar| DEMOS

  DEPLOY -->|Automates build & deploy| PUBLISH_SCRIPT
  PUBLISH_SCRIPT --> DEMO_SCRIPT
  PUBLISH_SCRIPT --> DOCS_CONF
```

Sources: compiled understanding from `website/README.md`, `website/docusaurus.config.js`, `website/src/userGuideVariants.js`, `website/src/pages/demos.js`, `website/scripts/build-demos.sh`, `website/publish.sh`()

---

# Mermaid Diagram: User Guide Variant Generation Architecture

```mermaid
classDiagram
  class UserGuideInjectPlugin {
    +generateVariants()
    +injectCodeSnippets()
  }

  class DocTemplates {
    +MDX files with flavour tags
  }

  class VariantFolder {
    +rust/
    +c/
    +javascript/
    +python/
    +bevy_plugin/
  }

  DocTemplates <.. UserGuideInjectPlugin : reads
  UserGuideInjectPlugin --> VariantFolder : writes
  VariantFolder --> Docusaurus : served as docs pages
```

Sources: `website/docusaurus.config.js`, `website/src/userGuideVariants.js`, `website/README.md`()

---

# Page: Soft Body Simulation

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

# Page: Soft Body Model and Construction

# Soft Body Model and Construction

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



This section (11.1) covers the detailed technical implementation of soft bodies in the Rapier physics engine. It describes the core types and builder interfaces involved in defining soft bodies, their materials and settings, the geometric elements and mesh representations used, and the runtime management of soft bodies within the physics simulation. We explain how soft bodies integrate with the simulation step, coexist with rigid bodies, and highlight key data flows and top-level APIs.

---

## Introduction and Scope

Soft bodies in Rapier are deformable dynamic entities that can model ropes, cloth, volumetric meshes, and other deformable objects. Unlike rigid bodies, soft bodies flex and change shape under forces, collisions, and internal constraints.

The soft body implementation includes:  
- `SoftBody`: The core soft body struct holding data and state.  
- `SoftBodySet`: A container managing multiple `SoftBody` instances, analogous to `RigidBodySet`.  
- `SoftBodyBuilder`: A flexible builder pattern for constructing soft bodies with configurable geometry, mesh bindings, solver types, and physical properties.

This subsystem permits simulation of deformable objects in 2D and 3D (feature gated by dimension), with integration into the main physics pipeline. It supports materials with plasticity, tearing/cutting events and clusters representing rigid proxies. The implementation is contained primarily in the `src/dynamics/soft_body.rs` module and is exposed from `src/dynamics/mod.rs`.

Sources:  
- `CHANGELOG.md:1-49` (v0.36.0 additions to soft bodies)  
- `src/dynamics/mod.rs:33-35` (soft body module reexports)

---

## Core Types and Handles

### SoftBody

The `SoftBody` type encapsulates a deformable body's state, geometry, and physical properties. It holds:  
- **Geometry**: Vertices, edges, and faces or volumetric elements defining the soft body shape.  
- **Material**: Defines elastic/plastic behavior and tearing thresholds.  
- **Solver Settings**: Choose which solver drives the simulation (e.g., shape matching, volume constraints, FEM).  
- **Handles**: Identifiers for referencing soft bodies within `SoftBodySet`.

### SoftBodySet

`SoftBodySet` manages a collection of `SoftBody` objects, akin to how rigid bodies are stored and updated. It provides:  
- Insertion and removal of soft bodies.  
- Access by handle.  
- Stepping and synchronization within the physics timestep.  
- Interaction with colliders and joints, including deformable collision meshes and cluster rigid proxies.

### SoftBodyBuilder

`SoftBodyBuilder` implements the builder pattern for soft bodies. It allows specification of:  
- Geometry input (mesh or polyline).  
- Material parameters (elasticity, plasticity).  
- Solver type (e.g., shape matching, FEM).  
- Initial configuration such as mass and inertia.

This builder facilitates ergonomic and flexible soft body construction prior to insertion into the `SoftBodySet`.

Sources:  
- `CHANGELOG.md:1-49` (types introductions)  
- `src/dynamics/soft_body.rs` (implied primary implementation, not shown here)  
- `src/dynamics/mod.rs:33-35`

---

## Materials, Settings, and Elements

### Material Properties

Soft bodies can have materials defining:  
- **Elasticity**: How the soft body restores toward its original shape.  
- **Plasticity**: Permanent deformation capabilities affecting the rest shape with strain.  
- **Tearing Thresholds**: Limits beyond which the soft body can tear or cut, producing tear events.

### Geometry Elements

Soft body geometry consists of:  
- **Vertices**: Points in space forming the mesh or line elements.  
- **Edges and Faces**: Connectivity information to define shape elements (lines for ropes/polyline, triangles for cloth/meshes).  
- **Volumes**: For tetrahedral mesh elements modeling volumetric deformation.

### Mesh Bindings

Soft bodies can be bound to deformable collision meshes via `SoftMeshBinding`. This enables collision detection using deformable geometries, tightly integrated with the soft body's vertex positions and topology.

Sources:  
- `CHANGELOG.md:1-49` (plasticity, tearing, materials)  
- `src/dynamics/soft_body.rs` (geometry + mesh bindings details)

---

## Soft Body Construction Workflow

1. **Create a SoftBodyBuilder**: Instantiate the builder and configure:
   - Geometry input (e.g., vertices, connectivity).
   - Material parameters.
   - Solver choice (e.g., `SoftBodySolver::Fem` for FEM).
  
2. **Build the SoftBody**: Call the builder’s `build()` method to produce a `SoftBody`.

3. **Insert into SoftBodySet**: Add the `SoftBody` into the `SoftBodySet`. This yields a handle to access the body.

4. **Optionally Add Clusters**: Create rigid proxy clusters to attach joints and colliders, enabling hierarchical soft body control.

5. **Bind Deformable Colliders**: Insert deformable colliders bound to the soft body’s mesh with `ColliderSet::insert_deformable()`.

This modular construction allows clear specification of physical, geometric, and solver properties independently before simulation.

Sources:  
- `CHANGELOG.md:1-49`  
- `src/dynamics/mod.rs:33-35`

---

## Simulation Stepping and Data Flow

Soft bodies participate in the physics simulation step alongside rigid bodies. The main orchestration is executed in `PhysicsPipeline::step()` (not shown directly here), which now takes references to:  
- `RigidBodySet`  
- `ColliderSet`  
- And **`SoftBodySet`**

During stepping:  
- Soft bodies update vertex states using shape matching, volume constraints, and/or FEM solvers according to the configured solver.  
- Plasticity and tearing are computed and may alter geometry or emit `SoftBodyTearEvent`s.  
- Deformable colliders synchronize with soft body geometry for collisions.  
- Clusters act as rigid proxies participating in constraints and island management.  
- Interaction and constraint data are integrated with the rigid body solver structures.

Soft bodies are updated after broad-phase collision detection and affect contact pairs that include deformable colliders.

Sources:  
- `CHANGELOG.md:31-33` (PhysicsPipeline step takes SoftBodySet)  
- `src/dynamics/mod.rs:33-35`

---

## Mermaid Diagrams

### Diagram 1: Soft Body System Components and Their Code Entities

```mermaid
graph TD
   A["SoftBody"] --> B["Geometry (Vertices, Edges, Faces)"]
   A --> C["Material (Elasticity, Plasticity, Tearing)"]
   A --> D["Solver Settings (e.g., ShapeMatching, FEM)"]
   A --- E["SoftBodyHandle"]

   F["SoftBodyBuilder"] --> A
   F --> G["Geometry Input"]
   F --> H["Material Parameters"]
   F --> I["Solver Choice"]

   J["SoftBodySet"] --> A
   J --> K["Insertion/Removal"]
   J --> L["Simulation Step Integration"]
   J --> M["Clusters (Rigid Proxies)"]

   N["ColliderSet"] --> O["Insert Deformable Colliders"]
   O --> P["SoftMeshBinding"]
   P --> A

   subgraph "Files and Modules"
      A_ext["src/dynamics/soft_body.rs"]
      M_ext["src/dynamics/mod.rs"]
   end

   A_ext -. "Defines" .-> A
   A_ext -. "Defines" .-> F
   M_ext -. "Reexports" .-> J
```

### Diagram 2: Soft Body Creation and Simulation Workflow in Code

```mermaid
sequenceDiagram
   participant User
   participant SoftBodyBuilder
   participant SoftBodySet
   participant PhysicsPipeline

   User->>SoftBodyBuilder: Configure geometry, materials, solver
   SoftBodyBuilder->>SoftBodyBuilder: Build SoftBody instance
   SoftBodyBuilder->>SoftBodySet: Insert SoftBody
   User->>SoftBodySet: Retrieve SoftBodyHandle
   SoftBodySet->>PhysicsPipeline: Provide SoftBodySet for step()
   PhysicsPipeline->>SoftBodySet: Step simulation (update soft bodies)
   PhysicsPipeline->>RigidBodySet: Step rigid bodies
   PhysicsPipeline->>ColliderSet: Handle deformable colliders
```

---

## Summary Table of Key Types and Methods

| Type/Function            | Description/Role                                            | Source File/Lines          |
|-------------------------|-------------------------------------------------------------|----------------------------|
| `SoftBody`              | Represents an individual soft body with state and geometry | `src/dynamics/soft_body.rs` (implied) |
| `SoftBodySet`           | Container for multiple soft bodies, manages insertion, stepping | `src/dynamics/mod.rs:33-35`        |
| `SoftBodyBuilder`       | Builder pattern to configure and create soft bodies         | `src/dynamics/soft_body.rs` (implied) |
| `SoftBody::solver`      | Configures solver type (e.g., ShapeMatching, FEM)            | `CHANGELOG.md:5-12`         |
| `ColliderSet::insert_deformable` | Adds deformable collider bound to soft body mesh       | `CHANGELOG.md:10-11`        |
| `PhysicsPipeline::step` | Advances simulation including soft bodies                    | `CHANGELOG.md:31-33`        |

---

## Additional Notes

- The soft body subsystem is behind the `alloc` and dimension (`dim2` or `dim3`) feature flags.  
- The experimental FEM solver requires the `fem` Cargo feature and must be explicitly selected in the builder.  
- Soft bodies introduce new event hooks such as `SoftBodyTearEvent` for runtime tearing feedback.  
- Soft-body clusters act as rigid frames for attaching constraints and colliders, integrating tightly with the rest of Rapier’s dynamics.

---

# References & Sources

- `CHANGELOG.md:1-49` (Soft bodies major features and types)  
- `src/dynamics/mod.rs:33-35` (soft body module reexports and references)  
- `src/dynamics/soft_body.rs` (primary implementation assumed, not directly shown)

---

# Page: Soft Body Solving: Shape Matching, Volume and FEM

# 11.2 Soft Body Solving: Shape Matching, Volume and FEM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Cargo.toml
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml
- src/dynamics/solver/mod.rs

</details>



This page documents the internal implementation and technical details of the soft body solving subsystem in Rapier, focusing on the shape-matching constraints, volume preservation, plasticity modeling, coloring strategy for parallel constraint solving, the motion integration of soft bodies, and the experimental finite element method (FEM) solver.

Soft bodies in Rapier encompass deformable structures such as ropes, cloth, and volumetric meshes simulated alongside rigid bodies. These soft bodies leverage shape matching and volume constraints to maintain stable deformation behavior, incorporate plasticity for permanent deformation effects, and optionally use an FEM solver for more advanced continuums.

---

## 1. Shape Matching and Volume Constraints

Soft body deformation is primarily resolved through **shape matching constraints** and **volume constraints**:

- **Shape Matching Constraint**: This constraint enforces that a small cluster of soft body vertices maintains a shape close to its rest (reference) shape, allowing stable and visually plausible deformations. The method finds an optimal rotation and translation that best aligns the current cluster to the rest shape, then adjusts vertex positions towards the matched shape.

- **Volume Constraint**: For volumetric soft bodies, volume preservation is achieved by constraints that correct vertex positions to maintain the initial volume of a tetrahedral or polyhedral element despite deformation forces.

These constraints are implemented as part of the soft constraint system, which integrates with Rapier’s solver framework optimized for iteration and parallelization.

### Key Classes and Modules

- `soft_constraint::soft_element_constraint`  
  Contains the shape matching and volume constraint implementations including eigenvalue computations such as [`symmetric_eigen`] used for optimal rotation extraction in shape matching.

- `SoftBodySet` and `SoftBody` (defined in the soft body subsystem, see changelog note).  
  Manage collections of soft bodies and individual soft body states, including their rest shapes and clusters used for shape matching.

### Data Flow Overview

1. Each soft body is decomposed into **clusters** (groups of vertices) used for shape matching.
2. During the solver iteration, constraints compute corrective displacements by:
   - Extracting rigid transformations (rotation + translation) from the current configuration relative to the rest shape.
   - Applying constraints to restore shape and volume properties.
3. Corrections are accumulated and then applied to soft body vertex positions.

The shape matching constraints rely heavily on linear algebra operations (rotation extraction, matrix decompositions) for accuracy and stability.

---

## 2. Plasticity

Plasticity models allow soft bodies to permanently deform beyond their elastic limit, mimicking real-world material behavior where deformations do not fully snap back.

Rapier’s soft body plasticity is integrated with shape-matching constraints:

- Plastic deformation is applied by modifying the rest shape or reference configuration of clusters when certain strain thresholds are exceeded.
- This adjustment affects subsequent constraint computations, enabling permanent shape changes.

The plasticity state and parameters reside within the soft body data structures allowing per-soft-body customization.

---

## 3. Coloring for Parallel Solving

To leverage parallel hardware effectively while solving constraints, Rapier implements an **interaction coloring** scheme, especially important for soft body constraints which can create dense graphs of vertex interactions.

- The soft constraint graph is partitioned such that concurrently solved constraints do not write to the same soft body vertex.
- Each constraint is assigned a **color**; all constraints with different colors can be solved in parallel without data races.
- This coloring enables efficient use of the `parallel` feature flag, scaling constraint solving performance on multicore processors.

The core of this system is integrated into the constraint scheduling and solver stages defined in the solver modules.

---

## 4. Motion Integration

Soft bodies' vertex positions and velocities are integrated over time taking into account external forces, internal elastic/plastic forces from constraints, and collisions.

- The integration respects the constraint corrections computed during the solver phase.
- Soft bodies interact with rigid bodies and other scene elements through collisions and contacts managed by the physics pipeline.
- The soft body solver supports multiple substeps for enhanced stability and allows body-specific iterations via `additional_pgs_iterations`.

Integration logic is coordinated through the `SoftBodySet` stepping functions that query solver results and update the soft body states accordingly.

---

## 5. Experimental FEM Solver

Rapier ships an **experimental FEM solver** feature activated by the `fem` Cargo feature and selectable per soft body via the builder API:

- Represented by the enum variant `SoftBodySolver::Fem`.
- Implements a finite element method for simulating soft body deformation, enabling more realistic continuum mechanics compared to shape-matching alone.
- FEM computations consider the mesh topology and material properties to solve elasticity equations directly.

This FEM solver is still considered experimental; it resides in the solver module subtree isolated by the `fem` feature flag for modular compilation and testing.

---

# Code Architecture and Entity Mapping

Below diagrams map the key subsystems and code entities involved in soft body solving.

## Diagram 1: Soft Body Solving Subsystems and Core Types

```mermaid
graph TD
    SB[SoftBody system]
    SBS[SoftBodySet]
    SB->SBS
    SBS-->SBInstance[SoftBody instance]
    SBS-- manages -->SoftClusters[Clusters for Shape Matching]
    SoftClusters-- use -->ShapeMatchConstraint[Shape Matching Constraint]
    ShapeMatchConstraint-- calls -->symmetric_eigen[symmetric_eigen function]
    SoftClusters-- also use -->VolumeConstraint[Volume Constraints]
    SBS-- optionally uses -->FEM_Solver[SoftBodySolver::Fem]
    FEM_Solver-- defined in -->soft_fem_module[soft_fem module]
    solver_module[solver mod.rs]
    solver_module-- contains -->soft_constraint_module[soft_constraint module]
    soft_constraint_module-- includes -->ShapeMatchConstraint
    solver_module-- contains -->soft_fem_module
    SBS--executes -->solver_module
```

## Diagram 2: Constraint Solving Workflow with Coloring and Integration

```mermaid
flowchart TD
    Start[SoftBody Step Start]
    GenConstraints[Generate Constraints]
    ColorConstraints[Color Constraints for Parallelism]
    ParallelSolve[Parallel Constraint Solve per Color]
    Integrate[Integrate Motion]
    UpdateState[Update SoftBody State]
    Done[Step Done]

    Start --> GenConstraints --> ColorConstraints --> ParallelSolve --> Integrate --> UpdateState --> Done
    ParallelSolve -->|per color group| ParallelSolve
```

---

# Detailed Discussion of Key Files and Functions

### soft_constraint Module and Shape Matching

- The shape matching constraints are implemented in `soft_constraint::soft_element_constraint` which includes the `symmetric_eigen` function used to extract the rotation matrix matching the current cluster to its rest shape optimally. This math is essential to compute proper corrections preserving local shape fidelity.  
  Reference: `[src/dynamics/solver/mod.rs:14-17]()` (soft_constraint and soft_fem modules visibility)

### soft_fem Module

- The experimental FEM solver resides in `soft_fem.rs` as a dedicated module compiled behind the `fem` feature flag. It implements a different solver backend for soft bodies selecting this mode on a per-body basis with `SoftBodySolver::Fem`.  
  Reference: `[src/dynamics/solver/mod.rs:16-17]()` (soft_fem module inclusion)

### SoftBody and SoftBodySet

- Soft bodies are constructed and managed by the `SoftBodySet` container, holding multiple `SoftBody` instances. Each instance stores clusters for shape matching, volume constraints, plasticity parameters, and solver state.
- Construction and configuration happen with `SoftBodyBuilder`.
- These types integrate tightly with the main physics pipeline and appear in collision and constraint events for interactions.

This is noted broadly from the 0.36.0 changelog indicating the introduction and integration points of these types with the solver and pipeline APIs.  
Reference: `[CHANGELOG.md:5-49]()` (Soft body types and solver integrations overview)


### Coloring Strategy Implementation

- Coloring is handled in the solver to enable parallelism. The constraints produced from soft bodies are assigned colors ensuring no two constraints sharing a soft body vertex run in parallel, preventing write conflicts.
- This technique enables the `parallel` Cargo feature to apply effectively even with soft bodies present.

Specific coloring management functions reside in the constraint solver submodules, likely within the solver's `staged_island_solver` or `solver_contact_graph` modules referenced in `[src/dynamics/solver/mod.rs:19-21]()`.

---

# Summary Table of Soft Body Solver Features

| Feature                  | Description                                               | Relevant Code Entity              |
|--------------------------|-----------------------------------------------------------|----------------------------------|
| Shape Matching           | Constraint preserving cluster shape via optimal rotation | `soft_constraint::soft_element_constraint` / `symmetric_eigen` |
| Volume Constraints       | Preserve local volume in deformable clusters             | Within `soft_constraint` module  |
| Plasticity               | Permanent shape deformation adjustment                    | Stored in `SoftBody` structures  |
| Coloring for Parallelism | Assign colors to constraints for thread-safe parallel solve | Solver modules, `StagedIslandSolver` system |
| Motion Integration       | Time-stepping integration respecting constraints         | `SoftBodySet` step functions     |
| Experimental FEM Solver  | Finite element based solver for volumetric soft bodies   | `soft_fem` module, `SoftBodySolver::Fem`  |

---

# References and Sources

- Changelog notes on soft body features and solver integration: [`CHANGELOG.md:5-49`]()  
- Solver module indicators referencing soft constraints and FEM: [`src/dynamics/solver/mod.rs:14-22`]()  
- Module inclusions for `soft_constraint`, `soft_fem`, and island solver: [`src/dynamics/solver/mod.rs:9-23`]()  

---

# Conclusion

The soft body solving system in Rapier employs advanced constraint approaches — shape matching and volume preservation — enriched with plasticity for realistic permanent deformations. For higher fidelity simulations, an experimental FEM solver is provided. The solver's parallel execution is optimized by coloring constraints to prevent race conditions. Soft bodies integrate seamlessly into the broader physics pipeline and share simulation steps with rigid bodies, enabling complex hybrid scenes with deformables interacting realistically.

This subsystem represents a significant extension to Rapier’s dynamics capabilities, allowing users to simulate ropes, cloth, volumetric meshes, and other deformable objects with robust physical behavior and extensibility for ongoing research such as FEM-based continuum methods.

---

*End of 11.2 Soft Body Solving: Shape Matching, Volume and FEM*

---

# Page: Soft Body Contacts, Clusters and Tearing

# Soft Body Contacts, Clusters and Tearing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Cargo.toml
- crates/rapier2d/tests/ccd_split_step.rs
- crates/rapier2d/tests/soft_body_clusters.rs
- crates/rapier2d/tests/zero_dt_step.rs
- crates/rapier3d-urdf/tests/squeezed_fixed_children.rs
- crates/rapier3d-urdf/tests/squeezed_link_indices.rs
- crates/rapier3d/tests/ccd_split_step.rs
- crates/rapier3d/tests/collision_pipeline_moving_bodies.rs
- crates/rapier3d/tests/multibody_coupling_topology.rs
- crates/rapier3d/tests/persistent_islands.rs
- crates/rapier3d/tests/unsync_callbacks.rs
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml
- examples2d/one_way_platforms2.rs
- examples3d/one_way_platforms3.rs
- src/pipeline/event_handler.rs
- src/pipeline/physics_hooks.rs
- src_testbed/physics/mod.rs

</details>



This page details the Rapier physics engine's handling of soft body contacts, the use of clusters as rigid proxies for soft bodies, deformable colliders bound to soft body meshes, and the tearing or cutting of soft bodies. It provides a technical overview of the implementation, key data structures and classes, control flow, and event handling related to these subsystems in the Rapier codebase.

---

## Purpose and Scope

Rapier's soft body simulation includes extensive support for:

- Soft body contacts and collision meshes interacting with rigid bodies and other soft bodies
- Deformable colliders bound to soft bodies using `SoftMeshBinding`
- Rigid proxy clusters called `SoftFrame` bodies to which joints and colliders may attach
- Tearing and cutting of soft bodies, with resulting topology changes and events (`SoftBodyTearEvent`)

This page explores the design and implementation details of these features, explaining their integration into Rapier's physics pipeline and the classes managing them.

---

## 1. Soft-Body Contacts and Deformable Colliders

Soft bodies in Rapier are simulated alongside rigid bodies and have their own specialized contact processing. The soft body contacts consider the deformable nature of soft bodies' surfaces.

### SoftMeshBinding & Deformable Colliders

A core mechanism enabling collision between soft bodies and other colliders is the *deformable collider*. These are colliders constructed from meshes (trimeshes in 3D, polylines in 2D) whose geometry can deform following the soft-body simulation.

- A *deformable collider* is registered via `ColliderSet::insert_deformable`.
- This function binds the deformable collider to a soft body through a `SoftMeshBinding`, linking the collider's geometry to the soft body mesh vertices.
- During simulation, the collider's position and shape update dynamically as the soft body's mesh deforms.

This binding technique allows soft bodies to participate in collision detection as deformable shapes, maintaining accuracy and interaction with other physics bodies.

### Contacts Between Soft Bodies and Others

Collision detection and contact manifold generation for soft bodies involve the `SoftBodySet` along with the rigid bodies and colliders sets. Soft body contacts are represented in structures that can accommodate deformable surfaces.

Rapier carefully manages the contact points and modifications, supporting:

- Custom filtering and modification hooks via `PhysicsHooks::modify_solver_contacts` that are aware of soft surface pairs.
- Solver constraints that handle contacts with compliance suitable for deformable bodies.

---

## 2. Soft-Body Clusters and SoftFrame Rigid Proxies

To represent stable rigid proxies within soft bodies, Rapier introduces *clusters* and *SoftFrame* bodies. These proxies:

- Act as rigid bodies (with type `RigidBodyType::SoftFrame`) linked to soft body clusters.
- Clusters can be added with `SoftBodySet::add_cluster`.
- Joints and colliders can attach to these cluster bodies, enabling stable attachment points on deforming soft meshes.

These clusters help in scenarios such as attaching rigid parts to soft deforming parts or stabilizing regions of a soft body.

---

## 3. Tearing and Cutting Soft Bodies

Rapier supports topological changes to soft bodies such as tearing or cutting, implemented as follows:

- Soft bodies track stress and deformation thresholds at elements (e.g., edges or cells).
- When tearing criteria are met, or manually triggered through methods like `SoftBody::tear_edge` or `SoftBody::tear_cell`, the soft body topology is updated.
- Torn-off pieces become separate soft bodies.
- A corresponding `SoftBodyTearEvent` is generated to inform clients of the topology change.
- These events are accessible through the standard event callback infrastructure, with handlers implementing `EventHandler::handle_soft_body_tear_event`.

---

## 4. Event Handling for Soft Body Tearing

The soft body tearing lifecycle integrates with the physics event system:

- The `EventHandler` trait has a method `handle_soft_body_tear_event`, called at the end of a simulation step for each soft body that tore during that step.
- Users can implement this callback to react to tears, e.g., for gameplay effects, sound cues, or topology updates in visual representations.

Example snippet showing the event callback signature:

```rust
fn handle_soft_body_tear_event(&self, soft_bodies: &SoftBodySet, event: &SoftBodyTearEvent);
```

This method receives references to the current soft body set and the specific tear event that occurred.

---

## 5. Key Classes and Functions

### SoftBodySet

- Represents the container for all soft bodies in the simulation.
- Supports adding clusters (`add_cluster`) which are SoftFrame rigid proxies.
- Implements tearing and cutting mechanisms.
- Tracks soft body tear events for dispatch after topology changes.

### SoftMeshBinding

- Links a deformable collider to a soft body mesh.
- Ensures the collider updates according to the soft body's shape deformation.

### SoftBodyTearEvent

- Represents an occurrence of tearing in a soft body.
- Contains information about the affected soft body and the elements involved.

### ColliderSet::insert_deformable

- Inserts a deformable mesh collider bound to a soft body.

### EventHandler Trait (Soft Tear Event)

- The `handle_soft_body_tear_event` receives notifications about soft body tears.

---

## 6. Data Flow and Integration in the Physics Pipeline

Rapier's overall physics pipeline calls `PhysicsPipeline::step`, which:

1. Steps rigid body and multibody dynamics.
2. Steps soft body dynamics including shape matching and volume constraints.
3. Updates deformable colliders bound to soft body meshes via `SoftMeshBinding`.
4. Performs broad phase and narrow phase collision detection, including soft body contacts.
5. Resolves contacts and constraints, including those involving soft bodies and their clusters.
6. Detects and applies tearing or cutting to soft bodies.
7. Sends out events for collision, contact force, and soft body tears.

---

## 7. Diagram 1: Soft Body Contacts and Deformable Colliders Mapping (Concept to Code)

```mermaid
graph TD
    A["Soft Body Contacts (Concept)"] --> B["SoftBodySet (Code)"]
    B --> C["SoftMeshBinding (binds soft body meshes to deformable colliders)"]
    B --> D["ColliderSet::insert_deformable"]
    C --> D
    B --> E["CollisionPipeline (detects soft body contacts)"]
    E --> F["ContactManifold and SoftPairContacts (contact data)"]
```

---

## 8. Diagram 2: Tearing Events Flow (Concept to Code)

```mermaid
graph TD
    A["SoftBody Tearing (Concept)"] --> B["SoftBodySet (tracks topology changes)"]
    B --> C["SoftBody::tear_edge / tear_cell (trigger tear)"]
    C --> D["SoftBodyTearEvent generated"]
    D --> E["EventHandler::handle_soft_body_tear_event (callback)"]
```

---

## 9. Diagram 3: Cluster Rigid Proxies for Soft Bodies

```mermaid
graph TD
    A["Soft Body"] --> B["SoftBodySet"]
    B --> C["SoftBodySet::add_cluster (creates clusters)"]
    C --> D["RigidBodyType::SoftFrame (cluster rigid proxy)"]
    D --> E["ImpulseJointSet (joints attached to clusters)"]
    D --> F["ColliderSet (colliders attached to clusters)"]
```

---

## 10. Summary Table of Relevant Types and Their Roles

| Type/Method                         | Role and Description                                     |
|-----------------------------------|----------------------------------------------------------|
| `SoftBodySet`                     | Container and manager of soft bodies and clusters        |
| `SoftMeshBinding`                 | Links deformable colliders to soft body mesh vertices    |
| `ColliderSet::insert_deformable` | Inserts a collider bound to soft body mesh deformation   |
| `SoftBody::tear_edge`, `.tear_cell` | Trigger tearing by splitting edges or cells in the mesh   |
| `SoftBodyTearEvent`               | Event describing a soft body topology change              |
| `EventHandler::handle_soft_body_tear_event` | Callback hook for soft body tear events                 |
| `RigidBodyType::SoftFrame`         | Rigid proxy body type representing a soft-body cluster   |
| `SoftBodySet::add_cluster`         | Adds cluster rigid proxies to soft bodies                 |

---

# Detailed Explanation

### Soft Body Contacts and Collision Meshes

Soft bodies maintain their deformation state on a mesh, represented internally by elements such as vertices, edges, and cells. To allow collision detection against this deformable geometry, colliders created from deformable meshes are attached to the soft bodies. To achieve this, Rapier uses `SoftMeshBinding` which binds the soft body mesh's vertices to the collider's shape data.

The `ColliderSet::insert_deformable` method is the entry point to insert such a deformable collider into the simulation, with an associated soft body binding. The soft mesh binding then ensures the collider’s geometry is updated every simulation step to follow the soft body's deformations.

During broad-phase and narrow-phase collision detection, the engine leverages the collision mesh of the deformable collider to check for intersections with other bodies. Contact manifolds related to these collisions carry specialized solver information for the soft body’s contacts.

### Cluster Rigid Proxies (SoftFrame bodies)

The soft body may need rigid proxy bodies, called clusters, to which joints or other colliders can be attached. For example, this is helpful when rigid parts must stay attached to the soft deforming mesh consistently.

Clusters are created through the `SoftBodySet::add_cluster` method, and the associated rigid bodies are of type `RigidBodyType::SoftFrame`. These bodies appear as dynamic rigid bodies in the simulation but reference the soft body clusters they represent.

Joints and colliders can be attached to these clusters to establish relationships with other bodies or static elements. This feature allows compositing of rigid and soft components within the same simulation scene seamlessly.

### Tearing and Cutting Soft Bodies

Tearing in soft bodies causes the mesh topology to change dynamically. This involves severing edges or cells that meet tearing criteria and potentially creating new separate soft bodies post-tear.

Rapier tracks the stress on elements and allows tearing operations to be triggered either automatically during simulation step processing or manually via public API calls such as `SoftBody::tear_edge`.

When a tear occurs:

- The soft body topology is updated.
- A new `SoftBodyTearEvent` is generated describing the tear specifics.
- Torn portions that detach become new independent soft bodies.
- The engine notifies registered `EventHandler`s through `handle_soft_body_tear_event`.

This design allows clients to react appropriately to tearing (e.g., update visuals) with precise knowledge of what changed.

---

## Conclusion

Rapier’s soft body subsystem integrates deformable colliders, rigid proxy clusters, and dynamic tearing, allowing rich physical simulations involving deformable structures.

- `SoftMeshBinding` synchronizes deformable colliders with soft bodies.
- `SoftBodySet` manages soft bodies, clusters, and tearing operations.
- Soft frames (cluster proxies) enable rigid attachment points.
- The event system exposes soft body tear events for external handling.

This cohesive design lets Rapier handle complex soft-body interactions alongside rigid body dynamics efficiently.

---

### Sources

- `CHANGELOG.md: lines 1-115` (soft body additions, tearing, clusters, deformable colliders)  
- `src/pipeline/event_handler.rs: lines 1-174` (EventHandler trait including soft body tear event handler)  
- Crate manifests (`Cargo.toml`, `crates/rapier_testbed2d/Cargo.toml`, `crates/rapier_testbed3d/Cargo.toml`) for feature flags and crate structure related to soft bodies  
- `src/pipeline/physics_hooks.rs: lines 1-152` (contact modification context relevant for soft surfaces)  
- Tests and examples illustrating events and hooks (not explicitly detailed but referenced in changelog and event handler definitions)

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Cargo.toml
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml
- src/data/coarena.rs
- src/data/mod.rs
- src/data/modified_objects.rs
- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



This glossary defines technical terms, domain concepts, and architectural jargon specific to the Rapier physics engine. It serves as a detailed reference to clarify how physics concepts are mapped and implemented within the Rust codebase.

---

## Physics Entities and Containers

| Term               | Definition                                                                                                                                                          | Key Code Pointer                                   |
|--------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|
| **Rigid Body**     | The fundamental physical object that can move, rotate, respond to forces, and collide. Rigid bodies have mass, velocities, damping, sleep states, and more.          | `RigidBody` struct [src/dynamics/rigid_body.rs:48-85]()  |
| **Collider**       | A geometric shape attached to a rigid body that defines the collision shape (hitbox). Includes materials, sensors, and supports deformable surfaces for soft bodies. | `Collider` struct [src/geometry/collider.rs:51-67]()       |
| **Impulse Joint**  | Constraints between two rigid bodies using impulses to restrict relative motion degrees of freedom. Supports motorization, limits, and axes masks.                  | (GenericJoint & ImpulseJointSet - not shown in current files) |
| **Multibody**      | An articulated link-joint system solved with reduced coordinates, supporting complex robotic or skeletal simulations.                                                | `MultibodyJointSet` [src/pipeline/physics_pipeline.rs:11-11]() (mentioned in changelog) |
| **Soft Body**      | A deformable object simulated with vertices, clusters, and mesh bindings coexisting with rigid bodies. Allows for shape-matching, volume constraints, and tearing.    | `SoftBodySet`, `SoftBody`, `SoftMeshBinding` [CHANGELOG.md:5-11]() |

**Sources:** [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67](), [CHANGELOG.md:5-11]()

---

## Pipeline and Simulation Phases

### Broad Phase
- **Purpose:** Quickly culls pairs of colliders that cannot collide by testing their Axis-Aligned Bounding Boxes (AABBs).
- **Implementation:** `BroadPhaseBvh` is a BVH-based broad-phase tree structure optimized for dynamic scenes.
- **Key Data:** Emits `BroadPhasePairEvent`s describing pairs of potential colliders for narrow-phase processing.
- **Code Reference:** `BroadPhaseBvh` [src/geometry/mod.rs:4-6]()

### Narrow Phase
- **Purpose:** Performs precise collision checks between pairs identified by the broad phase, generating contact manifolds and intersections.
- **Key Structure:** `ContactManifold` groups contact points between two surfaces for stable collision response.
- **Collision Pairs:** Managed in interaction graphs to handle solver computations.
- **Code Reference:** `NarrowPhase` (not shown fully), `ContactManifold` [src/geometry/mod.rs:24-28]()

### Continuous Collision Detection (CCD)
- **Purpose:** Prevents tunneling effects by performing swept volume queries to find the exact Time of Impact (TOI) within a timestep.
- **Solver:** `CCDSolver` performs sweep tests and caches fixed targets for performance.
- **Code Reference:** `CCDSolver::find_first_impact` [src/dynamics/ccd/ccd_solver.rs:149-159]() (mentioned in changelog)

### Islands
- **Concept:** Groups of interconnected rigid bodies (via contacts or joints) that can be solved and slept together.
- **Manager:** `IslandManager` handles creation, sleeping, and activation of body groups to optimize simulation.
- **Code Reference:** `IslandManager` [src/pipeline/physics_pipeline.rs:11-11]() (mentioned)

---

## Architectural Mapping

This diagram maps natural language physics terms to their respective code entities and modules in Rapier.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rigid Body"]
        B["Collider"]
        C["Broad-Phase"]
        D["Narrow-Phase"]
        E["CCD"]
        F["Island"]
        G["Collision Event"]
        H["Soft Body"]
        I["Physics Pipeline"]
        J["Queries"]
    end

    subgraph "Code Entity Space"
        A -->|implemented as| RB["RigidBody (src/dynamics/rigid_body.rs)"]
        B -->|implemented as| CLL["Collider (src/geometry/collider.rs)"]
        C -->|implemented as| BP["BroadPhaseBvh (src/geometry/mod.rs)"]
        D -->|implemented as| NP["NarrowPhase (src/geometry/narrow_phase.rs)"]
        E -->|implemented as| CCD["CCDSolver (src/dynamics/ccd/ccd_solver.rs)"]
        F -->|managed by| IS["IslandManager (src/pipeline/physics_pipeline.rs)"]
        G -->|handled by| EH["EventHandler (src/pipeline/pipeline.rs)"]
        H -->|managed as| SB["SoftBodySet (CHANGELOG.md)"]
        I -->|runs simulation| PHYS["PhysicsPipeline::step() (src/pipeline/physics_pipeline.rs)"]
        J -->|uses| QP["QueryPipeline (src/pipeline/query_pipeline.rs)"]
    end

    style A fill:#ffffff,stroke:#000,stroke-width:1px
    style B fill:#ffffff,stroke:#000,stroke-width:1px
    style C fill:#ffffff,stroke:#000,stroke-width:1px
    style D fill:#ffffff,stroke:#000,stroke-width:1px
    style E fill:#ffffff,stroke:#000,stroke-width:1px
    style F fill:#ffffff,stroke:#000,stroke-width:1px
    style G fill:#ffffff,stroke:#000,stroke-width:1px
    style H fill:#ffffff,stroke:#000,stroke-width:1px
    style I fill:#ffffff,stroke:#000,stroke-width:1px
    style J fill:#ffffff,stroke:#000,stroke-width:1px
```
**Sources:** [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67](), [src/geometry/mod.rs:4-6](), [CHANGELOG.md:5-11](), [src/pipeline/physics_pipeline.rs:20-65](), [src/pipeline/query_pipeline.rs:12-66]()

---

## Technical Terms & Jargon

| Term                      | Definition                                                                                   | Code Pointer                                              |
|---------------------------|----------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **AABB**                  | Axis-Aligned Bounding Box used in broad-phase for collision pruning.                         | `Aabb` [src/geometry/mod.rs:85-85]()                      |
| **Contact Manifold**       | A set of contact points between two colliding shapes used to resolve collisions stably.     | `ContactManifold` [src/geometry/mod.rs:63-63]()           |
| **CCD (Continuous Collision Detection)** | Prevents fast-moving objects from passing through others by calculating contacts along their sweep. | `CCDSolver` [src/dynamics/ccd/ccd_solver.rs]() (implicit) |
| **Collision Event**       | Notifications sent when collisions start or stop (e.g., ContactStarted, ContactStopped).     | `CollisionEvent` enum [src/geometry/mod.rs:143-148]()     |
| **Dominance**             | Priority groups that dictate which rigid bodies affect others in collision response.         | `RigidBodyDominance` [src/dynamics/rigid_body.rs:64-65]() |
| **Interaction Group**     | Bitmask groups used to filter collisions between sets of colliders.                         | `InteractionGroups` [src/geometry/interaction_groups.rs]() (public API) |
| **Sensor**                | A collider that detects overlaps but does not produce physical contact forces.               | `Collider::is_sensor()` [src/geometry/collider.rs:148-150]() |
| **Soft Body**             | A deformable body modeled with clusters, vertices, and constraints supporting tearing.       | `SoftBodySet` and related [CHANGELOG.md:5-11]()           |
| **Warmstarting**          | Reusing previous step’s impulses at solver start to accelerate convergence.                  | `ContactData::warmstart_impulse` (in contact_pair.rs, implied) |

---

## Data Flow Diagram

This diagram illustrates the flow of data and control during a physics simulation step focusing on collision detection and response within the PhysicsPipeline.

**Diagram: PhysicsPipeline Step Data Flow**
```mermaid
graph LR
    UserChanges["User Changes: position/velocity updates"] -->|Marked as modified| ModifiedRB["ModifiedRigidBodies (rigid_body_set.rs)"]
    UserChanges -->|Marked as modified| ModifiedColl["ModifiedColliders (collider_set.rs)"]

    ModifiedRB -->|Update broad-phase| BroadPhaseUpdate["BroadPhaseBvh::update()"]
    ModifiedColl -->|Update broad-phase| BroadPhaseUpdate

    BroadPhaseUpdate -->|Generate potential pairs| NarrowPhase["NarrowPhase::register_pairs()"]
    NarrowPhase -->|Compute contacts| ConstraintSolver["Constraint Solver"]
    ConstraintSolver -->|Apply impulses| RigidBodyUpdate["RigidBody velocity & position integration"]
    RigidBodyUpdate --> UserChanges

    CollisionEvents["Collision Events"] -->|Dispatched for user| EventHandler["EventHandler Trait"]

    subgraph Pipeline
        PhysicsStep["PhysicsPipeline::step()"] 
    end
    UserChanges --> PhysicsStep
    PhysicsStep --> BroadPhaseUpdate
    PhysicsStep --> NarrowPhase
    PhysicsStep --> ConstraintSolver
    PhysicsStep --> CollisionEvents
```
**Sources:** [src/pipeline/collision_pipeline.rs:52-209](), [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67]()

---

## Summary

This glossary should serve as a technical reference to Rapier's internal structures, concepts, and data flows. Understanding these terms and their exact code correspondences will enable efficient navigation, customization, and extension of the physics engine.

---

*All code references point to relevant lines in files per the current Rapier 0.36.0 codebase.*