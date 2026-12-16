<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 2 Core Architecture · fetched 2026-11-12 -->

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

