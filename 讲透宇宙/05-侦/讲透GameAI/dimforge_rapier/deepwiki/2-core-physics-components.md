<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 2 Core Physics Components · fetched 2026-11-12 -->

# Core Physics Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/dynamics/integration_parameters.rs
- src/dynamics/rigid_body.rs
- src/dynamics/rigid_body_set.rs
- src/geometry/collider.rs
- src/geometry/collider_set.rs
- src/geometry/contact_pair.rs
- src/geometry/mod.rs
- src/pipeline/collision_pipeline.rs
- src/pipeline/query_pipeline.rs

</details>



Rapier's physics simulation is built on core entity types and containers that serve as the foundation for managing physical objects and their geometry. This page provides a high-level introduction to these fundamental components and their interactions, directing you to child pages for detailed information.

- For a detailed discussion of rigid bodies, see [Rigid Bodies](#2.1).
- For a detailed discussion of colliders, see [Colliders](#2.2).
- For collision filtering and interaction controls, see [Collision Filtering and Interaction Groups](#2.3).
- For orchestration of the physics pipeline and simulation step flow, see [Physics Pipeline Orchestration](#2.4).

---

## The Two Core Entity Types and Containers

The physics world in Rapier centers on two key entity types, each stored in corresponding container sets:

- **RigidBody**: Represents a physical object with mass, velocity, forces, and the ability to move and rotate.
- **Collider**: Defines a geometric shape used for collision detection; can be attached to a rigid body or exist standalone.

Each entity is stored in an arena-based collection set allowing fast insertions, removals, and handle-based access.

```mermaid
graph TB
    subgraph RigidBody["RigidBody - Physical Object"]
        rb[RigidBody]
        rb_props["pos: RigidBodyPosition<br/>vels: RigidBodyVelocity<br/>mprops: RigidBodyMassProps<br/>forces: RigidBodyForces<br/>body_type: RigidBodyType<br/>dominance: RigidBodyDominance"]
        rb --> rb_props
    end

    subgraph Collider["Collider - Collision Shape"]
        co[Collider]
        co_props["shape: ColliderShape<br/>material: ColliderMaterial<br/>coll_type: ColliderType<br/>pos: ColliderPosition<br/>parent: Option<ColliderParent><br/>mprops: ColliderMassProps"]
        co --> co_props
    end

    rb -->|"multiple colliders"| co
    co -->|attached to| rb

    subgraph Containers["Container Storage"]
        rbset["RigidBodySet<br/>Arena<RigidBody>"]
        coset["ColliderSet<br/>Arena<Collider>"]
    end

    rb -.->|stored in| rbset
    co -.->|stored in| coset

    subgraph Handles["Handles for referencing"]
        rbhandle["RigidBodyHandle<br/>(index + generation)"]
        cohandle["ColliderHandle<br/>(index + generation)"]
    end

    rbset -->|insert returns| rbhandle
    coset -->|insert returns| cohandle
```

This design facilitates efficient physics simulations by keeping motion and mass properties on rigid bodies, and collision geometry and material properties on colliders [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67](), [src/dynamics/rigid_body_set.rs:70-79](), [src/geometry/collider_set.rs:49-53]().

---

## Rigid Bodies Overview

A `RigidBody` represents a movable physical object with mass, velocity, forces, and acceleration. It maintains state critical for simulation: position, orientation, velocities, damping, activation state, and more. Rapier supports three body types:

- **Dynamic**: Fully simulated bodies affected by forces, gravity, and collisions.
- **Fixed**: Immovable bodies for static geometry like terrain or walls.
- **Kinematic**: Bodies controlled by explicit velocity/position settings, unaffected by forces.

```mermaid
graph TB
    subgraph RigidBodyStruct["RigidBody Core Structure"]
        RigidBody["struct RigidBody"]
        Position["pos: RigidBodyPosition"]
        Velocity["vels: RigidBodyVelocity"]
        MassProps["mprops: RigidBodyMassProps"]
        Forces["forces: RigidBodyForces"]
        BodyType["body_type: RigidBodyType"]
        Dominance["dominance: RigidBodyDominance"]
        Activation["activation: RigidBodyActivation"]
        Colliders["colliders: RigidBodyColliders"]
        RigidBody --> Position
        RigidBody --> Velocity
        RigidBody --> MassProps
        RigidBody --> Forces
        RigidBody --> BodyType
        RigidBody --> Dominance
        RigidBody --> Activation
        RigidBody --> Colliders
    end
    
    subgraph BodyTypes["Body Type Variants"]
        Dynamic["Dynamic - affected by physics"]
        Fixed["Fixed - immovable"]
        Kinematic["Kinematic - set position/velocity"]
        BodyType --> Dynamic
        BodyType --> Fixed
        BodyType --> Kinematic
    end

```

Rigid bodies include fields for continuous collision detection (CCD), damping, sleep/wake management, solver iteration tuning, and user data. New bodies are created via `RigidBodyBuilder` and managed within a `RigidBodySet` [src/dynamics/rigid_body.rs:22-85](), [src/dynamics/rigid_body_set.rs:43-79]().

---

## Colliders Overview

A `Collider` provides the geometric "hitbox" or shape for collision detection and response, attached to a rigid body or standalone. Colliders specify:

- **Shape**: Geometry types like ball, cuboid, capsule, mesh.
- **Material**: Properties such as friction and restitution.
- **Collider Type**: Solid (physical collisions) or sensor (overlap detection only).
- **Parent**: Optional link to a rigid body.
- **Mass properties**: Computed from shape volume and density for mass calculations.

```mermaid
graph TB
    subgraph ColliderStruct["Collider Core Structure"]
        Collider["struct Collider"]
        Shape["shape: ColliderShape"]
        Material["material: ColliderMaterial"]
        Type["coll_type: ColliderType"]
        Position["pos: ColliderPosition"]
        Parent["parent: Option<ColliderParent>"]
        MassProps["mprops: ColliderMassProps"]
        Collider --> Shape
        Collider --> Material
        Collider --> Type
        Collider --> Position
        Collider --> Parent
        Collider --> MassProps
    end

    subgraph ColliderTypes["Collider Types"]
        Solid["Solid - physical collision shapes"]
        Sensor["Sensor - overlaps only"]
        Type --> Solid
        Type --> Sensor
    end
```

Colliders can be created via `ColliderBuilder` and stored in a `ColliderSet`. Multiple colliders can be attached to a single rigid body to build complex compound shapes [src/geometry/collider.rs:49-66](), [src/geometry/collider_set.rs:26-53]().

---

## Relationship Between Rigid Bodies and Colliders

The physics engine maintains a bidirectional link between rigid bodies and their colliders. Bodies keep track of the colliders attached, and colliders optionally reference their parent body.

```mermaid
graph TB
    subgraph "RigidBody to Colliders"
        RB[RigidBody]
        RBColliders["RigidBodyColliders (Vec<ColliderHandle>)"]
        RB --> RBColliders
        RBColliders --> C1["ColliderHandle #1"]
        RBColliders --> CN["ColliderHandle #N"]
    end

    subgraph "Collider to RigidBody"
        C[Collider]
        ParentOpt["parent: Option<ColliderParent>"]
        ParentOpt --> SomeParent["Some(ColliderParent)"]
        SomeParent --> ParentHandle["handle: RigidBodyHandle"]
        C --> ParentOpt
    end

    subgraph "Attachment Process"
        InsertWithParent["ColliderSet::insert_with_parent(collider, body_handle, bodies)"]
        InsertWithParent --> UpdateBody["Add collider handle to body.colliders"]
        UpdateBody --> SetParent["Set collider.parent to body"]
    end
```

Key points:
- A rigid body can have multiple colliders for compound collision shapes.
- Colliders without a parent represent standalone shapes or trigger sensors.
- When a collider is attached using `insert_with_parent()`, the body’s collider list and the collider’s parent reference are updated accordingly.
- Colliders’ mass properties influence the mass and inertia of the parent body.

This modeling flexibility supports a wide array of physics setups, from simple single-shape bodies to complex articulated objects [src/geometry/collider.rs:49-56](), [src/geometry/collider_set.rs:160-181](), [src/dynamics/rigid_body.rs:58-58]().

---

## Overview of Physics Containers (`RigidBodySet` and `ColliderSet`)

Both rigid bodies and colliders are stored in container sets:

- `RigidBodySet` stores `RigidBody` instances.
- `ColliderSet` stores `Collider` instances.

These are arena-based collections supporting insertions, removals, iteration, and tracking modifications for efficient simulation updates.

```mermaid
graph TB
    RigidBodySet["RigidBodySet"]
    ColliderSet["ColliderSet"]

    RigidBodySet -->|Arena<RigidBody>| RigidBodyArena
    ColliderSet -->|Arena<Collider>| ColliderArena

    RigidBodySet -->|Handles: RigidBodyHandle| Handles
    ColliderSet -->|Handles: ColliderHandle| Handles
```

Typical workflows involve creating these sets, inserting bodies and colliders, and then running simulation steps via the physics pipeline. They provide methods to mark objects as modified, retrieve sets of modified or removed items, and query validity of handles [src/dynamics/rigid_body_set.rs:70-165](), [src/geometry/collider_set.rs:49-150]().

---

## Integration with Physics Pipeline and Subsystems

The core physics components interplay with several subsystem layers:

- **Collision filtering and interaction groups** control which colliders should interact [see child page #2.3].
- **PhysicsPipeline** orchestrates simulation steps, calling broad phase, narrow phase, constraint solving, and integration subsystems [see child page #2.4].

Because these core components are lightweight and expose stable handles, the pipeline efficiently accesses and modifies them each simulation frame.

---

## Summary Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    NL_RigidBody["Natural Language: RigidBody (Physical Object)"]
    CE_RigidBody["Code Entity: struct RigidBody"]
    CE_RigidBodySet["Code Entity: struct RigidBodySet"]
    NL_Collider["Natural Language: Collider (Collision Shape)"]
    CE_Collider["Code Entity: struct Collider"]
    CE_ColliderSet["Code Entity: struct ColliderSet"]
    NL_Pipeline["Natural Language: Physics Pipeline (Simulation Orchestration)"]
    CE_PhysicsPipeline["Code Entity: struct PhysicsPipeline"]

    NL_RigidBody --> CE_RigidBody
    NL_RigidBody --> CE_RigidBodySet
    NL_Collider --> CE_Collider
    NL_Collider --> CE_ColliderSet
    NL_Pipeline --> CE_PhysicsPipeline
```

---

## Typical Usage Pattern

1. Create empty container sets:
    - `let mut bodies = RigidBodySet::new();`
    - `let mut colliders = ColliderSet::new();`
2. Create a rigid body with `RigidBodyBuilder` and insert into `bodies`.
3. Create colliders with `ColliderBuilder` and attach to bodies via `colliders.insert_with_parent`.
4. Use the `PhysicsPipeline` to step the simulation each frame, which internally updates these objects.

Example snippet:

```rust
let mut bodies = RigidBodySet::new();
let mut colliders = ColliderSet::new();

let body = RigidBodyBuilder::dynamic()
    .translation(Vector::new(0.0, 10.0, 0.0))
    .build();
let body_handle = bodies.insert(body);

let collider = ColliderBuilder::ball(0.5).build();
colliders.insert_with_parent(collider, body_handle, &mut bodies);
```

---

## Child Pages for Detailed Information

- [Rigid Bodies](#2.1): In-depth coverage of `RigidBody` types, mass/inertia, velocities, forces, sleep/wake, CCD options, and the builder pattern.
- [Colliders](#2.2): Shape types, materials, sensors, parent/child relations, collision skin, enabling/disabling, and builder usage.
- [Collision Filtering and Interaction Groups](#2.3): Bitmask groups, interaction rules, active hooks and event types.
- [Physics Pipeline Orchestration](#2.4): The actor driving simulation steps, subsystem sequencing, substepping, and alternative pipelines.

---

# References and Sources

- RigidBody core: [src/dynamics/rigid_body.rs:22-85]()
- Collider core: [src/geometry/collider.rs:51-67]()
- RigidBodySet container and management: [src/dynamics/rigid_body_set.rs:70-165]()
- ColliderSet container and management: [src/geometry/collider_set.rs:26-150]()
- Relationship between RigidBodies and Colliders: [src/geometry/collider.rs:49-56](), [src/geometry/collider_set.rs:160-181]()

This page serves as a high-level entry point, linking to specialized articles for detailed technical explanations and usage guidance.

---

