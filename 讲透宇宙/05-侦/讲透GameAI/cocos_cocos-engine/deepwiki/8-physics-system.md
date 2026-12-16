<!-- source: DeepWiki mcp.deepwiki.com · repo cocos/cocos-engine · page 8 Physics System · fetched 2026-11-12 -->

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/physics-2d/box2d/physics-contact.ts
- cocos/physics-2d/box2d/physics-world.ts
- cocos/physics-2d/box2d/platform/physics-aabb-query-callback.ts
- cocos/physics-2d/box2d/platform/physics-contact-listener.ts
- cocos/physics-2d/box2d/rigid-body.ts
- cocos/physics-2d/box2d/shapes/shape-2d.ts
- cocos/physics-2d/builtin/builtin-contact.ts
- cocos/physics-2d/builtin/builtin-world.ts
- cocos/physics-2d/builtin/shapes/box-shape-2d.ts
- cocos/physics-2d/builtin/shapes/circle-shape-2d.ts
- cocos/physics-2d/builtin/shapes/polygon-shape-2d.ts
- cocos/physics-2d/builtin/shapes/shape-2d.ts
- cocos/physics-2d/framework/physics-selector.ts
- cocos/physics-2d/framework/physics-system.ts
- cocos/physics-2d/framework/physics-types.ts
- cocos/physics-2d/spec/i-physics-contact.ts
- cocos/physics-2d/spec/i-physics-world.ts
- cocos/physics/cannon/cannon-rigid-body.ts
- cocos/physics/cannon/cannon-shared-body.ts
- cocos/physics/cannon/cannon-util.ts
- cocos/physics/cannon/cannon-world.ts
- cocos/physics/cannon/shapes/cannon-shape.ts
- cocos/physics/cocos/builtin-shared-body.ts
- cocos/physics/cocos/builtin-world.ts
- cocos/physics/framework/components/colliders/collider.ts
- cocos/physics/framework/components/constant-force.ts
- cocos/physics/framework/components/rigid-body.ts
- cocos/physics/framework/deprecated.ts
- cocos/physics/framework/physics-enum.ts
- cocos/physics/framework/physics-ray-result.ts
- cocos/physics/framework/physics-selector.ts
- cocos/physics/framework/physics-system.ts
- cocos/physics/spec/i-physics-constraint.ts
- cocos/physics/spec/i-physics-world.ts

</details>



The Cocos Creator physics system provides a high-level, component-based API for both 3D and 2D spatial simulations. It utilizes a pluggable backend architecture, allowing developers to switch between different physics engines (e.g., PhysX, Bullet, Box2D) based on performance requirements and platform targets.

## System Architecture

The physics system is divided into two primary domains: 3D and 2D. Both follow a "selector" pattern where the engine identifies and initializes a specific backend implementation at runtime based on project settings [cocos/physics/framework/physics-selector.ts:172-182]().

### Backend Abstraction Layer
The engine uses interfaces (prefixed with `I`) to define the capabilities of a physics backend. Each supported engine (PhysX, Bullet, Cannon, Box2D) implements these interfaces to bridge the high-level components to the underlying low-level simulation.

| Entity Type | 3D Interface | 2D Interface |
| :--- | :--- | :--- |
| **World** | `IPhysicsWorld` [cocos/physics/spec/i-physics-world.ts:37]() | `IPhysicsWorld` [cocos/physics-2d/spec/i-physics-world.ts:41]() |
| **Body** | `IRigidBody` [cocos/physics/spec/i-rigid-body.ts:28]() | `IRigidBody2D` [cocos/physics-2d/spec/i-rigid-body.ts:29]() |
| **Shape** | `IBaseShape` [cocos/physics/spec/i-physics-shape.ts:31]() | `IShape2D` [cocos/physics-2d/spec/i-shape-2d.ts:28]() |

