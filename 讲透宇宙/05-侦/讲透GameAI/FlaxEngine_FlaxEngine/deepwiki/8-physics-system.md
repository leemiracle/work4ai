<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 8 Physics System · fetched 2026-11-12 -->

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/CustomEditors/Dedicated/MeshReferenceEditor.cs
- Source/Editor/Gizmo/GizmosCollection.cs
- Source/Editor/Tools/ClothPainting.cs
- Source/Editor/Tools/VertexPainting.cs
- Source/Engine/Physics/Actors/Cloth.cpp
- Source/Engine/Physics/Actors/Cloth.h
- Source/Engine/Physics/Actors/RigidBody.cpp
- Source/Engine/Physics/Actors/RigidBody.h
- Source/Engine/Physics/Actors/WheeledVehicle.cpp
- Source/Engine/Physics/Actors/WheeledVehicle.h
- Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp
- Source/Engine/Physics/Physics.cpp
- Source/Engine/Physics/Physics.h
- Source/Engine/Physics/PhysicsBackend.h
- Source/Engine/Physics/PhysicsBackendEmpty.cpp
- Source/Engine/Physics/PhysicsScene.h
- Source/Engine/Utilities/MeshDataCache.cs

</details>



The Physics System provides physical simulation capabilities powered by the PhysX backend. It manages physics scenes, rigid body dynamics, collision detection, scene queries (raycasts, sweeps, overlaps), and specialized physics actors such as vehicles, cloth, and character controllers.

