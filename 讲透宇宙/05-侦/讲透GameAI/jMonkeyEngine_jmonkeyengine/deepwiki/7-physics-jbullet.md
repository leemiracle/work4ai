<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 7 Physics (jBullet) · fetched 2026-11-12 -->

# Physics (jBullet)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeCluster.java
- jme3-examples/src/main/java/jme3test/batching/TestBatchNodeTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java
- jme3-examples/src/main/java/jme3test/bullet/TestBrickWall.java
- jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java
- jme3-examples/src/main/java/jme3test/bullet/TestHoveringTank.java
- jme3-examples/src/main/java/jme3test/bullet/TestIssue1120.java
- jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloInput.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloPhysics.java
- jme3-examples/src/main/java/jme3test/helloworld/HelloTerrainCollision.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTest.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestAdvanced.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestAndroid.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestCollision.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestModifyHeight.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestReadWrite.java
- jme3-examples/src/main/java/jme3test/terrain/TerrainTestTile.java
- jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionEvent.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/PhysicsCollisionObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/CompoundCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/collision/shapes/ConeCollisionShape.java
- jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsCharacter.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsVehicle.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/VehicleWheel.java
- jme3-jbullet/src/main/java/com/jme3/bullet/objects/infos/RigidBodyMotionState.java
- jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java

</details>



jMonkeyEngine integrates the jBullet physics library to provide robust physics simulation capabilities. This system allows developers to add realistic physical behavior to objects within their 3D scenes, including rigid body dynamics, collision detection, and specialized physics objects like vehicles and characters. The core of the jBullet integration revolves around the `PhysicsSpace` class, which manages the physics world, and various `PhysicsCollisionObject` subclasses that represent physical entities.

This page provides a high-level overview of the jBullet physics system in jMonkeyEngine. For detailed information on specific components, refer to the linked child pages.

## Physics Architecture Overview

The jBullet physics system in jMonkeyEngine is built around the concept of a `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104](). This space is responsible for managing all physical objects, processing collisions, and advancing the physics simulation. It interacts with the jMonkeyEngine scene graph through `PhysicsControl` implementations, allowing visual scene elements to be synchronized with their physical counterparts.

The `BulletAppState` [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:36]() is typically used to integrate the `PhysicsSpace` into a jMonkeyEngine application's `AppState` management system, handling initialization, updates, and cleanup.

### Physics System Components

The jBullet physics system comprises several key components:

*   **`PhysicsSpace`**: The central class managing the physics world.
*   **`BulletAppState`**: An `AppState` for easy integration of physics into an application.
*   **`PhysicsCollisionObject`**: The base class for all physical objects in the `PhysicsSpace`.
*   **Rigid Bodies**: Objects that respond to forces and collisions, represented by `PhysicsRigidBody` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:79]().
*   **Collision Shapes**: Define the geometric form of physical objects for collision detection.
*   **Special Physics Objects**: Such as `PhysicsVehicle` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:80]() for car-like behavior, `PhysicsCharacter` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78]() for player movement, and `PhysicsGhostObject` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78]() for trigger zones.
*   **Joints/Constraints**: Connect multiple rigid bodies, like `SixDofJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java]().

```mermaid
graph TD
    A[jMonkeyEngine Application] --> B(BulletAppState)
    B --> C(PhysicsSpace)
    C --> D{Physics Objects}
    D --> D1[PhysicsRigidBody]
    D --> D2[PhysicsVehicle]
    D --> D3[PhysicsCharacter]
    D --> D4[PhysicsGhostObject]
    D1 --> E[CollisionShape]
    D2 --> E
    D3 --> E
    D4 --> E
    D1 --> F[PhysicsJoint]
    D2 --> F
    D3 --> F
    D4 --> F
    C --> G[PhysicsTickListener]
    C --> H[PhysicsCollisionListener]
    C --> I[PhysicsCollisionGroupListener]
```
Sources: [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104](), [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:36](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:79](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:80](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78](), [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java]()

