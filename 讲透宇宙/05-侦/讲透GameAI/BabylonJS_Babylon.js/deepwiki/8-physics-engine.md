<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 8 Physics Engine · fetched 2026-11-12 -->

# Physics Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/Debug/physicsViewer.ts
- packages/dev/core/src/Meshes/thinInstanceMesh.ts
- packages/dev/core/src/Physics/IPhysicsEngine.ts
- packages/dev/core/src/Physics/physicsEngineComponent.ts
- packages/dev/core/src/Physics/physicsHelper.ts
- packages/dev/core/src/Physics/physicsRaycastResult.ts
- packages/dev/core/src/Physics/v1/Plugins/ammoJSPlugin.ts
- packages/dev/core/src/Physics/v1/Plugins/cannonJSPlugin.ts
- packages/dev/core/src/Physics/v1/Plugins/oimoJSPlugin.ts
- packages/dev/core/src/Physics/v1/physicsImpostor.ts
- packages/dev/core/src/Physics/v2/IPhysicsEnginePlugin.ts
- packages/dev/core/src/Physics/v2/Plugins/havokPlugin.ts
- packages/dev/core/src/Physics/v2/physicsAggregate.ts
- packages/dev/core/src/Physics/v2/physicsBody.ts
- packages/dev/core/src/Physics/v2/physicsConstraint.ts
- packages/dev/core/src/Physics/v2/physicsEngine.ts
- packages/dev/core/src/Physics/v2/physicsEngineComponent.ts
- packages/dev/core/src/Physics/v2/physicsMaterial.ts
- packages/dev/core/src/Physics/v2/physicsShape.ts

</details>



## Overview

The Babylon.js Physics Engine V2 provides realistic, high-performance physics simulation using a flexible plugin-based architecture. The system delegates low-level physics calculations to specialized physics engine plugins, with the main reference implementation being the Havok physics engine implemented via a WebAssembly (WASM) backend (`HavokPlugin`) [packages/dev/core/src/Physics/v2/Plugins/havokPlugin.ts:41-42](). 

This page provides a high-level overview of the V2 physics system’s architecture and core concepts. Detailed technical explanations and API references are available in the following child pages:

