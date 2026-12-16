<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- build.zig
- build.zig.zon
- docs/loose_ends.md
- docs/overview.md
- include/box2d/base.h
- include/box2d/box2d.h

</details>



**Purpose**: This page provides a high-level introduction to the Box2D physics engine, its architecture, and how the major subsystems work together. It serves as an entry point for developers exploring the codebase before diving into specific subsystems.

For detailed information on specific topics, refer to the child pages:
- **Features**: Rigid body simulation, collision detection, joints, optimization, and new additions [Features](#1.1)
- **Project Structure**: Codebase organization, public headers, internal implementation, and build setup [Project Structure](#1.2)
- **Getting Started**: Building Box2D, basic integration, definition-object patterns, ID-based handles, and a minimal hello-world example [Getting Started](#1.3)

**Sources**: [README.md:1-52](), [docs/overview.md:1-15]()

---

## What is Box2D

Box2D is a 2D rigid body physics engine written in portable C17 designed for games [README.md:3-45](), [docs/overview.md:3-12](). It provides robust collision detection, physics simulation, and constraint solving for 2D worlds [README.md:15-36](). The library version is defined in [include/box2d/base.h:134-140]().

Key characteristics of the engine include:
- **Data-Oriented Design**: Packed arrays and clean separation between organizational metadata and simulation data implemented across core modules [build.zig:101-145]()
- **Multithreading & SIMD**: Extensive parallel execution support via custom task schedulers (`src/scheduler.c`, `src/parallel_for.c`) and vectorized math (`src/simd.c`) [README.md:46-46](), [build.zig:101-145]()
- **Opaque ID Handles**: Safe, generation-validated identifiers (`b2WorldId`, `b2BodyId`, `b2ShapeId`, `b2JointId`) managed via `src/id_pool.c` instead of direct pointers [include/box2d/box2d.h:33-40](), [build.zig:101-118]()

**Sources**: [README.md:27-52](), [include/box2d/box2d.h:33-40](), [include/box2d/base.h:134-140](), [build.zig:101-145]()

---

## Core Concepts

Box2D organizes simulations around several fundamental entities defined across public headers:

| Concept | Code Type | Description |
|---------|-----------|-------------|
| **World** | `b2WorldId` | Container managing bodies, shapes, joints, and contacts [include/box2d/box2d.h:33-40]() |
| **Body** | `b2BodyId` | Rigid body with mass, position, and velocity; static, kinematic, or dynamic [docs/overview.md:60-65]() |
| **Shape** | `b2ShapeId` | Geometric collision primitive attached to a body via `src/shape.c` [docs/overview.md:66-70]() |
| **Joint** | `b2JointId` | Constraint connecting two bodies (revolute, prismatic, distance, etc.) [docs/overview.md:86-90]() |
| **Contact** | `b2ContactId` | Collision manifold generated when overlapping shapes interact in `src/contact.c` [docs/overview.md:73-84]() |

For details on features and capabilities, see [Features](#1.1).

**Sources**: [include/box2d/box2d.h:33-73](), [docs/overview.md:55-135](), [build.zig:101-145]()

---

## High-Level Architecture

The Box2D codebase bridges public API headers (`include/box2d/`) with core implementation modules (`src/`) such as `src/physics_world.c`, `src/solver.c`, and `src/broad_phase.c`.

Diagram: Architecture to Code Entity Mapping
```mermaid
graph TB
    subgraph PublicAPI["Public API Layer include/box2d/"]
        box2d_h["include/box2d/box2d.h"]
        types_h["include/box2d/types.h"]
        collision_h["include/box2d/collision.h"]
    end
    
    subgraph CoreSystems["Core Implementation src/"]
        physics_world_c["src/physics_world.c"]
        solver_c["src/solver.c"]
        body_c["src/body.c"]
        shape_c["src/shape.c"]
        joint_c["src/joint.c"]
        contact_c["src/contact.c"]
        broad_phase_c["src/broad_phase.c"]
        dynamic_tree_c["src/dynamic_tree.c"]
    end
    
    subgraph BuildSystem["Build Configuration"]
        cmake["CMakeLists.txt"]
        build_zig["build.zig"]
    end
    
    box2d_h --> physics_world_c
    box2d_h --> body_c
    box2d_h --> shape_c
    box2d_h --> joint_c
    
    physics_world_c --> solver_c
    physics_world_c --> broad_phase_c
    
    solver_c --> body_c
    solver_c --> contact_c
    solver_c --> joint_c
    
    body_c --> shape_c
    broad_phase_c --> dynamic_tree_c
    
    build_zig --> CoreSystems
```

**Sources**: [include/box2d/box2d.h:1-12](), [build.zig:101-145]()

---

## Simulation Flow

The simulation step entry point `b2World_Step` [include/box2d/box2d.h:45-51]() advances the physics world through collision detection, constraint solving, integration, and event generation.

Diagram: Simulation Pipeline Execution Flow
```mermaid
graph TD
    Step["b2World_Step(worldId, timeStep, subStepCount)"] --> BroadPhase["src/broad_phase.c"]
    BroadPhase --> NarrowPhase["src/contact.c / src/manifold.c"]
    NarrowPhase --> Solver["src/solver.c / src/contact_solver.c"]
    Solver --> Integration["src/body.c"]
    Integration --> Events["src/sensor.c / src/recording.c"]
    Events --> Complete["Step Complete"]
```

**Sources**: [include/box2d/box2d.h:45-51](), [build.zig:101-145]()

---

## Child Pages

- **[Features](#1.1)** — Detailed capabilities including rigid body simulation, collision primitives, joints, optimization, and v3.1 additions.
- **[Project Structure](#1.2)** — Codebase organization across public API headers, internal implementation files, tests, and benchmarks.
- **[Getting Started](#1.3)** — Build instructions, CMake integration, definition-object patterns, ID handles, and hello-world examples.

**Sources**: [README.md:1-52](), [include/box2d/box2d.h:1-130](), [build.zig:101-145]()

---

