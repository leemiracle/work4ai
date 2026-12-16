<!-- source: DeepWiki mcp.deepwiki.com · repo jrouwe/JoltPhysics · page 4 Integration and Usage · fetched 2026-11-12 -->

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

