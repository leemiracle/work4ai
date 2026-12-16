<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 9 Physics Systems · fetched 2026-11-12 -->

# Physics Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/checkJsBytecode.mjs
- scripts/checkJsBytecodeWorker.mjs
- scripts/physics2d-regression.test.cjs
- src/layaAir/jsLibs/bullet.js
- src/layaAir/jsLibs/bullet.wasm
- src/layaAir/jsLibs/bullet.wasm.js
- src/layaAir/jsLibs/laya.Box2D.js
- src/layaAir/jsLibs/laya.Box2D.wasm.js
- src/layaAir/jsLibs/laya.Box2D.wasm.wasm
- src/layaAir/jsLibs/physx.release.js
- src/layaAir/jsLibs/physx.release.wasm
- src/layaAir/jsLibs/physx.wasm.js
- src/layaAir/laya/Physics3D/Bullet/Vehicle/btVehicle.ts
- src/layaAir/laya/Physics3D/Bullet/Vehicle/btWheelCollider.ts
- src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts
- src/layaAir/laya/physics/Collider2D/ColliderBase.ts
- src/layaAir/laya/physics/Physics2D.ts
- src/layaAir/laya/physics/Physics2DOption.ts
- src/layaAir/laya/physics/Physics2DWorldManager.ts
- src/layaAir/laya/physics/RigidBody.ts
- src/layaAir/laya/physics/Shape/BoxShape2D.ts
- src/layaAir/laya/physics/Shape/ChainShape2D.ts
- src/layaAir/laya/physics/Shape/CircleShape2D.ts
- src/layaAir/laya/physics/Shape/EdgeShape2D.ts
- src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts
- src/layaAir/laya/physics/Shape/PolygonShape2D.ts
- src/layaAir/laya/physics/StaticCollider.ts
- src/layaAir/laya/physics/factory/IPhysics2DFactory.ts
- src/layaAir/laya/physics/factory/physics2DwasmFactory.ts
- tests/physics/box2d-regression.cjs
- tests/physics/bullet-behavior.json

</details>



LayaAir provides a comprehensive physics integration that supports both 2D and 3D simulation environments. The system is designed to be pluggable, allowing for different backends (like Box2D for 2D, or Bullet and PhysX for 3D) while providing a unified component-based API for developers.

## System Architecture Overview

The physics system in LayaAir acts as a bridge between the mathematical simulation world and the visual scene graph. Components like `RigidBody` and `PhysicsColliderComponent` synchronize the transformations of `Sprite` (2D) and `Sprite3D` (3D) nodes with their physical counterparts.

### 2D vs 3D Physics Entity Mapping

The following diagram illustrates how natural language physics concepts map to specific code entities within the LayaAir framework.

**Entity Mapping: Concepts to Code**
```mermaid
graph TD
    subgraph "2D Physics Space (Box2D)"
        A1["2D Rigidbody"] --> B1["laya.physics.RigidBody"]
        A2["2D Static Collider"] --> B2["laya.physics.StaticCollider"]
        A3["2D World Manager"] --> B3["laya.physics.Physics2DWorldManager"]
        A4["2D Factory"] --> B4["laya.physics.factory.physics2DwasmFactory"]
    end

    subgraph "3D Physics Space (Bullet/PhysX)"
        C1["3D Rigidbody"] --> D1["laya.d3.physics.Rigidbody3D"]
        C2["3D Static Collider"] --> D2["laya.d3.physics.PhysicsCollider"]
        C3["3D Character Controller"] --> D3["laya.d3.physics.CharacterController"]
        C4["3D Shape Base"] --> D4["laya.d3.physics.shape.Physics3DColliderShape"]
    end

    B1 -- "Syncs to" --> E1["laya.display.Sprite"]
    D1 -- "Syncs to" --> E2["laya.d3.core.Sprite3D"]
```
Sources: [src/layaAir/laya/physics/RigidBody.ts:22-22](), [src/layaAir/laya/physics/StaticCollider.ts:13-13](), [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-21](), [src/layaAir/laya/d3/physics/Rigidbody3D.ts:14-14](), [src/layaAir/laya/d3/physics/PhysicsCollider.ts:12-12](), [src/layaAir/laya/d3/physics/CharacterController.ts:14-14]()

---

## 9.1. 2D Physics (Box2D)

The 2D physics system is built upon the Box2D engine, specifically utilizing a WASM-based factory `physics2DwasmFactory` for high performance [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:13-13](). It manages collision detection, rigid body dynamics, and various joint constraints.

