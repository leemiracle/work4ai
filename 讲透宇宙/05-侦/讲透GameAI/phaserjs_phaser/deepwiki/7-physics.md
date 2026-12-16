<!-- source: DeepWiki mcp.deepwiki.com · repo phaserjs/phaser · page 7 Physics · fetched 2026-11-12 -->

# Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/gameobjects/group/Group.js
- src/physics/arcade/ArcadeImage.js
- src/physics/arcade/ArcadePhysics.js
- src/physics/arcade/ArcadeSprite.js
- src/physics/arcade/Body.js
- src/physics/arcade/Collider.js
- src/physics/arcade/Factory.js
- src/physics/arcade/GetCollidesWith.js
- src/physics/arcade/PhysicsGroup.js
- src/physics/arcade/SetCollisionObject.js
- src/physics/arcade/StaticBody.js
- src/physics/arcade/StaticPhysicsGroup.js
- src/physics/arcade/World.js
- src/physics/arcade/components/Collision.js
- src/physics/arcade/typedefs/PhysicsGroupConfig.js
- src/physics/arcade/typedefs/PhysicsGroupDefaults.js
- src/physics/matter-js/Factory.js
- src/physics/matter-js/MatterGameObject.js
- src/physics/matter-js/MatterImage.js
- src/physics/matter-js/MatterPhysics.js
- src/physics/matter-js/MatterSprite.js
- src/physics/matter-js/MatterTileBody.js
- src/physics/matter-js/PointerConstraint.js
- src/physics/matter-js/World.js
- src/physics/matter-js/events/DRAG_END_EVENT.js
- src/physics/matter-js/events/DRAG_EVENT.js
- src/physics/matter-js/events/DRAG_START_EVENT.js
- src/physics/matter-js/typedefs/MatterDebugConfig.js
- src/physics/matter-js/typedefs/MatterRunnerConfig.js
- src/physics/matter-js/typedefs/MatterWorldConfig.js

</details>



The Physics system in Phaser provides simulation of physical interactions between game objects. It allows you to add realistic movement, collisions, and other physics-based behaviors to your game entities. Phaser offers two primary physics systems: Arcade Physics and Matter.js.

