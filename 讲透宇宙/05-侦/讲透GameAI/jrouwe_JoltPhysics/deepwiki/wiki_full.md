# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build/CMakeLists.txt
- Build/README.md
- Docs/APIChanges.md
- Docs/Architecture.md
- Docs/PerformanceTest.md
- Docs/ProjectsUsingJolt.md
- Docs/ReleaseNotes.md
- Docs/Samples.md
- Doxyfile
- HelloWorld/HelloWorld.cmake
- HelloWorld/HelloWorld.cpp
- Jolt/Core/Core.h
- Jolt/Core/Factory.cpp
- Jolt/Core/Factory.h
- Jolt/Jolt.cmake
- Jolt/Physics/Hair/RegisterHair.cpp
- Jolt/Physics/Hair/RegisterHair.h
- Jolt/RegisterTypes.cpp
- Jolt/RegisterTypes.h
- Jolt/Skeleton/SkeletalAnimation.cpp
- Jolt/Skeleton/SkeletalAnimation.h
- README.md
- Samples/Tests/Hair/HairTest.cpp
- UnitTests/UnitTests.cmake
- doxygen-awesome.css
- run_doxygen.bat

</details>



This page introduces the Jolt Physics library, its design philosophy, core capabilities, and high-level architecture. For detailed information about specific subsystems, see [Core Architecture](#2), [Specialized Physics Systems](#3), [Integration and Usage](#4), [Tools and Testing](#5), [Building and Configuration](#6), and [Advanced Topics](#7).

## What is Jolt Physics?

Jolt Physics is a multi-core friendly rigid body physics and collision detection library designed for games and VR applications. It emphasizes concurrent access to physics data, deterministic simulation, and high performance through SIMD optimization and parallel constraint solving. It is notably used in high-profile titles such as *Horizon Forbidden West* and *Death Stranding 2: On the Beach* [README.md:10-13]().

The library is written in C++17 [Jolt/Jolt.cmake:2]() without RTTI or exceptions by default [Build/CMakeLists.txt:44-49](), and supports numerous platforms including Windows, Linux, macOS, iOS, Android, and WebAssembly [README.md:101-109]().

**Sources:** [README.md:8-13](), [README.md:120-125](), [Docs/Architecture.md:1-11](), [Jolt/Jolt.cmake:1-5]()

## Design Philosophy

Jolt was created to address specific issues with existing physics engines:

### Concurrent Access Outside Simulation

The library emphasizes accessing physics data from multiple threads outside the main simulation update:

- **Batch operations** can prepare bodies on background threads using `BodyInterface::AddBodiesPrepare` without locking or affecting the simulation [Docs/Architecture.md:37-44]().
- **Collision queries** can run parallel to adding/removing/updating bodies with consistent before-or-after state visibility [README.md:27]().
- **Long-running processes** like navigation mesh generation can be spread across multiple frames through coarse broad phase checks followed by background narrow phase queries [README.md:28]().

### Intentional Wake-Up Control

Bodies do not automatically wake up when created, and neighboring bodies are not automatically woken when bodies are removed. This prevents accidental performance problems during content streaming [README.md:29]().

### Deterministic Simulation

The simulation runs deterministically when configured with `CROSS_PLATFORM_DETERMINISTIC` [Build/CMakeLists.txt:21](). Inputs to the simulation can be replicated to remote clients to reproduce the same results [README.md:30]().

**Sources:** [README.md:23-31](), [Docs/Architecture.md:23-29](), [Build/CMakeLists.txt:20-22]()

## Key Capabilities

```mermaid
graph TB
    subgraph "Core Simulation"
        RigidBodies["Rigid Body Simulation<br/>Body, MotionProperties"]
        Shapes["12+ Shape Types<br/>Sphere, Box, Convex, Mesh, etc."]
        Collision["Collision Detection<br/>BroadPhase, NarrowPhase"]
        Constraints["Constraint System<br/>ContactConstraint, User Constraints"]
    end
    
    subgraph "Advanced Features"
        Characters["Character Controllers<br/>Character, CharacterVirtual"]
        Vehicles["Vehicle Physics<br/>WheeledVehicle, TrackedVehicle"]
        SoftBodies["Soft Bodies<br/>SoftBodyMotionProperties"]
        Ragdolls["Ragdolls<br/>Skeleton mapping, Motors"]
        Hair["GPU Hair Simulation<br/>Cosserat Rods"]
    end
    
    subgraph "Performance"
        MultiCore["Multi-Core Scaling<br/>JobSystem, IslandBuilder"]
        SIMD["SIMD Optimizations<br/>SSE/AVX/NEON/RVV"]
        Determinism["Cross-Platform Determinism<br/>JPH_CROSS_PLATFORM_DETERMINISTIC"]
    end
    
    RigidBodies --> Collision
    Shapes --> Collision
    Collision --> Constraints
    Constraints --> MultiCore
    
    RigidBodies --> Characters
    RigidBodies --> Vehicles
    RigidBodies --> SoftBodies
    RigidBodies --> Ragdolls
    
    MultiCore --> SIMD
    SIMD --> Determinism
```

**Diagram: Jolt Physics Capability Map**

### Rigid Body Simulation

The library simulates rigid bodies with various motion types defined in `EMotionType` [Docs/Architecture.md:20-22]():
- **Static**: Not moving or simulating [Docs/Architecture.md:20]().
- **Dynamic**: Moved by forces [Docs/Architecture.md:21]().
- **Kinematic**: Moved by velocities only [Docs/Architecture.md:22]().

Dynamic bodies use `MotionProperties` to store mass, inertia, and velocity [Docs/Architecture.md:24]().

### Shape System

Jolt provides 12+ collision shape types [Docs/Architecture.md:92-119]():

| Shape Type | Class | Use Case |
|------------|-------|----------|
| Sphere | `SphereShape` | Simplest, fastest [Docs/Architecture.md:92]() |
| Box | `BoxShape` | Common primitive [Docs/Architecture.md:93]() |
| Capsule | `CapsuleShape` | Character collision [Docs/Architecture.md:94]() |
| Convex Hull | `ConvexHullShape` | Arbitrary convex objects [Docs/Architecture.md:104]() |
| Mesh | `MeshShape` | Static geometry up to 110M triangles [Docs/APIChanges.md:34]() |
| Height Field | `HeightFieldShape` | Terrain [Docs/Architecture.md:106]() |
| Compound | `StaticCompoundShape`, `MutableCompoundShape` | Complex objects [Docs/Architecture.md:107-108]() |

### Specialized Systems

- **Character Controllers**: Supports `Character` (rigid body-backed) and `CharacterVirtual` (collision-query-backed) [README.md:72-74]().
- **Soft Bodies**: Simulates cloth and soft objects using edge, bend, and volume constraints [README.md:79-88]().
- **Vehicles**: Includes `WheeledVehicleController`, `TrackedVehicleController`, and `MotorcycleController` [README.md:75-78]().
- **GPU Hair**: Strand-based simulation using Cosserat rods running on DX12, Vulkan, or Metal via the `ComputeSystem` interface [Docs/ReleaseNotes.md:9-17]().

**Sources:** [README.md:35-98](), [Docs/Architecture.md:17-119](), [Docs/ReleaseNotes.md:9-20]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        BI["BodyInterface<br/>Thread-Safe Body Access"]
    end
    
    subgraph "Physics System Core"
        PS["PhysicsSystem<br/>Main Orchestrator"]
        BM["BodyManager<br/>Body Storage & Lifecycle"]
        BP["BroadPhaseQuadTree<br/>Spatial Indexing"]
        NP["NarrowPhaseQuery<br/>Precise Collision"]
        CCM["ContactConstraintManager<br/>Contact Response"]
        CM["ConstraintManager<br/>User Constraints"]
        IB["IslandBuilder<br/>Parallel Solving"]
    end
    
    subgraph "Foundation"
        Jobs["JobSystemThreadPool<br/>Multi-Threading"]
        Memory["TempAllocatorImpl<br/>Memory Management"]
        Math["Vec3, Quat, Mat44<br/>SIMD Math"]
    end
    
    App --> BI
    BI --> PS
    PS --> BM
    PS --> BP
    PS --> NP
    PS --> CCM
    PS --> CM
    PS --> IB
    
    PS --> Jobs
    PS --> Memory
    PS --> Math
    
    BM --> Memory
    BP --> Memory
```

**Diagram: High-Level System Architecture with Code Entities**

### PhysicsSystem

`PhysicsSystem` is the main entry point [Jolt/Physics/PhysicsSystem.h]():
- Coordinates the simulation via `PhysicsSystem::Update()` [Docs/Architecture.md:81]().
- Manages the transition between broad phase and narrow phase collision detection.
- Provides access to the `BodyInterface` for body manipulation [Docs/Architecture.md:28]().

### Body Management

Bodies are accessed via `BodyID` handles [Docs/Architecture.md:52](). The `BodyInterface` provides two variants:
- **Locking Interface**: Uses a `MutexArray` to allow safe concurrent access [Docs/Architecture.md:50]().
- **Non-locking Interface**: For single-threaded access or when the user manages synchronization [Docs/Architecture.md:50]().

### Collision Pipeline

1. **Broad Phase**: Uses `BroadPhaseQuadTree` to quickly find potentially colliding pairs [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h]().
2. **Narrow Phase**: Uses `NarrowPhaseQuery` to perform precise shape-vs-shape tests [Jolt/Physics/Collision/NarrowPhaseQuery.h]().

**Sources:** [Docs/Architecture.md:13-87](), [Jolt/Physics/PhysicsSystem.h](), [README.md:25-28]()

## Version and Feature Encoding

```mermaid
graph LR
    Version["JPH_VERSION_ID<br/>64-bit identifier"]
    
    subgraph "Bits 0-23: Version"
        Major["Bits 16-23:<br/>Major (5)"]
        Minor["Bits 8-15:<br/>Minor (6)"]
        Patch["Bits 0-7:<br/>Patch (1)"]
    end
    
    subgraph "Bits 24-63: Features"
        F1["Bit 24: JPH_DOUBLE_PRECISION"]
        F2["Bit 25: JPH_CROSS_PLATFORM_DETERMINISTIC"]
        F3["Bit 26: JPH_FLOATING_POINT_EXCEPTIONS_ENABLED"]
        F4["Bit 27: JPH_PROFILE_ENABLED"]
        F5["Bit 28: JPH_EXTERNAL_PROFILE"]
        F6["Bit 29: JPH_DEBUG_RENDERER"]
        F7["Bit 30: JPH_DISABLE_TEMP_ALLOCATOR"]
        F8["Bit 31: JPH_DISABLE_CUSTOM_ALLOCATOR"]
        F9["Bit 32: JPH_OBJECT_LAYER_BITS==32"]
        F10["Bit 33: JPH_ENABLE_ASSERTS"]
        F11["Bit 34: JPH_OBJECT_STREAM"]
    end
    
    Version --> Major
    Version --> Minor
    Version --> Patch
    Version --> F1
    Version --> F2
    Version --> F3
    Version --> F4
    Version --> F5
    Version --> F6
    Version --> F7
    Version --> F8
    Version --> F9
    Version --> F10
    Version --> F11
```

**Diagram: Version ID Encoding (JPH_VERSION_ID)**

Jolt encodes its version and 11 feature flags into a single 64-bit `JPH_VERSION_ID` [Jolt/Core/Core.h:71](). This ensures that the application is linked against a library with compatible compile-time settings.

| CMake Option | Preprocessor Macro | Description |
|--------------|--------------------|-------------|
| `DOUBLE_PRECISION` | `JPH_DOUBLE_PRECISION` | Use double precision for positions [Build/CMakeLists.txt:9]() |
| `CROSS_PLATFORM_DETERMINISTIC` | `JPH_CROSS_PLATFORM_DETERMINISTIC` | Keep simulation deterministic across platforms [Build/CMakeLists.txt:21]() |
| `USE_ASSERTS` | `JPH_ENABLE_ASSERTS` | Enable runtime assertions [Build/CMakeLists.txt:6]() |
| `DEBUG_RENDERER_IN_DEBUG_AND_RELEASE` | `JPH_DEBUG_RENDERER` | Enable debug visualization [Build/CMakeLists.txt:85]() |

**Sources:** [Jolt/Core/Core.h:8-71](), [Build/CMakeLists.txt:6-110](), [Build/README.md:22-47]()

## Platform and CPU Support

Jolt supports a wide array of platforms and architectures:

- **Windows**: Desktop and UWP (x86, x64, ARM64) [README.md:101]().
- **Linux**: Various architectures including x64, ARM, RISC-V, LoongArch, and PowerPC [README.md:102]().
- **Mobile**: Android and iOS (ARM32, ARM64) [README.md:104, 107]().
- **Web**: WebAssembly (32-bit and 64-bit) [README.md:109]().

### CPU Instruction Sets
- **x86/x64**: Requires SSE2. Supports SSE4.1, SSE4.2, AVX, AVX2, AVX512 [README.md:113]().
- **ARM**: Uses NEON and FP16 [README.md:114]().
- **RISC-V**: Supports RVV (RISC-V Vector extension) [Docs/ReleaseNotes.md:21]().

**Sources:** [README.md:101-115](), [Build/CMakeLists.txt:53-70](), [Docs/ReleaseNotes.md:21]()

## Performance and Scaling

Jolt is designed for high-performance multi-core environments:
- **JobSystem**: Work is divided into jobs and executed by a `JobSystemThreadPool` [Jolt/Core/JobSystemThreadPool.h]().
- **Island Building**: `IslandBuilder` identifies independent groups of bodies that can be simulated in parallel [Jolt/Physics/IslandBuilder.h]().
- **SIMD**: Core math types like `Vec3`, `Vec4`, and `Mat44` are heavily optimized with SIMD (SSE, AVX, NEON, RVV) [Jolt/Math/MathTypes.h]().
- **Custom Allocators**: Uses a `TempAllocator` for fast per-frame allocations [Jolt/Core/TempAllocator.h]().
- **GPU Acceleration**: Version 5.6.0 introduced a `ComputeSystem` for GPU-accelerated hair simulation [Docs/ReleaseNotes.md:9-10]().

**Sources:** [README.md:25-28](), [Jolt/Core/Core.h:120-212](), [Docs/Architecture.md:48-51](), [Docs/ReleaseNotes.md:9-10]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Body/AllowedDOFs.h
- Jolt/Physics/Body/Body.cpp
- Jolt/Physics/Body/Body.h
- Jolt/Physics/Body/BodyCreationSettings.cpp
- Jolt/Physics/Body/BodyCreationSettings.h
- Jolt/Physics/Body/BodyManager.cpp
- Jolt/Physics/Body/BodyManager.h
- Jolt/Physics/Body/MotionProperties.cpp
- Jolt/Physics/Body/MotionProperties.h
- Jolt/Physics/Body/MotionProperties.inl
- Jolt/Physics/Constraints/ContactConstraintManager.cpp
- Jolt/Physics/Constraints/ContactConstraintManager.h
- Jolt/Physics/PhysicsSystem.cpp
- Jolt/Physics/PhysicsSystem.h
- UnitTests/Physics/PhysicsTests.cpp

</details>



This section introduces the major subsystems of the JoltPhysics core engine and describes how they relate to one another. The purpose here is to orient readers before diving into the detailed sub-pages. This document does not cover optional high-level systems such as character controllers, vehicles, or soft bodies — those are described in [Specialized Physics Systems](#3). For practical integration guidance see [Integration and Usage](#4).

---

## The Central Coordinator: `PhysicsSystem`

`PhysicsSystem` [Jolt/Physics/PhysicsSystem.h:29-30]() is the single top-level object that owns and coordinates every core subsystem. Applications create one `PhysicsSystem`, call `Init()`, and drive it by calling `Update()` each game tick.

`PhysicsSystem::Init()` [Jolt/Physics/PhysicsSystem.cpp:79-108]() takes the following construction-time parameters:

| Parameter | Type | Purpose |
|---|---|---|
| `inMaxBodies` | `uint` | Upper bound on the total body count (max: `cMaxBodiesLimit`) |
| `inNumBodyMutexes` | `uint` | Size of the body mutex array (power of 2, 0 = auto) |
| `inMaxBodyPairs` | `uint` | Capacity of the contact pair cache |
| `inMaxContactConstraints` | `uint` | Maximum simultaneous contact constraints |
| `inBroadPhaseLayerInterface` | `BroadPhaseLayerInterface &` | Maps object layers to broad-phase layers |
| `inObjectVsBroadPhaseLayerFilter` | `ObjectVsBroadPhaseLayerFilter &` | Filters object vs. broad-phase layer collisions |
| `inObjectLayerPairFilter` | `ObjectLayerPairFilter &` | Filters object-layer pairs |

All filter interfaces must stay alive for the lifetime of the `PhysicsSystem`. The system internally initializes the `BodyManager`, `BroadPhase`, `ContactConstraintManager`, and `IslandBuilder` during this call [Jolt/Physics/PhysicsSystem.cpp:88-99]().

Sources: [Jolt/Physics/PhysicsSystem.h:38-59](), [Jolt/Physics/PhysicsSystem.cpp:79-108]()

---

## Subsystem Map

The following diagram shows the major subsystems owned by `PhysicsSystem` and their direct dependencies.

**Figure 1 — PhysicsSystem subsystem ownership and data flow**

```mermaid
graph TD
    PS["PhysicsSystem\n(PhysicsSystem.h)"]

    subgraph Bodies["Body Management"]
        BM["BodyManager\n(BodyManager.h)"]
        BI["BodyInterface\n(BodyInterface.h)"]
    end

    subgraph Collision["Collision Detection"]
        BP["BroadPhaseQuadTree\n(BroadPhaseQuadTree.h)"]
        NPQ["NarrowPhaseQuery\n(NarrowPhaseQuery.h)"]
        CD["CollisionDispatch\n(CollisionDispatch.h)"]
        SH["Shape hierarchy\n(Shape.h)"]
    end

    subgraph Solving["Constraint Solving"]
        CCM["ContactConstraintManager\n(ContactConstraintManager.h)"]
        CM["ConstraintManager\n(ConstraintManager.h)"]
        IB["IslandBuilder\n(IslandBuilder.h)"]
        LIS["LargeIslandSplitter\n(LargeIslandSplitter.h)"]
    end

    subgraph Infra["Infrastructure"]
        JS["JobSystem\n(JobSystem.h)"]
        TA["TempAllocator\n(TempAllocator.h)"]
        PS2["PhysicsSettings\n(PhysicsSettings.h)"]
    end

    PS --> BM
    PS --> BI
    PS --> BP
    PS --> NPQ
    PS --> CCM
    PS --> CM
    PS --> IB
    PS --> LIS
    BI --> BM
    BI --> BP
    NPQ --> BP
    NPQ --> CD
    CD --> SH
    PS --> JS
    PS --> TA
    PS --> PS2
```

Sources: [Jolt/Physics/PhysicsSystem.h:29-150](), [Jolt/Physics/PhysicsSystem.cpp:79-108]()

---

## Core Subsystem Reference

The table below maps each logical subsystem to its primary source file and its role.

| Subsystem | Primary Class(es) | File | Role |
|---|---|---|---|
| Body Management | `BodyManager`, `BodyInterface` | `Jolt/Physics/Body/` | Allocate, track, and expose bodies |
| Broad Phase | `BroadPhaseQuadTree` | `Jolt/Physics/Collision/BroadPhase/` | AABB-based coarse pair finding |
| Narrow Phase | `NarrowPhaseQuery`, `CollisionDispatch` | `Jolt/Physics/Collision/` | Exact shape-vs-shape collision |
| Shape System | `Shape` (and subclasses) | `Jolt/Physics/Collision/Shape/` | Represent collision geometry |
| Island Builder | `IslandBuilder`, `LargeIslandSplitter` | `Jolt/Physics/` | Group bodies into independent solve groups |
| Contact Constraints | `ContactConstraintManager` | `Jolt/Physics/Constraints/` | Turn contact manifolds into velocity constraints |
| User Constraints | `ConstraintManager`, `Constraint` | `Jolt/Physics/Constraints/` | Fixed, hinge, slider, and other joint types |
| Physics Settings | `PhysicsSettings` | `Jolt/Physics/PhysicsSettings.h` | Iteration counts, thresholds, tolerances |

Sources: [Jolt/Physics/PhysicsSystem.h:7-15](), [Jolt/Physics/PhysicsSystem.cpp:11-28]()

---

## Simulation Update Pipeline

Each call to `PhysicsSystem::Update()` runs the simulation loop. The engine uses a job-based architecture to parallelize the workload across available CPU cores. The sequence includes applying gravity, broad-phase updates, narrow-phase collision detection, and constraint solving.

**Figure 2 — Job dependency order within a single collision step**

```mermaid
flowchart TD
    A["StepListeners\n(JobStepListeners)"] --> B
    A --> C
    B["ApplyGravity\n(JobApplyGravity)"] --> F
    C["DetermineActiveConstraints\n(JobDetermineActiveConstraints)"] --> D
    C --> E
    C --> F
    D["SetupVelocityConstraints\n(JobSetupVelocityConstraints)"] --> G
    E["BuildIslandsFromConstraints\n(JobBuildIslandsFromConstraints)"] --> F
    E --> H
    F["FindCollisions\n(JobFindCollisions)"] --> I
    F --> H
    G["SolveVelocityConstraints\n(JobSolveVelocityConstraints)"] --> J
    H["FinalizeIslands\n(JobFinalizeIslands)"] --> G
    H --> K
    I["UpdateBroadPhaseFinalize\n(JobUpdateBroadphaseFinalize)"] --> J
    J["PreIntegrateVelocity\n(JobPreIntegrateVelocity)"] --> L
    K["BodySetIslandIndex\n(JobBodySetIslandIndex)"] --> M
    L["IntegrateVelocity\n(JobIntegrateVelocity)"] --> N
    N["PostIntegrateVelocity\n(JobPostIntegrateVelocity)"] --> O
    O["ResolveCCDContacts\n(JobResolveCCDContacts)"] --> M
    M["SolvePositionConstraints\n(JobSolvePositionConstraints)"] --> P
    P["SoftBodyPrepare\n(JobSoftBodyPrepare)"]
    Q["ContactRemovedCallbacks\n(JobContactRemovedCallbacks)"]
    F --> Q
```

For a full description of each phase — including gravity integration, island solving, CCD, and sleep — see [Physics System and Simulation Loop](#2.1).

Sources: [Jolt/Physics/PhysicsSystem.cpp:49-71](), [Jolt/Physics/PhysicsSystem.h:157-162]()

---

## Inter-subsystem Relationships

**Figure 3 — How subsystems communicate during a step (code-level)**

```mermaid
graph LR
    BM["BodyManager"] -->|"GetBody / active list"| IB["IslandBuilder"]
    BP["BroadPhaseQuadTree"] -->|"colliding pairs"| CCM["ContactConstraintManager"]
    CCM -->|"contact manifolds"| NPQ["NarrowPhaseQuery + CollisionDispatch"]
    NPQ -->|"shape queries"| SH["Shape (GJK/EPA)"]
    CCM -->|"constraints + bodies"| IB
    CM["ConstraintManager"] -->|"constraints + bodies"| IB
    IB -->|"sorted islands"| LIS["LargeIslandSplitter"]
    LIS -->|"parallel batches"| SOLVE["SolveVelocityConstraints\nSolvePositionConstraints"]
    SOLVE -->|"impulses"| BM
    BM -->|"updated AABBs"| BP
```

Sources: [Jolt/Physics/PhysicsSystem.cpp:88-108](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:39-150](), [Jolt/Physics/Body/BodyManager.cpp:106-134]()

---

## Threading Model Summary

`PhysicsSystem` is designed for concurrent access. Key rules:

- **During `Update()`**: All body and constraint mutexes are locked. Do not modify bodies or constraints from outside.
- **Outside `Update()`**: Use `BodyInterface` (locking variant, obtained via `GetBodyInterface()`) for thread-safe reads and writes [Jolt/Physics/PhysicsSystem.cpp:102-103]().
- **Body access pattern**: Acquire a `BodyLockRead` or `BodyLockWrite` scoped guard through `GetBodyLockInterface()`. For multiple bodies at once use `BodyLockMultiRead` / `BodyLockMultiWrite` [UnitTests/Physics/PhysicsTests.cpp:143-193]() to avoid deadlocks from inconsistent lock ordering.
- **Contact callbacks** (`ContactListener`) and **activation callbacks** (`BodyActivationListener`) are called from worker threads inside `Update()` [Jolt/Physics/PhysicsSystem.h:61-73]().

For a detailed breakdown of locking primitives and the job system design, see [Thread Safety and Locking](#7.1).

Sources: [Jolt/Physics/PhysicsSystem.h:101-106](), [UnitTests/Physics/PhysicsTests.cpp:55-141]()

---

## Child Pages

The subsections below each cover one core subsystem in depth:

| Page | Subsystem |
|---|---|
| [Physics System and Simulation Loop](#2.1) | `PhysicsSystem::Update()`, job graph, `PhysicsSettings` |
| [Body System](#2.2) | `Body`, `MotionProperties`, `EMotionType`, DOF constraints |
| [Body Lifecycle and Management](#2.3) | `BodyManager`, `BodyInterface`, batch add/remove, `PhysicsScene` |
| [Shape System and Hierarchy](#2.4) | `Shape`, all concrete shape types, `ShapeSettings`, materials |
| [Collision Detection Pipeline](#2.5) | `BroadPhaseQuadTree`, `NarrowPhaseQuery`, GJK/EPA, `CollisionDispatch` |
| [Island Building and Parallel Solving](#2.6) | `IslandBuilder`, `LargeIslandSplitter`, solver step counts |
| [Contact Constraint System](#2.7) | `ContactConstraintManager`, manifold cache, `ContactListener` |
| [User Constraints and Motors](#2.8) | `Constraint`, `ConstraintManager`, all joint types, `MotorSettings` |

---

# Page: Physics System and Simulation Loop

# Physics System and Simulation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/PhysicsSystemUpdate.drawio
- Docs/PhysicsSystemUpdate.svg
- Jolt/Core/Atomics.h
- Jolt/Core/JobSystem.h
- Jolt/Core/JobSystem.inl
- Jolt/Core/JobSystemThreadPool.cpp
- Jolt/Core/JobSystemThreadPool.h
- Jolt/Core/JobSystemWithBarrier.cpp
- Jolt/Core/JobSystemWithBarrier.h
- Jolt/Core/Reference.h
- Jolt/Core/Semaphore.cpp
- Jolt/Core/Semaphore.h
- Jolt/Core/TickCounter.cpp
- Jolt/Physics/Constraints/CalculateSolverSteps.h
- Jolt/Physics/Constraints/ContactConstraintManager.cpp
- Jolt/Physics/Constraints/ContactConstraintManager.h
- Jolt/Physics/Constraints/TwoBodyConstraint.cpp
- Jolt/Physics/IslandBuilder.cpp
- Jolt/Physics/IslandBuilder.h
- Jolt/Physics/LargeIslandSplitter.cpp
- Jolt/Physics/LargeIslandSplitter.h
- Jolt/Physics/PhysicsSettings.h
- Jolt/Physics/PhysicsSystem.cpp
- Jolt/Physics/PhysicsSystem.h
- Jolt/Physics/PhysicsUpdateContext.cpp
- Jolt/Physics/PhysicsUpdateContext.h
- UnitTests/Physics/PhysicsTests.cpp

</details>



The `PhysicsSystem` is the central orchestrator of Jolt Physics. It manages the lifecycle of all rigid bodies, constraints, and soft bodies, and executes the simulation loop. The system is designed to be highly parallel, utilizing a job-based architecture to distribute work across multiple CPU cores.

## Initialization

The `PhysicsSystem` must be initialized before use via the `Init` method. This process allocates internal managers and sets up the filtering interfaces required for collision detection.

### Initialization Parameters
The `Init` function [Jolt/Physics/PhysicsSystem.cpp:79-108]() requires several key parameters:
*   **Max Bodies**: The maximum number of bodies the system can hold. This is capped by `cMaxBodiesLimit` (currently 16,777,216) [Jolt/Physics/PhysicsSystem.h:39-40]().
*   **Body Mutexes**: Number of mutexes used to protect body data. Using a power of 2 helps reduce contention in multi-threaded scenarios [Jolt/Physics/PhysicsSystem.h:53-53]().
*   **Max Body Pairs/Contact Constraints**: Pre-allocates memory for the `ContactConstraintManager` to handle potential collisions [Jolt/Physics/PhysicsSystem.cpp:95-96]().
*   **Filtering Interfaces**: References to `BroadPhaseLayerInterface`, `ObjectVsBroadPhaseLayerFilter`, and `ObjectLayerPairFilter` which define the collision rules [Jolt/Physics/PhysicsSystem.cpp:85-87]().

Sources: [Jolt/Physics/PhysicsSystem.cpp:79-108](), [Jolt/Physics/PhysicsSystem.h:35-59]()

## The Simulation Loop (Update)

The simulation is advanced by calling `Update()`. This method takes a time step, a number of collision steps, and a `JobSystem` to parallelize the work.

### Update Signature
```cpp
EPhysicsUpdateError Update(
    float inDeltaTime, 
    int inCollisionSteps, 
    TempAllocator *inTempAllocator, 
    JobSystem *inJobSystem
);
```
[Jolt/Physics/PhysicsSystem.h:185-185]() (Note: Reference is to the declaration in the header).

### Sequence of Jobs
The simulation step is broken down into a strictly ordered sequence of jobs managed via `PhysicsUpdateContext` [Jolt/Physics/PhysicsUpdateContext.h:27-52]().

| Sequence | Job Name | Description |
| :--- | :--- | :--- |
| 1 | **Broad Phase Prepare** | Updates the broad phase structure (e.g., `BroadPhaseQuadTree`) [Jolt/Physics/PhysicsSystem.cpp:47-50](). |
| 2 | **Apply Gravity** | Applies the gravity vector to all active dynamic bodies [Jolt/Physics/PhysicsSystem.cpp:52-52](). |
| 3 | **Find Collisions** | Queries the broad phase for overlapping pairs and runs narrow phase detection [Jolt/Physics/PhysicsSystem.cpp:51-51](). |
| 4 | **Setup Constraints** | Converts contact manifolds and user constraints into solver-ready formats [Jolt/Physics/PhysicsSystem.cpp:53-53](). |
| 5 | **Island Building** | Uses `IslandBuilder` to group connected bodies into independent simulation islands [Jolt/Physics/PhysicsSystem.cpp:54-56](). |
| 6 | **Solve Velocity** | Iteratively solves velocity constraints to calculate new velocities [Jolt/Physics/PhysicsSystem.cpp:60-60](). |
| 7 | **Integrate Velocity** | Updates body positions based on their new linear and angular velocities [Jolt/Physics/PhysicsSystem.cpp:61-63](). |
| 8 | **Solve Position** | Corrects penetration and constraint errors in position space [Jolt/Physics/PhysicsSystem.cpp:65-65](). |
| 9 | **CCD** | Performs Continuous Collision Detection for fast-moving bodies [Jolt/Physics/PhysicsSystem.cpp:64-66](). |
| 10 | **Soft Body** | Updates soft body vertices and constraints [Jolt/Physics/PhysicsSystem.cpp:68-71](). |

### Simulation Flow Diagram
This diagram maps the natural simulation flow to the primary C++ entities involved in the loop.

```mermaid
graph TD
    subgraph "Simulation_Control"
        Update["PhysicsSystem::Update"]
        Context["PhysicsUpdateContext"]
    end

    subgraph "Collision_Detection"
        BP["BroadPhaseQuadTree"]
        NP["NarrowPhaseQuery"]
        CCM["ContactConstraintManager"]
    end

    subgraph "Constraint_Solving"
        IB["IslandBuilder"]
        LCS["ContactConstraintManager::AddContactConstraint"]
        Solver["SolveVelocityConstraints / SolvePositionConstraints"]
    end

    Update --> Context
    Context --> BP
    BP --> NP
    NP --> CCM
    CCM --> IB
    IB --> Solver
    Solver --> Update
```
Sources: [Jolt/Physics/PhysicsSystem.cpp:46-72](), [Jolt/Physics/PhysicsUpdateContext.h:55-121](), [Jolt/Physics/IslandBuilder.cpp:32-41]()

## PhysicsSettings and Tolerances

Simulation behavior is tuned via the `PhysicsSettings` struct. These settings control the accuracy and performance of the solver.

*   **Iteration Counts**: `mNumVelocitySteps` (default 10) and `mNumPositionSteps` (default 2) define the default solver iterations [Jolt/Physics/PhysicsSettings.h:82-87](). 
*   **Manifold Reduction**: When enabled (`mUseManifoldReduction`), reduces the number of contact points to a maximum of 4 per pair for stability [Jolt/Physics/PhysicsSettings.h:117-117](), [Jolt/Physics/Constraints/ContactConstraintManager.h:81-81]().
*   **Large Island Splitter**: If an island is too large to be solved on a single core, `LargeIslandSplitter` can subdivide it into parallel batches [Jolt/Physics/PhysicsSettings.h:119-120]().
*   **Warm Starting**: `mConstraintWarmStart` enables applying impulses from the previous frame to improve convergence [Jolt/Physics/PhysicsSettings.h:110-111]().

Sources: [Jolt/Physics/PhysicsSettings.h:30-129](), [Jolt/Physics/Constraints/ContactConstraintManager.h:80-81]()

## Job System Parallelization

Jolt uses a job-based architecture to ensure the engine scales with the number of available CPU cores.

### Job System Architecture
The `JobSystem` interface [Jolt/Core/JobSystem.h:69-70]() allows Jolt to be integrated into an engine's task scheduler. `JobSystemThreadPool` is a default implementation provided by Jolt [Jolt/Core/JobSystemThreadPool.cpp:33-35]().

```mermaid
graph LR
    subgraph "Job_Infrastructure"
        JS["JobSystemThreadPool"]
        Queue["Job_Queue_mQueue"]
        Workers["Worker_Threads_ThreadMain"]
    end

    subgraph "Execution_Entities"
        Job["JobSystem::Job"]
        Barrier["JobSystem::Barrier"]
        Handle["JobSystem::JobHandle"]
    end

    JS --> Queue
    Queue --> Workers
    Workers --> Job
    Job --> Barrier
    Barrier -.->|Wait| JS
```

### Dependency Management
Jobs are created with a dependency count [Jolt/Core/JobSystemThreadPool.cpp:107-132](). A job is only queued for execution via `QueueJob` once its dependencies reach zero [Jolt/Core/JobSystem.h:103-105](). During the simulation loop, `PhysicsUpdateContext` uses `JobHandle` to manage these dependencies between different phases (e.g., Narrow Phase cannot start until Broad Phase Prepare is finished).

Sources: [Jolt/Core/JobSystem.h:69-132](), [Jolt/Core/JobSystemThreadPool.cpp:18-31](), [Jolt/Physics/PhysicsUpdateContext.h:34-52]()

---

# Page: Body System

# Body System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Body/AllowedDOFs.h
- Jolt/Physics/Body/Body.cpp
- Jolt/Physics/Body/Body.h
- Jolt/Physics/Body/BodyCreationSettings.cpp
- Jolt/Physics/Body/BodyCreationSettings.h
- Jolt/Physics/Body/BodyInterface.cpp
- Jolt/Physics/Body/BodyInterface.h
- Jolt/Physics/Body/BodyManager.cpp
- Jolt/Physics/Body/BodyManager.h
- Jolt/Physics/Body/MassProperties.h
- Jolt/Physics/Body/MotionProperties.cpp
- Jolt/Physics/Body/MotionProperties.h
- Jolt/Physics/Body/MotionProperties.inl
- Jolt/Physics/Collision/CollisionGroup.h

</details>



## Purpose and Scope

This page describes the core classes and concepts that represent physics bodies in Jolt: the `Body` class and its associated `MotionProperties` class. It covers motion types (static, kinematic, dynamic), body types (rigid, soft), degrees of freedom, mass properties, and fundamental body state.

For information about creating, adding, and managing bodies, see Body Lifecycle and Management. For details about collision shapes attached to bodies, see Shape System and Hierarchy.

---

## Body Class Overview

The `Body` class represents a single rigid body or soft body in the physics simulation. Each body has a position, rotation, shape, and material properties. The body's internal state is tracked relative to its **center of mass**, not the original shape's local origin.

```mermaid
graph TB
    subgraph "Body Class Structure"
        Body["Body"]
        Body -->|"contains"| Position["RVec3 mPosition<br/>(COM position)"]
        Body -->|"contains"| Rotation["Quat mRotation"]
        Body -->|"contains"| Shape["RefConst&lt;Shape&gt; mShape"]
        Body -->|"contains"| ID["BodyID mID"]
        Body -->|"contains"| Bounds["AABox mBounds"]
        Body -->|"contains"| Material["float mFriction<br/>float mRestitution"]
        Body -->|"may contain"| MotionProps["MotionProperties* mMotionProperties"]
        Body -->|"has"| MotionType["EMotionType mMotionType"]
        Body -->|"has"| Flags["atomic&lt;uint8&gt; mFlags"]
    end
    
    Flags -->|"IsSensor"| Sensor["Trigger volume"]
    Flags -->|"IsInBroadPhase"| BP["Added to simulation"]
    Flags -->|"InvalidateContactCache"| Cache["Contact cache invalidated"]
    
    MotionType -->|"Static"| NoMotion["No MotionProperties"]
    MotionType -->|"Dynamic/Kinematic"| HasMotion["Has MotionProperties"]
```

**Sources:** [Jolt/Physics/Body/Body.h:38-443](), [Jolt/Physics/Body/Body.cpp:25-35]()

### Key State Variables

| Member Variable | Type | Description |
|----------------|------|-------------|
| `mID` | `BodyID` | Unique identifier for this body [Jolt/Physics/Body/Body.h:44]() |
| `mBodyType` | `EBodyType` | RigidBody or SoftBody [Jolt/Physics/Body/Body.h:47]() |
| `mMotionType` | `EMotionType` | Static, Kinematic, or Dynamic [Jolt/Physics/Body/Body.h:60-67]() |
| `mPosition` | `RVec3` | World-space center of mass position [Jolt/Physics/Body/Body.h:418]() |
| `mRotation` | `Quat` | World-space orientation [Jolt/Physics/Body/Body.h:419]() |
| `mShape` | `RefConst<Shape>` | Collision shape (reference counted) [Jolt/Physics/Body/Body.h:422]() |
| `mBounds` | `AABox` | Cached world-space bounding box [Jolt/Physics/Body/Body.h:421]() |
| `mMotionProperties` | `MotionProperties*` | Additional state for moving bodies (null for static) [Jolt/Physics/Body/Body.h:424]() |
| `mFriction` | `float` | Friction coefficient [Jolt/Physics/Body/Body.h:426]() |
| `mRestitution` | `float` | Restitution coefficient [Jolt/Physics/Body/Body.h:427]() |
| `mObjectLayer` | `ObjectLayer` | Collision layer for filtering [Jolt/Physics/Body/Body.h:429]() |
| `mCollisionGroup` | `CollisionGroup` | Sub-group for fine-grained filtering [Jolt/Physics/Body/Body.h:430]() |
| `mUserData` | `uint64` | Application-defined data [Jolt/Physics/Body/Body.h:433]() |

**Sources:** [Jolt/Physics/Body/Body.h:418-443]()

---

## Motion and Body Types

### Body Types (`EBodyType`)
Jolt distinguishes between two fundamental body types:
- **RigidBody**: Standard rigid body simulation.
- **SoftBody**: Deformable bodies consisting of vertices and constraints.

**Sources:** [Jolt/Physics/Body/BodyType.h:11-15](), [Jolt/Physics/Body/Body.h:46-53]()

### Motion Types (`EMotionType`)
Bodies can have one of three motion types, which determines how they interact with the simulation:

```mermaid
graph LR
    MotionType["EMotionType"]
    
    MotionType --> Static["Static<br/>- No movement<br/>- Infinite mass<br/>- No MotionProperties"]
    MotionType --> Kinematic["Kinematic<br/>- Velocity-driven<br/>- Infinite mass<br/>- Has MotionProperties<br/>- Not affected by forces"]
    MotionType --> Dynamic["Dynamic<br/>- Force-driven<br/>- Finite mass<br/>- Has MotionProperties<br/>- Full physics simulation"]
    
    Static -.->|"Can be moved via"| SetPos["BodyInterface::SetPosition"]
    Kinematic -.->|"Moved by"| SetVel["SetLinearVelocity/<br/>MoveKinematic"]
    Dynamic -.->|"Moved by"| Forces["AddForce/AddImpulse/<br/>Gravity"]
```

**Sources:** [Jolt/Physics/Body/Body.h:60-67](), [Jolt/Physics/Body/Body.cpp:37-72]()

### Motion Type Characteristics

| Motion Type | Has MotionProperties | Affected by Forces | Affected by Velocities | Typical Use Case |
|-------------|---------------------|-------------------|----------------------|------------------|
| **Static** | No (unless `mAllowDynamicOrKinematic` set) | No | No | Level geometry, immovable obstacles |
| **Kinematic** | Yes | No | Yes | Moving platforms, animated doors |
| **Dynamic** | Yes | Yes | Yes | Interactive objects, projectiles |

A body's motion type can be changed at runtime using `Body::SetMotionType()`. Changing to Static requires the body to be deactivated first [Jolt/Physics/Body/Body.cpp:43](). Soft bodies are always Dynamic [Jolt/Physics/Body/Body.cpp:44]().

**Sources:** [Jolt/Physics/Body/Body.cpp:37-72]()

---

## Memory Layout and MotionProperties

To save memory, static bodies do not allocate `MotionProperties`. When a body is dynamic or kinematic, Jolt uses internal helper classes to lay out the data in a single allocation.

### Allocation Layout
The `BodyManager` allocates bodies using specialized classes:
- **`Body`**: Only the base body data (used for Static).
- **`BodyWithMotionProperties`**: `Body` followed by `MotionProperties` (used for Rigid Dynamic/Kinematic).
- **`SoftBodyWithMotionPropertiesAndShape`**: `Body` followed by `SoftBodyMotionProperties` and an embedded `SoftBodyShape`.

```mermaid
graph TD
    subgraph "Memory Layouts (BodyManager.cpp)"
        StaticLayout["[Body Data]"]
        RigidDynamicLayout["[Body Data] [MotionProperties]"]
        SoftBodyLayout["[Body Data] [SoftBodyMotionProperties] [SoftBodyShape]"]
    end
    
    StaticLayout --- StaticNote["Used for EMotionType::Static"]
    RigidDynamicLayout --- RigidNote["Used for Rigid Dynamic/Kinematic"]
    SoftBodyLayout --- SoftNote["Used for Soft Bodies"]
```

**Sources:** [Jolt/Physics/Body/BodyManager.cpp:51-74](), [Jolt/Physics/Body/BodyManager.cpp:187-220]()

### MotionProperties Data Structure
`MotionProperties` stores the dynamic state of the body and includes damping, mass, and velocity limits.

| Property | Type | Description |
|----------|------|-------------|
| `mLinearVelocity` | `Vec3` | World-space linear velocity of center of mass [Jolt/Physics/Body/MotionProperties.h:264]() |
| `mAngularVelocity` | `Vec3` | World-space angular velocity [Jolt/Physics/Body/MotionProperties.h:265]() |
| `mInvMass` | `float` | Inverse mass (1/kg) [Jolt/Physics/Body/MotionProperties.h:272]() |
| `mInvInertiaDiagonal` | `Vec3` | Diagonal of inverse inertia tensor [Jolt/Physics/Body/MotionProperties.h:273]() |
| `mInertiaRotation` | `Quat` | Rotation for diagonal to local space [Jolt/Physics/Body/MotionProperties.h:274]() |
| `mLinearDamping` | `float` | Linear velocity damping coefficient [Jolt/Physics/Body/MotionProperties.h:284]() |
| `mAngularDamping` | `float` | Angular velocity damping coefficient [Jolt/Physics/Body/MotionProperties.h:285]() |
| `mMaxLinearVelocity` | `float` | Maximum linear velocity clamp [Jolt/Physics/Body/MotionProperties.h:282]() |
| `mMaxAngularVelocity` | `float` | Maximum angular velocity clamp [Jolt/Physics/Body/MotionProperties.h:283]() |
| `mGravityFactor` | `float` | Multiplier for gravity [Jolt/Physics/Body/MotionProperties.h:286]() |
| `mIndexInActiveBodies`| `uint32` | Index in the active bodies list [Jolt/Physics/Body/MotionProperties.h:258]() |

**Sources:** [Jolt/Physics/Body/MotionProperties.h:257-304]()

---

## Mass and Inertia Properties

Jolt stores **inverse mass** and **inverse inertia** to optimize the simulation loop.

### Inertia Tensor Storage
The inverse inertia tensor is stored in factored form:
$$I_{body}^{-1} = R \cdot D \cdot R^{-1}$$
Where $D$ is `mInvInertiaDiagonal` and $R$ is `mInertiaRotation`. This allows efficient world-space transformations via `GetInverseInertiaForRotation` [Jolt/Physics/Body/MotionProperties.inl:66-81]().

```mermaid
graph LR
    Diagonal["Vec3 mInvInertiaDiagonal"]
    Rotation["Quat mInertiaRotation"]
    BodyRot["Body Rotation"]
    
    Diagonal --> Transform["GetInverseInertiaForRotation"]
    Rotation --> Transform
    BodyRot --> Transform
    Transform --> Output["World Space Inverse Inertia"]
```

**Sources:** [Jolt/Physics/Body/MotionProperties.h:104-114](), [Jolt/Physics/Body/MotionProperties.inl:66-81]()

---

## Degrees of Freedom

The `EAllowedDOFs` enum allows restricting motion along specific axes. This is enforced by masking velocities and zeroing components of the inverse mass/inertia [Jolt/Physics/Body/MotionProperties.cpp:12-61]().

| DOF Constant | Bit Layout | Description |
|--------------|------------|-------------|
| `TranslationX` | `0b000001` | Allow movement along X |
| `RotationX` | `0b001000` | Allow rotation around X |
| `Plane2D` | `0b100011` | X, Y translation + Z rotation |
| `All` | `0b111111` | Full 3D movement |

**Sources:** [Jolt/Physics/Body/AllowedDOFs.h:9-21](), [Jolt/Physics/Body/MotionProperties.cpp:12-61]()

---

## Sensors and Sleeping

### Sensors
Sensors are bodies that detect overlap but do not resolve collisions.
- **Static Sensors**: Detect active Dynamic/Kinematic bodies.
- **Active Sensors**: If Kinematic and Active, they can detect sleeping bodies.
- Sensors never go to sleep automatically (`IsSensor()` check in `UpdateSleepStateInternal`) [Jolt/Physics/Body/Body.cpp:148]().

**Sources:** [Jolt/Physics/Body/Body.h:72-80](), [Jolt/Physics/Body/Body.cpp:145-184]()

### Sleeping
Bodies sleep when their movement stays below a threshold for a specific duration.
- **Sleep Test**: Jolt tracks 3 points on the body. If these points stay within small spheres (`mSleepTestSpheres`) for `mTimeBeforeSleep`, the body sleeps [Jolt/Physics/Body/Body.cpp:145-184]().
- **Activation**: A sleeping body has `mIndexInActiveBodies == cInactiveIndex` [Jolt/Physics/Body/Body.h:58](). It is woken by `BodyInterface::ActivateBody` or by collision.

**Sources:** [Jolt/Physics/Body/Body.cpp:145-184](), [Jolt/Physics/Body/Body.h:56-59](), [Jolt/Physics/Body/MotionProperties.inl:151-176]()

---

## Center of Mass Handling

Internally, Jolt tracks the position of the **Center of Mass (COM)**. The user-provided position in `BodyCreationSettings` is the origin of the shape, which Jolt converts to COM position.

$$Position_{COM} = Position_{Shape} + Rotation_{Shape} \times ShapeCOM$$

| Function | Description |
|----------|-------------|
| `GetPosition()` | Returns the original shape origin in world space [Jolt/Physics/Body/Body.inl:9](). |
| `GetCenterOfMassPosition()` | Returns `mPosition` (the COM in world space) [Jolt/Physics/Body/Body.inl:15](). |
| `GetWorldTransform()` | Returns matrix transforming from shape local space to world space [Jolt/Physics/Body/Body.inl:44](). |
| `GetCenterOfMassTransform()` | Returns matrix transforming from COM local space to world space [Jolt/Physics/Body/Body.inl:38](). |

**Sources:** [Jolt/Physics/Body/Body.h:26-33](), [Jolt/Physics/Body/Body.inl:9-44](), [Jolt/Physics/Body/Body.cpp:102-115]()

---

# Page: Body Lifecycle and Management

# Body Lifecycle and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Body/AllowedDOFs.h
- Jolt/Physics/Body/Body.cpp
- Jolt/Physics/Body/Body.h
- Jolt/Physics/Body/BodyCreationSettings.cpp
- Jolt/Physics/Body/BodyCreationSettings.h
- Jolt/Physics/Body/BodyInterface.cpp
- Jolt/Physics/Body/BodyInterface.h
- Jolt/Physics/Body/BodyManager.cpp
- Jolt/Physics/Body/BodyManager.h
- Jolt/Physics/Body/MassProperties.h
- Jolt/Physics/Body/MotionProperties.cpp
- Jolt/Physics/Body/MotionProperties.h
- Jolt/Physics/Body/MotionProperties.inl
- Jolt/Physics/Collision/CollisionGroup.h
- Jolt/Physics/PhysicsScene.cpp
- Jolt/Physics/PhysicsScene.h
- Samples/Tests/ConvexCollision/ConvexHullShrinkTest.cpp
- Samples/Tests/Shapes/DeformedHeightFieldShapeTest.cpp

</details>



This page documents the lifecycle management of physics bodies in Jolt Physics, including creation, destruction, activation/deactivation, and batch operations. It covers the `BodyInterface` API for user-facing operations and the internal `BodyManager` architecture that tracks bodies throughout their lifetime.

For information about body properties and motion types, see page 2.2. For thread-safe body access patterns, see page 7.1.

---

## Overview: Body Lifecycle Phases

A body in Jolt Physics progresses through several distinct lifecycle phases, each with specific requirements and constraints:

Title: Body State Transitions
```mermaid
stateDiagram-v2
    [*] --> Allocated: "CreateBody()"
    Allocated --> HasID: "AddBody() / AssignBodyID()"
    HasID --> InBroadPhase: "AddBody()"
    InBroadPhase --> Active: "Activate (Dynamic/Kinematic)"
    InBroadPhase --> Sleeping: "Static or Sleeping"
    Active --> Sleeping: "DeactivateBody()"
    Sleeping --> Active: "ActivateBody()"
    Active --> InBroadPhase: "Still in broadphase"
    Sleeping --> InBroadPhase: "Still in broadphase"
    InBroadPhase --> HasID: "RemoveBody()"
    HasID --> Allocated: "UnassignBodyID()"
    HasID --> [*]: "DestroyBody()"
    Allocated --> [*]: "DestroyBodyWithoutID()"
```

**Key States:**
- **Allocated**: Body exists in memory but has no ID and is not tracked.
- **HasID**: Body has a `BodyID` but is not yet in the physics simulation.
- **InBroadPhase**: Body is added to broad phase for collision detection.
- **Active**: Body is actively simulated (stored in `mActiveBodies` array).
- **Sleeping**: Body is in broadphase but inactive (not in `mActiveBodies`).

Sources: [Jolt/Physics/Body/BodyInterface.cpp:30-178](), [Jolt/Physics/Body/BodyManager.cpp:289-495]()

---

## BodyManager Internals

`BodyManager` ([Jolt/Physics/Body/BodyManager.h:46-46]()) is an internal component of `PhysicsSystem`. It owns all `Body` allocations and tracks their state. Users do not call it directly; all user-facing operations go through `BodyInterface`, which delegates to `BodyManager` and `BroadPhase`.

### Internal Data Structures

Title: BodyManager Code Entity Map
```mermaid
graph LR
    subgraph "mBodies (BodyVector)"
        B0["[0]: Body*"]
        B1["[1]: FreeListEntry"]
        B2["[2]: Body*"]
        BN["[N]: Body*"]
    end
    subgraph "mActiveBodies"
        AR["[RigidBody]: BodyID[]"]
        AS["[SoftBody]: BodyID[]"]
        NR["mNumActiveBodies[RigidBody]\natomic uint32"]
        NS["mNumActiveBodies[SoftBody]\natomic uint32"]
    end
    subgraph "Mutexes"
        MX["mBodyMutexes\nMutexArray (shared, per body)"]
        BM["mBodiesMutex\n(body list structure)"]
        AM["mActiveBodiesMutex\n(active list structure)"]
    end
    subgraph "Free List"
        FL["mBodyIDFreeListStart\nuintptr_t (head pointer)"]
        SN["mBodySequenceNumbers\nuint8[] (one per slot)"]
    end
```

| Field | Type | Purpose |
|-------|------|---------|
| `mBodies` | `BodyVector` | All body pointers indexed by `BodyID::GetIndex()`; free slots are free-list entries. [Jolt/Physics/Body/BodyManager.h:37-37]() |
| `mBodyIDFreeListStart` | `uint32` | Head of intrusive free list for recycled indices, tagged with `cIsFreedBody`. [Jolt/Physics/Body/BodyManager.cpp:241-245]() |
| `mBodySequenceNumbers` | `Array<uint8>` | One byte per slot; incremented on each reuse to detect stale IDs. [Jolt/Physics/Body/BodyManager.h:265-265]() |
| `mNumBodies` | `uint` | Count of live bodies (excludes free slots). [Jolt/Physics/Body/BodyManager.h:264-264]() |
| `mActiveBodies[EBodyType]` | `BodyID *` | Pre-allocated array per `EBodyType` of currently-active body IDs. [Jolt/Physics/Body/BodyManager.h:268-268]() |
| `mNumActiveBodies[EBodyType]` | `atomic<uint32>` | Atomic count per type; updated with `fetch_add`/`fetch_sub`. [Jolt/Physics/Body/BodyManager.h:269-269]() |
| `mNumActiveCCDBodies` | `uint32` | Count of active bodies using Continuous Collision Detection. [Jolt/Physics/Body/BodyManager.h:271-271]() |
| `mBodyMutexes` | `MutexArray` | Fixed pool of `SharedMutex` instances; body-to-mutex mapping by index. [Jolt/Physics/Body/BodyManager.h:262-262]() |
| `mBodiesMutex` | `Mutex` | Guards structural changes to `mBodies` (add/remove). [Jolt/Physics/Body/BodyManager.h:261-261]() |

Sources: [Jolt/Physics/Body/BodyManager.h:260-275](), [Jolt/Physics/Body/BodyManager.cpp:106-134]()

### Free List and ID Reuse

The `mBodies` array is pre-reserved to `inMaxBodies` at `Init()` time. Freed slots store the next free-list pointer tagged with `cIsFreedBody` in the low bit. `sIsValidBodyPointer()` ([Jolt/Physics/Body/BodyManager.h:133-133]()) tests this bit.

**BodyID structure:**
- **Index (0–23)**: Position in `mBodies`.
- **Sequence (24–31)**: Incremented on each index reuse; prevents stale ID resolution.

Sources: [Jolt/Physics/Body/BodyManager.cpp:289-402](), [Jolt/Physics/Body/BodyID.h:15-15]()

### Concrete Body Memory Layout

`BodyManager` selects a concrete class based on body type and settings during allocation:

Title: Body Memory Layout Selection
```mermaid
graph TD
    BCS["BodyCreationSettings"]
    SBCS["SoftBodyCreationSettings"]

    BCS --> Q{"HasMassProperties()?"}
    Q -->|"Dynamic/Kinematic"| BMP["BodyWithMotionProperties\n(Body + MotionProperties)"]
    Q -->|"Static"| PB["Body"]

    SBCS --> SBMS["SoftBodyWithMotionPropertiesAndShape\n(Body + SoftBodyMotionProperties + SoftBodyShape)"]
```

`HasMassProperties()` returns `true` when `mMotionType != Static` or `mAllowDynamicOrKinematic == true` ([Jolt/Physics/Body/BodyCreationSettings.h:56-56]()). Concrete types like `BodyWithMotionProperties` and `SoftBodyWithMotionPropertiesAndShape` are internal to `BodyManager.cpp`.

Sources: [Jolt/Physics/Body/BodyManager.cpp:52-74](), [Jolt/Physics/Body/BodyManager.cpp:186-221](), [Jolt/Physics/Body/BodyCreationSettings.h:56-56]()

---

## Body Creation Workflow

### Basic Creation Pattern

The standard workflow involves allocation, ID assignment, and broadphase registration via `BodyInterface`.

Title: Body Creation Sequence
```mermaid
sequenceDiagram
    participant User
    participant BodyInterface
    participant BodyManager
    participant BroadPhase
    
    User->>BodyInterface: CreateBody(settings)
    BodyInterface->>BodyManager: AllocateBody(settings)
    BodyManager-->>BodyInterface: Body* (no ID yet)
    BodyInterface->>BodyManager: AddBody(body)
    BodyManager-->>BodyInterface: Assigns BodyID
    
    User->>BodyInterface: AddBody(bodyID, activation)
    BodyInterface->>BroadPhase: AddBodiesPrepare/Finalize
    BroadPhase-->>BodyInterface: Body in broadphase
    
    opt If activation == Activate
        BodyInterface->>BodyManager: ActivateBodies()
        BodyManager-->>BodyInterface: Added to active list
    end
```

Sources: [Jolt/Physics/Body/BodyManager.cpp:186-332](), [Jolt/Physics/Body/BodyInterface.cpp:30-137]()

---

## Batch Body Operations

Batch operations significantly reduce broadphase overhead by grouping updates. Adding many bodies one at a time results in inefficient broadphase trees until a full rebuild or optimization occurs ([Jolt/Physics/Body/BodyInterface.h:96-97]()).

### API Pattern
```cpp
// Step 1: Prepare (can run async)
AddState state = bodyInterface.AddBodiesPrepare(bodyIDs.data(), count);

// Step 2: Finalize (requires locks)
bodyInterface.AddBodiesFinalize(bodyIDs.data(), count, state, EActivation::Activate);
```

**AddState** is an internal handle (defined as `void *`) used to track the batch during preparation ([Jolt/Physics/Body/BodyInterface.h:116-116]()). `AddBodiesPrepare` can shuffle the `ioBodies` array for optimization; this order must be preserved for `AddBodiesFinalize`.

Sources: [Jolt/Physics/Body/BodyInterface.h:116-130](), [Jolt/Physics/Body/BodyInterface.cpp:180-200]()

---

## Activation and Deactivation

### Active Bodies Tracking

Active bodies are tracked in `mActiveBodies` arrays for efficient iteration during the simulation step.

- **Active**: `IsActive()` returns true if `mMotionProperties` is present and `mIndexInActiveBodies != cInactiveIndex` ([Jolt/Physics/Body/Body.h:58-58]()).
- **Activation**: `BodyManager::ActivateBodies` adds IDs to the active array and updates the body's internal active index ([Jolt/Physics/Body/BodyManager.cpp:497-546]()).

Sources: [Jolt/Physics/Body/BodyManager.cpp:497-546](), [Jolt/Physics/Body/Body.h:58-58]()

### Sleep Test Mechanism

Bodies qualify for sleep if their movement stays within threshold spheres for a specific duration.

- **Update**: `Body::UpdateSleepStateInternal` ([Jolt/Physics/Body/Body.cpp:145-184]()) encapsulates three test points in `mSleepTestSpheres`. If any point exceeds the movement threshold, the sleep timer is reset.
- **Sensors**: Active sensors never go to sleep automatically ([Jolt/Physics/Body/Body.h:75-75]()).

Sources: [Jolt/Physics/Body/Body.cpp:145-184](), [Jolt/Physics/Body/Body.h:72-75](), [Jolt/Physics/Body/MotionProperties.h:152-160]()

---

## State Management and Serialization

### PhysicsScene

`PhysicsScene` is used to serialize and restore entire collections of bodies and constraints.

- **Serialization**: `BodyCreationSettings::SaveBinaryState` writes position, rotation, velocities, and simulation properties to a `StreamOut` ([Jolt/Physics/Body/BodyCreationSettings.cpp:49-79]()).
- **Restoration**: `sRestoreWithChildren` recreates settings, shapes, and materials using a `Factory`-based system ([Jolt/Physics/Body/BodyCreationSettings.h:82-82]()).

Sources: [Jolt/Physics/PhysicsScene.h:1-50](), [Jolt/Physics/Body/BodyCreationSettings.cpp:49-111]()

### StateRecorder

For bit-accurate save/load (e.g., for replay or networking), `MotionProperties::SaveState` captures the runtime state of bodies (velocity, force, torque, sleep spheres) without re-serializing static settings ([Jolt/Physics/Body/MotionProperties.cpp:63-76]()).

Sources: [Jolt/Physics/Body/MotionProperties.cpp:63-90](), [Jolt/Physics/Body/Body.h:234-245]()

---

# Page: Shape System and Hierarchy

# Shape System and Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Collision/CollideShape.h
- Jolt/Physics/Collision/CollisionDispatch.cpp
- Jolt/Physics/Collision/ManifoldBetweenTwoFaces.cpp
- Jolt/Physics/Collision/ManifoldBetweenTwoFaces.h
- Jolt/Physics/Collision/Shape/BoxShape.cpp
- Jolt/Physics/Collision/Shape/BoxShape.h
- Jolt/Physics/Collision/Shape/CapsuleShape.cpp
- Jolt/Physics/Collision/Shape/CapsuleShape.h
- Jolt/Physics/Collision/Shape/CompoundShape.cpp
- Jolt/Physics/Collision/Shape/CompoundShape.h
- Jolt/Physics/Collision/Shape/ConvexHullShape.cpp
- Jolt/Physics/Collision/Shape/ConvexHullShape.h
- Jolt/Physics/Collision/Shape/ConvexShape.h
- Jolt/Physics/Collision/Shape/CylinderShape.cpp
- Jolt/Physics/Collision/Shape/CylinderShape.h
- Jolt/Physics/Collision/Shape/DecoratedShape.h
- Jolt/Physics/Collision/Shape/EmptyShape.h
- Jolt/Physics/Collision/Shape/MutableCompoundShape.cpp
- Jolt/Physics/Collision/Shape/MutableCompoundShape.h
- Jolt/Physics/Collision/Shape/OffsetCenterOfMassShape.cpp
- Jolt/Physics/Collision/Shape/OffsetCenterOfMassShape.h
- Jolt/Physics/Collision/Shape/PlaneShape.h
- Jolt/Physics/Collision/Shape/PolyhedronSubmergedVolumeCalculator.h
- Jolt/Physics/Collision/Shape/RotatedTranslatedShape.cpp
- Jolt/Physics/Collision/Shape/RotatedTranslatedShape.h
- Jolt/Physics/Collision/Shape/ScaledShape.cpp
- Jolt/Physics/Collision/Shape/ScaledShape.h
- Jolt/Physics/Collision/Shape/Shape.cpp
- Jolt/Physics/Collision/Shape/Shape.h
- Jolt/Physics/Collision/Shape/SphereShape.cpp
- Jolt/Physics/Collision/Shape/SphereShape.h
- Jolt/Physics/Collision/Shape/StaticCompoundShape.cpp
- Jolt/Physics/Collision/Shape/StaticCompoundShape.h
- Jolt/Physics/Collision/Shape/TaperedCapsuleShape.cpp
- Jolt/Physics/Collision/Shape/TaperedCapsuleShape.h
- Jolt/Physics/Collision/Shape/TaperedCylinderShape.cpp
- Jolt/Physics/Collision/Shape/TaperedCylinderShape.h
- Jolt/Physics/Collision/Shape/TriangleShape.cpp
- Jolt/Physics/Collision/Shape/TriangleShape.h
- Jolt/Physics/Collision/TransformedShape.h
- Samples/Tests/ScaledShapes/ScaledOffsetCenterOfMassShapeTest.cpp
- Samples/Tests/Shapes/EmptyShapeTest.cpp
- Samples/Tests/Shapes/EmptyShapeTest.h
- UnitTests/Physics/MutableCompoundShapeTests.cpp
- UnitTests/Physics/ShapeTests.cpp
- UnitTests/Physics/TaperedCylinderShapeTests.cpp

</details>



## Purpose and Scope

This document describes the shape system in JoltPhysics, which defines the collision geometry for bodies. It covers the shape class hierarchy, shape types, creation patterns, center of mass handling, and the decorator pattern for transforming shapes. For information about how shapes integrate with bodies, see [2.2 Body System](). For collision detection algorithms that use shapes, see [2.5 Collision Detection Pipeline]().

## Shape Class Hierarchy

The shape system is organized into a hierarchy where the base `Shape` class branches into major categories: convex shapes (GJK/EPA compatible), compound shapes (containers), decorated shapes (wrappers), and specialized complex shapes.

### Code Entity Map: Shape Hierarchy
The following diagram maps the logical hierarchy to the C++ classes and the `EShapeType` / `EShapeSubType` enums defined in [Jolt/Physics/Collision/Shape/Shape.h:55-124]().

```mermaid
graph TB
    Shape["class Shape<br/>(Jolt/Physics/Collision/Shape/Shape.h)"]
    
    Shape --> ConvexShape["class ConvexShape<br/>(EShapeType::Convex)"]
    Shape --> CompoundShape["class CompoundShape<br/>(EShapeType::Compound)"]
    Shape --> DecoratedShape["class DecoratedShape<br/>(EShapeType::Decorated)"]
    Shape --> MeshShape["class MeshShape<br/>(EShapeType::Mesh)"]
    Shape --> HeightFieldShape["class HeightFieldShape<br/>(EShapeType::HeightField)"]
    Shape --> SoftBodyShape["class SoftBodyShape<br/>(EShapeType::SoftBody)"]
    
    ConvexShape --> Sphere["SphereShape<br/>(EShapeSubType::Sphere)"]
    ConvexShape --> Box["BoxShape<br/>(EShapeSubType::Box)"]
    ConvexShape --> Capsule["CapsuleShape<br/>(EShapeSubType::Capsule)"]
    ConvexShape --> TaperedCapsule["TaperedCapsuleShape<br/>(EShapeSubType::TaperedCapsule)"]
    ConvexShape --> Cylinder["CylinderShape<br/>(EShapeSubType::Cylinder)"]
    ConvexShape --> ConvexHull["ConvexHullShape<br/>(EShapeSubType::ConvexHull)"]
    ConvexShape --> TaperedCylinder["TaperedCylinderShape<br/>(EShapeSubType::TaperedCylinder)"]
    
    CompoundShape --> StaticCompound["StaticCompoundShape<br/>(EShapeSubType::StaticCompound)"]
    CompoundShape --> MutableCompound["MutableCompoundShape<br/>(EShapeSubType::MutableCompound)"]
    
    DecoratedShape --> RotatedTranslated["RotatedTranslatedShape<br/>(EShapeSubType::RotatedTranslated)"]
    DecoratedShape --> Scaled["ScaledShape<br/>(EShapeSubType::Scaled)"]
    DecoratedShape --> OffsetCOM["OffsetCenterOfMassShape<br/>(EShapeSubType::OffsetCenterOfMass)"]
```
**Sources:** [Jolt/Physics/Collision/Shape/Shape.h:55-124](), [Jolt/Physics/Collision/Shape/ConvexShape.h:40-41](), [Jolt/Physics/Collision/Shape/CompoundShape.h:52-58](), [Jolt/Physics/Collision/Shape/DecoratedShape.h:35-36]()

## Shape Creation Pattern

Shapes follow a two-stage creation pattern using `ShapeSettings`. This separates "uncooked" serializable data from the optimized runtime `Shape` object [Jolt/Physics/Collision/Shape/Shape.h:145-164]().

### Data Flow: Settings to Shape
```mermaid
graph LR
    subgraph "Authoring / Serialization"
        Settings["ShapeSettings<br/>(SerializableObject)"]
    end
    
    subgraph "Runtime Simulation"
        ShapeObj["Shape<br/>(RefTarget)"]
    end

    Settings -->|"virtual Create()"| Result["ShapeResult<br/>(Result&lt;Ref&lt;Shape&gt;&gt;)"]
    Result -->|"Get()"| ShapeObj
    
    Settings -.->|"mCachedResult"| Result
```
1.  **ShapeSettings**: Inherits from `SerializableObject` [Jolt/Physics/Collision/Shape/Shape.h:145](). It contains the parameters needed to build a shape (e.g., `mRadius`, `mHalfExtent`).
2.  **Create()**: A virtual function that performs the "cooking" process (e.g., building a Bounding Volume Hierarchy for a mesh) [Jolt/Physics/Collision/Shape/Shape.h:153]().
3.  **Caching**: `ShapeSettings` caches the result. Subsequent calls to `Create()` return the same `Ref<Shape>` unless `ClearCachedResult()` is called [Jolt/Physics/Collision/Shape/Shape.h:157-163]().

**Sources:** [Jolt/Physics/Collision/Shape/Shape.h:145-164](), [Jolt/Physics/Collision/Shape/BoxShape.cpp:48-53](), [Jolt/Physics/Collision/Shape/MeshShape.cpp:38-38]()

## Concrete Shape Types

### Convex Shapes
All convex shapes implement `GetSupportFunction`, which returns a `Support` object used by the GJK and EPA algorithms [Jolt/Physics/Collision/Shape/ConvexShape.h:103-103]().

| Shape Type | Class | Key Parameters | Notes |
| :--- | :--- | :--- | :--- |
| **Sphere** | `SphereShape` | `mRadius` | Simplest primitive. |
| **Box** | `BoxShape` | `mHalfExtent`, `mConvexRadius` | Uses `mConvexRadius` for rounding [Jolt/Physics/Collision/Shape/BoxShape.h:57-58](). |
| **Capsule** | `CapsuleShape` | `mHalfHeight`, `mRadius` | Cylinder with hemispherical caps. |
| **Cylinder** | `CylinderShape` | `mHalfHeight`, `mRadius`, `mConvexRadius` | Flat ends; less stable than capsules [Jolt/Physics/Collision/Shape/CylinderShape.h:92-94](). |
| **Tapered Capsule** | `TaperedCapsuleShape` | `mHalfHeight`, `mTopRadius`, `mBottomRadius` | Conical capsule. |
| **Tapered Cylinder** | `TaperedCylinderShape` | `mHalfHeight`, `mTopRadius`, `mBottomRadius` | Conical cylinder. |
| **Convex Hull** | `ConvexHullShape` | `Array<Vec3> mPoints` | Supports up to 256 vertices [Jolt/Physics/Collision/Shape/ConvexHullShape.h:47-47](). |
| **Triangle** | `TriangleShape` | `mV1`, `mV2`, `mV3` | Single triangle convex primitive [Jolt/Physics/Collision/Shape/TriangleShape.h:52-54](). |

**Sources:** [Jolt/Physics/Collision/Shape/BoxShape.h:55-58](), [Jolt/Physics/Collision/Shape/CylinderShape.h:90-95](), [Jolt/Physics/Collision/Shape/ConvexHullShape.h:40-47](), [Jolt/Physics/Collision/Shape/TriangleShape.h:52-54]()

### Complex & Specialized Shapes
| Shape Type | Class | Description |
| :--- | :--- | :--- |
| **Mesh** | `MeshShape` | Triangle mesh with a quantized AABB tree [Jolt/Physics/Collision/Shape/MeshShape.h:84-85](). |
| **Height Field** | `HeightFieldShape` | Regular grid of height samples; supports "no collision" values. |
| **Plane** | `PlaneShape` | Infinite mathematical plane [Jolt/Physics/Collision/Shape/Shape.h:70](). |
| **Empty** | `EmptyShape` | A shape with no volume; used for triggers or logical markers [Jolt/Physics/Collision/Shape/Shape.h:71](). |
| **Soft Body** | `SoftBodyShape` | Represents a deformable object with vertices and edges [Jolt/Physics/Collision/Shape/Shape.h:62](). |

**Sources:** [Jolt/Physics/Collision/Shape/MeshShape.h:84-85](), [Jolt/Physics/Collision/Shape/Shape.h:60-72]()

### Compound Shapes
Compound shapes allow grouping multiple sub-shapes into a single hierarchy [Jolt/Physics/Collision/Shape/CompoundShape.h:52]().
*   **StaticCompoundShape**: Optimized for static geometry. Uses a tree structure to cull sub-shapes during collision [Jolt/Physics/Collision/Shape/Shape.h:87]().
*   **MutableCompoundShape**: Allows adding or removing sub-shapes at runtime [Jolt/Physics/Collision/Shape/MutableCompoundShape.h:35](). It recalculates local bounds when modified [Jolt/Physics/Collision/Shape/MutableCompoundShape.cpp:108-150](). It can also adjust the center of mass when children are added [Jolt/Physics/Collision/Shape/MutableCompoundShape.cpp:71-106]().

**Sources:** [Jolt/Physics/Collision/Shape/CompoundShape.h:52](), [Jolt/Physics/Collision/Shape/MutableCompoundShape.cpp:71-150]()

### Decorated Shapes
Decorators wrap a single child shape to modify its transform or properties [Jolt/Physics/Collision/Shape/DecoratedShape.h:35]().
*   **RotatedTranslatedShape**: Applies a fixed rotation and translation to the child [Jolt/Physics/Collision/Shape/RotatedTranslatedShape.h:38]().
*   **ScaledShape**: Applies non-uniform scaling [Jolt/Physics/Collision/Shape/ScaledShape.h:35]().
*   **OffsetCenterOfMassShape**: Shifts the center of mass relative to the geometry [Jolt/Physics/Collision/Shape/OffsetCenterOfMassShape.h:34]().

**Sources:** [Jolt/Physics/Collision/Shape/DecoratedShape.h:35](), [Jolt/Physics/Collision/Shape/RotatedTranslatedShape.h:38-52]()

## Center of Mass and Coordinate Spaces

Jolt shapes are centered around their **Center of Mass (COM)**. 
1.  **Local Space**: The space the shape was originally authored in.
2.  **COM Space**: The space where the origin (0,0,0) is the shape's center of mass.

When a shape is created (e.g., `ConvexHullShape`), it calculates its COM and shifts all internal data so that the COM is at the origin [Jolt/Physics/Collision/Shape/ConvexHullShape.cpp:82-83](). The function `GetCenterOfMass()` returns the offset from the authored local space to the new COM space [Jolt/Physics/Collision/Shape/Shape.h:193-193]().

**Sources:** [Jolt/Physics/Collision/Shape/Shape.h:193-193](), [Jolt/Physics/Collision/Shape/ConvexHullShape.cpp:82-83]()

## Sub-Shape IDs and Materials

### Sub-Shape IDs
A `SubShapeID` is a bit-field used to identify a specific leaf shape within a complex hierarchy (like a specific triangle in a `MeshShape` or a child in a `CompoundShape`) [Jolt/Physics/Collision/Shape/Shape.h:31](). 
*   As a collision query traverses down a tree, it "pushes" bits into the ID using a `SubShapeIDCreator` [Jolt/Physics/Collision/Shape/Shape.h:30]().
*   `GetSubShapeIDBitsRecursive()` returns the total bits required for a shape's hierarchy [Jolt/Physics/Collision/Shape/Shape.h:203-203](). Compound shapes accumulate bits from their children [Jolt/Physics/Collision/Shape/CompoundShape.cpp:117-124]().

### Physics Materials
Shapes can associate `PhysicsMaterial` with sub-shapes. 
*   `GetMaterial(SubShapeID)` retrieves the material for a specific part of the shape [Jolt/Physics/Collision/Shape/Shape.h:218-218]().
*   Compound shapes pass this call down to the relevant sub-shape [Jolt/Physics/Collision/Shape/CompoundShape.cpp:126-134]().
*   Materials are referenced via `RefConst<PhysicsMaterial>` to allow sharing across shapes [Jolt/Physics/Collision/Shape/Shape.h:51]().

**Sources:** [Jolt/Physics/Collision/Shape/Shape.h:30-51](), [Jolt/Physics/Collision/Shape/Shape.h:203-218](), [Jolt/Physics/Collision/Shape/CompoundShape.cpp:117-134]()

## Memory Management and Referencing

Shapes are typically immutable once created and are designed to be shared.
*   **RefConst<Shape>**: Shapes are typically held via `ShapeRefC` (`RefConst<Shape>`), ensuring they are reference-counted and cannot be modified while in use by the physics system [Jolt/Physics/Collision/Shape/Shape.h:49]().
*   **TransformedShape**: A lightweight structure that combines a `Shape` pointer with a world-space position and rotation [Jolt/Physics/Collision/TransformedShape.h:25-32](). It is used for collision queries after a body has been locked.

**Sources:** [Jolt/Physics/Collision/Shape/Shape.h:49-50](), [Jolt/Physics/Collision/TransformedShape.h:25-32]()

---

# Page: Collision Detection Pipeline

# Collision Detection Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/AABBTree/AABBTreeBuilder.cpp
- Jolt/AABBTree/AABBTreeBuilder.h
- Jolt/Core/ByteBuffer.h
- Jolt/Core/Color.cpp
- Jolt/Core/FixedSizeFreeList.h
- Jolt/Core/FixedSizeFreeList.inl
- Jolt/Core/NonCopyable.h
- Jolt/Core/Result.h
- Jolt/Core/UnorderedMap.h
- Jolt/Core/UnorderedSet.h
- Jolt/Geometry/ClipPoly.h
- Jolt/Geometry/ClosestPoint.h
- Jolt/Geometry/EPAConvexHullBuilder.h
- Jolt/Geometry/EPAPenetrationDepth.h
- Jolt/Geometry/GJKClosestPoint.h
- Jolt/Geometry/Plane.h
- Jolt/Math/Trigonometry.h
- Jolt/Physics/Body/BodyActivationListener.h
- Jolt/Physics/Collision/BroadPhase/BroadPhase.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseBruteForce.cpp
- Jolt/Physics/Collision/BroadPhase/BroadPhaseBruteForce.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp
- Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseQuery.h
- Jolt/Physics/Collision/BroadPhase/QuadTree.cpp
- Jolt/Physics/Collision/BroadPhase/QuadTree.h
- Jolt/Physics/Collision/CollideConvexVsTriangles.cpp
- Jolt/Physics/Collision/CollideShapeVsShapePerLeaf.h
- Jolt/Physics/Collision/CollideSphereVsTriangles.cpp
- Jolt/Physics/Collision/CollisionCollector.h
- Jolt/Physics/Collision/InternalEdgeRemovingCollector.h
- Jolt/Physics/Collision/NarrowPhaseQuery.cpp
- Jolt/Physics/Collision/NarrowPhaseQuery.h
- Jolt/Physics/Collision/Shape/HeightFieldShape.cpp
- Jolt/Physics/Collision/Shape/HeightFieldShape.h
- Jolt/Physics/Collision/Shape/MeshShape.cpp
- Jolt/Physics/Collision/Shape/MeshShape.h
- Jolt/Physics/PhysicsStepListener.h
- Jolt/Physics/SoftBody/SoftBodyShape.cpp
- Samples/Tests/ConvexCollision/EPATest.cpp
- Samples/Tests/ConvexCollision/InteractivePairsTest.cpp
- Samples/Tests/General/EnhancedInternalEdgeRemovalTest.cpp
- Samples/Tests/General/EnhancedInternalEdgeRemovalTest.h
- Samples/Tests/General/SimCollideBodyVsBodyTest.cpp
- Samples/Tests/General/SimCollideBodyVsBodyTest.h
- Samples/Tests/Shapes/HeightFieldShapeTest.cpp
- Samples/Tests/Shapes/HeightFieldShapeTest.h
- Samples/Tests/Shapes/MutableCompoundShapeTest.cpp
- UnitTests/Geometry/ClosestPointTests.cpp
- UnitTests/Geometry/EPATests.cpp
- UnitTests/Geometry/PlaneTests.cpp
- UnitTests/Math/EigenValueSymmetricTests.cpp
- UnitTests/Math/HalfFloatTests.cpp
- UnitTests/Math/MathTests.cpp
- UnitTests/Math/TrigonometryTests.cpp
- UnitTests/Physics/CollideShapeTests.cpp
- UnitTests/Physics/HeightFieldShapeTests.cpp
- UnitTests/Physics/MotionQualityLinearCastTests.cpp

</details>



This page covers the two-phase collision system: the **broad phase** (`BroadPhaseQuadTree`, `QuadTree`) that efficiently culls the body-pair search space using spatial acceleration, and the **narrow phase** (`NarrowPhaseQuery`, `CollisionDispatch`) that computes exact contact geometry using GJK, EPA, and per-triangle algorithms.

For the shape types that feed into this pipeline, see [Shape System and Hierarchy](#2.4). For how narrow-phase results are converted into velocity constraints, see [Contact Constraint System](#2.7). For filtering bodies by layer and group, see [Collision Filtering and Layers](#4.3).

---

## Broad Phase

The broad phase reduces the O(n²) body-pair comparison problem by maintaining a spatial acceleration structure over body world-space AABBs.

### BroadPhaseQuadTree Architecture

`BroadPhaseQuadTree` (in `Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h`) is the concrete implementation of the `BroadPhase` interface. It manages one `QuadTree` instance per `BroadPhaseLayer`, all sharing a single `FixedSizeFreeList<Node>` node allocator (`mAllocator`). [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h:32-60]()

**Initialization** via `BroadPhaseQuadTree::Init()` allocates `mNumLayers` `QuadTree` instances into `mLayers[]` and reserves `mTracking[]` (indexed by body index) for per-body metadata. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:19-56]()

| `Tracking` field | Description |
|---|---|
| `mBroadPhaseLayer` | Which `QuadTree` (`mLayers[]`) the body lives in |
| `mObjectLayer` | Object layer for pair filtering during `FindCollidingPairs` |
| `mBodyLocation` | Encoded `(nodeIndex << 2 | childSlot)` locating the body in its tree |

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:19-56](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h:32-56](), [Jolt/Physics/Collision/BroadPhase/QuadTree.h:137-163]()

---

### QuadTree Node Internals

`QuadTree` (in `Jolt/Physics/Collision/BroadPhase/QuadTree.h`) is a quad-branching AABB tree. Every `Node` stores AABB data for up to four children in SOA (Structure of Arrays) layout: [Jolt/Physics/Collision/BroadPhase/QuadTree.h:29-50]()

```cpp
// SOA layout for SIMD processing
float mBoundsMinX[4], mBoundsMinY[4], mBoundsMinZ[4];
float mBoundsMaxX[4], mBoundsMaxY[4], mBoundsMaxZ[4];
```

This allows traversal rays or AABBs to be tested against all four children simultaneously using SIMD operations. [Jolt/Physics/Collision/BroadPhase/QuadTree.cpp:32-50]()

Each child slot holds a `NodeID` encoding either:
- A **body ID** (leaf): bit `BodyID::cBroadPhaseBit` is unset [Jolt/Physics/Collision/BroadPhase/QuadTree.h:46-49]()
- A **node index** (internal node): bit `BodyID::cBroadPhaseBit` is set [Jolt/Physics/Collision/BroadPhase/QuadTree.h:46-49]()

**Live AABB updates:** When a body moves, `EncapsulateChildBounds()` is used to atomically widen each ancestor's bounds using `AtomicMin`/`AtomicMax`. [Jolt/Physics/Collision/BroadPhase/QuadTree.cpp:108-117]() Bounds never shrink during live updates — they only tighten during the next `UpdatePrepare` rebuild. This design allows queries to run concurrently with body movements.

Sources: [Jolt/Physics/Collision/BroadPhase/QuadTree.h:25-139](), [Jolt/Physics/Collision/BroadPhase/QuadTree.cpp:29-117]()

---

### Double-Buffered Update Cycle

`QuadTree` maintains **two root slots** (`mRootNode[2]`) so queries can operate against the current tree while a new tree is being built into the alternate slot. `mRootNodeIndex` identifies which slot is live. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:149-150]()

**Diagram: QuadPhase Update Cycle (Code Entity View)**

```mermaid
sequenceDiagram
    participant PS as "PhysicsSystem"
    participant BPQT as "BroadPhaseQuadTree"
    participant QT as "QuadTree"
    PS->>BPQT: "LockModifications()\n→ acquires mUpdateMutex"
    PS->>BPQT: "UpdatePrepare()"
    BPQT->>QT: "UpdatePrepare()\n→ Rebuilds into mRootNode[mRootNodeIndex ^ 1]"
    PS->>BPQT: "UpdateFinalize()"
    BPQT->>QT: "UpdateFinalize()\n→ mRootNodeIndex = mRootNodeIndex ^ 1"
    BPQT->>BPQT: "mQueryLockIdx = mQueryLockIdx ^ 1"
    PS->>BPQT: "UnlockModifications()"
    PS->>BPQT: "FrameSync()\n→ mQueryLocks[mQueryLockIdx ^ 1].lock()\n→ DiscardOldTree()"
```

**`UpdatePrepare()` internals:**

1. Walks the current tree, collecting all body leaves and any "unchanged" subtree roots. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:123-134]()
2. Rebuilds the tree into the alternate slot using a top-down or bottom-up approach depending on the number of changes.
3. Freed old nodes are batched and released during `DiscardOldTree()`. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:62-70]()

**Locking model:**

| Lock | Mode | Purpose |
|---|---|---|
| `mUpdateMutex` | exclusive | Held during `LockModifications` / `UnlockModifications`; prevents concurrent tree rebuilds [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:100-104]() |
| `mQueryLocks[mQueryLockIdx]` | shared | Held by all active queries against the current tree [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:149-150]() |
| `mQueryLocks[mQueryLockIdx ^ 1]` | exclusive | Acquired in `FrameSync()` to wait for all stale-tree queries to complete [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:62-70]() |

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:58-156](), [Jolt/Physics/Collision/BroadPhase/QuadTree.h:172-180]()

---

### Body Addition and Removal

**Batch addition (recommended path):**
`AddBodiesPrepare` sorts bodies by layer and calls `QuadTree::AddBodiesPrepare`. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:158-190]() `AddBodiesFinalize` then shared-locks the update mutex and updates the tree. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:213-240]()

**Removal:** `RemoveBodies()` reads `mTracking[bodyID].mBodyLocation` to locate the body's slot in the `QuadTree` and invalidates it. [Jolt/Physics/Collision/BroadPhase/QuadTree.cpp:137-144]()

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:158-420]()

---

## Narrow Phase

The narrow phase receives candidate bodies from the broad phase and computes exact contact geometry.

**Diagram: Narrow Phase Architecture (Code Entity View)**

```mermaid
graph TD
    NPQ["NarrowPhaseQuery\n(NarrowPhaseQuery.cpp)"]
    NPQ -->|"1. broad phase candidates"| BPQ["BroadPhaseQuery\n(BroadPhaseQuery.h)"]
    BPQ -->|"2. candidate BodyID list"| BL["BodyLockRead\n(PhysicsLock.h)"]
    BL -->|"3. extract"| TS["TransformedShape\n(TransformedShape.h)"]
    TS -->|"4. delegate"| CD["CollisionDispatch\n(CollisionDispatch.h)"]
    CD -->|"5. pair lookup"| ALGO["GJK/EPA\n(EPAPenetrationDepth.h)"]
    ALGO -->|"6. AddHit()"| COL["CollisionCollector\n(CollisionCollector.h)"]
```

Sources: [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:19-81](), [Jolt/Physics/Collision/NarrowPhaseQuery.h:7-15]()

---

### NarrowPhaseQuery API

`NarrowPhaseQuery` (in `Jolt/Physics/Collision/NarrowPhaseQuery.h`) methods accept broad-phase and object-layer filters, a body filter, and optionally a shape filter. [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:19-153]()

| Method | Result type | Notes |
|---|---|---|
| `CastRay(RRayCast, RayCastResult, ...)` | single closest hit | Returns `bool`; updates `ioHit.mFraction` [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:19-81]() |
| `CastRay(RRayCast, RayCastSettings, CastRayCollector, ...)` | multiple hits via collector | Supports back-face mode [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:83-151]() |
| `CollidePoint(RVec3, CollidePointCollector, ...)` | point containment tests | [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:153-180]() |

Sources: [Jolt/Physics/Collision/NarrowPhaseQuery.h:1-80](), [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:1-350]()

---

### CollisionDispatch

`CollisionDispatch` (in `Jolt/Physics/Collision/CollisionDispatch.h`) is a static dispatch table indexed by shape types.

- **Dispatch:** `sCollideShapeVsShape` resolves shape pairs. [Jolt/Physics/Collision/CollisionDispatch.h:9-30]()
- **Convex vs Convex:** Uses `EPAPenetrationDepth`. [Jolt/Geometry/EPAPenetrationDepth.h:36-40]()
- **Convex vs Mesh/HeightField:** Uses `CollideConvexVsTriangles`. [Jolt/Physics/Collision/Shape/MeshShape.cpp:15-23](), [Jolt/Physics/Collision/Shape/HeightFieldShape.cpp:16-24]()
- **Sphere vs Mesh/HeightField:** Uses `CollideSphereVsTriangles`. [Jolt/Physics/Collision/Shape/MeshShape.cpp:16-16](), [Jolt/Physics/Collision/Shape/HeightFieldShape.cpp:19-19]()

Sources: [Jolt/Physics/Collision/CollisionDispatch.h:9-30](), [Jolt/Physics/Collision/Shape/MeshShape.cpp:15-23](), [Jolt/Physics/Collision/Shape/HeightFieldShape.cpp:16-24]()

---

### CollisionCollector

`CollisionCollector` (in `Jolt/Physics/Collision/CollisionCollector.h`) is the callback interface. [Jolt/Physics/Collision/CollisionCollector.h:20-24]()

| Alias | `ResultType` | Typical use |
|---|---|---|
| `CastRayCollector` | `RayCastResult` | Ray queries [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:83-84]() |
| `CollideShapeCollector` | `CollideShapeResult` | Shape overlap [Jolt/Physics/Collision/InternalEdgeRemovingCollector.h:24-24]() |

`GetEarlyOutFraction()` allows the query to prune results further than the current closest hit. [Jolt/Physics/Collision/NarrowPhaseQuery.cpp:64-64]()

Sources: [Jolt/Physics/Collision/CollisionCollector.h:1-120]()

---

## Core Algorithms

### GJK + EPA (EPAPenetrationDepth)

`EPAPenetrationDepth` (in `Jolt/Geometry/EPAPenetrationDepth.h`) computes penetration depth between two convex shapes. [Jolt/Geometry/EPAPenetrationDepth.h:36-40]()

**Step 1 — GJK (`GetPenetrationDepthStepGJK`):**
Finds the closest points between shapes excluding their convex radii. [Jolt/Geometry/EPAPenetrationDepth.h:104-134]()

**Step 2 — EPA (`GetPenetrationDepthStepEPA`):**
If GJK detects an overlap, EPA builds a convex hull in Minkowski space to find the minimal penetration vector. [Jolt/Geometry/EPAPenetrationDepth.h:149-160]()

Sources: [Jolt/Geometry/EPAPenetrationDepth.h:36-420](), [Jolt/Geometry/EPAConvexHullBuilder.h:24-100]()

---

### ClosestPoint Namespace

`ClosestPoint` (in `Jolt/Geometry/ClosestPoint.h`) provides geometric primitives: [Jolt/Geometry/ClosestPoint.h:10-15]()

| Function | Description |
|---|---|
| `GetBaryCentricCoordinates` | Computes coordinates on lines/triangles [Jolt/Geometry/ClosestPoint.h:15-125]() |
| `GetClosestPointOnLine` | Closest point on segment AB [Jolt/Geometry/ClosestPoint.h:129-151]() |
| `GetClosestPointOnTriangle` | Closest point on triangle ABC [Jolt/Geometry/ClosestPoint.h:157-220]() |

Sources: [Jolt/Geometry/ClosestPoint.h:1-220]()

---

### Ghost Contact Elimination (InternalEdgeRemovingCollector)

`InternalEdgeRemovingCollector` (in `Jolt/Physics/Collision/InternalEdgeRemovingCollector.h`) filters out 'ghost collisions' from mesh internal edges using contact normal analysis. [Jolt/Physics/Collision/InternalEdgeRemovingCollector.h:19-24]()

**Algorithm:**
1. **Immediate Chain:** If the contact normal aligns with the triangle normal, the hit is forwarded and its vertices are "voided". [Jolt/Physics/Collision/InternalEdgeRemovingCollector.h:116-133]()
2. **Delayed Processing:** Hits not aligned with the triangle normal are stored in `mDelayedResults`. [Jolt/Physics/Collision/InternalEdgeRemovingCollector.h:136-137]()
3. **Flush:** Delayed hits are sorted by depth. If a hit point lies on a "voided" feature, it is discarded. [Jolt/Physics/Collision/InternalEdgeRemovingCollector.h:140-160]()

Sources: [Jolt/Physics/Collision/InternalEdgeRemovingCollector.h:20-200]()

---

# Page: Island Building and Parallel Solving

# Island Building and Parallel Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Docs/PhysicsSystemUpdate.drawio
- Docs/PhysicsSystemUpdate.svg
- Jolt/Physics/Constraints/CalculateSolverSteps.h
- Jolt/Physics/Constraints/ContactConstraintManager.cpp
- Jolt/Physics/Constraints/ContactConstraintManager.h
- Jolt/Physics/Constraints/TwoBodyConstraint.cpp
- Jolt/Physics/IslandBuilder.cpp
- Jolt/Physics/IslandBuilder.h
- Jolt/Physics/LargeIslandSplitter.cpp
- Jolt/Physics/LargeIslandSplitter.h
- Jolt/Physics/PhysicsSystem.cpp
- Jolt/Physics/PhysicsSystem.h
- Jolt/Physics/PhysicsUpdateContext.h
- UnitTests/Physics/PhysicsTests.cpp

</details>



This page covers how `IslandBuilder` groups active rigid bodies, constraints, and contacts into independent simulation islands using a lock-free union-find algorithm; how `IslandBuilder::Finalize` produces sorted island lists; how `LargeIslandSplitter` subdivides oversized islands for concurrent solver execution using a `SplitMask`; how `CalculateSolverSteps` determines per-island iteration counts; and how all of this feeds the velocity and position constraint solve jobs.

For the constraint types and motor settings solved each frame, see [2.8](). For contact manifold setup and the contact callback sequence, see [2.7](). For the full simulation update job pipeline, see [2.1]().

---

## Simulation Islands

A simulation island is a maximal set of active bodies connected — directly or transitively — through contacts or constraints. Bodies in disjoint islands cannot influence each other, so each island can be solved independently. This independence is the primary source of parallelism in the constraint solver.

Only active (non-sleeping) bodies form island members. Static and kinematic bodies may anchor an island boundary but do not become members themselves; they are referenced by `MotionProperties::cInactiveIndex` [Jolt/Physics/IslandBuilder.cpp:158-164]() in the union-find.

---

## IslandBuilder: Concurrent Union-Find

`IslandBuilder` [Jolt/Physics/IslandBuilder.h:18-142]() groups bodies into islands using a lock-free union-find (disjoint-set) structure where each active body tracks the lowest-indexed body it is connected to.

### Lifetime and Allocation

`IslandBuilder::Init` [Jolt/Physics/IslandBuilder.cpp:32-41]() is called once from `PhysicsSystem::Init` [Jolt/Physics/PhysicsSystem.cpp:99]() and permanently allocates `mBodyLinks`, one entry per possible active body. All other arrays are `TempAllocator` allocations that live for exactly one simulation step, allocated by `PrepareContactConstraints` [Jolt/Physics/IslandBuilder.cpp:43-65]() and `PrepareNonContactConstraints` [Jolt/Physics/IslandBuilder.cpp:67-83]() and freed by `ResetIslands` [Jolt/Physics/IslandBuilder.cpp:73]().

### Internal Data Structures

| Array | Lifetime | Element | Purpose |
|---|---|---|---|
| `mBodyLinks` | Permanent | `BodyLink { atomic<uint32> mLinkedTo; uint32 mIslandIndex; }` | Union-find parent pointers; reset to identity by `BuildBodyIslands` each step. [Jolt/Physics/IslandBuilder.h:92-98]() |
| `mConstraintLinks` | Per-step (temp) | `uint32` | Per-constraint: active-body index of the lower-indexed body it involves. [Jolt/Physics/IslandBuilder.h:102]() |
| `mContactLinks` | Per-step (temp) | `uint32` | Per-contact: active-body index of the lower-indexed body it involves. [Jolt/Physics/IslandBuilder.h:103]() |
| `mBodyIslands` | Per-step (temp) | `BodyID` | Final output: body IDs grouped by island. [Jolt/Physics/IslandBuilder.h:106]() |
| `mBodyIslandEnds` | Per-step (temp) | `uint32` | End offset in `mBodyIslands` per island. [Jolt/Physics/IslandBuilder.h:107]() |
| `mConstraintIslands` | Per-step (temp) | `uint32` | Final output: constraint indices grouped by island. [Jolt/Physics/IslandBuilder.h:109]() |
| `mContactIslands` | Per-step (temp) | `uint32` | Final output: contact indices grouped by island. [Jolt/Physics/IslandBuilder.h:112]() |
| `mIslandsSorted` | Per-step (temp) | `uint32` | Island indices sorted by descending constraint+contact count. [Jolt/Physics/IslandBuilder.h:115]() |
| `mNumPositionSteps` | Per-step (temp) | `uint8` | Per-island position iteration count (written by `CalculateSolverSteps`). [Jolt/Physics/IslandBuilder.h:117]() |

Sources: [Jolt/Physics/IslandBuilder.h:92-129](), [Jolt/Physics/IslandBuilder.cpp:32-83]()

### Linking Phase (Concurrent)

Three functions are called from multiple threads simultaneously during the step:

**`LinkBodies(inFirst, inSecond)`** [Jolt/Physics/IslandBuilder.cpp:99-156]() — The union-find merge operation. Both indices are active-body indices. The algorithm finds the root of each body's chain via `GetLowestBodyIndex` [Jolt/Physics/IslandBuilder.cpp:86-97]() (a pointer-following loop), then atomically links the higher root to the lower root using `compare_exchange_weak`. If the CAS fails (another thread reparented the node), the search restarts. After a successful link, path compression applies `AtomicMin` on `mBodyLinks[inFirst].mLinkedTo` and `mBodyLinks[inSecond].mLinkedTo` to shorten future traversals.

**`LinkConstraint(inConstraintIndex, inIndexInActiveBodyList)`** [Jolt/Physics/IslandBuilder.cpp:158-164]() — Stores the active-body index into `mConstraintLinks[inConstraintIndex]`.

**`LinkContact(inContactIndex, inIndexInActiveBodyList)`** [Jolt/Physics/IslandBuilder.cpp:166-172]() — Stores the active-body index into `mContactLinks[inContactIndex]`.

Constraint linking is driven by `TwoBodyConstraint::BuildIslands` [Jolt/Physics/Constraints/TwoBodyConstraint.cpp:23-57](), which calls `IslandBuilder::LinkBodies` if both bodies are dynamic and `IslandBuilder::LinkConstraint` to associate the constraint with the island. Contact linking is driven by `ContactConstraintManager::AddContactConstraint` [Jolt/Physics/Constraints/TwoBodyConstraint.cpp:9]().

Sources: [Jolt/Physics/IslandBuilder.cpp:99-172](), [Jolt/Physics/Constraints/TwoBodyConstraint.cpp:23-57]()

### Finalize Phase

`IslandBuilder::Finalize` [Jolt/Physics/IslandBuilder.h:43]() is single-threaded and called from `JobFinalizeIslands` [Jolt/Physics/PhysicsSystem.cpp:56](). It performs three steps:

1. **`BuildBodyIslands`** [Jolt/Physics/IslandBuilder.cpp:85]() — Iterates all active bodies, resolves each to its union-find root, assigns `mIslandIndex` to each `BodyLink`, fills `mBodyIslands` and `mBodyIslandEnds`.
2. **`BuildConstraintIslands`** [Jolt/Physics/IslandBuilder.cpp:86]() — Reads `mConstraintLinks` and `mContactLinks`, looks up each entry's island index, and fills the per-island constraint and contact lists.
3. **`SortIslands`** [Jolt/Physics/IslandBuilder.cpp:89]() — Runs `QuickSort` on `mIslandsSorted` [Jolt/Physics/IslandBuilder.h:115](), ordering island indices by descending constraint + contact count.

**Diagram — `IslandBuilder` Data Flow**

```mermaid
flowchart TD
    BL["IslandBuilder::mBodyLinks[]\nBodyLink per active body\nlock-free union-find roots"]
    CL["IslandBuilder::mConstraintLinks[]\nLinkConstraint() per active constraint"]
    CTL["IslandBuilder::mContactLinks[]\nLinkContact() per contact"]

    FIN["IslandBuilder::Finalize()"]

    BI["IslandBuilder::mBodyIslands[]\nBodyID grouped by island"]
    BIE["IslandBuilder::mBodyIslandEnds[]\nuint32 end offset per island"]
    CI["IslandBuilder::mConstraintIslands[]\nconstraint indices by island"]
    CO["IslandBuilder::mContactIslands[]\ncontact indices by island"]
    IS["IslandBuilder::mIslandsSorted[]\nisland indices descending by size"]
    NPS["IslandBuilder::mNumPositionSteps[]\nuint8 per island"]

    BL --> FIN
    CL --> FIN
    CTL --> FIN
    FIN -->|"BuildBodyIslands"| BI
    FIN -->|"BuildBodyIslands"| BIE
    FIN -->|"BuildConstraintIslands"| CI
    FIN -->|"BuildConstraintIslands"| CO
    FIN -->|"SortIslands"| IS
    IS -->|"used during"| NPS
```

Sources: [Jolt/Physics/IslandBuilder.h](), [Jolt/Physics/IslandBuilder.cpp]()

---

## Job Pipeline

The diagram below shows where island building sits in the `PhysicsSystem::Update` job graph.

**Diagram — Island Building and Solve Job Dependencies**

```mermaid
flowchart TD
    DAC["JobDetermineActiveConstraints\nConstraintManager::GetActiveConstraints"]

    BIFC["JobBuildIslandsFromConstraints\nIslandBuilder::PrepareNonContactConstraints\nTwoBodyConstraint::BuildIslands"]

    SVC["JobSetupVelocityConstraints\nPhysicsSystem.cpp:53"]

    FC0["JobFindCollisions\nContactConstraintManager::AddContactConstraint\nIslandBuilder::LinkContact"]

    FI["JobFinalizeIslands\nIslandBuilder::Finalize\nLargeIslandSplitter::Prepare\nCalculateSolverSteps"]

    SVeC["JobSolveVelocityConstraints\nPhysicsSystem.cpp:60\nSolve iterations per island"]

    ITV["JobIntegrateVelocity\nPhysicsSystem.cpp:62"]

    SPC["JobSolvePositionConstraints\nPhysicsSystem.cpp:65\nPosition iterations per island"]

    DAC --> BIFC
    DAC --> SVC
    BIFC --> FI
    FC0 --> FI
    SVC --> SVeC
    FI --> SVeC
    SVeC --> ITV
    ITV --> SPC
```

Sources: [Jolt/Physics/PhysicsSystem.cpp:49-71](), [Jolt/Physics/PhysicsUpdateContext.h:96-97]()

---

## LargeIslandSplitter: Intra-Island Parallelism

Small islands are solved by a single job. Islands where the total number of constraints + contacts exceeds a threshold are handed to `LargeIslandSplitter` [Jolt/Physics/LargeIslandSplitter.h]() so that multiple jobs can process different parts of the same island in parallel.

### SplitMask Mechanism

Each active body within a large island is assigned to a parallel slot. Each constraint or contact is classified into a **parallel split** (both endpoints in the same slot) or a **non-parallel split** (`cNonParallelSplitIdx = 31`) [Jolt/Physics/LargeIslandSplitter.cpp:38-64]().

### `Splits::FetchNextBatch` Protocol

Progress is tracked by a single 64-bit atomic `mStatus` encoding current iteration, split index, and item offset [Jolt/Physics/LargeIslandSplitter.cpp:19-55](). Solver jobs claim ranges of items via `FetchNextBatch`.

| `EStatus` | Meaning |
|---|---|
| `WaitingForBatch` | Current split is not yet available; retry later. |
| `BatchRetrieved` | Output ranges for constraints/contacts are valid. |
| `AllBatchesDone` | All solver iterations for this island are complete. |

Sources: [Jolt/Physics/LargeIslandSplitter.cpp:19-121]()

---

## CalculateSolverSteps

`CalculateSolverSteps` determines the number of velocity and position solver iterations to use for a given island, resolving overrides from `ConstraintSettings` against global `PhysicsSettings`.

### Algorithm

The system accumulates step counts across all constraints in an island. If any constraint has an override, the island uses the maximum override value found. If any constraint uses the default (override of 0), the global default from `PhysicsSettings` is factored in via `mApplyDefaultVelocity` [Jolt/Physics/Constraints/CalculateSolverSteps.h:58-73]().

**Diagram — `CalculateSolverSteps` Decision Flow**

```mermaid
flowchart TD
    A["Iterate island constraints"]
    B["GetNumVelocityStepsOverride()"]
    C{"override == 0?"}
    D["mApplyDefaultVelocity = true"]
    E["mNumVelocitySteps = max(current, override)"]
    G["Finalize()"]
    H{"mApplyDefaultVelocity?"}
    I["mNumVelocitySteps = max(current, mSettings.mNumVelocitySteps)"]
    K["Final iteration count"]

    A --> B --> C
    C -->|"yes"| D --> G
    C -->|"no"| E --> G
    G --> H
    H -->|"yes"| I --> K
    H -->|"no"| K
```

Sources: [Jolt/Physics/Constraints/CalculateSolverSteps.h:17-80](), [Jolt/Physics/Constraints/TwoBodyConstraint.cpp:23-57]()

---

## Velocity and Position Solve Loops

After `JobFinalizeIslands`, solver jobs claim islands by atomically incrementing `mSolveVelocityConstraintsNextIsland` [Jolt/Physics/PhysicsUpdateContext.h:96]().

1. **Warm-start** — Applies previous frame's stored impulses.
2. **Velocity iterations** — Solves constraints for `mNumVelocitySteps`.
3. **Integrate Velocity** — Updates body positions based on solved velocities [Jolt/Physics/PhysicsSystem.cpp:62]().
4. **Position iterations** — Corrects penetration for `mNumPositionSteps` [Jolt/Physics/PhysicsSystem.cpp:65]().

Sources: [Jolt/Physics/PhysicsSystem.cpp:60-65](), [Jolt/Physics/PhysicsUpdateContext.h:96-97](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:133]()

---

# Page: Contact Constraint System

# Contact Constraint System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/LockFreeHashMap.h
- Jolt/Core/LockFreeHashMap.inl
- Jolt/Physics/Body/Body.inl
- Jolt/Physics/Collision/ContactListener.h
- Jolt/Physics/Collision/EstimateCollisionResponse.cpp
- Jolt/Physics/Collision/EstimateCollisionResponse.h
- Jolt/Physics/Constraints/ConstraintPart/AngularFrictionConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/ContactConstraintPart.h
- Jolt/Physics/Constraints/ContactConstraintManager.cpp
- Jolt/Physics/Constraints/ContactConstraintManager.h
- Jolt/Physics/PhysicsSystem.cpp
- Jolt/Physics/PhysicsSystem.h
- Samples/Tests/General/ContactListenerTest.cpp
- Samples/Tests/General/ContactListenerTest.h
- Samples/Tests/General/ConveyorBeltTest.cpp
- Samples/Tests/General/ConveyorBeltTest.h
- Samples/Tests/General/SensorTest.cpp
- Samples/Tests/General/SensorTest.h
- Samples/Utils/ContactListenerImpl.cpp
- UnitTests/LoggingContactListener.h
- UnitTests/Physics/ContactListenerTests.cpp
- UnitTests/Physics/EstimateCollisionResponseTest.cpp
- UnitTests/Physics/PhysicsTests.cpp
- UnitTests/Physics/SensorTests.cpp

</details>



The Contact Constraint System manages all collision response between bodies in the physics simulation. It maintains a cache of contact points between body pairs, generates contact constraints from collision detection results, and solves these constraints to prevent penetration and apply friction. This system is responsible for warm starting (reusing impulses from previous frames), managing contact lifecycles, and invoking contact listener callbacks.

For information about detecting collisions between bodies, see [Collision Detection Pipeline](#2.5). For information about user-defined constraints like hinges and sliders, see [User Constraints and Motors](#2.8).

## System Overview

The contact constraint system operates in two main phases within each physics update:

1.  **Contact Generation Phase**: Collision detection produces contact manifolds which are converted into contact constraints and cached.
2.  **Constraint Solving Phase**: Contact constraints are solved iteratively to compute impulses that prevent penetration and apply friction.

Title: Contact Data Flow
```mermaid
graph TB
    subgraph "Contact Generation (Collision Detection)"
        CD["Collision Detection<br/>JobFindCollisions"]
        AddPair["ContactConstraintManager::AddBodyPair<br/>Create cache entry"]
        AddConstraint["ContactConstraintManager::AddContactConstraint<br/>Generate constraint"]
        Cache["ManifoldCache<br/>Write Buffer"]
    end
    
    subgraph "Constraint Solving (Integration)"
        WarmStart["ContactConstraintManager::WarmStartVelocityConstraints<br/>Apply previous impulses"]
        SolveVel["ContactConstraintManager::SolveVelocityConstraints<br/>Iterative solver"]
        SolvePos["ContactConstraintManager::SolvePositionConstraints<br/>Fix drift"]
    end
    
    subgraph "Contact Lifecycle"
        Validate["ContactListener::OnContactValidate"]
        Added["ContactListener::OnContactAdded"]
        Persist["ContactListener::OnContactPersisted"]
        Remove["ContactListener::OnContactRemoved"]
    end
    
    CD --> AddPair
    AddPair --> AddConstraint
    AddConstraint --> Cache
    AddConstraint --> Validate
    Validate --> Added
    Validate --> Persist
    
    Cache --> WarmStart
    WarmStart --> SolveVel
    SolveVel --> SolvePos
    
    SolvePos --> Remove
```
**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.h:27-30](), [Jolt/Physics/PhysicsSystem.cpp:174-678]()

## Core Components

### ContactConstraintManager

The `ContactConstraintManager` class [Jolt/Physics/Constraints/ContactConstraintManager.h:32-349]() is the central component that orchestrates all contact constraint operations. It is initialized via `PhysicsSystem::Init` [Jolt/Physics/PhysicsSystem.cpp:95-96]() and manages the manifold cache, contact listener, and constraint solving logic.

Title: ContactConstraintManager Internals
```mermaid
graph LR
    subgraph "ContactConstraintManager"
        Cache["ManifoldCache<br/>mCache[2]<br/>Read/Write buffers"]
        Constraints["ContactConstraint[]<br/>mConstraints<br/>Current frame"]
        Listener["ContactListener*<br/>mContactListener<br/>Callbacks"]
        Settings["PhysicsSettings<br/>Configuration"]
    end
    
    subgraph "Per-Frame Data"
        WriteIdx["mCacheWriteIdx<br/>Active write buffer"]
        NumConstraints["mNumConstraints<br/>Constraint count"]
    end
    
    Cache -.swap.-> WriteIdx
    Constraints --> NumConstraints
    Listener --> Settings
```
**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.h:32-95](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1-50]()

### ManifoldCache Structure

The manifold cache uses a dual-buffer system with lock-free hash maps to store contact information across frames. The system maintains two complete caches and swaps between them each frame via `FinalizeContactCacheAndCallContactPointRemovedCallbacks` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:652-724]().

| Component | Type | Purpose |
| :--- | :--- | :--- |
| `mCachedManifolds` | `ManifoldMap` | Hash map of `SubShapeIDPair` → `CachedManifold` [Jolt/Physics/Constraints/ContactConstraintManager.h:284]() |
| `mCachedBodyPairs` | `BodyPairMap` | Hash map of `BodyPair` → `CachedBodyPair` [Jolt/Physics/Constraints/ContactConstraintManager.h:285]() |
| `mAllocator` | `LFHMAllocator` | Lock-free allocator for hash map entries [Jolt/Physics/Constraints/ContactConstraintManager.h:287]() |
| `mCacheWriteIdx` | `uint` | Index (0 or 1) indicating which buffer is for writing [Jolt/Physics/Constraints/ContactConstraintManager.h:292]() |

**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.h:231-292](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:250-414]()

### Contact Constraint Data Structures

Title: Contact Entity Relationship
```mermaid
classDiagram
    class ContactConstraint {
        +Body* mBody1
        +Body* mBody2
        +float mInvMass1
        +float mInvMass2
        +Mat44 mInvInertia1
        +Mat44 mInvInertia2
        +WorldContactPoint[] mContactPoints
        +Vec3 mWorldSpaceNormal
        +float mCombinedFriction
        +float mCombinedRestitution
    }
    
    class WorldContactPoint {
        +ContactConstraintPart mNonPenetrationConstraint
        +ContactConstraintPart mFrictionConstraint1
        +ContactConstraintPart mFrictionConstraint2
        +CachedContactPoint* mContactPoint
    }
    
    class CachedContactPoint {
        +Float3 mPosition1
        +Float3 mPosition2
        +Vec3 mNonPenetrationLambda
        +Vec3 mFrictionLambda
    }
    
    class CachedManifold {
        +Vec3 mContactNormal
        +uint16 mNumContactPoints
        +uint16 mFlags
        +uint32 mNextWithSameBodyPair
        +CachedContactPoint[] mContactPoints
    }
    
    ContactConstraint *-- WorldContactPoint
    WorldContactPoint --> CachedContactPoint
    CachedManifold *-- CachedContactPoint
```
**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.h:97-228](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:37-245]()

## Contact Generation Pipeline

### Step 1: Body Pair Initialization

Before adding contact constraints, a body pair entry must be created in the cache via `AddBodyPair` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:888](). This creates a `CachedBodyPair` [Jolt/Physics/Constraints/ContactConstraintManager.h:231]() which stores the delta position/rotation since the last frame to track contact movement.

**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.cpp:888-943](), [Jolt/Physics/Constraints/ContactConstraintManager.h:231-244]()

### Step 2: Contact Constraint Creation

For each contact manifold detected, `AddContactConstraint` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:945]() is called.

1.  **Validation**: `ContactListener::OnContactValidate` is invoked [Jolt/Physics/Constraints/ContactConstraintManager.h:69-75]().
2.  **Sensor Check**: If `mIsSensor` is true, no constraint is created [Jolt/Physics/Constraints/ContactConstraintManager.cpp:987]().
3.  **Cache Matching**: The system searches for a `CachedManifold` using a `SubShapeIDPair` key [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1016]().
4.  **Impulse Transfer**: If found, previous impulses (lambdas) are matched to new points [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1036-1153]().
5.  **Property Calculation**: `CalculateNonPenetrationConstraintProperties` computes effective masses and biases [Jolt/Physics/Constraints/ContactConstraintManager.cpp:40-41]().

**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.cpp:945-1397](), [Jolt/Physics/Collision/ContactListener.h:78-141]()

## Constraint Properties Calculation

### Non-Penetration Constraint
Uses a `ContactConstraintPart` to prevent interpenetration [Jolt/Physics/Constraints/ConstraintPart/ContactConstraintPart.h:85-87]().
*   **Constraint equation**: $C = (p_2 - p_1) \cdot n$ [Jolt/Physics/Constraints/ContactConstraintManager.h:136-138]()
*   **Jacobian**: $J = \begin{bmatrix} -n & -r_1 \times n & n & r_2 \times n \end{bmatrix}$ [Jolt/Physics/Constraints/ContactConstraintManager.h:140-142]()
*   **Speculative Bias**: For separated bodies, a bias is applied: $bias = \max(0, -penetration / \Delta t)$ [Jolt/Physics/Constraints/ContactConstraintManager.cpp:75-76]().

### Friction Constraints
Implemented as tangential constraints [Jolt/Physics/Constraints/ContactConstraintManager.cpp:140-149](). Friction impulses are clamped based on the normal impulse and the combined friction coefficient.

### Restitution
If $v_{normal} < -MinVelocityForRestitution$, a restitution bias is added to the constraint to simulate a bounce [Jolt/Physics/Constraints/ContactConstraintManager.cpp:79-121]().

**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.cpp:38-149](), [Jolt/Physics/Constraints/ConstraintPart/ContactConstraintPart.h:111-158]()

## Warm Starting and Constraint Solving

### Warm Starting
Warm starting transfers impulses from the previous frame to initialize the solver. `WarmStartVelocityConstraints` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1589]() scales the previous lambda by the ratio of current to previous $\Delta t$ [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1609]().

### Velocity Constraint Solver
The velocity solver iteratively applies impulses to satisfy constraints. Each contact point is solved by `ContactConstraintManager::SolveVelocityConstraints` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1655](), which calls `SolveVelocityConstraint` on the underlying `ContactConstraintPart` objects [Jolt/Physics/Constraints/ConstraintPart/ContactConstraintPart.h:206-207]().

### Position Constraint Solver
`SolvePositionConstraints` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1805]() resolves penetration drift using the Baumgarte stabilization method, applying position corrections directly to the body transforms.

**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.cpp:1589-1896](), [Jolt/Physics/PhysicsSystem.cpp:553-573]()

## Contact Listener Callbacks

The `ContactListener` [Jolt/Physics/Collision/ContactListener.h:78-141]() receives events during the simulation.

| Callback | When Called | Access Constraints |
| :--- | :--- | :--- |
| `OnContactValidate` | After detection, before constraint creation | Read-only access to bodies. [Jolt/Physics/Collision/ContactListener.h:91-92]() |
| `OnContactAdded` | When a new contact is created. | Can modify `ContactSettings`. [Jolt/Physics/Collision/ContactListener.h:110-111]() |
| `OnContactPersisted` | When a contact exists from a previous frame. | Can modify `ContactSettings`. [Jolt/Physics/Collision/ContactListener.h:122-123]() |
| `OnContactRemoved` | When a contact is lost. | **No access to bodies** (they may be invalid). [Jolt/Physics/Collision/ContactListener.h:134-135]() |

### ContactSettings Overrides
Callbacks can modify properties in `ContactSettings` [Jolt/Physics/Collision/ContactListener.h:40-52]():
*   `mCombinedFriction` / `mCombinedRestitution` [Jolt/Physics/Collision/ContactListener.h:43-44]()
*   `mInvMassScale1` / `mInvMassScale2` (mass scaling) [Jolt/Physics/Collision/ContactListener.h:45-48]()
*   `mIsSensor` (toggle collision response) [Jolt/Physics/Collision/ContactListener.h:49]()
*   `mRelativeLinearSurfaceVelocity` / `mRelativeAngularSurfaceVelocity` (conveyor belt effects) [Jolt/Physics/Collision/ContactListener.h:50-51]()

**Sources**: [Jolt/Physics/Collision/ContactListener.h:38-140](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:416-498]()

## Manifold Cache Management

The cache is finalized via `FinalizeContactCacheAndCallContactPointRemovedCallbacks` [Jolt/Physics/Constraints/ContactConstraintManager.cpp:652](). This function:
1.  Identifies manifolds present in the old cache but missing in the new one.
2.  Invokes `OnContactRemoved` for these missing manifolds [Jolt/Physics/Constraints/ContactConstraintManager.cpp:680-691]().
3.  Swaps the read and write buffer indices [Jolt/Physics/Constraints/ContactConstraintManager.cpp:719]().

**Sources**: [Jolt/Physics/Constraints/ContactConstraintManager.cpp:652-724](), [Jolt/Physics/PhysicsSystem.cpp:337-341]()

## Integration with PhysicsSystem

Contact management is integrated into the `PhysicsSystem` update loop via several jobs:
*   `JobFindCollisions`: Performs narrow phase and calls `AddContactConstraint` [Jolt/Physics/PhysicsSystem.cpp:262]().
*   `JobSolveVelocityConstraints`: Iteratively solves impulses [Jolt/Physics/PhysicsSystem.cpp:405]().
*   `JobSolvePositionConstraints`: Corrects penetration drift [Jolt/Physics/PhysicsSystem.cpp:553]().
*   `JobContactRemovedCallbacks`: Finalizes the cache [Jolt/Physics/PhysicsSystem.cpp:671]().

**Sources**: [Jolt/Physics/PhysicsSystem.cpp:262-678](), [Jolt/Physics/PhysicsSystem.h:268-287]()

---

# Page: User Constraints and Motors

# User Constraints and Motors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Assets/Racetracks/LICENSE.txt
- Assets/Racetracks/README.md
- Assets/Racetracks/Zandvoort.csv
- Docs/Images/MotorDamping.jpg
- Docs/Images/MotorFrequency.jpg
- Jolt/Physics/Constraints/ConeConstraint.cpp
- Jolt/Physics/Constraints/ConeConstraint.h
- Jolt/Physics/Constraints/Constraint.cpp
- Jolt/Physics/Constraints/Constraint.h
- Jolt/Physics/Constraints/ConstraintManager.cpp
- Jolt/Physics/Constraints/ConstraintManager.h
- Jolt/Physics/Constraints/ConstraintPart/AngleConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/AxisConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/DualAxisConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/GearConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/HingeRotationConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/PointConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/RackAndPinionConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/RotationEulerConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/RotationQuatConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/SpringPart.h
- Jolt/Physics/Constraints/ConstraintPart/SwingTwistConstraintPart.h
- Jolt/Physics/Constraints/DistanceConstraint.cpp
- Jolt/Physics/Constraints/DistanceConstraint.h
- Jolt/Physics/Constraints/FixedConstraint.cpp
- Jolt/Physics/Constraints/FixedConstraint.h
- Jolt/Physics/Constraints/GearConstraint.h
- Jolt/Physics/Constraints/HingeConstraint.cpp
- Jolt/Physics/Constraints/HingeConstraint.h
- Jolt/Physics/Constraints/MotorSettings.h
- Jolt/Physics/Constraints/PathConstraint.cpp
- Jolt/Physics/Constraints/PathConstraint.h
- Jolt/Physics/Constraints/PointConstraint.cpp
- Jolt/Physics/Constraints/PointConstraint.h
- Jolt/Physics/Constraints/PulleyConstraint.h
- Jolt/Physics/Constraints/RackAndPinionConstraint.h
- Jolt/Physics/Constraints/SixDOFConstraint.cpp
- Jolt/Physics/Constraints/SixDOFConstraint.h
- Jolt/Physics/Constraints/SliderConstraint.cpp
- Jolt/Physics/Constraints/SliderConstraint.h
- Jolt/Physics/Constraints/SpringSettings.h
- Jolt/Physics/Constraints/SwingTwistConstraint.cpp
- Jolt/Physics/Constraints/SwingTwistConstraint.h
- Jolt/Physics/StateRecorder.h
- Jolt/Physics/StateRecorderImpl.cpp
- Jolt/Physics/StateRecorderImpl.h
- Samples/Tests/Constraints/ConstraintPriorityTest.h
- Samples/Tests/Constraints/ConstraintSingularityTest.cpp
- Samples/Tests/Constraints/FixedConstraintTest.cpp
- Samples/Tests/Constraints/HingeConstraintTest.cpp
- Samples/Tests/Constraints/PathConstraintTest.cpp
- Samples/Tests/Constraints/PointConstraintTest.cpp
- Samples/Tests/Constraints/PoweredSliderConstraintTest.cpp
- Samples/Tests/Constraints/PoweredSwingTwistConstraintTest.cpp
- Samples/Tests/Constraints/SixDOFConstraintTest.cpp
- Samples/Tests/Constraints/SliderConstraintTest.cpp
- Samples/Tests/Constraints/SwingTwistConstraintTest.cpp
- Samples/Tests/Tools/LoadSnapshotTest.cpp
- Samples/Tests/Tools/LoadSnapshotTest.h
- UnitTests/Physics/SixDOFConstraintTests.cpp

</details>



## Purpose and Scope

This document covers user-defined constraints in Jolt Physics—mechanical connections that restrict the relative motion between rigid bodies. These constraints allow you to create joints, hinges, sliders, and other mechanical systems. The document also explains the motor system, which enables constraints to actively drive bodies to specific positions or velocities.

For information about automatically-generated collision constraints, see [Contact Constraint System](#2.7). For vehicle-specific constraints, see [Vehicle Physics](#3.3). For body lifecycle management, see [Body Lifecycle and Management](#2.3).

**Sources:** [Jolt/Physics/Constraints/Constraint.h:26-54](), [Jolt/Physics/Constraints/Constraint.h:107-125]()

---

## Constraint System Overview

User constraints differ from contact constraints in several key ways:

| Aspect | User Constraints | Contact Constraints |
|--------|------------------|---------------------|
| **Creation** | Explicitly created by user | Auto-generated during collision detection |
| **Lifecycle** | Manual management via `ConstraintManager` | Managed by `ContactConstraintManager` |
| **Purpose** | Define mechanical connections | Resolve collision penetration |
| **Ownership** | Application responsible | Physics system manages internally |

**Constraint class hierarchy diagram:**

```mermaid
classDiagram
    class ConstraintSettings {
        +bool mEnabled
        +uint32 mConstraintPriority
        +uint mNumVelocityStepsOverride
        +uint mNumPositionStepsOverride
        +float mDrawConstraintSize
        +uint64 mUserData
        +SaveBinaryState(StreamOut) void
        +sRestoreFromBinaryState(StreamIn) ConstraintResult
    }
    class TwoBodyConstraintSettings {
        +Create(Body, Body) TwoBodyConstraint*
    }
    class Constraint {
        +GetType() EConstraintType
        +GetSubType() EConstraintSubType
        +SetEnabled(bool)
        +GetEnabled() bool
        +SetConstraintPriority(uint32)
        +SetNumVelocityStepsOverride(uint)
        +SetNumPositionStepsOverride(uint)
        +NotifyShapeChanged(BodyID, Vec3Arg)
        +ResetWarmStart()
        +SetupVelocityConstraint(float)
        +WarmStartVelocityConstraint(float)
        +SolveVelocityConstraint(float)
        +SolvePositionConstraint(float, float)
        +SaveState(StateRecorder)
        +RestoreState(StateRecorder)
        +GetConstraintSettings()
    }
    class TwoBodyConstraint {
        +mBody1 Body*
        +mBody2 Body*
        +GetConstraintToBody1Matrix()
        +GetConstraintToBody2Matrix()
    }
    ConstraintSettings <|-- TwoBodyConstraintSettings
    Constraint <|-- TwoBodyConstraint
    ConstraintSettings ..> Constraint : "creates via Create()"
    TwoBodyConstraintSettings ..> TwoBodyConstraint : "creates via Create()"
```

Sources: [Jolt/Physics/Constraints/Constraint.h:64-104](), [Jolt/Physics/Constraints/Constraint.h:107-243](), [Jolt/Physics/Constraints/TwoBodyConstraint.h:16-72]()

**Constraint flow diagram (code entities):**

```mermaid
graph TB
    subgraph "Application"
        UserCode["User Code"]
        CS["ConstraintSettings subclass"]
        CI["Constraint instance"]
    end
    subgraph "PhysicsSystem"
        CM["ConstraintManager\n(mConstraints array)"]
        IB["IslandBuilder\nsBuildIslands()"]
    end
    subgraph "Bodies"
        B1["Body 1"]
        B2["Body 2"]
    end

    UserCode -->|"configure"| CS
    CS -->|"Create(body1, body2)"| CI
    CI -->|"PhysicsSystem::AddConstraint()"| CM
    CI -->|"links"| B1
    CI -->|"links"| B2
    CM -->|"ConstraintManager::sBuildIslands()"| IB
    IB -->|"solve loop"| B1
    IB -->|"solve loop"| B2
```

Sources: [Jolt/Physics/Constraints/Constraint.h:107-243](), [Jolt/Physics/Constraints/ConstraintManager.cpp:17-34](), [Jolt/Physics/Constraints/ConstraintManager.cpp:92-101]()

---

## Available Constraint Types

All constraint sub-types are identified by the `EConstraintSubType` enum.

**Constraint type reference:**

| `EConstraintSubType` | Settings Class | Constraint Class | Typical Use Case |
|---|---|---|---|
| `Fixed` | `FixedConstraintSettings` | `FixedConstraint` | Weld bodies together |
| `Point` | `PointConstraintSettings` | `PointConstraint` | Ball joint, chain links |
| `Distance` | `DistanceConstraintSettings` | `DistanceConstraint` | Rope, rod |
| `Hinge` | `HingeConstraintSettings` | `HingeConstraint` | Door hinge, single-axis rotation |
| `Slider` | `SliderConstraintSettings` | `SliderConstraint` | Piston, linear slide |
| `Cone` | `ConeConstraintSettings` | `ConeConstraint` | Cone-limited rotation |
| `SwingTwist` | `SwingTwistConstraintSettings` | `SwingTwistConstraint` | Shoulder joint, ragdoll |
| `SixDOF` | `SixDOFConstraintSettings` | `SixDOFConstraint` | Generic per-axis joint |
| `Path` | `PathConstraintSettings` | `PathConstraint` | Body follows a spline path |
| `Gear` | `GearConstraintSettings` | `GearConstraint` | Links two hinges |
| `RackAndPinion` | `RackAndPinionConstraintSettings` | `RackAndPinionConstraint` | Links hinge to slider |
| `Pulley` | `PulleyConstraintSettings` | `PulleyConstraint` | Links bodies through pivots |

`EConstraintSpace` determines if properties are `WorldSpace` or `LocalToBodyCOM`.

Sources: [Jolt/Physics/Constraints/Constraint.h:33-54](), [Jolt/Physics/Constraints/Constraint.h:57-61](), [Jolt/Physics/Constraints/SixDOFConstraint.h:45](), [Jolt/Physics/Constraints/HingeConstraint.h:28]()

---

## Constraint Creation and Configuration

### Basic Creation Pattern

Each constraint type follows a two-step creation pattern:

**Constraint creation flow diagram:**

```mermaid
graph LR
    S["HingeConstraintSettings\n(configure mPoint1, mHingeAxis,\nmLimitsMin, mLimitsMax, etc.)"]
    S -->|"Create(body1, body2)"| C["HingeConstraint*"]
    C -->|"PhysicsSystem::AddConstraint()"| M["ConstraintManager\nmConstraints array"]
```

**Steps:**
1. Allocate a `*ConstraintSettings` subclass (e.g., `HingeConstraintSettings` [Jolt/Physics/Constraints/HingeConstraint.h:16-62]()).
2. Set attachment points, axes, limits, and motor settings on the settings object.
3. Call `settings.Create(body1, body2)` to produce a `Constraint*` instance.
4. Call `PhysicsSystem::AddConstraint(constraint)` which registers it with the internal `ConstraintManager` [Jolt/Physics/Constraints/ConstraintManager.cpp:17-34]().

### `ConstraintSettings` Base Class Properties

Common fields for all constraint settings:

| Field | Type | Default | Purpose |
|---|---|---|---|
| `mEnabled` | `bool` | `true` | Initial activity state |
| `mConstraintPriority` | `uint32` | `0` | Solve order priority |
| `mNumVelocityStepsOverride` | `uint` | `0` | Per-constraint velocity iteration count |
| `mNumPositionStepsOverride` | `uint` | `0` | Per-constraint position iteration count |

Sources: [Jolt/Physics/Constraints/Constraint.h:78-88]()

### `NotifyShapeChanged()`

When a body's shape changes, call `Constraint::NotifyShapeChanged(bodyID, deltaCOM)` to update internal local-space attachment points. This is overridden by concrete constraints like `HingeConstraint` [Jolt/Physics/Constraints/HingeConstraint.cpp:121-127]() and `PathConstraint` [Jolt/Physics/Constraints/PathConstraint.cpp:77-83]().

---

## Constraint Lifecycle Management

### `ConstraintManager` Internals

`ConstraintManager` stores constraints in an `Array<Ref<Constraint>>` called `mConstraints` [Jolt/Physics/Constraints/ConstraintManager.h:92](). It handles adding/removing constraints while maintaining the array [Jolt/Physics/Constraints/ConstraintManager.cpp:17-61]().

**ConstraintManager API and solve pipeline diagram:**

```mermaid
graph TB
    subgraph "PhysicsSystem public API"
        AC["AddConstraint(Constraint**)"]
        RC["RemoveConstraint(Constraint**)"]
    end
    subgraph "ConstraintManager internal"
        mC["mConstraints\nArray&lt;Ref&lt;Constraint&gt;&gt;"]
        GAC["GetActiveConstraints()"]
        SBI["sBuildIslands()"]
        SSC["sSortConstraints()"]
        SSVC["sSetupVelocityConstraints()"]
        SWVC["sWarmStartVelocityConstraints()"]
        SSVC2["sSolveVelocityConstraints()"]
        SSPC["sSolvePositionConstraints()"]
    end

    AC --> mC
    RC --> mC
    mC --> GAC --> SBI
    SBI --> SSC
    SSC --> SSVC
    SSVC --> SWVC
    SWVC --> SSVC2
    SSVC2 --> SSPC
```

Sources: [Jolt/Physics/Constraints/ConstraintManager.h:27-98](), [Jolt/Physics/Constraints/ConstraintManager.cpp:17-171]()

---

## Motors: Overview and Purpose

Motors apply forces or torques to drive constrained bodies toward a target position or velocity.

### `EMotorState` Enum

| Value | Behavior |
|---|---|
| `EMotorState::Off` | Motor does no work |
| `EMotorState::Velocity` | Drives to constant velocity |
| `EMotorState::Position` | Drives to target position/angle |

Sources: [Jolt/Physics/Constraints/MotorSettings.h:13-19]()

---

## Motor Configuration: `MotorSettings` and `SpringSettings`

### `MotorSettings`

Embedded in constraints supporting motors (e.g., `HingeConstraintSettings::mMotorSettings` [Jolt/Physics/Constraints/HingeConstraint.h:57]()).

| Field | Type | Purpose |
|---|---|---|
| `mSpringSettings` | `SpringSettings` | Spring-damper behavior for position motors |
| `mMinForceLimit` | `float` | Min force/torque motor can apply |
| `mMaxForceLimit` | `float` | Max force/torque motor can apply |

Sources: [Jolt/Physics/Constraints/MotorSettings.h:22-68]()

### `SpringSettings`

Controls the spring-damper behavior used by position motors and soft limits. It can operate in `FrequencyAndDamping` mode or `StiffnessAndDamping` mode [Jolt/Physics/Constraints/SpringSettings.h:15-22]().

The actual impulse calculation is performed in `SpringPart` [Jolt/Physics/Constraints/ConstraintPart/SpringPart.h:15-16](), which implements soft constraints based on implicit Euler integration [Jolt/Physics/Constraints/ConstraintPart/SpringPart.h:40-50]().

Sources: [Jolt/Physics/Constraints/SpringSettings.h:15-62](), [Jolt/Physics/Constraints/ConstraintPart/SpringPart.h:15-144]()

---

## `SixDOFConstraint` In Depth

`SixDOFConstraint` allows independent control over 6 degrees of freedom via `EAxis` [Jolt/Physics/Constraints/SixDOFConstraint.h:24-36]().

| `EAxis` Value | Controls |
|---|---|
| `TranslationX/Y/Z` | Linear displacement along constraint axes |
| `RotationX/Y/Z` | Rotation around constraint axes |

**Per-axis configuration:**
Modes are set via `MakeFreeAxis()`, `MakeFixedAxis()`, or `SetLimitedAxis()` [Jolt/Physics/Constraints/SixDOFConstraint.h:85-94]().

**Implementation Detail:**
The constraint uses specialized parts like `PointConstraintPart`, `AxisConstraintPart`, and `SwingTwistConstraintPart` to solve specific degrees of freedom [Jolt/Physics/Constraints/SixDOFConstraint.h:9-13](). It automatically resets warm starting if axis configurations change [Jolt/Physics/Constraints/SixDOFConstraint.cpp:140-151]().

Sources: [Jolt/Physics/Constraints/SixDOFConstraint.h:17-102](), [Jolt/Physics/Constraints/SixDOFConstraint.cpp:85-152]()

---

## Path Constraints

`PathConstraint` restricts body 2 to a predefined `PathConstraintPath` [Jolt/Physics/Constraints/PathConstraint.h:52-53]().

| `EPathRotationConstraintType` | Effect |
|---|---|
| `Free` | No rotation constraint |
| `ConstrainAroundTangent` | Allow rotation only around the path tangent |
| `ConstrainToPath` | Fully constrain rotation to the path tangent/normal |
| `FullyConstrained` | Fully constrain rotation to body 1 |

Sources: [Jolt/Physics/Constraints/PathConstraint.h:21-29](), [Jolt/Physics/Constraints/PathConstraint.cpp:171-186]()

---

## Debug Visualization

When `JPH_DEBUG_RENDERER` is defined, constraints implement visualization methods:

| Method | Visualization |
|---|---|
| `DrawConstraint` | Draws the constraint frames and connection lines |
| `DrawConstraintLimits` | Draws angular limits (cones/arcs) and linear limits |

For example, `SixDOFConstraint` visualizes translation and rotation limits separately [Jolt/Physics/Constraints/SixDOFConstraint.h:124-127]().

Sources: [Jolt/Physics/Constraints/SixDOFConstraint.cpp:782-831](), [Jolt/Physics/Constraints/HingeConstraint.cpp:390-420]()

---

## State Serialization

Constraints implement `SaveState` and `RestoreState` to capture runtime simulation state, such as total applied impulses (Lagrange multipliers) for warm starting [Jolt/Physics/Constraints/SixDOFConstraint.h:128-129](). Settings are serialized via `SaveBinaryState` and `RestoreBinaryState` to allow recreating constraints from disk/network [Jolt/Physics/Constraints/SixDOFConstraint.cpp:38-78]().

Sources: [Jolt/Physics/Constraints/Constraint.h:71-75](), [Jolt/Physics/Constraints/Constraint.h:200-208]()

---

# Page: Specialized Physics Systems

# Specialized Physics Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Character/Character.cpp
- Jolt/Physics/Character/Character.h
- Jolt/Physics/Character/CharacterBase.cpp
- Jolt/Physics/Character/CharacterBase.h
- Jolt/Physics/Character/CharacterVirtual.cpp
- Jolt/Physics/Character/CharacterVirtual.h
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.h
- Jolt/Physics/SoftBody/SoftBodySharedSettings.cpp
- Jolt/Physics/SoftBody/SoftBodySharedSettings.h
- Jolt/Physics/Vehicle/MotorcycleController.cpp
- Jolt/Physics/Vehicle/MotorcycleController.h
- Jolt/Physics/Vehicle/VehicleConstraint.cpp
- Jolt/Physics/Vehicle/VehicleConstraint.h
- Jolt/Physics/Vehicle/Wheel.cpp
- Jolt/Physics/Vehicle/Wheel.h
- Samples/Tests/Character/CharacterBaseTest.cpp
- Samples/Tests/Character/CharacterBaseTest.h
- Samples/Tests/Character/CharacterTest.cpp
- Samples/Tests/Character/CharacterTest.h
- Samples/Tests/Character/CharacterVirtualTest.cpp
- Samples/Tests/Character/CharacterVirtualTest.h
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.h
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.h
- Samples/Tests/Vehicle/MotorcycleTest.cpp
- Samples/Tests/Vehicle/MotorcycleTest.h
- Samples/Tests/Vehicle/TankTest.cpp
- Samples/Tests/Vehicle/TankTest.h
- Samples/Tests/Vehicle/VehicleConstraintTest.cpp
- Samples/Tests/Vehicle/VehicleConstraintTest.h
- Samples/Tests/Vehicle/VehicleSixDOFTest.cpp
- Samples/Utils/SoftBodyCreator.cpp
- Samples/Utils/SoftBodyCreator.h
- UnitTests/Physics/CharacterVirtualTests.cpp

</details>



This section covers three optional high-level subsystems layered on top of the core physics engine: character controllers, soft body physics, and vehicle physics. Each operates through the standard `PhysicsSystem` API but adds significant domain-specific logic above the rigid body simulation layer.

For the foundational rigid body concepts these systems depend on, see [Core Architecture](#2). For setup and registration details, see [Setup and Initialization](#4.1).

---

## Overview

The three specialized subsystems are self-contained packages that can be included or omitted depending on application needs. None of them are required for basic rigid body simulation. They are located in dedicated subdirectories of `Jolt/Physics/`:

| Subsystem | Directory | Core Classes |
|---|---|---|
| Character Controllers | `Jolt/Physics/Character/` | `CharacterBase`, `Character`, `CharacterVirtual` |
| Soft Body Physics | `Jolt/Physics/SoftBody/` | `SoftBodySharedSettings`, `SoftBodyMotionProperties` |
| Vehicle Physics | `Jolt/Physics/Vehicle/` | `VehicleConstraint`, `VehicleController` subclasses |

All three subsystems ultimately interact with `PhysicsSystem` through the same `BodyInterface`, `NarrowPhaseQuery`, and `ConstraintManager` interfaces used by any other application code.

**Subsystem integration diagram**

```mermaid
graph TD
    subgraph Core["Core_PhysicsSystem"]
        PS["PhysicsSystem"]
        BI["BodyInterface"]
        NP["NarrowPhaseQuery"]
        CM["ConstraintManager"]
        SL["PhysicsStepListener"]
    end

    subgraph CharacterSubsystem["Character_Subsystem"]
        CB["CharacterBase"]
        C["Character"]
        CV["CharacterVirtual"]
        CCL["CharacterContactListener"]
    end

    subgraph SoftBodySubsystem["SoftBody_Subsystem"]
        SBSS["SoftBodySharedSettings"]
        SBMP["SoftBodyMotionProperties"]
        SBCS["SoftBodyCreationSettings"]
    end

    subgraph VehicleSubsystem["Vehicle_Subsystem"]
        VC["VehicleConstraint"]
        VCtrl["VehicleController"]
        W["Wheel"]
        VCT["VehicleCollisionTester"]
    end

    C -- "CreateBody/AddBody" --> BI
    CV -- "CollideShape/CastShape" --> NP
    CV -- "CreateBody_InnerBody" --> BI
    SBMP -- "EBodyType::SoftBody" --> BI
    VC -- "AddConstraint" --> CM
    VC -- "AddStepListener" --> SL
    SL -- "OnStep" --> PS
    BI -- "Management" --> PS
    NP -- "Queries" --> PS
    CM -- "Solving" --> PS

    CB -- "BaseClass" --> C
    CB -- "BaseClass" --> CV
    CV -- "Callbacks" --> CCL
    VC -- "Logic" --> VCtrl
    VC -- "Data" --> W
    VC -- "Collision" --> VCT
    SBCS -- "Init" --> SBMP
    SBSS -- "Definition" --> SBMP
```
Sources: [Jolt/Physics/Character/CharacterBase.h:20-60](), [Jolt/Physics/Character/Character.h:31-47](), [Jolt/Physics/Character/CharacterVirtual.h:117-135](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34-50](), [Jolt/Physics/Vehicle/VehicleConstraint.h:65-104]()

---

## Character Controllers

Character controllers provide movement, ground detection, slope limiting, and contact callbacks for player or NPC avatars. Two concrete implementations exist, sharing a common base class `CharacterBase`.

**Character class hierarchy**

```mermaid
classDiagram
    class CharacterBaseSettings {
        +RefConst_Shape mShape
        +Vec3 mUp
        +float mMaxSlopeAngle
        +Plane mSupportingVolume
    }
    class CharacterBase {
        +GetGroundState() EGroundState
        +GetGroundNormal() Vec3
        +GetGroundVelocity() Vec3
        +GetGroundBodyID() BodyID
        +IsSlopeTooSteep(Vec3) bool
        +SetShape(Shape)
        #mSystem PhysicsSystem
        #mShape RefConst_Shape
    }
    class CharacterSettings {
        +ObjectLayer mLayer
        +float mMass
        +float mFriction
        +float mGravityFactor
    }
    class Character {
        +AddToPhysicsSystem(EActivation)
        +RemoveFromPhysicsSystem()
        +PostSimulation(float)
        +CheckCollision()
        +mBodyID BodyID
    }
    class CharacterVirtualSettings {
        +CharacterID mID
        +float mMass
        +float mMaxStrength
        +float mCharacterPadding
        +float mPenetrationRecoverySpeed
        +float mPredictiveContactDistance
        +RefConst_Shape mInnerBodyShape
    }
    class CharacterVirtual {
        +Update(float, Vec3, ...)
        +ExtendedUpdate(float, Vec3, ExtendedUpdateSettings, ...)
        +WalkStairs(float, Vec3, ...)
        +StickToFloor(Vec3, ...)
        +CheckCollision(RVec3, Quat, ...)
        +SetListener(CharacterContactListener)
        +GetActiveContacts() Array_Contact
        +mPosition RVec3
        +mLinearVelocity Vec3
    }

    CharacterBaseSettings <|-- CharacterSettings
    CharacterBaseSettings <|-- CharacterVirtualSettings
    CharacterBase <|-- Character
    CharacterBase <|-- CharacterVirtual
    CharacterSettings --> Character
    CharacterVirtualSettings --> CharacterVirtual
```
Sources: [Jolt/Physics/Character/CharacterBase.h:20-60](), [Jolt/Physics/Character/Character.h:20-80](), [Jolt/Physics/Character/CharacterVirtual.h:23-219]()

### Character vs CharacterVirtual

| Aspect | `Character` | `CharacterVirtual` |
|---|---|---|
| **Body in simulation** | Dynamic `BodyID` added to `PhysicsSystem` [Jolt/Physics/Character/Character.cpp:36-47]() | Not added to broad phase; optional inner `Kinematic` body [Jolt/Physics/Character/CharacterVirtual.cpp:143-158]() |
| **Movement** | Physics solver moves the body; state read in `PostSimulation` [Jolt/Physics/Character/Character.cpp:129-143]() | App calls `Update()` / `ExtendedUpdate()` to move via shape casts [Jolt/Physics/Character/CharacterVirtual.cpp:378-435]() |
| **Contact callbacks** | Standard `ContactListener` on `PhysicsSystem` | Separate `CharacterContactListener` [Jolt/Physics/Character/CharacterVirtual.h:94-118]() |
| **Character-vs-character** | Not supported directly | Via `CharacterVsCharacterCollision` interface [Jolt/Physics/Character/CharacterVirtual.cpp:28-109]() |

`CharacterVirtual` handles predictive contacts via `mPredictiveContactDistance` to avoid getting stuck in geometry [Jolt/Physics/Character/CharacterVirtual.h:47](). It can uniquely identify contacts using `CharacterContactKey` which stores either a `BodyID` or a `CharacterID` [Jolt/Physics/Character/CharacterVirtual.h:85-126]().

For details, see [Character Controllers](#3.1).

---

## Soft Body Physics

Soft bodies are particles connected by constraints, simulated with Extended Position-Based Dynamics (XPBD) [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:32-33](). They are integrated into the `PhysicsSystem` using `SoftBodyMotionProperties` [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:59-105]().

**Soft body data model**

```mermaid
graph TD
    subgraph SharedData["SoftBodySharedSettings"]
        V["mVertices: Array_Vertex"]
        F["mFaces: Array_Face"]
        E["mEdgeConstraints: Array_Edge"]
        DB["mDihedralBendConstraints: Array_DihedralBend"]
        VO["mVolumeConstraints: Array_Volume"]
        SK["mSkinnedConstraints: Array_Skinned"]
        LRA["mLRAConstraints: Array_LRA"]
    end

    subgraph Runtime["SoftBodyMotionProperties"]
        MV["mVertices: Array_SoftBodyVertex"]
        RS2["mRodStates: Array_RodState"]
        SK2["mSkinState: Array_SkinState"]
        LB["mLocalBounds: AABox"]
    end

    SharedData -- "Reference" --> Runtime
```
Sources: [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:15-107](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34-120]()

### Key Design Points

- `SoftBodySharedSettings` stores the immutable topology (faces, edges, rods) and can be shared across multiple bodies [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:13-16]().
- `SoftBodyMotionProperties` holds per-instance simulation state like vertex positions, velocities, and rod rotations [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:55-66]().
- `SoftBodySharedSettings::Optimize()` reorders constraints to allow for parallel execution during the solver phase [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:92-93]().
- Collision detection uses `DetermineCollidingShapes` to find rigid bodies in the world and collect their leaf shapes for vertex interaction [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:120-188]().

For details, see [Soft Body Physics](#3.2).

---

## Vehicle Physics

The vehicle system drives a rigid body representing the chassis using a `VehicleConstraint`. This constraint implements `PhysicsStepListener` to update suspension and tire forces every simulation step [Jolt/Physics/Vehicle/VehicleConstraint.h:65-66]().

**Vehicle controller architecture**

```mermaid
graph TD
    VC["VehicleConstraint"]
    VCS["VehicleConstraintSettings"]
    VCTRL["VehicleController"]
    W["Wheel"]
    VCT["VehicleCollisionTester"]

    VCS -- "ConstructController" --> VCTRL
    VC -- "PreCollide" --> VCTRL
    VC -- "mWheels" --> W
    VC -- "mVehicleCollisionTester" --> VCT
    VCTRL -- "SolveConstraints" --> VC
```
Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:78-104](), [Jolt/Physics/Vehicle/VehicleConstraint.h:23-41]()

### Controller Variants

- `WheeledVehicleController`: Standard cars with engine torque curves, transmissions, and differentials [Jolt/Physics/Vehicle/VehicleConstraint.h:36]().
- `TrackedVehicleController`: For tanks, managing track angular velocity and steering ratios.
- `MotorcycleController`: Two-wheeled vehicles utilizing lean spring mechanics [Jolt/Physics/Vehicle/MotorcycleController.h:18-25]().

### Wheel Ground Testing

Ground contact is detected via a `VehicleCollisionTester` [Jolt/Physics/Vehicle/VehicleConstraint.h:80](). The constraint calculates suspension length and applies impulses to the chassis based on tire friction models. Friction can be customized using a `CombineFunction` callback [Jolt/Physics/Vehicle/VehicleConstraint.h:85-89]().

For details, see [Vehicle Physics](#3.3).

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:195-210](), [Jolt/Physics/Vehicle/VehicleConstraint.h:116-125]()

---

# Page: Character Controllers

# Character Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Character/Character.cpp
- Jolt/Physics/Character/Character.h
- Jolt/Physics/Character/CharacterBase.cpp
- Jolt/Physics/Character/CharacterBase.h
- Jolt/Physics/Character/CharacterVirtual.cpp
- Jolt/Physics/Character/CharacterVirtual.h
- PerformanceTest/CharacterVirtualScene.h
- Samples/Tests/Character/CharacterBaseTest.cpp
- Samples/Tests/Character/CharacterBaseTest.h
- Samples/Tests/Character/CharacterPlanetTest.cpp
- Samples/Tests/Character/CharacterPlanetTest.h
- Samples/Tests/Character/CharacterSpaceShipTest.cpp
- Samples/Tests/Character/CharacterSpaceShipTest.h
- Samples/Tests/Character/CharacterTest.cpp
- Samples/Tests/Character/CharacterTest.h
- Samples/Tests/Character/CharacterVirtualTest.cpp
- Samples/Tests/Character/CharacterVirtualTest.h
- Samples/Tests/ConvexCollision/InteractivePairsTest.h
- TestFramework/Input/Keyboard.h
- UnitTests/LoggingCharacterContactListener.h
- UnitTests/Physics/CharacterVirtualTests.cpp

</details>



## Purpose and Scope

This document describes the character controller systems in Jolt Physics, which provide specialized collision detection and movement mechanics for humanoid characters such as players or NPCs. Character controllers use simplified collision shapes (typically capsules) to efficiently simulate character movement, ground detection, and environmental interaction.

For information about ragdoll physics and animated skeletal characters, see page 3.4 (Ragdoll and Skeleton Systems). For general body management and lifecycle, see page 2.2 (Body System) and page 2.3 (Body Lifecycle and Management).

**Sources:** [Jolt/Physics/Character/CharacterBase.h:19-50](), [Jolt/Physics/Character/CharacterVirtual.h:22-69](), [Jolt/Physics/Character/Character.h:16-40]()

---

## Architecture Overview

Jolt Physics provides two distinct character controller implementations, each optimized for different use cases:

### Character Controller Class Hierarchy
```mermaid
graph TB
    subgraph "Character Controller Types"
        CharacterBase["CharacterBase<br/>Common ground detection & properties"]
        
        CharacterVirtual["CharacterVirtual<br/>Kinematic query-based controller<br/>Manual Update/CheckCollision"]
        Character["Character<br/>Rigid body controller<br/>Simulated via BodyInterface"]
    end
    
    subgraph "Configuration"
        CharacterBaseSettings["CharacterBaseSettings<br/>mUp, mMaxSlopeAngle, mShape, mSupportingVolume"]
        CharacterVirtualSettings["CharacterVirtualSettings<br/>+ mID, mMass, mCharacterPadding<br/>+ mPredictiveContactDistance, mInnerBodyShape"]
        CharacterSettings["CharacterSettings<br/>+ mLayer, mMass, mFriction<br/>+ mGravityFactor, mAllowedDOFs"]
    end
    
    subgraph "Physics System Integration"
        PhysicsSystem["PhysicsSystem"]
        BodyInterface["BodyInterface<br/>For Character rigid body"]
        NarrowPhaseQuery["NarrowPhaseQuery<br/>For CharacterVirtual collision queries"]
    end
    
    subgraph "Contact Handling"
        CharacterContactListener["CharacterContactListener<br/>Virtual character callbacks"]
        ContactListener["ContactListener<br/>Rigid character callbacks"]
    end
    
    CharacterBase --> CharacterVirtual
    CharacterBase --> Character
    
    CharacterBaseSettings --> CharacterVirtualSettings
    CharacterBaseSettings --> CharacterSettings
    
    CharacterVirtualSettings -.configures.-> CharacterVirtual
    CharacterSettings -.configures.-> Character
    
    CharacterVirtual --> NarrowPhaseQuery
    CharacterVirtual --> CharacterContactListener
    
    Character --> BodyInterface
    Character --> PhysicsSystem
    
    CharacterVirtual -.optional inner body.-> BodyInterface
```

**Sources:** [Jolt/Physics/Character/CharacterBase.h:53-159](), [Jolt/Physics/Character/CharacterVirtual.h:19-197](), [Jolt/Physics/Character/Character.h:46-144]()

---

## CharacterVirtual: Query-Based Controller

`CharacterVirtual` is a kinematic character controller that performs collision detection through manual queries rather than participating directly in the physics simulation. This provides maximum control over character movement timing and behavior.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Update Timing** | Application-controlled, typically via `Update` or `ExtendedUpdate` |
| **Physics Presence** | Not tracked by `PhysicsSystem` broadphase; invisible to standard queries |
| **CharacterID** | Unique `mID` used for deterministic sorting and contact tracking |
| **Inner Body** | Optional rigid body for visibility to raycasts and fast-moving objects |
| **Contact Response** | Manual constraint solving with configurable iterations |
| **Performance** | More CPU overhead per character but more control and predictability |

**Sources:** [Jolt/Physics/Character/CharacterVirtual.h:34-34](), [Jolt/Physics/Character/CharacterVirtual.h:199-204](), [Jolt/Physics/Character/CharacterVirtual.cpp:117-155]()

### CharacterVirtual Update Pipeline

The `ExtendedUpdate` function is the primary entry point for complex character movement, handling gravity, step-up/step-down, and slope constraints.

### Update Logic Flow
```mermaid
graph TB
    Start["Application calls CharacterVirtual::ExtendedUpdate"]
    
    subgraph "Contact Detection Phase"
        GetContacts["GetContactsAtPosition<br/>CollideShape query at current position"]
        CheckCollision["CheckCollision<br/>Uses NarrowPhaseQuery"]
        CharVsChar["CharacterVsCharacterCollision<br/>CollideCharacter if enabled"]
    end
    
    subgraph "Movement Phase"
        MovementLoop["For each collision iteration"]
        SweepTest["GetFirstContactForSweep<br/>CastShape along velocity direction"]
        HandleSweep["Adjust velocity & position<br/>based on contact normal"]
    end
    
    subgraph "Constraint Solving"
        DetermineConstraints["DetermineConstraints<br/>Convert contacts to planes"]
        SolveConstraints["For mMaxConstraintIterations<br/>project velocity onto planes"]
        HandleContact["OnContactAdded / OnContactPersisted<br/>Apply impulses if enabled"]
    end
    
    subgraph "Post-Processing"
        WalkStairs["WalkStairs (optional)<br/>Step up/forward/down"]
        StickToFloor["StickToFloor (optional)<br/>Maintain ground contact"]
        UpdateGround["UpdateGroundVelocity<br/>Track supporting surface"]
    end
    
    Start --> GetContacts
    GetContacts --> CheckCollision
    CheckCollision --> CharVsChar
    
    CharVsChar --> MovementLoop
    MovementLoop --> SweepTest
    SweepTest --> HandleSweep
    HandleSweep --> DetermineConstraints
    
    DetermineConstraints --> SolveConstraints
    SolveConstraints --> HandleContact
    HandleContact --> MovementLoop
    
    MovementLoop --> WalkStairs
    WalkStairs --> StickToFloor
    StickToFloor --> UpdateGround
```

**Sources:** [Jolt/Physics/Character/CharacterVirtual.cpp:117-155](), [Jolt/Physics/Character/CharacterVirtual.h:331-362]()

### Configuration Parameters

The `CharacterVirtualSettings` class provides extensive configuration options:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `mID` | `CharacterID::sNextCharacterID()` | Deterministic identifier for the character |
| `mMass` | 70.0 kg | Character mass for pushing down objects with gravity |
| `mMaxStrength` | 100.0 N | Maximum force character can apply to other bodies |
| `mCharacterPadding` | 0.02 m | Safety margin to reduce collision costs and risk of sticking |
| `mPredictiveContactDistance` | 0.1 m | Scan distance for predictive contacts |
| `mPenetrationRecoverySpeed` | 1.0 | Speed multiplier for resolving penetrations (0-1) |
| `mMaxCollisionIterations` | 5 | Maximum movement collision loops |
| `mMaxConstraintIterations` | 15 | Constraint solving iterations |

**Sources:** [Jolt/Physics/Character/CharacterVirtual.h:34-55]()

### Inner Body Mechanism

`CharacterVirtual` can optionally create an inner rigid body (kinematic) to provide physics presence. This is useful so that standard raycasts or fast-moving `LinearCast` objects can "see" the character.

```mermaid
graph LR
    CharacterVirtual["CharacterVirtual<br/>Primary logic & movement"]
    InnerBody["Inner Body (Kinematic)<br/>mInnerBodyID"]
    
    PhysicsWorld["Physics System<br/>BroadPhase & NarrowPhase"]
    
    CharacterVirtual -.creates & updates.-> InnerBody
    InnerBody --> PhysicsWorld
    
    ExternalQuery["RayCasts / ShapeCasts"]
    FastObject["LinearCast Objects"]
    
    PhysicsWorld --> ExternalQuery
    PhysicsWorld --> FastObject
```

The inner body is created when `CharacterVirtualSettings::mInnerBodyShape` is specified. It disables sleeping to ensure sensor callbacks are always received.

**Sources:** [Jolt/Physics/Character/CharacterVirtual.cpp:143-162](), [Jolt/Physics/Character/CharacterVirtual.h:57-68]()

---

## Character: Rigid Body Controller

`Character` wraps a standard dynamic rigid body. It is simulated during the `PhysicsSystem::Update` and provides a simpler interface for characters that don't require the fine-grained control of `CharacterVirtual`.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Update Timing** | Integrated into the standard physics simulation step |
| **Physics Presence** | Full rigid body; tracked by `PhysicsSystem` broadphase |
| **Body ID** | Accessible via `GetBodyID()` for direct interaction |
| **Control Method** | Keyframed; application sets linear/angular velocity |
| **Post-Simulation** | Requires `PostSimulation` call to update ground state |

**Sources:** [Jolt/Physics/Character/Character.h:46-57](), [Jolt/Physics/Character/Character.cpp:31-47]()

### Usage Pattern

```cpp
// 1. Initialize Settings
CharacterSettings settings;
settings.mShape = my_capsule;
settings.mLayer = Layers::MOVING;
settings.mMass = 80.0f;

// 2. Create Character
Character* character = new Character(&settings, position, rotation, user_data, system);
character->AddToPhysicsSystem();

// 3. Update Loop
void OnUpdate(float delta_time) {
    // Set velocity based on input
    character->SetLinearVelocity(desired_velocity);
}

// 4. Post-Physics
void OnPostPhysics() {
    // Fetch new ground properties after simulation
    character->PostSimulation(collision_tolerance);
}
```

**Sources:** [Jolt/Physics/Character/Character.cpp:55-74](), [Samples/Tests/Character/CharacterTest.cpp:28-50]()

---

## Ground Detection and Slope Limits

Both character types inherit from `CharacterBase`, which manages the shared ground state logic.

### Ground States

| State | Description |
|-------|-------------|
| `OnGround` | Character is supported by a surface within slope limits |
| `OnSteepGround` | Surface is too steep; character cannot climb further |
| `NotSupported` | Touching an object but not supported (e.g., side of a wall) |
| `InAir` | Not touching anything |

**Sources:** [Jolt/Physics/Character/CharacterBase.h:87-93]()

### Slope and Supporting Volume

Ground detection is governed by two main settings:
1. **mMaxSlopeAngle**: Maximum angle (in radians) a character can walk on. Checked via `IsSlopeTooSteep(normal)`.
2. **mSupportingVolume**: A `Plane` in local space. Contacts behind this plane can support the character; contacts in front are treated as side collisions.

**Sources:** [Jolt/Physics/Character/CharacterBase.h:36-42](), [Jolt/Physics/Character/CharacterBase.h:77-82]()

---

## CharacterContactListener

`CharacterVirtual` uses `CharacterContactListener` for fine-grained control over collisions.

| Callback | Description |
|----------|-------------|
| `OnContactValidate` | Filter contacts against specific `BodyID`s |
| `OnCharacterContactValidate` | Filter contacts against other `CharacterVirtual`s |
| `OnContactAdded` | Called when character first hits a body; allows setting `mCanPushCharacter` or `mCanReceiveImpulses` |
| `OnAdjustBodyVelocity` | Modify perceived velocity of a body (e.g., conveyor belts) |
| `OnContactSolve` | Override resulting character velocity after constraint solving |

**Sources:** [Jolt/Physics/Character/CharacterVirtual.h:130-197]()

---

## Stacked Character Interaction

Because `CharacterVirtual` is not a rigid body, it cannot be detected by other characters via the broadphase. Jolt provides the `CharacterVsCharacterCollision` interface to solve this.

### CharacterVsCharacterCollisionSimple

A basic implementation that iterates through a list of registered characters to perform collision checks during `Update` or `CastShape`.

```cpp
// Registration
mCharacterVsCharacterCollision.Add(mCharacter);
mCharacter->SetCharacterVsCharacterCollision(&mCharacterVsCharacterCollision);

// Collision Logic
void CharacterVsCharacterCollisionSimple::CollideCharacter(...) {
    for (const CharacterVirtual *c : mCharacters) {
        // ... Expand bounds by padding and call sCollideShapeVsShape ...
    }
}
```

**Sources:** [Jolt/Physics/Character/CharacterVirtual.cpp:28-73](), [Samples/Tests/Character/CharacterVirtualTest.cpp:40-41]()

### Pushing Logic

When two virtual characters collide, the interaction is governed by `CharacterContactSettings`:
- `mCanPushCharacter`: If true, the character being updated can be moved by the other character.
- `mCanReceiveImpulses`: If true, the character being updated can push the other object (rigid body only).

**Sources:** [Jolt/Physics/Character/CharacterVirtual.h:71-82](), [Jolt/Physics/Character/CharacterVirtual.cpp:693-712]()

---

## Typical Usage Patterns

### Player Movement (CharacterVirtual)

Players typically use `CharacterVirtual` for responsive controls. The logic usually involves:
1. **UpdateGroundVelocity**: Synchronize with moving platforms.
2. **Calculate Velocity**: Combine player input, gravity, and ground velocity.
3. **ExtendedUpdate**: Perform the movement with stair-walking and floor-sticking enabled.

**Sources:** [Samples/Tests/Character/CharacterVirtualTest.cpp:112-186](), [UnitTests/Physics/CharacterVirtualTests.cpp:40-88]()

### NPC Movement (Character)

Simple NPCs often use `Character` as it integrates naturally with the physics simulation and requires less manual management of the collision loop.

**Sources:** [Samples/Tests/Character/CharacterTest.cpp:73-108]()

---

# Page: Soft Body Physics

# Soft Body Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/SoftBody/SoftBodyCreationSettings.cpp
- Jolt/Physics/SoftBody/SoftBodyCreationSettings.h
- Jolt/Physics/SoftBody/SoftBodyManifold.h
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.h
- Jolt/Physics/SoftBody/SoftBodySharedSettings.cpp
- Jolt/Physics/SoftBody/SoftBodySharedSettings.h
- Jolt/Physics/SoftBody/SoftBodyVertex.h
- Samples/Tests/General/LoadSaveSceneTest.cpp
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyContactListenerTest.cpp
- Samples/Tests/SoftBody/SoftBodyContactListenerTest.h
- Samples/Tests/SoftBody/SoftBodyFrictionTest.cpp
- Samples/Tests/SoftBody/SoftBodyGravityFactorTest.cpp
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyRestitutionTest.cpp
- Samples/Tests/SoftBody/SoftBodyShapesTest.cpp
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyUpdatePositionTest.cpp
- Samples/Tests/SoftBody/SoftBodyVsFastMovingTest.cpp
- Samples/Tests/SoftBody/SoftBodyVsFastMovingTest.h
- Samples/Utils/SoftBodyCreator.cpp
- Samples/Utils/SoftBodyCreator.h
- UnitTests/LoggingSoftBodyContactListener.h
- UnitTests/Physics/SoftBodyTests.cpp

</details>



This document explains the soft body physics system in Jolt Physics, which enables simulation of deformable objects like cloth, inflatable objects, ropes, and vegetation. The system uses XPBD (Extended Position Based Dynamics) to solve constraints iteratively between vertices.

For information about rigid body physics, see **2.2 Body System**. For constraint systems between rigid bodies, see **2.8 User Constraints and Motors**.

## Overview

The soft body system simulates deformable objects through a particle-based approach where vertices are connected by various constraint types. Each vertex has position, velocity, and mass properties. Constraints (edge, volume, bend, skin, etc.) are solved iteratively to maintain the desired shape characteristics while allowing deformation.

**Key characteristics:**
- Position-based constraint solving using XPBD algorithm [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:32-33]().
- Multiple constraint types for different material behaviors [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:20-34]().
- Integration with rigid body collision detection and response [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:149-151]().
- Support for pressure simulation, skinning to animated meshes, and vegetation simulation [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:80-98]().
- Parallel constraint solving through constraint grouping [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:79-96]().

Sources: [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:1-140](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:1-105](), [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:1-116]()

## System Architecture

The following diagram illustrates the relationship between configuration classes, runtime state, and the update pipeline.

**Soft Body Data Flow**
```mermaid
graph TB
    subgraph "Configuration Layer"
        SBSS["SoftBodySharedSettings<br/>Vertices, Constraints, Materials"]
        SBCS["SoftBodyCreationSettings<br/>Initial State & Parameters"]
        VA["VertexAttributes<br/>Per-vertex constraint properties"]
    end
    
    subgraph "Runtime State"
        SBMP["SoftBodyMotionProperties<br/>extends MotionProperties"]
        Vertices["Array&lt;SoftBodyVertex&gt;<br/>Position, Velocity, InvMass"]
        RodStates["Array&lt;RodState&gt;<br/>Rod orientations"]
        SkinState["Array&lt;SkinState&gt;<br/>Skinning data"]
        CollidingShapes["Array&lt;CollidingShape&gt;<br/>Nearby rigid bodies"]
    end
    
    subgraph "Constraint Types"
        Edge["Edge Constraints<br/>Distance preservation"]
        Rod["Rod Constraints<br/>Stretch, Shear, Bend, Twist"]
        Dihedral["DihedralBend<br/>Angle between faces"]
        Volume["Volume Constraints<br/>Tetrahedral volume"]
        Skinned["Skinned Constraints<br/>Attach to skeleton"]
        LRA["LRA Constraints<br/>Long range attachment"]
    end
    
    subgraph "Update System"
        SBUC["SoftBodyUpdateContext<br/>Update parameters"]
        DetermineColliding["DetermineCollidingShapes<br/>Find nearby bodies"]
        ApplyConstraints["Constraint Solver<br/>Parallel groups"]
    end
    
    SBCS --> SBSS
    SBCS --> SBMP
    SBSS --> SBMP
    SBSS --> Edge
    SBSS --> Rod
    SBSS --> Dihedral
    SBSS --> Volume
    SBSS --> Skinned
    SBSS --> LRA
    
    SBMP --> Vertices
    SBMP --> RodStates
    SBMP --> SkinState
    SBMP --> CollidingShapes
    
    SBUC --> DetermineColliding
    DetermineColliding --> ApplyConstraints
```
Sources: [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34-140](), [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:15-116](), [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:17-73]()

## Core Classes

### SoftBodySharedSettings
The `SoftBodySharedSettings` class defines the topology and constraint configuration of a soft body [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:15](). This data is shared between multiple soft body instances that use the same configuration.

**Key members:**
- `mVertices`: Array of `Vertex` structs containing initial position, velocity, and inverse mass [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:307]().
- `mFaces`: Array of `Face` structs defining triangles (3 vertex indices + material index) [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:308]().
- `mEdgeConstraints`: Distance constraints between connected vertices [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:309]().
- `mDihedralBendConstraints`: Constraints to prevent folding along edges [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:310]().
- `mVolumeConstraints`: Tetrahedral volume preservation constraints [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:311]().
- `mSkinnedConstraints`: Constraints to attach vertices to a skinned mesh [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:312]().
- `mLRAConstraints`: Long Range Attachment constraints to prevent excessive stretching [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:314]().
- `mRodStretchShearConstraints`: Cosserat rod stretch and shear constraints [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:315]().
- `mRodBendTwistConstraints`: Cosserat rod bend and twist constraints [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:316]().

**Key methods:**
- `CreateConstraints()`: Auto-generates constraints from faces based on `VertexAttributes` [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:57]().
- `Optimize()`: Reorders constraints for parallel execution [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:93]().
- `CalculateEdgeLengths()`: Computes rest lengths for edge constraints [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:60]().
- `CalculateRodProperties()`: Computes rod reference frames and properties [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:64]().

Sources: [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:13-351](), [Jolt/Physics/SoftBody/SoftBodySharedSettings.cpp:17-107]()

### SoftBodyMotionProperties
The `SoftBodyMotionProperties` class extends `MotionProperties` and contains the runtime state of a soft body [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34]().

**Key members:**
- `mVertices`: Array of `SoftBodyVertex` with current state (position, velocity, collision planes) [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:56]().
- `mSettings`: Reference to the shared `SoftBodySharedSettings` [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:53]().
- `mNumIterations`: Number of constraint solver iterations per substep [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:77]().
- `mPressure`: Pressure coefficient for inflatable bodies [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:81]().
- `mVertexRadius`: Collision offset radius for vertices [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:101]().
- `mLocalBounds`: Local space bounding box [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:105]().

**Key methods:**
- `Initialize()`: Sets up initial state from `SoftBodyCreationSettings` [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:59]().
- `CalculateMassAndInertia()`: Computes total mass and inertia tensor based on vertex distribution [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:24]().
- `DetermineCollidingShapes()`: Finds nearby rigid bodies via broad phase [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:120]().
- `SkinVertices()`: Skins vertices to an animated skeleton relative to the center of mass [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:139]().

Sources: [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:34-140](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:24-105]()

### SoftBodyCreationSettings
Specifies how to create a soft body instance [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:17]().

**Key members:**
- `mSettings`: Reference to `SoftBodySharedSettings` [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:49]().
- `mPosition` / `mRotation`: Initial world state [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:51-52]().
- `mMakeRotationIdentity`: Bake specified rotation into vertices for simulation accuracy [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:70]().
- `mPressure`: Gas law coefficient (n*R*T) for inflatable bodies [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:66]().
- `mUpdatePosition`: Whether vertex motion updates the body's global center of mass [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:69]().

Sources: [Jolt/Physics/SoftBody/SoftBodyCreationSettings.h:17-73](), [Jolt/Physics/SoftBody/SoftBodyCreationSettings.cpp:13-33]()

## Constraint Types

Soft bodies use several constraint types to define material behavior.

**Soft Body Constraint Entities**
```mermaid
graph LR
    subgraph "Distance-Based"
        Edge["Edge<br/>mVertex[2]<br/>mRestLength<br/>mCompliance"]
        LRA["LRA<br/>mVertex<br/>mMaxDistance"]
    end
    
    subgraph "Volume-Based"
        Volume["Volume<br/>mVertex[4]<br/>mSixRestVolume<br/>mCompliance"]
        Pressure["Pressure<br/>Applied to faces<br/>mPressure coefficient"]
    end
    
    subgraph "Angle-Based"
        Dihedral["DihedralBend<br/>mVertex[4]<br/>mCompliance<br/>mInitialAngle"]
    end
    
    subgraph "Rod-Based"
        RodSS["RodStretchShear<br/>mVertex[2]<br/>mLength, mCompliance<br/>mBishop frame"]
        RodBT["RodBendTwist<br/>mRod[2] indices<br/>mCompliance<br/>mOmega0"]
        RodSS --> RodBT
    end
    
    subgraph "Skinning-Based"
        Skinned["Skinned<br/>mVertex, mWeights[]<br/>mMaxDistance<br/>mBackStopDistance"]
        InvBind["InvBind<br/>mJointIndex<br/>mInvBind matrix"]
    end
```
Sources: [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:144-249](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.h:37-47]()

### Edge Constraints
Maintain distance between connected vertices.
- **Structure**: `SoftBodySharedSettings::Edge` [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:144]().
- **Usage**: Primary constraints for cloth. Automatically generated by `CreateConstraints()` [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:57]().

### Dihedral Bend Constraints
Control the angle between two adjacent triangles sharing an edge.
- **Structure**: `SoftBodySharedSettings::DihedralBend` [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:181]().
- **Usage**: Prevents cloth from folding unrealistically. Supports non-planar initial states [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:25]().

### Volume Constraints
Preserve the volume of tetrahedra.
- **Structure**: `SoftBodySharedSettings::Volume` [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:192]().
- **Usage**: Used for bodies requiring internal structure or collapse prevention [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:74]().

### Skinned Constraints
Attach soft body vertices to an animated skinned mesh.
- **Structure**: `SoftBodySharedSettings::Skinned` [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:218]().
- **Usage**: Call `SkinVertices()` each frame with joint matrices [Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp:56]().

### Cosserat Rod Constraints
Simulate thin structures like hair or vegetation using segments with position and orientation.
- **Stretch/Shear**: `RodStretchShear` maintains segment length and orientation [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:154]().
- **Bend/Twist**: `RodBendTwist` constrains the relative rotation between two rod segments [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:173]().

Sources: [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:144-249](), [Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp:42-57]()

## Interaction with Rigid Bodies

Soft bodies interact with rigid bodies through a two-step collision process.

1.  **Shape Determination**: `DetermineCollidingShapes` uses a `CollideShapeBodyCollector` to find rigid bodies in the broad phase [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:127-142]().
2.  **Contact Validation**: The `SoftBodyContactListener::OnSoftBodyContactValidate` callback allows the application to accept/reject contacts or modify mass scaling [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:164]().
3.  **Narrow Phase**: For each colliding rigid body, `Shape::CollectTransformedShapes` is called to find individual leaf shapes that overlap the soft body's bounds [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:179-189]().

Sources: [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp:120-190](), [Samples/Tests/SoftBody/SoftBodyContactListenerTest.cpp:87-144]()

## Utilities

### SoftBodyCreator
A utility namespace used in samples to create common soft body shapes.
- `CreateCloth()`: Generates a grid of vertices and faces with optional corner fixation [Samples/Utils/SoftBodyCreator.cpp:11]().
- `CreateSphere()`: Generates a pressurized sphere using polar coordinates [Samples/Utils/SoftBodyCreator.cpp:70]().

### VertexAttributes
Defines per-vertex properties used during automatic constraint generation [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:39]().
- `mCompliance`: Normal edge stiffness [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:45]().
- `mShearCompliance`: Shear edge stiffness [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:46]().
- `mBendCompliance`: Bend edge stiffness [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:47]().
- `mLRAType`: Type of Long Range Attachment to create [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:48]().

Sources: [Samples/Utils/SoftBodyCreator.cpp:9-136](), [Jolt/Physics/SoftBody/SoftBodySharedSettings.h:39-50]()

---

# Page: Vehicle Physics

# Vehicle Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Math/DynMatrix.h
- Jolt/Physics/Vehicle/MotorcycleController.cpp
- Jolt/Physics/Vehicle/MotorcycleController.h
- Jolt/Physics/Vehicle/TrackedVehicleController.cpp
- Jolt/Physics/Vehicle/TrackedVehicleController.h
- Jolt/Physics/Vehicle/VehicleCollisionTester.cpp
- Jolt/Physics/Vehicle/VehicleCollisionTester.h
- Jolt/Physics/Vehicle/VehicleConstraint.cpp
- Jolt/Physics/Vehicle/VehicleConstraint.h
- Jolt/Physics/Vehicle/VehicleDifferential.cpp
- Jolt/Physics/Vehicle/VehicleEngine.cpp
- Jolt/Physics/Vehicle/VehicleEngine.h
- Jolt/Physics/Vehicle/VehicleTransmission.cpp
- Jolt/Physics/Vehicle/VehicleTransmission.h
- Jolt/Physics/Vehicle/Wheel.cpp
- Jolt/Physics/Vehicle/Wheel.h
- Jolt/Physics/Vehicle/WheeledVehicleController.cpp
- Jolt/Physics/Vehicle/WheeledVehicleController.h
- Samples/Tests/General/MultithreadedTest.cpp
- Samples/Tests/Rig/BigWorldTest.cpp
- Samples/Tests/Rig/KinematicRigTest.cpp
- Samples/Tests/Rig/KinematicRigTest.h
- Samples/Tests/Rig/RigPileTest.cpp
- Samples/Tests/Rig/SoftKeyframedRigTest.cpp
- Samples/Tests/Rig/SoftKeyframedRigTest.h
- Samples/Tests/SoftBody/SoftBodyUpdatePositionTest.h
- Samples/Tests/Vehicle/MotorcycleTest.cpp
- Samples/Tests/Vehicle/MotorcycleTest.h
- Samples/Tests/Vehicle/TankTest.cpp
- Samples/Tests/Vehicle/TankTest.h
- Samples/Tests/Vehicle/VehicleConstraintTest.cpp
- Samples/Tests/Vehicle/VehicleConstraintTest.h
- Samples/Tests/Vehicle/VehicleSixDOFTest.cpp
- Samples/Tests/Vehicle/VehicleStressTest.cpp
- Samples/Tests/Vehicle/VehicleStressTest.h
- Samples/Tests/Vehicle/VehicleTest.cpp
- Samples/Tests/Vehicle/VehicleTest.h
- UnitTests/Physics/WheeledVehicleTests.cpp

</details>



This page covers the vehicle physics subsystem: the classes, configuration structures, and simulation flow used to simulate wheeled vehicles, tracked vehicles, and motorcycles. For general constraint types (hinges, sliders, etc.), see [User Constraints and Motors](#2.8). For character movement without a rigid body vehicle, see [Character Controllers](#3.1).

---

## Overview

Vehicle physics in JoltPhysics is built on top of the constraint system. A `VehicleConstraint` is both a `Constraint` and a `PhysicsStepListener`. Each simulation step it:

1. Runs wheel ground contact tests (raycasts or shape casts).
2. Computes anti-roll bar impulses.
3. Delegates to a `VehicleController` to compute engine/transmission torques and tire forces.
4. Solves suspension spring constraints and longitudinal/lateral tire friction constraints.
5. Applies a pitch/roll limiting constraint to prevent the vehicle from flipping.

Three concrete controller implementations are provided:

| Controller | Use case | Settings class |
|---|---|---|
| `WheeledVehicleController` | Cars, trucks | `WheeledVehicleControllerSettings` |
| `TrackedVehicleController` | Tanks, APCs | `TrackedVehicleControllerSettings` |
| `MotorcycleController` | Two-wheel bikes | `MotorcycleControllerSettings` |

---

## Class Hierarchy

**Vehicle Physics Class Hierarchy**

```mermaid
classDiagram
    class VehicleConstraintSettings {
        +Vec3 mUp
        +Vec3 mForward
        +float mMaxPitchRollAngle
        +Array~WheelSettings~ mWheels
        +VehicleAntiRollBars mAntiRollBars
        +Ref~VehicleControllerSettings~ mController
    }
    class VehicleConstraint {
        +OnStep(context)
        +SetupVelocityConstraint(dt)
        +SolveVelocityConstraint(dt)
        +SolvePositionConstraint(dt, baumgarte)
        +SetVehicleCollisionTester(tester)
        +SetCombineFriction(fn)
        +OverrideGravity(gravity)
    }
    class VehicleControllerSettings {
        <<abstract>>
        +ConstructController()
        +SaveBinaryState()
        +RestoreBinaryState()
    }
    class VehicleController {
        <<abstract>>
        +PreCollide(dt, system)
        +PostCollide(dt, system)
        +SolveLongitudinalAndLateralConstraints(dt)
        +AllowSleep()
    }
    class WheeledVehicleControllerSettings
    class WheeledVehicleController {
        +SetDriverInput(fwd, right, brake, handbrake)
        +GetEngine()
        +GetTransmission()
        +GetDifferentials()
    }
    class TrackedVehicleControllerSettings
    class TrackedVehicleController {
        +SetDriverInput(fwd, leftRatio, rightRatio, brake)
        +GetEngine()
        +GetTransmission()
        +GetTracks()
    }
    class MotorcycleControllerSettings
    class MotorcycleController {
        +EnableLeanController(bool)
        +EnableLeanSteeringLimit(bool)
        +SetLeanSpringConstant(k)
    }
    class WheelSettings {
        +Vec3 mPosition
        +Vec3 mSuspensionDirection
        +Vec3 mSteeringAxis
        +float mSuspensionMinLength
        +float mSuspensionMaxLength
        +SpringSettings mSuspensionSpring
        +float mRadius
        +float mWidth
    }
    class WheelSettingsWV {
        +float mInertia
        +float mAngularDamping
        +float mMaxSteerAngle
        +LinearCurve mLongitudinalFriction
        +LinearCurve mLateralFriction
        +float mMaxBrakeTorque
        +float mMaxHandBrakeTorque
    }
    class WheelSettingsTV {
        +float mLongitudinalFriction
        +float mLateralFriction
    }

    VehicleConstraintSettings --> VehicleControllerSettings
    VehicleConstraintSettings --> WheelSettings
    VehicleConstraint --> VehicleController
    VehicleControllerSettings <|-- WheeledVehicleControllerSettings
    VehicleControllerSettings <|-- TrackedVehicleControllerSettings
    WheeledVehicleControllerSettings <|-- MotorcycleControllerSettings
    VehicleController <|-- WheeledVehicleController
    VehicleController <|-- TrackedVehicleController
    WheeledVehicleController <|-- MotorcycleController
    WheelSettings <|-- WheelSettingsWV
    WheelSettings <|-- WheelSettingsTV
```

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.h:23-41](), [Jolt/Physics/Vehicle/VehicleController.h:1-90](), [Jolt/Physics/Vehicle/WheeledVehicleController.h:19-203](), [Jolt/Physics/Vehicle/TrackedVehicleController.h:17-130](), [Jolt/Physics/Vehicle/MotorcycleController.h:1-119](), [Jolt/Physics/Vehicle/Wheel.h:18-165]()

---

## VehicleConstraint

`VehicleConstraint` is the central class. It is both a `Constraint` and a `PhysicsStepListener` (called once per step before constraints are solved).

### Registration

After creating the constraint, it must be registered with the physics system **twice**:

```cpp
mPhysicsSystem->AddConstraint(mVehicleConstraint);
mPhysicsSystem->AddStepListener(mVehicleConstraint);
```

The corresponding `RemoveStepListener` must be called when destroying the vehicle. Failing to register as a step listener means wheel collision tests and controller updates will never run.

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.h:44-44](), [Samples/Tests/Vehicle/VehicleConstraintTest.cpp:27-27](), [Samples/Tests/Vehicle/MotorcycleTest.cpp:130-131]()

### VehicleConstraintSettings

| Field | Type | Default | Description |
|---|---|---|---|
| `mUp` | `Vec3` | `(0, 1, 0)` | Local-space up vector of the vehicle body [Jolt/Physics/Vehicle/VehicleConstraint.h:31-31]() |
| `mForward` | `Vec3` | `(0, 0, 1)` | Local-space forward vector of the vehicle body [Jolt/Physics/Vehicle/VehicleConstraint.h:32-32]() |
| `mMaxPitchRollAngle` | `float` | `JPH_PI` | Max pitch/roll before anti-tipping constraint activates [Jolt/Physics/Vehicle/VehicleConstraint.h:33-33]() |
| `mWheels` | `Array<Ref<WheelSettings>>` | | List of wheels and their properties [Jolt/Physics/Vehicle/VehicleConstraint.h:34-34]() |
| `mAntiRollBars` | `VehicleAntiRollBars` | | List of anti-roll bars [Jolt/Physics/Vehicle/VehicleConstraint.h:35-35]() |
| `mController` | `Ref<VehicleControllerSettings>` | | Defines acceleration/deceleration logic [Jolt/Physics/Vehicle/VehicleConstraint.h:36-36]() |

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.h:23-41]()

### OnStep Execution Order

**VehicleConstraint::OnStep Sequence**

```mermaid
flowchart TD
    A["OnStep(context)"] --> B["PreStepCallback (optional)"]
    B --> C["Apply gravity override if set\nUpdate mWorldUp from gravity"]
    C --> D["VehicleController::PreCollide(dt)"]
    D --> E["Wheel collision loop\n(full cast or predict from last frame)"]
    E --> F["Compute contact longitudinal/lateral axes\nSet mIsActive flag"]
    F --> G["PostCollideCallback (optional)"]
    G --> H["Compute anti-roll bar impulses"]
    H --> I["VehicleController::PostCollide(dt)"]
    I --> J["PostStepCallback (optional)"]
    J --> K["Sleep inhibit check\n(reset sleep timer if wheels spinning)"]
    K --> L["Increment mCurrentStep"]
```

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:152-326]()

### Wheel Collision Testing

Each wheel fires a ground test once per `mNumStepsBetweenCollisionTestActive` steps (default 1). The seed for staggering tests across steps is derived from the vehicle body ID index [Jolt/Physics/Vehicle/VehicleConstraint.cpp:103-103](), so multiple vehicles in a scene spread their tests across frames.

When a full test is not due for a wheel but the wheel has a cached contact, `PredictContactProperties` extrapolates the contact rather than recasting [Jolt/Physics/Vehicle/VehicleCollisionTester.cpp:105-123]().

Three concrete testers are provided:

| Class | Shape | Best for |
|---|---|---|
| `VehicleCollisionTesterRay` | Ray | Fast, suitable for large wheels with simple geometry [Jolt/Physics/Vehicle/VehicleCollisionTester.h:84-102]() |
| `VehicleCollisionTesterCastSphere` | Sphere cast | Smoother on uneven terrain [Jolt/Physics/Vehicle/VehicleCollisionTester.h:105-123]() |
| `VehicleCollisionTesterCastCylinder` | Cylinder cast | Most accurate wheel representation [Jolt/Physics/Vehicle/VehicleCollisionTester.h:126-144]() |

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:195-273](), [Jolt/Physics/Vehicle/VehicleCollisionTester.cpp:19-103](), [Samples/Tests/Vehicle/VehicleConstraintTest.cpp:41-43]()

### Anti-Roll Bars

`VehicleAntiRollBar` connects a left/right wheel pair. When one wheel compresses more than the other, a corrective impulse proportional to `mStiffness` and the suspension length difference is applied.

If either wheel is not in contact, no impulse is applied [Jolt/Physics/Vehicle/VehicleConstraint.cpp:290-291]().

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:279-300](), [Jolt/Physics/Vehicle/VehicleAntiRollBar.h]()

### Pitch/Roll Constraint

`VehicleConstraint` maintains an `AngleConstraintPart` named `mPitchRollPart`. When the angle between the world up vector and the vehicle up vector exceeds `mMaxPitchRollAngle`, a torque is applied to rotate the vehicle back [Jolt/Physics/Vehicle/VehicleConstraint.cpp:401-424](). This is purely a stability aid and is optional (set to `JPH_PI` to disable).

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.h:75-77](), [Jolt/Physics/Vehicle/VehicleConstraint.cpp:401-424]()

### Callbacks

Three `StepCallback` functions can be registered on `VehicleConstraint`:

| Callback | Timing | Typical use |
|---|---|---|
| `mPreStepCallback` | Before wheel collision | Apply steering input [Jolt/Physics/Vehicle/VehicleConstraint.cpp:161-162]() |
| `mPostCollideCallback` | After wheel collision, before solving | Read contact data or modify velocity [Jolt/Physics/Vehicle/VehicleConstraint.h:101-104]() |
| `mPostStepCallback` | After constraint solve | Post-physics adjustments [Jolt/Physics/Vehicle/VehicleConstraint.h:106-109]() |

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.h:92-111]()

---

## Wheel Settings and Runtime State

### WheelSettings (Base)

`WheelSettings` defines the geometry of one wheel attachment point on the vehicle body.

| Field | Default | Description |
|---|---|---|
| `mPosition` | `(0,0,0)` | Suspension attachment in body-local space [Jolt/Physics/Vehicle/Wheel.h:29-29]() |
| `mSuspensionForcePoint` | `(0,0,0)` | Force application point [Jolt/Physics/Vehicle/Wheel.h:30-30]() |
| `mSuspensionDirection` | `(0,-1,0)` | Down direction for suspension travel [Jolt/Physics/Vehicle/Wheel.h:31-31]() |
| `mSteeringAxis` | `(0,1,0)` | Axis around which the wheel steers [Jolt/Physics/Vehicle/Wheel.h:32-32]() |
| `mWheelUp` | `(0,1,0)` | Up vector of wheel in neutral position [Jolt/Physics/Vehicle/Wheel.h:33-33]() |
| `mWheelForward` | `(0,0,1)` | Forward vector of wheel in neutral position [Jolt/Physics/Vehicle/Wheel.h:34-34]() |
| `mSuspensionMinLength` | `0.3` | Compressed suspension length (m) [Jolt/Physics/Vehicle/Wheel.h:35-35]() |
| `mSuspensionMaxLength` | `0.5` | Extended suspension length (m) [Jolt/Physics/Vehicle/Wheel.h:36-36]() |
| `mSuspensionSpring` | FrequencyAndDamping, 1.5 Hz, 0.5 | Spring configuration [Jolt/Physics/Vehicle/Wheel.h:38-38]() |
| `mRadius` | `0.3` | Wheel radius (m) [Jolt/Physics/Vehicle/Wheel.h:39-39]() |
| `mEnableSuspensionForcePoint` | `false` | If true, forces are applied at a fixed body-space point [Jolt/Physics/Vehicle/Wheel.h:41-41]() |

Sources: [Jolt/Physics/Vehicle/Wheel.h:18-42]()

### Wheel (Runtime State)

The base `Wheel` class holds per-step data:

- `mAngularVelocity`, `mAngle` — spin state [Jolt/Physics/Vehicle/Wheel.h:58-67]()
- `mSteerAngle` — current steer angle [Jolt/Physics/Vehicle/Wheel.h:70-73]()
- `mContactBodyID`, `mContactSubShapeID` — ground contact [Jolt/Physics/Vehicle/Wheel.h:79-82]()
- `mContactPosition`, `mContactNormal`, `mContactLongitudinal`, `mContactLateral` — contact geometry [Jolt/Physics/Vehicle/Wheel.h:85-97]()
- `mSuspensionLength` — current suspension compression [Jolt/Physics/Vehicle/Wheel.h:100-100]()
- `mSuspensionPart`, `mLongitudinalPart`, `mLateralPart` — constraint parts [Jolt/Physics/Vehicle/Wheel.h:106-112]()

### WheelSettingsWV / WheelWV (Wheeled Vehicle)

`WheelSettingsWV` extends `WheelSettings` for cars:

| Field | Default | Description |
|---|---|---|
| `mInertia` | `0.9` | Wheel rotational inertia (kg·m²) [Jolt/Physics/Vehicle/WheeledVehicleController.h:31-31]() |
| `mAngularDamping` | `0.2` | Spin damping coefficient [Jolt/Physics/Vehicle/WheeledVehicleController.h:32-32]() |
| `mMaxSteerAngle` | `70°` | Maximum steer angle [Jolt/Physics/Vehicle/WheeledVehicleController.h:33-33]() |
| `mLongitudinalFriction` | LinearCurve | Friction vs. slip ratio [Jolt/Physics/Vehicle/WheeledVehicleController.h:34-34]() |
| `mLateralFriction` | LinearCurve | Friction vs. slip angle [Jolt/Physics/Vehicle/WheeledVehicleController.h:35-35]() |
| `mMaxBrakeTorque` | `1500` Nm | Maximum brake torque [Jolt/Physics/Vehicle/WheeledVehicleController.h:36-36]() |

Sources: [Jolt/Physics/Vehicle/WheeledVehicleController.h:19-38]()

---

## WheeledVehicleController

`WheeledVehicleController` simulates a conventional car with engine, gearbox, and differentials.

### Simulation Data Flow

**WheeledVehicleController Data Flow**

```mermaid
flowchart LR
    INPUT["SetDriverInput(fwd,right,brake,handbrake)"]
    ENGINE["VehicleEngine\nmCurrentRPM\nmMaxTorque\nmNormalizedTorque"]
    TRANS["VehicleTransmission\nmGearRatios\nmClutchStrength\nmMode"]
    DIFF["VehicleDifferential\nmLeftWheel / mRightWheel\nmDifferentialRatio\nmLeftRightSplit\nmEngineTorqueRatio"]
    WHEELS["WheelWV\nmAngularVelocity\nmLongitudinalSlip\nmLateralSlip"]
    SOLVER["SolveLongitudinalAndLateralConstraints\nAxisConstraintPart per wheel"]
    BODY["Vehicle Body Velocity"]

    INPUT --> ENGINE
    INPUT --> TRANS
    ENGINE --> TRANS
    TRANS --> DIFF
    DIFF --> WHEELS
    WHEELS --> SOLVER
    SOLVER --> BODY
    BODY --> WHEELS
```

Sources: [Jolt/Physics/Vehicle/WheeledVehicleController.cpp:266-656](), [Jolt/Physics/Vehicle/WheeledVehicleController.h:89-203]()

### VehicleEngine

`VehicleEngineSettings` / `VehicleEngine` (in [Jolt/Physics/Vehicle/VehicleEngine.h]())

| Field | Default | Description |
|---|---|---|
| `mMaxTorque` | `500` Nm | Peak torque [Jolt/Physics/Vehicle/VehicleEngine.h:28-28]() |
| `mMinRPM` | `1000` | Idle RPM [Jolt/Physics/Vehicle/VehicleEngine.h:29-29]() |
| `mMaxRPM` | `6000` | Redline RPM [Jolt/Physics/Vehicle/VehicleEngine.h:30-30]() |
| `mNormalizedTorque` | LinearCurve | Torque curve vs. RPM [Jolt/Physics/Vehicle/VehicleEngine.h:31-31]() |
| `mInertia` | `0.5` kg·m² | Engine rotational inertia [Jolt/Physics/Vehicle/VehicleEngine.h:32-32]() |

The engine is coupled to the wheels via an implicit Euler integration that solves the clutch/engine/wheel angular velocity system as a linear equation using Gaussian elimination [Jolt/Physics/Vehicle/WheeledVehicleController.cpp:411-601]().

### VehicleTransmission

`VehicleTransmissionSettings` / `VehicleTransmission` (in [Jolt/Physics/Vehicle/VehicleTransmission.h]())

| Field | Default | Description |
|---|---|---|
| `mMode` | `Auto` | `Auto` or `Manual` gear switching [Jolt/Physics/Vehicle/VehicleTransmission.h:46-46]() |
| `mGearRatios` | `{2.66, ...}` | Forward gear ratios [Jolt/Physics/Vehicle/VehicleTransmission.h:47-47]() |
| `mSwitchTime` | `0.5` s | Time to engage a new gear [Jolt/Physics/Vehicle/VehicleTransmission.h:49-49]() |
| `mShiftUpRPM` | `4000` | RPM threshold for automatic upshift [Jolt/Physics/Vehicle/VehicleTransmission.h:52-52]() |

### VehicleDifferential

`VehicleDifferentialSettings` (in [Jolt/Physics/Vehicle/VehicleDifferential.h]())

| Field | Description |
|---|---|
| `mLeftWheel` | Wheel index for left side [Jolt/Physics/Vehicle/VehicleDifferential.h:17-17]() |
| `mRightWheel` | Wheel index for right side [Jolt/Physics/Vehicle/VehicleDifferential.h:18-18]() |
| `mDifferentialRatio` | Gear ratio between clutch and wheel [Jolt/Physics/Vehicle/VehicleDifferential.h:19-19]() |
| `mEngineTorqueRatio` | Fraction of engine torque to this differential [Jolt/Physics/Vehicle/VehicleDifferential.h:21-21]() |

Sources: [Jolt/Physics/Vehicle/WheeledVehicleController.h:84-86](), [Jolt/Physics/Vehicle/WheeledVehicleController.cpp:293-410]()

---

## TrackedVehicleController

`TrackedVehicleController` models a vehicle with continuous tracks. Each track (`VehicleTrack`) has a single `mAngularVelocity` shared by all wheels on that side [Jolt/Physics/Vehicle/TrackedVehicleController.h:61-61]().

### Steering Model

Tracked vehicles steer by applying different speed ratios to left and right tracks via `SetDriverInput`. `SyncLeftRightTracks` solves for track velocities based on their relative inertias and the commanded ratio [Jolt/Physics/Vehicle/TrackedVehicleController.cpp:188-208]().

### VehicleTrackSettings

| Field | Description |
|---|---|
| `mWheels` | Array of wheel indices [Jolt/Physics/Vehicle/TrackedVehicleController.h:34-34]() |
| `mDrivenWheel` | Index of the wheel receiving torque [Jolt/Physics/Vehicle/TrackedVehicleController.h:35-35]() |
| `mInertia` | Rotational inertia of the track [Jolt/Physics/Vehicle/TrackedVehicleController.h:36-36]() |
| `mDifferentialRatio` | Gear ratio from transmission to track [Jolt/Physics/Vehicle/TrackedVehicleController.h:39-39]() |

Sources: [Jolt/Physics/Vehicle/TrackedVehicleController.cpp:56-64](), [Jolt/Physics/Vehicle/TrackedVehicleController.h:55-130]()

---

## MotorcycleController

`MotorcycleController` extends `WheeledVehicleController` with a lean correction spring that keeps the motorcycle balanced [Jolt/Physics/Vehicle/MotorcycleController.h:12-12]().

### Lean Spring Mechanics

The controller computes a `mTargetLean` direction from the net impulse applied by the ground to the wheels (suspension + lateral friction) [Jolt/Physics/Vehicle/MotorcycleController.cpp:103-107]().

A PD+I controller applies an angular impulse around the forward axis to drive the current lean toward the target. It also limits steering based on the max lean angle to maintain stability [Jolt/Physics/Vehicle/MotorcycleController.cpp:141-149]().

| Setting | Default | Description |
|---|---|---|
| `mMaxLeanAngle` | `45°` | Maximum lean angle allowed [Jolt/Physics/Vehicle/MotorcycleController.h:27-27]() |
| `mLeanSpringConstant` | `5000` | Spring stiffness [Jolt/Physics/Vehicle/MotorcycleController.h:28-28]() |
| `mLeanSmoothingFactor` | `0.8` | EMA factor for target lean smoothing [Jolt/Physics/Vehicle/MotorcycleController.h:32-32]() |

Sources: [Jolt/Physics/Vehicle/MotorcycleController.h:13-119](), [Jolt/Physics/Vehicle/MotorcycleController.cpp:91-261]()

---

## Suspension Spring Calculation

The suspension uses `AxisConstraintPart` components. When the spring mode is `FrequencyAndDamping`, the effective mass is computed analytically to make the spring frequency independent of vehicle inertia distribution [Jolt/Physics/Vehicle/VehicleConstraint.cpp:427-522]().

The suspension produces a one-sided constraint. When the suspension reaches `mSuspensionMinLength`, a hard position constraint (`mSuspensionMaxUpPart`) is also activated [Jolt/Physics/Vehicle/VehicleConstraint.cpp:461-464]().

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:427-522]()

---

## Friction Combination

The default friction combine function uses the geometric mean. This can be replaced via `VehicleConstraint::SetCombineFriction` to implement material-specific friction tables [Jolt/Physics/Vehicle/VehicleConstraint.h:85-90]().

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.h:85-90](), [Jolt/Physics/Vehicle/VehicleConstraint.cpp:313-314]()

---

## State Serialization

`VehicleConstraint` supports binary serialization through `SaveBinaryState` / `RestoreBinaryState` [Jolt/Physics/Vehicle/VehicleConstraint.cpp:29-76](). This includes saving the controller type via its RTTI hash [Jolt/Physics/Vehicle/VehicleConstraint.cpp:47-48]().

Runtime state (velocities, angles, contact data) is saved via `SaveState` / `RestoreState` [Jolt/Physics/Vehicle/VehicleConstraint.cpp:637-705]().

Sources: [Jolt/Physics/Vehicle/VehicleConstraint.cpp:29-76](), [Jolt/Physics/Vehicle/VehicleConstraint.cpp:637-705]()

---

## Typical Setup Pattern

**VehicleConstraint Setup Sequence**

```mermaid
sequenceDiagram
    participant App
    participant BodyInterface
    participant VehicleConstraintSettings
    participant VehicleConstraint
    participant PhysicsSystem

    App->>BodyInterface: "CreateBody(BodyCreationSettings) → car_body"
    App->>BodyInterface: "AddBody(car_body, Activate)"
    App->>VehicleConstraintSettings: "new VehicleConstraintSettings"
    App->>VehicleConstraintSettings: "Add WheelSettingsWV per wheel"
    App->>VehicleConstraintSettings: "Set WheeledVehicleControllerSettings"
    App->>VehicleConstraintSettings: "Set mAntiRollBars if needed"
    App->>VehicleConstraint: "new VehicleConstraint(*car_body, settings)"
    App->>VehicleConstraint: "SetVehicleCollisionTester(tester)"
    App->>PhysicsSystem: "AddConstraint(mVehicleConstraint)"
    App->>PhysicsSystem: "AddStepListener(mVehicleConstraint)"
    note over App: "Each frame before PhysicsSystem::Update:"
    App->>VehicleConstraint: "GetController()->SetDriverInput(fwd, right, brake, handbrake)"
```

Sources: [Samples/Tests/Vehicle/VehicleConstraintTest.cpp:30-173](), [Samples/Tests/Vehicle/MotorcycleTest.cpp:30-134]()

---

# Page: Ragdoll and Skeleton Systems

# Ragdoll and Skeleton Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- HelloWorld/HelloWorld.cmake
- HelloWorld/HelloWorld.cpp
- Jolt/Core/Factory.cpp
- Jolt/Core/Factory.h
- Jolt/Physics/Hair/RegisterHair.cpp
- Jolt/Physics/Hair/RegisterHair.h
- Jolt/Physics/Ragdoll/Ragdoll.cpp
- Jolt/Physics/Ragdoll/Ragdoll.h
- Jolt/RegisterTypes.cpp
- Jolt/RegisterTypes.h
- Jolt/Skeleton/SkeletalAnimation.cpp
- Jolt/Skeleton/SkeletalAnimation.h
- Jolt/Skeleton/Skeleton.cpp
- Jolt/Skeleton/Skeleton.h
- Jolt/Skeleton/SkeletonMapper.cpp
- Jolt/Skeleton/SkeletonMapper.h
- Samples/Tests/Hair/HairTest.cpp
- Samples/Tests/Rig/PoweredRigTest.cpp
- Samples/Tests/Rig/PoweredRigTest.h
- Samples/Tests/Rig/SkeletonMapperTest.cpp
- Samples/Tests/Rig/SkeletonMapperTest.h
- Samples/Utils/RagdollLoader.cpp

</details>



The Ragdoll and Skeleton systems in Jolt provide a high-level framework for managing articulated characters. This includes the physical representation (Ragdoll), the hierarchical data structures (Skeleton), and the utilities required to drive physics with animation (SkeletalAnimation) or retarget motion between different rigs (SkeletonMapper).

## System Architecture

The ragdoll system bridges the gap between the core physics engine (Bodies and Constraints) and the animation system. A `Ragdoll` is essentially a collection of `Body` objects connected by `TwoBodyConstraint` objects, organized according to a `Skeleton` hierarchy.

### Core Entity Map

The following diagram shows how natural language concepts map to specific classes in the Jolt codebase.

**Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Skeletal Data"
        A["Skeleton Structure"] --> B["Skeleton"]
        C["Animation Data"] --> D["SkeletalAnimation"]
        E["Current State"] --> F["SkeletonPose"]
    end

    subgraph "Physical Representation"
        G["Ragdoll Definition"] --> H["RagdollSettings"]
        I["Runtime Ragdoll"] --> J["Ragdoll"]
        K["Rigid Body Part"] --> L["RagdollSettings::Part"]
    end

    subgraph "Utilities"
        M["Animation Retargeting"] --> N["SkeletonMapper"]
        O["Loading Utility"] --> P["RagdollLoader"]
    end

    J -->|Contains| B
    H -->|Defines| L
    J -->|Creates| JPH_Body["Body"]
    J -->|Creates| JPH_Constraint["TwoBodyConstraint"]
```
**Sources:** [Jolt/Physics/Ragdoll/Ragdoll.h:21-136](), [Jolt/Skeleton/Skeleton.h:1-20](), [Jolt/Skeleton/SkeletonMapper.h:13-14]()

---

## The Ragdoll Class

The `Ragdoll` class is the runtime instance of an articulated character. It manages the lifecycle of the bodies and constraints that make up the character within a `PhysicsSystem`.

### Key Functions and Data Flow
- **Initialization**: Created via `RagdollSettings::CreateRagdoll` [Jolt/Physics/Ragdoll/Ragdoll.h:62]().
- **Integration**: Added to the simulation using `AddToPhysicsSystem` [Jolt/Physics/Ragdoll/Ragdoll.h:148](), which creates the actual `Body` and `Constraint` instances.
- **Pose Management**: `SetPose` [Jolt/Physics/Ragdoll/Ragdoll.h:172]() updates the physical bodies to match a `SkeletonPose`.
- **Motor Control**: `DriveToPoseUsingMotors` [Jolt/Physics/Ragdoll/Ragdoll.h:185-188]() calculates and applies motor targets to the ragdoll's constraints to make it follow an animation.

**Ragdoll Runtime Data Flow**
```mermaid
flowchart LR
    Settings["RagdollSettings"] -- "CreateRagdoll()" --> Instance["Ragdoll Instance"]
    Instance -- "AddToPhysicsSystem()" --> PhysSys["PhysicsSystem"]
    
    Animation["SkeletalAnimation"] -- "Sample()" --> Pose["SkeletonPose"]
    Pose -- "DriveToPoseUsingMotors()" --> Instance
    
    Instance -- "GetPose()" --> Visuals["Renderer / Skinning"]
```
**Sources:** [Jolt/Physics/Ragdoll/Ragdoll.h:142-190](), [Samples/Tests/Rig/PoweredRigTest.cpp:111-114]()

---

## RagdollSettings and Stabilization

`RagdollSettings` contains the blueprint for a ragdoll. Because ragdolls are often composed of many small bodies connected by constraints, they can be prone to numerical instability.

### Stabilization Logic
The `Stabilize()` method [Jolt/Physics/Ragdoll/Ragdoll.cpp:51-210]() implements techniques based on Oliver Strunk's "Stop my Constraints from Blowing Up!":
1.  **Mass Ratio Limiting**: Ensures the mass ratio between parent and child bodies stays within a reasonable range (default 0.8 to 1.2) [Jolt/Physics/Ragdoll/Ragdoll.cpp:108-123]().
2.  **Inertia Adjustment**: Increases the inertia of parent bodies so they are at least as large as the sum of their children's inertia, preventing "the tail wagging the dog" [Jolt/Physics/Ragdoll/Ragdoll.cpp:162-184]().

### Constraint Priorities
To improve solver convergence, `CalculateConstraintPriorities` [Jolt/Physics/Ragdoll/Ragdoll.h:33]() sets higher priority for constraints near the root (e.g., hips) and lower priority for leaves (e.g., fingers). This ensures the solver focuses on the most critical joints first.

**Sources:** [Jolt/Physics/Ragdoll/Ragdoll.cpp:51-184](), [Jolt/Physics/Ragdoll/Ragdoll.h:21-47]()

---

## Skeleton and Animation

The skeleton system provides the hierarchical framework used by both the animation and the ragdoll.

| Class | Responsibility |
| :--- | :--- |
| `Skeleton` | Stores the joint hierarchy (names and parent indices) [Jolt/Skeleton/Skeleton.h:35](). |
| `SkeletalAnimation` | Contains keyframe data for translations, rotations, and scales [Jolt/Skeleton/SkeletalAnimation.h:74](). |
| `SkeletonPose` | Stores the current state (local or model space) of a skeleton [Jolt/Skeleton/SkeletonPose.h:25](). |

### SkeletonMapper
`SkeletonMapper` [Jolt/Skeleton/SkeletonMapper.h:13]() is a utility for retargeting. It maps a low-detail ragdoll skeleton to a high-detail animation skeleton. It supports:
- **1-on-1 Mappings**: Direct joint correspondence [Jolt/Skeleton/SkeletonMapper.h:17]().
- **Joint Chains**: Mapping a single physical bone to a chain of multiple animation bones [Jolt/Skeleton/SkeletonMapper.h:34]().
- **Unmapped Joints**: Handling joints that exist in one skeleton but not the other [Jolt/Skeleton/SkeletonMapper.h:45]().

**Sources:** [Jolt/Skeleton/SkeletonMapper.h:13-62](), [Jolt/Skeleton/SkeletonMapper.cpp:11-110]()

---

## Powered Ragdolls

Ragdolls in Jolt can be "powered," meaning they use motors to track an animation pose while still reacting to physical collisions.

### Driving Mechanisms
There are two primary ways to drive a ragdoll to a pose:
1.  **Kinematic/Keyframed**: Directly setting the velocity or position of bodies.
2.  **Powered (Motors)**: Using `DriveToPoseUsingMotors`. This uses the `MotorSettings` of the underlying constraints (Hinge, SwingTwist, etc.) [Jolt/Physics/Ragdoll/Ragdoll.h:185]().

### Implementation Detail: `DriveToPoseUsingMotors`
This function iterates through all constraints in the ragdoll. For each joint:
1.  It retrieves the target rotation from the `SkeletonPose`.
2.  It calculates the required motor velocity or position target [Samples/Tests/Rig/PoweredRigTest.cpp:111-114]().
3.  If a delta time is provided, it can also calculate the required angular velocity to reach the target in the next frame, providing much stiffer tracking [Jolt/Physics/Ragdoll/Ragdoll.h:188]().

**Sources:** [Jolt/Physics/Ragdoll/Ragdoll.h:185-190](), [Samples/Tests/Rig/PoweredRigTest.cpp:93-115]()

---

## RagdollLoader Utility

The `RagdollLoader` (found in the Samples utility) provides a reference implementation for loading ragdolls from disk and configuring them for simulation.

### Loading Workflow
1.  **Read Object**: Uses `ObjectStreamIn` to deserialize `RagdollSettings` [Samples/Utils/RagdollLoader.cpp:29]().
2.  **Override Settings**: Optionally changes the `EMotionType` (e.g., to `Dynamic`) and `ObjectLayer` [Samples/Utils/RagdollLoader.cpp:32-38]().
3.  **Constraint Conversion**: Can convert complex `SwingTwistConstraint` settings into simpler `Fixed` or `Hinge` constraints based on user preference [Samples/Utils/RagdollLoader.cpp:41-107]().
4.  **Finalize**: Calls `Stabilize()`, `CalculateConstraintPriorities()`, and builds internal lookup tables [Samples/Utils/RagdollLoader.cpp:113-120]().

**Sources:** [Samples/Utils/RagdollLoader.cpp:24-123]()

---

# Page: Integration and Usage

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build/README.md
- Docs/Architecture.md
- Docs/PerformanceTest.md
- Docs/ProjectsUsingJolt.md
- Docs/Samples.md
- Doxyfile
- HelloWorld/HelloWorld.cmake
- HelloWorld/HelloWorld.cpp
- Jolt/Core/Factory.cpp
- Jolt/Core/Factory.h
- Jolt/Physics/Hair/RegisterHair.cpp
- Jolt/Physics/Hair/RegisterHair.h
- Jolt/RegisterTypes.cpp
- Jolt/RegisterTypes.h
- Jolt/Skeleton/SkeletalAnimation.cpp
- Jolt/Skeleton/SkeletalAnimation.h
- README.md
- Samples/Tests/Hair/HairTest.cpp
- doxygen-awesome.css
- run_doxygen.bat

</details>



This page provides practical guidance for integrating JoltPhysics into applications. It covers `PhysicsSystem` initialization, body lifecycle management through `BodyInterface`, collision filtering configuration, contact callbacks, and state serialization patterns. For architectural details, see [Core Architecture](#2). For specialized systems, see [Specialized Physics Systems](#3).

## Setup and Initialization

Integrating Jolt Physics requires a specific sequence of calls to set up global systems before initializing the `PhysicsSystem`. For a step-by-step guide, see [Setup and Initialization](#4.1).

### Global Initialization
Before any physics objects are created, the global factory and type registry must be configured.
1. **Allocator**: Call `RegisterDefaultAllocator()` or provide custom function pointers to `Allocate`, `Free`, etc. [Jolt/RegisterTypes.cpp:96-98]().
2. **Factory**: Create the singleton `Factory::sInstance = new Factory()`. [Jolt/Core/Factory.cpp:11]().
3. **Type Registry**: Call `RegisterTypes()` to populate the factory with RTTI for shapes and constraints. [Jolt/RegisterTypes.h:21-24]().

### PhysicsSystem Initialization
The `PhysicsSystem::Init` method requires several interfaces that define how objects interact.

| Component | Role | Code Entity |
|-----------|------|-------------|
| **BroadPhaseLayerInterface** | Maps `ObjectLayer` to `BroadPhaseLayer`. | `BroadPhaseLayerInterface` [HelloWorld/HelloWorld.cpp:111-146]() |
| **ObjectLayerPairFilter** | Determines if two `ObjectLayer`s collide. | `ObjectLayerPairFilter` [HelloWorld/HelloWorld.cpp:79-95]() |
| **ObjectVsBroadPhaseLayerFilter** | Determines if an `ObjectLayer` collides with a `BroadPhaseLayer`. | `ObjectVsBroadPhaseLayerFilter` [HelloWorld/HelloWorld.cpp:149-165]() |

Sources: [HelloWorld/HelloWorld.cpp:71-165](), [Jolt/RegisterTypes.cpp:96-103]()

## Working with Bodies

The `BodyInterface` is the primary entry point for manipulating the simulation. It provides a thread-safe way to interact with bodies using `BodyID`s. For practical examples, see [Working with Bodies](#4.2).

### Body Lifecycle
Bodies are created from `BodyCreationSettings` (for rigid bodies) or `SoftBodyCreationSettings`.

**Body State Machine**
```mermaid
graph TD
    Settings["BodyCreationSettings [Jolt/Physics/Body/BodyCreationSettings.h]"] -- "BodyInterface::CreateBody" --> B["Body (Allocated)"]
    B -- "BodyInterface::AddBody" --> BP["In BroadPhase (Simulating)"]
    BP -- "BodyInterface::RemoveBody" --> B
    B -- "BodyInterface::DestroyBody" --> Dead["Deleted"]
    
    subgraph "Batch Optimization [Docs/Architecture.md:35-42]"
        BP1["AddBodiesPrepare"] --> BP2["AddBodiesFinalize"]
    end
```

### Access and Locking
Because Jolt is heavily multi-threaded, accessing body data directly is unsafe during `PhysicsSystem::Update`. 
- **BodyInterface**: Methods like `GetPosition` or `SetLinearVelocity` handle locking internally. [Docs/Architecture.md:26-33]().
- **Manual Locking**: Use `BodyLockRead` or `BodyLockWrite` to perform multiple operations under a single lock for better performance. [Build/README.md:41]().

Sources: [Docs/Architecture.md:11-45](), [HelloWorld/HelloWorld.cpp:131-132]()

## Collision Filtering and Layers

Collision filtering in Jolt is hierarchical, moving from coarse broad-phase checks to fine-grained group filtering. For details, see [Collision Filtering and Layers](#4.3).

### Layer Hierarchy
1. **BroadPhaseLayer**: High-level groups (e.g., `NON_MOVING` vs. `MOVING`) used to partition the broad-phase acceleration structures. [HelloWorld/HelloWorld.cpp:102-107]().
2. **ObjectLayer**: User-defined categories (e.g., `Layers::MOVING`). [HelloWorld/HelloWorld.cpp:71-76]().
3. **CollisionGroup**: Uses `GroupFilter` to handle specific pair-wise rejections (e.g., a character's own limbs not hitting each other). [Jolt/RegisterTypes.cpp:58-59]().

Sources: [HelloWorld/HelloWorld.cpp:71-165](), [Jolt/RegisterTypes.cpp:57-60]()

## Contact Callbacks and Listeners

Custom logic for collisions (like playing sounds or handling triggers) is implemented via the `ContactListener`. For a guide on implementation, see [Contact Callbacks and Listeners](#4.4).

### Callback Sequence
- **OnContactValidate**: Fired during narrow-phase. Returning `ValidateResult::AcceptAllContactsForThisBodyPair` allows the contact. [HelloWorld/HelloWorld.cpp:172-178]().
- **OnContactAdded**: Fired when a new contact is created. Use this to modify `ContactSettings`. [HelloWorld/HelloWorld.cpp:180-183]().
- **OnContactPersisted**: Fired every frame the contact remains. [HelloWorld/HelloWorld.cpp:185-188]().
- **OnContactRemoved**: Fired when bodies separate. [HelloWorld/HelloWorld.cpp:190-193]().

Sources: [HelloWorld/HelloWorld.cpp:168-194](), [Docs/Samples.md:86-88]()

## State Management and Serialization

Jolt provides robust systems for saving the simulation state for replays or save games. For details, see [State Management and Serialization](#4.5).

### Save and Restore
- **StateRecorder**: An interface for binary streams. `PhysicsSystem::SaveState` writes out simulation state. [Docs/PerformanceTest.md:23-24]().
- **PhysicsScene**: A high-level container used to serialize a collection of bodies and constraints into a single file for loading levels. [Jolt/RegisterTypes.cpp:56]().
- **Deterministic Replay**: By restoring state and providing identical inputs, the simulation behaves identically across platforms if `JPH_CROSS_PLATFORM_DETERMINISTIC` is enabled. [Build/README.md:26-34]().

### Factory-Based Deserialization
Jolt uses a reflection system (RTTI) to recreate shapes and constraints from files. The `Factory` maps class names or hashes to creation functions. [Jolt/RegisterTypes.cpp:134-150]().

**Serialization Pipeline**
```mermaid
flowchart LR
    File["Binary Data"] --> OS["ObjectStreamIn [Jolt/ObjectStream/ObjectStreamIn.h]"]
    OS --> Fact["Factory::sInstance [Jolt/Core/Factory.h]"]
    Fact -- "RTTI::CreateObject" --> RTTI["JPH_DECLARE_RTTI_WITH_NAMESPACE_FOR_FACTORY"]
    RTTI --> Obj["Restored PhysicsScene / ShapeSettings"]
```

Sources: [Jolt/RegisterTypes.cpp:32-61](), [Jolt/Core/Factory.cpp:11-30](), [Docs/PerformanceTest.md:23-26]()

## Summary of Key Entities

| Code Entity | Purpose | File Pointer |
|-------------|---------|--------------|
| `PhysicsSystem` | The main simulation engine. | [HelloWorld/HelloWorld.cpp:16]() |
| `BodyInterface` | Thread-safe API for body management. | [Docs/Architecture.md:26]() |
| `ContactListener` | Interface for collision events. | [HelloWorld/HelloWorld.cpp:168]() |
| `Factory` | Singleton for type-safe object creation. | [Jolt/Core/Factory.h:13]() |
| `RegisterTypes` | Initializes the RTTI system and collision dispatch. | [Jolt/RegisterTypes.h:21-24]() |

Sources: [HelloWorld/HelloWorld.cpp:11-20](), [Docs/Architecture.md:26-33](), [Jolt/RegisterTypes.h:21-27]()

---

# Page: Setup and Initialization

# Setup and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- HelloWorld/HelloWorld.cmake
- HelloWorld/HelloWorld.cpp
- Jolt/Core/Array.h
- Jolt/Core/Atomics.h
- Jolt/Core/Factory.cpp
- Jolt/Core/Factory.h
- Jolt/Core/HashTable.h
- Jolt/Core/JobSystem.h
- Jolt/Core/JobSystem.inl
- Jolt/Core/JobSystemThreadPool.cpp
- Jolt/Core/JobSystemThreadPool.h
- Jolt/Core/JobSystemWithBarrier.cpp
- Jolt/Core/JobSystemWithBarrier.h
- Jolt/Core/Memory.cpp
- Jolt/Core/Memory.h
- Jolt/Core/Reference.h
- Jolt/Core/STLAlignedAllocator.h
- Jolt/Core/STLAllocator.h
- Jolt/Core/STLTempAllocator.h
- Jolt/Core/Semaphore.cpp
- Jolt/Core/Semaphore.h
- Jolt/Core/StaticArray.h
- Jolt/Core/TempAllocator.h
- Jolt/Core/TickCounter.cpp
- Jolt/Physics/Hair/RegisterHair.cpp
- Jolt/Physics/Hair/RegisterHair.h
- Jolt/Physics/PhysicsUpdateContext.cpp
- Jolt/RegisterTypes.cpp
- Jolt/RegisterTypes.h
- Jolt/Skeleton/SkeletalAnimation.cpp
- Jolt/Skeleton/SkeletalAnimation.h
- Samples/Tests/Hair/HairTest.cpp
- TestFramework/Utils/CustomMemoryHook.cpp
- UnitTests/Core/ArrayTest.cpp
- UnitTests/Core/UnorderedSetTest.cpp

</details>



This page covers the mandatory sequence of steps required to initialize JoltPhysics in an application: memory setup, type registration, allocator and job system construction, collision layer configuration, and `PhysicsSystem` initialization. It also covers teardown in the correct order.

For working with bodies after initialization, see [Working with Bodies](#4.2). For collision filtering details, see [Collision Filtering and Layers](#4.3). For contact callbacks, see [Contact Callbacks and Listeners](#4.4).

---

## Initialization Overview

JoltPhysics requires a fixed initialization sequence. Many steps have hard ordering requirements enforced by assertions at runtime. The full sequence from startup to first simulation step is shown below.

**Initialization Sequence**

```mermaid
flowchart TD
    A["RegisterDefaultAllocator()"] --> B
    B["Set Trace and AssertFailed callbacks"] --> C
    C["Factory::sInstance = new Factory()"] --> D
    D["RegisterTypes()"] --> E
    E["Construct TempAllocatorImpl(size)"] --> F
    F["Construct JobSystemThreadPool(maxJobs, maxBarriers, numThreads)"] --> G
    G["Implement BroadPhaseLayerInterface\nObjectLayerPairFilter\nObjectVsBroadPhaseLayerFilter"] --> H
    H["PhysicsSystem::Init(maxBodies, mutexes, maxPairs,\nmaxContacts, bpInterface, ovbpFilter, ovoPairFilter)"] --> I
    I["Optional: SetBodyActivationListener()"] --> J
    J["Optional: SetContactListener()"] --> K
    K["GetBodyInterface() -> create bodies"] --> L
    L["PhysicsSystem::Update(dt, steps, tempAlloc, jobSystem)"]
```

Sources: [HelloWorld/HelloWorld.cpp:213-349]()

---

## Step 1: Memory Allocation

The very first call in any Jolt application must be `RegisterDefaultAllocator()`, declared in [Jolt/Core/Memory.h:35]().

```cpp
RegisterDefaultAllocator();
```

This sets the global function pointers `Allocate`, `Reallocate`, `Free`, `AlignedAllocate`, and `AlignedFree` to platform defaults (typically `malloc`/`free`) [Jolt/Core/Memory.h:28-32](). All subsequent Jolt allocations go through these pointers. For example, `Array` [Jolt/Core/Array.h:18]() and `HashTable` [Jolt/Core/HashTable.h:155-161]() use these pointers via the `STLAllocator` [Jolt/Core/STLAllocator.h:49-56]().

> **Important:** This must be called before any other Jolt function. `RegisterTypes()` will assert that these pointers are non-null [Jolt/RegisterTypes.cpp:97-99]().

If you want to use a custom allocator, assign your own function pointers directly instead of calling `RegisterDefaultAllocator()`. The pointer types are defined in [Jolt/Core/Memory.h:13-25](). Classes can also override their own allocation behavior using the `JPH_OVERRIDE_NEW_DELETE` macro [Jolt/Core/Memory.h:50-66]().

| Function Pointer | Signature | Purpose |
|---|---|---|
| `Allocate` | `void*(size_t)` | General allocation (≥8 or 16 byte aligned) |
| `Reallocate` | `void*(void*, size_t, size_t)` | Resize existing block |
| `Free` | `void(void*)` | Free general allocation |
| `AlignedAllocate` | `void*(size_t, size_t)` | Over-aligned allocation |
| `AlignedFree` | `void(void*)` | Free over-aligned allocation |

Sources: [Jolt/Core/Memory.h:1-85](), [HelloWorld/HelloWorld.cpp:216](), [Jolt/RegisterTypes.cpp:97-99](), [Jolt/Core/STLAllocator.h:49-76]()

---

## Step 2: Trace and Assert Callbacks

Two global function pointers control diagnostic output. Both should be connected to your application's logging and assertion systems before any Jolt code runs.

```cpp
// Declared in Jolt/Jolt.h
Trace = TraceImpl;                        // TraceFunction: void(const char *fmt, ...)
JPH_IF_ENABLE_ASSERTS(AssertFailed = AssertFailedImpl;)  // AssertFailedFunction: bool(...)
```

The `AssertFailed` callback returns `bool`. Returning `true` triggers a breakpoint (`JPH_BREAKPOINT`). Returning `false` continues execution. Both callbacks may be invoked from worker threads, so implementations must be thread-safe.

A minimal implementation from the reference example:

- `TraceImpl`: formats via `vsnprintf`, writes to stdout — [HelloWorld/HelloWorld.cpp:40-51]()
- `AssertFailedImpl`: prints file/line/expression, returns `true` to break — [HelloWorld/HelloWorld.cpp:56-63]()

Sources: [HelloWorld/HelloWorld.cpp:40-65](), [HelloWorld/HelloWorld.cpp:219-220]()

---

## Step 3: Factory

The `Factory` class ([Jolt/Core/Factory.h:13-54]()) is a singleton responsible for creating instances of serializable types by name or hash. It is required for deserialization and is used internally by `RegisterTypes()`.

```cpp
Factory::sInstance = new Factory();
```

`Factory::sInstance` is a raw pointer initialized to `nullptr` [Jolt/Core/Factory.cpp:11](). You own this object and must delete it during teardown.

Sources: [Jolt/Core/Factory.h:39-41](), [Jolt/Core/Factory.cpp:11](), [HelloWorld/HelloWorld.cpp:224]()

---

## Step 4: Type Registration

`RegisterTypes()` ([Jolt/RegisterTypes.cpp:70]()) performs three critical tasks:

1. **Version verification** — compares a compile-time version ID bitmask encoding `JPH_DOUBLE_PRECISION`, `JPH_CROSS_PLATFORM_DETERMINISTIC`, and other flags against what the library was built with [Jolt/RegisterTypes.cpp:73-94]().
2. **Collision dispatch initialization** — calls `CollisionDispatch::sInit()` to build the shape-pair dispatch table [Jolt/RegisterTypes.cpp:103]().
3. **Shape and constraint type registration** — registers all built-in `Shape`, `ConstraintSettings`, and related types with `Factory::sInstance` [Jolt/RegisterTypes.cpp:106-193]().

```cpp
RegisterTypes();
```

The registration order is significant, registering in reverse order of collision complexity for some categories [Jolt/RegisterTypes.cpp:109-131]().

Sources: [Jolt/RegisterTypes.h:1-30](), [Jolt/RegisterTypes.cpp:70-208]()

---

## Step 5: Temporary Allocator

`PhysicsSystem::Update()` requires a `TempAllocator*` for per-frame scratch memory. This allocator works as a stack where blocks must be freed in reverse order of allocation [Jolt/Core/TempAllocator.h:11-14]().

| Class | File | Behavior |
|---|---|---|
| `TempAllocatorImpl` | [Jolt/Core/TempAllocator.h:34-131]() | Pre-allocates a fixed block; stack-style alloc/free. Aborts on overflow [Jolt/Core/TempAllocator.h:70-71](). |
| `TempAllocatorMalloc` | [Jolt/Core/TempAllocator.h:135-165]() | Falls back to `malloc`/`free` for every allocation. |
| `TempAllocatorImplWithMallocFallback` | [Jolt/Core/TempAllocator.h:168-207]() | Uses fixed block first; falls back to `malloc` when full [Jolt/Core/TempAllocator.h:182-185](). |

`TempAllocatorImpl` is the recommended choice. Pre-allocating 10 MB is typical for scenes with hundreds of bodies:

```cpp
TempAllocatorImpl temp_allocator(10 * 1024 * 1024);
```

Sources: [Jolt/Core/TempAllocator.h:1-209](), [HelloWorld/HelloWorld.cpp:236]()

---

## Step 6: Job System

JoltPhysics parallelizes simulation work via the `JobSystem` interface. The provided implementation is `JobSystemThreadPool` ([Jolt/Core/JobSystemThreadPool.h:25-101]()).

```cpp
JobSystemThreadPool job_system(cMaxJobs, cMaxBarriers, thread::hardware_concurrency() - 1);
```

The `JobSystemThreadPool` manages a fixed-size pool of `Job` objects using a freelist [Jolt/Core/JobSystemThreadPool.cpp:23](). Worker threads are started during `Init` [Jolt/Core/JobSystemThreadPool.cpp:30]().

| Parameter | Meaning |
|---|---|
| `inMaxJobs` | Fixed-size pool of job objects [Jolt/Core/JobSystemThreadPool.cpp:23]() |
| `inMaxBarriers` | Number of pre-allocated barrier objects [Jolt/Core/JobSystemThreadPool.cpp:20]() |
| `inNumThreads` | Worker thread count; -1 for auto-detect [Jolt/Core/JobSystemThreadPool.cpp:42-43]() |

**JobSystem Component Map**

```mermaid
classDiagram
    class JobSystem {
        +GetMaxConcurrency() int
        +CreateJob(name, color, fn, deps) JobHandle
        +CreateBarrier() Barrier
        +DestroyBarrier(Barrier)
        +WaitForJobs(Barrier)
        #QueueJob(Job)
        #QueueJobs(Job**, count)
        #FreeJob(Job)
    }
    class JobSystemWithBarrier {
        +Init(maxBarriers)
        -BarrierImpl mBarriers[]
    }
    class JobSystemThreadPool {
        +Init(maxJobs, maxBarriers, numThreads)
        +SetNumThreads(n)
        -AvailableJobs mJobs
        -thread mThreads[]
        -Semaphore mSemaphore
        -atomic mQueue[1024]
    }
    JobSystem <|-- JobSystemWithBarrier
    JobSystemWithBarrier <|-- JobSystemThreadPool
```

Sources: [Jolt/Core/JobSystemThreadPool.h:1-101](), [Jolt/Core/JobSystemThreadPool.cpp:18-63](), [Jolt/Core/JobSystemWithBarrier.h:1-86](), [HelloWorld/HelloWorld.cpp:241]()

---

## Step 7: Collision Layer Interfaces

Three interfaces define how object layers and broad-phase layers interact. All three must be implemented and their lifetime must exceed that of the `PhysicsSystem`.

**Collision Layer Interface Map**

```mermaid
classDiagram
    class BroadPhaseLayerInterface {
        +GetNumBroadPhaseLayers() uint
        +GetBroadPhaseLayer(ObjectLayer) BroadPhaseLayer
    }
    class ObjectVsBroadPhaseLayerFilter {
        +ShouldCollide(ObjectLayer, BroadPhaseLayer) bool
    }
    class ObjectLayerPairFilter {
        +ShouldCollide(ObjectLayer, ObjectLayer) bool
    }
    class BPLayerInterfaceImpl {
        -mObjectToBroadPhase BroadPhaseLayer[]
    }
    class ObjectVsBroadPhaseLayerFilterImpl
    class ObjectLayerPairFilterImpl
    BroadPhaseLayerInterface <|-- BPLayerInterfaceImpl
    ObjectVsBroadPhaseLayerFilter <|-- ObjectVsBroadPhaseLayerFilterImpl
    ObjectLayerPairFilter <|-- ObjectLayerPairFilterImpl
```

### Minimal Two-Layer Setup

The `HelloWorld` example uses two object layers mapped to two broad-phase layers:

| Object Layer | Broad-Phase Layer | Collides With |
|---|---|---|
| `NON_MOVING` | `BroadPhaseLayers::NON_MOVING` | `MOVING` only [HelloWorld/HelloWorld.cpp:87]() |
| `MOVING` | `BroadPhaseLayers::MOVING` | Everything [HelloWorld/HelloWorld.cpp:89]() |

This ensures static geometry is never tested against static geometry.

Sources: [HelloWorld/HelloWorld.cpp:71-165](), [HelloWorld/HelloWorld.cpp:261-274]()

---

## Step 8: PhysicsSystem::Init

`PhysicsSystem` is the central coordinator for all simulation. After the layer interfaces are constructed, call `Init()`:

```cpp
PhysicsSystem physics_system;
physics_system.Init(
    cMaxBodies,             // Max number of bodies
    cNumBodyMutexes,        // Mutex count, 0 = default
    cMaxBodyPairs,          // Broad-phase pair queue size
    cMaxContactConstraints, // Contact constraint buffer size
    broad_phase_layer_interface,
    object_vs_broadphase_layer_filter,
    object_vs_object_layer_filter
);
```

The three interface references are stored by pointer — the interfaces **must remain alive** for the lifetime of the `PhysicsSystem`.

Sources: [HelloWorld/HelloWorld.cpp:244-278]()

---

## Step 9: Optional Listeners

After `Init()`, two optional listeners can be registered on the `PhysicsSystem`:

```cpp
physics_system.SetBodyActivationListener(&body_activation_listener);
physics_system.SetContactListener(&contact_listener);
```

### BodyActivationListener

Declared in `Jolt/Physics/Body/BodyActivationListener.h`. It tracks when bodies wake up or go to sleep [HelloWorld/HelloWorld.cpp:197-209]().

### ContactListener

Declared in `Jolt/Physics/Collision/ContactListener.h`. Four callbacks fired during the narrow phase and contact cache update [HelloWorld/HelloWorld.cpp:168-194]().

Sources: [HelloWorld/HelloWorld.cpp:167-209](), [HelloWorld/HelloWorld.cpp:280-290]()

---

## Step 10: Accessing the Body Interface

```cpp
BodyInterface &body_interface = physics_system.GetBodyInterface();
```

`GetBodyInterface()` returns the locking variant of `BodyInterface`, which uses per-body mutexes to allow safe concurrent access [HelloWorld/HelloWorld.cpp:294]().

Sources: [HelloWorld/HelloWorld.cpp:294]()

---

## Running the Simulation Loop

```cpp
physics_system.Update(cDeltaTime, cCollisionSteps, &temp_allocator, &job_system);
```

The `Update` function requires the `TempAllocator` for per-step scratch memory and the `JobSystem` for parallel execution [HelloWorld/HelloWorld.cpp:348]().

Sources: [HelloWorld/HelloWorld.cpp:325-348]()

---

## Teardown

Teardown must happen in the correct order:

```mermaid
flowchart TD
    A["Remove and destroy all bodies via BodyInterface"] --> B
    B["Let PhysicsSystem destructor run"] --> C
    C["UnregisterTypes()"] --> D
    D["delete Factory::sInstance;\nFactory::sInstance = nullptr"]
```

`JobSystemThreadPool` stops its threads in its destructor [Jolt/Core/JobSystemThreadPool.cpp:65-69](). `TempAllocatorImpl` asserts that all allocations are freed in its destructor [Jolt/Core/TempAllocator.h:51]().

Sources: [HelloWorld/HelloWorld.cpp:351-367](), [Jolt/RegisterTypes.cpp:200-208](), [Jolt/Core/TempAllocator.h:49-56](), [Jolt/Core/JobSystemThreadPool.cpp:65-69]()

---

## Full Dependency Graph

**Initialization Code Entity Map**

```mermaid
graph TD
    subgraph "Memory [Jolt/Core/Memory.h]"
        RA["RegisterDefaultAllocator()"]
        AF["Allocate / Free\nAlignedAllocate / AlignedFree"]
        RA --> AF
    end

    subgraph "Type System [Jolt/Core/Factory.h]"
        FI["Factory::sInstance"]
        RT["RegisterTypes()\n[Jolt/RegisterTypes.cpp]"]
        FI --> RT
    end

    subgraph "Per-Frame Scratch [Jolt/Core/TempAllocator.h]"
        TAI["TempAllocatorImpl(size)"]
    end

    subgraph "Job System [Jolt/Core/JobSystemThreadPool.h]"
        JSTP["JobSystemThreadPool"]
    end

    subgraph "Physics System [Jolt/Physics/PhysicsSystem.h]"
        PSI["PhysicsSystem::Init(...)"]
        UPD["PhysicsSystem::Update(...)"]
    end

    AF --> RT
    FI --> PSI
    RT --> PSI
    TAI --> UPD
    JSTP --> UPD
    PSI --> UPD
```

Sources: [HelloWorld/HelloWorld.cpp:213-370](), [Jolt/Core/Memory.h:1-85](), [Jolt/Core/Factory.h:1-54](), [Jolt/RegisterTypes.cpp:70-193](), [Jolt/Core/TempAllocator.h:1-209](), [Jolt/Core/JobSystemThreadPool.h:1-101]()

---

# Page: Working with Bodies

# Working with Bodies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Body/AllowedDOFs.h
- Jolt/Physics/Body/Body.cpp
- Jolt/Physics/Body/Body.h
- Jolt/Physics/Body/BodyCreationSettings.cpp
- Jolt/Physics/Body/BodyCreationSettings.h
- Jolt/Physics/Body/BodyFilter.h
- Jolt/Physics/Body/BodyInterface.cpp
- Jolt/Physics/Body/BodyInterface.h
- Jolt/Physics/Body/BodyLockInterface.h
- Jolt/Physics/Body/BodyManager.cpp
- Jolt/Physics/Body/BodyManager.h
- Jolt/Physics/Body/MassProperties.h
- Jolt/Physics/Body/MotionProperties.cpp
- Jolt/Physics/Body/MotionProperties.h
- Jolt/Physics/Body/MotionProperties.inl
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceTable.h
- Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterTable.h
- Jolt/Physics/Collision/CollisionGroup.h
- Jolt/Physics/Collision/ObjectLayer.h
- Jolt/Physics/Collision/ObjectLayerPairFilterTable.h
- UnitTests/Physics/ObjectLayerPairFilterTableTests.cpp

</details>



This page provides a practical guide to creating, configuring, and manipulating physics bodies through the `BodyInterface` API. Bodies are the fundamental simulation objects in Jolt Physics—they represent physical objects with shape, mass, and motion properties.

**Scope**: This page covers practical usage of `BodyInterface`: building `BodyCreationSettings`, creating and adding bodies (single and batch), reading and writing position/rotation/velocity, activating bodies, applying forces and impulses, and using `BodyLockRead`/`BodyLockWrite` for direct multithreaded body access. For `Body` and `MotionProperties` internals, see page 2.2. For `BodyManager` internals and `PhysicsScene` serialization, see page 2.3. For collision filtering, see page 4.3. For the full threading model, see page 7.1.

## Creating Bodies

### Body Creation Workflow

The standard workflow for creating a body involves three steps:

1.  **Configure** a `BodyCreationSettings` object with the desired properties.
2.  **Create** the body using `BodyInterface::CreateBody`.
3.  **Add** the body to the simulation using `BodyInterface::AddBody`.

Alternatively, use `BodyInterface::CreateAndAddBody` to combine steps 2 and 3.

```mermaid
graph LR
    BCS["BodyCreationSettings<br/>(Configuration)"]
    Create["BodyInterface::CreateBody<br/>(Allocate Body)"]
    Add["BodyInterface::AddBody<br/>(Add to BroadPhase)"]
    Simulate["Body Active<br/>in Simulation"]
    
    BCS --> Create
    Create --> Add
    Add --> Simulate
    
    CreateAndAdd["BodyInterface::CreateAndAddBody<br/>(Combined Operation)"]
    BCS -.Alternative.-> CreateAndAdd
    CreateAndAdd -.-> Simulate
```

**Sources**: [Jolt/Physics/Body/BodyInterface.h:41-109](), [Jolt/Physics/Body/BodyInterface.cpp:30-178]()

### BodyCreationSettings Structure

`BodyCreationSettings` encapsulates all configuration needed to create a body. Key properties include:

| Property | Type | Description |
| :--- | :--- | :--- |
| `mPosition` | `RVec3` | Initial position (not center of mass) [Jolt/Physics/Body/BodyCreationSettings.h:84]() |
| `mRotation` | `Quat` | Initial rotation [Jolt/Physics/Body/BodyCreationSettings.h:85]() |
| `mLinearVelocity` | `Vec3` | Initial linear velocity (m/s) [Jolt/Physics/Body/BodyCreationSettings.h:86]() |
| `mAngularVelocity` | `Vec3` | Initial angular velocity (rad/s) [Jolt/Physics/Body/BodyCreationSettings.h:87]() |
| `mMotionType` | `EMotionType` | Static, Kinematic, or Dynamic [Jolt/Physics/Body/BodyCreationSettings.h:97]() |
| `mObjectLayer` | `ObjectLayer` | Collision layer for filtering [Jolt/Physics/Body/BodyCreationSettings.h:93]() |
| `mShape` / `mShapePtr` | `Shape*` | Collision shape [Jolt/Physics/Body/BodyCreationSettings.h:45-53]() |
| `mFriction` | `float` | Surface friction (typically 0-1) [Jolt/Physics/Body/BodyCreationSettings.h:107]() |
| `mRestitution` | `float` | Bounciness (typically 0-1) [Jolt/Physics/Body/BodyCreationSettings.h:108]() |
| `mUserData` | `uint64` | Application-specific data [Jolt/Physics/Body/BodyCreationSettings.h:90]() |

**Sources**: [Jolt/Physics/Body/BodyCreationSettings.h:30-122](), [Jolt/Physics/Body/BodyCreationSettings.cpp:15-47]()

### Creating and Adding Bodies

```mermaid
graph TB
    subgraph "Two-Step Process"
        S1["BodyCreationSettings settings = ..."]
        S2["Body* body = bodyInterface.CreateBody(settings)"]
        S3["bodyInterface.AddBody(body->GetID(), EActivation::Activate)"]
        S1 --> S2 --> S3
    end
    
    subgraph "One-Step Process"
        O1["BodyCreationSettings settings = ..."]
        O2["BodyID id = bodyInterface.CreateAndAddBody(settings, EActivation::Activate)"]
        O1 --> O2
    end
    
    subgraph "Batch Process"
        B1["Create multiple Body* objects"]
        B2["Collect BodyIDs in array"]
        B3["AddState state = AddBodiesPrepare(ids, count)"]
        B4["AddBodiesFinalize(ids, count, state, activation)"]
        B1 --> B2 --> B3 --> B4
    end
```

**Key Functions**:

*   `CreateBody(settings)` - Allocates via `BodyManager` and adds to internal structures [Jolt/Physics/Body/BodyInterface.cpp:30-39]()
*   `AddBody(bodyID, activationMode)` - Adds body to broadphase and optionally activates [Jolt/Physics/Body/BodyInterface.cpp:121-137]()
*   `CreateAndAddBody(settings, activationMode)` - Combined operation [Jolt/Physics/Body/BodyInterface.cpp:162-169]()
*   `AddBodiesPrepare` / `AddBodiesFinalize` - Batch operations for broadphase efficiency [Jolt/Physics/Body/BodyInterface.cpp:180-195]()

**Sources**: [Jolt/Physics/Body/BodyInterface.h:41-138](), [Jolt/Physics/Body/BodyInterface.cpp:30-211]()

### Rigid vs Soft Bodies

Jolt supports two body types:

| Body Type | Creation Function | Use Case |
| :--- | :--- | :--- |
| **Rigid Body** | `CreateBody(BodyCreationSettings)` | Standard physics objects [Jolt/Physics/Body/BodyInterface.h:41]() |
| **Soft Body** | `CreateSoftBody(SoftBodyCreationSettings)` | Deformable objects (cloth, soft materials) [Jolt/Physics/Body/BodyInterface.h:45]() |

**Sources**: [Jolt/Physics/Body/BodyInterface.h:41-56](), [Jolt/Physics/Body/Body.h:46-53]()

## Motion Types

Every body has one of three motion types that determines how it interacts with the physics simulation:

```mermaid
graph TB
    MotionType["EMotionType"]
    
    Static["Static<br/>✓ Fixed position<br/>✓ Infinite mass<br/>✓ Never moves<br/>✗ No MotionProperties"]
    Kinematic["Kinematic<br/>✓ Application-controlled<br/>✓ Has velocity<br/>✓ Affects dynamic bodies<br/>✗ Unaffected by forces"]
    Dynamic["Dynamic<br/>✓ Force-driven<br/>✓ Has velocity<br/>✓ Affected by gravity/forces<br/>✓ Full simulation"]
    
    MotionType --> Static
    MotionType --> Kinematic
    MotionType --> Dynamic
```

### Motion Type Properties

| Motion Type | Has MotionProperties | Affected by Forces | Can Have Velocity | Typical Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Static** | No | No | No | Terrain, buildings, walls |
| **Kinematic** | Yes | No | Yes | Moving platforms, animated objects |
| **Dynamic** | Yes | Yes | Yes | Player objects, debris, projectiles |

**Sources**: [Jolt/Physics/Body/MotionType.h:10-24](), [Jolt/Physics/Body/Body.h:60-71](), [Jolt/Physics/Body/Body.cpp:37-72]()

## Configuring Body Properties

### Position and Rotation

Bodies track position relative to their center of mass. The shape's center of mass offset is automatically handled.

```mermaid
graph LR
    subgraph "Position Functions"
        SP["SetPosition(bodyID, position, activation)"]
        GP["GetPosition(bodyID)"]
    end
    
    subgraph "Rotation Functions"
        SR["SetRotation(bodyID, rotation, activation)"]
        GR["GetRotation(bodyID)"]
        SPR["SetPositionAndRotation(bodyID, pos, rot, activation)"]
    end
    
    subgraph "Center of Mass"
        GCOM["GetCenterOfMassPosition(bodyID)"]
        GWT["GetWorldTransform(bodyID)<br/>(4x4 matrix)"]
        GCMT["GetCenterOfMassTransform(bodyID)<br/>(COM-based matrix)"]
    end
```

**Key Distinction**:

*   `GetPosition()` returns the body position (where the shape was created) [Jolt/Physics/Body/Body.h:267]()
*   `GetCenterOfMassPosition()` returns the center of mass position [Jolt/Physics/Body/Body.h:272]()
*   Offset: `CenterOfMass = Position + Rotation * Shape->GetCenterOfMass()` [Jolt/Physics/Body/Body.cpp:106]()

**Sources**: [Jolt/Physics/Body/BodyInterface.h:185-197](), [Jolt/Physics/Body/Body.h:267-283](), [Jolt/Physics/Body/BodyInterface.cpp:389-545]()

### Velocity

Linear and angular velocities can be set directly or modified incrementally:

| Function | Description | Wakes Body |
| :--- | :--- | :--- |
| `SetLinearVelocity(bodyID, velocity)` | Set linear velocity [Jolt/Physics/Body/MotionProperties.h:46]() | Yes (if sleeping) |
| `SetAngularVelocity(bodyID, velocity)` | Set angular velocity [Jolt/Physics/Body/MotionProperties.h:55]() | Yes (if sleeping) |

**Note**: Velocities are clamped to `mMaxLinearVelocity` and `mMaxAngularVelocity` to prevent instability [Jolt/Physics/Body/MotionProperties.inl:23-41]().

**Sources**: [Jolt/Physics/Body/BodyInterface.h:202-212](), [Jolt/Physics/Body/Body.h:149-175](), [Jolt/Physics/Body/MotionProperties.h:42-78]()

### Forces and Impulses

Forces accumulate over the time step and are automatically cleared after `PhysicsSystem::Update`. Impulses apply immediate velocity changes.

```mermaid
graph TB
    subgraph "Forces - Accumulate Until Update"
        AF["AddForce(bodyID, force, [activation])"]
        AFP["AddForce(bodyID, force, worldPoint, [activation])"]
        AT["AddTorque(bodyID, torque, [activation])"]
    end
    
    subgraph "Impulses - Immediate Velocity Change"
        AI["AddImpulse(bodyID, impulse)"]
        AIP["AddImpulse(bodyID, impulse, worldPoint)"]
        AAI["AddAngularImpulse(bodyID, angularImpulse)"]
    end
```

**Sources**: [Jolt/Physics/Body/BodyInterface.h:218-232](), [Jolt/Physics/Body/Body.h:177-217](), [Jolt/Physics/Body/BodyInterface.cpp:699-827]()

## Advanced Body Configuration

### Sensors

Sensors are bodies that detect collisions but don't generate collision responses [Jolt/Physics/Body/Body.h:72-81]().

| Sensor Type | Behavior |
| :--- | :--- |
| **Static Sensor** | Cheapest. Detects active Dynamic/Kinematic bodies [Jolt/Physics/Body/Body.h:73-74](). |
| **Active Sensor** | If Dynamic/Kinematic and active, can detect sleeping bodies [Jolt/Physics/Body/Body.h:75](). |

**Sources**: [Jolt/Physics/Body/Body.h:72-88](), [Jolt/Physics/Body/BodyCreationSettings.h:100]()

### Degrees of Freedom (DOFs)

`EAllowedDOFs` restricts which axes a body can move or rotate along [Jolt/Physics/Body/AllowedDOFs.h:9-68]().

| DOF Flag | Description |
| :--- | :--- |
| `EAllowedDOFs::All` | Full 3D motion (default) [Jolt/Physics/Body/AllowedDOFs.h:55]() |
| `EAllowedDOFs::Plane2D` | TranslationX \| TranslationY \| RotationZ [Jolt/Physics/Body/AllowedDOFs.h:58]() |

**Sources**: [Jolt/Physics/Body/AllowedDOFs.h:9-68](), [Jolt/Physics/Body/BodyCreationSettings.h:98](), [Jolt/Physics/Body/MotionProperties.h:37]()

## Direct Body Access with Locks

`BodyInterface` acquires and releases a body lock on every call. When multiple operations on a single body must share one lock, use `BodyLockRead` or `BodyLockWrite`.

```mermaid
flowchart LR
    subgraph "Read-only Access"
        LR["BodyLockRead(interface, bodyID)"]
        LR_S["lock.Succeeded()"]
        LR_G["lock.GetBody() -> const Body&"]
    end

    subgraph "Read-Write Access"
        LW["BodyLockWrite(interface, bodyID)"]
        LW_S["lock.Succeeded()"]
        LW_G["lock.GetBody() -> Body&"]
    end

    LR --> LR_S --> LR_G
    LW --> LW_S --> LW_G
```

**Sources**: [Jolt/Physics/Body/BodyInterface.cpp:121-160](), [Jolt/Physics/Body/BodyLock.h:12-56]()

## Removing and Destroying Bodies

Bodies must be removed from the simulation before destruction:

```mermaid
graph LR
    Active["Body Active<br/>in Simulation"]
    Remove["bodyInterface.RemoveBody(bodyID)"]
    Destroy["bodyInterface.DestroyBody(bodyID)"]
    
    Active --> Remove --> Destroy
```

**Sources**: [Jolt/Physics/Body/BodyInterface.h:87-103](), [Jolt/Physics/Body/BodyInterface.cpp:111-211]()

## Best Practices

### Performance Tips

1.  **Use batch operations** when adding/removing many bodies to avoid broadphase rebuild overhead [Jolt/Physics/Body/BodyInterface.h:96-97]().
2.  **Optimize sensor layers**: Put sensors in an `ObjectLayer` that does not collide with static bodies to avoid extra broadphase overhead [Jolt/Physics/Body/Body.h:76-77]().
3.  **Manifold Reduction**: Use `mUseManifoldReduction = true` (default) to combine similar contacts, improving solver performance [Jolt/Physics/Body/Body.h:90-97]().

**Sources**: [Jolt/Physics/Body/BodyInterface.h:118-138](), [Jolt/Physics/Body/Body.h:72-97](), [Jolt/Physics/Body/BodyCreationSettings.h:102]()

---

# Page: Collision Filtering and Layers

# Collision Filtering and Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Physics/Body/BodyFilter.h
- Jolt/Physics/Body/BodyLockInterface.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceMask.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceTable.h
- Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterMask.h
- Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterTable.h
- Jolt/Physics/Collision/GroupFilterTable.h
- Jolt/Physics/Collision/ObjectLayer.h
- Jolt/Physics/Collision/ObjectLayerPairFilterMask.h
- Jolt/Physics/Collision/ObjectLayerPairFilterTable.h
- PerformanceTest/Layers.h
- Samples/Layers.h
- Samples/Tests/Rig/CreateRigTest.cpp
- Samples/Tests/Rig/CreateRigTest.h
- UnitTests/Layers.h
- UnitTests/Physics/ObjectLayerPairFilterMaskTests.cpp
- UnitTests/Physics/ObjectLayerPairFilterTableTests.cpp

</details>



This page explains Jolt's multi-level collision filtering system, which controls which bodies can collide with each other. The system provides filtering at different stages of collision detection to optimize performance while giving precise control over collision behavior.

For information about contact callbacks and modifying contact properties, see page 4.4. For details on how collision detection works internally, see page 2.5.

## Overview

Jolt Physics provides three levels of collision filtering, each serving a different purpose and operating at different stages of the collision detection pipeline:

1.  **BroadPhaseLayer** - Coarse categorization for spatial partitioning optimization.
2.  **ObjectLayer** - Medium-grained filtering based on game logic categories.
3.  **CollisionGroup** - Fine-grained filtering for specific body-to-body exclusions (e.g., ragdoll limbs).

The filtering system is designed to reject collision pairs as early as possible. Broader filters are checked first, and more specific filters are checked later, minimizing computational overhead.

Sources: [Jolt/Physics/Collision/ObjectLayer.h:11-21](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:12-15]()

## Three-Level Filtering Architecture

**Figure 1: Collision Filtering System Architecture**

```mermaid
graph TB
    BCS["BodyCreationSettings\n(mObjectLayer, mCollisionGroup)"]

    BCS --> OL["ObjectLayer\n(uint16 or uint32 per JPH_OBJECT_LAYER_BITS)\nUser-defined game category"]
    BCS --> CG["CollisionGroup\n(mGroupID, mSubGroupID, mGroupFilter)"]

    OL --> BPLI["BroadPhaseLayerInterface::GetBroadPhaseLayer()\nMaps ObjectLayer to BroadPhaseLayer"]
    BPLI --> BPL["BroadPhaseLayer\nSpatial partition bucket"]

    subgraph "Filter Interfaces passed to PhysicsSystem::Init()"
        BPLI2["BroadPhaseLayerInterface"]
        OvBPLF["ObjectVsBroadPhaseLayerFilter::ShouldCollide(ObjectLayer, BroadPhaseLayer)"]
        OLPF["ObjectLayerPairFilter::ShouldCollide(ObjectLayer, ObjectLayer)"]
    end

    CG --> GF["GroupFilter::CanCollide(CollisionGroup, CollisionGroup)"]
```

The three layers work together to efficiently reject collision pairs at different stages:

*   **`BroadPhaseLayer`** is checked first during broad-phase spatial queries. The broad phase maintains one sub-structure (usually a tree) per layer. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:12-15]()
*   **`ObjectLayer`** filtering happens during broad-phase to narrow-phase transition via `ObjectVsBroadPhaseLayerFilter` and `ObjectLayerPairFilter`. [Jolt/Physics/Collision/ObjectLayer.h:49-60]()
*   **`CollisionGroup`** is checked last, only for pairs that passed the earlier filters, via `GroupFilter`. [Jolt/Physics/Collision/CollisionGroup.h:19-24]()

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:12-15](), [Jolt/Physics/Collision/ObjectLayer.h:49-60](), [Jolt/Physics/Collision/CollisionGroup.h:19-24]()

## Collision Detection Filter Pipeline

**Figure 2: Collision Filtering Pipeline**

```mermaid
flowchart TD
    Start["Broad Phase Detects<br/>Potential Collision<br/>(AABB Overlap)"]
    
    Start --> BPCheck{"ObjectVsBroadPhaseLayerFilter<br/>Check ObjectLayer Pair<br/>vs BroadPhaseLayer"}
    BPCheck -->|Rejected| Reject1["No Collision"]
    BPCheck -->|Passed| OLCheck{"ObjectLayerPairFilter<br/>Check ObjectLayer Pair"}
    
    OLCheck -->|Rejected| Reject2["No Collision"]
    OLCheck -->|Passed| CGCheck{"CollisionGroup::CanCollide<br/>Check GroupID/SubGroupID/Filter"}
    
    CGCheck -->|Rejected| Reject3["No Collision"]
    CGCheck -->|Passed| Narrow["Narrow Phase<br/>Shape-Specific Collision<br/>Detection"]
    
    Narrow --> ShapeCheck{"ShapeFilter::ShouldCollide<br/>(Optional sub-shape filter)"}
    ShapeCheck -->|Rejected| Reject4["No Collision"]
    ShapeCheck -->|Passed| Contact["ContactListener::OnContactValidate<br/>(Optional final rejection)"]
    
    Contact -->|Rejected| Reject5["No Collision"]
    Contact -->|Passed| Response["Generate Contact<br/>Constraint"]
```

Each filtering stage operates at a different point in the collision detection pipeline. Earlier stages reject more pairs to reduce computational cost.

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:79-90](), [Jolt/Physics/Collision/ObjectLayer.h:49-60](), [Jolt/Physics/Collision/CollisionGroup.h:71-80](), [Jolt/Physics/Collision/ShapeFilter.h:16-47]()

## BroadPhaseLayer

`BroadPhaseLayer` is a coarse categorization used for spatial partitioning. Objects with the same broad-phase layer end up in the same sub-structure (usually a tree) of the broad phase. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:12-15]()

### Purpose

By categorizing bodies into broad-phase layers, the system can reduce the total amount of sub-structures the broad phase needs to manage and skip entire trees during queries if they don't collide with the query's layer. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:12-15]()

### Implementation

The mapping from `ObjectLayer` to `BroadPhaseLayer` is defined by implementing `BroadPhaseLayerInterface`. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:60-76]()

*   `GetNumBroadPhaseLayers()`: Returns the number of broad-phase layers. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:67-67]()
*   `GetBroadPhaseLayer(ObjectLayer)`: Converts an object layer to the corresponding broad-phase layer. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:70-70]()

A common implementation uses a table or array for this mapping. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceTable.h:14-16]()

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:12-76](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceTable.h:14-16]()

## ObjectLayer

`ObjectLayer` is a user-defined integer that determines which other objects it can collide with. [Jolt/Physics/Collision/ObjectLayer.h:11-11]()

### Purpose

Object layers represent game-specific categories like "Moving", "Non-Moving", "Debris", or "Sensor". [Samples/Layers.h:11-22]()

### Configuration

The bit-width of `ObjectLayer` is configurable via `JPH_OBJECT_LAYER_BITS` (16 or 32 bits). [Jolt/Physics/Collision/ObjectLayer.h:12-21]()

### Filtering

Object layer filtering uses two filter interfaces:

1.  **`ObjectLayerPairFilter`**: Returns true if two `ObjectLayer`s can collide. [Jolt/Physics/Collision/ObjectLayer.h:49-60]()
2.  **`ObjectVsBroadPhaseLayerFilter`**: Returns true if an `ObjectLayer` should collide with a `BroadPhaseLayer`. [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:79-90]()

Jolt provides table-based implementations for these: `ObjectLayerPairFilterTable` [Jolt/Physics/Collision/ObjectLayerPairFilterTable.h:13-14]() and `ObjectVsBroadPhaseLayerFilterTable`. [Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterTable.h:13-14]()

Sources: [Jolt/Physics/Collision/ObjectLayer.h:11-60](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:79-90](), [Jolt/Physics/Collision/ObjectLayerPairFilterTable.h:13-14](), [Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterTable.h:13-14]()

## CollisionGroup

`CollisionGroup` provides fine-grained filtering independent of layers. It is primarily used for objects that are part of a larger structure, like ragdolls. [Jolt/Physics/Collision/CollisionGroup.h:19-24]()

### Structure

A `CollisionGroup` contains:
*   `GroupFilter`: A reference to a filter that decides if two groups can collide. [Jolt/Physics/Collision/CollisionGroup.h:89-89]()
*   `mGroupID`: A unique ID for the group (e.g., a specific ragdoll instance). [Jolt/Physics/Collision/CollisionGroup.h:91-91]()
*   `mSubGroupID`: A sub-ID (e.g., a specific bone in the ragdoll). [Jolt/Physics/Collision/CollisionGroup.h:93-93]()

### Filtering Logic

The `CanCollide` function logic is as follows:
1.  If both bodies have the same non-invalid `mGroupID` and a shared `GroupFilter`, the `GroupFilter::CanCollide` method is called. [Jolt/Physics/Collision/CollisionGroup.h:74-77]()
2.  If they have different group IDs or no filter, they are allowed to collide by default. [Jolt/Physics/Collision/CollisionGroup.h:79-79]()

The `GroupFilterTable` implementation allows defining a bit-table of which `mSubGroupID` pairs within the same `mGroupID` are allowed to collide. [Jolt/Physics/Collision/GroupFilterTable.h:35-36]()

Sources: [Jolt/Physics/Collision/CollisionGroup.h:19-95](), [Jolt/Physics/Collision/GroupFilterTable.h:35-128]()

## Key Code Entities

**Figure 3: Mapping Code Entities to Filtering Concepts**

```mermaid
graph TB
    subgraph "Interfaces to Implement"
        BPLI["BroadPhaseLayerInterface\n(BPLayerInterfaceImpl)"]
        OLPF["ObjectLayerPairFilter\n(ObjectLayerPairFilterImpl)"]
        OVBP["ObjectVsBroadPhaseLayerFilter\n(ObjectVsBroadPhaseLayerFilterImpl)"]
    end

    subgraph "Data Entities"
        Body["Body\n- mObjectLayer\n- mCollisionGroup"]
        BCS["BodyCreationSettings\n- mObjectLayer\n- mCollisionGroup"]
        CG["CollisionGroup\n- mGroupID\n- mSubGroupID\n- mGroupFilter"]
    end

    subgraph "Runtime Filtering"
        SF["ShapeFilter\nShouldCollide(Shape1, Shape2)"]
        BF["BodyFilter\nShouldCollide(BodyID)"]
    end

    BCS --> Body
    Body --> CG
    PS["PhysicsSystem::Init(...)"] -.-> BPLI
    PS -.-> OLPF
    PS -.-> OVBP
```

Sources: [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h:60-76](), [Jolt/Physics/Collision/ObjectLayer.h:49-60](), [Jolt/Physics/Collision/CollisionGroup.h:19-95](), [Jolt/Physics/Body/BodyFilter.h:15-32](), [Jolt/Physics/Collision/ShapeFilter.h:16-47]()

## Practical Implementation Example

The following logic is typical for setting up a `PhysicsSystem`:

1.  **Define Layers**: Define constants for your game's object and broad-phase layers. [Samples/Layers.h:11-22](), [Samples/Layers.h:53-61]()
2.  **Implement `BroadPhaseLayerInterface`**: Map every `ObjectLayer` to a `BroadPhaseLayer`. [Samples/Layers.h:64-108]()
3.  **Implement `ObjectLayerPairFilter`**: Define a 2D matrix of which `ObjectLayer` pairs collide. [Samples/Layers.h:25-50]()
4.  **Implement `ObjectVsBroadPhaseLayerFilter`**: Define which `ObjectLayer`s collide with which `BroadPhaseLayer` trees. [Samples/Layers.h:111-135]()

### Runtime Body Filtering

For queries like raycasts or volume checks, Jolt provides `BodyFilter` and `ShapeFilter`:

*   **`BodyFilter`**: Used to skip specific bodies by ID or locked state. [Jolt/Physics/Body/BodyFilter.h:15-32]()
    *   `IgnoreSingleBodyFilter`: Ignores one specific `BodyID`. [Jolt/Physics/Body/BodyFilter.h:35-52]()
    *   `IgnoreMultipleBodiesFilter`: Ignores a list of `BodyID`s. [Jolt/Physics/Body/BodyFilter.h:55-84]()
*   **`ShapeFilter`**: Used for fine-grained filtering of sub-shapes (e.g., compound shape children). [Jolt/Physics/Collision/ShapeFilter.h:16-47]()

Sources: [Samples/Layers.h:1-136](), [Jolt/Physics/Body/BodyFilter.h:15-84](), [Jolt/Physics/Collision/ShapeFilter.h:16-47]()

---

# Page: Contact Callbacks and Listeners

# Contact Callbacks and Listeners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/LockFreeHashMap.h
- Jolt/Core/LockFreeHashMap.inl
- Jolt/Physics/Body/Body.inl
- Jolt/Physics/Collision/ContactListener.h
- Jolt/Physics/Collision/EstimateCollisionResponse.cpp
- Jolt/Physics/Collision/EstimateCollisionResponse.h
- Jolt/Physics/Constraints/ConstraintPart/AngularFrictionConstraintPart.h
- Jolt/Physics/Constraints/ConstraintPart/ContactConstraintPart.h
- Samples/Tests/General/ContactListenerTest.cpp
- Samples/Tests/General/ContactListenerTest.h
- Samples/Tests/General/ConveyorBeltTest.cpp
- Samples/Tests/General/ConveyorBeltTest.h
- Samples/Tests/General/SensorTest.cpp
- Samples/Tests/General/SensorTest.h
- Samples/Utils/ContactListenerImpl.cpp
- UnitTests/LoggingContactListener.h
- UnitTests/Physics/ContactListenerTests.cpp
- UnitTests/Physics/EstimateCollisionResponseTest.cpp
- UnitTests/Physics/SensorTests.cpp

</details>



**Purpose**: This document describes the contact listener system in Jolt Physics, which allows applications to respond to collision events between physics bodies. Contact listeners receive callbacks when contacts are detected, maintained, or removed, and can modify contact properties or use contacts as trigger volumes.

**Scope**: This page covers the `ContactListener` interface, callback sequence, contact data structures, and filtering mechanisms. For information about the collision detection pipeline that generates these contacts, see [Collision Detection Pipeline](#2.5). For body configuration affecting collisions, see [Body System](#2.2) and [Collision Filtering and Layers](#4.3).

---

## Overview

The contact listener system provides callbacks at key points during collision processing:

| Callback | Purpose | Timing |
|----------|---------|--------|
| `OnContactValidate` | Filter contacts before processing | During collision detection, before constraint creation |
| `OnContactAdded` | Notification of new contact | During constraint setup, first frame of contact |
| `OnContactPersisted` | Notification of continuing contact | During constraint setup, subsequent frames |
| `OnContactRemoved` | Notification of contact ending | After physics update, when contact no longer detected |

A single `ContactListener` can be registered through `PhysicsSystem::SetContactListener`. The application typically implements this interface and dispatches to game-specific handlers based on `Body::GetUserData`.

**Sources**: [Jolt/Physics/Collision/ContactListener.h:64-141]()

---

## The ContactListener Interface

### Contact Listener System Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        AppListener["ContactListener Implementation"]
        GameObjects["Game Objects (via Body::GetUserData)"]
    end
    
    subgraph "Physics System Layer"
        PhysicsSystem["PhysicsSystem::SetContactListener()"]
        CCM["ContactConstraintManager"]
    end
    
    subgraph "Collision Detection Pipeline"
        BroadPhase["BroadPhase Management"]
        NarrowPhase["NarrowPhaseQuery"]
        ContactGen["Contact Generation (ContactManifold)"]
    end
    
    subgraph "Contact Processing Hooks"
        Validate["OnContactValidate"]
        AddConstraint["OnContactAdded"]
        Persist["OnContactPersisted"]
        Remove["OnContactRemoved"]
    end
    
    AppListener -->|implements| ContactListener["class ContactListener"]
    AppListener -.accesses.-> GameObjects
    PhysicsSystem -->|stores| CCM
    CCM -->|calls| AppListener
    
    BroadPhase --> NarrowPhase
    NarrowPhase --> ContactGen
    ContactGen --> Validate
    Validate --> AddConstraint
    AddConstraint --> Persist
    Persist --> Remove
```

**Diagram**: Contact listener system integration showing flow from collision detection to application callbacks.

**Sources**: [Jolt/Physics/Collision/ContactListener.h:64-141](), [Jolt/Physics/Collision/ContactListener.h:78-140]()

### Interface Methods

The `ContactListener` class defines four virtual methods:

**`OnContactValidate`**
```cpp
virtual ValidateResult OnContactValidate(
    const Body &inBody1, 
    const Body &inBody2, 
    RVec3Arg inBaseOffset, 
    const CollideShapeResult &inCollisionResult)
```

Called after detecting a collision but before adding a contact constraint. Allows rejection of contacts early in the pipeline. Body 1 has motion type ≥ body 2 (dynamic > kinematic > static), or equal motion types with body 1 ID < body 2 ID. [Jolt/Physics/Collision/ContactListener.h:84-114](), [Samples/Utils/ContactListenerImpl.cpp:13-33]()

**`OnContactAdded`**
```cpp
virtual void OnContactAdded(
    const Body &inBody1, 
    const Body &inBody2, 
    const ContactManifold &inManifold, 
    ContactSettings &ioSettings)
```

Called when a new contact point is detected. Bodies are sorted by ID (body 1 ID < body 2 ID). The constraint solver has not run yet, so velocities represent pre-collision state. Use `ioSettings` to modify contact properties. [Jolt/Physics/Collision/ContactListener.h:116-121](), [Samples/Utils/ContactListenerImpl.cpp:35-58]()

**`OnContactPersisted`**
```cpp
virtual void OnContactPersisted(
    const Body &inBody1, 
    const Body &inBody2, 
    const ContactManifold &inManifold, 
    ContactSettings &ioSettings)
```

Called when a contact detected last frame is still present. Same body ordering as `OnContactAdded`. If shape structure changes (e.g., compound shape modification), the same SubShapeID may refer to a different child shape. [Jolt/Physics/Collision/ContactListener.h:123-134](), [Samples/Utils/ContactListenerImpl.cpp:60-85]()

**`OnContactRemoved`**
```cpp
virtual void OnContactRemoved(
    const SubShapeIDPair &inSubShapePair)
```

Called when a previously detected contact is no longer present. **Critical**: Bodies are locked and potentially being modified by other threads—do not access `Body` objects. Only the `SubShapeIDPair` is provided. [Jolt/Physics/Collision/ContactListener.h:136-140](), [Samples/Utils/ContactListenerImpl.cpp:87-107]()

**Sources**: [Jolt/Physics/Collision/ContactListener.h:84-140](), [Samples/Utils/ContactListenerImpl.cpp:13-107]()

---

## Callback Sequence and Timing

### Callback Flow During Physics Update

```mermaid
sequenceDiagram
    participant App as Application
    participant PS as PhysicsSystem
    participant NP as NarrowPhaseQuery
    participant CCM as ContactConstraintManager
    participant Listener as ContactListener
    
    App->>PS: Update(deltaTime)
    
    Note over PS,CCM: Collision Detection Phase
    PS->>NP: ProcessBodyPairs()
    
    loop For each colliding pair
        NP->>CCM: AddContactConstraint()
        CCM->>Listener: OnContactValidate()
        alt Accept contact
            Listener-->>CCM: ValidateResult::AcceptContact
            CCM->>CCM: Create ContactConstraint
            alt New contact
                CCM->>Listener: OnContactAdded(manifold, settings)
            else Cached contact
                CCM->>Listener: OnContactPersisted(manifold, settings)
            end
        else Reject contact
            Listener-->>CCM: ValidateResult::RejectContact
        end
    end
    
    Note over PS,CCM: Finalization Phase
    PS->>CCM: FinalizeContactCache()
    loop For each removed contact
        CCM->>Listener: OnContactRemoved(subShapePair)
    end
    
    PS-->>App: Update complete
```

**Diagram**: Sequence of contact listener callbacks during a physics update step.

### Per-Frame Callback Guarantees

For **Discrete** motion quality bodies:
- Maximum one `OnContactAdded`/`OnContactPersisted`/`OnContactRemoved` per body/sub-shape pair per collision step. [Jolt/Physics/Collision/ContactListener.h:74-75]()

For **LinearCast** (CCD) bodies:
- May receive `OnContactAdded` followed by `OnContactPersisted` for the same body/sub-shape pair if it collides in both discrete and continuous stages. [Jolt/Physics/Collision/ContactListener.h:76-77]()

**Sources**: [Jolt/Physics/Collision/ContactListener.h:74-77](), [Jolt/Physics/Body/Body.inl:30-79]()

---

## Contact Data Structures

### ContactManifold

Describes the contact surface between two bodies:

| Field | Type | Description |
|-------|------|-------------|
| `mBaseOffset` | `RVec3` | Offset to which all contact points are relative. [Jolt/Physics/Collision/ContactListener.h:29]() |
| `mWorldSpaceNormal` | `Vec3` | Normal pointing away from body 1, along shortest separation path. [Jolt/Physics/Collision/ContactListener.h:30]() |
| `mPenetrationDepth` | `float` | Distance to move body 2 to resolve collision (negative = speculative). [Jolt/Physics/Collision/ContactListener.h:31]() |
| `mSubShapeID1` | `SubShapeID` | Sub-shape identifier for body 1. [Jolt/Physics/Collision/ContactListener.h:32]() |
| `mSubShapeID2` | `SubShapeID` | Sub-shape identifier for body 2. [Jolt/Physics/Collision/ContactListener.h:33]() |
| `mRelativeContactPointsOn1` | `ContactPoints` | Surface points on body 1, relative to `mBaseOffset`. [Jolt/Physics/Collision/ContactListener.h:34]() |

Access world-space positions:
```cpp
RVec3 world_pos_1 = manifold.GetWorldSpaceContactPointOn1(index); // manifold.mBaseOffset + manifold.mRelativeContactPointsOn1[index]
```

**Sources**: [Jolt/Physics/Collision/ContactListener.h:19-36]()

### ContactSettings

Allows modification of contact constraint properties during `OnContactAdded`/`OnContactPersisted`:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `mCombinedFriction` | `float` | Combined | Friction coefficient. [Jolt/Physics/Collision/ContactListener.h:43]() |
| `mCombinedRestitution` | `float` | Combined | Restitution coefficient. [Jolt/Physics/Collision/ContactListener.h:44]() |
| `mInvMassScale1` | `float` | 1.0 | Scale for inverse mass of body 1 (0 = infinite mass). [Jolt/Physics/Collision/ContactListener.h:45]() |
| `mInvInertiaScale1` | `float` | 1.0 | Scale for inverse inertia of body 1. [Jolt/Physics/Collision/ContactListener.h:46]() |
| `mIsSensor` | `bool` | - | If true, contact has no collision response. [Jolt/Physics/Collision/ContactListener.h:49]() |
| `mRelativeLinearSurfaceVelocity` | `Vec3` | Zero | Relative linear surface velocity (conveyor belt). [Jolt/Physics/Collision/ContactListener.h:50]() |
| `mRelativeAngularSurfaceVelocity` | `Vec3` | Zero | Relative angular surface velocity. [Jolt/Physics/Collision/ContactListener.h:51]() |

**Sources**: [Jolt/Physics/Collision/ContactListener.h:40-52]()

---

## Filtering Contacts

### ValidateResult Enum

The `ValidateResult` enum returned by `OnContactValidate` determines contact processing:

- **`AcceptAllContactsForThisBodyPair`**: Accept current and skip further validation for this pair this frame. [Jolt/Physics/Collision/ContactListener.h:58]()
- **`AcceptContact`**: Accept this specific manifold. [Jolt/Physics/Collision/ContactListener.h:59]()
- **`RejectContact`**: Reject this manifold but process others. [Jolt/Physics/Collision/ContactListener.h:60]()
- **`RejectAllContactsForThisBodyPair`**: Reject all current and future manifolds for this pair this frame. [Jolt/Physics/Collision/ContactListener.h:61]()

**Sources**: [Jolt/Physics/Collision/ContactListener.h:56-62]()

---

## Thread Safety and Common Patterns

### Threading Model

All contact listener callbacks execute with **all bodies locked** during the simulation step. Multiple callbacks may execute concurrently for different body pairs.

**Critical Rules**:
1. **No Locking Functions**: Do not use `PhysicsSystem::GetBodyInterface` or `PhysicsSystem::GetBodyLockInterface`. Use the `NoLock` variants instead (e.g., `GetBodyInterfaceNoLock`). [Jolt/Physics/Collision/ContactListener.h:69-71]()
2. **Read-Only**: You can only read from bodies; changing physics state (except via `ContactSettings`) is prohibited. [Jolt/Physics/Collision/ContactListener.h:71]()
3. **OnContactRemoved**: Do not access bodies at all in this callback. [Jolt/Physics/Collision/ContactListener.h:72]()

**Sources**: [Jolt/Physics/Collision/ContactListener.h:64-77]()

### Pattern: Sensors and Trigger Volumes

Sensors detect overlaps without physical response.
- Set `mIsSensor = true` in `BodyCreationSettings`. [UnitTests/Physics/SensorTests.cpp:32]()
- In `OnContactAdded`, `ioSettings.mIsSensor` will be initialized to the body's sensor state, but can be overridden. [Samples/Tests/General/ContactListenerTest.cpp:103-113]()

### Pattern: Conveyor Belts

Modify `mRelativeLinearSurfaceVelocity` to create surface movement:
```cpp
void ConveyorBeltTest::OnContactAdded(const Body &inBody1, const Body &inBody2, const ContactManifold &inManifold, ContactSettings &ioSettings) {
    const Vec3 cLocalSpaceVelocity(0, 0, -10.0f);
    Vec3 body1_linear_surface_velocity = body1_is_belt? inBody1.GetRotation() * cLocalSpaceVelocity : Vec3::sZero();
    Vec3 body2_linear_surface_velocity = body2_is_belt? inBody2.GetRotation() * cLocalSpaceVelocity : Vec3::sZero();
    ioSettings.mRelativeLinearSurfaceVelocity = body2_linear_surface_velocity - body1_linear_surface_velocity;
}
```
**Sources**: [Samples/Tests/General/ConveyorBeltTest.cpp:72-86]()

### Pattern: Collision Estimation

Use `EstimateCollisionResponse` in `OnContactAdded` to predict impulses and post-collision velocities (e.g., for sound effects).
```cpp
CollisionEstimationResult result;
EstimateCollisionResponse(inBody1, inBody2, inManifold, result, ioSettings.mCombinedFriction, ioSettings.mCombinedRestitution);
// result.mContactImpulse contains the estimated strength per contact point
```
**Sources**: [Jolt/Physics/Collision/EstimateCollisionResponse.h:30-42](), [Samples/Tests/General/ContactListenerTest.cpp:127-138]()

---

## Summary of Constraints and Logic

```mermaid
graph TD
    subgraph "ContactSettings Overrides"
        Friction["mCombinedFriction"]
        Restitution["mCombinedRestitution"]
        MassScale["mInvMassScale1/2"]
        SurfaceVel["mRelativeLinearSurfaceVelocity"]
    end

    subgraph "Logic Flow"
        ValidateResult["ValidateResult"]
        Accept["AcceptContact"]
        Reject["RejectContact"]
    end

    ValidateResult --> Accept
    ValidateResult --> Reject
    Accept --> Friction
    Accept --> Restitution
    Accept --> MassScale
    Accept --> SurfaceVel
```

**Diagram**: Logic flow from validation to setting contact properties.

**Sources**: [Jolt/Physics/Collision/ContactListener.h:38-62](), [Samples/Tests/General/ContactListenerTest.cpp:115-146]()

---

# Page: State Management and Serialization

# State Management and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/BinaryHeap.h
- Jolt/Core/IssueReporting.cpp
- Jolt/Core/RTTI.h
- Jolt/ObjectStream/ObjectStream.cpp
- Jolt/ObjectStream/ObjectStream.h
- Jolt/ObjectStream/ObjectStreamBinaryIn.cpp
- Jolt/ObjectStream/ObjectStreamBinaryIn.h
- Jolt/ObjectStream/ObjectStreamBinaryOut.cpp
- Jolt/ObjectStream/ObjectStreamBinaryOut.h
- Jolt/ObjectStream/ObjectStreamIn.cpp
- Jolt/ObjectStream/ObjectStreamIn.h
- Jolt/ObjectStream/ObjectStreamOut.cpp
- Jolt/ObjectStream/ObjectStreamOut.h
- Jolt/ObjectStream/ObjectStreamTextIn.cpp
- Jolt/ObjectStream/ObjectStreamTextIn.h
- Jolt/ObjectStream/ObjectStreamTextOut.cpp
- Jolt/ObjectStream/ObjectStreamTextOut.h
- Jolt/ObjectStream/SerializableAttribute.h
- Jolt/ObjectStream/SerializableAttributeEnum.h
- Jolt/ObjectStream/SerializableAttributeTyped.h
- Jolt/ObjectStream/SerializableObject.cpp
- Jolt/ObjectStream/SerializableObject.h
- Jolt/Physics/Constraints/PathConstraint.cpp
- Jolt/Physics/Constraints/PathConstraint.h
- Jolt/Physics/PhysicsScene.cpp
- Jolt/Physics/PhysicsScene.h
- Jolt/Physics/StateRecorder.h
- Jolt/Physics/StateRecorderImpl.cpp
- Jolt/Physics/StateRecorderImpl.h
- Samples/Tests/ConvexCollision/ConvexHullShrinkTest.cpp
- Samples/Tests/Shapes/DeformedHeightFieldShapeTest.cpp
- UnitTests/Core/BinaryHeapTest.cpp
- UnitTests/ObjectStream/ObjectStreamTest.cpp

</details>



This page covers the two distinct serialization systems in JoltPhysics: the `StateRecorder` system for capturing and restoring runtime simulation state (positions, velocities, contact caches), and the `ObjectStream`/`Factory` system for saving and loading scene definitions (body creation settings, shapes, constraints). These serve different purposes — the former supports deterministic replay, the latter supports scene persistence and interchange.

For the body lifecycle operations that operate on the bodies being saved (creation, destruction, activation), see Body Lifecycle and Management. For constraint types and their settings structures, see User Constraints and Motors.

---

## Two Serialization Systems

JoltPhysics uses two separate serialization mechanisms with different scopes:

| System | Purpose | Saves | Key Types |
|--------|---------|-------|-----------|
| `StateRecorder` | Runtime state snapshot for deterministic replay | Positions, velocities, forces, sleep timers, contact caches | `StateRecorder`, `StateRecorderFilter` |
| ObjectStream + `Factory` | Scene definition persistence | Shape configs, body creation params, constraint settings | `PhysicsScene`, `BodyCreationSettings`, `ObjectStreamIn/Out`, `Factory` |

The two systems are independent. A `StateRecorder` save/restore cycle is designed to be called on a running simulation to replay or validate it. A `PhysicsScene` save/restore cycle creates bodies and constraints from scratch, requiring the physics system to be re-initialized first.

---

## The StateRecorder System

### StateRecorder Interface

`StateRecorder` is defined in `Jolt/Physics/StateRecorder.h`. It is an abstract base class providing `Read<T>` and `Write<T>` template methods and a `IsValidating()` flag. Concrete implementations include `StateRecorderImpl`, which writes to and reads from a binary stream.

The validating mode is used for deterministic divergence checking: when `IsValidating()` returns true, the recorder reads the *expected* value from the stream and compares it to the *current* value in the simulation. This is used by the determinism test infrastructure. See Testing and Determinism Validation.

**StateRecorder Data Flow Diagram**

```mermaid
flowchart TD
  subgraph "Simulation Root"
    PS["PhysicsSystem::SaveState(StateRecorder)"]
  end

  subgraph "Subsystem State"
    BM["BodyManager::SaveState(StateRecorder, StateRecorderFilter*)"]
    CCM["ContactConstraintManager::SaveState(StateRecorder)"]
    CM["ConstraintManager::SaveState(StateRecorder)"]
    BP["BroadPhase::SaveState(StateRecorder)"]
  end

  subgraph "Individual Entities"
    B["Body::SaveState(StateRecorder)"]
    MP["MotionProperties::SaveState(StateRecorder)"]
    SMP["SoftBodyMotionProperties::SaveState(StateRecorder)"]
    PC["PathConstraint::SaveState(StateRecorder)"]
  end

  PS --> BM
  PS --> CCM
  PS --> CM
  PS --> BP
  BM --> B
  B --> MP
  B --> SMP
  CM --> PC
```
Sources: [Jolt/Physics/StateRecorder.h:109-134](), [Jolt/Physics/Constraints/PathConstraint.h:98-99](), [Jolt/Physics/Constraints/PathConstraint.cpp:258-265]()

---

### What State is Saved

`StateRecorder` uses the `EStateRecorderState` bitmask to determine which aspects of the simulation to save, including `Global`, `Bodies`, `Contacts`, and `Constraints`.

[Jolt/Physics/StateRecorder.h:19-28]()

Individual entities implement `SaveState` and `RestoreState`. For example, a `PathConstraint` saves its current path fraction and motor states to the stream.

[Jolt/Physics/Constraints/PathConstraint.cpp:258-275]()

| Entity | State Saved |
|---|---|
| `Body` | Positions, velocities, forces, sleep state (dynamic only) |
| `PathConstraint` | `mPathFraction`, `mPositionMotorState`, `mTargetVelocity`, `mTargetPathFraction`, Lambdas |
| `PhysicsSystem` | Gravity, simulation settings, delta time |

---

### BodyManager::SaveState and StateRecorderFilter

`BodyManager` serializes bodies currently in the simulation. The optional `StateRecorderFilter` pointer controls which bodies, constraints, or contacts are included in the save/restore operation.

```cpp
class StateRecorderFilter {
    virtual bool ShouldSaveBody(const Body &inBody) const { return true; }
    virtual bool ShouldSaveConstraint(const Constraint &inConstraint) const { return true; }
    virtual bool ShouldSaveContact(const BodyID &inBody1, const BodyID &inBody2) const { return true; }
    virtual bool ShouldRestoreContact(const BodyID &inBody1, const BodyID &inBody2) const { return true; }
};
```
Sources: [Jolt/Physics/StateRecorder.h:78-104]()

---

## PhysicsScene — Scene Definition Serialization

`PhysicsScene` stores a collection of `BodyCreationSettings`, `SoftBodyCreationSettings`, and constraint definitions (as `ConnectedConstraint`), and supports serialization through the `ObjectStream` system.

[Jolt/Physics/PhysicsScene.h:1-100]()

### Structure

```mermaid
classDiagram
  class PhysicsScene {
    +Array~BodyCreationSettings~ mBodies
    +Array~ConnectedConstraint~ mConstraints
    +Array~SoftBodyCreationSettings~ mSoftBodies
    +AddBody(BodyCreationSettings)
    +AddConstraint(TwoBodyConstraintSettings*, body1, body2)
    +CreateBodies(PhysicsSystem*) bool
    +FromPhysicsSystem(PhysicsSystem*)
    +SaveBinaryState(StreamOut, saveShapes, saveGroupFilter)
    +sRestoreFromBinaryState(StreamIn) PhysicsSceneResult
  }
  class ConnectedConstraint {
    +Ref~TwoBodyConstraintSettings~ mSettings
    +uint32 mBody1
    +uint32 mBody2
  }
  PhysicsScene "1" --> "*" ConnectedConstraint
```
Sources: [Jolt/Physics/PhysicsScene.h:1-100](), [Jolt/Physics/PhysicsScene.cpp:15-27]()

### Binary State Persistence

`PhysicsScene` provides methods to save and restore its entire state to a raw binary stream without using the full `ObjectStream` overhead, while still leveraging the `Factory` for settings objects.

*   `SaveBinaryState`: Iterates all bodies and constraints, calling `SaveBinaryState` on settings objects like `PathConstraintSettings`. [Jolt/Physics/PhysicsScene.cpp:113-138]()
*   `sRestoreFromBinaryState`: Uses `ConstraintSettings::sRestoreFromBinaryState` which utilizes the `Factory` to reconstruct the correct derived settings class. [Jolt/Physics/PhysicsScene.cpp:140-208]()

---

## Factory-Based Deserialization

The `Factory` class is a singleton that maps class names to `RTTI` descriptors. It is the backbone of the `ObjectStream` and settings deserialization system.

[Jolt/Core/RTTI.h:121-188]()

### RTTI and ObjectStream
Jolt uses a custom RTTI system. Classes use macros like `JPH_DECLARE_RTTI_VIRTUAL` and `JPH_IMPLEMENT_SERIALIZABLE_VIRTUAL` to expose their attributes.

[Jolt/Core/RTTI.h:195-210](), [Jolt/ObjectStream/SerializableObject.h:108-118]()

**Factory and ObjectStream Interaction**

```mermaid
flowchart LR
  OSI["ObjectStreamIn::Read(RTTI*)"]
  F["Factory::sInstance"]
  RTTI["RTTI Descriptor"]
  ATTR["SerializableAttribute"]

  OSI -- "Read Class Name" --> OSI
  OSI -- "Lookup Name" --> F
  F -- "Return" --> RTTI
  RTTI -- "Get Attributes" --> ATTR
  ATTR -- "ReadData" --> OSI
  OSI -- "Construct Object" --> RTTI
```
Sources: [Jolt/ObjectStream/ObjectStreamIn.cpp:80-131](), [Jolt/ObjectStream/ObjectStreamIn.cpp:195-251](), [Jolt/ObjectStream/SerializableAttribute.h:36-107]()

### Attribute Mapping
Attributes are added to RTTI using macros like `JPH_ADD_ATTRIBUTE` or `JPH_ADD_ENUM_ATTRIBUTE`. These map member offsets to serialization functions.

[Jolt/ObjectStream/SerializableAttributeTyped.h:45-51](), [Jolt/ObjectStream/SerializableAttributeEnum.h:52-59]()

Example from `PathConstraintSettings`:
```cpp
JPH_IMPLEMENT_SERIALIZABLE_VIRTUAL(PathConstraintSettings)
{
    JPH_ADD_BASE_CLASS(PathConstraintSettings, TwoBodyConstraintSettings)
    JPH_ADD_ATTRIBUTE(PathConstraintSettings, mPath)
    JPH_ADD_ENUM_ATTRIBUTE(PathConstraintSettings, mRotationConstraintType)
}
```
Sources: [Jolt/Physics/Constraints/PathConstraint.cpp:19-30]()

---

## Comparison of Serialization Approaches

| Consideration | StateRecorder | ObjectStream / PhysicsScene |
|---|---|---|
| Purpose | Deterministic Replay / Replay | Scene Save / Load |
| Data Type | Runtime mutable state | Configuration / Creation settings |
| Factory Usage | No (direct save/restore) | Yes (for Settings classes) |
| Performance | High (optimized for snapshots) | Lower (generalized object graph) |
| Interface | `StreamIn`/`StreamOut` | `IObjectStreamIn`/`IObjectStreamOut` |

Sources: [Jolt/Physics/StateRecorder.h:109-134](), [Jolt/ObjectStream/ObjectStream.h:41-115](), [Jolt/Physics/PhysicsScene.h:1-100]()

---

# Page: Tools and Testing

# Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Samples/Samples.cmake
- Samples/SamplesApp.cpp
- TestFramework/TestFramework.h
- UnitTests/UnitTestFramework.cpp
- UnitTests/UnitTestFramework.h
- UnitTests/doctest.h

</details>



This section covers the testing infrastructure and validation tools included with Jolt Physics. The library includes interactive testing through the `SamplesApp`, automated unit testing via `doctest`, and cross-platform determinism validation through hash comparison. Detailed coverage of each component is in the sub-pages: see page 5.1 for the sample application framework and page 5.2 for testing and determinism validation.

## Purpose and Scope

The testing infrastructure serves three primary purposes:

1.  **Interactive Testing** - Visual verification of physics behavior through the SamplesApp with 130+ physics scenarios.
2.  **Automated Validation** - Unit tests and performance benchmarks that run in CI/CD pipelines.
3.  **Cross-Platform Determinism** - Hash-based verification that identical inputs produce identical outputs across 13+ platform/compiler combinations.

## Testing Infrastructure Overview

```mermaid
graph TB
    subgraph "Interactive Tools"
        SamplesApp["SamplesApp<br/>130+ Interactive Tests"]
        JoltViewer["JoltViewer<br/>Debug Recorder Playback"]
    end
    
    subgraph "Automated Testing"
        UnitTests["UnitTests<br/>ctest Framework"]
        PerfTest["PerformanceTest<br/>Benchmarking + Determinism"]
    end
    
    subgraph "CI/CD Pipeline"
        BuildWorkflow["build.yml<br/>25+ Build Configurations"]
        DetWorkflow["determinism_check.yml<br/>13 Platform Tests"]
        SonarWorkflow["sonar-cloud.yml<br/>Code Quality + Coverage"]
    end
    
    subgraph "Validation Data"
        Snapshots["Snapshot Files<br/>snapshot.bin, *.jor"]
        Hashes["Reference Hashes<br/>0xa7348cad585544bf, etc"]
        DebugRecordings["Debug Recordings<br/>DebugRendererRecorder"]
    end
    
    SamplesApp --> Snapshots
    SamplesApp --> DebugRecordings
    JoltViewer --> DebugRecordings
    
    UnitTests --> BuildWorkflow
    PerfTest --> DetWorkflow
    
    PerfTest --> Hashes
    SamplesApp --> Snapshots
    
    BuildWorkflow --> UnitTests
    DetWorkflow --> PerfTest
    SonarWorkflow --> UnitTests
```

Sources: [Samples/SamplesApp.cpp:1-100](), [UnitTests/UnitTestFramework.cpp:1-50](), [Samples/Samples.cmake:1-100]()

## Testing Components

### Sample Application (SamplesApp)

The `SamplesApp` class provides an interactive testing environment with visual feedback. Located in [Samples/SamplesApp.cpp]() and [Samples/SamplesApp.h](), it serves as the primary tool for manually verifying physics behavior and developing new features. It inherits from the `Application` base class which handles the main loop and windowing.

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **Test Registration** | Uses RTTI to register and categorize tests | [Samples/SamplesApp.cpp:67-78]() |
| **Interactive UI** | UIManager for test selection and physics settings | [Samples/SamplesApp.h:35-36]() |
| **Debug Rendering** | Uses `DebugRendererImp` for physics primitives | [Samples/SamplesApp.cpp:55-55]() |
| **Determinism Check** | Logic to verify bit-exact simulation results | [Samples/SamplesApp.h:176-178]() |

The application manages the `PhysicsSystem` [Samples/SamplesApp.h:131-131](), a `JobSystem` for multi-threading [Samples/SamplesApp.h:118-119](), and a `TempAllocator` for transient memory [Samples/SamplesApp.h:117-117]().

For details, see [Sample Application Framework](#5.1).

**Test category registration in `sAllCategories`:**

```mermaid
graph TD
    sAllCategories["sAllCategories[]"] --> General["General (sGeneralTests)"]
    sAllCategories --> Shapes["Shapes (sShapeTests)"]
    sAllCategories --> Constraints["Constraints (sConstraintTests)"]
    sAllCategories --> Character["Character (sCharacterTests)"]
    sAllCategories --> Vehicle["Vehicle (sVehicleTests)"]
    sAllCategories --> SoftBody["Soft Body (sSoftBodyTests)"]

    General --> TestNameAndRTTI["TestNameAndRTTI<br/>{mName, mRTTI}"]
    TestNameAndRTTI --> JPH_DECLARE_RTTI_FOR_FACTORY["JPH_DECLARE_RTTI_FOR_FACTORY<br/>per test class"]
```

Sources: [Samples/SamplesApp.cpp:67-121](), [Samples/SamplesApp.h:115-135]()

### Unit Tests

Unit tests are implemented using the `doctest` library [UnitTests/doctest.h:5-14](), integrated in `UnitTestFramework.cpp`. Tests are compiled into a `UnitTests` executable and run via `ctest`. The framework handles global setup like calling `RegisterDefaultAllocator` [UnitTests/UnitTestFramework.cpp:189-189]() and initializing the `Factory` [UnitTests/UnitTestFramework.cpp:205-205]().

**Cross-platform entry points in `UnitTestFramework.cpp`:**

| Platform | Entry Point | File |
| :--- | :--- | :--- |
| **Windows UWP** | `WinMain` + `App::Run` | [UnitTests/UnitTestFramework.cpp:98-178]() |
| **Linux / macOS / Desktop** | `main(int argc, char** argv)` | [UnitTests/UnitTestFramework.cpp:183-219]() |
| **Android** | `android_main` (via native_app_glue) | [UnitTests/UnitTestFramework.cpp:221-359]() |

The Android implementation uses a custom `LogReporter` to pipe `doctest` results to `__android_log_write` [UnitTests/UnitTestFramework.cpp:224-245]().

For details, see [Testing and Determinism Validation](#5.2).

### Performance Test and Determinism

The `PerformanceTest` tool is used to measure engine performance and validate cross-platform determinism. It relies on `CROSS_PLATFORM_DETERMINISTIC` compile-time flags to ensure consistent floating-point behavior across different instruction sets.

**Determinism Validation Pipeline:**

```mermaid
graph LR
    Build["Build PerformanceTest<br/>(CROSS_PLATFORM_DETERMINISTIC=ON)"] --> Run["Run Physics Scenes<br/>(ConvexVsMesh, Ragdoll, etc)"]
    Run --> Hash["Generate State Hash"]
    Hash --> Compare["Compare with Reference Hashes"]
    Compare --> Result{"Match?"}
    Result -- Yes --> Pass["Pass CI"]
    Result -- No --> Fail["Fail CI"]
```

The CI workflow validates these hashes across a wide range of architectures including x86, ARM, RISC-V, and WASM using QEMU for non-native execution.

Sources: [UnitTests/UnitTestFramework.cpp:186-186](), [UnitTests/UnitTestFramework.h:73-74]()

### JoltViewer

`JoltViewer` is a standalone tool for viewing recorded physics simulations. It uses the `DebugRendererPlayback` class to read binary files containing recorded `DebugRenderer` commands. This allows developers to inspect physics bugs frame-by-frame without running the full simulation.

Sources: [Samples/SamplesApp.h:203-204](), [Samples/SamplesApp.cpp:55-55]()

## Build System Integration

The testing tools are integrated into the CMake build system. The `Samples.cmake` file defines the source structure for all interactive tests [Samples/Samples.cmake:5-137]().

Sources: [Samples/Samples.cmake:1-137]()

---

# Page: Sample Application Framework

# Sample Application Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build/iOS/JoltViewerInfo.plist
- Build/iOS/SamplesInfo.plist
- Build/macOS/icon.icns
- Build/macos_install_vulkan_sdk.sh
- Jolt/Math/EigenValueSymmetric.h
- Jolt/Math/Vec3.cpp
- Jolt/Physics/Collision/CastConvexVsTriangles.cpp
- Jolt/Physics/Collision/CastSphereVsTriangles.cpp
- Jolt/Physics/Collision/Shape/CompoundShapeVisitors.h
- Jolt/Physics/Collision/Shape/ConvexShape.cpp
- Jolt/Physics/Collision/Shape/GetTrianglesContext.h
- Jolt/Physics/Collision/Shape/PlaneShape.cpp
- Jolt/Physics/Collision/ShapeCast.h
- Jolt/Renderer/DebugRenderer.cpp
- Jolt/Renderer/DebugRenderer.h
- Jolt/Renderer/DebugRendererPlayback.cpp
- Jolt/Renderer/DebugRendererPlayback.h
- Jolt/Renderer/DebugRendererRecorder.cpp
- Jolt/Renderer/DebugRendererRecorder.h
- Jolt/Shaders/ShaderMath.h
- Jolt/Shaders/ShaderQuat.h
- Jolt/Shaders/ShaderVec3.h
- JoltViewer/JoltViewer.cmake
- JoltViewer/JoltViewer.cpp
- JoltViewer/JoltViewer.h
- Samples/Samples.cmake
- Samples/SamplesApp.cpp
- Samples/SamplesApp.h
- Samples/Tests/Test.cpp
- Samples/Tests/Test.h
- TestFramework/Application/Application.cpp
- TestFramework/Application/Application.h
- TestFramework/Image/Surface.cpp
- TestFramework/Input/MacOS/KeyboardMacOS.mm
- TestFramework/Renderer/DX12/FatalErrorIfFailedDX12.cpp
- TestFramework/Renderer/DX12/RendererDX12.cpp
- TestFramework/Renderer/DX12/RendererDX12.h
- TestFramework/Renderer/DebugRendererImp.cpp
- TestFramework/Renderer/DebugRendererImp.h
- TestFramework/Renderer/Font.cpp
- TestFramework/Renderer/Font.h
- TestFramework/Renderer/MTL/RenderPrimitiveMTL.h
- TestFramework/Renderer/MTL/RendererMTL.h
- TestFramework/Renderer/MTL/RendererMTL.mm
- TestFramework/Renderer/MTL/TextureMTL.mm
- TestFramework/Renderer/Renderer.cpp
- TestFramework/Renderer/Renderer.h
- TestFramework/Renderer/VK/PixelShaderVK.h
- TestFramework/Renderer/VK/RenderInstancesVK.cpp
- TestFramework/Renderer/VK/RenderPrimitiveVK.cpp
- TestFramework/Renderer/VK/RendererVK.cpp
- TestFramework/Renderer/VK/RendererVK.h
- TestFramework/Renderer/VK/TextureVK.cpp
- TestFramework/Renderer/VK/VertexShaderVK.h
- TestFramework/TestFramework.cmake
- TestFramework/UI/UIManager.cpp
- TestFramework/Utils/Log.cpp
- TestFramework/Window/ApplicationWindow.h
- TestFramework/Window/ApplicationWindowLinux.cpp
- TestFramework/Window/ApplicationWindowLinux.h
- TestFramework/Window/ApplicationWindowMacOS.h
- TestFramework/Window/ApplicationWindowMacOS.mm
- TestFramework/Window/ApplicationWindowWin.cpp
- TestFramework/Window/ApplicationWindowWin.h
- UnitTests/Geometry/GJKTests.cpp
- UnitTests/Physics/CastShapeTests.cpp

</details>



The Samples application ([Samples/SamplesApp.cpp](), [Samples/SamplesApp.h]()) is the primary interactive testbed for JoltPhysics. It provides a suite of over 140 tests, a cross-platform application framework, and a modular rendering system.

## TestFramework Architecture

The framework is built on a layered architecture where the `SamplesApp` coordinates the physics simulation while inheriting from a generic `Application` base class that manages the OS window, input, and rendering lifecycle.

### Application Class
The `Application` class ([TestFramework/Application/Application.h:17]()) handles the main loop and system initialization.
- **Main Loop**: Managed via `mWindow->MainLoop` which calls `RenderFrame()` [TestFramework/Application/Application.cpp:189-196]().
- **Input**: Polls `mKeyboard` and `mMouse` every frame [TestFramework/Application/Application.cpp:201-202]().
- **Camera**: Maintains a `CameraState` and calculates the view/projection matrices via the `Renderer` [TestFramework/Renderer/Renderer.cpp:30-82]().

### SamplesApp Class
`SamplesApp` ([Samples/SamplesApp.h:25]()) extends `Application` to provide physics-specific functionality:
- **Physics Lifecycle**: Manages the `PhysicsSystem`, `JobSystem`, and `TempAllocator` [Samples/SamplesApp.h:93-105]().
- **Step Logic**: `StepPhysics` executes the simulation at a fixed frequency (default 60Hz) [Samples/SamplesApp.h:78](), [Samples/SamplesApp.cpp:1546-1614]().
- **Object Interaction**: Implements `ShootObject()` to fire shapes into the scene [Samples/SamplesApp.cpp:1434-1473]() and `CastProbe()` for interactive queries [Samples/SamplesApp.cpp:1383-1401]().
- **Snapshots**: `TakeSnapshot()` serializes the entire physics world to a binary file using `PhysicsScene` and `StreamOut` for debugging [Samples/SamplesApp.cpp:844-861]().

**Framework Class Hierarchy**

```mermaid
classDiagram
    class Application {
        <<Abstract>>
        #ApplicationWindow* mWindow
        #Renderer* mRenderer
        #DebugRenderer* mDebugRenderer
        #UIManager* mUI
        +Run()
        +RenderFrame()
    }
    class SamplesApp {
        -PhysicsSystem* mPhysicsSystem
        -JobSystem* mJobSystem
        -Test* mTest
        +StepPhysics()
        +DrawPhysics()
        +StartTest(RTTI* inRTTI)
    }
    class Test {
        <<Abstract>>
        #PhysicsSystem* mPhysicsSystem
        +Initialize()*
        +PrePhysicsUpdate()
        +PostPhysicsUpdate()
    }
    Application <|-- SamplesApp
    SamplesApp o-- Test
```
Sources: [TestFramework/Application/Application.h:17-105](), [Samples/SamplesApp.h:25-237](), [Samples/Tests/Test.h:25-149]()

## Rendering System

The framework uses an abstract `Renderer` interface to support multiple graphics APIs.

### Renderer Interface
The `Renderer` class ([TestFramework/Renderer/Renderer.h:23]()) defines the contract for drawing primitives:
- **Frame Management**: `BeginFrame()` sets up camera/light frustums and constant buffers like `mVSBuffer` and `mPSBuffer` [TestFramework/Renderer/Renderer.cpp:30-82]().
- **Resources**: Pure virtual methods for creating textures, shaders, and pipeline states.
- **Implementations**:
    - `RendererVK`: Vulkan implementation utilizing `ComputeSystemVKImpl` [TestFramework/Renderer/VK/RendererVK.cpp:34-137]().
    - `RendererDX12`: DirectX 12 implementation [TestFramework/Renderer/DX12/RendererDX12.h:16]().
    - `RendererMTL`: Metal implementation for macOS [TestFramework/Renderer/MTL/RendererMTL.h:14]().

### DebugRendererImp
`DebugRendererImp` ([TestFramework/Renderer/DebugRendererImp.h:16]()) implements the Jolt `DebugRenderer` interface using the framework's `Renderer`.
- **Batching**: It creates `RenderPrimitive` objects for lines and triangles to minimize draw calls [TestFramework/Renderer/DebugRendererImp.cpp:87-108]().
- **Instancing**: Uses `RenderInstances` to efficiently draw many copies of the same shape (e.g., box stacks) [TestFramework/Renderer/DebugRendererImp.cpp:110-156]().

**Rendering Data Flow**

```mermaid
graph LR
    subgraph "Physics Engine"
        PhysSystem["PhysicsSystem"]
        Shapes["Shape Hierarchy"]
    end

    subgraph "Sample Framework"
        SamplesApp["SamplesApp::DrawPhysics()"]
        DebRep["DebugRendererImp"]
    end

    subgraph "Graphics API"
        Renderer["Renderer Interface"]
        Impl["RendererVK / DX12 / MTL"]
    end

    PhysSystem --> SamplesApp
    SamplesApp --> DebRep
    DebRep --> Renderer
    Renderer --> Impl
    Shapes -.->|GetTriangles| DebRep
```
Sources: [TestFramework/Renderer/Renderer.h:23-120](), [TestFramework/Renderer/DebugRendererImp.cpp:18-71](), [Samples/SamplesApp.cpp:1481-1544](), [Jolt/Renderer/DebugRenderer.h:46-53]()

## UI and Assets

### UIManager
The `UIManager` ([TestFramework/UI/UIManager.cpp]()) provides a lightweight immediate-mode-like UI for the sample settings. It manages `UIElement` hierarchies, including buttons (`UITextButton`), sliders, and checkboxes used in the `DebugUI` [TestFramework/Application/DebugUI.h]().

### Assets Directory
The framework relies on external assets (referenced in [Samples/Samples.cmake]()):
- **Shaders**: HLSL/MSL source files for the different renderers.
- **Terrain**: Heightfield and mesh data for environment tests.
- **Rigs**: Skeletal data and animation poses for ragdoll/character tests.

## JoltViewer
`JoltViewer` ([JoltViewer/JoltViewer.cpp:44]()) is a standalone utility for viewing physics recordings.
- **DebugRendererPlayback**: It uses `DebugRendererPlayback` [Jolt/Renderer/DebugRendererPlayback.h]() to read streams of recorded debug primitives.
- **Recording**: The `SamplesApp` can record these streams by enabling `mRecordState` [Samples/SamplesApp.h:142](), which utilizes `DebugRendererRecorder` to save drawing commands to disk.

Sources: [JoltViewer/JoltViewer.cpp:44-120](), [Jolt/Renderer/DebugRendererPlayback.cpp:15-38](), [Samples/SamplesApp.h:141-158](), [Jolt/Renderer/DebugRendererRecorder.h:19]()

## Creating New Tests

New tests are created by inheriting from the `Test` class and registering them with the RTTI system.

1.  **Define Class**: Inherit from `Test` [Samples/Tests/Test.h:25]().
2.  **Register RTTI**: Use `JPH_DECLARE_RTTI_FOR_FACTORY` in the header and `JPH_IMPLEMENT_RTTI` in the CPP [Samples/SamplesApp.cpp:80]().
3.  **Initialize**: Implement `Initialize()` to set up the physics world (e.g., creating bodies via `mBodyInterface`) [Samples/Tests/Test.cpp:44-53]().
4.  **Add to Category**: Add the test to the appropriate array in `SamplesApp.cpp` (e.g., `sGeneralTests`) [Samples/SamplesApp.cpp:122-162]().

**Code Entity Mapping: Test Registration**

| Code Entity | Purpose | Location |
| :--- | :--- | :--- |
| `Test` | Base class for all sample scenes | [Samples/Tests/Test.h:25]() |
| `JPH_DECLARE_RTTI_FOR_FACTORY` | Macro to enable dynamic instantiation | [Samples/SamplesApp.cpp:80]() |
| `TestNameAndRTTI` | Struct linking display name to RTTI | [Samples/SamplesApp.cpp:67]() |
| `sAllCategories` | Global array of all test groups | [Samples/SamplesApp.cpp:443]() |

Sources: [Samples/Tests/Test.h:25-149](), [Samples/SamplesApp.cpp:64-162](), [Samples/SamplesApp.cpp:697-720]()

---

# Page: Testing and Determinism Validation

# Testing and Determinism Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/determinism_check.yml
- .github/workflows/doxygen.yml
- .github/workflows/sonar-cloud.yml
- Build/cmake_vs2022_clang_cross_platform_deterministic.bat
- Jolt/Math/Quat.inl
- Jolt/Physics/DeterminismLog.h
- PerformanceTest/ConvexVsMeshScene.h
- PerformanceTest/HighSpeedScene.h
- PerformanceTest/LargeMeshScene.h
- PerformanceTest/MaxBodiesScene.h
- PerformanceTest/PerformanceTest.cmake
- PerformanceTest/PerformanceTest.cpp
- PerformanceTest/PerformanceTestScene.h
- PerformanceTest/RagdollScene.h
- TestFramework/TestFramework.h
- TestFramework/Utils/AssetStream.cpp
- UnitTests/Core/JobSystemTest.cpp
- UnitTests/Math/QuatTests.cpp
- UnitTests/Physics/PhysicsStepListenerTests.cpp
- UnitTests/PhysicsTestContext.cpp
- UnitTests/PhysicsTestContext.h
- UnitTests/UnitTestFramework.cpp
- UnitTests/UnitTestFramework.h
- UnitTests/doctest.h
- sonar-project.properties

</details>



Testing and determinism in Jolt Physics provide multiple systems to validate physics simulation behavior, measure performance, and ensure consistent results across different platforms and configurations. The library includes tools for determinism validation, state recording/playback for debugging, performance benchmarking, and automated cross-platform testing.

## Overview

Jolt Physics implements several complementary systems for testing and validation:

1.  **Unit Test Infrastructure** - Integration with `doctest` for granular component testing across Windows, Linux, and Android [UnitTests/UnitTestFramework.cpp:26-36]().
2.  **Determinism Validation System** - Uses hash comparison and dual simulation execution to verify that simulation produces identical results across platforms [.github/workflows/determinism_check.yml:4-13]().
3.  **Performance Test Application** - Benchmarks physics performance and validates deterministic behavior through hash comparison across multiple scenes [PerformanceTest/PerformanceTest.cpp:106-127]().
4.  **Cross-Platform CI Workflow** - Automated testing using QEMU and native runners to ensure bit-identical results across x86, ARM, RISC-V, PowerPC, LoongArch, and WASM [.github/workflows/determinism_check.yml:144-315]().

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        PerformanceTest["PerformanceTest.cpp"]
        UnitTests["UnitTestFramework.cpp (doctest)"]
        CI["determinism_check.yml"]
    end
    
    subgraph "Execution Helpers"
        PTC["PhysicsTestContext.cpp"]
        Factory["Factory / RegisterTypes()"]
    end
    
    subgraph "Determinism Validation"
        QEMU["QEMU (Cross-Arch)"]
        SDE["Intel SDE (AVX512)"]
        HashVal["-validate_hash"]
        CPD["CROSS_PLATFORM_DETERMINISTIC"]
    end
    
    UnitTests --> PTC
    PTC --> Factory
    PerformanceTest --> HashVal
    CI --> UnitTests
    CI --> PerformanceTest
    CI --> QEMU
    CI --> SDE
    QEMU --> PerformanceTest
```
**Diagram: Testing and Determinism System Architecture**

Sources:
- [.github/workflows/determinism_check.yml:1-330]()
- [UnitTests/UnitTestFramework.cpp:182-219]()
- [PerformanceTest/PerformanceTest.cpp:72-213]()

## Unit Test Infrastructure

The unit test suite is built on the `doctest` framework, providing a lightweight but feature-rich environment for testing math, collision, and physics logic [UnitTests/doctest.h:5-14]().

### Cross-Platform Entry Points
The `UnitTestFramework.cpp` file serves as the unified entry point for multiple platforms:
- **Windows/Linux**: Standard `main` function initializes the `Factory`, registers types, and invokes `doctest::Context(argc, argv).run()` [UnitTests/UnitTestFramework.cpp:182-219]().
- **Android**: Uses `android_native_app_glue` to initialize the environment and pipe test results to `__android_log_write` [UnitTests/UnitTestFramework.cpp:223-238]().
- **Windows UWP**: Implements `IFrameworkView` to run tests and visually signal success (green) or failure (red) on the screen using `SpriteVisual` [UnitTests/UnitTestFramework.cpp:98-172]().

### PhysicsTestContext Helper
To simplify physics setup in tests, the `PhysicsTestContext` class automates the boilerplate of simulation initialization [UnitTests/PhysicsTestContext.cpp:17-30]().

| Function | Role |
| :--- | :--- |
| `PhysicsTestContext` | Initializes `PhysicsSystem`, `JobSystemThreadPool`, and `TempAllocatorImpl` [UnitTests/PhysicsTestContext.cpp:17-30](). |
| `CreateFloor` | Quickly adds a static `BoxShape` to act as a ground plane [UnitTests/PhysicsTestContext.cpp:49-60](). |
| `SimulateSingleStep` | Executes `PhysicsSystem::Update` and asserts that the `TempAllocator` is empty afterward [UnitTests/PhysicsTestContext.cpp:103-118](). |
| `PredictPosition` | Manually integrates a Symplectic Euler step to verify the engine's integration results [UnitTests/PhysicsTestContext.cpp:134-148](). |

Sources:
- [UnitTests/UnitTestFramework.cpp:182-219]()
- [UnitTests/PhysicsTestContext.cpp:17-132]()
- [UnitTests/PhysicsTestContext.h:1-112]()

## Determinism Check CI Workflow

Jolt Physics maintains strict bit-level determinism across different compilers and CPU architectures. This is validated via the `determinism_check.yml` GitHub Action [.github/workflows/determinism_check.yml:1-16]().

### Architecture and Compiler Matrix
The CI workflow validates that the same performance test scenes produce identical 64-bit hashes across:
- **Compilers**: Clang 18, GCC 14, MSVC (cl.exe) [.github/workflows/determinism_check.yml:16-21]().
- **Architectures**: x86 (32/64-bit), ARM64, ARM32, RISC-V (64-bit), PowerPC (64-bit), LoongArch (64-bit) [.github/workflows/determinism_check.yml:235-315]().
- **Instruction Sets**: AVX512 is validated using the Intel Software Development Emulator (SDE) [.github/workflows/determinism_check.yml:99-143]().

### Cross-Compilation with QEMU
For non-x86 architectures (RISC-V, LoongArch, etc.), the CI uses `qemu-user` (e.g., `qemu-riscv64-static`) to execute the compiled binaries on the Ubuntu runner [.github/workflows/determinism_check.yml:256-260]().

```mermaid
graph LR
    subgraph "CI Environment (Ubuntu)"
        Compiler["Cross-Compiler (e.g. riscv64-linux-gnu-g++)"]
        Binary["Target Binary (RISC-V)"]
        QEMU["qemu-riscv64-static"]
        HashVal["Expected Hash (determinism_check.yml)"]
    end
    
    Compiler -->|"Build with -DCROSS_PLATFORM_DETERMINISTIC=ON"| Binary
    Binary --> QEMU
    QEMU -->|"Run PerformanceTest -validate_hash"| ActualHash["Actual Hash"]
    ActualHash == HashVal --> Success["CI Pass"]
```
**Diagram: Cross-Platform Determinism Validation Flow**

### Predefined Validation Hashes
The workflow defines environment variables for expected hashes of specific scenes for both single and double precision:
- `CONVEX_VS_MESH_HASH`: `0x918f27cacae9752b` [.github/workflows/determinism_check.yml:4]()
- `RAGDOLL_HASH`: `0x58387d2b5664c5d7` [.github/workflows/determinism_check.yml:6]()
- `PYRAMID_HASH`: `0x74d0118836ac0892` [.github/workflows/determinism_check.yml:7]()
- `CHARACTER_VIRTUAL_HASH_DOUBLE`: `0xcc36f19c574647b7` [.github/workflows/determinism_check.yml:13]()

Sources:
- [.github/workflows/determinism_check.yml:1-330]()
- [PerformanceTest/PerformanceTest.cpp:185-191]()

## PerformanceTest Tool

The `PerformanceTest` application is a command-line tool used for benchmarking and determinism verification [PerformanceTest/PerformanceTest.cpp:72-73]().

### Command-Line Arguments
| Argument | Description |
| :--- | :--- |
| `-s=<Scene>` | Selects the scene: `Ragdoll`, `ConvexVsMesh`, `Pyramid`, `LargeMesh`, `CharacterVirtual`, `HighSpeed`, `MaxBodies` [PerformanceTest/PerformanceTest.cpp:107-133](). |
| `-i=<steps>` | Number of physics steps to simulate (default: 500) [PerformanceTest/PerformanceTest.cpp:134-138](). |
| `-q=<Quality>` | Sets motion quality: `Discrete` or `LinearCast` [PerformanceTest/PerformanceTest.cpp:139-151](). |
| `-t=<threads>` | Number of threads for the `JobSystemThreadPool` [PerformanceTest/PerformanceTest.cpp:152-161](). |
| `-validate_hash=<H>` | Compares the final state hash against `<H>` and returns 1 on mismatch [PerformanceTest/PerformanceTest.cpp:188-191](). |
| `-rs` / `-vs` | Record State / Validate State for determinism debugging [PerformanceTest/PerformanceTest.cpp:180-187](). |

### Performance Test Scenes
1.  **Ragdoll**: Simulates multiple ragdolls falling into piles. Tests articulated bodies and constraints [PerformanceTest/RagdollScene.h:21-25]().
2.  **ConvexVsMesh**: Thousands of convex shapes colliding with a complex static mesh [PerformanceTest/ConvexVsMeshScene.h:20-25]().
3.  **Pyramid**: A large stack of boxes to test solver stability and contact management [PerformanceTest/PyramidScene.h:17-20]().
4.  **CharacterVirtual**: Validates the `CharacterVirtual` subsystem with many characters navigating an environment [PerformanceTest/CharacterVirtualScene.h:21-25]().
5.  **HighSpeed**: Tests Continuous Collision Detection (CCD) and fast-moving objects [PerformanceTest/HighSpeedScene.h:19-22]().

Sources:
- [PerformanceTest/PerformanceTest.cpp:101-213]()
- [PerformanceTest/RagdollScene.h:21-141]()
- [PerformanceTest/ConvexVsMeshScene.h:20-122]()
- [PerformanceTest/MaxBodiesScene.h:16-81]()

## Determinism Debugging

When determinism fails, Jolt provides a `DeterminismLog` utility to find exactly where the simulation diverged [Jolt/Physics/DeterminismLog.h:21-22]().

- **JPH_ENABLE_DETERMINISM_LOG**: A macro that enables detailed logging of body positions, velocities, and contact points to `detlog.txt` [Jolt/Physics/DeterminismLog.h:7-8]().
- **Operator Overloads**: The log supports standard physics types including `Vec3`, `Quat`, `Mat44`, and `BodyID` [Jolt/Physics/DeterminismLog.h:60-154]().
- **Binary Format**: The file is opened in binary mode to prevent line-ending differences between Windows and Unix from affecting diffs [Jolt/Physics/DeterminismLog.h:50]().

Sources:
- [Jolt/Physics/DeterminismLog.h:1-182]()
- [PerformanceTest/PerformanceTest.cpp:15-16]()

## Running Tests

### Unit Tests
To run unit tests locally:
1.  Build the `UnitTests` target using CMake with `DTARGET_UNIT_TESTS=ON`.
2.  Execute the resulting binary. It will output the instruction sets used (e.g., SSE, AVX) [UnitTests/UnitTestFramework.cpp:185-186]().
3.  Standard `doctest` arguments can be passed to filter tests or change output format [UnitTests/UnitTestFramework.cpp:210]().

### Performance and Determinism
To verify determinism locally after a code change:
```bash
./PerformanceTest -s=Pyramid -q=LinearCast -t=max -validate_hash=0x74d0118836ac0892
```
This command will simulate 500 steps of the Pyramid scene using all available CPU cores and verify the resulting 64-bit state hash against the known good value [PerformanceTest/PerformanceTest.cpp:197-211]().

Sources:
- [PerformanceTest/PerformanceTest.cpp:197-211]()
- [.github/workflows/determinism_check.yml:39-56]()
- [.github/workflows/build.yml:60-71]()

---

# Page: Building and Configuration

# Building and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/determinism_check.yml
- .github/workflows/doxygen.yml
- .github/workflows/sonar-cloud.yml
- Build/CMakeLists.txt
- Docs/APIChanges.md
- Docs/ReleaseNotes.md
- Jolt/Core/Core.h
- Jolt/Jolt.cmake
- UnitTests/UnitTests.cmake
- sonar-project.properties

</details>



This document covers the build system, configuration options, and platform support for Jolt Physics. It explains how to configure the CMake build, select feature flags, target specific platforms and instruction sets, and understand the CI/CD validation infrastructure.

For practical build instructions on specific platforms, see the detailed guide at [Build/README.md:1-247](). For information about integrating Jolt into your application, see [Setup and Initialization](#4.1).

---

## Build System Overview

Jolt Physics uses CMake as its build system, with the main configuration file located at [Build/CMakeLists.txt:1-476](). The build system supports multiple platforms, compilers, and architectures, with extensive configuration options to tailor the library to specific use cases.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Build_Configuration_Entry"
        CMakeLists["CMakeLists.txt<br/>Build/CMakeLists.txt"]
        JoltCMake["Jolt.cmake<br/>Jolt/Jolt.cmake"]
        Options["CMake Options<br/>-DDOUBLE_PRECISION, etc."]
    end
    
    subgraph "Preprocessor_Configuration"
        CoreH["Core.h<br/>Version & Feature Detection"]
        VersionID["JPH_VERSION_ID<br/>Major.Minor.Patch + 11 bits"]
        Defines["Preprocessor Defines<br/>JPH_DOUBLE_PRECISION<br/>JPH_USE_SSE4_1, etc."]
    end
    
    subgraph "Compilation_Units"
        PhysicsSrc["Physics Source Files<br/>~500 .cpp files"]
        TestSrc["Test Applications<br/>UnitTests, Samples, etc."]
    end
    
    subgraph "Library_Output"
        StaticLib["Static Library<br/>libJolt.a / Jolt.lib"]
        SharedLib["Shared Library<br/>libJolt.so / Jolt.dll"]
    end
    
    subgraph "Optional_Compute_Shaders"
        HLSL["HLSL Shaders<br/>Jolt/Compute/*.hlsl"]
        DX12Bin["DirectX 12<br/>dxc / fxc"]
        VulkanBin["Vulkan SPIR-V<br/>dxc + spirv-cross"]
        MetalBin["Metal<br/>spirv-cross + xcrun"]
    end
    
    CMakeLists --> JoltCMake
    Options --> CMakeLists
    CMakeLists --> CoreH
    CoreH --> VersionID
    CoreH --> Defines
    JoltCMake --> PhysicsSrc
    CMakeLists --> TestSrc
    
    PhysicsSrc --> StaticLib
    PhysicsSrc --> SharedLib
    
    CMakeLists --> HLSL
    HLSL --> DX12Bin
    HLSL --> VulkanBin
    HLSL --> MetalBin
    
    DX12Bin -.embedded.-> StaticLib
    VulkanBin -.embedded.-> StaticLib
    MetalBin -.embedded.-> StaticLib
```

Sources: [Build/CMakeLists.txt:1-476](), [Jolt/Jolt.cmake:1-633](), [Jolt/Core/Core.h:1-71]()

---

## Feature Flags and Configuration Options

The build system exposes numerous CMake options to control library features, optimizations, and behavior. These options are defined in [Build/CMakeLists.txt:5-131]() and control preprocessor definitions in [Jolt/Core/Core.h:13-68]().

### Core Configuration Options

| CMake Option | Default | Description | Define |
|--------------|---------|-------------|--------|
| `USE_ASSERTS` | `OFF` | Enable runtime assertions (on by default in Debug) | `JPH_ENABLE_ASSERTS` |
| `DOUBLE_PRECISION` | `OFF` | Use doubles for positions instead of floats | `JPH_DOUBLE_PRECISION` |
| `CROSS_PLATFORM_DETERMINISTIC` | `OFF` | Enable cross-platform deterministic behavior | `JPH_CROSS_PLATFORM_DETERMINISTIC` |
| `FLOATING_POINT_EXCEPTIONS_ENABLED` | `ON` | Enable FP exceptions for debugging (MSVC only) | `JPH_FLOATING_POINT_EXCEPTIONS_ENABLED` |
| `JPH_BUILD_SHARED_LIBS` | `OFF` | Build as shared library instead of static | `JPH_BUILD_SHARED_LIBS` |
| `INTERPROCEDURAL_OPTIMIZATION` | `ON` | Enable link-time optimizations | - |

Sources: [Build/CMakeLists.txt:5-40](), [Docs/ReleaseNotes.md:22]()

### Debug and Profiling Options

| CMake Option | Default | Description | Define |
|--------------|---------|-------------|--------|
| `GENERATE_DEBUG_SYMBOLS` | `ON` | Generate debug symbols | - |
| `JPH_DEBUG_SYMBOL_FORMAT` | `""` | Symbol format (e.g., `source-map` for WASM) | - |
| `DEBUG_RENDERER_IN_DEBUG_AND_RELEASE` | `ON` | Enable debug renderer in non-Distribution builds | `JPH_DEBUG_RENDERER` |
| `DEBUG_RENDERER_IN_DISTRIBUTION` | `OFF` | Enable debug renderer in all builds | `JPH_DEBUG_RENDERER` |
| `PROFILER_IN_DEBUG_AND_RELEASE` | `ON` | Enable profiler in non-Distribution builds | `JPH_PROFILE_ENABLED` |
| `PROFILER_IN_DISTRIBUTION` | `OFF` | Enable profiler in all builds | `JPH_PROFILE_ENABLED` |
| `JPH_USE_EXTERNAL_PROFILE` | `OFF` | Forward profiling to external system | `JPH_EXTERNAL_PROFILE` |

Sources: [Build/CMakeLists.txt:11-101]()

### Memory and Data Structure Options

| CMake Option | Default | Description | Define |
|--------------|---------|-------------|--------|
| `DISABLE_CUSTOM_ALLOCATOR` | `OFF` | Force use of malloc/free | `JPH_DISABLE_CUSTOM_ALLOCATOR` |
| `USE_STD_VECTOR` | `OFF` | Use std::vector instead of Array class | `JPH_USE_STD_VECTOR` |
| `ENABLE_OBJECT_STREAM` | `ON` | Compile ObjectStream serialization | `JPH_OBJECT_STREAM` |
| `OBJECT_LAYER_BITS` | `16` | Number of bits in ObjectLayer (16 or 32) | `JPH_OBJECT_LAYER_BITS` |

Sources: [Build/CMakeLists.txt:50-110]()

### Compute Shader Options

The v5.6.0 release introduced cross-platform GPU compute shader support. These can be toggled via CMake flags at [Build/CMakeLists.txt:121-131]().

| CMake Option | Default | Description |
|--------------|---------|-------------|
| `JPH_USE_DX12` | `ON` | Build DirectX 12 compute support |
| `JPH_USE_VK` | `ON` | Build Vulkan compute support |
| `JPH_USE_MTL` | `ON` | Build Metal compute support |
| `JPH_USE_CPU_COMPUTE`| `ON` | Build CPU fallback for compute shaders |

Sources: [Docs/ReleaseNotes.md:9](), [Build/CMakeLists.txt:121-131]()

---

## Version and Feature Encoding

Jolt encodes its version and compilation features into a single 64-bit identifier `JPH_VERSION_ID` defined at [Jolt/Core/Core.h:71](). This identifier is used to detect mismatches between the compiled library and client code.

**Version ID Structure**

```mermaid
graph LR
    subgraph "JPH_VERSION_ID_Bit_Layout"
        Bits63_24["Bits 63-24<br/>11 Feature Bits"]
        Bits23_16["Bits 23-16<br/>Major Version"]
        Bits15_8["Bits 15-8<br/>Minor Version"]
        Bits7_0["Bits 7-0<br/>Patch Version"]
    end
    
    Bits63_24 --> Features
    Bits23_16 --> Version
    Bits15_8 --> Version
    Bits7_0 --> Version
    
    subgraph Features["Feature_Flags_(11_bits)"]
        F1["Bit 1: DOUBLE_PRECISION"]
        F2["Bit 2: CROSS_PLATFORM_DETERMINISTIC"]
        F3["Bit 3: FLOATING_POINT_EXCEPTIONS"]
        F4["Bit 4: PROFILE_ENABLED"]
        F5["Bit 5: EXTERNAL_PROFILE"]
        F6["Bit 6: DEBUG_RENDERER"]
        F7["Bit 7: DISABLE_TEMP_ALLOCATOR"]
        F8["Bit 8: DISABLE_CUSTOM_ALLOCATOR"]
        F9["Bit 9: OBJECT_LAYER_BITS=32"]
        F10["Bit 10: ENABLE_ASSERTS"]
        F11["Bit 11: OBJECT_STREAM"]
    end
    
    subgraph Version["Version_Numbers"]
        Major["JPH_VERSION_MAJOR<br/>Currently: 5"]
        Minor["JPH_VERSION_MINOR<br/>Currently: 6"]
        Patch["JPH_VERSION_PATCH<br/>Currently: 1"]
    end
```

Sources: [Jolt/Core/Core.h:7-71]()

---

## Platform and Compiler Support

Jolt Physics supports a wide range of platforms, compilers, and CPU architectures. Platform detection occurs at [Jolt/Core/Core.h:73-118]().

**Supported Platform Matrix**

```mermaid
graph TB
    subgraph Platforms["Platforms"]
        Windows["Windows 10+<br/>JPH_PLATFORM_WINDOWS"]
        Linux["Linux<br/>JPH_PLATFORM_LINUX"]
        macOS["macOS<br/>JPH_PLATFORM_MACOS"]
        iOS["iOS<br/>JPH_PLATFORM_IOS"]
        Android["Android<br/>JPH_PLATFORM_ANDROID"]
        BSD["BSD Variants<br/>JPH_PLATFORM_BSD"]
        WASM["WebAssembly<br/>JPH_PLATFORM_WASM"]
    end
    
    subgraph Compilers["Compilers"]
        MSVC["MSVC<br/>JPH_COMPILER_MSVC"]
        Clang["Clang<br/>JPH_COMPILER_CLANG"]
        GCC["GCC<br/>JPH_COMPILER_GCC"]
        MinGW["MinGW<br/>JPH_COMPILER_MINGW"]
    end
    
    subgraph Architectures["CPU_Architectures"]
        X86["x86/x64<br/>JPH_CPU_X86"]
        ARM["ARM 32/64<br/>JPH_CPU_ARM"]
        RISCV["RISC-V<br/>JPH_CPU_RISCV"]
        PPC["PowerPC<br/>JPH_CPU_PPC"]
        LA["LoongArch<br/>JPH_CPU_LOONGARCH"]
        WASM_ARCH["WebAssembly<br/>JPH_CPU_WASM"]
    end
    
    Windows --> MSVC
    Linux --> Clang
    macOS --> Clang
    Android --> Clang
    WASM --> Clang
    
    MSVC --> X86
    Clang --> X86
    Clang --> ARM
    Clang --> RISCV
    GCC --> LA
    GCC --> PPC
```

### CPU Architecture and SIMD

Jolt detects enabled instruction sets at [Jolt/Core/Core.h:119-246]():

- **x86/x64**: Supports SSE2 through AVX-512.
- **ARM**: Supports NEON on 32-bit and 64-bit.
- **RISC-V**: Supports RVV (RISC-V Vector) extension [Jolt/Core/Core.h:201]().
- **WASM**: Supports WASM SIMD (emulated via SSE defines) [Jolt/Core/Core.h:213-217]().

Sources: [Jolt/Core/Core.h:73-246](), [Docs/ReleaseNotes.md:21]()

---

## CI/CD and Validation Infrastructure

Jolt uses GitHub Actions for continuous integration across multiple platforms and configurations.

### Key Workflows

- **build.yml**: Executes matrix builds for Linux, Windows, macOS, Android, iOS, and WASM [.github/workflows/build.yml:1-21]().
- **determinism_check.yml**: Ensures cross-platform hash validation. It compares simulation hashes across architectures like x64, ARM64, RISC-V, and WASM [.github/workflows/determinism_check.yml:1-22]().
- **sonar-cloud.yml**: Performs static analysis and code coverage reporting using SonarCloud [.github/workflows/sonar-cloud.yml:1-15]().
- **doxygen.yml**: Automatically builds and deploys API documentation [.github/workflows/doxygen.yml:1-7]().

### Determinism Validation

The `determinism_check.yml` workflow validates simulation hashes for scenarios like `ConvexVsMesh`, `Pyramid`, and `Ragdoll` against hardcoded values to ensure identical behavior across different compilers and CPUs [.github/workflows/determinism_check.yml:4-13]().

---

## Detailed Build Configuration

For deep technical details on specific configuration areas, refer to the child pages:

- **[Build System and Feature Flags](#6.1)**: Details on CMake structure, all feature flags, and `Core.h` preprocessor macros.
- **[Platform Support and CI/CD](#6.2)**: Comprehensive list of supported compilers, platform detection logic, and GitHub Actions workflow details.

---

# Page: Build System and Feature Flags

# Build System and Feature Flags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- Build/.gitignore
- Build/CMakeLists.txt
- Build/cmake_linux_clang_gcc.sh
- Build/cmake_linux_mingw.sh
- Build/cmake_ninja.sh
- Build/cmake_vs2022_cl.bat
- Build/cmake_vs2022_cl_32bit.bat
- Build/cmake_vs2022_cl_arm.bat
- Build/cmake_vs2026_cl_arm_ec.bat
- Build/cmake_vs2026_cl_cross_platform_deterministic.bat
- Build/cmake_vs2026_cl_double_cross_platform_deterministic.bat
- Build/cmake_vs2026_cl_no_object_stream.bat
- Build/cmake_vs2026_clang.bat
- Build/cmake_vs2026_clang_cross_platform_deterministic.bat
- Build/cmake_vs2026_clang_double.bat
- Build/cmake_windows_mingw.sh
- Docs/APIChanges.md
- Docs/ReleaseNotes.md
- Jolt/Core/Core.h
- Jolt/Jolt.cmake
- UnitTests/UnitTests.cmake

</details>



## Purpose and Scope

This document explains Jolt Physics' CMake-based build system, feature flag configuration, and version encoding mechanism. It covers how to configure builds for different platforms, enable/disable library features through CMake options, and how these configurations are validated.

## CMake File Structure

The build system is split across three primary CMake files:

| File | Role |
|------|------|
| `Build/CMakeLists.txt` | Top-level project file. Declares all CMake options, compiler flag setup, build configurations, and target selection [Build/CMakeLists.txt:1-476](). |
| `Jolt/Jolt.cmake` | Defines the `Jolt` library target: collects all source files, sets C++17 standard, applies compile definitions, and handles GPU compute shader compilation [Jolt/Jolt.cmake:1-122](). |
| `Samples/Samples.cmake` | Defines the `Samples` application target. Included conditionally when `TARGET_SAMPLES=ON` and a graphics SDK is available. |

**CMake File Dependency Diagram**

```mermaid
graph TD
    A["Build/CMakeLists.txt"] -->|"include"| B["Jolt/Jolt.cmake"]
    A -->|"include (TARGET_UNIT_TESTS)"| C["UnitTests/UnitTests.cmake"]
    A -->|"include (TARGET_HELLO_WORLD)"| D["HelloWorld/HelloWorld.cmake"]
    A -->|"include (TARGET_PERFORMANCE_TEST)"| E["PerformanceTest/PerformanceTest.cmake"]
    A -->|"include (TARGET_SAMPLES + SDK)"| F["Samples/Samples.cmake"]
    A -->|"include (TARGET_SAMPLES or TARGET_VIEWER)"| G["TestFramework/TestFramework.cmake"]
    A -->|"include (TARGET_VIEWER + SDK)"| H["JoltViewer/JoltViewer.cmake"]
    B -->|"adds library target"| I["Jolt (library)"]
    C --> I
    D --> I
    E --> I
    F --> I
    H --> I
```

Sources: [Build/CMakeLists.txt:319-477](), [Jolt/Jolt.cmake:1-122](), [UnitTests/UnitTests.cmake:1-101]()

## CMake Configuration Overview

Jolt Physics uses CMake 3.20+ as its build system, configured through `Build/CMakeLists.txt`. The build system provides extensive customization through options that control library features, optimization levels, and platform-specific behavior.

### Build Configuration Types

```mermaid
graph TB
    ["Build/CMakeLists.txt"] --> Debug["Debug<br/>Assertions: ON<br/>Optimizations: OFF"]
    ["Build/CMakeLists.txt"] --> Release["Release<br/>Assertions: OFF<br/>Optimizations: ON<br/>Debug Renderer: ON"]
    ["Build/CMakeLists.txt"] --> Distribution["Distribution<br/>Assertions: OFF<br/>Optimizations: ON<br/>Debug Renderer: OFF"]
    
    subgraph "Clang-Only Sanitizers"
        ReleaseASAN["ReleaseASAN<br/>Address Sanitizer"]
        ReleaseUBSAN["ReleaseUBSAN<br/>Undefined Behavior"]
        ReleaseTSAN["ReleaseTSAN<br/>Thread Sanitizer"]
    end
```

Sources: [Build/CMakeLists.txt:134-143]()

### Core CMake Options

The following table maps CMake configuration options to their preprocessor defines and default values:

| CMake Option | Preprocessor Define | Default | Description |
|--------------|-------------------|---------|-------------|
| `USE_ASSERTS` | `JPH_ENABLE_ASSERTS` | OFF | Enable asserts in non-Debug builds [Build/CMakeLists.txt:6]() |
| `DOUBLE_PRECISION` | `JPH_DOUBLE_PRECISION` | OFF | Use 64-bit doubles for positions [Build/CMakeLists.txt:9]() |
| `CROSS_PLATFORM_DETERMINISTIC` | `JPH_CROSS_PLATFORM_DETERMINISTIC` | OFF | Ensure cross-platform determinism [Build/CMakeLists.txt:21]() |
| `FLOATING_POINT_EXCEPTIONS_ENABLED` | `JPH_FLOATING_POINT_EXCEPTIONS_ENABLED` | ON | Enable FP exception detection [Build/CMakeLists.txt:40]() |
| `CPP_EXCEPTIONS_ENABLED` | N/A | OFF | Enable C++ exception handling [Build/CMakeLists.txt:44]() |
| `CPP_RTTI_ENABLED` | N/A | OFF | Enable C++ RTTI [Build/CMakeLists.txt:48]() |
| `OBJECT_LAYER_BITS` | `JPH_OBJECT_LAYER_BITS` | 16 | Bits for ObjectLayer (16 or 32) [Build/CMakeLists.txt:51]() |
| `JPH_BUILD_SHARED_LIBS` | `JPH_SHARED_LIBRARY` | OFF | Build as shared library [Build/CMakeLists.txt:30]() |
| `ENABLE_OBJECT_STREAM` | `JPH_OBJECT_STREAM` | ON | Include serialization support [Build/CMakeLists.txt:110]() |
| `DISABLE_CUSTOM_ALLOCATOR` | `JPH_DISABLE_CUSTOM_ALLOCATOR` | OFF | Use malloc/free instead of custom allocator [Build/CMakeLists.txt:104]() |
| `USE_STD_VECTOR` | `JPH_USE_STD_VECTOR` | OFF | Use std::vector instead of Array [Build/CMakeLists.txt:107]() |
| `DEBUG_RENDERER_IN_DEBUG_AND_RELEASE` | `JPH_DEBUG_RENDERER` | ON | Enable debug renderer in Debug/Release [Build/CMakeLists.txt:85]() |
| `PROFILER_IN_DEBUG_AND_RELEASE` | `JPH_PROFILE_ENABLED` | ON | Enable profiler in Debug/Release [Build/CMakeLists.txt:92]() |
| `JPH_USE_EXTERNAL_PROFILE` | `JPH_EXTERNAL_PROFILE` | OFF | Use external profiler hooks [Build/CMakeLists.txt:101]() |

Sources: [Build/CMakeLists.txt:5-113](), [Jolt/Core/Core.h:12-68]()

### Instruction Set Options

Jolt provides fine-grained control over CPU instruction set usage, primarily for X86/X64 targets:

- `USE_SSE4_1`, `USE_SSE4_2`, `USE_AVX`, `USE_AVX2` (Default: ON) [Build/CMakeLists.txt:54-57]()
- `USE_AVX512` (Default: OFF) [Build/CMakeLists.txt:58]()
- `USE_LZCNT`, `USE_TZCNT`, `USE_F16C`, `USE_FMADD` (Default: ON) [Build/CMakeLists.txt:59-62]()
- `USE_WASM_SIMD` (Default: OFF) [Build/CMakeLists.txt:66]()

Sources: [Build/CMakeLists.txt:53-70](), [Jolt/Core/Core.h:145-182]()

## Version ID Encoding System

Jolt encodes the library version and 11 feature flags into a single identifier (`JPH_VERSION_ID`) for runtime compatibility checking.

### Version ID Structure

The version is defined by three major components in `Core.h`:
- `JPH_VERSION_MAJOR` (5) [Jolt/Core/Core.h:8]()
- `JPH_VERSION_MINOR` (6) [Jolt/Core/Core.h:9]()
- `JPH_VERSION_PATCH` (1) [Jolt/Core/Core.h:10]()

**Encoding Formula:**
```cpp
#define JPH_VERSION_ID ((JPH_VERSION_FEATURES << 24) | (JPH_VERSION_MAJOR << 16) | (JPH_VERSION_MINOR << 8) | JPH_VERSION_PATCH)
```
[Jolt/Core/Core.h:71]()

### Feature Bit Mapping

The `JPH_VERSION_FEATURES` bitmask [Jolt/Core/Core.h:68]() encodes 11 critical feature bits:

| Bit Position | Feature Macro | CMake Option |
|--------------|---------------|--------------|
| 0 | `JPH_VERSION_FEATURE_BIT_1` | `DOUBLE_PRECISION` [Jolt/Core/Core.h:14]() |
| 1 | `JPH_VERSION_FEATURE_BIT_2` | `CROSS_PLATFORM_DETERMINISTIC` [Jolt/Core/Core.h:19]() |
| 2 | `JPH_VERSION_FEATURE_BIT_3` | `JPH_FLOATING_POINT_EXCEPTIONS_ENABLED` [Jolt/Core/Core.h:24]() |
| 3 | `JPH_VERSION_FEATURE_BIT_4` | `JPH_PROFILE_ENABLED` [Jolt/Core/Core.h:29]() |
| 4 | `JPH_VERSION_FEATURE_BIT_5` | `JPH_EXTERNAL_PROFILE` [Jolt/Core/Core.h:34]() |
| 5 | `JPH_VERSION_FEATURE_BIT_6` | `JPH_DEBUG_RENDERER` [Jolt/Core/Core.h:39]() |
| 6 | `JPH_VERSION_FEATURE_BIT_7` | `JPH_DISABLE_TEMP_ALLOCATOR` [Jolt/Core/Core.h:44]() |
| 7 | `JPH_VERSION_FEATURE_BIT_8` | `JPH_DISABLE_CUSTOM_ALLOCATOR` [Jolt/Core/Core.h:49]() |
| 8 | `JPH_VERSION_FEATURE_BIT_9` | `JPH_OBJECT_LAYER_BITS == 32` [Jolt/Core/Core.h:54]() |
| 9 | `JPH_VERSION_FEATURE_BIT_10` | `JPH_ENABLE_ASSERTS` [Jolt/Core/Core.h:59]() |
| 10 | `JPH_VERSION_FEATURE_BIT_11` | `JPH_OBJECT_STREAM` [Jolt/Core/Core.h:64]() |

Sources: [Jolt/Core/Core.h:7-71]()

## Platform and Compiler Detection

Jolt automatically detects platforms and CPU architectures in `Core.h` to configure appropriate compilation settings:

| Macro | Detection Condition |
|-------|---------------------|
| `JPH_PLATFORM_WINDOWS` | `_WIN32` or `_WIN64` [Jolt/Core/Core.h:81]() |
| `JPH_PLATFORM_LINUX` | `__linux__` [Jolt/Core/Core.h:85]() |
| `JPH_PLATFORM_ANDROID` | `__ANDROID__` [Jolt/Core/Core.h:83]() |
| `JPH_PLATFORM_MACOS` | `__APPLE__` and `!TARGET_OS_IPHONE` [Jolt/Core/Core.h:91]() |
| `JPH_PLATFORM_WASM` | `__EMSCRIPTEN__` [Jolt/Core/Core.h:96]() |
| `JPH_COMPILER_MSVC` | `_MSC_VER` [Jolt/Core/Core.h:112]() |
| `JPH_COMPILER_CLANG` | `__clang__` [Jolt/Core/Core.h:108]() |

Sources: [Jolt/Core/Core.h:73-118]()

### CPU Architecture Configuration

The engine detects architectures like `JPH_CPU_X86`, `JPH_CPU_ARM`, `JPH_CPU_RISCV`, and `JPH_CPU_WASM` [Jolt/Core/Core.h:120-200]().
- **Alignment:** `JPH_VECTOR_ALIGNMENT` is typically 16 bytes for SIMD types, while `JPH_DVECTOR_ALIGNMENT` (for double precision) is 32 bytes [Jolt/Core/Core.h:126-127]().
- **RISC-V:** Supports `JPH_USE_RVV` for the RISC-V Vector extension [Jolt/Core/Core.h:201-202]().

Sources: [Jolt/Core/Core.h:119-246]()

## Compute Shader Support

Jolt supports GPU compute shaders via abstract interfaces implemented for specific APIs.

### Compute Interface Flags

These can be toggled via CMake:
- `JPH_USE_DX12`: Enable DirectX 12 compute [Build/CMakeLists.txt:122]().
- `JPH_USE_VK`: Enable Vulkan compute [Build/CMakeLists.txt:128]().
- `JPH_USE_MTL`: Enable Metal compute [Build/CMakeLists.txt:131]().
- `JPH_USE_CPU_COMPUTE`: Fallback CPU implementation [Docs/ReleaseNotes.md:9]().

### Compute System Entity Map

```mermaid
graph LR
    subgraph "Code Entities"
        CS["ComputeSystem.h"]
        CQ["ComputeQueue.h"]
        CB["ComputeBuffer.h"]
        CSH["ComputeShader.h"]
    end
    
    subgraph "Feature Flags"
        DX12["JPH_USE_DX12"]
        VK["JPH_USE_VK"]
        MTL["JPH_USE_MTL"]
    end
    
    DX12 --> CS
    VK --> CS
    MTL --> CS
    CS --> CQ
    CQ --> CSH
    CSH --> CB
```

Sources: [Jolt/Jolt.cmake:17-21](), [Docs/ReleaseNotes.md:9](), [Build/CMakeLists.txt:121-134]()

## Determinism and Precision

### Double Precision
When `DOUBLE_PRECISION` is `ON`, the engine defines `JPH_DOUBLE_PRECISION` [Build/CMakeLists.txt:9](). This changes the underlying storage of positions to 64-bit doubles via the `DVec3` class [Jolt/Math/DVec3.h:13-14](). `DVec3` maintains alignment using `JPH_DVECTOR_ALIGNMENT` [Jolt/Math/DVec3.h:13]().

### Cross-Platform Determinism
When `CROSS_PLATFORM_DETERMINISTIC` is `ON`, the engine defines `JPH_CROSS_PLATFORM_DETERMINISTIC` [Build/CMakeLists.txt:21](). This flag:
- Disables Fused Multiply-Add (`JPH_USE_FMADD`) to avoid inconsistent rounding across CPUs [Jolt/Core/Core.h:175-187]().
- Affects floating point control word management.

Sources: [Build/CMakeLists.txt:20-22](), [Jolt/Math/DVec3.h:1-180](), [Jolt/Core/Core.h:18-22]()

## Profiling and Debugging

### Profiler
The profiler is controlled by `JPH_PROFILE_ENABLED`. If `JPH_EXTERNAL_PROFILE` is set, the engine provides hooks for an external profiler via `ProfileStartMeasurement` and `ProfileEndMeasurement` [Build/CMakeLists.txt:98-101]().
- `Profiler.cpp` manages the implementation of the profiling hooks [Jolt/Core/Profiler.cpp:1-205]().

### Debug Renderer
Enabled via `JPH_DEBUG_RENDERER` [Jolt/Core/Core.h:38](). It allows the engine to emit debug primitives (lines, triangles, text) during simulation for visualization in the Samples app or custom integrations.

Sources: [Jolt/Core/Profiler.h:1-186](), [Jolt/Core/Profiler.cpp:1-205](), [Jolt/Core/Core.h:28-42]()

## Versioning Summary

| Macro | Value | File Reference |
|-------|-------|----------------|
| `JPH_VERSION_MAJOR` | 5 | [Jolt/Core/Core.h:8]() |
| `JPH_VERSION_MINOR` | 6 | [Jolt/Core/Core.h:9]() |
| `JPH_VERSION_PATCH` | 1 | [Jolt/Core/Core.h:10]() |

The `JPH_VERSION_ID` combines these values with feature bits to provide a unique identifier for the library build [Jolt/Core/Core.h:71]().

Sources: [Jolt/Core/Core.h:7-11]()

---

# Page: Platform Support and CI/CD

# Platform Support and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .editorconfig
- .github/workflows/build.yml
- .github/workflows/determinism_check.yml
- .github/workflows/doxygen.yml
- .github/workflows/sonar-cloud.yml
- Build/Android/PerformanceTest/build.gradle
- Build/Android/UnitTests/build.gradle
- Build/Android/UnitTests/src/main/AndroidManifest.xml
- Build/Android/build.gradle
- Build/Android/gradle.properties
- Build/Android/gradle/gradle-daemon-jvm.properties
- Build/Android/gradle/wrapper/gradle-wrapper.jar
- Build/Android/gradle/wrapper/gradle-wrapper.properties
- Build/Android/gradlew
- Build/Android/gradlew.bat
- Build/cmake_linux_clang_gcc.sh
- Build/cmake_linux_mingw.sh
- Build/cmake_vs2022_cl.bat
- Build/cmake_vs2022_cl_32bit.bat
- Build/cmake_vs2022_cl_arm.bat
- Build/cmake_windows_mingw.sh
- sonar-project.properties

</details>



This page documents the platforms, compilers, CPU instruction sets, and CI/CD infrastructure that validate JoltPhysics across multiple configurations. It details the GitHub Actions workflows and the helper scripts used to maintain cross-platform determinism and code quality.

## Supported Platforms

JoltPhysics supports a wide range of platforms and CPU architectures through compile-time platform detection and configuration.

### Platform and Architecture Matrix

```mermaid
graph TB
    subgraph "Desktop Platforms"
        Windows["Windows<br/>x86-64, x86-32, ARM64, ARM32"]
        Linux["Linux<br/>x86-64, x86-32, ARM64, ARM32"]
        MacOS["macOS<br/>x86-64, ARM64"]
        BSD["BSD<br/>FreeBSD, OpenBSD, NetBSD"]
    end
    
    subgraph "Mobile Platforms"
        Android["Android<br/>ARM64, ARM32, x86-64, x86-32"]
        iOS["iOS<br/>ARM64"]
    end
    
    subgraph "Web Platform"
        WASM["WebAssembly<br/>wasm32, wasm64"]
    end
    
    subgraph "Exotic Architectures"
        RISCV["RISC-V<br/>64-bit"]
        PPC["PowerPC<br/>64-bit Little Endian"]
        LoongArch["LoongArch<br/>64-bit"]
    end
    
    subgraph "Compiler Support"
        MSVC["MSVC<br/>Visual Studio 2022+"]
        Clang["Clang<br/>14+"]
        GCC["GCC<br/>14+"]
        MinGW["MinGW<br/>GCC-based"]
        AppleClang["Apple Clang<br/>Xcode"]
    end
```

**Sources:** [.github/workflows/build.yml:18-19](), [.github/workflows/determinism_check.yml:14-21]()

### Compiler Support

JoltPhysics supports multiple compiler toolchains with version requirements:

| Compiler | Minimum Version | Platforms | CI Tested |
|----------|----------------|-----------|-----------|
| MSVC (CL) | Visual Studio 2022 | Windows | Yes |
| Clang | 14+ | Linux, macOS, cross-compile | Yes (18) |
| GCC | 11+ | Linux, MinGW, cross-compile | Yes (14) |
| MinGW GCC | 11+ | Windows (MSYS2) | Yes |
| Emscripten | 3.1.0+ | WebAssembly | Yes (5.0.6) |

**Sources:** [.github/workflows/build.yml:16-19](), [.github/workflows/determinism_check.yml:14-21]()

## CI/CD Pipeline Architecture

JoltPhysics uses GitHub Actions with four primary workflow files for different validation purposes:

```mermaid
graph TB
    PushPR["Git Push / Pull Request"]
    
    PushPR --> BuildWorkflow["build.yml<br/>Matrix Builds"]
    PushPR --> DeterminismWorkflow["determinism_check.yml<br/>Hash Validation"]
    PushPR --> SonarWorkflow["sonar-cloud.yml<br/>Static Analysis"]
    PushPR --> DoxygenWorkflow["doxygen.yml<br/>API Docs"]
    
    BuildWorkflow --> BuildMatrix["Build Matrix<br/>Debug/Release/Distribution<br/>Single/Double Precision"]
    DeterminismWorkflow --> CrossPlatform["Cross-Platform Check<br/>x64, ARM, RISC-V, PPC,<br/>LoongArch, WASM"]
    SonarWorkflow --> SonarGate["SONAR_TOKEN Gate<br/>Code Coverage"]
    DoxygenWorkflow --> GHPages["GitHub Pages<br/>Deployment"]
```

**Sources:** [.github/workflows/build.yml:1-21](), [.github/workflows/determinism_check.yml:1-35](), [.github/workflows/sonar-cloud.yml:1-14](), [.github/workflows/doxygen.yml:1-6]()

### 1. Build Workflow (`build.yml`)
The `build.yml` workflow executes a large matrix of builds to ensure compilation and unit test success across standard configurations. It tests:
- **Linux**: Clang and GCC with `Debug`, `Release`, and `Distribution` types [.github/workflows/build.yml:22-28]().
- **Sanitizers**: `ReleaseASAN`, `ReleaseUBSAN`, and `ReleaseTSAN` to catch memory and threading bugs [.github/workflows/build.yml:51]().
- **Architectures**: 32-bit Linux [.github/workflows/build.yml:95-97](), Windows x64/x86/ARM64, macOS, iOS, and Android.
- **Features**: Double precision (`-DDOUBLE_PRECISION=${{matrix.double_precision}}`) [.github/workflows/build.yml:38]() and Shared Library (`-DBUILD_SHARED_LIBS=YES`) [.github/workflows/build.yml:88]().

### 2. Determinism Check (`determinism_check.yml`)
This workflow ensures that the physics simulation produces bit-exact results across different CPUs and compilers. It uses the `PerformanceTest` tool with specific scene hashes.

**Implementation Logic:**
1. Build Jolt with `-DCROSS_PLATFORM_DETERMINISTIC=ON` [.github/workflows/determinism_check.yml:46]().
2. Execute `PerformanceTest` for specific scenarios using the `-validate_hash` flag [.github/workflows/determinism_check.yml:54]().
3. Validate the resulting 64-bit state hash against hardcoded environment variables [.github/workflows/determinism_check.yml:4-13]().

| Scenario | Hash Variable | Hash Value (Single Precision) |
|----------|---------------|-------------------------------|
| Convex vs Mesh | `CONVEX_VS_MESH_HASH` | `0x918f27cacae9752b` |
| Ragdoll | `RAGDOLL_HASH` | `0x58387d2b5664c5d7` |
| Pyramid | `PYRAMID_HASH` | `0x74d0118836ac0892` |
| Character Virtual | `CHARACTER_VIRTUAL_HASH` | `0x16469ae097282fab` |

**Sources:** [.github/workflows/determinism_check.yml:4-8](), [.github/workflows/determinism_check.yml:54-66]()

### 3. Sonar Cloud (`sonar-cloud.yml`)
Performs static analysis and code coverage reporting.
- **Gate**: Only runs if the `SONAR_TOKEN` secret is defined [.github/workflows/sonar-cloud.yml:16-30]().
- **Process**: Uses `build-wrapper-linux-x86-64` to capture the build process and `llvm-cov` to generate coverage reports [.github/workflows/sonar-cloud.yml:46-53]().
- **Integration**: Reports findings to the `jrouwe_JoltPhysics` project on SonarCloud [sonar-project.properties:1]().

### 4. Doxygen (`doxygen.yml`)
Generates the API documentation from the source code.
- **Trigger**: Runs on every push to the `master` branch [.github/workflows/doxygen.yml:3-5]().
- **Action**: Uses `mattnotmitt/doxygen-action` with the root `Doxyfile` [.github/workflows/doxygen.yml:16-18]().
- **Deployment**: Pushes the resulting HTML to the `gh-pages` branch [.github/workflows/doxygen.yml:21-27]().

## Build Helper Scripts

Jolt provides several scripts in the `Build/` directory to simplify CMake configuration for various platforms.

### Linux and Cross-Compilation Scripts
The `cmake_linux_clang_gcc.sh` script is the primary entry point for Linux builds.

```mermaid
graph LR
    Script["cmake_linux_clang_gcc.sh"]
    
    Script --> Arg1["$1: BUILD_TYPE<br/>(Debug, Release, etc.)"]
    Script --> Arg2["$2: COMPILER<br/>(clang++, g++)"]
    Script --> Extra["${@}: Extra CMake Flags"]
    
    Arg1 --> CMake["cmake -DCMAKE_BUILD_TYPE=$BUILD_TYPE"]
    Arg2 --> CMake["cmake -DCMAKE_CXX_COMPILER=$COMPILER"]
    Extra --> CMake
```

**Key Scripts:**
- `cmake_linux_clang_gcc.sh`: Configures Unix Makefiles for a specified compiler and build type. It supports sanitizers and coverage types [Build/cmake_linux_clang_gcc.sh:47-70]().
- `cmake_linux_mingw.sh`: Cross-compiles for Windows from Linux.
- **Android**: Managed via Gradle with CMake integration. ABI filters include `arm64-v8a`, `armeabi-v7a`, `x86_64`, and `x86` [Build/Android/UnitTests/build.gradle:15]().

### Windows Batch Scripts
Windows scripts are tailored for Visual Studio 2022 (`VS 17 2022`).

- `cmake_vs2022_cl.bat`: Standard x64 MSVC build.
- `cmake_vs2022_cl_32bit.bat`: Configures for x86 (Win32) and explicitly disables SIMD features like AVX/AVX2/AVX512 to ensure compatibility [Build/cmake_vs2022_cl_32bit.bat:2]().
- `cmake_vs2022_cl_arm.bat`: Configures for ARM/ARM64 targets.

**Sources:** [Build/cmake_linux_clang_gcc.sh:3-70](), [Build/cmake_vs2022_cl_32bit.bat:2](), [Build/Android/UnitTests/build.gradle:15-22]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/ARMNeon.h
- Jolt/Core/Atomics.h
- Jolt/Core/JobSystem.h
- Jolt/Core/JobSystem.inl
- Jolt/Core/JobSystemThreadPool.cpp
- Jolt/Core/JobSystemThreadPool.h
- Jolt/Core/JobSystemWithBarrier.cpp
- Jolt/Core/JobSystemWithBarrier.h
- Jolt/Core/RISCVVector.h
- Jolt/Core/Reference.h
- Jolt/Core/Semaphore.cpp
- Jolt/Core/Semaphore.h
- Jolt/Core/TickCounter.cpp
- Jolt/Jolt.h
- Jolt/Math/DMat44.inl
- Jolt/Math/DVec3.inl
- Jolt/Math/Mat44.inl
- Jolt/Math/UVec4.inl
- Jolt/Math/Vec3.inl
- Jolt/Math/Vec4.inl
- Jolt/Physics/PhysicsUpdateContext.cpp
- UnitTests/Math/DVec3Tests.cpp
- UnitTests/Math/UVec4Tests.cpp
- UnitTests/Math/Vec3Tests.cpp
- UnitTests/Math/Vec4Tests.cpp
- UnitTests/Physics/ActiveEdgesTests.cpp

</details>



This section covers threading, performance internals, and the low-level math library for developers who need fine-grained control over Jolt Physics. It assumes familiarity with the Core Architecture (page 2) and Integration and Usage (page 4) sections.

| Sub-page | Topic | Key Types |
|----------|-------|-----------|
| 7.1 | [Thread Safety and Locking](#7.1) | `BodyLockRead`, `BodyLockWrite`, `BodyLockMulti`, `JobSystemThreadPool`, `Semaphore` |
| 7.2 | [Performance Optimization](#7.2) | `TempAllocatorImpl`, `HashTable`, `Array`, `AllocateFunction`, `RegisterDefaultAllocator` |
| 7.3 | [Math Foundation](#7.3) | `Vec3`, `Vec4`, `Quat`, `Mat44`, `RVec3`, `RMat44`, `FPControlWord` |
| 7.4 | [GPU Compute System](#7.4) | `ComputeSystem`, `Hair`, `Cosserat`, `HLSLToCPP` |

---

**Advanced topics overview diagram: code entity map**

```mermaid
graph TD
    subgraph "7.1 Thread Safety (Jolt/Physics/Body/, Jolt/Core/)"
        BLR["BodyLockRead"]
        BLW["BodyLockWrite"]
        BLM["BodyLockMulti"]
        JSSTP["JobSystemThreadPool"]
        SEM["Semaphore"]
        MA["MutexArray"]
    end

    subgraph "7.2 Performance (Jolt/Core/)"
        RDA["RegisterDefaultAllocator()"]
        AF["Allocate / Free / AlignedAllocate"]
        TAI["TempAllocatorImpl"]
        TAIMF["TempAllocatorImplWithMallocFallback"]
        HT["HashTable"]
        STLA["STLAllocator"]
        ARR["Array / StaticArray"]
    end

    subgraph "7.3 Math (Jolt/Math/)"
        V3["Vec3 (SSE/NEON/RVV)"]
        V4["Vec4"]
        QT["Quat"]
        M44["Mat44"]
        RV3["RVec3 (double precision)"]
        RM44["RMat44"]
        FPC["FPControlWord / FPExceptionsEnable"]
        TC["GetProcessorTickCount"]
    end

    subgraph "7.4 GPU Compute (Jolt/Compute/)"
        CS["ComputeSystem"]
        H["Hair Simulation"]
        CR["Cosserat Rods"]
        HC["HLSLToCPP.h"]
    end

    BLR --> MA
    BLW --> MA
    BLM --> MA
    JSSTP --> SEM
    RDA --> AF
    TAI --> AF
    TAIMF --> TAI
    STLA --> AF
    HT --> AF
    ARR --> STLA
    V4 --> QT
    V4 --> M44
    V3 --> M44
    V3 --> RV3
    M44 --> RM44
    TC --> FPC
    CS --> H
    H --> CR
    HC --> CS
```

Sources: [Jolt/Core/JobSystemThreadPool.h:1-80](), [Jolt/Core/Semaphore.cpp:1-122](), [Jolt/Math/Vec3.inl:1-100](), [Jolt/Math/Vec4.inl:1-100](), [Jolt/Math/Mat44.inl:1-100](), [Jolt/Core/TickCounter.cpp:1-24](), [Jolt/Core/JobSystem.h:1-133]()

## Thread Safety Architecture

Jolt Physics provides a robust threading model designed for multi-core scaling. Key components include RAII-based body locking via `BodyLockRead` and `BodyLockWrite` which interface with a `MutexArray` to prevent global contention. For parallel execution, the `JobSystemThreadPool` manages worker threads that synchronize using platform-specific `Semaphore` implementations.

**Diagram: Body locking and job system code entities**

```mermaid
graph TB
    subgraph "Body Access (Jolt/Physics/Body/)"
        UserCode["User Code"]
        BI["BodyInterface"]
        BLR["BodyLockRead (RAII SharedMutex acquire)"]
        BLW["BodyLockWrite (RAII SharedMutex acquire)"]
        BLM["BodyLockMulti (Deadlock prevention)"]
        MA["MutexArray (SharedMutex array)"]
    end

    subgraph "Job Execution (Jolt/Core/)"
        JSTP["JobSystemThreadPool"]
        Q["mQueue (atomic Job* ring buffer)"]
        SEM["Semaphore (Win32 / pthreads / GCD / Blue)"]
        TM["ThreadMain(inThreadIndex)"]
        FPE["FPExceptionsEnable (per worker)"]
        BAR["Barrier (WaitForJobs)"]
    end

    UserCode --> BI
    BI --> BLR
    BI --> BLW
    BI --> BLM
    BLR --> MA
    BLW --> MA
    BLM --> MA

    JSTP --> Q
    JSTP --> SEM
    JSTP --> BAR
    SEM --> TM
    TM --> Q
    TM --> FPE
```

Sources: [Jolt/Core/JobSystemThreadPool.cpp:18-105](), [Jolt/Core/JobSystemThreadPool.h:1-80](), [Jolt/Core/Semaphore.cpp:57-119](), [Jolt/Core/JobSystem.h:121-133]()

For details, see [Thread Safety and Locking](#7.1).

## Performance Optimization

Performance is achieved through a combination of custom memory management and SIMD-optimized math. Jolt uses a custom allocator system where `RegisterDefaultAllocator` sets global function pointers for `Allocate` and `Free`. For high-frequency per-frame allocations, `TempAllocatorImpl` provides a stack-like buffer to avoid heap fragmentation.

| Feature | Implementation Detail |
|---------|-----------------------|
| **Memory** | `JPH_OVERRIDE_NEW_DELETE` macro for class-level overrides. [Jolt/Core/JobSystem.h:75-75]() |
| **Containers** | `Array` and `StaticArray` for cache-friendly data layout. [Jolt/Core/JobSystem.h:11-11]() |
| **SIMD** | `Vec3` and `Vec4` mapped to SSE, NEON, or RISC-V Vector instructions. [Jolt/Math/Vec3.inl:29-49](), [Jolt/Core/RISCVVector.h:9-23]() |
| **Job System** | Lock-free job queue using atomic ring buffer. [Jolt/Core/JobSystemThreadPool.cpp:148-192]() |

For details, see [Performance Optimization](#7.2).

## Math Foundation

The math library is the bedrock of the engine, providing SIMD-accelerated types for 3D operations. `Vec3` and `Vec4` use a 16-byte alignment to match hardware registers. `Mat44` provides matrix operations with specific factories for rotations, translations, and perspective projections. For large-scale worlds, `DVec3` and `RMat44` support double-precision world positions.

**SIMD Support Table:**

| ISA | Implementation | Header |
|-----|----------------|--------|
| **SSE** | `_mm_set_ps`, `_mm_add_ps` | [Jolt/Math/Vec3.inl:83-84]() |
| **NEON** | `vcombine_f32`, `vdupq_n_f32` | [Jolt/Math/Vec3.inl:65-68]() |
| **RISC-V** | `__riscv_vle32_v_f32m1` | [Jolt/Math/Vec3.inl:33-38](), [Jolt/Core/RISCVVector.h:11-23]() |
| **AVX** | `_mm256_cvtps_pd` for `DVec3` | [Jolt/Math/DVec3.inl:16-17]() |

The library also manages FPU state via `FPControlWord` and `FPExceptionsEnable` to ensure consistent behavior across worker threads. [Jolt/Core/JobSystemThreadPool.cpp:9-9]()

For details, see [Math Foundation](#7.3).

## GPU Compute System

Introduced in v5.6.0, the `ComputeSystem` interface allows Jolt to leverage GPU acceleration for specialized simulations like Hair (using Cosserat rods). It provides backends for DX12, Vulkan, Metal, and a CPU fallback.

*   **Shader Pipeline:** Compiles HLSL to DXIL/SPIR-V/MSL.
*   **CPU Fallback:** Uses `HLSLToCPP.h` to execute compute logic on the CPU when a GPU is unavailable.
*   **Integration:** Designed to work alongside `PhysicsSystem` for hybrid CPU/GPU workloads.

For details, see [GPU Compute System](#7.4).

---

# Page: Thread Safety and Locking

# Thread Safety and Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/Atomics.h
- Jolt/Core/JobSystem.h
- Jolt/Core/JobSystem.inl
- Jolt/Core/JobSystemThreadPool.cpp
- Jolt/Core/JobSystemThreadPool.h
- Jolt/Core/JobSystemWithBarrier.cpp
- Jolt/Core/JobSystemWithBarrier.h
- Jolt/Core/Reference.h
- Jolt/Core/Semaphore.cpp
- Jolt/Core/Semaphore.h
- Jolt/Core/TickCounter.cpp
- Jolt/Physics/Body/BodyFilter.h
- Jolt/Physics/Body/BodyInterface.cpp
- Jolt/Physics/Body/BodyInterface.h
- Jolt/Physics/Body/BodyLockInterface.h
- Jolt/Physics/Body/MassProperties.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseLayerInterfaceTable.h
- Jolt/Physics/Collision/BroadPhase/ObjectVsBroadPhaseLayerFilterTable.h
- Jolt/Physics/Collision/CollisionGroup.h
- Jolt/Physics/Collision/ObjectLayer.h
- Jolt/Physics/Collision/ObjectLayerPairFilterTable.h
- Jolt/Physics/PhysicsUpdateContext.cpp
- UnitTests/Physics/ObjectLayerPairFilterTableTests.cpp

</details>



This page describes the threading model used throughout JoltPhysics: how bodies are safely accessed across threads, how the broad phase serializes modifications vs. queries, and how the job system schedules and synchronizes work. It covers the classes and rules that govern concurrent access to simulation state.

For information about how bodies are created, added, and managed, see page [2.3](). For information about the physics simulation loop that drives these jobs, see page [2.1](). For the job system's role in performance, see page [7.2]().

---

## Overview of Concurrency Boundaries

JoltPhysics exposes three distinct concurrency scenarios:

| Scenario | Who calls what | Which interface to use |
|---|---|---|
| Outside `Update()`, single or multiple threads | `BodyInterface` CRUD, queries | Locking variant (`GetBodyInterface()`, `GetNarrowPhaseQuery()`) |
| Inside `PhysicsStepListener::OnStep()` | Velocity reads/writes, body activation | Locking `BodyInterface`; bodies already write-locked globally |
| Inside physics jobs (internal) | All body, constraint, island data | `NoLock` variants; global body lock already held |

`PhysicsSystem::Update()` acquires global locks before spawning any jobs, so the job graph itself runs without per-call locking overhead. External threads that call `BodyInterface` methods concurrently with `Update()` are protected by the body mutex array described below.

---

## The Body Mutex Array

Body protection is not one lock per body. Instead, `BodyManager` owns a fixed array of `SharedMutex` objects. A body's index is hashed to select a mutex from this array.

**Key properties:**
- Size must be a power of 2 in the range `[1, 64]`; pass `0` to auto-detect.
- Multiple bodies may share one mutex; this is intentional for cache efficiency.
- `BodyLockInterface::GetMutexMask()` computes a `MutexMask` bitmask: one bit per mutex in the array, set for each mutex that covers any body in a given set.

```
inNumBodyMutexes = 0 (auto) → e.g. 64 mutexes for 64-core system
BodyID index 0  → mutex at slot (0 % 64) = 0
BodyID index 1  → mutex at slot (1 % 64) = 1
BodyID index 65 → mutex at slot (65 % 64) = 1  ← shares mutex with index 1
```

Sources: [Jolt/Physics/Body/BodyInterface.h:39](), [Jolt/Physics/Body/BodyInterface.cpp:123-136]()

---

## BodyLockInterface

`BodyLockInterface` is an abstraction over the body mutex array that decouples callers from the `BodyManager` internals. Two concrete implementations exist:

**BodyLockInterface class hierarchy:**

```mermaid
classDiagram
    class BodyLockInterface {
        <<Interface>>
        +LockRead(BodyID) SharedMutex*
        +LockWrite(BodyID) SharedMutex*
        +UnlockRead(SharedMutex*)
        +UnlockWrite(SharedMutex*)
        +TryGetBody(BodyID) Body*
        +GetMutexMask(BodyID*, int) MutexMask
        +LockRead(MutexMask)
        +LockWrite(MutexMask)
        +UnlockRead(MutexMask)
        +UnlockWrite(MutexMask)
    }
    class BodyLockInterfaceLocking {
        "Acquires real mutex from BodyManager array"
    }
    class BodyLockInterfaceNoLock {
        "No-op: assumes caller holds global lock"
    }
    BodyLockInterface <|-- BodyLockInterfaceLocking
    BodyLockInterface <|-- BodyLockInterfaceNoLock
```

`PhysicsSystem` maintains both and exposes them. `BodyInterface` is initialized with a `BodyLockInterface` to perform safe operations [Jolt/Physics/Body/BodyInterface.h:39]().

Sources: [Jolt/Physics/Body/BodyInterface.h:20-39](), [Jolt/Physics/Body/BodyInterface.cpp:123-125]()

---

## Single-Body Locking: `BodyLockRead` and `BodyLockWrite`

`BodyLockRead` and `BodyLockWrite` are RAII wrappers defined in `Jolt/Physics/Body/BodyLock.h`. They acquire the appropriate mutex in their constructor and release it in their destructor.

**`BodyLockBase` template:**

```mermaid
classDiagram
    class BodyLockBase {
        -mBodyLockInterface BodyLockInterface&
        -mBodyLockMutex SharedMutex*
        -mBody Body*
        +Succeeded() bool
        +SucceededAndIsInBroadPhase() bool
        +GetBody() Body&
        +ReleaseLock()
    }
    class BodyLockRead {
        "Write=false, BodyType=const Body"
        "shared_lock on mutex"
    }
    class BodyLockWrite {
        "Write=true, BodyType=Body"
        "exclusive_lock on mutex"
    }
    BodyLockBase <|-- BodyLockRead
    BodyLockBase <|-- BodyLockWrite
```

**Usage pattern:**

```cpp
// From BodyInterface::IsAdded
BodyLockRead lock(*mBodyLockInterface, inBodyID);
return lock.SucceededAndIsInBroadPhase();
```

**`Succeeded()` vs `SucceededAndIsInBroadPhase()`:**

| Method | Returns true when |
|---|---|
| `Succeeded()` | Body exists (has a valid pointer), even if removed from broad phase. |
| `SucceededAndIsInBroadPhase()` | Body exists **and** is currently added to the broad phase [Jolt/Physics/Body/BodyInterface.cpp:142-143](). |

Sources: [Jolt/Physics/Body/BodyInterface.cpp:123-160](), [Jolt/Physics/Body/BodyLock.h:1-100]()

---

## Multi-Body Locking: `BodyLockMultiRead` and `BodyLockMultiWrite`

When more than one body must be locked simultaneously, `BodyLockMulti` computes the combined `MutexMask` across all bodies and acquires all required mutexes at once. This is used in batch operations like `AddBodiesFinalize` [Jolt/Physics/Body/BodyInterface.cpp:187]().

Defined in `Jolt/Physics/Body/BodyLockMulti.h`:

```mermaid
classDiagram
    class BodyLockMultiBase {
        -mMutexMask MutexMask
        -mBodyIDs BodyID*
        -mNumBodyIDs int
        +GetNumBodies() int
        +GetBody(int) Body*
        +ReleaseLocks()
    }
    class BodyLockMultiRead {
        "Write=false"
        "shared_lock on combined MutexMask"
    }
    class BodyLockMultiWrite {
        "Write=true"
        "exclusive_lock on combined MutexMask"
    }
    BodyLockMultiBase <|-- BodyLockMultiRead
    BodyLockMultiBase <|-- BodyLockMultiWrite
```

**Usage:**

```cpp
// From BodyInterface::ActivateBodies
BodyLockMultiWrite lock(*mBodyLockInterface, inBodyIDs, inNumber);
mBodyManager->ActivateBodies(inBodyIDs, inNumber);
```

Sources: [Jolt/Physics/Body/BodyInterface.cpp:187-228](), [Jolt/Physics/Body/BodyLockMulti.h:1-100]()

---

## Broad Phase Locking

The broad phase has two independent locking concerns:

### Modification Lock

`BroadPhase::LockModifications()` / `UnlockModifications()` serialize body add/remove operations against the tree update cycle. While modifications are locked, `AddBodies` and `RemoveBodies` will block. Between updates, an application calling `BodyInterface::AddBody()` or `RemoveBody()` interacts with the broad phase through `AddBodiesPrepare` and `AddBodiesFinalize` [Jolt/Physics/Body/BodyInterface.cpp:180-195]().

### Query Locks

Broad phase queries (ray casts, AABB overlap tests) run concurrently with each other. They use a reader–writer lock pattern (`mQueryLocks`) that prevents queries from running during tree root swaps.

Sources: [Jolt/Physics/Body/BodyInterface.cpp:128-131](), [Jolt/Physics/Body/BodyInterface.cpp:209-210]()

---

## The Job System

### Architecture

```mermaid
classDiagram
    class JobSystem {
        <<Abstract>>
        +CreateJob(name, color, fn, deps) JobHandle
        +CreateBarrier() Barrier*
        +DestroyBarrier(Barrier*)
        +WaitForJobs(Barrier*)
        +GetMaxConcurrency() int
        #QueueJob(Job*)
        #QueueJobs(Job**, uint)
        #FreeJob(Job*)
    }
    class JobSystemWithBarrier {
        "Implements Barrier tracking"
    }
    class JobSystemThreadPool {
        +Init(maxJobs, maxBarriers, numThreads)
        +SetNumThreads(int)
        -mJobs FixedSizeFreeList~Job~
        -mThreads Array~thread~
        -mQueue atomic~Job*~[1024]
        -mHeads atomic~uint~[]
        -mTail atomic~uint~
        -mSemaphore Semaphore
        -ThreadMain(int)
    }
    class Semaphore {
        +Acquire(uint)
        +Release(uint)
        -mCount atomic~int~
    }
    JobSystem <|-- JobSystemWithBarrier
    JobSystemWithBarrier <|-- JobSystemThreadPool
    JobSystemThreadPool --> Semaphore
```

Sources: [Jolt/Core/JobSystem.h:69-122](), [Jolt/Core/JobSystemThreadPool.h:25-99](), [Jolt/Core/Semaphore.h:31-67]()

### Worker Threads

`JobSystemThreadPool::Init()` starts worker threads. The number of concurrent jobs is `mThreads.size() + 1` because the main thread also runs jobs while waiting [Jolt/Core/JobSystemThreadPool.h:44-48]().

Worker threads run a loop that:
1. Calls `mSemaphore.Acquire()` to wait for work [Jolt/Core/JobSystemThreadPool.cpp:207]().
2. Fetches jobs from the circular `mQueue` [Jolt/Core/JobSystemThreadPool.cpp:182]().
3. Executes and releases the job.

Sources: [Jolt/Core/JobSystemThreadPool.cpp:18-62](), [Jolt/Core/JobSystemThreadPool.cpp:194-207]()

### The Job Queue

The queue is a fixed-size circular buffer of `atomic<Job*>` with length `cQueueLength = 1024` [Jolt/Core/JobSystemThreadPool.h:86-88]().

| Symbol | Role |
|---|---|
| `mTail` | Next slot to write into (global, atomic) [Jolt/Core/JobSystemThreadPool.h:92](). |
| `mHeads[i]` | Per-thread head tracking to find minimal processed index [Jolt/Core/JobSystemThreadPool.h:91](). |
| `mQueue[n]` | The actual storage for job pointers [Jolt/Core/JobSystemThreadPool.h:88](). |

Sources: [Jolt/Core/JobSystemThreadPool.h:85-95](), [Jolt/Core/JobSystemThreadPool.cpp:148-192]()

### Job Dependencies

Jobs are created with a dependency count. A job is only queued when its count reaches zero [Jolt/Core/JobSystem.h:103-105]().

```cpp
// Example dependency usage
JobHandle second_job = job_system->CreateJob("SecondJob", Color::sRed, []() { ... }, 1);
JobHandle first_job = job_system->CreateJob("FirstJob", Color::sGreen, [second_job]() { 
    ...; 
    second_job.RemoveDependency(); 
}, 0);
```

Sources: [Jolt/Core/JobSystem.h:25-27](), [Jolt/Core/JobSystemThreadPool.cpp:127-132]()

### Semaphore and Synchronization

`Semaphore` provides a cross-platform synchronization primitive [Jolt/Core/Semaphore.cpp:12-41]().

- **Release:** Increments the internal count and signals the OS semaphore if threads are waiting [Jolt/Core/Semaphore.cpp:57-78]().
- **Acquire:** Decrements the count and blocks on the OS semaphore if the count is negative [Jolt/Core/Semaphore.cpp:89-111]().

Sources: [Jolt/Core/Semaphore.cpp:57-119](), [Jolt/Core/Semaphore.h:31-67]()

### Barrier and WaitForJobs

A `Barrier` tracks a set of jobs. `WaitForJobs(barrier)` blocks until all jobs added to that barrier are finished [Jolt/Core/JobSystem.h:121-134](). While waiting, the calling thread typically helps execute pending jobs to prevent deadlocks and improve throughput.

Sources: [Jolt/Core/JobSystem.h:29-35](), [Jolt/Core/JobSystem.h:121-134]()

---

## Rules for Calling `BodyInterface` from Multiple Threads

To prevent deadlocks and race conditions, follow these rules:

1. **Locking Order:** If locking multiple systems, follow the priority defined in `EPhysicsLockTypes` (BroadPhaseQuery < PerBody < BodiesList < BroadPhaseUpdate < ConstraintsList < ActiveBodiesList) [Jolt/Physics/PhysicsLock.h:14-22]().
2. **Context:** Use the correct `BodyLockInterface`. External threads should use the locking version, while internal jobs use the `NoLock` version because they already hold the necessary global state locks.
3. **RAII:** Always use `BodyLockRead` / `BodyLockWrite` or `UniqueLock` / `SharedLock` to ensure locks are released even if an exception occurs or a function returns early [Jolt/Physics/PhysicsLock.h:115-167]().

Sources: [Jolt/Physics/PhysicsLock.h:11-51](), [Jolt/Physics/Body/BodyInterface.h:33-35]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Jolt/Core/Array.h
- Jolt/Core/HashTable.h
- Jolt/Core/Memory.cpp
- Jolt/Core/Memory.h
- Jolt/Core/Profiler.cpp
- Jolt/Core/Profiler.h
- Jolt/Core/STLAlignedAllocator.h
- Jolt/Core/STLAllocator.h
- Jolt/Core/STLTempAllocator.h
- Jolt/Core/StaticArray.h
- Jolt/Core/TempAllocator.h
- Jolt/Geometry/OrientedBox.h
- Jolt/Physics/Collision/BroadPhase/BroadPhase.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseBruteForce.cpp
- Jolt/Physics/Collision/BroadPhase/BroadPhaseBruteForce.h
- Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp
- Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h
- Jolt/Physics/Collision/BroadPhase/QuadTree.cpp
- Jolt/Physics/Collision/BroadPhase/QuadTree.h
- Jolt/Physics/PhysicsSettings.h
- TestFramework/Utils/CustomMemoryHook.cpp
- UnitTests/Core/ArrayTest.cpp
- UnitTests/Core/UnorderedSetTest.cpp

</details>



This page documents the performance-relevant implementation details of Jolt Physics, focusing on memory management systems, custom data structures, and the high-performance design of the BroadPhase and SIMD math foundations.

## Custom Allocator System

Jolt Physics uses a highly configurable allocation system to minimize heap fragmentation and provide high-speed temporary memory for simulation steps.

### Global Allocator Interface
The library provides function pointers for normal and aligned allocations that must be initialized before any other Jolt function is called.

- **`Allocate` / `Free`**: Normal memory allocation, typically mapped to `malloc`/`free`. [Jolt/Core/Memory.h:13-30]()
- **`AlignedAllocate` / `AlignedFree`**: Aligned memory allocation, required for SIMD types. [Jolt/Core/Memory.h:22-32]()
- **`RegisterDefaultAllocator`**: A utility function that sets these pointers to the platform's default allocation functions. [Jolt/Core/Memory.h:35]()
- **`JPH_OVERRIDE_NEW_DELETE`**: A macro that should be added to any class that is allocated by the library to ensure it uses the Jolt custom allocators instead of the standard global `new`/`delete`. [Jolt/Core/Memory.h:50-66]()

### Temporary Stack Allocators
Simulation tasks (like collision detection and island building) require large amounts of short-lived memory. Jolt provides specialized stack-based allocators to handle this without hitting the global heap.

- **`TempAllocatorImpl`**: A linear stack allocator that uses a single pre-allocated block. It is extremely fast but will abort if the buffer is exhausted. [Jolt/Core/TempAllocator.h:34-46]()
- **`TempAllocatorMalloc`**: A fallback implementation that uses the standard `Allocate` function for every request. [Jolt/Core/TempAllocator.h:135-152]()
- **`TempAllocatorImplWithMallocFallback`**: The recommended production choice; it attempts to use a fast stack buffer first and falls back to `malloc` if the stack is full. [Jolt/Core/TempAllocator.h:168-186]()

**Memory Allocation Data Flow:**
```mermaid
graph TD
    subgraph "Global_System"
        Alloc["Allocate/Free_Pointers"]
        Reg["RegisterDefaultAllocator()"]
    end

    subgraph "Temp_Allocator_System"
        TAI["TempAllocatorImpl_Stack"]
        TAM["TempAllocatorMalloc_Heap"]
        TAF["TempAllocatorImplWithMallocFallback"]
    end

    Reg --> Alloc
    TAF -->|"Try_Fast_Path"| TAI
    TAF -->|"Fallback"| TAM
    TAM --> Alloc
    TAI -->|"Initial_Block"| Alloc
```
Sources: [Jolt/Core/Memory.h:13-81](), [Jolt/Core/TempAllocator.h:34-207]()

## Performance-Optimized Containers

Jolt avoids standard library containers where their default behavior (like zero-initialization or exception safety) introduces overhead.

### Array and StaticArray
- **`Array<T>`**: A replacement for `std::vector`. Key optimizations include skipping zero-initialization of memory during resizing (crucial for large mesh shapes) and providing a `reallocate` function for trivially copyable types to use `memmove`. [Jolt/Core/Array.h:26-35](), [Jolt/Core/Array.h:155-177]()
- **`StaticArray<T, N>`**: A variable-length array backed by a fixed-size internal buffer. It avoids all heap allocations and is used extensively for small, local collections like contact manifolds. [Jolt/Core/StaticArray.h:12-21]()

### HashTable Internals
The `HashTable` implementation is based on flat, cache-friendly designs (similar to Google's Abseil Swiss Tables).
- **Control Bytes**: Uses a metadata array (`mControl`) to track bucket states (Empty, Deleted, or Used). [Jolt/Core/HashTable.h:121-135]()
- **SIMD Probing**: While the core logic is linear, the control bytes allow for rapid scanning of buckets. [Jolt/Core/HashTable.h:138-146]()
- **Mirroring**: The first 15 bytes of control data are mirrored at the end of the array to allow branchless SIMD lookups at the boundary of the table. [Jolt/Core/HashTable.h:127-134]()

Sources: [Jolt/Core/Array.h:26-177](), [Jolt/Core/StaticArray.h:12-111](), [Jolt/Core/HashTable.h:14-161]()

## BroadPhaseQuadTree Architecture

The `BroadPhaseQuadTree` is designed for high-concurrency queries and efficient updates.

### Lock-Free Query Design
Queries against the broad phase (like ray casts or volume checks) are designed to be lock-free relative to the tree structure itself.
- **Atomic Bounds**: Each node in the `QuadTree` stores its bounding box as atomic floats (`mBoundsMinX[4]`, etc.). [Jolt/Physics/Collision/BroadPhase/QuadTree.h:119-124]()
- **Consistent Updates**: When a body moves, the tree's bounds are expanded using atomic `Min`/`Max` operations, ensuring that a querying thread always sees a valid (if potentially slightly too large) bounding box. [Jolt/Physics/Collision/BroadPhase/QuadTree.cpp:108-117]()

### Double-Buffered Update Cycle
To maintain a tight fit for the AABBs without blocking queries, Jolt uses a double-buffered update cycle.
1. **`UpdatePrepare`**: A background job builds a new, optimized version of a dirty layer. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:106-134]()
2. **`UpdateFinalize`**: The system swaps the old root for the new root. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:136-150]()
3. **`FrameSync`**: Uses `mQueryLocks` to ensure no threads are still querying the old nodes before they are returned to the `FixedSizeFreeList`. [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:58-70]()

**BroadPhase Update Logic:**
```mermaid
sequenceDiagram
    participant S as "Simulation_Thread"
    participant J as "JobSystem"
    participant B as "BroadPhaseQuadTree"
    participant Q as "QuadTree_Nodes"

    S->>B: UpdatePrepare()
    B->>J: Schedule Rebuild Job
    Note over J: Build new optimized tree structure
    J->>B: Rebuild Complete
    S->>B: UpdateFinalize()
    B->>B: Flip mQueryLockIdx
    Note right of B: New queries use new root
    S->>B: FrameSync()
    B->>Q: DiscardOldTree() (Safe after Lock)
```
Sources: [Jolt/Physics/Collision/BroadPhase/QuadTree.h:119-150](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.cpp:58-150]()

## SIMD Usage and Math Foundation

Performance is driven by the heavy use of SIMD in core operations.
- **Vector Operations**: Operations like dot products, cross products, and AABB encapsulations are implemented using SSE/NEON intrinsics via `Vec3` and `Vec4`.
- **Node Bounds**: `QuadTree::Node` stores 4 children's bounds in a Structure-of-Arrays (SoA) format (`mBoundsMinX[4]`, etc.), allowing a single SIMD instruction to test a ray or volume against 4 bounding boxes simultaneously. [Jolt/Physics/Collision/BroadPhase/QuadTree.h:119-124]()

Sources: [Jolt/Physics/Collision/BroadPhase/QuadTree.h:119-146](), [Jolt/Physics/Collision/BroadPhase/QuadTree.cpp:32-43]()

## Tunable PhysicsSettings

The `PhysicsSettings` struct contains several parameters that allow developers to trade accuracy for performance.

- **`mUseLargeIslandSplitter`**: When enabled, the simulation breaks down massive islands into smaller batches that can be solved in parallel. [Jolt/Physics/PhysicsSettings.h:120]()
- **`mNumVelocitySteps`**: The number of iterations for the velocity constraint solver. Defaults to 10. Reducing this lowers CPU usage but can make constraints "soft". [Jolt/Physics/PhysicsSettings.h:84]()
- **`mNumPositionSteps`**: The number of iterations for the position constraint solver. Defaults to 2. [Jolt/Physics/PhysicsSettings.h:87]()
- **Sleep Thresholds**: `mTimeBeforeSleep` and `mPointVelocitySleepThreshold` define when a body is considered stationary and removed from the active simulation set. [Jolt/Physics/PhysicsSettings.h:94-102]()
- **`mUseBodyPairContactCache`**: Whether to use the body pair cache, which removes the need for narrow phase collision detection when the relative orientation between two bodies hasn't changed significantly. [Jolt/Physics/PhysicsSettings.h:114]()

Sources: [Jolt/Physics/PhysicsSettings.h:30-129]()

---

# Page: Math Foundation

# Math Foundation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build/cmake_vs2022_clang_cross_platform_deterministic.bat
- Jolt/ConfigurationString.h
- Jolt/Core/ARMNeon.h
- Jolt/Core/Color.h
- Jolt/Core/FPControlWord.h
- Jolt/Core/FPException.h
- Jolt/Core/FPFlushDenormals.h
- Jolt/Core/RISCVVector.h
- Jolt/Core/StreamIn.h
- Jolt/Core/StreamOut.h
- Jolt/Core/TickCounter.h
- Jolt/Geometry/Sphere.h
- Jolt/Jolt.h
- Jolt/Math/DMat44.h
- Jolt/Math/DMat44.inl
- Jolt/Math/DVec3.h
- Jolt/Math/DVec3.inl
- Jolt/Math/Double3.h
- Jolt/Math/Float2.h
- Jolt/Math/Float3.h
- Jolt/Math/Mat44.h
- Jolt/Math/Mat44.inl
- Jolt/Math/Math.h
- Jolt/Math/Quat.h
- Jolt/Math/Quat.inl
- Jolt/Math/UVec4.h
- Jolt/Math/UVec4.inl
- Jolt/Math/Vec3.h
- Jolt/Math/Vec3.inl
- Jolt/Math/Vec4.h
- Jolt/Math/Vec4.inl
- Jolt/Math/Vector.h
- Jolt/Physics/Body/MassProperties.cpp
- Jolt/Physics/DeterminismLog.h
- Jolt/Physics/Vehicle/VehicleController.h
- PerformanceTest/ConvexVsMeshScene.h
- PerformanceTest/HighSpeedScene.h
- PerformanceTest/LargeMeshScene.h
- PerformanceTest/MaxBodiesScene.h
- PerformanceTest/PerformanceTest.cmake
- PerformanceTest/PerformanceTest.cpp
- PerformanceTest/PerformanceTestScene.h
- PerformanceTest/RagdollScene.h
- TestFramework/Utils/AssetStream.cpp
- UnitTests/Core/FPFlushDenormalsTest.cpp
- UnitTests/Math/DVec3Tests.cpp
- UnitTests/Math/QuatTests.cpp
- UnitTests/Math/UVec4Tests.cpp
- UnitTests/Math/Vec3Tests.cpp
- UnitTests/Math/Vec4Tests.cpp
- UnitTests/Physics/ActiveEdgesTests.cpp

</details>



## Purpose and Scope

The Math Foundation provides the core mathematical types and SIMD abstractions used throughout Jolt Physics. This layer sits at the bottom of the architecture stack and provides performance-critical vector, matrix, and quaternion operations with architecture-specific optimizations (SSE, NEON, RVV).

This document covers the fundamental math types (`Vec3`, `Vec4`, `Quat`, `Mat44`), double-precision variants (`DVec3`, `DMat44`), utility functions in `Math.h`, and FPU state management.

**Sources:** [Jolt/Math/Vec3.h:1-20](), [Jolt/Math/Mat44.h:1-15](), [Jolt/Math/Math.h:1-10]()

---

## Overview Architecture

The math library bridges the gap between high-level physics entities and low-level hardware instructions.

### Math System Map
```mermaid
graph TB
    subgraph "Application & Physics Layer"
        PhysicsSystem["PhysicsSystem"]
        Body["Body / RVec3 Position"]
    end
    
    subgraph "Core Math Types"
        VecTypes["Vec3 / Vec4 / UVec4"]
        MatTypes["Mat44 / RMat44"]
        QuatType["Quat"]
    end
    
    subgraph "SIMD Abstraction (Jolt/Core/)"
        SSE["SSE / AVX (x86)"]
        NEON["NEON (ARM)"]
        RVV["RVV (RISC-V)"]
        Fallback["Scalar Fallback"]
    end
    
    subgraph "FPU & System"
        FPControl["FPControlWord / FPFlushDenormals"]
        TickCount["GetProcessorTickCount"]
    end
    
    PhysicsSystem --> MatTypes
    Body --> VecTypes
    VecTypes --> SSE
    VecTypes --> NEON
    VecTypes --> RVV
    MatTypes --> VecTypes
    QuatType --> VecTypes
```

**Sources:** [Jolt/Math/Vec3.inl:26-49](), [Jolt/Math/Vec4.h:19-25](), [Jolt/Math/Mat44.inl:7-9](), [Jolt/Core/TickCounter.h:28-54]()

---

## Core Vector Types: Vec3 and Vec4

Jolt uses SIMD-aligned types for all 3D and 4D vector math. `Vec3` is internally represented as a 4-component vector where the W component is typically kept in sync with Z to avoid floating-point exceptions during SIMD operations.

### Implementation and Layout
- **SSE**: Uses `__m128`. [Jolt/Math/Vec4.h:20-20]()
- **NEON**: Uses `float32x4_t`. [Jolt/Math/Vec4.h:22-22]()
- **RVV**: Uses RISC-V vector primitives (`vfloat32m1_t`). [Jolt/Math/Vec4.inl:42-47](), [Jolt/Core/RISCVVector.h:12-23]()
- **Alignment**: Vectors are aligned to `JPH_VECTOR_ALIGNMENT` (16 bytes). [Jolt/Math/Vec4.h:13-13]()

### Key Functions
| Category | Functions |
| :--- | :--- |
| **Factories** | `sZero()`, `sOne()`, `sReplicate(float)`, `sLoadFloat4(Float4*)`, `sGatherFloat4` |
| **Arithmetic** | `+`, `-`, `*`, `/`, `sFusedMultiplyAdd(mul1, mul2, add)` |
| **Geometry** | `Dot(Vec3)`, `Cross(Vec3)`, `Length()`, `LengthSq()`, `Normalized()` |
| **Comparison** | `sEquals`, `sLess`, `sGreater` (Returns `UVec4` mask) |
| **Manipulation** | `Swizzle<X, Y, Z, W>()`, `SplatX()`, `SplatY()`, `SplatZ()` |

**Sources:** [Jolt/Math/Vec3.inl:125-154](), [Jolt/Math/Vec4.h:38-85](), [Jolt/Math/Vec4.inl:56-79](), [Jolt/Math/Vec4.inl:155-186]()

---

## Quaternions: Quat

The `Quat` class handles 3D rotations. It stores data as `[x, y, z, w]` in a `Vec4` internally, where `[x, y, z]` is the imaginary part and `w` is the real part.

### Rotation Logic
- **Construction**: `sRotation(axis, angle)` calculates `[axis * sin(angle/2), cos(angle/2)]`. [Jolt/Math/Quat.inl:160-167]()
- **Multiplication**: `operator *` performs quaternion concatenation using optimized SIMD shuffles and FMADD where available. [Jolt/Math/Quat.inl:7-88]()
- **Slerp**: Spherical linear interpolation for smooth rotation transitions. [Jolt/Math/Quat.h:218-218]()
- **Swing-Twist**: `GetSwingTwist` decomposes a rotation into a swing (rotation around an axis perpendicular to a reference) and a twist (rotation around the reference axis). [Jolt/Math/Quat.h:234-234]()
- **Angular Velocity**: `GetAngularVelocity` converts a rotation difference into an angular velocity vector. [Jolt/Math/Quat.inl:186-204]()

**Sources:** [Jolt/Math/Quat.h:32-32](), [Jolt/Math/Quat.inl:7-88](), [Jolt/Math/Quat.inl:160-167]()

---

## Matrices: Mat44 and RMat44

`Mat44` is a 4x4 float matrix stored in column-major order. `RMat44` (Real Matrix) uses `double` for translation components to support large worlds when `JPH_DOUBLE_PRECISION` is enabled.

### Matrix Operations
- **Factories**: `sRotation`, `sTranslation`, `sScale`, `sPerspective`, `sOuterProduct`, `sCrossProduct`. [Jolt/Math/Mat44.inl:61-205]()
- **LookAt**: `sLookAt(pos, target, up)` creates a view matrix by calculating right/up/direction vectors. [Jolt/Math/Mat44.inl:207-214]()
- **Transformations**:
    - `Multiply3x3`: Multiplies a vector by the upper-left 3x3 part (ignoring translation). [Jolt/Math/Mat44.h:176-176]()
    - `Inversed`: Calculates the full 4x4 inverse. [Jolt/Math/Mat44.h:191-191]()
- **Real-Precision**: `DVec3` and `DMat44` (aliased as `RVec3`/`RMat44`) provide the necessary precision for world-space positions. [Jolt/Math/DVec3.inl:14-36](), [Jolt/Math/DVec3.inl:43-66]()

**Sources:** [Jolt/Math/Mat44.inl:35-85](), [Jolt/Math/DVec3.inl:14-36](), [Jolt/Math/Mat44.inl:173-205]()

---

## Math Utility Functions (Math.h)

`Math.h` contains standard templates and bit-manipulation helpers optimized for different compilers.

### Function Mapping
```mermaid
graph LR
    subgraph "Bit Manipulation"
        CTZ["CountTrailingZeros"]
        CLZ["CountLeadingZeros"]
        POPCNT["CountBits"]
    end
    
    subgraph "Value Utilities"
        CLAMP["Clamp"]
        ALIGN["AlignUp"]
        ISPOW2["IsPowerOf2"]
        BITCAST["BitCast"]
    end
    
    CTZ --> X86_TZCNT["_tzcnt_u32 (x86)"]
    CTZ --> GCC_CTZ["__builtin_ctz (GCC/Clang)"]
    BITCAST --> BUILTIN_BC["__builtin_bit_cast"]
```

| Function | Description |
| :--- | :--- |
| `Clamp(v, min, max)` | Clamps a value between two bounds. [Jolt/Math/Math.h:62-66]() |
| `AlignUp(v, align)` | Aligns a value up to the next power-of-two boundary. [Jolt/Math/Math.h:129-134]() |
| `IsPowerOf2(v)` | Returns true if the input is a power of 2. [Jolt/Math/Math.h:122-126]() |
| `CountTrailingZeros(v)` | Returns the number of trailing zero bits. [Jolt/Math/Math.h:145-178]() |
| `BitCast<To, From>(v)` | Performs a bit-level cast (similar to `std::bit_cast`). [Jolt/Math/Math.h:238-244]() |

**Sources:** [Jolt/Math/Math.h:62-244]()

---

## FPU State and System Utilities

Jolt provides helpers to manage the Floating Point Unit (FPU) state, which is critical for simulation determinism and performance.

### FPU Management
- **FPControlWord**: Manages the processor's floating point control register. [Jolt/Core/FPControlWord.h:1-20]()
- **FPExceptionsEnable**: Scope-based helper to enable/disable floating point exceptions (e.g., divide by zero). [Jolt/Core/FPException.h:1-20]()
- **FPFlushDenormals**: Scope-based helper to set "Flush to Zero" (FTZ) and "Denormals Are Zero" (DAZ) modes. This prevents performance degradation when the simulation produces extremely small (denormal) numbers. [Jolt/Core/FPFlushDenormals.h:1-20]()

### Processor Ticks
- **GetProcessorTickCount**: Provides a high-resolution cycle counter for profiling. On x86, this uses `__rdtsc()`. On ARM64, it reads the `cntvct_el0` register. [Jolt/Core/TickCounter.h:28-54]()

**Sources:** [Jolt/Core/TickCounter.h:28-54](), [Jolt/Core/FPFlushDenormals.h:1-20](), [Jolt/Core/FPException.h:1-20]()

---

## Configuration Summary

The math library's behavior and available instruction sets are determined at compile time. `GetConfigurationString()` provides a human-readable summary of these settings, which is useful for verifying that the expected SIMD optimizations are active.

**Sources:** [Jolt/ConfigurationString.h:10-116](), [PerformanceTest/PerformanceTest.cpp:225-225]()

---

# Page: GPU Compute System

# GPU Compute System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- Assets/LICENSE
- Assets/download_hair.sh
- Assets/export_face.py
- Assets/face.bin
- Jolt/Compute/CPU/ComputeBufferCPU.cpp
- Jolt/Compute/CPU/ComputeBufferCPU.h
- Jolt/Compute/CPU/ComputeQueueCPU.cpp
- Jolt/Compute/CPU/ComputeQueueCPU.h
- Jolt/Compute/CPU/ComputeShaderCPU.h
- Jolt/Compute/CPU/ComputeSystemCPU.cpp
- Jolt/Compute/CPU/ComputeSystemCPU.h
- Jolt/Compute/CPU/HLSLToCPP.h
- Jolt/Compute/CPU/ShaderWrapper.h
- Jolt/Compute/CPU/WrapShaderBegin.h
- Jolt/Compute/CPU/WrapShaderBindings.h
- Jolt/Compute/CPU/WrapShaderEnd.h
- Jolt/Compute/ComputeSystem.h
- Jolt/Compute/DX12/ComputeShaderDX12.h
- Jolt/Compute/DX12/ComputeSystemDX12.cpp
- Jolt/Compute/DX12/ComputeSystemDX12.h
- Jolt/Compute/DX12/ComputeSystemDX12Impl.cpp
- Jolt/Compute/DX12/IncludeDX12.h
- Jolt/Compute/VK/ComputeBufferVK.cpp
- Jolt/Compute/VK/ComputeQueueVK.cpp
- Jolt/Compute/VK/ComputeShaderVK.cpp
- Jolt/Compute/VK/ComputeShaderVK.h
- Jolt/Compute/VK/ComputeSystemVK.cpp
- Jolt/Compute/VK/ComputeSystemVK.h
- Jolt/Compute/VK/ComputeSystemVKImpl.cpp
- Jolt/Compute/VK/ComputeSystemVKImpl.h
- Jolt/Compute/VK/ComputeSystemVKWithAllocator.cpp
- Jolt/Compute/VK/ComputeSystemVKWithAllocator.h
- Jolt/Core/StridedPtr.h
- Jolt/Physics/Hair/Hair.cpp
- Jolt/Physics/Hair/Hair.h
- Jolt/Shaders/ShaderCore.h
- Jolt/Shaders/ShaderMat44.h
- Jolt/Shaders/TestCompute.hlsl
- Jolt/Shaders/TestCompute2.hlsl
- Jolt/Shaders/TestCompute2Bindings.h
- Jolt/Shaders/TestComputeBindings.h
- Jolt/Shaders/TestComputeWrapper.cpp
- UnitTests/Compute/ComputeTests.cpp

</details>



The GPU Compute System, introduced in v5.6.0, provides a unified hardware-accelerated interface for offloading heavy parallel workloads to the GPU. While Jolt is primarily a CPU-based engine, certain specialized simulations—such as the high-density Hair simulation—utilize this system to achieve real-time performance through DX12, Vulkan, or Metal backends.

## ComputeSystem Interface

The `ComputeSystem` is an abstract base class that defines the requirements for a GPU backend. It provides factory methods for creating shaders, buffers, and execution queues.

### Key Classes and Roles

| Class | Description |
| :--- | :--- |
| `ComputeSystem` | The main entry point for the compute API. Manages device lifecycle and resource creation. [Jolt/Compute/ComputeSystem.h:15-35]() |
| `ComputeBuffer` | Represents GPU memory. Supports `ConstantBuffer`, `UploadBuffer`, `Buffer` (SRV), `RWBuffer` (UAV), and `ReadbackBuffer`. [Jolt/Compute/ComputeBuffer.h]() |
| `ComputeShader` | Encapsulates a compiled shader kernel and its resource layout (Root Signature/Descriptor Set). [Jolt/Compute/ComputeShader.h]() |
| `ComputeQueue` | A command stream for dispatching shaders and managing synchronization (Barriers/Fences). [Jolt/Compute/ComputeQueue.h]() |

### System Entity Map

The following diagram illustrates the relationship between the abstract interface and the concrete platform implementations.

```mermaid
graph TD
    subgraph "Interface Space"
        CS["ComputeSystem"]
        CB["ComputeBuffer"]
        CQ["ComputeQueue"]
        CShader["ComputeShader"]
    end

    subgraph "DX12 Backend"
        CS_DX12["ComputeSystemDX12"]
        CB_DX12["ComputeBufferDX12"]
        CQ_DX12["ComputeQueueDX12"]
        CShader_DX12["ComputeShaderDX12"]
    end

    subgraph "Vulkan Backend"
        CS_VK["ComputeSystemVK"]
        CB_VK["ComputeBufferVK"]
        CQ_VK["ComputeQueueVK"]
        CShader_VK["ComputeShaderVK"]
    end

    subgraph "CPU Fallback"
        CS_CPU["ComputeSystemCPU"]
    end

    CS --> CS_DX12
    CS --> CS_VK
    CS --> CS_CPU
    CB --> CB_DX12
    CQ --> CQ_DX12
    CShader --> CShader_DX12
```
Sources: [Jolt/Compute/ComputeSystem.h:15-35](), [Jolt/Compute/DX12/ComputeSystemDX12.h:18-41](), [Jolt/Compute/VK/ComputeSystemVK.h]()

---

## HLSL Shader Pipeline

Jolt uses a single HLSL-based shader pipeline that is cross-compiled to platform-specific formats.

### Compilation Flow
1.  **HLSL Source**: Shaders are written in HLSL using macros defined in `ShaderCore.h`. [Jolt/Shaders/ShaderCore.h:1-86]()
2.  **Cross-Compilation**:
    *   **DX12**: Compiled to **DXIL** using `dxcompiler.dll` (DXC). [Jolt/Compute/DX12/ComputeSystemDX12.cpp:39-49]()
    *   **Vulkan**: Compiled to **SPIR-V**.
    *   **Metal**: Compiled to **MSL** / **metallib**.
3.  **Reflection**: The `ComputeSystem` implementations use reflection (e.g., `ID3D12ShaderReflection`) to automatically map shader resource bindings (CBVs, SRVs, UAVs) to internal indices. [Jolt/Compute/DX12/ComputeSystemDX12.cpp:108-175]()

### HLSLToCPP CPU Fallback
For debugging or platforms without GPU support, `JPH_USE_CPU_COMPUTE` enables a fallback layer. The `HLSLToCPP.h` header redefines HLSL keywords (like `RWStructuredBuffer`, `uint3`, `InterlockedAdd`) as C++ types and functions.
*   **Shader Wrapping**: Shaders are included into C++ wrappers using `WrapShaderBegin.h` and `WrapShaderEnd.h`. [Jolt/Shaders/TestComputeWrapper.cpp:9-14]()
*   **Execution**: The CPU backend emulates the GPU's `numthreads` by looping over the dispatch dimensions.

Sources: [Jolt/Shaders/ShaderCore.h:1-86](), [Jolt/Compute/DX12/ComputeSystemDX12.cpp:89-125](), [Jolt/Shaders/TestComputeWrapper.cpp:1-24]()

---

## Backend Implementations

### DirectX 12 (`ComputeSystemDX12`)
The DX12 backend requires an `ID3D12Device`. It manages a `DxcCreateInstance` function pointer to handle DXIL reflection at runtime. [Jolt/Compute/DX12/ComputeSystemDX12.cpp:34-49]()
*   **Resource Management**: Uses `CreateCommittedResource` for buffer allocation. [Jolt/Compute/DX12/ComputeSystemDX12.cpp:60-87]()
*   **Root Signature**: Automatically generated from shader reflection data. [Jolt/Compute/DX12/ComputeSystemDX12.cpp:178-198]()

### Vulkan (`ComputeSystemVK`)
The Vulkan backend supports custom allocators and manages `VkDescriptorPool` and `VkCommandPool` internally. [Jolt/Compute/VK/ComputeQueueVK.cpp:34-77]()
*   **Barriers**: Explicitly handles `VkBufferMemoryBarrier` for transition between compute and transfer stages. [Jolt/Compute/VK/ComputeQueueVK.cpp:182-195]()
*   **Implementation**: `ComputeSystemVKImpl` handles dynamic loading of `vulkan-1.dll` or `libvulkan.so`. [Jolt/Compute/VK/ComputeSystemVKImpl.cpp:53-83]()

Sources: [Jolt/Compute/DX12/ComputeSystemDX12.cpp:34-198](), [Jolt/Compute/VK/ComputeQueueVK.cpp:34-195](), [Jolt/Compute/VK/ComputeSystemVKImpl.cpp:53-83]()

---

## Hair Simulation via Cosserat Rods

The `Hair` system is the primary user of the GPU Compute System. It simulates hair strands as chains of **Cosserat rods**, which account for stretching, bending, and twisting.

### Data Flow and Pipeline

```mermaid
sequenceDiagram
    participant CPU as "Hair::Update (CPU)"
    participant CQ as "ComputeQueue"
    participant GPU as "GPU Kernels"
    
    CPU->>CQ: SetConstantBuffer(HairSettings)
    CPU->>CQ: SetBuffer(JointMatrices)
    CPU->>CQ: Dispatch(HairSkinRoots)
    CQ->>GPU: Transform roots by bones
    
    loop Physics Iterations
        CPU->>CQ: Dispatch(HairSimulate)
        CQ->>GPU: Cosserat Rod Integration
        CPU->>CQ: Dispatch(HairCollision)
        CQ->>GPU: Resolve vs PhysicsSystem Shapes
    end
    
    CPU->>CQ: Dispatch(HairCalculateRenderPositions)
    CQ->>GPU: Interpolate and Tesselate strands
```

### Integration Details
*   **Simulation**: Uses transposed memory layouts in `mPositionsCB` and `mVelocitiesCB` for coalesced GPU memory access. [Jolt/Physics/Hair/Hair.h:86-87]()
*   **Collision**: Interacts with the `PhysicsSystem` by passing body data to compute buffers, allowing hair to collide with `ConvexHullShape` objects. [Jolt/Physics/Hair/Hair.h:28-33]()
*   **Readback**: For debugging, `ReadBackGPUState` copies data from the GPU to CPU-accessible buffers. [Jolt/Physics/Hair/Hair.h:91-92]()

Sources: [Jolt/Physics/Hair/Hair.h:34-106](), [Jolt/Physics/Hair/Hair.cpp]()

---

## Integration with PhysicsSystem

To use the GPU Compute System within a Jolt application:

1.  **Initialization**: Call `CreateComputeSystem()` to obtain the platform-default implementation. [Jolt/Compute/ComputeSystem.h:56-76]()
2.  **Shader Loading**: Implement the `mShaderLoader` callback to load `.dxil`, `.spv`, or `.metallib` files from your application's asset directory. [Jolt/Compute/ComputeSystem.h:33-34]()
3.  **Update Loop**:
    *   Create a `ComputeQueue`. [Jolt/Compute/ComputeSystem.h:30]()
    *   Pass the `ComputeSystem` and `ComputeQueue` to high-level components like `Hair::Update`. [Jolt/Physics/Hair/Hair.h:81]()
4.  **Cleanup**: Ensure all `Ref<ComputeBuffer>` and `Ref<ComputeShader>` handles are released before shutting down the `ComputeSystem`.

### Example: Initializing DX12
```cpp
// Create the system
ComputeSystemResult result = CreateComputeSystemDX12();
if (result.HasError()) return;
Ref<ComputeSystem> system = result.Get();

// Set the loader
system->mShaderLoader = [](const char *inName, Array<uint8> &outData, String &outError) {
    return LoadFile(inName, outData); // Application-specific file loading
};
```
Sources: [Jolt/Compute/ComputeSystem.h:33-76](), [UnitTests/Compute/ComputeTests.cpp:58-122]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Build/CMakeLists.txt
- Build/README.md
- Docs/APIChanges.md
- Docs/Architecture.md
- Docs/PerformanceTest.md
- Docs/ProjectsUsingJolt.md
- Docs/ReleaseNotes.md
- Docs/Samples.md
- Doxyfile
- Jolt/Core/ARMNeon.h
- Jolt/Core/Core.h
- Jolt/Core/RISCVVector.h
- Jolt/Jolt.cmake
- Jolt/Jolt.h
- Jolt/Math/DMat44.inl
- Jolt/Math/DVec3.inl
- Jolt/Math/Mat44.inl
- Jolt/Math/UVec4.inl
- Jolt/Math/Vec3.inl
- Jolt/Math/Vec4.inl
- Jolt/Physics/Constraints/ContactConstraintManager.cpp
- Jolt/Physics/Constraints/ContactConstraintManager.h
- Jolt/Physics/PhysicsSystem.cpp
- Jolt/Physics/PhysicsSystem.h
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp
- Jolt/Physics/SoftBody/SoftBodyMotionProperties.h
- Jolt/Physics/SoftBody/SoftBodySharedSettings.cpp
- Jolt/Physics/SoftBody/SoftBodySharedSettings.h
- README.md
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyBendConstraintTest.h
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodyLRAConstraintTest.h
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.cpp
- Samples/Tests/SoftBody/SoftBodySkinnedConstraintTest.h
- Samples/Utils/SoftBodyCreator.cpp
- Samples/Utils/SoftBodyCreator.h
- UnitTests/Math/DVec3Tests.cpp
- UnitTests/Math/UVec4Tests.cpp
- UnitTests/Math/Vec3Tests.cpp
- UnitTests/Math/Vec4Tests.cpp
- UnitTests/Physics/ActiveEdgesTests.cpp
- UnitTests/Physics/PhysicsTests.cpp
- UnitTests/UnitTests.cmake
- doxygen-awesome.css
- run_doxygen.bat

</details>



This glossary defines codebase-specific terminology, architectural jargon, and mathematical abbreviations used throughout the **Jolt Physics** library. It is intended to orient onboarding engineers with the specific implementation details and naming conventions found in the source.

## Core Physics Concepts

### Simulation Island
A group of bodies and constraints that are in contact or connected, which can be simulated independently from other groups. Jolt uses an `IslandBuilder` to identify these groups to allow for parallel constraint solving.
*   **Implementation**: `IslandBuilder` uses a union-find algorithm to group `BodyID`s and `Constraint`s.
*   **Code Pointers**: [Jolt/Physics/IslandBuilder.h](), [Jolt/Physics/PhysicsSystem.cpp:98-99](), [Jolt/Physics/PhysicsSystem.cpp:53-55]().

### Broad Phase
The first stage of collision detection that uses bounding volumes to quickly rule out pairs of objects that cannot possibly collide. Jolt defaults to a QuadTree implementation.
*   **Implementation**: `BroadPhaseQuadTree` manages bodies across `BroadPhaseLayer`s.
*   **Code Pointers**: [Jolt/Physics/Collision/BroadPhase/BroadPhaseQuadTree.h](), [Jolt/Physics/PhysicsSystem.cpp:91-93]().

### Narrow Phase
The second stage of collision detection where the exact geometry of two shapes is tested for intersection. This produces `ContactManifold`s.
*   **Implementation**: Dispatched via `CollisionDispatch` using algorithms like GJK and EPA.
*   **Code Pointers**: [Jolt/Physics/Collision/CollisionDispatch.h](), [Jolt/Physics/Collision/NarrowPhaseQuery.h]().

### SubShapeID
A bit-packed identifier used to refer to a specific part of a complex shape (e.g., a specific triangle in a `MeshShape` or a child in a `CompoundShape`).
*   **Code Pointers**: [Jolt/Physics/Collision/Shape/SubShapeID.h](), [Jolt/Physics/Collision/Shape/Shape.h]().

### Friction Model (v5.6.0+)
As of version 5.6.0, Jolt uses a simplified friction model that applies friction at the average contact point of a manifold rather than every point. It uses 2 linear and 1 angular constraint.
*   **Implementation**: `ContactConstraintManager` calculates linear and angular friction impulses based on the sum of contact impulses.
*   **Code Pointers**: [Docs/ReleaseNotes.md:18-18](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp:140-141]().

---

## Jolt Architecture Terms

### BodyID
A 32-bit handle used to refer to a `Body`. It contains an index into the body array and a sequence number to detect use-after-free scenarios.
*   **Code Pointers**: [Jolt/Physics/Body/BodyID.h](), [Jolt/Physics/Body/BodyManager.cpp:89-89]().

### MotionProperties
A structure containing the dynamic state of a body (velocity, mass, damping, etc.). Static bodies do not have this structure to save memory.
*   **Implementation**: `BodyWithMotionProperties` inherits from `Body` and embeds `MotionProperties`.
*   **Code Pointers**: [Jolt/Physics/Body/MotionProperties.h](), [Docs/Architecture.md:22-22]().

### ObjectLayer & BroadPhaseLayer
*   **ObjectLayer**: A user-defined 16-bit or 32-bit integer used for collision filtering.
*   **BroadPhaseLayer**: A mapping of `ObjectLayer`s into a smaller set of layers used by the broad phase (e.g., "Static", "Moving").
*   **Code Pointers**: [Jolt/Physics/Collision/ObjectLayer.h](), [Jolt/Physics/Collision/BroadPhase/BroadPhaseLayer.h]().

### Activation
The process of putting a body into the "Active" state where it participates in the simulation. Bodies that haven't moved for a while "go to sleep" (Deactivation) to save CPU.
*   **Code Pointers**: [Jolt/Physics/Body/Body.h](), [Jolt/Physics/Body/BodyActivationListener.h]().

### CharacterVirtual
A character controller that does not use a rigid body but instead moves by performing collision queries against the world.
*   **Code Pointers**: [Jolt/Physics/Character/CharacterVirtual.h](), [Docs/APIChanges.md:10-10]().

---

## Code Entity Mapping

The following diagram maps high-level simulation concepts to their specific C++ class implementations and file locations.

**Simulation to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Physics World"]
        B["Rigid Object"]
        C["Geometry"]
        D["Joint/Link"]
        E["Worker Threads"]
        F["GPU Compute"]
    end

    subgraph "Code Entity Space"
        A1["PhysicsSystem"]
        B1["Body"]
        B2["MotionProperties"]
        C1["Shape"]
        D1["Constraint"]
        E1["JobSystem"]
        F1["ComputeSystem"]
    end

    A --> A1
    B --> B1
    B --> B2
    C --> C1
    D --> D1
    E --> E1
    F --> F1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style F1 stroke-dasharray: 5 5
```
**Sources**: [Jolt/Physics/PhysicsSystem.h](), [Jolt/Physics/Body/Body.h](), [Jolt/Physics/Collision/Shape/Shape.h](), [Jolt/Core/JobSystem.h](), [Jolt/Compute/ComputeSystem.h]().

---

## Math & SIMD Terminology

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Vec3 / Vec4** | SIMD accelerated 3D/4D vectors. 4th component of Vec3 is usually undefined or matches 3rd. | [Jolt/Math/Vec3.h](), [Jolt/Math/Vec4.h]() |
| **RVec3** | "Real" Vector. Uses `double` for positions if `JPH_DOUBLE_PRECISION` is defined, otherwise `float`. | [Jolt/Math/Real.h](), [Jolt/Math/DVec3.inl]() |
| **Mat44** | 4x4 Matrix, used for transforms. | [Jolt/Math/Mat44.h]() |
| **Quat** | Quaternion used for rotations. | [Jolt/Math/Quat.h]() |
| **UVec4** | 4-component unsigned integer vector, often used for SIMD comparison masks. | [Jolt/Math/UVec4.h]() |

**Math Data Flow**
```mermaid
graph LR
    subgraph "Input Space"
        InputPos["RVec3 (World Position)"]
        InputRot["Quat (Rotation)"]
    end

    subgraph "Internal Simulation"
        COM["GetCenterOfMassPosition()"]
        LocalTransform["GetCenterOfMassTransform()"]
    end

    subgraph "SIMD Math Ops"
        SIMD_FixW["Vec3::sFixW"]
        SIMD_Mul["Mat44::Multiply3x3"]
    end

    InputPos --> COM
    InputRot --> LocalTransform
    COM --> SIMD_FixW
    LocalTransform --> SIMD_Mul
```
**Sources**: [Jolt/Physics/Body/Body.h](), [Jolt/Math/Vec3.inl:26-50](), [Jolt/Math/Mat44.inl]().

---

## Build System & Feature Flags

Definitions for the primary CMake and Preprocessor macros:

*   **JPH_DOUBLE_PRECISION**: Enables 64-bit floating point for world positions to support large-scale environments.
    *   **Source**: [Build/CMakeLists.txt:9](), [Jolt/Core/Core.h:13-17]().
*   **JPH_CROSS_PLATFORM_DETERMINISTIC**: Disables optimizations (like FMA) that cause divergence between different CPU architectures.
    *   **Source**: [Build/CMakeLists.txt:20-21](), [Jolt/Core/Core.h:18-22]().
*   **JPH_DEBUG_RENDERER**: Compiles in the `DebugRenderer` class for visual debugging of shapes and constraints.
    *   **Source**: [Build/CMakeLists.txt:84-90](), [Jolt/Core/Core.h:38-42]().
*   **JPH_PROFILE_ENABLED**: Enables the internal instrumentation profiler.
    *   **Source**: [Jolt/Core/Core.h:28-32]().
*   **JPH_OBJECT_LAYER_BITS**: Defines if `ObjectLayer` is 16 or 32 bits.
    *   **Source**: [Build/CMakeLists.txt:50-51]().
*   **JPH_USE_DX12 / VK / MTL**: Enables specific GPU compute backends.
    *   **Source**: [Build/CMakeLists.txt:121-125](), [Docs/ReleaseNotes.md:9-9]().

---

## API Naming Conventions

*   **`s` Prefix**: Static member functions (e.g., `Vec3::sZero()`).
*   **`m` Prefix**: Member variables (e.g., `Body::mID`).
*   **`in` / `out` / `io` Prefix**: Function parameters indicating "input", "output", or "input/output" (e.g., `inDeltaTime`).
*   **`Arg` Suffix**: Used for passing math types by value or const reference depending on the platform's SIMD calling convention (e.g., `Vec3Arg`).
    *   **Source**: [Jolt/Math/MathTypes.h]().
*   **`Ref` / `RefConst`**: Smart pointers for reference-counted objects.
    *   **Source**: [Jolt/Core/Reference.h]().

**Sources**: [Docs/ReleaseNotes.md](), [Build/CMakeLists.txt](), [Docs/Architecture.md](), [Docs/APIChanges.md](), [Jolt/Core/Core.h](), [Jolt/Physics/PhysicsSystem.cpp](), [Jolt/Physics/Constraints/ContactConstraintManager.cpp](), [Jolt/Math/Vec3.inl](), [Jolt/Physics/SoftBody/SoftBodyMotionProperties.cpp]().