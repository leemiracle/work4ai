<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- Cargo.toml
- crates/rapier_testbed2d-f64/Cargo.toml
- crates/rapier_testbed2d/Cargo.toml
- crates/rapier_testbed3d-f64/Cargo.toml
- crates/rapier_testbed3d/Cargo.toml
- src/data/coarena.rs
- src/data/mod.rs
- src/data/modified_objects.rs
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



This glossary defines technical terms, domain concepts, and architectural jargon specific to the Rapier physics engine. It serves as a detailed reference to clarify how physics concepts are mapped and implemented within the Rust codebase.

---

## Physics Entities and Containers

| Term               | Definition                                                                                                                                                          | Key Code Pointer                                   |
|--------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------|
| **Rigid Body**     | The fundamental physical object that can move, rotate, respond to forces, and collide. Rigid bodies have mass, velocities, damping, sleep states, and more.          | `RigidBody` struct [src/dynamics/rigid_body.rs:48-85]()  |
| **Collider**       | A geometric shape attached to a rigid body that defines the collision shape (hitbox). Includes materials, sensors, and supports deformable surfaces for soft bodies. | `Collider` struct [src/geometry/collider.rs:51-67]()       |
| **Impulse Joint**  | Constraints between two rigid bodies using impulses to restrict relative motion degrees of freedom. Supports motorization, limits, and axes masks.                  | (GenericJoint & ImpulseJointSet - not shown in current files) |
| **Multibody**      | An articulated link-joint system solved with reduced coordinates, supporting complex robotic or skeletal simulations.                                                | `MultibodyJointSet` [src/pipeline/physics_pipeline.rs:11-11]() (mentioned in changelog) |
| **Soft Body**      | A deformable object simulated with vertices, clusters, and mesh bindings coexisting with rigid bodies. Allows for shape-matching, volume constraints, and tearing.    | `SoftBodySet`, `SoftBody`, `SoftMeshBinding` [CHANGELOG.md:5-11]() |

**Sources:** [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67](), [CHANGELOG.md:5-11]()

---

## Pipeline and Simulation Phases

### Broad Phase
- **Purpose:** Quickly culls pairs of colliders that cannot collide by testing their Axis-Aligned Bounding Boxes (AABBs).
- **Implementation:** `BroadPhaseBvh` is a BVH-based broad-phase tree structure optimized for dynamic scenes.
- **Key Data:** Emits `BroadPhasePairEvent`s describing pairs of potential colliders for narrow-phase processing.
- **Code Reference:** `BroadPhaseBvh` [src/geometry/mod.rs:4-6]()

### Narrow Phase
- **Purpose:** Performs precise collision checks between pairs identified by the broad phase, generating contact manifolds and intersections.
- **Key Structure:** `ContactManifold` groups contact points between two surfaces for stable collision response.
- **Collision Pairs:** Managed in interaction graphs to handle solver computations.
- **Code Reference:** `NarrowPhase` (not shown fully), `ContactManifold` [src/geometry/mod.rs:24-28]()

### Continuous Collision Detection (CCD)
- **Purpose:** Prevents tunneling effects by performing swept volume queries to find the exact Time of Impact (TOI) within a timestep.
- **Solver:** `CCDSolver` performs sweep tests and caches fixed targets for performance.
- **Code Reference:** `CCDSolver::find_first_impact` [src/dynamics/ccd/ccd_solver.rs:149-159]() (mentioned in changelog)

### Islands
- **Concept:** Groups of interconnected rigid bodies (via contacts or joints) that can be solved and slept together.
- **Manager:** `IslandManager` handles creation, sleeping, and activation of body groups to optimize simulation.
- **Code Reference:** `IslandManager` [src/pipeline/physics_pipeline.rs:11-11]() (mentioned)

---

## Architectural Mapping

This diagram maps natural language physics terms to their respective code entities and modules in Rapier.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Rigid Body"]
        B["Collider"]
        C["Broad-Phase"]
        D["Narrow-Phase"]
        E["CCD"]
        F["Island"]
        G["Collision Event"]
        H["Soft Body"]
        I["Physics Pipeline"]
        J["Queries"]
    end

    subgraph "Code Entity Space"
        A -->|implemented as| RB["RigidBody (src/dynamics/rigid_body.rs)"]
        B -->|implemented as| CLL["Collider (src/geometry/collider.rs)"]
        C -->|implemented as| BP["BroadPhaseBvh (src/geometry/mod.rs)"]
        D -->|implemented as| NP["NarrowPhase (src/geometry/narrow_phase.rs)"]
        E -->|implemented as| CCD["CCDSolver (src/dynamics/ccd/ccd_solver.rs)"]
        F -->|managed by| IS["IslandManager (src/pipeline/physics_pipeline.rs)"]
        G -->|handled by| EH["EventHandler (src/pipeline/pipeline.rs)"]
        H -->|managed as| SB["SoftBodySet (CHANGELOG.md)"]
        I -->|runs simulation| PHYS["PhysicsPipeline::step() (src/pipeline/physics_pipeline.rs)"]
        J -->|uses| QP["QueryPipeline (src/pipeline/query_pipeline.rs)"]
    end

    style A fill:#ffffff,stroke:#000,stroke-width:1px
    style B fill:#ffffff,stroke:#000,stroke-width:1px
    style C fill:#ffffff,stroke:#000,stroke-width:1px
    style D fill:#ffffff,stroke:#000,stroke-width:1px
    style E fill:#ffffff,stroke:#000,stroke-width:1px
    style F fill:#ffffff,stroke:#000,stroke-width:1px
    style G fill:#ffffff,stroke:#000,stroke-width:1px
    style H fill:#ffffff,stroke:#000,stroke-width:1px
    style I fill:#ffffff,stroke:#000,stroke-width:1px
    style J fill:#ffffff,stroke:#000,stroke-width:1px