### Code-to-System Mapping
The following diagram illustrates how natural language concepts map to specific classes within the `cocos-engine` source.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_SYS["Physics System"]
        NL_WORLD["Physics World"]
        NL_BODY["Rigid Body"]
        NL_COLL["Collider"]
    end

    subgraph "Code Entity Space"
        CE_SYS_3D["PhysicsSystem"]
        CE_SYS_2D["PhysicsSystem2D"]
        CE_WORLD_SPEC["IPhysicsWorld"]
        CE_RB_3D["RigidBody"]
        CE_RB_2D["RigidBody2D"]
        CE_COLL_3D["Collider"]
        CE_COLL_2D["Collider2D"]
    end

    NL_SYS --> CE_SYS_3D
    NL_SYS --> CE_SYS_2D
    NL_WORLD --> CE_WORLD_SPEC
    NL_BODY --> CE_RB_3D
    NL_BODY --> CE_RB_2D
    NL_COLL --> CE_COLL_3D
    NL_COLL --> CE_COLL_2D
```
**Sources:** [cocos/physics/framework/physics-system.ts:47](), [cocos/physics-2d/framework/physics-system.ts:40](), [cocos/physics/framework/components/rigid-body.ts:45](), [cocos/physics/framework/components/colliders/collider.ts:46]().

## 3D Physics

The 3D physics system is managed by the `PhysicsSystem` singleton [cocos/physics/framework/physics-system.ts:92-94](). It supports advanced features such as raycasting, shape casting, and complex constraints.

*   **Backends:** Supports **PhysX** (default for native), **Bullet** (WASM/JS), **Cannon.js**, and a lightweight **Builtin** collision detector [cocos/physics/framework/physics-system.ts:48-66]().
*   **Components:** Key components include `RigidBody` for dynamics and various `Collider` types (Box, Sphere, Capsule, Mesh, etc.) for geometry [cocos/physics/framework/components/colliders/collider.ts:46]().
*   **Materials:** `PhysicsMaterial` assets define friction and restitution coefficients [cocos/physics/framework/assets/physics-material.ts:38]().

For implementation details on 3D backends and character controllers, see [3D Physics](#8.1).

**Sources:** [cocos/physics/framework/physics-system.ts:47-66](), [cocos/physics/framework/components/colliders/collider.ts:46]().

## 2D Physics

The 2D physics system is managed by `PhysicsSystem2D` [cocos/physics-2d/framework/physics-system.ts:40](). It is optimized for 2D coordinate spaces and integrates tightly with the UI and 2D rendering layers.

*   **Backends:** Primarily uses **Box2D** (via WASM or JS) and a **Builtin** backend for simple intersection tests [cocos/physics-2d/framework/physics-system.ts:168-182]().
*   **Simulation:** Uses a `PTM_RATIO` (Pixels to Meters) to convert between screen space and physics world units [cocos/physics-2d/framework/physics-types.ts:37]().
*   **Contacts:** Provides a robust event system for `Contact2DType` (BEGIN_CONTACT, END_CONTACT, etc.) [cocos/physics-2d/framework/physics-types.ts:67]().

For details on 2D joints and Box2D integration, see [2D Physics](#8.2).

**Sources:** [cocos/physics-2d/framework/physics-system.ts:40](), [cocos/physics-2d/box2d/physics-world.ts:53](), [cocos/physics-2d/builtin/builtin-world.ts:43]().

## Execution Flow

The physics simulation is synchronized with the engine's main loop via the `Director`. The `PhysicsSystem` updates during the frame to step the simulation and sync node transforms.

```mermaid
sequenceDiagram
    participant D as Director
    participant PS as PhysicsSystem
    participant W as IPhysicsWorld
    participant B as Backend (PhysX/Box2D)

    D->>PS: postUpdate(deltaTime)
    PS->>PS: _callAfterStep (queue events)
    PS->>W: step(fixedTimeStep)
    W->>B: Simulate Step
    B-->>W: Update Transforms
    W->>PS: syncPhysicsToScene
    PS->>PS: emitEvents (Collision/Trigger)
```
**Sources:** [cocos/physics/framework/physics-system.ts:460-500](), [cocos/physics/cannon/cannon-world.ts:181-191](), [cocos/physics-2d/framework/physics-system.ts:275-300]().

## Collision Matrix
Collision filtering is handled through a bitmask-based `CollisionMatrix` [cocos/physics/framework/collision-matrix.ts:30](). Users define `PhysicsGroup` values, and the matrix determines which groups are permitted to interact [cocos/physics/framework/physics-system.ts:31-33]().

**Sources:** [cocos/physics/framework/physics-system.ts:213](), [cocos/physics/framework/collision-matrix.ts:30]().

---