### Key Components
- **RigidBody**: The core component that binds a `Sprite` to the physics world. It supports `dynamic` (affected by gravity) and `kinematic` (moved by velocity/force) types [src/layaAir/laya/physics/RigidBody.ts:126-126]().
- **StaticCollider**: Used for non-moving physical objects like floors or walls, defaulting to a `static` body type [src/layaAir/laya/physics/StaticCollider.ts:14-36]().
- **Physics2DWorldManager**: Manages the `b2World` instance for a scene, handling parameters like `gravity`, `pixelRatio`, and simulation iterations [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-47]().
- **Shapes & Joints**: Includes shapes like `Physics2DShapeBase` and joint constraints (DistanceJoint, RevoluteJoint, WheelJoint, etc.).

For detailed documentation on 2D physics implementation, shapes, joints, debug drawing, and the Box2D WASM factory, see **[2D Physics (Box2D)](#9.1)**.

Sources: [src/layaAir/laya/physics/Physics2D.ts:18-18](), [src/layaAir/laya/physics/RigidBody.ts:22-22](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:104-112]()

---

## 9.2. 3D Physics (Bullet and PhysX)

LayaAir 3D supports multiple physics backends (Bullet and PhysX) via an abstraction layer initialized through utilities like `pxPhysicsCreateUtil` [src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts:48-48]().

### Core Features
- **Rigidbody3D**: Manages 3D dynamics including mass, damping, and gravity configuration.
- **CharacterController**: A specialized controller for player characters, handling slopes, step heights, and collision responses.
- **Collision Shapes & Constraints**: Pluggable shapes (Box, Sphere, Capsule, Mesh) and constraints (ConfigurableJoint, FixedConstraint).
- **PhysicsSimulation**: Manages the 3D physics tick loop and raycasting within `Scene3D`.

For detailed documentation on 3D physics implementation, constraint types, colliders, and the pluggable Bullet/PhysX WASM backends, see **[3D Physics (Bullet and PhysX)](#9.2)**.

Sources: [src/layaAir/laya/Physics3D/PhysX/pxPhysicsCreateUtil.ts:48-48]()

---

## Initialization and Lifecycle

Physics systems are initialized during engine startup. For 2D, `Physics2D.I.enable()` prepares the WASM factory [src/layaAir/laya/physics/Physics2D.ts:97-110](). The simulation is typically stepped every frame via `ILaya.physicsTimer` [src/layaAir/laya/physics/Physics2D.ts:124-126]().

**Physics Lifecycle Flow**
```mermaid
sequenceDiagram
    participant Engine as "Laya Engine"
    participant P2D as "Physics2D (Singleton)"
    participant Factory as "physics2DwasmFactory"
    participant Manager as "Physics2DWorldManager"

    Engine->>P2D: "enable()"
    P2D->>Factory: "initialize()"
    Factory-->>P2D: "Promise Resolved"
    
    loop "Every Frame (physicsTimer)"
        P2D->>Factory: "update(delta)"
        Factory->>Manager: "update(delta)"
        P2D->>P2D: "_updatePhysicsTransformToRender()"
    end
```
Sources: [src/layaAir/laya/physics/Physics2D.ts:72-84](), [src/layaAir/laya/physics/factory/physics2DwasmFactory.ts:203-204](), [src/layaAir/laya/physics/Physics2D.ts:124-126]()

### Comparison of 2D and 3D Systems

| Feature | 2D Implementation | 3D Implementation |
| :--- | :--- | :--- |
| **Main Component** | `RigidBody` [src/layaAir/laya/physics/RigidBody.ts:23]() | `Rigidbody3D` |
| **Static Component** | `StaticCollider` [src/layaAir/laya/physics/StaticCollider.ts:14]() | `PhysicsCollider` |
| **Base Shape** | `Physics2DShapeBase` [src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts:13]() | `Physics3DColliderShape` |
| **World Manager** | `Physics2DWorldManager` [src/layaAir/laya/physics/Physics2DWorldManager.ts:21]() | `PhysicsSimulation` (internal to Scene3D) |
| **Unit Conversion** | `toPhysicsX` / `toRenderX` [src/layaAir/laya/physics/Physics2D.ts:152-160]() | Direct 3D Coordinates |

Sources: [src/layaAir/laya/physics/RigidBody.ts:23-23](), [src/layaAir/laya/physics/StaticCollider.ts:14-14](), [src/layaAir/laya/physics/Physics2DWorldManager.ts:21-21](), [src/layaAir/laya/physics/Shape/Physics2DShapeBase.ts:13-13](), [src/layaAir/laya/physics/Physics2D.ts:152-160]()

---