- [Physics Engine Architecture and Plugin System](#8.1) — Covers the `IPhysicsEnginePluginV2` interface, the `PhysicsEngine` class orchestration, floating-origin support in world regions, and the HavokPlugin WASM integration.
- [Physics Bodies, Shapes, and Constraints](#8.2) — Documents `PhysicsBody`, `PhysicsShape`, `PhysicsMaterial`, `PhysicsConstraint`, and higher-level helpers such as `PhysicsAggregate`, `CharacterController`, and `Ragdoll`.

The original V1 physics system (`PhysicsImpostor`) remains supported but is a separate legacy subsystem and is not documented here [packages/dev/core/src/Physics/v1/physicsImpostor.ts:8]().

---

## System Architecture

The V2 physics engine is architected around a core plugin interface, `IPhysicsEnginePluginV2` [packages/dev/core/src/Physics/v2/IPhysicsEnginePlugin.ts:1-218](), which abstracts the underlying physics backend implementations. The main wrapper class, `PhysicsEngine` [packages/dev/core/src/Physics/v2/physicsEngine.ts:13-201](), manages a registry of physics bodies and routes simulation steps to the plugin.

### Core Components

- **PhysicsEngine**: Orchestrates the simulation, manages timestep, and stores active physics bodies.
- **IPhysicsEnginePluginV2**: Interface defining physics engine plugin capabilities required by Babylon.js.
- **HavokPlugin**: The primary WASM-backed physics engine implementation providing high-fidelity collision and dynamics simulation.
- **PhysicsBody**: Represents a single physical body attached to a scene `TransformNode`; manages motion state and synchronization [packages/dev/core/src/Physics/v2/physicsBody.ts:29-159]().
- **PhysicsShape**: Collision geometry attached to bodies; supports primitives like sphere, box, capsule, and complex meshes [packages/dev/core/src/Physics/v2/physicsShape.ts:35-176]().
- **PhysicsConstraint**: Constraints joining two bodies, enabling hinges, sliders, or other joint types [packages/dev/core/src/Physics/v2/physicsConstraint.ts:19-138]().
- **PhysicsMaterial**: Defines surface interaction properties such as friction and restitution.
- **PhysicsAggregate**: Convenience helper to create body + shape + material in one step [packages/dev/core/src/Physics/v2/physicsAggregate.ts:89-194]().

### Interaction Flow

```mermaid
flowchart TD
    Scene["Scene"] -->|"getPhysicsEngine()"| PhysicsEngine["PhysicsEngine"]
    PhysicsEngine -->|"delegates simulation work to"| IPlugin["IPhysicsEnginePluginV2"]
    IPlugin -->|"implemented by"| HavokPlugin["HavokPlugin (WASM)"]
    HavokPlugin -->|"wraps native HK API"| HavokWASM["Havok WASM (HK)"]

    PhysicsEngine -->|aggregates| PhysicsBody["PhysicsBody"]
    TransformNode["TransformNode"] -.->|associatedProperty| PhysicsBody
    PhysicsBody -->|aggregateShape| PhysicsShape["PhysicsShape"]
    PhysicsShape -->|hasMaterial| PhysicsMaterial["PhysicsMaterial"]
    PhysicsBody -->|connectsViaConstraint| PhysicsConstraint["PhysicsConstraint"]
```

### File Locations Summary

| Purpose                       | File Path                                               |
|------------------------------|---------------------------------------------------------|
| Core physics orchestration    | physicsEngine.ts                   |
| Plugin interface             | IPhysicsEnginePlugin.ts     |
| Havok WASM plugin            | havokPlugin.ts               |
| Physics body implementation  | physicsBody.ts                       |
| Shape definitions            | physicsShape.ts                     |
| Constraints                  | physicsConstraint.ts           |
| Aggregate (helper)           | physicsAggregate.ts             |
| Scene integration component  | physicsEngineComponent.ts |

Sources:  
[packages/dev/core/src/Physics/v2/IPhysicsEnginePlugin.ts:1-218](),  
[packages/dev/core/src/Physics/v2/physicsEngine.ts:13-177](),  
[packages/dev/core/src/Physics/v2/physicsBody.ts:29-148](),  
[packages/dev/core/src/Physics/v2/physicsShape.ts:35-176](),  
[packages/dev/core/src/Physics/v2/physicsConstraint.ts:19-138](),  
[packages/dev/core/src/Physics/v2/physicsAggregate.ts:89-194](),  
[packages/dev/core/src/Physics/v2/Plugins/havokPlugin.ts:41-54]()

---

## Enabling Physics in a Scene

To enable physics for a scene, call `Scene.enablePhysics(gravity, plugin)` which internally creates a `PhysicsEngine` instance and initializes it with the specified physics plugin. The `physicsEngineComponent` module activates registration for the V2 engine within the Babylon.js scene lifecycle [packages/dev/core/src/Physics/v2/physicsEngineComponent.ts:1-9](). 

The V2 system tightly integrates with `TransformNode` objects; each node can have an associated `PhysicsBody` instance accessible via the `physicsBody` property. If a node's `rotationQuaternion` is not defined on creation, the system assigns one based on Euler angles to ensure correct orientation handling [packages/dev/core/src/Physics/v2/physicsBody.ts:120-143]().

This design allows users to build complex scene graphs where physics plays an integral role in object motion and interaction.

Sources:  
[packages/dev/core/src/Physics/v2/physicsEngine.ts:44-51](),  
[packages/dev/core/src/Physics/v2/physicsBody.ts:120-143](),  
[packages/dev/core/src/Physics/v2/physicsEngineComponent.ts:1-9]()

---

## Simulation Lifecycle

The physics simulation advances automatically during the scene's render loop, orchestrated by the `PhysicsEngine` class.

1. **Pre-step sync**: The engine updates physics bodies from the current state of their `TransformNode`s if `disablePreStep` is false [packages/dev/core/src/Physics/v2/physicsBody.ts:63-69]().

2. **Execute step**: The `PhysicsEngine._step(delta)` method passes the time delta and active bodies list to the plugin’s `executeStep` method for simulation [packages/dev/core/src/Physics/v2/physicsEngine.ts:142-150]().

3. **Post-step sync**: The plugin synchronizes updated body positions and orientations back to `TransformNode`s unless `disableSync` is set, allowing for kinematic control or optimization [packages/dev/core/src/Physics/v2/physicsBody.ts:72-74]().

4. **Collision callbacks**: Physics events like collision start, continue, and end are dispatched through observable patterns to enable game logic integration.

This mechanism ensures that physics is tightly coupled with the frame update cycle, maintaining stable and accurate simulations.

Simulation step flow diagram:

```mermaid
sequenceDiagram
    participant Scene
    participant PhysicsEngine as "PhysicsEngine"
    participant Plugin as "IPhysicsEnginePluginV2 (HavokPlugin)"
    participant Body as "PhysicsBody"
    participant Havok as "Havok WASM (HK)"

    Scene->>PhysicsEngine: _step(delta)
    PhysicsEngine->>Plugin: executeStep(delta, _physicsBodies)
    Plugin->>Body: Update from TransformNode if !disablePreStep
    Plugin->>Havok: Step Simulation
    Havok-->>Plugin: Results
    Plugin->>Body: Sync back to TransformNode if !disableSync
    Plugin->>PhysicsEngine: Trigger collision events
```

Sources:  
[packages/dev/core/src/Physics/v2/physicsEngine.ts:142-150](),  
[packages/dev/core/src/Physics/v2/physicsBody.ts:63-74]()

---

## Key Abstractions and Their Roles

| Abstraction       | Description                                                                                  | File Reference                                             |
|-------------------|----------------------------------------------------------------------------------------------|------------------------------------------------------------|
| **PhysicsBody**   | Represents a rigid body linked to a `TransformNode`. Controls motion type (STATIC, DYNAMIC, ANIMATED) and physics state [packages/dev/core/src/Physics/v2/physicsBody.ts:29]() | physicsBody.ts |
| **PhysicsShape**  | Defines the collision geometry for a body (sphere, box, capsule, convex hull, mesh, etc.) [packages/dev/core/src/Physics/v2/physicsShape.ts:35]()            | physicsShape.ts |
| **PhysicsMaterial** | Encapsulates friction and restitution properties applied to shapes and bodies                | physicsMaterial.ts |
| **PhysicsConstraint** | Binds two bodies, restricting motion with types such as hinge, ball-and-socket, slider, or generic 6DoF [packages/dev/core/src/Physics/v2/physicsConstraint.ts:19]()       | physicsConstraint.ts |
| **PhysicsAggregate** | High-level helper that creates body + shape + material automatically for common use cases  [packages/dev/core/src/Physics/v2/physicsAggregate.ts:89]()           | physicsAggregate.ts |

This modular separation allows robust, flexible simulation setups, from simple static colliders to complex dynamic assemblies.

Sources:  
[packages/dev/core/src/Physics/v2/physicsBody.ts:29-159](),  
[packages/dev/core/src/Physics/v2/physicsShape.ts:35-176](),  
[packages/dev/core/src/Physics/v2/physicsConstraint.ts:19-138](),  
[packages/dev/core/src/Physics/v2/physicsAggregate.ts:89-194]()

---

## Spatial Queries and Helper Utilities

The physics system supports essential spatial queries and utilities for gameplay and debugging:

- **Raycasting:** The `PhysicsEngine.raycast()` method issues line queries through the physics world, returning detailed hit results including the hit point, normal, and collided bodies [packages/dev/core/src/Physics/v2/physicsEngine.ts:193-208](), [packages/dev/core/src/Physics/physicsRaycastResult.ts:24-91]().

- **PhysicsHelper:** A utility class providing advanced utilities such as radial explosion impulses, checking applied forces, and geometric containment checks [packages/dev/core/src/Physics/physicsHelper.ts:73-161]().

- **PhysicsViewer:** A debug visualization tool to render visual wireframe overlays of physics bodies, shapes, and constraints in the 3D scene [packages/dev/core/src/Debug/physicsViewer.ts:1-3]().

- **Thin Instances Support:** The system supports optimized physics handling of many instances of a mesh via `PhysicsBody`’s `initBodyInstances()` and integrations with the `thinInstanceMesh` system [packages/dev/core/src/Physics/v2/physicsBody.ts:131-132](), [packages/dev/core/src/Meshes/thinInstanceMesh.ts:1-6]().

Sources:  
[packages/dev/core/src/Physics/v2/physicsEngine.ts:193-208](),  
[packages/dev/core/src/Physics/physicsHelper.ts:73-161](),  
[packages/dev/core/src/Physics/physicsRaycastResult.ts:24-91](),  
[packages/dev/core/src/Debug/physicsViewer.ts:1-3]()

---

This high-level overview presents the design and role of the Babylon.js Physics Engine V2 system within the framework. For more detailed API explanations, code snippets, and internal mechanisms, consult the specialized child pages:

- [Physics Engine Architecture and Plugin System](#8.1)  
- [Physics Bodies, Shapes, and Constraints](#8.2)

---