- **Arcade Physics**: A lightweight and fast 2D physics system suitable for most arcade-style games. For details, see [Arcade Physics](#7.1).
- **Matter.js Physics**: An integration of the full-featured Matter.js 2D physics engine, offering more advanced features like rigid bodies, compound bodies, and constraints. For details, see [Matter.js Physics](#7.2).

## Overview

Phaser's physics systems are integrated into game scenes via plugins, allowing you to define how game objects interact physically. Both systems provide a `World` instance per scene, which manages the physics simulation, and a `Factory` for easily creating physics-enabled game objects and interactions.

### Physics System Architecture

The following diagram illustrates how the physics plugins bridge the gap between the Phaser Scene and the underlying simulation entities.

```mermaid
flowchart TD
    subgraph "Scene_Context"
        ["Phaser.Scene"]
    end

    subgraph "Arcade_Physics_AABB_System"
        ArcadePhysics["Phaser.Physics.Arcade.ArcadePhysics"]
        ArcadeWorld["Phaser.Physics.Arcade.World"]
        ArcadeFactory["Phaser.Physics.Arcade.Factory"]
        ArcadeBody["Phaser.Physics.Arcade.Body"]
        ArcadeStaticBody["Phaser.Physics.Arcade.StaticBody"]
        
        ArcadePhysics --> ArcadeWorld
        ArcadePhysics --> ArcadeFactory
        ArcadeFactory --> ArcadeBody
        ArcadeFactory --> ArcadeStaticBody
    end

    subgraph "Matter_js_Physics_Full_Body_System"
        MatterPhysics["Phaser.Physics.Matter.MatterPhysics"]
        MatterWorld["Phaser.Physics.Matter.World"]
        MatterFactory["Phaser.Physics.Matter.Factory"]
        MatterEngine["MatterJS.Engine"]
        
        MatterPhysics --> MatterWorld
        MatterPhysics --> MatterFactory
        MatterWorld --> MatterEngine
    end

    ["Phaser.Scene"] --> ArcadePhysics
    ["Phaser.Scene"] --> MatterPhysics
```
Sources: [src/physics/arcade/ArcadePhysics.js:33-40](), [src/physics/arcade/World.js:59-76](), [src/physics/arcade/Factory.js:28-60](), [src/physics/arcade/Body.js:37-45](), [src/physics/arcade/StaticBody.js:40-48](), [src/physics/matter-js/MatterPhysics.js:95-136](), [src/physics/matter-js/World.js:47-64](), [src/physics/matter-js/Factory.js:43-75]()

## Arcade Physics

Arcade Physics is Phaser's built-in lightweight 2D physics system. It uses the Projection Method for collision resolution, which is fast and efficient for "arcade" style games [src/physics/arcade/ArcadePhysics.js:22-31](). It supports:
* **Dynamic Bodies**: Represented by the `Body` class, these can move, accelerate, and bounce [src/physics/arcade/Body.js:18-23]().
* **Static Bodies**: Represented by the `StaticBody` class, these are fixed in place and ideal for platforms [src/physics/arcade/StaticBody.js:16-26]().
* **Groups**: `PhysicsGroup` for dynamic pooling and `StaticPhysicsGroup` for immovable environmental elements [src/physics/arcade/PhysicsGroup.js:16-32](), [src/physics/arcade/StaticPhysicsGroup.js:16-28]().

For detailed information on using Arcade Physics, including its `World`, `Body`, `StaticBody`, `PhysicsGroup`, `Factory`, `Collider`, collision categories, and tilemap collision, see [Arcade Physics](#7.1).

Sources: [src/physics/arcade/ArcadePhysics.js:22-40](), [src/physics/arcade/Body.js:18-36](), [src/physics/arcade/StaticBody.js:16-39](), [src/physics/arcade/PhysicsGroup.js:16-45](), [src/physics/arcade/StaticPhysicsGroup.js:16-42]()

## Matter.js Physics

Phaser integrates the Matter.js 2D physics engine, providing a more advanced and feature-rich physics solution. Matter.js is a full-body physics system supporting rigid bodies, compound bodies, constraints, and physical properties like mass and density [src/physics/matter-js/MatterPhysics.js:39-62]().

Key components include:
* **World**: Manages the `MatterJS.Engine` and the `localWorld` composite [src/physics/matter-js/World.js:68-83]().
* **Factory**: Provides methods to create complex shapes like `rectangle`, `circle`, and `polygon` and adds them to the simulation [src/physics/matter-js/Factory.js:78-168]().
* **MatterTileBody**: A wrapper that associates Matter bodies with `Phaser.Tilemaps.Tile` objects, supporting Tiled collision shapes [src/physics/matter-js/MatterTileBody.js:18-48]().

For detailed information on using Matter.js Physics, including its `World`, `Factory`, `MatterSprite`, `MatterImage`, `MatterGameObject`, `MatterTileBody`, `PointerConstraint`, and the bundled Matter.js library, see [Matter.js Physics](#7.2).

Sources: [src/physics/matter-js/MatterPhysics.js:39-87](), [src/physics/matter-js/World.js:25-46](), [src/physics/matter-js/Factory.js:22-41](), [src/physics/matter-js/MatterTileBody.js:18-48]()

### Matter.js Core Components

This diagram maps high-level Phaser Matter classes to the underlying Matter.js entities and factories.

```mermaid
classDiagram
    class MatterPhysics {
        +scene: Phaser.Scene
        +world: Phaser.Physics.Matter.World
        +add: Phaser.Physics.Matter.Factory
        +body: MatterJS.Body
        +composite: MatterJS.Composite
    }
    
    class MatterWorld {
        +engine: MatterJS.Engine
        +localWorld: MatterJS.World
        +runner: MatterJS.Runner
        +enabled: boolean
        +autoUpdate: boolean
        +setGravity(x, y, scale)
    }
    
    class MatterFactory {
        +world: Phaser.Physics.Matter.World
        +rectangle(x, y, width, height)
        +circle(x, y, radius)
        +polygon(x, y, sides, radius)
        +pointerConstraint(options)
    }

    class MatterTileBody {
        +tile: Phaser.Tilemaps.Tile
        +world: Phaser.Physics.Matter.World
        +setFromTileRectangle(options)
        +setFromTileCollision(options)
    }
    
    MatterPhysics --> MatterWorld : "manages"
    MatterPhysics --> MatterFactory : "exposes"
    MatterWorld --> MatterJS_Engine : "Engine.create()"
    MatterFactory --> MatterTileBody : "instantiates"
```
Sources: [src/physics/matter-js/MatterPhysics.js:95-190](), [src/physics/matter-js/World.js:53-204](), [src/physics/matter-js/Factory.js:43-75](), [src/physics/matter-js/MatterTileBody.js:66-132]()

---

