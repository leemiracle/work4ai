<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 7 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/box2d/box2d.h

</details>



This document provides a comprehensive overview of the Box2D API, explaining how to interact with the physics engine at the code level. It covers the core components, function signatures, and usage patterns of the public-facing API. For detailed technical specifications, please refer to the child pages linked in each section.

## API Overview

Box2D is designed with a C-style API that uses opaque handles (IDs) to reference physics objects. This design enables memory safety, efficient implementation, and cross-language bindings. The API is organized into several functional groups:

- **World API**: Functions to create and manage simulation worlds.
- **Body API**: Functions to create and manipulate rigid bodies.
- **Shape API**: Functions to define collision geometry.
- **Joint API**: Functions to create constraints between bodies.
- **Math API**: Utility functions for vector and rotation operations.
- **Collision API**: Functions for collision detection and ray casting.

### Bridge: Natural Language to Code Entity Space
The following diagram maps the high-level subsystems to their primary code entry points.

```mermaid
graph TD
    subgraph "Public API Headers"
        B2_H["box2d.h"]
        TYPES_H["types.h"]
        COLL_H["collision.h"]
        ID_H["id.h"]
    end

    subgraph "Core Subsystems"
        World["World Subsystem"]
        Body["Body Subsystem"]
        Shape["Shape Subsystem"]
        Joint["Joint Subsystem"]
        Query["Collision Query"]
    end

    B2_H -->|"b2CreateWorld"| World
    B2_H -->|"b2CreateBody"| Body
    B2_H -->|"b2CreatePolygonShape"| Shape
    B2_H -->|"b2CreateRevoluteJoint"| Joint
    B2_H -->|"b2World_CastRay"| Query
    
    TYPES_H -->|"b2WorldDef"| World
    TYPES_H -->|"b2BodyDef"| Body
    COLL_H -->|"b2Polygon"| Shape
    ID_H -->|"b2WorldId"| World
```
Sources: [include/box2d/box2d.h:21-29](), [include/box2d/types.h:83-151](), [include/box2d/collision.h:14-21]()

## ID-Based Design

Box2D uses a handle-based API where objects are referenced through ID structures rather than direct pointers. This provides memory safety and allows the internal engine to move data for optimization without breaking user references.

Each primary object type has its own ID type:
- `b2WorldId`: References a physics world [include/box2d/id.h:20-25]()
- `b2BodyId`: References a rigid body [include/box2d/id.h:31-36]()
- `b2ShapeId`: References a collision shape [include/box2d/id.h:42-47]()
- `b2JointId`: References a joint constraint [include/box2d/id.h:53-58]()

For details on handle semantics and validity checking, see [Types and Definitions](#7.6).

Sources: [include/box2d/id.h:1-100](), [include/box2d/box2d.h:39-41]()

## World API

The World API is the entry point to Box2D physics simulation. A world contains all physics objects and handles the simulation step, multithreading configuration, and global queries.

- **Creation**: Use `b2CreateWorld` with a `b2WorldDef` [include/box2d/box2d.h:34]().
- **Stepping**: Advance simulation via `b2World_Step` [include/box2d/box2d.h:46]().
- **Queries**: Perform ray casts, shape casts, and overlap tests [include/box2d/box2d.h:78-113]().

For details, see [World API](#7.1).

Sources: [include/box2d/box2d.h:30-141](), [include/box2d/types.h:83-156]()

## Body API

Bodies are rigid objects that can move and collide. They serve as containers for shapes and anchors for joints.

- **Types**: Supports `b2_staticBody`, `b2_kinematicBody`, and `b2_dynamicBody` [include/box2d/types.h:160-173]().
- **Manipulation**: Functions to apply forces, impulses, and set velocities [include/box2d/box2d.h:345-385]().
- **Transform**: Set positions and rotations via `b2Body_SetTransform` [include/box2d/box2d.h:286]().

For details, see [Body API](#7.2).

Sources: [include/box2d/box2d.h:205-476](), [include/box2d/types.h:188-245]()

## Shape API

Shapes define the collision geometry and material properties (friction, restitution) of bodies.

- **Geometries**: Circle, Capsule, Polygon, Segment, and Chain [include/box2d/collision.h:124-198]().
- **Sensors**: Shapes can be designated as sensors to detect overlaps without generating collision responses [include/box2d/types.h:275]().
- **Mass**: Mass is typically calculated automatically from shape density [include/box2d/types.h:272]().

For details, see [Shape API](#7.3).

Sources: [include/box2d/box2d.h:478-676](), [include/box2d/collision.h:14-198]()

## Joint API

Joints connect two bodies together and constrain their relative motion.

- **Types**: Revolute, Prismatic, Distance, Motor, Weld, Wheel, and Mouse [include/box2d/types.h:504-517]().
- **Motors/Springs**: Many joints support motors for driving motion and springs for soft constraints [include/box2d/types.h:519-645]().

For details, see [Joint API](#7.4).

Sources: [include/box2d/box2d.h:724-841](), [include/box2d/types.h:504-645]()

## Collision API

The Collision API provides low-level geometry functions and spatial queries used for character controllers and AI.

- **Queries**: Includes the new character mover API via `b2World_CastMover` and `b2World_CollideMover` [include/box2d/box2d.h:117-126]().
- **Geometry Utilities**: Functions for computing convex hulls (`b2ComputeHull`) and distance queries [include/box2d/collision.h:202-230]().

For details, see [Collision API](#7.5).

Sources: [include/box2d/collision.h:1-250](), [include/box2d/box2d.h:78-126]()

## Types and Definitions

Box2D uses a set of core types for math, identification, and configuration.

- **Math**: `b2Vec2`, `b2Rot`, `b2Transform` [include/box2d/math_functions.h:20-40]().
- **Large World**: `b2Pos` supports high precision for large coordinates [include/box2d/math_functions.h:45-55]().
- **Config**: Default definitions like `b2DefaultWorldDef()` and `b2DefaultBodyDef()` [include/box2d/types.h:155,245]().

For details, see [Types and Definitions](#7.6).

### Bridge: Component Hierarchy
The following diagram illustrates how user-defined structures are used to create the internal simulation objects.

```mermaid
graph LR
    subgraph "User Definitions (Structs)"
        WDef["b2WorldDef"]
        BDef["b2BodyDef"]
        SDef["b2ShapeDef"]
        JDef["b2JointDef"]
    end

    subgraph "Engine Objects (ID Handles)"
        WID["b2WorldId"]
        BID["b2BodyId"]
        SID["b2ShapeId"]
        JID["b2JointId"]
    end

    WDef -->|"b2CreateWorld"| WID
    BDef -->|"b2CreateBody"| BID
    SDef -->|"b2CreatePolygonShape"| SID
    JDef -->|"b2CreateRevoluteJoint"| JID

    WID o-- BID
    BID o-- SID
    BID o-- JID
```
Sources: [include/box2d/box2d.h:34,250,480,730](), [include/box2d/types.h:83,193,260,519]()

Sources: [include/box2d/types.h:1-800](), [include/box2d/math_functions.h:1-100]()

---