For detailed information about the PhysX backend integration and simulation lifecycle, see [Physics Backend Architecture](#8.1). For rigid body dynamics and collider components, see [Rigid Bodies and Colliders](#8.2). For specialized physics actors like vehicles and cloth, see [Vehicles and Cloth Simulation](#8.3).

---

## Architecture Overview

The physics system is structured in layers: a high-level static API (`Physics` class), per-scene management (`PhysicsScene`), and a backend abstraction layer (`PhysicsBackend`) that interfaces with PhysX. The system operates on a deferred action queue to ensure thread-safe modifications during simulation.

**Physics System Architecture**

```mermaid
graph TB
    subgraph "High-Level API"
        [Physics] --> [PhysicsSettings]
        [Physics] -- "Static API" --> [PhysicsScene]
    end
    
    subgraph "Scene Management"
        [PhysicsScene] -- "Native Ptr" --> PxScenePtr["_scene: void*"]
        [PhysicsScene] -- "State" --> [_isDuringSimulation: bool]
    end
    
    subgraph "Backend Abstraction"
        [PhysicsBackend] -- "PhysX Implementation" --> [PhysicsBackendPhysX]
        [PhysicsBackendPhysX] -- "Manages" --> [ScenePhysX]
        [ScenePhysX] -- "Deferred" --> [ActionDataPhysX]
    end
    
    subgraph "PhysX Library"
        [PxScene]
        [PxPhysics]
        [PxControllerManager]
    end
    
    subgraph "Physics Actors"
        [RigidBody] -- "_actor" --> PxRigidDynamic
        [WheeledVehicle] -- "_vehicle" --> PxVehicleDrive
        [Cloth] -- "_cloth" --> nvClothSolver
    end
    
    [PhysicsScene] --> [PhysicsBackend]
    [PhysicsBackend] --> [ScenePhysX]
    [ScenePhysX] --> [PxScene]
    [ScenePhysX] --> [PxControllerManager]
    [RigidBody] --> [PhysicsBackend]
    [WheeledVehicle] --> [PhysicsBackend]
    [Cloth] --> [PhysicsBackend]
```

Sources: [Source/Engine/Physics/Physics.h:11-100](), [Source/Engine/Physics/PhysicsScene.h:24-33](), [Source/Engine/Physics/PhysicsBackend.h:57-150](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:76-113]()

---

## Core Components

### Physics Static Class

The `Physics` class provides the main API entry point for physics operations. It maintains a default scene and a list of all physics scenes in the engine.

| Member | Type | Description |
|--------|------|-------------|
| `DefaultScene` | `PhysicsScene*` | The default physics scene used by most game objects [Source/Engine/Physics/Physics.h:18-18]() |
| `Scenes` | `Array<PhysicsScene*>` | All active physics scenes [Source/Engine/Physics/Physics.h:23-23]() |
| `LayerMasks[32]` | `uint32[]` | Layer-based collision filtering masks [Source/Engine/Physics/Physics.h:79-79]() |

**Key Methods:**
- `Simulate(float dt)`: Starts physics simulation for all auto-simulated scenes [Source/Engine/Physics/Physics.cpp:234-241]().
- `CollectResults()`: Collects simulation results and fires collision events [Source/Engine/Physics/Physics.cpp:243-250]().
- `FlushRequests()`: Flushes deferred action queues across all scenes via `PhysicsBackend::FlushRequests` [Source/Engine/Physics/Physics.cpp:132-136]().
- `RayCast()`, `LineCast()`: Scene query operations executed on the `DefaultScene` [Source/Engine/Physics/Physics.h:111-154]().

Sources: [Source/Engine/Physics/Physics.h:11-150](), [Source/Engine/Physics/Physics.cpp:17-155]()

### PhysicsScene

`PhysicsScene` represents an individual physics simulation context. Each scene has its own gravity, CCD settings, and native PhysX objects.

**Scene Lifecycle:**
1. `Simulate(dt)`: Sets `_isDuringSimulation = true` and calls simulation start routines [Source/Engine/Physics/PhysicsScene.h:123-123]().
2. **PhysX Simulation**: The backend processes the physics step using the `FixedStepper` or `Substepping` logic [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:89-90]().
3. `CollectResults()`: Calls end simulation routines, updates actor transforms, and triggers collision/trigger events [Source/Engine/Physics/PhysicsScene.h:133-133]().

Sources: [Source/Engine/Physics/PhysicsScene.h:24-100](), [Source/Engine/Physics/Physics.cpp:157-200](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:82-113]()

### PhysicsBackend

`PhysicsBackend` is a static interface that abstracts the underlying physics engine. While Flax primarily uses PhysX, this layer allows for implementation details (like `PhysicsBackendPhysX.cpp`) to be separated from the engine core. It manages:
- **Scene Queries**: `RayCast`, `BoxCast`, `OverlapBox`, etc. [Source/Engine/Physics/PhysicsBackend.h:123-142]()
- **Actor Lifecycle**: `AddSceneActor`, `RemoveSceneActor`, `SetRigidDynamicActorFlag` [Source/Engine/Physics/PhysicsBackend.h:115-117]()
- **Joints & Materials**: Creation and destruction of physical materials and various joint types [Source/Engine/Physics/PhysicsBackend.h:57-150]()

Sources: [Source/Engine/Physics/PhysicsBackend.h:57-310](), [Source/Engine/Physics/PhysX/PhysicsBackendPhysX.cpp:5-136]()

---

## Physics Actors and Colliders

Physics actors are scene objects with physical simulation properties. They interact with the world through colliders.

**Physics Actor Type Hierarchy**

```mermaid
graph TB
    subgraph "Interfaces"
        [IPhysicsActor]
        [IPhysicsDebug]
    end

    subgraph "Base Classes"
        [Actor]
        [PhysicsColliderActor]
    end

    subgraph "Concrete Actors"
        [RigidBody]
        [WheeledVehicle]
        [CharacterController]
        [Cloth]
    end

    [Actor] --> [PhysicsColliderActor]
    [IPhysicsActor] --> [PhysicsColliderActor]
    [PhysicsColliderActor] --> [RigidBody]
    [RigidBody] --> [WheeledVehicle]
    [PhysicsColliderActor] --> [CharacterController]
    [Actor] --> [Cloth]
    [IPhysicsDebug] --> [WheeledVehicle]
    [IPhysicsDebug] --> [Cloth]
```

Sources: [Source/Engine/Physics/Actors/RigidBody.h:18-19](), [Source/Engine/Physics/Actors/WheeledVehicle.h:14-18](), [Source/Engine/Physics/Actors/Cloth.h:15-18]()

### RigidBody
`RigidBody` is the primary actor for dynamic objects. It can be `Kinematic` (controlled by transform) or dynamic (controlled by forces).
- `SetIsKinematic(bool)`: Toggles between force-driven and transform-driven simulation [Source/Engine/Physics/Actors/RigidBody.cpp:32-43]().
- `UpdateMass()`: Backend call to update mass and inertia based on attached colliders [Source/Engine/Physics/Actors/RigidBody.cpp:243-247]().

### CharacterController
A specialized actor that handles movement logic for players/NPCs, avoiding standard rigid body physics to prevent jitters and provide better control over slopes and steps.

For details, see [Rigid Bodies and Colliders](#8.2).

Sources: [Source/Engine/Physics/Actors/RigidBody.h:18-40](), [Source/Engine/Physics/Actors/RigidBody.cpp:10-100]()

---

## Specialized Simulation

### Wheeled Vehicles
`WheeledVehicle` extends `RigidBody` to provide a vehicle simulation model including engine, gearbox, and wheels. It supports several `DriveTypes`: `Drive4W`, `DriveNW`, `NoDrive`, and `Tank` [Source/Engine/Physics/Actors/WheeledVehicle.h:26-36]().
- **Tanks**: Supports `DriveModes` for `Standard` or `Special` (inverse track direction) turning [Source/Engine/Physics/Actors/WheeledVehicle.h:41-47]().
- **Engine**: Configured via `EngineSettings` (MaxTorque, MaxRotationSpeed, MOI) [Source/Engine/Physics/Actors/WheeledVehicle.h:84-103]().

### Cloth Simulation
The `Cloth` actor simulates soft-body materials using `nvCloth`. It is associated with a specific mesh and supports `ForceSettings` (GravityScale, Damping, Drag) and `CollisionSettings` [Source/Engine/Physics/Actors/Cloth.h:25-123]().
- **Painting**: Editor tools allow developers to paint per-vertex constraints (e.g., max particle distance) [Source/Editor/Tools/VertexPainting.cs:38-78]().
- **Deformation**: Cloth simulation results are applied back to the mesh via a mesh deformer [Source/Engine/Physics/Actors/Cloth.cpp:49-57]().

For details, see [Vehicles and Cloth Simulation](#8.3).

Sources: [Source/Engine/Physics/Actors/WheeledVehicle.h:14-103](), [Source/Engine/Physics/Actors/Cloth.h:15-123](), [Source/Editor/Tools/VertexPainting.cs:18-100]()

---

## Configuration and Layer Masks

Physics behavior is globally configured via `PhysicsSettings`.

| Property | Description |
|----------|-------------|
| `DefaultGravity` | Global gravity vector applied to all scenes [Source/Engine/Physics/Physics.cpp:42-42](). |
| `LayerMasks[32]` | Bitmask matrix defining which layers collide with each other [Source/Engine/Physics/Physics.cpp:41-41](). |
| `MaxDeltaTime` | Maximum time step allowed for a single physics update to maintain stability [Source/Engine/Physics/Physics.cpp:40-40](). |
| `QueriesHitTriggers` | Global flag to determine if scene queries (raycasts) should hit triggers by default [Source/Engine/Physics/Physics.cpp:98-98](). |

Sources: [Source/Engine/Physics/Physics.cpp:38-111](), [Source/Engine/Physics/Physics.h:79-79]()

---

