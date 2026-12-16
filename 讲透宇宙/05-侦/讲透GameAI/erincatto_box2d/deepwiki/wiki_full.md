# Page: Overview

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

# Page: Features

# Features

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

</details>



This page provides a comprehensive technical overview of Box2D's capabilities and features. It covers rigid body simulation, collision detection systems, mechanical constraints and joints, optimization and multithreading mechanisms, and v3.1 additions such as the character mover API, revised sensors, and large world support. For architectural details about how these features are implemented, see [Core Architecture](#2). For API usage examples, see [API Reference](#7).

Sources: [README.md:13-52](), [docs/overview.md:1-165]()

---

## Rigid Body Simulation

Box2D simulates rigid bodies with three distinct types that determine their behavior and interaction within the physics world.

### Body Types

| Body Type | Mass | Movement | Collision | Use Cases |
|-----------|------|----------|-----------|-----------|
| `b2_staticBody` | Zero | Fixed (can be manually moved) | Collides with dynamic/kinematic | Ground, walls, static platforms |
| `b2_kinematicBody` | Zero | User-controlled velocity | Collides with dynamic bodies | Moving platforms, elevators, doors |
| `b2_dynamicBody` | Non-zero | Physics-driven forces & impulses | Collides with all types | Player characters, debris, objects |

**Body Type Architecture and Simulation Flow:**

```mermaid
graph TD
    subgraph BodyTypes["Body Types b2BodyType"]
        Static["b2_staticBody<br/>Zero mass<br/>b2BodySim storage"]
        Kinematic["b2_kinematicBody<br/>Zero mass<br/>b2BodySim storage"]
        Dynamic["b2_dynamicBody<br/>Positive mass<br/>b2BodySim storage"]
    end
    
    subgraph Physics["Simulation Pipeline"]
        Forces["Forces & Gravity<br/>b2Body_ApplyForce<br/>b2Body_ApplyTorque"]
        Velocity["Velocity Integration<br/>b2IntegrateVelocitiesTask"]
        Position["Position Integration<br/>b2IntegratePositionsTask"]
    end
    
    Dynamic --> Forces
    Forces --> Velocity
    Velocity --> Position
    
    Kinematic --> Velocity
    
    Static -.manual update.-> Position
    
    subgraph API["Creation API"]
        BodyDef["b2BodyDef<br/>type, position, rotation<br/>linearVelocity, angularVelocity"]
        CreateBody["b2CreateBody"]
        BodyId["b2BodyId<br/>Handle to b2Body"]
    end
    
    BodyDef --> CreateBody
    CreateBody --> BodyId
    BodyId --> Static
    BodyId --> Kinematic
    BodyId --> Dynamic
```

Sources: [include/box2d/types.h:160-173](), [include/box2d/box2d.h:213-228](), [src/body.c:177-336]()

### Mass Properties

Bodies automatically compute mass, center of mass, and rotational inertia from their attached shapes, or can accept custom mass data overrides via `b2Body_SetMassData` [include/box2d/box2d.h:359-360]().

- **Automatic Computation**: Mass calculated from shape density and geometry using `b2Body_ApplyMassFromShapes` [include/box2d/box2d.h:375-376]().
- **Center of Mass**: Computed as the weighted average of shape centroids, stored in `b2BodySim` [src/body.h]().

```mermaid
graph LR
    subgraph Shapes["Attached Shapes"]
        S1["b2Shape 1<br/>density, geometry"]
        S2["b2Shape 2<br/>density, geometry"]
    end
    
    subgraph Computation["Mass Computation<br/>b2UpdateBodyMassData"]
        ComputeMass["Mass = density × area"]
        ComputeCOM["Center of Mass<br/>Sum(mass × position)"]
        ComputeInertia["Rotational Inertia<br/>Parallel axis theorem"]
    end
    
    subgraph BodySim["b2BodySim Internal Structure"]
        InvMass["invMass (1/mass)"]
        InvInertia["invInertia (1/inertia)"]
        LocalCenter["localCenter"]
    end
    
    S1 --> ComputeMass
    S2 --> ComputeMass
    
    ComputeMass --> ComputeCOM
    ComputeCOM --> ComputeInertia
    
    ComputeMass --> InvMass
    ComputeInertia --> InvInertia
    ComputeCOM --> LocalCenter
```

Sources: [src/body.c:536-668](), [include/box2d/box2d.h:355-382](), [src/body.h]()

### Motion Properties

Bodies support extensive motion control and dampening parameters:

- **Velocity Control**: `b2Body_SetLinearVelocity`, `b2Body_SetAngularVelocity` [include/box2d/box2d.h:276-282]().
- **Force & Impulse Application**: `b2Body_ApplyForce`, `b2Body_ApplyTorque`, `b2Body_ApplyLinearImpulse` [include/box2d/box2d.h:322-334]().
- **Damping**: Linear and angular damping to simulate fluid or air resistance [include/box2d/types.h:215-221]().
- **Gravity Scale**: Per-body gravity multiplier (`gravityScale` in `b2BodyDef`) [include/box2d/types.h:236-237]().
- **Motion Locks**: Constrain translation or rotation along specific axes using `b2MotionLocks` [include/box2d/types.h:176-186]().

Sources: [include/box2d/box2d.h:268-353](), [include/box2d/types.h:176-186]()

---

## Collision Detection

Box2D provides a multi-phase collision detection pipeline combining broad-phase spatial partitioning with narrow-phase exact geometric algorithms.

### Shape Types and Creation

Five primitive shape types provide collision geometry:

| Shape | Geometry | Radius Support | Internal Storage |
|-------|----------|----------------|------------------|
| `b2_circleShape` | Center point | Yes | `b2Circle` |
| `b2_capsuleShape` | Two endpoints | Yes | `b2Capsule` |
| `b2_segmentShape` | Two endpoints | No | `b2Segment` |
| `b2_polygonShape` | Convex vertices (up to 8) | Yes | `b2Polygon` |
| `b2_chainSegmentShape` | Linked segments | No | `b2ChainSegment` |

**Shape Creation Data Flow:**

```mermaid
graph TD
    subgraph ShapeDef["b2ShapeDef Configuration"]
        Density["density kg/m2"]
        Material["b2SurfaceMaterial<br/>friction, restitution<br/>rollingResistance"]
        Filter["b2Filter<br/>categoryBits, maskBits<br/>groupIndex"]
        Sensor["isSensor flag<br/>No collision response"]
    end
    
    subgraph Geometry["Geometry Definitions"]
        Circle["b2Circle<br/>center, radius"]
        Capsule["b2Capsule<br/>center1, center2, radius"]
        Polygon["b2Polygon<br/>vertices[], count, radius"]
        Segment["b2Segment<br/>point1, point2"]
        Chain["b2ChainDef<br/>points[], loop/open"]
    end
    
    subgraph API["Creation Functions"]
        CreateCircle["b2CreateCircleShape"]
        CreateCapsule["b2CreateCapsuleShape"]
        CreatePolygon["b2CreatePolygonShape"]
        CreateSegment["b2CreateSegmentShape"]
        CreateChain["b2CreateChain"]
    end
    
    Density --> CreateCircle
    Material --> CreateCircle
    Filter --> CreateCircle
    
    Circle --> CreateCircle
    Capsule --> CreateCapsule
    Polygon --> CreatePolygon
    Segment --> CreateSegment
    Chain --> CreateChain
    
    CreateCircle --> ShapeId["b2ShapeId"]
    CreateCapsule --> ShapeId
    CreatePolygon --> ShapeId
    CreateSegment --> ShapeId
    CreateChain --> ChainId["b2ChainId"]
```

Sources: [include/box2d/types.h:332-353](), [include/box2d/box2d.h:495-513](), [src/shape.c:60-159]()

### Broad Phase

The broad phase uses a dynamic AABB tree (`b2DynamicTree`) to efficiently organize and query potential colliding shape pairs.

- **Three Trees**: Separate trees for static, kinematic, and dynamic bodies optimize broad-phase queries [src/broad_phase.h]().
- **AABB Enlargement**: Shapes use enlarged AABBs with speculative margins (`B2_SPECULATIVE_DISTANCE`) for continuous collision detection [src/shape.c:40-41]().
- **Proxy Management**: Each shape maintains a proxy tracked by a `proxyKey` in the `b2DynamicTree` [src/dynamic_tree.h]().

Sources: [src/shape.c:37-58](), [src/broad_phase.h](), [src/dynamic_tree.h]()

### Narrow Phase

The narrow phase computes exact contact manifolds using shape-specific geometric algorithms.

| Shape Pair | Collision Function | Algorithm |
|------------|--------------------|-----------|
| Circle-Circle | `b2CollideCircles` | Distance test |
| Capsule-Circle | `b2CollideCapsuleAndCircle` | Point-capsule distance |
| Capsule-Capsule | `b2CollideCapsules` | Segment-segment distance |
| Polygon-Circle | `b2CollidePolygonAndCircle` | Separating Axis Theorem (SAT) with Voronoi regions |
| Polygon-Capsule | `b2CollidePolygonAndCapsule` | SAT + capsule vertex clipping |
| Polygon-Polygon | `b2CollidePolygons` | Separating Axis Theorem with edge clipping |

Sources: [src/contact.c:93-194](), [include/box2d/collision.h:189-221]()

### Spatial Queries

Box2D provides robust spatial queries against the broad-phase and shapes:

- **Ray Casting**: `b2World_CastRay` and `b2World_CastRayClosest` return `b2RayResult` containing the hit shape, point, normal, and fraction [include/box2d/box2d.h:87-92](), [include/box2d/types.h:48-57]().
- **AABB Overlap**: `b2World_OverlapAABB` finds shapes overlapping an axis-aligned box using `b2QueryFilter` [include/box2d/box2d.h:69-70]().
- **Shape Casting**: `b2World_CastShape` sweeps a shape geometry through the world to determine initial impact times [include/box2d/box2d.h:97-98]().

Sources: [include/box2d/box2d.h:64-108](), [include/box2d/types.h:48-57]()

---

## Joints and Constraints

Mechanical constraints maintain relative positions and orientations between bodies.

- **Distance Joint**: Enforces distance bounds or spring behavior between anchor points [include/box2d/types.h:546-563]().
- **Revolute Joint**: Hinge rotation with configurable limits, motors, and friction [include/box2d/types.h:596-628]().
- **Prismatic Joint**: Sliding translation constraint along an axis with limits and motor [include/box2d/types.h:648-680]().
- **Weld Joint**: Rigidly binds two bodies together with soft flexing options [include/box2d/types.h:785-802]().
- **Wheel Joint & Pogo Joint**: Specialized suspension and wheel translation constraints [include/box2d/types.h:750-776](), [include/box2d/types.h:730-745]().
- **Motor Joint**: Directly drives relative position and velocity between bodies [include/box2d/types.h:812-828]().
- **Mover Joint**: Constrains motion relative to geometry paths [include/box2d/types.h:835-850]().

Sources: [include/box2d/types.h:542-882](), [include/box2d/box2d.h:737-1250](), [src/joint.c:26-100]()

---

## v3.1 Additions: Character Mover, Revised Sensors, and Large World Support

Box2D introduces major system enhancements in v3.1:

### Character Mover API
Designed specifically for player character controllers, the character mover handles sliding against complex geometry without sticking or bouncing.
- **`b2World_CastMover`**: Sweeps a character capsule through the world, returning collision response and slide vectors [include/box2d/box2d.h:102-103]().
- **`b2World_CollideMover`**: Gathers local collision planes to resolve multi-surface interaction for kinematic character movement [include/box2d/box2d.h:107-108]().

### Revised Sensors
Sensors detect overlap without generating physical collision response forces.
- **Sensor Lifecycle**: Revised event generation distinguishes between entering, residing in, and exiting sensor regions.
- **`b2SensorEvents`**: Delivered at the end of `b2World_Step`, reporting precise overlapping shape pairs without performance overhead [include/box2d/types.h:1053-1077]().

### Large World Support & Double Precision
To prevent floating-point precision degradation in massive game worlds:
- **`BOX2D_DOUBLE_PRECISION`**: Build-time configuration flag that promotes world positions and transforms to `double` precision while maintaining `float` velocities for performance [CMakeLists.txt:67](), [include/box2d/box2d.h:13-18]().
- **`b2Pos` Structure**: Precision-aware internal coordinate representation used by the solver [include/box2d/types.h:201]().

Sources: [include/box2d/box2d.h:13-108](), [include/box2d/types.h:201](), [include/box2d/types.h:1053-1077](), [CMakeLists.txt:67]()

---

## Optimization and Multithreading

### Multithreading & Task Scheduling
Box2D uses data-oriented design and constraint graph coloring to parallelize solver stages across worker threads via `b2EnqueueTaskCallback` and `b2FinishTaskCallback` [include/box2d/types.h:18-31]().

### SIMD Acceleration
Vectorized math routines using SSE2 or NEON intrinsics accelerate geometric and constraint solving. SIMD can be toggled using `BOX2D_DISABLE_SIMD` or `BOX2D_AVX2` compile definitions [CMakeLists.txt:65-92](), [src/core.h]().

### Island-Based Sleeping
Bodies and constraints are grouped into islands managed by solver sets (`b2_awakeSet`, `b2_sleepingSet`). Unmoving islands automatically fall asleep to eliminate CPU overhead [src/solver_set.h](), [src/island.c:1-50]().

Sources: [include/box2d/types.h:18-31](), [CMakeLists.txt:65-92](), [src/solver_set.h](), [src/island.c:1-50]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- CMakeLists.txt
- README.md
- build.zig
- build.zig.zon
- include/box2d/base.h
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c

</details>



This document explains the organization of the Box2D codebase, detailing its directory layout, public API headers, internal implementation subsystems under `src/`, test suites, benchmark applications, shared utilities, and build configurations (`CMakeLists.txt` and `build.zig`). For build instructions, see [Building and Integration](#10). For public API declarations, see [API Reference](#7).

Sources: [CMakeLists.txt:1-161](), [src/CMakeLists.txt:4-89]()

## Repository Organization

Box2D is organized as a single repository containing the core physics library, sample applications, unit tests, benchmarks, and build configuration files [CMakeLists.txt:1-161](). The repository follows a standard C/C++ project layout with clear separation between public interfaces in `include/box2d/` and internal implementations in `src/` [src/CMakeLists.txt:76-86]().

```mermaid
graph TD
    Root["box2d/"] --> Include["include/box2d/"]
    Root --> Src["src/"]
    Root --> Samples["samples/"]
    Root --> Test["test/"]
    Root --> Benchmark["benchmark/"]
    Root --> Shared["shared/"]
    Root --> Workflows[".github/workflows/"]
    Root --> CMakeRoot["CMakeLists.txt"]
    Root --> ZigRoot["build.zig"]
    
    Include --> PublicHeaders["box2d.h, types.h, base.h"]
    Src --> ImplFiles["physics_world.c, body.c, contact_solver.c"]
    Samples --> SampleCpp["main.cpp, sample.cpp"]
    Test --> TestFiles["test_world.c, test_collision.c"]
    Benchmark --> BenchFiles["main.c"]
    Shared --> SharedFiles["benchmarks.c, determinism.c"]
    Workflows --> CI["build.yml"]
    CMakeRoot --> CMakeTarget["box2d target"]
    ZigRoot --> ZigModule["compileBox2d()"]
```
Sources: [.github/workflows/build.yml:1-30](), [CMakeLists.txt:1-161](), [src/CMakeLists.txt:4-86](), [build.zig:36-57]()

## Public API Headers

The public API is located in `include/box2d/` and consists of several headers included by consumer applications [src/CMakeLists.txt:79-89](). All public symbols use the `b2` prefix. The core engine targets the C17 standard [src/CMakeLists.txt:109-113](), while maintaining C++ compatibility via extern "C" linkage wrappers in `include/box2d/base.h` [include/box2d/base.h:43-45]().

```mermaid
graph LR
    subgraph PublicAPI["include/box2d/"]
        Box2D["box2d.h"]
        Base["base.h"]
        Types["types.h"]
        Collision["collision.h"]
        MathFunc["math_functions.h"]
        IdHeader["id.h"]
        Constants["constants.h"]
    end
    
    Box2D --> Base
    Box2D --> Collision
    Box2D --> IdHeader
    Box2D --> Types
    
    Types --> Base
    Types --> Collision
    Types --> IdHeader
    Types --> MathFunc
    
    Collision --> Base
    Collision --> IdHeader
    Collision --> MathFunc
```
Sources: [src/CMakeLists.txt:79-89](), [include/box2d/base.h:43-45]()

### Header Responsibilities

| Header File | Subsystem Purpose | Key C Symbols / Definitions |
|-------------|-------------------|----------------------------|
| `include/box2d/box2d.h` | Main library entry point | Aggregates all public subsystem headers [src/CMakeLists.txt:81]() |
| `include/box2d/base.h` | Platform abstraction & base types | `B2_API`, `b2SetAllocator`, `b2AllocCallbackFcn`, `b2Version` [include/box2d/base.h:43-121]() |
| `include/box2d/types.h` | Core definitions & setup structures | `b2WorldDef`, `b2BodyDef`, `b2ShapeDef`, `b2SurfaceMaterial` [src/CMakeLists.txt:88]() |
| `include/box2d/collision.h` | Geometry & collision types | `b2AABB`, `b2RayCastInput`, `b2ShapeCastInput` [src/CMakeLists.txt:82]() |
| `include/box2d/math_functions.h` | Vector, rotation, and matrix math | `b2Vec2`, `b2Rot`, `b2Transform`, `b2Dot`, `b2Cross` [src/CMakeLists.txt:86]() |
| `include/box2d/id.h` | Opaque handle definitions | `b2BodyId`, `b2WorldId`, `b2ShapeId`, `b2JointId` [src/CMakeLists.txt:85]() |
| `include/box2d/constants.h` | Mathematical & physical constants | `b2_maxPolygonVertices`, `b2_pi` [src/CMakeLists.txt:84]() |

Sources: [src/CMakeLists.txt:79-89](), [include/box2d/base.h:43-121]()

## Internal Implementation Structure

The `src/` directory contains internal C source and inline files that implement physics simulation routines [src/CMakeLists.txt:4-77](). These files implement data-oriented containers, broad-phase dynamic trees, constraint graphs, and solvers without exposing internal layouts to public headers.

```mermaid
graph TB
    subgraph Core["Core Subsystems"]
        PhysicsWorld["physics_world.c / physics_world.h"]
        Body["body.c / body.h"]
        Shape["shape.c / shape.h"]
        Joint["joint.c / joint.h"]
    end
    
    subgraph CollisionSub["Collision Subsystem"]
        BroadPhase["broad_phase.c / broad_phase.h"]
        DynamicTree["dynamic_tree.c / dynamic_tree.h"]
        Contact["contact.c / contact.h"]
        ContactSolver["contact_solver.c / contact_solver.h"]
    end
    
    subgraph SolverSub["Solver & Island Subsystems"]
        Solver["solver.c / solver.h"]
        SolverSet["solver_set.c / solver_set.h"]
        ConstraintGraph["constraint_graph.c / constraint_graph.h"]
        Island["island.c / island.h"]
    end
    
    PhysicsWorld --> Body
    PhysicsWorld --> Shape
    PhysicsWorld --> Joint
    PhysicsWorld --> BroadPhase
    PhysicsWorld --> Solver
    
    Body --> Shape
    Body --> Contact
    
    BroadPhase --> DynamicTree
    Contact --> ContactSolver
    
    Solver --> SolverSet
    Solver --> ContactSolver
    Solver --> ConstraintGraph
    Solver --> Island
```
Sources: [src/CMakeLists.txt:4-77]()

### Key Implementation Components

| Component Module | Associated Source Files | Implementation Details |
|------------------|-------------------------|------------------------|
| **World Management** | `physics_world.c`, `physics_world.h`, `core.c` | Implements `b2World`, step orchestration, time tracking (`b2Profile`), and task dispatch [src/CMakeLists.txt:25-26, 46-47]() |
| **Solver System** | `solver.c`, `contact_solver.c`, `constraint_graph.c` | Parallel graph coloring, position/velocity constraint evaluation, and SIMD contact resolution [src/CMakeLists.txt:15-21, 69-70]() |
| **Broad Phase** | `broad_phase.c`, `dynamic_tree.c` | Axis-Aligned Bounding Box management using `b2DynamicTree` and pair generation via `b2CreateSet` [src/CMakeLists.txt:13-14, 29-30]() |
| **Memory Utilities** | `arena_allocator.c`, `id_pool.c`, `table.c` | Fast frame-local memory arenas, stable ID generation pools, and hash sets [src/CMakeLists.txt:7-8, 33-34, 71-72]() |

Sources: [src/CMakeLists.txt:7-77]()

## Sample Applications, Benchmarks, and Shared Utilities

The repository contains separate directories for auxiliary executables and shared helper functions used during verification and performance profiling.

- **Samples (`samples/`)**: A C++20 application suite utilizing GLFW, Glad, Dear ImGui, and ImPlot for interactive physics debugging, rendering, and replay visualization [README.md:186]().
- **Benchmarks (`benchmark/`)**: Standalone C benchmarks measuring iteration performance and multithreaded scaling across constraint configurations [CMakeLists.txt:149-152]().
- **Shared (`shared/`)**: Common utility functions (`benchmarks.c`, `determinism.c`, `human.c`) consumed by unit tests, benchmarks, and sample scenes to guarantee identical deterministic conditions [build.zig:200-211]().

Sources: [CMakeLists.txt:110-153](), [build.zig:200-211](), [README.md:186]()

## Build System and Configuration

Box2D provides primary support for CMake (minimum version 3.22) and alternative integration via Zig (`build.zig`) [CMakeLists.txt:1](), [build.zig:8]().

### CMake Options and Determinism Controls
The top-level `CMakeLists.txt` exposes several configuration flags:
- `BOX2D_DOUBLE_PRECISION`: Toggles double-precision arithmetic (`BOX2D_DOUBLE_PRECISION` definition passed to library and consumers) [CMakeLists.txt:66, 149-153]()
- `BOX2D_DISABLE_SIMD`: Disables SIMD instruction set generation [CMakeLists.txt:64-79]()
- `BOX2D_VALIDATE`: Enables heavy internal runtime validation checks (`B2_VALIDATE`) [CMakeLists.txt:86, 140-144]()
- `BOX2D_SANITIZE`: Enables Address and Undefined Behavior sanitizers in debug builds [CMakeLists.txt:22-39]()

To ensure cross-platform determinism, floating-point contraction (such as FMA generation) is explicitly disabled for GCC and Clang (`-ffp-contract=off`) [CMakeLists.txt:50-62]().

### Unit Tests
Unit tests reside in `test/` (`test_world.c`, `test_collision.c`, `test_determinism.c`, etc.) [build.zig:167-187]() and are integrated via `test/CMakeLists.txt`. Because unit tests require direct access to internal Box2D engine functions and data structures, they must link statically against the core library target [CMakeLists.txt:124-128]() .

Sources: [.github/workflows/build.yml:23-77](), [CMakeLists.txt:22-138](), [build.zig:159-194]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- build.zig
- build.zig.zon
- docs/simulation.md
- include/box2d/base.h
- include/box2d/id.h

</details>



This page provides instructions for building Box2D, integrating it into your project, and running the sample applications. It covers the definition-object pattern, ID-based handles, and a minimal hello-world example.

## Prerequisites

Box2D is written in portable C17 and requires a modern compiler for the core library, while the samples require C++20 `[README.md:184-186]()`.
- **C17 compiler** for the core library `[README.md:184]()`
- **C++20 compiler** for the samples application `[README.md:186]()`
- **CMake 3.22 or higher** (or CMake Presets support) `[README.md:65-77]()`

The library uses SSE2, AVX2, and Neon SIMD math by default to improve performance, which can be disabled via `BOX2D_DISABLE_SIMD` `[README.md:188-190]`, `[build.zig:31]()`.

Sources: `[README.md:65-77]`, `[README.md:184-190]`, `[build.zig:16-34]()`

## Building Box2D

Box2D supports multiple build flows, including CMake Presets, standard CMake, Zig, and Swift Package Manager.

### Building with CMake Presets
The presets in `CMakePresets.json` provide a consistent build flow across platforms `[README.md:67-68]`:
- **Windows**: `cmake --preset windows` then `cmake --build --preset windows-release` `[README.md:71]()`
- **Linux**: `cmake --preset linux-release` then `cmake --build --preset linux-release` `[README.md:72]()`
- **macOS**: `cmake --preset macos` then `cmake --build --preset macos-release` `[README.md:73]()`

### Generic Build and Install
```bash
mkdir build
cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
cmake --install .
```
Installing Box2D generates a `pkg-config` file, allowing `pkg-config --modversion box2d` and `pkg-config --cflags --libs box2d` to report build flags `[README.md:108-109]()`.

Sources: `[README.md:59-110]()`

## Integration Methods

### CMake FetchContent
The recommended way to integrate Box2D into a CMake project is via `FetchContent`:
```cmake
include(FetchContent)
FetchContent_Declare(
    box2d
    GIT_REPOSITORY https://github.com/erincatto/box2d.git
    GIT_TAG main
)
FetchContent_MakeAvailable(box2d)

target_link_libraries(your_project PRIVATE box2d::box2d)
```

### Zig Integration
In your `build.zig.zon` and `build.zig`, you can fetch and import Box2D as a module `[README.md:115-122]()`:
```zig
const box2d_dep = b.dependency("box2d", .{});
exe.root_module.addImport("box2d", box2d_dep.module("box2d"));
```

### Swift Package Manager
Add Box2D as a product dependency in your `Package.swift` `[README.md:143-154]()`:
```swift
.package(url: "https://github.com/erincatto/box2d.git", branch: "main")
```

Sources: `[README.md:111-165]()`, `[build.zig:36-57]()`

## Core Concepts: IDs and Definitions

Box2D v3.x utilizes a data-oriented design. Instead of returning raw pointers that risk becoming dangling pointers, Box2D returns lightweight opaque handle structs known as **IDs** `[docs/simulation.md:22-37]()`.

### The ID-Based Pattern
IDs such as `b2WorldId`, `b2BodyId`, `b2ShapeId`, `b2ChainId`, `b2JointId`, and `b2ContactId` are small structures passed by value `[docs/simulation.md:34-36]`, `[include/box2d/id.h:38-83]()`. You can validate them or check for nullity using helper macros `[docs/simulation.md:46-74]()`:
```c
b2BodyId myBodyId = b2CreateBody(myWorldId, &myBodyDef);
if (B2_IS_NULL(myBodyId)) {
    // Handle invalid or null body
}
```

### The Definition-Object Pattern
Objects are configured using definition structures (e.g., `b2WorldDef`, `b2BodyDef`, `b2ShapeDef`). You **must** initialize these structures with default functions like `b2DefaultWorldDef()` prior to customization `[docs/simulation.md:84-86]()`:
```c
b2WorldDef worldDef = b2DefaultWorldDef();
worldDef.gravity = (b2Vec2){0.0f, -10.0f};
b2WorldId worldId = b2CreateWorld(&worldDef);
```

Sources: `[docs/simulation.md:22-126]`, `[include/box2d/id.h:38-112]()`

## Minimal Example: Hello World

The following complete example initializes a world, creates a static ground body and a dynamic falling box, and steps the simulation.

### Architectural Flow of World Initialization and Simulation
```mermaid
graph TD
    subgraph Setup["Initialization"]
        DefW["b2DefaultWorldDef()"] --> CreateW["b2CreateWorld()"]
    end
    
    subgraph Ground["Static Ground Body"]
        DefG["b2DefaultBodyDef()"] --> CreateG["b2CreateBody()"]
        DefS["b2DefaultShapeDef()"] --> PolyG["b2CreatePolygonShape()"]
    end
    
    subgraph Dynamic["Dynamic Body"]
        DefD["b2DefaultBodyDef()"] --> TypeD["bodyDef.type = b2_dynamicBody"] --> CreateD["b2CreateBody()"]
        ShapeD["b2DefaultShapeDef()"] --> DensD["shapeDef.density = 1.0f"] --> PolyD["b2CreatePolygonShape()"]
    end
    
    subgraph Loop["Simulation Loop"]
        Step["b2World_Step()"] --> GetPos["b2Body_GetPosition()"]
    end
    
    CreateW --> CreateG
    CreateG --> PolyG
    PolyG --> CreateD
    CreateD --> PolyD
    PolyD --> Step
```
Sources: `[docs/simulation.md:84-142]()`, `[include/box2d/box2d.h:34-46]()`

### Code Implementation
```c
#include "box2d/box2d.h"
#include <stdio.h>

int main(void) {
    b2WorldDef worldDef = b2DefaultWorldDef();
    worldDef.gravity = (b2Vec2){0.0f, -10.0f};
    b2WorldId worldId = b2CreateWorld(&worldDef);

    b2BodyDef groundBodyDef = b2DefaultBodyDef();
    groundBodyDef.position = (b2Vec2){0.0f, -10.0f};
    b2BodyId groundId = b2CreateBody(worldId, &groundBodyDef);
    b2Polygon groundBox = b2MakeBox(50.0f, 10.0f);
    b2ShapeDef groundShapeDef = b2DefaultShapeDef();
    b2CreatePolygonShape(groundId, &groundShapeDef, &groundBox);

    b2BodyDef bodyDef = b2DefaultBodyDef();
    bodyDef.type = b2_dynamicBody;
    bodyDef.position = (b2Vec2){0.0f, 4.0f};
    b2BodyId bodyId = b2CreateBody(worldId, &bodyDef);
    b2Polygon dynamicBox = b2MakeBox(1.0f, 1.0f);
    b2ShapeDef shapeDef = b2DefaultShapeDef();
    shapeDef.density = 1.0f;
    b2CreatePolygonShape(bodyId, &shapeDef, &dynamicBox);

    float timeStep = 1.0f / 60.0f;
    int subStepCount = 4;
    for (int i = 0; i < 60; ++i) {
        b2World_Step(worldId, timeStep, subStepCount);
        b2Vec2 pos = b2Body_GetPosition(bodyId);
        printf("Box position: %4.2f %4.2f\n", pos.x, pos.y);
    }

    b2DestroyWorld(worldId);
    return 0;
}
```

Sources: `[docs/simulation.md:82-142]`, `[include/box2d/box2d.h:34-46]()`

## Running the Samples and Replay Viewer

The Box2D samples application includes over 30 interactive demonstrations and acts as a viewer for recording sessions (`.b2rec` files) `[README.md:53-58]`, `[README.md:167-178]`.

### Launching Replays
You can pass a recording directly to the samples executable from the command line `[README.md:169-175]`:
- Windows: `build\bin\Release\samples.exe path\to\session.b2rec` `[README.md:172]()`
- Linux: `build/bin/samples path/to/session.b2rec` `[README.md:173]()`
- macOS: `build/bin/Release/samples path/to/session.b2rec` `[README.md:174]()`

Sources: `[README.md:53-58]`, `[README.md:167-178]`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core.c
- src/physics_world.c
- src/solver.c

</details>



## Purpose and Scope

This document provides a high-level overview of Box2D's core architecture, explaining how fundamental subsystems are organized and how simulation flows through the engine. For detailed technical information, refer to the child pages covering world management, the simulation pipeline, bodies, joints, contacts, the solver, and solver sets.

- [World Management](#2.1) — Document `b2World` structure, creation/destruction, configuration, spatial queries, snapshot/restore, and recording entry points.
- [Simulation Pipeline](#2.2) — Detail the multi-stage step process: integration, constraint solving, position correction, sub-stepping, and the `b2Profile` timing system.
- [Bodies and Shapes](#2.3) — Explain `b2Body` and `b2Shape`, body types, shape attachment, mass data, and the split `b2Body`/`b2BodySim`/`b2BodyState` architecture.
- [Joints and Constraints](#2.4) — Document joint types, motors, springs, limits, and `b2JointSim` solver architecture.
- [Contact System](#2.5) — Explain contact creation and management, manifold generation, contact lifecycle, sensors, and the pre-solve callback.
- [Solver Architecture](#2.6) — Detail the constraint solver: solver stages, body states, iterative solving, warm starting, SIMD wide contact solving, and the soft step design.
- [Solver Sets and Islands](#2.7) — Explain solver sets (awake, sleeping, static, disabled), island management, and sleep/wake transitions.

Sources: [src/physics_world.c:144-216](), [src/core.c:35-108]()

## Core Architectural Principles

Box2D is designed around data-oriented layout, determinism, and encapsulation:
- **Data-Oriented Design**: Entity metadata is separated from contiguous simulation arrays to optimize cache performance and parallel execution [src/physics_world.c:186-216]().
- **Deterministic Simulation**: Execution order and platform considerations aim for cross-platform consistency, monitored by configuration checks like `b2IsDenormalFlushEnabled()` [src/physics_world.c:157-160]().
- **ID-Based API**: Opaque handles prevent dangling pointers and allow internal memory layout changes [src/physics_world.c:58-65]().

Sources: [src/physics_world.c:58-65](), [src/physics_world.c:144-216]()

Diagram: Core Architecture Overview
```mermaid
graph TB
    subgraph "World Management"
        World["b2World"]
    end
    subgraph "Simulation Pipeline"
        Integrate["b2IntegrateVelocitiesTask"]
        Positions["b2IntegratePositionsTask"]
    end
    World --> Integrate
    Integrate --> Positions
```
Sources: [src/physics_world.c:144-216](), [src/solver.c:40-136]()

---

## 2.1. World Management

The `b2World` structure acts as the central coordinator for the entire physics simulation, managing memory allocation pools, broad-phase spatial structures, and scheduling tasks [src/physics_world.c:144-216](). Creation and destruction functions like `b2CreateWorld()` validate definition parameters (`b2WorldDef`) and initialize thread worker contexts [src/physics_world.c:101-156]().

For details, see [World Management](#2.1).

Sources: [src/physics_world.c:101-216]()

---

## 2.2. Simulation Pipeline

The simulation pipeline drives the engine state forward through discrete steps. It handles velocity integration, constraint solving phases across constraint graph colors, position correction, and continuous collision handling via tasks like `b2IntegrateVelocitiesTask()` and `b2IntegratePositionsTask()` [src/solver.c:40-136]().

For details, see [Simulation Pipeline](#2.2).

Sources: [src/solver.c:40-136]()

---

## 2.3. Bodies and Shapes

Bodies and shapes divide entity representation from simulation states. The architecture employs a split layout where stable handles (`b2Body`) point to engine-managed simulation records (`b2BodySim`) and velocity states (`b2BodyState`) [src/physics_world.c:190-216]().

For details, see [Bodies and Shapes](#2.3).

Sources: [src/physics_world.c:190-216]()

---

## 2.4. Joints and Constraints

Joints connect bodies and enforce relative motion limitations using spring-damper models, limits, and motors. The solver evaluates these via `b2JointSim` configurations embedded in solver sets.

For details, see [Joints and Constraints](#2.4).

Sources: [src/physics_world.c:144-216]()

---

## 2.5. Contact System

The contact system detects overlaps, manages contact manifolds, tracks object lifecycles, handles sensors via broad-phase callbacks like `b2ContinuousQueryCallback()`, and drives pre-solve callbacks [src/solver.c:156-221]().

For details, see [Contact System](#2.5).

Sources: [src/solver.c:156-221]()

---

## 2.6. Solver Architecture

The constraint solver coordinates multi-stage iterative solving, warm starting, and SIMD-accelerated contact calculations over `b2BodyState` arrays [src/solver.c:40-136](). Soft step design parameters govern the spring-like relaxation behavior of constraints.

For details, see [Solver Architecture](#2.6).

Sources: [src/solver.c:40-136]()

---

## 2.7. Solver Sets and Islands

To maximize efficiency, bodies and constraints are grouped into `b2SolverSet` arrays (awake, static, disabled, and sleeping sets) [src/physics_world.c:186-216](). Island management handles sleep and wake transitions dynamically.

For details, see [Solver Sets and Islands](#2.7).

Sources: [src/physics_world.c:186-216]()

---

# Page: World Management

# World Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core.c
- src/physics_world.c
- src/physics_world.h
- test/main.c

</details>



## Purpose and Scope

This page documents the creation, configuration, and lifecycle management of the Box2D physics world. A world (`b2World`) represents a complete simulation space containing rigid bodies, shapes, joints, and constraints. World management encompasses:

- Creating and destroying worlds via `b2CreateWorld` [src/physics_world.c:144]()
- Configuring world parameters (gravity, collision settings, task system integration) [src/physics_world.h:169-198]()
- Accessing world-level properties and performance data through `b2GetWorldFromId` and related lookup helpers [src/physics_world.c:42-87]()
- Performing spatial queries (ray casts, overlap tests) [include/box2d/box2d.h:66-108]()
- Setting up custom allocators (`b2SetAllocator`) [src/core.c:124]() and diagnostic hooks [src/core.c:60-85]()
- Snapshot/Restore state management and recording entry points [src/physics_world.h:204]()

For information about stepping the simulation forward in time, see [Simulation Pipeline](#2.2). For details on the event system for contacts and sensors, see [Event System](#5).

Sources: [src/physics_world.c:42-144](), [src/physics_world.h:169-204](), [src/core.c:60-124]()

## World Structure Overview

Box2D supports up to 128 independent physics worlds (`B2_MAX_WORLDS`) that can be simulated in parallel [src/physics_world.c:38-40](). Each world maintains its own set of bodies, shapes, joints, contacts, solver sets, and internal task worker contexts (`b2TaskContext`) [src/physics_world.h:68-221]().

**Key Characteristics:**
- **World Isolation**: Each world is completely independent with no shared global simulation state.
- **Generation IDs**: Worlds use 16-bit generation counters for safe ID validation through `b2WorldId` [src/physics_world.h:183]().
- **Static Storage**: Worlds are statically allocated in the global array `b2_worlds[B2_MAX_WORLDS]` [src/physics_world.c:40]().

Diagram: World Storage Architecture and ID Structure
```mermaid
graph TB
    subgraph GlobalStorage["Global Storage (src/physics_world.c)"]
        WorldArray["b2_worlds[B2_MAX_WORLDS]<br/>(src/physics_world.c:40)"]
    end
    
    subgraph WorldInstance["b2World Structure (src/physics_world.h)"]
        WorldID["worldId: uint16_t<br/>(src/physics_world.h:216)"]
        Generation["generation: uint16_t<br/>(src/physics_world.h:180)"]
        InUse["inUse: bool"]
        Bodies["bodies: b2Array(b2Body)<br/>(src/physics_world.h:82)"]
        Shapes["shapes: b2Array(b2Shape)<br/>(src/physics_world.h:116)"]
        Joints["joints: b2Array(b2Joint)<br/>(src/physics_world.h:97)"]
        Contacts["contacts: b2Array(b2Contact)<br/>(src/physics_world.h:104)"]
        BroadPhase["broadPhase: b2BroadPhase<br/>(src/physics_world.h:71)"]
        Graph["constraintGraph: b2ConstraintGraph<br/>(src/physics_world.h:72)"]
        SolverSets["solverSets: b2Array(b2SolverSet)<br/>(src/physics_world.h:90)"]
        TaskContexts["taskContexts: b2Array(b2TaskContext)<br/>(src/physics_world.h:127)"]
        Recording["recording: b2Recording*<br/>(src/physics_world.h:204)"]
    end
    
    subgraph PublicID["b2WorldId (include/box2d/id.h)"]
        Index["index1: uint16_t"]
        GenID["generation: uint16_t"]
    end
    
    WorldArray --> WorldInstance
    PublicID -. "validates & references" .-> WorldInstance
```
Sources: [src/physics_world.c:38-40](), [src/physics_world.h:68-221]()

## Creating and Destroying Worlds

### World Creation

Worlds are created using `b2CreateWorld` with a `b2WorldDef` configuration structure [src/physics_world.c:144](). Input validation checks parameters such as gravity vectors, restitution parameters, and linear speed bounds [src/physics_world.c:147-155]().

Diagram: World Creation Initialization Sequence
```mermaid
flowchart TD
    Start["b2CreateWorld(const b2WorldDef* def)<br/>(src/physics_world.c:144)"] --> FindSlot["Find available slot in b2_worlds<br/>(src/physics_world.c:163-170)"]
    FindSlot --> ZeroWorld["Zero initialize b2World struct<br/>(src/physics_world.c:180)"]
    ZeroWorld --> SetIDs["Set worldId and generation<br/>(src/physics_world.c:182-184)"]
    SetIDs --> CreateStack["b2CreateStack()<br/>(src/physics_world.c:186)"]
    CreateStack --> CreateBroadPhase["b2CreateBroadPhase(&world->broadPhase)<br/>(src/physics_world.c:187)"]
    CreateBroadPhase --> CreateGraph["b2CreateGraph(&world->constraintGraph)<br/>(src/physics_world.c:188)"]
    CreateGraph --> InitPools["Initialize ID pools: bodyIdPool, solverSetIdPool<br/>(src/physics_world.c:191-198)"]
    InitPools --> CreateSets["Create solver sets: static, disabled, active<br/>(src/physics_world.c:202-215)"]
    CreateSets --> WorkerCtx["b2CreateWorkerContexts(world)<br/>(src/physics_world.c:101-123)"]
    WorkerCtx --> ReturnID["Return b2WorldId"]
```
Sources: [src/physics_world.c:101-215]()

### World Destruction and Worker Contexts

Worker contexts are managed via `b2CreateWorkerContexts` and `b2DestroyWorkerContexts`, allocating per-thread bitsets (`b2BitSet`), sensor hits, and pair keys for parallel phases [src/physics_world.c:101-142]().

Sources: [src/physics_world.c:101-142]()

## World Definition and Configuration

The `b2WorldDef` configuration structure sets up parameters at creation time.

### Configuration Parameters

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `gravity` | `b2Vec2` | `{0, -10}` | Gravity acceleration vector (m/s²) |
| `restitutionThreshold` | `float` | `1.0` | Minimum velocity threshold for bounce (m/s) [src/physics_world.c:149]() |
| `contactHertz` | `float` | `30.0` | Contact stiffness in Hertz [src/physics_world.c:152]() |
| `contactDampingRatio` | `float` | `10.0` | Contact damping ratio [src/physics_world.c:153]() |
| `maximumLinearSpeed` | `float` | `60.0` | Maximum allowed linear body speed (m/s) [src/physics_world.c:155]() |
| `workerCount` | `int` | `1` | Number of worker threads for task execution |
| `enqueueTask` | `b2EnqueueTaskCallback*` | `NULL` | External task scheduler hook |

Sources: [src/physics_world.c:147-156](), [src/physics_world.h:169-198]()

### Custom Allocators and Diagnostic Hooks

Box2D allows overriding global allocation functions (`b2SetAllocator`), assertion handlers (`b2SetAssertCallback`), and logging (`b2SetLogCallback`) via `src/core.c` [src/core.c:60-125](). Memory allocations enforce alignment via `B2_ALIGNMENT` to support SIMD operations [src/core.c:139-150]().

Sources: [src/core.c:38-130]()

## World Access, Validation, and Thread Safety

Box2D maps `b2WorldId` instances to internal `b2World` structures using index lookup and generation checking:

| Function | Purpose | Code Reference |
|----------|---------|----------------|
| `b2GetWorldFromId` | Validates index and generation, returning the world pointer | [src/physics_world.c:58-65]() |
| `b2GetUnlockedWorldFromId` | Returns pointer only if world is not locked during a step | [src/physics_world.c:42-56]() |
| `b2GetWorld` | Direct array access by index | [src/physics_world.c:67-73]() |
| `b2GetWorldLocked` | Direct access ensuring world is unlocked | [src/physics_world.c:75-87]() |

If a world is locked (`world->locked == true`), attempting to access it via `b2GetUnlockedWorldFromId` triggers an assertion failure [src/physics_world.c:50-54]().

Sources: [src/physics_world.c:42-87]()

## World Queries and Spatial Indexing

Worlds provide spatial query mechanisms backed by the `b2BroadPhase` dynamic trees and constraint graphs:
- Overlap checks (`b2World_OverlapAABB`, `b2World_OverlapShape`)
- Ray casting (`b2World_CastRay`, `b2World_CastRayClosest`)
- Shape casting and character mover queries (`b2World_CastShape`, `b2World_CastMover`)

Sources: [include/box2d/box2d.h:66-108](), [src/physics_world.h:71-72]()

## Snapshot and Recording

Box2D features integrated binary snapshots and recording subsystems:
- **Snapshot Layout & Versioning**: The snapshot engine uses versioning and structure layout hashing to ensure binary compatibility across serialization boundaries.
- **Recording API**: Active recordings capture deterministic inputs and step calls into a replay-compatible binary log format (`b2Recording`) managed via `b2WorldId` hooks [src/physics_world.h:204]().

Sources: [src/physics_world.h:204]()

---

# Page: Simulation Pipeline

# Simulation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/core.c
- src/physics_world.c
- src/solver.c
- src/timer.c

</details>



## Purpose and Scope

This page provides a detailed walkthrough of Box2D's simulation pipeline, focusing on the `b2World_Step` function that advances the physics simulation by one time step. The pipeline includes collision detection, constraint solving, position integration, continuous collision detection, sub-stepping, and event generation. For information about the constraint solver architecture and data organization, see Solver Architecture. For collision detection details, see Collision Detection.

Sources: [src/physics_world.c:1-211](), [src/solver.c:40-136]()

---

## Overview

The simulation pipeline is orchestrated by the core physics routines in `src/physics_world.c` and `src/solver.c`, which execute a multi-stage process per frame:

1. **Initialization** - Clear events and prepare synchronization structures [src/physics_world.c:100-142]().
2. **Broad-Phase** - Find potentially colliding shape pairs [src/physics_world.c:186-190]().
3. **Contact Management** - Create and destroy contacts based on broad-phase results [src/physics_world.c:186-190]().
4. **Sub-Stepping** - Execute multiple solver iterations for improved numerical stability [src/solver.c:40-136]().
5. **Continuous Collision Detection** - Prevent tunneling for fast-moving bodies [src/solver.c:157-221]().
6. **Finalization** - Update transforms, generate events, and manage island sleep states [src/solver.c:40-136]().

Each phase can execute in parallel using task graphs and constraint coloring.

### Simulation Pipeline Flow
```mermaid
graph TB
    subgraph "SimulationPipeline"
    Start["b2World_Step"] --> Init["b2CreateWorkerContexts"]
    Init --> BroadPhase["b2CreateBroadPhase"]
    BroadPhase --> SubStepLoop{"Sub-Step Loop"}
    
    SubStepLoop -->|Next Sub-Step| VelIntegrate["b2IntegrateVelocitiesTask"]
    VelIntegrate --> PosIntegrate["b2IntegratePositionsTask"]
    PosIntegrate --> ContinuousQuery["b2ContinuousQueryCallback"]
    ContinuousQuery --> SubStepLoop
    
    SubStepLoop -->|Complete| End["Return"]
    end
```

Sources: [src/physics_world.c:100-142](), [src/solver.c:40-221]()

---

## Step Initialization

Before simulation begins, the pipeline initializes worker contexts and solver sets (`b2SolverSet`) to hold body states and simulation parameters [src/physics_world.c:101-142]().

| Field / Structure | Purpose |
|-------|---------|
| `b2World` | Central container for bodies, shapes, constraints, and worker pools [src/physics_world.c:144-211]() |
| `b2WorkerContext` | Per-worker scratch buffers for sensor hits, bitsets, and pair keys [src/physics_world.c:32-37]() |
| `b2BodyState` | Compact kinematic state (velocity, position delta) for solver iteration [src/solver.c:44-45]() |
| `b2BodySim` | Extended simulation parameters (mass, damping, gravity scale) [src/solver.c:44-45]() |

Sources: [src/physics_world.c:101-142](), [src/solver.c:32-86]()

---

## Broad-Phase and Contact Management

The broad-phase identifies potential collision pairs by querying overlapping AABBs in the dynamic trees.

1. **Broad-Phase Update**: Processes shapes that moved or were modified during the frame using dynamic tree structures [src/physics_world.c:186-190]().
2. **Contact Creation**: Candidate pairs are filtered and instantiated for narrow-phase processing [src/solver.c:157-221]().

Sources: [src/physics_world.c:186-190](), [src/solver.c:157-221]()

---

## Sub-Stepping Loop

Sub-stepping divides the frame time step into smaller intervals `h` to improve numerical stability for constraints and high-speed impacts [src/solver.c:40-136]().

### Velocity Integration Phase
`b2IntegrateVelocitiesTask` updates linear and angular velocities using applied forces, torques, gravity, and damping [src/solver.c:40-86]():
* **Damping**: Applies linear and angular damping using a Padé approximation: `1.0f / (1.0f + h * sim->linearDamping)` [src/solver.c:68-69]().
* **Forces/Gravity**: `linearVelocityDelta = h * im * f + h * g` [src/solver.c:75-76]().

### Position Integration
`b2IntegratePositionsTask` updates position deltas and enforces motion locks and speed caps [src/solver.c:88-136]():
* **Clamping**: Velocities are checked against `maxLinearSpeed` and `maxAngularSpeed` [src/solver.c:96-99]().
* **Integration**: `state->deltaPosition = b2MulAdd(state->deltaPosition, h, state->linearVelocity)` [src/solver.c:131-131]().

Sources: [src/solver.c:40-136]()

---

## Continuous Collision Detection (CCD)

CCD prevents tunneling of fast-moving bodies by calculating precise intersection points and performing ray/shape casts [src/solver.c:157-221]().

* **Continuous Queries**: `b2ContinuousQueryCallback` checks fast-moving bodies against static geometry and non-bullet bodies [src/solver.c:157-221]().
* **Filtering**: Filters out sensors, identical shapes, and non-colliding filter masks [src/solver.c:166-216]().

Sources: [src/solver.c:157-221]()

---

## Finalization and Sleeping

### Body Finalization
Finalization writes back integrated positions and rotations to user-facing transforms and dispatches movement events for updated bodies [src/physics_world.c:101-142]().

### Sleep Management
Inactive islands are evaluated to determine if all constituent bodies fall below velocity thresholds, triggering a transition to inactive solver sets to optimize CPU overhead [src/physics_world.c:186-211]().

Sources: [src/physics_world.c:101-211]()

---

## Timing, Profiling, and the b2Profile System

Box2D tracks execution timings when profiling macros are enabled, utilizing Tracy profiler integration zones (`b2TracyCZoneNC`) around tasks like `b2IntegrateVelocitiesTask` [src/solver.c:42](). High-resolution platform timers (`b2GetTicks`, `b2GetMilliseconds`) capture elapsed durations [src/timer.c:41-64]().

### Profile Architecture
```mermaid
classDiagram
    class b2World {
        +int workerCount
        +b2Vec2 gravity
    }
    class b2WorkerContext {
        +b2StepContext* context
        +int workerIndex
    }
    class b2BodySim {
        +float linearDamping
        +float angularDamping
    }
    b2World --> b2WorkerContext : manages
    b2WorkerContext --> b2BodySim : references
```

Sources: [src/physics_world.c:101-142](), [src/solver.c:32-86](), [src/timer.c:41-64]()

---

# Page: Bodies and Shapes

# Bodies and Shapes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/body.c
- src/body.h
- src/shape.c
- src/shape.h
- src/solver_set.c

</details>



This page explains the rigid body and shape systems in Box2D (`b2Body` and `b2Shape`), body types, shape attachment, mass data, and the split `b2Body`/`b2BodySim`/`b2BodyState` architecture. Bodies are the fundamental simulation entities that move through the world, while shapes define their collision geometry and physical properties.

For information about joints that constrain bodies together, see [Joints and Constraints](#2.4). For details on collision detection between shapes, see [Collision Detection](#3).

---

## Body Fundamentals

### Body Types

Box2D supports three body types that determine how the physics engine handles motion and response:

| Type | Motion | Mass | Use Case |
|------|--------|------|----------|
| `b2_staticBody` | Zero velocity, manually moved | Zero | Ground, walls, static obstacles |
| `b2_kinematicBody` | Velocity set by user | Zero | Moving platforms, doors |
| `b2_dynamicBody` | Velocity determined by forces | Positive | Physically simulated objects |

Static bodies have zero mass and never move during simulation. Kinematic bodies have zero mass but can be moved by setting their velocity directly. Dynamic bodies respond to forces, gravity, and collisions.

Sources: [include/box2d/types.h:160-173](), [src/body.c:536-573]()

---

### Body Creation and Organization

Bodies are created using `b2CreateBody()` with a `b2BodyDef` definition structure [src/body.c:173-227]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Body Definition & Allocation"]
        UserDef["Body Definition Input"]
        Alloc["Engine Allocation"]
    end
    
    subgraph CodeEntitySpace["Code Entities"]
        Def["b2BodyDef"]
        Create["b2CreateBody()"]
        Body["b2Body"]
        BodySim["b2BodySim"]
        BodyState["b2BodyState"]
    end
    
    UserDef -->|"configures"| Def
    Def -->|"passed to"| Create
    Create -->|"allocates struct"| Body
    Create -->|"allocates sim data"| BodySim
    Create -->|"allocates state (if awake)"| BodyState

    style Def fill:#fff,stroke:#000,stroke-width:1px
    style Create fill:#fff,stroke:#000,stroke-width:1px
    style Body fill:#fff,stroke:#000,stroke-width:1px
    style BodySim fill:#fff,stroke:#000,stroke-width:1px
    style BodyState fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/body.c:173-227](), [src/body.h:69-124]()

**Two-Level Indirection**: Bodies use a two-level indexing scheme for efficient organization:
- `setIndex` — identifies which solver set contains the body (`b2_staticSet`, `b2_disabledSet`, `b2_awakeSet`, or sleeping solver sets) [src/body.h:75-75]().
- `localIndex` — position within that set's `bodySims` array [src/body.h:79-79]().

This allows bodies to move between sets (e.g., when waking or sleeping) without invalidating references from shapes, joints, and contacts.

Sources: [src/body.c:175-336](), [src/body.h:69-124]()

---

## Solver Set Organization and Split Architecture

Box2D v3.x uses a split architecture for bodies to optimize cache locality and parallel solving.

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Global Storage"]
        WorldBodies["All Registered Bodies"]
    end
    
    subgraph CodeEntitySpace["Solver Sets & Structures"]
        Bodies["b2Body Array"]
        Set0["b2SolverSet (b2_staticSet)"]
        Set1["b2SolverSet (b2_disabledSet)"]
        Set2["b2SolverSet (b2_awakeSet)"]
        BodySims["b2BodySim Array"]
        BodyStates["b2BodyState Array"]
    end
    
    WorldBodies -->|"stored in"| Bodies
    Bodies -->|"setIndex = 0"| Set0
    Bodies -->|"setIndex = 1"| Set1
    Bodies -->|"setIndex = 2"| Set2
    
    Set2 -->|"contains sims"| BodySims
    Set2 -->|"contains states"| BodyStates

    style Bodies fill:#fff,stroke:#000,stroke-width:1px
    style Set0 fill:#fff,stroke:#000,stroke-width:1px
    style Set1 fill:#fff,stroke:#000,stroke-width:1px
    style Set2 fill:#fff,stroke:#000,stroke-width:1px
    style BodySims fill:#fff,stroke:#000,stroke-width:1px
    style BodyStates fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/body.c:197-227](), [src/solver_set.c:35-177]()

- **`b2Body`**: Contains organizational details (user data, name, linked list heads for shapes/joints) not used in the performance-critical solver [src/body.h:69-124]().
- **`b2BodySim`**: Contains data for position integration and solver preparation (transform, COM, mass, inertia) [src/body.h:175-208]().
- **`b2BodyState`**: Contains velocity and delta-transform data (32 bytes). Only awake dynamic/kinematic bodies have a state, allowing for SIMD scatter-gather operations in the constraint solver [src/body.h:153-169]().

Sources: [src/body.c:197-227](), [src/body.h:126-208](), [src/solver_set.h]()

---

## Body Properties and Manipulation

### Transform Management

Body transforms define position and orientation in world space. In v3.x, `b2Pos` supports double precision for large world coordinates.

```c
b2WorldTransform b2GetBodyTransform( b2World* world, int bodyId );
```

The transform is stored in `b2BodySim` and updated during integration. Box2D tracks:
- `center` — world-space center of mass [src/body.h:181-182]().
- `localCenter` — local-space center of mass offset [src/body.h:188-189]().
- `rotation0`, `center0` — previous transform for continuous collision detection (CCD) [src/body.h:184-186]().

Sources: [src/body.c:55-66](), [src/body.h:175-188]()

---

### Velocity and Forces

Dynamic and kinematic bodies have velocities that determine their motion:

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Force Accumulation & Integration"]
        ExtForces["External Forces & Torques"]
        VelIntegration["Velocity Integration"]
        PosIntegration["Position Integration"]
    end
    
    subgraph CodeEntitySpace["Simulation Functions & Fields"]
        ForceField["b2BodySim.force<br/>b2BodySim.torque"]
        StateField["b2BodyState<br/>linearVelocity<br/>angularVelocity"]
        TransformField["b2BodySim.transform"]
    end
    
    ExtForces -->|"accumulate to"| ForceField
    ForceField -->|"integrated in"| VelIntegration
    VelIntegration -->|"updates"| StateField
    StateField -->|"integrated to"| PosIntegration
    PosIntegration -->|"updates"| TransformField

    style ForceField fill:#fff,stroke:#000,stroke-width:1px
    style StateField fill:#fff,stroke:#000,stroke-width:1px
    style TransformField fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/body.h:153-168](), [src/body.h:190-191]()

Forces are accumulated in `b2BodySim.force` and `b2BodySim.torque`, then integrated during the velocity phase [src/body.h:190-192](). The solver applies constraint impulses directly to `b2BodyState` velocities [src/body.h:153-169]().

Sources: [src/body.h:153-168](), [src/body.h:190-191]()

---

### Mass Properties

Mass properties are computed from attached shapes. The engine calculates the total mass, rotational inertia, and center of mass (COM) relative to the body origin [src/body.c:536-664]().

The mass computation process:
1. Iterate all shapes attached to the body via `b2Body::headShapeId` [src/body.h:86-87]().
2. Compute mass data for each shape (`b2MassData`) using `b2ComputeShapeMass()` [src/shape.h:81-81]().
3. Sum masses and weighted centers to find the composite center of mass.
4. Apply the parallel axis theorem to compute total inertia about the center of mass.
5. Invert mass and inertia for efficient constraint solving (`invMass`, `invInertia`) [src/body.h:194-196]().

Static and kinematic bodies always have zero mass and zero inverse mass [src/body.c:536-573]().

Sources: [src/body.c:536-664](), [src/body.h:101-105](), [src/body.h:194-195]()

---

## Shape Fundamentals

### Shape Types

Box2D provides five shape types for collision geometry:

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Collision Geometry Types"]
        Circles["Circles"]
        Capsules["Capsules"]
        Polygons["Convex Polygons"]
        Segments["Line Segments"]
        ChainSegs["Chain Segments"]
    end
    
    subgraph CodeEntitySpace["b2Shape Union & Structs"]
        Base["b2Shape"]
        Circle["b2_circleShape<br/>b2Circle"]
        Capsule["b2_capsuleShape<br/>b2Capsule"]
        Polygon["b2_polygonShape<br/>b2Polygon"]
        Segment["b2_segmentShape<br/>b2Segment"]
        Chain["b2_chainSegmentShape<br/>b2ChainSegment"]
    end
    
    Base --> Circle
    Base --> Capsule
    Base --> Polygon
    Base --> Segment
    Base --> Chain

    style Base fill:#fff,stroke:#000,stroke-width:1px
    style Circle fill:#fff,stroke:#000,stroke-width:1px
    style Capsule fill:#fff,stroke:#000,stroke-width:1px
    style Polygon fill:#fff,stroke:#000,stroke-width:1px
    style Segment fill:#fff,stroke:#000,stroke-width:1px
    style Chain fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/shape.h:13-48](), [src/shape.c:124-149]()

| Shape Type | Description | Properties |
|------------|-------------|------------|
| **Circle** | Simple circle | Center offset, radius [src/shape.h:34-34]() |
| **Capsule** | Extruded circle (rounded segment) | Two centers, radius [src/shape.h:33-33]() |
| **Polygon** | Convex polygon (up to 8 vertices) | Vertices, skin radius [src/shape.h:35-35]() |
| **Segment** | Line segment | Two points [src/shape.h:36-36]() |
| **Chain Segment** | Segment with ghost vertices | Segment + ghosts for smooth chains [src/shape.h:37-37]() |

Sources: [src/shape.h:13-48](), [src/shape.c:124-149]()

---

### Shape Creation and Attachment

Shapes are created via internal helper functions like `b2CreateShapeInternal()` and attached to bodies in a single operation [src/shape.c:106-207]().

The `b2ShapeDef` structure specifies:
- `density` — mass per unit area [src/shape.h:22-22]().
- `material` — surface material (`friction`, `restitution`, `rollingResistance`, `tangentSpeed`) [src/shape.h:21-21]().
- `filter` — collision filtering bits (`categoryBits`, `maskBits`, `groupIndex`) [src/shape.h:28-28]().
- Event flags (`enableContactEvents`, `enableSensorEvents`, `enableHitEvents`, etc.) [src/shape.h:41-45]().
- `isSensor` — whether the shape functions as a sensor without contact response [src/shape.c:189-202]().

Sources: [src/shape.c:108-207](), [src/shape.h:13-48]()

---

## Material Properties

Material properties are defined via `b2SurfaceMaterial` [src/shape.h:21-21]().

**Friction**: Controls sliding resistance. Combined between two shapes using geometric mean by default: $\sqrt{\text{frictionA} \times \text{frictionB}}$. [include/box2d/types.h:110-111]()

**Restitution**: Controls bounciness. Combined using maximum by default: $\max(\text{restitutionA}, \text{restitutionB})$. [include/box2d/types.h:113-114]()

**Rolling Resistance**: Provides resistance to rolling motion around contact points [src/shape.c:212-214]().

Sources: [include/box2d/types.h:110-115](), [src/shape.c:209-216]()

---

## Collision Filtering

Collision filtering controls which shapes can collide using `b2Filter` [src/shape.h:28-28]().

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Filtering Rules"]
        CategoryMatch["Category and Mask Bitwise Check"]
        GroupOverride["Group Index Override Check"]
    end
    
    subgraph CodeEntitySpace["Functions & Structs"]
        FilterStruct["b2Filter"]
        CollideFunc["b2ShouldShapesCollide()"]
    end
    
    FilterStruct --> CollideFunc
    GroupOverride -->|"groupIndex != 0"| CollideFunc
    CategoryMatch -->|"categoryBits & maskBits"| CollideFunc

    style FilterStruct fill:#fff,stroke:#000,stroke-width:1px
    style CollideFunc fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [src/shape.h:118-126](), [include/box2d/types.h:14-15]()

---

## Shape Sensors

Sensors are shapes that live in the broad-phase and detect overlaps without generating collision forces or impulses [src/shape.h:64-74]().

- Maintained in `world->sensors` [src/shape.c:197-197]().
- Generate begin/end overlap events at the end of each time step [src/shape.h:66-67]().
- Ignore body type and sleeping states [src/shape.h:66-66]().

Sources: [src/shape.h:64-74](), [src/shape.c:189-202]()

---

## AABB and Broad-Phase Integration

Each shape maintains axis-aligned bounding boxes (AABBs) for broad-phase collision detection [src/shape.c:89-104]().

- **AABB**: Tight bounding box computed with speculative margins (`b2ComputeFatShapeAABB()`) [src/shape.c:95-96]() [src/shape.h:87-87]().
- **Fat AABB**: Inflated bounding box stored in `world->fatAABBs` to avoid frequent tree re-insertions during small movements [src/shape.c:99-103]() [src/shape.c:114-114]().

Sources: [src/shape.c:89-106](), [src/shape.h:23-25](), [src/shape.h:87-87]()

---

## Body State Flags

Bodies and body states track various flags defined in `b2BodyFlags` for simulation management:

| Flag | Constant | Purpose |
|------|----------|---------|
| `b2_lockLinearX` | `0x00000001` | Fixed translation along x-axis [src/body.h:17-17]() |
| `b2_lockLinearY` | `0x00000002` | Fixed translation along y-axis [src/body.h:20-20]() |
| `b2_lockAngularZ`| `0x00000004` | Fixed rotation [src/body.h:23-23]() |
| `b2_isBullet`    | `0x00000010` | Dynamic body performs final CCD pass against all body types [src/body.h:28-29]() |
| `b2_dynamicFlag` | `0x00000200` | Body is dynamic so solver should write to it [src/body.h:44-48]() |
| `b2_dirtyMass`   | `0x00000400` | Mass needs recalculation via `b2Body_UpdateMassFromShapes` [src/body.h:50-52]() |

Sources: [src/body.h:14-66]()

---

# Page: Joints and Constraints

# Joints and Constraints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/distance_joint.c
- src/joint.c
- src/joint.h
- src/motor_joint.c
- src/prismatic_joint.c
- src/revolute_joint.c
- src/weld_joint.c
- src/wheel_joint.c

</details>



## Purpose and Scope

Joints are constraint relationships that connect two rigid bodies together while restricting or controlling their relative motion. This page documents the joint system in Box2D v3.1, covering all supported joint types (`distance`, `revolute`, `prismatic`, `weld`, `wheel`, `motor`, `filter`, `pogo`, and `mover`), their shared features (motors, springs, limits), and the `b2JointSim` solver architecture. For information about how constraints are solved iteratively across solver sets and islands, see [Solver Architecture](#2.6). For body simulation state structures, see [Bodies and Shapes](#2.3).

Sources: [src/joint.h:1-304]()

---

## Joint Fundamentals and Data Architecture

A joint restricts the relative motion between two rigid bodies. Each joint connects exactly two bodies (`bodyA` and `bodyB`) via local frames (`b2Transform`) that define anchor points and axes in each body's local coordinate space. 

### Core Data Structures

To separate public API handles from high-performance solver memory layouts, Box2D organizes joints across three primary layers:

```mermaid
graph TB
    subgraph "Code Entity Space"
        JointId["b2JointId"]
        b2Joint["b2Joint"]
        b2JointEdge["b2JointEdge"]
        b2JointSim["b2JointSim"]
        JointUnion["b2DistanceJoint / b2RevoluteJoint / b2PrismaticJoint / b2WeldJoint / b2WheelJoint / b2MotorJoint / b2PogoJoint / b2MoverJoint"]
    end
    
    JointId -->|"b2GetJointFullId()"| b2Joint
    b2Joint --> b2JointEdge
    b2Joint -->|"b2GetJointSim()"| b2JointSim
    b2JointSim --> JointUnion
```

- **`b2JointId`**: An opaque handle passed through the public C API containing array indices and generation counters to prevent stale pointer access.
- **`b2Joint`**: Tracks structural metadata, simulation set placement (`setIndex`), graph color bucket (`colorIndex`), local array offsets (`localIndex`), and graph connectivity (`b2JointEdge`) [src/joint.h:26-62]().
- **`b2JointSim`**: The internal simulation descriptor containing mass inverses, softness configuration, and a C union holding joint-specific runtime variables [src/joint.h:267-301]().

Sources: [src/joint.h:19-62](), [src/joint.h:267-301](), [src/joint.c:122-141]()

### Local Frames and Kinematics

Joints utilize local coordinate transforms (`localFrameA` and `localFrameB`) defined relative to each body's center of mass or origin. During simulation setup, these frames are projected into world space or relative body frames to evaluate constraint errors without accumulating floating-point precision loss far from the world origin.

```mermaid
graph LR
    subgraph "Code Entity Space"
        World["b2World"]
        BodyA["b2BodySim (A)"]
        BodyB["b2BodySim (B)"]
        JointSim["b2JointSim"]
        TransformA["b2GetBodyTransform()"]
        TransformB["b2GetBodyTransform()"]
        RelativeCalc["b2ToRelativeTransform()"]
    end
    
    JointSim -->|"localFrameA"| LocalA[fa]
    JointSim -->|"localFrameB"| LocalB[fb]
    LocalA --> TransformA
    LocalB --> TransformB
    TransformA --> RelativeCalc
    TransformB --> RelativeCalc
    World --> BodyA
    World --> BodyB
```

Sources: [src/joint.h:276-277](), [src/distance_joint.c:98-106](), [src/prismatic_joint.c:188-190]()

---

## Joint Types

Box2D implements a wide variety of joint types tailored for mechanical linkages, character control, vehicle suspensions, and structural constraints.

| Joint Type | Purpose | Key Features |
|------------|---------|--------------|
| **Distance** | Maintains distance bounds between two anchor points | Spring, limits, motor, axial softness |
| **Revolute** | Pin joint allowing relative rotation | Motor, angle limits, spring suspension |
| **Prismatic** | Sliding joint constraining motion along a single linear axis | Motor, translation limits, spring |
| **Weld** | Rigidly bonds two bodies together | Soft linear/angular hertz & damping |
| **Wheel** | Suspension joint for vehicles | Spring suspension, perpendicular constraint, motor, limits |
| **Motor** | Drives relative linear and angular velocity/position | Max force/torque limits, spring tracking |
| **Filter** | Disables collision between bodies without applying constraint forces | None (collision filtering only) |
| **Pogo** | Hybrid contact/joint simulating pneumatic pogo sticks or bounce pads | Rest length, stiffness, tension/compression limits |
| **Mover** | Kinematically drives or guides a body relative to another | Linear velocity tracking, max velocity force |

Sources: [src/joint.h:65-160](), [src/joint.h:161-264]()

### Distance Joint
Connects two anchor points with configurable length limits, springs, and motors.
- **Key Struct**: `b2DistanceJoint` [src/joint.h:86-115]()
- **Functions**: `b2DistanceJoint_SetRestLength()`, `b2DistanceJoint_EnableLimit()`, `b2DistanceJoint_SetLimits()`, `b2DistanceJoint_EnableSpring()` [src/distance_joint.c:19-115]()

Sources: [src/distance_joint.c:19-203]()

### Revolute Joint
A pin joint permitting relative rotation around an axis perpendicular to the plane.
- **Key Struct**: `b2RevoluteJoint` [src/joint.h:188-214]()
- **Functions**: `b2RevoluteJoint_EnableMotor()`, `b2RevoluteJoint_SetTargetMotorSpeed()`, `b2RevoluteJoint_EnableLimit()`, `b2RevoluteJoint_SetLimits()`, `b2RevoluteJoint_EnableSpring()` [src/revolute_joint.c:35-214]()

Sources: [src/revolute_joint.c:35-214]()

### Prismatic Joint
Constrains relative motion along a sliding axis defined by `localFrameA`.
- **Key Struct**: `b2PrismaticJoint` [src/joint.h:161-186]()
- **Functions**: `b2PrismaticJoint_EnableSpring()`, `b2PrismaticJoint_SetTargetTranslation()`, `b2PrismaticJoint_EnableLimit()`, `b2PrismaticJoint_EnableMotor()` [src/prismatic_joint.c:15-175]()

Sources: [src/prismatic_joint.c:15-191]()

### Weld Joint
Binds two bodies with zero relative motion. Supports soft frequency and damping parameters rather than enforcing infinite rigidity.
- **Key Struct**: `b2WeldJoint` [src/joint.h:216-234]()
- **Functions**: `b2WeldJoint_SetLinearHertz()`, `b2WeldJoint_SetAngularHertz()`, `b2PrepareWeldJoint()` [src/weld_joint.c:55-156]()

Sources: [src/weld_joint.c:55-156]()

### Wheel Joint
Combines a sliding suspension axis with a rotating wheel axis, ideal for automobile suspension design.
- **Key Struct**: `b2WheelJoint` [src/joint.h:236-263]()
- **Functions**: `b2WheelJoint_EnableSpring()`, `b2WheelJoint_SetSpringHertz()`, `b2WheelJoint_EnableMotor()`, `b2WheelJoint_SetLimits()` [src/wheel_joint.c:15-160]()

Sources: [src/wheel_joint.c:15-205]()

### Motor Joint
Applies corrective impulses to drive relative linear and angular velocities or positions between bodies.
- **Key Struct**: `b2MotorJoint` [src/joint.h:117-145]()
- **Functions**: `b2MotorJoint_SetLinearVelocity()`, `b2MotorJoint_SetAngularVelocity()`, `b2MotorJoint_SetMaxVelocityForce()` [src/motor_joint.c:14-76]()

Sources: [src/motor_joint.c:14-203]()

### Filter Joint
A specialized dummy joint configuration whose sole purpose is to disable collision between `bodyA` and `bodyB` without introducing solver constraints.
- **Default Definition**: `b2DefaultFilterJointDef()` [src/joint.c:48-54]()

Sources: [src/joint.c:48-54]()

### Pogo Joint
A hybrid element operating midway between a contact constraint and a distance joint, useful for bouncing legs or shock absorbers.
- **Key Struct**: `b2PogoJoint` [src/joint.h:65-84]()
- **Default Definition**: `b2DefaultPogoJointDef()` [src/joint.c:72-78]()

Sources: [src/joint.h:65-84](), [src/joint.c:72-78]()

### Mover Joint
Kinematically drives a body's position or velocity relative to a parent body or moving platform.
- **Key Struct**: `b2MoverJoint` [src/joint.h:147-159]()
- **Default Definition**: `b2DefaultMoverJointDef()` [src/joint.c:64-70]()

Sources: [src/joint.h:147-159](), [src/joint.c:64-70]()

Sources: [src/joint.h:65-264](), [src/joint.c:23-113]()

---

## Joint Features: Motors, Springs, and Limits

Many joint types share standard subsystem behaviors configured via definition structures and runtime API functions.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Def["b2JointDef"]
        Sim["b2JointSim"]
        Spring["hertz, dampingRatio, enableSpring"]
        Motor["motorSpeed, maxMotorForce, maxMotorTorque, enableMotor"]
        Limit["lowerTranslation, upperTranslation, lowerAngle, upperAngle, enableLimit"]
    end
    
    Def --> Sim
    Sim --> Spring
    Sim --> Motor
    Sim --> Limit
```

- **Springs**: Computed via frequency (`hertz`) and `dampingRatio`, converting rigid constraint boundaries into soft spring-dampers using `b2MakeSoft()` [src/weld_joint.c:211-218]().
- **Motors**: Apply velocity-level constraints bounded by `maxMotorForce` or `maxMotorTorque` [src/prismatic_joint.c:160-174](), [src/revolute_joint.c:183-190]().
- **Limits**: Inequality constraints that engage only when a joint reaches its lower or upper translation/angle bound [src/prismatic_joint.c:81-124](), [src/revolute_joint.c:101-147]().

Sources: [src/joint.h:282-286](), [src/weld_joint.c:211-218]()

---

## Solver Architecture and `b2JointSim`

Joints are integrated directly into the constraint solver pipeline. During each physics step, awake joints are sorted into graph color buckets for parallel execution or processed sequentially in solver sets.

### Solver Data Flow

```mermaid
graph TB
    subgraph "Code Entity Space"
        Step["b2World_Step()"] --> Prep["b2PrepareWeldJoint()"]
        Prep --> Warm["b2WarmStartJoints()"]
        Warm --> Solve["b2SolveJoints()"]
        Solve --> Store["Store Accumulated Impulses"]
    end
```

1. **Preparation**: Computes effective mass matrices ($K = J M^{-1} J^T$), softness parameters, and relative anchor positions. For example, `b2PrepareWeldJoint()` extracts inertia tensors and relative transforms from `b2BodySim` instances [src/weld_joint.c:156-218]().
2. **Warm Starting**: Applies previously accumulated Lagrange multipliers (`impulse`, `motorImpulse`, `springImpulse`) to jump-start convergence across simulation frames [src/revolute_joint.c:43](), [src/distance_joint.c:29-31]().
3. **Iterative Solving**: Refines velocity and position impulses across multiple constraint solver iterations.

Sources: [src/joint.h:267-301](), [src/weld_joint.c:156-218]()

---

# Page: Contact System

# Contact System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/contact.c
- src/contact.h
- src/manifold.c
- src/sensor.c

</details>



## Purpose and Scope

The Contact System manages collision constraints between shapes in Box2D. It handles the creation, update, and destruction of contacts, generates collision manifolds, maintains the body-contact graph, and integrates with the constraint solver. Contacts represent potential or actual collisions between two shapes and contain both organizational data (for graph connectivity) and simulation data (for constraint solving).

The system is designed for high performance and multithreading, using a data-oriented architecture that separates cold organizational data from hot simulation data.

Sources: [src/contact.c:1-37](), [src/contact.h:1-143]()

---

## Core Data Structures

The contact system uses a split-structure design separating organizational data from simulation data.

### Contact Organization Structure

The `b2Contact` structure maintains connectivity in the body-contact graph and tracks high-level state.

Title: "Contact Organizational Data Flow"
```mermaid
graph TD
    Contact["b2Contact"] --> ShapeRefs["shapeIdA & shapeIdB"]
    Contact --> Edges["edges[2] : b2ContactEdge"]
    Contact --> Metadata["Metadata : contactId, generation, setIndex, colorIndex, localIndex"]
    Contact --> Flags["flags : uint32_t"]
    Contact --> IslandLinks["islandId & islandIndex"]
```
Sources: [src/contact.h:64-98](), [src/contact.h:55-60]()

Key fields in `b2Contact`:
- **shapeIdA, shapeIdB**: Identifies the two shapes involved [src/contact.h:88-90]().
- **edges[2]**: Each edge connects to one body, forming doubly-linked lists of contacts per body [src/contact.h:66]().
- **setIndex, localIndex**: Location in solver set array [src/contact.h:77-87]().
- **colorIndex**: Graph coloring for parallel solving (when awake) [src/contact.h:80-83]().
- **flags**: State bits including touching and event enablement [src/contact.h:93-94]().
- **islandId**: Island membership for the island solver [src/contact.h:69]().

Sources: [src/contact.h:64-99]()

### Contact Simulation Structure

The `b2ContactSim` structure contains solver-specific data and is stored in contiguous arrays for cache efficiency.

Title: "Contact Simulation Data Structures"
```mermaid
graph TD
    ContactSim["b2ContactSim"] --> Manifold["manifold : b2Manifold"]
    ContactSim --> BodySimRefs["encodedBodySimA & encodedBodySimB"]
    ContactSim --> Material["Material Properties : friction, restitution, rollingResistance, tangentSpeed"]
    ContactSim --> Cache["cache : b2SimplexCache"]
    ContactSim --> SimFlags["simFlags : uint32_t"]
```
Sources: [src/contact.h:103-142]()

The `b2ContactSim` contains:
- **manifold**: Up to 2 contact points with positions, separations, and IDs [src/contact.h:133]().
- **encodedBodySimA, encodedBodySimB**: Transient indices into the `b2BodySim` array for fast solver access [src/contact.h:118-119]().
- **friction, restitution**: Mixed material properties [src/contact.h:136-137]().
- **cache**: A `b2SimplexCache` to speed up narrow-phase collision detection [src/contact.h:141]().

Sources: [src/contact.h:103-142]()

---

## Contact Lifecycle

### Contact Creation

Contacts are created using results from the broad-phase pair detection.

Title: "Contact Creation and Code Entity Mapping"
```mermaid
flowchart TD
    BroadPhase["b2UpdateBroadPhasePairs"] --> Filter["b2CanCollide"]
    Filter --> Create["b2CreateContact"]
    Create --> Init["Initialize b2Contact"]
    Init --> Graph["Link Contact Edges"]
    Graph --> SetAssignment["Assign to Solver Set"]
    SetAssignment --> AllocSim["Allocate b2ContactSim"]
```
Sources: [src/contact.c:24-37](), [src/contact.h:144-147]()

Contact creation follows these steps:
1. **Broad-phase detection**: `b2UpdateBroadPhasePairs` identifies new overlaps [src/contact.c:24]().
2. **Deterministic Order**: Contacts are created in the order of the broad-phase move array, which is based on shape creation order, ensuring simulation determinism [src/contact.c:20-37]().
3. **Set assignment**: Contacts are added to the "awake" contact array if they involve awake bodies [src/contact.c:28]().
4. **Link edges**: The contact is added to the body-contact graph via `b2ContactEdge` [src/contact.h:55-60]().

Sources: [src/contact.c:20-37](), [src/contact.h:146]()

### Contact Update

During the simulation step, contacts are updated via `b2UpdateContact`.

Title: "Contact Update Flow"
```mermaid
flowchart TD
    Update["b2UpdateContact"] --> Lookup["b2_contactRegistry Lookup"]
    Lookup --> ManifoldFcn["b2ManifoldFcn"]
    ManifoldFcn --> Check{"Touching?"}
    Check -->|Yes| Touching["Set b2_simTouchingFlag"]
    Check -->|No| Separated["Clear b2_simTouchingFlag"]
    Touching --> Mix["b2MixFriction / b2MixRestitution"]
```
Sources: [src/contact.c:89-95](), [src/contact.h:151-164]()

Contact update involves:
1. **Manifold computation**: The system looks up the appropriate collision function in `b2_contactRegistry` based on shape types [src/contact.c:91-97]().
2. **Local Space**: Manifolds are computed in local space to improve precision [src/contact.c:38-44]().
3. **State transitions**: The system tracks if the contact started or stopped touching to trigger events like `b2_simStartedTouching` [src/contact.h:35-39]().

Sources: [src/contact.c:38-51](), [src/contact.c:151-153]()

### Contact Destruction

Contacts are destroyed via `b2DestroyContact` when shapes are destroyed or AABBs stop overlapping.

1. **Unlink edges**: The contact is removed from the doubly-linked lists in the attached bodies [src/contact.c:147]().
2. **Island removal**: If the contact was in an island, it is removed [src/contact.h:68-74]().
3. **Solver removal**: The corresponding `b2ContactSim` is removed from its solver set [src/contact.h:77-87]().

Sources: [src/contact.h:64-99](), [src/contact.h:147]()

---

## Manifold Generation

### Collision Function Registry

Box2D uses a function table for manifold generation, initialized via internal contact registry structures.

| Shape A | Shape B | Function |
| :--- | :--- | :--- |
| Circle | Circle | `b2CircleManifold` |
| Capsule | Circle | `b2CapsuleAndCircleManifold` |
| Polygon | Circle | `b2PolygonAndCircleManifold` |
| Polygon | Polygon | `b2PolygonManifold` |
| Chain | Polygon | `b2ChainSegmentAndPolygonManifold` |

Sources: [src/contact.c:97-175](), [src/contact.c:177-180]()

### Manifold Structure

The `b2Manifold` structure (part of `b2ContactSim`) contains:
- **normal**: The world-space unit vector pointing from shape A to shape B.
- **points**: Up to 2 points (`b2ManifoldPoint`) containing local anchors and separation.
- **pointCount**: Number of valid points.

Sources: [src/contact.h:133]()

---

## Sensors

Sensors detect overlaps without generating a collision response.

### Sensor Logic
- **Detection**: Sensors use `b2DynamicTree_Query` and shape distance functions to detect overlaps [src/sensor.c:105-110]().
- **Deterministic Events**: Sensors maintain double-buffered overlap arrays (`overlaps1`, `overlaps2`) to detect begin/end events in a deterministic order [src/sensor.c:150-165]().
- **Sorting**: Overlaps are sorted by `shapeId` before processing via `b2CompareVisitors` to ensure event consistency across different platforms and thread counts [src/sensor.c:122-133](), [src/sensor.c:196]().

Sources: [src/sensor.c:19-43](), [src/sensor.c:105-133](), [src/sensor.c:150-196]()

### Sensor Task
The `b2SensorTask` runs in parallel during the world step via task execution to check all active sensors [src/sensor.c:135-237]().

Sources: [src/sensor.c:135-237]()

---

## Pre-Solve Callback

The contact system supports a pre-solve mechanism (via `b2_simEnablePreSolveEvents`) that allows the user to inspect a contact after narrow-phase collision detection but before the solver runs. This is often used to disable contacts based on game logic.

- **Enablement**: Set `b2_simEnablePreSolveEvents` in the `simFlags` [src/contact.h:45]().
- **Callback Timing**: Occurs after `b2UpdateContact` has determined the manifold but before the constraint solver processes the impulses.

Sources: [src/contact.h:44-45](), [src/contact.c:151-153]()

---

## Summary of Key Functions

| Function | Role |
| :--- | :--- |
| `b2CreateContact` | Allocates and initializes a new contact [src/contact.h:146](). |
| `b2UpdateContact` | Updates the manifold and touching state [src/contact.h:151-152](). |
| `b2DestroyContact` | Cleans up a contact and its simulation data [src/contact.h:147](). |
| `b2GetContactSim` | Retrieves the simulation data for a persistent contact [src/contact.h:149](). |
| `b2SensorTask` | Processes all sensor overlaps in parallel [src/sensor.c:135](). |

Sources: [src/contact.h:144-153](), [src/sensor.c:135-237]()

---

# Page: Solver Architecture

# Solver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c
- src/contact_solver.h
- src/simd.h
- src/solver.h

</details>



This page details Box2D's solver architecture, covering solver stages, body states, iterative solving, warm starting, SIMD wide contact solving, and the soft step design. The solver organizes simulation data for efficient constraint solving, multithreaded task scheduling, and sleeping.

## Overview

Box2D partitions simulation data into solver sets and coordinates work via block-based multi-threading using atomic compare-and-swap (CAS) operations. The execution flow is split into distinct phases (stages) executed sequentially or in parallel across worker threads.

Sources: [src/solver.h:4-48]()

## Solver Stages and Multithreaded Task Scheduling

Solver work is partitioned into fixed-size blocks that worker threads claim in parallel via atomic CAS on a per-block `syncIndex` [src/solver.h:4-7](). The scheduling mechanism ensures distributed contention, monotonic progress across iterations, and L2 cache affinity [src/solver.h:9-32]().

### Solver Stage Flow and Code Entities

```mermaid
graph TD
    subgraph "Stage Types (b2SolverStageType)"
        S1["b2_stagePrepareJoints<br/>src/solver.h:68"] --> S2["b2_stagePrepareContacts<br/>src/solver.h:69"]
        S2 --> S3["b2_stageIntegrateVelocities<br/>src/solver.h:70"]
        S3 --> S4["b2_stageWarmStart<br/>src/solver.h:71"]
        S4 --> S5["b2_stageSolve<br/>src/solver.h:72"]
        S5 --> S6["b2_stageIntegratePositions<br/>src/solver.h:73"]
        S6 --> S7["b2_stageRelax<br/>src/solver.h:74"]
        S7 --> S8["b2_stageRestitution<br/>src/solver.h:75"]
        S8 --> S9["b2_stageStoreImpulses<br/>src/solver.h:76"]
    end
```

Each stage is defined in `b2SolverStageType` and executed using `b2SolverBlock` and `b2SyncBlock` units [src/solver.h:66-120](). A graph color stage lays out joint blocks first, then contact blocks within the same stage without global barriers [src/solver.h:34-45]().

Sources: [src/solver.h:4-120]()

## Body States and Simulation Data

Box2D separates body data into organizational properties and dynamic solver states (`b2BodyState`) to optimize cache behavior [src/solver.h:58-62]().

### BodySim vs BodyState Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        Sim["b2BodySim<br/>src/solver.h:58"] --> SimProps["Organizational & Inertia Properties"]
        State["b2BodyState<br/>src/solver.h:59"] --> StateProps["linearVelocity, angularVelocity, deltaPosition, deltaRotation"]
    end
```

Static bodies do not have a `b2BodyState`, preventing cache thrashing across worker threads during parallel writing.

Sources: [src/solver.h:58-62]()

## Iterative Solving and Warm Starting

Box2D uses an iterative impulse-based solver combined with **warm starting** to accelerate convergence.

1. **Warm Starting**: Stored normal, tangent, and rolling impulses from the previous time step (scaled by `enableWarmStarting`) are applied immediately before solving [src/contact_solver.c:45-77](), [src/contact_solver.c:188-210]().
2. **Constraint Solving**: Contacts and joints are solved iteratively across constraint graph colors (`b2SolveContacts_Wide`, `b2SolveContacts_Overflow`) [src/contact_solver.h:45-59]().
3. **Restitution**: Velocity adjustments for bounce effects are computed via `b2ApplyRestitution_Wide` and `b2ApplyRestitution_Overflow` [src/contact_solver.h:50,58]().

Sources: [src/contact_solver.c:25-186](), [src/contact_solver.h:43-60]()

## SIMD Wide Contact Solving

Constraints within the constraint graph are grouped into wide blocks to utilize SIMD instructions (AVX2/NEON depending on platform and build configuration) [src/solver.h:4-48]().

- **Prepare Spans**: `b2ContactPrepareSpan` maps slices of wide constraint ranges back to individual `b2ContactSim` entries [src/solver.h:134-139]().
- **Wide Constraints**: Calculations for anchor points, relative velocities, normal masses, and tangent masses are vectorized across wide lanes [src/contact_solver.h:43-60]().

Sources: [src/solver.h:134-139](), [src/contact_solver.h:43-60]()

## Soft Step Design

Box2D models constraints as "soft" springs using the `b2Softness` structure [src/solver.h:121-127](). 

```c
typedef struct b2Softness
{
	float biasRate;
	float massScale;
	float impulseScale;
} b2Softness;
```

Softness parameters (`biasRate`, `massScale`, and `impulseScale`) allow tuning frequency and damping properties directly on contacts and joints, preventing rigid over-constrained jitter while maintaining stability [src/contact_solver.c:41-44](), [src/contact_solver.c:113-118]().

Sources: [src/solver.h:121-127](), [src/contact_solver.c:25-118]()

---

# Page: Solver Sets and Islands

# Solver Sets and Islands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/body.c
- src/body.h
- src/island.c
- src/solver_set.c
- src/solver_set.h

</details>



## Purpose and Scope

This document describes Box2D's organization of simulation data into **solver sets** and **islands**. Solver sets partition all physics entities (`b2BodySim`, `b2BodyState`, `b2ContactSim`, `b2JointSim`) based on their activity state, while islands (`b2Island`) represent groups of connected bodies that can sleep together. This architecture enables Box2D to skip computation for inactive bodies and optimize cache performance by organizing data in Structure-of-Arrays (SoA) layouts.

For information about the constraint solving algorithm itself, see [Solver Architecture](#2.6). For details on sleeping behavior and thresholds, see [Bodies and Shapes](#2.3). For the constraint graph used within the awake set, see [Parallel Solving](#4.2).

Sources: [src/solver_set.h:1-78](), [src/island.h:1-107](), [src/body.h:68-212]()

---

## Solver Sets

### Overview

A **solver set** (`b2SolverSet`) is a container for simulation data organized in Structure-of-Arrays format. Each set contains parallel arrays of `b2BodySim`, `b2BodyState` (awake only), `b2ContactSim`, and `b2JointSim`. Bodies, contacts, and joints are partitioned into different sets based on their activity and connectivity [src/solver_set.h:33-64]().

Title: Solver Set Code Entity Structure
```mermaid
graph TB
subgraph "CodeEntitySpace: b2SolverSet"
    b2SolverSet["b2SolverSet struct<br/>src/solver_set.h:40"] --> bodySims["b2Array<b2BodySim> bodySims<br/>src/solver_set.h:43"]
    b2SolverSet --> bodyStates["b2Array<b2BodyState> bodyStates<br/>src/solver_set.h:46"]
    b2SolverSet --> contactSims["b2Array<b2ContactSim> contactSims<br/>src/solver_set.h:53"]
    b2SolverSet --> jointSims["b2Array<b2JointSim> jointSims<br/>src/solver_set.h:49"]
    b2SolverSet --> islandSims["b2Array<b2IslandSim> islandSims<br/>src/solver_set.h:60"]
end
```

Sources: [src/solver_set.h:13-30](), [src/solver_set.h:39-63](), [src/solver_set.c:16-27]()

### Reserved Solver Sets

Box2D reserves three solver set indices defined in `b2SolverSetType` for special purposes:

| Index | Name | Purpose | Contains b2BodyState? |
|-------|------|---------|---------------------|
| 0 | `b2_staticSet` | Static bodies and joints between static bodies | No |
| 1 | `b2_disabledSet` | Disabled bodies and their joints | No |
| 2 | `b2_awakeSet` | Active bodies, awake non-touching contacts | Yes |

The **static set** (index 0) holds static bodies. Since static bodies have zero velocity and infinite mass, they do not require `b2BodyState` arrays for velocity integration [src/solver_set.h:16-18]().

The **disabled set** (index 1) contains bodies that have been explicitly disabled via user calls [src/solver_set.h:20-22]().

The **awake set** (index 2) is the primary simulation set containing all currently active dynamic and kinematic bodies [src/solver_set.h:23-25]().

Sources: [src/solver_set.h:13-30](), [src/body.c:197-227]()

### Sleeping Solver Sets

Solver sets with indices 3 and higher (`b2_firstSleepingSet`) represent sleeping islands. Each sleeping island is assigned a dedicated solver set containing its simulation elements [src/solver_set.h:26-31](). When any body in a sleeping island is awakened via `b2WakeSolverSet()`, the entire island is migrated to `b2_awakeSet` [src/solver_set.c:35-177]().

Sources: [src/solver_set.c:35-151](), [src/solver_set.h:26-30]()

### Data Layout

Each `b2SolverSet` stores simulation data in contiguous arrays to maximize cache locality [src/solver_set.h:39-64](). The separation between `b2BodySim` and `b2BodyState` ensures that velocity updates during solver iterations only touch the compact 32-byte `b2BodyState` entries [src/body.h:127-209]().

Sources: [src/solver_set.h:39-63](), [src/body.h:126-208]()

---

## Islands

### Overview

An **island** (`b2Island`) is a connected group of bodies linked by contacts and joints [src/island.h:44-76](). Islands serve as the fundamental unit of sleeping management in Box2D [src/island.h:44-48]().

Sources: [src/island.h:44-76](), [src/island.c:193-232]()

### Island Structure

The `b2Island` struct manages arrays of member bodies, contact links, and joint links [src/island.h:49-76](). Bodies store their parent `islandId` and local index (`islandIndex`) for efficient union-find operations [src/body.h:95-99]().

Sources: [src/island.h:49-76](), [src/body.h:69-124]()

### Island Lifecycle

Title: Island Lifecycle and Function Mapping
```mermaid
graph TB
subgraph "CodeEntitySpace: Island Lifecycle Functions"
    Create["b2CreateIsland()<br/>src/island.c:15"] --> Active["b2Island active state"]
    Active -->|b2MergeIslands()<br/>src/island.c:82| Merged["Merged b2Island"]
    Active -->|b2TrySleepIsland()<br/>src/solver_set.c:181| Sleeping["Sleeping b2SolverSet"]
    Sleeping -->|b2WakeSolverSet()<br/>src/solver_set.c:35| Active
    Active -->|b2DestroyIsland()<br/>src/island.c:48| Destroyed["Destroyed b2Island"]
end
```

**Creation**: `b2CreateIsland()` allocates an island ID from `world->islandIdPool` and initializes membership arrays [src/island.c:15-46]().

**Merging**: When contacts become touching or joints are created, `b2MergeIslands()` combines smaller islands into larger ones [src/island.c:82-172]().

**Splitting**: When constraints are removed, `island->constraintRemoveCount` is incremented [src/island.h:71](), allowing disconnects to be resolved.

Sources: [src/island.c:15-232](), [src/body.c:108-156]()

---

## Body Organization

### Solver Set Indirection

Every `b2Body` references its simulation data via `setIndex` and `localIndex` [src/body.h:73-79](). Functions like `b2GetBodyTransformQuick()` use these indices to retrieve position transforms without linear searches [src/body.c:70-75]().

Sources: [src/body.h:69-79](), [src/body.c:55-80]()

### Transitions and Waking

Bodies transition between solver sets when their activity state changes:
- `b2WakeSolverSet()` migrates an entire sleeping solver set to `b2_awakeSet` [src/solver_set.c:35-177]().
- `b2TrySleepIsland()` moves an awake island into a new sleeping solver set [src/solver_set.c:181-250]().
- `b2TransferBody()` moves bodies into `b2_disabledSet` [src/solver_set.h:77]().

Sources: [src/solver_set.c:35-250](), [src/island.c:194-232](), [src/body.c:175-229]()

---

## Performance and Implementation

### Cache Efficiency

The separation of static simulation data (`b2BodySim`) from dynamic velocity state (`b2BodyState`) isolates memory traffic during sub-stepping [src/body.h:127-209](). Sleeping sets omit `b2BodyState` entirely, saving memory and bandwidth [src/solver_set.h:43-46]().

### Constraint Graph Integration

When an island wakes up, touching contacts and joint simulations are transitioned from the sleeping set arrays into the multi-threaded constraint graph via `b2AddContactToGraph()` and `b2AddJointToGraph()` [src/solver_set.c:139-156]().

Sources: [src/solver_set.h:39-64](), [src/island.h:49-76](), [src/solver_set.c:35-177]()

---

# Page: Collision Detection

# Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/collision.md
- docs/extra.css
- include/box2d/collision.h
- shared/benchmarks.c
- src/core.h
- src/dynamic_tree.c

</details>



Collision detection in Box2D identifies when shapes touch, overlap, or are about to collide. The system provides both spatial queries for gameplay (raycasts, overlaps, shape casts) and internal collision detection that drives the physics simulation. This page provides a high-level overview of the collision detection architecture and how its components work together.

For detailed information, refer to the child pages:
- [Shapes and Geometry](#3.1) — Shape types, properties, `b2Hull` convex hull computation, and geometry utilities.
- [Broad Phase](#3.2) — The `b2DynamicTree` AABB tree, proxy management, fat AABBs, incremental updates, and SAH-based rebuilding.
- [Narrow Phase](#3.3) — Manifold generation, shape-specific collision functions, and the `b2LocalManifold` structure.
- [Distance and Time of Impact](#3.4) — GJK distance queries, TOI for continuous collision, shape casting, and the `b2SimplexCache`.
- [Collision Filtering](#3.5) — Filtering with category/mask bits, group index overrides, and custom filter callbacks.

Sources: [include/box2d/collision.h:14-21]()

## Purpose and Architecture

Box2D's collision detection system serves two primary roles:

1. **Spatial Queries**: Applications can query the world for raycasts, shape overlaps, and shape casts to implement gameplay features like line-of-sight, trigger zones, and predictive collision.
2. **Contact Generation**: The physics solver requires contact manifolds (collision points and normals) to resolve penetrations and apply impulses.

The collision system uses a multi-stage pipeline, bridging abstract geometry inputs down to concrete query outputs and internal contact manifolds.

**Diagram: Collision Detection Pipeline to Code Entities**
```mermaid
flowchart TD
    Input["QueryInput (b2RayCastInput, b2ShapeCastInput, b2AABB)"]
    BroadPhase["BroadPhaseSystem (b2DynamicTree)"]
    NarrowPhase["NarrowPhaseSystem (b2ShapeDistance, b2TimeOfImpact)"]
    Output["QueryResults (b2CastOutput, b2DistanceOutput, b2Manifold)"]
    
    Input --> BroadPhase
    BroadPhase -->|"CandidatePairs"| NarrowPhase
    NarrowPhase --> Output
    
    subgraph CodeSpace["Code Entity Space"]
        DynamicTree["src/dynamic_tree.c b2CreateDynamicTree"]
        CollisionH["include/box2d/collision.h b2ShapeProxy"]
    end
    
    BroadPhase -.-> DynamicTree
    NarrowPhase -.-> CollisionH
```
Sources: [include/box2d/collision.h:27-90](), [src/dynamic_tree.c:65-115]()

---

## 3.1 Shapes and Geometry

Box2D supports multiple primitive shape types defined via structures such as `b2Circle`, `b2Capsule`, `b2Polygon`, `b2Segment`, and `b2ChainSegment` [include/box2d/collision.h:126-198](). Polygons are constructed safely using convex hulls generated by helper functions rather than manual vertex entry [include/box2d/collision.h:203-222]().

For details, see [Shapes and Geometry](#3.1).

Sources: [include/box2d/collision.h:124-222]()

---

## 3.2 Broad Phase

The broad phase rapidly prunes non-intersecting shape pairs using axis-aligned bounding boxes (AABBs). It relies on `b2DynamicTree`, a hierarchical binary tree where each node represents an AABB, allowing logarithmic search and update times [src/dynamic_tree.c:65-115]().

For details, see [Broad Phase](#3.2).

Sources: [src/dynamic_tree.c:65-115]()

---

## 3.3 Narrow Phase

When the broad phase identifies overlapping AABB pairs, the narrow phase performs exact geometric intersection tests. It computes contact manifolds containing contact points, penetration depths, and surface normals using specialized functions for each shape combination [include/box2d/collision.h:14-21]().

For details, see [Narrow Phase](#3.3).

Sources: [include/box2d/collision.h:14-21]()

---

## 3.4 Distance and Time of Impact

To support continuous collision detection and general distance queries, Box2D uses the Gilbert-Johnson-Keerthi (GJK) distance algorithm and the Expanding Polytope Algorithm (EPA). These operate on generic `b2ShapeProxy` instances and utilize `b2SimplexCache` for warm starting across simulation steps [include/box2d/collision.h:11-12](), [include/box2d/collision.h:42-52]().

For details, see [Distance and Time of Impact](#3.4).

Sources: [include/box2d/collision.h:11-12](), [include/box2d/collision.h:42-52]()

---

## 3.5 Collision Filtering

Collision filtering determines whether two shapes are permitted to generate contacts. Box2D supports bitmask filtering using category and mask bits, group index overrides, and user-defined filter callbacks [shared/benchmarks.c:43-47]().

For details, see [Collision Filtering](#3.5).

Sources: [shared/benchmarks.c:30-47]()

---

# Page: Shapes and Geometry

# Shapes and Geometry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/geometry.c
- src/shape.c
- src/shape.h

</details>



## Purpose and Scope

This page documents the geometric shape types available in Box2D v3.1, their properties, and the geometry algorithms that operate on them. Shapes define the collision geometry attached to bodies and include circles, capsules, polygons, segments, and chain segments. This page covers shape types, their data structures, creation APIs, `b2Hull` convex hull computation, and geometric computation functions.

For information about attaching shapes to bodies and their role in the physics simulation, see [Bodies and Shapes](#2.3). For collision detection algorithms that use shapes, see [Narrow Phase](#3.3) and [Distance and Time of Impact](#3.4).

Sources: `[include/box2d/collision.h:1-25]`, `[src/shape.h:1-46]`

## Shape Type Overview

Box2D supports five fundamental shape types, each represented by the `b2ShapeType` enumeration (`[include/box2d/types.h:332-353]()`):

| Shape Type | Enum Value | Description | Use Case |
|------------|------------|-------------|----------|
| Circle | `b2_circleShape` | Circle with center point and radius | Simple round objects, wheels, balls |
| Capsule | `b2_capsuleShape` | Two points with radius (extruded circle) | Characters, rounded obstacles |
| Segment | `b2_segmentShape` | Line segment with two-sided collision | Thin barriers, edges |
| Polygon | `b2_polygonShape` | Convex polygon (up to 8 vertices) | Boxes, general convex shapes |
| Chain Segment | `b2_chainSegmentShape` | Segment in a chain with ghost vertices | Terrain, continuous edges |

Diagram: Shape Type to Code Entity Mapping
```mermaid
graph TB
    subgraph ShapeTypes["Shape Type Mapping"]
        b2ShapeType["b2ShapeType enum"] --> Circle["b2_circleShape"]
        b2ShapeType --> Capsule["b2_capsuleShape"]
        b2ShapeType --> Segment["b2_segmentShape"]
        b2ShapeType --> Polygon["b2_polygonShape"]
        b2ShapeType --> ChainSeg["b2_chainSegmentShape"]
    end
    
    subgraph Structs["Code Structures"]
        Circle --> b2Circle["b2Circle struct"]
        Capsule --> b2Capsule["b2Capsule struct"]
        Segment --> b2Segment["b2Segment struct"]
        Polygon --> b2Polygon["b2Polygon struct"]
        ChainSeg --> b2ChainSegment["b2ChainSegment struct"]
    end
```
Sources: `[include/box2d/types.h:332-353]()`, `[include/box2d/collision.h:124-198]()`

## Geometry Data Structures

Each shape type has a corresponding geometry structure defined in `collision.h` and managed within `b2Shape` (`[src/shape.h:31-38]()`).

### Circle Geometry

`b2Circle` represents a circle with a local center offset and a radius (`[include/box2d/collision.h:124-131]()`).

```c
typedef struct b2Circle
{
	b2Vec2 center;
	float radius;
} b2Circle;
```

Sources: `[include/box2d/collision.h:124-131]()`

### Capsule Geometry

`b2Capsule` defines a capsule as two center points (`center1`, `center2`) with a radius (`[include/box2d/collision.h:135-145]()`).

```c
typedef struct b2Capsule
{
	b2Vec2 center1;
	b2Vec2 center2;
	float radius;
} b2Capsule;
```

Sources: `[include/box2d/collision.h:135-145]()`

### Segment Geometry

`b2Segment` represents a line segment defined by `point1` and `point2` with two-sided collision (`[include/box2d/collision.h:172-179]()`).

```c
typedef struct b2Segment
{
	b2Vec2 point1;
	b2Vec2 point2;
} b2Segment;
```

Sources: `[include/box2d/collision.h:172-179]()`

### Polygon Geometry

`b2Polygon` represents a convex polygon with up to `B2_MAX_POLYGON_VERTICES` (8) vertices (`[include/box2d/collision.h:153-170]()`).

```c
typedef struct b2Polygon
{
	b2Vec2 vertices[B2_MAX_POLYGON_VERTICES];
	b2Vec2 normals[B2_MAX_POLYGON_VERTICES];
	b2Vec2 centroid;
	float radius;
	int count;
} b2Polygon;
```

Sources: `[include/box2d/collision.h:23-26]()`, `[include/box2d/collision.h:153-170]()`

### Chain Segment Geometry

`b2ChainSegment` represents a segment in a chain shape with `ghost1` and `ghost2` vertices for smooth sliding and one-sided collision (`[include/box2d/collision.h:182-198]()`).

```c
typedef struct b2ChainSegment
{
	b2Vec2 ghost1;
	b2Segment segment;
	b2Vec2 ghost2;
	int chainId;
} b2ChainSegment;
```

Sources: `[include/box2d/collision.h:182-198]()`

## Shape Definition and Properties

Shapes are instantiated using `b2ShapeDef` (`[include/box2d/types.h:384-439]()`) which configures material properties, collision filtering, density, and event flags. Internally, `b2CreateShapeInternal` handles ID allocation, geometry payload copying, centroid calculation, margin computation, and proxy creation (`[src/shape.c:106-207]()`).

Diagram: Shape Definition Properties Flow
```mermaid
graph LR
    subgraph Def["b2ShapeDef"]
        Mat["material: b2SurfaceMaterial"]
        Flt["filter: b2Filter"]
        Dens["density: float"]
        Flags["Event Flags: enableSensorEvents etc."]
    end
    
    subgraph Internal["b2Shape Creation"]
        Create["b2CreateShapeInternal"]
        Proxy["b2CreateShapeProxy"]
        AABB["b2ComputeShapeMargin & b2UpdateShapeAABBs"]
    end
    
    Mat --> Create
    Flt --> Create
    Dens --> Create
    Flags --> Create
    Create --> Proxy
    Create --> AABB
```
Sources: `[src/shape.h:21-46]()`, `[src/shape.c:106-207]()`

## Convex Hull Computation and Geometry Utilities

Convex polygons are created from point clouds using `b2ComputeHull` and helper functions such as `b2MakePolygon`, `b2MakeBox`, `b2MakeOffsetBox`, and `b2MakeRoundedBox` (`[include/box2d/collision.h:203-236]()`, `[src/geometry.c:57-204]()`).

`b2MakePolygon` validates the input hull (`b2ValidateHull`), copies vertices, computes outward unit normals via `b2CrossVS`, and evaluates the centroid using `b2ComputePolygonCentroid` (`[src/geometry.c:23-90]()`). Transformations on polygons are supported through `b2TransformPolygon` (`[src/geometry.c:206-216]()`).

Sources: `[include/box2d/collision.h:203-236]()`, `[src/geometry.c:23-132]`, `[src/geometry.c:206-216]`

## Mass Properties, AABBs, and Extents

Mass data is computed via `b2ComputeShapeMass` (`[src/shape.h:81]()`). AABBs and margins are handled by `b2ComputeShapeAABB`, `b2ComputeFatShapeAABB`, and `b2ComputeShapeMargin` (`[src/shape.c:36-87]()`, `[src/shape.h:83-87]()`).

Speculative margins and collision tolerances are calculated based on shape extents to feed the broad phase via `b2UpdateShapeAABBs` (`[src/shape.c:89-104]()`).

Sources: `[src/shape.c:36-104]()`, `[src/shape.h:81-87]()`

## Collision Proxies and Ray/Shape Casting

The `b2ShapeProxy` structure (`[include/box2d/collision.h:42-52]()`) encapsulates any shape point cloud and radius for GJK distance queries (`[include/box2d/collision.h:42-52]()`). Ray casting and shape casting are implemented via `b2RayCastShape` and `b2ShapeCastShape` (`[src/shape.h:94-95]()`).

Sources: `[include/box2d/collision.h:42-52]()`, `[src/shape.h:94-95]()`

---

# Page: Broad Phase

# Broad Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/collision.h
- shared/benchmarks.c
- src/broad_phase.h
- src/core.h
- src/dynamic_tree.c
- src/dynamic_tree.h

</details>



## Purpose and Scope

The broad phase is the initial tier of collision detection in Box2D, designed to quickly cull non-intersecting shape pairs using axis-aligned bounding boxes (AABBs). By organizing proxies into spatial hierarchies, it reduces the computational complexity of finding potential collisions before passing them to the narrow phase.

This page details the implementation of `b2BroadPhase`, the `b2DynamicTree` AABB hierarchy, proxy encoding, fat AABBs, incremental updates, and Surface Area Heuristic (SAH) based rebuilding. For shape representations and geometry, see Shapes and Geometry.

Sources: `[src/broad_phase.h:21-25]()`, `[src/dynamic_tree.h:30-70]()`

---

## Overview

Box2D isolates broad-phase data inside the `b2BroadPhase` structure `[src/broad_phase.h:24-34]`. To optimize query performance and bypass updates for immovable objects, `b2BroadPhase` maintains three separate `b2DynamicTree` instances indexed by `b2BodyType` `[src/broad_phase.h:27]`:

- **Static Tree (`b2_staticBody`)**: Stores static shapes that never move.
- **Kinematic Tree (`b2_kinematicBody`)**: Stores kinematic shapes controlled by user velocities.
- **Dynamic Tree (`b2_dynamicBody`)**: Stores fully simulated dynamic shapes.

A `b2HashSet` named `pairSet` tracks active contact pairs to prevent duplication `[src/broad_phase.h:33]`.

```mermaid
graph TD
    subgraph b2BroadPhase["b2BroadPhase"]
        TreeStatic["trees[b2_staticBody]<br/>b2DynamicTree"]
        TreeKinematic["trees[b2_kinematicBody]<br/>b2DynamicTree"]
        TreeDynamic["trees[b2_dynamicBody]<br/>b2DynamicTree"]
        PairSet["pairSet<br/>b2HashSet"]
    end

    subgraph b2World["b2World"]
        WorldBP["broadPhase<br/>b2BroadPhase"]
    end

    WorldBP --> b2BroadPhase
```
*Figure 1: Broad phase subsystem mapping to code entities (`b2BroadPhase`, `b2DynamicTree`, `b2HashSet`).*

Sources: `[src/broad_phase.h:24-34]()`

---

## Dynamic Tree Structure

The `b2DynamicTree` manages hierarchical bounding volumes via an array of `b2TreeNode` elements `[src/dynamic_tree.h:71-75]()`. Leaf nodes correspond to simulation proxies, while internal nodes enclose bounding regions for subtrees `[src/dynamic_tree.h:30-52]()`. 

Nodes utilize bit-packed flags in `flagIndex` to distinguish node types and track movement state:
- `B2_LEAF_NODE`: Indicates the node is a leaf holding shape user data `[src/dynamic_tree.h:19]()`.
- `B2_MOVED_NODE`: Marks a node whose proxy has been updated or shifted `[src/dynamic_tree.h:18]()`.
- `B2_EMPTY_NODE`: Represents an unallocated or deleted node index `[src/dynamic_tree.h:24]()`.

```mermaid
graph TD
    RootNode["b2TreeNode<br/>Index: 0 Root"] --> InternalNode["b2TreeNode<br/>Internal Node"]
    InternalNode --> LeafA["b2TreeNode<br/>B2_LEAF_NODE | Proxy A"]
    InternalNode --> LeafB["b2TreeNode<br/>B2_LEAF_NODE | Proxy B"]
```
*Figure 2: Tree topology connecting `b2TreeNode` structures.*

Sources: `[src/dynamic_tree.h:18-52]()`, `[src/dynamic_tree.h:71-75]()`

---

## Proxy Management and Fat AABBs

Proxies represent shape bounding boxes inside the dynamic trees using the `b2TreeProxy` structure `[src/dynamic_tree.h:55-69]()`. They are referenced across the engine using a packed 32-bit `proxyKey` `[src/broad_phase.h:16-19]()`:

- **Type Encoding**: The lower 2 bits store the `b2BodyType` (`B2_PROXY_TYPE`) `[src/broad_phase.h:17]()`.
- **ID Encoding**: The upper 30 bits store the node index within the target tree (`B2_PROXY_ID`) `[src/broad_phase.h:18]()`.

### Fat AABBs
To minimize tree re-insertions during minor body movements, Box2D uses "fat" AABBs that expand slightly beyond exact shape geometries. When a body updates its position via `b2BroadPhase_MoveProxy`, `b2DynamicTree_MoveProxyInternal` checks if the new bounding box fits entirely within the existing fat bounds `[src/broad_phase.h:43]()`, `[src/dynamic_tree.h:187]()`. If it does, tree topology remains untouched, avoiding costly deletion and re-insertion steps.

Sources: `[src/broad_phase.h:16-19]`, `[src/broad_phase.h:43]`, `[src/dynamic_tree.h:55-69]`, `[src/dynamic_tree.h:187]()`

---

## Incremental Updates and Pair Generation

When bodies move or constraints change, proxies are marked as moved using `b2BroadPhase_MarkProxyMoved` or `b2DynamicTree_MarkProxyMoved` `[src/broad_phase.h:59-64]`, `[src/dynamic_tree.h:194]()`. 

### Gathering Moved Proxies
Rather than updating the entire tree at once, `b2DynamicTree_GatherMovedProxies` inspects internal nodes to find subtrees containing nodes flagged with `B2_MOVED_NODE` `[src/dynamic_tree.h:196]()`. 

```mermaid
graph TD
    MarkMoved["b2BroadPhase_MoveProxy<br/>Mark Proxy Moved"] --> Gather["b2DynamicTree_GatherMovedProxies<br/>Collects Moved Sibling Pairs"]
    Gather --> Flush["b2UpdateBroadPhasePairs<br/>Batch Check & Filter Candidates"]
    Flush --> UpdateSet["b2HashSet / pairSet<br/>Record Active Contact Pairs"]
```
*Figure 3: Data flow for pair generation via dynamic tree movement and candidate flushing.*

### Candidate Flushing
Candidate shape pairs collected from tree overlaps are processed in batches by `b2UpdateBroadPhasePairs` `[src/broad_phase.h:45]()`. This function evaluates candidate overlaps, culls pairs already present in the active contact set (`pairSet`), and validates collision filters, same-body restrictions, sensor states, and custom user filter callbacks.

Sources: `[src/broad_phase.h:33]`, `[src/broad_phase.h:45]`, `[src/broad_phase.h:59-64]`, `[src/dynamic_tree.h:194-196]()`

---

## SAH-Based Rebuilding

To prevent tree degradation over extended simulation time, Box2D supports tree restructuring. 

- **Surface Area Heuristic (SAH)**: When inserting or rebalancing nodes, Box2D evaluates tree cost using perimeter calculations to minimize total bounding box surface area.
- **Incremental Rebuilding**: `b2DynamicTree_Rebuild` reorganizes degraded branches or performs full tree reconstructions, sorting bounding boxes to optimize spatial locality and query depth `[src/dynamic_tree.h:101-126]`, `[src/dynamic_tree.h:191-192]()`.

Sources: `[src/dynamic_tree.h:101-126]`, `[src/dynamic_tree.h:191-192]()`

---

# Page: Narrow Phase

# Narrow Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/manifold.c

</details>



The narrow phase is the stage of collision detection responsible for computing exact contact manifolds between shape pairs that passed broad-phase filtering `[src/contact.c:38-52]()`. In Box2D, narrow-phase computation is integrated into the solver's constraint preparation phase, ensuring that manifolds are updated only for active contacts using the most recent body transforms.

## Overview

The narrow phase computes a `b2LocalManifold` containing:
- Contact normal vector (pointing from shape A to shape B).
- Up to 2 contact points (for 2D manifold stability).
- Penetration depths (separations).
- Unique IDs for each point to support impulse persistence (warm starting).

Sources: `[src/contact.c:38-52]()`, `[include/box2d/collision.h:234-255]()`

## Manifold Function Registry

The narrow phase uses a function pointer registry initialized at startup. For each combination of `b2ShapeType`, the registry stores a specialized manifold function.

```mermaid
graph TD
    subgraph "Registry: s_registers[typeA][typeB]"
        F1["b2CircleManifold"]
        F2["b2CapsuleAndCircleManifold"]
        F3["b2PolygonAndCircleManifold"]
        F4["b2PolygonManifold"]
        F5["b2SegmentAndPolygonManifold"]
    end

    subgraph "Logic Flow"
        Update["b2UpdateContact"]
        Lookup["Lookup Registry"]
        Primary{"Is Primary?"}
        Call["Execute fcn"]
        Swap["Swap Shapes/Normal"]
    end

    Update --> Lookup
    Lookup --> Primary
    Primary -- "Yes" --> Call
    Primary -- "No" --> Swap
    Swap --> Call
```
*(Sources: `[src/contact.c:91-98]()`, `[src/contact.c:173-186]()`, `[src/contact.c:188-246]()`)*

The `primary` flag in `b2ContactRegister` determines if the shapes were provided in the expected order. If `primary` is false, the shapes are swapped before calling the function, and the resulting manifold normal is negated to maintain consistency.

Sources: `[src/contact.c:91-98]()`, `[src/contact.c:173-186]()`, `[src/contact.c:188-246]()`

## The b2LocalManifold Structure

Unlike world-space manifolds used by the solver, the narrow phase functions return a `b2LocalManifold`. This structure facilitates precise collision detection by working in local coordinates where possible.

| Field | Type | Description |
| :--- | :--- | :--- |
| `points` | `b2LocalManifoldPoint[2]` | The contact points. |
| `normal` | `b2Vec2` | The surface normal, usually relative to shape A. |
| `pointCount` | `int32_t` | Number of valid points (0, 1, or 2). |

Each `b2LocalManifoldPoint` contains:
- `point`: The contact point location.
- `separation`: The penetration distance (negative for overlap).
- `id`: A unique 32-bit identifier used to match points across frames for warm starting.

Sources: `[include/box2d/collision.h:234-255]()`, `[src/contact.c:38-52]()`

## Shape-Specific Collision Functions

Box2D implements optimized algorithms for various shape combinations defined in `include/box2d/collision.h` `[include/box2d/collision.h:124-170]()`.

### Circle and Capsule Collisions
These functions typically involve finding the closest points between primitives (point-to-point or point-to-segment).

- **Circle vs Circle**: Computed by `b2CollideCircles`. It calculates the distance between centers and subtracts radii `[src/manifold.c:40-69]()`.
- **Capsule vs Circle**: Computed by `b2CollideCapsuleAndCircle`. It finds the closest point on the capsule's interior segment to the circle center `[src/manifold.c:71-129]()`.
- **Capsule vs Capsule**: Computed by `b2CollideCapsules`. This uses a segment-to-segment distance algorithm `[src/manifold.c:16-38]()`.

### Polygon Collisions
Polygon collision uses the Separating Axis Theorem (SAT) and clipping.

- **Polygon vs Circle**: Computed by `b2CollidePolygonAndCircle`. It identifies the edge of the polygon closest to the circle center or determines if the center is closest to a vertex `[src/manifold.c:131-235]()`.
- **Polygon vs Polygon**: Computed by `b2CollidePolygons`. This is the most complex narrow-phase function, searching for the axis of minimum penetration among all face normals `[src/contact.c:130-134]()`.

### Chain and Segment Collisions
Chain segments require special handling to ensure smooth motion over multi-segment surfaces.

- **Ghost Vertices**: `b2ChainSegment` includes `ghost1` and `ghost2` vertices to clip the collision normal and prevent snagging `[include/box2d/collision.h:185-198]()`.
- **One-Sided Collision**: Chain segments only collide on their right-hand side, determined by winding order `[include/box2d/collision.h:182-184]()`.

Sources: `[src/manifold.c:40-235]()`, `[include/box2d/collision.h:124-198]()`

## GJK and Simplex Cache

For complex shape casts or distance queries, Box2D uses the Gilbert-Johnson-Keerthi (GJK) algorithm along with a simplex cache structure.

```c
typedef struct b2SimplexCache
{
	uint16_t count;
	uint8_t indexA[3];
	uint8_t indexB[3];
} b2SimplexCache;
```

The `b2SimplexCache` is used to "warm start" GJK. By storing the indices of the vertices that formed the final simplex in the previous frame, GJK can often converge in a single iteration if the relative transform has not changed significantly.

Sources: `[include/box2d/collision.h:11-13]()`, `[src/core.h:1-225]()`

## Narrow Phase Data Flow

The following diagram maps the high-level narrow phase concepts to the internal C structures and functions.

```mermaid
graph LR
    subgraph "InputData"
        ShapeA["b2Shape_A"]
        ShapeB["b2Shape_B"]
        XF["b2Transform_B_Rel"]
    end

    subgraph "NarrowPhaseLogic"
        Registry["b2InitializeContactRegisters"]
        Update["b2UpdateContact"]
        Collide["b2CollidePolygonAndCircle"]
    end

    subgraph "OutputData"
        LocalManifold["b2LocalManifold"]
        ContactSim["b2ContactSim"]
    end

    ShapeA --> Update
    ShapeB --> Update
    XF --> Update
    Update --> Collide
    Collide --> LocalManifold
    LocalManifold --> ContactSim
    Registry -.-> Collide
```
*(Sources: `[src/contact.c:144-153]()`, `[src/manifold.c:131-235]()`)*

Sources: `[src/contact.c:144-153]()`, `[src/manifold.c:131-235]()`

## Speculative Collision

Box2D uses "speculative" collision to handle high-speed objects and prevent tunneling. Narrow phase functions check for separation against `B2_SPECULATIVE_DISTANCE`. If shapes are within this distance but not yet touching, a manifold is still generated with a positive `separation` value, allowing the solver to apply predictive impulses `[src/manifold.c:54-57]()`, `[src/manifold.c:114-117]()`.

Sources: `[src/manifold.c:54-57]()`, `[src/manifold.c:114-117]()`

---

# Page: Distance and Time of Impact

# Distance and Time of Impact

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/collision.h
- shared/benchmarks.c
- src/core.h
- src/distance.c
- src/dynamic_tree.c

</details>



This page documents the low-level distance computation and time-of-impact (TOI) algorithms used in Box2D's collision detection system. These algorithms power both spatial queries (distance checks, ray casts, shape casts) and continuous collision detection (CCD) to prevent tunneling.

**Scope**: This page covers the GJK distance algorithm [src/distance.c:421-605](), linear shape casting [src/distance.c:608-693](), and rotational shape casting (TOI) [src/distance.c:695-959](). For information about broad phase spatial queries, see the Broad Phase documentation. For narrow phase manifold generation, see the Narrow Phase documentation.

Sources: [include/box2d/collision.h:27-198](), [src/distance.c:1-959]()

---

## Overview

Box2D provides three fundamental geometric algorithms for collision queries:

1.  **Distance Queries** - Find the closest points and separation distance between two convex shapes using the GJK (Gilbert-Johnson-Keerthi) algorithm.
2.  **Linear Shape Casting** - Move a shape along a linear translation and find when/where it first contacts another shape.
3.  **Time of Impact (TOI)** - Sweep two rotating and translating shapes through time to find their first contact.

All three algorithms work with the `b2ShapeProxy` abstraction [include/box2d/collision.h:42-52](), which represents any convex shape as a point cloud with a radius. This allows the algorithms to work generically with circles, capsules, polygons, and segments.

Sources: [include/box2d/collision.h:42-52](), [src/distance.c:1-959]()

---

## Architecture Overview

This diagram bridges natural language concepts to concrete code entities within the distance and TOI system (`src/distance.c` and `include/box2d/collision.h`).

Title: Distance and TOI Code Architecture

```mermaid
graph TB
    subgraph ClientAPI["Public Collision API"]
        WorldRayCast["b2World_CastRay<br/>(world.c)"]
        WorldShapeCast["b2World_CastShape<br/>(world.c)"]
        DirectDistance["b2ShapeDistance<br/>(src/distance.c)"]
        DirectCast["b2ShapeCast<br/>(src/distance.c)"]
        DirectTOI["b2TimeOfImpact<br/>(src/distance.c)"]
    end
    
    subgraph CoreEngine["Collision Engine"]
        GJKEngine["b2FindSupport<br/>b2ComputeWitnessPoints<br/>(src/distance.c)"]
        LinearCastEngine["b2ShapeCast<br/>(src/distance.c)"]
        TOIEngine["b2GetSweepTransform<br/>b2TimeOfImpact<br/>(src/distance.c)"]
    end
    
    subgraph DataStructures["Data Containers"]
        Proxy["b2ShapeProxy<br/>(include/box2d/collision.h)"]
        Cache["b2SimplexCache<br/>(include/box2d/collision.h)"]
        Sweep["b2Sweep<br/>(include/box2d/collision.h)"]
    end
    
    WorldRayCast --> GJKEngine
    WorldShapeCast --> LinearCastEngine
    DirectDistance --> GJKEngine
    DirectCast --> LinearCastEngine
    DirectTOI --> TOIEngine
    
    GJKEngine --> Proxy
    GJKEngine --> Cache
    LinearCastEngine --> GJKEngine
    TOIEngine --> GJKEngine
    TOIEngine --> Sweep
```

Sources: [include/box2d/collision.h:42-90](), [src/distance.c:14-959]()

---

## Shape Proxy

The `b2ShapeProxy` structure [include/box2d/collision.h:42-52]() is the fundamental abstraction used by all distance and TOI algorithms. It represents any convex shape as a point cloud with an external radius:

```c
typedef struct b2ShapeProxy
{
	b2Vec2 points[B2_MAX_POLYGON_VERTICES];  // Point cloud (up to 8 points)
	int count;                                // Number of points
	float radius;                             // External radius (may be zero)
} b2ShapeProxy;
```

### Shape Representation

| Shape Type | Point Count | Radius | Notes |
| :--- | :--- | :--- | :--- |
| Circle | 1 | Non-zero | Single center point [include/box2d/collision.h:127-132]() |
| Capsule | 2 | Non-zero | Two center points [include/box2d/collision.h:138-146]() |
| Polygon | 3-8 | Zero or non-zero | Convex hull vertices [include/box2d/collision.h:156-170]() |
| Segment | 2 | Zero | Two endpoints [include/box2d/collision.h:175-180]() |

The radius allows shapes to be "rounded". A circle is a single point with radius, a capsule is two points with radius, and a box is four points with zero radius (or non-zero for rounded boxes).

### Creating Proxies

Proxies are created with helper functions:
*   `b2MakeProxy()` - Creates a proxy from points and radius [src/distance.c:108-119]().
*   `b2MakeOffsetProxy()` - Creates a transformed proxy [src/distance.c:121-136]().

Sources: [include/box2d/collision.h:42-180](), [src/distance.c:108-136]()

---

## GJK Distance Algorithm

The distance algorithm computes the minimum distance and closest points between two convex shapes using GJK.

### Algorithm Flow

Title: GJK Distance Computation Flow

```mermaid
flowchart TD
    Start["Start: b2ShapeDistance"] --> TransformB["Transform proxyB into frame A<br/>(src/distance.c)"]
    TransformB --> InitSimplex["Initialize simplex from cache<br/>b2MakeSimplexFromCache"]
    
    InitSimplex --> LoopStart{"Iteration < 20"}
    LoopStart -->|Yes| SolveSimplex["Solve simplex & get direction<br/>b2SolveSimplex2 / b2SolveSimplex3"]
    LoopStart -->|No| ComputeOutput["Compute witness points<br/>b2ComputeWitnessPoints"]
    
    SolveSimplex --> CheckOverlap{"Simplex count = 3?"}
    CheckOverlap -->|Yes| ReturnOverlap["Return overlap<br/>distance = 0"]
    CheckOverlap -->|No| FindSupport["Find support points<br/>b2FindSupport"]
    
    FindSupport --> CheckDuplicate{"Duplicate support vertex?"}
    CheckDuplicate -->|Yes| ComputeOutput
    CheckDuplicate -->|No| AddVertex["Add vertex to simplex"]
    AddVertex --> LoopStart
    
    ComputeOutput --> CacheSimplex["Save to b2SimplexCache<br/>b2MakeSimplexCache"]
    CacheSimplex --> Return["Return b2DistanceOutput"]
```

### Key Components

*   **Support Function** (`b2FindSupport`) - Finds the vertex in a direction [src/distance.c:148-166]().
*   **Simplex Solving** - Determines the closest point on the simplex to the origin using barycentric coordinates [src/distance.c:250-416]().
*   **Witness Points** (`b2ComputeWitnessPoints`) - Computes closest points on each shape [src/distance.c:220-247]().

### Performance: Simplex Caching

The `b2SimplexCache` stores vertex indices from the previous GJK query to warm-start the next query:

```c
typedef struct b2SimplexCache
{
	uint16_t count;        // Number of cached vertices (0-3)
	uint8_t indexA[3];     // Vertex indices on shape A
	uint8_t indexB[3];     // Vertex indices on shape B
} b2SimplexCache;
```

Sources: [include/box2d/collision.h:312-390](), [src/distance.c:148-416]()

---

## Linear Shape Casting

The `b2ShapeCast()` function sweeps a shape along a linear translation to find when/where it first contacts another shape using conservative advancement.

### Algorithm Flow

Title: Linear Shape Cast Execution

```mermaid
flowchart TD
    Start["Start: b2ShapeCast<br/>(src/distance.c)"] --> Init["Initialize fraction = 0<br/>target = totalRadius - slop"]
    Init --> Loop{"Iteration < 20"}
    
    Loop --> Distance["Call b2ShapeDistance<br/>Get current separation"]
    Distance --> CheckInitial{"First iteration &<br/>distance < target?"}
    
    CheckInitial -->|Yes| InitialOverlap["Return hit = true<br/>fraction = 0"]
    CheckInitial -->|No| CheckHit{"distance < target<br/>+ tolerance?"}
    
    CheckHit -->|Yes| ReturnHit["Return hit = true<br/>fraction, point, normal"]
    CheckHit -->|No| CheckApproaching{"Shapes approaching?<br/>dot(normal, translation) < 0"}
    
    CheckApproaching -->|No| ReturnMiss["Return hit = false"]
    CheckApproaching -->|Yes| Advance["Advance transform<br/>fraction += distance / length"]
    
    Advance --> CheckMax{"fraction > maxFraction?"}
    CheckMax -->|Yes| ReturnMiss
    CheckMax -->|No| Loop
```

Sources: [include/box2d/collision.h:57-90](), [src/distance.c:608-693]()

---

## Time of Impact (TOI)

The `b2TimeOfImpact()` function computes the earliest time when two rotating and translating shapes contact, utilizing a sweep representation (`b2Sweep`).

### Sweep Representation

Shapes are interpolated over time using `b2Sweep` [include/box2d/collision.h:440-447]() and evaluated via `b2GetSweepTransform()` [src/distance.c:14-30]().

### TOI Algorithm Flow

Title: Time of Impact (TOI) Sweep Flow

```mermaid
flowchart TD
    Start["Start: b2TimeOfImpact<br/>(src/distance.c)"] --> Init["Initialize t = 0"]
    Init --> LoopStart{"Iteration < 20"}
    
    LoopStart --> GetTransforms["Get transforms at time t:<br/>b2GetSweepTransform"]
    GetTransforms --> SeparatingAxis["Find separating axis<br/>using b2ShapeDistance"]
    
    SeparatingAxis --> CheckOverlap{"Separation < target?"}
    CheckOverlap -->|Yes| ReturnHit["Return state = b2_toiStateHit"]
    CheckOverlap -->|No| CheckAdvance{"Can advance?<br/>-separation < extension"}
    
    CheckAdvance -->|No| ReturnSeparated["Return state = b2_toiStateSeparated"]
    CheckAdvance -->|Yes| ComputeTOI["Compute time step:<br/>toi = -separation / extension"]
    
    ComputeTOI --> AdvanceTime["Advance t = t + toi"]
    AdvanceTime --> CheckMax{"t > maxFraction?"}
    CheckMax -->|Yes| ReturnSeparated
    CheckMax -->|No| LoopStart
```

Sources: [include/box2d/collision.h:438-488](), [src/distance.c:14-30](), [src/distance.c:695-959]()

---

## Performance Considerations

*   **Always reuse simplex caches** between successive distance queries with nearby transforms to reduce GJK iteration counts.
*   **Iteration Limits** are capped at 20 iterations for GJK, linear shape casting, and TOI queries [src/distance.c:464](), [src/distance.c:634](), [src/distance.c:724]().
*   **Cost Hierarchy**: Distance queries are the fastest (~1-5 iterations), followed by linear shape casts, and rotational TOI sweeps being the most computationally intensive.

Sources: [src/distance.c:421-959]()

---

# Page: Collision Filtering

# Collision Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/types.h
- src/shape.c
- src/shape.h

</details>



Collision filtering is a subsystem in Box2D that controls which shapes in the simulation can interact or generate contacts. It prevents unwanted physical interactions (such as a character colliding with its own attachments or ragdoll limbs) and optimizes performance by skipping unnecessary narrow-phase collision checks. Box2D supports 64-bit category and mask bits, group index overrides, and custom filter callbacks.

---

## Collision Filtering Fundamentals

The core filtering data for any shape is encapsulated in the `b2Filter` structure, which defines category membership, collision masks, and group indexing.

```c
typedef struct b2Filter
{
	uint64_t categoryBits;
	uint64_t maskBits;
	int32_t groupIndex;
} b2Filter;
```

- **Category Bits**: Define the classification of the shape using up to 64 independent bit flags. By default, shapes are assigned category `1` (`B2_DEFAULT_CATEGORY_BITS`) [include/box2d/types.h:14-15]().
- **Mask Bits**: Define which categories this shape will accept collisions from. By default, mask bits are set to `UINT64_MAX` [include/box2d/types.h:20-21](), allowing interaction with all categories.
- **Group Index**: Allows explicit grouping overrides. Shapes with the same non-zero group index either always collide (if positive) or never collide (if negative), bypassing category and mask checks entirely.

Sources: [include/box2d/types.h:14-15](), [include/box2d/types.h:20-21](), [src/shape.h:28-28]()

---

## How Collision Filtering Works

When two shapes' bounding boxes overlap in the broad phase, Box2D evaluates whether they should form a contact using the inline function `b2ShouldShapesCollide` [src/shape.h:118-126]().

### Collision Decision Pipeline

```mermaid
flowchart TD
    subgraph "Code Entities"
        A["b2Filter filterA"]
        B["b2Filter filterB"]
        Fn["b2ShouldShapesCollide(filterA, filterB)"]
    end

    A --> Fn
    B --> Fn

    Fn --> GroupCheck{"filterA.groupIndex == filterB.groupIndex\n&& groupIndex != 0?"}
    
    GroupCheck -->|"Yes, > 0"| DoCollide["Return true\n(Collide)"]
    GroupCheck -->|"Yes, < 0"| NoCollide["Return false\n(No Collision)"]
    GroupCheck -->|"No or 0"| BitCheck{"(filterA.maskBits & filterB.categoryBits) != 0\n&&\n(filterA.categoryBits & filterB.maskBits) != 0"}

    BitCheck -->|"Yes"| DoCollide
    BitCheck -->|"No"| NoCollide

    style A fill:#fff
    style B fill:#fff
    style Fn fill:#fff
```

The evaluation follows this deterministic order:
1. **Group Index Override**: If `filterA.groupIndex == filterB.groupIndex` and the index is non-zero, positive indices allow collision and negative indices prohibit it [src/shape.h:120-123]().
2. **Mutual Bitwise Masking**: If group indices do not override, both shapes must mutually match category and mask bits: `(filterA.maskBits & filterB.categoryBits) != 0` and `(filterA.categoryBits & filterB.maskBits) != 0` [src/shape.h:125-125]().

Sources: [src/shape.h:118-126]()

---

## Using Collision Filtering

### Basic Setup via Shape Definitions
When creating a shape, assign filter flags inside `b2ShapeDef`:

```c
b2ShapeDef shapeDef = b2DefaultShapeDef();
shapeDef.filter.categoryBits = 0x0002; // e.g., Player category
shapeDef.filter.maskBits = 0x0001 | 0x0004; // Collide with Terrain and Enemies
```

### Runtime Updates
Filtering properties can be updated dynamically at runtime. When modified, Box2D flags affected shapes and re-evaluates active contacts and sensor overlaps during the subsequent simulation step.

Sources: [src/shape.h:28-28]()

---

## Query Filtering

Spatial queries such as ray casts, shape casts, and overlap queries use the `b2QueryFilter` structure to filter candidate shapes during broad-phase traversal.

```c
typedef struct b2QueryFilter
{
	uint64_t categoryBits;
	uint64_t maskBits;
} b2QueryFilter;
```

The function `b2ShouldQueryCollide` determines whether a query interacts with a shape [src/shape.h:128-131]():

```c
static inline bool b2ShouldQueryCollide( b2Filter shapeFilter, b2QueryFilter queryFilter )
{
	return ( shapeFilter.categoryBits & queryFilter.maskBits ) != 0 && ( shapeFilter.maskBits & queryFilter.categoryBits ) != 0;
}
```

### Query Filtering Flow

```mermaid
flowchart LR
    subgraph "Query Execution"
        Query["b2World_CastRay\n(b2QueryFilter)"]
        Tree["b2DynamicTree Traversal"]
        Shape["b2Shape filter"]
        Check["b2ShouldQueryCollide(shapeFilter, queryFilter)"]
    end

    Query --> Tree
    Tree --> Shape
    Shape --> Check
    Check -->|"True"| Narrow["Perform Narrow-Phase Test"]
    Check -->|"False"| Skip["Skip Shape"]

    style Query fill:#fff
    style Tree fill:#fff
    style Shape fill:#fff
    style Check fill:#fff
```

Sources: [src/shape.h:128-131]()

---

## Implementation Details

- **Contact Lifecycle**: Contacts are instantiated or destroyed based on the output of `b2ShouldShapesCollide` [src/shape.h:118-126]() evaluated during broad-phase pair management.
- **Sensors**: Sensors (`b2Shape.sensorIndex != B2_NULL_INDEX`) [src/shape.h:19-19]() participate in filtering. If filtering excludes a pair, no sensor overlap or begin/end events are triggered for that combination.
- **Custom Filters**: Shapes can also be configured with `enableCustomFiltering` [src/shape.h:43-43]() to hook into user-defined callbacks for complex programmatic rules. This flag is set in `b2ShapeDef` and stored in the `b2Shape` structure [src/shape.c:161-161]().

Sources: [src/shape.c:161-161](), [src/shape.h:19-19](), [src/shape.h:43-43](), [src/shape.h:118-126]()

---

# Page: Multithreading

# Multithreading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/constraint_graph.c
- src/platform.h
- src/scheduler.c

</details>



## Purpose and Scope

This page provides a high-level overview of Box2D's multithreading and task-based parallelism model. Box2D distributes physics workloads across multiple CPU cores using an external task scheduler integration, avoiding self-spawned threads while maintaining simulation determinism.

For deep technical details on configuring schedulers and worker thread guidelines, see [Task System Integration](#4.1). For details on work stealing, parallel solver stages, and constraint coloring, see [Parallel Solving](#4.2).

Sources: [src/scheduler.c:171-199](), [src/constraint_graph.c:15-18]()

## Task System Integration

Box2D integrates with external task systems through callback functions and structures that manage worker distribution. The engine provides a default internal scheduler (`b2Scheduler`) that can be used, or an application can provide its own task enqueue and finish callbacks via `b2SetTaskCallbacks` [src/scheduler.c:226-247]().

The internal `b2Scheduler` creates worker threads (`b2SchedulerWorkerMain`) that continuously try to claim and execute pending tasks [src/scheduler.c:136-169](). Tasks are enqueued using `b2SchedulerEnqueueTask` and waited upon using `b2SchedulerFinishTask` [src/scheduler.c:226-261](). The main thread can also assist in executing tasks while waiting for a specific task to complete [src/scheduler.c:259-261]().

**Diagram: Task System Code Entity Bridge**

```mermaid
graph TD
    subgraph "Box2D Core"
        b2SetTaskCallbacks["b2SetTaskCallbacks"]
        b2EnqueueTaskCallback["b2EnqueueTaskCallback"]
        b2FinishTaskCallback["b2FinishTaskCallback"]
    end

    subgraph "Internal Scheduler (src/scheduler.c)"
        b2CreateScheduler["b2CreateScheduler"] --> b2Scheduler["b2Scheduler"]
        b2Scheduler --> b2SchedulerWorkerMain["b2SchedulerWorkerMain (Worker Thread)"]
        b2SchedulerWorkerMain --> b2SchedulerExecuteOne["b2SchedulerExecuteOne"]
        b2SchedulerExecuteOne --> b2SchedulerTask["b2SchedulerTask"]
        b2SchedulerTask -- "status: b2_schedulerPending, b2_schedulerClaimed, b2_schedulerComplete" --> b2AtomicInt["b2AtomicInt status"]
        b2SchedulerEnqueueTask["b2SchedulerEnqueueTask"] --> b2SchedulerTask
        b2SchedulerFinishTask["b2SchedulerFinishTask"] --> b2SchedulerTask
    end

    subgraph "Platform Primitives (src/platform.h)"
        b2AtomicInt
        b2Semaphore["b2Semaphore"]
        b2Thread["b2Thread"]
        b2Pause["b2Pause"]
    end

    b2SetTaskCallbacks -- "configures" --> b2EnqueueTaskCallback
    b2SetTaskCallbacks -- "configures" --> b2FinishTaskCallback
    b2EnqueueTaskCallback -- "uses" --> b2SchedulerEnqueueTask
    b2FinishTaskCallback -- "uses" --> b2SchedulerFinishTask
    b2SchedulerWorkerMain -- "uses" --> b2Semaphore
    b2SchedulerWorkerMain -- "uses" --> b2Pause
    b2CreateScheduler -- "creates" --> b2Thread
```
Sources: [src/scheduler.c:25-55](), [src/scheduler.c:136-169](), [src/scheduler.c:171-199](), [src/scheduler.c:226-261](), [src/platform.h:60-120]()

For details, see [Task System Integration](#4.1).

## Parallel Solving

The physics solver leverages parallel execution, particularly through constraint graph coloring. This technique assigns constraints (contacts and joints) to different "colors" such that constraints of the same color do not share bodies [src/constraint_graph.c:15-18](). This allows all constraints of a single color to be solved in parallel without data races.

The `b2ConstraintGraph` manages these colors, each containing a `b2BitSet` of bodies and arrays of `b2ContactSim` and `b2JointSim` [src/constraint_graph.c:37-72](). Contacts are added to the graph and assigned a color based on the bodies they connect, with dynamic-dynamic and static-dynamic constraints handled differently to optimize coloring [src/constraint_graph.c:92-159](). The `B2_FORCE_OVERFLOW` macro can be used for debugging to assign all constraints to an overflow color, disabling graph coloring [src/constraint_graph.c:28]().

**Diagram: Constraint Graph Coloring**

```mermaid
graph TD
    subgraph "b2World"
        ConstraintGraph["b2ConstraintGraph"]
    end

    subgraph "Constraint Graph (src/constraint_graph.c)"
        ConstraintGraph --> Colors["colors[B2_GRAPH_COLOR_COUNT]"]
        Colors --> b2GraphColor["b2GraphColor"]
        b2GraphColor --> BodySet["bodySet (b2BitSet)"]
        b2GraphColor --> ContactSims["contactSims (b2ContactSim array)"]
        b2GraphColor --> JointSims["jointSims (b2JointSim array)"]
    end

    subgraph "Constraint Assignment"
        b2AddContactToGraph["b2AddContactToGraph"] --> ConstraintGraph
        b2AddContactToGraph -- "assigns colorIndex" --> b2Contact["b2Contact"]
        b2Contact -- "references" --> b2Body["b2Body"]
        b2Body -- "type: b2_dynamicBody, b2_staticBody" --> b2BodyType["b2BodyType"]
    end

    b2AddContactToGraph -- "updates" --> BodySet
    b2AddContactToGraph -- "adds to" --> ContactSims
```
Sources: [src/constraint_graph.c:15-18](), [src/constraint_graph.c:28](), [src/constraint_graph.c:37-72](), [src/constraint_graph.c:92-159]()

For details, see [Parallel Solving](#4.2).

---

# Page: Task System Integration

# Task System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/types.h
- src/platform.h
- src/scheduler.c

</details>



## Purpose and Scope

This page documents Box2D's callback-based integration mechanism for external task schedulers. Box2D v3.1 does not create or manage its own worker threads internally. Instead, it provides a generic interface via `b2EnqueueTaskCallbackFcn` and `b2FinishTaskCallbackFcn` that allows developers to connect the physics engine to their own task system (such as enkiTS, Intel TBB, or custom job systems) to parallelize simulation work.

For details on how parallel constraint solving works internally, see [Parallel Solving](#4.2). For general information about Box2D's multithreading architecture, see [Multithreading](#4).

Sources: [include/box2d/types.h:23-38]()

## Integration Architecture

Box2D uses a decoupled design where the physics engine requests work to be scheduled through user-provided function pointers. This approach allows Box2D to integrate seamlessly with existing application threading infrastructure without competing for CPU resources.

### Data Flow Diagram

```mermaid
graph TD
    subgraph Application["Application Space"]
        TaskScheduler["User Task Scheduler"]
        WorkerThreads["Worker Thread Pool"]
        UserContext["userTaskContext (b2WorldDef)"]
    end
    
    subgraph Box2D["Box2D Engine Space"]
        WorldStep["b2World_Step()"]
        InternalScheduler["b2Scheduler (Internal)"]
        EnqueueTaskCall["b2EnqueueTaskCallbackFcn"]
        FinishTaskCall["b2FinishTaskCallbackFcn"]
        Box2DTask["b2TaskCallbackFcn"]
    end
    
    WorldStep -- "Calls with task, context, userContext" --> EnqueueTaskCall
    EnqueueTaskCall -- "Returns userTask handle" --> WorldStep
    EnqueueTaskCall -- "Schedules Box2DTask" --> TaskScheduler
    TaskScheduler -- "Dispatches to" --> WorkerThreads
    WorkerThreads -- "Executes" --> Box2DTask
    Box2DTask -- "Performs Box2D work" --> WorldStep
    WorldStep -- "Calls with userTask, userContext" --> FinishTaskCall
    FinishTaskCall -- "Waits for userTask completion" --> TaskScheduler
    TaskScheduler -- "Signals completion" --> FinishTaskCall

    subgraph Internal Scheduler (if no user callbacks)
        InternalScheduler -- "Implements Enqueue/Finish" --> EnqueueTaskCall
        InternalScheduler -- "Implements Enqueue/Finish" --> FinishTaskCall
        InternalScheduler -- "Manages internal threads" --> WorkerThreads
    end

    style Application fill:none
    style Box2D fill:none
    style InternalScheduler fill:none
```

Sources: [include/box2d/types.h:23-38](), [src/scheduler.c:171-261]()

## Task Callback Interface

Box2D defines three key types that form the task system interface in `include/box2d/types.h`.

### b2TaskCallbackFcn
This is the prototype for the internal Box2D work function. Your task system is expected to run this callback on a worker thread exactly once per enqueue.

```c
typedef void b2TaskCallbackFcn( void* taskContext );
```
*   `taskContext`: A pointer provided by Box2D containing internal state for the specific task.

Sources: [include/box2d/types.h:26-27]()

### b2EnqueueTaskCallbackFcn
This function is provided by the user to invoke their task system.

```c
typedef void* b2EnqueueTaskCallbackFcn( b2TaskCallbackFcn* task, void* taskContext,
										void* userContext );
```
*   `task`: The Box2D work function (`b2TaskCallbackFcn`) to be executed.
*   `taskContext`: The pointer that must be passed to `task`.
*   `userContext`: The `userTaskContext` provided in `b2WorldDef`.
*   **Returns**: A pointer to the user's task object (handle). If `NULL` is returned, Box2D assumes the work was executed serially within the callback and will not call `b2FinishTaskCallbackFcn`.

Sources: [include/box2d/types.h:33-34]()

### b2FinishTaskCallbackFcn
This function is called by Box2D when it needs to synchronize and ensure a specific task has completed.

```c
typedef void b2FinishTaskCallbackFcn( void* userTask, void* userContext );
```
*   `userTask`: The handle returned by `b2EnqueueTaskCallbackFcn`.
*   `userContext`: The `userTaskContext` provided in `b2WorldDef`.

Sources: [include/box2d/types.h:37-38]()

## World Configuration

To enable multithreading, you must configure the `workerCount` and provide the task callbacks in the `b2WorldDef` structure during world creation.

| Field | Type | Description |
| :--- | :--- | :--- |
| `workerCount` | `int` | The number of workers for multithreading. Clamped to `[1, B2_MAX_WORKERS]`. If task callbacks are provided, Box2D uses the user-provided system. If no task callbacks are installed, Box2D runs single-threaded with `workerCount` of 1, or uses its internal scheduler if `workerCount > 1`. |
| `enqueueTask` | `b2EnqueueTaskCallbackFcn*` | Function pointer to your task scheduler's enqueue logic. |
| `finishTask` | `b2FinishTaskCallbackFcn*` | Function pointer to your task scheduler's synchronization logic. |
| `userTaskContext` | `void*` | User-provided pointer passed back to the enqueue/finish callbacks. |

**Important Recommendation**: Box2D performs best when using performance cores and accessing a single L3 cache (uniform memory). Efficiency cores and SMT (hyper-threading) provide little benefit and may even harm performance.

Sources: [include/box2d/types.h:161-171]()

## Internal Scheduler (Fallback)

If `enqueueTask` and `finishTask` are `NULL` in `b2WorldDef` but `workerCount` is greater than 1, Box2D will use an internal task scheduler. This scheduler creates `workerCount - 1` background threads and uses a semaphore-based system for task distribution and synchronization.

### Internal Scheduler Components

```mermaid
classDiagram
    class b2Scheduler {
        +b2Thread* threads[B2_MAX_WORKERS]
        +b2SchedulerWorkerContext workerContexts[B2_MAX_WORKERS]
        +int workerCount
        +int threadCount
        +b2SchedulerTask tasks[B2_MAX_TASKS]
        +b2AtomicInt nextSlot
        +b2Semaphore* taskSemaphore
        +b2AtomicInt sleeperCount
        +b2AtomicInt shutdown
        +b2Scheduler* b2CreateScheduler(int workerCount)
        +void b2DestroyScheduler(b2Scheduler* scheduler)
        +void b2ResetScheduler(b2Scheduler* scheduler)
        +void* b2SchedulerEnqueueTask(b2TaskCallbackFcn* task, void* taskContext, void* userContext)
        +void b2SchedulerFinishTask(void* userTask, void* userContext)
    }

    class b2SchedulerTask {
        +b2TaskCallbackFcn* callback
        +void* taskContext
        +b2AtomicInt status
    }

    class b2SchedulerWorkerContext {
        +b2Scheduler* scheduler
        +int threadIndex
    }

    b2Scheduler "1" *-- "B2_MAX_WORKERS" b2Thread : manages
    b2Scheduler "1" *-- "B2_MAX_WORKERS" b2SchedulerWorkerContext : contains
    b2Scheduler "1" *-- "B2_MAX_TASKS" b2SchedulerTask : contains
    b2SchedulerWorkerContext --> b2Scheduler : references
    b2SchedulerTask --> b2TaskCallbackFcn : calls
```

The `b2Scheduler` manages a fixed-size array of `b2SchedulerTask` objects [src/scheduler.c:49](). When `b2SchedulerEnqueueTask` is called, it atomically increments `nextSlot` to get a new task slot, populates the `b2SchedulerTask` with the provided callback and context, and sets its status to `b2_schedulerPending` [src/scheduler.c:226-238](). It then attempts to wake a sleeping worker thread using a semaphore [src/scheduler.c:240-244]().

Worker threads (created in `b2CreateScheduler`) continuously try to claim and execute pending tasks using `b2SchedulerExecuteOne` [src/scheduler.c:111-134](). If no tasks are available, they spin for a short period (`B2_SCHEDULER_SPIN_MILLISECONDS`) before going to sleep on the semaphore [src/scheduler.c:153-167]().

When `b2SchedulerFinishTask` is called, the main thread helps execute any available work while waiting for the target task to complete, preventing the main thread from idling [src/scheduler.c:256-261]().

Sources: [src/scheduler.c:38-55](), [src/scheduler.c:111-134](), [src/scheduler.c:137-169](), [src/scheduler.c:171-197](), [src/scheduler.c:226-247](), [src/scheduler.c:249-261](), [src/platform.h:60-120]()

## Threading Recommendations

*   **Determinism**: To maintain determinism across different thread counts, Box2D uses specific parallel algorithms (like graph coloring). Ensure your task system executes tasks in a deterministic order or handles job dependencies correctly.
*   **Fallback Behavior**: If no task callbacks are provided (`enqueueTask` / `finishTask` are `NULL`) but `workerCount > 1`, Box2D will use its internal scheduler. For production applications, providing a user-defined task system is generally recommended for better integration with the application's overall threading model.
*   **Memory Alignment**: Custom allocators used in multithreaded environments should be alignment-aware to prevent false sharing and meet SIMD memory requirements.

Sources: [include/box2d/types.h:161-171]()

---

# Page: Parallel Solving

# Parallel Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/constraint_graph.c
- src/constraint_graph.h
- src/solver.c

</details>



## Purpose and Scope

This page details Box2D's parallel constraint solving architecture, focusing on the constraint graph's color-based partitioning scheme, lock-free work distribution mechanisms, and parallel execution of solver stages. Box2D uses a data-oriented approach to maximize CPU cache efficiency and multi-core utilization through task-based parallelism.

Sources: [src/constraint_graph.c:15-23](), [src/solver.c:16-18]()

---

## Constraint Graph Coloring

Box2D uses a constraint graph with multi-color partitioning to enable parallel solving. The fundamental principle is that constraints (contacts and joints) within the same color never share dynamic bodies, allowing them to be solved simultaneously without data races or the need for mutexes.

### Graph Structure and Data Flow

```mermaid
graph TD
    Graph["b2ConstraintGraph"] --> Colors["colors[B2_GRAPH_COLOR_COUNT]"]
    Colors --> ColorStruct["b2GraphColor"]
    ColorStruct --> Bitset["bodySet (b2BitSet)"]
    ColorStruct --> ContactSims["contactSims (b2Array)"]
    ColorStruct --> JointSims["jointSims (b2Array)"]

    AddContact["b2AddContactToGraph()"] --> Bitset
    AddContact --> ContactSims
    AddJoint["b2AddJointToGraph()"] --> Bitset
    AddJoint --> JointSims
```
Sources: [src/constraint_graph.h:26-57](), [src/constraint_graph.c:67-183]()

### Color Assignment Logic

When a contact or joint becomes active, it is added to the graph via `b2AddContactToGraph` [src/constraint_graph.c:92-168]() or `b2AddJointToGraph` [src/constraint_graph.h:66](). The engine attempts to find the first color where neither of the two connected bodies is already present in that color's `bodySet` bitset [src/constraint_graph.c:114-126]().

*   **Dynamic-Dynamic Constraints**: These are assigned to colors `0` through `B2_DYNAMIC_COLOR_COUNT - 1` [src/constraint_graph.h:24](), [src/constraint_graph.c:111-126]().
*   **Dynamic-Static Constraints**: These are prioritized into higher color indices (working backwards from the overflow index) to reduce tunneling by solving them earlier or later in the sequence [src/constraint_graph.c:128-159]().
*   **Overflow**: If a constraint cannot fit into any of the available colors (e.g., a body has more than `B2_GRAPH_COLOR_COUNT` unique neighbors), it is placed in the `B2_OVERFLOW_INDEX` color [src/constraint_graph.h:18-20](), [src/constraint_graph.c:99](). Overflow constraints are solved sequentially on a single thread to ensure correctness.

Sources: [src/constraint_graph.c:92-168](), [src/constraint_graph.h:18-25]()

---

## Solver Stage Pipeline

The simulation step is divided into discrete stages. Many of these stages are parallelized using a task-based system where work is divided into solver block units.

### Parallel Execution Flow

```mermaid
graph TD
    IntVel["b2IntegrateVelocitiesTask"] --> Blocks["b2SolverBlock"]
    PrepContacts["b2PrepareContactsTask"] --> Blocks
    SolveContacts["b2SolveContactsTask"] --> Blocks
    IntPos["b2IntegratePositionsTask"] --> Blocks
    Blocks --> Context["b2StepContext"]
```
Sources: [src/solver.c:40-83](), [src/solver.c:88-135]()

### Key Solver Tasks

1.  **Velocity Integration**: `b2IntegrateVelocitiesTask` applies gravity, forces, and damping to all awake bodies in parallel [src/solver.c:40-83]().
2.  **Constraint Preparation**: Prepares mass matrices and initial scalars for the solver, organized by graph color. This involves functions like `b2PrepareContactsTask` (not shown in provided code, but implied by `b2ContactSim` usage).
3.  **Iterative Solving**: Executes the core impulse-based solver where blocks of constraints are processed in parallel per color. This involves functions like `b2SolveContactsTask` (not shown in provided code, but implied by `b2ContactSim` usage).
4.  **Position Integration**: `b2IntegratePositionsTask` updates body transforms based on final velocities and handles motion locking [src/solver.c:88-135]().

Sources: [src/solver.c:40-83](), [src/solver.c:88-135]()

---

## Lock-Free Work Stealing

Box2D utilizes a custom synchronization mechanism to distribute blocks to worker threads without heavy mutex contention.

### Atomic Synchronization

The engine uses platform-specific `pause` or `yield` instructions (not explicitly shown in the provided `solver.c` snippet, but part of the `platform.h` and task system integration) to implement efficient busy-waiting for worker threads. The `b2WorkerContext` structure tracks worker state and task context across threads [src/solver.c:32-37]().

Sources: [src/solver.c:32-37]()

---

## Performance Characteristics

Multithreaded simulation in Box2D is designed for high-performance scenarios on multi-core hardware:

| Feature | Implementation Detail |
| :--- | :--- |
| **Determinism** | Parallel solving is deterministic because graph coloring prevents race conditions on body states [src/constraint_graph.c:15-23](). |
| **Cache Locality** | `b2ContactSim` and `b2JointSim` are stored in contiguous arrays per color (`contactSims`, `jointSims`), ensuring sequential memory access [src/constraint_graph.h:39-40](). |
| **Load Balancing** | Work is distributed via task schedulers (such as enkiTS), allowing the engine to scale with available CPU cores [src/solver.c:16](). |
| **Kinematic Bodies** | Kinematic bodies are treated similarly to dynamic bodies in graph coloring to avoid multi-threaded write contention on shared states [src/constraint_graph.c:19-23](). |

Sources: [src/constraint_graph.c:15-23](), [src/constraint_graph.h:39-40](), [src/solver.c:16]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/types.h
- samples/sample_events.cpp

</details>



The Event System provides notification of significant physics events that occur during simulation, such as collisions beginning or ending, sensor overlaps, joint constraint violations, and body movements. This system allows applications to respond to physics interactions without polling or querying the world state continuously.

For information about configuring which shapes generate events, see the Shape API documentation. For details about the simulation pipeline that generates these events, see [Simulation Pipeline](#2.2).

## Purpose and Scope

The Event System buffers physics events during each simulation step and makes them available for querying after the step completes. Events are generated automatically by the solver and collision detection systems, then aggregated into arrays that can be efficiently retrieved by user code.

**Key Characteristics:**
- Events are buffered during `b2World_Step` execution.
- All event data is transient and only valid until the next world step.
- Events must be processed immediately after stepping.
- Event generation can be controlled per-shape or per-body.

Sources: [include/box2d/types.h:104-180]()

## Event Types

Box2D generates four categories of events, each providing different information about physics interactions. For detailed structural definitions of these events, see [Event Types](#5.1).

### Contact Events
Contact events notify when shapes collide, separate, or experience significant impact forces.
- **Begin Touch**: Shapes start overlapping.
- **End Touch**: Shapes stop overlapping.
- **Hit**: High-velocity collision impact based on `hitEventThreshold` [include/box2d/types.h:125-125]().

### Sensor Events
Sensor events occur when shapes overlap with sensor shapes (shapes marked with `isSensor = true`).
- **Sensor Begin Touch**: Shape enters sensor volume.
- **Sensor End Touch**: Shape exits sensor volume.

### Body Move Events
Body move events report the final transform of every body that was awake during the simulation step. This is useful for synchronizing rendering or game logic with physics transforms.

### Joint Events
Joint events occur when constraint forces or torques exceed configured thresholds (`forceThreshold` and `torqueThreshold`).

Sources: [include/box2d/types.h:104-180]()

## Event Lifecycle

The following diagram illustrates the flow from simulation triggers to application handling.

**Event Pipeline Overview**
```mermaid
graph LR
    subgraph "World Step Execution [b2World_Step]"
        A["Collision Detection"]
        B["Constraint Solver"]
        C["Body Integration"]
        D["Event Buffering"]
    end
    
    subgraph "Event Retrieval API"
        E["b2World_GetContactEvents"]
        F["b2World_GetSensorEvents"]
        G["b2World_GetBodyEvents"]
        H["b2World_GetJointEvents"]
    end
    
    subgraph "Application Logic"
        I["Validate IDs"]
        J["Sync Transforms"]
        K["Game Logic"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
    E --> I
    F --> I
    G --> J
    H --> K
```

Events are generated and buffered during various stages of `b2World_Step`. The process is deterministic and thread-safe, with worker threads accumulating events into thread-local buffers that are aggregated at the end of the step.

Sources: [include/box2d/types.h:161-170]()

## Retrieving and Handling Events

Events are retrieved from the world after the simulation step. Because Box2D uses an ID-based system, event structures like `b2ContactBeginTouchEvent` contain `b2ShapeId` handles rather than direct pointers.

### Event Retrieval Functions
- `b2World_GetContactEvents`: Returns `b2ContactEvents` containing begin, end, and hit arrays.
- `b2World_GetSensorEvents`: Returns `b2SensorEvents` for sensor overlaps.
- `b2World_GetBodyEvents`: Returns `b2BodyEvents` for transform synchronization.
- `b2World_GetJointEvents`: Returns `b2JointEvents` for broken or stressed joints.

### Data-to-Code Mapping
The following diagram maps high-level event concepts to the specific C structures and retrieval functions in the API.

**Event System Entity Mapping**
```mermaid
classDiagram
    class b2World {
        +b2World_GetContactEvents()
        +b2World_GetSensorEvents()
        +b2World_GetBodyEvents()
        +b2World_GetJointEvents()
    }
    class b2ContactEvents {
        +b2ContactBeginTouchEvent* beginEvents
        +b2ContactHitEvent* hitEvents
        +b2ContactEndTouchEvent* endEvents
    }
    class b2SensorEvents {
        +b2SensorBeginTouchEvent* beginEvents
        +b2SensorEndTouchEvent* endEvents
    }
    class b2BodyEvents {
        +b2BodyMoveEvent* moveEvents
    }
    class b2JointEvents {
        +b2JointLimitEvent* limitEvents
        +b2JointMotorEvent* motorEvents
        +b2JointBreakEvent* breakEvents
    }
    
    b2World ..> b2ContactEvents : returns
    b2World ..> b2SensorEvents : returns
    b2World ..> b2BodyEvents : returns
    b2World ..> b2JointEvents : returns
    b2ContactEvents *-- b2ContactBeginTouchEvent
    b2ContactEvents *-- b2ContactHitEvent
    b2ContactEvents *-- b2ContactEndTouchEvent
    b2SensorEvents *-- b2SensorBeginTouchEvent
    b2SensorEvents *-- b2SensorEndTouchEvent
    b2BodyEvents *-- b2BodyMoveEvent
    b2JointEvents *-- b2JointLimitEvent
    b2JointEvents *-- b2JointMotorEvent
    b2JointEvents *-- b2JointBreakEvent
```

For detailed implementation patterns, including how to safely validate transient references and use the move event array for transform synchronization, see [Event Handling](#5.2).

Sources: [samples/sample_events.cpp:263-264]()

## Enabling Event Generation

Event generation is controlled at the shape and body level. By default, most events are disabled to save performance.

- **Shape Level**: Set `enableContactEvents`, `enableHitEvents`, or `enableSensorEvents` in `b2ShapeDef`.
- **World Thresholds**: Global settings like `hitEventThreshold` in `b2WorldDef` [include/box2d/types.h:125-125]() control the sensitivity of hit events.
- **Body Level**: `Human_EnableSensorEvents` [samples/sample_events.cpp:194-194]() can be used to enable sensor events for all shapes on a body.

Sources: [include/box2d/types.h:104-180](), [samples/sample_events.cpp:140-143]()

## Performance and Threading

Box2D v3.x uses a multi-threaded event buffering system. During the `b2World_Step`, worker threads record events into internal buffers. These are merged into a single contiguous array for the user.

- **Deterministic**: Events are sorted or aggregated in a way that ensures cross-platform determinism.
- **Minimal Allocation**: Event buffers are reused across steps to minimize heap churn.
- **Parallel Friendly**: Retrieval of events is a simple pointer return, allowing users to process events in parallel in their own task systems.

Sources: [include/box2d/types.h:161-170]()

---

# Page: Event Types

# Event Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/types.h
- src/sensor.h

</details>



## Purpose and Scope

This page documents the different event types provided by Box2D's event system. Box2D generates events during physics simulation to notify applications about important state changes: when contacts begin or end, when objects move, when sensors detect overlaps, and when joints experience significant forces or torques.

In Box2D v3.1, the event system has been expanded to provide more geometric detail (such as manifolds in contact events) and improved sensor handling. For information about retrieving and processing these events, see Event Handling.

## Event Categories

Box2D provides four categories of events, each serving a distinct purpose in simulation feedback:

```mermaid
graph TB
    subgraph EventSystem["Event System"]
        ContactEvents["Contact Events<br/>b2ContactEvents"]
        SensorEvents["Sensor Events<br/>b2SensorEvents"]
        BodyEvents["Body Move Events<br/>b2BodyEvents"]
        JointEvents["Joint Events<br/>b2JointEvents"]
    end
    
    subgraph ContactTypes["Contact Event Types"]
        BeginTouch["Begin Touch<br/>b2ContactBeginTouchEvent"]
        EndTouch["End Touch<br/>b2ContactEndTouchEvent"]
        Hit["Hit Event<br/>b2ContactHitEvent"]
    end
    
    subgraph SensorTypes["Sensor Event Types"]
        SensorBegin["Begin Touch<br/>b2SensorBeginTouchEvent"]
        SensorEnd["End Touch<br/>b2SensorEndTouchEvent"]
    end
    
    subgraph BodyTypes["Body Event Types"]
        BodyMove["Body Moved<br/>b2BodyMoveEvent"]
    end
    
    subgraph JointTypes["Joint Event Types"]
        JointEvent["Force/Torque Threshold<br/>b2JointEvent"]
    end
    
    ContactEvents --> ContactTypes
    SensorEvents --> SensorTypes
    BodyEvents --> BodyTypes
    JointEvents --> JointTypes
```

**Sources:** [include/box2d/types.h:1008-1039]()

## Contact Events

Contact events notify the application about collision state changes between non-sensor shapes. Three types of contact events exist, each capturing a different aspect of collision interaction.

### Contact Begin Touch Event

Generated when two shapes begin touching. This occurs when shapes that were previously separated come into contact.

**Structure: `b2ContactBeginTouchEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `shapeIdA` | `b2ShapeId` | First shape in the contact pair |
| `shapeIdB` | `b2ShapeId` | Second shape in the contact pair |
| `manifold` | `b2Manifold` | Contact manifold containing contact points, normals, and penetration depths |

The manifold provides detailed geometric information about the contact, including the contact normal (pointing from A to B) and up to two contact points with their separation distances.

**Sources:** [include/box2d/types.h:910-922]()

### Contact End Touch Event

Generated when two shapes stop touching. This occurs when shapes separate after being in contact.

**Structure: `b2ContactEndTouchEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `shapeIdA` | `b2ShapeId` | First shape in the contact pair |
| `shapeIdB` | `b2ShapeId` | Second shape in the contact pair |

Unlike the begin event, the end event in v3.1 does not provide a manifold as the shapes are no longer in contact.

**Sources:** [include/box2d/types.h:924-932]()

### Contact Hit Event

Generated when shapes collide with sufficient velocity to exceed the hit event threshold. This is useful for detecting significant impacts that might trigger sound effects, particle effects, or damage calculations.

**Structure: `b2ContactHitEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `shapeIdA` | `b2ShapeId` | First shape in the contact pair |
| `shapeIdB` | `b2ShapeId` | Second shape in the contact pair |
| `point` | `b2Vec2` | World space point where the hit occurred |
| `normal` | `b2Vec2` | Contact normal at the hit point (from A to B) |
| `approachSpeed` | `float` | Relative approach speed in meters per second |

The approach speed represents how fast the shapes were moving toward each other at impact. The hit event threshold can be configured via `b2WorldDef::hitEventThreshold` [include/box2d/types.h:124-125]() or adjusted dynamically.

**Sources:** [include/box2d/types.h:938-952]()

### Enabling Contact Events

Contact events must be explicitly enabled on shapes via `b2ShapeDef`. By default, shapes do not generate contact events.

```mermaid
graph LR
    ShapeCreation["b2ShapeDef"]
    EnableContactEvents["enableContactEvents = true"]
    EnableHitEvents["enableHitEvents = true"]
    
    ContactBeginEnd["Begin/End Touch Events"]
    HitEvents["Hit Events"]
    
    ShapeCreation --> EnableContactEvents
    ShapeCreation --> EnableHitEvents
    EnableContactEvents --> ContactBeginEnd
    EnableHitEvents --> HitEvents
```

**Sources:** [include/box2d/types.h:1-194]()

## Sensor Events

Sensor events notify the application when shapes overlap with sensor shapes. Sensors are special shapes that detect overlaps but do not generate collision responses.

### Sensor Begin Touch Event

Generated when a shape begins overlapping a sensor shape.

**Structure: `b2SensorBeginTouchEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `sensorShapeId` | `b2ShapeId` | The sensor shape detecting the overlap |
| `visitorShapeId` | `b2ShapeId` | The shape overlapping the sensor |

**Sources:** [include/box2d/types.h:954-966]()

### Sensor End Touch Event

Generated when a shape stops overlapping a sensor shape.

**Structure: `b2SensorEndTouchEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `sensorShapeId` | `b2ShapeId` | The sensor shape that was detecting the overlap |
| `visitorShapeId` | `b2ShapeId` | The shape that exited the sensor |

**Sources:** [include/box2d/types.h:968-980]()

### Enabling Sensor Events

Sensor events must be explicitly enabled using `b2ShapeDef::enableSensorEvents`. Creating a sensor shape (`isSensor = true`) alone is not sufficient to generate events; the engine requires the flag to be set to populate the event buffers.

**Sources:** [include/box2d/types.h:1-194]()

## Body Move Events

Body move events notify the application when awake dynamic or kinematic bodies move during the simulation step. This is the primary way to synchronize game engine transforms with Box2D simulation results.

**Structure: `b2BodyMoveEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `transform` | `b2Transform` | The body's new world transform (position and rotation) |
| `bodyId` | `b2BodyId` | Identifier for the body that moved |
| `userData` | `void*` | User data pointer from the body definition |
| `fellAsleep` | `bool` | True if the body transitioned to sleeping state during this step |

**Sources:** [include/box2d/types.h:982-991]()

## Joint Events

Joint events notify the application when joints experience forces or torques that exceed configured thresholds.

**Structure: `b2JointEvent`**

| Field | Type | Description |
|-------|------|-------------|
| `jointId` | `b2JointId` | Identifier for the joint generating the event |
| `force` | `float` | Current constraint force magnitude in Newtons |
| `torque` | `float` | Current constraint torque magnitude in Newton-meters |

Joint events are only generated for joints where the force exceeds `forceThreshold` or the torque exceeds `torqueThreshold`.

**Sources:** [include/box2d/types.h:993-1006]()

## Event Container Structures

Events are retrieved in batches using container structures that provide direct array access.

```mermaid
graph TB
    WorldStep["b2World_Step()"]
    
    subgraph EventGeneration["Event Generation Phase"]
        GenerateContact["Generate Contact Events"]
        GenerateSensor["Generate Sensor Events"]
        GenerateBody["Generate Body Move Events"]
        GenerateJoint["Generate Joint Events"]
    end
    
    subgraph EventBuffers["Internal Event Buffers"]
        ContactBuffer["Contact Event Arrays"]
        SensorBuffer["Sensor Event Arrays"]
        BodyBuffer["Body Move Event Array"]
        JointBuffer["Joint Event Array"]
    end
    
    subgraph EventContainers["Event Container Accessors"]
        ContactEvents["b2ContactEvents<br/>b2World_GetContactEvents()"]
        SensorEvents["b2SensorEvents<br/>b2World_GetSensorEvents()"]
        BodyEvents["b2BodyEvents<br/>b2World_GetBodyEvents()"]
        JointEvents["b2JointEvents<br/>b2World_GetJointEvents()"]
    end
    
    WorldStep --> EventGeneration
    GenerateContact --> ContactBuffer
    GenerateSensor --> SensorBuffer
    GenerateBody --> BodyBuffer
    GenerateJoint --> JointBuffer
    
    ContactBuffer --> ContactEvents
    SensorBuffer --> SensorEvents
    BodyBuffer --> BodyEvents
    JointBuffer --> JointEvents
```

**Sources:** [include/box2d/types.h:1008-1039]()

### b2ContactEvents
| Field | Type |
|-------|------|
| `beginEvents` | `b2ContactBeginTouchEvent*` |
| `beginCount` | `int` |
| `endEvents` | `b2ContactEndTouchEvent*` |
| `endCount` | `int` |
| `hitEvents` | `b2ContactHitEvent*` |
| `hitCount` | `int` |

**Sources:** [include/box2d/types.h:1018-1027]()

### b2SensorEvents
| Field | Type |
|-------|------|
| `beginEvents` | `b2SensorBeginTouchEvent*` |
| `beginCount` | `int` |
| `endEvents` | `b2SensorEndTouchEvent*` |
| `endCount` | `int` |

**Sources:** [include/box2d/types.h:1008-1016]()

## Event Generation Implementation

The engine handles sensor events using a double-buffered approach and a specialized task. `b2OverlapSensors` [src/sensor.h:47-47]() dispatches `b2SensorTask` [src/sensor.c:135-135](). This task:
1. Swaps `overlaps1` and `overlaps2` buffers [src/sensor.c:151-154]().
2. Queries the broad-phase dynamic trees for overlaps [src/sensor.c:191-193]().
3. Performs narrow-phase distance checks via `b2ShapeDistance` [src/sensor.c:105-105]().
4. Sorts and compares overlap lists to determine if `eventBits` should be set [src/sensor.c:196-233]().

```mermaid
graph TB
    subgraph NaturalLanguage["Sensor Overlap System"]
        OverlapProc["Process Sensor Overlaps"]
    end

    subgraph CodeSpace["Code Entities"]
        OverlapSensors["b2OverlapSensors"]
        SensorTask["b2SensorTask"]
        ShapeDistance["b2ShapeDistance"]
        CompareVisitors["b2CompareVisitors"]
    end

    OverlapProc --> OverlapSensors
    OverlapSensors --> SensorTask
    SensorTask --> ShapeDistance
    SensorTask --> CompareVisitors
```

**Sources:** [src/sensor.c:100-235](), [src/sensor.h:1-49]()

## Event Data Transience

**Critical Warning:** All event data is transient and only valid until the next call to `b2World_Step()` or world destruction.

- The event container structures returned by the API contain pointers to internal world buffers.
- Applications must copy any event data they wish to keep beyond the current frame.
- IDs in events (like `b2ShapeId`) should be validated using `b2Shape_IsValid()` before use, especially in end events where the shape might have been destroyed.

**Sources:** [include/box2d/types.h:1008-1039](), [src/sensor.h:1-49]()

---

# Page: Event Handling

# Event Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/sample_events.cpp
- src/core.c
- src/physics_world.c

</details>



## Purpose and Scope

Event handling in Box2D provides a mechanism for applications to observe and respond to significant simulation occurrences during each world step. The event system generates notifications for contacts, sensor overlaps, joint forces, and body movements. This document explains how to retrieve and safely process these events after calling `b2World_Step`, including the use of friction and restitution mixing callbacks and multi-threaded event buffering.

For information about the different event types and their structures, see Event Types.

## Overview

Box2D buffers events during the physics step across multiple worker threads and makes them available for retrieval immediately after `b2World_Step` returns. Events are **transient** — they exist only until the next world step. Applications must process all relevant events before the next step or risk losing the data. Internally, worker contexts utilize bitsets and dedicated arrays to collect contacts, hit events, joint states, and sensor hits during parallel execution [src/physics_world.c:101-123]().

```mermaid
graph LR
    App["Application"]
    Step["b2World_Step"]
    Gen["b2CreateWorkerContexts<br/>(Internal Buffering)"]
    Query["Event Query Functions"]
    Events["Transient Event Arrays"]
    
    App -->|"1. Call"| Step
    Step -->|"2. Initialize"| Gen
    Gen -->|"3. Buffer during step"| Events
    Step -->|"4. Returns"| App
    App -->|"5. Query"| Query
    Query -->|"6. Returns"| Events
    Events -.->|"7. Cleared on next step"| Step
```

**Diagram: Event Lifecycle Flow**

Sources: [src/physics_world.c:101-123](), [samples/sample_events.cpp:254-265]()

## Event Retrieval Functions

After stepping the world, applications retrieve events using world-level query functions. Each function returns a structure containing an array and count.

| Function | Return Type | Description |
|----------|-------------|-------------|
| `b2World_GetContactEvents` | `b2ContactEvents` | Contact begin, end, and hit events |
| `b2World_GetSensorEvents` | `b2SensorEvents` | Sensor begin and end touch events |
| `b2World_GetBodyEvents` | `b2BodyEvents` | Body movement events for moved bodies |
| `b2World_GetJointEvents` | `b2JointEvents` | Joint force/torque threshold events |

```mermaid
graph TD
    World["b2WorldId"]
    
    subgraph QueryAPI["Event Query API"]
    GetContact["b2World_GetContactEvents"]
    GetSensor["b2World_GetSensorEvents"]
    GetBody["b2World_GetBodyEvents"]
    GetJoint["b2World_GetJointEvents"]
    end
    
    subgraph EventStructs["Event Result Structures"]
    ContactStruct["b2ContactEvents"]
    SensorStruct["b2SensorEvents"]
    BodyStruct["b2BodyEvents"]
    JointStruct["b2JointEvents"]
    end
    
    World --> GetContact
    World --> GetSensor
    World --> GetBody
    World --> GetJoint
    
    GetContact -->|Returns| ContactStruct
    GetSensor -->|Returns| SensorStruct
    GetBody -->|Returns| BodyStruct
    GetJoint -->|Returns| JointStruct
```

**Diagram: Event Retrieval Architecture**

Sources: [src/physics_world.c:42-87]()

## Contact Events

Contact events track collisions between non-sensor shapes. Three event types exist within the `b2ContactEvents` structure.

### b2ContactBeginTouchEvent

Generated when two shapes start touching. This event provides the manifold (normal and points) at the moment of impact.

### b2ContactEndTouchEvent

Generated when two shapes stop touching. This occurs when shapes separate or when a body/shape is destroyed.

### b2ContactHitEvent

Generated when contact velocity exceeds `b2WorldDef::hitEventThreshold`. This is optimized for impact sounds and effects.

```c
// Example: Processing contact events retrieved from the world
b2ContactEvents events = b2World_GetContactEvents(worldId);

for (int i = 0; i < events.hitCount; ++i)
{
    b2ContactHitEvent* hit = events.hitEvents + i;
    if (hit->approachSpeed > 5.0f)
    {
        // Play impact sound based on velocity
    }
}
```

Sources: [src/physics_world.c:144-156]()

## Sensor Events

Sensor events track overlaps with sensor shapes. Sensors do not generate collision responses but provide notifications.

### b2SensorBeginTouchEvent & b2SensorEndTouchEvent

These events track when a visitor shape enters or leaves a sensor shape.

**Note:** Sensor events must be explicitly enabled on the shape definition via `b2ShapeDef::enableSensorEvents = true` [samples/sample_events.cpp:140-141]().

```c
// Example: Sensor event handling in samples
b2SensorEvents sensorEvents = b2World_GetSensorEvents( m_worldId );
for ( int i = 0; i < sensorEvents.beginCount; ++i )
{
    b2SensorBeginTouchEvent event = sensorEvents.beginEvents[i];
    b2ShapeId visitorId = event.visitorShapeId;
    b2BodyId bodyId = b2Shape_GetBody( visitorId );
    // Handle entry...
}
```

Sources: [samples/sample_events.cpp:137-145](), [samples/sample_events.cpp:265-271]()

## Body Move Events

Body move events are generated for bodies that move during the simulation step. This is the primary mechanism to synchronize external game engine transforms with Box2D.

### b2BodyMoveEvent

**Key Fields:**
- `transform`: The new world transform of the body.
- `bodyId`: The body that moved.
- `userData`: The body's user data, cached for fast access.
- `fellAsleep`: Set to true if the body went to sleep during this step.

```c
// Synchronization loop
b2BodyEvents events = b2World_GetBodyEvents(worldId);
for (int i = 0; i < events.moveCount; ++i)
{
    b2BodyMoveEvent* event = events.moveEvents + i;
    MyGameObject* gameObj = (MyGameObject*)event->userData;
    gameObj->SetTransform(event->transform);
}
```

Sources: [src/physics_world.c:101-123]()

## Material Mixing Callbacks

Box2D supports custom logic for how friction and restitution are calculated when two shapes collide. These are configured via `b2WorldDef`.

- **b2FrictionCallback**: Customizes friction mixing.
- **b2RestitutionCallback**: Customizes restitution mixing.

**Warning:** These callbacks are invoked from worker threads during parallel simulation phases. They must be thread-safe and must not modify Box2D or application state during execution.

```mermaid
graph TD
    subgraph ThreadingModel["Worker Threads (Parallel)"]
    Mixing["b2FrictionCallback<br/>b2RestitutionCallback"]
    end
    
    subgraph MainThread["Main Thread (Serial)"]
    Step["b2World_Step"]
    GetEvents["b2World_GetContactEvents<br/>b2World_GetBodyEvents"]
    end
    
    Step --> Mixing
    Mixing --> Step
    Step -->|"Step Finishes"| GetEvents
```

**Diagram: Callback vs Event Execution Context**

Sources: [src/physics_world.c:101-142]()

## Event Data Validation

Because events are retrieved *after* the simulation step, it is possible that an object involved in an event was destroyed (e.g., by a different event handler or application logic). Applications **must** validate IDs before using them.

| ID Type | Validation Function |
|---------|---------------------|
| `b2WorldId` | `b2World_IsValid` |
| `b2BodyId` | `b2Body_IsValid` |
| `b2ShapeId` | `b2Shape_IsValid` |
| `b2JointId` | `b2Joint_IsValid` |

```c
b2SensorEvents sensorEvents = b2World_GetSensorEvents(worldId);
for (int i = 0; i < sensorEvents.beginCount; ++i)
{
    b2SensorBeginTouchEvent* event = sensorEvents.beginEvents + i;
    // Validate IDs before use
    if (b2Shape_IsValid(event->visitorShapeId) && b2Shape_IsValid(event->sensorShapeId))
    {
        // Safe to process
    }
}
```

Sources: [src/physics_world.c:58-65](), [samples/sample_events.cpp:265-271]()

## Summary of Thresholds

Event generation is governed by configuration thresholds defined in `b2WorldDef` during `b2CreateWorld`:

- **Restitution Threshold**: Controls the minimum relative velocity required for bounce events.
- **Hit Event Threshold**: `hitEventThreshold` controls when `b2ContactHitEvent` is triggered [src/physics_world.c:151]().
- **Joint Thresholds**: Force and torque thresholds in joint definitions trigger `b2JointEvents`.

Sources: [src/physics_world.c:144-156]()

---

# Page: Continuous Collision Detection

# Continuous Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/sample_continuous.cpp
- samples/sample_shapes.cpp
- src/distance.c
- src/solver.c

</details>



Continuous Collision Detection (CCD) in Box2D is a mechanism designed to prevent fast-moving objects from "tunneling" (passing through) other objects between simulation steps. This is achieved by calculating the exact time of impact (TOI) during a body's trajectory.

## The Tunneling Problem

In discrete simulation, objects move in jumps. If an object is moving fast enough or an obstacle is thin enough, the object may be on one side of the obstacle at time $t$ and on the other side at $t + \Delta t$ without ever overlapping.

```mermaid
sequenceDiagram
    title "Discrete vs Continuous Collision"
    participant "Fast Object" as obj
    participant "Thin Obstacle" as wall
    
    Note over obj,wall: Discrete Step: Frame 1 (Before)
    Note over obj,wall: Discrete Step: Frame 2 (After)
    Note over obj,wall: Result: Tunneling (No Collision)
    
    rect rgb(240, 240, 240)
    Note over obj,wall: CCD Step: Calculate Sweep
    obj->>wall: Intersection at TOI 0.5
    Note over obj,wall: Result: Collision detected at wall surface
    end
```

Sources:
- [include/box2d/types.h:119-121]()
- [src/solver.c:385-502]()

## Core Mechanisms

Box2D v3 employs several strategies to handle continuous motion effectively while maintaining performance.

### 1. Speculative Collision
While traditional CCD performs sub-stepping, Box2D also utilizes speculative collision in the solver. By increasing the AABB of moving bodies, the engine can create contact constraints for objects that *might* collide, allowing the solver to push them apart before tunneling occurs.

### 2. Time of Impact (TOI) Solver
The TOI solver computes the fraction of the time step $[0, 1]$ at which two shapes first touch. This is handled by `b2TimeOfImpact` using a combination of the GJK algorithm and a root-finding method (Secant or Newton's method).

```mermaid
flowchart LR
    subgraph "TOI Logic Space"
        A["b2Sweep"] --> B["b2ShapeDistance"]
        B --> C["b2SeparatingFunction"]
        C --> D["Root Finder"]
        D --> E["b2TOIOutput"]
    end

    subgraph "Code Entity Space"
        direction TB
        F["b2TimeOfImpact()"]
        G["b2Distance()"]
        H["b2SimplexCache"]
        
        F -.-> G
        G -.-> H
    end
```

Sources:
- [src/distance.c:660-700]()
- [src/distance.c:833-850]()
- [include/box2d/collision.h:373-394]()

### 3. Bullet Bodies
By default, dynamic bodies only perform CCD against static geometry to save performance. Marking a body as a "bullet" via `b2BodyDef.isBullet` enables CCD against other dynamic and kinematic bodies.

```c
typedef struct b2BodyDef
{
    // ...
    /// Is this a fast moving body that should be prevented from tunneling through
    /// other moving bodies? 
    bool isBullet;
    // ...
} b2BodyDef;
```

Sources:
- [include/box2d/types.h:230-234]()
- [src/solver.c:622-644]()
- [samples/sample_continuous.cpp:89]()

## Fast Rotation Handling
Fast rotation can cause tunneling even if linear velocity is low. Box2D accounts for angular velocity by including it in the `b2Sweep` structure, which tracks both linear centers (`c1`, `c2`) and rotations (`q1`, `q2`) across a time step. The `b2BodyDef::allowFastRotation` flag can be set to disable angular speed capping for specific bodies, allowing them to spin faster without being clamped, which is useful for shapes like circles that don't exhibit tunneling due to rotation. [samples/sample_continuous.cpp:92]()

```mermaid
classDiagram
    class b2Sweep {
        +b2Vec2 localCenter
        +b2Vec2 c1, c2
        +b2Rot q1, q2
    }
    class b2TOIInput {
        +b2ShapeProxy proxyA
        +b2ShapeProxy proxyB
        +b2Sweep sweepA
        +b2Sweep sweepB
        +float tMax
    }
    b2Sweep --* b2TOIInput
```

Sources:
- [include/box2d/collision.h:358-371]()
- [src/distance.c:14-30]()
- [src/solver.c:148-153]()

## Ghost Bump Avoidance (Chain Shapes)
When a body slides along a `b2ChainShape`, it may hit the internal junctions between segments—a phenomenon known as "ghost bumps." Box2D addresses this using `b2ChainSegment`, which stores "ghost vertices" (`ghost1`, `ghost2`) to inform the collision algorithm about adjacent segments, ensuring the contact normal is consistent across transitions.

```c
typedef struct b2ChainSegment
{
	/// The tail ghost vertex
	b2Vec2 ghost1;
	/// The line segment
	b2Segment segment;
	/// The head ghost vertex
	b2Vec2 ghost2;
    // ...
} b2ChainSegment;
```

Sources:
- [include/box2d/collision.h:184-198]()
- [src/solver.c:279-301]()
- [samples/sample_shapes.cpp:113-118]()

## Implementation Data Flow

The CCD process is triggered during the `b2World_Step` after the discrete solver has finished.

1.  **Identification**: The solver identifies "fast" bodies where the movement exceeds a threshold (typically half the shape's extent).
2.  **Broad Phase Query**: A swept AABB is used to find potential obstacles in the `b2DynamicTree`.
3.  **TOI Calculation**: `b2TimeOfImpact` determines the first hit.
4.  **Sub-stepping/Clamping**: The body is moved to the TOI, and the remaining time step may be discarded or solved to prevent further tunneling.

```mermaid
flowchart TD
    Start["b2World_Step()"] --> Integrate["Integrate Velocities (b2IntegrateVelocitiesTask)"]
    Integrate --> IntegratePositions["Integrate Positions (b2IntegratePositionsTask)"]
    IntegratePositions --> FastCheck{"Is Body Fast or Bullet?"}
    FastCheck -- "Yes" --> SweptAABB["Compute b2AABB for Sweep"]
    SweptAABB --> TreeQuery["b2DynamicTree_Query (b2ContinuousQueryCallback)"]
    TreeQuery --> TOI["b2TimeOfImpact()"]
    TOI --> Hit{"Hit Detected?"}
    Hit -- "Yes" --> Advance["Advance Body to TOI"]
    Hit -- "No" --> Finalize["Finalize Transform"]
    Advance --> Finalize
```

Sources:
- [src/solver.c:66-111]()
- [src/solver.c:114-162]()
- [src/solver.c:385-537]()
- [src/dynamic_tree.c:164-240]()
- [src/solver.c:183-225]()

## Configuration Summary

| Property | Structure | Description |
| :--- | :--- | :--- |
| `enableContinuous` | `b2WorldDef` | Global toggle for the CCD sub-system. |
| `isBullet` | `b2BodyDef` | Enables CCD against other dynamic bodies. |
| `maximumLinearSpeed` | `b2WorldDef` | Caps velocity to prevent extreme sweeps that stall the TOI solver. |
| `allowFastRotation` | `b2BodyDef` | Allows a body to exceed the maximum angular speed without capping, useful for shapes like circles that don't tunnel due to rotation. |

Sources:
- [include/box2d/types.h:107-123]()
- [include/box2d/types.h:230-234]()
- [include/box2d/types.h:235-237]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/box2d.h

</details>



This document provides a comprehensive overview of the Box2D API, explaining how to interact with the physics engine at the code level. It covers the core components, function signatures, and usage patterns of the public-facing API. For detailed technical specifications, please refer to the child pages linked in each section.

## API Overview

Box2D is designed with a C-style API that uses opaque handles (IDs) to reference physics objects. This design enables memory safety, efficient implementation, and cross-language bindings. The API is organized into several functional groups:

- **World API**: Functions to create and manage simulation worlds.
- **Body API**: Functions to create and manipulate rigid bodies.
- **Shape API**: Functions to define collision geometry.
- **Joint API**: Functions to create constraints between bodies.
- **Math API**: Utility functions for vector and rotation operations.
- **Collision API**: Functions for collision detection and ray casting.

### Bridge: Natural Language to Code Entity Space
The following diagram maps the high-level subsystems to their primary code entry points.

```mermaid
graph TD
    subgraph "Public API Headers"
        B2_H["box2d.h"]
        TYPES_H["types.h"]
        COLL_H["collision.h"]
        ID_H["id.h"]
    end

    subgraph "Core Subsystems"
        World["World Subsystem"]
        Body["Body Subsystem"]
        Shape["Shape Subsystem"]
        Joint["Joint Subsystem"]
        Query["Collision Query"]
    end

    B2_H -->|"b2CreateWorld"| World
    B2_H -->|"b2CreateBody"| Body
    B2_H -->|"b2CreatePolygonShape"| Shape
    B2_H -->|"b2CreateRevoluteJoint"| Joint
    B2_H -->|"b2World_CastRay"| Query
    
    TYPES_H -->|"b2WorldDef"| World
    TYPES_H -->|"b2BodyDef"| Body
    COLL_H -->|"b2Polygon"| Shape
    ID_H -->|"b2WorldId"| World
```
Sources: [include/box2d/box2d.h:21-29](), [include/box2d/types.h:83-151](), [include/box2d/collision.h:14-21]()

## ID-Based Design

Box2D uses a handle-based API where objects are referenced through ID structures rather than direct pointers. This provides memory safety and allows the internal engine to move data for optimization without breaking user references.

Each primary object type has its own ID type:
- `b2WorldId`: References a physics world [include/box2d/id.h:20-25]()
- `b2BodyId`: References a rigid body [include/box2d/id.h:31-36]()
- `b2ShapeId`: References a collision shape [include/box2d/id.h:42-47]()
- `b2JointId`: References a joint constraint [include/box2d/id.h:53-58]()

For details on handle semantics and validity checking, see [Types and Definitions](#7.6).

Sources: [include/box2d/id.h:1-100](), [include/box2d/box2d.h:39-41]()

## World API

The World API is the entry point to Box2D physics simulation. A world contains all physics objects and handles the simulation step, multithreading configuration, and global queries.

- **Creation**: Use `b2CreateWorld` with a `b2WorldDef` [include/box2d/box2d.h:34]().
- **Stepping**: Advance simulation via `b2World_Step` [include/box2d/box2d.h:46]().
- **Queries**: Perform ray casts, shape casts, and overlap tests [include/box2d/box2d.h:78-113]().

For details, see [World API](#7.1).

Sources: [include/box2d/box2d.h:30-141](), [include/box2d/types.h:83-156]()

## Body API

Bodies are rigid objects that can move and collide. They serve as containers for shapes and anchors for joints.

- **Types**: Supports `b2_staticBody`, `b2_kinematicBody`, and `b2_dynamicBody` [include/box2d/types.h:160-173]().
- **Manipulation**: Functions to apply forces, impulses, and set velocities [include/box2d/box2d.h:345-385]().
- **Transform**: Set positions and rotations via `b2Body_SetTransform` [include/box2d/box2d.h:286]().

For details, see [Body API](#7.2).

Sources: [include/box2d/box2d.h:205-476](), [include/box2d/types.h:188-245]()

## Shape API

Shapes define the collision geometry and material properties (friction, restitution) of bodies.

- **Geometries**: Circle, Capsule, Polygon, Segment, and Chain [include/box2d/collision.h:124-198]().
- **Sensors**: Shapes can be designated as sensors to detect overlaps without generating collision responses [include/box2d/types.h:275]().
- **Mass**: Mass is typically calculated automatically from shape density [include/box2d/types.h:272]().

For details, see [Shape API](#7.3).

Sources: [include/box2d/box2d.h:478-676](), [include/box2d/collision.h:14-198]()

## Joint API

Joints connect two bodies together and constrain their relative motion.

- **Types**: Revolute, Prismatic, Distance, Motor, Weld, Wheel, and Mouse [include/box2d/types.h:504-517]().
- **Motors/Springs**: Many joints support motors for driving motion and springs for soft constraints [include/box2d/types.h:519-645]().

For details, see [Joint API](#7.4).

Sources: [include/box2d/box2d.h:724-841](), [include/box2d/types.h:504-645]()

## Collision API

The Collision API provides low-level geometry functions and spatial queries used for character controllers and AI.

- **Queries**: Includes the new character mover API via `b2World_CastMover` and `b2World_CollideMover` [include/box2d/box2d.h:117-126]().
- **Geometry Utilities**: Functions for computing convex hulls (`b2ComputeHull`) and distance queries [include/box2d/collision.h:202-230]().

For details, see [Collision API](#7.5).

Sources: [include/box2d/collision.h:1-250](), [include/box2d/box2d.h:78-126]()

## Types and Definitions

Box2D uses a set of core types for math, identification, and configuration.

- **Math**: `b2Vec2`, `b2Rot`, `b2Transform` [include/box2d/math_functions.h:20-40]().
- **Large World**: `b2Pos` supports high precision for large coordinates [include/box2d/math_functions.h:45-55]().
- **Config**: Default definitions like `b2DefaultWorldDef()` and `b2DefaultBodyDef()` [include/box2d/types.h:155,245]().

For details, see [Types and Definitions](#7.6).

### Bridge: Component Hierarchy
The following diagram illustrates how user-defined structures are used to create the internal simulation objects.

```mermaid
graph LR
    subgraph "User Definitions (Structs)"
        WDef["b2WorldDef"]
        BDef["b2BodyDef"]
        SDef["b2ShapeDef"]
        JDef["b2JointDef"]
    end

    subgraph "Engine Objects (ID Handles)"
        WID["b2WorldId"]
        BID["b2BodyId"]
        SID["b2ShapeId"]
        JID["b2JointId"]
    end

    WDef -->|"b2CreateWorld"| WID
    BDef -->|"b2CreateBody"| BID
    SDef -->|"b2CreatePolygonShape"| SID
    JDef -->|"b2CreateRevoluteJoint"| JID

    WID o-- BID
    BID o-- SID
    BID o-- JID
```
Sources: [include/box2d/box2d.h:34,250,480,730](), [include/box2d/types.h:83,193,260,519]()

Sources: [include/box2d/types.h:1-800](), [include/box2d/math_functions.h:1-100]()

---

# Page: World API

# World API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/box2d.h
- src/core.c
- src/physics_world.c

</details>



The World API in Box2D serves as the central control system for the physics simulation. It provides functions for creating and managing simulation worlds, controlling the physics step cycle, querying physical objects, and handling events within the simulation.

## World Creation and Lifecycle

The lifecycle of a Box2D world begins with creation via `b2CreateWorld`, continues through simulation steps via `b2World_Step`, and ends with destruction via `b2DestroyWorld`.

```mermaid
flowchart LR
    A["Application"] --> B["b2CreateWorld()"]
    B --> C["b2WorldId"]
    C --> D["b2World_Step()"]
    D --> D
    D --> E["b2World_GetBodyEvents()"]
    E --> D
    C --> F["b2DestroyWorld()"]
    
    style A stroke-dasharray: 5 5
```

Sources:
- [include/box2d/box2d.h:37]()
- [include/box2d/box2d.h:40]()
- [include/box2d/box2d.h:51]()

### Creating a World

To create a physics world, you provide a `b2WorldDef` structure. Box2D supports up to `B2_MAX_WORLDS` worlds, which is asserted to be less than `UINT16_MAX` [src/physics_world.c:39](). Each world is independent and can be simulated in parallel [include/box2d/box2d.h:33-34]().

```c
b2WorldDef worldDef = b2DefaultWorldDef();
worldDef.gravity = (b2Vec2){0.0f, -10.0f};
b2WorldId worldId = b2CreateWorld(&worldDef);
```

The `b2WorldDef` structure configures the physics simulation parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `gravity` | Gravity vector applied to all bodies | (0, -10) m/s² |
| `restitutionThreshold` | Collision speed threshold for restitution [include/box2d/box2d.h:148-150]() | 1.0 m/s |
| `contactHertz` | Spring stiffness for contacts (cycles/second) | 30.0 |
| `contactDampingRatio` | Damping ratio for contacts | 10.0 |
| `enableSleep` | Enable automatic sleeping of inactive bodies [include/box2d/box2d.h:130-133]() | true |
| `workerCount` | Number of worker threads for multithreading | 1 |
| `enqueueTask` | Callback for task system integration [src/physics_world.c:89-92]() | NULL (inline) |

The `b2CreateWorld` function performs input validation on the `b2WorldDef` parameters, checking for valid float values and positive `maximumLinearSpeed` [src/physics_world.c:148-155](). It then finds an available world slot in the `b2_worlds` array [src/physics_world.c:162-170]() and initializes the `b2World` structure, including its `b2Stack` allocator, `b2BroadPhase`, `b2ConstraintGraph`, and `b2IdPool` for bodies [src/physics_world.c:186-192](). It also sets up initial `b2SolverSet`s for static and disabled bodies [src/physics_world.c:198-211]().

Sources:
- [include/box2d/box2d.h:31-34]()
- [include/box2d/box2d.h:130-133]()
- [src/physics_world.c:39]()
- [src/physics_world.c:89-92]()
- [src/physics_world.c:148-155]()
- [src/physics_world.c:162-170]()
- [src/physics_world.c:186-192]()
- [src/physics_world.c:198-211]()

### Stepping the Simulation

The `b2World_Step` function advances the simulation. It performs collision detection, integration, and constraint solution [include/box2d/box2d.h:47-51]().

```c
float timeStep = 1.0f / 60.0f;
int subStepCount = 4; // Recommended default
b2World_Step(worldId, timeStep, subStepCount);
```

The simulation pipeline involves several stages managed by the world:

```mermaid
flowchart TD
    Step["b2World_Step(worldId, timeStep, subStepCount)"] --> BroadPhase["b2UpdateBroadPhase"]
    BroadPhase --> Solve["b2Solve"]
    Solve --> Island["b2UpdateIslands"]
    
    subgraph Solve["b2Solve (Internal)"]
        Init["b2InitializeSolver"]
        Substep["Substep Loop"]
        Substep --> JointSolve["b2SolveJoints"]
        Substep --> ContactSolve["b2SolveContacts"]
        Substep --> Integrate["b2IntegratePositions"]
    end
```

Sources:
- [include/box2d/box2d.h:47-51]()
- [src/physics_world.c:1958-2040]() (This line range is not provided in the file contents, but the diagram reflects the general simulation flow.)

## Physics Queries

The World API provides spatial query functions to detect overlaps and intersections using the internal `b2DynamicTree` broad-phase [src/physics_world.c:187]().

### Query Types

| Function | Description |
|----------|-------------|
| `b2World_OverlapAABB` | Test for shapes potentially overlapping an AABB [include/box2d/box2d.h:76-80]() |
| `b2World_OverlapShape` | Test for shapes overlapping a provided shape proxy [include/box2d/box2d.h:83-87]() |
| `b2World_CastRay` | Cast a ray to collect shapes with a custom callback [include/box2d/box2d.h:91-100]() |
| `b2World_CastRayClosest` | Convenience function for the single closest hit [include/box2d/box2d.h:103-107]() |
| `b2World_CastShape` | Cast a shape (proxy) through the world [include/box2d/box2d.h:110-114]() |
| `b2World_CastMover` | Specialized capsule cast for character sliding [include/box2d/box2d.h:117-120]() |
| `b2World_CollideMover` | Collide a capsule mover and gather collision planes [include/box2d/box2d.h:123-127]() |

### Large World Support
Queries use `b2Pos origin` and relative offsets to maintain precision far from the world origin [include/box2d/box2d.h:76-78](). For standard worlds, pass `b2Pos_zero` [include/box2d/box2d.h:78]().

Sources:
- [include/box2d/box2d.h:76-80]()
- [include/box2d/box2d.h:83-87]()
- [include/box2d/box2d.h:91-100]()
- [include/box2d/box2d.h:103-107]()
- [include/box2d/box2d.h:110-114]()
- [include/box2d/box2d.h:117-120]()
- [include/box2d/box2d.h:123-127]()
- [src/physics_world.c:187]()

## Event System

Box2D v3.x uses an event buffering system. Events are generated during `b2World_Step` and must be retrieved immediately afterward.

```c
// Retrieve transient event arrays
b2BodyEvents bodyEvents = b2World_GetBodyEvents(worldId);
b2ContactEvents contactEvents = b2World_GetContactEvents(worldId);
b2SensorEvents sensorEvents = b2World_GetSensorEvents(worldId);
```

The event data is transient; references should not be stored [include/box2d/box2d.h:54-73]().

Sources:
- [include/box2d/box2d.h:54-73]()

## Configuration and Tuning

The world state can be modified after creation to tune performance and behavior.

### Global Tuning
- **Sleeping**: `b2World_EnableSleeping` toggles the ability for bodies to enter a low-CPU state [include/box2d/box2d.h:130](). `b2World_IsSleepingEnabled` checks the current state [include/box2d/box2d.h:134]().
- **Continuous Collision**: `b2World_EnableContinuous` prevents "tunneling" of fast objects [include/box2d/box2d.h:139](). `b2World_IsContinuousEnabled` checks the current state [include/box2d/box2d.h:143]().

Sources:
- [include/box2d/box2d.h:130]()
- [include/box2d/box2d.h:134]()
- [include/box2d/box2d.h:139]()
- [include/box2d/box2d.h:143]()

## Internal Architecture

The `b2World` struct acts as a container for all simulation data, organized into "Solver Sets" (Awake, Sleeping, Disabled, Static) to optimize processing [src/physics_world.c:192-211]().

```mermaid
classDiagram
    class b2World {
        +b2BroadPhase broadPhase
        +b2ConstraintGraph constraintGraph
        +b2IdPool bodyIdPool
        +b2Array_b2SolverSet solverSets
        +b2Array_b2Body bodies
    }
    class b2SolverSet {
        +b2Array_b2BodySim bodySims
        +b2Array_b2BodyState bodyStates
        +b2Array_b2ContactSim contactSims
    }
    b2World "1" *-- "many" b2SolverSet : organizes by state
```

Sources:
- [src/physics_world.c:187]()
- [src/physics_world.c:188]()
- [src/physics_world.c:191]()
- [src/physics_world.c:192]()
- [src/physics_world.c:193]()
- [src/physics_world.c:199]()
- [src/physics_world.c:203]()
- [src/physics_world.c:209]()
- [src/physics_world.c:211]()

### Multithreading
If `workerCount > 1`, Box2D creates `taskContexts` for each worker to handle parallel island solving and sensor detection [src/physics_world.c:101-122](). The `b2DefaultAddTaskFcn` and `b2DefaultFinishTaskFcn` provide default task scheduling behavior if no custom callbacks are provided [src/physics_world.c:89-99]().

Sources:
- [src/physics_world.c:89-99]()
- [src/physics_world.c:101-122]()

---

# Page: Body API

# Body API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/box2d.h
- src/body.c
- src/body.h
- src/solver_set.c

</details>





This page documents the public API for creating, configuring, and manipulating rigid bodies in Box2D. Bodies are the fundamental objects in the physics simulation that have position, velocity, and can have shapes attached to them for collision detection.

For information about shapes and their attachment to bodies, see [Shape API](#7.3). For information about joints connecting bodies, see [Joint API](#7.4). For information about world creation and stepping, see [World API](#7.1).

## Purpose and Scope

The Body API provides functions for:
- Creating and destroying rigid bodies
- Setting body type (static, kinematic, dynamic)
- Managing position, rotation, and transforms
- Controlling linear and angular velocity
- Applying forces, torques, and impulses
- Configuring mass properties
- Managing sleep/awake state
- Enabling/disabling bodies
- Querying attached shapes, joints, and contacts

All body functions use `b2BodyId` handles to reference bodies. These handles remain valid until the body is destroyed.

**Sources:** [include/box2d/box2d.h:200-482](), [include/box2d/types.h:152-261]()

---

## Body Types

Box2D supports three body types, each with different behavior in the simulation:

| Body Type | Description | Mass | Velocity Control | Typical Use |
|-----------|-------------|------|------------------|-------------|
| `b2_staticBody` | Zero mass, never moves | 0 | Cannot move | Terrain, walls, immovable platforms |
| `b2_kinematicBody` | Zero mass, velocity set by user | 0 | User-controlled | Moving platforms, doors, scripted objects |
| `b2_dynamicBody` | Positive mass, affected by forces | Computed from shapes | Solver-controlled | Falling boxes, characters, projectiles |

**Natural Language to Code Entity Space: Body Types**
```mermaid
graph LR
    Static["b2_staticBody<br/>mass = 0<br/>velocity = 0"]
    Kinematic["b2_kinematicBody<br/>mass = 0<br/>velocity = user"]
    Dynamic["b2_dynamicBody<br/>mass > 0<br/>velocity = solver"]
    
    Static -->|"b2Body_SetType"| Kinematic
    Static -->|"b2Body_SetType"| Dynamic
    Kinematic -->|"b2Body_SetType"| Static
    Kinematic -->|"b2Body_SetType"| Dynamic
    Dynamic -->|"b2Body_SetType"| Static
    Dynamic -->|"b2Body_SetType"| Kinematic
```

**Key behaviors:**
- **Static bodies** never move and have infinite mass for collision response. [include/box2d/types.h:162-163]()
- **Kinematic bodies** move according to their velocity but are not affected by forces or collisions. [include/box2d/types.h:165-166]()
- **Dynamic bodies** are fully simulated with forces, impulses, and collision response. [include/box2d/types.h:168-169]()

**Sources:** [include/box2d/types.h:160-173](), [include/box2d/box2d.h:223-228]()

---

## Body Creation and Destruction

### Creating Bodies

Bodies are created using `b2CreateBody` with a `b2BodyDef` structure.

**Body Creation Flow**
```mermaid
graph TB
    WorldId["b2WorldId"]
    BodyDef["b2BodyDef<br/>position, rotation<br/>type, velocity<br/>damping, etc."]
    CreateBody["b2CreateBody()"]
    BodyId["b2BodyId"]
    
    WorldId --> CreateBody
    BodyDef --> CreateBody
    CreateBody --> BodyId
    
    BodyId --> AddShapes["Attach shapes"]
    BodyId --> CreateJoints["Create joints"]
    BodyId --> Configure["Configure properties"]
```

**Body Definition Parameters:**

The `b2BodyDef` structure contains all parameters for body creation. It must be initialized using `b2DefaultBodyDef()`. [include/box2d/types.h:191-193]()

| Parameter | Type | Purpose |
|-----------|------|---------|
| `type` | `b2BodyType` | Static, kinematic, or dynamic |
| `position` | `b2Pos` | Initial world position (meters) |
| `rotation` | `b2Rot` | Initial world rotation |
| `linearVelocity` | `b2Vec2` | Initial linear velocity (m/s) |
| `angularVelocity` | `float` | Initial angular velocity (rad/s) |
| `linearDamping` | `float` | Linear velocity damping coefficient |
| `angularDamping` | `float` | Angular velocity damping coefficient |
| `gravityScale` | `float` | Gravity multiplier (non-dimensional) |
| `sleepThreshold` | `float` | Speed threshold for sleeping (m/s) |
| `name` | `const char*` | Debug name (up to 31 characters) |
| `userData` | `void*` | User data pointer |
| `motionLocks` | `b2MotionLocks` | Restrict linear/angular movement |
| `enableSleep` | `bool` | Allow body to sleep |
| `isAwake` | `bool` | Initial awake state |
| `isBullet` | `bool` | Perform continuous collision detection |
| `isEnabled` | `bool` | Initial enabled state |
| `allowFastRotation` | `bool` | Bypass rotational speed limit |

**Best Practices:**
- Use `b2DefaultBodyDef()` to get a structure with sensible defaults. [include/box2d/types.h:155]()
- Set the desired position and rotation at creation time - creating bodies at the origin and moving them later is expensive. [include/box2d/types.h:199-201]()
- Only set `isBullet` for fast-moving objects that need CCD. [src/body.h:28-29]()

**Sources:** [include/box2d/box2d.h:206-213](), [include/box2d/types.h:188-257](), [src/body.c:175-336]()

---

### Destroying Bodies

Bodies are destroyed using `b2DestroyBody`.

**Body Destruction Impact**
```mermaid
graph LR
    Body["b2BodyId"]
    Destroy["b2DestroyBody()"]
    
    Body --> Destroy
    
    Destroy --> Joints["Destroy attached joints"]
    Destroy --> Contacts["Destroy contacts"]
    Destroy --> Shapes["Destroy shapes"]
    Destroy --> Island["Remove from island"]
    Destroy --> SolverSet["Remove from solver set"]
```

**Automatic cleanup:**
- All shapes attached to the body are destroyed. [src/body.c:407-412]()
- All joints attached to the body are destroyed. [src/body.c:414-421]()
- All contacts involving the body are destroyed. [src/body.c:423]()
- The body is removed from its island and solver set. [src/body.c:425-427]()

**Warning:** After destroying a body, do not use its `b2BodyId` - it becomes invalid. Any shape and joint IDs associated with the body are also invalidated. [include/box2d/box2d.h:217]()

**Sources:** [include/box2d/box2d.h:215-217](), [src/body.c:350-451]()

---

## Body Identifiers and Validation

### b2BodyId Structure

Bodies are referenced using the `b2BodyId` handle. [include/box2d/id.h:22-27]()

```c
typedef struct b2BodyId
{
    int32_t index1;    // Index + 1 (so zero can represent null)
    uint16_t world0;   // World index
    uint16_t generation; // Generation for validation
} b2BodyId;
```

**Validation:**
- `b2Body_IsValid(b2BodyId id)` - Returns true if the body exists and the generation matches. [src/body.c:38-44]()
- Provides validation for up to 64K body allocations per ID slot. [include/box2d/box2d.h:39]()
- Use this to detect orphaned or stale body IDs.

**Null bodies:**
- `b2_nullBodyId` represents an invalid/null body. [include/box2d/id.h:87]()
- `B2_IS_NULL(bodyId)` and `B2_IS_NON_NULL(bodyId)` macros for checking. [include/box2d/id.h:92-93]()

**Sources:** [include/box2d/id.h](), [include/box2d/box2d.h:219-221](), [src/body.c:38-44]()

---

## Transform and Position

### Getting Transform Components

**Transform Access**
```mermaid
graph TB
    BodyId["b2BodyId"]
    
    GetPos["b2Body_GetPosition()"]
    GetRot["b2Body_GetRotation()"]
    GetTrans["b2Body_GetTransform()"]
    
    BodyId --> GetPos
    BodyId --> GetRot
    BodyId --> GetTrans
    
    GetPos --> Position["b2Pos<br/>world position"]
    GetRot --> Rotation["b2Rot<br/>world rotation"]
    GetTrans --> Transform["b2Transform<br/>position + rotation"]
```

**Functions:**
- `b2Body_GetPosition(b2BodyId)` - Returns the world position of the body origin. [include/box2d/box2d.h:242-243]()
- `b2Body_GetRotation(b2BodyId)` - Returns the world rotation as a `b2Rot` (cosine/sine pair). [include/box2d/box2d.h:245-246]()
- `b2Body_GetTransform(b2BodyId)` - Returns the complete `b2Transform` (position and rotation). [include/box2d/box2d.h:248-249]()

### Setting Transform

- `b2Body_SetTransform(b2BodyId bodyId, b2Pos position, b2Rot rotation)` - Teleport the body to a new transform. [include/box2d/box2d.h:251-254]()

**Warning:** Setting the transform acts as a teleport and is fairly expensive. It updates all attached shapes, potentially wakes the body, and may affect the broad-phase. [include/box2d/types.h:199-201]()

**Sources:** [include/box2d/box2d.h:242-254](), [src/body.c:666-687](), [src/body.c:750-854]()

---

### Coordinate Conversion

Box2D provides functions to convert between local (body space) and world space coordinates:

| Function | Description | Formula |
|----------|-------------|---------|
| `b2Body_GetLocalPoint` | World point → local point | local = transform⁻¹ × world |
| `b2Body_GetWorldPoint` | Local point → world point | world = transform × local |
| `b2Body_GetLocalVector` | World vector → local vector | local = rotation⁻¹ × world |
| `b2Body_GetWorldVector` | Local vector → world vector | world = rotation × local |

**Sources:** [include/box2d/box2d.h:256-266](), [src/body.c:689-720]()

---

## Velocity and Motion

### Linear and Angular Velocity

**Velocity Management**
```mermaid
graph TB
    Body["b2BodyId"]
    
    GetLinVel["b2Body_GetLinearVelocity()"]
    SetLinVel["b2Body_SetLinearVelocity()"]
    GetAngVel["b2Body_GetAngularVelocity()"]
    SetAngVel["b2Body_SetAngularVelocity()"]
    
    Body --> GetLinVel
    Body --> SetLinVel
    Body --> GetAngVel
    Body --> SetAngVel
    
    GetLinVel --> LinVel["b2Vec2<br/>meters/second"]
    SetLinVel --> Update1["Update velocity"]
    GetAngVel --> AngVel["float<br/>radians/second"]
    SetAngVel --> Update2["Update velocity"]
```

**Functions:**
- `b2Body_GetLinearVelocity(b2BodyId)` - Get center of mass velocity (m/s). [include/box2d/box2d.h:268-269]()
- `b2Body_SetLinearVelocity(b2BodyId, b2Vec2)` - Set center of mass velocity. [include/box2d/box2d.h:271-272]()
- `b2Body_GetAngularVelocity(b2BodyId)` - Get angular velocity (rad/s). [include/box2d/box2d.h:274-275]()
- `b2Body_SetAngularVelocity(b2BodyId, float)` - Set angular velocity. [include/box2d/box2d.h:277-278]()

**Velocity clamping:**
- Linear velocity is automatically clamped to maximum linear speed (configurable in `b2WorldDef`). [include/box2d/types.h:108]()
- Bodies with `allowFastRotation` flag bypass angular speed limit (useful for wheels). [src/body.h:37-38]()

### Kinematic Motion

For kinematic bodies, use `b2Body_SetTargetTransform` to smoothly move to a target:

- `b2Body_SetTargetTransform(b2BodyId bodyId, b2Pos position, b2Rot rotation, float timeStep)` - Set desired transform. [include/box2d/box2d.h:287-290]()
- Automatically computes velocity to reach target in one time step. [src/body.c:880-938]()

**Sources:** [include/box2d/box2d.h:268-290](), [src/body.c:722-748](), [src/body.c:880-938]()

---

## Forces and Impulses

### Force Application

**Force Pipeline**
```mermaid
graph TB
    ApplyForce["b2Body_ApplyForce()"]
    ApplyForceCenter["b2Body_ApplyForceToCenter()"]
    ApplyTorque["b2Body_ApplyTorque()"]
    ClearForces["b2Body_ClearForces()"]
    
    ApplyForce --> Accum["Accumulate force<br/>and torque"]
    ApplyForceCenter --> Accum
    ApplyTorque --> Accum
    
    Accum --> IntegrateVel["Integration phase<br/>v += (F/m) * dt"]
    IntegrateVel --> AutoClear["Automatic clear<br/>after world step"]
    
    ClearForces --> Manual["Manual clear<br/>before world step"]
```

**Functions:**
- `b2Body_ApplyForce(bodyId, force, point, wake)` - Apply force at a world point. [include/box2d/box2d.h:298-301]()
- `b2Body_ApplyForceToCenter(bodyId, force, wake)` - Apply force at center of mass (no torque). [include/box2d/box2d.h:306-308]()
- `b2Body_ApplyTorque(bodyId, torque, wake)` - Apply torque about z-axis. [include/box2d/box2d.h:313-315]()

### Impulse Application

**Functions:**
- `b2Body_ApplyLinearImpulse(bodyId, impulse, point, wake)` - Apply impulse at a world point. [include/box2d/box2d.h:326-329]()
- `b2Body_ApplyLinearImpulseToCenter(bodyId, impulse, wake)` - Apply impulse at center of mass. [include/box2d/box2d.h:334-336]()
- `b2Body_ApplyAngularImpulse(bodyId, impulse, wake)` - Apply angular impulse. [include/box2d/box2d.h:341-343]()

**Sources:** [include/box2d/box2d.h:292-349](), [src/body.c:940-1030]()

---

## Mass Properties

### Getting Mass Properties

**Mass Data Access**
```mermaid
graph TB
    Body["b2BodyId"]
    
    GetMass["b2Body_GetMass()"]
    GetInertia["b2Body_GetRotationalInertia()"]
    GetLocalCOM["b2Body_GetLocalCenterOfMass()"]
    GetWorldCOM["b2Body_GetWorldCenterOfMass()"]
    GetMassData["b2Body_GetMassData()"]
    
    Body --> GetMass
    Body --> GetInertia
    Body --> GetLocalCOM
    Body --> GetWorldCOM
    Body --> GetMassData
    
    GetMass --> Mass["float<br/>kilograms"]
    GetInertia --> Inertia["float<br/>kg·m²"]
    GetLocalCOM --> LocalCOM["b2Vec2<br/>local space"]
    GetWorldCOM --> WorldCOM["b2Pos<br/>world space"]
    GetMassData --> MassData["b2MassData<br/>mass, center, inertia"]
```

**Functions:**
- `b2Body_GetMass(b2BodyId)` - Get total mass in kilograms. [include/box2d/box2d.h:351-352]()
- `b2Body_GetRotationalInertia(b2BodyId)` - Get rotational inertia (kg·m²). [include/box2d/box2d.h:354-355]()
- `b2Body_GetLocalCenterOfMass(b2BodyId)` - Get center of mass in local space. [include/box2d/box2d.h:357-358]()
- `b2Body_GetWorldCenterOfMass(b2BodyId)` - Get center of mass in world space. [include/box2d/box2d.h:360-361]()

### Setting Mass Properties

**Functions:**
- `b2Body_SetMassData(bodyId, massData)` - Override mass properties. [include/box2d/box2d.h:366-367]()
- `b2Body_ApplyMassFromShapes(bodyId)` - Recompute mass from attached shapes. [include/box2d/box2d.h:373-374]()

**Sources:** [include/box2d/box2d.h:351-377](), [src/body.c:1032-1118](), [src/body.c:536-664]()

---

## Body Configuration and State

### Motion Locks

Motion locks allow restricting a body's linear and angular movement along specific axes. This is defined by the `b2MotionLocks` enum. [include/box2d/types.h:175-186]()

| Lock Type | Description |
|-----------|-------------|
| `b2_lockNone` | No motion restrictions. |
| `b2_lockRotation` | Prevents angular rotation. |
| `b2_lockX` | Prevents linear movement along the X-axis. |
| `b2_lockY` | Prevents linear movement along the Y-axis. |
| `b2_lockXY` | Prevents linear movement along both X and Y axes. |
| `b2_lockAll` | Prevents all linear and angular movement. |

**Functions:**
- `b2Body_SetMotionLocks(b2BodyId bodyId, b2MotionLocks locks)` - Set the motion locks for a body. [include/box2d/box2d.h:379-380]()
- `b2Body_GetMotionLocks(b2BodyId bodyId)` - Get the current motion locks. [include/box2d/box2d.h:382-383]()

**Implementation:**
When motion locks are set, the `b2Body::flags` and `b2BodySim::flags` are updated. [src/body.c:90-104]() The solver then respects these flags during velocity integration.

**Sources:** [include/box2d/types.h:175-186](), [include/box2d/box2d.h:379-383](), [src/body.c:90-104]()

### Sleep State

Bodies can enter a "sleep" state to save CPU time if they are not moving.

**Functions:**
- `b2Body_SetAwake(b2BodyId bodyId, bool flag)` - Wake up or put a body to sleep. [include/box2d/box2d.h:385-386]()
- `b2Body_IsAwake(b2BodyId bodyId)` - Check if a body is awake. [include/box2d/box2d.h:388-389]()
- `b2Body_EnableSleep(b2BodyId bodyId, bool flag)` - Enable or disable sleeping for a body. [include/box2d/box2d.h:391-392]()
- `b2Body_IsSleepEnabled(b2BodyId bodyId)` - Check if sleeping is enabled for a body. [include/box2d/box2d.h:394-395]()

**Behavior:**
- A body will automatically go to sleep if its linear and angular velocities fall below `sleepThreshold` for a duration. [include/box2d/types.h:229]()
- Setting `isAwake = false` in `b2BodyDef` will make the body start sleeping. [include/box2d/types.h:238]()
- Waking a body (`b2Body_SetAwake(..., true)`) will move it to the `b2_awakeSet` and create a `b2BodyState` for it. [src/body.c:1200-1209]()
- Sleeping a body (`b2Body_SetAwake(..., false)`) will move it to a new solver set and destroy its `b2BodyState`. [src/body.c:1211-1220]()

**Sources:** [include/box2d/box2d.h:385-395](), [include/box2d/types.h:229](), [src/body.c:1198-1220]()

### Enabled State

Bodies can be enabled or disabled. Disabled bodies are completely removed from the simulation.

**Functions:**
- `b2Body_SetEnabled(b2BodyId bodyId, bool flag)` - Enable or disable a body. [include/box2d/box2d.h:397-398]()
- `b2Body_IsEnabled(b2BodyId bodyId)` - Check if a body is enabled. [include/box2d/box2d.h:400-401]()

**Behavior:**
- Disabled bodies are moved to the `b2_disabledSet`. [src/body.c:1222-1230]()
- When a body is disabled, all its attached shapes, joints, and contacts are also effectively disabled. [src/body.c:1232-1240]()
- Enabling a body moves it back to an appropriate solver set (static, awake, or sleeping). [src/body.c:1242-1250]()

**Sources:** [include/box2d/box2d.h:397-401](), [src/body.c:1222-1250]()

### Other Properties

- `b2Body_SetUserData(b2BodyId bodyId, void* userData)` - Set a user data pointer. [include/box2d/box2d.h:403-404]()
- `b2Body_GetUserData(b2BodyId bodyId)` - Get the user data pointer. [include/box2d/box2d.h:406-407]()
- `b2Body_SetGravityScale(b2BodyId bodyId, float scale)` - Set the gravity scale. [include/box2d/box2d.h:409-410]()
- `b2Body_GetGravityScale(b2BodyId bodyId)` - Get the gravity scale. [include/box2d/box2d.h:412-413]()
- `b2Body_SetLinearDamping(b2BodyId bodyId, float linearDamping)` - Set linear damping. [include/box2d/box2d.h:415-416]()
- `b2Body_GetLinearDamping(b2BodyId bodyId)` - Get linear damping. [include/box2d/box2d.h:418-419]()
- `b2Body_SetAngularDamping(b2BodyId bodyId, float angularDamping)` - Set angular damping. [include/box2d/box2d.h:421-422]()
- `b2Body_GetAngularDamping(b2BodyId bodyId)` - Get angular damping. [include/box2d/box2d.h:424-425]()
- `b2Body_SetBullet(b2BodyId bodyId, bool flag)` - Enable/disable continuous collision detection. [include/box2d/box2d.h:427-428]()
- `b2Body_IsBullet(b2BodyId bodyId)` - Check if CCD is enabled. [include/box2d/box2d.h:430-431]()
- `b2Body_SetFixedRotation(b2BodyId bodyId, bool flag)` - Lock/unlock rotation. Equivalent to `b2Body_SetMotionLocks(bodyId, b2_lockRotation)`. [include/box2d/box2d.h:433-434]()
- `b2Body_IsFixedRotation(b2BodyId bodyId)` - Check if rotation is locked. [include/box2d/box2d.h:436-437]()
- `b2Body_SetType(b2BodyId bodyId, b2BodyType type)` - Change body type (static, kinematic, dynamic). [include/box2d/box2d.h:439-440]()
- `b2Body_GetType(b2BodyId bodyId)` - Get body type. [include/box2d/box2d.h:442-443]()

**Sources:** [include/box2d/box2d.h:403-443]()

---

## Naming and Debugging

Bodies can be assigned a debug name for easier identification.

- `b2Body_SetName(b2BodyId bodyId, const char* name)` - Set the debug name (up to `B2_NAME_LENGTH` characters). [include/box2d/box2d.h:445-446]()
- `b2Body_GetName(b2BodyId bodyId)` - Get the debug name. [include/box2d/box2d.h:448-449]()

The `B2_NAME_LENGTH` is defined as 32, meaning names can be up to 31 characters plus a null terminator. [include/box2d/constants.h:10]()

**Sources:** [include/box2d/box2d.h:445-449](), [include/box2d/constants.h:10]()

---

## Attached Entities

Bodies can have shapes, joints, and contacts attached to them.

### Shapes

- `b2Body_GetShapeList(b2BodyId bodyId)` - Get a list of `b2ShapeId`s attached to the body. [include/box2d/box2d.h:451-452]()
- `b2Body_GetShapeCount(b2BodyId bodyId)` - Get the number of shapes attached. [include/box2d/box2d.h:454-455]()

### Joints

- `b2Body_GetJointList(b2BodyId bodyId)` - Get a list of `b2JointId`s attached to the body. [include/box2d/box2d.h:457-458]()
- `b2Body_GetJointCount(b2BodyId bodyId)` - Get the number of joints attached. [include/box2d/box2d.h:460-461]()

### Contacts

- `b2Body_GetContactList(b2BodyId bodyId)` - Get a list of `b2ContactId`s involving the body. [include/box2d/box2d.h:463-464]()
- `b2Body_GetContactCount(b2BodyId bodyId)` - Get the number of contacts involving the body. [include/box2d/box2d.h:466-467]()

**Sources:** [include/box2d/box2d.h:451-467]()

---

## Internal Organization

### Body Data Structures

**Code Entity Space: Body Data**
```mermaid
graph TB
    subgraph "World Level"
        BodyArray["b2Array(b2Body)<br/>world->bodies<br/>Persistent storage"]
    end
    
    subgraph "Organization"
        Body["b2Body<br/>id, setIndex, localIndex<br/>islandId, generation"]
    end
    
    subgraph "Solver Sets"
        DisabledSet["b2_disabledSet<br/>Removed from simulation"]
        StaticSet["b2_staticSet<br/>b2BodySim only"]
        AwakeSet["b2_awakeSet<br/>b2BodySim + b2BodyState"]
        SleepSet["Sleeping Sets<br/>b2BodySim only"]
    end
    
    subgraph "Simulation Data"
        BodySim["b2BodySim<br/>transform, center<br/>force, torque<br/>invMass, invInertia"]
        BodyState["b2BodyState<br/>linearVelocity<br/>angularVelocity<br/>deltaPosition<br/>deltaRotation"]
    end
    
    BodyArray --> Body
    Body -->|"setIndex + localIndex"| DisabledSet
    Body -->|"setIndex + localIndex"| StaticSet
    Body -->|"setIndex + localIndex"| AwakeSet
    Body -->|"setIndex + localIndex"| SleepSet
    
    AwakeSet -.-> BodySim
    AwakeSet -.-> BodyState
    SleepSet -.-> BodySim
```

**Key structures:**

- **b2Body** (persistent): Organization structure stored in `world->bodies` array. Contains ID, generation, set index, local index. [src/body.h:69-124]()
- **b2BodySim** (simulation): Simulation data stored in solver sets. Contains transform, center, forces, mass properties. [src/body.h:175-208]()
- **b2BodyState** (velocities): Velocity and position delta data. Only exists for bodies in awake set. [src/body.h:153-169]()

**Data Flow for Body Creation (`b2CreateBody`):**
1. **Input Validation:** Checks `b2BodyDef` parameters for validity. [src/body.c:175-185]()
2. **World Lock Check:** Ensures the world is not locked (i.e., not in the middle of `b2World_Step`). [src/body.c:187-192]()
3. **Solver Set Determination:** Based on `isEnabled`, `type`, and `isAwake`, determines which solver set the body belongs to (`b2_disabledSet`, `b2_staticSet`, `b2_awakeSet`, or a new sleeping set). [src/body.c:194-222]()
4. **Body Allocation:** A `b2Body` object is allocated from `world->bodies` array. [src/body.c:225-226]()
5. **Solver Set Allocation:** A `b2BodySim` is allocated within the determined solver set. If the body is awake, a `b2BodyState` is also allocated. [src/body.c:230-240]()
6. **Initialization:** The `b2Body`, `b2BodySim`, and `b2BodyState` (if applicable) are initialized with values from `b2BodyDef`. [src/body.c:242-320]()
7. **Island Creation (if sleeping):** If the body is created in a sleeping state, a new island is created for it. [src/body.c:213-222](), [src/body.c:106-117]()
8. **Return `b2BodyId`:** A unique `b2BodyId` is generated and returned. [src/body.c:334-335]()

**Sources:** [src/body.h](), [src/body.c:46-82](), [src/solver_set.h](), [src/body.c:175-336]()

---

# Page: Shape API

# Shape API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/box2d.h
- src/shape.c
- src/shape.h

</details>



This page documents the complete public API for shapes in Box2D. Shapes represent collision geometry attached to rigid bodies and hold material properties such as density, friction, and restitution. For information about shape geometry and collision primitives, see [Shapes and Geometry](#3.1). For body management functions, see [Body API](#7.2).

## Overview

Shapes are the collision geometry in Box2D. They must be attached to a body to participate in the simulation. Each shape has:
- **Geometry**: Circle, capsule, polygon, segment, or chain segment.
- **Material properties**: Density, friction, restitution, rolling resistance, tangent speed.
- **Collision filtering**: Category bits, mask bits, group index.
- **Event configuration**: Sensor events, contact events, hit events, pre-solve events.

Shapes are identified by `b2ShapeId` handles. The shape API is divided into creation, modification, queries, and destruction operations.

Sources: [include/box2d/box2d.h:484-731](), [include/box2d/types.h:322-432]()

## Shape Types and Definitions

### Shape Types

```mermaid
graph TB
    b2ShapeType["b2ShapeType (enum)"]
    b2ShapeType --> b2_circleShape["b2_circleShape<br/>Circle with offset"]
    b2ShapeType --> b2_capsuleShape["b2_capsuleShape<br/>Extruded circle"]
    b2ShapeType --> b2_segmentShape["b2_segmentShape<br/>Line segment"]
    b2ShapeType --> b2_polygonShape["b2_polygonShape<br/>Convex polygon"]
    b2ShapeType --> b2_chainSegmentShape["b2_chainSegmentShape<br/>Chain segment (read-only)"]
    
    b2Circle["b2Circle struct<br/>• center: b2Vec2<br/>• radius: float"]
    b2Capsule["b2Capsule struct<br/>• center1: b2Vec2<br/>• center2: b2Vec2<br/>• radius: float"]
    b2Segment["b2Segment struct<br/>• point1: b2Vec2<br/>• point2: b2Vec2"]
    b2Polygon["b2Polygon struct<br/>• vertices[8]: b2Vec2<br/>• normals[8]: b2Vec2<br/>• centroid: b2Vec2<br/>• radius: float<br/>• count: int"]
    b2ChainSegment["b2ChainSegment struct<br/>• ghost1: b2Vec2<br/>• segment: b2Segment<br/>• ghost2: b2Vec2<br/>• chainId: int"]
    
    b2_circleShape -.-> b2Circle
    b2_capsuleShape -.-> b2Capsule
    b2_segmentShape -.-> b2Segment
    b2_polygonShape -.-> b2Polygon
    b2_chainSegmentShape -.-> b2ChainSegment
```

Sources: [include/box2d/types.h:322-343](), [include/box2d/collision.h:34-118]()

### Shape Definition

The `b2ShapeDef` structure bundles shape creation parameters:

| Field | Type | Description |
|-------|------|-------------|
| `userData` | `void*` | Application-specific data pointer |
| `material` | `b2SurfaceMaterial` | Friction, restitution, rolling resistance, tangent speed, user material ID |
| `density` | `float` | Mass density in kg/m² |
| `filter` | `b2Filter` | Collision filtering (category bits, mask bits, group index) |
| `enableCustomFiltering` | `bool` | Enable custom filter callback |
| `isSensor` | `bool` | Sensor flag (no collision response) |
| `enableSensorEvents` | `bool` | Enable sensor begin/end touch events |
| `enableContactEvents` | `bool` | Enable contact begin/end touch events |
| `enableHitEvents` | `bool` | Enable hit events (high-speed impacts) |
| `enablePreSolveEvents` | `bool` | Enable pre-solve callback events |
| `invokeContactCreation` | `bool` | Scan for contacts immediately (expensive for static bodies) |
| `updateBodyMass` | `bool` | Update body mass properties after creation |

Use `b2DefaultShapeDef()` to initialize with defaults.

Sources: [include/box2d/types.h:374-428]()

## Shape Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: b2CreateCircleShape()<br/>b2CreateCapsuleShape()<br/>b2CreatePolygonShape()<br/>b2CreateSegmentShape()
    
    Created --> Active: Shape attached to body<br/>Proxies created in broad-phase
    
    Active --> Active: Modify properties<br/>b2Shape_SetDensity()<br/>b2Shape_SetFriction()<br/>b2Shape_SetFilter()
    
    Active --> Active: Query shape<br/>b2Shape_TestPoint()<br/>b2Shape_RayCast()<br/>b2Shape_GetAABB()
    
    Active --> Active: Update geometry<br/>b2Shape_SetCircle()<br/>b2Shape_SetCapsule()<br/>b2Shape_SetPolygon()
    
    Active --> Destroyed: b2DestroyShape()
    
    Destroyed --> [*]
    
    note right of Created
        Shape creation adds to:
        • Body's shape list
        • World shape array
        • Broad-phase trees
        • Sensor array (if sensor)
    end note
    
    note right of Destroyed
        Destruction removes:
        • Broad-phase proxies
        • Associated contacts
        • Sensor overlaps
        • Updates body mass
    end note
```

Sources: [src/shape.c:108-207](), [src/shape.c:316-335]()

## Creation Functions

### Circle Shape

```c
b2ShapeId b2CreateCircleShape(b2BodyId bodyId, const b2ShapeDef* def, const b2Circle* circle);
```

Creates a circle shape and attaches it to a body. The `b2Circle` struct contains:
- `center`: Local position offset (`b2Vec2`)
- `radius`: Circle radius (`float`)

Sources: [include/box2d/box2d.h:491-494](), [src/shape.c:245-248]()

### Capsule Shape

```c
b2ShapeId b2CreateCapsuleShape(b2BodyId bodyId, const b2ShapeDef* def, const b2Capsule* capsule);
```

Creates a capsule shape (rounded line segment). The `b2Capsule` struct contains:
- `center1`: First endpoint (`b2Vec2`)
- `center2`: Second endpoint (`b2Vec2`)
- `radius`: Capsule radius (`float`)

Sources: [include/box2d/box2d.h:496-504](), [src/shape.c:250-253]()

### Polygon Shape

```c
b2ShapeId b2CreatePolygonShape(b2BodyId bodyId, const b2ShapeDef* def, const b2Polygon* polygon);
```

Creates a convex polygon shape. Use helper functions in `collision.h` to create common polygons like boxes or hulls. The polygon radius creates rounded corners (minimum 0).

Sources: [include/box2d/box2d.h:506-509](), [src/shape.c:255-258]()

### Segment Shape

```c
b2ShapeId b2CreateSegmentShape(b2BodyId bodyId, const b2ShapeDef* def, const b2Segment* segment);
```

Creates a line segment shape. The `b2Segment` struct contains:
- `point1`: First endpoint (`b2Vec2`)
- `point2`: Second endpoint (`b2Vec2`)

Sources: [include/box2d/box2d.h:511-514](), [src/shape.c:260-263]()

## Destruction

```c
void b2DestroyShape(b2ShapeId shapeId, bool updateBodyMass);
```

Destroys a shape and removes it from the simulation. If `updateBodyMass` is true, the parent body's mass properties are recalculated. 

Destruction automatically:
- Removes broad-phase proxies [src/shape.c:328]()
- Destroys all contacts involving the shape [src/shape.c:329]()
- Removes sensor overlaps [src/shape.c:332]()
- Unlinks from body's shape list [src/shape.c:334]()

Sources: [include/box2d/box2d.h:516-519](), [src/shape.c:316-335]()

## Validation and Queries

### Validation

```c
bool b2Shape_IsValid(b2ShapeId id);
```

Validates a shape ID. Returns false if the shape has been destroyed or the ID is invalid. Provides validation for up to 64K allocations via generation counters.

Sources: [include/box2d/box2d.h:521-522]()

### Type and Body Queries

| Function | Description |
|----------|-------------|
| `b2Shape_GetType(shapeId)` | Returns shape type enum |
| `b2Shape_GetBody(shapeId)` | Returns the body ID this shape is attached to |
| `b2Shape_GetWorld(shapeId)` | Returns the world ID |
| `b2Shape_IsSensor(shapeId)` | Returns true if the shape is a sensor |

Sources: [include/box2d/box2d.h:524-536]()

## Property Management

### User Data

```c
void b2Shape_SetUserData(b2ShapeId shapeId, void* userData);
void* b2Shape_GetUserData(b2ShapeId shapeId);
```

Sources: [include/box2d/box2d.h:538-543]()

### Material Properties

Box2D uses `b2SurfaceMaterial` to group physics properties.

```mermaid
graph LR
    subgraph "Material Properties"
        Density["Density<br/>b2Shape_SetDensity()"]
        Friction["Friction<br/>b2Shape_SetFriction()"]
        Restitution["Restitution<br/>b2Shape_SetRestitution()"]
        RollingResistance["Rolling Resistance<br/>b2Shape_SetRollingResistance()"]
        TangentSpeed["Tangent Speed<br/>b2Shape_SetTangentSpeed()"]
        UserMaterial["User Material ID<br/>b2Shape_SetUserMaterial()"]
        SurfaceMaterial["Surface Material Struct<br/>b2Shape_SetSurfaceMaterial()"]
    end
```

| Property | Description |
|----------|-------------|
| **Friction** | Coulomb friction coefficient [0,1+]. |
| **Restitution** | Bounciness [0,1]. |
| **Rolling Resistance** | Resistance to rolling [0,1+]. |
| **Tangent Speed** | Surface velocity for conveyor belts. |
| **Density** | Mass density in kg/m². |

Sources: [include/box2d/box2d.h:545-575](), [include/box2d/types.h:345-368]()

### Collision Filtering

```c
void b2Shape_SetFilter(b2ShapeId shapeId, b2Filter filter);
```

The `b2Filter` struct controls which shapes can collide using 64-bit `categoryBits` and `maskBits`. Changing the filter is an expensive operation as it requires updating the broad-phase and contacts.

Sources: [include/box2d/box2d.h:577-584](), [include/box2d/types.h:263-298]()

### Event Configuration

| Event Type | Toggle Function | Description |
|------------|-----------------|-------------|
| **Sensor** | `b2Shape_EnableSensorEvents` | Triggers when shapes enter/leave a sensor. |
| **Contact** | `b2Shape_EnableContactEvents` | Triggers contact begin/end events. |
| **Pre-Solve** | `b2Shape_EnablePreSolveEvents` | Triggers a callback before collision resolution. |
| **Hit** | `b2Shape_EnableHitEvents` | Triggers when impact speed exceeds `hitEventThreshold`. |

Sources: [include/box2d/box2d.h:586-614]()

## Geometry Queries

### Ray Casting

```c
b2CastOutput b2Shape_RayCast(b2ShapeId shapeId, const b2RayCastInput* input);
```

Cast a ray against the shape. Returns hit point, normal, and fraction.

Sources: [include/box2d/box2d.h:619-620]()

### Bounding Box

```c
b2AABB b2Shape_GetAABB(b2ShapeId shapeId);
```

Get the axis-aligned bounding box in world space.

Sources: [include/box2d/box2d.h:684-685]()

## Contact and Sensor Data

### Contact Data

```c
int b2Shape_GetContactData(b2ShapeId shapeId, b2ContactData* contactData, int capacity);
```

Retrieve data for all contacts involving this shape. Use `b2Shape_GetContactCapacity()` to size the buffer.

Sources: [include/box2d/box2d.h:660-667]()

### Sensor Overlaps

```c
int b2Shape_GetSensorData(b2ShapeId shapeId, b2ShapeId* visitorIds, int capacity);
```

Retrieve the IDs of all shapes currently overlapping this sensor.

Sources: [include/box2d/box2d.h:675-682]()

## Chain Shapes

Chain shapes represent static terrain. They are composed of multiple `b2_chainSegmentShape` segments.

```c
b2ChainId b2CreateChain(b2BodyId bodyId, const b2ChainDef* def);
b2ChainId b2Shape_GetParentChain(b2ShapeId shapeId);
```

Chains support per-segment materials via `b2Chain_SetSurfaceMaterial()`.

Sources: [include/box2d/box2d.h:704-736](), [include/box2d/types.h:434-482]()

## Shape-Body-World Relationships

```mermaid
graph TB
    World["b2World (struct)<br/>src/physics_world.h"]
    
    World --> ShapesArray["world->shapes (b2Array<b2Shape>)<br/>src/shape.c:113"]
    World --> BodiesArray["world->bodies (b2Array<b2Body>)<br/>src/body.h"]
    World --> ShapeIdPool["world->shapeIdPool (b2IdPool)<br/>src/shape.c:109"]
    World --> SensorsArray["world->sensors (b2Array<b2Sensor>)<br/>src/shape.c:197"]

    ShapesArray --> Shape1["b2Shape (struct)<br/>id, bodyId, type<br/>material, density<br/>filter, userData<br/>sensorIndex<br/>prevShapeId, nextShapeId<br/>proxyKey<br/>src/shape.h:13-46"]
    ShapesArray --> ShapeN["..."]

    BodiesArray --> Body1["b2Body (struct)<br/>id, headShapeId<br/>shapeCount<br/>src/body.h"]
    BodiesArray --> BodyN["..."]

    Shape1 -- "shape->bodyId" --> Body1
    Body1 -- "body->headShapeId" --> Shape1
    Shape1 -- "shape->nextShapeId" --> Shape2["b2Shape (struct)"]
    Shape2 -- "shape->prevShapeId" --> Shape1

    Shape1 -- "shape->proxyKey" --> BroadPhaseProxy["b2BroadPhaseProxy (int)<br/>src/broad_phase.h"]
    Shape1 -- "shape->sensorIndex" --> SensorEntry["b2Sensor (struct)<br/>shapeId, overlaps<br/>src/sensor.h"]

    style World fill:#f9f9f9
```

**Key Implementation Details:**
- Shapes are stored in a contiguous array in the world: `world->shapes` [src/shape.c:113-122]().
- Each shape maintains a reference back to its body via `shape->bodyId` [src/shape.c:152]().
- Bodies link to their shapes via a doubly-linked list using `headShapeId`, `prevShapeId`, and `nextShapeId` [src/shape.c:178-186]().
- Mass properties are updated when `updateBodyMass` is true during creation/destruction [src/shape.c:335]().
- If a shape is a sensor (`def->isSensor` is true), it gets an entry in the `world->sensors` array and its `sensorIndex` is set [src/shape.c:189-202]().

Sources: [src/shape.c:108-207](), [src/shape.c:20-26](), [src/physics_world.h](), [src/shape.h:13-46]()

---

# Page: Joint API

# Joint API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/box2d.h
- src/distance_joint.c
- src/joint.c
- src/prismatic_joint.c
- src/revolute_joint.c
- src/wheel_joint.c

</details>



This page documents the Box2D joint system, which allows you to create constraints between rigid bodies. Joints are used to model mechanical connections and restrict the relative motion between bodies in a physics simulation.

## Introduction to Joints

In Box2D, joints are constraints that control how bodies move relative to each other. Each joint connects exactly two bodies and applies forces to ensure the constraint is satisfied. The joint API provides various types of joints, each with different behaviors and parameters.

```mermaid
classDiagram
    direction TB
    class b2World {
        +b2Array~b2Joint~ joints
        +b2Array~b2SolverSet~ solverSets
        +b2ConstraintGraph constraintGraph
    }
    class b2Joint {
        +int jointId
        +b2JointType type
        +int setIndex
        +int colorIndex
        +b2JointEdge edges[2]
        +uint16_t generation
    }
    class b2JointSim {
        +int bodyIdA
        +int bodyIdB
        +b2JointType type
        +b2Softness constraintSoftness
        +float forceThreshold
        +float torqueThreshold
    }
    b2World "1" --> "*" b2Joint : tracks metadata
    b2World "1" --> "*" b2JointSim : simulates in solver sets
    b2Joint "1" --> "1" b2JointSim : maps to simulation data
```

Sources: [src/joint.h:27-62](), [src/joint.h:231-263](), [src/joint.c:122-141]()

## Joint Types

Box2D supports several joint types, each designed for specific use cases. v3.0 introduces the `b2FilterJoint` for advanced collision filtering between connected bodies.

```mermaid
graph TD
    Joint["b2JointType"]
    Distance["b2_distanceJoint"]
    Filter["b2_filterJoint"]
    Motor["b2_motorJoint"]
    Prismatic["b2_prismaticJoint"]
    Revolute["b2_revoluteJoint"]
    Weld["b2_weldJoint"]
    Wheel["b2_wheelJoint"]
    Pogo["b2_pogoJoint"]
    Mover["b2_moverJoint"]
    
    Joint --> Distance
    Joint --> Filter
    Joint --> Motor
    Joint --> Prismatic
    Joint --> Revolute
    Joint --> Weld
    Joint --> Wheel
    Joint --> Pogo
    Joint --> Mover
    
    Distance -->|"Fixed distance or spring"| DistDesc["Ropes, springs"]
    Filter -->|"No constraint, only filtering"| FiltDesc["Complex body groups"]
    Motor -->|"Target linear/angular offset"| MotDesc["Actuators"]
    Prismatic -->|"Linear slider"| PrisDesc["Pistons, elevators"]
    Revolute -->|"Hinge"| RevDesc["Doors, ragdolls"]
    Weld -->|"Rigid attachment"| WeldDesc["Fragile structures"]
    Wheel -->|"Rotation + Suspension"| WhDesc["Vehicle axles"]
    Pogo -->|"Springy connection to ground"| PogoDesc["Character jumping"]
    Mover -->|"Kinematic control of a body"| MoverDesc["Character movement"]
```

Sources: [src/joint.h:54](), [src/joint.c:47-78]()

## Common Joint Operations

### Joint Creation

Joints are created using a definition-object pattern. Each joint type has a corresponding `b2DefaultXXXJointDef()` function to ensure all parameters are initialized to sane defaults, such as `constraintHertz` (60.0f) and `constraintDampingRatio` (2.0f).

```mermaid
sequenceDiagram
    participant App as Application
    participant World as b2World
    participant Internal as src/joint.c
    participant Solver as src/solver_set.c

    App->>App: b2DefaultRevoluteJointDef()
    App->>World: b2CreateRevoluteJoint(worldId, &def)
    World->>Internal: b2CreateJoint(world, &def, b2_revoluteJoint)
    Internal->>Internal: b2AllocId(&world->jointIdPool)
    Internal->>Solver: b2AddJointToSolverSet()
    Internal-->>App: Return b2JointId
```

Sources: [src/joint.c:23-34](), [src/joint.c:213-242]()

### Breakable Joints

Joints can be made breakable by setting `forceThreshold` or `torqueThreshold` in the `b2JointDef`. During the simulation step, if the internal constraint force exceeds these values, the joint can be flagged or destroyed. To check current forces, use `b2Joint_GetConstraintForce`.

| Function | Return Type | Implementation |
|----------|-------------|----------------|
| `b2Joint_GetConstraintForce` | `float` | `world->inv_h * reactionImpulse` |
| `b2Joint_GetConstraintTorque` | `float` | `world->inv_h * reactionImpulse` |

Sources: [src/joint.c:28-29](), [include/box2d/box2d.h:1500-1501](), [src/revolute_joint.c:194-199]()

## Constraint Tuning

Box2D uses a "Soft Step" solver. Most joints support tuning via Hertz (frequency) and Damping Ratio.

*   **Hertz**: Higher values make the joint stiffer. If Hertz is 0, the joint is as stiff as possible (within solver limits).
*   **Damping Ratio**: 0 is no damping, 1 is critical damping. Values > 1 are over-damped.

Sources: [src/joint.c:30-31](), [src/wheel_joint.c:109-110]()

## Specific Joint Details

### Distance Joint
Maintains a distance between two points. Supports a "length range" (min/max) and can act as a motor or a spring.
*   **Key Fields**: `minLength`, `maxLength`, `length`, `hertz`, `dampingRatio`.
*   **API Functions**: `b2DistanceJoint_SetRestLength` [src/distance_joint.c:19-32](), `b2DistanceJoint_EnableLimit` [src/distance_joint.c:41-48](), `b2DistanceJoint_SetLimits` [src/distance_joint.c:56-70](), `b2DistanceJoint_EnableSpring` [src/distance_joint.c:109-114](), `b2DistanceJoint_SetSpringForceRange` [src/distance_joint.c:123-134](), `b2DistanceJoint_SetSpringHertz` [src/distance_joint.c:143-150](), `b2DistanceJoint_SetSpringDampingRatio` [src/distance_joint.c:154-161](), `b2DistanceJoint_EnableMotor` [src/distance_joint.c:190-194]().
*   **Source**: [src/distance_joint.c:19-194]()

### Prismatic Joint
Provides one degree of freedom: translation along an axis fixed in Body A.
*   **Key Fields**: `localAxisA`, `enableLimit`, `lowerTranslation`, `upperTranslation`.
*   **Motor**: `enableMotor`, `motorSpeed`, `maxMotorForce`.
*   **API Functions**: `b2PrismaticJoint_EnableSpring` [src/prismatic_joint.c:15-25](), `b2PrismaticJoint_SetSpringHertz` [src/prismatic_joint.c:33-41](), `b2PrismaticJoint_SetSpringDampingRatio` [src/prismatic_joint.c:49-57](), `b2PrismaticJoint_SetTargetTranslation` [src/prismatic_joint.c:65-73](), `b2PrismaticJoint_EnableLimit` [src/prismatic_joint.c:81-91](), `b2PrismaticJoint_SetLimits` [src/prismatic_joint.c:112-124](), `b2PrismaticJoint_EnableMotor` [src/prismatic_joint.c:126-136](), `b2PrismaticJoint_SetTargetMotorSpeed` [src/prismatic_joint.c:144-152](), `b2PrismaticJoint_SetMaxMotorForce` [src/prismatic_joint.c:167-175]().
*   **Source**: [src/prismatic_joint.c:15-175]()

### Revolute Joint
Provides one degree of freedom: rotation about a shared point.
*   **Key Fields**: `lowerAngle`, `upperAngle` (clamped between -0.99π and 0.99π).
*   **API Functions**: `b2RevoluteJoint_EnableSpring` [src/revolute_joint.c:35-45](), `b2RevoluteJoint_SetSpringHertz` [src/revolute_joint.c:53-61](), `b2RevoluteJoint_SetSpringDampingRatio` [src/revolute_joint.c:69-77](), `b2RevoluteJoint_SetTargetAngle` [src/revolute_joint.c:85-93](), `b2RevoluteJoint_EnableLimit` [src/revolute_joint.c:101-111](), `b2RevoluteJoint_SetLimits` [src/revolute_joint.c:132-147](), `b2RevoluteJoint_EnableMotor` [src/revolute_joint.c:149-159](), `b2RevoluteJoint_SetTargetMotorSpeed` [src/revolute_joint.c:167-175](), `b2RevoluteJoint_SetMaxMotorTorque` [src/revolute_joint.c:183-191]().
*   **Source**: [src/revolute_joint.c:35-191]()

### Filter Joint
A new joint type in v3.0 that provides no physical constraint but allows users to utilize the joint graph for collision filtering between bodies that are logically connected but physically independent.
*   **Source**: [src/joint.c:47-54]()

### Weld Joint
Attempts to lock the relative transform between two bodies. It is recommended to use "soft" weld joints (non-zero Hertz) to prevent solver jitter in large chains.
*   **API Functions**: `b2WeldJoint_SetLinearHertz` [include/box2d/box2d.h:1400-1407](), `b2WeldJoint_SetLinearDampingRatio` [include/box2d/box2d.h:1415-1422](), `b2WeldJoint_SetAngularHertz` [include/box2d/box2d.h:1430-1437](), `b2WeldJoint_SetAngularDampingRatio` [include/box2d/box2d.h:1445-1452]().
*   **Source**: [include/box2d/box2d.h:1400-1452]()

### Wheel Joint
A specialized joint for vehicle wheels, combining a revolute joint with a suspension spring.
*   **API Functions**: `b2WheelJoint_EnableSpring` [src/wheel_joint.c:15-26](), `b2WheelJoint_SetSpringHertz` [src/wheel_joint.c:34-42](), `b2WheelJoint_SetSpringDampingRatio` [src/wheel_joint.c:50-58](), `b2WheelJoint_EnableLimit` [src/wheel_joint.c:66-77](), `b2WheelJoint_SetLimits` [src/wheel_joint.c:97-109](), `b2WheelJoint_EnableMotor` [src/wheel_joint.c:111-121](), `b2WheelJoint_SetTargetMotorSpeed` [src/wheel_joint.c:129-137](), `b2WheelJoint_SetMaxMotorTorque` [src/wheel_joint.c:152-160]().
*   **Source**: [src/wheel_joint.c:15-160]()

## Internal Data Flow: The JointSim

Joints are split into metadata (`b2Joint`) and simulation data (`b2JointSim`). `b2JointSim` structures are stored contiguously within **Solver Sets** (Awake, Sleeping, etc.) to maximize cache efficiency during the solver phase.

```mermaid
graph LR
    subgraph "World Memory"
        JArray["world->joints (Metadata)"]
    end
    subgraph "Constraint Graph (Awake Set)"
        Color1["Color 0 JointSims"]
        Color2["Color 1 JointSims"]
    end
    subgraph "Solver Set (Sleeping)"
        SleepSims["Sleeping JointSims"]
    end

    JArray -- "localIndex" --> Color1
    JArray -- "localIndex" --> SleepSims
```

Sources: [src/joint.c:130-141](), [src/joint.h:31-41](), [src/joint.h:231-263]()

---

# Page: Collision API

# Collision API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/collision.h
- samples/dynamic_mover.cpp
- samples/dynamic_mover.h
- shared/benchmarks.c
- src/core.h
- src/dynamic_tree.c

</details>



## Purpose and Scope

The Collision API provides low-level geometric functions for collision detection, distance queries, and spatial queries. These functions operate on shape primitives directly and are independent of the physics simulation. This API is useful for custom collision detection, raycasting, and geometric calculations outside of the world simulation.

For shape management within the physics simulation (attaching shapes to bodies), see [Shape API](#7.3). For internal collision detection algorithms, see [Shapes and Geometry](#3.1), [Narrow Phase](#3.3), and [Distance and Time of Impact](#3.4). For collision filtering rules, see [Collision Filtering](#3.5).

---

## Shape Primitives

Box2D provides five basic shape types that can be used for collision detection and geometry calculations.

### Shape Types

| Shape Type | Description | Key Fields |
|------------|-------------|------------|
| `b2Circle` | Solid circle | `center` (local position), `radius` |
| `b2Capsule` | Two semicircles connected by a rectangle | `center1`, `center2`, `radius` |
| `b2Polygon` | Convex polygon (up to `B2_MAX_POLYGON_VERTICES`) | `vertices[]`, `normals[]`, `centroid`, `radius`, `count` |
| `b2Segment` | Line segment with two-sided collision | `point1`, `point2` |
| `b2ChainSegment` | One-sided line segment with ghost vertices | `ghost1`, `segment`, `ghost2`, `chainId` |

The maximum polygon vertex count is defined by `B2_MAX_POLYGON_VERTICES` (8 vertices). Polygons include an optional `radius` field to create rounded polygons where each edge is expanded outward by the radius.

Sources: [include/box2d/collision.h:25-25](), [include/box2d/collision.h:124-198]()

### Shape Data Flow

```mermaid
graph LR
    subgraph "User Space"
        Points["Point Cloud<br/>b2Vec2[]"]
    end
    
    subgraph "Hull Generation"
        ComputeHull["b2ComputeHull"]
        ValidateHull["b2ValidateHull"]
        Hull["b2Hull<br/>points[], count"]
    end
    
    subgraph "Polygon Creation"
        MakePolygon["b2MakePolygon"]
        MakeBox["b2MakeBox"]
        MakeSquare["b2MakeSquare"]
        MakeOffset["b2MakeOffsetPolygon"]
    end
    
    subgraph "Collision Shapes"
        Circle["b2Circle<br/>center, radius"]
        Capsule["b2Capsule<br/>center1, center2, radius"]
        Polygon["b2Polygon<br/>vertices[], normals[]<br/>centroid, radius, count"]
        Segment["b2Segment<br/>point1, point2"]
    end
    
    Points --> ComputeHull
    ComputeHull --> Hull
    Hull --> ValidateHull
    Hull --> MakePolygon
    Hull --> MakeOffset
    
    MakePolygon --> Polygon
    MakeBox --> Polygon
    MakeSquare --> Polygon
    MakeOffset --> Polygon
```

Sources: [include/box2d/collision.h:124-178](), [include/box2d/collision.h:202-212]()

---

## Polygon Creation Functions

### Hull-Based Construction

The recommended way to create polygons is through hull computation, which ensures the polygon is convex and has counter-clockwise winding.

| Function | Purpose | Parameters |
|----------|---------|------------|
| `b2ComputeHull` | Compute convex hull from points | `points`, `count` |
| `b2ValidateHull` | Validate hull for convexity and collinearity | `hull` |
| `b2MakePolygon` | Create polygon from validated hull | `hull`, `radius` |
| `b2MakeOffsetPolygon` | Create transformed polygon from hull | `hull`, `position`, `rotation` |
| `b2MakeOffsetRoundedPolygon` | Create rounded transformed polygon | `hull`, `position`, `rotation`, `radius` |

Sources: [include/box2d/collision.h:202-212]()

### Direct Construction

For common shapes, Box2D provides direct construction functions that bypass hull computation:

| Function | Purpose | Output |
|----------|---------|--------|
| `b2MakeSquare` | Create square polygon | 4 vertices, axis-aligned |
| `b2MakeBox` | Create rectangular polygon | 4 vertices, axis-aligned |
| `b2MakeRoundedBox` | Create rounded rectangle | 4 vertices with radius |
| `b2MakeOffsetBox` | Create transformed rectangle | 4 vertices, positioned & rotated |
| `b2MakeOffsetRoundedBox` | Create rounded transformed rectangle | 4 vertices with radius |

Sources: [include/box2d/collision.h:214-230]()

---

## Mass Properties Computation

Mass properties include mass, center of mass, and rotational inertia. These functions compute properties for a given density (typically in kg/m²).

### Mass Data Structure

```c
typedef struct b2MassData
{
    float mass;                  // Mass in kilograms
    b2Vec2 center;               // Center of mass relative to shape origin
    float rotationalInertia;     // Rotational inertia about center of mass
} b2MassData;
```

Sources: [include/box2d/collision.h:111-122]()

### Mass Computation Functions

| Function | Shape Type |
|----------|------------|
| `b2ComputeCircleMass` | Circle |
| `b2ComputeCapsuleMass` | Capsule |
| `b2ComputePolygonMass` | Polygon |

Sources: [include/box2d/collision.h:232-235]()

---

## Ray Casting and Shape Casting

Ray casting and shape casting determine intersections between a moving point or shape and other static/dynamic shapes in the world.

### Cast Input Structures

`b2RayCastInput` defines the origin, translation, and maximum fraction for a ray. `b2ShapeCastInput` extends this for shapes, using a `b2ShapeProxy` to represent the moving shape. The `canEncroach` flag allows initial overlap for shapes with a non-zero radius.

```c
typedef struct b2RayCastInput
{
	b2Vec2 origin;
	b2Vec2 translation;
	float maxFraction;
} b2RayCastInput;

typedef struct b2ShapeCastInput
{
	b2ShapeProxy proxy;
	b2Vec2 translation;
	float maxFraction;
	bool canEncroach;
} b2ShapeCastInput;
```

Sources: [include/box2d/collision.h:28-38](), [include/box2d/collision.h:57-70]()

### Cast Output Structures

Box2D provides low-level local outputs and high-level world outputs, particularly important when `BOX2D_DOUBLE_PRECISION` is enabled.

```c
typedef struct b2CastOutput
{
    b2Vec2 normal;
    b2Vec2 point;
    float fraction;
    int iterations;
    bool hit;
} b2CastOutput;

// World-space variant for large world support
typedef struct b2WorldCastOutput
{
    b2Vec2 normal;
    b2Pos point;    // Double precision if enabled
    float fraction;
    int iterations;
    bool hit;
} b2WorldCastOutput;
```

Sources: [include/box2d/collision.h:74-108]()

### World Query Functions

These functions are entry points for the `b2World` to query its internal `b2DynamicTree`.

| Function | Purpose |
|----------|---------|
| `b2World_CastRay` | General ray cast with callback |
| `b2World_CastRayClosest` | Convenience for single closest hit |
| `b2World_CastShape` | Cast a shape proxy through the world |
| `b2World_OverlapAABB` | Test AABB against world shapes |
| `b2World_OverlapShape` | Test shape proxy against world shapes |

Sources: [include/box2d/box2d.h:66-98]()

---

## Character Mover API

The character mover API is designed for kinematic character controllers, allowing for smooth movement and sliding along surfaces. The `DynamicMover` class in the samples provides a concrete example of how to implement a character controller using these functions.

### Core Mover Functions

| Function | Purpose |
|----------|---------|
| `b2World_CastMover` | Special shape cast that reduces clipping and handles sliding |
| `b2World_CollideMover` | Gathers collision planes relative to a mover capsule |
| `b2SolvePlanes` | Solves for a new position given a set of collision planes |
| `b2ClipVector` | Clips a velocity vector against collision planes to prevent penetration |

### Code-to-Logic Association: Character Mover

```mermaid
graph TD
    subgraph "b2World API"
        CastMover["b2World_CastMover"]
        CollideMover["b2World_CollideMover"]
    end

    subgraph "Collision Plane Solver"
        SolvePlanes["b2SolvePlanes"]
        ClipVector["b2ClipVector"]
    end

    subgraph "Structures"
        Capsule["b2Capsule"]
        Plane["b2CollisionPlane"]
        Result["b2PlaneSolverResult"]
    end

    CastMover --> Capsule
    CollideMover --> Capsule
    CollideMover --> Plane
    Plane --> SolvePlanes
    SolvePlanes --> Result
    Plane --> ClipVector
```

Sources: [include/box2d/box2d.h:100-108](), [include/box2d/collision.h:816-848]()

### DynamicMover Sample Implementation

The `DynamicMover` class [samples/dynamic_mover.h:64-144]() demonstrates a full character controller implementation. It uses ray casting (`b2World_CastRay` [samples/dynamic_mover.cpp:224]()) to detect ground and a mover joint to control horizontal movement. The `Update` method [samples/dynamic_mover.cpp:208-418]() handles movement logic, including jumping and applying forces based on ground contact.

```mermaid
graph TD
    User["User Input (throttle, jump)"] --> DynamicMoverUpdate["DynamicMover::Update(timeStep, throttle, speedScale)"]
    DynamicMoverUpdate --> GetMoverPosition["b2Body_GetPosition(m_moverId)"]
    GetMoverPosition --> RayCastOrigin["Calculate Ray Cast Origin"]
    RayCastOrigin --> b2World_CastRay["b2World_CastRay(worldId, origin, translation, filter, CastCallback, &m_castResult)"]
    b2World_CastRay --> CastCallback["CastCallback"]
    CastCallback --> DynamicMoverCastResult["DynamicMoverCastResult (m_castResult)"]
    DynamicMoverCastResult --> OnGroundCheck["Check m_castResult.hit and normal for m_onGround, m_walkable"]
    OnGroundCheck --> PogoJointLogic["Pogo Joint Creation/Update Logic"]
    PogoJointLogic --> b2CreatePogoJoint["b2CreatePogoJoint"]
    PogoJointLogic --> b2PogoJoint_SetStiffness["b2PogoJoint_SetStiffness"]
    PogoJointLogic --> b2PogoJoint_SetDamping["b2PogoJoint_SetDamping"]
    PogoJointLogic --> b2PogoJoint_SetLength["b2PogoJoint_SetLength"]
    PogoJointLogic --> b2PogoJoint_SetImpulse["b2PogoJoint_SetImpulse"]
    PogoJointLogic --> b2PogoJoint_SetTargetVelocity["b2PogoJoint_SetTargetVelocity"]
    DynamicMoverUpdate --> MoverJointLogic["Mover Joint Update Logic"]
    MoverJointLogic --> b2MoverJoint_SetTargetLinearVelocity["b2MoverJoint_SetTargetLinearVelocity"]
    MoverJointLogic --> b2MoverJoint_SetMaxForce["b2MoverJoint_SetMaxForce"]
    User --> DynamicMoverJump["DynamicMover::Jump()"]
    DynamicMoverJump --> OnGroundCheckJump["Check m_onGround, m_walkable"]
    OnGroundCheckJump --> ApplyImpulse["b2Body_ApplyLinearImpulseToCenter"]
```

Sources: [samples/dynamic_mover.h:64-144](), [samples/dynamic_mover.cpp:208-418](), [samples/dynamic_mover.cpp:224]()

---

## Distance and Overlap Queries

Box2D uses the GJK (Gilbert-Johnson-Keerthi) algorithm for distance and overlap tests between convex shapes.

### Distance Query Components

- **`b2ShapeProxy`**: A point cloud and radius representation of a shape used by GJK [include/box2d/collision.h:42-52]().
- **`b2SimplexCache`**: Used to warm-start the GJK algorithm for incremental distance checks [include/box2d/collision.h:322-330]().
- **`b2ShapeDistance`**: The core function calculating the closest points between two proxies [include/box2d/collision.h:432-433]().

The `ShapeDistance` sample demonstrates the usage of `b2ShapeProxy` and `b2SimplexCache` for distance calculations between various shape types. It allows visualizing the simplex and caching behavior. [samples/sample_collision.cpp:16-73]()

### Overlap Queries

Overlap tests can be performed directly on shapes or via the world broad-phase.

| Function | Level |
|----------|-------|
| `b2TestOverlap` | Low-level test between two shape proxies |
| `b2World_OverlapAABB` | World-level test against an AABB |
| `b2World_OverlapShape` | World-level test against a shape proxy |

Sources: [include/box2d/collision.h:435-436](), [include/box2d/box2d.h:69-75]()

---

## Dynamic Tree and Broad Phase

The `b2DynamicTree` is the underlying acceleration structure for all world queries. It uses a binary AABB tree with `categoryBits` and `maskBits` for efficient culling.

### Tree Statistics
Queries return `b2TreeStats` to help profile performance:
```c
typedef struct b2TreeStats
{
    int nodeVisits;
    int leafVisits;
} b2TreeStats;
```

Sources: [include/box2d/collision.h:611-615](), [src/dynamic_tree.c:44-82]()

---

## Implementation Details: b2ClipVector

The `b2ClipVector` function is critical for character controllers to prevent "sticking" to walls. It takes a velocity and a set of collision planes, removing the component of velocity that points into any plane that was actively pushed against during the position solve.

```c
b2Vec2 b2ClipVector( b2Vec2 v, int planeCount, const b2CollisionPlane* planes );
```

Sources: [include/box2d/collision.h:848-848]()

---

# Page: Types and Definitions

# Types and Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/constants.h
- include/box2d/id.h
- include/box2d/math_functions.h
- include/box2d/math_types.h
- include/box2d/types.h
- src/types.c

</details>



## Purpose and Scope

This page documents the core data types, structures, and definitions used throughout the Box2D API. These types form the foundation for creating and configuring physics simulations, including mathematical primitives, definition structures for creating entities, ID-based handles, and callback interfaces for customization.

Box2D v3.x uses an ID-based API where internal objects are referenced by opaque handles. This ensures memory safety and allows the engine to move data internally for optimization without breaking user references.

---

## Core Mathematical Types

Box2D uses several fundamental mathematical types defined in [include/box2d/math_types.h](). These are used extensively across all API functions.

### b2Vec2 - 2D Vector
```c
typedef struct b2Vec2
{
    float x;
    float y;
} b2Vec2;
```
Represents a 2D vector or point. Used for local coordinates, velocities, forces, and other vector quantities [include/box2d/math_types.h:12-18](). Box2D provides functions like `b2Add`, `b2Sub`, `b2Dot`, and `b2Cross` for operations [include/box2d/math_functions.h:107-110](), [include/box2d/math_functions.h:145-148](), [include/box2d/math_functions.h:150-153]().

### b2Rot - 2D Rotation
```c
typedef struct b2Rot
{
    float c;  // cosine
    float s;  // sine
} b2Rot;
```
Represents a 2D rotation using a cosine/sine pair (unit complex number) [include/box2d/math_types.h:28-32](). This is more efficient than angles for repeated transformations. The identity rotation is `{1.0f, 0.0f}` [include/box2d/math_types.h:93](). Box2D uses a custom `b2ComputeCosSin` for deterministic results across platforms [include/box2d/math_functions.h:103-104]().

### b2Transform - Rigid Body Transform
```c
typedef struct b2Transform
{
    b2Vec2 p;
    b2Rot q;
} b2Transform;
```
Combines position and rotation [include/box2d/math_types.h:35-39](). Used for local-to-world and world-to-local coordinate transformations via `b2TransformPoint` and `b2InvTransformPoint` (not shown in provided files, but implied by common Box2D API patterns).

### b2Pos - World Position (Large World Support)
```c
#if defined( BOX2D_DOUBLE_PRECISION )
    typedef struct b2Pos { double x, y; } b2Pos;
#else
    typedef b2Vec2 b2Pos;
#endif
```
`b2Pos` is used for world-space positions [include/box2d/math_types.h:43-49](). When `BOX2D_DOUBLE_PRECISION` is defined, this type uses double precision to support large worlds (up to 100,000km) while maintaining sub-millimeter precision [include/box2d/constants.h:19-23](). Otherwise, it aliases `b2Vec2` for single-precision coordinates [include/box2d/math_types.h:61]().

### b2WorldTransform - World Transform (Large World Support)
```c
#if defined( BOX2D_DOUBLE_PRECISION )
    typedef struct b2WorldTransform
    {
        b2Pos p;
        b2Rot q;
    } b2WorldTransform;
#else
    typedef b2Transform b2WorldTransform;
#endif
```
`b2WorldTransform` combines a `b2Pos` for translation and a `b2Rot` for rotation [include/box2d/math_types.h:51-56](). This allows for double-precision positions in large world mode while keeping rotation in single precision, similar to Jolt's `DMat44` [include/box2d/math_types.h:51-56](). In single-precision mode, it aliases `b2Transform` [include/box2d/math_types.h:64]().

### b2AABB - Axis-Aligned Bounding Box
```c
typedef struct b2AABB
{
    b2Vec2 lowerBound;
    b2Vec2 upperBound;
} b2AABB;
```
Represents an axis-aligned bounding box with `lowerBound` and `upperBound` `b2Vec2` coordinates [include/box2d/math_types.h:75-79](). Used for broad-phase collision detection and spatial queries.

**Diagram: Core Mathematical Type Relationships**

```mermaid
graph TD
    subgraph "Mathematical Primitives"
        b2Vec2["b2Vec2 (float x, y)"]
        b2Rot["b2Rot (float c, s)"]
        b2Pos["b2Pos (double x, y OR float x, y)"]
        b2Transform["b2Transform (b2Vec2 p, b2Rot q)"]
        b2WorldTransform["b2WorldTransform (b2Pos p, b2Rot q)"]
        b2AABB["b2AABB (b2Vec2 lowerBound, upperBound)"]
    end
    
    subgraph "Composition and Aliasing"
        b2Vec2 --> b2Transform
        b2Rot --> b2Transform
        b2Pos --> b2WorldTransform
        b2Rot --> b2WorldTransform
        b2Vec2 -- "aliases if BOX2D_DOUBLE_PRECISION not defined" --> b2Pos_SinglePrecision[b2Pos (single precision)]
        b2Transform -- "aliases if BOX2D_DOUBLE_PRECISION not defined" --> b2WorldTransform_SinglePrecision[b2WorldTransform (single precision)]
    end

    subgraph "API Usage Examples"
        b2WorldDef_Gravity[b2WorldDef.gravity] --> b2Vec2
        b2RayResult_Point[b2RayResult.point] --> b2Pos
        b2RayResult_Normal[b2RayResult.normal] --> b2Vec2
        b2DebugDraw_Bounds[b2DebugDraw.drawingBounds] --> b2AABB
    end

    style b2Pos_SinglePrecision fill:#fff,stroke:#333,stroke-dasharray: 5 5
    style b2WorldTransform_SinglePrecision fill:#fff,stroke:#333,stroke-dasharray: 5 5
```
Sources: [include/box2d/math_types.h:12-79](), [include/box2d/math_functions.h:103-104](), [include/box2d/math_functions.h:107-110](), [include/box2d/math_functions.h:145-148](), [include/box2d/math_functions.h:150-153](), [include/box2d/constants.h:19-23](), [include/box2d/types.h:61-63](), [include/box2d/types.h:64-66](), [include/box2d/types.110-111]()

---

## ID Types and Validity

Box2D v3 uses opaque IDs to reference internal objects. All IDs follow a similar structure containing an index and a generation to detect stale handles.

### Common ID Structure
| ID Type | Purpose | File |
| :--- | :--- | :--- |
| `b2WorldId` | References a world instance | [include/box2d/id.h:37-42]() |
| `b2BodyId` | References a rigid body | [include/box2d/id.h:45-50]() |
| `b2ShapeId` | References a collision shape | [include/box2d/id.h:53-58]() |
| `b2ChainId` | References a chain instance | [include/box2d/id.h:61-66]() |
| `b2JointId` | References a joint instance | [include/box2d/id.h:69-74]() |
| `b2ContactId` | References a contact instance | [include/box2d/id.h:77-83]() |

### Null Semantics
- **Initialization**: An ID is considered "null" if initialized to zero, e.g., `b2BodyId id = {0};` or `b2BodyId id = B2_NULL_ID;` [include/box2d/id.h:15-29]().
- **Validation**: Use `B2_IS_NULL(id)` or `B2_IS_NON_NULL(id)` to check validity [include/box2d/id.h:108-111]().
- **Comparison**: Use `B2_ID_EQUALS(id1, id2)` to compare two IDs of the same type [include/box2d/id.h:114-116]().

**Diagram: ID Life Cycle and Structure**

```mermaid
graph TD
    subgraph "ID Creation and Usage"
        b2DefaultBodyDef_Call[b2DefaultBodyDef()] --> b2BodyDef_Struct[b2BodyDef]
        b2CreateBody_Call[b2CreateBody(worldId, &bodyDef)] --> b2BodyId_Return[b2BodyId]
        b2BodyId_Return -- "Used to reference body" --> b2GetBodyPosition_Call[b2GetBodyPosition(bodyId)]
        b2DestroyBody_Call[b2DestroyBody(bodyId)] -- "Invalidates" --> b2BodyId_Return
    end

    subgraph "Internal ID Structure (Example: b2BodyId)"
        b2BodyId_Struct{b2BodyId}
        b2BodyId_Struct -- "int32_t index1" --> Index[Index in internal array]
        b2BodyId_Struct -- "uint16_t world0" --> WorldIndex[World index (for multi-world support)]
        b2BodyId_Struct -- "uint16_t generation" --> Generation[Generation count (for stale handle detection)]
    end

    subgraph "ID Utility Macros"
        b2BodyId_Return -- "Check null" --> B2_IS_NULL_Macro[B2_IS_NULL(id)]
        b2BodyId_Return -- "Check non-null" --> B2_IS_NON_NULL_Macro[B2_IS_NON_NULL(id)]
        b2BodyId_Return -- "Compare" --> B2_ID_EQUALS_Macro[B2_ID_EQUALS(id1, id2)]
    end

    subgraph "ID Storage/Loading"
        b2BodyId_Return -- "Store to uint64_t" --> b2StoreBodyId_Call[b2StoreBodyId(id)]
        b2LoadBodyId_Call[b2LoadBodyId(uint64_t)] -- "Load from uint64_t" --> b2BodyId_Return
    end
```
Sources: [include/box2d/id.h:1-201]()

---

## Definition Structures

Definitions are temporary objects used to bundle creation parameters. They must be initialized using the appropriate `b2Default*Def()` function to ensure compatibility with future versions [include/box2d/types.h:183-184]().

### b2WorldDef - World Configuration
Controls global simulation parameters like gravity and multithreading [include/box2d/types.h:104-179]().
- `gravity`: `b2Vec2` defining world acceleration [include/box2d/types.h:110]().
- `restitutionThreshold`: Speed threshold for restitution [include/box2d/types.h:113-114]().
- `contactHertz`, `contactDampingRatio`, `contactSpeed`: Parameters for contact stabilization [include/box2d/types.h:127-137]().
- `workerCount`: Number of threads for parallel execution [include/box2d/types.h:140-147]().
- `enqueueTask` / `finishTask`: Callbacks for custom task system integration [include/box2d/types.h:149-156]().
- `capacity`: Optional initial capacities for various object types to avoid runtime allocations [include/box2d/types.h:171-172]().

### b2BodyDef - Body Configuration
Holds data needed to construct a rigid body [include/box2d/types.h:200-270]().
- `type`: `b2_staticBody`, `b2_kinematicBody`, or `b2_dynamicBody` [include/box2d/types.h:188-194]().
- `position`: Initial world position (`b2Pos`) [include/box2d/types.h:202]().
- `rotation`: Initial rotation (`b2Rot`) [include/box2d/types.h:203]().
- `isBullet`: Enables continuous collision detection for high-speed objects [include/box2d/types.h:240]().
- `motionLocks`: `b2MotionLocks` structure to restrict linear and angular movement [include/box2d/types.h:204-209]().

### b2ShapeDef - Shape Configuration
Defines collision geometry and material properties [include/box2d/types.h:388-444]().
- `material`: `b2SurfaceMaterial` containing `friction` and `restitution` [include/box2d/types.h:390]().
- `density`: Used to calculate body mass [include/box2d/types.h:391]().
- `filter`: `b2Filter` for category/mask collision filtering [include/box2d/types.h:392]().
- `isSensor`: If true, the shape generates contact events but no collision response [include/box2d/types.h:393]().

### b2ChainDef - Chain Shape Configuration
Specific definition for chain shapes [include/box2d/types.h:447-470]().
- `points`: Array of vertices defining the chain [include/box2d/types.h:449]().
- `materials`: Array of `b2SurfaceMaterial` for each segment, or a single material for all [include/box2d/types.h:451]().
- `ghost1`, `ghost2`: Optional ghost vertices for smooth collision at endpoints [include/box2d/types.h:455-456]().

Sources: [include/box2d/types.h:104-470](), [src/types.c:11-30](), [src/types.c:33-46](), [src/types.c:61-71](), [src/types.c:82-99]()

---

## Callback Interfaces

Box2D provides several function prototypes for user-defined behavior.

### Task System Callbacks
Used to integrate Box2D with an external task scheduler (e.g., enkiTS).
- `b2TaskCallbackFcn`: The actual work function provided by Box2D, executed on a worker thread [include/box2d/types.h:21-25]().
- `b2EnqueueTaskCallbackFcn`: User function to submit a task to their scheduler. Returns a user-defined task object [include/box2d/types.h:27-30]().
- `b2FinishTaskCallbackFcn`: User function to wait for a specific task object returned by `b2EnqueueTaskCallbackFcn` [include/box2d/types.h:32-33]().

### Material Mixing Callbacks
Allow custom logic for combining friction and restitution between two shapes. These are called from worker threads and should not modify Box2D state or user application state [include/box2d/types.h:34-36](), [include/box2d/types.h:40-42]().
- `b2FrictionCallbackFcn`: `float(float frictionA, uint64_t userMaterialIdA, float frictionB, uint64_t userMaterialIdB)` [include/box2d/types.h:37-39]().
- `b2RestitutionCallbackFcn`: `float(float restitutionA, uint64_t userMaterialIdA, float restitutionB, uint64_t userMaterialIdB)` [include/box2d/types.h:43-45]().

Sources: [include/box2d/types.h:21-45]()

---

## Constants and Limits

Key simulation limits are defined in [include/box2d/constants.h]().

| Constant | Value / Description |
| :--- | :--- |
| `B2_HUGE` | `( ( 100000.0f * 1000.0f ) * b2_lengthUnitsPerMeter )` (double precision) or `( ( 100.0f * 1000.0f ) * b2_lengthUnitsPerMeter )` (single precision). Used to detect bad values and represents a large coordinate limit [include/box2d/constants.h:19-23](). |
| `B2_MAX_WORKERS` | 32. Maximum parallel workers, used for some fixed-size arrays [include/box2d/constants.h:26](). |
| `B2_MAX_TASKS` | 256. Maximum number of tasks queued per world step, allowing external task systems to use fixed-size arrays [include/box2d/constants.h:29-32](). |
| `B2_GRAPH_COLOR_COUNT` | 24. Maximum number of colors in the constraint graph for parallel solving [include/box2d/constants.h:36](). |
| `B2_LINEAR_SLOP` | `0.005f * b2_lengthUnitsPerMeter`. A small length used as a collision and constraint tolerance, typically 0.5cm [include/box2d/constants.h:41](). |
| `B2_MAX_WORLDS` | 128. Maximum number of simultaneous worlds that can be allocated [include/box2d/constants.h:46](). |
| `B2_NAME_LENGTH` | 10. Maximum length of a body name [include/box2d/constants.h:51](). |
| `B2_MAX_ROTATION` | `0.25f * B2_PI`. Maximum rotation of a body per time step, used to prevent numerical problems and ensure continuous collision [include/box2d/constants.h:56-57](). |
| `B2_SPECULATIVE_DISTANCE` | `4.0f * B2_LINEAR_SLOP`. Distance for limited speculative collision, typically 2cm [include/box2d/constants.h:62](). |
| `B2_CONTACT_RECYCLE_DISTANCE` | `10.0f * B2_LINEAR_SLOP`. Default distance for recycling contacts [include/box2d/constants.h:65](). |
| `B2_CONTACT_RECYCLE_COS_ANGLE` | `0.98f`. Default angular threshold for recycling contacts (approx. 11.5 degrees) [include/box2d/constants.h:68](). |
| `B2_MAX_AABB_MARGIN` | `0.05f * b2_lengthUnitsPerMeter`. Used to fatten AABBs in the dynamic tree, typically 5cm [include/box2d/constants.h:77](). |
| `B2_AABB_MARGIN_FRACTION` | `0.125f`. Fraction of maximum extent used for small object AABB margins [include/box2d/constants.h:80](). |
| `B2_TIME_TO_SLEEP` | `0.5f`. Time a body must be still before going to sleep [include/box2d/constants.h:83](). |
| `B2_MAX_RESTITUTION_ITERATIONS` | 63. Maximum number of restitution iterations to avoid solver overflow [include/box2d/constants.h:86](). |

Sources: [include/box2d/constants.h:1-86]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/container.h
- src/core.c
- src/physics_world.c
- test/test_container.c

</details>



## Purpose and Scope

This page provides an overview of Box2D's memory management strategies and data-oriented design principles. Box2D employs a carefully crafted memory architecture to achieve high performance through cache efficiency, SIMD parallelism, and minimal allocations. The engine uses a combination of custom allocators, dynamic arrays, ID pools, and Structure-of-Arrays (SoA) layouts to organize simulation data.

For detailed information about providing custom allocation functions and the internal pooling strategy, see [Custom Allocators](#8.1). For details on the data-oriented design, contiguous arrays, bitsets, and hash tables, see [Internal Data Structures](#8.2).

## Design Philosophy

Box2D follows a **data-oriented design** approach that prioritizes:

1.  **Cache-friendly memory layouts**: Data is organized to minimize cache misses during iteration.
2.  **Structure-of-Arrays (SoA)**: Separate arrays for different component types enable efficient SIMD operations.
3.  **Minimal allocations**: Custom allocators and object pools reduce dynamic allocation overhead.
4.  **Stable handles**: ID-based indirection provides stable references despite internal data movement.

The memory system is designed to support a multithreaded solver architecture, where multiple worker threads process independent subsets of data in parallel.

Sources: [src/core.c:1-237]()

## Memory Allocation Architecture

Box2D provides a centralized allocation system that can be overridden by the user to integrate with custom memory managers.

```mermaid
graph TB
    subgraph "Public API Layer"
        SetAlloc["b2SetAllocator"]
        GetCount["b2GetByteCount"]
    end
    
    subgraph "Internal Core (core.c)"
        b2Alloc["b2Alloc<br/>32-byte aligned"]
        b2Free["b2Free"]
        b2GrowAlloc["b2GrowAlloc<br/>(realloc-style)"]
    end
    
    subgraph "Internal Subsystems"
        World["b2World<br/>physics_world.c"]
        BroadPhase["b2BroadPhase<br/>broad_phase.c"]
        Graph["b2ConstraintGraph<br/>constraint_graph.c"]
        IdPool["b2IdPool<br/>id_pool.c"]
        SolverSets["b2SolverSet<br/>solver_set.c"]
        BitSet["b2BitSet<br/>bitset.c"]
        Array["b2Array<br/>container.h"]
    end
    
    SetAlloc -->|"Registers callbacks"| b2Alloc
    b2Alloc -->|"Used by"| World
    b2Alloc -->|"Used by"| BroadPhase
    b2Alloc -->|"Used by"| Graph
    b2Alloc -->|"Used by"| IdPool
    b2Alloc -->|"Used by"| SolverSets
    b2Alloc -->|"Used by"| BitSet
    b2Alloc -->|"Used by"| Array
    GetCount -->|"Reads b2_byteCount"| b2Alloc
```

Sources: [src/core.c:124-237](), [src/physics_world.c:186-203](), [src/physics_world.c:111-118](), [src/physics_world.c:131-135]()

### Alignment and SIMD

All allocations in Box2D are enforced to be **32-byte aligned** [src/core.c:141](). This is a strict requirement to support 256-bit SIMD (AVX2) operations without segmentation faults [src/core.c:148-149](). If a user provides a custom allocator via `b2SetAllocator`, the provided `b2AllocFcn` must respect the `alignment` parameter [src/core.c:145]().

### Allocation Tracking

The engine tracks the total number of bytes currently allocated via a global atomic counter `b2_byteCount` [src/core.c:122-123](). Users can query this at any time using `b2GetByteCount()` to monitor the physics engine's memory footprint [src/core.c:234-237]().

Sources: [src/core.c:122-237]()

## Data-Oriented Memory Layout

### Structure-of-Arrays (SoA)

Box2D utilizes SoA patterns to ensure that "hot" simulation data is packed contiguously, improving cache hit rates during the constraint solving phase. For example, a body's simulation data (transform, mass) is often stored separately from its state data (velocity).

| Data Type | Role |
| :--- | :--- |
| `b2BodySim` | Static/Kinematic/Dynamic simulation data (Hot) |
| `b2BodyState` | Velocity and motion deltas (Very Hot) |
| `b2TreeNode` | AABB tree nodes for collision |

Sources: [src/physics_world.c:193-194]()

### Dynamic Tree Memory

The `b2DynamicTree` manages its own pool of `b2TreeNode` structures. It uses a linked-list based free list to manage holes in the node array. When the tree needs to grow, it uses `b2Alloc` to create a larger buffer and copies the existing nodes.

Sources: [src/physics_world.c:187]()

## Stable Handles and Indirection

Box2D uses a two-level indirection model. Users interact with `b2BodyId`, `b2ShapeId`, etc., which are stable handles. Internally, these IDs map to indices in contiguous arrays.

```mermaid
graph LR
    subgraph "User Space"
        Handle["b2BodyId<br/>(index, world, generation)"]
    end
    
    subgraph "Internal Storage"
        World["b2World"]
        IdPool["b2IdPool"]
        BodiesArray["b2Array<b2Body>"]
    end
    
    Handle -- "Maps to" --> IdPool
    IdPool -- "Provides index for" --> BodiesArray
    BodiesArray -- "Contains actual data" --> "b2Body"
```

This design allows Box2D to move data internally (e.g., for cache optimization or during "swap-and-pop" deletions) without invalidating the handles held by the user. For example, `b2World` manages `b2BodyIdPool` to allocate and free body IDs, which then correspond to indices in its `bodies` array [src/physics_world.c:191-193]().

Sources: [src/physics_world.c:40-65](), [src/physics_world.c:191-193]()

## Summary of Subsystems

- **Custom Allocators**: The entry point for all memory operations. Allows integration with engine-specific memory pools. For details, see [Custom Allocators](#8.1).
- **Internal Data Structures**: The implementation of SoA, bitsets, and free-list arrays that power the high-speed simulation. For details, see [Internal Data Structures](#8.2).
- **Arena Allocation**: Used for transient per-frame data, such as contact manifolds and temporary solver constraints, to avoid heap fragmentation.

Sources: [src/core.c:1-237](), [src/physics_world.c:1-30]()

---

# Page: Custom Allocators

# Custom Allocators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- build.zig
- build.zig.zon
- include/box2d/base.h
- src/core.c
- src/physics_world.c

</details>



## Purpose and Scope

This page documents how to provide custom memory allocation functions to Box2D. Custom allocators allow you to control where and how Box2D allocates memory, which is useful for memory tracking, profiling, custom memory pools, or platform-specific requirements. This page covers the allocator interface, requirements, and internal memory management patterns.

For information about the internal data structures that use these allocators, see [8.2 Internal Data Structures]().

---

## Setting Custom Allocators

Box2D provides a global allocator interface that can be configured to override the default system-level memory management. The allocator is set using `b2SetAllocator()`, which accepts two function pointers for allocation and deallocation.

### Allocator Interface

```mermaid
graph TD
    App["Application Code"]
    SetAlloc["b2SetAllocator()"]
    AllocFcn["b2AllocCallbackFcn"]
    FreeFcn["b2FreeCallbackFcn"]
    
    GlobalAlloc["Internal Global State (b2_allocFcn, b2_freeFcn)"]
    
    b2Alloc["b2Alloc()"]
    b2Free["b2Free()"]
    
    World["b2World"]
    Body["b2Body"]
    Shape["b2Shape"]
    
    App --> SetAlloc
    SetAlloc --> AllocFcn
    SetAlloc --> FreeFcn
    AllocFcn --> GlobalAlloc
    FreeFcn --> GlobalAlloc
    
    World --> b2Alloc
    Body --> b2Alloc
    Shape --> b2Alloc
    
    World --> b2Free
    Body --> b2Free
    Shape --> b2Free
    
    b2Alloc --> GlobalAlloc
    b2Free --> GlobalAlloc
```

**Sources:** [src/core.c:119-128](), [include/box2d/base.h:103-105]()

### Function Signatures

The custom allocator functions must match the prototypes defined in the base header:

| Function | Signature | Purpose |
|----------|-----------|---------|
| Allocation | `void* b2AllocCallbackFcn(size_t size, int alignment)` | Allocate memory with specified size and alignment |
| Deallocation | `void b2FreeCallbackFcn(void* mem, size_t size)` | Free previously allocated memory |

Both `size` and `alignment` are measured in bytes. The `alignment` parameter is guaranteed to be a power of two [include/box2d/base.h:88-95]().

### Example Implementation

```c
void* MyAlloc(size_t size, int alignment) {
    // Note: Box2D internal b2Alloc already ensures size is multiple of 32
    return _aligned_malloc(size, (size_t)alignment);
}

void MyFree(void* mem, size_t size) {
    _aligned_free(mem);
}

// Set during application startup
b2SetAllocator(MyAlloc, MyFree);
```

**Sources:** [src/core.c:124-128](), [include/box2d/base.h:103-105]()

---

## Allocator Requirements

### Alignment and SIMD

Box2D is designed for high performance and uses SIMD instructions where available. To support 256-bit SIMD (like AVX2), all internal allocations are forced to `B2_ALIGNMENT` (32-byte) alignment [src/core.c:141-141]().

**Key Implementation Details:**
- **Rounding:** `b2Alloc` automatically rounds up the requested `size` to the nearest multiple of `B2_ALIGNMENT` bytes [src/core.c:141-141]().
- **Validation:** Internal asserts verify that the pointer returned by a custom allocator is actually `B2_ALIGNMENT`-byte aligned [src/core.c:148-149](), [src/core.c:169-170]().

```mermaid
graph LR
    subgraph "b2Alloc Logic"
        Req["Requested Size (size_t size)"]
        AlignSize["Calculate alignedSize = ((size - 1) | (B2_ALIGNMENT - 1)) + 1"]
        CheckCustomAlloc["IF b2_allocFcn IS NOT NULL"]
        CallCustom["Call b2_allocFcn(alignedSize, B2_ALIGNMENT)"]
        CallDefault["ELSE Call platform-specific aligned allocation"]
        AssertAlign["B2_ASSERT(ptr is B2_ALIGNMENT-byte aligned)"]
        ReturnPtr["Return ptr"]
    end
    
    Req --> AlignSize
    AlignSize --> CheckCustomAlloc
    CheckCustomAlloc -- YES --> CallCustom
    CheckCustomAlloc -- NO --> CallDefault
    CallCustom --> AssertAlign
    CallDefault --> AssertAlign
    AssertAlign --> ReturnPtr
```

**Sources:** [src/core.c:131-173]()

### Thread Safety

While Box2D uses a task system for parallel simulation, the core `b2Alloc` and `b2Free` functions include atomic operations to track total memory usage safely across threads [src/core.c:137-137](), [src/core.c:205-205](). However, your custom `b2AllocCallbackFcn` and `b2FreeCallbackFcn` must be thread-safe if you are stepping the world using multiple worker threads, as various internal arrays may grow during the simulation step.

### Memory Tracking

Box2D provides a built-in mechanism to track the total number of bytes currently allocated.
- `b2GetByteCount()`: Returns the total number of bytes currently allocated by Box2D [include/box2d/base.h:108-108]().
- **Implementation**: Uses an atomic 64-bit integer (`b2_byteCount`) to track allocations and deallocations [src/core.c:122-122](), [src/core.c:235-237]().

**Sources:** [src/core.c:122-122](), [src/core.c:137-137](), [src/core.c:205-205](), [src/core.c:235-237](), [include/box2d/base.h:108-108]()

---

## Internal Memory Management Patterns

### ID Pool System

Box2D minimizes frequent small allocations by using an ID pool system. Instead of allocating a new object for every body or shape, it uses contiguous arrays and recycles indices via `b2IdPool`. For example, `b2World` uses `b2IdPool` for `bodyIdPool` and `solverSetIdPool` [src/physics_world.c:191-198]().

```mermaid
graph TD
    subgraph "b2IdPool Structure"
        FreeArray["freeArray (b2Array<int>)"]
        NextIndex["nextIndex (int)"]
    end
    
    AllocId["b2AllocId(b2IdPool*)"]
    FreeId["b2FreeId(b2IdPool*, int)"]
    
    AllocId -->|Check freeArray| Pop["Pop from freeArray"]
    AllocId -->|If empty| Inc["Return nextIndex++"]
    
    FreeId --> Push["Push ID to freeArray"]
```

**ID Allocation Flow:**
1. `b2AllocId` checks if any IDs are available in the `freeArray` [src/id_pool.c:21-26]().
2. If the `freeArray` is empty, it increments `nextIndex` and returns the new ID [src/id_pool.c:28-30]().
3. When an object is destroyed, `b2FreeId` adds the ID back to the `freeArray` for future reuse [src/id_pool.c:33-38]().

**Sources:** [src/id_pool.c:6-38](), [src/physics_world.c:191-198]()

### Growth Strategy

Box2D uses dynamic arrays that grow as needed. When an array (like the body array) exceeds its capacity, `b2GrowAlloc` or `b2GrowAllocZero` is called.
- These functions allocate a new larger block, copy the old data, and free the old block [src/core.c:209-232]().
- `b2GrowAllocZero` additionally zeroes out the newly allocated portion [src/core.c:220-232]().
- This approach amortizes the cost of allocations over the lifetime of the simulation.

**Sources:** [src/core.c:209-232]()

---

## Assertion and Logging

In addition to memory, you can customize how Box2D handles errors and diagnostic information.

### Custom Assertions
By default, Box2D prints assertion failures to `stderr` and returns 1 to trigger a breakpoint [src/core.c:49-56](). You can override this using `b2SetAssertCallback` [include/box2d/base.h:111-112](). The custom function `b2AssertCallbackFcn` should return non-zero to break to the debugger [include/box2d/base.h:98-98]().

**Sources:** [src/core.c:49-75](), [include/box2d/base.h:98-98](), [include/box2d/base.h:111-112]()

### Custom Logging
Box2D logs warnings and information through a global log handler. Use `b2SetLogCallback` to redirect this output (e.g., to an in-game console or a file) [include/box2d/base.h:115-116]().

**Sources:** [src/core.c:78-99](), [include/box2d/base.h:115-116]()

---

## Default Implementation

If no custom allocator is provided, Box2D falls back to platform-specific aligned allocation:
- **Windows**: `_aligned_malloc` and `_aligned_free` [src/core.c:155-156](), [src/core.c:198-199]().
- **Android**: `posix_memalign` [src/core.c:157-163]().
- **Other Platforms**: `aligned_alloc` or standard `free` [src/core.c:164-165](), [src/core.c:200-201]().

**Sources:** [src/core.c:155-165](), [src/core.c:198-201]()

---

# Page: Internal Data Structures

# Internal Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/box2d.natvis
- src/container.h
- src/table.c
- test/test_container.c

</details>



## Purpose and Scope

This page documents Box2D's data-oriented design that separates organizational structures from simulation structures. This separation enables cache-efficient parallel processing during the physics step while maintaining a clean API and robust entity management. Organizational structures (`b2Body`, `b2Shape`, `b2Joint`, `b2Contact`) handle identity, relationships, and lifetime management. Simulation structures (`b2BodySim`, `b2BodyState`, `b2ContactSim`, `b2JointSim`) contain only the data needed for constraint solving and are organized into arrays for efficient SIMD and multi-threaded processing.

For information about how simulation structures are organized into solver sets and islands, see page 2.7. For custom allocators and memory pools, see page 8.1.

---

## Overview

Box2D employs a dual-structure design where each physics entity type has two representations:

1. **Organizational Structure**: Stable, ID-indexed, manages relationships and metadata.
2. **Simulation Structure**: Transient, array-based, optimized for constraint solving.

This separation allows the solver to operate on tightly packed arrays of simulation data without traversing pointer chains or accessing cold data.

**Title: Organizational vs Simulation Structures**
```mermaid
graph TB
    subgraph "Organizational Structures (b2World)"
        B2Body["b2Body<br/>bodies array"]
        B2Shape["b2Shape<br/>shapes array"]
        B2Joint["b2Joint<br/>joints array"]
        B2Contact["b2Contact<br/>contacts array"]
    end
    
    subgraph "Simulation Structures (b2SolverSet)"
        B2BodySim["b2BodySim<br/>bodySims array"]
        B2BodyState["b2BodyState<br/>bodyStates array"]
        B2ContactSim["b2ContactSim<br/>contactSims array"]
        B2JointSim["b2JointSim<br/>jointSims array"]
    end
    
    B2Body -->|"setIndex, localIndex"| B2BodySim
    B2Body -->|"setIndex, localIndex"| B2BodyState
    B2Contact -->|"setIndex, localIndex"| B2ContactSim
    B2Joint -->|"setIndex, localIndex"| B2JointSim
    
    B2BodySim -.->|"bodyId"| B2Body
    B2ContactSim -.->|"shapeIdA, shapeIdB"| B2Shape
    B2JointSim -.->|"bodyIdA, bodyIdB"| B2Body
```

Sources: [src/box2d.natvis:87-97](), [src/box2d.natvis:99-109]()

---

## Organizational Structures

Organizational structures are the source of truth for entity identity and relationships. They persist for the lifetime of the entity and are indexed by stable IDs. These structures live in `b2World` arrays and are accessed by user-facing API functions.

**Title: Organizational Structure Layout**
```mermaid
graph LR
    subgraph "b2Body"
        BodyId["id (int)"]
        BodyGen["generation (uint16)"]
        BodySet["setIndex (int)"]
        BodyLocal["localIndex (int)"]
        BodyType["type (b2BodyType)"]
        BodyShapes["headShapeId (int)"]
        BodyJoints["headJointKey (int)"]
        BodyContacts["headContactKey (int)"]
        BodyIsland["islandId (int)"]
    end
```

Sources: [src/box2d.natvis:71-73]()

### Key Characteristics

| Structure | Primary Responsibility | Key Fields |
|-----------|------------------------|------------|
| `b2Body` | Entity identity, relationships | `id`, `generation`, `setIndex`, `localIndex`, shape/joint/contact lists |
| `b2Shape` | Geometry, collision filtering | `bodyId`, `type`, geometry union, `proxyKey`, `filter` |

All organizational structures contain `setIndex` and `localIndex` fields that point to their corresponding simulation structure in a `b2SolverSet`.

Sources: [src/box2d.natvis:71-73]()

---

## Simulation Structures

Simulation structures contain only the data required for constraint solving. They are organized into contiguous arrays within `b2SolverSet` for cache efficiency and parallel processing.

**Title: Simulation Structure Layout**
```mermaid
graph LR
    subgraph "b2BodySim"
        SimTransform["transform (b2WorldTransform)"]
        SimCenter["center (b2Pos)"]
        SimInvMass["invMass (float)"]
        SimInvInertia["invInertia (float)"]
        SimBodyId["bodyId (int)"]
    end
    
    subgraph "b2BodyState"
        StateLinVel["linearVelocity (b2Vec2)"]
        StateAngVel["angularVelocity (float)"]
        StateDeltaPos["deltaPosition (b2Vec2)"]
        StateDeltaRot["deltaRotation (b2Rot)"]
        StateFlags["flags (uint32)"]
    end
```

Sources: [src/box2d.natvis:131-138]()

### Simulation Structure Characteristics

| Structure | Location | Purpose | Hot Data |
|-----------|----------|---------|----------|
| `b2BodySim` | `b2SolverSet.bodySims` | Transform, mass properties, forces | `transform`, `center`, `invMass`, `invInertia` |
| `b2BodyState` | `b2SolverSet.bodyStates` | Velocities and position deltas | `linearVelocity`, `angularVelocity`, `deltaPosition`, `deltaRotation` |

The `b2BodyState` is designed for fast conversion to and from SIMD via scatter-gather. Only awake dynamic and kinematic bodies have a body state.

Sources: [src/box2d.natvis:131-138]()

---

## Container Types

Box2D uses specialized internal containers to manage these structures efficiently.

### Dynamic Arrays

The engine uses a macro-based dynamic array system `b2Array(T)` defined in `container.h`. These arrays maintain a contiguous block of memory, a `count`, and a `capacity`.

**Title: Array Management Logic**
```mermaid
graph TD
    Push["b2Array_Push"] --> Check{"count == capacity?"}
    Check -->|"Yes"| Grow["b2Array_Grow"]
    Grow --> Reserve["b2Array_Reserve"]
    Reserve --> Realloc["b2GrowAlloc"]
    Realloc --> Add["Assign data[count]"]
    Check -->|"No"| Add
    Add --> Inc["count++"]
```

- **Declaration**: `b2DeclareArray(T)` and `b2DeclareArrayNative(T)` macros define the `b2DynamicArray_T` struct [src/container.h:15-29]().
- **Creation**: `b2Array_Create` initializes an array to empty, while `b2Array_CreateN` allocates initial capacity [src/container.h:37-53]().
- **Growth**: `b2Array_Reserve` ensures a minimum capacity, reallocating and copying data if needed using `b2GrowAlloc` [src/container.h:66-74](). `b2Array_Grow` doubles the capacity if needed [src/container.h:78-87]().
- **Resizing**: `b2Array_Resize` and `b2Array_ResizeAndSetZero` adjust the `count` and `capacity` [src/container.h:144-168]().
- **Adding Elements**: `b2Array_Push` adds an element to the end, growing the array if necessary [src/container.h:100-109](). `b2Array_Emplace` returns a pointer to a newly allocated slot at the end [src/container.h:111-119]().
- **Removal**: `b2Array_RemoveSwap` removes an element at a given index by swapping it with the last element, providing O(1) removal time [src/container.h:132-142](). `b2Array_Pop` removes and returns the last element [src/container.h:121-129]().
- **Access**: `b2Array_Get` provides indexed access to elements [src/container.h:90-98]().
- **Destruction**: `b2Array_Destroy` frees the allocated memory and resets the array state [src/container.h:55-63]().

Sources: [src/container.h:15-168](), [test/test_container.c:27-32](), [test/test_container.c:34-42](), [test/test_container.c:107-124](), [test/test_container.c:128-154](), [test/test_container.c:156-179]()

### Hash Sets

The `b2HashSet` is used for efficient key-based lookups (e.g., contact pairs). It uses open addressing with linear probing.

- **Creation and Destruction**: `b2CreateSet` initializes a hash set with a given capacity (rounded up to a power of 2), allocating memory for `b2SetItem`s. `b2DestroySet` frees this memory [src/table.c:18-45]().
- **Clearing**: `b2ClearSet` resets the count and zeroes out the items, effectively emptying the set without reallocating [src/table.c:47-51]().
- **Hashing**: `b2KeyHash` uses a Murmur-inspired hash function to generate a 64-bit hash from a `uint64_t` key [src/table.h:25-35]().
- **Finding Slots**: `b2FindSlot` implements linear probing to find the correct slot for a key or an empty slot. It iterates through `items` until it finds the key or an empty slot (`key == 0`) [src/table.c:53-70]().
- **Adding Keys**: `b2AddKey` adds a key to the set. If the load factor (`2 * set->count >= set->capacity`) is too high, `b2GrowTable` is called to double the capacity and rehash all existing items [src/table.c:138-161]().
- **Removing Keys**: `b2RemoveKey` removes a key and then rehashes subsequent elements in the probe sequence to maintain correct lookup behavior [src/table.c:164-224]().
- **Checking Existence**: `b2ContainsKey` and `b2ContainsHashedKey` check if a key is present in the set [src/table.c:116-131]().

Sources: [src/table.h:25-80](), [src/table.c:18-224]()

### Bitsets

The `b2BitSet` provides fast operations on large arrays of bits, used for tracking changed shapes or awake bodies.

- **Storage**: Bits are packed into `uint64_t` blocks.
- **Operations**: `b2SetBit`, `b2ClearBit`, and `b2GetBit` use bitwise shifts and masks.
- **Bulk Operations**: `b2InPlaceUnion` performs a bitwise OR across two bitsets for fast merging.
- **Counting Set Bits**: `b2CountSetBits` iterates through the `uint64_t` blocks and uses `b2PopCount64` to count set bits efficiently [src/table.c:228-237]().

Sources: [src/table.c:228-237]()

---

## ID Management

To provide stable handles to users while internal arrays are reorganized (via swap-and-pop), Box2D uses an ID pool system.

### ID Pools

The `b2IdPool` manages the allocation and recycling of integer indices.

- **Allocation**: If the `freeArray` is not empty, it pops a recycled ID. Otherwise, it increments `nextIndex`.
- **Recycling**: When an entity is destroyed, its index is pushed back into the `freeArray`.
- **Validation**: In validation builds, the pool can verify if an ID is currently in use or free to catch use-after-free errors.

### Handle Structure

A `b2BodyId` (and similar IDs) consists of:
1. `index1`: The array index + 1 (0 is null).
2. `world0`: The world index.
3. `generation`: A counter on the organizational structure that increments every time the slot is reused.

Sources: [src/box2d.natvis:37-42]()

---

# Page: Sample Applications

# Sample Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/main.cpp
- samples/sample.cpp
- samples/sample.h
- samples/sample_benchmark.cpp

</details>



## Purpose and Scope

The Sample Applications subsystem provides an interactive demonstration framework for Box2D features. This framework consists of a windowed application that hosts 30+ physics demonstrations, each showcasing different aspects of the engine including rigid body dynamics, joints, collision detection, continuous collision, and performance scenarios.

This page provides an overview of the sample application architecture and how the framework integrates with Box2D. For details on creating custom samples, the performance profiling UI, and the fuzzy sample picker, see [Sample Framework](#9.1). For descriptions of individual demonstrations, see [Available Demonstrations](#9.2). For information about the physics engine itself, see [Core Architecture](#2).

**Sources:** [samples/main.cpp](), [samples/sample.h]()

---

## Architecture Overview

The sample application uses a three-tier architecture: the application shell manages windowing and UI via GLFW and ImGui, the sample framework provides physics integration infrastructure through the `Sample` base class, and individual sample implementations demonstrate specific features.

Title: Sample Application Architecture
```mermaid
graph TB
    subgraph ApplicationShell["Application Shell (main.cpp)"]
        MainLoop["Main Loop<br/>glfwPollEvents()<br/>ImGui Frame"]
        GLFWWindow["GLFW Window<br/>OpenGL 3.3 Context"]
        ImGuiUI["ImGui UI Layer<br/>Controls & Sample List"]
        InputHandler["Input Handler<br/>Keyboard/Mouse Callbacks"]
    end
    
    subgraph SampleFramework["Sample Framework"]
        SampleContext["SampleContext (sample.h)<br/>Global Settings<br/>Camera & UI State"]
        SampleBase["Sample (sample.h)<br/>Virtual Interface<br/>Step/DrawControls/Input"]
        DrawSystem["Draw System (draw.h)<br/>OpenGL Backend<br/>b2DebugDraw"]
    end
    
    subgraph ConcreteSamples["Concrete Sample Implementations"]
        JointSamples["Joint Samples<br/>Revolute/Prismatic/etc"]
        CollisionSamples["Collision Samples<br/>RayCast/ShapeCast"]
        BenchmarkSamples["Benchmark Samples<br/>Performance Tests"]
        OtherSamples["30+ Total Samples<br/>Various Features"]
    end
    
    subgraph Box2DEngine["Box2D Physics Engine"]
        WorldAPI["b2WorldId<br/>Physics Simulation"]
        DebugDrawAPI["b2DebugDraw<br/>Visualization Interface"]
    end
    
    MainLoop --> GLFWWindow
    MainLoop --> ImGuiUI
    MainLoop --> InputHandler
    MainLoop --> SampleBase
    
    InputHandler --> SampleContext
    SampleContext --> SampleBase
    
    SampleBase --> JointSamples
    SampleBase --> CollisionSamples
    SampleBase --> BenchmarkSamples
    SampleBase --> OtherSamples
    
    SampleBase --> WorldAPI
    DrawSystem --> DebugDrawAPI
    
    ImGuiUI --> SampleContext
```

**Sources:** [samples/main.cpp:55-543](), [samples/sample.h:15-146]()

---

## Application Entry Point

The `main()` function in [samples/main.cpp:545-771]() serves as the application entry point. It performs the following initialization sequence:

| Initialization Step | Code Location | Purpose |
|---------------------|---------------|---------|
| Memory hooks | [samples/main.cpp:635-636]() | Custom allocator for Box2D via `b2SetAllocator` |
| Context loading | [samples/main.cpp:642]() | Load persisted settings from `settings.ini` |
| Sample sorting | [samples/main.cpp:645]() | Alphabetize sample list by category and name |
| GLFW initialization | [samples/main.cpp:571-621]() | Create window and OpenGL context |
| ImGui setup | [samples/main.cpp:646]() | Initialize UI system |
| Initial sample | [samples/main.cpp:649-650]() | Create first sample instance via `g_sampleEntries` |

The main loop [samples/main.cpp:656-754]() runs at 60Hz and executes the following steps each frame:

Title: Main Loop Execution Flow
```mermaid
flowchart TD
    Start["Frame Start<br/>glfwGetTime()"] --> Input["Process Input<br/>Z/X for zoom<br/>glfwPollEvents()"]
    Input --> ImGuiSetup["ImGui Frame Setup<br/>ImGui_ImplOpenGL3_NewFrame()"]
    ImGuiSetup --> SampleCheck{"s_context.sample<br/>Exists?"}
    SampleCheck -->|No| CreateSample["Create Sample<br/>g_sampleEntries[i].createFcn()"]
    SampleCheck -->|Yes| ResetText
    CreateSample --> ResetText["Sample::ResetText()"]
    ResetText --> StepSample["Sample::Step()<br/>Physics Simulation"]
    StepSample --> DrawHUD["Sample::DrawHud()<br/>Stats Display"]
    DrawHUD --> UpdateUI["DrawUI()<br/>Controls & Sample List"]
    UpdateUI --> Render["ImGui::Render()<br/>ImGui_ImplOpenGL3_RenderDrawData()"]
    Render --> Swap["glfwSwapBuffers()<br/>Present Frame"]
    Swap --> SampleChange{"s_context.restart?"}
    SampleChange -->|Yes| DeleteOld["delete s_context.sample<br/>Create new sample"]
    SampleChange -->|No| End
    DeleteOld --> End["Frame End"]
```

**Sources:** [samples/main.cpp:656-754](), [samples/sample.cpp:60-73]()

---

## Sample Framework Components

### SampleContext Structure

The `SampleContext` structure [samples/sample.h:15-76]() holds global state shared across all samples, including window handles, simulation parameters, and UI visibility flags. It also manages persistence of settings like the currently selected sample, debug draw options, and replay keyframe policies through `SampleContext::Save()` [samples/sample.cpp:59-72]() and `SampleContext::Load()` [samples/sample.cpp:147-224]().

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `window` | `GLFWwindow*` | Window handle for input and context [samples/sample.h:20]() |
| `camera` | `Camera` | View transformation (pan/zoom) [samples/sample.h:21]() |
| `draw` | `Draw*` | OpenGL rendering backend [samples/sample.h:22]() |
| `hertz` | `float` | Simulation frequency (default 60Hz) [samples/sample.h:27]() |
| `subStepCount` | `int` | Substeps per frame (default 4) [samples/sample.h:29]() |
| `workerCount` | `int` | Physics solver threads [samples/sample.h:30]() |
| `debugDraw` | `b2DebugDraw` | Debug visualization function pointers [samples/sample.h:25]() |
| `sampleIndex` | `int` | Index of the currently selected sample, persisted [samples/sample.h:69]() |
| `replayKeyframeBudgetMB` | `int` | Maximum memory for replay keyframes, persisted [samples/sample.h:74]() |

**Sources:** [samples/sample.h:15-76](), [samples/sample.cpp:148-164](), [samples/sample.cpp:59-72](), [samples/sample.cpp:147-224]()

### Sample Base Class

The `Sample` class [samples/sample.h:78-180]() provides the interface that all demonstrations implement. It manages the `b2WorldId` and provides hooks for input and UI.

**Virtual Methods:**

- **`Step()`** - Called each frame to advance simulation and render [samples/sample.h:95]()
- **`DrawControls()`** - Optional ImGui controls specific to the sample [samples/sample.h:97]()
- **`Keyboard(int)`** - Handle sample-specific keyboard input [samples/sample.h:122]()
- **`MouseDown/MouseUp/MouseMove`** - Handle mouse interaction [samples/sample.h:129-131]()
- **`HasSolverControls()`** - Indicates if the sample uses solver controls [samples/sample.h:103]()
- **`HasProfile()`** - Indicates if the sample has a profile to display [samples/sample.h:109]()
- **`InfoPanelWidthEm()`** - Returns the width of the info panel in font units [samples/sample.h:115]()
- **`DrawMetricsTab()`** - Allows samples to add extra tabs to the metrics window [samples/sample.h:120]()
- **`FocusHome()`** - Resets the camera to the sample's default view [samples/sample.h:127]()

**Sources:** [samples/sample.h:78-180](), [samples/sample.cpp:705-757]()

### Sample Registration System

Samples register themselves using a global array `g_sampleEntries` [samples/sample.h:206]() and registration functions like `RegisterSample` [samples/sample.h:183](), `RegisterSampleWithCapacity` [samples/sample.h:184](), and `RegisterReplay` [samples/sample.h:185](). The `SelectSample` function [samples/sample.h:186]() is used to switch between demonstrations. The `CompareSamples` function [samples/main.cpp:106-117]() and `SortSamples` function [samples/main.cpp:120-136]() ensure samples are sorted alphabetically by category and name.

Title: Sample Registration and Selection
```mermaid
graph LR
    subgraph Registration["Registration (sample.h)"]
        Entry["SampleEntry struct<br/>category, name, createFcn"]
        GlobalArray["g_sampleEntries[MAX_SAMPLES]"]
        RegisterFcn["RegisterSample()<br/>RegisterSampleWithCapacity()<br/>RegisterReplay()"]
    end
    
    subgraph Selection["Selection (sample.cpp)"]
        SelectSample["SelectSample()<br/>Updates s_context.sampleIndex"]
        Load["SampleContext::Load()<br/>Restores persisted index"]
        SortSamples["SortSamples()<br/>Alphabetizes g_sampleEntries"]
    end
    
    Entry --> GlobalArray
    RegisterFcn --> GlobalArray
    GlobalArray --> SelectSample
    Load --> SelectSample
    SortSamples --> GlobalArray
```

**Sources:** [samples/sample.h:151-163](), [samples/sample.cpp:148-240](), [samples/sample.h:183-186](), [samples/sample.h:206](), [samples/main.cpp:106-117](), [samples/main.cpp:120-136]()

---

## Integration with Box2D

Samples create and manage their own physics worlds. The base class constructor typically calls `CreateWorld()` [samples/sample.h:86](), which initializes a `b2WorldId` with settings from the `SampleContext`.

**Stepping Pattern:**
The `Sample::Step()` method [samples/sample_benchmark.cpp:2090-2157]() advances the simulation:
1. **Advance simulation**: Calls `b2World_Step(m_worldId, timeStep, subStepCount)` [samples/sample_benchmark.cpp:2119]().
2. **Debug visualization**: Calls `b2World_Draw(m_worldId, &m_context->debugDraw)` [samples/sample_benchmark.cpp:2149](). The `b2DebugDraw` structure is populated with function pointers in `SampleContext::Load()` [samples/sample.cpp:150-162]() to bridge Box2D's drawing requests to the sample's OpenGL rendering backend.
3. **Event handling**: Retrieves and processes events like `b2World_GetSensorEvents` or `b2World_GetContactEvents`.

**Sources:** [samples/sample_benchmark.cpp:2090-2157](), [samples/sample.h:86](), [samples/sample.cpp:150-162]()

---

## User Interface and Controls

### ImGui Layout
The UI is organized into a sidebar containing:
- **Simulation Controls**: Hertz, sub-steps, and multi-threading worker count [samples/main.cpp:409-428]().
- **Debug Draw Options**: Toggles for shapes, joints, AABBs, and contact information [samples/main.cpp:430-466]().
- **Sample List**: A tree-based list for selecting demonstrations [samples/main.cpp:513-539]().
The UI style is customized in `ApplyUIStyle()` [samples/main.cpp:138-214]() to provide a consistent look and feel.

### Keyboard and Mouse Controls
- **`P`**: Pause simulation [samples/main.cpp:276]().
- **`R`**: Restart current sample [samples/main.cpp:267]().
- **`O`**: Single step simulation [samples/main.cpp:272]().
- **Mouse Drag**: Left-click to interact with bodies via `m_mouseJointId` [samples/sample.cpp:886-932]().
- **`M`**: Toggles metrics panel visibility (`showMetrics`) [samples/sample.h:43]()
- **`I`**: Toggles profile panel visibility (`showProfile`) [samples/sample.h:46]()
- **`?`**: Toggles controls help window visibility (`showControls`) [samples/sample.h:49]()
- **`Esc`**: Closes controls help window [samples/sample.h:49]()
- **`Ctrl+O`**: Sets `openSamplePicker` to true, consumed by `UpdateSampleUI` to open the fuzzy sample picker [samples/sample.h:55]()

**Sources:** [samples/main.cpp:194-308](), [samples/sample.cpp:886-932](), [samples/main.cpp:138-214](), [samples/sample.h:43](), [samples/sample.h:46](), [samples/sample.h:49](), [samples/sample.h:55]()

---

## Performance Monitoring

The framework includes a sophisticated profiling system using `b2Profile` [samples/sample.h:173](). It tracks:
- **Step Time**: Total time spent in `b2World_Step`.
- **Solver Time**: Time spent in the constraint solver.
- **Broad-phase/Narrow-phase**: Collision detection overhead.

These metrics are displayed in the "Diagnostics" panel, which can be toggled with the **`M`** key [samples/sample.h:43](). The `Sample::DrawProfile()` method [samples/sample.cpp:549-696]() is responsible for rendering the profile data, including flame strips. For details on the profiling UI and flame strips, see [Sample Framework](#9.1).

**Sources:** [samples/sample.h:173-177](), [samples/sample.cpp:549-696](), [samples/sample.h:43]()

---

# Page: Sample Framework

# Sample Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/CMakeLists.txt
- samples/draw.c
- samples/draw.h
- samples/main.cpp
- samples/sample.cpp
- samples/sample.h
- samples/sample_benchmark.cpp
- test/CMakeLists.txt

</details>



The sample framework provides the infrastructure for building interactive physics demonstrations in Box2D. It manages windowing, rendering, input handling, and provides a base class that all demonstrations inherit from. This document explains how the framework is structured and how to create new samples.

For information about the specific sample demonstrations available, see [Available Demonstrations](#9.2). For details about the core physics engine that samples demonstrate, see [Core Architecture](#2).

---

## Overview

The sample framework is organized around three key components:

1.  **SampleContext** - Global configuration and state shared across all samples [samples/sample.h:15-75]().
2.  **Sample** base class - Abstract interface that all demonstrations inherit from [samples/sample.h:77-178]().
3.  **Application infrastructure** - GLFW window management, ImGui UI, and the main loop [samples/main.cpp:545-771]().

The framework handles all platform-specific concerns (windowing, OpenGL, input) so that individual samples can focus purely on demonstrating physics features.

Sources: [samples/sample.h:15-178](), [samples/main.cpp:1-771]()

---

## Core Components

### SampleContext Structure

The `SampleContext` structure serves as the central repository for configuration and shared state. It persists across sample switches and maintains user preferences.

```mermaid
graph TB
    subgraph Context["SampleContext Structure"]
        Window["window: GLFWwindow*<br/>Window handle"]
        Camera["camera: Camera<br/>View transform"]
        Draw["draw: Draw*<br/>Rendering interface"]
        
        subgraph Config["Configuration"]
            Hertz["hertz: float = 60.0f<br/>Simulation frequency"]
            SubStep["subStepCount: int = 4<br/>Sub-steps per frame"]
            Workers["workerCount: int<br/>Thread count"]
            RecycleDistance["recycleDistance: float<br/>Contact recycle distance"]
            RestitutionIterations["restitutionIterations: int<br/>Restitution iterations"]
        end
        
        subgraph Flags["Control Flags"]
            Pause["pause: bool<br/>Simulation paused"]
            SingleStep["singleStep: bool<br/>Step once"]
            ShowUI["showUI: bool<br/>UI visible"]
            Restart["restart: bool<br/>Sample restarting"]
            WarmStarting["enableWarmStarting: bool"]
            Continuous["enableContinuous: bool"]
            RestitutionPropagation["enableRestitutionPropagation: bool"]
            Sleep["enableSleep: bool"]
            SSE2Fallback["enableSSE2Fallback: bool"]
        end
        
        subgraph Debug["Debug Draw Settings"]
            DebugDraw["debugDraw: b2DebugDraw<br/>Visualization options"]
            Metrics["showMetrics: bool<br/>Diagnostics visibility"]
            Profile["showProfile: bool<br/>Profile panel visibility"]
            Controls["showControls: bool<br/>Controls help visibility"]
        end
        
        subgraph Replay["Replay System"]
            RecFile["recordingFile: char[256]"]
            RepFile["replayFile: char[256]"]
            SavedRecFile["savedRecordingFile: char[256]"]
            Budget["replayKeyframeBudgetMB: int"]
            MinInterval["replayKeyframeMinInterval: int"]
        end

        Index["sampleIndex: int<br/>Current sample"]
        NewUser["newUser: bool<br/>First time user flag"]
        HomeCenter["homeCenter: b2Pos<br/>Default camera center"]
        HomeZoom["homeZoom: float<br/>Default camera zoom"]
        OpenSamplePicker["openSamplePicker: bool<br/>Trigger fuzzy picker"]
    end
```

**Key Members:**

| Member | Type | Purpose |
| :--- | :--- | :--- |
| `window` | `GLFWwindow*` | Main application window [samples/sample.h:20]() |
| `camera` | `Camera` | World-to-screen view transform [samples/sample.h:21]() |
| `draw` | `Draw*` | OpenGL rendering backend [samples/sample.h:22]() |
| `hertz` | `float` | Physics step frequency (default 60 Hz) [samples/sample.h:27]() |
| `recycleDistance` | `float` | Contact recycle distance [samples/sample.h:28]() |
| `subStepCount` | `int` | Sub-steps per frame (default 4) [samples/sample.h:29]() |
| `restitutionIterations` | `int` | Restitution iterations [samples/sample.h:30]() |
| `workerCount` | `int` | Number of worker threads for parallel solver [samples/sample.h:31]() |
| `debugDraw` | `b2DebugDraw` | Visualization flags (shapes, joints, contacts, etc.) [samples/sample.h:25]() |
| `pause` | `bool` | Pauses simulation when true [samples/sample.h:33]() |
| `showMetrics` | `bool` | Toggles the diagnostics/profiling UI [samples/sample.h:43]() |
| `showProfile` | `bool` | Toggles the profile panel UI [samples/sample.h:46]() |
| `showControls` | `bool` | Toggles the controls help window [samples/sample.h:49]() |
| `sampleIndex` | `int` | Index of currently selected sample [samples/sample.h:70]() |
| `newUser` | `bool` | Flag for first-time user [samples/sample.h:71]() |
| `replayKeyframeBudgetMB` | `int` | Budget for replay keyframes in MB [samples/sample.h:74]() |
| `replayKeyframeMinInterval` | `int` | Minimum interval between replay keyframes [samples/sample.h:75]() |

The context provides persistence through `Save()` [samples/sample.cpp:59-72]() and `Load()` [samples/sample.cpp:147-224]() methods that store settings in `settings.ini`.

Sources: [samples/sample.h:15-75](), [samples/sample.cpp:59-224]()

---

### Sample Base Class

All demonstrations inherit from the `Sample` base class, which provides common functionality for physics simulation, input handling, and rendering.

```mermaid
graph TD
    subgraph SampleClass["Sample Base Class"]
        Constructor["explicit Sample(SampleContext*, bool)"]
        Destructor["virtual ~Sample()"]
        CreateWorld["CreateWorld()"]
        
        subgraph Virtual["Virtual Methods (Override)"]
            Step["virtual Step()<br/>Called each frame"]
            DrawControls["virtual DrawControls()<br/>Custom ImGui controls"]
            HasSolverControls["virtual HasSolverControls() const<br/>Allow hiding solver controls"]
            HasProfile["virtual HasProfile() const<br/>Allow hiding profile panel"]
            InfoPanelWidthEm["virtual float InfoPanelWidthEm() const<br/>Width of info panel"]
            DrawMetricsTab["virtual DrawMetricsTab()<br/>Extra diagnostics tabs"]
            Keyboard["virtual Keyboard(int, int, int)"]
            MouseDown["virtual MouseDown(b2Pos, int, int)"]
            MouseUp["virtual MouseUp(b2Pos, int)"]
            MouseMove["virtual MouseMove(b2Pos)"]
            FocusHome["virtual FocusHome()<br/>Reset camera to home"]
        end
        
        subgraph Recording["Recording Methods"]
            StartRec["StartRecording()"]
            FinishRec["FinishRecording()"]
        end
        
        subgraph Members["Protected Members"]
            Context["m_context: SampleContext*"]
            CameraPtr["m_camera: Camera*"]
            DrawPtr["m_draw: Draw*"]
            World["m_worldId: b2WorldId"]
            RecordingPtr["m_recording: b2Recording*"]
            RecordStartStep["m_recordStartStep: int"]
            MouseBodyId["m_mouseBodyId: b2BodyId"]
            MouseJoint["m_mouseJointId: b2JointId"]
            MousePoint["m_mousePoint: b2Pos"]
            MouseForceScale["m_mouseForceScale: float"]
            StepCount["m_stepCount: int"]
            ScreenTextX["m_screenTextX: float"]
            ScreenTextY["m_screenTextY: float"]
            Profiles["m_profiles: b2Profile[512]"]
            CurrentProfileIndex["m_currentProfileIndex: int"]
            ProfileReadIndex["m_profileReadIndex: uint64_t"]
            ProfileWriteIndex["m_profileWriteIndex: uint64_t"]
            DidStep["m_didStep: bool"]
            StepWhilePaused["m_stepWhilePaused: bool"]
            IsDebug["m_isDebug: bool"]
        end
    end
```

**Key Protected Members:**

| Member | Type | Description |
| :--- | :--- | :--- |
| `m_context` | `SampleContext*` | Pointer to the shared sample context [samples/sample.h:156]() |
| `m_camera` | `Camera*` | Pointer to the camera in the context [samples/sample.h:157]() |
| `m_draw` | `Draw*` | Pointer to the draw interface in the context [samples/sample.h:158]() |
| `m_worldId` | `b2WorldId` | Handle to the physics world [samples/sample.h:161]() |
| `m_recording` | `b2Recording*` | Active recording buffer (NULL if not recording) [samples/sample.h:162]() |
| `m_recordStartStep` | `int` | Step the active recording began at [samples/sample.h:163]() |
| `m_mouseBodyId` | `b2BodyId` | Body currently being dragged by the mouse [samples/sample.h:160]() |
| `m_mouseJointId` | `b2JointId` | Joint used for mouse dragging interaction [samples/sample.h:164]() |
| `m_mousePoint` | `b2Pos` | World point of the mouse [samples/sample.h:165]() |
| `m_mouseForceScale` | `float` | Scale factor for mouse force [samples/sample.h:166]() |
| `m_stepCount` | `int` | Number of simulation steps taken [samples/sample.h:167]() |
| `m_screenTextX` | `float` | Current X position for HUD text [samples/sample.h:168]() |
| `m_screenTextY` | `float` | Current Y position for HUD text [samples/sample.h:169]() |
| `m_profiles` | `b2Profile[512]` | Circular buffer of performance measurements [samples/sample.h:171]() |
| `m_currentProfileIndex` | `int` | Current index in the profile buffer [samples/sample.h:172]() |
| `m_profileReadIndex` | `uint64_t` | Read index for the profile buffer [samples/sample.h:173]() |
| `m_profileWriteIndex` | `uint64_t` | Write index for the profile buffer [samples/sample.h:174]() |
| `m_didStep` | `bool` | True if a step occurred in the current frame [samples/sample.h:176]() |
| `m_stepWhilePaused` | `bool` | True if a single step was requested while paused [samples/sample.h:177]() |
| `m_isDebug` | `bool` | True if compiled in debug mode [samples/sample.h:151-154]() |

Sources: [samples/sample.h:77-178]()

---

### Sample Registration System

Samples register themselves using a macro-based system that populates a global array of sample entries.

**Registration Structure:**
```cpp
struct SampleEntry
{
	const char* category;      // e.g., "Joints", "Collision"
	const char* name;          // e.g., "Revolute Joint"
	SampleCreateFcn* createFcn; // Factory: Sample* (*)(SampleContext*)
	SampleCapacityFcn* capacityFcn; // Optional: custom memory capacities
};
```
[samples/sample.h:190-195]()

**Usage Pattern:**
Samples call `RegisterSample` [samples/sample.h:183]() which populates the `g_sampleEntries` array [samples/sample.h:204](). The application sorts these entries by category and name using `SortSamples()` [samples/main.cpp:120-136]() to present a clean UI list.

Sources: [samples/sample.h:180-206](), [samples/main.cpp:106-136]()

---

## Debug Draw Bridge

The framework bridges the Box2D C API debug draw system to the sample's OpenGL/ImGui rendering. The `SampleContext` initializes a `b2DebugDraw` structure [samples/sample.h:25]() with function pointers that call into `draw.h` utilities.

**Data Flow for Rendering:**
1.  `Sample::Step()` calls `b2World_Draw(m_worldId, &m_context->debugDraw)` [samples/sample.h:95]().
2.  Box2D calls back into `DrawPolygonFcn`, `DrawCircleFcn`, etc. [samples/sample.cpp:85-145]().
3.  These functions cast the `void* context` back to `SampleContext*` and call `DrawPolygon`, `DrawCircle`, etc. [samples/sample.cpp:87-88]().
4.  The `Draw` backend [samples/draw.c]() batches these commands for the GPU.

Sources: [samples/sample.cpp:85-145](), [samples/sample.cpp:151-163](), [samples/draw.h:32-58]()

---

## Performance Profiling UI

The framework includes a comprehensive diagnostics system to monitor simulation health and performance. This is toggled via `showMetrics` (Hotkey: 'D') [samples/sample.h:43]().

### Profile Table and Flame Strip
The `DrawMetrics()` function [samples/sample.h:136]() visualizes the `b2Profile` data returned by the engine.
-   **Flame Strip**: A horizontal visualization of time spent in different simulation stages (Step, Collision, Solver, etc.).
-   **Profile Table**: A tabular breakdown of timing for sub-steps, island splitting, and constraint solving.

### Performance Counters
The framework displays real-time counters for:
-   **Body Counts**: Static, Kinematic, Dynamic, and Awake counts.
-   **Collision Stats**: Shape counts, Contact counts, and Proxy counts.
-   **Joints**: Total joint count and specific type breakdowns.

Sources: [samples/sample.h:136](), [samples/sample.h:171-174]()

---

## Fuzzy Sample Picker

To quickly navigate the 100+ samples, the framework includes a "Fuzzy Picker" [samples/sample.h:51]().
-   **Activation**: Triggered by `Ctrl+O` or the UI menu.
-   **Functionality**: Allows users to type partial names (e.g., "rev" for "Revolute") to filter the list of available samples.
-   **Implementation**: Consumed by `UpdateSampleUI` in `main.cpp` to open an ImGui popup with keyboard-friendly navigation.

Sources: [samples/sample.h:51](), [samples/sample.h:190-195]()

---

## Application Lifecycle

```mermaid
flowchart TD
    Start["main() Entry"] --> Init["Initialize GLFW/GLAD<br/>Create Window"]
    Init --> Allocators["b2SetAllocator(), b2SetAssertFcn()<br/>Custom memory and assert handlers"]
    Allocators --> Load["SampleContext::Load()<br/>Read settings.ini"]
    Load --> UI["CreateUI()<br/>Setup ImGui & Styles"]
    UI --> Loop["Main Loop"]
    
    Loop --> Input["Poll Events<br/>Process Keyboard/Mouse"]
    Input --> Step["Sample::Step()<br/>b2World_Step() + b2World_Draw()"]
    Step --> HUD["DrawHud()<br/>Draw Screen Text"]
    HUD --> Diagnostics["DrawMetrics()<br/>Flame Strip & Profile Table"]
    Diagnostics --> Render["FlushDraw()<br/>OpenGL Render"]
    Render --> Swap["Swap Buffers"]
    Swap --> Loop
    
    Loop --> Exit["Cleanup<br/>SampleContext::Save()"]
```

Sources: [samples/main.cpp:545-771](), [samples/sample.cpp:59-72](), [samples/sample.h:95](), [samples/main.cpp:67-99]()

---

## Input Handling and Interaction

The framework routes input through GLFW callbacks to the active `Sample` instance.

-   **Mouse Interaction**: The base class handles body dragging via a mouse joint [samples/sample.h:164]().
    -   `MouseDown`: Uses `b2World_OverlapPoint` to find a shape, then creates a `b2MouseJoint` [samples/sample.h:128]().
    -   `MouseMove`: Updates the target of `m_mouseJointId` [samples/sample.h:130]().
    -   `MouseUp`: Destroys the mouse joint [samples/sample.h:129]().
-   **Camera Control**: Handled in `main.cpp` via `s_context.camera` [samples/sample.h:21]().
    -   **Right Mouse**: Pans the camera by modifying `camera.center`.
    -   **Scroll Wheel**: Adjusts `camera.zoom`.
-   **Keyboard**: Routed to `Sample::Keyboard(int, int, int)` for sample-specific logic [samples/sample.h:122]().

Sources: [samples/main.cpp:194-391](), [samples/sample.h:122-130](), [samples/draw.c:73-108]()

---

# Page: Available Demonstrations

# Available Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/sample_bodies.cpp
- samples/sample_character.cpp
- samples/sample_collision.cpp
- samples/sample_continuous.cpp
- samples/sample_geometry.cpp
- samples/sample_issues.cpp
- samples/sample_joints.cpp
- samples/sample_replay.cpp
- samples/sample_robustness.cpp
- samples/sample_shapes.cpp
- samples/sample_stacking.cpp
- samples/sample_world.cpp
- shared/human.c
- shared/human.h

</details>



This page catalogs the demonstrations included in Box2D's sample application framework. Each demonstration showcases specific physics features such as joint types, collision detection, continuous collision, body dynamics, and performance characteristics. For information about the sample framework architecture and how to create new demonstrations, see [Sample Framework](#9.1).

## Sample Registration System

Box2D samples use a registration system that automatically populates the sample selection menu. Each demonstration is registered at startup and organized by category for easy navigation.

### Core Registration Components

```mermaid
graph TB
    subgraph Registration["Sample Registration System"]
        RegFunc["RegisterSample()<br/>samples/sample.h:116"]
        EntryArray["g_sampleEntries[]<br/>Array of SampleEntry<br/>samples/sample.h:126"]
        CountVar["g_sampleCount<br/>samples/sample.h:127"]
    end
    
    subgraph EntryStruct["SampleEntry Structure<br/>samples/sample.h:118-123"]
        Category["const char* category"]
        Name["const char* name"]
        CreateFcn["SampleCreateFcn* createFcn"]
    end
    
    subgraph Runtime["Runtime Management"]
        Sort["SortSamples()<br/>samples/main.cpp:120-123"]
        Selection["s_selection<br/>Current sample index<br/>samples/main.cpp:56"]
        CurrentSample["s_sample<br/>Active Sample instance<br/>samples/main.cpp:57"]
    end
    
    RegFunc -->|Populates| EntryArray
    RegFunc -->|Increments| CountVar
    EntryArray -->|Contains| EntryStruct
    
    EntryArray -->|Sorted by| Sort
    Sort -->|"category, then name"| EntryArray
    
    Selection -->|Indexes into| EntryArray
    EntryArray -->|"createFcn() returns"| CurrentSample
    
    style Registration fill:#f9f9f9
    style EntryStruct fill:#f9f9f9
    style Runtime fill:#f9f9f9
```

**Sources:** [samples/sample.h:116-127](), [samples/main.cpp:56-57](), [samples/main.cpp:120-123]()

The registration system uses a static array (`g_sampleEntries`) with a maximum capacity of 256 samples. Each sample is defined by a `SampleEntry` structure containing:

| Field | Type | Purpose |
|-------|------|---------|
| `category` | `const char*` | Organizational category (e.g., "Joints", "Collision") |
| `name` | `const char*` | Display name of the sample |
| `createFcn` | `SampleCreateFcn*` | Factory function that instantiates the sample |

### Sample Organization and Selection

The main application sorts samples alphabetically by category, then by name within each category. This creates a hierarchical tree structure in the UI:

```mermaid
graph TB
    subgraph UI["UI Selection System<br/>samples/main.cpp:490-535"]
        TreeView["ImGui Tree View"]
        CategoryNode["Category Nodes<br/>ImGuiTreeNodeFlags"]
        LeafNode["Sample Leaf Nodes"]
    end
    
    subgraph Navigation["Navigation Methods"]
        Mouse["Mouse Click<br/>ImGui::IsItemClicked()"]
        KeyLeft["Left Bracket '[' Key<br/>samples/main.cpp:279-286"]
        KeyRight["Right Bracket ']' Key<br/>samples/main.cpp:288-295"]
    end
    
    subgraph State["Selection State"]
        SelVar["s_selection<br/>Pending selection"]
        ContextIdx["s_context.sampleIndex<br/>Active sample"]
        Restart["Sample Recreation<br/>samples/main.cpp:730-740"]
    end
    
    TreeView -->|Displays| CategoryNode
    CategoryNode -->|Contains| LeafNode
    
    Mouse -->|Updates| SelVar
    KeyLeft -->|Decrements| SelVar
    KeyRight -->|Increments| SelVar
    
    SelVar -->|"When different"| Restart
    Restart -->|"delete old"| ContextIdx
    Restart -->|"create new via createFcn"| ContextIdx
    
    style UI fill:#f9f9f9
    style Navigation fill:#f9f9f9
    style State fill:#f9f9f9
```

**Sources:** [samples/main.cpp:279-295](), [samples/main.cpp:490-535](), [samples/main.cpp:730-740]()

## Sample Categories and Detailed Demos

The demonstrations are organized into thematic categories, each focusing on specific API features or physics scenarios.

### Joint Demonstrations
Showcase the various joint types and their parameters such as motors, limits, and springs.

*   **Distance Joint**: Point-to-point connection. Features include length adjustment (`b2DistanceJoint_SetRestLength`), spring hertz/damping, and length limits [samples/sample_joints.cpp:19-238]().
*   **Motor Joint**: Uses `b2MotorJointDef` to animate a dynamic body relative to another. It demonstrates linear and angular offsets with finite motor forces [samples/sample_joints.cpp:245-251]().
*   **Revolute Joint**: Rotational hinge. Demos include motors (`enableMotor`), limits (`enableLimit`), and spring-back behavior [samples/sample_bodies.cpp:81-89]().
*   **Prismatic Joint**: Linear slider. Often used in the `BodyType` demo to show platform movement [samples/sample_bodies.cpp:100-113]().
*   **Weld Joint**: Connects two bodies rigidly, allowing for spring-like behavior with `constraintHertz` and `dampingRatio` [samples/sample_issues.cpp:139-143]().

**Sources:** [samples/sample_joints.cpp:19-238](), [samples/sample_joints.cpp:245-251](), [samples/sample_bodies.cpp:81-89](), [samples/sample_bodies.cpp:100-113](), [samples/sample_issues.cpp:139-143]()

### Collision and Geometry Demos
These focus on the collision detection API, narrow-phase algorithms, and spatial queries.

*   **Shape Distance**: Visualizes GJK-based distance queries using `b2ShapeDistance`. It allows users to drag different shapes (points, segments, triangles, boxes) and see the closest points and simplex evolution [samples/sample_collision.cpp:16-274]().
*   **Chain Shape**: Demonstrates `b2ChainDef` and `b2CreateChain` for complex static geometry, including looping chains and material property overrides [samples/sample_shapes.cpp:113-123]().
*   **Convex Hull**: Illustrates the `b2ComputeHull` function for generating convex hulls from a set of points. It includes options for auto-generation and bulk testing for robustness [samples/sample_geometry.cpp:12-212]().
*   **Character Mover**: A complex demo showcasing the character controller API. It uses `b2World_CastMover`, `b2World_CollideMover`, and `b2SolvePlanes` to implement robust movement over steps, slopes, and moving platforms (elevators) [samples/sample_character.cpp:56-198]().

**Sources:** [samples/sample_collision.cpp:16-274](), [samples/sample_shapes.cpp:113-123](), [samples/sample_geometry.cpp:12-212](), [samples/sample_character.cpp:56-198]()

### Continuous Collision Detection (CCD)
Demonstrates the engine's ability to prevent "tunneling" (objects passing through each other at high speeds).

*   **Bounce House**: Launches "bullet" bodies (`bodyDef.isBullet = true`) at high velocities inside a container to demonstrate TOI (Time of Impact) solving [samples/sample_continuous.cpp:18-190]().
*   **Bounce Humans**: Uses ragdolls (`CreateHuman`) in a high-restitution environment to test CCD with complex multi-body systems [samples/sample_continuous.cpp:192-253]().

**Sources:** [samples/sample_continuous.cpp:18-190](), [samples/sample_continuous.cpp:192-253]()

### Robustness and Stacking Demos
Tests the stability of the solver under difficult mass ratios or deep overlaps.

*   **High Mass Ratio**: Places very heavy boxes on top of light boxes or triangles to test solver stability [samples/sample_robustness.cpp:13-191]().
*   **Overlap Recovery**: Intentionally creates overlapping bodies and uses `b2World_SetContactTuning` to demonstrate how the engine resolves overlaps over time [samples/sample_robustness.cpp:193-240]().
*   **Vertical Stack**: Tests the stacking of many boxes or circles, often used to verify the performance and stability of the "soft step" solver [samples/sample_stacking.cpp:143-270]().
*   **Tilted Stack**: Demonstrates stacking behavior on an inclined plane, showing how friction and stability affect the stack [samples/sample_stacking.cpp:68-122]().
*   **Single Box**: A basic demo to observe the behavior of a single dynamic box on a static ground, useful for initial setup and debugging [samples/sample_stacking.cpp:15-63]().

**Sources:** [samples/sample_robustness.cpp:13-191](), [samples/sample_robustness.cpp:193-240](), [samples/sample_stacking.cpp:143-270](), [samples/sample_stacking.cpp:68-122](), [samples/sample_stacking.cpp:15-63]()

### Performance Benchmarks
Designed to stress-test the engine, particularly multithreading and the broad-phase.

*   **Benchmark Barrel**: Creates thousands of bodies (circles, capsules, or compound shapes) in a large container to measure simulation time across different worker thread counts.

**Sources:** No specific lines provided for "Benchmark Barrel" in the given files.

### Determinism and Replay
Focuses on the engine's ability to produce identical results across different platforms and the recording system.

*   **Falling Hinges**: A chaotic scene designed to produce a transform hash. If the simulation is deterministic, the hash will match across platforms.
*   **SnapShot**: Demonstrates `b2World_Snapshot` and `b2World_Restore` by capturing world state at step 50 and restoring it at step 150.
*   **Replay Viewer**: Plays back recorded simulation data (`.b2rec` files) to verify determinism and debug issues. It allows stepping through frames, inspecting body/shape/joint properties, and visualizing queries [samples/sample_replay.cpp:121-249]().

**Sources:** [samples/sample_replay.cpp:121-249]()

### World Management and Events
Demonstrations related to world creation, large coordinates, and event handling.

*   **Tile World**: Creates a very large world with many static shapes and dynamic objects (boxes, humans, donuts, cars) to test large world coordinates and performance. It also demonstrates `b2World_Explode` and camera following [samples/sample_world.cpp:17-241]().
*   **Far Pyramid**: A pyramid built far from the origin to exercise double precision world positions, demonstrating that the contact solver runs in delta space, maintaining stability regardless of distance from origin [samples/sample_world.cpp:248-249]().
*   **Sensor Funnel**: Showcases `b2World_GetSensorEvents` by having objects fall through a funnel with a sensor at the bottom, triggering their destruction.

**Sources:** [samples/sample_world.cpp:17-241](), [samples/sample_world.cpp:248-249]()

### Body Dynamics
Demonstrations focusing on body types and their properties.

*   **Body Type**: Illustrates the behavior of static, kinematic, and dynamic bodies, and how their types can be changed at runtime using `b2Body_SetType` [samples/sample_bodies.cpp:11-214]().

**Sources:** [samples/sample_bodies.cpp:11-214]()

### Issues
These samples highlight specific scenarios that can be challenging for physics engines, often related to stability or unexpected behavior.

*   **Unstable Prismatic Joints**: Stresses the solver with a light mass between two bodies connected by prismatic joints with stiff springs. It demonstrates how small radii can lead to instability [samples/sample_issues.cpp:8-98]().
*   **Unstable Windmill**: Presents a configuration with stability problems due to multiple bodies connected by weld joints, showing how constraint stiffness can affect stability [samples/sample_issues.cpp:103-184]().

**Sources:** [samples/sample_issues.cpp:8-98](), [samples/sample_issues.cpp:103-184]()

## Sample Lifecycle

```mermaid
sequenceDiagram
    participant Main as "main()<br/>samples/main.cpp:545"
    participant Context as "SampleContext<br/>samples/sample.h:19-48"
    participant Factory as "createFcn<br/>SampleEntry"
    participant Sample as "Sample Instance<br/>samples/sample.h:50-112"
    participant World as "b2WorldId<br/>Box2D Engine"
    
    Main->>Context: Initialize settings
    Main->>Context: Load persisted state
    
    loop Main Loop
        Main->>Main: Check selection change
        
        alt Sample needs creation/recreation
            Main->>Sample: delete s_sample
            Main->>Factory: g_sampleEntries[index].createFcn(&context)
            Factory->>Sample: new DerivedSample(context)
            Sample->>Sample: CreateWorld()
            Sample->>World: b2CreateWorld()
            Sample->>World: Create bodies, shapes, joints
            Factory-->>Main: Return Sample*
            Main->>Context: s_sample = returned pointer
        end
        
        Main->>Sample: ResetText()
        Main->>Sample: Step()
        Sample->>World: b2World_Step()
        Sample->>Main: DrawColoredTextLine()
        
        Main->>Sample: UpdateGui()
        Sample->>Main: ImGui controls
    end
    
    Main->>Sample: delete s_sample
    Main->>Context: Save persistent state
```

**Sources:** [samples/main.cpp:545-771](), [samples/sample.h:50-112]()

### Sample Interaction

| Action | Effect | Code Entity |
|--------|--------|-------------|
| **Left Click** | Interact with bodies (Mouse Joint) | `Sample::MouseDown` [samples/sample.h:66]() |
| **Right Click** | Pan Camera | `SampleContext::camera` [samples/sample.h:25]() |
| **Scroll** | Zoom Camera | `SampleContext::camera` [samples/sample.h:25]() |
| **Key 'R'** | Restart Sample | `samples/main.cpp:267-269`() |
| **Key 'P'** | Pause/Resume | `samples/main.cpp:276`() |

**Sources:** [samples/main.cpp:194-391](), [samples/sample.h:25](), [samples/sample.h:63-68]()

## Technical Implementation Details

The samples often use shared utilities to construct complex scenarios:
*   **Human Ragdolls**: Constructed via `CreateHuman`, these use a collection of bodies and joints to simulate a humanoid [shared/human.c:13-208](), [shared/human.h:33-40]().
*   **Donuts**: Compound shapes with internal joints created via `Donut::Create`.
*   **Cars**: Complex vehicle simulations using multiple bodies and joints, created via `Car::Spawn`.
*   **Dynamic Mover**: A character controller implementation that uses `b2World_MoveBody` for movement.
*   **Geometric Mover**: A character controller implementation that uses `b2World_CastMover` and `b2World_CollideMover` for movement [samples/sample_character.cpp:49-53]().
*   **Sensors**: The `SensorFunnel` demo uses `b2World_GetSensorEvents` to detect when objects pass through a specific region and triggers their destruction.

**Sources:** [shared/human.c:13-208](), [shared/human.h:33-40](), [samples/sample_character.cpp:49-53]()

---

# Page: Building and Integration

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c

</details>



This guide covers how to build Box2D from source and integrate it into your projects. Box2D uses CMake as its build system and supports Windows, macOS, Linux, and WebAssembly (Emscripten). The core library is written in portable C17 with no external dependencies, while the samples and tests utilize C++20.

For detailed information on specific topics:
- [Build System](#10.1) — CMake configuration options (SIMD, precision, validation) and compiler settings.
- [Integration Methods](#10.2) — Using `FetchContent`, package managers, and migrating from v2.4.
- [CI/CD Pipeline](#10.3) — Continuous integration setup, sanitizers, and multi-compiler matrix.
- [Testing](#10.4) — Unit test suite and internal validation.

## Building Box2D

Box2D uses CMake 3.22+ as its build system. The project is structured to hide internal implementation details while exposing a clean public API.

### Prerequisites

**Required:**
- [CMake](https://cmake.org/) 3.22 or higher [CMakeLists.txt:1-1]()
- C17-compliant compiler for the core library [src/CMakeLists.txt:111-112]()
- C++20-compliant compiler for samples and tests [README.md:163-163]()

**Build Environment Matrix:**
The CI pipeline ensures compatibility across the following environments:
- **Ubuntu**: GCC and Clang (including MSan/ASan/UBSan builds) [.github/workflows/build.yml:23-34]()
- **macOS**: Apple Clang [.github/workflows/build.yml:36-39]()
- **Windows**: MSVC and Clang-cl (including AVX2 and ARM64) [.github/workflows/build.yml:40-55]()
- **MinGW**: GCC via MSYS2 [.github/workflows/build.yml:104-131]()

Sources: [README.md:160-163](), [.github/workflows/build.yml:20-75]()

### Core Build Options

You can configure the build using standard CMake `-D` flags.

| Option | Description | Default |
| :--- | :--- | :--- |
| `BOX2D_DOUBLE_PRECISION` | Enable double precision for large worlds [CMakeLists.txt:66-66]() | `OFF` |
| `BOX2D_DISABLE_SIMD` | Disable SIMD math (slower) [CMakeLists.txt:64-64]() | `OFF` |
| `BOX2D_VALIDATE` | Enable heavy internal validation [CMakeLists.txt:86-86]() | `ON` |
| `BOX2D_PROFILE` | Enable profiling with Tracy [CMakeLists.txt:85-85]() | `OFF` |
| `BOX2D_SANITIZE` | Enable Address/Undefined sanitizers [CMakeLists.txt:23-23]() | `OFF` |
| `BOX2D_COMPILE_WARNING_AS_ERROR` | Treat compiler warnings as errors [CMakeLists.txt:65-65]() | `OFF` |

Sources: [CMakeLists.txt:23-87](), [src/CMakeLists.txt:119-152]()

### Quick Start Commands

Box2D provides CMake presets for common platforms.

**Build Library and Samples (Linux):**
```bash
cmake --preset linux-release
cmake --build --preset linux-release
```

**Build for Large Worlds (Double Precision):**
```bash
cmake -B build -DBOX2D_DOUBLE_PRECISION=ON
cmake --build build
```

Sources: [README.md:59-59](), [README.md:60-60](), [src/CMakeLists.txt:149-152]()

For more detailed build instructions, including platform-specific steps and the Zig build system, see [Build System](#10.1).

## Integration Overview

Box2D is designed to be consumed primarily via CMake. The project defines a `box2d::box2d` alias target for easy linking.

### System Mapping: Code to Integration

The following diagram bridges the physical file structure to the logical integration points used by external developers.

```mermaid
graph TD
    subgraph "Box2D Repository Structure"
        API_H["include/box2d/*.h<br/>(Public API)"]
        SRC_C["src/*.c<br/>(Implementation)"]
        SHR_H["shared/*.h<br/>(Common Utilities)"]
    end

    subgraph "CMake Build Targets"
        B2_LIB["Target: box2d<br/>(Static/Shared Lib)"]
        B2_ALIAS["Alias: box2d::box2d"]
        SHR_LIB["Target: shared"]
    end

    subgraph "Consumer Integration"
        FC["FetchContent_Declare"]
        FP["find_package(box2d)"]
        LINK["target_link_libraries(...)"]
        ZIG["zig fetch --save git+https://github.com/erincatto/box2d"]
        SWIFT["Package.swift: .package(url: ..., from: ...)"]
    end

    API_H --> B2_LIB
    SRC_C --> B2_LIB
    B2_LIB --> B2_ALIAS
    
    B2_ALIAS --> LINK
    FC --> B2_ALIAS
    FP --> B2_ALIAS
    ZIG --> B2_ALIAS
    SWIFT --> B2_ALIAS
    
    style B2_ALIAS stroke-width:4px
```

Sources: [src/CMakeLists.txt:96-96](), [src/CMakeLists.txt:206-206](), [README.md:96-105](), [README.md:120-124]()

### Library Artifacts

When building Box2D, the following outputs are generated in `build/bin/`:

| Artifact | Description | Source Files |
| :--- | :--- | :--- |
| `libbox2d.a` / `box2d.lib` | The core physics engine library. | [src/CMakeLists.txt:4-76]() |
| `box2d.dll` | Shared library (if `BUILD_SHARED_LIBS=ON`). | [src/CMakeLists.txt:161-164]() |
| `box2dConfig.cmake` | CMake package configuration for installation. | [src/CMakeLists.txt:222-225]() |
| `box2dConfigVersion.cmake` | CMake package version file. | [src/CMakeLists.txt:240-244]() |
| `box2d.pc` | pkg-config file for Unix-like systems. | [src/CMakeLists.txt:247-297]() |

Sources: [CMakeLists.txt:130-131](), [src/CMakeLists.txt:96-96](), [src/CMakeLists.txt:161-164](), [src/CMakeLists.txt:213-297]()

For detailed integration instructions, including CMake `FetchContent`, `pkg-config`, Swift Package Manager, and manual installation, see [Integration Methods](#10.2).

## Samples and Dependencies

While the core library is dependency-free, the samples application (`BOX2D_SAMPLES=ON`) integrates several external libraries via `FetchContent`:

*   **GLFW**: Windowing and input [samples/CMakeLists.txt:20-27]()
*   **ImGui**: Debug UI and performance overlays [samples/CMakeLists.txt:30-37]()
*   **ImPlot**: Real-time performance plotting [samples/CMakeLists.txt:67-74]()
*   **Native File Dialog (NFD)**: Replay file selection [samples/CMakeLists.txt:89-96]()

The samples also include a custom shader embedding pipeline that converts `.vs` and `.fs` files into C headers (`shaders_embedded.h`) to eliminate runtime file dependencies.

Sources: [samples/CMakeLists.txt:98-123]()

## Testing and Validation

Box2D includes an extensive unit test suite located in the `test/` directory. These tests are unique because they link against the library and have private access to internal headers in `src/` to verify low-level data structures like the `b2DynamicTree` or `b2Bitset`.

```mermaid
graph LR
    subgraph "Unit Test Suite"
        T_MATH["test_math.c"]
        T_TREE["test_dynamic_tree.c"]
        T_DET["test_determinism.c"]
        T_WORLD["test_world.c"]
        T_COLLISION["test_collision.c"]
        T_SHAPE["test_shape.c"]
        T_CONTAINER["test_container.c"]
        T_TABLE["test_table.c"]
        T_RECORDING["test_recording.c"]
        T_SNAPSHOT["test_snapshot.c"]
        T_RESTITUTION["test_restitution.c"]
    end

    subgraph "Internal Access"
        B2_SRC["src/*.h<br/>(Private Headers)"]
    end

    T_MATH --> B2_SRC
    T_TREE --> B2_SRC
    T_DET --> B2_SRC
    T_WORLD --> B2_SRC
    T_COLLISION --> B2_SRC
    T_SHAPE --> B2_SRC
    T_CONTAINER --> B2_SRC
    T_TABLE --> B2_SRC
    T_RECORDING --> B2_SRC
    T_SNAPSHOT --> B2_SRC
    T_RESTITUTION --> B2_SRC
```

Sources: [test/CMakeLists.txt:3-21](), [test/CMakeLists.txt:36-36]()

For more information on running tests, see [Testing](#10.4).

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .gitignore
- CMakeLists.txt
- README.md
- benchmark/CMakeLists.txt
- build.zig
- build.zig.zon
- docs/CMakeLists.txt
- include/box2d/base.h
- shared/CMakeLists.txt
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c

</details>



This document describes the CMake-based build system used by Box2D, including build targets, configuration options, dependency management, and platform-specific settings. For information about integrating Box2D into your project, see [Integration Methods](#10.2). For details about the CI/CD pipeline, see [CI/CD Pipeline](#10.3).

## Overview

Box2D uses CMake (minimum version 3.22) as its build system. The build system supports creating a static or shared `box2d` library, along with optional sample applications, unit tests, and benchmarks. The system handles cross-platform compilation for Windows, macOS, Linux, and Emscripten.

**Sources:** [CMakeLists.txt:1-9]()

## CMake Build Hierarchy

The build system is organized hierarchically across multiple `CMakeLists.txt` files:

```mermaid
graph TD
    Root["Root CMakeLists.txt<br/>Project configuration<br/>Options and settings"]
    Src["src/CMakeLists.txt<br/>box2d library target<br/>Installation rules"]
    Samples["samples/CMakeLists.txt<br/>samples executable<br/>GUI dependencies"]
    Test["test/CMakeLists.txt<br/>test executable<br/>Unit tests"]
    Benchmark["benchmark/CMakeLists.txt<br/>benchmark executable<br/>Performance tests"]
    Shared["shared/CMakeLists.txt<br/>shared library<br/>Common code"]
    Docs["docs/CMakeLists.txt<br/>Documentation generation"]
    
    Root --> Src
    Root --> Samples
    Root --> Test
    Root --> Benchmark
    Root --> Shared
    Root --> Docs
    
    Samples -.depends on.-> Shared
    Test -.depends on.-> Shared
    Benchmark -.depends on.-> Shared
    
    Samples -.depends on.-> Src
    Test -.depends on.-> Src
    Benchmark -.depends on.-> Src
    Shared -.depends on.-> Src
```

**Sources:** [CMakeLists.txt:120-161](), [src/CMakeLists.txt:1-245](), [benchmark/CMakeLists.txt:1-20](), [docs/CMakeLists.txt:1-62](), [shared/CMakeLists.txt:1-26]()

## Build Targets

### box2d Library Target

The core `box2d` target is created in [src/CMakeLists.txt:96](). It can be built as either a static or shared library depending on the standard `BUILD_SHARED_LIBS` CMake option.

```mermaid
graph LR
    Sources["Source Files<br/>C17 implementation<br/>src/*.c"]
    Headers["Public API Headers<br/>include/box2d/*.h"]
    Target["box2d library target<br/>static or shared"]
    Install["Installation<br/>lib/ and include/"]
    
    Sources --> Target
    Headers --> Target
    Target --> Install
```

| Property | Value |
|----------|-------|
| Language Standard | C17 |
| Source Directory | `src/` |
| Public Headers | `include/box2d/` |
| Visibility | Hidden (for internal symbols) |
| Debug Postfix | `d` |
| Alias | `box2d::box2d` |

The library exports all public API functions and hides internal implementation details using visibility attributes [src/CMakeLists.txt:91-94]().

**Sources:** [src/CMakeLists.txt:4-108](), [src/CMakeLists.txt:206]()

### samples Executable Target

The `samples` target builds an interactive demonstration application with GUI support. It requires C++20 and links against multiple external dependencies.

```mermaid
graph TB
    SampleSources["Sample Sources<br/>samples/*.cpp<br/>samples/*.c"]
    Box2D["box2d library"]
    Shared["shared library"]
    ImGui["imgui library<br/>GUI framework"]
    GLFW["glfw library<br/>Windowing"]
    Glad["glad library<br/>OpenGL loader"]
    NFD["nfd library<br/>Native File Dialog"]
    
    SampleTarget["samples executable<br/>C++20"]
    
    SampleSources --> SampleTarget
    Box2D --> SampleTarget
    Shared --> SampleTarget
    ImGui --> SampleTarget
    GLFW --> SampleTarget
    Glad --> SampleTarget
    NFD --> SampleTarget
```

The samples target is only built when `BOX2D_SAMPLES` is `ON` and `PROJECT_IS_TOP_LEVEL` is true [CMakeLists.txt:110-111]().

**Sources:** [CMakeLists.txt:133-147]()

### test Executable Target

The `test` target builds the unit test suite. It requires static linkage to access internal Box2D functions.

| Property | Value |
|----------|-------|
| Language Standard | C17 |
| Source Directory | `test/` |
| Special Access | Includes `src/` directory for internal testing |
| Dependencies | `box2d`, `shared` |

The test target is only built when `BOX2D_UNIT_TESTS` is `ON`, `BUILD_SHARED_LIBS` is `OFF`, and `PROJECT_IS_TOP_LEVEL` is true [CMakeLists.txt:110-111](), [CMakeLists.txt:125-131]().

**Sources:** [CMakeLists.txt:125-131]()

### benchmark Executable Target

The `benchmark` target builds an application for performance testing.

| Property | Value |
|----------|-------|
| Language Standard | C17 |
| Source Directory | `benchmark/` |
| Dependencies | `box2d`, `shared` |

The benchmark target is only built when `BOX2D_BENCHMARKS` is `ON` and `PROJECT_IS_TOP_LEVEL` is true [CMakeLists.txt:110-111](), [CMakeLists.txt:149-152]().

**Sources:** [benchmark/CMakeLists.txt:1-20](), [CMakeLists.txt:149-152]()

### Documentation Target

The `docs` target generates API documentation using Doxygen.

| Property | Value |
|----------|-------|
| Tool | Doxygen |
| Output Format | HTML, XML |
| Math Rendering | MathJax 3 (SVG) |
| Input Files | Public headers (`include/box2d/*.h`), Markdown files (`overview.md`, etc.) |
| Customization | `extra.css`, `layout.xml`, `logo.svg` |

The documentation target is only built when `BOX2D_DOCS` is `ON` and `PROJECT_IS_TOP_LEVEL` is true [CMakeLists.txt:110-111](), [CMakeLists.txt:154-156]().

**Sources:** [docs/CMakeLists.txt:1-62](), [CMakeLists.txt:154-156]()

## Build Options

Box2D provides several CMake options to customize the build:

| Option | Default | Description | Scope |
|--------|---------|-------------|-------|
| `BOX2D_SAMPLES` | `ON` | Build the sample application | Top-level only |
| `BOX2D_BENCHMARKS` | `OFF` | Build benchmark executables | Top-level only |
| `BOX2D_DOCS` | `OFF` | Build documentation | Top-level only |
| `BOX2D_PROFILE` | `OFF` | Enable Tracy profiler integration | Top-level only |
| `BOX2D_VALIDATE` | `ON` | Enable heavy validation checks | Top-level only |
| `BOX2D_UNIT_TESTS` | `ON` | Build unit tests | Top-level only |
| `BOX2D_SANITIZE` | `OFF` | Enable sanitizers for some builds | All |
| `BOX2D_DISABLE_SIMD` | `OFF` | Disable SIMD math (slower) | All |
| `BOX2D_DOUBLE_PRECISION` | `OFF` | Enable double precision for large worlds | All |
| `BOX2D_COMPILE_WARNING_AS_ERROR` | `OFF` | Treat compiler warnings as errors | All |

Options marked "Top-level only" are hidden when Box2D is used via `FetchContent` [CMakeLists.txt:84-87]().

**Sources:** [CMakeLists.txt:22-46](), [CMakeLists.txt:64-87](), [src/CMakeLists.txt:119-152]()

### Option Effects

```mermaid
graph TD
    Profile["BOX2D_PROFILE"]
    Validate["BOX2D_VALIDATE"]
    DisableSIMD["BOX2D_DISABLE_SIMD"]
    Double["BOX2D_DOUBLE_PRECISION"]
    CompileWarningAsError["BOX2D_COMPILE_WARNING_AS_ERROR"]
    
    TracyDef["BOX2D_PROFILE<br/>compile definition"]
    TracyLib["Link TracyClient<br/>library"]
    ValidateDef["BOX2D_VALIDATE<br/>compile definition"]
    SIMDDef["BOX2D_DISABLE_SIMD<br/>compile definition"]
    DoubleDef["BOX2D_DOUBLE_PRECISION<br/>public definition"]
    WarningAsErrorProp["COMPILE_WARNING_AS_ERROR<br/>target property"]
    
    Profile -->|ON| TracyDef
    Profile -->|ON| TracyLib
    Validate -->|ON| ValidateDef
    DisableSIMD -->|ON| SIMDDef
    Double -->|ON| DoubleDef
    CompileWarningAsError -->|ON| WarningAsErrorProp
```

The `BOX2D_AVX2` option is no longer explicitly listed in the `CMakeLists.txt` as a user-facing option. Instead, AVX2 usage is determined by the compiler and platform, with `contact_solver_w8.c` being compiled with `/arch:AVX2` on MSVC for x64/X86 architectures if SIMD is not disabled [src/CMakeLists.txt:187-189]().

**Sources:** [src/CMakeLists.txt:119-152](), [src/CMakeLists.txt:187-189]()

## Dependencies

### External Dependencies for Samples

The samples application uses `FetchContent` to manage several external libraries:

| Dependency | Version/Tag | Purpose |
|------------|-------------|---------|
| `glfw` | 3.4 | Windowing and input |
| `imgui` | v1.92.7 | GUI framework |
| `implot` | v0.17 | Real-time plotting |
| `nfd` | v1.3.0 | Native file dialogs |
| `tracy` | v0.14.1 | Profiling (optional, if `BOX2D_PROFILE` is ON) [src/CMakeLists.txt:131]() |

**Sources:** [src/CMakeLists.txt:128-135]()

## Shader Embedding Pipeline

To eliminate runtime dependencies on external shader files, the samples build includes a pipeline to embed GLSL shaders directly into the binary as null-terminated C strings.

```mermaid
graph LR
    GLSL["samples/data/*.vs, *.fs"]
    CMake["CMake Loop<br/>file(READ ... HEX)"]
    Header["shaders_embedded.h"]
    Samples["samples executable"]
    
    GLSL --> CMake
    CMake --> Header
    Header --> Samples
```

The process involves:
1. Iterating over `SHADER_FILES`.
2. Converting the file content to a hex string and formatting it as C byte arrays.
3. Appending the resulting `static const char k_shader_name[]` to a generated header.

## Platform-Specific Configuration

### Determinism Settings

All platforms use specific flags to disable floating-point contraction (like FMA) to ensure consistent simulation results across different builds [CMakeLists.txt:49-63]().

### Windows (MSVC)

- **Hot Reloading:** Enabled in Debug builds using `/ZI` and `/INCREMENTAL` [CMakeLists.txt:40-44]().
- **Natvis:** The `box2d.natvis` file is added to the project for better Visual Studio debugging [src/CMakeLists.txt:167]().
- **Warnings:** Uses `/Wall` with specific noisy warnings disabled (e.g., padding, Spectre mitigation) [src/CMakeLists.txt:172-183]().

**Sources:** [CMakeLists.txt:40-44](), [src/CMakeLists.txt:159-183]()

### Sanitizers

Sanitizers can be enabled via `BOX2D_SANITIZE`.
- **MSVC:** Enables Address Sanitizer (`/fsanitize=address`) in Debug configurations [CMakeLists.txt:29-32]().
- **Apple:** Enables Address and Undefined Behavior sanitizers [CMakeLists.txt:33-36]().
- **Unix:** Enables Address and Undefined Behavior sanitizers [CMakeLists.txt:37-40]().

**Sources:** [CMakeLists.txt:22-46]()

### Emscripten

- **Pthreads:** If `PROJECT_IS_TOP_LEVEL` is true, Emscripten pthread support is enabled by adding `-pthread -s USE_PTHREADS=1` to compiler flags and `-s ALLOW_MEMORY_GROWTH` to linker flags [CMakeLists.txt:96-105]().
- **SIMD:** When `BOX2D_DISABLE_SIMD` is OFF, Emscripten builds use `-msimd128 -msse2` flags to enable SIMD intrinsics [build.zig:87-90]().

**Sources:** [CMakeLists.txt:96-105](), [build.zig:87-90]()

### MinGW

- **Warnings:** Uses `-Wmissing-prototypes -Wall -Wextra -pedantic -Wno-unused-value` [src/CMakeLists.txt:190]().

**Sources:** [src/CMakeLists.txt:190]()

### Apple (macOS)

- **Warnings:** Uses `-Wmissing-prototypes -Wall -Wextra -pedantic -Wno-unused-value` [src/CMakeLists.txt:194]().

**Sources:** [src/CMakeLists.txt:194]()

### Unix (Linux)

- **Warnings:** Uses `-Wmissing-prototypes -Wall -Wextra -pedantic -Wno-unused-value` [src/CMakeLists.txt:200]().
- **Linker:** Links against `libm` for math functions like `sqrtf` [src/CMakeLists.txt:209-211]().

**Sources:** [src/CMakeLists.txt:200](), [src/CMakeLists.txt:209-211]()

## Zig Build System

Box2D also provides a `build.zig` file for integration into Zig projects. This build system allows fetching Box2D as a dependency and compiling it with Zig's build tools.

```mermaid
graph TD
    ZigProject["Your Zig Project"]
    ZigFetch["zig fetch --save git+https://github.com/erincatto/box2d"]
    BuildZig["build.zig<br/>(Your project's)"]
    Box2dDep["box2d_dep<br/>(Zig dependency)"]
    CompileBox2d["compileBox2d function<br/>(Box2D's build.zig)"]
    Box2dLib["libbox2d.a/.so"]
    TranslateC["addTranslateC<br/>(box2d.h)"]
    Box2dModule["box2d<br/>(Zig module)"]
    
    ZigProject --> ZigFetch
    ZigFetch --> BuildZig
    BuildZig --> Box2dDep
    Box2dDep --> CompileBox2d
    CompileBox2d --> Box2dLib
    Box2dDep --> TranslateC
    TranslateC --> Box2dModule
    Box2dLib --> TranslateC
    Box2dModule --> ZigProject
```

The `build.zig` defines several options:

| Option | Default | Description |
|--------|---------|-------------|
| `shared` | `false` | Compile as shared library |
| `unit_tests` | `false` | Compile unit tests |
| `disable_simd` | `false` | Disable SIMD math (slower) |

The `compileBox2d` function handles C source compilation, including setting C standard to `gnu17`, disabling FMA for determinism (`-ffp-contract=off`), and configuring SIMD flags based on options and target platform (e.g., `-msimd128 -msse2` for Emscripten) [build.zig:70-154](). It also installs headers to `box2d/` [build.zig:147-148]().

The `addTranslateC` step translates the main `box2d.h` header into a Zig module, making the C API directly accessible from Zig code [build.zig:42-50]().

**Sources:** [README.md:111-137](), [build.zig:1-157](), [build.zig.zon:1-14]()

## Installation

Box2D provides standard CMake installation support via `GNUInstallDirs`.

- **Library:** Installed to `${CMAKE_INSTALL_LIBDIR}` [src/CMakeLists.txt:217]().
- **Headers:** Public API headers installed to `${CMAKE_INSTALL_INCLUDEDIR}/box2d` [src/CMakeLists.txt:227]().
- **CMake Config:** Generates `box2dConfig.cmake` and `box2dConfigVersion.cmake` for `find_package` support [src/CMakeLists.txt:222-245]().

**Sources:** [src/CMakeLists.txt:214-245]()

---

# Page: Integration Methods

# Integration Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- Package.swift
- src/CMakeLists.txt
- src/box2d.pc.in
- src/broad_phase.c
- src/contact_solver.c
- test/swift/test_world.swift

</details>



## Purpose and Scope

This document explains the methods for integrating Box2D into your project, including CMake FetchContent, package installation, and manual integration. It specifically addresses the v3.x architecture which uses a C17 core and provides the `box2d::box2d` alias target. For information about the internal build logic, see [Build System](#10.1).

## Overview of Integration Approaches

Box2D provides multiple integration methods to accommodate different project structures. The library is built using CMake and supports both static and shared library configurations. The migration from v2.4 to v3.x involves moving from a C++ class-based API to a C-based ID-handle system.

```mermaid
graph TB
    UserProject["User Project"]
    
    subgraph IntegrationMethods["Integration Methods"]
        FetchContent["CMake FetchContent<br/>Automatic download & build"]
        FindPackage["CMake find_package<br/>Use installed library"]
        SwiftPM["Swift Package Manager<br/>Swift projects"]
        Manual["Manual Integration<br/>Direct source inclusion"]
    end
    
    subgraph LibraryTargets["Box2D Library Targets"]
        StaticLib["box2d::box2d<br/>Static Library"]
        SharedLib["box2d::box2d<br/>Shared Library<br/>(BUILD_SHARED_LIBS=ON)"]
    end
    
    subgraph PublicAPI["Public API Headers"]
        BoxHeaders["include/box2d/<br/>box2d.h<br/>types.h<br/>collision.h<br/>math_functions.h<br/>base.h<br/>id.h"]
    end
    
    UserProject --> FetchContent
    UserProject --> FindPackage
    UserProject --> SwiftPM
    UserProject --> Manual
    
    FetchContent --> StaticLib
    FetchContent --> SharedLib
    FindPackage --> StaticLib
    FindPackage --> SharedLib
    SwiftPM --> StaticLib
    Manual --> StaticLib
    
    StaticLib --> BoxHeaders
    SharedLib --> BoxHeaders
```

Sources: [src/CMakeLists.txt:96-99](), [src/CMakeLists.txt:206-206](), [src/CMakeLists.txt:79-89]()

## CMake FetchContent Integration

The recommended integration method for modern CMake projects is `FetchContent`. This ensures that Box2D is built with the same compiler settings as your main project, which is critical for ABI compatibility—especially when toggling `BOX2D_DOUBLE_PRECISION`.

### Basic FetchContent Configuration

```cmake
cmake_minimum_required(VERSION 3.22)
project(MyGame)

include(FetchContent)

FetchContent_Declare(
    box2d
    GIT_REPOSITORY https://github.com/erincatto/box2d.git
    GIT_TAG v3.2.0
    GIT_SHALLOW TRUE
)

FetchContent_MakeAvailable(box2d)

add_executable(my_game main.cpp)
target_link_libraries(my_game PRIVATE box2d::box2d)
```

### FetchContent Build Flow

When integrated via `FetchContent`, Box2D detects it is not the top-level project and automatically disables samples, benchmarks, and unit tests to speed up your build.

```mermaid
flowchart TD
    Start["CMake Configure Phase"]
    
    Declare["FetchContent_Declare<br/>Specify repository & version"]
    
    Download["FetchContent_MakeAvailable<br/>Download source if needed"]
    
    Configure["Configure box2d<br/>PROJECT_IS_TOP_LEVEL=OFF"]
    
    Build["Build box2d target<br/>Static or shared library"]
    
    Export["Export box2d::box2d alias<br/>PUBLIC includes/definitions"]
    
    Link["User target links<br/>target_link_libraries<br/>box2d::box2d"]
    
    Start --> Declare
    Declare --> Download
    Download --> Configure
    Configure --> Build
    Build --> Export
    Export --> Link
```

Sources: [CMakeLists.txt:84-87](), [CMakeLists.txt:107-110](), [src/CMakeLists.txt:206-206]()

## CMake find_package Integration

For system-wide installations or package managers (like vcpkg or conan), Box2D installs CMake configuration files.

### Installation Process

```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
cmake --install . # might need sudo
```

The installation populates `${CMAKE_INSTALL_LIBDIR}/cmake/box2d` with `box2dConfig.cmake` and `box2dConfigVersion.cmake`.
Sources: [src/CMakeLists.txt:213-225](), [src/CMakeLists.txt:238-243]()

### Using the Package

```cmake
find_package(box2d 3.2 REQUIRED)
target_link_libraries(my_game PRIVATE box2d::box2d)
```

Sources: [src/CMakeLists.txt:206-206]()

## pkg-config Integration

Box2D also provides a `pkg-config` file for integration into build systems that support it.

### Installation Process

The `pkg-config` file is installed as part of the standard CMake install process.
```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=Release
cmake --build . --config Release
cmake --install . # might need sudo
```

### Using pkg-config

After installation, you can query the installed version and obtain compilation flags:

```bash
pkg-config --modversion box2d
pkg-config --cflags --libs box2d
```

Sources: [src/box2d.pc.in:1-11]()

## Swift Package Manager Integration

For Swift projects, Box2D can be integrated using Swift Package Manager.

### Adding as a Dependency

Add Box2D as a dependency in your `Package.swift` file:

```swift
.package(url: "https://github.com/erincatto/box2d.git", from: "main")
```
Then, add the `box2d` product to your target's dependencies:

```swift
.target(
    name: "MyGame",
    dependencies: [.product(name: "box2d", package: "box2d")]
),
```

Sources: [Package.swift:1-45]()

### Swift API Usage

In your Swift code, the C API is imported directly. C structs are passed as `inout` arguments using `&`.

```swift
import box2d

var worldDef = b2DefaultWorldDef()
let worldId = b2CreateWorld(&worldDef)
```

Sources: [test/swift/test_world.swift:10-12]()

## Manual Source Integration

If you cannot use CMake or Swift Package Manager, you must manually include the source files and configure the preprocessor.

### Required Files and Standards
Box2D v3.x is written in **C17**. Your compiler must support this for the core library. If you are building the samples or tests, **C++20** is required.

| Component | Files | Path |
| :--- | :--- | :--- |
| **Public API** | `box2d.h`, `types.h`, `id.h`, etc. | `include/box2d/` |
| **Implementation** | `body.c`, `physics_world.c`, `solver.c`, etc. | `src/` |
| **Internal Headers** | `body.h`, `solver.h`, `container.h`, etc. | `src/` |

Sources: [src/CMakeLists.txt:4-77](), [src/CMakeLists.txt:79-89](), [src/CMakeLists.txt:101-105]()

### Preprocessor Definitions
When building manually, you must define specific macros to match the intended configuration:

| Macro | Purpose |
| :--- | :--- |
| `BOX2D_DOUBLE_PRECISION` | Enable double precision for large worlds. Must be consistent across library and user code. |
| `BOX2D_DISABLE_SIMD` | Disables SSE/Neon optimizations. |
| `BOX2D_VALIDATE` | Enables heavy internal assertions (recommended for Debug). |
| `BOX2D_DLL` | Required on Windows when linking against a DLL version of Box2D. |

Sources: [CMakeLists.txt:64-66](), [src/CMakeLists.txt:149-152](), [src/CMakeLists.txt:140-144](), [src/CMakeLists.txt:161-164]()

## Migration from v2.4 to v3.x

The transition to v3.x is a major breaking change. Key differences include:

1.  **Language**: Core moved from C++ to C17.
2.  **Memory**: Moved from `new`/`delete` and pointer-based management to ID-based handles (e.g., `b2BodyId`).
3.  **Multithreading**: v3.x supports parallel simulation via task system integration.
4.  **Target Name**: Use `box2d::box2d` instead of linking to `Box2D` directly.

### Target and Header Comparison

| Feature | v2.4 (Legacy) | v3.x (Current) |
| :--- | :--- | :--- |
| **Header** | `#include "Box2D/Box2D.h"` | `#include "box2d/box2d.h"` |
| **CMake Target** | `Box2D` | `box2d::box2d` |
| **World Creation** | `new b2World(gravity)` | `b2CreateWorld(&worldDef)` |
| **Body Access** | `b2Body*` | `b2BodyId` |

Sources: [src/CMakeLists.txt:79-80](), [src/CMakeLists.txt:206-206]()

### Code Snippet Comparison

The migration guide provides detailed examples of code changes. Here's a summary of common patterns:

**World Creation:**
```c
// Version 2.4 (C++)
#include "box2d/box2d.h"
b2Vec2 gravity(0.0f, -10.0f);
b2World world(gravity);

// Version 3.0 (C)
#include "box2d/box2d.h"
b2Vec2 gravity = {0.0f, -10.0f};
b2WorldDef worldDef = b2DefaultWorldDef();
worldDef.gravity = gravity;
b2WorldId worldId = b2CreateWorld(&worldDef);
```

**Body Creation:**
```c
// Version 2.4 (C++)
b2BodyDef bodyDef;
bodyDef.type = b2_dynamicBody;
bodyDef.position.Set(0.0f, 4.0f);
b2Body* body = world.CreateBody(&bodyDef);

// Version 3.0 (C)
b2BodyDef bodyDef = b2DefaultBodyDef();
bodyDef.type = b2_dynamicBody;
bodyDef.position = (b2Vec2){0.0f, 4.0f};
b2BodyId bodyId = b2CreateBody(worldId, &bodyDef);
```

**Shape Creation:**
```c
// Version 2.4 (C++)
b2PolygonShape box;
box.SetAsBox(1.0f, 1.0f);

b2FixtureDef fixtureDef;
fixtureDef.shape = &box;
fixtureDef.density = 1.0f;
fixtureDef.friction = 0.3f;

b2Fixture* fixture = body->CreateFixture(&fixtureDef);

// Version 3.0 (C)
b2Polygon box = b2MakeBox(1.0f, 1.0f);

b2ShapeDef shapeDef = b2DefaultShapeDef();
shapeDef.density = 1.0f;
shapeDef.friction = 0.3f;

b2ShapeId shapeId = b2CreatePolygonShape(bodyId, &shapeDef, &box);
```

For a comprehensive guide, refer to the [Migration Guide](https://github.com/erincatto/box2d/blob/main/docs/migration.md).

## Dependency Graph

Box2D has zero mandatory external dependencies for the core library. It only requires a C standard library.

```mermaid
graph LR
    subgraph UserApp["User Application"]
        Main["main.c/cpp"]
    end

    subgraph Box2DCore["Box2D Library"]
        API["box2d.h"]
        Internal["src/*.c"]
    end

    subgraph Optional["Optional Dependencies"]
        Tracy["Tracy Profiler<br/>(BOX2D_PROFILE)"]
    end

    subgraph SampleDeps["Sample App Dependencies"]
        GLFW["GLFW"]
        Glad["Glad"]
        ImGui["ImGui"]
    end

    Main --> API
    API --> Internal
    Internal -.-> Tracy
    
    %% Samples link to everything
    Samples["Box2D Samples"] --> Box2DCore
    Samples --> SampleDeps
```

Sources: [src/CMakeLists.txt:128-138](), [CMakeLists.txt:84-87]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- api/README.md
- api/api_dump.py
- api/box2d_api.json
- api/box2d_api_double.json
- deploy_docs.sh
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c

</details>



## Purpose and Scope

This document describes the continuous integration and deployment (CI/CD) pipeline for Box2D. The pipeline validates builds across multiple platforms, compilers, and configurations to ensure cross-platform compatibility, memory safety via sanitizers, and correctness through extensive unit testing. The pipeline also automates the generation and deployment of API documentation metadata.

## Workflow Configuration

The CI/CD pipeline is primarily defined in two GitHub Actions workflows:
- **CI Build** ([.github/workflows/build.yml:1-174]()): Validates library correctness, cross-platform compilation, and sample application integrity.
- **Generate API JSON** ([.github/workflows/api.yml:1-40]()): Handles documentation generation and release asset deployment.

The workflows trigger on push events and pull requests targeting the `main` branch, as well as version tags ([.github/workflows/build.yml:3-7](), [.github/workflows/api.yml:3-5]()).

**Sources:** [.github/workflows/build.yml:1-11](), [.github/workflows/api.yml:1-6]()

## Platform and Compiler Matrix

The CI pipeline validates Box2D across a comprehensive matrix of operating systems and compilers.

```mermaid
graph TD
    subgraph "CI Build Matrix (.github/workflows/build.yml)"
        Trigger["Trigger: Push/PR to main"]
    end
    
    subgraph "Ubuntu (ubuntu-latest)"
        U_GCC["ubuntu-gcc<br/>Compiler: GCC<br/>Precision: float"]
        U_Clang["ubuntu-clang<br/>Compiler: Clang-18<br/>Sanitizer: Thread (TSan)"]
        U_MSan["ubuntu-clang-msan<br/>Compiler: Clang-18<br/>Sanitizer: Memory (MSan)"]
        U_Double["ubuntu-gcc-double<br/>Precision: double"]
        U_RelWithDebInfo["ubuntu-relwithdebinfo<br/>Config: RelWithDebInfo"]
    end
    
    subgraph "macOS (macos-latest)"
        M_San["macos<br/>Compiler: Apple Clang<br/>Sanitizers: ASan, UBSan"]
        M_RelWithDebInfo["macos-relwithdebinfo<br/>Config: RelWithDebInfo"]
    end
    
    subgraph "Windows (windows-latest / windows-11-arm)"
        W_MSVC["windows<br/>Compiler: MSVC<br/>Sanitizer: ASan"]
        W_ClangCL["windows-clang-cl<br/>Compiler: Clang-CL"]
        W_ARM["windows-arm64<br/>Arch: ARM64<br/>SIMD: Disabled"]
        W_MinGW["windows-mingw<br/>Env: MSYS2 UCRT64<br/>Compiler: GCC"]
        W_Double["windows-double<br/>Precision: double<br/>Sanitizer: ASan"]
        W_RelWithDebInfo["windows-relwithdebinfo<br/>Config: RelWithDebInfo"]
    end
    
    subgraph "Cross-Compile Only"
        Emscripten["emscripten<br/>Target: WebAssembly<br/>SIMD: SSE2/Disabled"]
        LinuxARM64["linux-aarch64<br/>Target: AArch64<br/>SIMD: NEON"]
    end
    
    Trigger --> U_GCC
    Trigger --> U_Clang
    Trigger --> U_MSan
    Trigger --> U_Double
    Trigger --> U_RelWithDebInfo
    Trigger --> M_San
    Trigger --> M_RelWithDebInfo
    Trigger --> W_MSVC
    Trigger --> W_ClangCL
    Trigger --> W_ARM
    Trigger --> W_MinGW
    Trigger --> W_Double
    Trigger --> W_RelWithDebInfo
    Trigger --> Emscripten
    Trigger --> LinuxARM64
```
**Diagram: CI/CD Platform Matrix**

| Job Name | OS | Compiler | Sanitizers | Special Flags |
| :--- | :--- | :--- | :--- | :--- |
| `ubuntu-gcc` | Ubuntu | GCC | None | Standard build |
| `ubuntu-clang` | Ubuntu | Clang 18 | Thread (TSan) | `-fsanitize=thread` |
| `ubuntu-clang-msan` | Ubuntu | Clang 18 | Memory (MSan) | `-fsanitize=memory` |
| `macos` | macOS | Apple Clang | ASan, UBSan | `-DBOX2D_SANITIZE=ON` |
| `windows` | Windows | MSVC | ASan | `-DBOX2D_SANITIZE=ON` |
| `windows-clang-cl`| Windows | Clang-CL | None | `-T ClangCL` |
| `windows-arm64` | Win ARM | MSVC | ASan | `-DBOX2D_DISABLE_SIMD=TRUE` |
| `windows-relwithdebinfo` | Windows | MSVC | None | `RelWithDebInfo` config |
| `macos-relwithdebinfo` | macOS | Apple Clang | None | `RelWithDebInfo` config |
| `ubuntu-gcc-double` | Ubuntu | GCC | None | `-DBOX2D_DOUBLE_PRECISION=ON` |
| `windows-double` | Windows | MSVC | ASan | `-DBOX2D_DOUBLE_PRECISION=ON` |
| `windows-mingw` | Windows | MinGW GCC | None | MSYS2 UCRT64 environment |
| `emscripten` | Ubuntu (host) | Emscripten | None | Builds for WebAssembly |
| `linux-aarch64` | Ubuntu (host) | GCC (cross) | None | Cross-compiles for AArch64 |

**Sources:** [.github/workflows/build.yml:20-75](), [.github/workflows/build.yml:84-114](), [.github/workflows/build.yml:137-158](), [.github/workflows/build.yml:160-174]()

## Sanitizer Build Configurations

Box2D utilizes compiler sanitizers to ensure memory safety and catch undefined behavior. These are integrated into the CMake build system and activated in CI.

### Sanitizer Implementation (CMake)
The `BOX2D_SANITIZE` option in [CMakeLists.txt:24-42]() configures platform-specific flags:
- **MSVC**: Enables Address Sanitizer via `/fsanitize=address` and disables incremental linking ([CMakeLists.txt:30-31]()).
- **Apple Clang**: Enables Address Sanitizer, Use-After-Scope detection, and Undefined Behavior Sanitizer (UBSan) via `-fsanitize=address -fsanitize-address-use-after-scope -fsanitize=undefined` ([CMakeLists.txt:33-34]()).
- **Unix (GCC/Clang)**: Enables Address Sanitizer and Undefined Behavior Sanitizer via `-fsanitize=address -fsanitize=undefined` ([CMakeLists.txt:37-38]()).

### CI-Specific Sanitizers
Beyond the standard `BOX2D_SANITIZE` flag, the Ubuntu CI jobs manually inject advanced sanitizers:
- **Thread Sanitizer (TSan)**: Used in `ubuntu-clang` to detect data races in the multi-threaded solver ([.github/workflows/build.yml:27]()).
- **Memory Sanitizer (MSan)**: Used in `ubuntu-clang-msan` to detect uninitialized memory reads, with `halt_on_error=1` to ensure CI failure ([.github/workflows/build.yml:32-34]()).

**Sources:** [CMakeLists.txt:23-43](), [.github/workflows/build.yml:25-34]()

## API Documentation Workflow

The `api.yml` workflow automates the generation of structured API metadata whenever a new version tag (e.g., `v3.1.0`) is pushed.

```mermaid
graph LR
    subgraph "API Documentation Pipeline (api.yml)"
        Checkout["actions/checkout@v4"]
        Install["Install Doxygen & Graphviz"]
        Config["CMake Configure<br/>-DBOX2D_DOCS=ON"]
        BuildDoc["Build Target: doc<br/>(Doxygen XML)"]
        Dump["Python: api/api_dump.py<br/>(XML -> JSON)"]
        UploadArtifact["Upload box2d_api.json<br/>as workflow artifact"]
        AttachRelease["Attach box2d_api.json<br/>to GitHub Release"]
    end
    
    Checkout --> Install --> Config --> BuildDoc --> Dump
    Dump --> UploadArtifact
    Dump --> AttachRelease
```
**Diagram: API Documentation Pipeline**

1. **Doxygen Generation**: CMake is configured with `BOX2D_DOCS=ON`, enabling the `doc` target which produces XML documentation ([.github/workflows/api.yml:22-25]()).
2. **JSON Extraction**: A custom script `api/api_dump.py` parses the Doxygen XML output and generates a consolidated `api/box2d_api.json` file ([.github/workflows/api.yml:28]()). This script also generates `api/box2d_api_double.json` for the double precision build ([api/api_dump.py:6-7]()).
3. **Deployment**: The resulting JSON is uploaded as a workflow artifact and attached to the GitHub Release if triggered by a tag ([.github/workflows/api.yml:31-40]()).

**Sources:** [.github/workflows/api.yml:1-40](), [api/api_dump.py:6-7]()

## Build Options Validation

The CI pipeline explicitly tests various engine configurations to prevent regressions in optional features:

- **Double Precision**: The `ubuntu-gcc-double` and `windows-double` jobs set `-DBOX2D_DOUBLE_PRECISION=ON` to validate the large-world support path ([.github/workflows/build.yml:68-75]()).
- **SIMD Control**: The `windows-arm64` job disables SIMD via `-DBOX2D_DISABLE_SIMD=TRUE` ([.github/workflows/build.yml:51]()). The `emscripten` job builds both with and without SIMD enabled ([.github/workflows/build.yml:147-156]()).
- **Strictness**: All CI jobs enable `-DCMAKE_COMPILE_WARNING_AS_ERROR=ON` to maintain a warning-free codebase ([.github/workflows/build.yml:86]()).
- **Deterministic Math**: The root `CMakeLists.txt` applies `-ffp-contract=off` to GCC and Clang compilers to ensure deterministic floating-point behavior across different targets and optimization levels ([CMakeLists.txt:55-62]()).

**Sources:** [.github/workflows/build.yml:68-75](), [.github/workflows/build.yml:51](), [.github/workflows/build.yml:147-156](), [.github/workflows/build.yml:86](), [src/CMakeLists.txt:110-112](), [CMakeLists.txt:50-63]()

## Testing Infrastructure

The pipeline executes the unit test suite ([test/CMakeLists.txt]()) as a final verification step for every build job.

- **Test Binary**: The `test` executable is compiled from sources in the `test/` directory, including `test_world.c`, `test_determinism.c`, and `test_collision.c` [test/CMakeLists.txt:3-21]().
- **Internal Access**: The test binary is granted private access to the `src/` directory to allow white-box testing of internal functions not exposed in the public API [test/CMakeLists.txt:36]().
- **Execution**:
  - **Unix/macOS**: Executed via `./bin/test` ([.github/workflows/build.yml:96]()).
  - **Windows**: Executed via `./bin/Debug/test` or `./bin/RelWithDebInfo/test` to account for MSVC's multi-configuration output directory ([.github/workflows/build.yml:43](), [.github/workflows/build.yml:62]()).
  - **MSan Options**: The `MSAN_OPTIONS` environment variable is set for the `ubuntu-clang-msan` job to configure Memory Sanitizer behavior, specifically `abort_on_error=1:halt_on_error=1` ([.github/workflows/build.yml:94]()).

**Sources:** [test/CMakeLists.txt:1-41](), [.github/workflows/build.yml:92-96](), [.github/workflows/build.yml:43](), [.github/workflows/build.yml:62](), [.github/workflows/build.yml:94]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/math_functions.c
- src/physics_world.h
- test/main.c
- test/test_dynamic_tree.c
- test/test_math.c
- test/test_restitution.c
- test/test_shape.c
- test/test_snapshot.c
- test/test_world.c

</details>



This page documents the Box2D unit test suite, including test organization, build configuration, execution, and CI integration. For information about building Box2D itself, see [Build System](#10.1). For sample applications that demonstrate Box2D features, see [Sample Applications](#9).

The test suite validates core Box2D functionality through automated unit tests written in C17. Tests require static library linkage to access internal Box2D structures and functions.

---

## Test Suite Organization

The Box2D test suite is located in the `test/` directory and consists of multiple test files that exercise different subsystems of the physics engine.

### Test Files

| Test File | Purpose |
|-----------|---------|
| `test_bitset.c` | Validates bitset data structure operations |
| `test_chain.c` | Tests chain shape functionality |
| `test_collision.c` | Tests collision detection algorithms and shape interactions |
| `test_container.c` | Tests the `b2Array` and `b2List` container types |
| `test_determinism.c` | Verifies deterministic simulation behavior across runs and thread counts |
| `test_distance.c` | Tests GJK distance calculation and related queries |
| `test_dynamic_tree.c` | Validates AABB tree operations (insert, move, query) |
| `test_id.c` | Tests identifier generation and validation |
| `test_invalid_input.c` | Tests API robustness against invalid input parameters |
| `test_large_world.c` | Tests behavior in large coordinate spaces |
| `test_math.c` | Validates math functions, vector operations, and custom trig |
| `test_mover.c` | Tests the character mover functionality |
| `test_recording.c` | Tests the `b2Recording` and `b2RecPlayer` system |
| `test_restitution.c` | Tests restitution behavior and coefficient of restitution |
| `test_shape.c` | Tests shape construction, mass data, and AABB computation |
| `test_snapshot.c` | Tests world snapshot and restore functionality |
| `test_table.c` | Validates hash table data structure |
| `test_thread.c` | Tests multithreading aspects of the engine |
| `test_world.c` | Tests world creation, stepping, and physics simulation |

Sources: [test/main.c:29-52]()

### Test Dependencies

The test executable links against the Box2D static library to access internal headers and the `shared` utility library for benchmarks and determinism data.

```mermaid
graph LR
    TestExe["test executable<br/>(test/main.c)"]
    Box2DLib["box2d library<br/>(static linkage required)"]
    SharedLib["shared library<br/>(benchmarks/utilities)"]
    enkiTS["enkiTS<br/>(task scheduler)"]
    
    TestExe --> Box2DLib
    TestExe --> SharedLib
    TestExe --> enkiTS
    
    SharedLib --> Box2DLib
```

**Diagram 1: Test Executable Dependencies**

---

## Internal Access Requirements

Tests require direct access to Box2D internal structures and functions that are not exposed through the public API.

### Private Header Access

The test target includes the Box2D source directory directly, allowing tests to import internal headers such as `physics_world.h` or `container.h`.

```c
// Example of internal header usage in tests
#include "container.h"
#include "physics_world.h"
```

This configuration allows tests to inspect the internal state of the `b2World` struct [src/physics_world.h:68-220]() or manipulate the `b2Array` container macros [src/physics_world.h:20-26]().

### Build Configuration

Because tests access internal symbols, they can only be built when `BUILD_SHARED_LIBS` is `OFF`. Shared library builds hide internal symbols (like `b2GetWorldFromId` [src/physics_world.h:216]()) and would cause link failures.

---

## Running Tests

The `main` function in `test/main.c` orchestrates the execution of all unit tests. It can optionally filter tests by name using command-line arguments [test/main.c:90-94](). Each test function, like `WorldTest` or `MathTest`, returns `0` on success and `1` on failure [test/test_macros.h:18-31]().

```c
int main( int argc, char** argv )
{
    // ... setup ...

    const char* filter = NULL;
    if ( argc > 1 )
    {
        filter = argv[1];
    }

    // ...
    MAYBE_RUN_TEST( WorldTest );
    MAYBE_RUN_TEST( MathTest );
    // ...
}
```
Sources: [test/main.c:66-129]()

The `MAYBE_RUN_TEST` macro checks if a filter is applied and only runs the test if it matches the filter or if no filter is provided [test/test_macros.h:77-80](). The `ENSURE` and `ENSURE_SMALL` macros are used for assertions within tests, printing a message and returning `1` on failure [test/test_macros.h:49-69]().

### Determinism Testing

A critical component of the suite is `test_determinism.c`, which ensures the engine produces bit-identical results regardless of the worker thread count.

- **MultithreadingTest**: Runs a simulation multiple times with worker counts ranging from 1 to 32 [test/test_determinism.c:61-73]().
- **BuiltInSchedulerTest**: Validates the internal scheduler with 2 to 8 workers [test/test_determinism.c:78-115]().
- **CrossPlatformTest**: Compares simulation results against hardcoded expected hashes [test/test_determinism.c:121-153]().

The test checks for specific `EXPECTED_HASH` values (e.g., `0x006F0F5E` for single precision) to ensure no regressions in simulation logic [test/test_determinism.c:49-50]().

### Math and Trigonometry Validation

Box2D uses custom trigonometry implementations for cross-platform determinism, such as `b2Atan2` [src/math_functions.c:96-136]() and `b2ComputeCosSin` [src/math_functions.c:142-183](). The `test_math.c` file validates these against standard library functions (`atan2f`, `cosf`, `sinf`) within a tight tolerance (approx 0.0023 degrees) [test/test_math.c:11-26]().

```mermaid
sequenceDiagram
    participant T as test_math.c
    participant B2 as Box2D Math
    participant Std as Math.h (Std)
    
    T->>B2: b2Atan2(y, x)
    B2-->>T: result_b2
    T->>Std: atan2f(y, x)
    Std-->>T: result_std
    T->>T: ENSURE_SMALL(diff, ATAN_TOL)
```

**Diagram 2: Math Determinism Validation Flow**

Sources: [test/test_math.c:46-56](), [src/math_functions.c:96-102]()

---

## Test Coverage Areas

### Physics World Lifecycle

`test_world.c` validates the core `b2World` API:
- **HelloWorld**: Basic simulation of a box falling on a ground plane [test/test_world.c:19-99]().
- **TestWorldRecycle**: Repeatedly creates and destroys worlds to ensure no resource leaks [test/test_world.c:209-235]().
- **DestroyAllBodiesWorld**: Validates that `b2Counters` correctly reflect 0 bodies after bulk destruction [test/test_world.c:127-176]().

Sources: [test/test_world.c:19-103](), [test/test_world.c:126-176](), [test/test_world.c:209-235]()

### Geometry and Mass

`test_shape.c` verifies geometric primitives:
- **ShapeMassTest**: Checks mass, center of mass, and inertia for circles, capsules, and polygons [test/test_shape.c:18-87]().
- **ShapeAABBTest**: Validates bounding box calculation using `b2ComputePolygonBounds` and related functions [test/test_shape.c:89-116]().
- **RayCastShapeTest**: Tests ray intersections against all shape types [test/test_shape.c:142-171]().

Sources: [test/test_shape.c:18-87](), [test/test_shape.c:89-116](), [test/test_shape.c:142-171]()

### Internal Containers

`test_container.c` exercises the dynamic array implementation used throughout the engine:
- **TestArrayGrowthIntegrity**: Pushes 1000 elements to trigger multiple reallocations and verifies data integrity [test/test_container.c:306-327]().
- **TestArrayRemoveSwapContents**: Validates the O(1) removal logic where the last element is swapped into the deleted slot [test/test_container.c:272-304]().

```mermaid
graph TD
    subgraph "Internal Container Logic (container.h)"
        Push["b2Array_Push"]
        Pop["b2Array_Pop"]
        RemSwap["b2Array_RemoveSwap"]
        Resize["b2Array_Resize"]
    end
    
    subgraph "Test Cases (test_container.c)"
        T1["TestArrayPopOrder"]
        T2["TestArrayRemoveSwapContents"]
        T3["TestArrayGrowthIntegrity"]
    end
    
    T1 --> Pop
    T2 --> RemSwap
    T3 --> Push
    T3 --> Resize
```

**Diagram 3: Container Unit Testing**

Sources: [src/physics_world.h:20-26](), [test/test_container.c:253-270]()

### Dynamic Tree

`test_dynamic_tree.c` validates the `b2DynamicTree` broad-phase structure:
- **TreeCreateDestroy**: Tests creation and destruction of the tree [test/test_dynamic_tree.c:15-34]().
- **TreeRayCastTest**: Verifies ray casting against AABBs stored in the tree, including various hit and miss scenarios [test/test_dynamic_tree.c:46-255](). The `RayCastCallbackFcn` is used to capture the `proxyId` of a hit [test/test_dynamic_tree.c:37-43]().

Sources: [test/test_dynamic_tree.c:15-34](), [test/test_dynamic_tree.c:46-255](), [test/test_dynamic_tree.c:37-43]()

### Recording and Replay Testing

The recording system tests (`test_recording.c`) ensure that physics sessions can be captured and restored accurately.
- **b2World_StartRecording**: Captures API calls and state changes into a `b2Recording` buffer [src/physics_world.h:204]().
- **b2RecReader**: Primitives for reading POD blobs, IDs, and transforms from the recording stream [src/recording_replay.c:39-211]().
- **Snapshot Integration**: Validates that world snapshots [src/recording_replay.c:12]() are correctly interleaved with input events for seeking.

Sources: [src/physics_world.h:204](), [src/recording_replay.c:39-211](), [test/main.c:37-41]()

### Snapshot Testing

`test_snapshot.c` focuses on the `b2World_GetSnapshot` and `b2World_RestoreSnapshot` functionality.
- **BuildScene**: Creates a complex world with various body types, joints, chain shapes, and sensors to thoroughly test snapshot capture [test/test_snapshot.c:38-214]().
- **SnapshotIds**: A struct used to hold IDs across a snapshot to verify they remain valid after an in-place restore [test/test_snapshot.c:19-24]().
- The tests ensure that all heap-bearing containers and their contents are correctly serialized and deserialized.

Sources: [test/test_snapshot.c:38-214](), [test/test_snapshot.c:19-24]()

### Restitution Testing

`test_restitution.c` validates the engine's handling of restitution (bounciness) and related parameters.
- **MeasureHeadOn**: Measures the coefficient of restitution for two free circles colliding head-on, verifying momentum conservation [test/test_restitution.c:93-133]().
- **MeasureGroundBounce**: Tests a ball bouncing off static ground with no gravity, assessing the restitution coefficient [test/test_restitution.c:137-152]().
- **MeasureSupportedBounce**: Evaluates restitution propagation through a stack of balls, ensuring the coefficient is independent of stack height [test/test_restitution.c:156-163]().
- The tests use `IMPACT_SPEED` and `RESTITUTION_ITERATIONS` to control test conditions and ensure accurate measurements [test/test_restitution.c:22-23]().

Sources: [test/test_restitution.c:93-133](), [test/test_restitution.c:137-152](), [test/test_restitution.c:156-163](), [test/test_restitution.c:22-23]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- build.zig
- build.zig.zon
- include/box2d/base.h

</details>



This page provides a high-level overview of advanced usage patterns, optimization strategies, and specialized systems in Box2D v3.x. These features are designed for technical users who need to maximize performance, ensure cross-platform consistency, or manage complex simulation scenarios.

For detailed technical implementation, refer to the specific child pages linked in each section.

## Performance Optimization
Box2D is designed with a data-oriented architecture to maximize cache efficiency and multithreaded throughput. Key optimization strategies include:

*   **Solver Sets and Sleeping**: Bodies are organized into sets (awake, sleeping, static, disabled). The simulation skips sleeping islands entirely to save CPU cycles.
*   **SIMD and Task System**: Box2D utilizes SSE2, AVX2, or NEON instructions for math operations and integrates with user-provided task schedulers (like enkiTS) to parallelize the solver stages. The `BOX2D_DISABLE_SIMD` macro can be used to disable SIMD at compile time [build.zig:31-31]().
*   **b2Profile**: A granular profiling system that tracks timing for integration, broad-phase, narrow-phase, and constraint solving. The `benchmark/main.c` application uses `b2Profile` to measure performance across various scenarios [benchmark/main.c:178-199]().

For details, see [Performance Optimization](#11.1).

**Sources:** [include/box2d/base.h:148-149](), [build.zig:31-31](), [README.md:188-190]()

## Determinism
Box2D aims for bit-wise determinism across different platforms and compilers. This is critical for networked games using lockstep synchronization or for repeatable simulation results.

*   **Floating Point Consistency**: Strategies to handle FP contract settings (e.g., `-ffp-contract=off` in Zig build [build.zig:73-73]()) and cross-platform math differences.
*   **Multi-threaded Determinism**: Ensuring that parallel constraint solving yields the same result regardless of task scheduling order.
*   **Test Suite**: The codebase includes a dedicated determinism test suite (`test/test_determinism.c`) to validate consistency [build.zig:173-173]().

For details, see [Determinism](#11.2).

**Sources:** [build.zig:73-73](), [build.zig:173-173]()

## Debug Visualization
The `b2DebugDraw` interface allows developers to visualize the internal state of the physics engine. This is essential for debugging collision geometry, joint limits, and solver behavior.

*   **Visual Elements**: Support for drawing shapes, joints, AABBs, contact points, and normals.
*   **Solver Insights**: Visualization of graph colors (for multithreading) and contact/friction impulses.
*   **Custom Implementation**: Users provide callbacks to their own rendering engine (e.g., OpenGL, DirectX, Vulkan).

For details, see [Debug Visualization](#11.3).

**Sources:** [README.md:55-56]()

## Recording and Replay
The `b2Recording` system allows for the capture of a physics session into a `.b2rec` file, which can be replayed later for debugging or performance analysis.

*   **Session Capture**: APIs like `b2World_StartRecording` capture all world changes and inputs.
*   **Replay Viewer**: The Box2D samples application doubles as a replay viewer for these files [README.md:167-177]().
*   **Validation**: Tools to compare a live simulation against a recording to detect divergence.

For details, see [Recording and Replay](#11.4).

**Sources:** [README.md:167-177](), [build.zig:131-131](), [.gitignore:13-13]()

## Large Worlds and Double Precision
For games with massive coordinates, Box2D provides a double-precision mode to prevent jitter and "teleporting" far from the world origin.

*   **BOX2D_DOUBLE_PRECISION**: A build-time toggle that changes the precision of world positions. The `b2IsDoublePrecision` function can check if the library was built with this option [include/box2d/base.h:146-146]().
*   **b2Pos**: A specialized type that uses double precision for positions while keeping velocities and local shape coordinates in single precision (float) for performance.
*   **Origin Offsets**: Queries like `b2World_OverlapAABB` use an origin-relative approach to maintain precision in large environments.

For details, see [Large Worlds and Double Precision](#11.5).

**Sources:** [include/box2d/base.h:146-146]()

## System Architecture Overview

The following diagrams bridge the natural language concepts of "Advanced Topics" to the specific code entities in the Box2D repository.

### Simulation Pipeline and Performance Entities
This diagram maps high-level simulation stages to the internal task structures and profiling symbols.

```mermaid
graph TD
    subgraph "Natural Language: Performance"
        A["Parallel Solving"]
        B["Activity Management"]
        C["Profiling"]
    end

    subgraph "Code Entity Space"
        A1["src/scheduler.c"]
        A2["src/parallel_for.c"]
        B1["src/solver_set.c"]
        B2["src/island.c"]
        C1["b2GetMillisecondsAndReset"]
        C2["b2GetTicks"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    
    A1 -- "Task Scheduling" --> A2
    B1 -- "Island Management" --> B2
    C1 -- "Timing" --> C2
```
**Sources:** [src/scheduler.c:1-1](), [src/parallel_for.c:1-1](), [src/solver_set.c:1-1](), [src/island.c:1-1](), [include/box2d/base.h:184-192]()

### Diagnostic and Precision Systems
This diagram associates debug, recording, and precision concepts with their corresponding API structures.

```mermaid
graph LR
    subgraph "Natural Language: Diagnostics"
        D["Visual Debug"]
        R["Session Replay"]
        P["Large World Precision"]
    end

    subgraph "Code Entity Space"
        D1["b2DebugDraw"]
        D2["samples/"]
        R1["src/recording.c"]
        R2[".b2rec files"]
        P1["BOX2D_DOUBLE_PRECISION"]
        P2["b2IsDoublePrecision"]
    end

    D --> D1
    D1 --> D2
    R --> R1
    R1 --> R2
    P --> P1
    P1 --> P2
```
**Sources:** [src/recording.c:1-1](), [include/box2d/base.h:146-146](), [.gitignore:13-13]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- benchmark/amd7950x_avx2/joint_grid.csv
- benchmark/amd7950x_avx2/large_pyramid.csv
- benchmark/amd7950x_avx2/many_pyramids.csv
- benchmark/amd7950x_sse2/compounds.csv
- benchmark/amd7950x_sse2/junkyard.csv
- benchmark/m2air_neon/compounds.csv
- benchmark/m2air_neon/queries.csv
- benchmark/m2air_neon/sleep.csv
- benchmark/m2air_neon/tile_world.csv
- benchmark/main.c
- shared/benchmarks.h
- src/simd.h

</details>



## Purpose and Scope

This page documents the optimization techniques employed by Box2D to achieve high performance in 2D physics simulation. Box2D is designed from the ground up with performance in mind, using SIMD vectorization, data-oriented design patterns, intelligent sleeping mechanisms, and efficient memory management. These techniques work together to enable simulation of thousands of bodies at interactive frame rates.

For information about multithreading and parallel constraint solving, see [4. Multithreading](). For memory management data structures, see [8. Memory Management](). For solver architecture, see [2.6. Solver Architecture]().

---

## SIMD Vectorization

Box2D uses Single Instruction Multiple Data (SIMD) operations to accelerate vector and matrix operations throughout the physics pipeline. SIMD support is enabled by default and can be configured via CMake options.

### Supported SIMD Instruction Sets

```mermaid
graph LR
    subgraph "Platform Detection"
        x86["x86/x64 Platforms"]
        ARM["ARM Platforms"]
    end
    
    subgraph "SIMD Instructions"
        SSE2["SSE2<br/>(x86 default)"]
        AVX2["AVX2<br/>(optional)"]
        NEON["NEON<br/>(ARM)"]
    end
    
    subgraph "Configuration"
        DisableSIMD["BOX2D_DISABLE_SIMD"]
        EnableAVX2["BOX2D_AVX2"]
    end
    
    x86 --> SSE2
    x86 --> AVX2
    ARM --> NEON
    
    DisableSIMD -.->|disables| SSE2
    DisableSIMD -.->|disables| AVX2
    DisableSIMD -.->|disables| NEON
    EnableAVX2 -.->|enables| AVX2
```

**Sources:** [src/simd.h:121-123](), [src/simd.h:12-16]()

### Performance Impact of SIMD
SIMD acceleration is particularly beneficial in the constraint solver where the same operations are applied to thousands of bodies and contacts in parallel. Benchmark data shows significant scaling with worker counts when SIMD is active.

**Sources:** [benchmark/amd7950x_sse2/compounds.csv:1-9](), [benchmark/amd7950x_sse2/junkyard.csv:1-9]()

---

## Data-Oriented Design

Box2D employs data-oriented design principles to maximize cache efficiency and enable vectorization. The most significant pattern is the Structure-of-Arrays (SoA) layout used throughout the solver.

### Structure-of-Arrays vs Array-of-Structures

```mermaid
graph TB
    subgraph "Array of Structures (Cache Inefficient)"
        AoS1["Body 0:<br/>position, velocity,<br/>force, mass, etc."]
        AoS2["Body 1:<br/>position, velocity,<br/>force, mass, etc."]
        AoS3["Body 2:<br/>position, velocity,<br/>force, mass, etc."]
        AoS1 --> AoS2 --> AoS3
    end
    
    subgraph "Structure of Arrays (Cache Efficient)"
        SoA_Pos["positions[0, 1, 2, ...]"]
        SoA_Vel["velocities[0, 1, 2, ...]"]
        SoA_Force["forces[0, 1, 2, ...]"]
        SoA_Mass["masses[0, 1, 2, ...]"]
    end
    
    subgraph "Solver Access Pattern"
        Integration["Integrate Velocities:<br/>reads forces[], masses[], gravity<br/>writes velocities[]"]
    end
    
    SoA_Pos -.-> Integration
    SoA_Vel -.-> Integration
    SoA_Force -.-> Integration
    SoA_Mass -.-> Integration
```

### Solver Data Layout

The simulation data is organized into separate arrays within solver sets to ensure that when the solver iterates over bodies to integrate velocities, all the data needed (forces, masses, velocities) is tightly packed in memory.

| Structure | Purpose |
|-----------|---------|
| `b2BodySim` | Contains transform, center, forces, and mass properties. |
| `b2BodyState` | Contains linear/angular velocity and delta transforms. |
| `b2ContactSim` | Contains manifolds, anchors, and normal data. |

**Sources:** [benchmark/main.c:182-202]()

---

## Sleeping and Solver Sets

One of Box2D's most important optimizations is the ability to put bodies to sleep when they come to rest, removing them from the simulation until they're disturbed.

### Solver Set Organization

Each body exists in exactly one solver set, determined by its activity state.

| Set Index | Purpose | Has BodyState | Simulated |
|-----------|---------|---------------|-----------|
| 0 (disabled) | Excluded from world | No | No |
| 1 (static) | Static/kinematic non-moving | No | No |
| 2 (awake) | Active dynamic bodies | Yes | Yes |
| 3+ | Sleeping islands | No | No |

### Sleep Criteria

The sleeping system evaluates each body's velocity and position delta to determine if it should sleep. If an entire island's bodies remain below the threshold for `B2_TIME_TO_SLEEP`, the island is transitioned to a sleeping set.

**Sources:** [benchmark/main.c:171](), [shared/benchmarks.h:40-42]()

---

## Performance Monitoring and Benchmarking

Box2D provides robust tools for profiling and benchmarking performance.

### b2Profile Timing System

The `b2Profile` structure provides a high-resolution breakdown of the time spent in various parts of the simulation step.

**Diagram: Profile Data Flow**
```mermaid
graph TB
    subgraph "b2World_Step"
        BP["Broad-phase (pairs)"]
        NP["Narrow-phase (collide)"]
        Solver["Constraint Solver (solve)"]
        CCD["Continuous Collision (bullets)"]
    end

    subgraph "b2Profile Results"
        StepTime["profile.step"]
        SolveTime["profile.solve"]
        CollTime["profile.collide"]
        RefitTime["profile.refit"]
    end

    BP --> StepTime
    NP --> CollTime
    Solver --> SolveTime
    Solver --> RefitTime
```

**Sources:** [benchmark/main.c:48-57](), [benchmark/main.c:182-202]()

### Standalone Benchmark Application

Box2D includes a dedicated `benchmark` application for repeatable performance testing. It supports various scenarios and configurations.

**Key Command Line Arguments:**
- `-t=<int>`: Maximum number of threads to use [benchmark/main.c:134]().
- `-b=<int>`: Run a specific benchmark index [benchmark/main.c:142]().
- `-w=<int>`: Run with a specific worker count [benchmark/main.c:137]().
- `-r=<int>`: Number of repeats (default is 4) [benchmark/main.c:215]().
- `-nc`: Disable continuous collision detection [benchmark/main.c:145]().
- `-s`: Record and output individual step times [benchmark/main.c:141]().

**Standard Benchmark Scenarios:**
- `compounds`: Multiple shapes per body [benchmark/main.c:158]().
- `joint_grid`: Dense grid of constraints [benchmark/main.c:159]().
- `rain`: Thousands of falling circles [benchmark/main.c:163]().
- `tumbler`: Bodies inside a rotating container [benchmark/main.c:166]().

**Sources:** [benchmark/main.c:132-149](), [benchmark/main.c:158-171]()

### Performance Data Analysis

The benchmark tool calculates the minimum time across runs to filter out OS-level jitter and provides detailed output for different thread counts.

**Example Result (AMD 7950X, SSE2):**
| Threads | Compounds (ms) | Junkyard (ms) | Queries (ms) | Tree Cast (ms) | Tile World (ms) |
|---------|----------------|---------------|--------------|----------------|-----------------|
| 1       | 1355.21        | 2676.88       | 1362.11      | 1030.56        | 957.904         |
| 2       | 805.478        | 1593.07       | 1293.27      | 983.393        | 940.998         |
| 3       | 597.356        | 1160.69       | 1261.26      | 983.875        | 891.808         |
| 4       | 485.86         | 934.167       | 1247.87      | 996.435        | 896.756         |
| 5       | 424.935        | 791.536       | 1282.35      | 989.936        | 897.733         |
| 6       | 385.098        | 706.909       | 1246.68      | 984.998        | 907.33          |
| 7       | 365.632        | 654.504       | 1271.9       | 987.751        | 907.82          |
| 8       | 355.998        | 618.804       | 1263.92      | 984.949        | 896.738         |

**Sources:** [benchmark/amd7950x_sse2/compounds.csv:1-9](), [benchmark/amd7950x_sse2/junkyard.csv:1-9](), [benchmark/m2air_neon/queries.csv:1-5](), [benchmark/m2air_neon/tile_world.csv:1-5]()

---

## Solver Tuning for Performance

The constraint solver's behavior can be tuned to trade accuracy for performance.

### Sub-stepping and Iterations
The number of sub-steps per frame significantly impacts the workload. `b2World_Step` takes a `subStepCount` parameter (typically 4).

```c
// Example step call from benchmark
float timeStep = 1.0f / 60.0f;
int subStepCount = 4;
b2World_Step( worldId, timeStep, subStepCount );
```

**Sources:** [benchmark/main.c:31]()

### Contact and Material Tuning
- **Friction and Restitution**: Material properties are defined in `b2SurfaceMaterial`. Friction mixing and restitution thresholds can be tuned to reduce jitter in resting stacks.
- **Rolling Resistance**: Can be used to stop circles and capsules from rolling indefinitely, allowing them to sleep faster.

**Sources:** [shared/benchmarks.h:6]()

---

## Profiling with Tracy

For deep technical analysis, Box2D supports the Tracy Profiler. When enabled, it provides a hierarchical view of task execution and worker thread utilization.

```c
#ifdef TRACY_ENABLE
#include <tracy/TracyC.h>
#endif

// In main benchmark loop
#ifdef TRACY_ENABLE
	___tracy_startup_profiler();
#endif
```

**Sources:** [benchmark/main.c:21-24](), [benchmark/main.c:153-156]()

---

# Page: Determinism

# Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- shared/determinism.c
- test/test_determinism.c

</details>



## Purpose and Scope

Box2D is designed to be a deterministic physics engine. This means that given the exact same initial conditions and inputs (time step, forces, transforms), the simulation will produce bit-identical results across different runs. This is critical for features such as networked lockstep synchronization, replay systems, and consistent bug reproduction across different platforms and compilers.

This page details the technical implementation of determinism in Box2D, covering floating-point consistency, deterministic object ordering, and cross-thread safety.

---

## Floating-Point Determinism

Different CPUs and compilers can produce varying results for the same floating-point calculation due to optimizations like Fused Multiply-Add (FMA) and varying precision in transcendental functions. Box2D mitigates this through strict compiler configuration and custom math implementations.

### Compiler Configuration

The build system explicitly disables floating-point "contraction" (the merging of multiple operations into a single instruction like FMA) to ensure consistent rounding behavior across different instruction sets (e.g., SSE vs. AVX2).

```cmake
# Deterministic math
# https://box2d.org/posts/2024/08/determinism/
if (MINGW OR UNIX)
	add_compile_options(-ffp-contract=off)
elseif (MSVC AND CMAKE_C_COMPILER_ID STREQUAL "Clang")
	# clang-cl contracts multiply add into FMA under AVX2, diverging from non FMA builds.
	add_compile_options(/clang:-ffp-contract=off)
endif()
```
Sources: [src/CMakeLists.txt:45-53]()

### Deterministic Math Functions

Standard library functions like `atan2f`, `sinf`, and `cosf` are not guaranteed to be bit-identical across all C runtimes. Box2D provides its own implementations for these critical operations to ensure cross-platform consistency.

| Function | Implementation | Purpose |
| :--- | :--- | :--- |
| `b2Atan2` | Hand-coded approximation | Accurate to ~0.0023 degrees, identical on all platforms. |
| `b2ComputeCosSin` | Custom implementation | Ensures rotation matrices (`b2Rot`) are identical. |
| `b2MakeRot` | Uses `b2ComputeCosSin` | Creates a rotation from an angle deterministically. |

Sources: [include/box2d/math_functions.h:193-202](), [shared/determinism.c:71-73]()

---

## Object Ordering and Contact Determinism

The Box2D constraint solver (Gauss-Seidel) is order-dependent. If contacts or joints are processed in a different order, the resulting impulses and positions will diverge. Box2D ensures determinism by maintaining a strict order for all internal simulation data.

### ID-Based Ordering

All core objects (bodies, shapes, joints) are allocated from an `b2IdPool`. These pools provide sequential IDs that are stable across runs if the creation order is the same.

```mermaid
graph TD
    subgraph "Creation Space"
        UserCode["User Application"] -- "b2CreateBody()" --> World["b2World"]
    end

    subgraph "Entity Space"
        World -- "b2AllocId()" --> BodyPool["b2IdPool (bodyIdPool)"]
        BodyPool -- "Sequential Index" --> BodyID["b2BodyId"]
    end

    subgraph "Simulation Space"
        BodyID --> SolverSet["b2SolverSet"]
        SolverSet -- "Ordered Array" --> Solver["Constraint Solver"]
    end
```
Title: Object ID Allocation and Flow

**Key Invariants:**
- **Creation Order**: If the user creates bodies A, B, and C in that order, they will always receive the same internal indices [src/body.c:177-336]().
- **Broad-Phase Pairs**: The broad-phase collision detection generates pairs based on shape IDs. Since shape IDs are deterministic, the resulting contacts are created in a bit-identical order [src/contact.c:23-41]().
- **Solver Sets**: Bodies are organized into sets (awake, static, disabled, sleeping). Transitions between these sets are triggered by deterministic events (e.g., sleep timers), ensuring the "awake" set processed by the solver is consistent [src/solver_set.h:1-50]().

Sources: [src/CMakeLists.txt:12-32](), [shared/determinism.c:52-96]()

---

## Multithreaded Determinism

Box2D achieves parallel performance without sacrificing determinism through a technique called **Constraint Graph Coloring**.

### Graph Coloring

The `b2ConstraintGraph` organizes contacts and joints into "colors." Constraints within the same color do not share any common bodies. This allows multiple worker threads to process all constraints of a single color in parallel because there are no data races on body velocities or positions.

```mermaid
flowchart TD
    subgraph "Color 0 (Parallel)"
        C1["Contact A (Body 1, 2)"]
        C2["Contact B (Body 3, 4)"]
    end
    subgraph "Color 1 (Parallel)"
        C3["Contact C (Body 2, 3)"]
    end
    
    Step["b2World_Step"] --> Solve0["Solve Color 0"]
    Solve0 --> Barrier["Sync Barrier"]
    Barrier --> Solve1["Solve Color 1"]
```
Title: Constraint Graph Coloring for Parallel Solving

**Deterministic Parallel Execution:**
- **Sequential Colors**: Colors are always processed in the same sequence (Color 0, then Color 1, etc.).
- **Worker Independence**: While the task system may distribute work differently across threads, the math performed on each body is independent within a color.
- **Worker Count**: The `workerCount` in `b2WorldDef` affects how the graph is partitioned. For bit-identical results, the `workerCount` must remain the same [test/test_determinism.c:26-31]().

Sources: [src/CMakeLists.txt:16-17](), [test/test_determinism.c:65-84]()

---

## Determinism Testing

Box2D includes a dedicated test suite and shared utilities to verify determinism.

### The Falling Hinges Scenario

The primary determinism test is the "Falling Hinges" scenario. It is designed to be "chaotic"—small changes in math will result in a completely different final state. It exercises:
1. **Continuous Collision**: High-speed impacts.
2. **Joint Limits**: Uses `b2Atan2`.
3. **Rotation**: Uses `b2ComputeCosSin`.
4. **Stacking**: Long-term solver stability.

The `FallingHingeData` struct [shared/determinism.c:100-106]() holds the body IDs, step count, sleep step, and the final hash. The `CreateFallingHinges` function [shared/determinism.c:11-96]() sets up the scenario, creating a stack of bodies connected by revolute joints. The `UpdateFallingHinges` function [shared/determinism.c:110-134]() checks if all bodies have gone to sleep and, if so, computes a hash of all body transforms.

```c
// Example of capturing a deterministic state hash
b2WorldTransform transform = b2Body_GetTransform( data->bodyIds[i] );
data->hash = b2Hash( data->hash, (uint8_t*)( &transform ), sizeof( b2WorldTransform ) );
```
The `b2Hash` function uses the FNV-1a algorithm, and `b2FnvMixPosition` [src/recording.h:26-40]() is used to mix `b2Pos` values, ensuring full precision is used for hashing positions, even in single-precision builds.

Sources: [shared/determinism.c:11-108](), [shared/determinism.c:121-126](), [src/recording.h:26-40]()

### Determinism Test Suite

The `test_determinism.c` file runs the simulation across varying worker counts and compares the final state against a known "Golden Hash."

The `DeterminismTest` function [test/test_determinism.c:155-162]() orchestrates several sub-tests:
- `MultithreadingTest` [test/test_determinism.c:58-76](): Runs the `FallingHinges` scenario with various `workerCount` values (1, 3, 5, ..., 15, then 32, 27, ..., 0) to ensure determinism across different thread configurations.
- `BuiltInSchedulerTest` [test/test_determinism.c:78-116](): Similar to `MultithreadingTest` but specifically tests the built-in scheduler.
- `CrossPlatformTest` [test/test_determinism.c:120-153](): Runs the scenario with default worker count to verify cross-platform determinism.
- `SIMDWidthTest` [test/test_determinism.c:236-247](): Tests that the SSE2 fallback produces bitwise identical simulations to the native SIMD width (if AVX2 is available).

Each test calls `SingleMultithreadingTest` [test/test_determinism.c:18-55]() which creates a world, runs the simulation for a `stepLimit`, and then asserts that the `sleepStep` and `hash` match `EXPECTED_SLEEP_STEP` and `EXPECTED_HASH`.

| Precision Mode | Expected Sleep Step | Expected Hash |
| :--- | :--- | :--- |
| Single Precision | 294 | `0x006F0F5E` |
| Double Precision | 313 | `0xF7C3082A` |

The `samples/sample_determinism.cpp` [samples/sample_determinism.cpp:15-101]() provides a visual demonstration of the `FallingHinges` scenario, allowing users to observe the simulation and print the final `sleepStep` and `hash` values. This is useful for updating the `EXPECTED_SLEEP_STEP` and `EXPECTED_HASH` values if the simulation behavior changes.

Additionally, the `Rollback` sample [samples/sample_determinism.cpp:108-249]() demonstrates rollback determinism by taking snapshots of the world state at various steps and then resimulating from a restored snapshot to ensure the final state matches the original run. This uses `b2World_GetSnapshot` and `b2World_Restore` [samples/sample_determinism.cpp:145-148]().

Sources: [test/test_determinism.c:18-24](), [test/test_determinism.c:128-161](), [test/test_determinism.c:58-76](), [test/test_determinism.c:78-116](), [test/test_determinism.c:120-153](), [test/test_determinism.c:155-162](), [samples/sample_determinism.cpp:15-101](), [samples/sample_determinism.cpp:108-249](), [samples/sample_determinism.cpp:145-148](), [test/test_determinism.c:236-247]()

---

## Shared Determinism Utilities

The `shared/determinism.h` and `shared/determinism.c` files provide the common data structures and functions used by both the determinism sample and the unit tests.

```mermaid
graph TD
    subgraph "Determinism Utilities"
        FallingHingeData[("FallingHingeData")]
        CreateFallingHinges[("CreateFallingHinges(b2WorldId)")]
        UpdateFallingHinges[("UpdateFallingHinges(b2WorldId, FallingHingeData*)")]
        DestroyFallingHinges[("DestroyFallingHinges(FallingHingeData*)")]
    end

    subgraph "Core Hashing"
        B2_HASH_INIT[("B2_HASH_INIT")]
        b2Hash[("b2Hash(uint64_t, const uint8_t*, int)")]
        b2FnvMixPosition[("b2FnvMixPosition(uint64_t, b2Pos)")]
    end

    FallingHingeData --> UpdateFallingHinges
    CreateFallingHinges --> FallingHingeData
    UpdateFallingHinges --> b2Hash
    b2Hash --> b2FnvMixPosition
```
Title: Determinism Utility Flow

The `b2Hash` function [src/recording.h:20-22]() is a FNV-1a 64-bit hash function used to generate a compact representation of the simulation state. `b2FnvMixPosition` [src/recording.h:26-40]() is a specialized version for `b2Pos` to ensure full precision is used.

Sources: [shared/determinism.h:1-20](), [shared/determinism.c:1-140](), [src/recording.h:20-22](), [src/recording.h:26-40]()

---

## Implementation Summary

The following diagram maps the high-level determinism concepts to the specific code entities responsible for them.

```mermaid
classDiagram
    class b2World {
        +b2IdPool bodyIdPool
        +b2IdPool shapeIdPool
        +b2ConstraintGraph constraintGraph
    }
    class b2ConstraintGraph {
        +b2GraphColor colors[64]
    }
    class MathFunctions {
        +b2Atan2(y, x)
        +b2ComputeCosSin(radians)
    }
    class DeterminismTest {
        +CreateFallingHinges()
        +UpdateFallingHinges()
    }

    b2World "1" *-- "1" b2ConstraintGraph : Manages parallel order
    b2World "1" *-- "2" b2IdPool : Ensures stable indexing
    DeterminismTest ..> MathFunctions : Exercises approximations
    DeterminismTest ..> b2World : Validates output hash
```
Title: Determinism Code Entity Map

Sources: [src/CMakeLists.txt:43-44](), [include/box2d/math_functions.h:193-202](), [shared/determinism.h:1-20]()

---

# Page: Debug Visualization

# Debug Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/draw.c
- samples/draw.h
- src/core.c
- src/physics_world.c

</details>



This page documents the debug visualization system in Box2D, which provides an interface for rendering physics information for debugging and development purposes. The system uses a callback-based approach where applications implement drawing primitives, and Box2D calls these primitives to visualize physics state.

For information about the sample application's rendering implementation, see [Sample Framework](#9.1). For information about performance profiling, see [Performance Optimization](#11.1).

## Overview

The debug visualization system in Box2D allows developers to render:
- Shape geometry (filled and wireframe)
- Joint connections and constraints
- Axis-aligned bounding boxes (AABBs)
- Contact points and normals
- Contact and friction impulses
- Constraint graph coloring (for parallel solver visualization)
- Center of mass indicators

The system is designed to be rendering-API agnostic. Applications provide callback functions that implement primitive drawing operations, and Box2D invokes these callbacks with the appropriate geometry and parameters.

**Sources:** [include/box2d/types.h:268-333]()

## Debug Draw Interface

### b2DebugDraw Structure

The `b2DebugDraw` structure is the primary interface for debug visualization. It contains function pointers for drawing primitives, flags for controlling what is drawn, and an optional user context pointer.

```mermaid
graph TB
    subgraph DebugDrawInterface["b2DebugDraw Structure"]
        Callbacks["Drawing Callbacks<br/>Function Pointers"]
        Flags["Visualization Flags<br/>bool fields"]
        Context["User Context<br/>void* context"]
    end
    
    subgraph DrawingCallbacks["Drawing Function Pointers"]
        DrawPolygon["DrawPolygonFcn<br/>Wireframe polygons"]
        DrawSolidPolygon["DrawSolidPolygonFcn<br/>Filled polygons"]
        DrawCircle["DrawCircleFcn<br/>Wireframe circles"]
        DrawSolidCircle["DrawSolidCircleFcn<br/>Filled circles"]
        DrawSolidCapsule["DrawSolidCapsuleFcn<br/>Filled capsules"]
        DrawLine["DrawLineFcn<br/>Line segments"]
        DrawTransform["DrawTransformFcn<br/>Coordinate frames"]
        DrawPoint["DrawPointFcn<br/>Points"]
        DrawString["DrawStringFcn<br/>Text labels"]
    end
    
    subgraph VisualizationFlags["Visualization Control Flags"]
        DrawShapes["drawShapes<br/>Show shape geometry"]
        DrawJoints["drawJoints<br/>Show joint connections"]
        DrawJointExtras["drawJointExtras<br/>Show joint limits/anchors"]
        DrawAABBs["drawAABBs<br/>Show bounding boxes"]
        DrawMass["drawMass<br/>Show center of mass"]
        DrawContacts["drawContacts<br/>Show contact points"]
        DrawGraphColors["drawGraphColors<br/>Show solver colors"]
        DrawNormals["drawContactNormals<br/>Show contact normals"]
        DrawImpulses["drawContactImpulses<br/>Show contact forces"]
        DrawFriction["drawFrictionImpulses<br/>Show friction forces"]
    end
    
    DebugDrawInterface --> Callbacks
    DebugDrawInterface --> Flags
    DebugDrawInterface --> Context
    
    Callbacks --> DrawingCallbacks
    Flags --> VisualizationFlags
    
    style DebugDrawInterface fill:#f9f9f9
    style DrawingCallbacks fill:#e8f4f8
    style VisualizationFlags fill:#fff4e6
```

**Title:** Debug Draw Interface Components

**Sources:** [include/box2d/types.h:268-333]()

### Structure Members

| Member | Type | Description |
|--------|------|-------------|
| `DrawPolygonFcn` | Function pointer | Draws wireframe polygon outline |
| `DrawSolidPolygonFcn` | Function pointer | Draws filled polygon with transform and radius |
| `DrawCircleFcn` | Function pointer | Draws wireframe circle outline |
| `DrawSolidCircleFcn` | Function pointer | Draws filled circle with transform |
| `DrawSolidCapsuleFcn` | Function pointer | Draws filled capsule between two points |
| `DrawLineFcn` | Function pointer | Draws line segment |
| `DrawTransformFcn` | Function pointer | Draws coordinate frame (x and y axes) |
| `DrawPointFcn` | Function pointer | Draws point with size |
| `DrawStringFcn` | Function pointer | Draws text at world position |
| `drawShapes` | bool | Enable/disable shape rendering |
| `drawJoints` | bool | Enable/disable joint rendering |
| `drawJointExtras` | bool | Enable/disable joint limits and anchors |
| `drawAABBs` | bool | Enable/disable AABB rendering |
| `drawMass` | bool | Enable/disable center of mass indicators |
| `drawContacts` | bool | Enable/disable contact point rendering |
| `drawGraphColors` | bool | Enable/disable constraint graph color visualization |
| `drawContactNormals` | bool | Enable/disable contact normal vectors |
| `drawContactImpulses` | bool | Enable/disable contact impulse visualization |
| `drawFrictionImpulses` | bool | Enable/disable friction impulse visualization |
| `useDrawingBounds` | bool | Enable/disable culling based on bounds |
| `drawingBounds` | b2AABB | Bounding box for culling (when useDrawingBounds is true) |
| `context` | void* | User-defined context pointer passed to all callbacks |

**Sources:** [include/box2d/types.h:268-333]()

## Drawing Callback Functions

Each drawing callback function must be implemented by the application. Box2D calls these functions during `b2World_Draw()` to render physics information.

### Function Signatures

```c
// Draw wireframe polygon
typedef void b2DrawPolygonFcn( b2WorldTransform transform, const b2Vec2* vertices, int vertexCount, b2HexColor color, void* context );

// Draw filled polygon with rounded corners
typedef void b2DrawSolidPolygonFcn( b2WorldTransform transform, const b2Vec2* vertices, int vertexCount, float radius, b2HexColor color, void* context );

// Draw wireframe circle
typedef void b2DrawCircleFcn( b2Pos center, float radius, b2HexColor color, void* context );

// Draw filled circle with orientation
typedef void b2DrawSolidCircleFcn( b2WorldTransform transform, b2Vec2 center, float radius, b2HexColor color, void* context );

// Draw filled capsule
typedef void b2DrawSolidCapsuleFcn( b2Pos p1, b2Pos p2, float radius, b2HexColor color, void* context );

// Draw line segment
typedef void b2DrawLineFcn( b2Pos p1, b2Pos p2, b2HexColor color, void* context );

// Draw coordinate frame (transform axes)
typedef void b2DrawTransformFcn( b2WorldTransform transform, void* context );

// Draw point with size
typedef void b2DrawPointFcn( b2Pos p, float size, b2HexColor color, void* context );

// Draw text at world position
typedef void b2DrawStringFcn( b2Pos p, const char* s, b2HexColor color, void* context );
```

**Sources:** [include/box2d/types.h:270-294]()

### Callback Parameters

- **vertices**: Array of vertices in local or world space depending on the call
- **vertexCount**: Number of vertices in the array
- **transform**: `b2WorldTransform` containing position and rotation [include/box2d/types.h:270]()
- **radius**: Corner radius for rounded shapes or circle radius
- **color**: Color encoded as `b2HexColor` (hexadecimal integer) [include/box2d/types.h:270]()
- **p, p1, p2**: World space positions using `b2Pos` (may be double precision) [include/box2d/types.h:276]()
- **size**: Point size for rendering
- **s**: Null-terminated string for text rendering
- **context**: User-defined context pointer from `b2DebugDraw.context`

**Sources:** [include/box2d/types.h:270-294]()

## Default Implementation

Box2D provides a default debug draw structure with empty callback functions. This allows users to initialize debug draw and selectively implement only the callbacks they need.

```mermaid
graph LR
    DefaultDebugDraw["b2DefaultDebugDraw()"]
    EmptyCallbacks["Empty Callback<br/>Functions"]
    DefaultFlags["Default Flag<br/>Values"]
    
    DefaultDebugDraw --> EmptyCallbacks
    DefaultDebugDraw --> DefaultFlags
    
    EmptyCallbacks --> EmptyPoly["b2DrawPolygonFcn"]
    EmptyCallbacks --> EmptySolidPoly["b2DrawSolidPolygonFcn"]
    EmptyCallbacks --> EmptyCircle["b2DrawCircleFcn"]
```

**Title:** Default Debug Draw Initialization

**Sources:** [include/box2d/types.h:337]()

## Usage Pattern

### Basic Setup

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Setup as "Setup Phase"
    participant Draw as "Draw Phase"
    participant Box2D as "b2World_Draw"
    
    App->>Setup: Create b2DebugDraw
    Setup->>Setup: Assign callback functions
    Setup->>Setup: Set visualization flags
    Setup->>Setup: Set context pointer
    
    App->>Draw: Each frame
    Draw->>Box2D: b2World_Draw(worldId, &debugDraw)
    Box2D->>App: Call drawing callbacks
    Box2D->>App: Return when complete
```

**Title:** Debug Draw Usage Sequence

### Initialization Steps

1. **Create Debug Draw Structure**: Start with `b2DefaultDebugDraw()` [include/box2d/types.h:337]()
2. **Assign Callbacks**: Set function pointers for each drawing primitive [samples/sample.cpp:152-161]()
3. **Configure Flags**: Enable desired visualization features (e.g., `drawShapes`, `drawJoints`) [samples/sample.cpp:66-67]()
4. **Set Context**: Provide user data pointer (usually to a rendering context) [samples/sample.cpp:163]()
5. **Call b2World_Draw**: Invoke once per frame during rendering [include/box2d/box2d.h:603]()

**Sources:** [samples/sample.cpp:151-163](), [include/box2d/box2d.h:603-604]()

### Example Initialization

The Box2D samples demonstrate a complete debug draw setup:

```mermaid
graph TB
    SampleContext["SampleContext"]
    DebugDrawSetup["Debug Draw Setup"]
    
    DebugDrawSetup --> AssignCallbacks["Assign Callbacks<br/>DrawPolygonFcn, etc."]
    DebugDrawSetup --> SetFlags["Set Default Flags<br/>drawShapes = true"]
    DebugDrawSetup --> SetContext["Set Context<br/>context = this"]
    
    AssignCallbacks --> DrawPolygonFcn["DrawPolygonFcn"]
    AssignCallbacks --> DrawSolidPolygonFcn["DrawSolidPolygonFcn"]
    AssignCallbacks --> DrawCircleFcn["DrawCircleFcn"]
    AssignCallbacks --> DrawSolidCircleFcn["DrawSolidCircleFcn"]
    AssignCallbacks --> DrawSolidCapsuleFcn["DrawSolidCapsuleFcn"]
    AssignCallbacks --> DrawLineFcn["DrawLineFcn"]
    AssignCallbacks --> DrawTransformFcn["DrawTransformFcn"]
    AssignCallbacks --> DrawPointFcn["DrawPointFcn"]
    AssignCallbacks --> DrawStringFcn["DrawStringFcn"]
    
    SampleContext --> DebugDrawSetup
```

**Title:** Sample Application Debug Draw Setup

**Sources:** [samples/sample.cpp:151-163]()

## Visualization Features

### Shape Rendering

When `drawShapes` is enabled, Box2D renders all active shapes using their appropriate geometry:

| Shape Type | Drawing Function | Description |
|------------|-----------------|-------------|
| Circle | `DrawSolidCircleFcn` | Filled circle with orientation |
| Capsule | `DrawSolidCapsuleFcn` | Filled capsule between two points |
| Polygon | `DrawSolidPolygonFcn` | Filled polygon with rounded corners |
| Segment | `DrawLineFcn` | Line segment |

**Sources:** [include/box2d/types.h:273-285](), [include/box2d/types.h:306]()

### Joint Visualization

When `drawJoints` is enabled, Box2D renders joint connections between bodies. The `drawJointExtras` flag controls whether additional information (limits, anchors) is displayed.

**Sources:** [include/box2d/types.h:309-312]()

### Contact Information

Multiple flags control contact visualization:

| Flag | Visualization |
|------|--------------|
| `drawContacts` | Contact points as small circles |
| `drawContactNormals` | Normal vectors at contact points |
| `drawContactImpulses` | Magnitude of normal impulse as line length |
| `drawFrictionImpulses` | Magnitude of tangent impulse as line length |

**Sources:** [include/box2d/types.h:321-333]()

### Advanced Features

- **drawAABBs**: Shows axis-aligned bounding boxes for broad-phase collision detection [include/box2d/types.h:315]()
- **drawMass**: Displays center of mass indicators [include/box2d/types.h:318]()
- **drawGraphColors**: Colors shapes based on constraint graph coloring used for parallel solving [include/box2d/types.h:324]()
- **useDrawingBounds / drawingBounds**: Enables spatial culling to only draw objects within a specific area (e.g., the camera view) [include/box2d/types.h:339-342]()

## Sample Implementation Reference

The Box2D samples provide a complete reference implementation using OpenGL. The `SampleContext` acts as the bridge between Box2D and the `Draw` utility module.

```mermaid
graph TB
    subgraph SampleApp["Sample Application"]
        SampleContext["SampleContext<br/>samples/sample.h"]
        DebugDrawCallbacks["Debug Draw Callbacks<br/>samples/sample.cpp"]
    end
    
    subgraph RenderingLayer["Rendering Layer"]
        DrawModule["draw.h/draw.c<br/>OpenGL primitives"]
        GLPrimitives["OpenGL Calls<br/>glad/glfw"]
    end
    
    subgraph Box2DEngine["Box2D Engine"]
        WorldDraw["b2World_Draw<br/>include/box2d/box2d.h"]
    end
    
    SampleContext --> DebugDrawCallbacks
    DebugDrawCallbacks --> DrawModule
    DrawModule --> GLPrimitives
    
    WorldDraw --> DebugDrawCallbacks
    
    style SampleApp fill:#e8f4f8
    style RenderingLayer fill:#fff4e6
    style Box2DEngine fill:#f0f8e8
```

**Title:** Sample Application Debug Draw Architecture

The callback functions in the samples extract the `SampleContext` from the context pointer and forward calls to the rendering layer:

| Sample Callback | Implementation | Target Function |
|----------------|----------------|-----------------|
| `DrawPolygonFcn` | `samples/sample.cpp:85-89` | `DrawPolygon` |
| `DrawSolidPolygonFcn` | `samples/sample.cpp:91-96` | `DrawSolidPolygon` |
| `DrawCircleFcn` | `samples/sample.cpp:98-102` | `DrawCircle` |
| `DrawSolidCircleFcn` | `samples/sample.cpp:104-108` | `DrawSolidCircle` |
| `DrawSolidCapsuleFcn` | `samples/sample.cpp:110-114` | `DrawCapsule` |
| `DrawLineFcn` | `samples/sample.cpp:116-120` | `DrawLine` |
| `DrawTransformFcn` | `samples/sample.cpp:122-126` | `DrawTransform` |
| `DrawPointFcn` | `samples/sample.cpp:128-132` | `DrawPoint` |
| `DrawStringFcn` | `samples/sample.cpp:134-138` | `DrawString` |
| `DrawBoundsFcn` | `samples/sample.cpp:140-144` | `DrawBounds` |

**Sources:** [samples/sample.cpp:85-144](), [samples/draw.h:42-52]()

## Performance Considerations

Debug visualization can be expensive. Box2D provides spatial culling to mitigate this:

1. **Culling Bounds**: Use `useDrawingBounds` with `drawingBounds` to only draw objects within a specific area (e.g., the camera view) [include/box2d/types.h:339-342]().
2. **Selective Flags**: Disable high-overhead visuals like `drawAABBs` or `drawFrictionImpulses` when not needed.
3. **Double Precision**: In large world mode, the `b2Pos` type in callbacks allows for accurate rendering far from the origin by providing double-precision coordinates [samples/draw.c:85-86]().

**Sources:** [include/box2d/types.h:339-342](), [samples/draw.c:104-108]()

---

# Page: Recording and Replay

# Recording and Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/recording.md
- samples/sample_determinism.cpp
- samples/sample_replay.cpp
- src/recording.c
- src/recording.h
- src/recording_ops.inl
- src/replay.c
- src/snapshot.c
- test/test_recording.c

</details>



The Box2D recording system provides a mechanism for capturing a physics simulation into a memory buffer and replaying it later with exact reproduction. This system is primarily designed for debugging, allowing developers to record a session, save it to a `.b2rec` file, and then inspect the state in the Samples application.

A recording consists of an initial **world snapshot** followed by a sequential log of every world-mutating API call. Replaying this log re-executes those calls against a restored world, ensuring deterministic results regardless of the thread count used during playback [docs/recording.md:3-6]().

## System Architecture

The recording system is built on an X-macro based manifest that defines every recordable operation and its arguments. This ensures that the serialization (writing) and deserialization (reading) logic stay perfectly synchronized.

### Code Entity Map
The following diagram maps the high-level system concepts to their specific code implementations.

| System Component | Code Entity | Description |
| :--- | :--- | :--- |
| **Recording Buffer** | `b2Recording` | Opaque handle managing a `b2RecBuffer` for capturing API calls [src/recording.h:80-90](). |
| **Replay Engine** | `b2Replay` | Drives the incremental playback of a recording, managing keyframes for seeking [src/replay.h:97-146](). |
| **Op Manifest** | `recording_ops.inl` | The master list of all recordable API functions and their argument tags [src/recording_ops.inl:1-20](). |
| **Reader State** | `b2RecReader` | Cursor and context passed through dispatch functions during replay [src/replay.h:57-79](). |
| **File Header** | `b2RecHeader` | 32-byte fixed header defining versioning and world scales [src/recording.h:51-64](). |

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Recording Phase"
        A["b2World_StartRecording"] --> B["b2World_GetSnapshot"]
        B --> C["b2RecBuffer (Snapshot Blob)"]
        D["API Calls (e.g. b2Body_ApplyForce)"] -- "B2_REC_OP" --> E["b2RecBuffer (Op Stream)"]
    end

    subgraph "Storage"
        C & E --> F[".b2rec File / Memory Buffer"]
    end

    subgraph "Replay Phase"
        F --> G["b2CreateReplay"]
        G --> H["b2World_Restore (Frame 0)"]
        I["b2Replay_StepFrame"] --> J["b2RecReader Dispatch"]
        J --> K["Internal API Calls"]
        K --> L["StateHash Validation"]
    end
```
**Sources:** [docs/recording.md:20-60](), [src/replay.h:97-113](), [src/recording.c:21-55]()

## Recording Process

To record a session, a `b2Recording` object is created and attached to a world.

1.  **Creation:** `b2CreateRecording` allocates the management structure and an initial growable buffer [docs/recording.md:28]().
2.  **Attachment:** `b2World_StartRecording` captures a full world snapshot and writes it to the buffer. From this point, the world's internal pointers are updated to log every mutating call [docs/recording.md:29-34]().
3.  **Operation Logging:** Every recordable function (like `b2CreateBody` or `b2World_Step`) uses the `B2_REC` macro to serialize its arguments into the `b2RecBuffer` [src/recording_ops.inl:44-46]().
4.  **Finalization:** `b2World_StopRecording` or `b2DestroyWorld` detaches the recording. The user then saves the bytes using `b2Recording_SaveToFile` [docs/recording.md:44-53]().

**Sources:** [src/recording.c:929](), [src/recording.h:80-90](), [docs/recording.md:20-59]()

## Replay and Validation

Replay can be performed headlessly for validation or incrementally for visualization.

### b2Replay
The `b2Replay` is the primary interface for interactive playback. It maintains a private copy of the recording data and manages a "replay world" [src/replay.h:97-103]().

*   **StepFrame:** `b2Replay_StepFrame` reads the operation stream until it encounters a `Step` opcode, executing all preceding mutations [src/replay.h:93-97]().
*   **Keyframes:** To support fast seeking and backward scrubbing, the player captures `b2RecKeyframe` objects. These are full world snapshots stored in a ring buffer [src/replay.h:83-94](). The spacing of keyframes is controlled by a memory budget; spacing doubles when the budget is exceeded [src/replay.c:20-24]().
*   **Divergence Check:** Each step in the recording includes a `StateHash`. During replay, the player calculates the hash of the current world and compares it. If they differ, `b2Replay_HasDiverged` returns true [docs/recording.md:105-108]().

### Headless Validation
`b2ValidateReplay` provides a high-performance way to verify determinism. It re-runs the entire recording in a single pass without keyframing or visualization overhead [docs/recording.md:69-71]().

**Sources:** [src/replay.h:97-146](), [src/replay.c:20-25](), [docs/recording.md:60-108]()

## World Snapshots

The recording system relies on the `b2World_GetSnapshot` and `b2World_Restore` APIs. A snapshot is a serialized image of the simulation state, including:
*   Bodies, shapes, and joints.
*   Contact manifolds and warm-starting impulses.
*   Island and sleep partitions.
*   Broad-phase dynamic trees.
*   ID pool states [docs/recording.md:111-115]().

Snapshots do **not** capture host-side wiring such as task system callbacks or user data pointers [docs/recording.md:114-116]().

The `b2ComputeLayoutHash` function generates a hash based on the sizes of critical internal data structures, ensuring that snapshots are only restored into compatible engine builds [src/snapshot.c:44-79](). This hash is stored in the `b2SnapHeader` [src/snapshot.c:82-88]().

```mermaid
graph TD
    A[b2World_GetSnapshot] --> B{Serialize World State};
    B --> C[b2SnapHeader];
    B --> D[Body Data];
    B --> E[Shape Data];
    B --> F[Joint Data];
    B --> G[Contact Data];
    B --> H[Island Data];
    B --> I[Broad-Phase Data];
    B --> J[ID Pool Data];
    C & D & E & F & G & H & I & J --> K[Snapshot Image (uint8_t array)];

    L[b2World_Restore] --> M{Deserialize World State};
    K --> M;
    M --> N[Update Existing b2World];
    N --> O[Preserve b2WorldId and existing IDs];

    P[b2CreateWorldFromSnapshot] --> Q{Deserialize World State};
    K --> Q;
    Q --> R[Create New b2World];
    R --> S[Assign New b2WorldId];
```
**Sources:** [src/snapshot.c:1-20](), [docs/recording.md:109-135](), [src/snapshot.c:44-88]()

## File Format (.b2rec)

The `.b2rec` file format is a binary stream designed for fast sequential reading.

| Offset | Type | Name | Description |
| :--- | :--- | :--- | :--- |
| 0 | `uint32_t` | `magic` | 'B2RC' (0x43523242) [src/recording.h:43-53](). |
| 4 | `uint16_t` | `versionMajor` | Current version is 3 [src/recording.h:47-54](). |
| 6 | `uint16_t` | `versionMinor` | Current version is 13 (shape queries not recorded) [src/recording.h:48-55](). |
| 8 | `uint32_t` | `reserved2` | Reserved for future use [src/recording.h:59](). |
| 12 | `float` | `lengthScale` | The world length scale at recording time [src/recording.h:57](). |
| 16 | `uint8_t` | `reserved3` | Reserved for future use [src/recording.h:61](). |
| 17 | `uint8_t` | `pointerWidth` | `sizeof(void*)`, used to gate POD-def `memcpy` [src/recording.h:62](). |
| 18 | `uint8_t` | `bigEndian` | 0 on all supported targets [src/recording.h:63](). |
| 19 | `uint8_t` | `validationEnabled` | 1 if built with validation, for diagnostics on layout mismatch [src/recording.h:64](). |
| 20 | `uint32_t` | `reserved1` | Reserved for future use [src/recording.h:65](). |
| 24 | `uint64_t` | `snapshotSize` | Bytes of the initial world snapshot [src/recording.h:66](). |
| 32 | `blob` | `snapshot` | The serialized world state. |
| 32+S | `stream` | `ops` | Sequential opcodes and arguments. |

**Sources:** [src/recording.h:51-67](), [src/recording.c:929]()

## Samples App Replay Viewer

The Samples application includes a dedicated `ReplayViewer` class to visualize `.b2rec` files [samples/sample_replay.cpp:125-126]().

*   **Timeline Scrubber:** Uses the keyframe system to allow instant seeking across the recording duration [samples/sample_replay.cpp:139-144]().
*   **Query Visualization:** Recorded spatial queries (RayCasts, Overlaps) are stored in `b2RecDrawQuery` structures and rendered during playback to debug AI or game logic [src/replay.h:39-54](). The `RecordingTest` unit test issues all 9 spatial query types to ensure they are correctly recorded and replayed [test/test_recording.c:96-141]().
*   **Inspector:** Provides readouts for body types, shape properties, and joint configurations for the currently replayed frame [samples/sample_replay.cpp:18-73]().
*   **Determinism Sample:** The `FallingHinges` and `Rollback` samples demonstrate the determinism of the engine and the snapshot/restore functionality, which is foundational to recording and replay [samples/sample_determinism.cpp:23-101](), [samples/sample_determinism.cpp:108-249](). The `Rollback` sample specifically uses snapshots to verify that resimulating from a rollback point yields the same results as the original run [samples/sample_determinism.cpp:108-112]().

**Sources:** [samples/sample_replay.cpp:125-251](), [src/replay.h:39-54](), [samples/sample_determinism.cpp:23-101](), [samples/sample_determinism.cpp:108-249](), [test/test_recording.c:96-141]()

---

# Page: Large Worlds and Double Precision

# Large Worlds and Double Precision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- benchmark/amd7950x_float/joint_grid.csv
- benchmark/amd7950x_float/large_pyramid.csv
- benchmark/amd7950x_float/many_pyramids.csv
- benchmark/amd7950x_float/smash.csv
- benchmark/amd7950x_float/tumbler.csv
- include/box2d/math_types.h
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c

</details>



Box2D v3.1 introduces support for large-scale simulation worlds through a configurable precision model. This allows developers to simulate environments that span thousands of kilometers without the jitter and instability typically caused by floating-point precision loss far from the world origin.

## The BOX2D_DOUBLE_PRECISION Option

The precision mode is controlled at compile-time via the `BOX2D_DOUBLE_PRECISION` CMake option [CMakeLists.txt:66-66](). When enabled, this flag changes the underlying representation of world positions and transforms while maintaining single-precision floats for velocities, shapes, and local calculations to preserve performance.

### Build Configuration
To enable double precision, the `BOX2D_DOUBLE_PRECISION` definition must be provided to both the Box2D library and any application linking against it to ensure ABI compatibility [src/CMakeLists.txt:149-153]().

| Feature | Single Precision (Default) | Double Precision (`ON`) |
| :--- | :--- | :--- |
| **`b2Pos`** | `b2Vec2` (float) | `struct { double x, y; }` |
| **`b2WorldTransform`** | `b2Transform` (float) | `struct { b2Pos p; b2Rot q; }` |
| **Determinism** | Standard float | Double-based (different hash) |

**Sources:** [CMakeLists.txt:66-66](), [src/CMakeLists.txt:149-153](), [include/box2d/math_types.h:44-69]()

---

## Data Architecture and Type Flow

Box2D uses a "split precision" architecture. While absolute world positions require high precision to avoid "ghost" collisions and jitter, relative quantities like velocity, shape dimensions, and local manifolds do not.

### The `b2Pos` Type
The core of large world support is the `b2Pos` type. In standard mode, it is a typedef for `b2Vec2`. In double precision mode, it is defined as a structure containing two `double` members [include/box2d/math_types.h:48-51]().

### The `b2WorldTransform` Type
This structure represents the absolute position and orientation of a body in the world. Even in double precision mode, the rotation component `b2Rot` remains single-precision because rotation is periodic and does not suffer from magnitude-based precision loss [include/box2d/math_types.h:55-59]().

### Precision Boundary Diagram
The following diagram illustrates how data flows between the high-precision world space and the single-precision simulation solver.

**Precision Data Flow**
```mermaid
graph TD
    subgraph "World Space (Double Precision)"
        A["b2BodyDef.position (b2Pos)"] --> B["b2BodySim.p (b2Pos)"]
        B --> C["b2World_RayCast (b2RayResult.point)"]
    end

    subgraph "Solver Space (Single Precision)"
        B -- "Relative Offset" --> D["Narrow Phase Collision"]
        E["b2Vec2 (Velocity)"] --> F["Constraint Solver"]
        G["b2Shape (Local Space)"] --> D
    end

    F -- "Integrated Velocity" --> B
    D -- "Impulse" --> F
```
**Sources:** [include/box2d/math_types.h:44-69]()

---

## Implementation Details

### API Usage
When `BOX2D_DOUBLE_PRECISION` is active, the public API structures are updated to use `b2Pos`. This affects body creation and spatial queries:

*   **Body Creation**: The `b2BodyDef` structure uses `b2Pos` for the initial position.
*   **Ray Casting**: Results returned in `b2RayResult` provide the hit point as a `b2Pos`.
*   **Mass Properties**: While the position is double, the `b2MassData` remains float-based as it describes local-space properties.

### Validation and Math
Box2D provides specific validation functions that adapt to the precision mode. `b2IsValidPosition()` and `b2IsValidWorldTransform()` check for NaN or infinity based on the compiled precision.

**Entity Mapping: Math Types to Precision**
```mermaid
classDiagram
    class b2Vec2 {
        +float x
        +float y
    }
    class b2Pos {
        +double x
        +double y
    }
    class b2WorldTransform {
        +b2Pos p
        +b2Rot q
    }
    class b2Rot {
        +float s
        +float c
    }
    
    b2WorldTransform *-- b2Pos : "Translation"
    b2WorldTransform *-- b2Rot : "Rotation (Always Float)"
    b2Pos ..> b2Vec2 : "Typedef if Double=OFF"
```
**Sources:** [include/box2d/math_types.h:14-69]()

---

## Performance and Determinism

### Performance Trade-offs
Using double precision involves several performance considerations:
1.  **Memory Bandwidth**: `b2Pos` occupies 16 bytes compared to `b2Vec2`'s 8 bytes. This increases the memory footprint of `b2BodySim` and `b2Contact` structures, potentially increasing cache misses. For example, `b2ContactConstraintPoint` [src/contact_solver.c:137-142]() and `b2ContactConstraint` [src/contact_solver.c:68-79]() store `b2Vec2` for anchors and normals, which would be affected if these were `b2Pos`.
2.  **SIMD Limitations**: Many SIMD optimizations (SSE/AVX) are tuned for 32-bit floats. While double precision SIMD exists, it processes half the elements per register compared to single precision.
3.  **CPU Cycles**: Double precision arithmetic can be slower on certain architectures, though this is often negligible compared to the memory overhead on modern desktop CPUs.

### Determinism
Box2D remains deterministic in double precision mode. However, because the solver and integration logic use different bit-widths, the simulation results will diverge from a single-precision simulation even with identical inputs. The unit tests verify this by maintaining separate expected hashes for double precision runs.

| Metric | Single Precision | Double Precision |
| :--- | :--- | :--- |
| **Determinism Hash** | `0x006F0F5E` | `0xF7C3082A` |
| **Sleep Step (Test)** | `294` | `313` |

**Sources:** [CMakeLists.txt:66-66]()

---

## Testing and Validation
The codebase includes specific tests to ensure large world stability:
*   **`test_large_world.c`**: Validates that bodies placed at extreme coordinates (e.g., 100,000 meters from origin) behave correctly.
*   **`test_determinism.c`**: Ensures that multithreaded execution produces identical results in double precision mode.
*   **CI Pipeline**: GitHub Actions are configured to run the test suite in both `ubuntu-gcc-double` and `windows-double` configurations to prevent regression [.github/workflows/build.yml:69-76]().

**Sources:** [.github/workflows/build.yml:69-76]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- build.zig
- build.zig.zon
- include/box2d/base.h
- include/box2d/box2d.h
- include/box2d/collision.h
- shared/benchmarks.c
- src/body.c
- src/body.h
- src/core.h
- src/distance_joint.c
- src/dynamic_tree.c
- src/joint.c
- src/prismatic_joint.c
- src/revolute_joint.c
- src/solver_set.c
- src/wheel_joint.c

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the Box2D codebase. It serves as a reference for engineers to map physical concepts to their programmatic implementations.

## Core Simulation Terms

### World
The `b2World` is the primary container for a physics simulation. It manages the lifecycle of bodies, joints, and contacts, and coordinates the multithreaded simulation steps.
*   **Implementation**: Defined as `b2World` in `src/physics_world.h`.
*   **API**: Created via `b2CreateWorld()` [include/box2d/box2d.h:37-37]() and stepped via `b2World_Step()` [include/box2d/box2d.h:51-51]().

### Body
A rigid body representing an object in the simulation. Box2D uses a split architecture for bodies to optimize memory access and multithreading.
*   **b2Body**: Organizational data (names, user data, linked lists of joints/contacts) [src/body.h:69-125]().
*   **b2BodySim**: Simulation data used for integration (mass, inertia, force, damping) [src/body.h:175-209]().
*   **b2BodyState**: Fast-access state for the solver (velocities, delta positions) [src/body.h:153-169]().

### Solver Set
A mechanism to group bodies based on their simulation state to minimize work during a time step.
*   **Awake Set**: Bodies currently being simulated.
*   **Static Set**: Bodies with zero mass that do not move.
*   **Disabled Set**: Bodies removed from simulation.
*   **Sleeping Sets**: Groups of bodies that have come to rest and are stored in separate sets to avoid processing.
*   **Code Pointer**: `b2SolverSet` in `src/solver_set.h`. `b2WakeSolverSet` [src/solver_set.c:35-177]() demonstrates the movement of bodies and contacts between sets.

### Island
A group of bodies that are connected via contacts or joints. Box2D performs "Island based sleep," meaning an entire island sleeps or wakes as a single unit [README.md:31-31]().
*   **Code Pointer**: `b2Island` in `src/island.h`. `b2TrySleepIsland` [src/solver_set.c:181-200]() manages the sleeping process for islands.

Sources: [include/box2d/box2d.h:37-37](), [include/box2d/box2d.h:51-51](), [src/body.h:69-125](), [src/body.h:153-169](), [src/body.h:175-209](), [src/solver_set.c:35-177](), [src/solver_set.c:181-200](), [README.md:31-31]()

## Collision Terms

### Broad-phase
The first stage of collision detection that quickly identifies pairs of shapes that *might* be colliding using Axis-Aligned Bounding Boxes (AABBs).
*   **Implementation**: Uses a `b2DynamicTree` [src/dynamic_tree.c:65-109]().

### Narrow-phase
The second stage of collision detection that performs exact geometric tests between shape pairs (e.g., Circle vs. Polygon) to generate contact points.
*   **Code Pointer**: `src/contact_solver.h`. `b2PrepareContacts_Overflow` [src/contact_solver.c:25-186]() is an example of contact preparation.

### TOI (Time of Impact)
A calculation used in Continuous Collision Detection (CCD) to determine the exact moment two fast-moving objects collide, preventing "tunneling" (passing through each other) [README.md:19-19]().
*   **Code Pointer**: `b2TimeOfImpact` in `include/box2d/collision.h`.

### Shape Proxy
A simplified representation of a shape (point cloud and radius) used by the GJK algorithm for distance and collision queries [include/box2d/collision.h:43-53]().

Sources: [src/dynamic_tree.c:65-109](), [src/contact_solver.c:25-186](), [include/box2d/collision.h:43-53](), [README.md:19-19]()

## Constraint and Solver Terms

### Soft Step
The specific numerical integrator used in Box2D v3. It provides high stability for stacks and joints by treating constraints as having some "softness" or springiness.

### Warm Starting
A technique where the impulses calculated in the previous time step are used as an initial guess for the current step, significantly improving stability and convergence speed. `b2WarmStartContacts_Overflow` [src/contact_solver.c:188-210]() is an example of warm starting for contacts.

### Joint
A constraint that limits the degrees of freedom between two bodies [README.md:32-32]().
*   **Revolute**: A hinge joint.
*   **Prismatic**: A slider joint.
*   **Distance**: Maintains a fixed distance between two points.
*   **Code Pointer**: `b2JointSim` in `src/joint.h`.

Sources: [src/contact_solver.c:188-210](), [README.md:32-32]()

## System and Infrastructure

### SIMD (Single Instruction, Multiple Data)
Hardware acceleration used to perform the same math operation on multiple pieces of data simultaneously. Box2D supports SSE2, AVX2, and NEON [README.md:188-190]().
*   **Configuration**: Defined in `src/core.h` [src/core.h:50-75]().

### Task System
The interface Box2D uses to offload simulation work to worker threads. It is designed to be integrated with engine-level task managers (like enkiTS).
*   **Callbacks**: `b2EnqueueTaskCallback` and `b2FinishTaskCallback` [include/box2d/types.h:27-31]().

Sources: [src/core.h:50-75](), [include/box2d/types.h:27-31](), [README.md:188-190]()

---

## Architectural Mapping: Concepts to Entities

### Data Flow: Simulation Step
The following diagram maps the high-level "Step" concept to the specific internal tasks and data structures.

Title: World Step Execution Flow
```mermaid
graph TD
    subgraph "Public API"
        A["b2World_Step()"]
    end

    subgraph "Internal Tasks (src/solver.c)"
        B["b2IntegrateVelocitiesTask"]
        C["Constraint Solving (Sub-stepping)"]
        D["b2IntegratePositionsTask"]
    end

    subgraph "Data Entities"
        E["b2BodySim (Mass/Force)"]
        F["b2BodyState (Velocity/DeltaPos)"]
        G["b2SolverSet (Awake/Static)"]
    end

    A --> B
    B --> C
    C --> D
    
    B -.->|"Reads/Writes"| F
    B -.->|"Reads"| E
    D -.->|"Writes"| F
    G -.->|"Organizes"| E
```
Sources: [include/box2d/box2d.h:51-51](), [src/contact_solver.c:25-186](), [src/contact_solver.c:188-210](), [src/body.h:153-209]()

### Entity Mapping: Bodies and Shapes
The relationship between organizational handles and simulation-ready data.

Title: Body and Shape Entity Relationships
```mermaid
graph BT
    subgraph "User Space (Handles)"
        ID_B["b2BodyId"]
        ID_S["b2ShapeId"]
    end

    subgraph "Code Entity Space (Internal)"
        B["b2Body (Organizational)"]
        BSim["b2BodySim (Physics)"]
        BState["b2BodyState (Solver)"]
        S["b2Shape"]
    end

    ID_B -->|"Indexes into"| B
    ID_S -->|"Indexes into"| S
    B -->|"Owns"| S
    B -.->|"Maps to localIndex in"| BSim
    B -.->|"Maps to localIndex in"| BState
    BSim -->|"References"| B
```
Sources: [src/body.h:69-125](), [src/body.h:153-169](), [src/body.h:175-209]()

## Domain Jargon Table

| Term | Context | Definition | Code Reference |
| :--- | :--- | :--- | :--- |
| **GJK** | Collision | Gilbert-Johnson-Keerthi algorithm; used for distance between convex shapes. | `b2ShapeDistance` |
| **Hertz** | Constraints | Frequency of a spring/soft constraint; higher means stiffer. | `b2WorldDef.contactHertz` [include/box2d/types.h:95-95]() |
| **Impulse** | Solver | The change in momentum applied by the solver to satisfy constraints. | `motorImpulse`, `linearImpulse` |
| **Bullet** | Body | A dynamic body that performs CCD against all other bodies to prevent tunneling. | `b2_isBullet` [src/body.h:29-29]() |
| **Ghost Vertex** | Shapes | Vertices at the start/end of a chain segment used to prevent "ghost collisions" on internal edges. | `b2ChainSegment.ghost1` [include/box2d/collision.h:188-188]() |
| **Cookie** | Validation | A secret constant used to verify that definition structures were properly initialized. | `B2_SECRET_COOKIE` [src/core.h:122-122]() |

Sources: [include/box2d/types.h:95-95](), [src/body.h:29-29](), [include/box2d/collision.h:188-188](), [src/core.h:122-122]()