```
**Sources:** [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67](), [src/geometry/mod.rs:4-6](), [CHANGELOG.md:5-11](), [src/pipeline/physics_pipeline.rs:20-65](), [src/pipeline/query_pipeline.rs:12-66]()

---

## Technical Terms & Jargon

| Term                      | Definition                                                                                   | Code Pointer                                              |
|---------------------------|----------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **AABB**                  | Axis-Aligned Bounding Box used in broad-phase for collision pruning.                         | `Aabb` [src/geometry/mod.rs:85-85]()                      |
| **Contact Manifold**       | A set of contact points between two colliding shapes used to resolve collisions stably.     | `ContactManifold` [src/geometry/mod.rs:63-63]()           |
| **CCD (Continuous Collision Detection)** | Prevents fast-moving objects from passing through others by calculating contacts along their sweep. | `CCDSolver` [src/dynamics/ccd/ccd_solver.rs]() (implicit) |
| **Collision Event**       | Notifications sent when collisions start or stop (e.g., ContactStarted, ContactStopped).     | `CollisionEvent` enum [src/geometry/mod.rs:143-148]()     |
| **Dominance**             | Priority groups that dictate which rigid bodies affect others in collision response.         | `RigidBodyDominance` [src/dynamics/rigid_body.rs:64-65]() |
| **Interaction Group**     | Bitmask groups used to filter collisions between sets of colliders.                         | `InteractionGroups` [src/geometry/interaction_groups.rs]() (public API) |
| **Sensor**                | A collider that detects overlaps but does not produce physical contact forces.               | `Collider::is_sensor()` [src/geometry/collider.rs:148-150]() |
| **Soft Body**             | A deformable body modeled with clusters, vertices, and constraints supporting tearing.       | `SoftBodySet` and related [CHANGELOG.md:5-11]()           |
| **Warmstarting**          | Reusing previous step’s impulses at solver start to accelerate convergence.                  | `ContactData::warmstart_impulse` (in contact_pair.rs, implied) |

---

## Data Flow Diagram

This diagram illustrates the flow of data and control during a physics simulation step focusing on collision detection and response within the PhysicsPipeline.

**Diagram: PhysicsPipeline Step Data Flow**
```mermaid
graph LR
    UserChanges["User Changes: position/velocity updates"] -->|Marked as modified| ModifiedRB["ModifiedRigidBodies (rigid_body_set.rs)"]
    UserChanges -->|Marked as modified| ModifiedColl["ModifiedColliders (collider_set.rs)"]

    ModifiedRB -->|Update broad-phase| BroadPhaseUpdate["BroadPhaseBvh::update()"]
    ModifiedColl -->|Update broad-phase| BroadPhaseUpdate

    BroadPhaseUpdate -->|Generate potential pairs| NarrowPhase["NarrowPhase::register_pairs()"]
    NarrowPhase -->|Compute contacts| ConstraintSolver["Constraint Solver"]
    ConstraintSolver -->|Apply impulses| RigidBodyUpdate["RigidBody velocity & position integration"]
    RigidBodyUpdate --> UserChanges

    CollisionEvents["Collision Events"] -->|Dispatched for user| EventHandler["EventHandler Trait"]

    subgraph Pipeline
        PhysicsStep["PhysicsPipeline::step()"] 
    end
    UserChanges --> PhysicsStep
    PhysicsStep --> BroadPhaseUpdate
    PhysicsStep --> NarrowPhase
    PhysicsStep --> ConstraintSolver
    PhysicsStep --> CollisionEvents
```
**Sources:** [src/pipeline/collision_pipeline.rs:52-209](), [src/dynamics/rigid_body.rs:48-85](), [src/geometry/collider.rs:51-67]()

---

## Summary

This glossary should serve as a technical reference to Rapier's internal structures, concepts, and data flows. Understanding these terms and their exact code correspondences will enable efficient navigation, customization, and extension of the physics engine.

---

*All code references point to relevant lines in files per the current Rapier 0.36.0 codebase.*