## Physics Space and Rigid Bodies

The `PhysicsSpace` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:104]() is the core of the jBullet integration. It manages the physics simulation, including collision detection and response, and the movement of rigid bodies. You typically initialize it via `BulletAppState` [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:36]().

`PhysicsRigidBody` [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:79]() objects are the fundamental building blocks for physical interactions. They represent objects that have mass, velocity, and can collide with other objects. Their behavior is defined by their `CollisionShape` and properties like mass, friction, and restitution. The `RigidBodyControl` [jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java:39]() is a common way to attach physics to a `Spatial` in the scene graph.

For details on setting up the physics space, managing rigid bodies, collision shapes, and listening to physics events, see [Physics Space and Rigid Bodies](#7.1).

## Special Physics Objects

jMonkeyEngine's jBullet integration provides specialized physics objects for common game scenarios:

*   **`PhysicsVehicle`**: Simulates realistic vehicle dynamics, including wheel suspension, steering, and engine forces. This is demonstrated in `TestFancyCar.java` [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:56]().
*   **`PhysicsCharacter`**: Designed for player-controlled characters, offering features like step height, jumping, and gravity, as seen in `HelloCollision.java` [jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java:105]().
*   **`PhysicsGhostObject`**: Used for trigger zones or non-physical collision detection, where objects can pass through but still register collisions. An example is in `RollingTheMonkey.java` [jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java:43]().
*   **Joints/Constraints**: Allow multiple rigid bodies to be connected, simulating hinges, sliders, or other mechanical connections. `SixDofJoint` [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java]() is a versatile joint type.

The `DebugShapeFactory` [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java]() can be used to visualize the collision shapes of these objects, which is invaluable for debugging.

```mermaid
graph TD
    A[PhysicsSpace] --> B{Special Physics Objects}
    B --> B1["PhysicsVehicle (com.jme3.bullet.objects.PhysicsVehicle)"]
    B --> B2["PhysicsCharacter (com.jme3.bullet.objects.PhysicsCharacter)"]
    B --> B3["PhysicsGhostObject (com.jme3.bullet.objects.PhysicsGhostObject)"]
    B --> B4["PhysicsJoint (e.g., SixDofJoint)"]

    B1 -- "Simulates car physics" --> C1["VehicleControl (jme3test.bullet.TestFancyCar)"]
    B2 -- "Player movement" --> C2["CharacterControl (jme3test.helloworld.HelloCollision)"]
    B3 -- "Trigger zones" --> C3["GhostControl (jme3test.games.RollingTheMonkey)"]
    B4 -- "Connects rigid bodies" --> C4["RigidBodyControl (jme3test.bullet.TestBrickTower)"]

    style B1 fill:#f9f,stroke:#333,stroke-width:2px
    style B2 fill:#f9f,stroke:#333,stroke-width:2px
    style B3 fill:#f9f,stroke:#333,stroke-width:2px
    style B4 fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:80](), [jme3-examples/src/main/java/jme3test/bullet/TestFancyCar.java:56](), [jme3-jbullet/src/main/java/com/jme3/bullet/PhysicsSpace.java:78](), [jme3-examples/src/main/java/jme3test/helloworld/HelloCollision.java:105](), [jme3-jbullet/src/main/java/com/jme3/bullet/objects/PhysicsGhostObject.java](), [jme3-examples/src/main/java/jme3test/games/RollingTheMonkey.java:43](), [jme3-jbullet/src/main/java/com/jme3/bullet/joints/SixDofJoint.java](), [jme3-examples/src/main/java/jme3test/bullet/TestBrickTower.java:39](), [jme3-jbullet/src/main/java/com/jme3/bullet/util/DebugShapeFactory.java]()

For a comprehensive guide on using these specialized physics objects, refer to [Special Physics Objects](#7.2).

---

