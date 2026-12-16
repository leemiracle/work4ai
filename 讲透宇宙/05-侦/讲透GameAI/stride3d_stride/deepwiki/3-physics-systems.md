<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · page 3 Physics Systems · fetched 2026-11-12 -->

# Physics Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByCode.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/01_UI-Basics/UIByEditor.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/CollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/02_Collision-Triggers/Teleport.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/03_Raycasting/RaycastPenetratingDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/ProjectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/04_Project-UnProject/UnprojectDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncCollisionTriggerDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/05_Async/AsyncWebApi.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadChildScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/06_Scenes/LoadScene.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/07_Animation/AnimationBasics.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/AudioDemo.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/08_Audio/LoadMusic.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/10_ThirdPersonCamera/CharacterMovement.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/11_Navigation/NavigateCharacter.cs
- samples/Tutorials/CSharpIntermediate/CSharpIntermediate/CSharpIntermediate.Game/Utils/OmniDirectionMovement.cs

</details>



This document provides a high-level overview of the physics systems available in the Stride game engine. Stride integrates two distinct physics engines to simulate physical interactions, collisions, and dynamics:

1. **BepuPhysics** - A modern, .NET-native physics engine integration designed for high performance and C# ergonomics.
2. **Bullet Physics** (via BulletSharp) - The legacy physics engine integration providing a stable, industry-standard backend.

For specific implementation details of the BepuPhysics integration, see [BepuPhysics Integration](#3.1) and [BepuPhysics Components and Processors](#3.2). For details about the Bullet Physics integration, see [Legacy Bullet Physics](#3.3).

## Architecture Overview

Stride's physics systems integrate with the engine's entity-component architecture through specific processors and components. While they share conceptual similarities, they exist as parallel stacks within the engine.

### Physics System Hierarchy

```mermaid
graph TD
    subgraph "StridePhysicsStack"
        Engine["Stride.Engine"] --> BepuStack["BepuIntegration"]
        Engine --> BulletStack["BulletIntegration"]
        
        BepuStack --> BepuSim["BepuSimulation"]
        BepuStack --> BepuProc["CollidableProcessor"]
        
        BulletStack --> BulletSim["Simulation"]
        BulletStack --> BulletProc["PhysicsProcessor"]
        BulletSim --> NativeBullet["BulletSharp.DiscreteDynamicsWorld"]
    end
```

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:24-25]()
- [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:15-15]()

### Component Mapping

The following diagram maps high-level physics concepts to their specific code entities within the Bullet physics integration, bridging natural language terminology to concrete code symbols.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DynBody["DynamicBody"]
        StaticBody["StaticBody"]
        CharCont["CharacterController"]
        Shape["CollisionShape"]
    end

    subgraph "BulletCodeEntities"
        DynBody --- RB["RigidbodyComponent"]
        StaticBody --- SC["StaticColliderComponent"]
        CharCont --- BCC["CharacterComponent"]
        Shape --- PCS["PhysicsComponent.ColliderShape"]
    end
```

Sources:
- [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:27-27]()
- [sources/engine/Stride.Physics/Collision.cs:16-16]()

## BepuPhysics Integration

### BepuSimulation
The `BepuSimulation` class manages the native `BepuPhysics.Simulation` instance. It handles fixed time-stepping logic, gravity, and thread dispatching across custom simulation steps.

For details on core simulation mechanics, narrow-phase callbacks, raycasting, and overlap queries, see [BepuPhysics Integration](#3.1).

### Bepu Components and Processors
Bepu physics objects are defined by container components and processed via dedicated entity processors. These include dynamic bodies (`BodyComponent`), static geometry (`StaticComponent`), and character controllers (`CharacterComponent`). Soft body simulations are also supported via components such as `SoftBodyComponent` [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Soft/SoftBodyComponent.cs:18-18]().

For details on container components, component lifecycles, collider shapes, debug rendering, and navigation integration, see [BepuPhysics Components and Processors](#3.2).

Sources:
- [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics.Soft/SoftBodyComponent.cs:18-18]()

## Legacy Bullet Physics

The `Stride.Physics` namespace contains the integration with the Bullet Physics engine via the `BulletSharp` wrapper (`BulletSharp.NetStandard.dll`).

- **Simulation**: Managed by the `Simulation` class, which wraps `BulletSharp.DiscreteDynamicsWorld` and `BulletSharp.CollisionWorld` [sources/engine/Stride.Physics/Simulation.cs:24-25]().
- **Processor**: The `PhysicsProcessor` handles the lifecycle of `PhysicsComponent` entities, manages transforms, and coordinates debug shape rendering [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:15-27]().
- **Collisions**: Tracked via the `Collision` struct, providing access to contact pairs, collision states, and individual `ContactPoint` impulse measurements [sources/engine/Stride.Physics/Collision.cs:16-35](), [sources/engine/Stride.Physics/ContactPoint.cs:11-33]().

For details, see [Legacy Bullet Physics](#3.3).

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:24-35]()
- [sources/engine/Stride.Physics/Engine/PhysicsProcessor.cs:15-27]()
- [sources/engine/Stride.Physics/Collision.cs:16-35]()
- [sources/engine/Stride.Physics/ContactPoint.cs:11-33]()

## Physics Queries

Both systems support standard spatial queries for raycasting, sweep tests, and overlap testing:

| Feature | BepuPhysics Approach | Bullet Physics Approach |
| :--- | :--- | :--- |
| **Raycast** | Custom ray callbacks | `Simulation.Raycast` |
| **Sweep** | Sweep cast implementation | `Simulation.ShapeSweep` |
| **Overlap** | Overlap test routines | `Simulation.OverlapTest` |

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:18-35]()

## Comparison Summary

| Feature | BepuPhysics | Bullet Physics |
| :--- | :--- | :--- |
| **Language** | 100% C# / .NET | C++ (Native) with C# Wrapper (`BulletSharp`) |
| **Performance** | Optimized for modern .NET SIMD | Industry standard, stable |
| **Threading** | Native .NET Threading | Native C++ Threading / Sequential |
| **Complexity** | High (Direct Buffer Access) | Moderate (Object Oriented) |

Sources:
- [sources/engine/Stride.Physics/Simulation.cs:24-35]()
- [sources/engine/Stride.BepuPhysics/Stride.BepuPhysics/Stride.BepuPhysics.csproj:1-25]()

---

